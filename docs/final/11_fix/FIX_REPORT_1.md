# 수정 보고서 1 — 코드 결함

Dec 04, 2026 · @claude

수정 지시서 `FIX_ORDER_1.md`의 44건을 브랜치 `fix/final-audit-1`에서 수행한 결과다. 기준점은 Warband 1.174 + WSE2 x64 + PoP 3.9.5 Complete, 기준 빌드 `build\ps3`, 기준일 2026-12-04. 결과는 수정 43건, 일부 `NEEDS_CONTEXT` 1건(PF-C07), 고치지 않음 0건이고, 수정 뒤 빌드 `build\fin1`에서 전체 시험 54건과 묶음 밖 시험 1건이 모두 통과했다. 게임 안 확인은 하지 않았다(지시 범위 밖).

## 1. 항목별 결과

줄 번호는 그 절을 커밋한 시점의 것이다. "전/후" 열은 재현 시험이 고치기 전에 실패하고 고친 뒤 통과하는 것을 실제로 돌려 확인했는지다. 주석·문구·빌드 스크립트처럼 생성 결과나 판독으로 보는 항목은 "판독"으로 적었다.

### 1-1. PCTF (커밋 `85cfd90`)

| ID | 결과 | 바꾼 파일과 줄 | 넣은 시험 | 전/후 |
| --- | --- | --- | --- | --- |
| PCTF-C01 | 수정 | `tools/pctf/pctf_scripts.py:1146`(`pctf_p_load`, 장비 적용 뒤 `pctf_cls_apply`) | `test_core.py` `audit_tests`(533~590) | 확인 |
| PCTF-C02 | 수정 | `pctf_scripts.py:1218-1219`(`pctf_reset` 끝에서 Pool 전부) | 같은 함수 | 확인 |
| PCTF-C03 | 수정 | `pctf_scripts.py:343-345`(`pctf_initialize` 끝) | 같은 함수 | 확인 |
| PCTF-C04 | 수정 | `tools/pctf/core_patch.py:422` | `test_core.py` `build_tests`(2263~2273, 메뉴 문구 전체 금지 기호 검사) | 확인 |
| PCTF-C05 | 수정 | `tools/pctf/pctf_const.py:292`(두 줄로 나눔) | `audit_tests`의 문구 검사, 기존 문구 폭 시험 | 확인 |
| PCTF-C06 | 수정 | `tools/pctf/pctf_screens.py:195·200·205·210`, `test_core.py:2462·2495` | `link_tests`의 입력 최대 검사 | 확인 |
| PCTF-C07 | 수정 | `tools/pctf/tree_cfg.py:262-264` | `test_tree_cfg.py:85-96`(음수, 상한 초과) | 확인 |

- PCTF-C03: `pctf_initialize`는 새 게임뿐 아니라 로드 훅과 `menu_pctf_main` 머리에서도 불린다. 넣은 루프는 `reg0`을 건드리지 않는다(로드 훅이 뒤의 `pctf_validate` 결과를 읽는다).

### 1-2. pandol 고유 기능 이식 (커밋 `d2c63dc`)

| ID | 결과 | 바꾼 파일과 줄 | 넣은 시험 | 전/후 |
| --- | --- | --- | --- | --- |
| PF-C01 | 수정 | `tools/wbmerge/port_features.py:136-155`(근거 주석, `QSTR_SIG`, `qstr_compiled`), `177-178`, `230-236`, `239-240`, `831-832` | `test_port_features.py` `audit_tests`(368~484) | 확인(전 실패 19건 가운데) |
| PF-C02 | 수정 | `port_features.py:157-171`(`GLYPH_FIX`, `fix_glyphs`), `775-782` | 같은 함수(이식 줄 전부 `font_ok`) | 확인 |
| PF-C03 | 수정 | `features.json:760-763`(훅 `dialog_guard`), `pf_hooks.py:12·323-331` | 같은 함수 | 확인 |
| PF-C04 | 수정 | `features.json:1614-1616`(`range_lists`), `port_features.py:429-457·460` | 같은 함수(강화 대상 집합 비교) | 확인 |
| PF-C07 | 수정(일부 `NEEDS_CONTEXT`) | `features.json:120-122`(auto_sell의 `subst` 삭제, `range_lists` 추가) | 같은 함수 | 확인 |
| PF-C12 | 수정 | `pf_hooks.py:486` | 같은 함수 | 확인 |
| PF-C13 | 수정 | `pf_settings.py:54·89` | 같은 함수 | 확인 |

