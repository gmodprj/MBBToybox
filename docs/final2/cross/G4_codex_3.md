# G4 수정 지시서 검토 — DPL(외교와 세력 규칙), NFR(중립 국가)

## 1. 지적

| 번호 | 단위·항목 ID | 관점 | 심각도 | 근거(`파일:줄`) | 지적(무엇이 틀렸나, 그대로 따르면 어떻게 되나) | 고칠 방향 |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | DPL-C12 | B·F | 상 | `fix/unit/DPL.md:201-212`<br>`repo/tools/wbmerge/dpl_treaty.py:142-147`<br>`repo/tools/wbmerge/tweaks.json:22`<br>`repo/tools/wbmerge/ptw_tweaks.py:91-108`<br>`repo/tools/wbmerge/test_dpl.py:42-49` | 방법은 먼저 `change_player_relation_with_troop`를 실행한 뒤 관찰된 관계 증가량이 0이면 금화와 재사용 시간을 부과하지 않는다. 그러나 Pendor Tweaks의 `relation_pct`는 `carry:true`이고, 정수 결과가 0이어도 `ptw_acc_relation_pct`에 나머지가 남는다. 따라서 “관계가 오르지 않은 무료 선물”을 반복하거나 이후 다른 관계 변경을 실행하면 누적분이 관계 상승으로 바뀔 수 있다. 제시된 시험 VM은 단순 곱셈만 하므로 이 결함을 검출하지 못한다. | 관계 변경 전에 상승 가능 여부를 판정하거나, 실패 처리할 때 `ptw_acc_relation_pct`까지 원상복구하도록 명시한다. 시험은 carry를 구현하고, 반복 시도 후 관계와 누산기가 모두 변하지 않는지 단정해야 한다. |
| 2 | DPL-C20 | B·F | 상 | `fix/unit/DPL.md:292-303`<br>`repo/tools/wbmerge/dpl_dfes.py:145-152`<br>`repo/games/mount-blade-warband.md:90`<br>`repo/tools/wbmerge/third_party/wreck/header_operations.py:1028` | 지시한 루프 `0..8`은 장비 슬롯 9를 비우지 않는다. 엔진 사실 문서는 `troop_clear_inventory`가 장착 슬롯 `0~9`를 지우지 않는다고 명시한다. 그대로 고치면 슬롯 9의 기존 장비가 남고, 시험도 `0~8`만 보므로 통과한다. | 루프 상한을 10으로 하여 슬롯 `0..9`를 모두 초기화한다. 시험에도 슬롯 9의 잔존 장비를 심고 제거 여부를 단정한다. |
| 3 | DPL-C13 | B·D | 상 | `fix/unit/DPL.md:266-277`<br>`repo/tools/wbmerge/dpl_ranges.py:1-4,88-96`<br>`repo/tools/wbmerge/dfes_ranges.py:140-151`<br>`repo/tools/wbmerge/dpl_data.py:14-18`<br>`repo/tools/wbmerge/dpl_dfes.py:157-165,190-191` | 지시서는 H가 없는 모든 V 양성 범위 절에 조건 없는 P 범위를 덧붙인다. 그러나 현재 범위 계약은 P가 영주로 인정되려면 `slot 2 == 2`여야 한다. P에는 임명 전 예비 병력과 새 중립 영웅도 포함되므로, 조건 없는 P 분기를 추가하면 이들이 “활성 영주” 범위 검사를 통과할 수 있다. | P 분기에 반드시 `troop_slot_eq, <대상>, 2, 2`를 결합하거나, 이미 같은 활성 슬롯 검사를 가진 절에만 P를 확장하도록 규칙을 한정한다. 시험은 임명 전 P·새 영웅은 거짓, 임명된 P만 참인 경우를 포함해야 한다. |
| 4 | DPL-V047 / NFR-U01 | C·E·G | 중 | `fix/unit/DPL.md:478-489`<br>`fix/unit/NFR.md:335-346`<br>`repo/tools/wbmerge/nfr_ui.py:186-207`<br>`repo/tools/wbmerge/nfr_data.py:106-117` | DPL-V047은 NFR 설정 화면의 초기화 버튼과 이벤트도 “같은 방식”으로 확인 팝업화하라고 요구하지만, NFR-U01은 같은 버튼의 색만 바꾸도록 되어 있다. NFR 쪽에는 팝업 상태, 문자열 키, 사용할 슬롯 및 시험이 지정되지 않았다. 현재 예약 목록에서 지시 1 뒤의 슬롯 10은 `QDONE`이므로 작업자가 임의 슬롯을 고르면 충돌 가능성도 생긴다. | NFR 초기화 확인을 별도 NFR 항목으로 만들고 정확한 슬롯·상태 전이·문구 키·시험을 지정하거나, DPL-V047에서 NFR 교차 수정을 삭제하고 NFR-U01을 색상 변경만으로 유지한다. |
| 5 | DPL-V051 / NFR-U02 | E·G | 중 | `fix/unit/DPL.md:491-502`<br>`fix/unit/NFR.md:322-333`<br>`fix/FIX_COMMON.md:46,61`<br>`fix/FIX_ORDER_2.md:38-79`<br>`repo/tools/wbmerge/nfr_ui.py:18-24,74-76,186-207` | DPL-V051과 뒤 순서의 NFR-U02가 모두 NFR 설정 화면의 같은 하단 문구를 고친다. DPL-V051은 NFR용 정확한 키를 지정하지 않지만 NFR-U02는 `ok`, `esc_ok`, `back`, `esc_back`을 구체적으로 지정한다. 이는 같은 줄을 두 번 고치지 말라는 공통 규칙과 충돌하며, 먼저 DPL 지시대로 바꾸면 NFR-U02의 `지금` 상태도 달라진다. | NFR 설정 화면 수정은 NFR-U02에만 귀속시키고 DPL-V051과 공통 겹침 표에서 NFR 부분을 제거한다. DPL-V051에는 DPL/PCTF 대상만 남긴다. |
| 6 | DPL-R2-WB37 / DPL-R2-B08 | E·G·X | 중 | `fix/FIX_COMMON.md:15`<br>`fix/FIX_ORDER_3.md:59-60`<br>`fix/unit/DPL.md:719-742`<br>`work/SCREENS.md:88,90-92`<br>`work/SCENARIOS.md:276` | 공통 규칙은 보고서를 제외한 `docs/final2/` 및 작업 원장·시나리오를 수정하지 말라고 금지하지만, 두 항목은 바로 그 성격의 `SCREENS.md`·`SCENARIOS.md` 수정을 작업자에게 지시한다. 제공된 저장소 사본에도 지시서가 적은 `repo/docs/final2/work/...`는 없고, 실제 자료는 최상위 `work/...`에 있다. 그대로 따르면 작업자는 금지 규칙을 위반하거나 두 항목을 수행하지 못한다. | 두 항목을 작업자용 지시서 3에서 제외하여 검토 보고 작업으로 돌리거나, 공통 규칙에 정확한 파일과 목적을 적은 명시적 예외를 둔다. 경로도 실제 `work/SCREENS.md`, `work/SCENARIOS.md`와 일치시킨다. |
| 7 | DPL-D04 | G·X | 중 | `fix/unit/DPL.md:680-691`<br>`repo/docs/dpl/DPL_02_LOG.md:1-15,36`<br>`repo/tools/wbmerge/dpl_data.py:6,60` | 지시서는 작업자에게 이 문서가 과거 기록인지 현재 설명인지 판단하여 기존 문장을 덮어쓸지 추기를 할지 선택하게 한다. 그런데 문서는 구현·시험 기록이며 날짜와 기준판을 명시하고, `base 3000`, 간격 72, 추가 변수 12개라는 기존 문장도 현재 코드와 일치한다. 선택지 중 “현재 값으로 덮어쓰기”는 맞는 역사 기록을 훼손할 수 있다. | `:12`는 수정하지 않는 것으로 확정한다. 실제 오기인 `:36`의 `13→12`만 고치거나, 필요하다면 기존 수치를 보존하는 별도 현재 상태 문장을 정확히 지정한다. |
| 8 | NFR-D03 | X | 하 | `fix/unit/NFR.md:506-517`<br>`repo/docs/nfr/NFR_03_COMPLETE.md:101,105-115`<br>`repo/docs/nfr/NFR_02_PROGRESS.md:30,40` | 제안한 “12개 지적을 11행으로 묶었고 마지막 행이 nit 3개를 합쳤다”는 설명은 수치를 맞추지 못한다. 표의 앞 10행은 서로 다른 항목이고 마지막 행은 스스로 `nit 3`이라고 적혀 있어, 그 설명대로면 최소 13개이다. “12개”를 그대로 유지하면 문서의 모순이 남는다. | 원 검수 목록을 찾을 수 없다면 12라는 총수를 확정 사실로 유지하지 말고, 원 목록 부재와 표의 묶음 상태를 사실대로 적는다. 총수와 심각도별 수치를 유지하려면 원 검수 근거를 먼저 확보하도록 지시한다. |

