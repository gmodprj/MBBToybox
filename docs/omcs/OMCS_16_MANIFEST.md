# OMCS 16 — 결과물 목록

이 문서는 `tools/wbmerge/omcs_manifest.py`가 16단계·17단계 출력을 견줘 만든다. 손으로 고치지 않는다.

## 1. 바뀐 파일

게임 모듈: `conversation.txt`, `menus.txt`, `mission_templates.txt`, `party_templates.txt`, `presentations.txt`, `quick_strings.txt`, `scripts.txt`, `simple_triggers.txt`, `troops.txt`, `variables.txt`

## 2. 새로 더한 것

| 종류 | 수 | 번호 |
| --- | ---: | --- |
| 스크립트 | 197 | 1086~1282 |
| 전역 변수 | 176 | 2400~2575 |
| 병종 | 65 | 3124~3188 |
| 파티 틀 | 1 | 174~174 |
| 메뉴 | 1 | 397~397 |
| 화면 | 24 | 106~129 |
| 빠른 문자열 | 1282 | 5395~6676 |

## 3. 새 스크립트

| 묶음 | 스크립트 |
| --- | --- |
| 기반 | `omcs_init`, `omcs_init2`, `omcs_mode`, `omcs_avail`, `omcs_army_ok`, `omcs_order_clear`, `omcs_lord_release`, `omcs_center_back`, `omcs_party_home`, `omcs_validate`, `omcs_tick`, `omcs_go_home`, `omcs_daily`, `omcs_load`, `omcs_summary`, `omcs_cleanup`, `omcs_cfg_default`, `omcs_cfg_load`, `omcs_cfg_save`, `omcs_banner`, `omcs_banner_all`, `omcs_od_siege`, `omcs_ch_budget`, `omcs_ps_plan`, `omcs_ps_fill`, `omcs_ps_set` |
| 지휘관 | `omcs_order`, `omcs_given`, `omcs_names`, `omcs_wage`, `omcs_rank_wage`, `omcs_rc_find`, `omcs_rc_roll`, `omcs_rc_equip`, `omcs_rc_stats`, `omcs_rc_prep`, `omcs_rc_open`, `omcs_rc_check`, `omcs_recruit`, `omcs_rename`, `omcs_retire_check`, `omcs_items_back`, `omcs_retire`, `omcs_list`, `omcs_bg_plan`, `omcs_bg_move` |
| 군대 | `omcs_units`, `omcs_class`, `omcs_row`, `omcs_rank_info`, `omcs_draft_ratio`, `omcs_draft_new`, `omcs_draft_load`, `omcs_draft_save`, `omcs_draft_clamp`, `omcs_compose`, `omcs_price`, `omcs_avail_row`, `omcs_plan`, `omcs_move`, `omcs_move_fit`, `omcs_swap`, `omcs_at_home`, `omcs_fill`, `omcs_army_check`, `omcs_army_name`, `omcs_enter`, `omcs_army_create`, `omcs_rc_army`, `omcs_recruit_all`, `omcs_cmd_check`, `omcs_cmd_home`, `omcs_disband`, `omcs_army_tick`, `omcs_fill_auto`, `omcs_escape`, `omcs_xc_open`, `omcs_xc_close`, `omcs_sh_head`, `omcs_meet`, `omcs_upkeep`, `omcs_plan_upkeep`, `omcs_week_cost`, `omcs_settle`, `omcs_army_list`, `omcs_pending`, `omcs_army_state` |
| 명령 | `omcs_party_key`, `omcs_target_ok`, `omcs_order_stop`, `omcs_order_check`, `omcs_order_set`, `omcs_release`, `omcs_refuge`, `omcs_order_run`, `omcs_fac_sync`, `omcs_order_name`, `omcs_od_add`, `omcs_od_list` |
| 자율 작전 | `omcs_ai_power`, `omcs_ai_scan`, `omcs_ai_danger`, `omcs_ai_pick`, `omcs_ai_flee`, `omcs_ai_step`, `omcs_ai_guard`, `omcs_ai_tick`, `omcs_ai_off` |
| 장비 | `omcs_kit`, `omcs_gear_tab`, `omcs_gear_price`, `omcs_gear_imod`, `omcs_gear_use`, `omcs_gear_check`, `omcs_gear_groups`, `omcs_gear_kind`, `omcs_gear_sel`, `omcs_gear_item`, `omcs_gear_list`, `omcs_gear_back`, `omcs_gear_free`, `omcs_gear_put`, `omcs_gear_try`, `omcs_gear_do`, `omcs_gear_off`, `omcs_gear_rate`, `omcs_gear_auto`, `omcs_gear_next`, `omcs_gear_name` |
| 공성 | `omcs_sg_def`, `omcs_sg_att`, `omcs_sg_who`, `omcs_sg_ok`, `omcs_sg_off`, `omcs_sg_run`, `omcs_sg_scan`, `omcs_sg_auto`, `omcs_sg_check`, `omcs_sg_battle` |
| 영주 | `omcs_ld_check`, `omcs_ld_appoint`, `omcs_ld_free`, `omcs_ld_dismiss`, `omcs_ld_end`, `omcs_ld_conv`, `omcs_ld_link`, `omcs_ld_lost`, `omcs_ld_fief`, `omcs_ld_calm`, `omcs_ld_list`, `omcs_ld_give`, `omcs_ld_take`, `omcs_ld_rows`, `omcs_ld_fiefs` |
| 작전 그룹 | `omcs_gr_name`, `omcs_gr_on`, `omcs_gr_info`, `omcs_gr_text`, `omcs_gr_power`, `omcs_gr_bonus`, `omcs_gr_fix`, `omcs_gr_check`, `omcs_gr_add`, `omcs_gr_make`, `omcs_gr_used`, `omcs_gr_rename`, `omcs_gr_free`, `omcs_gr_del`, `omcs_gr_lead`, `omcs_gr_stop`, `omcs_gr_off`, `omcs_gr_order`, `omcs_gr_rally`, `omcs_gr_run`, `omcs_gr_tick`, `omcs_gr_list`, `omcs_council` |
| 성장 | `omcs_loyal`, `omcs_gw_act`, `omcs_gw_gear`, `omcs_exp`, `omcs_bt_see`, `omcs_bt_round`, `omcs_bt_settle`, `omcs_bt_end`, `omcs_gw_siege`, `omcs_bt_tick`, `omcs_pb_start`, `omcs_pb_end`, `omcs_rk_cond`, `omcs_rk_check`, `omcs_rk_stats`, `omcs_rk_up`, `omcs_dn_check`, `omcs_rk_down`, `omcs_gw_daily`, `omcs_heal` |

