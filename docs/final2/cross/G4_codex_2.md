# G4 수정 지시서 검토 — RTC(전장 지휘), SAI(병사 AI)

## 1. 지적

| 번호 | 단위·항목 ID | 관점 | 심각도 | 근거(`파일:줄`) | 지적(무엇이 틀렸나, 그대로 따르면 어떻게 되나) | 고칠 방향 |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | RTC `V001` | B·F·U | 중 | `repo/tools/wbmerge/rtc_patch.py:850-858`, `repo/tools/wbmerge/test_rtc.py:237-238` | 지시서가 밝은 버튼 면을 x 440~558, y 633~667이라고 적고도 `GO_RECT = (440, 630, 560, 670)`으로 정한다. `is_between`은 위 끝을 포함하지 않는 범위이므로 실제 판정은 x 440~559, y 630~669가 된다. 따라서 x=559, y=630~632·668~669의 보이지 않는 바깥을 눌러도 전투가 시작된다. 지시서의 시험도 `(440,630)`과 `(559,669)`를 안쪽으로 요구하여 결함을 고정한다. | 밝은 면의 양 끝을 포함하려면 반열린 범위 `(440, 633, 559, 668)`로 정한다. `(440,633)`·`(558,667)`은 안, 바로 바깥 네 변은 밖이라는 경계 시험을 넣는다. |
| 2 | RTC `V005` | B·F | 중 | `repo/tools/wbmerge/rtc_patch.py:186`, `repo/tools/wbmerge/rtc_patch.py:604-609`, `repo/tools/wbmerge/test_rtc.py:237-238` | 기존 `rtc_mark_at`은 `is_between … MK_Y0 MK_Y1`이므로 y=700부터 숨긴다. 그런데 지시서는 겹친 이름표를 올린 뒤 y가 700을 “넘으면” 숨기라고 하여 y=700을 표시한다. 새 경로가 기존 표식 구역의 상한을 한 픽셀 벗어나며, 제시한 회귀 시험에는 이 경계가 없다. | `ge y MK_Y1`일 때 숨기도록 명시하고, y=699는 표시·y=700은 숨김을 단정한다. |
| 3 | RTC `V019` | D·F·G | 상 | `repo/tools/wbmerge/rtc_patch.py:139-153`, `repo/tools/wbmerge/rtc_patch.py:1200-1216`, `repo/tools/wbmerge/test_rtc.py:1686-1696` | 바뀌는 이름 가운데 `처음 이동 속도`, 수동·자동 일제 사격 이름은 앞 18개 안에 있다. 따라서 기존 18키 설치본의 `ui.csv`도 옛 이름으로 끝난다. 그러나 지시서는 `OLD_NAMES`의 “옛 이름 19줄”만 받으라고 하며 18줄 접두사를 받으라는 말이 없다. 더구나 기존 18키 회귀 시험은 입력을 `R.CUSTOM[:18]`에서 동적으로 만들어, 이름을 고친 뒤에는 새 이름 18줄을 “옛 판”으로 시험한다. 그대로 구현하면 진짜 옛 18키 설치본은 `ui_custom_key_가 이미 있다`로 빌드가 멈춰도 시험이 통과한다. | `OLD_NAMES[:12]`, `OLD_NAMES[:18]`, `OLD_NAMES[:19]`를 명시적으로 허용한다. 18키 시험 입력은 수정 전 이름의 고정 표나 별도 스냅샷으로 만들어 새 `CUSTOM`에서 생성하지 않게 한다. |
| 4 | RTC `V016` | E·U·F | 중 | `repo/tools/wbmerge/sai_patch.py:511-519`, `repo/tools/wbmerge/oso_ui.py:16,23-24`, `work/RULES2.md:29,45` | 지시서는 현재 SAI의 검은색 `기본값` 버튼 방식을 그대로 본뜨라고 한다. 하지만 R10은 `기본값`을 위험 버튼으로 보아 붉은 글자를 요구하며, SAI 쪽 `V015`도 바로 그 결함을 고친다. RTC에는 색 지정과 색 단정이 없어 최종 결과에서 RTC `기본값`만 검은색으로 남는다. | `rtc_ui_reset`을 만든 직후 `U.color(U.RED, 'rtc_ui_reset')`을 적용하고 `overlay_set_color == 0xAA2200` 단정을 추가한다. |
| 5 | RTC `RTC-D01` | X·F | 중 | `repo/docs/rtc/RTC_02_IMPLEMENTATION.md:165,170`, `repo/tools/wbmerge/rtc_patch.py:1195-1216` | 방법은 `FEATURES:243`, `RTC_02:42`, `RTC_02:82` 세 줄만 고치라고 하지만, 같은 현재 사실을 적은 `RTC_02:165`의 `ui_custom_key_1~18 18줄`과 `RTC_02:170`의 `끝의 18줄`도 남는다. 특히 제시한 전체 문서 `grep` 통과 조건은 `:165` 때문에 그대로 실패한다. 작업자는 시험 단계에서 다시 범위를 추측해야 하고, 무시하면 문서가 서로 모순된다. | `RTC_02:165`와 `:170`도 목록에 넣어 최종 19줄 및 허용하는 옛 12·18·19키 이름 형태로 고친다. 통과 조건은 다섯 곳을 모두 검사하게 한다. |
| 6 | SAI 머리말·`SAI-C06`·`SAI-U01` / RTC `V017` | D·E·G | 중 | `repo/tools/wbmerge/sai_patch.py:36-37`, `repo/tools/wbmerge/sai_patch.py:105-107`, `repo/tools/wbmerge/rtc_patch.py:295,308,352` | SAI 지시서는 `SP:105-107`의 수치 범위를 RTC `V017`이 더한다고 세 번 전제한다. 실제 RTC `V017`은 `rtc_patch.py`의 `k7`·`on_note`·`on3`만 고치며 SAI 파일을 건드리지 않는다. SAI 항목에도 범위 문구를 고치는 방법이 없어, 세 벌을 모두 적용해도 `2~10`, `4~20`, `0~200` 범위가 화면에 추가되지 않는다. | SAI 2절 항목에 `n_lock`·`n_keep`·`n_block`의 최종 문구와 범위 값을 직접 적고 시험을 둔다. SAI 머리말과 두 항목의 잘못된 `V017` 의존 문구를 없앤다. |
| 7 | SAI `SAI-U01` | U·F | 하 | `repo/tools/wbmerge/sai_patch.py:108,510`, `work/RULES2.md:43` | 지시서가 최종 평소 안내 줄을 41자·38자·21자로 확정하고 시험 상한도 42자로 둔다. R19의 한 줄 30자 안팎 기준에 비해 앞 두 줄이 지나치게 길다. 카드 안에는 들어가더라도 지시서 자체의 화면 규칙을 통과하지 못하며, 42자 시험은 이 위반을 정상으로 고정한다. | 앞 두 문장을 줄이거나 더 나누어 30자 안팎으로 확정하고, 실제 최종 문구에 맞춰 y 위치와 알림 구역 경계를 다시 계산한다. 시험의 42자 상한도 R19에 맞춘다. |

