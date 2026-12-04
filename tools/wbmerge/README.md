# wbmerge — Warband 컴파일 모듈 병합 도구

Prophesy of Pendor 3.9.5처럼 소스가 공개되지 않은 모듈의 서브모드를 **컴파일된 txt 수준에서** 합치는 도구.
방식과 근거는 `reports/Mount & Blade Warband 모드 통합 빌드 방식 정리 (PoP 서브모드·VC 장비).md` 참고.

실행: `py -I -X utf8 <스크립트>` (Python 3.14 확인)

## 구성

| 파일 | 역할 |
| --- | --- |
| `wbfmt.py` | txt 파서·ID 목록(`load_names`, 중복 이름은 `name#2`로 고유화), 연산 블록 파싱 |
| `sigs.py` | 연산 시그니처 표: 연산 코드별 매개변수 ID 종류. 근거 `third_party/wreck/header_operations.py` |
| `diff3.py` | 시퀀스 3-way 병합(우선 측 I, 충돌 기록) |
| `merge.py` | B(원본)·I(우선)·U 3-way 병합 → 통합 txt. `merge.py <출력> <U> <I> [<B>]` |
| `assets.py` | 모듈 폴더 조립: 자산 3-way + module.ini 3-way |
| `validate.py` | 정적 검증: 헤더 수, 태그/무태그 ID 범위, `call_script`, 화자 필드, 대화 상태 도달성 |
| `symdecode.py` | 모듈 레코드를 이름 기반 심볼로 해석(테스트용) |
| `test_identity.py` | 항등 왕복 테스트: B·B·B=B, I·B·B=I, I·I·B=I (토큰 열 비교) |
| `test_semantic.py` | 의미 보존 테스트: 한쪽만 바꾼 레코드가 결과에서 그 입력과 같은 의미인지 |
| `port_items.py` | 출발 모듈의 아이템·아이템 트리거를 이름 기준으로 대상 끝에 이식. `--src --dst --list --out [--unlock-npc-skills]`, 게임 `Modules` 아래 출력 금지. 개방 옵션은 대상에 없는 NPC 조건을 플레이어로 바꾸고 범위 피해에 아군 보호 조건을 넣는다 |
| `test_port_items.py` | 이식 결과 검증: 빈 목록 항등, 기존 레코드 불변, 이식 레코드 의미 동일 |
| `port_resources.py`, `brfmesh.py` | 이식 아이템이 쓰는 메시·재질·텍스처만 새 BRF로 추출. 메시 기하 바이트는 그대로 복사 |
| `test_port_resources.py` | 리소스 누락·이름 충돌·메시 바이트·`module.ini` 변경 검증 |
| `port_features.py` | pandol 고유 기능(스크립트·화면·메뉴·변수와 그 참조)을 이름 기준으로 대상 끝에 이식. `<입력 모듈> <출력> [--select 목록|키,키|none]`. 새 스크립트·변수는 `pf_` 접두어, 충돌 슬롯은 빈 낮은 번호로 재배정, 병종 구간이 PCTF 병종에 닿으면 중단. 기능 정의 `features.json`, 빌드용 선택 `features_selected.txt`(비면 항등). 추가한 문자열·빠른 문자열·메뉴(본문·선택지)의 번역은 pandol `languages/en`에서 대상 csv 끝에 붙이고, 기능 정의의 `ko`(csv 키 -> 문구)가 있으면 그것을 먼저 쓴다(pandol에 없는 키·오역 수정) |
| `pf_settings.py` | 기능이 하나라도 이식되면 설정 화면 `prsnt_pf_settings`(기능별 체크박스, 토글 변수는 `features.json`의 `toggles` 또는 `pf_on_<키>`, 기본 0)와 `prsnt_mod_options`의 `pandol 기능` 버튼을 붙인다. 바꾸는 기존 레코드는 모드 옵션 화면 하나(연산 추가만) |
| `pf_hooks.py` | `features.json`의 `hooks`로 이식 코드를 기존 흐름에 연결: 메뉴 옵션·단순 트리거·미션 트리거 추가(미션 트리거는 `guard` 토글 조건·`drop` 연산 제외 지원), 이식 스크립트의 연산 제외(`script_drop`), 기호 줄 조립(`splice`의 `ops`, 위치 `before`·`after`·`replace`·`end`), 엔진 콜백을 원래 이름으로 추가(`add_script`), 대화 줄 조건·결과 교체(`dlg:<id>`)와 부분 전체 교체(`mode: all`+`expect`), 단순 트리거 `src_index`·`ops`, 새 변수 `@이름`, 기준 연산열 뒤·대체·끝에 pandol try 블록 끼워 넣기(지역 변수 재번호), 끼워 넣기만 있는 레코드 교체. 편집 기록으로 시험이 원본 복원을 확인 |
| `features_layout.json` | 추가 변수·단순 트리거·이식 병종(`trp`)·부대 틀(`pt`)·지도 트리거(`trigger`)의 고정 순서(세이브 호환). 고르지 않은 기능도 자리를 유지하고 새 항목은 끝에만. 빌드 10단계가 `--update-layout`으로 갱신 |
| `ptw_tweaks.py` | 빌드 11단계 Pendor Tweaks(훅 종류 result·param·before·after·tick·guard와 직접 쓴 보정 `custom`, 대상은 스크립트·메뉴(`menu`)·화면(`prsnt`)·단순 트리거(`simple`). 설계 `docs/pendor-tweaks-design.md` 15절(22개)·15-2절(7개)·15-1절(빌드 설정)·16절(9개)·17절(4개). 새 변수는 `pad_vars` = base 앞 채움 칸). `<입력 모듈> <출력> [--select 목록|키,키|none] [--update-layout]`. `tweaks.json`의 설정마다 `ptw_<키>`·`ptw_ui_<키>` 변수, 화면 `prsnt_ptw_settings`(숫자 상자), `ptw_validate`·`ptw_reset`, `game_start`·`wse_savegame_loaded` 끝 호출, 모드 옵션 `Pendor Tweaks` 버튼. 변수는 `tweaks_layout.json`의 `base`까지 `ptw_pad_*`로 채운 뒤 배치 순서대로. 선택이 비면 이 단계의 출력은 입력과 같다(항등). 다만 선택을 비우거나 `build_complete.ps1 -NoTweaks`로 11단계를 뺀 빌드는 지금 세이브와 함께 쓸 수 없다: 14단계 FIX-4가 기준선(`var_baseline.txt`)의 `ptw_` 변수 80개를 찾지 못해 멈추고, `build` 설정(스킬 최대 15)도 적용되지 않는다. 기능을 되돌리는 방법은 설치 전 백업 txt를 되돌리는 것뿐이다(설계 6절) |
| `test_ptw_tweaks.py` | 1 항등, 2 훅 외 기존 레코드 불변·`validate.py` 오류 0, 3 배치(일부 제외·pandol 변수 증가·base 초과 중단·이중 적용 중단)와 채움 칸 변수, 4 `ptw_validate`·`ptw_reset` 해석, 5 보정 블록 해석(pct·add), 6 직접 쓴 보정 블록 해석, 7 영지 건설 시간·요새 재건, 8~10 최종 검수 결함·수정 지시서 5·화면 배치와 문구. `[<10단계 출력>]` |
| `imods.py` | 아이템 접두사 43개 표(가격 배율·한국어·위키 능력치)와 상점 콤보 순서·최고 등급 순서. 상점·PCTF 공용 |
| `chain.py` | 8 오버레이·8b 아이콘·9~17단계를 새 폴더에 다시 만든다. `<새 폴더> [--compare <txt 폴더>]`. 시험 입력 `base15`·`base16`도 만든다 |
| `ui_icons.py`, `icons/`, `test_ui_icons.py` | 빌드 8b단계 화면 아이콘 64개, 누락 검사 |
| `runall.sh` | 전체 시험 40건. `bash tools/wbmerge/runall.sh <로그 폴더> <chain 폴더>` |
| `oso_const.py`·`oso_ui.py`·`oso_scripts.py`·`oso_screens.py` | 16단계 생성기의 나눈 부분(조립은 `oso_patch.py`) |
| `oso_orders.py`·`test_oso_orders.py`·`od_probe.py` | 16단계 기사단 확장(다른 기사단·귀족 신병·개인 기사단 지부·전투력 강화, `docs/oso/OSO_19_ORDERS.md`), 그 시험(`[15단계 출력]`), 게임 내 임시 선택지 |
| `oso_eximp.py`·`test_oso_eximp.py` | 16단계 성채 내보내기·가져오기 스크립트·화면(`docs/oso/OSO_18_EXPORT_IMPORT.md`)과 그 시험(`py -I -X utf8 tools/wbmerge/test_oso_eximp.py [15단계 출력]`) |
| `oso_patch.py` | 빌드 16단계 기사단 요새 통합 운영(`docs/oso/`). `<입력 모듈> <출력> [--config oso.json] [--layout oso_layout.json] [--update-layout] [--log]`. P1~P20: 변수 174개(`oso_layout.json` base 2000 뒤), 병종 `trp_oso_store_1~10`(끝), 파티 틀 `pt_oso_patrol`(끝), 단순 트리거 2개(24시간·1시간, 끝), 스크립트 87개(P19 전멸 처리 `oso_op_lose`·실행 전 계산 `oso_fin_plan`·`oso_pm_plan`, P17 재고·원정, P16 훈련 담당자·병과 가중치, UIS `uis_balance`·`uis_pay` 교체, 대화 줄 1개(끝), P15 대피·하사관 승급·자동 보충, P12~P14 순찰대 인원 선택·보충·정비·회피, P13 해산·훈련비, P10 설정 읽기·쓰기, P11 기사단 순찰대, P8 순찰대 목록·귀환·해산·도착 확인, P7 하루 훈련 `oso_train`·자동 승급 `oso_auto_promote`·상점 열기 `oso_open_shop`, P6 주간 정산 `oso_settle`·실제 병영 한도 `oso_barracks_limit`, P5 시설·건설·매일 처리 7개, P4 주둔군 임금·한도 초과 반환·정렬 3개, P3 변환·원본 계열 승급 11개 포함, 작전실 변환 공식·기본 승급 비용·기사단별 원본 계열 표는 빌드 때 원본에서 떼어 옴. `oso_validate`·`oso_init`·`oso_garrison_limit`·`oso_troop_wage`(원본 `game_get_troop_wage` 공식 구간을 떼어 옴)·`oso_upkeep`·`oso_log`·`oso_recruit_calc`·`oso_recruit_do`·`oso_deposit`·`oso_withdraw`), 요새 메뉴 선택지 2개(`mno_town_leave` 앞)·머리 재건 문구, 화면 `prsnt_oso_hq`·`prsnt_oso_settings`·`prsnt_oso_recruit`·`prsnt_oso_finance`·`prsnt_oso_promote`·`prsnt_oso_garrison`·`prsnt_oso_facility`·`prsnt_oso_training`·`prsnt_oso_storage`·`prsnt_oso_patrol`·`prsnt_oso_config`·`prsnt_oso_orderpatrol`·`prsnt_oso_report`·`prsnt_oso_stock`, 모드 옵션 버튼, `game_start`·`wse_savegame_loaded` 끝 초기화. 이미 적용된 입력·요새 메뉴 선택지 수 변화는 거부. 시험 `test_oso.py`(항등·validate·해석기 19개 기사단·원본 주급 비교·모집·입출금·변환 명성 공식 비교·원본 계열 표·승급·주둔군 반환·정렬·임금·시설·건설·매일 처리·주간 정산·효과 정지·훈련 대상·자동 승급·창고·상점·순찰대·화면·오류 경우). 기본 입력 `build\ptw42_base_txt`. 옛 UIS(진입 인자 없음) 입력은 거부 |
| `omcs_patch.py` | 빌드 17단계 기사단 군사 지휘(`docs/omcs/`). `<16단계 출력> <출력> [--update-ranges] [--update-layout]`. `omcs_ranges.py`(영주 구간 변환, 사용처 목록 `omcs_ranges.json`과 다르면 멈춤), `omcs_core.py`·`omcs_cmd.py`(스크립트), `omcs_names.py`(이름표), `omcs_ui.py`·`omcs_ui_cmd.py`(화면), `omcs.json`(계급별 값), 변수 `omcs_layout.json`(base 2400). 시험 `test_omcs.py`·`test_omcs_core.py`·`test_omcs_cmd.py`(해석기 연산 추가 `omcs_vm.py`), 게임 내 판정 `omcs_probe*.py`. 자세한 것은 `docs/omcs/OMCS_06_NEXT.md` |
| `oso_build_probe.py` | 시설 단계별 건설 시험용 임시 선택지 5개. `<17단계 출력> <새 폴더> [osoconfig.json]`. 정식 빌드에 넣지 않는다 |
| `oso_probe.py` | OSO 게임 내 시험용 임시 선택지(요새 메뉴 맨 위). `<OSO 모듈 txt 폴더> <출력(새 폴더)> [키,키,…]`, menus·quick_strings만 쓴다. 설치본에 잠시 덮고 끝나면 정식 생성 결과로 되돌린다. 키 목록은 파일 머리말 |
| `qualis_stack.py` | 빌드 15단계 쿠알리스 보석 주머니(`docs/qualis-stack-design.md`). `<입력 모듈> <출력> [--layout qualis_layout.json] [--update-layout] [--log]`. 아이템 `itm_qualis_pouch`(목록 끝), 변수 7개(`qualis_layout.json` base 1900 뒤), 스크립트 10개(`qgp_*`), 화면 `prsnt_qgp_take_out`, 원본 플레이어 대상 보석 연산 치환(대화의 변수 아이템은 감쌈), 매시간 트리거 #2·메뉴 머리 17곳·`loot_player_items` 훅, `languages\en·ko\item_kinds.csv` 2줄. 허용 밖 보석 연산이 남으면 멈춤. 이미 적용된 입력은 거부. 14단계 FIX-4 표식 뒤에 변수를 붙이려고 15단계. 시험 `test_qualis_stack.py`(항등·validate·해석기 실행·중단 조건) |
| `uis_patch.py` | 빌드 12단계 전체 아이템 상점(`docs/uis-design.md` 10절). `<입력 모듈> <출력> [--log]`. 한 화면 상점 `prsnt_uis_main`(아이콘 격자·정보창·선택 상세·수량·구매), 스크립트 8개(P16 `uis_balance`·`uis_pay` 포함)·빠른 문자열을 끝에 추가, 캠프 행동 메뉴 옵션 하나. 새 메뉴·전역 변수·트리거 없음. 이미 적용된 입력은 거부. 진입 인자(슬롯 229 분류 고정 1 말·2 식량·3 무기와 방어구, 337 할인율, 10-10절)는 OSO 마구간·보급창고가 쓰고 캠프 진입이 0으로 되돌림 |
| `test_uis.py` | 항등, 기존 줄 불변, `validate.py` 오류 0, s70 미사용, 생성 스크립트·화면 트리거를 해석기로 실행(112개 조합, 가격·구매, 칸·수량·구매·정보창·쪽·검색 이벤트), 중단 조건 |
| `test_port_features.py` | `--quick`이면 빌드 선택 목록만 시험. 항등, 기존 레코드 불변, `validate.py` 오류·경고 0, 추가 레코드가 pandol 원본과 기호 단위 동일(슬롯 재배정·접두어·차단 병종 반영), 막힌 기능과 까닭 출력 |
| `overlay.py` | 깨끗한 빌드와 완성 모듈의 차이를 저장·재적용. `capture <깨끗한 빌드> <완성 모듈> <오버레이>`, `apply <대상> <오버레이>`, `compare <A> <B>`. 오버레이는 모드 파일을 포함하므로 개인용, git 제외 |
| `brf.py`, `vc_plan.py`, `vc_import.py` | BRF 재질·텍스처 섹션 처리, VC 장비 이식(개인용) |
| `diag.py`, `conflicts.py`, `similar.py`, `u_triggers.py`, `dlc_scan.py` | 진단·분석 |

