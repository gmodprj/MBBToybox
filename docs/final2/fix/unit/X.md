# 수정 지시서 단위 파일 — X

Dec 12, 2026 · @claude

단위 X(단위 사이에 걸친 것)의 11건이다(지시서 항목 9건. `X-D02`·`O40` 2건은 고칠 곳이 검수 문서 `docs/final2/`뿐이라 수정 세션이 하지 않는다). 기준점은 Warband 1.174 + WSE2 x64 + PoP 3.9.5 Complete, 기준 빌드는 `build\er2`(모듈 txt `build\er2\module`, 단계 출력 `build\er2\<단계>`, 마지막 `23_nfr`)이고, 증거 스크립트는 같은 커밋에서 다시 만든 사본 `build\final2\base`(단계 출력 `09_pctf`~`23_nfr`, 단계 입력 `base14`~`base22`, 끝 모듈 `module`)를 읽었다(스크립트가 읽는 파일은 두 폴더에서 바이트로 같다: 2026-12-12 `cmp`로 `base19/scripts.txt`, `20_dpl/scripts.txt`·`presentations.txt`, `base21/mission_templates.txt`, `22_sai/scripts.txt`·`mission_templates.txt`, `base22/scripts.txt`, `23_nfr/scripts.txt`, 끝 모듈 주요 txt 10종을 견줌), 기준일 2026-12-12, 브랜치 `docs/final2-review`.

