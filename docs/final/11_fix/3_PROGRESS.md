# 수정 작업 진행 기록

Dec 05, 2026 · @claude

수정 지시서를 하위 작업자에게 넘기고 이 세션이 다시 확인한 기록이다. 기준 빌드 `build\ps3`, 최종 빌드 `build\fin5`, 기준일 2026-12-05. 지시서 1(코드 결함 44건), 지시서 5(남긴 코드 지적 36건), 지시서 4(PCTF·상점·보석 주머니·pandol 기능·Pendor Tweaks·DFES 화면 16건), 지시서 3(OSO·OMCS 화면 39건 + 추가 작업 6건), 지시서 2(문서 정정 99건), 지시서 6(재확인 뒤에 남은 다섯 건)이 모두 재확인을 통과해 `docs/final-audit`에 병합됐다.

## 1. 시간순 기록

| 때 | 일 |
| --- | --- |
| 2026-12-04 | `FIX_ORDER_1.md`(코드 결함 44건) 위임. 하위 세션 시작 도구가 거부되어 하위 에이전트로 진행(범위 고정 문구, 절대경로 규칙 포함) |
| 2026-12-04 | 디자인 검수 판정(`../10_design/3_PROGRESS.md`): 지적 201건 가운데 확정 100, 남김 84, 기각 16, 보류 1 |
| 2026-12-04 | 사용자 지시 "남긴 것도 전부 지시서에 추가해서 수정". 디자인 남김·보류 85건을 모두 확정으로 재판정(확정 185, 기각 16), 수정 항목 DSN-23~41 추가. 화면 수정 지시서를 모드별 둘로 나눔(`FIX_ORDER_3.md` OSO·OMCS, `FIX_ORDER_4.md` 그 밖) |
| 2026-12-04 | 같은 지시를 코드 검수의 남김 34건에도 적용(이 세션의 해석). 31건을 `FIX_ORDER_5.md`로, 3건은 까닭을 적어 그대로 둠(2절) |
| 2026-12-04 | `FIX_ORDER_1.md` 결과 수령(`FIX_REPORT_1.md`), 재확인 통과(3절), `docs/final-audit`에 `--no-ff` 병합 |
| 2026-12-04 | `FIX_ORDER_5.md` 위임, 결과 수령(`FIX_REPORT_5.md`). 재확인에서 PF-N03 한 건을 더해 같은 작업자에게 되돌림, 다시 확인해 통과(3-2절), `docs/final-audit`에 `--no-ff` 병합(`3f1f118`) |
| 2026-12-04 | `FIX_ORDER_4.md` 위임, 결과 수령(`FIX_REPORT_4.md`, 수정 15 + `NEEDS_CONTEXT` 1). 재확인에서 DSN-34의 명세를 바꾸고 병종 기본 이름 한 건을 더해 같은 작업자에게 되돌림, 다시 확인해 통과(3-3절), `docs/final-audit`에 `--no-ff` 병합(`df7b305`) |
| 2026-12-04 | `FIX_ORDER_3.md` 위임, 결과 수령(`FIX_REPORT_3.md`, 수정 36 가운데 둘은 일부 `NEEDS_CONTEXT`, 전체 `NEEDS_CONTEXT` 2, 고치지 않음 1). 본 작업을 재확인한 뒤 네 `NEEDS_CONTEXT`의 명세를 정하고 문구 두 가지를 더해 같은 작업자에게 추가 작업(Task 3-A, A~F)으로 되돌림, 다시 확인해 통과(3-4절), `docs/final-audit`에 `--no-ff` 병합(`5300ea4`) |
| 2026-12-05 | `FIX_ORDER_2.md` 위임, 결과 수령(`FIX_REPORT_2.md`, 수정 96, `NEEDS_CONTEXT` 1, 검수 세션 몫 2). 재확인 통과(3-5절), `docs/final-audit`에 `--no-ff` 병합(`ba0d904`). 남은 것 가운데 고칠 수 있는 다섯 건을 `FIX_ORDER_6.md`로 묶음 |
| 2026-12-05 | `FIX_ORDER_6.md` 위임, 결과 수령(`FIX_REPORT_6.md`, 수정 5). 재확인 통과(3-6절), `docs/final-audit`에 `--no-ff` 병합(`13efef4`). 설치 계획·설치 스크립트를 `tools\`에 넣고(`f3abb77`) 최종 빌드 `build\fin5`를 만들어 전체 시험을 돌림 |

## 2. 재판정 (2026-12-04 사용자 지시)

| 구분 | 처음 판정 | 재판정 | 처리 |
| --- | --- | --- | --- |
| 디자인 지적 | 남김 84, 보류 1 | 모두 확정 | `FIX_ORDER_3.md`(OSO·OMCS), `FIX_ORDER_4.md`(그 밖) |
| 코드 지적 | 남김 34 | 수정 31, 그대로 3 | `FIX_ORDER_5.md` |

그대로 두는 코드 지적 3건:

| ID | 까닭 |
| --- | --- |
| DFES-C06 | 안 쓰는 아이콘 2개를 빼려면 아이콘 리소스 묶음을 다시 만들어 게임 폴더의 리소스 파일을 바꿔야 한다. 동작과 화면에 영향이 없다 |
| DFES-C07 | 국가가 된 뒤에도 적대인 세력의 부대를 순찰대가 치는 것은 의도한 동작으로 판정했다. 문서에 동작을 적는다(`FIX_ORDER_2.md`) |
| OSX-C13 | 측정값이 없어 고칠지 정할 수 없다. `FIX_ORDER_5.md`에서 연산 수를 재고, 그 값으로 다시 판정한다 |

재판정으로 바뀌는 결정:

| 결정 | 앞 | 뒤 |
| --- | --- | --- |
| 쓸 수 없는 프리셋의 표시(A135) | 붉은 글자 + `사용 불가` | 흐린 색 + `사용 불가`(새 결정 A140, 붉은 글자는 고른 것과 위험 버튼에만) |
| PCTF 장비 편집의 후보 격자 | 5 x 5(쪽당 25) | 5 x 4(쪽당 20), 알림 구역을 비우기 위해 |
| 봉신 작위 설정 화면 | pandol 원본 화면 그대로(글자 버튼) | 게임 버튼과 공통 틀로 다시 만들고 이름을 `봉신 칭호 설정`으로 |
| 공통 용어 | `인벤토리`·`파티`·`캠프` | `소지품`·`부대`·`야영`(게임 한글 번역의 용어) |
| Pendor Tweaks 배율 계산 | 버림 | 숙련도·명예·관계·번영도는 나머지를 쌓아 반영(100%에서는 불변) |

## 3. 재확인 판정

### 3-1. FIX_ORDER_1 (코드 결함 44건)

| 확인 | 방법 | 결과 |
| --- | --- | --- |
| 커밋 범위 | `git log docs/final-audit..fix/final-audit-1` | 커밋 10개(단위별 9 + 보고서 1). 바뀐 파일은 `tools/` 52개와 `FIX_REPORT_1.md`. 지시서 범위 안 |
| 인접 저장소 | `E:\Toybox's\MB2B Toybox`의 `git branch`·`git log`·`git status` | 브랜치 `develop`·`main`·`spike/m1`(낯선 것 없음), 작업 트리 깨끗함. 최근 커밋은 그 저장소의 별도 세션 것 |
| 빌드 재현 | 이 세션이 `chain.py`로 `build\finv1`을 새로 만듦 | `build\ps3\module`과 다른 txt 6개(conversation, menus, presentations, quick_strings, scripts, simple_triggers). 작업자 빌드 `build\fin1`과 txt 전부 동일 |
| 레코드 불변 | 줄 수, 스크립트·메뉴·화면 이름 순서, `variables.txt` 비교 | 여섯 파일 모두 줄 수 동일, 이름 순서 동일, `variables.txt` 바이트 동일. 빠른 문자열은 7개가 같은 번호에서 이름과 내용만 바뀜(PF-C01, 의도한 변경) |
| 전체 시험 | `bash tools/wbmerge/runall.sh build/finv1/logs build/finv1` | 54건, 실패 0건 |
| 묶음 밖 시험 | `test_port_features.py build\finv1\09_pctf` | 통과. 남은 범위 경고 5건(`lance_broke` 4, `member_toggle_weapons` 1) |
| diff 검토 | 읽기 전용 검토 에이전트(명세·보고·diff 대조, 이 세션의 판단과 독립) | 44건 모두 통과, 문제 0건, 세이브 호환 위반 0건. 범위 밖 변경 5건은 타당 |
| 이 세션의 diff 읽기 | PCTF·pandol 이식·설정 파일 변경을 명세와 직접 대조 | 명세와 일치(PCTF-C04·C05, PF-C13 문구 포함) |

