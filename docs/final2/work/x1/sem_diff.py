"""두 모듈 txt 폴더를 '뜻'으로 견준다(X 1항, 옛 단계용). 참조 번호를 이름으로 풀어 같은 이름의 레코드끼리 비교한다.

사용: py -I -X utf8 sem_diff.py <A 폴더> <B 폴더> <결과 md> [--json <결과 json>]
      py -I -X utf8 sem_diff.py --selftest
A가 옛 판, B가 새 판. 읽기만 한다. 기호화 방식은 tools/wbmerge/merge.py(sym_ops·parse_*)와 같다:
태그가 붙은 피연산자는 (종류, 이름), 태그 없는 ID는 연산 시그니처(sigs.py)로 종류를 정해 이름으로 바꾼다.
이름으로 풀 수 없는 파일(병종·아이템·세력 등 자료 파일, csv, ini)은 줄 단위로 견준다(목록 끝에 덧붙은 줄은 따로 센다).
"""
import difflib
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.normpath(os.path.join(HERE, '..', '..', '..', 'tools', 'wbmerge')))
from wbfmt import read_lines, load_names, parse_block, TAG_NAMES, TAG_SHIFT, IDX_MASK   # noqa: E402
from sigs import param_kinds, UNTAGGED_KINDS                                               # noqa: E402

SYM_FILES = ('scripts.txt', 'presentations.txt', 'menus.txt', 'mission_templates.txt', 'triggers.txt', 'simple_triggers.txt', 'conversation.txt')
SPK_ANYONE = 0xfff
SPK_PARTY_TPL = 0x20000
SPK_OTHER_SHIFT = 20


# ------------------------------------------------------------ 기호화
def sym_arg(names, a):
    if a > 0:
        tag = a >> TAG_SHIFT
        if tag in TAG_NAMES and TAG_NAMES[tag] in names:
            kind = TAG_NAMES[tag]
            i = a & IDX_MASK
            lst = names[kind]
            return (kind, lst[i]) if i < len(lst) else ('#end', kind, i - len(lst))
    return a


def sym_ops(names, ops):
    out = []
    for opc, args in ops:
        kinds = param_kinds(opc) or []
        res = []
        for j, a in enumerate(args):
            s = sym_arg(names, a)
            if s == a and a >= 0 and (a >> TAG_SHIFT) == 0 and j < len(kinds) and kinds[j] in UNTAGGED_KINDS:
                lst = names.get(kinds[j])
                if lst is not None and a < len(lst):
                    s = ('#u', kinds[j], lst[a])
            res.append(s)
        out.append((opc, tuple(res)))
    return tuple(out)


def state_sym(names, n):
    lst = names['state']
    return ('state', lst[n]) if 0 <= n < len(lst) else n


def speaker_sym(names, v):
    """대화 화자 필드: 하위 12비트 병종(0xfff = 누구나), 0x20000이면 부대 틀, 20비트 위는 상대 화자 병종."""
    low = v & 0xfff
    other = v >> SPK_OTHER_SHIFT
    flags = v & ~0xfff & ((1 << SPK_OTHER_SHIFT) - 1)
    kind = 'pt' if flags & SPK_PARTY_TPL else 'trp'
    lst = names[kind]
    a = 'anyone' if low == SPK_ANYONE else (lst[low] if low < len(lst) else low)
    b = names['trp'][other] if 0 < other < len(names['trp']) else other
    return (flags, a, b)


def L(d, f):
    return read_lines(os.path.join(d, f))


def parse_trigger(line, names, nfloat):
    t = line.split()
    fl = tuple(t[:nfloat])
    p = nfloat
    blocks = []
    while p < len(t):
        ops, p = parse_block(t, p)
        blocks.append(sym_ops(names, ops))
    return (fl, tuple(blocks))


def parse_scripts(d, names):
    Ls = L(d, 'scripts.txt')
    out = {}
    for k in range(2, len(Ls) - 1):
        ln = Ls[k]
        if ln.endswith(' -1') and ' ' not in ln[:-3]:
            ops, _ = parse_block(Ls[k + 1].split(), 0)
            out[ln[:-3]] = sym_ops(names, ops)
    return out


