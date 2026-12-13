# Pendor Tweaks — 상세 설계서 (저장소 기준 개정판)

Nov 24, 2026 · @claude

외부 초안(`Pendor_Tweaks_상세설계서_구현착수문서.md` v1.0, 2026-11-24)을 이 저장소의 실제 빌드 구조와 `Prophesy of Pendor Complete` 실측 결과에 맞춰 고쳐 쓴 v2.0이다(v2.1: P0 결과와 PoP 원본 모드 설정 화면과의 겹침 반영, 14절. v2.2: 설정 22개 연결, 15절 — 4절의 '외부·미지원·UNVERIFIED' 판정 중 경험치·숙련도·레벨당 포인트·CKO 유지비·동료 수·포로 탈출은 15절이 대체한다). 초안이 "미확보"로 둔 자료는 모두 확보되어 있으므로, 이 판은 기능마다 **실측한 연결 지점**, 이미 있는 기능과의 **겹침**, **적용 가능한 방식**(인게임 / 외부 설정 / 미지원)을 정한다. 구현 결과는 14절(P0)·15절(연결표)에 있다. 4절의 판정은 개정 당시 기록이며, 그 뒤 구현으로 바뀐 항목은 15절이 우선한다.

---

## 0. 초안 대비 바뀐 점

| 초안(v1.0) | 이 판(v2.0) | 근거 |
| --- | --- | --- |
| PoP 파일·헤더·WSE2 SDK 미제공 | 모두 확보. 2절 | 설치 폴더·`third_party/wreck`·`WSE2 SDK` 확인 |
| `module_*.py`를 고쳐 컴파일 | **컴파일된 txt에 생성기로 붙이는 빌드 11단계** | 결정 기록: PoP 소스 비공개, 디컴파일 왕복 미입증(`HANDOFF.md` 6절 결정 기록. 옛 판에서는 4절) |
| `Camp → Pendor Tweaks` 새 캠프 메뉴 | 캠프 메뉴는 바꾸지 않고 **모드 설정 화면에 버튼 추가** | 캠프 메뉴 넘침 미확인(작성 당시 인계 문서 5절의 항목. 옛 판 `docs/archive/HANDOFF_2026-12-03.md` 5절), `pf_settings.py`와 같은 방식 |
| 설정 키 접두사 `pt_` | **`ptw_`** | `pt_`는 Warband의 party template 접두사(`pt_looters` 등). 기호 연산에서 이름 종류가 겹친다 |
| 저장 방식 미정 | 세이브의 **전역 변수**, 순서는 배치 파일로 고정 | 2026-11-24 실측(전역 변수는 번호로 저장) |
| 경험치 배율을 인게임 설정으로 | 전투 경험치는 **엔진 내부 + `module.ini`** → 외부 설정 전용 | 스크립트에 전투 경험치 경로 없음(4절) |
| 기존 기능과 겹침 검토 없음 | 기능별 겹침 열 추가(4절), 겹칠 때 규칙(8절) | pandol 기능 24개·PCTF·위키 트윅·Immersive |

## 1. 기준 정보

| 항목 | 값 | 확인 |
| --- | --- | --- |
| 게임 | Mount & Blade: Warband 1.174 (Steam) | `games/mount-blade-warband.md` |
| 실행 | WSE2 x64 **1.1.5.6** (`mb_warband_wse2_x64.exe` 파일 버전) | 2026-11-24 직접 확인 |
| 대상 모듈 | `Modules\Prophesy of Pendor Complete` (PoP 3.9.5 + Immersive 0.45b + Enhanced 1.0 + 위키 트윅 11 + pandol 한글화·아이템·기능 24 + PCTF) | `HANDOFF.md` 1절 |
| 빌드 | `tools\build_complete.ps1` 1~10단계, 재빌드 결과가 설치본과 파일 5,890개 바이트 일치(2026-11-24 19:07) | `HANDOFF.md` 1절 |
| 범위 | **싱글 플레이 전용**, 개인용(재배포 없음) | `CLAUDE.md` 3-1, `HANDOFF.md` 1절 |
| 기준일 | 2026-11-24 | — |

## 2. 확보 자료

| 자료 | 상태 | 위치 |
| --- | --- | --- |
| PoP 3.9.5 컴파일 txt | 확보·병합·색인 완료 | 설치 폴더, `build\src` |
| PoP Module System 원본 | **비공개** — 쓰지 않음 | — |
| Warband 연산 시그니처 | 확보 | `tools/wbmerge/third_party/wreck/header_*.py`(MIT, `027c968`) |
| WSE2 1.1.5.6 SDK | 확보 | `<게임>\WSE2 SDK\header_operations_addon.py`, `header_triggers_addon.py`, `module_scripts_addon.py` |
| 이름표·연산 해석 도구 | 있음 | `tools/wbmerge/symdecode.py`, `port_items.script_table()`, `pf_hooks.assemble()` |
| 시험 세이브 | `sg01`만 시험용. `sg00`은 실제 진행 세이브라 쓰지 않음 | 작성 당시 인계 문서 5-1절(옛 판 `docs/archive/HANDOFF_2026-12-03.md`). 지금의 세이브 규칙은 `HANDOFF.md` 4절 |

## 3. 아키텍처

### 3-1. 빌드 위치

`build_complete.ps1`에 **11단계(Pendor Tweaks)**를 더한다. 10단계(pandol 기능 이식) 출력이 입력이다.

```
… 8 오버레이 → 9 PCTF 생성기 → 10 pandol 기능 → 11 Pendor Tweaks → 최종 검증
```

- 생성기: `tools/wbmerge/ptw_tweaks.py`(신규). 정의 파일 `tools/wbmerge/tweaks.json`, 빌드 선택 `tweaks_selected.txt`, 배치 고정 `tweaks_layout.json`.
- 연산은 `pf_hooks.py`의 기호 표기(`'[!][or:]연산 인수…'`)와 `splice`·`add_script`·`simple_trigger`·`mission_trigger` 훅을 다시 쓴다. 다른 점은 **출발 모듈이 pandol이 아니라 대상(Complete) 자신**이라는 것이다(새 코드를 직접 쓰기 때문).
- `-NoTweaks` 스위치로 11단계를 끈다. 선택 목록이 비면 항등(출력 = 입력).
- 11단계가 바꾸는 txt는 9·10단계와 같이 **오버레이에 넣지 않는다**. Complete에서 직접 고치지 않고 생성기를 고친 뒤 다시 빌드한다(`HANDOFF.md` 2절).

### 3-2. 계층

| 층 | 구현 |
| --- | --- |
| 설정 화면 | 새 Presentation `prsnt_ptw_settings`. `prsnt_mod_options`의 아래쪽, `Pendor 기능` 버튼 옆에 진입 버튼 |
| 설정 값 | 새 전역 변수 `ptw_*`(목록 끝에 추가, `tweaks_layout.json`으로 순서 고정) |
| 검증·이전 | 새 스크립트 `ptw_validate`: 범위 밖 값 보정, 버전 기록. `game_start`(새 게임)와 `wse_savegame_loaded`(로드마다) 끝에 호출을 붙인다 |
| 적용 | 엔진 콜백·기존 스크립트의 **결과 직전 또는 끝**에 보정 블록 하나를 splice. 블록은 항상 `ptw_*` 값이 기본값이면 아무것도 하지 않는다 |
| 기록 | 생성기가 바꾼 레코드와 위치를 로그로 남기고, 시험이 원본 복원을 확인한다(`pf_hooks` 방식) |

## 4. 기능별 연결 지점 (실측)

표기: **확정**은 Complete의 `scripts.txt`를 해석해 위치를 확인한 것. **근사**는 메뉴·미션·대화 txt에서 연산 번호 토큰만 센 것(오탐 가능, 구현 전 해석 필요). **UNVERIFIED**는 지점을 찾지 못한 것으로, 코드에서 참조하지 않는다.

방식: **인게임** = 설정 화면에서 바꾸고 다음 계산부터 적용 / **외부** = `module.ini`를 바꾸고 게임 재시작 / **미지원** = 스크립트로 바꿀 경로 없음.

