"""조립 후 교환·공용 파일 회귀 시험. python -I -B -X utf8 tools/wbmerge/test_pctf_transfer.py <모듈> [--baseline]"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from test_order_ux_pctf import C, ScreenVM, T, tag
from wbfmt import parse_block, read_lines

# test_omcs_core는 단독 실행용 인수를 가져간다. 통합 시험에 전달된 경로를 보존한다.
_args = sys.argv
try:
    import test_omcs_core as TC
finally:
    sys.argv = _args


class Stacks(dict):
    """원래 OSO 해석기가 마지막 병사 삭제 뒤에도 보관하는 경험치·승급 수를 스택과 함께 없앤다."""
    def __init__(self, vm, p, rows):
        super().__init__()
        self.vm, self.p = vm, p
        vm.companions[p] = 0
        for t, count, wounded, ready, xp in rows:
            assert t not in self
            self[t] = count
            vm.companions[p] += count
            vm.wounded[p, t], vm.ready[p, t], vm.stackxp[p, t] = wounded, ready, xp

    def __delitem__(self, t):
        super().__delitem__(t)
        self.vm.stackxp.pop((self.p, t), None)
        self.vm.ready.pop((self.p, t), None)


class Exchange(TC.VM):
    def extra(self, n, a, v, loc):
        if n == 'party_stack_get_num_upgradeable':
            key = v(1), list(self.members[v(1)])[v(2)]
            self.put(a[0], self.ready.get(key, 0), loc)
        elif n == 'party_stack_set_num_upgradeable':
            p, t = v(0), list(self.members[v(0)])[v(1)]
            assert 0 <= v(2) <= self.members[p][t]
            self.ready[p, t] = v(2)
        elif n == 'set_show_messages':
            self.messages = v(0)
        else:
            return super().extra(n, a, v, loc)
        return True

    def rows(self, p):
        return [[t, count, self.wounded.get((p,t), 0), self.ready.get((p,t), 0),
                 self.stackxp.get((p,t), 0)] for t, count in self.members[p].items()]


def bind(dst, v, m):
    def flat(ops):
        return [(op, *args) for op, args in ops]
    v.scripts['wse_window_opened'] = flat(m.scripts['wse_window_opened'])
    # 지도 복귀 시 실행되는 0초 트리거. 뒤의 PoP 로드 판정은 분리한다.
    off = tag('script', m.N['script'].index('pctf_leaf_off'))
    line, = [s.split() for s in read_lines(dst/'simple_triggers.txt')[2:] if str(off) in s.split()]
    assert float(line[0]) == 0
    ops = flat(parse_block(line, 1)[0])
    assert ops[-1] == (v.o['call_script'], tag('script', m.N['script'].index('detect_load_restore_custom_troops')))
    v.scripts['map'] = ops[:-1]
    # 총 주급 콜백 첫 블록은 창에서 승급하거나 상대에게서 넘어온 병사를 즉시 합친다.
    ops = flat(m.scripts['game_get_total_wage'])
    assert ops[0] == (v.o['try_begin'],)
    v.scripts['instant'] = ops[:v.match(ops, 0)[1]+1]
    tr = m.trp
    assert tr['trp_pctf_t1_n01'] == T.POOL and tr['trp_pctf_data_0'] == T.DATA
    assert tr['trp_pctf_name_000'] == T.HOLDERS and m.N['p'][0] == 'p_main_party'
    heads = [line.split() for line in read_lines(dst/'troops.txt') if line.startswith('trp_')]
    assert len(heads) == len(m.N['trp'])
    links = [tuple(int(i) for i in h[8:10] if int(i)) for h in heads]
    for j in range(C.POOL):
        a, b = [tr[f'trp_pctf_up{j:03d}_{key}'] for key in ('a','b')]
        assert links[T.POOL+j] == (a,b)
        assert links[tr[f'trp_pctf_one_{j:03d}']] == (a,)
        assert links[tr[f'trp_pctf_leaf_{j:03d}']] == ()
    return links


def opened(v, mode):
    v.result = 99
    v.run('wse_window_opened', 8, mode, 0)
    assert v.result == -1
    assert v.slot(C.LEAF_VIEW) == {0:1, 1:2, 6:2, 7:2}.get(mode,0)
    assert v.slot(C.LEAF_BUSY) == 0


def setup(v):
    v.graph(5, {1:[2,3], 2:[4]})
    v.parties = {}
    v.stacks = [[T.POOL,5,1,1,19], [T.POOL+1,6,1,2,37], [T.POOL+2,2,1,0,61]]


def windows(v, links):
    for mode in range(8):
        setup(v)
        before = [s[:] for s in v.stacks]
        opened(v, mode)
        assert [len(links[t]) for t,*_ in v.stacks] == ([2,1,0] if mode in (0,1,6,7) else [2,2,2])
        assert [r[1:] for r in v.stacks] == [r[1:] for r in before]
        if mode in (1,6,7):
            # 엔진의 반대편 → 본대 이동 결과를 주고 즉시 합산 블록을 실행한다.
            v.stacks.append([T.POOL+1,4,2,1,17])
            v.regs[0] = 773
            v.run('instant')
            assert v.regs[0] == 773 and len(v.stacks) == 3
            assert len(links[v.stacks[1][0]]) == 1
            before[1][1:] = [10,3,3,54]
            # 같은 줄이 상대에 이미 있으면 닫은 뒤 합쳐야 한다.
            v.parties[45] = [[T.POOL+1,3,0,1,20], v.stacks.pop(1)]
            before.pop(1)
        if mode == 6:
            opened(v, 4)  # 지도 프레임 없이 바로 전투 결과 창
        else:
            v.run('map')
        assert v.slot(C.LEAF_VIEW) == 0 and v.stacks == before
        if mode in (1,6,7):
            assert v.parties[45] == [[T.POOL+1,13,3,4,74]]


def patrol(v, m, links):
    w = TC.W(m)
    w.new()
    setup(v)
    before = [s[:] for s in v.stacks]
    t = T.POOL+1
    store = m.trp[TC.O.STORE]
    roster = m.trp[TC.O.OPS]
    m.tslots[store, TC.O.RS_REQ] = 1
    base = TC.O.RS_BASE
    for i, n in enumerate((1,t,3)):
        m.tslots[roster,base+i] = n
    m.members[w.sh] = Stacks(m, w.sh, [[t,12,2,5,109]])
    m.run('oso_op_open')
    r, l = [m.N['p'].index(key) for key in (TC.O.RS_RIGHT, TC.O.RS_LEFT)]
    assert m.mainp == r and m.screen == ('exchange',1,l)
    v.parties = {p:m.rows(p) for p in (r,l)}
    opened(v, 6)
    assert v.parties == {r:[[t,3,0,0,0]], l:[[t,7,0,0,0]]}
    assert len(links[t]) == 2 and len(links[v.stacks[1][0]]) == 1
    # 임시 사본의 인원만 고른다. 저장되는 번호에 표시용 병종이 들어가면 안 된다.
    m.members[r][t] += 1
    m.members[l][t] -= 1
    m.companions[r] += 1
    m.companions[l] -= 1
    m.run('oso_op_close')
    assert m.mainp == 0 and not m.members[r] and not m.members[l]
    assert [m.tslots[roster,base+i] for i in range(3)] == [1,t,4]
    assert m.rows(w.sh) == [[t,12,2,5,109]]
    v.parties.clear()
    v.run('map')
    assert v.stacks == before


def overflow(v, m, baseline):
    """본대에서 넘긴 줄을 군대가 일부 또는 전부 되돌려도 양쪽 합과 병종별 합을 보존한다."""
    for troop in (T.POOL+1, m.trp['trp_pctf_one_001'], m.trp['trp_pctf_leaf_002'],
                  m.trp['trp_mercenary_swordsman']):
        for n, other, dest, xp in ((103,0,2,157), (100,0,2,157), (9,100,0,41),
                                    (9,100,2,43), (99,5,0,0), (111,2,2,1_900_000_011)):
            w = TC.W(m)
            w.new()
            m.ready = {}
            p = w.army(0)
            m.tslots[w.s3, TC.OA.XC_REQ] = 1
            m.run('omcs_xc_open')
            assert m.screen == ('exchange',0,p)
            setup(v)
            v.stacks = []
            opened(v, 1)
            # 엔진이 교환 후 남긴 행들이다. 지휘관을 제외한 정원은 100명이다.
            ready = n//2
            m.level[troop], m.level[w.kn] = 5, 55
            filler = [[w.kn,other,0,0,23]] if other else []
            m.members[p] = Stacks(m, p, [[w.c0,1,0,0,0], [troop,n,2,ready,xp], *filler])
            m.members[0] = Stacks(m, 0, [[troop,dest,0,1,11]] if dest else [])
            m.messages = 1
            m.run('omcs_xc_close')
            assert m.regs[0] == 1 and m.messages == 1
            assert m.rows(p)[0][0] == w.c0 and all(row in m.rows(p) for row in filler)
            v.stacks, v.parties[p] = m.rows(0), m.rows(p)
            v.run('map')
            for row in v.stacks + v.parties[p]:
                if len(row) == 4:  # 공방 해석기는 경험치를 더하기 전까지 0인 마지막 칸을 생략한다.
                    row.append(0)
            take = max(0,n+other-100)
            original = {m.trp['trp_pctf_one_001']:T.POOL+1,
                        m.trp['trp_pctf_leaf_002']:T.POOL+2}.get(troop,troop)
            rx, rr = xp*take//n, ready*take//n
            sx, sr = xp-rx, ready-rr
            if baseline and take:
                rx = rr = sx = sr = 0  # 이전 판은 마지막 한 명까지 지우면서 두 값이 사라진다.
            wanted = [[original,dest+take,min(2,take),int(bool(dest))+rr,(11 if dest else 0)+rx]]
            assert v.stacks == wanted, (troop,n,other,dest,v.stacks,wanted)
            left = [row for row in v.parties[p] if row[0] not in (w.c0,w.kn)]
            assert left == ([[original,n-take,max(0,2-take),sr,sx]] if n>take else []), left
            m.run('omcs_xc_close')
            assert m.regs[0] == 0


def mixed(v, m, baseline):
    # 본대의 한 갈래 쌍둥이 중 일부를 상대에게 보낸 뒤, 더 낮은 레벨의 원형 일부가 돌아온다.
    w = TC.W(m)
    w.new()
    m.ready = {}
    p = w.army(0)
    m.tslots[w.s3, TC.OA.XC_REQ] = 1
    m.run('omcs_xc_open')
    assert m.screen == ('exchange',0,p)
    setup(v)
    t = T.POOL+1
    v.stacks = [[t,8,2,3,83]]
    opened(v,1)
    twin = v.stacks[0][0]
    assert twin == m.trp['trp_pctf_one_001']
    # 레벨이 같을 때는 먼저 만난 행부터 돌려보낸다.
    m.level[twin] = m.level[t] = 5
    m.members[p] = Stacks(m,p,[[w.c0,1,0,0,0],[t,99,1,51,198],[twin,4,1,1,40]])
    m.members[0] = Stacks(m,0,[[twin,4,1,2,43]])
    m.run('omcs_xc_close')
    v.stacks, v.parties[p] = m.rows(0), m.rows(p)
    assert len(v.stacks) == 2 and len(v.parties[p]) == 3
    v.run('map')
    assert v.stacks == [[t,7,2,2,43] if baseline else [t,7,2,3,49]], v.stacks
    assert v.parties[p] == [[w.c0,1,0,0,0], [t,100,1,1,40] if baseline else [t,100,1,51,232]]


def shared(dst):
    # 파일은 VM의 메모리 사전이다. 같은 글자라도 병종 번호에 따라 별도의 능력치를 보관해야 한다.
    from test_pctf_guard import VM
    v = VM(dst)
    v.run('pctf_initialize')
    word = '동명이인열두자시험기사단이름'
    for i, name in enumerate((word, word, word[:12])):
        v.strs[1] = name
        v.run('pctf_set_name',i)
        v.stats[T.POOL+i,'a',0] = 18+i
    v.run('pctf_x_export',0)
    assert v.regs[0] == 1, v.regs
    for i in (0,1,2):
        v.strs[1] = '변경'
        v.run('pctf_set_name',i)
        v.stats[T.POOL+i,'a',0] = 8
    v.run('pctf_x_import',0)
    assert v.regs[0] == 1
    for i, name in enumerate((word, word, word[:12])):
        assert v.names[T.POOL+i] == v.names[T.HOLDERS+i] == name
        assert v.stats[T.POOL+i,'a',0] == 18+i
    v.files['pctfshared']['version'] += 1
    before = v.state()
    v.run('pctf_x_import',0)
    assert v.regs[0] == 0 and v.state() == before


def verify(dst, baseline=False):
    dst = Path(dst)
    original = T.C.SCRIPTS
    saved = [(obj, obj.copy()) for obj in (T.C.QSTR,T.ITEM_TYPES,T.ITEM_IMODS)]
    try:
        v, m = ScreenVM(dst), Exchange(dst)
        m.ready = {}
        links = bind(dst,v,m)
        windows(v,links)
        patrol(v,m,links)
        overflow(v,m,baseline)
        mixed(v,m,baseline)
        shared(dst)
    finally:
        T.C.SCRIPTS = original
        for obj, state in saved:
            obj.clear()
            obj.update(state)
    print("교환 검사 통과 · 모드 8개, 순찰 선택, OMCS 24건과 혼합 1건, 동명 공용 파일 왕복·버전 오류",
          "(직전판 소실 재현)" if baseline else "(복원판)")


if __name__ == '__main__':
    verify(Path(sys.argv[1]), '--baseline' in sys.argv)
