# 쿠알리스 보석 99개 겹치기 설계 (QST)

Nov 28, 2026 · @claude

쿠알리스 보석(`itm_qualis`)이 인벤토리에 낱개로 한 칸씩 들어가는 것을 한 칸에 최대 99개까지 담기게 바꾸는 설계다(사용자 지시 2026-11-28). 엔진에 겹치기 기능이 없어 보석을 **수량 아이템**(칸에 `n/99`)으로 바꾸고, 보석을 쓰는 원본 코드 약 240곳을 '개수 단위' 스크립트로 바꾼다. 기사단 요새(OSO)와는 별개 기능이고, OSO 변환(P3)보다 먼저 만든다. **상태: 설계, 구현 전. W1 실측 결과 방식 재검토 중(5절).**

## 1. 기준 정보

| 항목 | 값 |
| --- | --- |
| 기준 | Warband 1.174 + WSE2 x64 1.1.5.6 + PoP 3.9.5 Complete(`ee9db99` 빌드 설치본), 2026-11-28 |
| 대상 | `itm_qualis` 하나(`itm_qualis_pl`은 같은 번역 키의 복수형 문자열) |
| 결정 | `docs/oso/OSO_DECISIONS.md` A21~A26 |

## 2. 실측

| 항목 | 내용 |
| --- | --- |
| 아이템 정의 | `itm_qualis Qualis_Gem … 11 0 30000 0 1.000000 100 0 32 0 0 0 0 0 0 0 0 0`: 종류 물품(11), 값 30,000, 무게 1, **최대 수량 칸 0**. 식량(`itm_bread` 등)은 같은 종류에 최대 수량 50 |
| 엔진 겹치기 | Warband·WSE2 모두 없음(WSE2 SDK `header_operations_addon.py`·`header_items_addon.py`·`module_scripts_addon.py` 확인). 한 칸에 여러 개 = 수량 아이템뿐 |
| 화면 닫힘 이벤트 | WSE2에 없음(이벤트는 세이브·로드·채팅·콘솔·에이전트 크기 등) |
| 원본 사용처 (스크립트·메뉴·대화·트리거) | `player_has_item` 123곳(`!` 4, `or:` 1 포함), `troop_remove_item` 102·`troop_remove_items` 2, `troop_add_item` 9·`troop_add_items` 3, 간접 4곳(`assign :l itm_qualis` 2 = 상품으로 넣는 변수, `or:eq :l0 itm_qualis` 1 = `get_item_value_with_imod`, `troop_set_slot trp_Mercenary_npc4 179 itm_qualis` 1 = pandol 술집 영웅 요구 아이템) |
| 주요 사용 흐름 | 마법 무기 교환(`dlga_magic_weapon_a3`·`dlga_magic_azziz_8`, 80여 줄), 노도르 병사 교환(`recruiter_warrior_gem`·`quigfen_warrior_gem`), 전리품(`party_calculate_loot`가 `trp_temp_troop`에 넣음), 토너먼트 상품, 기사단 창설(`pop2_war_room_create_order`), 영약 교환, NPC 대화(Hazeldine 등), 치트 지급 |
| 보지 못한 곳 | `presentations.txt`·`mission_templates.txt`(해석기 미지원). UIS는 모든 아이템을 팔아 보석도 산다(`troop_add_items` 변수 아이템) |
| 거래·전리품 화면을 여는 곳 | 56곳(메뉴 19, 대화 다수). 메뉴: `menu_town_trade`, `menu_access_companions_inventory`, `menu_total_victory`, `menu_camp_action`, `menu_manage_loot_pool`, `menu_village` 계열, `menu_bandit_lair`, `menu_noldor_castle_victory`, `menu_upgrade_screen`, `menu_auto_grandmaster` 등 |

## 3. 결정 (사용자 답)

| # | 질문 | 답 |
| --- | --- | --- |
| A21 | 겹치기 방식 | 수량 아이템(최대 99) + 원본 사용처를 개수 단위 스크립트로 교체 |
| A22 | 작업 위치 | 독립 기능, OSO 변환 전에 |
| A23 | '가진 개수' 범위 | 플레이어 인벤토리만(원본과 같음). 99를 넘으면 칸 여러 개 |
| A24 | 칸 합치기 시점 | 자동 |
| A25 | 화면 닫힘 이벤트가 없을 때 | 매시간 + 보석을 쓰거나 받을 때 + 세이브 로드 + 거래·전리품 화면을 여는 메뉴로 돌아올 때(그 메뉴 머리에 호출 1줄) |

