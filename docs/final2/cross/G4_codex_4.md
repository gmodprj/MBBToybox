# G4 수정 지시서 검토 — OSO2(기사단 요새·기사단 군대 지휘), PCTF2(병종 공방)

## 1. 지적

| 번호 | 단위·항목 ID | 관점 | 심각도 | 근거(`파일:줄`) | 지적(무엇이 틀렸나, 그대로 따르면 어떻게 되나) | 고칠 방향 |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | OSO2 `U14` | B·H | 중 | `repo/tools/wbmerge/oso_scripts.py:39-46`, `repo/tools/wbmerge/oso_patch.py:324-327` | `oso_validate`는 `oso_off != 0`을 가장 먼저 검사해 즉시 `reg0 = 1`로 만든다. 따라서 `U14`처럼 `reg0` 0·1·6을 모두 허용하면 기능을 끈 상태에서는 실제 사유 2~5(퀘스트·기사단·소유 세력·기사단장 조건 미달)가 가려져, OSO 대상이 아닌 요새에도 설정 줄이 보인다. 이는 항목 자체의 “2~5는 OSO 대상이 아님”과 다르다. 제시된 시험도 `oso_off=1`만 보고 2~5를 보지 않아 이 결함을 잡지 못한다. | `oso_off`만 무시하고 나머지 자격 조건을 판정하는 별도 검사 방식이나 명시 조건을 정한다. `oso_off=1`이면서 원래 사유가 각각 2·3·4·5인 경우 줄이 숨는 시험을 추가한다. |
| 2 | OSO2 `OSO2-U03` | C·G | 중 | `repo/tools/wbmerge/oso_patch.py:441-461`, `repo/tools/wbmerge/oso_cheat.py:29,167-171`, `repo/tools/wbmerge/oso_sets.py:24,173-177` | 새 `치트 사용` 체크박스의 화면 칸을 “30~35가 아닌 번호”라고만 하고 정확한 번호를 정하지 않았다. 현재 30·31·32·35는 본체, 33은 치트 버튼, 34는 설정 파일 버튼이 쓴다. 작업자가 새 번호와 이벤트의 `UI_SLOT + 번호`를 추측해야 한다. | 예를 들어 현재 빈 36처럼 정확한 상수명·값을 확정하고, 생성·이벤트 읽기·중복 검사까지 같은 번호로 적는다. |
| 3 | OSO2 `U19-나` | C·G | 중 | `repo/tools/wbmerge/oso_orders.py:28-31,588-601,628-641`, `repo/tools/wbmerge/oso_ckstat.py:41-44,243-269,297-304` | 기사단 화면과 치트 능력치 화면에 새 건너뛰기 버튼을 둘씩 만들면서 “쓰지 않는 것 둘”이라고만 했다. 기사단 화면은 0~28과 이름 입력 30~32를, 능력치 화면은 0~48과 60~79를 이미 쓴다. 잘못 고르면 기존 버튼·입력칸의 겹침 번호를 덮는다. | 두 화면의 새 슬롯을 각각 고정된 이름과 번호로 명시한다. 현재 배치라면 기사단 화면 29·33, 능력치 화면 49·50 같은 빈 번호를 확정하고 초기화·이벤트·시험에 동일하게 쓴다. |
| 4 | OSO2 `OSO2-T04` | E·F | 중 | `repo/tools/wbmerge/test_oso.py:1857-1868`, `repo/tools/wbmerge/oso_screens.py:44-45,72-73`, `repo/tools/wbmerge/oso_ckstat.py:268-269`, `repo/tools/wbmerge/oso_orders.py:598-599` | `OSO2-T04`는 지시서 1 항목인데, 통과하려면 지시서 2의 뒤 항목 `U19-나`가 화면 배치를 바꿔야 한다. 현재 시험에는 겹침 검사도 없고 현재 버튼 배치는 새 검사를 통과하지 않는다. 공통 규칙대로 한 벌만 수행하면 지시서 1 작업자는 시험을 추가한 뒤 통과시킬 수 없다. | `OSO2-T04`를 지시서 2에서 `U19-나` 직후로 옮기거나, 지시서 1에는 현재 배치와 무관한 시험만 두고 겹침 순회 시험은 `U19-나`에 합친다. |
| 5 | OSO2 `OSO2-D03`·`OSO2-D04` 및 `OSO2-C05`·`OSO2-D07`의 문서 참조 | A·G·X | 중 | `repo/docs/oso/OSO_DECISIONS.md:129,132,137`, `repo/docs/oso/OSO_24_CK_STATS.md:56` | 지시서는 A141·A144·A149의 파일을 존재하지 않는 `docs/oso/OSO_FIX_COMMON.md`라고 적었다. 실제 결정 기록은 `OSO_DECISIONS.md`의 129·132·137행이다. 그대로 따르면 공통 규칙에 따라 `NEEDS_CONTEXT`가 되어 `D03`·`D04` 문서 정정이 건너뛰어진다. | 해당 네 곳의 참조를 `docs/oso/OSO_DECISIONS.md`와 실제 행으로 고치고, 통과 조건에도 파일 이름을 명시한다. |
| 6 | PCTF2 `PCTF2-C15` | F | 중 | `repo/tools/pctf/trees/build_orders.py:312-323,326-346`, `repo/tools/pctf/test_tree_cfg.py:162-183` | 통과 조건은 현재 18개 기사단에서 `missing == []`이고 최종 장비에 `phoenix`가 없는지만 본다. 현재 데이터에는 실제 누락이 없으므로, “사용 중인 방패 후보가 없으면 중단”과 “기병창 대체를 보고”하는 코드를 다시 빼도 시험은 통과할 수 있다. `fallback` 갈래는 아예 단정하지 않는다. | `pick_like`가 사용 중인 방패에서 `None`을 돌려 `SystemExit`와 아이템 이름을 확인하는 시험, 기병창에서 `None`을 돌려 기본 기병창과 `fallback` 보고를 확인하는 시험을 추가한다. |
| 7 | PCTF2 `PCTF2-C17`·`C10`·`C16`·`C11`·`C18`·`X01`·`D04` ↔ `PCTF2-T05` | E·F | 중 | `repo/tools/pctf/tree_cfg.py:570-628`, `repo/tools/pctf/test_tree_cfg.py:1-209` | 앞의 일곱 코드 항목이 모두 뒤의 `PCTF2-T05` 시험을 통과 조건으로 삼지만, 색인에서는 `T05`가 코드 수정 뒤에 있다. 현재 `test_tree_cfg.py`는 209행에서 끝나며 `T.main` 호출이 없다. 순서대로 하면 코드를 먼저 고친 뒤 시험을 쓰게 되어 공통 규칙의 “시험을 먼저 쓰고 수정 전 실패 확인”을 수행할 수 없다. | `T05`의 시험 골격을 `C17`보다 앞으로 옮기거나, 각 코드 항목이 자기 시험을 먼저 추가하도록 항목 순서와 방법을 분리한다. 마지막에는 통합 시험만 두면 된다. |
| 8 | PCTF2 `PCTF2-T06` | F | 중 | `repo/tools/pctf/test_tree_cfg.py:121-127,160-183,209`, `repo/tools/pctf/trees/build_phoenix12.py:492-504` | 통과 조건이 “세 단정은 지금도 참”이고 최종 명령은 이미 통과하는 기존 시험 실행뿐이다. `spec()` 분리와 세 단정을 하나도 추가하지 않아도 통과 조건을 만족한다. 수동으로 JSON을 잠시 바꿔 보라는 절차는 최종 시험 존재를 보장하지 않는다. | 새 시험 이름·`P.spec()` 호출의 존재를 함께 확인하고, 생성 결과나 총사대 상수를 의도적으로 바꾼 입력에서 실패하는 단정을 자동 시험으로 만든다. |
| 9 | PCTF2 `PCTF2-C11` | F | 중 | `repo/tools/pctf/tree_cfg.py:612-627` | 방법은 ① WSE 폴더 없음, ② 목록 파일 없음, ③ 기존 목록 이름 변경, ④ 목록에 없는 자리 파일의 네 갈래를 요구하지만 통과 조건은 ①과 ③만 본다. ②의 “새로 만든다” 경고와 ④의 “목록에 없는 파일을 덮어씀” 경고를 구현하지 않아도 통과한다. | 임시 WSE 폴더에 목록이 없는 경우 경고 후 목록 생성·계속 실행, 목록 키 없이 `pctfsharedN.json`만 있는 경우 덮어쓰기 경고를 각각 단정한다. |

