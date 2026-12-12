"""OSO_23 군대 프리셋(OMCS) 시험. py -I -X utf8 test_omcs_preset.py [16단계 출력]

프리셋 편성 군대의 생성·편성 변경·보충(주둔군 우선, 모집, 예산, 넘침, 교대), 계급 최대를 넘으면 비율대로 줄이기, 초안 저장·읽기, 자동 편성으로 되돌리기, 치트·정지, 변이."""
import json
import os
import shutil
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, '..', 'pctf'))
import test_omcs_army as TA  # noqa: E402  (test_omcs_core가 sys.argv를 읽는다)
import test_omcs_core as TC  # noqa: E402
import test_omcs_cmd as TM  # noqa: E402
import test_oso as TO  # noqa: E402
import omcs_patch as P  # noqa: E402
import omcs_army as A  # noqa: E402
import omcs_preset as PSO  # noqa: E402
import oso_preset as PS  # noqa: E402
import oso_patch as O  # noqa: E402
import omcs_ui as U  # noqa: E402
import omcs_ui_army as KA  # noqa: E402
import phase0_audit as pa  # noqa: E402

bad = TA.bad
check = TA.check


class X:
    def __init__(self, vm):
        self.vm = vm; self.g = TA.G(vm); self.E = vm.trp[PS.E]; self.PT2 = vm.trp[PS.PT[2]]; self.kn, self.dr, _ = self.g.u; self.sol = self.g.w.sol
        self.st = [vm.trp[x] for x in PSO.ST]
        vm.s('oso_ch_mfree', 0); vm.s('oso_suspended', 0); vm.s('oso_ch_preset', 0)

    def e(self, k, v=None):
        if v is not None:
            self.vm.tslots[(self.E, k)] = v
        return self.vm.tslots.get((self.E, k), 0)

    def setp(self, pairs):
        self.e(PSO.DP, len(pairs))
        for j, (t, c) in enumerate(pairs):
            self.e(PSO.DP + 1 + 2 * j, t); self.e(PSO.DP + 2 + 2 * j, c)

    def getp(self):
        return [(self.e(PSO.DP + 1 + 2 * j), self.e(PSO.DP + 2 + 2 * j)) for j in range(self.e(PSO.DP))]

    def rows(self, b):
        return [self.e(b + j) for j in range(self.e(PSO.DP))]

    def price(self, t, m):
        return TA.wage(self.vm, t) * m

    def mem(self, p):
        return {t: n for t, n in self.vm.members[p].items() if t != self.g.w.c0 and n}


