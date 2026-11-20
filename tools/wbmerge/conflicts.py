"""충돌 레코드(양쪽이 다르게 바꾼 스크립트)를 연산 단위 3-way 비교."""
import difflib
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from wbfmt import read_lines, parse_block, load_names, TAG_NAMES, TAG_SHIFT, IDX_MASK

BASE = r"E:\SteamLibrary\steamapps\workshop\content\48700\875202420"
MODS = r"E:\SteamLibrary\steamapps\common\MountBlade Warband\Modules"
I = os.path.join(MODS, "Prophesy of Pendor Immersive")
U = os.path.join(MODS, "Prophesy of Pendor Unified")
NAMES = {d: load_names(d) for d in (BASE, I, U)}


def scripts(d):
    L = read_lines(os.path.join(d, 'scripts.txt'))
    out = {}
    for k in range(2, len(L) - 1):
        if L[k].endswith(' -1') and ' ' not in L[k][:-3]:
            ops, _ = parse_block(L[k + 1].split(), 0)
            out[L[k][:-3]] = ops
    return out


def sym(d, ops):
    """연산을 이름 기반 문자열로(ID 차이 무시)."""
    nm = NAMES[d]
    res = []
    for opc, args in ops:
        a2 = []
        for a in args:
            t = a >> TAG_SHIFT if a > 0 else 0
            if t in TAG_NAMES and TAG_NAMES[t] in nm:
                lst = nm[TAG_NAMES[t]]; i = a & IDX_MASK
                a2.append(lst[i] if i < len(lst) else f'{TAG_NAMES[t]}#{i}')
            elif t == 17:
                a2.append(f'L{a & IDX_MASK}')
            elif t == 1:
                a2.append(f'reg{a & IDX_MASK}')
            else:
                a2.append(str(a))
        res.append(f'{opc}(' + ','.join(a2) + ')')
    return res


SB, SI, SU = scripts(BASE), scripts(I), scripts(U)
targets = sys.argv[1:] or ['game_start', 'game_get_party_prisoner_limit', 'party_calculate_loot', 'center_get_food_store_limit',
                           'siege_move_archers_to_archer_positions', 'spawn_errant_knights', 'pop2_location_improvements']
for t in targets:
    b, i, u = sym(BASE, SB[t]), sym(I, SI[t]), sym(U, SU[t])
    print(f'\n######## {t}  base {len(b)} / I {len(i)} / U {len(u)} ops')
    for name, x in (('I', i), ('U', u)):
        sm = difflib.SequenceMatcher(a=b, b=x, autojunk=False)
        for tag, a0, a1, b0, b1 in sm.get_opcodes():
            if tag == 'equal':
                continue
            print(f'  [{name}] {tag} base[{a0}:{a1}] -> [{b0}:{b1}]')
            for s in b[a0:a1][:6]:
                print(f'      - {s[:150]}')
            for s in x[b0:b1][:8]:
                print(f'      + {s[:150]}')
            if b1 - b0 > 8:
                print(f'      + ... ({b1 - b0} ops)')
