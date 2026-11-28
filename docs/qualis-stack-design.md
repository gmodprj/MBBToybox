# 쿠알리스 보석 주머니 설계 (QST)

Nov 28, 2026 · @claude

쿠알리스 보석(`itm_qualis`)이 인벤토리에 낱개로 한 칸씩 들어가는 문제를 **보석 주머니**로 푼다. 보석 개수는 변수로 관리하고, 인벤토리에는 '쿠알리스 보석 주머니' 한 칸만 둔다(사용자 지시 2026-11-28, 처음 요청은 '99개까지 겹치기'였으나 W1 실측으로 수량 아이템 방식이 화면에 개수를 보여 주지 못해 사용자가 주머니 방식을 골랐다). 기사단 요새(OSO)와는 별개 기능이고 OSO 변환(P3)보다 먼저 만든다. **상태: 설계, 구현 전.**

## 1. 기준 정보

| 항목 | 값 |
| --- | --- |
| 기준 | Warband 1.174 + WSE2 x64 1.1.5.6 + PoP 3.9.5 Complete(`ee9db99` 빌드 설치본), 2026-11-28 |
| 대상 | `itm_qualis`(원본 아이템은 바꾸지 않음) + 새 아이템 `itm_qualis_pouch` |
| 결정 | `docs/oso/OSO_DECISIONS.md` A21~A31 |

## 2. 원본 실측

| 항목 | 내용 |
| --- | --- |
| 아이템 정의 | `itm_qualis Qualis_Gem … 11 0 30000 0 1.000000 100 0 32 0 0 0 0 0 0 0 0 0`: 종류 물품(11), 값 30,000, 무게 1, 최대 수량 0 |
| 엔진 겹치기 | Warband·WSE2 모두 없음(WSE2 SDK 확인). WSE2에 아이템 이름·가격을 게임 중에 바꾸는 연산도 없음(능력치 변경만) |
| 화면 닫힘 이벤트 | WSE2에 없음(세이브·로드·채팅·콘솔·에이전트 크기 등만) |
| 정보창 추가 문구 | 원본 스크립트 `game_get_item_extra_text <아이템> <줄 번호> <접두사>`가 정보창 줄을 만든다(식량의 사기 보너스, 화기의 장전 문구 등) → 주머니 정보창에 개수를 넣는 데 쓴다 |
| 원본 사용처 (스크립트·메뉴·대화·트리거) | `player_has_item` 123곳(`!` 4, `or:` 1 포함), `troop_remove_item` 102·`troop_remove_items` 2, `troop_add_item` 9·`troop_add_items` 3(플레이어 대상 외에 전리품용 `trp_temp_troop` 2곳), 간접 4곳(`assign :l itm_qualis` 2 = 상품 변수, `or:eq :l0 itm_qualis` 1 = `get_item_value_with_imod`, `troop_set_slot trp_Mercenary_npc4 179 itm_qualis` 1 = pandol 술집 영웅 요구 아이템) |
| 주요 흐름 | 마법 무기 교환(`dlga_magic_weapon_a3`·`dlga_magic_azziz_8`), 노도르 병사 교환(`recruiter_warrior_gem`·`quigfen_warrior_gem`), 전리품, 토너먼트 상품, 기사단 창설(`pop2_war_room_create_order`), 영약 교환, NPC 대화(Hazeldine 등), 치트 지급 |
| 보지 못한 곳 | `presentations.txt`·`mission_templates.txt`(해석기 미지원). UIS는 모든 아이템을 팔아 보석도 산다 |
| 거래·전리품 화면을 여는 곳 | 56곳(메뉴 19, 대화 다수). 메뉴: `menu_town_trade`, `menu_access_companions_inventory`, `menu_total_victory`, `menu_camp_action`, `menu_manage_loot_pool`, `menu_village` 계열, `menu_bandit_lair`, `menu_noldor_castle_victory`, `menu_upgrade_screen`, `menu_auto_grandmaster` 등 |

## 3. 결정 (사용자 답)

