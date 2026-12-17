"""OMCS 영주(P32) 시험. py -I -X utf8 test_omcs_lord.py [16단계 출력]

임명 조건·효과, 해임(부대 1개, 병력·포로 보존), 새 부대 잇기, 왕국 상실, 명령과 원본 AI의 순서, 원본 스크립트 훅, 영지 목록·배정·회수, 화면, 변이."""
import json
import os
import shutil
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, '..', 'pctf'))
import test_omcs_core as TC  # noqa: E402
import test_omcs_cmd as TM  # noqa: E402
import test_omcs_army as TA  # noqa: E402
import test_omcs_siege as TS  # noqa: E402
import test_oso as TO  # noqa: E402
import oso_patch as O  # noqa: E402
import omcs_patch as P  # noqa: E402
import omcs_core as C  # noqa: E402
import omcs_cmd as M  # noqa: E402
import omcs_army as A  # noqa: E402
import omcs_order as D  # noqa: E402
import omcs_siege as SG  # noqa: E402
import omcs_lord as L  # noqa: E402
import omcs_ui as U  # noqa: E402
import omcs_ui_cmd as K  # noqa: E402
import phase0_audit as pa  # noqa: E402
import pf_hooks as H  # noqa: E402
from wbfmt import TAG_SHIFT  # noqa: E402
from port_items import PortError, OPC  # noqa: E402

bad, quiet = [], [False]
BASE = {}
X = O.BESIEGED_SLOT


def check(c, m):
    if not c:
        bad.append(m)
        if not quiet[0] and len(bad) <= 40:
            print('  실패:', m)


class VM(TC.VM):
    def run(self, name, *args):
        if name == 'party_get_ideal_size':
            self.regs[0] = self.ideal; return
        super().run(name, *args)


class G(TS.G):
    """독립 왕국. 거점: t1 적 도시, t2 우리 도시(25), v 우리 마을, c 적 성. 군대 0은 밖."""
    def __init__(self, vm, **kw):
        super().__init__(vm, **kw); w = self.w; vm.asked = []; vm.marshall = None; vm.tplural[w.c0] = '지휘관'; vm.tnames[w.c0] = '지휘관 경'; vm.hp = vm.N['pt'].index(L.HERO_PT); self.f = vm.N['p']
        for c in (self.t1, self.t2, self.c, self.v):
            vm.parties[c]['slots'].update({7: -1, 35: 0, X: -1})
        vm.s('g_player_court', -1); vm.fslots[(w.psf, 64)] = -1; vm.fslots[(w.psf, 10)] = 77; vm.tslots[(w.player, 13)] = 88; vm.given = []; vm.fslots[(w.psf, 8)] = -1

    def chk(self, i=0):
        self.vm.run('omcs_ld_check', i); return self.vm.regs[0]

    def appoint(self, i=0):
        self.vm.run('omcs_ld_appoint', i); return self.vm.regs[0]

    def dismiss(self, i=0):
        self.vm.run('omcs_ld_dismiss', i); return self.vm.regs[0]

    def give(self, c, i=0):
        self.vm.run('omcs_ld_give', i, c); return self.vm.regs[0]

    def take(self, c, i=0):
        self.vm.run('omcs_ld_take', i, c); return self.vm.regs[0]

    def list(self, m, i=0):
        self.vm.run('omcs_ld_list', i, m); return {self.vm.tslots[(self.w.s3, L.FD + k)] for k in range(self.vm.regs[0])}

    def t(self, k, i=0):
        return self.vm.tslots.get((self.w.c0 + i, k), 0)

    def hero(self, n=40, i=0):
        """원본이 만들어 준 영주 부대."""
        vm, w = self.vm, self.w; p = max([*vm.parties, 1000]) + 1; vm.parties[p] = dict(pt=vm.hp, slots={0: 13}, pris={}); vm.members[p] = {w.c0 + i: 1, w.sol: n}; vm.companions[p] = n + 1; vm.pos[p] = 33; vm.party_fac[p] = w.psf; vm.tslots[(w.c0 + i, 10)] = p; return p


def appoint_tests(vm):
    for nm, fn, why in [('가능', lambda: None, 0), ('꺼짐', lambda: vm.s('omcs_off', 1), 1), ('야영', lambda: vm.s('omcs_remote', 1), 1), ('봉신', lambda: g.mode('vassal'), 2), ('용병', lambda: g.mode('merc'), 2), ('무소속', lambda: g.mode('free'), 2), ('빈 자리', lambda: g.w.c(0, 0, 0), 7), ('퇴역', lambda: g.w.c(0, 0, C.CS_RETIRE), 7), ('이미', lambda: g.w.lord(0), 6), ('포로', lambda: vm.tslots.update({(g.w.c0, 8): 5}), 3), ('포로 상태', lambda: g.w.c(0, 0, C.CS_PRISONER), 3), ('군대 없음', lambda: vm.parties[g.p].update(active=False), 4), ('전투', lambda: vm.parties[g.p].update(battle=5), 5), ('공성', lambda: g.w.a(0, C.A_STATE, 6), 5), ('공성 참여', lambda: g.w.a(0, C.A_STATE, 7), 5)]:
        g = G(vm); fn(); check(g.chk() == why, f'임명 {nm}: {g.chk()}'); n = g.w.c(0, C.C_LORD); check(g.appoint() == why and g.w.c(0, C.C_LORD) == (1 if why == 0 else n), f'임명 실행 {nm}')
        check((vm.fac_of[g.w.c0] == g.w.psf and g.t(2) == 2) == (why in (0, 6)), f'임명 흔적 {nm}')
    for r in range(5):
        g = G(vm); w = g.w; w.c(0, C.C_RANK, r); g.set(3, g.t2, 5); w.a(0, C.A_FLAG, 1); p = g.p; vm.tslots.update({(w.c0, 8): -7, (w.c0, 10): 9999, (w.c0, 55): 4, (w.c0, 52): 9}); vm.party_fac[p] = ALLY; mem = dict(vm.members[p]); vm.level[w.c0] = 30; vm.parties[p]['att'] = g.t2; check(g.appoint() == 0, '임명')
        check((w.c(0, C.C_LORD), g.t(2), g.t(8), g.t(10), g.t(28), g.t(154), g.t(13), g.t(14), g.t(11), g.t(7)) == (1, 2, -1, p, 1, -1, 88, 77, 2500 + 2500 * r, 1000), f'영주 슬롯 {r} {[g.t(k) for k in (2, 8, 10, 28, 154, 13, 14, 11, 7)]}')
        s = vm.parties[p]['slots']; check((s[0], s[4], s[5], s[8], s[30]) == (13, -1, -1, 0, -1) and all(s[k] == vm.hours for k in range(68, 72)) and vm.party_fac[p] == w.psf and 'att' not in vm.parties[p], f'파티 {s}')
        check((g.t(55), g.t(52)) == (0, 3), '지지·성향'); check(w.a(0, C.A_CMD) == 0 and w.a(0, C.A_FLAG) == 0 and vm.members[p] == mem and w.a(0, 0) == p and w.c(0, 0) == C.CS_ARMY, '승계'); check(('troop_set_title_according_to_faction', w.c0, w.psf) in vm.asked and ('update_troop_notes', w.c0) in vm.asked and ('calculate_troop_ai', w.c0) in vm.asked and any('영주로 임명' in m for m in vm.msgs), '작위·기록'); check(w.val() == 0, '임명 뒤 무결성')
    g = G(vm); vm.level[g.w.c0] = 50; g.appoint(); check(g.t(7) == 1250, '명성')