| 기능 | 실측 지점 | 방식 | 겹치는 기존 기능 | 적용 시점 |
| --- | --- | --- | --- | --- |
| 전투 경험치 배율 | 엔진 내부. `module.ini`의 `player_xp_multiplier = 2.5`, `hero_xp_multiplier = 2.5`, `regulars_xp_multiplier = 1.5`(주석상 Tweak 21f로 이미 상향) | 외부 | 위키 트윅 21f | 재시작 |
| 퀘스트 경험치 | 확정: `add_xp_as_reward`가 `finish_quest`, `finish_quest_simple`, `check_and_finish_active_army_quests_for_faction`. 근사: 대화 32곳·메뉴 2곳에서 직접 호출 | 인게임(부분) | — | 퀘스트 완료 |
| 레벨당 속성·스킬·무기 포인트 | `module.ini` `attribute_points_per_level = 1`, `skill_points_per_level = 1`, `weapon_points_per_level = 15`. WSE2 `troop_set_skill_points`는 있으나 레벨업 콜백 UNVERIFIED | 외부 | — | 재시작 |
| 숙련도 증가 | 엔진 내부(전투). 확정: 훈련장 `cf_training_ground_sub_routine_for_training_result`만 `troop_raise_proficiency` | 미지원(전투), 인게임(훈련장) | — | — |
| 부대 규모 | 확정: 엔진 콜백 `game_get_party_companion_limit`. `module.ini` `skill_leadership_bonus = 20` | 인게임 | — | 다음 계산 |
| 포로 수용량 | 확정: `game_get_party_prisoner_limit`. `module.ini` `skill_prisoner_management_bonus = 20` | 인게임 | — | 다음 계산 |
| 포로 가격·매각 | 확정: `game_get_prisoner_price`, `game_check_prisoner_can_be_sold` | 인게임 | pandol `lord_sell_prisoners`(영주 쪽, 다른 경로) | 다음 거래 |
| 포로 탈출·모집 확률 | UNVERIFIED(원본 경로 미추적) | — | pandol `prisoner_escape`, `auto_prisoners` | — |
| 모집 비용 | 확정: `game_get_join_cost`, `game_get_join_cost_selectable` | 인게임 | pandol `village_recruit`(마을 모집 메뉴·대화를 splice) | 다음 모집 |
| 마을 모집 인원 | 확정: `village_recruit_volunteers_recruit`, `cf_village_recruit_volunteers_cond` | 인게임 | **pandol `village_recruit`가 같은 흐름을 바꿈** — 켜짐/꺼짐 둘 다 시험 | 다음 갱신 |
| 승급 비용·경험치 | 확정: `game_get_upgrade_cost`, `game_get_upgrade_xp`, `game_get_upgrade_xp_freelancer` | 인게임 | **PCTF 생성기가 `game_get_upgrade_cost`를 바꿈** | 다음 승급 |
| 임금 | 확정: `game_get_total_wage`, `game_get_troop_wage` | 인게임 | — | 주간 정산 |
| 거래 가격 | 확정: `game_get_item_buy_price_factor`, `game_get_item_sell_price_factor` | 인게임 | 희귀 재고 가격(오버레이, 아이템 값 자체) | 다음 거래 |
| 사업 수익 | 확정: `process_player_enterprise` | 인게임 | — | 주간 정산 |
| 명성 | 확정: `change_troop_renown`, `calculate_renown_value`(후자는 `options_get_battle_size`를 읽음) | 인게임 | 전투 규모 변경과 상호작용 | 값 변경 |
| 명예 | 확정: `change_player_honor` | 인게임 | — | 값 변경 |
| 관계 | 확정: `change_player_relation_with_troop`·`_center`·`_faction`·`_faction_ex`, `troop_change_relation_with_troop` | 인게임 | **pandol `village_recruit`가 `change_player_relation_with_center`를 splice** | 값 변경 |
| 이동 속도 | 확정: `game_get_party_speed_multiplier` | 인게임 | **pandol `enemy_land_slow`가 이 콜백을 통째로 넣음**(`add_script`) | 다음 계산 |
| 스킬 보정 | 확정: `game_get_skill_modifier_for_troop` | 인게임 | **pandol `encumbrance` splice**, 아이템 소지 스킬 보너스 18개 | 다음 계산 |
| 플레이어·아군 피해 | Native `options_set_damage_to_player`/`_friends`(260~263). WSE2판은 선택 인수로 0~100% | 인게임 | — | 다음 전투 |
| 세부 피해 보정 | Native `ti_on_agent_hit`(미션 트리거). `module.ini` 갑옷·속도 계수 | 인게임(트리거) / 외부 | **아이템 전투 효과(`pp_item_hit_effects`, 미션 40개)**, pandol `fall_damage`·`blood_inc` | 다음 전투 |
| 전투 규모 | Native `options_get_battle_size`/`options_set_battle_size`(270·271). 근사: 미션 7·대화 2·메뉴 2·단순 트리거 1곳이 이미 `set` 호출. 확정: `setup_random_scene`·`calculate_renown_value`가 `get`. `module.ini` `battle_size_min = 100`, `battle_size_max = 530`. WSE2 SDK 헤더에 전투 규모 연산 없음 | **PoP 원본 설정에 있음**(상한은 외부) | PoP 모드 설정 `전장 크기`, 기존 `set` 호출 지점 | 다음 전투 |
| 증원 | 근사: `add_reinforcements_to_entry`가 미션 10·대화 4곳. 스크립트 0곳. `cf_reinforce_party`는 월드맵 부대 보충(전투 증원 아님) | **PoP 원본 설정에 있음** | PoP 모드 설정 `일반 전투 증원 횟수`·`공성전 증원 횟수` | 전투 중 |
| 전투 AI 수준 | Native `options_set_combat_ai`(265) | 인게임 | PoP 모드 설정 `향상된 기마 궁수 AI`·`진형 활성화`·`전장 패주 비활성화`, pandol `shooter_ai`·`lancer_shield_ai`·`weapon_exchange`, Immersive 명령 | 다음 전투 |
| 진형 AI | WSE2 `module_config.ini` `[BattleAi] bUseAdvancedFormation`(SDK 템플릿). Complete에는 `module_config.ini`가 없음 | 외부, 시험 필요 | 위와 같음 | 재시작 |
| 기사단 | 확정: `get_knighthood_order_info`, `change_rank_points_with_order`, `generate_minor_order_knight` | 조사 후 결정 | 위키 트윅 2q(기사단 승급 보상) | — |
| CKO(플레이어 기사단) 비용·유지비 | UNVERIFIED(코드 위치) | **PoP 원본 설정에 일부 있음** | PoP 모드 설정 `개인 기사단`: 18시간 훈련 능력치 상승 확률, 장비 비용, 장비 지급 시간 | — |
| Noldor | 확정: `spawn_noldor`, `noldor_setup_meet_lady`, `ip_noldor_grant`(Immersive) | 조사 후 결정 | Immersive | — |
| 동료 수 제한 | UNVERIFIED(`recruit_troop_as_companion`만 확인) | — | — | — |

### 조사 규칙

초안의 규칙 1~6을 그대로 둔다. 추가:

7. 엔진 콜백(`game_*`)은 이름으로 엔진이 부른다. 바꿀 때 이름을 바꾸지 않는다(`ptw_` 접두사를 붙이면 엔진이 못 찾음).
8. 겹침 열에 굵게 표시한 지점은 기존 생성기의 출력 위에 splice하므로, 기준 연산열(`anchor`)을 **10단계 출력 기준**으로 잡는다.
9. "근사" 지점은 `symdecode.py`로 해석해 확정한 뒤 표를 고친다.

## 5. 설정 데이터 모델

### 5-1. 원칙

- 새 전역 변수의 처음 값은 **0**이다(새 게임·기존 세이브 모두). 그래서 **0 = 원본 동작**이 되도록 값을 정의한다.
- 배율은 `100 = 1.0배`인 정수. 저장 값 0은 "설정 안 함"으로 읽고 100으로 다룬다.
- 확률·수량 보정도 0이 "원본 유지"가 되도록 증감량(가감)으로 둔다.

### 5-2. 키 (예시, P0에서 확정)

| 키 | 유형 | 저장 0의 뜻 | 범위 | 비고 |
| --- | --- | --- | --- | --- |
| `ptw_cfg_version` | 정수 | 미초기화 | 1~ | `ptw_validate`가 기록 |
| `ptw_quest_xp_pct` | 배율 | 100% | 10~1000 | P2 |
| `ptw_party_size_add` | 가감 | +0 | -50~+200 | P1, 상한은 게임 내 시험 후 |
| `ptw_prisoner_limit_add` | 가감 | +0 | -50~+200 | P1 |
| `ptw_join_cost_pct` | 배율 | 100% | 25~400 | P1 |
| `ptw_wage_pct` | 배율 | 100% | 25~400 | P1 |
| `ptw_prisoner_price_pct` | 배율 | 100% | 25~400 | P1 |
| `ptw_renown_pct` | 배율 | 100% | 10~500 | P2 |
| `ptw_battle_size` | 정수 | 엔진 옵션 그대로 | `battle_size_min`~`max` 대응 값 | P3, 다음 전투 |
| `ptw_preset` | 열거 | 사용자 지정 | 0~3 | 프리셋은 위 값을 한꺼번에 씀 |

## 6. 저장·로드

실측된 사실:

- 전역 변수는 세이브에 **번호로** 저장된다. 순서가 바뀌면 기존 세이브 값이 다른 변수로 읽힌다(2026-11-24). → `tweaks_layout.json`으로 고정하고, 새 변수는 `features_layout.json`이 고정한 pandol 변수 **뒤**에 붙인다.
- `wse_savegame_loaded`는 로드할 때마다 불린다. Complete에 이미 있으며(PCTF가 사용) 여기 끝에 `ptw_validate` 호출을 붙인다.
- WSE2에 `dict_save`/`dict_load_file`(WSE가 관리하는 폴더의 파일)이 있지만 **쓰지 않는다**. 설정은 세이브를 따라가게 한다.

절차:

1. 새 게임: `game_start` 끝에서 `ptw_validate` → `ptw_cfg_version` 기록.
2. 로드: `ptw_validate`가 범위 밖 값을 보정하고, 버전이 낮으면 이전 규칙을 적용.
3. 초기화: 카테고리별·전체 초기화는 `ptw_*` 변수만 0으로. 캠페인 상태는 건드리지 않는다.
4. 제거: 설치 전 백업 txt 34개로 되돌린다(17-7절 '설치·복구'). `tweaks_selected.txt`를 비우거나 `-NoTweaks`로 다시 빌드하는 방법은 2026-11-24 설계였고, 14단계 FIX-4가 들어온 뒤로는 지금 세이브와 함께 쓸 수 없다. 14단계가 기준선(`tools/wbmerge/var_baseline.txt`)의 `ptw_` 변수 80개를 최종 목록에서 찾지 못해 `FIX-4: 기준선 변수가 최종 목록에 없음`으로 멈추고, 멈추지 않더라도 표식 변수(1774번)와 15~18단계 변수 번호가 모두 당겨져 기존 세이브와 맞지 않는다. 선택이 비면 `build` 설정(스킬 최대 15)도 적용되지 않는다. `build_complete.ps1`은 `-NoTweaks`를 주면 빌드를 시작하기 전에 오류로 끝난다(2026-12-04, 알려진 한계 절).

## 7. 설정 화면

- 진입: 캠프 → `[펜도르의 예언] 모드 설정` → 아래 `Pendor Tweaks` 버튼 → `prsnt_ptw_settings`. **캠프 메뉴는 바꾸지 않는다.**
- 구성: 왼쪽 카테고리 목록(개요·부대·포로·경제·평판·퀘스트·전투·프리셋·초기화), 오른쪽에 항목별 이름 + 값 입력 + 적용 시점 표시.
- 값 입력 후보: `create_number_box_overlay`, `create_slider_overlay`, `create_combo_button_overlay`(모두 연산 표에 있음). **이 저장소에서 아직 써 본 적이 없어** P0에서 게임 내 입력·저장·재로드를 먼저 확인한다.
- 화면 문구 규칙: pandol 글꼴은 한글 완성형 2,350자 + ASCII만 지원. `→`·`…`·`—` 같은 기호를 쓰지 않는다(`pf_settings.font_ok()` 재사용).
- 적용 시점 표시: `즉시` / `다음 계산` / `다음 전투` / `재시작 필요(외부)`. 외부 항목은 화면에서 값을 바꾸지 않고 현재 `module.ini` 값과 안내만 보여 준다.

## 8. 기존 기능과 겹칠 때 규칙

1. **결과 마지막에 한 번만 보정한다.** 콜백이 `reg0`(또는 `set_trigger_result`)에 값을 남기는 지점 직전에 보정 블록을 넣어, pandol·PCTF가 계산한 값 위에 곱하거나 더한다.
2. 같은 레코드를 두 생성기가 바꾸면 `expect`로 10단계 출력 내용을 적어, 앞 단계가 바뀌면 11단계가 멈추게 한다.
3. 시험은 겹치는 pandol 기능을 **켜짐·꺼짐** 두 상태로 돌린다.
4. 같은 효과를 내는 기존 기능이 있으면(예: 위키 트윅 21f 경험치) 새로 만들지 않고 화면에 현재 값만 보여 준다.

## 9. 전투 규모