## 4. 새 전역 변수

수치 설정(`omcs_c_*`): 118개. 나머지:

`omcs_version`, `omcs_off`, `omcs_frozen`, `omcs_budget`, `omcs_remote`, `omcs_wk_in`, `omcs_wk_out`, `omcs_wk_pay`, `omcs_lw_in`, `omcs_lw_out`, `omcs_lw_pay`, `omcs_rc_rank`, `omcs_rc_slot`, `omcs_rc_sex`, `omcs_rc_name`, `omcs_ls_rank`, `omcs_ls_state`, `omcs_ls_sort`, `omcs_ls_page`, `omcs_ls_q`, `omcs_sel`, `omcs_amt`, `omcs_wk_up`, `omcs_lw_up`, `omcs_al_flt`, `omcs_al_page`, `omcs_cp_back`, `omcs_od_cmd`, `omcs_od_kind`, `omcs_od_page`, `omcs_od_sel`, `omcs_od_rad`, `omcs_ai_cur`, `omcs_gr_slot`, `omcs_gr_kind`, `omcs_gr_src`, `omcs_gr_page`, `omcs_gr_pick`, `omcs_gr_mod`, `omcs_ld_page`, `omcs_ld_sel`, `omcs_ld_back`, `omcs_ld_flt`, `omcs_gr_sel`, `omcs_gp_page`, `omcs_gr_mem`, `omcs_gr_mode`, `omcs_gr_new`, `omcs_gr_back`, `omcs_co_sel`, `omcs_co_grp`, `omcs_co_scan`, `omcs_bt_on`, `omcs_bt_a`, `omcs_bt_b`, `omcs_pb_open`, `omcs_pb_enemy`, `omcs_rk_page`

## 5. 새 병종과 기록 칸

병종: `trp_omcs_cmd_01`~`trp_omcs_tmp_2` 65개(지휘관 60, 나머지는 기록·임시 병종).

