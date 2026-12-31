"""OSO_18 성채 내보내기·가져오기 시험(oso_eximp.py). 16단계 생성 결과의 연산을 test_oso.py의 해석기로 실행한다.

실행: py -I -X utf8 tools/wbmerge/test_oso_eximp.py <15단계 출력(체인 출력의 base15)>

1. 내보내기: 갈래별 키, 영웅 칸 제외, 연결·쌍둥이 PCTF 병종은 원래 Pool 병종으로, PCTF 서명(이름·트리 이름·깊이·유형·환급 단가), 빌드 지문.
2. 가져오기: 미리보기는 상태를 바꾸지 않고 적용과 같은 숫자, 건물은 높은 쪽(공사 취소), 창고 빈 칸에 차례로·넘침, 주둔군 한도·부상·경험치,
   기사단이 다르면 기사·하사관만 바꿈, PCTF 서명 대응 4단계와 환급, 자금 상한, 갈래마다 한 번, 사유 1~5.
3. 화면: 문구·겹침·폭, 파일 줄, 갈래 체크, 전체, 내보내기·가져오기 확인 패널, Esc.
4. 개인 기사단 지부: 새로 생기면 건설 조건(명예·보석)을 본다. 못 옮긴 까닭을 미리보기와 상태 줄에 적는다.
"""
import json
import os
import shutil
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, '..', 'pctf'))
import test_oso as TO  # noqa: E402
import oso_patch as O  # noqa: E402
import oso_eximp as EI  # noqa: E402
import pctf_const as PC  # noqa: E402
import phase0_audit as pa  # noqa: E402

ARGS = [a for a in sys.argv[1:] if not a.startswith('--')]
SRC = ARGS[0] if ARGS else None
fails = []


def check(ok, msg):
    if not ok:
        fails.append(msg); print('  실패:', msg)


def slot(vm, k):
    return vm.tslots.get((vm.trp[EI.S2], k), 0)


def res(vm):
    return {k: slot(vm, EI.EI_R + i) for k, i in EI.R.items()}


class World:
    """해석기 세계: 성채를 쓸 수 있는 기사단장, 시설·창고·주둔군·자금, PCTF 트리."""
    def __init__(self, vm):
        self.vm = vm; T = vm.trp
        self.sh = vm.N['p'].index(O.SH)
        self.D = T['trp_pctf_data_0']; self.pool0 = T['trp_pctf_t1_n01']; self.tree0 = T['trp_pctf_tree_0']
        self.up0 = T['trp_pctf_up000_a']; self.leaf0 = T['trp_pctf_leaf_000']
        self.items = [i for i, n in enumerate(vm.N['itm']) if n.startswith('itm_')][100:110]

    def make(self, knight, funds=0, levels=None, budget=0):
        vm = self.vm; TO.world(vm, self.vm.trp[knight]); vm.s('oso_version', O.VERSION)
        for f in O.FACILITIES:
            vm.s(f'oso_lv_{f}', (levels or {}).get(f, 1 if f == 'barracks' else 0))
        vm.s('oso_funds', funds); vm.day = 77
        for it in self.items:
            vm.items[it] = (2, 100, 0, 5 if it == self.items[3] else 1)
        vm.members[self.sh] = {}; vm.companions[self.sh] = 0; vm.tnames = {}
        vm.tslots[(self.D, PC.S_ENABLED)] = 1
        return vm

    def add(self, troop, n, wounded=0, xp=0):
        vm = self.vm; t = troop if isinstance(troop, int) else vm.trp[troop]
        m = vm.members.setdefault(self.sh, {}); m[t] = m.get(t, 0) + n; vm.companions[self.sh] = vm.companions.get(self.sh, 0) + n
        if wounded:
            vm.wounded[(self.sh, t)] = wounded
        if xp:
            vm.stackxp[(self.sh, t)] = xp

    def tree(self, t, name, root, kids):
        """트리 t(0부터): 이름, 뿌리 Pool 번호, {부모: [자식]}. 노드 소유 트리는 t+1."""
        vm = self.vm; D = self.D
        vm.tnames[self.tree0 + t] = name
        vm.tslots[(D, PC.G_TREE_BASE + t)] = root + 1
        nodes = {root} | set(kids) | {c for cs in kids.values() for c in cs}
        for p in nodes:
            vm.tslots[(D, PC.G_NODE_BASE + p * PC.G_NODE_STRIDE + PC.N_OWNER)] = t + 1
        for p, cs in kids.items():
            for j, c in enumerate(cs):
                vm.tslots[(D, PC.G_NODE_BASE + p * PC.G_NODE_STRIDE + PC.N_CHILD + j)] = c + 1

    def pname(self, p, name, typ=0):
        self.vm.tnames[self.pool0 + p] = name
        self.vm.tslots[(self.D, PC.PROFILE_BASE + p * PC.PROFILE_STRIDE + PC.F_TYPE)] = typ


