# X-Q3: 번호가 밀리는 종류(빠른 문자열·스크립트·화면)의 번호를 세이브에 남는 값(전역 변수·슬롯)에 담는 곳을 찾는다
# 사용: py -I -X utf8 q3.py <tools/wbmerge> <모듈 폴더> <fin7 모듈 폴더>
import collections, os, sys
sys.path.insert(0, sys.argv[1]); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sem_diff as S
from wbfmt import load_names
from sigs import SIG, OPCODE_MASK, param_kinds
D, OLD = sys.argv[2], sys.argv[3]
names = load_names(D); old = load_names(OLD)
moved = {k: {n for i, n in enumerate(old[k]) if i < len(names[k]) and names[k][i] != n} | (set(names[k]) - set(old[k])) for k in ('qstr', 'script', 'prsnt')}
opname = {}
for k, v in SIG.items():
    opname[k] = v[0] if isinstance(v, (tuple, list)) else str(v)
def nm(opc):
    return opname.get(opc & OPCODE_MASK, str(opc & OPCODE_MASK))
recs = []
for n, ops in S.parse_scripts(D, names).items(): recs.append(('script', n, ops))
def add(kind, name, ops): recs.append((kind, name, ops))
P = S.parse_presentations(D, names)
for n, v in P.items():
    for t in (v if isinstance(v, (list, tuple)) else [v]): recs.append(('prsnt', n, t))
M = S.parse_menus(D, names); MT = S.parse_mt(D, names); C = S.parse_conv(D, names)
T1 = S.parse_trigger_file(D, 'triggers.txt', names, 3); T2 = S.parse_trigger_file(D, 'simple_triggers.txt', names, 1)
def walk(obj, path, out):
    # 기호화된 연산 열 ((opc, (args...)), ...)을 찾아 낸다
    if isinstance(obj, tuple) and obj and all(isinstance(x, tuple) and len(x) == 2 and isinstance(x[0], int) and isinstance(x[1], tuple) for x in obj):
        out.append((path, obj)); return
    if isinstance(obj, dict):
        for k, v in obj.items(): walk(v, f'{path}/{k}' if path else str(k), out)
    elif isinstance(obj, (list, tuple)):
        for i, v in enumerate(obj): walk(v, path, out)
blocks = []
for kind, obj in (('script', S.parse_scripts(D, names)), ('prsnt', P), ('menu', M), ('mst', MT), ('conv', C), ('trigger', T1), ('simple_trigger', T2)):
    o = []; walk(obj, '', o); blocks += [(kind, p, b) for p, b in o]
print('연산 블록', len(blocks), '연산', sum(len(b) for _, _, b in blocks))
def is_var(a): return isinstance(a, tuple) and a[0] == 'var'
def is_local(a): return isinstance(a, int) and a > 0 and (a >> 56) == 17
def lit(a, kinds=('qstr', 'prsnt', 'script')):
    if isinstance(a, tuple) and a[0] in kinds: return (a[0], a[1])
    if isinstance(a, tuple) and a[0] == '#u' and a[1] in kinds: return (a[1], a[2])
    return None
store, indirect = [], []
for kind, path, b in blocks:
    loc = {}
    for opc, args in b:
        n = nm(opc); ks = param_kinds(opc) or []
        # (1) 번호를 값으로 담는 곳
        if n in ('assign', 'store_add', 'val_add') and len(args) >= 2:
            v = lit(args[1])
            if v:
                if is_var(args[0]): store.append((kind, path, n, args[0][1], v))
                elif is_local(args[0]): loc[args[0]] = v
        if 'set_slot' in n and len(args) >= 3:
            v = lit(args[-1]) or (loc.get(args[-1]) if is_local(args[-1]) else None)
            if v: store.append((kind, path, n, f'slot {args[-2]}', v))
        # (2) 변수에 든 번호로 부르는 곳
        for j, a in enumerate(args):
            if j < len(ks) and ks[j] in ('script', 'prsnt') and (is_var(a) or is_local(a)):
                indirect.append((kind, path, n, a[1] if is_var(a) else 'local', ks[j]))
print('\n== 번호를 전역 변수·슬롯에 담는 곳', len(store))
c = collections.Counter((s[4][0], s[4][1] in moved[s[4][0]]) for s in store); print(dict(c))
for s in store:
    if s[4][1] in moved[s[4][0]] or s[4][0] != 'qstr':
        print('  ', s[0], s[1][:60], s[2], s[3], s[4][0], s[4][1], '(밀림)' if s[4][1] in moved[s[4][0]] else '')
print('\n== 변수에 든 번호로 스크립트·화면을 부르는 곳', len(indirect))
c = collections.Counter((x[0], x[1].split('/')[0][:40], x[2], x[3], x[4]) for x in indirect)
for k, v in sorted(c.items()): print('  ', v, k)