- PF-C01 조사 결과: 밀림은 pandol 원본 파일에 실제로 있다. 컴파일 파일이 적은 빠른 문자열 번호가 3555번부터 `quick_strings.txt` 줄 번호보다 1 크고 3554번은 어디서도 참조되지 않는다(근거 5가지는 `port_features.py:136-146` 주석). 이식기가 pandol 이름표를 컴파일 번호 순서로 고쳐 읽게 했다(서명이 다른 모듈은 건드리지 않는다). 결과로 생성 `quick_strings.txt`의 7개 레코드가 같은 번호에서 이름과 내용만 바뀐다(2-2절).
- PF-C07 `NEEDS_CONTEXT` 부분: 범위 경고 2건 가운데 `script auto_sell_all`은 목록 비교로 바꿔 없앴다. `dlg dlga_member_talk:member_toggle_weapons`의 1건은 부정(`!is_between`) 범위라 같은 방식으로 바꾸면 뜻이 달라져 남겼다. weapon_sets의 `subst`는 그 기능만 따로 이식할 때 쓰여 지우지 않았다(지운 것은 auto_sell의 것뿐). 남은 범위 경고는 이 1건과 지시서 밖의 `script lance_broke` 4건이다.
- PF-C04: Complete에 없어 목록에서 뺀 아이템은 `itm_Demon_food` 하나다.
- PF-C02: 실제로 치환된 줄은 3줄이다(2-3절).
- 고치지 않고 알리는 것: pandol 번역 csv의 `qstr_popg_soldier_add`는 자리표시자가 txt(`{reg0} {s1}`)와 반대(`{s1}명의 {reg0}`)이고, `qstr_popg_player_add_skill_24`(강인함 상승)는 `pf_blood_inc`가 `{reg2}`를 채우는지 확인하지 않았다. 지시서 밖이라 그대로 두었다.

### 1-3. Pendor Tweaks (커밋 `4ac649c`)

| ID | 결과 | 바꾼 파일과 줄 | 넣은 시험 | 전/후 |
| --- | --- | --- | --- | --- |
| PTW-C01 | 수정 | `tools/wbmerge/ptw_tweaks.py:18·52-58·491-494·512-520·538-546` | `test_ptw_tweaks.py` `audit`(191~344, 20000·-5000 입력) | 확인(전 실패 51건 가운데) |
| PTW-C02 | 수정 | `tweaks.json:9`(훅 2개), `ptw_tweaks.py:388·454`(훅 번호 기록) | 같은 함수(200%, 소지금 100, 지원병 5명) | 확인 |
| PTW-C03 | 수정 | `tweaks.json:9`(훅 2개: 메뉴 머리, `pf_village_recruit_volunteers_recruit_new`) | 같은 함수(1%) | 확인 |
| PTW-C04 | 수정 | `ptw_tweaks.py:120-122·127-128·131` | 같은 함수 | 확인 |
| PTW-C08 | 수정 | `ptw_tweaks.py:284·295` | 같은 함수(문구 검사) | 확인 |
| PTW-C09 | 수정 | `ptw_tweaks.py:162-163` | 같은 함수(거부되는 정의) | 확인 |

