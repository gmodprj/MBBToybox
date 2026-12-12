# NFR-C01 확인: finish_quest·fail_quest 스크립트 호출 수와 succeed_quest·end_quest·fail_quest·abort_quest 호출 수
import os, sys, collections
sys.path.insert(0, sys.argv[1]); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sem_diff as S
from wbfmt import load_names
from sigs import SIG, OPCODE_MASK
D = sys.argv[2]; names = load_names(D)
opname = {k: (v[0] if isinstance(v, (tuple, list)) else str(v)) for k, v in SIG.items()}
def walk(obj, path, out):
    if isinstance(obj, tuple) and obj and all(isinstance(x, tuple) and len(x) == 2 and isinstance(x[0], int) and isinstance(x[1], tuple) for x in obj):
        out.append((path, obj)); return
    if isinstance(obj, dict):
        for k, v in obj.items(): walk(v, f'{path}/{k}' if path else str(k), out)
    elif isinstance(obj, (list, tuple)):
        for v in obj: walk(v, path, out)
blocks = []
for kind, obj in (('script', S.parse_scripts(D, names)), ('prsnt', S.parse_presentations(D, names)), ('menu', S.parse_menus(D, names)), ('mst', S.parse_mt(D, names)),
                  ('conv', S.parse_conv(D, names)), ('trigger', S.parse_trigger_file(D, 'triggers.txt', names, 3)), ('simple', S.parse_trigger_file(D, 'simple_triggers.txt', names, 1))):
    o = []; walk(obj, '', o); blocks += [(kind, p, b) for p, b in o]
c = collections.Counter(); where = collections.defaultdict(collections.Counter)
WANT = ('finish_quest', 'fail_quest', 'succeed_quest', 'end_quest', 'abort_quest', 'nfr_quest', 'cancel_quest', 'complete_quest', 'conclude_quest')
for kind, path, b in blocks:
    for opc, args in b:
        n = opname.get(opc & OPCODE_MASK, '')
        if n == 'call_script' and args and isinstance(args[0], tuple) and args[0][-1] in WANT:
            c['call ' + args[0][-1]] += 1; where['call ' + args[0][-1]][kind] += 1
        elif n in WANT:
            c['op ' + n] += 1; where['op ' + n][kind] += 1
for k in sorted(c): print(k, c[k], dict(where[k]))
sc = S.parse_scripts(D, names)
for s in ('finish_quest', 'fail_quest', 'succeed_quest', 'end_quest', 'abort_quest'):
    if s in sc: print('script', s, len(sc[s]), [(opname.get(o & OPCODE_MASK, o), [a[-1] if isinstance(a, tuple) else a for a in ar]) for o, ar in sc[s][:6]])