| # | 질문 | 답 |
| --- | --- | --- |
| A21 | 겹치기 방식(1차) | 수량 아이템 → W1 실측 뒤 A26으로 바꿈 |
| A22 | 작업 위치 | 독립 기능, OSO 변환 전에 |
| A23 | '가진 개수' 범위 | 플레이어만(주머니 + 플레이어 인벤토리의 낱개) |
| A24·A25 | 정리 시점 | 매시간 + 보석을 쓰거나 받을 때 + 세이브 로드 + 거래·전리품 화면을 여는 메뉴로 돌아올 때 |
| A26 | 방식 재검토 | **보석 주머니(개수 변수)** |
| A27 | 시험 세이브 `sg04` | 남겨 둠 |
| A28 | 낱개 보석 넣기 | 자동, 단 '꺼내기'한 개수만큼은 다시 넣지 않음 |
| A29 | 주머니 칸 | 한 칸, 개수 무제한. 보석 0개면 주머니도 없음 |
| A30 | 팔기 | 주머니에서 꺼내 평소 거래 화면에서 상인에게(원본 가격·상인 자금 규칙) |
| A31 | 쓸 때 순서 | 주머니 먼저, 모자라면 꺼내 둔 낱개 |

## 4. 구조

### 4-1. 상태

| 변수 | 뜻 |
| --- | --- |
| `qst_pouch` | 주머니 안 보석 개수(0 이상) |
| `qst_kept` | 플레이어가 '꺼내기'로 낱개로 둔 개수(다시 넣지 않을 몫) |
| `qst_version` | 초기화 표시 |

변수는 `tools/wbmerge/qualis_layout.json`으로 번호 고정, 기존 변수 뒤에 붙인다.

### 4-2. 새 아이템 `itm_qualis_pouch`

- 아이템 목록 **끝**에 추가(기존 번호 불변). 메시는 `flat_qualis` 재사용, 이름 `쿠알리스 보석 주머니`, 종류 물품, 값 0, 상점에 나오지 않게 상품 플래그 없음. 무게는 W1b 실측 후 정함.
- 정보창: `game_get_item_extra_text` 앞에 주머니 분기를 넣어 `보석 {qst_pouch}개 (1개 값 30,000)` 표시.
- 주머니는 '보기용'이다. 플레이어가 주머니를 버리거나 팔거나 동료에게 옮겨도 개수(`qst_pouch`)는 그대로이고, 다음 정리 때 플레이어 인벤토리에 주머니가 다시 생긴다(여러 개면 하나만 남김).

### 4-3. 낱개 보석

- 원본 `itm_qualis`는 그대로 둔다(최대 수량 0, 칸당 1개). 전리품·거래·동료 화면·UIS 구매로 들어오는 보석은 낱개로 온다.
- 정리(`qst_sync`) 때 플레이어 인벤토리의 낱개 수 L(칸 수, `store_item_kind_count`)을 세어:
  - L > `qst_kept`면 (L − `qst_kept`)개를 인벤토리에서 빼고 `qst_pouch`에 더한다.
  - L < `qst_kept`면(꺼낸 보석을 팔았거나 옮김) `qst_kept` = L.
- 기존 세이브: 낱개 보석은 첫 정리 때 모두 주머니로 들어간다(`qst_kept` 시작 0). 아이템 정의를 바꾸지 않으므로 W1의 '수량 0이 99로 읽힘' 문제가 없다.

## 5. 새 스크립트

| 스크립트 | 동작 |
| --- | --- |
| `qst_count` | reg0 = `qst_pouch` + 플레이어 인벤토리 낱개 수 |
| `cf_qst_has <n>` | 개수 ≥ n이면 통과(조건 자리에 그대로 들어가 `!`·`or:` 접두 유지) |
| `qst_take <n>` | 개수 ≥ n이면 주머니에서 먼저 빼고, 모자라는 만큼 낱개를 지우고 `qst_kept`도 그만큼 줄임(A31). 아니면 무변경. reg0 = 뺀 개수. 끝에 `qst_sync` |
| `qst_give <n>` | `qst_pouch` += n, 끝에 `qst_sync` |
| `qst_take_out <n>` | 주머니에서 n개를 낱개로 꺼냄(빈 칸 수만큼만), `qst_kept` += 꺼낸 수, reg0 = 꺼낸 수 |
| `qst_sync` | 4-3절 흡수 규칙 + 주머니 아이템 개수 맞추기(`qst_pouch` > 0이면 정확히 1개, 0이면 없음) |
| `qst_init` | `qst_version` < 1이면 `qst_pouch` = 0, `qst_kept` = 0, 버전 기록 후 `qst_sync` |

## 6. 원본 연산 치환

생성기가 모든 txt의 연산을 기호로 읽어 아래 형태만 바꾼다. 형태가 다른 보석 연산이 하나라도 있으면 멈추고 목록을 출력한다.