- 증거 스크립트는 모두 `build\final2\g4\tmp_X\`에 있다(추적 밖, 읽기만 함). 실행은 `py -I -X utf8 "E:\Toybox's\MBB Toybox\build\final2\g4\tmp_X\<이름>.py" < /dev/null`.
- 증거 스크립트는 **기준 빌드의 txt**를 읽으므로 생성기를 고친 뒤에도 같은 값을 찍는다. 통과 조건은 항목마다 적은 회귀 시험(시험이 20·22·23단계를 임시 폴더에 새로 만든 뒤 단정한다)으로 본다.
- `파일:줄`은 2026-12-12 `docs/final2-review`의 작업 트리에서 다시 열어 적었다.
- 사용자 결정 U2(`FIX_COMMON.md 8절:10`)는 `X-C03`에 반영했다.
- 단위 차례: 지시서 1과 지시서 3 모두 X가 맨 앞이다. 이 지시서의 `지금`과 통과 조건의 '지금은 거짓'은 다른 단위의 항목이 하나도 적용되지 않은 기준 빌드 코드를 말한다. 한 번에 적용하는 묶음(`X-C01`·`X-C02`·`X-T01`, `X-C04`·`X-C06`·`X-T02`) 안에서는 그 묶음을 적용하기 전을 말한다. 같은 파일을 고치는 다른 단위 항목은 모두 X 뒤에 적용된다.
- 시험을 기존 함수 안에 끼우는 자리는 항목마다 줄 번호와 그 자리의 상태(앞 단정이 남긴 값), 필요한 초기화를 적었다. 이 지시서의 방법이 쓰는 연산은 모두 그 시험의 해석기가 이미 아는 것이다(`try_begin`·`agent_slot_eq`·`agent_clear_scripted_mode`·`is_between`·`assign`·`str_store_faction_name`·`str_store_string`, 문자열 칸은 `tools/wbmerge/test_oso.py:206`이 `{s<숫자>}`를 자릿수와 무관하게 풀고, `str_store_faction_name`은 `test_oso.py:507`이 칸 번호를 가리지 않고 받는다). 해석기에 더할 것은 없다.

## 1. 코드

적용 순서: `X-C01` → `X-C02` → `X-T01`(이 셋은 한 번에) → `X-C03` → `X-C04`·`X-C06`·`X-T02`(이 셋은 한 번에) → `X-C05`.

### X-C01 (상) 외교 전령 슬롯을 903~905로 옮긴다(OMCS 군대 만든 시각 900과 겹침)

- 묶음: 코드
- 원장·시나리오: `DPL-L13`(영주 전령), `X-G01`
- 지금:
  - 외교 전령은 영주 파티의 파티 슬롯 `ORDER_SLOT = 900`에 명령, 901에 대상 거점, 902에 끝 시각을 둔다(`tools/wbmerge/dpl_data.py:56~57`, 쓰기 `dpl_treaty.py:155~160`).
  - OMCS는 군대 파티의 900에 만든 시각을 두고(`omcs_core.py:18`, 쓰기 `omcs_army.py:264`·`omcs_core.py:120`·`omcs_lord.py:47`·`:51`), 군대 기록의 `A_BORN`과 같은지로 '이 지휘관의 군대인가'를 가린다(`omcs_core.py:64~68` `omcs_army_ok`).
  - `dpl_order_ai`는 원본 `npc_decision_checklist_party_ai` 끝에 조건 없이 붙어(`dpl_patch.py:147`), 영주가 이끄는 파티의 900이 0보다 크고 902가 지금 시각 이하이면 900을 0으로 쓴다(`dpl_treaty.py:163~165`). 전령을 받은 적 없는 파티는 902가 0이라 늘 이 갈래다.
  - 그래서 OMCS 지휘관을 영주로 임명하면(임명 끝에서 `calculate_troop_ai`를 부른다, `omcs_lord.py:31`) 영주 AI 판단이 돌 때마다 군대 파티의 만든 시각이 0이 된다. 다음 `omcs_validate`(하루 한 번 `omcs_core.py:164`, OMCS 화면을 열 때)는 `omcs_army_ok` 0을 보고 군대 기록의 파티·만든 시각·깃발 표시를 0, 그룹을 -1로 비우고 `omcs_order_clear`를 부른 뒤(`omcs_core.py:98~100`), 같은 호출의 3부가 `pt_omcs_army` 파티를 새 시각으로 다시 잇는다(`omcs_core.py:114~121`). 기록은 남아 보이지만 그룹과 명령이 하루마다 비워진다.
  - 그 영주가 전사해 원본이 새 부대(`pt_kingdom_hero_party`)를 만든 뒤에는 `omcs_ld_link`(`omcs_lord.py:49~51`)가 `omcs_validate` 첫 줄(`omcs_core.py:95`)에서 다시 잇고, 다음 영주 AI 판단이 또 0으로 만든다.
  - 지휘관 영주에게 전령을 주면 `dpl_order`가 900에 1~3을 쓰므로 그 자리에서 `A_BORN`과 달라진다.
- 증거: `xc01.py` 출력 첫 줄 `X-C01 ORDER_SLOT 900 시각 2400 훅 뒤 슬롯 {900: 0}`(900에 만든 시각 1234를 둔 파티의 영주로 `npc_decision_checklist_party_ai`를 한 번 돌림. 기대는 `{900: 1234}`). 겹치는 번호는 `xt01.py` 출력 `base19 … 전령 슬롯 [900, 901, 902] 과 겹침 [900, 901, 902]`.
- 바라는 동작: 영주로 임명한 지휘관의 군대가 속한 그룹과 받은 명령이, 영주 AI 판단이 돌거나 그 영주에게 전령을 보내도 지워지지 않는다. 전령 명령(72시간)은 지금과 같이 듣는다.
- 방법:
  1. `tools/wbmerge/dpl_data.py:57`을 `ORDER_SLOT = 903`으로 바꾸고 `:56` 주석에 번호를 적는다(903 명령, 904 대상 거점, 905 끝 시각. 900·901은 OMCS, 902는 OSO).
  2. `tools/wbmerge/port_features.py:49` `SLOT_RESERVED`의 `'p'`를 `{900, 901, 902, 903, 904, 905}`로 넓히고 `:47` 주석에 `903~905(20단계, dpl_data.ORDER_SLOT: 영주 전령 명령·대상 거점·끝 시각)`을 더한다.
  3. 옛 값을 옮기거나 지우는 코드는 넣지 않는다.
  - 외교 쪽을 옮기는 까닭: OMCS의 900은 군대마다 기록(`A_BORN`)과 짝을 이루는 값이라 번호를 옮기면 옛 세이브의 모든 군대가 한 번 끊기므로 옮기기 코드가 따로 필요하다. 외교의 세 값은 72시간짜리라 버려도 진행 중인 전령 명령 하나가 풀릴 뿐이다.
  - 옛 값을 지우지 않는 까닭: 영주 파티의 900은 OMCS 값과 외교 값이 섞여 있어 가릴 수 없고, `dpl_load`의 초기화는 `dpl_ver`가 0일 때만 돈다(`dpl_dfes.py:190`).
  - 새 번호가 비어 있는지: 기준 빌드 끝 모듈의 상수 파티 슬롯은 205종, 최대 902다(`pslots.py build/final2/base/module 890 100000000` 출력: 900·901·902만, 903 이상 0곳. `build\er2\module`도 같음). `tools/` 전체에서 파티 슬롯 연산에 903~999를 쓰는 생성기는 없다(903~925 숫자는 병종 슬롯 `oso_const.py:156` 창고 재고 890~905·910~925, 906~909와 화면 좌표뿐). 원본의 계산된(상수가 아닌) 파티 슬롯 연산 133곳은 정적으로 볼 수 없으나 원본 상수 범위는 0~661이다(`build\final2\g1b\scratch\X\slotsum_out.txt`).
  - 10단계 출력은 달라지지 않는다: 10단계 재배정은 병종 슬롯 13건뿐이고 파티 슬롯 재배정은 0건이다(`slotmap.py build/final2/base` 출력).
- 미치는 곳:
  - 함께 고칠 곳: `dpl_data.py:56~57`, `port_features.py:47`·`:49`. 문서는 `X-D01`.
  - 번호를 기호로 쓰므로 따라 바뀌는 곳(고칠 것 없음): `dpl_treaty.py:154~168`(`O`, `O + 1`, `O + 2`), `dpl_ui.py:232`·`:241`(전령 화면의 지금 명령 표시), `test_dpl.py:596~606`·`:910`.
  - 건드리지 말 곳: `omcs_core.py:18`(`BORN_SLOT = 900`), `omcs_growth.py:13`(`JOIN_SLOT = 901`), `oso_const.py:247`(`CKO_GEM_SLOT = 902`)의 번호, `test_omcs_order.py:153`(901을 숫자로 쓰는 OMCS 시험), `test_oso.py:3561`·`test_oso_ckstat.py:95`(`SLOT_RESERVED['trp']` 단정).
  - 같은 파일: `dpl_data.py`는 DPL 단위의 `DPL-C15`(쓰지 않는 상수 정리)도 고친다. 이 항목이 먼저이고 `DPL-C15`는 `ORDER_SLOT = 903`인 줄을 그대로 둔 채 다른 줄을 고친다. `port_features.py:49`에 새 슬롯을 더하는 뒤 차례 항목은 이 항목이 넓힌 값 위에 더한다.
- 통과 조건: `tools/wbmerge/test_dpl.py`의 `orders` **끝**(`:609`의 `부대 없는 영주에게는 안 보냄` 단정 뒤)에 아래를 더한다. `:607` 앞에 넣으면 `dpl_order`가 알림 줄을 늘려 `:609`의 `len(vm.msgs) == 5`가 깨지고, `:609` 뒤에 준비 없이 넣으면 `:607`이 영주의 부대를 끊어 둔 채라(`vm.tslots[(t, 10)] = -1`) 전령 스크립트가 아무 일도 하지 않으므로 준비 두 줄이 반드시 있어야 한다.
  - 준비: `vm.tslots[(t, 10)] = pid`(부대를 다시 잇는다), `sl = vm.parties[pid]['slots']`, `sl.clear()`, `sl[900] = 1234`(OMCS 군대 만든 시각 자리, `omcs_core.BORN_SLOT`).
  - 단정 `전령 훅이 OMCS 만든 시각을 지우지 않음`: `vm.run('npc_decision_checklist_party_ai', t)` 뒤 `sl[900] == 1234`이고 `(vm.regs[0], vm.regs[1]) == (2, 0)`(해석기의 이 호출은 `reg0`·`reg1`을 2·0으로 둔 뒤 `dpl_order_ai`를 돌린다, `test_dpl.py:53~56`). 지금은 `sl[900]`이 0이라 거짓.
  - 단정 `전령 명령이 OMCS 만든 시각 자리에 쓰지 않음`: 이어 `vm.run('dpl_order', t, 1)` 뒤 `sl[900] == 1234`. 지금은 1이라 거짓.
  - 실행: `py -I -X utf8 tools\wbmerge\test_dpl.py build\final2\base\base19 < /dev/null`(끝 줄 `기능 시험 통과`).
- 게임 확인: `X-G01`. 지휘관 군대를 그룹에 넣고 영주로 임명한 뒤 하루를 보내고 군대 관리·그룹 화면을 본다. 기대: 그 군대가 그룹에 그대로 있고 군대 상세의 기록이 이어진다. 이어 그 영주에게 전령 `나를 따르라`를 보내고 하루 뒤 다시 본다(그룹 유지, 영주가 따라옴). 반드시 군대를 그룹에 넣어 두고 본다: 수정 전 게임 관찰(`build\final2\logs\G2_obs.md` 357·369행)은 '기록 남음'까지만 보았는데, 기록은 `omcs_validate`의 3부(`omcs_core.py:114~121`)가 비운 것을 같은 호출 안에서 다시 이어 결함이 있어도 남아 보인다. 결함이 드러나는 것은 그룹(-1)과 명령·깃발 표시가 비워지는 쪽이다.
- 세이브·번호: 새 레코드 없음. 파티 슬롯 903~905를 새로 쓴다(영주 파티에만). 옛 세이브에서 903~905는 0이라 '명령 없음'으로 읽히고 `dpl_order_ai`는 아무것도 하지 않는다(지금의 명령 없는 영주와 같다).
  - 옛 번호에 남는 값: 저장할 때 진행 중이던 전령 명령은 한 번 풀린다(다시 내리면 된다). 보통 영주 파티의 900(0~3)·901(거점 번호 또는 -1)·902(끝 시각)는 읽는 곳이 없어진다(OMCS는 군대 파티의 900·901만, OSO는 요새 파티 `p_snake_stronghold`의 902만 읽는다, `oso_patch.py:529~537`).
  - 지휘관 영주 파티의 900이 0이나 1~3으로 저장돼 있으면 불러온 뒤 첫 `omcs_validate`가 한 번 비우고 다시 잇는다(지금은 날마다 일어나는 일의 마지막 한 번). 그 뒤로는 유지된다.
  - 901에 남은 거점 번호는 `omcs_pb_end`가 `지금 시각 - 값`이 -1~0일 때만 합류로 읽고 0으로 지운다(`omcs_growth.py:72~74`). 대상은 군대 기록에 이어진 파티뿐이고, 게임 시각(시간 단위)이 거점 번호와 1 안으로 맞는 것은 새 게임 초반 며칠뿐이다.

### X-C02 (중) 전령의 대상 거점 슬롯 901이 OMCS 전투 합류 시각과 겹친다

- 묶음: 코드
- 원장·시나리오: `DPL-L13`, `X-G02`
- 지금: OMCS는 `let_nearby_parties_join_current_battle`의 아군 합류 갈래에서 합류한 **모든** 파티의 901에 `지금 시각 + 1`을 쓴다(`omcs_growth.py:13`, `:126~131`). 외교 전령은 같은 901에 대상 거점을 두고(`dpl_treaty.py:160`), `거점으로`·`순찰` 명령의 영주 AI 결정이 그 값을 목적지로 쓴다(`dpl_treaty.py:167~168`). 명령을 받은 영주가 72시간 안에 플레이어 전투에 합류하면 목적지가 시각 값(파티 번호로 읽힘)이 된다. 거꾸로 전령이 군대 파티의 901에 쓴 거점 번호는 `omcs_pb_end`가 합류 시각으로 읽을 수 있다(`omcs_growth.py:72`).
- 증거: `xc01.py` 출력 `X-C02 명령 뒤 {900: 2, 901: 40, 902: 2472} 거점 40`, `X-C02 합류 시각이 901을 덮은 뒤 AI 결정 reg0, reg1 = 7 2401 (기대 7, 40 )`.
- 바라는 동작: `가까운 거점으로`·`거점 주변 순찰` 명령을 받은 영주가 플레이어 전투에 합류한 뒤에도 명령받은 거점으로 간다.
- 방법: `X-C01`의 번호 옮기기(대상 거점 = 904)로 함께 풀린다. 따로 고칠 코드는 없다. `omcs_growth.join_hook`은 그대로 둔다(합류한 모든 파티에 쓰는 것은 OMCS 전투 정산의 설계다).
- 미치는 곳: `X-C01`과 같다. 건드리지 말 곳: `omcs_growth.py:72~74`·`:131`.
- 통과 조건: `test_dpl.py`의 `orders` 끝, `X-C01`의 두 단정 **바로 뒤**에 단정 `전령 대상 거점이 전투 합류 시각에 덮이지 않음`을 더한다(부대는 `X-C01`의 준비가 다시 이어 둔 상태다). `sl.clear()`, `vm.run('dpl_order', t, 2)`(`거점으로`, 대상 거점 `g.c0`), `sl[901] = vm.hours + 1`(OMCS 전투 합류 시각 자리, `omcs_growth.JOIN_SLOT`), `vm.run('npc_decision_checklist_party_ai', t)` → `(vm.regs[0], vm.regs[1]) == (7, g.c0)`. 지금 코드에서는 `reg1`이 `vm.hours + 1`이라 거짓이다. `orders` 뒤에 도는 시험 함수는 모두 `W(vm)`으로 해석기를 새로 비우므로(`test_dfes.py:119`) 뒤처리는 필요 없다.
- 게임 확인: `X-G02`. 자기 나라 영주에게 `가까운 거점으로`를 내리고 72시간 안에 그 영주가 플레이어 전투에 합류하게 한 뒤, 전투가 끝나고 영주가 그 거점으로 가는지 본다. 수정 전에는 `fin2a`에 영주가 없어 빈 상태만 보았다(`G2_obs.md` 187행).
- 세이브·번호: `X-C01`과 같다.

### X-T01 (중) 20단계에 파티 슬롯 겹침 검사와 시험이 없다

- 묶음: 코드
- 원장·시나리오: `DPL-L13`, 없음
- 지금: `SLOT_RESERVED`는 10단계 재배정이 그 번호를 고르지 않게 할 뿐이다(`port_features.py:49`, 쓰는 곳 `:643`). 20단계 입력 검사는 병종·변수 수와 스크립트 이름만 본다(`dpl_patch.py:42~51`). 22단계만 입력 전체에서 자기 슬롯을 찾는다(`sai_patch.py:562~581`). `test_dpl.py`의 전령 시험은 빈 파티(`slots={}`)로만 돈다(`:590`). `X-C01`·`X-C02`가 시험을 통과한 채 남은 까닭이다.
- 증거: `xt01.py` 출력 `base19 파티 슬롯 700 이상 [790, 791, 792, 900, 901, 902, 2320] / 전령 슬롯 [900, 901, 902] 과 겹침 [900, 901, 902]`. 20단계 입력이 이미 쓰는 번호인데 빌드가 멈추지 않는다. (2320은 `port_features.slot_usage_text`가 보수적으로 잡는 값이고 토큰 단위로 센 `pslots.py`에는 없다. 903~905와 무관하다.)
- 바라는 동작: 사용자에게 보이는 변화는 없다. 20단계가 쓰려는 파티 슬롯을 앞 단계가 이미 쓰면 빌드가 멈추고, 단위끼리 예약 번호가 겹치면 시험이 실패한다.
- 방법:
  1. `tools/wbmerge/dpl_patch.py`의 입력 검사(`:44~45` 뒤)에 더한다: `pf.slot_usage_text(src)['p']`와 `set(range(DD.ORDER_SLOT, DD.ORDER_SLOT + 3))`의 교집합이 비어 있지 않으면 `PortError(f'파티 슬롯 {겹친 번호}을 입력이 이미 쓴다: dpl_data.ORDER_SLOT을 옮길 것')`. `import port_features as pf`를 더한다(`test_sai.py:25`가 같은 방식으로 쓴다).
  2. `tools/wbmerge/test_dpl.py`에 시험 함수 `slots(tmp)`를 더하고 `main`의 `files(SRC, out)`(`:988`) 바로 뒤에서 `slots(tmp)`로 부른다(`tmp`는 `main`이 만든 임시 폴더 `:984`). 해석기를 쓰지 않으므로 앞뒤 시험의 상태와 얽히지 않는다. 가져오기에 `import omcs_core`, `import omcs_growth`, `import oso_const`, `import port_features as pf`를 더한다(넷 다 생성기 모듈이라 명령행 인자를 읽지 않는다).
     - (가) `omcs_core.BORN_SLOT`, `omcs_growth.JOIN_SLOT`, `oso_const.CKO_GEM_SLOT`, `range(DD.ORDER_SLOT, DD.ORDER_SLOT + 3)`이 서로 겹치지 않고 모두 `pf.SLOT_RESERVED['p']`에 들어 있다.
     - (나) `pf.slot_usage_text(SRC)['p']`에 전령 슬롯 셋이 없다.
     - (다) `old = DD.ORDER_SLOT`, `DD.ORDER_SLOT = 900`으로 바꾸고 `try:` 안에서 `P.build(SRC, os.path.join(tmp, 'slot'))`가 `PortError`로 멈추는지 본다(멈추지 않으면 `check(False, '겹치는 전령 슬롯을 거부해야 함')`). `finally:`에서 `DD.ORDER_SLOT = old`로 되돌린다(되돌리지 않으면 뒤의 해석기 시험 `orders`가 900을 쓴다). 검사는 출력 폴더를 만들기 전(`dpl_patch.py:52` 앞)에 멈추므로 `tmp/slot`은 생기지 않는다. 꼴은 `main`의 `거부해야 하는 입력` 반복(`:993~998`)과 같다.
  3. 빈 파티가 아닌 경우의 전령 시험은 `X-C01`·`X-C02`의 통과 조건에 적은 두 단정이다.
  - 20단계 뒤의 단계(21~23)가 903~905를 쓰는 것은 이 검사가 잡지 못한다. 지금 21~23단계 생성기는 파티 슬롯 900번대를 쓰지 않는다(파티 슬롯 연산은 `nfr_logic.py`의 슬롯 0 읽기 하나뿐). 22단계의 에이전트·팀 슬롯 겹침 검사를 화면·메뉴·트리거·대화까지 넓히는 일은 SAI 단위의 `CA-05`가, 읽지 못한 템플릿에서 멈추게 하는 일은 `SAI-C10`이 맡는다(`docs/final2/work/FINDINGS.md:311`). 이 항목은 `sai_patch.py:562~581`을 고치지 않는다.
  - 병종 슬롯은 넣지 않는다: 외교가 기존 병종에 쓰는 병종 슬롯은 원본과 같은 뜻의 2·8·10·12·30~34·38·154뿐이고(`build\final2\g1b\scratch\X\slotsum_out.txt`의 `dpl` 줄), 나머지는 목록 끝의 새 보관 병종 `trp_dpl_store`의 것이다.
- 미치는 곳: 함께 고칠 곳 `dpl_patch.py:18~29`(가져오기)·`:44~45` 뒤, `test_dpl.py`(새 함수, `main` `:987~988`). 건드리지 말 곳 `sai_patch.py:562~581`, `port_features.py:119~133`(`slot_usage_text` 본문).
  - 같은 파일: `dpl_patch.py`와 `test_dpl.py`는 뒤 차례인 DPL 단위 항목들(화면·메뉴 줄, 시험)이 고친다. 입력 검사 줄과 `slots` 함수는 겹치지 않는다. 이 묶음 안의 순서는 `X-C01` 뒤(900인 채로 이 검사를 넣으면 기준 입력에서 빌드가 멈춘다).
- 통과 조건: `test_dpl.py`의 `slots`가 단정하는 위 (가)·(나)·(다). 묶음(`X-C01`·`X-C02`·`X-T01`)을 적용하기 전 코드에 이 시험만 더하면 (가)가 거짓(900~902가 OMCS·OSO와 겹침), (나)도 거짓(20단계 입력 `base19`가 900~902를 이미 쓴다), (다)도 검사가 없어 `PortError`가 나지 않아 거짓이다. `X-C01`만 적용하고 방법 1을 빼먹으면 (가)·(나)는 참이 되고 (다)만 거짓으로 남는다.
- 게임 확인: 없음
- 세이브·번호: 새 레코드 없음. 빌드 검사와 시험만 더한다.

### X-C03 (중) 외교 규칙 P1~P4와 예비 영주 보충은 DFES가 켜져 있고 두 쪽이 모두 국가일 때만 (U2)

- 묶음: 코드
- 원장·시나리오: `DPL-L18`~`DPL-L21`, `DPL-L25`. `X-G03`, `DPL-G22`
- 지금:
  - `dpl_rules`(`dpl_treaty.py:78~90`)는 `dfes_on`을 보지 않는다. 부르는 곳은 `dpl_daily`(`dpl_treaty.py:104`, 문은 `dpl_ver >= 1`)와 `dpl_found`(`dpl_dfes.py:194`)다.
  - P4(`dpl_treaty.py:87~89`)는 바클레이·멜리틴과 다른 DFES 세력 12개의 관계가 -30보다 좋으면, 둘 다 국가일 때는 선전포고하고 **아니면 관계를 -30으로 쓴다**. DFES를 켠 적 없는 세이브에서도 날마다 돈다. `dfes_data.py:56`의 주석 '게임 중 이 관계를 바꾸는 것은 DFES 국가의 외교뿐이다'와 어긋난다.
  - P1(`:78~80`)·P2(`:81`)·P3(`:82~86`)은 이미 양쪽이 국가(또는 왕국)일 때만 돌지만 `dfes_on`은 보지 않는다.
  - 예비 영주 보충 `dpl_pool_day`(`dpl_dfes.py:159~165`)의 조건은 `dpl_pool 1`과 나라 상태 `NATION`뿐이다. `dpl_tick`이 `dpl_ver >= 1`이면 24시간마다 부르고(`dpl_dfes.py:196~198`), `dfes_tick`은 `dfes_ver >= 1`이면 `dfes_on`과 무관하게 `dpl_tick`까지 간다(`dfes_state.py:193~196`, `dpl_dfes.py:99`).
  - 강화 금지 판정 `dpl_nopeace`(`dpl_dfes.py:130~134`)도 `dfes_on`을 보지 않는다.
- 증거: `xc03.py` 출력 넷. `(가) dfes_on 0, 국가 0: 바클레이-농민 반란군 관계 0 → -30 전쟁 호출 []`, `(나) dfes_on 0, 이단자 국가: P3 선전포고 [(41, 15)]`, `(나) dfes_on 0: dpl_nopeace(이단자, 왕국 1) reg0 = 1`, `(다) dfes_on 0, 자투 국가: 영주 수 7 → 8`. `dfes_on` 1에서 한쪽이 국가가 아닐 때의 -30은 지금 시험이 기대로 단정한다(`test_dpl.py:387`).
- 바라는 동작: DFES를 끈 세이브에서는 날이 지나도 바클레이·멜리틴과 중립 세력의 관계가 바뀌지 않고, 규칙에 따른 선전포고·동맹 맞춤·강화 금지·예비 영주 임명이 일어나지 않는다. DFES를 켠 세이브에서도 P4는 두 쪽이 모두 국가일 때만 선전포고하고, 국가가 아닌 세력과의 관계는 건드리지 않는다.
- 방법:
  1. `dpl_treaty.py:90`을 `B['dpl_rules'] = iff('eq dfes_on 1', *p1, *p2, *p3, *p4)`로 바꾼다. 부르는 두 곳을 한 번에 덮는다.
  2. P4(`dpl_treaty.py:87~89`)에서 `tri([...국가 둘..., 전쟁], [set_relation ... -30])`의 둘째 갈래를 없앤다: `iff(*nation(fac(e)), *nation(fac(k)), f'store_relation :l1 {fac(e)} {fac(k)}', 'gt :l1 -30', *war(fac(e), fac(k)))`. 둘 다 국가이고 관계가 -30보다 좋을 때의 선전포고는 그대로다.
  3. `dpl_dfes.py:160`의 조건 머리를 `'eq dpl_pool 1', 'eq dfes_on 1', f'eq :l5 {D.NATION}', …`으로 바꾼다. 다음 보충일 칸(`:161`)도 꺼져 있는 동안에는 밀리지 않는다.
  4. `dpl_nopeace`(`dpl_dfes.py:130~134`)의 판정 셋(`:131~133`)을 `iff('eq dfes_on 1', …)`로 감싼다. 꺼져 있으면 `reg0 = 0`. 까닭: P2·P3의 '강화하지 않음'도 그 규칙의 일부라 '규칙은 돌지 않는다'에 든다. U2의 문구는 'P1~P4와 예비 영주 보충'이고 이 스크립트 이름은 거기 없으므로, 이 줄은 U2의 '규칙은 돌지 않는다'를 강화 금지 판정까지로 읽은 것이다. DFES 자체의 강화 금지(`dfes_power.py:49`)는 `dfes_on`을 보지 않으며 이 항목에서 바꾸지 않는다.
  5. `dpl_prio`·`dpl_chance`(`dpl_dfes.py:122~127`)는 고치지 않는다. 부르는 곳이 `dfes_aim`(`dfes_state.py:194`에서 `dfes_on 1` 아래)과 `dfes_order`(`dfes_power.py:25~26`, `dfes_on` 문)뿐이라 이미 켜져 있을 때만 돈다.
  - 상태를 담는 곳: 새 변수 없음. 있는 변수 `dfes_on`(18단계)을 읽는다.
- 미치는 곳:
  - 함께 고칠 곳(코드): `dpl_treaty.py:87~90`, `dpl_dfes.py:130~134`·`:160`.
  - 함께 고칠 곳(시험): `test_dpl.py:387`의 `all(vm.relation[(B, f)] == -30 for f in others …)`은 새 동작과 반대다. `-30`을 `0`으로 바꾼다(국가가 아닌 상대와의 관계가 `:383`이 둔 처음 값 0 그대로. `(B, J) in vm.wars()`와 `… myst … == -50`은 그대로). `:388`(`P4 멜리틴도`)은 이 항목에서 고치지 않는다: 고친 뒤에는 `(M, J)`가 `vm.relation`에 없어 조건식의 `else True` 쪽으로 통과한다(뒤 차례 `DPL-T03`이 그 줄을 고친다).
  - 함께 고칠 곳(문서): `docs/dpl/README.md:60` 'P4 원정대: 바클레이·멜리틴은 모든 중립 세력과 관계를 -30 이하로 두고'를 '바클레이·멜리틴과 다른 DFES 세력이 둘 다 국가이고 관계가 -30보다 좋으면 선전포고하고'로, `:56` '**규칙**(설정 화면에서 하나씩 끔)'에 'DFES를 끄면 모두 돌지 않음'을, `:55` 예비 영주 줄에 'DFES가 켜져 있을 때만'을 더한다.
  - 건드리지 말 곳: 규칙 화면의 P4 줄 문구 `dpl_data.py:62` '원정대: 바클레이, 멜리틴은 중립 세력을 먼저 침'(공격 목표 우선은 그대로다), `docs/FEATURES.md:271`(같은 문구), `dpl_dfes.py:95`(`dfes_nopeace` 끝의 호출), `dfes_power.py:49`(`dfes_nopeace`의 DFES 자체 판정), `dpl_dfes.py:196~198`(`dpl_tick`).
  - 같은 파일: `dpl_treaty.py`·`dpl_dfes.py`·`test_dpl.py`는 뒤 차례인 DPL 단위의 `DPL-C04`(P4를 강화 금지에 넣기: `dpl_dfes.py:130~134`도 고침), `DPL-C10`(`war()`), `DPL-C07`, `V055`, `DPL-T03`도 고친다. 이 항목이 먼저다(`dpl_rules`·P4·`dpl_nopeace`의 바깥 조건). `DPL-C04`는 그 뒤에 P4 쌍을 `dpl_nopeace`의 `dfes_on` 조건 **안**에 더한다.
- 통과 조건: `test_dpl.py`에 더하거나 고치는 단정 넷(모두 지금 코드에서 거짓)과, 고친 뒤 `py -I -X utf8 tools\wbmerge\test_dpl.py build\final2\base\base19 < /dev/null`의 끝 줄이 `기능 시험 통과`인 것(끝의 `dfes_again`은 규칙·보충을 끄고 DFES 시험을 다시 돌리므로 그대로 통과해야 한다).
  - `rules` 끝(`:388` 뒤)에 새 묶음. `:388` 자리에는 앞 P4 사례의 상태가 남아 있어(`g.rules(p4=1)`로 `dpl_p3`이 0, `vm.asked`에 `(B, J)` 전쟁 호출) 그대로 덧붙이면 고치기 전에도 P3 선전포고가 없고 고친 뒤에도 `vm.wars()`가 비지 않는다. 반드시 새 세계로 시작한다: `g = W(vm)`(해석기를 비우고 `dfes_on`을 1로 둔다, `test_dfes.py:119`·`:148`), `g.rules(p3=1, p4=1)`, `vm.s('dfes_on', 0)`, `E = g.nation(DD.KEY['heretic'])`, `for k in g.K: g.rel(E, k, 0)`, `Bc, R = g.F(DD.KEY['barclay']), g.F(DD.KEY['rebel'])`, `g.rel(Bc, R, 0)`, `vm.run('dpl_daily', 1)` → `vm.wars() == []`이고 `vm.relation[(Bc, R)] == 0`(`DFES 꺼짐: 규칙이 돌지 않음`). 지금은 `vm.wars()`가 `[(41, 15)]`, 관계가 -30이다. 끝에 `vm.s('dfes_on', 1)`.
  - `rules`의 `:387`: 위 '함께 고칠 곳(시험)'대로 `-30`을 `0`으로 바꾼 단정(`dfes_on` 1, 바클레이가 국가이고 상대가 국가가 아닐 때 관계 0 그대로). 지금 코드에서는 -30이라 거짓. 새 단정을 따로 두지 않는다.
  - `gates` 끝(`:417` 뒤): `g.rules(p3=1)`, `vm.s('dfes_on', 0)`, `vm.run('dpl_nopeace', E, K1)` → `vm.regs[0] == 0`(`DFES 꺼짐: 강화 금지 없음`). 지금은 1(같은 인자의 `dfes_on` 1 사례 `:396`은 1을 기대하고 그대로 둔다). 바로 뒤에 `vm.s('dfes_on', 1)`.
  - `pool`의 `n0 = lords()`(`:627`) 바로 뒤, 보충 반복(`:630`) 앞: `d0 = vm.tslots[(S0, DD.POOL_DAY + k)]`, `vm.s('dfes_on', 0)`, `vm.day += 5`, `vm.run('dpl_pool_day', k)` → `lords() == n0`이고 `vm.tslots[(S0, DD.POOL_DAY + k)] == d0`(`DFES 꺼짐: 예비 영주 보충 없음, 다음 보충일도 그대로`). 지금은 영주 수가 하나 는다(기준 빌드 20단계 출력에서 7 → 8). 바로 뒤에 `vm.day -= 5`, `vm.s('dfes_on', 1)`로 되돌려야 뒤의 `보충 간격` 단정(`:637`)이 그대로 돈다. 이 자리여야 하는 까닭: 반복이 끝난 뒤(`:636`)에는 영주 수가 목표에 차 있어 고치기 전에도 보충이 없다.
- 게임 확인: `X-G03`. DFES를 켠 적 없는 새 게임에서 이틀을 보낸 뒤 바클레이 부대와 다른 중립 세력 부대(무법 기사·반스케리 해적 등)가 마주쳐도 싸우지 않는지 본다(세력 간 관계는 `세력 관계` 보고에 나오지 않는다, `G2_obs.md` 436·447행). `DPL-G15`(DFES 켬, 바클레이 건국)에서는 바클레이가 다른 DFES 국가에 선전포고하는 기록 줄을 본다.
- 세이브·번호: 새 레코드 없음. 옛 세이브에서 P4가 이미 -30으로 바꿔 놓은 관계는 그대로 남는다(처음 관계로 되돌리는 것은 U2에 없는 새 동작이라 넣지 않는다). `dfes_on`이 0인 옛 세이브는 불러온 날부터 규칙·보충이 멈춘다. `dfes_on`이 1인 옛 세이브는 P4의 관계 맞춤만 멈춘다.

### X-C04 (하) NFR 점수 알림이 호출자의 문자열 1·2와 reg0~2를 덮는다

- 묶음: 코드
- 원장·시나리오: `NFR-L15`, `X-G04`
- 지금: `fail_quest`·`finish_quest` 머리에 낀 `nfr_quest`(`nfr_patch.py:41~42`)는 의뢰인이 국가의 영주이면 `nfr_add`를 부르고(`nfr_logic.py:171~174`), `nfr_add`는 세력 이름을 문자열 1에, 지위 이름을 문자열 2에 넣고 `reg1`·`reg2`를 알림 값으로 쓴다(`nfr_logic.py:163~169`, 문구 `:196~197`). 앞의 `dfes_of_fac`·`nfr_can`은 `reg0~2`를 쓴다(`:154~157`). 원본 `menu_collect_taxes_failed` 머리는 문자열 1에 의뢰 영주 이름을 넣은 **뒤** `fail_quest`를 부르고 메뉴 글이 `{s1}`을 쓴다(끝 모듈 `menus.txt:345`: 머리 연산 3 `str_store_troop_name 1`, 5 `call_script fail_quest`, 글 `…{s1}_won't_be_happy…`). 국가 영주가 준 세금 징수 퀘스트에서 폭동으로 실패하면 영주 이름 자리에 세력 이름이 나온다.
- 증거: `xc04.py` 출력 `켜짐 nfr_quest(실패): reg0~2 = 3, 5, 95 / s1 = 'fac_singalians' / s2 = '전사'`(부르기 전 값은 `reg0~2 = 111, 222, 333`, `s1 = '의뢰 영주 이름'`, `s2 = '둘째 문자열'`). `nfr_gift`·`nfr_battle`도 같다: `켜짐 nfr_gift 3000: reg0~2 = 4, 3, 103 / s1 = 'fac_singalians'`, `켜짐 nfr_battle 1: reg0~2 = -1, 4, 104 / s1 = 'fac_singalians'`.
- 바라는 동작: 국가 영주가 준 세금 징수 퀘스트의 실패 메뉴 글에 의뢰한 영주의 이름이 나온다. 지위 점수 알림 줄과 지위 변경 알림 창의 글은 지금과 같다.
- 방법: 문자열은 다른 번호를 쓰고 `reg`는 보관했다 되돌린다.
  1. `nfr_logic.py:139` `BOX = 100` 옆에 `S_FAC, S_RANK = 101, 102`를 둔다. `nfr_add`의 `str_store_faction_name 1 :l7` 두 곳(`:163`, `:168`)을 `str_store_faction_name {S_FAC} :l7`로, `rank_name(':l8', 2)`(`:169`)를 `rank_name(':l8', S_RANK)`로 바꾼다.
  2. 문구(`nfr_logic.py:196~197`)의 `pts_up`·`pts_down`·`rank_new`에서 `{s1}`을 `{s101}`로, `rank_new`의 `{s2}`를 `{s102}`로 바꾼다(보이는 글은 같다. 한글 2,350자와 ASCII만 쓴다).
  3. `nfr_quest`(`:171~174`)·`nfr_gift`(`:186~187`)는 매개변수를 읽은 바로 뒤부터 끝까지를 `iff('eq nfr_off 0', 'assign :l80 reg0', 'assign :l81 reg1', 'assign :l82 reg2', …기존 본문…, 'assign reg0 :l80', 'assign reg1 :l81', 'assign reg2 :l82')`로 감싼다(`eq nfr_off 0`은 `X-C06`). 기존 본문의 `iff(...)`는 그 안에 그대로 두므로 안쪽 조건이 실패해도 되돌리기 줄은 돈다(`games/mount-blade-warband.md:187`의 엔진 동작).
  4. `nfr_battle`(`:176~184`)은 둘째 `iff`의 조건 셋(`eq :l4 1`, `eq nfr_off 0`, `ge g_enemy_party 0`) 바로 뒤에 보관 세 줄을, 그 `iff`의 끝(`loop` 뒤)에 되돌리기 세 줄을 둔다.
  5. `nfr_pick`(`:49~54`)은 그대로 둔다. `reg0`은 돌려주는 값이고 `reg1`·`reg2`·문자열은 쓰지 않는다(`xc04.py` 출력 `켜짐 nfr_pick: reg0~2 = 237, 222, 333 / s1 = '의뢰 영주 이름'`).
  - 다른 번호를 고른 까닭: 보관·복원(`str_store_string_reg`)도 빈 문자열 칸 둘이 필요하고 연산이 더 늘며, 시험 해석기(`test_dfes.VM`)에 그 연산이 없다. 번호를 바꾸면 호출자의 문자열을 아예 건드리지 않는다.
  - 알림을 띄운 뒤 `reg`를 되돌려도 되는 까닭: `display_message`는 부를 때 글을 완성하고, 알림 창 문장은 `str_store_string 100 …`으로 그 자리에서 완성된다(`nfr_logic.py:169`, `docs/TROUBLESHOOTING.md:357`).
  - 101·102가 비어 있는지: 기준 빌드 끝 모듈이 쓰는 문자열 칸은 0~68, 70, 72, 100이다(`sregs.py build/final2/base/module tools/wbmerge` 출력. 150은 대화 줄 머리의 숫자가 잡힌 것임을 `sreg150.py`로 확인). `tools/` 생성기에 101·102를 쓰는 곳은 없다. 100은 게임에서 확인된 번호다(`docs/TROUBLESHOOTING.md:357` '원본·다른 모드는 s72 위를 쓰지 않는다').
  - 지역 변수 `:l80~:l82`: 세 스크립트가 쓰는 것은 `:l0~:l11`과 칸 주소용 `:l90~:l92`다(`nfr_logic.py:1`).
