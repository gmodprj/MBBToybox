"""OMCS 성장(P33) 시험. py -I -X utf8 test_omcs_growth.py [16단계 출력]

충성도 원인 12개, 자동 전투와 플레이어 전투의 정산(한 번만, 몫), 경험과 능력, 승급·강등·자동 승급의 조건과 효과, 병력 총량, 훅, 화면, 변이.
MUT_NAME=글자 로 그 글자가 든 변이만, MUT_STEP=n,k 로 나눠서, MUT_PART=-1 은 변이 없이."""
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
import omcs_growth as W  # noqa: E402
import omcs_ui as U  # noqa: E402
import omcs_ui_cmd as K  # noqa: E402
import phase0_audit as pa  # noqa: E402

bad, quiet = [], [False]
SK = {}
JS = W.JOIN_SLOT


def check(c, m):
    if not c:
        bad.append(m)
        if not quiet[0] and len(bad) <= 40:
            print('  실패:', m)


class VM(TC.VM):
    """스킬을 병종마다 따로 읽고 쓴다(troop_set_skill이 쓰는 표)."""
    class Own(dict):
        def __init__(self, vm):
            self.vm = vm

        def get(self, k, d=0):
            return self.vm.tskill.get(k, d)

    def reset(self):
        super().reset(); self.skill_of = VM.Own(self)


class G(TS.G):
    def __init__(self, vm, n=2, rank=0, **kw):
        super().__init__(vm, **kw); w = self.w; self.col = [vm.N['p'].index(x) for x in ('p_collective_ally', 'p_collective_enemy')]
        for i in range(n):
            if i:
                self.mk(i, rank)
            w.a(i, 20, 0); w.c(i, C.C_RANK, rank); w.c(i, M.C_DAY, 0)
            for s in SK.values():
                vm.tskill[(w.c0 + i, s)] = 4
        vm.msgs = []; vm.s('g_ally_party', -1); vm.s('g_enemy_party', -1); vm.s('omcs_pb_open', 0); vm.s('omcs_remote', 0); vm.s('oso_suspended', 0); vm.s('oso_lv_warhq', 5); vm.s('oso_lv_quarters', 0); vm.day = 200; self.t1x = None
        for p in self.col:
            vm.parties[p] = dict(pt=-1, slots={}, pris={}); vm.members[p] = {}; vm.companions[p] = 0

    def st(self, i=0):
        w = self.w; return tuple(w.c(i, k) for k in (M.C_LOYAL, M.C_EXP, M.C_WIN, M.C_SIEGE))

    def sumof(self, i=0):
        return [self.w.c(i, W.C_SUM + k) for k in range(12)]

    def pw(self, p):
        self.vm.run('oso_op_power', p); return self.vm.regs[0]

    def see(self, a, b):
        self.load(a, b); self.vm.run('omcs_bt_see', a, b)

    def load(self, a, b):
        for p, r in zip(self.col, (a, b)):
            m = {}
            for q in [r] + [k for k, x in self.vm.parties.items() if x.get('att') == r and x.get('active', True)]:
                for t, n in self.vm.members.get(q, {}).items():
                    m[t] = m.get(t, 0) + n
            self.vm.members[p] = m; self.vm.companions[p] = sum(m.values())

    def round(self, a, b):
        self.load(a, b); self.vm.run('omcs_bt_round', a, b)

    def kill(self, p, n):
        vm = self.vm; t = self.w.sol; vm.members[p][t] -= n; vm.companions[p] -= n
        if not vm.members[p][t]:
            del vm.members[p][t]

    def rec(self, i=0):
        return self.w.a(i, W.A_OPEN), self.w.a(i, W.A_DEST)

    def ready(self, i=0):
        """다음 계급의 조건을 꼭 맞게."""
        w, vm = self.w, self.vm; s = w.c(i, C.C_RANK); d, x, e, l, g = (c[2][s] for c in W.CONDS); w.c(i, M.C_DAY, vm.day - d); w.c(i, M.C_WIN, x); w.c(i, M.C_EXP, e); w.c(i, M.C_LOYAL, l); w.c(i, M.C_SIEGE, g); vm.s('omcs_budget', 10 ** 7)

    def rk(self, i=0, auto=0):
        self.vm.run('omcs_rk_check', i, auto); return self.vm.regs[0]

    def dn(self, i=0):
        self.vm.run('omcs_dn_check', i); return tuple(self.vm.regs[k] for k in range(3))