판정: 통과. 항목별로는 수정 43, 일부 `NEEDS_CONTEXT` 1(PF-C07).

재확인에서 나와 다음 지시서로 넘긴 것:

| ID | 내용 | 넘긴 곳 |
| --- | --- | --- |
| PF-C07(남은 부분) | `dlga_member_talk:member_toggle_weapons`의 부정 범위 경고 1건. 원소마다 `neq`를 놓는 방식으로 명세를 보충 | `FIX_ORDER_5.md` 1절 |
| PF-N01 | `script lance_broke` 범위 경고 4건 | `FIX_ORDER_5.md` 1절 |
| PF-N02 | PF-C01로 제자리를 찾은 pandol 번역 `qstr_popg_soldier_add`의 자리표시자가 뒤바뀌어 보임, `qstr_popg_player_add_skill_24`의 `{reg2}` 확인 | `FIX_ORDER_5.md` 1절 |
| PTW-N01 | 글자 상자 높이 배율을 지시서(문서 기준 900)대로 했으나 게임에서 확인한 OSO 코드는 1000 | `FIX_ORDER_5.md` 2절. 문서(`OSO_10_UI_UX.md` 2절의 900)는 `FIX_ORDER_2.md`에서 정정 |

게임에서 볼 것(최종 게임 확인 목록에 넣음): Pendor Tweaks 글자 상자 모양과 20000 입력, PCTF `이 병종 초기화` 확인 문구의 줄바꿈, 장비 세트 화면의 빈 자리 상태, 전체 아이템 상점을 닫았다 다시 열 때 결과 문구, 거점 고르기·군사 명령 목표의 탭 전환.

설치 목록에 들어갈 파일(지시서 1 기준): txt 6개와 `languages\en`·`ko`의 `quick_strings.csv`·`dialogs.csv` 4개. 체인의 `module.ini`는 설치하지 않는다.

### 3-2. FIX_ORDER_5 (코드 남김 재판정 31건 + 재확인에서 나온 4건 + 재확인 중 더한 1건)

| 확인 | 방법 | 결과 |
| --- | --- | --- |
| 커밋 범위 | `git log db1dd8b..fix/final-audit-5` | 커밋 10개(절마다 1개씩 7, 보고서 1, 추가 수정 1, 보고서 갱신 1). 바뀐 파일은 `tools/` 42개와 `FIX_REPORT_5.md`. 지시서 범위 안 |
| 인접 저장소 | `E:\Toybox's\MB2B Toybox`의 `git branch`·`git log`·`git status` | 작업 트리 깨끗함. 새 브랜치 `feat/m4d-patrol`과 최근 커밋은 그 저장소의 별도 세션 것(배너로드 순찰대 작업) |
| 빌드 재현 | 이 세션이 `chain.py`로 `build\finv2`를 새로 만듦(소스 트리 `c4fb18b`, 시험 전후 같음) | `build\ps3\module`과 다른 txt 7개(앞의 6개 + `variables.txt`). 작업자 빌드 `build\fin2`와 213개 파일 모두 동일 |
| 레코드 불변 | `build\fin1`과 줄 수, 레코드 이름 순서 비교(스크립트·메뉴·화면·빠른 문자열·대화·트리거·문자열·병종·부대 틀) | 모두 줄 수와 이름 순서 동일. `variables.txt`는 1680~1685번 여섯 줄만 다름(`ptw_pad_53`~`58` → `ptw_tick_n`, `ptw_acc_prosperity_pct`, `ptw_acc_relation_pct`, `ptw_acc_honor_pct`, `ptw_acc_prof_pct`, `ptw_lim`) |
| 전체 시험 | `bash tools/wbmerge/runall.sh build/finv2/logs build/finv2` | 54건, 실패 0건 |
| 묶음 밖 시험 | `test_port_features.py build\finv2\09_pctf`, `test_build_tools.py` | 둘 다 통과. 남은 범위 경고 0건(수정 1 뒤의 5건이 없어짐) |
| diff 검토 | 읽기 전용 검토 에이전트 둘(앞 네 커밋 27항목, 뒤 세 커밋 8항목. 이 세션의 판단과 독립) | 모두 통과, 문제 0건, 세이브 호환 위반 0건, 범위 밖 변경 0건 |
| 이 세션의 직접 대조 | 배치 파일(`tweaks_layout.json`은 `pad_vars` 끝에만 추가), `ptw_tweaks.py`의 보정·누적·감싸기, `dfes_state.py`의 두 블록을 읽음. 최종 빌드의 `player_leave_faction`·`set_player_relation_with_faction`을 연산 단위로 `build\fin1`과 견줌 | 감싸기는 `store_sub :l7 -40 :l6` 바로 뒤 호출 하나만 감싼다. `set_player_relation_with_faction`은 11단계(`:l4`)와 18단계(`:l90`) 감싸기가 겹쳐도 끝에서 원래 값으로 돌아온다 |

