# 수정 보고서 V035: 양피지 화면 위 알림 글자색

Dec 12, 2026 · @claude

외교·중립 국가·기사단 요새·군사 지휘·병종 공방의 자체 알림 가운데 양피지 화면이나 게임 메뉴에 머무는 동안 뜨는 것만 어두운 색으로 바꿨다. 지도·대화·전투에서도 뜨는 알림과 어두운 원본 창 위 알림은 그대로다. 모듈에서 색이 바뀐 알림은 화면·메뉴·스크립트 82자리의 532건이고, `dpl_gift` 하나만 화면과 대화로 갈랐다. 게임 확인은 하지 않았다.

| 항목 | 값 |
| --- | --- |
| 모델·추론 단계 | Claude Opus 5.5(`claude-opus-5-5`), 추론 단계 8(세션에 주어진 값) |
| 브랜치 | `claude/final2-v035-55b839`(별도 작업 폴더) |
| 분기 커밋 | `3606f60` |
| 코드 커밋 | `8f6d390` |
| 끝 커밋 | 이 보고서를 더한 커밋(코드 커밋 바로 다음) |
| 기준점 | Warband 1.174 + WSE2 + PoP 3.9.5 통합 모듈, 고치기 전 모듈 `build\final2\m1b`, 고친 뒤 모듈 `build\final2\w\V035\chain2`, 2026-12-12 |

## 1. 요약

- 고침 1(`V035`) / `NEEDS_CONTEXT` 0 / 고치지 않은 것 0.
- 새 색: `NOTE_NEWS` `0x1A2F6B`(파랑·하늘·흰색 자리), `NOTE_BAD` `0x8A1C00`(빨강·분홍 자리), `NOTE_ME` `0x6E3400`(노랑 자리. 어둡게 바꿀 노랑 알림이 없어 지금 쓰는 자리는 없다). 상수는 `tools/wbmerge/oso_ui.py`에 두고, 병종 공방은 `tools/pctf/pctf_const.py`에 같은 값을 둔다.
- 명도 대비(왼쪽 아래 양피지 캡처 세 장, 1이 같은 밝기): 하늘 1.12~1.24, 분홍 1.29~1.43, 파랑 2.67~2.95, 빨강 1.44~1.59, 흰색 2.02~2.23이던 것이 `NOTE_NEWS` 5.65~6.25, `NOTE_BAD` 4.18~4.62가 된다.
- 세이브에 남는 번호와 레코드는 그대로다(3절).

## 2. 항목별 결과

| ID | 상태 | 고친 파일 |
| --- | --- | --- |
| `V035` | 고침 | 생성기 `tools/wbmerge/`의 `oso_*.py` 9개, `omcs_*.py` 11개, `dpl_ui.py`, `dpl_treaty.py`, `nfr_logic.py`, `tools/pctf/`의 `pctf_const.py`·`pctf_ui.py`·`pctf_screens.py`·`core_patch.py`·`pctf_scripts.py`. 시험 `test_oso.py`·`test_oso_cheat.py`·`test_omcs_army.py`·`test_dfes.py`·`test_dpl.py`·`test_nfr.py`, `tools/pctf/`의 `test_core.py`·`test_tree_cfg.py` |

### 통과 조건의 고치기 전·뒤

고치기 전 값은 새 단정을 넣은 시험을 고치기 전 모듈(`build\final2\m1b`)에 돌려 얻었다.

