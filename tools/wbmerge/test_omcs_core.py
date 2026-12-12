"""OMCS 기반(P24) 시험. py -I -X utf8 test_omcs_core.py [16단계 출력]

1 항등: 구간 변환만 한 출력과 비교해 바뀐 블록이 정해진 훅뿐. 2 해석기: 초기화, 설정 파일, 국가 상태, 열기 조건, 무결성(일부러 깨뜨린 상태마다),
동결·해제, 요약, 정리, 화면(문구·버튼·겹침·이동). 3 변이: 무결성 검사를 하나씩 빼면 2가 잡는다."""
import os
import re
import shutil
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, '..', 'pctf'))
SRC = sys.argv[1] if len(sys.argv) > 1 else None      # 16단계 뒤(체인 출력의 base16)
sys.argv = sys.argv[:1]
import json  # noqa: E402
import test_oso as TO  # noqa: E402
import oso_patch as O  # noqa: E402
import omcs_patch as P  # noqa: E402
import omcs_core as C  # noqa: E402
import omcs_ui as U  # noqa: E402
import omcs_army as OA  # noqa: E402
import omcs_lord as OL  # noqa: E402
import omcs_growth as OX  # noqa: E402
import phase0_audit as pa  # noqa: E402
from wbfmt import read_lines, load_names  # noqa: E402
from port_items import PortError  # noqa: E402
import omcs_vm as XT  # noqa: E402

bad = []
quiet = [False]


def check(c, m):
    if not c:
        bad.append(m)
        if not quiet[0] and len(bad) <= 40:
            print('  실패:', m)


class VM(TO.VM):
    def run(self, name, *args):
        if name == 'lift_siege':
            self.parties[self.ix(args[0])]['slots'][O.BESIEGED_SLOT] = -1; self.lifted = getattr(self, 'lifted', 0) + 1; return
        if name == 'village_set_state':
            self.parties[self.ix(args[0])]['slots'][35] = args[1]; return
        if name == 'give_center_to_lord':
            self.given.append((self.ix(args[0]), self.ix(args[1]))); self.parties[self.ix(args[0])]['slots'][7] = self.ix(args[1]); return
        if name in ('troop_set_title_according_to_faction', 'update_troop_notes', 'calculate_troop_ai', 'setup_party_meeting'):
            self.asked = getattr(self, 'asked', []) + [(name, *map(self.ix, args))]; return
        super().run(name, *args)

    def extra(self, n, a, v, loc):
        return XT.extra(self, n, a, v, loc)

    def extra_cond(self, n, a, v):
        return XT.extra_cond(self, n, a, v)

    def reset(self):
        XT.reset(self); super().reset(); self.given = []; self.hurt = set(); self.health = {}
        if 'omcs_cfg_default' in getattr(self, 'scripts', {}):
            super().run('omcs_cfg_default')
        self.calls = []


class W:
    """시험 세계: 불사조 기사단장, 군사 본부 1등급, 요새와 도시 2개."""
    def __init__(self, vm):
        self.vm = vm; T, N = vm.trp, vm.N
        self.kn = T['trp_phoenix_knight']; self.dr = T['trp_phoenix_squire']; self.sol = T['trp_mercenary_swordsman']; self.c0 = T[C.C0]
        self.s1, self.s2, self.s3 = (T[x] for x in (C.S1, C.S2, C.S3)); self.sh = N['p'].index(O.SH); self.t1 = N['p'].index('p_town_1'); self.t2 = self.t1 + 1
        self.pt = N['pt'].index(C.PT); self.psf = N['fac'].index(C.PSF); self.player = T['trp_player']; self.pf = N['fac'].index('fac_player_faction')   # 관계 맞춤(omcs_banner.rel_sync)이 군대 세력 관계를 이 세력 관계로 맞춘다

    def new(self, n=0):
        vm = self.vm; self.kf = TO.world(vm, self.kn); vm.s('oso_version', O.VERSION); vm.s('oso_lv_barracks', 1); vm.s('oso_lv_warhq', 1)
        for i in range(C.N_CMD):
            vm.tslots[(self.c0 + i, 8)] = -1; vm.tslots[(self.c0 + i, 10)] = -1; vm.fac_of[self.c0 + i] = self.kf; vm.flags[self.c0 + i] = 16
        vm.s('omcs_version', 1); vm.run('omcs_init2'); vm.s('players_kingdom', 0); vm.day = 10; vm.hours = 240
        for p in (self.sh, self.t1, self.t2):
            vm.parties[p] = dict(pt=-1, slots={7: -1}, pris={}); vm.pos[p] = {self.sh: 0, self.t1: 40, self.t2: 25}[p]; vm.party_fac.setdefault(p, self.psf)
        vm.members[self.sh] = {}; vm.companions[self.sh] = 0
        for i in range(n):
            self.army(i)
        vm.msgs = []
        return vm

    def a(self, i, k, v=None):
        key = (self.s2, 100 + 64 * i + k)
        if v is not None:
            self.vm.tslots[key] = v
        return self.vm.tslots.get(key, 0)

    def c(self, i, k, v=None):
        key = (self.s1, 100 + 32 * i + k)
        if v is not None:
            self.vm.tslots[key] = v
        return self.vm.tslots.get(key, 0)

    def g(self, i, k, v=None):
        key = (self.s3, 100 + 16 * i + k)
        if v is not None:
            self.vm.tslots[key] = v
        return self.vm.tslots.get(key, 0)

    def party(self, i, n=50, born=100, pid=None):
        vm = self.vm; pid = pid or max([*vm.parties, 1000]) + 1
        vm.parties[pid] = dict(pt=self.pt, slots={C.BORN_SLOT: born}, pris={}); vm.members[pid] = {self.c0 + i: 1, self.sol: n, self.kn: 5, self.dr: 10}; vm.companions[pid] = n + 16
        vm.wounded[(pid, self.sol)] = 3; vm.party_fac[pid] = self.psf; vm.pos[pid] = 30
        return pid

    def army(self, i, **kw):
        pid = self.party(i, **kw); self.c(i, C.C_STATE, C.CS_ARMY); self.c(i, C.C_ORDER, self.kn); self.a(i, C.A_PARTY, pid); self.a(i, C.A_BORN, kw.get('born', 100)); self.vm.tslots[(self.c0 + i, 10)] = pid
        return pid

    def lord(self, i):
        self.vm.s('players_kingdom', self.psf); self.vm.fslots[(self.psf, 11)] = self.player; self.vm.fslots[(self.psf, 21)] = 0
        self.c(i, C.C_LORD, 1); self.vm.tslots[(self.c0 + i, 2)] = 2; self.vm.fac_of[self.c0 + i] = self.psf; self.vm.parties[self.a(i, 0)]['slots'][0] = 13

    def val(self):
        self.vm.run('omcs_validate'); return self.vm.regs[0]