- 미치는 곳:
  - 함께 고칠 곳: `nfr_logic.py:139`, `:160~169`, `:171~174`, `:176~184`, `:186~187`, `:196~197`.
  - 건드리지 말 곳: `nfr_can`(`:154~157`, 화면이 `reg0~2`를 돌려받는다), `nfr_patch.py:36~45`의 갈고리 줄(`dpl_gift` 끝의 `reg0` 보존 `:38` 포함. `test_nfr.py:813~828`이 줄 그대로를 단정한다. 이 항목에서는 고치지 않는다. 뒤에 NFR 단위의 `NFR-C01`·`NFR-C02`가 `finish_quest` 머리 줄 `:41`을 바꾸고 `finish_quest_simple`·`end_quest`·`abort_quest` 갈고리를 더하면서 그 단정도 함께 고친다. `fail_quest` 머리 줄 `:42`는 끝까지 그대로다), `nfr_patch.py:32`의 메뉴 글 `'{s1} 병영 …'`(메뉴 조건이 직접 채우는 문자열 1, `test_nfr.py:486`), `docs/nfr/NFR_PLAN.md:115`(계획 기록).
  - 같은 파일: `nfr_logic.py`는 `X-C06`·`X-T02`(이 항목과 한 번에), NFR 단위의 `NFR-C01`·`NFR-C02`(퀘스트 갈고리 자리를 늘림. `nfr_patch.HEAD` 쪽), `V058`(`nfr_logic.py:85~92`), `NFR-X01`(`:4`)이 고친다. 보존을 갈고리 자리가 아니라 스크립트 안에 두었으므로 `NFR-C01`·`NFR-C02`가 호출 자리를 더해도 그대로 듣는다. 적용 순서: 이 항목(`X-C04`·`X-C06`·`X-T02`)이 먼저, NFR 단위 항목이 그 뒤다(NFR 항목은 이 항목이 고친 `nfr_quest`를 바로 부르고, 알림 창 문자열은 101·102를 비켜 103부터 쓴다).