## 2. 문제없다고 확인한 것

- DPL-C05: `repo/tools/wbmerge/dfes_state.py:94-102`의 조약 슬롯 리터럴 네 곳과 `repo/tools/wbmerge/dpl_data.py:39-40`의 20단계 무역 슬롯 배치를 대조했다.
- DPL-C04: `repo/tools/wbmerge/dpl_treaty.py:87-89`에서 P4가 휴전 여부를 검사하지 않는 현재 상태와 제시된 수정 위치를 확인했다.
- DPL-C02: `repo/tools/wbmerge/dpl_ui.py:256-284`에서 이전 버튼이 다음 버튼과 같은 순환 방향을 사용하는 현재 구현을 확인했다.
- DPL-C07·DPL-C08·DPL-C09·DPL-C16: `dpl_native.py`, `dpl_treaty.py`, `dpl_state.py`, `dpl_fixes.py`의 해당 분기·슬롯·호출 위치를 지시서의 `지금` 설명과 대조했다.
- DPL-C11 / DPL-R2-WB12: `repo/tools/wbmerge/dpl_conversation.py:106-125`의 빈 조건과 대화 종료 위치, `repo/tools/wbmerge/nfr_state.py:166-171`의 꼬리 처리에서 `reg0` 보존 필요성을 확인했다.
- DPL-U04·DPL-U05·DPL-U02·DPL-R2-WB21·DPL-V062: 제시된 좌표와 폭을 `work/RULES2.md`의 알림 구역 및 최소 버튼 폭 규칙과 대조했으며, 명시된 최종 좌표끼리의 겹침은 없었다.
- DPL-U16: `repo/tools/wbmerge/dpl_ui.py:118-139`의 기존 메뉴와 단계 슬롯 13 사용을 확인했고, `set_game_menu_tableau_mesh`의 피연산자 순서를 `header_operations.py`와 대조했다.
- NFR-C09·NFR-C15: `repo/tools/wbmerge/nfr_data.py:4-17,69-84`의 템플릿 구간과 제시된 분할·분배 수식을 대조했다.
- NFR-C11·NFR-C12: `repo/tools/wbmerge/dpl_data.py:14-18`의 확장 영웅 구간과 `repo/tools/wbmerge/nfr_data.py:69-84`의 야전 템플릿 구간이 수정 대상에 포함되는지 확인했다.
- NFR-C03·NFR-C05·NFR-C06·NFR-C07·NFR-C08·NFR-C10·NFR-C14·NFR-R2-B21: 새 슬롯 범위와 현재 사용 범위를 `repo/tools/wbmerge/nfr_data.py:86-117` 및 관련 스크립트에서 대조했으며, 명시된 번호끼리의 중복은 없었다.
- NFR-U03·NFR-V041·NFR-V043·NFR-V044·NFR-V045·NFR-V046·NFR-V049·NFR-V063·NFR-V067: 제시된 위치·폭·색·문구 방향을 현재 `nfr_ui.py`와 `work/RULES2.md`에 대조했다.
- DPL-D01·DPL-D02·DPL-D03·DPL-D05·DPL-D06, NFR-D02·NFR-D04·NFR-R2-WB44: 지목한 기존 문서 줄이 실제 해당 내용을 담는지와, 지시 1·2 적용 뒤 적도록 한 사실이 생성기 코드의 구조와 맞는지 확인했다.

