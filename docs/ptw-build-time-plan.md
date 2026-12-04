# Pendor Tweaks 영지 건설 시간·기사단 요새 재건 기간 작업 계획

Nov 28, 2026 · @claude

Pendor Tweaks(빌드 11단계)에 설정 4개(도시·성·마을 건설 시간 %, 기사단 요새 재건 기간 1~60일)를 더하는 작업 순서다. 설계·실측은 `docs/pendor-tweaks-design.md` 17절. **상태: 2026-11-29 완료·설치(결과 `docs/pendor-tweaks-design.md` 17-7절). 이 문서의 '끝에 8개'는 FIX-4 표식 때문에 채움 칸으로 바꿨다.**

## 1. 기준 정보

| 항목 | 값 |
| --- | --- |
| 게임 | Warband 1.174 (Steam), 실행 WSE2 x64 1.1.5.6 |
| 대상 | `Modules\Prophesy of Pendor Complete`, 설치본 `build\iphead_full`(2026-11-28) |
| 현재 트윅 | 설정 38개, `tweaks_layout.json` `base` 1694 |
| 기준일 | 2026-11-28 |

## 2. 범위

| 키 | 화면 이름 | 종류·기본·범위 | 연결 | 생성기 변경 |
| --- | --- | --- | --- | --- |
| `build_time_town_pct` | 도시 건설 시간 % | pct 100, 1~40000 | `menu_center_improve` 머리, `assign reg6 :l5` 앞 | 없음(메뉴 훅 있음) |
| `build_time_castle_pct` | 성 건설 시간 % | pct 100, 1~40000 | 같은 곳(성 조건) | 없음 |
| `build_time_village_pct` | 마을 건설 시간 % | pct 100, 1~40000 | 같은 곳(마을 조건) | 없음 |
| `stronghold_rebuild_days` | 기사단 요새 재건 기간(일, 원본 60) | val 60, 1~60 | 단순 트리거 #90, `gt order_stronghold_upgrade_days 0` 앞에서 남은 일수를 설정 값 이하로 자름 | **`simple` 훅 대상 추가** |

범위 밖: 대사의 '약 2개월' 문구, 진행 중인 건설의 남은 시간, 17-6절 후속 후보(대장장이·병참관·숨은 야영지).

## 3. 선행 조건

1. **다른 세션의 작업이 `develop`에 병합된 뒤 시작한다.** 지금 `feat/pandol-via-npc2`에 커밋되지 않은 `features.json`·`pf_hooks.py`·`port_features.py` 변경이 있다. 11단계 입력은 10단계 출력이고 `tweaks_layout.json`의 채움 칸이 pandol 변수 수에 따라 달라지므로, 그 변경이 들어간 `develop`에서 `feat/ptw-build-time`을 분기한다.
2. 이 작업이 고치는 파일: `tools/wbmerge/ptw_tweaks.py`, `test_ptw_tweaks.py`, `tweaks.json`, `tweaks_selected.txt`, `tweaks_layout.json`(빌드가 갱신), `docs/pendor-tweaks-design.md`, `HANDOFF.md`. 다른 세션 파일(`features.json`·`port_features.py`·`pf_hooks.py`)은 건드리지 않는다. 겹칠 수 있는 파일은 `HANDOFF.md`뿐.
3. 게임이 꺼져 있을 때만 설치한다.

## 4. 작업 단계

| 단계 | 할 일 | 통과 조건 |
| --- | --- | --- |
| W1 | 10단계 출력(`build\features_build` 또는 새 빌드)에서 기준 연산 재확인: `menu_center_improve` 머리의 `assign reg6 :l5` 1개, 단순 트리거 중 `val_sub order_stronghold_upgrade_days 1`을 가진 것 1개(간격 24), 그 안 `gt order_stronghold_upgrade_days 0` 1개 | 모두 1개. 다르면 멈추고 17절 표를 고친다 |
| W2 | `ptw_tweaks.py`에 `simple` 훅 대상 추가: 훅의 `simple`(식별 연산)로 단순 트리거를 찾고(유일), `interval` 확인, before·after와 custom만 허용, `simple_triggers.txt`에 쓰기. `ptw_tick` 편집보다 먼저 쓰고 tick이 다시 읽는 순서 유지. 로그 `results`에 `simple:<번호>` 기록. `tweaks.json` `about`에 설명 한 줄 | 기존 38개 빌드 결과가 바이트 그대로(새 키를 고르지 않으면 항등) |
| W3 | `tweaks.json`에 설정 4개(17-2·17-4절 훅 그대로), `tweaks_selected.txt`에 4줄(주석 `2026-11-xx 영지 건설·요새 재건`) | `ptw_tweaks.py`가 오류 없이 출력 |
| W4 | `test_ptw_tweaks.py` 보강: (a) simple 대상 보정 블록을 빼면 원본 트리거와 같음, 다른 단순 트리거·수 불변 (b) 해석기로 건설 일수: 비용 10000·공학 0에서 기본, 50%, 1%(최소 1일), 200%, 도시·성·마을 조건이 서로 섞이지 않음 (c) 재건: 남은 60·설정 1 → 그날 완공(0), 설정 60 → 59, 남은 10·설정 30 → 9 | 시험 전부 통과, `validate.py` 오류 0 |
| W5 | `pwsh -File tools\build_complete.ps1 -Dst build\ptwbuild_full`, `overlay.py compare <Complete> build\ptwbuild_full` | 빌드 오류 0, 차이는 11단계 txt(`variables`·`quick_strings`·`scripts`·`menus`·`simple_triggers`·`presentations`)와 `languages` csv만. `tweaks_layout.json` 갱신분(끝에 8개) 커밋 |
| W6 | 설치: 게임 종료 확인 → 바뀐 파일과 세이브를 `backup\ptwbuild_<날짜>`에 복사 → 바뀐 파일만 Complete에 복사 → 다시 compare | 차이 0 |
| W7 | 게임 내 시험(마지막에 한 번, 에이전트가 직접, `sg01` 저장 안 함). 5절 | 5절 항목 모두 확인 |
| W8 | 문서: 설계 17절에 결과, 인계 문서(옛 판 `docs/archive/HANDOFF_2026-12-03.md`) 1절 표·5-3절(설정 42개, 백업 위치, 미확인), `games/mount-blade-warband.md`에 새로 안 사실(있으면) | — |
| W9 | 커밋 → `develop` 병합(로컬 전용, 푸시·PR 없음) | — |

