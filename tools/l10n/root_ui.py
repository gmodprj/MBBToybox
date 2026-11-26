"""게임 본체 languages\\ko(한국어 언어)의 엔진 UI 문구(ui.csv·uimain.csv·wse2.csv·hints.csv)를 조립한다.

배경(2026-11-26 실측, WSE2 x64): 게임 언어가 en이면 엔진은 ui.csv·uimain.csv 키(시작 메뉴·옵션·지도 버튼 등)에 내장 영어를 쓰고
본체·모듈의 en 파일을 화면에 쓰지 않는다(wse2.csv만 읽음). 그래서 모듈 languages\\en\\ui.csv의 한국어(pandol 번역)가 나오지 않았다.
언어를 ko로 두면(AppData\\Roaming\\Mount&Blade Warband WSE2\\language.txt) 본체 languages\\ko와 모듈 languages\\ko를 읽는다.
모듈 ko는 빌드 13단계(tools\\build_complete.ps1)가 en을 복사해 만든다.

사용: py -I -X utf8 root_ui.py <본체 원본 en 폴더> <모듈 en 폴더> <출력 폴더>
설치: 출력 폴더의 csv 4개를 <게임>\\languages\\ko\\에 복사. 본체 en은 바꾸지 않는다(다른 모듈은 en으로 그대로 쓴다).
- 키 순서·개수는 본체 원본 그대로. 값은 모듈 ui.csv·uimain.csv의 같은 키, wse2.csv는 tools/l10n/wse2_ko.csv(직접 번역)를 우선한다.
- 서식(%d·%s·%%·\\n·<c=...>·{***})이 원문과 다르거나 글꼴(한글 완성형 2,350자 + ASCII)에 없는 문자가 있으면 그 줄은 원문을 쓰고 보고한다.
- 런처 글꼴에 한글이 없어 uimain.csv(런처 문구), 런처가 쓰는 ui.csv 4개(Options·Exit·Save·Cancel)와 WSE2 소리 필터 3개는 원문(영어)을 둔다.
- hints.csv는 모듈 hints.csv(한국어)를 그대로 쓴다.
- 출력은 UTF-8(BOM), LF. 공식 다국어 파일(languages\\cns)과 같은 BOM 방식.
"""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'wbmerge'))
from pf_settings import font_ok  # noqa: E402

FILES = ('ui.csv', 'uimain.csv', 'wse2.csv')
# 런처(mb_warband_wse2.exe)는 같은 언어 폴더를 읽지만 글꼴에 한글이 없어 한 글자가 '.'로 나온다(2026-11-26 사용자 화면).
# uimain.csv는 런처 전용 문구(설정·확인·취소·인증 등)라 원문을 두고, 런처 설정 창에 나오는 WSE2 소리 필터 3개도 원문을 둔다.
LAUNCHER_FILES = ('uimain.csv',)
# 런처가 ui.csv에서 쓰는 키(2026-11-26 런처 화면 시험): 설정(Options)·나가기(Exit)·저장(Save)·취소(Cancel). 게임 안 같은 문구도 영어가 된다.
LAUNCHER_KEYS = ('ui_sound_occlusion_filter', 'ui_sound_hrtf_filter', 'ui_sound_distance_filter',
                 'ui_options', 'ui_exit', 'ui_save', 'ui_cancel')
FMT = re.compile(r'%%|%[ds]|\\n|<c=0x[0-9A-Fa-f]+>|</c>|\{\*\*\*\}')


def load(path):
    """(키 순서 목록, 키 -> 값). 처음 나온 값을 쓴다(엔진과 같게)."""
    order, d = [], {}
    with open(path, encoding='utf-8-sig') as f:
        for ln in f:
            ln = ln.rstrip('\r\n')
            if '|' not in ln:
                continue
            k, v = ln.split('|', 1)
            if k not in d:
                order.append(k); d[k] = v
    return order, d


def write(path, order, d):
    with open(path, 'w', encoding='utf-8-sig', newline='\n') as fo:
        fo.write('\n'.join(f'{k}|{d[k]}' for k in order) + '\n')


def build(orig, module, out):
    mod = {}
    for f in ('uimain.csv', 'ui.csv'):
        p = os.path.join(module, f)
        if os.path.exists(p):
            mod.update(load(p)[1])
    wse = load(os.path.join(HERE, 'wse2_ko.csv'))[1]
    os.makedirs(out, exist_ok=True)
    report = {}
    for f in FILES:
        order, en = load(os.path.join(orig, f))
        src = {} if f in LAUNCHER_FILES else dict(mod)
        if f == 'wse2.csv':
            src.update(wse)
        for k in LAUNCHER_KEYS:
            src.pop(k, None)
        res, done, kept, bad = {}, 0, 0, []
        for k in order:
            v = src.get(k)
            if v is None or v == en[k]:
                v = en[k]; kept += 1
            elif sorted(FMT.findall(v)) != sorted(FMT.findall(en[k])) or not font_ok(v):
                bad.append(k); v = en[k]
            else:
                done += 1
            res[k] = v
        write(os.path.join(out, f), order, res)
        report[f] = dict(keys=len(order), korean=done, english=kept, rejected=bad)
    order, hints = load(os.path.join(module, 'hints.csv'))
    bad = [k for k in order if not font_ok(hints[k])]
    write(os.path.join(out, 'hints.csv'), order, hints)
    report['hints.csv'] = dict(keys=len(order), korean=len(order) - len(bad), english=0, rejected=bad)
    return report


def main():
    if len(sys.argv) != 4:
        print(__doc__); sys.exit(2)
    rep = build(*sys.argv[1:])
    for f, r in rep.items():
        print(f'{f}: 키 {r["keys"]}, 한국어 {r["korean"]}, 원문 유지 {r["english"]}, 거부 {len(r["rejected"])} {r["rejected"][:20]}')
    if any(r['rejected'] for r in rep.values()):
        sys.exit(1)


if __name__ == '__main__':
    main()
