# OSO 00 — 원본 조사 (기사단 요새 관련 PoP 구조)

Nov 28, 2026 · @claude

Order Stronghold Overhaul(OSO) 명세 v1.0(사용자 제공, 2026-11-28)의 PHASE 0 산출물이다. 설치본 `Modules\Prophesy of Pendor Complete`의 컴파일 txt를 `tools/wbmerge/pf_hooks.Module`로 해석해, 명세가 전제한 연결 지점이 실제로 있는지 확인했다. **명세의 핵심 전제 세 가지(기사단별 승급 트리, 기존 요새 자동 증원, Module System 소스)가 이 구성에는 없다.** 대응은 `OSO_01_SYSTEM_ARCHITECTURE.md`.

## 1. 기준 정보

| 항목 | 값 |
| --- | --- |
| 게임 | Mount & Blade: Warband 1.174 (Steam), 실행 WSE2 x64 1.1.5.6 |
| 모듈 | PoP 3.9.5 Complete(이 저장소 빌드: Immersive Pendor·Pendor Enhanced·pandol 기능·PCTF·Pendor Tweaks·UIS 포함) |
| 해석 대상 | 설치본 txt(2026-11-28, `develop` `ee9db99` 빌드와 같은 상태) |
| 소스 형태 | **Module System(.py) 소스 없음.** 이 저장소는 컴파일 txt를 생성기로 고친다(HANDOFF 2절) |
| 해석 스크립트 | 세션 임시 폴더의 `dump.py`(정규식으로 연산 검색)·`one.py`(메뉴·스크립트 전체)·`tree.py`(승급 관계)·`slots.py`(슬롯 집계). 같은 방식은 `pf_hooks.Module` + `wbfmt.load_names`로 재현 가능 |

## 2. 기사단 요새 자체

| 항목 | 실측 |
| --- | --- |
| 파티 | 게임 전체에 **하나**: `p_snake_stronghold`(파티 번호 177). 위치 후보 `p_stronghold_pos1~6`(178~183) 중 퀘스트 기준점에 가장 가까운 곳으로 옮겨진다(대화 `dlga_traveler_snakes_quest:close_window`) |
| 초기 슬롯 | `game_start`: 슬롯 10 = `scn_snake_stronghold_exterior`, 11 = `scn_castle_37_interior`, 0 = 2(성 취급), 54 = -1, 7(영주) = -1 |
| 진행 단계 | `qst_order_grandmaster` 슬롯 11: 3 → 4(뱀 요새 공격 가능) → 5(점령, `menu_stronghold_victory`) → 6(기사단장 추대, 대화 `dlga_start:close_window.67`) |
| 소속 기사단 | 점령 시 `party_set_faction p_snake_stronghold` = 플레이어 기사단(`trp_player` 슬롯 162에 든 기사 병종의 세력). 이름 `Order Stronghold`, 플래그 16384 켬 |
| 점령 직후 주둔군 | 기사 10, 하사관 20, 뱀 추종자 포로 20 |
| 추대 후 주둔군 | `party_clear` 후 **기사 50, 하사관 80, `trp_mercenary_armcrossbow` 100, `trp_mercenary_swordsman` 100, 뱀 추종자 포로 20**(명세 3.2절 표와 같음. 명세의 'Mercenary Warrior'는 `trp_mercenary_swordsman`) |
| 재건 | 추대 때 `order_stronghold_upgrade_days` = 60, 단순 트리거 #90(24시간)이 하루씩 줄이고 0이면 장면을 `scn_order_stronghold_exterior`·`scn_castle_6_interior`로 바꿈 |
| 메뉴 | `menu_stronghold`(플래그 4352, 배경 메시 고정). 선택지 15개 중 보이는 것은 `성 회관으로`(슬롯 11 ≥ 5), `안뜰 산책`(≥ 5, 주둔 병사를 방문객으로 배치), `공격`(= 4), `휴식`(≥ 5), `떠나기`. 나머지 10개는 `eq 1 0`으로 막힌 복사본. **주둔군 관리 선택지 없음** |
| 요새 NPC | `enter_court`·`enter_court_castle`이 `trp_order_constable`(관리인)·`trp_order_blacksmith`·`trp_order_quartermaster`와 기사·하사관을 회관에 배치 |
| 경비병 대화 | `dlga_start:close_window.55`(요새 안 일반 대화), `close_window.69`(요새 안 하사관) |

## 3. 기사단과 병종

### 3-1. 기사단 병종 배열

