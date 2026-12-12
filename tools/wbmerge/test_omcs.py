"""OMCS 17단계 시험(P23). py -I -X utf8 test_omcs.py [입력 txt 폴더]

1 항등: 구간 변환·새 레코드 밖의 모든 바이트가 같다. 2 사용처: 미분류 0, 목록과 같음. 3 판정: 변환된 조건 사슬마다 나머지 조건의 참·거짓 전 조합 x 경계값 x 슬롯 2를
독립 해석기로 원본과 비교. 4 순회: 변환된 순회마다 방문 목록·끝난 뒤 값 비교. 5 변이: 일부러 고장 낸 변환을 3·4가 잡는다."""
import itertools
import json
import os
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import omcs_patch as P  # noqa: E402
import omcs_ranges as R  # noqa: E402
from wbfmt import read_lines, load_names, parse_block, TAG_SHIFT, IDX_MASK  # noqa: E402
from port_items import OPC, PortError, op_name  # noqa: E402

SRC = sys.argv[1] if len(sys.argv) > 1 else None      # 16단계 뒤(체인 출력의 base16)
C0, NC = P.C0, P.N_CMD
bad = []


def check(c, m):
    if not c:
        bad.append(m)
        if len(bad) <= 30:
            print('  실패:', m)


def blocks(d):
    for f, k, name, kind, n_opt in R.lines_of(d):
        t = LN[(d, f)][k].split() if (d, f) in LN else None
        if t is None:
            LN[(d, f)] = read_lines(os.path.join(d, f + '.txt')); t = LN[(d, f)][k].split()
        for b, (s, e) in enumerate(R.spans(kind, t, n_opt)):
            yield f, name, k, b, parse_block(t, s)[0]


LN = {}


def ev(clauses, truth, X, x, s2):
    """연산 줄(or: 사슬의 나열)을 평가. 나머지 조건은 truth(연산 → 참). 슬롯은 지휘관 번호일 때만 읽을 수 있다(아니면 오류)."""
    i = 0
    while i < len(clauses):
        ok = False
        while True:
            o, a = clauses[i]; n = op_name(o)
            if not ok:
                if n == 'is_between' and a[0] == X:
                    r = (a[1] & IDX_MASK) <= x < (a[2] & IDX_MASK)
                elif n == 'troop_slot_eq' and a == [X, 2, 2] and (o & ~0xC0000000, tuple(a)) not in truth:
                    if not C0 <= x < C0 + NC:
                        raise AssertionError('지휘관이 아닌 값의 슬롯을 읽음')
                    r = s2 == 2
                else:
                    r = truth[(o & ~0xC0000000, tuple(a))]
                if o & R.NEG:
                    r = not r
                ok = r
            i += 1
            if not o & R.OR:
                break
        if not ok:
            return False
    return True


def expect(terms, marks, truth, X, x, s2):
    """원본 사슬의 뜻에 지휘관을 더한 기대값."""
    for (o, a), m in zip(terms, marks):
        if m in ('test', 'test_active'):
            r = (a[1] & IDX_MASK) <= x < (a[2] & IDX_MASK) or (C0 <= x < C0 + NC and (m == 'test_active' or s2 == 2))
        elif op_name(o) == 'is_between' and a[0] == X:
            r = (a[1] & IDX_MASK) <= x < (a[2] & IDX_MASK)
        else:
            r = truth[(o & ~0xC0000000, tuple(a))]
        if o & R.NEG:
            r = not r
        if r:
            return True
    return False


def chain_ok(terms, marks, new, where):
    Xs = {tuple(a)[0] for (o, a), m in zip(terms, marks) if m in ('test', 'test_active')}
    if len(Xs) != 1:
        return f'{where}: 한 사슬에 변수 {len(Xs)}개'
    X = Xs.pop()
    rest = sorted({(o & ~0xC0000000, tuple(a)) for (o, a), m in zip(terms, marks) if m not in ('test', 'test_active') and not (op_name(o) == 'is_between' and a[0] == X)})
    vals = {0, 1, 504, 505, 524, 525, 529, 530, 629, 630, 634, 635, 735, 736, 800, 3000, C0 - 1, C0, C0 + 7, C0 + NC - 1, C0 + NC, C0 + NC + 5, -1}
    for bits in itertools.product((False, True), repeat=len(rest)):
        truth = dict(zip(rest, bits))
        for x in vals:
            for s2 in ((0, 2) if C0 <= x < C0 + NC else (0,)):
                try:
                    got = ev(new, truth, X, x, s2)
                except AssertionError as e:
                    return f'{where}: {e} x={x}'
                want = expect(terms, marks, truth, X, x, s2)
                if got != want:
                    return f'{where}: x={x} 슬롯2={s2} {bits}: {got} != {want}'
    return None