판정: 통과. 항목별로는 수정 36(지시서 35건 가운데 34 + PF-C10의 `mode: all` 쪽, 재확인 중 더한 PF-N03), 수정 불필요 1(PF-C10의 `mode: replace` 쪽).

재확인에서 판정한 것:

| ID | 내용 | 판정 |
| --- | --- | --- |
| PF-C10(`mode: replace`) | 작업자가 `NEEDS_CONTEXT`로 돌려보냄: replace 훅 7개에 `expect`가 없다 | 수정 불필요. replace는 기준 연산(`anchor`)을 정확히 한 곳에서 찾아 그 길이만큼만 바꾸므로 기준 연산이 확인값 구실을 한다. 지시서의 글이 틀렸다 |
| PF-N03(새로 더함) | 처치 시 체력 회복(`blood_inc`)의 알림 문자열 `qstr_popg_player_add_skill_24`가 `{reg2}`를 쓰는데 스크립트는 회복량을 `reg10`에 담는다(pandol 원본부터 그렇다) | 같은 작업자에게 되돌려 수정. 이 저장소가 내보내는 번역 줄만 `강인함으로 체력을 {reg10} 회복했습니다.`로 바꿈(커밋 `bc08620`). 새 빌드 `build\fin2b`는 `build\finv2`와 번역 csv의 그 한 줄씩만 다르고 txt는 모두 같음. `test_port_features` 통과(이 세션 실행), 전체 시험 54건 실패 0건(작업자 실행) |
| OSX-C13(측정) | `oso_op_avail` 한 번의 연산 수: 기본 31~419, 프리셋 순찰대 3,602~6,448, 프리셋 + 치트 `모든 기사단 모집` 6,830~22,518 | 고치지 않음. 큰 값은 치트를 켠 상태에서만 나오고, 줄이려면 판정 결과를 저장할 새 상태가 필요하다(게임 안 시간은 재지 않음) |
| QGP-C02 | 지시서의 통과 조건 셈이 틀림(합계 4가 아니라 2) | 작업자가 바른 값으로 시험을 넣음. 타당 |
| DFES-C03 | 지시서의 방법(틀 목록에 상단을 더함)으로는 무너진 직후(중립)의 상단이 안 지워져 `dfes_sweep`에 따로 한 블록을 둠 | 타당. 국가·위기 상태가 아닐 때만 돌고, DFES 세력에만 돈다 |
| OSX-C05의 `extracted_hooks` 세 곳 | 지시서 목록에 없어 그대로 | 그대로 둠. 이 저장소가 만든 연산 묶음의 끝에 붙이는 것이라 끝 표식 검사의 대상이 아니다 |
| `port_resources.build`의 `\r\n` 가정 | PF-C14를 고치다 작업자가 적어 둔 것(지시서 위치 밖) | 그대로 둠. 1~8단계 도구이고 그 시험은 체인 출력이 아닌 입력이 있어야 돌아 지금 환경에서 확인할 수 없다. 입력은 늘 게임의 `module.ini`(`\r\n`)다. `HANDOFF.md`에 적는다 |

게임에서 볼 것(`INGAME_CHECK.md` 3-3절): Pendor Tweaks 글자 상자 높이, 전체 아이템 상점의 무기고 분류 콤보, OSO 수치 설정에서 등급 순서를 어긴 값을 넣었을 때 뒤 등급 줄의 갱신, 기사단장 임무 화면의 문구, 지부 공사 취소 확인 문구의 보석 수.

설치 목록(지시서 5까지, `build\fin2b` 기준): txt 7개(conversation, menus, presentations, quick_strings, scripts, simple_triggers, variables)와 `languages\en`·`ko`의 `quick_strings.csv`·`dialogs.csv`.

### 3-3. FIX_ORDER_4 (PCTF·상점·보석 주머니·pandol 기능·Pendor Tweaks·DFES 화면)

| 확인 | 방법 | 결과 |
| --- | --- | --- |
| 커밋 범위 | `git log 35597bc..fix/final-audit-4` | 커밋 10개(절마다 1개씩 6, 보고서 1, 추가 수정 2, 보고서 갱신 1). 바뀐 파일은 `tools/` 17개와 `FIX_REPORT_4.md`. 지시서 범위 안(OSO·OMCS 파일은 건드리지 않음) |
| 인접 저장소 | `E:\Toybox's\MB2B Toybox`의 `git branch`·`git log`·`git status` | 작업 트리 깨끗함. 새 브랜치 `feat/m4e-hq-screen`과 최근 커밋은 그 저장소의 별도 세션 것(배너로드 작업) |
| 빌드 재현 | 이 세션이 `chain.py`로 `build\finv3`을 새로 만듦(소스 트리 `32f40b0`, 시험 전후 같음) | 작업자 빌드 `build\fin3`과 213개 파일 모두 동일 |
| 레코드 불변 | `build\fin2b`와 파일 목록, 레코드 이름 순서, `variables.txt` 비교 | 8개 파일만 다름(`menus.txt`, `presentations.txt`, `quick_strings.txt`, `scripts.txt`, `languages\en`·`ko`의 `game_menus.csv`·`quick_strings.csv`). 이름 순서와 줄 수 동일, `variables.txt` 바이트 동일. 새 레코드·변수·슬롯 없음 |
| 전체 시험 | `bash tools/wbmerge/runall.sh build/finv3/logs build/finv3` | 54건, 실패 0건 |
| 묶음 밖 시험 | `test_port_features.py build\finv3\09_pctf`, `test_build_tools.py` | 둘 다 통과 |
| diff 검토 | 읽기 전용 검토 에이전트(git 객체로만 읽음, 이 세션의 판단과 독립) | 문제 0건, 세이브 호환 위반 0건, 범위 밖 변경 0건 |
| 추가 수정 2건 | `build\fin3b`(작업자)와 `build\finv3`의 `module` 대조, 이 세션이 `build\fin3b`에서 `tools/pctf/test_core.py`와 `test_dfes.py` 4조각 실행 | 다른 파일은 둘뿐: `presentations.txt`(`prsnt_dfes_detail`의 색 값 두 곳 5127468 → 2825490, 토큰 수 5163 그대로)와 `troops.txt`(1,081줄의 이름·복수형 칸만, 그 밖 칸 차이 0). 두 시험 모두 종료 코드 0. 작업자가 `build\fin3b`에서 돌린 전체 시험은 54건 실패 0건, `test_port_features`·`test_build_tools` 통과 |

판정: 통과. 항목별로는 수정 16(처음 보고의 수정 15 + `NEEDS_CONTEXT`였다가 명세를 바꿔 고친 DSN-34), 재확인 중 더한 병종 기본 이름 1.

재확인에서 판정한 것:

| 항목 | 내용 | 판정 |
| --- | --- | --- |
| DSN-34 | 작업자가 `NEEDS_CONTEXT`로 돌려보냄: 지시서의 통과 조건("두 아이콘의 색 값이 같다")은 고치기 전부터 참이었다. 모래시계가 옅어 보이는 것은 그림이 가는 선이기 때문 | 지시서의 글이 틀렸다. 그림은 그대로 두고 세력 상세의 대기 모래시계 두 곳만 한 단계 짙은 색 `THIN_MUTED`(`0x2B1D12`)로 바꾸게 되돌림(커밋 `29dd856`). 실제 짙기는 게임에서 본다 |
| 병종 기본 이름(새로 더함) | DSN-40으로 모드 이름을 `병종 공방`으로 바꿨는데 PCTF 보조 병종 1,081개의 한국어 기본 이름에 `PCTF`가 남아 있었다 | 같은 작업자에게 되돌려 수정(커밋 `2b6743b`): `병종 공방 전용 승급 화면`, `병종 공방 승급`, `병종 공방 병종`. `troops.txt`의 이름 칸만 바뀌고 ID·순서·다른 칸은 그대로라 세이브에 영향이 없다 |
| DSN-25의 전제 | 지시서는 099를 pandol에서 옮긴 화면이라고 했지만 PoP 3.9.5 원본 레코드(`prsnt_set_vassal_title`)다 | 작업자의 방법이 타당: 기능 `lord_title`을 고른 빌드에서만 그 레코드의 불러오기 트리거를 제자리에서 고쳐 쓰고(번호·이벤트 트리거 그대로), 문구는 원본 레코드 4개의 한국어 번역 줄만 바꾼다. 번역 csv가 없는 언어에서는 제목 자리에 원본 영어 물음이 나온다(알려진 제한) |
| 제목 아이콘 자리 | 지시서의 글("제목 글자 바로 왼쪽")과 참고 구현(왼쪽 위 54, 682)이 다름 | 참고 구현을 따른 것이 타당. 여섯 화면이 같은 자리다 |
| 새 문구가 필요한 곳 세 군데 | DSN-36 (다) 슬롯 문구는 안 쓰던 레코드 `t_page`를 다시 씀, DSN-24 소지금 줄은 `after` 레코드를 조건 치환으로 두 곳에 씀, DSN-25는 원본 레코드의 번역 줄을 바꿈 | 타당. 새 레코드를 더하면 뒤 단계의 문구 번호가 밀린다 |
| 5등급제 메뉴의 `작위` | `menu_lord_new_title_module`과 `mno_set_lord_title_1`~`5`는 그대로 | 그대로 둠. 등급(공작~남작)을 가리키는 말이라 `칭호`와 뜻이 다르다 |
| 긴 병종 이름 | 한글 12자부터 목록 버튼(폭 254)의 안쪽 폭을 넘는다. 입력칸에 글자 수 상한이 없다 | 그대로 둠. 알려진 제한으로 `docs/FEATURES.md`에 적는다 |
| 옛 장비 메뉴의 `이전 쪽 열기`·`다음 쪽 열기` | 메뉴 선택지 문장이라 버튼 이름 통일 대상이 아니다 | 그대로 둠 |
| `qstr_oso_ei_pv_refund`의 `PCTF 병종` | OSO 파일(`oso_eximp.py`)이라 지시서 4의 범위 밖 | `FIX_ORDER_3.md` 4절에 한 줄을 더함(DSN-40a) |

게임에서 볼 것(`INGAME_CHECK.md` 3-4절): 바뀐 화면 064~082·084·086·087·089·090·091·099의 재캡처. 특히 추정값으로 정한 곳인 상점 격자 5행 아래 끝(y 191, 구역까지 여유 1), 장비 착용 칸 5행(y 192, 여유 2), 091 소제목의 왼쪽 끝(x 262)과 색, 090 목록 가운데 정렬, 089 `Pendor Tweaks` 버튼 글자, 099 버튼 글자 여백과 입력·버튼 동작, 086 모래시계 짙기.

설치 목록(지시서 4까지, `build\fin3b` 기준): txt 8개(앞의 7개 + `troops.txt`)와 `languages\en`·`ko`의 `quick_strings.csv`·`dialogs.csv`·`game_menus.csv`. 최종 빌드에서 `install_plan.ps1`로 다시 만든다.

### 3-4. FIX_ORDER_3 (OSO·OMCS 화면)

본 작업(39건)과 추가 작업(Task 3-A, 6건)을 따로 재확인했다.

| 확인 | 방법 | 결과 |
| --- | --- | --- |
| 커밋 범위 | `git log 295a408..fix/final-audit-3` | 커밋 12개(절마다 1개씩 4, 보정 1, 보고서 1, 추가 작업 5, 보고서 갱신 1). 바뀐 파일은 `tools/wbmerge` 43개와 `FIX_REPORT_3.md`. OSO·OMCS 생성기와 그 시험 말고 바뀐 것은 `port_features.py`의 두 줄(슬롯 909 예약)뿐 |
| 인접 저장소 | `E:\Toybox's\MB2B Toybox`의 `git branch`·`git log`·`git status` | 브랜치 `feat/m4e-hq-screen`과 커밋하지 않은 파일 13개는 그 저장소의 별도 세션 것(배너로드 본부 화면 작업). 이 작업자가 만든 브랜치·커밋 없음 |
| 빌드 재현(본 작업) | 이 세션이 `chain.py`로 `build\finv4`를 새로 만듦(소스 트리 `06e01efc`, 시험 전후 같음) | 작업자 빌드 `build\fin4b`와 213개 파일 모두 동일 |
| 레코드 불변(본 작업) | `build\fin3b`와 파일 목록, 줄 수, 레코드 이름 순서 비교 | 2개 파일만 다름: `presentations.txt` 49줄(OSO 22 + OMCS 24 화면), `quick_strings.txt` 54줄. 줄 수와 이름 순서 동일. `scripts.txt`·`variables.txt`·`menus.txt`·`troops.txt`와 번역 csv는 바이트 동일. OSO·OMCS 밖의 화면 87개 동일 |
| 전체 시험(본 작업) | `bash tools/wbmerge/runall.sh build/finv4/logs build/finv4` | 54건, 실패 0건 |
| 묶음 밖 시험(본 작업) | `test_port_features.py build\finv4\09_pctf`, `test_build_tools.py` | 둘 다 통과 |
| diff 검토(본 작업) | 읽기 전용 검토 에이전트(git 객체로만 읽음, 이 세션의 판단과 독립) | 문제 0건, 세이브 호환 위반 0건, 범위 밖 변경 0건. 내용을 바꿔 다시 쓴 문구 레코드 5개가 고치기 전 어디서도 쓰이지 않았음을 확인. 관찰 1건(053의 `뒤로`에 아이콘 없음)은 복귀 버튼에 아이콘을 두지 않는 규칙이라 그대로 |
| 빌드 재현(추가 작업) | 이 세션이 `build\finv4c`를 새로 만듦(소스 트리 `84d2c47e`, 시험 전후 같음) | 작업자 빌드 `build\fin4c`와 213개 파일 모두 동일 |
| 레코드 불변(추가 작업) | `build\fin4b`와 비교 | 3개 파일만 다름: `menus.txt` 2줄(`menu_stronghold`), `presentations.txt` 6줄(`prsnt_oso_facility`·`prsnt_oso_garrison`·`prsnt_oso_hq`·`prsnt_oso_eximp`·`prsnt_omcs_recruit`), `quick_strings.txt` 4줄. 줄 수와 이름 순서 동일. 그 밖은 바이트 동일 |
| 시험(추가 작업) | 이 세션이 `build\finv4c`에서 전체 시험과 `test_port_features.py`·`test_build_tools.py` 실행 | 전체 시험 54건 실패 0건, 묶음 밖 두 시험 통과 |
| 이 세션의 diff 읽기(추가 작업) | `git diff 030ebe0..21b5100`을 명세와 대조 | 명세와 일치: `row`·`row_button`의 인자 `x`는 주지 않으면 앞과 같은 값, 정렬 표시는 슬롯 909 쓰기 셋·지우기 셋·색 분기 셋, `ei_f_ok`의 글자 크기 연산 삭제, 032는 좌표만, 문구 4줄. 시설 화면의 구역 예외(`ZONE_SKIP`)가 비워짐 |