초안 8절의 원칙(엔진 설정 / 슬라이더 / 참가 병력 / 증원을 나눔, 다음 전투 적용)을 유지하고 실측을 더한다.

- 엔진 옵션은 Native `options_set_battle_size`로 바꿀 수 있다. 범위는 `module.ini`의 `battle_size_min = 100`~`battle_size_max = 530`.
- 상한 530을 넘기는 것은 `module.ini` 수정(외부·재시작)이며 성능 시험 없이 기본값으로 두지 않는다.
- Complete가 이미 미션·대화·메뉴에서 `options_set_battle_size`를 부른다(근사 12곳). 이 호출의 의도(예: 특수전에서 임시 변경 후 복구)를 해석하기 전에는 전투 규모 설정을 만들지 않는다.
- `calculate_renown_value`가 전투 규모를 읽으므로, 규모를 바꾸면 명성 보상이 달라진다. 화면에 함께 안내한다.

## 10. 개발 단계

| 단계 | 범위 | 완료 조건 |
| --- | --- | --- |
| P0 | 11단계 생성기 뼈대(`ptw_tweaks.py`, `-NoTweaks`, 항등 시험), 설정 화면, 변수·배치 고정, `ptw_validate`, 숫자 입력 위젯 확인 | 선택 비움 = 바이트 항등. 새 게임·`sg01` 로드에서 값 저장·재로드·범위 보정 확인 |
| P1 | 엔진 콜백형: 부대 규모, 포로 수용, 모집 비용, 임금, 포로 가격, 거래 가격 | 콜백 하나씩. 원본 대비 값(설정 0) 동일, 설정값 반영을 게임 화면에서 확인 |
| P2 | 스크립트형: 퀘스트 경험치(스크립트 3곳 + 대화 직접 호출 해석), 명성·명예·관계, 사업 | 중복 적용 없음, pandol `village_recruit` 켜짐·꺼짐 통과 |
| P3 | 전투: 플레이어·아군 피해 옵션. 전투 규모·증원 횟수는 PoP 원본 설정이 이미 있으므로 **만들지 않는다**(14절) | 야전·마을·공성·특수전 회귀, 아이템 전투 효과와 함께 동작 |
| P4 | PoP 특화: 원본 설정에 없는 기사단·CKO 항목(유지비 등)·Noldor만(먼저 UNVERIFIED 해소) | PoP 원본 기능 회귀 없음 |
| P5 | AI·진형(`options_set_combat_ai`, WSE2 `module_config.ini`)·`module.ini` 외부 항목 안내 | 성능·안정성 확인 |

각 단계 끝에 `HANDOFF.md`와 이 문서 4절 표를 갱신한다.

## 11. 작업 규칙

초안 11절 규칙을 유지하고, 이 저장소 규칙을 더한다.

- 실제 파일을 해석하기 전에 script·menu·slot·trigger ID를 추측하지 않는다. 미확인은 `UNVERIFIED`로 두고 코드에서 참조하지 않는다.
- 새 레코드(변수·스크립트·트리거·Presentation)는 **각 목록 끝에만** 붙인다. ID가 위치 기반이다.
- Complete의 txt를 직접 고치지 않는다. 생성기를 고친 뒤 `-Dst build\<폴더>`로 빌드 → `overlay.py compare` → 백업(`backup\ptw_<단계>_<날짜>`) → 바뀐 파일만 복사 → 다시 compare(`HANDOFF.md` 2절).
- 새 모듈 폴더를 만들지 않는다.
- 게임 파일을 바꾸기 전 게임이 꺼져 있는지 확인한다.
- 시험 세이브는 `sg01`만. 게임 내 확인은 에이전트가 직접 조작한다.
- 전투 인원·AI·특수 세력·CKO 변경은 시험 없이 기본으로 켜지 않는다. 모든 설정의 처음 값은 원본 동작이다.
- git: 작업 브랜치 → `develop` 병합까지(로컬 전용, 푸시·PR 없음).
- 완료 보고에 빌드 로그·바뀐 파일·시험 결과를 넣는다.

## 12. 시험 수용 기준

| 영역 | 시험 | 수용 기준 |
| --- | --- | --- |
| 빌드 | 11단계 포함 전체 빌드, 선택 비움 빌드 | 오류 0, 비움 = 10단계 출력과 바이트 같음 |
| 정적 | `validate.py`, 생성기 시험(`test_ptw_tweaks.py` 신규) | 오류 0, 바꾼 레코드 외 변경 0 |
| UI | 진입·복귀·값 변경·Esc·스크롤 | 입력·전환 정상, 글꼴 밖 문자 0 |
| 저장 | 값 변경 → 저장 → 재시작 → 로드 | 값 유지 |
| 이전 | `ptw_` 없는 기존 세이브 로드 | 모든 값이 원본 동작, `ptw_cfg_version` 기록 |
| 배치 | pandol 기능 일부를 뺀 빌드에서 기존 세이브 로드 | `ptw_*` 값이 밀리지 않음 |
| 겹침 | 겹치는 pandol 기능 켜짐·꺼짐 × 트윅 0·비0 | 중복 적용 없음 |
| 전투 | 야전·마을·공성·특수전 | 증원·피해 정상, 스크립트 오류 0 |
| 안정성 | 장시간 진행 | 크래시·세이브 손상 없음 |

## 13. 남은 확인 항목

2026-11-24에 적은 표다. 2026-12-04에 뒤 절(14~17절)의 결과로 닫힌 줄을 표시했다. 게임 안에서 아직 보지 못한 것의 모음은 18절이다.

| 항목 | 해소 방법 | 필요 단계 |
| --- | --- | --- |
| ~~숫자 입력 위젯의 게임 내 동작~~ | 해소(14절) | P0 |
| ~~새 게임 시작 때 `game_start` 초기화~~ | 해소: 새 게임 기본값을 게임에서 확인(`docs/archive/HANDOFF_2026-12-03.md` 5-3절 '게임 내 확인') | P1 |
| ~~`game_get_*` 콜백의 결과 반환 위치(`reg0` / `set_trigger_result`)~~ | 해소: 15절 구현(result 훅이 콜백 끝의 `set_trigger_result reg0` 바로 앞에서 보정) | P1 |
| ~~대화·메뉴의 `add_xp_as_reward` 직접 호출(근사 34곳)~~ | 대체: 호출을 하나씩 고치지 않고 시간 추적(`ptw_tick`, 15절 '플레이어 경험치 %')이 모든 출처의 증가분을 잡는다 | P2 |
| ~~기존 `options_set_battle_size` 호출 12곳의 의도~~ | 닫음: 전투 규모 설정을 만들지 않기로 했다(10절 P3, 14절, 16-6절) | P3 |
| ~~전투 증원 경로(`add_reinforcements_to_entry` 근사 14곳)~~ | 닫음: 증원 횟수는 PoP 원본 설정이 있어 만들지 않기로 했다(10절 P3, 14절) | P3 |
| ~~포로 탈출~~·포로 모집 확률 경로 | 포로 탈출은 해소(15절 `randomly_make_prisoner_heroes_escape_from_party`). 포로 모집 확률은 설정을 만들지 않았다(경로 추적도 하지 않음) | P1~P2 |
| ~~CKO 비용·유지비, 동료 수 제한~~ | 해소: 15절(CKO 유지비의 실체는 `trp_player_knight`·`trp_player_sergeant`의 주급 → `cko_wage_pct`, 동료 영입은 부대 한도 `game_get_party_companion_limit`을 쓴다. 장비 비용·지급 시간·훈련 확률은 PoP 원본 설정) | P4 |
| ~~레벨업 시점 콜백~~ | 대체: 콜백을 찾지 않고 시간 추적이 레벨 상승 수를 잰다(15절 '레벨당 포인트 가감') | 보류 |
| 캠프 메뉴 넘침 | 이 설계는 캠프 메뉴를 바꾸지 않으므로 무관 | — |

## 14. P0 결과 (2026-11-24)

| 항목 | 결과 |
| --- | --- |
| 구현 | `tools/wbmerge/ptw_tweaks.py`(11단계), `tweaks.json`(설정 6개, 모두 미연결), `tweaks_selected.txt`, `tweaks_layout.json`(`base` 1602), `build_complete.ps1` 11단계·`-NoTweaks` |
| 화면 | 7절 계획의 '왼쪽 카테고리 목록' 대신 한 화면에 묶음 제목 + 숫자 상자 목록(설정 수가 적어 단순화). 버튼은 모드 옵션 오른쪽 아래(800, 24) |
| 시험 | `test_ptw_tweaks.py` 통과(항등, 훅 외 기존 레코드 불변, `validate.py` 오류 0, 배치 4종, 검증·초기화 해석) |
| 빌드 | 전체 빌드(11단계 포함) 오류 0, 설치본과 차이는 txt 4개(`variables`·`quick_strings`·`scripts`·`presentations`)뿐. 설치 후 재비교 0 |
| 게임 내 | 숫자 상자의 화살표·직접 입력 동작, 다시 열기·`Save As` 저장·재로드 후 값 유지, `기본값으로`·Esc 정상, 기존 세이브 로드 시 기본값 주입 확인. 스크립트 오류 0, 정상 종료 |
| 새로 안 것 | PoP 원본 모드 설정 화면에 전장 크기·일반/공성 증원 횟수·기마 궁수 AI·궁수 재배정·적 점령 영지 주둔군·전장 패주 비활성화·진형, 개인 기사단(훈련 능력치 상승 확률·장비 비용·장비 지급 시간)이 이미 있다. 4절 표와 P3·P4 범위를 이에 맞춰 줄였다 |

## 15. 설정 연결 결과 (2026-11-24, 22개 + 15-2절 7개 = 29개)

범위는 사용자 지시로 초안 값의 ×100(배율 최솟값은 1, 저장 0이 '기본값'이라 0 아래로 못 내림). 모든 보정 블록은 try로 감싸 실패해도 원래 흐름을 막지 않는다.

입력 칸: 게임의 숫자 상자(`create_number_box_overlay`)는 네 자리까지만 보여 1만을 넘는 값은 뒤 네 자리만 보인다(`docs/oso/OSO_10_UI_UX.md` 2절 '숫자 입력', `docs/oso/OSO_13_IMPLEMENTATION_LOG.md`). 위 범위는 대부분 1만을 넘으므로, 2026-12-04(수정 지시서 1 PTW-C01)부터 범위가 -999~9999를 벗어나는 설정 31개는 숫자 상자 대신 글자 상자(너비 100, 높이 배율 1000)로 입력받는다(`ptw_tweaks.py` 머리말). 그 앞 빌드(`build\ps3`까지)에서는 1만 이상의 값이 화면에서 잘려 보였다.

