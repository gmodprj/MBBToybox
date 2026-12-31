"""OSO_23 순찰대·군대 프리셋 시험(oso_preset.py). 16단계 생성 결과를 test_oso.py의 해석기로 실행한다.

실행: py -I -X utf8 tools/wbmerge/test_oso_preset.py <15단계 출력(체인 출력의 base15)>

1. 저장소: 공용 파일(osopreset) 쓰기·읽기 왕복, 종류별 키, 이름(정한 이름·자동 이름·지우기), 이 빌드에 없는 병종 빼기.
2. 판정: 모집 범위(소속·지부 기사단의 기사·하사관, 원본 계열 레벨 10 이상, 귀족 신병), 줄 판정(주둔군·모집·일부·불가), 사용 불가, 치트.
3. 순찰대: 적용(기본 인원 복사·프리셋 표시·기록), 출동 가능 인원에 모집 몫, 모집 보충(자금·귀족 신병 한도·비용 무료), 손으로 고르면 표시 지움, 편성.
4. 화면: 목록(줄·카드·쪽·새로 만들기·복제·삭제), 구성(후보·더하기·인원·빼기·저장·이름), 고르기(적용 → 순찰대 화면), 순찰대 화면 버튼, 치트 후보·검색.
"""
import json
import os
import re
import shutil
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, '..', 'pctf'))
import test_oso as TO  # noqa: E402
import test_oso_orders as TT  # noqa: E402
import test_oso_sets as TS  # noqa: E402
import oso_patch as O  # noqa: E402
import oso_preset as PS  # noqa: E402
import phase0_audit as pa  # noqa: E402

fails = TT.fails
check = TT.check


class VMP(TS.VMS):
    def extra_cond(self, n, a, v):
        if n == 'str_contains':
            return self.strs.get(v(1), '').lower() in self.strs.get(v(0), '').lower()
        return super().extra_cond(n, a, v)


class Counted(list):
    """실행한 연산 수를 세는 연산 목록(최종 검수 OSX-C13 측정). 해석기가 연산을 하나 꺼낼 때마다 센다(짝 찾기 match는 세지 않는다)."""
    def __init__(self, ops, box):
        super().__init__(ops); self.raw = list(ops); self.box = box

    def __getitem__(self, i):
        self.box[0] += 1
        return self.raw[i]


class VMC(VMP):
    """연산 수를 세는 해석기: 모든 스크립트를 Counted로 바꾼다. count(이름, 인자...) = 그 호출 한 번이 실행한 연산 수(부른 스크립트 포함)."""
    def __init__(self, d):
        super().__init__(d); self.box = [0]
        self.scripts = {k: Counted(v, self.box) for k, v in self.scripts.items()}

    def match(self, ops, i):
        return super().match(getattr(ops, 'raw', ops), i)

    def count(self, name, *args):
        self.box[0] = 0; self.run(name, *args)
        return self.box[0]


def setup(vm, funds=10 ** 6, chapters=(), knight='trp_phoenix_knight'):
    T = TT.world(vm, knight=knight, funds=funds, chapters=chapters, command=3, barracks=3)
    vm.files = {}; vm.pnames = {}
    N = vm.N; sh, mp = N['p'].index(O.SH), N['p'].index('p_main_party')
    vm.members = {sh: {}, mp: {}}; vm.companions = {sh: 0, mp: 0}; vm.wounded = {}; vm.free = {mp: 1000}
    return T, sh, mp


def slots(vm, t, b, n=None):
    """(병종, 인원) 목록."""
    n = vm.tslots.get((t, b), 0) if n is None else n
    return [(vm.tslots.get((t, b + 1 + 2 * j), 0), vm.tslots.get((t, b + 2 + 2 * j), 0)) for j in range(n)]


def put(vm, t, b, rows):
    vm.tslots[(t, b)] = len(rows)
    for j, (x, c) in enumerate(rows):
        vm.tslots[(t, b + 1 + 2 * j)] = x; vm.tslots[(t, b + 2 + 2 * j)] = c


def wage(vm, t):
    vm.run('oso_troop_wage', t); return max(vm.regs[0], 1)


def lineage(vm, kn):
    vm.run('oso_lines', kn); T = vm.trp; n = vm.tslots.get((T[O.STORE], O.LINE_SLOT), 0)
    return [vm.tslots[(T[O.STORE], O.LINE_SLOT + 1 + k)] for k in range(2 * n)]