## 4. 구현 방식

- 생성기 `tools/wbmerge/qualis_stack.py`, 빌드 **12a단계**(UIS 12단계 뒤, OSO 12b단계 앞), `-NoQualisStack`로 생략. 시험 `tools/wbmerge/test_qualis_stack.py`.
- 바꾸는 것:

| txt | 변경 |
| --- | --- |
| `item_kinds1.txt` | `itm_qualis` 최대 수량 0 → 99. 값은 5-2절 실측 뒤 결정 |
| `scripts.txt` | 새 스크립트 5개 끝에(6절), 원본 사용처 연산 치환(7절), `game_start`·`wse_savegame_loaded` 끝에 합치기 호출 |
| `menus.txt`·`conversation.txt`·`simple_triggers.txt`·`triggers.txt` | 원본 사용처 치환, 3절 A25 메뉴 머리 끝에 합치기 호출 1줄 |
| `simple_triggers.txt` | 1시간 트리거 1개 끝에(합치기) |
| `variables.txt` | `qst_version`(기존 세이브 변환 표시) 1개, 배치 고정 `qualis_layout.json` |
| `presentations.txt` | UIS 구매가 보석을 1개 단위로 주도록(7-3절) |

## 5. 게임 내 실측 항목 (W1, 결과가 설계와 다르면 사용자에게 다시 물음)

**실측 결과 (2026-11-28, Velkaressia 세이브 `sg02` → 시험 세이브 `sg04`, 세션 「Pandol to Complete 기능 이관 검토」가 대행, 설치본 원복·해시 일치, 원본 세이브 무변경 확인)**

| # | 결과 | 설계 가정과 |
| --- | --- | --- |
| 5-1 | 수량 저장·스크립트 읽기/쓰기는 동작(첫 칸 37로 설정 → `37 / 99`). **인벤토리·거래·전리품 화면과 정보창에 `n/99` 표시 없음**(식량은 정보창에 `(50 / 50)`) | **다름**: 겹친 개수가 화면에 안 보임 |
| 5-2 | 판매가가 수량과 무관(수량 99·37·5 모두 24,900, 상인 쪽 수량 20 구매가 31,500) | **다름**: 99개 칸을 1개 값에 팔게 됨 |
| 5-3 | `troop_add_item`은 99/99 새 칸, `troop_add_items 3`은 99/99 새 칸 3개. `troop_remove_item`은 수량과 무관하게 칸 하나 삭제. `store_item_kind_count`는 칸 수 | 가정과 같음(전부 치환 필요) |
| 5-4 | 전리품·인벤토리 화면에서 보석 칸을 겹쳐 놓아도 합쳐지지 않음(자리만 바뀜) | 가정과 같음 |
| 5-5 | 최대 수량 0일 때 기존 낱개 칸 14개 모두 `0 / 0`. 최대 99로 바꾼 뒤 같은 세이브에서 **모두 `99 / 99`로 읽힘**(0 = 가득) | 이전 세이브 변환에서 칸당 1개로 고쳐 써야 함(설계 6절 `qualis_pack` 규칙과 같음) |
| 5-6 | 정보창 무게는 수량과 무관하게 1.0(식량도 고정 표시). 부대 총 무게는 화면 숫자가 없어 미확인 | 가정과 같음 |

판정: 5-1·5-2가 설계 가정과 달라 **4절 방식(수량 아이템) 그대로는 '한 칸에 99개' 목표를 화면에서 만족하지 못한다.** 11절 위험 대응대로 구현을 멈추고 방식을 사용자에게 다시 묻는다(`docs/oso/OSO_DECISIONS.md` A26).