| 기록 | 위치 |
| --- | --- |
| 지휘관 | `trp_omcs_store_1` 100 + 32 x 번호 |
| 군대 | `trp_omcs_store_2` 100 + 64 x 번호 |
| 작전 그룹 | `trp_omcs_store_3` 100 + 16 x 번호(0~11) |
| 군대 파티 | 파티 칸 900(만든 시각), 901(플레이어 전투에 합류한 시각) |

## 6. 화면과 메뉴

화면: `prsnt_omcs_hq`, `prsnt_omcs_settings`, `prsnt_omcs_config`, `prsnt_omcs_list`, `prsnt_omcs_recruit`, `prsnt_omcs_detail`, `prsnt_omcs_budget`, `prsnt_omcs_armies`, `prsnt_omcs_army`, `prsnt_omcs_compose`, `prsnt_omcs_orders`, `prsnt_omcs_target`, `prsnt_omcs_ai`, `prsnt_omcs_gear`, `prsnt_omcs_lords`, `prsnt_omcs_lord`, `prsnt_omcs_fief`, `prsnt_omcs_groups`, `prsnt_omcs_group`, `prsnt_omcs_gpick`, `prsnt_omcs_gorder`, `prsnt_omcs_council`, `prsnt_omcs_rank`, `prsnt_omcs_loyal`

메뉴: `menu_omcs_army`

## 7. 바뀐 원본 블록

199개. 대부분은 영주 구간을 지휘관까지 넓힌 것이다(`omcs_ranges.json`, `OMCS_03_RANGES.md`).

- `conversation.txt` 55개: `dlga_award_fief_to_vassal:award_fief_to_vassal_2.1`, `dlga_center_captured_rebellion_2:close_window`, `dlga_event_triggered:award_fief_to_vassal`, `dlga_event_triggered:companion_rejoin_response.2`, `dlga_knight_offer_join:knight_offer_join_2`, `dlga_lady_relations:lady_pretalk`, `dlga_lady_restore_relation_2:lady_restore_relation_2b`, `dlga_lord_ask_resign_marshalship:lord_pretalk`, `dlga_lord_denounce_2:lord_denounce_3`, `dlga_lord_give_conclude:lord_give_conclude_2`, `dlga_lord_internal_politics_plyr_choose_candidate_select:lord_internal_politics_pretalk.1`, `dlga_lord_internal_politics_plyr_choose_candidate_select:lord_internal_politics_support_same_acknowledge`, `dlga_lord_internal_politics_plyr_request_support:lord_pretalk.2`, `dlga_lord_prison_break_confirm_4:close_window`, `dlga_lord_recruit_2:lord_recruit_quarrel_describe`, `dlga_lord_start:lord_pretalk`, `dlga_lord_start:lord_talk`, `dlga_lord_strategy_follow_evaluation:lord_strategy_follow_up`, `dlga_lord_strategy_follow_evaluation:lord_strategy_follow_up.1`, `dlga_lord_strategy_follow_evaluation:lord_strategy_follow_up.2`, `dlga_lord_strategy_follow_evaluation:lord_strategy_follow_up.3`, `dlga_lord_strategy_follow_evaluation:lord_strategy_follow_up.4`, `dlga_lord_strategy_follow_evaluation:lord_talk`, `dlga_lord_strategy_follow_up:lord_talk_replace_marshal`, `dlga_lord_talk:defeat_lord_answer_2`, `dlga_lord_talk_ask_location_2:lord_talk_ask_location_3`, `dlga_mayor_info_lord:mayor_info_talk`, `dlga_mayor_investment_possible:mayor_investment`, `dlga_mayor_political_talk:mayor_political_questions`, `dlga_member_intel_liaison_results:member_intel_liaison`, `dlga_minister_change_marshal_choose:minister_pretalk`, `dlga_minister_change_marshal_choose:minister_pretalk.1`, `dlga_minister_change_marshal_choose:minister_pretalk.2`, `dlga_minister_emissary_select:minister_emissary_dispatch`, `dlga_minister_grant_fief_select_recipient:minister_grant_fief_select_recipient_choice`, `dlga_minister_issues:minister_talk.1`, `dlga_minister_talk:combined_political_quests`, `dlga_minister_talk:minister_diplomatic_kingdoms`, `dlga_minister_talk:minister_grant_fief`, `dlga_minister_talk:minister_grant_self_fief`, `dlga_minister_talk:minister_indict`, `dlga_minister_talk:minister_replace`, `dlga_minister_talk:minister_replace.1`, `dlga_minstrel_gossip_maiden_selected_2:minstrel_postgossip.1`, `dlga_minstrel_gossip_maiden_selected_2:minstrel_postgossip.2`, `dlga_minstrel_postgossip:minstrel_duel_confirm`, `dlga_party_encounter_lord_hostile_attacker_2:lord_recruit_1_relation`, `dlga_pretender_progress:pretender_progress_2`, `dlga_pretender_quit_rebel:close_window`, `dlga_prison_guard_visit_break:close_window`, `dlga_prisoner_chat_2:prisoner_chat_noble`, `dlga_seneschal_ask_location_2:seneschal_ask_location_3`, `dlga_start:close_window.32`, `dlga_start:lord_requests_recruitment`, `dlga_village_elder_tell_enemies:village_elder_tell_enemies`