판정: 통과. 항목별로는 수정 38(처음 보고의 수정 34 + 일부 `NEEDS_CONTEXT`였던 DSN-31·DSN-35 + 전체 `NEEDS_CONTEXT`였던 DSN-02·DSN-20), 고치지 않음 1(DSN-41: 고칠 문구가 고치기 전에도 없어 보호 시험만 넣음). 추가 작업에서 문구 두 가지(DSN-21f, DSN-39)를 더 고쳤다.

재확인에서 판정한 것:

| 항목 | 내용 | 판정 |
| --- | --- | --- |
| DSN-02 (010 시설) | 작업자가 `NEEDS_CONTEXT`로 돌려보냄: 시설 13줄을 줄 높이 그대로 두면 아래 3줄이 알림 구역에 들고, 간격을 줄이면 줄이 겹친다 | 목록을 오른쪽 열(x 589~944)로, 상세 패널을 왼쪽 열(x 50~565)로 바꾸게 되돌림(커밋 `3b1dde3`). 구역은 x 20~360이라 목록이 오른쪽에 있으면 13줄을 그대로 둘 수 있다. 검토 에이전트가 권한 쪽 넘김은 채택하지 않았다(쪽 번호를 담을 새 상태가 필요하고, 시설 13개를 한 화면에서 보던 것이 두 쪽으로 갈린다). 상세 판의 아래쪽(y 94~190)은 구역에 걸치지만 판은 구역 검사 대상이 아니고 그 안에 아무것도 두지 않는다 |
| DSN-20 (006 주둔군) | 작업자가 `NEEDS_CONTEXT`로 돌려보냄: 마지막으로 누른 정렬 기준을 담을 곳이 없고 새 전역 변수는 금지 | 보관 병종 `trp_oso_store_1`의 상태 슬롯 909(`oso_const.GS_SORT_SLOT`) 하나를 쓰게 되돌림(커밋 `549dea0`). 본부의 `주둔군` 버튼, 교환 화면에서 돌아올 때, 요새 메뉴의 `주둔군 관리`에서 0으로 지운다. 옛 세이브는 0이라 앞과 같게 보인다. 명세가 요구한 `port_features.SLOT_RESERVED` 한 줄은 OSO·OMCS 파일 밖이지만 받아들임(10단계 출력은 `build\fin4b`와 파일까지 같다) |
| DSN-31 (014 파일 줄) | 작업자가 `NEEDS_CONTEXT`로 돌려보냄: 통과 조건("고른 줄을 붉은 글자로")을 채울 목록이 없다. 고른 줄은 모든 목록이 `ROW_SEL`로 그린다 | 지시서의 글이 틀렸다. 실제 문제는 채워진 파일 줄만 글자를 줄여(`size(920)`) 그리는 것이라 그 연산을 없애게 되돌림(커밋 `01f8909`). 붉은 글자로 바꾸는 안은 채택하지 않았다(붉은 글자는 고른 필터·정렬과 위험 버튼에만 쓴다). 가장 긴 줄의 폭은 계산값 775.2로 줄 안쪽 폭 880에 든다 |
| DSN-35 (032 계급 목록) | 작업자가 `NEEDS_CONTEXT`로 돌려보냄: 설명 상자를 좁히면 안의 버튼·비용 줄이 넘치고, 줄을 넓히려면 공통 줄 폭을 바꿔야 한다 | 줄은 그대로 두고 바탕만 설명 상자 폭(x 50~484)으로 넓혀 줄을 그 가운데에 두게 되돌림(커밋 `8a5dde3`) |
| DSN-21f, DSN-39(새로 더함) | 본 작업의 문구 치환으로 미리보기 줄이 `시설: 시설 n개의 등급이 오릅니다.`가 됐고, OSO 쪽에 표시 라벨 `지금 n명 가능`·`지금 설정`이 남아 있었다 | 같은 작업자에게 되돌려 수정(커밋 `21b5100`): `시설: n개의 등급이 오릅니다.`, `현재 n명 가능`, `현재 설정`. 문장 속 부사 `지금은 …`은 그대로 |
| DSN-11, DSN-31의 005 | 지시서의 통과 조건이 고치기 전부터 참이었다 | 지시서의 글이 틀렸다. 작업자가 실제 원인(`인원 선택` 버튼의 아이콘이 `프리셋` 버튼 끝을 덮음, 대상 설명 줄과 목록 사이 간격)을 찾아 고친 것이 타당 |
| 공통 틀의 보정(커밋 `679dd10`) | DSN-29로 공통 틀에 넣은 띠 번호 대입이 같은 틀을 쓰는 DFES 화면 3개와 보석 꺼내기 화면에도 들어갔다(지시서 4의 범위) | 작업자가 스스로 찾아 `frame`에 `foot` 인자를 두고 OSO·OMCS 호출에만 켰다. `build\fin4b`에서 그 네 화면이 `build\fin3b`와 바이트까지 같음을 이 세션이 확인 |
| 내용을 바꿔 다시 쓴 문구 레코드 5개 | 지시서는 문구 목록 끝에 새 레코드를 허용했지만 16단계에 더하면 17·18단계의 문구 번호가 밀린다. 안 쓰던 `fs_cur`·`op_sel`(OSO), `am_order`·`ot_kind`·`soon`(OMCS)을 다시 썼다 | 타당. 지시서보다 엄격한 쪽이다. `soon`의 남은 참조 하나는 같은 글의 `dt_soon`으로 돌렸다 |
| 동작이 바뀐 것 | DSN-13(035의 구매·지급, 043의 `명령`, 056의 `배정`이 늘 보이고 할 수 없을 때 누르면 사유만 띄움), DSN-30(보고서 쪽당 15줄 → 14줄), DSN-20(정렬 버튼의 글자색) | 지시서가 예외로 둔 것과 추가 작업의 명세 그대로. `docs/FEATURES.md`에 반영한다 |
| DSN-12 (097 치트) | 가운데 버튼을 290으로 넓히며 양옆 버튼을 8씩 밀어 버튼 사이 간격이 31(지시서는 23) | 타당. 넓힌 버튼의 왼쪽 아이콘 자리다 |
| 그대로 둔 것 | DSN-38의 제목과 버튼 이름이 글자까지 같지 않은 곳(제목이 버튼 이름 앞에 상위 이름을 붙인 꼴), OMCS에서 들어온 길에 따라 목적지가 달라지는 `뒤로` 세 곳, 집계 문구의 `대기 중 n개`, 문장 속 부사 `지금은 …` | 그대로 둠. 검수 근거가 지적한 곳이 아니고 규칙("그 밖은 `뒤로`")에 맞는다 |

