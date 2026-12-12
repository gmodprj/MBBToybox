# 스크립트를 부르는 곳을 종류별로 찾고 본문을 보여 준다. 사용: py -I -X utf8 q9.py <tools/wbmerge> <모듈> <스크립트> [본문도=1]
import os, sys
sys.path.insert(0, sys.argv[1]); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sem_diff as S
from wbfmt import load_names
from sigs import SIG, OPCODE_MASK
D, T = sys.argv[2], sys.argv[3]
names = load_names(D)
opname = {k: (v[0] if isinstance(v, (tuple, list)) else str(v)) for k, v in SIG.items()}
nm = lambda o: ('neg|' if o & 0x80000000 else '') + ('or|' if o & 0x40000000 else '') + opname.get(o & OPCODE_MASK, str(o & OPCODE_MASK))
def show(a):
    if isinstance(a, tuple): return str(a[-1] if a[0] != '#u' else a[2])
    if isinstance(a, int) and a > 0 and (a >> 56) == 17: return f'loc{a & 0xffff}'
    if isinstance(a, int) and a > 0 and (a >> 56) == 1: return f'reg{a & 0xffff}'
    return str(a)
line = lambda op: nm(op[0]) + ' ' + ' '.join(show(a) for a in op[1])
def walk(obj, path, out):
    if isinstance(obj, tuple) and obj and all(isinstance(x, tuple) and len(x) == 2 and isinstance(x[0], int) and isinstance(x[1], tuple) for x in obj):
        out.append((path, obj)); return
    if isinstance(obj, dict):
        for k, v in obj.items(): walk(v, f'{path}/{k}' if path else str(k), out)
    elif isinstance(obj, (list, tuple)):
        for k, v in enumerate(obj): walk(v, f'{path}#{k}', out)
for kind, obj in (('script', S.parse_scripts(D, names)), ('prsnt', S.parse_presentations(D, names)), ('menu', S.parse_menus(D, names)), ('mst', S.parse_mt(D, names)),
                  ('conv', S.parse_conv(D, names)), ('trigger', S.parse_trigger_file(D, 'triggers.txt', names, 3)), ('simple', S.parse_trigger_file(D, 'simple_triggers.txt', names, 1))):
    o = []; walk(obj, '', o)
    for p, b in o:
        if kind == 'script' and p.split('#')[0].split('/')[0] == T and len(sys.argv) > 4:
            print('== 본문', p); [print(f'  @{i} {line(op)}') for i, op in enumerate(b)]
        for i, op in enumerate(b):
            if nm(op[0]).endswith('call_script') and show(op[1][0]) == T:
                print(kind, p[:70], f'@{i}', '| 앞:', ' ; '.join(line(b[j]) for j in range(max(0, i - 4), i)), '|', line(op))