def parse_presentations(d, names):
    Lp = L(d, 'presentations.txt')
    recs = {}
    i = 2
    while i < len(Lp):
        if Lp[i].startswith('prsnt_'):
            t = Lp[i].split()
            n = int(t[3])
            recs[t[0]] = (tuple(t[1:3]), tuple(parse_trigger(x, names, 1) for x in Lp[i + 1:i + 1 + n]))
            i += 1 + n
        else:
            i += 1
    return recs


def parse_menus(d, names):
    Lm = L(d, 'menus.txt')
    recs = {}
    i = 2
    while i < len(Lm):
        ln = Lm[i]
        if ln.startswith('menu_'):
            t = ln.split()
            ops, j = parse_block(t, 4)
            nopt = int(t[j])
            ot = Lm[i + 1].split() if i + 1 < len(Lm) else []
            opts = []
            p = 0
            for _ in range(nopt):
                oid = ot[p]
                c, p2 = parse_block(ot, p + 1)
                text = ot[p2]
                cs, p3 = parse_block(ot, p2 + 1)
                door = ot[p3]
                p = p3 + 1
                opts.append((oid, sym_ops(names, c), text, sym_ops(names, cs), door))
            recs[t[0]] = {'head': (t[1], t[2], t[3], sym_ops(names, ops)), 'opts': opts}
            i += 2
        else:
            i += 1
    return recs


def entry_sym(names, line, first):
    t = line.split()
    if first:
        t = t[1:]
    no = int(t[5])
    items = tuple(names['itm'][int(x)] if 0 <= int(x) < len(names['itm']) else x for x in t[6:6 + no])
    return tuple(t[:6]) + items + tuple(t[6 + no:])


def parse_mt(d, names):
    Lm = L(d, 'mission_templates.txt')
    secs = {}
    i = 0
    while i < len(Lm):
        if Lm[i].startswith('mst_'):
            name = Lm[i].split()[0]
            n = int(Lm[i + 3].split()[0])
            if n == 0:
                entries = ()
                c = i + 3
                nt = int(Lm[c].split()[1])
            else:
                entries = tuple(entry_sym(names, x, k == 0) for k, x in enumerate(Lm[i + 3:i + 3 + n]))
                c = i + 3 + n
                nt = int(Lm[c].strip())
            trs = tuple(parse_trigger(x, names, 3) for x in Lm[c + 1:c + 1 + nt])
            secs[name] = {'head': (Lm[i].rstrip(), Lm[i + 1].rstrip(), entries), 'tr': trs}
            i = c + 1 + nt
        else:
            i += 1
    return secs


def parse_trigger_file(d, f, names, nfloat):
    Lt = L(d, f)
    n = int(Lt[1].strip())
    return [parse_trigger(x, names, nfloat) for x in [y for y in Lt[2:] if y.strip()][:n]]


def parse_conv(d, names):
    Lc = L(d, 'conversation.txt')
    n = int(Lc[1].strip())
    body = [x for x in Lc[2:] if x.strip()][:n]
    recs = {}
    order = []
    seen = {}
    for ln in body:
        t = ln.split()
        cid = t[0]
        seen[cid] = seen.get(cid, 0) + 1
        key = cid if seen[cid] == 1 else f'{cid}#{seen[cid]}'
        cond, i = parse_block(t, 3)
        text = t[i]
        dst = int(t[i + 1])
        cons, j = parse_block(t, i + 2)
        voice = t[j] if j < len(t) else ''
        recs[key] = (speaker_sym(names, int(t[1])), state_sym(names, int(t[2])), sym_ops(names, cond), text, state_sym(names, dst), sym_ops(names, cons), voice)
        order.append(key)
    return recs, order


# ------------------------------------------------------------ 비교
def first_diff(a, b):
    """두 순서열에서 처음 다른 자리."""
    for i, (x, y) in enumerate(zip(a, b)):
        if x != y:
            return i
    return min(len(a), len(b)) if len(a) != len(b) else -1


