"""OMCS 자율 작전(P29) 시험. py -I -X utf8 test_omcs_ai.py [16단계 출력]

적 표(갈래·무리), 목표 고르기(따로 쓴 계산과 무작위 비교), 성향 차이, 후퇴·귀환·손실·포기, 직접 명령 중 목표 불변, 한 시간 처리 상한, 12시간 연속, 화면, 변이."""
import json
import os
import random
import shutil
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, '..', 'pctf'))
import test_omcs_core as TC  # noqa: E402  (sys.argv를 읽는다)
import test_omcs_cmd as TM  # noqa: E402
import test_omcs_army as TA  # noqa: E402
import test_omcs_order as TD  # noqa: E402
import test_oso as TO  # noqa: E402
import oso_patch as O  # noqa: E402
import omcs_patch as P  # noqa: E402
import omcs_core as C  # noqa: E402
import omcs_cmd as M  # noqa: E402
import omcs_army as A  # noqa: E402
import omcs_order as D  # noqa: E402
import omcs_ai as AI  # noqa: E402
import omcs_ui as U  # noqa: E402
import omcs_ui_order as KO  # noqa: E402
import phase0_audit as pa  # noqa: E402

bad, quiet = [], [False]
FOE, FOE2, ALLY = 25, 26, 19


def check(c, m):
    if not c:
        bad.append(m)
        if not quiet[0] and len(bad) <= 40:
            print('  실패:', m)


class G(TD.G):
    """군대 0은 요새 안, 균형형. 요새 0, t2 우리 도시 25, v 우리 마을 30, t1 적 도시 40."""
    def __init__(self, vm, stance=2):
        super().__init__(vm); vm.relation[FOE2] = -10; vm.relation[(self.w.psf, FOE2)] = -10; self.st(stance); vm.s('omcs_ai_cur', 0); vm.parties[vm.mainp]['slots'] = {}; vm.pos[vm.mainp] = 500; vm.hours = 240; vm.parties[self.v]['slots'][7] = -1; vm.relation[(FOE, FOE2)] = vm.relation[(FOE2, FOE)] = 0

    def st(self, s, i=0):
        self.w.a(i, AI.A_STANCE, s)

    def goal(self, i=0):
        return self.w.a(i, AI.A_GOAL), self.w.a(i, AI.A_OBJ)

    def foe(self, pos=20, n=10, **kw):
        kw.setdefault('fac', FOE); return super().foe(pos=pos, n=n, **kw)

    def power(self, p):
        self.vm.run('oso_op_power', p); return self.vm.regs[0]

    def n(self, i=0):      # 군대 번호 → 파티
        return self.w.a(i, 0)

    def hours(self, k):
        for _ in range(k):
            self.vm.hours += 1; self.tick()


def scan_tests(vm):
    for nm, pos, kw, cat in [('요새', 10, {}, 4), ('왕국 거점', 31, {}, 0), ('그 밖', 75, {}, None), ('닿는 적', 39, dict(), 1)]:
        g = G(vm); vm.parties[g.v]['active'] = True; e = g.foe(pos, **kw)
        if nm == '닿는 적':
            vm.pos[g.t2] = vm.pos[g.v] = 900
        vm.run('omcs_ai_scan'); got = {g.d(AI.T_P + k): g.d(AI.T_C + k) for k in range(g.d(AI.T_N))}; check(got.get(e) == cat, f'갈래 {nm}: {got.get(e)}')
    g = G(vm); e = g.foe(31); vm.parties[g.t2]['slots'][7] = vm.parties[g.v]['slots'][7] = g.w.player; vm.run('omcs_ai_scan'); check(g.d(AI.T_C) == 2, '플레이어 영지')
    g = G(vm); vm.pos[g.t2] = vm.pos[g.v] = 900; e = g.foe(30); f = g.foe(34, fac=g.w.psf, typ=13); vm.run('omcs_ai_scan'); check(g.d(AI.T_C) == 3, '영주 부대 곁'); vm.pos[f] = 35; vm.run('omcs_ai_scan'); check(g.d(AI.T_C) == 1, '아군이 멀면 그 밖'); vm.pos[vm.mainp] = 28; vm.run('omcs_ai_scan'); check(g.d(AI.T_C) == 3, '플레이어 곁')
    for nm, fn in [('중립', lambda e: vm.party_fac.update({e: ALLY})), ('거점 안', lambda e: vm.parties[e].update(att=g.t1)), ('농부', lambda e: vm.parties[e].update(pt=vm.N['pt'].index(AI.SAFE[0]))), ('상단', lambda e: vm.parties[e].update(pt=vm.N['pt'].index(AI.SAFE[1]))), *[(f'우리 부대 {k}', lambda e, k=k: vm.parties[e].update(pt=vm.N['pt'].index(k))) for k in (C.PT, O.OP_PT, 'pt_stronghold_patrol')], ('사라짐', lambda e: vm.parties[e].update(active=False)), ('모두 부상', lambda e: vm.wounded.update({(e, g.w.sol): 10}))]:
        g = G(vm); e = g.foe(8); fn(e); vm.run('omcs_ai_scan'); check(g.d(AI.T_N) == 0, f'표에서 뺌 {nm}')
    g = G(vm); a, b, c, d = g.foe(8), g.foe(9), g.foe(11), g.foe(9, fac=FOE2); vm.run('omcs_ai_scan'); T = {g.d(AI.T_P + k): g.d(AI.T_G + k) for k in range(g.d(AI.T_N))}; w = g.power(a); check(T == {a: 4 * w, b: 4 * w, c: 4 * w, d: 4 * w}, f'무리 {T} {w}')
    vm.relation[(FOE, FOE2)] = vm.relation[(FOE2, FOE)] = -5; vm.run('omcs_ai_scan'); T = {g.d(AI.T_P + k): g.d(AI.T_G + k) for k in range(g.d(AI.T_N))}; check(T[a] == 3 * w and T[d] == w, '서로 적대하면 따로')
    g = G(vm); [g.foe(8) for _ in range(130)]; vm.run('omcs_ai_scan'); check(g.d(AI.T_N) == 120, '표 한도')
    g = G(vm, 0); g.foe(8); vm.run('omcs_ai_scan'); check(g.d(AI.T_N) == 0, '자율 작전·명령이 없으면 살피지 않음'); g.w.a(0, C.A_CMD, 3); vm.run('omcs_ai_scan'); check(g.d(AI.T_N) == 1, '명령이 있으면 살핌')


