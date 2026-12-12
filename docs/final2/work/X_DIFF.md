# X 1항: 뜻이 바뀐 기존 레코드 (fin7 → er2)

Dec 11, 2026 · @claude

`fin7` 뒤에 생성기가 **기존 레코드**를 어디서 바꿨는지를 가려낸 결과다. 새 레코드(목록 끝에 덧붙은 것)는 세지 않는다. 기준점은 Warband 1.174 + WSE2 x64 + PoP 3.9.5 Complete, 견준 빌드는 `build\fin7`(2026-12-05)과 `build\final2\base`(커밋 `d68b01c`의 생성기로 다시 만든 것, txt가 설치본 `build\er2\module`과 같음), 기준일 2026-12-11. 이 표의 레코드는 모두 범위 원장의 어느 줄로 설명돼야 하고, 설명되지 않는 것은 지적이다.

## 1. 방법

| 대상 | 방법 | 도구 |
| --- | --- | --- |
| 새 단계(19~23) | 단계 입력 폴더와 출력 폴더를 줄 단위로 견줌. 파일 끝에 덧붙은 줄과 머리의 개수 줄을 빼고 남는 묶음이 그 단계가 고친 기존 레코드 | `stage_diff.py` |
| 옛 단계(9~18) | `fin7\module` ↔ `base\base18`. 참조 번호를 이름으로 풀어(태그 붙은 피연산자, 연산 시그니처로 가린 태그 없는 ID, 대화 화자, 전투 템플릿 출현 아이템) 같은 이름의 레코드끼리 견줌. 연산이 없는 자료 파일·csv·ini는 줄 단위 | `sem_diff.py`(`wbfmt.py`·`sigs.py` 사용, 기호화는 `merge.py`와 같은 방식) |
| 처음 달라지는 단계 | 두 빌드의 단계 폴더(`09_pctf`~`base17`)를 차례로 같은 방법으로 견줘, 레코드가 처음 달라지는 단계를 붙임 | `attrib.py` |

비교기의 확인.

| 확인 | 결과 |
| --- | --- |
| 자기 시험(`sem_diff.py --selftest`) | 12건 통과. 같아야 하는 사례 4(태그 붙은 참조·태그 없는 `call_script` 인자·전역 변수 번호·목록 끝 표식이 밀린 것), 달라야 하는 사례 6(같은 번호가 다른 레코드를 가리킴, 상수 값·연산 코드·연산 수가 바뀜, 종류 없는 자리의 정수), 순서 검사 2 |
| 같은 폴더끼리(`base18` ↔ `base18`) | 차이 0 |
| 두 방법의 맞대기(`base18` → `19_rtc`) | 줄 단위 비교와 뜻 비교가 같은 레코드를 짚음: 스크립트 3, 화면 1(`prsnt_mod_options`), 전투 템플릿 9, 메뉴 4(줄 단위 비교는 이웃한 두 메뉴를 한 묶음으로 셈) |
| 가르지 못한 차이 | 없음(옛 단계 비교에서 뜻이 달라진 기존 레코드 46개. 그만두는 기준 200개에 못 미침) |

## 2. 새 단계가 건드린 기존 레코드

뜻 비교(`sem_diff.py`, 단계 앞뒤의 쌓인 상태끼리)로 센 것. 줄 단위 비교의 '묶음'은 한 레코드 안의 떨어진 줄을 따로 세므로 수가 다르다.

| 단계 | 뜻이 달라진 기존 레코드(파일별) | 없어진 레코드 | 자리가 바뀐 이름 |
| --- | --- | --- | --- |
| 19 전장 지휘 | menus.txt 4, mission_templates.txt 9, presentations.txt 1, scripts.txt 3 (모두 17) | 0 | 0 |
| 20 외교 | conversation.txt 57, menus.txt 22, mission_templates.txt 4, presentations.txt 8, scripts.txt 82, simple_triggers.txt 19 (모두 192) | 0 | 0 |
| 21 야영 메뉴 | menus.txt 1 (모두 1) | 0 | 0 |
| 22 병사 AI | mission_templates.txt 9, presentations.txt 1 (모두 10) | 0 | 0 |
| 23 중립 국가 | menus.txt 5, scripts.txt 6 (모두 11) | 0 | 0 |

아래는 줄 단위 비교(`stage_diff.py`)가 짚은 레코드 이름이다.

### 19 전장 지휘 (`base18` → `19_rtc`)

| 파일 | 덧붙은 줄 | 기존 줄을 건드린 묶음 | 건드린 기존 레코드 |
| --- | --- | --- | --- |
| `languages/en/ui.csv` | 19 | 0 | 없음 |
| `languages/ko/ui.csv` | 19 | 0 | 없음 |
| `menus.txt` | 0 | 3 | `menu_simple_encounter`, `menu_join_battle`, `menu_ip_deploy` |
| `mission_templates.txt` | 0 | 39 | `mst_lead_charge`, `mst_village_attack_bandits`, `mst_village_raid`, `mst_besiege_inner_battle_castle`, `mst_besiege_inner_battle_town_center`, `mst_castle_attack_walls_defenders_sally`, `mst_castle_attack_walls_belfry`, `mst_castle_attack_walls_ladder`, `mst_bandit_lair` |
| `presentations.txt` | 10 | 2 | `prsnt_mod_options` |
| `quick_strings.txt` | 66 | 0 | 없음 |
| `scripts.txt` | 58 | 3 | `count_mission_casualties_from_agents`, `print_kill_count_to_s0`, `pf_print_kill_count_to_s0_new` |
| `troops.txt` | 7 | 0 | 없음 |
| `variables.txt` | 281 | 0 | 없음 |

### 20 외교 (`base19` → `20_dpl`)