| 시험 | 새 단정 | 고치기 전 | 고친 뒤 |
| --- | --- | --- | --- |
| `test_dpl.py` | 강화 조건 돈 부족, 사절 출발·전령, 기부, 화면 위 선물은 어둡게, 대화의 선물은 밝게, 지도 알림은 그대로 | 실패 5 | 통과 |
| `test_nfr.py` | 어둡게(`nfr_buy`·`nfr_cheat_found`·`nfr_cheat_move`), 그대로(`nfr_add`) | 실패 2 | 통과 |
| `test_oso.py` | 어둡게·그대로(스크립트와 화면 전체 목록), 장비 창 `cks_eq_busy` | 실패 2 | 통과 |
| `test_omcs_army.py` | 어둡게·그대로(스크립트·화면·메뉴 선택지 전체 목록) | 실패 2 | 통과 |
| `tools/pctf/test_core.py` | 화면 이벤트 블록(`with_status`), 불러오기 블록의 `ws_discarded`, `pctf_toggle`·`pctf_report`, 그대로 | 실패 1(첫 화면에서 멈춤) | 통과 |
| `tools/pctf/test_tree_cfg.py` | 완성 모듈의 병종 공방 화면 9개와 메뉴 선택지 3개, 그대로 | 실패 1 | 통과 |

### 가르는 방법

- `dpl_gift`의 네 알림(`n_gift_wait`·`n_nogold2`·`n_gift_full`·`n_gift`)은 외교 화면과 영주 대화 두 곳에서 뜬다. `is_presentation_active prsnt_dpl`이면 어두운 색, 아니면 원래 색으로 낸다.
- 병종 공방 화면 이벤트의 알림은 `with_status`가 지나가는 자리에서 색 인자가 없는 것에 색을 붙인다. 그 밖(불러오기 블록의 `ws_discarded`, 메뉴 선택지 셋, 스크립트 둘)은 그 줄에 직접 넣었다.

### 어둡게 바꾼 알림 (82자리)

`건`은 그 자리의 알림 연산 수, `NEWS`·`BAD`는 새 색, `뜨는 곳`은 그 스크립트를 부르는 화면(이름만 적음)과 메뉴다. 화살표가 없는 문구는 바뀌지 않은 것이다.