def core_tests(out):
    vm = VM(out); w = W(vm)
    # ---- 초기화
    w.new(); check(vm.g('omcs_version') == 2 and all(w.a(i, C.A_GROUP) == -1 for i in range(60)) and all(w.g(g, C.G_LEADER) == -1 for g in range(12)), '초기화 2')
    vm.s('omcs_budget', 77); w.a(0, C.A_GROUP, 3); vm.run('omcs_init2'); check(vm.g('omcs_budget') == 77 and w.a(0, C.A_GROUP) == 3, '초기화가 두 번 돌았다')
    vm.files = {}; vm.s('omcs_version', 0); vm.run('omcs_load'); check(vm.g('omcs_version') == 2 and vm.tslots[(w.c0 + 5, 154)] == -1, 'omcs_load(새 게임)')
    # ---- 설정
    vm.files = {'omcsconfig': {'r4 cost': 10 ** 9, 'r0 base': 60}}; vm.run('omcs_cfg_load')
    check((vm.g('omcs_c_r4_cost'), vm.g('omcs_c_r0_base'), vm.g('omcs_c_r1_wage')) == (10000000, 60, 1000), '설정 읽기(자름, 기본값)'); vm.files = {}
    # ---- 국가 상태 표
    for nm, kw, want in [('무소속', dict(), (3, w.psf)), ('국왕', dict(players_kingdom=w.psf, lead=1), (0, w.psf)), ('반란', dict(players_kingdom=w.psf, lead=0), (1, w.psf)), ('세력 비활성', dict(players_kingdom=w.psf, lead=1, st=2), (3, w.psf)),
                         ('봉신', dict(players_kingdom=19, player_has_homage=1), (1, 19)), ('용병', dict(players_kingdom=19), (2, 19)), ('병사 복무', dict(players_kingdom=19, freelancer_state=1), (3, w.psf))]:
        w.new(); vm.fslots[(w.psf, 11)] = w.player if kw.pop('lead', 0) else 555; vm.fslots[(w.psf, 21)] = kw.pop('st', 0)
        for k, v in kw.items():
            vm.s(k, v)
        vm.run('omcs_mode'); check((vm.regs[0], vm.regs[1]) == want, f'국가 상태 {nm}: {vm.regs[0]}, {vm.regs[1]}')
    # ---- 열기 조건
    for nm, kw, want in [('가능', {}, 0), ('꺼짐', {'omcs_off': 1}, 1), ('OSO 꺼짐', {'oso_off': 1}, 2), ('본부 없음', {'oso_lv_warhq': 0}, 3), ('재건', {O.REBUILD_VAR: 5}, 4)]:
        w.new(); [vm.s(k, v) for k, v in kw.items()]; vm.run('omcs_avail'); check(vm.regs[0] == want, f'열기 {nm}: {vm.regs[0]}')
        vm.opened = []; vm.s('omcs_remote', 1); vm.run('oso_open_omcs'); check(vm.opened == ([U.HQ] if want == 0 else []) and vm.regs[0] == want, f'oso_open_omcs {nm}')
        check(vm.g('omcs_remote') == (0 if want == 0 else 1) and (want == 0) == (vm.strs.get(0, '') == ''), f'열기 문구 {nm}: {vm.strs.get(0)}')
    # ---- OSO_18 성채 내보내기·가져오기: 군사 예산
    w.new(); vm.s('omcs_budget', 777); vm.run('oso_ei_ext', 1, 0); check(vm.regs[0] == 777, '내보낼 군사 예산')
    vm.s('omcs_budget', O.FUNDS_CAP - 100); vm.run('oso_ei_ext', 2, 500); check(vm.regs[0] == 100, '군사 예산 몫은 상한까지')
    vm.s('omcs_off', 1); vm.run('oso_ei_ext', 2, 500); check(vm.regs[0] == 0, 'OMCS가 꺼져 있으면 군사 예산 몫 0'); vm.s('omcs_off', 0)
    vm.s('omcs_budget', 10); vm.run('oso_ei_ext', 3, 40); check(vm.g('omcs_budget') == 50 and vm.regs[0] == 40, '군사 예산에 넣기')
    # ---- 무결성: 정상 상태는 건드리지 않는다
    w.new(3); w.lord(1); b4 = dict(vm.tslots); check(w.val() == 0, f'정상인데 고침 {vm.regs[0]}')
    check({k: v for k, v in vm.tslots.items() if v} == {k: v for k, v in b4.items() if v} and not vm.removed and not vm.given, '정상 상태를 바꿈')
    w.new(); check(w.val() == 0, '지휘관 0명')
    # 1 파티 없음·틀·선두·생성 시각
    for nm, fn in [('없어짐', lambda p: vm.parties[p].update(active=False)), ('틀', lambda p: vm.parties[p].update(pt=1)), ('선두', lambda p: vm.members.update({p: {w.sol: 5}})), ('시각', lambda p: vm.parties[p]['slots'].update({C.BORN_SLOT: 999})), ('빈 파티', lambda p: vm.members.update({p: {}}))]:
        for st, hook in ((C.CS_WAIT, lambda: None), (C.CS_PRISONER, lambda: vm.tslots.update({(w.c0, 8): 5})), (C.CS_WOUNDED, lambda: vm.hurt.add(w.c0))):
            w.new(1); p = w.a(0, 0); w.a(0, C.A_CMD, 3); w.a(0, C.A_TARGET, w.t1); w.a(0, C.A_GROUP, 2); w.a(0, C.A_FLAG, 2); fn(p); hook(); n = w.val()
            if nm == '시각':      # 선두가 맞는 파티: 기록을 지운 뒤 다시 잇는다
                check(n >= 2 and w.a(0, 0) == p and w.a(0, 1) == vm.parties[p]['slots'][C.BORN_SLOT] == 240 and w.c(0, 0) == C.CS_ARMY and vm.tslots[(w.c0, 10)] == p, f'1 {nm}: 다시 잇기 {n}')
            else:
                check(n >= 1 and w.a(0, 0) == 0 and w.a(0, 1) == 0 and w.c(0, 0) == st and vm.tslots[(w.c0, 10)] == -1 and w.a(0, C.A_FLAG) == 0, f'1 {nm} 상태 {w.c(0, 0)} != {st}')
            check(w.a(0, C.A_CMD) == 0 and w.a(0, C.A_TARGET) == 0 and w.a(0, C.A_GROUP) == -1, f'1 {nm}: 명령·그룹을 지움'); check(w.val() == 0, f'1 {nm}: 두 번째는 0')
    w.new(1); w.c(0, 0, 9); check(w.val() >= 1 and w.c(0, 0) == C.CS_ARMY, '상태 값 범위'); w.new(); w.c(4, 0, -2); check(w.val() >= 1 and w.c(4, 0) == C.CS_WAIT, '상태 값 범위(군대 없음)')
    w.new(1); vm.tslots[(w.c0, 10)] = 77; check(w.val() == 1 and vm.tslots[(w.c0, 10)] == w.a(0, 0), '슬롯 10')
    w.new(); w.c(2, 0, C.CS_PRISONER); check(w.val() == 0 and w.c(2, 0) == C.CS_WAIT, '풀려난 포로 = 대기'); w.c(3, 0, C.CS_RETIRE); w.val(); check(w.c(3, 0) == C.CS_RETIRE, '퇴역 처리 중은 그대로')
    # 2 한 파티에 두 지휘관
    w.new(2); p = w.a(0, 0); w.a(1, 0, p); w.a(1, 1, 100); n = w.val(); check(n >= 1 and w.a(0, 0) == p and w.a(1, 0) != p and w.a(1, 0) > 0, f'2 두 지휘관: {w.a(0, 0)}, {w.a(1, 0)}')      # 1번은 자기 파티를 되찾는다
    # 3 기록에 없는 파티
    w.new(); w.c(6, 0, C.CS_WAIT); p = w.party(6); check(w.val() == 1 and w.a(6, 0) == p and w.c(6, 0) == C.CS_ARMY and vm.tslots[(w.c0 + 6, 10)] == p and w.a(6, 1) == 240, '3 다시 잇기'); check(w.val() == 0, '3 두 번째 0')
    w.new(); p = w.party(7); vm.parties[p]['pris'] = {w.dr: 4}; check(w.val() == 1 and not vm.parties[p].get('active', True), '3 빈 자리의 부대 없앰')
    check(vm.members[w.sh] == {w.sol: 50, w.kn: 5, w.dr: 10} and vm.wounded.get((w.sh, w.sol)) == 3 and vm.parties[w.sh]['pris'] == {w.dr: 4}, f'3 병력·부상·포로 보존 {vm.members[w.sh]}')
    w.new(); p = w.party(7); vm.parties[p]['battle'] = 5; check(w.val() == 0 and vm.parties[p].get('active', True), '3 전투 중이면 그대로')
    w.new(); p = w.party(7); del vm.members[p][w.c0 + 7]; check(w.val() == 1 and not vm.parties[p].get('active', True) and vm.members[w.sh][w.sol] == 50, '3 선두 영웅 없음')
    w.new(); p = w.party(7); vm.members[p][vm.trp['trp_player']] = 1; w.val(); check(vm.parties[p].get('active', True), '3 다른 영웅이 있으면 파티를 남김')
    w.new(1); w.c(0, 0, 0); p = w.a(0, 0); check(w.val() >= 1 and not vm.parties[p].get('active', True) and w.a(0, 0) == 0 and vm.tslots[(w.c0, 10)] == -1, '3 빈 자리인데 기록된 파티')
    w.new(2); q = w.party(0); p = w.a(0, 0); w.val(); check(w.a(0, 0) == p and not vm.parties[q].get('active', True), '3 같은 지휘관의 둘째 파티')
    # 4 영주 표시
    for nm, fn in [('슬롯 2 없음', lambda: vm.tslots.update({(w.c0, 2): 0})), ('표시 없음', lambda: w.c(0, C.C_LORD, 0)), ('세력', lambda: vm.fac_of.update({w.c0: 19})), ('표시 값', lambda: w.c(0, C.C_LORD, 2))]:
        w.new(1); w.lord(0); vm.parties[w.t1]['slots'][7] = w.c0; vm.party_fac[w.t1] = w.psf; fn(); n = w.val(); p = w.a(0, 0)
        check(n >= 1 and w.c(0, C.C_LORD) == 0 and vm.tslots[(w.c0, 2)] == 0 and vm.fac_of[w.c0] == vm.party_fac[w.sh] and vm.given == [(w.t1, w.player)] and vm.parties[p]['slots'][0] == 0 and vm.tslots[(w.c0, 10)] == p and vm.party_fac[p] == w.psf, f'4 {nm}: {n} {vm.given}')
        check(w.val() == 0, f'4 {nm} 두 번째 0')
    w.new(1); w.lord(0); vm.parties[w.a(0, 0)]['active'] = False; n = w.val(); check(w.c(0, C.C_LORD) == 1 and vm.tslots[(w.c0, 2)] == 2, '4 파티를 잃은 영주는 해임하지 않음')
    # 5 영지
    w.new(1); vm.s('players_kingdom', w.psf); vm.parties[w.t2]['slots'][7] = w.c0 + 3; vm.party_fac[w.t2] = w.psf; check(w.val() == 1 and vm.given == [(w.t2, w.player)], '5 영주 아닌 지휘관의 영지')
    w.new(1); vm.s('players_kingdom', w.psf); vm.parties[w.t2]['slots'][7] = w.c0; vm.party_fac[w.t2] = 25; check(w.val() == 1 and vm.given == [] and vm.parties[w.t2]['slots'][7] == -1, '5 다른 세력의 거점은 소유자만 비움')
    w.new(1); vm.parties[w.t2]['slots'][7] = vm.trp['trp_knight_1_1']; check(w.val() == 0 and vm.parties[w.t2]['slots'][7] == vm.trp['trp_knight_1_1'], '5 다른 영주의 영지는 그대로')
    # 6 그룹
    w.new(3); w.g(2, 0, 1); w.g(2, C.G_LEADER, 0); [w.a(i, C.A_GROUP, 2) for i in range(3)]; w.c(2, C.C_RANK, 3); check(w.val() == 0, '6 정상')
    vm.parties[w.a(0, 0)]['active'] = False; w.val(); check(w.g(2, C.G_LEADER) == 2 and w.g(2, 0) == 1 and w.a(0, C.A_GROUP) == -1, f'6 지도자 교체 {w.g(2, C.G_LEADER)}')
    [vm.parties[w.a(i, 0)].update(active=False) for i in (1, 2)]; w.val(); check(w.g(2, 0) == 0 and all(w.a(i, C.A_GROUP) == -1 for i in range(3)) and w.val() == 0, '6 해산')
    w.new(2); w.a(0, C.A_GROUP, 5); w.a(1, C.A_GROUP, 99); check(w.val() == 2 and w.a(0, C.A_GROUP) == w.a(1, C.A_GROUP) == -1, '6 없는 그룹')
    # 7 명령 목표
    foe, ally = 25, 19
    for cmd, tgt, rel, ok in [(1, 0, 0, 1), (2, 't', -5, 1), (2, 0, 0, 0), (3, 't', 0, 1), (4, 't', 1, 1), (4, 't', -1, 0), (5, 'p', -1, 1), (5, 'p', 0, 0), (5, 9999, -1, 0), (6, 't', -1, 1), (6, 't', 0, 0), (7, 't', -1, 1), (7, 't', 3, 0), (7, 0, 0, 0),
                              (8, 'p', 1, 1), (8, 9999, 1, 0), (9, 0, 0, 1), (10, 0, 0, 1), (11, 0, 0, 1), (12, 0, 0, 1), (14, 0, 0, 0), (-1, 0, 0, 0)]:
        w.new(1); e = w.party(3); vm.parties[e]['pt'] = 1; vm.party_fac[e] = foe; vm.party_fac[w.t2] = foe; vm.relation[(w.psf, foe)] = rel; vm.relation[foe] = rel
        w.a(0, C.A_CMD, cmd); w.a(0, C.A_TARGET, {'t': w.t2, 'p': e}.get(tgt, tgt)); w.a(0, C.A_RADIUS, 4); w.a(0, C.A_STATE, 5); n = w.val()
        check((n == 0 and w.a(0, C.A_CMD) == cmd and w.a(0, C.A_STATE) == 5) if ok else (n == 1 and w.a(0, C.A_CMD) == w.a(0, C.A_TARGET) == w.a(0, C.A_RADIUS) == w.a(0, C.A_STATE) == 0), f'7 명령 {cmd} 목표 {tgt} 관계 {rel}: {n}')
    w.new(1); w.c(5, 0, C.CS_WAIT); w.a(5, C.A_CMD, 10); check(w.val() == 1 and w.a(5, C.A_CMD) == 0, '7 군대 없는 지휘관의 명령')
    # ---- 동결
    for kw, want in (({'omcs_off': 1}, 1), ({'oso_off': 1}, 1), ({O.REBUILD_VAR: 9}, 6)):
        w.new(3); w.lord(2); vm.parties[w.a(1, 0)]['battle'] = 4; [vm.s(k, v) for k, v in kw.items()]; vm.party_fac[w.sh] = w.kf; vm.run('omcs_tick'); p = [w.a(i, 0) for i in range(3)]
        check(vm.g('omcs_frozen') == want and vm.parties[p[0]].get('beh') == 1 and vm.parties[p[0]]['obj'] == w.sh and w.a(0, C.A_FLAG) == 2, f'동결 {kw}')
        check('beh' not in vm.parties[p[1]] and 'beh' not in vm.parties[p[2]], '동결: 전투 중·영주는 그대로')
        vm.pos[p[0]] = 1; vm.run('omcs_tick'); check(vm.parties[p[0]]['beh'] == 0 and vm.parties[p[0]]['ini'] == 0, '요새 도착 = 대기')
        [vm.s(k, 0) for k in kw]; vm.run('omcs_tick'); check(vm.g('omcs_frozen') == 0 and w.a(0, C.A_FLAG) == 0 and vm.parties[p[0]]['beh'] == 0 and vm.parties[p[0]]['ini'] == 100, '동결 해제')
        vm.parties[p[0]].pop('att', None); vm.pos[p[0]] = 30; vm.parties[p[0]]['beh'] = 3; vm.run('omcs_tick'); check(vm.parties[p[0]]['beh'] == 3, '평상시에는 손대지 않음')
    w.new(1); vm.s('omcs_off', 1); vm.party_fac[w.sh] = w.kf; vm.relation[(w.psf, w.kf)] = vm.relation[(w.pf, w.kf)] = -10; vm.run('omcs_tick'); check(vm.parties[w.a(0, 0)]['obj'] == w.t2, f'적대 요새: 가장 가까운 우호 거점 {vm.parties[w.a(0, 0)]["obj"]}')
    # ---- 요약
    w.new(3); w.c(9, 0, C.CS_WAIT); w.a(1, C.A_STATE, 3); vm.run('omcs_summary'); got = [vm.tslots[(w.s3, C.SUM + k)] for k in range(6)]; check(got == [4, 3, 195, 45, 1, 2], f'요약 {got}')
    w.new(1); w.c(0, C.C_LORD, 1); vm.run('omcs_summary'); got = [vm.tslots[(w.s3, C.SUM + k)] for k in (4, 5)]; check(got == [1, 0], f'R2-C16 영주 군대의 요약(작전 중, 대기) {got}')
    # ---- 정리
    w.new(3); w.lord(1); vm.parties[w.t1]['slots'][7] = w.c0 + 1; vm.party_fac[w.t1] = w.psf; w.c(8, 0, C.CS_PRISONER); vm.tslots[(w.c0 + 8, 8)] = w.t2; vm.parties[w.t2]['pris'] = {w.c0 + 8: 1}; w.g(0, 0, 1); w.a(0, C.A_GROUP, 0); w.g(0, C.G_LEADER, 0)
    vm.s('omcs_budget', 500); vm.s('oso_funds', 100); p = [w.a(i, 0) for i in range(3)]; vm.run('omcs_cleanup')
    check(vm.regs[0] == 0 and vm.members[w.sh] == {w.sol: 150, w.kn: 15, w.dr: 30} and not any(vm.parties[x].get('active', True) for x in p) and vm.parties[w.t2]['pris'] == {} and vm.given == [(w.t1, w.player)], '정리: 병력·포로·영지')
    check(all(w.c(i, k) == 0 for i in range(60) for k in range(32)) and all(w.a(i, k) == (-1 if k == C.A_GROUP else 0) for i in range(60) for k in range(64)) and w.g(0, 0) == 0, '정리: 기록')
    check((vm.g('omcs_budget'), vm.g('oso_funds'), vm.g('omcs_off')) == (0, 600, 1) and all(vm.tslots.get((w.c0 + i, 2), 0) == 0 and vm.tslots[(w.c0 + i, 10)] == -1 and vm.tslots[(w.c0 + i, 8)] == -1 for i in (0, 1, 2, 8)), '정리: 예산·슬롯·끔')
    w.new(2); vm.parties[w.a(0, 0)]['battle'] = 3; p = w.a(0, 0); vm.s('omcs_budget', 50); vm.run('omcs_cleanup'); check(vm.regs[0] == 1 and w.a(0, 0) == p and w.c(1, 0) == 0 and vm.g('omcs_off') == 0 and vm.g('omcs_budget') == 50, '정리: 전투 중이면 남김')


