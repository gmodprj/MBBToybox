"""OSO 생성기: 상수·문구·설정. 조립과 실행은 oso_patch.py(모두 거기서 다시 내보낸다)."""
import argparse
import json
import os
import shutil
import sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from wbfmt import read_lines, write_lines, load_names, parse_block, block_tokens  # noqa: E402
from port_items import split_tail, PortError, KINDS  # noqa: E402
from pf_settings import txt, font_ok  # noqa: E402
from pf_hooks import assemble  # noqa: E402
import uis_patch as UIS  # noqa: E402
from oso_meshes import ROW_H, ROW_WIDTHS  # noqa: E402


DEF_CONFIG = os.path.join(HERE, 'oso.json')
DEF_LAYOUT = os.path.join(HERE, 'oso_layout.json')
BASE_DEFAULT = 2000
VERSION = 4                    # 2 = P7 자동 승급 기본값, 3 = P15 자동 보충 기본값, 4 = OSO_23 순찰대 기록을 trp_oso_store_5로(oso_init 분기)
FACILITIES = ['barracks', 'training', 'school', 'storage', 'stable', 'supply', 'admin', 'infirmary', 'command', 'armory',
              'warhq', 'quarters', 'cko']   # 의무실 A33, 지휘부 A53(P11), 무기고 A86(P17), 군사 본부·지휘관 숙소 A116(P24), 개인 기사단 지부 A127(OSO_19)
# 변수 순서 = 세이브 번호(oso_layout.json). 새 변수는 끝에만 더한다
VARS = (['oso_version', 'oso_off', 'oso_funds', 'oso_last_day', 'oso_suspended']
        + [f'oso_lv_{f}' for f in FACILITIES[:7]] + ['oso_ui_open']                                     # P1
        + ['oso_wk_in', 'oso_wk_wd', 'oso_wk_out', 'oso_lw_in', 'oso_lw_wd', 'oso_lw_out',               # P2 장부(이번 주·지난주)
           'oso_rc_troop', 'oso_rc_dest', 'oso_rc_qty', 'oso_confirm', 'oso_fin_amt', 'oso_lv_infirmary']
        + ['oso_pm_tab', 'oso_pm_party', 'oso_pm_row', 'oso_pm_qty', 'oso_pm_mode']                     # P3 승급소 선택
        + ['oso_gs_filter', 'oso_gs_page']                                                            # P4 주둔군 화면
        + ['oso_build_fac', 'oso_build_lv', 'oso_build_paid', 'oso_build_done', 'oso_fc_sel']          # P5 건설·시설 화면
        + ['oso_train_target', 'oso_ap_on', 'oso_ap_day', 'oso_ap_cap', 'oso_ap_maxlv', 'oso_ap_excl'])  # P7 훈련 대상·자동 승급
STORES = [f'trp_oso_store_{i}' for i in range(1, 11)]   # P10(A48): 창고 최대 10쪽. 1~3은 P1, 4~10은 P10(목록 끝에 추가)
STORE = STORES[0]
UI_SLOT = 0                    # trp_oso_store_1 슬롯 0~99: 화면 오버레이 번호(OSO_11 2절)
MENU, ANCHOR = 'menu_stronghold', 'mno_town_leave'
MENU_OPTIONS_EXPECT = 15       # 2026-11-28 실측. 다르면 다른 생성기가 요새 메뉴를 바꾼 것이니 멈춘다
HQ, SETTINGS, HOOK_PRSNT = 'prsnt_oso_hq', 'prsnt_oso_settings', 'prsnt_mod_options'
RECRUIT, FINANCE = 'prsnt_oso_recruit', 'prsnt_oso_finance'
PROMOTE = 'prsnt_oso_promote'
GARRISON = 'prsnt_oso_garrison'
FACILITY = 'prsnt_oso_facility'
TRAINING, STORAGE = 'prsnt_oso_training', 'prsnt_oso_storage'
PATROL = 'prsnt_oso_patrol'
CONFIG = 'prsnt_oso_config'
OPATROL = 'prsnt_oso_orderpatrol'
REPORT = 'prsnt_oso_report'
STOCK = 'prsnt_oso_stock'
EIMP = 'prsnt_oso_eximp'          # 성채 내보내기·가져오기(OSO_18)
ORDERS = 'prsnt_oso_orders'       # 기사단(OSO_19, oso_orders.PRSNT)
CHEAT = 'prsnt_oso_cheat'         # 치트(OSO_20, oso_cheat.PRSNT)
SETS = 'prsnt_oso_sets'           # 설정 파일(OSO_20, oso_sets.PRSNT)
GMQ = 'prsnt_oso_gmq'             # 기사단 관계와 기사단장 퀘스트(OSO_21, oso_gmq.PRSNT)
PICK = 'prsnt_oso_pick'           # 순찰대 거점 고르기(OSO_22, oso_pick.PRSNT)
PRESETS, PEDIT = 'prsnt_oso_presets', 'prsnt_oso_preset_edit'      # 순찰대·군대 프리셋 목록·구성(OSO_23, oso_preset)
CKSTAT = 'prsnt_oso_ckstat'      # 개인 기사단 능력치 수정(OSO_24, oso_ckstat.PRSNT)
NEW_PRSNT = [HQ, SETTINGS, RECRUIT, FINANCE, PROMOTE, GARRISON, FACILITY, TRAINING, STORAGE, PATROL, CONFIG, OPATROL, REPORT, STOCK, EIMP, ORDERS, CHEAT, SETS, GMQ, PICK, PRESETS, PEDIT, CKSTAT]
NEW_SCRIPTS = ['oso_validate', 'oso_init', 'oso_garrison_limit',
               'oso_troop_wage', 'oso_upkeep', 'oso_log', 'oso_recruit_calc', 'oso_recruit_do', 'oso_deposit', 'oso_withdraw',
               'oso_convert_cost', 'oso_healthy', 'oso_wounded', 'oso_move', 'oso_convert_plan', 'oso_convert_do',
               'oso_upgrade_cost', 'oso_lines', 'oso_line_plan', 'oso_line_do', 'oso_line_all',
               'oso_garrison_wage', 'oso_enforce_limit', 'oso_sort_garrison',
               'oso_fac_info', 'oso_fac_set', 'oso_fac_effect', 'oso_build_start', 'oso_build_cancel', 'oso_build_check', 'oso_daily',
               'oso_barracks_limit', 'oso_settle', 'oso_train', 'oso_auto_promote', 'oso_open_shop',
               'oso_patrol_list', 'oso_patrol_return', 'oso_patrol_disband', 'oso_patrol_check',
               'oso_cfg_default', 'oso_cfg_load', 'oso_cfg_save', 'oso_storage_pages',
               'oso_xfer', 'oso_xfer_all', 'oso_op_allowed', 'oso_op_defaults', 'oso_op_pick', 'oso_op_form', 'oso_op_set_ai',
               'oso_op_faction', 'oso_op_find', 'oso_op_home', 'oso_op_tick', 'oso_op_cost',
               'oso_op_base', 'oso_op_save', 'oso_op_avail', 'oso_op_near', 'oso_op_clear', 'oso_op_rcost',     # P12
               'oso_op_open', 'oso_op_close', 'oso_op_restore',
               'oso_train_cost', 'oso_dismiss', 'oso_op_power', 'oso_op_rpower', 'oso_op_threat', 'oso_op_group',     # P13·P14
               'oso_op_refuge', 'oso_squire_plan', 'oso_squire_do', 'oso_auto_recruit',                         # P15
               'oso_trainer', 'oso_op_weight',
               'oso_stock_class', 'oso_stock_price', 'oso_stock_count', 'oso_stock_sell', 'oso_stock_put', 'oso_op_xover', 'oso_op_xset',                          # P17
               'oso_op_lose', 'oso_fin_plan', 'oso_pm_plan', 'oso_open_omcs',
               'oso_ei_ext', 'oso_ei_head', 'oso_ei_omap', 'oso_ei_depth', 'oso_ei_pmatch', 'oso_ei_export', 'oso_ei_import',
               'oso_ord_list', 'oso_ord_ok', 'oso_ord_pick', 'oso_ord_next', 'oso_nb_troop', 'oso_nb_week',                                    # OSO_19(oso_orders.SCRIPTS)
               'oso_imp_cost', 'oso_imp_do', 'oso_ck_quote', 'oso_ck_buy', 'oso_ck_remove', 'oso_ck_setcat', 'oso_ck_open', 'oso_ck_back',
               'oso_ch_gift',      # OSO_20 치트(oso_cheat)
               'oso_set_write', 'oso_set_read', 'oso_set_ext_w', 'oso_set_ext_r', 'oso_set_name', 'oso_set_reg', 'oso_set_delete', 'oso_set_new',      # OSO_20 설정 파일(oso_sets.SCRIPTS)
               'oso_gq_rel', 'oso_gq_pts', 'oso_gq_rank', 'oso_gq_join', 'oso_gq_leave', 'oso_gq_step', 'oso_gq_reset', 'oso_gq_rebuild',      # OSO_21(oso_gmq.SCRIPTS)
               'oso_pick_add', 'oso_pick_list', 'oso_pick_open', 'oso_pick_apply',      # OSO_22(oso_pick.SCRIPTS)
               'oso_ps_prep', 'oso_ps_price', 'oso_ps_check', 'oso_ps_load', 'oso_ps_write', 'oso_ps_name', 'oso_ps_cands', 'oso_ps_add',      # OSO_23(oso_preset.SCRIPTS)
               'oso_ps_open', 'oso_ps_edit', 'oso_ps_apply_op', 'oso_ps_opcan', 'oso_ps_opfill', 'oso_ps_ext',
               'oso_ck_bonus', 'oso_cks_get', 'oso_cks_add', 'oso_cks_cost', 'oso_cks_apply', 'oso_cks_mark', 'oso_cks_show', 'oso_cks_open', 'oso_cks_equip']      # OSO_24(oso_ckstat.SCRIPTS)