## 2. 문제없다고 확인한 것

- `OSO2-C01`·`OSO2-C02`: 현재 `_save` 전체 복사와 기록 940~959 방식, 능력치 상·하한을 `repo/tools/wbmerge/oso_ckstat.py:145-153` 및 세이브의 일반 병종 이름 동작 `repo/games/mount-blade-warband.md:56-58`과 대조했다.
- `OSO2-C06`: `oso_imp_do` 뒤에 붙은 호출이 `reg0`을 덮는 구조와 반환 복원 방법을 확인했다.
- `OSO2-C05`·`OSO2-T05`의 코드 부분: 현재 가격대와 반열린 구간 분할 방식이 `repo/tools/wbmerge/oso_orders.py:221-288`의 구조와 맞는다.
- `OSO2-T06`: 결과 버퍼가 `EI_R=110`, 기존 키가 0~16이고 다음 구역이 130부터라 127을 쓸 수 있음을 `repo/tools/wbmerge/oso_eximp.py:15-23`에서 확인했다.
- `R2-C16`·`R2-C17`: 상태 0의 영주 군대가 현재 대기 수와 대기 필터에 포함되는 흐름을 `repo/tools/wbmerge/omcs_core.py:167-174`, `omcs_cmd.py:199-210`, `omcs_army.py:357-366`에서 확인했다.
- `V078`·`PCTF2-T01`·`PCTF2-N01`: `LV_MAX=63`, `lv_apply`와 쌍둥이 동기화에 상한이 없는 현재 구조를 대조했다.
- `PCTF2-C01`·`PCTF2-T02`: 현재 합침 갈래와 WSE2 연산의 인수 순서를 `repo/tools/pctf/pctf_scripts.py:1562-1579`, `repo/tools/wbmerge/third_party/wreck/header_operations.py:793,3741`에서 확인했다.
- `PCTF2-C02`·`PCTF2-C03`: 목록에 없는 첫 자리 선택과 같은 이름 즉시 덮어쓰기가 `repo/tools/pctf/pctf_scripts.py:1366-1409`, 화면 실행이 `pctf_screens.py:1919-2063`에 적힌 그대로다.
- `PCTF2-C04`·`PCTF2-T03`: 자동 저장 콜백과 `야영으로`가 현재 반환값을 무시하는 구조를 확인했다.
- `PCTF2-C06`·`C08`·`C09`·`C07`: `_keys` 변형, 사전 직접 색인, `int()` 강제 변환, 명세 접두사 그대로 감사 도구에 넘기는 현재 흐름을 `repo/tools/pctf/tree_cfg.py:186-288,402-413`에서 확인했다.
- `PCTF2-C10`·`C16`·`C18`·`X01`·`D04`: 쓰기·검사·설치·예외 처리 순서가 `repo/tools/pctf/tree_cfg.py:570-654`의 실제 코드와 맞는다.
- `PCTF2-C12`: `equip`·`name`을 직접 색인하는 현재 코드를 `repo/tools/pctf/tree_audit.py:70-80`에서 확인했다.
- `PCTF2-C13`·`C14`: 접두사를 떼는 `gear()`와 일반 병종 숙련 생성 방식, `spec`이 아직 `main()` 안에 있는 것을 확인했다.
- `PCTF2-U01`: `create_simple_text_box_overlay`, `overlay_set_text`, `str_to_num`, `str_is_integer`의 연산 이름과 인수 순서가 `header_operations.py:2974,3002,3764,3789`와 맞는다.
- `O30`·`R2-WC02`: 현재 상태 줄이 빈 경우에는 오버레이를 만들지 않고, 이벤트에서는 보관 병종만 갱신하는 구조를 `repo/tools/pctf/pctf_ui.py:19-36`에서 확인했다.
- `V086`: 화면 이름과 명세 키가 같은 `STAT_ROWS` 이름에서 파생되는 구조를 확인했으며, `매력` 별칭을 추가해 옛 `카리스마` 키를 받는 방향은 맞다.
- `PCTF2-D03`·`D05`·`V080`·`R2-C22`·`R2-C27`·`PCTF2-N01-D`·`PCTF2-N02-D`: 고치라는 현재 문서 줄이 각각 `repo/HANDOFF.md:163,220,223`, `repo/docs/FEATURES.md:47,217`, `repo/docs/TROUBLESHOOTING.md:176,205`, `repo/tools/pctf/trees/README.md:56`, `repo/docs/ui/08-implementation-tracking.md:49,57`에 실제로 있음을 확인했다.

