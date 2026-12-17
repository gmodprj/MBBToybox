"""OMCS 직접 명령(P28) 시험. py -I -X utf8 test_omcs_order.py [16단계 출력]

명령마다 시작·진행·끝·무효 목표, 평화·번호 재사용, 국가 상태 전환, 유지비 부족·동결·영주·전투 거부, 목표 목록(따로 쓴 계산과 비교), 전투 참가 훅, 화면, 변이."""
import copy
import itertools
import json
import os
import shutil
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, '..', 'pctf'))
import test_omcs_core as TC  # noqa: E402  (sys.argv를 읽는다)
import test_omcs_cmd as TM  # noqa: E402
import test_omcs_army as TA  # noqa: E402
import test_oso as TO  # noqa: E402
import oso_patch as O  # noqa: E402
import omcs_patch as P  # noqa: E402
import omcs_core as C  # noqa: E402
import omcs_cmd as M  # noqa: E402
import omcs_army as A  # noqa: E402
import omcs_order as D  # noqa: E402
import omcs_banner as BN  # noqa: E402
import omcs_ui as U  # noqa: E402
import omcs_ui_cmd as K  # noqa: E402
import omcs_ui_army as KA  # noqa: E402
import omcs_ui_order as KO  # noqa: E402
import phase0_audit as pa  # noqa: E402

bad, quiet = [], [False]
FOE, ALLY = 25, 19


def check(c, m):
    if not c:
        bad.append(m)
        if not quiet[0] and len(bad) <= 40:
            print('  실패:', m)


class G(TA.G):
    """t1 = 적 도시(40), t2 = 우리 도시(25), v = 우리 마을(30). 군대 0은 요새 안."""
    def __init__(self, vm):
        super().__init__(vm); w = self.w; p = vm.N['p']; self.t1, self.t2, self.v = w.t1, w.t2, p.index('p_village_1')
        vm.relation[FOE] = -10; vm.relation[(w.psf, FOE)] = -10; vm.party_fac[self.t1] = FOE; vm.party_fac[self.t2] = w.psf
        vm.parties[self.v] = dict(pt=-1, slots={}, pris={}); vm.pos[self.v] = 30; vm.party_fac[self.v] = w.psf
        for t in (self.t1, self.t2):
            vm.parties[t]['slots'][O.BESIEGED_SLOT] = -1
        self.p = self.mk(0, 0); vm.msgs = []

    def foe(self, pos=20, hero=None, n=40, fac=FOE, typ=0):
        vm = self.vm; i = max([*vm.parties, 1000]) + 1; vm.parties[i] = dict(pt=1, slots={0: typ}, pris={}); vm.members[i] = {hero or self.w.sol: 1 if hero else n, **({self.w.sol: n} if hero else {})}; vm.companions[i] = sum(vm.members[i].values()); vm.pos[i] = pos; vm.party_fac[i] = fac
        return i

    def out(self, pos=30):
        self.vm.parties[self.p].pop('att', None); self.vm.pos[self.p] = pos

    def set(self, c, t=0, r=0, i=0):
        self.vm.run('omcs_order_set', i, c, t, r); return self.vm.regs[0]

    def ai(self):
        x = self.vm.parties[self.p]; return x.get('beh'), x.get('obj'), x.get('ini'), x.get('att')

    def rec(self, i=0):
        return tuple(self.w.a(i, k) for k in (C.A_CMD, C.A_TARGET, C.A_RADIUS, C.A_STATE))

    def tick(self):
        self.vm.run('omcs_tick')