- `menus.txt` 21개: `menu_battle_debrief`, `menu_camp_cheat.mno_camp_cheat_3`, `menu_camp_cheat.mno_camp_cheat_4`, `menu_captivity_start_wilderness_defeat`, `menu_castle_meeting`, `menu_castle_taken_2.mno_castle_taken_claim_2`, `menu_character_report`, `menu_encounter_retreat.mno_continue`, `menu_faction_orders.mno_faction_orders_political_collapse`, `menu_join_battle.mno_join_leave`, `menu_lord_relations`, `menu_notification_faction_defeated.mno_continue`, `menu_notification_player_faction_political_issue_resolved_for_player.mno_accept`, `menu_notification_player_faction_political_issue_resolved_for_player.mno_decline`, `menu_siege_started_defender`, `menu_simple_encounter.mno_encounter_leave`, `menu_sneak_into_town_caught_ran_away`, `menu_stronghold`, `menu_total_defeat`, `menu_total_victory`, `menu_town.mno_town_tavern`

- `mission_templates.txt` 4개: `mst_arena_melee_fight`, `mst_castle_visit`, `mst_lead_charge`, `mst_town_center`

- `presentations.txt` 9개: `prsnt_banner_selection`, `prsnt_faction_relations_report`, `prsnt_marshall_selection`, `prsnt_oso_cheat`, `prsnt_oso_settings`, `prsnt_relations_with_factions`, `prsnt_relations_with_lords_by_faction`, `prsnt_retirement`, `prsnt_set_vassal_title`

- `scripts.txt` 81개: `abort_quest`, `activate_player_faction`, `add_log_entry`, `add_rumor_string_to_troop_notes`, `agent_reassign_team`, `agent_troop_get_banner_mesh`, `allow_vassals_to_join_indoor_battle`, `appoint_faction_marshall`, `assign_lords_to_empty_centers`, `automatic_relation_gain_after_battles`, `battle_political_consequences`, `begin_assault_on_center`, `calculate_troop_political_factors_for_liege`, `cf_get_random_lord_except_king_with_faction`, `cf_get_random_lord_from_another_faction_in_a_center`, `cf_get_random_lord_in_a_center_with_faction`, `cf_reinforce_party`, `cf_troop_can_intrigue`, `cf_troop_get_random_enemy_troop_with_occupation`, `change_troop_faction`, `check_concilio_calradi_achievement`, `decide_faction_ai`, `diplomacy_party_attacks_neutral`, `encounter_init_variables`, `enter_court`, `enter_court_castle`, `evaluate_realm_stability`, `event_player_captured_as_prisoner`, `faction_conclude_feast`, `faction_follows_controversial_policy`, `faction_get_number_of_armies`, `game_context_menu_get_buttons`, `game_event_battle_end`, `game_event_detect_party`, `game_event_party_encounter`, `game_event_simulate_battle`, `game_event_undetect_party`, `game_get_faction_note`, `game_get_troop_note`, `game_start`, `get_dynamic_quest`, `get_manhunt_information_to_s15`, `get_political_quest`, `get_quest`, `give_center_to_lord`, `hire_men_to_kingdom_hero_party`, `init_ai_calculation`, `init_correct_troop_type`, `init_town_agent`, `let_nearby_parties_join_current_battle`, `npc_decision_checklist_faction_ai_alt`, `npc_decision_checklist_party_ai`, `npc_decision_checklist_peace_or_war`, `npc_decision_checklist_take_stand_on_issue`, `order_best_besieger_party_to_guard_center`, `oso_daily`, `oso_ei_ext`, `oso_open_omcs`, `oso_ps_ext`, `oso_set_ext_r`, `oso_set_ext_w`, `oso_settle`, `party_calculate_and_set_nearby_friend_enemy_follower_strengths`, `party_set_ai_state`, `pf_lords_wife_reinforcements`, `pf_player_wife_reinforcements`, `process_hero_ai`, `process_kingdom_parties_ai`, `process_sieges`, `process_village_raids`, `random_build_buildings`, `recalculate_ais`, `spawn_deserters`, `start_quest`, `troop_change_relation_with_troop`, `troop_get_family_relation_to_troop`, `update_all_notes`, `update_troop_political_notes`, `update_volunteer_troops_in_village`, `village_set_state`, `wse_savegame_loaded`

