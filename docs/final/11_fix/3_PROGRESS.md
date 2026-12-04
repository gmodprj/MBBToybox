# 수정 작업 진행 기록

Dec 04, 2026 · @claude

수정 지시서를 하위 작업자에게 넘기고 이 세션이 다시 확인한 기록이다. 기준 빌드 `build\ps3`, 기준일 2026-12-04. 지시서 1(코드 결함 44건), 지시서 5(남긴 코드 지적 36건), 지시서 4(PCTF·상점·보석 주머니·pandol 기능·Pendor Tweaks·DFES 화면 16건)는 재확인을 통과해 `docs/final-audit`에 병합했고, 지시서 3·2는 차례로 진행한다.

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

(대기)

### 3-5. FIX_ORDER_2 (문서 정정)

(대기)

## 4. 미통과 원인

지금까지 미통과로 되돌린 것은 없다.

## 출처

- 지시서와 보고서: 이 폴더의 `FIX_ORDER_<n>.md`, `FIX_REPORT_<n>.md`
- 판정: 단위별 `../<단위>/3_PROGRESS.md`, `../10_design/3_PROGRESS.md`
- 시험 기록: `build\finv1\logs\summary.txt`, `build\finv2\logs\summary.txt`, `build\fin2b\logs\summary.txt`, `build\finv3\logs\summary.txt`, `build\fin3b\logs\summary.txt`
