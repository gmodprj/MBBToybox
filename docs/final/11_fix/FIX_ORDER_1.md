# 수정 지시서 1 — 코드 결함

Dec 04, 2026 · @claude

최종 검수에서 `확정`으로 판정한 코드 결함 44건을 고치는 지시서다. 기준점은 Warband 1.174 + WSE2 x64 + PoP 3.9.5 Complete, 기준 빌드 `build\ps3`, 기준일 2026-12-04. 근거(`파일:줄`, 연산 번호)는 각 단위의 `docs/final/<단위>/2_WORK.md` 3-2절에 있다.

## 0. 범위와 규칙

- 이 지시서(FIX_ORDER_1)의 항목만 수행한다. 끝나면 보고하고 정지한다. 다른 지시서나 문서 정리로 넘어가지 않는다.
- 명세에 없는 코드를 추측·즉흥 구현하지 않는다. 명세가 부족하거나 근거와 코드가 다르면 그 항목을 멈추고 `NEEDS_CONTEXT`로 보고한다(다른 항목은 계속한다).
- 모든 git·파일 명령은 절대경로 또는 `git -C "E:/Toybox's/MBB Toybox"`를 쓴다. `cd` 뒤 상대경로로 명령하지 않는다.
- 브랜치: `docs/final-audit`에서 `fix/final-audit-1`을 만들어 작업한다. `develop`·`main`·`docs/final-audit`에 커밋하거나 병합하지 않는다. 푸시하지 않는다(원격 없음).
- `git add`는 자신이 바꾼 파일만 경로를 적어서 한다. `git add -A`·`git add .`·`git commit -a`·`git stash`·`git clean`·`git reset --hard`·`git checkout -- .`를 쓰지 않는다. 같은 작업 폴더에서 검수 세션이 `docs/final/` 아래에 문서를 쓰고 있으므로 그 파일들은 건드리지 않는다. 작업을 마치면 브랜치를 `fix/final-audit-1`에 둔 채로 끝낸다(다른 브랜치로 바꾸지 않는다).
- 커밋은 단위(1~9절)마다 하나. 메시지 끝에 `Co-Authored-By: Claude Fable 5.2 <noreply@anthropic.com>`.
- 고치는 파일은 `tools/` 아래 생성기·시험·빌드 스크립트와 `docs/final/11_fix/FIX_REPORT_1.md`뿐이다. 다른 문서(`HANDOFF.md`, `docs/` 기존 문서)는 고치지 않는다(문서 정정은 지시서 2).
- 건드리지 않는 것: 게임 폴더(`E:\SteamLibrary\...`), 세이브·WSE 문서 폴더, `backup\`, `download\`, 다른 저장소(`E:\Toybox's\MB2B Toybox`), `build\ps3`(기준 빌드, 읽기만). 게임을 실행하지 않는다. 설치하지 않는다.
- `build\full_iso*`에는 junction이 있다. `build\` 안의 폴더를 재귀 삭제하지 않는다.
- 세이브 호환: 기존 레코드(병종·스크립트·메뉴·전역 변수·트리거·빠른 문자열·화면)의 순서와 번호를 바꾸지 않는다. 문구는 지우지 말고 내용만 바꾸거나 쓰지 않게 둔다. 새 레코드가 꼭 필요하면 목록 끝에만 붙이고 `*_layout.json`을 갱신한 뒤 보고서에 적는다. 이 지시서의 항목은 새 전역 변수 없이 고칠 수 있다고 본다. 필요해지면 그 항목은 `NEEDS_CONTEXT`.
- 화면 문구는 한글 2,350자 + ASCII만 쓴다(가운뎃점, 말줄임표 문자, 둥근 따옴표, 화살표 금지). 버튼은 게임 버튼만 쓴다.
- 결함마다 먼저 재현 시험(고치기 전에 실패하는 시험)을 해당 `test_*.py`에 넣고, 고친 뒤 통과를 확인한다. 생성 결과만으로 볼 수 있는 것(문구, 주석, 빌드 스크립트)은 생성 결과 검사로 대신한다.
- 수정 뒤 빌드: `py -I -X utf8 tools\wbmerge\chain.py "E:\Toybox's\MBB Toybox\build\fin1" --compare "E:\Toybox's\MBB Toybox\build\ps3\module"`(출력 폴더는 Windows 절대 경로, 없는 폴더여야 한다. 체인은 게임 모듈 폴더의 `module.ini`·`languages`·`Data`·`Resource`를 읽기만 한다). 다시 만들 때는 `fin2`, `fin3`처럼 새 이름을 쓰고 앞 폴더를 지우지 않는다. 전체 시험은 `bash tools/wbmerge/runall.sh build/fin1/logs build/fin1`(마지막 빌드 폴더 이름으로). 묶음 밖 시험(`test_oso_sets`·`test_oso_cheat`·`test_oso_gmq`·`test_oso_pick`·`test_oso_orders`·`test_oso_eximp`·`test_oso_preset`·`test_omcs_preset`·`test_dfes`·`test_ui_icons`·`test_port_features`)도 `build\fin1` 입력으로 돌린다. 시험이 도는 동안 소스를 고치지 않는다.
- 체인이 만든 `module.ini`는 설치용이 아니다(알려진 차이). 설치 파일 목록을 만들 때 넣지 않는다.

## 1. PCTF (`tools/pctf/`)

| ID | 고칠 것 | 통과 조건 |
| --- | --- | --- |
| PCTF-C01 | `pctf_scripts.py`의 프리셋 불러오기(`pctf_p_load`, 1111~1174줄)에서 유형(`F_TYPE`)과 장비를 쓴 뒤 그 Pool 병종에 `pctf_cls_apply`를 부른다(장비 적용 `pctf_apply_equipment` 바로 뒤) | 유형이 다른 프리셋을 불러온 뒤 병종의 병과가 기대 병과와 같고, `pctf_leaf_off`(`cls_record`)를 돌려도 `CLS_BASE`에 기록이 생기지 않는다 |
| PCTF-C02 | 전체 초기화(`pctf_reset`, 37~69줄·1209~1213줄)가 필드를 0으로 만든 뒤 Pool 전부에 `pctf_cls_apply`를 부른다 | 유형만 바꿨던 병종이 초기화 뒤 기본 병과로 돌아가고 `cls_record`가 기록하지 않는다 |
| PCTF-C03 | 새 게임 초기화(`pctf_initialize`, 270~344줄) 끝에서 Pool 전부에 `pctf_cls_apply`를 부른다 | 초기화 직후 `cls_record`를 돌려도 `CLS_BASE`가 전부 0이다 |
| PCTF-C04 | `core_patch.py:422`의 `menu_pctf_reset_confirm` 문구를 `PCTF 데이터에 오류가 있습니다.^모든 트리와 병종 이름, 장비 편집을 지우고 처음 상태로 되돌립니다.^되돌릴 수 없습니다.`로 바꾼다(가운뎃점 제거, 되돌리지 않는 '능력치' 삭제) | 생성 `menus.txt`의 그 메뉴에 가운뎃점이 없다. 메뉴 문구 전체에 금지 기호 검사 시험을 넣는다 |
| PCTF-C05 | `pctf_const.py:292`의 `이 병종 초기화` 확인 문구를 실제 동작(이름, 유형, 장비, 승급 비용, 주급, 목표 레벨, 승급 경험치, 직접 고른 병과)에 맞춘다. 길어 화면에서 접히면 두 줄로 나눈다(같은 화면의 다른 확인 문구 형식을 따른다) | 문구가 동작과 맞고 기존 문구 폭 시험을 통과한다 |
| PCTF-C06 | `pctf_screens.py:199·204·209`의 숫자 상자 상한을 레벨·능력치와 같은 규칙(`최대 + 1`)으로 맞춘다. `test_core.py:2392·2425`도 맞춘다 | 승급 비용·주급·승급 경험치의 입력 최대가 `UW_MAX_COST`·`UW_MAX_WAGE`·`UXP_MAX`와 같다 |
| PCTF-C07 | `tree_cfg.py:258-262`에서 표에 있는 상한(`lim`)으로 `upgrade_cost`·`wage`·`level`·`upgrade_xp`를 검사해 범위(0 이상, 상한 이하) 밖이면 다른 명세 오류와 같은 방식으로 실패시킨다 | `test_tree_cfg.py`에 음수와 상한 초과 명세가 거부되는 시험 |

## 2. pandol 고유 기능 이식 (`tools/wbmerge/port_features.py`·`pf_hooks.py`·`pf_settings.py`·`features.json`)

| ID | 고칠 것 | 통과 조건 |
| --- | --- | --- |
| PF-C01 | 먼저 조사: pandol 원본 모듈의 `quick_strings.txt`와 원본 컴파일 파일의 참조 번호를 대조해 번호 밀림이 원본 파일에 실제로 있는지, 어디서 시작하는지 확정한다(검수자 근거는 `02_pf/2_WORK.md` PF-C01). 밀림이 확정되면 이식기가 pandol 빠른 문자열 참조를 옮길 때 밀린 구간을 바른 이름으로 대응시키는 보정표를 넣는다(근거를 주석으로). 원본에서 밀림을 확정할 수 없으면 고치지 말고 `NEEDS_CONTEXT` | 설치본에서 `qstr_popg_player_add_strength`가 대화 24곳, `qstr_popg_A_dying_knight_1`이 대화 61곳에서 참조되던 것이 문맥에 맞는 문자열로 바뀐다. 보고서에 밀린 문자열 7개의 전후 대응표를 적는다 |
| PF-C02 | `port_translations`(666~705줄)가 붙이는 pandol 번역 줄에 글꼴 검사(`font_ok`)를 적용한다. 통과하지 못하는 글자는 치환표(가운뎃점 → `, `, 긴 줄표 → `-`, `【】` → `[]` 등)로 바꾸고, 치환표에 없는 글자가 남으면 빌드를 실패시킨다 | 생성 `languages\en`·`ko`의 `dialogs.csv`·`quick_strings.csv`에서 이식 줄 전부가 `font_ok`를 통과한다(시험 추가) |
| PF-C03 | 무기 2세트의 동료 대화 선택지 `dlga_member_talk:member_toggle_weapons` 조건 맨 앞에 `pf_on_weapon_sets`가 켜져 있을 때만이라는 조건을 넣는다(`features.json` weapon_sets의 훅으로) | 생성 `conversation.txt`의 그 대화 조건이 `pf_on_weapon_sets`를 참조한다 |
| PF-C04 | 장비 강화 대화(`dlga_lord_talk:npc_Hazeldine3_1_Y`)의 아이템 범위 4개(로그 `range_warnings`)를 pandol에서 그 범위에 들던 아이템 이름 목록 비교로 바꾼다. 동료 범위에 이미 쓰는 목록 비교 방식을 따른다. Complete에 없는 아이템은 뺀다. 그 방식으로 표현할 수 없으면 `NEEDS_CONTEXT` | 범위 경고 4건이 사라지고, 강화 대상 집합이 pandol과 같다(없는 아이템 제외)는 시험 |
| PF-C07 | 자동 판매(`pf_auto_sell_all`)의 동료 범위가 빈 범위가 되는 것을 PF-C04와 같은 목록 비교로 바꾸고, 쓰이지 않는 `subst`(auto_sell·weapon_sets)는 지운다 | 범위 경고 2건(11→0)이 사라진다 |
| PF-C12 | `pf_hooks.py:476`이 간격을 다른 줄과 같은 형식(`24.000000`)으로 쓴다 | 생성 `simple_triggers.txt`의 추가 줄 형식이 같다 |
| PF-C13 | `pf_settings.py:53-55·90`의 안내 문구에서 "(미연결)" 설명을 뺀다(문구 레코드는 남기고 내용만) | 설정 화면 안내에 "(미연결)"이 없다 |

## 3. Pendor Tweaks (`tools/wbmerge/ptw_tweaks.py`·`tweaks.json`)

| ID | 고칠 것 | 통과 조건 |
| --- | --- | --- |
| PTW-C01 | 최댓값이 9999를 넘거나 최솟값이 -999보다 작은 설정은 숫자 상자 대신 글자 상자로 만든다. 방식은 OSO 수치 설정의 `num`(`oso_screens.py`, `docs/oso/OSO_10_UI_UX.md` 2절 '숫자 입력')과 같다: 너비 100, 높이 배율 900, 이벤트에서 `str_is_integer`로 거르고 `str_to_num`으로 읽어 범위로 자른 뒤 상자 글자를 다시 쓴다. 숫자가 아니면 이전 값으로 되돌린다. 나머지 설정은 숫자 상자 그대로 | 생성 화면에서 해당 설정이 글자 상자이고, 20000·-5000을 넣는 시험이 값을 그대로 저장한다 |
| PTW-C02 | `village_recruit_volunteers_recruit`(고정 20디나르 경로)가 인원을 정할 때 보정 전 20이 아니라 메뉴 머리와 같은 보정된 단가로 나눈다 | 200%, 소지금 100, 지원병 5명에서 메뉴가 보여 주는 인원·비용과 실제 모집 인원·차감이 같다 |
| PTW-C03 | 모집 단가를 제수로 쓰는 두 곳(메뉴 `menu_recruit_volunteers` 머리, `pf_village_recruit_volunteers_recruit_new`)에서 나누기 전에 단가를 1 이상으로 올린다 | 1%에서 0으로 나누지 않는다(시험) |
| PTW-C04 | `TICK_OPS`의 숙련 포인트 판정(118~120줄)에, 이번 추적에서 레벨이 오른 것을 감지한 시간에도 숙련도를 보정하지 않고 기준만 새로 잡는 조건을 더한다 | 레벨업으로 받은 포인트를 같은 시간에 쓴 경우 배분으로 오른 숙련도에 배율이 곱해지지 않는다(시험) |
| PTW-C08 | 안내 문구(271·282줄): '(미연결)' 설명을 뺀다. PTW-C01로 음수를 직접 칠 수 있게 되므로 음수 입력 안내는 넣지 않는다. 셋째 지적은 `03_ptw/2_WORK.md` PTW-C08대로 고친다 | 문구 검사 |
| PTW-C09 | `load_catalog`(149~150·298~299줄)가 기본값이 0이 아닌 `val`·`add` 설정의 범위에 0이 들어 있으면 거부한다 | 그런 정의를 넣은 시험이 실패로 끝난다 |

## 4. 전체 아이템 상점·후기 고정 수정·보석 주머니 (`uis_patch.py`·`latefix.py`·`qualis_stack.py`·`oso_patch.py`)

| ID | 고칠 것 | 통과 조건 |
| --- | --- | --- |
| UIS-C01 | 상점을 닫을 때(`close`)와 캠프에서 평소대로 열 때 결과 문구 슬롯(216)을 지운다 | 구매 뒤 닫고 다시 열면 결과 문구가 없다 |
| QGP-C01 | `oso_patch.py:505`의 지부 공사 취소 환불을 인벤토리(`troop_add_item`)가 아니라 보석 주머니로 직접 돌려준다(`qualis_stack.py`가 주머니 개수를 올리는 방식 그대로. 그런 스크립트가 없으면 `NEEDS_CONTEXT`) | 인벤토리가 가득 찬 상태에서 공사를 시작하고 취소해도 보석 총수(`qgp_count`)가 시작 전과 같다 |
| QGP-C03 | 요새 메뉴(`menu_stronghold`) 머리에 보석 정리(`qgp_sync`) 호출을 넣는다(다른 17곳과 같은 자리 규칙) | 생성 메뉴 머리에 호출이 있다 |
| LFX-C02 | `latefix.py`의 FIX-4가 붙이는 표식의 번호가 기존 세이브와 같은 값(1774)인지 검사하고 다르면 멈춘다 | 변수 하나를 앞에 더 넣은 입력에서 빌드가 멈춘다(시험) |
| LFX-C01 | 코드는 그대로 두고 116·122~123줄에 "옮겨 간 자리가 기준선 범위 안에 들면 방금 옮긴 값이 지워진다. 지금은 목적지가 범위 밖" 주석을 단다 | 주석 |

## 5. OSO 본편 (`oso_scripts.py`·`oso_patch.py`·`oso_const.py`·`oso_screens.py`)

| ID | 고칠 것 | 통과 조건 |
| --- | --- | --- |
| OSO-C01 | `oso_scripts.py:800`의 보충 복귀 재편성 갈래가 `oso_op_pick` 뒤에 자동 출동 갈래와 같은 순서로 프리셋 모집(`oso_ps_opfill`)을 부른다 | 프리셋 순찰대가 보충 복귀 뒤 주둔군 몫 + 모집 몫으로 다시 나간다(`test_oso_preset.py`) |
| OSO-C02 | 정산(`oso_scripts.py:417~429`)에서 운영비 합이 0이어도 순찰대 상태 전환 루프는 돈다 | 운영비 0에서 운영비 복귀(6) 상태가 바로 풀린다 |
| OSO-C04 | 옛 주석 6곳을 지금 구조에 맞게 고친다(`05_oso_core/2_WORK.md` OSO-C04의 목록) | 주석 |

## 6. OSO 확장 (`omcs_army.py`·`oso_sets.py`·`oso_eximp.py`·`oso_pick.py`)

| ID | 고칠 것 | 통과 조건 |
| --- | --- | --- |
| OSX-C01 (= OMCS-C01) | `omcs_army.py:195`의 `store_div :l32 :l23 :l33`을 1명 값(`:l33`)이 0보다 클 때만 하게 한다. 0이면 예산으로 줄이지 않는다(필요 인원 그대로) | 치트 `비용, 유지비 면제`를 켠 채 보충 계획을 돌려도 0으로 나누지 않고 모자란 인원이 전부 계획에 잡힌다 |
| OSX-C06 | `oso_sets.py:131-133·147-151`: 빈 자리를 고르면 `덮어쓰기`를 보이지 않고, 이름 칸이 비어 있으면 저장하지 않고 알림을 띄운다 | 시험 |
| OSX-C08 | `oso_eximp.py:286-287`의 가져오기가 주둔군 병종 번호를 아이템(261줄)처럼 범위 검사한다 | 범위 밖 번호가 든 파일이 거부된다 |
| OSX-C11 | `oso_pick.py:129-130`: 탭을 바꾸면 고른 거점을 비운다(카드와 `정하기`도 사라짐) | 시험 |

## 7. OMCS (`omcs_ui_order.py`·`omcs_army.py`·`omcs_core.py`·`omcs_group.py`)

| ID | 고칠 것 | 통과 조건 |
| --- | --- | --- |
| OMCS-C04 | `omcs_ui_order.py:108-109`: 종류·소유 탭을 바꾸면 선택(`omcs_od_sel`)도 비운다 | 시험 |
| OMCS-C02 | 조사만 먼저: 그룹 임무 중인 군대가 주간 정산에서 유지비를 못 내는 경우를 재현하는 시험을 쓴다. 칸 36·37이 어긋나 다음 임무가 잘못 처리되면 `omcs_order_clear` 앞에서 칸 35를 먼저 정리하도록 고친다. 의도된 동작이면 고치지 않고 근거를 보고서에 적는다 | 재현 시험과 판정 |

## 8. DFES (`dfes_state.py`·`dfes_raid.py`·`dfes_hooks.py`)

| ID | 고칠 것 | 통과 조건 |
| --- | --- | --- |
| DFES-C02 | 플레이어의 성·도시 감옥이나 플레이어 부대에 포로로 있는 중립 영웅은 지도 출현 판정(`dfes_raid.py:29-30`의 `can`)에서 빠지게 한다. 재중립화(`dfes_dismiss`)의 기존 처리는 건드리지 않는다. 판정 방법이 코드에서 분명하지 않으면 `NEEDS_CONTEXT` | 감옥에 든 영웅이 출현 대상에 뽑히지 않는다(시험) |
| DFES-C01 | 재중립화 때 루피오 부대의 세력을 틀의 세력(`fac_outlaws`)으로 되돌린다 | 시험 |
| DFES-C05 | 거점 슬롯 792(주인 없이 지난 시간)를 주인이 생기면 0으로 돌린다 | 시험 |

## 9. 빌드 체인 (`tools/build_complete.ps1`·`chain.py`·`runall.sh`·`ui_icons.py`·시험 기본 입력)

| ID | 고칠 것 | 통과 조건 |
| --- | --- | --- |
| BLD-C01 | `build_complete.ps1:162-165`의 8b단계 복사 목록에 `ui_icons.py`가 만드는 자원 전부(`ic_od.brf`·`ic_od.dds` 포함, 출력 폴더의 `Resource`·`Textures`를 나열해 확인)를 넣는다 | 스크립트 판독으로 `module.ini`가 부르는 `ic_*` 자원이 모두 복사 목록에 있다(전체 빌드는 돌리지 않아도 된다) |
| BLD-C03 | `chain.py`의 `STEPS`에 `oso_meshes.py` 단계를 `build_complete.ps1`이 부르는 것과 같은 자리·인자로 넣는다 | 체인 출력 `module.ini`에 `load_mod_resource = oso_ui` 줄이 있고 `Resource\oso_ui.brf`가 만들어진다 |
| BLD-C04 | 시험의 기본 입력(`test_oso.py:35`, `test_oso_orders.py:28`, `test_oso_eximp.py:26`, `test_omcs.py:19`, `test_omcs_core.py:13`, `test_dfes.py:13`, `test_ui_icons.py:12·52`와 OSO 확장 시험들)을 `build/ps3`의 해당 단계 입력으로 바꾼다. 수정 뒤 빌드가 `build\fin1`로 승격되면 이 세션이 다시 바꾼다 | 인자 없이 돌려도 통과한다 |
| BLD-C05 | `chain.py` docstring에서 없는 `--keep`을 빼고 단계 설명을 실제(8b~18)와 맞춘다 | 주석 |
| BLD-C06 | `chain.py:52-53·66-67`의 `mklink /J`를 try/finally로 감싸 실패해도 연결 폴더를 `rmdir`(재귀 아님)로 풀고, 풀리지 않으면 오류로 멈춘다 | 코드 판독 |
| BLD-C07 | 낡은 주석(`ui_icons.py:1-5·20-21`, `build_complete.ps1:6·161·177`)을 지금 상태로 고친다(`-NoOmcs`·`-NoDfes`, 아이콘 수, 경로 오타) | 주석 |
| BLD-C08 | `runall.sh`의 `$1`·`$2`에 따옴표를 넣고, 묶음에 빠진 시험(`test_oso_sets`·`cheat`·`gmq`·`pick`·`orders`·`eximp`·`preset`, `test_omcs_preset`, `test_dfes`, `test_ui_icons`)을 넣는다. 인자 없이 고정 입력으로 도는 5건은 `$2`를 받게 할 수 있으면 받게 하고, 안 되면 그대로 두고 보고서에 적는다 | `runall.sh`가 전부 통과한다 |

## 10. 보고

`docs/final/11_fix/FIX_REPORT_1.md`에 한국어로 적는다.

- 항목마다: ID, 결과(`수정`·`NEEDS_CONTEXT`·`고치지 않음(사유)`), 바꾼 파일과 줄, 넣은 시험 이름, 고치기 전 실패와 고친 뒤 통과를 확인했는지.
- 빌드: `build\fin1`을 만든 명령, `build\ps3\module`과 달라진 txt 목록(파일마다 달라진 까닭), 새로 생긴 레코드가 있으면 그 목록.
- 시험: `runall.sh` 요약(건수, 실패), 묶음 밖 시험 결과.
- 커밋 목록(`git -C ... log --oneline docs/final-audit..fix/final-audit-1`).
- 하지 못한 것과 까닭.

마지막 답은 30줄 이내로: 항목 수(수정·NEEDS_CONTEXT·안 고침), 시험 결과, 커밋 수, 이 세션이 다시 볼 곳.