| 범위 | 내용 |
| --- | --- |
| 기사 `trp_dragon_knight`(328) ~ `trp_kraken_knight`(346) | 일반 기사단 19개: Dragon, Lion, Immortal, Windrider, Valkyrie, Griffon, Falcon, Raven Spear, Radiant Cross, Clarion, Dawn, Ebony Gauntlet, Shadow, Silvermist, Eventide, Phoenix, Shadow Wolves, Scorpion Assassin, Kraken |
| `trp_player_knight`(347) | 플레이어가 세운 기사단(CKO). **OSO 범위 밖** |
| 하사관 `trp_dragon_drake`(385) ~ `trp_kraken_squire`(403), `trp_player_sergeant`(404) | 기사와 같은 순서. 원본 전체가 **하사관 = 기사 − `trp_dragon_knight` + `trp_dragon_drake`**(차 57)로 계산 |
| `trp_custom_knight_1~7`(419~425) | 생성되는 소규모 기사단(`generate_minor_order`). 회관 대화 범위(`is_between trp_dragon_knight trp_zombie`) 밖 |
| 기사단 판정 | 원본 대화는 `is_between g_talk_troop trp_dragon_knight trp_zombie`(기사), `is_between … trp_dragon_drake trp_maiden_noble`(하사관) |

### 3-2. 승급 관계 (troops.txt 승급 필드)

**기사단 병종 38개 전부 승급 대상이 없다(0/0).** 기사단 병종으로 승급해 오는 병종도 `trp_griffon_retainer` ← `Griffon_Warrior`(레벨 28) 하나뿐이다. 명세 6.2·8.2절의 "기사단 troop tree를 재귀 탐색"할 대상이 없다.

| 기사 | 레벨 | 하사관 | 레벨 |
| --- | --- | --- | --- |
| dragon_knight | 40 | dragon_drake | 36 |
| lion_knight | 47 | lion_squire | 36 |
| empire_immortal | 50 | empire_mortal | 36 |
| dshar_windrider | 47 | dshar_dustrider | 36 |
| lady_valkyrie | 50 | lady_einherjar | 36 |
| griffon_knight | 47 | griffon_retainer | 36 |
| falcon_knight | 40 | falcon_talon | 36 |
| raven_spear_knight | 40 | raven_spear_raven | 36 |
| radiant_cross_knight | 40 | radiant_cross_attendant | 36 |
| clarion_ranger | 40 | clarion_warden | 36 |
| dawn_knight | 40 | dawn_wyvern | 36 |
| ebony_gauntlet | 45 | ebony_hammer | 36 |
| shadow_centurion | 50 | shadow_marinus | 36 |
| silvermist_ranger | 45 | silvermist_halberdier | 36 |
| eventide_knight | 45 | eventide_ghilman | 36 |
| phoenix_knight | 50 | phoenix_squire | 36 |
| shadowwolves_knight | 45 | wolf_squire | 36 |
| scorpion_assassin_knight | 50 | scorpion_squire | 36 |
| kraken_knight | 55 | kraken_squire | 36 |

### 3-3. 원본의 기사단 병력 '양성' (= 명세의 승급에 해당하는 기존 체계)

| 항목 | 실측 |
| --- | --- |
| 장소 | 플레이어 영지의 기사단 지부 작전실(대화 `dlga_pop2_war_room_menu` → `pop2_war_room_train_order_troops`). 지부 = 도시·성 파티 슬롯 289에 기사 병종 번호 |
| 변환표 | 스크립트 `get_knighthood_order_info <기사>` → reg21(기사가 되는 원본 병종), reg22(하사관이 되는 원본 병종), reg23(하사관). 예: Dragon = `trp_rav_knight` → 기사, `trp_rav_kierguard` → 하사관. Falcon은 둘 다 `trp_maiden_adventurer`. 표는 스크립트 안에 고정 |
| 비용 | **금화가 아니라 명성**. 가용 = `trp_player` 슬롯 7(명성) − 슬롯 156(양성에 쓴 누적). 기사 1명 = (450 − 명예) x 기사단 배율(110~130%) x 관계 보정 ÷ 10, 10~46으로 제한. 하사관 = (280 − 명예) x 배율(110~150%) ÷ 6, 4~36 |
| 실행 | 대화 선택지 4개(기사 1명·전원, 하사관 1명·전원): `party_remove_members p_main_party <원본>` → `party_add_members p_main_party <기사단 병종>`, 슬롯 156 증가. **플레이어 부대만 대상** |
| 장비 강화 | `pop2_war_room_improve_troops`·`equip_player_order_troops`는 CKO(`trp_player_knight`) 전용 |

### 3-4. 기사단 계급 (명세 '기사단장 권한')

