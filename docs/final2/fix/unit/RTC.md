# 수정 지시서 단위 파일 — RTC

- 단위: 전장 지휘(빌드 19단계). 생성기 `tools/wbmerge/rtc_patch.py`, 시험 `tools/wbmerge/test_rtc.py`.
- 줄임: 아래에서 `rtc:N`은 `tools/wbmerge/rtc_patch.py`의 N행, `t:N`은 `tools/wbmerge/test_rtc.py`의 N행이다(2026-12-12 `docs/final2-review` 브랜치 기준. 앞 항목을 고치면 줄이 밀리므로 이름으로 다시 찾는다).
- 증거 스크립트: `build\final2\g4\tmp_RTC\probe.py`(출력 `probe.out`). 돌린 명령: `py -I -X utf8 probe.py "E:/Toybox's/MBB Toybox/build/er2/base18" "E:/Toybox's/MBB Toybox/tools/wbmerge" "E:/Toybox's/MBB Toybox/build/final2/g4/tmp_RTC" < /dev/null`. 아래 `P1`~`P21`은 그 출력 줄의 머리 글자다. 폭 어림은 같은 폴더 `width3.py`·`width4.py`·`width5.py`, 해석기 장면의 화면 좌표는 `geo.py`·`geo2.py`·`geo3.py`, 해석기 변형 확인은 `prop_run.py`(출력 `prop_run.out`·`prop_run0.out`). 뒤의 것들은 같은 인자(`<tools/wbmerge> <base18> <tmp_RTC>`)로 돌렸다. 이 스크립트들은 `지금`의 증거일 뿐이다. 작업자는 고치지 않으며, **통과 조건은 모두 저장소 시험(`test_rtc.py`)의 단정이나 저장소 파일에 대한 명령**으로 적었다.
- 기준 빌드: `build\er2`(모듈 txt는 `build\er2\module`, 단계별 산출물은 `build\er2\base18`·`build\er2\19_rtc` 등. 읽기만 했다). 단위 시험의 입력은 `build\final2\base\base18`(같은 생성 결과)이다.
- 항목 54건 → 초안 항목 36개(코드 17, 화면 9, 문서 10), 합친 것 18건(그 가운데 `RTC-X01`은 빌드 단위 `BLD-X01`에 합침), `NEEDS_CONTEXT` 0건.

## 0. 여러 항목이 함께 쓰는 것 (먼저 읽는다)

- **새 전역 변수 2개**(지금 끝 `rtc_bh` = 2996번, 외교가 3000번부터라 남은 칸 3. `P21`). `VARS`(`rtc:79-107`) **끝에 이 순서로** 더한다. 고친 뒤 남은 칸 1(2999번). 이 단위의 어느 항목도 변수를 더 쓰지 않는다.
  - 2997 `rtc_fl`: 깃발 묶음. 비트 값 1 = 이 전투에서 정지 덮기 알림을 이미 냄(`V003`), 2 = 이 전투 템플릿에 PoP 사망 카메라 트리거가 없음(`RTC-C01`), 4 = 덮어야 할 원본 이동 명령이 왔음(`RTC-C09`), 8 = 설정 화면이 `기본값` 확인 창 상태(`V016`). `VARS`에 더하는 것과 시작 트리거 `TRIGGERS[0]`(`rtc:1137-1143`)의 `assign rtc_fl 0`(매 전투 비움)은 처음 쓰는 `RTC-C01`이 한다. 옛 세이브의 0은 '아무 깃발도 없음'이라 지금 동작과 같다.
  - `rtc_fl`을 다루는 연산은 세 꼴만 쓴다. 세우기: `val_or rtc_fl <비트>`. 지우기: `val_or rtc_fl <비트>`, `val_sub rtc_fl <비트>` 두 줄(먼저 세운 뒤 빼므로 지역 변수가 필요 없고 다른 비트를 건드리지 않는다). 읽기: `store_and :l<N> rtc_fl <비트>`, `gt :l<N> 0`(또는 `eq :l<N> 0`). `val_and`는 쓰지 않는다.
  - 2998 `rtc_ui_reset`: 설정 화면 `기본값` 버튼(확인 창에서는 `확인` 버튼)의 오버레이 번호(`V016`). 화면을 열 때마다 다시 정해지므로 세이브 값은 뜻이 없다.
- **새 에이전트 슬롯 3개**(전투 안에서만 살고 세이브에 남지 않는다. `port_features.SLOT_RESERVED`는 병종·부대 슬롯용이라 대상이 아니다. 지금 쓰는 것은 `SLOT_TK, SLOT_TX, SLOT_TY = 1210, 1211, 1212` `rtc:280`이고 `sai_patch.py:65`가 1210을 읽는다 — `SLOT_TK`의 뜻은 바꾸지 않는다. `tools` 아래 다른 생성기는 1213~1215를 쓰지 않는다): `SLOT_TN = 1213`(줄 자리 번호 + 1), `SLOT_TP = 1214`(그 줄의 한 줄 인원) — `U12`. `SLOT_DH = 1215`(대역이 처음 탄 말 에이전트 + 1) — `RTC-C06`.
- **새 스크립트**는 `NAMES`(`rtc:376-382`) 끝에(`rtc_line_join` 하나, `U12`), **새 문구**는 `TEXTS`(`rtc:304-362`) 끝에(`h2d`·`dep_off` = `V002`, `reset`·`esc`·`ask`·`ok`·`cancel` = `V016`), 트리거는 지금 14개의 **차례와 번호를 바꾸지 않고** 본문만 고친다(시험이 `TRIGGERS` 4·5·6·7·10·11·12·13번을 번호로 쓴다). 새 트리거는 없다.
- **시험 해석기 `VM`(`t:80-526`)에 더하는 것**은 그것을 처음 쓰는 항목에 적었다: `call_script` 실패 전파·늦은 쓰러짐·`val_or`(`RTC-T03`), 글자 오버레이의 플래그 저장(`RTC-T01`), `set_show_messages` 기록(`V004`), `show_object_details_overlay`(`V006`), `create_image_button_overlay`(`V016`). 새 속성은 `VM.reset()`(`t:87-110`)에서 초기화한다. `tools/wbmerge/test_sai.py`의 `VM`이 이 해석기를 물려받으므로(`test_sai.py:43`), 해석기를 고친 항목 뒤에는 `py -I -X utf8 tools/wbmerge/test_sai.py build/final2/base/base21 < /dev/null`도 실패 없이 끝나는지 본다.
- **전장 지휘 스스로 내는 이동 명령의 표시**: 명령 트리거 `TRIGGERS[11]`(`ti_on_order_issued`)은 스크립트가 낸 명령에도 온다고 본다(대형 버튼의 기존 막기 `rtc:834-835`가 그렇게 전제한다). 스스로 낸 명령은 그 바로 앞에 `assign rtc_ofrm 3`을 두어 표시하고(`rtc_ofrm`은 `TRIGGERS[7]`이 매 프레임 1씩 줄인다 `rtc:1156`), 명령 트리거는 `eq rtc_ofrm 0`일 때만 '원본에서 온 명령'으로 다룬다. 넣는 자리는 `RTC-C09`에 모아 적었다.
- **새 단정의 장면 만들기**: 항목이 '0절의 새 장면'이라 적은 곳은 새 인스턴스로 시작한다 — `v = VM(mod); v.files = {}; v.time = 1000; v.g['deathcam_on'] = 0; v.body = {v.player: Pos()}; v.exec(trig[0][1])`(`new_tests`의 첫머리 `t:659-661`과 같다. 시작 트리거가 전역 변수를 채운다). 자유 카메라가 필요하면 이어서 `v.exec(cam[-60.0])`, 매 프레임은 `frames(v, run, 1)`(`t:1228`), 병사는 `q = Pos(); q.o = [x, y, 0.0]; v.body[i] = q; v.teams[i] = 1; v.div[i] = <대형>`(`t:669-670`), 고른 대형은 `v.listen = {<대형>}`, 알림은 `v.msgs`(빠른 문자열 번호 `Q[…]`), 엔진 명령은 `v.orders`, 원본 스크립트 호출은 `v.calls`에 남는다. `cam`·`run`·`trig`는 시험 함수들이 인자로 받는 것이다(`run_vm`은 `t:1411` 뒤에 같은 이름으로 갖고 있다).
- **적용 순서**: 1절은 적힌 차례대로(지시서 1). 2절은 지시서 2, 3절(문서)은 지시서 3. 1·2절의 모든 항목이 `rtc_patch.py`와 `test_rtc.py`를 고치므로 항목마다 `같은 파일`에 부딪히는 자리만 적었다. 지시서 1에서 빌드 단위가 먼저 `rtc_patch.py`를 두 군데 고친다(`BLD-X01`: `--update-layout` 줄 삭제 `rtc:1600`, `BLD-C09`: `rtc:1325-1329`의 주석과 멈춤 문구). 이 단위의 항목은 그 결과 위에서 고친다.
- **공통 통과 조건**(모든 코드·화면 항목): `py -I -X utf8 tools/wbmerge/test_rtc.py build/final2/base/base18 < /dev/null`이 `결과: 실패 0건`으로 끝난다(이 시험은 `RTC_DECOY=0`으로 자기를 한 번 더 돌린다 `t:1774-1778`. 새 단정은 대역이 없는 빌드에서도 통과하거나 `if R.DECOY:` 안에 둔다). 항목의 `통과 조건`에 '새 단정'이라 적은 것은 **단정을 먼저 쓰고** 고치기 전에 `FAIL`로 나오는 것을 본 뒤 고친다. 19단계 출력의 레코드 수가 달라지므로 뒤 단계 시험(`test_dpl.py`·`test_sai.py`·`test_nfr.py`)과 설치 전 비교는 수정 세션의 마지막 전체 시험에서 본다.

## 1. 코드

### RTC-T03 (하) 시험 해석기가 엔진과 다르게 흉내 내는 곳을 맞춘다
- 묶음: 코드
- 원장·시나리오: RTC-L11, RTC-L18, RTC-L31 / 없음
- 지금: ① `VM.op`의 `call_script` 갈래(`t:310-319`)는 `self.block(...)`이 돌려주는 값(블록 밖 조건이 실패하면 `False`, `t:158-199`)을 버린다. 불린 스크립트가 맨 위 조건에서 실패해도 부른 쪽을 계속 돌린다(엔진은 부른 쪽 블록도 실패). `test_sai.VM`은 이미 그 값을 돌려준다(`test_sai.py:92-96`). ② `agent_deliver_damage_to_agent`(`t:397-400`)는 부르는 즉시 `self.alive = False; self.fallen = True`로 둔다. `rtc_body_back`의 기절(`rtc:504`) 뒤 같은 프레임에 `rtc_cam_off`가 `main_hero_fallen`(`rtc:418`)을 보는데 시험은 '이미 쓰러짐' 한쪽만 본다(`t:624-635`). ③ `VM.op`에는 `store_and`만 있고(`t:470`) `val_or`가 없다(`연산 없음` 단정 `t:525`). 뒤 항목(`RTC-C01`·`RTC-C09`·`V003`·`V016`)이 `val_or`를 쓴다.
- 증거: 코드 읽기(`t:313-317`에 반환값을 받는 줄이 없다. `grep -n "val_or" tools/wbmerge/test_rtc.py` 0건). ①만 넣은 해석기로 지금 시험을 돌려도 실패가 없다(`prop_run.py` → `prop_run.out` `ok` 800줄·`결과: 실패 0건`, `RTC_DECOY=0`은 `prop_run0.out` 766줄·0건). 곧 ①은 기존 단정을 깨지 않는다.
- 바라는 동작: (사용자에게 보이는 것 없음) 맨 위 조건 실패가 부른 쪽으로 번지는 결함과 '같은 프레임에 아직 쓰러지지 않음' 갈래가 시험에 잡히고, 뒤 항목의 `val_or`를 해석기가 안다.
- 방법:
  1. `call_script` 갈래(`t:313-317`)의 `elif a[0] in self.scripts:` 안: `ok = self.block(self.scripts[a[0]], 0, len(self.scripts[a[0]]), {}, args)`, `self.params = saved`, `if not ok: return False`(`block`은 `op`가 `False`를 돌려주면 그 줄을 조건 실패로 다룬다 `t:197-199`. 성공이면 지금처럼 `None`). `rtc_minimap` 갈래와 기록만 하는 갈래는 그대로.
  2. `VM.reset()`(`t:87-110`)에 `self.fall_late = False; self.fall_wait = False`. `agent_deliver_damage_to_agent`(`t:397-400`)에서 쓰러뜨리는 줄을 `if self.fall_late: self.fall_wait = True` / `else:` 지금 줄로 가른다. `VM`에 메서드 `settle()`: `fall_wait`이면 `self.alive = False; self.fallen = True; self.fall_wait = False`. `fire()`(`t:539-543`)의 첫 줄과 `frames()`(`t:1228-1230`)의 반복 첫 줄에서 `vm.settle()`을 부른다(다음 프레임에 쓰러짐).
  3. `VM.op`의 `store_and` 갈래(`t:470-471`) 옆에 `elif n == 'val_or': put(0, v(0) | v(1))`.
  4. 새 단정 둘. ㉠ `decoy_tests`(`t:546-655`)의 '대역이 쓰러짐' 묶음(`t:624-635`) **뒤**에 같은 흐름을 한 번 더: `on()`(이 함수의 도우미, `vm.reset()`을 한다) → `vm.fall_late = True` → `t:625-628`과 같은 준비(대역을 `vm.dead`에 넣고 `fire(vm, keep)`, `fire(vm, fell)`) → 단정 `대역이 쓰러진 프레임에 아직 쓰러지지 않은 갈래`: `vm.alive`가 참, `vm.g['rtc_cam'] == -1`(`cam_off`가 -1로 둔다 `rtc:416`), `vm.cam_mode == 0`, `vm.g['deathcam_on'] == vm.g['rtc_dc']`, 몸이 대역 자리로 돌아옴, 그리고 `vm.settle()` 뒤 `not vm.alive`. ㉡ `run_vm`(`t:1387`)의 끝에 새 인스턴스 `v2 = VM(mod)`로: `v2.scripts`에 가짜 스크립트 둘을 넣는다 — `x_fail = ['eq 1 0']`, `x_call = ['assign reg5 1', 'call_script x_fail', 'assign reg5 2']`(해석기의 스크립트 표는 사전이라 시험이 직접 넣을 수 있다) — `v2.exec(v2.scripts['x_call'])` 뒤 `v2.regs.get(5) == 1`(단정 `call_script 실패 전파`). ㉢ 같은 자리에서 `v2.g['rtc_bh'] = 5; v2.exec(['val_or rtc_bh 2'])` 뒤 `v2.g['rtc_bh'] == 7`(단정 `val_or`).
- 미치는 곳: `t:87-110`(`reset`), `t:310-319`, `t:397-400`, `t:470-471`, `t:539-543`(`fire`), `t:1228-1230`(`frames`), `t:624-635` 뒤, `run_vm` 끝. `test_sai.VM`은 `call_script`를 스스로 다시 정의하므로(`test_sai.py:92-96`) 영향이 없다(0절의 `test_sai.py` 실행으로 확인). 같은 파일: `RTC-T01`·`V004`·`V006`·`V016`(모두 `VM`에 줄을 더한다. 이 항목이 먼저).
- 통과 조건: 고치기 전 거짓 — `grep -c "fall_late\|'val_or'" tools/wbmerge/test_rtc.py`가 0이고, 새 단정 `call_script 실패 전파`를 먼저 쓰면 `FAIL`(지금은 `reg5`가 2). 고친 뒤 참 — 새 단정 셋(`대역이 쓰러진 프레임에 아직 쓰러지지 않은 갈래`, `call_script 실패 전파`, `val_or`) 통과, 공통 통과 조건.
- 게임 확인: 없음
- 세이브·번호: 해당 없음(시험만).

### RTC-T01 (중) 힌트 글자의 외곽선과 배치 안내 줄의 색을 시험이 본다
- 묶음: 코드
- 원장·시나리오: RTC-L41 / RTC-G38(화면은 그대로여야 함)
- 지금: `VM`의 오버레이 만들기 갈래(`t:444-445`)는 종류와 글만 저장한다(`P13`: 저장 키에 플래그 없음). 그래서 `TF_OUTLINE`(`rtc:285`, 규칙 R16)을 빼도 시험이 통과한다. 색 단정은 힌트 네 줄(`t:1446`)과 표식(`t:730`)뿐이고 배치 안내 줄 `rtc_dtx`(`rtc:991-993`, 초록 `SEL_INK`)의 색·외곽선 단정이 없다.
- 증거: `P13 해석기 오버레이에 플래그 키: ['display', 'kind', 'overlay_set_color', 'overlay_set_size', 'pos', 'text']`.
- 바라는 동작: (보이는 것 없음) 전투 화면의 글자 오버레이에서 외곽선 플래그가 빠지면 시험이 실패한다.
- 방법: `t:445`의 `dict(kind=n, text=…)`에 `flags=int(a[2]) if n == 'create_text_overlay' and len(a) > 2 and a[2].lstrip('-').isdigit() else 0`을 더한다(셋째 인자가 플래그다 `rtc:963`). 단정 둘: ㉠ `run_vm`의 힌트 단정(`t:1444-1446`, 자유 카메라 화면을 막 연 상태) 옆에 `전투 화면 글자는 모두 외곽선` = 종류가 `create_text_overlay`인 `vm.ovl`의 모든 값이 `flags & R.TF_OUTLINE`. ㉡ `dep_tests`의 배치 화면 단정(`t:1073-1075`, `dtx = vm.ovl[vm.g['rtc_dtx']]`가 잡힌 자리) 옆에 `배치 안내 줄은 초록 + 외곽선` = `dtx.get('overlay_set_color') == R.SEL_INK and dtx['flags'] & R.TF_OUTLINE`. 생성기는 고치지 않는다.
- 미치는 곳: `t:444-445`, `t:1444-1446`, `t:1073-1075`. `test_sai.VM`은 오버레이 만들기를 다시 정의한다(`test_sai.py:97`)라 영향 없음. 같은 파일: `RTC-T03`(먼저). `V002`·`V028`이 이 화면에 오버레이를 더하면 그 글자 줄도 ㉠에 든다(메시 판은 글자가 아니라 들지 않는다).
- 통과 조건: 고치기 전 거짓 — `grep -c "전투 화면 글자는 모두 외곽선" tools/wbmerge/test_rtc.py`가 0. 고친 뒤 참 — 새 단정 둘 통과. 단정이 살아 있는지는 작업 폴더에서 `rtc:285`의 `TF_OUTLINE`을 잠깐 0으로 바꿔 돌리면 ㉠이 `FAIL`이고 되돌리면 통과하는 것으로 한 번 본다(그 변형은 커밋하지 않는다).
- 게임 확인: 없음
- 세이브·번호: 해당 없음(시험만).

### RTC-C12 (하) 플레이어 에이전트가 없을 때 스크립트 실패가 부른 쪽으로 번지지 않게 한다
- 묶음: 코드
- 원장·시나리오: RTC-L11, RTC-L22, RTC-L31 / 없음(생성 전 첫 프레임뿐이라 게임에서 만들기 어렵다)
- 지금: `rtc_volley_keys`(`rtc:630`), `rtc_volley_tick`(`rtc:637`), `rtc_line_watch`(`rtc:739`)는 맨 위(블록 밖)에 `ge <플레이어 에이전트> 0`이 있어 실패하면 부른 쪽도 끊긴다. 부르는 곳: 화면 `run`(`rtc:1076`, 뒤의 키 막기 `rtc:1080-1081`이 안 돈다), `TRIGGERS[7]`(`rtc:1155-1156`, `rtc_volley_tick` 뒤의 `rtc_ofrm` 줄이기가 안 돈다), `TRIGGERS[12]`(`rtc:1172`), 정지 키(`rtc:1060`), `order_fix`(`rtc:955`). `order_fix`(`rtc:955`)와 `form_btn`(`rtc:835`)은 검사 없이 `agent_get_team :l1 :l0`을 부른다. `form_btn`은 바깥 `try`가 없다(본문이 블록 밖).
- 증거: `rtc:630`·`rtc:637`·`rtc:739`의 첫 줄이 `try` 밖 조건이다(직접 읽음). 지금 해석기는 실패를 전파하지 않아 돌려서는 안 보인다(`RTC-T03`).
- 바라는 동작: (보이는 것 없음) 플레이어 에이전트가 아직 없는 프레임에도 전투 트리거의 뒤 줄이 그대로 돈다.
- 방법: ① 세 스크립트의 본문 전체를 `try_begin … end_try` 안에 넣는다(`rtc_line_watch`는 `store_script_param_1` 줄 다음부터. 맨 위 조건이 블록 안 조건이 되어 스크립트는 성공으로 끝난다). ② `order_fix`의 덮기 갈래(`rtc:955`, 이미 `try` 안)에서 `get_player_agent_no :l0` 다음에 `ge :l0 0`. ③ `form_btn`(`rtc:835-838`)은 `store_script_param_1 :l2`, `get_player_agent_no :l0` 다음의 **나머지 전부**를 `try_begin`, `ge :l0 0`, (지금 본문: `agent_get_team` 부터 알림 `end_try`까지), `end_try`로 감싼다(`ge :l0 0`만 블록 밖에 넣으면 이 항목이 없애려는 꼴을 새로 만든다).
- 미치는 곳: 위 호출 자리는 고치지 않는다(스크립트 쪽만). 같은 파일: `RTC-C09`가 `order_fix`를 고치고, `V002`가 `rtc_volley_keys`의 같은 `try`에 `!eq rtc_dep 2`를 더하고, `RTC-C04`가 `form_btn`의 같은 `try` 안에 고른 수 검사를 넣고, `V004`가 두 일제 사격 스크립트의 명령 줄을 감싼다(이 항목 → `RTC-C09` → `V002` → `RTC-C04` → `V004`).
- 통과 조건: 새 단정 `플레이어 에이전트가 없어도 트리거 뒤 줄이 돈다`(함수 `new_tests`의 끝, 새 인스턴스로): 0절의 새 장면 `v3`에서 `v3.player = -1; v3.g.update(rtc_on=1, rtc_cam=0, rtc_ofrm=3); fire(v3, trig[7])` 뒤 `v3.g['rtc_ofrm'] == 2`, 그리고 `v3.calls = []; v3.run_script('rtc_form_btn', R.ORD_ROW1)` 뒤 `v3.calls == []`(원본 명령 스크립트를 부르지 않음. 해석기의 `agent_get_team`은 없는 에이전트에 기본 팀을 돌려주므로 `t:409-410` 지금은 호출이 기록된다). 고치기 전 거짓(`RTC-T03` 뒤의 해석기에서 `rtc_ofrm`이 3 그대로). 고친 뒤 참.
- 게임 확인: 없음
- 세이브·번호: 새 레코드 없음.

### RTC-C01 (중) 쓰러진 뒤 전장 지휘를 끌 때의 카메라를 템플릿에 맞춘다 (합침: RTC-C02, RTC-C13)
- 묶음: 코드
- 원장·시나리오: RTC-L16, RTC-L18, RTC-L38 / RTC-G16, RTC-G22
- 지금: `cam_off`의 쓰러짐 갈래(`rtc:418-421`)는 ㉮ `rtc_dc`가 0일 때 Home 위치(`deathcam_death_pos_*`)만 두고 `deathcam_on 1`로 끝난다. `mission_cam_set_mode 0`을 부르지 않으므로 카메라는 자유 시점 방식인 채 남는데, PoP 사망 카메라의 이동·회전 트리거(조건 `eq deathcam_on 1`)는 9곳 가운데 6곳에만 있다. ㉯ `deathcam_total_rotx`를 건드리지 않는다. PoP 회전식은 그 값만큼 고개를 되돌린 뒤 좌우로 돌리므로(`build\final2\g1b\scratch\RTC\dec_base18.txt`의 `mst_lead_charge` [26]) 실제 고개 각도(`rtc_pitch`)와 다르면 좌우로 돌릴 때 화면이 기운다. ㉰ `set_fixed_point_multiplier 10000`(`rtc:419`)을 둔 채 끝난다.
- 증거: `P1 mst_besiege_inner_battle_castle 사망 카메라 이동 트리거 [] 처음 0으로 []`(`mst_besiege_inner_battle_town_center`·`mst_bandit_lair`도 같음. 나머지 6곳은 둘 다 있음). `P2 쓰러진 뒤 끄기: rtc_pitch -3500 deathcam_total_rotx 0 deathcam_on 1 cam_mode 1 끝난 뒤 배율 10000`.
- 바라는 동작: 쓰러진 뒤 F10으로 전장 지휘를 끄면 ㉮ 들판·마을·공성 6곳에서는 PoP 사망 카메라가 지금 시점을 그대로 이어받아 좌우로 돌려도 화면이 기울지 않고, ㉯ 성 안 전투 2곳과 은신처에서는 원본과 같은 시점(쓰러진 자리를 보는 엔진 기본 시점)으로 돌아가 화면이 허공에 멈추지 않는다.
- 방법: (한 길로 정함) 템플릿에 PoP 사망 카메라가 있는지를 **빌드 때** 판정해 시작 트리거에 적어 둔다. 까닭: 전투 중에는 '그 트리거가 이 템플릿에 있는가'를 알 길이 없고, `deathcam_on`을 0으로 돌려 PoP가 스스로 다시 시작하게 맡기면 알림 5줄과 전체 돌격 명령(`dec_base18.txt` [24])이 새로 생긴다.
  1. `VARS` 끝에 `'rtc_fl'`(0절, 2997번). `TRIGGERS[0]`의 결과(`rtc:1137-1143`)에서 `assign rtc_bh 0` 다음에 `assign rtc_fl 0`. `build()`의 원본 변수 검사 목록(`rtc:1342-1343`)에 `'deathcam_total_rotx'`를 더한다(`build\er2\base18\variables.txt:1361`에 있다).
  2. 상수 `DC_TEMPLATES = ('mst_lead_charge', 'mst_village_attack_bandits', 'mst_village_raid', 'mst_castle_attack_walls_defenders_sally', 'mst_castle_attack_walls_belfry', 'mst_castle_attack_walls_ladder')`. `msts()`(`rtc:1460-1504`)의 템플릿 반복 안에서 원본 트리거를 도는 동안 `dc`를 센다: 조건의 `sym(o, N, kinds)` 가운데 `eq deathcam_on 1`이 있고 결과에 `mission_cam_set_position`으로 시작하는 줄이 있는 트리거가 하나라도 있으면 참(`probe.py:17`의 식과 같다). 반복이 끝난 뒤 `dc != (m in DC_TEMPLATES)`면 `PortError(f'{m}: PoP 사망 카메라 트리거 유무가 예상과 다르다')`.
  3. 같은 함수의 `new = […]`(`rtc:1498-1499`, 템플릿에 붙일 14개를 조립하는 줄)에서 `OFF_TRIGGER`에 `again`을 붙이는 것과 같은 방식으로, `i_ == 0`이고 `m not in DC_TEMPLATES`면 결과 **끝**에 `asm(['val_or rtc_fl 2'], 'mst cons')`를 붙인다.
  4. `cam_off`(`rtc:414-422`)를 이 차례로 다시 쓴다: `assign rtc_cam -1`, `assign rtc_fix 0`, `call_script rtc_body_back`(여기까지 그대로), `try_begin`, `main_hero_fallen`, `store_and :l19 rtc_fl 2`, `try_begin`, `gt :l19 0`, `assign deathcam_on rtc_dc`, `mission_cam_set_mode 0`, `else_try`, (지금의 `iff('eq rtc_dc 0', …Home 위치…)` 그대로), `store_mul deathcam_total_rotx rtc_pitch 100`, `assign deathcam_on 1`, `end_try`, `else_try`, `assign deathcam_on rtc_dc`, `mission_cam_set_mode 0`, `end_try`, `set_fixed_point_multiplier 100`. (`rtc_pitch`는 도 x 100, PoP 값은 도 x 10000이라 100을 곱한다. `rtc_dc` 값과 무관하게 넣어 이미 쓰러진 뒤 켰다가 끄는 경우에도 맞춘다. `:l19`는 이 스크립트가 쓰지 않는 번호다. 끝의 배율 100은 이 생성기 스크립트의 기본 배율이다.)
