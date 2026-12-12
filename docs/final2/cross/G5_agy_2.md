# G5 수정 결과 검토 — OSO2(기사단 요새·기사단 군사 지휘), PCTF2(병종 공방), CMP_MISC(야영·도시 메뉴, Pendor Tweaks, 상점, 보석 주머니), X(단위 사이 맞물림)

## 1. 지적

| 번호 | 단위·항목 ID | 관점 | 심각도 | 근거(`파일:줄`) | 지적(무엇이 틀렸나, 어떤 상황에서 어떻게 되나) | 고칠 방향 |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | OSO2 · `R2-C11` | A | 중 | repo/tools/wbmerge/omcs_gear.py:120, repo/tools/wbmerge/omcs_gear.py:128, repo/tools/wbmerge/omcs_gear.py:157, repo/tools/wbmerge/oso_cheat.py:125 | 지시서(fix/unit/OSO2.md:279)가 지휘관 장비(`omcs_gear_do`)는 이미 비용 0을 가른다고 보고 수정 목록에서 뺐으나, 실제 `omcs_gear.py:128`은 비용(`:l2`)이 아니라 출처(`eq omcs_gr_src 0`, 구입 vs 보유품 지급)로 분기한다. 치트 `비용, 유지비 면제`(`oso_ch_mfree == 1`)가 켜지면 `oso_cheat.py:125`가 `omcs_gear_try`의 비용(`:l7`)을 0으로 만들어 `:l2 == 0`이 되는데도, 구입(`omcs_gr_src == 0`) 시 `qstr_omcs_gr_done`(`{s1}: 장비를 바꾸었습니다. (군사 예산 -0 디나르)`)가 그대로 출력된다. | `omcs_gear.py:128`의 `eq omcs_gr_src 0` 블록에서 `call_script omcs_gw_gear :l0` 뒤 알림 출력만 `:l2 == 0`이면 기존 문구 `qstr_omcs_gr_done0`, 아니면 `qstr_omcs_gr_done`을 내도록 분기하고(새 문구 불필요), `oso_ch_mfree == 1`에서 지휘관 장비 구입 알림에 `-0 디나르`가 없음을 단정하는 회귀 시험을 추가한다. |
| 2 | OSO2 · `OSO2-C02`, `OSO2-D06` | A | 하 | repo/docs/oso/OSO_24_CK_STATS.md:64, repo/tools/wbmerge/port_features.py:50, repo/docs/oso/OSO_11_SAVE_COMPATIBILITY.md:175 | `OSO2-C02`가 병종 슬롯 960~979(`LAST`)를 새로 쓰고 `port_features.SLOT_RESERVED['trp']`를 `940~979`로 넓혔으며 같은 문서 3·4절(`:39`, `:51`)과 `OSO_11_SAVE_COMPATIBILITY.md:175`도 갱신했으나, `OSO_24_CK_STATS.md:64`(6절 세이브 호환)에는 여전히 `기록 슬롯 940~959는 10단계 재배정 후보에서 뺐다`고만 적혀 있어 실제 코드·다른 절과 어긋난다. | `repo/docs/oso/OSO_24_CK_STATS.md:64`의 슬롯 범위를 `940~979`로 고친다. |
| 3 | PCTF2 · `PCTF2-T07` | C | 하 | repo/tools/pctf/trees/README.md:22, repo/tools/pctf/test_tree_cfg.py:27-28 | `test_tree_cfg.py`는 `<모듈 폴더>` 인자를 필수로 받아 인자가 없으면 즉시 종료(`SystemExit`)하도록 바뀌었으나, `trees/README.md:22`에는 여전히 인자 없는 `py -I -X utf8 tools/pctf/test_tree_cfg.py` 명령이 남아 있어 문서대로 실행하면 실패한다. | `repo/tools/pctf/trees/README.md:22`에 `<모듈 폴더>`(예: `<체인 출력의 module>`) 인자를 보탠다. |
| 4 | CMP_MISC · `U17`, `U18`, `V057` | A | 하 | repo/tools/wbmerge/README.md:33, repo/tools/wbmerge/README.md:35, repo/tools/wbmerge/chain.py:8, repo/tools/wbmerge/chain.py:30, repo/tools/wbmerge/runall.sh:4, repo/tools/wbmerge/runall.sh:10 | 24단계(`menu_group.py`) 추가로 `chain.py`와 `runall.sh`가 `base23`(23단계 뒤 모듈)을 생성·사용하고 같은 표 `:55`도 `묶음은 base23`이라 적고 있으나, `tools/wbmerge/README.md:33`(`chain.py` 설명)에는 `base10b`~`base22`(10b~22단계 뒤의 모듈)까지만, `:35`(`runall.sh` 설명)에는 `base14`~`base22`까지만 적혀 `base23`이 빠져 있다. | `repo/tools/wbmerge/README.md:33`에 `base23`(23단계 뒤의 모듈)을, `:35`에 `base14`~`base23`을 반영한다. |
| 5 | CMP_MISC · `V057` | C | 하 | repo/docs/ui/03-layout-spec.md:9, repo/docs/ui/03-layout-spec.md:40, repo/docs/ui/04-interaction-contracts.md:7, repo/docs/ui/04-interaction-contracts.md:23, repo/tools/pctf/pctf_const.py:385, repo/tools/pctf/core_patch.py:323 | `V057`로 S01 메인 화면의 복귀 버튼 문구가 `뒤로`(`s01_camp='뒤로'`)로, 이동 대상이 `menu_pctf_main`(병종 공방 메뉴)으로 바뀌었으나, `03-layout-spec.md:9,40`과 `04-interaction-contracts.md:7,23`은 여전히 현재 이름을 `야영 메뉴로`, `BTN-S01-09` 이동 대상을 `야영 메뉴`로 적어 최종 코드와 어긋난다. | `03-layout-spec.md:9,40`과 `04-interaction-contracts.md:7,23`의 S01 복귀 버튼 이름과 이동 대상을 `뒤로`·`병종 공방 메뉴(menu_pctf_main)`로 갱신한다(2026-12-12 `V057` 반영 주석 포함). |

## 2. 지시와 다르게 한 것의 판정