- PTW-C01: 글자 상자가 된 설정은 31개다. 높이 배율은 지시서대로 900을 썼는데 OSO 코드(`oso_screens.py`)의 수치 상자는 1000이다. 위치는 숫자 상자보다 y + 1. 화면 모양은 게임에서 보지 않았다.
- PTW-C02: 차감도 `인원 x 보정 단가`가 된다. PTW-C03의 둘째 훅은 pandol 스크립트가 이식된 빌드에서만 걸린다.
- `label()`의 '(미연결)' 꼬리표(`ptw_tweaks.py:242`)는 지시서에 없어 그대로다.

### 1-4. 전체 아이템 상점, 후기 고정 수정, 보석 주머니 (커밋 `c93c64a`)

| ID | 결과 | 바꾼 파일과 줄 | 넣은 시험 | 전/후 |
| --- | --- | --- | --- | --- |
| UIS-C01 | 수정 | `uis_patch.py:333-335`(캠프에서 열 때), `457`(`close`) | `test_uis.py:475·478·549-550` | 확인(전 실패 2건) |
| QGP-C01 | 수정 | `oso_patch.py:505-506`(`qgp_give` 호출) | `test_oso_orders.py:133-141`(인벤토리 가득), `test_oso.py:503-504`(해석기의 `qgp_give`) | 확인(전 실패 1건) |
| QGP-C03 | 수정 | `qualis_stack.py:53-54`(`SYNC_MENUS`에 `menu_stronghold`) | `test_qualis_stack.py:306-307` | 확인 |
| LFX-C02 | 수정 | `latefix.py:90·107-112` | 새 파일 `test_latefix.py` | 확인(전 실패 6건) |
| LFX-C01 | 수정(주석) | `latefix.py:123-124·132` | 없음 | 판독 |

- QGP-C01: `qgp_give`는 획득 알림을 띄운다. QGP-C03 뒤 요새 메뉴 머리 순서는 `oso_op_close` → `qgp_sync` → 원본 머리 → OSO 꼬리다.
- LFX-C02: 번호가 다르면 FIX-4에서 멈춘다(FIX-3은 그 전에 적용된 상태로 남지만 빌드가 멈춘다).

### 1-5. OSO 본편 (커밋 `88635d0`)

| ID | 결과 | 바꾼 파일과 줄 | 넣은 시험 | 전/후 |
| --- | --- | --- | --- | --- |
| OSO-C01 | 수정 | `oso_scripts.py:801·803` | `test_oso_preset.py:142-150` | 확인 |
| OSO-C02 | 수정 | `oso_scripts.py:416-430` | `test_oso.py:2102-2105` | 확인 |
| OSO-C04 | 수정(주석) | `oso_patch.py:19`, `oso_const.py:144`, `oso_screens.py:69·326·500`, `oso_build_probe.py:5` | 없음 | 판독 |

### 1-6. OSO 확장 (커밋 `7cce7ce`)

| ID | 결과 | 바꾼 파일과 줄 | 넣은 시험 | 전/후 |
| --- | --- | --- | --- | --- |
| OSX-C01 (= OMCS-C01) | 수정 | `omcs_army.py:195-196` | `test_omcs_army.py:183-189` | 확인 |
| OSX-C06 | 수정 | `oso_sets.py:131-132·149-153·163-167` | `test_oso_sets.py:103-113` | 확인 |
| OSX-C08 | 수정 | `oso_eximp.py:278-280` | `test_oso_eximp.py:183-187` | 확인 |
| OSX-C11 | 수정 | `oso_pick.py:134-136` | `test_oso_pick.py:119-124` | 확인 |

- OSX-C06: 이름 검사는 `새 이름으로 저장`을 누를 때와 확인 패널에서 저장할 때 두 곳에 있다.
- OSX-C08: "거부"는 아이템과 같은 처리(그 줄을 건너뛰고 `이 빌드에 없는 항목` 수에 넣음)로 구현했다. 파일 전체를 거부하지는 않는다.
- OSX-C11과 OMCS-C04: 기존 시험 가운데 탭을 바꾼 뒤에도 선택이 남는다고 본 줄은 다시 고르도록 고쳤다(`test_oso_pick.py`, `test_omcs_order.py`).

### 1-7. OMCS (커밋 `5f44a12`)