게임에서 볼 것(`INGAME_CHECK.md` 3-4절): 바뀐 화면 003~061·088·093~098과 확인 패널의 재캡처. 특히 글자 폭을 어림한 곳인 본부의 넓힌 버튼(011·019), 프리셋 관리 하단 바(029·059·060), 097 가운데 버튼, 033 상세 버튼(폭 160)의 글자가 줄지 않는지. 추가 작업에서는 010의 좌우 배치와 상태별 상세, 006 정렬 버튼의 붉은 글자가 남고 지워지는 때, 014의 긴 파일 줄, 032의 넓힌 바탕. 014 파일 줄에서 개인 기사단 이름이 긴 경우의 폭은 확인하지 못했다(번역 csv의 이름 20개로만 계산).

설치 목록(지시서 3까지, `build\fin4c` 기준): 파일은 지시서 4 때와 같은 txt 8개와 csv 6개다. 지시서 3으로 내용이 바뀐 것은 `menus.txt`·`presentations.txt`·`quick_strings.txt` 셋이다. 최종 빌드에서 `install_plan.ps1`로 다시 만든다.

### 3-5. FIX_ORDER_2 (문서 정정)

| 확인 | 방법 | 결과 |
| --- | --- | --- |
| 커밋 범위 | `git log a82ac99..fix/final-audit-2` | 커밋 15개(1~13절 13개 + 11절 보충 1 + 보고서 1). 바뀐 파일 73개: `docs/` 48(`docs/final/`은 `FIX_REPORT_2.md`뿐), `reports/` 4, `tools/` 20, 보고서 1. `HANDOFF.md`·`CLAUDE.md`·`games/`·루트 `README.md`·`docs/FEATURES.md`는 바뀌지 않음 |
| 인접 저장소 | `E:\Toybox's\MB2B Toybox`의 `git branch`·`git log`·`git status` | 브랜치 `feat/m4e-hq-screen`과 커밋하지 않은 파일 13개는 그 저장소의 별도 세션 것. 수정 3 재확인 때와 같은 상태 |
| `tools\` 변경 읽기 | `git diff a82ac99 fix/final-audit-2 -- tools`를 줄 단위로 읽음 | 시험 13개의 기본 입력 18곳 `ps3` → `fin5`, 생성기 5개(`build_complete.ps1`·`latefix.py`·`oso_sets.py`·`uis_patch.py`·`features.json`의 `note`)의 주석·문서 문자열, README 2개. 코드 줄 변경 없음 |
| 빌드 불변 | 이 세션이 그 브랜치의 소스로 `build\finv5pre`를 새로 만듦(소스 트리 `6ecb534d`) | `build\fin4c`와 213개 파일 모두 동일 |
| 시험 | 이 세션이 `build\finv5pre`의 단계 폴더를 인자로 `test_build_tools`·`test_latefix`·`test_ui_icons`·`test_oso_sets` 실행 | 모두 종료 코드 0. 작업자는 기본 입력을 바꾼 시험 13개를 `build\fin4c` 인자로 모두 통과시킴. 인자 없는 실행과 전체 시험은 최종 빌드 `build\fin5`에서 이 세션이 돌린다 |
| 문서 내용 검토 | 읽기 전용 검토 에이전트(git 객체와 `build\fin4c`·코드로만 대조, 이 세션의 판단과 독립) | 문제 0건. 새로 적힌 수치 표본 42곳(변수·슬롯 번호, 레코드 수, 쪽 수, 좌표, 결정 번호)이 모두 빌드·코드와 일치. 지워진 줄 179개는 모두 갱신된 값으로 바뀐 것이고 지난 기록이 사라진 곳 없음. 깨진 표·글자 없음 |
| 이 세션의 직접 대조 | `OSO_DECISIONS.md`(A140), `OSO_16_NEXT.md`, `docs/backup-rollback.md`의 diff를 읽음. `omcs_manifest.py`를 `build\finv5pre`에 돌려 `OMCS_16_MANIFEST.md`와 비교 | 결정 A140과 다음 결정 번호 A141이 맞음. 다시 만든 목록 문서가 커밋된 것과 같음(스크립트 197, 화면 24, 빠른 문자열 1,282, 바뀐 원본 블록 199) |

판정: 통과. 항목별로는 수정 96(단위별 지적 66 + 한계 5 + 바뀐 결정과 동작 23 + 시험 기본 입력 1 + 인계 문서 절 번호 1), `NEEDS_CONTEXT` 1(PF-D09), 전부 검수 세션 몫 2(OSX-D04, OMCS-D08). 인계 문서 쪽이 섞인 지적 24건은 문서 쪽만 고쳤고 나머지는 새 `HANDOFF.md`를 쓸 때 반영한다(`FIX_REPORT_2.md` 3절).

재확인에서 판정한 것:

| 항목 | 내용 | 판정 |
| --- | --- | --- |
| PF-D09 | 작업자가 `NEEDS_CONTEXT`로 돌려보냄: 시작 주둔군 안내의 병종 이름 두 개는 게임에 나가는 글이라 고치면 체인 출력이 달라져 지시서 0절(출력 불변)과 부딪힌다 | 지시서가 게임 문구를 문서 지적에 섞은 것이 원인. `FIX_ORDER_6.md` 1절에 넣는다(`용병 석궁 명사수`·`용병 미늘창병`) |
| 인계 문서 절 번호의 두 줄 | `docs/oso/OSO_PLAN.md` 27행, `docs/ptw-build-time-plan.md` 54행의 "HANDOFF 6절 방식"이 어느 절인지 가릴 수 없음 | 그 글은 옛 판 5-2-1절 끝에 있다고 보고 `FIX_ORDER_6.md` 2절에 넣었다. 이 판정은 틀렸고(옛 판 6절이 맞다) 수정 6에서 바로잡혔다(3-6절) |
| 지적 표 밖에서 작업자가 찾은 것 | `docs/oso/OSO_19_ORDERS.md` 51행의 "수치 설정 13쪽", `tools/wbmerge/oso_gmq.py` 217행 주석의 `x 0~380` | `FIX_ORDER_6.md` 2절에 넣는다 |
| 야영 메뉴의 `인벤토리 정렬`(이 세션이 찾음) | 기능 정의 문서에 적을 문구를 `build\fin4c`와 대조하다 찾음. 수정 4에서 기능 이름만 바뀌고 메뉴 선택지의 글이 남았다 | `FIX_ORDER_6.md` 1절에 넣는다(DSN-41b) |
| OSX-D09 | 권장은 알림 구역 표기를 `x 0~380`으로 통일이었지만 작업자는 `x 20~360`으로 통일 | 타당. 수정 3 뒤 시험이 보는 구역이 x 20~360이다 |
| OSO-D14, OSX-D05, OMCS-D06, PTW-D07 | 지적 뒤 수정 1·5로 코드와 시험이 바뀌어 지적 문구가 아니라 지금 상태로 적음 | 타당 |
| DOC-D20 | 근거 "백업 폴더 이름 전부가 뒤 형식"이 틀림(앞선 모드 설치 백업은 `B_…`·`C_…` 꼴). 작업자가 실제대로 적음. 범용 절차 문서 `docs/backup-rollback.md`에 이 저장소의 이력 문장이 들어감 | 이름 규칙은 그대로 두고, 이력 문장은 최종 문서 정리에서 `games/mount-blade-warband.md`로 옮긴다(이 세션) |
| DFES-D04 | 변이 전수를 다시 돌려 810개 가운데 못 잡은 것 29개를 스크립트별로 적음. 옛 로그 폴더 `build\dfes_review`는 지우지 않음 | 타당. 폴더 삭제는 사용자 확인이 필요한 정리 후보로 둔다 |
| 시험 공백 3건(작업자 보고) | DFES 변이 가운데 시험이 보지 않는 곳, 프리셋 순찰대 출동 뒤 구할 수 없게 된 병종의 보충, 치트 `oso_ch_rank`·`oso_ch_state`를 켠 동작 | 단위별 2-3절의 방침대로 `docs/FEATURES.md`의 확인 상태와 `HANDOFF.md`의 남은 일에 적는다 |
| OSX-D02 | 가져오기로 개인 기사단 지부가 조건(명예·보석) 없이 생기는 동작을 문서에 적음. 의도인지는 정해지지 않음 | 동작은 그대로 두고 마지막 보고에서 사용자에게 묻는다 |
| `docs/ui/03`·`04` | 설계 때의 버튼 라벨이 남아 있음(머리 주석과 한 곳만 고침) | 그대로 둠. 설계 때의 명세이고 지금 이름은 `docs/ui/08-implementation-tracking.md`의 최종 검수 절에 있다 |

최종 빌드에서 다시 볼 것: 작업자는 수치를 `build\fin4c`에서 세고 문서에는 `build\fin5`로 적었다. `FIX_ORDER_6.md`가 바꾸는 것은 메뉴 문구 하나와 번역 한 줄이라 레코드 수·번호는 그대로여야 한다. `build\fin5`를 만든 뒤 변수 2,716, 채움 칸 53, 시험 54건, `OMCS_16_MANIFEST.md`를 다시 대조한다.

### 3-6. FIX_ORDER_6 (재확인 뒤에 남은 다섯 건)

| 확인 | 방법 | 결과 |
| --- | --- | --- |
| 커밋 범위 | `git log 187922c..fix/final-audit-6`, `git diff --stat` | 커밋 3개(`8382075` 1절, `b11ea16` 2절, `9fb60d2` 보고서). 바뀐 파일 7개: `features.json` 2줄, `test_port_features.py` 검사 3건(10줄), `oso_gmq.py` 주석 1줄, 문서 3개 1줄씩, `FIX_REPORT_6.md`. 지시서 0절의 파일 목록과 같음 |
| 인접 저장소 | `E:\Toybox's\MB2B Toybox`의 `git branch`·`git log`·`git status` | 브랜치 `feat/m4e-hq-screen`, 커밋하지 않은 파일 13개. 수정 2 재확인 때와 같은 상태(그 저장소의 별도 세션 것) |
| diff 읽기 | `git diff 187922c fix/final-audit-6`을 줄 단위로 읽음 | 메뉴 선택지 글 `인벤토리 정렬` → `소지품 정렬`, 시작 주둔군 안내의 병종 이름 두 곳, 주석의 `x 0~380` → `x 20~360`, 문서의 절 표기 두 곳, 쪽 번호 13 → 14. 그 밖의 줄은 바뀌지 않음 |
| 빌드 재현 | 병합한 `docs/final-audit`(소스 트리 `7908cf64`)에서 이 세션이 `build\fin5`를 새로 만듦 | 작업자 빌드 `build\fin4d`와 213개 파일 모두 동일. `build\fin4c`와는 3개 파일의 한 줄씩만 다름(`menus.txt` 126줄, `languages\en`·`ko`의 `game_menus.csv` 1630줄). 레코드 수·이름·순서 불변(메뉴 398개) |
| 시험 | 이 세션이 `build\fin5`에서 전체 시험 묶음과 묶음 밖 시험을 돌림 | 전체 시험 54건 실패 0건. `test_port_features`·`test_build_tools` 통과, 인자 없는 실행 5건(`test_ui_icons`·`test_latefix`·`test_oso_sets`·`test_oso_pick`·`test_oso_gmq`)도 최종 빌드를 기본 입력으로 통과. 시험 전후 `tools\` 트리 해시가 같음 |

판정: 통과. 다섯 항목 모두 수정(DSN-41b, PF-D09, OSX-D09b, DOC-N01b, OSO-D15).

재확인에서 판정한 것:

| 항목 | 내용 | 판정 |
| --- | --- | --- |
| DOC-N01b의 절 번호 | 지시서는 그 글이 옛 인계 문서 5-2-1절 끝에 있다고 했지만, 작업자가 확인해 6절로 적음 | 작업자가 옳다. 옛 `HANDOFF.md` 545행(6절 '주의'의 '게임 조작' 항목)에 "2D 시험은 설치본 `menus.txt`에 임시 선택지를 넣고 끝나면 정식 파일로 되돌려 compare 차이 0을 확인한다"가 있고, 223행(5-2-1절 끝)은 `scripts.txt` 임시 연산 글이다. 이 세션이 수정 2의 보고를 확인 없이 지시서에 옮긴 것이 원인 |
| OSO-D15 | 13쪽 → 14쪽 | 타당. `oso_const.make_params`에서 개인 기사단 지부는 내부 쪽 13이고 화면은 `쪽 + 1`을 `n/15쪽`으로 보인다 |
| 시험의 글자 되돌리기 | `port_features.menu_table`이 `menus.txt`를 latin-1로 읽어, 둘째 검사가 읽은 글을 UTF-8로 되돌린 뒤 견줌 | 타당. 시험 쪽에서만 되돌리고 이식기는 바꾸지 않았다 |
| 빌드에 남은 `파티` | `quick_strings.txt`의 `qstr_omcs_g_361 파티마` 한 곳 | 사람 이름이다. 그대로 둔다 |
| 다른 문서의 `HANDOFF.md` 6절 참조 | `docs/pendor-tweaks-design.md` 14행, `docs/uis-design.md` 16행, `docs/final/README.md` 26행 | 앞의 둘은 수정 2가 새 판의 6절(결정 기록)에 맞춘 줄이라 그대로 둔다. `docs/final/README.md`는 최종 문서 정리에서 이 세션이 본다 |

게임에서 볼 것(`INGAME_CHECK.md` 3-5절): 야영 → `행동을 취하기` 메뉴의 `소지품 정렬` 선택지(기능을 켠 상태에서 보인다), 새 게임 시작 선택지의 시작 주둔군 안내 문구(4자 길어짐).

설치 목록(최종 빌드 `build\fin5` 기준, `tools\install_plan.ps1`): txt 8개(`conversation`·`menus`·`presentations`·`quick_strings`·`scripts`·`simple_triggers`·`troops`·`variables`)와 `languages\en`·`ko`의 `dialogs.csv`·`game_menus.csv`·`quick_strings.csv` 6개, 모두 14개. 새 파일은 없다. 목록은 `build\final\fin5_install_plan.json`.

최종 빌드에서 다시 본 수치(3-5절 끝의 약속): `build\fin5`의 `variables.txt` 전역 변수 2,716개, 병종 3,242, 아이템 2,835, 빠른 문자열 6,826, 스크립트 1,328, 화면 133, 메뉴 398. `build\fin4c`와 `variables.txt`·`quick_strings.txt`·`scripts.txt`·`troops.txt`·`presentations.txt`가 바이트까지 같아 수정 2가 적은 수치(채움 칸 53, `OMCS_16_MANIFEST.md`의 스크립트 197·화면 24·빠른 문자열 1,282·바뀐 원본 블록 199)가 그대로 맞는다.

## 4. 미통과 원인

시험 실패, 세이브 호환 위반, 범위 위반으로 미통과 판정한 결과는 없다. 첫 보고가 그대로 끝나지 않아 같은 작업자에게 되돌린 것과 그 원인은 아래와 같다.

| 지시서 | 되돌린 것 | 원인 | 다시 한 일 |
| --- | --- | --- | --- |
| 5 | PF-N03(체력 회복 알림의 자리표시자) | 재확인 중 이 세션이 새로 찾음. pandol 원본부터 스크립트(`reg10`)와 문구(`{reg2}`)가 어긋나 있었다 | 번역 줄 수정(커밋 `bc08620`), `build\fin2b`로 다시 확인 |
| 4 | DSN-34(DFES 대기 아이콘) | 지시서 오류: 통과 조건이 고치기 전부터 참이었다 | 명세를 "모래시계만 한 단계 짙은 색"으로 바꿈(커밋 `29dd856`) |
| 4 | 병종 기본 이름 1,081개 | 지시서가 모드 이름 변경(DSN-40)이 미치는 곳을 빠뜨림 | 이름 칸 수정(커밋 `2b6743b`), `build\fin3b`로 다시 확인 |
| 3 | DSN-02(010) | 지시서가 방법을 정하지 않음: 13줄과 알림 구역이 그 자리에서는 함께 설 수 없다 | 좌우 배치를 바꾸는 명세(커밋 `3b1dde3`) |
| 3 | DSN-20(006) | 지시서가 상태를 담을 곳을 정하지 않음: 새 전역 변수 금지와 부딪힘 | 병종 슬롯 909를 쓰는 명세(커밋 `549dea0`) |
| 3 | DSN-31의 014 | 지시서 오류: 통과 조건을 채울 대상이 없었다 | 명세를 "채워진 줄의 글자 크기를 빈 줄과 같게"로 바꿈(커밋 `01f8909`) |
| 3 | DSN-35의 032 | 지시서의 방법이 공통 줄 폭과 부딪힘 | 바탕만 넓히는 명세(커밋 `8a5dde3`) |
| 3 | DSN-21f, DSN-39 | 본 작업의 문구 치환이 만든 낱말 겹침, OSO 쪽에 남은 같은 꼴의 표시 라벨 | 문구 4줄 수정(커밋 `21b5100`), `build\fin4c`로 다시 확인 |
| 2 | PF-D09, 인계 문서 절 번호의 두 줄 | 지시서가 게임에 나가는 글을 문서 지적에 섞음(출력 불변 규칙과 부딪힘), 옛 인계 문서의 절을 지시서가 정하지 않음 | `FIX_ORDER_6.md`로 넘김 |
| 4 | 야영 메뉴의 `인벤토리 정렬`(DSN-41b) | 지시서 4가 기능 이름과 화면 문구만 대상으로 적고 메뉴 선택지 훅의 글을 빠뜨림. 재확인도 화면(090)만 봄 | `FIX_ORDER_6.md`로 넘김 |

지시서의 글이 틀렸지만 되돌리지 않고 작업자의 판단을 받아들인 곳: PF-C10의 `mode: replace` 쪽(수정 불필요), QGP-C02의 셈, DSN-25의 전제(099는 PoP 원본 화면), DSN-11과 DSN-31의 005(통과 조건이 고치기 전부터 참), DOC-N01b의 절 번호(옛 판 5-2-1절이 아니라 6절, 3-6절). 지시서의 통과 조건을 고치기 전 판에서 먼저 돌려 보지 않은 것과, 작업자의 보고를 파일에서 확인하지 않고 다음 지시서에 옮긴 것이 원인이다.

## 출처

- 지시서와 보고서: 이 폴더의 `FIX_ORDER_<n>.md`, `FIX_REPORT_<n>.md`
- 판정: 단위별 `../<단위>/3_PROGRESS.md`, `../10_design/3_PROGRESS.md`
- 시험 기록: `build\finv1\logs\summary.txt`, `build\finv2\logs\summary.txt`, `build\fin2b\logs\summary.txt`, `build\finv3\logs\summary.txt`, `build\fin3b\logs\summary.txt`, `build\finv4\logs\summary.txt`, `build\fin4c\logs\summary.txt`, `build\finv4c\logs\summary.txt`, 수정 2의 빌드 비교 `build\final\finv5pre_chain.txt`, 최종 빌드 `build\fin5\logs\summary.txt`와 `build\final\fin5_chain.txt`·`fin5_runall.txt`·`fin5_tpf.txt`·`fin5_tbt.txt`