def order_tests(vm):
    # ---- 추종
    g = G(vm); check(g.set(1) == 0 and g.rec() == (1, 0, 0, 1) and g.ai() == (10, vm.mainp, 10, None) and vm.parties[g.p]['slots'][4] == 11 and vm.parties[g.p]['slots'][5] == 0, f'추종 {g.rec()} {g.ai()}'); g.tick(); check(g.rec()[0] == 1 and g.ai()[0] == 10, '추종 유지')
    vm.run('omcs_order_stop', 0); check(g.rec() == (0, 0, 0, 0) and g.ai()[:1] == (0,) and g.ai()[2] == 100 and vm.parties[g.p]['slots'][4] == 0, '추종 취소')
    g = G(vm); g.set(1); g.set(3, g.t2, 10); check(vm.parties[g.p]['slots'][4] == 0, '다른 명령이면 동행 표시를 지움')
    # ---- 이동: 우호 도시는 안으로, 적 도시·마을은 앞까지
    for t, stop, att in (('t2', 1, True), ('t1', 2, False), ('v', 2, False)):
        g = G(vm); c = getattr(g, t); check(g.set(2, c) == 0 and g.rec() == (2, c, 0, 2) and g.ai() == (1, c, 0, None), f'이동 {t}'); g.out(vm.pos[c] + stop + 1); g.tick(); check(g.rec()[0] == 2 and g.ai()[0] == 1, f'이동 중 {t}'); g.out(vm.pos[c] + stop); g.tick()
        check(g.rec() == (0, 0, 0, 0) and (g.ai()[3] == c) == att and g.ai()[0] == 0 and any('도착했습니다' in m for m in vm.msgs), f'도착 {t} {g.ai()}')
    g = G(vm); g.out(); g.set(2, g.t2); vm.parties[g.p]['att'] = g.t2; vm.pos[g.p] = vm.pos[g.t2] + 3; g.tick(); check(g.rec()[0] == 0 and g.ai()[3] == g.t2, '안에 있으면 거리가 남아도 도착')
    # ---- 순찰·방어
    for r in D.RADII:
        g = G(vm); check(g.set(3, g.t1, r) == 0 and g.rec() == (3, g.t1, r, 3) and g.ai() == (3, g.t1, 100, None) and vm.parties[g.p]['rad'] == r, f'순찰 {r}'); g.tick(); check(g.rec()[0] == 3, '순찰 유지')
    g = G(vm); check(g.set(4, g.t2) == 0 and g.ai() == (1, g.t2, 0, None) and g.rec()[3] == 4, '방어: 먼 거점으로 이동'); g.out(vm.pos[g.t2] + 5); g.tick(); check(g.ai() == (3, g.t2, 100, None) and vm.parties[g.p]['rad'] == 3 and g.rec()[0] == 4, '방어: 거점 곁'); check(g.set(4, g.t1) == 7 and g.rec()[0] == 4, '적 거점은 방어 못함(앞 명령 유지)')
    vm.party_fac[g.t2] = FOE; g.tick(); check(g.rec() == (0, 0, 0, 0) and g.ai()[0] == 0 and any('멈췄습니다' in m for m in vm.msgs), '방어: 거점 상실')
    # ---- 공격: 목표 소멸·평화·번호 재사용
    for nm, fn in (('소멸', lambda e: vm.parties[e].update(active=False)), ('평화', lambda e: (vm.relation.update({FOE: 0, (g.w.psf, FOE): 0}))), ('재사용(영웅)', lambda e: vm.members.update({e: {g.w.sol: 3}})), ('재사용(틀)', lambda e: vm.parties[e].update(pt=2))):
        hero = vm.trp['trp_knight_1_1'] if '영웅' in nm or nm == '평화' else None; vm.flags[vm.trp['trp_knight_1_1']] = 16; g = G(vm); e = g.foe(hero=hero); check(g.set(5, e) == 0 and g.ai() == (4, e, 10, None) and g.rec() == (5, e, 0, 5), f'공격 {nm}'); g.tick(); check(g.rec()[0] == 5, f'공격 유지 {nm}')
        fn(e); g.tick(); check(g.rec() == (0, 0, 0, 0) and g.ai()[0] == 0 and g.w.a(0, D.A_KEY) == 0, f'공격 끝 {nm}')
    g = G(vm); e = g.foe(); g.set(5, e); vm.members[e][g.w.kn] = 3; g.tick(); check(g.rec()[0] == 5, '병력이 바뀌어도 같은 부대'); check(g.set(5, g.foe(fac=g.w.psf)) == 7 and g.rec()[1] == e, '우리 편은 공격 못함'); check(g.set(5, 9999) == 7, '없는 파티')
    # ---- 합류
    for how in ('거리', '같은 거점'):
        g = G(vm); e = g.foe(pos=60, fac=g.w.psf, typ=13); check(g.set(8, e) == 0 and g.ai() == (1, e, 0, None) and g.rec()[3] == 8, '합류'); g.tick(); check(g.rec()[0] == 8, '합류 중')
        if how == '거리':
            g.out(61)
        else:
            vm.parties[g.p]['att'] = vm.parties[e]['att'] = g.t2
        g.tick(); check(g.rec()[0] == 0 and (how == '거리') == (g.ai()[3] is None), f'합류 끝 {how}')
    g = G(vm); check(g.set(8, g.p) == 7, '자기 자신과 합류'); check(g.set(8, g.foe()) == 7, '적과 합류')
    # ---- 대기·긴급 후퇴
    g = G(vm); check(g.set(10) == 0 and g.ai()[3] == g.sh and g.rec() == (10, 0, 0, 0), '요새 안 대기'); g.out(); g.set(10); check(g.ai()[0] == 0 and g.ai()[2] == 100, '밖에서 대기'); g.tick(); check(g.rec()[0] == 10, '대기 유지')
    g = G(vm); g.out(24); g.set(5, g.foe()); check(g.set(13) == 0 and g.rec() == (0, 0, 0, 0) and g.ai()[3] == g.t2, '긴급 후퇴: 바로 옆 우호 도시')
    g = G(vm); g.out(28); check(g.set(13) == 0 and g.rec()[0] == 13 and g.rec()[3] == 10 and g.ai() == (1, g.t2, 0, None), f'긴급 후퇴 이동 {g.ai()}'); vm.parties[g.t2]['slots'][O.BESIEGED_SLOT] = 5; g.tick(); check(g.ai()[1] == g.sh, '포위된 거점은 피함'); g.out(1); g.tick(); check(g.ai()[3] == g.sh and g.rec()[0] == 0 and any('물러났습니다' in m for m in vm.msgs), '후퇴 끝')
    g = G(vm); g.out(39); vm.party_fac[g.t1] = ALLY; vm.relation[(g.w.psf, ALLY)] = 5; vm.run('omcs_refuge', g.p); check(vm.regs[0] == g.t1, '우호 세력 도시로 후퇴'); vm.relation[(g.w.psf, ALLY)] = 0; vm.run('omcs_refuge', g.p); check(vm.regs[0] == g.t2, '중립은 제외')
    # ---- 거부
    sets = [('없음', lambda: vm.parties[g.p].update(active=False), 1), ('전투', lambda: vm.parties[g.p].update(battle=3), 2), ('꺼짐', lambda: vm.s('omcs_off', 1), 3), ('유지비', lambda: g.w.a(0, C.A_FLAG, 1), 5), ('동결', lambda: g.w.a(0, C.A_FLAG, 2), 6), ('동결과 유지비', lambda: g.w.a(0, C.A_FLAG, 3), 6)]
    for nm, fn, why in sets:
        for c in (1, 2, 3, 10):
            g = G(vm); fn(); check(g.set(c, g.t2, 5) == why and g.rec()[0] == 0, f'거부 {nm} {c}: {vm.regs[0]}')
    for c in (2, 3, 10):
        g = G(vm); g.w.lord(0); check(g.set(c, g.t2, 5) == 0 and g.rec()[0] == c, f'영주도 명령을 받음 {c}')
    for c in (9, 11, 13):
        g = G(vm); g.out(); g.w.a(0, C.A_FLAG, 1); check(g.set(c) == 0, f'유지비 부족이어도 {c}')
    g = G(vm); vm.run('omcs_order_check', 0, 6); check(vm.regs[0] == 8, '공략: 국왕 아님'); vm.s('players_kingdom', g.w.psf); vm.fslots[(g.w.psf, 11)] = g.w.player; vm.fslots[(g.w.psf, 21)] = 0; vm.run('omcs_order_check', 0, 6); check(vm.regs[0] == 0, '공략: 국왕'); vm.run('omcs_order_check', 0, 7); check(vm.regs[0] == 0, '참여: 국왕')
    for c in (2, 3, 4):
        g = G(vm); check(g.set(c, 0) == 7 and g.set(c, 9999) == 7 and g.rec()[0] == 0, f'없는 거점 {c}')
    # ---- 직접 명령은 자동 처리보다 앞선다: 요새 옆에서도 안으로 들이지 않고 자동 보충하지 않음
    g = G(vm); g.w.a(0, A.A_AUTO, 2); t = max((x for x in vm.members[g.p] if x != g.w.c0), key=vm.members[g.p].get); vm.members[g.p][t] -= 3; vm.companions[g.p] -= 3; g.set(3, g.t2, 5); n = g.size(g.p); g.out(1); g.tick(); check(g.ai()[3] is None and g.size(g.p) == n and g.rec()[0] == 3, '명령 중에는 요새 옆이라도 그대로')
    # 전투 중에는 손대지 않음, 동결은 명령을 남기고 풀리면 이어감
    g = G(vm); g.set(3, g.t2, 5); vm.parties[g.p]['battle'] = 9; vm.parties[g.p]['beh'] = 77; g.tick(); check(g.ai()[0] == 77, '전투 중'); vm.parties[g.p]['battle'] = -1; vm.party_fac[g.sh] = g.w.kf; vm.s('omcs_off', 1); g.out(); g.tick(); check(g.ai()[:2] == (1, g.sh) and g.rec()[0] == 3, '동결 중 귀환, 명령은 남음'); vm.s('omcs_off', 0); g.tick(); g.tick(); check(g.ai()[:2] == (3, g.t2), '풀리면 이어감')
    # 유지비 부족이 되면 명령보다 귀환
    g = G(vm); g.out(); g.set(3, g.t2, 5); g.w.a(0, C.A_FLAG, 1); g.tick(); check(g.ai()[:2] == (1, g.sh), '유지비 부족 귀환')
    # ---- 국가 상태 전환: 세력을 바꾸고 명령을 다시 본다
    g = G(vm); g.out(); g.set(4, g.t2); vm.s('players_kingdom', ALLY); vm.s('player_has_homage', 1); vm.relation[(ALLY, g.w.psf)] = 5; g.tick(); check(vm.party_fac[g.p] == ALLY and g.w.c(0, M.C_FAC) == ALLY and g.rec()[0] == 4, '봉신: 세력 변경, 우호면 명령 유지')
    g = G(vm); g.out(); e = g.foe(fac=ALLY); vm.relation[(g.w.psf, ALLY)] = -5; check(g.set(5, e) == 0, '적 왕국 공격'); vm.s('players_kingdom', ALLY); vm.s('player_has_homage', 1); vm.relation[(ALLY, ALLY)] = 100; g.tick(); check(vm.party_fac[g.p] == ALLY and g.rec()[0] == 0 and g.ai()[0] == 0, '그 왕국의 봉신이 되면 공격 취소')
    g = G(vm); vm.parties[g.p]['battle'] = 4; vm.s('players_kingdom', ALLY); g.tick(); check(vm.party_fac[g.p] == g.w.psf, '전투 중에는 세력을 바꾸지 않음'); vm.parties[g.p]['battle'] = -1; g.tick(); check(vm.party_fac[g.p] == ALLY, '용병: 고용 왕국')
    g = G(vm); g.w.lord(0); vm.s('players_kingdom', ALLY); g.tick(); check(vm.party_fac[g.p] == ALLY and g.w.c(0, C.C_LORD) == 0, '왕국을 잃은 영주는 지휘관으로')
    # 무결성: 무효 목표면 이동까지 멈춘다
    g = G(vm); e = g.foe(); g.set(5, e); vm.parties[e]['active'] = False; check(g.w.val() == 1 and g.ai()[0] == 0 and g.rec()[0] == 0, '무결성'); check(g.w.val() == 0, '두 번째 0')
    # 귀환·해산 중에도 새 명령으로 바꿀 수 있다
    g = G(vm); g.out(); vm.run('omcs_cmd_home', 0, C.CMD_DISBAND); check(g.set(1) == 0 and g.rec()[0] == 1, '해산 귀환을 취소'); g.out(1); g.tick(); check(vm.parties[g.p].get('active', True), '해산되지 않음')