def vm_tests(out):
    print('[1] 내보내기')
    vm = TO.VM(out); W = World(vm); T = vm.trp; it = W.items
    S = vm.trp[O.STORE]
    W.make('trp_dragon_knight', funds=12345, levels=dict(barracks=3, storage=2, school=1, warhq=2))
    vm.inv[(S, 10)] = [it[0], 7, 1]; vm.inv[(S, 11)] = [it[3], 0, 3]; vm.inv[(S + 4, 50)] = [it[1], 0, 1]     # 5쪽(지금 쪽 수 밖)도 내보낸다
    W.add('trp_dragon_knight', 20, wounded=2, xp=900); W.add('trp_dragon_drake', 30); W.add('trp_rav_footman', 40, xp=400)
    hero = next(i for i, f in vm.flags.items() if f & 16 and i > T['trp_player'])
    W.add(hero, 1)
    W.tree(0, '불사조 군단', 0, {0: [1, 2], 1: [3]}); W.pname(0, '수련병', 1); W.pname(1, '견습병', 2); W.pname(2, '견습궁', 4); W.pname(3, '정예병', 3)
    W.add(W.pool0 + 1, 10, xp=50)                     # 그대로 대응될 병종
    W.add(W.up0 + 2 * 0 + 1, 4)                     # 0번의 둘째 연결 병종 = 2번 Pool
    W.add(W.leaf0 + 270 + 3, 6)                     # one 쌍둥이 3번 = 3번 Pool
    vm.calls = []; vm.run('oso_ei_export', 1, 15)
    check(vm.regs[0] == 0, f'내보내기 결과 {vm.regs[0]}')
    f = vm.files.get('osoexport1', {})
    check(f.get('magic') == EI.MAGIC and f.get('ver') == EI.EVER and f.get('nitm') == len(vm.N['itm']) and f.get('ntrp') == len(vm.N['trp']), f'머리 {[(k, f.get(k)) for k in ("magic", "ver", "nitm", "ntrp")]}')
    check(f.get('day') == 77 and f.get('knight') == T['trp_dragon_knight'] and f.get('mask') == 15, '날짜·기사·갈래')
    check([f.get(f'b{i + 1}') for i in range(len(O.FACILITIES))] == [vm.g(f'oso_lv_{x}') for x in O.FACILITIES], '건물 등급')
    check(f.get('items') == 3 and (f['i0'], f['m0'], f['a0']) == (it[0], 7, -1) and (f['i1'], f['a1']) == (it[3], 3) and f['i2'] == it[1], f'창고 {[(k, v) for k, v in f.items() if k[:1] in "ima" and k[1:].isdigit()]}')
    g = {f[f'gt{k}']: (f[f'gc{k}'], f[f'gw{k}'], f[f'gx{k}'], f.get(f'gp{k}', 0)) for k in range(f['stacks'])}
    check(hero not in g and f['stacks'] == 6 and f['men'] == 110, f'주둔군 칸 {f["stacks"]}, 인원 {f["men"]}')
    check(g[T['trp_dragon_knight']] == (20, 2, 900, 0) and g[T['trp_rav_footman']][2] == 400, '부상·경험치')
    check(g.get(W.pool0 + 2, (0,))[0] == 4 and g.get(W.pool0 + 3, (0,))[0] == 6, f'연결·쌍둥이 병종 → Pool {sorted(g)}')
    k1 = next(k for k in range(f['stacks']) if f[f'gt{k}'] == W.pool0 + 1)
    check((f[f'gp{k1}'], f[f'gn{k1}'], f[f'ga{k1}'], f[f'gd{k1}'], f[f'gy{k1}']) == (1, '견습병', '불사조 군단', 1, 2), f'PCTF 서명 {[f.get(x + str(k1)) for x in ("gp", "gn", "ga", "gd", "gy")]}')
    check(f[f'gv{k1}'] > 0, f'환급 단가 {f[f"gv{k1}"]}')
    check(f.get('funds') == 12345 and f.get('budget') == 0, '자금(16단계는 군사 예산 0)')
    check(vm.tslots[(T[O.STORE], O.LOG_SLOT)] >= 1, '기록')
    vm.run('oso_ei_export', 2, 0); check(vm.regs[0] == 2 and 'osoexport2' not in vm.files, '갈래 없음')
    vm.run('oso_ei_export', 2, 4); f2 = vm.files['osoexport2']; check(f2['mask'] == 4 and 'b1' not in f2 and 'i0' not in f2 and 'funds' not in f2 and f2['stacks'] == 6, '주둔군만')
    vm.s('oso_off', 1); vm.run('oso_ei_export', 3, 15); check(vm.regs[0] == 1 and 'osoexport3' not in vm.files, '쓸 수 없으면 내보내지 않음'); vm.s('oso_off', 0)
    files = dict(vm.files)

    print('[2] 가져오기')
    new = lambda knight='trp_lion_knight', **kw: (vm.__setattr__('files', dict(files)), W.make(knight, **kw), vm.inv.clear())  # noqa: E731
    new(funds=100)
    W.tree(2, '불사조 군단', 40, {40: [41, 42], 41: [43]}); W.pname(40, '수련병', 1); W.pname(41, '견습병', 2); W.pname(42, '다른 이름', 5); W.pname(43, '이름 바뀐 정예', 3)
    W.add('trp_lion_squire', 5)
    before = (dict(vm.vars), {k: dict(v) for k, v in vm.members.items()}, dict(vm.inv), dict(vm.wounded))
    vm.run('oso_ei_import', 1, 15, 0); r = res(vm)
    check(vm.regs[0] == 0 and r['allow'] == 15, f'미리보기 사유 {vm.regs[0]} {r}')
    check((dict(vm.vars), {k: dict(v) for k, v in vm.members.items()}, dict(vm.inv), dict(vm.wounded)) == before, '미리보기는 상태를 바꾸지 않는다')
    plan = r
    vm.run('oso_ei_import', 1, 15, 1); r = res(vm)
    check({k: v for k, v in r.items()} == plan, f'미리보기와 적용 결과가 같다 {plan} {r}')
    check(vm.g('oso_lv_barracks') == 3 and vm.g('oso_lv_storage') == 2 and vm.g('oso_lv_warhq') == 2 and r['bld'] == 4, f'건물 높은 쪽 {r["bld"]}')
    m = vm.members[W.sh]
    check(m.get(T['trp_lion_knight']) == 20 and m.get(T['trp_lion_squire']) == 35 and m.get(T['trp_rav_footman']) == 40 and T['trp_dragon_knight'] not in m, f'기사단 병종 대응 {m}')
    check(vm.wounded.get((W.sh, T['trp_lion_knight'])) == 2 and vm.stackxp.get((W.sh, T['trp_lion_knight'])) == 900 and vm.stackxp.get((W.sh, T['trp_rav_footman'])) == 400, '부상·경험치')
    check(m.get(W.pool0 + 41) == 10 and r['mapped'] >= 50 + 10, f'PCTF 이름·트리 이름 대응(번호 다름) {m.get(W.pool0 + 41)}')
    check(m.get(W.pool0 + 42) is None and m.get(W.pool0 + 43) == 6, f'PCTF: 이름이 다르면 같은 깊이·유형(3번 정예 → 43번), 2번 견습궁은 대응 없음')
    check(r['refund'] == 4 and r['rgold'] == 4 * files['osoexport1'][f'gv{k1}'], f'환급 {r["refund"]}명 {r["rgold"]}')
    check(r['same'] == 40 and r['gover'] == 0, f'그대로 {r["same"]}')
    check(r['items'] == 3 and (vm.inv.get((S, 10)) or [0])[0] == it[0] and vm.inv[(S, 10)][1] == 7 and vm.inv[(S, 11)][2] == 3, f'창고 {vm.inv}')
    check(vm.g('oso_funds') == 100 + 12345 + r['rgold'] and r['funds'] == 12345, f'자금 {vm.g("oso_funds")}')
    check(vm.g('oso_ei_done') == 15, '가져온 갈래 표시')
    vm.run('oso_ei_import', 1, 15, 0); check(vm.regs[0] == 5, '두 번째는 갈래 없음')
    # 같은 기사단·같은 트리면 그대로
    new('trp_dragon_knight'); W.tree(0, '불사조 군단', 0, {0: [1, 2], 1: [3]}); W.pname(0, '수련병', 1); W.pname(1, '견습병', 2); W.pname(2, '견습궁', 4); W.pname(3, '정예병', 3)
    vm.run('oso_ei_import', 1, 4, 1); r = res(vm); m = vm.members[W.sh]
    check(r['mapped'] == 0 and r['refund'] == 0 and m.get(W.pool0 + 1) == 10 and m.get(W.pool0 + 2) == 4 and m.get(T['trp_dragon_knight']) == 20 and vm.g('oso_ei_done') == 4, f'같은 상태는 그대로 {r}')
    check(vm.g('oso_lv_barracks') == 1 and not vm.inv, '고른 갈래만')
    vm.run('oso_ei_import', 1, 15, 0); check(vm.regs[0] == 0 and res(vm)['allow'] == 11, '남은 갈래는 가져올 수 있다')
    # PCTF 꺼짐 → 모두 환급
    new('trp_dragon_knight'); W.tree(0, '불사조 군단', 0, {0: [1, 2], 1: [3]}); W.pname(1, '견습병', 2); vm.tslots[(W.D, PC.S_ENABLED)] = 0
    vm.run('oso_ei_import', 1, 4, 0); r = res(vm); check(r['refund'] == 20 and r['same'] == 90, f'PCTF 꺼짐 {r}')
    # 한도·넘침
    new('trp_dragon_knight'); W.add('trp_rav_footman', 380)
    vm.run('oso_ei_import', 2, 4, 0); r = res(vm); check((r['same'], r['mapped'], r['gover'], r['refund']) == (20, 0, 70, 20), f'병영 1등급 한도 400, 남은 자리 20 {r}')
    new('trp_dragon_knight')
    for p in range(10, 106):
        vm.inv[(S, p)] = [it[5], 0, 1]
    vm.run('oso_ei_import', 1, 2, 1); r = res(vm); check(r['items'] == 0 and r['iover'] == 3 and vm.g('oso_ei_done') == 0, f'창고 꽉 참(갈래는 남김, A151) {r}')
    new('trp_dragon_knight')
    for p in range(10, 105):
        vm.inv[(S, p)] = [it[5], 0, 1]
    vm.run('oso_ei_import', 1, 3, 1); r = res(vm)
    check(r['items'] == 3 and vm.inv.get((S, 105), [0])[0] == it[0] and vm.inv.get((S + 1, 10), [0])[0] == it[3], f'건물을 먼저 넣어 2쪽까지 {r}')
    # A151 창고 결함: 새 게임(창고 0등급)에 창고 갈래만 가져오면 하나도 못 넣는다. 그 갈래는 가져옴으로 치지 않아 시설과 함께 다시 가져올 수 있다
    new('trp_dragon_knight'); vm.run('oso_ei_import', 1, 2, 1); r = res(vm)
    check(vm.regs[0] == 0 and r['items'] == 0 and r['iover'] == 3 and not vm.inv and vm.g('oso_ei_done') == 0, f'0등급 창고: 창고 갈래 남김 {r} {vm.g("oso_ei_done")}')
    vm.run('oso_ei_import', 1, 3, 1); r = res(vm)
    check(r['items'] == 3 and len(vm.inv) == 3 and vm.g('oso_ei_done') == 3, f'시설과 함께 다시 가져옴 {r} {vm.g("oso_ei_done")}')
    # A151 가져오기 횟수 제한 없음: 갈래마다 몇 번이든, 가져올 때마다 더한다. 가져온 갈래 표시는 비트가 넘치지 않는다
    new('trp_dragon_knight'); vm.s('oso_c_ei_repeat', 1); f_ = []
    for _ in range(3):
        vm.run('oso_ei_import', 1, 15, 1); f_.append((vm.regs[0], vm.g('oso_funds'), len(vm.inv), vm.members[W.sh].get(T['trp_dragon_knight'])))
    check([x[0] for x in f_] == [0, 0, 0] and f_[1][1] == 2 * f_[0][1] and f_[2][1] == 3 * f_[0][1] and [x[2] for x in f_] == [3, 6, 9] and [x[3] for x in f_] == [20, 40, 60], f'제한 없음: 세 번 더함 {f_}')
    check(vm.g('oso_ei_done') == 15, f'제한 없음: 가져온 갈래 표시 {vm.g("oso_ei_done")}')
    lay_ = O.load_json(O.DEF_LAYOUT)['vars']; check(lay_[269:] == ['oso_c_ei_repeat', 'oso_cheat'] and len(lay_) == 271, f'A151·치트 사용 변수 배치 끝 {lay_[-2:]} ({len(lay_)}개)')
    vm.s('oso_c_ei_repeat', 0); vm.run('oso_ei_import', 1, 15, 0); check(vm.regs[0] == 5, '제한을 다시 켜면 가져온 갈래는 막힘')
    # 공사 취소
    new('trp_dragon_knight'); vm.s('oso_build_fac', O.FACILITIES.index('barracks') + 1); vm.s('oso_build_lv', 2); vm.s('oso_build_paid', 1000)
    vm.run('oso_ei_import', 1, 1, 0); check(res(vm)['cancel'] == 1 and vm.g('oso_build_fac') > 0, '미리보기는 취소하지 않음')
    vm.run('oso_ei_import', 1, 1, 1); check(vm.g('oso_build_fac') == 0 and vm.g('oso_funds') > 0, '공사 취소·일부 환불')
    # 자금 상한
    new('trp_dragon_knight', funds=O.FUNDS_CAP - 45)
    vm.run('oso_ei_import', 1, 8, 1); r = res(vm); check(vm.g('oso_funds') == O.FUNDS_CAP and r['funds'] == 45 and r['fover'] == 12300, f'자금 상한 {r}')
    # 사유
    new('trp_dragon_knight'); vm.s('oso_off', 1); vm.run('oso_ei_import', 1, 15, 0); check(vm.regs[0] == 1, '사유 1')
    new('trp_dragon_knight'); vm.run('oso_ei_import', 3, 15, 0); check(vm.regs[0] == 2, '사유 2(파일 없음)')
    vm.files['osoexport3'] = {'x': 1}; vm.run('oso_ei_import', 3, 15, 0); check(vm.regs[0] == 3, '사유 3(형식)')
    vm.files['osoexport3'] = dict(files['osoexport1'], ver=9); vm.run('oso_ei_import', 3, 15, 0); check(vm.regs[0] == 3, '사유 3(판)')
    vm.files['osoexport3'] = dict(files['osoexport1'], nitm=len(vm.N['itm']) + 1); vm.run('oso_ei_import', 3, 15, 0); check(vm.regs[0] == 4, '사유 4(새 빌드)')
    vm.files['osoexport3'] = dict(files['osoexport1'], nitm=len(vm.N['itm']) - 5, ntrp=len(vm.N['trp']) - 5); vm.run('oso_ei_import', 3, 15, 0); check(vm.regs[0] == 0, '옛 빌드 파일은 받는다')
    vm.run('oso_ei_import', 2, 3, 0); check(vm.regs[0] == 5, '사유 5(파일에 없는 갈래)')
    vm.s('oso_lv_storage', 1); vm.files['osoexport3'] = dict(files['osoexport1'], i0=999999); vm.run('oso_ei_import', 3, 2, 0); r = res(vm); check(r['bad'] == 1 and r['items'] == 2, f'없는 아이템 건너뜀 {r}')
    # 최종 검수 OSX-C08: 주둔군 병종 번호도 아이템처럼 범위를 검사한다(손으로 고친 파일)
    f1_ = files['osoexport1']; ntr_ = len(vm.N['trp']); k_ = next(k for k in range(f1_['stacks']) if f1_[f'gt{k}'] == T['trp_rav_footman'])
    for no_ in (ntr_, 10 ** 7):
        new('trp_dragon_knight'); vm.files['osoexport3'] = dict(f1_, **{f'gt{k_}': no_}); vm.run('oso_ei_import', 3, 4, 1); r = res(vm)
        check(vm.regs[0] == 0 and r['bad'] == 1 and no_ not in vm.members[W.sh], f'OSX-C08: 범위 밖 병종 번호 {no_}를 받음 {r}')
    # 파일 머리
    for n, want in ((1, 1), (2, 1), (3, 1)):
        vm.run('oso_ei_head', n); check(slot(vm, EI.EI_H + EI.H_STRIDE * (n - 1)) == want, f'머리 {n}')
    vm.files.pop('osoexport3'); vm.run('oso_ei_head', 3); check(slot(vm, EI.EI_H + 20) == 0, '머리: 없음')
    vm.files['osoexport3'] = dict(files['osoexport1'], ntrp=10 ** 7); vm.run('oso_ei_head', 3); check(slot(vm, EI.EI_H + 20) == 3, '머리: 새 빌드')
    vm.run('oso_ei_head', 1); h = [slot(vm, EI.EI_H + EI.H[k]) for k in ('day', 'knight', 'items', 'men', 'f1')]
    check(h == [77, T['trp_dragon_knight'], 3, 110, 12345], f'머리 값 {h}')
    # 기사단 병종 대응 표
    vm.run('oso_ei_omap', T['trp_kraken_squire'], T['trp_kraken_knight'], T['trp_dragon_knight']); check(vm.regs[0] == T['trp_dragon_drake'], '마지막 기사단 하사관')
    vm.run('oso_ei_omap', T['trp_dragon_knight'], T['trp_dragon_knight'], T['trp_player_knight']); check(vm.regs[0] == T['trp_dragon_knight'], 'CKO로는 바꾸지 않음')
    return files