| 자리 | 건 | 문구(원래 색→새 색) | 뜨는 곳 |
| --- | --- | --- | --- |
| `dpl_donate` | 3 | 분홍→BAD: `n_donate_wait`, `n_nogold2`; 하늘→NEWS: `n_donate` | 메뉴 town_mods 메뉴 village |
| `dpl_order` | 4 | 하늘→NEWS: `n_ord0`, `n_ord1`, `n_ord2`, `n_ord3` | dpl_lords |
| `dpl_send` | 1 | 하늘→NEWS: `n_sent` | dpl dpl_terms |
| `prsnt_dpl_terms` | 3 | 분홍→BAD: `t_nogold`; 노랑: `t_yes`; 분홍: `t_no` | 자기 |
| `nfr_buy` | 7 | 분홍→BAD: `none`, `none_room`, `none_week`, `nogold`, `cut`; 하늘→NEWS: `bought` | nfr_recruit |
| `nfr_cheat_found` | 5 | 분홍→BAD: `c_already`, `c_f_nohero`, `c_f_nocenter`, `c_fail`; 하늘→NEWS: `c_founded` | nfr_cheat |
| `nfr_cheat_move` | 3 | 하늘→NEWS: `c_moved`, `c_spawned`; 분홍→BAD: `c_nohero` | nfr_cheat |
| `oso_build_cancel` | 1 | 파랑→NEWS: `fc_canceled` | oso_eximp oso_facility |
| `oso_build_start` | 1 | 파랑→NEWS: `fc_started` | oso_facility |
| `oso_ch_gift` | 2 | 빨강→BAD: `fn_cap`; 파랑→NEWS: `ch_gifted` | oso_cheat |
| `oso_ck_back` | 3 | 파랑→NEWS: `cks_eq_done`, `cks_eq_same`, `od_ck_nochange` | 메뉴 upgrade_screen |
| `oso_ck_buy` | 3 | 파랑→NEWS: `od_ck_ordered_free`, `od_ck_ordered`; 빨강→BAD: `od_ck_fail` | oso_orders |
| `oso_ck_open` | 1 | 빨강→BAD: `od_ck_why_busy` | oso_orders |
| `oso_ck_remove` | 1 | 파랑→NEWS: `od_ck_removed` | oso_orders |
| `oso_cks_apply` | 2 | 파랑→NEWS: `cks_done`, `cks_done_free` | oso_ckstat |
| `oso_convert_do` | 1 | 파랑→NEWS: `pm_done_conv` | oso_promote |
| `oso_deposit` | 1 | 파랑→NEWS: `fn_done_in` | oso_finance |
| `oso_dismiss` | 1 | 파랑→NEWS: `gs_dismissed` | oso_garrison |
| `oso_enforce_limit` | 3 | 파랑→NEWS: `gs_moved_susp`, `gs_moved`; 빨강→BAD: `gs_over` | 메뉴 stronghold |
| `oso_fin_plan` | 2 | 빨강→BAD: `fn_cap`, `fn_cf_zero` | oso_finance |
| `oso_gq_join` | 2 | 파랑→NEWS: `gq_m_busy`, `gq_m_join` | oso_gmq |
| `oso_gq_leave` | 2 | 파랑→NEWS: `gq_m_busy`, `gq_m_leave` | oso_gmq |
| `oso_gq_pts` | 1 | 파랑→NEWS: `gq_m_pts` | oso_gmq |
| `oso_gq_rank` | 2 | 파랑→NEWS: `gq_m_gm`, `gq_m_rank` | oso_gmq |
| `oso_gq_rebuild` | 2 | 흰색→NEWS: `Your_Order_Stronghol`; 파랑→NEWS: `gq_m_fin` | oso_gmq |
| `oso_gq_rel` | 1 | 파랑→NEWS: `gq_m_rel` | oso_gmq |
| `oso_gq_reset` | 2 | 파랑→NEWS: `gq_m_reset`, `gq_m_noreset` | oso_gmq |
| `oso_gq_step` | 6 | 하늘→NEWS: `str_quest_log_updated`; 파랑→NEWS: `gq_m_step`, `gq_m_nomem` | oso_gmq |
| `oso_imp_do` | 2 | 파랑→NEWS: `od_imp_done`; 빨강→BAD: `od_imp_fail` | oso_orders |
| `oso_line_do` | 2 | 파랑→NEWS: `pm_done_line_free`, `pm_done_line` | oso_promote |
| `oso_op_close` | 3 | 빨강→BAD: `op_zero`, `op_cut`; 파랑→NEWS: `op_saved` | 메뉴 stronghold |
| `oso_op_xset` | 1 | 빨강→BAD: `op_xnone` | oso_orderpatrol oso_pick |
| `oso_patrol_return` | 1 | 파랑→NEWS: `pt_returned` | oso_patrol |
| `oso_pm_plan` | 1 | 빨강→BAD: `pm_cf_zero` | oso_promote |
| `oso_ps_apply_op` | 1 | 파랑→NEWS: `ps_applied` | oso_presets |
| `oso_recruit_do` | 3 | 파랑→NEWS: `rc_done_free`, `rc_done`; 빨강→BAD: `rc_fail` | oso_recruit |
| `oso_sort_garrison` | 3 | 파랑→NEWS: `gs_sorted0`, `gs_sorted1`, `gs_sorted2` | oso_garrison |
| `oso_squire_do` | 2 | 파랑→NEWS: `pm_done_line_free`, `pm_done_line` | oso_promote |
| `oso_stock_put` | 3 | 파랑→NEWS: `stk_moved`; 빨강→BAD: `stk_full`, `stk_none` | oso_stock |
| `oso_stock_sell` | 2 | 파랑→NEWS: `stk_sold`; 빨강→BAD: `stk_cap` | oso_stock |
| `oso_withdraw` | 1 | 파랑→NEWS: `fn_done_out` | oso_finance |
| `prsnt_oso_ckstat` | 3 | BAD: `cks_sw_block`; 파랑→NEWS: `cks_none` | 자기 |
| `prsnt_oso_orderpatrol` | 1 | 파랑→NEWS: `op_returning` | 자기 |
| `prsnt_oso_orders` | 6 | 파랑→NEWS: `od_ck_g_done`, `od_nm_done`; 빨강→BAD: `od_nm_bad` | 자기 |
| `prsnt_oso_preset_edit` | 13 | 빨강→BAD: `ps_e_rows`, `ps_e_empty`, `ps_e_over`; 파랑→NEWS: `ps_saved` | 자기 |
| `prsnt_oso_presets` | 9 | 빨강→BAD: `ps_need_sel`, `ps_full`, `ps_unusable`; 파랑→NEWS: `ps_copied`, `ps_deleted` | 자기 |
| `prsnt_oso_sets` | 12 | 파랑→NEWS: `fs_loaded`, `fs_saved`, `fs_deleted`; 빨강→BAD: `fs_bad`, `fs_noname`, `fs_full`, `fs_none` | 자기 |
| `omcs_army_create` | 2 | 파랑→NEWS: `ar_new_free`, `ar_new` | omcs_compose omcs_recruit |
| `omcs_bg_move` | 2 | 파랑→NEWS: `bg_done1`, `bg_done2` | omcs_budget |
| `omcs_ch_budget` | 2 | 빨강→BAD: `bg_cap`; 파랑→NEWS: `ch_budgeted` | oso_cheat |
| `omcs_gear_auto` | 1 | 파랑→NEWS: `gr_done` | omcs_gear |
| `omcs_gear_do` | 2 | 파랑→NEWS: `gr_done`, `gr_done0` | omcs_gear |
| `omcs_ld_appoint` | 1 | 파랑→NEWS: `ld_done` | omcs_lord |
| `omcs_ps_set` | 2 | 빨강→BAD: `ps_cut`; 파랑→NEWS: `ps_set` | oso_presets |
| `omcs_recruit` | 2 | 파랑→NEWS: `rc_done_free`, `rc_done` | omcs_recruit |
| `omcs_retire` | 1 | 파랑→NEWS: `ret_done` | omcs_detail |
| `omcs_rk_down` | 1 | 빨강→BAD: `gw_down` | omcs_rank |
| `omcs_xc_close` | 1 | 빨강→BAD: `xc_over` | 메뉴 omcs_army 메뉴 stronghold |
| `prsnt_omcs_army` | 1 | 파랑→NEWS: `am_called` | 자기 |
| `prsnt_omcs_compose` | 3 | 파랑→NEWS: `cp_done`; 빨강→BAD: `cp_budget` | 자기 |
| `prsnt_omcs_council` | 1 | 파랑→NEWS: `gd_set` | 자기 |
| `prsnt_omcs_fief` | 1 | 빨강→BAD: `ldw_11` | 자기 |
| `prsnt_omcs_gear` | 1 | 파랑→NEWS: `gr_ok` | 자기 |
| `prsnt_omcs_gorder` | 3 | 파랑→NEWS: `gd_set` | 자기 |
| `prsnt_omcs_group` | 2 | 파랑→NEWS: `gd_norally`, `gd_stopped` | 자기 |
| `prsnt_omcs_orders` | 6 | 파랑→NEWS: `od_set`, `od_stop` | 자기 |
| `prsnt_omcs_recruit` | 1 | 빨강→BAD: `rc_bad` | 자기 |
| `prsnt_omcs_settings` | 2 | 파랑→NEWS: `clean_done`; 빨강→BAD: `clean_left` | 자기 |
| `prsnt_omcs_target` | 3 | 파랑→NEWS: `gd_set`, `gd_rset`, `od_set` | 자기 |
| `pctf_report` | 1 | 흰색→NEWS: `status` | 메뉴 pctf_main |
| `pctf_toggle` | 1 | 흰색→NEWS: `toggled` | 메뉴 pctf_main pctf_settings |
| `menu_pctf_equip` | 2 | 흰색→NEWS: `eq_default_done`, `eq_cancelled` | 자기 |
| `menu_pctf_reset_confirm` | 1 | 흰색→NEWS: `reset_done` | 자기 |
| `prsnt_pctf_editor` | 114 | 흰색→NEWS: `e_err5`, `e_need_sel`, `e_no_children`, `e_already_root`, `e_root_has_parent`, `e_checked`, `e_applied`, `e_err1` 등 16종 | 자기 |
| `prsnt_pctf_main` | 16 | 흰색→NEWS: `not_ready`, `s01_checked`, `x_saved`, `x_not_saved` | 자기 |
| `prsnt_pctf_presets` | 24 | 흰색→NEWS: `p_saved`, `p_err4`, `p_err5`, `p_deleted`, `p_loaded`, `p_err1`, `p_err2`, `p_err3` | 자기 |
| `prsnt_pctf_recruit` | 12 | 흰색→NEWS: `r_err2`, `r_done`, `r_err1`, `r_err3`, `r_err4` | 자기 |
| `prsnt_pctf_settings` | 52 | 흰색→NEWS: `reset_done`, `x_loaded`, `x_nofile`, `x_sync_set`, `x_sync_set_new`, `x_saved`, `x_not_saved`, `x_deleted_sync` 등 16종 | 자기 |
| `prsnt_pctf_stats` | 82 | 흰색→NEWS: `s_limit`, `s_applied` | 자기 |
| `prsnt_pctf_trees` | 18 | 흰색→NEWS: `s10_renamed`, `ws_empty`, `s10_cleared`, `s10_cloned`, `t_err1`, `t_err2`, `t_err3`, `s10_done`, `s10_activated` | 자기 |
| `prsnt_pctf_upgrade` | 16 | 흰색→NEWS: `u_need_target`, `u_done`, `u_err1`, `u_err2`, `u_err4`, `u_err5`, `u_err6`, `u_err3` | 자기 |
| `prsnt_pctf_workshop` | 21 | 흰색→NEWS: `ws_discarded`, `ws_cloned`, `ws_was_reset`, `ws_nothing`, `ws_empty`, `ws_applied`, `ws_lv_low`, `ws_lv_done` 등 11종 | 자기 |
| `dpl_gift` | 4→8 | `n_gift_wait`, `n_nogold2`, `n_gift_full` 분홍→BAD, `n_gift` 하늘→NEWS(외교 화면일 때만). 대화에서는 원래 색 | dpl, 대화 |