def cmp_named(ra, rb, describe):
    """이름 → 값 두 사전을 견준다. 돌려주는 것: (A에만, B에만, 달라진 것[(이름, 설명)])."""
    only_a = [k for k in ra if k not in rb]
    only_b = [k for k in rb if k not in ra]
    changed = [(k, describe(ra[k], rb[k])) for k in ra if k in rb and ra[k] != rb[k]]
    return only_a, only_b, changed


def d_ops(a, b):
    i = first_diff(a, b)
    return f'연산 {len(a)} → {len(b)}개, 처음 다른 연산 {i}번째'


def d_trs(a, b):
    sm = difflib.SequenceMatcher(None, a, b, autojunk=False)
    parts = []
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag != 'equal':
            parts.append(f'{tag} 트리거 {i1}~{i2 - 1} → {j1}~{j2 - 1}')
    return f'트리거 {len(a)} → {len(b)}개: ' + '; '.join(parts)


def d_prsnt(a, b):
    return ('머리 다름; ' if a[0] != b[0] else '') + d_trs(a[1], b[1])


def d_menu(a, b):
    parts = []
    if a['head'] != b['head']:
        parts.append('머리(글·연산) 다름')
    ia, ib = [o[0] for o in a['opts']], [o[0] for o in b['opts']]
    da, db = dict((o[0], o) for o in a['opts']), dict((o[0], o) for o in b['opts'])
    gone = [x for x in ia if x not in db]
    new = [x for x in ib if x not in da]
    chg = [x for x in ia if x in db and da[x] != db[x]]
    if gone:
        parts.append('없어진 선택지 ' + ','.join(gone))
    if new:
        parts.append('새 선택지 ' + ','.join(new))
    if chg:
        parts.append('바뀐 선택지 ' + ','.join(chg))
    if not gone and not new and ia != ib:
        parts.append('선택지 순서 바뀜')
    return '; '.join(parts)


def d_mt(a, b):
    return ('머리·출현 지점 다름; ' if a['head'] != b['head'] else '') + (d_trs(a['tr'], b['tr']) if a['tr'] != b['tr'] else '')


def d_conv(a, b):
    f = ('화자', '시작 상태', '조건', '글', '끝 상태', '결과', '음성')
    return ', '.join(f[i] for i in range(7) if a[i] != b[i]) + ' 다름'


def cmp_lines(pa, pb):
    """줄 단위 비교. 돌려주는 것: (덧붙은 줄 수, 머리 줄 수, 기존 줄을 건드린 묶음[(설명)])."""
    def rd(p):
        with open(p, 'rb') as fh:
            return fh.read().decode('utf-8', errors='replace').replace('\r\n', '\n').split('\n')
    a, b = rd(pa), rd(pb)
    if a == b:
        return None
    name = re.compile(r'^\s*(?:\d+ )?([A-Za-z_][A-Za-z0-9_:.\-|]*)')
    def label(lines, i):
        j = min(i, len(lines) - 1)
        while j >= 0:
            m = name.match(lines[j])
            if m:
                return f'{m.group(1)}@{j + 1}'
            j -= 1
        return f'줄{i + 1}'
    sm = difflib.SequenceMatcher(None, a, b, autojunk=False)
    appended = head = 0
    hunks = []
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag == 'equal':
            continue
        if tag == 'insert' and i1 >= len(a) - 1 and all(x == '' for x in a[i1:]):
            appended += j2 - j1
            continue
        if tag == 'replace' and i2 <= 2 and i2 - i1 == j2 - j1 and all(re.fullmatch(r'[\w .]*\d+\s*', x) for x in a[i1:i2] + b[j1:j2]):
            head += i2 - i1
            continue
        hunks.append(f'{tag} A {i1 + 1}~{i2} → B {j1 + 1}~{j2} `{label(a, i1) if i1 < len(a) else label(b, j1)}`')
    return appended, head, hunks


def order_check(na, nb):
    """세이브 호환: A의 이름 목록이 B 목록의 앞머리와 같은가(새 레코드는 끝에만). 다르면 자리와 이름을 알린다."""
    out = {}
    for kind in na:
        a, b = na[kind], nb.get(kind, [])
        bad = [(i, a[i], b[i] if i < len(b) else '(없음)') for i in range(len(a)) if i >= len(b) or a[i] != b[i]]
        out[kind] = {'a': len(a), 'b': len(b), 'moved': bad}
    return out