EXTRACTED = {'oso_troop_wage', 'oso_convert_cost', 'oso_upgrade_cost', 'oso_lines', 'oso_imp_cost', 'oso_imp_do', 'oso_ck_quote', 'oso_ck_buy', 'oso_ck_remove'}   # 빌드 때 원본·자료에서 만드는 스크립트
OPENS = {'recruit': RECRUIT, 'finance': FINANCE, 'promote': PROMOTE, 'garrison': GARRISON, 'facility': FACILITY,
         'training': TRAINING, 'storage': STORAGE, 'patrol': PATROL, 'opatrol': OPATROL, 'report': REPORT, 'eximp': EIMP, 'orders': ORDERS, 'presets': PRESETS}      # 본부 기능 버튼 중 화면이 있는 것(나머지는 '준비 중')
WAGE_SRC = 'game_get_troop_wage'
# 원본 주급 공식 구간에 허용하는 연산(값 계산·조회만). 다른 연산이 섞이면 생성기가 멈춘다
WAGE_OPS = {'try_begin', 'else_try_begin', 'end_try', 'eq', 'gt', 'ge', 'is_between', 'assign', 'store_character_level', 'val_add', 'val_mul',
            'val_div', 'val_max', 'troop_get_slot', 'troop_is_mounted', 'store_skill_level', 'store_mul', 'store_sub'}
LOG_SLOT = 100                 # trp_oso_store_1 슬롯 100 = 기록 누계, 101~ = 기록(5칸 x log_size)
LOG_KINDS = {'recruit': 1, 'deposit': 2, 'withdraw': 3, 'convert': 4, 'convert_gem': 5, 'line': 6, 'garrison_return': 7,
             'build_start': 8, 'build_done': 9, 'build_cancel': 10, 'settle': 11, 'suspend': 12, 'auto_promote': 13,
             'patrol_return': 14, 'patrol_disband': 15, 'op_form': 16, 'op_return': 17, 'op_disband': 18, 'op_lost': 19,
             'op_upkeep': 20, 'op_unpaid': 21, 'op_roster': 22, 'op_wait': 23, 'dismiss': 24, 'op_shelter': 25,
             'op_refuge': 26, 'auto_recruit': 27, 'shop': 28, 'sell': 29, 'op_xend': 30,
             'cmd_recruit': 31, 'cmd_disband': 32, 'cmd_order': 33, 'cmd_settle': 34, 'cmd_rank': 35, 'cmd_lord': 36, 'cmd_loyal': 37, 'cmd_retire': 38, 'bg_in': 39, 'bg_out': 40,
             'army_new': 41, 'army_fill': 42, 'army_unpaid': 43, 'cmd_escape': 44,
             'ei_out': 45, 'ei_in': 46, 'noble': 47, 'improve': 48, 'ck_order': 49, 'op_preset': 50, 'op_recruit': 51, 'ck_stat': 52}   # P24: OMCS(17단계)가 쓰는 종류
# P6 주간 정산: 게임 날짜가 7의 배수가 될 때마다(A38). 정지 중 교환 화면은 연 때 인원(+1, 0 = 기록 없음)을 슬롯에 두고 그만큼만 허용(A39)
WEEK_DAYS = 7
PRE_EXCHANGE_SLOT = 281
# P7: 창고 쪽 열기 요청(요새 메뉴 머리가 엔진 전리품 화면을 연다), 자동 승급 단계별 계획 인원, 화면 슬롯
LOOT_REQ_SLOT = 282
AP_PLAN_SLOT = 290            # 290~297: 원본 계열 단계마다 오늘 자동 승급할 인원
TR_UI, ST_UI = 400, 430       # 훈련 화면 400~425, 창고 화면 430~445
TRAIN_CLASS = {1: 0, 2: 2, 3: 1}   # 훈련 대상 1 보병·2 기병·3 궁병 → 엔진 병종 분류(grc_infantry 0, grc_archers 1, grc_cavalry 2)
TEMP_PARTY = 'p_temp_party'
EQUIP_SLOTS = 10
SHOP_LOCK = {'stable': 1, 'supply': 2, 'armory': 3}   # UIS 진입 인자(uis_patch LOCK_HORSE·LOCK_FOOD)
# P8 순찰대(A8·A19): 원본 관리인 대화가 만든 pt_stronghold_patrol. 파티 슬롯 123 = 순찰 대상 거점(원본 8시간 트리거 #60이 씀).
# 귀환 = 슬롯 123을 0으로(원본 트리거가 건너뜀) + 요새로 이동, 요새에 닿으면 해산. 해산 = 포로는 요새로, 병력은 제거
PATROL_PT, PATROL_TARGET_SLOT = 'pt_stronghold_patrol', 123
PATROL_LIST_SLOT = 300        # trp_oso_store_1 300~302 순찰대 파티 번호(목록을 만들 때마다), 303 = 해산 확인 대상
PATROL_SEL_SLOT = 303
PATROL_ARRIVE_DIST = 2        # 요새와 이 거리 안이면 도착
PT_UI = 450                   # 순찰대 화면 450~465
AI_TRAVEL_TO_PARTY, AI_PATROL_PARTY = 1, 3
# P10 수치 설정(A46~A49): oso.json의 숫자를 변수 oso_c_<키>로. 생성기는 숫자 대신 변수 이름을 넣은 설정 사본(rcfg)으로 연산을 만든다.
# 값은 WSE2 JSON 사전 파일 osoconfig(모든 세이브 공용)에서 게임 시작·세이브 로드 때 읽고, 설정 화면에서 바꾸면 바로 저장
CFG_UI, CFG_PAGE_SLOT = 470, 469   # 설정 화면 오버레이 470~499, 쪽 번호
CFG_ROWS = 14
CFG_RANGE = 600                # 설정 줄의 '현재 값' 글자 600~613. 숫자 상자는 네 자리까지만 보인다(2026-11-29 게임 내)
# P11 기사단 순찰대(A50~A57): 지휘부 등급만큼(최대 3개) 주둔군에서 편성. 기록 = trp_oso_store_1 슬롯 500 + 20 x 번호 + 칸
OP_PT, OP_MAX, OP_BASE, OP_W = 'pt_oso_patrol', 10, 0, 20
# OSO_23(A132): 순찰대 10개. 기록·기본 인원은 trp_oso_store_5(OPS)로 옮겼다. 버전 4 이전 자리(trp_oso_store_1): 기록 500 + 20 x 번호, 기본 인원 700 + 50 x 번호, 3개
OPS = STORES[4]
OLD_OP_BASE, OLD_RS_BASE, OLD_OP_N = 500, 700, 3


def op_allow(cm, dst, lv):
    """OSO_23(A132): 지휘부 등급(lv) → dst 허용 순찰대 수(등급별 설정 command_n1~3, 0~OP_MAX). cm = 설정 사본의 지휘부."""
    n = len(cm['patrols'])
    return [f'assign {dst} 0', *[x for k in range(1, n + 1) for x in ('try_begin', f'eq {lv} {k}' if k < n else f'ge {lv} {k}', f'assign {dst} {cm["patrols"][str(k)]}', 'end_try')],
            f'val_clamp {dst} 0 {OP_MAX + 1}']
F_PARTY, F_SIZE, F_KPCT, F_MISSION, F_ANCHOR, F_RADIUS, F_FAC, F_RET, F_STATE, F_TARGET = range(10)
# P14(A71~A73): 정비 끝 시각, 편성 시각, 연속 전멸 수. 강한 적이 이 거리 안에 오면 후퇴
F_REST, F_FORMED, F_STREAK = 10, 11, 12
F_SAFE = 13                        # P15(A75): 복귀 중 강한 적을 피해 들어갈 도시·성(0 = 없음)
OP_STREAK_HOURS, OP_STREAK_MAX = 168, 3
BESIEGED_SLOT = 54                 # 거점을 포위한 파티(없으면 -1, 원본 단순 트리거 27과 같은 비교)
OP_GROUP_DIST = 3                  # A74: 이 거리 안의 같은 편 적 부대를 한 무리로 합산
# 상태: 없음, 임무 중, 복귀해 보충, 복귀해 해산, (파티 없음) 재편성 대기, (파티 없음) 운영비 대기, 복귀해 운영비 대기
ST_NONE, ST_ACTIVE, ST_REFILL, ST_DISBAND, ST_WAIT, ST_UNPAID, ST_RECALL, ST_RETREAT = range(8)      # 7 = 강한 적을 피해 요새로(P14)
# P12(A61~A66): 기본 인원 = OPS(trp_oso_store_5)의 슬롯 200 + 50 x 번호(RS_BASE, RS_W. OSO_23 전에는 700 + 50 x 번호)에 병종 수, 그 뒤 (병종, 인원) 쌍. 인원 선택은 엔진 교환 화면에 사본만 넣는다:
# 왼쪽 = 주둔군 건강 병력, 오른쪽 = 기본 인원. set_main_party로 주 부대를 잠시 오른쪽 정적 파티로 바꾼다(2026-11-29 실측)
RS_BASE, RS_W, RS_MAX, RS_TOTAL = 200, 50, 20, 500      # OSO_23부터 OPS의 슬롯
RS_REQ, RS_OPEN = 283, 284         # 열기 요청, 열려 있음(번호 + 1)
RS_RIGHT, RS_LEFT = 'p_temp_casualties_2', 'p_temp_casualties_3'
# P13 주둔군 해산(A67): 화면 줄의 병종 870~879, 고른 병종 880, 단위 881(0 = 1명, -1 = 전부)
GS_ROW_TROOP, GS_SEL, GS_UNIT = 870, 880, 881
# 수정 지시서 3 DSN-20(추가 작업 B): 주둔군 화면에서 마지막으로 누른 정렬 기준(1 레벨순, 2 인원순, 3 병과순, 0 = 없음). 그 버튼의 글자를 붉게 그린다.
# 화면을 다른 곳에서 열 때(본부의 주둔군 버튼, 교환 화면에서 돌아올 때, 요새 메뉴의 주둔군 관리) 0으로 지운다. 옛 세이브는 0이라 표시가 없다.
# 화면 오버레이 번호 구역(UI_SLOT + n)이 아닌 상태 슬롯. 2026-12-04 build\fin4b의 모든 단계 txt에서 병종 상수 슬롯 909가 쓰이지 않음을 확인했다(port_features.slot_usage_text:
# 창고 재고 890~905·910~925와 포인트 빚 906~908 사이의 빈 번호). 10단계 재배정이 고르지 않게 port_features.SLOT_RESERVED에도 넣었다.
GS_SORT_SLOT = 909
# P15 본부 대분류(A79): 고른 분류 슬롯, 분류 버튼 오버레이 22~26. 기능이 하나뿐인 분류는 바로 연다
HQ_CAT_SLOT, HQ_CAT_UI = 466, 22
# P16: 관리인 대화 → 본부(A82). 대화 줄은 목록 끝, 요새 메뉴 머리가 요청을 보고 연다. 훈련 담당자(A85)는 동료(병종 슬롯 2 = 5)
HQ_REQ = 285
# P19(R19) 닫은 뒤 돌아갈 화면: 1 주둔군(교환 화면), 2 창고(창고 쪽), 3 본부(상점). 여는 차례에 적고 다음 메뉴 머리가 쓰고 지운다
RET_SLOT, RET_GARRISON, RET_STORAGE, RET_HQ = 286, 1, 2, 3
# U14(2차 최종 검수) 설정 화면을 연 곳: 0 야영 쪽(모드 설정), 1 요새 메뉴. 여는 두 곳이 늘 적고, 설정 화면과 치트 장비 고르기(oso_ckstat)의 복귀가 읽는다
SET_FROM = 287
DLG_FROM, DLG_ID = 'dlga_order_constable_player_response:order_constable_patrols', 'dlga_order_constable_player_response:oso_open_hq'
OCC_SLOT, OCC_COMPANION = 2, 5
TRAINER_SKILL = 'skl_trainer'
# P17 창고 재고(A87): 분류 0 무기, 1 방어구, 2 말, 3 식량, 4 기타. 계산 결과 슬롯 890 + 3 x 분류(개수, 팔 수 있는 개수, 판매가), 고른 분류 905, 화면 910~925
STOCK_N, STOCK_SEL, STOCK_UI = 890, 905, 910
STOCK_TYPES = [(2, 3, 4, 5, 6, 8, 9, 10, 16, 17, 18), (7, 12, 13, 14, 15), (1,)]
STOCK_NAMES = ['무기', '방어구', '말', '식량', '기타']
GEM, POUCH = 'itm_qualis', 'itm_qualis_pouch'
# P17 원정(A88): 순찰대 기록 칸 14 기간(일), 15 끝 시각(0 = 출동할 때 정함), 16 목표 도시·성
F_XDAYS, F_XEND, F_XC = 14, 15, 16
F_PRESET = 17                      # OSO_23(A136): 1 = 기본 인원이 프리셋에서 옴(모자란 병종을 모집한다)
CATS = [('force', '병력', ('recruit', 'promote', 'garrison', 'training', 'orders')), ('build', '시설', ('facility',)), ('money', '재정', ('finance', 'report', 'eximp')),
        ('supplies', '군수', ('storage', 'stable', 'supply', 'armory')), ('scout', '순찰', ('patrol', 'opatrol', 'presets'))]