def loyal_tests(vm):
    for k in range(11):
        g = G(vm); key, v, s = W.LOYAL[k]; vm.run('omcs_loyal', 0, k); check(g.st()[0] == 60 + v * s and g.sumof() == [v * s if j == k else 0 for j in range(12)], f'{W.CAUSE[k]} {g.st()} {g.sumof()}'); vm.s(f'omcs_c_lo_{key}', 7); vm.run('omcs_loyal', 0, k); check(g.st()[0] == 60 + (v + 7) * s, f'설정 {key}')
    for lv in range(4):
        g = G(vm); vm.s('oso_lv_quarters', lv); vm.s('oso_c_quarters_loyal', 2); vm.run('omcs_loyal', 0, W.HOUSE); check(g.st()[0] == 60 + 2 * lv and g.sumof()[11] == 2 * lv, f'숙소 {lv}')
    for lo, k, want, d in ((99, W.UP, 100, 1), (100, W.UP, 100, 0), (3, W.DOWN, 0, -3), (0, W.DOWN, 0, 0)):
        g = G(vm); g.w.c(0, M.C_LOYAL, lo); vm.calls = []; vm.run('omcs_loyal', 0, k); check(g.st()[0] == want and g.sumof()[k] == d and ('oso_log' in vm.calls) == (d != 0), f'범위 {lo} {g.sumof()}')
    for k in range(12):
        g = G(vm); vm.s('oso_lv_quarters', 1); vm.s('oso_c_quarters_loyal', 1); vm.calls = []; vm.run('omcs_loyal', 0, k); check(('oso_log' in vm.calls) == (k not in W.NOLOG), f'기록 {k}')
    g = G(vm); g.w.c(5, C.C_STATE, 0); g.w.c(5, M.C_LOYAL, 60); vm.run('omcs_loyal', 5, 0); check(g.w.c(5, M.C_LOYAL) == 60, '빈 자리')
    # 정산: 주급·숙소, 미납(유지비·주급)
    g = G(vm); vm.s('oso_lv_quarters', 2); vm.s('oso_c_quarters_loyal', 1); vm.s('omcs_budget', 10 ** 7); vm.run('omcs_settle'); check(g.st()[0] == 63 and g.sumof()[W.PAY] == 1 and g.sumof()[W.HOUSE] == 2, f'정산 {g.sumof()}'); vm.s('omcs_budget', 0); vm.run('omcs_settle'); check(g.sumof()[W.UNPAID] == -10 and g.st()[0] == 53, f'미납 {g.sumof()}')
    # 장비: 한 주에 한 번
    g = G(vm); seen = []
    for d in (0, 1, 6, 7, 13, 14):
        vm.day = 200 + d; vm.run('omcs_gw_gear', 0); seen.append(g.st()[0])
    check(seen == [63, 63, 63, 66, 66, 69], f'장비 {seen}'); g = G(vm); vm.day = 0; vm.run('omcs_gw_gear', 0); vm.run('omcs_gw_gear', 0); check(g.st()[0] == 63, '첫날')
    # 영지·해산·공성 해제·함락
    g = G(vm); g.w.lord(0); vm.s('g_player_court', -1); vm.parties[g.t2]['slots'].update({7: -1, 35: 0}); vm.run('omcs_ld_give', 0, g.t2); check(vm.regs[0] == 0 and g.sumof()[W.FIEF] == 10, f'영지 {vm.regs[0]}'); vm.run('omcs_ld_give', 0, g.t2); check(g.sumof()[W.FIEF] == 10, '거부되면 그대로')
    g = G(vm); vm.run('omcs_disband', 1); check(g.sumof(1)[W.DISBAND] == -5 and g.st(1)[0] == 55, '해산'); vm.run('omcs_disband', 1); check(g.st(1)[0] == 55, '없는 군대의 해산')
    g = G(vm); g.set(TS.CMD, g.t1); g.move(40); g.hours(); check(g.state() == (TS.CMD, 6), '포위'); vm.party_fac[g.t1] = g.w.psf; g.hours(); check(g.sumof()[W.SIEGE] == 5 and g.st()[3] == 1, f'함락 {g.sumof()}')
    g = G(vm); g.set(TS.CMD, g.t1); g.move(40); g.hours(); g.garr(g.t1, 5000); g.hours(); check(g.sumof()[W.FAIL] == -3, f'포위를 풂 {g.sumof()}')
    # 방치: 30일마다, 명령·전투가 있으면 다시 셈. 영주는 제외
    g = G(vm); vm.day = 100; vm.run('omcs_gw_daily'); check(g.w.c(0, W.C_ACT) == 100 and g.st()[0] == 60, '처음은 기준일'); vm.day = 129; vm.run('omcs_gw_daily'); a = g.st()[0]; vm.day = 130; vm.run('omcs_gw_daily'); b = g.st()[0]; vm.day = 131; vm.run('omcs_gw_daily'); check((a, b, g.st()[0]) == (60, 59, 59), f'방치 {(a, b)}'); vm.day = 159; vm.run('omcs_gw_daily'); check(g.st()[0] == 59, '다음 30일'); vm.day = 150; g.set(3, g.t2, 5); check(g.w.c(0, W.C_ACT) == 150, '명령'); vm.day = 179; vm.run('omcs_gw_daily'); check(g.st()[0] == 59, '명령 뒤 29일')
    g = G(vm); g.w.lord(0); vm.day = 100; vm.run('omcs_gw_daily'); vm.day = 140; vm.run('omcs_gw_daily'); check(g.st()[0] == 60, '영주는 방치 없음'); g = G(vm); vm.day = 100; vm.run('omcs_gw_daily'); vm.day = 140; vm.s('omcs_off', 1); vm.run('omcs_gw_daily'); check(g.st()[0] == 60, '꺼짐'); vm.s('omcs_off', 0); g.w.c(0, C.C_STATE, C.CS_PRISONER); vm.run('omcs_gw_daily'); check(g.st()[0] == 60, '포로'); g = G(vm); g.set(3, 9999); check(g.w.c(0, W.C_ACT) == 0, '거부된 명령')