| 원본 | 치환 |
| --- | --- |
| `[!][or:]player_has_item itm_qualis` | `[!][or:]call_script cf_qst_has 1` |
| `troop_remove_item trp_player itm_qualis` | `call_script qst_take 1` |
| `troop_remove_items trp_player itm_qualis N` | `call_script qst_take N` |
| `troop_add_item trp_player itm_qualis M` | `call_script qst_give 1` |
| `troop_add_items trp_player itm_qualis N` | `call_script qst_give N` |
| 플레이어가 아닌 병종 대상(`trp_temp_troop` 전리품 등) | **바꾸지 않음**(낱개로 들어와 정리 때 흡수) |

### 6-1. 간접 사용 4곳

| 곳 | 처리 |
| --- | --- |
| `assign :l itm_qualis` 2곳(상품) | 그 변수로 하는 플레이어 대상 `troop_add_item`을 '아이템 = 보석이면 `qst_give 1`, 아니면 원래 연산' 분기로 |
| `get_item_value_with_imod`의 `or:eq :l0 itm_qualis` | 낱개 값 계산이라 그대로 |
| `trp_Mercenary_npc4` 슬롯 179 = 보석 | pandol 술집 영웅이 요구 아이템을 변수로 확인·제거하는 연산을 찾아 같은 분기로(10단계 출력 기준) |

### 6-2. UIS

UIS로 보석을 사면 낱개로 들어오고 정리 때 주머니로 들어간다(UIS 변경 없음). 주머니 아이템은 UIS 목록에 나오면 안 되므로, UIS가 아이템 범위를 어떻게 정하는지 W2에서 확인해 제외한다(12단계 생성 상수면 12a단계가 추가한 주머니는 처음부터 밖).

## 7. 메뉴

- 꺼내기: 캠프 → 행동(`menu_camp_action`)과 도시 메뉴(`menu_town`)에 `쿠알리스 보석 꺼내기 (주머니 {n}개)` 선택지 → 작은 화면(숫자 상자, 최대 = min(주머니, 빈 칸), 확인·취소). 캠프 행동 메뉴는 항목이 많아 끝 항목이 잘리므로(W1 관찰) 위쪽에 넣는다.
- 정리 호출(A25): 1시간 단순 트리거, `qst_take`·`qst_give` 끝, `wse_savegame_loaded`·`game_start` 끝, 거래·전리품 화면을 여는 메뉴 머리 끝(2절 목록, W1b에서 확정).

## 8. 바꾸는 txt

| txt | 변경 |
| --- | --- |
| `item_kinds1.txt` | 끝에 `itm_qualis_pouch` 1개, 머리 개수 +1 |
| `scripts.txt` | 새 스크립트 7개 끝에, 원본 사용처 치환, `game_get_item_extra_text` 앞 분기, `game_start`·`wse_savegame_loaded` 끝에 `qst_init` |
| `menus.txt`·`conversation.txt`·`simple_triggers.txt`·`triggers.txt` | 원본 사용처 치환, 7절 메뉴 선택지·머리 호출 |
| `simple_triggers.txt` | 1시간 트리거 1개 끝에 |
| `presentations.txt` | 꺼내기 화면 `prsnt_qst_take_out` 끝에 |
| `variables.txt`·`quick_strings.txt` | 새 변수 3개, 문구 |
| `languages\*\item_kinds.csv` | 주머니 이름(한국어) |

생성기 `tools/wbmerge/qualis_stack.py`, 빌드 **12a단계**(UIS 12단계 뒤, OSO 12b단계 앞), `-NoQualisStack`로 생략. 시험 `tools/wbmerge/test_qualis_stack.py`.

## 9. W1 실측 결과 (수량 아이템 방식, 2026-11-28)

Velkaressia 세이브 `sg02` → 시험 세이브 `sg04`, 세션 「Pandol to Complete 기능 이관 검토」가 대행. 설치본 원복·해시 일치, 원본 세이브 무변경 확인.

| # | 결과 |
| --- | --- |
| 1 | 수량 저장·스크립트 읽기/쓰기는 동작(첫 칸 37로 설정 → `37 / 99`). 인벤토리·거래·전리품 화면과 정보창에 `n/99` 표시 없음(식량은 정보창에 `(50 / 50)`) |
| 2 | 판매가가 수량과 무관(수량 99·37·5 모두 24,900, 상인 쪽 수량 20 구매가 31,500) |
| 3 | `troop_add_item`은 99/99 새 칸, `troop_add_items 3`은 99/99 새 칸 3개. `troop_remove_item`은 수량과 무관하게 칸 하나 삭제. `store_item_kind_count`는 칸 수 |
| 4 | 전리품·인벤토리 화면에서 보석 칸을 겹쳐 놓아도 합쳐지지 않음 |
| 5 | 최대 수량 0일 때 기존 낱개 칸 모두 `0 / 0`, 최대 99로 바꾸면 같은 칸이 `99 / 99`로 읽힘(0 = 가득) |
| 6 | 정보창 무게는 수량과 무관하게 1.0 |