WAR_UI = HQ_CAT_UI + len(CATS)     # P24 여섯째 대분류 '군사 지휘'(슬롯 27): oso_open_omcs를 부른다. 17단계가 이 스크립트를 바꾼다
REP_UI, REP_PAGE, REP_ROWS = 860, 467, 14     # P9 보고서: 오버레이 860~862, 쪽 번호. 한 쪽 14줄(마지막 줄 y 205, 알림 구역 위. DSN-30)
OP_UI, OP_SEL_SLOT = 560, 468      # 화면 오버레이 560~580(OSO_23: 581~ 순찰대 칸 10개, 591 프리셋), 고른 순찰대 번호
OP_TILE = 21                       # OSO_23: 순찰대 칸 오버레이 = OP_UI + 21 + 번호
OP_TICK_HOURS = 1                  # 임무 판단 단순 트리거(목록 끝, 매일 처리 뒤)
OP_ARRIVE = 2
AI_ATTACK = 4
CENTERS = ('p_town_1', 'p_salt_mine')   # 도시·성·마을 = [p_town_1, p_salt_mine)
LORD_PARTY, RAID_STATE = 13, 5      # 파티 슬롯 0 = 13 영주 부대, 4 = 5 약탈, 5 = 대상 마을(원본 process_hero_ai·party_set_ai_state, 2026-11-29)
VILLAGE_FROM = 'p_village_1'
LORD_SLOT = 7                      # 거점 영주(원본에서 trp_player와 118곳 비교)
# '약탈군'(A55 아님, 임무 3): 왕국이 아닌 도적·습격 세력. 요새 세력과 적대일 때만
RAIDER_FACS = ['fac_outlaws', 'fac_deserters', 'fac_mountain_bandits', 'fac_forest_bandits', 'fac_rebel_peasants', 'fac_dshar_raiders',
               'fac_robber_knights', 'fac_mett_renegades', 'fac_jatu', 'fac_red_brotherhood', 'fac_heretics', 'fac_snake_cult',
               'fac_undeads', 'fac_slavers', 'fac_peasant_rebels']
# P5 시설: 화면 이름(시설 번호 1~8 = FACILITIES 순서), 등급 명칭(명세 12절), 매일 처리 단순 트리거
FAC_NAMES = {'barracks': '병영', 'training': '훈련장', 'school': '기사단 학교', 'storage': '창고', 'stable': '마구간', 'supply': '보급창고',
             'admin': '행정청', 'infirmary': '의무실', 'command': '지휘부', 'armory': '무기고',
             'warhq': '군사 본부', 'quarters': '지휘관 숙소', 'cko': '개인 기사단 지부'}
FAC_ICON = {'cko': 'cko'}        # 시설 아이콘 이름이 시설 키와 다른 것(OSO_19)
FC_ROW_P = 36                    # 시설 줄 간격(13줄, OSO_19 카드 하단 정합)
GRADE_NAMES = ['미건설', '기본', '확장', '발전', '전문화', '최고급']
CMD_RANKS = ['평기사', '기사대장', '고위기사', '군단장', '총사령관']      # OMCS 지휘관 계급(군사 본부 등급 1~5)
DAILY_HOURS = 24
DAILY_CATCHUP = 30             # 한 번에 따라잡는 최대 일수
FC_UI = 380                    # 시설 화면 오버레이 슬롯 380~399
# P4: 원본 예산(prsnt_budget_report)이 요새 주둔군 임금을 면제하는 '추대 직후 구성'(A36: 규칙은 그대로, 화면에 안내)
INITIAL_GARRISON = dict(total=330, knight=50, sergeant=80, extra=[('trp_mercenary_armcrossbow', 100), ('trp_mercenary_swordsman', 100)])
GARRISON_PAY = (3, 4, 500)     # 유료일 때 주간 임금 = 주급 합 x 3/4 + 500 (원본 예산)
GS_UI = 350                    # 주둔군 화면 오버레이 슬롯 350~375
EXCHANGE_REQ_SLOT = 280        # 주둔군 화면 '교환 화면' 요청 표시(요새 메뉴 머리가 보고 연다)
GS_ROWS = 6
GS_FILTERS = [(0, 1000), (1, 21), (21, 31), (31, 1000)]   # 전체, 1~20, 21~30, 31 이상
# P3: 작전실 변환 공식(대화 안)·기본 승급 비용(game_get_upgrade_cost 앞부분)을 떼어 오는 구간과 허용 연산
CONV_FROM, CONV_TO = 'store_sub reg2 450 player_honor', 'val_clamp reg3 4 36'
CONV_OPS = {'store_sub', 'try_begin', 'else_try_begin', 'end_try', 'eq', 'val_mul', 'val_div', 'store_faction_of_troop', 'store_relation',
            'val_clamp'}
UPC_SRC = 'game_get_upgrade_cost'
UPC_FROM, UPC_LAST = 'store_character_level :l1 :l0', 'assign reg0 200'
UPC_OPS = {'store_character_level', 'try_begin', 'else_try_begin', 'end_try', 'is_between', 'assign'}
PCTF_RANGES = [(1210, 1480), (2450, 2990)]   # 원본 game_get_upgrade_cost가 PCTF 비용을 쓰는 병종 범위. 원본 계열에 있으면 멈춘다
LINE_SLOT = 260                # trp_oso_store_1 260 = 원본 계열 승급 단계 수, 261~ = (아래 병종, 위 병종) 쌍
LINE_MAX = 8                   # 화면 줄 수
PM_UI = 310                    # 승급소 오버레이 슬롯 310~340
# A35 어두운 갈색 + 밝은 글씨. 2026-11-28 게임 내: 판 색은 지정값보다 밝게 보여(0x3A2816 → 중간 갈색) 더 어둡게 잡는다
POPUP = (140, 165, 720, 400)   # 확인 팝업(A121) 왼쪽 아래 x·y, 너비, 높이
POPUP_BTN, POPUP_OK_Y, POPUP_CANCEL_Y, POPUP_TEXT_Y = (460, 46), 262, 202, 430
TB_H = 36                      # 작은 버튼 높이
ROW_P = 42                     # 목록 줄 간격(줄 높이 34, oso_meshes.py)
ROW_DY = 15 - 34 // 2          # 글자 y에서 줄 아래쪽까지(글자를 줄 가운데에 맞춘 실측)
ROW_SEL = 0xFFF0C8             # 고른 줄(눌린 모양, 어두운 바탕)의 글자색
QTY_MAX = 9999                 # 한 번에 고를 수 있는 수량
MESHES = [('mesh_oso_popup', 'message_window'), ('mesh_oso_button', 'longer_button'), ('mesh_oso_button_down', 'longer_button_down'),
          *[(f'mesh_oso_row_{k}{d}', f'oso_row_{k}{d}') for k in ROW_WIDTHS for d in ('', '_down')]]   # 줄 버튼은 oso_meshes.py가 만드는 BRF(A122). 엔진 팝업 조각을 목록 끝에(A121)
