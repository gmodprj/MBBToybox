# G1b 판정용 확인 모음. 사용: py -I -X utf8 q8.py <tools/wbmerge> <모듈>
#  (1) RTC-C01: 전장 지휘가 붙은 전투 템플릿마다 deathcam_on을 읽는 원본 트리거 수
#  (2) X-C01: dpl_order_ai 본문, calculate_troop_ai가 npc_decision_checklist_party_ai를 부르는가, omcs 스크립트 가운데 calculate_troop_ai를 부르는 것
#  (3) OSO2-C01: copy_complete_troop 본문과 그것을 부르는 곳, wse_savegame_loaded 끝의 호출 차례
import os, sys, collections
sys.path.insert(0, sys.argv[1]); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sem_diff as S
from wbfmt import load_names
from sigs import SIG, OPCODE_MASK
D = sys.argv[2]
names = load_names(D)
opname = {k: (v[0] if isinstance(v, (tuple, list)) else str(v)) for k, v in SIG.items()}
nm = lambda o: ('neg|' if o & 0x80000000 else '') + ('or|' if o & 0x40000000 else '') + opname.get(o & OPCODE_MASK, str(o & OPCODE_MASK))
def show(a):
    if isinstance(a, tuple): return str(a[-1] if a[0] != '#u' else a[2])
    if isinstance(a, int) and a > 0 and (a >> 56) == 17: return f'loc{a & 0xffff}'
    if isinstance(a, int) and a > 0 and (a >> 56) == 1: return f'reg{a & 0xffff}'
    return str(a)
line = lambda op: nm(op[0]) + ' ' + ' '.join(show(a) for a in op[1])
def blocks_of(tr):
    out = []
    def walk(o):
        if isinstance(o, tuple) and o and all(isinstance(x, tuple) and len(x) == 2 and isinstance(x[0], int) and isinstance(x[1], tuple) for x in o): out.append(o); return
        if isinstance(o, dict):
            for v in o.values(): walk(v)
        elif isinstance(o, (list, tuple)):
            for v in o: walk(v)
    walk(tr); return out
mt = S.parse_mt(D, names)
print('== (1) 템플릿별: 전장 지휘 트리거 / deathcam_on 읽는 트리거 / deathcam_on 쓰는 트리거')
for m, rec in mt.items():
    rtc = rd = wrn = 0
    for tr in rec['tr']:
        txt = [line(op) for b in blocks_of(tr) for op in b]
        if any('rtc_' in x for x in txt): rtc += 1; continue
        if any(x.split()[0].endswith('eq') and 'deathcam_on' in x for x in txt): rd += 1
        if any(x.startswith('assign') and 'deathcam_on' in x.split()[1:2] for x in txt): wrn += 1
    if rtc: print(f'  {m}: rtc {rtc}, 읽기 {rd}, 쓰기 {wrn}, 트리거 {len(rec["tr"])}')
sc = S.parse_scripts(D, names)
def body(n):
    v = sc[n]; b = blocks_of(v); return b[0] if b else ()
print('== (2) dpl_order_ai')
for i, op in enumerate(body('dpl_order_ai')): print(f'  @{i} {line(op)}')
for n in ('calculate_troop_ai',):
    print(f'  {n} 호출:', [line(op) for op in body(n) if nm(op[0]).endswith('call_script')])
print('  calculate_troop_ai를 부르는 omcs 스크립트:', [k for k in sc if k.startswith('omcs_') and any(nm(op[0]).endswith('call_script') and show(op[1][0]) == 'calculate_troop_ai' for op in body(k))])
print('  npc_decision_checklist_party_ai를 부르는 스크립트:', [k for k in sc if any(nm(op[0]).endswith('call_script') and show(op[1][0]) == 'npc_decision_checklist_party_ai' for op in body(k))])
print('  npc_decision_checklist_party_ai 끝 3연산:', [line(op) for op in body('npc_decision_checklist_party_ai')[-3:]])
print('== (3) copy_complete_troop')
for i, op in enumerate(body('copy_complete_troop')): print(f'  @{i} {line(op)}')
print('  부르는 스크립트:', collections.Counter(k for k in sc for op in body(k) if nm(op[0]).endswith('call_script') and show(op[1][0]) == 'copy_complete_troop'))
b = body('wse_savegame_loaded'); print('  wse_savegame_loaded 연산', len(b))
calls = [(i, line(op)) for i, op in enumerate(b) if nm(op[0]).endswith('call_script')]
print('  끝쪽 호출:', calls[-14:])
i0 = next(i for i, x in calls if 'oso_ck_bonus' in x)
print('  oso_ck_bonus 뒤 연산:'); [print(f'    @{i} {line(b[i])}') for i in range(i0, min(len(b), i0 + 40))]
