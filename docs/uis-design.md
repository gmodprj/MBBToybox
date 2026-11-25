# Universal Item Shop(UIS) 설계 — 치트 없이 쓰는 전체 아이템 구매 창

Nov 25, 2026 · @claude

치트 모드의 `Find an item`(전 아이템을 거래 화면에서 실제 값을 치르고 사는 기능)을 치트를 켜지 않고 캠프에서 쓰게 하는 기능의 설계다. 외부 초안(ChatGPT 기획서·기술 설계서, 2026-11-25)을 이 저장소의 빌드 방식(컴파일 txt + 생성기)과 실측 결과에 맞춰 고쳤다. 핵심은 **치트 기능이 이미 엔진 거래 화면으로 '구매'를 하고 있어서, UIS는 목록을 고르는 화면만 새로 만들고 구매·가격·인벤토리 처리는 엔진에 맡긴다**는 것이다.

> 범위: **싱글 플레이 전용**(CLAUDE.md 3-1). 온라인·멀티플레이에서는 쓰지 않는다. 이 모듈은 개인용이며 재배포하지 않는다.

## 0. 초안 대비 바뀐 점

| 초안 | 이 설계 | 이유 |
| --- | --- | --- |
| Python 모듈 시스템 소스를 고쳐 재컴파일 | 컴파일 txt에 붙이는 **빌드 12단계 생성기** | PoP 소스 비공개, 디컴파일 왕복 미입증(HANDOFF 4절). PCTF·pandol 기능·Pendor Tweaks와 같은 방식 |
| 상세 정보·수량·구매 확인창·골드 차감을 직접 구현(방식 B) 또는 임시 거래 파티(방식 A) | **엔진 거래 화면 재사용**. 치트와 같은 `trp_find_item_cheat` 병종에 아이템을 채우고 `change_screen_trade` | 실측 결과 치트 기능은 파티가 아니라 병종 하나로 거래 화면을 연다(1절). 아이콘·능력치·가격·수량·골드·인벤토리 공간·Modifier 표시는 거래 화면이 이미 한다 |
| 전역 변수 `$g_uis_*` 18개 | **새 전역 변수 0개**. 화면 상태는 `trp_find_item_cheat`의 슬롯에 둔다 | 전역 변수는 세이브에 번호로 저장되어 순서가 바뀌면 기존 세이브가 깨진다(HANDOFF 4절). 레이아웃 파일 관리가 필요 없어진다 |
| 메뉴 ID `menu_camp`·`mno_camp_cheat_find_item`은 확인 필요 | 실측 완료(1절) | 설치된 Complete의 `menus.txt`·`scripts.txt`를 해석했다 |
| 캠프 메뉴 최상위에 항목 추가 | 캠프 → `행동`(`menu_camp_action`)에 추가 | PCTF와 같은 자리. 캠프 최상위는 넘침 미확인 항목이 있다(HANDOFF 5절) |
| 영문 화면(PENDOR ITEM ARCHIVE 등) | 한글 + ASCII 문구, 게임 버튼만 | 게임 글꼴 제약과 PCTF UI 규칙(HANDOFF 5-1 주의) |
| WSE2 비의존 | 이름 검색만 WSE2 연산(`str_contains`)에 의존 | 이 구성은 WSE2로만 실행한다. PCTF 검색도 같은 연산을 쓴다. WSE2 없이 실행하면 검색만 동작하지 않게 한다(7절) |

## 1. 기존 치트 기능 실측 (2026-11-25)

대상: 설치된 `Modules\Prophesy of Pendor Complete`(Warband 1.174 + PoP 3.9.5 통합, WSE2 x64). 해석 도구는 `tools/wbmerge`의 `wbfmt`·`pf_hooks.sym`.

### 1-1. 진입과 메뉴

- `menu_camp_cheat`의 옵션 `mno_camp_cheat_find_item`(`Find_an_item_...`)이 `jump_to_menu menu_cheat_find_item`만 한다. 치트 모드 검사는 캠프 메뉴의 `mno_camp_cheat` 조건에만 있고, `menu_cheat_find_item` 자체에는 없다.
- `menu_cheat_find_item`(플래그 4096)의 동작:

```text
메뉴 연산:  reg5 = $cheat_find_item_range_begin
            reg6 = min(begin + 96, itm 개수) - 1          # 문구 "Current item range: {reg5} to {reg6}"
옵션 next_range:   begin += 96, 끝을 넘으면 0 → 같은 메뉴로
옵션 choose_this:  troop_clear_inventory trp_find_item_cheat
                   for i in [begin, min(begin+96, itm 개수)): troop_add_items trp_find_item_cheat i 1
                   change_screen_trade trp_find_item_cheat
옵션 back:         jump_to_menu menu_camp
```

즉 **한 번에 96개**를 병종 `trp_find_item_cheat`(troops.txt 30번, 플래그 4112)의 인벤토리에 넣고 엔진 거래 화면을 연다. 구매·골드 차감·인벤토리 반영은 엔진이 한다.

### 1-2. 가격

엔진은 거래 화면에서 `game_get_item_buy_price_factor`의 결과를 가격 계수로 쓴다. Complete의 이 스크립트는 다음과 같다.

1. 기본 100에 `get_trade_penalty`(플레이어 거래 스킬)를 반영한다.
2. **`$g_encountered_party`가 마을·성·촌락 범위이고 아이템이 무역품(`itm_spice`~`itm_baggage_train`)이면 그 마을의 시세 슬롯을 쓴다.**
3. 끝에 Pendor Tweaks 구매 배율 `ptw_trade_price_pct`를 곱한다.

`game_event_buy_item`은 무역품을 사면 `$g_encountered_party` 마을의 시세 슬롯을 올린다.

→ 캠프에서 열면 `$g_encountered_party`에는 **마지막으로 만난 파티**가 남아 있다. 치트 기능은 그 값을 그대로 써서, 직전에 들른 마을의 무역품 시세가 적용되고 무역품을 사면 그 마을 시세가 오른다. UIS는 거래 화면을 여는 동안 이 값을 마을이 아닌 값으로 바꿨다가 돌아올 때 복원한다(4-3절).

### 1-3. 아이템 구성 (설치본 `item_kinds1.txt`)

| 항목 | 수 |
| --- | --- |
| 전체 | 2,834 |
| 유형별 | 몸통 817, 머리 599, 한손 223, 방패 218, 말 170, 폴암 149, 양손 137, 다리 120, 손 79, 활 71, 투척 63, 화살 50, 무역품 50, 책 32, 석궁 22, 볼트 16, 머스킷 9, 권총 6, 탄환 2, 없음 1(`itm_no_item`) |
| `itp_unique` | 416 |
| 이름에 `tutorial`·`practice` | 44 (PCTF 장비 후보에서도 뺀 것) |
| 가격 0 | 33 |

pandol 이관 아이템 중 30개(형태 전환용 무기, 책, 효과 없는 물품)는 상점에 나오지 않고 지금은 치트 메뉴로만 얻는다(이관 정리 문서). UIS를 만들면 이 30개를 정상 경로로 얻을 수 있게 된다.

### 1-4. 연산 확인 (`third_party/wreck/header_operations.py`)

| 연산 | 번호 | 비고 |
| --- | --- | --- |
| `troop_clear_inventory` | 1532 | |
| `troop_add_items` | 1535 | Modifier 없이 추가 |
| `troop_add_item` | 1530 | Modifier 지정 가능(P2) |
| `change_screen_trade` | 2042 | 병종을 상대로 거래 화면 |
| `item_get_type` | 1570 | |
| `item_has_property` | 2723 | `itp_unique` 등 |
| `str_store_item_name` | 2325 | |
| `str_contains` | 4201 | **WSE2 연산**, 대소문자 무시 인수 있음 |

## 2. 기준 정보