## 2. 문제없다고 확인한 것

- `FIX_ORDER_1`·`FIX_ORDER_2`·`FIX_ORDER_3`: RTC·SAI 항목의 표 순서가 각 단위 파일 1→2→3절의 실제 항목 순서와 맞고, 합친 항목도 대조표에 있다.
- RTC `RTC-T03`: 현재 해석기의 `exec` 반환과 `call_script` 실패 전파 누락이 실제로 `repo/tools/wbmerge/test_rtc.py:158-165,310-319`에 있다.
- RTC `RTC-C01`: 현재 `rtc_cam_off`의 사망 카메라 처리가 템플릿을 구분하지 않는다는 설명이 `repo/tools/wbmerge/rtc_patch.py:414-422`와 맞는다.
- RTC `RTC-C06`·`U12`, SAI `SAI-C06`·`SAI-C17`: 현재 선언은 RTC 에이전트 슬롯 1210~1212, SAI 에이전트 슬롯 1300~1308 및 팀 슬롯 100~228이다(`repo/tools/wbmerge/rtc_patch.py:280`, `repo/tools/wbmerge/sai_patch.py:56-65`). 저장소 전체 검색에서 새 1213~1215, 1309~1311, 팀 230~248의 기존 사용은 찾지 못했다.
- RTC `V006`: `show_object_details_overlay <overlay>`의 인자 수가 `repo/tools/wbmerge/third_party/wreck/header_operations.py:433`과 맞는다.
- RTC `V004`: `set_show_messages <value>`의 인자 수가 `repo/tools/wbmerge/third_party/wreck/header_operations.py:1809`와 맞는다.
- SAI `SAI-C02`: `item_has_property <item> <property>`의 인자 순서가 `repo/tools/wbmerge/third_party/wreck/header_operations.py:1276`과 맞고, 같은 호출 형태가 `repo/tools/wbmerge/omcs_gear.py:110`, `repo/tools/wbmerge/oso_scripts.py:546`, `repo/tools/wbmerge/uis_patch.py:249`에 있다.
- SAI `SAI-C14`: `agent_get_ammo_for_slot <destination> <agent> <slot>`의 순서가 `repo/tools/wbmerge/third_party/wreck/header_operations.py:2670`과 맞는다.
- SAI `SAI-C17`: `team_get_order_position <position> <team> <division>`의 순서가 `repo/tools/wbmerge/third_party/wreck/header_operations.py:2846`과 맞는다.
- SAI `V014`: `overlay_get_val <destination> <overlay>`의 순서가 `repo/tools/wbmerge/third_party/wreck/header_operations.py:3884`와 맞는다.
- 사용자 결정 U5·U6·U7·U10·U12·U19-가·U19-라·U22와 조정 5의 대상 항목은 각각 RTC `RTC-C03`·`V005`·`V028`·`U12`·`V004`·`V016`, SAI `SAI-C02`·`SAI-C06`·`SAI-N01`에 포함되어 있다.
- RTC `RTC-D03`: 문서의 `rtc_patch.ARM_MS` 표기는 실제 코드 이름과 다르고, 현재 관련 상수 이름은 `ARM_FRAMES`이다. `repo/games/mount-blade-warband.md:144`에도 낡은 `ARM_MS`가 남아 있다는 설명이 맞는다.
- SAI `SAI-D01`: 둔기·근접 명령을 모두 제외하는 현재 조건과 `repo/docs/FEATURES.md:285`의 근접만 적은 문구가 실제로 어긋난다.
- SAI `SAI-C06`: 현재 기본값 20·12·10과 문서의 같은 값이 `repo/tools/wbmerge/sai_patch.py:76-77`, `repo/docs/FEATURES.md:292`, `repo/docs/sai/SAI_04_IMPL_START.md:61`에 있다.