def screen_tests(out, files):
    print('[3] 화면')
    vm = TO.VM(out); W = World(vm); T = vm.trp
    P = [ops for f, w, ops in pa.walk(out) if f == 'presentations' and w == O.EIMP]
    HQP = [ops for f, w, ops in pa.walk(out) if f == 'presentations' and w == O.HQ]
    W.make('trp_lion_knight', funds=500); vm.files = dict(files); vm.files.pop('osoexport3', None)
    ov = lambda k: vm.tslots[(T[EI.S2], k)]  # noqa: E731
    hov = lambda k: vm.tslots[(T[O.STORE], O.UI_SLOT + k)]  # noqa: E731
    TO.hq_cat(vm, [k for k, _ in O.FEATURES].index('eximp')); vm.ops(HQP[0]); vm.opened = []
    vm.ops(HQP[2], hov([k for k, _ in O.FEATURES].index('eximp')))
    check(vm.opened == [O.EIMP] and slot(vm, EI.EI_FILE) == 1 and slot(vm, EI.EI_MASK) == 15, f'본부 → 화면 {vm.opened}')

    def load():
        vm.overlays.clear(); vm.ovpos.clear(); vm.ovsize.clear(); vm.ovflag.clear(); vm.next_ov = 0; vm.ops(P[0])
        return [o[1] for o in vm.overlays.values() if o[1]]
    tx = load()
    want = ['내보내기/가져오기', '파일', '갈래', '전체', '내보내기', '가져오기', '본부로', '1번 파일을 가져오면',
            '시설: 4개의 등급이 오릅니다.', '창고: 물품 3개를 넣습니다. 자리가 없어 버리는 물품 0개', '파일 3: (빈 자리)']
    for w in want:
        check(w in tx, f'문구 없음: {w}')
    check(TO.title_text(vm) == ['내보내기/가져오기'] and '시설(등급)' in tx and not [t for t in tx if '성채' in t or '건물' in t], f'DSN-21f 제목과 용어 {TO.title_text(vm)} {[t for t in tx if "성채" in t or "건물" in t]}')
    check(any(t.startswith('파일 1: 77일, ') and '아이템 3개, 병력 110명, 자금 12345' in t for t in tx), f'파일 줄 {[t for t in tx if t.startswith("파일 1")]}')
    check(any(t.startswith('다른 기사단(') for t in tx), '다른 기사단 안내')
    check(not TO.overlaps(vm), f'겹침 {TO.overlaps(vm)}')
    check(all(TO.text_width(t) < 880 for t in tx), f'폭 {[t for t in tx if TO.text_width(t) >= 880]}')
    # 수정 지시서 3 DSN-31(추가 작업 C): 채워진 파일 줄도 빈 줄과 같은 글자 크기로 그린다(줄이지 않는다). 가장 긴 경우(날짜 4자리, 가장 긴 기사단 이름, 아이템 4자리, 병력 5자리,
    # 자금 10자리)도 줄 안쪽 폭(줄 900, 위 검사와 같은 880)에 든다. 기사단 이름은 한국어 번역에서 가장 긴 것(한글 9자 + 빈칸 2)
    fsz = {t[:5]: vm.ovsize.get(k) for k, (kind, t, _) in vm.overlays.items() if kind == 'create_text_overlay' and t and TO.re.match(r'파일 \d: ', t)}
    filled = [k for k, (kind, t, _) in vm.overlays.items() if t and TO.re.match(r'파일 \d: \d+일, ', t)]
    check(len(fsz) == EI.EI_FILES and filled and '파일 3: (빈 자리)' in tx and len(set(fsz.values())) == 1, f'DSN-31 파일 줄의 글자 크기가 같다(채워진 줄 {len(filled)}개) {fsz}')
    # 수정 지시서 7 DSN-46: 빈 파일 줄은 고르지 않은 상태에서 흐린 색(프리셋 목록·설정 파일의 빈 자리와 같다). 채워진 줄은 기본색, 고른 줄은 고른 색
    fc = {t[:5]: vm.ovcol.get(k) for k, (kind, t, _) in vm.overlays.items() if kind == 'create_text_overlay' and t and TO.re.match(r'파일 \d: ', t)}
    emp = {t[:5] for t in tx if TO.re.fullmatch(r'파일 \d: \(빈 자리\)', t)}
    check('파일 3:' in emp and fc.get('파일 1:') == TO.selected_ink(P[0]) and all(fc[k] == (TO.slot_ink(P[0]) if k in emp else None) for k in fc if k != '파일 1:'), f'DSN-46 빈 파일 줄의 색(파일 1 고름) {fc}, 빈 줄 {sorted(emp)}')
    long_ = TO.oso_strings(out)['ei_f_ok']
    for a_, b_ in (('{reg1}', '3'), ('{reg2}', '9999'), ('{s1}', '광휘의 십자가 기사단'), ('{reg3}', '9999'), ('{reg4}', '99999'), ('{reg5}', '9999999999')):
        long_ = long_.replace(a_, b_)
    check('{' not in long_ and TO.text_width(long_) < 880, f'DSN-31 가장 긴 파일 줄의 폭 {TO.text_width(long_)}: {long_}')
    bx = {ov(10 + k): vm.ovpos[ov(10 + k)] for k in range(4)}
    labels = [(t, vm.ovpos[k]) for k, (kind, t, _) in vm.overlays.items() if t in [v for _, v in EI.CATS_EI]]
    check(len(labels) == 4 and all(lx > bx[ov(10 + k)][0] + 20 and lx - bx[ov(10 + k)][0] < 50 for k, (_, (lx, _)) in enumerate(labels)), f'체크박스와 이름 {bx} {labels}')
    check(all(i < labels[k + 1][1][0] - TO.text_width(t) for k, (t, (i, _)) in enumerate(labels[:-1])), '갈래 이름이 다음 상자와 겹치지 않음')
    # 파일 고르기·체크·전체
    vm.ops(P[2], ov(2)); check(slot(vm, EI.EI_FILE) == 3 and vm.opened[-1] == O.EIMP, '파일 3 고르기')
    tx = load(); check('3번 파일이 비어 있습니다. 먼저 내보내기를 하십시오.' in tx, '빈 파일 사유')
    check(TO.text_color(vm, '파일 3: (빈 자리)') == [TO.selected_ink(P[0])], f'DSN-46 고른 빈 파일 줄은 고른 색 그대로 {TO.text_color(vm, "파일 3: (빈 자리)")}')
    vm.ops(P[2], ov(0)); load()
    vm.ops(P[2], ov(12), 0); check(slot(vm, EI.EI_MASK) == 11, '주둔군 끄기')
    vm.ops(P[2], ov(12), 1); check(slot(vm, EI.EI_MASK) == 15, '주둔군 켜기')
    vm.ops(P[2], ov(14)); check(slot(vm, EI.EI_MASK) == 0, '전체 → 모두 끔'); vm.ops(P[2], ov(14)); check(slot(vm, EI.EI_MASK) == 15, '전체 → 모두 켬')
    vm.ops(P[2], ov(14)); load(); vm.ops(P[2], ov(20)); check(vm.g('oso_confirm') == 0 and slot(vm, EI.EI_MSG) == 12, '갈래 없이 내보내기')
    tx = load(); check('고른 갈래가 없습니다.' in tx and '가져올 갈래가 없습니다(고르지 않음, 파일에 없음, 이미 가져옴).' in tx, '갈래 없음 문구')
    vm.ops(P[2], ov(21)); check(vm.g('oso_confirm') == 0 and slot(vm, EI.EI_MSG) == 25, '갈래 없이 가져오기')
    vm.ops(P[2], ov(14)); load()
    # 내보내기 확인
    vm.ops(P[2], ov(2)); load(); vm.ops(P[2], ov(20)); check(vm.g('oso_confirm') == 1, '내보내기 확인 패널')
    tx = load(); check('파일 3에 고른 갈래를 내보냅니다.' in tx and '내보내기' not in tx and not TO.overlaps(vm), f'패널 {tx}')
    vm.ops(P[2], ov(O.CONFIRM_SLOTS[1])); check(vm.g('oso_confirm') == 0 and 'osoexport3' not in vm.files, '취소')
    load(); vm.ops(P[2], ov(20)); load(); vm.ops(P[2], ov(O.CONFIRM_SLOTS[0]))
    check('osoexport3' in vm.files and slot(vm, EI.EI_MSG) == 10 and vm.files['osoexport3']['knight'] == T['trp_lion_knight'], '내보내기 실행')
    tx = load(); check('파일 3에 내보냈습니다.' in tx and any(t.startswith('파일 3: 77일') for t in tx), f'내보낸 뒤 {[t for t in tx if "파일 3" in t]}')
    # 가져오기 확인
    vm.ops(P[2], ov(0)); load(); vm.ops(P[2], ov(21)); check(vm.g('oso_confirm') == 2, '가져오기 확인 패널')
    tx = load(); check('파일 1에서 고른 갈래를 가져옵니다.' in tx and not TO.overlaps(vm), '가져오기 패널')
    vm.key = 1; vm.ops(P[1]); check(vm.g('oso_confirm') == 0, 'Esc는 패널만 닫음'); vm.key = None
    load(); vm.ops(P[2], ov(21)); load(); vm.ops(P[2], ov(O.CONFIRM_SLOTS[0]))
    check(slot(vm, EI.EI_MSG) == 20 and vm.g('oso_ei_done') == 15 and vm.g('oso_lv_barracks') == 3, '가져오기 실행')
    tx = load(); check('파일 1에서 가져왔습니다.' in tx and '회색 갈래는 이 게임에서 이미 가져왔습니다.' in tx and not TO.overlaps(vm), f'가져온 뒤 {tx} {TO.overlaps(vm)}')
    lab = [k for k, (kind, t, _) in vm.overlays.items() if t in [v for _, v in EI.CATS_EI]]
    check(len(lab) == 4 and all(vm.ovcol.get(k) == EI.MUTED for k in lab), '가져온 갈래는 회색')
    boxes_ = sorted(vm.ovpos[ov(10 + k)][0] for k in range(4)) + [826]      # 다음 체크박스·전체 버튼 왼쪽 끝
    check(all(vm.ovpos[k][0] + TO.text_width(vm.overlays[k][1]) < boxes_[i + 1] - 4 for i, k in enumerate(lab)), '갈래 이름이 다음 상자·전체 버튼과 겹치지 않음')
    vm.ops(P[2], ov(21)); check(vm.g('oso_confirm') == 0 and slot(vm, EI.EI_MSG) == 25, '다시 가져오기 막힘')
    tx = load(); check('가져오지 못했습니다. 미리보기의 사유를 보십시오.' in tx, '실패 문구')
    # A151 가져오기 횟수 제한 없음: 안내 줄이 바뀌고, 가져온 갈래도 회색이 아니며, 확인 패널은 다시 가져올 수 있다고 말한다
    vm.s('oso_c_ei_repeat', 1); tx = load()
    lab = [k for k, (kind, t, _) in vm.overlays.items() if t in [v for _, v in EI.CATS_EI]]
    check('가져오기 횟수 제한 없음(매번 더함)' in tx and '가져오기는 갈래마다 한 게임에 한 번입니다.' not in tx
          and '회색 갈래는 이 게임에서 이미 가져왔습니다.' not in tx and all(vm.ovcol.get(k) != EI.MUTED for k in lab), f'제한 없음 화면 {tx}')
    check(all(TO.text_width(t) < 880 for t in tx) and not TO.overlaps(vm), f'제한 없음 화면 폭·겹침 {TO.overlaps(vm)}')
    vm.ops(P[2], ov(21)); check(vm.g('oso_confirm') == 2, '제한 없음: 다시 가져오기 패널')
    tx = load(); check('가져오기 횟수 제한 없음 설정이라 다시 가져올 수 있습니다.' in tx and '가져온 갈래는 이 게임에서 다시 가져올 수 없습니다.' not in tx and not TO.overlaps(vm), f'제한 없음 패널 {tx}')
    load(); vm.ops(P[2], ov(O.CONFIRM_SLOTS[0])); check(slot(vm, EI.EI_MSG) == 20 and vm.g('oso_ei_done') == 15, '제한 없음: 다시 가져옴')
    vm.s('oso_c_ei_repeat', 0); tx = load()
    # A151 창고 자리 없음 안내: 창고 줄을 대신한다(미리보기 줄 수는 그대로)
    vm.s('oso_c_ei_repeat', 1); vm.s('oso_lv_storage', 0); vm.s('oso_ei_done', 0); vm.files['osoexport3'] = dict(vm.files['osoexport1'], b4=0)
    vm.ops(P[2], ov(2)); tx = load()
    check('창고: 빈 칸이 없어 물품 3개를 못 넣습니다(창고 갈래는 다시 가져올 수 있음).' in tx and not [t for t in tx if t.startswith('창고: 물품')] and all(TO.text_width(t) < 880 for t in tx), f'창고 자리 없음 안내 {[t for t in tx if t.startswith("창고")]}')
    vm.s('oso_c_ei_repeat', 0); vm.ops(P[2], ov(0)); load()
    vm.opened = []; vm.ops(P[2], ov(22)); check(vm.opened == [O.HQ], '본부로')
    vm.key = 1; vm.opened = []; vm.ops(P[1]); check(vm.opened == [O.HQ], 'Esc → 본부'); vm.key = None
    vm.s('oso_off', 1); load(); check(vm.closed, '쓸 수 없으면 닫힘')


