"""병합 전 진단: 이름 목록 관계, 신규 이름 충돌, 위치 기반 파일 차이."""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from wbfmt import load_names, read_lines

BASE = r"E:\SteamLibrary\steamapps\workshop\content\48700\875202420"
MODS = r"E:\SteamLibrary\steamapps\common\MountBlade Warband\Modules"
I = os.path.join(MODS, "Prophesy of Pendor Immersive")
U = os.path.join(MODS, "Prophesy of Pendor Unified")

nb, ni, nu = load_names(BASE), load_names(I), load_names(U)


def prefix(a, b):
    k = 0
    while k < min(len(a), len(b)) and a[k] == b[k]:
        k += 1
    return k


print("== ID 목록: 원본/I/U 개수, 원본과 공통 접두, 신규 이름 위치")
for k in nb:
    b, i, u = nb[k], ni[k], nu[k]
    pi, pu = prefix(b, i), prefix(b, u)
    newi = [x for x in i if x not in set(b)]
    newu = [x for x in u if x not in set(b)]
    both = [x for x in newu if x in set(newi)]
    lost_i = [x for x in b if x not in set(i)]
    lost_u = [x for x in b if x not in set(u)]
    flag = '' if (pi == len(b) or not newi) and (pu == len(b) or not newu) else '  <-- 중간 삽입/순서 변경'
    print(f"{k:7} base {len(b):5} I {len(i):5} U {len(u):5} | 접두 I {pi:5} U {pu:5} | 신규 I {len(newi):3} U {len(newu):3} 공통 {len(both):3} | 삭제 I {len(lost_i)} U {len(lost_u)}{flag}")
    if both:
        print(f"         공통 신규: {both[:12]}")
    if lost_i or lost_u:
        print(f"         삭제 I: {lost_i[:6]}  U: {lost_u[:6]}")

print("\n== 위치 기반/기타 파일: U가 원본과 다른 txt")
for f in sorted(os.listdir(BASE)):
    if not f.endswith('.txt'):
        continue
    fb = read_lines(os.path.join(BASE, f))
    fu = read_lines(os.path.join(U, f)) if os.path.exists(os.path.join(U, f)) else None
    fi = read_lines(os.path.join(I, f)) if os.path.exists(os.path.join(I, f)) else None
    norm = lambda L: [x.rstrip() for x in L] if L is not None else None
    cu = norm(fu) != norm(fb); ci = norm(fi) != norm(fb)
    if cu or ci:
        print(f"  {f:24} U변경 {str(cu):5} I변경 {str(ci):5}  줄수 base {len(fb)} I {len(fi) if fi else '-'} U {len(fu) if fu else '-'}")