FUNDS_CAP = 1000000000
AMOUNTS = [1000, 10000, 100000, 1000000]
QTYS = [1, 5, 10, 25, 50]
DONE_CHECK = ['call_script oso_validate 0', 'try_begin', 'eq reg0 0', 'call_script oso_build_check', 'end_try']      # P20(A96) 본부·시설 화면을 열 때도 완공 확인
CONFIRM_SLOTS = (90, 91)       # 확인 패널 확인·취소(모집·재정 공용)
OPEN_BUTTON = (860, 680)       # 모드 옵션 오른쪽 위(A34). 아래 줄은 'Pendor 기능'(200, 24)·'완료'(500, 24)·'Pendor Tweaks'(800, 24)
SH = 'p_snake_stronghold'
GM_QUEST = 'qst_order_grandmaster'
REBUILD_VAR = 'order_stronghold_upgrade_days'
EXCHANGE_FLAG = ('trp_quick_battle_6_player', 406, 12)   # 교환 화면 확장 표식(성 주둔군 선택지와 같은 값)
SLOT_ORDER, SLOT_RANK = 162, 72                           # trp_player 소속 기사, 세력 계급
ELSE = 'else_try_begin'
# 요새(p_snake_stronghold) 파티 슬롯: 개인 기사단 지부 공사를 시작할 때 쓴 쿠알리스 보석 수 + 1(최종 검수 OSX-C12).
# 0 = 적은 적 없음(옛 세이브의 진행 중 공사, 또는 공사 없음). 공사가 끝나거나 취소되면 0으로 되돌린다.
# 2026-12-04 build\fin1의 모든 단계 txt에서 파티 상수 슬롯 902가 쓰이지 않음을 확인했다(port_features.slot_usage_text).
# OMCS 군대 파티 슬롯 900·901(omcs_core.BORN_SLOT, omcs_growth.JOIN_SLOT) 다음 번호. 10단계 재배정이 고르지 않게 port_features.SLOT_RESERVED에도 넣었다. 외교 전령은 903~905(dpl_data.ORDER_SLOT. 2026-12-06~12-11 빌드는 900~902를 함께 썼다, 2차 최종 검수 X-C01)
CKO_GEM_SLOT = 902


def cko_refund(dst, gems):
    """지부 공사를 취소할 때 돌려줄 보석 수를 dst에: 시작 때 적어 둔 수(슬롯 - 1), 적어 둔 것이 없으면(0) 지금 설정값 gems."""
    return [f'party_get_slot {dst} {SH} {CKO_GEM_SLOT}', 'try_begin', f'gt {dst} 0', f'val_sub {dst} 1', ELSE, f'assign {dst} {gems}', 'end_try']


TF_CENTER, TF_LEFT, TF_OUTLINE = 16, 0, 65536
FEATURES = [('recruit', '모집소'), ('promote', '승급소'), ('garrison', '주둔군'), ('training', '훈련'), ('facility', '시설'),
            ('finance', '재정'), ('storage', '창고'), ('stable', '마구간'), ('supply', '보급창고'), ('patrol', '관리인 순찰대'), ('report', '보고서'),
            ('opatrol', '기사단 순찰대'), ('armory', '무기고'), ('eximp', '내보내기/가져오기'), ('orders', '기사단 관리'), ('presets', '기사단 순찰대 프리셋')]