def ui_tests(out):
    vm = VM(out); w = W(vm); S = {}
    for f, name, ops in pa.walk(out):
        if f == 'presentations' and (name in U.NEW_PRSNT or name in (O.SETTINGS, O.HQ, O.CH.PRSNT)):
            S.setdefault(name, []).append(ops)
    ov = lambda k: vm.tslots[(vm.trp[O.STORE], k)]  # noqa: E731

    def load(n):
        vm.overlays.clear(); vm.ovpos.clear(); vm.ovsize.clear(); vm.ovflag.clear(); vm.next_ov = 0; vm.opened = []; vm.closed = False
        vm.ops(S[n][0]); x = TO.overlaps(vm); check(not x, f'{n} 겹침 {x}')
        for b in TO.boxes(vm):
            check(n == O.SETTINGS or b[1] >= 0 and b[2] <= 1000 and b[3] >= 0 and b[4] <= 750, f'{n} 화면 밖 {b}')
        return [o[1] for o in vm.overlays.values() if o[1]]
    OPEN = U.OPEN
    for rem, mode, lv in ((0, 0, 1), (0, 3, 5), (1, 0, 3), (1, 1, 2)):
        w.new(2); vm.s('oso_lv_warhq', lv); vm.s('omcs_remote', rem); vm.s('omcs_budget', 1000000000); vm.s('oso_funds', 1000000000); vm.s('oso_suspended', 1)
        if mode == 0:
            w.lord(0)
        elif mode == 1:
            vm.s('players_kingdom', 19); vm.s('player_has_homage', 1)
        t = load(U.HQ); nm = ['독립 왕국', '봉신', '용병', '무소속'][mode]
        for s in ('군사 지휘 본부', f'국가 상태: {nm}', f'군사 본부 {lv}등급 (모집 계급: {O.CMD_RANKS[lv - 1]}까지)', '지휘관 숙소 0등급', '지휘관 2/60명', '군대 2개', '총 병력 130명', '정예 병력 30명', f'작전 중 {int(mode == 0)}개', f'대기 중 {2 - int(mode == 0)}개', '군사 예산 1000000000 디나르', '유지비 부족: 새 모집과 승급을 할 수 없습니다'):
            check(s in t, f'본부 문구 {s}')
        for i, (k, name, where) in enumerate(U.BUTTONS):
            want = f'{name}: 아직 열리지 않은 화면입니다.'
            if where != 'any' and rem:
                want = f'{name}: 요새에서만 할 수 있습니다.'
            elif where == 'king' and mode:
                want = f'{name}: 독립 왕국의 국왕일 때만 할 수 있습니다.'
            vm.ops(S[U.HQ][2], ov(U.U + i))
            if k in OPEN and not (rem and where != 'any') and not (where == 'king' and mode):
                check(vm.opened == [OPEN[k]], f'{name} 화면 열기 {vm.opened}'); vm.opened = []; continue
            check(vm.overlays[ov(U.U + 6)][1] == want and not vm.opened and not vm.closed, f'{name}({rem}, {mode}): {vm.overlays[ov(U.U + 6)][1]}')
            check(TO.text_width(want) < 900, '상태 줄 폭')
        for how in ('버튼', 'Esc'):
            vm.opened = []; vm.closed = False
            if how == '버튼':
                vm.ops(S[U.HQ][2], ov(U.U + 7))
            else:
                vm.key = 1; vm.ops(S[U.HQ][1]); vm.key = None
            check((vm.opened == [] and vm.closed) if rem else (vm.opened == [O.HQ] and not vm.closed), f'본부 {how}({rem})')
    w.new(); vm.s('oso_lv_warhq', 0); load(U.HQ); check(vm.closed or vm.duration == 0, '본부 0등급이면 닫힘')
    # 야영 선택지
    cond, cons = [ops for f, n, ops in pa.walk(out) if n == f'{P.CAMP_MENU}.{P.CAMP_OPT}']
    w.new(); check(vm.cond(cond), '야영 선택지 보임'); vm.ops(cons); check(vm.opened == [U.HQ] and vm.g('omcs_remote') == 1, '야영 선택지 결과')
    for kw in ({'omcs_off': 1}, {'oso_lv_warhq': 0}, {'oso_off': 1}, {O.REBUILD_VAR: 3}):
        w.new(); [vm.s(k, v) for k, v in kw.items()]; check(not vm.cond(cond), f'야영 선택지 숨김 {kw}')
    # OSO 본부 → 군사 지휘
    w.new(); load(O.HQ); vm.ops(S[O.HQ][2], ov(O.WAR_UI)); check(vm.opened == [U.HQ], '본부의 군사 지휘 버튼')
    w.new(); vm.s('oso_lv_warhq', 0); load(O.HQ); st = ov(20); vm.ops(S[O.HQ][2], ov(O.WAR_UI)); check(vm.opened == [] and vm.overlays[st][1] == '군사 본부가 없습니다 (시설에서 1등급 이상 건설).', '본부 0등급 안내')
    # OSO 설정 → OMCS 설정
    w.new(); t = load(O.SETTINGS); check('군사 지휘 설정' in t, 'OSO 설정 버튼'); vm.ops(S[O.SETTINGS][2], ov(U.ENTRY_SLOT)); check(vm.opened == [U.SETTINGS], 'OSO 설정에서 열기')
    for off in (0, 1):
        w.new(2); vm.s('omcs_off', off); t = load(U.SETTINGS); s = U.SET_UI; check(vm.overlays[ov(s)][2] == 1 - off, '체크박스'); check({'군사 지휘 정리', '수치 설정', '완료'} <= set(t), '설정 버튼')
        vm.ops(S[U.SETTINGS][2], ov(s), off); check(vm.g('omcs_off') == 1 - off, '체크박스 이벤트')
    w.new(2); load(U.SETTINGS); vm.ops(S[U.SETTINGS][2], ov(s + 3)); check(vm.opened == [O.SETTINGS], '완료')
    # 치트 사용 칸(OSO2-U03): 기사단 요새 설정 화면과 같은 값을 본다
    w.new(2); t = load(U.SETTINGS); check('치트 사용' in t and '치트' not in t and not TO.overlaps(vm) and vm.overlays[ov(s + 4)][2] == 0, f'치트 사용 칸만 {TO.overlaps(vm)}')
    vm.ops(S[U.SETTINGS][2], ov(s + 4), 1); check(vm.g('oso_cheat') == 1 and vm.opened == [U.SETTINGS], '칸을 켜면 다시 엶')
    t = load(U.SETTINGS); check(t.count('치트') == 1 and not TO.overlaps(vm) and vm.overlays[ov(s + 4)][2] == 1, f'치트 버튼 {TO.overlaps(vm)}')
    vm.opened = []; vm.ops(S[U.SETTINGS][2], ov(s + 5)); check(vm.opened == ['prsnt_oso_cheat'], f'군사 지휘 설정 → 치트 {vm.opened}')
    [vm.s(v, 1) for v in O.CH.VARS_FILE]; vm.ops(S[U.SETTINGS][2], ov(s + 4), 0); check(vm.g('oso_cheat') == 0 and not any(vm.g(v) for v in O.CH.VARS_FILE), '끄면 치트가 모두 꺼짐')
    load(U.SETTINGS); vm.ops(S[U.SETTINGS][2], ov(s + 1)); check(vm.opened == [U.CONFIG], '수치 설정')
    load(U.SETTINGS); vm.ops(S[U.SETTINGS][2], ov(s + 2)); check(vm.g('oso_confirm') == U.CF_CLEAN, '정리 확인 요청'); t = load(U.SETTINGS); check(any('지휘관 2명과 군대 2개' in x for x in t) and '완료' not in t, f'확인 패널 {t}')
    vm.ops(S[U.SETTINGS][2], ov(O.CONFIRM_SLOTS[1])); check(vm.g('oso_confirm') == 0 and w.c(0, 0) == C.CS_ARMY, '취소')
    vm.s('oso_confirm', U.CF_CLEAN); load(U.SETTINGS); vm.key = 1; vm.ops(S[U.SETTINGS][1]); vm.key = None; check(vm.g('oso_confirm') == 0 and vm.opened == [U.SETTINGS] and w.c(0, 0) == C.CS_ARMY, 'Esc = 취소')
    vm.s('oso_confirm', U.CF_CLEAN); load(U.SETTINGS); vm.ops(S[U.SETTINGS][2], ov(O.CONFIRM_SLOTS[0])); check(vm.g('oso_confirm') == 0 and w.c(0, 0) == 0 and vm.msgs[-1:] == ['군사 지휘를 모두 정리했습니다.'] and vm.g('omcs_off') == 1, '정리 실행')
    # 수치 설정
    w.new(); vm.files = {}; vm.tslots[(vm.trp[O.STORE], O.CFG_PAGE_SLOT)] = 0
    for pg in range(5):
        t = load(U.CONFIG); check(f'{O.CMD_RANKS[pg]} ({pg + 1}/10쪽)' in t and '군사 지휘 수치 설정' in t and all(lab in t for *_, lab in C.FIELDS), f'설정 {pg + 1}쪽')
        # 수정 지시서 3 DSN-28: OSO 수치 설정과 같은 배치(기본값 두 버튼은 하단 바의 완료 양옆, 안내문은 알림 구역 오른쪽)
        sym, fb = TO.foot_sym(vm); nt = [vm.ovpos[k] for k, o_ in vm.overlays.items() if o_[1] and o_[1].startswith('바꾼 값은')]
        check(sym and [(b[0], (b[1] + b[2]) / 2) for b in fb] == [('이 쪽 기본값', 260), ('모두 기본값', 500), ('완료', 740)] and not TO.zone_hits(vm) and nt == [(O.NOTE_X, 140)], f'DSN-28 군사 지휘 수치 설정 {pg + 1}쪽: 하단 바 {fb}, 안내 {nt}, 구역 {TO.zone_hits(vm)[:2]}')
        vm.ops(S[U.CONFIG][2], ov(O.CFG_UI), 33); check(vm.g(f'omcs_c_r{pg}_base') == 33 and vm.files['omcsconfig'][f'r{pg} base'] == 33, '설정 값 저장')
        if pg < 4:
            vm.ops(S[U.CONFIG][2], ov(O.CFG_UI + 21))
    vm.ops(S[U.CONFIG][2], ov(O.CFG_UI + 22)); load(U.CONFIG); check(TO.popup_up(vm) and TO.foot_band(vm) == 0, f'DSN-29 수치 설정 확인 패널: 하단 바 띠가 보인다({TO.foot_band(vm)})'); vm.ops(S[U.CONFIG][2], ov(O.CONFIRM_SLOTS[0])); check(vm.g('omcs_c_r4_base') == 500 and vm.g('omcs_c_r3_base') == 33, '이 쪽 기본값')
    load(U.CONFIG); check(TO.foot_band(vm) == O.INK_BAR[1], 'DSN-29 평소에는 하단 바 띠가 보인다')
    # 수정 지시서 3 DSN-19: 이 쪽 기본값도 모두 기본값과 같은 위험 버튼 색(왼쪽 아이콘도 붉은색). DSN-34: 제목 아이콘 = 군사 지휘 설정의 '수치 설정' 버튼 아이콘
    check(TO.text_color(vm, '이 쪽 기본값') == [TO.DANGER] and TO.text_color(vm, '모두 기본값') == [TO.DANGER] and sorted((n_, c_) for n_, _, _, c_ in TO.icons(vm) if n_ in ('reset', 'clear')) == [('clear', TO.ICON_RED), ('reset', TO.ICON_RED)],
          f"DSN-19 OMCS 수치 설정의 기본값 버튼 색 {TO.text_color(vm, '이 쪽 기본값')} {TO.text_color(vm, '모두 기본값')}")
    ti = TO.title_icon(vm); load(U.SETTINGS); bi = [n_ for n_, x_, y_, _ in TO.icons(vm) if (x_, y_) == (357, 344)]; check(ti == bi == ['settings'], f'DSN-34 OMCS 수치 설정의 제목 아이콘 {ti} = 진입 버튼 아이콘 {bi}'); load(U.CONFIG)
    vm.ops(S[U.CONFIG][2], ov(O.CFG_UI + 24)); check(vm.opened == [U.SETTINGS], '설정 완료')
    # 수정 지시서 3 DSN-12: 치트 화면의 아래 버튼 줄(자금·관계와 퀘스트·예산): 문구 양옆 여백(넓힌 '기사단 관계와 퀘스트'는 10 이상, 그 밖은 8 이상), 버튼과 아이콘이 서로 겹치지 않고 상자(50~950) 안
    load(O.CH.PRSNT); row = TO.game_buttons(vm, O.CH.BTN_Y); ic = [b for b in TO.mesh_boxes(vm) if b[0].startswith('아이콘 ') and b[3] == O.CH.BTN_Y + 5]; seq = sorted(row + ic, key=lambda b: b[1])
    check([b[0] for b in row] == ['기사단 자금 +100만', '기사단 관계와 퀘스트', '군사 예산 +100만'] and len(ic) == 3 and all(TO.btn_slack(b[0], b[2] - b[1]) >= (10 if '퀘스트' in b[0] else 8) for b in row)
          and all(p[2] <= q[1] for p, q in zip(seq, seq[1:])) and seq[0][1] >= 50 and seq[-1][2] <= 950, f'DSN-12 치트 버튼 줄 {[(b[0], b[1], b[2], round(TO.btn_slack(b[0], b[2] - b[1]), 1)) for b in row]} 아이콘 {[(b[1], round(b[2], 1)) for b in ic]}')
    check('osoconfig' not in vm.files, 'OSO 설정 파일을 건드리지 않음')
    # 수정 지시서 3의 4절: OMCS 문구. g_ = 지휘관 이름 표(이름 '파티마'는 용어가 아니다)
    QM = TO.oso_strings(out, 'qstr_omcs_'); badm = lambda *ws: sorted(k for k, v in QM.items() if not k.startswith('g_') and any(w in v for w in ws))  # noqa: E731
    check(len(QM) > 300 and not badm('세요'), f'DSN-22b OMCS 문구의 -세요 {badm("세요")}')
    check(not badm('이전 쪽', '다음 쪽') and QM['ps_pg'] == '다음', f'DSN-21e 쪽 넘김 버튼 이름 {badm("이전 쪽", "다음 쪽")}')
    check(QM['mb_home'] == QM['ob_home'] == QM['ge_9'] == QM['oc_9'] == '요새로 복귀' and not badm('요새로 귀환'), f"DSN-21a 군대 상세·군사 명령·그룹 명령의 버튼 이름 {QM['mb_home']} / {QM['ob_home']} / {QM['ge_9']}")
    check((QM['au_re0'], QM['au_re1'], QM['au_au2'], QM['au_au0']) == ('켬', '끔', '자동', '끔'), f"DSN-54(수정 지시서 7. 앞 DSN-21b) 자동 후퇴의 켜기/끄기 표기 {QM['au_re0']} / {QM['au_re1']}")
    check(QM['ob_ai'] == QM['au_title'] == '자율 작전' and not [k for k in QM if k.startswith('ob_') and 'AI' in QM[k]], f"DSN-53 군사 명령의 자율 작전 버튼 이름 {QM['ob_ai']}")
    check('저장됩니다 (모든' in QM['cfg_note'], f"DSN-22d {QM['cfg_note']}")
    rows_ = {k: QM[k] for k in ('gl_row', 'al_row', 'gd_row', 'gp_row', 'ld_row', 'ls_row', 'ot_rowp')}
    check(QM['db_equip'] == QM['gr_title'] == '지휘관 장비' and QM['db_lord'] == '영주 신분' and QM['rk_now'].startswith('현재 계급') and '(현재 ' in QM['rk_hq'] and not badm('지금 계급', '(지금 ')
          and QM['s_idle'] == '대기' and '강습에 필요한 전투력' in QM['co_6'] and all(re.search(r', 병력 \{reg\d\}(/\{reg\d\})?,', v) for v in rows_.values()),
          f"DSN-39 OMCS 이름과 서식 {QM['db_equip']} / {QM['db_lord']} / {QM['rk_now']} / {QM['rk_hq']} / {QM['s_idle']} / {QM['co_6']} / {rows_}")
    check(not badm('인벤토리', '파티', '캠프', 'PCTF 병종', '성채', '돌아가기'), f'DSN-41·40a·21 OMCS 문구의 용어 {badm("인벤토리", "파티", "캠프", "PCTF 병종", "성채", "돌아가기")}')


