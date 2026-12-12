# CMP·MISC 검수 (G1b)

기준: 저장소 `docs/final2-review` 브랜치(읽기 전용), 기준 빌드 `build\final2\base\`, 2026-12-11. 범위는 21단계 야영 행동 메뉴 정리(CMP)와 10·11·12단계의 2026-12-05(`d04a656`) 뒤 변경(MISC: Tweaks 새 설정 셋, 보급 마차 500, 전투 진입 문구).
확인용 스크립트와 출력은 `build\final2\g1b\scratch\CMP_MISC\`에 있다(아래 '직접 돌림'은 모두 이 폴더의 스크립트다).

## 1. 판정 요약

| 단위 | 상 | 중 | 하 | 합 |
| --- | --- | --- | --- | --- |
| CMP | 0 | 1 | 4 | 5 |
| MISC | 0 | 3 | 9 | 12 |
| 합 | 0 | 4 | 13 | 17 |

가장 중요한 것 세 개:

1. **MISC-T01(중)**: `test_port_features.py`가 기준 빌드에서 실패한다(`099 game_menus.csv: 표에 없는 줄이 바뀜`). 전투 진입 문구 수정을 넣으면서 시험의 허용 표를 고치지 않았고, 바뀐 두 줄의 내용을 단정하는 줄도 없으며, 이 시험은 묶음(`runall.sh`) 밖이라 실패가 드러나지 않았다.
2. **MISC-C01(중)**: Tweaks 시간 추적이 영웅 경험치 보정분을 `add_xp_to_troop` 한 번으로 넣는다. 저장소 문서에 적힌 엔진 한도(한 번에 30,000)를 넘는 보정분은 사라진다. 새 출처 배율(전투·전투 외)이 대상별 배율에 곱해져 이 한도에 훨씬 쉽게 닿는다(전투 300%면 한 시간 증가분 15,001부터). 시험 해석기는 이 한도를 흉내 내지 않는다.
3. **CMP-T01(중)**: 21단계의 '돌아가는 곳 바꾸기'(`moved`)는 지금 입력에서 한 번도 돌지 않고, 그 부분을 없앤 생성기 사본으로도 `test_camp_menu.py`가 통과한다(직접 돌림).

기능이 틀리게 동작하는 '상' 지적은 찾지 못했다. 네 시험 가운데 `test_camp_menu.py`·`test_ptw_tweaks.py`·`test_uis.py`는 기준 입력으로 통과했고 `test_port_features.py`만 실패했다.

## 2. 지적

### 2-1. CMP

| ID | 심각도 | 관점 | 원장 줄 | 문제(무엇이 어떻게 틀리는가, 사용자에게 보이는 결과) | 근거 `파일:줄` | 실패를 보이는 방법(직접 돌렸으면 결과) | 고치는 안 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| CMP-T01 | 중 | T | CMP-L04 | 옮긴 선택지의 결과에서 `jump_to_menu menu_camp_action`을 하위 메뉴로 바꾸는 갈래가 시험되지 않는다. 지금 입력의 옮긴 선택지 16개(이름 7·모드 9) 결과에는 그 이동이 하나도 없어, 시험의 기대값 식(`idx if j == cidx else j`)이 늘 원래 값 그대로다. 나중에 결과에서 바로 행동 메뉴로 돌아가는 선택지가 생겼을 때 교체가 빠져도 시험이 잡지 못한다 | `tools/wbmerge/camp_menu.py:103~106`, `tools/wbmerge/test_camp_menu.py:110~117`(기대값 114행), `:118~119`(주석이 스스로 '바로 행동 메뉴로 돌아가는 것은 없다'고 적음). 기준 빌드 `base21\menus.txt` 해독 결과 `menu_camp_names`·`menu_camp_mods`의 선택지 결과에 행동 메뉴 이동 0개 | 직접 돌림: `cm_mut.py`(`camp_menu.py`의 `[jt if op == jump_camp else op …]`를 `list(o[3])`로 바꾼 사본을 메모리에 올려 `test_camp_menu.py <base>\base20` 실행) → `결과: 통과` | 시험 3절에 사례를 하나 더한다: 입력 사본에서 옮길 선택지 하나(예: `mno_pf_sort_party`)의 결과 끝에 `jump_to_menu menu_camp_action` 연산을 붙이고 연산 수 칸을 1 올린 뒤 `build`를 돌려, 그 선택지의 이동 대상이 `menu_camp_mods` 번호로 바뀌고 나머지 연산은 그대로임을 단정한다 |
| CMP-T02 | 하 | T | CMP-L03, CMP-L05 | 생성기의 멈춤 갈래 가운데 시험이 없는 것: 모드 선택지가 하나도 없음, 같은 모드 선택지가 둘 이상, 이름 선택지가 둘 이상(시험은 0개 쪽만), 새 선택지 이름이 이미 있음, 머리 줄 구조 다름 | `camp_menu.py:87~88`, `:91~95`, `:96~100`. 시험은 `test_camp_menu.py:120~142`(이미 적용·이름 선택지 빠짐·모드 하나 빠짐·출력이 입력과 같음 넷뿐) | 돌리지 않음(시험 파일을 읽어 확인) | 3절의 `noname`·`part` 사례와 같은 방식으로 세 사례를 더한다: 모드 선택지 9개 이름을 모두 바꾼 입력 → 멈춤, `mno_action_uis` 선택지를 한 번 더 넣은 입력 → 멈춤, 이름 선택지 하나를 두 번 넣은 입력 → 멈춤 |
| CMP-T03 | 하 | T | CMP-L05 | 인자 없이 돌릴 때의 기본 입력이 21단계가 생기기 전 빌드 `build\fin32\module`이다. 그 모듈에는 23단계 뒤 상태와 다른 선택지 구성(20단계까지)이 들어 있고, `HANDOFF.md`의 기본 입력 설명에 이 시험이 없다 | `test_camp_menu.py:22`, `HANDOFF.md:59`(`fin7`과 예외 4개만 적음). `build\fin32\module\menus.txt`에 `menu_camp_names` 0건(직접 검색) | 돌리지 않음 | 기본 입력을 `build\final2\base\base20`(또는 새 최종 빌드의 `base20`)으로 바꾸고 `HANDOFF.md:59`의 예외 목록에 적는다 |
| CMP-U01 | 하 | U(U1) | CMP-L04 | 하위 메뉴에서 연 것 가운데 넷은 나올 때 온 곳(하위 메뉴)이 아니라 한 단계 위 행동 메뉴로 간다: 병종 공방 메뉴의 `돌아가기`, 병종 공방 화면의 `야영으로`, 민간 복장 안내 메뉴의 계속, 봉신 칭호 메뉴의 돌아가기. 같은 하위 메뉴의 다른 선택지(상점·외교·DFES·OMCS·이름 입력·깃발)는 닫으면 하위 메뉴로 온다. 갇히지는 않는다(행동 메뉴에서 다시 들어갈 수 있음) | `tools/pctf/core_patch.py:311~312`(화면에 넘기는 `camp_action`), `:370`(`돌아가기` → `menu_camp_action`). 기준 빌드 `module` 해독: `menu_pctf_main.mno_pctf_back`, `prsnt_pctf_main`, `menu_civilian_info.mno_info_continue`, `menu_lord_new_title_module.mno_go_back`이 `menu_camp_action`으로 이동. 규칙 `docs/final2/work/RULES2.md:62`(U1). 원장 CMP-L04는 이를 '코드대로'로 적음 | 게임 확인 필요(4절 CMP-G02·G03) | 21단계가 `menu_pctf_main`의 `mno_pctf_back`(과 화면의 `야영으로`)을 `menu_camp_mods`로, 원본 두 메뉴의 돌아가기를 `menu_camp_names`로 바꾼다. 바꾸지 않기로 하면 설계 문서에 '이 넷은 행동 메뉴로 돌아간다'를 적는다 |
| CMP-D01 | 하 | D | CMP-L06 | 21단계 뒤에도 옛 경로(행동 메뉴 바로 아래)로 적힌 문서가 남아 있다. 사용자가 행동 메뉴 맨 위에서 쿠알리스 꺼내기·상점·병종 공방·외교를 찾게 된다(실제는 `모드 기능을 연다.` 아래) | `docs/FEATURES.md:123`(쿠알리스 '야영 → 행동 맨 위'. 같은 문서 21~34행은 새 경로), `docs/qualis-stack-design.md:209`, `docs/uis-design.md:284`·`:363`('닫으면 행동 메뉴'), `tools/wbmerge/uis_patch.py:16`(머리말), `tools/pctf/trees/README.md:30`, `docs/dpl/README.md:68`(원장이 이미 적음) | 해당 없음 | 각 줄을 `야영 → 행동 → 모드 기능 → …`으로 고치고, 닫으면 돌아오는 곳을 '모드 기능 메뉴'로 고친다. 설계 기록의 옛 날짜 문단(`uis-design.md` 248행 등 시험 기록)은 그대로 두고 머리에 '2026-12-07부터 모드 기능 아래'를 한 줄 넣는다 |

### 2-2. MISC

| ID | 심각도 | 관점 | 원장 줄 | 문제(무엇이 어떻게 틀리는가, 사용자에게 보이는 결과) | 근거 `파일:줄` | 실패를 보이는 방법(직접 돌렸으면 결과) | 고치는 안 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| MISC-T01 | 중 | T | MISC-L08 | (1) `test_port_features.py`가 실패한다. 커밋 `6d8e1fe`가 `ENCOUNTER_KO`(전투 진입 문구 두 줄)를 넣었는데 시험은 `game_menus.csv`에서 `VASSAL_KO`의 키 밖에 바뀐 줄이 있으면 실패로 본다. (2) 바뀐 두 줄의 내용(`{reg10}`·`{reg11}`, `{s1}`·`{s2}` 자리)과 로그 `ko_encounter`를 단정하는 줄이 없어, 표의 앞뒤 문구가 뒤바뀌어도 잡지 못한다. (3) 이 시험은 묶음 밖이라 실패가 묻혔고, 인계 문서는 '통과'로 적혀 있다 | `tools/wbmerge/test_port_features.py:256`(`log['ko_terms']`만 봄), `:258~263`(`for f, rows_ in ps.VASSAL_KO.items()` … `표에 없는 줄이 바뀜`), `tools/wbmerge/port_features.py:173~176`·`:765`, `tools/wbmerge/runall.sh`(`test_port_features` 0건), `HANDOFF.md:53`(`build\fin12` 입력으로 통과) | 직접 돌림: `test_port_features.py <base>\09_pctf` → `실패: 099 game_menus.csv: 표에 없는 줄이 바뀜 ['menu_simple_encounter', 'menu_join_battle']`, `결과: 실패 1건`, exit 1(`pf_run.log`). 기준 로그 `build\final2\extra_log\port_features.log`와 같음 | ① 258~263행의 순회를 두 표의 합으로 바꾼다: `for f in sorted(set(ps.VASSAL_KO) \| set(pf.ENCOUNTER_KO)): rows_ = {**ps.VASSAL_KO.get(f, {}), **pf.ENCOUNTER_KO.get(f, {})}` 뒤 본문은 그대로(바뀐 뒤 문구 = `v[1]`, 글꼴, 앞 문구 = `v[0]`, 표 밖 줄 불변). ② 256행 옆에 `sorted(log['ko_encounter']['fixed']) == sorted(k for r in pf.ENCOUNTER_KO.values() for k in r)`를 더한다. ③ 뜻 단정: `menu_simple_encounter` 줄에 `'아군 {reg10}'`과 `'적군 {reg11}'`이 들어 있고, `menu_join_battle` 줄에서 `{s2}`가 `{s1}`보다 앞임. ④ 270~275행의 중단 사례와 같은 꼴로 `game_menus.csv`의 `menu_join_battle` 줄을 제3의 문구로 바꾼 입력 → `PortError`. ⑤ 묶음에 넣거나(약 5분 30초), 넣지 않으면 `HANDOFF.md:53`에 마지막으로 통과한 빌드와 날짜를 고쳐 적는다 |
| MISC-C01 | 중 | C2 | MISC-L01, MISC-L02 | 시간 추적이 영웅(플레이어·동료)의 경험치 보정분을 `add_xp_to_troop` 한 번으로 넣는다. 저장소 문서는 이 연산이 한 번에 최대 30,000만 더한다고 적는다. 30,000을 넘는 보정분은 사라지고, 추적이 곧바로 현재 경험치를 새 기준으로 잡으므로 다음 시간에 되찾지 못한다. 새 출처 배율은 대상별 배율에 곱해지므로(둘 다 최대 40000) 훨씬 낮은 값에서 닿는다: 전투 300%·대상별 100%면 한 시간 증가분 15,001 이상에서 3배가 되지 않는다. 설계 20절·`FEATURES.md` 5절에 이 한계가 없고, 시험 해석기는 한도 없이 그대로 더해 통과한다 | `tools/wbmerge/ptw_tweaks.py:185`(한 번 호출 뒤 `troop_get_xp`로 기준 갱신), `:162~164`(`_mix` 곱), `tools/wbmerge/test_ptw_tweaks.py:423~424`(해석기), `games/mount-blade-warband.md:112`, `docs/TROUBLESHOOTING.md:207`, `tools/pctf/pctf_const.py:89~91`(`XP_ADD_MAX = 30000`, PCTF는 나눠 넣음), `docs/pendor-tweaks-design.md:526~540`(한계에 없음) | 직접 돌림: `tick_probe.py <base>\11_tweaks`의 C(전투 300%, 증가 20,000, 표식 1) → `add_xp_to_troop` 인수 40,000이 한 번에 나감(플레이어·동료 둘 다). 엔진이 30,000으로 자르면 기대 +40,000 가운데 10,000이 빠진다. 영웅에도 같은 한도가 걸리는지는 게임 확인 필요(4절) | 영웅 보정분이 30,000을 넘으면 30,000 이하 조각으로 나눠 여러 번 넣는다(반복 한도를 두고, 한도를 넘는 몫은 설계 문서에 실효 상한으로 적는다). 시험 해석기의 `add_xp_to_troop`을 `min(값, 30000)`으로 바꾸고 '전투 300%·증가 20,000 → 합 +40,000' 사례를 더한다. 병사 쪽 `party_add_xp_to_stack`의 한도는 게임에서 재어 같은 처리를 정한다 |
| MISC-T02 | 중 | T | MISC-L04 | 두 출처 배율이 100일 때 추적 결과가 넣기 전과 같다는 단정이 없다. 시험의 `fresh()`가 새 두 변수를 0으로 두므로, 8절의 추적 시험(PTW-C07 등)은 모두 '출처 배율 0 = 곱하지 않음' 갈래에서 돈다. 게임에서는 `ptw_validate`가 0을 100으로 바꾸므로 그 갈래는 생기지 않고, 실제로 도는 '100을 곱하고 100으로 나눔' 갈래는 50·300·1 사례로만 간접 확인된다 | `test_ptw_tweaks.py:451~454`(`fresh`), `:468~469`(보통 값 단정), `:471~478`(새 사례: 50×200, 300, 1×50), `ptw_tweaks.py:162~164`, `docs/pendor-tweaks-design.md:537`('둘 다 100이면 계산은 전과 같다') | 직접 돌림: `tick_probe.py`의 A(둘 다 0)·B(둘 다 100)·B2(둘 다 100, 표식 1) → 세 결과가 같음(`A == B == B2: True`). 코드는 맞고 시험만 비어 있다 | `fresh()`의 기본값에 `ptw_train_xp_pct=100, ptw_battle_xp_pct=100`을 넣어 기존 추적 시험이 실제 갈래에서 돌게 하고, '둘 다 0'은 사례 하나로 따로 두어 두 결과가 같음을 단정한다 |
| MISC-C02 | 하 | C1 | MISC-L01 | 전투 표식(`ptw_battle_flag`)은 `count_mission_casualties_from_agents`와 `party_give_xp_and_gold` 두 스크립트에서만 선다. 기준 빌드에서 앞의 것을 부르는 전투 틀은 8개(`mst_lead_charge`, `mst_village_attack_bandits`, `mst_village_raid`, 공성 5개)이고 `mst_bandit_lair`에는 없다. 도적 소굴 전투에서 얻은 경험치는, 그 뒤 승리 메뉴를 거치지 않는 한 '전투 외 %'로 계산된다. 설계 20절의 한계에는 '한 시간 안의 다른 증가분'만 적혀 있다 | `tools/wbmerge/tweaks.json:48`(훅 2곳), `docs/pendor-tweaks-design.md:538`. 기준 빌드 `module` 해독: 두 스크립트 머리의 표식 블록(연산 0~3, 1~4), 호출하는 틀 목록 | 게임 확인 필요(4절, 새로 필요) | 표식을 세울 곳을 전투 틀 쪽 공통 지점(예: 전투가 끝날 때 도는 다른 원본 스크립트)으로 넓히거나, 한계로 설계 20절과 `FEATURES.md` 5절에 적는다 |
| MISC-C03 | 하 | C1 | MISC-L01, MISC-L02 | 출처 배율과 대상별 배율의 곱(최대 16,000,000%)이 계산이 감당하는 범위를 넘는다. `_scale`은 넘침을 막으려고 곱하기 전 증가분을 `2e9 / (배율 − 100)`로 자르므로, 곱이 아주 크면 증가분이 얼마든 같은 보정분이 나온다(둘 다 40000이면 증가분이 125로 잘림). 화면은 두 값을 각각 40000까지 받는다 | `ptw_tweaks.py:132~140`(`_scale`), `:162~164`, `tweaks.json:48~49`(1~40000) | 직접 돌림: `tick_probe.py`의 D(전투 40000 × 대상별 40000, 증가 100,000) → 보정 19,999,875(= 125 × 159,999). 증가분에 비례하지 않는다 | `_mix`에서 곱한 결과를 대상별 배율의 상한(40000)으로 묶거나(`val_min`), 설계 20절에 '두 배율의 곱은 40000%까지'를 적고 화면 안내 줄에 넣는다 |
| MISC-T03 | 하 | T | MISC-L01 | '전투가 끝남 → 표식 1 → 다음 추적이 전투 배율'을 이어서 돌리는 시험이 없다. 추적 시험은 표식을 손으로 1로 넣고, 두 훅 대상 스크립트 이름은 시험 파일에 나오지 않으며, 보정 블록 해석(5절)은 직접 쓴 블록을 건너뛰고 6절의 사례 표에 `battle_xp_pct`가 없다 | `test_ptw_tweaks.py:475`(손으로 넣음), `:937~938`(직접 쓴 블록은 모양 검사만), `:968~975`(`custom_cases` 5개). 시험 파일에서 `count_mission_casualties`·`party_give_xp_and_gold` 검색 0건 | 돌리지 않음(시험 2절 전체는 읽지 않음, 6절 참조) | 6절 `custom_cases`에 `battle_xp_pct`를 넣는다: (설정 100, 표식 0 → 1), (설정 0, 표식 0 → 0). 대상은 `ptw_battle_flag`. 두 훅 블록이 각각 `party_clear p_player_casualties`·`call_script calculate_main_party_shares` 바로 앞에 있음도 단정한다 |
| MISC-T04 | 하 | T | MISC-L07 | 고정 값 아이템의 멈춤 갈래(원래 값이 0이 아님, 번호를 못 찾음)에 시험이 없다. 원본이 바뀌어 보급 마차에 값이 생겼을 때 멈추는지 시험으로는 알 수 없다 | `tools/wbmerge/uis_patch.py:165~180`. `test_uis.py`의 보급 마차 단정은 `:316~325`·`:525~528`(값 500·계수 100·할인) | 직접 돌림: `uis_probe.py`가 임시 사본으로 `special_values`를 부름 → 값 500인 입력 `itm_baggage_train 값이 0이 아니다: 500`으로 멈춤, 없는 번호 `고정 값 아이템을 찾지 못함`으로 멈춤. 코드는 맞고 시험만 비어 있다 | `test_uis.py`에 두 사례를 더한다: 12단계 출력의 `item_kinds1.txt`(값 500)에 `special_values`를 다시 부르면 `PortError`, 없는 번호를 주면 `PortError` |
| MISC-C04 | 하 | C5 | MISC-L07 | 보급 마차의 아이템 값을 0 → 500으로 바꾼 것은 전체 상점만이 아니라 값을 읽는 다른 곳에도 걸린다. 확인한 것: OSO 창고 분류가 '값 > 0'이면 넣을 수 있음·팔 수 있음으로 보므로 보급 마차가 창고 일괄 판매 대상이 된다(판매가 값의 20% = 100 디나르, 남은 양 비례). 원본은 선술집 주인이 전리품 2개로 보급 마차를 준다고 기록돼 있어, 그 경로로 얻은 것을 팔 수 있게 된다. 인계·문제 해결 문서에는 '정보창도 500'만 적혀 있다 | `uis_patch.py:54`·`:288~293`, `tools/wbmerge/oso_scripts.py:547~548`(값 > 0 → `reg1`·`reg2`), `:551~555`(판매가), `tools/wbmerge/oso.json:15`(`sell_pct` 20), `games/mount-blade-warband.md:150`(원본 입수 경로), `HANDOFF.md:120`, `docs/TROUBLESHOOTING.md:253` | 게임 확인 필요(4절 MISC-G09, OSO 창고는 새로 필요) | 바꾸지 않을 거면 `games/mount-blade-warband.md` 보급 마차 행과 `docs/uis-design.md`에 '값 500의 영향: 원본 상인 되팔기, OSO 창고 판매 100 디나르'를 적는다. 막으려면 `oso_stock_class`의 예외(쿠알리스·주머니)에 보급 마차를 더한다(OSO 단위와 맞물림, X) |
| MISC-D01 | 하 | D | MISC-L07 | 전체 상점 문서가 2026-12-05 변경 전 상태다: 설계 문서는 '보급 마차는 값 0이라 고정 목록과 무역품 분류에서 빠진다', '식량 14개'로 적고, 기능 정의는 아이템 2,775개로 적는다. 지금은 보급 마차가 나오고(식량 15개) 대상은 2,776개다 | `docs/uis-design.md:306`·`:308`·`:433`, `docs/FEATURES.md:104` | 직접 돌림: `uis_probe.py <base>\11_tweaks <base>\12_uis` → 상점 대상 2,776(보급 마차를 빼던 규칙으로는 2,775), 값 0 아이템 33 → 32. `test_uis.py` 로그의 식량 15개 | `uis-design.md` 10-4절·10-10절에 '2026-12-05: 보급 마차만 500 디나르 고정 값으로 되돌림(`SPECIAL_PRICE`), 식량 15개, 대상 2,776개'를 더하고 `FEATURES.md:104`의 수를 고친다 |
| MISC-D02 | 하 | D | MISC-L07 | 시나리오 MISC-G08의 기대('할인율만큼 싼 값, 정보창과 차감액이 같음')가 설계·코드와 다르다. 정보창 계수(`reg1`)에는 진입 할인이 들어가지 않아 정보창은 할인 전 값을 보인다. 보급 마차는 정보창 500, 칸 가격·차감 450이 설계대로다. 이 기대로 게임을 보면 정상 동작을 실패로 적게 된다 | `docs/final2/work/SCENARIOS.md:261`, `docs/uis-design.md:432`('게임 정보창은 할인 전 가격을 보인다'), `uis_patch.py:336~338`(할인은 `:l3`에만, `reg1`은 계수), `test_uis.py:525~528`(할인 10% → 450) | 해당 없음 | 시나리오의 기대를 '칸 가격과 차감액이 450으로 같고 정보창은 500(할인 전)'으로 고친다. 정보창도 할인 값을 보이게 하려면 계수 100 대신 100 − 할인율을 넘기는 안이 있다(보급 마차는 값 × 계수라 가능) |
| MISC-X01 | 하 | C9 | MISC-L08 | 번역 줄 고침 함수가 표 이름을 받지 않아, 전투 진입 문구 줄이 예상과 달라 멈출 때도 오류 문구가 '`pf_settings.VASSAL_KO` 확인'으로 나온다(봐야 할 표는 `port_features.ENCOUNTER_KO`). 또 입력에 `languages\en`이 없으면 문구 수정이 로그의 `skipped`만 남기고 조용히 건너뛴다 | `port_features.py:842~843`, `:858`, `:765` | 돌리지 않음 | `fix_ko_terms`에 표 이름 인자를 더해 오류 문구에 넣는다. 건너뛸 때는 표준 출력에 한 줄을 낸다 |
| MISC-U01 | 하 | U(R19) | MISC-L01, MISC-L02 | 새 두 설정의 라벨이 한 줄 63자·66자로 이 화면에서 가장 길다(그 전 가장 넓은 라벨은 폭 468.0, 왼쪽 끝 212.0). 계산으로는 영역 안에 들지만(왼쪽 끝 128·104.5), 소제목과 안내 줄의 왼쪽 끝이 가장 긴 라벨에 맞춰지므로 화면 전체의 소제목 자리가 약 212 → 105로 옮겨졌다. 시험은 라벨의 왼쪽 끝이 영역 안인지 단정하지 않는다 | `tools/wbmerge/tweaks.json:48~49`(이름), `ptw_tweaks.py:342~344`(`head_x`), `test_ptw_tweaks.py:670~676`(소제목 x와 안내 줄 너비만), `docs/final2/work/RULES2.md:43`(R19 한 줄 30자 안팎) | 직접 돌림: `ptw_layout.py` → `train_xp_pct` 66자 폭 575.5 왼쪽 끝 104.5, `battle_xp_pct` 63자 폭 552.0 왼쪽 끝 128.0. 게임에서 잘림·겹침은 4절 | 이름의 괄호를 줄인다(예: `전투 경험치 %(부대 전체, 대상별 %와 곱함)`). 시험 675행 옆에 '모든 라벨의 왼쪽 끝 ≥ 영역 왼쪽 여백'을 더한다 |

### 2-3. 단계 사이 계약(X, 지적 아님)

| 표시 | 계약 | 근거 |
| --- | --- | --- |
| X | 21단계는 입력의 `menu_camp_action`에 이름 선택지 7개와 `mno_camp_recruit_prisoners`가 정확히 하나씩 있어야 하고, 모드 선택지는 있는 것만 옮긴다(9·10·12·15·16·17·20단계가 넣은 것) | `camp_menu.py:28~31`, `:91~98` |
| X | 15단계 쿠알리스가 행동 메뉴 머리에 넣은 연산(`call_script qgp_sync`)은 두 하위 메뉴 머리에 그대로 복사된다. `mno_qgp_take_out`의 조건(`qgp_pouch > 0`)이 하위 메뉴에서도 갱신된 값을 본다 | `camp_menu.py:120~124`, `test_camp_menu.py:108`, `base21` 해독 |
| X | 22단계는 입력에 `menu_camp_mods`가 있어야 돌고, 23단계는 `menu_camp_mods`에서 `mno_dfes_camp` 다음·`mno_omcs_camp` 앞에 선택지를 넣는다 | `tools/wbmerge/sai_patch.py:536~537`, `tools/wbmerge/nfr_patch.py:28` |
| X | 19단계 RTC가 `count_mission_casualties_from_agents`를 다시 고친 뒤에도 Tweaks 표식 블록은 머리(연산 0~3, `party_clear p_player_casualties` 앞)에 남아 있다. `party_give_xp_and_gold`도 같다(연산 1~4) | `tools/wbmerge/rtc_patch.py:47~50`, 기준 빌드 `module` 해독 |
| X | 전투 진입 문구 두 줄(`menu_simple_encounter`·`menu_join_battle`)을 쓰는 생성기는 10단계뿐이다. 13단계가 `languages\en`을 `ko`로 복사한다. `10_features`·`base20`·`module`의 `en`·`ko`에서 두 줄이 새 문구로 같다 | `port_features.py:173~176`, `tools/wbmerge/chain.py:81`, `tools/build_complete.ps1:233~235`, 기준 빌드 검색 |
| X | 14단계의 변수 이전(옛 배치 세이브, `pf_var_layout_v2 = 0`)은 새 8칸을 포함한 원래 자리를 0으로 지운 뒤 표식을 1로 두고, 같은 스크립트 뒤쪽에서 `ptw_validate`가 돈다. 새 게임은 `ptw_validate` 뒤 표식 1. 어느 쪽이든 새 세 설정은 0 → 100이 된다(X_DIFF의 X-Q2) | 기준 빌드 `module` 해독: `wse_savegame_loaded` 연산 1~194·1582, `game_start` 연산 2711~2712 |

## 3. 원장 줄 대조

| 원장 줄 | 코드를 끝까지 읽었는가 | 시험이 이 줄을 단정하는가(예 / 일부: 무엇이 빠짐 / 아니오) | 지적 ID(없으면 '없음') |
| --- | --- | --- | --- |
| CMP-L01 | 예(`camp_menu.py` 전체, `base21`의 `menu_camp_action` 6개 해독) | 예(1절 68~99행) | 없음 |
| CMP-L02 | 예(8개와 조건 해독: 민간 복장·부대 이름은 조건 없음, 나머지 5개는 원본 조건 그대로) | 예(2절: 목록·수 칸·머리·조건·글) | 없음 |
| CMP-L03 | 예(`base21` 10개, `module` 11개 순서 해독) | 일부: 모드 선택지 0개·중복 멈춤이 빠짐 | CMP-T02 |
| CMP-L04 | 예(`moved`·`back`, `module`에서 행동 메뉴로 이동하는 곳 전부 찾음) | 일부: 바뀌는 경우가 한 번도 돌지 않음 | CMP-T01, CMP-U01 |
| CMP-L05 | 예 | 일부: 멈춤 갈래 다섯이 빠짐, 기본 입력이 옛 빌드 | CMP-T02, CMP-T03 |
| CMP-L06 | 예(문서 검색) | 해당 없음(문서) | CMP-D01 |
| MISC-L01 | 예(`ptw_tweaks.py` 전체, `11_tweaks`의 `ptw_tick`·두 훅 해독) | 일부: 훅에서 표식이 서는 것, 엔진 한도, 표식이 서지 않는 전투가 빠짐 | MISC-C01, MISC-C02, MISC-C03, MISC-T03, MISC-U01 |
| MISC-L02 | 예 | 일부: 위와 같음(한도) | MISC-C01, MISC-C03, MISC-U01 |
| MISC-L03 | 예(`tweaks.json:50`, 단순 트리거 #64의 블록 50~59와 `consume_food` 해독. 블록이 쓰는 `:l13`·`:l14`는 그 트리거의 다른 곳에서 쓰이지 않음) | 예(7b: 100·50·1·250·1000·0, 누적) | 없음 |
| MISC-L04 | 예(`ptw_validate` 182~196: 0 → 100, 범위 1~40000·1~1000. 식량은 100이면 블록을 건너뜀) | 일부: 경험치 두 배율 100 갈래의 직접 단정이 빠짐. `ptw_validate`의 0 → 기본값은 4절(909~925행)이 모든 설정에 대해 단정 | MISC-T02 |
| MISC-L05 | 예(`ptw_tweaks.py:596`) | 예(869행 부근) | 없음 |
| MISC-L06 | 예(`tweaks_layout.json`, `11_tweaks`·`module`의 `variables.txt` 1672~1679가 새 8개, 채움 칸 45개, `base` 1694 자리 `ptw_cfg_version` — `lay.py`로 확인) | 예(881~885행) | 없음 |
| MISC-L07 | 예(`uis_patch.py` 54·152~180·288~293·329~338, `item_kinds1.txt`의 값 0 → 500) | 일부: 멈춤 갈래가 빠짐 | MISC-T04, MISC-C04, MISC-D01, MISC-D02 |
| MISC-L08 | 예(`ENCOUNTER_KO`·`fix_ko_terms`, 두 메뉴 머리와 `encounter_calculate_fit` 해독: `reg10` = 아군, `reg11` = 적군, `s1` = 적 부대, `s2` = 아군 부대 → 새 문구가 맞음) | 아니오(시험이 오히려 이 변경 때문에 실패) | MISC-T01, MISC-X01 |

## 4. 게임에서 봐야 판정되는 것

| 원장 줄 | 볼 것 | 까닭(코드로 판정할 수 없는 이유) | 이미 있는 시나리오 번호 또는 '새로 필요' |
| --- | --- | --- | --- |
| CMP-L01~L03 | 행동 메뉴 6줄, 이름 하위 메뉴 최대 8줄, 모드 기능 11줄이 잘리지 않는가 | 메뉴가 몇 줄부터 잘리는지는 엔진이 그린다 | CMP-G01 |
| CMP-L04, L06 | 모드 기능의 각 선택지를 열고 닫았을 때 돌아오는 곳. 병종 공방의 `돌아가기`·`야영으로`가 행동 메뉴로 가는 것(CMP-U01) | 화면을 닫은 뒤 엔진이 띄운 메뉴로 돌아오는 동작 | CMP-G02 |
| CMP-L04 | 민간 복장 안내·봉신 칭호 메뉴에서 나오면 행동 메뉴인 것(CMP-U01), 이름 입력·깃발 화면은 이름 하위 메뉴 | 위와 같음 | CMP-G03 |
| CMP-L02, L03 | 새 게임에서 조건부 선택지가 빠진 모양 | 조건 값은 세이브 상태 | CMP-G04 |
| MISC-L01, L02 | 설정 화면의 새 두 줄(63·66자 라벨, 글자 상자)과 소제목 줄의 실제 모양. 왼쪽 잘림·위아래 겹침 | 글자 폭은 계산값이고 실제 그리기는 엔진 | MISC-G01(자리와 모양을 볼 것으로 더함) |
| MISC-L01, L02 | 영웅 한 명의 한 시간 보정분이 30,000을 넘을 때 실제로 더해지는 양(예: 전투 경험치 %를 2000으로 두고 큰 전투 한 번) | `add_xp_to_troop`의 한도가 영웅에도 같은지, `party_add_xp_to_stack`에도 있는지는 엔진 동작 | 새로 필요(MISC-C01) |
| MISC-L01 | 도적 소굴 전투 뒤 한 시간의 경험치가 전투 배율인지 전투 외 배율인지 | 그 전투 틀이 승리 메뉴를 거치는지와 경험치가 들어오는 때 | 새로 필요(MISC-C02) |
| MISC-L01 | 전투 300%의 실제 경험치 변화 | 엔진이 전투 경험치를 주는 때와 추적 시각 | MISC-G02 |
| MISC-L02 | 전투 외 1%·400%의 변화 | 훈련 경험치는 원본 트리거가 준다 | MISC-G03 |
| MISC-L01, L02 | 전투 직후 한 시간의 다른 증가분이 전투 쪽으로 가는 것(설계의 한계와 같은지) | 위와 같음 | MISC-G04 |
| MISC-L03 | 식량 소모 50·1·1000 | 지도 시간과 트리거 | MISC-G05 |
| MISC-L04 | 세 설정 100으로 저장·불러오기 뒤 값 유지 | 세이브 | MISC-G06 |
| MISC-L07 | 보급창고의 보급 마차 줄, 정보창 500, 구매 500 차감 | 정보창 구매가는 엔진 계산 | MISC-G07 |
| MISC-L07 | 진입 할인 10%에서 칸 가격·차감 450, 정보창 500(시나리오 기대는 MISC-D02대로 고쳐서 봄) | 위와 같음 | MISC-G08 |
| MISC-L07 | 보급 마차를 원본 상인에게 되팔 때 값, OSO 창고에 넣어 일괄 판매할 때 값(100 디나르 예상) | 상인 매입가는 엔진·원본 계수 | MISC-G09, OSO 창고는 새로 필요(MISC-C04) |
| MISC-L08 | 조우 메뉴의 아군·적군 수 | 레지스터 값은 엔진이 채움 | MISC-G10 |
| MISC-L08 | 합류 메뉴의 두 부대 이름 자리 | 위와 같음. 게임 기록 없음 | MISC-G11 |

## 5. G1a 결함 후보의 판정

| 후보(G1A_OPEN의 문장을 줄여서) | 판정(확정 → 지적 ID / 아님) | 근거 |
| --- | --- | --- |
| 옮긴 원본 선택지 7개의 조건 블록을 읽지 않았다 | 아님(읽음, 결함 없음) | `base21` 해독: 조건·글은 20단계와 같고(`test_camp_menu.py:112`), 민간 복장·부대 이름과 돌아가기는 조건이 없어 메뉴가 비지 않는다 |
| 모드 기능 11개가 한 화면에 드는지 기록이 없다 | 게임 확인(4절 CMP-G01) | 코드로 판정할 수 없음 |
| 외교 화면을 21단계 뒤 경로로 연 게임 기록이 없다 | 게임 확인(4절 CMP-G02) | `module` 해독으로는 `mno_dpl_camp`가 `menu_camp_mods`에 있고 조건이 없다 |
| 21단계는 늘 돈다 — 앞 단계를 뺀 빌드에서 `camp_menu.py` 시험이 없다 | 일부 확정 → CMP-T02 | 모드 하나가 빠진 입력은 시험이 본다(`test_camp_menu.py:130~137`). 모드 0개·중복 갈래는 시험 없음. `-No…` 스위치로 실제 빌드를 돌려 보지는 않았다(6절) |
| 기본 입력이 옛 빌드인 시험(`test_camp_menu.py:22`, `test_port_features.py:30`, `test_ptw_tweaks.py:32`, `test_uis.py:33`) | `test_camp_menu.py`는 확정 → CMP-T03. 나머지 셋은 아님 | 셋은 `HANDOFF.md:59`가 예외로 적고 '단계 폴더를 인자로 주어 돌린다'고 안내한다. `test_camp_menu`의 `fin32`는 그 줄에 없다 |
| 전투 진입 문구 수정에 자동 시험이 없다 | 확정 → MISC-T01 | `test_port_features.py:256~263` |
| 두 경험치 배율이 100일 때의 직접 단정이 없다 | 확정 → MISC-T02 | `test_ptw_tweaks.py:451~454`·`:468~478`. 코드는 같음을 `tick_probe.py`로 확인 |
| (컨트롤러 확정) `test_port_features.py`가 실패한다 | 확정 → MISC-T01 | 직접 돌려 같은 문구로 실패(exit 1) |
| Tweaks 새 세 줄의 자리와 글자 상자 줄의 모양 | 자리는 확인, 모양은 게임 확인 → MISC-U01, 4절 | `ptw_layout.py`: `food_use_pct`는 '부대' 분류 전체 7번째 줄(숫자 상자), 두 경험치 설정은 '성장' 분류 26·27번째 줄(글자 상자), 전체 56줄 |
| `menu_join_battle` 문구의 게임 확인 기록이 없다 | 게임 확인(4절 MISC-G11) | 머리 연산으로는 `s1` = `g_enemy_party`, `s2` = `g_ally_party`라 새 문구('{s2}를 도와 {s1}과')가 맞다 |
| 보급창고의 진입 할인 조건과 닫는 길 | 할인 조건은 확인, 닫는 길은 확인 불가 | 할인율은 진입 인자 슬롯 337(`docs/uis-design.md:428`), OSO 시설 정의의 `discount_pct_l2` 10(`tools/wbmerge/oso.json:17`·`:19`). 닫는 길은 읽지 않음(6절) |

## 6. 확인하지 못한 것

- 엔진: `add_xp_to_troop`의 30,000 한도가 영웅(플레이어·동료)에도 같은지, `party_add_xp_to_stack`에 한도가 있는지, 음수 인수의 동작. 문서 기록은 PCTF Pool 병종으로 잰 것이다(MISC-C01의 전제).
- 부하에게 맡기는 전투(모의 계산)에서 경험치가 들어오는 때와 표식의 관계. 표식이 서는 곳 두 스크립트의 호출자만 확인했다.
- `build_complete.ps1`의 `-No…` 스위치 조합으로 21단계가 실제로 어떻게 끝나는지(전체 빌드 금지). 10단계 pandol 선택지 3개에는 빼는 스위치가 없어 '모드 선택지 0개' 멈춤은 기본 선택 목록에서는 생기지 않는 것으로 읽었다.
- 인자 없는 기본 입력(`build\fin32\module`, `pctf_build`, `features_build`, `tweaks_build`)으로 네 시험이 지금 통과하는지. 폴더가 있는 것만 확인했다.
- `test_ptw_tweaks.py`의 2절·3절·10절과 `test_port_features.py`의 80~235행·275행 뒤, `test_uis.py`의 변경 밖 부분은 끝까지 읽지 않았다. MISC-T03의 '훅 연결 시험 없음'은 이름 검색과 5·6·8절을 읽은 결과다.
- 전체 상점 화면의 닫는 길과 보급창고 화면의 실제 모양, Tweaks 설정 화면의 실제 그리기(4절).
- 원본 작전실 관리인 대화의 500 디나르 근거는 `games/mount-blade-warband.md:150`의 기록만 보았고 대화 줄을 해독하지 않았다.
- 보급 마차 값 500이 닿는 다른 곳: `store_item_value`를 쓰는 스크립트 16개 가운데 `oso_stock_class`·`oso_stock_price`·`pf_auto_sell`만 읽었다. 전투 틀 14곳·대화 5곳·단순 트리거 1곳의 후보는 읽지 않았다.