- 미치는 곳: `rtc:79-107`, `rtc:414-422`, `rtc:1137-1143`, `rtc:1342-1343`, `rtc:1460-1504`. 시험: ㉠ `scope()`의 템플릿별 비교(`t:1344-1347`)는 `R.TRIGGERS`에서 `OFF_TRIGGER`만 보정해 `new == exp`를 단정하므로, `exp`를 만든 뒤 `if m not in R.DC_TEMPLATES: exp[0][1][1] = exp[0][1][1] + ['val_or rtc_fl 2']`를 더한다(안 하면 3곳이 실패). ㉡ `t:820-821`(시작 트리거가 비우는 값)에 `rtc_fl`을 더한다(`vm.g['rtc_fl'] = 7`로 두고 `trig[0][1]` 뒤 0). ㉢ `t:1592-1595`(쓰러진 뒤 끄기 `deathcam_on == 1 and cam_mode == 1`)는 그대로 참이어야 하고(들판: 비트 2가 꺼짐), 같은 단정에 `vm.g['deathcam_total_rotx'] == vm.g['rtc_pitch'] * 100 and vm.mult == 100`을 더한다. ㉣ 그 뒤에 새 단정 `사망 카메라가 없는 템플릿: 쓰러진 뒤 끄면 원본 시점`: 같은 준비를 다시 한 뒤 `vm.g['rtc_fl'] = 2`로 두고 `rtc_cam_off` → `vm.cam_mode == 0 and vm.g['deathcam_on'] == vm.g['rtc_dc']`. 문서: `docs/FEATURES.md:245`의 `쓰러진 뒤에 끄면 PoP 사망 카메라가 이어받는다`는 3절 `R2-WA17`이 고친다. 건드리지 말 곳: PoP 원본 트리거(읽기만 한다). 같은 파일: `RTC-T02`(바로 뒤), `V002`·`V006`(`cam_off`에 줄을 더한다. 자리는 그 항목에 적었다).
- 통과 조건: 고치기 전 거짓 — ㉢에 더한 두 조건(지금 `deathcam_total_rotx` 0, 배율 10000)과 ㉣(지금 `cam_mode` 1)을 먼저 쓰면 `FAIL`, `grep -c "DC_TEMPLATES" tools/wbmerge/rtc_patch.py`가 0. 고친 뒤 참 — ㉠~㉣ 통과, 공통 통과 조건.
- 게임 확인: RTC-G16(들판: 쓰러진 뒤 F10 → 조작 → F10. 끈 뒤 마우스를 좌우로 움직여도 지평선이 기울지 않음), RTC-G22(은신처·성 안: 쓰러진 뒤 끄면 화면이 멈춘 채 남지 않고 원본처럼 쓰러진 자리 시점). `deathcam_total_rotx`의 부호(아래를 볼 때 음수)는 해석기로 확인할 수 없으므로 RTC-G16에서 본다.
- 세이브·번호: 전역 변수 `rtc_fl`(2997, 0절). 트리거 수·차례 불변. 옛 세이브에서 값 0이어도 시작 트리거가 매 전투 다시 정한다.

### RTC-T02 (하) 동작 시험을 만들어진 템플릿의 트리거로, 템플릿마다 돌린다 (합침: RTC-T07)
- 묶음: 코드
- 원장·시나리오: RTC-L16, RTC-L38 / 없음
- 지금: `run_vm`은 `trig = [(c, s) for _, c, s in R.TRIGGERS]`(`t:1411`)로 **생성기의 목록**을 돌린다. 산출물 `mission_templates.txt`에 실제로 들어간 트리거는 `scope()`가 글자로만 견주고(`t:1344-1347`) 돌리지 않는다. 템플릿마다 다른 것(사망 카메라 유무)을 돌려 보는 단정이 없다.
- 증거: `t:1411`(직접 읽음). `grep -n "besiege_inner\|bandit_lair" tools/wbmerge/test_rtc.py`에 동작 단정이 없다.
- 바라는 동작: (보이는 것 없음) 9곳 가운데 한 곳에서만 시작 트리거나 끄기 동작이 달라져도 시험이 실패한다.
- 방법: `run_vm`의 끝(`RTC-T03`의 가짜 스크립트 단정 앞)에 함수 `per_template(mod, cam)`를 더해 부른다. `mod.mission_triggers(m)`(`scope()`가 `t:1291`에서 쓰는 것과 같은 해독)으로 `R.TARGETS` 9곳의 끝 14개 트리거를 꺼내 `tr = [(mod.sym(bl[0]), mod.sym(bl[1])) for h, bl in …[-14:]]`로 둔다. 템플릿마다 **새 인스턴스** `v = VM(mod); v.files = {}`로: `v.exec(tr[0][1])`(시작 트리거) → `v.exec(cam[-60.0])`(자유 카메라 켬) → `v.alive = False; v.fallen = True` → `v.exec(v.scripts['rtc_cam_off'])`. 단정 `템플릿별 쓰러진 뒤 끄기 <m>`: `m in R.DC_TEMPLATES`면 `(v.g['rtc_fl'] & 2) == 0 and v.g['deathcam_on'] == 1 and v.cam_mode == 1 and v.g['deathcam_total_rotx'] == v.g['rtc_pitch'] * 100`, 아니면 `(v.g['rtc_fl'] & 2) == 2 and v.cam_mode == 0`. 두 경우 모두 `v.mult == 100`.
- 미치는 곳: `run_vm` 끝에 더하기만 한다(기존 `trig`를 쓰는 단정은 그대로). 원본 PoP 트리거는 해석기가 모르는 연산이 많아 돌리지 않는다(끝 14개만). 같은 파일: `RTC-C01` 뒤.
- 통과 조건: 고치기 전 거짓 — `grep -c "per_template" tools/wbmerge/test_rtc.py`가 0. 고친 뒤 참 — 새 단정 9줄(`템플릿별 쓰러진 뒤 끄기 …`) 통과.
- 게임 확인: 없음
- 세이브·번호: 해당 없음(시험만).

### RTC-C06 (하) 대역이 내리거나 떨어진 말도 끌 때 함께 지운다
- 묶음: 코드
- 원장·시나리오: RTC-L14, RTC-L17 / RTC-G36
- 지금: `decoy_gone`(`rtc:434-438`)은 `agent_get_horse :l3 rtc_dec`로 **그 순간 타고 있는** 말만 숨기고 지운다. 대역이 말에서 떨어지거나 쓰러진 뒤에는 대역이 타던 말(플레이어 말의 복사)이 전장에 남고, 플레이어는 숨겨 둔 자기 말에 탄 채 돌아와 말이 둘이 된다.
- 증거: `P11 대역이 말에서 내린 뒤 끄기: 대역 100 대역 말 101 사라지게 한 것 [100]`(말 101이 빠짐).
- 바라는 동작: 말을 탄 채 켠 전장 지휘를 끄면 대역이 타고 나온 말은 대역이 그때 타고 있든 아니든 사라진다(죽은 말의 주검은 그대로 둔다).
- 방법: 상태는 대역 에이전트의 슬롯 `SLOT_DH = 1215`에 둔다(전역 변수를 쓰지 않는다. 까닭: 대역에 딸린 값이고 남은 변수 칸이 없다). 상수를 `rtc:280` 옆에 둔다. `decoy_spawn`(`rtc:460-469`)의 '걸어서 켰으면 말을 지우는' `iff('eq rtc_ride -1', …)` 줄 **뒤에** `agent_get_horse :l3 rtc_dec`, `val_add :l3 1`, `agent_set_slot rtc_dec 1215 :l3`(말이 없으면 -1 + 1 = 0). `decoy_gone`의 `iff('ge rtc_dec 0', …)` 안을 이 차례로: `agent_get_horse :l3 rtc_dec`, `agent_get_slot :l5 rtc_dec 1215`, `val_sub :l5 1`, `*body_stash()`, `*hide('rtc_dec')`, `*iff('ge :l3 0', *hide(':l3'))`(여기까지 지금과 같고 슬롯 읽기만 끼움), `*iff('ge :l5 0', '!eq :l5 :l3', 'agent_is_alive :l5', *hide(':l5'))`.
- 미치는 곳: `rtc:280`, `rtc:434-438`, `rtc:460-469`. 대역을 지우는 길은 `decoy_gone` 하나다. `body_stash()`는 `:l8`·`:l9`만 쓴다(`rtc:427`)라 `:l5`와 겹치지 않는다. 같은 파일: `U12`가 슬롯 1213·1214를 쓴다(번호만 안 겹치면 됨).
- 통과 조건: 새 단정 둘(함수 `decoy_tests`, '말 탄 채 끄기' 묶음 `t:618-622` 뒤. 둘 다 `on(horse=9, spawn_horse=True)`로 새로 시작한다 — `on()`이 `vm.reset()`을 한다). ㉠ `대역이 내린 말도 끌 때 사라진다`: `d = vm.g['rtc_dec']; h = vm.horses.pop(d)`(대역이 내림, 말 에이전트는 `vm.body`에 살아 있음) → `vm.exec(vm.scripts['rtc_cam_off'])` → `sorted(vm.faded) == [d, h]`. ㉡ `대역의 죽은 말은 건드리지 않는다`: 같은 준비 뒤 `vm.dead.add(h)` → 끄기 → `vm.faded == [d]`. 고치기 전 거짓(㉠이 `[d]`뿐이라 `FAIL`). 고친 뒤 참. `t:621`의 `sorted(vm.faded) == [100, 101]`(탄 채 끄기)은 그대로 참이어야 한다(같은 말을 두 번 지우지 않는다 — `!eq :l5 :l3`).
- 게임 확인: RTC-G36(말을 탄 채 F10 → 대역이 말에서 떨어지거나 내린 뒤 F10 끔 → 전장에 주인 없는 같은 말이 남지 않음).
- 세이브·번호: 새 레코드 없음. 에이전트 슬롯은 전투마다 새로 생긴다.

### RTC-C09 (중) F2 하위 메뉴를 열기만 해서는 정지 덮기가 돌지 않게 한다
- 묶음: 코드
- 원장·시나리오: RTC-L22, RTC-L29, RTC-L31 / RTC-G39, RTC-G04
- 지금: `order_fix`(`rtc:948-957`, `TRIGGERS[6]`이 매 프레임 돌린다)는 원본 명령 키(F1~F8·=·-)가 **눌린 것**을 기준으로 `rtc_fix`를 8로 채우고 7·2가 되는 프레임에 고른 대형에 `제자리 정지`를 내린 뒤 `rtc_line_watch 1`(고른 대형 중 붙잡은 줄을 바로 품)을 부른다. 메뉴를 여는 첫 키에는 아직 명령이 오지 않았는데도 다음 프레임에 덮는다. 대형 명령이 와서 `rtc_nofix`가 서는 것은 그 뒤다(`TRIGGERS[11]` `rtc:1168`). 그래서 F2만 눌러도 붙잡아 둔 줄이 풀리고, `docs/FEATURES.md:250`의 '원본 F2 하위 메뉴로 낸 같은 명령도 같다 … 줄을 지키고 있는 대형이면 그 줄 수·간격으로 다시 세운다'가 성립하지 않는다.
- 증거: `P7 F2만 누른 다음 프레임: rtc_fix 7 rtc_nofix 0 rtc_bh 0 명령 [('team_give_order_from_order_panel', 7, 11)]`(붙잡음 비트 2가 0이 됨). 게임: `build\final2\logs\G2_obs.md` 98행(13:23 `F2만 누르고 6초: … 덮기 안내 한 번 더`).
- 바라는 동작: 자유 카메라에서 F1·F2·F3으로 원본 명령 메뉴를 열기만 하면 아무 일도 없다. 둘째 키로 이동 명령(고수·따라와·돌격·전진·후퇴)을 내면 지금처럼 그 자리 정지로 덮고, 대형·사격 명령을 내면 덮지 않고 붙잡은 줄은 그 자리에서 다시 선다. 전장 지휘 자신의 클릭 이동·돌격·정지 키가 낸 명령은 덮기를 일으키지 않는다.
- 방법: (한 길로 정함) 덮기의 조건에 '덮어야 할 **원본** 명령이 실제로 왔음'(`rtc_fl`의 비트 4)을 더한다. 까닭: 첫 키와 둘째 키를 키 눌림만으로는 가를 수 없고(메뉴가 몇 초씩 열려 있다), 명령 번호는 이미 `TRIGGERS[11]`(`ti_on_order_issued`)이 받는다.
  1. `TRIGGERS[11]`(`rtc:1166-1170`)의 첫 `iff('eq rtc_cam 1', …NOFIX…, 'assign rtc_nofix …')`를 이 꼴로: `try_begin`, `eq rtc_cam 1`, `try_begin`, (지금의 `or:eq :l0 <NOFIX_ORDERS>` 줄들), `assign rtc_nofix {ORDER_FIX + 2}`, `else_try`, `eq rtc_ofrm 0`, `val_or rtc_fl 4`, `end_try`, `end_try`. 둘째 `iff('eq rtc_ofrm 0', …form_state…)`는 그대로.
  2. 스스로 내는 이동 명령 여섯 자리의 **바로 앞**에 `assign rtc_ofrm 3`(0절): ㉠ 화면 `run`의 돌격 키 줄(`rtc:1059`)의 `call_script team_give_order_from_order_panel :l16 {ORD_CHARGE}` 앞, ㉡ 정지 키 줄(`rtc:1060`)의 같은 호출 앞, ㉢ `rtc_click`(`rtc:770`)의 `call_script rtc_move :l0` 앞, ㉣ `dep_place`의 끝 줄(`rtc:723`)에서 `set_show_messages 0` 앞(배치 중·전투 중 두 갈래 모두), ㉤ `dep_end`(`rtc:876`)의 `set_fixed_point_multiplier 100`, `set_show_messages 0` 줄 앞, ㉥ `order_fix`의 덮기 줄(`rtc:955`)에서 `call_script team_give_order_from_order_panel :l0 {ORD_STAND}` 앞. 대형 버튼(`rtc:835`)은 이미 그렇게 한다.
  3. `order_fix`(`rtc:948-957`)의 바깥 `try`를 세 갈래로: ㉮ 키를 본 프레임 — 지금처럼 `assign rtc_fix {ORDER_FIX}`만(깃발은 건드리지 않는다. 같은 프레임에 명령 트리거가 먼저 돌았을 수 있다). ㉯ `gt rtc_fix 0` — 지금처럼 `val_sub rtc_fix 1` 뒤 안쪽 `try`의 조건(`rtc_fix`가 7·2, `eq rtc_nofix 0`) 다음에 `store_and :l9 rtc_fl 4`, `gt :l9 0`을 더한다(그 뒤는 `RTC-C12`의 `ge :l0 0`과 위 ㉥까지 넣은 덮기 줄). ㉰ 새 갈래 `else_try`(키도 없고 `rtc_fix`도 0인 프레임): `val_or rtc_fl 4`, `val_sub rtc_fl 4`(비트 4 지우기. 자유 카메라 화면이 닫힌 사이 원본 명령 지도에서 낸 명령 같은 것이 남긴 깃발을 다음 키 눌림 전에 버린다).
  4. 화면 `load`의 처음 켜는 갈래(`rtc:967-974`, `assign rtc_cam 1` 다음)에 `val_or rtc_fl 4`, `val_sub rtc_fl 4`.
- 미치는 곳: `rtc:948-957`, `rtc:1166-1170`, `rtc:967-974`, `rtc:1059-1060`, `rtc:770`, `rtc:723`, `rtc:876`. 시험(해석기는 명령 트리거를 스스로 일으키지 않으므로 손으로 돌린다): ㉠ `decoy_tests`의 정지 덮기 묶음(`t:636-648`)에서 F1을 누른 `fire(vm, fix)` 다음 줄마다(`t:638`, `t:646` 두 곳) `vm.tp = (0, vm.player); fire(vm, trig[11])`을 넣는다(0 = 고수 명령이 온 것. 이 묶음은 `on()`으로 자유 카메라를 켠 상태다). 기대값(`seq`, `stand` 둘, 알림)은 그대로. ㉡ `dec07_tests`의 `fixrun()`(`t:870-875`)은 이미 `fire(vm, order_tr)`를 돌리므로 그대로 참이어야 한다. ㉢ `fire(vm, order_tr)`로 줄 수·밀집·산개 처리를 보는 기존 단정 가운데 그 앞에서 `lclick`·돌격·정지 키·`rtc_dep_place`를 돌리고 `rtc_ofrm`을 0으로 두지 않는 곳이 이 변경으로 깨지면, 그 `fire` 앞에 `vm.g['rtc_ofrm'] = 0`을 넣는다(`t:862`·`t:964`가 이미 하는 방식. 게임에서는 3프레임 뒤 0이 된다). ㉣ `t:820-821`(시작 트리거)·`t:844`(`rtc_ofrm == 3`)는 그대로. 같은 파일: `RTC-C12`(앞), `V003`(바로 뒤, 같은 스크립트), `RTC-C11`(같은 트리거).
- 통과 조건: 새 단정 넷(함수 `dec07_tests`의 `fixrun` 단정들 뒤, `fix`·`order_tr`가 잡힌 자리. 단정마다 `vm.calls = []; vm.g.update(rtc_cam=1, rtc_fix=0, rtc_nofix=0, rtc_ofrm=0, rtc_fl=0, rtc_bh=0b10); vm.listen = {1}; vm.body[900] = Pos(); vm.aslot[(900, R.SLOT_TK)] = 2`로 시작한다 — 붙잡힌 병사 900 하나). ㉠ `F2만 누르면 덮지 않고 줄도 그대로`: `vm.clicked = {R.K_FN[1]}; fire(vm, fix); vm.clicked = set()` 뒤 `fire(vm, fix)`를 `R.ORDER_FIX + 2`번 → `team_give_order_from_order_panel` 호출 0건, `vm.g['rtc_bh'] == 0b10`. ㉡ `F1 뒤 고수 명령이 오면 덮는다`: 키 프레임 뒤 `vm.tp = (0, vm.player); fire(vm, order_tr)` → 같은 횟수의 `fire(vm, fix)` 뒤 정지 명령 2건, `vm.g['rtc_bh'] == 0`. ㉢ `스스로 낸 명령(rtc_ofrm > 0)은 깃발을 세우지 않는다`: `vm.g['rtc_ofrm'] = 3; vm.tp = (0, vm.player); fire(vm, order_tr)` 뒤 `vm.g['rtc_fl'] & 4 == 0`. ㉣ `키가 없는 프레임에 깃발이 지워진다`: `vm.g['rtc_fl'] = 5; fire(vm, fix)` 뒤 `vm.g['rtc_fl'] == 1`. 고치기 전 거짓(㉠이 지금 정지 명령 2건·`rtc_bh` 0이라 `FAIL`). 고친 뒤 참.
- 게임 확인: RTC-G39(붙잡은 줄이 있을 때 F2 → 기다림 → F2: 줄이 풀리지 않고 2열로 그 자리에서 다시 섬), RTC-G04(F1 → F1: 덮기 알림과 정지. 땅 클릭으로 보낸 직후에는 덮기가 돌지 않음). `ti_on_order_issued`가 키 눌림과 같은 프레임 또는 그 뒤 7프레임 안에 온다는 것은 `rtc:1168`의 기존 동작에 기댄 가정이다. RTC-G04에서 덮기가 빠지면 이 항목은 실패로 보고한다(다른 길을 즉흥으로 넣지 않는다).
- 세이브·번호: `rtc_fl`의 비트(0절). 새 레코드 없음.

### V003 (상/중) 정지 덮기 알림을 전투마다 한 번만 낸다
- 묶음: 코드
- 원장·시나리오: RTC-L22 / RTC-G04
- 지금: `order_fix`는 덮을 때마다(`rtc_fix`가 7인 프레임마다) `display_message`로 `ordfix`(`전장 지휘: 원본 명령 키 대신 고른 대형을 그 자리에 세웠습니다.` `rtc:329`)를 낸다(`rtc:956`).
- 증거: `P6 F1 두 번: ordfix 알림 수 2`. 게임: `G2_obs.md` 98행(13:23 `… 가 **두 번**`).
- 바라는 동작: 한 전투에서 이 안내는 처음 덮을 때 한 번만 나온다. 다음 전투에서는 다시 한 번.
- 방법: `rtc_fl`의 비트 1(0절). `rtc:956`의 `iff(f'eq rtc_fix {at[0]}', display_message …)`를 `iff(f'eq rtc_fix {at[0]}', 'store_and :l9 rtc_fl 1', 'eq :l9 0', 'val_or rtc_fl 1', display_message …)`로. 판정 문서가 적은 전용 변수 `rtc_fixmsg`는 만들지 않는다(19단계 변수의 남은 칸이 3뿐이라 한 전투 안에서만 뜻이 있는 깃발들을 `rtc_fl` 하나의 비트로 묶었다).
- 미치는 곳: `rtc:956`뿐. `t:644`(한 번 눌러 한 번)는 그대로 참. 같은 파일: `RTC-C09` 바로 뒤.
- 통과 조건: 새 단정 둘(함수 `decoy_tests`, 정지 덮기 묶음 `t:636-648` 뒤, `on(); vm.listen = {2}; vm.msgs = []`로 새로 시작). ㉠ `덮기 알림은 전투마다 한 번`: 'F1을 누른 `fire(vm, fix)` → `vm.tp = (0, vm.player); fire(vm, trig[11])` → `fire(vm, fix)`를 `R.ORDER_FIX + 2`번'을 **두 번** 되풀이한 뒤 `vm.msgs.count(Q['ordfix']) == 1`. ㉡ `시작 트리거를 다시 돌리면 다시 한 번`: 이어서 `vm.exec(trig[0][1])`(다음 전투) → `vm.g['rtc_cam'] = 1`로 되돌리고 같은 한 차례 → `vm.msgs.count(Q['ordfix']) == 2`. 고치기 전 거짓(㉠이 2라 `FAIL`). 고친 뒤 참.
- 게임 확인: RTC-G04(F1 → F1을 두 번 되풀이: 알림 구역에 안내 한 줄).
- 세이브·번호: `rtc_fl`의 비트(0절).