- 통과 조건: `X-T02`의 시험(지금 코드에서 거짓). 요점은 의뢰인이 국가 영주인 퀘스트에서 `vm.run('nfr_quest', q, -1)` 앞뒤의 `vm.strs[1]`·`vm.strs[2]`·`vm.regs[0~2]`가 같고, `vm.msgs[-1]`이 세력 이름으로 시작하는 것.
- 게임 확인: `X-G04`. 국가 영주에게서 세금 징수 퀘스트를 받아 폭동으로 실패한 뒤 실패 메뉴 글의 이름이 의뢰한 영주인지 본다. 같은 실행에서 왼쪽 아래 알림 줄 `<세력 이름> 지위 점수 -5 (합계 …)`에 세력 이름이 비지 않고 나오는지 반드시 본다(문자열 칸 101·102를 게임에서 쓰는 것은 처음이다. 이름이 비면 수정 세션은 멈추고 보고한다). 지위가 바뀔 때의 알림 창 글도 한 번 본다(`NFR-G31`과 같은 실행).
- 세이브·번호: 새 레코드 없음(빠른 문자열 3개의 글만 바뀌고 수·순서는 그대로). 문자열 칸과 지역 변수는 세이브에 남지 않는다.

### X-C06 (하) NFR을 꺼도 갈고리가 reg0~2를 덮는다