def battle_tests(vm):
    # 자동 전투: 줄어든 적 전투력의 몫, 이기면 한 번만
    g = G(vm); e = g.foe(30, n=100); w = g.w; lv = vm.level[w.sol]; a, p1 = g.p, w.a(1, 0); g.see(a, e); check(vm.g('omcs_bt_on') == 1 and vm.g('omcs_bt_a') == g.pw(a) and vm.g('omcs_bt_b') == g.pw(e), '시작'); g.kill(e, 40); g.round(a, e); d1 = 40 * lv; check(g.rec() == (1, d1) and g.rec(1) == (0, 0) and vm.g('omcs_bt_on') == 0, f'한 차례 {g.rec()} {d1}'); g.see(a, e); g.kill(e, 60); g.round(a, e); check(g.rec() == (1, 100 * lv), '둘째 차례'); vm.run('omcs_bt_end', a, e); ex = 100 * lv // 100; check(g.st() == (62, ex, 1, 0) and g.rec() == (0, 0) and w.c(0, W.C_ACT) == 200, f'승리 {g.st()} {ex}'); vm.run('omcs_bt_end', a, e); vm.run('omcs_bt_settle', 0, 1); vm.run('omcs_bt_tick'); check(g.st() == (62, ex, 1, 0), '두 번 정산하지 않음')
    # 우리가 공격 쪽, 진 경우
    g = G(vm); e = g.foe(30, n=100); g.see(e, g.p); g.kill(e, 50); g.round(e, g.p); x = 50 * lv; check(g.rec() == (1, x), '공격 쪽'); vm.run('omcs_bt_end', e, g.p); check(g.st() == (57, x // 100 // 4, 0, 0), f'패배 {g.st()}'); g = G(vm); e = g.foe(30, n=100); g.see(e, g.p); vm.s('omcs_c_gw_lose', 100); vm.s('omcs_c_gw_div', 10); g.kill(e, 50); g.round(e, g.p); vm.run('omcs_bt_end', e, g.p); check(g.st()[1] == x // 10, '설정')
    # 몫: 전투력 비율. 붙은 군대와 같은 편의 남
    g = G(vm); e = g.foe(30, n=100); l = g.lord(30); p1 = g.w.a(1, 0); vm.parties[g.p]['att'] = l; vm.parties[p1]['att'] = l; g.see(l, e); check(vm.g('omcs_bt_on') == 2, '붙은 군대 둘'); g.kill(e, 100); g.round(l, e); T = g.pw(l) + g.pw(g.p) + g.pw(p1); D_ = 100 * lv; check(g.rec() == (1, D_ * g.pw(g.p) // T) and g.rec(1) == (1, D_ * g.pw(p1) // T) and g.rec()[1] < D_, f'몫 {g.rec()} {g.rec(1)}'); vm.run('omcs_bt_end', l, e); check(g.st()[2] == g.st(1)[2] == 1, '함께 승리')
    g = G(vm); e = g.foe(30, n=100); vm.parties[g.p]['att'] = e; g.see(g.w.a(1, 0), e); g.kill(e, 10); g.round(g.w.a(1, 0), e); vm.run('omcs_bt_end', e, g.w.a(1, 0)); check(g.st()[2] == 1 and g.st(1)[2] == 0, '적 쪽에 붙은 군대는 그쪽 결과')
    g = G(vm); e, f = g.foe(30, n=100), g.foe(30, n=50); vm.parties[g.p]['att'] = f; g.see(e, f); check(vm.g('omcs_bt_on') == 1, '둘째 쪽에 붙은 군대'); g = G(vm); e, f = g.foe(30, n=100), g.foe(30, n=50); g.see(e, f); check(vm.g('omcs_bt_on') == 0, '남의 전투'); g.kill(f, 10); g.round(e, f); vm.run('omcs_bt_end', e, f); check(g.st() == (60, 0, 0, 0) and g.rec() == (0, 0), '남의 전투는 무관')
    g = G(vm); e = g.foe(30, n=100); g.see(g.p, e); t = g.w.sol; vm.members[e][t] += 50; vm.companions[e] += 50; g.round(g.p, e); check(g.rec() == (1, 0), '늘어난 적'); vm.run('omcs_bt_end', g.p, e); check(g.st() == (62, 0, 1, 0), '경험 0의 승리'); g = G(vm); vm.parties[g.p]['active'] = False; e = g.foe(30, n=100); g.see(g.p, e); check(vm.g('omcs_bt_on') == 0, '없어진 군대')
    # 다른 곳에 붙은 군대, 없어진 군대, 시작을 보지 않은 차례
    g = G(vm); e, f = g.foe(30, n=100), g.foe(30, n=100); vm.parties[g.p]['att'] = g.sh; vm.s('omcs_bt_on', 5); g.see(e, f); check(vm.g('omcs_bt_on') == 0, '다른 곳에 붙은 군대'); g.w.a(0, W.A_OPEN, 1); vm.run('omcs_bt_end', e, f); check(g.rec()[0] == 1 and g.st()[0] == 60, '다른 곳의 승패'); vm.s('omcs_bt_on', 1); g.round(e, f); check(g.rec() == (1, 0), '다른 곳의 피해')
    g = G(vm); e = g.foe(30, n=100); g.see(g.p, e); g.kill(e, 10); vm.s('omcs_bt_on', 0); g.round(g.p, e); check(g.rec() == (0, 0), '시작을 보지 않은 차례'); g.w.a(0, W.A_OPEN, 1); g.w.a(0, W.A_DEST, 5); vm.parties[g.p]['active'] = False; vm.s('omcs_bt_on', 1); g.kill(e, 10); g.round(g.p, e); check(g.rec() == (1, 5), '없어진 군대의 피해'); vm.run('omcs_bt_end', g.p, e); check(g.rec() == (1, 5), '없어진 군대의 승패')
    g = G(vm); e = g.foe(30, n=100); g.see(e, g.p); vm.members[e][g.w.sol] += 50; g.round(e, g.p); check(g.rec() == (1, 0), '늘어난 방어 쪽'); g = G(vm); e = g.foe(30, n=100); g.see(g.p, e); vm.members[g.p] = {}; g.kill(e, 10); g.round(g.p, e); check(g.rec() == (1, 0), '아무도 없는 차례')
    # 다 다친 군대: 몫 0, 나누기 안전
    g = G(vm); e = g.foe(30, n=100); g.see(g.p, e); vm.members[g.p] = {g.w.c0: 1}; vm.wounded[(g.p, g.w.c0)] = 1; g.kill(e, 10); g.round(g.p, e); check(g.rec() == (1, 0), f'전멸한 차례 {g.rec()}')
    # 중단: 1시간 처리
    g = G(vm); e = g.foe(30, n=100); g.see(g.p, e); g.kill(e, 100); g.round(g.p, e); vm.parties[g.p]['battle'] = e; vm.run('omcs_bt_tick'); check(g.rec()[0] == 1, '아직 전투 중'); vm.parties[g.p]['battle'] = -1; g.hours(); check(g.st() == (60, 100 * lv // 100 // 4, 0, 0) and g.rec() == (0, 0), f'중단 {g.st()}')
    g = G(vm); e = g.foe(30, n=100); g.see(g.p, e); g.kill(e, 8); g.round(g.p, e); vm.parties[g.p]['active'] = False; vm.run('omcs_bt_tick'); check(g.st()[0] == 57 and g.st()[2] == 0 and g.rec() == (0, 0), '군대를 잃으면 패배')
    g = G(vm); e = g.foe(30, n=100); g.see(g.p, e); g.round(g.p, e); g.w.c(0, C.C_STATE, 0); vm.run('omcs_bt_settle', 0, 1); check(g.w.c(0, M.C_WIN) == 0 and g.rec() == (0, 0), '빈 자리'); g = G(vm); g.w.a(0, W.A_DEST, 5000); vm.run('omcs_bt_settle', 0, 1); check(g.st() == (60, 0, 0, 0) and g.rec() == (0, 0), '열리지 않은 기록')
    for d, res, want in ((50, 1, 1), (0, 1, 0), (50, 0, 0), (50, 2, 0), (199, 1, 1), (200, 1, 2)):
        g = G(vm); g.w.a(0, W.A_OPEN, 1); g.w.a(0, W.A_DEST, d); vm.run('omcs_bt_settle', 0, res); check(g.st()[1] == want, f'작은 전투 {d} {res}: {g.st()}')
    # 한쪽이 이미 전멸한 차례는 새 전투가 아니다
    for side in (0, 1):
        for who in (0, 1):
            g = G(vm); e = g.foe(30, n=100); a, b = (g.p, e) if side == 0 else (e, g.p); t = (a, b)[who]; vm.members[t] = {}; vm.companions[t] = 0; g.see(a, b); check(vm.g('omcs_bt_on') == 0, f'전멸한 채 시작 {side} {who}'); g.round(a, b); vm.run('omcs_bt_end', (a, b)[1 - who], t); check(g.st() == (60, 0, 0, 0) and g.rec() == (0, 0), f'다시 정산하지 않음 {side} {who} {g.st()}')
    # 숙소
    for q, want in ((0, 100), (1, 110), (3, 130)):
        g = G(vm); vm.s('oso_lv_quarters', q); vm.s('oso_c_quarters_xpp', 10); g.w.a(0, W.A_OPEN, 1); g.w.a(0, W.A_DEST, 10000); vm.run('omcs_bt_settle', 0, 1); check(g.st()[1] == want, f'숙소 {q}: {g.st()}')
    # 함락: 명령 없는 군대(영주)만 여기서 공로. 공성 명령은 omcs_sg_run이
    for s, want in ((0, 1), (4, 1), (6, 0), (7, 0)):
        g = G(vm); g.see(g.t1, g.p); g.garr(g.t1, 1); g.round(g.t1, g.p); g.w.a(0, C.A_STATE, s); vm.run('omcs_bt_end', g.p, g.t1); check(g.st()[3] == want and g.st()[2] == 1 and g.sumof()[W.SIEGE] == 5 * want, f'함락 상태 {s}: {g.st()}')
    g = G(vm); g.see(g.t1, g.p); vm.run('omcs_bt_end', g.p, g.t1); check(g.st()[3] == 0, '싸우지 않은 함락'); g = G(vm); vm.parties[g.p]['att'] = g.t2; e = g.foe(25, n=20); g.see(g.t2, e); g.kill(e, 20); g.round(g.t2, e); vm.run('omcs_bt_end', g.t2, e); check(g.st()[2] == 1 and g.st()[3] == 0, '거점 방어의 승리'); g = G(vm); g.see(g.v, g.p); g.round(g.v, g.p); vm.run('omcs_bt_end', g.p, g.v); check(g.st()[3] == 0, '마을은 함락이 아님'); g = G(vm); vm.parties[g.p]['att'] = g.t2; e = g.foe(25, n=20); g.see(g.t2, e); g.round(g.t2, e); vm.run('omcs_bt_end', e, g.t2); check(g.st()[3] == 0 and g.st()[0] == 57, '함락당한 쪽')


def player_tests(vm):
    def g_(**kw):
        g = G(vm, **kw); g.e = g.foe(30, n=100); vm.s('g_enemy_party', g.e); vm.members[vm.mainp] = {g.w.sol: 100}; vm.companions[vm.mainp] = 100; vm.hours = 240; return g

    def start(g):
        g.load(g.p, g.e); vm.regs[0] = 77; vm.run('omcs_pb_start'); check(vm.regs[0] == 77, '레지스터 보존')
    lv = lambda g: vm.level[g.w.sol]  # noqa: E731
    g = g_(); vm.parties[g.p]['slots'][JS] = 241; start(g); check(vm.g('omcs_pb_open') == 1 and vm.g('omcs_pb_enemy') == g.pw(g.e), '시작'); a, m = g.pw(g.p), g.pw(vm.mainp); vm.run('omcs_pb_end', 1); D_ = 100 * lv(g); ex = D_ * a // (a + m) // 100; check(g.st() == (62, ex, 1, 0) and g.st(1) == (60, 0, 0, 0) and vm.parties[g.p]['slots'][JS] == 0 and vm.g('omcs_pb_open') == 0, f'승리 {g.st()} {ex}'); vm.run('omcs_pb_end', 1); check(g.st()[2] == 1, '두 번째는 무시')
    for h, want in ((240, 1), (241, 1), (242, 0), (300, 0), (239, 0)):
        g = g_(); vm.parties[g.p]['slots'][JS] = 241; start(g); vm.hours = h; vm.run('omcs_pb_end', 1); check(g.st()[2] == want, f'합류 시각 {h}: {g.st()}')
    g = g_(); start(g); vm.run('omcs_pb_end', 1); check(g.st()[2] == 0, '합류하지 않음'); g = g_(); vm.hours = 0; vm.parties[g.p]['slots'][JS] = 0; start(g); vm.run('omcs_pb_end', 1); check(g.st()[2] == 0, '시각 0'); g = g_(); vm.parties[g.p]['slots'][JS] = 241; vm.run('omcs_pb_end', 1); check(g.st()[2] == 0, '열리지 않은 전투')
    # 도운 군대: 그 군대와 그에 붙은 군대
    g = g_(); vm.s('g_ally_party', g.p); p1 = g.w.a(1, 0); vm.parties[p1]['att'] = g.p; start(g); a, b, m = g.pw(g.p), g.pw(p1), g.pw(vm.mainp); vm.run('omcs_pb_end', 1); D_ = 100 * lv(g); check(g.st()[:3] == (62, D_ * a // (a + b + m) // 100, 1) and g.st(1)[:3] == (62, D_ * b // (a + b + m) // 100, 1), f'도운 군대 {g.st()} {g.st(1)}')
    g = g_(); l = g.lord(30); vm.s('g_ally_party', l); vm.parties[g.p]['att'] = l; start(g); a, b, m = g.pw(g.p), g.pw(l), g.pw(vm.mainp); vm.run('omcs_pb_end', 1); check(g.st()[1] == 100 * lv(g) * a // (a + b + m) // 100 and g.st()[2] == 1, f'영주를 도움 {g.st()}')
    g = g_(); vm.s('g_ally_party', 0); vm.parties[g.p]['att'] = 0; start(g); vm.run('omcs_pb_end', 1); check(g.st()[2] == 0, '도운 부대 없음')
    g = g_(); l = g.lord(30); vm.s('g_ally_party', l); vm.parties[g.p]['slots'][JS] = 241; start(g); vm.parties[l]['active'] = False; a, m = g.pw(g.p), g.pw(vm.mainp); vm.run('omcs_pb_end', 1); check(g.st()[1] == 100 * lv(g) * a // (a + m) // 100, '사라진 아군')
    # 패배: 남은 적을 뺀 몫의 1/4
    g = g_(); vm.parties[g.p]['slots'][JS] = 241; start(g); g.kill(g.e, 60); a, m = g.pw(g.p), g.pw(vm.mainp); vm.run('omcs_pb_end', 0); check(g.st() == (57, 60 * lv(g) * a // (a + m) // 100 // 4, 0, 0), f'패배 {g.st()}'); g = g_(); vm.parties[g.p]['slots'][JS] = 241; start(g); a, m = g.pw(g.p), g.pw(vm.mainp); vm.parties[g.e]['active'] = False; vm.run('omcs_pb_end', 0); check(g.st()[:2] == (57, 100 * lv(g) * a // (a + m) // 100 // 4), f'사라진 적 {g.st()}'); g = g_(); vm.parties[g.p]['slots'][JS] = 241; start(g); vm.members[g.e][g.w.sol] = 900; vm.run('omcs_pb_end', 0); check(g.st() == (57, 0, 0, 0), '늘어난 적')
    # 자동 전투의 기록이 열려 있으면 함께 정산
    g = g_(); g.w.a(0, W.A_OPEN, 1); g.w.a(0, W.A_DEST, 5000); vm.parties[g.p]['slots'][JS] = 241; start(g); a, m = g.pw(g.p), g.pw(vm.mainp); vm.run('omcs_pb_end', 1); check(g.st()[1] == (5000 + 100 * lv(g) * a // (a + m)) // 100 and g.st()[2] == 1, '이어진 전투')
    g = g_(); vm.parties[g.p]['active'] = False; vm.parties[g.p]['slots'][JS] = 241; start(g); vm.run('omcs_pb_end', 1); check(g.st()[2] == 0, '없어진 군대'); g = g_(); vm.parties[g.p]['slots'][JS] = 241; vm.members[g.p] = {g.w.c0: 1}; vm.wounded[(g.p, g.w.c0)] = 1; vm.members[vm.mainp] = {}; start(g); vm.run('omcs_pb_end', 1); check(g.st() == (62, 0, 1, 0), '전투력 0')
    # 경험과 능력
    g = G(vm); w = g.w; names = list(SK)[:5]; sk = lambda: [vm.tskill[(w.c0, SK[n])] for n in names]  # noqa: E731
    vm.run('omcs_exp', 0, 499); check(sk() == [4] * 5 and w.c(0, W.C_UPS) == 0, '499'); vm.run('omcs_exp', 0, 1); check(sum(sk()) == 21 and w.c(0, W.C_UPS) == 1 and any('능력이 5' in m for m in vm.msgs), f'500 {sk()}'); vm.run('omcs_exp', 0, 1500); check(sum(sk()) == 24 and w.c(0, W.C_UPS) == 4 and g.st()[1] == 2000, f'2000 {sk()}'); vm.run('omcs_exp', 0, 0); check(sum(sk()) == 24, '0'); seen = set()
    for _ in range(40):
        g = G(vm); vm.run('omcs_exp', 0, 500); seen.add(tuple(sk()).index(5))
    check(seen == set(range(5)), f'다섯 가지가 고루 {seen}')
    for k in [x for x in range(5) for _ in range(25)]:
        g = G(vm)
        for j, n in enumerate(names):
            vm.tskill[(w.c0, SK[n])] = 4 if j == k else 10
        vm.run('omcs_exp', 0, 500); check(sk() == [5 if j == k else 10 for j in range(5)], f'10은 넘지 않음 {k} {sk()}')
    g = G(vm)
    for n in names:
        vm.tskill[(w.c0, SK[n])] = 10
    vm.run('omcs_exp', 0, 1000); check(sk() == [10] * 5 and w.c(0, W.C_UPS) == 2, '모두 10이면 건너뜀'); g = G(vm); vm.s('omcs_c_gw_step', 100); vm.run('omcs_exp', 0, 5000); check(w.c(0, W.C_UPS) == 10 and sum(sk()) == 30, f'한 번에 10개까지 {sk()}'); vm.run('omcs_exp', 0, 0); check(w.c(0, W.C_UPS) == 20, '나머지는 다음에'); g = G(vm); g.w.c(0, M.C_EXP, 10 ** 8); vm.run('omcs_exp', 0, 10 ** 8); check(g.st()[1] == 10 ** 8, '한도'); g = G(vm); vm.run('omcs_exp', 1, 500); check(g.w.c(1, W.C_UPS) == 1 and sk() == [4] * 5, '다른 지휘관')


def rank_tests(vm):
    for s in range(4):
        g = G(vm, rank=s); w = g.w; g.ready(); check(g.rk() == 0, f'승급 {s}: {vm.regs[0]}'); cost = [1, 1, 1, 1]
        for j, (c, v) in enumerate(((M.C_DAY, None), (M.C_WIN, -1), (M.C_EXP, -1), (M.C_LOYAL, -1), (M.C_SIEGE, -1))):
            g = G(vm, rank=s); g.ready(); need = W.CONDS[j][2][s]; vm.run('omcs_rk_cond', 0, j); check((vm.regs[0], vm.regs[1]) == (need, need), f'조건 {s} {j} {vm.regs[0]}')
            if not need:
                vm.s(f'omcs_c_rk_{W.CONDS[j][0]}{s}', 1); check(g.rk() == 7, f'0인 조건의 설정 {s} {j}')
            if need:
                w.c(0, c, w.c(0, c) + (1 if c == M.C_DAY else -1)); check(g.rk() == 7 and vm.regs[2] == 4, f'조건 모자람 {s} {j}: {vm.regs[0]}'); g.ready(); vm.s(f'omcs_c_rk_{W.CONDS[j][0]}{s}', need + 1); check(g.rk() == 7, f'설정 {s} {j}')
        g = G(vm, rank=s); g.ready(); cost = vm.g(f'omcs_c_r{s + 1}_cost') - vm.g(f'omcs_c_r{s}_cost'); vm.s('omcs_budget', cost); check(g.rk() == 0 and vm.regs[1] == cost > 0, f'비용 {cost}'); vm.s('omcs_budget', cost - 1); check(g.rk() == 8, '예산 모자람'); vm.s('oso_lv_warhq', s + 1); check(g.rk() == 5, f'본부 {s}'); vm.s('oso_lv_warhq', s + 2); vm.s('omcs_budget', cost); check(g.rk() == 0, '본부 등급')
        vm.level[w.c0] = 1; vm.txp[w.c0] = 0; sk0 = {n: vm.tskill[(w.c0, x)] for n, x in SK.items()}; tot = sum(sum(m.values()) for m in vm.members.values()); lo = g.st()[0]; vm.s('omcs_wk_out', 0); w.a(0, W.A_TOLD, s + 1); vm.run('omcs_rk_up', 0, 0); check(vm.regs[0] == 0 and w.c(0, C.C_RANK) == s + 1 and vm.g('omcs_budget') == 0 and vm.g('omcs_wk_out') == cost and g.st()[0] == min(100, lo + 8) and g.sumof()[W.UP] == min(100, lo + 8) - lo and w.a(0, W.A_TOLD) == 0 and any('승급했습니다' in m for m in vm.msgs), f'승급 {s} {g.st()}')
        check(all(vm.tskill[(w.c0, SK[n])] == sk0[n] + 1 for n, _, _ in M.SKILLS), '지휘 능력 +1'); check(all(vm.tskill[(w.c0, SK[n])] == max(4, min(10, b + q * (s + 1))) for n, b, q in M.SKILLS2), '전투 능력'); check(vm.level[w.c0] >= vm.g(f'omcs_c_r{s + 1}_level') and all(vm.attr[(w.c0, a)] >= b + q * (s + 1) for a, (b, q) in enumerate(M.ATTR)) and all(vm.prof[(w.c0, p)] >= M.PROF[0] + M.PROF[1] * (s + 1) for p in range(M.N_PROF)), '능력치'); check(sum(sum(m.values()) for m in vm.members.values()) == tot, '병력 그대로'); check(s == 3 or vm.level[w.c0] < vm.g(f'omcs_c_r{s + 2}_level'), f'레벨 {vm.level[w.c0]}')
    g = G(vm, rank=4); vm.s('omcs_c_rk_siege0', 1); vm.s('omcs_c_rk_siege1', 1)
    for j in range(5):
        vm.run('omcs_rk_cond', 0, j); check(vm.regs[1] == 0, f'최고 계급의 조건 {j} {vm.regs[1]}')
    for free in (0, 1):      # R2-C11: 비용이 0이면 알림에 돈 이야기가 없다
        g = G(vm); g.ready(); vm.s('oso_ch_mfree', free); vm.msgs = []; vm.run('omcs_rk_up', 0, 0); m_ = [m for m in vm.msgs if '승급했습니다' in m]
        check(len(m_) == 1 and (m_[0].endswith('승급했습니다.') if free else '디나르' in m_[0]), f'R2-C11 승급 알림(면제 {free}) {m_}')
    vm.s('oso_ch_mfree', 0)
    g = G(vm, rank=4); g.w.c(0, M.C_WIN, 99); check(g.rk() == 4, '최고 계급'); vm.run('omcs_rk_up', 0, 0); check(g.w.c(0, C.C_RANK) == 4, '그대로')
    for nm, fn, why in [('꺼짐', lambda: vm.s('omcs_off', 1), 1), ('야영', lambda: vm.s('omcs_remote', 1), 2), ('포로', lambda: g.w.c(0, C.C_STATE, C.CS_PRISONER), 3), ('부상', lambda: g.w.c(0, C.C_STATE, C.CS_WOUNDED), 3), ('빈 자리', lambda: g.w.c(0, C.C_STATE, 0), 3), ('효과 정지', lambda: vm.s('oso_suspended', 1), 6)]:
        g = G(vm); g.ready(); fn(); check(g.rk() == why, f'승급 거부 {nm}: {vm.regs[0]}'); b = vm.g('omcs_budget'); vm.run('omcs_rk_up', 0, 0); check(vm.regs[0] == why and g.w.c(0, C.C_RANK) == 0 and vm.g('omcs_budget') == b, f'변화 없음 {nm}')
    g = G(vm); g.ready(); vm.s('omcs_remote', 1); check(g.rk(0, 1) == 0, '자동은 요새가 아니어도'); g = G(vm); g.ready(); g.lost = vm.parties[g.p].update(active=False); g.w.c(0, C.C_STATE, C.CS_WAIT); check(g.rk() == 0, '군대 없는 지휘관'); g = G(vm); w = g.w; g.ready(); vm.attr.update({(w.c0, a): 60 for a in range(4)}); vm.prof.update({(w.c0, p): 600 for p in range(M.N_PROF)}); vm.level[w.c0] = 60
    for n in SK:
        vm.tskill[(w.c0, SK[n])] = 10
    vm.run('omcs_rk_up', 0, 0); check(all(vm.attr[(w.c0, a)] == 60 for a in range(4)) and all(vm.prof[(w.c0, p)] == 600 for p in range(M.N_PROF)) and all(vm.tskill[(w.c0, SK[n])] == 10 for n in SK) and vm.level[w.c0] == 60, '낮추지 않음')
    for s in range(4):
        g = G(vm, rank=s); g.ready(); vm.s(f'omcs_c_r{s + 1}_cost', 0); check(g.rk() == 0 and vm.regs[1] == 0, '차액이 음수면 0')
    # ---- 강등
    for s in range(1, 5):
        g = G(vm, rank=s); w = g.w; cap = vm.g(f'omcs_c_r{s - 1}_base') * (100 + vm.g(f'omcs_c_r{s - 1}_extra')) // 100; vm.parties[g.p]['att'] = g.sh; w.a(0, A.A_TARGET_N, 9000); w.a(0, A.A_ELITE, 65); vm.members[g.p] = {w.c0: 1, w.sol: cap - 10, w.kn: 30}; vm.companions[g.p] = cap + 21; lo = g.st()[0]; sh0 = sum(vm.members.get(g.sh, {}).values()); check(g.dn() == (0, cap, 20), f'강등 검사 {s}: {g.dn()} {cap}'); w.a(0, W.A_TOLD, 3); vm.run('omcs_rk_down', 0); check(vm.regs[1] == 20, f'돌려보낸 수 {vm.regs[1]}'); vm.run('omcs_rank_info', s - 1); em = vm.regs[5]
        check(w.c(0, C.C_RANK) == s - 1 and vm.companions[g.p] == cap + 1 and sum(vm.members[g.sh].values()) == sh0 + 20 and vm.members[g.p][w.c0] == 1 and w.a(0, A.A_TARGET_N) == cap and w.a(0, A.A_ELITE) == em and g.st()[0] == lo - 15 and w.a(0, W.A_TOLD) == 0 and any('강등했습니다' in m for m in vm.msgs), f'강등 {s} {vm.companions[g.p]} {w.a(0, A.A_ELITE)}')
        check(vm.members[g.p].get(w.sol, 0) == cap - 30 and vm.members[g.p][w.kn] == 30 if vm.level[w.sol] < vm.level[w.kn] else True, '낮은 병종부터')
    g = G(vm, rank=1); cap = g.dn()[1]; vm.parties[g.p]['att'] = g.sh; lo, hi = sorted((g.w.sol, g.w.kn), key=lambda t: vm.level[t]); vm.members[g.p] = {g.w.c0: 1, lo: 15, hi: cap + 20}; vm.companions[g.p] = cap + 36; vm.run('omcs_rk_down', 0); check(vm.regs[1] == 35 and vm.members[g.p] == {g.w.c0: 1, hi: cap}, f'두 병종에 걸침 {vm.members[g.p]}')
    g = G(vm, rank=2); check(g.dn()[2] == 0, '모자라면 0'); g.w.a(0, A.A_TARGET_N, 60); g.w.a(0, A.A_ELITE, 0); vm.run('omcs_rk_down', 0); check(vm.regs[0] == 0 and vm.regs[1] == 0 and g.w.a(0, A.A_TARGET_N) == 60 and g.w.a(0, A.A_ELITE) == 20, f'넘지 않으면 밖에서도 {g.w.a(0, A.A_ELITE)}')
    for nm, fn, why in [('꺼짐', lambda: vm.s('omcs_off', 1), 1), ('야영', lambda: vm.s('omcs_remote', 1), 2), ('포로', lambda: g.w.c(0, C.C_STATE, C.CS_PRISONER), 3), ('평기사', lambda: g.w.c(0, C.C_RANK, 0), 10), ('전투', lambda: vm.parties[g.p].update(battle=5), 9), ('공성', lambda: g.w.a(0, C.A_STATE, 6), 9), ('참여', lambda: g.w.a(0, C.A_STATE, 7), 9), ('밖에서 넘침', lambda: (vm.members.update({g.p: {g.w.c0: 1, g.w.sol: 900}}), vm.companions.update({g.p: 901})), 11)]:
        g = G(vm, rank=1); fn(); r = g.w.c(0, C.C_RANK); check(g.dn()[0] == why, f'강등 거부 {nm}: {g.dn()}'); n = vm.companions[g.p]; vm.run('omcs_rk_down', 0); check(vm.regs[0] == why and g.w.c(0, C.C_RANK) == r and vm.companions[g.p] == n and g.st()[0] == 60, f'변화 없음 {nm}')
    g = G(vm, rank=3); vm.parties[g.p]['active'] = False; vm.companions[g.p] = 5000; g.w.c(0, C.C_STATE, C.CS_WAIT); check(g.dn()[0] == 0 and g.dn()[2] == 0, '군대 없는 지휘관'); vm.run('omcs_rk_down', 0); check(g.w.c(0, C.C_RANK) == 2, '강등')
    # ---- 자동 승급
    for mode in (0, 1, 2):
        g = G(vm); g.ready(); g.w.c(0, W.C_AUTO, mode); vm.run('omcs_gw_daily'); said = len([m for m in vm.msgs if '조건을 채웠습니다' in m]); check(g.w.c(0, C.C_RANK) == (mode == 2) and said == (mode == 1), f'자동 {mode} {said}'); vm.msgs = []; vm.run('omcs_gw_daily'); check(not any('조건을 채웠습니다' in m for m in vm.msgs) and g.w.c(0, C.C_RANK) == (mode == 2), f'되풀이하지 않음 {mode}')
    g = G(vm); g.ready(); g.w.c(0, W.C_AUTO, 1); vm.run('omcs_gw_daily'); vm.run('omcs_rk_up', 0, 0); g.ready(); vm.msgs = []; vm.run('omcs_gw_daily'); check(any('조건을 채웠습니다' in m for m in vm.msgs), '다음 계급은 다시 알림'); g = G(vm); g.ready(); g.w.c(0, W.C_AUTO, 2); vm.s('omcs_budget', 0); vm.run('omcs_gw_daily'); check(g.w.c(0, C.C_RANK) == 0, '예산이 없으면 안 함'); g = G(vm); g.ready(); g.w.c(0, W.C_AUTO, 1); g.w.c(0, M.C_WIN, 0); vm.run('omcs_gw_daily'); check(not vm.msgs, '조건이 모자라면 알리지 않음')


def up_msg_tests(vm):
    """능력 상승 알림: 하나만 10 미만이면 그 능력이 오르고 이름과 값이 나온다."""
    check(dict(K.TEXTS)['dt_sk'].startswith('지도력 {reg1}, 전술 {reg2}'), '상세 정보 화면의 능력 이름도 게임 화면과 같다')
    for (sk, _, _), name in zip(M.SKILLS, ['지도력', '전술', '훈련', '길찾기', '공성']):
        g = G(vm, 1); w = g.w
        for x, _, _ in M.SKILLS:
            vm.tskill[(w.c0, SK[x])] = 4 if x == sk else 10
        w.c(0, M.C_EXP, 0); w.c(0, W.C_UPS, 0); vm.msgs = []; vm.run('omcs_exp', 0, vm.g('omcs_c_gw_step')); check(vm.tskill[(w.c0, SK[sk])] == 5 and len(vm.msgs) == 1 and f'{name} 능력이 5' in vm.msgs[0], f'{name} 상승 알림 {vm.msgs}')


def heal_tests(vm):
    """부상: 하루 10%씩, 15%에서 회복해 대기로(같은 날). 다른 상태는 손대지 않는다."""
    g = G(vm, 3); w = g.w
    for i in (0, 1):
        vm.parties[w.a(i, 0)]['active'] = False
    vm.hurt = {w.c0, w.c0 + 1}; vm.health = {w.c0: 0, w.c0 + 1: 40}; vm.tslots[(w.c0 + 1, 8)] = g.sh if hasattr(g, 'sh') else w.sh; w.val(); check(w.c(0, 0) == C.CS_WOUNDED and w.c(1, 0) == C.CS_PRISONER and w.c(2, 0) == C.CS_ARMY, '부상과 포로')
    vm.msgs = []; vm.auto = {}; vm.run('omcs_heal'); check(vm.health[w.c0] == 10 and w.c0 in vm.hurt and not vm.msgs, f'하루 10% {vm.health}'); check(vm.health[w.c0 + 1] == 40 and not vm.auto, '포로와 군대는 그대로')
    vm.run('omcs_daily'); check(vm.health[w.c0] == 20 and w.c(0, 0) == C.CS_WAIT, f'같은 날 대기로 {w.c(0, 0)}'); check(sum('부상에서 회복' in m for m in vm.msgs) == 1, f'알림 {vm.msgs}')
    vm.msgs = []; vm.run('omcs_daily'); check(vm.health[w.c0] == 20 and not any('회복' in m for m in vm.msgs), '한 번만')
    vm.run('omcs_draft_new', 0, 0); vm.s('omcs_budget', 10 ** 7); vm.members[w.sh] = {w.sol: 500}; vm.companions[w.sh] = 500; vm.run('omcs_army_create', 0); check(vm.regs[0] == 1 and w.a(0, 0) > 0, '다시 편성')


def ui_tests(out):
    vm = VM(out); TM.load_items(out, vm); S = {}; T = vm.trp
    for f, name, ops in pa.walk(out):
        if f == 'presentations' and name in U.NEW_PRSNT:
            S.setdefault(name, []).append(ops)
    ov = lambda k: vm.tslots.get((T[O.STORE], k), -1)  # noqa: E731

    def load(n):
        vm.overlays.clear(); vm.ovpos.clear(); vm.ovsize.clear(); vm.ovflag.clear(); vm.ovrow.clear(); vm.next_ov = 0; vm.opened = []; vm.ops(S[n][0]); x = TO.overlaps(vm); check(not x, f'{n} 겹침 {x[:4]}')
        for b in TO.boxes(vm):
            check(b[1] >= 0 and b[2] <= 1000 and b[3] >= 0 and b[4] <= 750, f'{n} 화면 밖 {b}')
        return [o[1] for o in vm.overlays.values() if o[1]]
    click = lambda n, k: (check(ov(k) >= 0, f'{n} 단추 {k} 없음'), setattr(vm, 'opened', []), vm.ops(S[n][2], ov(k), 0))  # noqa: E731

    def esc(n):
        vm.key = 1; vm.opened = []; vm.ops(S[n][1]); vm.key = None
    okb, no = O.CONFIRM_SLOTS; R, u = W.RANK, W.UK; say = lambda: vm.overlays[ov(u + 4)][1]  # noqa: E731
    g = G(vm); w = g.w; vm.s('omcs_sel', 0); vm.s('oso_confirm', 0); g.ready(); t = load(R); check(any('현재 계급: ' in x for x in t) and '복무 일수 30/30: 충족' in t and '전투 승리 5/5: 충족' in t and '공성 성공 0/0: 충족' in t and '승급할 수 있습니다.' in t and any(x.startswith('다음 계급: 기사대장, 승급 비용 ') for x in t) and '군사 본부 2등급 필요 (현재 5등급): 충족' in t and '자동 승급: 끔' in t, f'계급 {t}')
    click(R, u + 3); check(w.c(0, W.C_AUTO) == 1, '자동'); t = load(R); check('자동 승급: 승인 후' in t, '자동 표시'); click(R, u + 3); load(R); click(R, u + 3); check(w.c(0, W.C_AUTO) == 0, '순환'); w.c(0, M.C_WIN, 0); t = load(R); check('전투 승리 0/5: 부족' in t and W.UP_WHY[7] in t, '부족'); click(R, u); check(vm.g('oso_confirm') == 0 and say() == W.UP_WHY[7], '거부'); click(R, u + 1); check(say() == W.UP_WHY[10], '강등 거부'); g.ready(); load(R); click(R, u); check(vm.g('oso_confirm') == W.CF_UP, '승급 확인'); t = load(R); check(any('승급합니다' in x for x in t), '확인 문구'); click(R, no); check(vm.g('oso_confirm') == 0 and w.c(0, C.C_RANK) == 0, '취소'); vm.s('oso_confirm', W.CF_UP); esc(R); check(vm.g('oso_confirm') == 0 and vm.opened == [R], '확인 Esc'); vm.s('oso_confirm', W.CF_UP); load(R); click(R, okb); check(w.c(0, C.C_RANK) == 1 and vm.opened == [R] and vm.g('oso_confirm') == 0, '승급')
    load(R); click(R, u + 1); check(vm.g('oso_confirm') == W.CF_DOWN, '강등 확인'); t = load(R); check(any('강등합니다' in x and '충성도가 15' in x for x in t), f'강등 문구 {t}'); click(R, okb); check(w.c(0, C.C_RANK) == 0, '강등'); load(R); click(R, u + 2); check(vm.opened == [K.DETAIL], '뒤로'); esc(R); check(vm.opened == [K.DETAIL], 'Esc'); w.c(0, C.C_RANK, 4); t = load(R); check('가장 높은 계급입니다.' in t and W.UP_WHY[4] in t, '최고 계급'); vm.s('omcs_sel', 40); load(R); check(vm.opened == [K.LIST], '없는 지휘관')
    vm.s('omcs_sel', 0); L = W.LOYAL_P; vm.run('omcs_loyal', 0, 0); t = load(L); check(any(x.startswith('충성도 ') for x in t) and '전투 승리: 2' in t and '강등: -15' in t and any('오른 능력 0개' in x for x in t), f'충성도 {t}')
    # 수정 지시서 3 DSN-37: 좌우 두 상자 위에 소제목(증가 요인·감소 요인). 머리 줄과 같은 높이, 왼쪽 상자의 왼쪽 끝·오른쪽 상자의 오른쪽 끝에 맞추고 서로 겹치지 않는다
    hb = {b[0]: b for b in TO.boxes(vm) if b[0] in ('증가 요인', '감소 요인', '모집한 뒤 원인별로 바뀐 충성도')}
    check(len(hb) == 3 and hb['증가 요인'][1] == 66 and hb['감소 요인'][2] == 934 and len({b[3] for b in hb.values()}) == 1 and hb['증가 요인'][3] >= 500 and not TO.overlaps(vm), f'DSN-37 충성도 소제목 {hb} {TO.overlaps(vm)}')
    click(L, W.UL); check(vm.opened == [K.DETAIL], '뒤로'); esc(L); check(vm.opened == [K.DETAIL], 'Esc')
    for pg, name in ((7, '성장'), (8, '승급 조건 (기사대장, 고위기사)'), (9, '승급 조건 (군단장, 총사령관)')):
        vm.tslots[(T[O.STORE], O.CFG_PAGE_SLOT)] = pg; t = load(U.CONFIG); check(f'{name} ({pg + 1}/10쪽)' in t and all(p[4] in t for p in W.PARAMS if p[5] == pg), f'설정 {pg} {t[:6]}')


# 다른 조건이 같은 결과를 내는 것. (스크립트, 연산 글자). 같은 글자가 그 스크립트에 여러 번 나오면 (스크립트, 연산 글자, 몇 번째(0부터))로 적는다(수정 지시서 5 OMCS-C07)
EQ = {('omcs_bt_end', 'gt :l22 0'), ('omcs_bt_end', 'ge :l23 0'), ('omcs_bt_round', 'gt :l22 0'), ('omcs_bt_round', 'ge :l23 0'), ('omcs_bt_round', 'val_min :l25 :l27'), ('omcs_bt_round', 'val_max :l27 1'),
      ('omcs_bt_see', 'gt :l22 0'), ('omcs_bt_see', 'ge :l23 0'), ('omcs_bt_see', 'gt omcs_bt_on 0'), ('omcs_bt_settle', 'val_max :l5 0'), ('omcs_bt_tick', 'eq :l2 1'), ('omcs_dn_check', 'gt :l4 0'),
      ('omcs_exp', '!ge :l24 10', 1), ('omcs_exp', 'val_sub :l9 1', 4), ('omcs_loyal', 'eq :l1 0'), ('omcs_pb_end', 'gt g_enemy_party 0'), ('omcs_pb_end', 'val_max :l3 0'), ('omcs_pb_end', 'gt g_ally_party 0', 0), ('omcs_pb_end', 'gt :l22 0'),
      ('omcs_rk_check', 'eq :l5 0'), ('omcs_rk_cond', 'eq :l1 4', 0), *[('omcs_rk_cond', 'eq :l1 0', n) for n in (1, 2, 3, 4)], ('omcs_rk_down', 'eq :l5 1'), ('omcs_rk_down', 'gt :l3 0'), ('omcs_rk_down', 'ge :l8 0'),
      ('omcs_rk_stats', 'eq :l1 0'), ('omcs_rk_stats', 'eq :l1 1'), *[('omcs_rk_stats', 'val_min :l7 10', n) for n in range(5, 14)]}      # val_min :l7 10의 앞 5개(숙련도 뒤의 것)는 변이 대상이다


def eq_index(full):
    """EQ가 가리키는 (스크립트, 연산 순번)들. 글자가 없거나, 몇 번째인지 적지 않았는데 여러 번 나오거나, 적었는데 한 번뿐이면 멈춘다."""
    out = set()
    for k, op, *nth in EQ:
        at = [i for i, x in enumerate(full[k]) if x == op]
        assert (len(at) > 1 and nth[0] < len(at)) if nth else len(at) == 1, (k, op, nth, at)
        out.add((k, at[nth[0] if nth else 0]))
    return out


def main():
    if TC.SRC is None:
        raise SystemExit('사용: py -I -X utf8 tools/wbmerge/test_omcs_growth.py <체인 출력의 base16>')
    tmp = tempfile.mkdtemp(prefix='omcs_growth_'); out = os.path.join(tmp, 'out'); lay = json.load(open(P.DEF_LAYOUT, encoding='utf-8')); P.build(TC.SRC, out, lay); N0 = TO.load_names(TC.SRC); u, kn = A.units(TC.SRC, N0); TA.UN.extend(u); TA.KNOWN.update(kn); ids = M.skill_ids(TC.SRC, [s for s, _, _ in M.SKILLS + M.SKILLS2]); SK.update({k: v & 0xFFFFFF for k, v in ids.items()})

    def vmof(d):
        vm = VM(d); TM.load_items(d, vm); return vm
    parts = [loyal_tests, battle_tests, player_tests, rank_tests, heal_tests, up_msg_tests]
    for k, (n, f) in enumerate(zip(('충성도', '자동 전투', '플레이어 전투와 경험', '승급과 강등', '부상 회복', '능력 상승 알림'), parts), 1):
        print(f'[{k}] {n}'); f(vmof(out))
    print('[7] 화면'); ui_tests(out); TO.zone_sweep(check, 'test_omcs_growth', danger=('강등',)); print('[8] 변이'); quiet[0] = True; n0 = len(bad); full = W.scripts(TC.SRC, ids); n = 0; jobs = []; EQI = eq_index(full); rk0 = ('omcs_rk_stats', full['omcs_rk_stats'].index('eq :l1 0'))
    where = {'omcs_loyal': 0, 'omcs_gw_act': 0, 'omcs_gw_gear': 0, 'omcs_bt_see': 1, 'omcs_bt_round': 1, 'omcs_bt_settle': 1, 'omcs_bt_end': 1, 'omcs_gw_siege': 1, 'omcs_bt_tick': 1, 'omcs_pb_start': 2, 'omcs_pb_end': 2, 'omcs_exp': 2, 'omcs_rk_cond': 3, 'omcs_rk_check': 3, 'omcs_rk_stats': 3, 'omcs_rk_up': 3, 'omcs_dn_check': 3, 'omcs_rk_down': 3, 'omcs_gw_daily': 3, 'omcs_heal': 4}
    for k, part in where.items():
        for i, op in enumerate(full[k]):
            h = op.split()[0].lstrip('!'); alts = []
            if h in ('eq', 'ge', 'gt', 'is_between', 'party_is_active', 'troop_is_wounded'):
                alts = ['eq 0 0', 'eq 0 1']
            elif h in ('troop_set_health', 'display_message', 'troop_set_slot', 'party_set_slot', 'val_max', 'val_min', 'val_clamp', 'troop_set_skill', 'troop_set_attribute', 'troop_set_proficiency') or (h == 'val_add' and op.split()[2] not in ('100', '116')) or (h == 'val_sub') or (h == 'assign' and op.split()[1].startswith('omcs_')) or op.startswith(('call_script omcs_loyal', 'call_script omcs_bt_settle', 'call_script omcs_exp', 'call_script omcs_gw_', 'call_script omcs_rk_', 'call_script omcs_move')):
                alts = ['assign :l99 0']
            jobs += [(k, full[k][:i] + [b] + full[k][i + 1:], f'{k} {i} [{full[k][i - 1]}] {op} → {b}', part) for b in alts if not ((k, i) in EQI and (b != 'eq 0 1' or (k, i) == rk0))]
    step, off = (int(x) for x in os.environ.get('MUT_STEP', '1,0').split(',')); name = os.environ.get('MUT_NAME', ''); jobs = [x for x in jobs if name in x[2]]
    if os.environ.get('MUT_PART') == '-1':
        jobs = []
    for j, (k, body, label, part) in enumerate(jobs):
        if j % step != off:
            continue
        d = os.path.join(tmp, 'm'); old = P.BODIES.get(k); P.BODIES[k] = body; TC.fast(out, d, k)
        if old is None:
            del P.BODIES[k]
        else:
            P.BODIES[k] = old
        n += 1; caught = False
        for f in [parts[part]] + [x for x in parts if x is not parts[part]]:
            try:
                f(vmof(d)); caught = len(bad) > n0
            except (AssertionError, KeyError, IndexError, StopIteration, ValueError, RuntimeError, RecursionError, ZeroDivisionError, TypeError, TO.Fail):
                caught = True
            del bad[n0:]
            if caught:
                break
        shutil.rmtree(d, ignore_errors=True)
        if not caught:
            print('  변이를 잡지 못함:', label, flush=True); bad.append(label); n0 += 1
    print(f'  변이 {n}개', flush=True); shutil.rmtree(tmp, ignore_errors=True); print('결과:', '통과' if not bad else f'실패 {len(bad)}건'); sys.exit(bool(bad))


if __name__ == '__main__':
    main()
