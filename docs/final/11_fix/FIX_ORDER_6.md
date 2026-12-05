# 수정 지시서 6 — 재확인 뒤에 남은 다섯 건

Dec 05, 2026 · @claude

수정 지시서 4(DSN-41)와 수정 지시서 2(문서 정정)를 재확인한 뒤에 남은 것을 모았다. 게임에 나가는 글 두 건(1절)과 주석·문서 세 건(2절)이다. 기준점은 Warband 1.174 + WSE2 x64 + PoP 3.9.5 Complete, 기준 빌드 `build\ps3`, 앞 빌드 `build\fin4c`, 기준일 2026-12-05.

## 0. 범위와 규칙

- 이 지시서(FIX_ORDER_6)의 다섯 항목만 수행한다. 끝나면 보고하고 정지한다. 다른 지시서나 다른 작업으로 넘어가지 않는다.
- 명세에 없는 코드를 추측해 구현하지 않는다. 명세가 부족하면 그 항목은 멈추고 `NEEDS_CONTEXT`로 보고한다(다른 항목은 계속한다).
- 모든 git·파일 명령은 절대경로 또는 `git -C "E:/Toybox's/MBB Toybox"`를 쓴다. `cd` 뒤 상대경로로 명령하지 않는다.
- 브랜치: 위임 지시가 알려 주는 커밋에서 `fix/final-audit-6`을 만들어 작업한다. `develop`·`main`·다른 작업 브랜치에 커밋하거나 병합하지 않는다. 푸시하지 않는다(원격 없음). 끝낼 때 브랜치는 `fix/final-audit-6`에 둔다.
- `git add`는 바꾼 파일의 경로를 적어서만 한다. `--amend`·`rebase`·`stash`·`reset --hard`·`clean`을 쓰지 않는다.
- 커밋은 1절 하나(소스와 시험), 2절 하나, 보고서 하나. 메시지 끝에 `Co-Authored-By: Claude Fable 5.2 <noreply@anthropic.com>`.
- 고치는 파일은 `tools/wbmerge/features.json`, `tools/wbmerge/test_port_features.py`, `tools/wbmerge/oso_gmq.py`(주석 한 줄), `docs/oso/OSO_PLAN.md`, `docs/ptw-build-time-plan.md`, `docs/oso/OSO_19_ORDERS.md`, `docs/final/11_fix/FIX_REPORT_6.md`뿐이다.
- 세이브 호환: 레코드를 더하거나 빼거나 순서를 바꾸지 않는다. `features_layout.json`·`features_selected.txt`를 바꾸지 않는다.
- 건드리지 않는 것: 게임 폴더, 세이브·WSE 문서 폴더, `backup\`, `download\`, 다른 저장소(`E:\Toybox's\MB2B Toybox`). 게임을 실행하지 않는다. `build\` 아래에는 새 폴더를 만드는 것만 하고, 있는 폴더를 지우거나 옮기지 않는다(연결 폴더가 있다).
- 시험이 도는 동안 `tools\`를 고치지 않는다.

## 1. 게임에 나가는 글

| ID | 화면 | 위치 | 내용 | 조치 | 통과 조건 |
| --- | --- | --- | --- | --- | --- |
| DSN-41b | 야영 → `행동을 취하기` 메뉴 | `tools/wbmerge/features.json` 17줄(기능 `inventory_sort`의 메뉴 선택지 훅 `mno_pf_sort_inventory`의 `text`) | 수정 4에서 기능 이름은 `소지품 정렬`로 바꿨지만(같은 파일 6줄) 메뉴 선택지의 글은 `인벤토리 정렬` 그대로다. `build\fin4c\module\menus.txt`의 `mno_pf_sort_inventory`가 `{!}인벤토리_정렬`이고, 이 문구는 번역 csv를 거치지 않고 그대로 보인다. pandol 기능 설정 화면(090)은 `소지품 정렬`, 메뉴는 `인벤토리 정렬`로 같은 기능의 이름이 둘이다. 빌드 산출물(`menus.txt`·`quick_strings.txt`·`conversation.txt`·`strings.txt`·`troops.txt`·`presentations.txt`)에 `인벤토리`·`파티`·`캠프`·`빈 칸`이 남은 곳은 이 하나뿐이다 | `text`를 `소지품 정렬`로 바꾼다. 다른 훅의 글은 바꾸지 않는다 | 3절의 시험이 통과한다. 새 빌드의 `menus.txt`가 앞 빌드와 그 문구 하나만 다르다 |
| PF-D09 | 새 게임 시작 선택지(시작 주둔군 안내) | `tools/wbmerge/features.json`의 기능 `start_choice`의 `ko` 가운데 `menu_start_game_open_ammo_decrease_or_not`(지금 874줄 근처) | 안내 문구의 병종 이름 `용병 저격수`·`용병 하사관`이 게임 표기와 다르다. 게임의 한국어 이름은 `용병 석궁 명사수`·`용병 미늘창병`이다(`build\fin4c\module\languages\ko\troops.csv` 125·119행). 수정 2의 작업자가 게임 문구라 고치지 않고 `NEEDS_CONTEXT`로 돌려보낸 것이다 | 그 문구 안의 `용병 저격수` → `용병 석궁 명사수`, `용병 하사관` → `용병 미늘창병`. 먼저 그 메뉴가 실제로 넣는 병종이 `troops.csv`의 그 두 줄의 병종과 같은지 스크립트에서 확인하고, 다르면 고치지 말고 `NEEDS_CONTEXT`로 보고한다. 문구의 다른 낱말·숫자·줄바꿈(`^`)은 그대로 둔다 | 새 빌드의 `languages\en\game_menus.csv`와 `languages\ko\game_menus.csv`가 앞 빌드와 그 한 줄씩만 다르다. 그 줄의 글자가 모두 게임 글꼴 범위(한글 완성형 2,350자 + ASCII)다 |

## 2. 주석과 문서

| ID | 위치 | 내용 | 조치 |
| --- | --- | --- | --- |
| OSX-D09b | `tools/wbmerge/oso_gmq.py` 217줄 주석 | 알림 구역을 `x 0~380, y 85~190`으로 적었다. 수정 3 뒤 구역은 x 20~360, y 85~190이고 문서는 수정 2에서 그 값으로 통일했다 | 주석의 `x 0~380`을 `x 20~360`으로. 코드 줄은 바꾸지 않는다 |
| DOC-N01b | `docs/oso/OSO_PLAN.md` 27행, `docs/ptw-build-time-plan.md` 54행 | "HANDOFF 6절 방식"(설치본 `menus.txt`에 임시 선택지를 넣어 시험하고 끝나면 되돌려 compare 0을 확인하는 방식). 옛 인계 문서 6절에는 그 글이 없고 5-2-1절 끝에 있다. 인계 문서는 새 판으로 바뀌고 옛 판은 `docs/archive/HANDOFF_2026-12-03.md`가 된다 | 두 곳을 "`docs/archive/HANDOFF_2026-12-03.md` 5-2-1절의 방식"으로 고친다. 그 절에 그 글이 있는지는 지금의 `HANDOFF.md`(아직 옛 판)에서 확인한다 |
| OSO-D15 | `docs/oso/OSO_19_ORDERS.md` 51행 | "수치 설정 13쪽(개인 기사단 지부)". 지금 수치 설정은 15쪽(일반 1 + 시설 13 + 기사단 순찰대 1)이다 | 화면에 보이는 쪽 번호(1부터 세는 `n/15`의 n)를 코드(`tools/wbmerge/oso_const.py`의 쪽 구성과 `oso_screens.py`의 쪽 표시)에서 확인해 그 번호로 고친다. 13이 맞으면 고치지 않고 보고서에 근거를 적는다 |

## 3. 시험

`tools/wbmerge/test_port_features.py`의 `design_tests`에 더한다.

- 선택된 기능(`features_selected.txt`)의 훅 가운데 `text`가 있는 것 모두에 `인벤토리`·`파티`·`캠프`가 없다.
- 이식 결과(`design_tests`가 이미 만드는 `out`)의 `menus.txt`에서 `mno_pf_sort_inventory`의 문구가 `소지품_정렬`이다(앞의 `{!}`는 그대로).
- `start_choice`의 `ko` 문구에 `용병 저격수`·`용병 하사관`이 없고 `용병 석궁 명사수`·`용병 미늘창병`이 있다.

고치기 전 판(시험만 먼저 넣은 상태)에서 세 검사가 실패하는 것을 확인하고 실패 수를 보고서에 적는다.

고친 뒤 돌릴 것:

| 시험 | 명령 |
| --- | --- |
| 체인 빌드 | `py -I -X utf8 tools\wbmerge\chain.py "E:\Toybox's\MBB Toybox\build\fin4d" --compare "E:\Toybox's\MBB Toybox\build\ps3\module"` |
| pandol 이식 시험 | `py -I -X utf8 tools/wbmerge/test_port_features.py "E:\Toybox's\MBB Toybox\build\fin4d\09_pctf"` |
| 빌드 도구 시험 | `py -I -X utf8 tools/wbmerge/test_build_tools.py` |
| 기사단 관계와 퀘스트 화면 시험(주석만 바꿨는지) | `py -I -X utf8 tools/wbmerge/test_oso_gmq.py "E:\Toybox's\MBB Toybox\build\fin4d\base15"` |
| 앞 빌드와 비교 | `build\fin4d\module`과 `build\fin4c\module`의 파일 목록·해시, 다른 파일마다 줄 수와 다른 줄 |

전체 시험 묶음(`runall.sh`)은 돌리지 않는다(검수 세션이 최종 빌드에서 돌린다).

## 4. 보고

`docs/final/11_fix/FIX_REPORT_6.md`에 한국어로: 항목마다 결과(`수정`·`NEEDS_CONTEXT`·`고치지 않음(사유)`)와 바꾼 파일·줄, 고치기 전후의 시험 결과, 앞 빌드와 달라진 것, 커밋 목록. 마지막 답은 20줄 이내.

## 출처

- 앞 지시서와 보고서: `docs/final/11_fix/FIX_ORDER_4.md` 4절(DSN-41의 090), `FIX_REPORT_4.md` 1-4절, `FIX_REPORT_2.md` 0절·1-13절·6절
- 지적 원문: `docs/final/02_pf/2_WORK.md`의 PF-D09, `docs/final/06_oso_ext/2_WORK.md`의 OSX-D09
- 용어 판정: `docs/final/10_design/3_PROGRESS.md` 3절 DSN-41
- 확인한 산출물: `build\fin4c\module\menus.txt`, `build\fin4c\module\languages\ko\troops.csv`