- `simple_triggers.txt` 24개: `simple_triggers#102`, `simple_triggers#12`, `simple_triggers#122`, `simple_triggers#128`, `simple_triggers#18`, `simple_triggers#183`, `simple_triggers#184`, `simple_triggers#191`, `simple_triggers#26`, `simple_triggers#27`, `simple_triggers#31`, `simple_triggers#34`, `simple_triggers#36`, `simple_triggers#42`, `simple_triggers#45`, `simple_triggers#46`, `simple_triggers#51`, `simple_triggers#53`, `simple_triggers#54`, `simple_triggers#56`, `simple_triggers#62`, `simple_triggers#77`, `simple_triggers#8`, `simple_triggers#94`

없어진 블록: 0.

## 8. 소스

`tools/wbmerge/omcs.json`, `tools/wbmerge/omcs_ai.py`, `tools/wbmerge/omcs_army.py`, `tools/wbmerge/omcs_banner.py`, `tools/wbmerge/omcs_cmd.py`, `tools/wbmerge/omcs_core.py`, `tools/wbmerge/omcs_gear.py`, `tools/wbmerge/omcs_group.py`, `tools/wbmerge/omcs_growth.py`, `tools/wbmerge/omcs_layout.json`, `tools/wbmerge/omcs_lord.py`, `tools/wbmerge/omcs_manifest.py`, `tools/wbmerge/omcs_names.py`, `tools/wbmerge/omcs_order.py`, `tools/wbmerge/omcs_patch.py`, `tools/wbmerge/omcs_preset.py`, `tools/wbmerge/omcs_probe.py`, `tools/wbmerge/omcs_probe10.py`, `tools/wbmerge/omcs_probe11.py`, `tools/wbmerge/omcs_probe12.py`, `tools/wbmerge/omcs_probe13.py`, `tools/wbmerge/omcs_probe2.py`, `tools/wbmerge/omcs_probe3.py`, `tools/wbmerge/omcs_probe4.py`, `tools/wbmerge/omcs_probe5.py`, `tools/wbmerge/omcs_probe6.py`, `tools/wbmerge/omcs_probe7.py`, `tools/wbmerge/omcs_probe8.py`, `tools/wbmerge/omcs_probe9.py`, `tools/wbmerge/omcs_probe_kit.py`, `tools/wbmerge/omcs_ranges.json`, `tools/wbmerge/omcs_ranges.py`, `tools/wbmerge/omcs_siege.py`, `tools/wbmerge/omcs_ui.py`, `tools/wbmerge/omcs_ui_army.py`, `tools/wbmerge/omcs_ui_cmd.py`, `tools/wbmerge/omcs_ui_order.py`, `tools/wbmerge/omcs_vm.py`, `tools/wbmerge/test_omcs.py`, `tools/wbmerge/test_omcs_ai.py`, `tools/wbmerge/test_omcs_army.py`, `tools/wbmerge/test_omcs_cmd.py`, `tools/wbmerge/test_omcs_core.py`, `tools/wbmerge/test_omcs_final.py`, `tools/wbmerge/test_omcs_gear.py`, `tools/wbmerge/test_omcs_group.py`, `tools/wbmerge/test_omcs_growth.py`, `tools/wbmerge/test_omcs_lord.py`, `tools/wbmerge/test_omcs_order.py`, `tools/wbmerge/test_omcs_preset.py`, `tools/wbmerge/test_omcs_siege.py`