## 3. 확인하지 못한 것

- OSO2 `C01`·`C02`·`C03`·`C05`·`U03`·`T04`·`T06`·`U14`·`U19-나`: 지시서가 인용한 `tmp_OSO2` 출력, 단계별 모듈 txt와 끝 모듈이 없어 수치·빈 슬롯·생성 결과는 재현하지 못했다.
- OSO2의 모든 `게임 확인` 및 `R2-C01`·`C09`·`C10`·`C11`·`C14`·`WC14`·`WC20`·`WC23`·`WC24`·`WC32`·`WC33`·`WD30`·`WD37`: 게임 캡처와 생성 모듈이 없어 실제 표시색·폭·줄 접촉·복귀 동작은 판정하지 못했다.
- PCTF2 `V078`·`PCTF2-N01`: 레벨 63이 실제 엔진에서 1979가 되는 현상과 8만 회 반복은 게임 실행 자료가 없어 확인하지 못했다.
- PCTF2 `C01`·`T02`: 실제 엔진에서 스택 경험치 추가가 승급 가능 수를 다시 세는 동작은 코드와 연산 정의만 확인했고 게임에서는 확인하지 못했다.
- PCTF2 `U01`·`O30`·`R2-WC02`·`R2-WC05`·`V086`: 숫자/글자 상자의 실제 이벤트 순서와 픽셀 단위 겹침·잘림은 캡처 및 생성 화면이 없어 확인하지 못했다.
- PCTF2 생성기 항목의 “생성 전후 JSON 불변”, 기사단 18개·96병종 수치, WSE 설치 폴더 쓰기·경고 출력은 기준 모듈과 WSE 폴더가 없어 실행 확인하지 못했다.
- `build\final2\g4\tmp_*`, `build\final2\shots`, `build\final2\logs`, `build\er2`를 근거로 든 문장은 해당 자료가 없어 지적 근거로 사용하지 않았다.

## 4. 검토 범위

- `fix/FIX_COMMON.md` 1~8절 전체, `fix/FIX_ORDER_1.md`·`FIX_ORDER_2.md`·`FIX_ORDER_3.md` 전체를 읽었다.
- `fix/unit/OSO2.md`와 `fix/unit/PCTF2.md`의 머리말·0절·1절·2절·3절·4절을 모두 읽었다.
- `work/RULES2.md`, `work/LEDGER.md`, `work/SCENARIOS.md`, `work/SCREENS.md`의 두 단위 관련 줄을 대조했다.
- 직접 줄 단위 대조에 사용한 `repo/` 파일은 36개다. 생성기·시험·연산 정의·HANDOFF/FEATURES/TROUBLESHOOTING·OSO 결정 및 설계 문서를 포함한다.