| 묶음 | 설정(키) | 기본·범위 | 연결 방식 | 연결 지점 |
| --- | --- | --- | --- | --- |
| 부대 | 부대 규모 가감(party_size_add) | 0, -5000~20000 | result(하한 1) | `game_get_party_companion_limit`. 동료 영입(`hero_can_join`)도 이 한도를 쓴다 |
| 포로 | 포로 수용량 가감(prisoner_limit_add) | 0, -5000~20000 | result(하한 0) | `game_get_party_prisoner_limit` |
| 포로 | 포로 매각 가격 %(prisoner_price_pct) | 100, 1~40000 | result | `game_get_prisoner_price` |
| 포로 | 영주 포로 탈출 확률 %(prisoner_escape_pct) | 100, 1~40000 | param 2(천분율 확률), 내 부대·내 영지만 | `randomly_make_prisoner_heroes_escape_from_party`(단순 트리거 #55가 48시간마다 호출) |
| 경제 | 병사 모집 비용 %(join_cost_pct) | 100, 1~40000 | result + after 2곳 | `game_get_join_cost`(선택 모집·대화 14곳·pandol 신규 마을 모병이 함께 씀). pandol 신규 마을 모병이 꺼져 있으면 마을 모병은 1명 20디나르 고정이라 `menu_recruit_volunteers`(`assign :l4 20` 뒤, 표시)와 `village_recruit_volunteers_recruit`(`store_mul :l5 :l1 20` 뒤, 차감)도 보정 |
| 경제 | 부대 주급 합계 %(wage_pct) | 100, 1~40000 | result + before | `game_get_total_wage`(엔진만 호출: 부대 화면의 유지비)와 `prsnt_budget_report`의 본대 임금(`val_mul :l60 :l66` 앞, 실제로 나가는 돈). 2026-12-13까지는 앞의 것만 있어 지출에 걸리지 않았다(`docs/final2/fix/FIX_REPORT_8.md` Z1) |
| 경제 | 상점 구매·판매 가격 %(trade_price_pct, sell_price_pct) | 100, 1~20000 | result | `game_get_item_buy_price_factor`, `game_get_item_sell_price_factor` |
| 경제 | 사업 순이익 %(enterprise_pct) | 100, 1~40000 | before `assign reg0 :l15`, 이익일 때만 | `process_player_enterprise`(주간 예산 보고가 이 값으로 지급) |
| 기사단 | 개인 기사단 병사 주급 %(cko_wage_pct) | 100, 1~40000 | result, `trp_player_knight`·`trp_player_sergeant`만 | `game_get_troop_wage`. CKO 유지비의 실체는 이 두 병종의 주급. 장비 비용·지급 시간·훈련 확률은 PoP 원본 설정(`cko_*_var`) |
| 평판 | 명성 획득 %(renown_pct) | 100, 1~40000 | param 2, 플레이어·양수만 | `change_troop_renown` |
| 평판 | 명예 획득 %(honor_pct) | 100, 1~40000 | param 1, 양수만 | `change_player_honor` |
| 평판 | 관계 변화 %(relation_pct) | 100, 1~40000 | param 2, 오르내림 모두 | `change_player_relation_with_troop`·`_center`·`_faction`. 원본 `set_player_relation_with_faction`(관계를 목표값에 맞추는 스크립트)은 목표와 지금 값의 차이를 `change_player_relation_with_faction`에 넘기므로 배율이 100%가 아니면 목표값에 닿지 않는다. 그래서 그 호출 동안에는 배율을 끈다: 2026-12-01부터 18단계 DFES의 훅(`dfes_sites.py`, `docs/dfes/DFES_03_LOG.md`), 2026-12-04부터는 11단계 자체의 감싸는 훅 `guard`(`set_player_relation_with_faction`·`player_leave_faction`, 19절) |
| 퀘스트 | 퀘스트 경험치 %(quest_xp_pct) | 100, 1~40000 | before `add_xp_as_reward` | `finish_quest`(:l4), `finish_quest_simple`(:l2). 대화에서 직접 주는 경험치는 아래 '플레이어 경험치 %'가 잡는다 |
| 퀘스트 | 퀘스트 보상 금화 %(quest_gold_pct) | 100, 1~40000 | before `call_script troop_add_gold trp_player` | `finish_quest`(:l5), `finish_quest_simple`(:l3) |
| 성장 | 플레이어·동료·병사 경험치 %(player_xp_pct, hero_xp_pct, troop_xp_pct) | 100, 1~40000 | tick | `ptw_tick`이 매시간 경험치 증가분을 재서 (배율-100)%만큼 더 준다(영웅 `troop_get_xp`/`add_xp_to_troop`, 병사 스택 WSE2 `party_stack_get_experience`/`party_add_xp_to_stack`). 전투·퀘스트·훈련 등 모든 출처를 포함 |
| 성장 | 무기 숙련도 증가 %(prof_pct) | 100, 1~40000 | tick | 플레이어·동료의 숙련도 7종 증가분에 `troop_raise_proficiency_linear`. 직전 시간에 숙련 포인트를 배분했으면 그 시간은 보정하지 않음 |
| 성장 | 레벨당 속성·기술·무기 포인트 가감(attr/skill/weapon_points_add) | 0, -1~100 / -1~100 / -15~1500 | tick | 플레이어·동료의 레벨 상승 수 x 가감을 WSE2 `troop_get/set_*_points`로 미사용 포인트에 더함(0 미만은 0) |

### 15-2. 기본 부대 규모·부대 사기 (설정 7개 추가, 총 29개)

| 묶음 | 설정(키) | 기본·범위 | 연결 |
| --- | --- | --- | --- |
| 부대 | 기본 부대 규모(party_base) | 15, 1~1500 | `game_get_party_companion_limit`의 `assign :l1 15` 뒤에 설정 값으로 바꿈 |
| 부대 | 통솔 1레벨당 부대 규모(party_per_leadership) | 15, 1~1500 | 같은 스크립트 `val_mul :l2 15` 뒤 `÷15 ×값` |
| 부대 | 카리스마 1당 부대 규모(party_per_charisma) | 3, 1~300 | `val_mul :l3 3` 뒤 `÷3 ×값` |
| 부대 | 명성 몇당 부대 1명(party_renown_div) | 20, 1~2000 | `store_div :l5 :l4 20` 뒤 다시 나눔 |
| 사기 | 부대 사기 가감(morale_add) | 0, -100~100 | `get_player_party_morale_values`의 `val_clamp :l7 0 100` 직전(목표 사기는 0~100으로 잘림) |
| 사기 | 부대 인원에 따른 사기 감소 %(morale_size_pct) | 100, 1~40000 | 같은 스크립트에서 인원 수를 사기 보정값에 넣기 직전 |
| 사기 | 통솔에 따른 사기 보너스 %(morale_leadership_pct) | 100, 1~40000 | 통솔 보너스를 목표 사기에 넣은 직후 |

게임 내 시험(2026-11-24 21:09~21:12, `sg01` 저장 안 함): 부대 한도 915 → 기본 100으로 1000(= 100 + 통솔 10x15 + 카리스마 250x3), 사기 보고서 부대 규모 -24 → -48(200%), 목표 사기 합계 99 → 21(통솔 10%·가감 -20 반영, 계산값과 일치). 사기 보고서의 '지도력' 줄은 표시용 전역 변수라 원래 값(+150)으로 보인다. 숫자 상자는 '-'를 직접 입력할 수 없어 음수는 아래 화살표로 넣는다.

목표 사기 = 50 + 통솔 x15(자기 왕국 왕이면 x18) − 부대 인원 + 식량 종류 보너스 − 식량 없음 30 − 체불 벌점, 0~100으로 자름. 기존 '부대 규모 가감'은 이 계산이 끝난 결과에 더한다. 훅 종류에 custom(보정 연산 직접 기술, `$V` = 설정 변수)과 kind val(원래 상수를 바꾸는 절대값)을 추가했다.

### 15-1. 최대값 (빌드 설정)

| 항목 | 정해지는 곳 | 트윅 | 근거 |
| --- | --- | --- | --- |
| 기술 최대 레벨(게임 내 확인: 강인함 10→11. 강제 시험 2026-11-24 21:19: WSE2 `troop_set_skill`로 지도력·강인함·타격술·상술을 100으로 넣으면 화면 15, 부대 한도 계산도 지도력 15(990 = 15 + 15x15 + 750), 저장·재로드 후에도 15 — 엔진 상한 15 실측) | `skills.txt` 각 스킬 넷째 필드(전부 10) | `tweaks.json`의 `build.skill_max`(현재 **15**). 11단계가 예약 스킬을 뺀 24개 스킬에 쓴다 | `troops.txt`가 스킬을 4비트씩(정수 하나에 8개) 저장하므로 엔진 한계는 15 |
| 기술 1레벨당 필요 속성 | `module.ini` `attribute_required_per_skill_level = 3` | `build.attribute_required_per_skill_level`(현재 3, 1~20) | 엔진이 로드 때 읽음 |
| 무기 숙련도 상한 | 엔진: 무기 숙련(Weapon Master) 레벨에 따라 60 + 40 x 레벨(10에서 420) | 스킬 최대 15로 무기 숙련 15 → 660 예상(게임 내 확인 전). 시간 추적의 숙련도 보정은 `troop_raise_proficiency_linear`라 이 상한을 무시 | `skills.txt` 무기 숙련 설명, Native 헤더 주석 |
| 속성 최대값 | 엔진 상한 없음(정수 저장) | 불필요 | `troops.txt` 속성은 일반 정수, 2026-11-23 힘 435 캐릭터가 동작 |

이 값들은 모듈을 불러올 때 읽혀서 게임 안에서 바꿀 수 없다. 설정 화면 맨 아래 '최대값 (빌드 설정)' 묶음에 현재 값과 바꾸는 방법을 보여 준다. `module.ini`는 11단계 생성기가 입력 모듈의 것을 고쳐 쓰고 `build_complete.ps1`이 함께 복사한다. 참고: `module.ini`의 `base_companion_limit = 20`은 `game_get_party_companion_limit` 스크립트가 있으면 쓰이지 않는다(부대 규모 가감이 담당).

시간 추적의 기준값은 병종 슬롯 180(경험치), 181(레벨), 182~188(숙련도 7종), 189(미사용 숙련 포인트)에 '값+1'로 둔다(0 = 아직 기준 없음 → 처음 1시간은 기준만 잡음). 호출 위치는 매시간 단순 트리거 #2의 맨 앞이라 단순 트리거 수·순서가 바뀌지 않는다.

게임 내 시험(2026-11-24 20:40~20:54): 22행 화면·입력, 새 설정 기본값 주입, 마을 모병 50% → 120→60디나르(표시·차감), 약 1주일 시간 경과 동안 `ptw_tick` 스크립트 오류 0. 처음 시험에서 마을 모병 비용이 안 바뀌어 고정 20디나르 경로를 찾아 after 훅(메뉴 대상 포함)을 추가했다.

남은 확인(2026-11-24 당시. 지금 목록은 18절): 경험치를 실제로 얻는 전투 승리 뒤 성장 배율 반영(자동 진행 전투에서 적 피해 0이라 경험치가 생기지 않았다), 100% 미만 경험치(엔진의 음수 경험치 추가 처리), 평판·퀘스트·사업·기사단 주급·포로 탈출의 게임 내 수치.

## 16. 추가 후보 검토 (2026-11-26, 사용자 지시: 전투 투입 병사 최대수, 영지 수입·지출 최대값, 그 밖의 대상)

조사 대상은 설치본 `Modules\Prophesy of Pendor Complete`(`build\uifiles_full`)의 `scripts.txt`·`simple_triggers.txt`·`presentations.txt`를 해석한 결과다. 슬롯 번호는 설치본 실측(`slot` 이름표가 없어 숫자로 적음). 구현은 아직 하지 않았다.

### 16-1. 전투에 한 번에 투입하는 병사 최대수

| 사실 | 근거 |
| --- | --- |
| **2026-11-26 실측: WSE2 실행에서는 옵션 화면 Battle Size가 `module.ini` 상한과 무관하게 9100까지(숫자 칸 입력 가능). 아래 `module.ini` 설명은 원본 Warband 기준** | 게임 옵션 화면 |
| 한 번에 투입되는 병사 수는 엔진 **전투 규모**다. 게임 옵션 슬라이더 값 0~1000이 `module.ini`의 `battle_size_min = 100` ~ `battle_size_max = 530`에 대응한다 | Native 헤더 `options_get/set_battle_size` 설명("슬라이더 값 0..1000, 전투 규모 자체가 아님"), 설치본 `module.ini` |
| PoP 모드 설정의 `전장 크기`(`bf_size_option`)는 병사 수가 아니라 **장면 넓이**(840x840m·550x550m·240x240m·Adaptive)다 | `prsnt_mod_options` 콤보 항목, `setup_random_scene` |
| 스크립트로 바꿀 수 있는 것은 슬라이더 값뿐이라, 게임 안 설정은 기존 옵션 슬라이더와 같은 일을 한다. **상한 530을 올리려면 `module.ini`(로드 때 읽힘)를 바꿔야 한다** | 위 |
| `calculate_renown_value`가 슬라이더 값을 읽어 명성 보상 상한에 쓴다(상한을 올려도 슬라이더 값 기준이라 계산식은 그대로) | 설치본 해석 |
| 엔진·WSE2의 실제 한계(에이전트 수)는 **미확인**. WSE2 SDK에 전투 규모 설정·연산이 없다. 커뮤니티 자료는 1,000명까지 쓰는 도구와 600명 패치를 언급하지만 공식 문서가 아니다 | WSE2 SDK, 아래 출처 |

제안: `tweaks.json`의 `build`에 `battle_size_max`(필요하면 `battle_size_min`)를 추가해 11단계가 `module.ini`에 쓰게 한다(스킬 최대와 같은 방식, 설정 화면 '최대값 (빌드 설정)'에 표시). 값은 게임 내 대규모 전투에서 실제 병사 수·프레임을 재고 정한다(시험 전 기본값은 530 유지). 게임 안 숫자 상자는 옵션 슬라이더와 중복이라 만들지 않는다.

### 16-2. 도시·성채·마을 수입

| 경로 | 실측 지점 | 상한·배율 |
| --- | --- | --- |
| 임대료 적립(모든 영주) | 단순 트리거 #51(매일): 마을 600 + 기본 수입 x4, 성 600 + x6, 도시 1200 + x3, 여기에 (80 + 번영도)/480. 플레이어 영지는 캠페인 AI 난이도로 x3/4·x1·x4/3. 마을 몫은 소속 성에도 더함. 파티 슬롯 47 | 상한 없음 |
| 관세 적립 | `do_merchant_town_trade`(상단), 단순 트리거 #61(마을 농부): 교역량 x 번영도/400/10(마을은 /20). 파티 슬롯 48 | 상한 없음 |
| 기본 수입(건물) | `center_base_income_change`: 시장 +50, 조합 +50, 와이너리 +50 등. 파티 슬롯 290 | — |
| **플레이어 수령** | `prsnt_budget_report`(주간 예산 보고서): 영지마다 슬롯 47 + 번영도 보너스((번영도-20)²/6, 성·마을은 /2) + 슬롯 48. `g_apply_budget_report_to_gold` = 1일 때 소지금에 반영하고 슬롯을 0으로 | — |
| **영지 수 초과 감액(수입의 최대값 역할)** | 같은 화면: 영지 점수(도시 2, 성·마을 1)가 캠페인 AI별 기준(쉬움 8·보통 10·어려움 12)을 넘으면 초과 1점마다 4·3·2% 감액, **최대 65%**(`val_min 65`) | 기준·점당 %·최대 65% |
| AI 영주 | 단순 트리거 #52가 슬롯 47·48을 영주 재산(병종 슬롯 11)으로 옮김 | 플레이어와 별개 |

### 16-3. 영지 지출

| 경로 | 실측 지점 | 배율 |
| --- | --- | --- |
| 주둔군 임금 | `prsnt_budget_report`: 플레이어 소유 도시·성 주둔군은 병종별 `game_get_troop_wage` x 인원의 **1/2**, 배우자 영지 1/4, 특수 거점(옛 폐허·뱀 요새) 3/4 + 500, 플레이어 기사단 1.2배 | `wage_pct`는 본대만 바꾸고 주둔군 계산에는 들어가지 않는다 |
| 본대 임금 | `prsnt_budget_report`: 병종별 `game_get_troop_wage` x 인원의 합 x (14 - 이번 주 반일 지급 수)/14. `game_get_total_wage`를 부르지 않는다(2026-12-13 정정) | `wage_pct`(같은 화면의 훅) |
| 밀린 임금 | `g_player_debt_to_party_members` | — |

### 16-4. 그 밖의 후보

| 후보 | 실측 지점 | 훅 | 겹침 |
| --- | --- | --- | --- |
| 전리품 양 | `party_calculate_loot`: 약탈 확률 = 10x3 x 기여도 x 약탈 스킬 보정(스킬은 14에서 자름) / 40 / 몫 | script(after, 계산 직후 지역 변수 보정) | pandol `auto_loot`·`pf_loot_the_best_weapons_for_troop` |
| 영주 몸값 | `calculate_ransom_amount_for_troop` 결과 reg0 | script result | 기존 `prisoner_price_pct`(일반 포로 판매)와 별개 |
| 번영도 변화량 | `change_center_prosperity` 둘째 인수 | script param | — |
| 식량 저장 한도 | `center_get_food_store_limit`: 도시 10000, 마을 350 | script result | — |
| 지도 이동 속도 | `game_get_party_speed_multiplier` 결과 | script result | **pandol `enemy_land_slow`** |
| 마을 지원병 수 | `update_volunteer_troops_in_village` | script | **pandol `village_recruit`** |
| AI 영주 주간 수입 | `calculate_hero_weekly_income_and_party_wage`(기본 1000) | script | 난이도 성격, 플레이어 수입과 별개 |

### 16-6. 구현 결과 (2026-11-26, 사용자 지시: 제안 순서대로 전부, 전투 규모는 실측 뒤 제외)

| 키 | 이름 | 종류·기본·범위 | 지점 |
| --- | --- | --- | --- |
| `rent_pct` | 직할 영지 임대료 수입 %(번영 보너스 포함) | pct 100, 1~40000 | `prsnt_budget_report` -60, `val_add :l52 :l69` 뒤 |
| `tariff_pct` | 직할 영지 관세 수입 % | pct 100, 1~40000 | 같은 화면, `party_get_slot :l53 :l7 48` 뒤 |
| `fief_limit_add` | 영지 수 감액 기준 가감 | add 0, 0~500 | 같은 화면, `store_mul :l23 27 :l3` 뒤에 기준 :l1에 더함(감액 줄 자리 계산 뒤라 기준을 올리면 빈 줄 하나가 남을 수 있음) |
| `fief_penalty_max` | 영지 수 초과 감액 최대 %(원본 65) | val 65, 1~65 | 같은 화면, `val_mul :l56 :l2` 뒤 `val_min` (원본 65 상한은 그대로) |
| `garrison_wage_pct` | 직할 영지 주둔군 임금 %(원본 50) | val 50, 1~40000 | 같은 화면, `val_div :l60 2` 앞에서 x값/50 |
| `loot_pct` | 전리품 양 % | pct 100 | `party_calculate_loot`, `val_div :l15 :l1` 뒤 |
| `ransom_pct` | 영주 몸값 % | pct 100 | `calculate_ransom_amount_for_troop`, `assign reg0 :l8` 뒤 |
| `prosperity_pct` | 번영도 변화량 % | pct 100 | `change_center_prosperity` 둘째 인수(1 단위 변화는 100% 미만에서 0이 될 수 있음) |
| `food_limit_pct` | 영지 식량 저장 한도 % | pct 100 | `center_get_food_store_limit`, `assign reg0 :l1` 뒤 |

- 생성기: `ptw_tweaks.py`에 Presentation 대상 훅(`prsnt`, `trigger` 기본 -60, before·after만)을 더했다. 시험 `test_ptw_tweaks.py`는 화면 보정 블록 제거 시 원본 복원, 다른 트리거 불변, 직접 쓴 보정 블록 해석(6단계)을 검사한다.
- 변수는 `tweaks_layout.json` 끝에 18개 추가(기존 세이브 값 위치 불변).
- 게임 내 확인(2026-11-26): 설정 화면 새 묶음 2개·9행, 예산 보고서에 임시로 도시 6곳을 플레이어 소유(임대료 1000·관세 500)로 넣어 기본값 4650/500/-2369 → 임대료·관세 200%, 주둔군 100%에서 9300/1000/-4739. 임시 연산은 시험 뒤 빌드 결과로 되돌리고 compare 차이 0 확인. 세이브 불변.
- 전투 규모: 시험으로 `build.battle_size_max = 1000`을 `module.ini`에 넣었으나 WSE2 옵션 화면은 숫자 칸 1200을 받고 슬라이더 끝이 9100이었다. `module.ini` 상한이 WSE2 실행에 쓰이지 않으므로 빌드 설정을 뺐다(530 원복). 병사 수는 게임 옵션 Battle Size로 바꾼다. 9100 근처의 실제 전투 성능은 미확인.
- 미확인(2026-11-26 당시. 지금 목록은 18절): 영지 수 초과 감액(시험한 12점이 어려움 기준 12점을 넘지 않아 감액 줄 없음), 전리품·몸값·번영도·식량 한도의 게임 내 수치.

### 16-5. 구현 방식과 우선순위(제안)

1. **전투 규모 상한**: `build.battle_size_max`(빌드 설정). 생성기 변경은 `module.ini` 한 줄. 게임 내 대규모 전투 시험이 필수.
2. **영지 수입 배율 3종**: 임대료 %, 관세 %, 영지 수 초과 감액 최대 %(0이면 감액 없음, 기본 65)와 기준 가감. 지점이 Presentation(`prsnt_budget_report`)이라 **`ptw_tweaks.py`에 presentation 대상 훅(anchor 앞뒤 삽입)을 추가**해야 한다(지금은 script·menu만). 표시와 실제 지급이 같은 계산을 쓰므로 한 곳만 고치면 둘 다 맞는다.
3. **주둔군 임금 %**: 같은 화면의 1/2 계산 뒤 보정(기본 50% = 원본).
4. 전리품·몸값·번영도 변화·식량 한도: script 훅으로 바로 가능.
5. 이동 속도·지원병 수: pandol 기능과 겹쳐 켜짐·꺼짐 양쪽 시험이 필요해 뒤로 미룬다.

변수는 `tweaks_layout.json` 끝에 붙여 기존 세이브 값 위치를 지킨다(5-1·6절 원칙).

출처(16절 추가): [Raiderking — 전투 규모 늘리기](https://raiderking.com/mount-and-blade-warband-how-to-increase-battle-size/), [ModDB — 600 battle size patch](https://www.ModDB.com/games/mount-blade-warband/addons/600-battle-size-patch-for-bannerpage), [Warband battle size changer](https://sourceforge.net/app/warband-battle-size-changer/), [Warband Script Enhancer 2 포럼](https://forums.taleworlds.com/index.php/topic,384882.0.html) (모두 커뮤니티 자료, 2026-11-26 검색).

## 17. 영지 건설 시간·기사단 요새 재건 기간 (2026-11-28 설계, 2026-11-29 구현·설치)

사용자 지시(2026-11-28): (1) 도시·성·마을 건설물의 건설 시간 배율, (2) 기사단 요새 재건 기간(기본 2개월)을 1일~2개월로 조절. 아래 지점은 설치본 `Modules\Prophesy of Pendor Complete`(`build\iphead_full`)를 `pf_hooks.Module`로 해석한 결과다. 작업 순서는 `docs/ptw-build-time-plan.md`.

### 17-1. 건설 시간 — 실측

| 단계 | 지점 | 내용 |
| --- | --- | --- |
| 기본 비용 | `get_improvement_details`(param 1 건물, param 2 영지) | 건물마다 `reg10`(예: 시장 10000, 대성당 20000), 끝에서 x80/100. 영지 종류는 파티 슬롯 0: 4 마을, 2 성, 그 밖(3) 도시 |
| 일수 계산·표시 | `menu_center_improve` 자기 조건 블록(머리) | `:l0` = 비용, 레벨 2 이상이면 x레벨/10(`reg7` 수리 여부) → 영지 관리인(파티 슬롯 293)의 공학 스킬로 x(20-공학)/20 → **`:l5` = 비용/300 + 3, x67/80** → `assign reg5 :l0`(비용), **`assign reg6 :l5`(일수, 화면 `{reg6} days`)** |
| 시작 | 같은 메뉴 `mno_improve_cont` 결과 | 소지금 차감, 파티 슬롯 124 = 건물, `store_mul :l1 reg6 24` + 현재 시각 → 슬롯 125 = 끝나는 시각(시간) |
| 진행 표시 | `menu_center_manage` 머리 | (슬롯 125 - 현재 시각)/24, 최소 1일 |
| 완료 | 단순 트리거 #76(12시간마다) | `p_town_1`~`p_salt_mine` 전체, 현재 시각 >= 슬롯 125면 수입 반영·슬롯 124 = 0·완료 메시지(플레이어 영지만) |
| 다른 시작 경로 | 슬롯 125를 쓰는 곳은 위 결과 하나뿐(스크립트·메뉴·단순 트리거·트리거·대화 전수 검색) | AI 영주의 건설 경로 없음. Enhanced의 원격 영지 개선 진입 대화는 통합 때 제외(4절 결정). `features.json`(pandol 기능)에 이 메뉴를 건드리는 정의 없음 |

결론: 일수는 메뉴 머리의 `:l5` 한 곳에서 정해지고, 표시(`reg6`)·실제 끝나는 시각(결과의 `reg6 x 24`)·진행 표시가 모두 이 값을 따른다. **`assign reg6 :l5` 직전에 `:l5`를 보정하면 표시와 실제가 함께 맞는다.**

### 17-2. 건설 시간 — 설정

| 키 | 이름(화면) | 종류·기본·범위 | 훅 |
| --- | --- | --- | --- |
| `build_time_town_pct` | 도시 건설 시간 % | pct 100, 1~40000 | `menu_center_improve` before `assign reg6 :l5`, when `party_slot_eq g_encountered_party 0 3` |
| `build_time_castle_pct` | 성 건설 시간 % | pct 100, 1~40000 | 같은 곳, when `!party_slot_eq g_encountered_party 0 3`·`!party_slot_eq g_encountered_party 0 4`(원본 `menu_center_manage`처럼 도시·마을이 아니면 성) |
| `build_time_village_pct` | 마을 건설 시간 % | pct 100, 1~40000 | 같은 곳, when `party_slot_eq g_encountered_party 0 4` |

- 보정 연산(custom): `gt $V 0`, `!eq $V 100`, `val_mul :l5 $V`, `val_add :l5 99`, `val_div :l5 100`, `val_max :l5 1` — **올림, 최소 1일**. 최소 1일인 까닭: 완료 판정이 12시간마다라 하루보다 짧은 단위는 의미가 없고, 0일은 화면 문구(`0 days`)가 어색하다.
- 묶음 `영지 건설`(새 cat). 적용 시점 `새 건설부터`. **이미 진행 중인 건설은 끝나는 시각이 저장되어 있어 바뀌지 않는다.**
- 하나의 공통 배율 대신 3개로 나눈 까닭: 요청 문구가 도시·성·마을을 나눠 적었고, 같은 지점에 조건만 다르게 3번 넣으면 되어 비용 차이가 없다. 셋을 같은 값으로 두면 공통 배율과 같다.
- 메뉴 훅은 이미 있다(`menu` 대상, 자기 조건 블록만). 같은 기준 연산에 before 훅 3개를 넣어도 넣은 블록에 기준 연산이 없어 유일성 검사가 유지된다. **생성기 변경 없음.**
- 비용(`reg5`)은 건드리지 않는다. 공학 스킬이 일수를 줄이는 원래 계산은 그대로이고, 배율은 그 결과에 곱한다.

### 17-3. 기사단 요새 재건 — 실측

| 단계 | 지점 | 내용 |
| --- | --- | --- |
| 계기 | 대화 `dlga_start:close_window.67`(기사단장 추대: 뱀 요새를 점령한 뒤 기사단에 보고, `qst_order_grandmaster` 슬롯 11 = 6) | 대사 끝에 '약 2개월 뒤 완공'. 결과에서 **`assign order_stronghold_upgrade_days 60`**, 요새 병력 배치 |
| 진행 | 단순 트리거 #90(24시간마다) 첫 try | 퀘스트 슬롯 11 = 6이고 `gt order_stronghold_upgrade_days 0`이면 하루 빼고, 0이 되면 `p_snake_stronghold` 장면을 `scn_order_stronghold_exterior`·`scn_castle_6_interior`로, 메시지 `Your Order Stronghold has been fully rebuilt!`·종소리 |
| 표시 | `menu_stronghold` 머리 | 퀘스트 슬롯 11 = 6이고 남은 일수 0이면 '완전히 재건된 요새' 설명 |
| 다른 쓰기 | 전수 검색 결과 위 대화 하나만 값을 쓴다 | — |

### 17-4. 기사단 요새 재건 — 설정

| 키 | 이름(화면) | 종류·기본·범위 | 훅 |
| --- | --- | --- | --- |
| `stronghold_rebuild_days` | 기사단 요새 재건 기간(일, 원본 60) | val 60, 1~60 | 단순 트리거(#90) before `gt order_stronghold_upgrade_days 0`, custom: `gt $V 0`, `gt order_stronghold_upgrade_days $V`, `assign order_stronghold_upgrade_days $V` |

- 방식: 대화가 60을 넣는 것은 그대로 두고, **매일 줄이기 직전에 남은 일수를 설정 값 이하로 자른다.** 그래서 대화 1줄을 고치지 않아도 되고, 재건이 이미 진행 중인 세이브에도 다음 날부터 적용된다(설정을 줄이면 남은 기간도 줄어듦, 늘려도 이미 줄어든 기간은 늘지 않음).
- 1일로 두면: 추대 뒤 첫 일일 트리거에서 1로 잘리고 곧바로 0이 되어 완공(최대 24시간 뒤). 60이면 원본과 같다.
- 묶음 기존 `기사단`(개인 기사단 주급 옆). 적용 시점 `다음 날(진행 중 포함)`.
- 대사의 '약 2개월' 문구와 한국어 번역은 바꾸지 않는다(대화 문자열은 기능과 무관, 바꾸려면 `languages\en\dialogs.csv`·오버레이 대상이라 별도 결정).
- **생성기 변경 필요**: 지금 훅 대상은 script·menu·prsnt뿐이다. `ptw_tweaks.py`에 `simple` 대상(before·after만)을 더한다. 위치는 번호가 아니라 **식별 연산을 가진 단순 트리거가 하나뿐인지**로 찾고(`"simple": "val_sub order_stronghold_upgrade_days 1"`처럼 적음), 간격이 `interval`(24)과 다르면 멈춘다. 단순 트리거 수·순서는 바뀌지 않는다. `ptw_tick`이 단순 트리거 #2를 고치는 것과 같은 파일이므로, 훅 편집을 먼저 쓰고 tick 편집이 파일을 다시 읽는 지금 순서를 유지한다.

### 17-5. 공통

- 변수: 설정 4개 x(`ptw_<키>`, `ptw_ui_<키>`) = 8개. **설계 때는 `tweaks_layout.json` 끝에 붙이려 했으나 바꿨다**(17-7절): base(1694) 바로 앞의 채움 칸을 뒤에서부터 쓴다(`pad_vars`).
- 저장 0 = 기본값(`ptw_validate`). 옛 세이브는 로드 때 100·60이 들어가 원본 동작.
- 겹침: 17-1·17-3 지점을 바꾸는 기존 생성기(PCTF·pandol 기능·UIS·latefix)는 없다. 구현 때 10단계 출력 기준으로 기준 연산을 다시 확인한다(8절 규칙 2).
- 화면 문구는 pandol 글꼴 범위(한글 2,350자 + ASCII)만 쓴다.

### 17-6. 후속 후보 (사용자 결정, 이번 계획 밖)

| 후보 | 실측 | 난점 |
| --- | --- | --- |
| 기사단 대장장이 제작 기간 | `dlga_order_blacksmith_1:order_blacksmith_2` 조건에서 품목별 3~25일(`assign order_blacksmith_days` 40여 곳, `val_add` 3곳), 단순 트리거 #90이 하루씩 줄임 | 상수가 많아 배율로 하려면 시작 값 기록용 변수가 필요. '최대 일수' 자르기 방식이면 요새와 같은 훅 하나 |
| 기사단 병참관 말 준비 기간 | `dlga_order_quartermaster_1_b` 조건 `assign order_quartermaster_days 21`, 같은 트리거가 줄임 | 요새와 같은 자르기 방식으로 바로 가능 |
| 숨은 야영지(옛 폐허) 재건 | `old_ruins_var`에 기간(대화 `val_add 14`)과 작업 단위(x100)를 함께 저장, 같은 트리거 | 값 인코딩이 섞여 있어 해석 후 결정 |

### 17-7. 구현 결과 (2026-11-29)

| 항목 | 내용 |
| --- | --- |
| 변수 자리 | 목록 끝에 8개를 더하면 14단계 FIX-4 표식 `pf_var_layout_v2`가 1774 → 1782번으로 밀려, 기존 세이브에서 변수 이전이 다시 돌고 새 변수 `ptw_build_time_town_pct`가 옛 표식 값 1(=1%)을 읽는다. 그래서 k번째 새 변수를 base-1-k(1693부터 아래로)의 채움 칸에 둔다. 세이브에서 늘 0이던 칸이라 기본값으로 시작하고 다른 번호는 하나도 바뀌지 않는다. 남은 채움 칸 59개(pandol 새 변수와 함께 쓴다) |
| 앞으로 | `vars`는 더 늘리지 않는다. 새 설정은 생성기가 자동으로 `pad_vars` 끝에 더한다. 입력 변수와 겹치면 멈춘다 |
| `simple` 훅 | 식별 연산을 가진 단순 트리거가 하나뿐인지로 찾고 간격을 확인, before·after + custom만. 시간 추적(`ptw_tick`)보다 먼저 쓴다 |
| 바뀐 파일 | variables(채움 칸 8개 이름만)·quick_strings(5개)·scripts(`ptw_validate`·`ptw_reset`)·menus(`menu_center_improve`)·simple_triggers(#90)·presentations(`prsnt_ptw_settings`). 이름 기준 연산 블록 18,590개를 P20과 비교해 이 밖의 차이 0 |
| 시험 | `test_ptw_tweaks.py` 통과(3b 채움 칸, 7 원본 연산째 해석 추가). 변이 23종 중 20종 잡힘, 남은 3종(최소 1일·100% 건너뜀·재건 기준 연산)은 결과가 같은 동등 변이. 새 입력으로 `test_oso.py`·`test_uis.py` 통과, `validate.py` 오류 0 |
| 빌드 | 11~16단계의 txt만 다시 만들었다(`build\features_build`에서. 옛 설정으로는 `skins.txt`를 뺀 모든 txt가 설치본과 바이트까지 같음을 먼저 확인, `skins.txt`는 10b단계 결과를 그대로 씀). 전체 빌드(`build_complete.ps1`)는 돌리지 않았다. 결과 `build\ptw42_tweaks`(11단계)·`ptw42_base_txt`(15단계)·`ptw42_txt`(16단계, 설치본) |
| 게임 내 | 옛 세이브 `oso12`에서 기존 Pendor Tweaks 값(35·30·15·1000·10·115·25 등)이 그대로, 새 설정은 100·100·100. 건설 메뉴 머리를 그대로 돌린 자동 판정 13/13(도시·성·마을 x 50·1·200%, 비용 불변, 다른 종류 설정의 영향 없음). 내 마을 1%: 메뉴 '1일', 관리 화면 '1일', 22일 시작 → 23일 '장원 건설 완료'. 재건 60일: 설정 60이면 하루 뒤 59, 설정 1이면 다음 날 완공. OSO 자동 판정 9종 통과. SCRIPT ERROR 0, 세이브 8개·`osoconfig.json` 그대로 |
| 설치·복구 | 설치본 34/34 = `build\ptw42_txt`. 되돌리기 `backup\ptwbuild_2026-11-29\txt` 34개(변수 번호가 같아 세이브 영향 없음) |
| 미확인(2026-11-29 당시. 지금 목록은 18절) | 설정 화면에서 값을 바꾼 뒤의 저장·재로드와 `기본값으로`(화면 코드는 기존 설정과 같음, 단위 시험), 화면의 '기사단 요새 재건 기간' 줄(스크롤 중간이라 보지 않음), 게임 안에서 실제 도시·성의 건설 시작 |

## 18. 미확인 모음 (2026-12-04 정리)

15절·16-6절·17-7절에 흩어져 있던 '미확인'을 한 표로 모았다. 2026-12-04 기준으로 문서에 게임 내 확인 기록이 없는 것이다. 뒤에 확인하면 이 표의 줄에 날짜와 결과를 적는다(다른 절의 옛 목록은 그때의 기록으로 둔다). 확인 방법의 제안은 `docs/final/03_ptw/2_WORK.md` 3-3절(PTW-T01~T20)에 있다.

| 적힌 날 | 미확인 | 처음 적힌 곳 |
| --- | --- | --- |
| 2026-11-24 | 성장 배율: 전투 승리로 경험치를 실제로 얻은 뒤의 플레이어·동료·병사 경험치 %, 숙련도 %, 레벨당 포인트 가감 | 15절 |
| 2026-11-24 | 100% 미만 경험치·숙련도(엔진의 음수 추가 처리) | 15절 |
| 2026-11-24 | 명성·명예·관계의 게임 내 수치 | 15절 |
| 2026-11-24 | 퀘스트 경험치·보상 금화, 사업 순이익, 개인 기사단 병사 주급의 게임 내 수치 | 15절 |
| 2026-11-24 | 영주 포로 탈출 확률(확률이라 수치 확인은 어렵다) | 15절 |
| 2026-11-24 | 포로 매각 가격 | 인계 문서 옛 판(`docs/archive/HANDOFF_2026-12-03.md`) 5-3절 |
| 2026-11-24 | 무기 숙련 15에서 숙련도 상한 660 | 15-1절 |
| 2026-11-24 | WSE2 없이 실행(시간 추적·포인트 연산은 WSE2 전용이다. 기준점이 WSE2라 순위는 낮다) | 인계 문서 옛 판 5-3절 |
| 2026-11-24 | 겹치는 pandol 기능 켜짐·꺼짐 x 트윅 0·비0(12절 '겹침'). 마을 모병은 pandol 신규 마을 모병이 꺼진 경로만 게임 기록이 있다 | 12절, 15절 |
| 2026-11-24 | pandol 기능 일부를 뺀 빌드에서 기존 세이브 로드(12절 '배치'). 단위 시험과 FIX-4 게임 확인만 있다 | 12절 |
| 2026-11-26 | 영지 수 초과 감액 2개(감액 기준 가감, 감액 최대 %) | 16-6절 |
| 2026-11-26 | 전리품 양·영주 몸값·번영도 변화량·식량 저장 한도의 게임 내 수치(논리 시험만) | 16-6절 |
| 2026-11-26 | WSE2 Battle Size 9100 근처의 실제 전투 성능과 엔진의 실제 병사 수 한계(트윅을 두지 않기로 해 범위 밖) | 16-1절, 16-6절 |
| 2026-11-29 | 2026-11-29에 더한 설정 4개의 화면 값 변경 뒤 저장·재로드와 `기본값으로` | 17-7절 |
| 2026-11-29 | 설정 화면의 '기사단 요새 재건 기간' 줄(스크롤 중간이라 보지 않음) | 17-7절 |
| 2026-11-29 | 게임 안에서 실제 도시·성의 건설 시작(마을 1%만 확인, 도시·성은 자동 판정) | 17-7절 |
| 2026-12-04 | 수정 지시서 1·4·5로 바뀐 화면(글자 상자, 공통 틀, 소제목)과 배율 계산(19절)의 게임 내 모습. 시험 해석기로만 봤다 | 19절 |

## 19. 2026-12-04 최종 검수에서 바뀐 것 (수정 지시서 1·4·5)

근거는 `docs/final/11_fix/FIX_REPORT_4.md` 0절·1-4절, `FIX_REPORT_5.md` 1-2절·2-1절과 코드(`tools/wbmerge/ptw_tweaks.py`·`tweaks.json`)다. 시험(`test_ptw_tweaks.py`)까지 봤고 게임에서는 보지 않았다(18절 마지막 줄).

### 19-1. 화면 (수정 지시서 1·4)

| 항목 | 지금 |
| --- | --- |
| 설정 화면 `prsnt_ptw_settings` | 공통 틀(제목 (500, 690), 제목 아래 선, 하단 바, 제목 아이콘 `settings`)을 그린다. 스크롤 영역은 (50, 212)에서 900 x 428(줄 간격 34 x 13줄 - 14, 위 끝 640)이고 왼쪽 아래 알림 구역(y 85~190) 위에서 끝난다. 2026-12-05 수정 지시서 7 추가 작업 DSN-60에서 소제목을 내리면서 위 끝을 둔 채 높이를 442 → 428로 줄였다(아래 끝 198 → 212) |
| 분류 | 분류 이름을 묶음 위 소제목으로 둔다(글자색 `0x600000`, 줄보다 6 아래: 앞 묶음 마지막 줄과 40, 자기 묶음 첫 줄과 28. 2026-12-05 DSN-60 앞에는 줄보다 8 위여서 앞 묶음에 붙어 보였다). 소제목과 맨 아래 정보 줄의 왼쪽 끝은 가장 긴 라벨의 왼쪽 끝 계산값(화면 x 262)에 맞췄다 |
| 라벨 | 이름 끝의 괄호를 하나로 합친다(`기사단 요새 재건 기간 (일, 기본 60, 1~60, 다음 날, 진행 중 포함)`). `미연결` 표시도 괄호 안이다. `tweaks.json`의 적용 시점 글 `다음 날(진행 중 포함)`은 `다음 날, 진행 중 포함`이 됐다 |
| 버튼·안내 | `기본값으로`는 붉은 글자. 맨 아래 안내는 `기본값은 원본 게임과 같은 동작입니다.`. 2026-12 2차 최종 검수 뒤 버튼 이름은 `기본값` |
| 값 입력 | 범위가 -999~9999를 벗어나는 설정 31개는 글자 상자(너비 100, 높이 배율 1000. OSO 수치 입력 `oso_ui.py`의 `num`과 같은 값). 15절 '입력 칸' |
| 모드 옵션 화면(`prsnt_mod_options`)의 `Pendor Tweaks` 버튼 | 250 x 41로 크기를 정했다(자리 (800, 22), 상자 x 675~925·y 22~63. 2026-12-05 수정 지시서 7 DSN-59에서 216 → 250). 기본 크기(138 x 41)에서는 글자가 줄어들었다. `Pendor 기능` 버튼은 그대로다 |

소제목·라벨·버튼의 글자 폭은 캡처에서 잰 비율로 계산한 값이라 게임에서 확인이 필요하다.

### 19-2. 배율 계산 (수정 지시서 5)

| 항목 | 지금 |
| --- | --- |
| 나머지 누적(PTW-C05) | 숙련도·명예·관계·번영도 배율은 100으로 나눈 나머지를 버리지 않고 누적 변수에 쌓아 다음 보정에 넘긴다(누적 += 변화 x 배율, 결과 = 누적 / 100, 누적 -= 결과 x 100. `tweaks.json`에서 훅에 `carry`가 있는 설정). +1씩 오는 변화에 100의 배수가 아닌 배율을 걸어도 길게 보면 배율대로 쌓인다. 그 밖의 배율은 전처럼 나머지를 버린다 |
| 곱하기 전 자르기(PTW-C07) | 배율을 곱하기 전에 값을 ±(2,000,000,000 / 배율)로 잘라 곱이 32비트 정수 범위를 넘지 않게 한다. 한계는 전역 임시 변수 `ptw_lim`에 둔다(시간 추적 쪽은 지역 변수) |
| 음수 포인트 가감의 빚(PTW-C10) | 레벨당 속성·기술·무기 포인트 가감이 음수인데 남은 포인트가 모자라 빼지 못한 몫은 그 영웅 병종의 슬롯 906·907·908(`ptw_tweaks.SLOT_DEBT`)에 빚으로 적어 두고, 매 시간 포인트가 남아 있으면 그만큼 뺀다. 그 전에는 빼지 못한 몫이 사라졌다 |
| 병사 경험치 기준의 추적 번호(PTW-C11) | 병사 병종의 스택 경험치 기준값은 바로 앞 추적에서 본 병종일 때만 쓴다. 병사 병종의 슬롯 181(`SLOT_SEEN`)에 마지막으로 본 추적 번호(`ptw_tick_n`) + 1을 둔다. 스택이 부대를 떠났다 돌아오면 그 사이의 차이에는 배율을 곱하지 않고 기준만 새로 잡는다. 영웅은 181을 전처럼 레벨 기준으로 쓴다 |
| 관계를 맞추는 호출의 보호(PTW-C06) | 15절 관계 줄. 11단계 자체의 감싸는 훅 `guard`가 `set_player_relation_with_faction` 전체와 `player_leave_faction`의 한 호출(`change_player_relation_with_faction :l1 :l7`) 동안 설정 변수를 새 지역 변수에 담아 0으로 했다가 되돌린다. 18단계 DFES의 같은 목적 훅과 겹쳐도 된다(시험이 겹친 경우를 본다) |

새 변수와 슬롯(세이브 호환):

| 종류 | 이름 | 번호 | 비고 |
| --- | --- | --- | --- |
| 전역 변수 | `ptw_tick_n`, `ptw_acc_prosperity_pct`, `ptw_acc_relation_pct`, `ptw_acc_honor_pct`, `ptw_acc_prof_pct`, `ptw_lim` | 1680~1685 | 채움 칸 `ptw_pad_53`~`ptw_pad_58`이던 자리. 변수 총수와 다른 변수의 번호는 그대로다(남은 채움 칸 53개, `build\fin5` 기준) |
| 병종 슬롯 | 포인트 빚(속성·스킬·무기) | 906, 907, 908 | 10단계 슬롯 재배정이 고르지 않게 `port_features.SLOT_RESERVED`에 넣었다 |
| 병종 슬롯 | 병사 병종의 마지막 추적 번호 | 181 | Pendor Tweaks가 이미 쓰던 180~189 가운데 하나 |

옛 세이브에서는 새 변수와 새 슬롯이 0으로 읽힌다: 누적 0은 나머지 없음, `ptw_tick_n` 0과 슬롯 181의 0은 기준 없음(고치기 전과 같은 계산), 빚 0은 빚 없음이다.

## 20. 전투·전투 외 경험치 배율과 식량 소모 (2026-12-07)

사용자 요청 '플레이어 파티의 습득 경험치(전투, 훈련) 배율, 보급품 소모 비율'. 결정(AskUserQuestion): 전투와 전투 외를 나눠 두 설정, 그리고 식량 소모 % 하나.

| 키 | 화면 이름 | 범위 | 방식 |
| --- | --- | --- | --- |
| `battle_xp_pct` | 전투 경험치 %(플레이어 부대 전체, 대상별 경험치 %와 곱함) | 1~40000, 기본 100 | 시간 추적(`ptw_tick`)이 매시간 플레이어 부대의 경험치 증가분에 대상별 배율(플레이어·동료·병사 경험치 %)을 곱할 때, 지난 추적 뒤 전투가 있었으면 이 배율을 더 곱한다. 전투가 있었음은 `ptw_battle_flag`: 전투 끝의 `count_mission_casualties_from_agents`(사상자 집계 시작 `party_clear p_player_casualties` 앞)와 승리 경험치 분배 `party_give_xp_and_gold`(`calculate_main_party_shares` 앞), 도적 소굴 전투 뒤 다시 열린 `menu_bandit_lair`(소굴 칸 8이 0이 아닐 때, 글을 고르는 `party_stack_get_troop_id :l2 g_encountered_party 0` 앞. 소굴 전투는 앞의 두 스크립트를 부르지 않는다)에서 1로 두고, 추적이 읽은 뒤 0으로 둔다 |
| `train_xp_pct` | 전투 외 경험치 %(훈련 등, …) | 1~40000, 기본 100 | 위 추적에서 전투가 없었던 시간의 증가분(훈련 스킬, 훈련장, 책 등)에 곱한다 |
| `food_use_pct` | 식량 소모 %(1 미만은 쌓아서 반영) | 1~1000, 기본 100 | 원본 식량 소모 단순 트리거(간격 168, `call_script consume_food :l12` 앞, 먹을 양 `:l1`을 `:l7`로 옮기기 전)에서 먹을 양에 배율을 곱하고 100으로 나눈 나머지는 `ptw_acc_food_use_pct`에 쌓아 다음에 넘긴다(배율 50이면 두 번에 한 번 먹는 꼴) |

- 두 경험치 설정은 함께 고르거나 함께 뺀다(`ptw_tweaks.SRC_KEYS`, 하나만 고르면 빌드가 멈춘다). 시간 추적 설정(15-2절)이 있어야 한다.
- 둘 다 100이면 계산은 전과 같다. 곱한 결과는 1 이상 40000 이하로 묶는다(대상별 배율이 0이면 곱하지 않음).
- 30,000을 넘는 영웅(플레이어·동료) 보정분은 30,000 이하로 나눠 넣는다(`add_xp_to_troop`은 한 번에 30,000까지만 더한다. `ptw_tweaks.XP_ADD_MAX`).
- 한계: 전투 경험치는 '지난 한 시간 안에 전투가 있었는가'로 가른다. 전투가 있었던 시간의 훈련 경험치에도 전투 배율이 걸리고, 전투 뒤 첫 추적 전 다른 증가분도 전투 쪽으로 간다.
- 새 변수(세이브 호환): `ptw_battle_flag`, `ptw_acc_food_use_pct`, `ptw_ui_food_use_pct`, `ptw_food_use_pct`, `ptw_ui_train_xp_pct`, `ptw_train_xp_pct`, `ptw_ui_battle_xp_pct`, `ptw_battle_xp_pct`가 1672~1679번(채움 칸 `ptw_pad_45`~`52`이던 자리). 다른 변수의 번호와 총수는 그대로다. 옛 세이브에서는 0으로 읽히고, 불러올 때 `ptw_validate`가 0을 기본값 100으로 바로잡는다.
- 시험: `test_ptw_tweaks.py`가 배치, 두 설정 짝, 시간 추적의 전투·전투 외 갈래와 곱, 식량 누적을 해석기로 본다.

## 알려진 한계

- `-NoOverlay`·`-NoTweaks` 빌드는 지원하지 않는다(최종 검수 BLD-C02). 14단계 고정 수정(FIX-4)의 기준선(`tools/wbmerge/var_baseline.txt`)이 두 단계가 든 빌드라서, 두 단계를 뺀 빌드는 지금 세이브와 맞지 않는다(6절 4). 2026-12-04(수정 지시서 5)부터 `build_complete.ps1`은 이 스위치를 주면 아무것도 만들기 전에 오류로 멈춘다(시험 `tools/wbmerge/test_build_tools.py`). 이 문서 3절·10절·14절의 `-NoTweaks` 설명은 2026-11-24 설계다. Pendor Tweaks를 빼는 방법은 설치 전 백업으로 되돌리는 것뿐이다.
- `tools/port.ps1`은 `-SrcDir`(트윅을 이식할 모듈 폴더)를 꼭 적어야 한다. 기본값이던 모듈 폴더가 지금 없어 기본값을 없앴다(최종 검수 BLD-C09). `build_complete.ps1`은 인자를 적어 부른다.

## 출처

- 외부 초안: `Pendor_Tweaks_상세설계서_구현착수문서.md` v1.0 (2026-11-24, 사용자 제공)
- 저장소: `HANDOFF.md`, `games/mount-blade-warband.md`, `tools/wbmerge/pf_settings.py`·`pf_hooks.py`·`features.json`·`features_layout.json`, `tools/pctf/core_patch.py`, `tools/port.ps1`
- 실측(2026-11-24): `Modules\Prophesy of Pendor Complete\scripts.txt`(스크립트 885개 전수 해석), `module.ini`, 메뉴·미션·대화 txt 토큰 집계, `mb_warband_wse2_x64.exe` 파일 버전
- WSE2 1.1.5.6 SDK: `<게임>\WSE2 SDK\header_operations_addon.py`, `header_triggers_addon.py`, `module_scripts_addon.py`, `module_config_template.ini`
- Native 연산 시그니처: [Vetrogor/wreck](https://github.com/Vetrogor/wreck) `027c968` (`tools/wbmerge/third_party/wreck/`)
- [PoP Tweaking Guide](https://pop3.fandom.com/wiki/Tweaking_guide)
- [Mount & Blade Modding Wiki – ModuleSystem](https://mbmodwiki.github.io/ModuleSystem)