### 그대로 둔 알림 (49자리)

| 자리 | 건 | 문구(색) | 뜨는 곳 |
| --- | --- | --- | --- |
| `dpl_appear_new` | 1 | 하늘: `n_appear` | 지도 |
| `dpl_appoint` | 1 | 하늘: `n_lord` | 지도 |
| `dpl_daily` | 6 | 노랑: `x_ally`, `x_def`, `x_trade`; 하늘: `x_ally`, `x_def`, `x_trade` | 엔진 지도 |
| `dpl_deal` | 3 | 분홍: `n_fief_s`, `n_fief_x` | 지도 dpl_terms |
| `dpl_envoy` | 6 | 분홍: `n_lost`, `n_void`, `n_keep`, `n_nogold`, `n_no`; 노랑: `n_yes` | 지도 |
| `dpl_hero_check` | 19 | 분홍: `n_hero_gone` | 지도 |
| `dpl_join` | 2 | 하늘: `n_join` | 대화·엔진·지도·여러 메뉴와 화면 |
| `dpl_treaty` | 2 | 노랑: `n_treaty_me`; 하늘: `n_treaty` | 메뉴 dpl_offer 엔진 지도 dpl_terms |
| `menu_dpl_offer` | 2 | 분홍: `n_void`, `n_keep` | 자기 |
| `nfr_add` | 2 | 하늘: `pts_up`; 분홍: `pts_down` | 대화·임무·엔진·지도·여러 메뉴와 화면 |
| `oso_auto_promote` | 1 | 파랑: `ap_done` | 지도 |
| `oso_auto_recruit` | 1 | 파랑: `ar_done` | 지도 |
| `oso_build_check` | 1 | 파랑: `fc_done` | 지도 oso_facility oso_hq |
| `oso_cks_equip` | 2 | 흰색: `cks_eq_busy` | oso_ckstat |
| `oso_nb_week` | 1 | 파랑: `nb_week` | 지도 |
| `oso_op_clear` | 1 | 파랑: `op_disbanded` | 지도 oso_orderpatrol |
| `oso_op_form` | 2 | 파랑: `op_formed`; 빨강: `op_form_fail` | 지도 oso_orderpatrol |
| `oso_op_home` | 5 | 파랑: `op_sheltered`, `op_refilled`; 빨강: `op_unpaidw`, `op_waiting`, `op_held` | 지도 oso_orderpatrol |
| `oso_op_lose` | 1 | 빨강: `op_lost` | 지도 oso_orderpatrol |
| `oso_op_tick` | 4 | 파랑: `op_xwait`, `op_xended`, `op_returning`; 빨강: `op_refuge` | 지도 |
| `oso_patrol_disband` | 1 | 파랑: `pt_disbanded` | 지도 oso_patrol |
| `oso_ps_opfill` | 1 | 파랑: `ps_recruited` | 메뉴 stronghold 지도 oso_orderpatrol oso_presets |
| `oso_settle` | 5 | 파랑: `st_paid`, `st_resume`, `op_paid`; 빨강: `st_short`, `op_unpaid` | 지도 |
| `oso_train` | 1 | 빨강: `tr_nofee` | 지도 |
| `omcs_ai_flee` | 1 | 빨강: `ai_flee` | 메뉴 omcs_army 지도 omcs_army omcs_council omcs_gorder omcs_gpick omcs_orders omcs_target |
| `omcs_army_tick` | 1 | 파랑: `ar_home` | 메뉴 omcs_army 지도 omcs_army omcs_council omcs_gorder omcs_gpick omcs_orders omcs_target |
| `omcs_disband` | 1 | 파랑: `ar_gone` | 메뉴 omcs_army 지도 omcs_army omcs_council omcs_gorder omcs_gpick omcs_orders omcs_target |
| `omcs_escape` | 1 | 파랑: `ar_free` | 지도 |
| `omcs_exp` | 5 | 파랑: `gw_up` | 메뉴 total_defeat 메뉴 total_victory 엔진 지도 |
| `omcs_fill_auto` | 2 | 파랑: `ar_fill_free`, `ar_fill` | 메뉴 omcs_army 지도 omcs_army omcs_council omcs_gorder omcs_gpick omcs_orders omcs_target |
| `omcs_gr_run` | 3 | 빨강: `gx_lost`; 파랑: `gx_go`, `gx_end` | 지도 omcs_council omcs_gorder omcs_gpick omcs_target |
| `omcs_gw_daily` | 1 | 파랑: `gw_can` | 지도 |
| `omcs_heal` | 1 | 파랑: `gw_heal` | 지도 |
| `omcs_ld_end` | 1 | 파랑: `ld_off` | 엔진·지도·여러 메뉴와 화면 |
| `omcs_order_run` | 5 | 빨강: `od_lost`; 파랑: `od_arrive`, `od_safe` | 메뉴 omcs_army 지도 omcs_army omcs_council omcs_gorder omcs_gpick omcs_orders omcs_target |
| `omcs_rk_up` | 2 | 파랑: `gw_rank_free`, `gw_rank` | 지도 omcs_rank |
| `omcs_settle` | 3 | 파랑: `st_paid`; 빨강: `st_up`, `st_wage` | 지도 |
| `omcs_sg_auto` | 1 | 파랑: `sg_auto` | 지도 |
| `omcs_sg_run` | 7 | 파랑: `sg_won`, `sg_begin`, `sg_go`; 빨강: `od_lost`, `sg_end`, `sg_wait`, `sg_lift` | 메뉴 omcs_army 지도 omcs_army omcs_council omcs_gorder omcs_gpick omcs_orders omcs_target |
| `menu_omcs_army` | 1 | 파랑: `od_set` | 자기 |
| `pctf_initialize` | 1 | 흰색: `x_auto_loaded` | 메뉴 pctf_main |
| `pctf_inject_error` | 1 | 흰색: `injected` | 없음 |
| `pctf_sample_edit` | 1 | 흰색: `sample_done` | 없음 |
| `dfes_appear_one` | 1 | 하늘: `n_appear` | 지도 |
| `dfes_drive` | 1 | 하늘: `n_siege` | 지도 |
| `dfes_extinct` | 1 | 분홍: `n_extinct` | 대화 지도 |
| `dfes_fall` | 1 | 하늘: `n_fall` | 대화 지도 |
| `dfes_found` | 1 | 하늘: `n_found` | 엔진 nfr_cheat |
| `dfes_step` | 2 | 분홍: `n_crisis`, `n_decline` | 대화 지도 |

