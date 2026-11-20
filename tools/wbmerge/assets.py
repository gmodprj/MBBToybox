"""통합 모듈 폴더 조립: I 모듈 복사 → U 쪽 리소스 병합 → 병합 txt 덮어쓰기 → module.ini 3-way 병합.

사용: py -I -X utf8 assets.py <병합 txt 폴더> <대상 모듈 폴더> <I 모듈 폴더> <U 모듈 폴더> <최적화 텍스처 폴더> <로그 json>
- I·U는 각각 "원본 + 공식 설치 순서"로 조립한 모듈 폴더(빌드 스크립트가 build\ 에 만듦)
- 자산 기준본: 폰트(OPTIONAL_FONT_ENG) > PoP 최적화 텍스처 > 워크숍 원본 (두 입력이 공통으로 출발한 상태)
- module.ini: 원본/I/U 3-way, 충돌 시 I. 같은 설정 줄이 두 번 생기면 뒤의 것을 지움
"""
import filecmp
import hashlib
import json
import os
import shutil
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from diff3 import merge3

TXT, DST, DI, DU, POPOT, LOGF = sys.argv[1:7]
BASE = r"E:\SteamLibrary\steamapps\workshop\content\48700\875202420"
FONT = os.path.join(BASE, "_README_POP", "OPTIONAL_FONT_ENG")
ENH_INI = os.path.join(DU, "module.ini")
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
# 같은 설정 줄(키=값 동일)이 양쪽 추가로 두 번 생긴 경우, I보다 많이 생긴 뒤쪽 줄을 제거
from collections import Counter
i_cnt = Counter(x.split('#', 1)[0].strip() for x in rd(os.path.join(DI, 'module.ini')))
seen = Counter(); removed = []; mi2 = []
for ln in mi:
    s = ln.split('#', 1)[0].strip()
    if s and '=' in s:
        seen[s] += 1
        if seen[s] > max(1, i_cnt[s]):
            removed.append(s); continue
    mi2.append(ln)
mi = mi2; log['ini_removed_duplicates'] = removed
keys = {}
for ln in mi:
    s = ln.split('#', 1)[0].strip()
    if '=' in s and not s.startswith('load_'):
        k = s.split('=', 1)[0].strip(); keys.setdefault(k, []).append(s)
dups = {k: v for k, v in keys.items() if len(v) > 1}
with open(os.path.join(DST, 'module.ini'), 'wb') as f:
    f.write('\r\n'.join(mi).encode('latin-1'))
log['ini'] = {'conflicts_keep_I': [str(c[:2]) + ' I=' + str(c[4]) + ' U=' + str(c[5]) for c in cf], 'duplicate_keys': dups}
with open(LOGF, 'w', encoding='utf-8') as f:
    json.dump(log, f, ensure_ascii=False, indent=1)
print(f"U 신규 자산 {len(log['from_U_new'])}, U 변경 채택 {len(log['from_U_changed'])}, 양쪽 변경→I {len(log['both_changed_keep_I'])}")
print('  양쪽 변경:', log['both_changed_keep_I'][:30])
print('  ini 충돌:', log['ini']['conflicts_keep_I']); print('  ini 중복 키(원본 유래):', dups); print('  ini 중복 줄 제거:', removed)
