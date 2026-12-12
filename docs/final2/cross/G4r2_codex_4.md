# G4 수정 지시서 2차 검토 — OSO2(기사단 요새·기사단 군사 지휘), PCTF2(병종 공방)

## 1. 지적

| 번호 | 단위·항목 ID | 관점 | 심각도 | 근거(`파일:줄`) | 지적(무엇이 틀렸나, 그대로 따르면 어떻게 되나) | 고칠 방향 |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | PCTF2-C09 | B·F·G | 중 | `repo/tools/pctf/tree_cfg.py:215-218`, `repo/tools/pctf/trees/README.md:38` | `active_tree`의 수치 갈래는 `isinstance(a, int)`를 사용하므로 Python에서 정수의 하위형인 `bool`도 받는다. C09 방법은 `class`에 대해서만 `bool`을 따로 거부하고, `active_tree` 시험도 `99`만 추가한다. 그대로 고치면 `active_tree: true`가 오류 없이 정수 `1`로 해석되어 첫 번째 트리가 선택된다. | `active_tree`의 정수 판정 전에 `bool`을 명시적으로 거부하고, `active_tree: true`가 해당 경로와 묶음 경로 모두에서 실패하는 시험을 추가한다. |
| 2 | PCTF2-C08·PCTF2-C09 | B·F·G | 중 | `repo/tools/pctf/tree_cfg.py:186`, `repo/tools/pctf/tree_cfg.py:214`, `repo/tools/pctf/trees/README.md:37`, `repo/tools/pctf/trees/README.md:45` | 최상위와 트리별 `recruit_cost`가 모두 `int()`로 변환된다. C08은 “숫자가 아닌” 값만 다루고, C09의 엄격한 정수 검사는 노드의 네 필드에만 한정된다. 따라서 `recruit_cost: 1.5`는 `1`로, `true`도 `1`로 조용히 바뀌며 지시서에 적힌 “정수가 아님” 오류가 나지 않는다. 관련 회귀 시험도 빠져 있다. | 두 `recruit_cost` 입력 모두에 대해 `bool`이 아닌 실제 정수인지 먼저 검사한 뒤 범위를 검사하도록 명시하고, 최상위·트리별 각각에 소수와 `true` 거부 시험을 추가한다. |

## 2. 문제없다고 확인한 것