| 항목 | 내용 |
| --- | --- |
| 게임 | Mount & Blade: Warband 1.174 (Steam), WSE2 x64로 실행 |
| 모듈 | `Prophesy of Pendor Complete`(PoP 3.9.5 + Immersive 0.45b + Enhanced 1.0 + 트윅 + pandol 오버레이 + PCTF + pandol 기능 24 + Pendor Tweaks 29) |
| 기준일 | 2026-11-25 |
| 입력 | 빌드 11단계 출력(`build\tweaks_build` 또는 설치된 Complete와 같은 내용) |

## 3. 아키텍처

### 3-1. 빌드 위치

- 새 생성기 `tools/wbmerge/uis_patch.py`를 **빌드 12단계**로 붙인다. `build_complete.ps1`에 `-NoUis` 스위치를 추가하고, `-NoOverlay`이면 건너뛴다(9~11단계와 같은 규칙).
- 생성기는 txt만 쓴다: `menus`·`scripts`·`presentations`·`quick_strings`. 오버레이에는 넣지 않는다.
- 새 레코드는 **각 목록 끝에만** 붙인다. 기존 레코드는 `menu_camp_action`의 옵션 하나 추가만 바꾼다.
- 생성기는 입력에 이미 UIS가 있으면(`menu_uis_main` 존재) 멈춘다. `menu_camp_action` 옵션 수가 예상(현재 13)과 다르거나 `mno_action_retire`가 없으면 멈춘다(PCTF와 같은 방식).

### 3-2. 구성

```mermaid
flowchart LR
  A["캠프 - 행동"] --> B["menu_uis_main"]
  B -->|"상점 열기"| C["prsnt_uis_main<br/>분류·검색·쪽"]
  C -->|"거래 화면 열기"| D["script uis_fill<br/>현재 쪽 최대 96개를 채움"]
  D --> E["change_screen_trade<br/>trp_find_item_cheat"]
  E -->|"거래 종료"| B
  B -->|"메뉴 연산"| F["uis_after_trade<br/>시세 대상 복원·인벤토리·골드 정리"]
  B -->|"돌아가기"| A
```

| 레코드 | 종류 | 역할 |
| --- | --- | --- |
| `mno_action_uis` | 기존 `menu_camp_action`에 옵션 추가 | `전체 아이템 상점`으로 진입 |
| `menu_uis_main` | 새 메뉴 | 메뉴 연산에서 `uis_after_trade` 호출. 옵션: `상점 열기`, `돌아가기` |
| `prsnt_uis_main` | 새 Presentation | 분류·검색·쪽 선택, 결과 수와 현재 쪽의 이름 미리보기, `거래 화면 열기` |
| `uis_match` | 새 스크립트 | 아이템 하나가 현재 분류·검색 조건에 맞는지 |
| `uis_count` | 새 스크립트 | 조건에 맞는 아이템 수 |
| `uis_fill` | 새 스크립트 | 현재 쪽의 아이템을 `trp_find_item_cheat`에 채우고 시세 대상 바꿈 |
| `uis_after_trade` | 새 스크립트 | 거래 뒤 정리 |

거래 화면은 엔진이 메뉴 상태에서 열고 닫으므로, `change_screen_trade`는 Presentation 안이 아니라 **메뉴 옵션 결과**에서 부른다. Presentation의 `거래 화면 열기`는 슬롯에 '거래 요청'을 표시하고 화면을 닫고, `menu_uis_main`의 메뉴 연산이 그 표시를 보고 `uis_fill` → `change_screen_trade`를 한다. 이 방식이 동작하지 않으면(메뉴 연산 중 화면 전환 불가) `menu_uis_main`에 `거래 화면 열기` 옵션을 두어 사용자가 한 번 더 누르게 한다(P0 실측으로 결정).

## 4. 동작 설계

### 4-1. 목록 규칙

대상은 `itm_no_item`(0번)을 뺀 1번부터 끝까지. 기본 제외는 이름에 `tutorial`·`practice`가 든 44개(PCTF `excluded_ranges()`와 같은 기준, 생성기가 구간을 계산해 넣음). 고유·책·무역품·가격 0 아이템은 치트 기능처럼 모두 넣는다(6절 결정 필요 항목 참고).