def vm_tests(out):
    vm = VMP(out); T = vm.trp; N = vm.N; E, P1, P2 = T[PS.E], T[PS.PT[1]], T[PS.PT[2]]
    pk, ps_, dk = T['trp_phoenix_knight'], T['trp_phoenix_squire'], T['trp_dragon_knight']
    other = T['trp_sarleon_footman'] if 'trp_sarleon_footman' in T else T['trp_rav_recruit']
    print('[1] 저장소')
    setup(vm); put(vm, P1, 0, [(pk, 10), (other, 5)]); vm.strs[PS.NS] = '정찰대'; vm.run('oso_ps_write', 1, 0, 1)
    f = vm.files.get('osopreset', {})
    check(f.get('magic') == PS.MAGIC and f.get('k1p0n') == 2 and (f.get('k1p0t0'), f.get('k1p0c0'), f.get('k1p0t1'), f.get('k1p0c1')) == (pk, 10, other, 5)
          and f.get('k1p0a0') == N['trp'][pk] and f.get('k1p0m') == '정찰대', f'파일 {f}')
    put(vm, P2, 3 * PS.PW, [(dk, 40)]); vm.run('oso_ps_write', 2, 3, 0)
    f = vm.files['osopreset']; check(f.get('k2p3n') == 1 and f.get('k1p0n') == 2 and 'k2p3m' not in f, '종류 2는 따로, 다른 자리는 그대로')
    for k in range(PS.NP * PS.PW):
        vm.tslots.pop((P1, k), None); vm.tslots.pop((P2, k), None)
    vm.run('oso_ps_load', 1); vm.run('oso_ps_load', 2)
    check(slots(vm, P1, 0) == [(pk, 10), (other, 5)] and slots(vm, P2, 3 * PS.PW) == [(dk, 40)] and vm.tslots.get((P1, PS.MISS)) == 0, '읽기 왕복')
    vm.run('oso_ps_name', 1, 0); check(vm.strs[1] == '정찰대' and vm.regs[0] == 1, '정한 이름')
    vm.run('oso_ps_name', 1, 4); check(vm.strs[1] == '프리셋 5' and vm.regs[0] == 0, f'자동 이름 {vm.strs[1]}')
    vm.files['osopreset']['k1p0a1'] = 'nobody'; vm.files['osopreset']['k1p0c0'] = 9999; vm.run('oso_ps_load', 1)
    check(slots(vm, P1, 0) == [(pk, PS.LIM[1])] and vm.tslots.get((P1, PS.MISS)) == 1, f'이름이 다른 병종은 빼고 인원은 한도로 {slots(vm, P1, 0)}')
    vm.run('oso_ps_write', 1, 0, 2); vm.run('oso_ps_name', 1, 0); check(vm.strs[1] == '프리셋 1', '이름 지우기')
    vm.files['osopreset']['magic'] = 1; vm.run('oso_ps_load', 1); check(vm.tslots.get((P1, 0)) == 0, '형식이 다른 파일은 비어 있음')

    print('[2] 판정')
    T, sh, mp = setup(vm, chapters=[('p_town_1', 'trp_player', 'trp_dragon_knight')])
    vm.run('oso_ps_prep'); kn = [vm.tslots[(E, PS.P_K + 1 + i)] for i in range(vm.tslots[(E, PS.P_K)])]
    check(kn == [pk, dk], f'기사단 목록 {kn}')
    price = lambda t: (vm.run('oso_ps_price', t), (vm.regs[0], vm.regs[1]))[1]  # noqa: E731
    mk, ms, pm = vm.g('oso_c_rc_knight'), vm.g('oso_c_rc_sergeant'), vm.g('oso_c_ps_mul')
    check(price(pk) == (wage(vm, pk) * mk, -1) and price(dk) == (wage(vm, dk) * mk, -1), '기사 = 주급 x 기사 배수')
    check(price(ps_) == (wage(vm, ps_) * ms, -1) and price(T['trp_dragon_drake'])[0] == wage(vm, T['trp_dragon_drake']) * ms, '하사관 = 주급 x 하사관 배수')
    lin = [t for t in lineage(vm, pk) + lineage(vm, dk) if not vm.flags.get(t, 0) & 16]
    hi = [t for t in lin if vm.level.get(t, 0) >= 10 and t not in (pk, dk, ps_)]; lo = [t for t in lin if vm.level.get(t, 0) < 10]
    check(hi and price(hi[0]) == (wage(vm, hi[0]) * pm, -1), f'원본 계열 레벨 10 이상 {hi[:3]}')
    check(not lo or price(lo[0])[0] == -1, '원본 계열 레벨 10 미만은 모집 불가')
    vm.run('oso_validate', 0); vm.run('oso_nb_troop', vm.regs[1]); nb = vm.regs[0]; vm.s('oso_nb_pool', 7); vm.run('oso_ps_prep')
    check(nb == T['trp_empire_nobleman'] and nb in lin and price(nb) == (wage(vm, nb) * pm, -1), f'원본 계열에 든 귀족은 원본 계열 값(A150) {price(nb)}')
    far = next(t for t in range(1, len(N['trp'])) if t not in lin + [pk, dk, ps_, nb, T['trp_dragon_drake']] and not vm.flags.get(t, 0) & 16 and vm.level.get(t, 0) >= 1)
    check(price(far)[0] == -1, '범위 밖 병종은 모집 불가'); check(price(T['trp_player'])[0] == -1, '영웅은 불가')
    vm.s('oso_ch_preset', 1); check(price(far)[0] == wage(vm, far) * pm, '치트: 모든 일반 병종 모집'); vm.s('oso_ch_preset', 0)
    vm.s('oso_off', 1); vm.run('oso_ps_prep'); check(price(pk)[0] == -1, '성채를 못 쓰면 모집 불가'); vm.s('oso_off', 0); vm.run('oso_ps_prep')
    # 줄 판정: pk 10(주둔군 0, 모집) / far 5(주둔군 3, 모집 불가 → 일부) / ps_ 4(주둔군 9, 충분)
    put(vm, P1, 0, [(pk, 10), (far, 5), (ps_, 4)]); vm.members[sh] = {far: 3, ps_: 9}; vm.companions[sh] = 12
    vm.run('oso_ps_check', 1, 0); r = (vm.regs[0], vm.regs[1], vm.regs[2], vm.regs[3])
    code = [vm.tslots[(E, PS.SRC + j)] for j in range(3)]
    check(r == (1, 19, 10 * wage(vm, pk) * mk, 3) and code == [2, 3, 1], f'판정 {r} {code}')
    vm.members[sh] = {ps_: 9}; vm.run('oso_ps_check', 1, 0); check(vm.regs[0] == 0 and vm.tslots[(E, PS.SRC + 1)] == 0, '주둔군에도 없고 모집도 안 되면 사용 불가')
    vm.s('oso_ch_preset', 1); vm.run('oso_ps_prep'); vm.run('oso_ps_check', 1, 0); check(vm.regs[0] == 1, '치트: 사용 불가 없음'); vm.s('oso_ch_preset', 0)
    vm.run('oso_ps_check', 1, 7); check(vm.regs[0] == 0 and vm.regs[3] == 0, '빈 자리는 사용 불가')
    # 최종 검수 OSX-C07: 카드의 예상 비용은 실제 모집과 같은 판정. 순찰대(종류 1)는 치트 '비용 무료', 군대(종류 2)는 치트 '비용, 유지비 면제'가 켜져 있으면 0
    put(vm, P1, 0, [(pk, 10), (ps_, 4)]); put(vm, P2, 0, [(pk, 10), (ps_, 4)]); vm.members[sh] = {ps_: 1}; vm.companions[sh] = 1; vm.run('oso_ps_prep')
    cost = lambda kind: (vm.run('oso_ps_check', kind, 0), vm.regs[2])[1]  # noqa: E731
    c0 = 10 * wage(vm, pk) * mk + 3 * wage(vm, ps_) * ms
    check(cost(1) == c0 and cost(2) == c0 and c0 > 0, f'OSX-C07: 치트를 끈 상태의 카드 비용 {cost(1)} {cost(2)} != {c0}')
    vm.s('oso_ch_free', 1); check((cost(1), cost(2)) == (0, c0), f'OSX-C07: 비용 무료 치트면 순찰대 카드 비용 0(군대 카드는 그대로) {(cost(1), cost(2))}')
    check(vm.regs[0] == 1 and [vm.tslots[(E, PS.SRC + j)] for j in range(2)] == [2, 2], 'OSX-C07: 치트가 줄 판정을 바꾸면 안 된다')
    vm.s('oso_ch_free', 0); vm.s('oso_ch_mfree', 1); check((cost(1), cost(2)) == (c0, 0), f'OSX-C07: 비용, 유지비 면제 치트면 군대 카드 비용 0(순찰대 카드는 그대로) {(cost(1), cost(2))}')
    vm.s('oso_ch_mfree', 0); check((cost(1), cost(2)) == (c0, c0), 'OSX-C07: 치트를 끄면 원래 값')
    # 최종 검수 OSX-C04: trp_oso_store_8의 슬롯 구간이 겹치지 않는다. 후보가 1,500개(CMAX)여도 모집 범위 칸(3000~)이 덮이지 않는다
    chk = getattr(PS, 'check_slot_ranges', None); check(chk is not None, 'OSX-C04: 슬롯 구간 겹침 검사(oso_preset.check_slot_ranges)가 없다')
    if chk is not None:
        try:
            chk(); ok_now = True
        except O.PortError as e:
            ok_now = False; print('   ', e)
        check(ok_now, 'OSX-C04: 지금 슬롯 구간에서 겹침 검사가 멈춘다')
        keep_ccnt = PS.CCNT; PS.CCNT = 2601
        try:
            chk(); stopped = False
        except O.PortError:
            stopped = True
        finally:
            PS.CCNT = keep_ccnt
        check(stopped, 'OSX-C04: 후보 인원 칸이 모집 범위 칸과 겹치는 배치(CCNT 2601)에서 멈추지 않는다')
    T, sh, mp = setup(vm, chapters=[('p_town_1', 'trp_player', 'trp_dragon_knight')]); vm.run('oso_ps_prep')
    zone = lambda: {k: vm.tslots.get((E, k), 0) for k in range(PS.P_OK, PS.P_L + 1 + PS.P_LMAX)}  # noqa: E731
    z0 = zone(); p0 = price(pk); fake = list(range(50000, 50000 + PS.CMAX + 40))        # 가짜 병종 1,540종(레벨 0, 영웅 아님)을 내 부대에
    check(z0[PS.P_OK] == 1 and z0[PS.P_K] == 2 and z0[PS.P_L] > 0 and p0[0] > 0, f'OSX-C04: 모집 범위 준비 {z0[PS.P_OK]} {z0[PS.P_K]} {z0[PS.P_L]}')
    vm.members[mp] = {t: 3 for t in fake}; vm.companions[mp] = 3 * len(fake); vm.run('oso_ps_cands')
    check(vm.tslots[(E, PS.CN)] == PS.CMAX, f'OSX-C04: 후보 수 {vm.tslots[(E, PS.CN)]}')
    check(sorted(vm.tslots[(E, PS.CAND + i)] for i in range(PS.CMAX)) == fake[:PS.CMAX] and all(vm.tslots[(E, PS.CCNT + i)] == 3 for i in range(PS.CMAX)), 'OSX-C04: 후보 1,500개의 병종·인원 칸')
    check(zone() == z0 and price(pk) == p0, f'OSX-C04: 후보 1,500개가 모집 범위 칸을 덮었다({sorted(k for k in z0 if zone()[k] != z0[k])[:6]}...)')
    vm.members[mp] = {}; vm.companions[mp] = 0
    print('[2b] 원본 계열 밖 귀족(매 기사단의 파이어즈베인 귀족, A150)')
    T, sh, mp = setup(vm, funds=10 ** 6, knight='trp_falcon_knight'); vm.run('oso_validate', 0); vm.run('oso_nb_troop', vm.regs[1]); nb = vm.regs[0]
    check(nb == T['trp_fierd_noblewoman'], f'매 기사단 귀족 {nb}')
    vm.s('oso_nb_pool', 7); vm.run('oso_ps_prep'); check(price(nb) == (vm.g('oso_c_nb_price'), 7), f'귀족 신병 {price(nb)}')
    put(vm, P1, 0, [(nb, 10)]); vm.s('oso_nb_pool', 3); vm.run('oso_ps_prep'); vm.run('oso_ps_check', 1, 0)
    check(vm.regs[2] == 3 * vm.g('oso_c_nb_price'), '귀족 신병 비용은 남은 인원까지')
    put(vm, P1, 0, [(nb, 8)]); vm.run('oso_ps_apply_op', 1, 0); vm.s('oso_nb_pool', 3); vm.s('oso_funds', 10 ** 6)
    q2 = 1501; vm.parties[q2] = dict(pt=-1, slots={}, pris={}); vm.members[q2] = {}; vm.companions[q2] = 0
    vm.run('oso_ps_opfill', 1, q2); check(vm.members[q2] == {nb: 3} and vm.g('oso_nb_pool') == 0, f'귀족 신병은 남은 인원까지 {vm.members[q2]}')

    print('[3] 순찰대')
    T, sh, mp = setup(vm, funds=10 ** 6); b, rb = O.OP_BASE, O.RS_BASE
    OPS = T[O.OPS]; put(vm, P1, 2 * PS.PW, [(pk, 10), (ps_, 5)]); vm.members[sh] = {ps_: 5}; vm.companions[sh] = 5
    vm.run('oso_ps_apply_op', 3, 2); b3, r3 = b + 3 * O.OP_W, rb + 3 * O.RS_W
    check(slots(vm, OPS, r3) == [(pk, 10), (ps_, 5)] and vm.tslots.get((OPS, b3 + O.F_SIZE)) == 15 and vm.tslots.get((OPS, b3 + O.F_PRESET)) == 1, '적용 = 기본 인원 복사')
    check(any('기사단 순찰대 4에 프리셋을 적용' in m for m in vm.msgs), '적용 알림')
    vm.run('oso_op_avail', 3); check(vm.regs[0] == 15, f'출동 가능 = 주둔군 5 + 모집 10 {vm.regs[0]}')
    vm.s('oso_funds', wage(vm, pk) * mk * 4 + 1); vm.run('oso_op_avail', 3); check(vm.regs[0] == 9, f'모집 몫은 자금 한도 {vm.regs[0]}')
    q = 1500; vm.parties[q] = dict(pt=-1, slots={}, pris={}); vm.members[q] = {ps_: 5}; vm.companions[q] = 5
    f0 = vm.g('oso_funds'); vm.run('oso_ps_opfill', 3, q)
    check(vm.members[q] == {ps_: 5, pk: 4} and vm.g('oso_funds') == f0 - 4 * wage(vm, pk) * mk and vm.g('oso_wk_out') == 4 * wage(vm, pk) * mk, f'보충 모집(자금 한도) {vm.members[q]}')
    check(any('모자란 인원 4명을 모집' in m for m in vm.msgs), '모집 알림')
    vm.s('oso_ch_free', 1); vm.s('oso_funds', 0); vm.run('oso_ps_opfill', 3, q); check(vm.members[q][pk] == 10 and vm.g('oso_funds') == 0, '비용 무료 치트'); vm.s('oso_ch_free', 0)
    vm.tslots[(OPS, b3 + O.F_PRESET)] = 0; vm.run('oso_ps_opfill', 3, q); vm.run('oso_op_avail', 3); check(vm.regs[0] == 5, '손으로 고른 순찰대는 모집하지 않음')
    vm.tslots[(OPS, b3 + O.F_PRESET)] = 1; vm.run('oso_op_save', 3, q); check(vm.tslots[(OPS, b3 + O.F_PRESET)] == 0, '인원 선택으로 고치면 프리셋 표시 지움')
    # 편성: 주둔군 5 + 모집 10
    T, sh, mp = setup(vm, funds=10 ** 6); TO.world(vm, pk); vm.files = {}
    vm.s('oso_version', O.VERSION); vm.s('oso_funds', 10 ** 6); vm.s('oso_lv_command', 3); vm.s('oso_lv_barracks', 3)
    vm.members = {sh: {ps_: 5}, mp: {}}; vm.companions = {sh: 5, mp: 0}; vm.wounded = {}
    put(vm, P1, 0, [(pk, 10), (ps_, 5)]); vm.run('oso_op_defaults', 0); vm.run('oso_ps_apply_op', 0, 0); vm.run('oso_op_form', 0)
    q = vm.tslots.get((OPS, b + O.F_PARTY), 0)
    check(q > 0 and vm.members.get(q) == {ps_: 5, pk: 10} and not vm.members[sh].get(ps_), f'편성: 주둔군 + 모집 {vm.members.get(q)}')
    # 최종 검수 OSO-C01: 보충 복귀한 프리셋 순찰대도 주둔군 몫(기사 3 + 하사관 2) + 모집 몫(기사 7 + 하사관 3)으로 다시 나간다
    vm.members[q] = {pk: 3}; vm.companions[q] = 3; vm.members[sh] = {ps_: 2}; vm.companions[sh] = 2; vm.wounded = {}
    vm.tslots[(OPS, b + O.F_STATE)] = O.ST_REFILL; f0 = vm.g('oso_funds'); w0 = vm.g('oso_wk_out'); vm.msgs = []; vm.removed = []
    vm.run('oso_op_home', 0)
    check(vm.tslots.get((OPS, b + O.F_PARTY)) == q and vm.tslots.get((OPS, b + O.F_STATE)) == O.ST_ACTIVE and not vm.removed, 'OSO-C01: 보충 복귀 뒤 다시 임무 중이 아님')
    check(vm.members.get(q) == {pk: 10, ps_: 5}, f'OSO-C01: 보충 복귀 재편성이 프리셋 모집을 하지 않음 {vm.members.get(q)}')
    paid = f0 - vm.g('oso_funds')
    check(paid > 0 and vm.g('oso_wk_out') - w0 == paid, f'OSO-C01: 모집 비용 {paid}')
    check(any('모자란 인원 10명을 모집' in m for m in vm.msgs) and any('15명' in m for m in vm.msgs if '모집' not in m), f'OSO-C01: 보충 알림 {vm.msgs}')


