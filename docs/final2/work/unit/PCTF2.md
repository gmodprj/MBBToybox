# PCTF2 검수 (G1b)

범위: `git -C "E:/Toybox's/MBB Toybox" diff d04a656..HEAD -- tools/pctf`(29개 파일, 코드 파일은 `core_patch.py`·`pctf_const.py`·`pctf_scripts.py`·`test_core.py`·`test_tree_cfg.py`·`tree_audit.py`·`tree_cfg.py`·`trees/build_phoenix12.py`·`trees/build_orders.py`)와 원장 `PCTF2-L01`~`L16`. `pctf_screens.py`·`pctf_ui.py`는 이 구간에 바뀐 줄이 없다(L14·L15·L16이 가리키는 화면 코드는 그 전부터 있던 것).

돌린 것(모두 읽기 전용, 출력은 `build\final2\g1b\scratch\PCTF2\`):

| 실행 | 결과 |
| --- | --- |
| `py -I -X utf8 tools/pctf/test_core.py` | 통과(1분 40초). 출력이 기준 로그 `build\final2\base_log\pctf.log`와 같다(`test_core.out`) |
| `py -I -X utf8 tools/pctf/test_tree_cfg.py` | `통과` 147줄, 실패 0(`test_tree_cfg.out`). 기준 로그 `tree.log`도 147줄 |
| `scratch\PCTF2\vm_checks.py` | `test_core.py`의 해석기로 레벨 적용·되돌림·`야영으로`·새 이름 저장을 돌림(아래 지적의 '직접 돌림') |
| `scratch\PCTF2\tree_checks.py` | `tree_cfg`·`tree_audit`·두 생성기를 불러 메모리에서만 돌림(파일을 쓰지 않음). 출력 `tree_checks.out` |
| `scratch\PCTF2\txt_checks.py` | 기준 빌드 `09_pctf`·`module`의 `wse_game_saved`·`wse_window_opened`·간격 0 단순 트리거를 해독 |
| `git cat-file -t`, `git branch -a --contains`, `git tag --contains` | D02 |

## 1. 판정 요약

지적 27건: 상 1, 중 13, 하 13.

가장 중요한 세 가지:

1. **PCTF2-U01(상)**: 병종 편집 화면의 숫자 상자 셋(승급 비용·주급·승급 경험치)이 다섯 자리 이상이 될 수 있는 값을 담는다(R3). 미리 만든 군단 19개 파일의 1,824병종 가운데 247병종이 승급 경험치 1만 이상이라 실제로 잘려 보인다. 저장되는 값은 온전하다(표시만 잘림).
2. **PCTF2-C02(중)**: `새 이름으로 저장`이 '빈 자리'를 목록 파일(`pctfindex.json`)만 보고 정한다. 목록에 없는 자리에 `pctfshared<N>.json`이 있으면 알림 없이 덮는다(해석기로 재현). `tree_cfg.py install`이 WSE 폴더의 목록을 못 찾으면 빈 목록에서 시작하는 것(PCTF2-C11)과 이어진다.
3. **PCTF2-C01(중)**: 쌍둥이 ↔ 원래 병종 바꾸기가 같은 병종 스택에 합쳐질 때 옮긴 스택의 경험치와 승급 가능 수를 버린다. 교환 창 수정(L02)으로 이 갈래가 상대 부대(주둔군에 이미 같은 병종이 있을 때)에서도 돈다. 시험은 합쳐지지 않는 경우만 본다(PCTF2-T02).

원장 L01~L16 가운데 코드로 틀린 동작이 확인된 것은 없고(L04 레벨 62, L05 목표 63, L10 가득 참, L14 동기화 끔은 코드·해석기에서 문서대로), 지적은 경계 조건·도구의 입력 검사·시험 공백·문서에 몰려 있다.

## 2. 지적

| ID | 심각도 | 관점 | 원장 줄 | 문제(무엇이 어떻게 틀리는가, 사용자에게 보이는 결과) | 근거 `파일:줄` | 실패를 보이는 방법(직접 돌렸으면 결과) | 고치는 안 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| PCTF2-U01 | 상 | U(R3) | L15 | 숫자 상자 셋이 다섯 자리 이상 값을 담는다: 승급 비용(상한 100,000), 주급(상한 10,000), 승급 경험치(상한 1,000,000). 숫자 상자는 네 자리만 보이므로 12,000이 `2000`으로 보인다. 상자 크기는 정하지 않는다(`place`와 `overlay_set_val`뿐). 이벤트는 트리거 인수 값을 슬롯에 그대로 쓰므로 저장 값은 온전하고 옆 `처음 값` 문구는 온 값을 보인다(원인은 저장이 아니라 상자 표시) | `tools/pctf/pctf_screens.py:200`·`:205`·`:210`(상자), `:316~321`(저장), `tools/pctf/pctf_const.py:77`(`UW_MAX_COST, UW_MAX_WAGE = 100000, 10000`), `:99`(`UXP_MAX = 1000000`), `docs/final2/work/RULES2.md:22`(R3) | `tools/pctf/trees`의 명세 19개를 세면 `upgrade_xp` 최대 15,000, 1만 이상 247 / 1,824병종. `upgrade_cost` 최대 8,000, `wage` 최대 900(이 둘은 지금 자료에서는 안 잘림). 시험: 상자 상한이 9,999를 넘으면 실패하는 단정을 `test_core.py`의 `vm.boxes` 검사(`:2550` 부근)에 더한다 | 세 칸을 넓은 글자 상자로(`docs/TROUBLESHOOTING.md` 8절의 조치와 같게) 받거나 상한을 9,999로 낮춘다(자료의 15,000 때문에 뒤쪽은 승급 경험치에는 못 씀) |
| PCTF2-C01 | 중 | C1 | L02 | `swap()`이 스택을 지우고 바꾼 병종으로 다시 넣은 뒤, 스택 수가 그대로일 때(새 스택)만 경험치와 승급 가능 수를 되돌린다. 같은 병종 스택이 이미 있어 합쳐지면(스택 수 감소) 옮긴 스택의 두 값을 버린다. 교환 창에서는 (가) 쌍둥이 스택을 같은 원래 병종이 있는 주둔군·군대로 넘긴 뒤의 되돌림, (나) 상대의 Pool 스택을 쌍둥이 스택이 있는 본대로 가져온 뒤의 즉시 변환에서 이 갈래가 돈다 | `tools/pctf/pctf_scripts.py:1563~1577`(값을 읽고 `eq L(9) L(15)`일 때만 복원), `:1612~1619`(`sweep`), `tools/pctf/core_patch.py:198~203`(`instant`) | 직접 돌림(`vm_checks.py` 5·6): 상대 부대 `[[Pool+20, 2, 0, 1, 70], [쌍둥이+20, 3, 1, 2, 50]]`에서 `LEAF_VIEW = 2`로 `pctf_leaf_off 0` → `[[1230, 5, 1, 1, 70]]`(넘어간 스택의 승급 가능 2·경험치 50 없음). 합쳐지지 않으면 `[[1230, 3, 1, 2, 50]]`로 남는다. 본대 `[[쌍둥이+20, 6, 0, 1, 900], [Pool+20, 4, 0, 3, 400]]`에 `pctf_leaf_on 0` → `[[6020, 10, 0, 1, 900]]` | 합쳐진 갈래에서 합쳐진 스택을 찾아 `party_add_xp_to_stack`과 승급 가능 수 더하기. 엔진이 넘긴 스택에 경험치를 얼마나 남기는지는 6절 |
| PCTF2-C02 | 중 | C1·C4 | L10 | `pctf_x_new`가 자리 0~29를 돌며 '목록 파일에 `f<자리>` 키가 없는 첫 자리'를 빈 자리로 쓴다. 그 자리의 파일이 있는지는 보지 않는다(목록에 없는 파일을 올리는 `pctf_x_legacy`는 자리 0만 본다). 목록 파일이 없거나 항목이 빠진 폴더(공용 파일만 복사, PCTF2-C11의 준비본)에서는 있던 파일이 알림 없이 덮인다 | `tools/pctf/pctf_scripts.py:1373~1381`, `:1384`(`pctf_x_export`), `:1400~1407`(`legacy`는 자리 0) | 직접 돌림(`vm_checks.py` 8): 파일 `pctfshared1`만 있고 목록이 빈 상태에서 새 이름 저장 두 번 → 자리 0, 1에 저장되고 자리 1 파일의 표식 키가 없어짐 | 빈 자리를 정할 때 그 자리 파일을 열어 `magic`이 있으면 건너뛰고 목록에 올린다(자리 0의 `legacy`를 전 자리로) |
| PCTF2-C03 | 중 | C1 | L10 | 새 이름 저장에서 넣은 이름이 목록의 이름과 같으면 그 자리 파일에 바로 덮어쓴다. 확인 상태가 없고 알림은 `[이름] 파일에 저장했습니다`뿐이다. 미리 만든 군단 이름(`용 기사단 군단` 등)을 넣으면 그 군단 파일이 지금 세이브의 내용으로 바뀐다. 주석에 적힌 의도된 동작이나 같은 화면의 불러오기·지우기는 확인을 거친다(`docs/final2/work/UX_FLOWS.md` PCTF 흐름) | `tools/pctf/pctf_scripts.py:1366`(주석), `:1376`(`str_equals`), `:1381~1386`, `tools/pctf/pctf_screens.py:2055~2063` | 직접 돌림(`vm_checks.py` 8): 같은 이름으로 두 번 `pctf_x_new` → 둘 다 자리 0, 알림 없음(알림은 화면 이벤트의 `x_saved`) | 같은 이름이 있으면 덮어쓰기 확인 상태(`UI_SET_MODE`)를 거친다 |
| PCTF2-C04 | 중 | C1·C6 | L14 | 자동 동기화가 켜진 세이브(기본값)는 게임 저장과 PCTF 메인의 `야영으로` 때 대상 파일에 쓰는데 어느 쪽도 알림이 없다. `pctf_x_export`가 데이터 오류·편집 중이라 쓰지 않았을 때(`reg0 = 0`)도 두 호출 자리는 결과를 보지 않아 알림이 없다. 꺼 둔 세이브는 두 자리 모두 쓰지 않는다(코드·해석기·기준 빌드 txt에서 확인) | `tools/pctf/core_patch.py:286~288`, `tools/pctf/pctf_screens.py:462~465`, `tools/pctf/pctf_scripts.py:1256~1289`(`export`의 조건) | 직접 돌림(`vm_checks.py` 7): `X_OFF = 1`이면 쓴 파일 `[]`, `X_OFF = 0`이면 `['pctfindex', 'pctfshared']`, 두 경우 모두 알림 `[]`. `txt_checks.py`: 기준 빌드 `wse_game_saved`는 연산 6개로 `X_OFF`(14351)·`X_FILE`(14352)을 읽고 `pctf_x_export`만 부른다 | `야영으로`에서는 `[이름] 파일에 저장했습니다`/`저장하지 않았습니다` 한 줄. 저장 콜백은 실패 때만 알림 |
| PCTF2-C05 | 하 | C1 | L16 | `레벨 올리기`를 숫자를 넣지 않고 누르면 목표 칸에 '지금 실제 레벨'을 쓴다. 불러온 목표(예 54)보다 실제 레벨이 높은(예 62) 자리에서는 목표가 62로 바뀌고, 동기화가 켜져 있으면 공용 파일에도 62로 나간다(다른 세이브가 불러오면 62까지 올라가고 내릴 수 없다) | `tools/pctf/pctf_screens.py:325~333`(`L(9)` 기본값이 `store_character_level`) | `vm_checks.py` 3: 목표 54·실제 62에서 `pctf_lv_apply`는 레벨 62·목표 칸 54 그대로(이 스크립트는 맞다). 화면 이벤트 53을 입력 없이 돌려 목표 칸이 62가 되는지 단정하면 드러난다(이 단정은 돌리지 않음, 코드로 판정) | 입력이 없으면 목표 칸을 바꾸지 않고 `pctf_lv_apply`만 부른다 |
| PCTF2-C06 | 중 | C9·T | L11·L13 | `compile_spec`이 Root 없는 트리에서 `명세 오류: … Root 없음` 안내 대신 `KeyError('_keys')`로 죽는다. 208~210행이 오류를 모으고 `continue`해 `tr['_keys']`를 두지 않는데 221행이 그 키를 읽는다. 시험 `순환(Root가 없어지는 연결) 거부`는 앞의 `run(SPEC)`이 `SPEC`에 남긴 `_keys`가 `copy.deepcopy`로 따라와서 통과한다 | `tools/pctf/tree_cfg.py:208~212`, `:221`, `tools/pctf/test_tree_cfg.py:40`, `:58~64` | 직접 돌림(`tree_checks.py` A·B): 파일에서 갓 읽은 `orders/dragon.json`의 `root`를 빼고 고리를 만들면 `KeyError('_keys')`. `compile_spec`을 한 번 부른 명세에는 `_keys`가 생김(입력을 바꿈) | `continue` 전에 `tr['_keys'] = keys`를 두거나 `_keys`를 명세 밖 지역 목록에 둔다. 시험은 `json.load`로 새로 읽은 명세로 |
| PCTF2-C07 | 중 | C9 | L11 | `compile`·`install`의 요구치 경고(`check_requirements`)는 명세의 병종을 그대로 `audit_node`에 넘긴다. `audit_node`는 `@` 뒤 글자를 `IMOD_REQ`(영문 접두사 이름 키)에서 찾으므로 명세 표기 `@최고`·`@티어`·한국어 접두사·`{'item', 'imod'}` 꼴은 가산 0이 된다. 같은 병종을 `tree_audit.py`(컴파일 → 추출 뒤 검사)는 잡는다. 생성기 명세는 모두 `@최고`·`@티어` 꼴이라 컴파일 경고는 접두사 가산을 한 번도 보지 않는다 | `tools/pctf/tree_cfg.py:402~413`, `tools/pctf/tree_audit.py:45`, `:77~80`, `:59~67`(`load_trees`만 컴파일 → 추출) | 직접 돌림(`tree_checks.py` C): `고룡 근위대`의 `무기4` `itm_Net_anger_Hercules@최고`(실제 `masterwork`, 기본 요구 35 + 4)에서 힘을 35로 두면 컴파일 경고의 C6 `[]`, `tree_audit` 쪽 `['정화의 분노 미늘창 요구 힘 39 > 35']` | `check_requirements`도 컴파일 → 추출한 병종으로 검사한다(`load_trees`와 같은 길) |
| PCTF2-C08 | 하 | C9 | L11·L13 | 명세의 모르는 키·값이 안내문 없는 예외로 끝난다: 모르는 `type`, 능력치 이름, 장비 칸 이름은 `KeyError`, 숫자가 아닌 `wage`는 `ValueError`, 없는 트리 이름의 `active_tree`는 `StopIteration`, 트리 `name` 빠짐은 `KeyError` | `tools/pctf/tree_cfg.py:237`, `:257`, `:242`, `:262`, `:217`, `:288` | 직접 돌림(`tree_checks.py` A): `KeyError('용기병')`, `KeyError('마법')`, `KeyError('망토')`, `ValueError(… 'abc')`, `StopIteration()`, `KeyError('name')` | 키를 `errs`에 모아 `명세 오류`로 낸다 |
| PCTF2-C09 | 중 | C9·D | L11·L12 | 능력치 값의 범위를 검사하지 않는다. `stats`의 힘 99999·-5, 숙련 100000, 스킬 99가 `compile_spec`과 `check_shared`(게임 규칙 검사)를 모두 통과한다. 게임의 불러오기는 파일 값을 `troop_set_attribute`·`troop_set_proficiency`·`troop_set_skill`에 그대로 넣는다(게임 편집 화면은 범위를 둔다). 같은 종류: `active_tree` 99, `class: true`(정수로 받아 병과 1), `level` 62.9(62로 버림), `compile`의 `file.slot` 99. `tools/pctf/trees/README.md`는 숙련 0~999, 스킬 0~15, 자리 1~29라고 적는다 | `tools/pctf/tree_cfg.py:256~257`, `:266~272`, `:262`·`:265`, `:215~218`, `:306~345`(`check_shared`), `tools/pctf/pctf_scripts.py:1307~1314`, `tools/pctf/pctf_screens.py:1367` | 직접 돌림(`tree_checks.py` A): 위 값마다 `compile 통과, check_shared 오류 0건`. `level 64`·`upgrade_xp 1000001`은 `명세 오류`로 거부된다(이 둘은 맞다) | `STAT_ALL`의 종류별 상한(속성·숙련 999, 스킬 15)과 `active_tree` 1~트리 수, `class`의 `bool` 제외를 `compile_spec`에서 검사 |
| PCTF2-C10 | 하 | C9 | L13 | `compile`·`install`이 검사 전에 출력 파일을 쓴다. 검사에 실패한 명세도 `build/pctf_tree/pctfshared<자리>.json`을 남긴다. 자리 범위(1~29)는 `install`만 보고 `compile`은 보지 않는다(자리 99면 게임이 목록에 올리지 않는 `pctfshared99.json`) | `tools/pctf/tree_cfg.py:598`(쓰기)과 `:608~609`(실패), `:592~593` | 코드로 판정(이 명령은 파일을 쓰므로 돌리지 않음) | 검사를 메모리의 `d`로 먼저 하고 통과하면 쓴다. 자리 검사를 두 명령 공통으로 |
| PCTF2-C11 | 중 | C9 | L13 | `install`이 기존 목록을 고정 경로 `WSE_DIR`(`%USERPROFILE%\OneDrive\문서\…`)에서 읽고, 그 파일이 없으면 알림 없이 빈 목록에서 시작한다. 문서 폴더가 다른 자리인 환경에서는 준비본 `pctfindex.json`에 이번 자리만 들어가고, 그것을 WSE 폴더에 복사하면 있던 파일(자리 0~9)이 게임 목록에서 빠진다. 그 뒤 새 이름 저장은 PCTF2-C02대로 그 파일을 덮는다. 같은 자리에 게임에서 저장한 파일이 있는지도 보지 않고 이름과 파일을 덮는다 | `tools/pctf/tree_cfg.py:29`, `:612~615`, `:616~623` | 코드로 판정(돌리지 않음). 지금 준비본은 `f0~f4`와 `f10~f27`이 있어 이 PC에서는 목록을 읽었다(`tree_checks.py` G) | 목록을 못 찾으면 멈추거나 경고하고, 덮는 자리의 기존 이름이 다르면 알린다. `WSE_DIR`을 인수로 |
| PCTF2-C12 | 하 | C9 | L11 | `tree_audit.py`가 게임에서 만든 공용 파일을 받으면 죽을 수 있다. `extract`는 장비를 정한 병종에만 `equip`을, 이름을 편집한 병종에만 `name`을 두는데 `audit_node`는 `nd['equip']`, `main`은 `nd['name']`을 바로 읽는다 | `tools/pctf/tree_audit.py:74`, `:155`·`:157`, `tools/pctf/tree_cfg.py:486~487`(이름), `:490~497`(장비) | 직접 돌림(`tree_checks.py` D): 장비를 뺀 병종을 컴파일 → 추출하면 `'equip'` 키 없음, `audit_node` → `KeyError('equip')` | `nd.get('equip', {})`, `nd.get('name', nd['key'])` |
| PCTF2-C13 | 하 | C9 | L06 | 생성기 `fit()`은 접두사를 떼어 낸 기본 요구치로만 힘·승마·강궁·방패를 맞춘다(`IMOD_REQ` 가산 없음). 지금 출력은 가산을 넣어도 모자란 병종이 없다(아래 실행). 장비나 접두사를 바꾸면 생성기는 통과하고 `tree_audit`·시험에서만 걸린다 | `tools/pctf/trees/build_phoenix12.py:318~328`(`gear`, `:322`의 `v.partition('@')[0]`), `:367~372` | 직접 돌림(`tree_checks.py` F·I): `phoenix12.json`과 기사단 18개를 컴파일 → 추출해 검사하면 C10만(불사조 26, 기사단 합 468 = 26 x 18). 힘 − 실제 요구의 최솟값 0(`진홍의 기병`, `게이볼그` 30) | `fit()`이 컴파일한 접두사의 가산을 더해 맞춘다 |
| PCTF2-C14 | 하 | C4 | L09 | 미리 만든 군단 명세는 총사대 12병종 밖의 84병종에 `화기` 숙련 줄이 없다. 파일에 키 `f<Pool>`이 없으면 게임은 그 세이브의 지금 값을 둔다. 그 Pool 자리를 화기 병종으로 쓰던 세이브에 군단을 불러오면 화기 숙련만 옛 값이 남는다(나머지 19줄은 모두 있음). `tree_audit`은 빠진 줄을 0으로 본다 | `tools/pctf/pctf_scripts.py:1312~1314`, `tools/pctf/tree_cfg.py:188`(주석), `tools/pctf/trees/README.md`(`stats` 줄), `tools/pctf/tree_audit.py:90~92`(`s.get(..., 0)`) | 직접 돌림(`tree_checks.py` H): `phoenix12`·`dragon`·`lion`·`immortal` 모두 `빠진 행 {'화기': 84}` | 생성기가 모든 병종에 `화기`를 쓴다(화기 병종 밖은 0 또는 기준 값) |
| PCTF2-C15 | 하 | C9 | L09 | `build_orders.py`의 방패 바꾸기는 그 기사단·문화권에서 후보를 못 찾으면(`pick_like`가 `None`) 불사조 방패를 그대로 두고 보고(`rep`)에도 남기지 않는다. 기병창은 `itm_long_cavalry_lance`로 조용히 바꾼다. 지금 18개 출력에는 불사조 아이템이 무기 칸에 없다 | `tools/pctf/trees/build_orders.py:312~315`, `:317~318` | 명세 18개의 무기 칸에서 `phoenix`가 든 아이템 수 0(직접 셈) | 못 찾은 것을 `rep`에 넣어 출력하고, 불사조 방패가 남으면 멈춘다 |
| PCTF2-T01 | 중 | T | L05 | 목표 레벨 63을 단정하는 시험이 없다. 시험 표는 62까지이고(`XP_AT_LEVEL`), 모듈 단정도 레벨 1~61만 본다. 63까지는 한도 80,000번에 1.2만 번쯤 남는다 | `tools/pctf/test_core.py:2581~2598`, `tools/pctf/pctf_const.py:83~88`, `:92`, `:96` | 직접 돌림(`vm_checks.py` 1·2, 63의 누적 2,050,460,000을 더한 표): 시작 (1, 0) → 63, 68,396번. (62, 0)·(61, 0) → 68,349번. (62, 644,046,000) → 46,881번. 간격은 줄지 않고 `XP_STEP[62]` 30,000 < 62 → 63 간격 1,406,414,000. 지금은 통과하는 단정이다 | 이 네 조합을 `test_core.py`에 넣는다(해석기로 5초씩) |
| PCTF2-T02 | 중 | T | L02 | 훑기 시험의 상대 부대에는 같은 원래 병종 스택이 없다(합쳐지는 경우 없음). 본대의 합침 시험은 들어오는 스택의 경험치가 0이라 남는 스택의 900만 본다. PCTF2-C01을 넣어도 통과한다 | `tools/pctf/test_core.py:2503~2518`, `:2498~2502` | PCTF2-C01의 두 실행을 단정으로 옮기면 지금 코드에서 실패한다 | 상대 부대에 원래 병종 스택이 있는 경우, 들어오는 스택에 경험치·승급 가능 수가 있는 경우를 더한다 |
| PCTF2-T03 | 중 | T | L01·L14 | `core_patch.py`가 원본 콜백에 넣는 연산을 해석기로 돌리지 않는다. `wse_window_opened`는 토큰(스크립트 번호의 수, `eq <모드>` 넷)만 보고, `wse_game_saved`는 시험에 이름이 없다. `야영으로`는 메뉴로 가는 것만 단정하고 파일을 썼는지·동기화 끔에서 안 썼는지는 보지 않는다. 동기화 시험은 화면 버튼과 `pctf_x_export` 직접 호출뿐이다 | `tools/pctf/test_core.py:2281~2287`, `:1588`, `:2171~2208`, `tools/pctf/core_patch.py:286~288` | `vm_checks.py` 7의 두 실행을 단정으로(지금은 통과). `on_saved`에서 `X_OFF` 조건을 지워도 지금 시험은 통과한다 | `core_patch`의 `win_ops`·`on_saved`를 해석기 블록으로 돌리는 시험(창 번호·모드 0~7, `X_OFF` 0·1) |
| PCTF2-T04 | 하 | T | L16 | 이미 목표보다 높은 레벨에서 시작하는 경우(레벨이 그대로, 경험치 호출 0)와 목표 0인 자리의 단정이 없다 | `tools/pctf/test_core.py:2593`(목표를 넘지 않음 5조합은 모두 목표 아래에서 시작) | 직접 돌림(`vm_checks.py` 3·4): 목표 54·실제 62 → 62, 호출 0. 목표 0·실제 40 → 40, 호출 0(지금은 통과) | 두 단정과 PCTF2-C05의 화면 이벤트 단정을 더한다 |
| PCTF2-T05 | 중 | T | L13 | `tree_cfg.py`의 `main`(`compile`·`install`·`check`·`extract` 명령)을 부르는 시험이 없다. 자리 1~29 거부, 한 번에 넣은 명세의 자리 겹침, 목록 합치기, 쓰기 실패 때 준비 폴더 안내가 모두 시험 밖이다(PCTF2-C10·C11이 여기 있다) | `tools/pctf/tree_cfg.py:584~627`, `tools/pctf/test_tree_cfg.py`(전체 210행에 `main` 호출 없음) | `OUT_DIR`·`WSE_DIR`을 임시 폴더로 바꿔 `main`을 부르는 시험이면 자리 0·30 거부와 목록 합치기를 단정할 수 있다 | 두 경로를 인수나 모듈 변수로 바꿀 수 있게 하고 임시 폴더 시험을 더한다 |
| PCTF2-T06 | 하 | T | L06·L07 | `phoenix12.json`은 `생성기 출력 = 파일`과 감사 지적 수를 직접 단정하지 않는다(기사단 18개만 단정하고 불사조는 견줄 기준으로만 쓴다). 총사대의 병과 6·모집비 1,113·승급 경험치 값도 직접 단정이 없다 | `tools/pctf/test_tree_cfg.py:121~127`, `:166`, `:179~183` | 직접 돌림(`tree_checks.py` E·F): 지금은 `phoenix12.json == 생성기 출력: True`, 검사 지적은 C10 26병종뿐 | `build_phoenix12.make_spec(build(gunners=True), …)`과 파일 비교, C10 밖 지적 0 단정 |
| PCTF2-T07 | 하 | T·C9 | L06·L09·L11 | `test_tree_cfg.py`와 두 생성기는 설치된 게임 모듈을 고정 경로로 읽는다(`tree_cfg.MODULE`, 생성기는 불러올 때 `TC.Module()`). 기준 빌드를 입력으로 줄 수 없고, 설치본이 바뀌면 같은 코드의 시험 결과와 생성기 출력이 바뀐다. 생성기 자체는 후보를 정렬해 돌고 동률을 `<`로 가려 같은 모듈이면 같은 출력이다 | `tools/pctf/tree_cfg.py:28`, `:44`, `tools/pctf/trees/build_phoenix12.py:285`(`M = TC.Module()`), `tools/pctf/trees/build_orders.py:22`(`M = P.M`) | 직접 돌림(`tree_checks.py` E, `PYTHONHASHSEED=7`): 기사단 18 / 18, 불사조 모두 파일과 같음. 준비 폴더 18개도 명세를 컴파일한 것과 같음(G) | 모듈 폴더를 인수·환경 변수로 받는다(기본값은 지금 경로) |
| PCTF2-D01 | 중 | D(C3) | L10 | `HANDOFF.md` 220행 'PCTF 16350(`E_FROM`)까지(빈 슬롯은 16351부터)'가 코드와 다르다. `X_MAP`이 16360~16389를 쓴다(2026-12-10). 빈 자리는 16351~16359와 16390부터다. 같은 문장: `docs/pctf-unsupported-features-plan.md` 29행('16351~'에 새 데이터를 둔다), `docs/final/11_fix/FIX_NOTE_9.md` 67행(그때 기록) | `HANDOFF.md:220`, `docs/pctf-unsupported-features-plan.md:29`, `tools/pctf/pctf_const.py:200`(`X_MAP = 16360`), `:197`(`X_FILES = 30`), `:666`(`check_slot_ranges`의 `x_map`) | `txt_checks.py`: `X_MAP 16360 X_FILES 30 E_FROM 16350`, `check_slot_ranges() 통과`. 문서대로 16360에 새 구역을 두면 빌드가 `check_slot_ranges`에서 멈춘다(등록했을 때만) | 두 문서를 '16389(`X_MAP` 끝)까지, 빈 자리 16351~16359·16390~'로 |
| PCTF2-D02 | 하 | D | L01·L02 | 교환 창 수정 커밋을 여섯 문서가 `39c29cd`로 적는다. 그 커밋은 이 저장소의 어느 브랜치·태그에도 들어 있지 않다. `develop`·`main`에 있는 것은 `1c5c26d`다(제목·시각·트리 `02b17ac`가 같고 부모만 다름) | `HANDOFF.md:200`, `docs/FEATURES.md:217`, `docs/TROUBLESHOOTING.md:199`, `games/mount-blade-warband.md:188`, `docs/final/README.md:86`, `docs/final/11_fix/FIX_NOTE_9.md:79` | 직접 돌림: `git cat-file -t` 둘 다 `commit`. `git branch -a --contains 39c29cd`와 `git tag --contains 39c29cd`는 빈 출력, `1c5c26d`는 `develop`·`main`·`docs/final2-review`·`origin/develop`. `git diff --stat 39c29cd 1c5c26d` 빈 출력 | 살아 있는 문서 넷(`HANDOFF`·`FEATURES`·`TROUBLESHOOTING`·`games`)을 `1c5c26d`로 |
| PCTF2-D03 | 하 | D | L15 | 숫자 칸 잘림(PCTF2-U01)이 `HANDOFF.md` 163행에만 '남은 것'으로 있다. `docs/TROUBLESHOOTING.md` 9-1절(195~214행)과 '풀리지 않은 것'(452행부터), `docs/FEATURES.md` 13절의 PCTF 줄(217~220행)에는 없다 | `HANDOFF.md:163`, `docs/TROUBLESHOOTING.md:195~214`, `:452~`, `docs/FEATURES.md:217~220` | 세 곳을 `잘라`·`5자리`·`2000`으로 검색해 `HANDOFF.md:163`만 나옴 | 고치기 전이면 두 문서에 한 줄씩, 고치면 9-1절에 증상·원인·조치 |
| PCTF2-X01 | 하 | 정리 | L13 | `install`이 준비 폴더 `build/pctf_tree/install`을 비우지 않고 더하기만 한다. 전에 준비한 다른 자리 파일이 남아 통째로 복사하면 게임에서 저장한 파일을 옛것으로 덮는다(2026-12-10에 `pctfshared4.json`으로 겪어 손으로 옮김). 지금 준비본 목록에는 파일이 없는 `f0~f4`도 들어 있다(기존 목록을 합친 것) | `tools/pctf/tree_cfg.py:616~619`, `docs/TROUBLESHOOTING.md:213`, `HANDOFF.md:100` | `tree_checks.py` G: 준비 폴더 19개 파일, 목록 키 23개 | 준비 전에 이번 자리가 아닌 `pctfshared*.json`을 지우거나 이번에 쓴 파일 목록을 출력한다 |

## 3. 원장 줄 대조

| 원장 줄 | 코드를 끝까지 읽었는가 | 시험이 이 줄을 단정하는가 | 지적 ID |
| --- | --- | --- | --- |
| PCTF2-L01 | 예(`core_patch.py:269~280`, 기준 빌드 `wse_window_opened` 연산 31개·`pctf_leaf_on` 호출 4개) | 일부: 토큰 구조만(`test_core.py:2281~2287`). 콜백을 돌리지 않음 | PCTF2-T03 |
| PCTF2-L02 | 예(`pctf_scripts.py:1536~1580`, `:1612~1619`, `core_patch.py:198~203`) | 일부: 합쳐지는 경우가 빠짐 | PCTF2-C01, PCTF2-T02 |
| PCTF2-L03 | 예(여는 곳 `omcs_army.py:304`, `oso_scripts.py:726`, `oso_patch.py:313`·`:329`와 닫힌 뒤 도는 `omcs_xc_close`·`oso_op_close`) | 아니오(경로별 시험 없음) | 없음(4절) |
| PCTF2-L04 | 예(`pctf_const.py:83~96`, `pctf_scripts.py:1467~1497`) | 예(`test_core.py:2581~2598`: 62 도달 6조합, 넘지 않음 5조합) | 없음 |
| PCTF2-L05 | 예 | 아니오 | PCTF2-T01 |
| PCTF2-L06 | 예(`build_phoenix12.py:318~374`) | 일부: 불사조 명세 자체의 재현·지적 수 단정 없음 | PCTF2-C13, PCTF2-T06 |
| PCTF2-L07 | 예(`GUNNERS`·`GUN_COST`·`build_gunners`) | 일부: 값의 직접 단정 없음(기사단 대조로 간접) | PCTF2-T06 |
| PCTF2-L08 | 해당 코드는 L06·L07과 같음 | 아니오(전투) | 없음(4절) |
| PCTF2-L09 | 예(`build_orders.py` 전체) | 예(`test_tree_cfg.py:166`·`:168`·`:174`·`:182`·`:207`) | PCTF2-C14, PCTF2-C15, PCTF2-T07 |
| PCTF2-L10 | 예(`pctf_const.py:197~200`·`:666`, `pctf_scripts.py:1366~1388`, `pctf_screens.py:1951~1983`·`:2055~2063`) | 일부: 가득 참은 예(`test_core.py:2215~2220`). 목록에 없는 파일·같은 이름 덮기는 없음 | PCTF2-C02, PCTF2-C03, PCTF2-D01 |
| PCTF2-L11 | 예(`tree_audit.py` 전체, `tree_cfg.py:402~413`) | 일부: 명세 표기 그대로의 접두사 가산, 장비 없는 병종이 빠짐 | PCTF2-C06, PCTF2-C07, PCTF2-C08, PCTF2-C12 |
| PCTF2-L12 | 예(`tree_cfg.py:266~272`, `:505~506`) | 예(궁수·6·8 받음, 9·-1 거부). `true`는 받음 | PCTF2-C09 |
| PCTF2-L13 | 예(`tree_cfg.py:584~627`) | 아니오 | PCTF2-C10, PCTF2-C11, PCTF2-T05, PCTF2-X01 |
| PCTF2-L14 | 예(`core_patch.py:283~289`, `pctf_screens.py:462~465`·`:2028~2032`, `pctf_scripts.py:1256~1289`) | 일부: 화면 버튼의 `X_OFF`·`X_FILE`과 알림만. 저장 콜백·`야영으로`의 쓰기는 없음 | PCTF2-C04, PCTF2-T03 |
| PCTF2-L15 | 예(`pctf_screens.py:194~221`, `:316~321`) | 아니오(해석기는 표시 자릿수를 모른다. 상자 상한은 레벨 칸만 단정 `test_core.py:2550`) | PCTF2-U01, PCTF2-D03 |
| PCTF2-L16 | 예(`pctf_scripts.py:1474~1497`, `pctf_screens.py:324~334`) | 아니오 | PCTF2-C05, PCTF2-T04 |

## 4. 게임에서 봐야 판정되는 것

| 원장 줄 | 볼 것 | 까닭(코드로 판정할 수 없는 이유) | 이미 있는 시나리오 번호 또는 '새로 필요' |
| --- | --- | --- | --- |
| PCTF2-L01 | 교환 창에서 승급 대상 하나인 병종의 버튼 수 | 버튼은 엔진이 `troops.txt`의 대상 수로 그린다 | PCTF2-G01 |
| PCTF2-L02 | 넘긴 쌍둥이가 주둔군의 같은 병종 스택과 합쳐진 뒤 경험치·승급 가능 수(PCTF2-C01의 실제 손실 크기) | 엔진이 부대 사이로 옮긴 스택에 경험치를 얼마나 남기는지 코드에 없다 | PCTF2-G02(주둔군에 같은 원래 병종이 있는 상태로) |
| PCTF2-L03 | OMCS 병력 넘기기 창의 버튼 수와 닫힌 뒤 군대 부대 | `change_screen_exchange_members 0 <군대>`가 어느 창 모드로 오는지는 엔진. 닫힌 뒤 `omcs_xc_close`는 군대 부대의 병종을 번호 그대로(쌍둥이면 쌍둥이로) 레벨순으로 본대에 돌려보낸다(`omcs_army.py:306~312`) | PCTF2-G03 |
| PCTF2-L03 | 순찰대 인원 선택 창 | 이 창은 `set_main_party`로 임시 부대를 본대로 삼는데(`oso_scripts.py:726`) PCTF의 쌍둥이 켜기·즉시 변환은 상수 `p_main_party`에만 건다(`core_patch.py:201~202`, `:269~279`). 화면에 보이는 두 임시 부대는 원래 Pool 병종 그대로다. 임시 부대의 스택에 승급 버튼이 뜨는지는 엔진(스택은 `party_add_members`로 새로 만든 것) | PCTF2-G04 |
| PCTF2-L03 | 상대에서 가져온 Pool 스택의 버튼 수 | 가져온 직후는 원래 병종이고 다음 비용·주급 콜백에서 쌍둥이로 바뀐다. 콜백이 언제 불리는지는 엔진 | PCTF2-G05 |
| PCTF2-L03 | 임무 장면 안에서 연 부대 창 | 지도 프레임이 없는 동안의 되돌림은 다음 창 열림뿐 | PCTF2-G06 |
| PCTF2-L03 | 교환 창을 닫고 지도로 나가지 않은 채 요새 메뉴에서 순찰대 출동·주둔군 화면·전투로 이어갈 때 | 되돌림은 다음 부대 창 열림과 간격 0 단순 트리거에서만 돈다. 메뉴가 떠 있는 동안 그 트리거가 도는지는 엔진. 돌지 않으면 그 사이 주둔군·본대에 쌍둥이 병종 번호가 남고, 번호로 세는 코드(예 `oso_op_pick`의 `oso_healthy <주둔군> <병종>`, `oso_scripts.py:680~684`)는 그 병종을 0명으로 본다. OSO·OMCS 가운데 쌍둥이를 원래 병종으로 읽는 곳은 `oso_eximp.py:211~215`뿐이다 | 새로 필요 |
| PCTF2-L04 | 군단 파일을 불러온 뒤 레벨 62·58·54 | 엔진 `add_xp_to_troop`의 실제 반복 | PCTF2-G07 |
| PCTF2-L05 | 목표 63 적용에 걸리는 시간과 결과 | 해석기로는 68,396번 안에 63. 게임에서 그 반복이 멈춤 없이 끝나는지는 엔진 | PCTF2-G08 |
| PCTF2-L16 | 이미 높은 자리에 낮은 목표 파일 불러오기, 입력 없이 `레벨 올리기` | 세이브 상태에 기댄다(PCTF2-C05는 코드로 판정) | PCTF2-G09 |
| PCTF2-L15 | 잘려 보이는 칸을 눌러 고칠 때 저장되는 값, 1만·10만을 넣을 때 | 상자 안 편집 값이 어떻게 이벤트로 오는지는 엔진 | PCTF2-G14, PCTF2-G15 |
| PCTF2-L10 | 자리 30개 가득, 옛 세이브(자리 표가 옛 칸에 있던 때)의 목록 | 화면 표시 | PCTF2-G16, PCTF2-G17 |
| PCTF2-L14 | 동기화 켬·끔에서 저장·`야영으로` 뒤 파일 해시, 새 게임의 자동 불러오기 | 실제 파일 쓰기는 WSE2 | PCTF2-G13, PCTF2-G18, PCTF2-G20 |
| PCTF2-L13 | 준비본과 WSE 폴더 파일의 일치 | 이번에 읽기만으로 견줌: 19개 모두 크기·JSON 내용이 같다(수정 시각 2026-12-10 11:36). 게임 목록 수는 화면에서 | PCTF2-G19 |
| PCTF2-L07·L08·L09·L12 | 나머지 17개 군단 불러오기, 모집·승급·전투, 병과 6 배정, V1~V4 | 전투·엔진 | PCTF2-G10, PCTF2-G11, PCTF2-G12 |

## 5. G1a 결함 후보의 판정

| 후보(G1A_OPEN의 문장을 줄여서) | 판정 | 근거 |
| --- | --- | --- |
| 승급 경험치 숫자 상자가 5자리 값을 잘라 보인다 | 확정 → PCTF2-U01 | `pctf_screens.py:210`, `pctf_const.py:99`. 저장은 온전(`:320~321`) |
| 승급 비용(최대 100,000)·주급(최대 10,000)도 같은 상자 | 확정 → PCTF2-U01 | `pctf_screens.py:200`·`:205`, `pctf_const.py:77`. 주급은 정확히 10,000일 때만 다섯 자리. 지금 군단 자료는 비용 8,000·주급 900이 최대 |
| `docs/TROUBLESHOOTING.md` 9-1절에 이 행이 없다 | 확정 → PCTF2-D03 | 9-1절 195~214행과 '풀리지 않은 것'에 없음. `HANDOFF.md:163`에만 |
| `HANDOFF.md` 220행 'PCTF 16350까지' 대 `X_MAP = 16360` | 확정 → PCTF2-D01 | `pctf_const.py:200`, `:666` |
| 문서의 `39c29cd` 대 `develop`의 `1c5c26d` | 확정 → PCTF2-D02 | `39c29cd`는 커밋으로 남아 있으나 어느 브랜치·태그에도 없다. 트리는 같다 |
| 새 이름 저장이 같은 이름을 확인 없이 덮는다 | 확정 → PCTF2-C03 | `pctf_scripts.py:1376`·`:1381~1386`, `pctf_screens.py:2055~2063` |
| 저장·`야영으로`의 공용 파일 쓰기에 알림이 없다 | 확정 → PCTF2-C04 | `core_patch.py:286~288`, `pctf_screens.py:462~465`. 꺼 둔 세이브는 쓰지 않음(해석기·기준 빌드 txt) |

G1a '확인하지 못한 것' 가운데 이번에 확인한 것:

- 되돌림을 하는 트리거: 간격 0인 첫 단순 트리거의 맨 앞(`core_patch.py:443~451`, 기준 빌드에서 `pctf_leaf_off` → `LEAF_VIEW` 0 → `pctf_up_convert` 순)과 다음 `wse_window_opened`(`:271~272`).
- `pctf_leaf_on`은 승급 대상이 둘인 병종을 건드리지 않는다: 대상 0개면 `leaf`, 두 대상이 같으면 `one`, 그 밖은 `L(13) = -1`로 건너뜀(`pctf_scripts.py:1546~1552`).
- FIX_NOTE_9에 적힌 호출 자리의 지금 줄: `oso_patch.py:313`·`:329`(문서 297·313), `oso_scripts.py:726`(문서 727), `omcs_army.py:304`(같음).
- 준비 폴더와 WSE 폴더: 19개 파일의 내용이 같다. 자리 4(`pctfshared4.json`)는 준비 폴더에 없고 WSE 폴더에 있다.

## 6. 확인하지 못한 것

- 엔진이 교환 창에서 옮긴 스택에 경험치·승급 가능 수를 얼마나 남기는지. PCTF2-C01은 해석기의 값이고, 게임에서 실제로 잃는 양은 확인 불가.
- 메뉴가 떠 있는 동안 간격 0 단순 트리거가 도는지. 돌지 않을 때 그 사이에 병종 번호를 적어 두는 OSO·OMCS 코드(프리셋 저장, 군대 편성 기록 등)가 쌍둥이 번호를 남기는지는 그 코드를 다 읽지 않아 확인 불가(읽은 것은 `oso_op_pick`·`oso_op_close`·`omcs_xc_close`·`oso_eximp`의 해당 줄뿐).
- 게임 안 `pctf_validate`가 능력치 범위를 보는지는 읽지 않았다. PCTF2-C09는 도구의 `check_shared`가 통과시킨다는 것과 불러오기가 값을 그대로 넣는다는 것까지다. 범위 밖 값을 넣은 병종이 게임에서 어떻게 되는지 확인 불가.
- `tree_cfg.py`의 `compile`·`install` 명령과 두 생성기의 `main()`은 파일을 쓰므로 돌리지 않았다(PCTF2-C10·C11·X01은 코드로 판정). 생성기는 `make()`·`build()`만 불러 견줬다.
- 목표 63의 68,396번 `add_xp_to_troop`이 게임에서 걸리는 시간, 잘린 숫자 칸을 고칠 때 저장되는 값.
- OMCS 병력 넘기기·순찰대 인원 선택 창이 엔진에서 어느 모드 번호(1·6·7 가운데)로 열리는지.
- `39c29cd`가 원격 저장소에 남아 있는지는 보지 않았다(로컬 참조만 확인, `git fetch` 안 함).
- `pctf_ui.py`와 `pctf_screens.py`의 이번 줄 밖 부분은 구간에 변경이 없어 다시 읽지 않았다.
