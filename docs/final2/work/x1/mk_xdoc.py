# X 1항 결과를 work/X_DIFF.md로 묶는다. 사용: py -I -X utf8 mk_xdoc.py <결과 폴더> <문서 경로>
import json
import os
import re
import sys

OUT, DOC = sys.argv[1], sys.argv[2]
summ = json.load(open(os.path.join(OUT, 'summary.json'), encoding='utf-8'))
fin_md = open(os.path.join(OUT, 'sem_fin7_base18.md'), encoding='utf-8').read()
attrib = open(os.path.join(OUT, 'old_attrib.md'), encoding='utf-8').read().strip()
multi = open(os.path.join(OUT, 'multi.md'), encoding='utf-8').read().strip()
newcnt = open(os.path.join(OUT, 'new_counts.md'), encoding='utf-8').read().strip()
nmulti = multi.count('\n') - 1
n2 = sum(1 for ln in multi.splitlines()[2:] if ln.split(' | ')[2].count(',') >= 1)
order_tbl = fin_md.split('## 1. 이름 목록의 순서(세이브 호환)')[1].split('## 2.')[0].strip()
# 긴 칸은 줄인다
rows = []
for ln in order_tbl.splitlines():
    c = ln.split(' | ')
    if len(c) == 4 and len(c[3]) > 200:
        c[3] = c[3][:200].rsplit(',', 1)[0] + ' … |'
    rows.append(' | '.join(c))
order_tbl = '\n'.join(rows)

NAMES = {'19_rtc': '19 전장 지휘', '20_dpl': '20 외교', '21_menu': '21 야영 메뉴', '22_sai': '22 병사 AI', '23_nfr': '23 중립 국가'}
new = []
for stage, files in summ.items():
    new += [f'### {NAMES[stage]} (`{ {"19_rtc": "base18", "20_dpl": "base19", "21_menu": "base20", "22_sai": "base21", "23_nfr": "base22"}[stage] }` → `{stage}`)', '',
            '| 파일 | 덧붙은 줄 | 기존 줄을 건드린 묶음 | 건드린 기존 레코드 |', '| --- | --- | --- | --- |']
    for f, r in files.items():
        if 'only' in r:
            new.append(f'| `{f}` | (출력에만 있음) | | |')
            continue
        labels = []
        for h in r['hunks']:
            lb = re.sub(r'@\d+$', '', h['label'])
            if lb not in labels:
                labels.append(lb)
        cell = ', '.join(f'`{x}`' for x in labels[:60]) + (f' … 모두 {len(labels)}개' if len(labels) > 60 else '')
        new.append(f'| `{f}` | {r["appended"]} | {len(r["hunks"])} | {cell or "없음"} |')
    new.append('')