## 3. 확인하지 못한 것

- DPL-C05·DPL-C07~C10·DPL-C14·DPL-U16·DPL-R2-WB03·DPL-R2-WB24: 지시서가 인용한 `build\...` 분석 출력, 생성된 모듈 txt 및 게임 캡처가 없어 실제 생성 결과의 치환 횟수·메뉴 조건·화면 결과는 확인하지 못했다.
- DPL-V035: 호출자별 최종 색 대비와 OSO·OMCS·PCTF까지 포함한 화면 결과는 다른 단위 파일 및 빌드 증거가 없어 확인하지 못했다.
- NFR-C01·NFR-C02·NFR-T01·NFR-T02: 원본 컴파일 결과의 호출 수 `58/94/31`, 원본 호출 머리 형태 및 패치 후 실제 호출 수는 원본·생성 모듈과 `tmp` 출력이 없어 확인하지 못했다.
- NFR-C13: 여러 `dialog_box` 호출의 실제 큐잉 방식과 문자열 레지스터가 표시 시점까지 보존되는지는 게임 실행 자료가 없어 확인하지 못했다.
- NFR-R2-B21: `reg0`가 실제 부분 추가량을 반환한다는 헤더 설명은 확인했지만, 게임의 스택 상한 상황에서의 실동작은 확인하지 못했다.
- DPL·NFR 항목에서 별도로 요구한 모든 게임 내 시나리오, 화면 캡처, 세이브 로드 및 WSE2 실행 확인은 실행물과 캡처가 없어 확인하지 못했다.

## 4. 검토 범위

- `fix/FIX_COMMON.md` 전체와 `fix/FIX_ORDER_1.md`, `fix/FIX_ORDER_2.md`, `fix/FIX_ORDER_3.md` 전체를 읽었다.
- `fix/unit/DPL.md`, `fix/unit/NFR.md`의 머리말과 0절부터 4절까지 모두 읽었다.
- `work/RULES2.md`, `work/LEDGER.md`, `work/SCENARIOS.md`, `work/SCREENS.md`를 읽었다.
- `repo/`에서는 생성기·시험·엔진 사실·DPL/NFR 문서를 포함해 35개 파일을 열어 관련 줄을 대조했다. 생성 결과, 원본 모듈, 게임 캡처와 지시서가 인용한 `build\...` 증거는 제공되지 않아 읽지 못했다.