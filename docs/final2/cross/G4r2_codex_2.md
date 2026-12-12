# G4 수정 지시서 2차 검토 — RTC(전장 지휘), SAI(병사 AI)

## 1. 지적

| 번호 | 단위·항목 ID | 관점 | 심각도 | 근거(`파일:줄`) | 지적(무엇이 틀렸나, 그대로 따르면 어떻게 되나) | 고칠 방향 |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | `FIX_COMMON` 3절·`RTC` 0절·`SAI` 0절 | C·E·G | 중 | `repo/tools/wbmerge/port_features.py:42,49,639-649`, `repo/HANDOFF.md:220` | `FIX_COMMON`은 모든 새 슬롯을 `SLOT_RESERVED`와 슬롯 검사에 넣으라고 하지만, RTC·SAI 머리말은 에이전트·팀 슬롯은 대상이 아니며 `SLOT_RESERVED`를 건드리지 말라고 한다. 코드에는 `agent`·`team` 슬롯 종류가 존재하므로 “넣을 자리가 없다”는 설명도 맞지 않는다. 더구나 `plan_slots`는 대상 모듈이 그 번호를 이미 쓰지 않으면 647~648행에서 건너뛰므로, 예약 집합에 번호만 넣어도 이후 RTC·SAI가 쓸 번호와의 직접 충돌을 막지 못한다. 작업자가 어느 규칙을 따라야 할지 추측해야 하며, RTC의 새 1213~1215에는 SAI와 같은 입력 모듈 충돌 검사도 지시되지 않았다. | 공통 규칙과 두 단위의 예외를 하나로 정한다. 전투용 에이전트·팀 슬롯을 `SLOT_RESERVED`에서 제외한다면 단위 생성기의 전체 입력 슬롯 검사를 필수로 명시하고 RTC에 1213~1215 검사를 추가한다. 반대로 `SLOT_RESERVED`로 보호하려면 `plan_slots`가 예약 번호의 직접 사용도 충돌로 처리하도록 코드와 시험까지 정한다. `HANDOFF.md:220`도 같은 규칙으로 맞춘다. |
| 2 | `U12` | B·D·F | 중 | `repo/tools/wbmerge/rtc_patch.py:670-680,750-751`, `repo/tools/wbmerge/test_rtc.py:171-177,249-250`, `repo/games/mount-blade-warband.md:194` | 새 `rtc_line_join`의 첫 순회는 `SLOT_TK`만 보고 `SLOT_TN` 최댓값을 구한다. 기존 `line_keep`은 살아 있음·도주하지 않음·현재 대형 일치를 모두 확인한다. `try_for_agents`에는 죽은 에이전트도 남고, 기존 해석기도 `body`의 죽은 에이전트를 순회한다. 따라서 마지막 자리에 있던 병사가 죽거나 도주·대형 변경을 해도 그 자리 번호가 최댓값에 남아 증원이 사망자 뒤의 빈 행으로 밀린다. 제시된 시험에는 사망·도주·대형 변경 뒤 증원이 없다. | 한 줄 인원 `SLOT_TP`는 기존 줄 기록에서 보존하되, 다음 자리 번호의 최댓값은 살아 있고 사람이며 도주하지 않고 현재 대형이 같은 병사만으로 구한다. 유효 병사가 하나도 없으면 보존한 `SLOT_TP`로 자리 번호 0부터 다시 시작한다. 대형이 달라진 병사의 낡은 `SLOT_TK`도 정리한다. 마지막 자리 사망·도주·대형 변경과 전원 사망 후 증원 시험을 더한다. |
| 3 | `SAI-T03` | A·F | 중 | `repo/tools/wbmerge/third_party/wreck/header_operations.py:2722-2725`, `repo/tools/wbmerge/test_sai.py:101-104` | 헤더는 적 캐시가 거리순 최대 16칸이라고 명시한다. 그러나 지시서는 `cache_cap = None`을 기본으로 두고 숫자를 따로 넣었을 때만 거리순으로 자르게 한다. 어느 통과 조건도 `cache_cap`을 설정하지 않으므로 고친 뒤에도 모든 실제 시험은 지금처럼 적 전원을 캐시에 넣는다. 제목의 “엔진 설명에 맞춘다”가 달성되지 않고, 17번째 이후 적에 기대는 결함도 시험을 통과한다. | 기본값을 16으로 두고 항상 거리순으로 캐시를 만든다. 무제한 모드가 꼭 필요하면 해당 시험에서만 명시적으로 선택하게 한다. 적 17명 이상을 서로 다른 거리에 놓고 반환 수 16과 가까운 순서를 단정한다. |
| 4 | `SAI-T03` | A·B·F | 중 | `repo/tools/wbmerge/third_party/wreck/header_operations.py:2670-2671`, `repo/tools/wbmerge/test_sai.py:51-56,105-108,171-175` | `agent_get_ammo_for_slot`은 “가리킨 칸의 탄 수”를 돌려줘야 한다. 지시된 가짜 엔진은 화살·쇠뇌살·총알 칸마다 병사 단위의 같은 `self.ammo` 합계를 돌려준다. 화살통이 둘이면 `SAI-C14`의 `ranged_ammo`가 같은 합계를 두 번 더하고, 활과 쇠뇌를 함께 가진 경우에는 화살과 쇠뇌살 수를 구분할 수도 없다. 새 단정은 탄 칸이 하나뿐이라 이 차이를 못 잡는다. | 탄 수를 칸별로 저장하고 `agent_get_ammo_for_slot`이 정확히 해당 칸의 값만 돌려주게 한다. `agent()`도 단일 `ammo`를 호환용으로 배분하되 칸별 값을 지정할 수 있게 한다. 화살통 둘과 활·쇠뇌·서로 다른 탄 수를 함께 둔 시험을 추가한다. |
| 5 | `SAI-C14` | B·D·F | 중 | `repo/tools/wbmerge/sai_patch.py:135-138,180-193,420-445` | `ranged_item`은 0~3칸을 끝까지 돌며 찾은 원거리 무기로 `dst`를 계속 덮으므로 마지막 원거리 무기 하나만 돌려준다. 지시된 ①과 ⑥ 수비측은 그 마지막 무기 종류의 탄만 센다. 활과 쇠뇌 등 원거리 무기 둘을 가진 병사가 앞 무기의 탄만 남긴 경우, 실제로 쓸 원거리 무기와 탄이 있는데도 ①을 풀거나 ⑥ 복귀를 하지 않는다. 시험은 원거리 무기 종류가 하나인 병사만 다룬다. | ①에는 탄이 남은 원거리 무기와 그 아이템을 함께 고르는 도우미를 사용한다. ⑥ 수비측은 모든 비투척 원거리 무기 종류의 탄을 확인하거나, 탄이 남은 무기가 하나라도 있는지를 판정한다. 뒤 칸 무기는 빈 탄, 앞 칸 무기는 탄이 남은 다중 원거리 장비 시험을 더한다. |