def cko_tests(out, files):
    """가져오기의 개인 기사단 지부(OSO2-T06, 사용자 결정 U9): 새로 생기는 지부는 건설 조건(명예·보석)을 본다."""
    print('[4] 지부는 건설 조건을 본다')
    vm = TO.VM(out); W = World(vm); T = vm.trp; P = [ops for f, w, ops in pa.walk(out) if f == 'presentations' and w == O.EIMP]
    key = f"b{O.FACILITIES.index('cko') + 1}"; mine = dict(files['osoexport1'], **{key: 1})
    ov = lambda k: vm.tslots[(T[EI.S2], k)]  # noqa: E731
    put = lambda k, x: vm.tslots.__setitem__((T[EI.S2], k), x)  # noqa: E731

    def new(honor, gems, lv=0):
        vm.files = {'osoexport1': dict(mine)}; W.make('trp_dragon_knight', levels=dict(barracks=1, cko=lv)); vm.inv.clear(); vm.s('player_honor', honor); vm.gems = gems

    def load():
        vm.overlays.clear(); vm.ovpos.clear(); vm.ovsize.clear(); vm.ovflag.clear(); vm.next_ov = 0; vm.ops(P[0])
        return [o[1] for o in vm.overlays.values() if o[1]]
    for honor, gems, lv, req in ((0, 0, 0, 1), (29, 1, 0, 1), (30, 0, 0, 1), (30, 1, 0, 0), (0, 0, 1, 0)):
        w_ = f'명예 {honor} 보석 {gems} 지부 {lv}'
        new(honor, gems, lv); vm.run('oso_ei_import', 1, 1, 0); plan = res(vm); vm.run('oso_ei_import', 1, 1, 1); r = res(vm)
        check(vm.regs[0] == 0 and r == plan and r.get('ckoreq', 0) == req, f'{w_}: 미리보기와 적용이 같음 {plan} {r}')
        check(vm.g('oso_lv_cko') == (0 if req else 1) and vm.g('oso_lv_barracks') == 3 and r['bld'] == 4 + (not req and not lv) and vm.gems == gems, f'{w_}: 지부 {vm.g("oso_lv_cko")} 오른 시설 {r["bld"]} 보석 {vm.gems}')
        # 화면: 미리보기 줄과 가져온 뒤 상태 줄
        new(honor, gems, lv); put(EI.EI_FILE, 1); put(EI.EI_MASK, 1); put(EI.EI_MSG, 0); vm.s('oso_confirm', 0)
        tx = load(); ln = [t for t in tx if t.startswith('시설: ') and '등급이 오릅니다' in t]
        check(len(ln) == 1 and ('개인 기사단 지부는 건설 조건 미달로 그대로' in ln[0]) == bool(req) and not TO.overlaps(vm) and TO.text_width(ln[0]) < 880, f'{w_}: 미리보기 줄 {ln} {TO.overlaps(vm)}')
        vm.ops(P[2], ov(21)); load(); vm.ops(P[2], ov(O.CONFIRM_SLOTS[0])); tx = load()
        check(slot(vm, EI.EI_MSG) == (30 if req else 20) and any('(지부는 건설 조건 미달로 그대로)' in t for t in tx) == bool(req) and not TO.overlaps(vm), f'{w_}: 상태 줄 {slot(vm, EI.EI_MSG)} {TO.overlaps(vm)}')


def main():
    if SRC is None:
        raise SystemExit('사용: py -I -X utf8 tools/wbmerge/test_oso_eximp.py <체인 출력의 base15>')
    src = os.path.abspath(SRC)
    with open(O.DEF_CONFIG, encoding='utf-8') as f:
        cfg = json.load(f)
    tmp = tempfile.mkdtemp(prefix='oso_ei_test_')
    try:
        out = os.path.join(tmp, 'out')
        O.build(src, out, cfg)
        files = vm_tests(out)
        screen_tests(out, files)
        cko_tests(out, files)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    TO.zone_sweep(check, 'test_oso_eximp')
    print('결과:', '통과' if not fails else f'실패 {len(fails)}건')
    sys.exit(1 if fails else 0)


if __name__ == '__main__':
    main()