| 항목 | 실측 |
| --- | --- |
| 소속 | `trp_player` 슬롯 162 = 소속 기사단의 기사 병종(0이면 없음). 가입 조건 명성 500(`hall_order_join`) |
| 계급 | 세력 슬롯 72(1~7, 문자열 `str_order_rank_1~7`). 승급은 회관 경비 대화(`hall_order_guard_talk`), 6까지. **추대 대화가 72 = 7(기사단장)** 로 설정 |
| 계급 점수 | 세력 슬롯 71(`change_rank_points_with_order`가 더함, `get_rank_from_rank_points`: 30·60·100·150… 경계). 명성(`trp_player` 슬롯 7, `change_troop_renown`)과는 다른 값 |
| 확인 방법 | OSO 진입 조건 후보: `quest_slot_eq qst_order_grandmaster 11 6` + `troop_get_slot <기사> trp_player 162` + `is_between <기사> trp_dragon_knight trp_player_knight` + 요새 세력 = 기사 세력 + 세력 슬롯 72 = 7 |

## 4. 기존 자동 증원

- **요새 주둔군을 채우는 트리거·스크립트는 없다.** `p_snake_stronghold`에 병력을 넣는 곳은 점령(`menu_stronghold_victory`), 공격 실패(`menu_stronghold_defeat`, 뱀 병력), 추대(`close_window.67`) 세 곳뿐이다(전체 검색 결과).
- 기사단 병종 자동 증원은 `cf_reinforce_party`에 있고 대상은 **영주 부대**다: 영주가 가진 도시·성에 지부(슬롯 289)가 있으면 기사 1~3, 하사관 3~4를 더하고, 5개 왕국 영주는 자기 기사단 하사관 0~3을 더한다.
- 따라서 명세 9.4절 "기존 KO 자동 증원 보존"은 영주 부대 증원을 건드리지 않는다는 뜻으로만 성립한다.

## 5. 기존 순찰대

| 항목 | 실측 |
| --- | --- |
| 생성 | 관리인 대화 `dlga_order_constable_patrols:order_constable_patrols_done`. 요새 거리 50 안 도시·마을을 골라 그 근처에 `pt_stronghold_patrol` 생성 |
| 한도 | `store_num_parties_of_template pt_stronghold_patrol` ≥ 3이면 '이미 충분' 응답 |
| 병력 | 기사 8~23 + 하사관 12~39를 **새로 생성**(요새 주둔군에서 빼지 않음), **비용 없음** |
| 설정 | 파티 슬롯 123 = 대상 도시·마을, 순찰 반경 3, 주도성 50, 세력 = 요새 세력, 이름 `{요새} Patrol` |
| 유지 | 단순 트리거 #60(8시간): 대상 거점에 들어가면 포로를 거점으로 넘기고 다시 순찰, 포로가 35명 이상이거나 병력 대비 50% 이상이면 거점으로 귀환 |

## 6. 유지비

- 주간 예산(`prsnt_budget_report`): 특수 거점(옛 폐허·뱀 요새) 주둔군 임금은 병종별 임금 x 인원의 **3/4 + 500**, 플레이어 기사단 1.2배(`docs/pendor-tweaks-design.md` 15절 실측). 명세 3.3절의 75% + 500과 같다.
- 신규 비용은 이 계산과 겹치지 않게 별도 계정으로 둔다(OSO_01 6절).

## 7. 선례 (같은 구성 안의 비슷한 기능)

| 선례 | 내용 | OSO에 쓰는 점 |
| --- | --- | --- |
| 옛 폐허(숨은 야영지, Immersive Pendor) `menu_old_ruins:mno_camp_station_troops` | 선택지 문구 `Manage the garrison ({reg33}/{reg34})`, `change_screen_exchange_members 1`로 엔진 기본 교환 화면. 수용 한도 = 50(또는 100) + 50 x `ip_ruins_barracks_tier` (+50, 2등급 이상). 떠날 때 한도 초과분을 무작위로 줄임 | 주둔군 입출고·한도·병영 등급의 그대로 쓸 수 있는 모양 |
| 옛 폐허 시설(`camp_master_upgrades`) | 지하실 25,000·회관 40,000 데나르, 즉시 완공 | 시설 등급을 변수 하나로 두는 방식 |
| 영지 건설(`menu_center_improve`) | 비용·기간 계산, 완공 시각 슬롯, 12시간 트리거 완공 | 건설 시간 처리 |
| UIS(`tools/wbmerge/uis_patch.py`) | 새 화면 하나·스크립트·빠른 문자열을 목록 끝에 붙이는 생성기, 아이콘 격자·검색 상자·수량 | 새 화면 생성 방식 |
| `pop_sort_garrison` | 원본의 주둔군 정렬 스크립트 | 정렬 버튼 |

## 7-1. 쿠알리스 보석 (2026-11-28 추가 조사, 변환 비용 결정용)