- fix/FIX_REPORT_1_X.md
  - `X-C04` — `range` 대신 실제 쓰는 지역 변수 목록(`SAVE`·`LOAD`)만 저장·복원: **옳다** (`nfr_logic.py`가 실제로 쓰는 지역 변수만 빠짐없이 보존하며 불필요한 슬롯 쓰기를 줄임).
- fix/FIX_REPORT_DOCS3.md
  - `X-D01` — `docs/omcs/OMCS_04_BASE.md:36`을 `4b단계 병합 결과`로 기재: **옳다** (실제 4b단계 `postfix.py` 병합 결과를 정확히 반영).
- fix/FIX_REPORT_OSO2.md
  - `R2-C11` — 여덟 자리에 공통 도우미 `paid_msg` 사용: **옳다** (지시된 8곳에 대한 동치 리팩터링. 다만 지시서가 빠뜨린 `omcs_gear_do` 누락은 1절 #1에 별도 지적).
  - 다름 1 (`R2-C16`) — `test_omcs_core.py:241` 기존 단정의 `party_slot_eq` 기대값을 `0`으로 변경: **옳다** (사망·은퇴 지휘관 부대의 슬롯 8을 0으로 비우게 바뀐 동작과 일치).
  - 다름 2 (`R2-C17`) — `test_omcs_cmd.py:171`의 `assign_order` 기대값을 `100`으로 변경: **옳다** (`omcs_cmd.py:205-207`의 반환값 변경과 일치).
  - 다름 3 (`R2-WC20`) — `test_oso_orders.py:387`의 중복 문구 단정에서 `'장비 개선'` 제외: **옳다** (탭/버튼에 의도적으로 쓰이는 문구).
  - 다름 4 (`R2-WC33`) — `V035` 병합 전이라 색 상수 대신 리터럴 `0x8A1C00`으로 둠: **옳다** (최종 `repo/`에서는 `V035`로 `NOTE_BAD`로 통합됨).
  - 다름 5 (`OSO2-D03`) — `OSO_DECISIONS.md:137`에 `56행` 대신 `OSO_24 5장`으로 참조: **옳다** (줄 밀림에 안전한 절 참조).
- fix/FIX_REPORT_PCTF2.md
  - `PCTF2-C09` — `recruit_cost == -1`(무료)을 허용하고 `< -1`만 거부: **옳다** (`pctf_const.py:191`, `pctf_scripts.py:946`, `trees/README.md:39`와 일치).
  - `V080` — 미확인 문장(`어느 쪽을 눌러도 같은 병종으로 승급한다`)을 `docs/FEATURES.md:218`에서 제외: **옳다** (지시서의 조건부 지시에 따름).
  - `R2-C22`·`PCTF2-N01-D` — `docs/FEATURES.md:48`의 괄호 설명 둘을 하나로 합침: **옳다** (사실 손실 없음).
  - `PCTF2-C02` — 시험에서 `pop(..., None)` 사용: **옳다**.
  - `PCTF2-C18` — 출력 머리를 `준비 폴더:`로 표기해 `PCTF2-X01`의 `준비한 파일:`과 구분: **옳다**.
  - `PCTF2-U01` — `pctf_const.py` 슬롯 주석의 `숫자 상자`를 `글자 상자`로 함께 정정: **옳다**.
- fix/FIX_REPORT_1_CMP_MISC.md
  - 시험 입력을 지시서의 `build\er2\<단계>` 대신 `FIX_COMMON`의 `build\final2\base\<단계>`로 사용: **옳다**.
  - `MISC-C02` — `ptw_tweaks.py:175` 주석 함께 갱신: **옳다**.
  - `MISC-C01` — 경계 사례 2건(`15000*300%=30000`, `50000*1%=-49500`) 추가(`test_ptw_tweaks.py:502-504`): **옳다**.
- fix/FIX_REPORT_CMP23.md
  - `runall.sh`의 `EXPECT`를 62→63(합침 뒤 OSO2 포함 64)으로 갱신: **옳다** (`repo/tools/wbmerge/runall.sh:6`은 64).
  - `U19-다` — `test_uis.py:375-380`에 생성된 `uis_match` 실행 단정 추가: **옳다**.
  - `U17`·`U18` — `test_menu_group.py:204-209`에 2건(`mid`·`follow`) 추가: **옳다**.
  - `U17` — `test_build_tools.py:53-56`에서 21·24단계 스위치 없음 검사를 한 반복으로 합침: **옳다**.
- fix/FIX_REPORT_V057.md
  - `BLD-D07` — `tools/wbmerge/README.md:33`의 `약 2분` 유지(실측 95초): **옳다**.
  - `BLD-D08` — `HANDOFF.md:15,221`을 `2차 검수 수정 빌드`로 표기: **옳다**.
  - `docs/nfr/NFR_PLAN.md:159`를 고치지 않고 둠: **옳다** (23단계 Task 7의 삽입 자리 서술이라 사실 그대로임).
- fix/FIX_REPORT_V035.md
  - `test_oso.py:501`에서 `self.msgcol[len(self.msgs):] = [...]`로 길이 맞춤 대입: **옳다**.
  - PCTF 메뉴·화면 9곳 색 단정을 `test_core.py` 대신 `test_tree_cfg.py:47-66`에 둠: **옳다**.
  - `test_oso_cheat.py:165` 하드코딩 색을 `O.NOTE_NEWS`로 갱신: **옳다**.

## 3. 최종 코드에서 이행을 확인한 항목

### X (단위 사이 맞물림)
- `X-C01`, `X-C02`: repo/tools/wbmerge/dpl_data.py:58-59, repo/tools/wbmerge/port_features.py:48, repo/tools/wbmerge/dpl_treaty.py:178-193, repo/tools/wbmerge/test_dpl.py:800-813
- `X-T01`: repo/tools/wbmerge/dpl_patch.py:22, repo/tools/wbmerge/dpl_patch.py:62-64, repo/tools/wbmerge/test_dpl.py:1580-1595, repo/tools/wbmerge/test_dpl.py:1648
- `X-C03`: repo/tools/wbmerge/dpl_treaty.py:97-99, repo/tools/wbmerge/dpl_dfes.py:139-146, repo/tools/wbmerge/dpl_dfes.py:173, repo/tools/wbmerge/test_dpl.py:462-475, repo/tools/wbmerge/test_dpl.py:506-514, repo/tools/wbmerge/test_dpl.py:832-838, repo/docs/dpl/README.md:55-60
- `X-C04`, `X-C06`, `X-T02`: repo/tools/wbmerge/nfr_logic.py:157-161, repo/tools/wbmerge/nfr_logic.py:185-220, repo/tools/wbmerge/nfr_logic.py:235-236, repo/tools/wbmerge/nfr_patch.py:38, repo/tools/wbmerge/nfr_patch.py:41-46, repo/tools/wbmerge/test_nfr.py:1403-1447, repo/tools/wbmerge/test_nfr.py:1462
- `X-C05`: repo/tools/wbmerge/sai_patch.py:243, repo/tools/wbmerge/sai_patch.py:279-280, repo/tools/wbmerge/sai_patch.py:540, repo/tools/wbmerge/test_sai.py:432-436, repo/tools/wbmerge/test_sai.py:480-484, repo/tools/wbmerge/test_sai.py:884-888, repo/tools/wbmerge/test_sai.py:916-917, repo/docs/sai/SAI_04_IMPL_START.md:48
- `X-D01`: repo/tools/wbmerge/oso_const.py:248, repo/docs/omcs/OMCS_04_BASE.md:36, repo/HANDOFF.md:222

### OSO2 (기사단 요새·기사단 군사 지휘)
- `OSO2-C01`, `OSO2-T01`: repo/tools/wbmerge/oso_ckstat.py:148-159, repo/tools/wbmerge/test_oso_ckstat.py:116-118, repo/tools/wbmerge/test_oso_ckstat.py:135-145
- `OSO2-C02`, `OSO2-T02`: repo/tools/wbmerge/oso_ckstat.py:24, repo/tools/wbmerge/oso_ckstat.py:148-159, repo/tools/wbmerge/port_features.py:50, repo/tools/wbmerge/test_oso_ckstat.py:96, repo/tools/wbmerge/test_oso_ckstat.py:147-174, repo/docs/oso/OSO_11_SAVE_COMPATIBILITY.md:175, repo/docs/oso/OSO_24_CK_STATS.md:39, repo/docs/oso/OSO_24_CK_STATS.md:51 (`:64` 누락은 1절 #2)
- `OSO2-C03`, `OSO2-T03`: repo/tools/wbmerge/oso_ckstat.py:230-231, repo/tools/wbmerge/oso_patch.py:305-311, repo/tools/wbmerge/test_oso_ckstat.py:348-355, repo/docs/oso/OSO_24_CK_STATS.md:57
- `OSO2-C04`: repo/docs/oso/OSO_24_CK_STATS.md:52
- `OSO2-C05`, `OSO2-T05`: repo/tools/wbmerge/oso_orders.py:244-249, repo/tools/wbmerge/test_oso_orders.py:329-331
- `OSO2-C06`: repo/tools/wbmerge/oso_patch.py:252, repo/tools/wbmerge/test_oso_ckstat.py:188-190
- `OSO2-U03`: repo/tools/wbmerge/oso_patch.py:80, repo/tools/wbmerge/oso_patch.py:94, repo/tools/wbmerge/oso_patch.py:200, repo/tools/wbmerge/oso_layout.json:274, repo/tools/wbmerge/oso_cheat.py:30, repo/tools/wbmerge/oso_cheat.py:52-54, repo/tools/wbmerge/oso_cheat.py:141, repo/tools/wbmerge/oso_cheat.py:175-185, repo/tools/wbmerge/oso_sets.py:68, repo/tools/wbmerge/omcs_ui.py:162-170, repo/tools/wbmerge/test_oso_cheat.py:139-156, repo/tools/wbmerge/test_oso_sets.py:57-63, repo/tools/wbmerge/test_omcs_core.py:276-281, repo/tools/wbmerge/test_oso_eximp.py:179, repo/docs/oso/OSO_11_SAVE_COMPATIBILITY.md:20, repo/docs/oso/OSO_11_SAVE_COMPATIBILITY.md:182, repo/docs/oso/OSO_20_ORDERS_RECHECK.md:68
- `U14`: repo/tools/wbmerge/oso_const.py:165, repo/tools/wbmerge/oso_scripts.py:41, repo/tools/wbmerge/oso_patch.py:323, repo/tools/wbmerge/oso_patch.py:335-339, repo/tools/wbmerge/oso_patch.py:462, repo/tools/wbmerge/oso_patch.py:513, repo/tools/wbmerge/oso_patch.py:522, repo/tools/wbmerge/test_oso.py:849-872
- `U19-나`, `OSO2-T04`: repo/tools/wbmerge/oso_screens.py:12, repo/tools/wbmerge/oso_screens.py:43-48, repo/tools/wbmerge/oso_screens.py:77-78, repo/tools/wbmerge/oso_patch.py:480, repo/tools/wbmerge/oso_ckstat.py:45, repo/tools/wbmerge/oso_ckstat.py:109-112, repo/tools/wbmerge/oso_ckstat.py:274-276, repo/tools/wbmerge/oso_ckstat.py:312-313, repo/tools/wbmerge/oso_orders.py:28, repo/tools/wbmerge/oso_orders.py:607, repo/tools/wbmerge/oso_orders.py:648-649, repo/tools/wbmerge/test_oso.py:1926-1937, repo/tools/wbmerge/test_oso_orders.py:340-351, repo/tools/wbmerge/test_oso_ckstat.py:297
- `OSO2-T06`: repo/tools/wbmerge/oso_eximp.py:19, repo/tools/wbmerge/oso_eximp.py:258-260, repo/tools/wbmerge/oso_eximp.py:370, repo/tools/wbmerge/oso_eximp.py:381, repo/tools/wbmerge/oso_eximp.py:404, repo/tools/wbmerge/test_oso_eximp.py:309-334, repo/HANDOFF.md:142, repo/docs/FEATURES.md:144, repo/docs/FEATURES.md:224
- `OSO2-T07`: repo/tools/wbmerge/test_oso.py:3814-3815
- `OSO2-T08`: repo/tools/wbmerge/test_omcs_order.py:171, repo/tools/wbmerge/test_omcs_order.py:176-180
- `OSO2-X01`, `OSO2-X02`: repo/tools/wbmerge/oso_patch.py:583-599, repo/tools/wbmerge/test_oso_late.py:1-62, repo/tools/wbmerge/test_oso.py:3861-3867, repo/tools/wbmerge/runall.sh:19, repo/tools/wbmerge/README.md:47
- `OSO2-D01`: repo/docs/FEATURES.md:142
- `OSO2-D02`: repo/HANDOFF.md:90, repo/docs/oso/OSO_11_SAVE_COMPATIBILITY.md:20
- `OSO2-D03`: repo/docs/oso/OSO_DECISIONS.md:137, repo/docs/oso/OSO_24_CK_STATS.md:57
- `OSO2-D04`: repo/docs/oso/OSO_DECISIONS.md:129
- `OSO2-D05`: repo/docs/oso/OSO_01_SYSTEM_ARCHITECTURE.md:25, repo/docs/oso/OSO_11_SAVE_COMPATIBILITY.md:149, repo/docs/oso/OSO_14_SETTINGS.md:41
- `OSO2-D06`: repo/docs/oso/OSO_24_CK_STATS.md:42 (`:64` 누락은 1절 #2)
- `R2-C01`: repo/tools/wbmerge/oso_cheat.py:87, repo/tools/wbmerge/oso_screens.py:604, repo/tools/wbmerge/test_oso_cheat.py:80-82, repo/tools/wbmerge/test_oso_cheat.py:131-133
- `R2-C09`: repo/tools/wbmerge/oso_ckstat.py:209, repo/tools/wbmerge/oso_ckstat.py:211, repo/tools/wbmerge/test_oso_ckstat.py:315
- `R2-C10`: repo/tools/wbmerge/oso_screens.py:672-673, repo/tools/wbmerge/oso_const.py:546, repo/tools/wbmerge/test_oso_cheat.py:134-135
- `R2-C11` (지시된 8곳): repo/tools/wbmerge/oso_const.py:539-555, repo/tools/wbmerge/oso_scripts.py:116, repo/tools/wbmerge/oso_scripts.py:220, repo/tools/wbmerge/oso_scripts.py:242, repo/tools/wbmerge/oso_orders.py:213, repo/tools/wbmerge/omcs_ui.py:87-89, repo/tools/wbmerge/omcs_patch.py:125, repo/tools/wbmerge/omcs_army.py:267, repo/tools/wbmerge/omcs_army.py:297, repo/tools/wbmerge/omcs_cmd.py:174, repo/tools/wbmerge/omcs_growth.py:87, repo/tools/wbmerge/test_oso_cheat.py:84-98, repo/tools/wbmerge/test_omcs_army.py:190-194, repo/tools/wbmerge/test_omcs_cmd.py:102-103, repo/tools/wbmerge/test_omcs_growth.py:224-227 (`omcs_gear_do` 누락은 1절 #1)
- `R2-C14`: repo/tools/wbmerge/oso_scripts.py:134-136, repo/tools/wbmerge/oso_cheat.py:104-105, repo/tools/wbmerge/oso_cheat.py:131-132, repo/tools/wbmerge/omcs_ui_cmd.py:199-201, repo/tools/wbmerge/test_oso.py:3557-3565, repo/tools/wbmerge/test_oso_cheat.py:69, repo/tools/wbmerge/test_omcs_cmd.py:297-299, repo/tools/wbmerge/test_omcs_preset.py:88, repo/docs/oso/OSO_06_FINANCE.md:44
- `R2-C16`: repo/tools/wbmerge/omcs_core.py:173-175, repo/tools/wbmerge/test_omcs_core.py:210, repo/tools/wbmerge/test_omcs_core.py:241, repo/tools/wbmerge/test_omcs_army.py:291-295
- `R2-C17`: repo/tools/wbmerge/omcs_army.py:359-362, repo/tools/wbmerge/omcs_cmd.py:205-207, repo/tools/wbmerge/test_omcs_army.py:291-295, repo/tools/wbmerge/test_omcs_cmd.py:171, repo/tools/wbmerge/test_omcs_cmd.py:179-183
- `R2-C18`: repo/tools/wbmerge/omcs_ui_army.py:82-85, repo/tools/wbmerge/omcs_ui_army.py:99-100, repo/tools/wbmerge/test_omcs_army.py:352-355
- `R2-WC14`: repo/tools/wbmerge/oso_orders.py:601, repo/tools/wbmerge/test_oso_orders.py:392
- `R2-WC20`: repo/tools/wbmerge/oso_orders.py:115, repo/tools/wbmerge/oso_orders.py:595, repo/tools/wbmerge/oso_ckstat.py:99, repo/tools/wbmerge/oso_ckstat.py:276, repo/tools/wbmerge/test_oso_orders.py:387-388, repo/tools/wbmerge/test_oso_ckstat.py:291, repo/tools/wbmerge/test_oso_ckstat.py:295
- `R2-WC23`: repo/tools/wbmerge/omcs_ui.py:34, repo/docs/FEATURES.md:28, repo/docs/FEATURES.md:32, repo/docs/FEATURES.md:187, repo/docs/omcs/OMCS_01_DESIGN.md:262, repo/docs/omcs/OMCS_04_BASE.md:26
- `R2-WC24`: repo/tools/wbmerge/omcs_ui_cmd.py:26, repo/tools/wbmerge/test_omcs_cmd.py:251
- `R2-WC32`: repo/tools/wbmerge/oso_ckstat.py:277, repo/tools/wbmerge/oso_ckstat.py:282-284, repo/tools/wbmerge/test_oso_ckstat.py:288, repo/tools/wbmerge/test_oso_ckstat.py:296
- `R2-WC33`: repo/tools/wbmerge/oso_ckstat.py:302, repo/tools/wbmerge/oso_ckstat.py:305, repo/tools/wbmerge/test_oso_ckstat.py:281-284
- `R2-WD30`: repo/tools/wbmerge/oso_ckstat.py:103-104, repo/tools/wbmerge/oso_ckstat.py:287-291, repo/tools/wbmerge/test_oso_ckstat.py:266, repo/tools/wbmerge/test_oso_ckstat.py:276
- `R2-WD37`: repo/tools/wbmerge/oso_ckstat.py:280, repo/tools/wbmerge/test_oso_ckstat.py:285-288
- `V082` (OSO2): repo/tools/wbmerge/oso_const.py:359, repo/tools/wbmerge/oso_const.py:598, repo/tools/wbmerge/test_oso.py:1709, repo/tools/wbmerge/test_oso.py:2591-2592
- `V035` (OSO/OMCS): repo/tools/wbmerge/oso_ui.py:17, repo/tools/wbmerge/oso_ckstat.py:298, repo/tools/wbmerge/oso_ckstat.py:302, repo/tools/wbmerge/oso_cheat.py:87, repo/tools/wbmerge/oso_cheat.py:104-105, repo/tools/wbmerge/oso_cheat.py:131-132, repo/tools/wbmerge/oso_screens.py:481, repo/tools/wbmerge/test_oso.py:501, repo/tools/wbmerge/test_oso.py:587-630, repo/tools/wbmerge/test_oso.py:3909, repo/tools/wbmerge/test_omcs_army.py:298-311, repo/tools/wbmerge/test_omcs_army.py:397, repo/tools/wbmerge/test_oso_cheat.py:165

### PCTF2 (병종 공방)
- `V078`: repo/tools/pctf/pctf_const.py:81-84, repo/tools/pctf/pctf_scripts.py:1503, repo/tools/pctf/test_core.py:2802-2806
- `PCTF2-T01`: repo/tools/pctf/test_tree_cfg.py:139-148, repo/tools/pctf/test_core.py:2741
- `PCTF2-N01`: repo/tools/pctf/pctf_scripts.py:1544, repo/tools/pctf/test_core.py:2807-2811
- `PCTF2-C05`: repo/tools/pctf/pctf_screens.py:333-340, repo/tools/pctf/test_core.py:2812-2817
- `PCTF2-T04`: repo/tools/pctf/test_core.py:2818-2822
- `PCTF2-C01`: repo/tools/pctf/pctf_scripts.py:1588-1601, repo/tools/pctf/test_core.py:2668-2675, repo/tools/pctf/test_core.py:2691-2696
- `PCTF2-T02`: repo/tools/pctf/test_core.py:2841-2851
- `PCTF2-C02`: repo/tools/pctf/pctf_scripts.py:1368, repo/tools/pctf/pctf_scripts.py:1406-1416, repo/tools/pctf/test_core.py:2268-2284
- `PCTF2-C03` (`V079`): repo/tools/pctf/pctf_const.py:236, repo/tools/pctf/pctf_scripts.py:1366-1394, repo/tools/pctf/pctf_screens.py:1936, repo/tools/pctf/pctf_screens.py:2051-2080, repo/tools/pctf/test_core.py:2166-2176, repo/tools/pctf/test_core.py:3648-3651, repo/docs/ui/08-implementation-tracking.md:57
- `PCTF2-T03`: repo/tools/pctf/core_patch.py:37-61, repo/tools/pctf/core_patch.py:294, repo/tools/pctf/core_patch.py:300, repo/tools/pctf/test_core.py:90, repo/tools/pctf/test_core.py:279-280, repo/tools/pctf/test_core.py:560, repo/tools/pctf/test_core.py:2288-2332
- `PCTF2-C04`: repo/tools/pctf/pctf_const.py:476, repo/tools/pctf/pctf_screens.py:472-479, repo/tools/pctf/core_patch.py:56-61, repo/tools/pctf/test_core.py:2304-2332
- `PCTF2-T07`: repo/tools/pctf/tree_cfg.py:14, repo/tools/pctf/tree_cfg.py:31, repo/tools/pctf/tree_cfg.py:48-49, repo/tools/pctf/tree_cfg.py:645-658, repo/tools/pctf/test_tree_cfg.py:29-30, repo/tools/pctf/test_tree_cfg.py:260, repo/tools/pctf/trees/README.md:26 (`:22` 누락은 1절 #3)
- `PCTF2-C06`: repo/tools/pctf/tree_cfg.py:212, repo/tools/pctf/tree_cfg.py:239, repo/tools/pctf/tree_cfg.py:262, repo/tools/pctf/test_tree_cfg.py:68-82
- `PCTF2-C08`: repo/tools/pctf/tree_cfg.py:177-191, repo/tools/pctf/tree_cfg.py:215-224, repo/tools/pctf/tree_cfg.py:248-259, repo/tools/pctf/tree_cfg.py:278-336, repo/tools/pctf/tree_cfg.py:348, repo/tools/pctf/test_tree_cfg.py:151-185
- `PCTF2-C09`: repo/tools/pctf/tree_cfg.py:183-191, repo/tools/pctf/tree_cfg.py:208, repo/tools/pctf/tree_cfg.py:247-259, repo/tools/pctf/tree_cfg.py:308-332, repo/tools/pctf/tree_cfg.py:403-408, repo/tools/pctf/test_tree_cfg.py:187-208
- `PCTF2-C07`: repo/tools/pctf/tree_cfg.py:468-486, repo/tools/pctf/tree_cfg.py:699, repo/tools/pctf/test_tree_cfg.py:228-233
- `PCTF2-T05`: repo/tools/pctf/tree_cfg.py:645, repo/tools/pctf/tree_cfg.py:658, repo/tools/pctf/test_tree_cfg.py:416-474
- `PCTF2-C17`: repo/tools/pctf/tree_cfg.py:621-623, repo/tools/pctf/test_tree_cfg.py:475-480
- `PCTF2-C10`: repo/tools/pctf/tree_cfg.py:686-705, repo/tools/pctf/test_tree_cfg.py:482-500
- `PCTF2-C16`: repo/tools/pctf/tree_cfg.py:745-760, repo/tools/pctf/test_tree_cfg.py:502-512
- `PCTF2-C11`: repo/tools/pctf/tree_cfg.py:13, repo/tools/pctf/tree_cfg.py:646-654, repo/tools/pctf/tree_cfg.py:679-680, repo/tools/pctf/tree_cfg.py:708-720, repo/tools/pctf/tree_cfg.py:736-739, repo/tools/pctf/test_tree_cfg.py:514-538
- `PCTF2-C18`: repo/tools/pctf/tree_cfg.py:733-743, repo/tools/pctf/test_tree_cfg.py:540-547
- `PCTF2-X01`: repo/tools/pctf/tree_cfg.py:721-732, repo/tools/pctf/test_tree_cfg.py:549-556
- `PCTF2-D04`: repo/tools/pctf/tree_cfg.py:13, repo/tools/pctf/tree_cfg.py:16, repo/tools/pctf/tree_cfg.py:671-678, repo/tools/pctf/test_tree_cfg.py:558-570
- `PCTF2-C12`: repo/tools/pctf/tree_audit.py:74, repo/tools/pctf/tree_audit.py:155-157, repo/tools/pctf/test_tree_cfg.py:331-341
- `PCTF2-C13`: repo/tools/pctf/trees/build_phoenix12.py:318-329, repo/tools/pctf/trees/build_phoenix12.py:335, repo/tools/pctf/test_tree_cfg.py:343-349
- `PCTF2-C14`: repo/tools/pctf/trees/build_phoenix12.py:460, repo/tools/pctf/test_tree_cfg.py:351-355
- `PCTF2-C15`: repo/tools/pctf/trees/build_orders.py:312-332, repo/tools/pctf/trees/build_orders.py:337, repo/tools/pctf/trees/build_orders.py:355, repo/tools/pctf/trees/build_orders.py:376, repo/tools/pctf/test_tree_cfg.py:357-386
- `PCTF2-T06`: repo/tools/pctf/trees/build_phoenix12.py:500-503, repo/tools/pctf/test_tree_cfg.py:388-398
- `PCTF2-U01` (`V077`): repo/tools/pctf/pctf_const.py:327, repo/tools/pctf/pctf_screens.py:44-51, repo/tools/pctf/pctf_screens.py:200-219, repo/tools/pctf/pctf_screens.py:323-328, repo/tools/pctf/core_patch.py:76, repo/tools/pctf/test_core.py:85, repo/tools/pctf/test_core.py:383-389, repo/tools/pctf/test_core.py:2719-2737, repo/tools/pctf/test_core.py:2829-2833, repo/tools/pctf/test_core.py:3367-3383
- `O30` (`R2-WC46`): repo/tools/pctf/pctf_ui.py:34, repo/tools/pctf/test_core.py:3385-3431
- `R2-WC02`: repo/tools/pctf/pctf_const.py:241, repo/tools/pctf/pctf_const.py:668, repo/tools/pctf/pctf_ui.py:19-38, repo/tools/pctf/test_core.py:561, repo/tools/pctf/test_core.py:1895-1917, repo/tools/pctf/test_core.py:2358-2403
- `R2-WC05`: repo/tools/pctf/pctf_const.py:313, repo/tools/pctf/pctf_screens.py:2014, repo/tools/pctf/test_core.py:3500, repo/tools/pctf/test_core.py:3512-3517
- `V086`: repo/tools/pctf/pctf_const.py:163, repo/tools/pctf/pctf_const.py:465, repo/tools/pctf/tree_cfg.py:39, repo/tools/pctf/trees/README.md:59, repo/tools/pctf/test_core.py:3534, repo/tools/pctf/test_tree_cfg.py:400-413
- `R2-WC24-P`: repo/tools/pctf/pctf_const.py:174, repo/tools/pctf/pctf_const.py:465-466, repo/tools/pctf/pctf_const.py:543, repo/tools/pctf/test_core.py:3479-3494, repo/tools/pctf/test_core.py:3535-3537
- `V082` (PCTF): repo/tools/pctf/pctf_const.py:283, repo/tools/pctf/pctf_const.py:454-455, repo/tools/pctf/pctf_const.py:556-557, repo/tools/pctf/pctf_const.py:612-613
- `V035` (PCTF): repo/tools/pctf/pctf_const.py:239, repo/tools/pctf/pctf_ui.py:29, repo/tools/pctf/pctf_scripts.py:542, repo/tools/pctf/pctf_scripts.py:549, repo/tools/pctf/pctf_screens.py:125, repo/tools/pctf/core_patch.py:424-434, repo/tools/pctf/test_core.py:562, repo/tools/pctf/test_core.py:2335-2355, repo/tools/pctf/test_tree_cfg.py:47-66
- `PCTF2-D03`: repo/HANDOFF.md:165, repo/docs/TROUBLESHOOTING.md:176, repo/docs/ui/08-implementation-tracking.md:49
- `PCTF2-D05`: repo/tools/pctf/trees/README.md:58
- `V080`·`R2-C27`: repo/docs/FEATURES.md:218
- `R2-C22`·`PCTF2-N01-D`: repo/docs/FEATURES.md:48, repo/docs/TROUBLESHOOTING.md:205
- `PCTF2-N02-D`: repo/HANDOFF.md:222, repo/docs/pctf-unsupported-features-plan.md:29

### CMP_MISC (야영·도시 메뉴, Pendor Tweaks, 상점, 보석 주머니) · `V057`
- `CMP-C01`: repo/tools/wbmerge/camp_menu.py:15-16, repo/tools/wbmerge/camp_menu.py:101, repo/tools/wbmerge/camp_menu.py:114, repo/tools/wbmerge/test_camp_menu.py:174-184
- `CMP-T01`: repo/tools/wbmerge/test_camp_menu.py:207-218
- `CMP-T02`: repo/tools/wbmerge/test_camp_menu.py:173-191
- `MISC-X01`: repo/tools/wbmerge/port_features.py:765-766, repo/tools/wbmerge/port_features.py:839-868, repo/tools/wbmerge/port_features.py:917-919, repo/tools/wbmerge/test_port_features.py:290-298
- `MISC-T01`: repo/tools/wbmerge/test_port_features.py:261-277, repo/tools/wbmerge/test_port_features.py:290-298, repo/HANDOFF.md:54
- `MISC-C02`: repo/tools/wbmerge/tweaks.json:48, repo/tools/wbmerge/ptw_tweaks.py:175, repo/docs/pendor-tweaks-design.md:532
- `MISC-T03`: repo/tools/wbmerge/test_ptw_tweaks.py:460-466, repo/tools/wbmerge/test_ptw_tweaks.py:509-520, repo/tools/wbmerge/test_ptw_tweaks.py:854-870
- `MISC-C01`: repo/tools/wbmerge/ptw_tweaks.py:67-68, repo/tools/wbmerge/ptw_tweaks.py:189-191, repo/tools/wbmerge/test_ptw_tweaks.py:425, repo/tools/wbmerge/test_ptw_tweaks.py:478-480, repo/tools/wbmerge/test_ptw_tweaks.py:498-504, repo/docs/pendor-tweaks-design.md:538
- `MISC-C03`: repo/tools/wbmerge/ptw_tweaks.py:69, repo/tools/wbmerge/ptw_tweaks.py:165-167, repo/tools/wbmerge/test_ptw_tweaks.py:505-508, repo/docs/pendor-tweaks-design.md:537
- `MISC-T02`: repo/tools/wbmerge/test_ptw_tweaks.py:452-458, repo/tools/wbmerge/test_ptw_tweaks.py:483-488
- `MISC-U01`: repo/tools/wbmerge/test_ptw_tweaks.py:718-719
- `MISC-C05`, `MISC-T04`: repo/tools/wbmerge/uis_patch.py:262, repo/tools/wbmerge/uis_patch.py:303-306, repo/tools/wbmerge/test_uis.py:317-340
- `V057`: repo/tools/pctf/core_patch.py:323, repo/tools/pctf/pctf_screens.py:370, repo/tools/pctf/pctf_screens.py:480, repo/tools/pctf/pctf_const.py:385, repo/tools/pctf/test_core.py:1577-1580, repo/tools/pctf/test_core.py:2311-2327, repo/tools/pctf/test_core.py:3501, repo/tools/pctf/test_core.py:3569, repo/tools/wbmerge/camp_menu.py:10-11, repo/tools/wbmerge/camp_menu.py:36, repo/tools/wbmerge/camp_menu.py:120-131, repo/tools/wbmerge/camp_menu.py:142, repo/tools/wbmerge/test_camp_menu.py:100-103, repo/tools/wbmerge/test_camp_menu.py:139-154, repo/tools/wbmerge/test_camp_menu.py:192-201, repo/docs/TROUBLESHOOTING.md:209, repo/HANDOFF.md:95, repo/tools/wbmerge/README.md:52 (문서 미갱신은 1절 #5)
- `V097`: repo/tools/wbmerge/ptw_tweaks.py:18, repo/tools/wbmerge/ptw_tweaks.py:393, repo/tools/wbmerge/ptw_tweaks.py:670, repo/tools/wbmerge/test_ptw_tweaks.py:667, repo/tools/wbmerge/test_ptw_tweaks.py:736, repo/tools/wbmerge/test_ptw_tweaks.py:748-749, repo/docs/pendor-tweaks-design.md:500
- `U15`: repo/tools/wbmerge/pf_settings.py:1, repo/tools/wbmerge/pf_settings.py:6, repo/tools/wbmerge/pf_settings.py:143-145, repo/tools/wbmerge/test_port_features.py:234-237, repo/tools/wbmerge/test_port_features.py:256, repo/tools/wbmerge/ptw_tweaks.py:52, repo/tools/wbmerge/test_ptw_tweaks.py:752, repo/tools/wbmerge/test_ptw_tweaks.py:767, repo/tools/wbmerge/oso_const.py:238, repo/tools/wbmerge/oso_patch.py:497, repo/tools/wbmerge/sai_patch.py:46, repo/tools/wbmerge/test_sai.py:1039, repo/HANDOFF.md:26, repo/docs/FEATURES.md:22, repo/docs/TROUBLESHOOTING.md:366, repo/docs/oso/OSO_10_UI_UX.md:127, repo/docs/pendor-tweaks-design.md:62, repo/docs/pendor-tweaks-design.md:502, repo/tools/wbmerge/README.md:27
- `U19-다`: repo/tools/wbmerge/uis_patch.py:56, repo/tools/wbmerge/uis_patch.py:167-176, repo/tools/wbmerge/uis_patch.py:198, repo/tools/wbmerge/uis_patch.py:307-311, repo/tools/wbmerge/test_uis.py:340-350, repo/tools/wbmerge/test_uis.py:375-380, repo/tools/wbmerge/test_uis.py:572
- `R2-WC18`: repo/tools/wbmerge/uis_patch.py:557-563, repo/tools/wbmerge/test_uis.py:526-555, repo/docs/uis-design.md:330
- `U17`, `U18`: repo/tools/wbmerge/menu_group.py:1-142, repo/tools/wbmerge/test_menu_group.py:1-239, repo/tools/build_complete.ps1:25, repo/tools/build_complete.ps1:322-323, repo/tools/wbmerge/chain.py:1-30, repo/tools/wbmerge/runall.sh:4-21, repo/tools/wbmerge/test_build_tools.py:53-56, repo/tools/wbmerge/test_build_tools.py:110-121, repo/tools/wbmerge/test_build_tools.py:165-169, repo/tools/wbmerge/test_build_tools.py:193-200, repo/HANDOFF.md:30-44, repo/HANDOFF.md:80-81, repo/HANDOFF.md:95-98, repo/docs/FEATURES.md:13, repo/docs/FEATURES.md:26-35, repo/docs/FEATURES.md:124, repo/docs/FEATURES.md:228, repo/docs/FEATURES.md:272, repo/docs/FEATURES.md:309, repo/docs/TROUBLESHOOTING.md:14, repo/docs/qualis-stack-design.md:113, repo/docs/qualis-stack-design.md:209, repo/docs/dpl/README.md:71, repo/docs/nfr/NFR_01_DESIGN.md:82, repo/docs/nfr/README.md:65, repo/docs/nfr/NFR_02_PROGRESS.md:37, repo/docs/nfr/NFR_03_COMPLETE.md:37, repo/tools/wbmerge/README.md:52, repo/tools/wbmerge/README.md:55, repo/games/mount-blade-warband.md:203 (`README.md:33,35` 누락은 1절 #4)
- `CMP-D01`: repo/docs/FEATURES.md:124, repo/docs/qualis-stack-design.md:113, repo/docs/qualis-stack-design.md:209, repo/docs/uis-design.md:284, repo/docs/uis-design.md:357, repo/docs/uis-design.md:363, repo/docs/uis-design.md:431, repo/docs/dpl/README.md:68, repo/tools/pctf/trees/README.md:32, repo/tools/wbmerge/uis_patch.py:16
- `MISC-D01`: repo/docs/uis-design.md:304-308, repo/docs/uis-design.md:433, repo/docs/FEATURES.md:105, repo/HANDOFF.md:28
- `MISC-C04`: repo/games/mount-blade-warband.md:150, repo/docs/uis-design.md:433

## 4. 확인하지 못한 것

- **생성된 모듈 txt·원본 모듈·`build\...` 산출물·게임 캡처**: 작업 폴더에 없어 실제 생성된 txt의 레코드 수·바이트 일치·`validate.py` 출력·인게임 글자 렌더링/줄바꿈/스크롤/아이콘·실제 세이브 호환 동작은 직접 확인하지 못했다(합친 체인의 전체 시험 종료 코드만 tests/summary.txt로 64건 0종료를 확인).
- **`diff/V035.diff` 부재(0바이트)**: `V035` 변경 내용은 fix/FIX_REPORT_V035.md와 최종 `repo/` 파일 대조로만 확인했다.
- **PCTF 트리 JSON 19개의 중간 대량 diff**: diff/PCTF2.diff의 코드·시험·문서 구간(1~2,185행, 23,608~25,207행)을 전수 확인했고, 중간 구간(`phoenix12.json`·`orders/*.json`의 `"화기": 0` 일괄 추가)은 생성기(`build_phoenix12.py`·`build_orders.py`)와 `test_tree_cfg.py` 검증으로 확인했다.
- **`features.json` 전체의 `mno_pf_faction_relations` 원본 조건·결과**: repo/tools/wbmerge/features.json은 1~250행(`inventory_sort`·`party_sort` 등)만 직접 읽었고, `mno_pf_faction_relations`의 원본 메뉴 코드는 `menu_group.py`·`test_menu_group.py` 로직으로만 확인했다.

## 5. 검토 범위

- **공통 지시서·자료**: fix/FIX_COMMON.md, work/RULES2.md, tests/summary.txt, repo/tools/wbmerge/third_party/wreck/header_operations.py (1~250행, 3350~3800행 — `break_loop`, `str_to_num`, `str_is_integer` 포함)
- **단위 지시서(전부)**: fix/unit/X.md, fix/unit/OSO2.md, fix/unit/PCTF2.md, fix/unit/CMP_MISC.md
- **작업자 보고서(전부)**: fix/FIX_REPORT_1_X.md, fix/FIX_REPORT_DOCS3.md, fix/FIX_REPORT_OSO2.md, fix/FIX_REPORT_PCTF2.md, fix/FIX_REPORT_1_CMP_MISC.md, fix/FIX_REPORT_CMP23.md, fix/FIX_REPORT_V057.md, fix/FIX_REPORT_V035.md
- **diff**: diff/X.diff(전문), diff/OSO2.diff(전문), diff/CMP_MISC.diff(전문), diff/V057.diff(전문), diff/V035.diff(0바이트), diff/PCTF2.diff(1~2,185행·23,608~25,207행; 중간은 트리 JSON 19개의 `"화기": 0` 일괄 추가)
- **최종 `repo/` 코드·시험**:
  - X: `dpl_data.py`, `dpl_treaty.py`, `dpl_dfes.py`, `dpl_patch.py`, `test_dpl.py`, `nfr_logic.py`, `nfr_patch.py`, `nfr_ui.py`, `test_nfr.py`, `sai_patch.py`, `test_sai.py`
  - OSO2: `oso_const.py`, `oso_ui.py`, `oso_scripts.py`, `oso_screens.py`, `oso_patch.py`, `oso_ckstat.py`, `oso_orders.py`, `oso_cheat.py`, `oso_sets.py`, `oso_eximp.py`, `oso_preset.py`, `oso_layout.json`, `omcs_core.py`, `omcs_cmd.py`, `omcs_army.py`, `omcs_growth.py`, `omcs_gear.py`, `omcs_patch.py`, `omcs_ui.py`, `omcs_ui_cmd.py`, `omcs_ui_army.py`, `test_oso.py`, `test_oso_ckstat.py`, `test_oso_orders.py`, `test_oso_cheat.py`, `test_oso_sets.py`, `test_oso_eximp.py`, `test_oso_late.py`, `test_omcs_core.py`, `test_omcs_cmd.py`, `test_omcs_army.py`, `test_omcs_growth.py`, `test_omcs_order.py`, `test_omcs_preset.py`
  - PCTF2: `pctf_const.py`, `pctf_ui.py`, `pctf_scripts.py`, `pctf_screens.py`, `core_patch.py`, `proto_patch.py`, `tree_cfg.py`, `tree_audit.py`, `trees/build_phoenix12.py`, `trees/build_orders.py`, `test_core.py`, `test_tree_cfg.py`
  - CMP_MISC·빌드: `camp_menu.py`, `test_camp_menu.py`, `menu_group.py`, `test_menu_group.py`, `port_features.py`, `pf_settings.py`, `features.json`(1~250행), `test_port_features.py`, `ptw_tweaks.py`, `tweaks.json`, `test_ptw_tweaks.py`, `uis_patch.py`, `test_uis.py`, `qualis_stack.py`, `chain.py`, `runall.sh`, `build_complete.ps1`, `test_build_tools.py`
- **최종 `repo/` 문서**: `HANDOFF.md`, `docs/FEATURES.md`, `docs/TROUBLESHOOTING.md`, `tools/wbmerge/README.md`, `tools/pctf/trees/README.md`, `games/mount-blade-warband.md`, `docs/dpl/README.md`, `docs/sai/SAI_04_IMPL_START.md`, `docs/oso/OSO_01_SYSTEM_ARCHITECTURE.md`, `docs/oso/OSO_06_FINANCE.md`, `docs/oso/OSO_10_UI_UX.md`, `docs/oso/OSO_11_SAVE_COMPATIBILITY.md`, `docs/oso/OSO_14_SETTINGS.md`, `docs/oso/OSO_20_ORDERS_RECHECK.md`, `docs/oso/OSO_24_CK_STATS.md`, `docs/oso/OSO_DECISIONS.md`, `docs/omcs/OMCS_01_DESIGN.md`, `docs/omcs/OMCS_04_BASE.md`, `docs/ui/03-layout-spec.md`, `docs/ui/04-interaction-contracts.md`, `docs/ui/08-implementation-tracking.md`, `docs/pctf-unsupported-features-plan.md`, `docs/pendor-tweaks-design.md`, `docs/uis-design.md`, `docs/qualis-stack-design.md`, `docs/nfr/README.md`, `docs/nfr/NFR_01_DESIGN.md`, `docs/nfr/NFR_PLAN.md`, `docs/nfr/NFR_02_PROGRESS.md`, `docs/nfr/NFR_03_COMPLETE.md`