def dismiss_tests(vm):
    for tp in ('pt', 'hero'):
        g = G(vm); w = g.w; g.appoint(); p = g.p
        if tp == 'hero':
            vm.parties[p]['pt'] = vm.hp
        h = vm.trp['trp_knight_1_1']; vm.flags[h] = 16; vm.members[p] = {w.c0: 1, h: 1, w.sol: 60, w.kn: 5}; vm.companions[p] = 67; vm.wounded[(p, w.sol)] = 7; vm.parties[p]['pris'] = {w.dr: 4}; vm.tslots[(h, 10)] = p; vm.fslots[(w.psf, 8)] = w.c0
        vm.parties[g.t2]['slots'][7] = w.c0; vm.parties[p]['slots'].update({4: 4, 5: g.t2, 8: 1}); vm.pos[p] = 25; g.set(3, g.t2, 5); vm.parties[p]['att'] = g.t2; n = len([1 for k, x in vm.parties.items() if k > 1000 and x.get('active', True)])
        vm.tnames[w.c0] = '지휘관 경'; h2 = h + 1; vm.flags[h2] = 16; vm.members[p][h2] = 1; vm.companions[p] += 1; vm.tslots[(h2, 10)] = 4321; vm.tslots.update({(w.c0, 154): 5, (w.c0, 55): 4}); vm.fslots[(ALLY, 8)] = 333; vm.hours += 7; w.a(0, C.A_FLAG, 1); vm.parties[p]['name'] = '옛 이름'; check(g.dismiss() == 0, '해임'); q = w.a(0, 0); s = vm.parties[q]['slots']
        check(w.c(0, C.C_LORD) == 0 and g.t(2) == 0 and g.t(10) == q and vm.given == [(g.t2, w.player)] and vm.fslots[(w.psf, 8)] == -1 and g.t(154) == -1 and vm.tnames[w.c0] == '지휘관', f'해임 기록 {tp} {vm.given}')
        check((q == p) == (tp == 'pt') and vm.parties[q]['pt'] == w.pt and len([1 for k, x in vm.parties.items() if k > 1000 and x.get('active', True)]) == n, f'부대 1개 {tp}')
        check(vm.tslots[(h2, 10)] == 4321 and vm.fslots[(ALLY, 8)] == 333 and g.t(55) == 0 and w.a(0, C.A_FLAG) == 0 and vm.party_fac[q] == w.psf and vm.parties[q]['name'] != '옛 이름' and w.a(0, C.A_BORN) == s[C.BORN_SLOT] and (tp == 'pt' or (w.a(0, C.A_BORN) == vm.hours and s[7] == -1 and s[0] == 0)), f'해임 나머지 {tp}'); vm.members[q].pop(h2); check(vm.members[q] == {w.c0: 1, h: 1, w.sol: 60, w.kn: 5} and next(iter(vm.members[q])) == w.c0 and vm.wounded[(q, w.sol)] == 7 and {k: x for k, x in vm.parties[q]['pris'].items() if x} == {w.dr: 4} and vm.tslots[(h, 10)] == q, f'병력 {tp} {vm.members[q]}')
        check((s.get(0, 0), s.get(4, 0), s.get(5, 0), s.get(8, 0)) == (0, 0, 0, 0) and vm.parties[q].get('att') == (g.t2) and w.a(0, C.A_CMD) == 0 and any('물러나' in m for m in vm.msgs) and w.val() == 0, f'해임 파티 {tp} {s}')
        check(vm.marshall == (p, 0), '원수 표시')
    for nm, fn, why in [('꺼짐', lambda: vm.s('omcs_off', 1), 1), ('야영', lambda: vm.s('omcs_remote', 1), 1), ('전투', lambda: vm.parties[g.p].update(battle=5), 5), ('영주 아님', lambda: g.w.c(0, C.C_LORD, 0), 7)]:
        g = G(vm); g.appoint(); fn(); check(g.dismiss() == why and (why == 7 or g.w.c(0, C.C_LORD) == 1), f'해임 거부 {nm}')
    g = G(vm); g.appoint(); vm.parties[g.p]['active'] = False; check(g.dismiss() == 0 and g.w.c(0, C.C_LORD) == 0 and g.w.val() >= 0 and g.w.c(0, 0) == C.CS_WAIT, '부대 없는 영주 해임')
    # 왕국 상실: 자동 복귀
    for nm, fn, lost in [('봉신', lambda: g.mode('vassal'), 1), ('무소속', lambda: g.mode('free'), 1), ('왕을 잃음', lambda: vm.fslots.update({(g.w.psf, 11): 555}), 1), ('세력 비활성', lambda: vm.fslots.update({(g.w.psf, 21): 2}), 1), ('자유 용병', lambda: (g.mode('merc'), vm.s('freelancer_state', 1)), 0), ('유지', lambda: None, 0)]:
        g = G(vm); g.appoint(); vm.s('freelancer_state', 0); fn(); vm.party_fac[g.sh] = g.w.kf; vm.msgs = []; g.w.val(); check(any('물러나' in m for m in vm.msgs) == bool(lost), f'왕국 상실 알림 {nm}'); check(g.w.c(0, C.C_LORD) == 1 - lost and (g.t(2) == 2) == (not lost), f'왕국 상실 {nm}'); check(g.w.val() == 0, f'왕국 상실 두 번째 {nm}')
    g = G(vm); g.appoint(); g.mode('free'); vm.parties[g.p]['battle'] = 3; g.hours(); check(g.w.c(0, C.C_LORD) == 1, '전투 중에는 다음에'); vm.parties[g.p]['battle'] = -1; g.hours(); check(g.w.c(0, C.C_LORD) == 0 and g.t(2) == 0, '왕국 상실: 1시간 처리')
    # 원본이 만든 새 부대 잇기
    g = G(vm); g.appoint(); vm.parties[g.p]['active'] = False; g.w.val(); check(g.w.c(0, 0) == C.CS_WAIT and g.w.c(0, C.C_LORD) == 1, '부대를 잃음'); g.w.a(0, C.A_FLAG, 2); p = g.hero(); vm.run('omcs_ld_link', 0); check(vm.regs[0] == 1 and g.w.c(0, 0) == C.CS_ARMY, '잇기'); g.w.val(); check(g.w.a(0, 0) == p, '영주 부대는 옮기지 않음'); g = G(vm); g.appoint(); vm.parties[g.p]['active'] = False; g.w.val(); g.w.a(0, C.A_FLAG, 2); p = g.hero(); check(g.w.val() >= 1 and g.w.a(0, 0) == p and g.w.c(0, 0) == C.CS_ARMY and g.w.a(0, C.A_FLAG) == 0 and vm.parties[p]['slots'][C.BORN_SLOT] == g.w.a(0, C.A_BORN) == vm.hours and g.w.val() == 0, '새 부대 잇기')
    check(vm.g('omcs_budget') >= 0 and (vm.run('omcs_upkeep', 0), vm.regs[0])[1] == 0, '영주 유지비'); g.set(3, g.t2, 5); check(g.w.a(0, C.A_CMD) == 3, '새 부대에도 명령')
    for nm, fn in [('선두', lambda p: vm.members.update({p: {g.w.sol: 9}})), ('없음', lambda p: vm.parties[p].update(active=False)), ('틀', lambda p: vm.parties[p].update(pt=1)), ('빈 파티', lambda p: vm.members.update({p: {}})), ('영주 아님', lambda p: (g.w.c(0, C.C_LORD, 0), vm.tslots.update({(g.w.c0, 2): 0})))]:
        g = G(vm); g.appoint(); vm.parties[g.p]['active'] = False; g.w.val(); p = g.hero(); fn(p); vm.run('omcs_ld_link', 0); check(vm.regs[0] == 0 and g.w.a(0, 0) != p, f'잇지 않음 {nm}')
    g = G(vm); g.appoint(); p = g.hero(); vm.run('omcs_ld_link', 0); check(vm.regs[0] == 0 and g.w.a(0, 0) == g.p, '부대가 있으면 그대로')
    # 전투 중에 해임된 원본 부대는 전투가 끝나면 옮긴다. 잡힌 영웅의 기록도 옮긴다
    g = G(vm); w = g.w; g.appoint(); vm.parties[g.p]['active'] = False; w.val(); p = g.hero(); w.val(); h = vm.trp['trp_knight_1_1']; vm.flags[h] = 16; vm.parties[p]['pris'] = {h: 1, w.dr: 2}; vm.tslots[(h, 8)] = p; vm.parties[p]['battle'] = 4; g.mode('free'); w.val(); check(w.c(0, C.C_LORD) == 0 and w.a(0, 0) == p and vm.parties[p]['pt'] == vm.hp, '전투 중'); vm.parties[p]['battle'] = -1; w.val(); q = w.a(0, 0); check('att' not in vm.parties[q] and q != p and vm.parties[q]['pt'] == w.pt and vm.tslots[(h, 8)] == q and vm.members[q] == {w.c0: 1, w.sol: 40} and vm.parties[q]['name'] and w.val() == 0, '전투 뒤 옮김'); check(sum(1 for k, x in vm.parties.items() if k > 1000 and x.get('active', True) and w.c0 in vm.members[k]) == 1, '부대 하나')


