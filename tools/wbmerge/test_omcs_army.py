"""OMCS 군대·예산(P26) 시험. py -I -X utf8 test_omcs_army.py [16단계 출력]

편성 합 = 목표(19개 기사단 x 5계급 x 경계값, 따로 쓴 계산과 비교), 이동·보충·편성 변경·생성·해산의 총원 불변과 예산, 정산, 명령·도착, 교환 화면 뒤처리, 포로 탈출, 화면, 변이."""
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
import test_oso as TO  # noqa: E402
import oso_patch as O  # noqa: E402
import omcs_patch as P  # noqa: E402
import omcs_core as C  # noqa: E402
import omcs_cmd as M  # noqa: E402
import omcs_army as A  # noqa: E402
import omcs_ui as U  # noqa: E402
import omcs_ui_cmd as K  # noqa: E402
import omcs_ui_army as KA  # noqa: E402
import phase0_audit as pa  # noqa: E402

bad, quiet = [], [False]
UN, KNOWN = [], {}
MUT = [None]


def check(c, m):
    if not c:
        bad.append(m)
        if not quiet[0] and len(bad) <= 40:
            print('  실패:', m)


class G:
    """시험 세계 위의 군대 도구."""
    def __init__(self, vm):
        self.vm, self.w = vm, TM.world(vm); w = self.w
        vm.mainp = vm.N['p'].index('p_main_party'); vm.parties[vm.mainp] = dict(pt=-1, slots={}, pris={}); vm.members[vm.mainp] = {}; vm.companions[vm.mainp] = 0; vm.pos[vm.mainp] = 0
        self.s3 = w.s3; self.sh = w.sh; self.u = UN[15]; vm.s('omcs_budget', 10 ** 7); vm.s('omcs_c_ai_new', 0)

    def d(self, k, v=None):
        if v is not None:
            self.vm.tslots[(self.s3, k)] = v
        return self.vm.tslots.get((self.s3, k), 0)

    def col(self, b):
        return [self.d(b + u) for u in range(A.NU)]

    def cmd(self, i, rank=0):
        self.w.c(i, C.C_STATE, C.CS_WAIT); self.w.c(i, C.C_RANK, rank); self.w.c(i, C.C_ORDER, self.w.kn); self.w.c(i, M.C_LOYAL, 60); self.vm.tslots[(self.w.c0 + i, 10)] = -1

    def mk(self, i, rank=0, **kw):
        vm = self.vm; self.cmd(i, rank); vm.run('omcs_draft_new', i, rank); [self.d(k, v) for k, v in kw.get('draft', {}).items()]; vm.run('omcs_army_create', i); return self.w.a(i, 0) if vm.regs[0] == 1 else 0

    def gar(self, **kw):
        vm = self.vm; vm.members[self.sh] = {}; vm.companions[self.sh] = 0
        for t, (n, h) in kw.get('m', {}).items():
            vm.members[self.sh][t] = n; vm.wounded[(self.sh, t)] = h; vm.companions[self.sh] += n

    def total(self):
        t = {}
        for p, m in self.vm.members.items():
            if self.vm.parties.get(p, {}).get('active', True):
                for k, n in m.items():
                    t[k] = t.get(k, 0) + n
        return {k: v for k, v in t.items() if v}

    def hurt(self):
        return sum(v for (p, t), v in self.vm.wounded.items() if self.vm.parties.get(p, {}).get('active', True) and t in self.vm.members.get(p, {}))

    def size(self, p):
        return sum(n for t, n in self.vm.members[p].items() if not self.w.c0 <= t < self.w.c0 + 60)