### RTC-C11 (하) 자유 카메라 밖의 원본 `제자리 정지`도 붙잡은 줄을 푼다
- 묶음: 코드
- 원장·시나리오: RTC-L31 / 없음(병사가 이미 그 줄에 서 있어 화면 차이가 작다)
- 지금: 붙잡은 대형의 이동 명령은 이미 제자리 정지(11)라 `rtc_line_watch 0`(`rtc:731-751`)은 같은 명령이 다시 온 것을 알아보지 못하고, `TRIGGERS[11]`은 11번을 다루지 않는다. 그래서 자유 카메라 밖에서 원본 `제자리 정지`를 내려도 줄 자리 다시 주기(0.5초마다)가 이어진다(사용자 결정 `다음 이동 명령까지 그대로`와 어긋남).
- 증거: `P8 화면 밖 원본 제자리 정지(11) 뒤: rtc_bh 2`.
- 바라는 동작: 자유 카메라를 끈 채 붙잡아 둔 대형을 골라 원본 `제자리 정지`를 내리면 그 대형은 붙잡음에서 풀려 원본 명령만 따른다.
- 방법: `TRIGGERS[11]`의 결과 끝에 갈래 하나: `*iff(f'eq :l0 {ORD_STAND}', 'eq rtc_cam 0', 'eq rtc_ofrm 0', 'gt rtc_bh 0', '!eq rtc_dep 2', 'call_script rtc_line_watch 1')`. 전장 지휘 스스로 `제자리 정지`를 내는 자리(`dep_place`의 전투 중 갈래 `rtc:718`, `dep_end` `rtc:877`)는 `RTC-C09`의 2-㉣·㉤이 이미 `assign rtc_ofrm 3`으로 표시해 두었으므로 이 갈래에 걸리지 않는다. 이 항목은 그 두 자리를 다시 고치지 않는다.
- 미치는 곳: `rtc:1166-1170`뿐. `rtc_ofrm`이 0이 아닌 3프레임 동안 원본 줄 수·밀집·산개 명령의 처리(`rtc:1169`)도 건너뛴다는 것은 지금 대형 버튼과 같은 범위다. 같은 파일: `RTC-C09`(같은 트리거, 먼저).
- 통과 조건: 새 단정 둘(함수 `dec07_tests`의 끝, 0절의 새 장면 `v`에서 `v.g.update(rtc_on=1, rtc_cam=0, rtc_dep=0, rtc_ofrm=0, rtc_bh=0b10, rtc_cx1=1000, rtc_cy1=2000); v.listen = {1}; v.morder[(1, 1)] = R.ORD_STAND; v.opos[(1, 1)] = (10.0, 20.0, 0.0); v.body[900] = Pos(); v.aslot[(900, R.SLOT_TK)] = 2`). ㉠ `화면 밖 원본 제자리 정지가 고른 붙잡은 줄을 푼다`: `v.tp = (R.ORD_STAND, v.player); fire(v, trig[11])` 뒤 `v.g['rtc_bh'] == 0`이고 `v.aslot[(900, R.SLOT_TK)] == 0`. ㉡ `스스로 낸 정지(rtc_ofrm 3)는 풀지 않는다`: 같은 준비에서 `v.g['rtc_ofrm'] = 3`으로 두고 같은 `fire` → `v.g['rtc_bh'] == 0b10`. 고치기 전 거짓(㉠이 지금 2 그대로라 `FAIL`). 고친 뒤 참.
- 게임 확인: 없음
- 세이브·번호: 새 레코드 없음.

### V002 (중/상) 배치 중에는 일제 사격·돌격·정지 키를 막고, 힌트와 카메라 밖 안내를 배치에 맞춘다 (합침: RTC-C10, R2-WD22, RTC-U01)
- 묶음: 코드
- 원장·시나리오: RTC-L09, RTC-L11, RTC-L24, RTC-L27 / RTC-G40, RTC-G32
- 지금: ㉮ 화면 `run`은 `rtc_dep`을 보지 않고 돌격·정지 키(`rtc:1059-1060`)와 `rtc_volley_keys`(`rtc:1076`)를 부르고, 카메라 밖에서는 `TRIGGERS[7]`(`rtc:1155`, 조건 `eq rtc_on 1`뿐)이 같은 키를 읽는다. 배치 중 `발사`를 누르면 붙잡힌 채 사격 중지인 병사가 쏘기 시작한다. ㉯ 배치 중에도 둘째 힌트 줄 `h2`(`rtc:315`)는 `{s50} 돌격   {s51} 정지`를 그대로 보여 준다. ㉰ 배치 안내 줄과 `전투 시작` 버튼은 자유 카메라 화면 안에서만 만든다(`rtc:991-994`). 배치 중 F10으로 카메라를 끄면 병사는 붙잡힌 채이고 Enter는 듣지만 화면에 배치 중이라는 표시도 시작 방법도 없다.
- 증거: ㉮ `P5 배치 중(화면 안) M·V: [('order', 1, 1, 13)] ['v_fire', 'charge'] [('team_give_order_from_order_panel', 7, 2)]`, `P5 배치 중(화면 밖) N: [('order', 1, 1, 13)] ['v_off']`. 게임: `G2_obs.md` 92행(13:20 RTC-G40). ㉯ `rtc:982`가 배치 여부와 무관하게 `h2`를 만든다. ㉰ `G2_obs.md` 107~108행(13:30 RTC-G32), 399행(20:38 RTC-S24).
- 바라는 동작: 배치 중에는 ㉮ 일제 사격 세 키와 돌격·정지 키가 아무 일도 하지 않는다(알림도 없다). ㉯ 아래 둘째 힌트 줄이 `… 왼쪽 클릭/끌기 배치   오른쪽 끌기 시점   Enter 전투 시작   F10 끝내기`로 나오고, `전투 시작` 뒤에는 지금의 줄로 바뀐다. ㉰ 배치 중 F10으로 카메라를 끄면 알림 구역에 `전장 지휘: 아직 배치 중입니다. Enter 전투 시작   F10 배치 화면 열기` 한 줄이 뜬다.
- 방법:
  1. ㉮ `rtc_volley_keys` 본문을 감싼 `try`(`RTC-C12`가 만든 것)의 첫 조건으로 `!eq rtc_dep 2`. 돌격·정지 키 두 줄(`rtc:1059-1060`)의 `iff(` 첫 조건으로 `'!eq rtc_dep 2'`. `rtc_volley_tick`은 그대로(배치에 들어갈 때 전체가 사격 중지이고 일제 사격 방식은 0이다).
  2. ㉯ `TEXTS` 끝에 `h2d` = `1~9 대형 고르기 (Ctrl 더하기)   0 전체   왼쪽 클릭/끌기 배치   오른쪽 끌기 시점   {s58} 전투 시작   {s40} 끝내기`(`{s58}`은 `KREG['go']`, `{s40}`은 켜고 끄는 키). 화면 `load`(`rtc:982`)의 `*line('h2', 42)`를 `'try_begin', 'eq rtc_dep 2', *line('h2d', 42), 'else_try', *line('h2', 42), 'end_try'`로(어느 갈래든 오버레이는 하나만 생긴다. 자리·크기·색 같음). `dep_end`의 화면 정리 줄(`rtc:887`, `iff(f'is_presentation_active {CAM}', …)` 안)의 끝에 `call_script rtc_key_names`, `store_sub :l9 rtc_hint 1`, `str_store_string 2 {Q["h2"]}`, `overlay_set_text :l9 2`를 더한다(글 바꾸기는 `marks()` `rtc:588-589`와 같은 방식). 그 오버레이 번호는 전역 변수에 없으므로 `rtc_hint - 1`로 얻는다 — `rtc:982`에서 둘째 줄은 `rtc_hint` 바로 앞에 만든다. 그 자리에 '둘째 줄과 `rtc_hint` 사이에 다른 오버레이를 만들지 않는다(`dep_end`가 `rtc_hint - 1`로 찾는다)'는 주석을 단다.
  3. ㉰ `TEXTS` 끝에 `dep_off` = `전장 지휘: 아직 배치 중입니다. {s58} 전투 시작   {s40} 배치 화면 열기`. `cam_off`(`RTC-C01`이 고친 꼴)의 **살아 있을 때 갈래**에서 `mission_cam_set_mode 0` 다음, 바깥 `end_try` **앞**에 `*iff('eq rtc_dep 2', 'call_script rtc_key_names', f'display_message {Q["dep_off"]}')`. (쓰러진 갈래에는 넣지 않는다 — 쓰러지면 배치를 건너뛴다 `t:1068`.)
- 미치는 곳: `rtc:612-631`, `rtc:1059-1060`, `rtc:982`, `rtc:887`, `cam_off`, `TEXTS` 끝. 폭(`width3.py`, 글자 800의 어림 폭): `h2d` 770으로 지금 `h2`(768)와 같고, 키 이름이 모두 13자여도 898(지금 `h2`는 그때 1010). 폭 단정은 2절 `RTC-T06`이 넣는다. 함께 고칠 단정: 없음(`t:1440-1446`의 힌트 글은 배치가 아닐 때라 그대로). 건드리지 말 곳: `KEY_LINES`의 `k7`(`V017`에서 고친다). 같은 파일: `RTC-C12`·`RTC-C01`·`RTC-C09`(앞), `RTC-C04`(돌격·정지 키 줄, 뒤), `V004`(일제 사격 스크립트, 뒤), 2절 `V028`(같은 `load`·`dep_end`에 바탕판 — 둘째 줄과 `rtc_hint` 사이가 아니다).
- 통과 조건: 새 단정 다섯(함수 `dep_tests`의 끝. 0절의 새 장면 `v`에서 `v.g.update(rtc_on=1, rtc_dep=2); v.exec(cam[-60.0])`로 배치 중 화면을 열고, 병사 하나를 대형 1에 둔 뒤 `v.listen = {1}`). ㉠ `배치 중 둘째 힌트 줄은 배치용`: `t = v.ovl[v.g['rtc_hint'] - 1]['text']`에 `전투 시작`이 있고 `돌격`이 없다. ㉡ `배치 중 일제 사격·돌격·정지 키는 듣지 않는다(화면 안)`: `v.orders = []; v.msgs = []; v.calls = []` 뒤 `R.K_N`·`R.K_M`·`R.K_COMMA`·`R.K_V`·`R.K_B`를 차례로 `v.clicked = {키}; frames(v, run, 1)` → `v.orders == [] and v.msgs == [] and not [c for c in v.calls if c[0].startswith('team_give')]`. ㉢ `배치 중 카메라를 끄면 안내 한 줄`: `v.msgs = []; v.exec(v.scripts['rtc_cam_off'])` → `v.msgs.count(Q['dep_off']) == 1`. ㉣ `배치 중 일제 사격 키는 듣지 않는다(화면 밖)`: `v.g['rtc_cam'] = 0; v.orders = []; v.msgs = []; v.clicked = {R.K_N}; fire(v, trig[7]); v.clicked = set()` → 둘 다 빈 목록. ㉤ `전투 시작 뒤 둘째 힌트 줄이 돌아오고 끌 때 안내가 없다`: `v.g['rtc_cam'] = 1; v.prsnt = {R.CAM}; v.run_script('rtc_dep_end')` 뒤 그 오버레이 글에 `돌격`이 있고, `v.msgs = []; v.exec(v.scripts['rtc_cam_off'])` 뒤 `Q['dep_off'] not in v.msgs`. 고치기 전 거짓(㉠은 지금 `돌격`이 있어 `FAIL`, ㉡은 지금 명령과 알림이 생김, ㉢은 `Q`에 `dep_off`가 없어 `KeyError` — 문구를 먼저 더하면 `FAIL`). 고친 뒤 참.
- 게임 확인: RTC-G40(배치 중 궁병을 고르고 N·M·쉼표·V·B: 알림도 사격도 없음. 둘째 힌트 줄에 `전투 시작`), RTC-G32(배치 중 F10: 알림 한 줄, Enter로 시작), RTC-S03·RTC-S24.
- 세이브·번호: 문구 2개를 `TEXTS` 끝에(빠른 문자열 목록 끝). 새 변수 없음.

### V001 (상/상) `전투 시작`은 버튼을 눌렀을 때만 (합침: RTC-U02)
- 묶음: 코드
- 원장·시나리오: RTC-L27 / RTC-G32, RTC-G40
- 지금: 배치 중 왼쪽 클릭이 `GO_RECT = (380, 600, 620, 700)`(`rtc:199`) 안이면 `rtc_ui_zone`(`rtc:850-858`)이 1을 돌려주고 화면 `run`의 `lmb`(`rtc:1045-1056`)가 바로 `rtc_dep_end`를 부른다. 버튼은 (500, 630)에 기본 크기로 놓이고(`rtc:994`) 보이는 밝은 면은 x 440~558, y 633~667이다(`docs/final2/work/G2_FINDINGS.md:43`). 판정 사각형은 그보다 가로 2배, 위로는 배치 안내 줄(y 688)까지 덮는다. `rtc_ui_zone`은 `is_between`으로 견주므로 위 끝은 들지 않는다(`x0 <= x < x1`).
- 증거: `P4 배치 중 rtc_ui_zone (400, 610) -> 1`, `(500, 690) -> 1`, `(610, 695) -> 1`. 게임: `G2_obs.md` 95행(13:22 버튼 밖 클릭으로 시작됨), 103행(13:27 보이는 버튼과 대조).
- 바라는 동작: 배치 중 `전투 시작` 버튼의 보이는 면(x 440~558, y 633~667)을 눌렀을 때만 전투가 시작된다. 버튼 옆 지면이나 위 안내 줄 자리를 누르면 평소의 배치 클릭으로 다뤄진다.
- 방법: `rtc:199`를 `GO_RECT = (440, 633, 559, 668)`로(반열린 범위라 오른쪽·위 끝에 1을 더한 값이다. 주석으로 적는다). `rtc:198-199`의 주석 `버튼 둘레를 넉넉히`를 `보이는 버튼 면(2026-12-11 게임 측정 x 440~558, y 633~667)`으로, `ui_zone()`의 설명글(`rtc:851`)의 `전투 시작 버튼 둘레`를 `전투 시작 버튼 면`으로 고친다. 버튼 크기·자리는 그대로.
- 미치는 곳: `GO_RECT`를 쓰는 곳은 `rtc:199`·`rtc:852`(`rtc_ui_zone`)뿐이고, `rtc_ui_zone`은 `lmb`(`rtc:1045-1056`)와 표식 숨기기 `rtc_mark_at`(`rtc:608`)이 부른다(표식이 버튼 옆 더 가까이까지 보이게 된다 — 뜻한 결과). 시험: `t:904`의 `((500, 650), 1)`과 `dep_tests`의 클릭 (500, 650)(`t:1122`)은 새 사각형 안이라 그대로 참. `t:1127`의 이름 `버튼 둘레 왼쪽 클릭`은 `버튼 왼쪽 클릭`으로 고친다. 같은 파일: 2절 `V005`(`rtc_mark_at`이 같은 구역 스크립트를 쓴다 — 고칠 것 없음).
- 통과 조건: `dec07_tests`의 구역 표(`t:904`, 그때 `rtc_dep`은 2)에 줄을 더한다 — 안: `((440, 633), 1)`, `((558, 667), 1)`. 밖: `((439, 650), 0)`, `((559, 650), 0)`, `((500, 632), 0)`, `((500, 668), 0)`, `((400, 610), 0)`, `((500, 690), 0)`, `((610, 695), 0)`. 고치기 전 거짓(밖 일곱 줄이 지금 모두 1이라 `FAIL`). 고친 뒤 참.
- 게임 확인: RTC-G32·RTC-G40(배치 중 버튼 왼쪽 옆 지면과 안내 줄 글자를 눌러도 전투가 시작되지 않고, 버튼을 누르면 시작).
- 세이브·번호: 새 레코드 없음.

### RTC-C04 (하) 고른 대형이 없으면 클릭·돌격·정지·대형 버튼이 `고른 대형이 없습니다`를 알린다 (합침: R2-WA14)
- 묶음: 코드
- 원장·시나리오: RTC-L08, RTC-L09, RTC-L25, RTC-L28, RTC-L29 / RTC-G01, RTC-G31
- 지금: `rtc_click`(`rtc:759-770`)은 `rtc_dep_place`가 돌려주는 옮긴 수 `reg0`(`rtc:723`)을 보지 않고 늘 `dep_moved`·`moved_dir`·`moved`를 낸다. 돌격·정지 키(`rtc:1059-1060`)와 대형 버튼 `form_btn`(`rtc:835-838`)도 고른 수를 보지 않고 성공 알림을 낸다. 일제 사격 키는 같은 경우 `v_none`(`전장 지휘: 고른 대형이 없습니다.` `rtc:345`)을 낸다(`rtc:623`·`rtc:629`).
- 증거: `P3 고른 대형 없음 클릭: ['moved']`, `P3 고른 대형 없음 V·B: ['charge', 'stand']`, `P3 고른 대형 없음 3열 버튼: ['f_rows']`.
- 바라는 동작: 고른 대형이 하나도 없을 때 지면 클릭·끌기, V, B, 오른쪽 대형 버튼을 누르면 `전장 지휘: 고른 대형이 없습니다.` 한 줄만 뜨고 명령은 나가지 않는다. 배치 클릭과 끌기 이동(줄 세우기)은 고른 대형에 병사가 한 명도 없어 옮긴 수가 0이면 성공 알림을 내지 않는다(그냥 클릭 이동·돌격·정지·대형 버튼은 고른 대형이 있으면 지금처럼 알린다).
- 방법:
  1. `rtc_click`(`rtc:764-770`): `sel_mask`가 고른 묶음을 `:l4`에 둔 뒤의 바깥 `try_begin`에 **첫 갈래**를 더한다 — `'try_begin', 'eq :l4 0', f'display_message {Q["v_none"]}', ELSE, 'eq rtc_dep 2', …(지금 갈래들)`. `rtc_dep_place`를 부르는 두 갈래의 성공 알림은 `*iff('gt reg0 0', f'display_message {Q["dep_moved"]}')`, `*iff('gt reg0 0', f'display_message {Q["moved_dir"]}')`로 감싼다(`gt reg0 0`을 갈래의 맨 조건 줄에 그냥 두면 옮긴 수가 0일 때 다음 `else_try` 갈래로 떨어져 다른 동작이 돈다. 반드시 안쪽 `try`로).
  2. 돌격·정지 키(`rtc:1059-1060`, `V002`·`RTC-C09`가 고친 꼴): 키 조건 다음을 `*sel_mask(':l17', ':l31')`, `'try_begin', 'eq :l31 0', f'display_message {Q["v_none"]}', ELSE, (지금 본문: `rtc_sel_sync` → `assign rtc_ofrm 3` → 명령 → (정지는 `rtc_line_watch 1`) → 알림), 'end_try'`로. `:l31`은 화면 `run`이 쓰지 않는 번호다(`run`은 `:l0`~`:l24`·`:l28`·`:l29`를 쓴다).
  3. `form_btn`(`RTC-C12`가 감싼 꼴): `agent_get_team :l1 :l0` 다음에 `*sel_mask(':l1', ':l3')`, `'try_begin', 'eq :l3 0', f'display_message {Q["v_none"]}', ELSE, (지금 본문: `rtc_sel_sync`부터 알림 `end_try`까지), 'end_try'`.
  새 문구 없음.
- 미치는 곳: `rtc:759-770`, `rtc:1059-1060`, `rtc:832-838`. `v_none`을 세 번으로 단정하는 `t:787`은 일제 사격 흐름이라 그대로. 돌격·정지 키와 대형 버튼·클릭을 누르는 기존 단정(`t:1533`·`t:1535`의 키, `dec07_tests`의 `btn()`, `lclick`)은 대형을 고른 상태에서 돈다 — 이 변경으로 `v_none`이 나와 깨지는 단정이 있으면 그 자리의 `vm.listen`이 비어 있는 것이므로 그 단정 앞에서 그 시험이 뜻한 대형을 `vm.listen`에 준다(기대값은 바꾸지 않는다). 같은 파일: `V002`·`RTC-C09`·`RTC-C12`(앞), `V004`(`rtc_click`의 `rtc_move` 줄, 뒤).
- 통과 조건: 새 단정 넷(함수 `new_tests`의 끝. 0절의 새 장면 `v`에 `v.exec(cam[-60.0])`, 병사 20을 대형 5에 두고 `v.listen = set(); v.ray = ((10.0, 20.0, 30.0), (0.0, 0.0, -1.0))`). 단정마다 `v.msgs = []; v.calls = []; v.orders = []`로 시작한다. ㉠ `고른 대형 없음: 클릭`: `lclick(v, run)` → `v.msgs == [Q['v_none']] and v.orders == []`. ㉡ `고른 대형 없음: 돌격·정지 키`: `v.clicked = {R.K_V}; frames(v, run, 1); v.clicked = {R.K_B}; frames(v, run, 1)` → `v.msgs == [Q['v_none']] * 2 and not [c for c in v.calls if c[0].startswith('team_give')]`. ㉢ `고른 대형 없음: 대형 버튼`: `v.tp = (v.g['rtc_bt0'] + 2, 0); v.exec(cam[-62.0])` → `v.msgs == [Q['v_none']] and not [c for c in v.calls if c[0].startswith('team_give')]`. ㉣ `고른 대형에 병사가 없으면 끌기 이동 알림 없음`: `v.listen = {6}`(병사 없는 대형) 뒤 `lclick(v, run, drag=((600, 375), ((0.0, 30.0, 30.0), (0.0, 0.0, -1.0))))` → `v.msgs == []`. 고치기 전 거짓(지금은 `moved`·`charge`·`stand`·`f_rows`, ㉣은 `moved_dir`). 고친 뒤 참.
- 게임 확인: RTC-G01(대형을 고르지 않고 지면 클릭·V·B·`3열`: 같은 한 줄).
- 세이브·번호: 새 레코드 없음.

### V004 (중/중) 전장 지휘가 내는 명령의 엔진 알림 줄을 끈다 — 자동·수동 일제 사격과 클릭 이동 (합침: U19-가)
- 묶음: 코드
- 원장·시나리오: RTC-L08, RTC-L11 / RTC-G02, RTC-G03, RTC-G29
- 지금: `volley_tick`의 두 `team_give_order`(`rtc:640-641`)와 `volley_keys`의 `team_give_order`(`rtc:621`·`rtc:625`·`rtc:626`)는 알림을 끄지 않는다. 자동 일제 사격을 켜 두면 쏘고 멈출 때마다 `Archers, 사격 개시!`·`사격 중지!`가 쌓이고, 수동 키도 누를 때마다 대형 수만큼 엔진 줄이 뜬다. 그냥 클릭 이동(`rtc:770`의 `call_script rtc_move`)도 원본 지도 클릭 블록을 그대로 돌려 대형마다 `…, 여기서 대기!`가 뜬다. 같은 파일의 `fire_all`(`rtc:646`), `dep_place`(`rtc:723`), `dep_end`(`rtc:876-880`·`rtc:884-886`)는 `set_show_messages 0`·`1`로 감싼다.
- 증거: `P17 volley_tick에 set_show_messages: False volley_keys: False fire_all: True`. 게임: `G2_obs.md` 156~157행(14:15 자동 일제 사격 알림 되풀이), 554행(`0` 뒤 땅 클릭에 엔진 줄 9개 + 전장 지휘 줄), `build\final2\g2r2\fact_A.md:28`(N·M·쉼표 네 번에 20줄 남짓).
- 바라는 동작: 자동 일제 사격이 도는 동안 알림 구역에 엔진 줄이 쌓이지 않는다. 수동 일제 사격 키·발사 키·자동 키와 그냥 클릭 이동은 전장 지휘 알림 한 줄(`v_man`·`v_fire`·`v_auto`·`v_off`·`moved`)만 남긴다(사용자 결정 U19-가).
- 방법: 작은 도우미 `quiet(*ops)` = `['set_show_messages 0', *ops, 'set_show_messages 1']`을 `fire_all` 옆에 두고 ① `volley_tick`(`rtc:640-641`)의 두 `team_give_order`를 낱낱이 감싼다(`quiet(f'team_give_order :l3 {k} {ORD_HOLD_FIRE}')`), ② `volley_keys`의 `hold`·`shoot`·`off` 안 `team_give_order`(`rtc:621`·`rtc:625`·`rtc:626`)를 같은 식으로, ③ `rtc_click`(`rtc:770`)의 `call_script rtc_move :l0`을 `*quiet('call_script rtc_move :l0')`로(`RTC-C09`의 `assign rtc_ofrm 3`은 그 앞에 그대로). 전장 지휘 자신의 `display_message`는 감싼 구간 **밖**에서 낸다(지금 차례 그대로). 감싼 구간은 명령 한 줄씩이라 그 안에 조건이 없다(조건 실패로 `set_show_messages 1`을 건너뛰어 알림이 꺼진 채 남는 일이 없다).
- 미치는 곳: `rtc:612-641`, `rtc:770`. 돌격·정지 키(`rtc:1059-1060`)와 정지 덮기는 넣지 않는다(판정과 결정 U19-가의 범위가 자동·수동 일제 사격과 클릭 이동이고, 그 키들의 엔진 줄은 게임 기록에 관찰이 없다). 시험 해석기: `VM.reset()`(`t:87-110`)에 `self.show = 1; self.loud = []`, `set_show_messages` 갈래(`t:462-463`, 지금 `pass`)를 `self.show = v(0)`으로, `team_give_order`를 기록하는 줄(`t:420`) 다음에 `if self.show: self.loud.append(self.orders[-1])`(알림이 켜진 채 낸 엔진 명령만 모은다). `test_sai.VM`이 이 갈래들을 다시 정의하지 않으면 그대로 물려받는다(0절의 `test_sai.py` 실행으로 확인). 같은 파일: `RTC-C12`·`V002`(같은 스크립트, 먼저), `RTC-C04`·`RTC-C09`(`rtc_click`, 먼저).
- 통과 조건: 새 단정 둘(함수 `new_tests`의 끝, `RTC-C04`의 단정 뒤. 0절의 새 장면 `v`에 `v.exec(cam[-60.0])`, 병사 20을 대형 5에 두고 `v.listen = {5}; v.ray = ((10.0, 20.0, 30.0), (0.0, 0.0, -1.0)); v.loud = []; v.orders = []`). ㉠ `일제 사격 키·자동 일제 사격·클릭 이동은 엔진 알림 없이 명령한다`: `R.K_N`·`R.K_M`·`R.K_COMMA`를 차례로 `v.clicked = {키}; frames(v, run, 1)`, 이어서 `v.g['rtc_cam'] = 0`으로 두고 `for _ in range(40): v.time += 200; fire(v, trig[7])`(자동 일제 사격이 쏘기·멈추기를 바꾸는 시간), `v.g['rtc_cam'] = 1`로 되돌려 `lclick(v, run)` → `len(v.orders) >= 3 and v.loud == []`(명령은 나갔고 알림이 켜진 채 나간 것은 없다). ㉡ `알림 끄기는 스크립트가 끝나면 풀려 있다`: 같은 흐름 뒤 `v.show == 1`. 고치기 전 거짓(㉠의 `v.loud`가 비어 있지 않아 `FAIL`. 해석기 쪽 세 줄을 먼저 넣고 본다). 고친 뒤 참.
- 게임 확인: RTC-G02·RTC-G03(N → M → 쉼표: 누를 때마다 전장 지휘 줄 하나), RTC-G29(자동 일제 사격 30초: 엔진 줄이 쌓이지 않음), RTC-G01(`0` 뒤 땅 클릭: `전장 지휘: 고른 대형을 그 자리로 보냈습니다` 한 줄).
- 세이브·번호: 새 레코드 없음.