강화 조건 화면(`prsnt_dpl_terms`)의 `t_yes`·`t_no`도 지시대로 그대로다(화면이 닫히고 지도나 원본 메뉴로 돌아간 뒤 기록 줄로 남는다). 개인 기사단 능력치 화면의 `cks_sw_block` 두 건은 원래 `0x8A1C00`이었고, 값은 그대로 두고 상수 이름으로만 바꿨다.

### 지시서 목록에 없던 알림의 판정

| 알림 | 판정 | 까닭 |
| --- | --- | --- |
| `menu_dpl_offer`의 `n_void`·`n_keep` | 그대로 | 알림 뒤 `change_screen_return`으로 지도에 나간다 |
| `oso_ck_back`의 `cks_eq_done`·`cks_eq_same` | NEWS | 같은 스크립트의 `od_ck_nochange` 판정을 따름(장비 창이 닫힌 뒤 메뉴를 거쳐 화면이 열림) |
| `cks_none`, `cks_done_free`와 `_free` 갈래, `fn_cap`, `bg_cap` | 옆의 원래 알림대로 | 검수 세션의 지시 |
| `gq_m_busy`·`gq_m_nomem`·`gq_m_noreset` | NEWS | 거절 문구지만 원래 색이 파랑이라 색 규칙대로 |
| `dpl_deal`의 `n_fief_s`·`n_fief_x`, `dpl_envoy`의 `n_void`·`n_keep` | 그대로 | 지도에서 뜬다(지시서 방법 3) |

