# 수정 보고서 6 — 재확인 뒤에 남은 다섯 건

Dec 05, 2026 · @claude

수정 지시서 `FIX_ORDER_6.md`의 다섯 항목(1절 게임에 나가는 글 2건, 2절 주석·문서 3건)을 브랜치 `fix/final-audit-6`(`docs/final-audit`의 `187922c`에서 분기)에서 수행한 결과다. 기준점은 Warband 1.174 + WSE2 x64 + PoP 3.9.5 Complete, 기준 빌드 `build\ps3`, 앞 빌드 `build\fin4c`, 새 빌드 `build\fin4d`, 기준일 2026-12-05. 결과는 수정 5건(그 가운데 DOC-N01b는 지시서의 글과 다르게 고침), `NEEDS_CONTEXT` 0건, 고치지 않음 0건이다. 새 빌드는 앞 빌드와 파일 3개가 한 줄씩만 다르고, 레코드 수·순서와 줄 수는 그대로다. 게임은 실행하지 않았다.

## 0. 검수 세션이 먼저 볼 것

지시서의 전제가 파일과 달랐던 곳이다.

| 항목 | 내용 |
| --- | --- |
| DOC-N01b | 지시서는 "옛 인계 문서 6절에는 그 글이 없고 5-2-1절 끝에 있다"고 했지만, 지금의 `HANDOFF.md`(옛 판, 전체 545행)에서 확인하니 반대다. 6절('주의', 519행부터 끝까지)의 마지막 항목 '게임 조작'(545행)에 "2D 시험은 설치본 `menus.txt`에 임시 선택지를 넣고 끝나면 정식 파일로 되돌려 compare 차이 0을 확인한다"가 그대로 있다. 5-2-1절(177~224행) 끝(223행)의 글은 "게임 확인용 임시 연산(경험치 넣기 등)은 설치본 `scripts.txt`에만 넣고, 끝나면 빌드 결과로 되돌려 compare 차이 0"으로, `menus.txt`의 임시 선택지가 아니라 `scripts.txt`의 임시 연산이다(5-2-1절 안의 다른 '임시 메뉴'는 표 안의 게임 확인 기록이지 방식 설명이 아니다). 그래서 두 곳을 `5-2-1절`이 아니라 "`docs/archive/HANDOFF_2026-12-03.md` 6절의 방식"으로 고쳤다. 5-2-1절이 맞다고 판정하면 두 줄의 `6절`만 `5-2-1절`로 바꾸면 된다 |
| 시험의 글자 되돌리기 | `port_features.menu_table`은 `menus.txt`를 latin-1로 읽는다(한글이 깨진 글자열로 나온다). 3절의 둘째 검사는 읽은 선택지 글을 UTF-8로 되돌린 뒤 `{!}소지품_정렬`과 견준다(`test_port_features.py` 219~221줄). 되돌리지 않은 첫 판은 고친 뒤에도 실패할 검사라 고치기 전 실행을 한 번 더 했다(3절) |
| 새 빌드에 남은 `파티` | `build\fin4d\module`의 여섯 산출물에서 `인벤토리`·`캠프`·`빈 칸`·`빈_칸`은 0곳, `파티`는 `quick_strings.txt` 5966줄 `qstr_omcs_g_361 파티마` 한 곳이다. 사람 이름이고 `build\fin4c`에도 같은 줄이 있다(용어 `파티`가 아니다) |

## 1. 항목별 결과

줄 번호는 커밋 `b11ea16` 기준이다.

### 1-1. 게임에 나가는 글 (커밋 `8382075`)