| 항목 | 실측 |
| --- | --- |
| 아이템 | `itm_qualis`(Qualis Gem, 한국어 `쿠알리스 보석`), 값 30,000 |
| 쓰임 | 마법 무기 교환(`dlga_magic_weapon_a3`·`dlga_magic_azziz_8`, 보석 1개 소모), 노도르 병사 교환(`dlga_recruiter_warrior_gem`·`dlga_quigfen_warrior_gem`: 보석 1개로 노도르 병종 여러 명, 인원은 부대 여유에 따라 reg25~29), 그 밖에 퀘스트·NPC 대화 |
| 소지 확인·소모 | `player_has_item itm_qualis`, `troop_remove_item trp_player itm_qualis`(1개씩). 여러 개는 `store_item_kind_count`로 센다 |

## 7-2. 이 빌드의 위키 트윅 중 기사단 관련

| 트윅 | 내용 | OSO와의 관계 |
| --- | --- | --- |
| 2d | 요새 병참관 Kailin이 말 훈련(시간 대가) | 요새 NPC 기능. OSO 마구간은 구매만 해 겹치지 않게 |
| 2q | 다음 계급에 이르면 지난 계급 보상을 잃지 않게(요새 접근권 포함) | OSO는 계급 값을 읽기만 해 충돌 없음 |
| 2t | 작전실 장비 강화를 하사관에도 | CKO 대상. 범위 밖 |

명세 3.2·3.3절이 '기존 트윅 가이드'로 든 요새 주둔군 트윅은 **이 빌드에 없다**(`build\wiki\sec`의 위키 원문 13개 절 중 해당 없음). 명세의 초기 주둔군 표는 원본 추대 대화의 값과 같고(2절), 임금 75% + 500은 원본 예산 보고서 자체의 계산이다(6절).

## 8. 슬롯·변수 사용 현황

스크립트·메뉴·대화·단순 트리거·트리거의 상수 슬롯 번호 집계(화면·미션 템플릿은 미포함, 계산된 슬롯 번호는 셀 수 없음).

| 종류 | 사용 번호 수 | 최대 | 계산된 번호로 접근 | 비어 보이는 큰 구간 |
| --- | --- | --- | --- | --- |
| 파티 | 199 | 661 | 127곳 | 301~348, 350~428, 430~660 |
| 병종 | 366 | 14404 | 575곳 | 넓음(PCTF·pandol이 큰 번호 사용) |
| 세력 | 70 | 202 | 54곳 | 104~119, 121~150, 156~199 |
| 퀘스트 | 24 | 26 | 0 | — |

- `p_snake_stronghold`에 직접 쓰는 슬롯: 0, 7, 10, 11, 54.
- 전역 변수 1,775개. 새 변수는 이 저장소 방식(배치 파일로 목록 끝에 고정, `features_layout.json`·`tweaks_layout.json`)으로만 더한다.
- 계산된 접근이 많아 '비어 보이는 슬롯'을 확정할 수 없다. OSO는 **기존 슬롯을 쓰지 않고 새 전역 변수와 새 보관용 병종의 슬롯**에 상태를 둔다(OSO_01 7절).

## 9. 확인하지 못한 것 → P1에서 확인 (2026-11-28, `OSO_13_IMPLEMENTATION_LOG.md` P1 7절)

| 항목 | 결과 |
| --- | --- |
| 요새가 공성·습격 대상인지 | **아님**(정적 분석). AI가 거점을 고르는 범위는 파티 22~169(도시 22~39, 성 40~79, 마을 80~169)이고 요새는 177. 요새를 목표로 정하는 연산도 없다. 플래그 16384는 `pf_always_visible`(지도에 항상 보임) |
| 정지 요새 주둔군 부상 회복 | 엔진이 회복시킨다(게임 내: 30명 → 약 134시간 뒤 2명) |
| 파티 스택 수 한도 | 40종 이상(게임 내: 임시 파티에 병종 40종 → 스택 40개). 그 이상은 미확인 |
| 보관 병종 인벤토리 | 106칸(장비 10 + 인벤토리 96), 전리품 화면에서 96칸 스크롤 표시(게임 내) |
| 화면·미션 템플릿 슬롯 사용 | 미집계(OSO는 기존 슬롯을 쓰지 않아 영향 없음) |

## 출처

- 설치본 `E:\SteamLibrary\steamapps\common\MountBlade Warband\Modules\Prophesy of Pendor Complete`의 `menus.txt`·`scripts.txt`·`simple_triggers.txt`·`conversation.txt`·`troops.txt`·`parties.txt`(2026-11-28 해석)
- `docs/pendor-tweaks-design.md` 15절(예산 보고서 주둔군 임금), 17절(요새 재건)
