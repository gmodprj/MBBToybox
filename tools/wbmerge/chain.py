"""8(오버레이 덮기)·8b~26단계를 다시 만든다. 리팩토링·화면 수정의 바이트 비교용.

사용: py -I -X utf8 tools/wbmerge/chain.py <새 출력 폴더> [--compare <모듈 폴더>]
입력: build/txt(4b단계 txt), build/pandol_overlay(8단계 오버레이), 설치된 모듈의 module.ini·languages·Data·Resource·Textures(읽기만).
      설치본에서 받는 것: module.ini와 languages(en은 오버레이가 덮고 ko는 13단계가 다시 만든다. 남는 것은 다른 언어 폴더). module_controls*.ini는 받지 않는다(19단계가 새로 쓴다).
단계: 8 오버레이 → 8b 화면 아이콘 → 9 PCTF → 10 pandol 기능 → 10b 머리 → 11 Tweaks → 12 UIS → 13 ko 복사 → 14 latefix → 15 쿠알리스
      → 16 OSO → 16b OSO 줄 버튼 메시 → 17 OMCS → 18 DFES → 19 전장 지휘 → 20 외교 → 21 야영 행동 메뉴 정리 → 22 병사 AI → 23 중립 국가 모집 → 24 메뉴 묶기 → 25 공성전 맵 → 26 기사단 지도 깃발.
출력: <출력>/<단계 이름>(단계마다), <출력>/module(쌓인 모듈), <출력>/base10b·base11·base12·base14·base15·base16·base17·base18·base19·base20·base21·base22·base23·base24(그 단계까지 적용한 상태 = 다음 단계 시험의 입력).
기사단 PNG 원본 19개는 build/order_banners/png에서 읽는다. <출력>/module의 Data·Resource·Textures는 게임 폴더로 이은 연결이라 쓰지 않고, 끝나면 푼다.
25단계의 Data·SceneObj와 26단계의 기사단 Resource·Textures는 연결을 푼 뒤 <출력>/module에 옮긴다.
끝에서 validate.py를 한 번 돌린다. 전체 빌드와 다른 점: 단계마다 검증하지 않고 --update-layout을 주지 않는다.
--compare는 루트 txt·ini와 languages를 견줘 다른 파일과 한쪽에만 있는 파일을 찍는다(module.ini 제외).
배치 파일(*_layout.json)은 바꾸지 않는다. 결과가 배치 파일과 다르면 그 단계가 멈춘다. 설치는 하지 않는다. 출력의 module.ini는 설치용이 아니다."""
import argparse
import os
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
GAME = r'E:\SteamLibrary\steamapps\common\MountBlade Warband\Modules\Prophesy of Pendor Complete'
STEPS = [('08_icons', 'wbmerge/ui_icons.py'), ('09_pctf', 'pctf/core_patch.py'), ('10_features', 'wbmerge/port_features.py'), ('10b_hair', 'wbmerge/port_skin_hair.py'), ('11_tweaks', 'wbmerge/ptw_tweaks.py'),
         ('12_uis', 'wbmerge/uis_patch.py'), ('14_latefix', None), ('15_qualis', 'wbmerge/qualis_stack.py'), ('16_oso', 'wbmerge/oso_patch.py'),
         # 16b: build_complete.ps1과 같은 자리(16단계 바로 뒤), 같은 인자(<모듈> <출력>). module.ini에 load_mod_resource = oso_ui, 출력 폴더에 Resource/oso_ui.brf
         ('16b_oso_meshes', 'wbmerge/oso_meshes.py'), ('17_omcs', 'wbmerge/omcs_patch.py'), ('18_dfes', 'wbmerge/dfes_patch.py'), ('19_rtc', 'wbmerge/rtc_patch.py'), ('20_dpl', 'wbmerge/dpl_patch.py'),
         ('21_menu', 'wbmerge/camp_menu.py'),      # 2026-12-07 야영 행동 메뉴 정리
         ('22_sai', 'wbmerge/sai_patch.py'),       # 2026-12-08 병사 AI 개선
         ('23_nfr', 'wbmerge/nfr_patch.py'),       # 2026-12-09 중립 국가 지위·모집
         ('24_group', 'wbmerge/menu_group.py'),    # 2026-12-12 도시·모드 기능 메뉴 묶기
         ('25_psos', 'wbmerge/psos_patch.py'),
         ('26_banners', 'wbmerge/order_banners.py')]