### 지시와 다르게 한 것

- `msgcol`: 합친 코드에 이미 있던 기록을 길이 맞춤 꼴(`self.msgcol[len(self.msgs):] = [색]`)로 바꿨다. 시험 여러 곳이 `msgs.clear()`만 불러 두 목록의 길이가 어긋났기 때문이다. `msgs`와 색의 자리가 늘 맞는다.
- 병종 공방 메뉴 선택지 셋과 화면 9개 전체의 색은 `test_core.py`가 아니라 `test_tree_cfg.py`에서 단정한다. `test_core.py`는 완성된 메뉴·화면 파일을 만들지 않는다.
- `test_oso_cheat.py`에서 `fc_started`의 옛 색 값을 글로 찾던 줄 하나를 상수로 맞췄다.

## 3. 번호와 레코드

- 새 레코드·전역 변수·슬롯: 없음.
- `build\final2\m1b\module`과 `build\final2\w\V035\chain2\module`을 견줬다. 파일 214개의 목록이 같고 내용이 다른 것은 `menus.txt`·`presentations.txt`·`scripts.txt` 셋이다. 이름 목록과 수는 모두 같다(전역 변수 3,215, 문자열 7,546, 메뉴 404, 스크립트 1,423, 화면 145). 색 인자 말고 다른 블록은 `dpl_gift` 하나다(연산 48→68).
- `build\er2\module`과 견주면 아이템 2,835, 병종 3,385, 세력 76, 퀘스트 89, 부대 틀 312, 부대 256, 장면 489, 화면 145개는 이름과 차례가 같고, 메뉴는 앞 402개가 같다(뒤에 2개). 전역 변수는 2270번부터 다른데 이 항목 앞의 OSO2 수정이 `oso_cheat`를 채움 칸에 넣은 것이다(`FIX_REPORT_OSO2.md` 3절에 기록됨). 이 항목이 만든 차이는 없다.
- 세이브 호환: 영향 없음(색 인자는 세이브에 남지 않는다).

