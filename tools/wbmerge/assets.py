"""통합 모듈 폴더 조립: I 모듈 복사 → U 쪽 리소스 병합 → 병합 txt 덮어쓰기 → module.ini 3-way 병합.

사용: py -I -X utf8 assets.py <병합 txt 폴더> <대상 모듈 폴더>
"""
import filecmp
import hashlib
import json
import os
import shutil
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from diff3 import merge3

TXT = sys.argv[1]; DST = sys.argv[2]
BASE = r"E:\SteamLibrary\steamapps\workshop\content\48700\875202420"
MODS = r"E:\SteamLibrary\steamapps\common\MountBlade Warband\Modules"
DI = os.path.join(MODS, "Prophesy of Pendor Immersive")
DU = os.path.join(MODS, "Prophesy of Pendor Unified")          # 자산(Enhanced·휘파람 등) 출처
SCR = r"C:\Users\deepe\AppData\Local\Temp\claude\c4d082b6e5ee521e\dc6d8a75-ebcc-4a7c-84f4-6f3dc78d9b44\scratchpad\ex"
POPOT = os.path.join(SCR, "popot", "Optimized Textures")        # 두 모듈 공통 적용분
FONT = os.path.join(BASE, "_README_POP", "OPTIONAL_FONT_ENG")
ENH_INI = os.path.join(SCR, "enhanced", "module.ini")            # 병종 트리 모드 제외한 순수 Enhanced 설정
log = {'from_U_new': [], 'from_U_changed': [], 'both_changed_keep_I': [], 'ini': []}

if os.path.exists(DST):
    raise SystemExit(f'대상 폴더가 이미 있음: {DST}')


def h(p):
    with open(p, 'rb') as f:
        return hashlib.sha1(f.read()).hexdigest()


def base_asset(rel):
    """두 모듈이 출발한 기준본: 폰트 > 최적화 텍스처 > 워크숍 원본."""
    for root, sub in ((FONT, rel), (POPOT, rel[len('Textures\\'):] if rel.startswith('Textures\\') else None), (BASE, rel)):
        if sub and os.path.exists(os.path.join(root, sub)):
            return os.path.join(root, sub)
    return None


# 1) I 모듈 전체 복사
shutil.copytree(DI, DST)
# 2) U 쪽 자산 병합 (txt 루트 파일과 module.ini 제외)
for root, _, files in os.walk(DU):
    for fn in files:
        src = os.path.join(root, fn); rel = os.path.relpath(src, DU)
        if os.sep not in rel and (fn.endswith('.txt') or fn == 'module.ini'):
            continue
        dst = os.path.join(DST, rel)
        if not os.path.exists(dst):
            os.makedirs(os.path.dirname(dst), exist_ok=True); shutil.copy2(src, dst); log['from_U_new'].append(rel); continue
        if filecmp.cmp(src, dst, shallow=False):
            continue
        b = base_asset(rel)
        bh = h(b) if b else None
        if bh is not None and h(dst) == bh:            # I는 기준본 그대로, U만 변경
            shutil.copy2(src, dst); log['from_U_changed'].append(rel)
        else:
            log['both_changed_keep_I'].append(rel)
# 3) 병합 txt 덮어쓰기
for fn in os.listdir(TXT):
    if fn.endswith('.txt'):
        shutil.copy2(os.path.join(TXT, fn), os.path.join(DST, fn))
# 4) module.ini 3-way (줄 단위, 충돌 시 I)
rd = lambda p: [x.rstrip() for x in open(p, 'rb').read().decode('latin-1').split('\r\n')]
cf = []
mi = merge3(rd(os.path.join(BASE, 'module.ini')), rd(os.path.join(DI, 'module.ini')), rd(ENH_INI), cf, 'module.ini')
# A안 트윅 이식분과 무관한 키는 위 결과 그대로. 병합 결과 키 중복 확인
keys = {}
for ln in mi:
    s = ln.split('#', 1)[0].strip()
    if '=' in s and not s.startswith('load_'):
        k = s.split('=', 1)[0].strip(); keys.setdefault(k, []).append(s)
dups = {k: v for k, v in keys.items() if len(v) > 1}
with open(os.path.join(DST, 'module.ini'), 'wb') as f:
    f.write('\r\n'.join(mi).encode('latin-1'))
log['ini'] = {'conflicts_keep_I': [str(c[:2]) + ' I=' + str(c[4]) + ' U=' + str(c[5]) for c in cf], 'duplicate_keys': dups}
with open(os.path.join(DST, '_merge_assets_log.json'), 'w', encoding='utf-8') as f:
    json.dump(log, f, ensure_ascii=False, indent=1)
print(f"U 신규 자산 {len(log['from_U_new'])}, U 변경 채택 {len(log['from_U_changed'])}, 양쪽 변경→I {len(log['both_changed_keep_I'])}")
print('  양쪽 변경:', log['both_changed_keep_I'][:30])
print('  ini 충돌:', log['ini']['conflicts_keep_I']); print('  ini 중복 키:', dups)