분류(PCTF `EQ_GROUPS` 11개를 그대로 쓰고 3개를 더함):

| 번호 | 분류 | 아이템 유형 |
| --- | --- | --- |
| 0 | 전체 | 모든 유형 |
| 1 | 한손 무기 | 2 |
| 2 | 양손 무기 | 3 |
| 3 | 폴암 | 4 |
| 4 | 방패 | 7 |
| 5 | 활과 화살 | 8, 5 |
| 6 | 석궁과 볼트 | 9, 6 |
| 7 | 투척과 총기 | 10, 16, 17, 18 |
| 8 | 머리 | 12 |
| 9 | 몸통 | 13 |
| 10 | 손과 발 | 15, 14 |
| 11 | 말 | 1 |
| 12 | 무역품 | 11 |
| 13 | 책과 기타 | 20, 19, 그 밖 |

분류 외 필터: `고유 장비만`(`itp_unique`) 켜기/끄기(P1).

### 4-2. 화면 (`prsnt_uis_main`)

게임 버튼(`create_game_button_overlay`)만 쓰고 크기를 바꾸지 않는다. 문구는 한글과 ASCII만.

```text
+--------------------------------------------------------------+
| 전체 아이템 상점                          소지금 125430      |
| [분류 콤보: 전체 v]   [이름 상자........]  [이름 찾기] [지우기] |
| 결과 812개 · 쪽 3 / 9 (193~288번째)       [이전 쪽] [다음 쪽]  |
|--------------------------------------------------------------|
| 이 쪽의 아이템 (이름만, 최대 96개를 3열로)                    |
|  롱소드            기사의 투구          ...                   |
|  ...                                                          |
|--------------------------------------------------------------|
| 최근 결과: 거래 화면에서 산 물건은 바로 인벤토리에 들어갑니다 |
|                               [거래 화면 열기]   [닫기]       |
+--------------------------------------------------------------+
```

| 요소 | 동작 |
| --- | --- |
| 분류 콤보 | 바꾸면 쪽을 1로, 결과 수 다시 셈 |
| 이름 상자 + `이름 찾기` | 입력한 글자를 저장하고 `str_contains`(대소문자 무시)로 걸러 다시 셈. PCTF처럼 글자 입력 뒤 버튼을 눌러야 적용 |
| `지우기` | 검색어 비움 |
| `이전 쪽`·`다음 쪽` | 96개 단위. 끝에서 멈춤(돌지 않음) |
| 이름 미리보기 | 현재 쪽 아이템 이름을 텍스트로 표시. 길면 스크롤 영역(P1, MVP는 결과 수와 범위만) |
| `거래 화면 열기` | 결과가 0이면 비활성 안내. 아니면 거래 요청 표시 후 화면 닫기 |
| `닫기`·Esc | `menu_uis_main`으로 |

결과 수를 세는 순회(2,834개)는 **분류·검색·쪽이 바뀔 때만** 한다. `ti_on_presentation_run`에서 순회하지 않는다.

### 4-3. 거래 열기와 정리

`uis_fill`:

1. `troop_clear_inventory trp_find_item_cheat`, 병종 골드를 0으로.
2. 조건에 맞는 아이템을 순서대로 세어 (쪽-1)×96번째부터 최대 96개를 `troop_add_items … 1`로 넣는다.
3. `$g_encountered_party`를 슬롯에 저장하고, 마을 범위가 아닌 값(`p_main_party`)으로 바꾼다. 슬롯에 '복원 필요' 표시.
4. `change_screen_trade trp_find_item_cheat`.

`uis_after_trade`(`menu_uis_main` 메뉴 연산, 거래 화면에서 돌아올 때마다 실행):

1. '복원 필요' 표시가 있으면 `$g_encountered_party`를 저장값으로 되돌리고 표시를 지운다.
2. `trp_find_item_cheat` 인벤토리와 골드를 비운다(사용자가 거래 화면에서 판 물건과 병종이 받은 돈을 남기지 않음).