## 2. 문제없다고 확인한 것

- `RTC-T03`·`RTC-T01`·`RTC-C12`: `val_or`, 실패 전파, 늦은 쓰러짐과 오버레이 속성 초기화 방법을 `repo/tools/wbmerge/test_rtc.py`의 해석기 흐름과 대조했다.
- `RTC-C01`·`RTC-T02`: 사망 카메라 변수 검사, 템플릿별 생성 트리거 사용과 시험 진입 방법을 `repo/tools/wbmerge/rtc_patch.py`의 `cam_off()`·`msts()` 흐름과 대조했다.
- `RTC-C06`: 처음 탄 말 번호를 `+1`로 보관하고 현재 말과 다른 살아 있는 옛 말을 지우는 연산 순서를 `decoy_spawn()`·`decoy_gone()`과 대조했다.
- `RTC-C09`·`V003`·`RTC-C11`·`V002`·`V001`·`RTC-C04`·`V004`: `rtc_ofrm`, 이동 명령 비트, 배치 상태, 선택 대형 없음과 메시지 억제의 갈래를 `repo/tools/wbmerge/rtc_patch.py`의 명령·화면·트리거 코드와 대조했다.
- `RTC-C08`·`RTC-C15`·`RTC-T04`: 생성·전술 가드 수, `PortError` 변환과 시험 문구 교체 위치를 생성기와 거부 시험에 대조했다.
- `V005`·`V028`·`V006`·`V012`·`V019`·`R2-WA13`·`V016`·`V017`·`RTC-T06`: 표식 배치, 바탕판, 상세 상자, 옛 조작 파일 허용 목록, 설정 화면 좌표와 공용 UI 도우미를 `rtc_patch.py`, `oso_ui.py`, `oso_const.py`와 대조했다. 소스 수준에서 추가 중·상 문제는 찾지 못했다.
- `RTC-C03`·`RTC-C05`·`RTC-D01`~`RTC-D04`·`V013`·`R2-WA17`·`R2-A14`: 문서의 대상 줄이 지시서가 설명한 기존 사실을 담고 있는지와 수정 뒤 상수·레코드 수 설명을 대조했다.
- `SAI-T01`·`SAI-C01`: `agent_set_scripted_destination`의 세 번째 인자와 가짜 엔진의 지면 높이 처리를 헤더 및 현재 해석기와 대조했다.
- `SAI-C04`: ⑥ 공격측을 든 무기 종류 `:l22`로 제한하고 그 값을 뒤 항목에 넘기는 적용 차례는 현재 `s_sarch()`의 지역 변수 사용과 맞는다.
- `SAI-C02`·`SAI-C03`·`SAI-C15`·`SAI-N01`·`SAI-C05`: 랜스 속성 검사, 공성 트리거 인자, 지정 모드 해제 시 슬롯 정리, 공성탑·도주 제외와 부상자 재선발 조건을 `sai_patch.py` 및 `test_sai.py`와 대조했다.
- `SAI-C06`·`SAI-C16`·`SAI-C07`·`SAI-C11`·`SAI-C17`·`SAI-C09`: 굴림 기록 슬롯, 한 주기 막기·발차기 배제, 숨긴 몸 대체, 방패벽→창벽 전환, 명령 위치 복구와 레지스터 보존에 쓰는 지역 변수·팀 슬롯이 현재 사용 범위와 겹치지 않음을 확인했다.
- `SAI-C10`·`CA-05`·`SAI-C12`: 입력 파서와 슬롯 검사 확장 대상, 읽기 실패 처리와 훅 수 검사의 코드 위치를 `port_features.py`, `pf_hooks.py`, `sai_patch.py`와 대조했다.
- `SAI-T02`·`SAI-T04`·`SAI-T05`·`SAI-X01`: 앞 단위가 바꾼 `READY`, 화면 자리 시험 제거, 경계 단정과 죽은 코드 제거 뒤의 시험 참조를 대조했다.
- `SAI-U03`·`SAI-U01`·`SAI-N02`·`V015`·`V014`·`SAI-U02`: 하단 바, 다섯 줄 안내, 숫자 범위, 확인 팝업과 Esc 저장의 좌표·공용 상수·연산 인자 순서를 `sai_patch.py`, `dpl_ui.py`, `oso_ui.py`, `oso_const.py`와 대조했다.
- `SAI-D01`·`SAI-D02`·`R2-A32`·`R2-A31`·`SAI-D03`·`SAI-C08`: 지정된 문서 줄이 실제로 해당 설명을 담고 있고, 날짜가 붙은 구현 기록에는 원문을 덮지 않고 덧붙이게 되어 있음을 확인했다.
- 1차 기각 사항인 RTC `V017`의 SAI 몫은 `SAI-N02`가 별도 파일에서 맡도록 되어 있어 같은 지적으로 되풀이하지 않았다.

