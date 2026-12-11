# 수정 지시서 단위 파일 — PCTF2

- 대상: 병종 공방(커스텀 병종 트리). 생성기와 시험 `tools/pctf/`, 미리 만든 군단 `tools/pctf/trees/`.
- 항목 40건(`build\final2\g4\ITEMS_PCTF2.md`)을 모두 다뤘고, `FIX_COMMON.md` 8-6절 조정 5에 따라 2건(`PCTF2-N01`, 그 문서 쪽 `PCTF2-N01-D`)을 더했다. 검수 세션이 문서 항목 1건(`PCTF2-N02-D`)과 화면 항목 1건(`R2-WC24-P`: 기사단 요새 단위의 `R2-WC24`에서 넘어온 병종 공방 쪽 숙련 이름)을 더했다. 묶음별 항목 수는 코드 29, 화면 6, 문서 7(합쳐 쓴 것 2건: `V077` → `PCTF2-U01`, `V079` → `PCTF2-C03`. `O30`과 `R2-WC46`은 한 항목. `R2-WC02`에는 같은 꼴 갈래 전부를 합쳤다).
- 증거 명령은 모두 `py -I -X utf8 "E:/Toybox's/MBB Toybox/build/final2/g4/tmp_PCTF2/<이름>.py" < /dev/null`로 돌렸다(읽기만, 기준 빌드 `build\er2\module`). 아래에서는 스크립트 이름만 적는다: `ev_vm.py`(해석기), `ev_tree.py`(트리 도구), `ev_ws.py`·`ev_layout.py`(자리), `ev_qstr.py`·`ev_qstr2.py`(문구 레코드), `ev_more.py`(범위·화기), `ev_n01.py`(쌍둥이 레벨), `ev_redraw.py`(알림 뒤 다시 그리기), `ev_slot.py`·`ev_slot2.py`(빈 슬롯·지역 변수), `ev_x1.py`(시험을 끼울 자리의 상태, 콜백을 함수로 뗀 설계, 13개 화면의 상태 줄 자리), `ev_x2.py`(트리 도구 `main`의 지금 동작), `ev_x3.py`(기사단 18개의 방패·기병창 후보), `ev_x4.py`(합쳐지는 스택의 나머지 방향), `ev_x5.py`(숙련 이름의 폭), `ev_x7.py`(기병창 후보를 못 찾는 기사단), `ev_x6.py`·`ev_x8.py`(1절의 해석기 쪽 고침 `V078`·`PCTF2-N01`·`C05`·`C01`·`C02`·`C03`·`T03`·`C04`와 그 새 단정을 메모리에서 함께 넣어 `test_core.py` 전체가 통과함을 봄). 이 스크립트들은 증거일 뿐이고 작업자는 고치지 않는다.
- 줄 번호는 2026-12-12에 지금 파일을 다시 열어 적었다. 앞 차례 단위와 이 단위의 앞 항목이 같은 파일을 먼저 고치므로(0-2) 줄이 밀려 있을 수 있다. 번호가 맞지 않으면 적힌 코드 글·이름으로 찾는다.

**여러 항목에 걸친 규칙(먼저 읽을 것. 아래에서 0-1, 0-2, 0-3, 0-4로 가리킨다)**

**0-1. 새 문구 레코드를 만들지 않는다**

PCTF는 빌드 9단계이고 `tools/pctf/core_patch.py:154-162`가 `QSTR`(`tools/pctf/pctf_const.py:274-639`)을 `quick_strings.txt` 끝에 차례로 붙인다. 기준 빌드에서 PCTF 문구는 번호 3351~3899이고 그 뒤에 뒤 단계 문구 3,559개가 있다(`ev_qstr2.py`). `QSTR`에 키를 하나라도 더하면 뒤 단계 문구 번호가 모두 밀려 세이브 호환 규칙(`FIX_COMMON.md` 8-5절, `HANDOFF.md:218`)을 어긴다. 그래서 이 지시서은 **새 키를 더하지 않고, 어디서도 쓰지 않는 레코드의 내용만 바꿔 쓴다**(선례: `docs/oso/`의 OSO_10 6-4절). 기준 빌드 txt 어디에도 번호가 나오지 않고 코드에서도 이름으로 쓰지 않는 것을 확인한 레코드(`ev_qstr.py`·`ev_qstr2.py`)와 새 쓰임은 아래와 같다.

| 레코드(자리, 번호) | 지금 내용 | 새 내용 | 쓰는 항목(지시서) |
| --- | --- | --- | --- |
| `e_list`(`pctf_const.py:471`, 3712) | `{!}트리 노드` | `{!}병종 공방: 데이터 오류가 있어 공용 파일에 저장하지 않았습니다` | `PCTF2-C04`(1) |
| `ws_lv_hint`(`pctf_const.py:322`, 3404) | `{!}지금 {reg1}` | `{!}{reg1}` | `PCTF2-U01`(2) |
| `ws_reserve`(`pctf_const.py:308`, 3390) | `{!}예비 병종` | `{!}완료` | `R2-WC05`(2) |

- 세 줄 모두 키 이름과 순서는 그대로 두고 값만 바꾼다. 각 줄 끝에 `# 옛 이름 그대로 다시 씀(번호 유지): <새 쓰임>` 주석을 단다.
- 레코드 수와 끝이 그대로임을 지키는 단정(`len(C.QSTR) == 549`이고 `list(C.QSTR)[-1] == 'x_nosel'`)은 세 항목 가운데 첫 차례인 `PCTF2-C04`가 `test_core.py`에 더한다(그 항목의 통과 조건에 적었다). 뒤의 두 항목은 그 단정이 통과하는지만 본다.
- 남는 빈 레코드는 `u_mark`(3764)·`sample`(3355) 둘이다. 이 지시서은 쓰지 않는다.

**0-2. 같은 파일을 고치는 항목과 적용 순서**

지시서 1(이 문서의 1절) → 지시서 2(2절) → 지시서 3(3절) 순이고, 절 안에서는 적힌 차례대로다. 아래 표의 차례는 절 안의 항목 차례와 같다. 지시서 2의 칸에서 대괄호 안은 같은 지시서에서 이 단위보다 **먼저** 같은 파일을 고치는 다른 단위의 항목이다(외교 `V035`, 기사단 요새 `V082`). 2절 항목의 `지금`은 그것들이 적용된 뒤의 코드 기준이다.

| 파일 | 지시서 1(1절의 차례) | 지시서 2(2절의 차례) | 이 단위 뒤의 다른 단위 |
| --- | --- | --- | --- |
| `tools/pctf/pctf_const.py` | `V078`(`:81`) → `PCTF2-C03`(`:233`) → `PCTF2-C04`(`:471`) | [`V035`(알림 색 상수 한 줄) → `V082`(`:278`·`:449`·`:450`·`:551`·`:552`·`:607`·`:608`의 `켜짐`·`꺼짐`을 `켬`·`끔`으로)] → `PCTF2-U01`(`:322`) → `R2-WC02`(`:236` 아래 새 상수 한 줄, `:663` 예약표) → `R2-WC05`(`:308`) → `V086`(`:161`·`:460`) → `R2-WC24-P`(`:170` 아래 새 표, `:461`, `:538`) | 지시서 2: 야영 메뉴 `V057`(`:380` `s01_camp`의 값) |
| `tools/pctf/pctf_scripts.py` | `V078`(`:1493`) → `PCTF2-N01`(`:1533-1534`) → `PCTF2-C01`(`:1569-1577`) → `PCTF2-C02`(`:1368`·`:1400-1407`) → `PCTF2-C03`(`:1366-1388`) | [`V035`(`:542`·`:549`의 알림에 색 인자)] 이 단위는 없음 | 없음 |
| `tools/pctf/pctf_screens.py` | `PCTF2-C05`(`:324-335`) → `PCTF2-C03`(`:1919-1921`·`:2020-2063`) → `PCTF2-C04`(`:462-465`) | [`V035`(`:118`의 알림에 색 인자)] → `PCTF2-U01`(`:44`·`:193-213`·`:316-321`) → `R2-WC05`(`:1999`) | 지시서 2: `V057`(`:361`·`:465`의 인자 이름) |
| `tools/pctf/pctf_ui.py` | 없음 | [`V035`(`:19-27` `with_status`의 알림 반복에서 색 인자를 붙임)] → `O30`(`:31`) → `R2-WC02`(`:20-34`) | 없음 |
| `tools/pctf/core_patch.py` | `PCTF2-T03`(`:270-289`의 두 목록을 함수로) → `PCTF2-C04`(게임 저장 콜백) | [`V035`(메뉴 알림 `eq_default_done`·`eq_cancelled`·`reset_done`에 색 인자. 지시서 1 뒤에는 줄이 밀려 있어 알림 키로 찾는다)] → `PCTF2-U01`(`:46-65`의 `need`) | 지시서 2: `V057`(`:311-312`) |
| `tools/pctf/tree_cfg.py` | `PCTF2-T07` → `PCTF2-C06` → `PCTF2-C08` → `PCTF2-C09` → `PCTF2-C07` → `PCTF2-T05`(`main`의 선택 인수) → `PCTF2-C17` → `PCTF2-C10` → `PCTF2-C16` → `PCTF2-C11` → `PCTF2-C18` → `PCTF2-X01` → `PCTF2-D04` | `V086`(`:35`) | 없음(지시서 1에서 앞 차례인 통합 `BLD-T05`는 이 파일의 `MODULE` 기본값을 그대로 둔다) |
| `tools/pctf/tree_audit.py` | `PCTF2-C12` | 없음 | 없음 |
| `tools/pctf/trees/build_phoenix12.py` | `PCTF2-C13` → `PCTF2-C14` → `PCTF2-T06`(생성 함수 분리) | 없음 | 없음 |
| `tools/pctf/trees/build_orders.py` | `PCTF2-C15` | 없음 | 없음 |
| `tools/pctf/trees/README.md` | `PCTF2-T07`(명령 설명 한 줄) | `V086`(`:57`) | 지시서 3: `PCTF2-D05`(`:56`) |
| `tools/pctf/test_core.py` | `V078` → `PCTF2-T01` → `PCTF2-N01` → `PCTF2-C05` → `PCTF2-T04` → `PCTF2-C01` → `PCTF2-T02` → `PCTF2-C02` → `PCTF2-C03` → `PCTF2-T03` → `PCTF2-C04` | [`V035`(알림 색 단정)] → `PCTF2-U01` → `O30` → `R2-WC02` → `R2-WC05` → `V086` → `R2-WC24-P` | 지시서 2: `V057`(`t_words`의 `want`, `t_long_buttons`, `screen_tests`의 이름 `CAMP`) |
| `tools/pctf/test_tree_cfg.py` | [`BLD-T05`(`:3` 머리말, `:23` 모듈 폴더 인자)] → `PCTF2-T01` → `PCTF2-T07` → `PCTF2-C06` → `PCTF2-C08` → `PCTF2-C09` → `PCTF2-C07` → `PCTF2-T05` → `PCTF2-C17` → `PCTF2-C10` → `PCTF2-C16` → `PCTF2-C11` → `PCTF2-C18` → `PCTF2-X01` → `PCTF2-D04` → `PCTF2-C12` → `PCTF2-C13` → `PCTF2-C14` → `PCTF2-C15` → `PCTF2-T06` | `V086` | 없음 |

**0-3. 세이브·번호 공통**

이 지시서의 어떤 항목도 병종·스크립트·메뉴·전역 변수·트리거·화면 레코드를 더하거나 옮기지 않고, 기존 슬롯 번호도 옮기지 않는다. `SCRIPTS`(`pctf_const.py:259-273`)의 순서와 수, `QSTR`의 순서와 수, 화면 수는 그대로다. 새로 쓰는 상태 값은 기존 슬롯 `UI_SET_MODE`(9429)의 값 6 하나뿐이고(`PCTF2-C03`), 설정을 열 때마다 0으로 되돌리므로(`pctf_screens.py:456`) 옛 세이브에서 값 0 = 확인 없음이다. 새로 쓰는 슬롯은 데이터 병종의 `UI_STATUS_OV`(14341) 하나뿐이고(`R2-WC02`, 예약표의 빈 틈 14341~14349에 둠), 화면을 그릴 때마다 다시 적히는 겹침 번호라 옛 세이브의 값 0에는 뜻이 없다.

**0-4. 시험 명령, 앞 차례 단위가 남긴 상태, 하지 않는 것**

- 지시서 1에서 이 단위는 마지막 단위다. 앞 차례의 통합 단위 항목 `BLD-T05`가 `tools/pctf/test_tree_cfg.py`를 먼저 고친다: 모듈 폴더를 첫 인자로 꼭 받고(없으면 `사용:` 줄을 찍고 0이 아닌 코드로 끝난다), `:23`은 `m = T.Module(sys.argv[1])`이다. 전체 묶음 `tools/wbmerge/runall.sh`의 그 줄은 `test_tree_cfg.py "$B/module"`이다. `tree_cfg.py`의 `MODULE` 기본값(설치된 게임 폴더)은 그대로다. 아래 항목의 `지금`은 이 상태 위에서 적었다.
- 시험 명령(아래 항목에서 '`test_core.py` 통과', '`test_tree_cfg.py` 통과'는 이 명령이 종료 코드 0으로 끝나는 것이다. 시험 입력은 검수 때 다시 만든 `build\final2\base\module`을 쓴다):
  - 해석기 시험(입력 없음, 약 80초): `py -I -X utf8 "E:/Toybox's/MBB Toybox/tools/pctf/test_core.py" < /dev/null`
  - 배치 시험만 이름별로(`  통과  <이름>` / `  실패  <이름>: …`): `py -I -X utf8 "E:/Toybox's/MBB Toybox/tools/pctf/test_core.py" --layout < /dev/null`
  - 트리 도구 시험(끝 줄 `모두 통과`, 줄마다 `통과 <라벨>` / `실패 <라벨>`): `py -I -X utf8 "E:/Toybox's/MBB Toybox/tools/pctf/test_tree_cfg.py" "E:/Toybox's/MBB Toybox/build/final2/base/module" < /dev/null`