| ID | 결과 | 바꾼 파일·줄 | 내용 |
| --- | --- | --- | --- |
| DSN-41b | 수정 | `tools/wbmerge/features.json` 17줄 | 기능 `inventory_sort`의 메뉴 선택지 훅 `mno_pf_sort_inventory`의 `text`: `인벤토리 정렬` → `소지품 정렬`. 다른 훅의 글은 그대로다. 새 빌드 `menus.txt` 126줄의 그 선택지가 `{!}소지품_정렬`이다 |
| PF-D09 | 수정 | `tools/wbmerge/features.json` 874줄 | 기능 `start_choice`의 `ko` 가운데 `menu_start_game_open_ammo_decrease_or_not`: `용병 저격수` → `용병 석궁 명사수`, `용병 하사관` → `용병 미늘창병`. 다른 낱말·숫자·`^`는 그대로다(문구 길이 172 → 176자) |

PF-D09의 병종 확인: 같은 기능의 `menus` 정의(`features.json` 851~852줄)에서 선택지 `mno_start_game_open_ammo_decrease`가 넣는 병종은 `trp_mercenary_sharp` 500명, `trp_mercenary_sergeants` 500명이다. `build\fin4c\module\languages\ko\troops.csv` 125행이 `trp_mercenary_sharp|용병 석궁 명사수`, 119행이 `trp_mercenary_sergeants|용병 미늘창병`이라 지시서의 두 줄과 같은 병종이다. 빌드 산출물로도 봤다: `build\fin4c\module\menus.txt`의 그 선택지에서 `party_add_members`(1610)의 병종 번호가 63·60이고, `troops.txt`의 63번째·60번째 레코드가 `trp_mercenary_sharp`(Mercenary_Sharpshooter)·`trp_mercenary_sergeants`(Mercenary_Halberdier)다.

`features.json`은 그 두 줄의 문구만 바꿨다(들여쓰기·줄 끝 LF 그대로, 2줄 삭제·2줄 추가). `features_layout.json`·`features_selected.txt`는 바꾸지 않았다.

### 1-2. 주석과 문서 (커밋 `b11ea16`)

| ID | 결과 | 바꾼 파일·줄 | 내용 |
| --- | --- | --- | --- |
| OSX-D09b | 수정 | `tools/wbmerge/oso_gmq.py` 217줄 | 주석의 `x 0~380` → `x 20~360`. 코드 줄은 바꾸지 않았다(새 빌드의 `presentations.txt`가 앞 빌드와 바이트까지 같고 `test_oso_gmq.py` 통과) |
| DOC-N01b | 수정(지시서와 다르게) | `docs/oso/OSO_PLAN.md` 27행, `docs/ptw-build-time-plan.md` 54행 | `HANDOFF 6절 방식` → `` `docs/archive/HANDOFF_2026-12-03.md` 6절의 방식 ``. 절 번호를 5-2-1이 아니라 6으로 둔 까닭은 0절. `docs/archive/` 폴더와 그 파일은 아직 없다(검수 세션이 인계 문서를 새 판으로 바꿀 때 생긴다) |
| OSO-D15 | 수정 | `docs/oso/OSO_19_ORDERS.md` 51행 | `수치 설정 13쪽(개인 기사단 지부)` → `수치 설정 14쪽(개인 기사단 지부)` |

OSO-D15의 근거: `oso_const.make_params`는 일반 항목을 쪽 0, 시설을 `enumerate(FACILITIES, 1)`의 쪽 1~13, 기사단 순찰대를 쪽 `len(FACILITIES) + 1` = 14에 둔다. `FACILITIES`의 13번째(색인 12)가 `cko`라 개인 기사단 지부는 내부 쪽 13이다. `oso_screens.py` 36줄이 `assign reg1 {pg + 1}`, `assign reg2 {n}`으로 `cfg_page`(`{s1} ({reg1}/{reg2}쪽)`)를 그리므로 화면에는 `14/15쪽`으로 보인다. `tools/wbmerge/oso.json`으로 `make_params`를 실제로 돌려 확인했다: 쪽 0~14의 15쪽, `cko` 쪽의 줄은 `cko_cost1`·`cko_days1`·`cko_upkeep`·`cko_honor`·`cko_gems`·`nb_price`·`nb_week`·`nb_cap` 8개. 옛 글의 13은 0부터 세는 내부 번호였다.