BASES = {'10b_hair': 'base10b', '11_tweaks': 'base11', '12_uis': 'base12', '14_latefix': 'base14', '15_qualis': 'base15', '16b_oso_meshes': 'base16', '17_omcs': 'base17', '18_dfes': 'base18', '19_rtc': 'base19', '20_dpl': 'base20', '21_menu': 'base21', '22_sai': 'base22', '23_nfr': 'base23', '24_group': 'base24'}      # 이 단계 뒤의 모듈을 단계 시험의 입력으로 남긴다
LINKS = ('Data', 'Resource', 'Textures')      # 단계들이 읽기만 하는 큰 폴더는 게임 폴더로 이어 붙인다(junction)


def py(script, *args):
    r = subprocess.run([sys.executable, '-I', '-X', 'utf8', os.path.join(ROOT, 'tools', script), *args], capture_output=True, text=True, encoding='utf-8')
    if r.returncode:
        raise SystemExit(f'{script} 실패\n{r.stdout[-2000:]}\n{r.stderr[-2000:]}')
    return r.stdout


def notes(name, text):
    """성공한 단계가 찍은 주의·경고 줄을 단계 이름과 함께 보인다(나머지 출력은 버린다, 2차 BLD-C02)."""
    for x in text.splitlines():
        if x.lstrip().startswith(('주의', '경고')):
            print(f'  {name}: {x.strip()}', flush=True)


def scope(d):
    """체인이 옮기고 견주는 범위(루트와 languages 아래의 txt·ini·csv)의 상대 경로."""
    for base, _, files in os.walk(d):
        rel = os.path.relpath(base, d)
        if rel.split(os.sep)[0] in ('.', 'languages'):
            yield from (os.path.normpath(os.path.join(rel, f)) for f in files if f.endswith(('.txt', '.ini', '.csv')))


def overlay_files(src, dst):
    """src 아래 파일을 dst에 덮는다(txt·ini·languages만)."""
    n = 0
    for f in scope(src):
        to = os.path.join(dst, f); os.makedirs(os.path.dirname(to), exist_ok=True); shutil.copyfile(os.path.join(src, f), to); n += 1
    return n


def drop_installed(M):
    """설치본에서 받은 첫 상태에서 이 체인이 다시 만드는 루트 파일(txt, module_controls*.ini)을 지운다(2차 BLD-C09)."""
    for f in os.listdir(M):
        if f.endswith('.txt') or (f.startswith('module_controls') and f.endswith('.ini')):
            os.remove(os.path.join(M, f))


def compare_dirs(a, b):
    """두 모듈 폴더의 (내용이 다른 것, a에만 있는 것, b에만 있는 것). 범위는 scope, 설치용이 아닌 루트 module.ini는 뺀다(2차 BLD-C05)."""
    A, B = ({f for f in scope(d) if f != 'module.ini'} for d in (a, b))
    raw = lambda d, f: open(os.path.join(d, f), 'rb').read()  # noqa: E731
    return sorted(f for f in A & B if raw(a, f) != raw(b, f)), sorted(A - B), sorted(B - A)


ASSETS = ('Data', 'SceneObj')      # 25단계가 txt 밖에 만드는 폴더


def copy_assets(src, M, folders=ASSETS):
    """연결을 푼 모듈 폴더에 지정한 단계의 자원 폴더를 옮긴다. 연결이 남아 있으면 게임 폴더에 쓰게 되므로 멈춘다."""
    for d in folders:
        to = os.path.join(M, d)
        if os.path.lexists(to):
            raise SystemExit(f'{to}가 이미 있다(연결이 풀리지 않았을 수 있다)')
        os.makedirs(to)
        for f in os.listdir(os.path.join(src, d)):
            shutil.copyfile(os.path.join(src, d, f), os.path.join(to, f))