## ID 처리 범위

- 태그 피연산자 `(tag << 56) | index` — 전부.
- 태그 없는 ID 피연산자 — `sigs.py` 시그니처로 위치 판정, `UNTAGGED_KINDS`만(문자열 제외: 헤더가 레지스터 s0~s67에도 `<string_id>`를 써서 구분 불가, 실제 str_ ID는 항상 태그가 붙음).
- 대화 화자 필드(하위 12비트 병종/파티 템플릿, 20비트 위 상대 화자), 대화 상태 번호.
- 미션 템플릿 출현 항목의 아이템 번호, 아이템 세력 목록.
- 해석기가 없는 파일(`party_templates`·`parties`·`factions`): U가 정수 필드를 바꾸면 **중단**(실수 좌표·관계값만 허용).
- 파일 단위 병합기가 없는 파일(예: `troops.txt`): I 채택, 버린 U 변경 줄을 `merge_log.json`의 `dropped_u_lines`에 기록.

## 테스트 (2026-11-20 결과)

| 테스트 | 결과 |
| --- | --- |
| `test_identity.py` T1 B·B·B | 34파일 불일치 0 |
| `test_identity.py` T2 I·B·B | 34파일 불일치 0 |
| `test_identity.py` T3 I·I·B | 34파일 불일치 0 |
| `test_semantic.py` Immersive+Enhanced | 스크립트 U만 15·I만 31·무변경 691, 대화 U만 21·I만 112·무변경 3984 전부 일치 |
| `validate.py` 병합 결과 | 오류 0, 경고 0, 무태그 ID 검사 fac 2·trp 10·itm 1 |