def best(g, i=0):
    """따로 쓴 목표 점수."""
    vm = g.vm; s = g.w.a(i, AI.A_STANCE); p = g.n(i); my = g.power(p); ratio = {1: 130, 2: 100, 3: 80}[s]; now, best_, at = vm.hours, 0, -1
    for k in range(g.d(AI.T_N)):
        e, grp, cat = g.d(AI.T_P + k), g.d(AI.T_G + k), g.d(AI.T_C + k); d = abs(vm.pos[e] - vm.pos[p])
        if grp * 100 > my * ratio or d > (AI.REACH_ATTACK[s] if cat == 1 else AI.REACH[cat]) or (cat in (1, 3) and abs(vm.pos[e] - vm.pos[g.sh]) > 80) or (e == g.w.a(i, AI.A_SKIP) and now < g.w.a(i, AI.A_SKIPT)):
            continue
        m = AI.MULT[s][cat] * (2 if cat == g.w.a(i, AI.A_PRIO) else 1); sc = min(300, my * 100 // grp) * m // (d + 5) * 10
        if g.goal(i) == (1, e):
            sc = sc * 3 // 2
        if sum(g.power(g.n(j)) for j in range(60) if j != i and g.goal(j) == (1, e) and g.n(j)) >= grp * 13 // 10:
            sc //= 2
        sc = max(sc, 1)
        if sc > best_:
            best_, at = sc, k
    return at


def pick_tests(vm):
    rnd = random.Random(11)
    for t in range(160):
        g = G(vm, 1 + t % 3); g.w.a(0, AI.A_PRIO, t % 5); g.out(rnd.randrange(0, 60)); g.mk(1, 0); g.mk(2, 0); es = [g.foe(rnd.randrange(0, 110), n=rnd.choice((2, 6, 15, 40, 90)), fac=rnd.choice((FOE, FOE2))) for _ in range(8)]
        if t % 4 == 1:
            g.w.a(0, AI.A_GOAL, 1); g.w.a(0, AI.A_OBJ, es[0])
        if t % 4 == 2:
            g.w.a(0, AI.A_SKIP, es[1]); g.w.a(0, AI.A_SKIPT, 240 + rnd.choice((-1, 0, 5)))
        if t % 4 == 3:
            for j in (1, 2):
                g.w.a(j, AI.A_GOAL, 1); g.w.a(j, AI.A_OBJ, es[j % 2])
        if t % 5 == 0:
            vm.parties[g.t2]['slots'][7] = g.w.player
        vm.run('omcs_ai_scan'); my = g.power(g.p); vm.run('omcs_ai_pick', 0, g.p, my); got = vm.regs[0]; want = best(g); check(got == want, f'목표 {t}: {got} != {want}')
    for cur, want in ((0, 1), (1, 0)):      # 지금 쫓는 적은 조금 멀어도 바꾸지 않는다
        g = G(vm); vm.pos[g.t2] = vm.pos[g.v] = 900; g.out(40); a, b = g.foe(60, n=5), g.foe(21, n=5); g.w.a(0, AI.A_OBJ, a); g.w.a(0, AI.A_GOAL, cur); vm.run('omcs_ai_scan'); vm.run('omcs_ai_pick', 0, g.p, g.power(g.p)); k = vm.regs[0]; check(g.d(AI.T_P + k) == (a if cur else b), f'쫓던 적 {cur}')
    # 성향: 요새 곁의 적과 먼 들판의 적 가운데 무엇을 고르나
    res = {}
    for s in (1, 2, 3):
        g = G(vm, s); vm.pos[g.t2] = vm.pos[g.v] = 900; g.out(16); near, far = g.foe(9, n=5), g.foe(20, n=5); vm.run('omcs_ai_scan'); vm.run('omcs_ai_pick', 0, g.p, g.power(g.p)); res[s] = g.d(AI.T_P + vm.regs[0]) == near
    check(res == {1: False, 2: False, 3: True}, f'성향별 선택 {res}')
    for s, hit in ((1, True), (2, False), (3, False)):
        g = G(vm, s); vm.pos[g.t2] = vm.pos[g.v] = 900; g.foe(39, n=5); vm.run('omcs_ai_scan'); vm.run('omcs_ai_pick', 0, g.p, g.power(g.p)); check((vm.regs[0] >= 0) == hit, f'먼 적 {s}')
    # 한계 거리: 적군 공격·아군 지원만, 쫓던 적이 넘어가면 놓아준다
    for cat, pos, hit in ((1, 80, 1), (1, 81, 0), (3, 80, 1), (3, 81, 0), (0, 81, 1), (2, 81, 1)):
        g = G(vm, 1); vm.pos[g.t2] = 81 if cat in (0, 2) else 900; vm.pos[g.v] = 900; vm.pos[vm.mainp] = pos if cat == 3 else 500; g.out(70)
        if cat == 2:
            vm.parties[g.t2]['slots'][7] = g.w.player
        g.foe(pos, n=5); vm.run('omcs_ai_scan'); check(g.d(AI.T_C) == cat, f'한계 거리 갈래 {cat} {g.d(AI.T_C)}'); vm.run('omcs_ai_pick', 0, g.p, g.power(g.p)); check((vm.regs[0] >= 0) == bool(hit), f'한계 거리 {cat} {pos}')
    g = G(vm, 1); vm.pos[g.t2] = vm.pos[g.v] = 900; g.out(78); e = g.foe(80, n=5); g.hours(1); a = g.goal(); vm.pos[e] = 81; g.hours(1); check(a == (1, e) and g.goal()[0] == 2, f'한계를 넘으면 돌아옴 {a} {g.goal()}')
    for s in (1, 2, 3):      # 상대할 전투력 경계
        g = G(vm, s); e = g.foe(8); vm.run('omcs_ai_scan'); grp = g.d(AI.T_G); r = {1: 130, 2: 100, 3: 80}[s]; need = -(-grp * 100 // r); vm.run('omcs_ai_pick', 0, g.p, need); a = vm.regs[0]; vm.run('omcs_ai_pick', 0, g.p, need - 1); check(a == 0 and vm.regs[0] == -1, f'전투력 경계 {s}')
    g = G(vm); vm.run('omcs_ai_power', 0, g.p); a = vm.regs[0]; tac = M.skill_ids(TC.SRC, ['skl_tactics'])['skl_tactics']; vm.skill = {tac: 10, tac & 0xFFFFFF: 10}; vm.run('omcs_ai_power', 0, g.p); check(vm.regs[0] == a * 130 // 100, f'전술 {vm.regs[0]} {a}'); vm.skill = {}


def step_tests(vm):
    g = G(vm); check(g.goal() == (0, 0) and g.ai()[3] == g.sh and g.w.a(0, AI.A_LOSS) == 1, '시작'); g.hours(1); check(g.goal()[0] == 0 and g.ai()[3] == g.sh, '적이 없으면 요새 안')
    # 나가서 싸우고, 적이 사라지면 돌아온다
    g = G(vm); e = g.foe(8); g.hours(1); check(g.goal() == (1, e) and g.ai() == (4, e, 10, None) and g.w.a(0, C.A_STATE) == 4 and g.w.a(0, AI.A_GTIME) == 241, f'출전 {g.goal()} {g.ai()}'); vm.pos[g.p] = 1; g.hours(1); check(g.ai()[3] is None and g.goal()[0] == 1, '싸우러 나가면 요새 옆이라도 부르지 않음')
    g.out(8); vm.parties[e]['active'] = False; g.hours(1); check(g.goal() == (2, 0) and g.ai() == (1, g.sh, 0, None) and g.w.a(0, C.A_STATE) == 11, f'귀환 {g.goal()}'); g.out(1); g.hours(1); check(g.goal()[0] == 0 and g.ai()[3] == g.sh and g.w.a(0, C.A_STATE) == 0, '도착')
    g = G(vm); e = g.foe(8); g.hours(1); vm.parties[e]['pt'] = 2; vm.relation[FOE] = vm.relation[(g.w.psf, FOE)] = 0; g.out(8); g.hours(1); check(g.goal()[0] == 2, '번호를 다른 부대가 쓰면 버림')
    g = G(vm); e = g.foe(8); g.hours(1); vm.parties[e]['pt'] = 2; g.out(8); g.hours(3); check(g.goal() == (1, e) and g.w.a(0, AI.A_GTIME) == 242, '번호를 이어받은 적은 새 목표로 다시 시작')
    g = G(vm); e = g.foe(8); g.hours(1); g.out(1); vm.run('omcs_army_tick', 0, g.p); check(g.ai()[3] is None and g.ai()[0] == 4, '나가 있는 군대를 요새 옆에서 부르지 않음')
    g = G(vm); e = g.foe(8); g.hours(1); g.out(8); g.w.a(0, A.A_LEFT, 100); g.hours(1); check(g.goal()[0] == 2, '손실만 넘어도 귀환')
    g = G(vm); g.set(3, g.t2, 5); g.w.a(0, AI.A_GOAL, 3); vm.run('omcs_ai_off', 0); check(g.rec()[0] == 3, '명령 중 후퇴하던 군대의 자율을 꺼도 명령은 남음')
    for cat, stt in ((1, 5), (0, 4), (4, 4)):
        g = G(vm, 1); vm.pos[g.t2] = vm.pos[g.v] = 900
        if cat == 0:
            vm.pos[g.t2] = 30
        g.foe({1: 30, 0: 30, 4: 8}[cat]); g.hours(1); check(g.w.a(0, C.A_STATE) == stt, f'표시 상태 {cat}')
    # 자동 후퇴: 전투력 경계, 손실 허용별
    for lo, d in ((0, 110), (1, 150), (2, 200)):
        g = G(vm); g.w.a(0, AI.A_LOSS, lo); g.out(50); e = g.foe(58); vm.run('omcs_ai_scan'); grp = g.d(AI.T_G); need = -(-grp * 100 // d); vm.run('omcs_ai_danger', 0, g.p, need); a = vm.regs[0]; vm.run('omcs_ai_danger', 0, g.p, need - 1); check((a, vm.regs[0]) == (0, 1), f'후퇴 경계 {lo}'); vm.pos[e] = 59; vm.run('omcs_ai_danger', 0, g.p, 1); check(vm.regs[0] == 0, '거리 8 밖')
        g = G(vm); g.w.a(0, AI.A_LOSS, lo); g.w.a(0, A.A_LEFT, 100); n = 100 - AI.LOSS_PCT[lo]; vm.companions[g.p] = n + 1; vm.run('omcs_ai_danger', 0, g.p, 1); a = vm.regs[1]; vm.companions[g.p] = n; vm.run('omcs_ai_danger', 0, g.p, 1); check((a, vm.regs[1]) == (0, 1), f'손실 경계 {lo}')
    g = G(vm); g.out(50); e = g.foe(55, n=400); g.hours(1); check(g.goal()[0] == 3 and g.ai()[0] == 1 and g.ai()[2] == 0 and g.w.a(0, C.A_STATE) == 10 and any('물러납니다' in m for m in vm.msgs), f'후퇴 {g.goal()}'); k = len([m for m in vm.msgs if '물러납니다' in m]); g.hours(1); check(len([m for m in vm.msgs if '물러납니다' in m]) == k, '알림은 한 번')
    ref = g.ai()[1]; g.out(vm.pos[ref]); vm.pos[e] = vm.pos[ref] + 5; g.hours(1); check(g.ai()[3] == ref, '거점 안으로'); vm.pos[e] = vm.pos[ref] + 2; g.hours(1); check(g.ai()[3] == ref and g.goal()[0] == 3, '적이 가까운 동안 안에서 기다림'); vm.parties[e]['active'] = False; g.hours(1); check(g.goal()[0] == 2 and g.ai()[:2] == (1, g.sh), '위험이 지나면 돌아옴')
    g = G(vm); g.w.a(0, AI.A_NORET, 1); g.out(50); g.foe(55, n=400); g.hours(1); check(g.goal()[0] == 2, '자동 후퇴 끔'); g = G(vm); e = g.foe(6, n=400); g.hours(1); check(g.ai()[3] == g.sh and g.goal()[0] == 0, '요새 안에서는 강한 적이 와도 그대로')
    # 손실·출전 하한·부상
    g = G(vm); e = g.foe(8); g.hours(1); g.out(8); t = max((x for x in vm.members[g.p] if x != g.w.c0), key=vm.members[g.p].get); vm.companions[g.p] -= 21; vm.members[g.p][t] -= 21; g.hours(1); check(g.goal()[0] == 2, '손실이 넘으면 귀환'); g.out(1); g.hours(1); check(g.ai()[3] == g.sh and g.goal()[0] == 0, '하한 아래면 요새에서 대기')
    g = G(vm); t = max((x for x in vm.members[g.p] if x != g.w.c0), key=vm.members[g.p].get); vm.members[g.p][t] = 50; vm.companions[g.p] = 1 + g.size(g.p); g.w.a(0, A.A_TARGET_N, g.size(g.p)); g.foe(8, n=2); vm.wounded[(g.p, t)] = g.size(g.p) * 40 // 100; g.hours(1); check(g.goal()[0] == 1, '건강 60%면 출전'); g = G(vm); vm.wounded[(g.p, max((x for x in vm.members[g.p] if x != g.w.c0), key=vm.members[g.p].get))] = 21; g.foe(8, n=2); g.hours(1); check(g.goal()[0] == 0, '건강 하한 아래면 쉼')
    # 포기: 48시간 쫓으면 24시간 잊는다
    g = G(vm); e = g.foe(8, n=2); g.hours(1); g.out(5); g.hours(47); check(g.goal() == (1, e), '47시간은 계속'); g.hours(1); check(g.goal()[0] == 2 and g.w.a(0, AI.A_SKIP) == e, f'48시간에 포기 {g.goal()}'); g.out(1); g.hours(23); check(g.goal()[0] == 0, '잊는 동안'); g.hours(1); check(g.goal() == (1, e), '24시간 뒤 다시')
    # 직접 명령이 있으면 목표를 바꾸지 않는다
    for c in (1, 3, 5, 10):
        g = G(vm, 1); e, f = g.foe(8), g.foe(9, n=2); tgt = {3: g.t2, 5: f}.get(c, 0); g.set(c, tgt, 5); b4 = g.rec(), g.ai(); g.hours(12); check((g.rec(), g.ai()) == b4 and g.goal()[0] == 0, f'직접 명령 {c}: {g.rec()} {g.ai()}')
    g = G(vm); e = g.foe(8); g.hours(1); g.set(3, g.t2, 5); check(g.goal() == (0, 0) and g.ai()[:2] == (3, g.t2), '명령을 내리면 하던 일을 버림'); vm.run('omcs_order_stop', 0); g.hours(1); check(g.goal() == (1, e), '명령이 끝나면 다시 스스로')
    # 직접 명령 중 긴급 후퇴는 위험과 손실이 모두 넘을 때만, 명령은 남는다
    for danger, loss, want in ((0, 0, 0), (1, 0, 0), (0, 1, 0), (1, 1, 1)):
        g = G(vm, 0); g.set(3, g.v, 5); g.out(50); e = g.foe(55, n=400 if danger else 1); g.w.a(0, A.A_LEFT, 100 if loss else 50); g.hours(1); check((g.goal()[0] == 3) == bool(want) and g.rec()[0] == 3, f'명령 중 후퇴 {danger} {loss}: {g.goal()}')
    check(g.w.a(0, C.A_STATE) == 10 and g.ai()[0] == 1 and g.ai()[1] != g.v and g.ai()[2] == 0, f'후퇴 표시와 행동 {g.ai()}'); vm.parties[e]['active'] = False; g.hours(1); check(g.goal()[0] == 0 and g.rec() == (3, g.v, 5, 3) and g.ai()[:2] == (3, g.v), f'위험이 지나면 명령을 이어 감 {g.rec()} {g.ai()}')
    for c in (1, 10):
        g = G(vm, 0); g.set(c); g.out(50); g.foe(55, n=400); g.w.a(0, A.A_LEFT, 100); g.hours(1); check(g.goal()[0] == 0, f'추종·대기에는 긴급 후퇴 없음 {c}')
    # 하지 않는 경우
    for nm, fn in [('끔', lambda: g.st(0)), ('유지비', lambda: g.w.a(0, C.A_FLAG, 1)), ('동결', lambda: vm.s('omcs_off', 1)), ('전투', lambda: vm.parties[g.p].update(battle=4)), ('영주', lambda: g.w.lord(0))]:
        g = G(vm); e = g.foe(8); fn(); g.hours(1); check(g.goal()[0] == 0, f'하지 않음 {nm}')
    g = G(vm); e = g.foe(8); g.hours(1); vm.run('omcs_ai_off', 0); check(g.goal() == (0, 0) and g.ai()[0] == 0 and g.w.a(0, AI.A_STANCE) == 0, '끄면 멈춤'); g = G(vm); g.set(3, g.t2, 5); vm.run('omcs_ai_off', 0); check(g.rec()[0] == 3 and g.ai()[0] == 3, '명령 중에 꺼도 명령은 그대로')
    g = G(vm); vm.s('omcs_c_ai_new', 3); g.mk(1, 0); check(g.w.a(1, AI.A_STANCE) == 3, '새 군대의 성향'); p = g.n(1); t = max((x for x in vm.members[p] if x != g.w.c0 + 1), key=vm.members[p].get); vm.members[p][t] -= 5; vm.companions[p] -= 5; g.hours(1); check(g.w.a(1, A.A_LEFT) == g.size(p) == 45, '요새에서 인원 기준을 다시 잡음')


def load_tests(vm):
    # 60개 군대: 한 시간에 15개까지, 네 시간이면 모두 한 번
    g = G(vm); vm.s('omcs_budget', 10 ** 9)
    for i in range(1, 60):
        g.mk(i, 0); g.st(2, i)
    seen = []; real = vm.run

    def spy(name, *a):
        if name == 'omcs_ai_step':
            seen.append(a[0])
            return None
        return real(name, *a)
    vm.run = spy; per = []
    for _ in range(4):
        k = len(seen); g.hours(1); per.append(len(seen) - k)
    vm.run = real; check(per == [15] * 4 and sorted(seen) == list(range(60)), f'분산 처리 {per}')
    # 12시간 연속: 무결성 0, 병력 불변, 두 곳에 같은 파티 없음
    g = G(vm, 1); vm.s('omcs_budget', 10 ** 9); rnd = random.Random(5)
    for i in range(1, 12):
        g.mk(i, i % 5); g.st(1 + i % 3, i)
    es = [g.foe(rnd.randrange(5, 60), n=rnd.choice((5, 30, 120, 700))) for _ in range(12)]; tot = g.total()
    for h in range(12):
        for p in [g.n(i) for i in range(12)]:
            x = vm.parties[p]
            if x.get('beh') in (1, 4) and 'att' not in x and x['obj'] in vm.pos:
                vm.pos[p] += max(-4, min(4, vm.pos[x['obj']] - vm.pos[p]))
        for e in es:
            vm.pos[e] = max(0, vm.pos[e] + rnd.choice((-3, 0, 3)))
        if h == 6:
            vm.parties[es[0]]['active'] = False; tot = g.total()
        g.hours(1); check(w0(g) == 0 and g.total() == tot, f'연속 {h}시간')
        for i in range(12):
            go, ob = g.goal(i); check(go != 1 or vm.parties[ob].get('active', True) and vm.parties[g.n(i)]['beh'] == 4 and vm.parties[g.n(i)]['obj'] == ob, f'목표와 행동 {h} {i}')


def w0(g):
    return g.w.val()


def ui_tests(out):
    vm = TC.VM(out); TM.load_items(out, vm); S = {}; T = vm.trp
    for f, name, ops in pa.walk(out):
        if f == 'presentations' and name in U.NEW_PRSNT:
            S.setdefault(name, []).append(ops)
    ov = lambda k: vm.tslots[(T[O.STORE], k)]  # noqa: E731

    def load(n):
        vm.overlays.clear(); vm.ovpos.clear(); vm.ovsize.clear(); vm.ovflag.clear(); vm.ovrow.clear(); vm.next_ov = 0; vm.opened = []; vm.ops(S[n][0]); x = TO.overlaps(vm); check(not x, f'{n} 겹침 {x[:4]}')
        for b in TO.boxes(vm):
            check(b[1] >= 0 and b[2] <= 1000 and b[3] >= 0 and b[4] <= 750, f'{n} 화면 밖 {b}')
        return [o[1] for o in vm.overlays.values() if o[1]]
    click = lambda n, k: vm.ops(S[n][2], ov(k), 0)  # noqa: E731
    X = AI.UI; g = G(vm); vm.s('omcs_sel', 0); load(KO.ORDERS); click(KO.ORDERS, KO.UO + [n for _, n in KO.BTN].index(-1)); check(vm.opened == [AI.SCREEN], '명령 화면 → 자율 작전')
    lab = [('작전 성향', AI.STANCES), ('작전 우선순위', AI.PRIOS), ('병력 손실 허용', AI.LOSSES), ('자동 보충', ['끔', '승인 후', '자동']), ('자동 후퇴', ['켬', '끔'])]      # 수정 지시서 7 DSN-54: 켜기/끄기 항목의 값은 켬·끔(자동은 세 값 항목인 자동 보충의 값). 수정 지시서 3 DSN-21b에서는 자동·끔이었다
    for j, ((k, slot, n), (nm, vals)) in enumerate(zip(AI.LINES, lab)):
        for _ in range(n):
            t = load(AI.SCREEN); v = g.w.a(0, slot); check(f'{nm}: {vals[v]}' in t, f'{nm} {v}'); click(AI.SCREEN, X + j); check(g.w.a(0, slot) == (v + 1) % n and vm.opened == [AI.SCREEN], f'{nm} 바꾸기')
    g.st(2); e = g.foe(8); g.hours(1); t = load(KO.ORDERS); check(f'현재 명령: 자율 작전 (균형형), 목표: party{e}' in t and '상태: 방어' in t, f'명령 화면 표시 {t}'); g.st(3); load(AI.SCREEN); click(AI.SCREEN, X); check(g.w.a(0, AI.A_STANCE) == 0 and g.goal()[0] == 0, '끄면 멈춤'); t = load(AI.SCREEN); check('스스로 움직이지 않습니다.' in t, '끔 설명')
    # 수정 지시서 3 DSN-37: 오른쪽 설명 상자의 소제목 = 설명하는 줄의 표시 문구(작전 성향: ...). 성향마다 그 이름으로 바뀌고 상자(525~950, 232~526) 안, 설명과 겹치지 않는다
    for v_ in (1, 2, 3, 0):
        g.st(v_); t = load(AI.SCREEN); hd = [b for b in TO.boxes(vm) if b[0] == f'작전 성향: {AI.STANCES[v_]}']
        check(len(hd) == 2 and sorted(round((b[1] + b[2]) / 2) for b in hd)[1] == 738 and all(b[3] == 480 for b in hd) and max(b[2] for b in hd) <= 950 and not TO.overlaps(vm), f'DSN-37 자율 작전 설명 소제목 {v_}: {hd} {TO.overlaps(vm)}')
    vm.parties[g.p]['battle'] = 3; load(AI.SCREEN); click(AI.SCREEN, X); check(g.w.a(0, AI.A_STANCE) == 1, '전투 중에도 설정'); vm.parties[g.p]['battle'] = -1; g.w.lord(0); load(AI.SCREEN); click(AI.SCREEN, X); check(g.w.a(0, AI.A_STANCE) == 1 and vm.overlays[ov(X + 5)][1] == '이 군대에는 바꿀 수 없습니다.', '영주'); click(AI.SCREEN, X + 6); check(vm.opened[-1:] == [KO.ORDERS], '뒤로'); vm.key = 1; vm.opened = []; vm.ops(S[AI.SCREEN][1]); vm.key = None; check(vm.opened == [KO.ORDERS], 'Esc')
    vm.parties[g.p]['active'] = False; load(AI.SCREEN); check(KO.ORDERS in vm.opened, '군대 없음')


def main():
    if TC.SRC is None:
        raise SystemExit('사용: py -I -X utf8 tools/wbmerge/test_omcs_ai.py <체인 출력의 base16>')
    tmp = tempfile.mkdtemp(prefix='omcs_ai_'); out = os.path.join(tmp, 'out'); lay = json.load(open(P.DEF_LAYOUT, encoding='utf-8')); P.build(TC.SRC, out, lay)
    N0 = TO.load_names(TC.SRC); u, kn = A.units(TC.SRC, N0); TA.UN.extend(u); TA.KNOWN.update(kn)

    def vmof(d):
        vm = TC.VM(d); TM.load_items(d, vm); return vm
    parts = [scan_tests, pick_tests, step_tests, load_tests]
    for k, (n, f) in enumerate(zip(('적 표', '목표', '판단', '분산·연속'), parts), 1):
        print(f'[{k}] {n}'); f(vmof(out))
    print('[5] 화면'); ui_tests(out)
    print('[6] 변이'); quiet[0] = True; B = {**C.scripts(), **A.scripts(TC.SRC, N0), **D.scripts(), **AI.scripts(M.skill_ids(TC.SRC, ['skl_tactics'])['skl_tactics'])}; n0 = len(bad)
    muts = [('omcs_ai_scan', f'!gt :l9 {AI.NEAR_SH}', 'eq 0 1', 0), ('omcs_ai_scan', f'!gt :l13 {AI.NEAR_C}', 'eq 0 1', 0), ('omcs_ai_scan', f'!gt :l10 {AI.NEAR_ALLY}', 'eq 0 0', 0), ('omcs_ai_scan', f'!eq :l7 {AI.SAFE[0]}', 'eq 0 0', 0), ('omcs_ai_scan', f'!eq :l7 {O.OP_PT}', 'eq 0 0', 0), ('omcs_ai_scan', 'gt :l18 0', 'eq 0 0', 0), ('omcs_ai_scan', 'ge :l9 0', 'eq 0 0', 0), ('omcs_ai_scan', f'!ge :l1 {AI.T_MAX}', 'eq 0 0', 0), ('omcs_ai_scan', 'eq :l21 1', 'eq 0 0', 0),
            ('omcs_ai_pick', '!gt :l19 :l13', 'eq 0 0', 1), ('omcs_ai_pick', '!gt :l22 :l23', 'eq 0 0', 1), ('omcs_ai_pick', 'eq :l20 0', 'eq 0 0', 1), ('omcs_ai_pick', 'eq :l36 0', 'eq 0 0', 1), ('omcs_ai_pick', 'eq :l34 1', 'eq 0 0', 1), ('omcs_ai_pick', 'gt :l35 omcs_c_ai_leash', 'ge :l35 omcs_c_ai_leash', 1), ('omcs_ai_pick', 'val_mul :l24 2', 'assign :l99 0', 1), ('omcs_ai_pick', 'val_min :l25 300', 'assign :l99 0', 1), ('omcs_ai_pick', 'val_mul :l25 3', 'val_mul :l25 2', 1), ('omcs_ai_pick', 'ge :l27 :l33', 'eq 0 1', 1), ('omcs_ai_pick', '!eq :l28 :l0', 'eq 0 0', 1), ('omcs_ai_power', 'val_mul :l4 3', 'val_mul :l4 2', 1),
            ('omcs_ai_danger', 'gt :l15 :l8', 'ge :l15 :l8', 2), ('omcs_ai_danger', f'!gt :l14 {AI.THREAT}', 'eq 0 0', 2), ('omcs_ai_danger', '!ge :l17 :l16', '!gt :l17 :l16', 2), ('omcs_ai_danger', 'eq :l6 0', 'eq 0 0', 2), ('omcs_ai_flee', f'!eq :l3 {AI.G_FLEE}', 'eq 0 0', 2), ('omcs_ai_flee', 'call_script omcs_enter :l1 :l4', 'assign :l99 0', 2),
            ('omcs_ai_step', 'ge :l17 :l18', 'eq 0 1', 2), ('omcs_ai_step', 'eq :l21 :l22', 'eq 0 0', 2), ('omcs_ai_step', '!ge :l9 :l14', 'eq 0 1', 2), ('omcs_ai_step', 'eq :l5 1', 'eq 0 1', 2), ('omcs_ai_step', 'call_script omcs_release :l1', 'assign :l99 0', 2), ('omcs_ai_step', 'eq :l28 0', 'eq 0 0', 2), ('omcs_ai_step', 'val_sub :l9 :l10', 'assign :l99 0', 2),
            ('omcs_ai_guard', 'eq :l8 1', 'eq 0 0', 2), ('omcs_ai_guard', 'eq :l9 1', 'eq 0 0', 2), ('omcs_ai_guard', 'gt :l6 0', 'eq 0 1', 2), ('omcs_ai_tick', 'eq :l5 0', 'eq 0 0', 2), ('omcs_ai_tick', 'eq :l6 0', 'eq 0 0', 2), ('omcs_ai_tick', '!gt :l11 0', 'eq 0 0', 2), ('omcs_ai_tick', '!eq :l9 1', 'eq 0 0', 2), ('omcs_ai_tick', f'!ge :l0 {AI.PER_HOUR}', 'eq 0 0', 3), ('omcs_ai_tick', 'store_add omcs_ai_cur :l2 1', 'assign :l99 0', 3),
            ('omcs_ai_off', 'eq :l3 0', 'eq 0 0', 2), ('omcs_army_tick', '!eq :l9 1', 'eq 0 0', 2), ('omcs_army_tick', 'eq reg0 0', 'eq 0 0', 2)]
    for k, a, b, part in muts:
        if a not in B[k]:
            print('  변이 대상 없음:', k, a); bad.append(f'변이 {k} {a}'); n0 += 1
            continue
        d = os.path.join(tmp, 'm'); old = P.BODIES.get(k); P.BODIES[k] = [b if x == a else x for x in B[k]]; TC.fast(out, d, k)
        if old is None:
            del P.BODIES[k]
        else:
            P.BODIES[k] = old
        caught = False
        try:
            parts[part](vmof(d)); caught = len(bad) > n0
        except (AssertionError, KeyError, IndexError, StopIteration, ValueError, RuntimeError, RecursionError, ZeroDivisionError):
            caught = True
        del bad[n0:]; shutil.rmtree(d, ignore_errors=True)
        if not caught:
            print('  변이를 잡지 못함:', k, a); bad.append(f'변이 {k} {a}'); n0 += 1
    TO.zone_sweep(check, 'test_omcs_ai'); shutil.rmtree(tmp, ignore_errors=True); print('결과:', '통과' if not bad else f'실패 {len(bad)}건'); sys.exit(bool(bad))


if __name__ == '__main__':
    main()