def drop_links(M):
    """연결 폴더를 푼다. rmdir은 재귀가 아니라 연결만 지운다(대상인 게임 폴더는 그대로). 풀리지 않은 경로를 돌려준다."""
    left = []
    for d in LINKS:
        p = os.path.join(M, d)
        if os.path.lexists(p):
            subprocess.run(['cmd', '/c', 'rmdir', p], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        if os.path.lexists(p):
            left.append(p)
    return left


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('out'); ap.add_argument('--compare'); a = ap.parse_args(); a.out = os.path.abspath(a.out)      # mklink는 / 경로를 받지 않는다
    if os.sep + 'modules' + os.sep in os.path.abspath(a.out).lower() + os.sep:
        raise SystemExit('출력은 Modules 밖')
    if a.compare and not os.path.isdir(a.compare):
        raise SystemExit(f'비교 폴더 없음: {a.compare}')
    os.makedirs(a.out)
    M = os.path.join(a.out, 'module'); os.makedirs(M)
    # 받는 것: module.ini와 languages(en은 오버레이가 덮고 ko는 13단계가 다시 만든다. 남는 것은 다른 언어 폴더).
    # module_controls*.ini는 받지 않는다(19단계가 새로 쓴다)
    overlay_files(GAME, M); drop_installed(M)
    overlay_files(os.path.join(ROOT, 'build', 'txt'), M); overlay_files(os.path.join(ROOT, 'build', 'pandol_overlay', 'files'), M)
    shutil.rmtree(os.path.join(M, 'languages', 'ko'), ignore_errors=True)
    left = []
    try:                                                                # 연결을 만드는 데서 실패해도 만든 것은 푼다
        for d in LINKS:
            subprocess.run(['cmd', '/c', 'mklink', '/J', os.path.join(M, d), os.path.join(GAME, d)], check=True, stdout=subprocess.DEVNULL)
        for name, script in STEPS:
            o = os.path.join(a.out, name)
            if script is None:
                en, ko = (os.path.join(M, 'languages', x) for x in ('en', 'ko')); os.makedirs(ko)      # 13단계: 전체 빌드와 같이 csv만
                for f in os.listdir(en):
                    if f.endswith('.csv'):
                        shutil.copyfile(os.path.join(en, f), os.path.join(ko, f))
                notes(name, py('wbmerge/latefix.py', M))
            else:
                notes(name, py(script, M, o)); overlay_files(o, M)
            if name in BASES:      # 단계 시험의 입력
                b = os.path.join(a.out, BASES[name]); os.makedirs(b); overlay_files(M, b)
            print(' ', name, flush=True)
    finally:
        left = drop_links(M)
        if left:      # 앞에서 난 오류에 가려지지 않게 여기서도 알린다
            print('오류: 연결 폴더가 풀리지 않았다', left, file=sys.stderr, flush=True)
    if left:
        raise SystemExit(f'연결 폴더가 남았다: {left}. 이 출력 폴더를 재귀 삭제하지 말 것(연결 대상인 게임 폴더가 지워진다). cmd /c rmdir <경로>로 연결만 풀 것')
    copy_assets(os.path.join(a.out, '25_psos'), M)
    copy_assets(os.path.join(a.out, '26_banners'), M, ('Resource', 'Textures'))
    py('wbmerge/validate.py', M); print('  validate 통과', flush=True)
    # 설치본 module.ini에만 있는 자원 줄이 있으면 알린다(자원 줄 순서도 설치본과 다를 수 있다). 출력의 module.ini를 그대로 설치하지 말 것(OSO_20, 2026-12-03)
    res = lambda p: [x.strip() for x in open(p, encoding='utf-8', errors='replace') if x.strip().startswith('load_mod_resource')]  # noqa: E731
    plain = lambda p: [x.strip() for x in open(p, encoding='utf-8', errors='replace') if x.strip().startswith('load_resource')]  # noqa: E731
    more = [x for x in plain(os.path.join(M, 'module.ini')) if x not in plain(os.path.join(GAME, 'module.ini'))]
    if more:
        print('  주의: 설치본 module.ini에 없는 게임 본체 자원 줄', more, '- 설치 때 이 줄을 설치본에 더할 것')
    miss = [x for x in res(os.path.join(GAME, 'module.ini')) if x not in res(os.path.join(M, 'module.ini'))]
    if miss:
        print('  주의: 설치본 module.ini에 있고 출력에 없는 자원 줄', miss, '- module.ini는 설치본에 새 줄만 더할 것')
    if a.compare:
        diff, only_m, only_c = compare_dirs(M, a.compare); txt = [f for f in diff if f.endswith('.txt') and os.sep not in f]; rest = [f for f in diff if f not in txt]
        for label, fs in (('다른 txt', txt), ('다른 ini·languages', rest), ('출력에만', only_m), ('비교 폴더에만', only_c)):
            print(label, len(fs), fs)


if __name__ == '__main__':
    main()