### U12 (결정) 붙잡은 줄에 들어온 증원을 그 줄 뒤에 세운다 (합침: O20)
- 묶음: 코드
- 원장·시나리오: RTC-L31, RTC-L29 / RTC-G09, RTC-G37
- 지금: 줄 붙잡기는 병사 슬롯으로 한다. `dep_place`의 전투 중 갈래가 줄을 세울 때 병사마다 `SLOT_TK`(대형 번호 + 1)와 줄 자리 `SLOT_TX`·`SLOT_TY`를 주고(`rtc:714`의 `keep_slots`), 배치로 세운 줄은 `dep_end`가 지정 목적지를 읽어 같은 슬롯을 준다(`rtc:870-871`). `TRIGGERS[13]`(0.5초마다, 조건 `gt rtc_bh 0`·`!eq rtc_dep 2`)의 `line_keep`(`rtc:670-680`)은 **`SLOT_TK`가 그 대형인 병사에게만** 줄 자리를 다시 준다. 뒤늦게 들어온 증원은 슬롯이 0이라 대상이 아니고, 그 대형의 원본 명령이 제자리 정지(`rtc:718`·`rtc:877`)라 들어온 자리에 선다. 한 줄 인원(`dep_place`의 지역 변수 `pr`)과 자리 번호(`:l46`)는 어디에도 남지 않는다. 줄 가운데와 앞 방향은 `rtc_cx{k}`·`rtc_cy{k}`·`rtc_cw{k}`에, 간격 단계는 `rtc_sl{k}`에 있다.
- 증거: `P12 붙잡은 대형 1: 줄 자리 받은 병사 [950] (950 슬롯 있음, 951 증원·슬롯 없음)`. 게임: `G2_obs.md` 142행(14:03 증원 18명쯤이 시작 자리 근처에 흩어져 30초 넘게 서 있음).
- 바라는 동작: 붙잡아 둔 대형에 증원이 들어오면 1초 안에 그 줄로 걸어가 **지금 줄의 마지막 자리 다음부터** 선다(마지막 줄의 빈 오른쪽을 채우고, 차면 같은 한 줄 인원으로 뒤에 새 줄). 이미 서 있는 병사의 자리는 바뀌지 않는다. 그 대형을 풀면(이동 명령·돌격·정지 키) 증원도 함께 풀린다. 줄 수·밀집·산개 버튼을 누르면 지금처럼 증원까지 넣어 줄 전체를 다시 세운다. 대역은 지금처럼 켠 자리에 선다(줄 뒤로 보내지 않는다). 도망치는 병사(엔진 도주·PoP 도주 상태)는 줄로 부르지 않는다.
- 방법: (한 길로 정함) 줄 전체를 다시 세우지 않고(`rtc_dep_redo` 방식은 싸우는 병사의 자리까지 옮긴다) 새로 온 병사만 뒤에 붙인다. 상태는 **에이전트 슬롯**에 담는다(전역 변수는 대형 9개 x 2값이라 남은 칸에 들어가지 않는다).
  1. 슬롯 둘을 더한다: `SLOT_TN = 1213`(줄 자리 번호 + 1, 0 = 없음), `SLOT_TP = 1214`(그 줄의 한 줄 인원). `rtc:280` 옆에 상수와 주석.
  2. `dep_place`(`rtc:683-723`)의 병사 반복 안, `'val_add :l46 1'` 앞에서 **배치 중·전투 중 두 갈래 모두**(안쪽 `try_begin … end_try` 다음 자리) `store_add :l10 :l46 1`, `agent_set_slot :l8 1213 :l10`, `agent_set_slot :l8 1214 {pr(k)}`를 적는다(`:l10`은 `keep_slots`가 쓰고 난 임시 변수다 `rtc:714`. 배치 중 갈래는 `SLOT_TK`를 주지 않는 지금 그대로 — `dep_end`가 `SLOT_TK`를 줄 때 이 두 슬롯이 이미 있다).
  3. 새 스크립트 `rtc_line_join`(`NAMES` 끝, 인자 없음). 본문 전체를 `try_begin … end_try`로 감싼다: `set_fixed_point_multiplier 100`, `get_player_agent_no :l9`, `ge :l9 0`, `agent_get_team :l0 :l9`. 대형 k = 0~8마다(빌드 때 풀어 쓴다) `store_and :l4 rtc_bh {1 << k}`, `gt :l4 0`이면
     - ㉠ `assign :l10 0`, `assign :l11 0`, `try_for_agents :l8`로 `agent_slot_eq :l8 1210 {k + 1}`인 에이전트마다 먼저 `SLOT_TP`(`agent_get_slot :l5 :l8 1214`, `val_max :l11 :l5`)의 최댓값을 구하고, 그 뒤에 조건 `agent_is_alive :l8`, `!agent_is_routed :l8`, `agent_slot_eq :l8 {SLOT_ROUT} 0`, `agent_get_division :l2 :l8`, `eq :l2 {k}`(`line_keep` `rtc:675-676`과 같은 조건)를 지난 병사만으로 `SLOT_TN`(`agent_get_slot :l5 :l8 1213`, `val_max :l10 :l5`)의 최댓값을 구한다. 마지막 자리 병사가 죽거나 도망치거나 대형을 옮기면 그 뒤 빈 자리부터 채우고, 지금 서 있는 병사가 하나도 없으면 0번 자리부터 다시 채운다(한 줄 인원은 죽은 병사의 기록으로도 남는다). 이어서 `gt :l11 0`(자리 번호를 가진 병사가 없으면 이 대형은 건너뛴다 — 지금 동작).
     - ㉡ 옆 간격 `:l12` = `rtc_sl{k}` x `SP_STEP` + `SP_X`, 줄 간격 `:l13` = `rtc_sl{k}` x `SP_STEP` + `SP_Y`(`rtc:700`과 같은 식), 줄 너비의 반 `:l14` = (`:l11` - 1) x `:l12` 를 2로 나눈 몫(`store_div`. `dep_place`가 줄 가운데를 `너비 / 2`로 잡는 것 `rtc:715`와 같은 버림).
     - ㉢ `try_for_agents :l8`: `*friend(':l8', ':l0')`(살아 있음·사람·엔진 도주 아님·숨긴 몸 아님·같은 팀, `:l3` = 대형. `friend`가 `:l2`·`:l3`을 쓴다), `eq :l3 {k}`, `!eq :l8 :l9`, `!eq :l8 rtc_dec`, `!agent_slot_eq :l8 1210 {k + 1}`(그 줄에 아직 서지 않은 병사. 다른 붙잡은 대형에서 옮겨 와 옛 줄 번호가 남은 병사도 새 줄로 들어온다), `agent_slot_eq :l8 {SLOT_ROUT} 0`(PoP 도주 상태가 아님 — `line_keep` `rtc:676`과 같은 조건)인 병사마다 — 자리 번호 i = `:l10`. `store_mod :l5 :l10 :l11`, `val_mul :l5 :l12`, `val_sub :l5 :l14`(옆), `store_div :l6 :l10 :l11`, `val_mul :l6 :l13`, `val_mul :l6 -1`(앞뒤). 위치 `P_R1`: `init_position`, `position_set_x`·`position_set_y`를 `rtc_cx{k}`·`rtc_cy{k}`로, `position_rotate_z_floating P_R1 rtc_cw{k}`, `position_move_x P_R1 :l5`, `position_move_y P_R1 :l6`, `position_set_z_to_ground_level P_R1`(자리 식은 `rtc:709-710`과 같다). 그 병사에 `agent_clear_scripted_mode :l8`, `agent_set_scripted_destination :l8 P_R1 1`, `*keep_slots(':l8', k + 1, P_R1, ':l7')`, `val_add :l10 1`, `agent_set_slot :l8 1213 :l10`, `agent_set_slot :l8 1214 :l11`.
  4. `TRIGGERS[13]`(`rtc:1174`)의 결과를 `[*line_keep(), 'call_script rtc_line_join']`로(조건·주기는 그대로. 트리거 번호 불변).
  5. 풀 때는 고칠 것이 없다: `line_watch`(`rtc:750`)와 `dep_place`(`rtc:707`)가 `SLOT_TK`로 찾아 지우므로 증원도 함께 풀린다. `SLOT_TN`·`SLOT_TP`는 `SLOT_TK`가 0이면 읽지 않으므로 지우지 않아도 된다.
- 미치는 곳: `rtc:280`, `rtc:683-723`, `rtc:1174`, `NAMES` 끝. 건드리지 말 곳: `line_keep`(그대로), `dep_hold`(배치 중 붙잡기 — 배치 중에는 `TRIGGERS[13]`이 돌지 않는다), `dep_end`. `t:939`의 `R.TRIGGERS[13]` 조건 단정은 그대로 참(결과는 단정하지 않는다). 시험에 스크립트 수를 고정한 단정은 없다(`grep -n "len(R.NAMES)" tools/wbmerge/test_rtc.py` 0건). 문서 수치(3절 `RTC-D02`)의 스크립트 수가 29 → 30으로 바뀐다. 사실이 달라지는 문서 줄 `docs/rtc/RTC_02_IMPLEMENTATION.md:227`(`증원으로 들어온 병사(슬롯이 없어 붙잡히지 않음)`)은 3절 `R2-A33`이 다룬다. 같은 파일: `RTC-C06`(슬롯 1215), `RTC-C09`(`dep_place`의 `rtc_ofrm`).
- 통과 조건: 새 단정 일곱(함수 `dec07_tests`의 끝. 0절의 새 장면 `v`에 `v.exec(cam[-60.0])`. 대역이 어느 대형에 들든 겹치지 않게 대형 5를 쓴다: 병사 30·31·32를 대형 5에 두고 `v.listen = {5}`, `v.mouse, v.ray = (500, 375), ((10.0, 20.0, 30.0), (0.0, 0.0, -1.0)); lclick(v, run, drag=((600, 375), ((0.0, 30.0, 30.0), (0.0, 0.0, -1.0))))`로 전투 중 끌기 — `t:912`와 같은 값이라 앞 방향 45도, 한 줄 3명). ㉠ `줄을 세우면 자리 번호와 한 줄 인원을 슬롯에 둔다`: `[v.aslot.get((i, R.SLOT_TN)) for i in (30, 31, 32)] == [1, 2, 3]`이고 `SLOT_TP`가 모두 3. ㉡ `붙잡은 줄에 들어온 병사는 마지막 자리 다음에 선다`: `keep = {i: (v.aslot[(i, R.SLOT_TX)], v.aslot[(i, R.SLOT_TY)]) for i in (30, 31, 32)}`를 적어 두고, 병사 35·36을 대형 5(자리 (50, 50))에, 37을 대형 6에 더한 뒤 `v.scripted = {}; fire(v, trig[13])`. `lay = layout([[30, 31, 32, 35, 36]], v.g['rtc_cx5'] / 100, v.g['rtc_cy5'] / 100, 45.0, rows=[2])`(다섯 명 2열 = 한 줄 3명. `t:965`와 같은 부르기)에 대해 35·36의 `v.scripted[i][0]`의 x·y가 `lay[i]`와 0.02 안, `v.scripted[i][1] == 'attack'`, `SLOT_TK`가 6, `SLOT_TN`이 4·5, `SLOT_TP`가 3이고, 30·31·32의 `SLOT_TX`·`SLOT_TY`가 `keep` 그대로. ㉢ `붙잡지 않은 대형·플레이어·대역·도주 병사는 부르지 않는다`: 같은 `fire` 뒤 `37 not in v.scripted and v.player not in v.scripted`. 이어서 병사 38을 대형 5에 더해 `v.aslot[(38, R.SLOT_ROUT)] = 1`, `R.DECOY`면 `v.div[v.g['rtc_dec']] = 5`로 두고 `fire(v, trig[13])` → `v.aslot.get((38, R.SLOT_TK), 0) == 0`이고 (`R.DECOY`면) 대역의 `SLOT_TK`도 0. ㉣ `풀면 증원도 풀린다`: `v.cleared = []; v.run_script('rtc_line_watch', 1)` → `{35, 36} <= set(v.cleared)`이고 `v.g['rtc_bh'] & 32 == 0`. ㉤ `배치로 세운 줄도 전투 시작 뒤 증원을 받는다`: 또 다른 새 장면 `w`에서 `w.g.update(rtc_on=1, rtc_dep=2); w.exec(cam[-60.0]); w.g['rtc_yaw'] = 0`, 병사 30·31·32를 대형 5에 두고 `w.scripted[i] = ((0, 0, 0), 'no_attack', 1)`, `w.listen = {5}; w.ray = ((10.0, 20.0, 30.0), (0.0, 0.0, -1.0)); lclick(w, run)`(배치 클릭), `w.run_script('rtc_dep_end')`, 병사 35·36을 대형 5에 더하고 `fire(w, trig[13])` → 35·36의 `SLOT_TK`가 6이고 지정 목적지가 `layout([[30, 31, 32, 35, 36]], w.g['rtc_cx5'] / 100, w.g['rtc_cy5'] / 100, 0.0, rows=[2])`와 0.02 안. ㉥ `마지막 자리 병사가 죽으면 그 자리부터, 모두 죽으면 앞자리부터`: 또 다른 새 장면 `z`에서 ㉠과 같은 끌기로 30·31·32를 세우고 `z.dead.add(32)`, 병사 35를 대형 5에 더해 `fire(z, trig[13])` → 35의 `SLOT_TN`이 3이고 지정 목적지가 앞서 적어 둔 32의 자리와 0.02 안. 이어서 `z.dead |= {30, 31, 35}`, 병사 36을 대형 5에 더해 `fire(z, trig[13])` → 36의 `SLOT_TN`이 1, `SLOT_TP`가 3, 지정 목적지가 30의 자리. ㉦ `입력 모듈은 새 에이전트 슬롯을 쓰지 않는다`: `not (pf.slot_usage_text(SRC)['agent'] & {1213, 1214, 1215})`(`test_rtc.py:27`이 이미 `port_features`를 가져온다. 지금도 참인 지킴이다 — 2026-12-12 `build\er2\base18`에서 1200~1399 사용 0건). 고치기 전 거짓(㉠은 슬롯이 없어 `FAIL`, ㉡·㉥은 새 병사가 `v.scripted`에 없어 `FAIL`). 고친 뒤 참.
- 게임 확인: RTC-G37·RTC-G09(증원이 있는 규모의 전투에서 배치로 보병·궁병 줄을 세우고 시작 → 증원 알림 뒤 새 병사들이 줄 뒤쪽으로 걸어가 줄지어 섬, 앞줄 병사는 움직이지 않음. 그 대형에 돌격을 내리면 증원도 함께 돌격).
- 세이브·번호: 스크립트 1개를 목록 끝에. 전역 변수 없음. 에이전트 슬롯 1213·1214는 전투마다 0에서 시작하고, 0이면 그 병사는 지금과 같이 다뤄진다.

### RTC-C08 (중) 19단계가 생성 가드·전술 가드를 건 수를 스스로 확인한다
- 묶음: 코드
- 원장·시나리오: RTC-L19, RTC-L33, RTC-L37 / 없음
- 지금: `msts()`는 생성 가드와 전술 가드를 건 자리를 `spawn_guarded`·`tactic_guarded`에 모으기만 하고(`rtc:1457`, `rtc:1485-1492`) 수를 검사하지 않는다(처치 수 HUD만 1개인지 본다 `rtc:1495-1496`). 원본 트리거의 꼴이 달라져 한 곳도 못 찾아도 생성이 성공으로 끝난다. 수는 시험만 단정한다(`t:1292-1295`, `t:1765`). 생성 가드는 대역이 있는 빌드에서만 건다(`rtc:1485`의 `if DECOY and …`) — `RTC_DECOY=0`이면 `spawn_guarded`는 빈 사전이다(`t:1765`가 그렇게 단정한다).
- 증거: `P19 전술 스크립트 이름을 못 찾게 한 생성기: 빌드됨, tactics {}`. 지금 값은 `P21 … spawn {'mst_castle_attack_walls_defenders_sally': [9], 'mst_lead_charge': [18]} tactics {'mst_castle_attack_walls_defenders_sally': [55, 57], 'mst_lead_charge': [38, 41, 69, 71]}`.
- 바라는 동작: (보이는 것 없음) 원본이 바뀌어 가드를 걸 자리를 못 찾으면 19단계가 멈추고 무엇이 모자란지 알린다. 대역이 없는 빌드(`RTC_DECOY=0`)는 지금처럼 생성 가드 없이 끝난다.
- 방법: 상수 `SPAWN_GUARD_N = {'mst_lead_charge': 1, 'mst_castle_attack_walls_defenders_sally': 1}`, `TACTIC_GUARD_N = {'mst_lead_charge': 4, 'mst_castle_attack_walls_defenders_sally': 2}`를 `TACTIC_SCRIPTS`(`rtc:257`) 옆에 둔다. `msts()`의 템플릿 반복이 끝난 뒤(`return L` 앞) 두 번 견준다: `{m: len(v) for m, v in spawn_guarded.items()} != (SPAWN_GUARD_N if DECOY else {})`면 `PortError(f'생성 가드 수가 다르다: {…}')`, `{m: len(v) for m, v in tactic_guarded.items()} != TACTIC_GUARD_N`이면 `PortError(f'전술 가드 수가 다르다: {…}')`(표에 없는 템플릿에 걸린 것도 이 비교에 걸린다).
- 미치는 곳: `rtc:1456-1504`, `rtc:257` 옆. `t:1292-1295`·`t:1765`는 그대로 둔다(자리 번호까지 본다). 같은 파일: `RTC-C01`(같은 함수에 사망 카메라 판정), `RTC-C15`.
- 통과 조건: 새 단정 둘(함수 `refusals`, `t:1667-1757`의 `try` 안. 모듈 값을 잠깐 바꾸고 `finally`에서 되돌린다). ㉠ `전술 가드를 못 찾으면 멈춘다`: `keep = R.TACTIC_SCRIPTS; R.TACTIC_SCRIPTS = ('nope',)` 뒤 `R.build(SRC, os.path.join(tmp, 'o_nt'))`가 `PortError`를 내고 문구에 `전술 가드`가 있다. ㉡ `생성 가드를 못 찾으면 멈춘다`: **`if R.DECOY:` 안에서만** — `keep = R.SPAWN_PARTY; R.SPAWN_PARTY = ('nope',)` 뒤 같은 빌드가 `PortError`(문구에 `생성 가드`). 고치기 전 거짓(지금은 빌드가 끝나 `check(False, …)`로 `FAIL`). 고친 뒤 참. 공통 통과 조건의 `RTC_DECOY=0` 재실행(`t:1774-1778`)이 실패 없이 끝난다(대역 없는 빌드가 생성 가드 0개로 통과).
- 게임 확인: 없음
- 세이브·번호: 새 레코드 없음.

### RTC-C15 (하) 입력이 맞지 않을 때의 멈춤을 `PortError`로 하고 시험이 일으켜 본다 (합침: RTC-T05)
- 묶음: 코드
- 원장·시나리오: RTC-L37 / 없음
- 지금: 전투 템플릿 하나가 빠진 입력을 주면 `msts()`의 정렬 키 `next()`(`rtc:1461`, 기본값 없음)에서 `StopIteration`으로 죽는다. 또 멈춤 조건 가운데 `18단계(DFES) 출력이 아니다`(`rtc:1331-1332`)와 변수 끝이 `VAR_END`를 넘을 때(`rtc:1340-1341`)는 시험이 일으켜 보지 않는다(`t:1289`는 지금 수가 3000 이하인 것만 본다).
- 증거: `P9 템플릿 빠진 입력: StopIteration ''`. `grep -n "18단계\|겹친다" tools/wbmerge/test_rtc.py`가 머리말과 `t:1289`뿐.
- 바라는 동작: (보이는 것 없음) 입력이 틀리면 19단계가 `중단: …` 한 줄과 함께 멈춘다.
- 방법: `msts()`의 첫 줄(`rtc:1461`의 `for` 앞)에 `for m in TARGETS:` — `L`에 `x.split()[:1] == [m]`인 줄이 없으면 `raise PortError(f'전투 템플릿 없음: {m}')`. `refusals`에 거부 시험 셋(모두 이 함수가 이미 쓰는 방식 — `SRC`의 `.txt`와 `languages`를 임시 폴더에 복사해 한 곳을 바꾼다 `t:1741-1746`): ① `mission_templates.txt`에서 `b'mst_bandit_lair '`를 `b'mst_bandit_laix '`로 바꾼 입력 → 문구에 `전투 템플릿 없음`. ② `troops.txt`에서 `b'trp_dfes_store '`를 `b'trp_dfes_storx '`로 바꾼 입력(생성기가 `rtc:1331`에서 보는 이름) → 문구에 `18단계`. ③ `keep = R.VARS; R.VARS = R.VARS + [f'rtc_over{i}' for i in range(R.VAR_END - R.BASE - len(R.VARS) + 1)]`로 늘린 생성기로 `R.build(SRC, …)`(`finally`에서 되돌림) → 문구에 `겹친다`.
- 미치는 곳: `rtc:1461`, `t:1667-1757`. 같은 파일: `RTC-C08`(같은 함수).
- 통과 조건: 새 단정 `전투 템플릿이 빠지면 멈춘다`·`18단계 출력이 아니면 멈춘다`·`변수가 외교 자리를 넘으면 멈춘다`. 고치기 전 거짓 — 첫째가 지금 `StopIteration`으로 시험 자체가 죽는다. 둘째·셋째는 지금도 참이어야 한다(멈춤 조건은 이미 있고 시험만 없다 — 거짓이면 생성기 결함이므로 보고한다). 고친 뒤 셋 다 통과.
- 게임 확인: 없음
- 세이브·번호: 새 레코드 없음.

### RTC-T04 (하) 시험 문구의 옛 키 글자를 지금 기본 키로
- 묶음: 코드
- 원장·시나리오: RTC-L02, RTC-L09 / 없음
- 지금: 단정 문구 다섯 줄(`t:1475`·`t:1477`·`t:1483`·`t:1533`·`t:1535`)이 옛 기본 키 글자(`F:`·`R:`·`Q 1초:`·`G:`·`X:`)를 적는다. 지금 기본 키는 `CUSTOM`(`rtc:139-153`)의 PgDn·PgUp·←·V·B다. 단정 내용은 맞다.
- 증거: 그 다섯 줄과 `rtc:139-153`을 나란히 읽음.
- 바라는 동작: (보이는 것 없음) 시험 출력의 문구가 지금 키와 같다.
- 방법: 다섯 줄의 문구 머리를 그 단정이 누르는 키의 지금 이름으로 바꾼다(단정 식은 그대로. 어느 키인지는 그 단정 바로 위의 `vm.down`·`vm.clicked`에 넣는 `R.K_…` 상수로 읽는다 — 낮추기 `PgDn:`, 올리기 `PgUp:`, 왼쪽 돌기 `← 1초:`, 돌격 `V:`, 정지 `B:`).
- 미치는 곳: 그 다섯 줄뿐. `V019`가 `CUSTOM`의 이름(키가 아니라 설정 화면 글)을 바꾸지만 이 문구와는 무관하다.
- 통과 조건: 고치기 전 거짓 — `grep -c "f'F: \|f'R: \|f'Q 1초\|f'G: \|'X: \|f'X: " tools/wbmerge/test_rtc.py`가 0. 고친 뒤 참. 공통 통과 조건.
- 게임 확인: 없음
- 세이브·번호: 해당 없음(시험만).

## 2. 화면

지시서 2의 차례: `V005` → `V028` → `V006` → `V012` → `V019` → `R2-WA13` → `V016` → `V017` → `RTC-T06`. 모두 1절이 다 적용된 뒤의 `rtc_patch.py`·`test_rtc.py` 위에서 고친다(1절이 더한 것: `rtc_fl`, `val_or`를 아는 해석기, `cam_off`의 새 꼴, `h2d`·`dep_off`, `rtc_line_join`).

