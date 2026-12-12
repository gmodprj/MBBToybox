# G5 수정 결과 검토 — 지시서 7

## 1. 지적

없음.

## 2. 지시와 다르게 한 것의 판정

- A `latefix.py`: 옳다. `_plan_strings`까지 성공한 뒤 번역 파일을 쓰므로 검증 실패에 따른 부분 적용을 막는다(`repo/tools/wbmerge/latefix.py:274`).
- B `rtc_patch.py`: 옳다. `ui_lines(spare=False)`로 `fx4`의 19줄을 인식하면서 새 20줄과 기존 19·18·12줄도 유지한다(`repo/tools/wbmerge/rtc_patch.py:1339`, `:1363`).
- D `nfr_logic.py`: 옳다. 외교 화면 감지는 넷째 값이 0일 때만 실행되어 값 2가 1로 덮이지 않고, 0·1의 기존 의미도 유지된다(`repo/tools/wbmerge/nfr_logic.py:206`).
- E `test_ptw_tweaks.py`: 옳다. 지정된 `tweaks.json` 표시 이름의 옛 용어 잔존을 직접 검사한다(`repo/tools/wbmerge/test_ptw_tweaks.py:802`).

## 3. 최종 코드에서 이행을 확인한 항목

- `V012` — 20번 이름표와 19줄 `fx4`·기존 19/18/12줄 제거 경로: `repo/tools/wbmerge/rtc_patch.py:167`, `:1339`, `:1357`, `:1363`.
- `X1` — 공세 알림의 정확한 옛값·새값과 단일 행 교체: `repo/tools/wbmerge/latefix.py:175`, `:252`.
- `X2` — `지도력`·`매력` 표시: `repo/tools/wbmerge/tweaks.json:29`, `:30`, `:34`; `repo/tools/wbmerge/omcs_ui_cmd.py:26`, `:27`; `repo/tools/wbmerge/omcs_growth.py:43`, `:108`; `repo/docs/FEATURES.md:83`, `:90`.
- `X3` — 정확한 키와 옛값·새값 비교: `repo/tools/wbmerge/latefix.py:172`, `:173`, `:218`.
- `X4` — `HOLD=7`과 구역 검사: `repo/tools/wbmerge/nfr_data.py:108`, `:121`; 넷째 값 2 보존·누적과 `nfr_tell`: `repo/tools/wbmerge/nfr_logic.py:206`, `:209`, `:211`, `:230`, `:233`; `dfes_tick` 갈고리: `repo/tools/wbmerge/nfr_patch.py:38`. `reg0`~`reg2` 보존은 `repo/tools/wbmerge/nfr_logic.py:161`, `:162`에서 확인했다.
- `X5` — 지정한 다섯 파일과 두 따옴표 변환 규칙: `repo/tools/wbmerge/latefix.py:171`, `:179`, `:225`.
- `X6` — 강화 조건 알림 세 줄의 어두운 색: `repo/tools/wbmerge/dpl_ui.py:262`, `:264`, `:266`.
- `X7` — `<TAB>`과 한 글자 키 변환 및 남은 영문 태그 중단: `repo/tools/wbmerge/latefix.py:189`, `:229`.
- `X8` — 도시·성 공용 문구 `모드 기능을 연다.`: `repo/tools/wbmerge/menu_group.py:36`.
- `X9` — 모든 CSV 값의 정확한 이름 치환: `repo/tools/wbmerge/latefix.py:174`, `:234`.
- `X10` — 붙은 부대 확인, 분리, 이동 순서: `repo/tools/wbmerge/nfr_logic.py:92`.

## 4. 확인하지 못한 것

- 생성 모듈 txt와 `languages\en`·`ko` 원본이 없어 X1·X3·X5·X7·X9의 실제 생성 결과, 변경 행 수, BOM·줄 끝·두 언어의 바이트 동일성을 독립 확인하지 못했다.
- `tests/summary.txt`와 시험 산출물이 없어 보고서에 적힌 단위 시험·추가 시험 통과 결과를 재확인하지 못했다.
- 23단계 생성 결과가 없어 최종 `dfes_tick` 본문과 `nfr_tell`의 실제 조립 위치·번호는 확인하지 못했다. 생성기와 시험 단정만 확인했다.
- 설치본, 사용자 `module_controls.ini`, 게임 캡처가 없어 `V012`의 저장된 20번 칸 표시와 나머지 게임 확인 항목은 판정하지 못했다.
- 전체 빌드와 세이브 호환 이름 목록 비교는 자료가 없어 확인하지 못했다.

## 5. 검토 범위

전부 읽음:

- `fix/FIX_COMMON.md`
- `fix/FIX_ORDER_7.md`
- `fix/FIX_REPORT_7.md`
- `diff/ORDER7.diff`
- `repo/tools/wbmerge/nfr_logic.py`
- `repo/tools/wbmerge/nfr_patch.py`
- `repo/tools/wbmerge/nfr_data.py`
- `repo/tools/wbmerge/dfes_dsl.py`
- `repo/tools/wbmerge/wbfmt.py`

관련 수정 구간과 호출부·단정을 읽음:

- `latefix.py`, `rtc_patch.py`, `dpl_ui.py`, `menu_group.py`
- `omcs_ui_cmd.py`, `omcs_growth.py`, `tweaks.json`
- `test_latefix.py`, `test_rtc.py`, `test_dpl.py`, `test_nfr.py`, `test_omcs_growth.py`, `test_omcs_preset.py`, `test_menu_group.py`, `test_ptw_tweaks.py`
- `omcs_vm.py`, `test_oso.py`, `third_party/wreck/header_operations.py`
- `HANDOFF.md`, `docs/FEATURES.md`, `docs/nfr/NFR_01_DESIGN.md`, `docs/rtc/RTC_02_IMPLEMENTATION.md`, `tools/wbmerge/README.md`, `tools/build_complete.ps1`