## 4. 시험

`tools/wbmerge/mini_chain.py --from 8`로 이어 만든 `build\final2\w\V035\chain2`(`validate.py` 통과)를 입력으로 `runall.sh`의 시험 64줄을 같은 인자로 돌렸다. 명령 꼴은 `py -I -X utf8 <시험> <단계 폴더> < /dev/null`이다.

| 묶음 | 결과 |
| --- | --- |
| 전체 64줄 | 통과 64(첫 실행 62, 재실행 2) |
| 지시서가 정한 시험(`test_dpl`·`test_nfr`·`test_oso*`·`test_omcs*`·`tools/pctf/test_core`·`test_dfes` PART=4,0~4,3) | 모두 통과 |

재실행한 두 줄:

- `test_omcs_army.py`: 새 단정의 문구 이름 두 개(`omcs_ldw_11`·`omcs_rc_bad`)를 시험 표에 잘못 적어 실패했다. 두 알림은 원래 빨강이라 `NOTE_BAD`가 맞고, 시험 표만 고쳐 통과했다. 생성기는 바꾸지 않았다.
- `test_port_features.py --quick`: 작업 폴더에 번역 csv 입력(`build\pandol_overlay`)이 없어 3건이 실패했다. 자기 출력 폴더에 `tools\`와 그 csv를 복사해 돌리니 통과했다.

로그는 `build\final2\w\V035\log2\`에 있다(재실행은 `*.2.log`, 고치기 전은 `log_before\`).

## 5. 게임에서 볼 것

한 장씩 캡처해 글자가 읽히는지 본다.

1. `DPL-G08`: 외교 화면에서 선물 알림(어두운 색).
2. 영주 대화의 선물 알림(밝은 색 그대로).
3. 기사단 요새 재정 입금 알림.
4. 개인 기사단 능력치 적용 알림.
5. 장비 창의 `cks_eq_busy`(밝은 색 그대로).
6. 병종 공방 능력치 화면의 레벨 알림.
7. 병종 공방 메뉴의 상태 보고 알림.
8. 중립 국가 모집 알림.

메뉴에 머무는 알림 가운데 어둡게 바꾼 것이 실제로 어두운 창 위에 뜨면 그 줄만 밝은 색으로 되돌린다. 대상: `dpl_donate`(도시·마을 메뉴), `oso_ck_back`, `oso_op_close`, `oso_enforce_limit`, `omcs_xc_close`, `pctf_report`, `pctf_toggle`, `menu_pctf_equip`, `menu_pctf_reset_confirm`.

어두운 색 알림은 화면을 닫은 뒤에도 잠시 지도 위에 남을 수 있다. 지도 배경에서 흐려 보이는지도 함께 본다.

## 6. 새로 본 것

- `pctf_inject_error`와 `pctf_sample_edit`는 부르는 곳이 없다(알림 색은 그대로 뒀다).
- 중립 국가 건국 알림(`dfes_found`)은 치트 화면 위에서도 뜨지만 지시대로 밝은 색이라, 그 화면에서는 여전히 흐리다.

## 7. 하지 않은 것

- 전체 빌드(`build_complete.ps1`)와 `runall.sh` 자체: 작업 폴더 규칙이 금지한다. 대신 8단계부터 이어 만든 출력에 같은 시험을 돌렸다.
- 설치와 게임 확인: 규칙이 금지한다. 5절을 검수 세션이 본다.
- `docs/final2/work/`의 시나리오 줄, `docs/FEATURES.md`, `HANDOFF.md`: 고치지 않는 문서다.
- 병합·푸시·PR: 하지 않았다.

## 출처

- 지시서: `docs/final2/fix/unit/DPL.md`의 `V035`, 공통 규칙 `docs/final2/fix/FIX_COMMON.md`
- 알림 목록과 견줌 도구(git 제외): `build\final2\w\V035\`의 `notes.py`·`same.py`·`diff.txt`