## 3. 확인하지 못한 것

- RTC `V001`·`V002`·`V003`·`V005`·`V006`·`V012`·`V016`·`V017`·`V019`·`V028`, SAI `SAI-U03`·`V015`·`V014`·`SAI-U01`: 지시서가 증거로 든 `build\final2\shots`, `G2_obs.md`, `probe.py` 출력이 이 폴더에 없어 캡처 내용과 측정 폭은 확인하지 못했다.
- RTC `RTC-D02`·`RTC-D04`, SAI `SAI-D02`: 생성된 `variables.txt`, `scripts.txt`, `quick_strings.txt`, `mission_templates.txt`가 없어 실제 생성 결과의 개수·번호와 원본 20번 트리거는 직접 대조하지 못했다.
- RTC `RTC-C01`·`V006`·`V028`, SAI `SAI-C01`·`SAI-C02`·`SAI-C03`·`SAI-C06`·`V014`: 사망 카메라 인계, 병사 이름 상자, 밝은 하늘 가독성, 지면 높이, 랜스 기병·공성 AI, 확률 체감, WSE2의 `overlay_get_val` 실행은 게임에서만 판정되므로 확인하지 못했다.
- RTC `R2-A33`, SAI `R2-A31`·`SAI-C08`: “게임에서 확인했다”는 근거 캡처·관찰 로그가 없어서 사실 여부를 확인하지 못했다.
- 공통 5절의 `X-C05` 및 `BLD-C09` 겹침: 해당 단위 파일이 없으므로 표에 적힌 적용 순서만 확인했다. 실제 X 수정 뒤 SAI의 `agent_clear_scripted_mode` 조건이 보존되는지, BLD가 RTC의 새 19칸·옛 20칸 파일을 정확히 받는지는 확인하지 못했다.

## 4. 검토 범위

- `fix/FIX_COMMON.md` 전 절, `fix/FIX_ORDER_1.md`·`FIX_ORDER_2.md`·`FIX_ORDER_3.md` 전체를 읽었다.
- `fix/unit/RTC.md`의 머리말·0~4절과 `fix/unit/SAI.md`의 머리말·1~4절을 모두 읽었다.
- `work/RULES2.md` 전체와 `work/LEDGER.md`, `work/SCENARIOS.md`, `work/SCREENS.md`의 RTC·SAI 관련 줄을 대조했다.
- 생성기·시험·연산 헤더·공통 UI·기능 문서 등 `repo/` 파일 20개의 관련 본문을 직접 열어 확인했고, 슬롯·문구·상수 사용은 `repo/` 전체 검색으로 추가 대조했다.