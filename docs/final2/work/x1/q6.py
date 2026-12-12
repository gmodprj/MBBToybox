# RTC-C03 확인: trp_player 슬롯 206을 쓰는 곳과 읽는 곳. 사용: py -I -X utf8 q6.py <tools/wbmerge> <모듈> [슬롯]
import os, sys, collections
sys.path.insert(0, sys.argv[1]); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sem_diff as S
from wbfmt import load_names
from sigs import SIG, OPCODE_MASK
D = sys.argv[2]; SL = int(sys.argv[3]) if len(sys.argv) > 3 else 206
names = load_names(D)
opname = {k: (v[0] if isinstance(v, (tuple, list)) else str(v)) for k, v in SIG.items()}
nm = lambda o: ('neg|' if o & 0x80000000 else '') + ('or|' if o & 0x40000000 else '') + opname.get(o & OPCODE_MASK, str(o & OPCODE_MASK))
def walk(obj, path, out):
    if isinstance(obj, tuple) and obj and all(isinstance(x, tuple) and len(x) == 2 and isinstance(x[0], int) and isinstance(x[1], tuple) for x in obj):
        out.append((path, obj)); return
    if isinstance(obj, dict):
        for k, v in obj.items(): walk(v, f'{path}/{k}' if path else str(k), out)
    elif isinstance(obj, (list, tuple)):
        for v in obj: walk(v, path, out)
def show(a):
    if isinstance(a, tuple): return a[-1] if a[0] != '#u' else a[2]
    if isinstance(a, int) and a > 0 and (a >> 56) == 17: return f'loc{a & 0xffff}'
    if isinstance(a, int) and a > 0 and (a >> 56) == 1: return f'reg{a & 0xffff}'
    return str(a)
blocks = []
for kind, obj in (('script', S.parse_scripts(D, names)), ('prsnt', S.parse_presentations(D, names)), ('menu', S.parse_menus(D, names)), ('mst', S.parse_mt(D, names)),
                  ('conv', S.parse_conv(D, names)), ('trigger', S.parse_trigger_file(D, 'triggers.txt', names, 3)), ('simple', S.parse_trigger_file(D, 'simple_triggers.txt', names, 1))):
    o = []; walk(obj, '', o); blocks += [(kind, p, b) for p, b in o]
wr = []; rd = collections.Counter()
for kind, path, b in blocks:
    for i, (opc, args) in enumerate(b):
        n = nm(opc)
        if 'troop' in n and 'slot' in n and len(args) >= 2 and show(args[0]) in ('trp_player', '0') and args[1] == SL:
            if n.endswith('troop_set_slot'):
                wr.append((kind, path, i, ' '.join(show(a) for a in args), [nm(b[j][0]) + ' ' + ' '.join(show(a) for a in b[j][1]) for j in range(max(0, i - 3), i)]))
            else:
                rd[(kind, path.split('/')[0], n, ' '.join(show(a) for a in args[2:]))] += 1
print('쓰는 곳', len(wr))
for w in wr: print('  ', w[0], w[1][:60], '#%d' % w[2], '|', w[3], '| 앞:', ' ; '.join(w[4]))
print('읽는 곳', sum(rd.values()))
for k, v in sorted(rd.items()): print('  ', v, k)