def list_tests(vm):
    for c, k in itertools.product((2, 3, 4), range(4)):
        g = G(vm); vm.s('omcs_od_cmd', c); vm.s('omcs_od_kind', k); p0 = vm.N['p'].index('p_town_1'); ca, vi, en = (vm.N['p'].index(x) for x in ('p_castle_1', 'p_village_1', 'p_salt_mine'))
        for i in range(p0, en):
            vm.parties.setdefault(i, dict(pt=-1, slots={}, pris={})); vm.pos[i] = (i * 37) % 101; vm.party_fac[i] = FOE if i % 3 == 0 else g.w.psf
        g.out(0); want = [i for i in range(p0, en) if k == 0 or k == (1 if i < ca else 2 if i < vi else 3)]; want = [i for i in want if c != 4 or vm.party_fac[i] == g.w.psf]; want = sorted(want, key=lambda i: (vm.pos[i], i))[:60]; vm.run('omcs_od_list', 0); n = vm.regs[0]; got = [g.d(D.OD_AT + j) for j in range(n)]
        check([vm.pos[i] for i in got] == [vm.pos[i] for i in want] and len(set(got)) == n and all(g.d(D.OD_KEY + j) == vm.pos[i] for j, i in enumerate(got)) and set(got) <= set(i for i in range(p0, en) if c != 4 or vm.party_fac[i] == g.w.psf), f'거점 목록 {c} {k}: {n}')
    g = G(vm); g.out(10); near, far, town, own, lord = g.foe(30), g.foe(51), g.foe(12), g.foe(11, fac=g.w.psf), g.foe(90, fac=g.w.psf, typ=13); edge = g.foe(50)
    for k in D.OWN:
        vm.parties[g.foe(13)]['pt'] = vm.N['pt'].index(k)
    vm.parties[town]['att'] = g.t1; p2 = g.mk(1, 0); vm.s('omcs_od_cmd', 5); vm.run('omcs_od_list', 0); check([g.d(D.OD_AT + j) for j in range(vm.regs[0])] == [near, edge], f'적 목록 {vm.regs[0]}')
    vm.s('omcs_od_cmd', 8); vm.run('omcs_od_list', 0); check([g.d(D.OD_AT + j) for j in range(vm.regs[0])] == [p2, lord], '아군 목록'); vm.parties[g.p]['active'] = False; vm.run('omcs_od_list', 0); check(vm.regs[0] == 0, '군대 없음')
    g = G(vm); g.out(0); L = [g.foe((i * 7) % 41) for i in range(80)]; vm.s('omcs_od_cmd', 5); vm.run('omcs_od_list', 0); check(vm.regs[0] == 60 and [g.d(D.OD_KEY + j) for j in range(60)] == sorted(vm.pos[i] for i in L)[:60], '60개까지 가까운 것만')