TEXTS = [
    ('opt_hq', '기사단 본부'),
    ('opt_garrison', '주둔군 관리 ({reg1}/{reg2})'),
    ('rebuild', '{s4}^^요새 재건이 끝날 때까지 {reg1}일 남았습니다. 그동안은 주둔군 관리만 할 수 있습니다.'),
    ('hq_title', '기사단 본부'),
    ('hq_head', '{s1} 기사단장'),
    ('hq_funds', '기사단 자금 {reg1} 디나르'),
    ('hq_garrison', '주둔군 {reg1}/{reg2}명'),
    ('hq_troops', '기사: {s2} / 하사관: {s3}'),
    ('hq_convert', '변환 원본(승급소): 기사, 하사관 <- {s4}'),
    ('hq_build_none', '건설: 진행 중인 공사 없음'),
    ('hq_patrol', '관리인 순찰대: {reg1}/{reg2}개'),
    ('hq_ok', '시설 상태: 정상'),
    ('hq_suspended', '시설 상태: 유지비 부족으로 효과 정지'),
    ('hq_status', '기능 버튼을 누르면 해당 화면으로 갑니다.'),
    ('hq_soon', '{s0}: 준비 중인 기능입니다(다음 단계에서 열림).'),      # 이제 쓰지 않는다(모든 기능에 화면이 있음). 지우면 뒤 문구 번호가 밀려 그대로 둔다
    ('hq_back', '요새 메뉴로'), ('hq_cat', '분류: {s0}'),
    ('set_title', '기사단 요새 설정'),
    ('set_on', '기사단 요새 기능 사용'),
    ('set_note', '끄면 요새 메뉴의 기사단 본부와 주둔군 관리 선택지가 사라집니다. 시설 등급과 자금은 그대로 남습니다.'),
    ('set_done', '완료'),
    ('open', '기사단 요새'),
    # P2 모집소
    # P3 승급소
    ('pm_title', '승급소'),
    ('pm_renown', '가용 명성 {reg1}'), ('pm_gems', '쿠알리스 보석 {reg1}개'),
    ('pm_tab_conv', '변환'), ('pm_tab_line', '원본 계열 승급'), ('pm_party', '부대'), ('pm_garrison', '주둔군'),
    ('pm_where_party', '{s3} - 대상: 플레이어 부대 ({s4})'), ('pm_where_garrison', '{s3} - 대상: 요새 주둔군 ({s4})'),
    ('pm_conv_row', '{s1} -> {s2}: 건강 {reg1}명, 1명 명성 {reg2}, 보석 1개 = {reg3}명'),
    ('pm_mode_gem', '보석 우선'), ('pm_mode_renown', '명성만'),
    ('pm_conv_plan', '보석 {reg1}개 -> {reg2}명, 명성 {reg3} -> {reg4}명, 미실행 {reg5}명'),
    ('pm_conv_none', '건강한 변환 대상 병종이 없습니다.'),
    ('pm_line_row', '{s1} -> {s2}: 건강 {reg1}명, 1명 {reg2} 디나르'),
    ('pm_line_none', '원본 계열 승급 대상이 없습니다.'),
    ('pm_line_cant', '선택한 단계는 지금 승급할 수 없습니다(건강 인원 또는 기사단 자금 부족).'),
    ('pm_line_total', '합계 {reg1} 디나르, 이 단계 최대 {reg2}명'),
    ('pm_go', '실행'), ('pm_all', '가능한 모두'),
    ('pm_cf_conv', '{s1} {reg1}명을 {s2}(으)로 변환합니다.^보석 {reg2}개, 명성 {reg3} 사용, 미실행 {reg4}명'),
    ('pm_cf_line', '{s1} {reg1}명을 {s2}(으)로 승급합니다.^비용 {reg2} 디나르 (기사단 자금 {reg3} -> {reg4})'),
    ('pm_cf_all', '가능한 모든 원본 계열 승급: {reg1}명, 비용 {reg2} 디나르'),
    ('pm_cf_zero', '실행할 것이 없습니다.'),
    ('pm_done_conv', '{s1} {reg1}명으로 변환했습니다. (보석 {reg2}개, 명성 {reg3})'),
    ('pm_done_line', '{s1} {reg1}명으로 승급했습니다. (기사단 자금 -{reg2} 디나르)'),
    # P4 주둔군
    ('gs_title', '주둔군'),
    ('gs_free', '주간 임금: 무료 (추대 직후 구성 그대로). 바꾸면 다음 주부터 약 {reg1} 디나르'),
    ('gs_paid', '예상 주간 임금 {reg1} 디나르 (병종 주급 합 x 3/4 + 500, 플레이어 소지금에서)'),
    ('gs_f0', '전체'), ('gs_f1', '레벨 1~20'), ('gs_f2', '레벨 21~30'), ('gs_f3', '레벨 31 이상'),
    ('gs_head', '병종 / 인원(부상) / 레벨 / 1명 주급'),
    ('gs_row', '{s1}: {reg1}명 (부상 {reg2}), 레벨 {reg3}, 주급 {reg4}'),
    ('gs_none', '조건에 맞는 병종이 없습니다.'),
    ('gs_page', '{reg1}/{reg2}쪽'), ('gs_prev', '이전'), ('gs_next', '다음'),
    ('gs_sort', '정렬:'), ('gs_sort0', '레벨순'), ('gs_sort1', '인원순'), ('gs_sort2', '병과순'),
    ('gs_hint', '병종 줄을 누르면 해산할 병종으로 고릅니다.'), ('gs_sel', '해산: {s1} ({reg1}명)'), ('gs_all', '전부'), ('gs_dismiss', '해산'),
    ('gs_cf', '{s1} {reg1}명을 해산합니다 (부상병부터).^되돌릴 수 없고 돌려받는 돈도 없습니다.'),
    ('gs_dismissed', '주둔군 {s1} {reg1}명을 해산했습니다.'), ('gs_exchange', '교환 화면'),
    ('gs_moved', '주둔 한도 {reg1}명을 넘은 {reg2}명을 부대로 보냈습니다(레벨 낮은 병종부터).'),
    ('gs_over', '주둔 한도 초과 {reg1}명: 부대에 빈 자리가 없어 요새에 남겨 두었습니다.'),
    ('gs_sorted0', '주둔군을 레벨 높은 순으로 정렬했습니다.'), ('gs_sorted1', '주둔군을 인원 많은 순으로 정렬했습니다.'),
    ('gs_sorted2', '주둔군을 병과순(기병, 보병, 궁병)으로 정렬했습니다.'),
    ('rc_wage_note', '지금은 주둔군 임금이 무료지만 모집하면 매주 붙습니다.^(현재 기준 약 {reg1} 디나르 + 새 병력분)'),
    # P5 시설
    ('fc_title', '시설'),
    ('fc_row', '{s1}: {reg1}/{reg2}등급 ({s2})'),
    ('fc_building', '건설 중: {s1} {reg1}등급, 완공까지 {reg2}시간'),
    ('fc_idle', '진행 중인 공사 없음 (한 번에 하나만 건설)'),
    ('fc_upkeep', '현재 주간 시설 유지비 {reg1} 디나르'),
    ('fc_sel', '{s1} - {reg1}등급 {s2}'),
    ('fc_now', '현재: {s4}'), ('fc_next', '다음: {s4}'), ('fc_next_max', '다음: 최대 등급입니다.'),
    ('fc_cost', '다음 등급 비용 {reg1} 디나르, 기간 {reg2}일'), ('fc_upkeep_add', '주간 유지비 +{reg3} 디나르'),
    ('fc_req', '선행 조건: {s3} {reg1}등급 이상 ({s5})'), ('fc_req_ok', '충족'), ('fc_req_no', '미충족'),
    ('fc_why_max', '최대 등급이라 더 지을 수 없습니다.'), ('fc_why_busy', '공사가 진행 중이라 지금은 건설할 수 없습니다.'),
    ('fc_why_req', '선행 조건을 먼저 갖추십시오.'), ('fc_why_funds', '기사단 자금이 모자랍니다.'),
    ('fc_build', '건설'), ('fc_cancel', '공사 취소'),
    ('fc_cf_build', '{s1} {reg1}등급을 짓습니다.^비용 {reg2} 디나르(기사단 자금에서), 기간 {reg3}일'),
    ('fc_cf_cancel', '{s1} {reg1}등급 공사를 취소합니다.^{reg2} 디나르를 돌려받습니다.'),
    ('fc_started', '{s1} {reg1}등급 공사를 시작했습니다. ({reg2}일 뒤 완공)'),
    ('fc_done', '{s1} {reg1}등급 공사가 끝났습니다.'),
    ('fc_canceled', '공사를 취소하고 {reg1} 디나르를 돌려받았습니다.'),
    ('fx_barracks', '주둔 한도 {reg1}명'),
    ('fx_training', '매일 주둔군 훈련 경험치 {reg1}'),
    ('fx_school', '변환 명성 -{reg1}%, 보석당 기사 +{reg2}, 하사관 +{reg3}'),
    ('fx_storage', '창고 {reg1}쪽 (쪽마다 96칸)'),
    ('fx_stable', '말 상점 1단계 (값 {reg1} 이하의 말)'), ('fx_stable0', '말 상점 1단계 (값 제한 없음)'), ('fx_stable2', '말 상점 2단계 (값 제한 없음, {reg1}% 할인)'),
    ('fx_supply', '식량 상점 {reg1}단계 (2단계 {reg2}% 할인)'),
    ('fx_admin', '시설 유지비 -{reg1}%'),
    ('fx_infirmary', '매일 주둔군 부상자 {reg1}% 추가 회복'),
    ('fx_none', '효과 없음'),
    # P7 훈련·자동 승급·창고·상점
    ('tr_title', '훈련'),
    ('tr_level', '훈련장 {reg1}등급: 매일 대상 병종에 훈련 경험치 {reg2} (승급까지)'),
    ('tr_none', '훈련장이 없습니다 (시설에서 건설).'),
    ('tr_susp', '유지비 부족으로 훈련과 자동 승급이 멈춰 있습니다.'),
    ('tr_target', '훈련 대상'), ('tr_t0', '전체'), ('tr_t1', '보병'), ('tr_t2', '기병'), ('tr_t3', '궁병'),
    ('tr_minlv', '최소 레벨 (0 = 제한 없음)'), ('tr_fee', '오늘 훈련 대상 {reg1}명, 훈련비 {reg2} 디나르 (기사단 자금)'),
    ('tr_nofee', '훈련비 {reg1} 디나르가 모자라 오늘은 훈련하지 않았습니다.'),
    ('ap_locked', '자동 승급: 기사단 학교 3등급에서 열림 (현재 {reg1}등급)'),
    ('ap_head', '자동 승급 (매일 주둔군의 원본 계열 승급, 기사단 자금, 레벨 낮은 병종부터)'),
    ('ap_on', '켬 (누르면 끔)'), ('ap_off', '끔 (누르면 켬)'),
    ('ap_day', '하루 최대 인원'), ('ap_cap', '하루 비용 상한'), ('ap_maxlv', '승급 결과 최대 레벨 (0 = 제한 없음)'),
    ('ap_excl', '제외 병종: {s1}'), ('ap_excl_none', '없음'), ('ap_excl_next', '바꾸기'),
    ('ap_done', '자동 승급: 주둔군 {reg1}명, 비용 {reg2} 디나르'),
    ('sto_title', '창고'),
    ('sto_level', '창고 {reg1}등급: {reg2}쪽 사용 가능'),
    ('sto_none', '창고가 없습니다 (시설에서 건설).'),
    ('sto_row', '창고 {reg1}쪽: 빈칸 {reg2} / {reg3}'),
    ('sto_open', '{reg1}쪽 열기'),
    ('sto_note', '열기를 누르면 요새 메뉴로 돌아가 창고 화면이 열립니다. 유지비 부족 중에도 꺼낼 수 있습니다.'),
    # P17
    ('fx_armory', '무기와 방어구 상점 (값 {reg1} 이하)'), ('fx_armory0', '무기와 방어구 상점 (값 제한 없음)'),
    ('sto_stock', '재고'), ('stk_title', '창고 재고'), ('stk_row', '{s1}: {reg1}개 (팔 수 있는 것 {reg2}개, {reg3} 디나르)'), ('stk_put', '넣기'), ('stk_sell', '팔기'),
    ('stk_note', '넣기: 내 소지품의 같은 분류를 모두 창고로. 팔기: 아이템 값의 {reg1}%를 기사단 자금으로.'),
    ('stk_note2', '고유 장비, 값 없는 아이템, 쿠알리스 보석은 팔지 않습니다.'),
    ('stk_cf', '창고의 {s1} {reg1}개를 {reg2} 디나르에 팝니다.^되돌릴 수 없습니다.'), ('stk_sold', '창고의 {s1} {reg1}개를 팔아 기사단 자금 {reg2} 디나르를 얻었습니다.'),
    ('stk_moved', '소지품의 {s1} {reg1}개를 창고에 넣었습니다.'), ('stk_full', '창고에 빈칸이 없어 {reg1}개는 남았습니다.'),
    ('stk_cap', '기사단 자금이 상한(10억 디나르)을 넘게 되어 팔지 않았습니다.'),
    ('rp_29', '{reg1}일: 창고 물건 {reg2}개를 팔아 {reg3} 디나르'), ('rp_30', '{reg1}일: 기사단 순찰대 원정 종료, 병력 {reg2}명'),
    *[(f'stk_{i}', n) for i, n in enumerate(STOCK_NAMES)],
    ('op_m4', '원정'), ('op_xrow', '원정 목표: {s3} (남은 기간 {reg1}일)'), ('op_xdays', '원정 기간 (일)'),
    ('op_xnone', '원정을 보낼 적대 세력의 도시나 성이 없습니다.'), ('op_xended', '기사단 순찰대 {reg1}: 원정을 마치고 요새로 돌아옵니다.'), ('op_xwait', '기사단 순찰대 {reg1}: 원정이 끝나 순찰 임무로 바꿨습니다.'),
    # P16
    ('dlg_hq', '기사단 본부를 열어 주게.'), ('rp_28', '{reg1}일: 상점에서 기사단 자금 {reg3} 디나르 사용'),
    ('tr_npc', '훈련 담당자: {s1} (훈련 스킬 {reg1}, 경험치 +{reg2}%)'), ('tr_npc0', '훈련 담당자: 없음 (부대의 동료를 정하면 훈련 경험치가 늘어남)'),
    ('tr_npcx', '훈련 담당자: {s1} (부대에 없어 효과 없음)'),
    # P15
    ('op_stsafe', '{s3} 대피(강한 적)'), ('op_refuge', '기사단 순찰대 {reg1}: 강한 적을 피해 {s1}(으)로 대피합니다.'),
    ('pm_squire_row', '{s1} -> {s2}: 건강 {reg1}명, 1명 {reg2} 디나르'),
    ('pm_squire_none', '승급할 수 있는 하사관이 없습니다(건강 인원 또는 기사단 자금 부족).'),
    ('ar_head', '자동 보충 (매일 소속 기사단 하사관을 주둔군에 모집)'), ('ar_target', '목표 주둔군 인원'), ('ar_day', '하루 최대 인원'), ('ar_min', '남겨 둘 자금'),
    ('ar_state', '주둔군 {reg1}명, 목표 {reg2}명, 하루 {reg3}명, 남겨 둘 자금 {reg4} 디나르'),
    ('ar_wage', '지금은 주둔군 임금이 무료입니다. 보충하면 매주 임금이 붙습니다.'),
    ('ar_done', '자동 보충: 주둔군에 {s1} {reg1}명, 비용 {reg2} 디나르'),
    ('rp_26', '{reg1}일: 기사단 순찰대 {reg2}명이 강한 적을 피해 가까운 거점으로 대피'),
    ('rp_27', '{reg1}일: 주둔군에 {s1} {reg2}명 자동 보충, {reg3} 디나르'),
    *[(f'cat_{k}', v) for k, v, _ in CATS],
    # P8 순찰대
    ('pt_title', '관리인 순찰대'),
    ('pt_count', '관리인 순찰대 {reg1}/{reg2}개 (새 순찰대는 요새 관리인과 대화해 만듭니다)'),
    ('pt_none', '순찰 중인 관리인 순찰대가 없습니다.'),
    ('pt_row', '{s1}: 병력 {reg1}명, 포로 {reg2}명, {s2}'),
    ('pt_st_patrol', '{s3} 주변 순찰 중'), ('pt_st_back', '{s3}에 포로 인계하러 이동 중'), ('pt_st_return', '요새로 귀환 중 (도착하면 해산)'),
    ('pt_return', '귀환'), ('pt_disband', '해산'),
    ('pt_note', '귀환: 요새로 돌아와 해산합니다. / 해산: 바로 해산합니다.^어느 쪽이든 포로는 요새로 넘어가고, 병력은 사라집니다.'),
    ('pt_cf_disband', '{s1}: 해산합니다.^병력 {reg1}명은 사라지고 포로 {reg2}명은 요새로 넘어갑니다.'),
    ('pt_returned', '{s1}: 요새로 귀환합니다. 도착하면 해산합니다.'),
    ('pt_disbanded', '{s1}: 해산했습니다. 포로 {reg1}명을 요새로 넘겼습니다.'),
    # P10 수치 설정
    ('set_cfg', '수치 설정'),
    ('cfg_title', '기사단 요새 수치 설정'),
    ('cfg_page', '{s1} ({reg1}/{reg2}쪽)'),
    ('cfg_range', '현재 {reg4} (기본 {reg1}, {reg2}~{reg3})'),
    ('cfg_prev', '이전'), ('cfg_next', '다음'), ('cfg_def_page', '이 쪽 기본값'), ('cfg_def_all', '모두 기본값'),
    ('cfg_note', '바꾼 값은 바로 적용되고,^모든 세이브가 함께 쓰는 파일(osoconfig)에 저장됩니다.'),
    ('cfg_file', '{!}osoconfig'),
    ('cfg_pg0', '일반 (모집, 변환, 환불, 자동 승급)'),
    # P11 지휘부·기사단 순찰대
    ('fx_command', '기사단 순찰대 최대 {reg1}개'),
    ('cfg_pgop', '기사단 순찰대'),
    ('fn_op', '예상 주간 기사단 순찰대 운영비 {reg1} 디나르'),
    ('op_pname', '{s1} 순찰대 {reg1}'),
    ('op_title', '기사단 순찰대'),
    ('op_head', '지휘부 {reg1}등급: 기사단 순찰대 최대 {reg2}개 (주둔군에서 편성, 주간 운영비 = 병력 주급 x {reg3}%)'),
    ('op_row_empty', '순찰대 {reg1}: (빈 자리)'),
    ('op_row_locked', '순찰대 {reg1}: 지휘부 등급이 더 필요합니다'),
    ('op_row', '순찰대 {reg1}: {s2} ({s5}), 병력 {reg2}/{reg3}명 (건강 {reg4}), 포로 {reg5}명'),
    ('op_st1', '임무 중'), ('op_st2', '요새로 복귀 중(보충)'), ('op_st3', '요새로 복귀 중(해산)'), ('op_st6', '요새로 복귀 중(운영비 부족)'),
    ('op_sel', '지휘 본부로'),      # 쓰지 않던 레코드(순찰대 {reg1} 설정)를 군대 프리셋 관리 화면의 복귀 버튼 이름으로 다시 쓴다(수정 지시서 3 DSN-21d, 레코드 번호 유지)
    ('op_ret', '복귀 기준 (기본 인원의 %)'), ('op_radius', '순찰 반경'),
    ('op_mission', '임무'), ('op_m0', '순찰'), ('op_m1', '세력 추적'), ('op_m2', '영지 방어'), ('op_m3', '약탈군 추적'),
    ('op_anchor', '기준 거점: {s3}'), ('op_fac', '추적 세력: {s4}'), ('op_fac_none', '(고르지 않음)'), ('op_next', '바꾸기'),
    ('op_wage', '지금은 주둔군 임금이 무료입니다. 편성하면 매주 임금이 붙습니다 (약 {reg2} 디나르).'),
    ('op_form', '편성'), ('op_back', '복귀해 재편성'), ('op_disband', '해산'),
    ('op_note', '구성은 복귀 때(요새 옆이면 바로) 맞추고, 모자란 병종은 주둔군에서 계속 채웁니다.'),
    ('op_roster', '인원 선택'), ('op_base', '기본 인원 {reg1}명, {reg2}개 병종'), ('op_base_none', '기본 인원이 없습니다. 인원 선택을 누르십시오.'),
    ('op_entry', '{s1} {reg1}/{reg2}'), ('op_more', '외 {reg1}개 병종'), ('op_left', '요새 주둔군'),
    ('op_row_wait', '순찰대 {reg1}: 재편성 대기 (기본 {reg3}명, 현재 {reg4}명 가능, {reg5}명부터 출동)'),
    ('op_row_rest', '순찰대 {reg1}: 전멸 뒤 정비 중 (기본 {reg3}명, {reg4}시간 뒤 출동, 편성을 누르면 바로)'),
    ('op_row_small', '순찰대 {reg1}: 기본 인원 {reg3}명 (최소 {reg4}명이라야 출동)'),
    ('op_sheltered', '기사단 순찰대 {reg1}: 강한 적을 피해 요새로 들어왔습니다. 물러가면 다시 출동합니다.'),
    ('op_st7', '요새로 후퇴 중(강한 적)'),
    ('op_row_unpaid', '순찰대 {reg1}: 운영비 부족으로 대기 (기본 {reg3}명, 다음 정산에서 확인)'),
    ('op_row_base', '순찰대 {reg1}: 편성 전 (기본 {reg3}명)'),
    ('op_saved', '기사단 순찰대 {reg1}: 기본 인원을 {reg2}명으로 정했습니다.'),
    ('op_zero', '기본 인원이 0명이라 바꾸지 않았습니다. 없애려면 해산을 누르십시오.'),
    ('op_cut', '기본 인원은 20개 병종, 500명까지입니다. 넘은 몫은 뺐습니다.'),
    ('op_waiting', '기사단 순찰대 {reg1}: 채울 병력이 모자라 재편성을 기다립니다. 남은 병력은 주둔군에 있습니다.'),
    ('op_unpaidw', '기사단 순찰대 {reg1}: 운영비를 낼 수 있을 때까지 요새에서 기다립니다.'),
    ('op_cf_disband', '순찰대 {reg1}: 완전히 해산합니다.^병력과 포로는 요새로 돌아오고 기본 인원은 지워집니다.'),
    ('op_formed', '기사단 순찰대 {reg1}: {reg2}명으로 편성했습니다.'),
    ('op_form_fail', '편성할 수 없습니다 (요새 사용 불가, 유지비 정지, 운영비 대기, 이미 출동, 지휘부 등급, 최소 인원, 복귀 기준만큼의 주둔군 건강 병력을 확인하십시오).'),
    ('op_returning', '기사단 순찰대 {reg1}: 요새로 돌아옵니다.'),
    ('op_refilled', '기사단 순찰대 {reg1}: 포로 인계, {reg2}명으로 보충, 임무 재개'),
    ('op_disbanded', '기사단 순찰대 {reg1}: 해산했습니다. 병력과 포로는 요새로 돌아왔습니다.'),
    ('op_lost', '기사단 순찰대 {reg1}: 전멸했습니다. 기본 인원은 남습니다.'),
    ('op_paid', '주간 정산: 기사단 순찰대 운영비 {reg1} 디나르를 냈습니다.'),
    ('op_unpaid', '주간 정산: 기사단 순찰대 운영비 {reg1} 디나르가 모자라 순찰대가 요새로 돌아옵니다.'),
    # P9 보고서
    ('rp_title', '보고서'), ('rp_none', '기록이 없습니다.'), ('rp_page', '최근 {reg1}건 ({reg2}/{reg3}쪽)'),
    ('rp_1', '{reg1}일: {s1} {reg2}명 모집, {reg3} 디나르'), ('rp_2', '{reg1}일: 입금 {reg3} 디나르'), ('rp_3', '{reg1}일: 인출 {reg3} 디나르'),
    ('rp_4', '{reg1}일: {s1} {reg2}명으로 변환, 명성 {reg3}'), ('rp_5', '{reg1}일: {s1} {reg3}명 변환에 보석 {reg2}개 사용'),
    ('rp_6', '{reg1}일: {s1} {reg2}명으로 승급, {reg3} 디나르'), ('rp_7', '{reg1}일: 주둔 한도 초과로 {s1} {reg2}명 부대로 이동'),
    ('rp_8', '{reg1}일: {s1} {reg2}등급 공사 시작, {reg3} 디나르'), ('rp_9', '{reg1}일: {s1} {reg2}등급 완공'),
    ('rp_10', '{reg1}일: {s1} {reg2}등급 공사 취소, {reg3} 디나르 환불'), ('rp_11', '{reg1}일: 시설 유지비 {reg3} 디나르 정산'),
    ('rp_12', '{reg1}일: 유지비 {reg3} 디나르 부족, 시설 효과 정지'), ('rp_13', '{reg1}일: {s1} {reg2}명으로 자동 승급, {reg3} 디나르'),
    ('rp_14', '{reg1}일: 관리인 순찰대 귀환 명령, 병력 {reg2}명'), ('rp_15', '{reg1}일: 관리인 순찰대 해산, 병력 {reg2}명, 포로 {reg3}명 인계'),
    ('rp_16', '{reg1}일: 기사단 순찰대 {reg2}명 편성'), ('rp_17', '{reg1}일: 기사단 순찰대 자동 복귀, 건강 {reg2}명, 포로 {reg3}명'),
    ('rp_18', '{reg1}일: 기사단 순찰대 해산'), ('rp_19', '{reg1}일: 기사단 순찰대 전멸'), ('rp_20', '{reg1}일: 기사단 순찰대 운영비 {reg3} 디나르'),
    ('rp_21', '{reg1}일: 기사단 순찰대 운영비 {reg3} 디나르 부족'), ('rp_22', '{reg1}일: 기사단 순찰대 기본 인원 {reg2}명으로 변경'),
    ('rp_25', '{reg1}일: 기사단 순찰대 {reg2}명이 강한 적을 피해 요새로 대피'),
    ('rp_24', '{reg1}일: 주둔군 {s1} {reg2}명 해산'),
    ('rp_23', '{reg1}일: 기사단 순찰대 재편성 대기'),
    ('shop_need', '{s0}: 1등급 이상이어야 열립니다 (시설에서 건설).'),
    ('shop_closed', '{s0}: 유지비 부족으로 닫혀 있습니다.'),
    ('shop_no_uis', '{s0}: 이 빌드에는 전체 아이템 상점이 없습니다.'),
    ('hq_build', '건설: {s1} {reg1}등급, 완공까지 {reg2}시간'),
    ('rc_title', '모집소'),
    ('rc_knight', '기사'), ('rc_sergeant', '하사관'), ('rc_party', '부대로'), ('rc_garrison', '주둔군으로'),
    ('rc_troop', '병종: {s1} (레벨 {reg1})'),
    ('rc_wage', '주급 {reg1} 디나르, 1명 모집가 {reg2} 디나르 (주급 x {reg3})'),
    ('rc_path', '변환 경로: {s2} -> {s1} (승급소)'),
    ('rc_to_party', '배치: 부대 (빈 자리 {reg1}명)'),
    ('rc_to_garrison', '배치: 요새 주둔군 (빈 자리 {reg1}명)'),
    ('rc_max_funds', '모집 가능 최대 {reg1}명 (제한: 기사단 자금)'),
    ('rc_max_party', '모집 가능 최대 {reg1}명 (제한: 부대 빈 자리)'),
    ('rc_max_garrison', '모집 가능 최대 {reg1}명 (제한: 주둔 한도)'),
    ('rc_qty', '수량'),
    ('rc_total', '합계 {reg1} 디나르, 늘어나는 주급 {reg2} 디나르'),
    ('rc_max', '최대'),
    ('rc_go', '모집'),
    ('rc_none', '지금은 모집할 수 없습니다.'),
    ('rc_confirm', '{s1} {reg1}명을 {s2}에 모집합니다.^기사단 자금 {reg2} -> {reg3} 디나르'),
    ('rc_party_name', '부대'), ('rc_garrison_name', '요새 주둔군'),
    ('rc_done', '{s1} {reg1}명을 모집했습니다. (기사단 자금 -{reg2} 디나르)'),
    ('rc_fail', '모집하지 못했습니다(자금 또는 자리가 바뀜). 다시 확인하십시오.'),
    ('to_hq', '본부로'),
    ('ok', '확인'), ('cancel', '취소'),
    # P2 재정
    ('fn_title', '재정'),
    ('fn_gold', '소지금 {reg1} 디나르'),
    ('fn_week', '이번 주: 입금 {reg1}, 인출 {reg2}, 지출 {reg3} 디나르'),
    ('fn_last', '지난주: 입금 {reg1}, 인출 {reg2}, 지출 {reg3} 디나르'),
    ('fn_upkeep', '예상 주간 시설 유지비 {reg1} 디나르 (7일마다 정산, 다음 정산까지 {reg2}일)'),
    ('fn_ok', '시설 상태: 정상'),
    ('fn_susp', '시설 상태: 유지비 부족으로 효과 정지 (다음 정산에서 내면 해제)'),
    # P6 정산
    ('st_paid', '주간 정산: 시설 유지비 {reg1} 디나르를 기사단 자금에서 냈습니다.'),
    ('st_resume', '시설 효과가 다시 켜졌습니다.'),
    ('st_short', '주간 정산: 기사단 자금({reg2})이 유지비 {reg1} 디나르에 모자라 다음 정산까지 시설 효과가 멈춥니다.'),
    ('fc_susp', '유지비 부족: 시설 효과 정지 중'),
    ('gs_moved_susp', '시설 효과 정지 중이라 주둔군을 {reg1}명보다 늘릴 수 없어 {reg2}명을 부대로 보냈습니다.'),
    ('fn_in', '입금'), ('fn_out', '인출'), ('fn_all', '전액'),
    ('fn_cf_in', '기사단 자금에 {reg1} 디나르를 입금합니다.^소지금 {reg2} -> {reg3} 디나르'),
    ('fn_cf_out', '기사단 자금에서 {reg1} 디나르를 인출합니다.^기사단 자금 {reg2} -> {reg3} 디나르'),
    ('fn_cf_zero', '옮길 금액이 없습니다.'),
    ('fn_done_in', '기사단 자금에 {reg1} 디나르를 입금했습니다.'),
    ('fn_done_out', '기사단 자금에서 {reg1} 디나르를 인출했습니다.'),
] + [(f'f_{k}', v) for k, v in FEATURES if k not in ('eximp', 'orders', 'presets')] + [(f'fn_{f}', FAC_NAMES[f]) for f in FACILITIES if f != 'cko'] + \
    [(f'grade_{i}', g) for i, g in enumerate(GRADE_NAMES)] + [(f'amt_{a}', f'{a:,}') for a in AMOUNTS] + [(f'qty_{q}', str(q)) for q in QTYS]