| ID | 결과 | 바꾼 파일과 줄 | 넣은 시험 | 전/후 |
| --- | --- | --- | --- | --- |
| OMCS-C04 | 수정 | `omcs_ui_order.py:108-109` | `test_omcs_order.py:216-220` | 확인(전 실패 2건) |
| OMCS-C02 | 수정(조사 뒤 결함으로 판정) | `omcs_army.py:343-345` | `test_omcs_group.py:145-153` | 확인(전 실패 2건) |

- OMCS-C02 판정: 재현됐다. 그룹 임무 중 유지비를 못 낸 군대는 정산 뒤 칸 36과 37이 같은 값으로 남아, 유지비를 낸 뒤에도 끝없는 그룹 임무를 다시 받지 못했다. 문서(`OMCS_13_GROUPS.md:35`, `OMCS_07_ARMIES.md:30`, `OMCS_06_NEXT.md` K9)의 동작과 달라 결함으로 보고, 해산 명령이 아닐 때 `omcs_order_clear` 앞에서 칸 35를 0으로 돌리게 했다.

### 1-8. DFES (커밋 `406a5a4`)

| ID | 결과 | 바꾼 파일과 줄 | 넣은 시험 | 전/후 |
| --- | --- | --- | --- | --- |
| DFES-C02 | 수정 | `dfes_raid.py:30-32`(`can`에서 `dfes_cell`) | `test_dfes.py:801·826-828` | 확인(전 실패 4건 가운데) |
| DFES-C01 | 수정 | `dfes_state.py:5-8`(`TEMPLATE_FAC`), `65-67` | `test_dfes.py:417-435` | 확인 |
| DFES-C05 | 수정 | `dfes_state.py:144-145`(`dfes_keep`) | `test_dfes.py:1073-1083` | 확인 |

- DFES-C02: 판정은 이미 있는 `dfes_cell`(모든 성·도시 감옥과 본대 포로)을 썼다. `dfes_dismiss`는 그 갈래 끝에 DFES-C01의 세력 되돌림만 더했다.
- DFES-C01: 영웅 부대 틀 19개 가운데 틀 세력이 다른 것은 `pt_barclay_rufio` 하나다(시험이 입력 `party_templates.txt`와 대조한다).
- DFES-C05: 그 나라의 거점 가운데 주인이 생긴 것만 0으로 돌린다. 주인 없는 채로 세력만 바뀌는 경우는 지시서에 없어 그대로다.

### 1-9. 빌드 체인 (커밋 `cb512a1`)

| ID | 결과 | 바꾼 파일과 줄 | 확인 |
| --- | --- | --- | --- |
| BLD-C01 | 수정 | `tools/build_complete.ps1:165-166` | 판독: `build\ps3\08_icons`의 `Resource`(ic_od.brf, ic_ui.brf), `Textures`(ic_od.dds, ic_ui.dds) 4개가 모두 복사 목록에 있다 |
| BLD-C03 | 수정 | `chain.py:20-22`(`16b_oso_meshes`) | `build\fin1\module\module.ini:526`에 `load_mod_resource = oso_ui`, `build\fin1\16b_oso_meshes\Resource\oso_ui.brf`(설치본 파일과 바이트 동일) |
| BLD-C04 | 수정 | `test_oso.py:3·35`, `test_oso_orders.py:3·28`, `test_oso_eximp.py:3·26`, `test_omcs.py:19`, `test_omcs_core.py:13`, `test_dfes.py:13`, `test_ui_icons.py:2·12`, OSO 확장 시험 5개의 3줄 | 인자 없이 14건 통과(oso, orders, eximp, sets, cheat, gmq, pick, preset, omcs, omcs_core, omcs_preset, dfes(`NOMUT=1`), ui_icons, latefix) |
| BLD-C05 | 수정(주석) | `chain.py:1-9` | 판독 |
| BLD-C06 | 수정 | `chain.py:47-58`(`drop_links`), `71-74`, `86-91` | 판독. fin1 빌드 뒤 `module` 아래에 연결 폴더가 남지 않았다 |
| BLD-C07 | 수정(주석) | `ui_icons.py:1-6·23`, `build_complete.ps1:6·161·178` | 판독 |
| BLD-C08 | 수정 | `runall.sh` 전체 | `runall.sh` 54건 통과 |