가격은 엔진 + `game_get_item_buy_price_factor`가 정하므로 **기존 상점과 같은 규칙**(거래 스킬, Modifier, Pendor Tweaks 구매 배율)이 그대로 적용된다. 무역품은 시세 대상이 마을이 아니어서 기본 가격으로 팔린다.

### 4-4. 화면 상태 저장 위치

새 전역 변수를 만들지 않는다. `trp_find_item_cheat`의 슬롯을 쓴다.

| 슬롯(제안) | 내용 |
| --- | --- |
| 0 | 분류 번호 |
| 1 | 쪽(1부터) |
| 2 | 결과 수 |
| 3 | 고유 장비만 (0/1) |
| 4 | 거래 요청 표시 |
| 5 | 시세 대상 복원 필요 |
| 6 | 저장한 `$g_encountered_party` |

검색어는 문자열 레지스터에 둔다(PCTF와 같은 방식, 세이브에 남지 않아도 된다). 슬롯 번호는 P0에서 `trp_find_item_cheat`의 기존 슬롯 사용처를 검색해 겹치지 않음을 확인한 뒤 확정한다. 이 병종은 치트 메뉴도 쓰지만 인벤토리만 쓰고 슬롯은 쓰지 않는다(P0에서 재확인).

## 5. 작업 순서

| 단계 | 내용 | 통과 조건 |
| --- | --- | --- |
| P0 | 슬롯·문자열 레지스터 사용처 검색, 메뉴 연산에서 `change_screen_trade` 가능 여부를 작은 시험 빌드로 실측, `p_main_party`로 바꾼 상태의 무역품 가격 확인 | 3-2절의 화면 전환 방식과 4-4절 슬롯 확정 |
| P1 | `uis_patch.py` MVP: 진입 옵션, `menu_uis_main`, 분류·쪽, `거래 화면 열기`, 정리 스크립트. `build_complete.ps1` 12단계와 `-NoUis` | 시험 빌드의 정적 검증 오류 0, `overlay.py compare`에서 바뀐 txt가 4개뿐 |
| P2 | 이름 검색(WSE2), 고유 장비만 필터, 이름 미리보기 | 검색 결과 수가 Python으로 센 값과 같음 |
| P3 | 설치(HANDOFF 2절 절차, 백업 `backup\uis_<단계>_<날짜>`)와 게임 내 시험(8절) | 8절 항목 통과 |
| P4(선택) | Modifier 골라 사기(`troop_add_item`의 modifier), 가격순 정렬 | 사용자 요청이 있을 때 |

시험 `tools/wbmerge/test_uis.py`: 생성기 출력이 항등(UIS 레코드를 빼면 입력과 같음), 기존 레코드 변경이 `menu_camp_action` 옵션 하나뿐, 분류별·검색 예시별 결과 수가 Python 계산과 같음, 연산 시그니처 검사.

## 6. 결정이 필요한 항목

| 항목 | 기본안 | 다른 안 |
| --- | --- | --- |
| 노출 범위 | 치트 기능과 같이 전 아이템(튜토리얼·연습 44개 제외) | 희귀 재고 정책(상인별 30% 재입고)을 지키려고 상점 품목 542개만, 또는 희귀·치트 전용 품목은 가격 배율을 더 높게 |
| 켜기·끄기 | 항상 보임 | pandol 기능처럼 설정 화면 토글(기본 꺼짐). 토글이면 전역 변수 1개가 필요해 `features_layout.json` 같은 고정 규칙을 따른다 |
| 가격 | 기존 상점과 같은 규칙(Pendor Tweaks 구매 배율 포함) | UIS 전용 배율 추가 |
| 무역품 시세 | 기본 가격(시세 대상을 마을 밖으로 바꿈) | 치트 기능처럼 직전 마을 시세 |

## 7. 작업 규칙