### V005 (U10) 대형 이름표와 `[k]` 표식이 겹치지 않게 하고 인원을 괄호에 넣는다 (합침: R2-WA15)
- 묶음: 화면
- 원장·시나리오: RTC-L10 / RTC-G01, RTC-G06 (화면 RTC-S04, RTC-S06, RTC-S08)
- 지금: `marks()`(`rtc:576-599`)는 대형마다 이름표를 병사 평균 위치 위(`LABEL_Z`)에, `[k]`를 명령 위치 지면 위(`ORDER_Z`)에 `rtc_mark_at`(`rtc:602-609`)으로 따로 놓는다. 서로의 자리를 보지 않으므로 ㉮ 대형이 명령 위치에 서 있으면 `[k]`가 제 이름표 위에 겹치고, ㉯ 가까운 대형들의 이름표가 틈 없이 쌓인다. ㉰ 이름표 글 `mk_lab` = `{reg1} {s1} {reg2}`(`rtc:337-339`)는 번호·이름·인원이 띄어쓰기로만 이어져 이름이 숫자로 끝나면 `7 Unnamed 1 1`처럼 읽힌다. `rtc_mark_at`은 돌려주는 값이 없고, `marks()` 말고 끌기 화살표(`rtc:784`·`rtc:792`)도 부른다.
- 증거: 캡처 `build\final2\shots\G2\RTC-S04`(`[1]` x 577~602·y 636~654가 `1 Infantry 16` x 488~637·y 627~645 위), `X_T1_deploy_labels_overlap`(이름표 셋이 x 984~1144·y 487~534에 붙어 쌓임). `G2_obs.md` 136행, 401행(20:39), 410행, 413행(`7 Unnamed 1 1`). 해석기(`geo.py`): 대형 둘을 같은 자리에 두면 `rtc_ol5 1 (500, 429)`·`rtc_ol6 1 (500, 429)`(같은 자리에 둘 다 보임).
- 바라는 동작: ㉮ `[k]`가 제 대형 이름표와 겹칠 자리면 `[k]`를 숨긴다(이름표의 첫 글자가 같은 번호다). ㉯ 이름표끼리 겹치는 자리에 오면 뒤 번호 이름표를 위로 한 줄(22)씩 올려 세로 틈을 둔다. 올린 자리가 표식 구역 위 끝(y 700)에 닿으면 그 이름표는 숨긴다. ㉰ 이름표는 `1 Infantry (16)`, `1 Infantry (16) (수동 사격)` 꼴.
- 방법: 한 길로 정했다 — 숨김 + 위로 비키기(까닭: `[k]`를 이름표 끝에 붙이면 명령 위치라는 뜻이 사라지고, 그대로 두는 것은 결정 U10과 다르다).
  1. `rtc_mark_at`(`rtc:604-609`)의 끝에 세 줄: `assign reg0 :l1`(보였으면 1), `assign reg1 :l3`, `assign reg2 :l4`(화면 x·y, 1000 x 750. 보이지 않았으면 뜻 없는 값). 끌기 화살표 쪽은 부른 뒤 이 레지스터를 읽지 않고(`rtc:778-799`), `marks()`의 글 만들기는 `reg1`·`reg2`를 쓰기 직전에 다시 넣는다(`rtc:586`)라 부딪히지 않는다.
  2. 상수(`rtc:186` 옆): `MK_NEAR_X, LABEL_DY, ORD_NEAR = 160, 22, (110, 20)`(이름표끼리 겹친다고 보는 가로 차·올리는 높이, `[k]`가 제 이름표와 겹친다고 보는 가로·세로 차).
  3. `marks()`의 `draw`(`rtc:592-598`)를 **두 벌**로 다시 쓴다. 지역 변수는 `marks()`가 쓰지 않는 번호만 쓴다: `:l{40+k}` = 대형 k 이름표의 화면 x(보이지 않으면 -1), `:l{50+k}` = y, `:l8`(올렸는지), `:l9`(되풀이 변수), `:l10`(차).
     - 첫 벌(이름표, k = 0~8 차례로. 빌드 때 풀어 쓴다): `assign :l{40+k} -1`. `gt rtc_fn{k} 0`이면 지금처럼 `P_PK`를 정하고 `call_script rtc_mark_at rtc_ol{k}`, 아니면 `overlay_set_display rtc_ol{k} 0`. 부른 뒤 `eq reg0 1`이면 `assign :l{40+k} reg1`, `assign :l{50+k} reg2`, `assign :l8 0`, 그리고 k > 0일 때 `try_for_range :l9 0 {k}` 안에 앞 번호 j = 0~k-1의 견주기를 차례로 둔다(같은 견주기 묶음을 k번 되풀이한다 — 한 번 올린 자리가 먼저 견준 이름표와 다시 겹칠 수 있어서다. 되풀이를 일찍 끝내는 연산은 쓰지 않는다. 바뀐 것이 없는 회는 아무 일도 하지 않는다). j 견주기 하나: `try_begin`, `ge :l{40+j} 0`, `store_sub :l10 :l{40+k} :l{40+j}`, `val_abs :l10`, `!ge :l10 {MK_NEAR_X}`, `store_sub :l10 :l{50+k} :l{50+j}`, `val_abs :l10`, `!ge :l10 {LABEL_DY}`, `store_add :l{50+k} :l{50+j} {LABEL_DY}`, `assign :l8 1`, `end_try`.
     - 되풀이 뒤 `eq :l8 1`이면(자리를 올렸으면): `try_begin`, `ge :l{50+k} {MK_Y1}`, `overlay_set_display rtc_ol{k} 0`, `assign :l{40+k} -1`, `ELSE`, `call_script rtc_ui_zone :l{40+k} :l{50+k}`, `!eq reg0 0`, `overlay_set_display rtc_ol{k} 0`, `assign :l{40+k} -1`, `ELSE`, `set_fixed_point_multiplier 1000`, `position_set_x {P_SCR} :l{40+k}`, `position_set_y {P_SCR} :l{50+k}`, `overlay_set_position rtc_ol{k} {P_SCR}`, `end_try`. (올린 y가 700 이상이면 숨김 — 699는 보이고 700은 숨는다. `rtc_mark_at`의 범위 `is_between :l4 MK_Y0 MK_Y1` `rtc:607`과 같은 끝이다. 위로만 올리므로 왼쪽 아래 알림 구역 숨기기 `rtc:608`은 다시 볼 필요가 없다.)
     - 둘째 벌(`[k]`, k = 0~8): 지금의 조건(인원 있음, 고수이거나 붙잡은 줄)과 `P_PK` 정하기 그대로 `call_script rtc_mark_at rtc_om{k}` 뒤에 `*iff('eq reg0 1', f'ge :l{40+k} 0', f'store_sub :l10 reg1 :l{40+k}', 'val_abs :l10', f'!ge :l10 {ORD_NEAR[0]}', f'store_sub :l10 reg2 :l{50+k}', 'val_abs :l10', f'!ge :l10 {ORD_NEAR[1]}', f'overlay_set_display rtc_om{k} 0')`. 숨기는 갈래(`ELSE … overlay_set_display rtc_om{k} 0`)는 그대로.
  4. `mk_lab`·`mk_lab1`·`mk_lab2`(`rtc:337-339`)의 `{reg2}`를 `({reg2})`로(문구 레코드는 그대로, 내용만).
- 미치는 곳: `rtc:576-609`, `rtc:337-339`, `rtc:186` 옆. 함께 고칠 단정(이름표 글의 기대 문자열 다섯): `t:728` `'3 C2 1'` → `'3 C2 (1)'`, `t:733` `'6 C5 1'` → `'6 C5 (1)'`, `t:748` `'3 C2 2'` → `'3 C2 (2)'`, `t:750` `'3 C2 2 (수동 사격)'` → `'3 C2 (2) (수동 사격)'`·`'5 C4 1 (자동 사격)'` → `'5 C4 (1) (자동 사격)'`. 그 묶음(`t:722-753`)의 자리 단정은 대형들이 가로로 160 넘게 떨어져 있어 그대로 참이어야 한다. 이름표 꼴을 적은 `docs/FEATURES.md:247`은 3절 `R2-WA17`이 고친다. 그때의 꼴을 적은 계획·구현·확인 기록(`docs/rtc/README.md:87`, `docs/rtc/RTC_02_IMPLEMENTATION.md:31`, `HANDOFF.md:182`)은 고치지 않는다. 건드리지 말 곳: 표식 구역 상수 `MK_X0`~`MK_NY`(`rtc:186`), `rtc_mark_at`의 판정 줄. 같은 파일: `V028`(같은 화면 `load`).
- 통과 조건: 새 단정 넷(함수 `new_tests`의 끝. 0절의 새 장면 `v`에 `v.exec(cam[-60.0])` — 카메라는 (0, 0, 11.7)에서 +y 쪽 아래 35도를 본다. `c = v.cam; f = c.axis(1); t = -c.o[2] / f[2]; p = [c.o[k] + f[k] * t for k in range(3)]`는 화면 가운데에 비치는 지면 점(0, 16.71, 0)이고 그 위 이름표는 (500, 429)에 온다 — `geo.py` 출력. 표식 돌리기는 `v.g['rtc_mkf'] = R.MK_EVERY; v.run_script('rtc_marks', 1)`, 읽기는 `ol = lambda k: v.ovl[v.g[f'rtc_ol{k}']]`). ㉠ `이름표끼리 겹치면 위로 비킨다`: 병사 30·31·32를 같은 점 `p`에 대형 5·6·7로 두고 돌리면 셋 다 `display` 1, x가 같고 `[ol(k)['pos'][1] - ol(5)['pos'][1] for k in (5, 6, 7)] == [0, 22, 44]`. ㉡ `떨어진 이름표는 그대로`: 병사 31을 `(p[0] + 10.0, p[1], 0.0)`으로 옮기고 다시 돌리면 `ol(6)['pos'][1] == ol(5)['pos'][1]`이고 `ol(7)['pos'][1] - ol(5)['pos'][1] == 22`. ㉢ `제 이름표와 겹치는 명령 표식은 숨기고 떨어지면 보인다`: `v.morder[(1, 5)] = R.ORD_HOLD; v.opos[(1, 5)] = tuple(p); v.ground = lambda x, y: (R.LABEL_Z - R.ORDER_Z) / 100`(명령 표식이 이름표와 같은 점에 비치게 지면을 올린다)로 돌리면 `v.ovl[v.g['rtc_om5']]['display'] == 0`. 이어서 `v.ground = lambda x, y: 0.0; v.opos[(1, 5)] = (p[0] + 10.0, p[1], 0.0)`으로 돌리면 `display` 1(가로 차 약 249). ㉣ `올린 자리가 표식 구역 위 끝이면 숨긴다`: `d`를 50.0부터 0.05씩 늘려 가며 `round(screen(v.cam, [0.0, d, R.LABEL_Z / 100])[1] * 1000)`이 `R.MK_Y1 - 23`(677)인 `d`와 `R.MK_Y1 - 22`(678)인 `d`를 찾는다(`geo2.py`로 본 값은 134.65와 137.6. 못 찾으면 실패로 둔다. 이 장면은 `rtc_dep` 0·`rtc_mini` 0이라 버튼 구역 숨기기에 걸리지 않는다). 대형 5·6의 병사 둘(다른 병사는 치운다)을 (0, d, 0)에 두고 돌리면 677일 때 `ol(6)`이 `display` 1·y 699, 678일 때 `ol(6)['display'] == 0`. 고치기 전 거짓(㉠은 지금 `[0, 0, 0]`, ㉢의 첫째는 지금 `display` 1, ㉣은 지금 두 경우 모두 `rtc_ol6`이 제 자리 (500, 677)·(500, 678)에 보인다 — `geo2.py`). 고친 뒤 참. 고친 기대 문자열 다섯도 통과.
- 게임 확인: RTC-G06(배치에서 세 대형을 가까이 세움: 이름표 셋이 줄 사이 틈을 두고 읽힘, 제 줄 위의 `[k]`는 안 보임), RTC-G01(대형을 멀리 보낸 뒤: 가는 동안 명령 위치에 `[k]`가 보임). 캡처를 RTC-S04·`X_T1_deploy_labels_overlap`과 견준다. 상수 160·22·(110, 20)은 글자 크기에서 어림한 값이므로 캡처에서 글자가 닿으면 그 상수만 키운다.
- 세이브·번호: 새 레코드 없음(문구 3개의 내용만).

### V028 (U10) 위쪽 힌트 줄 뒤에 어두운 바탕판을 둔다
- 묶음: 화면
- 원장·시나리오: RTC-L41, RTC-L24, RTC-L30 / RTC-G38, RTC-G23 (화면 RTC-S03, RTC-S12, RTC-S02)
- 지금: 화면 위쪽의 넷째 힌트 줄 `h3`(y 715, `rtc:986`)와 배치 안내 줄 `rtc_dtx`(y 688, 초록, `rtc:991-993`)는 흰·초록 글자 + 검은 외곽선뿐이다(`rtc:285-286`, `rtc:184`). 새벽·낮의 밝은 하늘이 그 뒤에 오면 묻힌다. 두 줄의 가운데 x와 글자 크기는 작은 지도 유무로 **실행 때** 정한다(`:l25` 500 또는 410, `:l27` 800 또는 700 `rtc:981`). `cam_screen`에는 자리 놓기 도우미 `place`가 없다(`line`만 있다 `rtc:963-965`).
- 증거: 캡처 `build\final2\shots\G2\RTC-S03`·`RTC-S12`(첫 줄 x 140~560·y 25~45와 `배치` 초록 x 280~320·y 61~78이 주황 하늘에 묻힘), `G2_obs.md` 137행, 573행(00:17 낮 하늘에서 위 힌트 줄이 거의 안 읽힘). 판정 `G2_FINDINGS.md:70`.
- 바라는 동작: 자유 카메라 화면 위쪽의 힌트 줄(배치 중에는 두 줄) 뒤에 반투명한 검은 띠가 깔려 어떤 하늘에서도 읽힌다. 배치가 끝나 안내 줄이 사라지면 그 줄의 띠도 사라진다. 작은 지도를 가리지 않는다.
- 방법: `oso_ui.plate(mesh, place, x, y, w, h, ink)`(`tools/wbmerge/oso_ui.py:32-34`)를 쓴다. 이 도우미는 크기를 **빌드 때** 셈하므로(`w * 50`) 실행 때 값(`:l25`·`:l27`)을 넘길 수 없다. 그래서 작은 지도 유무의 두 경우를 빌드 때 상수로 정해 갈래 둘로 만든다.
  1. 상수(`rtc:223-225` 옆): `HINT_PLATE = (0x000000, 0x80)`(색, 불투명도), `PLATE_MINI, PLATE_FULL = (65, 690), (60, 880)`((왼쪽 x, 너비). 작은 지도가 있을 때 x 65~755 — 지도 판의 왼쪽 끝은 990 - 지도 폭 - 20(`rtc:219`)이고 게임에서 본 지도 폭 200에서는 770이다(`rtc:225`의 주석 `약 770부터`). 지도 폭은 실행 때 값(`g_battle_map_width`)이라 빌드 때는 이 값으로 정하고 게임 확인에서 닿지 않는지 본다. 없을 때 x 60~940 — 기본 키의 `h3`는 x 120~880, 키 하나가 긴 이름이면 87~913 `width4.py`).
  2. `cam_screen` 안에 `settings_screen`과 같은 도우미(`rtc:1096-1097`): `def place(x, y, ov='reg20'): return [f'position_set_x 1 {x}', f'position_set_y 1 {y}', f'overlay_set_position {ov} 1']`, 그리고 `def top_plate(y, h): return ['try_begin', 'eq rtc_mini 1', *U.plate(mesh, place, PLATE_MINI[0], y, PLATE_MINI[1], h, HINT_PLATE), ELSE, *U.plate(mesh, place, PLATE_FULL[0], y, PLATE_FULL[1], h, HINT_PLATE), 'end_try']`(어느 갈래든 오버레이는 하나만 생긴다).
  3. `load`에서 `*line('h3', …)`(`rtc:986`) **바로 앞**에 `*top_plate(710, 28)`(y 710~738). 이 자리는 `rtc_minimap 0`과 `set_fixed_point_multiplier 1000`(`rtc:980`) 뒤다.
  4. 배치 중 갈래(`rtc:992`)에서 `create_text_overlay rtc_dtx …` **바로 앞**에 `*top_plate(683, 27)`(y 683~710). `dep_end`의 화면 정리 줄(`rtc:887`, `overlay_set_display rtc_dtx 0` 뒤)에 `store_sub :l9 rtc_dtx 1`, `overlay_set_display :l9 0`(판은 `rtc_dtx` 바로 앞에 만든 오버레이다. 그 자리에 '판과 `rtc_dtx` 사이에 다른 오버레이를 만들지 않는다'는 주석을 단다. 전역 변수를 쓰지 않으려는 것).
  5. 판은 글자보다 먼저 만든다(`oso_ui.py:9`의 규칙). 아래쪽 세 줄(`h1`·둘째 줄·`rtc_hint`)에는 두지 않는다(판정 범위가 위 두 줄이고 아래는 땅이 배경이다. `V002`의 `rtc_hint - 1` 규칙도 그대로 지켜진다).
- 미치는 곳: `rtc:961-994`, `rtc:887`, `rtc:223-225` 옆. 표식 구역 위 끝 `MK_Y1` 700(`rtc:186`)과 배치 판(y 683~710)이 17만큼 겹치므로 배치 중에는 그 띠에 든 이름표가 판 위에 그려진다(이름표가 판보다 뒤에 만들어져 가려지지 않는다). 화면 이벤트는 오버레이를 이름 붙은 전역 변수와 `rtc_bt0 + i`로만 견준다(`rtc:1083-1084`)라 번호가 밀려도 그대로다. 시험: 대형 버튼·화살표는 `rtc_bt0 + i`·`rtc_aw0 + i`로, 힌트는 종류로 찾으므로(`t:1444`, 글자 오버레이만 센다) 그대로 참. 같은 파일: `V002`(같은 `load`·`dep_end`. `:l9`를 차례로 다시 쓴다), `RTC-T01`(글자 오버레이만 본다).
- 통과 조건: 새 단정 셋. 판을 찾는 식: `pl = lambda m: [o for o in m.ovl.values() if o['kind'] == 'create_mesh_overlay' and o.get('overlay_set_alpha') == 0x80 and o.get('overlay_set_color') == 0]`. ㉠ `작은 지도가 있으면 위 바탕판 둘이 지도 왼쪽`(함수 `dec07_tests`, `t:987`의 `vm2` — `rtc_mini` 1·`rtc_dep` 2로 연 화면): `sorted(o['pos'] for o in pl(vm2)) == [(65, 683), (65, 710)]`이고 크기가 `(690 * 50, 27 * 50)`·`(690 * 50, 28 * 50)`, 65 + 690 <= 770. ㉡ `작은 지도가 없으면 위 바탕판 둘이 가운데`(같은 함수 `t:994`의 `vm4` — `rtc_mini` 0·`rtc_dep` 2): 자리 `[(60, 683), (60, 710)]`, 너비 `880 * 50`. ㉢ `배치 안내 줄 바탕판은 전투 시작과 함께 숨는다`(함수 `dep_tests`의 `begin()` `t:1107-1118`): `vm.ovl[vm.g['rtc_dtx'] - 1]`의 종류가 메시이고, `begin`이 `display`를 1로 두는 줄(`t:1112`)에 이 판도 넣고 돌려주는 식(`t:1117-1118`)에 `vm.ovl[vm.g['rtc_dtx'] - 1]['display'] == 0`을 더한다. 배치가 아닐 때는 판이 하나뿐이라는 것은 0절의 새 장면에 `v.exec(cam[-60.0])` 뒤 `len(pl(v)) == 1`로 본다. 고치기 전 거짓(판이 없어 ㉠·㉡의 목록이 빈다). 고친 뒤 참.
- 게임 확인: RTC-G38(새벽·낮의 밝은 하늘에서 캡처: 위 두 줄이 띠 위에서 읽힘), RTC-G23(작은 지도 끔: 띠가 가운데), 작은 지도 켬(띠가 지도에 닿지 않음), 배치 끝(둘째 띠 사라짐). 띠가 전장을 지나치게 가리면 불투명도 상수만 낮춘다.
- 세이브·번호: 새 레코드 없음(화면 안 오버레이만).

### V006 (중/중) 자유 카메라 동안 남는 병사 이름 상자를 끈다
- 묶음: 화면
- 원장·시나리오: RTC-L14 / RTC-G01, RTC-G20
- 지금: 켜는 `load`(`rtc:966-980`)는 몸을 숨기고 카메라를 바꾸지만 엔진의 대상 이름 상자를 끄는 연산이 없다. 켜기 직전에 겨누던 병사의 이름 상자가 화면 가운데에 남아 카메라를 움직여도 사라지지 않는다.
- 증거: 캡처 `build\final2\shots\G2\RTC-G01_T1_freecam_leftover_troop_label.png`(`불사조 기사` 상자 x 838~1075·y 658~713). `G2_obs.md` 114행, 552행, 568행, 602행. `P18 화면 load·run과 rtc_cam_off에 show_object_details_overlay: False`.
- 바라는 동작: F10으로 전장 지휘를 켜면 화면 가운데의 병사 이름 상자가 사라지고, 끄면 평소처럼 겨눈 대상의 이름 상자가 다시 나온다. 켠 채 전투가 끝나도 다음 장면에서 이름 상자가 나온다.
- 방법: 엔진 연산 `show_object_details_overlay <0·1>`(`tools/wbmerge/third_party/wreck/header_operations.py:433`)을 쓴다. ① `load`의 처음 켜는 갈래(`rtc:967-974`, `assign rtc_cam 1` 다음)에 `show_object_details_overlay 0`. ② `cam_off`의 맨 끝(바깥 `end_try`와 `set_fixed_point_multiplier 100` 뒤, 두 갈래 공통)에 `show_object_details_overlay 1`. ③ 시작 트리거 `TRIGGERS[0]`의 결과 끝에도 `show_object_details_overlay 1`(켠 채 전투가 끝나면 `cam_off`가 돌지 않는다 — 다음 전투에서 되돌린다). 시험 해석기: `VM.reset()`에 `self.details = 1`, `VM.op`에 `elif n == 'show_object_details_overlay': self.details = v(0)`.
- 미치는 곳: `rtc:967-974`, `cam_off`, `rtc:1137-1143`, `t:87-110`, `VM.op`. 이 연산은 저장소의 어느 생성기·시험도 쓴 적이 없다(`grep -rn show_object_details tools --include=*.py`가 `third_party`의 정의뿐). 원본 명령 지도를 열었다 닫을 때의 이어 가기(`TRIGGERS[2]` `rtc:1146`)는 `load`의 처음 켜는 갈래를 다시 타지 않으므로 그대로다. `scope()`의 템플릿 비교(`t:1344-1347`)는 `R.TRIGGERS`에서 읽으므로 ③으로 깨지지 않는다. 같은 파일: `RTC-C01`·`V002`(`cam_off`, 먼저).
- 통과 조건: 새 단정 `켜면 대상 이름 상자를 끄고 끄면 되돌린다`(함수 `run_vm`의 끝. 0절의 새 장면 `v`): `v.details = 0; v.exec(trig[0][1])` 뒤 `v.details == 1`, `v.exec(cam[-60.0])` 뒤 `v.details == 0`, `v.exec(v.scripts['rtc_cam_off'])` 뒤 `v.details == 1`, 다시 `v.g['rtc_cam'] = 0; v.exec(cam[-60.0])`으로 켜고 `v.alive = False; v.fallen = True`로 둔 뒤 끄면 `v.details == 1`. 고치기 전 거짓(해석기 쪽 두 줄을 먼저 넣으면 켠 뒤에도 1이라 `FAIL`). 고친 뒤 참.
- 게임 확인: RTC-G01(아군 병사를 겨눈 채 F10: 가운데 이름 상자가 없음, F10을 끄고 병사를 겨누면 다시 나옴), RTC-G20(켠 채 전투를 끝낸 뒤 마을 장면에서 사람을 겨누면 이름 상자가 나옴). 이 연산이 그 상자를 지우는지, 전투가 끝난 뒤에도 꺼진 채 남는지는 게임에서만 알 수 있다. 상자가 지워지지 않거나 다음 장면에서 이름 상자가 나오지 않으면 이 항목은 실패로 보고한다(다른 길을 즉흥으로 넣지 않는다).
- 세이브·번호: 새 레코드 없음.

### V012 (중/중) 조작 설정의 이름 없는 20번째 줄을 없앤다
- 묶음: 화면
- 원장·시나리오: RTC-L12, RTC-L13 / RTC-G15 (화면 RTC-S23)
- 지금: `CUSTOM`은 19개(`rtc:139-153`)인데 `CUSTOM_MAX = 20`(`rtc:157`)이라 `controls_ini()`(`rtc:1184-1192`)가 `Custom20`까지 쓰고 20번은 `-1`로 둔다. 이름 줄 `ui_lines()`(`rtc:1195-1197`)는 19줄뿐이라 조작 설정 화면에 이름 없는 줄 하나가 `키가 지정되지 않음`(붉은 글자)으로 나온다. `build()`는 입력에 있던 `module_controls_template.ini`가 지금 생성기로 만든 세 판(키 19·18·12개, 모두 20칸)과 바이트까지 같을 때만 받는다(`rtc:1326-1329`. 지시서 1의 `BLD-C09`가 이 자리의 주석과 멈춤 문구를 먼저 고친다 — 받아들이는 동작과 `OLD_KEYS`는 그대로 둔다).
- 증거: 캡처 `build\final2\shots\G2\X_T1_controls_unnamed_20th_row`, `G2_obs.md` 165~166행(14:23). `P10 Custom20 줄: ['Custom19[0]=28', 'Custom20[0]=-1']`.
- 바라는 동작: 조작 설정 화면의 `전장 지휘: …` 줄이 19개에서 끝나고 그 아래 이름 없는 줄이 없다. 지금 설치본(20칸 파일)을 입력으로 주어도 19단계가 멈추지 않는다.
- 방법: 한 길로 정했다 — 쓰지 않는 칸을 파일에서 뺀다(까닭: 이름을 지어 남기면 `키가 지정되지 않음` 줄이 그대로 남는다).
  1. `rtc:157`을 `CUSTOM_MAX = len(CUSTOM)`으로 하고 주석을 `module_controls_template.ini에 적는 칸 수(쓰는 만큼만. 2026-12-11까지는 20칸이었다 = OLD_SLOTS)`로. 그 아래 `OLD_SLOTS = 20`.
  2. `controls_ini(custom=None, slots=None)`: `slots`가 `None`이면 `CUSTOM_MAX`, 반복은 `range(1, slots + 1)`.
  3. 받아들이기 비교(`rtc:1328`)의 목록을 `[controls_ini(), *[controls_ini(CUSTOM[:n], OLD_SLOTS) for n in (len(CUSTOM), *OLD_KEYS)]]`(각각 지금처럼 `.replace(LF, CRLF).encode('ascii')`)로: 지금 판(19개·19칸)과 옛 20칸 판 셋(19·18·12개). `BLD-C09`가 고쳐 둔 멈춤 문구의 괄호 안(`키 N개, 옛 12·18개`)을 `키 N개, 20칸이던 옛 판의 19·18·12개`로 맞춘다.