def order_tests(vm):
    g = G(vm); g.appoint(); vm.run('omcs_names', 0); a = vm.strs[4]; vm.run('omcs_army_state', 0); b = vm.strs[3]; g.set(3, g.t2, 5); vm.run('omcs_names', 0); c = vm.strs[4]; vm.run('omcs_army_state', 0); check((a, b, c, vm.strs[3]) == ('스스로 활동 중 (영주)', '스스로 활동', '작전 중 (영주)', '순찰'), f'상태 문구 {(a, b, c, vm.strs[3])}'); g = G(vm); vm.run('omcs_names', 0); a = vm.strs[4]; vm.run('omcs_army_state', 0); check((a, vm.strs[3]) == ('대기', '대기'), f'영주 아님 문구(DSN-39: 지휘관 상태와 군대 상태의 대기 표기가 같다) {(a, vm.strs[3])}')
    # 명령이 없으면 손대지 않음, 있으면 명령이 앞섬
    g = G(vm); g.appoint(); vm.parties[g.p].update(beh=77, obj=5); vm.parties[g.p]['slots'].update({4: 3, 5: 9}); g.w.a(0, C.A_FLAG, 0); b = vm.g('omcs_budget'); g.hours(5); check(vm.parties[g.p]['beh'] == 77 and (g.ps(4), g.ps(5)) == (3, 9), '원본 AI에 맡김'); g.set(3, g.t2, 5); g.move(30); g.hours(); check(g.ai()[:2] == (3, g.t2), '명령 실행'); vm.run('omcs_order_stop', 0); check((g.ps(4), g.ps(5)) == (-1, -1) and g.state()[0] == 0, '취소 뒤 원본 AI 상태를 비움'); vm.parties[g.p]['beh'] = 77; g.hours(); check(vm.parties[g.p]['beh'] == 77, '다시 맡김')
    g = G(vm); g.appoint(); g.move(1); vm.parties[g.p]['beh'] = 77; g.w.a(0, A.A_AUTO, 2); g.hours(); check('att' not in vm.parties[g.p] and vm.parties[g.p]['beh'] == 77, '요새 옆이라도 들이지 않음')
    g = G(vm); g.appoint(); g.set(2, g.t2); g.move(26); g.hours(); check(g.state()[0] == 0 and g.ps(4) == -1, '도착하면 명령이 끝나고 원본 AI로')
    g = G(vm); g.appoint(); g.set(3, g.t2, 5); vm.s('omcs_off', 1); vm.parties[g.p]['beh'] = 5; g.hours(); check(g.state()[0] == 0 and g.w.a(0, C.A_FLAG) == 0, '동결이면 명령을 거둠'); vm.s('omcs_off', 0); g.set(3, g.t2, 5); vm.parties[g.p]['battle'] = 9; vm.parties[g.p]['beh'] = 66; g.hours(); check(vm.parties[g.p]['beh'] == 66, '전투 중에는 그대로')
    g = G(vm); g.appoint(); g.w.a(0, 20, 1); vm.parties[g.p]['beh'] = 77; e = g.foe(31, n=1); g.hours(); check(vm.parties[g.p]['beh'] == 77 and g.w.a(0, C.A_OBJ if hasattr(C, 'A_OBJ') else 14) == 0, '자율 작전 없음')
    # 영주에게 영지 공략: 포위 → 강습 → 함락
    g = G(vm); g.appoint(); check(g.set(6, g.t1) == 0, '공략'); g.move(40); g.hours(); check(g.slot(g.t1) == g.p and g.state() == (6, 6), f'포위 {g.state()}'); pw = g.power(); vm.run('omcs_sg_att', g.t1, g.w.psf); check(vm.regs[0] == pw, f'이중 계산 없음 {vm.regs[0]} {pw}'); g.hours(30); vm.party_fac[g.t1] = g.w.psf; g.slot(g.t1, X, -1); g.hours(); check(g.state()[0] == 0 and g.ps(4) == -1, '함락 뒤 원본 AI로')
    g = G(vm); g.appoint(); g.move(40); vm.parties[g.p]['slots'].update({4: 1, 5: g.t1}); vm.run('oso_op_power', g.p); x = vm.regs[0]; vm.run('omcs_sg_att', g.t1, g.w.psf); check(vm.regs[0] == x, '원본 AI로 포위하는 영주 합산'); g.w.a(0, C.A_CMD, 3); vm.run('omcs_sg_att', g.t1, g.w.psf); check(vm.regs[0] == x, '순찰 명령')
    # 원본 훅
    T = vm.trp; mark = lambda n, *a: (vm.regs.update({55: 0}), vm.run(n, *a), vm.regs[55])[2] == 77  # noqa: E731
    for n, a in BASE.items():
        if vm.scripts[n][-1][0] != 'done' and len(vm.scripts[n]) > 3:
            b = vm.scripts[n]; k = next((k for k in range(len(b)) if b[k:k + len(a)] == a), None)
            if k is not None:
                asg = next(c for c, x in a + b if TO.REV[c & 0x3FFFFFFF] == 'assign' and not c >> 30); vm.scripts[n] = b[:k] + [(asg, [(1 << 56) + 55, 77])] + b[k + len(a):]
    vm.regs[0], vm.regs[1] = 11, 12
    for how, want in (('맡김', True), ('명령', False), ('영주 아님', True)):
        g = G(vm); g.appoint(); g.set(3, g.t2, 5) if how != '맡김' else 0
        if how == '영주 아님':
            g.w.c(0, C.C_LORD, 0)
        vm.regs[0], vm.regs[1] = 11, 12; check(mark('party_set_ai_state', g.p, 4, g.t2) == want and (vm.regs[0], vm.regs[1]) == (11, 12), f'party_set_ai_state {how}'); check(mark('process_hero_ai', g.w.c0) == want, f'process_hero_ai {how}')
    g = G(vm); e = g.foe(20); vm.members[e] = {}; h = T['trp_knight_1_1']; check(all(mark('party_set_ai_state', p, 4, 0) for p in (e, g.foe(20, hero=h), -1, 99999)) and mark('process_hero_ai', h) and mark('process_hero_ai', g.w.c0 + 59 + 1), '다른 부대는 그대로')
    g = G(vm); g.appoint(); g.mk(1, 0); check(mark('change_troop_faction', g.w.c0, g.w.psf) and not mark('change_troop_faction', g.w.c0, ALLY) and mark('change_troop_faction', g.w.c0 + 1, ALLY) and mark('change_troop_faction', h, ALLY), '망명 없음')
    g = G(vm); g.appoint(); n = vm.companions[g.p]; g.w.a(0, A.A_TARGET_N, n)
    for idl, tg, cur, want in ((n, n, n, False), (n + 50, n, n, False), (n + 50, n + 1, n, True), (n + 1, n + 50, n, True), (n - 5, n + 50, n, False), (n - 5, n - 9, n, False), (n + 50, n + 50, n, True)):
        vm.ideal = idl; g.w.a(0, A.A_TARGET_N, tg); check(mark('hire_men_to_kingdom_hero_party', g.w.c0) == want, f'모집 {idl - n} {tg - n}')
    vm.tslots[(g.w.c0, 10)] = -1; check(mark('hire_men_to_kingdom_hero_party', g.w.c0) and mark('hire_men_to_kingdom_hero_party', h), '부대 없는 영주와 다른 영주')