def measure(out):
    """최종 검수 OSX-C13: oso_op_avail 한 번의 연산 수를 잰다(고치지 않고 재기만 한다. 판정하지 않고 값만 적는다).
    연산 수 = 해석기가 꺼내 실행한 연산의 수(부른 스크립트 포함, try 블록의 짝 찾기는 세지 않음). 주둔군은 기사 40 + 하사관 60.
    (가) 기본 상태: 치트 꺼짐, 프리셋을 쓰지 않는 순찰대. 기본 인원이 비어 있을 때와 손으로 고른 병종 2종·20종일 때.
    (참고) 프리셋 순찰대 10개, 치트 꺼짐.
    (나) 프리셋 순찰대 10개 + 치트 '모든 기사단 모집'. 순찰대 화면이 칸마다 한 번씩 부르므로 10번의 합도 적는다."""
    print('[5] OSX-C13 측정: oso_op_avail 한 번의 연산 수')
    vm = VMC(out); T = vm.trp; P1 = T[PS.PT[1]]; OPS = T[O.OPS]; pk, ps_ = T['trp_phoenix_knight'], T['trp_phoenix_squire']

    def base():
        T_, sh, mp = setup(vm); vm.members[sh] = {pk: 40, ps_: 60}; vm.companions[sh] = 100
    base(); lin = [t for t in lineage(vm, pk) if not vm.flags.get(t, 0) & 16 and vm.level.get(t, 0) >= 10 and t not in (pk, ps_)]
    more = [t for t in range(1, len(vm.N['trp'])) if not vm.flags.get(t, 0) & 16 and vm.level.get(t, 0) >= 1 and t not in lin + [pk, ps_] and not vm.N['trp'][t].startswith('trp_oso_')]
    two = [(pk, 10), (ps_, 5)]; twenty = (two + [(t, 5) for t in lin + more])[:PS.NR]
    out_ = []

    def run(label, rows, preset, allord):
        base(); vm.s('oso_ch_allord', allord)
        if rows:
            put(vm, P1, 0, rows)
            for k in range(O.OP_MAX):
                vm.run('oso_ps_apply_op', k, 0); vm.tslots[(OPS, O.OP_BASE + k * O.OP_W + O.F_PRESET)] = preset
        one = vm.count('oso_op_avail', 0); ten = sum(vm.count('oso_op_avail', k) for k in range(O.OP_MAX))
        out_.append((label, len(rows), one, ten)); print(f'  {label}, 병종 {len(rows)}종: 한 번 {one}, 순찰대 {O.OP_MAX}개 합 {ten}')
    run('(가) 기본 상태: 치트 꺼짐, 프리셋 아님, 기본 인원 없음', [], 0, 0)
    run('(가) 기본 상태: 치트 꺼짐, 프리셋 아님(손으로 고른 기본 인원)', two, 0, 0)
    run('(가) 기본 상태: 치트 꺼짐, 프리셋 아님(손으로 고른 기본 인원)', twenty, 0, 0)
    run('(참고) 프리셋 순찰대 10개, 치트 꺼짐', two, 1, 0)
    run('(참고) 프리셋 순찰대 10개, 치트 꺼짐', twenty, 1, 0)
    run('(나) 프리셋 순찰대 10개 + 치트 모든 기사단 모집', two, 1, 1)
    run('(나) 프리셋 순찰대 10개 + 치트 모든 기사단 모집', twenty, 1, 1)
    return out_