doc = f"""# X 1항: 뜻이 바뀐 기존 레코드 (fin7 → er2)

Dec 11, 2026 · @claude

`fin7` 뒤에 생성기가 **기존 레코드**를 어디서 바꿨는지를 가려낸 결과다. 새 레코드(목록 끝에 덧붙은 것)는 세지 않는다. 기준점은 Warband 1.174 + WSE2 x64 + PoP 3.9.5 Complete, 견준 빌드는 `build\\fin7`(2026-12-05)과 `build\\final2\\base`(커밋 `d68b01c`의 생성기로 다시 만든 것, txt가 설치본 `build\\er2\\module`과 같음), 기준일 2026-12-11. 이 표의 레코드는 모두 범위 원장의 어느 줄로 설명돼야 하고, 설명되지 않는 것은 지적이다.

## 1. 방법

| 대상 | 방법 | 도구 |
| --- | --- | --- |
| 새 단계(19~23) | 단계 입력 폴더와 출력 폴더를 줄 단위로 견줌. 파일 끝에 덧붙은 줄과 머리의 개수 줄을 빼고 남는 묶음이 그 단계가 고친 기존 레코드 | `stage_diff.py` |
| 옛 단계(9~18) | `fin7\\module` ↔ `base\\base18`. 참조 번호를 이름으로 풀어(태그 붙은 피연산자, 연산 시그니처로 가린 태그 없는 ID, 대화 화자, 전투 템플릿 출현 아이템) 같은 이름의 레코드끼리 견줌. 연산이 없는 자료 파일·csv·ini는 줄 단위 | `sem_diff.py`(`wbfmt.py`·`sigs.py` 사용, 기호화는 `merge.py`와 같은 방식) |
| 처음 달라지는 단계 | 두 빌드의 단계 폴더(`09_pctf`~`base17`)를 차례로 같은 방법으로 견줘, 레코드가 처음 달라지는 단계를 붙임 | `attrib.py` |

비교기의 확인.

| 확인 | 결과 |
| --- | --- |
| 자기 시험(`sem_diff.py --selftest`) | 12건 통과. 같아야 하는 사례 4(태그 붙은 참조·태그 없는 `call_script` 인자·전역 변수 번호·목록 끝 표식이 밀린 것), 달라야 하는 사례 6(같은 번호가 다른 레코드를 가리킴, 상수 값·연산 코드·연산 수가 바뀜, 종류 없는 자리의 정수), 순서 검사 2 |
| 같은 폴더끼리(`base18` ↔ `base18`) | 차이 0 |
| 두 방법의 맞대기(`base18` → `19_rtc`) | 줄 단위 비교와 뜻 비교가 같은 레코드를 짚음: 스크립트 3, 화면 1(`prsnt_mod_options`), 전투 템플릿 9, 메뉴 4(줄 단위 비교는 이웃한 두 메뉴를 한 묶음으로 셈) |
| 가르지 못한 차이 | 없음(옛 단계 비교에서 뜻이 달라진 기존 레코드 46개. 그만두는 기준 200개에 못 미침) |

## 2. 새 단계가 건드린 기존 레코드

뜻 비교(`sem_diff.py`, 단계 앞뒤의 쌓인 상태끼리)로 센 것. 줄 단위 비교의 '묶음'은 한 레코드 안의 떨어진 줄을 따로 세므로 수가 다르다.

{newcnt}

아래는 줄 단위 비교(`stage_diff.py`)가 짚은 레코드 이름이다.

{chr(10).join(new)}
## 3. 옛 단계에서 뜻이 달라진 기존 레코드

### 3-1. 이름 목록의 순서

{order_tbl}

- 세이브에 번호로 남는 종류(전역 변수, 병종, 아이템, 세력, 퀘스트, 부대 틀, 부대, 장면)는 자리가 그대로다. 전역 변수의 182개는 채움 칸의 이름이 바뀐 것이다: `ptw_pad_45`~`52` 8칸이 Tweaks의 새 변수가 됐고, `omcs_pad_0`~`43` 자리 44칸이 OSO의 새 변수가 되면서 남은 채움 칸 130개의 이름 번호가 당겨졌다(개수 2,716은 그대로).
- 빠른 문자열·스크립트·화면은 각 단계가 자기 출력 끝에 덧붙이므로 뒤 단계의 것이 밀린다(세이브에 번호로 남지 않는 종류). 이 종류의 번호를 세이브 변수나 슬롯에 담는 곳은 없다(4절 X-Q3).

### 3-2. 달라진 레코드와 처음 달라지는 단계

{attrib}

### 3-3. 옛 단계가 새로 건드린 원본 레코드

9단계 앞 상태(`build\\txt` + 오버레이의 txt)와 견줘, `fin7` 때는 원본 그대로였는데 지금은 옛 단계(9~18)가 고치는 원본 레코드는 3개다: `count_mission_casualties_from_agents`·`party_give_xp_and_gold`(11단계 Tweaks), `prepare_dummy_and_wardrobe_for_upgrade`(16단계 OSO). 옛 단계가 고치는 기존 레코드는 모두 492개(`fin7` 때 489개)이고, 고치다가 원본으로 돌아간 것은 없다.

### 3-4. 여러 단계가 고친 기존 레코드

새 단계(19~23)가 고친 기존 레코드 가운데 다른 단계도 고치는 것 {nmulti}개(새 단계 둘 이상이 고친 것 {n2}개). 적용 순서와 `expect` 검사를 G1b의 X 2항에서 본다.

{multi}

## 4. G1b에서 확인할 것

| # | 확인할 것 | 까닭 |
| --- | --- | --- |
| X-Q1 | 3-2의 레코드가 모두 원장 줄로 설명되는가 | 설명되지 않는 변경은 지적 |
| X-Q2 | (G1a에서 풀림) `wse_savegame_loaded`가 14단계(latefix)에서 달라진 것으로 나온 까닭 | 옛 세이브 변수 옮기기 묶음(연산 195개)은 두 빌드에서 번호까지 같다(`q2.py`로 대조). 비우는 자리 1672~1679의 변수 이름이 채움 칸에서 Tweaks의 새 변수로 바뀌어 이름 비교에서만 다르게 보였다. 남는 확인: 표식이 1인 세이브(2026-11-28 뒤)에서 그 8칸이 0으로 시작해도 새 변수의 기본값이 맞는지(MISC) |
| X-Q3 | (G1a에서 풀림) 빠른 문자열·스크립트·화면의 번호를 세이브에 남는 값(전역 변수, 슬롯)에 담는 곳 | 기준 빌드의 끝 모듈 전체(연산 블록 10,947개, 연산 329,228개)를 훑었다(`q3.py`). 번호를 전역 변수·슬롯에 담는 곳은 원본의 `g_presentation_next_presentation`(원본 화면 `prsnt_custom_banner`·`prsnt_marshall_selection`, 자리 그대로) 18곳뿐이고, 빠른 문자열 번호를 담는 곳과 변수에 든 번호로 스크립트를 부르는 곳은 0이다. 번호가 밀려도 옛 세이브가 엉뚱한 것을 가리킬 길이 없다 |
| X-Q4 | 같은 원본을 여러 단계가 고친 곳(2절에서 두 단계 이상에 나오는 레코드: 전투 템플릿 9개, `prsnt_mod_options`, `count_mission_casualties_from_agents`, 야영·만남 메뉴 등)의 적용 순서와 `expect` | 계획 2절 X 2항 |
| X-Q5 | `module_controls_template.ini`가 `fin7`에는 없고 지금은 체인의 첫 상태부터 있다 | `chain.py`가 설치된 모듈의 ini·`languages`를 받아 시작한다(`overlay_files(GAME, M)`, txt만 지움). 설치본에 따라 체인 출력이 달라질 수 있는 경로이므로, 19단계가 이미 설치된 파일을 다루는 방식과 전체 빌드에서의 처리를 본다(BLD·RTC) |
| X-Q6 | 20단계가 고친 기존 스크립트 82묶음·대화 45묶음·단순 트리거 19묶음이 모두 의도한 갈고리인가 | 외교 단계의 원본 훅이 가장 넓다 |

## 출처

- 비교 도구: `x1/`(`stage_diff.py`, `sem_diff.py`, `attrib.py`, `multi.py`, `q2.py`, `q3.py`, `q5.py`, `cmp_full.py`, `mk_xdoc.py`. `tools/wbmerge`의 `wbfmt.py`·`sigs.py`를 쓴다). 원자료는 `build\\final2\\x1\\out\\`(git 제외)
- 기호화 방식: `tools/wbmerge/merge.py`, `tools/wbmerge/wbfmt.py`, `tools/wbmerge/sigs.py`
- 계획: `../01_PLAN.md` 2절 X 1항
"""
os.makedirs(os.path.dirname(DOC), exist_ok=True)
with open(DOC, 'w', encoding='utf-8', newline='\n') as fh:
    fh.write(doc)
print('OK', len(doc))