## 2. 시험에 더한 것

`tools/wbmerge/test_port_features.py`의 `design_tests`에 검사 3건을 더했다(10줄 추가).

| 줄 | 검사 |
| --- | --- |
| 198~200 | 선택된 기능(`features_selected.txt`)의 훅 가운데 `text`가 있는 것 모두에 `인벤토리`·`파티`·`캠프`가 없다 |
| 201~203 | `start_choice`의 `ko` 문구 어디에도 `용병 저격수`·`용병 하사관`이 없고, `menu_start_game_open_ammo_decrease_or_not`에 `용병 석궁 명사수`·`용병 미늘창병`이 있다 |
| 218~221 | 이식 결과(`out`)의 `menus.txt`에서 `mno_pf_sort_inventory`의 문구가 하나이고 `{!}소지품_정렬`이다 |

## 3. 시험 결과

실제로 돌린 것만 적는다. 시험은 한 번에 하나씩 돌렸고 도는 동안 `tools\`를 고치지 않았다.

고치기 전(시험만 넣고 `features.json`은 그대로인 작업 트리, 입력 `build\fin4c\09_pctf`):

| 실행 | 결과 |
| --- | --- |
| `py -I -X utf8 tools/wbmerge/test_port_features.py "E:\Toybox's\MBB Toybox\build\fin4c\09_pctf" --design` | 실패 3건, 종료 코드 1. (1) `선택된 기능의 훅 글에 남은 낱말 [('inventory_sort', '인벤토리 정렬')]`, (2) `start_choice 시작 주둔군 안내의 병종 이름 … 용병 저격수 500명, 용병 하사관 500명 …`, (3) `야영 행동 메뉴의 소지품 정렬 선택지 글 ['{!}인벤토리_정렬']`. `design_tests`의 다른 검사는 실패하지 않았다 |

이 실행은 두 번 했다. 첫 실행에서 (3)이 읽은 글이 깨진 글자열이라(0절) 검사식을 고친 뒤 같은 상태에서 다시 돌렸고, 위 표는 둘째 실행의 결과다(두 번 모두 실패 3건).

고친 뒤(커밋 `8382075`·`b11ea16`과 같은 작업 트리):

| 시험 | 명령·입력 | 결과 |
| --- | --- | --- |
| 체인 빌드 | `py -I -X utf8 tools\wbmerge\chain.py "E:\Toybox's\MBB Toybox\build\fin4d" --compare "E:\Toybox's\MBB Toybox\build\ps3\module"` | 종료 코드 0. 기준 빌드와 다른 txt 8개(`conversation`·`menus`·`presentations`·`quick_strings`·`scripts`·`simple_triggers`·`troops`·`variables`) |
| pandol 이식 시험 | `test_port_features.py "E:\Toybox's\MBB Toybox\build\fin4d\09_pctf"`(전체) | 통과, 종료 코드 0, 328초. 막힌 기능 10개·이식 가능 37개·빌드 선택 목록 34개 |
| 빌드 도구 시험 | `test_build_tools.py` | 통과, 종료 코드 0 |
| 기사단 관계와 퀘스트 화면 시험 | `test_oso_gmq.py "E:\Toybox's\MBB Toybox\build\fin4d\base15"` | 통과, 종료 코드 0(1~7절) |

`runall.sh`는 지시대로 돌리지 않았다.

## 4. 앞 빌드와 달라진 것

`build\fin4d\module`과 `build\fin4c\module`은 파일 목록이 같고(213개) 아래 3개만 SHA-256이 다르다. 세 파일 모두 줄 수가 같고 한 줄씩만 다르다. 나머지 210개는 바이트까지 같다(`presentations.txt`·`quick_strings.txt`·`scripts.txt`·`troops.txt`·`variables.txt` 포함).

| 파일 | 줄 수 | 다른 줄 | 내용 | 까닭 |
| --- | --- | --- | --- | --- |
| `menus.txt` | 799 | 126줄 | `mno_pf_sort_inventory`의 문구 `{!}인벤토리_정렬` → `{!}소지품_정렬`(파일 크기 659,251 → 659,248바이트) | DSN-41b |
| `languages\en\game_menus.csv` | 1,653 | 1630줄 | `menu_start_game_open_ammo_decrease_or_not`의 `용병 저격수 500명, 용병 하사관 500명` → `용병 석궁 명사수 500명, 용병 미늘창병 500명`(129,464 → 129,474바이트) | PF-D09 |
| `languages\ko\game_menus.csv` | 1,653 | 1630줄 | 위와 같다(`en`을 복사한 파일) | PF-D09 |

바뀐 번역 줄의 글자는 176자 가운데 ASCII가 아닌 111자가 모두 한글 완성형(KS X 1001의 2,350자) 범위다(`pf_settings.font_ok` 참, EUC-KR 한글 구역으로도 따로 확인).

새 레코드·전역 변수·슬롯은 없다. 레코드를 더하거나 빼거나 순서를 바꾸지 않았다.

## 5. 커밋 목록

브랜치 `fix/final-audit-6`, 시작점 `187922c`(`docs/final-audit`). 푸시·병합하지 않았다.

| 커밋 | 절 | 내용 |
| --- | --- | --- |
| `8382075` | 1절 | `features.json` 2줄(DSN-41b, PF-D09), `test_port_features.py` 검사 3건 |
| `b11ea16` | 2절 | `oso_gmq.py` 주석 1줄(OSX-D09b), `OSO_PLAN.md`·`ptw-build-time-plan.md` 1줄씩(DOC-N01b), `OSO_19_ORDERS.md` 1줄(OSO-D15) |
| (이 문서) | 보고 | `FIX_REPORT_6.md` |

## 6. 하지 못한 것과 검수 세션이 다시 볼 곳

| 항목 | 내용 |
| --- | --- |
| 게임 안 확인 | 금지 범위라 하지 않았다. 야영 → `행동을 취하기` 메뉴의 `소지품 정렬` 선택지, 새 게임 시작 선택지의 시작 주둔군 안내 문구(병종 이름 두 곳, 줄바꿈)를 게임에서 봐야 한다. 안내 문구가 4자 길어졌으므로 메뉴 글 상자 안에서 줄이 넘치지 않는지도 본다 |
| DOC-N01b의 절 번호 | 0절. `6절`로 적었다. 새 인계 문서를 쓸 때 옛 판을 `docs/archive/HANDOFF_2026-12-03.md`로 옮겨야 이 두 줄의 참조가 살아난다 |
| 전체 시험 묶음 | `runall.sh`는 돌리지 않았다(지시서 3절). 최종 빌드에서 검수 세션이 돌린다 |
| 다른 문서의 `HANDOFF.md` 6절 참조 | `docs/pendor-tweaks-design.md` 14행, `docs/uis-design.md` 16행, `docs/final/README.md` 26행에도 `HANDOFF.md` 6절이 있다. 수정 2가 새 판의 절(결정 기록)로 맞춘 줄이거나 `docs/final/` 안이라 이 지시서의 범위가 아니어서 건드리지 않았다 |

## 출처

- 수정 지시서: `docs/final/11_fix/FIX_ORDER_6.md`
- 앞 보고서: `docs/final/11_fix/FIX_REPORT_4.md` 1-4절, `docs/final/11_fix/FIX_REPORT_2.md` 0절·1-13절
- 확인한 파일: `HANDOFF.md`(옛 판) 5-2-1절·6절, `tools/wbmerge/oso_const.py`의 `make_params`, `tools/wbmerge/oso_screens.py` 22~36줄, `tools/wbmerge/port_features.py`의 `menu_table`·`tokens`
- 확인한 산출물: `build\fin4c\module\menus.txt`·`troops.txt`·`languages\ko\troops.csv`, `build\fin4d\module`(새 빌드), `build\fin4d\09_pctf`, `build\fin4d\base15`