- 시험이 먼저다: 코드 항목은 통과 조건의 단정을 시험 파일에 먼저 넣어 실패를 본 뒤 고친다(통과 조건에 '지금 거짓'의 값을 적어 두었다). 시험 항목(`PCTF2-T01`~`T07`)에서 '지금도 참'이라고 적은 단정은 되돌림을 막는 지킴이다. 그 항목의 통과 조건은 단정이 시험에 들어갔는지(`grep` 건수, 출력의 라벨)로 본다.
- 해석기 `VM`(`tools/pctf/test_core.py:58-486`)에는 `reset()`이 없다. 새 속성은 `VM.__init__`에 초기화 줄을 더한다고 항목마다 적었다. 해석기가 모르는 연산을 만나면 `해석기에 없는 연산: <이름>`으로 멈춘다(`:440-441`) — 항목이 적지 않은 연산이 더 필요해지면 같은 꼴(`block`의 `elif n == '<이름>':` 갈래)로 더하고 보고서에 적는다.
- 지시서 2에서 이 단위 앞에 외교의 `V035`(병종 공방 화면·메뉴의 알림에 색 인자, `tools/pctf/test_core.py`에 알림 색 단정)와 기사단 요새의 `V082`(`pctf_const.py`의 `켜짐`·`꺼짐` 일곱 줄)가 적용되어 있다. 2절의 어느 항목도 그 색 인자·색 단정·일곱 줄을 지우거나 되돌리지 않는다(이 단위의 0~4절 항목 가운데 그 일곱 줄의 번호나 문구를 쓰는 것은 없다. 설정 화면을 그리는 시험은 문구 키 이름으로 단정한다). 해석기의 `display_message` 갈래(`test_core.py:276-277`)는 이 단위의 어느 항목도 고치지 않는다.
- 사용자 문서 폴더(WSE 폴더의 `pctfshared*.json`·`pctfindex.json`, 세이브)는 읽지도 쓰지도 않는다. `tree_cfg.py install`은 `PCTF2-C11`이 `--wse`를 더한 뒤에, `build\` 아래 폴더를 `--wse`로 준 꼴로만 돌린다(`PCTF2-C14`에 명령을 적었다). 게임에 반영하는 설치(준비본을 WSE 폴더에 복사)는 검수 세션이 사용자와 한다.

## 1. 코드

### V078 (상) 목표 레벨 63을 넣으면 레벨이 1979가 된다
- 묶음: 코드
- 원장·시나리오: `PCTF2-L05`, `PCTF2-G08`
- 지금: `tools/pctf/pctf_const.py:81` `LV_MAX = 63`. `tools/pctf/pctf_screens.py:218` 레벨 숫자 상자가 `1, LV_MAX + 1`. `tools/pctf/pctf_scripts.py:1491-1497` `lv_apply`는 목표 칸을 읽어(`:1493`) 0보다 크면(`:1494`) 그대로 `lv_loop`에 넘긴다(상한 없음). 엔진 경험치 표는 62까지만 쓸 수 있다(`pctf_const.py:82` 주석 "63은 20.5억이라 다음이 넘친다").
- 증거: 캡처 `build\final2\shots\G2\PCTF2-G08_T1_level63_becomes_1979.png`, `build\final2\logs\G2_obs.md:65`(레벨 62 병종에서 63으로 올리자 알림 `화룡 엽병대장: 레벨 1979`). `ev_vm.py`: `LV_MAX = 63`, 레벨 62(경험치 644,046,000)·목표 칸 63에서 `pctf_lv_apply` → `add_xp 호출 46881`, 숫자 상자 범위 `(1, 64)`. `ev_x1.py`: 아래 '시험'의 자리에서 목표 칸 63 → 호출 46881·해석기 레벨 63, 목표 칸 100 → 호출 80000·레벨 63.
- 바라는 동작: 목표 레벨은 62까지만 넣을 수 있고, 목표 칸에 63 이상이 들어 있어도(옛 세이브, 공용 파일) 62까지만 올린다.
- 방법:
  1. 시험(먼저 넣는다): `tools/pctf/test_core.py`의 `link_tests`(`:2425`)에서 `assert vm.levels[POOL] == 62`(`:2608`, 주석 '목표 62로 마무리' 묶음의 끝 줄) **뒤**, `vm.xp_at = lambda lv: 500 * lv * (lv - 1)`(`:2609`) **앞**에 블록을 만든다.
     - 이 자리의 상태(`ev_x1.py`로 확인): Pool 0의 레벨 62, 목표 칸 `C.LV_BASE` 62, `vm.xp_at`은 실제 엔진 표 `wb`, `C.WS_LV_POOL` 0, `vm.msgs`는 `['ws_lv_low', 'ws_lv_done', …]`로 쌓여 있다(`:2563` 뒤로 비운 적이 없다). `event`·`lv_box`·`lv_up`은 `:2536`·`:2549`의 병종 편집 화면 것이다. 더 앞(`:2589-2599`의 반복 뒤)에 끼우면 `:2600-2602`의 쌍둥이 단정('Pool 0은 지금 31')이 깨지므로 꼭 이 자리에 둔다.
     - 블록의 첫 줄 `keep = (dict(vm.levels), dict(vm.xp), dict(vm.slots), list(vm.msgs))`, 끝 두 줄 `vm.levels, vm.xp, vm.slots, vm.msgs = keep`, `vm.opened = []`(뒤 `:2609` 이후의 단정이 이 블록 앞의 값에 기댄다). `PCTF2-N01`·`PCTF2-C05`·`PCTF2-T04`의 단정도 이 블록 안(끝 두 줄 앞)에 넣는다.
     - 단정: `for tgt in (63, 100):` 안에서 `vm.levels[POOL], vm.xp[POOL], vm.xp_calls = 62, wb[61], 0`; `vm.slots[C.LV_BASE] = tgt`; `vm.run('pctf_lv_apply', 0)`; `assert vm.xp_calls == 0 and vm.levels[POOL] == 62 and vm.slot(C.LV_BASE) == tgt, ('목표가 62를 넘으면 경험치를 넣지 않음', tgt, vm.xp_calls, vm.levels[POOL])`.
  2. `pctf_const.py:81`을 `LV_MAX = 62`로. `:78-79`·`:82` 주석에 "63은 엔진이 1979로 만든다(2026-12-11 게임 실측)"를 한 줄 더한다.
  3. `pctf_scripts.py:1493` 뒤(목표를 `L(3)`에 읽은 직후, `:1494`의 `gt` 앞)에 `op('val_min', L(3), LV_MAX)`를 넣는다. 목표 칸의 값은 고쳐 쓰지 않는다(적용할 때만 자른다). 까닭: 칸을 고쳐 쓰면 동기화가 켜진 세이브에서 공용 파일까지 바뀐다.
  4. 쌍둥이 병종 맞춤(`:1533-1534`)은 `PCTF2-N01`에서 같은 상한으로 막는다.
- 미치는 곳: `LV_MAX`를 따르는 곳은 `pctf_screens.py:218`(숫자 상자 1~62), `tree_cfg.py:260`(명세 `level` 상한), `test_tree_cfg.py:86`, `test_core.py:2550`뿐이다(`grep -n LV_MAX tools/pctf`). 미리 만든 명세의 `level` 최댓값은 62다(`ev_more.py`: `level 최소·최대 8 62`) → 명세·준비본은 그대로. `pctf_const.py:95-96`의 `XP_STEP` 단정과 `LV_LOOP_MAX`(`:92`)는 건드리지 않는다. 해석기의 `add_xp_to_troop`(`test_core.py:424-431`)은 63에서 멈추는 모형이라 엔진의 1979를 흉내 내지 않는다 — 그대로 두고 '호출 0번'으로 단정한다. 같은 파일: 0-2. 문서는 `PCTF2-D05`·`PCTF2-D03`·`PCTF2-N01-D`·`R2-C22`.
- 통과 조건: 방법 1의 단정이 지금 코드에서 거짓(목표 63에서 호출 46,881번·레벨 63), 방법 2·3 뒤 참. `test_core.py` 통과, `test_tree_cfg.py` 통과(0-4의 명령).
- 게임 확인: `PCTF2-G08` — 레벨 숫자 상자가 62에서 멈추고, 레벨 62 병종에서 `레벨 올리기`를 눌러도 `레벨 62` 그대로(1979가 아님).
- 세이브·번호: 새 레코드 없음. 옛 세이브·공용 파일의 목표 칸 63은 그대로 남고 적용만 62에서 멈춘다. 이미 1979가 된 병종은 내릴 방법이 없다(`PCTF2-N01-D`).

### PCTF2-T01 (중) 목표 레벨 상한을 글자로 박아 지키는 단정이 없다
- 묶음: 코드
- 원장·시나리오: `PCTF2-L05`, `PCTF2-G08`
- 지금(`V078` 뒤): 레벨 상한을 보는 시험은 `V078`이 더한 '호출 0번' 단정과, 상수를 따라가는 두 줄(`tools/pctf/test_core.py:2550` `vm.boxes[lv_box] == (1, C.LV_MAX + 1)`, `tools/pctf/test_tree_cfg.py:86`의 `('level', T.C.LV_MAX)` 범위 반복)뿐이다. 상수를 따라가는 단정은 누가 `LV_MAX`를 63으로 되돌려도 함께 따라가 통과한다.
- 증거: `test_core.py:2550`, `test_tree_cfg.py:86`의 글. `ev_tree.py`(`V078` 앞): 명세 `level 63`이 컴파일을 통과.
- 바라는 동작: 62라는 수가 시험에 글자로 박혀 있다(`ITEMS`의 원래 요구 "63 도달 단정"은 `V078` 결정으로 "63은 받지 않음"으로 바뀐다).
- 방법:
  1. `test_core.py:2550` 바로 뒤에 `assert C.LV_MAX == 62 and vm.boxes[lv_box] == (1, 63), ('목표 레벨 상한은 62(63은 엔진이 1979로 만든다)', C.LV_MAX, vm.boxes[lv_box])`.
  2. `test_tree_cfg.py`의 범위 반복(`:85-94` 부근, `for key, lim in (('upgrade_cost', …` 묶음) 바로 뒤에 두 경우를 더한다 — `s = copy.deepcopy(SPEC)`; `s['trees'][0]['nodes'][1]['level'] = 63`; `T.compile_spec(s, m)`이 `SystemExit`이면 참 → `expect('level 63: 범위 밖 거부(글자로 박은 상한)', <참·거짓>)`. 같은 식으로 62는 예외 없이 컴파일 → `expect('level 62: 받음(글자로 박은 상한)', …)`.
- 미치는 곳: 해석기 모형(`test_core.py:424-431`)은 그대로 둔다. 같은 파일: 0-2(`test_core.py`에서 `V078` 다음, `test_tree_cfg.py`에서 이 단위의 첫 항목 — `BLD-T05` 뒤).
- 통과 조건: `grep -c "목표 레벨 상한은 62" "E:/Toybox's/MBB Toybox/tools/pctf/test_core.py"`가 1(지금 0). `test_tree_cfg.py`(0-4의 명령) 출력에 `통과 level 63: 범위 밖 거부(글자로 박은 상한)`과 `통과 level 62: 받음(글자로 박은 상한)` 두 줄이 있다(지금 0줄). 두 단정은 `V078` 뒤라 넣자마자 참인 지킴이다 — `pctf_const.py`의 `LV_MAX`를 63으로 잠깐 되돌리면 둘 다 실패하는 것으로 듣는지 본다(확인 뒤 되돌린다).
- 게임 확인: 없음(`V078`의 `PCTF2-G08`로 본다)
- 세이브·번호: 해당 없음(시험)

### PCTF2-N01 (중) 쌍둥이 병종 맞춤에 레벨 상한이 없다
- 묶음: 코드
- 원장·시나리오: `PCTF2-L05`, `PCTF2-G08`(조정 5로 더한 항목, `FIX_COMMON.md` 8-6절)
- 지금: `tools/pctf/pctf_scripts.py:1533` `store_character_level L(8), L(1)`(Pool 병종의 지금 레벨)을 `:1534` `lv_loop(L(2), L(8), …)`에 목표로 그대로 넘긴다. `lv_loop`(`:1474-1489`)은 레벨이 목표에 닿을 때까지 `LV_LOOP_MAX`(80,000)번까지 경험치를 넣는다. 이 스크립트(`pctf_leaf_sync`)는 부대 창을 열 때 스택마다 불린다(`:1553`).
- 증거: `ev_n01.py`·`ev_x1.py` — `Pool 레벨 1979, 쌍둥이 62 -> add_xp 호출 80000`·쌍둥이 63, `Pool 레벨 63, 쌍둥이 62 -> 호출 46881`·쌍둥이 63, `Pool 1979, 쌍둥이 1 -> 호출 80000`·쌍둥이 63, `Pool 레벨 62, 쌍둥이 62 -> 호출 0`(이것은 맞다). Pool 병종이 62를 넘은 사례는 `build\final2\logs\G2_obs.md:65`(레벨 1979).
- 바라는 동작: Pool 병종의 레벨이 62를 넘어도 쌍둥이 병종은 62까지만 올린다(쌍둥이까지 1979가 되지 않고, 창을 열 때마다 8만 번을 돌지 않는다).
- 방법:
  1. 시험(먼저 넣는다): `V078`이 `link_tests`에 만든 블록 안, 끝의 되돌리는 두 줄 앞에 넣는다(이 자리에서 `vm.xp_at`은 실제 표 `wb`다. `LEAF`는 Pool 0의 쌍둥이 병종 번호로 `:2600-2602`가 쓰는 것과 같다). `for pl, ll, lx, want_calls in ((1979, 62, wb[61], 0), (63, 62, wb[61], 0), (62, 62, wb[61], 0), (1979, 1, 0, None)):` 안에서 `vm.levels[POOL] = pl`; `vm.levels[LEAF], vm.xp[LEAF], vm.xp_calls = ll, lx, 0`; `vm.run('pctf_leaf_sync', 0, LEAF)`; `assert vm.levels[LEAF] == 62 and (want_calls is None or vm.xp_calls == want_calls) and vm.xp_calls < C.LV_LOOP_MAX, ('쌍둥이 레벨은 62까지', pl, ll, vm.levels[LEAF], vm.xp_calls)`.
  2. `:1533` 뒤(`lv_loop` 앞)에 `op('val_min', L(8), LV_MAX)` 한 줄. `V078`의 `LV_MAX`(62)를 그대로 쓴다. `lv_loop` 자체는 고치지 않는다(`lv_loop`을 부르는 곳은 `:1495` `lv_apply`와 `:1534` 둘뿐이고 `V078`이 앞쪽을 막는다).
- 미치는 곳: `pctf_leaf_sync`를 부르는 곳 `:1553`(`swap(True)`). 쌍둥이의 이름·능력치·장비 맞춤(`:1520-1532`)은 그대로. Pool 병종이 1979인 자리에서는 쌍둥이(부대 창에서 보이는 병종)가 62로 보여 원래 병종과 레벨 표시가 다르다 — 그 자리 자체의 제한은 `PCTF2-N01-D`. 같은 파일: 0-2.
- 통과 조건: 방법 1의 단정이 지금 코드에서 거짓(첫 경우 80,000번·쌍둥이 63, 둘째 46,881번·63, 넷째 80,000번·63. 셋째만 지금도 참), 방법 2 뒤 네 경우 모두 참. `test_core.py` 통과.
- 게임 확인: 없음(게임에서 보려면 병종 하나를 1979로 만들어야 하는데 `V078` 뒤에는 만들 수 없다. 시험으로 판정)
- 세이브·번호: 새 레코드 없음. 슬롯 쓰지 않음. 쌍둥이 병종이 이미 62를 넘은 세이브에서는 그대로 남는다(내릴 연산 없음).

### PCTF2-C05 (하) 숫자를 넣지 않고 `레벨 올리기`를 누르면 목표 칸이 지금 레벨로 바뀐다
- 묶음: 코드
- 원장·시나리오: `PCTF2-L16`, `PCTF2-G09`
- 지금: `tools/pctf/pctf_screens.py:325` `store_character_level L(8)`·`assign L(9), L(8)`, `:326-327` 입력 보관(`WS_LV_POOL`이 이 병종일 때만 `WS_LV_BUF`를 `L(9)`에), `:331` `troop_set_slot D, L(7), L(9)`(목표 칸에 씀). 입력이 없으면 `L(9)`는 지금 실제 레벨이다.
- 증거: `ev_vm.py`·`ev_x1.py` — 목표 칸 54·실제 62에서 입력 없이 `레벨 올리기` → `목표 칸 62`, 알림 `['ws_lv_done']`, 다시 그림 `[0]`.
- 바라는 동작: 입력이 없으면 목표 칸을 바꾸지 않고 `pctf_lv_apply`만 부른다(목표 54·실제 62면 54 그대로, 레벨 62 그대로).
- 방법:
  1. 시험(먼저 넣는다): `V078`이 `link_tests`에 만든 블록 안, 끝의 되돌리는 두 줄 앞에 넣는다. `vm.levels[POOL], vm.xp[POOL], vm.xp_calls = 62, wb[61], 0`; `vm.slots[C.LV_BASE], vm.slots[C.WS_LV_POOL] = 54, 0`(입력 보관 없음); `vm.msgs = []`(이 자리의 `vm.msgs`에는 앞 단정의 `ws_lv_low`가 남아 있어 비우지 않으면 아래 단정이 늘 실패한다); `vm.opened, vm.trigger = [], lv_up`; `vm.block(event, 0, len(event), {}, [])`; `assert vm.slot(C.LV_BASE) == 54 and vm.levels[POOL] == 62 and vm.xp_calls == 0 and 'ws_lv_low' not in vm.msgs, ('입력 없이 올리기는 목표 칸을 바꾸지 않음', vm.slot(C.LV_BASE), vm.msgs)`.
  2. `:326-327`에서 입력이 있었는지를 지역 변수 `L(55)`에 둔다: `:325` 뒤에 `op('assign', L(55), 0)`, 입력 보관을 읽는 갈래(`eq L(7), L(5)` 안) 끝에 `op('assign', L(55), 1)`. `L(55)`는 비어 있다 — 기준 빌드의 13개 화면 이벤트가 쓰는 지역 변수는 최대 54다(`ev_slot2.py`). 고치기 전에 `grep -n "L(55)" tools/pctf/pctf_screens.py`가 빈 결과인지 다시 본다.
  3. `:331`의 `troop_set_slot`을 `op('try_begin'), op('eq', L(55), 1), <그 줄>, op('try_end')`로 감싼다. `:329`의 낮추기 거부(`ws_lv_low`)는 입력이 있을 때만 걸리므로 그대로다(입력이 없으면 `L(9) == L(8)`).
- 미치는 곳: `:332`·`:333`·`:335`는 그대로. 같은 파일: 0-2(`pctf_screens.py`의 이 단위 첫 항목. 지시서 2의 `PCTF2-U01`이 같은 이벤트의 다른 갈래 `:316-321`을 고친다).
- 통과 조건: 방법 1의 단정이 지금 코드에서 거짓(목표 칸이 62가 됨), 방법 2·3 뒤 참. `test_core.py` 통과.
- 게임 확인: `PCTF2-G09` 뒤에 한 번 — 불러온 목표보다 실제 레벨이 높은 병종에서 숫자를 건드리지 않고 `레벨 올리기` → 다시 그린 숫자 상자와 `레벨(지금 n)`이 그대로.
- 세이브·번호: 새 레코드 없음. 목표 칸 0인 자리에서 입력 없이 누르면 0 그대로(전에는 지금 레벨이 들어갔다).

### PCTF2-T04 (하) 목표보다 높은 레벨·목표 0에서 시작하는 단정이 없다
- 묶음: 코드
- 원장·시나리오: `PCTF2-L16`, `PCTF2-G09`
- 지금: `tools/pctf/test_core.py:2548-2569`·`:2589-2599`에 '이미 목표보다 높음'과 '목표 0'을 `pctf_lv_apply`에 넣는 단정이 없다(화면 이벤트 쪽은 `PCTF2-C05`가 더했다).
- 증거: `build\final2\g1b\scratch\PCTF2\vm_checks.py` 3·4와 `ev_x1.py`의 실행(목표 54·실제 62 → 레벨 62·호출 0 / 목표 0·실제 40 → 레벨 40·호출 0)이 시험에 없다.
- 바라는 동작: 두 경우를 시험이 지킨다.
- 방법: `V078`이 `link_tests`에 만든 블록 안, 끝의 되돌리는 두 줄 앞에 넣는다. `for lv, xp, tgt in ((62, wb[61], 54), (40, wb[39], 0)):` 안에서 `vm.levels[POOL], vm.xp[POOL], vm.xp_calls = lv, xp, 0`; `vm.slots[C.LV_BASE] = tgt`; `vm.run('pctf_lv_apply', 0)`; `assert vm.levels[POOL] == lv and vm.xp_calls == 0 and vm.slot(C.LV_BASE) == tgt, ('목표보다 높은 레벨과 목표 0은 그대로', lv, tgt, vm.levels[POOL], vm.xp_calls)`.
- 미치는 곳: 같은 파일: 0-2(`PCTF2-C05` 다음).
- 통과 조건: `grep -c "목표보다 높은 레벨과 목표 0은 그대로" "E:/Toybox's/MBB Toybox/tools/pctf/test_core.py"`가 1(지금 0)이고 `test_core.py` 통과. 두 경우는 지금 코드에서도 참인 지킴이다(`ev_x1.py`) — `pctf_scripts.py:1494`의 `gt`(목표 0이면 건너뜀)를 지우면 둘째가, `lv_loop`의 '이미 목표 이상이면 끝' 조건을 지우면 첫째가 실패한다.
- 게임 확인: 없음
- 세이브·번호: 해당 없음(시험)

### PCTF2-C01 (중) 쌍둥이와 원래 병종을 바꿀 때 합쳐지는 스택의 경험치·승급 가능 수를 버린다
- 묶음: 코드
- 원장·시나리오: `PCTF2-L02`, `PCTF2-G02`
- 지금: `tools/pctf/pctf_scripts.py:1563-1564`가 옮길 스택의 크기·부상·경험치(`L(7)`)·승급 가능 수(`L(14)`)를 읽고, `:1566`에서 빼고 넣은 뒤, `:1569` `eq L(9), L(15)`(스택 수가 그대로 = 새 스택)일 때만 `:1570-1576`에서 제자리로 옮기고 두 값을 되돌린다. 스택 수가 줄면(같은 병종 스택에 합쳐짐) 아무것도 하지 않는다.
- 증거: `ev_vm.py`·`ev_x1.py` — 상대 부대 `[[Pool+20, 2, 0, 1, 70], [쌍둥이+20, 3, 1, 2, 50]]`에 `pctf_leaf_off` → `[[1230, 5, 1, 1, 70]]`(기대 `[[1230, 5, 1, 3, 120]]`). 본대 `[[쌍둥이+20, 6, 0, 1, 900], [Pool+20, 4, 0, 3, 400]]`에 `pctf_leaf_on` → `[[6020, 10, 0, 1, 900]]`(기대 `[[6020, 10, 0, 4, 1300]]`). 스택 한 줄은 `[병종, 크기, 부상, 승급 가능 수, 경험치]`다.
- 바라는 동작: 합쳐진 갈래에서도 옮긴 스택의 경험치와 승급 가능 수가 합쳐진 스택에 더해진다. 승급 가능 수는 스택 크기를 넘지 않는다.
- 방법:
  1. 시험(먼저 넣는다): `tools/pctf/test_core.py`의 `link_tests` 두 곳. 두 곳 모두 앞뒤에서 `vm.stacks`·`vm.parties`·`vm.slots[C.LEAF_VIEW]`를 떠 두었다가 되돌린다(`keep_st = ([list(s) for s in vm.stacks], {k: [list(s) for s in v] for k, v in vm.parties.items()}, vm.slot(C.LEAF_VIEW))` … `vm.stacks, vm.parties, vm.slots[C.LEAF_VIEW] = keep_st`). 뒤의 단정이 앞 단정이 남긴 스택에 기대기 때문이다.
     - (가) `assert vm.stacks[1][4] == 900, '합쳐진 스택의 경험치 유지'`(`:2502`) 바로 뒤: `vm.stacks = [[LEAF + 20, 6, 0, 1, 900], [POOL + 20, 4, 0, 3, 400]]`; `vm.run('pctf_leaf_on', 0)`; `assert vm.stacks == [[LEAF + 20, 10, 0, 4, 1300]], ('켜기: 합쳐지는 스택의 승급 가능 수·경험치', vm.stacks)`.
     - (나) 같은 자리에 이어서: `vm.stacks = [[LEAF + 20, 1, 0, 1, 0], [POOL + 20, 1, 0, 2, 0]]`; `vm.run('pctf_leaf_on', 0)`; `assert vm.stacks == [[LEAF + 20, 2, 0, 2, 0]], ('승급 가능 수는 크기를 넘지 않음', vm.stacks)`. 크기 1에 승급 가능 2인 스택은 게임에서 생기지 않는 입력이다 — 상한(`val_min`)을 빼먹으면 3이 되어 걸리게 하려고 일부러 넣는다.
     - (다) `assert [st[:2] for st in vm.parties[6]] == [[POOL + 1, 2]], '상대 부대의 연결 병종도 실제 병종으로'`(`:2517`) 바로 뒤, `vm.parties = {}`(`:2518`) 앞: `vm.parties = {5: [[POOL + 20, 2, 0, 1, 70], [LEAF + 20, 3, 1, 2, 50]]}`; `vm.slots[C.LEAF_VIEW] = C.LEAF_ON_EXCHANGE`; `vm.run('pctf_leaf_off', 0)`; `assert vm.parties[5] == [[POOL + 20, 5, 1, 3, 120]], ('끄기: 상대 부대에서 합쳐지는 스택', vm.parties[5])`.
  2. `:1569`의 `try_begin` 블록에 `else_try` 갈래를 더한다(`:1576`과 `:1577` 사이).
     1. `try_for_range`로 0~`L(9)`를 돌며 `party_stack_get_troop_id`가 `L(8)`(바꾼 병종)인 스택 번호를 찾는다.
     2. 그 스택의 지금 승급 가능 수를 **경험치를 더하기 전에** 읽는다(엔진이 경험치를 더하며 다시 세면 0이 된다 — `:1575` 주석의 실측).
     3. `L(7) > 0`이면 `set_show_messages 0` → `party_add_xp_to_stack` → `set_show_messages 1`(`:1573-1574`와 같은 꼴).
     4. 읽어 둔 값 + `L(14)`를 `party_stack_get_size`로 `val_min`한 뒤 `party_stack_set_num_upgradeable`.
     - 새 지역 변수는 `L(30)`(찾은 스택 번호)·`L(31)`(반복 변수·병종)·`L(32)`(승급 가능 수·크기)를 쓴다. `pctf_leaf_on`·`pctf_leaf_off`가 지금 쓰는 지역 변수는 최대 15·28이라(`ev_x1.py`) 30번대가 비어 있다.
     - 다른 길(빼기 전에 합쳐질지 미리 보고 값만 옮김)도 있으나, 지금 흐름(넣은 뒤 스택 수로 판정)을 그대로 두는 쪽이 고칠 자리가 한 곳이라 이쪽으로 정한다.
- 미치는 곳: `pctf_leaf_on`·`pctf_leaf_off` 둘 다 `swap()`을 쓴다(`:1623`). 부르는 곳: `core_patch.py:198-203`(`instant`), `:269-280`(부대 창 콜백), `:447-449`(지도 프레임), `pctf_scripts.py:1612-1619`(`sweep`). 건드리지 말 곳: `:1569-1576`의 새 스택 갈래. 해석기에 `party_add_xp_to_stack`·`party_stack_set_num_upgradeable`은 이미 있다(`test_core.py:302-312`). 같은 파일: 0-2.
- 통과 조건: 방법 1의 세 단정이 지금 코드에서 거짓((가) `[[6020, 10, 0, 1, 900]]`, (나) `[[6020, 2, 0, 1, 0]]`, (다) `[[1230, 5, 1, 1, 70]]`), 방법 2 뒤 참. `test_core.py` 통과.
- 게임 확인: `PCTF2-G02`를 주둔군에 같은 원래 병종 스택이 있는 상태로 — 승급 가능 표시(`+`)가 있는 쌍둥이 스택을 주둔군에 넘기고 창을 닫았다 다시 열어 주둔군 쪽 그 병종에 `+`가 남는지 본다. 엔진이 부대 사이로 옮긴 스택에 경험치를 얼마나 남기는지는 확인하지 못했으므로 수치는 기대하지 않고 `+` 표시 유무만 본다.
- 세이브·번호: 새 레코드 없음. 슬롯·전역 변수 쓰지 않음.

### PCTF2-T02 (중) 합쳐지는 스택 바꾸기의 나머지 방향을 시험이 보지 않는다
- 묶음: 코드
- 원장·시나리오: `PCTF2-L02`, 없음
- 지금(`PCTF2-C01` 뒤): 합쳐지는 갈래의 단정은 `PCTF2-C01`의 셋(본대에서 켜기 둘, 상대 부대에서 끄기 하나)뿐이다. 본대에서 끄기로 합쳐지는 경우와, 들어오는 스택의 경험치가 0인 경우(경험치 더하기를 건너뛰는 갈래)가 없다. 원래 시험 `tools/pctf/test_core.py:2498-2502`의 들어오는 스택은 `[POOL + 20, 3, 0, 0, 0]`(승급 가능 수 0)이다.
- 증거: `ev_x4.py`(`PCTF2-C01` 앞의 코드): 본대 `[[7, 1, 0, 0, 0], [POOL + 20, 2, 0, 1, 70], [LEAF + 20, 3, 1, 2, 50]]`에 `pctf_leaf_off` → `[[7, 1, 0, 0, 0], [1230, 5, 1, 1, 70]]`, 본대 `[[7, 1, 0, 0, 0], [LEAF + 20, 6, 0, 1, 900], [POOL + 20, 4, 0, 3, 0]]`에 `pctf_leaf_on` → `[[7, 1, 0, 0, 0], [6020, 10, 0, 1, 900]]`.
- 바라는 동작: 두 경우를 시험이 지킨다.
- 방법: `link_tests`의 끝(함수의 마지막 줄 뒤)에 **새 해석기**로 더한다(앞 단정의 상태에 기대지 않게): `t = VM(); t.run('pctf_initialize')`.
  1. `t.stacks = [[7, 1, 0, 0, 0], [POOL + 20, 2, 0, 1, 70], [LEAF + 20, 3, 1, 2, 50]]`; `t.slots[C.LEAF_VIEW] = C.LEAF_ON_VIEW`; `t.run('pctf_leaf_off', 0)`; `assert t.stacks == [[7, 1, 0, 0, 0], [POOL + 20, 5, 1, 3, 120]], ('끄기: 본대에서 합쳐지는 스택', t.stacks)`.
  2. `t.stacks = [[7, 1, 0, 0, 0], [LEAF + 20, 6, 0, 1, 900], [POOL + 20, 4, 0, 3, 0]]`; `t.slots[C.LEAF_VIEW] = 0`; `t.run('pctf_leaf_on', 0)`; `assert t.stacks == [[7, 1, 0, 0, 0], [LEAF + 20, 10, 0, 4, 900]], ('켜기: 경험치 0인 스택이 합쳐짐', t.stacks)`.
- 미치는 곳: 같은 파일: 0-2(`PCTF2-C01` 다음).
- 통과 조건: `grep -c "끄기: 본대에서 합쳐지는 스택\|켜기: 경험치 0인 스택이 합쳐짐" "E:/Toybox's/MBB Toybox/tools/pctf/test_core.py"`가 2(지금 0)이고 `test_core.py` 통과. 두 단정은 `PCTF2-C01` 뒤라 넣자마자 참인 지킴이다 — `PCTF2-C01` 앞의 코드에서는 위 증거대로 둘 다 거짓이다.
- 게임 확인: 없음
- 세이브·번호: 해당 없음(시험)

### PCTF2-C02 (중) `새 이름으로 저장`이 목록에 없는 자리의 파일을 알림 없이 덮는다
- 묶음: 코드
- 원장·시나리오: `PCTF2-L10`, `PCTF2-G16`·`PCTF2-G17`
- 지금: `tools/pctf/pctf_scripts.py:1368-1388` `pctf_x_new`가 자리 0~`X_FILES - 1`을 돌며(`:1373`) 목록 파일에 `f<자리>` 키가 없는 첫 자리를 빈 자리로 잡고(`:1377`), `:1384`에서 그 자리에 쓴다. 그 자리의 파일이 있는지는 보지 않는다. 목록에 없는 파일을 올리는 `pctf_x_legacy`(`:1400-1407`)는 자리 0(`xk_file`)만 본다. 부르는 곳은 설정을 열 때 한 곳(`tools/pctf/pctf_screens.py:456`).
- 증거: `ev_x1.py` — 새 해석기에서 `pctf_x_export 1`로 자리 1 파일을 만들고(`['pctfindex', 'pctfshared1']`), 목록 파일을 지우고 그 파일에 `marker` 키를 넣은 뒤 `pctf_x_legacy` → 목록 `None`(올리지 않음). 이어 새 이름 저장 두 번 → `자리 [0, 1]`, `marker 남음 False`, 목록 `{'f0': '새 하나', 'f1': '새 둘'}`(기대: 자리 0, 2, `marker` 남음).
- 바라는 동작: 파일은 있는데 목록에 없는 자리는 빈 자리가 아니다. 설정을 열 때 그런 파일이 기본 이름(`공용 파일 N`, N = 자리 + 1)으로 목록에 보이고, 새 이름 저장은 그 자리를 건너뛴다.
- 방법:
  1. 시험(먼저 넣는다): `tools/pctf/test_core.py`의 `multi_file_tests`(`:2083`) 끝, `C.check_slot_ranges()`(`:2239`) 앞에 넣는다(바로 위 `:2228-2238`의 '예전 파일 이전' 단정과 같은 꼴 — 스크립트를 직접 부른다). 이름 보관 병종은 해석기의 스크립트가 쓰는 3995번이다(`:2088`의 `x_name_buf`와 같다).
     ```python
     un = {}
     u = VM(un)
     u.run('pctf_initialize')
     u.run('pctf_x_export', 1)                       # 자리 1 파일(pctfshared1)과 목록
     del un['pctfindex']                             # 목록에 없는 파일로 만든다
     un['pctfshared1']['marker'] = 1
     u.run('pctf_x_legacy')
     assert un.get('pctfindex') == {'f1': 'x_dname'}, ('목록에 없는 자리의 파일을 기본 이름으로 올린다', un.get('pctfindex'))
     del un['pctfindex']                             # 설정을 연 뒤에 목록이 없어진 경우: 저장 직전에 다시 본다
     got = []
     for nm in ('새 하나', '새 둘'):
         u.names[3995] = nm
         u.run('pctf_x_new')
         got.append(u.regs.get(0))
     assert got == [0, 2] and un['pctfshared1'].get('marker') == 1 and 'pctfshared2' in un, ('목록에 없는 파일을 덮지 않는다', got, sorted(un))
     assert un['pctfindex'] == {'f0': '새 하나', 'f1': 'x_dname', 'f2': '새 둘'}, un['pctfindex']
     ```
     (해석기는 `str_store_string`에 문구 키 이름을 넣으므로 기본 이름은 `'x_dname'`으로 보인다. `:2233`의 `{'f0': 'x_dname0'}`과 같은 꼴이다.)
  2. `pctf_x_legacy`(`:1400-1407`)를 자리 0~`X_FILES - 1` 반복으로 넓힌다: 맨 앞에 `op('try_for_range', L(0), 0, X_FILES)`, 맨 뒤에 `op('try_end')`. 반복 안은 지금 줄을 자리 변수로 바꾼 것이다 — `*index_open(L(1))`, `*key('xk_f', L(0))`, `try_begin`, `NEG dict_has_key L(1), X_KEY`, `call_script pctf_x_fname, L(0)`(파일 이름을 `X_FN`에 만든다 `:1346-1348`), `dict_create L(2)`, `dict_load_file_json L(2), X_FN`(지금은 `q['xk_file']`), `dict_get_int L(3), L(2), q['xk_magic'], 0`, `dict_free L(2)`, `eq L(3), MAGIC`, `call_script pctf_x_reg, L(0), 0`(지금은 `0, 0`. 기본 이름으로 올림 `:1361-1363`), `try_end`, `dict_free L(1)`. 목록 dict(`L(1)`)를 자리마다 새로 열고 닫는 것이 핵심이다(`pctf_x_reg`가 목록 파일을 다시 열어 쓰므로, 반복 앞에서 한 번 연 dict로 판정하면 방금 올린 자리가 안 보인다). `L(0)`은 이 스크립트에서 지금 쓰지 않는다(쓰는 것은 `L(1)`~`L(3)`). 스크립트끼리 지역 변수는 따로라 `pctf_x_fname`·`pctf_x_reg`가 `L(0)`을 덮지 않는다. `:1399`의 주석을 "목록에 없는 공용 파일(예전 단일 파일 포함)을 기본 이름으로 올린다"로 고친다.
  3. `pctf_x_new` 맨 앞(`:1368`의 `str_store_troop_name X_NEW, …` **앞**)에 `op('call_script', sid['pctf_x_legacy'])`를 넣는다(설정을 연 뒤에 파일이 생긴 경우까지 저장 직전에 다시 본다). `X_NEW`를 읽는 줄이 그 뒤에 오므로 `pctf_x_legacy`가 문자열 레지스터(`X_FN`·`X_KEY`·`X_VAL`)를 써도 이름이 남는다.
  - 다른 길(빈 자리를 정하는 반복 안에서 파일을 직접 열어 봄)은 `pctf_x_new`에 파일 읽기 30번을 넣고 목록에도 안 올라가 화면에 안 보인다. 목록에 올리는 쪽이 사용자에게 보이므로 이쪽으로 정한다.
- 미치는 곳: 스크립트 수·순서는 그대로(`pctf_const.py:259-273`). `pctf_screens.py:456`의 호출은 그대로. 기존 단정 `test_core.py:2228-2238`(자리 0 파일을 올림, 파일이 없으면 올리지 않음)은 그대로 통과해야 한다. 자리 30개가 모두 찬 것으로 보이면 `x_full`(`pctf_const.py:636`)이 뜬다(문구 그대로 맞음). `docs/pctf-order-legions-plan.md:59`("첫 빈 자리(1~9, 28·29)")는 그대로 참. 같은 파일: 0-2(`PCTF2-C03`이 같은 스크립트 `pctf_x_new`를 이어서 고친다).
- 통과 조건: 방법 1의 단정이 지금 코드에서 거짓(첫 단정에서 목록 `None`. 첫 단정을 빼고 돌려도 자리 `[0, 1]`·`marker` 없음), 방법 2·3 뒤 참. `test_core.py` 통과.
- 게임 확인: `PCTF2-G17` 때 설정 화면 목록이 전과 같은지만 본다(지금 폴더는 30개가 모두 목록에 있어 새 줄이 생기지 않는 것이 기대). 파일을 일부러 목록에서 빼는 시험은 하지 않는다(`U13`: 기존 파일을 건드리지 않음).
- 세이브·번호: 새 레코드 없음. 세이브에 남는 값 없음(목록은 WSE 폴더의 `pctfindex.json`). 설정을 열 때와 새 이름 저장 때 파일 읽기가 최대 30번 늘어난다(목록에 없는 자리만).

### PCTF2-C03 (중) 같은 이름으로 `새 이름으로 저장`하면 확인 없이 덮어쓴다 (`V079` 합침)
- 묶음: 코드
- 원장·시나리오: `PCTF2-L10`, `PCTF2-G16`·`PCTF2-G17`
- 지금: `tools/pctf/pctf_scripts.py:1366` 주석 "같은 이름이 있으면 그 자리에 덮어쓰고", `:1376`에서 같은 이름 자리를 `L(2)`에 잡고 `:1384`에서 바로 쓴다. `tools/pctf/pctf_screens.py:2055-2059`는 결과가 0 이상이면 `x_saved`를 띄운다. 같은 화면의 `선택 파일에 저장`은 `need_sel(SET_M_SAVE)`(`:2047`)로 확인창을 거친다.
- 증거: `ev_vm.py` — 이름 `용 기사단 군단`으로 다시 저장 → 그 파일의 트리 수 `8 → 9`, `UI_SET_MODE 0`, 알림 `['x_saved']`. 판정 `docs/final2/work/G2_FINDINGS.md`의 `V079`(중/상, 확정).
- 바라는 동작: 넣은 이름이 목록의 이름과 같으면 쓰지 않고 `선택 파일에 저장`과 같은 확인창을 띄운다. `저장`을 눌러야 덮고, `취소`·Esc면 파일이 그대로이며 넣은 이름이 칸에 남는다.
- 방법(확인 단계는 화면 이벤트에, 상태는 기존 슬롯에 둔다):
  1. 시험(먼저 고친다): 통과 조건에 적은 대로 `tools/pctf/test_core.py:2144-2147`과 `t_confirm_band`를 바꾼다.
  2. 상수: `pctf_const.py:233`에 `SET_M_NEW = 6`을 더한다(`SET_M_RESET..SET_M_DEL = 1..5` 뒤, 같은 줄). 슬롯은 더하지 않는다.
  3. 스크립트 `pctf_x_new`(`:1368-1388`, `PCTF2-C02`가 맨 앞에 `call_script pctf_x_legacy`를 넣은 뒤의 것): 같은 이름 자리를 찾았으면 **쓰지 않고** `reg0 = -4`, `reg1 = 그 자리`로 끝낸다. 인수는 더하지 않는다(스크립트 번호·호출 꼴 유지).
     - `:1369`의 `op('assign', L(5), -2)` 뒤에 `op('assign', L(4), -1)`(같은 이름 자리. 이름이 비어 바깥 `try_begin`을 건너뛸 때도 값이 정해져 있게 한다. `L(4)`는 이 스크립트에서 지금 쓰지 않는다 — 쓰는 것은 `L(0)`~`L(3)`·`L(5)`).
     - `:1380`의 `dict_free L(1)` 뒤에 `op('assign', L(4), L(2))`를 넣고, `:1381`(`try_begin … assign L(2), L(3) … try_end` — 같은 이름이 없으면 첫 빈 자리로)을 지운 자리에 `op('try_begin'), op('ge', L(4), 0), op('assign', L(5), -4), op('else_try'), op('assign', L(2), L(3)),`를 둔다. 그 뒤 `:1382-1386`(`assign L(5), -1` → `ge L(2), 0` → 쓰기 → `eq reg(0), 1` → 목록 올리기)은 그대로 이 `else_try` 갈래의 몸이 되고, 그 끝에 `op('try_end')`를 하나 더한다(바깥 `try_begin`의 `:1387` `try_end`는 그대로).
     - 끝(`:1388`의 `assign reg(0), L(5)` 앞)에 `op('assign', reg(1), L(4))`를 둔다. `key()`(`:1373`의 반복 안)가 `reg1`을 쓰므로 꼭 스크립트의 끝에서 정한다.
     - 고친 뒤의 끝부분: `op('dict_free', L(1)), op('assign', L(4), L(2)), op('try_begin'), op('ge', L(4), 0), op('assign', L(5), -4), op('else_try'), op('assign', L(2), L(3)), op('assign', L(5), -1), op('ge', L(2), 0), op('call_script', sid['pctf_x_export'], L(2)), op('assign', L(5), -3), op('eq', reg(0), 1), op('call_script', sid['pctf_x_reg'], L(2), 1), op('assign', L(5), L(2)), op('try_end'), op('try_end'), op('assign', reg(1), L(4)), op('assign', reg(0), L(5))`.
     - 주석 `:1366-1367`을 "같은 이름이 있으면 쓰지 않고 -4와 그 자리(reg1)를 돌려준다. reg0: 자리(0 이상), -1 자리 없음, -2 이름 없음, -3 데이터 오류로 저장 안 함, -4 같은 이름이 있음"으로 고친다.
  4. 화면 이벤트(`pctf_screens.py:2055-2063`): `call_script pctf_x_new` 뒤의 `assign L(6), reg(0)` 바로 뒤에 `op('assign', L(55), reg(1))`(설정 화면 이벤트가 쓰는 지역 변수는 54 이하다 `ev_slot2.py`. 고치기 전에 이 이벤트 블록에 `L(55)`가 없는지 다시 본다). `eq L(6), -1` 갈래(`:2060`) **앞**에 갈래를 더한다 — `op('else_try'), op('eq', L(6), -4), op('store_add', L(7), L(55), 1), op('troop_set_slot', D, X_SEL, L(7)), op('troop_set_slot', D, UI_SET_MODE, SET_M_NEW), refresh`. 알림은 띄우지 않는다. 맨 끝의 조건 없는 `else_try`(`:2062`, `x_not_saved`)가 나머지 값을 모두 받으므로 꼭 그 앞에 둔다.
  5. 확인창(`:1919-1921`): `confirms`에 `(SET_M_NEW, 'x_save_confirm', 'x_save_ok')`를 더한다. 확인창은 `X_SEL - 1` 자리의 이름을 `s3`에 채우므로(`:1933`) 4번에서 정한 자리의 이름(= 넣은 이름)이 `[이름] 파일을 지금 데이터로 덮어씁니다.` 문구(`pctf_const.py:627`)에 나온다. 문구·버튼(`저장` `:628`, `취소`)은 기존 것을 그대로 쓴다(새 문구 없음, 0-1).
  6. 실행(`:2020-2041`): `SET_M_SAVE` 갈래(`:2033-2035`) 뒤, `SET_M_DEL` 갈래 앞에 `SET_M_NEW` 갈래를 더한다 — `pctf_x_export L(5)` → `reg0 == 1`이면 `display_message q['x_saved']`와 이름 칸 비우기(`:2059`와 같은 두 연산 `str_store_string 1, q['blank']`·`troop_set_name c.get('x_name_buf', 0), 1`), 아니면 `display_message q['x_not_saved']`. 목록 이름은 이미 같으므로 `pctf_x_reg`는 부르지 않는다. `:2039`의 `X_SEL = 0`은 삭제 갈래 것이라 건드리지 않는다(저장 뒤 그 파일이 고른 채로 남음).
  7. 취소: 기존 `K_SET_CANCEL`(`:2042`)이 `UI_SET_MODE = 0`으로 돌린다. 이름은 `x_name_buf`에 남아 다시 그릴 때 칸에 채워진다(`:1996`). Esc는 `ESC_SLOTS`(`pctf_const.py:700-702`)의 설정 화면 줄이 취소 버튼을 누르므로 그대로 된다.
  - 상태가 담기는 곳: 확인 중 표시는 `UI_SET_MODE`(9429)의 값 6, 덮을 자리는 `X_SEL`(14353), 넣은 이름은 `x_name_buf` 병종 이름. 셋 다 기존 것이다. 다른 길(스크립트에 '덮어쓰기 허용' 인수를 더함)은 호출 꼴이 바뀌고 확인 뒤 다시 이름을 찾아야 해서 쓰지 않는다.
- 미치는 곳: 실패 세 갈래(`:2060-2062`)의 왼쪽 위 줄은 지시서 2의 `R2-WC02`가 `pctf_ui.py`에서 고치므로 이 블록에 `refresh`를 더하지 않는다. `docs/ui/08-implementation-tracking.md:57`의 S60 줄에 "같은 이름이면 덮어쓰기 확인창"을 더한다(같은 줄의 "최대 10개"는 이 항목 밖이다. 건드리지 않는다). 같은 파일: 0-2.
- 통과 조건: `test_core.py:2144-2147`(주석 '같은 이름으로 다시 저장하면 그 자리에 덮어쓴다' 아래 세 줄)을 바꾼다 — `save_new('궁수 실험')` 뒤 `vm.slot(C.UI_SET_MODE) == C.SET_M_NEW`, `'x_save_confirm' in texts()`, `vm.strs[3] == '궁수 실험'`, `FILES['pctfshared1']['i%d' % C.S_TREES] == 10`(파일 그대로. 지금 코드에서는 바로 9가 되어 거짓). 이어 `key(C.K_SET_CANCEL)` → `vm.slot(C.UI_SET_MODE) == 0`·파일 그대로·`vm.names[3995] == '궁수 실험'`(이름 칸에 남음); 다시 `save_new('궁수 실험')` → `vm.msgs = []` → `key(C.K_SET_OK)` → 트리 수 9·`'x_saved' in vm.msgs`·`not vm.names[3995]`·`len(listing()) == 2`. `t_confirm_band`(`:3274`)의 설정 화면 반복(`:3325`)에 `C.SET_M_NEW`를 더하고 `:3328`의 18을 19로(지금 코드에서는 `SET_M_NEW`가 없어 실패). `test_core.py` 통과.
- 게임 확인: `PCTF2-G16` 차례에 — `새 파일 이름`에 지금 있는 **시험 파일 이름**(`G2T01`)을 넣고 `새 이름으로 저장` → 확인창 `[G2T01] 파일을 지금 데이터로 덮어씁니다.`가 뜨고 알림은 없음 → `취소` → 목록·`파일 n / 30개` 그대로, 이름 칸에 `G2T01`이 남음. 미리 만든 군단 이름으로는 `취소`까지만 본다(`U13`: 기존 파일을 덮지 않는다). 확인창의 버튼 줄·글 자리가 `선택 파일에 저장` 확인창(`PCTF2-S11`)과 같은지 눈으로 본다.
- 세이브·번호: 새 레코드 없음. `UI_SET_MODE`는 설정을 열 때 0으로 되돌린다(`pctf_screens.py:456`) → 옛 세이브의 0 = 확인 없음. 값 6이 남은 채 저장돼도 다음에 열 때 0이 된다.

### PCTF2-T03 (중) 원본 콜백에 넣는 연산과 메인 화면 복귀 버튼의 쓰기를 해석기로 돌리지 않는다
- 묶음: 코드
- 원장·시나리오: `PCTF2-L01`·`PCTF2-L14`, 없음
- 지금: `tools/pctf/test_core.py:2281-2288`은 생성된 `wse_window_opened` 줄의 토큰(스크립트 번호 수, `eq <모드>`)만 본다. `wse_game_saved`는 시험에 이름이 없다(`grep -n wse_game_saved tools/pctf/test_core.py` 결과 없음). `:1588`은 메인 화면의 복귀 버튼(`S01_CAMP`, 문구 `야영 메뉴로`)이 메뉴로 가는 것만 단정하고 파일을 쓰는지는 보지 않는다. 두 콜백의 연산은 `tools/pctf/core_patch.py`의 `patch()` 안 지역 목록(`win_ops` `:270-282`, `on_saved` `:286-288`)이라 시험이 가져다 돌릴 수 없다. 생성된 `scripts.txt`의 줄을 되읽어 해석기에 돌리는 길은 막혀 있다 — 생성 결과의 스크립트 번호는 `sbase + j`(`core_patch.py:170`)인데 해석기는 `j`를 쓰고(`test_core.py:72`), 문구 번호도 `qbase + j`와 `9000 + j`(`:70`)로 다르며, 데이터 병종 번호도 다르다(해석기 `DATA` 1209).
- 증거: 위 `grep`이 빈 결과. `on_saved`에서 `X_OFF` 조건을 지워도 지금 시험은 통과한다(그 줄을 보는 단정이 없다). `ev_x1.py`: 아래 방법 3의 단정을 그대로 돌린 결과 — 창 8·모드 0 → `LEAF_VIEW 1`, 모드 1·6·7 → 2, 모드 2·3·4·5와 창 3 → 0, 어느 경우든 결과 -1. 게임 저장 `X_OFF=1` → 쓴 파일 `[]`, `X_OFF=0` → `['pctfindex', 'pctfshared']`, `X_OFF=0`·`UI_E_DIRTY=1` → `[]`. 복귀 버튼도 같은 세 경우에 같은 파일, 알림 `[]`, 보관 이름 빈 글, 닫힘, 메뉴 77.
- 바라는 동작: 두 콜백에 넣는 연산과 복귀 버튼 이벤트를 해석기로 돌려 동작을 단정한다. 생성 결과는 한 글자도 바뀌지 않는다.
- 방법:
  1. `core_patch.py`: 두 목록을 `patch()` 위의 모듈 수준 함수로 옮긴다(연산의 글과 순서는 그대로, `ctx['data']`만 인자 `data`로).
     - `def window_ops(o, data, sid, main_party, win_no, win_mode):` — 지금 `:270-282`의 목록을 돌려준다.
     - `def saved_ops(o, data, sid):` — 지금 `:286-288`의 목록을 돌려준다.
     - `patch()`에서는 `win_ops = window_ops(o, ctx['data'], sid, main_party, win_no, win_mode)`, `on_saved = saved_ops(o, ctx['data'], sid)`. 앞뒤의 검사(`:262-268`, `:284-285`)와 줄 쓰기(`:283`, `:289`)는 그대로.
  2. 해석기(`test_core.py`의 `VM`): `__init__`의 `self.trigger, self.opened, self.closed, self.menu = …` 줄(`:87`) 뒤에 `self.result = None`, `block`의 연산 갈래(`elif n == 'display_message':` `:276` 곁)에 `elif n == 'set_trigger_result': self.result = v(0)`를 더한다(지금은 이 연산을 만나면 `해석기에 없는 연산`으로 멈춘다).
  3. 시험: `test_core.py`에 새 함수 `callback_tests()`를 `multi_file_tests` 정의 뒤에 두고, `main()`의 `multi_file_tests()` 줄(`:549`) 바로 뒤에서 부른다.
     ```python
     def callback_tests():
         """원본 콜백에 넣는 연산(core_patch.window_ops·saved_ops)과 메인 화면 복귀 버튼의 자동 동기화 쓰기."""
         files = {}
         vm = VM(files)
         vm.run('pctf_initialize')
         for k in range(C.POOL):
             vm.names[POOL + k], vm.names[(POOL + k, 'pl')] = f'n{k}', f'n{k}s'
         D, local = tagged('trp', DATA), C.local
         pre = [(vm.o['store_script_param'], local(0), 1), (vm.o['store_script_param'], local(1), 2)]     # 원본 콜백의 앞머리(창 번호, 모드)
         ops = pre + C.window_ops(vm.o, D, vm.sid, tagged('party', 0), local(0), local(1))
         cases = [(C.WINDOW_PARTY, C.PWM_VIEW, C.LEAF_ON_VIEW)] + [(C.WINDOW_PARTY, m, C.LEAF_ON_EXCHANGE) for m in C.PWM_EXCHANGE]
         cases += [(C.WINDOW_PARTY, m, 0) for m in (2, 3, 4, 5)] + [(3, 0, 0), (3, 1, 0)]
         for no, mode, want in cases:
             vm.result, vm.slots[C.LEAF_VIEW] = None, 99
             vm.block(ops, 0, len(ops), {}, [no, mode])
             assert vm.slot(C.LEAF_VIEW) == want and vm.result == -1, ('부대 창 콜백', no, mode, vm.slot(C.LEAF_VIEW), vm.result)
         saved = C.saved_ops(vm.o, D, vm.sid)
         for off, dirty, wrote in ((1, 0, []), (0, 0, ['pctfindex', 'pctfshared']), (0, 1, [])):
             files.clear(); vm.msgs = []
             vm.slots[C.X_OFF], vm.slots[C.UI_E_DIRTY] = off, dirty
             vm.block(saved, 0, len(saved), {}, [])
             assert sorted(files) == wrote, ('게임 저장 콜백이 쓴 파일', off, dirty, sorted(files))
         WS, MAIN, TREES, CAMP = 0, 1, 2, 77
         files2 = {}
         vm = VM(files2)
         ctx = dict(data=D, pool=POOL, q=vm.q, sid=vm.sid, status_holder=tagged('trp', 3993))
         _, main_event, _, _ = C.build_core_screens(vm.o, ctx, MAIN, TREES, WS, tagged('menu', CAMP))
         _, sevent = C.with_status(vm.o, ctx, [], main_event)      # 실제 빌드처럼 상태 줄로 감싼 이벤트
         vm.run('pctf_initialize')
         for k in range(C.TREES + 11):
             vm.slots[C.UI_SCREEN_OV + k] = 100 + k
         for off, dirty, wrote in ((1, 0, []), (0, 0, ['pctfindex', 'pctfshared']), (0, 1, [])):
             files2.clear()
             vm.msgs, vm.opened, vm.closed, vm.menu = [], [], False, None
             vm.names[3993] = 'stale'
             vm.slots[C.X_OFF], vm.slots[C.UI_E_DIRTY] = off, dirty
             vm.trigger = 100 + C.S01_CAMP
             vm.block(sevent, 0, len(sevent), {}, [])
             assert sorted(files2) == wrote and vm.closed and vm.menu == CAMP and not vm.names[3993], \
                 ('메인 복귀 버튼', off, dirty, sorted(files2), vm.names.get(3993))
     ```
     상태 줄 보관 병종(3993)을 `ctx`에 주고 `C.with_status`로 감싸야 '보관 이름이 빈 글' 단정이 뜻을 가진다(`screen_tests` `:1563`의 `main_event`는 감싸지 않은 것이라 보관 병종을 건드리지 않는다).
- 미치는 곳: `:2281-2288`의 토큰 단정은 그대로 둔다(생성 결과 쪽 지킴이). `PCTF2-C04`가 이 함수의 두 반복에 알림 단정을 더하고 `saved_ops`에 문구 표 인자를 더한다. 지시서 2의 `R2-WC02`가 `with_status`의 이벤트 첫머리에 `c['data']`를 읽는 연산을 더하므로 위 `ctx`의 `data`는 빼지 않는다. 지시서 2에서 뒤 차례인 야영 메뉴 단위의 `V057`이 `screen_tests`의 이름 `CAMP`와 복귀 메뉴를 바꾼다 — 이 함수의 `CAMP`(임의 번호 77)도 그때 같은 이름으로 바꾸게 된다(값은 그대로). 같은 파일: 0-2.
- 통과 조건: `grep -c "^def callback_tests\|^    callback_tests()" "E:/Toybox's/MBB Toybox/tools/pctf/test_core.py"`가 2(지금 0), `grep -c "^def window_ops\|^def saved_ops" "E:/Toybox's/MBB Toybox/tools/pctf/core_patch.py"`가 2(지금 0), `test_core.py` 통과. 단정은 지금 동작을 지키는 지킴이다 — 확인: `saved_ops`의 `(o['eq'], local(0), 0)` 줄을 잠깐 지우고 돌리면 '게임 저장 콜백이 쓴 파일'이 `(1, 0)`에서 실패한다(확인 뒤 되돌린다). 생성 결과가 그대로인지는 `build_tests`(`:2242`)의 콜백 줄 토큰 단정과 지시서 끝의 전체 빌드에서 `scripts.txt`가 `build\final2\base`의 것과 견줘 이 단위의 다른 항목이 바꾼 줄 말고는 같음으로 본다.
- 게임 확인: 없음
- 세이브·번호: 해당 없음(시험과 코드 자리 옮김. 생성 결과 불변)

### PCTF2-C04 (중) 자동 동기화가 파일에 쓸 때도, 쓰지 못했을 때도 알림이 없다
- 묶음: 코드
- 원장·시나리오: `PCTF2-L14`, `PCTF2-G13`·`PCTF2-G18`·`PCTF2-G20`
- 지금: `tools/pctf/pctf_screens.py:462-465` 메인 화면의 복귀 버튼(`S01_CAMP`, 문구 `야영 메뉴로`)이 `X_OFF == 0`이면 `pctf_x_export X_FILE`을 부르고(`:463-464`) `reg0`을 보지 않은 채 메뉴로 간다(`:465`). 게임 저장 콜백(`PCTF2-T03` 뒤 `tools/pctf/core_patch.py`의 `saved_ops`)도 같다. `pctf_x_export`는 데이터 오류·편집 중이면 쓰지 않고 `reg0 = 0`을 돌려준다(`pctf_scripts.py:1259-1262`, `:1289`).
- 증거: `ev_vm.py`·`ev_x1.py` — `X_OFF=0`: 쓴 파일 `['pctfindex', 'pctfshared']`, 알림 `[]`. `X_OFF=0` + `UI_E_DIRTY=1`: 쓴 파일 `[]`, 알림 `[]`(기대: 저장하지 않았다는 알림). `X_OFF=1`: 쓴 파일 `[]`, 알림 `[]`(이것은 맞다).
- 바라는 동작: 복귀 버튼은 동기화가 켜져 있으면 `[이름] 파일에 저장했습니다` 또는 `데이터 오류가 있어 공용 파일에 저장하지 않았습니다` 한 줄을 띄운다. 게임 저장은 쓰지 못했을 때만 `병종 공방: 데이터 오류가 있어 공용 파일에 저장하지 않았습니다`를 띄운다(저장할 때마다 성공 알림을 띄우지 않는다). 동기화가 꺼져 있으면 지금처럼 아무것도 하지 않는다.
- 방법:
  1. 시험(먼저 넣는다): `PCTF2-T03`의 `callback_tests`에 더한다.
     - 게임 저장 반복: `saved = C.saved_ops(vm.o, D, vm.sid, vm.q)`로 바꾸고, 단정에 `vm.msgs == (['e_list'] if (off, dirty) == (0, 1) else [])`를 더한다.
     - 복귀 버튼 반복: 단정에 `vm.msgs == {(1, 0): [], (0, 0): ['x_saved'], (0, 1): ['x_not_saved']}[off, dirty]`를 더한다(보관 이름이 빈 글이라는 단정은 그대로 둔다 — 알림을 띄운 뒤 보관을 비우지 않으면 여기서 걸린다).
     - 함수 끝에 0-1의 지킴이: `assert len(C.QSTR) == 549 and list(C.QSTR)[-1] == 'x_nosel', ('문구 레코드 수와 끝이 그대로', len(C.QSTR))`와 `assert C.QSTR['e_list'] == '{!}병종 공방: 데이터 오류가 있어 공용 파일에 저장하지 않았습니다'`.
  2. `pctf_screens.py:463-464`의 `try_begin` 안: `call_script pctf_x_export, L(1)` 뒤에 `op('assign', L(55), reg(0))`(메인 화면 이벤트가 쓰는 지역 변수는 54 이하다 `ev_slot2.py`. 고치기 전에 이 이벤트 블록에 `L(55)`가 없는지 다시 본다), `op('call_script', sid['pctf_x_name'], L(1))`(`s3`에 파일 이름. 이 호출이 `reg0`을 바꾸므로 꼭 `L(55)`에 옮긴 뒤에), `op('try_begin'), op('eq', L(55), 1), op('display_message', q['x_saved']), op('else_try'), op('display_message', q['x_not_saved']), op('try_end')`.
  3. 같은 자리, 바깥 `try_end`(`:464`의 끝) 뒤·`presentation_set_duration`(`:465`) 앞에 보관 비우기: `op('str_store_string', 15, q['blank']), op('troop_set_name', c.get('status_holder', 0), 15)`. 까닭: 이 이벤트는 `with_status`(`tools/pctf/pctf_ui.py:24-27`)가 알림마다 상태 줄 보관 병종에 문구를 적는데, 여기서는 화면을 닫고 메뉴로 가므로 비우지 않으면 다음에 병종 공방을 열 때 옛 문구가 왼쪽 위에 뜬다. `with_status`가 보관에 적는 두 연산은 `display_message` 바로 뒤에 끼어들므로 이 비우기가 그 뒤에 온다. 보관 병종은 `pctf_ui.py:21`과 같은 `c.get('status_holder', 0)`이다(`core_patch.py:183`이 화면을 만들기 전에 넣는다).
  4. `core_patch.py`의 `saved_ops`: 넷째 인자 `q`(문구 표, `patch()`에서는 `:154-162`가 만든 `q`)를 더하고, `call_script pctf_x_export` 뒤·`try_end` 앞에 `(o['eq'], tagged('reg', 0), 0), (o['display_message'], q['e_list'])`를 더한다(`eq`가 거짓이면 `try_end`로 건너뛴다). `patch()`의 호출은 `saved_ops(o, ctx['data'], sid, q)`. 지도에서 뜨는 알림이라 문구 앞에 모드 이름을 둔다(`x_auto_loaded` `pctf_const.py:621`과 같은 꼴).
  5. `pctf_const.py:471` `e_list`의 값을 `{!}병종 공방: 데이터 오류가 있어 공용 파일에 저장하지 않았습니다`로 바꾸고 줄 끝에 0-1의 주석을 단다.
- 미치는 곳: `x_saved`(`pctf_const.py:618`)·`x_not_saved`(`:619`)는 값 그대로 다시 쓴다. `core_patch.py:284-285`의 '원본이 빈 스크립트인지' 검사와 `:289`의 쓰기는 그대로. 지시서 2에서 뒤 차례인 야영 메뉴 단위의 `V057`이 이 블록의 끝 줄(`:465`의 `jump_to_menu camp_menu`의 인자 이름)과 버튼 문구(`야영 메뉴로` → `뒤로`)를 다시 고친다 — 이 항목이 더한 연산은 그 앞에 그대로 남는다. 지시서 2의 외교 `V035`는 화면 이벤트의 알림에 색을 붙이지만(`pctf_ui.py:24-27`) 게임 저장 콜백은 화면 이벤트가 아니라 닿지 않는다. 같은 파일: 0-2.
- 통과 조건: 방법 1의 단정이 지금 코드에서 거짓(게임 저장 `(0, 1)`에서 알림 `[]`, 복귀 버튼 `(0, 0)`·`(0, 1)`에서 알림 `[]`, `C.QSTR['e_list']`가 `{!}트리 노드`), 방법 2~5 뒤 참. `test_core.py` 통과.
- 게임 확인: `PCTF2-G20`(동기화 끔)에서 메인 화면의 복귀 버튼과 게임 저장 뒤 알림이 **없음**을 본다(복귀 버튼의 글은 지시서 2 뒤에는 `뒤로`다). 동기화 켬 갈래(`PCTF2-G13`)는 `U13`·권한 분류기 때문에 게임에서 돌리지 않고(`build\final2\logs\G2_obs.md:456`) 시험으로 판정한다.
- 세이브·번호: 새 레코드 없음(`e_list` 내용만 바뀜, 번호 3712 그대로). 슬롯 쓰지 않음.

### PCTF2-T07 (하) 생성기와 도구가 설치된 게임 모듈을 고정 경로로 읽는다
- 묶음: 코드
- 원장·시나리오: `PCTF2-L06`·`PCTF2-L09`·`PCTF2-L11`, 없음
- 지금(`BLD-T05` 뒤): `tools/pctf/tree_cfg.py:28` `MODULE = r'E:\SteamLibrary\…\Prophesy of Pendor Complete'`, `:44` `Module.__init__(self, d=MODULE)`(기본값이 정의 때 굳는다), `:574` `m = Module()`. `tools/pctf/test_tree_cfg.py:23`은 `BLD-T05`가 `m = T.Module(sys.argv[1])`로 바꿨지만, 같은 시험이 불러오는 생성기는 그대로다 — `import build_orders as BO`(`:139` 부근)가 `tools/pctf/trees/build_phoenix12.py:285` `M = TC.Module()`을 실행해 설치된 게임을 읽는다(`build_orders.py:22` `M = P.M`). `tools/pctf/tree_audit.py:143`도 `TC.Module()`이다. 그래서 시험의 `m`(인자로 받은 폴더)과 생성기의 `M`(설치본)이 서로 다른 모듈이고, 설치본이 없으면 시험이 import에서 죽는다.
- 증거: `ev_tree.py` — `tree_cfg.MODULE = E:\SteamLibrary\…\Prophesy of Pendor Complete`, `Module.__init__` 기본값 고정. `ev_x2.py` — `tree_cfg.py --module <폴더> check <파일>`은 `--module`을 명령으로 읽어 사용법만 찍고 끝난다.
- 바라는 동작: 시험·생성기·도구가 한 모듈 폴더를 읽는다. 폴더는 환경 변수나 인수로 줄 수 있고, 주지 않으면 지금 경로(설치된 게임).
- 방법:
  1. `tree_cfg.py:28`을 `MODULE = os.environ.get('PCTF_MODULE_DIR') or r'E:\SteamLibrary\…'`로.
  2. `:44`를 `def __init__(self, d=None):`로 바꾸고 첫 줄에 `d = d or MODULE`(부를 때 전역을 읽게 한다 — 시험이 `T.MODULE`을 바꾸면 그 뒤에 만드는 `Module()`이 따라온다).
  3. `main`(`:570`) 첫머리: `argv = list(argv)` 뒤, 명령을 읽기 전에 `--module <폴더>`를 어디에 있든 떼어낸다(`if '--module' in argv: k = argv.index('--module'); mod = argv[k + 1]; del argv[k:k + 2]`, 없으면 `mod = None`). `:574`는 `m = Module(mod)`. 사용법 글(파일 머리의 `__doc__`)에 `--module <폴더>` 한 줄을 더한다.
  4. `test_tree_cfg.py`: `BLD-T05`가 넣은 `m = T.Module(sys.argv[1])` 바로 **앞**에 `T.MODULE = sys.argv[1]`(뒤에서 불러오는 생성기가 같은 폴더를 읽게). `import build_orders as BO` 뒤에 `expect('생성기와 시험이 같은 모듈 폴더를 읽음', os.path.normcase(os.path.abspath(BO.M.dir)) == os.path.normcase(os.path.abspath(m.dir)))`.
  5. `tools/pctf/trees/README.md`의 명령 블록(`:15-23`) 아래 설명에 "모듈 폴더는 환경 변수 `PCTF_MODULE_DIR` 또는 `tree_cfg.py`의 `--module <폴더>`로 바꾼다(기본은 설치된 게임). 생성기(`build_phoenix12.py`·`build_orders.py`)와 `tree_audit.py`는 환경 변수를 따른다" 한 줄을 더한다.
- 미치는 곳: `Module`을 만드는 곳은 위 넷(`tree_cfg.py:574`, `test_tree_cfg.py:23`, `build_phoenix12.py:285`, `tree_audit.py:143`)이다. `runall.sh`의 줄(`test_tree_cfg.py "$B/module"`)은 그대로 둔다. 같은 파일: 0-2(`tree_cfg.py`의 이 단위 첫 항목. 뒤 항목의 시험이 인자로 받은 폴더만 읽게 된다).
- 통과 조건: (가) `test_tree_cfg.py`(0-4의 명령) 출력에 `통과 생성기와 시험이 같은 모듈 폴더를 읽음`이 있다(방법 4의 `expect`만 넣고 돌리면 지금 코드에서는 `실패 …` — 생성기가 설치본을 읽는다). (나) `py -I -X utf8 "E:/Toybox's/MBB Toybox/tools/pctf/tree_cfg.py" --module "E:/Toybox's/MBB Toybox/build/final2/base/module" catalog < /dev/null`이 종료 코드 0으로 카탈로그를 찍는다(지금은 `--module`을 명령으로 읽어 사용법을 찍고 0이 아닌 코드로 끝난다). (다) `PCTF_MODULE_DIR`을 없는 폴더로 주고 `py -I -X utf8 "E:/Toybox's/MBB Toybox/tools/pctf/trees/build_phoenix12.py" < /dev/null`을 돌리면 파일을 쓰기 전에 파일 없음 오류로 끝난다(지금은 변수를 무시하고 설치본으로 돌아 `phoenix12.json`을 다시 쓴다 — 지금 코드에서 이 명령을 돌려 보지는 말 것).
- 게임 확인: 없음
- 세이브·번호: 해당 없음(도구)

### PCTF2-C06 (중) Root 없는 트리에서 안내 대신 `KeyError('_keys')`로 죽는다
- 묶음: 코드
- 원장·시나리오: `PCTF2-L11`·`PCTF2-L13`, 없음
- 지금: `tools/pctf/tree_cfg.py:208-210`이 `Root 없음`을 `errs`에 넣고 `continue`해 `:212` `tr['_keys'] = keys`를 건너뛰고, `:221` `keys = trees[t]['_keys']`가 그 키를 읽는다. `:212`는 입력 명세를 바꾼다(`_keys`가 남음). 시험 `tools/pctf/test_tree_cfg.py:57-64`는 `:40`의 `run(SPEC)`이 `SPEC`에 남긴 `_keys`가 `copy.deepcopy`로 따라와 통과한다.
- 증거: `ev_x2.py` — 한 번도 컴파일하지 않은 `SPEC` 꼴 명세에서 `nodes[1]['up'] = ['recruit']`(Root가 없어지는 고리) → `KeyError('_keys')`. `compile_spec` 뒤 명세가 그대로인지 → `False`(`['_keys']`가 생김).
- 바라는 동작: `명세 오류:\n  트리 <이름>: Root 없음`으로 끝나고, `compile_spec`은 입력 명세를 바꾸지 않는다.
- 방법:
  1. 시험(먼저 넣는다): `test_tree_cfg.py`에서 첫 컴파일 `errs, pol, d = run(SPEC)`(`:40`) **앞**에 — `before = copy.deepcopy(SPEC)`; `s = copy.deepcopy(SPEC)`(아직 `_keys`가 없는 갓 만든 사본); `s['trees'][0]['nodes'][1]['up'] = ['recruit']`; `try: T.compile_spec(s, m); hit = False` / `except SystemExit as e: hit = 'Root 없음' in str(e)` / `except KeyError: hit = False`; `expect('Root 없는 트리: 안내로 끝남(컴파일한 적 없는 명세)', hit)`. `:40` 바로 **뒤**에 `expect('compile_spec은 입력 명세를 바꾸지 않음', SPEC == before)`. (명세 파일 `trees/orders/dragon.json`으로 같은 시험을 하려면 고리를 만드는 것만으로는 안 된다 — 그 파일의 트리에는 `'root'` 키가 있어 `tr.pop('root', None)`도 해야 Root가 없어진다. 그래서 `SPEC`으로 한다.)
  2. `_keys`를 명세에 쓰지 않고 지역 목록에 둔다 — 반복 앞에 `tree_keys = []`, 반복 안에서 `continue` **앞에** `tree_keys.append(keys)`(Root가 없어도 넣는다)와 정상 흐름의 `:212` 자리에서 `tree_keys.append(keys)`(한 트리에 한 번만 들어가게), `:212`의 `tr['_keys'] = keys`를 지우고 `:221`을 `keys = tree_keys[t]`로.
- 미치는 곳: `_keys`를 읽는 곳은 `:212`·`:221`뿐이다(`grep -n _keys tools/pctf`). 기존 순환 시험(`:57-64`)은 그대로 둔다. 같은 파일: 0-2.
- 통과 조건: `test_tree_cfg.py`(0-4의 명령) 출력에 `통과 Root 없는 트리: 안내로 끝남(컴파일한 적 없는 명세)`와 `통과 compile_spec은 입력 명세를 바꾸지 않음`이 있다(방법 1만 넣은 지금 코드에서는 둘 다 `실패`).
- 게임 확인: 없음
- 세이브·번호: 해당 없음(도구)

### PCTF2-C08 (하) 명세의 모르는 키·값이 안내문 없는 예외로 끝난다
- 묶음: 코드
- 원장·시나리오: `PCTF2-L11`·`PCTF2-L13`, 없음
- 지금: `tools/pctf/tree_cfg.py:237` `TYPE_OF[nd.get('type', '신병')]`, `:242` `SLOT_KEYS[sk.replace(' ', '')]`, `:257` `STAT_OF[k]] = int(v)`, `:262` `int(nd[key])`, `:217` `next(...)`, `:209`·`:288` `tr['name']`·`trees[t]['name']`. 오류는 첫 예외에서 끝나 하나만 보인다.
- 증거: `ev_tree.py`·`ev_x2.py` — `KeyError('용기병')`(모르는 `type`), `KeyError('마법')`(모르는 능력치), `KeyError('망토')`(모르는 장비 칸), `wage: "abc"`·`upgrade_cost`·`recruit_cost`·`level`이 `"x"` → `ValueError`, 없는 트리 이름의 `active_tree` → `StopIteration()`, 트리 `name` 없음 → `KeyError('name')`, `nodes` 없음 → `KeyError('nodes')`, 병종 `key` 없음 → `KeyError('key')`. 모르는 `type`과 모르는 능력치를 함께 넣으면 첫 `KeyError('용기병')`에서 끝난다.
- 바라는 동작: 위 경우 모두 `명세 오류:` 아래에 병종 키(또는 트리 순번)와 틀린 값이 한 줄씩 나오고(`SystemExit`), 한 번에 여러 개를 모아 보여 준다.
- 방법:
  1. 시험(먼저 넣는다): `test_tree_cfg.py`의 범위 반복(`:85-94` 부근) 뒤에. 도우미 `def spec_error(edit):`를 둔다 — `s = copy.deepcopy(SPEC)`; `edit(s)`; `T.compile_spec(s, m)`을 불러 `SystemExit`이면 그 글을, 다른 예외면 `'예외 ' + type(e).__name__`을, 예외가 없으면 `''`을 돌려준다. `nd = lambda s: s['trees'][0]['nodes'][1]`. 경우와 글에 들어 있어야 하는 것(모두 `'명세 오류' in 글`이기도 해야 한다):
     - `nd(s)['type'] = '용기병'` → `용기병`
     - `nd(s)['stats']['마법'] = 5` → `마법`
     - `nd(s)['equip']['망토'] = 'itm_spear'` → `망토`
     - `nd(s)['wage'] = 'abc'` → `wage`와 `abc`
     - `s['recruit_cost'] = 'x'` → `recruit_cost`
     - `s['active_tree'] = '없는 트리'` → `없는 트리`
     - `del s['trees'][0]['name']` → `name`
     - `del s['trees'][0]['nodes']` → `nodes`
     - `del nd(s)['key']` → `key`
     - 둘을 한 번에(`type = '용기병'`과 `stats['마법'] = 5`) → `용기병`과 `마법`이 **둘 다**
     경우마다 `expect(f'명세 오류 안내: {<경우 이름>}', <조건>)`.
  2. 예외가 나는 자리마다 먼저 검사해 `errs.append`하고 그 값만 건너뛴다.
     - 트리: 반복 처음에 `name`이 글자가 아니면 `errs`에 `트리 #<순번>: name 없음`을 넣고, 이 함수 안의 메시지·`:288`은 `tr.get('name') or f'#{t + 1}'`을 쓴다. `nodes`가 목록이 아니면 `트리 <이름>: nodes 없음`을 넣고 그 트리를 빈 목록으로 다룬다. 병종에 `key`가 없으면 `트리 <이름>의 <순번>번째 병종: key 없음`을 넣고 그 병종을 건너뛴다.
     - `:237` 모르는 `type` → `<키>: 모르는 type <값>(쓸 수 있는 값: …)`.
     - `:242` 모르는 장비 칸 → `<키>: 모르는 장비 칸 <값>`.
     - `:257` 모르는 능력치 이름, 숫자가 아닌 값 → `<키>: 모르는 능력치 <이름>` / `<키>: <이름> 값 <값>은 정수가 아님`.
     - `:262`·`:186`·`:214` 숫자가 아닌 `upgrade_cost`·`wage`·`level`·`upgrade_xp`·`recruit_cost` → `<키>: <이름> 값 <값>은 정수가 아님`(`recruit_cost`는 키 없이 이름만).
     - `:217` 없는 트리 이름 → `active_tree: 트리 <이름> 없음`.
     - 건너뛴 값 때문에 뒤의 코드가 다른 예외로 죽지 않게 한다(예: 트리가 비면 `:208-210`의 Root 검사가 `Root 없음`을 하나 더 넣는 것은 괜찮다).
- 미치는 곳: 오류를 모아 던지는 자리는 `:275-276` 그대로. 같은 줄들을 `PCTF2-C09`가 범위 검사로 넓힌다(둘을 한 번에 고쳐도 된다. 그때도 두 항목의 시험은 각각 넣는다). 같은 파일: 0-2.
- 통과 조건: `test_tree_cfg.py`(0-4의 명령) 출력에 `통과 명세 오류 안내: …` 열 줄이 있다(방법 1만 넣은 지금 코드에서는 열 줄 모두 `실패` — 글이 `예외 KeyError`·`예외 ValueError`·`예외 StopIteration`이다).
- 게임 확인: 없음
- 세이브·번호: 해당 없음(도구)

### PCTF2-C09 (중) 능력치 값의 범위를 검사하지 않는다
- 묶음: 코드
- 원장·시나리오: `PCTF2-L11`·`PCTF2-L12`, 없음
- 지금: `tools/pctf/tree_cfg.py:256-257`이 `stats` 값을 그대로 `int(v)`로 받는다. `:215-218` `active_tree`는 숫자면 범위를 안 본다. `:266-272` `class`는 `isinstance(c, int)`만 봐 `True`(= 1)를 받는다. `:262`는 `int(62.9)`로 잘라 받는다. `check_shared`(`:306`)도 능력치 줄(`a<번호>`·`f<Pool>`)의 범위를 보지 않는다. 게임의 불러오기는 파일 값을 그대로 넣는다(`pctf_scripts.py:1307-1314`).
- 증거: `ev_tree.py` — 힘 99999·-5, 한손 무기 100000, 강타 99, `class: true`, `level: 62.9`, `active_tree: 99` 모두 `compile 통과, check_shared 오류 0건`.
- 바라는 동작: 게임 편집 화면이 받는 범위(`pctf_const.py:159-170`의 `STAT_ALL`: 속성 3~999, 숙련 0~999, 스킬 0~15) 밖의 값, 정수가 아닌 값, 1~트리 수 밖의 `active_tree`, 불리언 `class`를 `명세 오류`로 거부한다. 공용 파일 검사(`check`)는 같은 범위 밖 값을 경고로 알린다.
- 방법:
  1. `compile_spec` `:256-257`: `lo, hi = C.STAT_ALL[STAT_OF[k]][4:6]`, 값이 `bool`이거나 `int`가 아니거나 범위 밖이면 `errs`에 `<키>: <이름> <값>은 범위(<lo>~<hi>) 밖`.
  2. `:258-265`의 네 값: `bool`이거나 `int`가 아니면 `errs`(지금의 `int()` 잘라 받기를 없앤다).
  3. `:215-218`: `bool`이면 정수 검사보다 먼저 거부한다(`active_tree: true`가 1번 트리로 읽히지 않게). 숫자면 `1 <= a <= len(trees)`가 아닐 때 `errs`.
  3-1. `:186`(최상위)과 `:214`(트리별)의 `recruit_cost`: `bool`이거나 `int`가 아니거나 음수면 `errs`에 `recruit_cost 값 <값>은 정수가 아님`(음수는 `범위 밖`), 트리별은 앞에 `트리 <이름>: `. 지금의 `int()` 잘라 받기를 없앤다.
  4. `:269`: `isinstance(c, bool)`이면 거부.
  5. `check_shared`: `a<번호>`·`f<Pool>` 키의 값이 `STAT_ALL` 범위 밖이면 `warns`에 키 이름이 든 한 줄(예: `a0: 값 99999는 범위(3~999) 밖`. 게임은 손상으로 세지 않으므로 오류가 아니라 경고. `compile`·`install`은 경고도 허용하지 않는다 `:600`).
- 미치는 곳: 기존 명세는 걸리지 않는다(`ev_more.py`: `범위 밖 능력치: {}`, `active_tree`는 모두 1). 추출 → 재컴파일 시험(`test_tree_cfg.py:115-119`)은 추출이 정수를 내므로 그대로. 게임 쪽 불러오기(`pctf_scripts.py:1307-1314`)에 범위 자르기를 넣는 것은 판정에 없어 하지 않는다 — 손으로 고친 공용 파일의 값은 게임이 그대로 넣는다. 같은 파일: 0-2(`PCTF2-C08` 다음).
- 통과 조건: `test_tree_cfg.py`에서 `PCTF2-C08`의 블록 뒤에(같은 도우미 `spec_error`·`nd`) 열두 경우를 먼저 넣는다 — `nd(s)['stats']['힘'] = 99999` → 글에 `범위`; `nd(s)['stats']['힘'] = -5` → `범위`; `nd(s)['stats']['한손 무기'] = 100000` → `범위`; `nd(s)['stats']['강타'] = 99` → `범위`; `nd(s)['class'] = True` → `class`; `nd(s)['level'] = 62.9` → `정수`; `s['active_tree'] = 99` → `active_tree`; `s['active_tree'] = True` → `active_tree`; `s['recruit_cost'] = 1.5` → `정수`; `s['recruit_cost'] = True` → `정수`; `s['trees'][0]['recruit_cost'] = 1.5` → `정수`; `s['trees'][0]['recruit_cost'] = True` → `정수`. 경우마다 `expect(f'범위 검사: {<경우 이름>}', '명세 오류' in <글> and <낱말> in <글>)`. 공용 파일 쪽: `chk = dict(run(SPEC)[2]); chk['a0'] = 99999; w = []; T.check_shared(chk, m, w); expect('공용 파일 검사: 범위 밖 능력치 경고', any('a0' in x for x in w))`. `test_tree_cfg.py`(0-4의 명령) 출력에 `통과 범위 검사: …` 열두 줄과 `통과 공용 파일 검사: 범위 밖 능력치 경고`가 있다(시험만 넣은 지금 코드에서는 열세 줄 모두 `실패` — 열두 값이 모두 컴파일을 통과해 글이 비고, 경고는 0줄이다).
- 게임 확인: 없음
- 세이브·번호: 해당 없음(도구)

### PCTF2-C07 (중) 컴파일 때의 장비 요구치 경고가 접두사 가산을 놓친다
- 묶음: 코드
- 원장·시나리오: `PCTF2-L11`, 없음
- 지금: `tools/pctf/tree_cfg.py:402-413` `check_requirements(spec, m)`가 명세의 병종을 그대로 `TA.audit_node`에 넘긴다(`:410`). `tools/pctf/tree_audit.py:77`이 `@` 뒤 글자를 떼어 `:80` `IMOD_REQ.get(imod, 0)`(영문 접두사 이름 키, `:45`)으로 찾으므로 명세 표기 `@최고`·`@티어`·한국어 접두사는 가산 0이다. `tree_audit.py:59-67` `load_trees`는 컴파일 → 추출한 병종(영문 접두사)을 쓴다. `tree_cfg.py`에는 `import copy`가 없다.
- 증거: `ev_tree.py`·`ev_x2.py` — `trees/orders/dragon.json`의 `고룡 근위대`(키 `Ninf7`, 힘 54, `무기4` `itm_Net_anger_Hercules@최고`)의 힘을 35로 두면 `check_requirements`의 C6은 `Ninf7(고룡 근위대): C6 뒤랑달 요구 힘 38 > 35` 한 줄. 아래 방법 2의 셈(컴파일 → 추출한 병종을 검사)으로는 두 줄(`정화의 분노 미늘창 요구 힘 39 > 35`가 더 나온다 — 미늘창 35 + 접두사 4). 손대지 않은 `dragon.json`은 두 셈 모두 경고 0.
- 바라는 동작: `compile`·`install`의 요구치 경고가 `tree_audit.py`와 같은 결과를 낸다.
- 방법:
  1. 시험(먼저 넣는다): `test_tree_cfg.py`의 방패 스킬 경고 시험(`:108-113`) 뒤에 — `dg = json.load(open(os.path.join(HERE, 'trees', 'orders', 'dragon.json'), encoding='utf-8'))`; `nd = next(n for tr in dg['trees'] for n in tr['nodes'] if n['key'] == 'Ninf7')`; `nd['stats']['힘'] = 35`; `c6 = [x for x in T.check_requirements(dg, m) if ' C6 ' in x]`; `expect(f'요구치 경고가 접두사 가산을 셈(C6 {len(c6)}줄)', len(c6) == 2 and all(x.startswith('Ninf7(') for x in c6))`.
  2. `check_requirements(spec, m, d=None, plan=None)`로 인수 둘을 더한다(기본값이 있어 기존 호출 `test_tree_cfg.py:111-113`은 그대로). 둘 중 하나라도 `None`이면 `d, plan = compile_spec(spec, m)`으로 만든다(`PCTF2-C06` 뒤에는 `compile_spec`이 입력을 바꾸지 않으므로 사본을 뜰 필요가 없다). `plan`의 항목은 `(트리 순번, 명세의 병종, Pool 번호)`다 — `by_pool = {p: nd for t, nd, p in plan}`. `extract(d, m)['trees']`의 병종(`nd2`, `pool` 키가 Pool 번호)마다 `src = by_pool[nd2['pool']]`을 찾아, `src`에 `equip`과 `stats`가 있을 때만(지금의 `:409` 조건 그대로) `TA.audit_node(nd2, m, det)`로 검사한다. 메시지는 지금 꼴 그대로 원래 명세의 키·이름으로: `f"{src['key']}({src.get('name', '')}): {c} {msg}"`, C1~C6만.
  3. `main`의 호출(`:605`)은 이미 가진 값을 넘긴다: `check_requirements(spec, m, d, plan)`.
- 미치는 곳: `tree_audit.py:70` `audit_node`는 건드리지 않는다. `test_tree_cfg.py:108-113`의 방패 스킬 경고 시험(방패 스킬 0이면 C4, 15면 없음)은 그대로 통과해야 한다(방법 2의 셈으로도 C4가 나오는 것을 `ev_x2.py`로 확인했다). 같은 파일: 0-2(`PCTF2-C06` 뒤).
- 통과 조건: `test_tree_cfg.py`(0-4의 명령) 출력에 `통과 요구치 경고가 접두사 가산을 셈(C6 2줄)`이 있다(방법 1만 넣은 지금 코드에서는 `실패 요구치 경고가 접두사 가산을 셈(C6 1줄)`).
- 게임 확인: 없음
- 세이브·번호: 해당 없음(도구)

### PCTF2-T05 (중) `tree_cfg.py`의 `main`을 부르는 시험이 없다
- 묶음: 코드
- 원장·시나리오: `PCTF2-L13`, 없음
- 지금(`PCTF2-T07` 뒤): `tools/pctf/test_tree_cfg.py`에 `T.main` 호출이 없다(`grep -c "T.main" tools/pctf/test_tree_cfg.py` 0). `compile`·`install`·`check`·`extract` 명령의 자리 거부·겹침·목록 합치기·쓰기 실패 안내가 모두 시험 밖이다. `main(argv)`(`tools/pctf/tree_cfg.py:570`)은 부를 때마다 모듈을 새로 읽는다(`:574`).
- 증거: 위 `grep`. `ev_x2.py`(임시 폴더에서 `main`을 직접 부름, 끝에 지움): `install` 자리 0·30 → `SystemExit('…설치 자리는 1~29…')`이고 `OUT_DIR`이 생기지 않음; 같은 자리 명세 둘 → `자리 3이 겹친다`; WSE 폴더의 목록 `{'f5': '기존'}` + 자리 3 `install` → WSE와 준비 폴더의 목록이 둘 다 `{'f3': 'x', 'f5': '기존'}`; `extract` → 다시 `compile`한 결과가 처음 파일과 같음.
- 바라는 동작: 임시 폴더에서 `main`을 불러 명령별 동작을 단정하는 뼈대가 있고, 뒤의 코드 항목(`PCTF2-C17`·`C10`·`C16`·`C11`·`C18`·`X01`·`D04`)이 자기 단정을 여기에 먼저 넣고 고친다. 저장소의 `build/pctf_tree`와 사용자의 WSE 폴더는 건드리지 않는다.
- 방법:
  1. `tree_cfg.py`: `def main(argv, m=None):`로 선택 인수를 더하고 `:574`를 `m = m or Module(mod)`로(`mod`는 `PCTF2-T07`이 뗀 `--module` 폴더). `__main__` 호출(`:657-659`)은 그대로.
  2. `test_tree_cfg.py` 끝, 결과를 찍는 줄(`:209` 부근의 `print('모두 통과' …)`) **앞**에 블록을 둔다. 파일 머리에 `import contextlib, io, tempfile, shutil`을 더한다.
     ```python
     # tree_cfg.main: 임시 폴더에서만 쓴다(저장소의 build/pctf_tree와 사용자의 WSE 폴더는 건드리지 않는다)
     def cli(*args):
         """main을 불러 (종료 코드, 출력)을 준다. 0 정상, 글로 끝나면 1(글은 출력 뒤에 붙임), 그 밖의 예외는 -1."""
         buf = io.StringIO()
         try:
             with contextlib.redirect_stdout(buf):
                 T.main(['tree_cfg.py', *[str(a) for a in args]], m)
             return 0, buf.getvalue()
         except SystemExit as e:
             if e.code is None or isinstance(e.code, int):
                 return e.code or 0, buf.getvalue()
             return 1, buf.getvalue() + str(e.code)
         except Exception as e:      # 안내 없는 예외는 결함이다
             return -1, buf.getvalue() + repr(e)

     tmp = tempfile.mkdtemp(prefix='pctf_cli_')
     keep_dirs, keep_cwd = (T.OUT_DIR, T.WSE_DIR), os.getcwd()
     try:
         case_no = [0]

         def fresh(index=None):
             """경우마다 새 준비 폴더(OUT_DIR)와 새 WSE 폴더. index를 주면 그 목록 파일을 미리 둔다."""
             case_no[0] += 1
             T.OUT_DIR = os.path.join(tmp, f'out{case_no[0]}')
             T.WSE_DIR = os.path.join(tmp, f'wse{case_no[0]}')
             os.makedirs(T.WSE_DIR)
             if index is not None:
                 json.dump(index, open(os.path.join(T.WSE_DIR, 'pctfindex.json'), 'w', encoding='utf-8'), ensure_ascii=False)
             return T.OUT_DIR, T.WSE_DIR

         def spec_file(name, slot=3, edit=None):
             s = copy.deepcopy(SPEC)
             s['file'] = {'slot': slot, 'name': name}
             if edit:
                 edit(s)
             p = os.path.join(tmp, f'{name}_{slot}.json')
             json.dump(s, open(p, 'w', encoding='utf-8'), ensure_ascii=False)
             return p

         # (지킴이) 자리 0·30 거부, 겹침, 목록 합치기, 추출 -> 재컴파일
         for slot in (0, 30):
             out, wse = fresh()
             code, text = cli('install', spec_file('x', slot))
             expect(f'install 자리 {slot}: 거부', code == 1 and '설치 자리' in text and not os.path.exists(out))
         out, wse = fresh()
         code, text = cli('install', spec_file('x', 3), spec_file('y', 3))
         expect('install 같은 자리 둘: 겹친다', code == 1 and '겹친다' in text)
         out, wse = fresh({'f5': '기존'})
         code, text = cli('install', spec_file('x', 3))
         both = [json.load(open(os.path.join(p, 'pctfindex.json'), encoding='utf-8')) for p in (wse, os.path.join(out, 'install'))]
         expect('install 목록 합치기(WSE와 준비 폴더)', code == 0 and both == [{'f3': 'x', 'f5': '기존'}] * 2)
         made, back = os.path.join(out, 'pctfshared3.json'), os.path.join(tmp, 'back.json')
         code, text = cli('extract', made, back)
         ex2 = json.load(open(back, encoding='utf-8'))
         ex2['tier_rules'], ex2['tier_order'] = SPEC['tier_rules'], SPEC['tier_order']
         d3, _ = T.compile_spec(ex2, m)
         expect('extract -> 재컴파일 = 쓴 파일', code == 0 and {k: str(v) for k, v in d3.items()} == {k: str(v) for k, v in T.load_shared(made).items()})
         # (뒤 항목이 여기에 자기 단정을 더한다: PCTF2-C17, C10, C16, C11, C18, X01, D04)
     finally:
         T.OUT_DIR, T.WSE_DIR = keep_dirs
         os.chdir(keep_cwd)
         shutil.rmtree(tmp, ignore_errors=True)
     ```
     `extract <파일> <출력>`(`tree_cfg.py:645-653`)이 쓰는 명세의 `file`은 `{'slot': 0, 'name': '추출'}`이지만 자리와 이름은 컴파일한 값(`d`)에 들지 않으므로 그대로 견줄 수 있다(`ev_x2.py`로 확인: 같음). `tier_rules`·`tier_order`를 채우는 것은 기존 시험 `:115-119`와 같은 꼴이다.
- 미치는 곳: `T.OUT_DIR`·`T.WSE_DIR`은 `main`이 부를 때 읽는 모듈 전역이라(`:28-30`) 시험이 바꾸면 그대로 듣는다. `cli`·`fresh`·`spec_file`은 뒤 항목들이 쓴다. 같은 파일: 0-2(`PCTF2-C07` 다음, `PCTF2-C17` 앞).
- 통과 조건: `grep -c "T.main" "E:/Toybox's/MBB Toybox/tools/pctf/test_tree_cfg.py"`가 1 이상(지금 0). `test_tree_cfg.py`(0-4의 명령) 출력에 `통과 install 자리 0: 거부`, `통과 install 자리 30: 거부`, `통과 install 같은 자리 둘: 겹친다`, `통과 install 목록 합치기(WSE와 준비 폴더)`, `통과 extract -> 재컴파일 = 쓴 파일` 다섯 줄이 있다(지금 0줄). 다섯은 지금 동작을 지키는 지킴이다. 실행 전후로 `git -C "E:/Toybox's/MBB Toybox" status --short`와 `ls "E:/Toybox's/MBB Toybox/build/pctf_tree"`의 결과가 같다(시험이 임시 폴더 밖에 쓰지 않는다).
- 게임 확인: 없음
- 세이브·번호: 해당 없음(시험)

### PCTF2-C17 (하) `compile` 출력 경로에 폴더 없는 파일 이름을 주면 실패한다
- 묶음: 코드
- 원장·시나리오: `PCTF2-L13`, 없음
- 지금: `tools/pctf/tree_cfg.py:548` `os.makedirs(os.path.dirname(path), exist_ok=True)` — 폴더 없는 이름이면 `dirname`이 빈 글이다.
- 증거: `ev_tree.py`·`ev_x2.py` — `os.makedirs(os.path.dirname('out.json'), exist_ok=True)` → `FileNotFoundError([WinError 3] … '')`.
- 바라는 동작: `compile <명세> out.json`이 지금 폴더에 쓴다.
- 방법:
  1. 시험(먼저 넣는다): `PCTF2-T05`의 블록(`try:` 안, 주석 '뒤 항목이 여기에' 자리)에 — `out, wse = fresh()`; `os.chdir(tmp)`; `code, text = cli('compile', spec_file('x', 3), 'c17.json')`; `os.chdir(keep_cwd)`; `expect('compile 폴더 없는 출력 이름', code == 0 and os.path.exists(os.path.join(tmp, 'c17.json')))`.
  2. `:548`을 `dn = os.path.dirname(path)` 뒤 `if dn:`일 때만 `os.makedirs`로.
- 미치는 곳: `write_shared`를 부르는 곳(`:598`·`:618`·`:619`·`:622`·`:623`)은 그대로. 같은 파일: 0-2.
- 통과 조건: `test_tree_cfg.py`(0-4의 명령) 출력에 `통과 compile 폴더 없는 출력 이름`이 있다(방법 1만 넣은 지금 코드에서는 `실패` — 코드 -1, 글에 `FileNotFoundError`).
- 게임 확인: 없음
- 세이브·번호: 해당 없음(도구)

### PCTF2-C10 (하) `compile`·`install`이 검사 전에 파일을 쓰고, 자리 범위는 `install`만 본다
- 묶음: 코드
- 원장·시나리오: `PCTF2-L13`, 없음
- 지금: `tools/pctf/tree_cfg.py:598` `write_shared(d, out)`이 `:600-601`의 검사보다 앞이다. 검사에 실패하면 `:608-609`에서 끝나지만 파일은 남는다. `:592-593` 자리 검사는 `cmd == 'install'`일 때만 한다.
- 증거: `ev_x2.py` — 장비 정책에 걸리는 명세의 `compile` → 종료 코드 1인데 `OUT_DIR`에 파일이 남음. `compile` 자리 30 → 코드 0·`pctfshared30.json`, 자리 -1 → 코드 0·`pctfshared-1.json`, 자리 0 → `pctfshared.json`(이것은 맞다).
- 바라는 동작: 검사를 통과한 명세만 파일이 된다. `compile`은 자리 0~29, `install`은 1~29만 받는다.
- 방법:
  1. 시험(먼저 넣는다): `PCTF2-T05`의 블록에.
     - 정책에 걸리게 하는 고침(아래 `PCTF2-C16`도 쓴다): `def bad_edit(s): s['trees'][0]['nodes'][1]['equip']['머리'] = 'itm_nasal_helmet'`(`ev_x2.py`에서 이 고침으로 `검사(장비 정책)`에 줄이 나오고 게임 규칙 오류는 없음을 확인했다).
     - `out, wse = fresh()`; `code, text = cli('compile', spec_file('bad', 7, edit=bad_edit))`; `expect('compile 정책 위반: 파일을 남기지 않음', code == 1 and not os.path.exists(os.path.join(out, 'pctfshared7.json')))`.
     - `for slot in (30, -1):` `out, wse = fresh()`; `code, text = cli('compile', spec_file('x', slot))`; `expect(f'compile 자리 {slot}: 거부', code == 1 and not os.path.exists(out))`.
     - `out, wse = fresh()`; `code, text = cli('compile', spec_file('x', 0))`; `expect('compile 자리 0: 받음', code == 0 and os.path.exists(os.path.join(out, 'pctfshared.json')))`(지킴이).
     - `out, wse = fresh()`; `code, text = cli('compile', spec_file('x', 3))`; `dd, _ = T.compile_spec(json.load(open(spec_file('x', 3), encoding='utf-8')), m)`; `expect('compile 쓴 파일 = 검사한 값', {k: str(v) for k, v in T.load_shared(os.path.join(out, 'pctfshared3.json')).items()} == {k: str(v) for k, v in dd.items()})`(지킴이: 쓰기를 검사 뒤로 옮겨도 파일 내용이 같다).
  2. `:598`의 쓰기를 `:608-609` 뒤(`built.append` 앞)로 옮기고, 검사는 메모리의 `d`로 한다 — `chk = {k: (int(v) if isinstance(v, int) else v) for k, v in d.items()}`(시험의 `run()` `test_tree_cfg.py:27-31`과 같은 꼴)로 `check_shared(chk, m, warns)`·`check_policy(spec, chk, m, plan)`. 출력 줄 `작성: …`은 쓴 뒤에 찍는다.
  3. `:592-593`을 `if not (0 if cmd == 'compile' else 1) <= slot < C.X_FILES`로 넓히고 메시지를 명령에 맞게(`compile`: `자리는 0~29`, `install`: 지금 글 그대로 — `설치 자리`라는 낱말을 `PCTF2-T05`의 지킴이가 본다). 이 검사는 `compile_spec` 바로 뒤, 쓰기 앞에 그대로 둔다.
- 미치는 곳: 파일로 쓴 뒤 다시 읽어 검사하던 것(`load_shared(out)`)이 없어진다 — 쓴 파일 = 검사한 값임은 방법 1의 넷째 단정이 지킨다. 같은 파일: 0-2.
- 통과 조건: `test_tree_cfg.py`(0-4의 명령) 출력에 `통과 compile 정책 위반: 파일을 남기지 않음`, `통과 compile 자리 30: 거부`, `통과 compile 자리 -1: 거부`, `통과 compile 자리 0: 받음`, `통과 compile 쓴 파일 = 검사한 값`이 있다(방법 1만 넣은 지금 코드에서는 앞의 셋이 `실패` — 파일이 남고, 자리 30·-1은 코드 0).
- 게임 확인: 없음
- 세이브·번호: 해당 없음(도구)

### PCTF2-C16 (하) `tree_cfg.py check`가 오류를 찍고도 종료 코드 0이다
- 묶음: 코드
- 원장·시나리오: `PCTF2-L13`, 없음
- 지금: `tools/pctf/tree_cfg.py:629-641` — 오류를 찍고(`:633`·`:640`) `return`한다.
- 증거: `ev_x2.py` — 표식(`magic`)을 뺀 파일로 `check` → 코드 0, 출력 `검사(게임 규칙): …`에 오류. 장비 정책에 걸리는 명세로 만든 파일과 그 명세로 `check <파일> <명세>` → 코드 0(멀쩡한 파일에 걸리는 명세를 주면 `검사(장비 정책): 통과`가 나오므로, 정책 갈래는 걸리는 명세로 **만든 파일**이 있어야 시험된다).
- 바라는 동작: 게임 규칙 오류나 장비 정책 오류가 있으면 종료 코드 1. 경고만 있으면 0.
- 방법:
  1. 시험(먼저 넣는다): `PCTF2-T05`의 블록에 — `out, wse = fresh()`; `cli('compile', spec_file('x', 3))`; `good = os.path.join(out, 'pctfshared3.json')`.
     - 표식 없는 파일: `dd = {k: v for k, v in T.load_shared(good).items() if k != 'magic'}`(표식 키. `check_shared`가 `tree_cfg.py:310`에서 본다); `T.write_shared(dd, os.path.join(tmp, 'nomagic.json'))` → `expect('check 게임 규칙 오류: 코드 1', cli('check', os.path.join(tmp, 'nomagic.json'))[0] == 1)`.
     - 정책 오류: `bp = spec_file('bad', 7, edit=bad_edit)`(`PCTF2-C10`이 둔 `bad_edit`); `T.write_shared(T.compile_spec(json.load(open(bp, encoding='utf-8')), m)[0], os.path.join(tmp, 'badpol.json'))` → `expect('check 장비 정책 오류: 코드 1', cli('check', os.path.join(tmp, 'badpol.json'), bp)[0] == 1)`.
     - 멀쩡한 쌍: `expect('check 멀쩡한 파일: 코드 0', cli('check', good, spec_file('x', 3))[0] == 0)`(지킴이).
  2. `:641`의 `return` 앞에서 `errs`(와 명세를 준 경우 `pol`)가 있으면 `raise SystemExit(1)`.
- 미치는 곳: 같은 파일: 0-2.
- 통과 조건: `test_tree_cfg.py`(0-4의 명령) 출력에 `통과 check 게임 규칙 오류: 코드 1`, `통과 check 장비 정책 오류: 코드 1`, `통과 check 멀쩡한 파일: 코드 0`이 있다(방법 1만 넣은 지금 코드에서는 앞의 둘이 `실패` — 코드 0).
- 게임 확인: 없음
- 세이브·번호: 해당 없음(도구)

### PCTF2-C11 (중) `install`이 목록을 못 찾으면 알림 없이 빈 목록에서 시작한다
- 묶음: 코드
- 원장·시나리오: `PCTF2-L13`, `PCTF2-G19`
- 지금: `tools/pctf/tree_cfg.py:29` `WSE_DIR`이 고정 경로(`%USERPROFILE%\OneDrive\문서\…`)이고 명령줄로 바꿀 수 없다. `:612-613` `ix = json.load(…) if os.path.exists(ix_path) else {}`, `:614-615`에서 이번 자리 이름을 덮고, `:619`가 그 목록을 준비 폴더에 쓴다. `write_shared`(`:548`)가 폴더를 만들므로 WSE 폴더가 없어도 그 경로에 새로 만들어 쓴다.
- 증거: `ev_x2.py` — WSE 폴더가 없는 경로 → 코드 0이고 폴더를 만들어 씀; 목록 파일 없음 → 코드 0·알림 없음; 목록 `{'f3': '옛 이름'}`에 자리 3 `install` → 알림 없음; 목록에 없는 자리의 파일이 폴더에 있음 → 알림 없음; `install --wse <폴더> <명세>` → `FileNotFoundError: '--wse'`.
- 바라는 동작: WSE 폴더가 없으면 아무것도 쓰지 않고 멈추며 폴더를 주는 법을 알린다. 폴더는 있는데 목록 파일이 없으면 새로 만든다고 알리고 계속한다. 이번에 덮는 자리의 목록 이름이 다르거나, 목록에 없는 파일을 덮게 되면 알린다. WSE 폴더는 `--wse <폴더>`로 바꿀 수 있다.
- 방법:
  1. 시험(먼저 넣는다): `PCTF2-T05`의 블록에.
     - ① `out, wse = fresh()`; `shutil.rmtree(wse)`; `code, text = cli('install', spec_file('x', 3))`; `expect('install WSE 폴더 없음: 쓰지 않고 멈춤', code == 1 and 'WSE 폴더가 없다' in text and not os.path.exists(wse) and not os.path.exists(os.path.join(out, 'install')))`.
     - ② `out, wse = fresh()`(목록 없음); `code, text = cli('install', spec_file('x', 3))`; `expect('install 목록 없음: 알리고 새로 만듦', code == 0 and '목록 파일이 없어 새로 만든다' in text and os.path.exists(os.path.join(wse, 'pctfindex.json')))`.
     - ③ `out, wse = fresh({'f3': '옛 이름'})`; `code, text = cli('install', spec_file('x', 3))`; `expect('install 목록 이름 바뀜: 알림', code == 0 and "'옛 이름' -> 'x'" in text)`.
     - ④ `out, wse = fresh({'f5': '기존'})`; `open(os.path.join(wse, 'pctfshared3.json'), 'w').write('{}')`; `code, text = cli('install', spec_file('x', 3))`; `expect('install 목록에 없는 파일: 알림', code == 0 and '목록에 없는 파일이 있다(덮어씀)' in text)`.
     - ⑤ `out, wse = fresh()`; `other = os.path.join(tmp, 'wse_arg'); os.makedirs(other)`; `code1, _ = cli('install', '--wse', other, spec_file('x', 3))`; `code2, _ = cli('install', spec_file('y', 5), '--wse', other)`; `expect('install --wse: 준 폴더에 씀(앞뒤 어디에 두든)', code1 == 0 and code2 == 0 and os.path.exists(os.path.join(other, 'pctfshared3.json')) and os.path.exists(os.path.join(other, 'pctfshared5.json')) and not os.path.exists(os.path.join(wse, 'pctfshared3.json')))`.
  2. `main` 첫머리(`PCTF2-T07`이 `--module`을 떼는 자리 바로 뒤, 명령·인수를 나누기 **앞**)에서 `--wse <폴더>`를 어디에 있든 떼어낸다 — `wse = WSE_DIR`; `if '--wse' in argv: k = argv.index('--wse'); wse = argv[k + 1]; del argv[k:k + 2]`. 아래 `install` 블록의 `WSE_DIR`(`:612`·`:622`·`:624`)을 모두 `wse`로 바꾼다. 떼는 것이 `specs`(`:586`)와 `PCTF2-D04`의 별표 풀기보다 앞이어야 폴더 이름이 명세로 읽히지 않는다. 사용법 글(`__doc__`)에 `install [--wse <폴더>] <명세> …` 한 줄.
  3. `install`이면 **컴파일 반복(`:588`) 앞**에서 `if not os.path.isdir(wse): raise SystemExit(f'WSE 폴더가 없다: {wse}. --wse <폴더>로 준다')`. 반복 앞이라 `OUT_DIR`에도 준비 폴더에도 쓰지 않는다(빠진 목록이 복사되는 것을 막는다).
  4. `:612-613`: 폴더는 있고 `pctfindex.json`이 없으면 `경고: 목록 파일이 없어 새로 만든다(<경로>)`를 찍고 빈 목록으로 계속.
  5. `:614-615`에서 자리마다 — `ix.get(f'f{slot}')`이 있고 새 이름과 다르면 `경고: 자리 <n>의 목록 이름 '<옛>' -> '<새>'`. 목록에는 그 키가 없는데 `os.path.exists(os.path.join(wse, fname))`이면 `경고: 자리 <n>에 목록에 없는 파일이 있다(덮어씀)`.
- 미치는 곳: 준비 폴더 쓰기(`:616-619`)와 WSE 쓰기(`:620-627`)의 순서는 그대로. `tools/pctf/trees/README.md:28`의 안내는 그대로 참. `PCTF2-T05`의 지킴이(목록 합치기)는 `fresh()`가 WSE 폴더를 만들어 두므로 그대로 통과한다. 같은 파일: 0-2(`PCTF2-C18`·`PCTF2-X01`이 같은 블록을 이어서 고친다).
- 통과 조건: `test_tree_cfg.py`(0-4의 명령) 출력에 `통과 install WSE 폴더 없음: 쓰지 않고 멈춤`, `통과 install 목록 없음: 알리고 새로 만듦`, `통과 install 목록 이름 바뀜: 알림`, `통과 install 목록에 없는 파일: 알림`, `통과 install --wse: 준 폴더에 씀(앞뒤 어디에 두든)` 다섯 줄이 있다(방법 1만 넣은 지금 코드에서는 다섯 줄 모두 `실패` — ①은 코드 0이고 폴더를 만들어 쓴다, ②~④는 알림 글이 없다, ⑤는 코드 -1).
- 게임 확인: `PCTF2-G19` ①(준비본과 WSE 폴더의 같은 이름 파일 해시 대조, 읽기만)을 검수 세션이 설치 뒤에 다시 돈다.
- 세이브·번호: 해당 없음(도구)

### PCTF2-C18 (하) 여러 파일 `install`이 도중에 실패해도 종료 코드 0이다
- 묶음: 코드
- 원장·시나리오: `PCTF2-L13`, 없음
- 지금(`PCTF2-C11` 뒤): `tools/pctf/tree_cfg.py:620-627` — `OSError`를 잡아 안내만 찍고 `:628`에서 `return`한다. 공용 파일을 차례로 쓰고 목록을 맨 뒤에 쓰므로(`:621-623`) 중간에 막히면 앞의 파일만 바뀐다.
- 증거: `ev_x2.py` — WSE 폴더(있는 폴더) 안에 `pctfshared4.json`이라는 **폴더**를 미리 두고 자리 3·4 명세를 한 번에 `install` → 코드 0, 출력에 `WSE 폴더 쓰기 실패`, 준비 폴더에는 세 파일(공용 파일 둘과 목록)이 있음. (WSE 폴더 자체가 없는 경우는 `PCTF2-C11`이 먼저 멈추므로 이 갈래에 오지 않는다. 그래서 '쓰다가 막힘'은 폴더는 있고 한 파일만 못 쓰는 꼴로 만든다.)
- 바라는 동작: WSE 폴더에 다 쓰지 못하면 종료 코드 1이고, 공용 파일 몇 개 가운데 몇 개를 썼는지와 준비 폴더 위치를 알린다.
- 방법:
  1. 시험(먼저 넣는다): `PCTF2-T05`의 블록에 — `out, wse = fresh()`; `os.makedirs(os.path.join(wse, 'pctfshared4.json'))`; `code, text = cli('install', spec_file('x', 3), spec_file('y', 4))`; `expect('install 쓰다가 막힘: 코드 1과 쓴 수', code == 1 and 'WSE 폴더 쓰기 실패' in text and '1 / 2' in text and sorted(os.listdir(os.path.join(out, 'install'))) == ['pctfindex.json', 'pctfshared3.json', 'pctfshared4.json'] and not os.path.exists(os.path.join(wse, 'pctfindex.json')))`.
  2. `:620-627`에서 쓴 공용 파일 수를 센다(`done = 0`, 파일 하나를 쓸 때마다 1 더함. 목록 파일은 세지 않는다). `except OSError` 안에서 `WSE 폴더 쓰기 실패: <오류> (공용 파일 <done> / <len(built)>개를 썼다. 목록은 쓰지 않았다)`와 준비 폴더 안내를 찍은 뒤 `raise SystemExit(1)`. 한 개도 못 쓴 경우(문서 폴더 쓰기가 막힌 PC의 보통 경우)도 1이다 — 준비 폴더를 복사해야 끝나는 상태이므로 '끝나지 않음'으로 알린다.
- 미치는 곳: `tools/pctf/trees/README.md:20`의 주석(`막히면 build/pctf_tree/install에 준비`)과 `:28`은 그대로 참. 이 명령의 종료 코드를 읽는 스크립트는 저장소에 없다(`grep -rn "tree_cfg.py install" tools docs HANDOFF.md`의 결과는 문서의 명령 예시뿐 — 고치기 전에 다시 확인). 같은 파일: 0-2.
- 통과 조건: `test_tree_cfg.py`(0-4의 명령) 출력에 `통과 install 쓰다가 막힘: 코드 1과 쓴 수`가 있다(방법 1만 넣은 지금 코드에서는 `실패` — 코드 0이고 `1 / 2`가 없다).
- 게임 확인: 없음
- 세이브·번호: 해당 없음(도구)

### PCTF2-X01 (하) `install`이 준비 폴더를 비우지 않고 더하기만 한다
- 묶음: 코드
- 원장·시나리오: `PCTF2-L13`, `PCTF2-G19`
- 지금: `tools/pctf/tree_cfg.py:616-619` — `stage = OUT_DIR/install`에 이번 파일과 목록을 쓸 뿐 전에 준비한 다른 자리 파일을 그대로 둔다.
- 증거: `ev_x2.py` — 준비 폴더에 `pctfshared4.json`을 미리 두고 자리 10 `install` → 그 파일이 남음. `build\final2\g1b\scratch\PCTF2\tree_checks.out`의 G(준비 폴더 파일 19개, 목록 키 23개). `docs/TROUBLESHOOTING.md:213`(2026-12-10에 옛 `pctfshared4.json`이 함께 복사되어 손으로 옮긴 기록).
- 바라는 동작: 준비 폴더에는 이번에 준비한 공용 파일과 목록만 있다(통째로 복사해도 다른 자리 파일을 덮지 않는다). 지운 파일과 준비한 파일의 이름을 출력한다.
- 방법:
  1. 시험(먼저 넣는다): `PCTF2-T05`의 블록에 — `out, wse = fresh()`; `st = os.path.join(out, 'install'); os.makedirs(st)`; `open(os.path.join(st, 'pctfshared4.json'), 'w').write('{}')`; `code, text = cli('install', spec_file('x', 10))`; `expect('install 준비 폴더에는 이번 파일만', code == 0 and set(os.listdir(st)) == {'pctfshared10.json', 'pctfindex.json'} and '지운 준비 파일: pctfshared4.json' in text and '준비한 파일: pctfshared10.json, pctfindex.json' in text)`.
  2. `:617` 앞에서 `stage`의 `pctfshared*.json` 가운데 이번 `built`의 파일 이름이 아닌 것을 지우고 `지운 준비 파일: <이름들>`을 한 줄로 찍는다(없으면 찍지 않는다). 준비 폴더에 다 쓴 뒤 `준비한 파일: <공용 파일 이름들>, pctfindex.json`을 찍는다(쉼표와 빈칸으로 잇는다). `stage`는 `build/` 아래의 생성물 폴더다(git 제외). 목록 파일은 '기존 목록 + 이번 자리'를 그대로 쓴다(파일이 없는 자리의 키가 목록에 있는 것은 설계다 — WSE 폴더의 목록을 덮어도 기존 항목이 안 빠지게).
  - 다른 길(지우지 않고 이름만 출력)은 README의 "그 파일들을 복사" 안내가 여전히 폴더 통째 복사로 읽혀 같은 사고가 난다. 지우는 쪽으로 정한다.
- 미치는 곳: `tools/pctf/trees/README.md:28`의 "그 파일들을 WSE 폴더에 복사"는 그대로 참이 된다. 여러 명세를 두 번에 나눠 `install`하면 둘째가 첫째의 준비 파일을 지운다 — 한 번에 준비할 것은 한 명령에 모두 준다(`PCTF2-C14`의 명령이 그렇게 한다). 같은 파일: 0-2.
- 통과 조건: `test_tree_cfg.py`(0-4의 명령) 출력에 `통과 install 준비 폴더에는 이번 파일만`이 있다(방법 1만 넣은 지금 코드에서는 `실패` — `pctfshared4.json`이 남고 두 줄이 없다).
- 게임 확인: 없음
- 세이브·번호: 해당 없음(도구). 지우는 것은 준비 폴더(`<OUT_DIR>/install`) 안의 생성물뿐이다.

### PCTF2-D04 (하) `trees/README.md`의 `orders/*.json` 명령이 PowerShell에서 풀리지 않는다
- 묶음: 코드(문서 줄은 그대로 두고 도구가 별표를 풀게 한다)
- 원장·시나리오: `PCTF2-L13`, 없음
- 지금: `tools/pctf/trees/README.md:20` `py -I -X utf8 tools/pctf/tree_cfg.py install tools/pctf/trees/orders/*.json`. `tools/pctf/tree_cfg.py:586` `specs = … args`가 인수를 그대로 파일 이름으로 쓴다(`:589` `open(sp)`).
- 증거: PowerShell에서 `py -I -X utf8 -c "import sys; print(len(sys.argv) - 1, sys.argv[1:2])" "E:\Toybox's\MBB Toybox\tools\pctf\trees\orders\*.json"` → `1 ["…\\orders\\*.json"]`(별표 그대로 1개). 같은 명령을 Git Bash에서 → `18 ['tools/pctf/trees/orders/clarion.json']`. `ev_x2.py`: 별표가 든 인수로 `install` → `OSError [Errno 22]`.
- 바라는 동작: 문서의 명령이 PowerShell과 Git Bash 어디서나 18개 명세를 넣는다.
- 방법:
  1. 시험(먼저 넣는다): `PCTF2-T05`의 블록에 — `gl = os.path.join(tmp, 'glob'); os.makedirs(gl)`; 명세 둘을 그 폴더에 쓴다(`shutil.copy(spec_file('x', 3), os.path.join(gl, 'a.json'))`, `shutil.copy(spec_file('y', 5), os.path.join(gl, 'b.json'))`); `out, wse = fresh()`; `code, text = cli('install', os.path.join(gl, '*.json'))`; `expect('install 별표: 명세 둘을 넣음', code == 0 and {'pctfshared3.json', 'pctfshared5.json'} <= set(os.listdir(os.path.join(out, 'install'))))`; `out, wse = fresh()`; `code, text = cli('install', os.path.join(gl, '*.none'))`; `expect('install 별표: 맞는 파일 없음', code == 1 and '맞는 파일 없음' in text)`.
  2. `:586` 뒤에서 `install`의 인수 가운데 `*`·`?`가 든 것을 `sorted(glob.glob(인수))`로 푼다(맞는 파일이 없으면 `SystemExit('<인수>: 맞는 파일 없음')`). `compile`은 명세 하나만 받으므로 그대로. `import glob`을 파일 머리에 더한다. 문서(`README.md:20`)는 고치지 않는다 — 까닭: 이 PC의 기본 셸이 PowerShell이고, 문서에 셸별 명령을 둘씩 적는 것보다 도구가 푸는 쪽이 줄이 하나로 남는다.
- 미치는 곳: `--wse`·`--module`은 `PCTF2-C11`·`PCTF2-T07`이 이보다 앞에서 떼므로 별표 풀기에 섞이지 않는다. 같은 파일: 0-2(`tree_cfg.py`의 이 단위 마지막 차례).
- 통과 조건: `test_tree_cfg.py`(0-4의 명령) 출력에 `통과 install 별표: 명세 둘을 넣음`과 `통과 install 별표: 맞는 파일 없음`이 있다(방법 1만 넣은 지금 코드에서는 둘 다 `실패` — 코드 -1, 글에 `OSError`·`FileNotFoundError`).
- 게임 확인: 없음
- 세이브·번호: 해당 없음(도구)

### PCTF2-C12 (하) `tree_audit.py`가 게임에서 만든 공용 파일을 받으면 죽을 수 있다
- 묶음: 코드
- 원장·시나리오: `PCTF2-L11`, 없음
- 지금: `tools/pctf/tree_audit.py:74` `nd['equip'].get(slot)`, `:155`·`:157` `nd['name']`. `tools/pctf/tree_cfg.py:486-487`은 이름을 편집한 병종에만 `name`을, `:490-497`은 장비를 정한 병종에만 `equip`을 둔다.
- 증거: `ev_tree.py` — `equip` 없는 병종에 `audit_node` → `KeyError('equip')`. 이름을 안 정한 병종의 추출 결과에 `name` 없음.
- 바라는 동작: 장비나 이름이 없는 병종도 검사가 끝까지 돈다(장비 없음 = 든 것 없음, 이름 없음 = 키로 표시).
- 방법: `:74`를 `nd.get('equip', {}).get(slot)`으로, `:155`·`:157`의 `nd['name']`을 `nd.get('name', nd['key'])`로. `:71` `nd['stats']`는 `extract`가 늘 주므로(`tree_cfg.py:498`) 그대로.
- 미치는 곳: `audit_node`를 부르는 곳 — `tree_cfg.py:410`, `test_tree_cfg.py:180`·`:181`. 같은 파일: 다른 항목 없음.
- 통과 조건: `test_tree_cfg.py`에 — `SPEC`에서 한 병종의 `equip`과 `name`을 뺀 명세를 컴파일 → 추출해 그 병종으로 `TA.audit_node(nd, m, DET)`가 예외 없이 돌아온다 — `expect('감사: 장비·이름 없는 병종도 끝까지', <예외 없이 돌아왔는가>)`로 넣는다(예외는 `try`로 받아 거짓으로). `test_tree_cfg.py`(0-4의 명령) 출력에 `통과 감사: 장비·이름 없는 병종도 끝까지`가 있다(시험만 넣은 지금 코드에서는 `실패` — `KeyError('equip')`).
- 게임 확인: 없음
- 세이브·번호: 해당 없음(도구)

### PCTF2-C13 (하) 생성기 `fit()`이 접두사의 요구치 가산을 넣지 않고 맞춘다
- 묶음: 코드
- 원장·시나리오: `PCTF2-L06`, 없음
- 지금: `tools/pctf/trees/build_phoenix12.py:318-327` `gear()`가 `:322` `v.partition('@')[0]`로 접두사를 떼고 `:324` 기본 요구치만 돌려준다. `:330-374` `fit()`이 그 값으로 방패(`:351`)·승마(`:358`)·강궁(`:361`)·힘(`:367-372`)을 맞춘다.
- 증거: `build\final2\g1b\scratch\PCTF2\tree_checks.out`의 F·I — 지금 출력은 가산을 넣어 검사해도 모자란 병종이 없다(지적은 의도한 C10뿐: 불사조 26, 기사단 합 468. 힘 − 실제 요구의 최솟값 0, `진홍의 기병`의 `게이볼그` 30). 장비나 접두사를 바꾸면 생성기는 통과하고 감사·시험에서만 걸린다(코드로 판정).
- 바라는 동작: `fit()`이 게임이 받는 접두사(컴파일된 것)의 가산까지 더한 요구치로 맞춘다. 지금 출력은 한 글자도 바뀌지 않는다.
- 방법: `gear(eq, tier=None, rules=None)`로 선택 인수를 더한다. `tier`가 오면 `@` 뒤 글자를 `TC.parse_imod(M, <글자 또는 None>, i, tier, rules)`(`tree_cfg.py:151`의 함수, `:250`이 쓴다)로 접두사 번호로 바꾸고 `TA.IMOD_REQ.get(TC.IM.IMODS[번호][0], 0)`을 요구치에 더한다(`tree_audit.py:80`과 같은 셈). `fit()`의 `:333`은 `gear(nd['equip'], nd.get('tier'), TIER_RULES)`로 부른다. 인수 없는 호출(`:421`, `test_tree_cfg.py`의 `gear_of`)은 지금 값 그대로다.
- 미치는 곳: `build_orders.py`는 `P.build`·`P.build_gunners`를 통해 `fit()`을 쓴다(`:330-331`) — 기사단 쪽 규칙은 `phoenix_armor` 대신 `order_armor`일 뿐 접두사 규칙은 같으므로(`build_orders.py:339-340`) `TIER_RULES`를 그대로 써도 되는지 고치기 전에 `parse_imod`가 읽는 키를 확인한다. 다르면 `fit()`에 `rules` 인수를 내려보낸다. 같은 파일: `PCTF2-C14` 앞.
- 통과 조건: 고친 뒤 생성기 둘을 기준 모듈로 돌려도(Git Bash, `PCTF2-T07` 뒤라 환경 변수로 폴더를 준다: `PCTF_MODULE_DIR="E:/Toybox's/MBB Toybox/build/final2/base/module" py -I -X utf8 "E:/Toybox's/MBB Toybox/tools/pctf/trees/build_phoenix12.py" < /dev/null`, 같은 꼴로 `build_orders.py`) `git -C "E:/Toybox's/MBB Toybox" status --short -- tools/pctf/trees`에 명세 파일(`phoenix12.json`, `orders/*.json`)이 나오지 않는다(출력 불변. 바뀌면 멈추고 보고). `test_tree_cfg.py`에 — 한 병종의 무기에 가산이 있는 접두사를 붙이고 힘을 기본 요구치와 같게 둔 뒤 `fit()`을 부르면 힘이 가산만큼 오른다 — `expect('생성기 fit: 접두사 가산까지 맞춤', …)`로 넣고 `test_tree_cfg.py`(0-4의 명령) 출력의 `통과` 줄로 본다(시험만 넣은 지금 코드에서는 `실패` — 힘이 그대로다).
- 게임 확인: 없음
- 세이브·번호: 해당 없음(도구). 명세·준비본 불변.

### PCTF2-C14 (하) 미리 만든 군단의 84병종에 `화기` 숙련 줄이 없다
- 묶음: 코드
- 원장·시나리오: `PCTF2-L09`, 없음
- 지금: `tools/pctf/trees/build_phoenix12.py:30` `PROF_KO`에 `화기`가 없고, `:456-459`가 일반 병종의 능력치를 만들 때 `화기`를 넣지 않는다(총사대는 `:424`에서 넣는다). 공용 파일에 키 `f<Pool>`이 없으면 게임은 그 세이브의 지금 값을 둔다(`tools/pctf/pctf_scripts.py:1312-1314`).
- 증거: `ev_tree.py`·`ev_x2.py` — `phoenix12.json`·`orders/dragon.json`·`orders/wolves.json` 각 96병종 중 `화기` 없는 병종 84. `ev_more.py` — `화기 0`을 84병종에 더해 컴파일하면 `f키 수 12 -> 96`, 게임 규칙 오류 0·경고 0·정책 0, 기준 빌드의 Pool 기본 화기 값은 모두 0.
- 바라는 동작: 군단 파일을 불러오면 화기 병종이 아닌 자리의 화기 숙련이 0이 된다(그 자리를 전에 화기 병종으로 쓰던 세이브에서도).
- 방법:
  1. 시험(먼저 넣는다): `tools/pctf/test_tree_cfg.py`의 기사단 반복(`:162-207`) 뒤에 — `lacking = [(f, nd['key']) for f in ['phoenix12.json'] + [f'orders/{o["slug"]}.json' for o in BO.ORDERS] for tr in json.load(open(os.path.join(HERE, 'trees', f), encoding='utf-8'))['trees'] for nd in tr['nodes'] if '화기' not in nd['stats']]`; `expect(f'미리 만든 군단 19개: 모든 병종에 화기 줄 (없는 병종 {len(lacking)})', not lacking)`.
  2. `build_phoenix12.py:457`(`st.update({p: … for p, v in zip(PROF_KO, profs[k])})`) 뒤에 `st['화기'] = 0`을 더한다(값 0: Pool 병종의 기본값이고 `tree_audit.py:90-92`가 빠진 줄을 보는 값과 같다).
  3. 생성기 둘을 기준 모듈로 돌려 명세 19개를 다시 만든다(추적 파일 `tools/pctf/trees/phoenix12.json`과 `tools/pctf/trees/orders/*.json` 18개가 바뀐다. 병종마다 `"화기": 0` 한 줄). `PCTF2-T07` 뒤라 환경 변수로 모듈 폴더를 준다(Git Bash):
     - `PCTF_MODULE_DIR="E:/Toybox's/MBB Toybox/build/final2/base/module" py -I -X utf8 "E:/Toybox's/MBB Toybox/tools/pctf/trees/build_phoenix12.py" < /dev/null`
     - `PCTF_MODULE_DIR="E:/Toybox's/MBB Toybox/build/final2/base/module" py -I -X utf8 "E:/Toybox's/MBB Toybox/tools/pctf/trees/build_orders.py" < /dev/null`
     - 그 뒤 `git -C "E:/Toybox's/MBB Toybox" diff --stat -- tools/pctf/trees`가 명세 19개만 보이고, `git -C "E:/Toybox's/MBB Toybox" diff -- tools/pctf/trees | grep "^[+-] " | grep -vc '"화기": 0'`이 0이다(바뀐 줄이 모두 `"화기": 0` 추가다. 다른 줄이 바뀌었으면 멈추고 보고한다).
  4. 준비본을 다시 만든다. **사용자의 WSE 폴더에는 쓰지 않는다** — `PCTF2-C11`이 더한 `--wse`로 `build\` 아래의 폴더를 준다(Git Bash, 한 명령에 19개를 모두 준다. 나눠 돌리면 `PCTF2-X01` 때문에 둘째가 첫째의 준비 파일을 지운다):
     - `rm -f "E:/Toybox's/MBB Toybox/build/pctf_tree/wse_stage/"pctfshared*.json "E:/Toybox's/MBB Toybox/build/pctf_tree/wse_stage/pctfindex.json"; mkdir -p "E:/Toybox's/MBB Toybox/build/pctf_tree/wse_stage"`(이 항목의 생성물만 든 폴더다. `PCTF2-C11` 뒤에는 폴더가 없으면 멈추므로 먼저 만든다)
     - `py -I -X utf8 "E:/Toybox's/MBB Toybox/tools/pctf/tree_cfg.py" install --module "E:/Toybox's/MBB Toybox/build/final2/base/module" --wse "E:/Toybox's/MBB Toybox/build/pctf_tree/wse_stage" "E:/Toybox's/MBB Toybox/tools/pctf/trees/phoenix12.json" "E:/Toybox's/MBB Toybox/tools/pctf/trees/orders/*.json" < /dev/null`
     - 기대: 종료 코드 0. 출력에 `경고: 목록 파일이 없어 새로 만든다`, `설치: …/build/pctf_tree/wse_stage`, `준비한 파일:` 줄에 공용 파일 19개(`pctfshared4.json`, `pctfshared10.json`~`pctfshared27.json`)와 `pctfindex.json`. 파일마다 `검사(게임 규칙): 통과`·`검사(장비 정책): 통과`. 준비 폴더는 `build\pctf_tree\install`이다.
     - 이 준비본의 `pctfindex.json`은 빈 목록에서 만든 것이라 19개 자리의 이름만 들어 있다. 사용자의 WSE 폴더에 그대로 복사하면 다른 자리(게임에서 저장한 파일)의 이름이 목록에서 빠지므로 **복사하지 않는다**. 게임에 반영하는 설치는 검수 세션이 사용자와 `--wse` 없이 `install`을 다시 돌려(사용자 폴더의 목록을 읽어 합친 준비본) 한다 — 수정 보고서의 '하지 않은 것'에 이 줄을 옮겨 적는다.
- 미치는 곳: `test_tree_cfg.py:166`(생성기 출력 = 파일), `:184-207`(불사조와 병종별 대조 — 양쪽이 같이 바뀌므로 통과). `tools/pctf/trees/README.md:57`의 "적지 않은 값은 … 세이브의 현재 값이 남는다"는 그대로 참. 손으로 쓴 명세 `tools/pctf/trees/pctf_tree.json`은 이 항목 밖(생성기 것이 아님). 설치 전까지 게임은 옛 파일을 쓴다(동작은 지금과 같음). 같은 파일: 0-2(`PCTF2-C13`의 '출력 불변' 확인을 먼저 끝낸 뒤).
- 통과 조건: `test_tree_cfg.py`(0-4의 명령) 출력에 `통과 미리 만든 군단 19개: 모든 병종에 화기 줄 (없는 병종 0)`이 있다(방법 1만 넣은 지금 코드에서는 `실패 … (없는 병종 1596)` — 19개 x 84병종). 방법 4의 명령이 종료 코드 0이다.
- 게임 확인: 없음(설치가 검수 세션 몫이라 수정 세션의 범위에 넣지 않는다. 설치한 뒤라면 군단을 불러와 화기 병종이 아닌 병종의 능력치 화면에서 `화기 0`).
- 세이브·번호: 새 레코드 없음. 공용 파일의 키만 늘어난다(`f<Pool>` 84개). 옛 파일(키 없음)은 지금처럼 값을 그대로 둔다.

### PCTF2-C15 (하) 기사단 생성기가 방패·기병창 후보를 못 찾아도 알리지 않는다
- 묶음: 코드
- 원장·시나리오: `PCTF2-L09`, 없음
- 지금: `tools/pctf/trees/build_orders.py:312-315` — `pick_like`가 `None`이면 `if rep:`에 걸려 불사조 방패가 그대로 남고 기록도 없다. `:317-318` — 기병창은 `lance or 'itm_long_cavalry_lance'`로 조용히 바꾼다. `:344-345`의 보고(`rep`)에 두 경우가 없다.
- 증거: `ev_x3.py`·`ev_x7.py`(기준 빌드) — 기사단 18개에서 방패 후보를 못 찾은 곳은 없다. 기병창 후보를 못 찾아(`pick_like`가 `None`) 기본 기병창으로 바뀐 곳이 **지금도 둘 있다**: `valkyrie`, `kraken`. `ev_x2.py` — `pick_like`를 감싸 방패 `itm_phoenix_heater_shield`에만 `None`을 주면 생성기가 멈추지 않고 불사조 방패가 명세에 남는다. `pick_like`를 부르는 아이템은 넷(`itm_phoenix_heater_shield`, `itm_phoenix_battle_shield`, `itm_heater_shield_16`, `itm_long_phoenix_knight_lance`)이고 모두 `P.WEAPONS`에 쓰인다.
- 바라는 동작: 쓰이는 방패의 후보를 못 찾으면 생성기가 멈추고 무엇을 못 찾았는지 알린다. 기병창을 기본 것으로 바꿨으면 보고에 남는다.
- 방법:
  1. 시험(먼저 넣는다): `tools/pctf/test_tree_cfg.py`의 기사단 반복(`:162-207`) 뒤에.
     ```python
     real_pick = BO.pick_like

     def pick_without(lost):
         def f(it, *a, **k):
             return None if it == lost else real_pick(it, *a, **k)
         return f

     try:
         BO.pick_like = pick_without('itm_phoenix_heater_shield')
         try:
             BO.make(BO.ORDERS[0])
             msg = ''
         except SystemExit as e:
             msg = str(e)
         except Exception as e:
             msg = '예외 ' + type(e).__name__
         expect('기사단 생성기: 쓰이는 방패의 후보가 없으면 멈춤', '방패 후보 없음' in msg and 'itm_phoenix_heater_shield' in msg)
         BO.pick_like = pick_without('itm_long_phoenix_knight_lance')
         spec0, rep0 = BO.make(BO.ORDERS[0])
         expect('기사단 생성기: 기병창을 기본 것으로 바꾸면 보고에 남음',
                rep0.get('fallback') == ['itm_long_phoenix_knight_lance'] and rep0['swap']['itm_long_phoenix_knight_lance'] == 'itm_long_cavalry_lance')
     finally:
         BO.pick_like = real_pick
     reps = {o['slug']: BO.make(o)[1] for o in BO.ORDERS}
     expect('기사단 18개: 못 찾은 방패 없음', all(r.get('missing') == [] for r in reps.values()))
     expect('기사단 18개: 기본 기병창으로 바뀐 곳은 valkyrie·kraken',
            {s for s, r in reps.items() if r.get('fallback')} == {'valkyrie', 'kraken'})
     ```
     (`valkyrie`·`kraken`은 기준 모듈에서 잰 지금 값이다. 생성기의 고르는 규칙이나 아이템 표를 바꾸는 뒤 항목이 있으면 이 집합을 함께 고친다. 이 단위에는 그런 항목이 없다.)
  2. `tables()`(`:312-319`): `missing, fallback = [], []`를 `swap = {}` 곁에 둔다. `:313-315`에서 `rep`가 없으면 `missing.append(it)`. `:317-318`에서 `lance`가 `None`이면 `fallback.append('itm_long_phoenix_knight_lance')`(바꿔 넣는 값 `itm_long_cavalry_lance`는 그대로). `:319`(`tab['WEAPONS'] = …`) 뒤에 `used = {w for t in tab['WEAPONS'].values() for ws in t.values() for w in ws}`; `lost = [it for it in missing if it in used]`; `if lost: raise SystemExit(f"{o['slug']}: 방패 후보 없음 {lost}")`(쓰이지 않는 방패는 멈추지 않는다. 다만 지금의 표에서는 세 방패가 모두 쓰이므로 이 갈래는 시험으로 만들 수 없다 — 코드로만 둔다). `:323`의 반환을 `return tab, own, cult, armor, swap, missing, fallback`으로.
  3. `make()`(`:328`): `tab, own, cult, armor, swap, missing, fallback = tables(o)`. `rep`(`:344-345`)에 `'missing': missing, 'fallback': fallback` 두 키를 더한다. `main`(`:349`부터)의 기사단별 출력 줄에 `fallback`이 비어 있지 않으면 `기본 기병창으로 바꿈`을 덧붙인다.
- 미치는 곳: `tables()`의 반환을 받는 곳은 `:328` 하나다(`grep -n "tables(" tools/pctf`). `test_tree_cfg.py:166`은 `BO.make(o)[0]`만 쓰므로 그대로. 명세 18개는 바뀌지 않는다(고른 값은 그대로이고 보고만 는다). 같은 파일: 0-2.
- 통과 조건: `test_tree_cfg.py`(0-4의 명령) 출력에 `통과 기사단 생성기: 쓰이는 방패의 후보가 없으면 멈춤`, `통과 기사단 생성기: 기병창을 기본 것으로 바꾸면 보고에 남음`, `통과 기사단 18개: 못 찾은 방패 없음`, `통과 기사단 18개: 기본 기병창으로 바뀐 곳은 valkyrie·kraken` 네 줄이 있다(방법 1만 넣은 지금 코드에서는 네 줄 모두 `실패` — 첫째는 멈추지 않아 글이 비고, 나머지는 `rep`에 `missing`·`fallback` 키가 없다). 고친 뒤 `PCTF_MODULE_DIR="E:/Toybox's/MBB Toybox/build/final2/base/module" py -I -X utf8 "E:/Toybox's/MBB Toybox/tools/pctf/trees/build_orders.py" < /dev/null`을 돌려도 `git -C "E:/Toybox's/MBB Toybox" status --short -- tools/pctf/trees/orders`가 `PCTF2-C14`를 적용한 직후와 같다(이 항목으로 명세가 바뀌지 않는다).
- 게임 확인: 없음
- 세이브·번호: 해당 없음(도구)

### PCTF2-T06 (하) `phoenix12.json`을 직접 단정하는 시험이 없다
- 묶음: 코드
- 원장·시나리오: `PCTF2-L06`·`PCTF2-L07`, 없음
- 지금: `tools/pctf/test_tree_cfg.py:121-127`은 `phoenix12.json`의 규칙·정책 통과와 이름 글자만 보고, `:166`의 `생성기 출력과 파일이 같음`과 `:180-183`의 감사 지적 단정은 기사단 18개에만 있다(불사조는 견줄 기준 `PH` `:160`으로만 쓴다). 총사대의 병과 6(`build_phoenix12.py:412`)·모집비 1,113(`:411`)·승급 경험치(`:409-410`)의 직접 단정이 없다. 명세를 만드는 식이 `build_phoenix12.py`의 `main()` 안(`:496-499`, 설명 글 `about` 포함)에 있어 밖에서 같은 명세를 만들 수 없다.
- 증거: `ev_x2.py`(기준 빌드, `PCTF2-C14` 앞) — `P.make_spec(P.build(gunners=True), 4, '불사조 군단 12트리', P.TIER_RULES, <파일의 about>)`을 JSON으로 한 번 돌린 값 = `phoenix12.json`(참). 감사 지적은 `['C10']`뿐이고 26병종. 끝 트리 `recruit_cost 1113`, 12병종 `class 6`, 병종마다 `(wage, upgrade_cost, upgrade_xp) == P.GUN_COST[level]`(레벨 62는 `(450, None, None)` — 명세에 `upgrade_cost`·`upgrade_xp` 키가 없다). 파일의 한 병종 레벨을 바꾼 사본과는 같지 않다(단정이 듣는다).
- 바라는 동작: 불사조 명세도 생성기 출력과 같고, 감사 지적이 C10뿐이며, 총사대의 세 값이 상수와 같음을 시험이 지킨다.
- 방법:
  1. `build_phoenix12.py`: `main()`(`:496`)의 명세 만들기(`spec = make_spec(build(gunners=True), 4, '불사조 군단 12트리', TIER_RULES, '<설명 글>')`)를 그 위의 모듈 수준 함수 `def spec():`으로 옮기고(`return make_spec(…)`, 설명 글은 한 글자도 바꾸지 않는다) `main()`은 `spec = spec()` 대신 이름이 겹치지 않게 `sp = spec()`으로 받아 아래 줄들의 `spec`을 `sp`로 바꾼다.
  2. `test_tree_cfg.py`의 기사단 반복 뒤에(`P = BO.P`, `PH`·`DET`·`m`은 이 파일에 이미 있는 이름이다. `:160`·`:146-183`을 열어 그대로 쓴다):
     - `ph_file = json.load(open(os.path.join(HERE, 'trees', 'phoenix12.json'), encoding='utf-8'))`; `expect('불사조: 생성기 출력과 파일이 같음', json.loads(json.dumps(BO.P.spec(), ensure_ascii=False)) == ph_file)`.
     - 감사: `ex = T.extract(T.compile_spec(ph_file, m)[0], m)`의 모든 병종에 `TA.audit_node(nd, m, DET)[1]`(기사단 반복 `:180-181`이 쓰는 꼴 그대로)을 돌려 `codes = [{c for c, _ in <지적>} for …]`; `expect(f'불사조: 감사 지적은 C10뿐 ({sum(1 for c in codes if c)}병종)', all(c <= {'C10'} for c in codes) and sum(1 for c in codes if c) == 26)`.
     - 총사대: `gun = ph_file['trees'][-1]`; `expect('불사조 총사대: 모집비 1113·병과 6·레벨별 비용표', gun['recruit_cost'] == 1113 and len(gun['nodes']) == 12 and all(nd['class'] == 6 and (nd.get('wage'), nd.get('upgrade_cost'), nd.get('upgrade_xp')) == tuple(BO.P.GUN_COST[nd['level']]) for nd in gun['nodes']))`. `GUN_COST`의 값 꼴(레벨 → 세 값, 레벨 62는 뒤의 둘이 `None`)은 `build_phoenix12.py:405-410`을 열어 맞춘다.
- 미치는 곳: `PCTF2-C14` 뒤에는 첫 단정의 양쪽이 함께 바뀐다(`"화기": 0`). 같은 파일: 0-2(`build_phoenix12.py`·`test_tree_cfg.py`의 마지막 차례).
- 통과 조건: `grep -c "def spec" "E:/Toybox's/MBB Toybox/tools/pctf/trees/build_phoenix12.py"`가 1(지금 0)이고 `grep -c "P.spec()" "E:/Toybox's/MBB Toybox/tools/pctf/test_tree_cfg.py"`가 1 이상(지금 0). `test_tree_cfg.py`(0-4의 명령) 출력에 `통과 불사조: 생성기 출력과 파일이 같음`, `통과 불사조: 감사 지적은 C10뿐 (26병종)`, `통과 불사조 총사대: 모집비 1113·병과 6·레벨별 비용표` 세 줄이 있다(지금 0줄. 시험만 먼저 넣으면 첫 줄이 `P.spec`이 없어 `AttributeError`로 멈춘다 — 방법 1이 들어가야 돈다). 세 단정은 지금 값을 지키는 지킴이다. 듣는지는 `build_phoenix12.py`의 `GUN_COST`에서 한 레벨의 주급을 1 바꾸고 돌려 첫째·셋째가 `실패`하는 것으로 본다(확인 뒤 되돌린다. 명세 파일은 고치지 않는다). 생성기를 고친 뒤 `PCTF_MODULE_DIR="E:/Toybox's/MBB Toybox/build/final2/base/module" py -I -X utf8 "E:/Toybox's/MBB Toybox/tools/pctf/trees/build_phoenix12.py" < /dev/null`을 돌려도 `git -C "E:/Toybox's/MBB Toybox" status --short -- tools/pctf/trees/phoenix12.json`이 `PCTF2-C14`를 적용한 직후와 같다.
- 게임 확인: 없음
- 세이브·번호: 해당 없음(시험과 생성기의 함수 자리 옮김. 명세 불변)

## 2. 화면

### PCTF2-U01 (상) 승급 비용·주급·승급 경험치 칸이 다섯 자리부터 앞자리를 자른다 (`V077` 합침, 같은 건 `O02`)
- 묶음: 화면
- 원장·시나리오: `PCTF2-L15`, `PCTF2-G14`·`PCTF2-G15`(화면 `PCTF2-S12`~`PCTF2-S14`)
- 지금(지시서 2의 앞 단위 뒤. 외교 `V035`·기사단 요새 `V082`는 아래 줄들을 건드리지 않는다): `tools/pctf/pctf_screens.py:200`·`:205`·`:210`이 `create_number_box_overlay`를 상한 `UW_MAX_COST + 1`(100,001)·`UW_MAX_WAGE + 1`(10,001)·`UXP_MAX + 1`(1,000,001)로 만든다(`pctf_const.py:77`·`:99`). 자리는 `:201`·`:206`·`:211`(`NX_BOX` = 628, y 330·284·238), 크기는 정하지 않는다. 이벤트 `:316-321`은 트리거 인수 값(`L(1)`)을 슬롯에 그대로 쓴다. 숫자 상자는 네 자리만 보이고 크기를 바꿀 수 없다(`docs/TROUBLESHOOTING.md:176`).
- 증거: 캡처 `build\final2\shots\G2\PCTF2-S13_T1_exp_cut_5000.png`·`PCTF2-S14_T1_cost_cut_0000.png`, `build\final2\logs\G2_obs.md:63`(처음 값 15000이 칸에 `5000`)·`:64`(10000을 넣으면 `0000`, 저장 값은 10000). `ev_vm.py`: 숫자 상자 범위 `(0, 100001)`, `(0, 10001)`, `(0, 1000001)`.
- 바라는 동작: 세 칸에 1,000,000까지 온전히 보이고 넣을 수 있다. 숫자가 아닌 글을 넣으면 전 값으로 돌아가고, 범위 밖 숫자는 0~상한으로 잘린다. 레벨 칸(상한 62)은 숫자 상자 그대로다.
- 방법(`tools/wbmerge/oso_ui.py:155-168`의 `num`·`on_num` 방식. OSO는 7자리 상한에 폭 120을 쓴다 `tools/wbmerge/oso_screens.py:195`):
  1. 문구: `pctf_const.py:322` `ws_lv_hint`의 값을 `{!}{reg1}`로(0-1. 숫자를 글자 상자에 써넣는 데 쓴다).
  2. 그리기(`pctf_screens.py:200-201`·`:205-206`·`:210-211`): 세 곳을 `create_simple_text_box_overlay L(9)` → 슬롯 보관(지금과 같은 `WS_OV + WK_UCOST`·`WK_WAGE`·`WK_UXP`) → `place(L(9), NX_BOX, <y>)` → `k.text_box(120)`(같은 화면 이름 상자 `:177`과 같은 높이 배율) → `assign reg(1), L(48)` → `overlay_set_text L(9), q['ws_lv_hint']`로 바꾼다. y는 이름표보다 5 낮게(이름 상자 `:176-177`과 같은 맞춤): 331·285·239. `reg(1)`은 바로 뒤 안내 글(`:202`·`:207`·`:212`)이 다시 채우므로 순서를 지킨다(상자 글 먼저).
  3. 자리(`:44`): `NX_LABEL, NX_BOX, NX_HINT = 488, 604, 732`. 까닭 — 이름표의 오른쪽 끝이 596(`ws_ucost`, `ev_ws.py`)이고 상자가 604~724, 안내 글이 732에서 시작하면 가장 긴 안내(`처음 값 1000000 / 0 = 게임 기본`, 폭 218)의 오른쪽 끝이 950으로 제목 아래 선의 끝(50~950)과 같다. 지금 값(628·718)에 폭 120을 그대로 얹으면 안내 글이 974까지 간다. 레벨 숫자 상자(`:219`)도 `NX_BOX`를 따라 604로 옮겨져 네 칸의 왼쪽이 맞는다. 승급 아이콘(`:220`, x 706)과 `레벨 올리기` 버튼(x 816)은 그대로.
  4. 이벤트(`:316-321`): 세 갈래를 같은 꼴로 바꾼다 — 슬롯 번호(`L(7)`)를 셈한 뒤 `troop_get_slot L(1), D, L(7)`(전 값) → `try_begin`·`str_is_integer 0`·`str_to_num L(1), 0, 0`·`try_end` → `val_max L(1), 0`·`val_min L(1), <상한>` → `troop_set_slot D, L(7), L(1)` → `assign reg(1), L(1)`·`overlay_set_text L(0), q['ws_lv_hint']`(`L(0)`은 이 이벤트의 겹침 번호). 다시 그리지 않는다(지금과 같음). `val_clamp` 대신 `val_max`·`val_min`을 쓰는 까닭: 시험 해석기가 뒤의 둘만 안다(`test_core.py:193-196`).
  5. 주석 `:193-195`의 "숫자 상자"를 "글자 상자(다섯 자리 이상), Enter나 바깥을 누를 때 저장"으로 고친다.
  6. 연산 번호는 `load_opcodes()`(`tools/pctf/proto_patch.py:45-47`)가 헤더 전체에서 읽으므로 `str_is_integer`(4236)·`str_to_num`(4211)을 바로 쓸 수 있다. `core_patch.py:46-65`의 `need` 목록(생성기가 쓰는 연산이 헤더에 있는지 보는 검사)에 `str_is_integer`·`str_to_num` 두 이름을 더한다(지금 목록에 없다).
- 미치는 곳: 글자 상자는 Enter나 바깥을 누를 때만 이벤트가 온다(`oso_ui.py:162` 주석의 실측) — 숫자를 치고 곧바로 다른 버튼을 누르면 '바깥 누름'으로 먼저 저장된다. 시험: `test_core.py:2541`·`:2543-2547`·`:2613-2615`(숫자 상자 단정과 `vm.trigger2` 입력), `:613-633` `check_sizes`(글자 상자 폭 80~400·높이 배율 900~1200 — 폭 120·1150은 범위 안), `:3123-3128` `workshop()`·`t_workshop_buttons`. 문서: `HANDOFF.md:223`("숫자 상자는 크기를 바꾸지 않는다")은 그대로 참, `HANDOFF.md:163`·`docs/ui/08-implementation-tracking.md:49`는 `PCTF2-D03`. 같은 파일: `pctf_screens.py`에서 `PCTF2-C05`(`:324-335`) 다음, 자리가 달라 겹치지 않는다. 능력치 화면의 숫자 상자(`:1367`, 상한 999·15)는 건드리지 않는다.
- 통과 조건: `test_core.py`에서
  1. 해석기(`VM`)를 먼저 넓힌다(`R2-WC02`도 이 기록을 쓴다). 파일 머리에 `import re`. (가) `VM.__init__`의 `self.strs, self.msgs = {}, []`(`:83`) 뒤에 `self.set_text = {}`(겹침 번호 → 마지막에 써넣은 글). (나) `block`의 `overlay_set_text` 갈래(`:378-379`의 `pass`)를 `self.set_text[v(0)] = self.text_of(a[1])`로 — `text_of`(`:110-115`)는 문구 키면 `{reg1}`·`{s15}` 따위를 채운 글을, 문자열 레지스터면 그 내용을 준다. (다) `str_is_empty` 갈래(`:375-377`) 뒤에 `elif n == 'str_is_integer':` — `if bool(re.fullmatch(r'-?\d+', str(self.strs.get(a[0]) or ''))) == neg: raise Fail`(`str_is_empty`와 같은 꼴). (라) 그 뒤에 `elif n == 'str_to_num':` — `self.put(a[0], int(str(self.strs.get(a[1]) or '0')), loc)`. 해석기의 `display_message` 갈래는 건드리지 않는다. 시험에서는 이벤트를 돌리기 직전에 `vm.set_text = {}`로 비우고 본다.
  2. `:2541`을 "비용 상자가 `vm.boxes`에 없고(글자 상자), 적힌 값이 75·주급 33"으로, `:2543-2547`의 입력을 `vm.strs[0] = '120'`·`'0'`으로, `:2614`를 "경험치·주급 상자가 `vm.boxes`에 없다"로 바꾼다. `:2615`(`vm.opened, vm.trigger, vm.trigger2 = [], uxp_box, 450`)에는 `vm.strs[0] = '450'`을 함께 둔다(글자 상자의 이벤트는 `s0`을 읽는다. 두지 않으면 `:2545`에서 넣은 `'0'`이 읽혀 `:2617`의 450 단정이 깨진다). '적힌 값'은 그린 뒤의 `vm.set_text[cost_box] == '75'`·`vm.set_text[wage_box] == '33'`이다.
  3. 새 단정: `'abc'` → 슬롯 그대로·`vm.set_text[<그 상자>] == str(<전 값>)`; `'2000000'` → 상한(1,000,000); `'-5'` → 0; `'15000'` → 15000이고 `vm.opened == []`.
  4. 새 단정(되돌림 막기): 병종 편집 화면을 그린 뒤 `all(hi <= 10000 for lo, hi in vm.boxes.values())`(지금 거짓: 100,001·10,001·1,000,001).
  5. `layout_tests`에 `t_workshop_numbers`를 더하고 `checks`(`:3402-3411`)에 `('PCTF2-U01 병종 편집 숫자 칸', t_workshop_numbers)`로 등록한다: 세 슬롯에 상한값을 넣고 그려 이름표·상자·안내 글이 줄마다 겹치지 않고 안내 글의 오른쪽 끝이 950 이하. 이름표와 상자가 붙었다고 나오면 상자 폭을 112까지 줄여 맞춘다(그 밖의 자리 변경은 하지 않는다). 이것은 새 자리의 지킴이다(등록되었는지는 `--layout` 출력의 `  통과  PCTF2-U01 병종 편집 숫자 칸`으로 본다).
  6. 고치기 전 거짓·고친 뒤 참: 2~4번 단정(지금 코드에서는 세 상자가 `vm.boxes`에 있고 상한이 100,001·10,001·1,000,001이며, 글 `'abc'`를 넣는 입력은 무시되고 `vm.trigger2`만 읽는다). `test_core.py` 통과.
- 게임 확인: `PCTF2-G14`·`PCTF2-G15` — 처음 값 15000·12000인 병종의 승급 경험치 칸에 `15000`·`12000`이 온전히 보인다. 승급 비용에 10000·100000, 주급에 10000, 승급 경험치에 1000000을 넣고 `레벨 올리기`로 다시 그리게 한 뒤 칸과 오른쪽 `처음 값`이 같은 수다. 글자 `abc`를 넣으면 전 값으로 돌아간다. 눈으로 볼 것: 네 칸의 왼쪽 끝이 맞는지, 글자 상자의 높이·글자 크기가 왼쪽 `이름` 상자와 같은지, 안내 글이 오른쪽 선을 넘지 않는지, 숫자를 친 뒤 `뒤로`를 바로 눌러도 값이 저장되는지.
- 세이브·번호: 새 레코드 없음(`ws_lv_hint` 내용만 바뀜, 번호 3404 그대로. 겹침 보관 슬롯 `WS_OV + WK_*` 그대로). 저장 값의 자리와 뜻은 그대로라 옛 세이브의 값이 그대로 보인다.

### O30 (확정) 병종 공방 알림이 왼쪽 위에서 화면 제목에 닿는다 (`R2-WC46`과 한 항목)
- 묶음: 화면
- 원장·시나리오: 없음(화면 공통 틀), `PCTF2-G13`·`PCTF2-S06`~`PCTF2-S11`에서 관찰
- 지금(지시서 2의 앞 단위 `V035` 뒤. `V035`는 같은 함수의 알림 반복 `:24-27`만 고치고 그리기 쪽 `:28-34`는 그대로다): `tools/pctf/pctf_ui.py:28-34`가 보관한 알림을 `:30` `create_text_overlay`(왼쪽 맞춤), `:31` x 92·y 706, `:32` 크기 800으로 그린다. 화면 제목은 x 500·y 692·크기 1200(`pctf_screens.py:58`·`:415`·`:1931` 등)이라 같은 높이다. 이 줄은 `core_patch.py:307`·`:335`·`:339`에서 PCTF 화면 전부(13개)에 붙는다. 같은 알림이 엔진의 왼쪽 아래 알림 줄에도 나온다(`display_message`를 그대로 두기 때문, `pctf_ui.py:20` 설명).
- 증거: `build\final2\logs\G2_obs.md:375`(두 곳 표시)·`:377`(가장 긴 `까마귀 창 기사단 군단` 불러오기 알림이 제목 `병종 공방 설정`에 닿음, 틈 없음). `ev_vm.py`: 제목 x 426~574, 상태 줄 `x_loaded [까마귀 창 기사단 군단]` 92~532, `x_sync_set`·`x_deleted_sync` 92~602, `x_sync_set_new` 92~808(제목과 가로로 겹침). `ev_layout.py`: 세로 범위 상태 줄 710.8~721.2, 제목 699.2~714.8(세로도 겹침).
- 바라는 동작: 왼쪽 위 알림 줄이 어떤 문구에서도 제목·제목 아이콘과 겹치지 않는다. 두 곳에 나오는 것 자체는 설계로 둔다(판정 `build\final2\g2r2\verdict_C.md:58`: 도움말 `pctf_const.py:466`에 적힌 동작이고 자리 문제만 확정).
- 방법: `pctf_ui.py:31`의 y를 706에서 724로 올린다(x 92·크기 800은 그대로). 세로 범위가 728.8~739.2가 되어 제목(699.2~714.8)·제목 아이콘(x 54~81, y 682~720)과 떨어지고 화면 위 끝(750) 안이다. 까닭 — 크기를 줄여 제목 왼쪽(92~426, 폭 334)에 넣는 길은 가장 긴 문구가 크기 800에서 폭 716이라 안 된다. 줄을 한 단 올리는 쪽은 한 줄만 고치고 13개 화면에 함께 듣는다.
- 미치는 곳: 13개 화면(메인·트리 관리·트리 편집기·병종 편집·미리보기·전용 승급·모집·도움말·검증·능력치·프리셋·설정·장비)을 모두 그려 보았다(`ev_x1.py`): y 706에서는 13개 모두 상태 줄 상자 (92, 808.0, 710.8, 721.2)가 제목 글자와 겹치고(화면마다 2건), y 724에서는 상자가 (92, 808.0, 728.8, 739.2)이고 겹침이 0건이다. 아래 회귀 시험이 13개를 모두 돌게 한다. 도움말 문구(`pctf_const.py:466` "화면 왼쪽 위에 한 번 표시됩니다")는 그대로 참. 시험 `test_core.py:1882-1894`(상태 줄 보관·비우기)는 자리를 보지 않으므로 그대로. 같은 파일: `R2-WC02`(`:20-34`, 같은 줄의 내용 쪽)보다 먼저. `R2-WC02`가 줄 글자를 늘 만들게 한 뒤에도 자리는 이 항목의 값이다.
- 통과 조건: `test_core.py`의 `layout_tests`에 `t_status_line`을 더하고 `checks`(`:3402-3411`)에 `('O30 상태 줄 자리', t_status_line)`로 등록한다 — 화면마다(`C.with_status`로 감싼 load) 보관 병종 이름을 가장 긴 두 문구(`[까마귀 창 기사단 군단] 파일을 불러오지 못했습니다. 동기화는 켜졌고 다음 저장 때 지금 데이터를 씁니다`, `[까마귀 창 기사단 군단] 파일의 트리, 병종, 설정을 불러왔습니다`)로 두고 그려, 상태 줄 상자가 다른 어떤 글자·아이콘·버튼 상자와도 겹치지 않고 위 끝이 750 이하다. 지금 코드에서 거짓(설정 화면: 제목과 가로 426~532·세로 710.8~714.8이 겹침). 13개 화면의 load는 이 함수 안의 기존 배치 시험이 쓰는 도우미(`machine()`·`workshop()`·`settings()`·`equip()`)와 같은 식으로 만든다: 메인·트리 관리 `C.build_core_screens`, 트리 편집기 `vm.run('pctf_e_open', 0)` 뒤 `C.build_editor`, 병종 편집 `C.build_workshop`, 미리보기 `C.build_preview`, 전용 승급 `C.build_upgrade`(부대에 병종 공방 병종 스택을 둔 뒤), 모집 `C.build_recruit`, 도움말 `C.build_help`, 검증 `C.build_check`, 능력치 `vm.run('pctf_s_open', 7)` 뒤 `C.build_stats`, 프리셋 `C.build_presets`, 설정 `C.build_settings`, 장비 `C.build_equip_editor`. `ctx`에 `status_holder=tagged('trp', 3993)`을 주고 `C.with_status(vm.o, ctx, load, event)[0]`을 그린다. 겹침 판정은 종류가 `text`·`button`·`icon`·`box`·`num`·`combo`·`cell`인 상자와의 교차다. `py -I -X utf8 "E:/Toybox's/MBB Toybox/tools/pctf/test_core.py" --layout < /dev/null` 출력에 `  통과  O30 상태 줄 자리`가 있다(시험만 넣은 지금 코드에서는 `  실패  O30 상태 줄 자리: …`).
- 게임 확인: 데이터를 덮지 않는 알림 둘로 본다 — 병종 편집에서 `이름/유형 적용`(`이름/유형을 적용했습니다`), PCTF 메인의 검증 버튼(`pctf_screens.py:460-461`, 알림 뒤 메인을 다시 그림). 볼 것: 알림 줄이 제목보다 한 단 위에 온전히 보이는지(화면 위 가장자리에 잘리지 않는지), 제목·아이콘과 떨어져 있는지, 어두운 양피지 위에서 읽히는지. 긴 파일 이름의 불러오기 알림은 `U13` 범위 밖이라(지금 데이터를 덮음) 시험의 폭 계산으로 판정한다.
- 세이브·번호: 새 레코드 없음. 슬롯 쓰지 않음.

### R2-WC02 (중) 알림만 내고 다시 그리지 않는 갈래에서 왼쪽 위 줄이 바뀌지 않는다 (조정 5: `need_sel`과 같은 꼴 전부 합침)
- 묶음: 화면
- 원장·시나리오: `PCTF2-L10`, `PCTF2-G16`
- 지금(지시서 2의 앞 단위 뒤. 외교 `V035`가 `with_status`의 알림 반복 `:24-27`에서 색 인자 없는 `display_message`에 색 인자를 붙여 놓았다 — 그 줄과 색 인자, `V035`가 `test_core.py`에 넣은 알림 색 단정은 그대로 두고 그 위에 고친다. 아래 줄 번호는 `V035` 앞 기준이라 한두 줄 밀려 있을 수 있다): 왼쪽 위 줄은 화면을 그릴 때만 만든다 — `tools/pctf/pctf_ui.py:28-34`가 보관 병종의 이름이 비어 있지 않을 때(`:29`)만 글자를 만들고(`:30`) 보관을 비운다(`:33`). 이벤트 쪽은 알림마다 보관 병종에 적기만 한다(`:26-27`). 그래서 알림 뒤에 다시 그리지 않는 갈래에서는 (1) 앞서 그려진 문구가 그대로 남고 (2) 새 문구는 왼쪽 위에 안 나온다. `pctf_ui.py:22`의 주석대로 다음 이벤트가 보관을 먼저 비우므로(`:23`) 그 문구는 왼쪽 위에 끝내 안 뜬다. `tools/pctf/pctf_screens.py`의 이벤트 알림 가운데 이 꼴인 자리(소스 32곳, 생성된 갈래 104 / 173개 — `ev_redraw.py`):

  | 화면 | 다시 그리지 않는 알림(자리) | 생성된 갈래 수 |
  | --- | --- | --- |
  | 병종 편집 | `:306` `ws_nothing`, `:307` `ws_empty`, `:338` `ws_src_set`, `:340` `ws_no_src`, `:341` `ws_same` | 5 |
  | 메인 | `:441`·`:444`·`:447`·`:450`·`:454` `not_ready` | 5 |
  | 트리 관리 | `:642` `ws_empty`, `:662`~`:664` `t_err1`~`t_err3` | 4 |
  | 트리 편집기 | `:1041` `e_err5`, `:1045` `e_no_children`, `:1052` `e_already_root`, `:1053` `e_root_has_parent`, `:1057` `e_checked`, 도우미 `need_sel` `:1011-1013` `e_need_sel`(쓰는 곳 `:1039`·`:1043`·`:1047`·`:1048`·`:1056`), 도우미 `report` `:980-984` `e_err1`~`e_err9`(쓰는 곳 다섯 가운데 `:1072`·`:1084`·`:1095`. `:1102`·`:1110`은 다시 그림) | 37 |
  | 전용 승급 | `:1288` `u_need_target` | 1 |
  | 능력치 | `:1407` `s_limit`(줄마다, 증감 단계마다 생성) | 40 |
  | 모집 | `:1560` `r_err2` | 1 |
  | 프리셋 | `:1878`~`:1880` `p_err1`~`p_err3`, `:1883` `p_err1` | 4 |
  | 설정 | 도우미 `need_sel` `:2013-2015` `x_nosel`(쓰는 곳 `:2046`~`:2049`), `:2060` `x_full`, `:2061` `x_noname`, `:2062` `x_not_saved` | 7 |

  검증·도움말·미리보기·장비 화면의 이벤트에는 알림이 없다.
- 증거: `build\final2\logs\G2_obs.md:455`(30개에서 한 번 더 저장: 알림은 왼쪽 아래에만), 판정 `build\final2\g2r2\verdict_C.md:14`. `ev_vm.py`: 저장 성공 뒤 이름 없이 다시 누르면 `다시 그림 []`, 알림 `['x_noname']`, `화면에 앞선 상태 줄 남음 True`. `ev_redraw.py`(`py -I -X utf8 "E:/Toybox's/MBB Toybox/build/final2/g4/tmp_PCTF2/ev_redraw.py" < /dev/null`, 출력 `ev_redraw.out`): `합계 {'다시 그림': 69, '다시 그리지': 104} 173`, 화면별 줄은 위 표와 같다.
- 바라는 동작: 어느 갈래든 알림이 뜨면 왼쪽 위 줄이 곧바로 그 문구로 바뀐다(화면을 다시 그리지 않아도). 알림이 없는 조작을 하면 줄이 비워진다(앞선 성공 문구가 남지 않는다). 넣던 글자·고른 줄·쪽 번호는 그대로다.
- 방법(자리마다 `refresh`를 더하지 않고 `with_status` 한 곳에서 고친다. 까닭: 32곳을 다시 그리게 하면 입력 중인 숫자 상자·목록 자리가 끊기는 화면이 있고(능력치 `:1407`은 일부러 안 그린다), 한 곳에서 고치면 뒤에 생기는 갈래에도 그대로 듣는다):
  1. 보관 자리(`tools/pctf/pctf_const.py`): `:236`(`V_OV = 14340`) 아래에 `UI_STATUS_OV = 14341`(왼쪽 위 상태 줄 글자의 겹침 번호) 한 줄을 더하고, 예약표 `check_slot_ranges`의 `:663` `('v_ov', V_OV, V_OV + 1)` 뒤에 `('status_ov', UI_STATUS_OV, UI_STATUS_OV + 1)`을 넣는다. `SHARED_RANGES`(`:676-681`)에는 넣지 않는다(`:675`의 주석대로 화면 구역은 공용 파일에 싣지 않는다).
     - 방식: 병종 공방이 화면 겹침 번호를 보관하는 방식 그대로다 — 만든 번호를 데이터 병종(`c['data']`)의 슬롯에 `troop_set_slot`으로 적고 이벤트에서 `troop_get_slot`으로 읽는다(예: `tools/pctf/pctf_screens.py:2130`·`:2132`의 `V_OV`, `:200`의 `WS_OV + WK_UCOST`, `:1994`의 `SET_OV + K_SET_X_NAME`. Esc 줄도 같은 슬롯을 읽는다 — `pctf_ui.py:42-46`). `tools/pctf/`의 생성기는 전역 변수를 만들지도 쓰지도 않는다(`variables`를 다루는 코드가 없다 — `grep`).
     - 빈 근거(`ev_slot.py`·`ev_slot2.py`): (가) 예약표 45개 구역 어디에도 14341이 들지 않는다. 이웃은 `t_ov` 14330~14333, `v_ov` 14340, `shared` 14350~14353이고 14341~14349가 비어 있다. (나) `pctf_const.py`에 값이 14341인 상수가 없고 `tools/` 아래 코드에 그 숫자가 없다(`git log -S"14341" -- tools/pctf`도 0건). (다) 기준 빌드 `build\er2\module`에서 `port_features.slot_usage_text`(`tools/wbmerge/port_features.py:119`)가 모은 상수 병종 슬롯 1,695개에 14341이 없다(14334~14349에서 쓰이는 것은 14340뿐). (라) 공용 파일 구역 `SHARED_RANGES`에 들지 않는다.
  2. 그리기(`pctf_ui.py:28-34`): `:29`의 `try_begin`·`str_is_empty` 가드와 `:34`의 `try_end`를 없애 **줄 글자를 늘 만든다**(보관이 비어 있으면 빈 글). `:30`의 `create_text_overlay local(70), …` 바로 뒤에 `(o['troop_set_slot'], D, UI_STATUS_OV, local(70))`을 더한다(`D = c['data']`를 `:21`에서 함께 꺼낸다). 만든 번호가 몇이든 그 번호를 적는다 — 0이라고 가정하지 않는다.
  3. 이벤트 시작(`:23`): 보관을 비우는 두 연산 뒤에 `(o['troop_get_slot'], local(70), D, UI_STATUS_OV)`, `(o['overlay_set_text'], local(70), q['blank'])`를 더한다(화면의 줄도 비운다). 여기의 `local(70)`은 이벤트 트리거 안의 지역 변수라 그리기 쪽 `local(70)`과 따로다. 기준 빌드의 13개 화면에서 이벤트가 쓰는 지역 변수는 최대 54, Esc 실행 줄은 90·91뿐이라(`ev_slot2.py`) 70은 두 곳 모두 비어 있다. 뒤에 생기는 화면이 70을 쓰면 값이 덮이므로 `with_status` 첫머리에 지킴이를 둔다: 받은 `event`의 어느 연산이든 인수에 `local(70)`이 있으면 `SystemExit`(화면 이름은 모르므로 문구는 `상태 줄 지역 변수 70을 화면 이벤트가 쓴다`).
  4. 알림마다(`:26-27`): 보관에 적는 두 연산 뒤에 `(o['overlay_set_text'], local(70), q['status_line'])`를 더한다(`s15`에 방금 문구가 들어 있다). `display_message` 줄 자체와 `V035`가 붙인 색 인자는 건드리지 않는다 — 이 항목은 그 줄 뒤에 연산을 더할 뿐이다. 그 뒤에 다시 그리는 갈래는 지금처럼 보관에서 읽어 새로 만들고, 그때 슬롯도 새 번호로 다시 적힌다.
  5. `pctf_screens.py:2060-2062`에는 `refresh`를 더하지 않는다(판정 `verdict_C.md:14`가 적은 길이지만 4번으로 같은 결과가 나오고 이름 칸을 다시 그릴 일이 없다).
  6. `pctf_ui.py:20`·`:22`의 주석을 새 동작으로 고친다.
  - 읽는 값이 늘 지금 화면의 것인 까닭: 상태 줄을 붙이는 13개 화면 모두가 `with_status`를 거쳐(`tools/pctf/core_patch.py:307`·`:335`·`:339`) 그릴 때마다 슬롯을 다시 적고, 이벤트와 Esc 줄은 그 화면이 그려진 뒤에만 돈다. 그래서 슬롯에 남은 옛 값(다른 화면의 번호, 옛 세이브의 0)을 읽는 길이 없다.
- 미치는 곳: `with_status`가 붙는 곳은 `tools/pctf/core_patch.py:307`·`:335`·`:339`(13개 화면 전부)이고, Esc 실행 줄(`esc_run`, `:310`·`:337`)은 감싼 이벤트를 받아 만들므로 함께 바뀐다. 시험 `test_core.py:1882-1894`(상태 줄: `sload[:16]`·`sevent[:2]`의 자른 길이와 "한 번 보이고 비운다" 단정을 새 연산 수에 맞춘다 — 빈 보관에서도 겹침이 하나 생긴다), `:2293-2302`(Esc 줄의 연산 수 단정은 이벤트 줄과의 차이라 그대로). `PCTF2-C03`의 `-4` 갈래(알림 없이 다시 그림)와 `PCTF2-C04`의 메인 복귀 버튼(알림 뒤 보관을 비우고 화면을 닫음)은 이 방식과 부딪히지 않는다 — 뒤쪽은 화면이 닫히기 직전에 줄 글자가 한 번 바뀔 뿐이다. `PCTF2-T03`의 `callback_tests`는 `C.with_status`로 감싼 메인 이벤트를 돌리므로, 이 항목 뒤에는 그 시험의 해석기에서도 `overlay_set_text`가 돈다(`PCTF2-U01`이 넓힌 갈래라 그대로 통과한다. 그 시험의 `ctx`에는 `data`가 들어 있다). 도움말 문구(`pctf_const.py:466` "최근 실행 결과는 화면 왼쪽 위에 한 번 표시됩니다")는 그대로 참. 예약표 검사 `check_slot_ranges`는 빌드(`core_patch.py:43`)와 시험(`test_core.py:1301`·`:1393`·`:2239`)이 부르므로 새 구역이 겹치면 거기서 멈춘다. `HANDOFF.md:220`의 "PCTF 16350(`E_FROM`)까지(빈 슬롯은 16351부터)"는 맨 위 끝을 적은 줄이고 14341은 그 아래 틈이라 이 항목으로는 바뀌지 않는다(그 줄은 지시서 3의 `PCTF2-N02-D`가 고친다). 같은 파일: `pctf_const.py`는 0-2의 차례 끝(다른 항목과 줄이 겹치지 않는다), `pctf_ui.py`에서 `O30`(`:31`의 y) 다음. `pctf_screens.py`는 고치지 않는다.
- 통과 조건: `test_core.py`에 새 함수 `status_now_tests()`를 `callback_tests`(`PCTF2-T03`) 정의 뒤에 두고 `main()`에서 `callback_tests()` 줄 바로 뒤에 부른다. 해석기의 `vm.set_text`(`PCTF2-U01`의 통과 조건 1이 더한 기록: 겹침 번호 → 마지막에 써넣은 글. 문구 키를 `str_store_string`으로 옮긴 글은 해석기에서 **키 이름**이다 `:230-237`)를 쓴다. 아래에서 '상태 줄 겹침의 글'은 `vm.set_text.get(vm.slot(C.UI_STATUS_OV))`이고, 이벤트를 돌리기 직전마다 `vm.set_text = {}`로 비운다. 설정 화면은 `multi_file_tests`(`:2083-2108`)와 같은 꼴로 만들되 `ctx`에 `status_holder=tagged('trp', 3993)`을 더하고 `load, event = C.with_status(vm.o, ctx, *C.build_settings(vm.o, ctx, SETTINGS, MAIN))`로 감싼 것을 쓴다(`draw`·`key`·`save_new` 도우미도 그 함수의 것과 같은 꼴로 이 함수 안에 둔다).
  1. `C.check_slot_ranges()`가 통과하고 `C.UI_STATUS_OV == 14341`이 `C.SHARED_RANGES`의 어느 구역에도 들지 않는다.
  2. 설정 화면을 `C.with_status`로 감싼 뒤, **`vm.next_ov`를 0이 아닌 값(7)으로 두고** 감싼 load를 `vm.block`으로 돌린다(`:1888-1890`의 식) → `vm.slot(C.UI_STATUS_OV) == 7`이고 겹침 7이 상태 줄(빈 글)이다. 지금 코드에서 거짓(슬롯에 적지 않고, 보관이 비면 글자를 만들지 않는다). 아래 3~6에서 '상태 줄 겹침'은 이 슬롯에서 읽은 번호의 겹침이다.
  3. 새 이름 저장 성공(다시 그림, 줄 = `x_saved`) 뒤 이름을 비우고 `K_SET_X_NEW` → `vm.opened == []`(다시 그리지 않음)인데 상태 줄 겹침의 글이 `'x_noname'`이고 `set(vm.set_text) == {vm.slot(C.UI_STATUS_OV)}`(그 이벤트에서 다른 번호의 겹침에는 `overlay_set_text`가 가지 않았다). 지금 코드에서 거짓(이름 없음 갈래는 어느 겹침도 손대지 않음).
  4. 파일을 고르지 않고 `K_SET_X_SAVE`(`need_sel`) → 상태 줄 겹침의 글이 `'x_nosel'`.
  5. 알림이 없는 이벤트(이름 칸 입력 `K_SET_X_NAME`) → 상태 줄 겹침의 글이 `''`(빈 글).
  6. 능력치 화면에서 상한을 넘기는 `+` → `vm.opened == []`이고 상태 줄 겹침의 글이 `'s_limit'`.
  7. 지킴이(`:1885-1886`의 `dm` 단정 곁에): 감싼 이벤트의 셋째 연산이 `(troop_get_slot, local(70), D, UI_STATUS_OV)`, 넷째가 `(overlay_set_text, local(70), q['blank'])`이고, `display_message` 바로 뒤 셋째 연산이 늘 `(overlay_set_text, local(70), q['status_line'])`이다. `ev_redraw.py`와 같은 셈(알림 뒤 경로에 `start_presentation`이 없는 갈래)을 시험에 두지 않아도 되게 하는 단정이다.
  8. 이벤트 연산에 `local(70)`을 쓰는 가짜 화면을 `C.with_status`에 넣으면 `SystemExit`(방법 3의 지킴이).
- 게임 확인: `PCTF2-G16` — 30개에서 새 이름을 넣고 `새 이름으로 저장` → 왼쪽 위 줄과 왼쪽 아래 줄이 모두 `공용 파일은 최대 30개입니다. …`이고 이름 칸에 넣은 이름이 남는다. 이름을 비우고 누르면 두 줄이 `새 파일 이름을 넣으십시오`. 파일을 고르지 않고 `선택 파일 삭제` → 왼쪽 위에 `먼저 목록에서 파일을 고르십시오`. 능력치 화면에서 상한에서 `+` → 왼쪽 위에 범위 안내가 뜨고 숫자 상자·줄이 그대로. 그 뒤 알림 없는 조작(목록에서 파일 고르기) → 왼쪽 위 줄이 비워짐. 볼 것: 알림이 뜰 때 제목·버튼·목록 글자는 그대로이고 왼쪽 위 줄만 바뀌는지, 자리는 `O30`의 새 자리인지. 수정 전에 만든 세이브(이 슬롯 값이 0)를 불러 처음 여는 화면에서 보면 옛 세이브 쪽도 함께 본 것이 된다.
- 세이브·번호: 새 레코드 없음(문구·스크립트·화면·메뉴·전역 변수 그대로). 데이터 병종 슬롯 하나를 새로 쓴다: `UI_STATUS_OV = 14341`(예약표 `status_ov`, 공용 파일에는 싣지 않음). 기존 슬롯 번호는 하나도 옮기지 않는다. 옛 세이브에서 이 슬롯은 0이지만 뜻이 없다 — 값은 화면을 그릴 때마다 `troop_set_slot`으로 다시 정해지고 이벤트는 그 뒤에만 읽는다. 세이브에 남는 값도 다음에 화면을 열 때 덮인다.

### R2-WC05 (하) 병종 공방 설정 화면의 복귀 버튼이 `뒤로`다
- 묶음: 화면
- 원장·시나리오: 없음(`RULES2.md` R21: 설정 화면의 복귀 버튼은 `완료`), 화면 `PCTF2-S06`
- 지금: `tools/pctf/pctf_screens.py:1999` `*action(K_SET_BACK, 'e_back', 878, 24, 145, 38)`. `e_back`(`pctf_const.py:497`, `{!}뒤로`)은 8곳이 함께 쓴다: `pctf_screens.py:932`(트리 편집기)·`:1257`(승급)·`:1529`(모집)·`:1687`(검증)·`:1724`(도움말)·`:1831`(프리셋)·`:1999`(설정)·`:2130`(미리보기). 기준 빌드 `presentations.txt`에 `e_back`의 번호 3738이 8번 나온다(`ev_qstr2.py`).
- 증거: 캡처 `build\final2\shots\G2\PCTF2-S06_T3_sync_state.png`(오른쪽 아래 `뒤로`), 판정 `build\final2\g2r2\verdict_C.md:17`.
- 바라는 동작: 설정 화면의 복귀 버튼만 `완료`다. 다른 7곳은 `뒤로` 그대로.
- 방법: `:1999`의 문구 키를 `'ws_reserve'`로 바꾸고, `pctf_const.py:308` `ws_reserve`의 값을 `{!}완료`로 바꾼다(0-1. `ITEMS`는 "새 문구가 필요"라고 적었으나 새 레코드는 뒤 단계 번호를 밀기 때문에 안 쓰는 레코드를 다시 쓴다). `e_back`의 값과 버튼 자리·크기(878, 24, 145 x 38)·동작(`:2074`)은 그대로.
- 미치는 곳: `ws_reserve`를 쓰는 다른 곳은 없다(`grep -rn ws_reserve tools/` — `pctf_const.py:308` 한 줄, 기준 빌드 txt에 번호 3390 없음). 시험 `test_core.py:3187-3202` `t_words`(`:3190`의 `e_back='뒤로'` 단정은 그대로). 문서 `docs/ui/08-implementation-tracking.md:57`(S60 줄)에 복귀 버튼 이름이 적혀 있으면 `완료`로 맞춘다. 같은 파일: 0-2(`pctf_screens.py`의 이 단위 마지막 차례, 한 줄). 지시서 2에서 뒤 차례인 야영 메뉴 단위의 `V057`이 `t_words`의 같은 `want` 사전에서 `s01_camp`의 값을 다시 고친다(다른 키라 부딪치지 않는다). 외교 단위의 `V051`은 이 버튼을 다루지 않는다(이 항목이 맡는다).
- 통과 조건: `test_core.py`의 `t_words`(`:3187`)에서 `want` 사전에 `ws_reserve='완료'`를 더하고(지금 코드에서 거짓: `예비 병종`), 함수 끝에 설정 화면을 그려(`settings(files)` `:3014`의 꼴) `vm.labels[vm.slot(C.SET_OV + C.K_SET_BACK)][0] == 'ws_reserve'`이고 `[2] == '완료'`인 단정을 더한다(지금 거짓: `e_back`·`뒤로`). 다른 화면의 버튼이 그대로임은 `want`의 `e_back='뒤로'`(지금도 있는 줄)와 도움말 화면(`C.build_help`)을 그려 복귀 버튼의 글이 `뒤로`인 단정(지킴이)으로 본다. `py -I -X utf8 "E:/Toybox's/MBB Toybox/tools/pctf/test_core.py" --layout < /dev/null` 출력에 `  통과  DSN-40 용어`가 있다(시험만 넣은 지금 코드에서는 `  실패  DSN-40 용어: …`).
- 게임 확인: 설정 화면 오른쪽 아래 버튼이 `완료`, 누르면 PCTF 메인으로. 트리 편집기·모집·도움말의 버튼은 `뒤로` 그대로.
- 세이브·번호: 새 레코드 없음(`ws_reserve` 내용만 바뀜, 번호 3390 그대로).

### V086 (하) 능력치 이름 `카리스마`가 게임의 `매력`과 다르다
- 묶음: 화면
- 원장·시나리오: 없음(`RULES2.md` R11·R23: 게임 한국어 이름), 능력치 화면·미리보기
- 지금: `tools/pctf/pctf_const.py:161` `(0, 3, '카리스마', 1, 3, ATTR_MAX)` — 이 이름이 `:538`에서 `stat3` 문구(`카리스마 (3~999)`)가 되어 능력치 화면 `pctf_screens.py:1365`에 나온다. `:460` `v_attr` = `{!}힘 {reg1}  민첩 {reg2}  지능 {reg3}  카리스마 {reg4}`(미리보기 `pctf_screens.py:2115`). 같은 이름이 명세의 능력치 키이기도 하다: `tools/pctf/tree_cfg.py:35` `STAT_OF = {r[2]: g …}`(읽기), `:498` `C.STAT_ROWS[g][2]`(추출). 명세 20개와 생성기(`trees/build_phoenix12.py:420`·`:456`, `trees/build_phoenix.py:35`)가 `카리스마` 키를 쓴다.
- 증거: `build\final2\logs\G2_obs.md:354`(게임 지휘관 상세는 `힘·민첩·지능·매력`), 판정 `docs/final2/work/G2_FINDINGS.md`의 `V086`. `ev_tree.py`: 명세의 능력치 키에 `카리스마` 있음·`매력` 없음.
- 바라는 동작: 능력치 화면과 미리보기에 `매력`으로 나온다. 기존 명세(`카리스마` 키)는 그대로 읽힌다.
- 방법:
  1. `pctf_const.py:161`의 이름을 `'매력'`으로, `:460`의 `카리스마`를 `매력`으로.
  2. `tree_cfg.py:35` 뒤에 `STAT_OF['카리스마'] = STAT_OF['매력']` 한 줄(옛 키도 받음). `extract`(`:498`)는 새 이름 `매력`을 낸다.
  3. 명세 20개와 생성기 셋은 고치지 않는다(다시 만들지 않음). 까닭: 키 이름은 게임에 나가지 않고, 바꾸면 추적 파일 20개가 한꺼번에 바뀐다.
  4. `tools/pctf/trees/README.md:57`의 `힘 민첩 지능 카리스마`를 `힘 민첩 지능 매력(옛 표기 카리스마도 받음)`으로.
- 미치는 곳: `STAT_ROWS[..][2]`를 읽는 곳 — `pctf_const.py:538`, `tree_cfg.py:35`·`:498`, `tree_audit.py`(`힘`·`승마` 등만 읽고 이 이름은 안 읽음). `test_tree_cfg.py:115-119`(추출 → 재컴파일 동일: 추출이 `매력`을 내고 컴파일이 받으므로 통과), `:184-207`(병종별 대조: 양쪽 모두 추출을 거쳐 `매력`). `PCTF2-C09`의 범위 검사는 `STAT_OF`로 찾으므로 두 이름 모두 같은 범위. 같은 파일: 0-2(`tree_cfg.py`의 마지막 차례. `pctf_const.py`에서는 뒤에 `R2-WC24-P`가 `:461`·`:538`을 고친다 — 이 항목은 `:161`·`:460`만 고친다). Pendor Tweaks의 `카리스마 1당 규모`(`docs/FEATURES.md:82`)는 다른 단위라 건드리지 않는다.
- 통과 조건: `test_core.py`의 `t_terms`(`:3204`)에 — 능력치 화면 넷째 줄 글이 `매력 (3~999)`이고 `C.QSTR['v_attr']`에 `카리스마`가 없다(지금 거짓). `test_tree_cfg.py`에 — `stats`에 `카리스마: 10`을 둔 명세와 `매력: 10`을 둔 명세의 컴파일 결과가 같고(지금은 `매력`이 `KeyError`), 추출한 병종의 키가 `매력`.
- 게임 확인: 능력치 화면(병종 편집 → 능력치) 넷째 줄이 `매력 (3~999)`, 미리보기의 속성 줄이 `힘 n  민첩 n  지능 n  매력 n`. 줄 길이가 줄어 자리가 어긋나지 않는지 본다.
- 세이브·번호: 새 레코드 없음(`stat3`·`v_attr` 내용만 바뀜). 공용 파일의 키(`a<번호>`)는 이름과 무관해 그대로다.

### R2-WC24-P (하) 병종 공방의 숙련·속성 이름 `폴암`·`석궁`·`투척`·`힘`·`지능`이 게임 번역과 다르다
- 묶음: 화면
- 원장·시나리오: 없음(`RULES2.md` R11·R23: 게임 한국어 이름. 판정 `docs/final2/work/G2R2_FINDINGS.md`의 WC24 줄 — 군사 지휘 쪽은 기사단 요새 단위의 `R2-WC24`가 고치고, 병종 공방 쪽은 그 단위가 새 후보로 넘긴 것), 능력치 화면·미리보기
- 지금(`V086` 뒤): 게임 번역의 숙련 이름은 `한손 무기`·`양손 무기`·`장병기`·`활`·`쇠뇌`·`투척 무기`·`화기`다(`build\final2\base\base15\languages\ko\ui.csv:269-275`). 병종 공방은 화면 두 곳에서 다른 이름을 보인다.
  - 능력치 화면의 숙련 탭 이름표: `tools/pctf/pctf_const.py:162-163`의 `STAT_ROWS` 이름 `폴암`·`석궁`·`투척`이 `:538`에서 문구 `stat6`(`폴암 (0~999)`)·`stat8`(`석궁 (0~999)`)·`stat9`(`투척 (0~999)`)가 되어 `tools/pctf/pctf_screens.py:1365`(`text(f'stat{g}', 180, y + 6, 940, flags=0)`)에 나온다.
  - 미리보기의 숙련 줄: `pctf_const.py:461` `v_prof` = `{!}한손 {reg1}  양손 {reg2}  폴암 {reg3}^활 {reg4}  석궁 {reg5}  투척 {reg6}  화기 {reg7}`(`pctf_screens.py:2116`, x 68·y 444·크기 920).
  - 속성 탭 이름표와 미리보기의 속성 줄: `STAT_ROWS`(`:160`)의 `힘`·`지능`이 문구 `stat0`(`힘 (3~999)`)·`stat2`(`지능 (3~999)`)와 `:460` `v_attr`에 나온다. 게임 번역은 `근력`·`지력`이다(같은 `ui.csv:92-95`).
  - `STAT_ROWS`의 이름은 화면 글이면서 명세의 능력치 키이기도 하다: `tools/pctf/tree_cfg.py:35` `STAT_OF`(읽기)·`:498`(추출), `tools/pctf/tree_audit.py:41` `PROF_OF`와 `:90`·`:103-125`(`s.get('투척')` 꼴로 읽음), 생성기 `tools/pctf/trees/build_phoenix12.py:30`·`:343-346`·`:424`, 명세 20개(파일마다 병종 수만큼).
- 증거: `ev_x5.py`(출력 `ev_x5.out`, 문구는 메모리에서만 바꾸고 되돌림) — 지금 문구 `stat6 폴암 (0~999)`·`stat8 석궁 (0~999)`·`stat9 투척 (0~999)`. 숙련 탭 이름표의 오른쪽 끝: 지금 `stat4`·`stat5` 321.9, `stat6`·`stat8`·`stat9` 280.6, 같은 줄 `-` 버튼의 왼쪽 끝 492.0. 새 이름으로는 `stat6` 297.5, `stat8` 280.6, `stat9` 321.9. 미리보기 `v_prof`: 지금 상자 (68, 323.8), 새 글(아래 방법 2)은 값 20에서 오른쪽 끝 366.1, 값이 모두 999일 때 폭 329.4·오른쪽 끝 397.4, 왼쪽 카드의 오른쪽 끝 482. 새 문구로 배치 시험 `t_terms`·`t_words`·`t_stats_zone`·`t_other_zone`이 통과한다.
- 바라는 동작: 능력치 화면과 미리보기의 숙련·속성 이름이 게임과 같다(`장병기`·`쇠뇌`·`투척 무기`·`근력`·`지력`, 미리보기는 `한손 무기`·`양손 무기`까지). 명세의 키(`폴암`·`석궁`·`투척`·`힘`·`지능`)와 그것을 읽는 도구·생성기·명세 파일은 그대로다.
- 방법(이름표만 바꾸고 `STAT_ROWS`의 이름은 그대로 둔다. 까닭: 그 이름을 키로 읽는 곳이 `tree_audit.py`·생성기 둘·명세 20개에 퍼져 있어, 이름을 바꾸면 추출(`tree_cfg.py:498`)이 새 이름을 내고 감사 도구가 옛 이름으로 읽어 숙련을 0으로 보게 된다. `V086`의 `카리스마`는 감사 도구가 읽지 않는 이름이라 그쪽은 이름을 바꿨다):
  1. `pctf_const.py`: `STAT_ALL`을 만드는 줄(`:170` 부근, `STAT_EXTRA` 아래) 뒤에 `STAT_SHOWN = {'힘': '근력', '지능': '지력', '폴암': '장병기', '석궁': '쇠뇌', '투척': '투척 무기'}     # 화면에 보이는 이름(게임 번역). 명세의 키는 STAT_ROWS의 이름 그대로` 한 줄. `:538`의 `f'{{!}}{r[2]} ({r[4]}~{r[5]})'`를 `f'{{!}}{STAT_SHOWN.get(r[2], r[2])} ({r[4]}~{r[5]})'`로.
  2. `:461` `v_prof`의 값을 `{!}한손 무기 {reg1}  양손 무기 {reg2}  장병기 {reg3}^활 {reg4}  쇠뇌 {reg5}  투척 무기 {reg6}  화기 {reg7}`로(줄 나눔 `^`의 자리와 `{reg}` 차례는 그대로).
  3. `:460` `v_attr`(`V086` 뒤 `{!}힘 {reg1}  민첩 {reg2}  지능 {reg3}  매력 {reg4}`)의 `힘`을 `근력`, `지능`을 `지력`으로. `V086` 앞의 글보다 한글 한 자가 줄므로 자리는 문제되지 않는다.
- 미치는 곳: 문구 수 549·키 이름·차례는 그대로다(레코드 번호 불변, 0-1의 지킴이가 본다). 슬롯·공용 파일 키(`a<번호>`·`f<Pool>`)는 이름과 무관하다. 건드리지 말 곳: `pctf_const.py:252-253`의 `EQ_GROUPS`(`폴암`·`석궁과 볼트`·`투척과 총기`는 아이템 종류 묶음 이름이지 숙련 이름이 아니다), `tree_audit.py:37`의 `TYPES`(아이템 종류)·`:41`의 `PROF_OF`(감사 보고서 글, 게임에 나가지 않는다), `tools/pctf/trees/README.md:57`(명세 키 목록 — 키는 그대로다). 같은 파일: 0-2(`pctf_const.py`·`test_core.py`의 이 단위 마지막 차례. `V086`이 `:161`·`:460`을 먼저 고치고 이 항목이 그 위에 `:460`을 고친다).
- 통과 조건: `tools/pctf/test_core.py`의 `layout_tests`에
  1. `t_terms`(`:3204`)의 끝에 — `assert (Q['stat6'], Q['stat8'], Q['stat9']) == ('장병기 (0~999)', '쇠뇌 (0~999)', '투척 무기 (0~999)'), (Q['stat6'], Q['stat8'], Q['stat9'])`와 `assert Q['v_prof'].startswith('한손 무기 {reg1}  양손 무기 {reg2}  장병기 {reg3}^활 ') and not any(w in Q['v_prof'] for w in ('폴암', '석궁')), Q['v_prof']`. 지금 코드에서 거짓(`폴암 (0~999)`…). 이어서 `assert (Q['stat0'], Q['stat2']) == ('근력 (3~999)', '지력 (3~999)') and Q['v_attr'] == '{!}근력 {reg1}  민첩 {reg2}  지력 {reg3}  매력 {reg4}', (Q['stat0'], Q['stat2'], Q['v_attr'])`(지금 거짓).
  2. 새 배치 시험 `t_prof_names`를 `t_other_zone` 뒤에 두고 `checks`(`:3402-3411`)에 `('R2-WC24 숙련 이름의 폭', t_prof_names)`로 등록한다. 내용: (가) `t_stats_zone`(`:3048`)과 같은 식으로 능력치 화면을 그리고 숙련 탭을 누른 뒤(`vm.run('pctf_s_open', 7)` → `C.build_stats` → `shot` → `fire(vm, event, vm.slot(C.S_OV + C.K_S_TAB + 1))` → `bx = shot(vm, load, PLANE)`), 이름이 `stat`으로 시작하는 글자 상자마다 오른쪽 끝이 그 화면 `-` 버튼(이름 `s_minus`)의 가장 왼쪽 끝보다 작다. (나) 미리보기 줄: `max(glyph_w(ln, 18, 8, 9) for ln in <v_prof의 글에서 {!}를 떼고 {reg1}~{reg7}을 999로 바꾼 것>.split('^')) * 0.92 + 68 <= 482`(크기 920에서의 폭. 482는 왼쪽 카드의 오른쪽 끝 — `t_other_zone`이 미리보기에서 쓰는 판 상자에서 읽는다).
  - `py -I -X utf8 "E:/Toybox's/MBB Toybox/tools/pctf/test_core.py" --layout < /dev/null` 출력에 `  통과  DSN-41 공통 용어`와 `  통과  R2-WC24 숙련 이름의 폭`이 있다(1번 단정만 넣은 지금 코드에서는 `  실패  DSN-41 공통 용어: …`. 2번은 지금 이름으로도 참인 폭 지킴이다 — 등록되었는지를 출력의 이름으로 본다).
- 게임 확인: 병종 편집 → 능력치 → 속성 탭의 첫째·셋째 줄이 `근력 (3~999)`·`지력 (3~999)`, 미리보기 속성 줄이 `근력 n  민첩 n  지력 n  매력 n`. 숙련 탭의 셋째·다섯째·여섯째 줄 이름이 `장병기 (0~999)`·`쇠뇌 (0~999)`·`투척 무기 (0~999)`이고 `-` 버튼과 겹치지 않는다. 미리보기의 숙련 두 줄이 `한손 무기 n  양손 무기 n  장병기 n` / `활 n  쇠뇌 n  투척 무기 n  화기 n`이고 왼쪽 카드 안에 든다(숙련을 999로 둔 병종으로도 한 번).
- 세이브·번호: 새 레코드 없음(`stat0`·`stat2`·`stat6`·`stat8`·`stat9`·`v_attr`·`v_prof` 내용만 바뀜). 슬롯·공용 파일·명세 키 그대로.

## 3. 문서

### PCTF2-D03 (하) 숫자 칸 잘림이 `HANDOFF.md` 163행에만 있다
- 묶음: 문서
- 원장·시나리오: `PCTF2-L15`, 없음
- 지금: `HANDOFF.md:163` "승급 경험치 숫자 칸이 5자리 값의 앞자리를 잘라 보인다(12,000 → `2000`). 목표 63은 약 6.8만 번으로 한도 안이지만 게임에서 보지 않았다." `docs/TROUBLESHOOTING.md:176`(8절 '숫자 상자의 값이 뒤 네 자리만 보인다' 줄)의 근거 칸은 Pendor Tweaks만 가리킨다. `docs/ui/08-implementation-tracking.md:49`(S20 줄) "병종별 승급 비용·주급 숫자 상자".
- 증거: 문서 `HANDOFF.md:163` ↔ 코드 `tools/pctf/pctf_screens.py:200`·`:205`·`:210`(고친 뒤에는 글자 상자), `tools/pctf/pctf_const.py:81`(고친 뒤 `LV_MAX = 62`). `PCTF2-U01`·`V078`이 들어가면 163행의 두 문장이 모두 틀린 줄이 된다.
- 바라는 동작: 세 문서가 고친 뒤의 사실을 적는다.
- 방법(`PCTF2-U01`·`V078`을 고친 뒤에):
  1. `HANDOFF.md:163`의 두 문장을 지우고 사실로 바꾼다: "승급 비용·주급·승급 경험치 칸은 글자 상자다(다섯 자리 이상, <고친 날>). 목표 레벨은 62까지다(63은 엔진이 1979로 만든다, 2026-12-11 게임 확인)". 같은 줄의 앞부분(전투 확인 V1~V4)은 그대로.
  2. `docs/TROUBLESHOOTING.md:176`의 근거 칸에 PCTF 병종 편집의 세 칸도 같은 조치임을 덧붙인다(같은 줄 안에서, 예: "PCTF 병종 편집의 승급 비용·주급·승급 경험치도 같은 방식 `tools/pctf/pctf_screens.py`"). 새 줄·새 절은 만들지 않는다.
  3. `docs/ui/08-implementation-tracking.md:49`의 "병종별 승급 비용·주급 숫자 상자"를 "병종별 승급 비용·주급·승급 경험치 글자 상자(다섯 자리 이상)"로.
  4. `docs/FEATURES.md` 13절(`:217-220`)에는 줄을 더하지 않는다 — 고친 뒤에는 알려진 제한이 아니다.
- 미치는 곳: `ITEMS`가 바란 "9-1절과 '풀리지 않은 것'의 새 줄"은 초안 규칙(세 문서는 틀린 줄만)에 따라 지시하지 않았다. 통합 단위(`BLD`)의 같은 건과 겹치지 않게 163행은 한 번만 고친다. `docs/ui/03-layout-spec.md:31`·`docs/ui/06-engine-limitations.md:23`의 "숫자 상자 16곳"은 세는 기준을 확인하지 못해 고치지 않는다(`PCTF2-U01` 뒤에는 병종 공방의 숫자 상자가 세 곳 줄어든다).
- 통과 조건: `grep -n "2000\`\|6.8만" HANDOFF.md`가 163행을 내지 않는다(지금은 낸다). `grep -n "숫자 상자" docs/ui/08-implementation-tracking.md`의 S20 줄에 `승급 비용`이 없다.
- 게임 확인: 없음
- 세이브·번호: 해당 없음(문서)

### PCTF2-D05 (하) `trees/README.md`의 `level` 범위가 코드와 다르다
- 묶음: 문서
- 원장·시나리오: `PCTF2-L15`, 없음
- 지금: `tools/pctf/trees/README.md:56` "| `level` | 목표 레벨(1~63, 올리기만 됨) |". 코드는 `tools/pctf/tree_cfg.py:260-263`에서 0~`C.LV_MAX`를 받는다(0은 지정 없음 — `:265`가 0을 쓰면 공용 파일에 키가 안 생긴다 `:279`).
- 증거: 문서 `README.md:56` ↔ 코드 `tree_cfg.py:262` `0 <= int(nd[key]) <= lim`, `pctf_const.py:81`(`V078` 뒤 62). `ev_tree.py`: `level 64는 범위(0~63) 밖`(아래 끝이 0).
- 바라는 동작: 문서가 0~62와 0의 뜻을 적는다.
- 방법: `V078`을 고친 뒤 `:56`을 "| `level` | 목표 레벨(0~62, 0이나 적지 않으면 지정 없음. 올리기만 됨. 63은 엔진이 1979로 만들어 받지 않는다) |"로.
- 미치는 곳: 같은 파일: `V086`(`:57`)·`PCTF2-T07`(명령 설명 한 줄)과 줄이 다르다. 순서 무관.
- 통과 조건: `grep -n "1~63" tools/pctf/trees/README.md`가 빈 결과(지금 56행).
- 게임 확인: 없음
- 세이브·번호: 해당 없음(문서)

### V080 (중, 문서) 전투 뒤 부대 창에 승급 버튼이 둘 보이는 것이 기능 문서에 없다
- 묶음: 문서
- 원장·시나리오: `PCTF2-L01`, `PCTF2-G01`(관찰 `PCTF2-S05`)
- 지금: `docs/FEATURES.md:217` "부대 화면의 승급 버튼 수를 갈래 수에 맞추는 것은 내 부대 보기 창과 교환 계열 창(모드 1·6·7)에서 된다(…). 게임에서는 요새 주둔군 교환만 봤고, …". 코드는 `tools/pctf/pctf_const.py:147` `PWM_EXCHANGE = (1, 6, 7)`만 쌍둥이로 바꾼다(`tools/pctf/core_patch.py:273-278`). 전투 결과 창(모드 4)은 일부러 뺐다(`pctf_const.py:146` 주석).
- 증거: 문서 `docs/FEATURES.md:217` ↔ 코드 `pctf_const.py:147`. 캡처 `build\final2\shots\G2\PCTF2-G01x_T1_postbattle_party_window_two_upgrade_buttons.png`, `build\final2\logs\G2_obs.md:118`(전투 뒤 포로 획득 창에서 승급 버튼이 두 개).
- 바라는 동작: 알려진 제한 줄이 "전투 뒤 창에서는 버튼이 둘로 보인다"를 적는다.
- 방법: `:217`의 같은 줄 안에 한 문장을 덧붙인다: "전투 결과의 포로·병력 창(모드 4)은 뺐다: 승급 대상이 하나인 병종도 버튼이 둘로 보이고, 어느 쪽을 눌러도 같은 병종으로 승급한다(2026-12-11 게임 확인)." 모드 번호 4와 뺀 까닭은 코드 주석 `pctf_const.py:146`("전투 결과(4)는 지도 프레임 없이 다음 장면으로 이어져 2026-11-26부터 뺀다")에 있다. "어느 쪽을 눌러도 같은 병종으로 승급한다"는 `G2_obs.md:118`의 관찰에 있는 만큼만 적는다(관찰에 없으면 그 구절을 뺀다).
- 미치는 곳: 같은 줄(`:217`)을 `R2-C27`도 고친다 — 한 번에 고친다. 같은 줄의 커밋 표기(`39c29cd`)는 통합 단위 쪽 항목(`BLD-D10`)의 몫이라 건드리지 않는다.
- 통과 조건: `grep -n "전투 결과" docs/FEATURES.md`가 217행을 낸다(지금은 안 낸다).
- 게임 확인: 없음(관찰은 이미 있다)
- 세이브·번호: 해당 없음(문서)

### R2-C22 (하, 문서) 레벨은 올리기만 된다는 것이 기능 문서에 없다
- 묶음: 문서
- 원장·시나리오: `PCTF2-L16`, `PCTF2-G09`
- 지금: `docs/FEATURES.md:47` "| 병종 편집 | 이름, 유형(…), 승급 비용, 주급, 목표 레벨, 승급 경험치를 편집. … |" — 올리기만 된다는 말이 없다. 코드 `tools/pctf/pctf_const.py:78`("엔진에 레벨 지정·감소 연산이 없어 `add_xp_to_troop`으로 올리기만 한다"), `tools/pctf/pctf_screens.py:329`(낮추기 거부 `ws_lv_low`).
- 증거: 문서 `docs/FEATURES.md:47` ↔ 코드 `pctf_const.py:78`·`pctf_screens.py:329`. `build\final2\logs\G2_obs.md:379`(목표 8인 신병이 38레벨로 보임 — 그 자리를 전에 더 높이 올린 세이브), 판정 `build\final2\g2r2\verdict_C.md:92`.
- 바라는 동작: 기능 정의 줄이 제한을 적는다.
- 방법: `:47`의 "목표 레벨"을 "목표 레벨(1~62, 올리기만 된다. 그 자리의 레벨이 이미 더 높으면 낮아지지 않는다)"로 바꾼다(`V078` 뒤의 상한). 같은 줄의 나머지는 그대로.
- 미치는 곳: `docs/TROUBLESHOOTING.md:205`(레벨을 낮출 수 없다)는 이미 있다 — 그대로. 같은 문서: `V080`·`R2-C27`(`:217`)과 줄이 다르다. 같은 줄(`:47`)을 `PCTF2-N01-D`도 고친다 — 한 번에.
- 통과 조건: `grep -n "올리기만" docs/FEATURES.md`가 47행을 낸다(지금은 안 낸다).
- 게임 확인: 없음
- 세이브·번호: 해당 없음(문서)

### R2-C27 (하, 문서) 교환 창 안에서 같은 이름이 두 줄로 보이는 것이 기능 문서에 없다
- 묶음: 문서
- 원장·시나리오: `PCTF2-L02`, `PCTF2-G02`(화면 `PCTF2-S04`)
- 지금: `docs/FEATURES.md:217`에 교환 창에서 쌍둥이 병종이 원래 병종과 따로 보인다는 말이 없다. 코드는 창이 열려 있는 동안 본대 스택을 쌍둥이로 바꿔 두고(`tools/pctf/core_patch.py:273-278`), 닫힌 뒤 모든 부대를 훑어 되돌린다(`tools/pctf/pctf_scripts.py:1609-1619`).
- 증거: 문서 `docs/FEATURES.md:217` ↔ 코드 `pctf_scripts.py:1609-1619`. 캡처 `build\final2\shots\G2\PCTF2-S04_T1_stack_moved_to_garrison.png`, `build\final2\logs\G2_obs.md:390`(창 안에서 주둔군 쪽에 `불사조 약탈자 (12)`와 `불사조 약탈자 (1)` 두 줄, 닫고 다시 열면 `(13)` 한 줄), 판정 `build\final2\g2r2\verdict_C.md:96`.
- 바라는 동작: 알려진 제한 줄이 "창 안에서는 두 줄, 닫으면 합쳐진다"를 적는다.
- 방법: `:217`의 같은 줄 안에 한 문장을 덧붙인다: "교환 창이 열려 있는 동안 넘긴 병력은 상대 쪽에 같은 이름의 줄이 하나 더 생겨 보이고, 창을 닫으면 한 줄로 합쳐진다(2026-12-11 게임 확인)." `PCTF2-C01`을 고친 뒤라면 "합쳐질 때 경험치와 승급 가능 수도 옮긴다"는 적지 않는다(게임에서 수치를 확인하지 못함).
- 미치는 곳: 같은 줄을 `V080`과 함께 한 번에 고친다.
- 통과 조건: `grep -n "한 줄로 합쳐" docs/FEATURES.md`가 217행을 낸다(지금은 안 낸다).
- 게임 확인: 없음(관찰은 이미 있다)
- 세이브·번호: 해당 없음(문서)

### PCTF2-N01-D (하, 문서) 이미 레벨 1979가 된 병종은 그대로 남는다
- 묶음: 문서
- 원장·시나리오: `PCTF2-L05`·`PCTF2-L16`, 없음(조정 5로 더한 항목)
- 지금: `docs/TROUBLESHOOTING.md:205` "레벨을 낮출 수 없다, 불러온 레벨이 목표보다 높다 | … | 올리기만 된다. 정확한 레벨은 그 자리를 쓴 적 없는 세이브에서"에 1979가 없다. 코드에 레벨을 내리는 연산이 없다(`tools/pctf/pctf_const.py:78` 주석).
- 증거: 문서 `docs/TROUBLESHOOTING.md:205` ↔ `build\final2\logs\G2_obs.md:65`(목표 63을 적용한 자리가 레벨 1979, 저장하지 않은 실행). `V078` 앞의 빌드로 63을 적용하고 저장한 세이브가 있으면 그 자리는 고친 뒤에도 1979다.
- 바라는 동작: 내릴 연산이 없어 그대로 둔다는 것이 알려진 제한으로 문서에 있다(코드는 고치지 않는다).
- 방법: `docs/TROUBLESHOOTING.md:205`의 같은 줄에 덧붙인다 — 증상 칸에 "레벨이 1979로 보인다", 원인 칸에 "목표 63을 적용하면 엔진이 1979로 만들었다(<고친 날> 전 빌드)", 조치 칸에 "내릴 수 없다. 그 Pool 자리를 쓰지 않거나 그 자리를 쓴 적 없는 세이브에서 쓴다. 지금은 목표가 62에서 멈춘다". `docs/FEATURES.md:47`은 `R2-C22`가 고치는 글 끝에 "(전에 63을 적용해 1979가 된 자리는 그대로 남는다)"를 함께 넣는다. 새 줄·새 절은 만들지 않는다.
- 미치는 곳: 같은 줄을 고치는 항목 — `R2-C22`(`docs/FEATURES.md:47`)와 한 번에.
- 통과 조건: `grep -n "1979" docs/TROUBLESHOOTING.md docs/FEATURES.md`가 205행과 47행을 낸다(지금은 빈 결과).
- 게임 확인: 없음
- 세이브·번호: 해당 없음(문서)

### PCTF2-N02-D (하, 문서) 인계 문서의 병종 공방 슬롯 끝 번호가 예약표와 다르다
- 묶음: 문서
- 원장·시나리오: 없음(지시서를 쓰다 나온 것, `R2-WC02`의 새 슬롯에 딸림)
- 지금(지시서 1·2와, 지시서 3에서 앞 차례인 `X-D01` 뒤): `HANDOFF.md:220`의 병종 공방 구절이 "PCTF 16350(`E_FROM`)까지(빈 슬롯은 16351부터)"다(같은 줄의 '파티 슬롯 900~902' 구절은 `X-D01`이 먼저 고쳐 놓았다. 이 항목은 그 구절을 건드리지 않는다). 예약표(`tools/pctf/pctf_const.py`의 `check_slot_ranges`)에는 `x_map` 구역이 16360부터 30칸(`X_MAP = 16360`, `:200`, `X_FILES = 30`)이라 끝이 16389다. 같은 글이 `docs/pctf-unsupported-features-plan.md:29`("…`E_FROM` 16350 다음, 16351~)에 두고…")에도 있다.
- 증거: `tools/pctf/pctf_const.py:200`·`:666`(`('x_map', X_MAP, X_MAP + X_FILES)`), `HANDOFF.md:220`. `ev_slot.py`: 예약표 구역의 끝은 16389이고 16351~16359는 어느 구역에도 들지 않는다. 지시서 1·2의 어느 항목도 16350 위 구역을 바꾸지 않는다(이 단위가 더하는 슬롯은 14341 하나, `R2-WC02`).
- 바라는 동작: 인계 문서가 병종 공방이 쓰는 데이터 병종 슬롯의 끝과 빈 자리를 예약표대로 적는다.
- 방법:
  1. `HANDOFF.md:220`의 그 구절(`PCTF 16350(`E_FROM`)까지(빈 슬롯은 16351부터)`)을 `PCTF 16389까지(`check_slot_ranges`의 구역표가 기준. 16351~16359는 비어 있고 빈 슬롯은 16390부터. 화면 상태 줄의 겹침 번호는 14341 `UI_STATUS_OV`)`로 바꾼다. 줄의 다른 구절은 그대로 둔다.
  2. `docs/pctf-unsupported-features-plan.md:29`는 검토안(사용자 결정 전의 계획 문서)이므로 `16351~` 바로 뒤에 `(16360~16389는 2026-12 군단 파일 자리 표가 씀. 지금 빈 곳은 `HANDOFF.md` 8절)` 한 구절만 덧붙인다.
- 미치는 곳: 지시서 3의 끝에서 통합 단위의 `BLD-D02`가 이 두 줄의 글을 확인만 한다(그 항목은 글을 고치지 않는다. 확인 조건이 `빈 슬롯은 16351부터` 0건, `16389` 1건 이상, 계획 문서의 `16360~16389` 1건 이상, `903~905` 1건 이상이므로 위 방법의 글에서 `16389`·`16360~16389`를 다른 표기로 바꾸지 않는다). 같은 줄: `X-D01`(앞) → 이 항목.
- 통과 조건: `grep -c "빈 슬롯은 16351부터" "E:/Toybox's/MBB Toybox/HANDOFF.md"`가 0(지금 1), `grep -c "16389" "E:/Toybox's/MBB Toybox/HANDOFF.md"`가 1 이상(지금 0), `grep -c "UI_STATUS_OV" "E:/Toybox's/MBB Toybox/HANDOFF.md"`가 1(지금 0), `grep -c "16360~16389" "E:/Toybox's/MBB Toybox/docs/pctf-unsupported-features-plan.md"`가 1(지금 0).
- 게임 확인: 없음
- 세이브·번호: 해당 없음(문서)

## 4. 항목 대조

| ITEMS의 ID | 지시서의 자리 | 상태 |
| --- | --- | --- |
| PCTF2-U01 | 2절 `PCTF2-U01` | 썼음 |
| PCTF2-C01 | 1절 `PCTF2-C01` | 썼음 |
| PCTF2-C02 | 1절 `PCTF2-C02` | 썼음 |
| PCTF2-C03 | 1절 `PCTF2-C03` | 썼음 |
| PCTF2-C04 | 1절 `PCTF2-C04` | 썼음 |
| PCTF2-C05 | 1절 `PCTF2-C05` | 썼음 |
| PCTF2-C06 | 1절 `PCTF2-C06` | 썼음 |
| PCTF2-C07 | 1절 `PCTF2-C07` | 썼음 |
| PCTF2-C08 | 1절 `PCTF2-C08` | 썼음 |
| PCTF2-C09 | 1절 `PCTF2-C09` | 썼음 |
| PCTF2-C10 | 1절 `PCTF2-C10` | 썼음 |
| PCTF2-C11 | 1절 `PCTF2-C11` | 썼음 |
| PCTF2-C12 | 1절 `PCTF2-C12` | 썼음 |
| PCTF2-C13 | 1절 `PCTF2-C13` | 썼음 |
| PCTF2-C14 | 1절 `PCTF2-C14` | 썼음 |
| PCTF2-C15 | 1절 `PCTF2-C15` | 썼음 |
| PCTF2-T01 | 1절 `PCTF2-T01` | 썼음(`V078` 결정에 따라 단정의 방향을 바꿈: 63 도달 → 63은 넣지 않음) |
| PCTF2-T02 | 1절 `PCTF2-T02` | 썼음 |
| PCTF2-T03 | 1절 `PCTF2-T03` | 썼음 |
| PCTF2-T04 | 1절 `PCTF2-T04` | 썼음 |
| PCTF2-T05 | 1절 `PCTF2-T05` | 썼음 |
| PCTF2-T06 | 1절 `PCTF2-T06` | 썼음 |
| PCTF2-T07 | 1절 `PCTF2-T07` | 썼음 |
| PCTF2-D03 | 3절 `PCTF2-D03` | 썼음(새 줄 추가는 지시하지 않음 — 세 문서는 틀린 줄만 고친다) |
| PCTF2-X01 | 1절 `PCTF2-X01` | 썼음 |
| PCTF2-C16 | 1절 `PCTF2-C16` | 썼음 |
| PCTF2-C17 | 1절 `PCTF2-C17` | 썼음 |
| PCTF2-C18 | 1절 `PCTF2-C18` | 썼음 |
| PCTF2-D04 | 1절 `PCTF2-D04` | 썼음(문서 대신 도구를 고치는 쪽으로 정해 코드 묶음에 둠) |
| PCTF2-D05 | 3절 `PCTF2-D05` | 썼음 |
| V077 | 2절 `PCTF2-U01` | 다른 항목에 합침(`PCTF2-U01`) |
| V078 | 1절 `V078` | 썼음 |
| V079 | 1절 `PCTF2-C03` | 다른 항목에 합침(`PCTF2-C03`) |
| V080 | 3절 `V080` | 썼음 |
| V086 | 2절 `V086` | 썼음 |
| O30 | 2절 `O30` | 썼음(`R2-WC46`과 한 항목) |
| R2-WC02 | 2절 `R2-WC02` | 썼음(조정 5: `need_sel`을 비롯해 같은 꼴 갈래 전부를 합쳐 `pctf_ui.py` 한 곳에서 고침. 상태 줄 겹침 번호는 데이터 병종 슬롯 14341에 보관) |
| R2-WC05 | 2절 `R2-WC05` | 썼음 |
| R2-C22 | 3절 `R2-C22` | 썼음 |
| R2-C27 | 3절 `R2-C27` | 썼음 |
| PCTF2-N01(조정 5로 더함) | 1절 `PCTF2-N01` | 썼음 |
| PCTF2-N01의 문서 쪽(조정 5로 더함) | 3절 `PCTF2-N01-D` | 썼음 |
| 슬롯 끝 번호 문서 줄(검수 세션이 더함) | 3절 `PCTF2-N02-D` | 썼음(`BLD-D02`의 확인 조건과 글을 맞춤) |
| 병종 공방의 숙련 이름(기사단 요새 `R2-WC24`에서 넘어옴, 검수 세션이 더함) | 2절 `R2-WC24-P` | 썼음(화면에 보이는 이름만 바꾸고 명세 키는 그대로) |

`NEEDS_CONTEXT`: 없음.