def cfg_page_tests():
    """수정 지시서 5 OMCS-C05: 수치 설정의 쪽이 쪽 제목 표를 넘으면 멈춘다(넘는 쪽은 OSO 시설 이름이 제목으로 나온다)."""
    P_ = P.P_; f = getattr(U, 'check_cfg_pages', None); check(f is not None, 'OMCS-C05: omcs_ui.check_cfg_pages가 없다')
    pages = sorted({x[5] for x in P_}); check(len(P_) == 118 and pages == list(range(10)), f'OMCS-C05 준비: 매개변수 {len(P_)}개, 쪽 {pages}')
    if f:
        check(f(P_) == 10 == len(U.CFG_TITLES), f'OMCS-C05: 지금 표는 10쪽이고 통과해야 한다 {f(P_)}')
        check(f(P_ + [('fake_x', 0, 0, 1, '가짜', 9)]) == 10, 'OMCS-C05: 마지막 쪽에 줄이 느는 것은 통과')
    for nm, call in (('검사 함수', lambda q: f(q)), ('화면 생성', lambda q: U.presentations(q, None, None))):
        try:
            call(P_ + [('fake_x', 0, 0, 1, '가짜', 10)]); check(False, f'OMCS-C05: 한 쪽이 더 생긴 가짜 표인데 멈추지 않음({nm})')
        except PortError as e:
            check('쪽' in str(e), f'OMCS-C05: 다른 까닭으로 멈춤({nm}) {e}')
        except Exception as e:  # noqa: BLE001
            check(False, f'OMCS-C05: 한 쪽이 더 생긴 가짜 표에서 PortError가 아닌 것으로 끝남({nm}) {type(e).__name__}')