1·2 때문에 수량 아이템 방식은 버리고 주머니 방식(A26)으로 바꿨다. 주머니 방식은 원본 아이템을 바꾸지 않아 5번 문제도 없다.

## 10. 작업 순서

| 단계 | 내용 | 통과 조건 |
| --- | --- | --- |
| W1b | 게임 내 실측(설치본 사본에 임시 변경, 끝나면 되돌려 compare 0): ① `game_get_item_extra_text`로 주머니 정보창에 변수 값이 보이고 개수가 바뀌면 다음 정보창에 반영되는지 ② 값 0 아이템이 상인에게 0에 팔리는지(막을 수 없으면 정리 때 주머니 복원으로 충분한지) ③ 거래·전리품 화면 뒤 돌아오는 메뉴 목록 ④ 화면·미션 템플릿의 보석 사용 | 결과 기록. 설계와 다르면 사용자에게 다시 물음 |
| W2 | `qualis_stack.py`(아이템·변수·스크립트 7개·치환·간접 4곳·메뉴·화면·트리거), 치환되지 않은 플레이어 대상 보석 연산 0 검사 | 생성기 오류 없음, 남은 연산 0 |
| W3 | `test_qualis_stack.py`: 연산 해석기로 count·has·take(주머니 먼저·낱개 보충)·give·take_out(빈 칸 부족)·sync(흡수·kept 감소·주머니 1개 유지) | 전부 통과 |
| W4 | 빌드 12a단계·`-NoQualisStack`, `-Dst build\qst_full`, compare, 백업, 설치 | compare 0 |
| W5 | 게임 내 시험(11절, Velkaressia 세이브 사용, 원본 덮어쓰기 금지) | 전부 기대대로 |
| W6 | 문서(`games/mount-blade-warband.md`, HANDOFF), 커밋, `develop` 병합 | — |

## 11. 게임 내 시험

| 항목 | 기대 |
| --- | --- |
| 기존 세이브(Velkaressia, 낱개 보석 10개) 로드 | 낱개가 사라지고 주머니 1칸, 정보창 `보석 10개` |
| 치트로 보석 지급 | 주머니 개수 증가, 칸 수 그대로 |
| 마법 무기 교환·노도르 병사 교환 | 주머니에서 1개 줄고 원본과 같은 결과, 0개면 선택지 없음 |
| 전투 전리품·UIS로 보석 | 낱개로 들어왔다가 1시간 안에 또는 메뉴 복귀 때 주머니로 |
| 꺼내기 3개 → 상인에게 1개 판매 | 낱개 3칸 생김, 1개 30,000 기준 판매, 남은 2개는 주머니로 다시 들어가지 않음 |
| 꺼내 둔 낱개가 있을 때 보석 사용 | 주머니에서 먼저 줄어듦 |
| 주머니를 상인에게 팔거나 버림 | 개수 그대로, 정리 후 주머니 다시 생김 |
| 저장 → 로드 | 개수 유지 |

## 12. 위험

| 위험 | 대응 |
| --- | --- |
| 정보창 추가 문구가 갱신되지 않음(W1b ①) | 개수는 꺼내기 선택지 문구에도 표시하므로 기능은 유지, 사용자에게 알림 |
| 치환 누락(변수 아이템 연산) | 생성기가 남은 연산·변수 아이템 연산 목록을 출력, 0이 아니면 멈춤 |
| 다른 생성기(pandol·PCTF·UIS)가 보석을 새로 씀 | 12a단계가 12단계 출력 전체를 대상으로 치환 |
| 주머니가 동료·상인 인벤토리에 남음 | 값 0이라 경제 영향 없음, 플레이어 쪽은 정리 때 1개로 맞춤 |

## 출처

- 설치본 `item_kinds1.txt`·`scripts.txt`·`menus.txt`·`conversation.txt` 해석(2026-11-28)
- WSE2 SDK(게임 폴더 `WSE2 SDK\`): `header_operations_addon.py`, `header_items_addon.py`, `module_scripts_addon.py`
- W1 게임 내 실측(2026-11-28, 9절)