- 미치는 곳: `rtc:157`, `rtc:1184-1192`, `rtc:1326-1329`. 시험: `t:1351`의 `for i in range(20)`을 `range(len(R.CUSTOM))`로(그 줄의 주석도), `t:1357`의 `len(R.CUSTOM) <= R.CUSTOM_MAX`를 `len(R.CUSTOM) == R.CUSTOM_MAX`로, `refusals`의 옛 판 만들기(`t:1688`)의 `R.controls_ini(old)`를 `R.controls_ini(old, R.OLD_SLOTS)`로 고치고 그 반복(`t:1686`)을 `for nk in (12, 18, 19)`로 늘린다(19 = 지금 설치본의 꼴. `V019`가 같은 반복의 `ui.csv` 쪽을 고친다). 구현 기록의 `Custom1`~`20`(`docs/rtc/RTC_02_IMPLEMENTATION.md:82`)은 3절 `RTC-D01`이 그 줄 끝에 지금 값을 덧붙인다. 같은 파일: `V019`(같은 `CUSTOM` 표와 받아들이기 — 이 항목 → `V019` 순서).
- 통과 조건: 고친 단정 `module_controls_template.ini: 전장 지휘 키 19개 기본값…`(`t:1355-1356`, 19칸 기대)이 고치기 전에는 `FAIL`(지금 출력은 20칸)이고 고친 뒤 통과. 새 단정 `조작 설정 칸은 쓰는 만큼만`(`t:1357` 옆): `b'Custom20' not in raw and R.CUSTOM_MAX == len(R.CUSTOM) == 19`. `refusals`의 `이전 판(키 19개)의 설치 파일이 입력에 있어도 … 똑같이 다시 만든다`(20칸·19개 파일을 입력에 둔 경우)가 고친 뒤 통과.
- 게임 확인: RTC-G15(조작 설정: 전장 지휘의 마지막 줄 아래에 빈 이름 줄이 없음. 바꿔 둔 키는 그대로). 엔진이 파일에 없는 20번 칸을 여전히 그리면 이 항목은 실패로 보고한다(그때의 다른 길 — 20번에 이름을 주는 것 — 은 컨트롤러가 정한다).
- 세이브·번호: 세이브와 무관(조작 설정 파일). 설치본의 `module_controls_template.ini`가 바뀐다.

### V019 (하) 조작 설정의 긴 이름을 줄인다 (합침: R2-WA11)
- 묶음: 화면
- 원장·시나리오: RTC-L12, RTC-L13 / RTC-G15 (화면 RTC-S23)
- 지금: `CUSTOM`의 이름 가운데 `전장 지휘: 수동 일제 사격 켜고 끄기`(`rtc:150`), `전장 지휘: 자동 일제 사격 켜고 끄기`(`rtc:151`), `전장 지휘: 배치 끝내고 전투 시작`(`rtc:152`)은 길어 조작 설정 화면에서 엔진이 글자를 줄여 그린다. `전장 지휘: 처음 이동 속도`(`rtc:149`)는 같은 동작을 설정 화면 안내(`k9`의 `처음 속도` `rtc:299`)·전투 힌트(`h3`의 `처음`)와 다르게 부른다. `켜기와 끄기`(1번)와 `켜고 끄기`(16·18번)가 섞여 있다. `ui_src()`(`rtc:1204-1216`)는 입력 `ui.csv`의 끝 줄이 **지금 `CUSTOM` 이름으로 만든** 19·18·12줄일 때만 떼어 내고, 아니면 `ui_custom_key_가 이미 있다`로 멈춘다. 앞 12개의 이름은 처음부터 바뀐 적이 없다.
- 증거: 캡처 `build\final2\shots\G2\RTC-S23_T1_keys_before_a.png`, `G2_obs.md` 166행(긴 이름 세 줄은 글자가 작게 줄어 표시됨. 나머지 16줄은 그대로). 판정 `G2_FINDINGS.md`의 V019, `verdict_A.md`의 WA11.
- 바라는 동작: 조작 설정의 전장 지휘 19줄이 같은 글자 크기로 보인다. 바꿀 이름 넷: 15번 `전장 지휘: 처음 속도`, 16번 `전장 지휘: 수동 일제 사격`, 18번 `전장 지휘: 자동 일제 사격`, 19번 `전장 지휘: 전투 시작`(배치 화면의 버튼 글 `전투 시작`과 같다. 배치 중에만 듣는다는 것은 설정 화면 안내 `V017`의 `배치 중 전투 시작`이 알린다. 17번 `일제 사격 발사`는 그대로). 지금 설치본의 `ui.csv`(옛 이름 19줄)나 그 앞 판(18·12줄)을 입력으로 주어도 19단계가 멈추지 않는다.
- 방법:
  1. `rtc:149-152`의 이름 글만 위 넷으로 바꾼다(키·차례·개수 그대로). 줄어들지 않던 이름 가운데 가장 넓은 것은 `전장 지휘: 이동 속도 올리기`다. `width()` 어림(한글 18·빈칸 8·나머지 9)으로 줄지 않던 이름의 최대가 239, 줄어든 셋이 309·309·283이고 새 이름 넷은 177·221·221·177이다(`width5.py`). `전장 지휘: 배치 뒤 전투 시작`은 247로 239와 283 사이라 줄어들지 알 수 없어 쓰지 않는다.
  2. `OLD_KEYS`(`rtc:1201`) 옆에 고정 표 `OLD_NAMES`(2026-12-12까지 설치한 19개 이름. `전장 지휘: ` 뒤만 적으면 차례로 `켜기와 끄기`, `앞으로`, `뒤로`, `왼쪽으로`, `오른쪽으로`, `왼쪽으로 돌기`, `오른쪽으로 돌기`, `높이 올리기`, `높이 내리기`, `빠르게`, `돌격`, `그 자리에 정지`, `이동 속도 올리기`, `이동 속도 내리기`, `처음 이동 속도`, `수동 일제 사격 켜고 끄기`, `일제 사격 발사`, `자동 일제 사격 켜고 끄기`, `배치 끝내고 전투 시작` — 표에는 `전장 지휘: `를 붙인 온전한 글로 적는다)와 `def old_ui_lines(n): return [f'ui_custom_key_{i + 1}|{t}' for i, t in enumerate(OLD_NAMES[:n])]`.
  3. `ui_src()`의 반복(`rtc:1210-1214`)이 견주는 끝 줄 묶음을 이 차례로: `ui_lines()`(지금 이름 19줄), `old_ui_lines(len(OLD_NAMES))`(옛 이름 19줄), `*[old_ui_lines(n) for n in OLD_KEYS]`(옛 이름 18·12줄). 지금 코드의 `ui_lines(CUSTOM[:n])`(지금 이름으로 만든 18·12줄)은 설치된 적이 없는 꼴이 되므로 뺀다(12줄은 옛 이름과 글자가 같다).
- 미치는 곳: `rtc:139-153`, `rtc:1195-1217`. 시험: `t:1358-1363`(`ui.csv` 끝 줄 단정)는 `CUSTOM`에서 읽으므로 그대로 참. `refusals`의 옛 판 만들기(`t:1686-1696`)는 지금 `R.ui_lines(old)`(생성기의 **지금** 이름)로 입력을 만든다 — 시험 안에 고정 표 `OLD19`(위 19개 글 그대로, 생성기에서 가져오지 않는다)를 두고 `ui.csv` 입력 줄을 `[f'ui_custom_key_{i + 1}|{t}' for i, t in enumerate(OLD19[:nk])]`로 만든다(`V012`가 늘린 `nk in (12, 18, 19)` 세 경우 모두). 그 단정(`t:1696`)의 `R.OLD_KEYS == (12, 18)`에 `and R.OLD_NAMES == OLD19`를 더한다. 옛 이름을 적은 구현 기록 줄(`docs/rtc/RTC_02_IMPLEMENTATION.md:106`)은 3절 `RTC-D01`이 그 줄 끝에 지금 이름을 덧붙인다. 전투 화면 힌트(`h3`의 `수동 일제 사격`·`발사`·`자동`)·버튼 글과 용어가 같아진다(R11). 같은 파일: `V012`(먼저). `BLD-C09`가 건드리지 말라고 적은 `rtc:1205-1216`을 이 항목이 고친다(받는 꼴을 늘릴 뿐 지금 받던 12줄·지금 이름 19줄은 그대로 받는다).
- 통과 조건: 고친 `refusals` 반복의 세 단정 `이전 판(키 12·18·19개)의 설치 파일이 입력에 있어도 … 똑같이 다시 만든다` — 이름을 바꾸기만 하고 `ui_src`를 고치지 않으면 18·19개 경우가 `PortError`(`ui_custom_key_가 이미 있다`)로 `FAIL`이고, 고친 뒤 통과. 새 단정 `조작 설정 이름은 줄어들지 않던 가장 긴 이름보다 넓지 않다`(`t:1357` 옆): `max(width(c[1]) for c in R.CUSTOM) <= width('전장 지휘: 이동 속도 올리기')`이고 `not any('켜고 끄기' in c[1] for c in R.CUSTOM)`(`width`는 `test_dfes.py:1483-1485`의 식을 이 파일에 옮겨 둔다 — `RTC-T06`이 같은 함수를 쓴다. 먼저 넣는 쪽이 둔다). 고치기 전 거짓(지금 가장 넓은 이름은 `수동 일제 사격 켜고 끄기`). 고친 뒤 참.
- 게임 확인: RTC-G15(19줄의 글자 크기가 같음. 캡처를 `RTC-S23_T1_keys_before_a.png`와 견줌).
- 세이브·번호: 세이브와 무관(언어 파일의 같은 19줄, 내용만).

### R2-WA13 (하) 전투 힌트의 `회전`을 `돌기`로
- 묶음: 화면
- 원장·시나리오: RTC-L04, RTC-L41 / RTC-G01 (화면 RTC-S01)
- 지금: 첫째 힌트 줄 `h1`(`rtc:314`)은 `{s45} {s46} 회전`이라 쓰고, 조작 설정 이름(`왼쪽으로 돌기`·`오른쪽으로 돌기` `rtc:143`)과 설정 화면 안내 `k3`(`좌우로 돌기` `rtc:291`)은 `돌기`라 쓴다(R11).
- 증거: `rtc:314`와 `rtc:143`·`rtc:291`을 나란히 읽음. 판정 `verdict_A.md`의 WA13.
- 바라는 동작: 전투 화면 아래 첫 힌트 줄이 `… ← → 돌기 …`로 나온다.
- 방법: `h1`의 `회전` 두 글자를 `돌기`로(같은 폭).
- 미치는 곳: `rtc:314`뿐. 힌트 글 단정(`t:1440-1442`)은 `R.TEXTS`에서 읽으므로 그대로 참.
- 통과 조건: 새 단정 `첫 힌트 줄은 돌기라 쓴다`(`t:1442` 옆): `'돌기' in dict(R.TEXTS)['h1'] and '회전' not in dict(R.TEXTS)['h1']`. 고치기 전 거짓. 고친 뒤 참.
- 게임 확인: RTC-G01(첫 힌트 줄 캡처).
- 세이브·번호: 새 레코드 없음(문구 내용만).

### V016 (중/하) 설정 화면 하단 바: `완료`를 오른쪽으로, 붉은 `기본값` 버튼을 왼쪽에 더하고 확인 창을 거친다 (합침: U19-라)
- 묶음: 화면
- 원장·시나리오: RTC-L34, RTC-L26 / RTC-G12 (화면 RTC-S15)
- 지금: 전장 지휘 설정 화면(`settings_screen` `rtc:1094-1119`)의 하단 바에는 `완료` 하나가 가운데 (500, 24)에 있다(`rtc:1113`). 규칙 R21은 되돌리는 버튼이 왼쪽, `완료`가 맨 오른쪽이다. 되돌리는 버튼은 없다(이벤트 `rtc:1115-1118`에 갈래 없음). Esc로 닫히지만(`rtc:1114`) 안내 글이 없다. 외교 설정은 160·(500, 34)·840에 둔다(`tools/wbmerge/dpl_ui.py:268`).
- 증거: 캡처 `build\final2\shots\G2\RTC-S15_T1_distance_1000_warning`·`RTC-S15_T1_long_keys_1000m.png`(`완료` x 830~1090 가운데). 판정 `G2_FINDINGS.md`의 V016, `verdict_A.md`의 WA18, 사용자 결정 U19-라.
- 바라는 동작: 설정 화면 아래 띠 왼쪽에 붉은 글자 `기본값`(R10), 가운데에 흐린 글 `Esc: 닫기`, 오른쪽에 `완료`가 있다. `기본값`을 누르면 원본 예/아니오 팝업 모양의 확인 창(R8: 양피지 판에 물음 두 줄과 긴 버튼 `확인`·`취소`)이 뜨고, `확인`을 눌러야 `전장 지휘 사용` 켬·`화면 표식` 켬·배치 거리 50으로 돌아간다. `취소`와 Esc는 아무것도 바꾸지 않고 설정 화면으로 돌아온다. 확인 창이 떠 있는 동안 뒤의 체크 상자·숫자 칸·하단 버튼은 보이지 않는다(R20·R21). 병사 AI 설정의 `기본값`(SAI 단위 `V015`)과 같은 꼴·같은 값이다 — 이 항목이 지시서 2에서 먼저 적용되므로 그 결과에 기대지 않고 값을 여기에 직접 적었다.
- 방법:
  1. 변수·문구: `VARS` 끝에 `'rtc_ui_reset'`(2998번, 0절). `TEXTS` 끝에 `reset` = `기본값`, `esc` = `Esc: 닫기`, `ask` = `f'전장 지휘 설정을 기본값으로 되돌립니다.^전장 지휘 사용 켬, 화면 표식 켬, 배치 거리 {DEP_R // 100} m'`(`^`는 줄바꿈. 외교 팝업 글 `dpl_ui.py:34`와 같은 쓰기), `ok` = `확인`, `cancel` = `취소`. 외교의 같은 글(`qstr_dpl_ok` 등)은 20단계 것이라 19단계에서는 쓸 수 없다.
  2. 확인 상태를 담는 곳: `rtc_fl`의 **비트 8**(0절). 새 전역 변수를 더 쓰지 않는다 — 남은 칸이 1이고, `rtc_fl`은 시작 트리거가 0으로 비우며 전투 중에는 비트 1·2·4만 쓰고, 설정 화면은 모드 옵션(전투 밖)에서만 열리므로 겹치지 않는다. 이 화면은 비트 8만 세우고 지운다(0절의 세 꼴).
  3. `build()`의 입력 검사: 화면을 조립하기 전(`mesh` 사전을 만든 `rtc:1425` 다음)에 `mesh_oso_popup`·`mesh_oso_button`·`mesh_oso_button_down`이 `mesh`에 없으면 `PortError(f'원본 메시 없음: {이름}')`(19단계 입력 `build\er2\base18\meshes.txt:890-892`에 있다).
  4. `load`(`rtc:1101-1113`): 틀을 `U.frame(mesh, place, 'command', foot=True)`로 만들고(하단 바 띠의 오버레이 번호가 `U.FOOT_L` = `:l89`에 남는다 `oso_ui.py:71-73`) 제목 글 다음에 `store_and :l88 rtc_fl 8`, 그리고 둘로 가른다.
     - `try_begin`, `eq :l88 0`(평소): 지금의 본문 전부(카드 둘부터 `warn` 줄까지 `rtc:1103-1112`) 그대로, 이어서 하단 바 — `create_game_button_overlay rtc_ui_reset {Q["reset"]}`, `*place(160, 24, 'rtc_ui_reset')`, `*U.color(U.RED, 'rtc_ui_reset')`(`oso_ui.py:16` `RED = 0xAA2200`), `*text('esc', 500, 34, TF_CENTER, sz=800, c=U.MUTED)`, `create_game_button_overlay rtc_ui_done {Q["done"]}`, `*place(840, 24, 'rtc_ui_done')`(`rtc:1113`의 500을 840으로).
     - `ELSE`(확인 상태): 본문과 하단 버튼을 만들지 않는다. `overlay_set_alpha {U.FOOT_L} 0`(하단 띠 숨김), 팝업 판 `create_mesh_overlay reg20 {mesh["mesh_oso_popup"]}`, `position_set_x 1 {720 * 1000 // 693}`, `position_set_y 1 {400 * 1000 // 436}`, `overlay_set_size reg20 1`, `*place(140, 165)`(`U.POPUP` = (140, 165, 720, 400) `oso_const.py:222`), 물음 글 `*text('ask', 500, U.POPUP_TEXT_Y, TF_CENTER, sz=900)`(y 430), 긴 버튼 `*U.image_button(mesh, place, 500 - 460 // 2, U.POPUP_OK_Y, 460, 46)`, `assign rtc_ui_reset reg20`, `*text('ok', 500, U.POPUP_OK_Y + 46 // 2 - 13, TF_CENTER, sz=900)`, `*U.image_button(mesh, place, 500 - 460 // 2, U.POPUP_CANCEL_Y, 460, 46)`, `assign rtc_ui_done reg20`, `*text('cancel', 500, U.POPUP_CANCEL_Y + 46 // 2 - 13, TF_CENTER, sz=900)`(`POPUP_OK_Y`·`POPUP_CANCEL_Y` = 262·202 `oso_const.py:223`. 배치는 `dpl_ui.py:92-98`의 `popup`과 같다). 확인 버튼의 번호를 `rtc_ui_reset`에, 취소 버튼의 번호를 `rtc_ui_done`에 담는다(확인 상태에는 하단 버튼이 없으므로 두 변수를 다시 쓴다). `end_try`.
  5. 이벤트(`rtc:1115-1118`): `store_trigger_param` 두 줄 다음에 `store_and :l2 rtc_fl 8`, 그리고 바깥 `try_begin`의 **맨 앞 갈래**로 `gt :l2 0`(확인 상태)을 둔다. 그 안: `try_begin`, `eq :l0 rtc_ui_reset`, `call_script rtc_cfg_save 1 1 {DEP_R // 100}`, `val_or rtc_fl 8`, `val_sub rtc_fl 8`, `start_presentation {SET}`, `ELSE`, `eq :l0 rtc_ui_done`, `val_or rtc_fl 8`, `val_sub rtc_fl 8`, `start_presentation {SET}`, `end_try`(확인 상태에서는 다른 번호의 이벤트를 다루지 않는다 — 체크 상자 변수에 지난 화면의 번호가 남아 있다). 그 뒤 `ELSE`로 지금의 세 갈래(`rtc_ui_cb`·`rtc_ui_cb2`·`rtc_ui_dr`)를 잇고, `ELSE`, `eq :l0 rtc_ui_reset`, `val_or rtc_fl 8`, `start_presentation {SET}`(값은 바꾸지 않는다), `ELSE`, `eq :l0 rtc_ui_done`, `start_presentation {MODOPT}`(지금 갈래), `end_try`.
  6. Esc(`run` `rtc:1114`): `'try_begin', 'key_clicked 1', 'store_and :l0 rtc_fl 8', 'try_begin', 'gt :l0 0', 'val_or rtc_fl 8', 'val_sub rtc_fl 8', f'start_presentation {SET}', ELSE, f'start_presentation {MODOPT}', 'end_try', 'end_try'`.
  7. 모드 옵션의 `전장 지휘` 버튼 갈고리(`rtc:1447`): `iff('eq :l0 rtc_ui_open', 'val_or rtc_fl 8', 'val_sub rtc_fl 8', f'start_presentation {SET}')`(열 때는 늘 평소 상태. 지역 변수를 쓰지 않아 원본 이벤트 블록의 값을 건드리지 않는다).
  8. 시험 해석기: 오버레이 만들기 갈래의 종류 목록(`t:444`)에 `'create_image_button_overlay'`를 더한다(글 칸에는 메시 번호가 남는다).
- 미치는 곳: `rtc:1094-1119`, `rtc:1425` 다음, `rtc:1447`, `VARS` 끝, `TEXTS` 끝, `t:444`. 함께 고칠 단정: 모드 옵션 버튼 단정(`t:1643`)의 `vm.block(mo[-62.0][2:6], 0, 4, loc, [])`을 `mo[-62.0][2:8]`·`6`으로(갈고리가 4줄에서 6줄이 된다). `완료: 모드 옵션으로`·`Esc: 모드 옵션으로`(`t:1638-1639`)는 평소 상태라 그대로 참. `설정 화면 글자는 엔진 알림 구역 밖`(`t:1632`)도 그대로 참(새 글은 (500, 34)와 팝업 안). 설정 파일은 모든 세이브 공용(`rtcconfig.json`)이라는 것은 `on_note`가 이미 알린다. 병사 AI 설정의 같은 자리(`sai_patch.py:511-512`)는 SAI 단위가 `sai_patch.py`에서 고친다(이 항목은 `rtc_patch.py`만). 같은 파일: `V017`(같은 화면의 문구, 뒤).
- 통과 조건: 새 단정 일곱(함수 `run_vm`의 설정 화면 구간, `t:1639` 뒤. `K`·`D`는 그 구간의 것 `t:1633`. 화면을 다시 불러올 때는 `vm.ovl = {}; vm.nov = 0; vm.exec(st[-60.0])` — 해석기는 화면을 다시 열어도 지난 오버레이를 지우지 않는다). ㉠ `하단 바: 붉은 기본값 왼쪽, Esc 안내, 완료 오른쪽`: `vm.reset(); vm.files = {Q['cfg']: dict(zip(K, (1, 1, 300)))}; vm.exec(st[-60.0])` 뒤 `r = vm.ovl[vm.g['rtc_ui_reset']]`가 게임 버튼이고 `r['pos'] == (160, 24) and r.get('overlay_set_color') == 0xAA2200`, `vm.ovl[vm.g['rtc_ui_done']]['pos'] == (840, 24)`, 글이 `Esc: 닫기`인 글자 오버레이가 (500, 34)에 있다. ㉡ `기본값을 누르면 값은 그대로이고 확인 상태`: `vm.started = []; vm.tp = (vm.g['rtc_ui_reset'], 0); vm.exec(st[-62.0])` 뒤 `vm.files[Q['cfg']] == dict(zip(K, (1, 1, 300))) and vm.g['rtc_fl'] & 8 and vm.started == [R.SET]`. ㉢ `확인 상태: 체크 상자·숫자 칸·게임 버튼을 만들지 않고 하단 띠를 숨긴다`: 다시 불러온 뒤 종류가 `create_check_box_overlay`·`create_number_box_overlay`·`create_game_button_overlay`인 오버레이가 없고, `create_image_button_overlay` 둘이 `(270, 264)`·`(270, 204)`에 있고(`image_button`은 y에 2를 더해 놓는다 `oso_ui.py:146`), 자리가 `(36, 14)`인 메시 오버레이(하단 띠 `U.FOOT`)의 `overlay_set_alpha`가 0이고, `확인`·`취소` 글과 (500, 430)의 물음 글이 있다. ㉣ `취소 → 값 그대로, 평소 상태`: `vm.started = []; vm.tp = (vm.g['rtc_ui_done'], 0); vm.exec(st[-62.0])` 뒤 설정 파일이 그대로이고 `vm.g['rtc_fl'] & 8 == 0 and vm.started == [R.SET]`. ㉤ `확인 → 세 설정이 기본값, 평소 상태`: 다시 불러와 `rtc_ui_reset` 이벤트(확인 상태로) → 다시 불러와 `rtc_ui_reset` 이벤트(이번에는 확인 버튼) 뒤 `vm.files[Q['cfg']] == dict(zip(K, (0, 0, D))) and vm.g['rtc_fl'] & 8 == 0 and vm.started[-1] == R.SET`. ㉥ `확인 상태의 Esc → 평소 상태`: `vm.g['rtc_fl'] = 9; vm.started = []; vm.clicked = {1}; vm.exec(st[-61.0])` 뒤 `vm.g['rtc_fl'] == 1 and vm.started == [R.SET]`. ㉦ `모드 옵션에서 열면 평소 상태`(`t:1642-1643`의 자리): `vm.g['rtc_fl'] = 9`를 더해 두고 고친 `vm.block(mo[-62.0][2:8], 0, 6, loc, [])` 뒤 `vm.started == [R.SET] and vm.g['rtc_fl'] == 1`. 고치기 전 거짓(`rtc_ui_reset`이 없어 ㉠부터 `KeyError` — 변수와 문구를 먼저 더하면 `FAIL`). 고친 뒤 참.
- 게임 확인: RTC-G12(설정 화면 캡처: 하단 띠 왼쪽 붉은 `기본값`, 가운데 `Esc: 닫기`, 오른쪽 `완료`. 배치 거리를 300으로 바꾸고 체크 둘을 푼 뒤 `기본값` → 양피지 판에 물음 두 줄과 `확인`·`취소` 긴 버튼, 뒤에 체크 상자·숫자 칸·하단 띠가 비치지 않음 → `취소`: 값 그대로 → 다시 `기본값` → `확인`: 체크 둘 켜짐·50. Esc로도 창이 닫힘). 시험 세이브가 아닌 공용 설정 파일이 바뀌므로 확인 뒤 원래 값으로 돌려놓는다.
- 세이브·번호: 전역 변수 `rtc_ui_reset`(2998, 0절), `rtc_fl`의 비트 8, 문구 5개를 `TEXTS` 끝에. 옛 세이브의 0은 화면을 열 때 덮인다. 이 항목 뒤 19단계 변수의 남은 칸은 1(2999번)이다.

