# G4 수정 지시서 2차 검토 — DPL(외교와 세력 규칙), NFR(중립 국가)

## 1. 지적

| 번호 | 단위·항목 ID | 관점 | 심각도 | 근거(`파일:줄`) | 지적(무엇이 틀렸나, 그대로 따르면 어떻게 되나) | 고칠 방향 |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | `FIX_COMMON` 3절 / DPL 0-1 / NFR 머리말 | C·E·G | 중 | `fix/FIX_COMMON.md:30`; `fix/unit/DPL.md:27`; `fix/unit/NFR.md:11`; `repo/tools/wbmerge/port_features.py:639-650`; `repo/tools/wbmerge/dpl_data.py:4,16`; `repo/tools/wbmerge/nfr_data.py:7,116-117` | 공통 규칙은 새 슬롯을 모두 `port_features.SLOT_RESERVED`와 슬롯 검사에 넣으라고 하지만, DPL 0-1은 새로 추가되는 `trp_dpl_store`의 슬롯이므로 `SLOT_RESERVED`에 넣지 않는다고 명시한다. NFR도 새 `trp_nfr_store`의 슬롯을 자체 `_AREAS`에만 넣도록 한다. 실제 `SLOT_RESERVED`는 10단계 포팅 시 병종 종류 전체에 적용되는 번호 집합이고, 두 보관 병종은 각각 뒤 단계에서 새로 추가된다. 작업자는 공통 규칙과 단위 규칙 중 하나를 추측해야 하며, 공통 규칙을 따르면 범위 밖 `port_features.py`를 불필요하게 바꿀 수 있다. | `FIX_COMMON.md:30`에 “뒤 단계에서 새로 추가하는 보관 병종 자체의 슬롯은 `SLOT_RESERVED` 대상이 아니며 단위 파일의 자체 구역 검사만 따른다”는 예외를 명시한다. DPL은 0-1 표, NFR은 `_AREAS`를 슬롯 검사로 사용한다고 맞춘다. |
| 2 | `DPL-C05` | B·F·G | 중 | `fix/unit/DPL.md:128`; `repo/tools/wbmerge/dpl_dfes.py:6-19`; `repo/tools/wbmerge/dpl_patch.py:19,257` | 지시서는 `dpl_dfes.py`의 새 치환 검사가 `PortError`를 내도록 하지만, 현재 `dpl_dfes.py`는 `PortError`를 가져오지 않는다. `PortError`를 가져오는 곳은 별도 모듈인 `dpl_patch.py`뿐이다. 지시대로 검사만 추가하면 치환 수가 넷이 아닐 때 `NameError`가 나고, `dpl_patch.main`의 `except PortError`에도 잡히지 않는다. 정상 입력 시험만으로는 이 결함을 놓친다. | `dpl_dfes.py`에 `from port_items import PortError`를 추가하라고 명시하고, 치환 대상 수가 넷이 아닌 입력에서 `PortError`가 나는 거부 시험을 통과 조건에 더한다. |
| 3 | `NFR-X03`·`NFR-T02` | B·F | 중 | `fix/unit/NFR.md:292,318-320`; `repo/tools/wbmerge/third_party/wreck/header_operations.py:756`; `repo/tools/wbmerge/test_oso.py:487-488`; `repo/tools/wbmerge/dfes_hooks.py:14`; `repo/tools/wbmerge/dfes_state.py:40,44,106,177` | 지시서는 두 피연산자짜리 `party_stack_get_troop_id :l3 :l0`에서 생략된 `stack_no`를 0으로 간주하도록 공용 시험 해석기를 느슨하게 바꾼다. 그러나 연산 정의는 `(destination, party_id, stack_no)` 세 피연산자를 요구하며 선택 인자로 표시하지 않는다. 저장소의 생성기 사용처도 모두 명시적으로 `0`을 준다. 그대로 따르면 공용 VM이 엔진 정의에 맞지 않는 연산을 받아들여, 잘못된 생성 결과도 시험을 통과할 수 있다. | 공용 VM은 세 피연산자를 계속 요구하게 한다. 실제 기준 모듈에 정말 두 피연산자 연산이 있는지 먼저 확인하고, 있으면 검증된 WSE2 예외 근거를 추가하거나 `NEEDS_CONTEXT`로 돌린다. 단순히 생략값을 0으로 가정하지 않는다. |

## 2. 문제없다고 확인한 것