def compare(da, db):
    na, nb = load_names(da), load_names(db)
    res = {'order': order_check(na, nb), 'files': {}}
    def put(f, only_a, only_b, changed):
        res['files'][f] = {'only_a': only_a, 'only_b': only_b, 'changed': changed}
    put('scripts.txt', *cmp_named(parse_scripts(da, na), parse_scripts(db, nb), d_ops))
    put('presentations.txt', *cmp_named(parse_presentations(da, na), parse_presentations(db, nb), d_prsnt))
    put('menus.txt', *cmp_named(parse_menus(da, na), parse_menus(db, nb), d_menu))
    put('mission_templates.txt', *cmp_named(parse_mt(da, na), parse_mt(db, nb), d_mt))
    ca, _ = parse_conv(da, na)
    cb, _ = parse_conv(db, nb)
    put('conversation.txt', *cmp_named(ca, cb, d_conv))
    for f, nf in (('triggers.txt', 3), ('simple_triggers.txt', 1)):
        ta, tb = parse_trigger_file(da, f, na, nf), parse_trigger_file(db, f, nb, nf)
        chg = []
        if ta != tb:
            sm = difflib.SequenceMatcher(None, ta, tb, autojunk=False)
            for tag, i1, i2, j1, j2 in sm.get_opcodes():
                if tag == 'equal' or (tag == 'insert' and i1 == len(ta)):
                    continue
                chg.append((f'{f}#{i1}', f'{tag} A {i1}~{i2 - 1} → B {j1}~{j2 - 1}'))
        put(f, [], [f'새 트리거 {len(tb) - len(ta)}개'] if len(tb) > len(ta) else [], chg)
    # 나머지 파일은 줄 단위
    raw = {}
    for base, _, fs in os.walk(db):
        rel = os.path.relpath(base, db)
        top = rel.split(os.sep)[0]
        if top not in ('.', 'languages') or (top == 'languages' and os.path.basename(base) not in ('en', 'ko')):
            continue
        for fn in sorted(fs):
            r = os.path.normpath(os.path.join(rel, fn)).replace('\\', '/')
            if not fn.endswith(('.txt', '.csv', '.ini')) or r in SYM_FILES or r == 'module.ini':
                continue
            pa = os.path.join(da, r)
            if not os.path.exists(pa):
                raw[r] = 'B에만 있음'
                continue
            c = cmp_lines(pa, os.path.join(db, r))
            if c:
                raw[r] = {'appended': c[0], 'head': c[1], 'hunks': c[2]}
    res['raw'] = raw
    return res


def report(res, da, db):
    md = [f'# 뜻 비교: `{da}` → `{db}`', '', '## 1. 이름 목록의 순서(세이브 호환)', '', '| 종류 | A 개수 | B 개수 | 자리가 바뀌거나 없어진 이름 |', '| --- | --- | --- | --- |']
    for kind, o in res['order'].items():
        mv = o['moved']
        cell = '없음' if not mv else f'{len(mv)}개: ' + ', '.join(f'{i}번 `{x}` → `{y}`' for i, x, y in mv[:12]) + (' …' if len(mv) > 12 else '')
        md.append(f'| {kind} | {o["a"]} | {o["b"]} | {cell} |')
    md += ['', '## 2. 연산이 있는 파일(이름으로 풀어 비교)', '']
    for f, r in res['files'].items():
        md.append(f'### `{f}`: A에만 {len(r["only_a"])}, B에만 {len(r["only_b"])}, 뜻이 달라진 기존 레코드 {len(r["changed"])}')
        if r['only_a']:
            md.append('- A에만: ' + ', '.join(f'`{x}`' for x in r['only_a']))
        for k, why in r['changed']:
            md.append(f'- `{k}`: {why}')
        md.append('')
    md += ['## 3. 그 밖의 파일(줄 단위)', '']
    for f, r in res['raw'].items():
        if isinstance(r, str):
            md.append(f'### `{f}`: {r}')
        else:
            md.append(f'### `{f}`: 덧붙은 줄 {r["appended"]}, 머리 줄 {r["head"]}, 기존 줄을 건드린 묶음 {len(r["hunks"])}')
            md += [f'- {h}' for h in r['hunks'][:400]]
            if len(r['hunks']) > 400:
                md.append(f'- … 그 밖에 {len(r["hunks"]) - 400}묶음')
        md.append('')
    return '\n'.join(md) + '\n'