def screen_tests(out):
    print('[4] 화면')
    vm = VMP(out); T = vm.trp; E, P1 = T[PS.E], T[PS.PT[1]]
    PR = {}
    for f, w, ops in pa.walk(out):
        if f == 'presentations':
            PR.setdefault(w, []).append(ops)
    L, ED = PR[PS.PRESETS], PR[PS.PEDIT]
    T, sh, mp = setup(vm); pk, ps_ = T['trp_phoenix_knight'], T['trp_phoenix_squire']
    vm.members = {sh: {ps_: 30}, mp: {pk: 4}}; vm.companions = {sh: 30, mp: 4}

    def load(ops):
        vm.overlays.clear(); vm.ovpos.clear(); vm.ovsize.clear(); vm.ovflag.clear(); vm.ovcol.clear(); vm.next_ov = 0; vm.fpm = 1000; vm.ops(ops[0])
        return [o[1] for o in vm.overlays.values() if o[1]]
    ov = lambda k: vm.tslots[(E, k)]  # noqa: E731
    put(vm, P1, 0, [(pk, 10), (ps_, 5)]); vm.strs[PS.NS] = '정찰대'; vm.run('oso_ps_write', 1, 0, 1)
    vm.opened = []; vm.run('oso_ps_open', 1, 0, 0); check(vm.opened == [PS.PRESETS], '관리 화면 열기')
    tx = load(L); check(TO.title_icon(vm) == ['preset'], f'DSN-34 프리셋 화면의 제목 아이콘 = 본부 프리셋 버튼의 아이콘 {TO.title_icon(vm)}')
    for w in ('기사단 순찰대 프리셋', '1. 정찰대 (15명)', '2. (빈 자리)', '1/2쪽', '새로 만들기', '구성', '복제', '삭제', '본부로', '왼쪽 목록에서 프리셋을 고르십시오.'):
        check(w in tx, f'목록 문구 없음: {w} {tx[:12]}')
    check(not TO.overlaps(vm), f'목록 겹침 {TO.overlaps(vm)}'); check(all(TO.text_width(t) < 900 for t in tx), '목록 글자 폭')
    vm.ops(L[2], ov(0)); check(vm.tslots[(E, PS.SEL)] == 0, '줄 고르기'); tx = load(L)
    for w in ('{!}정찰대', '총 15명, 병종 2종', '사용 가능', 'trp_phoenix_knight 10명', 'trp_phoenix_squire 5명'):
        check(w in tx, f'카드 문구 없음: {w}')
    col = {o[1]: vm.ovcol.get(k) for k, o in vm.overlays.items()}
    check(col.get('trp_phoenix_squire 5명') == O.GREEN and col.get('trp_phoenix_knight 10명') is None, f'줄 색 {col.get("trp_phoenix_squire 5명")}')
    check(not TO.overlaps(vm), f'카드 겹침 {TO.overlaps(vm)}')
    vm.ops(L[2], ov(21)); check(vm.tslots[(E, PS.PAGE)] == 1, '다음 쪽'); tx = load(L); check('11. (빈 자리)' in tx and '2/2쪽' in tx, '둘째 쪽')
    check(vm.tslots[(E, PS.SEL)] == -1, '쪽 이동 후 이전 선택 해제')
    vm.ops(L[2], ov(20))
    load(L); vm.ops(L[2], ov(0))
    # F04 상세가 그려진 뒤 내부 선택이 바뀌어도 화면 밖 항목을 편집하지 않는다.
    load(L); vm.opened = []
    vm.tslots[(E, PS.PAGE)] = 1
    vm.ops(L[2], ov(22))
    check(PS.PEDIT not in vm.opened, 'F04 다른 쪽의 선택으로 편집 금지')
    vm.tslots[(E, PS.PAGE)] = 0
    vm.tslots[(E, PS.SEL)] = 0
    # 복제·삭제
    load(L); vm.ops(L[2], ov(25)); check(slots(vm, P1, PS.PW) == [(pk, 10), (ps_, 5)] and vm.tslots[(E, PS.SEL)] == 1, '복제 = 첫 빈 자리')
    vm.run('oso_ps_name', 1, 1); check(vm.strs[1] == '정찰대', '복제는 이름도')
    load(L); vm.ops(L[2], ov(26)); check(vm.g('oso_confirm') == PS.CF_DEL, '삭제 확인'); tx = load(L); check('정찰대 프리셋을 지웁니다.' in tx, f'삭제 패널 {tx}')
    vm.tslots[(E, PS.SEL)] = 0
    vm.ops(L[2], ov(O.CONFIRM_SLOTS[0]))
    check(slots(vm, P1, 0) and slots(vm, P1, PS.PW), 'F04 확인창 대상 변경 시 양쪽 모두 보존')
    vm.tslots[(E, PS.SEL)] = 1
    load(L); vm.ops(L[2], ov(26)); load(L)
    vm.ops(L[2], ov(O.CONFIRM_SLOTS[0])); check(vm.tslots[(P1, PS.PW)] == 0 and vm.files['osopreset']['k1p1n'] == 0 and vm.g('oso_confirm') == 0, '삭제')
    # 새로 만들기 → 구성
    vm.opened = []; load(L); vm.ops(L[2], ov(23)); check(vm.opened[-1:] == [PS.PEDIT] and vm.tslots[(E, PS.EIDX)] == 1 and vm.tslots[(E, PS.COMP)] == 0, '새로 만들기 → 구성 화면')
    cands = [vm.tslots[(E, PS.CAND + i)] for i in range(vm.tslots[(E, PS.CN)])]
    check(sorted(cands) == sorted([pk, ps_]) and vm.level.get(cands[0], 0) >= vm.level.get(cands[1], 0), f'후보 = 내 부대 + 주둔군(레벨 순) {cands}')
    tx = load(ED)
    for w in ('기사단 순찰대 프리셋 구성', '이름:', '후보: 내 부대와 주둔군의 병종', '구성 0/20종', '총 0/500명', '병종을 하나 이상 넣으십시오.', '저장', '취소'):
        check(w in tx, f'구성 문구 없음: {w} {tx}')
    check(not TO.overlaps(vm), f'구성 겹침 {TO.overlaps(vm)}'); check(all(TO.text_width(t) < 900 for t in tx), '구성 글자 폭')
    i_pk = cands.index(pk); vm.ops(ED[2], ov(2 + i_pk)); vm.ops(ED[2], ov(2 + i_pk)); check(slots(vm, E, PS.COMP) == [(pk, 2)], '후보를 누르면 1명씩')
    load(ED); vm.ops(ED[2], ov(14), 900); check(slots(vm, E, PS.COMP) == [(pk, 500)], '인원은 종류 한도로')
    load(ED); vm.ops(ED[2], ov(14), 7); vm.ops(ED[2], ov(2 + cands.index(ps_))); tx = load(ED)
    check('총 8/500명' in tx and '구성 2/20종' in tx and '사용 가능' in tx and not TO.overlaps(vm), f'구성 화면 {tx}')
    vm.ops(ED[2], ov(24 + 1)); check(slots(vm, E, PS.COMP) == [(pk, 7)], '빼기')
    load(ED); vm.ops(ED[2], ov(0), '돌격대'); vm.opened = []; load(ED); vm.ops(ED[2], ov(36))
    check(slots(vm, P1, PS.PW) == [(pk, 7)] and vm.files['osopreset'].get('k1p1m') == '돌격대' and vm.opened[-1:] == [PS.PRESETS] and vm.tslots[(E, PS.SEL)] == 1, '저장')
    load(L); vm.ops(L[2], ov(22)); tx = load(ED); check(vm.pnames.get(E) == '돌격대' and '돌격대' in tx, '구성 화면에 이름')
    load(ED); vm.ops(ED[2], ov(0), ''); vm.ops(ED[2], ov(36)); vm.run('oso_ps_name', 1, 1); check(vm.strs[1] == '프리셋 2', '이름을 비우면 자동 이름')
    load(L); vm.ops(L[2], ov(22)); load(ED); vm.ops(ED[2], ov(24)); vm.opened = []; vm.ops(ED[2], ov(36)); check(vm.opened == [] and vm.tslots[(P1, PS.PW)] == 1, '빈 구성은 저장 안 함')
    vm.ops(ED[2], ov(37)); check(vm.opened[-1:] == [PS.PRESETS], '취소')
    # 고르기 → 적용
    vm.run('oso_ps_open', 1, 1, 2); tx = load(L); check('기사단 순찰대 3에 적용할 프리셋을 고릅니다.' in tx and '적용' in tx and '새로 만들기' not in tx, '고르기 화면')
    vm.ops(L[2], ov(0)); load(L); vm.opened = []; vm.ops(L[2], ov(27))
    check(vm.opened[-1:] == [O.OPATROL] and slots(vm, T[O.OPS], O.RS_BASE + 2 * O.RS_W) == [(pk, 10), (ps_, 5)], f'적용 → 순찰대 화면 {vm.opened}')
    put(vm, P1, 0, [(T['trp_player'], 3)]); load(L); vm.opened = []; vm.ops(L[2], ov(27)); check(vm.opened == [] and any('쓸 수 없습니다' in m for m in vm.msgs), '사용 불가는 적용 안 함')
    # 수정 지시서 3 DSN-32: 쓸 수 없는 프리셋 줄은 빈 자리 줄과 같은 흐린 색(고른 줄만 고른 색). '사용 불가' 표기는 그대로
    sel_ = vm.tslots[(E, PS.SEL)]; vm.tslots[(E, PS.SEL)] = 5; tx = load(L); col = {o[1]: vm.ovcol.get(k) for k, o in vm.overlays.items()}
    bad_ = [t for t in tx if re.fullmatch(r'\d+\. .* \(사용 불가\)', t)]; emp_ = [t for t in tx if re.fullmatch(r'\d+\. \(빈 자리\)', t) and not t.startswith('6.')]
    check(bad_ and emp_ and all(col[t] == TO.slot_ink(L[0]) for t in bad_ + emp_), f'DSN-32 쓸 수 없는 줄과 빈 자리 줄의 색 {[(t, col[t]) for t in bad_ + emp_[:2]]}')
    vm.tslots[(E, PS.SEL)] = 0; load(L); col = {o[1]: vm.ovcol.get(k) for k, o in vm.overlays.items()}; check(bad_ and all(col[t] == TO.selected_ink(L[0]) for t in bad_ if t.startswith('1.')), f'DSN-32 고른 줄은 고른 색 {[(t, col[t]) for t in bad_]}')
    vm.tslots[(E, PS.SEL)] = sel_; load(L)
    vm.ops(L[2], ov(24)); check(vm.opened[-1:] == [O.OPATROL], '고르기 뒤로 = 순찰대 화면')
    vm.run('oso_ps_open', 1, 0, 0); load(L); vm.ops(L[2], ov(24)); check(vm.opened[-1:] == [O.HQ], '관리 뒤로 = 본부')
    # 순찰대 화면 버튼
    Q = PR[O.OPATROL]; vm.tslots[(T[O.STORE], O.OP_SEL_SLOT)] = 4; tx = load(Q); check('프리셋' in tx and not TO.overlaps(vm), f'순찰대 화면 프리셋 버튼 {TO.overlaps(vm)}')
    vm.opened = []; vm.ops(Q[2], vm.tslots[(T[O.STORE], O.UI_SLOT + O.OP_UI + O.OP_TILE + O.OP_MAX)])
    check(vm.opened == [PS.PRESETS] and (vm.tslots[(E, PS.MODE)], vm.tslots[(E, PS.TGT)]) == (1, 4), '순찰대 화면 → 고르기')
    # 치트: 후보는 모든 일반 병종, 이름 검색
    vm.s('oso_ch_preset', 1); vm.run('oso_ps_edit', 1, 5); n_all = vm.tslots[(E, PS.CN)]
    check(n_all > 100 and all(not vm.flags.get(vm.tslots[(E, PS.CAND + i)], 0) & 16 for i in range(n_all)), f'치트 후보 {n_all}')
    tx = load(ED); check('후보: 모든 병종 (이름 검색)' in tx and not TO.overlaps(vm), f'치트 구성 화면 {TO.overlaps(vm)}')
    vm.ops(ED[2], ov(1), 'phoenix'); c2 = [vm.N['trp'][vm.tslots[(E, PS.CAND + i)]] for i in range(vm.tslots[(E, PS.CN)])]
    check(c2 and all('phoenix' in c for c in c2) and vm.tslots[(E, PS.SRCH)] == 1, f'이름 검색 {c2[:4]}')
    vm.s('oso_ch_preset', 0)

    # 최종 검수 수정 지시서 3 DSN-01: 목록·구성 x 순찰대·군대 프리셋 네 경우 모두 알림 구역(x 20~360, y 85~190) 밖. 쪽 줄은 왼쪽 목록 위 머리줄(y 606)
    def zone(what):
        h = TO.zone_hits(vm); check(not h, f'{what}: 알림 구역 침범 {h[:3]}'); x_ = TO.overlaps(vm); check(not x_, f'{what}: 겹침 {x_[:3]}')
    pos = lambda t: [vm.ovpos[k] for k, o_ in vm.overlays.items() if o_[1] == t]  # noqa: E731
    PY = 608      # 수정 지시서 7 DSN-48: 쪽 줄을 2 올렸다(앞 606). 버튼 아래 끝(PY - 5)과 목록 판 위 끝(598) 사이 5
    tb = lambda x_: (x_ + 96 // 2, PY + 13 - O.TB_H // 2)  # noqa: E731  작은 버튼(tbutton x, y = 왼쪽 끝, 글자 줄)의 오버레이 자리
    bad48, bad49 = [], []

    def page_gap(what):
        """DSN-48: 왼쪽 목록 위 쪽 버튼(이전·다음)의 아래 끝과 목록 판 위 끝 사이 5 이상, 버튼 위 끝과 그 위의 글·입력칸 사이는 올리기 전과 같은 2 이상."""
        bx = TO.boxes(vm); pb = [b for b in bx if b[0] in ('이전', '다음') and b[2] <= 440]; well = [b for b in TO.mesh_boxes(vm) if b[0].startswith('목록 바탕') and b[2] <= 440]
        up = [b for b in bx if b not in pb and any(b[3] > p[3] + 10 and b[1] < p[2] and p[1] < b[2] for p in pb)]
        g1 = min(b[3] for b in pb) - max(b[4] for b in well) if pb and well else None; g2 = min((b[3] for b in up), default=999) - max((p[4] for p in pb), default=0)
        if g1 is None or g1 < 5 or g2 < 2:
            bad48.append((what, g1, g2, [(b[0], b[3], b[4]) for b in pb], [(b[0], b[3]) for b in up][:2]))
    for kind in (1, 2):
        for mode in (0, 1):
            vm.run('oso_ps_open', kind, mode, 0)
            for pg in (0, 1):
                vm.tslots[(E, PS.PAGE)] = pg; tx = load(L); zone(f'DSN-01 목록 종류 {kind} 모드 {mode} {pg + 1}쪽')
                check(pos(f'{pg + 1}/2쪽') == [(237, PY)] and pos('이전' if pg else '다음') == [tb(60 if pg else 319)], f'DSN-01 목록 쪽 줄 자리 {kind} {mode} {pg}: {tx[:8]}')
                page_gap(f'목록 종류 {kind} 모드 {mode} {pg + 1}쪽')
        vm.s('oso_ch_preset', 1); vm.run('oso_ps_edit', kind, 7)      # 치트 후보(모든 병종)라 왼쪽 쪽 줄에 이전·다음이 함께 보인다
        put(vm, E, PS.COMP, [(pk + i, 3) for i in range(PS.NR)])       # 구성 20종: 오른쪽도 2쪽
        for cp, rp in ((0, 0), (1, 0), (1, 1)):
            vm.tslots[(E, PS.CPAGE)] = cp; vm.tslots[(E, PS.RPAGE)] = rp; tx = load(ED); zone(f'DSN-01 구성 종류 {kind} 후보 {cp + 1}쪽 구성 {rp + 1}쪽')
            tot = [vm.ovpos[k] for k, o_ in vm.overlays.items() if o_[1] and str(o_[1]).startswith('총 ')]
            check((pos('이전').count(tb(60)), pos('다음').count(tb(319))) == (int(cp > 0), 1) and tot == [(640, 604)], f'DSN-01 구성 쪽 줄·총 인원 자리 {kind} {cp} {rp}: {pos("이전")} {pos("다음")} {tot}')
            page_gap(f'구성 종류 {kind} 후보 {cp + 1}쪽 구성 {rp + 1}쪽')
            # 수정 지시서 7 DSN-49: 구성 머리 줄의 두 글(구성 n/20종, 총 n/m명)은 같은 크기. 오른쪽 쪽 표시는 구성 상자(456~950)의 가로 가운데(차이 2 이하), 이전·다음은 그 좌우 같은 거리
            card_ = [b for b in TO.mesh_boxes(vm) if b[0].startswith('판 (456, 136, ')]; cx = (card_[0][1] + card_[0][2]) / 2 if card_ else None
            sz_ = {t_[:1]: vm.ovsize.get(k) for k, (kd, t_, _) in vm.overlays.items() if kd == 'create_text_overlay' and t_ and re.fullmatch(r'구성 \d+/\d+종|총 \d+/\d+명', t_)}
            rpg = [vm.ovpos[k][0] for k, (kd, t_, _) in vm.overlays.items() if kd == 'create_text_overlay' and t_ and re.fullmatch(r'\d+/\d+쪽', t_) and vm.ovpos[k][0] > 456 and vm.ovflag[k] & O.TF_CENTER]
            rb_ = {b[0]: (b[1] + b[2]) / 2 for b in TO.boxes(vm) if b[0] in ('이전', '다음') and b[1] >= 456}
            if not (len(sz_) == 2 and len(set(sz_.values())) == 1 and cx is not None and len(rpg) == 1 and abs(rpg[0] - cx) <= 2 and rb_
                    and all(abs(abs(x_ - cx) - 122) <= 2 and (x_ < cx) == (t_ == '이전') for t_, x_ in rb_.items())):
                bad49.append((kind, cp, rp, sz_, rpg, rb_, cx))
        vm.s('oso_ch_preset', 0)
    check(not bad48, f'DSN-48 쪽 버튼과 목록 판 사이 5 이상, 위의 글과 2 이상: 어긋난 상태 {len(bad48)}개 {bad48[:2]}')
    check(not bad49, f'DSN-49 구성 머리 줄의 글 크기, 오른쪽 쪽 줄의 가운데: 어긋난 상태 {len(bad49)}개 {bad49[:1]}')
    # DSN-10 구성 화면: 오른쪽 구성 상자(456, 136, 494 x 438 → 위 경계 574) 첫 줄의 빼기 버튼·숫자 상자가 위 경계에서 6 이상, 마지막 줄은 상자 안이고 쪽 줄(y 150) 위
    for kind in (1, 2):
        vm.run('oso_ps_edit', kind, 7); put(vm, E, PS.COMP, [(pk + i, 3) for i in range(PS.NR)]); vm.tslots[(E, PS.RPAGE)] = 0; load(ED); bx = TO.boxes(vm)
        rows_ = [b for b in bx if b[0] == '빼기' or (b[0].startswith('숫자 상자') and b[1] >= 456)]; pg_top = max(b[4] for b in bx if b[0] in ('이전', '다음') and b[1] >= 456)
        check(len(rows_) == 2 * PS.ROWS and 574 - max(b[4] for b in rows_) >= 6 and min(b[3] for b in rows_) >= max(136 + 6, pg_top), f'DSN-10 구성 줄 위 끝 {max(b[4] for b in rows_)}, 아래 끝 {min(b[3] for b in rows_)}, 쪽 줄 위 끝 {pg_top} (종류 {kind})')
    # DSN-14 관리 모드 하단 바(버튼 5개·아이콘 4개): 아이콘은 자기 버튼 왼쪽 7, 앞 버튼과 16 이상. 버튼 사이 간격은 서로 같다(오차 4). 글자가 줄지 않는다(여백 10 이상)
    for kind in (1, 2):
        vm.run('oso_ps_open', kind, 0, 0); vm.tslots[(E, PS.PAGE)] = 0; load(L); fb = TO.game_buttons(vm, 24); ic = sorted((b for b in TO.mesh_boxes(vm) if b[0].startswith('아이콘 ') and b[4] < 74), key=lambda b: b[1])
        gaps = [round(q[1] - p[2], 1) for p, q in zip(fb, fb[1:])]; own = [round(min(b[1] for b in fb if b[1] >= i_[1]) - i_[2], 1) for i_ in ic]; prev = [round(i_[1] - max((b[2] for b in fb if b[1] < i_[1]), default=-99), 1) for i_ in ic]
        check(len(fb) == 5 and len(ic) == 4 and max(gaps) - min(gaps) <= 4 and all(6 <= d <= 8 for d in own) and all(d >= 16 for d in prev) and all(TO.btn_slack(b[0], b[2] - b[1]) >= 10 for b in fb)
              and ic[0][1] >= O.FOOT[0] and fb[-1][2] <= O.FOOT[0] + O.FOOT[2], f'DSN-14 관리 모드 하단 바(종류 {kind}): 버튼 간격 {gaps}, 아이콘-자기 버튼 {own}, 앞 버튼-아이콘 {prev}, 버튼 {[(b[0], b[1], b[2]) for b in fb]}')
        # 수정 지시서 3 DSN-21d: 본부에서 바로 여는 관리 모드의 복귀 버튼은 목적지 이름(순찰대 = 본부로, 군대 = 지휘 본부로), 고르기 모드는 뒤로
        check(fb[-1][0] == ('본부로' if kind == 1 else '지휘 본부로') and '뒤로' not in [b[0] for b in fb], f'DSN-21d 관리 모드의 복귀 버튼 이름(종류 {kind}) {[b[0] for b in fb]}')
        vm.run('oso_ps_open', kind, 1, 0); vm.tslots[(E, PS.PAGE)] = 0; load(L); fp = [b[0] for b in TO.game_buttons(vm, 24)]
        check(fp[-1:] == ['뒤로'] and '본부로' not in fp and '지휘 본부로' not in fp, f'DSN-21d 고르기 모드의 복귀 버튼은 뒤로(종류 {kind}) {fp}'); vm.run('oso_ps_open', kind, 0, 0)


def main():
    if TT.SRC is None:
        raise SystemExit('사용: py -I -X utf8 tools/wbmerge/test_oso_preset.py <체인 출력의 base15>')
    src = os.path.abspath(TT.SRC)
    with open(O.DEF_CONFIG, encoding='utf-8') as f:
        cfg = json.load(f)
    tmp = tempfile.mkdtemp(prefix='oso_ps_test_')
    try:
        out = os.path.join(tmp, 'out')
        O.build(src, out, cfg, O.load_json(O.DEF_LAYOUT))
        vm_tests(out)
        screen_tests(out)
        measure(out)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    TO.zone_sweep(check, 'test_oso_preset')
    print(f'결과: {"통과" if not fails else f"실패 {len(fails)}건"}')
    sys.exit(1 if fails else 0)


if __name__ == '__main__':
    main()