# P19·P20에서 더한 문구. 문구 번호가 밀리지 않게 목록 맨 끝(설정 문구 뒤)에 둔다
TEXTS_END = [('op_susp', '유지비 부족: 새로 편성하거나 자동 출동하지 않습니다'), ('ap_cap_now', '현재 {reg1} 디나르'),
             ('cfg_cf_page', '이 쪽의 값을 기본값으로 되돌립니다.^모든 세이브가 함께 쓰는 파일에 저장됩니다.'),
             ('cfg_cf_all', '{reg1}쪽 모든 값을 기본값으로 되돌립니다.^모든 세이브가 함께 쓰는 파일에 저장됩니다.'),
             ('stk_none', '소지품에 창고로 옮길 물건이 없습니다. (분류: {s1})'),
             ('op_held', '기사단 순찰대 {reg1}: 효과 정지나 재건, 지휘부 등급 때문에 재편성을 기다립니다. 병력은 주둔군에 있습니다.'),
             ('set_note2', '나가 있는 기사단 순찰대는 그대로 남고, 다시 켤 때까지 복귀와 보충, 정산을 하지 않습니다.'),
             ('num', '{reg19}'),
             # P24
             ('cat_war', '군사 지휘'), ('no_omcs', '이 빌드에는 군사 지휘 본부가 없습니다.'),
             ('fx_warhq', '지휘관 모집: {s5}까지'), *[(f'rank_{i}', r) for i, r in enumerate(CMD_RANKS)], ('fx_quarters', '급여 -{reg1}%, 충성도 +{reg2}, 경험 +{reg3}%'),
             ('rp_31', '{reg1}일: {s1} 모집, {reg3} 디나르'), ('rp_32', '{reg1}일: {s1} 군대 해산, {reg2}명'), ('rp_33', '{reg1}일: {s1} 명령 변경'),
             ('rp_34', '{reg1}일: 지휘관과 군대 유지비 {reg3} 디나르 정산'), ('rp_35', '{reg1}일: {s1} 계급 변경, {reg3} 디나르'),
             ('rp_36', '{reg1}일: {s1} 영주 신분 변경'), ('rp_37', '{reg1}일: {s1} 충성도 {reg2}'),
             ('rp_38', '{reg1}일: {s1} 퇴역'), ('rp_39', '{reg1}일: 군사 예산 배정 {reg3} 디나르'), ('rp_40', '{reg1}일: 군사 예산 회수 {reg3} 디나르'),
             ('rp_41', '{reg1}일: {s1} 군대 편성 {reg2}명, {reg3} 디나르'), ('rp_42', '{reg1}일: {s1} 군대 보충 {reg2}명, {reg3} 디나르'),
             ('rp_43', '{reg1}일: {s1} 군대 유지비 부족, {reg3} 디나르'), ('rp_44', '{reg1}일: {s1} 포로에서 풀려남')]      # P25