## 3. 확인하지 못한 것

- `RTC-C01`·`RTC-C08`·`RTC-C15`·`SAI-C03`·`SAI-C10`·`CA-05`·`SAI-C12`: 기준 모듈 txt와 `build\...` 증거 출력이 없어 실제 템플릿별 가드·훅 수, 변형 입력의 거부 결과를 독립적으로 재현하지 못했다.
- RTC·SAI의 모든 통과 건수와 전체 빌드 결과: 이 폴더에는 시험 입력 모듈이 없고, 이번 검토는 읽기 전용 명령만 허용되어 시험을 실행하지 않았다.
- `V005`·`V028`·`V006`·`V016`·`V017`·`RTC-T06`·`SAI-U01`·`V015`: 캡처와 실제 게임 화면이 없어 글꼴 실폭, 줄 간격, 동적 작은 지도 폭과 팝업의 실제 렌더링은 확인하지 못했다.
- `RTC-C01`·`RTC-C06`·`RTC-C09`·`U12`: 사망 카메라, 명령 콜백, 말 에이전트와 실제 증원 AI의 게임 동작은 자료가 없어 확인하지 못했다.
- `SAI-C14`·`V014`: WSE2에서 `agent_get_ammo_for_slot`과 `overlay_get_val`이 오류 없이 실행되는지는 헤더 설명까지만 대조했다.
- `R2-A33`·`SAI-D02`·`R2-A31`: 문서에 옮길 과거 게임 관찰의 원본 로그·캡처가 없어 관찰 자체는 검증하지 못했다.

## 4. 검토 범위

- 검토 대상: `fix/FIX_COMMON.md`, `fix/FIX_ORDER_1.md`, `fix/FIX_ORDER_2.md`, `fix/FIX_ORDER_3.md`, `fix/unit/RTC.md`의 머리말·0~4절, `fix/unit/SAI.md`의 머리말·0~4절.
- 판정표: `work/VERDICT_RTC.md`, `work/VERDICT_SAI.md`의 `초안에서 고친 곳`과 기각 근거를 먼저 대조했다.
- 보조 자료: `work/RULES2.md`, `work/LEDGER.md`, `work/SCENARIOS.md`, `work/SCREENS.md`.
- 열어 본 `repo/` 파일은 20개다: `rtc_patch.py`, `test_rtc.py`, `sai_patch.py`, `test_sai.py`, `port_features.py`, `pf_hooks.py`, `header_operations.py`, `nfr_data.py`, `nfr_patch.py`, `oso_ui.py`, `oso_const.py`, `dpl_ui.py`, `tools/wbmerge/README.md`, `HANDOFF.md`, `games/mount-blade-warband.md`, `docs/FEATURES.md`, `docs/TROUBLESHOOTING.md`, `docs/rtc/RTC_02_IMPLEMENTATION.md`, `docs/sai/SAI_04_IMPL_START.md`, `docs/sai/SAI_06_IMPL_COMPLETE.md`.
- 작업 폴더 밖 접근, 네트워크 사용, 파일 생성·수정, 시험·빌드 실행은 하지 않았다.
