"""9~18단계만 다시 만든다(전체 빌드 없이 txt만, 약 1분). 리팩토링·화면 수정의 바이트 비교용.

사용: py -I -X utf8 tools/wbmerge/chain.py <새 출력 폴더> [--keep] [--compare <모듈 txt 폴더>]
입력: build/txt(4b단계 txt), build/pandol_overlay(8단계 오버레이), 설치된 모듈의 module.ini·languages·Data·Resource(읽기만).
단계: 8 오버레이 → 9 PCTF → 10 pandol 기능 → 10b 머리 → 11 Tweaks → 12 UIS → 14 latefix → 15 쿠알리스 → 16 OSO → 17 OMCS → 18 DFES.
배치 파일(*_layout.json)은 바꾸지 않는다(--update-layout을 주지 않음). 설치는 하지 않는다."""
import argparse
import os
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
GAME = r'E:\SteamLibrary\steamapps\common\MountBlade Warband\Modules\Prophesy of Pendor Complete'
STEPS = [('08_icons', 'wbmerge/ui_icons.py'), ('09_pctf', 'pctf/core_patch.py'), ('10_features', 'wbmerge/port_features.py'), ('10b_hair', 'wbmerge/port_skin_hair.py'), ('11_tweaks', 'wbmerge/ptw_tweaks.py'),
         ('12_uis', 'wbmerge/uis_patch.py'), ('14_latefix', None), ('15_qualis', 'wbmerge/qualis_stack.py'), ('16_oso', 'wbmerge/oso_patch.py'), ('17_omcs', 'wbmerge/omcs_patch.py'), ('18_dfes', 'wbmerge/dfes_patch.py')]


def py(script, *args):
    r = subprocess.run([sys.executable, '-I', '-X', 'utf8', os.path.join(ROOT, 'tools', script), *args], capture_output=True, text=True, encoding='utf-8')
    if r.returncode:
        raise SystemExit(f'{script} 실패\n{r.stdout[-2000:]}\n{r.stderr[-2000:]}')
    return r.stdout


def overlay_files(src, dst):
    """src 아래 파일을 dst에 덮는다(txt·ini·languages만)."""
    n = 0
    for base, _, files in os.walk(src):
        rel = os.path.relpath(base, src)
        if rel.split(os.sep)[0] not in ('.', 'languages'):
            continue
        for f in files:
            if f.endswith(('.txt', '.ini', '.csv')):
                os.makedirs(os.path.join(dst, rel), exist_ok=True); shutil.copyfile(os.path.join(base, f), os.path.join(dst, rel, f)); n += 1
    return n


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('out'); ap.add_argument('--compare'); a = ap.parse_args()
    if os.sep + 'modules' + os.sep in os.path.abspath(a.out).lower() + os.sep:
        raise SystemExit('출력은 Modules 밖')
    os.makedirs(a.out)
    M = os.path.join(a.out, 'module'); os.makedirs(M)
    overlay_files(GAME, M)                                              # languages·module.ini(8단계 뒤 바뀌지 않는 것)
    for f in os.listdir(M):
        if f.endswith('.txt'):
            os.remove(os.path.join(M, f))
    overlay_files(os.path.join(ROOT, 'build', 'txt'), M); overlay_files(os.path.join(ROOT, 'build', 'pandol_overlay', 'files'), M)
    shutil.rmtree(os.path.join(M, 'languages', 'ko'), ignore_errors=True)
    for d in ('Data', 'Resource', 'Textures'):                          # 단계들이 읽기만 하는 큰 폴더는 이어 붙인다
        subprocess.run(['cmd', '/c', 'mklink', '/J', os.path.join(M, d), os.path.join(GAME, d)], check=True, stdout=subprocess.DEVNULL)
    try:
        for name, script in STEPS:
            o = os.path.join(a.out, name)
            if script is None:
                shutil.copytree(os.path.join(M, 'languages', 'en'), os.path.join(M, 'languages', 'ko'))      # 13단계
                py('wbmerge/latefix.py', M)
            else:
                py(script, M, o); overlay_files(o, M)
            if name[:2] in ('15', '16', '17'):      # 단계 시험의 입력
                b = os.path.join(a.out, 'base' + name[:2]); os.makedirs(b); overlay_files(M, b)
            print(' ', name, flush=True)
    finally:
        for d in ('Data', 'Resource', 'Textures'):
            subprocess.run(['cmd', '/c', 'rmdir', os.path.join(M, d)], stdout=subprocess.DEVNULL)
    # 설치본 module.ini에만 있는 자원 줄(예: oso_meshes.py가 설치 때 더한 oso_ui)은 이 출력에 없다. 출력의 module.ini를 그대로 설치하지 말 것(OSO_20, 2026-12-03)
    res = lambda p: [x.strip() for x in open(p, encoding='utf-8', errors='replace') if x.strip().startswith('load_mod_resource')]  # noqa: E731
    miss = [x for x in res(os.path.join(GAME, 'module.ini')) if x not in res(os.path.join(M, 'module.ini'))]
    if miss:
        print('  주의: 설치본 module.ini에 있고 출력에 없는 자원 줄', miss, '- module.ini는 설치본에 새 줄만 더할 것')
    if a.compare:
        bad = [f for f in sorted(os.listdir(M)) if f.endswith('.txt') and open(os.path.join(M, f), 'rb').read() != open(os.path.join(a.compare, f), 'rb').read()]
        print('다른 txt', len(bad), bad)


if __name__ == '__main__':
    main()