def join_tests(base, out):
    """원본과 바뀐 판정을 비교: 우리 군대 틀에서만 :l16이 1."""
    vm = TC.VM(out); ops = vm.scripts[D.JOIN_SCRIPT]; q = next(i for i, (c, x) in enumerate(ops) if TO.REV[c & 0x3FFFFFFF] == 'party_set_slot' and x[1] == 901); ops = ops[:q - 2] + ops[q + 1:]; b4 = TC.VM(base).scripts[D.JOIN_SCRIPT]; k = next(i for i in range(len(b4)) if ops[i] != b4[i]); k -= ops[k][0] != 4 and 1; n = len(ops) - len(b4); check(n == 5 and ops[:k] + ops[k + n:] == b4, '전투 참가 훅은 다섯 연산만 더함')
    for pt, want in ((vm.N['pt'].index(C.PT), 1), (1, 0)):
        g = G(vm); e = g.foe(); vm.parties[e]['pt'] = pt; loc = {2: e, 16: 0}; vm.block(ops, k, k + n, loc, []); check(loc[16] == want, f'전투 참가 {pt}')


def banner_tests(base, out):
    vm = TC.VM(out); pt = [vm.N['pt'].index(k) for k in BN.KINDS]
    # 지도 깃발
    g = G(vm); vm.parties[vm.mainp]['banner'] = 77; p1 = g.mk(1, 0); check(vm.parties[p1]['banner'] == 77 and vm.parties[g.p].get('banner', 0) == 0, '새 군대의 깃발'); e = g.foe(); vm.parties[e]['banner'] = 5; q = [g.foe() for _ in pt]
    for x, k in zip(q, pt):
        vm.parties[x]['pt'] = k
    vm.run('omcs_banner_all'); check(all(vm.parties[x]['banner'] == 77 for x in [g.p, p1, *q]) and vm.parties[e]['banner'] == 5, '기사단 부대만 플레이어 깃발'); vm.parties[vm.mainp]['banner'] = 90; g.tick(); check(all(vm.parties[x]['banner'] == 90 for x in [g.p, p1, *q]), '깃발을 바꾸면 1시간 안에 따라감')
    vm.parties[vm.mainp]['banner'] = 91; vm.run('omcs_load'); check(vm.parties[g.p]['banner'] == 91, '로드 때')
    # 기사단 순찰대의 세력: 국가 상태가 바뀌면 따라가고, 전투 중이거나 다른 부대면 그대로
    for kind, bat, pk, want in ((O.OP_PT, -1, 0, None), (O.OP_PT, -1, ALLY, ALLY), (O.OP_PT, 4, 0, FOE), (O.OP_PT, 0, 0, None), (C.PT, -1, 0, FOE), ('pt_stronghold_patrol', -1, 0, FOE)):
        g = G(vm); e = g.foe(); vm.parties[e].update(pt=vm.N['pt'].index(kind), battle=bat); vm.s('players_kingdom', pk); vm.run('omcs_banner_all'); check(vm.party_fac[e] == (g.w.psf if want is None else want), f'순찰대 세력 {kind} {bat} {pk}: {vm.party_fac[e]}')
    # 중립 세력 관계를 플레이어와 같게(2026-12-05 사용자 요청): 군대 세력(플레이어 왕국, 용병·봉신이면 소속 왕국)과 왕국이 아닌 세력의 관계를 플레이어 관계로
    F = vm.N['fac'].index; NOL, CAS, KN, DF, PF = F('fac_noldor_elves'), F('fac_noldor_castle'), F('fac_player_knights'), F('fac_jatu'), F('fac_player_faction')
    EDGE = [F(x) for x in ('fac_custom_knights_1', 'fac_custom_knights_7', 'fac_militia', 'fac_noble_refugees', 'fac_kingdoms_end')]; check(vm.N['fac'][-1] == 'fac_noble_refugees', f'관계 맞춤 범위 끝이 마지막 세력 {vm.N["fac"][-1]}')
    for pk in (0, ALLY):
        g = G(vm); vm.s('players_kingdom', pk); tf = g.w.psf if pk == 0 else ALLY
        vm.relation = {(PF, NOL): 30, (NOL, PF): 30, (tf, NOL): -40, (NOL, tf): -40, (PF, CAS): 50, (tf, CAS): -10, (PF, KN): 100, (tf, KN): 0, (PF, DF): 20, (tf, DF): -20}
        vm.fslots[(DF, BN.DFES_ON)] = 1
        # 건너뛰는 세력과 범위 양 끝(OSO2-T08)
        for k_, f_ in enumerate(EDGE):
            vm.relation[(PF, f_)] = 60 + k_; vm.relation[(tf, f_)] = -60 - k_
        vm.run('omcs_banner_all')
        got = [vm.relation[(tf, f_)] for f_ in EDGE]; check(got == [-60, -61, 62, 63, -64], f'관계 맞춤 {pk}: custom_knights_1·7은 그대로, militia·noble_refugees(양 끝)는 맞춤, kingdoms_end(바로 앞)는 그대로 {got}')
        check(vm.relation[(tf, NOL)] == 30 and vm.relation[(NOL, tf)] == 30, f'관계 맞춤 {pk}: 군대 세력과 놀도르 = 플레이어 관계 30 ({vm.relation[(tf, NOL)]})')
        check(vm.relation[(tf, CAS)] == -10 and vm.relation[(tf, KN)] == 0 and vm.relation[(tf, DF)] == -20, f'관계 맞춤 {pk}: 놀도르 성·기사단 세력·DFES 국가는 그대로')
        check(vm.relation.get((tf, tf), 0) == 0, f'관계 맞춤 {pk}: 자기 자신은 건드리지 않음')
        vm.fslots.pop((DF, BN.DFES_ON), None)
    # 기사단 부대가 하나도 없으면 맞추지 않는다(OSO·OMCS를 안 쓰는 용병·봉신의 왕국 정치를 건드리지 않음)
    vm.relation = {(PF, NOL): 30, (ALLY, NOL): -40}; vm.s('players_kingdom', ALLY)
    own = [vm.N['pt'].index(k) for k in BN.KINDS]; off = {x: d.get('active', True) for x, d in vm.parties.items() if d.get('pt', -1) in own}
    for x in off:
        vm.parties[x]['active'] = False
    vm.run('omcs_banner_all'); check(vm.relation[(ALLY, NOL)] == -40, f'기사단 부대가 없으면 관계를 맞추지 않음 (끈 부대 {len(off)})')
    for x, a in off.items():
        vm.parties[x]['active'] = a
    vm.s('players_kingdom', 0); vm.relation = {}
    # 전투 문장: 더한 연산만 실행해 :l2(문장을 빌릴 인물)를 본다
    ops = vm.scripts[BN.MESH_SCRIPT]; b4 = TC.VM(base).scripts[BN.MESH_SCRIPT]; n = len(ops) - len(b4); i = next(i for i in range(len(b4) + 1) if ops[:i] == b4[:i] and ops[i + n:] == b4[i:] and TO.REV[ops[i][0] & 0x3FFFFFFF] == 'try_begin' and TO.REV[ops[i + n - 1][0] & 0x3FFFFFFF] == 'end_try'); check(n > 0, '문장 훅')
    P0 = vm.trp['trp_player']
    for nm, agent, troop, part, kw, want in [('군대', 7, -1, 0, {}, P0), ('순찰대', 7, -1, 1, {}, P0), ('관리인 순찰대', 7, -1, 2, {}, P0), ('적', 7, -1, None, {}, 555), ('파티 없음', 8, -1, 0, {}, 555), ('빠른 전투', 7, -1, 0, dict(quick=1), 555), ('멀티', 7, -1, 0, dict(multi=True), 555), ('지휘관 초상', -1, 'c', 0, {}, P0), ('영주 초상', -1, 'k', 0, {}, 555), ('끝난 파티', 7, -1, 0, dict(dead=1), 555)]:
        g = G(vm); e = g.foe(); vm.parties[e]['pt'] = 1 if part is None else pt[part]; vm.agents = {7: e, 8: -1}; vm.multi = kw.get('multi', False); vm.s('g_is_quick_battle', kw.get('quick', 0)); vm.parties[e]['active'] = not kw.get('dead'); loc = {0: agent, 1: {'c': g.w.c0 + 3, 'k': vm.trp['trp_knight_1_1']}.get(troop, troop), 2: 555}; vm.block(ops, i, i + n, loc, []); check(loc[2] == want, f'문장 {nm}: {loc[2]}')
    vm.multi = False