- 묶음: 코드
- 원장·시나리오: `NFR-L30`, 없음
- 지금: `nfr_quest`(`nfr_logic.py:171~174`)와 `nfr_gift`(`:186~187`)는 `nfr_off`를 보지 않고 `dfes_of_fac`(→ `reg0`)를 부르고, 국가 세력이면 `nfr_add` → `nfr_can`이 `reg0~2`를 쓴 뒤에야 `nfr_off`에서 멈춘다(`:155`, `:160~161`). `nfr_pick`(`:50`)과 `nfr_battle`(`:178`)은 머리에서 `nfr_off`를 본다. 지금 끝 모듈에서 이 값을 다시 쓰기 전에 읽는 호출자는 G1b 조사에서 찾지 못했다(호출 뒤 15연산, 대화 다음 줄 글, 메뉴 글을 본 결과. `docs/final2/work/FINDINGS.md:282`).
- 증거: `xc04.py` 출력 `꺼짐 nfr_quest(실패): reg0~2 = 1, 20, 0`, `꺼짐 nfr_gift 3000: reg0~2 = 1, 20, 0`(부르기 전 111, 222, 333). `꺼짐 nfr_battle 1`은 `111, 222, 333` 그대로다.
- 바라는 동작: 사용자에게 보이는 변화는 없다. `중립 국가 기능`을 끄면 퀘스트·선물·기부 갈고리가 아무 값도 쓰지 않는다.
- 방법: `X-C04` 방법 3의 `iff('eq nfr_off 0', …)`가 이 항목이다. `nfr_quest`·`nfr_gift`에서 매개변수를 읽은 뒤의 모든 연산(`quest_get_slot`, `dfes_of_fac` 호출 포함)을 그 안에 둔다. `nfr_add`(`:161`)·`nfr_can`(`:155`)의 `nfr_off` 조건은 그대로 둔다(치트 화면 등 다른 길의 안전망).
- 미치는 곳: `X-C04`와 같다. 같은 파일: `X-C04`, `X-T02`.
- 통과 조건: `X-T02` 시험의 꺼짐 경우. `vm.s('nfr_off', 1)` 뒤 `nfr_quest`·`nfr_gift` 앞뒤 `vm.regs[0~2]`가 같다. 지금은 거짓(1, 20, 0).
- 게임 확인: 없음
- 세이브·번호: 새 레코드 없음.