def loop_visits(a, b, back, head, s2):
    """변환된 순회의 방문 목록과 끝난 뒤 변수 값. head = 순회 바로 뒤의 6개 연산."""
    X = head[1][1][0]; out = []; x = None
    for k in (range(b - 1, a - 1, -1) if back else range(a, b)):
        x = k
        assert [op_name(o) for o, _ in head] == ['try_begin', 'ge', 'val_add', 'end_try', 'ge', 'troop_slot_eq'] and all(h[1][0] == X for h in (head[1], head[2], head[4], head[5]))
        if x >= head[1][1][1] & IDX_MASK:
            x += head[2][1][1]
        assert head[4][0] & R.NEG and head[4][0] & R.OR and head[5][1][1:] == [2, 2] and not head[5][0] & (R.NEG | R.OR)
        if x < head[4][1][1] & IDX_MASK or s2.get(x, 0) == 2:
            out.append(x)
    return out, x


def loop_ok(o, n, head, act, b, where):
    a = o[1][1] & IDX_MASK; back = op_name(o[0]).endswith('backwards')
    e = b + NC if act == 'loop_var' else (b + NC + 0 if act == 'loop' else b + NC)
    if act == 'loop' and n[1][2] & IDX_MASK != b + NC:
        return f'{where}: 끝 {n[1][2] & IDX_MASK}'
    orig = list(range(b - 1, a - 1, -1) if back else range(a, b))
    for s2, extra in (({}, []), ({C0 + 5: 2}, [C0 + 5]), ({C0: 2, C0 + NC - 1: 2, C0 + 3: 5, C0 + NC: 2, C0 - 1: 2}, [C0, C0 + NC - 1])):
        try:
            v, _ = loop_visits(a, e, back, head, s2)
        except AssertionError:
            return f'{where}: 순회 머리 모양이 다름'
        want = (list(reversed(extra)) + orig) if back else orig + extra
        if v != want:
            return f'{where}: 방문 {len(v)} {v[-3:]} (기대 {len(want)} {want[-3:]})'
    return None


def compare(src, out, quiet=False):
    """변환 전후의 블록을 나란히 걸으며 검사. 처음 실패 문구 목록."""
    errs = []
    names = load_names(src); RR = R.Ranges(names, C0); n_l = n_t = 0; cnt = {}
    for (f, name, k, b, A), (f2, name2, k2, b2, B) in zip(blocks(src), (x for x in blocks(out) if x[1] != 'omcs_init')):
        assert (f, name, b) == (f2, name2, b2)
        st, mark = {}, {}; w = f'{f}|{name}|{k}.{b}'
        for i, o in enumerate(A):
            if RR.uses(o):
                mark[i] = RR.classify(w, A, i, st)[0]
        if f == 'scripts' and name in ('game_start', 'wse_savegame_loaded'):
            B = B[:-1]
        if not any(m != 'skip' for m in mark.values()):
            if A != B:
                errs.append(f'{w}: 바뀌면 안 되는 블록이 바뀜')
            continue
        i = j = 0; stack = []
        while i < len(A):
            o = A[i]; n = op_name(o[0]); m = mark.get(i)
            if m in ('loop', 'loop_var', 'nearby') and n.startswith('try_for_range'):
                end = o[1][2]
                bb = (end & IDX_MASK) if m == 'loop' else (A[RR.end_const(A, i, end)][1][1] & IDX_MASK) if m == 'loop_var' else R.EXPECT[R.WIFE] + 1
                r = loop_ok(o, B[j], B[j + 1:j + 7], m, bb, w); n_l += 1
                if r:
                    errs.append(r); break
                if m == 'loop':
                    ok = B[j][0] == o[0] and B[j][1][:2] == o[1][:2]
                else:
                    ok = B[j] == o
                if not ok:
                    errs.append(f'{w}: 순회 연산이 다름'); break
                stack.append((o[1][0], bb - 1)); i += 1; j += 7; continue
            if m == 'end' or (m == 'nearby' and n == 'store_add'):
                want = [o[0], [o[1][0], (R.TRP | ((o[1][1] & IDX_MASK) + NC))]] if m == 'end' else [o[0], [o[1][0], o[1][1], o[1][2] + NC]]
                if B[j] != want:
                    errs.append(f'{w}: 끝 값 대입'); break
                i += 1; j += 1; continue
            e = i
            while A[e][0] & R.OR:
                e += 1
            ms = [mark.get(q) if mark.get(q) in ('test', 'test_active') else None for q in range(i, e + 1)]
            if any(ms):
                L = len(RR.chain(A[i:e + 1], ms)); r = chain_ok(A[i:e + 1], ms, B[j:j + L], w); n_t += 1
                if r:
                    errs.append(r); break
                i = e + 1; j += L; continue
            stop = False
            for q in range(i, e + 1):
                if B[j] != A[q]:
                    errs.append(f'{w}: {q}번째 연산이 다름'); stop = True; break
                nq = op_name(A[q][0]); j += 1
                if nq.startswith('try_'):
                    stack.append(None)
                elif nq == 'end_try':
                    s = stack.pop()
                    if s and j < len(B) and B[j] == [OPC['assign'], [s[0], s[1]]] and (q + 1 >= len(A) or A[q + 1] != B[j]):
                        cnt['after'] = cnt.get('after', 0) + 1; j += 1      # 끝난 뒤 값 되돌리기
                        if op_name(A[0][0]) == 'x':
                            pass
            if stop:
                break
            i = e + 1
        else:
            if j != len(B):
                errs.append(f'{w}: 남은 연산 {len(B) - j}')
        mxA = max([a & IDX_MASK for _, g in A for a in g if a > 0 and a >> TAG_SHIFT == 17] or [0]); mxB = max([a & IDX_MASK for _, g in B for a in g if a > 0 and a >> TAG_SHIFT == 17] or [0])
        if mxA != mxB:
            errs.append(f'{w}: 지역 변수 수가 바뀜')
    return errs, n_l, n_t, cnt