### V017 (하) 설정 화면의 글 셋을 고친다: 배치 거리 범위, 끄기 안내의 주어, 전투 시작 키 (합침: R2-WA12, V018)
- 묶음: 화면
- 원장·시나리오: RTC-L26, RTC-L34, RTC-L12 / RTC-G12, RTC-G34 (화면 RTC-S15)
- 지금: ㉮ `on3` = `배치 거리 (시작 자리에서, m)`(`rtc:352`)는 기본값과 범위(10~1000, `rtc:192`)를 알리지 않는다. ㉯ `on_note` = `끄면 전투에 아무것도 더하지 않습니다. …`(`rtc:308`)는 체크가 둘(`전장 지휘 사용`·`화면 표식`)인데 무엇을 끄는지 말하지 않는다. ㉰ 조작 안내 10줄(`KEY_LINES`·`KEY_LINES2`·`KEY_LINES3` `rtc:288-303`)에 배치를 끝내는 키(`go`, 기본 Enter)가 없다.
- 증거: 캡처 `build\final2\shots\G2\RTC-S15_T1_distance_1000_warning`, `RTC-S15_T1_long_keys_1000m.png`. 판정 `G2_FINDINGS.md`의 V017·V018, `verdict_A.md`의 WA12.
- 바라는 동작: ㉮ `배치 거리 (시작 자리에서, m, 기본 50, 10~1000)`(수치 문구 끝의 꼴 `기본 n, a~b`는 병사 AI 설정과 같다). ㉯ `전장 지휘 사용을 끄면 전투에 아무것도 더하지 않습니다. 이 설정은 모든 세이브에 함께 적용됩니다.` ㉰ 조작 안내의 돌격·정지 줄이 `V: 돌격,  B: 그 자리에 정지,  Enter: 배치 중 전투 시작`으로 나온다(키 글자는 지금 배정대로).
- 방법: ㉮ `on3`을 `f'배치 거리 (시작 자리에서, m, 기본 {DEP_R // 100}, {DEP_M_LO}~{DEP_M_HI})'`로(상수는 `rtc:191-192`). ㉯ `on_note`의 머리 `끄면`을 `전장 지휘 사용을 끄면`으로. ㉰ `k7`(`rtc:295`)을 `{s50}: 돌격,  {s51}: 그 자리에 정지,  {s58}: 배치 중 전투 시작`으로 한다. 판정이 적은 자리(`k10` 끝에 붙이기)는 쓰지 않는다 — 설정 화면 글의 폭은 2026-12-11 게임 측정(대역 경고 줄이 x 90~845)에 맞추면 어림 폭의 0.80배이고, 그 비로 `k10`에 붙인 글은 기본 키에서 오른쪽 끝 약 930, 키 하나의 이름이 13자면 약 982로 카드 오른쪽 끝(950)을 넘는다(R4. `width5.py`: 어림 폭 1048·1113, 오른쪽 끝 930·982). `k7`은 기본 키에서 431, 키 하나가 긴 이름이어도 496이다(`width4.py`). 줄을 새로 더하면 경고 줄이 카드 아래(y 180)로 밀린다(`KEY_DY` 주석 `rtc:1091`).
- 미치는 곳: `rtc:295`, `rtc:308`, `rtc:352`. 폭(`width4.py`, 오른쪽 끝): `on3` 새 글 416으로 숫자 칸(`CB2_X` 540) 앞, `on_note` 새 글 663. `on3`의 옛 글을 인용한 `docs/rtc/RTC_02_IMPLEMENTATION.md:108`은 구현 기록(그때의 문구)이라 고치지 않는다. 글꼴 검사 `font_ok`(`rtc:1352`)에 걸리는 글자 없음(`width4.py`의 `font True`). 병사 AI 설정의 범위 문구(`sai_patch.py:105-107`)는 SAI 단위가 직접 고친다(이 항목은 `rtc_patch.py`만). 같은 파일: `V016`(같은 화면, 먼저), `RTC-T06`(이 글들의 폭 단정, 뒤).
- 통과 조건: 새 단정 `설정 화면 글: 배치 거리 범위, 끄기의 주어, 전투 시작 키`(함수 `run_vm`의 설정 화면 구간): `T = dict(R.TEXTS)`로 `T['on3'].endswith(f'기본 {R.DEP_R // 100}, {R.DEP_M_LO}~{R.DEP_M_HI})') and T['on_note'].startswith('전장 지휘 사용을 끄면') and '{s%d}' % R.KREG['go'] in T['k7']`. 고치기 전 거짓. 고친 뒤 참.
- 게임 확인: RTC-G12·RTC-G34(설정 화면 캡처: 세 글이 카드 안에서 읽히고 숫자 칸과 겹치지 않음. 긴 키 이름을 배정했을 때 `k7`이 카드 안).
- 세이브·번호: 새 레코드 없음(문구 내용만).

### RTC-T06 (하) 힌트 줄과 설정 화면 글의 폭을 문구 길이로 단정한다
- 묶음: 화면 (시험만 고친다. 1절·2절이 바꾼 문구 — `h2d`(`V002`), `h1`(`R2-WA13`), `on3`·`on_note`·`k7`(`V017`), `esc`·`ask`(`V016`) — 가 다 들어간 뒤라야 단정할 수 있어 지시서 2의 맨 끝에 둔다)
- 원장·시나리오: RTC-L12, RTC-L30, RTC-L41 / RTC-G34, RTC-G38
- 지금: 폭 단정은 넷째 힌트 줄 하나를 '글자 800에서 폭 760'이라는 한 번의 게임 측정값 상수로 셈한 것뿐이다(`t:991-993`). 배치 안내 줄(글자 850), 아래 둘째 줄(가장 긴 줄), 긴 키 이름일 때, 설정 화면의 조작 안내 줄(카드 안)은 단정이 없다. 해석기는 키 이름을 `<go>` 같은 자리표로 채우므로(`t:1436-1448`의 힌트 단정이 그 글을 본다) 그 글로는 폭을 셀 수 없다.
- 증거: `t:991-993`(직접 읽음). 게임 측정 둘: 2026-12-07 `h3`(기본 키, 글자 800)의 폭 760(`t:991`의 주석), 2026-12-11 설정 화면 대역 경고 줄(글자 900)이 x 90~845(`G2_obs.md` 17행). 어림 폭(`test_dfes.py:1483-1485`의 식: 한글 18·빈칸 8·나머지 9, 글자 크기 비례)은 각각 824·942라 화면마다 비가 다르다(0.922, 0.801. `width4.py`).
- 바라는 동작: (보이는 것 없음) 문구를 늘려 줄이 화면·카드 밖으로 나가면 시험이 실패한다.
- 방법: `test_rtc.py`에 다음을 둔다(가져오지 않는다 — `test_dfes`를 불러오면 그 시험 입력을 요구한다).
  1. `def width(s, size=1000): return sum(18 if '가' <= c <= '힣' else 8 if c == ' ' else 9 for c in s) * size // 1000`(`V019`가 이미 두었으면 그것을 쓴다).
  2. 기본 키 이름 표(2026-12-11 게임의 조작 설정 화면에서 읽은 것 `G2_obs.md` 165행·396행. `R.CUSTOM` 차례): `KEY_NAMES = ['F10', 'W', 'S', 'A', 'D', 'Left Arrow', 'Right Arrow', 'Page Up', 'Page Down', 'Left Shift', 'V', 'B', 'Up Arrow', 'Down Arrow', 'Home', 'N', 'M', ',', 'Enter']`. `def shown(t, long=None)`: 글 `t`의 `{sN}`을 `KEY_NAMES[N - 40]`으로 바꾸되 `long == N - 40`이면 `'Right Arrow'`(11자)로, `{reg2}`는 `'1000'`으로 바꾼다. `def spans(t, size, k)`: (기본 키의 폭, 그 글에 든 키를 하나씩 `Right Arrow`로 바꿨을 때의 가장 큰 폭)을 `round(width(shown(…), size) * k)`로 돌려준다.
  3. 화면별 비(상수, 주석에 위 측정 둘을 적는다): `HINT_K = 760 / 824`(전투 화면의 외곽선 글자), `SET_K = 755 / 942`(설정 화면 글자. 대역 경고 줄의 글은 `RTC_DECOY`에 따라 다르므로 식이 아니라 상수로 둔다).
  4. 단정 `힌트 줄과 설정 글의 폭`(함수 `dec07_tests`, `t:996` 뒤. `T = dict(R.TEXTS)`): ① 아래 줄 `h1`·`h2`·`h2d`(가운데 500, 글자 800, `HINT_K`): 기본 키와 긴 키 하나 모두 x 20~980 안. ② 위 줄 `h3`: 작은 지도가 없을 때(가운데 500, 글자 800) 기본 키와 긴 키 하나 모두 20~980 안, 작은 지도가 있을 때(가운데 `R.H_MINI_X`, 글자 `R.H_MINI_SZ`)는 **기본 키만** 77~743 안(규칙 R16의 78~742에 반올림 1을 준 값. 어림 77.5~742.5). ③ 배치 안내 줄 `dep_txt`(글자 850, 배치 거리 1000): 가운데 500일 때 20~980 안, `R.H_MINI_X`일 때 77~743 안. ④ 설정 화면(`SET_K`, 왼쪽 끝 90): `k1`~`k10`(글자 900)의 오른쪽 끝이 기본 키와 긴 키 하나 모두 950 이하, `warn`(글자 900)·`on_note`(글자 850)의 오른쪽 끝이 950 이하, `on3`(글자 1000)의 오른쪽 끝이 `R.CB2_X`(540) 미만. ⑤ 확인 창의 물음 글 `ask`(글자 900, `SET_K`)의 가장 긴 줄(`^`로 나눈 것)이 판 너비 720에서 양쪽 40을 뺀 640 이하(어림 250·297).
- 미치는 곳: `t:991-996` 옆에 더한다(기존 단정은 둔다). 생성기는 고치지 않는다. 작은 지도가 있을 때 위 줄에 긴 키 이름이 오면 어림으로 x 48~772가 되어 지도(약 770부터)에 닿는다 — 지금도 그런 것이고 이 지시서의 어느 항목도 고치지 않는다(게임 확인 RTC-G34에서 본다. 단정에 넣으면 지금 코드로 실패하므로 넣지 않았다).
- 통과 조건: 고치기 전 거짓 — `grep -c "힌트 줄과 설정 글의 폭" tools/wbmerge/test_rtc.py`가 0. 고친 뒤 참 — 새 단정 통과(어림값: 아래 줄 최대 113~887, `h3` 87~913·77.5~742.5, `dep_txt` 112~708·202~798, `k1`~`k10` 오른쪽 끝 최대 775, `warn` 845, `on_note` 663, `on3` 416, `ask` 최대 297 — `width4.py`·`width5.py`). 단정이 살아 있는지는 작업 폴더에서 `k10` 글 끝에 한글 20자를 잠깐 붙여 돌리면 ④가 `FAIL`이고 되돌리면 통과하는 것으로 한 번 본다(그 변형은 커밋하지 않는다).
- 게임 확인: RTC-G34·RTC-G38(어림이므로 긴 키 이름일 때의 실제 폭은 캡처로 본다. 작은 지도를 켠 채 `처음 속도` 키를 `Right Arrow`로 바꿨을 때 위 줄이 지도에 닿는지도 본다).
- 세이브·번호: 해당 없음(시험만).

## 3. 문서

문서 항목은 1·2절을 다 고친 뒤에 한다(수치와 이름이 그 결과를 따른다). 두 가지로 나눠 고친다.

- **지금 상태를 말하는 문서**(`HANDOFF.md`, `docs/FEATURES.md`, `docs/TROUBLESHOOTING.md`, `tools/wbmerge/README.md`, `games/mount-blade-warband.md`): 사실이 틀리거나 빠진 **그 줄만** 고치고 새 절을 만들지 않는다.
- **구현 기록**(`docs/rtc/RTC_02_IMPLEMENTATION.md`): 원문을 지우거나 바꾸지 않는다. 그 줄의 끝(표의 줄이면 마지막 칸의 글 끝, 닫는 `|` 앞)에 ` (2차 검수 수정 <고친 날 YYYY-MM-DD>: <지금 값>)`을 **덧붙인다**. 아래에서 '덧붙인다'는 이 꼴을 말한다. 줄 수가 바뀌지 않으므로 아래 줄 번호는 `RTC-C03`이 4-2절 끝에 한 줄을 더하기 전까지 그대로다.
- 고치지 않는 것: `docs/final/`, `docs/final2/`, `docs/archive/`, `docs/review/`, `reports/`, 계획 문서 `docs/rtc/README.md`, `HANDOFF.md`의 날짜별 확인 기록 가운데 그때의 사실을 적은 줄(`:182` 등).
- 수정 세션은 게임 확인을 하지 않는다. 이 절의 어느 항목도 수정 뒤 게임 확인의 결과를 적지 않는다(코드로 달라진 것은 '해석기 시험만, 게임 확인 전'이라고 적는다).

### RTC-C03 (중, U5) 계획 I~III 전투에서 원본 트리거 24개가 돌지 않는 것을 알려진 동작으로 적는다
- 묶음: 문서
- 원장·시나리오: RTC-L23, RTC-L40 / RTC-G07
- 지금: 전투 직전 메뉴에서 계획 I~III를 고른 전투(계획만, 또는 `준비한 위치에 세운 뒤 배치하고 시작한다`)는 `trp_player` 슬롯 206이 고른 계획 번호로 남아, `troop_slot_eq trp_player 206 0`을 조건에 둔 들판 전투 원본 트리거 24개(적 전술, 쓰러지면 전체 돌격, PoP 대형 키)가 그 전투 끝까지 돌지 않는다. 조건은 18단계 입력에 이미 있던 것이고 19단계가 이 메뉴로 가는 길을 처음 이었다(`rtc:363-366`). 문서 어디에도 이 동작이 없다.
- 증거: `docs/final2/work/unit/RTC.md:25`(해독 `build\final2\g1b\scratch\RTC\d2_base18.txt:9`·`:113`~`:218`, 조건 24줄). `grep -c "슬롯 206" docs/FEATURES.md docs/rtc/RTC_02_IMPLEMENTATION.md docs/rtc/README.md`가 모두 0. 사용자 결정 U5(그대로 두고 문서에 적는다).
- 바라는 동작: 기능 문서와 구현 기록을 읽으면 '계획을 고른 전투에서는 적 전술·쓰러지면 돌격·PoP 대형 키가 돌지 않는다, 원본 Immersive 계획의 동작이고 그대로 두기로 했다'를 알 수 있다.
- 방법: ① `docs/rtc/RTC_02_IMPLEMENTATION.md`의 4-2절 목록(`:217-227`)의 **끝에 새 항목 한 줄**을 더한다: `- 2차 검수 수정 <고친 날>: 계획 I~III를 고른 전투(계획만, 또는 계획 뒤 배치)는 trp_player 슬롯 206이 계획 번호로 남아, 그 슬롯이 0일 때만 도는 들판 전투 원본 트리거 24개(적 전술, 쓰러지면 전체 돌격, PoP 대형 키)가 그 전투 동안 돌지 않는다. 원본 Immersive 계획의 조건이고 2026-12 사용자 결정으로 그대로 둔다.` ② `docs/FEATURES.md:256`의 `알려진 제한:` 문장들 끝(`확인 상태:` 앞)에 한 문장: `계획 I~III를 고른 전투는 원본 조건 때문에 적 전술, 쓰러지면 전체 돌격, PoP 대형 키가 돌지 않는다.`
- 미치는 곳: 그 두 자리. `docs/FEATURES.md:256`은 `V013`·`R2-A33`도 고친다(같은 줄, 문장만 다름). 코드는 고치지 않는다.
- 통과 조건: `grep -c "슬롯 206" docs/rtc/RTC_02_IMPLEMENTATION.md`가 1 이상이고 `grep -c "계획 I~III를 고른 전투" docs/FEATURES.md`가 1 이상(고치기 전 둘 다 0). `git -C "E:/Toybox's/MBB Toybox" diff --stat -- docs/rtc/RTC_02_IMPLEMENTATION.md`에서 이 항목의 몫은 더한 줄 1뿐이다.
- 게임 확인: 없음(동작은 그대로다).
- 세이브·번호: 해당 없음.

### RTC-C05 (하) `RTC_DECOY=0` 빌드가 20단계에서 멈춘다는 것을 적는다
- 묶음: 문서
- 원장·시나리오: RTC-L35 / 없음
- 지금: `HANDOFF.md:236`은 `RTC_DECOY=0`을 둔 셸에서 체인을 돌리면 대역이 `빠지므로(병종 1개가 줄어 세이브 호환이 달라짐)`라고만 적는다. 실제로는 그 19단계 출력을 20단계가 받지 않아(`tools/wbmerge/dpl_patch.py:43-44`: `trp_rtc_decoy`가 있어야 하고 병종 수가 맞아야 함) 전체 빌드가 끝나지 않는다.
- 증거: `P14 RTC_DECOY=0 19단계: 0 전장 지휘: … 병종 0`, `P14 그 출력으로 20단계: 1 중단: 19단계 출력이 아니다(병종 3242, 변수 2997)`.
- 바라는 동작: 인계 문서가 '이 환경 변수가 있으면 20단계가 `19단계 출력이 아니다`로 멈춘다. 대역 없는 출력은 19단계만 따로 볼 때 쓴다'고 말한다.
- 방법: `HANDOFF.md:236`의 괄호 글 `(병종 1개가 줄어 세이브 호환이 달라짐)`을 `(병종 1개가 줄어 20단계가 '19단계 출력이 아니다'로 멈춘다. 대역 없는 출력은 19단계와 그 시험만 따로 볼 때 쓴다)`로 바꾼다(문서 고치기로 정함. 까닭: 20단계가 대역 없는 출력도 받게 하는 길은 병종 번호가 하나씩 밀려 외교·병사 AI·중립 국가의 자리가 모두 달라지므로 결정 없이 넣을 일이 아니다).
- 미치는 곳: `HANDOFF.md:236` 한 줄. `HANDOFF.md:92`·`docs/rtc/RTC_02_IMPLEMENTATION.md:264`·`:272`·`:278`의 `RTC_DECOY` 설명은 틀리지 않았으므로 둔다.
- 통과 조건: `grep -c "19단계 출력이 아니다" HANDOFF.md`가 1 이상(고치기 전 0).
- 게임 확인: 없음
- 세이브·번호: 해당 없음.

### RTC-D01 (하) 조작 설정 키의 수·이름·파일 꼴을 지금 값으로 맞춘다
- 묶음: 문서
- 원장·시나리오: RTC-L12, RTC-L13 / 없음
- 지금: 코드와 산출물은 키 19개(`rtc:139-153`, `build\er2\19_rtc\languages\ko\ui.csv`의 `ui_custom_key_1`~`19`)인데 다음 줄이 옛 수를 적는다. `docs/FEATURES.md:243`은 `18줄`. 구현 기록 `docs/rtc/RTC_02_IMPLEMENTATION.md:42`는 `gk_custom_1`~`18`·`18줄`, `:82`는 `Custom1`~`20`·`ui_custom_key_1`~`18`·`앞서 설치한 12키 출력도 입력으로 받아들인다`(18키 판이 빠짐), `:165`는 `끝에 ui_custom_key_1~18 18줄`, `:170`은 `끝의 18줄, 또는 fin26까지의 12키 출력`. 같은 문서 `:121`은 19개로 맞다. 또 1·2절로 사실이 달라진다: `:106`의 `그 둘레 클릭`(`V001`이 없앰)과 키 이름 `전장 지휘: 배치 끝내고 전투 시작`(`V019`가 `전장 지휘: 전투 시작`으로), `:82`의 `Custom1`~`20`(`V012`가 19칸으로).
- 증거: 위 문서 줄과 `rtc:139-153`·`rtc:1201`(`OLD_KEYS = (12, 18)`). `grep -c 'ui_custom_key_1`~`18' docs/rtc/RTC_02_IMPLEMENTATION.md` = 2(`:82`·`:165`).
- 바라는 동작: 기능 문서는 19줄이라 말하고, 구현 기록의 다섯 줄은 원문 뒤에 지금 값을 덧붙여 읽는 사람이 옛 수를 지금 값으로 알지 않는다.
- 방법: ① `docs/FEATURES.md:243`의 `18줄`을 `19줄`로 고친다. ② `docs/rtc/RTC_02_IMPLEMENTATION.md`의 다섯 줄에 덧붙인다(3절 첫머리의 꼴). `:42` 끝: `키는 19개(gk_custom_1~19, 19번은 전장 지휘: 전투 시작)이고 조작 설정에 19줄로 보인다`. `:82` 칸 끝: `파일은 Custom1~19(쓰는 칸만), 이름 줄은 ui_custom_key_1~19. 앞서 설치한 출력으로 받아들이는 것은 20칸이던 파일의 키 19·18·12개 판과, 2026-12-12까지의 이름으로 된 끝 19·18·12줄(OLD_KEYS, OLD_SLOTS, OLD_NAMES)`. `:106` 칸 끝: `버튼 둘레 클릭으로는 시작하지 않는다(버튼과 키만). 키 이름은 전장 지휘: 전투 시작`. `:165` 칸 끝: `ui_custom_key_1~19 19줄`. `:170` 끝: `받아들이는 앞 판은 지금 판, 20칸이던 파일의 키 19·18·12개 판, 옛 이름의 끝 19·18·12줄`.
- 미치는 곳: 위 여섯 줄. `V001`·`V012`·`V019` 뒤에 한다(지시서 3이므로 이미 뒤다). `docs/rtc/RTC_02_IMPLEMENTATION.md:108`(설정 화면의 옛 문구 인용), `:31`(이름표의 옛 꼴), `HANDOFF.md:182`(`12개에서 18개로 늘었다`)는 그때의 기록이라 두고 덧붙이지도 않는다.
- 통과 조건: `sed -n '243p' docs/FEATURES.md | grep -c "19줄"`이 1(고치기 전 0). `sed -n '42p;82p;106p;165p;170p' docs/rtc/RTC_02_IMPLEMENTATION.md | grep -c "2차 검수 수정"`이 5(고치기 전 0). 원문이 남아 있다: `grep -c 'ui_custom_key_1`~`18' docs/rtc/RTC_02_IMPLEMENTATION.md`가 그대로 2이고 `sed -n '106p' docs/rtc/RTC_02_IMPLEMENTATION.md | grep -c "그 둘레 클릭"`이 1.
- 게임 확인: 없음
- 세이브·번호: 해당 없음.