| # | 확인 | 설계에 미치는 영향 |
| --- | --- | --- |
| 5-1 | 식량이 아닌 물품에 최대 수량을 주면 칸에 `n/99`가 보이고 `troop_inventory_slot_get/set_item_amount`가 통하는가 | 안 되면 방식 재검토(사용자에게 물음) |
| 5-2 | 거래 화면 가격이 수량에 비례하는가(식량은 남은 양에 비례) | 비례하면 값을 30,000 x 99 = 297만으로 바꿔 1개 값 30,000 유지. 비례하지 않으면 값 30,000 유지, 칸 단위로 팔리는 문제를 사용자에게 물음 |
| 5-3 | `troop_add_item`이 수량 아이템을 가득 찬 상태(99)로 넣는가 | 넣는다면 원본 지급 12곳을 모두 치환해야 함(설계 기본 가정) |
| 5-4 | 거래·전리품 화면이 같은 수량 아이템 칸을 합치는가 | 합치면 합치기 호출을 줄여도 됨 |
| 5-5 | 기존 세이브의 보석 칸 수량 값(0 또는 1) | 6절 변환 규칙의 근거 |
| 5-6 | 무게가 수량에 따라 바뀌는가 | 99개 무게 1이면 그대로 둠(식량과 같음) |

## 6. 새 스크립트

| 스크립트 | 동작 |
| --- | --- |
| `qualis_count` | reg0 = 플레이어 인벤토리의 보석 칸 수량 합(장비 칸 제외 인벤토리 칸 전체) |
| `cf_qualis_has <n>` | 개수 ≥ n이면 통과(조건 연산 자리에 그대로 들어가 `!`·`or:` 접두를 유지) |
| `qualis_take <n>` | 개수 ≥ n이면 수량이 적은 칸부터 n개 줄임(0이 되면 칸 비움), 아니면 아무것도 안 함. 반환 reg0 = 줄인 개수 |
| `qualis_give <troop> <n>` | 그 병종 인벤토리의 보석 칸을 99까지 채우고 남으면 빈 칸에 새 칸(수량 지정). 빈 칸이 없으면 넣은 만큼만, reg0 = 넣은 개수 |
| `qualis_pack` | 플레이어 인벤토리 보석을 모두 세어 99개 단위로 다시 채움(칸 순서는 첫 보석 칸부터). `qst_version` < 1이면 **이전 세이브 보석 칸은 칸당 1개로 셈**(5-5 실측에 따라 확정) 후 `qst_version` = 1 |

## 7. 원본 연산 치환

생성기가 모든 txt의 연산을 기호로 읽어 아래 형태만 바꾼다. 형태가 다른 보석 연산이 하나라도 있으면 멈추고 목록을 출력한다(사람이 보고 규칙 추가).

| 원본 | 치환 |
| --- | --- |
| `[!][or:]player_has_item itm_qualis` | `[!][or:]call_script cf_qualis_has 1` |
| `troop_remove_item trp_player itm_qualis` | `call_script qualis_take 1` |
| `troop_remove_items trp_player itm_qualis N` | `call_script qualis_take N` |
| `troop_add_item trp_player itm_qualis M` | `call_script qualis_give trp_player 1` |
| `troop_add_items trp_player itm_qualis N` | `call_script qualis_give trp_player N` |
| `troop_add_item trp_temp_troop itm_qualis 0`(전리품) | `call_script qualis_give trp_temp_troop 1` |

### 7-1. 간접 사용 4곳

| 곳 | 처리 |
| --- | --- |
| `assign :l itm_qualis` 2곳(상품) | 그 변수로 하는 `troop_add_item`을 찾아 '아이템 = 보석이면 `qualis_give`, 아니면 원래 연산' 분기로 바꿈 |
| `get_item_value_with_imod`의 `or:eq :l0 itm_qualis` | 값 계산 분기. 5-2 실측 결과에 맞춰 1개 값이 30,000이 되게 |
| `trp_Mercenary_npc4` 슬롯 179 = 보석 | pandol 술집 영웅이 요구 아이템을 변수로 확인·제거하는 연산을 찾아 같은 분기로 바꿈(pandol 이식 10단계 출력 기준) |

### 7-2. 대화의 조건과 결과

마법 무기 교환처럼 조건 `player_has_item itm_qualis` + 결과 `troop_remove_item …` 쌍은 둘 다 치환되므로 동작은 같다(1개 확인, 1개 소모).

### 7-3. UIS