| 파일 | 덧붙은 줄 | 기존 줄을 건드린 묶음 | 건드린 기존 레코드 |
| --- | --- | --- | --- |
| `conversation.txt` | 8 | 45 | `dlga_start:close_window`, `dlga_event_triggered:award_fief_to_vassal`, `dlga_award_fief_to_vassal:award_fief_to_vassal_2.1`, `dlga_center_captured_rebellion_2:close_window`, `dlga_pretender_progress:pretender_progress_2`, `dlga_pretender_quit_rebel:close_window`, `dlga_member_intel_liaison_results:member_intel_liaison`, `dlga_minister_issues:minister_talk.1`, `dlga_minister_talk:combined_political_quests`, `dlga_minister_talk:minister_diplomatic_kingdoms`, `dlga_minister_talk:minister_replace`, `dlga_minister_change_marshal_choose:minister_pretalk`, `dlga_minister_emissary_select:minister_emissary_dispatch`, `dlga_minister_grant_fief_select_recipient:minister_grant_fief_select_recipient_choice`, `dlga_event_triggered:companion_rejoin_response.2`, `dlga_lord_prison_break_confirm_4:close_window`, `dlga_party_encounter_lord_hostile_attacker_2:lord_recruit_1_relation`, `dlga_start:lord_requests_recruitment`, `dlga_lord_start:lord_pretalk`, `dlga_lord_start:lord_talk`, `dlga_lord_denounce_2:lord_denounce_3`, `dlga_lord_internal_politics_plyr_choose_candidate_select:lord_internal_politics_pretalk.1`, `dlga_lord_internal_politics_plyr_choose_candidate_select:lord_internal_politics_support_same_acknowledge`, `dlga_lord_internal_politics_plyr_request_support:lord_pretalk.2`, `dlga_lord_recruit_2:lord_recruit_quarrel_describe`, `dlga_lord_ask_resign_marshalship:lord_pretalk`, `dlga_lord_talk_ask_location_2:lord_talk_ask_location_3`, `dlga_lord_strategy_follow_evaluation:lord_strategy_follow_up`, `dlga_lord_strategy_follow_up:lord_talk_replace_marshal`, `dlga_knight_offer_join:knight_offer_join_2`, `dlga_lord_give_conclude:lord_give_conclude_2`, `dlga_lord_talk:defeat_lord_answer_2`, `dlga_lady_relations:lady_pretalk`, `dlga_lady_restore_relation_2:lady_restore_relation_2b`, `dlga_seneschal_ask_location_2:seneschal_ask_location_3`, `dlga_prison_guard_visit_break:close_window`, `dlga_start:close_window.32`, `dlga_minstrel_gossip_maiden_selected_2:minstrel_postgossip.1`, `dlga_minstrel_postgossip:minstrel_duel_confirm`, `dlga_mayor_investment_possible:mayor_investment`, `dlga_mayor_info_lord:mayor_info_talk`, `dlga_mayor_political_talk:mayor_political_questions`, `dlga_village_elder_tell_enemies:village_elder_tell_enemies`, `dlga_prisoner_chat_2:prisoner_chat_noble`, `dlga_member_talk:member_toggle_weapons` |
| `dialog_states.txt` | 2 | 0 | 없음 |
| `factions.txt` | 0 | 19 | `fac_kingdom_1`, `fac_kingdom_2`, `fac_kingdom_3`, `fac_kingdom_4`, `fac_kingdom_5`, `fac_rebel_peasants`, `fac_noldor_elves`, `fac_barclay`, `fac_veccavia`, `fac_melitine`, `fac_adventurers`, `fac_robber_knights`, `fac_mett_renegades`, `fac_jatu`, `fac_mystmountain`, `fac_singalians`, `fac_heretics`, `fac_snake_cult`, `fac_noldor_castle` |
| `menus.txt` | 2 | 21 | `menu_lord_relations`, `menu_faction_orders`, `menu_testers_cheat`, `menu_camp_cheat`, `menu_camp_action`, `menu_simple_encounter`, `menu_encounter_retreat`, `menu_battle_debrief`, `menu_total_victory`, `menu_total_defeat`, `menu_join_battle`, `menu_castle_meeting`, `menu_castle_taken_2`, `menu_siege_started_defender`, `menu_village`, `menu_town`, `menu_sneak_into_town_caught_ran_away`, `menu_captivity_start_wilderness_defeat`, `menu_question_peace_offer`, `menu_notification_faction_defeated`, `menu_notification_player_faction_political_issue_resolved_for_player` |
| `mission_templates.txt` | 0 | 5 | `mst_town_center`, `mst_lead_charge`, `mst_castle_visit`, `mst_arena_melee_fight` |
| `party_templates.txt` | 20 | 0 | 없음 |
| `presentations.txt` | 20 | 9 | `prsnt_set_vassal_title`, `prsnt_banner_selection`, `prsnt_marshall_selection`, `prsnt_retirement`, `prsnt_relations_with_factions`, `prsnt_relations_with_lords_by_faction`, `prsnt_faction_relations_report`, `prsnt_dfes` |
| `quick_strings.txt` | 273 | 0 | 없음 |
| `scripts.txt` | 52 | 82 | `game_event_simulate_battle`, `game_event_battle_end`, `order_best_besieger_party_to_guard_center`, `game_event_detect_party`, `game_event_undetect_party`, `game_get_troop_note`, `game_get_faction_note`, `game_context_menu_get_buttons`, `party_remove_all_companions`, `faction_get_number_of_armies`, `get_quest`, `get_dynamic_quest`, `get_political_quest`, `cf_troop_get_random_enemy_troop_with_occupation`, `cf_get_random_lord_in_a_center_with_faction`, `cf_get_random_lord_except_king_with_faction`, `cf_get_random_lord_from_another_faction_in_a_center`, `change_troop_faction`, `give_center_to_lord`, `cf_reinforce_party`, `village_set_state`, `process_village_raids`, `process_sieges`, `allow_vassals_to_join_indoor_battle`, `process_kingdom_parties_ai`, `begin_assault_on_center`, `decide_faction_ai`, `diplomacy_start_war_between_kingdoms`, `diplomacy_party_attacks_neutral`, `party_calculate_and_set_nearby_friend_enemy_follower_strengths`, `init_ai_calculation`, `recalculate_ais`, `randomly_start_war_peace_new`, `enter_court`, `enter_court_castle`, `abort_quest`, `troop_get_family_relation_to_troop`, `init_town_agent`, `assign_lords_to_empty_centers`, `activate_player_faction`, `agent_reassign_team`, `start_quest`, `update_volunteer_troops_in_village`, `update_troop_political_notes`, `update_all_notes`, `spawn_deserters`, `event_player_captured_as_prisoner`, `add_log_entry`, `get_manhunt_information_to_s15`, `evaluate_realm_stability`, `battle_political_consequences`, `calculate_troop_political_factors_for_liege`, `cf_troop_can_intrigue`, `troop_change_relation_with_troop`, `appoint_faction_marshall`, `faction_conclude_feast`, `npc_decision_checklist_party_ai`, `npc_decision_checklist_peace_or_war`, `faction_follows_controversial_policy`, `add_rumor_string_to_troop_notes` … 모두 82개 |
| `simple_triggers.txt` | 0 | 19 | `#8`, `#12`, `#18`, `#26`, `#31`, `#34`, `#36`, `#42`, `#45`, `#51`, `#53`, `#56`, `#62`, `#77`, `#94`, `#102`, `#122`, `#128`, `#183` |
| `troops.txt` | 987 | 0 | 없음 |
| `variables.txt` | 15 | 0 | 없음 |