def identity_tests(base, out):
    A, B = (TO.blocks(x) for x in (base, out))
    hooks = {('scripts', n, 1) for n in ('game_start', 'wse_savegame_loaded', 'oso_daily', 'oso_open_omcs', 'oso_set_ext_w', 'oso_set_ext_r', 'oso_ei_ext', 'oso_ps_ext', 'oso_settle', 'game_event_party_encounter', 'let_nearby_parties_join_current_battle', 'agent_troop_get_banner_mesh', *OL.HOOKS, *OX.HOOKS)} | {('menus', m, 1) for m in (O.MENU, *OX.MENUS)} | {('presentations', O.SETTINGS, 1), ('presentations', O.SETTINGS, 3), ('presentations', O.CHEAT, 1), ('presentations', O.CHEAT, 3)}
    ch = {k for k in A if A[k] != B.get(k)}; tick = [k for k in ch if k[0] == 'simple_triggers']; check(len(tick) == 1 and ch - set(tick) == hooks, f'바뀐 블록 {sorted(ch ^ hooks)}')
    for h in OL.HOOKS:
        a, b = A[('scripts', h, 1)], B[('scripts', h, 1)]; i = next(k for k in range(len(b)) if b[k:k + len(a)] == a); check(i > 4 and len(b) == i + len(a) + 1 and XT.OPC['try_end'] == b[-1][0] if 'try_end' in XT.OPC else i > 4 and len(b) == i + len(a) + 1, f'{h}: 원본을 그대로 감쌈')
    for k in ch - {('scripts', h, 1) for h in OL.HOOKS} - {('scripts', OX.SIM, 1), *(('menus', m, 1) for m in OX.MENUS)} - {('scripts', 'oso_open_omcs', 1), ('scripts', 'oso_ei_ext', 1), ('scripts', 'oso_ps_ext', 1), ('scripts', 'game_start', 1), ('scripts', 'wse_savegame_loaded', 1), ('scripts', 'let_nearby_parties_join_current_battle', 1), ('scripts', 'agent_troop_get_banner_mesh', 1)}:
        check(B[k][:len(A[k])] == A[k], f'{k}: 기존 연산이 앞에 그대로')
    for n in ('game_start', 'wse_savegame_loaded'):
        check(B[('scripts', n, 1)][:-1] == A[('scripts', n, 1)][:-1] and len(B[('scripts', n, 1)]) == len(A[('scripts', n, 1)]), f'{n}: 끝 호출만')
    # P33: 메뉴는 앞에 호출 하나, 자동 전투는 원본 연산의 차례가 그대로 남고 더한 것만 다르다
    for m in OX.MENUS:
        a, b = A[('menus', m, 1)], B[('menus', m, 1)]; check(len(b) == len(a) + 1 and b[1:] == a, f'{m}: 앞에 호출 하나')
    a, b = A[('scripts', OX.SIM, 1)], B[('scripts', OX.SIM, 1)]; k = 0
    for o in b:
        k += k < len(a) and o == a[k]
    check(k == len(a) and len(b) == len(a) + 6, f'자동 전투 훅 {len(b) - len(a)}')
    new = {(f, n) for f, n, _ in B if (f, n, 1) not in A}
    check(new == {('scripts', n) for n in P.SCRIPTS[1:]} | {('presentations', n) for n in U.NEW_PRSNT} | {('menus', f'{P.CAMP_MENU}.{P.CAMP_OPT}')} | {('menus', OA.MENU)} | {('menus', f'{OA.MENU}.mno_omcs_mt_{k}') for k in ('xc', 'info', 'follow', 'order', 'talk', 'leave')}, f'새 블록 {sorted(new)[:5]}')
    Na, Nb = load_names(base), load_names(out)
    for k in Na:
        check(Nb[k][:len(Na[k])] == Na[k], f'이름표 {k}')
    check(Nb['var'][P.BASE:] == P.VARS and Nb['trp'] == Na['trp'], '변수·병종')
    n_tr = lambda d: int(read_lines(os.path.join(d, 'simple_triggers.txt'))[1])  # noqa: E731
    check(n_tr(base) == n_tr(out) == n_tr(SRC), '단순 트리거 수(D8)')
    for f in sorted(os.listdir(base)):
        if f.endswith('.txt') and f not in ('scripts.txt', 'presentations.txt', 'menus.txt', 'simple_triggers.txt', 'quick_strings.txt', 'variables.txt'):
            check(open(os.path.join(base, f), 'rb').read() == open(os.path.join(out, f), 'rb').read(), f'{f}가 바뀜')
    # 지역 변수 128 미만, 같은 화면 슬롯을 OSO가 쓰지 않음
    for k in B:
        if k[1].startswith(('omcs_', 'prsnt_omcs')):
            mx = max([x & ((1 << 56) - 1) for _, g in B[k] for x in g if x > 0 and x >> 56 == 17] or [0]); check(mx < 128, f'{k} 지역 변수 {mx}')