UIS 구매는 `troop_add_items(플레이어, 아이템, 수량)`이다. 아이템이 보석이면 `qualis_give`로 수량만큼 넣는 분기를 `uis_buy`에 넣는다(UIS 생성기 출력을 12a단계가 고치는 방식, `uis_patch.py`는 바꾸지 않음). 가격은 1개 값 기준(5-2).

## 8. 합치기 시점 (A24·A25)

- 1시간 단순 트리거: 보석 칸이 2개 이상이고 99 미만인 칸이 둘 이상이면 `qualis_pack`.
- `qualis_take`·`qualis_give` 끝, `wse_savegame_loaded`·`game_start` 끝.
- 거래·전리품 화면을 여는 메뉴 머리 끝: `menu_town_trade`, `menu_access_companions_inventory`, `menu_total_victory`, `menu_camp_action`, `menu_manage_loot_pool`, `menu_village`, `menu_bandit_lair`, `menu_noldor_castle_victory`, `menu_town`, `menu_castle_outside` 계열(정확한 목록은 W1에서 화면을 연 뒤 돌아오는 메뉴를 확인해 확정). 대화에서 연 화면은 대화가 끝난 뒤 돌아가는 메뉴·지도에서 위 규칙으로 합쳐짐.

## 9. 작업 순서

| 단계 | 내용 | 통과 조건 |
| --- | --- | --- |
| W1 | 5절 실측(설치본 사본에 임시 변경, 끝나면 되돌려 compare 0), 합치기 메뉴 목록 확정, 화면·미션 템플릿의 보석 사용 조사 | 실측 결과 기록, 설계와 다르면 사용자 답 |
| W2 | `qualis_stack.py`(아이템 수량·스크립트 5개·치환·간접 4곳·UIS 분기·트리거·메뉴 호출), 치환되지 않은 보석 연산이 0인지 검사 | 생성기 오류 없음, 남은 보석 연산 0 |
| W3 | `test_qualis_stack.py`: 연산 해석기로 count·has·take·give·pack(99 넘김, 빈 칸 없음, 기존 세이브 칸당 1개) | 전부 통과 |
| W4 | 빌드 12a단계·`-NoQualisStack`, `-Dst build\qst_full` 빌드, compare, 백업, 설치 | compare 0 |
| W5 | 게임 내 시험(10절) | 전부 기대대로 |
| W6 | 문서(`games/mount-blade-warband.md` 보석 항목, HANDOFF), 커밋, `develop` 병합 | — |

## 10. 게임 내 시험

| 항목 | 기대 |
| --- | --- |
| 치트로 보석 10개 지급 | 한 칸 `10/99` |
| 150개 | `99/99` + `51/99` |
| 마법 무기 교환 1회 | 1개 줄고 무기 받음, 보석 0개면 선택지 없음 |
| 노도르 병사 교환 | 1개 소모, 병사 수 원본과 같음 |
| 전투 전리품으로 보석 | 지도에서 1시간 안에, 또는 메뉴 복귀 때 기존 칸에 합쳐짐 |
| 상인에게 1개·여러 개 팔기, UIS 구매 | 1개 값 30,000 기준 |
| 기존 세이브(낱개 보석 n개) 로드 | 칸이 n개로 합쳐짐 |
| 저장 → 로드 | 수량 유지 |

## 11. 위험

| 위험 | 대응 |
| --- | --- |
| 5-1이 안 됨(물품 수량 미표시 등) | 구현 중단, 사용자에게 다른 방식 물음 |
| 치환 누락(변수 아이템 연산) | 생성기가 남은 보석 연산·변수 아이템 연산 목록을 출력, 0이 아니면 멈춤 |
| 다른 생성기(pandol·PCTF·UIS)가 보석을 새로 씀 | 12a단계가 12단계 출력 전체를 대상으로 치환 |
| 상인 판매 단위 | 5-2 실측 후 결정 |

## 출처

- 설치본 `item_kinds1.txt`·`scripts.txt`·`menus.txt`·`conversation.txt` 해석(2026-11-28)
- WSE2 SDK(게임 폴더 `WSE2 SDK\`): `header_operations_addon.py`, `header_items_addon.py`, `module_scripts_addon.py`
- `docs/oso/OSO_00_SOURCE_AUDIT.md` 7-1절
