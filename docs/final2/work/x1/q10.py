# 20단계가 더한 영주 구간 판정(is_between x <P0> <P1>)마다, 같은 블록에서 같은 변수에 영주 표시 검사(troop_slot_eq x 2 2)가 있는지 센다.
# 사용: py -I -X utf8 q10.py <tools/wbmerge> <모듈> [자세히=1]
import os, sys, collections
sys.path.insert(0, sys.argv[1]); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sem_diff as S
from wbfmt import load_names
from sigs import SIG, OPCODE_MASK
D = sys.argv[2]; names = load_names(D)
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
P0 = 'trp_dpl_h_'
cnt = collections.Counter(); rows = []
for kind, obj in (('script', S.parse_scripts(D, names)), ('prsnt', S.parse_presentations(D, names)), ('menu', S.parse_menus(D, names)), ('mst', S.parse_mt(D, names)),
                  ('conv', S.parse_conv(D, names)), ('trigger', S.parse_trigger_file(D, 'triggers.txt', names, 3)), ('simple', S.parse_trigger_file(D, 'simple_triggers.txt', names, 1))):
    o = []; walk(obj, '', o)
    for p, b in o:
        for i, op in enumerate(b):
            if not nm(op[0]).endswith('is_between') or len(op[1]) < 3: continue
            if not show(op[1][1]).startswith(P0): continue
            x = show(op[1][0]); neg = nm(op[0]).startswith('neg')
            # 같은 블록에서 같은 변수의 슬롯 2 검사(= 2, 영주)를 찾는다
            chk = [j for j, q in enumerate(b) if nm(q[0]).split('|')[-1] in ('troop_slot_eq', 'troop_slot_ge') and len(q[1]) >= 3 and show(q[1][0]) == x and show(q[1][1]) == '2' and show(q[1][2]) == '2']
            near = [j for j in chk if -12 <= j - i <= 25]
            key = (kind, 'neg' if neg else 'pos', 'near' if near else ('block' if chk else 'none'))
            cnt[key] += 1
            rows.append((key, p, i, line(op), [j - i for j in chk][:4]))
for k in sorted(cnt): print(k, cnt[k])
if len(sys.argv) > 3:
    for key, p, i, l, c in rows:
        if key[2] == sys.argv[3]: print(key[0], key[1], p[:60], f'@{i}', l, c)
# 덧붙임: DFES 영웅 구간(H0~H1) 판정 가운데 바로 뒤(긍정) 또는 같은 블록(부정)에 P 구간 판정이 없는 곳
import dfes_ranges as DR
tn = names['trp'] if isinstance(names, dict) else None
h0, h1 = (tn[DR.H0], tn[DR.H1]) if tn else (None, None)
miss = collections.Counter(); ex = []
for kind, obj in (('script', S.parse_scripts(D, names)), ('prsnt', S.parse_presentations(D, names)), ('menu', S.parse_menus(D, names)), ('mst', S.parse_mt(D, names)),
                  ('conv', S.parse_conv(D, names)), ('trigger', S.parse_trigger_file(D, 'triggers.txt', names, 3)), ('simple', S.parse_trigger_file(D, 'simple_triggers.txt', names, 1))):
    o = []; walk(obj, '', o)
    for p, b in o:
        for i, op in enumerate(b):
            if not nm(op[0]).endswith('is_between') or len(op[1]) < 3 or show(op[1][1]) != h0 or show(op[1][2]) != h1: continue
            x = show(op[1][0])
            has = any(nm(q[0]).endswith('is_between') and show(q[1][0]) == x and show(q[1][1]).startswith(P0) for q in b[max(0, i - 30):i + 31])
            miss[(kind, nm(op[0]).rsplit('|', 1)[0] if '|' in nm(op[0]) else 'plain', has)] += 1
            if not has: ex.append((kind, p[:70], i, line(op)))
print('H 구간 판정', h0, h1)
for k in sorted(miss): print(k, miss[k])
for e in ex[:40]: print('  P 없음:', *e)