## 5. 게임 내 시험 (W7)

| 항목 | 방법 | 기대 |
| --- | --- | --- |
| 설정 화면 | 모드 설정 → `Pendor Tweaks`, 새 묶음 `영지 건설` 3행, `기사단` 묶음에 재건 기간 1행. 값 입력·`기본값으로`·저장·재로드 | 기본 100·100·100·60, 글꼴 깨짐 없음 |
| 건설 일수 표시 | 플레이어 소유 도시·성·마을에서 건물 선택 화면의 일수를 기본과 비교(도시 50%, 성 200%, 마을 1%) | 기본 대비 올림 비율, 마을은 1일, 비용 불변 |
| 건설 진행·완료 | 1%로 시작 → 영지 관리의 남은 일수 1일 → 하루 대기 | 완료 메시지, 수입 반영 |
| 요새 재건 | 실제 진행은 뱀 요새 점령·기사단장 추대가 필요해, 설치본 `menus.txt`에 임시 선택지(퀘스트 슬롯 11 = 6, `order_stronghold_upgrade_days` = 60)를 넣어 시험하고 끝나면 정식 파일로 되돌려 compare 0(`docs/archive/HANDOFF_2026-12-03.md` 6절의 방식) | 설정 1: 다음 일일 트리거에서 '재건 완료' 메시지·종소리. 설정 60: 하루 뒤 59 |
| 회귀 | 위 시험 중 스크립트 오류 | 0, 정상 종료 |

플레이어 소유 영지가 없으면 임시 선택지로 시험 세션 안에서만 소유를 준다(2026-11-26 예산 보고서 시험과 같은 방식, 세이브는 저장하지 않음).

## 6. 위험과 대응

| 위험 | 대응 |
| --- | --- |
| 다른 세션 병합 뒤 기준 연산이 달라짐 | W1에서 멈추고 설계 표 갱신 |
| 단순 트리거 편집이 `ptw_tick`과 충돌 | 같은 파일을 순서대로 읽고 쓴다. W4(a)와 기존 tick 시험이 함께 통과해야 함 |
| 메뉴 머리의 `reg6`가 결과 실행 전에 다른 값으로 덮임 | 원본 구조 그대로(보정은 `:l5`에만). W7 건설 진행에서 실제 남은 일수로 확인 |
| 영지 종류 판정 오류(성이 도시로 잡힘 등) | W4(b)에서 슬롯 0 값 2·3·4 각각 시험 |
| `HANDOFF.md` 동시 수정 | 병합 시 충돌이면 두 내용을 모두 남긴다 |

## 7. 이후 추가 후보 (사용자 결정 대기)

설계 17-6절: 기사단 대장장이 제작 기간, 병참관 말 준비 기간(요새와 같은 방식으로 바로 가능), 숨은 야영지 재건. 고르면 이 계획 W3·W4에 같은 형식으로 더한다.

## 출처

- 설치본 해석(2026-11-28): `Modules\Prophesy of Pendor Complete`의 `menus.txt`(`menu_center_improve`·`menu_center_manage`·`menu_stronghold`), `scripts.txt`(`get_improvement_details`), `simple_triggers.txt`(#76·#90), `conversation.txt`(`dlga_start:close_window.67`)
- 저장소: `docs/pendor-tweaks-design.md` 15~17절, 인계 문서 옛 판(`docs/archive/HANDOFF_2026-12-03.md`) 5-3절, `tools/wbmerge/ptw_tweaks.py`·`tweaks.json`