def main():
    if SRC is None:
        raise SystemExit('사용: py -I -X utf8 tools/wbmerge/test_omcs_core.py <체인 출력의 base16>')
    tmp = tempfile.mkdtemp(prefix='omcs_core_'); lay = json.load(open(P.DEF_LAYOUT, encoding='utf-8'))
    base, out = os.path.join(tmp, 'base'), os.path.join(tmp, 'out')
    print('[1] 항등'); P.build(SRC, base, lay and dict(base=lay['base'], vars=lay['vars'][:1]), features=False); P.build(SRC, out, lay); identity_tests(base, out)
    print('[2] 기반'); core_tests(out)
    print('[2] 화면'); ui_tests(out); cfg_page_tests()
    TO.zone_sweep(check, 'test_omcs_core', danger=('군사 지휘 정리',)); print('[3] 변이'); quiet[0] = True; n0 = len(bad); keep = {k: list(v) for k, v in P.BODIES.items()}
    muts = [('omcs_validate', 'assign :l10 1', 'assign :l10 0'), ('omcs_validate', 'call_script omcs_center_back :l1', 'assign :l99 0'), ('omcs_validate', 'call_script omcs_party_home :l1', 'assign :l99 0'),
            ('omcs_validate', 'call_script omcs_order_clear :l1', 'assign :l99 0'), ('omcs_validate', 'party_get_battle_opponent :l3 :l1', 'assign :l3 -1'), ('omcs_validate', 'troop_slot_ge :l2 8 0', 'eq 0 1'),
            ('omcs_validate', 'troop_is_wounded :l2', 'eq 0 1'), ('omcs_validate', 'gt :l12 :l8', 'ge 0 :l12'), ('omcs_army_ok', f'party_slot_eq :l2 {C.BORN_SLOT} :l3', 'eq 0 0'), ('omcs_army_ok', 'eq :l8 :l4', 'eq 0 0'),
            ('omcs_army_ok', f'eq :l6 {C.PT}', 'eq 0 0'), ('omcs_tick', 'eq :l5 1', 'eq 0 1'), ('omcs_tick', '!gt reg0 0', 'eq 0 0'), ('omcs_go_home', '!ge :l9 :l5', 'eq 0 0'), ('omcs_party_home', f'call_script oso_xfer_all :l0 {C.SH}', 'assign :l99 0'),
            ('omcs_party_home', 'eq :l5 0', 'eq 0 0'), ('omcs_lord_release', 'troop_set_slot :l1 2 0', 'assign :l99 0'), ('omcs_cleanup', 'gt :l7 0', 'eq 0 1'), ('omcs_mode', 'eq player_has_homage 1', 'eq 0 1')]
    for k, a, b in muts:
        for q, v in keep.items():
            P.BODIES[q] = list(v)
        assert a in P.BODIES[k], (k, a)
        P.BODIES[k] = [b if x == a else x for x in P.BODIES[k]]; d = os.path.join(tmp, 'm%d' % len(os.listdir(tmp)))
        P.build(SRC, d, lay, features=True) if FULL else fast(out, d, k)
        caught = False
        try:
            core_tests(d); caught = len(bad) > n0
        except (AssertionError, KeyError, IndexError):
            caught = True
        del bad[n0:]
        if not caught:
            print('  변이를 잡지 못함:', k, a); bad.append(f'변이 {k} {a}'); n0 += 1
        shutil.rmtree(d, ignore_errors=True)
    for q, v in keep.items():
        P.BODIES[q] = v
    quiet[0] = False
    print('[4] 오류'); d = os.path.join(tmp, 'again')
    try:
        P.build(out, d, lay); check(False, '두 번 적용')
    except PortError:
        pass
    shutil.rmtree(tmp, ignore_errors=True)
    print('결과:', '통과' if not bad else f'실패 {len(bad)}건'); sys.exit(bool(bad))


FULL = False


def fast(out, d, k):
    """변환을 다시 돌리지 않고 스크립트 하나만 바꾼 사본."""
    from pf_hooks import assemble
    from port_items import KINDS, split_tail
    from wbfmt import block_tokens, write_lines
    os.makedirs(d)
    for f in os.listdir(out):
        if f.endswith('.txt'):
            shutil.copyfile(os.path.join(out, f), os.path.join(d, f))
    m = type('M', (), {})(); m.kinds = dict(KINDS); m.N = load_names(out); p = os.path.join(d, 'scripts.txt'); L, n = split_tail(read_lines(p))
    i = next(x for x, t in enumerate(L) if t.split() == [k, '-1']); L[i + 1] = ' ' + ' '.join(block_tokens(assemble(P.BODIES[k], m, k))) + ' '; write_lines(p, L + [''] * max(n, 1))


if __name__ == '__main__':
    main()