def army_tests(vm):
    # ---- 생성: 기사(주둔군 일부 + 모집), 하사관(모집), 용병(주둔군만, 모집 불가)
    x = X(vm); g = x.g; kn, dr, sol = x.kn, x.dr, x.sol
    g.gar(m={kn: (3, 1), sol: (5, 0)}); g.cmd(0, 1); vm.run('omcs_draft_new', 0, 1); check(x.e(PSO.DP) == 0, '새 초안은 자동 편성')
    x.setp([(kn, 5), (dr, 4), (sol, 6)]); b0 = vm.g('omcs_budget'); vm.s('omcs_wk_out', 0)
    vm.run('omcs_army_create', 0); p = g.w.a(0, 0); check(vm.regs[0] == 1 and p > 0, '프리셋 군대 생성')
    if not p:
        return
    check(x.mem(p) == {kn: 5, dr: 4, sol: 5}, f'생성 인원 {x.mem(p)}')
    cost = 3 * x.price(kn, 40) + 4 * x.price(dr, 30); check(b0 - vm.g('omcs_budget') == cost == vm.g('omcs_wk_out'), f'생성 비용 {b0 - vm.g("omcs_budget")} != {cost}')
    check(x.rows(PSO.RC) == [2, 2, 3], f'판정 {x.rows(PSO.RC)}'); check(x.rows(PSO.RP)[2] == -1, '용병은 모집 불가')
    check(vm.members[g.sh].get(kn, 0) == 1 and vm.wounded.get((g.sh, kn), 0) == 1 and vm.members[g.sh].get(sol, 0) == 0, '주둔군 건강 병력만')
    st = x.st[0]; check(vm.tslots.get((st, 0), 0) == 3 and vm.tslots.get((st, 1)) == kn and vm.tslots.get((st, 2)) == 5, '군대 프리셋 저장')
    # ---- 초안 읽기: 다른 지휘관 초안 뒤에도 돌아온다
    vm.run('omcs_draft_new', 3, 0); check(x.e(PSO.DP) == 0, '다른 초안'); vm.run('omcs_draft_load', 0); check(x.getp() == [(kn, 5), (dr, 4), (sol, 6)], f'초안 읽기 {x.getp()}')
    # ---- 편성 변경: 프리셋에 없는 병종은 모두, 넘는 몫은 요새로. 부상병 교대
    lo = vm.trp['trp_looter']; vm.members[p][lo] = 7; vm.members[p][kn] = 8; vm.wounded[(p, kn)] = 2; vm.companions[p] = 1 + sum(x.mem(p).values())
    g.gar(m={kn: (4, 0)}); tot = g.total(); b = vm.g('omcs_budget')
    vm.run('omcs_plan', 0, 1, 0); check(g.d(A.SUM_X) == 10 and x.rows(PSO.RX) == [3, 0, 0], f'요새로 계획 {g.d(A.SUM_X)}')
    vm.run('omcs_fill', 0, 1, 10 ** 7); check(vm.regs[0] == 1 and vm.regs[3] == 10, f'편성 변경 요새로 {vm.regs[3]}')
    check(x.mem(p) == {kn: 5, dr: 4, sol: 5} and vm.members[g.sh].get(lo) == 7, f'편성 변경 {x.mem(p)}'); check(g.total() == tot and vm.g('omcs_budget') == b, '편성 변경은 총원·예산 불변')
    check(vm.wounded.get((p, kn), 0) == 0, '부상병은 요새로 먼저')
    # ---- 보충: 예산 안에서만
    vm.members[p][kn] = 1; vm.members[p][dr] = 4; g.gar(m={}); pk = x.price(kn, 40); vm.s('omcs_budget', pk + pk // 2); vm.run('omcs_fill_auto', 0, 0)
    check(vm.regs[0] == 1 and vm.regs[1] == pk and vm.members[p][kn] == 2, f'보충 예산 {vm.regs[0]} {vm.regs[1]}')
    g.gar(m={sol: (20, 0)}); vm.members[p][sol] = 3; vm.run('omcs_fill_auto', 0, 0); check(vm.members[p][sol] == 6 and vm.members[g.sh][sol] == 17, '주둔군은 모자란 만큼만')
    # 정지면 모집 없음, 비용 면제 치트면 0
    vm.s('omcs_budget', 10 ** 7); vm.s('oso_suspended', 1); vm.run('omcs_fill_auto', 0, 0); check(vm.regs[0] == 0, '정지 중 모집 없음'); vm.s('oso_suspended', 0)
    vm.s('oso_ch_mfree', 1); b = vm.g('omcs_budget'); vm.run('omcs_fill_auto', 0, 0); check(vm.regs[0] == 3 and vm.g('omcs_budget') == b and vm.members[p][kn] == 5, f'비용 면제 {vm.regs[0]}'); vm.s('oso_ch_mfree', 0)
    vm.s('omcs_budget', O.FUNDS_CAP); vm.msgs = []; vm.run('omcs_ch_budget'); check(len(vm.msgs) == 1 and vm.msgs[0].startswith('군사 예산이 상한'), f'R2-C14 상한에서 예산 버튼 {vm.msgs}'); vm.s('omcs_budget', 10 ** 7)
    # 교대: 주둔군 건강 병력과 부상병을 바꾼다(인원 불변)
    vm.wounded[(p, dr)] = 3; g.gar(m={dr: (5, 0)}); vm.run('omcs_fill_auto', 0, 0); check(vm.regs[0] == 0 and vm.wounded.get((p, dr), 0) == 0 and vm.wounded.get((g.sh, dr), 0) == 3 and vm.members[p][dr] == 4, '부상병 교대')
    # 요새 밖이면 하지 않는다
    vm.parties[p]['att'] = -1; vm.pos[p] = 999; vm.members[p][kn] = 1; vm.run('omcs_fill', 0, 0, 10 ** 7); check(vm.regs[0] == 0 and vm.members[p][kn] == 1, '요새 밖'); vm.parties[p]['att'] = g.sh; vm.pos[p] = 0
    # ---- 계급 최대를 넘으면 병종별 비율대로 줄이기(A139), 목표 = 합계
    vm.run('omcs_rank_info', 1); mx = vm.regs[2]; base = 0

    def ref(cs, m):
        tot = sum(cs)
        if tot <= m:
            return list(cs)
        k = [c * m // tot for c in cs]; r = [c * m % tot for c in cs]
        if len(cs) <= m:
            for i, c in enumerate(cs):
                if k[i] == 0 and c > 0:
                    k[i], r[i] = 1, -1
        for i, c in enumerate(cs):
            if c == 0:
                r[i] = -1
        for _ in cs:
            if sum(k) >= m:
                break
            b = max(range(len(cs)), key=lambda i: (r[i], -i))
            if r[b] < 0:
                break
            k[b] += 1; r[b] = -1
        for _ in cs:
            if sum(k) <= m:
                break
            b = max(range(len(cs)), key=lambda i: (k[i], -i))
            if k[b] <= 1:
                break
            k[b] -= 1
        return k

    def put(cs):
        ts = [kn, dr, sol][:len(cs)]
        for j, (tt, c) in enumerate(zip(ts, cs)):
            vm.tslots[(x.PT2, base + 1 + 2 * j)] = tt; vm.tslots[(x.PT2, base + 2 + 2 * j)] = c
        vm.tslots[(x.PT2, base)] = len(cs); vm.msgs = []; vm.run('omcs_draft_load', 0); vm.run('oso_ps_ext', 1, 0, 0)
        want = [(tt, c) for tt, c in zip(ts, ref(cs, mx)) if c > 0]
        return want, ts

    for cs in [(mx - 2, 10, 3), (mx * 3, mx, 1), (mx * 2, 1, 1), (mx, 0, mx), (mx // 2, 3, 2)]:
        want, ts = put(list(cs)); got = x.getp(); tot = sum(c for _, c in got)
        check(got == want, f'비율 {cs} {got} {want}')
        check(tot == min(sum(cs), mx) and g.d(A.D_T) == tot, f'비율 합계 {cs} {tot} {g.d(A.D_T)}')
        check(len(vm.msgs) == (2 if sum(cs) > mx else 1), f'비율 알림 {cs} {len(vm.msgs)}')
        check(all(x.e(PSO.RW + j) == 0 and x.e(PSO.RH + j) == 0 for j in range(PSO.PS.NR)), '계산 칸 비움')
    # 비율이 유지되는지: 600:300:100 → 최대의 60%:30%:10% 근처, 작은 병종도 남는다
    want, _ = put([mx * 6, mx * 3, mx]); got = [c for _, c in x.getp()]
    check(len(got) == 3 and got[0] > got[1] > got[2] >= 1 and sum(got) == mx, f'비율 유지 {got}')
    # ---- 자동 편성으로: 병종 수 0 → 기존 계획
    x.e(PSO.DP, 0); vm.run('omcs_draft_save', 0); vm.run('omcs_draft_load', 0); check(x.e(PSO.DP) == 0 and vm.tslots.get((x.st[0], 0)) == 0, '자동 편성으로 저장')
    vm.run('omcs_plan', 0, 1, 0); check(sum(g.col(A.W)) == g.d(A.D_T), '자동 편성 계획')
    # ---- 30번 이후 지휘관은 창고 10
    vm.run('omcs_draft_new', 31, 0); x.setp([(dr, 2)]); vm.run('omcs_draft_save', 31); check(vm.tslots.get((x.st[1], 41)) == 1 and vm.tslots.get((x.st[1], 42)) == dr, '창고 10')
    # ---- 예산·확장 고리
    vm.s('omcs_budget', 4321); vm.run('oso_ps_ext', 3); check(vm.regs[0] == 4321, '군사 예산')
    # ---- 유지비: 프리셋 목표 인원 기준
    x.setp([(kn, 2), (sol, 3)]); vm.run('omcs_plan_upkeep'); got = vm.regs[0]; want = (2 * TA.wage(vm, kn) + 3 * TA.wage(vm, sol)) * vm.g('omcs_c_upkeep') // 100; check(got == want, f'유지비 {got} != {want}')


def ui_tests(out):
    vm = TC.VM(out); TM.load_items(out, vm); S = {}; T = vm.trp
    for f, name, ops in pa.walk(out):
        if f == 'presentations' and name in U.NEW_PRSNT:
            S.setdefault(name, []).append(ops)
    ov = lambda k: vm.tslots[(T[O.STORE], k)]  # noqa: E731

    def load(n):
        vm.overlays.clear(); vm.ovpos.clear(); vm.ovsize.clear(); vm.ovflag.clear(); vm.ovrow.clear(); vm.next_ov = 0; vm.opened = []; vm.closed = False; vm.jumped = []; vm.ops(S[n][0])
        tx = [o[1] for o in vm.overlays.values() if o[1]]
        small = {x for x, s in vm.ovsize.items() if s == (800, 800) and vm.overlays[x][0] == 'create_text_overlay'}
        for k in small:
            vm.ovpos.pop(k, None)
        x = TO.overlaps(vm); check(not x, f'{n} 겹침 {x[:4]}')
        for b in TO.boxes(vm):
            check(b[1] >= 0 and b[2] <= 1000 and b[3] >= 0 and b[4] <= 750, f'{n} 화면 밖 {b}')
        lines = [y for s in tx for y in str(s).split('^')]; check(all(TO.text_width(s) < 900 for s in lines), f'{n} 폭 {[s for s in lines if TO.text_width(s) >= 900]}')
        return tx
    click = lambda n, k: vm.ops(S[n][2], ov(k), 0)  # noqa: E731
    x = X(vm); g = x.g; g.cmd(0, 2); vm.run('omcs_draft_new', 0, 2); g.d(A.D_CMD, 0); vm.s('omcs_sel', 0); vm.s('oso_confirm', 0)
    tx = load(U.HQ); check('군대 프리셋' in tx, '본부 군대 프리셋 버튼'); vm.opened = []; vm.ops(S[U.HQ][2], ov(U.U + 8), 0); check(vm.opened == [PS.PRESETS] and x.e(PS.KIND) == 2 and x.e(PS.MODE) == 0, f'본부 → 목록 {vm.opened}')
    tx = load(KA.COMPOSE); check('프리셋' in tx and '비율 초기화' in tx, '자동 편성 화면')
    lo = vm.trp['trp_looter']; x.setp([(x.kn, 3), (x.dr, 2), *[(lo + j, 1) for j in range(8)]])
    tx = load(KA.COMPOSE); check('자동 편성으로' in tx and '다음' in tx and '다음 쪽' not in tx and any('편성 방식: 프리셋 (병종 10종)' == s for s in tx), f'프리셋 편성 화면 {tx[:6]}')
    check(sum(1 for s in tx if s.startswith('주둔군 +')) == PSO.PAGE_ROWS, '한 쪽 7줄')
    # 수정 지시서 3 DSN-35: 프리셋 편성의 오른쪽 위 첫 줄도 왼쪽 상자 첫 줄(y 600)과 같은 높이, 쪽 넘김 버튼은 오른쪽 아래 상자(504~950, 위 끝 274) 안
    y1 = [vm.ovpos[k][1] for k, o_ in vm.overlays.items() if o_[1] and k in vm.ovpos and ': ' in o_[1] and o_[1].split(': ')[-1].replace('/', '').isdigit()]; pgb = vm.ovpos[ov(KA.UC + 17)]
    check(len(y1) == PSO.PAGE_ROWS and max(y1) == 600 and pgb[0] + 48 <= 950 - 12 and pgb[1] + 36 <= 274, f'DSN-35 프리셋 편성 첫 줄 {sorted(y1)[-2:]}, 쪽 넘김 버튼 {pgb}')
    click(KA.COMPOSE, KA.UC + 17); check(x.e(PSO.PG) == 1, '다음 쪽'); tx = load(KA.COMPOSE); check(sum(1 for s in tx if s.startswith('주둔군 +')) == 3, '둘째 쪽 3줄')
    vm.opened = []; click(KA.COMPOSE, KA.UC + 16); check(vm.opened == [PS.PRESETS] and x.e(PS.MODE) == 1 and x.e(PS.TGT) == 0, f'편성 → 목록 고르기 {vm.opened}')
    vm.opened = []; vm.run('oso_ps_ext', 2); check(vm.opened == [KA.COMPOSE], f'고르기 뒤 편성 화면 {vm.opened}')
    x.e(PS.MODE, 0); vm.opened = []; vm.run('oso_ps_ext', 2); check(vm.opened == [U.HQ], f'관리 뒤 본부 {vm.opened}')
    click(KA.COMPOSE, KA.UC + 12); check(x.e(PSO.DP) == 0, '자동 편성으로')


def end_hook_tests(B0):
    """최종 검수 OSX-C05: 스크립트 끝에 끼우는 치트 훅(OMCS 쪽 3곳: omcs_price, omcs_rank_wage, omcs_upkeep)은 끝 연산이 기대한 표식일 때만 끼운다.
    지금 입력에서는 고치기 전과 같은 결과, 대상 스크립트의 끝을 바꾼 가짜 입력에서는 멈춘다."""
    import copy
    from port_items import PortError
    CH = P.CH; B = copy.deepcopy(B0); CH.omcs_hooks(B)
    on = ['try_begin', 'eq oso_ch_mfree 1']
    want = {'omcs_price': B0['omcs_price'][:-1] + [*on, 'assign :l2 0', 'end_try'] + B0['omcs_price'][-1:],
            'omcs_rank_wage': B0['omcs_rank_wage'] + [*on, 'assign reg0 0', 'end_try'], 'omcs_upkeep': B0['omcs_upkeep'] + [*on, 'assign reg0 0', 'end_try']}
    for n, w in want.items():
        check(B[n] == w, f'OSX-C05: {n}의 훅 결과가 고치기 전과 다르다 {B[n][-8:]}')
    fakes = [(n, lambda x: x + ['val_max reg0 1'], '끝에 연산이 더 붙음') for n in want]
    fakes += [('omcs_price', lambda x: x[:-1] + ['assign reg0 :l3'], '결과 연산이 바뀜'), ('omcs_rank_wage', lambda x: x[:-1] + ['assign reg0 :l2'], '결과 연산이 바뀜'),
              ('omcs_upkeep', lambda x: x[:-2] + ['assign reg0 :l1', 'end_try'], '끝 순서가 바뀜')]
    for n, f, why in fakes:
        B = copy.deepcopy(B0); B[n] = f(B[n])
        try:
            CH.omcs_hooks(B); stopped = False
        except PortError:
            stopped = True
        check(stopped, f'OSX-C05: {n}의 끝을 바꾼 가짜 입력({why})에서 멈추지 않는다')


def main():
    if TC.SRC is None:
        raise SystemExit('사용: py -I -X utf8 tools/wbmerge/test_omcs_preset.py <체인 출력의 base16>')
    import copy
    tmp = tempfile.mkdtemp(prefix='omcs_ps_'); out = os.path.join(tmp, 'out'); lay = json.load(open(P.DEF_LAYOUT, encoding='utf-8'))
    saved = []; orig = P.CH.omcs_hooks

    def capture(B):              # 치트 훅을 끼우기 직전의 스크립트 본문을 받아 둔다(OSX-C05)
        saved.append(copy.deepcopy(B))
        return orig(B)
    P.CH.omcs_hooks = capture
    try:
        P.build(TC.SRC, out, lay)
    finally:
        P.CH.omcs_hooks = orig
    print('[0] 끝에 끼우는 치트 훅(OSX-C05)'); end_hook_tests(saved[0])
    N0 = TO.load_names(TC.SRC); u, kn = A.units(TC.SRC, N0); TA.UN.extend(u); TA.KNOWN.update(kn)

    def vmof(d):
        vm = TC.VM(d); TM.load_items(d, vm); return vm
    print('[1] 군대 프리셋'); army_tests(vmof(out))
    print('[2] 화면'); ui_tests(out)
    print('[3] 변이'); TA.quiet[0] = True; n0 = len(bad)
    B = PSO.hook(A.scripts(TC.SRC, N0), 'prsnt_omcs_compose', 'prsnt_omcs_hq')
    muts = [('omcs_ps_plan', 'val_min :l33 :l28', 'assign :l99 0'), ('omcs_ps_plan', 'val_min :l34 :l36', 'assign :l99 0'), ('omcs_ps_plan', '!ge :l30 0', 'eq 0 1'),
            ('omcs_ps_plan', 'val_add :l19 :l18', 'assign :l99 0'), ('omcs_ps_fill', 'val_sub omcs_budget :l25', 'assign :l99 0'), ('omcs_ps_fill', 'call_script omcs_swap :l9 :l20', 'assign :l99 0'),
            ('omcs_ps_set', 'store_div :l13 :l12 :l5', 'assign :l13 :l10'), ('omcs_ps_set', 'val_add :l17 1', 'assign :l99 0'), ('omcs_ps_set', 'assign :l13 1', 'assign :l99 0'), ('omcs_ps_set', 'val_sub :l17 1', 'assign :l99 0'), ('omcs_ps_plan', 'eq oso_ch_mfree 1', 'eq 0 1'), ('omcs_ps_plan', '!eq oso_suspended 0', 'eq 0 1')]
    for k, a, b in muts:
        assert a in B[k], (k, a)
        d = os.path.join(tmp, 'm'); P.BODIES[k] = [b if y == a else y for y in B[k]]; TC.fast(out, d, k); del P.BODIES[k]; caught = False
        try:
            army_tests(vmof(d)); caught = len(bad) > n0
        except (AssertionError, KeyError, IndexError, StopIteration, ValueError, RuntimeError, ZeroDivisionError, TypeError):
            caught = True
        del bad[n0:]; shutil.rmtree(d, ignore_errors=True)
        if not caught:
            print('  변이를 잡지 못함:', k, a); bad.append(f'변이 {k} {a}'); n0 += 1
    TO.zone_sweep(check, 'test_omcs_preset'); shutil.rmtree(tmp, ignore_errors=True); print('결과:', '통과' if not bad else f'실패 {len(bad)}건'); sys.exit(bool(bad))


if __name__ == '__main__':
    main()