### X-T02 (하) 갈고리가 호출자의 reg·문자열을 지키는지 보는 시험이 없다

- 묶음: 코드
- 원장·시나리오: `NFR-L15`·`NFR-L17`·`NFR-L30`, 없음
- 지금: `test_nfr.py`의 `points`는 `nfr_quest`·`nfr_gift`·`nfr_battle`의 점수만 보고(`:143~262`), `hooks`는 갈고리 줄이 제자리에 들어갔는지만 본다(`:811~828`). 앞뒤 레지스터·문자열을 비교하는 단정은 없다(`dpl_gift` 쪽 `reg0` 보존은 코드 `nfr_patch.py:38`에만 있다).
- 증거: `xc04.py` 출력 8줄(켜짐·꺼짐 x `nfr_quest`·`nfr_gift`·`nfr_battle`·`nfr_pick`). 지금 시험 281건은 이 덮기가 있어도 모두 통과한다.
- 바라는 동작: 사용자에게 보이는 변화는 없다. 갈고리가 호출자의 값을 덮으면 시험이 실패한다.
- 방법: `tools/wbmerge/test_nfr.py`에 시험 함수 `keep(out)`을 더하고 `main`의 `points(out)`(`:929`) 바로 뒤에서 `keep(out)`으로 부른다. `points`처럼 자기 해석기를 새로 만든다(`vm = VM(out)`, `g = W(vm)`). 앞 시험의 상태를 이어받지 않는다.
  - 준비(한 번): `k = NF.KEY['singal']`, `F = g.nation(k)`, `PFI = vm.N['fac'].index('fac_player_faction')`, `vm.relation[(F, PFI)] = vm.relation[(PFI, F)] = 20`, `vm.s('players_kingdom', 0)`, `vm.s('nfr_d_rel', 0)`. 의뢰 영주: `lord = vm.trp['trp_dfes_singal_1']`, `vm.fac_of[lord] = F`, `vm.tslots[(lord, 2)] = 2`, 퀘스트 `q = 5`, `vm.qslots[(q, 6)] = lord`. 적 부대: `K1 = vm.N['fac'].index('fac_kingdom_1')`, `ep = g.lord_party(-1, slot0=0, fac=K1)`, `vm.relation[(K1, F)] = vm.relation[(F, K1)] = -10`, `vm.s('g_enemy_party', ep)`, `vm.companions[vm.N['p'].index('p_total_enemy_casualties')] = 90`.
  - 경우마다 부르기 전에: `vm.s('nfr_off', <0 또는 1>)`, `vm.set_pts(k, 100, shown=4)`(점수 100, 알린 지위 4), `vm.hours += 1`(`nfr_battle`의 '같은 전투는 한 번만' 막이를 지나게), `vm.regs[0], vm.regs[1], vm.regs[2] = 111, 222, 333`, `vm.strs[1], vm.strs[2] = '의뢰 영주 이름', '둘째 문자열'`, `n = len(vm.msgs)`.
  - 켜짐(`nfr_off` 0): `nfr_quest q -1`, `nfr_quest q 100`, `nfr_gift F 3000`, `nfr_battle 1` 각각 뒤에 `reg0~2 == (111, 222, 333)`, `strs[1]`·`strs[2]`가 그대로이고, 점수 알림 줄이 하나 늘었으며 그 줄이 세력 이름(해석기에서는 `fac_singalians`)으로 시작한다.
  - 꺼짐(`nfr_off` 1): 같은 넷 뒤에 `reg0~2`·문자열이 그대로이고 알림 줄이 늘지 않는다.
  - `nfr_pick`(켜짐·꺼짐): `lp = g.lord_party(lord, slot0=13, fac=F)`, `vm.run('nfr_pick', lp, lord, 7)` 뒤 `reg1`·`reg2`·문자열이 그대로이고 `reg0`은 돌려준 틀 번호다(꺼짐이면 넣은 원래 틀 7).
  - 지위가 바뀌는 경우 하나(켜짐): `vm.set_pts(k, 29, shown=1)`, `vm.dialogs.clear()`, 레지스터·문자열을 위와 같이 둔 뒤 `vm.run('nfr_gift', F, 3000)`(+3 → 32점, 지위 2) → `len(vm.dialogs) == 1`이고 그 문장에 세력 이름(`fac_singalians`)과 지위 이름(`동지`)이 들어 있으며 `strs[1]`·`strs[2]`·`reg0~2`는 그대로다.
- 미치는 곳: `test_nfr.py`(새 함수와 `main`의 부르는 줄). 건드리지 말 곳: `hooks`(`:811~828`)의 줄 단정. 같은 파일: 뒤 차례인 NFR 단위의 `NFR-T01`(원본 퀘스트 길을 지나는 시험)이 `test_nfr.py`를 고친다. 이 항목이 먼저이고 함수가 달라 겹치지 않는다.
- 통과 조건: `py -I -X utf8 tools\wbmerge\test_nfr.py build\final2\base\base22 < /dev/null`에서 `keep`의 단정이 모두 통과하고 끝 줄이 `기능 시험 통과`. 묶음(`X-C04`·`X-C06`·`X-T02`)을 적용하기 전 코드에 이 시험만 더하면 켜짐 넷, 꺼짐의 `nfr_quest`·`nfr_gift`, 지위가 바뀌는 경우가 실패한다(레지스터가 `3, 5, 95` 따위로, 문자열 1이 세력 이름으로 바뀐다. 증거 칸의 출력과 같은 값).
- 게임 확인: 없음
- 세이브·번호: 새 레코드 없음.

### X-C05 (하) 병사 AI 주기 트리거가 배치 진입 전(`rtc_dep` 1)에 돌고, ④·⑤ 만료가 전장 지휘가 붙잡은 병사의 목적지를 지운다

- 묶음: 코드
- 원장·시나리오: `SAI-L19`, `RTC-L24`·`RTC-L31`. `SAI-G12`, `RTC-G29`
- 지금:
  - 22단계 주기 트리거의 공통 조건은 `READY = ['gt sai_lock_cm 0', '!eq rtc_dep 2']`다(`sai_patch.py:456`, 쓰는 곳 `:459~463`·`:465`·`:474`). 19단계가 원본 전술 트리거에 붙인 조건은 `DEP_GUARD = ['!eq rtc_dreq 2', '!is_between rtc_dep 1 3']`로 `rtc_dep` 1(배치를 고른 전투의 진입 전 3프레임, `rtc_patch.py:1161~1163`)도 막는다(`rtc_patch.py:258`).
  - ④ 거리 유지의 만료(`sai_patch.py:205`)와 ⑤ 교대 사격의 만료(`:240`)는 조건 없이 `agent_clear_scripted_mode`를 부른다. 물러나기를 시작할 때는 전장 지휘가 붙잡은 병사(에이전트 슬롯 1210이 0이 아님)를 빼지만(`:207`, `:242`), 물러난 **뒤** 2초 안에 그 대형을 끌어 붙잡으면(`rtc_patch.py:714`) 만료가 줄 자리 목적지를 지운다. 붙잡음 유지 트리거가 0.5초마다 다시 준다(`rtc_patch.py:670~680`, `:1174`).