def ui_tests(out):
    vm = TC.VM(out); TM.load_items(out, vm); S = {}; T = vm.trp
    for f, name, ops in pa.walk(out):
        if f == 'presentations' and name in U.NEW_PRSNT:
            S.setdefault(name, []).append(ops)
    menu = {}
    for f, name, ops in pa.walk(out):
        if f == 'menus' and name.startswith(A.MENU + '.'):
            menu.setdefault(name.split('_mt_')[1], []).append(ops)
    ov = lambda k: vm.tslots[(T[O.STORE], k)]  # noqa: E731

    def load(n):
        vm.overlays.clear(); vm.ovpos.clear(); vm.ovsize.clear(); vm.ovflag.clear(); vm.ovrow.clear(); vm.next_ov = 0; vm.opened = []; vm.closed = False; vm.ops(S[n][0]); x = TO.overlaps(vm); check(not x, f'{n} 겹침 {x[:4]}')
        for b in TO.boxes(vm):
            check(b[1] >= 0 and b[2] <= 1000 and b[3] >= 0 and b[4] <= 750, f'{n} 화면 밖 {b}')
        if n == KO.TARGET and not vm.opened:
            empty = any(o[1] == '고를 수 있는 목표가 없습니다.' for o in vm.overlays.values())
            sym, fb = TO.foot_sym(vm)
            check(sym and [b[0] for b in fb] == (['뒤로'] if empty else ['명령', '뒤로']), f'F09 목표 수별 하단 바 {fb}')
        return [o[1] for o in vm.overlays.values() if o[1]]
    click = lambda n, k, p2=0: vm.ops(S[n][2], ov(k), p2)  # noqa: E731
    say = lambda s: vm.overlays[ov(s)][1]  # noqa: E731
    B = {n: KO.UO + k for k, (_, n) in enumerate(KO.BTN)}; st = KO.UO + len(KO.BTN)
    g = G(vm); vm.s('omcs_sel', 0); t = load(KO.ORDERS); check('현재 명령: 없음, 목표: -' in t and '병력: 50/50명' in t and len([b for b in KO.BTN if KO.LABEL[b[1]] in t]) == 15, f'명령 화면 {t}')
    check('자율 작전' in t and not [x for x in t if 'AI' in x], f'DSN-53 군사 명령 화면의 버튼 이름에 AI가 없다(수정 지시서 7) {[x for x in t if "AI" in x or "자율" in x]}')
    # 수정 지시서 7 추가 작업 DSN-53(나): 명령 버튼 12개와 자율 작전·명령 취소(모두 높이 40)의 글 좌우 여백 12 이상. 아이콘은 자기 버튼과 3~8, 앞 열 버튼과 6 이상.
    # 버튼끼리 겹치지 않고, 4열 버튼의 오른쪽 끝 950 이하, 1열 아이콘의 왼쪽 끝 54 이상. 버튼 가운데 높이는 앞과 같다(행마다 492 - 84 x 행, 아래 줄 232)
    gb = [b for b in TO.game_buttons(vm) if b[3] > 100]; ic = [b for b in TO.mesh_boxes(vm) if b[0].startswith('아이콘') and 190 < b[3] < 520]; r53 = []
    for b in gb:
        own_ = [i_ for i_ in ic if i_[3] < b[4] and i_[4] > b[3] and i_[2] <= b[1] + 1]; i_ = max(own_, key=lambda x_: x_[2]) if own_ else None
        prev_ = [p[2] for p in gb if p[3] == b[3] and p[2] <= b[1]]
        r53.append((b[0], round(TO.btn_slack(b[0], b[2] - b[1], b[4] - b[3]), 1), b[4] - b[3], (b[3] + b[4]) / 2, None if i_ is None else round(b[1] - i_[2], 1), None if i_ is None or not prev_ else round(i_[1] - max(prev_), 1)))
    lap53 = [(p[0], q[0]) for n_, p in enumerate(gb) for q in gb[n_ + 1:] if not (p[2] <= q[1] or q[2] <= p[1] or p[4] <= q[3] or q[4] <= p[3])]
    check(len(gb) == len(ic) == 14 and all(r[1] >= 12 and r[2] == 40 and r[4] is not None and 3 <= r[4] <= 8 and (r[5] is None or r[5] >= 6) for r in r53)
          and sorted({r[3] for r in r53}) == [232, 324, 408, 492] and not lap53 and max(b[2] for b in gb) <= 950 and min(i_[1] for i_ in ic) >= 54 and not TO.overlaps(vm) and not TO.zone_hits(vm),
          f'DSN-53(나) 군사 명령 버튼(이름, 글 여백, 높이, 가운데 높이, 아이콘~자기 버튼, 앞 버튼~아이콘) {[r for r in r53 if r[1] < 12 or r[2] != 40 or r[4] is None or not 3 <= r[4] <= 8 or (r[5] is not None and r[5] < 6)][:4]}, '
          f'버튼 {len(gb)}·아이콘 {len(ic)}, 겹침 {lap53[:2]}, 오른쪽 끝 {max(b[2] for b in gb)}, 아이콘 왼쪽 끝 {min(i_[1] for i_ in ic)}')
    for n, beh in ((1, 10), (13, 0)):
        g = G(vm); g.out(); vm.s('omcs_sel', 0); load(KO.ORDERS); click(KO.ORDERS, B[n]); check(vm.opened == [KO.ORDERS] and g.rec()[0] == n and any('명령을 내렸습니다' in m for m in vm.msgs), f'버튼 {n}')
    t = load(KO.ORDERS); check('현재 명령: 긴급 후퇴, 목표: -' in t and '상태: 후퇴' in t, '명령 표시'); click(KO.ORDERS, B[0]); check(g.rec()[0] == 0 and vm.opened == [KO.ORDERS], '취소'); load(KO.ORDERS); click(KO.ORDERS, B[0]); check(say(st) == '내린 명령이 없습니다.', '취소할 것 없음')
    for n, why in ((6, 8), (7, 9)):
        load(KO.ORDERS); click(KO.ORDERS, B[n]); check(say(st) == KO.WHY[why] and vm.opened == [], f'거부 문구 {n}')
    click(KO.ORDERS, B[-1]); check(vm.opened == ['prsnt_omcs_ai'], '자율 작전'); load(KO.ORDERS); click(KO.ORDERS, B[-2]); check(vm.opened == [KA.ARMY], '뒤로'); vm.parties[g.p]['battle'] = 4; load(KO.ORDERS)
    for n in (1, 2, 9, 10, 0):
        click(KO.ORDERS, B[n]); check(say(st) == KO.WHY[2] and vm.opened == [], f'전투 중 {n}')
    vm.parties[g.p]['active'] = False; load(KO.ORDERS); check(KA.ARMY in vm.opened, '군대 없음')
    # ---- 목표
    X = KO.UT; g = G(vm); vm.s('omcs_sel', 0); p = vm.N['p']; p0, en = p.index('p_town_1'), p.index('p_salt_mine')
    for i in range(p0, en):
        vm.parties.setdefault(i, dict(pt=-1, slots={}, pris={})); vm.pos[i] = i; vm.party_fac[i] = g.w.psf
    g.out(0); vm.s('players_kingdom', g.w.psf); vm.fslots[(g.w.psf, 11)] = g.w.player; vm.fslots[(g.w.psf, 21)] = 0
    for n in KO.TARGETED:
        load(KO.ORDERS); click(KO.ORDERS, B[n]); check(vm.opened == [KO.TARGET] and vm.g('omcs_od_cmd') == n and vm.g('omcs_od_sel') == -1, f'목표 화면 {n}')
        t = load(KO.TARGET)
        empty = '고를 수 있는 목표가 없습니다.' in t
        check(f'목표 고르기: {D.NAMES_CMD[n]}' in t and (ov(X + KO.ROWS + 4) == -1) == empty, f'목표 제목과 명령 상태 {n}')
        if empty:
            check(vm.g('omcs_od_sel') == -1 and not say(X + KO.ROWS + 6), 'F09 빈 목록 선택 요구 없음')
        else:
            r0 = g.rec()
            click(KO.TARGET, X + KO.ROWS + 4)
            check(g.rec() == r0 and vm.opened == [] and '목표를 고르' in say(X + KO.ROWS + 6), f'DSN-13 고르지 않고 명령 {n}')
        load(KO.TARGET); check((ov(X + KO.ROWS + 1) != -1) == (n == 3) and (ov(KO.TAB) != -1) == (n in (2, 3, 4)), f'목표 버튼 {n}')
    vm.s('omcs_od_cmd', 3); t = load(KO.TARGET); check(f'60개 (1/{-(-60 // KO.ROWS)}쪽)' in ' '.join(t) and f'순찰 반경: {D.RADII[vm.g("omcs_od_rad")]}' in t, f'목표 쪽 {t[:6]}')
    nn = [vm.ovpos[k] for k, o_ in vm.overlays.items() if o_[1] and '가까운 순서' in o_[1]]; check(TO.right_end(vm, '가까운 순서') == [934] and nn == [(934, 631)], f'DSN-35 목표 건수는 필터 상자 안 오른쪽 위에 오른쪽 정렬 {nn}')
    click(KO.TARGET, X + KO.ROWS + 3); check(vm.g('omcs_od_page') == 1, '다음 쪽'); load(KO.TARGET); click(KO.TARGET, X + 12 - KO.ROWS); check(vm.g('omcs_od_sel') == p0 + 12 and vm.opened == [KO.TARGET], '줄 고르기'); t = load(KO.TARGET); check(f'고른 목표: {p[p0 + 12]}' in t and ov(X + KO.ROWS + 4) != -1, '고른 목표')
    for _ in range(4):
        load(KO.TARGET); b = vm.g('omcs_od_rad'); click(KO.TARGET, X + KO.ROWS + 1); check(vm.g('omcs_od_rad') == (b + 1) % 4, '반경')
    load(KO.TARGET); click(KO.TARGET, KO.TAB + 1); check(vm.g('omcs_od_kind') == 1 and vm.g('omcs_od_page') == 0, '보기')
    # 최종 검수 OMCS-C04: 종류·소유 탭을 바꾸면 선택도 비운다(바뀐 목록에 없는 목표로 명령이 나가지 않게)
    t = load(KO.TARGET); check(vm.g('omcs_od_sel') == -1 and not any('고른 목표' in x for x in t), f'OMCS-C04: 종류 탭을 바꿔도 선택이 남음 {vm.g("omcs_od_sel")}')
    r0 = g.rec(); click(KO.TARGET, X + KO.ROWS + 4); check(g.rec() == r0 and vm.opened == [] and '목표를 고르' in say(X + KO.ROWS + 6), f'OMCS-C04·DSN-13: 탭을 바꾼 뒤 고르지 않고 명령 {g.rec()}')
    click(KO.TARGET, KO.TAB + 0); load(KO.TARGET); click(KO.TARGET, X + KO.ROWS + 3); load(KO.TARGET); click(KO.TARGET, X + 12 - KO.ROWS); check(vm.g('omcs_od_sel') == p0 + 12, '다시 고르기')
    vm.s('omcs_od_rad', 2); load(KO.TARGET); click(KO.TARGET, X + KO.ROWS + 4); check(g.rec() == (3, p0 + 12, 15, 3) and vm.opened == [KO.ORDERS], f'명령 실행 {g.rec()}'); t = load(KO.ORDERS); check(f'현재 명령: 지역 순찰, 목표: {p[p0 + 12]}' in t, '순찰 표시')
    vm.s('omcs_od_cmd', 4); vm.party_fac[p0 + 12] = FOE; load(KO.TARGET); click(KO.TARGET, X + KO.ROWS + 4); check(say(X + KO.ROWS + 6) == KO.WHY[7] and g.rec()[0] == 3, '그 사이 무효'); click(KO.TARGET, X + KO.ROWS + 5); check(vm.opened[-1:] == [KO.ORDERS], '뒤로'); vm.s('omcs_od_cmd', 5); t = load(KO.TARGET); check('고를 수 있는 목표가 없습니다.' in t, '빈 목록'); e = g.foe(12); t = load(KO.TARGET); check(any('병력 40, 거리 12' in x for x in t), f'적 줄 {t}')
    # ---- 목표 소유 필터(OSO_22): 1 우리 나라, 2 내 영지, 3 다른 나라. 빈 영주는 -1(trp_player = 0)
    s3 = vm.trp[C.S3]; g = G(vm); vm.s('omcs_sel', 0)
    for i in range(p0, en):
        vm.parties.setdefault(i, dict(pt=-1, slots={}, pris={}))['slots'][O.LORD_SLOT] = -1; vm.pos[i] = i; vm.party_fac[i] = g.w.psf
    vm.party_fac[p0 + 3] = FOE; vm.parties[p0 + 4]['slots'][O.LORD_SLOT] = vm.trp['trp_player']; vm.s('omcs_od_cmd', 2); vm.s('omcs_od_kind', 0)
    got = lambda: [vm.tslots[(s3, D.OD_AT + k)] for k in range(vm.tslots.get((s3, D.OD_N), 0))]  # noqa: E731
    vm.tslots[(s3, D.OD_OWN)] = 3; vm.run('omcs_od_list', 0); check(got() == [p0 + 3], f'소유 필터: 다른 나라 {got()[:4]}')
    vm.tslots[(s3, D.OD_OWN)] = 2; vm.run('omcs_od_list', 0); check(got() == [p0 + 4], f'소유 필터: 내 영지 {got()[:4]}')
    vm.tslots[(s3, D.OD_OWN)] = 1; vm.run('omcs_od_list', 0); check(p0 + 3 not in got() and p0 + 4 in got() and len(got()) == D.OD_MAX, '소유 필터: 우리 나라')
    vm.tslots[(s3, D.OD_OWN)] = 0; vm.run('omcs_od_list', 0); check(p0 + 3 in got(), '소유 필터: 전체')
    vm.s('omcs_od_sel', p0 + 12); load(KO.TARGET); click(KO.TARGET, KO.TAB + 4 + 3); check(vm.tslots.get((s3, D.OD_OWN)) == 3 and vm.g('omcs_od_page') == 0, '소유 탭')
    check(vm.g('omcs_od_sel') == -1, f'OMCS-C04: 소유 탭을 바꿔도 선택이 남음 {vm.g("omcs_od_sel")}')
    # ---- 들어오는 길
    g = G(vm); vm.s('omcs_sel', 0); load(KA.ARMY); click(KA.ARMY, KA.UM + [b for b, _ in KA.BTN].index('order')); check(vm.opened == [KO.ORDERS], '군대 상세 → 명령'); load(K.DETAIL); click(K.DETAIL, K.UD + 3); check(vm.opened == [KO.ORDERS], '지휘관 상세 → 명령'); g.cmd(1); vm.s('omcs_sel', 1); load(K.DETAIL); click(K.DETAIL, K.UD + 3); check(say(K.UD + 11) == KO.WHY[1], '군대 없는 지휘관')
    g = G(vm); vm.s('omcs_remote', 1); load(U.HQ); click(U.HQ, U.U + 2); check(vm.opened == [KA.ARMIES], '야영 본부 → 명령'); vm.s('omcs_sel', 0); vm.s('omcs_remote', 1); load(KO.ORDERS); click(KO.ORDERS, B[1]); check(g.rec()[0] == 1, '야영지에서도 명령')
    g = G(vm); vm.s('omcs_sel', 0); vm.parties[g.p]['battle'] = 0; check(vm.cond(menu['follow'][0]), '만남: 추종 보임'); vm.jumped = []; vm.ops(menu['follow'][1]); check(g.rec()[0] == 1 and vm.jumped == ['leave_encounter', 'change_screen_return'], '만남: 추종'); vm.opened = []; vm.ops(menu['order'][1]); check(vm.opened == [KO.ORDERS] and vm.g('omcs_cp_back') == 1, '만남: 명령'); g.w.a(0, C.A_FLAG, 1); check(not vm.cond(menu['follow'][0]), '만남: 유지비 부족이면 추종 없음')


