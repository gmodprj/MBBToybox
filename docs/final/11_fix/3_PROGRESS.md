# 수정 작업 진행 기록

Dec 04, 2026 · @claude

수정 지시서를 하위 작업자에게 넘기고 이 세션이 다시 확인한 기록이다. 기준 빌드 `build\ps3`, 기준일 2026-12-04. 지시서 1(코드 결함 44건)은 재확인을 통과해 `docs/final-audit`에 병합했고, 지시서 5·4·3·2는 차례로 진행한다.

## 1. 시간순 기록

| 때 | 일 |
| --- | --- |
| 2026-12-04 | `FIX_ORDER_1.md`(코드 결함 44건) 위임. 하위 세션 시작 도구가 거부되어 하위 에이전트로 진행(범위 고정 문구, 절대경로 규칙 포함) |
| 2026-12-04 | 디자인 검수 판정(`../10_design/3_PROGRESS.md`): 지적 201건 가운데 확정 100, 남김 84, 기각 16, 보류 1 |
| 2026-12-04 | 사용자 지시 "남긴 것도 전부 지시서에 추가해서 수정". 디자인 남김·보류 85건을 모두 확정으로 재판정(확정 185, 기각 16), 수정 항목 DSN-23~41 추가. 화면 수정 지시서를 모드별 둘로 나눔(`FIX_ORDER_3.md` OSO·OMCS, `FIX_ORDER_4.md` 그 밖) |
| 2026-12-04 | 같은 지시를 코드 검수의 남김 34건에도 적용(이 세션의 해석). 31건을 `FIX_ORDER_5.md`로, 3건은 까닭을 적어 그대로 둠(2절) |
| 2026-12-04 | `FIX_ORDER_1.md` 결과 수령(`FIX_REPORT_1.md`), 재확인 통과(3절), `docs/final-audit`에 `--no-ff` 병합 |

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

### 3-2. FIX_ORDER_5 (코드 남김 재판정 31건 + 재확인에서 나온 4건)

(대기)

### 3-3. FIX_ORDER_4 (PCTF·상점·보석 주머니·pandol 기능·Pendor Tweaks·DFES 화면)

(대기)

### 3-4. FIX_ORDER_3 (OSO·OMCS 화면)

(대기)

### 3-5. FIX_ORDER_2 (문서 정정)

(대기)

## 4. 미통과 원인

지금까지 미통과로 되돌린 것은 없다.

## 출처

- 지시서와 보고서: 이 폴더의 `FIX_ORDER_<n>.md`, `FIX_REPORT_<n>.md`
- 판정: 단위별 `../<단위>/3_PROGRESS.md`, `../10_design/3_PROGRESS.md`
- 시험 기록: `build\finv1\logs\summary.txt`