# ------------------------------------------------------------ 자기 시험
def selftest():
    T = lambda tag, i: (tag << TAG_SHIFT) | i          # noqa: E731
    na = {'script': ['a', 'foo', 'bar'], 'trp': ['t0', 't1'], 'var': ['v0', 'v1'], 'itm': ['i0'], 'state': ['s0']}
    nb = {'script': ['a', 'NEW', 'foo', 'bar'], 'trp': ['t0', 't1'], 'var': ['v0', 'NEWV', 'v1'], 'itm': ['i0'], 'state': ['s0']}
    ok = 0
    def same(x, y, want, what):
        nonlocal ok
        got = sym_ops(na, x) == sym_ops(nb, y)
        if got != want:
            raise SystemExit(f'자기 시험 실패: {what} (같음={got}, 기대={want})')
        ok += 1
    # 같아야 하는 사례: 번호만 밀린 참조
    same([[1, [T(13, 1)]]], [[1, [T(13, 2)]]], True, '태그 붙은 스크립트 참조가 한 칸 밀림')
    same([[1, [1]]], [[1, [2]]], True, '태그 없는 call_script 인자가 한 칸 밀림')
    same([[2133, [T(2, 1), 5]]], [[2133, [T(2, 2), 5]]], True, '전역 변수 번호가 한 칸 밀림')
    same([[1, [T(13, 3)]]], [[1, [T(13, 4)]]], True, '목록 끝 표식(범위 밖)이 길이만큼 밀림')
    # 달라야 하는 사례
    same([[1, [T(13, 1)]]], [[1, [T(13, 1)]]], False, '번호는 같지만 가리키는 스크립트가 바뀜')
    same([[1, [1]]], [[1, [1]]], False, '태그 없는 call_script 인자가 다른 스크립트를 가리킴')
    same([[2133, [T(2, 1), 5]]], [[2133, [T(2, 2), 6]]], False, '상수 값이 바뀜')
    same([[2133, [T(2, 1), 5]]], [[2134, [T(2, 2), 5]]], False, '연산 코드가 바뀜')
    same([[1, [T(13, 1)]]], [[1, [T(13, 2)], ], [3, []]], False, '연산이 하나 늘어남')
    same([[2133, [T(2, 0), 1]]], [[2133, [T(2, 0), 2]]], False, '종류 없는 자리의 정수는 이름으로 풀지 않음(값 변경으로 봄)')
    # 순서 검사
    o = order_check({'script': ['a', 'foo']}, {'script': ['a', 'x', 'foo']})
    assert o['script']['moved'] == [(1, 'foo', 'x')], o
    o = order_check({'script': ['a', 'foo']}, {'script': ['a', 'foo', 'z']})
    assert o['script']['moved'] == [], o
    ok += 2
    print(f'자기 시험 통과 {ok}건')


if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == '--selftest':
        selftest()
        sys.exit(0)
    A, B, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
    R = compare(A, B)
    os.makedirs(os.path.dirname(os.path.abspath(OUT)), exist_ok=True)
    with open(OUT, 'w', encoding='utf-8', newline='\n') as fh:
        fh.write(report(R, A, B))
    if '--json' in sys.argv:
        with open(sys.argv[sys.argv.index('--json') + 1], 'w', encoding='utf-8', newline='\n') as fh:
            json.dump(R, fh, ensure_ascii=False, indent=1, default=str)
    n = sum(len(r['changed']) for r in R['files'].values())
    gone = sum(len(r['only_a']) for r in R['files'].values())
    mv = sum(len(o['moved']) for o in R['order'].values())
    print(f'뜻이 달라진 기존 레코드 {n}, 없어진 레코드 {gone}, 자리가 바뀐 이름 {mv}, 줄 단위 파일 {len(R["raw"])}')