- OSO2-U14·C03: `oso_validate_stronghold`의 mode 2 추가 위치, `oso_stronghold_ret`의 표지별 잠금 조건과 설정 화면 복귀 경로를 `repo/tools/wbmerge/oso_scripts.py:38-55`, `repo/tools/wbmerge/oso_patch.py:434-461`, `repo/tools/wbmerge/oso_patch.py:495-505`와 대조했다.
- OSO2-U03: 전역 변수 270개가 2000~2269를 차지하고 2270이 다음 자리인 점과 화면 슬롯 287·288 사용 방식을 `repo/tools/wbmerge/oso_patch.py:68-79`, `repo/tools/wbmerge/oso_cheat.py:128-136`, `repo/tools/wbmerge/omcs_ui.py:97`에서 확인했다.
- OSO2-C01·C02: 현재 보너스 적용이 실제 병종만 수정하고 `oso_cks_add`가 실제 변화량을 `reg0`으로 돌려주는 원인을 `repo/tools/wbmerge/oso_ckstat.py:132-152`에서 확인했다. `slot 960` 기존 시험은 `trp_oso_store_1`만 대상으로 하므로 병종별 960~979 예약과 충돌하지 않는다(`repo/tools/wbmerge/test_oso.py:3686`).
- OSO2-T06: 불러오기 시 EI_R 범위 초기화, 신규 요구치 R17 및 EI_MSG30 표시 방법을 `repo/tools/wbmerge/oso_eximp.py:376-400`과 대조했다.
- OSO2-C05: 빈 칸이 있는 편성에서 뒤쪽 부대를 보존해야 하는 현재 순회·기록 구조를 `repo/tools/wbmerge/oso_orders.py:221-241`, `repo/tools/wbmerge/oso_orders.py:397-404`에서 확인했다.
- OSO2-R2-C16·R2-C17·R2-C18: 설정값을 초기화하는 현재 코드와 지휘 화면의 비용·불가 사유 출력 위치를 `repo/tools/wbmerge/omcs_core.py:167-174`, `repo/tools/wbmerge/omcs_cmd.py:199-210`, `repo/tools/wbmerge/omcs_army.py:357-361`, `repo/tools/wbmerge/omcs_ui_army.py:81-117`에서 확인했다.
- OSO2-D01~D04: 수정 대상으로 지목한 기존 문구와 수치가 실제로 `repo/HANDOFF.md:89`, `repo/docs/FEATURES.md:141`, `repo/docs/oso/OSO_11_SAVE_COMPATIBILITY.md:20`, `repo/docs/oso/OSO_DECISIONS.md:74`에 있는 것을 확인했다.
- PCTF2-V078·N01: 현재 `LV_MAX=63`과 해당 상한을 사용하는 레벨 입력·합산 경로를 `repo/tools/pctf/pctf_const.py:78-96`, `repo/tools/pctf/pctf_scripts.py:1474-1497`, `repo/tools/pctf/pctf_scripts.py:1533-1534`에서 확인했다.
- PCTF2-C01: 같은 병종 합치기에서 XP와 승급 가능 수가 손실되는 현재 흐름 및 지시서가 사용하는 연산의 인자 순서를 `repo/tools/pctf/pctf_scripts.py:1563-1577`, `repo/tools/wbmerge/third_party/wreck/header_operations.py:3106`, `repo/tools/wbmerge/third_party/wreck/header_operations.py:3131`과 대조했다.
- PCTF2-T03·C04: 콜백 본문 추출 및 `set_trigger_result` 처리 위치를 `repo/tools/pctf/core_patch.py:270-289`와 대조했다.
- PCTF2-C06·T07: `tree_keys`가 컴파일 중 변형되는 현재 구조와 Phoenix 빌더가 공유 명세를 쓰는 경로를 `repo/tools/pctf/tree_cfg.py:206-221`, `repo/tools/pctf/tree_cfg.py:570-574`, `repo/tools/pctf/trees/build_phoenix12.py:285`에서 확인했다.
- PCTF2-C13·C15: imod 등급 판독 경로와 주문 기사단 후보·fallback 생성 경로를 `repo/tools/pctf/tree_cfg.py:151-160`, `repo/tools/pctf/tree_audit.py:45`, `repo/tools/pctf/tree_audit.py:77-80`, `repo/tools/pctf/trees/build_orders.py:312-345`에서 확인했다.
- PCTF2-U01·R2-WC02: 문자열 정수 판정 연산의 인자 순서와 상태 오버레이의 현재 생성 조건을 `repo/tools/wbmerge/third_party/wreck/header_operations.py:3764`, `repo/tools/wbmerge/third_party/wreck/header_operations.py:3789`, `repo/tools/pctf/pctf_ui.py:19-36`에서 확인했다.
- PCTF2-D01~D04: 수정 대상으로 지목한 기존 문구가 `repo/docs/FEATURES.md:141`, `repo/docs/pctf-unsupported-features-plan.md:27`, `repo/tools/pctf/trees/README.md:54`, `repo/docs/TROUBLESHOOTING.md:94`에 있는 것을 확인했다.

## 3. 확인하지 못한 것

- OSO2-C01·C02·U03: 실제 옛 세이브에서의 마이그레이션 결과와 컴파일된 모듈의 최종 전역 변수·슬롯 번호는 생성 결과와 세이브가 없어 확인하지 못했다.
- OSO2-U14 및 화면 항목: 실제 게임 메뉴에서의 노출, 복귀 위치, 문구 잘림·겹침은 게임 캡처와 실행 환경이 없어 확인하지 못했다.
- PCTF2-V078·N01·C01: WSE2 1979에서 64~81레벨 병종과 병합 스택의 XP·승급 가능 수가 실제로 보존되는지는 실행 환경이 없어 확인하지 못했다.
- PCTF2-C14 및 빌드·설치 통과 조건: 지시서가 가리키는 `build\...` 증거 스크립트·출력과 생성된 모듈 txt가 없어 명령의 최종 산출물과 diff 결과를 확인하지 못했다.
- 두 단위의 증거 출력·캡처를 전제로 한 수치와 화면 판정은 해당 자료가 이 폴더에 없어 독립적으로 재현하지 못했다.

## 4. 검토 범위

- `fix/FIX_COMMON.md` 1~8절 전체, `fix/FIX_ORDER_1.md`·`FIX_ORDER_2.md`·`FIX_ORDER_3.md` 전체를 읽었다.
- `fix/unit/OSO2.md`와 `fix/unit/PCTF2.md`의 머리말, 0절 적용 내용, 1~4절 전체를 읽었다.
- `work/VERDICT_OSO2.md`, `work/VERDICT_PCTF2.md`의 모든 판정과 `초안에서 고친 곳`, `work/RULES2.md`의 화면 기준을 읽었다.
- `repo/` 아래 생성기·시험·레이아웃·문서 파일 42개를 중복 없이 열어 대조했다.
- 다른 단위 파일은 제공되지 않아 읽지 않았으며, 작업 폴더 밖 파일과 네트워크는 사용하지 않았다.