ALLY = TS.ALLY


def fief_tests(vm):
    g = G(vm); w = g.w; g.appoint(); g.mk(1, 0); g.mk(2, 0); g.appoint(1); c0 = w.c0; own = lambda c, v: vm.parties[c]['slots'].update({7: v})  # noqa: E731
    for nm, c, fn, ok in [('미배정', 't2', lambda: own(g.t2, -1), 1), ('플레이어', 't2', lambda: own(g.t2, w.player), 1), ('다른 지휘관', 't2', lambda: own(g.t2, c0 + 1), 1), ('본인', 't2', lambda: own(g.t2, c0), 0), ('다른 영주', 't2', lambda: own(g.t2, vm.trp['trp_knight_1_1']), 0), ('동료', 't2', lambda: own(g.t2, 400), 0), ('지휘관 구간 밖', 't2', lambda: own(g.t2, w.s1), 0), ('다른 세력', 't1', lambda: None, 0), ('궁정', 't2', lambda: vm.s('g_player_court', g.t2), 0), ('포위', 't2', lambda: g.slot(g.t2, X, 5), 0), ('약탈 중', 'v', lambda: g.slot(g.v, 35, 1), 0), ('약탈됨', 'v', lambda: g.slot(g.v, 35, 2), 0), ('마을', 'v', lambda: None, 1), ('마을은 포위와 무관', 'v', lambda: g.slot(g.v, X, 5), 1), ('도시는 약탈과 무관', 't2', lambda: g.slot(g.t2, 35, 1), 1), ('봉신', 't2', lambda: g.mode('vassal'), 1)]:
        own(g.t2, -1); own(g.v, -1); g.slot(g.t2, X, -1); g.slot(g.v, 35, 0); vm.s('g_player_court', -1); g.mode('king'); vm.parties[g.t2]['slots'][35] = 5; g.slot(g.v, X, -1); fn(); t = getattr(g, c); check((t in g.list(0)) == bool(ok), f'영지 목록 {nm}'); vm.given = []; vm.fslots[(w.psf, 64)] = t; r = g.give(t); ok2 = ok and nm != '봉신'; check((r == 0) == bool(ok2) and (vm.given == [(t, c0)]) == bool(ok2) and vm.fslots[(w.psf, 64)] == (-1 if ok2 else t), f'배정 {nm} {r} {vm.given}')
    g.mode('king'); own(g.t2, -1); vm.fslots[(w.psf, 64)] = 5; check(g.give(g.t2) == 0 and vm.fslots[(w.psf, 64)] == 5, '다른 안건은 그대로'); check(g.give(g.v, 2) == 10 and g.give(0) == 13, '영주 아님·고르지 않음'); vm.s('omcs_remote', 1); check(g.give(g.v) == 1 and g.take(g.t2) == 1, '야영'); vm.s('omcs_remote', 0); vm.s('omcs_off', 1); check(g.give(g.v) == 1 and g.take(g.t2) == 1, '꺼짐'); vm.s('omcs_off', 0)
    g.slot(g.v, X, -1); vm.given = []; own(g.p, -1); check(g.give(g.p) == 11 and not vm.given, '거점이 아닌 파티'); own(g.p, c0); check(g.take(g.p) == 12 and not vm.given, '거점이 아닌 파티 회수'); own(g.p, -1)
    own(g.t2, c0); own(g.v, c0); check(g.list(1) == {g.t2, g.v}, f'가진 영지 {g.list(1)}'); vm.run('omcs_ld_fiefs', 0); check(vm.regs[0] == 2, '영지 수'); vm.given = []; g.slot(g.t2, X, 4); check(g.take(g.t2) == 14, '포위 중 회수'); g.slot(g.t2, X, -1); check(g.take(g.t2) == 0 and vm.given == [(g.t2, w.player)] and g.take(g.t2) == 12 and g.take(0) == 12 and ('troop_set_title_according_to_faction', c0, w.psf) in vm.asked, '회수'); g.mode('vassal'); check(g.take(g.v) == 2, '국왕 아님'); g.mode('king')
    # 목록 거르기
    for f, want in ((0, [0, 1, 2]), (1, [0, 1]), (2, [2])):
        vm.s('omcs_ld_flt', f); vm.run('omcs_ld_rows'); n = vm.regs[0]; check([vm.tslots[(w.s3, L.LD + k)] for k in range(n)] == want and (vm.regs[1], vm.regs[2], vm.regs[3]) == (2, 1, 3), f'거르기 {f} {vm.regs}')
    # 해임하면 영지가 모두 돌아온다
    own(g.t2, c0); own(g.v, c0 + 1); vm.given = []; check(g.dismiss() == 0 and vm.given == [(g.t2, w.player)] and vm.parties[g.v]['slots'][7] == c0 + 1, '해임 영지'); check(w.val() == 0, '무결성')