### 21 야영 메뉴 (`base20` → `21_menu`)

| 파일 | 덧붙은 줄 | 기존 줄을 건드린 묶음 | 건드린 기존 레코드 |
| --- | --- | --- | --- |
| `menus.txt` | 4 | 1 | `menu_camp_action` |

### 22 병사 AI (`base21` → `22_sai`)

| 파일 | 덧붙은 줄 | 기존 줄을 건드린 묶음 | 건드린 기존 레코드 |
| --- | --- | --- | --- |
| `mission_templates.txt` | 0 | 31 | `mst_lead_charge`, `mst_village_attack_bandits`, `mst_village_raid`, `mst_besiege_inner_battle_castle`, `mst_besiege_inner_battle_town_center`, `mst_castle_attack_walls_defenders_sally`, `mst_castle_attack_walls_belfry`, `mst_castle_attack_walls_ladder`, `mst_bandit_lair` |
| `presentations.txt` | 5 | 2 | `prsnt_mod_options` |
| `quick_strings.txt` | 18 | 0 | 없음 |
| `scripts.txt` | 20 | 0 | 없음 |
| `variables.txt` | 117 | 0 | 없음 |

### 23 중립 국가 (`base22` → `23_nfr`)

| 파일 | 덧붙은 줄 | 기존 줄을 건드린 묶음 | 건드린 기존 레코드 |
| --- | --- | --- | --- |
| `conversation.txt` | 2 | 0 | 없음 |
| `dialog_states.txt` | 1 | 0 | 없음 |
| `menus.txt` | 0 | 5 | `menu_total_victory`, `menu_total_defeat`, `menu_castle_outside`, `menu_town`, `menu_camp_mods` |
| `party_templates.txt` | 78 | 0 | 없음 |
| `presentations.txt` | 20 | 0 | 없음 |
| `quick_strings.txt` | 106 | 0 | 없음 |
| `scripts.txt` | 36 | 6 | `cf_reinforce_party`, `finish_quest`, `fail_quest`, `dfes_mend`, `dpl_gift`, `dpl_donate` |
| `troops.txt` | 7 | 0 | 없음 |
| `variables.txt` | 86 | 0 | 없음 |

## 3. 옛 단계에서 뜻이 달라진 기존 레코드

### 3-1. 이름 목록의 순서

| 종류 | A 개수 | B 개수 | 자리가 바뀌거나 없어진 이름 |
| --- | --- | --- | --- |
| var | 2716 | 2716 | 182개: 1672번 `ptw_pad_45` → `ptw_battle_flag`, 1673번 `ptw_pad_46` → `ptw_acc_food_use_pct`, 1674번 `ptw_pad_47` → `ptw_ui_food_use_pct`, 1675번 `ptw_pad_48` → `ptw_food_use_pct` … |
| str | 5134 | 5134 | 없음 |
| qstr | 6826 | 6996 | 2784개: 4042번 `qstr_ptw_info_head` → `qstr_ptw_battle_xp_pct`, 4043번 `qstr_ptw_info_0` → `qstr_ptw_train_xp_pct`, 4044번 `qstr_ptw_info_1` → `qstr_ptw_food_use_pct` … |
| itm | 2835 | 2835 | 없음 |
| trp | 3242 | 3242 | 없음 |
| fac | 76 | 76 | 없음 |
| qst | 89 | 89 | 없음 |
| pt | 214 | 214 | 없음 |
| p | 256 | 256 | 없음 |
| scn | 489 | 489 | 없음 |
| mst | 57 | 57 | 없음 |
| menu | 398 | 398 | 없음 |
| script | 1328 | 1337 | 242개: 1086번 `omcs_init` → `oso_ck_bonus`, 1087번 `omcs_init2` → `oso_cks_get`, 1088번 `omcs_mode` → `oso_cks_add`, 1089번 `omcs_avail` → `oso_cks_cost`, 1090번 `omcs_army_ok` → `oso_cks_apply` … |
| psys | 90 | 90 | 없음 |
| spr | 1271 | 1271 | 없음 |
| snd | 644 | 644 | 없음 |
| prsnt | 133 | 134 | 27개: 106번 `prsnt_omcs_hq` → `prsnt_oso_ckstat`, 107번 `prsnt_omcs_settings` → `prsnt_omcs_hq`, 108번 `prsnt_omcs_config` → `prsnt_omcs_settings`, 109번 `prsnt_omcs_list` → `prsnt_omcs_config` … |
| tab | 62 | 62 | 없음 |
| state | 2383 | 2383 | 없음 |

- 세이브에 번호로 남는 종류(전역 변수, 병종, 아이템, 세력, 퀘스트, 부대 틀, 부대, 장면)는 자리가 그대로다. 전역 변수의 182개는 채움 칸의 이름이 바뀐 것이다: `ptw_pad_45`~`52` 8칸이 Tweaks의 새 변수가 됐고, `omcs_pad_0`~`43` 자리 44칸이 OSO의 새 변수가 되면서 남은 채움 칸 130개의 이름 번호가 당겨졌다(개수 2,716은 그대로).
- 빠른 문자열·스크립트·화면은 각 단계가 자기 출력 끝에 덧붙이므로 뒤 단계의 것이 밀린다(세이브에 번호로 남지 않는 종류). 이 종류의 번호를 세이브 변수나 슬롯에 담는 곳은 없다(4절 X-Q3).

### 3-2. 달라진 레코드와 처음 달라지는 단계