def expect(o, rank, target, elite, ratio, squires=2):
    """따로 쓴 편성 계산."""
    k, s, cs = UN[o]; cap = A.CAPS[rank]; e = min(target, -(-target * elite // 100)); kn = e // (1 + squires); g = target - e
    tr = []
    for c in cs:
        ok = [t for t, lv in c if lv <= cap]; tr.append(ok[0] if ok else c[-1][0] if c else 0)
    r = [x if t else 0 for x, t in zip(ratio, tr)]
    if not sum(r):
        r = [1 if j == next(j for j, t in enumerate(tr) if t) else 0 for j in range(5)]
    n = [g * x // sum(r) for x in r]; left = g - sum(n)
    for j in sorted([j for j in range(5) if r[j]], key=lambda j: -r[j])[:left]:
        n[j] += 1
    return [kn, e - kn, *n], [k, s, *tr]


def compose_tests(vm):
    g = G(vm)
    for o in range(19):
        kn, dr, cs = UN[o]; vm.run('omcs_units', o)
        check([g.d(A.CAND + 12 * c) for c in range(5)] == [len(x) for x in cs], f'후보 {o}')
        for c, x in enumerate(cs):
            for t, lv in x:
                vm.run('omcs_class', t); check(vm.regs[0] == c, f'병과 {vm.N["trp"][t]}: {vm.regs[0]} != {c}')
                check(lv >= A.MIN_LEVEL or all(lv2 < A.MIN_LEVEL for y in cs for _, lv2 in y), f'낮은 병종 {vm.N["trp"][t]}')
        for rank in range(5):
            g.cmd(0, rank); g.w.c(0, C.C_ORDER, kn); vm.run('omcs_draft_new', 0, rank); ra = [g.d(A.D_R + c) for c in range(5)]
            check(sum(ra) == 100 and all(bool(x) <= bool(c) for x, c in zip(ra, cs)), f'기본 비율 {o} {rank}: {ra}'); base = [50, 100, 180, 300, 500][rank]; check(g.d(A.D_T) == base and g.d(A.D_E) == [15, 25, 35, 45, 57][rank], '기본 초안')
            lo, hi = A.ELITE[rank]
            for t, e, r in [(x, y, ra) for x in (1, 2, 3, 7, base - 1, base, base + 1, 2 * base) for y in (lo, [15, 25, 35, 45, 57][rank], hi)] + [(base, hi, z) for z in ([100, 0, 0, 0, 0], [0, 0, 0, 0, 0], [33, 33, 34, 0, 0], [0, 0, 0, 1, 99], [20] * 5)]:
                g.d(A.D_E, e); [g.d(A.D_R + c, x) for c, x in enumerate(r)]; vm.run('omcs_compose', t); w, tr = expect(o, rank, t, e, r)
                check(sum(g.col(A.W)) == t, f'편성 합 {o} {rank} {t} {e}: {g.col(A.W)}'); check(g.col(A.W) == w and g.col(A.TR) == tr, f'편성 {o} {rank} {t} {e} {r}: {g.col(A.W)} != {w}')
    # 표에 없는 병종
    for nm, want in (('trp_dragon_knight', 2), ('trp_looter', 0)):
        if nm in vm.trp and vm.trp[nm] not in KNOWN:
            vm.run('omcs_class', vm.trp[nm]); check(vm.regs[0] in range(5), f'표 밖 {nm}')
    # 초안 자르기·저장·읽기
    g.cmd(0, 1); vm.run('omcs_draft_new', 0, 1); g.d(A.D_T, 9999); g.d(A.D_E, 99); g.d(A.D_SRC, 7); g.d(A.D_ROW, -3); vm.run('omcs_draft_clamp'); check((g.d(A.D_T), g.d(A.D_E), g.d(A.D_SRC), g.d(A.D_ROW)) == (200, 30, 2, 0), '초안 자르기')
    g.d(A.D_T, 0); g.d(A.D_E, 0); vm.run('omcs_draft_clamp'); check((g.d(A.D_T), g.d(A.D_E)) == (1, 20), '초안 아래')
    g.d(A.D_T, 77); g.d(A.D_PRI, 2); g.d(A.D_ROW, 4); vm.run('omcs_draft_save', 0); vm.run('omcs_draft_new', 3, 4); vm.run('omcs_draft_load', 0); check((g.d(A.D_T), g.d(A.D_PRI), g.d(A.D_ROW), g.d(A.D_RANK)) == (77, 2, 4, 1), '초안 저장·읽기')
    vm.run('omcs_rank_info', 4); vm.s('omcs_c_r4_elite', 90); vm.run('omcs_rank_info', 4); check((vm.regs[2], vm.regs[4], vm.regs[5]) == (1000, 50, 90), '정예 범위는 기본값을 포함')


def move_tests(vm):
    for wf in (True, False):
        for n, hurt, ask in itertools.product((0, 1, 5, 9), (0, 1, 5), (0, 1, 4, 9, 20)):
            if hurt > n:
                continue
            for s in ('omcs_move', 'omcs_move_fit'):
                g = G(vm); vm.wounded_first = wf; p = g.w.party(0); t = g.w.sol; vm.members[p] = {g.w.c0: 1}; vm.companions[p] = 1
                if n:
                    vm.members[p][t] = n; vm.companions[p] += n
                vm.wounded[(p, t)] = hurt; g.gar(m={t: (6, 2)}); tot, hw = g.total(), g.hurt(); vm.run(s, p, g.sh, t, ask)
                want = min(ask, n if s == 'omcs_move' else n - hurt); got = vm.regs[0]; mw = min(want, hurt) if s == 'omcs_move' else 0
                check(got == want and vm.members[p].get(t, 0) == n - want and vm.members[g.sh][t] == 6 + want and g.total() == tot and vm.wounded.get((p, t), 0) == hurt - mw and vm.wounded[(g.sh, t)] == 2 + mw, f'{s} {wf} {n} {hurt} {ask}: {got}')
        for n, h, gn, gh in itertools.product((4, 8), (0, 3, 4), (0, 2, 9), (0, 1)):
            if gh > gn:
                continue
            g = G(vm); vm.wounded_first = wf; p = g.w.party(0); t = g.w.sol; vm.members[p] = {g.w.c0: 1, t: n}; vm.wounded[(p, t)] = h; g.gar(m={t: (gn, gh)} if gn else {}); tot = g.total(); vm.run('omcs_swap', p, t); k = min(h, gn - gh)
            check(vm.regs[0] == k and g.total() == tot and vm.wounded.get((p, t), 0) == h - k and vm.wounded.get((g.sh, t), 0) == gh + k, f'교대 {n} {h} {gn} {gh}')
    vm.wounded_first = True
    g = G(vm); p = g.w.party(0); vm.run('omcs_move', p, g.sh, g.w.c0, 1); check(vm.regs[0] == 0 and vm.members[p][g.w.c0] == 1, '영웅은 옮기지 않음')


def wage(vm, t):
    vm.run('oso_troop_wage', t); return vm.regs[0]


def life_tests(vm):
    # ---- 생성: 계급 x 출처 x 주둔군 유무
    for rank, src, gar in itertools.product(range(5), range(3), range(3)):
        g = G(vm); kn, dr, cs = g.u; ms = {} if gar == 0 else {kn: (3, 1), dr: (500, 0), **{t: (12, 2) for c in cs for t, _ in c}}; g.gar(m=ms); tot = g.total(); b0 = vm.g('omcs_budget'); gs = dict(vm.members[g.sh]); hw = {t: h for t, (_, h) in ms.items()}
        p = g.mk(0, rank, draft={A.D_SRC: src}); want, tr = expect(15, rank, [50, 100, 180, 300, 500][rank], [15, 25, 35, 45, 57][rank], [g.d(A.D_R + c) for c in range(5)])
        if src == 1 and gar == 0:
            check(p == 0 and g.total() == tot and vm.g('omcs_budget') == b0 and g.w.c(0, 0) == C.CS_WAIT and not vm.removed, '병력 없이 생성'); continue
        check(p > 0 and vm.parties[p]['pt'] == g.w.pt and list(vm.members[p])[0] == g.w.c0 and vm.parties[p].get('att') == g.sh and g.w.c(0, 0) == C.CS_ARMY and vm.tslots[(g.w.c0, 10)] == p and vm.parties[p]['name'].endswith(' 부대'), f'생성 {rank} {src} {gar}')
        check(g.w.val() == 0, '생성 뒤 무결성'); mem = {t: n for t, n in vm.members[p].items() if t != g.w.c0}; rowof = lambda t: 0 if t == kn else 1 if t == dr else 2 + KNOWN[t]  # noqa: E731
        have = [sum(n for t, n in mem.items() if rowof(t) == u) for u in range(7)]; drawn = {t: gs.get(t, 0) - vm.members[g.sh].get(t, 0) for t in gs}
        check(have == want if src != 1 else all(a <= b for a, b in zip(have, want)), f'생성 인원 {rank} {src} {gar}: {have} != {want}')
        check(all(0 <= n <= gs[t] - hw[t] for t, n in drawn.items()) and (src != 2 or not any(drawn.values())), f'주둔군 차출 {drawn}'); check(all(vm.wounded.get((g.sh, t), 0) == hw[t] for t in gs) and g.hurt() == sum(hw.values()), '부상병 그대로')
        cost = sum((n - drawn.get(t, 0)) * wage(vm, t) * (40 if t == kn else 30 if t == dr else 20) for t, n in mem.items()); check(b0 - vm.g('omcs_budget') == cost == vm.g('omcs_wk_out') and (src != 1 or cost == 0), f'생성 비용 {b0 - vm.g("omcs_budget")} != {cost}')
        check(g.w.a(0, A.A_TARGET_N) == [50, 100, 180, 300, 500][rank] and g.w.a(0, A.A_SRC) == src, '편성 설정 저장')
        if src == 0 and gar:      # 허용 레벨 안에서 높은 것부터
            for c, x in enumerate(cs):
                ok = [t for t, lv in x if lv <= A.CAPS[rank]] or [x[-1][0]] if x else []
                for a, b in zip(ok, ok[1:]):
                    check(not drawn.get(b) or drawn[a] == gs[a] - hw[a], '높은 레벨부터')
                check(all(t in ok for t, n in drawn.items() if n and rowof(t) == 2 + c), f'허용 레벨 밖 {rank} {c}')
    # ---- 생성 검사
    for nm, fn, why in [('야영', lambda: vm.s('omcs_remote', 1), 1), ('꺼짐', lambda: vm.s('omcs_off', 1), 1), ('정지', lambda: vm.s('oso_suspended', 1), 2), ('부상', lambda: g.w.c(0, 0, 4), 3), ('영주', lambda: g.w.c(0, C.C_LORD, 1), 3), ('포로', lambda: vm.tslots.update({(g.w.c0, 8): 7}), 3), ('빈 자리', lambda: g.w.c(0, 0, 0), 3),
                        ('군대', lambda: g.w.army(0), 4), ('예산', lambda: vm.s('omcs_budget', 10), 6)]:
        g = G(vm); g.cmd(0); fn(); vm.run('omcs_draft_new', 0, 0); vm.run('omcs_army_check', 0); check(vm.regs[0] == why, f'생성 사유 {nm}: {vm.regs[0]}'); n = len(vm.parties); b = vm.g('omcs_budget'); vm.run('omcs_army_create', 0); check(vm.regs[0] == 0 and len(vm.parties) == n and vm.g('omcs_budget') == b, f'생성 실패 {nm}')
    # ---- 보충: 우선순위 4종 x 예산
    for pri, bud in itertools.product(range(4), (0, 5000, 10 ** 7)):
        g = G(vm); p = g.mk(0, 0); kn, dr, cs = g.u; vm.members[p] = {g.w.c0: 1, kn: 1}; vm.companions[p] = 2; vm.s('omcs_budget', bud); row = 1; vm.run('omcs_draft_load', 0); g.d(A.D_PRI, pri); g.d(A.D_ROW, row); vm.run('omcs_draft_save', 0); b = vm.g('omcs_budget')
        vm.run('omcs_fill_auto', 0, 0); add, cost = vm.regs[0], vm.regs[1]; check(b - vm.g('omcs_budget') == cost <= bud and g.size(p) == 1 + add, f'보충 {pri} {bud}')
        if bud == 10 ** 7:
            check(g.size(p) == {0: 50, 1: 50, 2: 1 + 6, 3: 100}[pri], f'보충 인원 {pri}: {g.size(p)}')
        if bud == 5000 and pri < 2:
            el = vm.members[p].get(dr, 0); check((el > 0) == (pri == 0) or pri == 1, f'우선 {pri}: {vm.members[p]}')
            check(pri == 0 or not el or vm.members[p].get(UN[15][2][0][0][0], 0) > 0, '일반 먼저')
    g = G(vm); p = g.mk(0, 0); vm.members[p].popitem(); vm.companions[p] = 1 + g.size(p); n = g.size(p); vm.s('oso_suspended', 1); vm.run('omcs_fill_auto', 0, 0); check(g.size(p) == n, '정지 중에는 모집 없음')
    g = G(vm); p = g.mk(0, 0); vm.members[p][g.w.sol] = 500; vm.companions[p] += 500; n = g.size(p); vm.run('omcs_fill_auto', 0, 0); check(g.size(p) == n and vm.regs[1] == 0, '목표를 넘으면 보충하지 않고 빼지도 않음')
    # 최종 검수 OSX-C01(= OMCS-C01): 치트 '비용, 유지비 면제'로 1명 값이 0이어도 보충 계획이 0으로 나누지 않고 모자란 인원을 전부 잡는다
    g = G(vm); p = g.mk(0, 0); vm.members[p] = {g.w.c0: 1}; vm.companions[p] = 1; g.gar(); vm.s('oso_ch_mfree', 1); vm.s('omcs_budget', 0); err = ''
    try:
        vm.run('omcs_fill_auto', 0, 0)
    except ZeroDivisionError:
        err = '0으로 나눔'
    check(not err and g.size(p) == 50 and vm.g('omcs_budget') == 0, f'OSX-C01: 비용 면제 보충 {err} {g.size(p)}명(50이어야 함)'); vm.s('oso_ch_mfree', 0)
    # R2-C11: 비용이 0이면 알림에 돈 이야기가 없다(끄면 원래 문구)
    for free in (0, 1):
        g = G(vm); vm.s('oso_ch_mfree', free); vm.msgs = []; p = g.mk(0, 0); a_ = [m for m in vm.msgs if '편성했습니다' in m]; vm.members[p] = {g.w.c0: 1}; vm.companions[p] = 1; vm.msgs = []; vm.run('omcs_fill_auto', 0, 0); b_ = [m for m in vm.msgs if '보충했습니다' in m]
        check(len(a_) == len(b_) == 1 and all(('디나르' in m) == (not free) and '-0 ' not in m for m in a_ + b_) and (not free or (a_[0].endswith('명)') and b_[0].endswith('보충했습니다.'))), f'R2-C11 편성·보충 알림(면제 {free}) {a_} {b_}')
    vm.s('oso_ch_mfree', 0)
    for nm, fn in [('전투', lambda: vm.parties[p].update(battle=4)), ('멀리', lambda: (vm.parties[p].pop('att'), vm.pos.update({p: 30})))]:
        g = G(vm); p = g.mk(0, 0); vm.members[p] = {g.w.c0: 1}; vm.companions[p] = 1; fn(); vm.run('omcs_fill', 0, 0, 10 ** 6); check(vm.regs[0] == 0 and g.size(p) == 0, f'보충 거부 {nm}')
    g = G(vm); p = g.mk(0, 0); t = max((x for x in vm.members[p] if x != g.w.c0), key=vm.members[p].get); vm.wounded[(p, t)] = 5; g.gar(m={t: (9, 0)}); tot = g.total(); vm.run('omcs_fill_auto', 0, 0); check(vm.wounded[(p, t)] == 0 and vm.wounded[(g.sh, t)] == 5 and g.total() == tot, '부상병 교대')
    g = G(vm); p = g.mk(0, 0, draft={A.D_SRC: 2}); t = max((x for x in vm.members[p] if x != g.w.c0), key=vm.members[p].get); vm.wounded[(p, t)] = 5; g.gar(m={t: (9, 0)}); vm.run('omcs_fill_auto', 0, 0); check(vm.wounded[(p, t)] == 5, '모집만이면 교대 없음')
    g = G(vm); p = g.mk(0, 0); vm.members[p] = {g.w.c0: 1, g.u[0]: 45}; vm.companions[p] = 46; vm.run('omcs_fill_auto', 0, 0); check(g.size(p) == 50, f'한 줄이 넘쳐도 목표까지만 {g.size(p)}')
    for rev in (0, 1):      # 요새로 보낼 때 레벨 낮은 병종부터
        g = G(vm); p = g.mk(0, 3); c = max(range(5), key=lambda j: len(UN[15][2][j])); lo, hi = UN[15][2][c][-1][0], UN[15][2][c][0][0]; L_ = [lo, hi] if rev else [hi, lo]; vm.members[p] = {g.w.c0: 1, **{x: 100 for x in L_}}; vm.companions[p] = 201
        vm.run('omcs_draft_load', 0); g.d(A.D_T, 100); g.d(A.D_SRC, 1); [g.d(A.D_R + j, 100 * (j == c)) for j in range(5)]; vm.run('omcs_fill', 0, 1, 0); check(vm.members[p].get(lo, 0) == 0 and vm.members[p][hi] < 100, f'낮은 병종부터 {vm.members[p]}')
    # ---- 편성 변경
    for r, e, t in itertools.product(([100, 0, 0, 0, 0], [0, 0, 100, 0, 0], [50, 0, 50, 0, 0]), (10, 20), (10, 50, 100)):
        g = G(vm); p = g.mk(0, 0); kn, dr, cs = g.u; vm.wounded[(p, kn)] = 1; b = vm.g('omcs_budget'); tot = sum(v for k, v in g.total().items()); hw = g.hurt(); vm.run('omcs_draft_load', 0); [g.d(A.D_R + c, x) for c, x in enumerate(r)]; g.d(A.D_E, e); g.d(A.D_T, t)
        vm.run('omcs_plan', 0, 1, 0); cost, rec = g.d(A.SUM_C), g.d(A.SUM_R); vm.run('omcs_fill', 0, 1, vm.g('omcs_budget')); w, tr = expect(15, 0, t, e, r); rowof = lambda x: 0 if x == kn else 1 if x == dr else 2 + KNOWN[x]  # noqa: E731
        have = [sum(n for x, n in vm.members[p].items() if x != g.w.c0 and rowof(x) == u) for u in range(7)]; check(vm.regs[0] == 1 and have == w and b - vm.g('omcs_budget') == cost, f'편성 변경 {r} {e} {t}: {have} != {w}'); check(sum(g.total().values()) == tot + rec and g.hurt() == hw, f'편성 변경 총원 {sum(g.total().values())} {tot} {rec}')
    g = G(vm); p = g.mk(0, 0); vm.run('omcs_draft_load', 0); g.d(A.D_T, 100); vm.s('omcs_budget', 10); m0 = copy.deepcopy(vm.members); vm.run('omcs_fill', 0, 1, 10); check(vm.regs[0] == 0 and vm.members == m0 and vm.g('omcs_budget') == 10, '예산이 모자라면 편성 변경 안 함')
    # ---- 모집과 함께
    for wi, bud, ok in [(0, 25000, 1), (1, 25000, 0), (1, 10 ** 6, 1)]:
        g = G(vm); vm.s('omcs_budget', bud); vm.s('omcs_rc_rank', 0); vm.run('omcs_rc_open'); g.d(A.D_WITH, wi); g.d(A.D_T, 30); vm.run('omcs_recruit_all'); i = vm.g('omcs_sel'); check(vm.regs[0] == ok and (g.w.c(0, 0) == (0 if not ok else 2 if wi else 1)), f'함께 모집 {wi} {bud}: {vm.regs[0]} {g.w.c(0, 0)}')
        check(not ok and vm.g('omcs_budget') == bud or ok and g.w.a(0, A.A_TARGET_N) == 30, '함께 모집 결과'); check(not (ok and wi) or g.size(g.w.a(0, 0)) == 30, '함께 편성 인원')
    g = G(vm); vm.run('omcs_rc_open'); g.d(A.D_WITH, 1); g.d(A.D_SRC, 1); vm.run('omcs_rc_army'); check(vm.regs[0] == 7, '함께: 병력 없음')
    # ---- 이름
    g = G(vm); p = g.mk(0, 0); vm.strs[0] = '새 이름'; vm.run('omcs_rename', 0); check(vm.parties[p]['name'] == '새 이름 부대', 'N3 부대 이름')
    g = G(vm); p = g.mk(0, 0); vm.parties[p]['battle'] = 0; vm.run('omcs_cmd_check', 0); check(vm.regs[0] == 0, '만난 플레이어 부대는 전투가 아님'); vm.run('omcs_fill', 0, 0, 0); check(vm.regs[0] == 1, '요새에 들어온 플레이어는 전투가 아님')
    # ---- 귀환·보충·해산 명령
    for cmd, st in ((C.CMD_RETURN, A.ST_RETURN), (C.CMD_REINF, A.ST_REINF), (C.CMD_DISBAND, A.ST_RETURN)):
        g = G(vm); p = g.mk(0, 0); t = max((x for x in vm.members[p] if x != g.w.c0), key=vm.members[p].get); vm.members[p][t] -= 2; vm.companions[p] -= 2; vm.wounded[(p, t)] = 1; vm.parties[p].pop('att'); vm.pos[p] = 30; tot = g.total(); size = g.size(p); b = vm.g('omcs_budget')
        vm.run('omcs_cmd_home', 0, cmd); check(vm.regs[0] == 0 and vm.parties[p]['beh'] == 1 and vm.parties[p]['obj'] == g.sh and (g.w.a(0, C.A_CMD), g.w.a(0, C.A_STATE)) == (cmd, st) and g.total() == tot, f'명령 {cmd}'); vm.run('omcs_validate'); check(g.w.a(0, C.A_CMD) == cmd, '무결성이 명령을 지움')
        vm.pos[p] = 1; vm.run('omcs_tick')
        if cmd == C.CMD_DISBAND:
            check(not vm.parties[p]['active'] and sum(vm.members[g.sh].values()) == size and g.w.c(0, 0) == C.CS_WAIT and g.w.a(0, 0) == 0 and vm.tslots[(g.w.c0, 10)] == -1 and vm.wounded.get((g.sh, t)) == 1 and 'att' not in vm.parties[p], '해산'); check(g.w.val() == 0 and g.w.a(0, A.A_TARGET_N) == 50, '해산 뒤')
            vm.run('omcs_draft_load', 0); vm.run('omcs_army_create', 0); check(vm.regs[0] == 1, '다시 편성')
        else:
            check(vm.parties[p].get('att') == g.sh and g.w.a(0, C.A_CMD) == 0 and g.w.a(0, C.A_STATE) == 0, f'도착 {cmd}'); check(g.size(p) == (size + 2 if cmd == C.CMD_REINF else size) and (vm.g('omcs_budget') < b) == (cmd == C.CMD_REINF), f'도착 보충 {cmd}')
    g = G(vm); p = g.mk(0, 0); vm.run('omcs_cmd_home', 0, C.CMD_DISBAND); check(not vm.parties[p]['active'], '요새 안이면 바로 해산')
    for nm, fn, why in [('없음', lambda: vm.parties[p].update(active=False), 1), ('전투', lambda: vm.parties[p].update(battle=3), 2), ('공성', lambda: g.w.a(0, C.A_STATE, 6), 2), ('꺼짐', lambda: vm.s('omcs_off', 1), 3), ('영주', lambda: g.w.lord(0), 4)]:
        g = G(vm); p = g.mk(0, 0); fn(); vm.run('omcs_cmd_home', 0, C.CMD_DISBAND); check(vm.regs[0] == why and g.w.a(0, C.A_CMD) == 0, f'명령 거부 {nm}: {vm.regs[0]}')
    # ---- N5: 명령 없이 요새 옆에 있으면 안으로, 밖의 군대는 그대로. 자동 보충과 남길 예산
    g = G(vm); p = g.mk(0, 0); vm.parties[p].pop('att'); vm.pos[p] = 1; vm.run('omcs_tick'); check(vm.parties[p].get('att') == g.sh, 'N5 요새 옆'); vm.parties[p].pop('att'); vm.pos[p] = 30; vm.parties[p]['beh'] = 5; vm.run('omcs_tick'); check('att' not in vm.parties[p] and vm.parties[p]['beh'] == 5, '밖의 군대')
    for auto, res, want in [(0, 0, 0), (1, 0, 0), (2, 0, 1), (2, 10 ** 7, 0)]:
        g = G(vm); p = g.mk(0, 0, draft={A.D_AUTO: auto}); vm.s('omcs_c_reserve', res); t = max((x for x in vm.members[p] if x != g.w.c0), key=vm.members[p].get); vm.members[p][t] -= 2; vm.companions[p] -= 2; n = g.size(p); vm.run('omcs_tick'); check((g.size(p) == n + 2) == bool(want), f'자동 보충 {auto} {res}'); vm.run('omcs_pending'); check(vm.regs[0] == (auto == 1), '승인 대기')
    # 동결은 유지비 부족 표시를 지우지 않는다
    g = G(vm); p = g.mk(0, 0); g.w.a(0, C.A_FLAG, 1); vm.s('omcs_off', 1); vm.run('omcs_tick'); check(g.w.a(0, C.A_FLAG) == 3, '동결 + 유지비'); vm.run('omcs_tick'); check(g.w.a(0, C.A_FLAG) == 3, '두 번'); vm.s('omcs_off', 0); vm.run('omcs_tick'); check(g.w.a(0, C.A_FLAG) == 1, '동결 해제 뒤 유지비 표시')
    g = G(vm); p = g.mk(0, 0); vm.party_fac[g.sh] = g.w.kf; vm.relation[(g.w.psf, g.w.kf)] = -10; vm.run('omcs_go_home', p); check(vm.parties[p].get('att') is None and vm.parties[p]['obj'] == g.w.t2, '적대 요새면 나와서 우호 거점으로')
    vm.pos[p] = vm.pos[g.w.t2]; vm.run('omcs_go_home', p); check(vm.parties[p].get('att') == g.w.t2, '우호 거점 안으로')
    # ---- 교환 화면
    g = G(vm); p = g.mk(0, 0); npc = vm.trp['trp_npc_adonja']; vm.flags[npc] = 16; g.d(A.XC_REQ, 1); vm.run('omcs_sh_head'); check(vm.screen == ('exchange', 0, p) and g.d(A.XC_OPEN) == 1 and g.d(A.XC_REQ) == 0, '교환 열기')
    vm.members[p][npc] = 1; vm.companions[p] += 1; t = g.w.sol; vm.members[p][t] = 80; vm.companions[p] += 80; vm.wounded[(p, t)] = 3; del vm.members[p][g.w.c0]; vm.companions[p] -= 1; vm.members[vm.mainp][g.w.c0] = 1; tot = g.total(); vm.opened = []; vm.s('omcs_sel', 9); vm.run('omcs_sh_head')
    check(list(vm.members[p])[0] == g.w.c0 and g.w.c0 not in vm.members[vm.mainp] and vm.members[vm.mainp].get(npc) == 1 and npc not in vm.members[p] and g.size(p) == 100 and g.total() == tot and vm.opened == [KA.ARMY] and vm.g('omcs_sel') == 0, f'교환 닫기 {g.size(p)}'); vm.opened = []; vm.run('omcs_sh_head'); check(vm.opened == [], '두 번 열지 않음')
    g = G(vm); p = g.mk(0, 0); vm.parties[p]['battle'] = 1; g.d(A.XC_REQ, 1); vm.screen = None; vm.run('omcs_sh_head'); check(vm.screen is None and g.d(A.XC_REQ) == 0, '전투 중 교환 거부')
    # 만남
    g = G(vm); p = g.mk(0, 0); vm.s('g_encountered_party', p); vm.s('omcs_sel', 5); vm.run('omcs_meet'); check(vm.g('omcs_sel') == 0 and (vm.regs[1], vm.regs[2]) == (50, 50) and vm.jumped == [], '만남'); vm.parties[p]['slots'][C.BORN_SLOT] = 5; del vm.members[p][g.w.c0]; vm.run('omcs_meet'); check('change_screen_return' in vm.jumped, '남의 파티면 떠남')
    for tpl, two, rel, want in [(g.w.pt, -1, 0, 1), (g.w.pt, -1, -1, 0), (g.w.pt, 5, 0, 0), (1, -1, 0, 0)]:
        g = G(vm); vm.jumped = []; [vm.s(k, v) for k, v in (('g_encountered_party_template', tpl), ('g_encountered_party_2', two), ('g_encountered_party_relation', rel))]; ops = vm.scripts['game_event_party_encounter']; vm.block(ops, len(ops) - 6, len(ops), {}, []); check((vm.jumped == [A.MENU]) == bool(want), f'만남 메뉴 {tpl} {two} {rel}')
    # ---- 포로 탈출
    for pct, act, want in ((0, True, 0), (1000, True, 1), (0, False, 1)):
        g = G(vm); g.cmd(0); g.w.c(0, 0, 3); vm.tslots[(g.w.c0, 8)] = g.w.t2; vm.parties[g.w.t2]['pris'] = {g.w.c0: 1}; vm.parties[g.w.t2]['active'] = act; vm.s('omcs_c_escape', pct); vm.run('omcs_escape'); check((g.w.c(0, 0) == 1) == bool(want) and (vm.tslots[(g.w.c0, 8)] == -1) == bool(want) and (not (want and act) or vm.parties[g.w.t2]['pris'] == {}), f'탈출 {pct} {act}')


def money_tests(vm):
    # 유지비 = 주급 합 x 50%
    g = G(vm); p = g.mk(0, 3); up = sum(n * wage(vm, t) for t, n in vm.members[p].items() if t != g.w.c0) // 2; vm.run('omcs_upkeep', 0); check(vm.regs[0] == up > 0, f'유지비 {vm.regs[0]} {up}'); vm.run('omcs_draft_load', 0); vm.run('omcs_plan', 0, 1, 0); vm.run('omcs_plan_upkeep'); check(vm.regs[0] == up, '편성 뒤 유지비')
    g.w.lord(0); vm.run('omcs_upkeep', 0); check(vm.regs[0] == 0, '영주 유지비 0')
    # 예산 경계 x 순서: 높은 계급부터
    for first, k in itertools.product((0, 1), range(0, 13)):
        g = G(vm); R = [0, 3, 1, 4]; ps = [g.mk(i, r) for i, r in enumerate(R)]; g.cmd(4, 2); ups = {}
        for i in range(4):
            vm.run('omcs_upkeep', i); ups[i] = vm.regs[0]
        vm.parties[ps[3]].pop('att'); vm.pos[ps[3]] = 50; vm.parties[ps[2]]['battle'] = 8; vm.parties[ps[2]].pop('att'); vm.pos[ps[2]] = 20; vm.parties[ps[2]]['beh'] = 4; g.w.a(3, C.A_CMD, C.CMD_IDLE); wg = {i: [500, 1000, 1800, 3000, 5000][r] for i, r in enumerate(R + [2])}
        U_ = [('u', i, ups[i]) for i in (3, 1, 2, 0)]; W_ = [('w', i, wg[i]) for i in (3, 1, 4, 2, 0)]; seq = U_ + W_ if not first else W_ + U_; bud = sum(c for _, _, c in seq) * k // 12; vm.s('omcs_budget', bud); vm.s('omcs_c_payfirst', first); vm.s('omcs_wk_in', 7); vm.s('omcs_wk_out', 8); left, paid = bud, []
        for x in seq:
            if left >= x[2]:
                left -= x[2]; paid.append(x[:2])
        vm.run('omcs_settle'); check(vm.g('omcs_budget') == left, f'정산 {first} {k}: {vm.g("omcs_budget")} != {left}'); check((vm.g('omcs_lw_up'), vm.g('omcs_lw_pay'), vm.g('omcs_lw_in'), vm.g('omcs_lw_out')) == (sum(c for a, i, c in seq if a == 'u' and (a, i) in paid), sum(c for a, i, c in seq if a == 'w' and (a, i) in paid), 7, 8) and vm.g('omcs_wk_up') == vm.g('omcs_wk_pay') == vm.g('omcs_wk_in') == vm.g('omcs_wk_out') == 0, '장부 넘김')
        for i in range(5):
            lo = 60 + (1 if ('w', i) in paid else -5) + (0 if i == 4 or ('u', i) in paid else -5); check(g.w.c(i, M.C_LOYAL) == lo and g.w.c(i, M.C_UNPAID) == (('w', i) not in paid), f'충성도 {i}: {g.w.c(i, M.C_LOYAL)} != {lo}')
            if i < 4:
                check(g.w.a(i, C.A_FLAG) == (('u', i) not in paid), f'유지비 표시 {i}')
        if ('u', 3) not in paid:
            check(vm.parties[ps[3]]['beh'] == 1 and vm.parties[ps[3]]['obj'] == g.sh and g.w.a(3, C.A_CMD) == 0, '못 낸 군대는 요새로'); n = g.size(ps[3]); vm.pos[ps[3]] = 1; vm.run('omcs_tick'); check(vm.parties[ps[3]].get('att') == g.sh and g.size(ps[3]) == n and g.w.a(3, C.A_FLAG) == 1, '돌아와 대기, 병력 유지')
            vm.s('omcs_budget', 0); vm.run('omcs_settle'); check(g.w.a(3, C.A_FLAG) == 1, '두 번 못 내도 표시는 하나')
            vm.s('omcs_budget', 10 ** 8); vm.run('omcs_settle'); check(g.w.a(3, C.A_FLAG) == 0, '다음 정산에 내면 재개')
        check(vm.parties[ps[2]]['beh'] == 4, '전투 중인 군대는 건드리지 않음')
    g = G(vm); g.mk(0, 0); g.w.lord(0); b = vm.g('omcs_budget'); vm.run('omcs_settle'); check(vm.g('omcs_budget') == b, '영주는 예산에서 내지 않음')
    g = G(vm); g.mk(0, 0); vm.s('omcs_off', 1); b = vm.g('omcs_budget'); vm.s('omcs_wk_in', 5); vm.run('omcs_settle'); check(vm.g('omcs_budget') == b and vm.g('omcs_lw_in') == 5, '꺼짐: 차감 없이 장부만')
    for lo, d in ((99, 1), (100, 1), (2, 0)):
        g = G(vm); g.cmd(0); g.w.c(0, M.C_LOYAL, lo); vm.s('omcs_budget', 10 ** 6 * d); vm.run('omcs_settle'); check(g.w.c(0, M.C_LOYAL) == (100 if d else 0), '충성도 범위')
    # OSO 매일 처리에서 한 주 한 번
    g = G(vm); vm.s('oso_funds', 10 ** 7); g.mk(0, 0); vm.run('omcs_upkeep', 0); one = vm.regs[0] + 500; vm.s('oso_last_day', 13); vm.day = 14; b = vm.g('omcs_budget'); vm.run('oso_daily'); check(b - vm.g('omcs_budget') == one, f'주간 정산 한 번 {b - vm.g("omcs_budget")} {one}'); vm.run('oso_daily'); check(b - vm.g('omcs_budget') == one, '같은 날 두 번 없음')
    vm.day = 20; vm.run('oso_daily'); check(b - vm.g('omcs_budget') == one, '6일 뒤 없음'); vm.day = 28; vm.run('oso_daily'); check(b - vm.g('omcs_budget') == 3 * one, '밀린 정산')
    # 합계
    g = G(vm); g.mk(0, 0); g.mk(1, 2); g.cmd(2, 4); vm.run('omcs_week_cost'); check(vm.regs[0] == 500 + 1800 + 5000 and (vm.regs[2], vm.regs[3]) == (3, 2), '한 주 합계')
    # 목록 거르기
    for flt, want in [(0, range(0, 12)), (1, range(1, 12)), (2, [0]), (3, [1, 2, 3]), (4, [4]), (5, [5, 6, 7]), (6, [3]), (7, [10]), (8, [11])]:
        g = G(vm)
        for i in range(12):
            g.mk(i, 0); g.w.a(i, C.A_STATE, i)
        vm.companions[g.w.a(3, 0)] -= 1; vm.s('omcs_al_flt', flt); vm.run('omcs_army_list'); got = [g.d(A.AL_AT + k) for k in range(vm.regs[0])]; check(got == list(want), f'군대 목록 {flt}: {got}')
    # R2-C16·R2-C17: 영주의 군대(스스로 활동)는 작전 중. 본부 요약의 두 수 = 목록의 두 거르기에 나오는 군대 수
    g = G(vm); g.mk(0, 0); g.mk(1, 0); g.mk(2, 0); g.w.c(0, C.C_LORD, 1); g.w.a(2, C.A_STATE, 1); got = {}
    for flt in (1, 2):
        vm.s('omcs_al_flt', flt); vm.run('omcs_army_list'); got[flt] = [g.d(A.AL_AT + k) for k in range(vm.regs[0])]
    vm.run('omcs_summary'); check(got == {1: [0, 2], 2: [1]} and (g.d(C.SUM + 4), g.d(C.SUM + 5)) == (2, 1), f'R2-C17 영주의 군대 {got} 요약 {(g.d(C.SUM + 4), g.d(C.SUM + 5))}'); vm.s('omcs_al_flt', 0)


# V035: 양피지 화면·메뉴에서만 뜨는 알림(어둡게)과 지도에서도 뜨는 알림(예전 색)
NOTE_DARK = [*(f'prsnt_omcs_{x}' for x in 'army compose council fief gear gorder group orders recruit settings target'.split()),
             *(f'omcs_{x}' for x in 'army_create bg_move ch_budget gear_auto gear_do ld_appoint ps_set recruit retire rk_down xc_close'.split())]
NOTE_KEEP = {'omcs_ai_flee': [A.RD], 'omcs_army_tick': [A.MG], 'omcs_disband': [A.MG], 'omcs_fill_auto': [A.MG], 'omcs_gr_run': [A.MG, A.RD], 'omcs_ld_end': [A.MG], 'omcs_order_run': [A.MG, A.RD],
             'omcs_rk_up': [A.MG], 'omcs_sg_run': [A.MG, A.RD], 'omcs_escape': [A.MG], 'omcs_gw_daily': [A.MG], 'omcs_heal': [A.MG], 'omcs_settle': [A.MG, A.RD], 'omcs_sg_auto': [A.MG], 'omcs_exp': [A.MG],
             'menu_omcs_army.mno_omcs_mt_follow': [A.MG]}      # 알림 뒤 지도로 나간다
NOTE_REFUSE = {f'qstr_{x}' for x in 'omcs_xc_over omcs_bg_cap omcs_gw_down omcs_ps_cut omcs_cp_budget omcs_ldw_11 omcs_rc_bad omcs_clean_left'.split()}      # 예전에 빨강이던 문구


def note_tests(out):
    TO.note_check(check, out, 'omcs_', NOTE_DARK, NOTE_KEEP)
    C_ = TO.note_colors(out, 'omcs_')
    bad_ = [(w, q, c) for w in NOTE_DARK for q, c in C_.get(w, []) if (c == O.NOTE_BAD) != (q in NOTE_REFUSE)]
    check(not bad_, f'알림 색: 거절·모자람만 짙은 빨강 {bad_[:5]}')


def ui_tests(out):
    vm = TC.VM(out); TM.load_items(out, vm); S = {}; T = vm.trp
    for f, name, ops in pa.walk(out):
        if f == 'presentations' and name in U.NEW_PRSNT:
            S.setdefault(name, []).append(ops)
    ov = lambda k: vm.tslots[(T[O.STORE], k)]  # noqa: E731

    def load(n):
        vm.overlays.clear(); vm.ovpos.clear(); vm.ovsize.clear(); vm.ovflag.clear(); vm.ovrow.clear(); vm.next_ov = 0; vm.opened = []; vm.closed = False; vm.jumped = []; vm.ops(S[n][0])
        small = {x for x, s in vm.ovsize.items() if s == (800, 800) and vm.overlays[x][0] == 'create_text_overlay'}; tx = [(k, v) for k, v in vm.overlays.items() if k in small]
        for k, _ in tx:
            vm.ovpos.pop(k)
        x = TO.overlaps(vm); check(not x, f'{n} 겹침 {x[:4]}')
        for b in TO.boxes(vm):
            check('다시 ' in str(b[0]) or b[1] >= 0 and b[2] <= 1000 and b[3] >= 0 and b[4] <= 750, f'{n} 화면 밖 {b}')
        return [o[1] for o in vm.overlays.values() if o[1]]
    click = lambda n, k, p2=0: vm.ops(S[n][2], ov(k), p2)  # noqa: E731

    def say(s):
        return vm.overlays[ov(s)][1]
    ok, no = O.CONFIRM_SLOTS
    # ---- 군대 목록
    L = KA.UA; g = G(vm); t = load(KA.ARMIES); check('조건에 맞는 군대가 없습니다.' in t and '군대 0개 (1/1쪽)' in t and not any('군대를 누르면' in x for x in t), '빈 목록과 선택 안내 숨김')
    for count in (KA.ROWS, KA.ROWS + 1):
        g = G(vm)
        for i in range(count):
            g.mk(i, i % 5)
        TM.page_roundtrip(vm, '군대', count, KA.ROWS, KA.ARMIES, L, L + KA.ROWS + 1, A.AL_AT, 'omcs_al_page', load, click, ov)
    g = G(vm)
    for i in range(12):
        g.mk(i, i % 5); vm.tnames[g.w.c0 + i] = f'불사조 이름{i}'
    vm.s('omcs_budget', 10 ** 7); t = load(KA.ARMIES); check('군대 12개 (1/2쪽)' in t and any('군대를 누르면' in x for x in t) and any('), 병력 50/50, 정예 ' in x and '대기' in x for x in t) and ov(L + 11) == -1 and not TO.overlaps(vm), f'목록(DSN-39 병력 표기) {t[:8]} {TO.overlaps(vm)[:3]}'); click(KA.ARMIES, L + 12); check(vm.g('omcs_al_page') == 1, '다음 쪽'); load(KA.ARMIES); click(KA.ARMIES, L + 1); check(vm.g('omcs_sel') == 11 and vm.opened == [KA.ARMY], '줄 → 상세')
    load(KA.ARMIES); click(KA.ARMIES, L + 10); check(vm.g('omcs_al_flt') == 1 and vm.g('omcs_al_page') == 0, '보기 바꾸기'); vm.s('omcs_al_flt', 0); load(KA.ARMIES); click(KA.ARMIES, L + 13); check(vm.opened == [K.LIST] and vm.g('omcs_ls_state') == 2, '대기 지휘관'); load(KA.ARMIES); click(KA.ARMIES, L + 14); check(vm.opened == [U.HQ], '본부로')
    # ---- 군대 상세
    B = {b: KA.UM + k for k, (b, _) in enumerate(KA.BTN)}
    g = G(vm); p = g.mk(0, 4); vm.s('omcs_sel', 0); vm.s('omcs_cp_back', 0); t = load(KA.ARMY); check(any(x == '병력: 500/500명 (최대 1000명)' for x in t) and '상태: 대기' in t and any('정예: 285명 (기사 95, 하사관 190)' in x for x in t) and sum(1 for x in t if x.split(':')[0] in A.CLASSES) == 5, f'군대 상세 {t}')
    check('요새로 복귀' in t and '요새로 귀환' not in t, f'DSN-21a 군대 상세의 복귀 버튼 이름 {[x for x in t if "요새로" in x]}'); click(KA.ARMY, B['comp']); check(vm.opened == [KA.COMPOSE], '편성으로'); load(KA.ARMY); click(KA.ARMY, B['home']); check(say(KA.UM + 8) == '이미 요새에 있습니다.', '귀환'); click(KA.ARMY, B['fill']); check(say(KA.UM + 8) == '보충할 병력이 없습니다.', '보충 없음')
    click(KA.ARMY, B['group']); check(vm.opened == ['prsnt_omcs_groups'], '작전 그룹'); load(KA.ARMY)
    click(KA.ARMY, B['xc']); check(g.d(A.XC_REQ) == 1 and vm.closed and vm.jumped == [O.MENU], '병력 넘기기'); g.d(A.XC_REQ, 0); load(KA.ARMY); vm.s('omcs_remote', 1); click(KA.ARMY, B['xc']); check(say(KA.UM + 8) == '요새에 있거나 만난 군대만 할 수 있습니다.', '야영 교환'); click(KA.ARMY, B['comp']); check(say(KA.UM + 8) == '편성은 요새에서만 바꿀 수 있습니다.', '야영 편성'); click(KA.ARMY, B['fill']); check(say(KA.UM + 8) == '요새에서만 할 수 있습니다.', '야영 보충')
    vm.s('omcs_cp_back', 1); load(KA.ARMY); click(KA.ARMY, B['xc']); check(g.d(A.XC_REQ) == 1 and vm.jumped == [A.MENU], '만남 교환'); load(KA.ARMY); click(KA.ARMY, B['back']); check(vm.closed and vm.opened == [], '만남: 닫기'); vm.s('omcs_cp_back', 0); vm.s('omcs_remote', 0); load(KA.ARMY); click(KA.ARMY, B['back']); check(vm.opened == [KA.ARMIES], '목록으로')
    vm.parties[p].pop('att'); vm.pos[p] = 40; load(KA.ARMY); click(KA.ARMY, B['home']); check(vm.msgs[-1] == '요새로 부릅니다.' and vm.opened == [KA.ARMY] and g.w.a(0, C.A_CMD) == C.CMD_RETURN, '귀환 명령'); t = load(KA.ARMY); check('상태: 귀환' in t and any('근처' in x for x in t), '귀환 상태'); click(KA.ARMY, B['fill']); check(say(KA.UM + 8) == '요새에 있는 군대만 보충할 수 있습니다.', '멀리 보충')
    vm.parties[p]['battle'] = 2; load(KA.ARMY); click(KA.ARMY, B['disband']); check(say(KA.UM + 8) == KA.CMD_WHY[2] and vm.g('oso_confirm') == 0, '전투 중 해산 거부'); vm.parties[p]['battle'] = -1; vm.parties[p]['att'] = g.sh; vm.pos[p] = 0; g.w.a(0, C.A_CMD, 0)
    x = [k for k in vm.members[p] if k != g.w.c0][0]; vm.members[p][x] -= 3; vm.companions[p] -= 3; load(KA.ARMY); click(KA.ARMY, B['fill']); check(vm.g('oso_confirm') == KA.CF_FILL, '보충 확인'); t = load(KA.ARMY); check(any('모집 3명' in y for y in t), f'보충 문구 {t}'); click(KA.ARMY, no); check(vm.g('oso_confirm') == 0 and g.size(p) == 497, '보충 취소'); vm.s('oso_confirm', KA.CF_FILL); load(KA.ARMY); click(KA.ARMY, ok); check(g.size(p) == 500 and vm.opened == [KA.ARMY], '보충 실행')
    load(KA.ARMY); click(KA.ARMY, B['disband']); t = load(KA.ARMY); check(any('병력 500명은 주둔군' in y for y in t), '해산 문구'); vm.key = 1; vm.ops(S[KA.ARMY][1]); vm.key = None; check(vm.g('oso_confirm') == 0 and vm.parties[p].get('active', True), 'Esc = 취소'); vm.s('oso_confirm', KA.CF_DISBAND); load(KA.ARMY); click(KA.ARMY, ok); check(not vm.parties[p]['active'] and vm.opened == [KA.ARMIES], '해산 실행'); load(KA.ARMY); check(KA.ARMIES in vm.opened, '없는 군대')
    # R2-C18: 영주의 군대에는 할 수 없는 네 버튼은 흐리게, 여느 군대는 그대로(해산만 붉게)
    for ld_ in (0, 1):
        g = G(vm); g.mk(0, 0); g.w.lord(0) if ld_ else None; vm.s('omcs_sel', 0); vm.s('oso_confirm', 0); load(KA.ARMY); col = [vm.ovcol.get(ov(B[b])) for b in ('fill', 'xc', 'home', 'disband')]
        check(col == ([O.MUTED] * 4 if ld_ else [None] * 3 + [0xA01818]), f'R2-C18 군대 상세 버튼 색(영주 {ld_}) {col}')
    # ---- 편성: 새 군대
    Q = KA.UC; g = G(vm); g.cmd(0, 1); vm.s('omcs_sel', 0); load(K.DETAIL); click(K.DETAIL, K.UD + 2); check(vm.opened == [KA.COMPOSE] and g.d(A.D_CMD) == 0, '상세 → 편성'); t = load(KA.COMPOSE); check('합계 0/100명' in t and '비율 합계 100%' in t and '목표 병력 (최대 200)' in t and '정예 비율 % (20~30)' in t, f'편성 문구 {t}')
    # 수정 지시서 3 DSN-35: 오른쪽 위 상자(위 끝 636)·아래 상자(위 끝 274)의 첫 줄 위 여백 = 왼쪽 상자(위 끝 636)의 첫 줄(목표 병력) 위 여백
    yof = lambda f_: [vm.ovpos[k][1] for k, o_ in vm.overlays.items() if o_[1] and k in vm.ovpos and f_(o_[1])]  # noqa: E731
    y0, y1, y2 = yof(lambda s: s.startswith('목표 병력 (')), yof(lambda s: ': ' in s and '/' in s and s.split(': ')[-1].replace('/', '').isdigit()), yof(lambda s: s.startswith('합계 '))
    check(len(y0) == 1 and y1 and len(y2) == 1 and max(y1) == y0[0] == 600 and 274 - (y2[0] + 24) == 636 - (y0[0] + 24), f'DSN-35 편성 화면 첫 줄 자리: 왼쪽 {y0} 오른쪽 위 {sorted(y1)[-2:]} 오른쪽 아래 {y2}')
    check((ov(Q + 2 + 3) == -1) == (not UN[15][2][3]), '없는 병과에는 숫자 상자가 없음'); click(KA.COMPOSE, Q, 150); click(KA.COMPOSE, Q + 1, 30); check((g.d(A.D_T), g.d(A.D_E)) == (150, 30), '숫자 상자'); click(KA.COMPOSE, Q + 13); t = load(KA.COMPOSE); check('합계 0/150명' in t, '미리보기')
    # F08 재계산을 누르기 전에도 합계와 적용 안내가 같은 비율을 가리켜야 한다.
    old_ratio = g.d(A.D_R)
    for delta in (-1, 1, 0):
        click(KA.COMPOSE, Q + 2, old_ratio + delta)
        texts = [o[1] for o in vm.overlays.values()]
        check(f'비율 합계 {100 + delta}%' in texts, f'F08 입력 변경 직후 {100 + delta}%')
        if delta:
            check(say(Q + 15) == '비율 합계가 100%가 아닙니다.', 'F08 잘못된 비율은 재계산 전에도 경고')
            click(KA.COMPOSE, Q + 11)
            check(vm.g('oso_confirm') == 0, 'F08 99·101%에서 확인창 금지')
        else:
            check('다시 계산' in say(Q + 15), 'F08 100% 복구 후 갱신 전 금액을 확정값으로 표시하지 않음')
    click(KA.COMPOSE, Q + 2, 5)
    click(KA.COMPOSE, Q + 13)
    t = load(KA.COMPOSE)
    check('비율 합계가 100%가 아닙니다.' in t and '적용할 수 있습니다.' not in t, 'F08 재계산 뒤 비율 오류 안내')
    click(KA.COMPOSE, Q + 11); check(say(Q + 15) == '비율 합계가 100%가 아닙니다.' and vm.g('oso_confirm') == 0, '비율 합계'); click(KA.COMPOSE, Q + 12); load(KA.COMPOSE); check(sum(g.d(A.D_R + c) for c in range(5)) == 100 and g.d(A.D_E) == 25, '비율 초기화')
    for j, (k, n) in enumerate(((A.D_SRC, 3), (A.D_AUTO, 3), (A.D_PRI, 4))):
        for _ in range(n):
            load(KA.COMPOSE); b = g.d(k); click(KA.COMPOSE, Q + 7 + j); check(g.d(k) == (b + 1) % n, f'바꾸기 {j}')
    g.d(A.D_PRI, 2); load(KA.COMPOSE); b = g.d(A.D_ROW); click(KA.COMPOSE, Q + 10); check(g.d(A.D_ROW) != b and g.d(A.TR + g.d(A.D_ROW)) > 0, '보충할 병종'); g.d(A.D_PRI, 0); load(KA.COMPOSE); check(ov(Q + 10) == -1, '병종 버튼 숨김')
    vm.s('omcs_budget', 5); load(KA.COMPOSE); click(KA.COMPOSE, Q + 11); check(say(Q + 15) == KA.NEW_WHY[6], '예산 부족'); vm.s('omcs_budget', 10 ** 7); load(KA.COMPOSE); click(KA.COMPOSE, Q + 11); check(vm.g('oso_confirm') == KA.CF_CREATE, '편성 확인'); t = load(KA.COMPOSE); check(any('군대를 편성합니다' in x for x in t) and '적용' not in t, '확인 문구'); click(KA.COMPOSE, no); check(g.w.c(0, 0) == 1, '취소')
    vm.s('oso_confirm', KA.CF_CREATE); load(KA.COMPOSE); click(KA.COMPOSE, ok); check(vm.opened == [KA.ARMY] and g.size(g.w.a(0, 0)) == 150, '편성 실행')
    load(K.DETAIL); click(K.DETAIL, K.UD + 2); check(vm.opened == [KA.ARMY], '상세 → 군대 상세')
    # 있는 군대
    p = g.w.a(0, 0); vm.run('omcs_draft_load', 0); load(KA.COMPOSE); click(KA.COMPOSE, Q, 60); click(KA.COMPOSE, Q + 11); t = load(KA.COMPOSE); check(vm.g('oso_confirm') == KA.CF_APPLY and any('요새로 90명' in x for x in t), f'변경 확인 {t}'); click(KA.COMPOSE, ok); check(g.size(p) == 60 and g.w.a(0, A.A_TARGET_N) == 60 and sum(vm.members[g.sh].values()) == 90, '변경 실행')
    vm.parties[p].pop('att'); vm.pos[p] = 50; load(KA.COMPOSE); click(KA.COMPOSE, Q, 80); click(KA.COMPOSE, Q + 11); check(say(Q + 15).startswith('설정만 저장') and g.w.a(0, A.A_TARGET_N) == 80 and g.size(p) == 60, '밖이면 설정만'); click(KA.COMPOSE, Q + 14); check(vm.opened[-1:] == [KA.ARMY], '취소 → 군대')
    g.cmd(1); vm.run('omcs_draft_load', 1); load(KA.COMPOSE); click(KA.COMPOSE, Q + 14); check(vm.opened == [K.DETAIL], '취소 → 상세'); vm.s('omcs_sel', 1); vm.s('omcs_remote', 1); load(K.DETAIL); click(K.DETAIL, K.UD + 2); check(say(K.UD + 11) == KA.NEW_WHY[1], '야영: 편성 거부')
    # 모집과 함께
    g = G(vm); vm.s('omcs_rc_rank', 0); vm.run('omcs_rc_open'); t = load(K.RECRUIT); check('군대: 나중에 편성' in t, '모집 화면'); click(K.RECRUIT, K.UR + 12); check(g.d(A.D_WITH) == 1, '함께'); t = load(K.RECRUIT); check('군대: 함께 편성' in t and any(x.startswith('목표 50명') for x in t), f'함께 문구 {t}'); click(K.RECRUIT, K.UR + 13); check(vm.opened == [KA.COMPOSE], '편성 설정'); t = load(KA.COMPOSE); check('모집 화면으로 돌아가면 지휘관과 함께 편성합니다.' in t, '모집 편성 문구')
    click(KA.COMPOSE, Q, 20); click(KA.COMPOSE, Q + 11); check(vm.opened == [K.RECRUIT], '모집으로'); load(K.RECRUIT); click(K.RECRUIT, K.UR + 9); t = load(K.RECRUIT); check(any('군대를 편성합니다' in x and '모집 20명' in x for x in t), f'확인 {t}'); click(K.RECRUIT, ok); check(vm.opened == [K.DETAIL] and g.size(g.w.a(0, 0)) == 20, '함께 모집 실행')
    # 예산 화면
    g = G(vm); g.mk(0, 0); g.mk(1, 1); vm.s('omcs_budget', 100); t = load(K.BUDGET); check(any('군대 2개' in x for x in t) and '다음 정산에 군사 예산이 모자랍니다' in t and '유지할 수 있는 기간: 0주' in t, f'예산 {t}'); vm.s('omcs_budget', 10 ** 9); t = load(K.BUDGET); check('다음 정산에 군사 예산이 모자랍니다' not in t, '넉넉'); click(K.BUDGET, K.UB + 11); check(vm.opened == [KA.ARMIES], '군대별 보기')
    g.w.a(0, A.A_AUTO, 1); vm.companions[g.w.a(0, 0)] -= 1; t = load(U.HQ); check('보충 승인을 기다리는 군대 1개' in t, '본부 승인 대기')


def fast(out, d, k, body):
    P.BODIES[k] = body; TC.fast(out, d, k); del P.BODIES[k]


def main():
    if TC.SRC is None:
        raise SystemExit('사용: py -I -X utf8 tools/wbmerge/test_omcs_army.py <체인 출력의 base16>')
    tmp = tempfile.mkdtemp(prefix='omcs_army_'); out = os.path.join(tmp, 'out'); lay = json.load(open(P.DEF_LAYOUT, encoding='utf-8')); P.build(TC.SRC, out, lay)
    N0 = TO.load_names(TC.SRC); u, kn = A.units(TC.SRC, N0); UN.extend(u); KNOWN.update(kn); parts = [('편성', compose_tests), ('이동', move_tests), ('군대', life_tests), ('재정', money_tests)]

    def vmof(d):
        vm = TC.VM(d); TM.load_items(d, vm); return vm
    for k, (n, f) in enumerate(parts, 1):
        print(f'[{k}] {n}'); f(vmof(out))
    print('[5] 화면'); ui_tests(out); note_tests(out)
    print('[6] 변이'); quiet[0] = True; B = A.scripts(TC.SRC, N0); n0 = len(bad)
    muts = [('omcs_compose', 'val_add :l5 99', 'val_add :l5 0', 0), ('omcs_compose', '!gt :l18 :l3', 'eq 0 0', 0), ('omcs_compose', 'gt :l20 :l24', 'ge :l24 :l20', 0), ('omcs_draft_ratio', 'val_add :l7 :l3', 'val_add :l7 0', 0), ('omcs_draft_clamp', 'val_add reg2 1', 'val_add reg2 2', 0),
            ('omcs_move', 'val_min :l3 :l5', 'val_min :l3 9999', 1), ('omcs_move', 'party_wound_members :l1 :l2 :l6', 'assign :l99 0', 1), ('omcs_move_fit', 'val_min :l3 reg0', 'val_min :l3 9999', 1), ('omcs_move_fit', 'party_wound_members :l0 :l2 :l5', 'assign :l99 0', 1), ('omcs_swap', 'val_min :l7 :l4', 'val_min :l7 9999', 1), ('omcs_move', '!troop_is_hero :l2', 'eq 0 0', 1),
            ('omcs_plan', 'val_min :l28 :l15', 'val_min :l28 9999', 2), ('omcs_plan', 'val_min :l31 :l32', 'assign :l99 0', 2), ('omcs_plan', '!eq oso_suspended 0', 'eq 0 1', 2), ('omcs_plan', '!eq :l5 2', 'eq 0 0', 2), ('omcs_plan', 'val_add :l15 :l17', 'assign :l99 0', 2), ('omcs_fill', '!gt :l10 0', 'eq 0 0', 2), ('omcs_fill', '!gt :l11 :l2', 'eq 0 0', 2), ('omcs_fill', 'val_sub omcs_budget :l37', 'assign :l99 0', 2),
            ('omcs_fill', 'gt :l16 :l20', 'eq 0 0', 2), ('omcs_army_check', '!eq omcs_remote 0', 'eq 0 1', 2), ('omcs_army_check', '!ge omcs_budget :l8', 'eq 0 1', 2), ('omcs_enter', 'party_attach_to_party :l0 :l1', 'assign :l99 0', 2), ('omcs_rc_army', '!ge omcs_budget :l1', 'eq 0 1', 2), ('omcs_cmd_check', 'gt reg0 0', 'eq 0 1', 2), ('omcs_cmd_check', 'is_between :l8 6 8', 'eq 0 1', 2),
            ('omcs_xc_close', '!eq :l10 :l4', 'eq 0 0', 2), ('omcs_xc_close', 'party_add_leader :l3 :l4', 'assign :l99 0', 2), ('omcs_army_tick', 'eq :l7 2', 'ge :l7 1', 2), ('omcs_escape', '!ge :l7 omcs_c_escape', 'eq 0 1', 2), ('omcs_disband', 'call_script omcs_party_home :l2', 'assign :l99 0', 2), ('omcs_avail_row', '!gt :l9 :l3', 'eq 0 0', 2),
            ('omcs_settle', f'store_sub :l24 {len(C.RANKS) - 1} :l23', 'assign :l24 :l23', 3), ('omcs_settle', 'val_sub omcs_budget :l10', 'assign :l99 0', 3), ('omcs_settle', '!eq :l8 1', 'eq 0 0', 3), ('omcs_settle', 'eq :l13 0', 'eq 0 0', 3), ('omcs_settle', '!gt :l15 0', 'eq 0 0', 3), ('omcs_settle', 'eq omcs_off 0', 'eq 0 0', 3), ('omcs_upkeep', '!eq :l3 1', 'eq 0 0', 3), ('omcs_upkeep', 'val_div :l1 100', 'val_div :l1 99', 3)]
    for k, a, b, part in muts:
        assert a in B[k], (k, a)
        d = os.path.join(tmp, 'm'); fast(out, d, k, [b if x == a else x for x in B[k]]); caught = False
        try:
            parts[part][1](vmof(d)); caught = len(bad) > n0
        except (AssertionError, KeyError, IndexError, StopIteration, ValueError, RuntimeError, ZeroDivisionError):
            caught = True
        del bad[n0:]; shutil.rmtree(d, ignore_errors=True)
        if not caught:
            print('  변이를 잡지 못함:', k, a); bad.append(f'변이 {k} {a}'); n0 += 1
    TO.zone_sweep(check, 'test_omcs_army', danger=('해산', '비율 초기화')); shutil.rmtree(tmp, ignore_errors=True); print('결과:', '통과' if not bad else f'실패 {len(bad)}건'); sys.exit(bool(bad))


if __name__ == '__main__':
    main()
