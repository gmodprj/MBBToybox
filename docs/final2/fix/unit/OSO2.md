# 수정 지시서 단위 파일 — OSO2

단위: 기사단 요새(OSO)와 기사단 군대 지휘(OMCS). 항목 48건(`ITEMS_OSO2.md`, 2026-12-12 05:36 판). 결정은 `FIX_COMMON.md` 8절(같은 시각 판, 4절 포함)를 따랐다.

읽는 법
- `W/` = `tools/wbmerge/`. 줄 번호는 2026-12-12 작업 트리(브랜치 `docs/final2-review`)에서 직접 연 것이다. 고치기 전에 다시 연다.
- 기준 빌드: `build\er2\module`(끝 모듈, 단계별 산출물은 `build\er2\<단계>`), 16단계 입력 `build\final2\base\base15`, 16단계 출력 `build\final2\base\base16`.
- 시험 명령의 인자는 `W/runall.sh`의 그 시험 줄과 같게 준다(OSO 시험은 `base15`, OMCS 시험은 `base16`).
- 임시 스크립트와 출력은 `build\final2\g4\tmp_OSO2\`에 있다(`exp_bonus.out`, `exp_off_ret.out`, `check_shop.out`, `count_cfg.out`, `slots.py`, `slots2.py`, `widths.py`, `widths2.py`, `widths3.py`, `widths4.py`). 통과 조건은 이 폴더의 스크립트에 기대지 않는다(증거로만 쓴다).
- 새 문구(빠른 문자열)는 **그 단계 문구 목록의 맨 끝** 한 곳에만 더한다. 기존 문구는 지우지 않고 내용만 바꾼다.
  - 16단계: 문구는 `W/oso_patch.py:55`·`:92~93`에서 `TEXTS + cfg_texts + TEXTS_END + EI.TEXTS_EI + OD.TEXTS_OD + 갈래 문구 + … + CKS.TEXTS_CK` 차례로 이어진다. `TEXTS`·`TEXTS_END`·`TEXTS_EI`·`TEXTS_OD`·`TEXTS_CK` 어디에도 더하지 않는다(가운데 목록에 더하면 그 뒤 16단계 문구 번호가 밀리고 `W/test_oso.py:3455~3456`의 `len(O.TEXTS) == 392`·끝 기준 자리 단정이 깨진다). 새 목록 `TEXTS_F2`를 `W/oso_const.py`에 두고(`TEXTS_END` 정의 아래) `W/oso_patch.py:93`의 `… + CKS.TEXTS_CK` 뒤에 `+ TEXTS_F2`를 붙인다. `W/test_oso.py:3455`의 `tl` 합에 `+ len(O.TEXTS_F2)`를 더한다(`O.TEXTS`와 같은 길로 보인다). 목록을 만드는 항목은 `OSO2-U03`(16단계 새 문구가 처음 나오는 항목)이고, 뒤 항목은 그 끝에 적용 차례대로 더한다: 지시서 1 `set_cheat`(`OSO2-U03`) → `ei_pv_bld_cko`·`ei_m_in_cko`(`OSO2-T06`) → `fc_cf_build_now`(`R2-C01`) → `pm_conv_row_free`(`R2-C10`) → `rc_done_free`·`pm_done_line_free`·`od_ck_ordered_free`(`R2-C11`) → `fn_cap`(`R2-C14`), 지시서 2 `od_prev5`·`od_next5`·`cfg_ck_hint`(`U19-나`) → `cks_eq_note2`(`R2-WC20`) → `cks_sw_block`(`R2-WC33`) → `cks_cf2`·`cks_cf_short2`(`R2-WD30`). 모두 16개.
  - 17단계: 문구는 `W/omcs_patch.py:125`에서 `OU.all_texts(P_) + CH.OMCS_TEXTS`다(`all_texts`는 `W/omcs_ui.py:83`). 새 목록 `TEXTS_F2`를 `W/omcs_ui.py`에 두고(`all_texts` 정의 아래) `W/omcs_patch.py:125`를 `OU.all_texts(P_) + CH.OMCS_TEXTS + OU.TEXTS_F2`로 한다. 키는 다른 OMCS 목록처럼 접두 없이 적는다(문구 이름은 `qstr_omcs_<키>`). 목록을 만드는 항목은 `R2-C11`: `ar_new_free`·`ar_fill_free`·`rc_done_free`·`gw_rank_free`(`R2-C11`) → `bg_cap`(`R2-C14`). 모두 5개. OMCS 문구 수·차례를 단정하는 시험은 없다(`all_texts`·`OMCS_TEXTS`를 `W/test_omcs*.py`에서 검색 0건).
  - 17단계 문구 번호는 16단계 문구가 늘어난 만큼 밀리지만 문구 번호는 세이브에 남지 않는다(공통 규칙, `FIX_COMMON.md` 8-6절 조정 4).
- 화면 폭 계산은 시험 모형(`W/test_oso.py:2722` `text_width`, `:2831` `overlaps`, `:2836` `btn_slack`)으로 했다. 이 모형은 게임보다 넓게 잡는다(`verdict_pending.md`의 `OSO2-U01`·`U02` 기각 까닭). 모형에서 겹치지 않으면 게임에서도 겹치지 않는다.
- 연산을 `·`로 이어 적은 곳의 `else_try_begin`과, 생성기 코드를 그대로 옮긴 곳의 `ELSE`는 같은 것이다(`W/oso_const.py:242` `ELSE = 'else_try_begin'`).

적용 차례: 1절(코드)은 지시서 1, 2절(화면)은 지시서 2, 3절(문서)은 지시서 3이다. 각 절 안에서는 적힌 차례대로 넣는다. 1절의 어떤 항목도 2절·3절 항목의 결과에 기대지 않는다. 항목의 `지금`과 통과 조건의 '지금'은 앞 차례 항목이 모두 들어간 뒤의 상태다.

같은 파일을 여러 항목이 고친다.
- `W/oso_ckstat.py`: 지시서 1 `OSO2-C01` → `OSO2-C02` → `OSO2-C03` / 지시서 2 `U19-나` → `R2-WC20` → `R2-WC32` → `R2-WC33` → `R2-WD30` → `R2-WD37` → `R2-C09`
- `W/oso_patch.py`: 지시서 1 `OSO2-C06` → `U14` → `OSO2-C03` → `OSO2-U03` → `OSO2-X02` / 지시서 2 `U19-나`(`:472`의 인자 하나)
- `W/oso_scripts.py`: 지시서 1 `U14`(`oso_validate`) → `R2-C11` → `R2-C14`
- `W/oso_orders.py`: 지시서 1 `OSO2-C05` → `R2-C11`(`oso_ck_buy`의 알림) / 지시서 2 `U19-나` → `R2-WC14` → `R2-WC20`
- `W/oso_cheat.py`: 지시서 1 `OSO2-U03` → `R2-C01` → `R2-C14`
- `W/oso_screens.py`: 지시서 1 `R2-C01` → `R2-C10` / 지시서 2 `U19-나`
- `W/oso_const.py`: 지시서 1 `U14`(`SET_FROM`) → `OSO2-U03`(`TEXTS_F2`를 만듦) → `OSO2-T06` → `R2-C01` → `R2-C10` → `R2-C11` → `R2-C14` / 지시서 2 `U19-나` → `V082` → `R2-WC20` → `R2-WC33` → `R2-WD30`
- `W/omcs_ui.py`: 지시서 1 `OSO2-U03` → `R2-C11`(`TEXTS_F2`를 만듦) → `R2-C14` / 지시서 2 `R2-WC23`
- `W/test_oso.py`: 지시서 1 `U14` → `OSO2-U03`(`:3455`) → `OSO2-T07` → `OSO2-X02` → `R2-C14` / 지시서 2 `U19-나`·`OSO2-T04` → `V082` → `R2-C09`(해석기)
- `W/test_oso_ckstat.py`: 지시서 1 `OSO2-T01` → `OSO2-T02` → `OSO2-C06` → `OSO2-T03` / 지시서 2 `OSO2-T04` → `R2-WC20` → `R2-WC32` → `R2-WC33` → `R2-WD30` → `R2-WD37` → `R2-C09`
- `W/omcs_army.py`: 지시서 1 `R2-C11`(`:267`·`:297`의 알림) → `R2-C17`(`omcs_army_list`)
- `W/omcs_cmd.py`: 지시서 1 `R2-C11`(`:174`의 알림) → `R2-C17`(`omcs_list`)
- `W/omcs_ui_cmd.py`: 지시서 1 `R2-C14`(`:200`) / 지시서 2 `R2-WC24`(`:26`)
- `W/test_oso_cheat.py`: 지시서 1 `OSO2-U03` → `R2-C01` → `R2-C10` → `R2-C11` → `R2-C14`
- `W/test_oso_eximp.py`: 지시서 1 `OSO2-U03`(`:178`) → `OSO2-T06`
- `W/test_oso_orders.py`: 지시서 1 `OSO2-T05` / 지시서 2 `OSO2-T04` → `U19-나` → `R2-WC14` → `R2-WC20`
- `W/test_omcs_cmd.py`: 지시서 1 `R2-C11` → `R2-C14` → `R2-C17` / 지시서 2 `R2-WC24`
- `W/test_omcs_army.py`: 지시서 1 `R2-C11` → `R2-C17` → `R2-C18`
- `W/test_oso_late.py`(새 파일): 지시서 1 `OSO2-X01`(만듦) → `OSO2-X02`. BLD의 `BLD-T03`이 정한 시험 파일 꼴(기본 입력 없음, 인자가 없으면 `사용:` 글과 0이 아닌 종료)을 따른다.
- `W/runall.sh`: 지시서 1 `OSO2-X01`(시험 한 줄과 `EXPECT` 62 → 63. BLD의 `BLD-C08`·`BLD-T02`가 먼저다)

## 1. 코드

### OSO2-C01 (상) 강화 추가 수치를 반영할 때 병종 이름까지 `_save`에 덮어쓴다
- 묶음: 코드
- 원장·시나리오: OSO2-L07·OSO2-L08, OSO2-G34(이어서 OSO2-G02·OSO2-G11)
- 지금: `W/oso_ckstat.py:145~153` `oso_ck_bonus`가 병종마다 한 칸이라도 차이가 있으면(`:l9` = 1) `call_script copy_complete_troop <병종> <_save> 0`을 부른다(`:152`). 이 스크립트는 이름(단수·복수)·속성·기술·숙련·병과를 통째로 복사한다(해독 `build/final2/g1b/scratch/OSO2/dec_scripts1.txt`). `oso_ck_bonus`는 불러오기·게임 시작 끝(`W/oso_patch.py:199`), `oso_cfg_save` 끝(`W/oso_ckstat.py:230`), `oso_daily` 처음(`:231`), 전투력 강화 뒤(`W/oso_patch.py:251`)에 돈다. 일반 병종의 이름은 세이브에 남지 않아 불러온 직후에는 `troops.txt` 기본값이고, 바꾼 이름은 영웅 병종 `_save`에만 있다(`games/mount-blade-warband.md:57`). 원본은 불러온 뒤 `detect_load_restore_custom_troops`로 `_save` → 병종을 되돌린다. 그 전에 병종 → `_save` 복사가 돌면 기본 이름이 `_save`를 덮는다.
- 증거: `tmp_OSO2/exp_bonus.out`의 E1 — 옛 세이브(단계 3, 기록 0)에서 `oso_ck_bonus` 한 번에 `copy_complete_troop` 호출 `('trp_player_knight','trp_player_knight_save',0)`, `('trp_player_sergeant','trp_player_sergeant_save',0)`. 게임에서는 실패 조건(불러올 때 차이가 남아 있음)을 만들지 못했다: 수정 전 확인 OSO2-G34는 설정을 되돌려 차이가 0인 채로 저장했다(`build/final2/logs/G2_obs.md` 481~499행). 불러오기 훅과 원본 복원의 엔진 실행 차례도 확인되지 않았다.
- 바라는 동작: 추가 수치가 언제 반영되든 개인 기사단 기사·하사관의 이름이 사용자가 정한 그대로 남는다. 저장 → 끄기 → 불러오기 뒤에도 같다.
- 방법: `oso_ck_bonus`에서 `copy_complete_troop` 호출을 없앤다. 대신 칸마다 병종에 넣은 **실제 변화량**(`oso_cks_add`가 돌려주는 reg0)을 `_save`에도 같은 양으로 넣는다: `call_script oso_cks_add <병종> <칸> :l3` → `assign :l4 reg0` → `:l4`가 0이 아니면 `call_script oso_cks_add <_save> <칸> :l4`. `:l9`와 그 끝의 복사 블록은 지운다. 이름을 건드리지 않으므로 불러오기 훅과 원본 복원의 실행 차례가 어느 쪽이든 결과가 같다(둘에 같은 양을 더하므로 복원이 뒤에 돌아도 값이 같다). `oso_cks_apply`의 복사(`W/oso_ckstat.py:172`)는 그대로 둔다(게임 중 화면에서만 돌고 그때 병종 이름은 이미 복원돼 있다). 길이 둘(이름만 따로 지키기 / 복사 자체를 없애기) 가운데 뒤쪽을 골랐다: 엔진의 실행 차례를 몰라도 되기 때문이다.
- 미치는 곳: 같은 파일: `OSO2-C02`(같은 스크립트를 이어서 고친다. C01 먼저). 고칠 시험 `W/test_oso_ckstat.py:115~116`(복사 호출 기대값 → `cp == []`), `:119`(한 줄에 세 단정이 있다: `[s[1] for s in vm.stub] == [K]` → `not vm.stub`, `len(vm.raised) == 1` → `len(vm.raised) == 2` — 병종과 `_save`에 한 번씩 넣으므로 2건이 된다. 근력 16 단정은 그대로). `:117`(`not vm.raised and not vm.stub`)은 그대로 참. `:144`(`calls(vm, 'oso_imp_do')[-1:] == ['oso_ck_bonus']`), `:145~147`(불러오기 차례)은 그대로. 건드리지 말 곳: `:172`·`:174`(직접 수정의 복사와 기록). 문서 `docs/oso/OSO_24_CK_STATS.md:42`('바뀐 병종은 `copy_complete_troop`으로 `_save` 사본에도 복사한다')를 고친 방식으로 바꾼다.
- 통과 조건: `OSO2-T01`의 시험. 한 줄로는: 단계 3·기록 0인 세계에서 `vm.run('oso_ck_bonus')` 뒤 `vm.stub`에 `copy_complete_troop` 호출이 0건이고(지금 2건), `_save` 병종의 해당 칸 값이 병종과 같은 양만큼 올라 있다.
- 게임 확인: OSO2-G34 — 이름을 바꾼 세이브에서 수치 설정의 개인 기사단 강화 값을 바꾼 **채로**(되돌리지 않고) 저장 → 게임 끄기 → 불러오기. 기사단 화면·부대 창에서 기사·하사관 이름이 바꾼 이름 그대로이고 능력치도 저장 전과 같다.
- 세이브·번호: 새 레코드 없음. 옛 세이브에서 동작 같음(복사만 덧셈으로 바뀜).

### OSO2-C02 (중) 상·하한에서 잘린 차이를 돌 때마다 다시 넣는다 (`OSO2-X03` 합침)
- 묶음: 코드
- 원장·시나리오: OSO2-L07·OSO2-L08, OSO2-G36
- 지금: `W/oso_ckstat.py:148~151` — 칸마다 목표(`단계 x oso_c_…`, 기술·속성은 `/10`)에서 기록(병종 슬롯 `APPLIED + i`, 940~959, `:22`)을 뺀 차이를 넣고, 실제 변화량만 기록에 더한다. 상·하한(`:36` `LIM`)에서 잘리면 차이가 남아 다음에 돌 때 또 넣으려 한다. `oso_cfg_save` 끝에서도 돌기 때문에(`:230`) 수치 설정의 숫자 상자를 한 번 누를 때마다 40칸 비교와 복사가 돈다(`OSO2-X03`).
- 증거: `tmp_OSO2/exp_bonus.out` — E2: 기술 14·목표 +15 → 값 15 기록 1, `능력치 수정`으로 10으로 내린 뒤 다시 돌면 값 15 기록 6(다시 오름). E3: 근력 20 기록 10을 직접 5로, 설정 0 → 근력 1 기록 6, 자금으로 20까지 올린 뒤 다시 돌면 근력 14 기록 0(깎임). E2 가운데 줄: 차이가 남은 채 다시 부르면 실제 변화 0인데도 복사 호출 1회.
- 바라는 동작: 추가 수치는 **목표가 바뀔 때만** 한 번 움직인다. 상한에서 잘린 뒤 사용자가 직접 내린 값, 하한에서 잘린 뒤 자금을 내고 올린 값은 다음 날·다음 불러오기에도 그대로다. 설정을 0으로 내리면 더했던 만큼만(더한 것보다 많이는 아니게) 빠진다.
- 방법: '지난번 목표'를 병종 슬롯에 따로 둔다. 새 슬롯 `LAST = 960`(960~979, 칸 i는 `LAST + i`, 값 = 목표 + 1, 0 = 아직 없음). 칸마다: ① 목표 `:l1`을 지금처럼 구한다. ② `troop_get_slot :l5 <병종> {LAST + i}`. 0이면 지난 목표 := 기록(`:l2`), 아니면 `:l5 - 1`. ③ 차이 `:l3` = 목표 − 지난 목표. ④ `:l3`이 음수면 `−기록`보다 작아지지 않게 자른다(`store_sub :l6 0 :l2`, `val_max :l3 :l6`). ⑤ `:l3`이 0이 아니면 `oso_cks_add`로 넣고 실제 변화량을 기록에 더한다(`OSO2-C01`의 `_save` 덧셈 포함). ⑥ 목표가 지난 목표와 다르면 `troop_set_slot <병종> {LAST + i} <목표 + 1>`. 목표가 그대로면 아무 연산도 하지 않는다(잘린 차이를 다시 넣지 않는다). 상태를 병종 슬롯에 두는 까닭: 기록(940~959)과 같은 자리·같은 수명이고 일반 병종의 슬롯은 세이브에 남는다. `W/port_features.py:49` `SLOT_RESERVED['trp']`에 `set(range(960, 980))`을 더한다(10단계 재배정이 이 번호를 고르지 않게. 주석도 같이).
- 미치는 곳: 같은 파일: `OSO2-C01`(먼저). `W/port_features.py:639~648` `plan_slots`는 빈 번호 가운데 가장 낮은 것을 고른다. 끝 모듈에서 상수 병종 슬롯 927~939·960~999는 쓰는 곳이 없으므로(`tmp_OSO2/slots.py build/er2/module` 출력) 10단계가 지금 고른 번호에 960~979가 없고, 예약을 늘려도 10단계 산출물은 바뀌지 않는다. 고칠 시험: `W/test_oso_ckstat.py:95`(기록 슬롯 예약 단정)에 960~979를 더한다, `:117`(다시 불러도 그대로)·`:122~127`(기술 상한, 설정 0이면 원래대로)은 그대로 참이어야 한다. 문서: `docs/oso/OSO_24_CK_STATS.md:51`(`OSO2-D06`), `docs/oso/OSO_11_SAVE_COMPATIBILITY.md`의 OSO_24 슬롯 줄에 960~979를 더한다.
- 통과 조건: `OSO2-T02`의 시험. 한 줄로는: E2 차례(기술 14, 목표 15 → 반영 → 직접 10으로 → `oso_ck_bonus`) 뒤 값이 10이다(지금 15). E3 차례(근력 20 기록 10 → 직접 5 → 설정 0 → 반영 → 직접 20 → `oso_ck_bonus`) 뒤 값이 20이다(지금 14). 목표가 그대로인 두 번째 호출에서 `oso_cks_add` 호출이 0건이다.
- 게임 확인: OSO2-G36 — 강화 단계 10에서 기술 하나를 상한에 걸리게 한 뒤 `능력치 수정`으로 내리고 하루를 넘긴다. 내린 값이 그대로다.
- 세이브·번호: 새 병종 슬롯 960~979(기사·하사관 두 병종). 옛 세이브에서 이 슬롯은 0이고, 0이면 지난 목표를 기록으로 보므로 처음 한 번은 지금과 같은 차이(목표 − 기록)를 넣고 그 뒤로 멈춘다. 전역 변수·스크립트 수는 그대로.

### OSO2-C06 (하) `oso_imp_do`의 반환값이 덮인다
- 묶음: 코드
- 원장·시나리오: OSO2-L08, 없음
- 지금: `W/oso_orders.py:197~199` — `oso_imp_do` 끝이 `assign reg0 :l20`(성공 1). `W/oso_patch.py:251`이 그 뒤에 `call_script oso_ck_bonus`를 붙여 reg0가 덮인다. 부르는 곳(`W/oso_orders.py:647`)은 지금 reg0를 읽지 않는다.
- 증거: `tmp_OSO2/exp_bonus.out` E5 — 강화 성공 뒤 reg0 = 10.
- 바라는 동작: 보이는 것은 같다. `oso_imp_do`가 주석대로 성공 1·실패 0을 돌려준다.
- 방법: `W/oso_patch.py:251`에서 붙이는 연산을 `['call_script oso_ck_bonus', 'assign reg0 :l20']`로 한다.
- 미치는 곳: `W/test_oso_ckstat.py:144`(`calls(...)[-1:] == ['oso_ck_bonus']`)는 그대로 참. 같은 파일: `U14`·`OSO2-C03`·`OSO2-U03`·`OSO2-X02`(서로 다른 줄).
- 통과 조건: `W/test_oso_ckstat.py` `[3]`에 단정을 더한다 — 강화가 되는 세계에서 `vm.run('oso_imp_do')` 뒤 `vm.regs[0] == 1`(지금 10).
- 게임 확인: 없음
- 세이브·번호: 새 레코드 없음.

### OSO2-T01 (중) 불러오기 때 `_save`가 덮이는 것을 잡는 시험이 없다
- 묶음: 코드
- 원장·시나리오: OSO2-L08, OSO2-G34
- 지금: `W/test_oso_ckstat.py:145~147`은 불러오기 끝의 호출 차례만 본다. `copy_complete_troop`은 호출 기록 대역(`vm.stub`)이고 `:115~116`이 병종 → `_save` 복사 호출을 정답으로 단정한다.
- 증거: `tmp_OSO2/exp_bonus.out` E1(위 `OSO2-C01`).
- 바라는 동작: 해당 없음(시험).
- 방법: `[2]` bonus_tests에 `불러오기 때 _save를 통째로 덮지 않음`을 더한다. ① 단계 3·기록 0인 세계에서 `wse_savegame_loaded` 끝의 OSO 연산(`:145~147`이 쓰는 방식 그대로)을 돌린 뒤 `vm.stub`에 첫 인자가 `trp_player_knight`·`trp_player_sergeant`인 `copy_complete_troop` 호출이 없음. ② 같은 차례에서 `_save` 병종의 능력치 칸이 병종과 같은 양만큼 올랐음. `:115~116`·`:119`의 기대값을 `OSO2-C01`의 `미치는 곳`에 적은 대로 고친다(복사 호출 없음, `:119`의 `len(vm.raised)`는 2).
- 미치는 곳: `OSO2-C01`과 한 묶음으로 넣는다(시험 먼저 쓰고 실패를 본 뒤 코드).
- 통과 조건: `py -I -X utf8 tools/wbmerge/test_oso_ckstat.py <runall.sh와 같은 인자> < /dev/null`에서 새 단정이 지금 코드로는 실패, `OSO2-C01` 뒤에는 통과.
- 게임 확인: OSO2-G34(`OSO2-C01`과 같음)
- 세이브·번호: 해당 없음.

### OSO2-T02 (중) 잘린 차이·경계의 시험이 없다
- 묶음: 코드
- 원장·시나리오: OSO2-L07, OSO2-G36
- 지금: `W/test_oso_ckstat.py:122~127`은 '기술 상한에서 잘림'과 '설정 0이면 원래대로'만 본다. 잘린 뒤 직접 수정이 끼는 경우, 하한(속성 1), 속성 60·숙련 1000 경계가 없다.
- 증거: `tmp_OSO2/exp_bonus.out` E2·E3·E6·E7.
- 바라는 동작: 해당 없음(시험).
- 방법: `[2]`에 넷을 더한다. ① `상한에서 잘린 뒤 직접 내린 값이 남음`(E2 차례, 기대 10). ② `하한에서 잘린 뒤 올린 값이 남음`(E3 차례, 기대 20). ③ `경계`: 근력 60·기록 2와 한손 1000·기록 10에서 설정을 0으로 → 58·990(E6, 지금도 참 — 굳히는 단정). ④ `목표가 그대로면 연산 없음`: 두 번째 호출에서 `oso_cks_add`·`copy_complete_troop` 호출 0건. ⑤ `옛 세이브`: 새 슬롯 960~979가 0이고 기록만 있는 세계에서 첫 호출이 고치기 전과 같은 값을 낸다(E1의 값).
- 미치는 곳: `OSO2-C02`와 한 묶음.
- 통과 조건: ①·②·④가 지금 코드로는 실패, `OSO2-C02` 뒤에는 다섯 모두 통과.
- 게임 확인: OSO2-G36
- 세이브·번호: 해당 없음.

### U14 (-) 기사단 요새 설정 화면을 요새 메뉴에서도 연다
- 묶음: 코드
- 원장·시나리오: 없음(사용자 추가 요청), 없음(새 시나리오가 필요하다. 아래 `게임 확인`)
- 지금: `prsnt_oso_settings`는 모드 설정 화면의 버튼으로만 열린다(`W/oso_patch.py:505` — `prsnt_mod_options` 이벤트에서 `start_presentation {SETTINGS}`). 복귀는 `back = start_presentation {HOOK_PRSNT}` 고정이다(`:454`, Esc `:455`, `완료` `:461`). 하위 화면은 모두 **설정 화면으로** 돌아온다: 수치 설정 `W/oso_screens.py:54`·`:75`, 치트 `W/oso_cheat.py:132`·`:157`·`:162`, 설정 파일 `W/oso_sets.py:109`, 군사 지휘 설정 `W/omcs_ui.py:143`·`:156`·`:159`. 그래서 돌아갈 곳을 알아야 하는 화면은 설정 화면 하나다. 요새 메뉴에 OSO가 더하는 줄은 둘(`mno_oso_hq`·`mno_oso_garrison`, `:324~334`)이고 메뉴 줄에서 화면을 띄우는 관례는 결과 블록에서 바로 `start_presentation`이다(`:325` `hq_cons`). 화면에서 요새 메뉴로 돌아가며 머리를 다시 돌리는 관례는 `jump_to_menu {MENU}` + `presentation_set_duration 0`이다(`W/oso_screens.py:153`·`:250~251`·`:468`).
- 증거: 사용자 결정 U14(`FIX_COMMON.md` 8-4절). 코드 줄은 위와 같다.
- 바라는 동작: 요새 메뉴에 `기사단 요새 설정` 줄이 보이고, 누르면 설정 화면이 열린다. 거기서 `완료`나 Esc를 누르면 요새 메뉴로 돌아온다. 수치 설정·군사 지휘 설정·설정 파일·치트를 다녀와도 마찬가지다. 야영 쪽 길(모드 설정 → `기사단 요새`)로 열었으면 지금처럼 모드 설정 화면으로 돌아간다. 설정에서 `기사단 요새 기능 사용`을 끄고 `완료`하면 요새 메뉴로 돌아오고 `기사단 본부`·`주둔군 관리` 줄은 사라지지만 `기사단 요새 설정` 줄은 남아 그 자리에서 다시 켤 수 있다. 이 줄은 **기사단 요새의 자격이 있는 요새**(기사단장이고 제 기사단의 요새이며 계급 7)에서만 보인다 — 기능을 끈 세이브여도 자격이 없는 요새(점령만 한 요새, 다른 기사단의 요새)에는 보이지 않는다.
- 방법:
  1. 돌아갈 곳 표시: 보관 병종 `trp_oso_store_1`(`STORE`)의 슬롯 하나를 새로 쓴다. `SET_FROM = 287`(0 = 야영 쪽, 1 = 요새 메뉴). `RET_SLOT`(286, `W/oso_const.py:163`) 옆 번호이고 끝 모듈에서 `trp_oso_store_1`의 상수 슬롯 287·288은 쓰는 곳이 없다(`tmp_OSO2/slots2.py build/er2/module` 출력: 287은 `g_talk_troop`·`trp_omcs_tmp_1`만). `RET_SLOT`을 쓰지 않는 까닭: `RET_SLOT`은 메뉴 머리가 한 번 읽고 지우는 표시(`:301`)라 하위 화면을 오가는 동안 유지되지 않는다. 계산된 번호로 닿는 구간(`UI_SLOT` 0~99, `AP_PLAN_SLOT` 290~297, `W/oso_const.py:34`·`:106`)과 겹치지 않고, `W/oso_*.py`·`W/omcs_*.py`에 상수 287을 슬롯 번호로 쓰는 곳이 없다(`git grep -n "\b287\b"` 결과 0건). 상수는 `W/oso_const.py:163`의 `RET_SLOT` 줄 아래에 둔다.
  2. 여는 곳 둘이 늘 표시를 적는다: `W/oso_patch.py:505`의 `start_presentation {SETTINGS}` 앞에 `troop_set_slot {STORE} {SET_FROM} 0`, 새 메뉴 줄의 결과 블록에 `troop_set_slot {STORE} {SET_FROM} 1` + `start_presentation {SETTINGS}`.
  3. 판정 스크립트에 모드 2를 더한다: `oso_validate`(`W/oso_scripts.py:38~55`)는 `oso_off`를 맨 먼저 봐서 끈 세이브에서는 자격과 무관하게 사유 1을 돌려준다(`:41~42` `'try_begin', '!eq oso_off 0', 'assign :l1 1', ELSE, …`). 그 첫 갈래에 조건 하나를 더해 `'try_begin', '!eq oso_off 0', '!eq :l0 2', 'assign :l1 1', ELSE, …`로 한다. 모드 2(`:l0` = 2)에서는 `oso_off`를 건너뛰고 뒤 갈래(사유 2~6)를 그대로 판정한다. 변환 원본 계산(`eq :l0 1` 블록)은 모드 2에서 돌지 않는다. 지금 쓰이는 모드는 0과 1뿐이고(`W/oso_patch.py:365`가 1) 이 스크립트에 끼우는 치트 훅은 없으므로 다른 호출은 그대로다. 스크립트 위 주석의 모드 설명에 `2 = 기능을 껐어도 자격만 본다`를 더한다.
  4. 새 메뉴 줄 `mno_oso_settings`: `mno_oso_garrison` 바로 뒤(떠나기 `ANCHOR` 앞, `:331~332`의 `opts`에 셋째 줄). 줄 글은 화면 제목과 같은 `기사단 요새 설정`이고 새 문구를 만들지 않는다: 메뉴 줄 글은 `menus.txt`에 바로 적히므로(`:331` `txt(TEXTS[0][1])`) `txt(dict(TEXTS)['set_title'])`로 기존 글(`W/oso_const.py:276`)을 쓴다. 조건 블록: `call_script oso_validate 2` · `assign :l0 reg0` · `try_begin` · `eq :l0 6` · `assign :l0 0` · `end_try` · `eq :l0 0`(주둔군 줄 `g_cond` `:326`과 같은 꼴. 사용 가능 0과 재건 중 6에서 보이고, 2~5에서는 숨는다). 결과 블록은 2에 적은 두 연산. 선택지 수는 `n_opt + 2` → `n_opt + 3`(`:320`).
  5. 복귀: `:454`의 `back`을 `try_begin` · `troop_slot_eq {STORE} {SET_FROM} 1` · `jump_to_menu {MENU}` · `presentation_set_duration 0` · `else_try_begin` · `start_presentation {HOOK_PRSNT}` · `end_try`로 바꾼다(`:455`·`:461` 두 곳이 같은 `back`을 쓴다). `jump_to_menu`를 쓰는 까닭: 메뉴 머리와 줄 조건(`oso_validate`)이 다시 돌아 끈 직후의 줄 구성이 바로 맞는다.
  6. 하위 화면의 복귀(설정 화면으로)는 고치지 않는다.
- 미치는 곳: 같은 파일: `OSO2-C06`·`OSO2-C03`·`OSO2-U03`·`OSO2-X02`. `OSO2-C03`이 이 표시를 읽는다(U14 먼저). 고칠 시험(모두 `W/test_oso.py`): `:627`(모드 설정 이벤트 — 끼운 연산이 4개 → 5개: `B[k][6:] == A[k][2:]` → `B[k][7:]`, `len(A[k]) + 4` → `+ 5`, 주석의 '분기 4개'), `:656`(요새 메뉴 선택지 수 `+ 2` → `+ 3`), `:633`·`:660`(새 선택지가 떠나기 바로 앞 둘 → 셋: `b[b.index('mno_town_leave') - 3:…] == ['mno_oso_hq', 'mno_oso_garrison', 'mno_oso_settings']`), `:802`(`vm.ops(ev[:6], 50)` → `ev[:7]` — 그대로 두면 `end_try`가 잘려 해석기가 멈춘다). `:676~722`의 사유 시험(모드 0·1)은 그대로 참. `W/oso_patch.py:514`의 `options` 목록에 새 줄 이름. `MENU_OPTIONS_EXPECT`(`W/oso_const.py:36`, 원본 15줄)는 그대로. 시험용 임시 선택지(`W/od_probe.py`·`W/oso_probe.py`·`W/oso_build_probe.py`)는 맨 위에 붙이므로 그대로. 뒤 단계의 구간 검사(`W/omcs_ranges.py:302~305`, `W/dfes_ranges.py:233~239`, `W/dpl_ranges.py:112~118`)는 선택지 수를 메뉴 줄에서 읽으므로 따라온다. 요새 메뉴는 조건부 줄까지 18줄이 된다 — 한 화면에 다 보이는지는 게임에서 본다.
- 통과 조건: `W/test_oso.py`에 `요새 메뉴의 설정 줄` 시험을 더한다 — ① `menu_stronghold`의 선택지에 `mno_oso_settings`가 `mno_oso_garrison` 다음·`mno_town_leave` 앞에 있다(지금 없음). ② 그 줄의 결과 블록을 돌리면 `vm.opened[-1] == 'prsnt_oso_settings'`이고 슬롯 287이 1. ③ 그 상태에서 설정 화면의 `완료`를 누르면 `vm.jumped == ['menu_stronghold']`이고 화면이 닫힌다. 수치 설정을 열었다 `완료`로 돌아온 뒤에도 같다. ④ 모드 설정 버튼으로 연 뒤 `완료`는 `vm.opened[-1] == 'prsnt_mod_options'`(슬롯 287 = 0). ⑤ 사유 시험 자리(`:676~722`의 `cases`와 같은 세계들)에 모드 2를 더한다 — `vm.run('oso_validate', 2)`의 reg0가 끔 + 자격 있음 → 0, 끔 + 재건 중 → 6, 끔 + 점령만(`slot11=5`) → 2, 끔 + CKO → 3, 끔 + 세력 불일치 → 4, 끔 + 계급 6 → 5. 같은 세계에서 모드 0과 1은 지금처럼 1. ⑥ 같은 자리의 요새 메뉴 줄 조건 시험(`'menu_stronghold.mno_oso_hq'`의 조건을 `vm.cond()`로 돌리는 방식 그대로)에 `mno_oso_settings`를 더한다 — 보임: 사용 가능, 재건 중, 끔 + 자격 있음. 숨김: CKO, 점령만, 세력 불일치, 계급 6, 그리고 끔 + CKO·끔 + 점령만·끔 + 세력 불일치·끔 + 계급 6(이 넷이 모드 0을 썼다면 보였을 경우다). 끔 + 자격 있음에서 `mno_oso_hq` 조건은 거짓.
- 게임 확인: 새 시나리오 — 요새 메뉴 → `기사단 요새 설정` → `수치 설정` → `완료` → `완료`: 요새 메뉴로 돌아온다. 같은 길에서 `기사단 요새 기능 사용`을 끄고 `완료`: 요새 메뉴에 `기사단 요새 설정` 줄만 남는다. 다시 켜면 두 줄이 돌아온다. 야영 → 모드 설정 → `기사단 요새` → `완료`: 모드 설정 화면.
- 세이브·번호: 새 보관 병종 슬롯 287(값 0·1). 여는 곳이 늘 적으므로 옛 세이브의 0은 야영 쪽 = 지금 동작과 같다. 메뉴 줄 하나가 는다(메뉴 수·번호는 그대로). 새 문구·새 스크립트 없음(`oso_validate`의 인자 값 하나가 늘 뿐이다).

### OSO2-C03 (중) 치트 장비 고르기에서 돌아올 곳을 거리로 가른다 (`OSO2-T03`와 한 묶음)
- 묶음: 코드
- 원장·시나리오: OSO2-L12·OSO2-L14, OSO2-G35(이어서 OSO2-G17·OSO2-G18)
- 지금: `W/oso_ckstat.py:211~225` `cheat_back()` — 요새와의 거리가 1 이하이면 `RET_SLOT = RET_CKSTAT`(5) + `jump_to_menu {MENU}`, 아니면 `RET_CKSTAT_CAMP`(6) + `menu_camp`(`:223~225`). 치트 화면은 지금 야영 쪽에서만 열리므로 요새 옆 지도 위에서는 조우 없이 요새 메뉴로 뛴다. 요새 메뉴 머리의 `ret`(`W/oso_patch.py:301~308`)는 `oso_validate 0`이 0일 때만 화면을 다시 연다(`:303`).
- 증거: `tmp_OSO2/exp_off_ret.out` C03 — 요새와 같은 자리에서 `oso_ck_eq = 2`인 `oso_ck_back`: 뛴 메뉴 `menu_stronghold`, 표시 5. `oso_off = 1`이면 머리 실행 뒤 표시만 0이 되고 열린 화면이 없다(요새 메뉴에 남는다). 게임 관찰은 시나리오 OSO2-G35(`docs/final2/work/SCENARIOS.md:308`).
- 바라는 동작: 치트 장비 고르기를 끝내면 **치트 화면을 연 길**로 돌아온다. 야영 쪽에서 열었으면 요새 옆이든 멀든 야영 메뉴 위에 능력치 수정 화면이 다시 뜬다. 요새 메뉴에서 열었으면(U14) 요새 메뉴 위에 다시 뜬다. 기사단 요새 기능을 끈 상태여도 다시 뜬다.
- 방법: ① `cheat_back()`의 거리 검사를 없애고 `troop_slot_eq {STORE} {SET_FROM} 1`이면 `RET_CKSTAT` + `jump_to_menu {MENU}`, 아니면 `RET_CKSTAT_CAMP` + `jump_to_menu menu_camp`로 한다(`SET_FROM`은 `U14`의 슬롯 287). ② `W/oso_patch.py:301~308`의 `ret`에서 `RET_CKSTAT` 갈래를 `oso_validate` 검사 밖으로 꺼낸다: `gt :l8 0`과 요청 슬롯 넷 검사 뒤에 `try_begin` · `eq :l8 {CKS.RET_CKSTAT}` · `start_presentation {CKS.PRSNT}` · `else_try_begin` · `call_script oso_validate 0` · `eq reg0 0` · (지금의 주둔군·창고·본부·기사단 관리 갈래) · `end_try`. 치트 화면은 기능을 끈 채로도 열리는 화면이라 다시 여는 것도 같은 조건이어야 한다.
- 미치는 곳: 같은 파일: `OSO2-C01`·`OSO2-C02`(다른 스크립트), `U14`(먼저). 야영 메뉴 훅 `W/oso_patch.py:575~583`은 그대로. 고칠 시험 `W/test_oso_ckstat.py:279`(요새와 같은 자리 → 표시 5 + `[O.MENU]`를 정답으로 봄. 그 세계는 슬롯 287이 0이므로 표시 6 + `[C.CAMP_MENU]`가 정답이 된다)와 `:282`(`vm.jumped[-1] == O.MENU` → `C.CAMP_MENU`). 그대로 참인 단정: `:285~288`(요새에서 먼 자리 → 야영 메뉴), `:318`(요새 메뉴 머리에서 `eq :l8 5` 바로 다음이 `start_presentation prsnt_oso_ckstat` — ②가 그 두 연산을 붙여 둔다), `:326`(야영 메뉴는 표시 5를 열지 않음). `W/test_oso.py:3452`(복귀 표시 슬롯을 쓰는 곳 목록)는 쓰는 스크립트가 같아 그대로. 문서: `docs/oso/OSO_24_CK_STATS.md:56`('요새에 있으면 요새 메뉴가, 밖이면 야영 메뉴가')과 `docs/oso/OSO_DECISIONS.md:137`(`OSO2-D03`)을 고친 동작으로.
- 통과 조건: `W/test_oso_ckstat.py` `[6]`(`OSO2-T03`): ① 슬롯 287 = 0, 요새와 같은 자리, `oso_ck_eq = 2` → `oso_ck_back` 뒤 뛴 메뉴 `menu_camp`, 표시 6(지금 `menu_stronghold`, 5). ② 슬롯 287 = 1 → `menu_stronghold`, 표시 5. ③ ②에 이어 `oso_off = 1`로 요새 메뉴 머리를 돌리면 `vm.opened[-1] == 'prsnt_oso_ckstat'`(지금 열리지 않음). ④ 슬롯 287 = 0, 요새에서 먼 자리 → `menu_camp`, 6(지금도 참).
- 게임 확인: OSO2-G35 — 요새 바로 옆 지도 위에서 야영 → 모드 설정 → 기사단 요새 → `치트` → `개인 기사단` → `장비 고르기` → `돌아가기`: 야영 메뉴 위에 능력치 수정(치트) 화면이 뜬다(요새 메뉴가 아니다). OSO2-G17(요새 안): U14의 요새 메뉴 줄로 들어가 같은 조작 → 요새 메뉴 위에 다시 뜬다.
- 세이브·번호: 새 레코드 없음(`U14`의 슬롯을 읽기만 한다). `RET_SLOT`은 불러올 때 0으로 지워진다(`W/oso_patch.py:199`).

### OSO2-T03 (중) 요새 옆 복귀 시험이 틀린 동작을 정답으로 본다
- 묶음: 코드
- 원장·시나리오: OSO2-L14, OSO2-G35
- 지금: `W/test_oso_ckstat.py:275~279` — '요새와 같은 자리 → 표시 5 + 요새 메뉴'를 단정하고, 요새 메뉴 머리가 그 표시로 화면을 여는지와 `oso_validate 0`이 0이 아닐 때는 보지 않는다.
- 증거: `tmp_OSO2/exp_off_ret.out` C03.
- 바라는 동작: 해당 없음(시험).
- 방법: `OSO2-C03`의 통과 조건 ①~④를 `[6]` equip_tests에 넣고 `:279`·`:282`의 기대값을 그에 맞게 고친다(`:285~288`·`:318`·`:326`은 고치지 않는다 — `OSO2-C03` 뒤에도 참이다). 머리까지 실제로 돌려 `vm.opened`를 본다.
- 미치는 곳: `OSO2-C03`·`U14`와 한 묶음.
- 통과 조건: ①·③이 지금 코드로는 실패.
- 게임 확인: OSO2-G35
- 세이브·번호: 해당 없음.

### OSO2-U03 (하) 치트 켜는 방식을 중립 국가와 같게: `치트 사용` 칸을 켜야 `치트` 버튼이 나온다 (U8)
- 묶음: 코드
- 원장·시나리오: OSO2-L11·OSO2-L16, OSO2-G16
- 지금: 기준(중립 국가) — 설정 화면의 체크박스 `치트 사용 (현황 화면에 치트 버튼)`(`W/nfr_ui.py:34`, 자리 640·621 `:193~194`)이 세이브별 변수 `nfr_cheat`(0 = 끔, `W/nfr_data.py:126`)를 바꾸고, 켰을 때만 현황 화면에 `치트` 버튼이 그려진다(`:101`). 끄면 치트 효과도 끈다(`:204` `nfr_free` 0). 치트 화면은 머리에서 꺼져 있으면 닫는다(`:214`). 기사단 요새 — 설정 화면에 `치트` 버튼이 조건 없이 있다(`W/oso_cheat.py:167~172`, 아이콘 357·209, 버튼 500·206 칸 33, 설명 632·215. 넣는 곳 `W/oso_patch.py:451~453`). 치트 값은 세이브별 변수 7개 + `oso_ch_preset`(`W/oso_cheat.py:24`·`:48`)이고 설정 파일(`ososet0~9`)에도 쓰고 읽는다(`W/oso_sets.py:59`·`:67~68`). 기사단 군대 지휘 — 따로 치트 화면이 없고 치트 줄과 `군사 예산 +100만` 버튼이 기사단 요새 치트 화면(`prsnt_oso_cheat`) 안에 있다(17단계가 끼워 넣음 `W/oso_cheat.py:175~183`, `W/omcs_patch.py:230`). 군사 지휘 설정 화면(`W/omcs_ui.py:141~162`)에는 치트 칸도 버튼도 없다.
- 증거: 사용자 결정 U8, 화면 규칙 R22(`docs/final2/work/RULES2.md`). `W/test_oso_cheat.py:100`은 새 세계의 설정 화면 글자에 `치트`가 있는 것을 정답으로 본다.
- 바라는 동작: 새 게임과 치트를 쓴 적 없는 세이브에서는 기사단 요새 설정 화면에 `치트 사용` 칸만 보이고 `치트` 버튼은 없다. 칸을 켜면 그 줄에 `치트` 버튼과 설명이 나타난다. 칸을 끄면 버튼이 사라지고 켜 두었던 치트 8개가 모두 꺼진다(지은 시설·더한 자금은 남는다). 군사 지휘 설정 화면에도 같은 이름의 칸이 있고(같은 값을 본다) 켜면 그 옆에 `치트` 버튼이 나와 같은 치트 화면을 연다. 치트를 켠 채 저장한 옛 세이브는 불러오면 칸이 켜진 채로 열린다(쓰던 치트가 버튼 없이 숨어서 돌지 않게).
- 방법:
  1. 값: 세이브별 전역 변수 `oso_cheat`(0 = 끔) 하나. OSO 변수 배치의 맨 끝에 더한다. 두 곳을 함께 고친다: ① 변수 목록을 조립하는 `W/oso_patch.py:68~79`의 `allv` 맨 끝 줄(`:79` `+ [f'oso_c_{k}' for k in late26])`) 뒤에 `+ ['oso_cheat']`를 더한다(`:77`의 `+ ['oso_ch_preset']`처럼 이름 그대로. `oso_c_` 접두를 붙이는 목록에 넣지 않는다). 이것을 빠뜨리면 변수가 표에 들지 않아 배치 검사에서 빌드가 멈춘다. ② `W/oso_layout.json`을 16단계의 `--update-layout` 인자로 다시 쓴다(`W/oso_patch.py:590`·`:604`. 이 인자는 OSO에서 실제로 쓰는 것이라 BLD의 `BLD-X01`이 지우지 않는다). 결과는 2270번, 271개(선례 `oso_c_ei_repeat` 2269 — `docs/oso/OSO_11_SAVE_COMPATIBILITY.md:181`. OMCS 2400 앞 빈칸이라 다른 변수 번호는 그대로). 설정 파일 키로 두지 않는다(세이브마다 따로 켜는 값이고 기준인 `nfr_cheat`도 세이브 변수다). 두 모드가 한 변수를 쓰는 까닭: 치트 화면이 하나다.
  2. 기사단 요새 설정 화면: 치트 줄 왼쪽에 체크박스(자리 104·219)와 글 `치트 사용`(140·215, 새 문구 `set_cheat`)을 둔다(글 끝 x 228 — 아이콘 357보다 왼쪽, `tmp_OSO2/widths.py` 출력). 체크박스의 화면 칸은 `UI_SLOT + 36`이다(`W/oso_cheat.py:29`의 `SET_SLOT = 33` 옆에 `USE_SLOT = 36`). 설정 화면이 쓰는 칸은 30(기능 사용)·31(완료)·32(수치 설정)·35(가져오기 횟수)(`W/oso_patch.py:441~461`), 33(`W/oso_cheat.py:29`), 34(`W/oso_sets.py:24`)이고 17단계 버튼은 1040(`ENTRY_SLOT`)이라 36은 비어 있다. 체크박스를 만든 바로 뒤에 `overlay_set_val reg20 oso_cheat`로 지금 값을 보인다(같은 화면의 `:444~445` `keep(35)` · `overlay_set_val reg20 oso_c_ei_repeat`와 같은 꼴). `W/oso_cheat.py:167~171` `settings_button`: 아이콘·버튼·설명(`ld`)을 `try_begin` · `eq oso_cheat 1` · (지금 연산) · `else_try_begin` · `troop_set_slot {STORE} {UI_SLOT + SET_SLOT} -1` · `end_try`로 한다. **이 설정 화면은 화면 칸을 비우지 않는다**(`:434~453`에 `reset`이 없다). 버튼을 그리지 않을 때 칸 33에 지난번 오버레이 번호가 남으면, 그 번호를 이번에 `설정 파일` 버튼이 받아 그 버튼을 눌렀을 때 치트 화면이 열린다 — 그래서 그리지 않는 갈래에서 칸을 -1로 지운다. 이벤트(`ev`, `:171`)에도 `eq oso_cheat 1`을 `eq :l0 :l5` 앞에 넣는다(이중 방어). 체크박스 이벤트: `troop_get_slot :l5 {STORE} {UI_SLOT + USE_SLOT}` · `try_begin` · `eq :l0 :l5` · `assign oso_cheat :l1` · `val_clamp oso_cheat 0 2` · `try_begin` · `eq oso_cheat 0` · (`W/oso_cheat.py:48` `VARS_FILE`의 8개를 0으로) · `end_try` · `start_presentation {SETTINGS}` · `end_try`(다시 열어 버튼을 그리거나 지운다). `settings_button`이 돌려주는 `ld`·`ev`에 넣으면 `W/oso_patch.py:451~453`의 끼우는 자리는 그대로다.
  3. 군사 지휘 설정 화면(`W/omcs_ui.py:145~161`): 첫 줄 오른쪽에 체크박스(524·574)와 글 `치트 사용`(560·568, 기사단 요새 쪽 문구를 그대로 씀), `eq oso_cheat 1`일 때만 작은 버튼 `치트`(왼쪽 끝 700, y 568, 폭 96, 문구 `ch_open` — 16단계 문구 `qstr_oso_ch_open`을 그대로 쓴다. 모형에서 글 끝 x 648, 버튼 700~796, 여백 `btn_slack` 21.3: `tmp_OSO2/widths3.py` 출력). 작은 버튼 도우미가 필요하므로 `:97`의 `reset, _, _, gbutton, panel, on, ptext = O.ui_kit(…)`에서 셋째 `_`를 `tbutton`으로 받는다(`ui_kit`이 돌려주는 차례는 `reset, head, tbutton, gbutton, panel, on, ptext`: `W/oso_ui.py:131`). 화면 칸은 `s + 4`(체크박스)·`s + 5`(버튼)이고 `:145`의 `reset([s + k for k in range(5)] + …)`를 `range(6)`으로 한다(지금 쓰는 칸은 `s`~`s + 3`이라 둘 다 비어 있고, 이 화면은 머리에서 칸을 -1로 비우므로 버튼을 그리지 않을 때 따로 지울 것이 없다). 체크박스를 만든 뒤 `overlay_set_val reg20 oso_cheat`. 이벤트(`eq oso_confirm 0` 갈래 안, `:155` 옆): `*on(s + 4, [`assign oso_cheat :l1`, `val_clamp oso_cheat 0 2`, `try_begin`, `eq oso_cheat 0`, (`oso_cheat.VARS_FILE`의 8개를 0으로), `end_try`, me])`, `*on(s + 5, ['start_presentation prsnt_oso_cheat'])`. 치트 화면의 `완료`·Esc는 지금처럼 기사단 요새 설정 화면으로 간다: 16단계 화면이 17단계 화면 이름을 가리킬 수 없고, 연 곳으로 돌려보내려면 17단계가 16단계 치트 화면의 복귀 연산을 고쳐야 해서 넣지 않았다(이 지시서이 정한 세부다).
  4. 옛 세이브: 불러오기·게임 시작 끝(`W/oso_patch.py:199`, `oso_cfg_load` 뒤)에 `try_begin` · `eq oso_cheat 0` · (`VARS_FILE` 8개 가운데 하나라도 1) · `assign oso_cheat 1` · `end_try`. '하나라도'는 `or:` 접두 줄로 잇는다(선례 `W/oso_cheat.py:83` `or:eq oso_ch_allord 1`).
  5. 꺼진 채 치트 화면이 열리려 할 때: `prsnt_oso_cheat` 불러오기 블록(`W/oso_cheat.py:133`)의 처음 두 연산 `'presentation_set_duration 999999', 'set_fixed_point_multiplier 1000'` **바로 뒤**에 `try_begin` · `!eq oso_cheat 1` · `presentation_set_duration 0` · `end_try`를 넣는다(기준 `W/nfr_ui.py:214`와 같은 꼴). 맨 앞에 넣으면 뒤따르는 `999999`가 0을 덮어 닫히지 않는다. 나머지 본문을 `else_try_begin`으로 감싸지 않는다: 17단계가 이 블록 끝에 `군사 예산 +100만` 버튼 연산을 덧붙이므로(`W/omcs_patch.py:230~235`) 블록 끝은 지금 꼴 그대로여야 한다. 칸은 설정 화면에만 있어 치트 화면 안에서는 끌 수 없으므로 이것은 방어다.
  6. 설정 파일: `oso_set_read`의 치트 읽기(`W/oso_sets.py:67~68`)를 `eq oso_cheat 1`일 때만 한다(꺼 둔 세이브에서 파일을 불러와도 치트가 켜지지 않는다). 쓰기(`:59`)는 그대로.
- 미치는 곳: 같은 파일: `W/oso_patch.py`(`OSO2-C06`·`U14`·`OSO2-C03` 뒤), `W/oso_cheat.py`(`R2-C01`·`R2-C14` 앞), `W/omcs_ui.py`(`R2-C11`·`R2-C14` 앞), `W/oso_const.py`(이 항목이 `TEXTS_F2`를 만들고 `set_cheat`를 넣는다. 머리말). `W/oso_ckstat.py`는 고치지 않는다(치트 능력치 수정은 치트 화면에서만 열린다 `W/oso_cheat.py:163`). 고칠 시험: `W/test_oso_eximp.py:178`(`lay_[-1] == 'oso_c_ei_repeat' and len(lay_) == 270` → 끝 이름 `'oso_cheat'`, 271. 변수 수를 단정하는 곳은 이 한 줄뿐이다: `W/test_oso*.py`·`W/test_omcs*.py`에서 `== 270`·`2269` 검색), `W/test_oso.py:3455`(`tl`에 `len(O.TEXTS_F2)`. 머리말), `W/test_oso_sets.py:57~61`(쓰기 → 읽기 왕복: `oso_ch_free`·`oso_ch_preset`이 파일에서 되돌아오는 것을 단정한다. 방법 6 뒤에는 `oso_cheat`가 0인 세계에서 읽지 않으므로 `:57`의 세계에 `vm.s('oso_cheat', 1)`을 준다), `W/test_oso_sets.py:125`와 `W/test_oso_cheat.py:100`(둘 다 새 세계의 설정 화면에서 `'치트' in tx`를 단정한다 — `치트 사용` 글 때문에 뜻 없이 참이 되므로 문구가 정확히 `치트`인 게임 버튼의 수로 바꾼다), `W/test_oso_cheat.py:101`(설정 → 치트: 누르기 전에 `vm.s('oso_cheat', 1)`로 다시 불러온다), `W/test_oso_cheat.py:85`(치트 화면을 여는 세계에 `oso_cheat = 1`. 주지 않으면 방법 5가 닫는다). `W/test_ui_icons.py`의 `'prsnt_oso_settings': 'check stats cmd cheat'`는 그대로 참(아이콘은 조건 블록 안이어도 연산으로 남는다). `W/test_omcs_core.py:270~276`(군사 지휘 설정 화면의 칸·버튼 단정)은 그대로 참. 중립 국가 쪽은 바꾸지 않는다(기준). 문서: `docs/oso/OSO_20_ORDERS_RECHECK.md:68`(진입 줄에 `치트 사용` 칸). 변수 수를 적은 문서 줄(`HANDOFF.md:89`, `docs/oso/OSO_11_SAVE_COMPATIBILITY.md:20`과 새 변수의 기록 줄)은 지시서 3의 `OSO2-D02`가 고친다.
- 통과 조건: `W/test_oso_cheat.py`에 `치트 사용 칸` 시험을 더한다 — ① 새 세계(`oso_cheat` 0)의 설정 화면에 문구가 `치트`인 게임 버튼이 0개(지금 1개), 글 `치트 사용`이 있다. ② 칸을 켜면 버튼 1개, `not TO.overlaps(vm)`. ③ `oso_ch_free = 1`·`oso_ch_preset = 1`로 두고 칸을 끄면 8개가 모두 0. ④ `oso_cheat = 0`·`oso_ch_free = 1`인 세계에서 불러오기 끝 연산 뒤 `oso_cheat == 1`. ⑤ `oso_cheat = 0`에서 치트가 켜진 설정 파일을 `oso_set_read`로 읽어도 `oso_ch_*`가 0. ⑥ `oso_cheat = 0`에서 `prsnt_oso_cheat`를 열면 닫힌다(`vm.closed`). ⑦ 칸을 켰다 끈 뒤 `설정 파일` 버튼을 누르면 `vm.opened[-1]`이 설정 파일 화면이다(치트 화면이 아니다 — 칸 33을 지우지 않으면 여기서 실패한다). ⑧ 변수 배치: `W/test_oso_eximp.py:178`이 끝 이름 `oso_cheat`·271개로 통과한다. `W/test_omcs_core.py:272~276` 자리(군사 지휘 설정 화면을 여는 시험)에 같은 ①·②를 군사 지휘 설정 화면으로 더하고, 버튼을 누르면 `vm.opened[-1] == 'prsnt_oso_cheat'`.
- 게임 확인: OSO2-G16 — 치트를 쓴 적 없는 세이브: 설정 화면에 `치트 사용` 칸만. 켜면 `치트` 버튼, 치트 화면에서 `비용 무료`를 켜고 돌아와 칸을 끄면 버튼이 사라지고 다시 켜서 들어가면 `비용 무료`가 꺼져 있다. 군사 지휘 설정 화면에서도 칸과 버튼이 같은 값으로 보인다. 치트를 켠 채 저장한 옛 세이브를 불러오면 칸이 켜져 있다.
- 세이브·번호: 새 전역 변수 `oso_cheat` 1개(OSO 배치 끝 2270). 옛 세이브에서 0 → 방법 4가 쓰던 치트가 있으면 1로 올린다(없으면 0 = 버튼 숨김, 치트 효과는 원래 없음). 새 문구 1개(`set_cheat`, 16단계 `TEXTS_F2`의 첫 문구). 새 스크립트 없음. 화면 칸은 화면용 임시 값이다.

### OSO2-C05 (하) 값이 가격대 경계에 걸린 장비가 어느 갈래에도 들지 않는다
- 묶음: 코드
- 원장·시나리오: OSO2-L05·OSO2-L06, OSO2-G07·OSO2-G08
- 지금: `W/oso_orders.py:221~241` `categories()`가 원본 갈래의 가격대를 그대로 받고 `:264~288` `split_cats`가 그 안을 나눈다(최저가 <= 값 < 최고가). 원본 가격대 사이에 값 1짜리 틈이 있다.
- 증거: `tmp_OSO2/check_shop.out` — 조각 42개, 어느 조각에도 없는 아이템 4개: `itm_armet_normal`·`itm_armet_plumed`·`itm_armet_open`·`itm_armet_open_plumed`(종류 12, 값 624). 틈은 여섯 곳이다: 몸통(종류 13) 7199·3799·749, 투구(종류 12) 1949·1449·624. 지금 아이템이 걸리는 값은 624뿐이다. `[122,624)` 조각의 후보는 44개.
- 바라는 동작: 연습·튜토리얼·투기장 아이템과 값 0만 빼고 모든 장비가 어느 한 갈래에 나온다. 값 624인 아멧 투구 넷이 투구 갈래에 보인다.
- 방법: `categories()`에서 `split_cats`에 넘기기 전에(`:241`의 `return` 앞) 틈을 닫는다. **`cats` 목록의 차례는 바꾸지 않는다**(갈래 번호가 그 차례다. 원본은 값이 큰 갈래부터 놓는다). 종류(`cats[k][1]`)마다 그 종류인 갈래의 자리 번호를 최저가 오름차순으로 따로 늘어놓고, 그 줄에서 이웃한 두 갈래(아래 a, 위 b)에 대해 `cats[a]`의 최고가가 `cats[b]`의 최저가보다 작으면 **`cats[a]`의 최고가만 `cats[b]`의 최저가로** 바꾼다(튜플의 셋째 값. 이름·종류·최저가·자리는 그대로). 여섯 틈이 모두 닫히고, 624 투구 넷은 `[122,625)` 조각에 들어 48개가 된다(90 이하라 조각 수 42 그대로). 조각을 새로 만들지 않는 까닭: 갈래 번호(`oso_ck_cat`에 남는 값)가 밀리지 않는다.
- 미치는 곳: 같은 파일: `U19-나`·`R2-WC14`·`R2-WC20`(다른 줄). `W/test_oso_orders.py:317~328`(조각이 갈래를 빠짐·겹침 없이 나눔)은 고칠 것이 없다: `:318`이 `OD.categories()`의 결과를 그대로 받아 같은 이름의 조각끼리만 견주므로 넓힌 뒤에도 참이다. 원본 작전실 대화로 여는 상점(나누지 않은 25갈래)은 원본 스크립트의 가격대를 쓰므로 이 수정이 닿지 않는다(그 경로의 가격대 연산은 열어 보지 않았다). 문서 `docs/FEATURES.md:153`·`docs/oso/OSO_DECISIONS.md:132`는 고친 뒤 사실과 같아진다(`OSO2-D07`).
- 통과 조건: `OSO2-T05`의 시험(지금 4개가 걸려 실패, 고친 뒤 통과). `W/test_oso_orders.py:317~328`이 그대로 통과한다(갈래 이름의 차례와 조각 번호가 고치기 전과 같다).
- 게임 확인: OSO2-G08 — 투구 갈래를 넘기다 값 624인 아멧 투구 넷이 보인다. 갈래 수 표시는 `(n/42)` 그대로.
- 세이브·번호: 새 레코드 없음. 갈래 수·차례가 같아 `oso_ck_cat`에 남은 값이 같은 갈래를 가리킨다.

### OSO2-T05 (하) 거르기를 통과한 장비가 모두 어느 조각에 드는지 보지 않는다
- 묶음: 코드
- 원장·시나리오: OSO2-L06, 없음
- 지금: `W/test_oso_orders.py:317~328` — 조각이 원본 갈래 안을 빠짐·겹침 없이 나누는지만 본다.
- 증거: `tmp_OSO2/check_shop.out`(4개 빠짐인데 시험 통과).
- 바라는 동작: 해당 없음(시험).
- 방법: 같은 자리에 `거르기를 통과한 장비는 모두 한 조각에 든다`를 더한다 — `shop_ok`(`W/oso_orders.py:260~261`)를 통과하고 종류가 갈래 종류에 드는 아이템 전부에 대해, 그 아이템을 받는 조각이 정확히 하나.
- 미치는 곳: `OSO2-C05`와 한 묶음.
- 통과 조건: `OSO2-C05`와 한 묶음으로 넣는다 — 이 단정을 먼저 쓰면 `OSO2-C05` 전의 코드에서 실패하고(걸리는 아이템 4개), `OSO2-C05`를 넣은 뒤 통과한다.
- 게임 확인: 없음
- 세이브·번호: 해당 없음.

### OSO2-T06 (하) 가져오기로 개인 기사단 지부 등급을 옮길 때 건설 조건을 검사한다 (U9)
- 묶음: 코드
- 원장·시나리오: OSO2-L22, OSO2-G29
- 지금: 건설 화면이 쓰는 조건 스크립트는 `oso_fac_info <시설>`이다(`W/oso_scripts.py:327~338`, reg4 = 선행 충족). 지부(`cko`)의 조건은 `W/oso_patch.py:522~526`이 그 끝에 붙인다: 등급 0일 때 명예가 `orders.cko_honor`(30) 미만이거나 쿠알리스 보석이 `orders.cko_gems`(1개) 미만이면 reg4 = 0(`W/oso.json:37`). `oso_build_start`는 `eq reg4 1`일 때만 짓는다(`W/oso_scripts.py:375`). 건설 화면 표시는 `W/oso_orders.py:567~572`. 가져오기(`W/oso_eximp.py:255~259`)는 시설마다 파일 등급이 높으면 조건 검사 없이 `assign oso_lv_<시설>`을 한다.
- 증거: 사용자 결정 U9. `HANDOFF.md:140`('명예·보석 조건 없이 그 등급이 된다(OSX-D02) … 막을지 둘지 정해야 한다').
- 바라는 동작: 명예나 보석이 모자란 게임에서 지부 등급이 든 파일을 가져오면 다른 시설은 오르고 지부는 그대로다. 미리보기의 시설 줄이 `시설: n개의 등급이 오릅니다(개인 기사단 지부는 건설 조건 미달로 그대로).`로 바뀌고(n에 지부는 들지 않는다), 가져온 뒤 상태 줄이 `파일 n에서 가져왔습니다(지부는 건설 조건 미달로 그대로).`가 된다. 조건을 갖춘 게임에서는 지금처럼 지부도 오른다. 못 옮긴 지부는 조건을 갖춘 뒤 시설 화면에서 짓는다.
- 방법: `oso_ei_import`의 시설 갈래(`W/oso_eximp.py:254~260`)에서 지부만 따로 다룬다(시설을 도는 차례는 그대로).
  1. 판정: 시설 반복(`:255~259`: `dget :l14` → `gt :l14 oso_lv_<시설>` → 등급 옮김 + `radd('bld', 1)` + 공사 취소)에서 시설이 `cko`일 때만, `gt :l14 oso_lv_cko` 안쪽을 이렇게 한다: `assign :l8 1` · `try_begin` · `eq oso_lv_cko 0` · `call_script oso_fac_info <지부 번호>` · `assign :l8 reg4` · `end_try` · `try_begin` · `eq :l8 1` · (지금의 옮김 연산) · `else_try_begin` · `rset('ckoreq', 1)` · `end_try`. 지역 변수 `:l8`은 이 스크립트에서 비어 있다(쓰는 것은 `:l0~:l7`·`:l10~:l64`·`:l99`). `oso_fac_info`가 reg0~reg7을 바꾸므로 결과를 부른 바로 다음 연산에서 `:l8`에 옮긴다. 미리보기(셋째 인자 0)와 적용(1)에서 같은 판정을 한다(미리보기와 적용 결과가 같아야 한다: `W/test_oso_eximp.py:129~133`). 보석은 쓰지 않는다(가져오기는 다른 시설의 건설비도 받지 않는다. 이 지시서이 정한 세부다). 지부는 등급이 1뿐이고 선행 시설이 없다(`W/oso.json:33`).
  2. 결과 칸: `R`(`:44~` 결과 키 표, 지금 0~16)에 새 키 `ckoreq = 17`. 슬롯은 `EI_R + 17` = 127이고 결과 칸 110~129는 스크립트 머리가 부를 때마다 0으로 지우므로(`try_for_range :l10 0 20`) 비어 있고 지난 값이 남지 않는다.
  3. 미리보기(`:367`): `ckoreq`가 1이면 `ei_pv_bld` 대신 새 문구 `ei_pv_bld_cko` `시설: {reg1}개의 등급이 오릅니다(개인 기사단 지부는 건설 조건 미달로 그대로).`를 그 줄에 그린다(줄 수를 늘리지 않는다 — 미리보기는 10줄까지이고 창고 줄의 선례 `:368` `ei_pv_noroom`과 같은 방식).
  4. 적용 뒤 상태 줄: 화면을 다시 열면 미리보기가 결과 칸을 다시 계산해 지우므로(가져온 갈래는 건너뛴다) 적용 결과는 상태 값 `EI_MSG`로만 남길 수 있다. **확인 버튼 이벤트**(`:400` 근처: `call_script oso_ei_import :l30 :l31 1` · `store_add :l4 reg0 20` · `troop_set_slot {S2} {EI_MSG} :l4` · `me`)에서 `store_add :l4 reg0 20` 바로 뒤에 `try_begin` · `eq :l4 20` · `troop_slot_eq {S2} {EI_R + 17} 1` · `assign :l4 30` · `end_try`를 넣는다. 상태 줄(`:376~379`)에는 `else_try_begin` · `eq :l46 30` · `text('ei_m_in_cko', 500, 592, TF_CENTER)` 갈래를 `gt :l46 20`(실패 문구) 갈래 **앞**에 둔다. 새 문구 `ei_m_in_cko` `파일 {reg1}에서 가져왔습니다(지부는 건설 조건 미달로 그대로).`(모형 폭 550, 가운데 500 기준 x 225~775. 같은 자리의 `ei_m_help`는 607이다: `tmp_OSO2/widths3.py` 출력).
  새 문구 둘은 16단계 `TEXTS_F2` 끝에 더한다(머리말. `TEXTS_EI`에 더하지 않는다).
- 미치는 곳: `W/test_oso_eximp.py:129~133`(미리보기와 적용 결과가 같다 — `ckoreq`도 같아야 함), `:182`, `:298`(미리보기 줄 수 그대로). 문서: `HANDOFF.md:140`(막기로 정해 고쳤다는 사실로), `docs/FEATURES.md:223`(알려진 제한 `개인 기사단 지부도 조건(명예·보석) 없이 그 등급이 된다` — 고친 뒤 틀린 줄이 되므로 고친 동작으로 바꾼다). `docs/oso/OSO_18_EXPORT_IMPORT.md`에는 이 동작을 적은 줄이 없다(`지부`·`조건` 검색).
- 통과 조건: `W/test_oso_eximp.py`에 `지부는 건설 조건을 본다`를 더한다 — ① 명예 0·보석 0, 파일의 지부 등급 1, 다른 시설 하나가 더 높은 세계에서 `vm.run('oso_ei_import', 1, 1, 1)` 뒤 `oso_lv_cko == 0`(지금 1), 다른 시설은 오름, 결과 `ckoreq == 1`, `bld`에 지부가 세어지지 않음. ② 같은 세계의 미리보기 글자에 `개인 기사단 지부는 건설 조건 미달로 그대로`가 있고 줄 수가 고치기 전과 같다. ③ 명예 30·보석 1인 세계에서는 `oso_lv_cko == 1`, `ckoreq == 0`, 보석 수 그대로. ④ 이미 지부가 있는 세계(`oso_lv_cko` 1)는 검사하지 않음. ⑤ ①의 세계에서 화면의 확인 버튼을 누른 뒤 `EI_MSG` 슬롯이 30이고 다시 연 화면의 글자에 `지부는 건설 조건 미달로 그대로`가 있다(지금 20, 글자 없음). ③의 세계에서는 20.
- 게임 확인: OSO2-G29 — 새 게임(명예·보석 미달)에서 지부 등급이 있는 파일의 시설 갈래 미리보기에 위 문구가 보이고, 가져온 뒤 시설 화면에서 지부는 0등급, 상태 줄에 까닭이 보인다.
- 세이브·번호: 새 전역 변수 없음. 결과 칸 1개(화면용 보관 병종 슬롯, 세이브에 뜻 없는 임시 값). 새 문구 2개.

### OSO2-T07 (하) 운영 기록 52번의 보고 화면 문구를 단정하지 않는다
- 묶음: 코드
- 원장·시나리오: OSO2-L28, OSO2-G12
- 지금: `W/test_oso_ckstat.py:172`는 기록 종류 번호(`C.LOG_KIND` 52)와 기록 칸만 본다. 문구는 `W/oso_ckstat.py:105` `rp_52` `{reg1}일: {s1} 능력치 수정 {reg2}곳, {reg3} 디나르`. 보고 화면은 `LOG_KINDS`의 종류마다 `rp_<번호>` 줄을 그리고(`W/oso_screens.py:514`) 52는 `LOG_KINDS`에 `ck_stat`으로 들어 있다(`W/oso_const.py:100`). 이름 칸은 병종의 단수 이름이다(`W/oso_screens.py:512` `str_store_troop_name 1 :l9`). 31~40번은 `W/test_oso.py:3730~3735`가 `vm.run('oso_log', k, pk, 3, 400)` 뒤 보고 화면 글자로 단정한다.
- 증거: `git grep -n "능력치 수정 [0-9]곳" -- tools/wbmerge/test_oso.py tools/wbmerge/test_oso_ckstat.py` 0건.
- 바라는 동작: 해당 없음(시험).
- 방법: 보고 화면을 이미 여는 `W/test_oso.py`의 `vm_p9_tests`(`:3696~`)에 더한다. 31~40번 단정(`:3733~3735`) 바로 뒤, 종류 번호 단정(`:3736`) 앞에: `vm.day = 52` · `vm.run('oso_log', O.LOG_KINDS['ck_stat'], pk, 3, 400)` · 쪽 번호 슬롯(`O.REP_PAGE`)을 0으로 · `tx = load()` 뒤 `'52일: trp_phoenix_knight 능력치 수정 3곳, 400 디나르' in tx`. 그 함수의 `pk`는 `trp_phoenix_knight`이고 해석기는 병종 이름 자리에 id를 쓴다(`:3733`의 기대 문구와 같은 꼴).
- 미치는 곳: `W/test_oso.py:3736`(종류 번호 1~52 단정)과 그 뒤 단정(`:3737~`, 기록 30건 순환)은 그대로 참(기록 한 건이 더 들어갈 뿐이고 뒤에서 40건을 새로 넣는다).
- 통과 조건: 위 단정이 통과한다(지금 코드에서도 통과해야 한다 — 굳히는 시험. 실패하면 보고 화면의 52번 줄 결함으로 보고한다). `grep -c "능력치 수정 3곳" tools/wbmerge/test_oso.py`가 1 이상(지금 0).
- 게임 확인: 없음
- 세이브·번호: 해당 없음.

### OSO2-T08 (하) 관계 맞추기에서 건너뛰는 세력과 범위 양 끝을 단정하지 않는다
- 묶음: 코드
- 원장·시나리오: OSO2-L23, OSO2-G30·OSO2-G31
- 지금: `W/omcs_banner.py:25~27`·`:30~37` — `fac_militia`부터 `fac_noble_refugees`까지 돌고 `fac_player_knights`·`fac_noldor_castle`·`fac_custom_knights_1~7`·DFES 국가를 건너뛴다. `W/test_omcs_order.py:169~185`는 놀도르·놀도르 성·`fac_player_knights`·DFES 국가·자기 자신·부대 없음만 본다. 17단계 입력(`build/final2/base/base16/factions.txt`)에서 `fac_militia` 바로 앞 세력은 `fac_kingdoms_end`이고 `fac_noble_refugees`는 마지막 세력이다(뒤에 세력이 없다).
- 증거: `grep -c "custom_knights\|fac_militia\|noble_refugees" tools/wbmerge/test_omcs_order.py` = 0.
- 바라는 동작: 해당 없음(시험).
- 방법: `:172~180`의 반복 안에서 관계 표(`vm.relation`)에 세력 다섯을 더해 단정한다(플레이어 세력과의 관계와 군대 세력과의 관계를 서로 다른 값으로 두고 `omcs_banner_all`을 돌린다) — ① `fac_custom_knights_1`과 `fac_custom_knights_7`: 군대 세력과의 관계가 그대로. ② `fac_militia`와 `fac_noble_refugees`(범위 양 끝): 플레이어 관계로 맞춰짐. ③ `fac_kingdoms_end`(범위 바로 앞): 그대로. ④ `vm.N['fac'][-1] == 'fac_noble_refugees'`(범위 끝이 마지막 세력 — 뒤에 세력이 생기면 이 단정이 알려 준다).
- 미치는 곳: 생성기는 고치지 않는다. 같은 반복의 기존 단정(`:177~179`)은 표에 세력을 더해도 그대로 참.
- 통과 조건: 새 단정 통과(지금 코드에서도 통과해야 한다 — 굳히는 시험). `grep -c "custom_knights" tools/wbmerge/test_omcs_order.py`가 1 이상(지금 0). 실패하면 생성기 결함으로 보고한다.
- 게임 확인: 없음
- 세이브·번호: 해당 없음.

### OSO2-X01 (하) 상점 순회 끝이 16단계의 아이템 수로 굳는다
- 묶음: 코드
- 원장·시나리오: OSO2-L05, 없음
- 지금: `W/oso_orders.py:397~403` `wardrobe_fix`가 원본 `prepare_dummy_and_wardrobe_for_upgrade`의 순회 끝을 16단계 시점의 아이템 수(2835)로 바꾼다(해독 `try_for_range :l9 0 2835`). 뒤 단계가 아이템을 더하면 그 아이템은 상점에 나오지 않는다. 지금은 `base15`부터 끝 모듈까지 2835로 같다(`HANDOFF.md:15`). 시험 묶음에서 끝 모듈을 받는 시험은 `test_ui_icons.py "$B/module"` 하나다(`W/runall.sh:15`). 묶음 건수는 BLD의 `BLD-C08`이 `EXPECT`로 굳히고 `BLD-T02` 뒤 62다(지시서 1에서 BLD가 이 단위보다 먼저다).
- 증거: `build/final2/g1b/scratch/OSO2/dec_scripts1.txt`의 해당 스크립트. 뒤 단계에 이 수를 견주는 검사가 없다.
- 바라는 동작: 보이는 것은 같다. 뒤 단계가 아이템을 더한 빌드는 시험에서 걸린다.
- 방법: ① 끝 모듈을 받는 새 시험 `W/test_oso_late.py <끝 모듈>`을 만든다. 단정 `상점 순회 끝 = 끝 모듈의 아이템 수`: 끝 모듈 `scripts.txt`의 그 스크립트에서 순회 끝 값을 읽어 `item_kinds1.txt`의 아이템 수와 견준다. 견주는 부분을 함수 하나로 두고, 같은 시험 안에서 '아이템 수 + 1'을 넣어 부르면 거짓이 나오는 것도 단정한다(검사가 실제로 가른다는 확인). 새 시험 파일은 BLD의 `BLD-T03`이 정한 꼴을 따른다(지시서 1에서 BLD가 먼저라 `test_build_tools.py`의 단정이 새 `tools/wbmerge/test_*.py`에도 걸린다): 기본 입력 경로를 두지 않고, 직접 실행할 때 인자가 없으면 `raise SystemExit('사용: py -I -X utf8 tools/wbmerge/test_oso_late.py <체인 출력의 module 폴더>')`로 `사용:` 글과 0이 아닌 코드로 끝난다. ② `W/runall.sh:15`의 `run ui_icons …` 옆에 `run oso_late $P tools/wbmerge/test_oso_late.py "$B/module" &`를 더하고 **`EXPECT`를 그 파일에 적힌 값에서 1 올린다**(BLD의 `BLD-C08`·`BLD-T02` 뒤 62이므로 63. `BLD-C08`의 머리말 규칙: 시험 줄을 더하면 `EXPECT`를 함께 고친다). 입력 폴더 `$B/module`은 BLD의 `BLD-T04`가 묶음의 입력으로 허락하는 이름(단계 이름·`BASES` 값·`module`)이다. ③ 계약 한 줄을 `W/README.md`의 16단계 줄에 더한다('16단계 뒤에 아이템을 더하는 단계는 이 순회 끝을 함께 고친다').
- 미치는 곳: `W/runall.sh`. `OSO2-X02`가 같은 새 시험 파일에 단정을 더한다. 묶음 건수를 적은 곳: BLD의 `BLD-T02`·`BLD-D05`가 `EXPECT`를 기준으로 삼으므로 문서는 따라온다. 지시서 2의 `U17`(CMP_MISC)은 이 뒤의 값에 1을 더한다(63 → 64). `test_build_tools.py`의 '`EXPECT` = `run` 호출 수' 단정(`BLD-C08`)이 이 줄을 세므로 `EXPECT`를 안 고치면 그 시험이 실패한다.
- 통과 조건: `py -I -X utf8 tools/wbmerge/test_oso_late.py <끝 모듈> < /dev/null`이 rc 0(지금은 파일이 없어 실패). 인자 없이 돌리면 `사용:`으로 시작하는 글과 0이 아닌 코드. `grep -c "^EXPECT=63" tools/wbmerge/runall.sh`가 1(이 항목 전 0, 그때 값은 62). 전체 묶음의 끝 줄이 `시험 63건, 실패 0건`.
- 게임 확인: 없음
- 세이브·번호: 해당 없음.

### OSO2-X02 (하) 야영 메뉴 머리 훅이 머리 구조를 대조하지 않는다
- 묶음: 코드
- 원장·시나리오: OSO2-L14, 없음
- 지금: `W/oso_patch.py:575~583` `camp_menu_hook` — `menu_camp` 머리 끝에 6연산을 붙이기만 한다(`upgrade_menu_hook` `:556~572`는 원본 구간을 대조). 끝 모듈의 머리는 `call_script qgp_sync` · `assign g_player_icon_state 0` · `set_background_mesh …` 뒤에 그 6연산이다(`build/final2/g1b/scratch/OSO2/dec.py build/er2/module menus '^menu_camp$'` 출력, 9연산).
- 증거: 위 해독. 머리 앞쪽에 화면을 열거나 다른 메뉴로 뛰는 연산이 생겨도 빌드가 멈추지 않는다.
- 바라는 동작: 보이는 것은 같다. 머리 구조가 달라진 입력에서는 빌드가 멈춘다.
- 방법: ① `camp_menu_hook`에서 붙이기 전에, 받은 머리(`:580`의 `head`)에 연산 이름이 `jump_to_menu`·`start_presentation`이거나 `change_screen_`으로 시작하는 연산이 있으면 `PortError('menu_camp 머리에 화면을 바꾸는 연산이 있다')`. ② `W/test_oso_late.py`(`OSO2-X01`)에 `야영 메뉴 머리의 OSO 복귀 훅`을 더한다: 끝 모듈 `menu_camp` 머리에 그 6연산이 이어서 들어 있고, **그 앞**에 화면을 바꾸는 연산이 없다(훅 뒤에 뒤 단계가 무엇을 붙였는지는 보지 않는다 — 뒤 단계가 머리 끝에 연산을 더하는 것은 막지 않는다). ③ `W/README.md`의 16단계 줄에 계약 한 줄('`menu_camp` 머리에 화면을 바꾸는 연산을 넣는 단계는 OSO 복귀 훅 뒤에 둔다').
- 미치는 곳: 같은 파일: `OSO2-C06`·`U14`·`OSO2-C03`·`OSO2-U03`. `W/test_oso_ckstat.py:319~326`(야영 메뉴 머리 = 원본 + 6연산)은 그대로.
- 통과 조건: `W/test_oso.py`의 `error_tests`(`:3745~`, `refuses(이름, 함수)`가 `PortError`를 기대하는 자리)에 `야영 메뉴 머리에 화면 전환`을 더한다 — 입력 사본의 `menus.txt`에서 `menu_camp` 머리에 `jump_to_menu` 연산 하나를 끼운 뒤 `O.build`를 부르면 `PortError`(지금은 오류 없이 지어진다). `W/test_oso_late.py`의 ② 단정이 끝 모듈에서 통과한다.
- 게임 확인: 없음
- 세이브·번호: 해당 없음.

### R2-C01 (하) 치트 `즉시 건설`을 켜도 `기간 7일`·`7일 뒤 완공`이라 적는다
- 묶음: 코드
- 원장·시나리오: 없음, OSO2-G16(치트 화면)에서 이어 확인
- 지금: 확인 패널 문구 `fc_cf_build` `…기간 {reg3}일`(`W/oso_const.py:333`, 그리는 곳 `W/oso_screens.py:596~601`), 알림 `fc_started` `…({reg2}일 뒤 완공)`(`W/oso_const.py:335`, 내는 곳 `W/oso_scripts.py:380` `oso_build_start`의 `display_message qstr_oso_fc_started 4474111`). 치트 훅(`W/oso_cheat.py:79~80`)은 완공 시각만 지금으로 바꾸고 바로 `oso_build_check`를 부른다. `oso_build_check`는 완공 알림 `fc_done`을 낸다(`W/oso_scripts.py:392`). 그래서 `즉시 건설`에서는 `…일 뒤 완공` 알림과 완공 알림이 잇달아 나간다.
- 증거: `verdict_C.md:77`(표 2 `C01`).
- 바라는 동작: `즉시 건설`이 켜져 있으면 확인 패널이 `…비용 n 디나르(기사단 자금에서), 바로 완공(치트)`라 적고, 알림은 `…공사가 끝났습니다.` 한 줄만 나온다.
- 방법: ① 새 문구 `fc_cf_build_now` `{s1} {reg1}등급을 짓습니다.^비용 {reg2} 디나르(기사단 자금에서), 바로 완공(치트)`(16단계 `TEXTS_F2` 끝). `W/oso_screens.py:598`에서 `eq oso_ch_build 1`이면 이 문구를, 아니면 `fc_cf_build`를 그린다. ② `W/oso_cheat.py`의 즉시 건설 훅(`:78~80`)에 `splice` 하나를 더한다: `splice(B, 'oso_build_start', ['display_message qstr_oso_fc_started 4474111'], before=['try_begin', '!eq oso_ch_build 1'], after=['end_try'])`. 완공 알림은 `oso_build_check`가 이미 내므로 더할 것이 없다.
- 미치는 곳: 같은 파일: `W/oso_cheat.py`(`OSO2-U03` 뒤), `W/oso_screens.py`(`R2-C10` 앞, 다른 화면). 고칠 시험: `W/test_oso_cheat.py:108~115` `end_hook_tests` — `oso_build_start`의 기대 본문 `st`를 훅 둘만 넣어 직접 조립해 `B[n] == w`로 단정한다(`:110~111`). 새 감싸기를 기대 본문에도 넣는다(`display_message qstr_oso_fc_started 4474111`의 앞에 `try_begin`·`!eq oso_ch_build 1`, 뒤에 `end_try`). 안 넣으면 `:115`가 실패한다. `기간 `을 단정하는 시험(`W/test_oso.py:1362`·`:1365`·`:1376`)은 치트를 끈 세계라 그대로 참.
- 통과 조건: `W/test_oso_cheat.py`에 더한다 — `oso_ch_build = 1`에서 `vm.run('oso_build_start', <시설>)` 뒤 `vm.msgs`에 `일 뒤 완공`이 든 줄이 없고(지금 있음) `공사가 끝났습니다`가 든 줄이 하나다. 같은 세계의 건설 확인 패널 글자에 `기간 `이 없고 `바로 완공(치트)`가 있다. `oso_ch_build = 0`에서는 `일 뒤 완공` 알림이 그대로 나온다.
- 게임 확인: 치트 `즉시 건설`을 켜고 시설 화면에서 `건설` → 확인 패널과 알림을 본다(시나리오 번호 없음).
- 세이브·번호: 새 문구 1개.

### R2-C10 (하) `비용 무료` 치트에서 승급소 줄이 `1명 명성 0, 보석 1개 = 0명`으로 보인다
- 묶음: 코드
- 원장·시나리오: 없음, 없음
- 지금: `W/oso_cheat.py:86`이 `oso_convert_plan`의 명성 값(`:l8`)과 보석 비율(`:l9`)을 0으로 한다. 줄 문구 `pm_conv_row`(`W/oso_const.py:287`)는 그 값을 그대로 찍는다(`W/oso_screens.py:663~666`).
- 증거: `verdict_C.md:82`(표 2 `C10`).
- 바라는 동작: `비용 무료`가 켜져 있으면 승급소 변환 줄이 `<원본> -> <결과>: 건강 n명, 비용 없음 (비용 무료 치트)`로 보인다.
- 방법: 새 문구 `pm_conv_row_free` `{s1} -> {s2}: 건강 {reg1}명, 비용 없음 (비용 무료 치트)`(16단계 `TEXTS_F2` 끝). `W/oso_screens.py:666`의 `row_btn('pm_conv_row', …)`를 `eq oso_ch_free 1`이면 새 문구로 그린다(같은 자리·같은 칸 번호). 능력치 수정의 비용 줄(`W/oso_ckstat.py:190` `cks_cost_free`)과 같은 말을 쓴다.
- 미치는 곳: 같은 파일: `W/oso_screens.py`(`R2-C01` 뒤, 다른 화면). `W/test_oso.py:1083~1084`(치트를 끈 세계의 줄 문구)는 그대로 참. 문서에 고칠 줄은 없다(`docs/oso/OSO_03_PROMOTION.md:56`은 치트를 끈 줄 문구라 그대로, `docs/oso/OSO_20_ORDERS_RECHECK.md:75`는 치트의 효과만 적는다).
- 통과 조건: `W/test_oso_cheat.py`에 더한다 — `oso_ch_free = 1`에서 승급소 화면 글자에 `보석 1개 = 0명`이 없고(지금 있음) `비용 없음 (비용 무료 치트)`가 든 줄이 둘.
- 게임 확인: 치트 `비용 무료`를 켜고 승급소를 연다(시나리오 번호 없음).
- 세이브·번호: 새 문구 1개.

### R2-C11 (하) 비용이 0일 때 알림이 `-0 디나르`를 붙인다 (`R2-C12`와 지휘관 모집 알림 합침)
- 묶음: 코드
- 원장·시나리오: 없음, 없음
- 지금: 낸 돈을 괄호로 적는 알림은 두 모드에 열 개다(`git grep`으로 `-{reg` 꼴 문구를 모두 찾았다). 둘은 이미 비용 0을 가른다: 능력치 수정 `cks_done`·`cks_done_free`(`W/oso_ckstat.py:102~103`·`:176`), 지휘관 장비 `gr_done`·`gr_done0`(`W/omcs_gear.py:157`). 나머지 여덟은 비용과 무관하게 낸다.

  | 알림 | 문구 | 내는 곳 | 비용 값 | 0이 되는 길 |
  | --- | --- | --- | --- | --- |
  | 모집 | `rc_done` `W/oso_const.py:491` | `W/oso_scripts.py:116` | `:l4` | `비용 무료`(`W/oso_cheat.py:85`), 주둔군만 옮김 |
  | 계열 승급 | `pm_done_line` `W/oso_const.py:301` | `W/oso_scripts.py:218` `oso_line_do` | `:l7` | `비용 무료`(`W/oso_cheat.py:103` `oso_upgrade_cost`) |
  | 하사관 -> 기사 | 같은 문구 | `W/oso_scripts.py:240` `oso_squire_do` | `:l3` | `비용 무료`(`W/oso_cheat.py:88`) |
  | 장비 주문 | `od_ck_ordered` `W/oso_orders.py:98` | `W/oso_orders.py:211~212` `oso_ck_buy` | `:l0` | `비용 무료`(`W/oso_cheat.py:105` `oso_ck_quote`) |
  | 군대 편성 | `ar_new` `W/omcs_army.py:377` | `W/omcs_army.py:267` | `:l8` | `비용, 유지비 면제`(`W/oso_cheat.py:117` `omcs_price`), 주둔군만 |
  | 군대 보충 | `ar_fill` `W/omcs_army.py:378` | `W/omcs_army.py:297` | `:l4` | 위와 같음 |
  | 지휘관 모집 | `rc_done` `W/omcs_cmd.py:234` | `W/omcs_cmd.py:174` `omcs_recruit` | `:l0` | `비용, 유지비 면제`(`W/oso_cheat.py:115` `omcs_rc_check`) |
  | 지휘관 승급 | `gw_rank` `W/omcs_growth.py:108` | `W/omcs_growth.py:87` `omcs_rk_up` | `:l3` | `비용, 유지비 면제`(`W/oso_cheat.py:116` `omcs_rk_check`) |
- 증거: `verdict_C.md:83`·`:84`(표 2 `C11`·`C12`). 지휘관 모집 알림은 `FIX_COMMON.md` 8-6절 조정 5로 합쳤다. 계열 승급·하사관 승급·장비 주문·지휘관 승급은 교차 검토에서 같은 꼴로 찾았다(코드로 확인한 것이고 게임 캡처는 없다).
- 바라는 동작: 비용이 0이면(치트든 주둔군만 옮겼든) 알림에 돈 이야기가 없다: `<병종> n명을 모집했습니다.`, `<병종> n명으로 승급했습니다.`, `<병종> 장비를 주문했습니다. n일 뒤 바뀝니다.`, `<지휘관>: 군대를 편성했습니다. (병력 n명)`, `<지휘관>: 병력 n명을 보충했습니다.`, `<이름> (<계급>): 지휘관으로 모집했습니다.`, `<이름>: <계급>(으)로 승급했습니다.`
- 방법: 새 문구 일곱.
  - 16단계 `TEXTS_F2` 끝에 셋: `rc_done_free` `{s1} {reg1}명을 모집했습니다.`, `pm_done_line_free` `{s1} {reg1}명으로 승급했습니다.`, `od_ck_ordered_free` `{s1} 장비를 주문했습니다. {reg1}일 뒤 바뀝니다.`
  - 17단계 `TEXTS_F2`(이 항목이 `W/omcs_ui.py`에 만든다. 머리말)에 넷: `ar_new_free` `{s1}: 군대를 편성했습니다. (병력 {reg1}명)`, `ar_fill_free` `{s1}: 병력 {reg1}명을 보충했습니다.`, `rc_done_free` `{s1} ({s2}): 지휘관으로 모집했습니다.`, `gw_rank_free` `{s1}: {s2}(으)로 승급했습니다.`(16단계 `oso_rc_done_free`와 17단계 `omcs_rc_done_free`는 접두가 달라 이름이 부딪히지 않는다.)
  - 위 표의 여덟 자리에서 `display_message qstr_<문구> <색>` 한 연산을 `try_begin` · `eq <비용 값> 0` · `display_message qstr_<문구>_free <같은 색>` · `else_try_begin` · `display_message qstr_<문구> <같은 색>` · `end_try`로 바꾼다. 그 앞의 `assign reg…`·이름 넣기는 그대로 둔다(안 쓰는 reg가 남아도 된다).
- 미치는 곳: 같은 파일: `W/oso_scripts.py`(`U14` 뒤, `R2-C14` 앞), `W/oso_orders.py`(`OSO2-C05` 뒤), `W/omcs_ui.py`(`OSO2-U03` 뒤). 치트 훅의 표식(`W/oso_cheat.py:79~126`의 `splice`)은 이 알림 연산을 표식으로 쓰지 않는다(`R2-C01`이 쓰는 것은 `oso_build_start`의 `fc_started`뿐). 여덟 문구를 단정하는 기존 시험은 비용이 있는 경우라 그대로 참(`W/test_omcs_cmd.py:101`은 `군사 예산 -250000`을 단정). `-0 디나르`를 정답으로 보는 시험은 없다(`git grep -n -e "-0 디나르" -- tools` 0건).
- 통과 조건: 비용 0에서 알림에 `-0 디나르`가 없고 `_free` 문구로 끝난다(지금은 모두 `-0 디나르`가 붙는다). 시험 자리 — `W/test_oso_cheat.py`: `oso_ch_free = 1`에서 모집(`oso_recruit_do`), 계열 승급(`oso_line_do`), 하사관 승급(`oso_squire_do`), 장비 주문(`oso_ck_buy`) 넷. `W/test_omcs_army.py:184~189` 자리(치트 `비용, 유지비 면제`로 보충하는 기존 시험 옆): 보충과 편성. `W/test_omcs_cmd.py:100~101` 자리: `oso_ch_mfree = 1`로 모집한 뒤 `vm.msgs`에 `지휘관으로 모집했습니다.`로 끝나는 줄. `W/test_omcs_growth.py`의 승급 시험 자리: `oso_ch_mfree = 1`로 `omcs_rk_up`한 뒤 `승급했습니다.`로 끝나는 줄. 네 파일 모두 비용이 있는 경우에는 지금 문구가 그대로 나오는 것도 한 번씩 단정한다. (17단계 시험은 지어진 16단계 출력 위에서 돌아 치트 훅이 이미 걸려 있다: `W/test_omcs_army.py:184`가 그 길로 `oso_ch_mfree`를 쓴다.)
- 게임 확인: 없음(알림 한 줄. 치트 화면 확인 때 함께 본다)
- 세이브·번호: 새 문구 7개(16단계 3, 17단계 4).

### R2-C14 (하) 상한에 걸렸을 때 알림이 까닭을 말하지 않는다 (`R2-C15` 합침)
- 묶음: 코드
- 원장·시나리오: 없음, 없음
- 지금: ① 치트 `기사단 자금 +100만`(`W/oso_cheat.py:97~98`)과 `군사 예산 +100만`(`:124~125` `omcs_ch_budget`)은 상한(`FUNDS_CAP` 10억, `W/oso_const.py:231`)에서 더한 값 0으로 `… 0 디나르를 더했습니다.`를 낸다. ② 재정 화면 입금(`W/oso_scripts.py:131~134` `oso_fin_plan`)은 자금이 상한이면 옮길 금액이 0이 되어 `옮길 금액이 없습니다.`(`fn_cf_zero`, `W/oso_const.py:512`)를 낸다. 군사 예산 배정·회수도 같다(`W/omcs_cmd.py:222~223` `omcs_bg_plan`, 패널 `W/omcs_ui_cmd.py:200`, 문구 `:33` `bg_zero`).
- 증거: `verdict_C.md:86`·`:87`(표 2 `C14`·`C15`).
- 바라는 동작: 받는 쪽이 상한이라 못 옮길 때는 까닭을 말한다: `기사단 자금이 상한(10억 디나르)이라 더할 수 없습니다.` / `군사 예산이 상한(10억 디나르)이라 더할 수 없습니다.` 낼 돈이 없어서 0인 경우는 지금처럼 `옮길 금액이 없습니다.`
- 방법: 새 문구 둘 — `fn_cap` `기사단 자금이 상한(10억 디나르)이라 더할 수 없습니다.`(16단계 `TEXTS_F2` 끝), `bg_cap` `군사 예산이 상한(10억 디나르)이라 더할 수 없습니다.`(17단계 `TEXTS_F2` 끝).
  1. `oso_ch_gift`(`W/oso_cheat.py:97~98`): 더할 값 `:l0`이 0이면 `display_message qstr_oso_fn_cap 16732240`, 아니면 지금 알림. `omcs_ch_budget`(`:124~125`): `:l0`이 0이면 `display_message qstr_omcs_bg_cap 16732240`, 아니면 지금 알림.
  2. `oso_fin_plan`(`W/oso_scripts.py:134`): 끝 갈래를 `try_begin` · `gt :l1 0` · `assign oso_confirm :l0` · `else_try_begin` · `eq :l0 2` · `ge oso_funds {FUNDS_CAP}` · `gt :l2 0` · `display_message qstr_oso_fn_cap 16732240` · `else_try_begin` · `display_message qstr_oso_fn_cf_zero 16732240` · `end_try`로 한다(`:l0` 2 = 입금, `:l2` = 소지금).
  3. 군사 예산 패널(`W/omcs_ui_cmd.py:200`): 옮길 금액이 0인 갈래(`ELSE, *ptext('omcs_bg_zero')`)를 셋으로 가른다. 이 줄은 배정(`CF_IN`)과 회수(`CF_OUT`) 두 번 도는 반복 안이다. 배정 쪽: `ge omcs_budget {O.FUNDS_CAP}` · `gt oso_funds 0`이면 `*ptext('omcs_bg_cap')`. 회수 쪽: `ge oso_funds {O.FUNDS_CAP}` · `gt omcs_budget 0`이면 `*ptext('fn_cap')`. 그 밖은 `*ptext('omcs_bg_zero')`. 문구 이름에 주의한다: 이 파일의 `ptext(k)`는 `qstr_oso_<k>`를 만들고 `W/omcs_ui.py:48~49`의 `fix()`가 `qstr_oso_omcs_`만 `qstr_omcs_`로 바꾼다. 그래서 17단계 문구는 `omcs_` 접두를 붙여 부르고(`ptext('omcs_bg_cap')` → `qstr_omcs_bg_cap`) 16단계 문구는 접두 없이 부른다(`ptext('fn_cap')` → `qstr_oso_fn_cap`). `ptext('bg_cap')`이라 쓰면 없는 문구 `qstr_oso_bg_cap`이 되어 빌드가 멈춘다.
- 미치는 곳: 같은 파일: `W/oso_cheat.py`(`OSO2-U03`·`R2-C01` 뒤), `W/oso_scripts.py`(`R2-C11` 뒤), `W/omcs_ui.py`(`R2-C11`이 만든 `TEXTS_F2` 끝). 고칠 시험: `W/test_oso.py:3479~3487`(재정 화면 0건 순회) — 입금(`dep`)이고 자금이 `CAP` 이상이고 소지금이 0보다 큰 경우(표의 `(25000, CAP)`·`(25000, CAP + 5)`)의 알림 기대값 `[M_]`(`:3486`)를 새 문구로 바꾼다. 나머지 경우와 `:3487`의 `M_ not in tx`는 그대로. `W/test_oso.py:929`(자금 0 인출)와 `W/test_omcs_cmd.py:290`(군사 예산 0 회수: 받는 쪽이 상한이 아님)은 그대로 참. 문서: `docs/oso/OSO_06_FINANCE.md:44`의 확인 패널 줄('옮길 금액이 0이면 패널 없이 `옮길 금액이 없습니다.` 알림')에 '받는 쪽이 상한이면 상한 알림'을 덧붙인다.
- 통과 조건: `W/test_oso_cheat.py`에 — `oso_funds = FUNDS_CAP`에서 `vm.run('oso_ch_gift')` 뒤 `vm.msgs[-1]`에 `0 디나르를 더했습니다`가 없고(지금 있음) `상한`이 있다. `omcs_ch_budget`도 같다(17단계 시험 `W/test_omcs_preset.py`의 치트 자리). `W/test_oso.py:3479~3487`이 고친 기대값으로 통과한다(지금 코드에서는 그 두 경우가 실패). `W/test_omcs_cmd.py:290` 옆에 — `omcs_budget = FUNDS_CAP`·`oso_funds = 1000`에서 배정 패널 글자에 `군사 예산이 상한`이 있다(지금 `옮길 금액이 없습니다.`).
- 게임 확인: 없음(알림. 치트 화면 확인 때 자금을 상한으로 올려 한 번 본다)
- 세이브·번호: 새 문구 2개(16단계 1, 17단계 1).

### R2-C16 (하) 군사 지휘 본부 요약 `대기 중 n개`가 `스스로 활동` 군대를 함께 센다
- 묶음: 코드
- 원장·시나리오: 없음, 없음
- 지금: `W/omcs_core.py:173` `omcs_summary` — 군대 상태(`A_STATE`)가 0보다 크면 작전 중(`:l24`), 아니면 대기(`:l25`)로 센다. 영주의 군대는 상태 0일 때 화면에 `스스로 활동`으로 보인다(`W/omcs_army.py:366` `as_free`). 요약 문구는 `작전 중 {reg1}개`·`대기 중 {reg1}개`(`W/omcs_ui.py:30`, 그리는 곳 `:120`).
- 증거: `verdict_C.md:88`(표 2 `C16`).
- 바라는 동작: 영주의 군대(스스로 활동)는 `대기 중`에 세지 않고 `작전 중`에 센다. 본부 요약의 두 수가 군대 목록의 `작전 중`·`대기` 거르기에 나오는 군대 수와 같다(`R2-C17`이 거르기 쪽을 같은 기준으로 맞춘다).
- 방법: `:173`의 갈래를 `try_begin` · `gt :l12 0` · `val_add :l24 1` · `else_try_begin` · (지휘관의 `C_LORD`를 `:l13`에 읽어) `eq :l13 1` · `val_add :l24 1` · `else_try_begin` · `val_add :l25 1` · `end_try`로 한다. 지휘관 자리 `:l1`은 같은 순회 머리(`:168`)에서 이미 구해 둔 값이고, `:l13`은 그 스크립트에서 비어 있다(쓰는 것은 `:l0~:l12`·`:l20~:l25`).
- 미치는 곳: `W/test_omcs_core.py:240`(요약 글자 단정)은 영주가 없는 세계라 그대로 참. 문서에 고칠 줄은 없다(`docs/omcs/OMCS_12_LORDS.md:55`는 상태 글만 적는다).
- 통과 조건: `W/test_omcs_core.py`에 — 영주 군대 하나(상태 0)만 있는 세계에서 `vm.run('omcs_summary')` 뒤 요약 칸 `SUM + 5`(대기)가 0, `SUM + 4`(작전 중)가 1(지금 대기 1·작전 중 0).
- 게임 확인: 없음(영주 지휘관이 있는 세이브가 있으면 본부 요약과 군대 목록을 견준다)
- 세이브·번호: 새 레코드 없음.

### R2-C17 (하) 지휘관 관리의 `상태: 대기` 거르기에 영주가 든다
- 묶음: 코드
- 원장·시나리오: 없음, 없음
- 지금: 지휘관 관리(`W/omcs_cmd.py:199~208` `omcs_list`) — 거르기 2(대기)는 '상태가 대기' 또는 '군대가 있고 군대 상태 0'이면 통과시키고, 거르기 3(작전 중)은 군대 상태가 0보다 클 때만 통과시킨다(`:206~207`). 영주(`C_LORD` = 1, `:l6`)는 군대 상태 0일 때 화면에 `스스로 활동`·`영주`로 보이는데(`:85~90`) 거르기 2에 들고 거르기 3에서 빠진다. 군대 목록(`W/omcs_army.py:357~361` `omcs_army_list`)도 같다: 거르기 1(작전 중) `gt :l4 0`, 거르기 2(대기) `eq :l4 0`(`:357`). 군대 목록에는 `영주` 거르기가 없어서, `R2-C16`만 고치면 영주 군대 하나가 본부 요약에는 `작전 중 1개`인데 목록의 `작전 중`에도 `대기`에도 안 나오게 된다.
- 증거: `verdict_C.md:89`(표 2 `C17`). 거르기 1·3은 교차 검토에서 같은 기준이 닿는 자리로 찾았다.
- 바라는 동작: 영주의 군대는 어디서나 `작전 중`이다. `대기`로 거르면 영주가 나오지 않고 `작전 중`으로 거르면 나온다(지휘관 관리와 군대 목록 모두). 본부 요약(`R2-C16`)의 수와 맞는다.
- 방법:
  1. `omcs_list`(`W/omcs_cmd.py:206~207`): 거르기 2 갈래에서 `:l13`을 정한 뒤(안쪽 `end_try` 다음) `try_begin` · `eq :l6 1` · `assign :l13 0` · `end_try`를 넣는다. 거르기 3 갈래 `ELSE, 'eq omcs_ls_state 3', '!gt :l11 0', 'assign :l7 0'`을 `ELSE, 'eq omcs_ls_state 3', 'assign :l13 0', 'try_begin', 'gt :l11 0', 'assign :l13 1', ELSE, 'eq :l6 1', 'eq :l9 1', 'assign :l13 1', 'end_try', 'eq :l13 0', 'assign :l7 0'`으로 바꾼다(`:l9` = 군대가 있음, `:l11` = 군대 상태, `:l6` = 영주. 거르기 2가 쓰는 꼴과 같다).
  2. `omcs_army_list`(`W/omcs_army.py:359~361`): 그 스크립트가 쓰는 지역 변수는 `:l0~:l8`이다. `:l6` 계산 뒤(`'val_sub :l6 1', 'assign :l7 0'` 앞)에 `*cmd_of(':l1', ':l11'), *fget(':l9', S1, ':l11', C.C_LORD)`와 `'assign :l10 0', 'try_begin', 'gt :l4 0', 'assign :l10 1', ELSE, 'eq :l9 1', 'assign :l10 1', 'end_try'`를 넣는다(`:l10` = 작전 중으로 볼 군대. 지휘관의 `C_LORD`를 읽는 꼴은 같은 파일 `:274`·`:366`과 같다). `:357`의 표에서 거르기 1을 `['eq :l10 1']`, 거르기 2를 `['eq :l10 0']`으로 바꾼다. 나머지 거르기(3~8)는 그대로.
- 미치는 곳: 고칠 시험은 없다: `W/test_omcs_cmd.py:173`(거르기 표)와 `W/test_omcs_army.py:285`(군대 목록 거르기 표)는 영주가 없는 세계라 그대로 참(`W/test_omcs_lord.py`에는 `omcs_ls_state`·`omcs_al_flt`가 없다).
- 통과 조건: `W/test_omcs_cmd.py:173` 자리에 — 영주 지휘관 하나(군대 있음, 군대 상태 0)와 대기 지휘관 하나가 있는 세계에서 `omcs_ls_state = 2`로 `vm.run('omcs_list')` 뒤 수가 1(지금 2), `omcs_ls_state = 3`에서는 영주가 목록에 있다(지금 없음). `W/test_omcs_army.py:285` 자리에 — 영주 군대 하나(상태 0)와 여느 대기 군대 하나에서 `omcs_al_flt = 2`의 목록에 영주의 군대가 없고(지금 있음) `omcs_al_flt = 1`의 목록에 있다(지금 없음). 같은 세계에서 `omcs_summary`의 작전 중·대기 수가 두 목록의 길이와 같다.
- 게임 확인: 없음
- 세이브·번호: 새 레코드 없음.

### R2-C18 (하) 영주 군대 상세에서 쓸 수 없는 버튼이 여느 버튼처럼 보인다
- 묶음: 코드
- 원장·시나리오: 없음, 없음
- 지금: `W/omcs_ui_army.py:98` — 군대 상세의 버튼 여섯(`am_grid` `:81`)을 조건 없이 같은 모양으로 그리고, `해산`은 붉은 글자로 그린다(`:99` `*gbutton('omcs_mb_disband', 175, 24, UM + 7, 170, 42), *O.color(0xA01818)`). `보충`(`fill` `:109`)·`병력 넘기기`(`xc` `:113`)·`요새로 복귀`(`home` `:116`)·`해산`(`disband` `:117`) 넷은 모두 `omcs_cmd_check`를 부르고, 영주의 군대이면 사유 4 `영주의 군대에는 할 수 없습니다.`(`:18`, `W/omcs_army.py:274~275`)만 나온다. 쓸 수 없는 버튼을 흐리게 하고 누르면 안내를 주는 선례는 `W/oso_patch.py:405~406`.
- 증거: `verdict_C.md:90`(표 2 `C18`). `해산`은 교차 검토에서 같은 검사에 걸리는 버튼으로 찾았다.
- 바라는 동작: 영주의 군대 상세에서 `보충`·`병력 넘기기`·`요새로 복귀`·`해산` 네 버튼의 글자가 흐리다(`해산`도 붉지 않다 — 못 쓰는 버튼이 위험 버튼처럼 보이지 않게). 누르면 지금처럼 까닭이 나온다. 영주가 아닌 군대에서는 지금과 같다.
- 방법: ① 불러오기 블록의 `*arm` 바로 뒤(`:84`)에서 이 군대 지휘관의 `C_LORD`를 한 번 읽는다: `*A.cmd_of(i_, ':l15'), *C.fget(':l14', C.S1, ':l15', C.C_LORD)`. `:l14`·`:l15`는 이 블록에서 비어 있다(쓰는 것은 `:l1~:l12`). ② `:98`의 버튼 반복에서 `b`가 `fill`·`xc`·`home`인 버튼 바로 뒤에 `try_begin` · `eq :l14 1` · `*O.color(O.MUTED)` · `end_try`. ③ `:99`의 `*O.color(0xA01818)`을 `try_begin` · `eq :l14 1` · `*O.color(O.MUTED)` · `else_try_begin` · `*O.color(0xA01818)` · `end_try`로. 해산 버튼 왼쪽의 붉은 아이콘(`:89`)은 그대로 둔다(아이콘 연산 수를 화면별로 세는 `W/test_ui_icons.py`의 기준을 건드리지 않는다). 누르는 동작은 그대로.
- 미치는 곳: `W/test_omcs_army.py:318~321`(군대 상세의 버튼 동작)은 영주가 아닌 군대라 그대로 참.
- 통과 조건: `W/test_omcs_army.py`의 군대 상세 시험 자리에 — 영주 군대의 상세 화면에서 네 버튼(화면 칸 `KA.UM + 1`·`+ 2`·`+ 6`·`+ 7`)의 글자색 `vm.ovcol`이 `O.MUTED`(지금 셋은 색 없음, `해산`은 `0xA01818`), 영주가 아닌 군대에서는 셋이 색 없음이고 `해산`이 `0xA01818`.
- 게임 확인: 없음(영주 지휘관이 있는 세이브가 있으면 군대 상세를 본다)
- 세이브·번호: 새 레코드 없음.

## 2. 화면

### U19-나 (하) 장비 갈래 42개와 수치 설정 19쪽에 건너뛰기 버튼
- 묶음: 화면
- 원장·시나리오: OSO2-L06·OSO2-L10, OSO2-G08·OSO2-G14(이어서 OSO2-G37)
- 지금: 장비 갈래는 `이전`·`다음`으로 한 칸씩만 넘긴다. 기사단 화면 개인 기사단 탭 — 갈래 글 (70, 202), 작은 버튼 `이전` (714, 202)·`다음` (824, 202) 폭 96, 화면 칸 26·27(`W/oso_orders.py:598~599`), 이벤트 `:638~639`(끝에서 처음으로 돈다). 치트 능력치 수정 — 갈래 글 (380, 160), `이전` (714, 160)·`다음` (824, 160)(`W/oso_ckstat.py:268~269`, 화면 칸 `SLOT_PREV`·`SLOT_NEXT`), 안내 (380, 124)(`:270`), 이벤트 `:303~304`. 수치 설정 — 쪽 제목 가운데 (500, 646), `이전` (60, 646)·`다음` (836, 646) 폭 104, 화면 칸 `sl(20)`·`sl(21)`(`W/oso_screens.py:37`·`:44~45`), 이벤트 `:72~73`(끝에서 멈춘다). 개인 기사단 강화 4쪽의 제목이 길다(`W/oso_ckstat.py:106~109`, 예: `개인 기사단 강화: 기사 속성, 숙련 (강화 단계마다, n/10은 10당 1)`). 시험 모형으로는 지금 16·18·19쪽 제목이 `이전`·`다음`과, 치트 화면의 갈래 글 5개가 `이전`과 겹친다(게임에서는 겹치지 않음: `verdict_pending.md`의 `OSO2-U01`·`U02` 기각).
- 증거: `verdict_C.md:52`(`WC40`: `갈래: 말 1/2 (1/42)`, `갈래: 일반 방패 (34/42)`)·`:105`(`C39`), `verdict_D.md:60`(`WD47`: `(36/42)`, 버튼 둘). 사용자 결정 U19-나.
- 바라는 동작: 세 화면 모두 `이전 5` · `이전` · `다음` · `다음 5` 네 버튼이 이 차례로 놓인다(바깥쪽이 큰 걸음). 갈래는 5칸씩 건너뛰고 끝을 넘으면 지금처럼 돌아 이어진다(42갈래를 아홉 번 안에 한 바퀴). 수치 설정은 5쪽씩 건너뛰고 첫 쪽·끝 쪽에서 멈춘다(`이전`·`이전 5`는 첫 쪽에서, `다음`·`다음 5`는 끝 쪽에서 숨는다). 수치 설정 16~19쪽 제목은 `개인 기사단 강화: 기사 속성, 숙련 (16/19쪽)`처럼 짧아지고, 빠진 설명은 그 쪽의 줄 아래에 흐린 글 한 줄로 보인다.
- 방법: 건너뛰는 단위는 세 화면 모두 5로 한다(같은 버튼 이름을 쓰기 위해서다. 종류 단위로 건너뛰려면 화면마다 다른 표가 필요하다. 단위 5와 버튼 이름은 이 지시서이 정했다). 새 문구 셋(16단계 `TEXTS_F2` 끝): `od_prev5` `이전 5`, `od_next5` `다음 5`, `cfg_ck_hint` `강화 단계마다 더합니다. n/10은 10당 1입니다.`
  1. 기사단 화면(`W/oso_orders.py:599`): 작은 버튼 넷을 y 202에 왼쪽 끝 494·604·714·824, 폭 96으로(`이전`이 714 → 604, `다음`이 824 → 714로 옮겨 간다). 새 버튼의 화면 칸은 **29**(`이전 5`)와 **33**(`다음 5`)이다: 이 화면의 칸(보관 병종 `trp_oso_store_3`의 0~79, 머리 `:517`에서 모두 -1로 비운다) 가운데 쓰는 것은 0~6·8~17·20~28·30~32·60이라 둘 다 비어 있다. 상수로 둔다(`CKS_BTN = 28` 옆에 `PREV5_BTN, NEXT5_BTN = 29, 33`). 이벤트(`:638~639` 옆, 같은 `on3` 꼴): `이전 5` = `val_sub oso_ck_cat 5` · `try_begin` · `!ge oso_ck_cat 0` · `val_add oso_ck_cat {ncat}` · `end_try` · `me`, `다음 5` = `val_add oso_ck_cat 5` · `try_begin` · `ge oso_ck_cat {ncat}` · `val_sub oso_ck_cat {ncat}` · `end_try` · `me`. 갈래 글(끝 x 487: 가장 긴 글 417 폭)과 첫 버튼(494)은 닿지 않는다.
  2. 치트 능력치 수정(`W/oso_ckstat.py:268~270`): 갈래 글을 (380, 168)에 혼자 두고, 작은 버튼 넷을 y 134에 왼쪽 끝 494·604·714·824, 폭 96, 안내 글 `cks_eq_note`를 (380, 104)로 옮긴다(둘째 안내 줄은 `R2-WC20`이 (380, 80)에 더한다). 새 버튼의 화면 칸은 **49**·**50**이다(`:41~42`의 `SLOT_COST`~`SLOT_NEXT` = 40~48 옆에 `SLOT_PREV5, SLOT_NEXT5 = 49, 50`. 이 화면의 칸 0~79 가운데 쓰는 것은 0~48·60~79이고 머리에서 모두 -1로 비운다). 세로 자리(시험 모형: 글 높이 24, 작은 버튼은 y − 5 ~ y + 31): 비용 줄 200~224, 갈래 글 168~192, 버튼 129~165, 안내 104~128·80~104, 하단 바 위 끝 74(`W/oso_ui.py:18` `FOOT`). 왼쪽 아래 알림 구역(x 20~360, y 85~190)은 모두 x 380 이상이라 닿지 않는다. 이벤트는 1과 같다(`:303~304` 옆, `on(SLOT_PREV5, …)`·`on(SLOT_NEXT5, …)`).
  3. 수치 설정(`W/oso_screens.py:26`·`:44~45`·`:72~73`): `cfg_presentation`에 인자 `skip=0`을 더하고 기사단 요새 쪽 호출(`W/oso_patch.py:472`)만 `skip=5`를 준다(군사 지휘 수치 설정 10쪽은 같은 함수 `W/omcs_ui.py:163`로 그리지만 결정이 가리킨 것은 기사단 요새 19쪽이라 주지 않는다). `skip`이 0보다 크면: `이전 5` (60, 646)·`이전` (172, 646)·`다음` (724, 646)·`다음 5` (836, 646), 폭 104. 새 버튼의 화면 칸은 `sl(25)`·`sl(26)`이다(`:29`의 초기화 범위 `sl(0)~sl(29)` 안이고 쓰는 것은 0~13·20~24). `이전 5`는 `gt :l0 0`일 때, `다음 5`는 `!ge :l0 {n - 1}`일 때 그린다(`이전`·`다음`과 같은 조건). 이벤트: `val_sub :l5 5` · `val_max :l5 0` / `val_add :l5 5` · `val_min :l5 {n - 1}` · 쪽 슬롯에 적고 `me`.
  4. 제목: `W/oso_ckstat.py:106~109`의 네 문구에서 ` (강화 단계마다, n/10은 10당 1)`을 뺀다(내용만 바꾼다). 그 네 쪽에만 `cfg_ck_hint`를 (60, 232)에 흐린 색(`MUTED`), 크기 900으로 그린다(그 쪽들은 11줄까지라 마지막 줄 y 288 아래가 비고, y 190 위라 알림 구역 밖이다). 모형 폭: 고친 제목은 16쪽 x 290~710, 18쪽 280~720이고 안쪽 버튼은 276·724에서 끝나 겹치지 않는다. 1쪽 288~712, 14쪽 320~680(`tmp_OSO2/widths.py` 출력).
- 미치는 곳: 같은 파일: `W/oso_ckstat.py`(`OSO2-C01`~`C03` 뒤, `R2-WC20`·`R2-WC32`가 같은 구역을 이어서 고친다), `W/oso_orders.py`(`OSO2-C05`·`R2-C11` 뒤, `R2-WC14`·`R2-WC20` 앞), `W/oso_screens.py`(`R2-C01`·`R2-C10` 뒤, 다른 화면), `W/oso_patch.py:472`. 그대로 참인 시험: `W/test_oso.py:1855`(`이전` 버튼 `cs(20)`으로 쪽 넘기기)·`:1857~1868`(쪽마다 줄 수·줄 자리·하단 바), `W/test_oso_orders.py:367~368`(화면 칸 26·27로 갈래 넘기기 — 칸 번호는 그대로이고 자리만 옮긴다), `W/test_oso_ckstat.py:239`(치트 화면 하단 버튼 4개). 고칠 시험: `W/test_oso_ckstat.py:236`의 안내 문구는 `R2-WC20`이 고친다(이 항목은 자리만 옮긴다). 문서에 고칠 줄은 없다(`docs/oso/OSO_24_CK_STATS.md`에 16~19쪽 제목을 적은 줄이 없다).
- 통과 조건: `OSO2-T04`의 겹침 순회(이 항목과 한 묶음으로 먼저 넣는다)가 세 화면에서 통과한다. 더할 단정 — ① `W/test_oso.py`의 수치 설정 시험 자리(`:1855` 옆): 6쪽에서 `이전 5`(`cs(25)`)를 누르면 1쪽, 17쪽에서 `다음 5`(`cs(26)`)를 누르면 19쪽, 1쪽에는 `이전 5`가 없고 19쪽에는 `다음 5`가 없다(지금은 버튼이 없다). ② `W/test_oso_orders.py:367~368` 옆과 `W/test_oso_ckstat.py`의 치트 화면 자리: `oso_ck_cat = 40`에서 `다음 5` → 3, 2에서 `이전 5` → 39(갈래 42개일 때. 시험은 `ncat`으로 계산한다). ③ 네 버튼의 여백 `btn_slack(문구, 폭, 36) >= 10`(`이전 5`·폭 96에서 10.9). ④ 치트 화면에서 둘째 안내 줄까지 넣은 뒤(`R2-WC20`) 가장 아래 글의 아래 끝이 80 이상(하단 바 위 끝 74보다 위).
- 게임 확인: OSO2-G08 — 개인 기사단 탭과 치트 화면에서 `다음 5`를 아홉 번 눌러 한 바퀴 돈다. 가장 긴 갈래 글(`갈래: 민수용 몸통 방어구와 의복 2/2 (12/42)`)에서 글과 버튼이 겹치지 않는다. OSO2-G14 — 수치 설정에서 `다음 5`로 16쪽까지 간 뒤 16~19쪽 제목이 버튼과 겹치지 않고 줄 아래에 설명 한 줄이 보인다.
- 세이브·번호: 새 문구 3개, 문구 4개의 내용 바뀜. 변수·세이브에 남는 슬롯 없음(화면 칸은 화면용 임시 값).

### OSO2-T04 (중) 수치 설정 쪽 순회와 치트 능력치 수정의 겹침을 시험이 보지 않는다
- 묶음: 화면(`U19-나`와 한 묶음. 지시서 2)
- 원장·시나리오: OSO2-L10·OSO2-L11, OSO2-G37(이어서 OSO2-G14)
- 지금: `W/test_oso.py:1857~1868` — 쪽마다 줄 수·줄 자리·알림 구역·하단 바만 보고 `overlaps(vm)`은 부르지 않는다. `W/test_oso_ckstat.py:239` — 치트 화면의 겹침은 첫 갈래에서만 본다. 이 단정을 지금 배치에 걸면 16·18·19쪽과 치트 화면의 갈래 5개에서 실패한다(모형이 게임보다 넓게 잡아서다). 그래서 이 항목은 지시서 1이 아니라 배치를 바꾸는 `U19-나`와 같은 지시서에 둔다(지시서 1만 넣은 상태에서 전체 묶음이 실패하지 않게).
- 증거: `build/final2/g1b/scratch/OSO2/ui_panel.py`·`ui_cats.py`를 `base16 base15`로 돌린 출력 — 16쪽 제목 x 140~860(버튼 60~164·836~940), 갈래 글 끝 x 755(버튼 714~810), 겹침이 있는 갈래 5.
- 바라는 동작: 해당 없음(시험).
- 방법: `U19-나`의 배치를 넣기 **전에** 세 단정을 먼저 쓴다. ① `W/test_oso.py:1857~1868`의 쪽 순회 안에 `check(not overlaps(vm), f'수치 설정 {pg}쪽 겹침 …')`. ② `W/test_oso_ckstat.py:239` 근처에 `oso_ck_cat`을 0부터 끝까지 돌리며 치트 화면을 열어 `not TO.overlaps(vm)`·`not TO.zone_hits(vm)`. ③ 기사단 화면 개인 기사단 탭도 같은 순회(`W/test_oso_orders.py:367` 근처).
- 미치는 곳: `U19-나`(같은 묶음). 다른 항목과 부딪히지 않는다.
- 통과 조건: 세 단정을 넣은 직후(`U19-나`의 배치 전)에는 ①이 16·18·19쪽에서, ②가 갈래 5개에서 실패한다. `U19-나`의 방법 1~4를 넣은 뒤 셋 다 통과한다. 이 둘을 한 묶음으로 넣으므로 묶음이 끝난 시점에는 실패가 없다.
- 게임 확인: OSO2-G37·OSO2-G14(`U19-나`와 같음)
- 세이브·번호: 해당 없음.

### V082 (중/하) 켜고 끄는 값이 `켜짐`·`꺼짐`이다
- 묶음: 화면
- 원장·시나리오: 없음, 없음(캡처로 확인된 화면: OSO2-S11, PCTF2-S07)
- 지금: 켜고 끄는 버튼 문구 `ap_on` `켜짐 (누르면 끔)`·`ap_off` `꺼짐 (누르면 켬)`(`W/oso_const.py:357`. 훈련소의 자동 승급 버튼 `W/oso_screens.py:193`과 모집소의 자동 모집 버튼 `:802`가 함께 쓴다), 수치 설정 줄 이름 `자동 승급 기본 켜짐 (0 꺼짐, 1 켬)`(`:578`). 병종 공방 — `tools/pctf/pctf_const.py:278` `{!}꺼짐`, `:449~450` `{!}켜짐`·`{!}꺼짐`, `:551~552` 같음, `:607` `…자동 동기화: 켜짐 - 대상 [{s2}]^…`, `:608` `…자동 동기화: 꺼짐`.
- 증거: `docs/final2/work/G2_FINDINGS.md:134`(OSO2-S11 `꺼짐 (누르면 켬)`, PCTF2-S07 `병종 공방 사용: 켜짐`·`자동 동기화: 꺼짐`). 화면 규칙 R23.
- 바라는 동작: 켜고 끄는 값이 어디서나 `켬`·`끔`으로 보인다. 자동 승급 버튼은 `켬 (누르면 끔)`·`끔 (누르면 켬)`.
- 방법: 문구 내용만 바꾼다. `W/oso_const.py:357` → `켬 (누르면 끔)`·`끔 (누르면 켬)`, `:578` → `자동 승급 기본값 (0 끔, 1 켬)`. `tools/pctf/pctf_const.py:278`·`:450`·`:552` → `{!}끔`, `:449`·`:551` → `{!}켬`, `:607` `켜짐` → `켬`, `:608` `꺼짐` → `끔`. 병종 공방 쪽 일곱 줄은 병종 공방 단위의 항목 목록에 없어 이 항목에서 함께 고친다(지시서 2에서 이 단위가 병종 공방 단위보다 먼저다).
- 미치는 곳: 문구가 짧아지기만 하므로 배치는 그대로. 고칠 시험: `W/test_oso.py:1639`(훈련소 화면의 `꺼짐 (누르면 켬)`), `:2513`(모집소 화면의 `꺼짐 (누르면 켬)`), `:2514`(`켜짐 (누르면 끔)`). `tools/pctf/test_core.py`에는 이 문구를 단정하는 줄이 없다(`켜짐`·`꺼짐` 검색에서 주석 한 줄뿐). 코드 주석·시험 이름의 `꺼짐`은 그대로. 문서의 기본 상태 칸(`docs/FEATURES.md:21~34`의 `켜짐`·`꺼짐`)은 게임 글이 아니라 그대로.
- 통과 조건: `git grep -n "켜짐 (누르면\|꺼짐 (누르면\|기본 켜짐" -- tools/wbmerge/oso_const.py`가 0줄(지금 2줄: `:357`·`:578`). `git grep -c "{!}켜짐\|{!}꺼짐\|자동 동기화: 켜짐\|자동 동기화: 꺼짐" -- tools/pctf/pctf_const.py`가 0(지금 7). `W/test_oso.py:1639`·`:2513`·`:2514`의 기대값을 `끔 (누르면 켬)`·`켬 (누르면 끔)`으로 바꾸면 지금 코드에서 실패하고 고친 뒤 통과한다.
- 게임 확인: 모집소의 자동 모집 버튼(OSO2-S11)과 훈련소의 자동 승급 버튼, 병종 공방 설정 화면의 사용·자동 동기화 줄을 본다(시나리오 번호 없음).
- 세이브·번호: 문구 내용만.

### R2-WC14 (하) 개인 기사단 탭의 장비 교체 중 줄만 붉다
- 묶음: 화면
- 원장·시나리오: OSO2-L01, OSO2-G04
- 지금: `W/oso_orders.py:593` — `od_ck_busy` 글을 `color(RED)`로 그린다. 지부 건설 중 줄은 `GREEN`(`:562`), 교체 없음 줄 `od_ck_idle`도 `GREEN`(`:597`), 까닭 줄은 흐린 색(`:594`).
- 증거: `verdict_C.md:26`(`WC14`: 붉은 줄 x 약 145~850, y 약 648~672. 견줌 캡처 OSO2-S01b·OSO2-S01c는 초록). 화면 규칙 R21(붉은 글자는 고른 것과 위험 버튼에만).
- 바라는 동작: 장비 교체 중 줄이 건설 중 줄과 같은 초록으로 보인다.
- 방법: `:593`의 `*color(RED)`를 `*color(GREEN)`으로.
- 미치는 곳: 같은 파일: `OSO2-C05`·`U19-나`·`R2-WC20`(다른 줄). 이 줄의 색을 단정하는 시험은 없다(`W/test_oso_orders.py:371`은 글자만 보고, 그 파일에 `ovcol`이 없다).
- 통과 조건: `W/test_oso_orders.py:371` 옆에 — 장비 교체가 진행 중인 세계의 개인 기사단 탭에서 `교체 중`이 든 글 오버레이의 색(`vm.ovcol`)이 `O.GREEN`(지금 `O.RED`).
- 게임 확인: OSO2-G04 — 장비 교체를 걸어 둔 상태의 개인 기사단 탭.
- 세이브·번호: 없음.

### R2-WC20 (하) 장비 고르기 안내에 요구치·가운데 칸 설명이 없다
- 묶음: 화면
- 원장·시나리오: OSO2-L04·OSO2-L12, OSO2-G07(치트 쪽 OSO2-G17)
- 지금: 기사단 화면 — `od_ck_equip_sub` `장비 화면에서 맨 왼쪽 병사의 장비를 바꿉니다`(`W/oso_orders.py:114`, 자리 (210, 354) 크기 880 흐린 색 `:587`). 그 줄은 카드(`:579`, y 118~392) 안의 머리 줄이고, 바로 아래 y 338~340에 가로 구분선이 있으며(`:579` `rule(mesh, place, 70, 338, 860)`) 그 아래가 버튼 줄(y 288~328, `:588~589`)이다. 머리 줄 위는 카드 위 선(390~392)까지 12밖에 남지 않는다. 치트 화면 — `cks_eq_note` `장비 화면에서 바꾼 장비는 돌아오면 바로 바뀝니다(치트).`(`W/oso_ckstat.py:96`, 자리는 `U19-나` 뒤 (380, 104)). 상점 목록은 병종의 능력치로 거르지 않지만(`W/oso_orders.py:397~400`) 원본 장비 화면은 요구치에 못 미치는 장비를 놓아 주지 않는다. 놓지 못하고 돌아오면 `바꾼 장비가 없습니다.`(`:97`)만 나온다.
- 증거: `verdict_C.md:32`(`WC20`, 관찰 O41), `verdict_D.md`의 `WD31`(같은 건).
- 바라는 동작: 기사단 화면의 안내가 한 줄로 `맨 왼쪽 병사만 바꿉니다(가운데 칸은 안 씀). 요구치 미달 장비는 놓이지 않습니다.`가 된다. 치트 화면의 안내는 두 줄이다: `맨 왼쪽 병사의 장비를 바꾸면 돌아올 때 바로 바뀝니다(치트).` / `요구치에 못 미치는 장비는 놓이지 않습니다.`
- 방법: ① 기사단 화면: `od_ck_equip_sub`의 내용만 위 한 줄로 바꾼다. 자리·크기·색은 그대로다(모형 폭 680, x 210~890. 카드 오른쪽 끝 950 안: `tmp_OSO2/widths4.py` 출력). **둘째 줄을 더하지 않는다**: 머리 줄 아래에 줄을 놓으면 y 338의 구분선이 글자를 가로지르고(겹침 시험 `overlaps`는 선을 보지 않아 잡지 못한다), 위에는 놓을 자리가 없다. ② 치트 화면: `cks_eq_note`의 내용을 첫 줄로 바꾸고, 새 문구 `cks_eq_note2` `요구치에 못 미치는 장비는 놓이지 않습니다.`(16단계 `TEXTS_F2` 끝)를 (380, 80), 크기 860, 흐린 색으로 그린다(`W/oso_ckstat.py:270` 바로 뒤). 한 문구 안에서 `^`로 줄을 나누지 않는다(`R2-WD30`에서 줄이 닿았다). 치트 화면의 이 구역(y 74~200)에는 구분선이 없다(카드 아래 선이 y 236). 모형 폭: 첫 줄 끝 x 877, 둘째 줄 734(`tmp_OSO2/widths3.py` 출력).
- 미치는 곳: 같은 파일: `U19-나`(치트 화면 자리, 먼저), `W/oso_orders.py`(`R2-WC14` 뒤, 다른 줄). 고칠 시험 `W/test_oso_ckstat.py:236`(`cks_eq_note` 전문 `장비 화면에서 바꾼 장비는 돌아오면 바로 바뀝니다(치트).`를 단정 → 새 두 줄로). 기사단 화면의 옛 안내 문구를 단정하는 시험은 없다(`맨 왼쪽 병사`를 `W/test_*.py`에서 검색하면 다른 화면 한 줄뿐). 문서에 고칠 줄은 없다(두 안내 문구를 그대로 적은 문서 줄이 없다).
- 통과 조건: `W/test_oso_ckstat.py:236`의 글자 단정을 새 두 줄로 바꾸고 `not TO.overlaps(vm)`·`not TO.zone_hits(vm)`, 둘째 줄의 y가 80. `W/test_oso_orders.py`의 개인 기사단 탭 자리(`:371` 근처)에 — 글자에 `요구치 미달 장비는 놓이지 않습니다.`로 끝나는 줄이 있고(지금 없음) 그 줄의 y가 354이며 y 300~352에 놓인 글자가 없다(구분선 구역에 글자를 두지 않았다는 확인). 겹침 없음.
- 게임 확인: OSO2-G07 — 개인 기사단 탭에서 안내 한 줄이 카드 오른쪽 끝을 넘지 않고 구분선·버튼 줄과 닿지 않는다. OSO2-G17 — 치트 화면 아래쪽에서 갈래 글·버튼 넷·안내 두 줄이 서로 닿지 않고 하단 바를 넘지 않는다.
- 세이브·번호: 새 문구 1개(`cks_eq_note2`), 문구 2개의 내용 바뀜.

### R2-WC23 (하) 메뉴 줄 이름 `기사단 군대 지휘`와 화면 이름 `군사 지휘`가 다르다
- 묶음: 화면
- 원장·시나리오: 없음, 없음(캡처 `X_T1_camp_mods_menu_10_lines_scroll`)
- 지금: 야영 → 모드 기능 메뉴의 줄 문구 `camp` `기사단 군대 지휘`(`W/omcs_ui.py:34`). 화면 제목 `군사 지휘 본부`(`:29`), 설정 `군사 지휘 설정`(`:36`), 본부 분류 버튼 `군사 지휘`(`W/oso_const.py:527`). 기능 이름은 문서에서 `기사단 군사 지휘(OMCS)`(`docs/FEATURES.md:28`).
- 증거: `verdict_C.md:35`(`WC23`: 메뉴 여섯째 줄 `기사단 군대 지휘`, 본부 분류 버튼 `군사 지휘`). 화면 규칙 R11.
- 바라는 동작: 모드 기능 메뉴의 줄이 `기사단 군사 지휘`로 보인다(화면·버튼의 `군사 지휘`와 같은 말).
- 방법: `W/omcs_ui.py:34`의 문구를 `기사단 군사 지휘`로. 문서에서 메뉴 줄 이름으로 쓴 곳을 함께 고친다: `docs/FEATURES.md:28`(진입 칸), `docs/omcs/OMCS_01_DESIGN.md:262`, `docs/omcs/OMCS_04_BASE.md:26`. 고칠 곳은 이 넷이 전부다(`git grep -n "기사단 군대 지휘" -- docs/FEATURES.md docs/omcs tools HANDOFF.md games`의 결과가 이 네 줄). 지난 기록 `docs/final/`·`docs/final2/`·`docs/archive/`·`reports/`는 그대로 둔다.
- 미치는 곳: 이 문구를 단정하는 시험은 없다(위 검색에서 `tools/` 아래는 `omcs_ui.py:34` 한 줄). `U18`(모드 기능 메뉴 묶기, CMP_MISC 초안)이 같은 메뉴를 고치지만 이 줄의 문구는 건드리지 않는다.
- 통과 조건: `grep -c "기사단 군대 지휘" tools/wbmerge/omcs_ui.py`가 0(지금 1)이고 `grep -c "기사단 군사 지휘" tools/wbmerge/omcs_ui.py`가 1 이상. `git grep -c "기사단 군대 지휘" -- docs/FEATURES.md docs/omcs`가 0(지금 세 파일에 한 줄씩).
- 게임 확인: 야영 → 행동 → 모드 기능 메뉴에서 줄 이름을 본다(시나리오 번호 없음).
- 세이브·번호: 문구 내용만.

### R2-WC24 (하) 지휘관 상세가 속성을 `힘`·`지능`으로, 숙련을 `폴암`·`석궁`으로 적는다
- 묶음: 화면
- 원장·시나리오: 없음, 없음
- 지금: `W/omcs_ui_cmd.py:26` — `dt_attr` `힘 {reg1}, 민첩 {reg2}, 지능 {reg3}, 매력 {reg4}`, `dt_prof1` `한손 {reg1}, 양손 {reg2}, 폴암 {reg3}, 활 {reg4}`, `dt_prof2` `석궁 {reg5}, 투척 {reg6}, 화기 {reg7}`(그리는 곳 `:139~140`, 자리 (66, 458)·(66, 398)·(66, 368), 왼쪽 카드 x 50~580 `:132`). 게임 번역의 속성 이름은 근력·민첩·지력·매력(`build/final2/base/base15/languages/ko/ui.csv:92~95`), 무기 숙련 이름은 `한손 무기`·`양손 무기`·`장병기`·`활`·`쇠뇌`·`투척 무기`·`화기`다(같은 파일 `:269~275` `ui_one_handed_weapons`~`ui_firearms`, 설명 줄 `:99`·`:101`도 `장병기`·`쇠뇌`. 끝 모듈 `build/er2/module/languages/ko/ui.csv`의 같은 줄도 같다). 기사단 요새 화면은 이미 그 이름이다(`W/oso_ckstat.py:30~31` `ATTRS`·`PROFS`).
- 증거: `verdict_C.md:36`(`WC24`)·`:165`(숙련 이름 곁가지), `verdict_D.md`의 `WD35`(같은 건). 숙련 이름은 `FIX_COMMON.md` 8-6절 조정 5로 이 항목에 합쳤다.
- 바라는 동작: 지휘관 상세의 속성 줄이 `근력 n, 민첩 n, 지력 n, 매력 n`으로, 숙련 두 줄이 `한손 무기 n, 양손 무기 n, 장병기 n, 활 n` / `쇠뇌 n, 투척 무기 n, 화기 n`으로 보인다. 기사단 요새의 능력치 수정 화면과 캐릭터 창이 쓰는 이름과 같다.
- 방법: `:26`의 세 문구 내용만 바꾼다 — `dt_attr` → `근력 {reg1}, 민첩 {reg2}, 지력 {reg3}, 매력 {reg4}`, `dt_prof1` → `한손 무기 {reg1}, 양손 무기 {reg2}, 장병기 {reg3}, 활 {reg4}`, `dt_prof2` → `쇠뇌 {reg5}, 투척 무기 {reg6}, 화기 {reg7}`. 기사단 요새 쪽(`W/oso_ckstat.py:31`)은 게임 이름과 이미 같아 고치지 않는다. 자리는 그대로다: 모형 폭으로 숙련 첫 줄(값이 세 자리일 때)이 x 66~517, 둘째 줄이 66~376이라 카드 오른쪽 끝 580 안이다(`tmp_OSO2/widths2.py` 출력. 지금은 401·328).
- 미치는 곳: 고칠 시험: `W/test_omcs_cmd.py:244`(상세 문구 `힘 20, 민첩 17, 지능 13, 매력 17`·`한손 295, 양손 295, 폴암 295, 활 295`·`석궁 295, 투척 295, 화기 295`를 단정). 문서에 고칠 줄은 없다(`git grep -n "폴암" -- docs/omcs` 0건). 같은 낱말이 병종 공방의 문구에도 있으나 결정(조정 5)이 가리킨 것은 지휘관 상세라 이 항목에서 고치지 않는다.
- 통과 조건: `W/test_omcs_cmd.py:244`의 기대값을 `근력 20, 민첩 17, 지력 13, 매력 17`·`한손 무기 295, 양손 무기 295, 장병기 295, 활 295`·`쇠뇌 295, 투척 무기 295, 화기 295`로 바꾸면 지금 코드에서 실패하고 고친 뒤 통과한다.- 게임 확인: 군사 지휘 본부 → 지휘관 관리 → 상세(시나리오 번호 없음).
- 세이브·번호: 문구 내용만.

### R2-WC32 (하) 치트 능력치 수정의 아래 띠에서 아이콘이 버튼 하나에만 있다
- 묶음: 화면
- 원장·시나리오: OSO2-L11, OSO2-G17
- 지금: `W/oso_ckstat.py:271~272` — 치트 갈래의 아래 띠는 아이콘 `equip` 하나(87, 27)와 버튼 넷(x 200·400·600·800, 폭 170). 일반 갈래(`:276~278`)는 아이콘 둘과 버튼 셋(폭 190).
- 증거: `verdict_C.md:44`(`WC32`: 아래 띠 `장비 고르기`(아이콘)·`되돌리기`·`적용`·`뒤로`).
- 바라는 동작: 치트 화면 아래 띠의 네 버튼이 같은 꼴로 보인다(아이콘 없음).
- 방법: `:271`의 `*icon(mesh, place, 'equip', 87, 27, 36)`을 뺀다. 버튼 사이가 30이라 아이콘 넷은 들어가지 않으므로 넷 다 아이콘 없이 맞춘다. 버튼 자리는 그대로.
- 미치는 곳: 같은 파일: `U19-나`·`R2-WC20`(같은 갈래의 위쪽 줄). `W/test_oso_ckstat.py:239`(하단 버튼 4개)는 그대로 참. `W/test_ui_icons.py`의 화면별 아이콘 표(`:19~27`)에는 이 화면(`prsnt_oso_ckstat`)이 없어 그대로 참(`equip` 아이콘은 다른 화면에서 계속 쓴다).
- 통과 조건: `W/test_oso_ckstat.py` `[5]`에 — 치트 모드로 연 화면에서 y 27의 아이콘이 0개(지금 1개), 일반 모드에서는 2개 그대로.
- 게임 확인: OSO2-G17 — 치트 능력치 수정 화면의 아래 띠.
- 세이브·번호: 없음.

### R2-WC33 (하) 값을 고친 채 `기사`·`하사관`을 바꾸면 고친 값이 알림 없이 버려진다
- 묶음: 화면
- 원장·시나리오: OSO2-L09, OSO2-G13
- 지금: `W/oso_ckstat.py:297~298` — `기사`·`하사관` 버튼이 `oso_ck_troop`을 바꾸고 읽음 표시(`READY`)를 0으로 해 화면을 다시 연다. `:246~247`이 값을 다시 읽으므로 고치던 값은 사라진다(고치는 값 칸은 두 병종이 함께 쓴다). 바꾼 곳의 수는 `oso_cks_cost`의 reg1이다(`:187`).
- 증거: `verdict_C.md:45`(`WC33`), `verdict_D.md:24`(`WD11`).
- 바라는 동작: 고친 값이 있는 채로 `기사`·`하사관`을 누르면 병종이 바뀌지 않고 `적용하거나 되돌린 뒤 바꾸십시오.`라는 알림이 뜬다. 고친 값이 없으면 지금처럼 바뀐다. `되돌리기`·`뒤로`·Esc는 지금 그대로다.
- 방법: `:297`·`:298`의 연산 앞에 `call_script oso_cks_cost` · `try_begin` · `gt reg1 0` · `display_message qstr_oso_cks_sw_block {NOTE_BAD}` · `else_try_begin` · (지금 연산) · `end_try`. 새 문구 `cks_sw_block` `적용하거나 되돌린 뒤 바꾸십시오.`(16단계 `TEXTS_F2` 끝. `TEXTS_CK`에 더하지 않는다). 색은 `NOTE_BAD`다: 지시서 2에서 먼저 들어가는 DPL의 `V035`가 양피지 위 거절 알림의 색으로 `W/oso_ui.py`에 두는 상수(0x8A1C00)이고, 이 알림은 능력치 수정 화면(양피지) 위에 뜬다.
- 미치는 곳: 같은 파일의 다른 화면 항목과 다른 줄. 그대로 참인 시험: `W/test_oso_ckstat.py:224`(`하사관으로`: 바로 앞 `:222`에서 `되돌리기`를 눌러 고친 값이 없는 상태에서 누른다).
- 통과 조건: `W/test_oso_ckstat.py` `[5]`에 — 숫자 상자 하나를 바꾼 뒤 `하사관`을 누르면 `oso_ck_troop`이 그대로 0이고 `vm.msgs[-1] == '적용하거나 되돌린 뒤 바꾸십시오.'`이며 고친 값 칸이 남아 있다(지금은 1로 바뀌고 값이 사라진다). `되돌리기` 뒤에 누르면 1.
- 게임 확인: OSO2-G13 — 값을 하나 올린 채 `하사관`을 눌러 알림과 남은 값을 본다.
- 세이브·번호: 새 문구 1개.

### R2-WD30 (하) 능력치 수정 확인 패널 두 줄의 글자가 닿는다
- 묶음: 화면
- 원장·시나리오: OSO2-L09, OSO2-G12·OSO2-G13
- 지금: `cks_cf` `{s1} 능력치 {reg1}곳을 바꿉니다.^비용 {reg2} 디나르 (기사단 자금 {reg3} -> {reg4})`와 `cks_cf_short` `{s1} 능력치를 바꿀 수 없습니다.^비용 {reg2} 디나르 (기사단 자금 {reg3} 디나르, {reg4} 디나르 부족)`(`W/oso_ckstat.py:100~101`)를 한 문구로 그린다(`:283~284` `ptext`). 줄을 따로 둔 선례는 `W/oso_eximp.py:383~384`(`ptext` 둘, 둘째 y 390).
- 증거: 캡처 `build\final2\shots\G2\OSO2-S03g_T1_confirm_panel_two_changes.png`, `OSO2-S03h_T1_confirm_panel_fund_short.png` — x 약 838~850, y 약 397~402에서 첫 줄 `TestKnight`의 `g`와 둘째 줄 `(기`가 2~4픽셀 닿는다(`verdict_D.md:43`).
- 바라는 동작: 확인 패널의 두 줄 사이가 가져오기 확인 패널만큼 벌어져 글자가 닿지 않는다.
- 방법: 두 문구의 `^` 앞부분만 기존 문구에 남기고, 뒷부분을 새 문구 둘로 옮긴다(16단계 `TEXTS_F2` 끝. `TEXTS_CK`에 더하지 않는다): `cks_cf2` `비용 {reg2} 디나르 (기사단 자금 {reg3} -> {reg4})`, `cks_cf_short2` `비용 {reg2} 디나르 (기사단 자금 {reg3} 디나르, {reg4} 디나르 부족)`. `:283`은 `panel([*ptext('cks_cf'), *ptext('cks_cf2', 500, 390)])`, `:284`는 `panel([*ptext('cks_cf_short'), *color(RED), *ptext('cks_cf_short2', 500, 390), *color(RED)], ok=False)`.
- 미치는 곳: 같은 `^` 꼴인 `W/oso_const.py:297`(`pm_cf_line`)·`:333`(`fc_cf_build`)·`:510~511`은 닿는지 캡처로 확인되지 않아 건드리지 않는다. 고칠 시험: `W/test_oso_ckstat.py:220`(`any('능력치 1곳을 바꿉니다' in t and '50000 디나르' in t for t in tx)` — 한 오버레이에 두 글이 함께 있다고 본다. 두 오버레이로 나눠 단정한다). `:229`(`바꿀 수 없습니다`가 든 글이 있음)는 그대로 참.
- 통과 조건: `W/test_oso_ckstat.py:220`을 — 글자에 `능력치 1곳을 바꿉니다.`로 끝나는 오버레이와 `50000 디나르`가 든 `비용 `으로 시작하는 오버레이가 따로 있고(지금 하나) 둘째의 y가 390, `not TO.overlaps(vm)`. 자금 부족 패널(`:229`)도 둘째 줄 `비용 `으로 시작하는 오버레이의 y가 390.
- 게임 확인: OSO2-G12 — 이름에 `g`·`y`가 든 병종으로 확인 패널을 띄워 두 줄이 닿지 않는지 본다. OSO2-G13(자금 부족 패널)도 같다.
- 세이브·번호: 새 문구 2개, 문구 2개의 내용 바뀜.

### R2-WD37 (하) 비용 무료 치트 상태인데 `올린 값만 비용이 듭니다` 안내가 남는다
- 묶음: 화면
- 원장·시나리오: OSO2-L09·OSO2-L13, OSO2-G15
- 지금: `W/oso_ckstat.py:274` — 일반 모드에서 `cks_note` `올린 값만 비용이 듭니다. 내린 값은 돌려받지 못합니다.`를 조건 없이 그린다. 비용 줄은 `oso_ch_free`가 1이면 `비용 없음 (비용 무료 치트)`로 바뀐다(`:190`).
- 증거: 캡처 `build\final2\shots\G2\OSO2-S03f_T1_free_cheat_cost_line.png`(`verdict_D.md:50`).
- 바라는 동작: `비용 무료` 치트가 켜져 있으면 그 안내 줄이 보이지 않는다(둘째 안내 줄은 그대로).
- 방법: `:274`의 `cks_note` 세 연산을 `try_begin` · `!eq oso_ch_free 1` · … · `end_try`로 감싼다. 화면을 열 때 한 번 보면 된다(그 값은 치트 화면에서만 바뀐다).
- 미치는 곳: `:275`(`cks_note2`)는 자리 그대로.
- 통과 조건: `W/test_oso_ckstat.py` `[5]`에 — `oso_ch_free = 1`로 일반 모드 화면을 열면 글자에 `올린 값만 비용이 듭니다`가 없다(지금 있음). 0이면 있다.
- 게임 확인: OSO2-G15 — `비용 무료`를 켠 뒤 기사단 화면의 `능력치 수정`.
- 세이브·번호: 없음.

### R2-C09 (하) 원본 장비 창 위에 뜨는 알림은 어두운 색으로 바꾸지 않는다
- 묶음: 화면
- 원장·시나리오: OSO2-L15, OSO2-G19
- 지금: `W/oso_ckstat.py:202`·`:204`(`oso_cks_equip`) — `display_message qstr_oso_cks_eq_busy 4474111`(= 0x4444FF, 진한 파랑). 이 알림은 치트 장비 고르기가 원본 장비 화면을 여는 순간에 떠서 양피지가 아니라 어두운 장비 창 위에 놓인다. 지시서 2에서 먼저 들어가는 DPL의 `V035`는 '알림을 낸 뒤 어두운 원본 창을 여는 것은 그대로'라는 규칙으로 이 두 줄을 건드리지 않으므로, 이 항목 차례에도 색 인자는 4474111이다.
- 증거: `verdict_D.md:26`(`WD13`: `crop/D_S05b_notice.png` — `진행 중이던 TestKnight`가 어두운 나무 바탕과 인형 다리 위에서 읽기 어렵다), `verdict_C.md:81`(표 2 `C09`). `FIX_COMMON.md` 8-3절 U10과 6절(색 인자를 빼는 판단을 받아들임).
- 바라는 동작: `진행 중이던 … 장비 교체를 바로 끝냈습니다.` 알림이 어두운 장비 창 위에서 밝은 글자(엔진 기본색인 흰색)로 읽힌다.
- 방법: `:202`·`:204`의 `display_message`에서 색 인자를 뺀다(인자가 없으면 엔진 기본색이다. 병종 공방의 알림이 이 꼴이다: `tools/pctf/pctf_screens.py:333`). 색 값을 새로 고르지 않는다: 엔진 기본색이 어두운 창 위의 원본 알림과 같은 색이다. 시험 해석기를 보강한다 — `W/test_oso.py`의 `VM`은 알림의 글만 남기고 색을 버린다(`:499~500` `display_message` 갈래가 `self.msgs.append(self.text(a[0]))`만 한다). 그 갈래에 `self.msgcol.append(a[1] if len(a) > 1 else None)`을 더하고 `reset()`(`:115~123`)에 `self.msgcol = []`을 더한다(`msgs`와 길이가 늘 같다. 기존 단정은 `msgs`만 보므로 그대로다).
- 미치는 곳: 같은 파일의 다른 알림(`:176` 등)은 능력치 수정 화면(양피지) 위라 `V035`가 정한 색 그대로다. `W/test_oso.py`의 해석기는 OSO·OMCS·DFES 시험이 함께 쓴다 — 더하는 것은 기록 하나라 다른 시험에 닿지 않는다.
- 통과 조건: `W/test_oso_ckstat.py` `[6]`에 — 교체가 진행 중인 세계에서 `vm.run('oso_cks_equip')` 뒤 `vm.msgs[-1]`이 `…장비 교체를 바로 끝냈습니다.`이고 `vm.msgcol[-1] is None`(지금 4474111).
- 게임 확인: OSO2-G19 — 기사 장비 교체를 걸어 둔 채 치트 `장비 고르기`를 열어 왼쪽 아래 알림이 읽히는지 본다.
- 세이브·번호: 없음.

## 3. 문서

### OSO2-D01 (하) `docs/FEATURES.md`의 수치 설정 수가 옛 값이다
- 묶음: 문서
- 원장·시나리오: OSO2-L10·OSO2-L24, 없음
- 지금: `docs/FEATURES.md:141` — `값 157개 가운데 153개를 15쪽(일반, 시설 13종, 기사단 순찰대)에 걸쳐 … 1개(가져오기 횟수)는 설정 화면 체크박스 … 나머지 3개는 파일에서만`.
- 증거: `tmp_OSO2/count_cfg.out` — 키 200, 쪽에 보이는 키 196, 19쪽, 쪽에 없는 키 `command_per`·`op_size`·`op_kpct`·`ei_repeat`(`ei_repeat`는 체크박스). 코드 `W/oso_const.py`의 `make_params`.
- 바라는 동작: 해당 없음(문서).
- 방법: 그 줄의 수를 `값 200개 가운데 196개를 19쪽(일반, 시설 13종, 기사단 순찰대, 개인 기사단 강화 4쪽)`으로. 뒤 문장(체크박스 1개, 파일에서만 3개)은 그대로 맞다.
- 미치는 곳: `OSO2-D05`(같은 수를 적은 설계 문서).
- 통과 조건: `grep -n "157개\|15쪽" docs/FEATURES.md`가 그 줄을 내지 않는다(지금 낸다). `grep -c "값 200개 가운데 196개를 19쪽" docs/FEATURES.md`가 1(지금 0).
- 게임 확인: 없음
- 세이브·번호: 해당 없음.

### OSO2-D02 (중) 인계 문서의 OSO 변수 범위가 옛 값이다
- 묶음: 문서
- 원장·시나리오: OSO2-L25, 없음
- 지금: `HANDOFF.md:89` — `16단계. 변수 2000~2225(226개)`. `docs/oso/OSO_11_SAVE_COMPATIBILITY.md:20` — `지금은 226개(2000~2225)`. 같은 문서 `:174`·`:181`은 269·270개로 맞게 적었다.
- 증거: `tmp_OSO2/count_cfg.out` — 변수 base 2000 + 270개(끝 `oso_c_ckc_skill`, `oso_c_ei_repeat`), `W/oso_layout.json`.
- 바라는 동작: 해당 없음(문서). 새 변수를 둘 자리를 찾는 사람이 2226부터 비었다고 읽지 않게 한다.
- 방법: 두 줄의 수를 **고친 뒤의 실제 값**으로 쓴다. 지시서 1의 `OSO2-U03`이 변수 하나(`oso_cheat`, 2270)를 더하므로 271개다(`OSO2-U03`의 통과 조건 ⑧이 같은 수를 단정한다: `W/test_oso_eximp.py:178`). ① `HANDOFF.md:89`의 `변수 2000~2225(226개)` → `변수 2000~2270(271개)`. ② `OSO_11_SAVE_COMPATIBILITY.md:20`의 `지금은 226개(2000~2225)이고 늘어난 52개는 … 절에 있다.` → `OSO_23까지 226개(2000~2225)로 늘었고(늘어난 52개는 … 절에 있다) 지금은 271개(2000~2270)다.`(절 이름은 원문대로). ③ 같은 문서 `:181`(변수 `oso_c_ei_repeat`를 더한 기록) 아래에 같은 꼴로 한 줄을 더한다: `변수 oso_cheat 1개를 배치 끝에 더했다(2270, oso_layout.json 271개). 2차 최종 검수 OSO2-U03: 치트 사용 칸.`
- 미치는 곳: `OSO2-U03`(지시서 1, 먼저). `HANDOFF.md:89`는 이 항목만 고친다(BLD의 `BLD-D08`은 그 줄을 건드리지 않는다).
- 통과 조건: `grep -c "2000~2225" HANDOFF.md`가 0(지금 1)이고 `grep -c "2000~2270(271개)" HANDOFF.md`가 1. `grep -c "지금은 226개" docs/oso/OSO_11_SAVE_COMPATIBILITY.md`가 0(지금 1)이고 `grep -c "271개" docs/oso/OSO_11_SAVE_COMPATIBILITY.md`가 2 이상(지금 0). 같은 문서의 `:131`·`:133`(그 절이 쓰인 `OSO_23` 시점의 수 `226개`)과 `:147`(변수 2225번의 표 줄)은 그때의 기록이라 그대로 둔다.
- 게임 확인: 없음
- 세이브·번호: 해당 없음.

### OSO2-D03 (하) A149의 '`장비 고르기`는 요새에서만'이 남아 있다
- 묶음: 문서
- 원장·시나리오: OSO2-L12·OSO2-L14, 없음
- 지금: `docs/oso/OSO_DECISIONS.md:137` — `치트 화면 개인 기사단 → 같은 화면을 치트 모드로, 장비 고르기는 요새에서만`. `docs/oso/OSO_24_CK_STATS.md:56`과 `HANDOFF.md:132`는 2026-12-10부터 어디서든 된다고 적는다.
- 증거: 코드 `W/oso_ckstat.py:200~207`(자리 검사 없음), `:97`의 주석(옛 '요새에서만' 문구 자리).
- 바라는 동작: 해당 없음(문서).
- 방법: `:137`의 그 구절 뒤에 `(2026-12-10부터 어디서든. OSO_24 56행)`을 덧붙인다(결정 기록이라 옛 글은 지우지 않는다). `OSO2-C03`·`U14`가 복귀 방식을 바꾸므로 `docs/oso/OSO_24_CK_STATS.md:56`의 `요새에 있으면 요새 메뉴가, 밖이면 야영 메뉴가 이 화면을 다시 연다`를 `치트 화면을 연 길(요새 메뉴의 설정 줄이면 요새 메뉴, 야영이면 야영 메뉴)이 이 화면을 다시 연다`로 고친다.
- 미치는 곳: `OSO2-C03`.
- 통과 조건: `:137`에 `2026-12-10`이 있다(지금 없음). `OSO_24_CK_STATS.md:56`에 `밖이면 야영 메뉴`가 없다.
- 게임 확인: 없음
- 세이브·번호: 해당 없음.

### OSO2-D04 (하) A141 줄이 A144로 바뀐 거르기를 옛 설명으로 적는다
- 묶음: 문서
- 원장·시나리오: OSO2-L04·OSO2-L05, 없음
- 지금: `docs/oso/OSO_DECISIONS.md:129` — `판정을 고쳐 쓰는 대신 빼서 종류·슬롯 65·성별·가격대만 남김`. `:132`(A144)는 슬롯 65 검사를 연습 아이템 구간 빼기로 바꿨다고 적는다.
- 증거: 코드 `W/oso_orders.py:397~403`(슬롯 65 검사 대신 `!is_between` 구간 빼기).
- 바라는 동작: 해당 없음(문서).
- 방법: `:129`의 그 구절 뒤에 `(슬롯 65 검사는 A144에서 연습 아이템 구간 빼기로 바뀜)`을 덧붙인다.
- 미치는 곳: 없음.
- 통과 조건: `:129`에 `A144`가 있다(지금 없음).
- 게임 확인: 없음
- 세이브·번호: 해당 없음.

### OSO2-D05 (하) 설계 문서 세 곳이 '지금 156개·15쪽'이라 적는다
- 묶음: 문서
- 원장·시나리오: OSO2-L24·OSO2-L25, 없음
- 지금: `docs/oso/OSO_14_SETTINGS.md:41` — `지금 수치 설정은 15쪽 156개이고 이 가운데 3개는 화면에 없다`. `docs/oso/OSO_01_SYSTEM_ARCHITECTURE.md:25` — `값 156개(화면에 없는 3개 포함 …)`. `docs/oso/OSO_11_SAVE_COMPATIBILITY.md:149` — `수치 설정 변수(oso_c_*)는 156개이고 이 가운데 화면에 나오는 것은 153개다`.
- 증거: `tmp_OSO2/count_cfg.out`(200개, 화면 196개, 19쪽).
- 바라는 동작: 해당 없음(문서).
- 방법: ① `OSO_14_SETTINGS.md:41` → `지금 수치 설정은 19쪽 200개이고 이 가운데 4개는 화면에 없다`(파일 전용 3개와 설정 화면 체크박스 1개). ② `OSO_01_SYSTEM_ARCHITECTURE.md:25` → `값 200개(화면에 없는 4개 포함 …)`(괄호 안 나머지 글은 그대로). ③ `OSO_11_SAVE_COMPATIBILITY.md:149`의 둘째 문장은 그 절이 쓰인 시점의 수이므로 수를 바꾸지 않고 시점을 밝힌다: `수치 설정 변수(oso_c_*)는 156개이고 이 가운데 화면에 나오는 것은 153개다.` → `OSO_23까지 수치 설정 변수(oso_c_*)는 156개이고 이 가운데 화면에 나오는 것은 153개였다(지금은 200개, 화면에 196개).`(`oso_c_*`의 백틱은 원문대로 둔다).
- 미치는 곳: `OSO2-D01`.
- 통과 조건: `grep -c "156개" docs/oso/OSO_14_SETTINGS.md docs/oso/OSO_01_SYSTEM_ARCHITECTURE.md`가 두 파일 모두 0(지금 한 줄씩). `grep -c "지금은 200개, 화면에 196개" docs/oso/OSO_11_SAVE_COMPATIBILITY.md`가 1(지금 0).
- 게임 확인: 없음
- 세이브·번호: 해당 없음.

### OSO2-D06 (중) '직접 수정과 B가 섞여도 어긋나지 않는다'는 잘린 경우에 맞지 않는다
- 묶음: 문서
- 원장·시나리오: OSO2-L07·OSO2-L09, 없음
- 지금: `docs/oso/OSO_24_CK_STATS.md:51` — `직접 수정은 B의 기록(940~959)을 건드리지 않는다. B는 그 위에 차이만 더하므로 둘이 섞여도 어긋나지 않는다.`
- 증거: `tmp_OSO2/exp_bonus.out` E2·E3(`OSO2-C02`).
- 바라는 동작: 해당 없음(문서).
- 방법: `OSO2-C02`를 고친 뒤의 동작으로 그 줄을 다시 쓴다: B는 목표가 바뀔 때만 그 차이를 더하고, 지난 목표를 병종 슬롯 960~979에 둔다. 상·하한에서 잘린 몫은 다시 넣지 않으며, 설정을 내릴 때는 더했던 만큼(기록)까지만 뺀다. 같은 문서 `:42`(복사 방식)는 `OSO2-C01`에서 고친다.
- 미치는 곳: `OSO2-C02`(먼저).
- 통과 조건: `:51` 근처에 `960`이 있고 `어긋나지 않는다`만으로 끝나지 않는다(지금 없음).
- 게임 확인: 없음
- 세이브·번호: 해당 없음.

### OSO2-D07 (하) '값 0만 빼고 모두 나온다'가 값 624 투구에 맞지 않는다
- 묶음: 문서
- 원장·시나리오: OSO2-L05, 없음
- 지금: `docs/FEATURES.md:153`·`docs/oso/OSO_DECISIONS.md:132` — `연습·튜토리얼·투기장 아이템과 값 0만 빼고 고유 아이템까지 모두 나온다`.
- 증거: `tmp_OSO2/check_shop.out`(4개가 빠짐).
- 바라는 동작: 해당 없음(문서).
- 방법: 문서는 고치지 않는다. `OSO2-C05`가 코드를 문서와 같게 만든다. 4절에 `OSO2-C05`에 합침으로 적는다.
- 미치는 곳: `OSO2-C05`.
- 통과 조건: `OSO2-C05`의 통과 조건과 같다.
- 게임 확인: 없음
- 세이브·번호: 해당 없음.

### OSO2-C04 (중) 기능을 끈 세이브에서도 강화 추가 수치가 반영된다는 것을 문서에 적는다 (U4)
- 묶음: 문서
- 원장·시나리오: OSO2-L07·OSO2-L08, 없음
- 지금: `oso_ck_bonus`에는 `oso_off` 검사가 없다(`W/oso_ckstat.py:145~153`, 부르는 곳 `:228~232`·`W/oso_patch.py:199`). 추가 수치의 기본값 가운데 34개가 0이 아니다(`tmp_OSO2/count_cfg.out`). `docs/oso/OSO_24_CK_STATS.md`의 B 설명(`:42`~`:51`)과 설정 화면의 끔 안내(`W/oso_const.py:278`)에는 이 점이 없다.
- 증거: `tmp_OSO2/exp_off_ret.out` C04 — `oso_off = 1`, 단계 3에서 `oso_daily` → 근력 10 → 13, 기록 3. 사용자 결정 U4(코드는 그대로).
- 바라는 동작: 해당 없음(문서). 게임 동작은 바꾸지 않는다.
- 방법: `docs/oso/OSO_24_CK_STATS.md`의 B 절(`:51` 다음)에 한 줄을 더한다: `기사단 요새 기능 사용`을 끈 세이브에서도 단계별 추가 수치는 계속 반영된다(사용자 결정 2026-12-11. 원본 작전실로 올린 강화 단계에도 붙는다. 붙지 않게 하려면 수치 설정의 개인 기사단 강화 값을 0으로 둔다). `HANDOFF.md`·`docs/FEATURES.md`에는 고칠 줄이 없다(두 파일에서 `끄면`으로 찾은 줄 가운데 기사단 요새 기능을 끈 상태를 말하는 줄이 없다). 코드와 게임 문구는 건드리지 않는다.
- 미치는 곳: `OSO2-D06`(같은 절).
- 통과 조건: `grep -n "끈 세이브" docs/oso/OSO_24_CK_STATS.md`가 한 줄 이상(지금 0줄).
- 게임 확인: 없음
- 세이브·번호: 해당 없음.

## 4. 항목 대조

| ITEMS의 ID | 지시서의 자리 | 상태 |
| --- | --- | --- |
| OSO2-C01 | 1절 `OSO2-C01` | 썼음 |
| OSO2-C02 | 1절 `OSO2-C02` | 썼음 |
| OSO2-C03 | 1절 `OSO2-C03` | 썼음 |
| OSO2-C05 | 1절 `OSO2-C05` | 썼음 |
| OSO2-C06 | 1절 `OSO2-C06` | 썼음 |
| OSO2-T01 | 1절 `OSO2-T01` | 썼음 |
| OSO2-T02 | 1절 `OSO2-T02` | 썼음 |
| OSO2-T03 | 1절 `OSO2-T03` | 썼음 |
| OSO2-T04 | 2절 `OSO2-T04`(`U19-나` 바로 뒤) | 썼음(지시서 2로 옮김: 지금 배치에서는 실패하는 단정이라 배치를 바꾸는 `U19-나`와 한 묶음) |
| OSO2-T05 | 1절 `OSO2-T05` | 썼음 |
| OSO2-T07 | 1절 `OSO2-T07` | 썼음 |
| OSO2-T08 | 1절 `OSO2-T08` | 썼음 |
| OSO2-D01 | 3절 `OSO2-D01` | 썼음 |
| OSO2-D02 | 3절 `OSO2-D02` | 썼음 |
| OSO2-D03 | 3절 `OSO2-D03` | 썼음 |
| OSO2-D04 | 3절 `OSO2-D04` | 썼음 |
| OSO2-D05 | 3절 `OSO2-D05` | 썼음 |
| OSO2-D06 | 3절 `OSO2-D06` | 썼음 |
| OSO2-D07 | 3절 `OSO2-D07` | 썼음(문서는 그대로 두고 `OSO2-C05`가 코드를 문서에 맞춘다) |
| OSO2-X01 | 1절 `OSO2-X01` | 썼음 |
| OSO2-X02 | 1절 `OSO2-X02` | 썼음 |
| OSO2-X03 | 1절 `OSO2-C02` | 다른 항목에 합침(`OSO2-C02`: 목표가 그대로면 연산이 없고 복사도 없어진다) |
| V082 | 2절 `V082` | 썼음(병종 공방 몫 포함) |
| V083 | 지시서에 없음 | 검수 세션 몫(고칠 곳이 `docs/final2/work/SCREENS.md`뿐이다. 판정표 `검수 세션 몫`에 파일·줄·바꿀 글) |
| OSO2-C04 | 3절 `OSO2-C04` | 썼음 |
| OSO2-U03 | 1절 `OSO2-U03` | 썼음 |
| OSO2-T06 | 1절 `OSO2-T06` | 썼음 |
| U14 | 1절 `U14` | 썼음 |
| R2-WC14 | 2절 `R2-WC14` | 썼음 |
| R2-WC20 | 2절 `R2-WC20` | 썼음 |
| R2-WC23 | 2절 `R2-WC23` | 썼음 |
| R2-WC24 | 2절 `R2-WC24` | 썼음(조정 5의 숙련 이름 `폴암`·`석궁` 포함) |
| R2-WC32 | 2절 `R2-WC32` | 썼음 |
| R2-WC33 | 2절 `R2-WC33` | 썼음 |
| R2-WD30 | 2절 `R2-WD30` | 썼음 |
| R2-WD37 | 2절 `R2-WD37` | 썼음 |
| R2-C01 | 1절 `R2-C01` | 썼음 |
| R2-C10 | 1절 `R2-C10` | 썼음 |
| R2-C11 | 1절 `R2-C11` | 썼음(조정 5의 지휘관 모집 알림 포함. 같은 꼴인 계열 승급·하사관 승급·장비 주문·지휘관 승급 알림도 함께) |
| R2-C12 | 1절 `R2-C11` | 다른 항목에 합침(`R2-C11`) |
| R2-C14 | 1절 `R2-C14` | 썼음 |
| R2-C15 | 1절 `R2-C14` | 다른 항목에 합침(`R2-C14`) |
| R2-C16 | 1절 `R2-C16` | 썼음 |
| R2-C17 | 1절 `R2-C17` | 썼음(군대 목록의 `작전 중`·`대기` 거르기와 지휘관 관리의 `작전 중` 거르기 포함) |
| R2-C18 | 1절 `R2-C18` | 썼음(`해산` 버튼 포함) |
| R2-C09 | 2절 `R2-C09` | 썼음 |
| R2-C28 | 지시서에 없음 | 검수 세션 몫(고칠 곳이 `docs/final2/work/SCENARIOS.md`·`LEDGER.md`뿐이다. 판정표 `검수 세션 몫`) |
| U19-나 | 2절 `U19-나` | 썼음 |

48건: 제목을 둔 항목 43(1절 코드 23, 2절 화면 12, 3절 문서 8), 합침 3, 검수 세션 몫 2(`V083`·`R2-C28`), `NEEDS_CONTEXT` 0.