- BLD-C04: `test_ui_icons.py`의 화면 수 59는 `build\ps3\module`과 맞아 그대로다. 목록에 없는 `test_uis.py`, `test_qualis_stack.py`, `test_ptw_tweaks.py`, `test_port_features.py`의 기본 입력(옛 폴더)은 그대로 두었다.
- BLD-C06: 자원 존재 검사 같은 것은 지시서에 없어 넣지 않았다.
- BLD-C08에서 정한 것:
  - 인자 없이 돌던 5건 가운데 `test_uis.py`(`<출력>/11_tweaks`), `test_qualis_stack.py`(`<출력>/base14`), `test_ptw_tweaks.py`(`<출력>/10_features`)는 `$2`를 받는다. `tools/pctf/test_core.py`(입력 없이 해석기만)와 `test_tree_cfg.py`(설치본을 읽기만)는 그대로다.
  - `test_qualis_stack.py`의 입력으로 쓰려고 체인이 14단계 뒤 상태 `base14`를 남기게 했다. `base16`은 16b단계 뒤에 남긴다(txt는 16단계 뒤와 같다).
  - `test_dfes.py`는 한 번에 약 16분이 걸려 `PART=4,0`~`4,3` 네 조각으로 넣었다. 지시서 목록에 없는 새 시험 `test_latefix.py`도 넣었다.
  - 끝에 건수와 실패 수를 찍고 실패가 있으면 종료 코드 1을 낸다.

## 2. 빌드

### 2-1. 명령

```
py -I -X utf8 tools\wbmerge\chain.py "E:\Toybox's\MBB Toybox\build\fin1" --compare "E:\Toybox's\MBB Toybox\build\ps3\module"
```

76초, 종료 코드 0, `다른 txt 6`. 다시 만든 적이 없어 마지막 빌드 폴더는 `build\fin1`이다. 작업 중에 만든 임시 폴더 `build\fin0`(수정 전 소스의 체인, `build\ps3\module`과 txt 차이 0)와 `build\fin0_s4`(4절 뒤 체인, 5~8절 시험 입력)가 남아 있다. 지우지 않았다.

### 2-2. `build\ps3\module`과 달라진 txt

여섯 파일 모두 줄 수가 같다. 나머지 txt는 바이트가 같다(`variables.txt` 포함).

| 파일 | 달라진 줄 | 달라진 레코드와 까닭 |
| --- | --- | --- |
| `conversation.txt` | 2 | `dlga_member_talk:member_toggle_weapons`(PF-C03 조건 추가), `dlga_lord_talk:npc_Hazeldine3_1_Y`(PF-C04 범위 4개를 이름 목록으로) |
| `menus.txt` | 4 | `menu_camp_action`(UIS-C01 결과 문구 지움), `menu_recruit_volunteers`(PTW-C03), `menu_stronghold`(QGP-C03), `menu_pctf_reset_confirm`(PCTF-C04 문구) |
| `presentations.txt` | 9 | `prsnt_pctf_workshop`(PCTF-C06), `prsnt_ptw_settings` 2줄(PTW-C01), `prsnt_uis_main` 2줄(UIS-C01), `prsnt_oso_sets` 2줄(OSX-C06), `prsnt_oso_pick`(OSX-C11), `prsnt_omcs_target`(OMCS-C04) |
| `quick_strings.txt` | 11 | `qstr_pctf_ws_confirm_reset`(PCTF-C05), `qstr_pf_note`(PF-C13), `qstr_ptw_note`·`qstr_ptw_info_3`(PTW-C08), pandol 이식 문자열 7개(PF-C01, 아래) |
| `scripts.txt` | 16 | `village_recruit_volunteers_recruit`(PTW-C02), `pf_village_recruit_volunteers_recruit_new`(PTW-C03), `ptw_tick`(PTW-C04), `pctf_reset`·`pctf_initialize`·`pctf_p_load`(PCTF-C02·C03·C01), `pf_auto_sell_all`(PF-C07), `oso_build_cancel`(QGP-C01), `oso_settle`(OSO-C02), `oso_op_home`(OSO-C01), `oso_ei_import`(OSX-C08), `omcs_plan`(OSX-C01), `omcs_settle`(OMCS-C02), `dfes_dismiss`(DFES-C01), `dfes_keep`(DFES-C05), `dfes_appear_one`(DFES-C02) |
| `simple_triggers.txt` | 1 | 이식 트리거 간격 표기 `24` → `24.000000`(PF-C12) |

