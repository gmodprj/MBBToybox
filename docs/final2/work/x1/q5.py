# G1a 코덱스 L05: 닿기 어려운 상태 가운데 코드로 정할 수 있는 것(규율 세력, 공성탑 거점, 계획 수 문턱)
# 사용: py -I -X utf8 q5.py <tools/wbmerge> <모듈 폴더>
import os, sys
sys.path.insert(0, sys.argv[1]); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sem_diff as S
from wbfmt import load_names
from sigs import SIG, OPCODE_MASK
D = sys.argv[2]; names = load_names(D)
opname = {k: (v[0] if isinstance(v, (tuple, list)) else str(v)) for k, v in SIG.items()}
nm = lambda o: ('neg|' if o & 0x80000000 else '') + ('or|' if o & 0x40000000 else '') + opname.get(o & OPCODE_MASK, str(o & OPCODE_MASK))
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
def show(a):
    if isinstance(a, tuple): return a[-1] if a[0] != '#u' else a[2]
    if isinstance(a, int) and a > 0 and (a >> 56) == 17: return f'loc{a & 0xffff}'
    if isinstance(a, int) and a > 0 and (a >> 56) == 1: return f'reg{a & 0xffff}'
    return str(a)
def ctx(kind, path, b, i, before=6, after=2):
    print(f'  [{kind}] {path[:70]} #{i}')
    for j in range(max(0, i - before), min(len(b), i + after + 1)):
        print('     ', '>' if j == i else ' ', nm(b[j][0]), ' '.join(show(a) for a in b[j][1]))
print('== 1. g_disciplined_faction을 쓰는 곳')
n = 0
for kind, path, b in blocks:
    for i, (opc, args) in enumerate(b):
        if nm(opc).endswith('assign') and args and isinstance(args[0], tuple) and args[0][-1] == 'g_disciplined_faction':
            n += 1
            if n <= 6: ctx(kind, path, b, i, 14, 1)
print('  쓰는 곳', n)
print('== 2. 공성탑 임무로 가는 메뉴 선택지')
for kind, path, b in blocks:
    for i, (opc, args) in enumerate(b):
        if any(isinstance(a, tuple) and a[-1] == 'mst_castle_attack_walls_belfry' for a in args) and kind in ('menu', 'script'):
            ctx(kind, path, b, i, 8, 1)
print('== 3. 거점 슬롯 27(공성탑)을 1로 두는 곳')
hit = []
for kind, path, b in blocks:
    for i, (opc, args) in enumerate(b):
        if nm(opc) == 'party_set_slot' and len(args) == 3 and args[1] == 27 and args[2] == 1:
            hit.append(show(args[0]))
print('  ', len(hit), sorted(set(hit)))
print('== 4. ip_deploy_tiers')
for kind, path, b in blocks:
    if kind == 'script' and path == 'ip_deploy_tiers':
        for opc, args in b: print('     ', nm(opc), ' '.join(show(a) for a in args))