### RTC-D02 (하) 19단계가 더하는 것의 수를 지금 값으로 맞춘다
- 묶음: 문서
- 원장·시나리오: RTC-L37, RTC-L38 / 없음
- 지금: (1·2절을 고친 뒤) 생성기는 트리거 14개, 스크립트 30개(`rtc_line_join`이 늘었다), 문구 73개(`h2d`·`dep_off`·`reset`·`esc`·`ask`·`ok`·`cancel`이 늘었다), 변수 199개(`rtc_fl`·`rtc_ui_reset`이 늘었다) + 채움 84다. 고치기 전에도 트리거 14·스크립트 29·문구 66·변수 197이라 문서와 달랐다. 옛 수를 적은 곳: 구현 기록 `docs/rtc/RTC_02_IMPLEMENTATION.md:158`(변수 212 = 84 + 128), `:159`(스크립트 21개와 이름 목록), `:162`(문구 54), `:164`(트리거 11). 지금 상태를 말하는 곳: `HANDOFF.md:92`(`트리거 끝에 7개`), `tools/wbmerge/README.md:50`(`트리거 끝에 7개`·`스크립트 21·화면 2·빠른 문자열 54(fin30 기준, …)`), 머리말 주석 `rtc:8`(`트리거 10개`), `t:3`(`트리거 5개`).
- 증거: `py -I -X utf8 -c "import sys; sys.path.insert(0, 'tools/wbmerge'); import rtc_patch as R; print(len(R.TRIGGERS), len(R.NAMES), len(R.TEXTS), len(R.VARS))" < /dev/null`(저장소 루트에서) → 동결 커밋에서 `14 29 66 197`. 위 문서 줄.
- 바라는 동작: 수를 적은 곳이 생성기와 같거나, 수 대신 목록을 가리킨다.
- 방법: 먼저 위 `증거`의 명령을 다시 돌려 네 수를 읽는다(이 지시서대로 고쳤으면 `14 30 73 199`. 다르면 읽은 값을 쓰고 보고서에 적는다). ① 구현 기록 네 줄에 덧붙인다: `:158` 칸 끝 `변수 283개(채움 84 + rtc_* 199)`, `:159` 칸 끝 `스크립트 30개(목록은 rtc_patch.NAMES)`, `:162` 칸 끝 `문구 73개`, `:164` 칸 끝 `트리거 14개(목록은 rtc_patch.TRIGGERS)`. ② `HANDOFF.md:92`의 `트리거 끝에 7개와`를 `트리거 끝에 rtc_patch.TRIGGERS의 트리거들과`로, `tools/wbmerge/README.md:50`의 `트리거 끝에 7개`를 `트리거 끝에 TRIGGERS의 트리거들`로, `스크립트 21·화면 2·빠른 문자열 54(fin30 기준, 목록은 …)`를 `스크립트(NAMES)·화면 2·빠른 문자열(TEXTS)(목록은 …)`로 고친다(수를 지워 다시 낡지 않게). ③ 주석 `rtc:8`의 `트리거 10개`와 `t:3`의 `트리거 5개`에서 수를 지운다(`트리거(TRIGGERS)`로).
- 미치는 곳: 위 여덟 자리. `rtc:8`·`t:3`은 주석이라 시험에 영향 없다(고친 뒤 0절의 공통 통과 조건으로 한 번 확인한다). `tools/wbmerge/README.md:50`은 `RTC-D04`도 고친다(같은 줄의 `남은 칸 4`).
- 통과 조건: `grep -c "트리거 끝에 7개" HANDOFF.md tools/wbmerge/README.md`가 둘 다 0(고치기 전 1·1), `grep -c "트리거 10개" tools/wbmerge/rtc_patch.py`와 `grep -c "트리거 5개" tools/wbmerge/test_rtc.py`가 0, `sed -n '158p;159p;162p;164p' docs/rtc/RTC_02_IMPLEMENTATION.md | grep -c "2차 검수 수정"`이 4이고 덧붙인 네 수가 위 명령의 출력과 같다. 원문이 남아 있다: `sed -n '162p' docs/rtc/RTC_02_IMPLEMENTATION.md | grep -c "54개"`가 1.
- 게임 확인: 없음
- 세이브·번호: 해당 없음.

### RTC-D03 (하) 없는 이름 `rtc_patch.ARM_MS`를 `ARM_FRAMES`로
- 묶음: 문서
- 원장·시나리오: RTC-L01 / 없음
- 지금: `docs/TROUBLESHOOTING.md:166`(`연 뒤 0.3초는 그 키를 무시한다(rtc_patch.ARM_MS)`)과 `games/mount-blade-warband.md:144`가 `ARM_MS`를 가리킨다. 코드는 `ARM_FRAMES = 3`(프레임 수, `rtc:236`)이고 `HANDOFF.md` 8절은 이미 그렇게 적는다.
- 증거: `grep -rn "ARM_MS" docs games HANDOFF.md tools`가 그 두 줄뿐(코드에 없음).
- 바라는 동작: 두 줄이 `rtc_patch.ARM_FRAMES`(3프레임)를 가리킨다.
- 방법: 두 줄에서 `0.3초`·`ARM_MS`를 `3프레임`·`ARM_FRAMES`로(`games/mount-blade-warband.md:144`는 날짜가 붙은 표의 줄이지만 가리키는 이름이 코드에 없으므로 이름과 단위만 바로잡는다. 그 줄의 날짜·근거 칸은 그대로 둔다).
- 미치는 곳: 그 두 줄.
- 통과 조건: `grep -rc "ARM_MS" docs/TROUBLESHOOTING.md games/mount-blade-warband.md`가 모두 0(고치기 전 1·1)이고 `grep -c "ARM_FRAMES" docs/TROUBLESHOOTING.md games/mount-blade-warband.md`가 모두 1 이상.
- 게임 확인: 없음
- 세이브·번호: 해당 없음.

### RTC-D04 (하) 전장 지휘 변수의 남은 칸 수를 맞춘다
- 묶음: 문서
- 원장·시나리오: RTC-L36 / 없음
- 지금: (1·2절을 고친 뒤) 변수 끝은 2998번(`rtc_ui_reset`)이고 외교가 3000번부터라 남은 칸은 1이다. 고치기 전에도 끝 2996번·남은 칸 3이라 다음 줄이 틀렸다: `HANDOFF.md:219`(`2026-12-07 기준 남은 칸은 4다`), `tools/wbmerge/README.md:50`(`2026-12-07 기준 2996번까지, 남은 칸 4`), 구현 기록 `docs/rtc/RTC_02_IMPLEMENTATION.md:123`(`2996번까지, 남은 칸 4`). `docs/TROUBLESHOOTING.md:46`(`남은 칸 3, 2026-12-07 rtc_bh`)은 고치기 전에는 맞았고 이 지시서 뒤에는 틀리다. 구현 기록 `:140`·`:295`는 그날의 값(3)이라 맞다.
- 증거: `py -I -X utf8 -c "import sys; sys.path.insert(0, 'tools/wbmerge'); import rtc_patch as R; print(R.BASE + len(R.VARS) - 1, R.VAR_END - R.BASE - len(R.VARS))" < /dev/null`(저장소 루트에서) → 동결 커밋에서 `2996 3`.
- 바라는 동작: 지금 상태를 말하는 줄이 끝 번호와 남은 칸을 바르게 적는다.
- 방법: 먼저 위 `증거`의 명령을 다시 돌려 두 수를 읽는다(이 지시서대로 고쳤으면 `2998 1`). ① `HANDOFF.md:219`의 `2026-12-07 기준 남은 칸은 4다`를 `<고친 날> 기준 2998번까지 써서 남은 칸은 1이다`로, `tools/wbmerge/README.md:50`의 `2026-12-07 기준 2996번까지, 남은 칸 4`를 `<고친 날> 기준 2998번까지, 남은 칸 1`로, `docs/TROUBLESHOOTING.md:46`의 `남은 칸 3, 2026-12-07 rtc_bh`를 `남은 칸 1, <고친 날> rtc_fl·rtc_ui_reset`으로 고친다. ② 구현 기록 `docs/rtc/RTC_02_IMPLEMENTATION.md:123` 칸 끝에 덧붙인다: `2998번까지(rtc_fl 2997, rtc_ui_reset 2998), 남은 칸 1`. `:140`·`:295`는 두고 덧붙이지 않는다.
- 미치는 곳: 위 네 자리. `HANDOFF.md:219`는 빌드 단위 `BLD-D08`이 같은 줄의 다른 구절(`설치본 3,242개`)을 뒤에 고친다(이 항목은 `남은 칸` 구절만).
- 통과 조건: `grep -c "남은 칸은 4\|남은 칸 4" HANDOFF.md tools/wbmerge/README.md`가 둘 다 0(고치기 전 1·1), `grep -c "남은 칸 3, 2026-12-07" docs/TROUBLESHOOTING.md`가 0, `sed -n '123p' docs/rtc/RTC_02_IMPLEMENTATION.md | grep -c "2차 검수 수정"`이 1이고 그 줄에 원문 `남은 칸 4`가 남아 있다. 적은 끝 번호·남은 칸이 위 명령의 출력과 같다.
- 게임 확인: 없음
- 세이브·번호: 해당 없음.

### V013 (중/중) 키를 바꿀 때의 두 가지 제한을 기능 문서에 적는다 (합침: R2-WA16)
- 묶음: 문서
- 원장·시나리오: RTC-L12, RTC-L06 / RTC-G15 (화면 RTC-S23, RTC-S11)
- 지금: ㉮ 전장 지휘 키를 원본 전투 키와 같은 키(예: Back Space)로 바꾸면 원본이 먼저 받아 전장 지휘 쪽이 듣지 않는데, 엔진의 조작 설정 화면은 겹침을 알리지 않고 초록으로 보인다. ㉯ 대형 고르기의 `더하기`는 Left·Right Ctrl 고정(`rtc:1038-1041`)이라 바꿀 수 있는 키를 Ctrl에 두면 함께 눌린다. `docs/FEATURES.md:256`의 `알려진 제한`에 둘 다 없다.
- 증거: `build\final2\logs\G2_obs.md` 238~240행(RTC-S23), 캡처 `build\final2\shots\G2\RTC-S23_T1_long_keys.png`·`RTC-S11_T1_four_selected.png`. 판정 `docs/final2/work/G2_FINDINGS.md:55`, `build\final2\g2r2\verdict_A.md:29`.
- 바라는 동작: 기능 문서의 알려진 제한을 읽으면 두 가지를 알 수 있다.
- 방법: `docs/FEATURES.md:256`의 `알려진 제한:` 문장들 끝(`RTC-C03`이 더한 문장 뒤, `확인 상태:` 앞)에 두 문장을 더한다: `전장 지휘 키를 원본 전투 키와 같은 키로 바꾸면 원본이 먼저 받아 듣지 않는다(조작 설정 화면은 겹침을 알리지 않는다).` `대형 고르기의 더하기는 Ctrl 고정이라, 바꿀 수 있는 키를 Ctrl에 두면 함께 눌린다.`
- 미치는 곳: `docs/FEATURES.md:256` 한 줄(같은 줄: `RTC-C03`·`R2-A33`). 코드는 고치지 않는다.
- 통과 조건: `grep -c "원본이 먼저 받아" docs/FEATURES.md`와 `grep -c "Ctrl 고정" docs/FEATURES.md`가 1 이상(고치기 전 둘 다 0).
- 게임 확인: 없음
- 세이브·번호: 해당 없음.

### R2-WA17 (하) 기능 문서의 플레이어 몸 줄과 화면 표식 줄을 코드대로 적는다
- 묶음: 문서
- 원장·시나리오: RTC-L14, RTC-L16, RTC-L17, RTC-L10 / RTC-G01, RTC-G16, RTC-G22 (화면 RTC-S01, RTC-S13)
- 지금: `docs/FEATURES.md:245`는 `끄면 원래 자리·방향·체력으로 돌린다. 쓰러진 뒤에 끄면 PoP 사망 카메라가 이어받는다`고 적는다. 코드는 대역이 있으면 끌 때 **대역 자리로** 돌아오고 체력은 **대역의 체력**이다(숨긴 몸의 체력을 매 프레임 대역에 맞춘다 `rtc:489-494`, 설명 `rtc:476-477`). 그래서 켠 동안 오른쪽 아래 체력 막대는 대역의 체력인데 그 말이 없다. 같은 줄 뒤쪽은 `끄면 대역 자리로 돌아오고`라고 맞게 적어 앞 문장과 어긋난다. `쓰러진 뒤에 끄면 …`은 1절 `RTC-C01` 뒤에는 템플릿에 따라 다르다. 또 `docs/FEATURES.md:247`의 이름표 꼴 `번호 이름 인원`은 2절 `V005` 뒤에는 `번호 이름 (인원)`이고, 겹칠 때의 동작이 없다.
- 증거: `docs/FEATURES.md:245`·`:247`과 `rtc:476-477`·`rtc:489-494`·`rtc:414-422`. 캡처 `build\final2\shots\G2\SAI-G10_T2_maras_siege_won_f10_health_bar_empty.png`(막대 x 1640~1890·y 905~925가 비어 보임). 판정 `verdict_A.md:30`.
- 바라는 동작: `:245`가 ① 켠 동안 오른쪽 아래 체력 막대는 대역의 체력이다(비면 대역이 곧 쓰러진다), ② 끄면 대역 자리·대역 체력으로 돌아온다(대역이 없는 빌드는 원래 자리·체력), ③ 쓰러진 뒤에 끄면 PoP 사망 카메라가 있는 전투(들판·마을·공성)에서는 그 카메라가 이어받고 성 안 전투·은신처에서는 원본 시점으로 돌아간다고 말한다. `:247`이 ④ 이름표는 `번호 이름 (인원)`이고, 가까운 이름표는 위로 한 줄씩 비키며, `[번호]`는 제 이름표와 겹치면 숨긴다고 말한다.
- 방법: `docs/FEATURES.md:245`의 그 두 문장(`끄면 원래 자리·방향·체력으로 돌린다. 쓰러진 뒤에 끄면 PoP 사망 카메라가 이어받는다.`)을 위 ①~③으로 고쳐 쓴다(줄을 늘리지 않고 그 칸 안에서). `:247`의 `번호 이름 인원`을 `번호 이름 (인원)`으로 고치고 그 문장 뒤에 `가까운 이름표는 위로 한 줄씩 비키고, [번호]는 제 이름표와 겹치면 숨긴다.`를 더한다.
- 미치는 곳: `docs/FEATURES.md:245`·`:247` 두 줄. 화면 글(`warn` `rtc:311`)은 고치지 않는다(판정이 문서로 정함).
- 통과 조건: `sed -n '245p' docs/FEATURES.md`에 `대역의 체력`이 있고 `원래 자리·방향·체력으로 돌린다`가 없다(고치기 전 반대). `sed -n '247p' docs/FEATURES.md | grep -c "번호 이름 (인원)"`이 1(고치기 전 0).
- 게임 확인: 없음
- 세이브·번호: 해당 없음.

### R2-A14 (하) 전장 지휘를 끄면 전투 직전 메뉴와 계획 선택지도 나오지 않는다는 것을 적는다
- 묶음: 문서
- 원장·시나리오: RTC-L23, RTC-L34 / RTC-G13
- 지금: 들판 전투의 공격 선택지는 `rtc_cfg_load`가 켜짐(1)일 때만 전투 직전 메뉴(`menu_ip_prebattle`)로 가고 꺼져 있으면 원본처럼 바로 전투를 연다(`rtc:1542-1543`). 이 메뉴로 가는 길은 19단계가 처음 이은 것이라(`rtc:363-373`) 전장 지휘를 끄면 배치 선택지뿐 아니라 Immersive 계획 I~III 선택지도 함께 사라진다. `docs/FEATURES.md:253`은 `켜져 있으면 … 묻는다`만 적고, 구현 기록 `docs/rtc/RTC_02_IMPLEMENTATION.md:102`는 `꺼져 있으면 원래대로 바로 전투`까지만 적는다.
- 증거: `rtc:1542-1543`, `rtc:363-373`과 위 두 문서 줄. 판정 `verdict_A.md:60`.
- 바라는 동작: 두 문서가 '전장 지휘 사용을 끄면 전투 직전 메뉴 자체가 나오지 않아 계획 I~III도 고를 수 없다(원본과 같음)'고 말한다.
- 방법: `docs/FEATURES.md:253`의 첫 문장(`… 전투 계획을 고친다.` 까지) 뒤에 한 문장을 넣는다: `전장 지휘 사용을 끄면 이 메뉴 자체가 나오지 않아 계획 I~III도 고를 수 없다(원본과 같다).` 구현 기록 `docs/rtc/RTC_02_IMPLEMENTATION.md:102` 칸 끝에 덧붙인다: `꺼져 있으면 이 메뉴가 나오지 않으므로 계획 I~III도 고를 수 없다(원본과 같다)`.
- 미치는 곳: 그 두 줄. `on_note`(`V017`에서 `전장 지휘 사용을 끄면 전투에 아무것도 더하지 않습니다`)와 어긋나지 않는다.
- 통과 조건: `grep -c "계획 I~III도 고를 수 없" docs/FEATURES.md docs/rtc/RTC_02_IMPLEMENTATION.md`가 둘 다 1 이상(고치기 전 0·0). `sed -n '102p' docs/rtc/RTC_02_IMPLEMENTATION.md | grep -c "2차 검수 수정"`이 1.
- 게임 확인: 없음(RTC-G13은 수정 전 확인에서 본 동작 그대로다).
- 세이브·번호: 해당 없음.

### R2-A33 (하) 공성 템플릿을 게임에서 봤다는 것과, 이 지시서로 달라진 두 가지를 반영한다
- 묶음: 문서
- 원장·시나리오: RTC-L38, RTC-L29, RTC-L31 / RTC-G20, RTC-G21, RTC-G22
- 지금: 문서가 전장 지휘의 공성 템플릿을 아직 게임에서 안 봤다고 적는다: `docs/FEATURES.md:256`(끝 문장), `HANDOFF.md:172`·`:192`, `docs/TROUBLESHOOTING.md:464`, 구현 기록 `docs/rtc/RTC_02_IMPLEMENTATION.md:219`·`:225`·`:227`. 2026-12-11~12에 사다리 공성 두 판(방패폭풍 성채, 마라스 성)에서 켜기·카메라 이동·`0` 뒤 클릭 이동·돌격·끄기가 들판과 같게 도는 것을 봤다. 마을 습격·마을 도적 방어는 만들지 못했고, 은신처·성 안 전투·공성탑과 쓰러진 뒤 끄기는 그 기록에 없다. 또 1절로 달라지는 말이 둘 있다: `HANDOFF.md:172`와 구현 기록 `:225`의 `F2만 누르고 기다리면 … 정지 덮기 안내가 나온다`(`RTC-C09`가 고침), 구현 기록 `:227`의 `증원으로 들어온 병사(슬롯이 없어 붙잡히지 않음)`(`U12`가 줄 뒤에 세움).
- 증거: `build\final2\logs\G2_obs.md` 551~558행(23:45 RTC-G20), 573~576행(00:17~00:36 RTC-G20), 564행(00:07 RTC-G21 못 봄). 판정 `verdict_A.md:75`.
- 바라는 동작: 위 일곱 줄을 읽으면 '사다리 공성은 게임에서 봄(2026-12-11~12, 두 판). 마을 습격·마을 도적 방어·은신처·성 안 전투·공성탑과 쓰러진 뒤 끄기는 아직 해석기 시험만'임을 알 수 있다. F2 덮기와 증원은 '코드를 고쳤고 해석기 시험만, 게임 확인 전'으로 읽힌다.
- 방법:
  1. `docs/FEATURES.md:256`의 끝 문장 `공성·마을·은신처 템플릿은 아직 보지 않았다(…)`를 `사다리 공성 두 판에서 켜기·카메라·클릭 이동·돌격·끄기를 봤다(2026-12-11~12). 마을 습격·마을 도적 방어·은신처·성 안 전투·공성탑 템플릿과 쓰러진 뒤 끄기는 아직 보지 않았다(…)`로 고친다(괄호 안의 절 번호는 그대로 둔다).
  2. `HANDOFF.md:192`의 `공성·마을·은신처 템플릿, 쓰러진 뒤 끌 때 사망 카메라 넘기기(해석기 시험만)`를 `마을·은신처·성 안 전투·공성탑 템플릿, 쓰러진 뒤 끄기(해석기 시험만. 사다리 공성은 2026-12-11~12에 두 판 봄)`로 고친다. `HANDOFF.md:172`의 `공성·마을 습격 템플릿의 대형 버튼·끌기·작은 지도`는 그대로 두고(그 조작은 공성에서 보지 않았다) 뒤 문장 `F2만 누르고 기다리면 정지 덮기 안내가 나오는 것은 전과 같은 동작이라 두었다.`를 `F2만 누르고 기다리면 정지 덮기 안내가 나오던 것은 <고친 날> 고쳤다(해석기 시험만, 게임 확인 전).`으로 고친다.
  3. `docs/TROUBLESHOOTING.md:464`의 첫 칸 `전장 지휘의 공성·마을·은신처 템플릿, 쓰러진 뒤 끄기`를 `전장 지휘의 마을·은신처·성 안 전투·공성탑 템플릿, 쓰러진 뒤 끄기(사다리 공성은 2026-12-11~12에 봄)`로 고친다.
  4. 구현 기록 세 줄에 덧붙인다. `:219` 끝: `사다리 공성 두 판은 2026-12-11~12에 게임에서 봤다(켜기·카메라·클릭 이동·돌격·끄기). 마을 습격·은신처·성 안 전투·공성탑은 그대로 해석기 시험만`. `:225` 끝: `F2만 눌렀을 때의 정지 덮기는 덮을 이동 명령이 실제로 왔을 때만 돌게 고쳤다(해석기 시험만, 게임 확인 전)`. `:227` 끝: `증원은 붙잡은 줄 뒤에 세우게 고쳤다(rtc_line_join. 해석기 시험만, 게임 확인 전). 사다리 공성은 2026-12-11~12에 봄`.
- 미치는 곳: 위 일곱 줄. `docs/FEATURES.md:256`은 `RTC-C03`·`V013`과 같은 줄이다(이 항목은 `확인 상태:` 뒤의 끝 문장만). 수정 뒤 게임 확인의 결과는 이 항목이 적지 않는다.
- 통과 조건: `sed -n '464p' docs/TROUBLESHOOTING.md | grep -c "사다리 공성"`이 1, `sed -n '192p' HANDOFF.md | grep -c "사다리 공성"`이 1, `sed -n '256p' docs/FEATURES.md | grep -c "사다리 공성"`이 1(고치기 전 셋 다 0), `grep -c "전과 같은 동작이라 두었다" HANDOFF.md`가 0(고치기 전 1). `sed -n '219p;225p;227p' docs/rtc/RTC_02_IMPLEMENTATION.md | grep -c "2차 검수 수정"`이 3이고 원문이 남아 있다(`grep -c "슬롯이 없어 붙잡히지 않음" docs/rtc/RTC_02_IMPLEMENTATION.md`가 그대로 1).
- 게임 확인: 없음(문서는 지금까지 본 것만 적는다).
- 세이브·번호: 해당 없음.

## 4. 항목 대조

| ITEMS의 ID | 지시서의 자리 | 상태 |
| --- | --- | --- |
| RTC-C01 | 1절 RTC-C01 | 썼음 |
| RTC-C02 | 1절 RTC-C01 | 다른 항목에 합침(RTC-C01) |
| RTC-C04 | 1절 RTC-C04 | 썼음 |
| RTC-C05 | 3절 RTC-C05 | 썼음 |
| RTC-C06 | 1절 RTC-C06 | 썼음 |
| RTC-U01 | 1절 V002 | 다른 항목에 합침(V002) |
| RTC-T01 | 1절 RTC-T01 | 썼음 |
| RTC-T02 | 1절 RTC-T02 | 썼음 |
| RTC-T03 | 1절 RTC-T03 | 썼음 |
| RTC-T04 | 1절 RTC-T04 | 썼음 |
| RTC-T05 | 1절 RTC-C15 | 다른 항목에 합침(RTC-C15) |
| RTC-T06 | 2절 RTC-T06 | 썼음 |
| RTC-D01 | 3절 RTC-D01 | 썼음 |
| RTC-D02 | 3절 RTC-D02 | 썼음 |
| RTC-D03 | 3절 RTC-D03 | 썼음 |
| RTC-D04 | 3절 RTC-D04 | 썼음 |
| RTC-X01 | 빌드 단위 BLD-X01 | 다른 항목에 합침(BLD-X01) |
| RTC-C08 | 1절 RTC-C08 | 썼음 |
| RTC-C09 | 1절 RTC-C09 | 썼음 |
| RTC-C10 | 1절 V002 | 다른 항목에 합침(V002) |
| RTC-C11 | 1절 RTC-C11 | 썼음 |
| RTC-C12 | 1절 RTC-C12 | 썼음 |
| RTC-C13 | 1절 RTC-C01 | 다른 항목에 합침(RTC-C01) |
| RTC-C15 | 1절 RTC-C15 | 썼음 |
| RTC-U02 | 1절 V001 | 다른 항목에 합침(V001) |
| RTC-T07 | 1절 RTC-T02 | 다른 항목에 합침(RTC-T02) |
| V001 | 1절 V001 | 썼음 |
| V002 | 1절 V002 | 썼음 |
| V003 | 1절 V003 | 썼음 |
| V004 | 1절 V004 | 썼음 |
| V005 | 2절 V005 | 썼음 |
| V006 | 2절 V006 | 썼음 |
| V012 | 2절 V012 | 썼음 |
| V013 | 3절 V013 | 썼음 |
| V016 | 2절 V016 | 썼음 |
| V017 | 2절 V017 | 썼음 |
| V018 | 2절 V017 | 다른 항목에 합침(V017) |
| V019 | 2절 V019 | 썼음 |
| V028 | 2절 V028 | 썼음 |
| O20 | 1절 U12 | 다른 항목에 합침(U12) |
| RTC-C03 | 3절 RTC-C03 | 썼음 |
| U12 | 1절 U12 | 썼음 |
| R2-WA11 | 2절 V019 | 다른 항목에 합침(V019) |
| R2-WA12 | 2절 V017 | 다른 항목에 합침(V017) |
| R2-WA13 | 2절 R2-WA13 | 썼음 |
| R2-WA14 | 1절 RTC-C04 | 다른 항목에 합침(RTC-C04) |
| R2-WA15 | 2절 V005 | 다른 항목에 합침(V005) |
| R2-WD22 | 1절 V002 | 다른 항목에 합침(V002) |
| R2-WA16 | 3절 V013 | 다른 항목에 합침(V013) |
| R2-WA17 | 3절 R2-WA17 | 썼음 |
| R2-A14 | 3절 R2-A14 | 썼음 |
| R2-A33 | 3절 R2-A33 | 썼음 |
| U19-가 | 1절 V004 | 다른 항목에 합침(V004) |
| U19-라 | 2절 V016 | 다른 항목에 합침(V016) |

단위 참고가 든 `RTC-C07`은 항목 목록에 없다(빌드 단위 `BLD-C09`로 옮겨짐). 같은 자리를 고치는 `V012`·`V019`에 그 관계를 적었다. `RTC-X01`(`rtc:1600`의 `--update-layout`)은 빌드 단위 `BLD-X01`이 다섯 생성기를 한꺼번에 지우므로 이 단위에는 항목이 없다.