PF-C01로 같은 번호에서 이름과 내용이 바뀐 빠른 문자열 7개(파일 줄 번호 0부터):

| 줄 | 앞(밀린 이름) | 뒤(문맥에 맞는 이름) |
| --- | --- | --- |
| 3904 | `qstr_popg_give_chicken` | `qstr_popg_player_add_skill_24` |
| 3929 | `qstr_popg_player_add_strength` | `qstr_popg_npc_add` |
| 3930 | `qstr_popg_A_dying_knight_1` | `qstr_popg_soldier_add` |
| 3931 | `qstr_Gregory` | `qstr_barclay_culture_unlock` |
| 3943 | `qstr_Wendeere2` | `qstr_mercenary_broadcast2_{s1}_{s2}` |
| 3944 | `qstr_mercenary_broadcast2_{s1}_{s2}` | `qstr_mercenary_broadcast_{s1}_{s2}` |
| 3945 | `qstr_popg_npc_leave_player_party` | `qstr_popg_npc_leave_c` |

### 2-3. txt 밖에서 달라진 것

- `languages\en`·`ko`의 `quick_strings.csv` 7줄(위 7개의 키와 번역), `dialogs.csv` 2줄(PF-C02 글꼴 치환: `dlga_lord_talk:npc_lin4_2`의 `【】` → `[]`, `dlga_lord_talk:npc_Hazeldine4_1_6_10_1Y_1Y_2_1`의 긴 줄표 → `-`). 줄 수는 같다. 설치 파일 목록을 만들 때 이 csv 4개도 들어가야 한다.
- `module.ini`: `load_mod_resource = oso_ui` 한 줄이 생겼다(BLD-C03). 체인 출력의 자원 줄 순서는 설치본과 다르다(설치용 아님).

### 2-4. 새 레코드

없다. 스크립트, 메뉴, 화면, 빠른 문자열, 트리거, 전역 변수, 병종의 수와 순서가 `build\ps3\module`과 같고 `*_layout.json`은 바뀌지 않았다. 생성기 쪽에는 훅 종류 `dialog_guard`와 기능 옵션 `range_lists`가 새로 생겼다(`pf_hooks.py`, `port_features.py`, `features.json`).

## 3. 시험

### 3-1. `runall.sh`

`bash tools/wbmerge/runall.sh build/fin1/logs build/fin1` → 시험 54건, 실패 0건(요약 `build\fin1\logs\summary.txt`, 약 16분).

| 묶음 | 건수 | 내용 |
| --- | --- | --- |
| 1차 | 16 | oso, omcs 10종(omcs, core, army, order, ai, gear, siege, lord, cmd, final), uis, qst, ptw, pctf, tree |
| 2차 | 14 | oso_sets, cheat, gmq, pick, orders, eximp, preset, omcs_preset, ui_icons, latefix, dfes0~3 |
| 3차 | 12 | group0~11(`MUT_STEP=12,i`) |
| 4차 | 12 | growth0~11(`MUT_STEP=12,i`) |