- 증거: `xc05.py` 출력 `(가) rtc_dep 1: 주기 트리거 6개 조건 통과 = [True, True, True, True, True, True]`(`rtc_dep` 2에서는 모두 False), `(나) ④ 만료 뒤: 붙잡힌 병사의 지정 목적지 남음 = False / 풀린 병사 [10] / SL_KEEP 0`, `(나) ⑤ 만료 뒤: 지정 목적지 남음 = False / 풀린 병사 [30] / SL_ROT 0`.
- 바라는 동작: 배치를 고른 전투에서 배치 화면이 뜨기 전에 병사가 병사 AI로 움직이지 않는다. 전투 중 끌어 붙잡은 궁병 줄이 ④의 만료 때문에 잠깐 자리를 뜨지 않는다.
- 방법:
  1. `sai_patch.py:456`을 `READY = ['gt sai_lock_cm 0', '!is_between rtc_dep 1 3']`로 바꾸고 주석을 '전장 지휘 배치 대기·배치 중이 아닐 때'로 고친다. `rtc_dreq 2`는 넣지 않는다: 병사 AI 트리거(끝 모듈 `mst_lead_charge` 100~106번)는 전장 지휘 시작 트리거(76번, `rtc_dreq`를 `rtc_dep`으로 옮기고 0으로 지움 `rtc_patch.py:1128~1132`)보다 뒤라, 첫 프레임에도 `rtc_dep` 1을 본다.
  2. `sai_patch.py:205`의 `'agent_clear_scripted_mode :l0'`을 `*iff(f'agent_slot_eq :l0 {S_RTC_HOLD} 0', 'agent_clear_scripted_mode :l0')`로 바꾼다. 뒤의 `agent_set_slot :l0 {SL_KEEP} 0`은 조건 밖에 그대로 둔다(만료 표시는 늘 지운다).
  3. `sai_patch.py:240`의 `'agent_clear_scripted_mode :l0'`도 같은 꼴로 바꾼다(`SL_ROT` 지우기는 조건 밖). ⑤는 플레이어 팀이 아닌 팀만 다루고(`sai_patch.py:232`의 `!eq :l1 sai_pteam`) 전장 지휘는 플레이어 팀 병사만 붙잡으므로(`rtc_patch.py:557`의 `friend`, `:698`·`:708`, `:867~871`) 지금 호출 길로는 닿지 않는다. 시작 조건 `:242`와 맞추는 한 줄이다.
  - **범위(고치는 `agent_clear_scripted_mode`는 둘뿐이다)**: 이 항목은 `sai_patch.py`의 여섯 곳 가운데 ④ 만료 `:205`와 ⑤ 만료 `:240`만 고친다. ② 공성탑(`:404` 체력이 떨어진 병사를 미는 자리에서 뺌, `:415` 탑이 닿으면 모두 풂)과 ⑥ 공성 궁병(`:437` 수비 궁병 복귀 풀기, `:445` 공격측 엄호 풀기)의 넷은 **고치지 않는다**(조건을 붙이지 않는다).
    - ⑥ `:437`·`:445`: 순회 머리가 플레이어 팀을 뺀다(`:429`의 `!eq :l7 sai_pteam`, 시험 `test_sai.py:529~530` `⑥ 플레이어 팀 궁병은 건드리지 않음`). 붙잡힌 병사(플레이어 팀)는 이 줄에 닿지 않고, 두 줄이 지우는 것은 ⑥이 스스로 준 목적지(`SL_SARCH` 2·1)뿐이다.
    - ② `:404`: 지우는 것은 ②가 스스로 준 미는 자리 목적지(`:409`)다.
    - ② `:415`: 원본 `cf_siege_assign_men_to_belfry`의 같은 순회(탑이 닿으면 모든 에이전트의 지정 모드를 지움)를 그대로 옮긴 줄이다(`belfry.py` 출력: 원본 177번 연산과 `cf_sai_belfry` 376번 연산이 `try_for_agents :l10 | agent_clear_scripted_mode :l10`로 같다). 플레이어가 공성탑 전투의 공격측이고 대형을 붙잡아 두었다면 그 병사의 목적지도 이때 한 번 지워지고 붙잡음 유지 트리거가 0.5초 안에 다시 준다. 원본과 같은 동작이고 지적(`docs/final2/work/FINDINGS.md:281`)이 가리킨 줄(`:456`·`:205`·`:240`) 밖이라 이 항목에서 바꾸지 않는다.
    - 뒤 차례인 SAI 단위의 `SAI-C15`(`:240`의 같은 풀기 갈래에 슬롯 지우기를 더하고 `:415`를 고침)와 `SAI-N01`(`:445`를 고침)은 이 항목이 `:240`에 넣은 `iff(… S_RTC_HOLD 0, 'agent_clear_scripted_mode :l0')`를 그대로 두고 슬롯 지우기를 그 조건 **밖**에 둔다. `:415`·`:437`·`:445`에는 이 항목이 남기는 조건이 없다.
  - 상태를 담는 곳: 새 변수·슬롯 없음. 있는 `rtc_dep`(19단계 변수)과 에이전트 슬롯 1210(`S_RTC_HOLD`, `sai_patch.py:65` = `rtc_patch.SLOT_TK` `:280`)을 읽는다.
- 미치는 곳:
  - 함께 고칠 곳: `sai_patch.py:205`, `:240`, `:456`. 시험 `test_sai.py`의 `run_vm`(아래 통과 조건의 세 자리). `test_sai.py:236`은 `S.READY`를 기호로 써서 따라간다.
  - 함께 고칠 곳(문서): `docs/sai/SAI_04_IMPL_START.md:48`은 2026-12-08의 구현 시작 기록이라 원문 '전장 지휘 배치 중(`rtc_dep` 2)에는 병사 AI 트리거를 돌리지 않는다.'를 그대로 두고, 그 줄 끝에 ' (2026-12-12 덧붙임: 2차 최종 검수 `X-C05`로 배치 대기(`rtc_dep` 1)에도 돌리지 않게 했고, ④·⑤의 만료도 붙잡은 병사의 목적지를 지우지 않는다.)'를 덧붙인다.
  - 건드리지 말 곳: `rtc_patch.py:258`·`:1158~1163`·`:1172~1174`(19단계 조건), `sai_patch.py:207`·`:242`의 시작 조건, `:404`·`:415`·`:437`·`:445`의 `agent_clear_scripted_mode`(위 '범위').
  - 같은 파일: `sai_patch.py`·`test_sai.py`는 뒤 차례인 SAI 단위의 `SAI-C03`(⑤의 제외 조건 `:242` 근처와 성벽 공격 전투), `SAI-C15`(`:240`·`:415`), `SAI-N01`(`:445`), `SAI-C10`·`CA-05`(`:562~581`), `SAI-T02`(끝 트리거 조건의 글자 단정)도 고친다. 이 항목이 먼저다. SAI 단위 항목은 이 항목이 바꾼 `READY`(`'!is_between rtc_dep 1 3'`, `rtc_dep` 1에서 일곱 주기 조건이 모두 실패)와 `:205`·`:240`의 조건을 고치기 전 상태로 삼는다.
- 통과 조건: `test_sai.py`의 `run_vm`에 더할 단정 셋(모두 지금 코드에서 거짓)과, 고친 뒤 `py -I -X utf8 tools\wbmerge\test_sai.py build\final2\base\base21 < /dev/null`이 실패 없이 끝나는 것.
  - 트리거 조건: `:559`(`전장 지휘 배치 중에는 돌리지 않음`) 뒤, `:560`의 `g['rtc_dep'] = 0` 앞에 넣는다. 이 자리에는 `:556`이 둔 `g['g_option_routing'] = 1`이 남아 있어 사기 트리거 조건 `conds[6]`은 `rtc_dep`과 무관하게 이미 실패한다(`sai_patch.py:465`가 `eq g_option_routing 0`을 먼저 본다). 그래서 먼저 `g['g_option_routing'] = 0`으로 되돌린 뒤 `g['rtc_dep'] = 1` → `not any(vm.run_ok(c) for c in conds[1:7])`(`조건: 전장 지휘 배치 대기 중(rtc_dep 1)에는 사기 트리거까지 돌리지 않음`). 지금은 여섯 모두 True. 이어 `g['rtc_dep'] = 3` → `all(vm.run_ok(c) for c in conds[1:7])`(`조건: 배치가 끝난 뒤(rtc_dep 3)에는 돈다`, 지금도 참이고 고친 뒤에도 참이어야 한다). `:560` 뒤의 단정은 `g_option_routing`을 쓰지 않는다.
  - ④: ④ 묶음 끝(`:322` 뒤, `# ⑤` 주석 앞)에 넣는다. `:305` 바로 뒤에 넣으면 앞 단정이 남긴 `vm.cleared == [10]`이 그대로라(`run_script`는 이 목록을 비우지 않는다) 고친 뒤에도 실패하므로, 새 상태로 시작한다: `g = fresh(); vm.mult = 100`(`fresh`의 `vm.reset()`이 `aslot`과 `scripted`·`cleared`를 비운다, `test_rtc.py:101`·`:108`), `agent(vm, 10, 0, 0, 0, items=[BOW, SWORD], wield=BOW, ammo=10)`, `vm.aslot[(10, S.SL_KEEP)] = 3000`, `vm.aslot[(10, S.S_RTC_HOLD)] = 2`, `vm.scripted[10] = ((7.0, 7.0, 0.0), 'attack', 1)`, `vm.time = 3000`, `vm.run_script('sai_keep_tick')` → `10 in vm.scripted and vm.cleared == [] and vm.aslot[(10, S.SL_KEEP)] == 0`(`④ 만료: 전장 지휘가 붙잡은 병사의 목적지는 지우지 않음`). 지금은 `10 not in vm.scripted`, `cleared == [10]`.
  - ⑤: ⑤ 묶음 끝(`:365` 뒤, `# ⑦` 주석 앞)에 넣는다. 여기도 새 상태로: `g = fresh(); vm.mult = 100`, `agent(vm, 30, 1, 0, 0, items=[XBOW], wield=XBOW, ammo=5, div=3)`, `vm.aslot[(30, S.SL_ROT)] = 100`, `vm.aslot[(30, S.S_RTC_HOLD)] = 4`, `vm.scripted[30] = ((7.0, 7.0, 0.0), 'attack', 1)`, `vm.time = 1000`, `vm.run_script('sai_volley_tick')` → `30 in vm.scripted and vm.cleared == [] and vm.aslot[(30, S.SL_ROT)] == 0`(`⑤ 만료: 붙잡힌 병사의 목적지는 지우지 않음`). 지금은 `30 not in vm.scripted`, `cleared == [30]`.