TEXT_OF = dict(TEXTS + TEXTS_END)
# 2차 최종 검수에서 더한 문구. 16단계 문구 목록의 맨 끝에 붙는다(oso_patch). 새 문구는 이 목록 끝에만 더한다
TEXTS_F2 = [('set_cheat', '치트 사용'),
            ('ei_pv_bld_cko', '시설: {reg1}개의 등급이 오릅니다(개인 기사단 지부는 건설 조건 미달로 그대로).'),
            ('ei_m_in_cko', '파일 {reg1}에서 가져왔습니다(지부는 건설 조건 미달로 그대로).'),
            ('fc_cf_build_now', '{s1} {reg1}등급을 짓습니다.^비용 {reg2} 디나르(기사단 자금에서), 바로 완공(치트)'),
            ('pm_conv_row_free', '{s1} -> {s2}: 건강 {reg1}명, 비용 없음 (비용 무료 치트)'),
            ('rc_done_free', '{s1} {reg1}명을 모집했습니다.'), ('pm_done_line_free', '{s1} {reg1}명으로 승급했습니다.'),
            ('od_ck_ordered_free', '{s1} 장비를 주문했습니다. {reg1}일 뒤 바뀝니다.'),
            ('fn_cap', '기사단 자금이 상한(10억 디나르)이라 더할 수 없습니다.'),
            ('od_prev5', '이전 5'), ('od_next5', '다음 5'), ('cfg_ck_hint', '강화 단계마다 더합니다. n/10은 10당 1입니다.'),
            ('cks_eq_note2', '요구치에 못 미치는 장비는 놓이지 않습니다.'), ('cks_sw_block', '적용하거나 되돌린 뒤 바꾸십시오.'),
            ('cks_cf2', '비용 {reg2} 디나르 (기사단 자금 {reg3} -> {reg4})'), ('cks_cf_short2', '비용 {reg2} 디나르 (기사단 자금 {reg3} 디나르, {reg4} 디나르 부족)')]
TEXT_OF.update(dict(TEXTS_F2))


def paid_msg(cost, q, col):
    """낸 돈을 괄호로 적는 알림: 비용(cost)이 0이면 돈 이야기가 없는 문구(<q>_free)로 낸다."""
    return ['try_begin', f'eq {cost} 0', f'display_message qstr_{q}_free {col}', ELSE, f'display_message qstr_{q} {col}', 'end_try']


def load_json(path):
    if path and os.path.exists(path):
        with open(path, encoding='utf-8') as f:
            return json.load(f)
    return None


def check_config(cfg):
    fac = cfg['facilities']
    if sorted(fac) != sorted(FACILITIES):
        raise PortError(f'oso.json 시설 목록이 생성기와 다르다: {sorted(fac)}')
    b = fac['barracks']
    lim = [b['limit'].get(str(lv)) for lv in range(1, b['max'] + 1)]
    if None in lim or any(x <= 0 for x in lim) or lim != sorted(lim):
        raise PortError(f'oso.json 병영 한도가 등급 1~{b["max"]}에 맞지 않거나 줄어든다: {lim}')
    # P19(R7) 슬롯 구간: 기록 101 + 5 x log_size는 LINE_SLOT(260) 앞까지, 관리인 순찰대 목록 300~302 다음은 해산 대상 303
    for k, hi in (('log_size', 31), ('patrol_max', 3)):
        if not 1 <= cfg[k] <= hi:      # log_size 0은 기록 번호를 0으로 나눈다
            raise PortError(f'oso.json {k} = {cfg[k]}: 1~{hi}여야 한다(넘으면 슬롯이 겹친다)')
    return lim