| 처음 달라지는 단계 | 파일 | 레코드 | 차이 |
| --- | --- | --- | --- |
| 9 PCTF | `presentations.txt` | `prsnt_pctf_settings` | 트리거 3 → 3개: replace 트리거 0~2 → 0~2 |
| 9 PCTF | `scripts.txt` | `game_get_troop_wage` | 연산 119 → 119개, 처음 다른 연산 5번째 |
| 9 PCTF | `scripts.txt` | `game_get_total_wage` | 연산 26 → 26개, 처음 다른 연산 2번째 |
| 9 PCTF | `scripts.txt` | `game_get_upgrade_cost` | 연산 57 → 57개, 처음 다른 연산 25번째 |
| 9 PCTF | `scripts.txt` | `wse_window_opened` | 연산 16 → 31개, 처음 다른 연산 14번째 |
| 9 PCTF | `scripts.txt` | `pctf_lv_apply` | 연산 18 → 520개, 처음 다른 연산 6번째 |
| 9 PCTF | `scripts.txt` | `pctf_x_new` | 연산 38 → 38개, 처음 다른 연산 8번째 |
| 9 PCTF | `scripts.txt` | `pctf_leaf_sync` | 연산 43 → 545개, 처음 다른 연산 32번째 |
| 9 PCTF | `scripts.txt` | `pctf_leaf_off` | 연산 90 → 100개, 처음 다른 연산 48번째 |
| 10 pandol 기능 | `languages/en/game_menus.csv` | `menu_simple_encounter|` | replace A 354~354 → B 354~354 |
| 10 pandol 기능 | `languages/en/game_menus.csv` | `menu_join_battle|` | replace A 379~379 → B 379~379 |
| 11 Tweaks | `presentations.txt` | `prsnt_ptw_settings` | 트리거 3 → 3개: replace 트리거 0~0 → 0~0; replace 트리거 2~2 → 2~2 |
| 11 Tweaks | `quick_strings.txt` | `qstr_ptw_info_head` | insert A 4044~4043 → B 4044~4046 |
| 11 Tweaks | `scripts.txt` | `party_give_xp_and_gold` | 연산 38 → 42개, 처음 다른 연산 1번째 |
| 11 Tweaks | `scripts.txt` | `count_mission_casualties_from_agents` | 연산 89 → 93개, 처음 다른 연산 0번째 |
| 11 Tweaks | `scripts.txt` | `ptw_validate` | 연산 183 → 198개, 처음 다른 연산 182번째 |
| 11 Tweaks | `scripts.txt` | `ptw_reset` | 연산 42 → 45개, 처음 다른 연산 42번째 |
| 11 Tweaks | `scripts.txt` | `ptw_tick` | 연산 203 → 224개, 처음 다른 연산 0번째 |
| 11 Tweaks | `simple_triggers.txt` | `simple_triggers.txt#64` | replace A 64~64 → B 64~64 |
| 11 Tweaks | `variables.txt` | `ptw_pad_45` | replace A 1673~1680 → B 1673~1680 |
| 12 UIS | `item_kinds1.txt` | `itm_baggage_train` | replace A 487~487 → B 487~487 |
| 12 UIS | `scripts.txt` | `uis_match` | 연산 289 → 288개, 처음 다른 연산 7번째 |
| 12 UIS | `scripts.txt` | `uis_price` | 연산 185 → 190개, 처음 다른 연산 173번째 |
| 14 latefix까지 | `languages/ko/game_menus.csv` | `menu_simple_encounter|` | replace A 354~354 → B 354~354 |
| 14 latefix까지 | `languages/ko/game_menus.csv` | `menu_join_battle|` | replace A 379~379 → B 379~379 |
| 14 latefix까지 | `module_controls_template.ini` | `(파일)` | B에만 있음 |
| 14 latefix까지 | `scripts.txt` | `wse_savegame_loaded` | 연산 1590 → 1595개, 처음 다른 연산 4번째 |
| 16 OSO까지 | `factions.txt` | `fac_player_knights` | replace A 129~129 → B 129~129 |
| 16 OSO까지 | `languages/en/factions.csv` | `fac_player_knights|` | delete A 62~62 → B 62~61 |
| 16 OSO까지 | `languages/en/troops.csv` | `trp_player_knight|` | delete A 693~694 → B 693~692 |
| 16 OSO까지 | `languages/en/troops.csv` | `trp_player_sergeant|` | delete A 807~808 → B 805~804 |
| 16 OSO까지 | `languages/en/troops.csv` | `trp_player_knight_save|` | delete A 2218~2221 → B 2214~2213 |
| 16 OSO까지 | `languages/ko/factions.csv` | `fac_player_knights|` | delete A 62~62 → B 62~61 |
| 16 OSO까지 | `languages/ko/troops.csv` | `trp_player_knight|` | delete A 693~694 → B 693~692 |
| 16 OSO까지 | `languages/ko/troops.csv` | `trp_player_sergeant|` | delete A 807~808 → B 805~804 |
| 16 OSO까지 | `languages/ko/troops.csv` | `trp_player_knight_save|` | delete A 2218~2221 → B 2214~2213 |
| 16 OSO까지 | `menus.txt` | `menu_camp` | 머리(글·연산) 다름 |
| 16 OSO까지 | `menus.txt` | `menu_stronghold` | 머리(글·연산) 다름 |
| 16 OSO까지 | `menus.txt` | `menu_upgrade_screen` | 머리(글·연산) 다름 |
| 16 OSO까지 | `presentations.txt` | `prsnt_oso_settings` | 트리거 3 → 3개: replace 트리거 0~0 → 0~0; replace 트리거 2~2 → 2~2 |
| 16 OSO까지 | `presentations.txt` | `prsnt_oso_config` | 트리거 3 → 3개: replace 트리거 0~0 → 0~0; replace 트리거 2~2 → 2~2 |
| 16 OSO까지 | `presentations.txt` | `prsnt_oso_report` | 트리거 3 → 3개: replace 트리거 0~0 → 0~0 |
| 16 OSO까지 | `presentations.txt` | `prsnt_oso_eximp` | 트리거 3 → 3개: replace 트리거 0~0 → 0~0 |
| 16 OSO까지 | `presentations.txt` | `prsnt_oso_orders` | 트리거 3 → 3개: replace 트리거 0~0 → 0~0; replace 트리거 2~2 → 2~2 |
| 16 OSO까지 | `presentations.txt` | `prsnt_oso_cheat` | 트리거 3 → 3개: replace 트리거 0~0 → 0~0; replace 트리거 2~2 → 2~2 |
| 16 OSO까지 | `quick_strings.txt` | `qstr_oso_hq_convert` | replace A 4230~4230 → B 4233~4233 |
| 16 OSO까지 | `quick_strings.txt` | `qstr_oso_rc_path` | replace A 4535~4535 → B 4538~4538 |
| 16 OSO까지 | `quick_strings.txt` | `qstr_oso_cl_rc_knight` | insert A 4770~4769 → B 4773~4816 |
| 16 OSO까지 | `quick_strings.txt` | `qstr_oso_op_susp` | insert A 4923~4922 → B 4970~5012 |
| 16 OSO까지 | `quick_strings.txt` | `qstr_oso_f_orders` | insert A 5024~5023 → B 5114~5117 |
| 16 OSO까지 | `quick_strings.txt` | `qstr_oso_ck_c0` | replace A 5107~5131 → B 5201~5251 |
| 16 OSO까지 | `scripts.txt` | `game_start` | 연산 2720 → 2725개, 처음 다른 연산 2717번째 |
| 16 OSO까지 | `scripts.txt` | `prepare_dummy_and_wardrobe_for_upgrade` | 연산 49 → 56개, 처음 다른 연산 21번째 |
| 16 OSO까지 | `scripts.txt` | `oso_validate` | 연산 53 → 49개, 처음 다른 연산 42번째 |
| 16 OSO까지 | `scripts.txt` | `oso_recruit_calc` | 연산 62 → 62개, 처음 다른 연산 9번째 |
| 16 OSO까지 | `scripts.txt` | `oso_daily` | 연산 48 → 49개, 처음 다른 연산 0번째 |
| 16 OSO까지 | `scripts.txt` | `oso_cfg_default` | 연산 156 → 200개, 처음 다른 연산 156번째 |
| 16 OSO까지 | `scripts.txt` | `oso_cfg_load` | 연산 319 → 407개, 처음 다른 연산 314번째 |
| 16 OSO까지 | `scripts.txt` | `oso_cfg_save` | 연산 163 → 208개, 처음 다른 연산 161번째 |
| 16 OSO까지 | `scripts.txt` | `oso_ei_import` | 연산 653 → 713개, 처음 다른 연산 58번째 |
| 16 OSO까지 | `scripts.txt` | `oso_ord_pick` | 연산 26 → 20개, 처음 다른 연산 12번째 |
| 16 OSO까지 | `scripts.txt` | `oso_nb_troop` | 연산 26 → 87개, 처음 다른 연산 0번째 |
| 16 OSO까지 | `scripts.txt` | `oso_imp_do` | 연산 98 → 99개, 처음 다른 연산 98번째 |
| 16 OSO까지 | `scripts.txt` | `oso_ck_setcat` | 연산 177 → 296개, 처음 다른 연산 1번째 |
| 16 OSO까지 | `scripts.txt` | `oso_ck_back` | 연산 18 → 71개, 처음 다른 연산 0번째 |
| 16 OSO까지 | `scripts.txt` | `oso_set_write` | 연산 209 → 253개, 처음 다른 연산 159번째 |
| 16 OSO까지 | `scripts.txt` | `oso_set_read` | 연산 380 → 468개, 처음 다른 연산 358번째 |
| 16 OSO까지 | `scripts.txt` | `oso_ps_prep` | 연산 37 → 37개, 처음 다른 연산 34번째 |
| 16 OSO까지 | `troops.txt` | `trp_player_knight` | replace A 2432~2432 → B 2432~2432 |
| 16 OSO까지 | `troops.txt` | `trp_player_sergeant` | replace A 2831~2831 → B 2831~2831 |
| 16 OSO까지 | `troops.txt` | `trp_player_knight_save` | replace A 8165~8165 → B 8165~8165 |
| 16 OSO까지 | `troops.txt` | `trp_player_sergeant_save` | replace A 8172~8172 → B 8172~8172 |
| 17 OMCS까지 | `quick_strings.txt` | `qstr_omcs_title` | insert A 5397~5396 → B 5517~5566 |
| 17 OMCS까지 | `scripts.txt` | `omcs_banner_all` | 연산 30 → 55개, 처음 다른 연산 0번째 |
| 17 OMCS까지 | `variables.txt` | `omcs_pad_0` | insert A 2227~2226 → B 2227~2270 |
| 17 OMCS까지 | `variables.txt` | `omcs_pad_130` | delete A 2357~2400 → B 2401~2400 |