`test_dfes.py`의 변이 표본 133개 가운데 못 잡은 것은 4개다(`dfes_hero_party` 13, `dfes_found` 337, `dfes_villages` 32, `dfes_marshal` 48). 이번에 바꾼 스크립트의 것은 아니고, 변이 결과는 종료 코드에 들어가지 않는다.

### 3-2. 묶음 밖 시험

- `py -I -X utf8 tools/wbmerge/test_port_features.py "E:\Toybox's\MBB Toybox\build\fin1\09_pctf"` → 통과(318초). 남은 범위 경고는 `script lance_broke` 4건과 `dlg dlga_member_talk:member_toggle_weapons` 1건이다.
- 지시서 0절의 나머지 묶음 밖 시험 10종은 BLD-C08로 `runall.sh`에 들어갔다(위 2차 묶음).

## 4. 커밋 목록

`git -C "E:/Toybox's/MBB Toybox" log --oneline docs/final-audit..fix/final-audit-1` (이 보고서 커밋은 그 위에 하나 더 있다):

```
cb512a1 fix: 빌드 체인 최종 검수 결함 7건(아이콘 자원 복사, 체인의 메시 단계, 시험 기본 입력, 연결 폴더 정리, 시험 묶음)
406a5a4 fix: DFES 최종 검수 결함 3건(감옥에 든 영웅 출현 제외, 루피오 부대 세력 되돌림, 주인 생긴 거점의 빈 시간 초기화)
5f44a12 fix: OMCS 최종 검수 결함 2건(목표 탭 전환 선택 비움, 유지비 미납으로 끊긴 그룹 임무 재개)
7cce7ce fix: OSO 확장 최종 검수 결함 4건(비용 면제 보충의 0 나눗셈, 빈 자리 덮어쓰기, 가져오기 병종 범위, 거점 탭 전환)
88635d0 fix: OSO 본편 최종 검수 결함 3건(보충 복귀 프리셋 모집, 운영비 0 정산, 옛 주석)
c93c64a fix: 상점, 후기 고정 수정, 보석 주머니 최종 검수 결함 5건(결과 문구 슬롯, 공사 취소 환불, 요새 메뉴 정리, 표식 번호 검사)
4ac649c fix: Pendor Tweaks 최종 검수 결함 6건(글자 상자, 모집 단가, 숙련 포인트 판정, 안내 문구, 정의 검사)
d2c63dc fix: pandol 기능 이식 최종 검수 결함 7건(빠른 문자열 번호 밀림, 번역 글꼴, 무기 세트 대화 토글, 범위 목록 비교)
85cfd90 fix: PCTF 최종 검수 결함 7건(병과 적용, 확인 문구, 숫자 상자 상한, 명세 범위 검사)
```

## 5. 하지 못한 것과 까닭

| 항목 | 까닭 |
| --- | --- |
| PF-C07의 `dlga_member_talk:member_toggle_weapons` 범위 경고 1건(`NEEDS_CONTEXT`) | 부정 범위라 이름 목록 비교로 바꾸면 조건의 뜻이 달라진다. 어떤 집합을 기준으로 삼을지 명세가 필요하다 |
| 게임 안 확인 전부 | 지시서가 게임 실행과 설치를 금지했다. 특히 PTW-C01의 글자 상자 모양(높이 배율 900), PCTF-C05의 두 줄 확인 문구, UIS-C01, OSX-C06·C11, OMCS-C04 화면은 해석기 시험만 거쳤다 |
| 전체 빌드(`build_complete.ps1`) 실행 | 지시서가 요구하지 않았다. BLD-C01·C07은 판독으로만 확인했다 |
| BLD-C04의 "fin1로 승격 뒤 기본 입력 다시 바꾸기" | 지시서가 검수 세션 몫으로 적었다. 지금 기본 입력은 `build/ps3`다 |

## 출처

- 지시서: `docs/final/11_fix/FIX_ORDER_1.md`
- 근거: `docs/final/<단위>/2_WORK.md` 3-2절의 같은 ID 행
- 빌드와 시험 기록: `build\fin1`, `build\fin1\logs\summary.txt`