def ui_tests(out):
    vm = VM(out); TM.load_items(out, vm); S = {}; T = vm.trp; vm.ideal = 0
    for f, name, ops in pa.walk(out):
        if f == 'presentations' and name in U.NEW_PRSNT:
            S.setdefault(name, []).append(ops)
    ov = lambda k: vm.tslots[(T[O.STORE], k)]  # noqa: E731

    def load(n):
        vm.overlays.clear(); vm.ovpos.clear(); vm.ovsize.clear(); vm.ovflag.clear(); vm.ovrow.clear(); vm.next_ov = 0; vm.opened = []; vm.ops(S[n][0]); x = TO.overlaps(vm); check(not x, f'{n} 겹침 {x[:4]}')
        for b in TO.boxes(vm):
            check(b[1] >= 0 and b[2] <= 1000 and b[3] >= 0 and b[4] <= 750, f'{n} 화면 밖 {b}')
        if n in (L.LORD, L.FIEF) and not vm.opened:      # 수정 지시서 3: 확인 패널 상태에도 제목이 있고(DSN-16) 하단 바 띠는 숨긴다(DSN-29). 평소에는 하단 바 버튼이 x 500 기준 대칭(DSN-13)
            if TO.popup_up(vm):
                SEEN.add((n, vm.g('oso_confirm'))); check(any(o[1] and vm.ovflag.get(k, 0) & O.TF_OUTLINE for k, o in vm.overlays.items()), f'DSN-16 {n} 확인 {vm.g("oso_confirm")}: 제목이 없다')
                check(TO.foot_band(vm) == 0, f'DSN-29 {n}: 확인 패널 상태에 하단 바 띠가 보인다(불투명도 {TO.foot_band(vm)})')
            else:
                sym, fb = TO.foot_sym(vm); FOOTS.add(tuple(b[0] for b in fb)); check(sym and TO.foot_band(vm) == O.INK_BAR[1], f'DSN-13 {n}: 하단 바 버튼이 x 500 기준 대칭이 아니다 {fb}')
        return [o[1] for o in vm.overlays.values() if o[1]]
    SEEN, FOOTS = set(), set()
    click = lambda n, k: (check(ov(k) >= 0, f'{n} 단추 {k} 없음'), vm.ops(S[n][2], ov(k), 0))  # noqa: E731
    okb, no = O.CONFIRM_SLOTS; W = L.ROWS; ul, uo, uf = L.UL, L.UO, L.UF; own = lambda c, v: vm.parties[c]['slots'].update({7: v})  # noqa: E731

    def esc(n):
        vm.key = 1; vm.opened = []; vm.ops(S[n][1]); vm.key = None
    for count in (W, W + 1):
        g = G(vm)
        for i in range(1, count):
            g.mk(i, 0)
        TM.page_roundtrip(vm, '영주', count, W, L.LORDS, ul, ul + W + 1, L.LD, 'omcs_ld_page', load, click, ov)
    g = G(vm); w = g.w; c0 = w.c0
    for i in range(1, 13):
        g.mk(i, 0)
    vm.s('omcs_ld_page', 0); vm.s('omcs_ld_flt', 0); t = load(L.LORDS); check('기사단 지휘관 13명, 국가 영주 0명, 영지 보유 0명' in t and '1/2쪽' in t and '보기: 전체' in t and any('지휘관을 누르면' in x for x in t), f'목록 {t[:6]}'); click(L.LORDS, ul + W + 2); t = load(L.LORDS); check('2/2쪽' in t and ov(ul + W + 2) == -1 and ov(ul + 3) == -1, '다음 쪽'); click(L.LORDS, ul + W + 1); check(vm.g('omcs_ld_page') == 0, '이전 쪽')
    load(L.LORDS); click(L.LORDS, ul + W); t = load(L.LORDS); check('보기: 영주' in t and '해당하는 지휘관이 없습니다.' in t and not any('지휘관을 누르면' in x for x in t), '거르기와 빈 목록 안내'); click(L.LORDS, ul + W); t = load(L.LORDS); check('보기: 임명할 수 있음' in t, '거르기 2'); click(L.LORDS, ul + W); check(vm.g('omcs_ld_flt') == 0, '거르기 되돌림'); load(L.LORDS); click(L.LORDS, ul + W + 3); check(vm.opened == [U.HQ], '본부로'); esc(L.LORDS); check(vm.opened == [U.HQ], 'Esc')
    load(L.LORDS); click(L.LORDS, ul); check(vm.opened == [L.LORD] and vm.g('omcs_sel') == 0, '지휘관 열기'); t = load(L.LORD); check('영주 아님 (기사단 지휘관)' in t and '영주로 임명할 수 있습니다.' in t and '영주 임명' in t and '영주 해임' not in t and '가진 영지가 없습니다.' in t, f'영주 화면 {t}')
    click(L.LORD, uo + W); check(vm.g('oso_confirm') == L.CF_APPOINT, '임명 확인'); t = load(L.LORD); check(any('왕국의 영주로 임명합니다' in x for x in t), '확인 문구'); click(L.LORD, no); check(vm.g('oso_confirm') == 0 and w.c(0, C.C_LORD) == 0, '취소'); load(L.LORD); click(L.LORD, uo + W); load(L.LORD); esc(L.LORD); check(vm.g('oso_confirm') == 0 and vm.opened == [L.LORD], '확인 Esc'); load(L.LORD); click(L.LORD, uo + W); load(L.LORD); click(L.LORD, okb); check(w.c(0, C.C_LORD) == 1 and vm.g('oso_confirm') == 0, '임명')
    vm.parties[g.p]['battle'] = 4; t = load(L.LORD); check(any(x.startswith('국가 영주 (') for x in t) and '영지 배정' in t and '영주 임명' not in t, '영주'); click(L.LORD, uo + W + 5); check(vm.g('oso_confirm') == 0 and vm.overlays[ov(uo + W + 6)][1] == L.WHY[5], '전투 중 해임'); vm.parties[g.p]['battle'] = -1; load(L.LORD); click(L.LORD, uo + W + 4); check(vm.overlays[ov(uo + W + 6)][1] == L.WHY[12], '회수할 영지를 고르지 않음')
    click(L.LORD, uo + W + 3); check(vm.opened[-1:] == [L.FIEF] and vm.g('omcs_ld_sel') == -1, '배정 화면'); own(g.t2, w.player); t = load(L.FIEF); check('줄 수 있는 영지 2곳 (1/1쪽)' in t and any('미배정' in x for x in t) and ov(uf + W + 3) != -1 and '영지를 고르고 배정을 누릅니다.' in t, f'배정 {t}')
    # DSN-35 건수는 오른쪽 정렬. DSN-13 배정 버튼은 늘 보이고, 고르지 않았거나 줄 수 없는 영지면 알림만 띄우고 아무것도 하지 않는다
    check(TO.right_end(vm, '줄 수 있는 영지') == [934], f'DSN-35 영지 배정 건수 자리 {TO.right_end(vm, "줄 수 있는 영지")}')
    click(L.FIEF, uf + W + 3); check(vm.g('oso_confirm') == 0 and vm.opened == [] and vm.overlays[ov(uf + W + 6)][1] == L.WHY[13], 'DSN-13 고르지 않고 배정')
    vm.s('omcs_ld_sel', g.p); load(L.FIEF); click(L.FIEF, uf + W + 3); check(vm.g('oso_confirm') == 0 and vm.opened == [] and vm.overlays[ov(uf + W + 6)][1] == L.WHY[11], 'DSN-13 줄 수 없는 영지로 배정'); vm.s('omcs_ld_sel', -1)
    load(L.FIEF); click(L.FIEF, uf); t = load(L.FIEF); check(any(x.startswith('고른 영지: ') for x in t), '고름'); click(L.FIEF, uf + W + 3); check(vm.g('oso_confirm') == L.CF_GIVE, '배정 확인'); t = load(L.FIEF); check(any('줍니다' in x for x in t), '확인'); esc(L.FIEF); check(vm.g('oso_confirm') == 0 and vm.opened == [L.FIEF], 'Esc'); load(L.FIEF); click(L.FIEF, uf + W + 3); load(L.FIEF); vm.given = []; click(L.FIEF, okb); check(vm.given == [(g.t2, c0)] and vm.opened == [L.LORD], '배정 실행')
    vm.s('omcs_ld_sel', g.v); vm.s('oso_confirm', L.CF_GIVE); load(L.FIEF); own(g.v, 400); click(L.FIEF, okb); check(vm.msgs[-1] == L.WHY[11] and vm.opened == [L.FIEF], '그 사이 줄 수 없게 됨'); own(g.v, -1); load(L.FIEF); click(L.FIEF, uf + W + 4); check(vm.opened == [L.LORD], '배정 뒤로'); esc(L.FIEF); check(vm.opened == [L.LORD], '배정 Esc')
    t = load(L.LORD); check('가진 영지 1곳' in t and any('(도시)' in x for x in t), f'영지 {t}'); click(L.LORD, uo); check(vm.g('omcs_ld_sel') == g.t2, '영지 고름'); g.slot(g.t2, X, 9); load(L.LORD); click(L.LORD, uo + W + 4); check(vm.overlays[ov(uo + W + 6)][1] == L.WHY[14], '포위 중'); g.slot(g.t2, X, -1); load(L.LORD); click(L.LORD, uo + W + 4); check(vm.g('oso_confirm') == L.CF_TAKE, '회수 확인'); t = load(L.LORD); check(any('영지를 거둡니다' in x for x in t), '회수 문구'); click(L.LORD, okb); check(vm.parties[g.t2]['slots'][7] == w.player, '회수')
    own(g.t2, c0); load(L.LORD); click(L.LORD, uo + W + 5); t = load(L.LORD); check(any('영지 1곳은 플레이어에게' in x for x in t), '해임 문구'); click(L.LORD, okb); check(w.c(0, C.C_LORD) == 0, '해임'); vm.s('omcs_ld_back', 0); load(L.LORD); click(L.LORD, uo + 8); check(vm.opened == [L.LORDS], '뒤로(목록)'); vm.s('omcs_ld_back', 1); esc(L.LORD); check(vm.opened == [K.DETAIL], 'Esc(상세)')
    for nm, fn, why in [('봉신', lambda: g.mode('vassal'), 2), ('야영', lambda: vm.s('omcs_remote', 1), 1), ('군대 없음', lambda: vm.parties[g.p].update(active=False), 4)]:
        g = G(vm); vm.s('omcs_sel', 0); fn(); t = load(L.LORD); check(L.WHY[why] in t and ov(uo + W) == -1, f'거부 {nm} {t}')
    g = G(vm); vm.s('omcs_sel', 5); vm.s('omcs_ld_back', 0); load(L.LORD); check(vm.opened == [L.LORDS], '없는 지휘관')
    # 영지가 많을 때: 8줄을 넘는 영지도 볼 수 있다
    g = G(vm); vm.s('omcs_sel', 0); vm.s('omcs_ld_page', 0); g.appoint(); ps = [g.v + k for k in range(25)]
    for p in ps:
        vm.parties[p] = dict(pt=-1, slots={7: g.w.c0, 35: 0, X: -1}, pris={}); vm.party_fac[p] = g.w.psf
    seen = set()
    for k in range(4):
        vm.s('omcs_ld_page', k); vm.s('omcs_ld_sel', -1); load(L.LORD)
        for r in range(8):
            if vm.g('omcs_ld_page') == k and ov(uo + r) >= 0:
                load(L.LORD); click(L.LORD, uo + r); seen.add(vm.g('omcs_ld_sel'))
    check(set(ps) <= seen, f'모든 영지를 고를 수 있음 {len(seen)}')
    check(SEEN == {(L.LORD, L.CF_APPOINT), (L.LORD, L.CF_DISMISS), (L.LORD, L.CF_TAKE), (L.FIEF, L.CF_GIVE)}, f'DSN-16 확인 패널 네 가지(임명·해임·회수·배정)를 모두 봄 {SEEN}')
    check({('뒤로',), ('영주 임명', '뒤로'), ('영주 해임', '영지 회수', '영지 배정', '뒤로'), ('배정', '뒤로')} <= FOOTS, f'DSN-13 하단 바 상태(임명 불가·임명 전·임명 후·영지 배정) {FOOTS}')
    # 만남 메뉴
    check(vm.N['menu'].index(A.MENU) > 0, '만남 메뉴')