### 3-3. 옛 단계가 새로 건드린 원본 레코드

9단계 앞 상태(`build\txt` + 오버레이의 txt)와 견줘, `fin7` 때는 원본 그대로였는데 지금은 옛 단계(9~18)가 고치는 원본 레코드는 3개다: `count_mission_casualties_from_agents`·`party_give_xp_and_gold`(11단계 Tweaks), `prepare_dummy_and_wardrobe_for_upgrade`(16단계 OSO). 옛 단계가 고치는 기존 레코드는 모두 492개(`fin7` 때 489개)이고, 고치다가 원본으로 돌아간 것은 없다.

### 3-4. 여러 단계가 고친 기존 레코드

새 단계(19~23)가 고친 기존 레코드 가운데 다른 단계도 고치는 것 177개(새 단계 둘 이상이 고친 것 18개). 적용 순서와 `expect` 검사를 G1b의 X 2항에서 본다.

| 파일 | 레코드 | 고친 새 단계 | 옛 단계(9~18)도 고침 |
| --- | --- | --- | --- |
| `conversation.txt` | `dlga_award_fief_to_vassal:award_fief_to_vassal_2.1` | 20 외교 | 예 |
| `conversation.txt` | `dlga_center_captured_rebellion_2:close_window` | 20 외교 | 예 |
| `conversation.txt` | `dlga_event_triggered:award_fief_to_vassal` | 20 외교 | 예 |
| `conversation.txt` | `dlga_event_triggered:companion_rejoin_response.2` | 20 외교 | 예 |
| `conversation.txt` | `dlga_knight_offer_join:knight_offer_join_2` | 20 외교 | 예 |
| `conversation.txt` | `dlga_lady_relations:lady_pretalk` | 20 외교 | 예 |
| `conversation.txt` | `dlga_lady_restore_relation_2:lady_restore_relation_2b` | 20 외교 | 예 |
| `conversation.txt` | `dlga_lord_ask_resign_marshalship:lord_pretalk` | 20 외교 | 예 |
| `conversation.txt` | `dlga_lord_denounce_2:lord_denounce_3` | 20 외교 | 예 |
| `conversation.txt` | `dlga_lord_give_conclude:lord_give_conclude_2` | 20 외교 | 예 |
| `conversation.txt` | `dlga_lord_internal_politics_plyr_choose_candidate_select:lord_internal_politics_pretalk.1` | 20 외교 | 예 |
| `conversation.txt` | `dlga_lord_internal_politics_plyr_choose_candidate_select:lord_internal_politics_support_same_acknowledge` | 20 외교 | 예 |
| `conversation.txt` | `dlga_lord_internal_politics_plyr_request_support:lord_pretalk.2` | 20 외교 | 예 |
| `conversation.txt` | `dlga_lord_prison_break_confirm_4:close_window` | 20 외교 | 예 |
| `conversation.txt` | `dlga_lord_recruit_2:lord_recruit_quarrel_describe` | 20 외교 | 예 |
| `conversation.txt` | `dlga_lord_start:lord_pretalk` | 20 외교 | 예 |
| `conversation.txt` | `dlga_lord_start:lord_talk` | 20 외교 | 예 |
| `conversation.txt` | `dlga_lord_strategy_follow_evaluation:lord_strategy_follow_up` | 20 외교 | 예 |
| `conversation.txt` | `dlga_lord_strategy_follow_evaluation:lord_strategy_follow_up.1` | 20 외교 | 예 |
| `conversation.txt` | `dlga_lord_strategy_follow_evaluation:lord_strategy_follow_up.2` | 20 외교 | 예 |
| `conversation.txt` | `dlga_lord_strategy_follow_evaluation:lord_strategy_follow_up.3` | 20 외교 | 예 |
| `conversation.txt` | `dlga_lord_strategy_follow_evaluation:lord_strategy_follow_up.4` | 20 외교 | 예 |
| `conversation.txt` | `dlga_lord_strategy_follow_evaluation:lord_talk` | 20 외교 | 예 |
| `conversation.txt` | `dlga_lord_strategy_follow_up:lord_talk_replace_marshal` | 20 외교 | 예 |
| `conversation.txt` | `dlga_lord_talk:defeat_lord_answer_2` | 20 외교 | 예 |
| `conversation.txt` | `dlga_lord_talk_ask_location_2:lord_talk_ask_location_3` | 20 외교 | 예 |
| `conversation.txt` | `dlga_mayor_info_lord:mayor_info_talk` | 20 외교 | 예 |
| `conversation.txt` | `dlga_mayor_investment_possible:mayor_investment` | 20 외교 | 예 |
| `conversation.txt` | `dlga_mayor_political_talk:mayor_political_questions` | 20 외교 | 예 |
| `conversation.txt` | `dlga_member_intel_liaison_results:member_intel_liaison` | 20 외교 | 예 |
| `conversation.txt` | `dlga_minister_change_marshal_choose:minister_pretalk` | 20 외교 | 예 |
| `conversation.txt` | `dlga_minister_change_marshal_choose:minister_pretalk.1` | 20 외교 | 예 |
| `conversation.txt` | `dlga_minister_change_marshal_choose:minister_pretalk.2` | 20 외교 | 예 |
| `conversation.txt` | `dlga_minister_emissary_select:minister_emissary_dispatch` | 20 외교 | 예 |
| `conversation.txt` | `dlga_minister_grant_fief_select_recipient:minister_grant_fief_select_recipient_choice` | 20 외교 | 예 |
| `conversation.txt` | `dlga_minister_issues:minister_talk.1` | 20 외교 | 예 |
| `conversation.txt` | `dlga_minister_talk:combined_political_quests` | 20 외교 | 예 |
| `conversation.txt` | `dlga_minister_talk:minister_diplomatic_kingdoms` | 20 외교 | 예 |
| `conversation.txt` | `dlga_minister_talk:minister_grant_fief` | 20 외교 | 예 |
| `conversation.txt` | `dlga_minister_talk:minister_grant_self_fief` | 20 외교 | 예 |
| `conversation.txt` | `dlga_minister_talk:minister_indict` | 20 외교 | 예 |
| `conversation.txt` | `dlga_minister_talk:minister_replace` | 20 외교 | 예 |
| `conversation.txt` | `dlga_minister_talk:minister_replace.1` | 20 외교 | 예 |
| `conversation.txt` | `dlga_minstrel_gossip_maiden_selected_2:minstrel_postgossip.1` | 20 외교 | 예 |
| `conversation.txt` | `dlga_minstrel_gossip_maiden_selected_2:minstrel_postgossip.2` | 20 외교 | 예 |
| `conversation.txt` | `dlga_minstrel_postgossip:minstrel_duel_confirm` | 20 외교 | 예 |
| `conversation.txt` | `dlga_party_encounter_lord_hostile_attacker_2:lord_recruit_1_relation` | 20 외교 | 예 |
| `conversation.txt` | `dlga_pretender_progress:pretender_progress_2` | 20 외교 | 예 |
| `conversation.txt` | `dlga_pretender_quit_rebel:close_window` | 20 외교 | 예 |
| `conversation.txt` | `dlga_prison_guard_visit_break:close_window` | 20 외교 | 예 |
| `conversation.txt` | `dlga_prisoner_chat_2:prisoner_chat_noble` | 20 외교 | 예 |
| `conversation.txt` | `dlga_seneschal_ask_location_2:seneschal_ask_location_3` | 20 외교 | 예 |
| `conversation.txt` | `dlga_start:close_window.32` | 20 외교 | 예 |
| `conversation.txt` | `dlga_start:lord_requests_recruitment` | 20 외교 | 예 |
| `conversation.txt` | `dlga_village_elder_tell_enemies:village_elder_tell_enemies` | 20 외교 | 예 |
| `menus.txt` | `menu_battle_debrief` | 20 외교 | 예 |
| `menus.txt` | `menu_camp_action` | 20 외교, 21 야영 메뉴 | 예 |
| `menus.txt` | `menu_camp_cheat` | 20 외교 | 예 |
| `menus.txt` | `menu_captivity_start_wilderness_defeat` | 20 외교 | 예 |
| `menus.txt` | `menu_castle_meeting` | 20 외교 | 예 |
| `menus.txt` | `menu_castle_outside` | 23 중립 국가 | 예 |
| `menus.txt` | `menu_castle_taken_2` | 20 외교 | 예 |
| `menus.txt` | `menu_character_report` | 20 외교 | 예 |
| `menus.txt` | `menu_encounter_retreat` | 20 외교 | 예 |
| `menus.txt` | `menu_faction_orders` | 20 외교 | 예 |
| `menus.txt` | `menu_join_battle` | 19 전장 지휘, 20 외교 | 예 |
| `menus.txt` | `menu_lord_relations` | 20 외교 | 예 |
| `menus.txt` | `menu_notification_faction_defeated` | 20 외교 | 예 |
| `menus.txt` | `menu_notification_player_faction_political_issue_resolved_for_player` | 20 외교 | 예 |
| `menus.txt` | `menu_siege_started_defender` | 20 외교 | 예 |
| `menus.txt` | `menu_simple_encounter` | 19 전장 지휘, 20 외교 | 예 |
| `menus.txt` | `menu_sneak_into_town_caught_ran_away` | 20 외교 | 예 |
| `menus.txt` | `menu_total_defeat` | 20 외교, 23 중립 국가 | 예 |
| `menus.txt` | `menu_total_victory` | 20 외교, 23 중립 국가 | 예 |
| `menus.txt` | `menu_town` | 20 외교, 23 중립 국가 | 예 |
| `menus.txt` | `menu_village` | 20 외교 | 예 |
| `mission_templates.txt` | `mst_arena_melee_fight` | 20 외교 | 예 |
| `mission_templates.txt` | `mst_bandit_lair` | 19 전장 지휘, 22 병사 AI | 예 |
| `mission_templates.txt` | `mst_besiege_inner_battle_castle` | 19 전장 지휘, 22 병사 AI | 예 |
| `mission_templates.txt` | `mst_besiege_inner_battle_town_center` | 19 전장 지휘, 22 병사 AI | 예 |
| `mission_templates.txt` | `mst_castle_attack_walls_belfry` | 19 전장 지휘, 22 병사 AI | 예 |
| `mission_templates.txt` | `mst_castle_attack_walls_defenders_sally` | 19 전장 지휘, 22 병사 AI | 예 |
| `mission_templates.txt` | `mst_castle_attack_walls_ladder` | 19 전장 지휘, 22 병사 AI | 예 |
| `mission_templates.txt` | `mst_castle_visit` | 20 외교 | 예 |
| `mission_templates.txt` | `mst_lead_charge` | 19 전장 지휘, 20 외교, 22 병사 AI | 예 |
| `mission_templates.txt` | `mst_town_center` | 20 외교 | 예 |
| `mission_templates.txt` | `mst_village_attack_bandits` | 19 전장 지휘, 22 병사 AI | 예 |
| `mission_templates.txt` | `mst_village_raid` | 19 전장 지휘, 22 병사 AI | 예 |
| `presentations.txt` | `prsnt_banner_selection` | 20 외교 | 예 |
| `presentations.txt` | `prsnt_marshall_selection` | 20 외교 | 예 |
| `presentations.txt` | `prsnt_mod_options` | 19 전장 지휘, 22 병사 AI | 예 |
| `presentations.txt` | `prsnt_retirement` | 20 외교 | 예 |
| `presentations.txt` | `prsnt_set_vassal_title` | 20 외교 | 예 |
| `scripts.txt` | `abort_quest` | 20 외교 | 예 |
| `scripts.txt` | `activate_player_faction` | 20 외교 | 예 |
| `scripts.txt` | `add_log_entry` | 20 외교 | 예 |
| `scripts.txt` | `add_rumor_string_to_troop_notes` | 20 외교 | 예 |
| `scripts.txt` | `agent_reassign_team` | 20 외교 | 예 |
| `scripts.txt` | `allow_vassals_to_join_indoor_battle` | 20 외교 | 예 |
| `scripts.txt` | `appoint_faction_marshall` | 20 외교 | 예 |
| `scripts.txt` | `assign_lords_to_empty_centers` | 20 외교 | 예 |
| `scripts.txt` | `automatic_relation_gain_after_battles` | 20 외교 | 예 |
| `scripts.txt` | `battle_political_consequences` | 20 외교 | 예 |
| `scripts.txt` | `begin_assault_on_center` | 20 외교 | 예 |
| `scripts.txt` | `calculate_troop_political_factors_for_liege` | 20 외교 | 예 |
| `scripts.txt` | `cf_get_random_lord_except_king_with_faction` | 20 외교 | 예 |
| `scripts.txt` | `cf_get_random_lord_from_another_faction_in_a_center` | 20 외교 | 예 |
| `scripts.txt` | `cf_get_random_lord_in_a_center_with_faction` | 20 외교 | 예 |
| `scripts.txt` | `cf_reinforce_party` | 20 외교, 23 중립 국가 | 예 |
| `scripts.txt` | `cf_troop_can_intrigue` | 20 외교 | 예 |
| `scripts.txt` | `cf_troop_get_random_enemy_troop_with_occupation` | 20 외교 | 예 |
| `scripts.txt` | `change_troop_faction` | 20 외교 | 예 |
| `scripts.txt` | `check_concilio_calradi_achievement` | 20 외교 | 예 |
| `scripts.txt` | `count_mission_casualties_from_agents` | 19 전장 지휘 | 예 |
| `scripts.txt` | `decide_faction_ai` | 20 외교 | 예 |
| `scripts.txt` | `dfes_mend` | 20 외교, 23 중립 국가 | 아니오 |
| `scripts.txt` | `diplomacy_party_attacks_neutral` | 20 외교 | 예 |
| `scripts.txt` | `diplomacy_start_war_between_kingdoms` | 20 외교 | 예 |
| `scripts.txt` | `enter_court` | 20 외교 | 예 |
| `scripts.txt` | `enter_court_castle` | 20 외교 | 예 |
| `scripts.txt` | `evaluate_realm_stability` | 20 외교 | 예 |
| `scripts.txt` | `event_player_captured_as_prisoner` | 20 외교 | 예 |
| `scripts.txt` | `faction_conclude_feast` | 20 외교 | 예 |
| `scripts.txt` | `faction_follows_controversial_policy` | 20 외교 | 예 |
| `scripts.txt` | `faction_get_number_of_armies` | 20 외교 | 예 |
| `scripts.txt` | `finish_quest` | 23 중립 국가 | 예 |
| `scripts.txt` | `game_context_menu_get_buttons` | 20 외교 | 예 |
| `scripts.txt` | `game_event_battle_end` | 20 외교 | 예 |
| `scripts.txt` | `game_event_detect_party` | 20 외교 | 예 |
| `scripts.txt` | `game_event_simulate_battle` | 20 외교 | 예 |
| `scripts.txt` | `game_event_undetect_party` | 20 외교 | 예 |
| `scripts.txt` | `game_get_faction_note` | 20 외교 | 예 |
| `scripts.txt` | `game_get_troop_note` | 20 외교 | 예 |
| `scripts.txt` | `get_dynamic_quest` | 20 외교 | 예 |
| `scripts.txt` | `get_manhunt_information_to_s15` | 20 외교 | 예 |
| `scripts.txt` | `get_political_quest` | 20 외교 | 예 |
| `scripts.txt` | `get_quest` | 20 외교 | 예 |
| `scripts.txt` | `give_center_to_lord` | 20 외교 | 예 |
| `scripts.txt` | `init_ai_calculation` | 20 외교 | 예 |
| `scripts.txt` | `init_correct_troop_type` | 20 외교 | 예 |
| `scripts.txt` | `init_town_agent` | 20 외교 | 예 |
| `scripts.txt` | `npc_decision_checklist_faction_ai_alt` | 20 외교 | 예 |
| `scripts.txt` | `npc_decision_checklist_party_ai` | 20 외교 | 예 |
| `scripts.txt` | `npc_decision_checklist_peace_or_war` | 20 외교 | 예 |
| `scripts.txt` | `npc_decision_checklist_take_stand_on_issue` | 20 외교 | 예 |
| `scripts.txt` | `order_best_besieger_party_to_guard_center` | 20 외교 | 예 |
| `scripts.txt` | `party_calculate_and_set_nearby_friend_enemy_follower_strengths` | 20 외교 | 예 |
| `scripts.txt` | `process_kingdom_parties_ai` | 20 외교 | 예 |
| `scripts.txt` | `process_sieges` | 20 외교 | 예 |
| `scripts.txt` | `process_village_raids` | 20 외교 | 예 |
| `scripts.txt` | `random_build_buildings` | 20 외교 | 예 |
| `scripts.txt` | `randomly_start_war_peace_new` | 20 외교 | 예 |
| `scripts.txt` | `recalculate_ais` | 20 외교 | 예 |
| `scripts.txt` | `spawn_deserters` | 20 외교 | 예 |
| `scripts.txt` | `start_quest` | 20 외교 | 예 |
| `scripts.txt` | `troop_change_relation_with_troop` | 20 외교 | 예 |
| `scripts.txt` | `troop_get_family_relation_to_troop` | 20 외교 | 예 |
| `scripts.txt` | `update_all_notes` | 20 외교 | 예 |
| `scripts.txt` | `update_troop_political_notes` | 20 외교 | 예 |
| `scripts.txt` | `update_volunteer_troops_in_village` | 20 외교 | 예 |
| `scripts.txt` | `village_set_state` | 20 외교 | 예 |
| `simple_triggers.txt` | `simple_triggers.txt#102` | 20 외교 | 예 |
| `simple_triggers.txt` | `simple_triggers.txt#12` | 20 외교 | 예 |
| `simple_triggers.txt` | `simple_triggers.txt#122` | 20 외교 | 예 |
| `simple_triggers.txt` | `simple_triggers.txt#128` | 20 외교 | 예 |
| `simple_triggers.txt` | `simple_triggers.txt#26` | 20 외교 | 예 |
| `simple_triggers.txt` | `simple_triggers.txt#34` | 20 외교 | 예 |
| `simple_triggers.txt` | `simple_triggers.txt#36` | 20 외교 | 예 |
| `simple_triggers.txt` | `simple_triggers.txt#42` | 20 외교 | 예 |
| `simple_triggers.txt` | `simple_triggers.txt#45` | 20 외교 | 예 |
| `simple_triggers.txt` | `simple_triggers.txt#51` | 20 외교 | 예 |
| `simple_triggers.txt` | `simple_triggers.txt#53` | 20 외교 | 예 |
| `simple_triggers.txt` | `simple_triggers.txt#56` | 20 외교 | 예 |
| `simple_triggers.txt` | `simple_triggers.txt#62` | 20 외교 | 예 |
| `simple_triggers.txt` | `simple_triggers.txt#77` | 20 외교 | 예 |
| `simple_triggers.txt` | `simple_triggers.txt#8` | 20 외교 | 예 |
| `simple_triggers.txt` | `simple_triggers.txt#94` | 20 외교 | 예 |