- `FIX_ORDER_1`·`FIX_ORDER_2`·`FIX_ORDER_3`: DPL 20/20/6항목과 NFR 21/15/4항목의 수와 단위 파일 내부 차례가 일치한다.
- `DPL-C12`: 관계 변경 전에 상한을 검사해야 한다는 정정이 현재 `dpl_gift`의 돈 차감·관계 변경 순서 및 대화 답 줄 구조와 맞는다(`repo/tools/wbmerge/dpl_treaty.py:142-147`, `dpl_patch.py:213-217`).
- `DPL-C13`·`DPL-C19`·`DPL-C20`: 활동 영주 판정 변환, 현재 소속 확인, 착용 칸 비우기를 넣을 위치와 사용 지역 변수가 현재 본문과 맞는다(`dpl_ranges.py:86-104`, `dpl_dfes.py:150,167-169`).
- `DPL-C07`·`U16`: 같은 `menu_dpl_offer`를 두 단계로 쓰고 DPL-C07의 결과 블록을 확정 선택지로 옮기는 순서가 현재 메뉴·조약 스크립트 구조와 맞는다(`dpl_patch.py:194-202`, `dpl_treaty.py:61-66,97-104`).
- `DPL-C11`·`V060-N`: DPL 선물 선택지를 먼저 작별 줄 앞에 넣고 NFR 병영 선택지를 같은 작별 줄 앞에 넣으면 `선물 둘 → 병영 → 작별` 순서가 된다(`dpl_patch.py:207-219`, `nfr_patch.py:207-225`).
- `NFR-C01`·`NFR-C02`·`NFR-C05`: 퀘스트 머리 훅, 중복 방지 슬롯, 성공 설정 0 처리의 적용 순서와 현재 `HEAD`·`nfr_quest` 구조가 맞는다(`nfr_patch.py:36-45`, `nfr_logic.py:170-174`).
- `NFR-C06`·`R2-B21`: 임시 수량을 `ROWC`에 분리하고 `party_add_members` 직후 `reg0`을 보관해야 한다는 방법이 현재 모집 본문과 연산 반환 계약에 맞는다(`nfr_logic.py:119-135`, `header_operations.py:699-700`, `test_oso.py:472-474`).
- `NFR-C11`·`NFR-C12`: 모르테스 부대 틀 추가와 처치 기록에 `DD.KILL = 56`을 써야 한다는 정정이 DPL 자료 및 현재 NFR 목록 구성과 맞는다(`nfr_data.py:136-138`, `dpl_data.py:10-19`, `nfr_logic.py:72-92`).
- `NFR-U01`과 DPL `V047`: 두 확인 창의 판·버튼 좌표가 같은 `oso_const.POPUP` 값에 근거하며 버튼 폭도 50 이상이다(`oso_const.py:222-223`, `dpl_ui.py:92-98`, `nfr_ui.py:47-76`).
- `DPL-D01`~`DPL-D06`, `NFR-D02`~`NFR-D04`, `R2-WB44`: 고치라고 한 현재 문서 줄이 실제 해당 내용을 담고 있으며, 코드 수정 뒤 적으라는 사실과도 일치한다(`repo/docs/dpl/README.md:27,30,55,68-69`; `repo/docs/dpl/DPL_02_LOG.md:22,36-37`; `repo/docs/nfr/NFR_01_DESIGN.md:21,39,52-57,83,87,97`; `repo/docs/nfr/NFR_03_COMPLETE.md:101-115`).

## 3. 확인하지 못한 것

- `DPL-C13`: 기준 모듈과 갱신 출력이 없어 실제 대상 절이 정확히 2개인지, `dpl_ranges.json`이 272행에서 274행이 되는지는 재현하지 못했다.
- `NFR-X03`·`NFR-T02`: 기준 모듈의 `cf_reinforce_party`가 실제로 두 피연산자 연산을 담는다는 주장은 해당 모듈이 없어 확인하지 못했다.
- `DPL-C11`·`V060-N`: 대화 줄을 가운데 끼운 모듈을 기존 세이브로 열었을 때의 동작은 게임 자료가 없어 확인하지 못했다.
- `U16`: 같은 메뉴로 `jump_to_menu`한 뒤 `g_notification_menu_var1`·`var2`가 유지되는지는 게임에서만 판정 가능하다.
- `NFR-C13`: 문자열 레지스터 103~115가 게임에서 정상 표시되는지는 게임에서만 판정 가능하다.
- `R2-B21`: 병종 묶음·부대 상한에 걸린 `party_add_members`가 실제로 일부만 더하는 게임 상황은 자료가 없어 확인하지 못했다.
- `V035`와 DPL/NFR 화면 항목의 최종 대비·잘림·팝업 겹침은 생성 결과와 캡처가 없어 계산 및 지시서의 게임 확인 범위까지만 대조했다.
- `tmp_DPL`, `tmp_NFR`, `build\er2` 출력이 없어 지시서가 인용한 탐침 로그와 고치기 전 실패 결과는 독립적으로 재실행하지 못했다.

## 4. 검토 범위

- 읽은 지시서: `fix/FIX_COMMON.md` 1~8절, 세 `FIX_ORDER`의 DPL·NFR 색인, `fix/unit/DPL.md` 0~4절, `fix/unit/NFR.md` 머리말과 1~4절.
- 판정표: `work/VERDICT_DPL.md`, `work/VERDICT_NFR.md` 전체.
- 보조 자료: `work/RULES2.md` 전체와 `LEDGER.md`·`SCENARIOS.md`·`SCREENS.md`의 DPL·NFR 부분.
- 직접 줄을 펼쳐 대조한 `repo` 파일: 33개(생성기·시험·연산 정의 25개, 문서 8개).
- 생성 결과, 기준 모듈, 증거 스크립트·출력, 게임 캡처는 폴더에 없어 읽지 못했다.