def layout_tests(src, tmp):
    """2차 BLD-C02: 결과 배치가 배치 파일과 다르면 --update-layout 없이는 실패로 끝난다(체인이 모르고 지나가지 않게). 추적 파일은 읽기만 하고 사본으로 본다."""
    print('[9] 배치 파일과 다른 결과(2차 BLD-C02)')
    with open(P.DEF_LAYOUT, encoding='utf-8') as f:
        real = json.load(f)
    short = dict(real, vars=real['vars'][:-1]); bp = os.path.join(tmp, 'bld2_layout.json')
    with open(bp, 'w', encoding='utf-8') as f:
        json.dump(short, f, ensure_ascii=False)

    def run(name, layout, *extra):
        r = subprocess.run([sys.executable, '-I', '-X', 'utf8', P.__file__, src, os.path.join(tmp, name), '--layout', layout, *extra], capture_output=True, text=True, encoding='utf-8')
        with open(bp, encoding='utf-8') as f:
            return r.returncode, r.stdout + r.stderr, json.load(f)
    code, out, _ = run('bld2_a', P.DEF_LAYOUT)
    check(code == 0 and '다름' not in out, f'BLD-C02 (가): 지금 배치로 실패하거나 다르다고 나온다 {code} {out[-200:]}')
    code, out, now = run('bld2_b', bp)
    check(code != 0 and '중단: 결과가 배치 고정 목록' in out and now == short, f'BLD-C02 (나): 끝 변수가 빠진 배치로도 성공 종료하거나 배치 파일을 바꿈 {code} {out[-200:]}')
    code, out, now = run('bld2_c', bp, '--update-layout')
    check(code == 0 and now == real, f'BLD-C02 (다): --update-layout으로 추적 파일과 같은 목록이 되지 않는다 {code} {out[-200:]}')