- 게임 확인: `SAI-G12`·`RTC-G29`. 병사 AI를 켜고 `병력을 배치한 뒤 전투를 시작한다`로 들어가, 배치 화면이 뜨기 직전에 병사가 한 걸음 움직이는지와, 전투 중 적 보병이 다가와 궁병이 물러나기 시작한 순간 그 궁병 대형을 끌어 줄 세웠을 때 2초쯤 뒤 줄에서 빠져나갔다 돌아오는 병사가 있는지 본다. 기대: 둘 다 없음.
- 세이브·번호: 새 레코드 없음. 트리거 조건과 스크립트 본문만 바뀐다(트리거 수·순서 그대로). 전투 상태는 세이브에 남지 않는다.

## 2. 화면

없음. (`X-C04`는 문구의 문자열 칸 번호만 바꾸고 보이는 글은 같다.)

## 3. 문서

### X-D01 (하) 파티 슬롯 900~902 설명이 20단계가 같은 번호를 쓰기 전의 사실이다

- 묶음: 문서
- 원장·시나리오: `OSO2-L26`·`BLD-L07`, 없음
- 지금:
  - `tools/wbmerge/oso_const.py:245~246`: '2026-12-04 build\fin1의 모든 단계 txt에서 파티 상수 슬롯 902가 쓰이지 않음을 확인했다', 'OMCS 군대 파티 슬롯 900·901 … 다음 번호'. 20단계(2026-12-06)가 902를 전령 끝 시각으로 쓴 뒤로는 사실이 아니었다.
  - `tools/wbmerge/port_features.py:47`: 기준 빌드에서는 902와 900·901의 예약만 적혀 있었다. 지시서 1의 `X-C01`이 903~905를 더해 지시서 3 때에는 이미 맞다.
  - `docs/omcs/OMCS_04_BASE.md:36`: '파티 슬롯 900(모듈이 쓰는 최대 661과 겹치지 않음)'. 661은 원본의 최대이고 자체 모드는 790~792·900~902를 쓴다.
  - `HANDOFF.md:220`: '파티 슬롯 900~902'만 있고 어느 단위가 어느 번호를 쓰는지 없다.
- 증거: 위 네 줄과 기준 빌드의 `dpl_data.py:56~57`(`ORDER_SLOT = 900`, +1, +2. `X-C01` 뒤에는 903), `dfes_data.py:9~10`(거점 슬롯 790~792). 센 값은 `pslots.py build/final2/base/module 890 100000000` 출력(900: 스크립트 쓰기 6·읽기 1·견주기 1, 화면 읽기 1 / 901: 쓰기 3·읽기 3 / 902: 스크립트 쓰기 4·읽기 2, 화면 읽기 2)과 `build\final2\g1b\scratch\X\slotsum_out.txt:87~88`(`dpl × omcs: 900~901`, `dpl × oso: 902`).
- 바라는 동작: 세 문서·주석이 `X-C01`을 고친 뒤의 번호와 맞는다.
- 방법: 지시서 3에서 한다. 지시서 1의 `X-C01`은 이미 적용돼 있다.
  1. `oso_const.py:246` 끝에 '외교 전령은 903~905(dpl_data.ORDER_SLOT. 2026-12-06~12-11 빌드는 900~902를 함께 썼다, 2차 최종 검수 X-C01)'를 더한다. `:245`는 날짜가 적힌 확인 기록이라 그대로 둔다.
  2. `port_features.py:47` 주석은 지시서 1의 `X-C01` 방법 2가 이미 고쳤다. 이 항목에서는 고치지 않는다.
  3. `docs/omcs/OMCS_04_BASE.md:36`은 2026-11-30의 구현 기록이라 원문 '파티 슬롯 900(모듈이 쓰는 최대 661과 겹치지 않음).'을 그대로 두고, 그 칸의 끝('…선두가 맞으면 다시 잇는다' 뒤)에 ' (2026-12-12 덧붙임: 661은 원본 모듈의 상수 파티 슬롯 최대다. 자체 모드의 높은 번호는 DFES 790~792, OMCS 900·901, OSO 902, 외교 전령 903~905.)'를 덧붙인다.
  4. `HANDOFF.md:220`의 '파티 슬롯 900~902'를 '파티 슬롯 790~792(DFES 거점)·900(OMCS 군대를 만든 시각)·901(OMCS 전투 합류 시각 + 1)·902(OSO 지부 공사에 쓴 보석 수 + 1)·903~905(외교 전령의 명령·대상 거점·끝 시각)'로 바꾼다. 그 줄만 고치고 새 절은 쓰지 않는다.
- 미치는 곳: 함께 고칠 곳은 위 1·3·4의 세 줄. 사실이 맞아 건드리지 말 곳: `docs/omcs/OMCS_14_GROWTH.md:14`, `docs/omcs/OMCS_16_MANIFEST.md:51`(OMCS의 900·901), `docs/oso/OSO_11_SAVE_COMPATIBILITY.md:170`, `docs/oso/OSO_19_ORDERS.md:53`, `docs/TROUBLESHOOTING.md:106`·`:272`(OSO의 902).
  - 같은 줄: `HANDOFF.md:220`은 뒤 차례인 BLD 단위의 `BLD-D02`(같은 줄의 PCTF 슬롯 끝)도 고친다. 이 항목이 먼저 파티 슬롯 구절을 고치고, `BLD-D02`는 그 뒤에 같은 줄의 다른 구절만 고친다.
- 통과 조건: `git -C "E:/Toybox's/MBB Toybox" grep -c "903~905" -- HANDOFF.md docs/omcs/OMCS_04_BASE.md tools/wbmerge/oso_const.py`가 세 파일을 모두 찍고 수가 1 이상이다(지금은 세 파일 모두 0줄이라 아무것도 찍지 않는다. `port_features.py`는 `X-C01`이 이미 고쳐 이 조건에 넣지 않는다). `git -C "E:/Toybox's/MBB Toybox" grep -n "파티 슬롯 900~902" -- HANDOFF.md`가 0줄이다(지금 1줄). `git -C "E:/Toybox's/MBB Toybox" grep -c "모듈이 쓰는 최대 661과 겹치지 않음" -- docs/omcs/OMCS_04_BASE.md`가 1이다(원문이 남아 있음).
- 게임 확인: 없음
- 세이브·번호: 해당 없음(주석과 문서).

`X-D02`(완료 기준 E4의 견줄 대상, `docs/final2/01_PLAN.md:18`)와 `O40`(시나리오 `RTC-G27`의 기대, `docs/final2/work/SCENARIOS.md:84`)은 고칠 곳이 검수 문서(`docs/final2/`)뿐이라 수정 세션이 하지 않는다. 검수 세션이 고친다. 코드·다른 문서에 함께 고칠 곳은 없다.

## 4. 항목 대조

| ITEMS의 ID | 지시서의 자리 | 상태 |
| --- | --- | --- |
| X-C01 | 1절 `X-C01` | 썼음 |
| X-C02 | 1절 `X-C02` | 썼음(고칠 코드는 `X-C01`과 같고 회귀 단정이 따로 있음) |
| X-C04 | 1절 `X-C04` | 썼음 |
| X-C05 | 1절 `X-C05` | 썼음 |
| X-C06 | 1절 `X-C06` | 썼음(고칠 코드는 `X-C04` 방법 3) |
| X-T01 | 1절 `X-T01` | 썼음 |
| X-T02 | 1절 `X-T02` | 썼음 |
| X-D01 | 3절 `X-D01` | 썼음 |
| X-D02 | 3절 끝의 문단 | 지시서에서 뺌(고칠 곳이 `docs/final2/01_PLAN.md`뿐이라 검수 세션 몫) |
| O40 | 3절 끝의 문단 | 지시서에서 뺌(고칠 곳이 `docs/final2/work/SCENARIOS.md`뿐이라 검수 세션 몫) |
| X-C03 | 1절 `X-C03` | 썼음 |