def main():
    if TC.SRC is None:
        raise SystemExit('사용: py -I -X utf8 tools/wbmerge/test_omcs_order.py <체인 출력의 base16>')
    tmp = tempfile.mkdtemp(prefix='omcs_order_'); out, base = os.path.join(tmp, 'out'), os.path.join(tmp, 'base'); lay = json.load(open(P.DEF_LAYOUT, encoding='utf-8')); P.build(TC.SRC, out, lay); P.build(TC.SRC, base, dict(base=lay['base'], vars=lay['vars'][:1]), features=False)
    N0 = TO.load_names(TC.SRC); u, kn = A.units(TC.SRC, N0); TA.UN.extend(u); TA.KNOWN.update(kn)

    def vmof(d):
        vm = TC.VM(d); TM.load_items(d, vm); return vm
    parts = [order_tests, list_tests]
    print('[1] 명령'); order_tests(vmof(out)); print('[2] 목록'); list_tests(vmof(out)); print('[3] 전투 참가'); join_tests(base, out); banner_tests(base, out); print('[4] 화면'); ui_tests(out)
    print('[5] 변이'); quiet[0] = True; B = {**D.scripts(), **A.scripts(TC.SRC, N0), **C.scripts()}; n0 = len(bad)
    muts = [('omcs_od_list', f'!eq :l11 {O.OP_PT}', 'eq 0 0', 1), ('omcs_target_ok', '!eq :l14 :l13', 'eq 0 1', 0), ('omcs_target_ok', 'ge :l11 0', 'eq 0 1', 0), ('omcs_target_ok', '!ge :l11 0', 'eq 0 1', 0), ('omcs_target_ok', 'party_is_active :l3', 'eq 0 0', 0), ('omcs_order_set', 'eq :l2 :l8', 'eq 0 1', 0), ('omcs_order_set', 'assign :l4 7', 'assign :l4 0', 0), ('omcs_order_set', 'party_set_slot :l8 4 0', 'assign :l99 0', 0),
            ('omcs_order_set', 'call_script omcs_army_tick :l0 :l8', 'assign :l99 0', 0), ('omcs_order_check', f'ge :l4 {C.FLAG_FROZEN}', 'eq 0 1', 0), ('omcs_order_check', 'eq :l4 1', 'eq 0 1', 0), ('omcs_order_check', 'eq :l6 0', 'eq 0 0', 0), ('omcs_order_check', f'!eq :l5 {C.MODE_KING}', 'eq 0 1', 0), ('omcs_order_stop', 'party_set_ai_behavior :l1 0', 'assign :l99 0', 0),
            ('omcs_order_run', 'call_script omcs_release :l1', 'assign :l99 0', 0), ('omcs_order_run', 'call_script omcs_enter :l1 :l4', 'assign :l99 0', 0), ('omcs_order_run', 'eq :l9 :l4', 'eq 0 1', 0), ('omcs_order_run', f'ge :l4 {O.VILLAGE_FROM}', 'eq 0 1', 0), ('omcs_order_run', 'eq :l9 :l13', 'eq 0 1', 0), ('omcs_order_run', 'eq :l7 0', 'eq 0 1', 0), ('omcs_order_run', 'gt :l8 10', 'eq 0 1', 0),
            ('omcs_refuge', f'party_slot_eq :l6 {O.BESIEGED_SLOT} -1', 'eq 0 0', 0), ('omcs_refuge', 'gt :l9 0', 'ge :l9 0', 0), ('omcs_fac_sync', 'party_set_faction :l1 :l2', 'assign :l99 0', 0), ('omcs_army_tick', 'call_script omcs_order_run :l0 :l1', 'assign :l99 0', 0), ('omcs_army_tick', 'eq :l4 0', 'ge :l4 0', 0),
            ('omcs_validate', 'call_script omcs_order_stop :l1', 'assign :l99 0', 0), ('omcs_tick', 'call_script omcs_fac_sync :l1 :l3', 'assign :l99 0', 0), ('omcs_order_clear', 'party_set_slot :l2 4 0', 'assign :l99 0', 0),
            ('omcs_od_add', 'gt :l9 :l1', 'eq 0 1', 1), ('omcs_od_add', 'ge :l1 :l4', 'eq 0 1', 1), ('omcs_od_list', '!gt :l8 40', 'eq 0 0', 1), ('omcs_od_list', '!ge :l10 0', 'eq 0 0', 1), ('omcs_od_list', '!eq :l3 :l1', 'eq 0 0', 1), ('omcs_od_list', '!eq omcs_od_kind :l4', 'eq 0 1', 1), ('omcs_od_list', '!ge :l7 1', 'eq 0 1', 1)]
    for k, a, b, part in muts:
        assert a in B[k], (k, a)
        d = os.path.join(tmp, 'm'); old = P.BODIES.get(k); P.BODIES[k] = [b if x == a else x for x in B[k]]; TC.fast(out, d, k)
        if old is None:
            del P.BODIES[k]
        else:
            P.BODIES[k] = old
        caught = False
        try:
            parts[part](vmof(d)); caught = len(bad) > n0
        except (AssertionError, KeyError, IndexError, StopIteration, ValueError, RuntimeError, RecursionError):
            caught = True
        del bad[n0:]; shutil.rmtree(d, ignore_errors=True)
        if not caught:
            print('  변이를 잡지 못함:', k, a); bad.append(f'변이 {k} {a}'); n0 += 1
    TO.zone_sweep(check, 'test_omcs_order', danger=('명령 취소', '긴급 후퇴')); shutil.rmtree(tmp, ignore_errors=True); print('결과:', '통과' if not bad else f'실패 {len(bad)}건'); sys.exit(bool(bad))


if __name__ == '__main__':
    main()