- 새 레코드는 목록 끝에만. 단순 트리거·전역 변수는 추가하지 않는다(4-4절).
- 엔진 콜백(`game_*`)을 바꾸지 않는다. 가격은 기존 스크립트를 그대로 쓴다.
- 이름 검색은 WSE2 연산이다. `str_contains`가 실패하는 환경(WSE2 없이 실행)에서는 '검색은 WSE2에서만 됩니다'를 표시하고 검색어를 무시한다. 나머지 기능은 기본 연산만 쓴다.
- 치트 메뉴의 `Find an item`은 그대로 둔다(같은 병종을 쓰지만 열 때마다 인벤토리를 비우므로 서로 간섭하지 않는다).
- 게임 조작 자동화와 세이브 규칙은 HANDOFF 5-1·5-3절을 따른다(`sg00` 사용 금지, 저장 시험은 `Save As` 빈 칸).

## 8. 시험 수용 기준

| 번호 | 시험 | 합격 조건 |
| --- | --- | --- |
| T1 | 치트 모드 끈 상태로 캠프 → 행동 → 전체 아이템 상점 | 진입, 스크립트 오류 0 |
| T2 | 분류 전체, 쪽 1에서 거래 화면 | 96개 표시, 1~96번 아이템과 같음 |
| T3 | 마지막 쪽 | 나머지 수만큼 표시, 다음 쪽에서 멈춤 |
| T4 | 분류별 결과 수 | `test_uis.py`의 Python 계산과 같음 |
| T5 | 구매 | 소지금이 거래 화면 표시 가격만큼 줄고 인벤토리에 들어감 |
| T6 | 소지금 부족 | 엔진이 막음 |
| T7 | 무역품 구매 직후 직전 마을 시세 | 바뀌지 않음, `$g_encountered_party` 복원 |
| T8 | 거래 화면에서 물건 판매 뒤 다시 열기 | 판 물건이 남지 않음 |
| T9 | Pendor Tweaks 구매 배율 200% | UIS 가격도 2배 |
| T10 | 이름 검색(한글 일부) | 결과 수가 시험 계산과 같음 |
| T11 | 구매 뒤 `Save As` 빈 칸 저장, 다시 불러오기 | 아이템·소지금 유지 |
| T12 | 치트 메뉴 `Find an item` | 기존 동작 그대로 |
| T13 | 일반 마을 상점 거래 | 기존 동작 그대로 |

## 9. 남은 확인 항목

- 메뉴 연산 안에서 `change_screen_trade`를 불러도 되는지(3-2절), 거래 화면에서 돌아올 때 메뉴 연산이 다시 실행되는지 — 치트 메뉴의 범위 문구가 돌아올 때 갱신되는 것으로 보아 실행될 것으로 추정(미확인).
- 병종 골드 0일 때 거래 화면에서 플레이어가 물건을 팔 수 있는지(미확인). 팔 수 있어도 4-3절 정리로 남는 것은 없다.
- `trp_find_item_cheat` 슬롯의 기존 사용처(P0).
- `str_store_item_name`이 한글 이름을 돌려주는지(PCTF 병종 이름 검색은 한글로 동작함).

## 출처

- 외부 초안: ChatGPT 공유 대화 「모드 기능 계획서」(기획서·PoP 3.9.5 기술 설계서), https://chatgpt.com/share/6b06392b-0c94-83ee-9135-f57a0b56a1dd (2026-11-25 열람)
- 실측: 설치된 `Prophesy of Pendor Complete`의 `menus.txt`(`menu_cheat_find_item`), `scripts.txt`(`game_get_item_buy_price_factor`, `game_event_buy_item`), `item_kinds1.txt`, `troops.txt` (2026-11-25)
- 연산 번호: `tools/wbmerge/third_party/wreck/header_operations.py`(Vetrogor/wreck `027c968`, MIT)
- 저장소 문서: `HANDOFF.md`, `docs/pendor-tweaks-design.md`, `tools/pctf/core_patch.py`(`EQ_GROUPS`, `excluded_ranges`, `menu_camp_action` 삽입)