def make_params(cfg):
    """P10: 설정할 수치 목록 [(키, 기본값, 최소, 최대, 이름, 쪽)]와 숫자 자리에 변수 이름(oso_c_<키>)을 넣은 설정 사본.
    구조 값(시작·최대 등급, 기록 수, 관리인 순찰대 한도, 버전)은 숫자 그대로."""
    import copy
    rc = copy.deepcopy(cfg); P = []

    def put(obj, k, key, lo, hi, label, page):
        P.append((key, obj[k], lo, hi, label, page)); obj[k] = f'oso_c_{key}'
    put(rc['recruit'], 'wage_mul_knight', 'rc_knight', 1, 1000, '기사 모집가 (주급 x 배수)', 0)
    put(rc['recruit'], 'wage_mul_sergeant', 'rc_sergeant', 1, 1000, '하사관 모집가 (주급 x 배수)', 0)
    cv = rc['convert']
    put(cv, 'gem_knight', 'gem_knight', 1, 100, '보석 1개 = 기사 n명', 0)
    put(cv, 'gem_sergeant', 'gem_sergeant', 1, 100, '보석 1개 = 하사관 n명', 0)
    put(cv, 'school_gem_knight', 'school_gem_knight', 0, 50, '학교 등급당 보석 1개 기사 +n명', 0)
    put(cv, 'school_gem_sergeant', 'school_gem_sergeant', 0, 50, '학교 등급당 보석 1개 하사관 +n명', 0)
    put(cv, 'school_renown_pct', 'school_renown', 0, 33, '학교 등급당 변환 명성 할인 (%)', 0)
    put(rc, 'cancel_refund_pct', 'refund', 0, 100, '건설 취소 환불 (%)', 0)
    ap = rc['auto_promote']
    put(ap, 'default_on', 'ap_on', 0, 1, '자동 승급 기본값 (0 끔, 1 켬)', 0)
    put(ap, 'per_day', 'ap_day', 0, 1000, '자동 승급 기본 하루 최대 인원', 0)
    put(ap, 'cost_cap', 'ap_cap', 0, 1000000, '자동 승급 기본 하루 비용 상한', 0)
    ar = rc['auto_recruit']               # P15(A78)
    put(ar, 'target', 'ar_target', 1, 10000, '자동 보충 기본 목표 주둔군 인원', 0)
    put(ar, 'per_day', 'ar_day', 0, 1000, '자동 보충 기본 하루 최대 인원', 0)
    put(ar, 'min_funds', 'ar_min', 0, 10000000, '자동 보충 기본 남겨 둘 자금', 0)
    for pg, f in enumerate(FACILITIES, 1):
        d = rc['facilities'][f]
        for lv in range(d['start'] + 1, d['max'] + 1):
            put(d['cost'], str(lv), f'{f}_cost{lv}', 0, 10000000, f'{lv}등급 건설비 (디나르)', pg)
        for lv in range(d['start'] + 1, d['max'] + 1):
            put(d['days'], str(lv), f'{f}_days{lv}', 1, 365, f'{lv}등급 건설 기간 (일)', pg)
        put(d, 'upkeep_per_level', f'{f}_upkeep', 0, 100000, '등급당 주간 유지비 (디나르)', pg)
        for rf in list(d.get('requires', {})):
            put(d['requires'], rf, f'{f}_req', 0, rc['facilities'][rf]['max'], f'선행 조건: {FAC_NAMES[rf]} n등급 이상', pg)
        if 'limit' in d:
            for lv in range(1, d['max'] + 1):
                put(d['limit'], str(lv), f'{f}_limit{lv}', 1, 10000, f'{lv}등급 주둔 한도 (명)', pg)
        if 'pages' in d:
            for lv in range(1, d['max'] + 1):
                put(d['pages'], str(lv), f'{f}_pages{lv}', 1, len(STORES), f'{lv}등급 창고 쪽 수', pg)
        for k, key, lo, hi, label in (('xp_per_level', 'xp', 0, 100000, '등급당 매일 훈련 경험치'),
                                      ('patrols_per_level', 'per', 1, OP_MAX, ''),      # OSO_23부터 쓰지 않음(변수 번호만 유지, 화면에 없음). 등급별 수는 command_n1~3
                                      ('discount_pct_l2', 'disc', 0, 90, '2등급 구매 할인 (%)'),
                                      ('upkeep_cut_pct', 'cut', 0, 33, '등급당 시설 유지비 할인 (%)'),
                                      ('heal_pct_per_level', 'heal', 0, 33, '등급당 매일 추가 회복 (%)'),
                                      ('fee_per_100', 'fee', 0, 10000, '훈련비: 대상 100명당 하루'),
                                      ('cap_l1', 'cap1', 0, 1000000, '1등급 값 상한 (0 = 제한 없음)'),
                                      ('cap_l2', 'cap2', 0, 1000000, '2등급 값 상한 (0 = 제한 없음)'),
                                      ('sell_pct', 'sell', 0, 100, '재고 판매가 (아이템 값의 %)'),
                                      ('horse_cap_l1', 'cap', 0, 1000000, '1등급 말 값 상한 (0 = 제한 없음)'),
                                      ('wage_pct', 'wage', 0, 33, '등급당 지휘관 급여 할인 (%)'),
                                      ('loyalty', 'loyal', 0, 20, '등급당 주간 충성도 증가'),
                                      ('xp_pct', 'xpp', 0, 100, '등급당 지휘관 경험 증가 (%)'),
                                      ('npc_pct', 'npc', 0, 100, '담당자 훈련 스킬 1당 경험치 +%')):
            if k in d:
                put(d, k, f'{f}_{key}', lo, hi, label, pg if label else -1)
    od = rc['orders']; pg = FACILITIES.index('cko') + 1      # OSO_19: 개인 기사단 지부 쪽에 함께
    for k, key, lo, hi, label in (('cko_honor', 'cko_honor', -100, 1000, '지부 건설 조건: 명예 n 이상'),
                                  ('cko_gems', 'cko_gems', 0, 100, '지부 건설 조건: 쿠알리스 보석 n개'),
                                  ('noble_price', 'nb_price', 0, 1000000, '귀족 신병 1명 모집가 (디나르)'),
                                  ('noble_week_per_level', 'nb_week', 0, 1000, '귀족 신병: 등급당 주간 증가'),
                                  ('noble_cap_per_level', 'nb_cap', 0, 10000, '귀족 신병: 등급당 최대 인원')):
        put(od, k, key, lo, hi, label, pg)
    op = rc['order_patrol']; pg = len(FACILITIES) + 1
    for k, key, lo, hi, label in (('upkeep_pct', 'op_upkeep', 0, 500, '주간 운영비 (병력 주급 합의 %)'),
                                  ('size', 'op_size', 1, 500, ''), ('knight_pct', 'op_kpct', 0, 100, ''),   # P12부터 쓰지 않음(변수 번호만 유지, 화면에 없음)
                                  ('return_pct', 'op_ret', 0, 100, '기본 복귀 기준 (기본 인원의 %)'), ('radius', 'op_radius', 1, 50, '기본 순찰 반경'),
                                  ('defend_dist', 'op_defend', 1, 30, '영지 방어: 영지와 적 부대 거리 기준'),
                                  ('prisoner_return', 'op_pris', 1, 500, '포로가 이만큼 모이면 복귀'),
                                  ('rest_days', 'op_rest', 0, 60, '전멸 뒤 정비 기간 (일, 잇따르면 2배, 4배)'),
                                  ('avoid_pct', 'op_avoid', 0, 1000, '피할 적 전투력 (우리의 %, 0 = 끔)'),
                                  ('min_size', 'op_min', 1, 500, '편성 최소 인원'),
                                  ('threat_dist', 'op_threat', 1, 30, '강한 적을 피하기 시작하는 거리'),
                                  ('cavalry_pct', 'op_cav', 10, 1000, '전투력: 기병 가중치 (%)'),
                                  ('archer_pct', 'op_arc', 10, 1000, '전투력: 궁병 가중치 (%)'),
                                  ('expedition_days', 'op_xdays', 1, 60, '기본 원정 기간 (일)')):
        put(op, k, key, lo, hi, label, pg if label else -1)
    # OSO_23(A132·A134): 변수 배치 끝에 붙는다(oso_patch late23). 지휘부 쪽에 등급별 순찰대 수, 순찰대 쪽에 프리셋 원본 계열 모집가
    cm = rc['facilities']['command']; pgc = FACILITIES.index('command') + 1
    for lv in range(1, cm['max'] + 1):
        put(cm['patrols'], str(lv), f'command_n{lv}', 0, OP_MAX, f'{lv}등급 기사단 순찰대 수', pgc)
    put(op, 'recruit_mul', 'ps_mul', 1, 1000, '프리셋: 원본 계열 병종 모집가 (주급 x 배수)', pg)
    import oso_ckstat as CKS      # OSO_24: 개인 기사단 강화(B 단계별 추가 수치 4쪽, A 비용은 지부 쪽). 변수 배치 끝(oso_patch late25)
    CKS.params(rc, put)
    put(rc['eximp'], 'repeat', 'ei_repeat', 0, 1, '', -1)      # A151 가져오기 횟수(설정 화면 체크박스, 수치 설정 쪽에는 없음). 변수 배치 끝(oso_patch late26)
    for key, dv, lo, hi, label, pg in P:
        if not (isinstance(dv, int) and lo <= dv <= hi):
            raise PortError(f'oso.json {key} = {dv}: 허용 범위 {lo}~{hi} 밖')
    return P, rc


ROW_X = {'s': 60, 'l': 50, 'c': 50}      # 줄 왼쪽 끝. 글자는 가운데. 'c' = 순찰대 칸(OSO_23, x는 칸마다)
ROW_CX = {k: ROW_X[k] + w // 2 for k, w in ROW_WIDTHS.items()}