def main():
    if SRC is None:
        raise SystemExit('사용: py -I -X utf8 tools/wbmerge/test_omcs.py <체인 출력의 base16>')
    tmp = tempfile.mkdtemp(); out = os.path.join(tmp, 'o')
    lay = json.load(open(P.DEF_LAYOUT, encoding='utf-8')) if os.path.exists(P.DEF_LAYOUT) else None
    print('[1] 생성·항등'); lay = lay and dict(base=lay['base'], vars=lay['vars'][:1]); r = P.build(SRC, out, lay, features=False)
    allowed = {f + '.txt' for f in r['changed']} | {'troops.txt', 'party_templates.txt', 'variables.txt', 'scripts.txt'}
    for f in os.listdir(SRC):
        if f.endswith('.txt') and f not in allowed:
            check(open(os.path.join(SRC, f), 'rb').read() == open(os.path.join(out, f), 'rb').read(), f'{f}가 바뀜')
    for f in ('troops.txt', 'party_templates.txt', 'variables.txt', 'scripts.txt'):
        a, b = read_lines(os.path.join(SRC, f)), read_lines(os.path.join(out, f)); n = len([x for x in a]) - 2
        if f != 'scripts.txt':
            check([x for q, x in enumerate(a[:n]) if q != 1 or f == 'variables.txt'] == [x for q, x in enumerate(b[:n]) if q != 1 or f == 'variables.txt'], f'{f} 앞부분이 바뀜')
    A, B = load_names(SRC), load_names(out)
    for k in A:
        check(B[k][:len(A[k])] == A[k], f'이름표 {k}의 기존 번호가 바뀜')
    check([B['trp'].index(c) for c in P.CMDS] == list(range(C0, C0 + NC)) and B['trp'][C0 + NC:] == P.STORES + P.TMPS and len(B['trp']) == 3189, '병종 번호')
    check(B['var'].index('omcs_version') == P.BASE, '변수 번호'); check(B['pt'][-1] == P.PT, '파티 틀')
    n_tr = lambda d: int(read_lines(os.path.join(d, 'simple_triggers.txt'))[1])  # noqa: E731
    check(n_tr(SRC) == n_tr(out), '단순 트리거 수(D8)')
    print('[2] 사용처'); rows = r['rows']
    check(all(len(x) == 4 and x[2] in ('loop', 'loop_var', 'nearby', 'test', 'test_active', 'end', 'skip') and x[3] for x in rows), '미분류')
    check(len({x[0] for x in rows}) == len(rows), '자리 중복')
    # 원문 토큰에서 경계 번호가 나오는 횟수와 목록의 횟수가 같다(빠뜨린 블록이 없는지 따로 센다)
    ix = {n: i for i, n in enumerate(A['trp'])}; vals = {str(R.TRP | ix[b]) for b in R.BOUNDS}; raw = 0
    for f in ('scripts', 'conversation', 'menus', 'simple_triggers', 'triggers', 'mission_templates', 'presentations'):
        raw += sum(t in vals for t in open(os.path.join(SRC, f + '.txt'), 'rb').read().decode('latin-1').split())
    inlist = sum(sum(t in R.BOUNDS for t in x[1].split()) for x in rows); check(raw == inlist, f'경계 번호 {raw}번, 목록 {inlist}번')
    for f in os.listdir(SRC):
        if f.endswith('.txt') and f[:-4] not in ('scripts', 'conversation', 'menus', 'simple_triggers', 'triggers', 'mission_templates', 'presentations', 'troops'):
            c = sum(t in vals for t in open(os.path.join(SRC, f), 'rb').read().decode('latin-1').split()); check(c == {'item_kinds1.txt': 1, 'tableau_materials.txt': 2}.get(f, 0), f'{f}: 경계 번호 {c}번')
    print('[3·4] 판정·순회'); errs, nl, nt, cnt = compare(SRC, out)
    for e in errs[:20]:
        check(False, e)
    print(f'  순회 {nl}곳, 조건 사슬 {nt}곳, 끝난 뒤 값 되돌림 {cnt.get("after", 0)}곳')
    act = [x[2] for x in rows]; check(nl == act.count('loop') + act.count('loop_var') + 1 and nt > 90, '검사한 곳 수')
    print('[5] 끝난 뒤 값: 원본이 b - 1을 남기는 순회를 읽는 곳은 모두 되돌린다')
    names = load_names(SRC); RR = R.Ranges(names, C0); need = 0
    for f, name, k, b, ops in blocks(SRC):
        st = {}; w = f'{f}|{name}|{k}.{b}'
        for i, o in enumerate(ops):
            if RR.uses(o):
                a = RR.classify(w, ops, i, st)[0]
                if a in ('loop', 'nearby') and op_name(o[0]) == 'try_for_range' and RR.read_after(ops, i, o[1][0]):
                    need += 1
    check(need == cnt.get('after', 0), f'되돌림 {cnt.get("after", 0)} / 필요 {need}')
    print('[6] 초기화'); L = read_lines(os.path.join(out, 'scripts.txt')); i = next(k for k, x in enumerate(L) if x.split() == ['omcs_init', '-1']); ops = parse_block(L[i + 1].split(), 0)[0]
    s = {}
    for o, a in ops:
        if op_name(o) == 'troop_set_slot':
            s[a[1]] = a[2]
    check(all(s.get(q) == -1 for q in P.INIT_SLOTS + P.INIT_EXTRA) and s.get(2) == 0, 'omcs_init 슬롯')
    for n in ('game_start', 'wse_savegame_loaded'):
        j = next(k for k, x in enumerate(L) if x.split() == [n, '-1']); check(parse_block(L[j + 1].split(), 0)[0][-1][1][0] & IDX_MASK == B['script'].index('omcs_init'), f'{n} 호출')
    print('[7] 오류 경우')
    for why, fn in (('병종 수', lambda d: shutil.copyfile(os.path.join(out, 'troops.txt'), os.path.join(d, 'troops.txt'))), ('이미 적용', lambda d: [shutil.copyfile(os.path.join(out, f), os.path.join(d, f)) for f in os.listdir(out)])):
        d = os.path.join(tmp, why); shutil.copytree(SRC, d, ignore=shutil.ignore_patterns('*.wav', 'Resource')); fn(d)
        try:
            P.build(d, os.path.join(tmp, why + '_o'), lay, features=False); check(False, f'{why}: 멈추지 않음')
        except (PortError, ValueError):
            pass
    d = os.path.join(tmp, 'gone'); shutil.copytree(SRC, d); p = os.path.join(d, 'simple_triggers.txt'); t = open(p, 'rb').read(); v = str(R.TRP | 505).encode(); u = t.index(b' 6 3 ' + t[t.index(b' ' + v + b' ') - 19:t.index(b' ' + v + b' ')]) if False else t.index(b' ' + v + b' ')
    open(p, 'wb').write(t[:u] + b' ' + str(R.TRP | 506).encode() + b' ' + t[u + len(v) + 2:])
    try:
        P.build(d, os.path.join(tmp, 'gone_o'), lay, features=False); check(False, '사용처가 바뀌어도 멈추지 않음')
    except PortError:
        pass
    print('[8] 변이')
    orig_chain, orig_block = R.Ranges.chain, R.Ranges.block

    def mut(name, patch):
        patch(); o2 = os.path.join(tmp, 'm' + str(len(os.listdir(tmp)))); caught = False
        try:
            P.build(SRC, o2, lay, features=False)
        except Exception:
            caught = True
        finally:
            R.Ranges.chain, R.Ranges.block = orig_chain, orig_block
        if not caught:
            for key in [q for q in LN if q[0] != SRC]:
                del LN[key]
            try:
                caught = bool(compare(SRC, o2)[0])
            except (KeyError, AssertionError, IndexError):
                caught = True
        check(caught, f'변이를 잡지 못함: {name}')

    def wrap(fn):
        def patch():
            def block(self, where, ops):
                new, ch = orig_block(self, where, ops)
                return (fn([[a, list(b)] for a, b in new]), True) if ch else (new, ch)
            R.Ranges.block = block
        return patch

    def each(pred, do):
        def f(ops):
            return [x for o in ops for x in (do(o) if pred(o) else [o])]
        return f
    S = lambda o: op_name(o[0]) == 'troop_slot_eq' and o[1][1:] == [2, 2] and o[1][0] >> TAG_SHIFT == 17  # noqa: E731
    mut('슬롯 조건 빠짐', wrap(each(S, lambda o: [])))
    mut('슬롯 조건 부정', wrap(each(S, lambda o: [[o[0] ^ R.NEG, o[1]]])))
    mut('번호 옮김 1 어긋남', wrap(each(lambda o: op_name(o[0]) == 'val_add' and o[1][1] > 2000 and o[1][1] < 3000, lambda o: [[o[0], [o[1][0], o[1][1] + 1]]])))
    mut('끝 값 59명', wrap(each(lambda o: op_name(o[0]).startswith('try_for_range') and o[1][2] in (R.TRP | 695, R.TRP | 796), lambda o: [[o[0], o[1][:2] + [o[1][2] - 1]]])))
    mut('지휘관 판정 빠짐', wrap(each(lambda o: op_name(o[0]) == 'is_between' and o[1][1] == R.TRP | C0, lambda o: [])))
    mut('or 표시 빠짐', wrap(each(lambda o: op_name(o[0]) == 'is_between' and o[0] & R.OR, lambda o: [[o[0] & ~R.OR, o[1]]])))
    mut('사슬을 한 절로만', lambda: setattr(R.Ranges, 'chain', lambda self, t, m: orig_chain(self, t, m)[:len(t) + 1]))
    mut('전부 활동 지휘관으로', lambda: setattr(R.Ranges, 'chain', lambda self, t, m: orig_chain(self, t, ['test_active' if x == 'test' else x for x in m])))
    layout_tests(SRC, tmp)
    shutil.rmtree(tmp, ignore_errors=True)
    print('결과:', '통과' if not bad else f'실패 {len(bad)}건'); sys.exit(bool(bad))


if __name__ == '__main__':
    main()