def wrap_tests():
    """수정 지시서 5 OMCS-C06: 원본 스크립트를 감싸는 훅은 :l90~:l99를 쓴다. 원본이 :l90 이상을 쓰면 멈춘다."""
    loc = lambda i: (H.LOCAL << TAG_SHIFT) | i  # noqa: E731
    fake = lambda n: [[OPC['assign'], [loc(i), 0]] for i in range(n)]  # noqa: E731
    asm = lambda ops, w: [[OPC['assign'], [loc(99), 0]] for _ in ops]  # noqa: E731
    for h in L.HOOKS:
        try:
            check(len(L.hook(h, fake(90), asm)) > 90, f'OMCS-C06: {h} 지역 변수 90개(:l89까지)는 감싼다')
        except PortError as e:
            check(False, f'OMCS-C06: {h} 지역 변수 90개인데 멈춤 {e}')
        try:
            L.hook(h, fake(91), asm); check(False, f'OMCS-C06: {h} 지역 변수 91개(:l90까지)인 가짜 스크립트를 감쌌는데 멈추지 않음')
        except PortError as e:
            check('겹친다' in str(e) and h in str(e), f'OMCS-C06: {h} 다른 까닭으로 멈춤 {e}')


def main():
    if TC.SRC is None:
        raise SystemExit('사용: py -I -X utf8 tools/wbmerge/test_omcs_lord.py <체인 출력의 base16>')
    wrap_tests()
    tmp = tempfile.mkdtemp(prefix='omcs_lord_'); out = os.path.join(tmp, 'out'); lay = json.load(open(P.DEF_LAYOUT, encoding='utf-8')); P.build(TC.SRC, out, lay); N0 = TO.load_names(TC.SRC); u, kn = A.units(TC.SRC, N0); TA.UN.extend(u); TA.KNOWN.update(kn)
    b0 = os.path.join(tmp, 'b0'); P.build(TC.SRC, b0, dict(base=lay['base'], vars=lay['vars'][:1]), features=False); z = TC.VM(b0); BASE.update({h: z.scripts[h] for h in L.HOOKS})

    def vmof(d):
        vm = VM(d); TM.load_items(d, vm); vm.ideal = 0; return vm
    parts = [appoint_tests, dismiss_tests, order_tests, fief_tests]
    for k, (n, f) in enumerate(zip(('임명', '해임', '명령·훅', '영지'), parts), 1):
        print(f'[{k}] {n}'); f(vmof(out))
    print('[5] 화면'); ui_tests(out); TO.zone_sweep(check, 'test_omcs_lord', danger=('영주 해임', '영지 회수')); print('[6] 변이'); quiet[0] = True; n0 = len(bad); full = {**C.scripts(), **D.scripts(), **SG.scripts(), **L.scripts()}; n = 0
    # 임명·해임·영지 스크립트의 조건과 효과를 하나씩 뺀다
    skip = {'display_message', 'str_store_troop_name', 'call_script', 'store_script_param', 'try_begin', 'end_try', 'else_try'}; names = {'omcs_ld_check': 0, 'omcs_ld_appoint': 0, 'omcs_ld_end': 1, 'omcs_ld_conv': 1, 'omcs_ld_link': 1, 'omcs_ld_lost': 1, 'omcs_ld_fief': 3, 'omcs_ld_calm': 3, 'omcs_ld_give': 3, 'omcs_ld_take': 3, 'omcs_ld_free': 1}
    EQ = {('omcs_ld_check', 'eq :l5 %d' % C.CS_PRISONER), ('omcs_ld_end', 'party_set_ai_behavior :l4 0'), ('omcs_ld_conv', 'troop_is_hero :l12')}
    EQ |= {('omcs_ld_end', 'eq :l3 1'), ('omcs_ld_conv', 'eq :l3 1'), ('omcs_ld_conv', 'party_remove_members :l4 :l12 1'), ('omcs_ld_link', 'eq :l6 1'), ('omcs_ld_link', 'gt :l5 0'), ('omcs_ld_take', 'eq :l5 1'), ('omcs_ld_free', 'eq :l5 1')}      # 다른 조건이 같은 결과를 내는 것
    muts = []
    for k, part in names.items():
        for op in dict.fromkeys(full[k]):
            h = op.split()[0].lstrip('!')
            if (k, op) in EQ or ':l99' in op:
                continue
            if h in ('eq', 'ge', 'gt', 'is_between', 'troop_slot_ge', 'party_slot_ge', 'party_slot_eq', 'faction_slot_eq', 'troop_slot_eq', 'party_is_active'):
                muts.append((k, op, 'eq 0 0', part)); muts.append((k, op, 'eq 0 1', part))
            elif h in ('troop_set_slot', 'party_set_slot', 'faction_set_slot', 'troop_set_faction', 'party_set_faction', 'party_add_leader', 'party_remove_members', 'party_attach_to_party', 'troop_set_name', 'party_set_marshall', 'remove_party', 'party_add_members') or op.startswith(('call_script omcs_order_clear', 'call_script omcs_release', 'call_script give', 'call_script omcs_center', 'call_script oso_xfer', 'call_script omcs_ld_conv', 'call_script omcs_army_name')):
                muts.append((k, op, 'assign :l99 0', part))
    muts += [('omcs_tick', 'eq :l5 1', 'eq 0 1', 2), ('omcs_tick', 'eq :l9 1', 'eq 0 1', 1), ('omcs_tick', 'eq :l9 1', 'eq 0 0', 2), ('omcs_tick', 'gt :l8 0', 'eq 0 0', 2), ('omcs_tick', 'gt :l8 0', 'eq 0 1', 2), ('omcs_order_clear', 'eq :l9 1', 'eq 0 1', 2), ('omcs_order_clear', 'party_set_slot :l2 5 -1', 'assign :l99 0', 2), ('omcs_sg_att', '!is_between :l13 6 8', 'eq 0 0', 2), ('omcs_sg_att', 'is_between :l11 %s %s' % (C.C0, C.S1), 'eq 0 1', 2), ('omcs_army_ok', 'eq :l6 pt_kingdom_hero_party', 'eq 0 1', 1), ('omcs_validate', 'call_script omcs_ld_link :l1', 'assign reg0 0', 1), ('omcs_validate', 'call_script omcs_ld_lost', 'assign reg0 0', 1), ('omcs_lord_release', 'call_script omcs_ld_end :l0', 'assign :l99 0', 1), ('omcs_lord_release', 'call_script omcs_order_clear :l0', 'assign :l99 0', 1)]
    alive = []
    for k, a, b, part in muts:
        if a not in full[k]:
            print('  변이 대상 없음:', k, a); bad.append(f'변이 {k} {a}'); n0 += 1; continue
        d = os.path.join(tmp, 'm'); old = P.BODIES.get(k); P.BODIES[k] = [b if x == a else x for x in full[k]]; TC.fast(out, d, k)
        if old is None:
            del P.BODIES[k]
        else:
            P.BODIES[k] = old
        n += 1
        try:
            parts[part](vmof(d)); caught = len(bad) > n0
        except (AssertionError, KeyError, IndexError, StopIteration, ValueError, RuntimeError, RecursionError, ZeroDivisionError, TO.Fail):
            caught = True
        del bad[n0:]; shutil.rmtree(d, ignore_errors=True)
        if not caught:
            alive.append((k, a, b)); bad.append(f'변이 {k} {a}'); n0 += 1
    for x in alive:
        print('  변이를 잡지 못함:', *x)
    print(f'  변이 {n}개'); shutil.rmtree(tmp, ignore_errors=True); print('결과:', '통과' if not bad else f'실패 {len(bad)}건'); sys.exit(bool(bad))


if __name__ == '__main__':
    main()
