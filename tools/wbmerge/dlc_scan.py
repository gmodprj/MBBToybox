"""Napoleonic Wars / Viking Conquest 모듈 구성 측정과 Complete 대비 충돌 가능성 검토."""
import os
import re
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from wbfmt import read_lines, load_names

G = r"E:\SteamLibrary\steamapps\common\MountBlade Warband"
MODS = os.path.join(G, "Modules")
C = os.path.join(MODS, "Prophesy of Pendor Complete")
DLC = {'NW': os.path.join(MODS, "Napoleonic Wars"), 'VC': os.path.join(MODS, "Viking Conquest")}


def size_mb(d, sub):
    p = os.path.join(d, sub); t = 0
    for r, _, fs in os.walk(p):
        t += sum(os.path.getsize(os.path.join(r, f)) for f in fs)
    return t / 1048576


def ini(d):
    out = {}; res = []
    for ln in read_lines(os.path.join(d, 'module.ini')):
        s = ln.split('#', 1)[0].strip()
        if '=' in s:
            k, v = [x.strip() for x in s.split('=', 1)]
            if k.startswith('load_'):
                res.append((k, v))
            else:
                out[k] = v
    return out, res


def actions_count(d):
    L = read_lines(os.path.join(d, 'actions.txt'))
    return int(L[0].split()[-1]) if L and L[0].split()[-1].isdigit() else len([x for x in L if x and not x.startswith(' ')])


cini, cres = ini(C)
cnames = load_names(C)
cbrf = {f.lower() for f in os.listdir(os.path.join(C, 'Resource'))}
for tag, d in DLC.items():
    print(f'=================== {tag}: {d}')
    files = sorted(os.listdir(d))
    print('파일:', [f for f in files if not os.path.isdir(os.path.join(d, f))][:60])
    for sub in ('Resource', 'Textures', 'SceneObj', 'Sounds', 'Music', 'Data'):
        if os.path.isdir(os.path.join(d, sub)):
            print(f'  {sub}: {size_mb(d, sub):.0f} MB, {len(os.listdir(os.path.join(d, sub)))} 항목')
    try:
        n = load_names(d)
        print('  개수:', {k: len(v) for k, v in n.items()})
    except Exception as e:
        print('  이름 목록 로드 실패:', e); n = None
    di, dres = ini(d)
    diff = {k: (cini.get(k), v) for k, v in di.items() if cini.get(k) != v and k not in ('module_name',)}
    print('  module.ini 설정 차이(Complete, DLC):', diff)
    mod_res = [v for k, v in dres if k == 'load_mod_resource']
    print(f'  load_mod_resource {len(mod_res)}개, Complete와 같은 이름 brf {len([v for v in mod_res if v.lower() + ".brf" in cbrf])}개')
    try:
        print('  actions(애니메이션) 수: DLC', actions_count(d), '/ Complete', actions_count(C))
    except Exception as e:
        print('  actions 읽기 실패', e)
    if n:
        for k in ('itm', 'trp', 'script', 'mst', 'menu', 'qst'):
            same = set(n[k]) & set(cnames[k])
            print(f'  {k}: DLC {len(n[k])}, Complete와 같은 이름 {len(same)}')
        # 아이템 종류 분포
        L = read_lines(os.path.join(d, 'item_kinds1.txt'))
        types = {}
        for ln in L:
            if ln.startswith(' itm_'):
                t = ln.split()
                try:
                    flags = int(t[6 + 2 * (int(t[3]) - 1)]) if False else None
                except Exception:
                    flags = None
        # 단순 키워드로 장비 계열 추정
        kw = {'musket': 0, 'rifle': 0, 'pistol': 0, 'bayonet': 0, 'cannon': 0, 'shield': 0, 'sword': 0, 'axe': 0, 'spear': 0, 'helmet': 0, 'mail': 0, 'horse': 0, 'ship': 0, 'uniform': 0, 'coat': 0}
        for nm in n['itm']:
            for k_ in kw:
                if k_ in nm.lower():
                    kw[k_] += 1
        print('  아이템 이름 키워드:', kw)
        print('  병종 예시:', n['trp'][:3], '...', [x for x in n['trp'] if re.search(r'(guard|infantry|hussar|huscarl|berserk|lancer|grenadier|archer|bowman)', x)][:12])