## 4. G1b에서 확인할 것

| # | 확인할 것 | 까닭 |
| --- | --- | --- |
| X-Q1 | 3-2의 레코드가 모두 원장 줄로 설명되는가 | 설명되지 않는 변경은 지적 |
| X-Q2 | (G1a에서 풀림) `wse_savegame_loaded`가 14단계(latefix)에서 달라진 것으로 나온 까닭 | 옛 세이브 변수 옮기기 묶음(연산 195개)은 두 빌드에서 번호까지 같다(`q2.py`로 대조). 비우는 자리 1672~1679의 변수 이름이 채움 칸에서 Tweaks의 새 변수로 바뀌어 이름 비교에서만 다르게 보였다. 남는 확인: 표식이 1인 세이브(2026-11-28 뒤)에서 그 8칸이 0으로 시작해도 새 변수의 기본값이 맞는지(MISC) |
| X-Q3 | (G1a에서 풀림) 빠른 문자열·스크립트·화면의 번호를 세이브에 남는 값(전역 변수, 슬롯)에 담는 곳 | 기준 빌드의 끝 모듈 전체(연산 블록 10,947개, 연산 329,228개)를 훑었다(`q3.py`). 번호를 전역 변수·슬롯에 담는 곳은 원본의 `g_presentation_next_presentation`(원본 화면 `prsnt_custom_banner`·`prsnt_marshall_selection`, 자리 그대로) 18곳뿐이고, 빠른 문자열 번호를 담는 곳과 변수에 든 번호로 스크립트를 부르는 곳은 0이다. 번호가 밀려도 옛 세이브가 엉뚱한 것을 가리킬 길이 없다 |
| X-Q4 | 같은 원본을 여러 단계가 고친 곳(2절에서 두 단계 이상에 나오는 레코드: 전투 템플릿 9개, `prsnt_mod_options`, `count_mission_casualties_from_agents`, 야영·만남 메뉴 등)의 적용 순서와 `expect` | 계획 2절 X 2항 |
| X-Q5 | `module_controls_template.ini`가 `fin7`에는 없고 지금은 체인의 첫 상태부터 있다 | `chain.py`가 설치된 모듈의 ini·`languages`를 받아 시작한다(`overlay_files(GAME, M)`, txt만 지움). 설치본에 따라 체인 출력이 달라질 수 있는 경로이므로, 19단계가 이미 설치된 파일을 다루는 방식과 전체 빌드에서의 처리를 본다(BLD·RTC) |
| X-Q6 | 20단계가 고친 기존 스크립트 82묶음·대화 45묶음·단순 트리거 19묶음이 모두 의도한 갈고리인가 | 외교 단계의 원본 훅이 가장 넓다 |

## 출처

- 비교 도구: `x1/`(`stage_diff.py`, `sem_diff.py`, `attrib.py`, `multi.py`, `q2.py`, `q3.py`, `q5.py`, `cmp_full.py`, `mk_xdoc.py`. `tools/wbmerge`의 `wbfmt.py`·`sigs.py`를 쓴다). 원자료는 `build\final2\x1\out\`(git 제외)
- 기호화 방식: `tools/wbmerge/merge.py`, `tools/wbmerge/wbfmt.py`, `tools/wbmerge/sigs.py`
- 계획: `../01_PLAN.md` 2절 X 1항