## 보완 이력

- 2026-11-20: 무태그 ID(시그니처 표), 화자 필드, 미션 템플릿 아이템, 아이템 세력, 중복 이름 고유화(PoP 원본에 str 26·trp 3·itm·spr·snd 각 1 중복 — 이전 빌드에서 `itm_helmet_knight_helm_black` 두 번째 레코드가 첫 번째를 덮어쓰던 버그 수정), 헤더 형식 보존, 위치 기반 파일 가드, 항등·의미 테스트 추가.

- 2026-11-23: `port_items.py` 추가. `wbfmt` 읽기·쓰기가 UTF-8 한글의 `0x85`·`0xA0` 바이트를 공백으로 처리하지 않도록 보존(항등 테스트 34파일 불일치 0).

- 2026-11-23: `port_resources.py`가 장갑의 `_r` 메시를 함께 옮기고 분리 텍스처를 소문자 `.dds`로 기록하도록 수정. `overlay.py` 추가, 재빌드 결과가 완성 모듈과 파일 5,890개 모두 바이트 일치.

- 2026-11-28: `port_skin_hair.py` 추가(빌드 10b단계) — pandol 스킨 머리 모양 중 빠진 것을 목록 끝에 붙이고 메시를 새 BRF로. `port_resources.build`에 `need`(메시 이름 직접 지정), `loaded`에 `game`(Modules 밖 build 폴더 입력).
- 2026-11-28: `port_features.py` NPC 이관 — `holders`(보관 병종), `troops`(병종 전체 이식: 장비·세력·승급 이름 변환), `dialogs`(대화 줄 선택·번호 상태 등록·번역), 병종 슬롯 재배정에서 Pendor Tweaks 구역 180~189 예약. 시범 `npc_companions_pilot`.
- 2026-11-28: 경유 인물 이관 — 대화 사양을 기능별로 고름(목록 가능, `only`·`exclude`는 그 사양에만), 이식 병종 순서를 배치 목록 `trp`로 고정(시드보다 먼저), 직접 이식하는 병종에는 대체표 미적용, 끝이 시작 이하인 빈 병종 구간은 PCTF 구간 검사 제외.
- 2026-11-28: `port_features.py` T0 확장 — `features.json`의 `subst`(ID 대체표)·`meshes`(대상 리소스에 있는 메시 추가 허용)·`menus`(pandol 메뉴 선택지 순서·결과 덮어쓰기)·`no_setting`, 양끝이 대상에 없는 병종 범위 무력화(`range_null`). `pf_hooks.py` `menu_option`에 `always`·`after`. 새 게임 시작 옵션 `start_choice`·`start_as_lord` 설치.
- 2026-11-24: `port_features.py`·`test_port_features.py` 추가(F1). Complete 기준 27개 중 19개 이식 가능(한 번에 이식해도 시험 통과, 병종 슬롯 200→179 재배정 1건), 8개는 대상에 없는 병종·메시·부대 템플릿·지도 아이콘 때문에 중단.

## 제3자 파일

- `third_party/wreck/` — [Vetrogor/wreck](https://github.com/Vetrogor/wreck) 커밋 `027c968` 의 헤더 7개 + LICENSE(MIT). 실행하지 않고 주석만 파싱.
- 2026-11-28: 남은 NPC 이관 — 기능 정의 `party_templates`(부대 틀 이식: 병종·세력·지도 아이콘 이름 변환), `qstrs`(새 빠른 문자열 `qstr_pf_*` {이름: 한국어}), 훅 `trigger`(`triggers.txt`에 원본 `src_index`+`src_anchor` 또는 기호 `head`·`cond`·`cons`), 이식 병종 묶음 안의 범위는 이름 순서가 같으면 PCTF 검사 통과, `ERR_SHOW`. `latefix.py` FIX-4: `var_baseline.txt` 기준 전역 변수 배치 이전(세이브 불러오기 때 한 번).
