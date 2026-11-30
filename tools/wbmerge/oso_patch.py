"""기사단 요새 통합 운영(OSO) 생성기(빌드 16단계, docs/oso/OSO_01_SYSTEM_ARCHITECTURE.md). 15단계(보석 주머니) 뒤 모듈의 txt에 붙인다.

16단계인 이유: 새 전역 변수를 붙이므로 14단계 FIX-4 표식(pf_var_layout_v2, 변수 목록 끝)보다 뒤여야 하고,
15단계 보석 주머니의 변수 배치(qualis_layout.json base 1900) 뒤에 둔다(docs/qualis-stack-design.md 8절과 같은 이유).

사용: py -I -X utf8 oso_patch.py <입력 모듈> <출력 폴더> [--config <oso.json>] [--layout <oso_layout.json>] [--update-layout] [--log <로그 json>]

P1(기반) 범위:
- 사용 조건 검사 oso_validate <모드>: reg0 = 0(사용 가능) 또는 사유(1 꺼짐, 2 기사단장 아님, 3 일반 기사단 아님(CKO 포함),
  4 요새 세력 불일치, 5 기사단장 계급 아님, 6 재건 중). 사유 0·6이면 reg1 기사, reg2 하사관, reg3 세력.
  모드 1이면 reg4·reg5 = 원본 get_knighthood_order_info의 reg21·reg22(변환 원본 병종). reg21~23은 되돌린다(s6~s8은 원본 스크립트가 바꿈).
- 요새 메뉴(menu_stronghold): '떠나기'(mno_town_leave) 앞에 선택지 2개.
  '기사단 본부'(사유 0) → prsnt_oso_hq, '주둔군 관리 (현재/한도)'(사유 0·6) → 엔진 교환 화면(성 주둔군과 같은 확장 표식).
  머리 끝: 재건 중이면 설명 문구 끝에 남은 일수.
- 화면: prsnt_oso_hq(요약 + 대분류 5개와 기능 버튼 13개 + 요새 메뉴로), prsnt_oso_settings(켜기 체크박스, 모드 옵션에서 진입).
  모드 옵션 화면(prsnt_mod_options)에 '기사단 요새' 버튼.
- 초기화 oso_init(game_start·wse_savegame_loaded 끝): oso_version < 1이면 기본값(병영 1, 나머지 0, 자금 0, 정지 0, oso_last_day = 오늘).
  oso_off는 건드리지 않는다(0 = 켬. 기존 세이브의 새 변수는 0이라 켜진 상태로 시작, A14).
- 보관 병종 trp_oso_store_1~3(병종 목록 끝, trp_temp_troop을 본뜸): 슬롯 = 화면·기록·캐시, 인벤토리 = 창고 쪽(P5).
- 새 변수는 배치 고정 파일(oso_layout.json)의 base 뒤(세이브 호환). 이미 적용된 입력은 거부, 게임 Modules 아래로는 출력하지 않는다.

P2~P5는 docs/oso/OSO_02~OSO_05. P6(주간 정산, OSO_06 2부): 매일 처리가 게임 날짜 7의 배수마다 oso_settle(A38) — 유지비(행정청 할인 포함,
A40)를 내면 정지 해제, 못 내면 차감 없이 oso_suspended = 1(A13·A41), 장부 넘김. 정지 중에는 훈련장·의무실·학교 효과 0, 쓰는 주둔 한도는
1등급(oso_garrison_limit). 한도 초과 반환은 실제 등급 한도(oso_barracks_limit) 기준이고, 정지 중에는 교환 화면을 연 때 인원까지만 허용(A39).
P7(OSO_07·OSO_08): 하루 훈련 oso_train(대상 아닌 병종을 p_temp_party로 뺐다가 되돌림, A42), 자동 승급 oso_auto_promote(학교 3등급, 낮은 레벨부터,
하루 한 단계, A45), 창고 화면(메뉴 머리가 change_screen_loot), 마구간·보급창고 oso_open_shop(UIS 진입 인자: 분류 고정·할인, A43).
입력의 UIS가 진입 인자 이전 버전이면 멈춘다(12단계부터 다시 빌드).
"""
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
VERSION = 3                    # 2 = P7 자동 승급 기본값, 3 = P15 자동 보충 기본값(oso_init 분기)
FACILITIES = ['barracks', 'training', 'school', 'storage', 'stable', 'supply', 'admin', 'infirmary', 'command', 'armory',
              'warhq', 'quarters']   # 의무실 A33, 지휘부 A53(P11), 무기고 A86(P17), 군사 본부·지휘관 숙소 A116(P24)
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
NEW_PRSNT = [HQ, SETTINGS, RECRUIT, FINANCE, PROMOTE, GARRISON, FACILITY, TRAINING, STORAGE, PATROL, CONFIG, OPATROL, REPORT, STOCK]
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
               'oso_op_lose', 'oso_fin_plan', 'oso_pm_plan', 'oso_open_omcs']                                                                                  # P19
EXTRACTED = {'oso_troop_wage', 'oso_convert_cost', 'oso_upgrade_cost', 'oso_lines'}   # 빌드 때 원본·자료에서 만드는 스크립트
OPENS = {'recruit': RECRUIT, 'finance': FINANCE, 'promote': PROMOTE, 'garrison': GARRISON, 'facility': FACILITY,
         'training': TRAINING, 'storage': STORAGE, 'patrol': PATROL, 'opatrol': OPATROL, 'report': REPORT}      # 본부 기능 버튼 중 화면이 있는 것(나머지는 '준비 중')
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
             'army_new': 41, 'army_fill': 42, 'army_unpaid': 43, 'cmd_escape': 44}   # P24: OMCS(17단계)가 쓰는 종류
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
OP_PT, OP_MAX, OP_BASE, OP_W = 'pt_oso_patrol', 3, 500, 20
F_PARTY, F_SIZE, F_KPCT, F_MISSION, F_ANCHOR, F_RADIUS, F_FAC, F_RET, F_STATE, F_TARGET = range(10)
# P14(A71~A73): 정비 끝 시각, 편성 시각, 연속 전멸 수. 강한 적이 이 거리 안에 오면 후퇴
F_REST, F_FORMED, F_STREAK = 10, 11, 12
F_SAFE = 13                        # P15(A75): 복귀 중 강한 적을 피해 들어갈 도시·성(0 = 없음)
OP_STREAK_HOURS, OP_STREAK_MAX = 168, 3
BESIEGED_SLOT = 54                 # 거점을 포위한 파티(없으면 -1, 원본 단순 트리거 27과 같은 비교)
OP_GROUP_DIST = 3                  # A74: 이 거리 안의 같은 편 적 부대를 한 무리로 합산
# 상태: 없음, 임무 중, 복귀해 보충, 복귀해 해산, (파티 없음) 재편성 대기, (파티 없음) 운영비 대기, 복귀해 운영비 대기
ST_NONE, ST_ACTIVE, ST_REFILL, ST_DISBAND, ST_WAIT, ST_UNPAID, ST_RECALL, ST_RETREAT = range(8)      # 7 = 강한 적을 피해 요새로(P14)
# P12(A61~A66): 기본 인원 = 슬롯 700 + 50 x 번호에 병종 수, 그 뒤 (병종, 인원) 쌍. 인원 선택은 엔진 교환 화면에 사본만 넣는다:
# 왼쪽 = 주둔군 건강 병력, 오른쪽 = 기본 인원. set_main_party로 주 부대를 잠시 오른쪽 정적 파티로 바꾼다(2026-11-29 실측)
RS_BASE, RS_W, RS_MAX, RS_TOTAL = 700, 50, 20, 500
RS_REQ, RS_OPEN = 283, 284         # 열기 요청, 열려 있음(번호 + 1)
RS_RIGHT, RS_LEFT = 'p_temp_casualties_2', 'p_temp_casualties_3'
# P13 주둔군 해산(A67): 화면 줄의 병종 870~879, 고른 병종 880, 단위 881(0 = 1명, -1 = 전부)
GS_ROW_TROOP, GS_SEL, GS_UNIT = 870, 880, 881
# P15 본부 대분류(A79): 고른 분류 슬롯, 분류 버튼 오버레이 22~26. 기능이 하나뿐인 분류는 바로 연다
HQ_CAT_SLOT, HQ_CAT_UI = 466, 22
# P16: 관리인 대화 → 본부(A82). 대화 줄은 목록 끝, 요새 메뉴 머리가 요청을 보고 연다. 훈련 담당자(A85)는 동료(병종 슬롯 2 = 5)
HQ_REQ = 285
# P19(R19) 닫은 뒤 돌아갈 화면: 1 주둔군(교환 화면), 2 창고(창고 쪽), 3 본부(상점). 여는 차례에 적고 다음 메뉴 머리가 쓰고 지운다
RET_SLOT, RET_GARRISON, RET_STORAGE, RET_HQ = 286, 1, 2, 3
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
CATS = [('force', '병력', ('recruit', 'promote', 'garrison', 'training')), ('build', '시설', ('facility',)), ('money', '재정', ('finance', 'report')),
        ('supplies', '군수', ('storage', 'stable', 'supply', 'armory')), ('scout', '순찰', ('patrol', 'opatrol'))]
WAR_UI = HQ_CAT_UI + len(CATS)     # P24 여섯째 대분류 '군사 지휘'(슬롯 27): oso_open_omcs를 부른다. 17단계가 이 스크립트를 바꾼다
REP_UI, REP_PAGE, REP_ROWS = 860, 467, 15     # P9 보고서: 오버레이 860~862, 쪽 번호
OP_UI, OP_SEL_SLOT = 560, 468      # 화면 오버레이 560~580, 고른 순찰대 번호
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
             'warhq': '군사 본부', 'quarters': '지휘관 숙소'}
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
TB_H = 34                      # 작은 버튼 높이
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
OPEN_BUTTON = (860, 680)       # 모드 옵션 오른쪽 위(A34). 아래 줄은 'pandol 기능'(200, 24)·'완료'(500, 24)·'Pendor Tweaks'(800, 24)
SH = 'p_snake_stronghold'
GM_QUEST = 'qst_order_grandmaster'
REBUILD_VAR = 'order_stronghold_upgrade_days'
EXCHANGE_FLAG = ('trp_quick_battle_6_player', 406, 12)   # 교환 화면 확장 표식(성 주둔군 선택지와 같은 값)
SLOT_ORDER, SLOT_RANK = 162, 72                           # trp_player 소속 기사, 세력 계급
ELSE = 'else_try_begin'
TF_CENTER, TF_LEFT, TF_OUTLINE = 16, 0, 65536
FEATURES = [('recruit', '모집소'), ('promote', '승급소'), ('garrison', '주둔군'), ('training', '훈련'), ('facility', '시설'),
            ('finance', '재정'), ('storage', '창고'), ('stable', '마구간'), ('supply', '보급'), ('patrol', '관리인 순찰대'), ('report', '보고서'),
            ('opatrol', '기사단 순찰대'), ('armory', '무기고')]
TEXTS = [
    ('opt_hq', '기사단 본부'),
    ('opt_garrison', '주둔군 관리 ({reg1}/{reg2})'),
    ('rebuild', '{s4}^^요새 재건이 끝날 때까지 {reg1}일 남았습니다. 그동안은 주둔군 관리만 할 수 있습니다.'),
    ('hq_title', '기사단 본부'),
    ('hq_head', '{s1} 기사단장'),
    ('hq_funds', '기사단 자금 {reg1} 디나르'),
    ('hq_garrison', '주둔군 {reg1}/{reg2}명'),
    ('hq_troops', '기사 {s2}, 하사관 {s3}'),
    ('hq_convert', '변환 원본: 기사 <- {s4}, 하사관 <- {s5}'),
    ('hq_build_none', '건설: 진행 중인 공사 없음'),
    ('hq_patrol', '관리인 순찰대 {reg1}/{reg2}개'),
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
    ('pm_where_party', '{s3} - 대상: 플레이어 부대'), ('pm_where_garrison', '{s3} - 대상: 요새 주둔군'),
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
    ('fc_row', '{s1}: {reg1}등급 {s2} (최대 {reg2})'),
    ('fc_building', '건설 중: {s1} {reg1}등급, 완공까지 {reg2}시간'),
    ('fc_idle', '진행 중인 공사 없음 (한 번에 하나만 건설)'),
    ('fc_upkeep', '현재 주간 시설 유지비 {reg1} 디나르'),
    ('fc_sel', '{s1} - {reg1}등급 {s2}'),
    ('fc_now', '현재: {s4}'), ('fc_next', '다음: {s4}'), ('fc_next_max', '다음: 최대 등급입니다.'),
    ('fc_cost', '다음 등급 비용 {reg1} 디나르, 기간 {reg2}일'), ('fc_upkeep_add', '주간 유지비 +{reg3} 디나르'),
    ('fc_req', '선행 조건: {s3} {reg1}등급 이상 ({s5})'), ('fc_req_ok', '충족'), ('fc_req_no', '미충족'),
    ('fc_why_max', '최대 등급이라 더 지을 수 없습니다.'), ('fc_why_busy', '다른 공사가 진행 중입니다.'),
    ('fc_why_req', '선행 조건을 먼저 갖추세요.'), ('fc_why_funds', '기사단 자금이 모자랍니다.'),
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
    ('ap_on', '켜짐 (누르면 끔)'), ('ap_off', '꺼짐 (누르면 켬)'),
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
    ('ar_head', '자동 보충 (매일 하사관을 기사단 자금으로 주둔군에 모집)'), ('ar_target', '목표 주둔군 인원'), ('ar_day', '하루 최대 인원'), ('ar_min', '남겨 둘 자금'),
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
    ('pt_note', '귀환: 요새로 돌아와 해산합니다. 해산: 바로 해산합니다. 어느 쪽이든 포로는 요새로, 병력은 사라집니다.'),
    ('pt_cf_disband', '{s1}: 해산합니다.^병력 {reg1}명은 사라지고 포로 {reg2}명은 요새로 넘어갑니다.'),
    ('pt_returned', '{s1}: 요새로 귀환합니다. 도착하면 해산합니다.'),
    ('pt_disbanded', '{s1}: 해산했습니다. 포로 {reg1}명을 요새로 넘겼습니다.'),
    # P10 수치 설정
    ('set_cfg', '수치 설정'),
    ('cfg_title', '기사단 요새 수치 설정'),
    ('cfg_page', '{s1} ({reg1}/{reg2}쪽)'),
    ('cfg_range', '현재 {reg4} (기본 {reg1}, {reg2}~{reg3})'),
    ('cfg_prev', '이전 쪽'), ('cfg_next', '다음 쪽'), ('cfg_def_page', '이 쪽 기본값'), ('cfg_def_all', '모두 기본값'),
    ('cfg_note', '바꾼 값은 바로 적용되고, 모든 세이브가 함께 쓰는 파일(osoconfig)에 저장됩니다.'),
    ('cfg_file', '{!}osoconfig'),
    ('cfg_pg0', '일반 (모집, 변환, 환불, 자동 승급)'),
    # P11 지휘부·기사단 순찰대
    ('fx_command', '기사단 순찰대 최대 {reg1}개'),
    ('cfg_pgop', '기사단 순찰대'),
    ('fn_op', '예상 주간 기사단 순찰대 운영비 {reg1} 디나르'),
    ('op_pname', '{s1} 순찰대 {reg1}'),
    ('op_title', '기사단 순찰대'),
    ('op_head', '지휘부 {reg1}등급: 기사단 순찰대 최대 {reg2}개 (주둔군에서 편성, 주간 운영비 = 병력 주급 x {reg3}%)'),
    ('op_row_empty', '순찰대 {reg1}: 비어 있음'),
    ('op_row_locked', '순찰대 {reg1}: 지휘부 등급이 더 필요합니다'),
    ('op_row', '순찰대 {reg1}: {s2} ({s5}), 병력 {reg2}/{reg3}명 (건강 {reg4}), 포로 {reg5}명'),
    ('op_st1', '임무 중'), ('op_st2', '요새로 복귀 중(보충)'), ('op_st3', '요새로 복귀 중(해산)'), ('op_st6', '요새로 복귀 중(운영비 부족)'),
    ('op_sel', '순찰대 {reg1} 설정'),
    ('op_ret', '복귀 기준 (기본 인원의 %)'), ('op_radius', '순찰 반경'),
    ('op_mission', '임무'), ('op_m0', '순찰'), ('op_m1', '세력 추적'), ('op_m2', '영지 방어'), ('op_m3', '약탈군 추적'),
    ('op_anchor', '기준 거점: {s3}'), ('op_fac', '추적 세력: {s4}'), ('op_fac_none', '(고르지 않음)'), ('op_next', '바꾸기'),
    ('op_wage', '지금은 주둔군 임금이 무료입니다. 편성하면 매주 임금이 붙습니다 (약 {reg2} 디나르).'),
    ('op_form', '편성'), ('op_back', '복귀해 재편성'), ('op_disband', '해산'),
    ('op_note', '구성은 복귀 때(요새 옆이면 바로) 맞추고, 모자란 병종은 주둔군에서 계속 채웁니다.'),
    ('op_roster', '인원 선택'), ('op_base', '기본 인원 {reg1}명, {reg2}개 병종'), ('op_base_none', '기본 인원이 없습니다. 인원 선택을 누르세요.'),
    ('op_entry', '{s1} {reg1}/{reg2}'), ('op_more', '외 {reg1}개 병종'), ('op_left', '요새 주둔군'),
    ('op_row_wait', '순찰대 {reg1}: 재편성 대기 (기본 {reg3}명, 지금 {reg4}명 가능, {reg5}명부터 출동)'),
    ('op_row_rest', '순찰대 {reg1}: 전멸 뒤 정비 중 (기본 {reg3}명, {reg4}시간 뒤 출동, 편성을 누르면 바로)'),
    ('op_row_small', '순찰대 {reg1}: 기본 인원 {reg3}명 (최소 {reg4}명이라야 출동)'),
    ('op_sheltered', '기사단 순찰대 {reg1}: 강한 적을 피해 요새로 들어왔습니다. 물러가면 다시 출동합니다.'),
    ('op_st7', '요새로 후퇴 중(강한 적)'),
    ('op_row_unpaid', '순찰대 {reg1}: 운영비 부족으로 대기 (기본 {reg3}명, 다음 정산에서 확인)'),
    ('op_row_base', '순찰대 {reg1}: 편성 전 (기본 {reg3}명)'),
    ('op_saved', '기사단 순찰대 {reg1}: 기본 인원을 {reg2}명으로 정했습니다.'),
    ('op_zero', '기본 인원이 0명이라 바꾸지 않았습니다. 없애려면 해산을 누르세요.'),
    ('op_cut', '기본 인원은 20개 병종, 500명까지입니다. 넘은 몫은 뺐습니다.'),
    ('op_waiting', '기사단 순찰대 {reg1}: 채울 병력이 모자라 재편성을 기다립니다. 남은 병력은 주둔군에 있습니다.'),
    ('op_unpaidw', '기사단 순찰대 {reg1}: 운영비를 낼 수 있을 때까지 요새에서 기다립니다.'),
    ('op_cf_disband', '순찰대 {reg1}: 완전히 해산합니다.^병력과 포로는 요새로 돌아오고 기본 인원은 지워집니다.'),
    ('op_formed', '기사단 순찰대 {reg1}: {reg2}명으로 편성했습니다.'),
    ('op_form_fail', '편성할 수 없습니다 (요새 사용 불가, 유지비 정지, 운영비 대기, 이미 출동, 지휘부 등급, 최소 인원, 복귀 기준만큼의 주둔군 건강 병력을 확인하세요).'),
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
    ('shop_need', '{s0}: 1등급 이상이어야 엽니다 (시설에서 건설).'),
    ('shop_closed', '{s0}: 유지비 부족으로 닫혀 있습니다.'),
    ('shop_no_uis', '{s0}: 이 빌드에는 전체 아이템 상점이 없습니다.'),
    ('hq_build', '건설: {s1} {reg1}등급, 완공까지 {reg2}시간'),
    ('rc_title', '모집소'),
    ('rc_knight', '기사'), ('rc_sergeant', '하사관'), ('rc_party', '부대로'), ('rc_garrison', '주둔군으로'),
    ('rc_troop', '병종: {s1} (레벨 {reg1})'),
    ('rc_wage', '주급 {reg1} 디나르, 1명 모집가 {reg2} 디나르 (주급 x {reg3})'),
    ('rc_path', '변환 경로: {s2} -> {s1} (작전실 또는 승급소)'),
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
    ('rc_fail', '모집하지 못했습니다(자금 또는 자리가 바뀜). 다시 확인하세요.'),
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
] + [(f'f_{k}', v) for k, v in FEATURES] + [(f'fn_{f}', FAC_NAMES[f]) for f in FACILITIES] + \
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
        if cfg[k] > hi:
            raise PortError(f'oso.json {k} = {cfg[k]}: 슬롯이 겹친다(최대 {hi})')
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
    put(ap, 'default_on', 'ap_on', 0, 1, '자동 승급 기본 켜짐 (0 꺼짐, 1 켬)', 0)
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
                                      ('patrols_per_level', 'per', 1, OP_MAX, '등급당 기사단 순찰대 수'),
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
                put(d, k, f'{f}_{key}', lo, hi, label, pg)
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
    for key, dv, lo, hi, label, pg in P:
        if not (isinstance(dv, int) and lo <= dv <= hi):
            raise PortError(f'oso.json {key} = {dv}: 허용 범위 {lo}~{hi} 밖')
    return P, rc


def cfg_scripts(P):
    """P10: 기본값 넣기, 공용 파일에서 읽기(없는 키는 기본값, 범위로 자름), 공용 파일에 쓰기."""
    dflt = [f'assign oso_c_{k} {d}' for k, d, *_ in P]
    load = ['dict_create :l0', 'dict_load_file_json :l0 qstr_oso_cfg_file']
    for k, d, lo, hi, *_ in P:
        load += [f'dict_get_int oso_c_{k} :l0 qstr_oso_ck_{k} {d}', f'val_clamp oso_c_{k} {lo} {hi + 1}']
    load += ['dict_free :l0']
    save = ['dict_create :l0', *[f'dict_set_int :l0 qstr_oso_ck_{k} oso_c_{k}' for k, *_ in P],
            'dict_save_json :l0 qstr_oso_cfg_file', 'dict_free :l0']
    return dict(oso_cfg_default=dflt, oso_cfg_load=load, oso_cfg_save=save)


def cfg_texts(P):
    return [(f'ck_{k}', '{!}' + k) for k, *_ in P] + [(f'cl_{k}', lab) for k, _d, _lo, _hi, lab, _pg in P if lab]


def cfg_presentation(P, mesh, text, place, keep):
    """P10 설정 화면(오버레이 470~499): 쪽마다 수치 줄(이름·숫자 상자·기본값과 범위), 이전·다음 쪽, 이 쪽 기본값, 모두 기본값, 완료."""
    reset, head, tbutton, gbutton, panel, on, ptext = ui_kit(mesh, text, place, keep)
    row, num, on_num = ui_ext(mesh, text, place, keep)
    U_ = CFG_UI - UI_SLOT
    sl = lambda k: U_ + k  # noqa: E731
    me = f'start_presentation {CONFIG}'; ok_s, cancel_s = CONFIRM_SLOTS
    P = [x for x in P if x[5] >= 0]
    pages = sorted({pg for *_, pg in P}); n = len(pages)
    rows = {pg: [x for x in P if x[5] == pg] for pg in pages}
    if max(len(r) for r in rows.values()) > CFG_ROWS:
        raise PortError('설정 한 쪽 줄 수가 화면 줄 수를 넘는다')
    title = lambda pg: ('str_store_string 1 qstr_oso_cfg_pg0' if pg == 0 else 'str_store_string 1 qstr_oso_cfg_pgop' if pg > len(FACILITIES)  # noqa: E731
                        else f'str_store_string 1 qstr_oso_fn_{FACILITIES[pg - 1]}')
    ld = ['presentation_set_duration 999999', 'set_fixed_point_multiplier 1000', *reset([sl(k) for k in range(0, 30)] + [ok_s, cancel_s]),
          f'troop_get_slot :l0 {STORE} {CFG_PAGE_SLOT}', f'val_clamp :l0 0 {n}',
          *text('cfg_title', 500, 700, TF_CENTER | TF_OUTLINE), 'try_begin', 'eq oso_confirm 0']
    for pg in pages:
        ld += ['try_begin', f'eq :l0 {pg}', title(pg), f'assign reg1 {pg + 1}', f'assign reg2 {n}', *text('cfg_page', 500, 660, TF_CENTER)]
        for j, (k, d, lo, hi, *_r) in enumerate(rows[pg]):
            y = 615 - 34 * j
            ld += [*text(f'cl_{k}', 60, y), *num(lo, hi + 1, 470 if hi < 10000 else 450, y, sl(j), f'oso_c_{k}'),
                   f'assign reg1 {d}', f'assign reg2 {lo}', f'assign reg3 {hi}', f'assign reg4 oso_c_{k}', *text('cfg_range', 560, y), *keep(CFG_RANGE + j)]
        ld += ['end_try']
    ld += ['try_begin', 'gt :l0 0', *gbutton('cfg_prev', 130, 70, sl(20)), 'end_try',
           'try_begin', f'!ge :l0 {n - 1}', *gbutton('cfg_next', 370, 70, sl(21)), 'end_try',
           *gbutton('cfg_def_page', 620, 70, sl(22)), *gbutton('cfg_def_all', 860, 70, sl(23)),
           *text('cfg_note', 500, 115, TF_CENTER), *gbutton('set_done', 500, 24, sl(24)),
           # P19(R18) 기본값 확인 패널: 14 이 쪽, 15 모두. 떠 있는 동안 본문(숫자 상자 포함)을 만들지 않는다
           ELSE, 'eq oso_confirm 14', *panel(ptext('cfg_cf_page')), ELSE, 'eq oso_confirm 15', *panel([f'assign reg1 {n}', *ptext('cfg_cf_all')]), 'end_try']
    rn = ['try_begin', 'key_clicked 1', 'try_begin', 'gt oso_confirm 0', 'assign oso_confirm 0', me, ELSE, f'start_presentation {SETTINGS}', 'end_try', 'end_try']
    ev = ['store_trigger_param_1 :l0', 'store_trigger_param_2 :l1', f'troop_get_slot :l5 {STORE} {CFG_PAGE_SLOT}', 'try_begin', 'eq oso_confirm 0']
    for pg in pages:
        ev += ['try_begin', f'eq :l5 {pg}']
        for j, (k, d, lo, hi, *_r) in enumerate(rows[pg]):
            ev += (on_num if hi >= 10000 else lambda a_, b_, c_, d_, e_: on(a_, e_))(sl(j), lo, hi + 1, f'oso_c_{k}', [f'assign oso_c_{k} :l1', f'val_clamp oso_c_{k} {lo} {hi + 1}', 'call_script oso_cfg_save',
                              f'assign reg1 {d}', f'assign reg2 {lo}', f'assign reg3 {hi}', f'assign reg4 oso_c_{k}', 'str_store_string 1 qstr_oso_cfg_range',
                              f'troop_get_slot :l6 {STORE} {CFG_RANGE + j}', 'overlay_set_text :l6 1'])
        ev += ['end_try']
    ev += [*on(sl(20), ['val_sub :l5 1', 'val_max :l5 0', f'troop_set_slot {STORE} {CFG_PAGE_SLOT} :l5', me]),
           *on(sl(21), ['val_add :l5 1', f'val_min :l5 {n - 1}', f'troop_set_slot {STORE} {CFG_PAGE_SLOT} :l5', me]),
           *on(sl(22), ['assign oso_confirm 14', me]), *on(sl(23), ['assign oso_confirm 15', me]),
           *on(sl(24), [f'start_presentation {SETTINGS}']), ELSE,
           *on(ok_s, ['try_begin', 'eq oso_confirm 14', *[x for pg in pages for x in ('try_begin', f'eq :l5 {pg}', *[f'assign oso_c_{k} {d}' for k, d, *_r in rows[pg]], 'end_try')],
                      ELSE, 'call_script oso_cfg_default', 'end_try', 'call_script oso_cfg_save', 'assign oso_confirm 0', me]),
           *on(cancel_s, ['assign oso_confirm 0', me]), 'end_try']
    return ld, rn, ev


def script_bodies(cfg, lim):
    validate = [
        'store_script_param_1 :l0', 'assign :l1 0',
        f'troop_get_slot :l2 trp_player {SLOT_ORDER}', 'store_faction_of_troop :l3 :l2', f'store_faction_of_party :l4 {SH}',
        'try_begin', '!eq oso_off 0', 'assign :l1 1',
        ELSE, f'!quest_slot_eq {GM_QUEST} 11 6', 'assign :l1 2',
        ELSE, '!is_between :l2 trp_dragon_knight trp_player_knight', 'assign :l1 3',
        ELSE, '!eq :l3 :l4', 'assign :l1 4',
        ELSE, f'!faction_slot_eq :l3 {SLOT_RANK} 7', 'assign :l1 5',
        ELSE, f'gt {REBUILD_VAR} 0', 'assign :l1 6',
        'end_try',
        'assign reg0 :l1', 'assign reg1 0', 'assign reg2 0', 'assign reg3 0', 'assign reg4 0', 'assign reg5 0',
        'try_begin', 'eq :l1 6', 'assign :l1 0', 'end_try',
        'try_begin', 'eq :l1 0',
        'assign reg1 :l2', 'store_sub reg2 :l2 trp_dragon_knight', 'val_add reg2 trp_dragon_drake', 'assign reg3 :l3',
        'try_begin', 'eq :l0 1',
        'assign :l5 reg21', 'assign :l6 reg22', 'assign :l7 reg23',
        'call_script get_knighthood_order_info :l2', 'assign reg4 reg21', 'assign reg5 reg22',
        'assign reg21 :l5', 'assign reg22 :l6', 'assign reg23 :l7',
        'end_try', 'end_try']
    init = ['try_begin', '!ge oso_version 1',
            'assign oso_funds 0', 'assign oso_suspended 0',
            *[f'assign oso_lv_{f} {cfg["facilities"][f]["start"]}' for f in FACILITIES],
            'store_current_day :l0', 'assign oso_last_day :l0', 'assign oso_version 1', 'end_try',
            # 2(P7): 자동 승급 기본값(꺼짐, 하루 최대 인원·비용 상한). 훈련 대상·최대 레벨·제외 병종은 0 = 전체·제한 없음·없음
            'try_begin', '!ge oso_version 2', f'assign oso_ap_on {cfg["auto_promote"]["default_on"]}',
            f'assign oso_ap_day {cfg["auto_promote"]["per_day"]}', f'assign oso_ap_cap {cfg["auto_promote"]["cost_cap"]}',
            'assign oso_ap_maxlv 0', 'assign oso_ap_excl 0', 'assign oso_train_target 0', 'assign oso_version 2', 'end_try',
            # 3(P15): 자동 보충 기본값(꺼짐)
            'try_begin', '!ge oso_version 3', 'assign oso_ar_on 0', *[f'assign oso_ar_{k} {cfg["auto_recruit"][c]}' for k, c in (('target', 'target'), ('day', 'per_day'), ('min', 'min_funds'))],
            'assign oso_version 3', 'end_try']
    real = ['assign :l0 oso_lv_barracks', f'val_clamp :l0 1 {len(lim) + 1}', f'assign reg0 {lim[0]}']
    for lv, n in enumerate(lim[1:], 2):
        real += ['try_begin', f'eq :l0 {lv}', f'assign reg0 {n}', 'end_try']
    # 쓰는 한도(표시·모집): 효과 정지 중이면 1등급 한도(A39). 실제 등급 한도는 oso_barracks_limit
    limit = ['call_script oso_barracks_limit', 'try_begin', '!eq oso_suspended 0', f'assign reg0 {lim[0]}', 'end_try']
    return dict(oso_validate=validate, oso_init=init, oso_garrison_limit=limit, oso_barracks_limit=real, **p2_scripts(cfg))


def p2_scripts(cfg):
    """P2: 유지비 계산, 기록, 모집 계산·실행, 입금·인출. oso_troop_wage는 build()에서 원본 공식을 떼어 만든다."""
    fac = cfg['facilities']; mk, ms = cfg['recruit']['wage_mul_knight'], cfg['recruit']['wage_mul_sergeant']
    upkeep = ['assign :l0 0']
    for f in FACILITIES:
        if fac[f]['upkeep_per_level']:
            upkeep += [f'store_mul :l1 oso_lv_{f} {fac[f]["upkeep_per_level"]}', 'val_add :l0 :l1']
    upkeep += [f'store_mul :l1 oso_lv_admin {fac["admin"]["upkeep_cut_pct"]}', 'store_sub :l2 100 :l1', 'val_max :l2 0',
               'val_mul :l0 :l2', 'val_div :l0 100', 'assign reg0 :l0']
    log = ['store_script_param :l0 1', 'store_script_param :l1 2', 'store_script_param :l2 3', 'store_script_param :l3 4',
           f'troop_get_slot :l4 {STORE} {LOG_SLOT}', f'store_mod :l5 :l4 {cfg["log_size"]}', 'val_mul :l5 5', f'val_add :l5 {LOG_SLOT + 1}',
           'store_current_day :l6', f'troop_set_slot {STORE} :l5 :l6']
    for j in range(4):
        log += ['val_add :l5 1', f'troop_set_slot {STORE} :l5 :l{j}']
    log += ['val_add :l4 1', f'troop_set_slot {STORE} {LOG_SLOT} :l4']
    # 모집 계산 -> reg10 병종, reg11 주급, reg12 1명 가격, reg13 빈 자리, reg14 최대, reg15 제한 사유(1 자금, 2 부대, 3 주둔 한도)
    calc = ['call_script oso_validate 0', 'assign :l0 reg1', 'try_begin', 'eq oso_rc_troop 1', 'assign :l0 reg2', 'end_try',
            'call_script oso_troop_wage :l0', 'assign :l1 reg0',
            f'store_mul :l2 :l1 {mk}', 'try_begin', 'eq oso_rc_troop 1', f'store_mul :l2 :l1 {ms}', 'end_try',
            'try_begin', 'eq oso_rc_dest 0', 'party_get_free_companions_capacity :l3 p_main_party', 'assign :l7 2',
            ELSE, 'call_script oso_garrison_limit', f'party_get_num_companions :l4 {SH}', 'store_sub :l3 reg0 :l4', 'assign :l7 3', 'end_try',
            'val_max :l3 0', 'assign :l5 0', 'try_begin', 'gt :l2 0', 'store_div :l5 oso_funds :l2', 'end_try',
            'assign :l6 :l3', 'try_begin', 'ge :l3 :l5', 'assign :l6 :l5', 'assign :l7 1', 'end_try',
            'assign reg10 :l0', 'assign reg11 :l1', 'assign reg12 :l2', 'assign reg13 :l3', 'assign reg14 :l6', 'assign reg15 :l7']
    do = ['call_script oso_recruit_calc', 'assign :l0 oso_rc_qty', 'assign :l1 reg10', 'assign :l2 reg12', 'assign :l3 reg14', 'assign :l9 0',
          'try_begin', 'ge :l0 1', 'ge :l3 :l0', 'store_mul :l4 :l2 :l0', 'ge oso_funds :l4',
          'val_sub oso_funds :l4', 'val_add oso_wk_out :l4',
          'try_begin', 'eq oso_rc_dest 0', 'party_add_members p_main_party :l1 :l0', ELSE, f'party_add_members {SH} :l1 :l0', 'end_try',
          f'call_script oso_log {LOG_KINDS["recruit"]} :l1 :l0 :l4',
          'str_store_troop_name 1 :l1', 'assign reg1 :l0', 'assign reg2 :l4', 'display_message qstr_oso_rc_done 4474111', 'assign :l9 1',
          'end_try',
          'try_begin', 'eq :l9 0', 'display_message qstr_oso_rc_fail 16732240', 'end_try', 'assign reg0 :l9']
    deposit = ['store_script_param_1 :l0', 'store_troop_gold :l1 trp_player',
               'try_begin', '!ge :l0 0', 'assign :l0 :l1', 'end_try', 'val_min :l0 :l1',
               f'store_sub :l2 {FUNDS_CAP} oso_funds', 'val_min :l0 :l2', 'val_max :l0 0',
               'try_begin', 'gt :l0 0', 'troop_remove_gold trp_player :l0', 'val_add oso_funds :l0', 'val_add oso_wk_in :l0',
               f'call_script oso_log {LOG_KINDS["deposit"]} 0 0 :l0', 'assign reg1 :l0', 'display_message qstr_oso_fn_done_in 4474111', 'end_try',
               'assign reg0 :l0']
    withdraw = ['store_script_param_1 :l0',
                'try_begin', '!ge :l0 0', 'assign :l0 oso_funds', 'end_try', 'val_min :l0 oso_funds', 'val_max :l0 0',
                'try_begin', 'gt :l0 0', 'val_sub oso_funds :l0', 'val_add oso_wk_wd :l0', 'troop_add_gold trp_player :l0',
                f'call_script oso_log {LOG_KINDS["withdraw"]} 0 0 :l0', 'assign reg1 :l0', 'display_message qstr_oso_fn_done_out 4474111', 'end_try',
                'assign reg0 :l0']
    # P19(R21) <2 입금·3 인출>: oso_fin_amt로 실제 옮겨질 금액이 있으면 확인 패널, 없으면 알림만
    fplan = ['store_script_param_1 :l0', 'assign :l1 oso_fin_amt', 'store_troop_gold :l2 trp_player',
             'try_begin', 'eq :l0 3', 'assign :l2 oso_funds', 'end_try', 'try_begin', '!ge :l1 0', 'assign :l1 :l2', 'end_try', 'val_min :l1 :l2',
             'try_begin', 'eq :l0 2', f'store_sub :l3 {FUNDS_CAP} oso_funds', 'val_min :l1 :l3', 'end_try',
             'try_begin', 'gt :l1 0', 'assign oso_confirm :l0', ELSE, 'display_message qstr_oso_fn_cf_zero 16732240', 'end_try']
    return dict(oso_fin_plan=fplan, oso_upkeep=upkeep, oso_log=log, oso_recruit_calc=calc, oso_recruit_do=do, oso_deposit=deposit, oso_withdraw=withdraw)


def wage_ops(sb, N, kinds):
    """원본 game_get_troop_wage에서 '기본 주급 공식' 구간(assign :l2 0 ~ assign reg0 :l2)만 떼어 온다.
    원본은 앞뒤로 교환 화면 확장 스크립트 호출(키 입력에 따라 병력을 옮김)·슬롯 쓰기·PCTF 변환을 하므로 화면에서 그대로 부르지 않는다."""
    from pf_hooks import sym, opname
    h = [i for i, x in enumerate(sb) if x.split()[:1] == [WAGE_SRC] and len(x.split()) == 2]
    if len(h) != 1:
        raise PortError(f'{WAGE_SRC} 위치 {len(h)}개')
    t = sb[h[0] + 1].split(); ops, _ = parse_block(t, 0)
    S = [sym(o, N, kinds) for o in ops]
    if S.count('assign :l2 0') != 1 or S.count('assign reg0 :l2') != 1:
        raise PortError(f'{WAGE_SRC}의 공식 구간 표식이 하나가 아니다')
    a, b = S.index('assign :l2 0'), S.index('assign reg0 :l2')
    cut = ops[a:b + 1]
    bad = sorted({opname(o[0] & 0x3FFFFFFF) for o in cut} - WAGE_OPS)
    if bad or a >= b:
        raise PortError(f'{WAGE_SRC} 공식 구간에 허용 밖 연산: {bad}')
    return cut


def p3_scripts(cfg):
    """P3: 건강 인원·부상 인원, 이동(부상 수 보존), 변환 계획·실행(보석 우선·명성만), 원본 계열 승급 계획·실행·일괄."""
    cv = cfg['convert']
    healthy = ['store_script_param :l0 1', 'store_script_param :l1 2', 'assign :l2 0', 'party_get_num_companion_stacks :l3 :l0',
               'try_for_range :l4 0 :l3', 'party_stack_get_troop_id :l5 :l0 :l4', 'eq :l5 :l1', 'party_stack_get_size :l6 :l0 :l4',
               'party_stack_get_num_wounded :l7 :l0 :l4', 'val_add :l2 :l6', 'val_sub :l2 :l7', 'end_try', 'assign reg0 :l2']
    wounded = ['store_script_param :l0 1', 'store_script_param :l1 2', 'assign :l2 0', 'party_get_num_companion_stacks :l3 :l0',
               'try_for_range :l4 0 :l3', 'party_stack_get_troop_id :l5 :l0 :l4', 'eq :l5 :l1', 'party_stack_get_num_wounded :l7 :l0 :l4',
               'val_add :l2 :l7', 'end_try', 'assign reg0 :l2']
    # 건강 인원 n명을 옮긴다. 엔진이 부상자부터 지우더라도 남은 스택의 부상 수를 원래대로 되돌린다(경험치는 원본 변환처럼 버림)
    move = ['store_script_param :l0 1', 'store_script_param :l1 2', 'store_script_param :l2 3', 'store_script_param :l3 4',
            'try_begin', 'gt :l3 0',
            'call_script oso_wounded :l0 :l1', 'assign :l4 reg0', 'party_remove_members :l0 :l1 :l3',
            'call_script oso_wounded :l0 :l1', 'assign :l5 reg0',
            'try_begin', 'gt :l4 :l5', 'store_sub :l6 :l4 :l5', 'party_wound_members :l0 :l1 :l6', 'end_try',
            'party_add_members :l0 :l2 :l3', 'end_try']
    party = ['assign :l6 p_main_party', 'try_begin', 'eq oso_pm_party 1', f'assign :l6 {SH}', 'end_try']
    # 변환 계획 → reg30 원본, reg31 결과, reg32 건강, reg33 1명 명성, reg34 보석 1개 인원, reg35 쓸 보석, reg36 보석 인원,
    # reg37 명성 인원, reg38 쓸 명성, reg39 미실행, reg40 수량, reg41 가용 명성, reg42 보석 보유, reg43 부대
    plan = ['call_script oso_validate 1', 'assign :l0 reg1', 'assign :l1 reg2', 'assign :l2 reg4', 'assign :l3 reg5',
            'assign :l4 :l2', 'assign :l5 :l0', 'try_begin', 'eq oso_pm_row 1', 'assign :l4 :l3', 'assign :l5 :l1', 'end_try', *party,
            'call_script oso_healthy :l6 :l4', 'assign :l7 reg0',
            'call_script oso_convert_cost :l0', 'assign :l8 reg2', 'try_begin', 'eq oso_pm_row 1', 'assign :l8 reg3', 'end_try',
            # 학교 등급(효과 정지 중이면 0, P6)
            'assign :l9 oso_lv_school', 'try_begin', '!eq oso_suspended 0', 'assign :l9 0', 'end_try',
            'try_begin', 'eq oso_pm_row 1', f'val_mul :l9 {cv["school_gem_sergeant"]}', f'val_add :l9 {cv["gem_sergeant"]}',
            ELSE, f'val_mul :l9 {cv["school_gem_knight"]}', f'val_add :l9 {cv["gem_knight"]}', 'end_try',
            'troop_get_slot :l10 trp_player 7', 'troop_get_slot :l11 trp_player 156', 'val_sub :l10 :l11', 'val_max :l10 0',
            'call_script qgp_count', 'assign :l12 reg0',
            'assign :l13 oso_pm_qty', 'val_min :l13 :l7', 'val_max :l13 0',
            'assign :l14 0', 'assign :l15 0',
            'try_begin', 'eq oso_pm_mode 0', 'gt :l9 0', 'store_div :l14 :l13 :l9', 'val_min :l14 :l12', 'store_mul :l15 :l14 :l9', 'end_try',
            'store_sub :l16 :l13 :l15', 'assign :l17 0', 'try_begin', 'gt :l8 0', 'store_div :l17 :l10 :l8', 'end_try',
            'val_min :l17 :l16', 'store_mul :l18 :l17 :l8', 'store_sub :l19 :l16 :l17',
            *[f'assign reg{30 + j} :l{x}' for j, x in enumerate([4, 5, 7, 8, 9, 14, 15, 17, 18, 19, 13, 10, 12, 6])]]
    cdo = ['call_script oso_convert_plan', *[f'assign :l{j} reg{30 + j}' for j in range(14)],
           'store_add :l20 :l6 :l7',
           'try_begin', 'gt :l20 0',
           'call_script oso_move :l13 :l0 :l1 :l20',
           'try_begin', 'gt :l5 0', 'call_script qgp_take :l5', 'end_try',
           'troop_get_slot :l21 trp_player 156', 'val_add :l21 :l8', 'troop_set_slot trp_player 156 :l21',
           f'call_script oso_log {LOG_KINDS["convert"]} :l1 :l20 :l8',
           'try_begin', 'gt :l5 0', f'call_script oso_log {LOG_KINDS["convert_gem"]} :l1 :l5 :l6', 'end_try',
           'str_store_troop_name 1 :l1', 'assign reg1 :l20', 'assign reg2 :l5', 'assign reg3 :l8',
           'display_message qstr_oso_pm_done_conv 4474111',
           'end_try']
    # 원본 계열 단계 계획 <단계> → reg30 아래, reg31 위, reg32 건강, reg33 1명 비용, reg34 최대(건강·자금)
    lplan = ['store_script_param_1 :l0', 'assign reg30 0', 'assign reg31 0', 'assign reg32 0', 'assign reg33 0', 'assign reg34 0',
             f'troop_get_slot :l1 {STORE} {LINE_SLOT}',
             'try_begin', 'is_between :l0 0 :l1',
             'store_mul :l2 :l0 2', f'val_add :l2 {LINE_SLOT + 1}', f'troop_get_slot :l3 {STORE} :l2', 'val_add :l2 1',
             f'troop_get_slot :l4 {STORE} :l2', *party,
             'call_script oso_healthy :l6 :l3', 'assign :l7 reg0', 'call_script oso_upgrade_cost :l3', 'assign :l8 reg0',
             'assign :l9 :l7', 'try_begin', 'gt :l8 0', 'store_div :l10 oso_funds :l8', 'val_min :l9 :l10', 'end_try',
             'assign reg30 :l3', 'assign reg31 :l4', 'assign reg32 :l7', 'assign reg33 :l8', 'assign reg34 :l9',
             'end_try']
    ldo = ['store_script_param :l0 1', 'store_script_param :l1 2', 'call_script oso_line_plan :l0',
           'assign :l2 reg30', 'assign :l3 reg31', 'assign :l4 reg33', 'assign :l5 :l1', 'val_min :l5 reg34', 'val_max :l5 0', *party,
           'try_begin', 'gt :l5 0', 'store_mul :l7 :l5 :l4', 'ge oso_funds :l7',
           'val_sub oso_funds :l7', 'val_add oso_wk_out :l7', 'call_script oso_move :l6 :l2 :l3 :l5',
           f'call_script oso_log {LOG_KINDS["line"]} :l3 :l5 :l7',
           'str_store_troop_name 1 :l3', 'assign reg1 :l5', 'assign reg2 :l7', 'display_message qstr_oso_pm_done_line 4474111',
           'end_try']
    # 일괄 <0 계획·1 실행> → reg0 인원, reg1 비용. 단계는 아래 병종 레벨이 높은 것부터라 한 번에 두 단계 오르지 않는다
    lall = ['store_script_param_1 :l0', 'assign :l1 0', 'assign :l2 0', 'assign :l3 oso_funds',
            f'troop_get_slot :l4 {STORE} {LINE_SLOT}',
            'try_for_range :l5 0 :l4',
            'call_script oso_line_plan :l5', 'assign :l6 reg32', 'assign :l7 reg33',
            'try_begin', 'gt :l7 0', 'store_div :l8 :l3 :l7', 'val_min :l6 :l8', 'end_try',
            'try_begin', 'gt :l6 0', 'store_mul :l9 :l6 :l7', 'val_sub :l3 :l9', 'val_add :l1 :l6', 'val_add :l2 :l9',
            'try_begin', 'eq :l0 1', 'call_script oso_line_do :l5 :l6', 'end_try', 'end_try',
            'end_try', 'assign reg0 :l1', 'assign reg1 :l2']
    # P15 하사관 → 기사(A77) → reg30 하사관, reg31 기사, reg32 건강, reg33 1명 비용(모집가 차액, 1 이상), reg34 최대
    mk, ms = cfg['recruit']['wage_mul_knight'], cfg['recruit']['wage_mul_sergeant']
    qplan = ['call_script oso_validate 0', 'assign :l0 reg1', 'assign :l1 reg2', *party,
             'call_script oso_healthy :l6 :l1', 'assign :l7 reg0',
             'call_script oso_troop_wage :l0', f'store_mul :l2 reg0 {mk}', 'call_script oso_troop_wage :l1', f'store_mul :l3 reg0 {ms}',
             'val_sub :l2 :l3', 'val_max :l2 1', 'store_div :l4 oso_funds :l2', 'val_min :l4 :l7', 'val_max :l4 0',
             'assign reg30 :l1', 'assign reg31 :l0', 'assign reg32 :l7', 'assign reg33 :l2', 'assign reg34 :l4']
    qdo = ['store_script_param_1 :l0', 'call_script oso_validate 0', 'try_begin', 'eq reg0 0', 'call_script oso_squire_plan', 'val_min :l0 reg34', 'gt :l0 0',
           'assign :l1 reg30', 'assign :l2 reg31', 'store_mul :l3 reg33 :l0', *party,
           'val_sub oso_funds :l3', 'val_add oso_wk_out :l3', 'call_script oso_move :l6 :l1 :l2 :l0',
           f'call_script oso_log {LOG_KINDS["line"]} :l2 :l0 :l3',
           'str_store_troop_name 1 :l2', 'assign reg1 :l0', 'assign reg2 :l3', 'display_message qstr_oso_pm_done_line 4474111', 'end_try']
    # P19(R21) <4 변환·5 원본 계열·12 하사관·6 가능한 모두>: 실행할 인원이 있으면 확인 패널, 없으면 알림만
    mplan = ['store_script_param_1 :l0', 'assign :l1 oso_pm_qty',
             'try_begin', 'eq :l0 4', 'call_script oso_convert_plan', 'store_add :l1 reg36 reg37',
             ELSE, 'eq :l0 5', 'call_script oso_line_plan oso_pm_row', 'val_min :l1 reg34',
             ELSE, 'eq :l0 12', 'call_script oso_squire_plan', 'val_min :l1 reg34',
             ELSE, 'call_script oso_line_all 0', 'assign :l1 reg0', 'end_try',
             'try_begin', 'gt :l1 0', 'assign oso_confirm :l0', ELSE, 'display_message qstr_oso_pm_cf_zero 16732240', 'end_try']
    return dict(oso_pm_plan=mplan, oso_squire_plan=qplan, oso_squire_do=qdo, oso_healthy=healthy, oso_wounded=wounded, oso_move=move, oso_convert_plan=plan, oso_convert_do=cdo,
                oso_line_plan=lplan, oso_line_do=ldo, oso_line_all=lall)


def p4_scripts(cfg):
    """P4: 주둔군 임금 예상(원본 예산과 같은 무료 조건), 한도 초과 반환(레벨 낮은 병종부터, 영웅 제외, 부상 수 함께), 레벨 높은 순 정렬."""
    ig = INITIAL_GARRISON; mul, div, add = GARRISON_PAY
    b = cfg['facilities']['barracks']; lim = [b['limit'][str(lv)] for lv in range(1, b['max'] + 1)]
    # → reg0 이번 주 낼 임금(무료면 0), reg1 1 = 유료, reg2 유료였다면의 임금
    wage = ['call_script oso_validate 0', 'assign :l1 reg1', 'assign :l2 reg2', 'assign :l9 1',
            'try_begin', f'party_get_num_companions :l3 {SH}', f'eq :l3 {ig["total"]}',
            f'party_count_members_of_type :l4 {SH} :l1', f'eq :l4 {ig["knight"]}',
            f'party_count_members_of_type :l4 {SH} :l2', f'eq :l4 {ig["sergeant"]}',
            *[x for t, n in ig['extra'] for x in (f'party_count_members_of_type :l4 {SH} {t}', f'eq :l4 {n}')],
            'assign :l9 0', 'end_try',
            'assign :l0 0', f'party_get_num_companion_stacks :l5 {SH}',
            'try_for_range :l6 0 :l5', f'party_stack_get_troop_id :l7 {SH} :l6', f'party_stack_get_size :l8 {SH} :l6',
            'call_script oso_troop_wage :l7', 'val_mul reg0 :l8', 'val_add :l0 reg0', 'end_try',
            f'val_mul :l0 {mul}', f'val_div :l0 {div}', f'val_add :l0 {add}',
            'assign reg2 :l0', 'assign reg1 :l9', 'assign reg0 0', 'try_begin', 'eq :l9 1', 'assign reg0 :l0', 'end_try']
    enforce = ['call_script oso_validate 0', 'assign :l0 reg0', 'try_begin', 'eq :l0 6', 'assign :l0 0', 'end_try',
               'try_begin', 'eq :l0 0',
               # 한도 = 실제 등급 한도. 효과 정지 중이면 교환 화면을 연 때 인원(1등급 한도보다 적으면 1등급 한도)까지만(A39).
               # 교환 화면을 거치지 않았으면(기록 0) 실제 등급 한도 그대로라 정지만으로 병력을 돌려보내지 않는다
               'call_script oso_barracks_limit', 'assign :l1 reg0', 'assign :l18 0',
               'try_begin', '!eq oso_suspended 0', f'troop_get_slot :l19 {STORE} {PRE_EXCHANGE_SLOT}', 'gt :l19 0', 'val_sub :l19 1',
               f'val_max :l19 {lim[0]}', 'val_min :l19 :l1', 'assign :l1 :l19', 'assign :l18 1', 'end_try',
               f'party_get_num_companions :l2 {SH}', 'store_sub :l3 :l2 :l1',
               'assign :l9 0',
               'try_for_range :l4 0 64', 'gt :l3 0',
               'party_get_free_companions_capacity :l5 p_main_party', 'gt :l5 0',
               'assign :l6 -1', 'assign :l7 100000', 'assign :l14 -1', f'party_get_num_companion_stacks :l8 {SH}',
               'try_for_range :l10 0 :l8', f'party_stack_get_troop_id :l11 {SH} :l10', '!troop_is_hero :l11',
               'store_character_level :l12 :l11', 'gt :l7 :l12', 'assign :l7 :l12', 'assign :l6 :l11', 'assign :l14 :l10', 'end_try',
               'ge :l14 0',
               f'party_stack_get_size :l13 {SH} :l14', 'assign :l15 :l13', 'val_min :l15 :l3', 'val_min :l15 :l5',
               f'call_script oso_wounded {SH} :l6', 'assign :l16 reg0', f'party_remove_members {SH} :l6 :l15',
               f'call_script oso_wounded {SH} :l6', 'store_sub :l17 :l16 reg0',
               'party_add_members p_main_party :l6 :l15',
               'try_begin', 'gt :l17 0', 'party_wound_members p_main_party :l6 :l17', 'end_try',
               'val_sub :l3 :l15', 'val_add :l9 :l15', f'call_script oso_log {LOG_KINDS["garrison_return"]} :l6 :l15 0',
               'end_try',
               'try_begin', 'gt :l9 0', 'assign reg1 :l1', 'assign reg2 :l9',
               'try_begin', 'eq :l18 1', 'display_message qstr_oso_gs_moved_susp 4474111', ELSE, 'display_message qstr_oso_gs_moved 4474111', 'end_try',
               'end_try',
               'try_begin', 'gt :l3 0', 'assign reg1 :l3', 'display_message qstr_oso_gs_over 16732240', 'end_try',
               'end_try', f'troop_set_slot {STORE} {PRE_EXCHANGE_SLOT} 0']
    sort = ['store_script_param_1 :l14', f'party_get_num_companion_stacks :l0 {SH}',
            'try_for_range :l1 0 :l0', 'store_sub :l2 :l0 :l1',
            'assign :l3 -1', 'assign :l4 -1', 'assign :l5 -1',
            'try_for_range :l6 0 :l2', f'party_stack_get_troop_id :l7 {SH} :l6', '!troop_is_hero :l7',
            'store_character_level :l8 :l7', f'party_stack_get_size :l9 {SH} :l6',
            # 1 인원순: 인원이 먼저. 2 병과순: 기병·보병·궁병(기타는 맨 뒤), 같으면 레벨, 인원
            'try_begin', 'eq :l14 1', 'assign :l15 :l8', 'assign :l8 :l9', 'assign :l9 :l15',
            ELSE, 'eq :l14 2', 'troop_get_class :l15 :l7', 'assign :l16 0',
            *[x for c_, p_ in ((2, 3), (0, 2), (1, 1)) for x in ('try_begin', f'eq :l15 {c_}', f'assign :l16 {p_}', 'end_try')],
            'val_mul :l16 1000', 'val_add :l8 :l16', 'end_try', 'assign :l10 0',
            'try_begin', 'gt :l8 :l4', 'assign :l10 1', ELSE, 'eq :l8 :l4', 'gt :l9 :l5', 'assign :l10 1', 'end_try',
            'eq :l10 1', 'assign :l3 :l6', 'assign :l4 :l8', 'assign :l5 :l9', 'end_try',
            'ge :l3 0',
            f'party_stack_get_troop_id :l11 {SH} :l3', f'party_stack_get_size :l12 {SH} :l3', f'party_stack_get_num_wounded :l13 {SH} :l3',
            f'party_remove_members {SH} :l11 :l12', f'party_add_members {SH} :l11 :l12',
            'try_begin', 'gt :l13 0', f'party_wound_members {SH} :l11 :l13', 'end_try',
            'end_try', *[x for m in range(3) for x in ('try_begin', f'eq :l14 {m}', f'display_message qstr_oso_gs_sorted{m} 4474111', 'end_try')]]
    # 해산 <병종> <인원(음수 = 전부)>(A67): 부상병부터, 영웅 제외, 환급 없음. 스택을 통째로 다시 넣어 부상 수를 맞춘다 → reg0 해산 인원
    dismiss = ['store_script_param :l0 1', 'store_script_param :l1 2', 'assign :l9 0', 'try_begin', 'gt :l0 0', '!troop_is_hero :l0',
               f'call_script oso_wounded {SH} :l0', 'assign :l2 reg0', f'call_script oso_healthy {SH} :l0', 'store_add :l3 reg0 :l2',
               'try_begin', '!ge :l1 0', 'assign :l1 :l3', 'end_try', 'val_min :l1 :l3', 'gt :l1 0',
               'store_sub :l4 :l3 :l1', 'val_sub :l2 :l1', f'party_remove_members {SH} :l0 :l3',
               'try_begin', 'gt :l4 0', f'party_add_members {SH} :l0 :l4', 'try_begin', 'gt :l2 0', f'party_wound_members {SH} :l0 :l2', 'end_try', 'end_try',
               f'call_script oso_log {LOG_KINDS["dismiss"]} :l0 :l1 0', 'assign :l9 :l1',
               'str_store_troop_name 1 :l0', 'assign reg1 :l1', 'display_message qstr_oso_gs_dismissed 4474111', 'end_try', 'assign reg0 :l9']
    return dict(oso_garrison_wage=wage, oso_enforce_limit=enforce, oso_sort_garrison=sort, oso_dismiss=dismiss)


def p4_presentation(cfg, mesh, text, place, keep):
    """주둔군 화면: 인원/한도, 임금 안내(A36), 레벨 필터, 병종 목록(10줄 쪽 넘김), 정렬·교환 화면·본부로. 슬롯 350~375."""
    reset, head, tbutton, gbutton, panel, on, ptext = ui_kit(mesh, text, place, keep)
    row, num, on_num = ui_ext(mesh, text, place, keep)
    U = GS_UI - UI_SLOT
    sl = lambda k: U + k  # noqa: E731
    me = f'start_presentation {GARRISON}'
    sel = lambda cond: ['try_begin', *cond, 'overlay_set_color reg20 %d' % 0xAA2200, 'end_try']  # noqa: E731
    flt = ['assign :l30 0', 'assign :l31 1000',
           *[x for i, (a, b) in enumerate(GS_FILTERS) for x in ('try_begin', f'eq oso_gs_filter {i}', f'assign :l30 {a}', f'assign :l31 {b}', 'end_try')]]
    ok_s, cancel_s = CONFIRM_SLOTS
    # 고른 병종 :l20, 인원 :l21, 단위 :l22(1·5·10·전부 -1), 해산할 인원 :l23
    pickd = [f'troop_get_slot :l20 {STORE} {GS_SEL}', 'assign :l21 0', 'try_begin', 'gt :l20 0', f'call_script oso_healthy {SH} :l20', 'assign :l21 reg0',
             f'call_script oso_wounded {SH} :l20', 'val_add :l21 reg0', 'end_try',
             f'troop_get_slot :l22 {STORE} {GS_UNIT}', 'try_begin', 'eq :l22 0', 'assign :l22 1', 'end_try',
             'assign :l23 :l22', 'try_begin', '!ge :l23 0', 'assign :l23 :l21', 'end_try', 'val_min :l23 :l21']
    load = [*head('gs_title'), *reset([sl(k) for k in range(0, 26)] + [ok_s, cancel_s]), *pickd,
            'try_begin', 'eq :l21 0', f'troop_set_slot {STORE} {GS_SEL} 0', 'end_try',      # P19(R22) 고른 병종이 주둔군에서 사라졌으면 선택 없음
            'try_begin', 'eq oso_confirm 11',
            *panel(['str_store_troop_name 1 :l20', 'assign reg1 :l23', *ptext('gs_cf')]), ELSE,
            f'party_get_num_companions :l1 {SH}', 'call_script oso_garrison_limit', 'assign reg2 reg0', 'assign reg1 :l1',
            *text('hq_garrison', 560, 640),
            'call_script oso_garrison_wage', 'assign :l2 reg1', 'assign reg1 reg2',
            'try_begin', 'eq :l2 0', *text('gs_free', 60, 600), ELSE, *text('gs_paid', 60, 600), 'end_try',
            *[x for i in range(len(GS_FILTERS)) for x in (*tbutton(f'gs_f{i}', 60 + 170 * i, 555, sl(i)), *sel([f'eq oso_gs_filter {i}']))],
            *text('gs_head', 60, 515), *flt,
            # 조건에 맞는 스택 수 → 쪽 수
            'assign :l3 0', f'party_get_num_companion_stacks :l4 {SH}',
            'try_for_range :l5 0 :l4', f'party_stack_get_troop_id :l6 {SH} :l5', 'store_character_level :l7 :l6',
            'is_between :l7 :l30 :l31', 'val_add :l3 1', 'end_try',
            f'store_add :l8 :l3 {GS_ROWS - 1}', f'val_div :l8 {GS_ROWS}', 'val_max :l8 1', 'store_sub :l9 :l8 1',
            'val_clamp oso_gs_page 0 :l8',
            f'store_mul :l10 oso_gs_page {GS_ROWS}', f'store_add :l11 :l10 {GS_ROWS}',
            'assign :l12 0',
            'try_for_range :l5 0 :l4', f'party_stack_get_troop_id :l6 {SH} :l5', 'store_character_level :l7 :l6',
            'is_between :l7 :l30 :l31',
            'try_begin', 'is_between :l12 :l10 :l11',
            f'party_stack_get_size :l13 {SH} :l5', f'party_stack_get_num_wounded :l14 {SH} :l5', 'call_script oso_troop_wage :l6',
            'str_store_troop_name 1 :l6', 'assign reg4 reg0', 'assign reg1 :l13', 'assign reg2 :l14', 'assign reg3 :l7',
            'store_sub :l15 :l12 :l10', f'val_mul :l15 {ROW_P}', 'store_sub :l15 477 :l15',
            f'store_add :l19 :l15 {ROW_DY}', *row_button(mesh, place, 'l', ':l19', ['eq :l6 :l20']),
            'store_sub :l16 :l12 :l10', f'store_add :l17 :l16 {sl(10)}', f'troop_set_slot {STORE} :l17 reg20', *text('gs_row', ROW_CX['l'], ':l15', TF_CENTER),
            'try_begin', 'eq :l6 :l20', f'overlay_set_color reg20 {ROW_SEL}', 'end_try',
            f'val_add :l16 {GS_ROW_TROOP}', f'troop_set_slot {STORE} :l16 :l6',
            'end_try', 'val_add :l12 1', 'end_try',
            'try_begin', 'eq :l3 0', *text('gs_none', 60, 485), 'end_try',
            'store_add reg1 oso_gs_page 1', 'assign reg2 :l8', *text('gs_page', 500, 203, TF_CENTER),
            'try_begin', 'gt oso_gs_page 0', *tbutton('gs_prev', 360, 203, sl(4)), 'end_try',
            'try_begin', '!ge oso_gs_page :l9', *tbutton('gs_next', 600, 203, sl(5)), 'end_try',
            'try_begin', 'gt :l21 0', 'str_store_troop_name 1 :l20', 'assign reg1 :l21', *text('gs_sel', 60, 158),
            *[x for i, (q, u) in enumerate((('qty_1', 1), ('qty_5', 5), ('qty_10', 10), ('gs_all', -1)))
              for x in (*tbutton(q, 500 + 70 * i, 158, sl(20 + i)), *sel([f'eq :l22 {u}']))],
            'try_begin', '!troop_is_hero :l20', *tbutton('gs_dismiss', 820, 158, sl(24)), 'end_try', ELSE, *text('gs_hint', 60, 158), 'end_try',
            *text('gs_sort', 60, 105), *tbutton('gs_sort0', 160, 105, sl(6)), *tbutton('gs_sort1', 300, 105, sl(25)), *tbutton('gs_sort2', 440, 105, sl(9)),
            *gbutton('gs_exchange', 370, 24, sl(7)), *gbutton('to_hq', 630, 24, sl(8)), 'end_try']
    run = ['try_begin', 'key_clicked 1', 'try_begin', 'gt oso_confirm 0', 'assign oso_confirm 0', me, ELSE, f'start_presentation {HQ}', 'end_try', 'end_try']
    ev = ['store_trigger_param_1 :l0', 'try_begin', 'eq oso_confirm 0',
          *[x for i in range(len(GS_FILTERS)) for x in on(sl(i), [f'assign oso_gs_filter {i}', 'assign oso_gs_page 0', me])],
          *on(sl(4), ['val_sub oso_gs_page 1', me]), *on(sl(5), ['val_add oso_gs_page 1', me]),
          *[x for m, k in enumerate((6, 25, 9)) for x in on(sl(k), [f'call_script oso_sort_garrison {m}', me])],
          *[x for r in range(GS_ROWS) for x in on(sl(10 + r), [f'troop_get_slot :l3 {STORE} {GS_ROW_TROOP + r}', f'troop_set_slot {STORE} {GS_SEL} :l3', me])],
          *[x for i, u in enumerate((1, 5, 10, -1)) for x in on(sl(20 + i), [f'troop_set_slot {STORE} {GS_UNIT} {u}', me])],
          *on(sl(24), ['assign oso_confirm 11', me]),
          # 화면 안에서는 엔진 교환 화면이 열리지 않았다(2026-11-28 게임 내). 요청 표시를 남기고 요새 메뉴로 다시 들어가면 머리가 연다
          *on(sl(7), [f'troop_set_slot {STORE} {EXCHANGE_REQ_SLOT} 1', f'jump_to_menu {MENU}', 'presentation_set_duration 0']),
          *on(sl(8), [f'start_presentation {HQ}']),
          ELSE,
          *on(ok_s, [*pickd, 'call_script oso_dismiss :l20 :l23', 'assign oso_confirm 0', me]),
          *on(cancel_s, ['assign oso_confirm 0', me]), 'end_try']
    return load, run, ev


def p5_scripts(cfg, lim):
    """P5: 시설 정보·등급 설정·효과 값, 건설 시작·취소·완공 확인, 매일 처리(완공·훈련·의무실)."""
    fac = cfg['facilities']; refund = cfg['cancel_refund_pct']
    idx = {f: i + 1 for i, f in enumerate(FACILITIES)}
    # oso_fac_info <시설> → reg0 등급, reg1 최대, reg2 다음 비용(0일 수 있어 최대 판정에는 쓰지 않는다, P19 R5), reg3 다음 기간, reg4 선행 충족, reg5 선행 시설, reg6 선행 등급,
    # reg7 등급당 유지비
    info = ['store_script_param_1 :l0', 'assign reg0 0', 'assign reg1 0', 'assign reg2 0', 'assign reg3 0', 'assign reg4 1', 'assign reg5 0',
            'assign reg6 0', 'assign reg7 0']
    for f in FACILITIES:
        d = fac[f]; req = d.get('requires', {})
        info += ['try_begin', f'eq :l0 {idx[f]}', f'assign reg0 oso_lv_{f}', f'assign reg1 {d["max"]}', f'assign reg7 {d["upkeep_per_level"]}']
        for lv in range(d['start'] + 1, d['max'] + 1):
            info += ['try_begin', f'eq reg0 {lv - 1}', f'assign reg2 {d["cost"][str(lv)]}', f'assign reg3 {d["days"][str(lv)]}', 'end_try']
        for rf, rl in req.items():
            info += [f'assign reg5 {idx[rf]}', f'assign reg6 {rl}', 'try_begin', f'!ge oso_lv_{rf} {rl}', 'assign reg4 0', 'end_try']
        info += ['end_try']
    fset = ['store_script_param :l0 1', 'store_script_param :l1 2',
            *[x for f in FACILITIES for x in ('try_begin', f'eq :l0 {idx[f]}', f'assign oso_lv_{f} :l1', 'end_try')]]
    # oso_fac_effect <시설> <등급> → 효과 문구를 s4에(reg1~reg3 사용)
    cv = cfg['convert']
    eff = ['store_script_param :l0 1', 'store_script_param :l1 2', 'str_store_string 4 qstr_oso_fx_none']
    lim_ops = ['assign reg1 %s' % lim[0]] + [x for lv, n in enumerate(lim[1:], 2) for x in ('try_begin', f'eq :l1 {lv}', f'assign reg1 {n}', 'end_try')]
    eff += ['try_begin', f'eq :l0 {idx["barracks"]}', *lim_ops, 'str_store_string 4 qstr_oso_fx_barracks', 'end_try',
            'try_begin', f'eq :l0 {idx["training"]}', 'gt :l1 0', f'store_mul reg1 :l1 {fac["training"]["xp_per_level"]}',
            'str_store_string 4 qstr_oso_fx_training', 'end_try',
            'try_begin', f'eq :l0 {idx["school"]}', 'gt :l1 0', f'store_mul reg1 :l1 {cv["school_renown_pct"]}',
            f'store_mul reg2 :l1 {cv["school_gem_knight"]}', f'store_mul reg3 :l1 {cv["school_gem_sergeant"]}', 'str_store_string 4 qstr_oso_fx_school', 'end_try',
            'try_begin', f'eq :l0 {idx["storage"]}', 'gt :l1 0', 'assign reg1 0',
            *[x for lv in range(1, fac['storage']['max'] + 1) for x in ('try_begin', f'eq :l1 {lv}', f'assign reg1 {fac["storage"]["pages"][str(lv)]}', 'end_try')],
            'str_store_string 4 qstr_oso_fx_storage', 'end_try',
            'try_begin', f'eq :l0 {idx["stable"]}', 'gt :l1 0',
            'try_begin', 'ge :l1 2', f'assign reg1 {fac["stable"]["discount_pct_l2"]}', 'str_store_string 4 qstr_oso_fx_stable2',
            ELSE, f'gt {fac["stable"]["horse_cap_l1"]} 0', f'assign reg1 {fac["stable"]["horse_cap_l1"]}', 'str_store_string 4 qstr_oso_fx_stable',
            ELSE, 'str_store_string 4 qstr_oso_fx_stable0', 'end_try', 'end_try',
            'try_begin', f'eq :l0 {idx["armory"]}', 'gt :l1 0', 'assign reg1 0', 'try_begin', 'eq :l1 1', f'assign reg1 {fac["armory"]["cap_l1"]}',
            ELSE, 'eq :l1 2', f'assign reg1 {fac["armory"]["cap_l2"]}', 'end_try',
            'try_begin', 'gt reg1 0', 'str_store_string 4 qstr_oso_fx_armory', ELSE, 'str_store_string 4 qstr_oso_fx_armory0', 'end_try', 'end_try',
            'try_begin', f'eq :l0 {idx["supply"]}', 'gt :l1 0', 'assign reg1 :l1', f'assign reg2 {fac["supply"]["discount_pct_l2"]}', 'str_store_string 4 qstr_oso_fx_supply', 'end_try',
            'try_begin', f'eq :l0 {idx["admin"]}', 'gt :l1 0', f'store_mul reg1 :l1 {fac["admin"]["upkeep_cut_pct"]}', 'str_store_string 4 qstr_oso_fx_admin', 'end_try',
            'try_begin', f'eq :l0 {idx["infirmary"]}', 'gt :l1 0', f'store_mul reg1 :l1 {fac["infirmary"]["heal_pct_per_level"]}',
            'str_store_string 4 qstr_oso_fx_infirmary', 'end_try',
            'try_begin', f'eq :l0 {idx["command"]}', 'gt :l1 0', f'store_mul reg1 :l1 {fac["command"]["patrols_per_level"]}', f'val_min reg1 {OP_MAX}',
            'str_store_string 4 qstr_oso_fx_command', 'end_try',
            'try_begin', f'eq :l0 {idx["warhq"]}', 'gt :l1 0',
            *[x for i in range(len(CMD_RANKS)) for x in ('try_begin', f'eq :l1 {i + 1}', f'str_store_string 5 qstr_oso_rank_{i}', 'end_try')],
            'str_store_string 4 qstr_oso_fx_warhq', 'end_try',
            'try_begin', f'eq :l0 {idx["quarters"]}', 'gt :l1 0',
            *[x for j, k in enumerate(('wage_pct', 'loyalty', 'xp_pct'), 1) for x in (f'store_mul reg{j} :l1 {fac["quarters"][k]}',)],
            'str_store_string 4 qstr_oso_fx_quarters', 'end_try']
    names = lambda reg_from, s_to: [x for f in FACILITIES for x in ('try_begin', f'eq {reg_from} {idx[f]}', f'str_store_string {s_to} qstr_oso_fn_{f}', 'end_try')]  # noqa: E731
    # 건설 시작 <시설> → reg0 1 성공
    start = ['store_script_param_1 :l0', 'assign :l9 0', 'call_script oso_validate 0',
             'try_begin', 'eq reg0 0', 'eq oso_build_fac 0', 'call_script oso_fac_info :l0', '!ge reg0 reg1', 'eq reg4 1', 'ge oso_funds reg2',
             'assign :l1 reg0', 'val_add :l1 1', 'assign :l2 reg2', 'assign :l3 reg3',
             'val_sub oso_funds :l2', 'val_add oso_wk_out :l2',
             'assign oso_build_fac :l0', 'assign oso_build_lv :l1', 'assign oso_build_paid :l2',
             'store_current_hours :l4', 'store_mul :l5 :l3 24', 'val_add :l4 :l5', 'assign oso_build_done :l4',
             f'call_script oso_log {LOG_KINDS["build_start"]} :l0 :l1 :l2',
             *names(':l0', 1), 'assign reg1 :l1', 'assign reg2 :l3', 'display_message qstr_oso_fc_started 4474111', 'assign :l9 1',
             'end_try', 'assign reg0 :l9']
    cancel = ['assign :l9 0', 'try_begin', 'gt oso_build_fac 0',
              f'store_mul :l0 oso_build_paid {refund}', 'val_div :l0 100', f'store_sub :l1 {FUNDS_CAP} oso_funds', 'val_min :l0 :l1', 'val_max :l0 0', 'val_add oso_funds :l0', 'val_add oso_wk_in :l0',      # A98
              f'call_script oso_log {LOG_KINDS["build_cancel"]} oso_build_fac oso_build_lv :l0',
              'assign oso_build_fac 0', 'assign oso_build_lv 0', 'assign oso_build_paid 0', 'assign oso_build_done 0',
              'assign reg1 :l0', 'display_message qstr_oso_fc_canceled 4474111', 'assign :l9 1', 'end_try', 'assign reg0 :l9']
    check = ['try_begin', 'gt oso_build_fac 0', 'store_current_hours :l0', 'ge :l0 oso_build_done',
             'assign :l1 oso_build_fac', 'assign :l2 oso_build_lv', 'call_script oso_fac_set :l1 :l2',
             f'call_script oso_log {LOG_KINDS["build_done"]} :l1 :l2 0',
             'assign oso_build_fac 0', 'assign oso_build_lv 0', 'assign oso_build_paid 0', 'assign oso_build_done 0',
             *names(':l1', 1), 'assign reg1 :l2', 'display_message qstr_oso_fc_done 4474111', 'end_try']
    # 매일: 사용 가능(사유 0)일 때만. 지난 날 수만큼 훈련·의무실(최대 DAILY_CATCHUP일), 완공은 시각으로 한 번
    xp = fac['training']['xp_per_level']; heal = fac['infirmary']['heal_pct_per_level']
    daily = ['store_current_day :l0', 'call_script oso_validate 0',
             'try_begin', 'eq reg0 0',
             'call_script oso_build_check', 'call_script oso_patrol_check',
             'store_sub :l1 :l0 oso_last_day', f'val_clamp :l1 0 {DAILY_CATCHUP + 1}',
             'try_for_range :l2 0 :l1',
             # 이 회차의 날짜 = 오늘 - 지난 날 수 + 1 + 회차. 7의 배수 날이면 먼저 주간 정산(A38), 그 결과(정지)가 그날 효과에 바로 적용
             'store_sub :l10 :l0 :l1', 'val_add :l10 1', 'val_add :l10 :l2', f'store_mod :l11 :l10 {WEEK_DAYS}',
             'try_begin', 'eq :l11 0', 'call_script oso_settle', 'end_try',
             'try_begin', 'eq oso_suspended 0', 'gt oso_lv_training 0', 'call_script oso_train', 'end_try',
             'try_begin', 'eq oso_suspended 0', 'gt oso_lv_infirmary 0', f'store_mul :l4 oso_lv_infirmary {heal}', f'party_get_num_companion_stacks :l5 {SH}',
             'try_for_range :l6 0 :l5', f'party_stack_get_num_wounded :l7 {SH} :l6', 'gt :l7 0', f'party_stack_get_troop_id :l8 {SH} :l6',
             'store_mul :l9 :l7 :l4', 'val_div :l9 100', 'val_max :l9 1', f'party_heal_members {SH} :l8 :l9', 'end_try',
             'end_try',
             'call_script oso_auto_promote',     # P7: 학교 3등급·켜짐·정지 아님일 때만(스크립트 안에서 검사)
             'call_script oso_auto_recruit',     # P15
             'end_try',
             'end_try',
             'assign oso_last_day :l0']
    # P6 주간 정산: 유지비(행정청 할인 포함, A40)를 낼 수 있으면 내고 정지 해제, 못 내면 차감 없이 정지(A13·A41). 그 뒤 장부 넘김
    settle = ['call_script oso_upkeep', 'assign :l0 reg0',
              'try_begin', 'ge oso_funds :l0',
              'val_sub oso_funds :l0', 'val_add oso_wk_out :l0', f'call_script oso_log {LOG_KINDS["settle"]} 0 0 :l0',
              'assign reg1 :l0', 'display_message qstr_oso_st_paid 4474111',
              'try_begin', '!eq oso_suspended 0', 'display_message qstr_oso_st_resume 4474111', 'end_try',
              'assign oso_suspended 0',
              ELSE,
              f'call_script oso_log {LOG_KINDS["suspend"]} 0 0 :l0',
              'assign reg1 :l0', 'assign reg2 oso_funds', 'display_message qstr_oso_st_short 16732240',
              'assign oso_suspended 1',
              'end_try',
              # P11 순찰대 운영비(A51): 시설 유지비 뒤에. 모자라면 차감하지 않고 나가 있는 순찰대를 요새로 불러 운영비 대기(A64)
              'call_script oso_op_cost', 'assign :l1 reg0',
              'try_begin', 'gt :l1 0',
              'assign :l6 1', 'try_begin', 'ge oso_funds :l1', 'val_sub oso_funds :l1', 'val_add oso_wk_out :l1', f'call_script oso_log {LOG_KINDS["op_upkeep"]} 0 0 :l1',
              'assign reg1 :l1', 'display_message qstr_oso_op_paid 4474111',
              ELSE, 'assign :l6 0', f'call_script oso_log {LOG_KINDS["op_unpaid"]} 0 0 :l1', 'assign reg1 :l1', 'display_message qstr_oso_op_unpaid 16732240', 'end_try',
              # 못 냈으면 해산 중이 아닌 순찰대를 불러 운영비 대기로, 냈으면 부르던 순찰대를 보충 복귀로 되돌린다(A64)
              f'try_for_range :l2 0 {OP_MAX}', f'store_mul :l3 :l2 {OP_W}', f'val_add :l3 {OP_BASE}', f'troop_get_slot :l4 {STORE} :l3',
              f'val_add :l3 {F_STATE}', f'troop_get_slot :l5 {STORE} :l3',
              # P20(A92): 못 냈으면 재편성 대기(파티 없음)도 운영비 대기로
              'try_begin', 'eq :l6 0', 'eq :l4 0', f'eq :l5 {ST_WAIT}', f'troop_set_slot {STORE} :l3 {ST_UNPAID}', 'end_try',
              'gt :l4 0',
              'try_begin', 'eq :l6 0', f'!eq :l5 {ST_DISBAND}', f'troop_set_slot {STORE} :l3 {ST_RECALL}', 'call_script oso_op_set_ai :l2',
              ELSE, 'eq :l6 1', f'eq :l5 {ST_RECALL}', f'troop_set_slot {STORE} :l3 {ST_REFILL}', 'call_script oso_op_set_ai :l2', 'end_try',
              'end_try', ELSE, 'assign :l6 1', 'end_try',
              # 운영비 대기: 기본 인원의 한 주 운영비를 낼 수 있으면 재편성 대기로(먼저 풀린 순찰대 몫은 뺀다)
              'try_begin', 'eq :l6 1', 'assign :l7 oso_funds', f'try_for_range :l2 0 {OP_MAX}', f'store_mul :l3 :l2 {OP_W}', f'val_add :l3 {OP_BASE + F_STATE}',
              f'troop_slot_eq {STORE} :l3 {ST_UNPAID}', 'call_script oso_op_rcost :l2', 'ge :l7 reg0', 'val_sub :l7 reg0',
              f'troop_set_slot {STORE} :l3 {ST_WAIT}', 'end_try', 'end_try',
              *[x for k in ('in', 'wd', 'out') for x in (f'assign oso_lw_{k} oso_wk_{k}', f'assign oso_wk_{k} 0')]]
    return dict(oso_fac_info=info, oso_fac_set=fset, oso_fac_effect=eff, oso_build_start=start, oso_build_cancel=cancel,
                oso_build_check=check, oso_daily=daily, oso_settle=settle)


def p7_scripts(cfg):
    """P7: 하루 훈련(대상만, A42), 자동 승급(주둔군 원본 계열, 레벨 낮은 병종부터, A45), 마구간·보급창고 상점 열기(UIS 진입 인자)."""
    fac = cfg['facilities']; xp = fac['training']['xp_per_level']
    # 하루 훈련: 대상이 전체가 아니면 대상 아닌 병종 스택을 통째로(부상 수 포함) 임시 파티로 뺐다가 훈련 뒤 되돌린다
    def shift(src, dst, filt):
        return [f'party_get_num_companion_stacks :l5 {src}',
                'try_for_range :l6 0 :l5', 'store_sub :l7 :l5 :l6', 'val_sub :l7 1',      # 뒤 스택부터(빼도 앞 번호 불변)
                f'party_stack_get_troop_id :l8 {src} :l7', '!troop_is_hero :l8', *filt,
                f'party_stack_get_size :l10 {src} :l7', f'party_stack_get_num_wounded :l11 {src} :l7',
                f'party_remove_members {src} :l8 :l10', f'party_add_members {dst} :l8 :l10',
                'try_begin', 'gt :l11 0', f'party_wound_members {dst} :l8 :l11', 'end_try',
                'end_try']
    cls = ['assign :l12 -1', *[x for t, c in TRAIN_CLASS.items() for x in ('try_begin', f'eq oso_train_target {t}', f'assign :l12 {c}', 'end_try')]]
    # 대상 판정(병과 :l12, 최소 레벨)을 :l13에: 1 = 대상 아님. 병종 :l8
    out_ = ['assign :l13 0', 'try_begin', 'ge :l12 0', 'troop_get_class :l9 :l8', '!eq :l9 :l12', 'assign :l13 1', 'end_try',
            'try_begin', 'store_character_level :l14 :l8', '!ge :l14 oso_train_minlv', 'assign :l13 1', 'end_try']
    # 오늘 훈련비 → reg0 비용(100명당 설정값, 올림), reg1 건강한 대상 인원
    tcost = [*cls, 'assign :l0 0', f'party_get_num_companion_stacks :l5 {SH}', 'try_for_range :l6 0 :l5', f'party_stack_get_troop_id :l8 {SH} :l6', '!troop_is_hero :l8',
             *out_, 'eq :l13 0', f'party_stack_get_size :l10 {SH} :l6', f'party_stack_get_num_wounded :l11 {SH} :l6', 'val_add :l0 :l10', 'val_sub :l0 :l11', 'end_try',
             f'store_mul :l1 :l0 {fac["training"]["fee_per_100"]}', 'val_add :l1 99', 'val_div :l1 100', 'assign reg0 :l1', 'assign reg1 :l0']
    # P16(A85) 훈련 담당자 → reg0 경험치 보너스 %, reg1 훈련 스킬, reg2 1 = 부대에 있음
    trainer = ['assign :l0 oso_tr_npc', 'assign :l1 0', 'assign :l2 0', 'assign :l3 0', 'try_begin', 'gt :l0 0', 'party_get_num_companion_stacks :l4 p_main_party',
               'try_for_range :l5 0 :l4', 'party_stack_get_troop_id :l6 p_main_party :l5', 'eq :l6 :l0', 'assign :l3 1', 'end_try',
               'eq :l3 1', f'store_skill_level :l1 {cfg["_trainer"]} :l0', f'store_mul :l2 :l1 {fac["training"]["npc_pct"]}', 'end_try',
               'assign reg0 :l2', 'assign reg1 :l1', 'assign reg2 :l3']
    train = ['call_script oso_train_cost', 'assign :l20 reg0', f'store_mul :l0 oso_lv_training {xp}',
             'call_script oso_trainer', 'val_add reg0 100', 'val_mul :l0 reg0', 'val_div :l0 100', *cls, 'assign :l21 0',
             'try_begin', '!ge oso_funds :l20', 'assign reg1 :l20', 'display_message qstr_oso_tr_nofee 16732240',      # 모자라면 차감도 훈련도 없음
             ELSE, 'val_sub oso_funds :l20', 'val_add oso_wk_out :l20',
             'try_begin', 'ge :l12 0', 'assign :l21 1', ELSE, 'gt oso_train_minlv 0', 'assign :l21 1', 'end_try',
             'try_begin', 'eq :l21 1', f'party_clear {TEMP_PARTY}',
             *shift(SH, TEMP_PARTY, [*out_, 'eq :l13 1']), 'end_try',
             f'party_upgrade_with_xp {SH} :l0 0',
             'try_begin', 'eq :l21 1', *shift(TEMP_PARTY, SH, []), f'party_clear {TEMP_PARTY}', 'end_try', 'end_try']
    # 자동 승급: 1차로 단계마다 인원을 정하고(아침 건강 인원 기준, 같은 아래 병종의 앞 단계 몫을 뺌), 2차로 실행 → 하루에 두 단계 오르지 않음
    ap = ['try_begin', 'eq oso_ap_on 1', 'eq oso_suspended 0', 'ge oso_lv_school 3', 'call_script oso_validate 0', 'eq reg0 0',
          'call_script oso_lines reg1', f'troop_get_slot :l0 {STORE} {LINE_SLOT}',
          'assign :l1 oso_ap_day', 'assign :l2 oso_ap_cap', 'val_min :l2 oso_funds', 'assign :l3 0', 'assign :l4 0',
          'try_for_range :l5 0 :l0', 'store_sub :l6 :l0 :l5', 'val_sub :l6 1',          # 표는 아래 병종 레벨 높은 순 → 뒤부터 = 낮은 순
          f'store_add :l7 :l6 {AP_PLAN_SLOT}', f'troop_set_slot {STORE} :l7 0',
          'store_mul :l8 :l6 2', f'val_add :l8 {LINE_SLOT + 1}', f'troop_get_slot :l9 {STORE} :l8', 'val_add :l8 1', f'troop_get_slot :l10 {STORE} :l8',
          '!eq :l9 oso_ap_excl',
          # 결과 병종 레벨 > 최대 레벨(0이면 제한 없음)이면 건너뜀
          'try_begin', 'gt oso_ap_maxlv 0', 'store_character_level :l11 :l10', 'gt :l11 oso_ap_maxlv', ELSE, 'assign :l11 -1', 'end_try',
          'eq :l11 -1',
          f'call_script oso_healthy {SH} :l9', 'assign :l12 reg0',
          # 같은 아래 병종을 쓰는 이미 정한 단계(분기)의 몫을 뺀다
          'try_for_range :l13 :l6 :l0', 'gt :l13 :l6', 'store_mul :l14 :l13 2', f'val_add :l14 {LINE_SLOT + 1}',
          f'troop_get_slot :l15 {STORE} :l14', 'eq :l15 :l9', f'store_add :l14 :l13 {AP_PLAN_SLOT}', f'troop_get_slot :l15 {STORE} :l14',
          'val_sub :l12 :l15', 'end_try',
          'call_script oso_upgrade_cost :l9', 'assign :l16 reg0',
          'store_sub :l17 :l1 :l3', 'val_min :l12 :l17',
          'try_begin', 'gt :l16 0', 'store_sub :l17 :l2 :l4', 'store_div :l17 :l17 :l16', 'val_min :l12 :l17', 'end_try',
          'gt :l12 0', f'troop_set_slot {STORE} :l7 :l12', 'val_add :l3 :l12', 'store_mul :l17 :l12 :l16', 'val_add :l4 :l17',
          'end_try',
          'try_begin', 'gt :l3 0',
          'try_for_range :l5 0 :l0', 'store_sub :l6 :l0 :l5', 'val_sub :l6 1',
          f'store_add :l7 :l6 {AP_PLAN_SLOT}', f'troop_get_slot :l12 {STORE} :l7', 'gt :l12 0',
          'store_mul :l8 :l6 2', f'val_add :l8 {LINE_SLOT + 1}', f'troop_get_slot :l9 {STORE} :l8', 'val_add :l8 1', f'troop_get_slot :l10 {STORE} :l8',
          'call_script oso_upgrade_cost :l9', 'store_mul :l17 :l12 reg0',
          f'call_script oso_move {SH} :l9 :l10 :l12', f'call_script oso_log {LOG_KINDS["auto_promote"]} :l10 :l12 :l17',
          'end_try',
          'val_sub oso_funds :l4', 'val_add oso_wk_out :l4',
          'assign reg1 :l3', 'assign reg2 :l4', 'display_message qstr_oso_ap_done 4474111',
          'end_try', 'end_try']
    # 상점 열기 <시설 번호 5 마구간·6 보급창고> → reg0 = 0 열림, 1 등급 없음, 2 정지, 3 UIS 없음. s0 = 시설 이름
    idx = {f: i + 1 for i, f in enumerate(FACILITIES)}
    shop = ['store_script_param_1 :l0', 'assign reg0 3']
    for f in SHOP_LOCK:
        disc = fac[f].get('discount_pct_l2', 0)
        cap = ['try_begin', 'eq :l1 1', f'assign :l4 {fac[f]["horse_cap_l1"]}', 'end_try'] if f == 'stable' else [x for n in (1, 2) for x in ('try_begin', f'eq :l1 {n}', f'assign :l4 {fac[f]["cap_l%d" % n]}', 'end_try')] if f == 'armory' else []      # P16(A81) 1등급 말 값 상한
        shop += ['try_begin', f'eq :l0 {idx[f]}', f'str_store_string 0 qstr_oso_fn_{f}', f'assign :l1 oso_lv_{f}', f'assign :l2 {SHOP_LOCK[f]}',
                 'assign :l3 0', 'try_begin', 'ge :l1 2', f'assign :l3 {disc}', 'end_try', 'assign :l4 0', *cap, 'end_try']
    shop += ['try_begin', 'eq :l1 0', 'assign reg0 1', ELSE, '!eq oso_suspended 0', 'assign reg0 2',
             ELSE, '@UIS_OPEN', 'assign reg0 0', 'end_try']
    # 창고 쪽 수 → reg0(창고 등급별 설정값, 0등급이면 0)
    st = fac['storage']
    pages = ['assign reg0 0', *[x for lv in range(1, st['max'] + 1) for x in ('try_begin', f'eq oso_lv_storage {lv}', f'assign reg0 {st["pages"][str(lv)]}', 'end_try')]]
    # P15 자동 보충(A78): 하사관을 자금으로 주둔군에. 순찰대 보충(1시간 판단)을 먼저 하고, 목표·쓰는 주둔 한도·하루 최대·남겨 둘 자금 안에서
    ar = ['try_begin', 'eq oso_ar_on 1', 'eq oso_suspended 0', 'call_script oso_validate 0', 'eq reg0 0', 'assign :l1 reg2', 'call_script oso_op_tick',
          'call_script oso_troop_wage :l1', f'store_mul :l2 reg0 {cfg["recruit"]["wage_mul_sergeant"]}',
          'call_script oso_garrison_limit', 'assign :l3 reg0', 'val_min :l3 oso_ar_target', f'party_get_num_companions :l4 {SH}', 'val_sub :l3 :l4', 'val_min :l3 oso_ar_day',
          'store_sub :l5 oso_funds oso_ar_min', 'val_max :l5 0', 'try_begin', 'gt :l2 0', 'store_div :l6 :l5 :l2', 'val_min :l3 :l6', 'end_try',
          'gt :l3 0', 'store_mul :l7 :l3 :l2', 'val_sub oso_funds :l7', 'val_add oso_wk_out :l7', f'party_add_members {SH} :l1 :l3',
          f'call_script oso_log {LOG_KINDS["auto_recruit"]} :l1 :l3 :l7',
          'str_store_troop_name 1 :l1', 'assign reg1 :l3', 'assign reg2 :l7', 'display_message qstr_oso_ar_done 4474111', 'end_try']
    return dict(oso_trainer=trainer, oso_auto_recruit=ar, oso_train_cost=tcost, oso_train=train, oso_auto_promote=ap, oso_open_shop=shop, oso_storage_pages=pages)


def p7_presentations(cfg, mesh, text, place, keep):
    """훈련 화면(슬롯 400~425): 훈련장 상태, 훈련 대상 4개, 자동 승급 설정(학교 3등급). 창고 화면(430~445): 쪽별 빈칸·열기."""
    reset, head, tbutton, gbutton, panel, on, ptext = ui_kit(mesh, text, place, keep)
    row, num, on_num = ui_ext(mesh, text, place, keep)
    xp = cfg['facilities']['training']['xp_per_level']
    U_ = TR_UI - UI_SLOT; sl = lambda k: U_ + k  # noqa: E731
    me = f'start_presentation {TRAINING}'
    red = 'overlay_set_color reg20 %d' % 0xAA2200
    tr = [*head('tr_title'), *reset([sl(k) for k in range(0, 26)]),
          'try_begin', 'gt oso_lv_training 0', 'assign reg1 oso_lv_training', f'store_mul reg2 oso_lv_training {xp}', *text('tr_level', 60, 590),
          ELSE, *text('tr_none', 60, 590), 'end_try',
          'try_begin', '!eq oso_suspended 0', *text('tr_susp', 500, 640), red, 'end_try',
          'try_begin', 'eq oso_suspended 0', 'gt oso_lv_training 0', 'call_script oso_train_cost', 'assign reg2 reg0', *text('tr_fee', 60, 555), *keep(sl(11)), 'end_try',   # P19(R10)
          *text('tr_minlv', 60, 480), *num(0, 64, 440, 480, sl(10), 'oso_train_minlv'),
          *text('tr_target', 60, 520),
          *[x for t in range(4) for x in (*tbutton(f'tr_t{t}', 240 + 120 * t, 520, sl(t)),
                                          'try_begin', f'eq oso_train_target {t}', red, 'end_try')],
          'try_begin', '!ge oso_lv_school 3', 'assign reg1 oso_lv_school', *text('ap_locked', 60, 440),
          ELSE, *text('ap_head', 60, 440),
          'try_begin', 'eq oso_ap_on 1', *tbutton('ap_on', 60, 400, sl(4)), red, ELSE, *tbutton('ap_off', 60, 400, sl(4)), 'end_try',
          *text('ap_day', 60, 360), *num(0, 1001, 440, 360, sl(5), 'oso_ap_day'),
          *text('ap_cap', 60, 320), *num(0, 1000001, 440, 320, sl(6), 'oso_ap_cap'),
          'assign reg1 oso_ap_cap', *text('ap_cap_now', 560, 320), *keep(sl(13)),
          *text('ap_maxlv', 60, 280), *num(0, 100, 440, 280, sl(7), 'oso_ap_maxlv'),
          'str_store_string 1 qstr_oso_ap_excl_none', 'try_begin', 'gt oso_ap_excl 0', 'str_store_troop_name 1 oso_ap_excl', 'end_try',
          *text('ap_excl', 60, 240), *tbutton('ap_excl_next', 620, 240, sl(8)),
          'end_try',
          'call_script oso_trainer', 'assign reg3 reg0', 'assign :l30 reg2', 'assign reg2 reg3',
          'try_begin', 'eq oso_tr_npc 0', *text('tr_npc0', 60, 195), ELSE, 'str_store_troop_name 1 oso_tr_npc', 'try_begin', 'eq :l30 1', *text('tr_npc', 60, 195),
          ELSE, *text('tr_npcx', 60, 195), 'end_try', 'end_try', *tbutton('ap_excl_next', 760, 195, sl(12)),
          *gbutton('to_hq', 500, 24, sl(9))]
    tr_run = ['try_begin', 'key_clicked 1', f'start_presentation {HQ}', 'end_try']
    # 제외 병종 바꾸기: 원본 계열 단계의 아래 병종을 차례로(같은 병종은 건너뜀), 끝 다음은 없음
    nxt = ['call_script oso_validate 0', 'call_script oso_lines reg1', f'troop_get_slot :l3 {STORE} {LINE_SLOT}',
           'assign :l4 -1', 'try_for_range :l5 0 :l3', 'eq :l4 -1', 'store_mul :l6 :l5 2', f'val_add :l6 {LINE_SLOT + 1}',
           f'troop_get_slot :l7 {STORE} :l6', 'eq :l7 oso_ap_excl', 'assign :l4 :l5', 'end_try',
           'assign :l8 0', 'store_add :l9 :l4 1', 'try_for_range :l5 :l9 :l3', 'eq :l8 0', 'store_mul :l6 :l5 2', f'val_add :l6 {LINE_SLOT + 1}',
           f'troop_get_slot :l7 {STORE} :l6', '!eq :l7 oso_ap_excl', 'assign :l8 :l7', 'end_try', 'assign oso_ap_excl :l8']
    # 담당자 바꾸기: 부대의 동료를 차례로, 끝 다음은 없음
    nxt_npc = ['party_get_num_companion_stacks :l3 p_main_party', 'assign :l4 -1',
               'try_for_range :l5 0 :l3', 'party_stack_get_troop_id :l6 p_main_party :l5', 'gt oso_tr_npc 0', 'eq :l6 oso_tr_npc', 'assign :l4 :l5', 'end_try',
               'assign :l7 0', 'try_for_range :l5 0 :l3', 'gt :l5 :l4', 'eq :l7 0', 'party_stack_get_troop_id :l6 p_main_party :l5', 'troop_is_hero :l6', '!eq :l6 trp_player',
               f'troop_slot_eq :l6 {OCC_SLOT} {OCC_COMPANION}', 'assign :l7 :l6', 'end_try', 'assign oso_tr_npc :l7']
    tr_ev = ['store_trigger_param_1 :l0', 'store_trigger_param_2 :l1', *on(sl(12), [*nxt_npc, me]),
             *[x for t in range(4) for x in on(sl(t), [f'assign oso_train_target {t}', me])],
             *on(sl(4), ['store_sub oso_ap_on 1 oso_ap_on', 'val_clamp oso_ap_on 0 2', me]),
             *on(sl(5), ['assign oso_ap_day :l1', 'val_clamp oso_ap_day 0 1001']),
             *on_num(sl(6), 0, 1000001, 'oso_ap_cap', ['assign oso_ap_cap :l1', 'val_clamp oso_ap_cap 0 1000001', 'assign reg1 oso_ap_cap', 'str_store_string 1 qstr_oso_ap_cap_now',
                         f'troop_get_slot :l6 {STORE} {UI_SLOT + sl(13)}', 'overlay_set_text :l6 1']),
             *on(sl(7), ['assign oso_ap_maxlv :l1', 'val_clamp oso_ap_maxlv 0 100']),
             *on(sl(8), [*nxt, me]),
             *on(sl(10), ['assign oso_train_minlv :l1', 'val_clamp oso_train_minlv 0 64', 'call_script oso_train_cost', 'assign reg2 reg0',
                              'str_store_string 1 qstr_oso_tr_fee', f'troop_get_slot :l6 {STORE} {UI_SLOT + sl(11)}', '!eq :l6 -1', 'overlay_set_text :l6 1']),
             *on(sl(9), [f'start_presentation {HQ}'])]
    # 창고
    V = ST_UI - UI_SLOT; sv = lambda k: V + k  # noqa: E731
    n_pages = len(STORES)
    st = [*head('sto_title'), *reset([sv(k) for k in range(0, 16)]), 'call_script oso_storage_pages', 'assign :l9 reg0',
          'try_begin', 'gt oso_lv_storage 0', 'assign reg1 oso_lv_storage', 'assign reg2 :l9', *text('sto_level', 60, 600),
          ELSE, *text('sto_none', 60, 600), 'end_try']
    for k in range(1, n_pages + 1):
        y = 560 - ROW_P * (k - 1)
        st += ['try_begin', f'ge :l9 {k}', f'assign reg1 {k}',
               f'store_free_inventory_capacity reg2 {STORES[k - 1]}', f'troop_get_inventory_capacity reg3 {STORES[k - 1]}',
               f'val_sub reg3 {EQUIP_SLOTS}',    # 용량에 장비 칸 10개가 들어 있다(2026-11-28 게임 내: 빈 창고 96 / 106)
               *text('sto_row', 60, y), f'assign reg1 {k}', *tbutton('sto_open', 520, y, sv(k)), 'end_try']
    st += ['try_begin', 'gt oso_lv_storage 0', *text('sto_note', 60, 130), *gbutton('sto_stock', 300, 24, sv(14)), 'end_try', *gbutton('to_hq', 700, 24, sv(15))]
    st_run = ['try_begin', 'key_clicked 1', f'start_presentation {HQ}', 'end_try']
    st_ev = ['store_trigger_param_1 :l0',
             *[x for k in range(1, n_pages + 1) for x in on(sv(k), [f'troop_set_slot {STORE} {LOOT_REQ_SLOT} {k}', f'jump_to_menu {MENU}',
                                                                      'presentation_set_duration 0'])],
             *on(sv(14), ['assign oso_confirm 0', f'start_presentation {STOCK}']), *on(sv(15), [f'start_presentation {HQ}'])]
    return (tr, tr_run, tr_ev), (st, st_run, st_ev)


def p17_scripts(cfg):
    """P17 창고 재고(A87): 분류·판매가·집계·일괄 판매·일괄 넣기. 쓸 수 있는 창고 쪽만 다룬다."""
    pct = cfg['facilities']['storage']['sell_pct']
    import imods as IM
    # <아이템> → reg0 분류, reg1 1 = 넣을 수 있음, reg2 1 = 팔 수 있음
    cls = ['store_script_param_1 :l0', 'item_get_type :l1 :l0', 'assign :l2 4',
           *[x for c, ts in enumerate(STOCK_TYPES) for t in ts for x in ('try_begin', f'eq :l1 {t}', f'assign :l2 {c}', 'end_try')],
           'try_begin', 'eq :l1 11', f'item_has_property :l0 {UIS.ITP_FOOD}', 'assign :l2 3', 'end_try',
           'assign :l3 0', 'try_begin', f'!eq :l0 {GEM}', f'!eq :l0 {POUCH}', 'store_item_value :l4 :l0', 'gt :l4 0', 'assign :l3 1', 'end_try',
           'assign :l5 :l3', 'try_begin', f'item_has_property :l0 {UIS.ITP_UNIQUE}', 'assign :l5 0', 'end_try',
           'assign reg0 :l2', 'assign reg1 :l3', 'assign reg2 :l5']
    # <병종> <칸> → reg0 판매가(접두사 배율, 줄어든 식량·화살은 남은 만큼)
    price = ['store_script_param :l0 1', 'store_script_param :l1 2', 'troop_get_inventory_slot :l2 :l0 :l1', 'troop_get_inventory_slot_modifier :l3 :l0 :l1',
             'store_item_value :l4 :l2', 'assign :l5 100', *[x for i, (_, _, p_, _) in enumerate(IM.IMODS) if p_ != 100 for x in ('try_begin', f'eq :l3 {i}', f'assign :l5 {p_}', 'end_try')],
             'val_mul :l4 :l5', 'val_div :l4 100', f'val_mul :l4 {pct}', 'val_div :l4 100',
             'troop_inventory_slot_get_item_max_amount :l6 :l0 :l1', 'try_begin', 'gt :l6 1', 'troop_inventory_slot_get_item_amount :l7 :l0 :l1', '!ge :l7 :l6',
             'val_mul :l4 :l7', 'val_div :l4 :l6', 'end_try', 'assign reg0 :l4']
    pages = ['call_script oso_storage_pages', f'store_add :l20 {STORE} reg0']
    each = lambda body: [f'try_for_range :l21 {STORE} :l20', 'troop_get_inventory_capacity :l22 :l21', f'try_for_range :l23 {EQUIP_SLOTS} :l22',  # noqa: E731
                         'troop_get_inventory_slot :l24 :l21 :l23', 'gt :l24 0', *body, 'end_try', 'end_try']
    add = lambda k, v: [f'store_add :l26 :l25 {STOCK_N + k}', f'troop_get_slot :l27 {STORE} :l26', f'val_add :l27 {v}', f'troop_set_slot {STORE} :l26 :l27']  # noqa: E731
    count = [*[f'troop_set_slot {STORE} {STOCK_N + i} 0' for i in range(3 * len(STOCK_NAMES))], *pages,
             *each(['call_script oso_stock_class :l24', 'assign :l28 reg2', 'store_mul :l25 reg0 3', *add(0, 1),
                    'try_begin', 'eq :l28 1', *add(1, 1), 'call_script oso_stock_price :l21 :l23', *add(2, 'reg0'), 'end_try'])]
    name = lambda v: [x for i in range(len(STOCK_NAMES)) for x in ('try_begin', f'eq {v} {i}', f'str_store_string 1 qstr_oso_stk_{i}', 'end_try')]  # noqa: E731
    # <분류> → reg0 판 개수, reg1 판매가
    # 먼저 세기만 하고, 자금 상한까지 남은 몫이 판매가 합 이상일 때만 지운다(P19 R6)
    mine = ['call_script oso_stock_class :l24', 'eq reg0 :l0', 'eq reg2 1']
    sell = ['store_script_param_1 :l0', 'assign :l1 0', 'assign :l2 0', 'call_script oso_validate 0', 'try_begin', 'eq reg0 0', *pages,
            *each([*mine, 'call_script oso_stock_price :l21 :l23', 'val_add :l2 reg0', 'val_add :l1 1']), 'end_try',
            'try_begin', 'gt :l1 0', f'store_sub :l3 {FUNDS_CAP} oso_funds', 'try_begin', 'ge :l3 :l2',
            *each([*mine, 'troop_set_inventory_slot :l21 :l23 -1']), 'val_add oso_funds :l2', 'val_add oso_wk_in :l2',
            f'call_script oso_log {LOG_KINDS["sell"]} 0 :l1 :l2', *name(':l0'), 'assign reg1 :l1', 'assign reg2 :l2', 'display_message qstr_oso_stk_sold 4474111',
            ELSE, 'assign :l1 0', 'assign :l2 0', 'display_message qstr_oso_stk_cap 16732240', 'end_try', 'end_try',
            'assign reg0 :l1', 'assign reg1 :l2']
    # <분류>: 플레이어 소지품(장비 칸 제외)의 같은 분류를 창고 빈칸으로(접두사·남은 양 그대로) → reg0 옮긴 개수, reg1 못 옮긴 개수
    put_ = ['store_script_param_1 :l0', 'assign :l1 0', 'assign :l2 0', 'assign :l11 0', 'call_script oso_validate 0', 'try_begin', 'eq reg0 0', 'assign :l11 1', *pages,
            'troop_get_inventory_capacity :l3 trp_player', f'try_for_range :l4 {EQUIP_SLOTS} :l3', 'troop_get_inventory_slot :l5 trp_player :l4', 'gt :l5 0',
            'call_script oso_stock_class :l5', 'eq reg0 :l0', 'eq reg1 1',
            'troop_get_inventory_slot_modifier :l6 trp_player :l4', 'troop_inventory_slot_get_item_max_amount :l7 trp_player :l4', 'assign :l8 0',
            'try_begin', 'gt :l7 1', 'troop_inventory_slot_get_item_amount :l8 trp_player :l4', 'end_try', 'assign :l9 0',
            f'try_for_range :l21 {STORE} :l20', 'eq :l9 0', 'store_free_inventory_capacity :l10 :l21', 'gt :l10 0', 'troop_get_inventory_capacity :l22 :l21',
            f'try_for_range :l23 {EQUIP_SLOTS} :l22', 'eq :l9 0', 'troop_get_inventory_slot :l24 :l21 :l23', '!gt :l24 0',
            'troop_set_inventory_slot :l21 :l23 :l5', 'troop_set_inventory_slot_modifier :l21 :l23 :l6',
            'try_begin', 'gt :l7 1', 'troop_inventory_slot_set_item_amount :l21 :l23 :l8', 'end_try', 'assign :l9 1', 'end_try', 'end_try',
            'try_begin', 'eq :l9 1', 'troop_set_inventory_slot trp_player :l4 -1', 'val_add :l1 1', ELSE, 'val_add :l2 1', 'end_try', 'end_try', 'end_try',
            *name(':l0'), 'try_begin', 'gt :l1 0', 'assign reg1 :l1', 'display_message qstr_oso_stk_moved 4474111', 'end_try',
            'try_begin', 'gt :l2 0', 'assign reg1 :l2', 'display_message qstr_oso_stk_full 16732240',
            ELSE, 'eq :l11 1', 'eq :l1 0', 'display_message qstr_oso_stk_none 16732240', 'end_try', 'assign reg0 :l1', 'assign reg1 :l2']
    return dict(oso_stock_class=cls, oso_stock_price=price, oso_stock_count=count, oso_stock_sell=sell, oso_stock_put=put_)


def p17_presentation(cfg, mesh, text, place, keep):
    """창고 재고 화면(910~925): 분류 5줄(개수·팔 수 있는 것·판매가) + 넣기·팔기, 판매 확인 패널."""
    reset, head, tbutton, gbutton, panel, on, ptext = ui_kit(mesh, text, place, keep)
    row, num, on_num = ui_ext(mesh, text, place, keep)
    ok_s, cancel_s = CONFIRM_SLOTS
    U_, n, me = STOCK_UI - UI_SLOT, len(STOCK_NAMES), f'start_presentation {STOCK}'
    get = lambda c, k, dst: f'troop_get_slot {dst} {STORE} {STOCK_N + 3 * c + k}'  # noqa: E731
    ld = [*head('stk_title'), *reset([U_ + k for k in range(16)] + [ok_s, cancel_s]), 'call_script oso_stock_count', 'try_begin', 'eq oso_confirm 0']
    for c in range(n):
        y = 560 - 50 * c
        ld += [f'str_store_string 1 qstr_oso_stk_{c}', get(c, 0, 'reg1'), get(c, 1, 'reg2'), get(c, 2, 'reg3'), 'assign :l30 reg2', *text('stk_row', 60, y),
               *tbutton('stk_put', 700, y, U_ + c), 'try_begin', 'gt :l30 0', *tbutton('stk_sell', 820, y, U_ + 5 + c), 'end_try']
    ld += [f'assign reg1 {cfg["facilities"]["storage"]["sell_pct"]}', *text('stk_note', 60, 280), *text('stk_note2', 60, 245),
           *gbutton('sto_title', 300, 24, U_ + 10), *gbutton('to_hq', 700, 24, U_ + 11), ELSE, 'eq oso_confirm 13', f'troop_get_slot :l31 {STORE} {STOCK_SEL}',
           *panel([x for c in range(n) for x in ('try_begin', f'eq :l31 {c}', f'str_store_string 1 qstr_oso_stk_{c}', get(c, 1, 'reg1'), get(c, 2, 'reg2'), 'end_try')] + ptext('stk_cf')),
           'end_try']
    rn = ['try_begin', 'key_clicked 1', 'try_begin', 'gt oso_confirm 0', 'assign oso_confirm 0', me, ELSE, f'start_presentation {STORAGE}', 'end_try', 'end_try']
    ev = ['store_trigger_param_1 :l0', 'try_begin', 'eq oso_confirm 0',
          *[x for c in range(n) for x in (*on(U_ + c, [f'call_script oso_stock_put {c}', me]), *on(U_ + 5 + c, [f'troop_set_slot {STORE} {STOCK_SEL} {c}', 'assign oso_confirm 13', me]))],
          *on(U_ + 10, [f'start_presentation {STORAGE}']), *on(U_ + 11, [f'start_presentation {HQ}']), ELSE,
          *on(ok_s, [f'troop_get_slot :l3 {STORE} {STOCK_SEL}', 'call_script oso_stock_sell :l3', 'assign oso_confirm 0', me]),
          *on(cancel_s, ['assign oso_confirm 0', me]), 'end_try']
    return ld, rn, ev


def p8_scripts(cfg):
    """P8: 순찰대 목록, 귀환(원본 트리거에서 빼고 요새로), 해산(포로는 요새로, 병력 제거, A19), 귀환한 순찰대 도착 확인."""
    T_ = PATROL_TARGET_SLOT
    lst = ['assign :l0 0', *[f'troop_set_slot {STORE} {PATROL_LIST_SLOT + k} -1' for k in range(cfg['patrol_max'])],
           'try_for_parties :l1', f'!ge :l0 {cfg["patrol_max"]}', 'party_is_active :l1', 'party_get_template_id :l2 :l1', f'eq :l2 {PATROL_PT}',
           f'store_add :l3 :l0 {PATROL_LIST_SLOT}', f'troop_set_slot {STORE} :l3 :l1', 'val_add :l0 1', 'end_try', 'assign reg0 :l0']
    ret = ['store_script_param_1 :l0', 'try_begin', 'party_is_active :l0', f'party_slot_ge :l0 {T_} 1',
           f'party_set_slot :l0 {T_} 0', f'party_set_ai_behavior :l0 {AI_TRAVEL_TO_PARTY}', f'party_set_ai_object :l0 {SH}',
           'party_get_num_companions :l1 :l0', f'call_script oso_log {LOG_KINDS["patrol_return"]} 0 :l1 0',
           'str_store_party_name 1 :l0', 'display_message qstr_oso_pt_returned 4474111', 'end_try']
    dis = ['store_script_param_1 :l0', 'try_begin', 'party_is_active :l0',
           'party_get_num_companions :l1 :l0', 'assign :l2 0', 'party_get_num_prisoner_stacks :l3 :l0',
           'try_for_range :l4 0 :l3', 'store_sub :l5 :l3 :l4', 'val_sub :l5 1',
           'party_prisoner_stack_get_troop_id :l6 :l0 :l5', 'party_prisoner_stack_get_size :l7 :l0 :l5', 'gt :l7 0',
           'party_remove_prisoners :l0 :l6 :l7', f'party_add_prisoners {SH} :l6 :l7', 'val_add :l2 :l7', 'end_try',
           f'call_script oso_log {LOG_KINDS["patrol_disband"]} 0 :l1 :l2',
           'str_store_party_name 1 :l0', 'assign reg1 :l2', 'display_message qstr_oso_pt_disbanded 4474111',
           'remove_party :l0', 'end_try']
    chk = ['call_script oso_patrol_list', 'assign :l0 reg0',
           'try_for_range :l1 0 :l0', f'store_add :l2 :l1 {PATROL_LIST_SLOT}', f'troop_get_slot :l3 {STORE} :l2',
           f'party_slot_eq :l3 {T_} 0', f'store_distance_to_party_from_party :l4 :l3 {SH}', f'!ge :l4 {PATROL_ARRIVE_DIST}',
           'call_script oso_patrol_disband :l3', 'end_try']
    return dict(oso_patrol_list=lst, oso_patrol_return=ret, oso_patrol_disband=dis, oso_patrol_check=chk)


def p8_presentation(cfg, mesh, text, place, keep):
    """순찰대 화면(슬롯 450~465): 개수·관리인 안내, 순찰대 줄(병력·포로·상태) + 귀환·해산, 해산 확인 패널, 본부로."""
    reset, head, tbutton, gbutton, panel, on, ptext = ui_kit(mesh, text, place, keep)
    row, num, on_num = ui_ext(mesh, text, place, keep)
    ok_s, cancel_s = CONFIRM_SLOTS
    U_ = PT_UI - UI_SLOT
    sl = lambda k: U_ + k  # noqa: E731
    me = f'start_presentation {PATROL}'
    n = cfg['patrol_max']
    ld = [*head('pt_title'), *reset([sl(k) for k in range(0, 16)] + [ok_s, cancel_s]),
          'call_script oso_patrol_check', 'call_script oso_patrol_list', 'assign :l1 reg0',
          'assign reg1 :l1', f'assign reg2 {n}', *text('pt_count', 60, 590),
          'try_begin', 'eq oso_confirm 0',
          'try_begin', 'eq :l1 0', *text('pt_none', 60, 540), 'end_try']
    for k in range(n):
        y = 540 - 60 * k
        ld += ['try_begin', f'gt :l1 {k}', f'troop_get_slot :l5 {STORE} {PATROL_LIST_SLOT + k}',
               'str_store_party_name 1 :l5', 'party_get_num_companions reg1 :l5', 'party_get_num_prisoners reg2 :l5',
               f'party_get_slot :l6 :l5 {PATROL_TARGET_SLOT}', 'get_party_ai_behavior :l7 :l5',
               'try_begin', 'eq :l6 0', 'str_store_string 2 qstr_oso_pt_st_return',
               ELSE, 'str_store_party_name 3 :l6',
               'try_begin', f'eq :l7 {AI_PATROL_PARTY}', 'str_store_string 2 qstr_oso_pt_st_patrol', ELSE, 'str_store_string 2 qstr_oso_pt_st_back', 'end_try',
               'end_try',
               *text('pt_row', 60, y),
               'try_begin', 'gt :l6 0', *tbutton('pt_return', 760, y, sl(1 + k)), 'end_try',
               *tbutton('pt_disband', 860, y, sl(4 + k)), 'end_try']
    ld += [*text('pt_note', 60, 340), *gbutton('to_hq', 500, 24, sl(10)),
           ELSE, 'eq oso_confirm 9',
           f'troop_get_slot :l5 {STORE} {PATROL_SEL_SLOT}',
           *panel(['str_store_party_name 1 :l5', 'party_get_num_companions reg1 :l5', 'party_get_num_prisoners reg2 :l5', *ptext('pt_cf_disband')]),
           'end_try']
    rn = ['try_begin', 'key_clicked 1',
          'try_begin', 'gt oso_confirm 0', 'assign oso_confirm 0', me, ELSE, f'start_presentation {HQ}', 'end_try', 'end_try']
    ev = ['store_trigger_param_1 :l0',
          'try_begin', 'eq oso_confirm 0',
          *[x for k in range(n) for x in on(sl(1 + k), [f'troop_get_slot :l3 {STORE} {PATROL_LIST_SLOT + k}', 'call_script oso_patrol_return :l3', me])],
          *[x for k in range(n) for x in on(sl(4 + k), [f'troop_get_slot :l3 {STORE} {PATROL_LIST_SLOT + k}',
                                                        f'troop_set_slot {STORE} {PATROL_SEL_SLOT} :l3', 'assign oso_confirm 9', me])],
          *on(sl(10), [f'start_presentation {HQ}']),
          ELSE,
          *on(ok_s, [f'troop_get_slot :l3 {STORE} {PATROL_SEL_SLOT}', 'call_script oso_patrol_disband :l3', 'assign oso_confirm 0', me]),
          *on(cancel_s, ['assign oso_confirm 0', me]),
          'end_try']
    return ld, rn, ev


def alive(q, t):
    """우리 순찰대인지: 사라진 파티 번호를 다른 부대가 다시 쓸 수 있어 틀까지 본다."""
    return [f'party_is_active {q}', f'party_get_template_id {t} {q}', f'eq {t} {OP_PT}']


def p11_scripts(cfg):
    """P11 기사단 순찰대: 병력 이동(건강만/전부), 허용 수, 기본 설정, 편성(주둔군에서, A50·A54), 행동 지정, 목표 찾기(임무 1~3),
    도착 처리(포로 인계·보충 A57 / 해산), 1시간 판단(전멸·자동 복귀 A56·목표, P14), 주간 운영비(A51)."""
    cm, op = cfg['facilities']['command'], cfg['order_patrol']
    base = lambda k, dst: [f'store_mul {dst} {k} {OP_W}', f'val_add {dst} {OP_BASE}']  # noqa: E731
    get = lambda b, f_, dst: [f'store_add {dst} {b} {f_}', f'troop_get_slot {dst} {STORE} {dst}']  # noqa: E731
    put = lambda b, f_, val, tmp: [f'store_add {tmp} {b} {f_}', f'troop_set_slot {STORE} {tmp} {val}']  # noqa: E731
    rs = lambda k, dst: [f'store_mul {dst} {k} {RS_W}', f'val_add {dst} {RS_BASE}']  # noqa: E731
    # 기본 인원 i번째 (병종, 인원)
    ent = lambda rb, i, t, c, tmp: [f'store_mul {tmp} {i} 2', f'val_add {tmp} {rb}', f'val_add {tmp} 1', f'troop_get_slot {t} {STORE} {tmp}',  # noqa: E731
                                    f'val_add {tmp} 1', f'troop_get_slot {c} {STORE} {tmp}']
    back = lambda n, i, j: [f'try_for_range {i} 0 {n}', f'store_sub {j} {n} {i}', f'val_sub {j} 1']  # noqa: E731  뒤에서부터
    c0, c1 = CENTERS
    # A58: 순찰대 세력 = 플레이어가 속한 왕국(없으면 플레이어 세력)
    faction = ['assign reg0 fac_player_supporters_faction', 'try_begin', 'gt players_kingdom 0', 'assign reg0 players_kingdom', 'end_try']
    # <출발> <도착> <병종> <인원>: 건강 인원만 옮기고 출발 스택의 부상 수는 그대로(엔진이 부상자부터 지워도)
    xfer = ['store_script_param :l0 1', 'store_script_param :l1 2', 'store_script_param :l2 3', 'store_script_param :l3 4',
            'try_begin', 'gt :l3 0', 'call_script oso_wounded :l0 :l2', 'assign :l4 reg0', 'party_remove_members :l0 :l2 :l3',
            'call_script oso_wounded :l0 :l2', 'assign :l5 reg0', 'try_begin', 'gt :l4 :l5', 'store_sub :l6 :l4 :l5', 'party_wound_members :l0 :l2 :l6', 'end_try',
            'party_add_members :l1 :l2 :l3', 'end_try']
    # <출발> <도착>: 병력 전부(부상 수 포함)와 포로 전부
    xall = ['store_script_param :l0 1', 'store_script_param :l1 2',
            'party_get_num_companion_stacks :l2 :l0', 'try_for_range :l3 0 :l2', 'store_sub :l4 :l2 :l3', 'val_sub :l4 1',
            'party_stack_get_troop_id :l5 :l0 :l4', '!troop_is_hero :l5', 'party_stack_get_size :l6 :l0 :l4', 'party_stack_get_num_wounded :l7 :l0 :l4',
            'party_remove_members :l0 :l5 :l6', 'party_add_members :l1 :l5 :l6', 'try_begin', 'gt :l7 0', 'party_wound_members :l1 :l5 :l7', 'end_try', 'end_try',
            'party_get_num_prisoner_stacks :l2 :l0', 'try_for_range :l3 0 :l2', 'store_sub :l4 :l2 :l3', 'val_sub :l4 1',
            'party_prisoner_stack_get_troop_id :l5 :l0 :l4', 'party_prisoner_stack_get_size :l6 :l0 :l4', 'gt :l6 0',
            'party_remove_prisoners :l0 :l5 :l6', 'party_add_prisoners :l1 :l5 :l6', 'end_try']
    allowed = ['assign reg0 0', 'try_begin', 'eq oso_suspended 0', f'store_mul reg0 oso_lv_command {cm["patrols_per_level"]}', f'val_min reg0 {OP_MAX}', 'end_try']
    # <번호>: 처음이면(반경 0) 기본값. 기준 거점 = 요새에서 가장 가까운 도시·성·마을. P11 세이브의 파티는 지금 병력을 기본 인원으로(A65)
    dflt = ['store_script_param_1 :l0', *base(':l0', ':l1'), *get(':l1', F_RADIUS, ':l2'),
            'try_begin', 'eq :l2 0',
            *put(':l1', F_RET, op['return_pct'], ':l3'),
            *put(':l1', F_RADIUS, op['radius'], ':l3'), *put(':l1', F_MISSION, 0, ':l3'), *put(':l1', F_FAC, 0, ':l3'),
            'assign :l4 -1', 'assign :l5 1000000', f'try_for_range :l6 {c0} {c1}', f'store_distance_to_party_from_party :l7 :l6 {SH}',
            '!ge :l7 :l5', 'assign :l5 :l7', 'assign :l4 :l6', 'end_try', *put(':l1', F_ANCHOR, ':l4', ':l3'),
            'end_try',
            *rs(':l0', ':l8'), 'try_begin', f'troop_slot_eq {STORE} :l8 0', *get(':l1', F_PARTY, ':l9'),
            'try_begin', 'gt :l9 0', *alive(':l9', ':l10'), 'call_script oso_op_save :l0 :l9',
            ELSE, *put(':l1', F_SIZE, 0, ':l3'), 'end_try', 'end_try']
    # <번호> <병종> → reg0 기본 인원
    basec = ['store_script_param :l0 1', 'store_script_param :l1 2', 'assign :l9 0', *rs(':l0', ':l2'), f'troop_get_slot :l3 {STORE} :l2',
             'try_for_range :l4 0 :l3', *ent(':l2', ':l4', ':l5', ':l6', ':l7'), 'eq :l5 :l1', 'assign :l9 :l6', 'end_try', 'assign reg0 :l9']
    # <번호> <파티>: 파티의 병종별 인원을 기본 인원으로 저장(20개 병종, 500명까지) → reg0 저장한 합계, reg1 1 = 넘은 몫을 뺌
    save = ['store_script_param :l0 1', 'store_script_param :l1 2', *rs(':l0', ':l2'), 'assign :l3 0', 'assign :l4 0', 'assign :l11 0',
            'party_get_num_companion_stacks :l5 :l1', 'try_for_range :l6 0 :l5', 'party_stack_get_troop_id :l7 :l1 :l6', '!troop_is_hero :l7',
            'party_stack_get_size :l8 :l1 :l6', f'store_sub :l9 {RS_TOTAL} :l4',
            'try_begin', f'ge :l3 {RS_MAX}', 'assign :l9 0', 'end_try',
            'try_begin', 'gt :l8 :l9', 'assign :l8 :l9', 'assign :l11 1', 'end_try',
            'gt :l8 0', 'store_mul :l10 :l3 2', 'val_add :l10 :l2', 'val_add :l10 1', f'troop_set_slot {STORE} :l10 :l7',
            'val_add :l10 1', f'troop_set_slot {STORE} :l10 :l8', 'val_add :l3 1', 'val_add :l4 :l8', 'end_try',
            f'troop_set_slot {STORE} :l2 :l3', *base(':l0', ':l12'), *put(':l12', F_SIZE, ':l4', ':l13'), 'assign reg0 :l4', 'assign reg1 :l11']
    # <번호> → reg0 지금 주둔군으로 채울 수 있는 인원, reg1 출동에 필요한 인원(기본 인원 x 복귀 기준 %, 1 이상)
    avail = ['store_script_param_1 :l0', *rs(':l0', ':l1'), f'troop_get_slot :l2 {STORE} :l1', 'assign :l3 0',
             'try_for_range :l4 0 :l2', *ent(':l1', ':l4', ':l5', ':l6', ':l7'), f'call_script oso_healthy {SH} :l5', 'val_min :l6 reg0', 'val_add :l3 :l6', 'end_try',
             *base(':l0', ':l8'), *get(':l8', F_SIZE, ':l9'), *get(':l8', F_RET, ':l10'), 'val_mul :l9 :l10', 'val_div :l9 100', 'val_max :l9 1',
             'assign reg0 :l3', 'assign reg1 :l9']
    # <번호> <파티>: 병종마다 기본 인원까지 주둔군 건강 병력으로 채움(다른 병종으로 대신하지 않음). 같은 병종 포로를 세지 않게 스택으로 센다
    pick = ['store_script_param :l0 1', 'store_script_param :l1 2', *rs(':l0', ':l2'), f'troop_get_slot :l3 {STORE} :l2', 'assign :l11 0',
            'try_for_range :l4 0 :l3', *ent(':l2', ':l4', ':l5', ':l6', ':l7'),
            'call_script oso_healthy :l1 :l5', 'val_sub :l6 reg0', 'call_script oso_wounded :l1 :l5', 'val_sub :l6 reg0',
            f'call_script oso_healthy {SH} :l5', 'val_min :l6 reg0', 'gt :l6 0', f'call_script oso_xfer {SH} :l1 :l5 :l6', 'val_add :l11 :l6', 'end_try',
            'assign reg0 :l11']
    # 스택을 통째로 다시 넣어 인원·부상 수를 정확히 맞춤(엔진이 부상자부터 지우는지와 무관)
    redo = lambda q, t, old, new, w: [f'party_remove_members {q} {t} {old}', 'try_begin', f'gt {new} 0', f'party_add_members {q} {t} {new}',  # noqa: E731
                                      'try_begin', f'gt {w} 0', f'party_wound_members {q} {t} {w}', 'end_try', 'end_try']
    # <번호>: 요새 옆에서 맞추기 — 기본 인원을 넘는 병력은 주둔군으로, 부상병은 주둔군의 건강한 같은 병종과 교대, 모자란 병종 보충
    near = ['store_script_param_1 :l0', *base(':l0', ':l1'), *get(':l1', F_PARTY, ':l2'),
            'try_begin', 'gt :l2 0', *alive(':l2', ':l3'),
            'party_get_num_companion_stacks :l3 :l2', *back(':l3', ':l4', ':l5'),
            'party_stack_get_troop_id :l6 :l2 :l5', '!troop_is_hero :l6', 'party_stack_get_size :l7 :l2 :l5', 'party_stack_get_num_wounded :l8 :l2 :l5',
            'call_script oso_op_base :l0 :l6', 'store_sub :l9 :l7 reg0', 'gt :l9 0',
            # P16(A84): 주둔 한도에 남은 자리만큼만 넘기고 나머지는 데리고 있는다
            f'call_script oso_barracks_limit', f'party_get_num_companions :l20 {SH}', 'store_sub :l19 reg0 :l20', 'val_min :l9 :l19', 'gt :l9 0',
            'assign :l10 :l8', 'val_min :l10 :l9', 'store_sub :l11 :l7 :l9', 'val_sub :l8 :l10', *redo(':l2', ':l6', ':l7', ':l11', ':l8'),
            f'party_add_members {SH} :l6 :l9', 'try_begin', 'gt :l10 0', f'party_wound_members {SH} :l6 :l10', 'end_try', 'end_try',
            *rs(':l0', ':l12'), f'troop_get_slot :l13 {STORE} :l12',
            'try_for_range :l4 0 :l13', *ent(':l12', ':l4', ':l6', ':l14', ':l15'),
            'call_script oso_wounded :l2 :l6', 'assign :l8 reg0', f'call_script oso_healthy {SH} :l6', 'assign :l16 reg0',
            'assign :l9 :l8', 'val_min :l9 :l16', 'gt :l9 0',
            'call_script oso_healthy :l2 :l6', 'store_add :l7 reg0 :l8', f'call_script oso_wounded {SH} :l6', 'assign :l17 reg0', 'val_add :l16 :l17',
            'val_sub :l8 :l9', 'val_add :l17 :l9', *redo(':l2', ':l6', ':l7', ':l7', ':l8'), *redo(SH, ':l6', ':l16', ':l16', ':l17'), 'end_try',
            'call_script oso_op_pick :l0 :l2',
            'try_begin', 'party_get_num_companions :l18 :l2', 'eq :l18 0', f'call_script oso_xfer_all :l2 {SH}', 'remove_party :l2',
            *put(':l1', F_PARTY, 0, ':l3'), *put(':l1', F_STATE, ST_WAIT, ':l3'), 'end_try', 'end_try']
    # <번호>: 완전 해체 — 기본 인원·상태를 지움
    clear = ['store_script_param_1 :l0', *base(':l0', ':l1'), *rs(':l0', ':l2'), f'troop_set_slot {STORE} :l2 0',
             *[x for f_ in (F_SIZE, F_PARTY, F_STATE, F_TARGET, F_REST, F_FORMED, F_STREAK, F_SAFE, F_XEND) for x in put(':l1', f_, 0, ':l3')],
             f'call_script oso_log {LOG_KINDS["op_disband"]} 0 0 0', 'store_add reg1 :l0 1', 'display_message qstr_oso_op_disbanded 4474111']
    # <번호> → reg0 기본 인원의 한 주 운영비
    rcost = ['store_script_param_1 :l0', *rs(':l0', ':l1'), f'troop_get_slot :l2 {STORE} :l1', 'assign :l3 0',
             'try_for_range :l4 0 :l2', *ent(':l1', ':l4', ':l5', ':l6', ':l7'), 'call_script oso_troop_wage :l5', 'val_mul reg0 :l6', 'val_add :l3 reg0', 'end_try',
             f'val_mul :l3 {op["upkeep_pct"]}', 'val_div :l3 100', 'assign reg0 :l3']
    # 요새 메뉴 머리: 인원 선택 열기(사본만). 파티가 없는 순찰대는 주둔군이 기본 인원까지 품고 있으므로 왼쪽에서 그만큼 뺀다
    opn = [f'troop_get_slot :l0 {STORE} {RS_REQ}', 'try_begin', 'is_between :l0 1 %d' % (OP_MAX + 1), f'troop_set_slot {STORE} {RS_REQ} 0',
           f'troop_set_slot {STORE} {RS_OPEN} :l0', 'val_sub :l0 1', *base(':l0', ':l1'), *get(':l1', F_PARTY, ':l2'), *rs(':l0', ':l3'),
           f'party_clear {RS_RIGHT}', f'party_clear {RS_LEFT}', f'troop_get_slot :l4 {STORE} :l3',
           'try_for_range :l5 0 :l4', *ent(':l3', ':l5', ':l6', ':l7', ':l8'), f'party_add_members {RS_RIGHT} :l6 :l7', 'end_try',
           f'party_get_num_companion_stacks :l4 {SH}', 'try_for_range :l5 0 :l4', f'party_stack_get_troop_id :l6 {SH} :l5', '!troop_is_hero :l6',
           f'call_script oso_healthy {SH} :l6', 'assign :l7 reg0',
           'try_begin', 'eq :l2 0', 'call_script oso_op_base :l0 :l6', 'val_sub :l7 reg0', 'end_try',
           'gt :l7 0', f'party_add_members {RS_LEFT} :l6 :l7', 'end_try',
           'str_store_string 1 qstr_oso_op_left', f'party_set_name {RS_LEFT} 1',
           f'troop_set_slot {EXCHANGE_FLAG[0]} {EXCHANGE_FLAG[1]} 0',      # 교환 화면 확장(실제 거점을 만지는 키 조작)을 끈다
           f'set_main_party {RS_RIGHT}', f'change_screen_exchange_members 1 {RS_LEFT}', 'end_try']
    # 주 부대 되돌리기(요새 메뉴 머리 맨 앞·세이브 로드) → reg0 열려 있던 번호 + 1(없으면 0)
    restore = [f'troop_get_slot :l0 {STORE} {RS_OPEN}', 'try_begin', 'gt :l0 0', 'set_main_party p_main_party',
               f'troop_set_slot {STORE} {RS_OPEN} 0', 'end_try', 'assign reg0 :l0']
    # 인원 선택을 닫고 돌아옴: 오른쪽 구성을 기본 인원으로. 0명이면 그대로. 요새 옆이면 바로 맞춤(A62)
    cls = ['call_script oso_op_restore', 'assign :l0 reg0', 'try_begin', 'gt :l0 0', 'val_sub :l0 1', *base(':l0', ':l1'),
           'try_begin', f'party_get_num_companions :l2 {RS_RIGHT}', 'eq :l2 0', 'display_message qstr_oso_op_zero 16732240',
           ELSE, f'call_script oso_op_save :l0 {RS_RIGHT}', 'assign :l3 reg0', 'assign :l4 reg1',
           f'call_script oso_log {LOG_KINDS["op_roster"]} 0 :l3 0', 'store_add reg1 :l0 1', 'assign reg2 :l3', 'display_message qstr_oso_op_saved 4474111',
           'try_begin', 'eq :l4 1', 'display_message qstr_oso_op_cut 16732240', 'end_try',
           *get(':l1', F_PARTY, ':l5'), *get(':l1', F_STATE, ':l6'),
           'try_begin', 'gt :l5 0', f'eq :l6 {ST_ACTIVE}', *alive(':l5', ':l7'),
           f'store_distance_to_party_from_party :l8 :l5 {SH}', f'!ge :l8 {OP_ARRIVE}', 'call_script oso_op_near :l0', 'end_try', 'end_try',
           f'party_clear {RS_RIGHT}', f'party_clear {RS_LEFT}', f'troop_set_slot {STORE} {OP_SEL_SLOT} :l0', f'troop_set_slot {STORE} {RET_SLOT} 0', f'start_presentation {OPATROL}', 'end_try']
    # <번호> → reg0 1 성공. 사용 가능·허용 수 안·비어 있음일 때 파티를 만들고 편성
    form = ['store_script_param_1 :l0', 'assign :l9 0', 'call_script oso_op_defaults :l0', *base(':l0', ':l1'),
            'call_script oso_validate 0',
            'try_begin', 'eq reg0 0', 'call_script oso_op_allowed', 'gt reg0 :l0', *get(':l1', F_PARTY, ':l2'), 'eq :l2 0', *get(':l1', F_STATE, ':l2'), f'!eq :l2 {ST_UNPAID}',
            *get(':l1', F_SIZE, ':l2'), f'ge :l2 {op["min_size"]}',
            'call_script oso_op_avail :l0', 'ge reg0 reg1',
            f'spawn_around_party {SH} {OP_PT}', 'assign :l3 reg0', 'call_script oso_op_faction', 'party_set_faction :l3 reg0', 'party_set_slot :l3 0 0', f'party_set_slot :l3 {LORD_SLOT} -1', f'party_set_slot :l3 {PATROL_TARGET_SLOT} 0', f'store_faction_of_party :l4 {SH}',
            'str_store_faction_name 1 :l4', 'store_add reg1 :l0 1', 'str_store_string 2 qstr_oso_op_pname', 'party_set_name :l3 2',
            'call_script oso_op_pick :l0 :l3', 'assign :l5 reg0',
            'try_begin', 'eq :l5 0', 'remove_party :l3',
            ELSE, *put(':l1', F_PARTY, ':l3', ':l6'), *put(':l1', F_STATE, ST_ACTIVE, ':l6'), *put(':l1', F_TARGET, 0, ':l6'),
            # P19(R3): 없어진 순찰대의 번호를 새 파티가 받았으면 그 기록은 전멸(두 기록이 한 파티를 가리키지 않게)
            f'try_for_range :l10 0 {OP_MAX}', '!eq :l10 :l0', *base(':l10', ':l11'), *get(':l11', F_PARTY, ':l12'), 'eq :l12 :l3', 'call_script oso_op_lose :l10', 'end_try',
            'store_current_hours :l7', *put(':l1', F_FORMED, ':l7', ':l6'), *put(':l1', F_REST, 0, ':l6'), *put(':l1', F_SAFE, 0, ':l6'),
            # P17 원정이면 출동한 때부터 기간을 센다(전멸 뒤 다시 출동하면 처음 끝 시각 그대로)
            'try_begin', *get(':l1', F_MISSION, ':l8'), 'eq :l8 4', *get(':l1', F_XEND, ':l8'), 'eq :l8 0', *get(':l1', F_XDAYS, ':l8'), 'val_mul :l8 24', 'val_add :l8 :l7',
            *put(':l1', F_XEND, ':l8', ':l6'), 'end_try',
            'call_script oso_op_set_ai :l0', f'call_script oso_log {LOG_KINDS["op_form"]} 0 :l5 0',
            'store_add reg1 :l0 1', 'assign reg2 :l5', 'display_message qstr_oso_op_formed 4474111', 'assign :l9 1', 'end_try',
            'end_try',
            'try_begin', 'eq :l9 0', 'display_message qstr_oso_op_form_fail 16732240', 'end_try', 'assign reg0 :l9']
    # <번호>: 상태·임무대로 AI 행동
    setai = ['store_script_param_1 :l0', *base(':l0', ':l1'), *get(':l1', F_PARTY, ':l2'),
             'try_begin', 'gt :l2 0', *alive(':l2', ':l9'), *get(':l1', F_STATE, ':l3'), 'assign :l11 100',
             'try_begin', 'ge :l3 2', f'assign :l7 {SH}', *get(':l1', F_SAFE, ':l8'),
             'try_begin', 'gt :l8 0', f'!eq :l3 {ST_RETREAT}', 'assign :l7 :l8', 'assign :l11 0', 'end_try',        # P15 복귀 중 대피할 거점. P18(A91) 엔진의 자동 회피가 켜져 있으면 거점 앞에서 달아나 들어가지 못한다
             f'party_set_ai_behavior :l2 {AI_TRAVEL_TO_PARTY}', 'party_set_ai_object :l2 :l7',
             ELSE, *get(':l1', F_TARGET, ':l4'), 'gt :l4 0', 'party_is_active :l4', f'party_set_ai_behavior :l2 {AI_ATTACK}', 'party_set_ai_object :l2 :l4',
             ELSE, *get(':l1', F_ANCHOR, ':l5'), *get(':l1', F_RADIUS, ':l6'),
             'try_begin', *get(':l1', F_MISSION, ':l10'), 'eq :l10 4', *get(':l1', F_XC, ':l10'), 'gt :l10 0', 'assign :l5 :l10', 'end_try',
             f'party_set_ai_behavior :l2 {AI_PATROL_PARTY}', 'party_set_ai_object :l2 :l5', 'party_set_ai_patrol_radius :l2 :l6',
             'end_try', 'party_set_ai_initiative :l2 :l11', 'end_try']
    # <번호> → reg0 목표 파티(없으면 0). 순찰 반경 안(기준 거점에서), 순찰대에서 가장 가까운 것
    raid = [x for i, f_ in enumerate(RAIDER_FACS) for x in (f'{"or:" if i < len(RAIDER_FACS) - 1 else ""}eq :l12 {f_}',)]
    find = ['store_script_param_1 :l0', *base(':l0', ':l1'), *get(':l1', F_PARTY, ':l2'), *get(':l1', F_MISSION, ':l3'),
            *get(':l1', F_ANCHOR, ':l4'), *get(':l1', F_RADIUS, ':l5'), *get(':l1', F_FAC, ':l6'),
            'try_begin', 'eq :l3 4', *get(':l1', F_XC, ':l22'), 'gt :l22 0', 'assign :l4 :l22', 'store_faction_of_party :l6 :l4', 'end_try',      # P17 원정: 목표 주변의 그 세력 부대
            'call_script oso_op_power :l2', f'store_mul :l21 reg0 {op["avoid_pct"]}',
            'call_script oso_op_faction', 'assign :l7 reg0', 'assign :l8 0', 'assign :l9 1000000',
            'try_for_parties :l10', 'party_is_active :l10', f'!is_between :l10 {c0} {c1}', '!eq :l10 :l2', f'!eq :l10 {SH}', '!eq :l10 p_main_party', '!party_is_in_any_town :l10',
            'store_distance_to_party_from_party :l11 :l10 :l4', '!gt :l11 :l5',
            'store_faction_of_party :l12 :l10', '!eq :l12 :l7', 'store_relation :l13 :l7 :l12', '!ge :l13 0',
            'assign :l14 0',
            'try_begin', 'or:eq :l3 1', 'eq :l3 4', 'eq :l12 :l6', 'assign :l14 1',
            ELSE, 'eq :l3 3', *raid, 'assign :l14 1',
            ELSE, 'eq :l3 3', f'party_slot_eq :l10 0 {LORD_PARTY}', f'party_slot_eq :l10 4 {RAID_STATE}', 'party_get_slot :l19 :l10 5',   # A60 약탈하러 가는·약탈 중인 영주
            f'is_between :l19 {VILLAGE_FROM} {c1}', 'assign :l14 1',
            ELSE, 'eq :l3 2',
            f'try_for_range :l15 {c0} {c1}', 'eq :l14 0', 'store_faction_of_party :l16 :l15',
            'or:eq :l16 :l7', f'party_slot_eq :l15 {LORD_SLOT} trp_player',
            'store_distance_to_party_from_party :l17 :l10 :l15', f'!gt :l17 {op["defend_dist"]}', 'assign :l14 1', 'end_try',
            'end_try',
            'eq :l14 1', 'store_distance_to_party_from_party :l18 :l2 :l10', '!ge :l18 :l9',
            'assign :l20 0', 'try_begin', f'gt {op["avoid_pct"]} 0', 'call_script oso_op_group :l10', 'val_mul reg0 100', 'gt reg0 :l21', 'assign :l20 1', 'end_try', 'eq :l20 0',
            'assign :l9 :l18', 'assign :l8 :l10',
            'end_try', 'assign reg0 :l8']
    # <번호>: 요새 도착. 병력·포로 전부 요새로, 해산이면 파티 제거, 보충이면 다시 편성(부상병은 주둔군에 남음)
    home = ['store_script_param_1 :l0', *base(':l0', ':l1'), *get(':l1', F_PARTY, ':l2'), *get(':l1', F_STATE, ':l3'),
            'try_begin', 'gt :l2 0', *alive(':l2', ':l6'), 'party_get_num_companions :l8 :l2',
            # P16(A84): 보충 복귀면 기본 인원을 넘는 병력(구출한 병력)을 따로 빼 두고, 다시 편성한 뒤 주둔 한도에 남은 자리만큼만 요새로
            f'party_clear {TEMP_PARTY}', 'try_begin', f'eq :l3 {ST_REFILL}', 'party_get_num_companion_stacks :l10 :l2', *back(':l10', ':l11', ':l12'),
            'party_stack_get_troop_id :l13 :l2 :l12', '!troop_is_hero :l13', 'party_stack_get_size :l14 :l2 :l12', 'party_stack_get_num_wounded :l15 :l2 :l12',
            'call_script oso_op_base :l0 :l13', 'store_sub :l16 :l14 reg0', 'gt :l16 0', 'assign :l17 :l15', 'val_min :l17 :l16', 'store_sub :l18 :l14 :l16', 'val_sub :l15 :l17',
            *redo(':l2', ':l13', ':l14', ':l18', ':l15'), f'party_add_members {TEMP_PARTY} :l13 :l16',
            'try_begin', 'gt :l17 0', f'party_wound_members {TEMP_PARTY} :l13 :l17', 'end_try', 'end_try', 'end_try',
            f'call_script oso_xfer_all :l2 {SH}', *put(':l1', F_SAFE, 0, ':l5'),
            # P20(A93): 자동 출동과 같은 조건(쓸 수 있음, 정지 아님, 지휘부 허용 수)일 때만 다시 편성
            'assign :l19 0', 'try_begin', 'call_script oso_validate 0', 'eq reg0 0', 'call_script oso_op_allowed', 'gt reg0 :l0', 'assign :l19 1', 'end_try',
            'try_begin', f'eq :l3 {ST_DISBAND}', 'remove_party :l2', 'call_script oso_op_clear :l0',
            ELSE, f'eq :l3 {ST_RETREAT}', 'remove_party :l2', *put(':l1', F_PARTY, 0, ':l5'), *put(':l1', F_STATE, ST_WAIT, ':l5'),
            f'call_script oso_log {LOG_KINDS["op_shelter"]} 0 :l8 0', 'store_add reg1 :l0 1', 'display_message qstr_oso_op_sheltered 4474111',
            ELSE, f'!eq :l3 {ST_RECALL}', 'eq :l19 1', 'call_script oso_op_avail :l0', 'ge reg0 reg1', 'call_script oso_op_pick :l0 :l2', 'assign :l4 reg0',
            f'party_get_num_companion_stacks :l10 {TEMP_PARTY}', 'try_for_range :l11 0 :l10', f'party_stack_get_troop_id :l13 {TEMP_PARTY} :l11',
            f'party_stack_get_size :l14 {TEMP_PARTY} :l11', f'party_stack_get_num_wounded :l15 {TEMP_PARTY} :l11',
            'call_script oso_barracks_limit', f'party_get_num_companions :l16 {SH}', 'store_sub :l17 reg0 :l16', 'val_max :l17 0', 'val_min :l17 :l14',
            'assign :l18 :l15', 'val_min :l18 :l17', 'val_sub :l14 :l17', 'val_sub :l15 :l18',
            'try_begin', 'gt :l17 0', f'party_add_members {SH} :l13 :l17', 'try_begin', 'gt :l18 0', f'party_wound_members {SH} :l13 :l18', 'end_try', 'end_try',
            'try_begin', 'gt :l14 0', 'party_add_members :l2 :l13 :l14', 'try_begin', 'gt :l15 0', 'party_wound_members :l2 :l13 :l15', 'end_try', 'end_try',
            'end_try', f'party_clear {TEMP_PARTY}',
            *put(':l1', F_STATE, ST_ACTIVE, ':l5'), *put(':l1', F_TARGET, 0, ':l5'), 'call_script oso_op_set_ai :l0',
            'store_add reg1 :l0 1', 'assign reg2 :l4', 'display_message qstr_oso_op_refilled 4474111',
            ELSE, f'call_script oso_xfer_all {TEMP_PARTY} {SH}', 'remove_party :l2', *put(':l1', F_PARTY, 0, ':l5'), 'store_add reg1 :l0 1',
            f'call_script oso_log {LOG_KINDS["op_wait"]} 0 0 0',
            'try_begin', f'eq :l3 {ST_RECALL}', *put(':l1', F_STATE, ST_UNPAID, ':l5'), 'display_message qstr_oso_op_unpaidw 16732240',
            ELSE, *put(':l1', F_STATE, ST_WAIT, ':l5'), 'try_begin', 'eq :l19 1', 'display_message qstr_oso_op_waiting 16732240', ELSE, 'display_message qstr_oso_op_held 16732240', 'end_try', 'end_try',
            'end_try', 'end_try']
    # <번호>: 전멸 — 파티 번호와 대피 거점을 지우고 정비 기간·재편성 대기(부르던 중이면 운영비 대기, 해산 중이면 완전 해체)
    lose = ['store_script_param_1 :l0', *base(':l0', ':l1'), *get(':l1', F_STATE, ':l3'),
            'store_add reg1 :l0 1', 'display_message qstr_oso_op_lost 16732240', f'call_script oso_log {LOG_KINDS["op_lost"]} 0 0 0',
            *put(':l1', F_PARTY, 0, ':l13'), *put(':l1', F_SAFE, 0, ':l13'),
            # 정비 기간(A71): 첫 전멸 n일, 편성 7일 안에 또 전멸하면 2배, 4배
            'store_current_hours :l14', *get(':l1', F_STREAK, ':l15'), *get(':l1', F_FORMED, ':l16'), 'store_sub :l17 :l14 :l16',
            'try_begin', f'gt :l17 {OP_STREAK_HOURS}', 'assign :l15 0', 'end_try', 'val_add :l15 1', f'val_min :l15 {OP_STREAK_MAX}', *put(':l1', F_STREAK, ':l15', ':l13'),
            'assign :l18 %s' % op['rest_days'], 'val_mul :l18 24', 'try_begin', 'ge :l15 2', 'val_mul :l18 2', 'end_try', 'try_begin', 'ge :l15 3', 'val_mul :l18 2', 'end_try',
            'val_add :l18 :l14', *put(':l1', F_REST, ':l18', ':l13'),
            'assign :l14 %d' % ST_WAIT,
            'try_begin', f'eq :l3 {ST_RECALL}', 'assign :l14 %d' % ST_UNPAID, 'end_try', *put(':l1', F_STATE, ':l14', ':l13'),
            'try_begin', f'eq :l3 {ST_DISBAND}', 'call_script oso_op_clear :l0', 'end_try']
    # 1시간마다(P14): 전멸 확인, 임무 중이면 자동 복귀(A56) 또는 목표 갱신, 복귀 중이면 도착 확인
    tick = ['call_script oso_validate 0', 'assign :l20 reg0', 'try_begin', 'or:eq :l20 0', 'eq :l20 6',
            f'try_for_range :l0 0 {OP_MAX}', *base(':l0', ':l1'), 'call_script oso_op_defaults :l0', *get(':l1', F_PARTY, ':l2'), *get(':l1', F_STATE, ':l3'),
            'assign :l21 0', 'try_begin', 'gt :l2 0', *alive(':l2', ':l22'), 'assign :l21 1', 'end_try',
            # P18(A90): 요새에서 기다리는 동안 원정 기간이 지나거나 목표가 적이 아니게 되면 순찰 임무로(아직 떠나지 않은 원정은 끝 시각 0이라 그대로)
            'try_begin', 'eq :l2 0', *get(':l1', F_MISSION, ':l23'), 'eq :l23 4', *get(':l1', F_XEND, ':l24'), 'gt :l24 0', 'call_script oso_op_xover :l0', 'eq reg0 1',
            *put(':l1', F_MISSION, 0, ':l13'), *put(':l1', F_XEND, 0, ':l13'), f'call_script oso_log {LOG_KINDS["op_xend"]} 0 0 0',
            'store_add reg1 :l0 1', 'display_message qstr_oso_op_xwait 4474111', 'end_try',
            'try_begin', 'eq :l2 0',                      # 파티 없음: 재편성 대기면 병력이 모였는지 보고 출동(A63). 재건 중에는 편성하지 않음
            f'eq :l3 {ST_WAIT}', 'eq :l20 0', 'call_script oso_op_allowed', 'gt reg0 :l0',
            # P14: 정비 기간이 끝났고 최소 인원이며 요새 옆에 강한 적이 없을 때
            *get(':l1', F_REST, ':l13'), 'store_current_hours :l14', 'ge :l14 :l13', *get(':l1', F_SIZE, ':l13'), f'ge :l13 {op["min_size"]}',
            'call_script oso_op_avail :l0', 'ge reg0 reg1',
            f'call_script oso_op_rpower :l0', f'call_script oso_op_threat {SH} reg0', 'eq reg0 0',
            'call_script oso_op_form :l0',
            ELSE, 'eq :l2 0',
            ELSE, 'eq :l21 0',
            'call_script oso_op_lose :l0',
            ELSE, f'eq :l3 {ST_ACTIVE}',
            # 요새 옆이면 먼저 맞추고 보충(A63)
            'try_begin', f'store_distance_to_party_from_party :l14 :l2 {SH}', f'!ge :l14 {OP_ARRIVE}', 'call_script oso_op_near :l0', 'end_try',
            # P19(R2): 맞추다 순찰대가 비어 없어졌으면 여기서 끝(조건이 실패해 아래 갈래로 떨어지면 파티 0 = 플레이어 부대로 판단한다)
            *get(':l1', F_PARTY, ':l2'), 'try_begin', 'gt :l2 0',
            *get(':l1', F_SIZE, ':l4'), *get(':l1', F_RET, ':l5'), 'store_mul :l6 :l4 :l5', 'val_div :l6 100',
            'party_get_num_companions :l7 :l2', 'assign :l8 0', 'party_get_num_companion_stacks :l9 :l2',
            'try_for_range :l10 0 :l9', 'party_stack_get_num_wounded :l11 :l2 :l10', 'val_add :l8 :l11', 'end_try', 'val_sub :l7 :l8',
            'party_get_num_prisoners :l12 :l2',
            # P17 원정: 기간이 지났거나 목표가 더는 적이 아니면 순찰 임무로 바꾸고 복귀
            'try_begin', *get(':l1', F_MISSION, ':l23'), 'eq :l23 4', 'call_script oso_op_xover :l0', 'eq reg0 1',
            *put(':l1', F_MISSION, 0, ':l13'), *put(':l1', F_XEND, 0, ':l13'), *put(':l1', F_TARGET, 0, ':l13'), *put(':l1', F_STATE, ST_REFILL, ':l13'), 'call_script oso_op_set_ai :l0',
            f'call_script oso_log {LOG_KINDS["op_xend"]} 0 :l7 0', 'store_add reg1 :l0 1', 'display_message qstr_oso_op_xended 4474111',
            ELSE, '!or:ge :l7 :l6', f'ge :l12 {op["prisoner_return"]}',
            *put(':l1', F_STATE, ST_REFILL, ':l13'), 'call_script oso_op_set_ai :l0', f'call_script oso_log {LOG_KINDS["op_return"]} 0 :l7 :l12',
            'store_add reg1 :l0 1', 'display_message qstr_oso_op_returning 4474111',
            ELSE, 'call_script oso_op_power :l2', 'call_script oso_op_threat :l2 reg0', 'eq reg0 1', *put(':l1', F_STATE, ST_RETREAT, ':l13'), *put(':l1', F_SAFE, 0, ':l13'), 'call_script oso_op_set_ai :l0',
            ELSE, 'call_script oso_op_find :l0', *put(':l1', F_TARGET, 'reg0', ':l13'), 'call_script oso_op_set_ai :l0', 'end_try', 'end_try',
            ELSE, f'eq :l3 {ST_RETREAT}', 'call_script oso_op_power :l2', 'call_script oso_op_threat :l2 reg0', 'eq reg0 0',
            *put(':l1', F_STATE, ST_ACTIVE, ':l13'), *put(':l1', F_TARGET, 0, ':l13'), *put(':l1', F_SAFE, 0, ':l13'), 'call_script oso_op_set_ai :l0',
            ELSE, f'store_distance_to_party_from_party :l14 :l2 {SH}', f'!ge :l14 {OP_ARRIVE}', 'call_script oso_op_home :l0',
            # P15 복귀 중 강한 적(A75): 요새보다 가까운 우호 도시·성으로 대피, 물러가면 다시 복귀. 후퇴(상태 7)는 위협이 남으면 그대로 요새로(P19 R1)
            ELSE, f'or:eq :l3 {ST_REFILL}', f'or:eq :l3 {ST_DISBAND}', f'eq :l3 {ST_RECALL}', 'call_script oso_op_power :l2', 'call_script oso_op_threat :l2 reg0', 'assign :l13 reg0', 'assign :l14 reg1', *get(':l1', F_SAFE, ':l15'), 'assign :l16 0',
            'try_begin', 'eq :l13 1', 'call_script oso_op_refuge :l0 :l14', 'assign :l16 reg0', 'end_try',
            *put(':l1', F_SAFE, ':l16', ':l17'), 'call_script oso_op_set_ai :l0',
            'try_begin', 'gt :l16 0', '!eq :l16 :l15', 'party_get_num_companions :l18 :l2', f'call_script oso_log {LOG_KINDS["op_refuge"]} 0 :l18 0',
            'store_add reg1 :l0 1', 'str_store_party_name 1 :l16', 'display_message qstr_oso_op_refuge 16732240', 'end_try',
            'end_try', 'end_try', 'end_try']
    # P17 <번호> → reg0 1 = 원정이 끝남(기간이 지남, 목표가 없거나 적이 아님)
    enemy_c = lambda c, t1, t2: [f'store_faction_of_party {t1} {c}', f'!eq {t1} :l4', f'store_relation {t2} :l4 {t1}', f'!ge {t2} 0']  # noqa: E731
    xover = ['store_script_param_1 :l0', *base(':l0', ':l1'), *get(':l1', F_XEND, ':l2'), *get(':l1', F_XC, ':l3'), 'assign :l9 1',
             'try_begin', 'gt :l3 0', 'call_script oso_op_faction', 'assign :l4 reg0', *enemy_c(':l3', ':l5', ':l6'), 'store_current_hours :l7', '!ge :l7 :l2', 'assign :l9 0', 'end_try',
             'assign reg0 :l9']
    # <번호> <1 = 다음 목표로>: 원정 임무로. 지금 목표가 적이면 그대로, 아니면(또는 다음이면) 요새에서 다음으로 먼 적 도시·성, 끝이면 가장 가까운 것 → reg0 1 성공
    pickc = lambda cond: ['try_begin', 'eq :l8 0', 'assign :l9 1000000', f'try_for_range :l10 {c0} {VILLAGE_FROM}', *enemy_c(':l10', ':l5', ':l6'),  # noqa: E731
                          f'store_distance_to_party_from_party :l11 :l10 {SH}', *cond, '!ge :l11 :l9', 'assign :l9 :l11', 'assign :l8 :l10', 'end_try', 'end_try']
    xset = ['store_script_param :l0 1', 'store_script_param :l12 2', *base(':l0', ':l1'), *get(':l1', F_XC, ':l3'), 'call_script oso_op_faction', 'assign :l4 reg0', 'assign :l8 0',
            'try_begin', 'eq :l12 0', 'gt :l3 0', *enemy_c(':l3', ':l5', ':l6'), 'assign :l8 :l3', 'end_try',
            'assign :l13 -1', 'try_begin', 'gt :l3 0', f'store_distance_to_party_from_party :l13 :l3 {SH}', 'end_try',
            *pickc(['assign :l14 0', 'try_begin', 'gt :l11 :l13', 'assign :l14 1', ELSE, 'eq :l11 :l13', 'gt :l10 :l3', 'assign :l14 1', 'end_try', 'eq :l14 1']), *pickc([]),
            'assign :l15 0', 'try_begin', 'gt :l8 0', *put(':l1', F_XC, ':l8', ':l16'), *put(':l1', F_MISSION, 4, ':l16'),
            *get(':l1', F_XDAYS, ':l17'), 'try_begin', 'eq :l17 0', f'assign :l17 {op["expedition_days"]}', *put(':l1', F_XDAYS, ':l17', ':l16'), 'end_try',
            # 이미 나가 있으면 지금부터, 아니면 출동할 때 정한다
            'assign :l18 0', *get(':l1', F_PARTY, ':l19'), 'try_begin', 'gt :l19 0', 'store_current_hours :l18', 'val_mul :l17 24', 'val_add :l18 :l17', 'end_try',
            *put(':l1', F_XEND, ':l18', ':l16'), 'assign :l15 1',
            ELSE, 'display_message qstr_oso_op_xnone 16732240', 'end_try', 'assign reg0 :l15']
    # <번호> <적> → reg0 대피할 도시·성(없으면 0). 우호 = 우리 세력·플레이어 영지·관계 > 0, 포위되지 않음. 이미 정한 곳이 아직 우호면 그대로,
    # 아니면 요새보다 가깝고 적보다 우리가 먼저 닿을 곳 중 가장 가까운 것
    refuge = ['store_script_param :l0 1', 'store_script_param :l14 2', *base(':l0', ':l1'), *get(':l1', F_PARTY, ':l2'), *get(':l1', F_SAFE, ':l3'),
              'call_script oso_op_faction', 'assign :l4 reg0', 'assign :l5 0', f'store_distance_to_party_from_party :l6 :l2 {SH}', 'assign :l13 0',
              f'try_for_range :l7 {c0} {VILLAGE_FROM}', 'eq :l13 0', f'party_slot_eq :l7 {BESIEGED_SLOT} -1', 'store_faction_of_party :l8 :l7', 'assign :l9 0',
              'try_begin', 'eq :l8 :l4', 'assign :l9 1', ELSE, f'party_slot_eq :l7 {LORD_SLOT} trp_player', 'assign :l9 1',
              ELSE, 'store_relation :l10 :l4 :l8', 'gt :l10 0', 'assign :l9 1', 'end_try', 'eq :l9 1',
              'try_begin', 'eq :l7 :l3', 'assign :l5 :l7', 'assign :l13 1',
              ELSE, 'store_distance_to_party_from_party :l11 :l2 :l7', '!ge :l11 :l6', 'store_distance_to_party_from_party :l12 :l14 :l7', 'gt :l12 :l11',
              'assign :l6 :l11', 'assign :l5 :l7', 'end_try', 'end_try', 'assign reg0 :l5']
    # <파티> → reg0 전투력(건강 인원 x 레벨 합), <번호> → reg0 기본 인원의 전투력
    power = ['store_script_param_1 :l0', 'assign :l1 0', 'party_get_num_companion_stacks :l2 :l0', 'try_for_range :l3 0 :l2',
             'party_stack_get_troop_id :l4 :l0 :l3', 'party_stack_get_size :l5 :l0 :l3', 'party_stack_get_num_wounded :l6 :l0 :l3', 'val_sub :l5 :l6',
             'store_character_level :l7 :l4', 'val_mul :l5 :l7', 'call_script oso_op_weight :l4 :l5', 'val_add :l1 reg0', 'end_try', 'assign reg0 :l1']
    # <병종> <값> → reg0 병과 가중치를 곱한 값(P16 A83: 기병·궁병, 나머지는 그대로)
    weight = ['store_script_param :l0 1', 'store_script_param :l1 2', 'troop_get_class :l2 :l0', 'try_begin', 'eq :l2 2', f'val_mul :l1 {op["cavalry_pct"]}', 'val_div :l1 100',
              ELSE, 'eq :l2 1', f'val_mul :l1 {op["archer_pct"]}', 'val_div :l1 100', 'end_try', 'assign reg0 :l1']
    rpower = ['store_script_param_1 :l0', *rs(':l0', ':l1'), f'troop_get_slot :l2 {STORE} :l1', 'assign :l3 0',
              'try_for_range :l4 0 :l2', *ent(':l1', ':l4', ':l5', ':l6', ':l7'), 'store_character_level :l8 :l5', 'val_mul :l6 :l8', 'call_script oso_op_weight :l5 :l6', 'val_add :l3 reg0', 'end_try', 'assign reg0 :l3']
    # <적 부대> → reg0 무리의 전투력(A74): 거리 3 안에 있고 우리와 적대하며 그 부대와 같은 세력이거나 적대하지 않는 부대의 합(자신 포함, 거점 안 제외)
    group = ['store_script_param_1 :l0', 'call_script oso_op_faction', 'assign :l1 reg0', 'store_faction_of_party :l2 :l0', 'assign :l3 0',
             'try_for_parties :l4', 'party_is_active :l4', f'!is_between :l4 {c0} {c1}', f'!eq :l4 {SH}', '!eq :l4 p_main_party', '!party_is_in_any_town :l4',
             'store_distance_to_party_from_party :l5 :l4 :l0', f'!gt :l5 {OP_GROUP_DIST}',
             'store_faction_of_party :l6 :l4', 'store_relation :l7 :l1 :l6', '!ge :l7 0',
             'assign :l8 0', 'try_begin', 'eq :l6 :l2', 'assign :l8 1', ELSE, 'store_relation :l7 :l2 :l6', 'ge :l7 0', 'assign :l8 1', 'end_try', 'eq :l8 1',
             'call_script oso_op_power :l4', 'val_add :l3 reg0', 'end_try', 'assign reg0 :l3']
    # <파티> <전투력> → reg0 1 = 가까이(설정 거리)에 전투력이 설정 %를 넘는 적대 부대가 있음(거점 안 부대 제외), reg1 그 부대. 설정 0이면 항상 0
    threat = ['store_script_param :l0 1', 'store_script_param :l1 2', 'assign :l9 0', 'assign :l10 0', 'try_begin', f'gt {op["avoid_pct"]} 0', f'val_mul :l1 {op["avoid_pct"]}',
              'call_script oso_op_faction', 'assign :l2 reg0',
              'try_for_parties :l3', 'eq :l9 0', 'party_is_active :l3', f'!is_between :l3 {c0} {c1}', '!eq :l3 :l0', f'!eq :l3 {SH}', '!eq :l3 p_main_party', '!party_is_in_any_town :l3',
              'store_distance_to_party_from_party :l4 :l3 :l0', f'!gt :l4 {op["threat_dist"]}',
              'store_faction_of_party :l5 :l3', 'store_relation :l6 :l2 :l5', '!ge :l6 0',
              'call_script oso_op_group :l3', 'val_mul reg0 100', 'gt reg0 :l1', 'assign :l9 1', 'assign :l10 :l3', 'end_try', 'end_try', 'assign reg0 :l9', 'assign reg1 :l10']
    cost = ['assign :l0 0', f'try_for_range :l1 0 {OP_MAX}', *base(':l1', ':l2'), *get(':l2', F_PARTY, ':l3'), 'gt :l3 0', *alive(':l3', ':l8'),
            'party_get_num_companion_stacks :l4 :l3', 'try_for_range :l5 0 :l4', 'party_stack_get_troop_id :l6 :l3 :l5', 'party_stack_get_size :l7 :l3 :l5',
            'call_script oso_troop_wage :l6', 'val_mul reg0 :l7', 'val_add :l0 reg0', 'end_try', 'end_try',
            f'val_mul :l0 {op["upkeep_pct"]}', 'val_div :l0 100', 'assign reg0 :l0']
    return dict(oso_xfer=xfer, oso_xfer_all=xall, oso_op_allowed=allowed, oso_op_defaults=dflt, oso_op_pick=pick, oso_op_form=form,
                oso_op_set_ai=setai, oso_op_faction=faction, oso_op_find=find, oso_op_home=home, oso_op_tick=tick, oso_op_cost=cost,
                oso_op_base=basec, oso_op_save=save, oso_op_avail=avail, oso_op_near=near, oso_op_clear=clear, oso_op_rcost=rcost,
                oso_op_open=opn, oso_op_close=cls, oso_op_restore=restore,
                oso_op_power=power, oso_op_rpower=rpower, oso_op_threat=threat, oso_op_group=group, oso_op_refuge=refuge, oso_op_weight=weight, oso_op_xover=xover, oso_op_xset=xset,
                oso_op_lose=lose)


def p11_presentation(cfg, mesh, text, place, keep):
    """기사단 순찰대 화면(오버레이 560~580): 지휘부·한도, 순찰대 3줄(고르기), 고른 순찰대 설정(인원·기사 비율·복귀 기준·반경·임무 4·기준 거점·추적 세력),
    편성 / 복귀해 재편성 / 해산(확인 패널), 본부로."""
    reset, head, tbutton, gbutton, panel, on, ptext = ui_kit(mesh, text, place, keep)
    row, num, on_num = ui_ext(mesh, text, place, keep)
    ok_s, cancel_s = CONFIRM_SLOTS
    U_ = OP_UI - UI_SLOT
    sl = lambda k: U_ + k  # noqa: E731
    me = f'start_presentation {OPATROL}'
    c0, c1 = CENTERS
    red = 'overlay_set_color reg20 %d' % 0xAA2200
    selb = [f'troop_get_slot :l30 {STORE} {OP_SEL_SLOT}', f'val_clamp :l30 0 {OP_MAX}', f'store_mul :l31 :l30 {OP_W}', f'val_add :l31 {OP_BASE}']
    f_ = lambda fld, dst: [f'store_add {dst} :l31 {fld}', f'troop_get_slot {dst} {STORE} {dst}']  # noqa: E731
    setf = lambda fld, val: ['store_add :l29 :l31 %d' % fld, f'troop_set_slot {STORE} :l29 {val}']  # noqa: E731
    mname = lambda src, s_: [x for m in range(5) for x in ('try_begin', f'eq {src} {m}', f'str_store_string {s_} qstr_oso_op_m{m}', 'end_try')]  # noqa: E731
    ld = [*head('op_title'), *reset([sl(k) for k in range(0, 21)] + [ok_s, cancel_s]), *selb, 'call_script oso_op_defaults :l30',
          # P19(R9): 정지 중에는 허용 수가 0이므로 머리 줄과 빈 줄은 지휘부 등급 기준(:l58), 편성 버튼만 허용 수(:l32). 정지 안내가 있으면 줄을 28 간격으로 내린다
          'call_script oso_op_allowed', 'assign :l32 reg0', f'store_mul :l58 oso_lv_command {cfg["facilities"]["command"]["patrols_per_level"]}', f'val_min :l58 {OP_MAX}',
          'assign reg1 oso_lv_command', 'assign reg2 :l58', f'assign reg3 {cfg["order_patrol"]["upkeep_pct"]}', *text('op_head', 60, 605),
          'try_begin', 'eq oso_confirm 0',
          'assign :l59 562', f'assign :l60 {ROW_P}', 'try_begin', '!eq oso_suspended 0', *text('op_susp', 60, 577), red, 'assign :l59 541', 'assign :l60 36', 'end_try']
    for k in range(OP_MAX):
        ld += [f'store_add :l61 :l59 {ROW_DY}', *row_button(mesh, place, 'l', ':l61', [f'eq :l30 {k}']), *keep(sl(k)), f'store_mul :l33 {k} {OP_W}', f'val_add :l33 {OP_BASE}', f'troop_get_slot :l34 {STORE} :l33', f'assign reg1 {k + 1}',
               'try_begin', 'gt :l34 0', *alive(':l34', ':l57'),
               'store_add :l35 :l33 %d' % F_STATE, f'troop_get_slot :l35 {STORE} :l35',
               *[x for st in (1, 2, 3, 6, 7) for x in ('try_begin', f'eq :l35 {st}', f'str_store_string 2 qstr_oso_op_st{st}', 'end_try')],
               'try_begin', 'ge :l35 2', f'!eq :l35 {ST_RETREAT}', 'store_add :l36 :l33 %d' % F_SAFE, f'troop_get_slot :l36 {STORE} :l36', 'gt :l36 0',
               'str_store_party_name 3 :l36', 'str_store_string 2 qstr_oso_op_stsafe', 'end_try',
               'store_add :l36 :l33 %d' % F_MISSION, f'troop_get_slot :l36 {STORE} :l36', *mname(':l36', 5),
               'party_get_num_companions reg2 :l34', 'store_add :l37 :l33 %d' % F_SIZE, f'troop_get_slot reg3 {STORE} :l37',
               'assign reg4 reg2', 'party_get_num_companion_stacks :l38 :l34',
               'try_for_range :l39 0 :l38', 'party_stack_get_num_wounded :l40 :l34 :l39', 'val_sub reg4 :l40', 'end_try',
               'party_get_num_prisoners reg5 :l34', *text('op_row', ROW_CX['l'], ':l59', TF_CENTER),
               ELSE, f'store_add :l37 :l33 {F_SIZE}', f'troop_get_slot reg3 {STORE} :l37', 'gt reg3 0',
               f'store_add :l35 :l33 {F_STATE}', f'troop_get_slot :l35 {STORE} :l35', 'assign :l37 reg3',
               f'call_script oso_op_avail {k}', 'assign reg4 reg0', 'assign reg5 reg1', f'assign reg1 {k + 1}', 'assign reg3 :l37',
               f'store_add :l35 :l33 {F_REST}', f'troop_get_slot :l36 {STORE} :l35', 'store_current_hours :l35', 'val_sub :l36 :l35',
               f'store_add :l35 :l33 {F_STATE}', f'troop_get_slot :l35 {STORE} :l35',
               'try_begin', f'eq :l35 {ST_WAIT}', 'gt :l36 0', 'assign reg4 :l36', *text('op_row_rest', ROW_CX['l'], ':l59', TF_CENTER),
               ELSE, f'!eq :l35 {ST_UNPAID}', f'!ge reg3 {cfg["order_patrol"]["min_size"]}', f'assign reg4 {cfg["order_patrol"]["min_size"]}', *text('op_row_small', ROW_CX['l'], ':l59', TF_CENTER),
               ELSE, f'eq :l35 {ST_WAIT}', *text('op_row_wait', ROW_CX['l'], ':l59', TF_CENTER),
               ELSE, f'eq :l35 {ST_UNPAID}', *text('op_row_unpaid', ROW_CX['l'], ':l59', TF_CENTER),
               ELSE, *text('op_row_base', ROW_CX['l'], ':l59', TF_CENTER), 'end_try',
               ELSE, f'gt :l58 {k}', *text('op_row_empty', ROW_CX['l'], ':l59', TF_CENTER),
               ELSE, *text('op_row_locked', ROW_CX['l'], ':l59', TF_CENTER), 'end_try',
               'try_begin', f'eq :l30 {k}', f'overlay_set_color reg20 {ROW_SEL}', 'end_try', 'val_sub :l59 :l60']
    # 고른 순찰대 설정
    ld += ['store_add reg1 :l30 1', *text('op_sel', 60, 432),
           *f_(F_SIZE, ':l46'), f'store_mul :l47 :l30 {RS_W}', f'val_add :l47 {RS_BASE}', f'troop_get_slot :l48 {STORE} :l47',
           'try_begin', 'gt :l46 0', 'assign reg1 :l46', 'assign reg2 :l48', *text('op_base', 60, 398), ELSE, *text('op_base_none', 60, 398), 'end_try',
           *tbutton('op_roster', 620, 398, sl(3)),
           *text('op_ret', 60, 362), 'create_number_box_overlay reg20 0 101', *place(420, 362), *keep(sl(5)), *f_(F_RET, ':l40'), 'overlay_set_val reg20 :l40',
           *text('op_radius', 520, 362), 'create_number_box_overlay reg20 1 51', *place(860, 362), *keep(sl(6)), *f_(F_RADIUS, ':l40'), 'overlay_set_val reg20 :l40',
           *text('op_mission', 60, 324), *f_(F_MISSION, ':l41')]
    for m in range(5):
        ld += [*tbutton(f'op_m{m}', 200 + 150 * m, 324, sl(7 + m if m < 4 else 17)), 'try_begin', f'eq :l41 {m}', red, 'end_try']
    ld += [*f_(F_ANCHOR, ':l42'), 'str_store_string 3 qstr_oso_op_fac_none', 'try_begin', 'gt :l42 0', 'str_store_party_name 3 :l42', 'end_try',
           'try_begin', 'eq :l41 4', *f_(F_XC, ':l42'), 'try_begin', 'gt :l42 0', 'str_store_party_name 3 :l42', 'end_try',
           *f_(F_XDAYS, ':l53'), 'assign reg1 :l53', *f_(F_XEND, ':l54'), 'try_begin', 'gt :l54 0', 'store_current_hours :l55', 'val_sub :l54 :l55', 'val_add :l54 23', 'val_div :l54 24', 'val_max :l54 0',
           'assign reg1 :l54', 'end_try', *text('op_xrow', 60, 284), *tbutton('op_next', 620, 284, sl(18)),
           *text('op_xdays', 60, 246), 'create_number_box_overlay reg20 1 61', *place(420, 246), *keep(sl(19)), 'overlay_set_val reg20 :l53', ELSE,
           *text('op_anchor', 60, 284), *tbutton('op_next', 620, 284, sl(11)), 'end_try',
           'try_begin', 'eq :l41 1', *f_(F_FAC, ':l43'), 'str_store_string 4 qstr_oso_op_fac_none', 'try_begin', 'gt :l43 0', 'str_store_faction_name 4 :l43', 'end_try',
           *text('op_fac', 60, 246), *tbutton('op_next', 620, 246, sl(12)), 'end_try',
           *text('op_note', 60, 208),
           'call_script oso_garrison_wage', 'try_begin', 'eq reg1 0', *text('op_wage', 60, 174), 'end_try',
           *f_(F_PARTY, ':l44'), *f_(F_STATE, ':l45')]
    # 기본 인원 앞 6개 병종: 현재/기본, 나머지는 '외 n개 병종'
    for i in range(6):
        ld += ['try_begin', f'gt :l48 {i}', f'store_add :l49 :l47 {1 + 2 * i}', f'troop_get_slot :l50 {STORE} :l49', 'val_add :l49 1',
               f'troop_get_slot :l51 {STORE} :l49', 'assign :l52 0',
               'try_begin', 'gt :l44 0', *alive(':l44', ':l57'), 'call_script oso_healthy :l44 :l50', 'assign :l52 reg0',
               'call_script oso_wounded :l44 :l50', 'val_add :l52 reg0', 'end_try',
               'str_store_troop_name 1 :l50', 'assign reg1 :l52', 'assign reg2 :l51', *text('op_entry', 60 + 300 * (i % 3), 140 - 28 * (i // 3)), 'end_try']
    ld += ['try_begin', 'gt :l48 6', 'store_sub reg1 :l48 6', *text('op_more', 60, 84), 'end_try',
           'try_begin', 'eq :l44 0', f'ge :l46 {cfg["order_patrol"]["min_size"]}', f'!eq :l45 {ST_UNPAID}', 'gt :l32 :l30', *gbutton('op_form', 250, 24, sl(13)),
           ELSE, 'gt :l44 0', f'eq :l45 {ST_ACTIVE}', *gbutton('op_back', 250, 24, sl(14)), 'end_try',
           'try_begin', 'or:gt :l44 0', 'gt :l46 0', f'!eq :l45 {ST_DISBAND}', *gbutton('op_disband', 520, 24, sl(15)), 'end_try',
           *gbutton('to_hq', 790, 24, sl(16)),
           ELSE, 'eq oso_confirm 10', 'store_add reg1 :l30 1', *panel(['store_add reg1 :l30 1', *ptext('op_cf_disband')]),
           'end_try']
    rn = ['try_begin', 'key_clicked 1',
          'try_begin', 'gt oso_confirm 0', 'assign oso_confirm 0', me, ELSE, f'start_presentation {HQ}', 'end_try', 'end_try']
    live = [*f_(F_PARTY, ':l44'), 'try_begin', 'gt :l44 0', *setf(F_TARGET, 0), 'call_script oso_op_set_ai :l30', 'end_try']
    # 기준 거점 다음: 요새에서 지금 거점보다 먼(같으면 번호가 큰) 거점 중 가장 가까운 것, 없으면 가장 가까운 것
    nxt_anchor = [*f_(F_ANCHOR, ':l42'), f'store_distance_to_party_from_party :l46 :l42 {SH}', 'assign :l47 -1', 'assign :l48 1000000',
                  f'try_for_range :l49 {c0} {c1}', f'store_distance_to_party_from_party :l50 :l49 {SH}',
                  'assign :l51 0', 'try_begin', 'gt :l50 :l46', 'assign :l51 1', ELSE, 'eq :l50 :l46', 'gt :l49 :l42', 'assign :l51 1', 'end_try',
                  'eq :l51 1', '!ge :l50 :l48', 'assign :l48 :l50', 'assign :l47 :l49', 'end_try',
                  'try_begin', 'eq :l47 -1', f'try_for_range :l49 {c0} {c1}', f'store_distance_to_party_from_party :l50 :l49 {SH}',
                  '!ge :l50 :l48', 'assign :l48 :l50', 'assign :l47 :l49', 'end_try', 'end_try', *setf(F_ANCHOR, ':l47')]
    # 추적 세력 다음: 지금 번호보다 큰 적대 세력, 없으면 처음부터
    nxt_fac = [*f_(F_FAC, ':l43'), 'call_script oso_op_faction', 'assign :l52 reg0', 'assign :l53 0',
               'try_for_range :l54 1 fac_noble_refugees', 'eq :l53 0', 'gt :l54 :l43', '!eq :l54 :l52', 'store_relation :l55 :l52 :l54', '!ge :l55 0',
               'assign :l53 :l54', 'end_try',
               'try_begin', 'eq :l53 0', 'try_for_range :l54 1 fac_noble_refugees', 'eq :l53 0', '!eq :l54 :l52', 'store_relation :l55 :l52 :l54', '!ge :l55 0',
               'assign :l53 :l54', 'end_try', 'end_try', *setf(F_FAC, ':l53')]
    ev = ['store_trigger_param_1 :l0', 'store_trigger_param_2 :l1', *selb,
          'try_begin', 'eq oso_confirm 0',
          *[x for k in range(OP_MAX) for x in on(sl(k), [f'troop_set_slot {STORE} {OP_SEL_SLOT} {k}', me])],
          *on(sl(3), ['store_add :l2 :l30 1', f'troop_set_slot {STORE} {RS_REQ} :l2', f'jump_to_menu {MENU}', 'presentation_set_duration 0']),
          *on(sl(5), [*setf(F_RET, ':l1')]),
          *on(sl(6), [*setf(F_RADIUS, ':l1'), *live]),
          *[x for m in range(4) for x in on(sl(7 + m), [*setf(F_MISSION, m), *setf(F_XEND, 0), *live, me])],
          *on(sl(17), ['call_script oso_op_xset :l30 0', *live, me]), *on(sl(18), ['call_script oso_op_xset :l30 1', *live, me]),
          *on(sl(19), [*setf(F_XDAYS, ':l1'), 'call_script oso_op_xset :l30 0', *live, me]),
          *on(sl(11), [*nxt_anchor, *live, me]), *on(sl(12), [*nxt_fac, *live, me]),
          *on(sl(13), ['call_script oso_op_form :l30', me]),
          *on(sl(14), [*setf(F_STATE, ST_REFILL), 'call_script oso_op_set_ai :l30', 'store_add reg1 :l30 1', 'display_message qstr_oso_op_returning 4474111', me]),
          *on(sl(15), ['assign oso_confirm 10', me]),
          *on(sl(16), [f'start_presentation {HQ}']),
          ELSE,
          *on(ok_s, [*f_(F_PARTY, ':l44'), 'try_begin', 'gt :l44 0', *alive(':l44', ':l57'),
                     *setf(F_STATE, ST_DISBAND), 'call_script oso_op_set_ai :l30',
                     # 이미 요새 옆이면 바로 해산
                     f'store_distance_to_party_from_party :l56 :l44 {SH}', 'try_begin', f'!ge :l56 {OP_ARRIVE}', 'call_script oso_op_home :l30', 'end_try',
                     # 파티가 없거나 사라졌으면(전멸 직후, P19 R4) 기록만 바로 지운다
                     ELSE, 'call_script oso_op_clear :l30', 'end_try',
                     'assign oso_confirm 0', me]),
          *on(cancel_s, ['assign oso_confirm 0', me]),
          'end_try']
    return ld, rn, ev


def p9_presentation(cfg, mesh, text, place, keep):
    """P9 보고서: 기록(trp_oso_store_1 100~)을 최근 것부터 15줄씩. 오버레이 860~862."""
    reset, head, tbutton, gbutton, panel, on, ptext = ui_kit(mesh, text, place, keep)
    row, num, on_num = ui_ext(mesh, text, place, keep)
    U_, n, me = REP_UI - UI_SLOT, cfg['log_size'], f'start_presentation {REPORT}'
    ld = [*head('rp_title'), *reset([U_, U_ + 1, U_ + 2]), f'troop_get_slot :l0 {STORE} {LOG_SLOT}', 'assign :l1 :l0', f'val_min :l1 {n}',
          f'store_add :l2 :l1 {REP_ROWS - 1}', f'val_div :l2 {REP_ROWS}', 'val_max :l2 1', f'troop_get_slot :l3 {STORE} {REP_PAGE}', 'val_clamp :l3 0 :l2',
          f'troop_set_slot {STORE} {REP_PAGE} :l3', 'assign reg1 :l1', 'store_add reg2 :l3 1', 'assign reg3 :l2', *text('rp_page', 560, 640),
          'try_begin', 'eq :l1 0', *text('rp_none', 60, 590), 'end_try',
          f'store_mul :l4 :l3 {REP_ROWS}']
    for r in range(REP_ROWS):
        ld += ['try_begin', f'store_add :l5 :l4 {r}', '!ge :l5 :l1', 'store_sub :l6 :l0 1', 'val_sub :l6 :l5', f'val_mod :l6 {n}', 'val_mul :l6 5',
               f'val_add :l6 {LOG_SLOT + 1}', f'troop_get_slot :l7 {STORE} :l6', *[x for d in (8, 9, 10, 11) for x in ('val_add :l6 1', f'troop_get_slot :l{d} {STORE} :l6')],
               'str_clear 1', 'try_begin', 'is_between :l8 8 11',
               *[x for i, f in enumerate(FACILITIES, 1) for x in ('try_begin', f'eq :l9 {i}', f'str_store_string 1 qstr_oso_fn_{f}', 'end_try')],
               ELSE, 'gt :l9 0', 'str_store_troop_name 1 :l9', 'end_try',
               'assign reg1 :l7', 'assign reg2 :l10', 'assign reg3 :l11',
               *[x for k in LOG_KINDS.values() for x in ('try_begin', f'eq :l8 {k}', *text(f'rp_{k}', 60, 590 - 30 * r), 'end_try')], 'end_try']
    ld += ['try_begin', 'gt :l3 0', *tbutton('gs_prev', 360, 110, U_), 'end_try',
           'store_sub :l12 :l2 1', 'try_begin', '!ge :l3 :l12', *tbutton('gs_next', 600, 110, U_ + 1), 'end_try', *gbutton('to_hq', 500, 24, U_ + 2)]
    rn = ['try_begin', 'key_clicked 1', f'start_presentation {HQ}', 'end_try']
    step = lambda d: [f'troop_get_slot :l3 {STORE} {REP_PAGE}', f'val_add :l3 {d}', f'troop_set_slot {STORE} {REP_PAGE} :l3', me]  # noqa: E731
    ev = ['store_trigger_param_1 :l0', *on(U_, step(-1)), *on(U_ + 1, step(1)), *on(U_ + 2, [f'start_presentation {HQ}'])]
    return ld, rn, ev


def p5_presentation(cfg, mesh, text, place, keep):
    """시설 화면: 공사 상태·유지비, 시설 8줄(선택은 붉은 글씨), 선택 시설 상세(현재·다음 효과, 비용·기간·유지비, 선행 조건, 못 짓는 이유),
    건설·공사 취소(확인 패널)·본부로. 슬롯 380~399."""
    reset, head, tbutton, gbutton, panel, on, ptext = ui_kit(mesh, text, place, keep)
    row, num, on_num = ui_ext(mesh, text, place, keep)
    ok_s, cancel_s = CONFIRM_SLOTS
    U = FC_UI - UI_SLOT
    sl = lambda k: U + k  # noqa: E731
    me = f'start_presentation {FACILITY}'
    n = len(FACILITIES)
    rk = lambda i: i if i < 10 else 3 + i      # noqa: E731  10~12는 건설·취소·본부로
    sel = lambda cond: ['try_begin', *cond, 'overlay_set_color reg20 %d' % 0xAA2200, 'end_try']  # noqa: E731
    fname = lambda reg_from, s_to: [x for i, f in enumerate(FACILITIES, 1) for x in (  # noqa: E731
        'try_begin', f'eq {reg_from} {i}', f'str_store_string {s_to} qstr_oso_fn_{f}', 'end_try')]
    gname = lambda reg_from, s_to: [x for i in range(len(GRADE_NAMES)) for x in (  # noqa: E731
        'try_begin', f'eq {reg_from} {i}', f'str_store_string {s_to} qstr_oso_grade_{i}', 'end_try')]
    load = [*head('fc_title'), *DONE_CHECK, *reset([sl(k) for k in range(0, 20)] + [ok_s, cancel_s]),
            f'val_clamp oso_fc_sel 1 {n + 1}',
            'call_script oso_upkeep', 'assign reg1 reg0', *text('fc_upkeep', 560, 640),
            'try_begin', '!eq oso_suspended 0', *text('fc_susp', 560, 600), 'overlay_set_color reg20 %d' % 0xAA2200, 'end_try',
            'try_begin', 'gt oso_build_fac 0', *fname('oso_build_fac', 1), 'assign reg1 oso_build_lv', 'store_current_hours :l1',
            'store_sub reg2 oso_build_done :l1', 'val_max reg2 0', *text('fc_building', 60, 600),
            ELSE, *text('fc_idle', 60, 600), 'end_try',
            'try_begin', 'eq oso_confirm 0',
            # 시설 줄
            *[x for i, f in enumerate(FACILITIES, 1) for x in (
                f'call_script oso_fac_info {i}', f'str_store_string 1 qstr_oso_fn_{f}', 'assign :l2 reg0', 'assign :l3 reg1', *gname(':l2', 2),
                'assign reg1 :l2', 'assign reg2 :l3',
                *row('fc_row', 's', 550 - ROW_P * (i - 1), sl(rk(i)), [f'eq oso_fc_sel {i}']))],
            # 상세
            'call_script oso_fac_info oso_fc_sel', *[f'assign :l{10 + j} reg{j}' for j in range(8)],
            *fname('oso_fc_sel', 1), *gname(':l10', 2), 'assign reg1 :l10', *text('fc_sel', 440, 555),
            'call_script oso_fac_effect oso_fc_sel :l10', *text('fc_now', 440, 520),
            'try_begin', '!ge :l10 :l11', 'store_add :l20 :l10 1', 'call_script oso_fac_effect oso_fc_sel :l20', *text('fc_next', 440, 490),
            'assign reg1 :l12', 'assign reg2 :l13', 'assign reg3 :l17', *text('fc_cost', 440, 460), *text('fc_upkeep_add', 440, 430),
            ELSE, *text('fc_next_max', 440, 490), 'end_try',
            'try_begin', 'gt :l15 0', *fname(':l15', 3), 'str_store_string 5 qstr_oso_fc_req_ok',
            'try_begin', 'eq :l14 0', 'str_store_string 5 qstr_oso_fc_req_no', 'end_try', 'assign reg1 :l16', *text('fc_req', 440, 400), 'end_try',
            # 건설 가능 여부와 이유
            'try_begin', 'ge :l10 :l11', *text('fc_why_max', 440, 365),
            ELSE, 'gt oso_build_fac 0', *text('fc_why_busy', 440, 365),
            ELSE, 'eq :l14 0', *text('fc_why_req', 440, 365),
            ELSE, '!ge oso_funds :l12', *text('fc_why_funds', 440, 365),
            ELSE, *gbutton('fc_build', 250, 24, sl(10)), 'end_try',
            'try_begin', 'gt oso_build_fac 0', *gbutton('fc_cancel', 500, 24, sl(11)), 'end_try',
            *gbutton('to_hq', 750, 24, sl(12)),
            ELSE, 'eq oso_confirm 7',
            *panel(['call_script oso_fac_info oso_fc_sel', 'assign :l20 reg0', 'val_add :l20 1', 'assign :l21 reg2', 'assign :l22 reg3',
                    *fname('oso_fc_sel', 1), 'assign reg1 :l20', 'assign reg2 :l21', 'assign reg3 :l22', *ptext('fc_cf_build')]),
            ELSE, 'eq oso_confirm 8',
            *panel([*fname('oso_build_fac', 1), 'assign reg1 oso_build_lv', f'store_mul reg2 oso_build_paid {cfg["cancel_refund_pct"]}',
                    'val_div reg2 100', *ptext('fc_cf_cancel')]),
            'end_try']
    run = ['try_begin', 'key_clicked 1',
           'try_begin', 'gt oso_confirm 0', 'assign oso_confirm 0', me, ELSE, f'start_presentation {HQ}', 'end_try', 'end_try']
    ev = ['store_trigger_param_1 :l0',
          'try_begin', 'eq oso_confirm 0',
          *[x for i in range(1, n + 1) for x in on(sl(rk(i)), [f'assign oso_fc_sel {i}', me])],
          *on(sl(10), ['assign oso_confirm 7', me]), *on(sl(11), ['assign oso_confirm 8', me]),
          *on(sl(12), [f'start_presentation {HQ}']),
          ELSE,
          *on(ok_s, ['try_begin', 'eq oso_confirm 7', 'call_script oso_build_start oso_fc_sel', ELSE, 'call_script oso_build_cancel', 'end_try',
                     'assign oso_confirm 0', me]),
          *on(cancel_s, ['assign oso_confirm 0', me]),
          'end_try']
    return load, run, ev


def extract(ops, S, a_sym, b_sym, allowed, what):
    """연산 목록에서 기호 a_sym ~ b_sym 구간을 떼어 온다(각 표식 하나, 허용 연산만)."""
    from pf_hooks import opname
    if S.count(a_sym) != 1 or S.count(b_sym) != 1:
        raise PortError(f'{what}: 구간 표식이 하나가 아니다 ({S.count(a_sym)}, {S.count(b_sym)})')
    a, b = S.index(a_sym), S.index(b_sym)
    if a >= b:
        raise PortError(f'{what}: 구간 순서가 예상과 다르다')
    return a, b


def p3_extract(out, sb, N, kinds, cfg):
    """원본에서 떼어 오는 것: 작전실 변환 명성 공식(대화), 기본 승급 비용(game_get_upgrade_cost 앞부분), 기사단별 변환 원본(get_knighthood_order_info),
    병종 승급 관계로 만든 원본 계열 단계(빌드 때 고정. 엔진에 승급 대상을 바꾸는 연산이 없다)."""
    sys.path.insert(0, os.path.join(HERE, '..', 'pctf'))
    import phase0_audit as pa
    from pf_hooks import sym, opname
    asm_kinds = dict(kinds); asm_kinds[20] = 'mesh'
    # 1) 변환 명성 공식
    hits = []
    for f, where, ops in pa.walk(out):
        if f == 'conversation':
            S = [sym(o, N, asm_kinds) for o in ops]
            if CONV_FROM in S:
                hits.append((where, ops, S))
    if len(hits) != 1:
        raise PortError(f'작전실 변환 공식 위치 {len(hits)}개(1개여야 함)')
    _, ops, S = hits[0]
    a, b = extract(ops, S, CONV_FROM, CONV_TO, CONV_OPS, '작전실 변환 공식')
    conv = ops[a:b + 1]
    bad = sorted({opname(o[0] & 0x3FFFFFFF) for o in conv} - CONV_OPS)
    if bad:
        raise PortError(f'작전실 변환 공식에 허용 밖 연산: {bad}')
    # 2) 기본 승급 비용
    h = [i for i, x in enumerate(sb) if x.split()[:1] == [UPC_SRC] and len(x.split()) == 2]
    if len(h) != 1:
        raise PortError(f'{UPC_SRC} 위치 {len(h)}개')
    ops, _ = parse_block(sb[h[0] + 1].split(), 0); S = [sym(o, N, asm_kinds) for o in ops]
    a, b = extract(ops, S, UPC_FROM, UPC_LAST, UPC_OPS, UPC_SRC)
    if S[b + 1] != 'end_try':
        raise PortError(f'{UPC_SRC}: 기본 비용 구간 끝이 예상과 다르다')
    upc = ops[a:b + 2]
    bad = sorted({opname(o[0] & 0x3FFFFFFF) for o in upc} - UPC_OPS)
    if bad:
        raise PortError(f'{UPC_SRC} 기본 비용 구간에 허용 밖 연산: {bad}')
    # 3) 기사단별 변환 원본
    T = N['trp']
    h = [i for i, x in enumerate(sb) if x.split()[:1] == ['get_knighthood_order_info'] and len(x.split()) == 2]
    ops, _ = parse_block(sb[h[0] + 1].split(), 0); S = [sym(o, N, asm_kinds) for o in ops]
    kn0, cko = T.index('trp_dragon_knight'), T.index('trp_player_knight')
    src = {}
    for k in range(kn0, cko):
        i = S.index(f'eq :l0 {T[k]}') if f'eq :l0 {T[k]}' in S else -1
        if i < 0 or not (S[i + 1].startswith('assign reg21 trp_') and S[i + 2].startswith('assign reg22 trp_')):
            raise PortError(f'get_knighthood_order_info에서 {T[k]}의 변환 원본을 찾지 못함')
        src[k] = (T.index(S[i + 1].split()[2]), T.index(S[i + 2].split()[2]))
    # 4) 원본 계열(조상: 같은 세력·영웅 아님) 단계
    TL = read_lines(os.path.join(out, 'troops.txt')); info = {}
    for k, x in enumerate(TL):
        t = x.split()
        if t[:1] and t[0].startswith('trp_') and len(t) >= 10 and t[0] in T:
            info[T.index(t[0])] = dict(flags=int(t[4]), fac=int(t[7]), up=[int(t[8]), int(t[9])], lv=int(TL[k + 2].split()[-1]))
    parents = {}
    for i, d in info.items():
        for u in d['up']:
            if u:
                parents.setdefault(u, []).append(i)
    lines = {}
    for k, (sk, ss) in src.items():
        S_ = set()
        for st in {sk, ss}:
            S_.add(st); stack = [st]; depth = {st: 0}
            while stack:
                x = stack.pop()
                if depth[x] >= 10:
                    continue
                for p_ in parents.get(x, []):
                    if p_ not in S_ and info[p_]['fac'] == info[st]['fac'] and not info[p_]['flags'] & 16:
                        S_.add(p_); depth[p_] = depth[x] + 1; stack.append(p_)
        edges = sorted({(f, t) for f in S_ for t in info[f]['up'] if t and t in S_ and t != f}, key=lambda e: (-info[e[0]]['lv'], e))
        bad = [T[i] for i in S_ if any(a_ <= i < b_ for a_, b_ in PCTF_RANGES)]
        if bad:
            raise PortError(f'{T[k]} 원본 계열에 PCTF 비용 범위 병종: {bad}')
        if len(edges) > LINE_MAX:
            raise PortError(f'{T[k]} 원본 계열 단계 {len(edges)}개 > 화면 {LINE_MAX}줄')
        lines[k] = edges
    return conv, upc, src, lines, info


def p3_presentation(cfg, mesh, text, place, keep):
    """승급소: 탭(변환·원본 계열 승급), 대상(부대·주둔군), 변환 줄 2개·지불 방식·수량, 원본 계열 단계 줄·수량·가능한 모두. 슬롯 310~340."""
    reset, head, tbutton, gbutton, panel, on, ptext = ui_kit(mesh, text, place, keep)
    row, num, on_num = ui_ext(mesh, text, place, keep)
    ok_s, cancel_s = CONFIRM_SLOTS
    U = PM_UI - UI_SLOT                       # keep/on은 UI_SLOT 기준 번호를 받는다
    sl = lambda k: U + k  # noqa: E731
    me = f'start_presentation {PROMOTE}'
    sel = lambda cond: ['try_begin', *cond, 'overlay_set_color reg20 %d' % 0xAA2200, 'end_try']  # noqa: E731  선택 표시(붉은 글씨)
    row_btn = lambda q, y, k, cond: row(q, 'l', y, sl(k), cond)  # noqa: E731
    qty_row = lambda y, maxv: [  # noqa: E731
        *text('rc_qty', 60, y), *num(1, None, 130, y, sl(8), 'oso_pm_qty'),
        *[x for i, q in enumerate(QTYS) for x in tbutton(f'qty_{q}', 290 + 70 * i, y, sl(9 + i))], *tbutton('rc_max', 290 + 70 * len(QTYS), y, sl(14))]
    # 수량 글자 상자: 값과 합계 줄(sl(29))만 고친다
    qty_line = lambda plan: [f'call_script {plan}', 'assign :l31 reg34', 'assign :l33 reg33', f'val_min :l31 {QTY_MAX}', 'val_min oso_pm_qty :l31',  # noqa: E731
                             'store_mul reg1 :l33 oso_pm_qty', 'assign reg2 :l31', 'overlay_set_text :l6 qstr_oso_pm_line_total']
    qty_set = ['assign oso_pm_qty :l1', f'troop_get_slot :l6 {STORE} {UI_SLOT + sl(29)}',
               'try_begin', 'eq oso_pm_tab 1', *qty_line('oso_line_plan oso_pm_row'),
               ELSE, 'eq oso_pm_row 2', *qty_line('oso_squire_plan'),
               ELSE, 'call_script oso_convert_plan', 'assign :l31 reg32', f'val_min :l31 {QTY_MAX}', 'val_min oso_pm_qty :l31', 'call_script oso_convert_plan',
               'assign reg1 reg35', 'assign reg2 reg36', 'assign reg3 reg38', 'assign reg4 reg37', 'assign reg5 reg39', 'overlay_set_text :l6 qstr_oso_pm_conv_plan', 'end_try']
    clamp = lambda maxv: [f'val_min {maxv} {QTY_MAX}', 'try_begin', f'ge {maxv} 1', f'store_add :l16 {maxv} 1', 'val_clamp oso_pm_qty 1 :l16', ELSE,  # noqa: E731
                          'assign oso_pm_qty 0', 'end_try']
    load = [*head('pm_title'), *reset([sl(k) for k in range(0, 31)] + [ok_s, cancel_s]),
            'troop_get_slot :l1 trp_player 7', 'troop_get_slot :l2 trp_player 156', 'val_sub :l1 :l2', 'val_max :l1 0', 'assign reg1 :l1',
            *text('pm_renown', 420, 640), 'call_script qgp_count', 'assign reg1 reg0', *text('pm_gems', 720, 640),
            'call_script oso_lines :l22',
            'try_begin', 'eq oso_confirm 0',
            *gbutton('pm_tab_conv', 150, 590, sl(0)), *sel(['eq oso_pm_tab 0']), *gbutton('pm_tab_line', 370, 590, sl(1)), *sel(['eq oso_pm_tab 1']),
            *gbutton('pm_party', 640, 590, sl(2)), *sel(['eq oso_pm_party 0']), *gbutton('pm_garrison', 860, 590, sl(3)), *sel(['eq oso_pm_party 1']),
            'str_store_string 3 qstr_oso_pm_tab_conv', 'try_begin', 'eq oso_pm_tab 1', 'str_store_string 3 qstr_oso_pm_tab_line', 'end_try',
            'try_begin', 'eq oso_pm_party 0', *text('pm_where_party', 60, 545), ELSE, *text('pm_where_garrison', 60, 545), 'end_try',
            'try_begin', 'eq oso_pm_tab 0',
            # 변환 줄 2개(기사·하사관)
            'assign :l30 oso_pm_row',
            *[x for r in (0, 1) for x in (
                f'assign oso_pm_row {r}', 'call_script oso_convert_plan',
                f'str_store_troop_name 1 reg30', f'str_store_troop_name 2 reg31', 'assign reg1 reg32', 'assign reg2 reg33', 'assign reg3 reg34',
                *row_btn('pm_conv_row', 500 - ROW_P * r, 4 + r, [f'eq :l30 {r}']))],
            'assign oso_pm_row :l30',
            'call_script oso_squire_plan', 'str_store_troop_name 1 reg30', 'str_store_troop_name 2 reg31', 'assign reg1 reg32', 'assign reg2 reg33',
            *row_btn('pm_squire_row', 500 - ROW_P * 2, 28, ['eq :l30 2']),
            'try_begin', 'eq oso_pm_row 2',
            'assign :l31 reg34', 'assign :l33 reg33', *clamp(':l31'),
            'try_begin', 'ge :l31 1', *qty_row(328, ':l31'), 'store_mul reg1 :l33 oso_pm_qty', 'assign reg2 :l31', *text('pm_line_total', 60, 282), *keep(sl(29)),
            *gbutton('pm_go', 250, 24, sl(15)),
            ELSE, *text('pm_squire_none', 60, 328), 'end_try',
            ELSE,
            *tbutton('pm_mode_gem', 60, 374, sl(6)), *sel(['eq oso_pm_mode 0']),
            *tbutton('pm_mode_renown', 240, 374, sl(7)), *sel(['eq oso_pm_mode 1']),
            'call_script oso_convert_plan', 'assign :l31 reg32', *clamp(':l31'), 'call_script oso_convert_plan',
            'try_begin', 'ge :l31 1', *qty_row(328, ':l31'),
            'assign reg1 reg35', 'assign reg2 reg36', 'assign reg3 reg38', 'assign reg4 reg37', 'assign reg5 reg39', *text('pm_conv_plan', 60, 282), *keep(sl(29)),
            *gbutton('pm_go', 250, 24, sl(15)),
            ELSE, *text('pm_conv_none', 60, 328), 'end_try', 'end_try',
            ELSE,
            # 원본 계열 단계 줄
            f'troop_get_slot :l32 {STORE} {LINE_SLOT}',
            *[x for i in range(LINE_MAX) for x in (
                'try_begin', f'gt :l32 {i}', f'call_script oso_line_plan {i}', 'str_store_troop_name 1 reg30', 'str_store_troop_name 2 reg31',
                'assign reg1 reg32', 'assign reg2 reg33', *row_btn('pm_line_row', 500 - ROW_P * i, 20 + i, [f'eq oso_pm_row {i}']),
                'end_try')],
            'try_begin', 'eq :l32 0', *text('pm_line_none', 60, 480),
            ELSE, 'call_script oso_line_plan oso_pm_row', 'assign :l31 reg34', 'assign :l33 reg33', *clamp(':l31'),
            'try_begin', 'ge :l31 1', *qty_row(158, ':l31'),
            'store_mul reg1 :l33 oso_pm_qty', 'assign reg2 :l31', *text('pm_line_total', 60, 116), *keep(sl(29)),
            *gbutton('pm_go', 250, 24, sl(15)),
            ELSE, *text('pm_line_cant', 60, 158), 'end_try',
            *gbutton('pm_all', 500, 24, sl(16)),
            'end_try',
            'end_try',
            *gbutton('to_hq', 750, 24, sl(17)),
            # 확인 패널
            ELSE, 'eq oso_confirm 4',
            *panel(['call_script oso_convert_plan', 'store_add :l34 reg36 reg37',
                    'try_begin', 'gt :l34 0', 'str_store_troop_name 1 reg30', 'str_store_troop_name 2 reg31', 'assign reg1 :l34',
                    'assign reg2 reg35', 'assign reg3 reg38', 'assign reg4 reg39', *ptext('pm_cf_conv'), ELSE, *ptext('pm_cf_zero'), 'end_try']),
            ELSE, 'eq oso_confirm 5',
            *panel(['call_script oso_line_plan oso_pm_row', 'assign :l34 oso_pm_qty', 'val_min :l34 reg34',
                    'try_begin', 'gt :l34 0', 'str_store_troop_name 1 reg30', 'str_store_troop_name 2 reg31', 'assign reg1 :l34',
                    'store_mul reg2 :l34 reg33', 'assign reg3 oso_funds', 'store_sub reg4 oso_funds reg2', *ptext('pm_cf_line'),
                    ELSE, *ptext('pm_cf_zero'), 'end_try']),
            ELSE, 'eq oso_confirm 12',
            *panel(['call_script oso_squire_plan', 'assign :l34 oso_pm_qty', 'val_min :l34 reg34',
                    'try_begin', 'gt :l34 0', 'str_store_troop_name 1 reg30', 'str_store_troop_name 2 reg31', 'assign reg1 :l34',
                    'store_mul reg2 :l34 reg33', 'assign reg3 oso_funds', 'store_sub reg4 oso_funds reg2', *ptext('pm_cf_line'),
                    ELSE, *ptext('pm_cf_zero'), 'end_try']),
            ELSE, 'eq oso_confirm 6',
            *panel(['call_script oso_line_all 0', 'assign :l34 reg0', 'assign reg2 reg1', 'assign reg1 :l34',
                    'try_begin', 'gt :l34 0', *ptext('pm_cf_all'), ELSE, *ptext('pm_cf_zero'), 'end_try']),
            'end_try']
    run = ['try_begin', 'key_clicked 1',
           'try_begin', 'gt oso_confirm 0', 'assign oso_confirm 0', me, ELSE, f'start_presentation {HQ}', 'end_try', 'end_try']
    ev = ['store_trigger_param_1 :l0', 'store_trigger_param_2 :l1',
          'try_begin', 'eq oso_confirm 0',
          *on(sl(0), ['assign oso_pm_tab 0', 'assign oso_pm_row 0', 'assign oso_pm_qty 1', me]),
          *on(sl(1), ['assign oso_pm_tab 1', 'assign oso_pm_row 0', 'assign oso_pm_qty 1', me]),
          *on(sl(2), ['assign oso_pm_party 0', 'assign oso_pm_qty 1', me]), *on(sl(3), ['assign oso_pm_party 1', 'assign oso_pm_qty 1', me]),
          *on(sl(4), ['assign oso_pm_row 0', 'assign oso_pm_qty 1', me]), *on(sl(5), ['assign oso_pm_row 1', 'assign oso_pm_qty 1', me]), *on(sl(28), ['assign oso_pm_row 2', 'assign oso_pm_qty 1', me]),
          *on(sl(6), ['assign oso_pm_mode 0', me]), *on(sl(7), ['assign oso_pm_mode 1', me]),
          *on_num(sl(8), 1, QTY_MAX + 1, 'oso_pm_qty', qty_set),
          *[x for i, q in enumerate(QTYS) for x in on(sl(9 + i), [f'assign oso_pm_qty {q}', me])],
          *on(sl(14), ['assign oso_pm_qty 999999', me]),
          *on(sl(15), ['assign :l3 4', 'try_begin', 'eq oso_pm_tab 1', 'assign :l3 5', ELSE, 'eq oso_pm_row 2', 'assign :l3 12', 'end_try', 'call_script oso_pm_plan :l3', me]),
          *on(sl(16), ['call_script oso_pm_plan 6', me]),
          *on(sl(17), [f'start_presentation {HQ}']),
          *[x for i in range(LINE_MAX) for x in on(sl(20 + i), [f'assign oso_pm_row {i}', 'assign oso_pm_qty 1', me])],
          ELSE,
          *on(ok_s, ['try_begin', 'eq oso_confirm 4', 'call_script oso_convert_do',
                     ELSE, 'eq oso_confirm 5', 'call_script oso_line_do oso_pm_row oso_pm_qty',
                     ELSE, 'eq oso_confirm 12', 'call_script oso_squire_do oso_pm_qty',
                     ELSE, 'eq oso_confirm 6', 'call_script oso_line_all 1', 'end_try', 'assign oso_confirm 0', me]),
          *on(cancel_s, ['assign oso_confirm 0', me]),
          'end_try']
    return load, run, ev


def ui_kit(mesh, text, place, keep):
    """화면 공통 도구: 슬롯 비우기, 머리(검사·제목·자금), 글자·게임 버튼, 확인 패널, 이벤트 분기, 패널 문구."""
    ok_s, cancel_s = CONFIRM_SLOTS

    def reset(slots):
        return [f'troop_set_slot {STORE} {UI_SLOT + k} -1' for k in slots]

    def head(title):
        # 사용 불가면 닫는다. :l20·:l21 = 변환 원본(기사·하사관), :l22·:l23 = 기사·하사관
        return ['presentation_set_duration 999999', 'set_fixed_point_multiplier 1000',
                'call_script oso_validate 1', 'try_begin', '!eq reg0 0', 'presentation_set_duration 0', 'end_try',
                'assign :l20 reg4', 'assign :l21 reg5', 'assign :l22 reg1', 'assign :l23 reg2',
                *text(title, 500, 690, TF_CENTER | TF_OUTLINE), 'assign reg1 oso_funds', *text('hq_funds', 60, 640)]

    def tbutton(q, x, y, slot, w=None):  # 작은 버튼: 게임 버튼을 글자 길이에 맞춰 줄인 것(x = 왼쪽 끝, y = 같은 줄 글자의 y). 글자만 있는 버튼은 쓰지 않는다(A120)
        w = w or max(56, 12 * len(TEXT_OF[q]) + 36)
        return [f'create_game_button_overlay reg20 qstr_oso_{q}', f'position_set_x 1 {w}', f'position_set_y 1 {TB_H}', 'overlay_set_size reg20 1',
                *place(x + w // 2, y + 13 - TB_H // 2), *keep(slot)]

    def gbutton(q, x, y, slot):
        return [f'create_game_button_overlay reg20 qstr_oso_{q}', *place(x, y), *keep(slot)]

    def panel(body):
        # A121: 원본 예/아니오 팝업과 같은 판(message_window)·긴 버튼(longer_button). 글자·버튼이 판 위에 그려지도록 본문은 만들지 않는다
        x, y, w, h = POPUP
        return [f'create_mesh_overlay reg20 {mesh["mesh_oso_popup"]}', f'position_set_x 1 {w * 1000 // 693}', f'position_set_y 1 {h * 1000 // 436}',
                'overlay_set_size reg20 1', *place(x, y), *body,
                *pbutton('ok', POPUP_OK_Y, ok_s), *pbutton('cancel', POPUP_CANCEL_Y, cancel_s)]

    def pbutton(q, y, slot):
        w, h = POPUP_BTN
        return [*image_button(mesh, place, 500 - w // 2, y, w, h), *keep(slot), *text(q, 500, y + h // 2 - 13, TF_CENTER)]

    def ptext(q, x=500, y=POPUP_TEXT_Y):
        return text(q, x, y, TF_CENTER)

    def on(slot, acts):
        return [f'troop_get_slot :l2 {STORE} {UI_SLOT + slot}', 'try_begin', 'eq :l0 :l2', *acts, 'end_try']
    return reset, head, tbutton, gbutton, panel, on, ptext


ROW_X = {'s': 60, 'l': 50}      # 줄 왼쪽 끝. 글자는 가운데
ROW_CX = {k: ROW_X[k] + w // 2 for k, w in ROW_WIDTHS.items()}


def row_button(mesh, place, k, y, cond):
    """목록 줄(A122): 파티 화면 부대 목록과 같은 줄. 고른 줄(cond)은 눌린 모양. y는 같은 줄 글자의 y(지역 변수면 ROW_DY를 더해 넣는다)."""
    n, d = mesh[f'mesh_oso_row_{k}'], mesh[f'mesh_oso_row_{k}_down']
    return ['try_begin', *cond, f'create_image_button_overlay reg20 {d} {d}', ELSE, f'create_image_button_overlay reg20 {n} {d}', 'end_try',
            'position_set_x 1 1000', 'position_set_y 1 1000', 'overlay_set_size reg20 1', *place(ROW_X[k], y + ROW_DY if isinstance(y, int) else y)]


def image_button(mesh, place, x, y, w, h):
    """longer_button 이미지 버튼: 몸통 왼쪽 아래 (x, y), 너비 w, 높이 h(실측 2026-11-30: 크기 1000 = 몸통 700 x 75, 몸통 아래가 기준점보다 2 아래).
    y가 지역 변수면 2를 더한 값을 넣어 부른다."""
    return [f'create_image_button_overlay reg20 {mesh["mesh_oso_button"]} {mesh["mesh_oso_button_down"]}',
            f'position_set_x 1 {w * 1000 // 700}', f'position_set_y 1 {h * 1000 // 75}', 'overlay_set_size reg20 1', *place(x, y + 2 if isinstance(y, int) else y)]


def ui_ext(mesh, text, place, keep):
    """목록 줄 버튼과 숫자 입력칸(A120). row: 긴 버튼 + 왼쪽 정렬 글자(끝의 reg20 = 글자, 선택 색을 칠하는 곳).
    num: 다섯 자리 이상이 들어갈 수 있으면 글자 상자(숫자 상자는 폭을 못 바꿔 네 자리까지만 보임), 아니면 숫자 상자. on_num: 그 이벤트."""
    def row(q, k, y, slot, cond):
        return [*row_button(mesh, place, k, y, cond), *keep(slot), *text(q, ROW_CX[k], y, TF_CENTER), 'try_begin', *cond, f'overlay_set_color reg20 {ROW_SEL}', 'end_try']

    def num(lo, hi, x, y, slot, val, w=100):
        if isinstance(hi, int) and hi <= 10000:
            return [f'create_number_box_overlay reg20 {lo} {hi}', *place(x, y), *keep(slot), f'overlay_set_val reg20 {val}']
        return ['create_simple_text_box_overlay reg20', f'position_set_x 1 {w}', 'position_set_y 1 900', 'overlay_set_size reg20 1', *place(x, y + 3), *keep(slot),
                f'assign reg19 {val}', 'overlay_set_text reg20 qstr_oso_num']

    def on_num(slot, lo, hi, val, acts):
        # 글자 상자는 Enter나 바깥을 누를 때만 이벤트가 온다(실측). 화면을 다시 열면 함께 누른 버튼이 사라지므로 글자만 고친다
        get = f'troop_get_slot :l2 {STORE} {UI_SLOT + slot}'
        if hi <= 10000 and lo == 0:
            return [get, 'try_begin', 'eq :l0 :l2', *acts, 'end_try']
        return [get, 'try_begin', '!eq :l2 -1', 'eq :l0 :l2', f'assign :l1 {val}',
                'try_begin', 'str_is_integer 0', 'str_to_num :l1 0 0', 'end_try', f'val_clamp :l1 {lo} {hi}', *acts,
                get, f'assign reg19 {val}', 'overlay_set_text :l2 qstr_oso_num', 'end_try']
    return row, num, on_num


def p2_presentations(cfg, mesh, text, place, keep):
    """P2 화면: 모집소·재정. 각 화면은 (불러오기, 매 프레임, 이벤트) 연산 기호 목록을 돌려준다.
    확인 패널: 실행 버튼이 oso_confirm(1 모집, 2 입금, 3 인출)을 켜고 화면을 다시 열면, 불러오기 끝에 겹침 판·문구·확인·취소를 만든다.
    패널이 떠 있는 동안 이벤트는 확인·취소만 받는다. 불러오기 첫머리에서 이 화면이 쓰는 슬롯을 -1로 비워 지난 화면의 번호와 섞이지 않게 한다."""
    mk, ms = cfg['recruit']['wage_mul_knight'], cfg['recruit']['wage_mul_sergeant']
    ok_s, cancel_s = CONFIRM_SLOTS
    reset, head, tbutton, gbutton, panel, on, ptext = ui_kit(mesh, text, place, keep)
    row, num, on_num = ui_ext(mesh, text, place, keep)

    # ---------------- 모집소 (슬롯 40~52)
    me = f'start_presentation {RECRUIT}'
    ar_regs = [f'party_get_num_companions reg1 {SH}', 'assign reg2 oso_ar_target', 'assign reg3 oso_ar_day', 'assign reg4 oso_ar_min']
    ar_set = lambda k, lo, hi: [f'assign oso_ar_{k} :l1', f'val_clamp oso_ar_{k} {lo} {hi}', *ar_regs, 'str_store_string 1 qstr_oso_ar_state',  # noqa: E731
                                f'troop_get_slot :l6 {STORE} {UI_SLOT + 57}', 'overlay_set_text :l6 1']
    sel = lambda v, k: ['try_begin', f'eq oso_{v} {k}', 'overlay_set_color reg20 %d' % 0xAA2200, 'end_try']  # noqa: E731
    rc = [*head('rc_title'), *reset(list(range(40, 60)) + [ok_s, cancel_s]),
          'call_script oso_recruit_calc', 'assign :l10 reg10', 'assign :l11 reg11', 'assign :l12 reg12', 'assign :l13 reg13',
          'assign :l14 reg14', 'assign :l15 reg15', f'val_min :l14 {QTY_MAX}',
          'try_begin', 'ge :l14 1', 'store_add :l16 :l14 1', 'val_clamp oso_rc_qty 1 :l16', ELSE, 'assign oso_rc_qty 0', 'end_try',
          f'party_get_num_companions :l1 {SH}', 'call_script oso_garrison_limit', 'assign reg2 reg0', 'assign reg1 :l1',
          *text('hq_garrison', 560, 640),
          # 패널이 떠 있으면 본문을 만들지 않는다(2026-11-28 게임 내: 글자 버튼은 메시 판 위에 그려져 패널을 뚫고 보임)
          'try_begin', 'eq oso_confirm 0',
          *gbutton('rc_knight', 150, 580, 40), *sel('rc_troop', 0), *gbutton('rc_sergeant', 350, 580, 41), *sel('rc_troop', 1),
          *gbutton('rc_party', 620, 580, 42), *sel('rc_dest', 0), *gbutton('rc_garrison', 840, 580, 43), *sel('rc_dest', 1),
          'store_character_level :l17 :l10', 'str_store_troop_name 1 :l10', 'assign reg1 :l17', *text('rc_troop', 60, 515),
          'assign reg1 :l11', 'assign reg2 :l12', f'assign reg3 {mk}', 'try_begin', 'eq oso_rc_troop 1', f'assign reg3 {ms}', 'end_try',
          *text('rc_wage', 60, 485),
          'str_store_troop_name 2 :l20', 'try_begin', 'eq oso_rc_troop 1', 'str_store_troop_name 2 :l21', 'end_try',
          *text('rc_path', 60, 455),
          'assign reg1 :l13', 'try_begin', 'eq oso_rc_dest 0', *text('rc_to_party', 60, 425), ELSE, *text('rc_to_garrison', 60, 425), 'end_try',
          'assign reg1 :l14', 'try_begin', 'eq :l15 1', *text('rc_max_funds', 60, 395),
          ELSE, 'eq :l15 2', *text('rc_max_party', 60, 395), ELSE, *text('rc_max_garrison', 60, 395), 'end_try',
          'try_begin', 'ge :l14 1',
          *text('rc_qty', 60, 330), *num(1, None, 130, 330, 44, 'oso_rc_qty'),
          *[x for i, q in enumerate(QTYS) for x in tbutton(f'qty_{q}', 290 + 70 * i, 330, 45 + i)],
          *tbutton('rc_max', 290 + 70 * len(QTYS), 330, 50),
          'store_mul :l18 :l12 oso_rc_qty', 'store_mul :l19 :l11 oso_rc_qty', 'assign reg1 :l18', 'assign reg2 :l19', *text('rc_total', 60, 280), *keep(58),
          *gbutton('rc_go', 300, 24, 51),
          ELSE, *text('rc_none', 60, 330), 'end_try',
          # P15 자동 보충(슬롯 53~57)
          *text('ar_head', 60, 235), 'try_begin', 'eq oso_ar_on 1', *tbutton('ap_on', 700, 235, 53), 'overlay_set_color reg20 %d' % 0xAA2200, ELSE, *tbutton('ap_off', 700, 235, 53), 'end_try',
          *text('ar_target', 60, 198), *num(1, 10001, 265, 198, 54, 'oso_ar_target', 85),
          *text('ar_day', 385, 198), *num(0, 1001, 550, 198, 55, 'oso_ar_day', 100),
          *text('ar_min', 650, 198), *num(0, 10000001, 815, 198, 56, 'oso_ar_min', 115),
          *ar_regs, *text('ar_state', 60, 158), *keep(57),
          'call_script oso_garrison_wage', 'try_begin', 'eq reg1 0', *text('ar_wage', 60, 123), 'end_try',
          *gbutton('to_hq', 700, 24, 52),
          ELSE, 'eq oso_confirm 1', 'ge oso_rc_qty 1',
          *panel(['str_store_troop_name 1 :l10', 'str_store_string 2 qstr_oso_rc_party_name',
                  'try_begin', 'eq oso_rc_dest 1', 'str_store_string 2 qstr_oso_rc_garrison_name', 'end_try',
                  'assign reg1 oso_rc_qty', 'assign reg2 oso_funds', 'store_mul :l18 :l12 oso_rc_qty', 'store_sub reg3 oso_funds :l18',
                  *ptext('rc_confirm'),
                  'try_begin', 'eq oso_rc_dest 1', 'call_script oso_garrison_wage', 'eq reg1 0', 'assign reg1 reg2', *ptext('rc_wage_note', 500, 500),
                  'end_try']),
          'end_try']
    rc_run = ['try_begin', 'key_clicked 1',
              'try_begin', 'gt oso_confirm 0', 'assign oso_confirm 0', me, ELSE, f'start_presentation {HQ}', 'end_try', 'end_try']
    rc_ev = ['store_trigger_param_1 :l0', 'store_trigger_param_2 :l1',
             'try_begin', 'eq oso_confirm 0',
             *on(40, ['assign oso_rc_troop 0', me]), *on(41, ['assign oso_rc_troop 1', me]),
             *on(42, ['assign oso_rc_dest 0', me]), *on(43, ['assign oso_rc_dest 1', me]),
             *on_num(44, 1, QTY_MAX + 1, 'oso_rc_qty', [
                 'assign oso_rc_qty :l1', 'call_script oso_recruit_calc', 'assign :l11 reg11', 'assign :l12 reg12', 'val_min oso_rc_qty reg14',
                 'store_mul reg1 :l12 oso_rc_qty', 'store_mul reg2 :l11 oso_rc_qty', f'troop_get_slot :l6 {STORE} {UI_SLOT + 58}', 'overlay_set_text :l6 qstr_oso_rc_total']),
             *[x for i, q in enumerate(QTYS) for x in on(45 + i, [f'assign oso_rc_qty {q}', me])],
             *on(50, ['assign oso_rc_qty 999999', me]),
             *on(51, ['try_begin', 'ge oso_rc_qty 1', 'assign oso_confirm 1', 'end_try', me]),
             *on(52, [f'start_presentation {HQ}']),
             *on(53, ['store_sub oso_ar_on 1 oso_ar_on', 'val_clamp oso_ar_on 0 2', me]),
             *on_num(54, 1, 10001, 'oso_ar_target', ar_set('target', 1, 10001)), *on(55, ar_set('day', 0, 1001)), *on_num(56, 0, 10000001, 'oso_ar_min', ar_set('min', 0, 10000001)),
             ELSE,
             *on(ok_s, ['call_script oso_recruit_do', 'assign oso_confirm 0', me]),
             *on(cancel_s, ['assign oso_confirm 0', me]),
             'end_try']

    # ---------------- 재정 (슬롯 70~80)
    me = f'start_presentation {FINANCE}'
    fn = [*head('fn_title'), *reset(list(range(70, 81)) + [ok_s, cancel_s]),
          'store_troop_gold :l1 trp_player', 'assign reg1 :l1', *text('fn_gold', 560, 640),
          'try_begin', 'eq oso_confirm 0',
          'assign reg1 oso_wk_in', 'assign reg2 oso_wk_wd', 'assign reg3 oso_wk_out', *text('fn_week', 60, 560),
          'assign reg1 oso_lw_in', 'assign reg2 oso_lw_wd', 'assign reg3 oso_lw_out', *text('fn_last', 60, 530),
          'call_script oso_upkeep', 'assign reg1 reg0', 'store_current_day :l2', f'store_mod :l2 :l2 {WEEK_DAYS}', f'store_sub reg2 {WEEK_DAYS} :l2',
          *text('fn_upkeep', 60, 500),
          'try_begin', 'eq oso_suspended 0', *text('fn_ok', 60, 470), ELSE, *text('fn_susp', 60, 470), 'overlay_set_color reg20 %d' % 0xAA2200, 'end_try',
          'call_script oso_op_cost', 'assign reg1 reg0', *text('fn_op', 60, 440),
          *text('fn_in', 60, 395), *[x for i, a in enumerate(AMOUNTS) for x in tbutton(f'amt_{a}', 180 + 140 * i, 395, 70 + i, 130)],
          *tbutton('fn_all', 180 + 140 * len(AMOUNTS), 395, 74, 90),
          *text('fn_out', 60, 350), *[x for i, a in enumerate(AMOUNTS) for x in tbutton(f'amt_{a}', 180 + 140 * i, 350, 75 + i, 130)],
          *tbutton('fn_all', 180 + 140 * len(AMOUNTS), 350, 79, 90),
          *gbutton('to_hq', 500, 24, 80),
          # 확인 패널: 실제로 옮겨질 금액(소지금·자금·상한으로 줄인 값)을 보인다
          ELSE, 'eq oso_confirm 2',
          'assign :l3 oso_fin_amt', 'try_begin', '!ge :l3 0', 'assign :l3 :l1', 'end_try', 'val_min :l3 :l1',
          f'store_sub :l4 {FUNDS_CAP} oso_funds', 'val_min :l3 :l4', 'val_max :l3 0',
          *panel(['try_begin', 'gt :l3 0', 'assign reg1 :l3', 'assign reg2 :l1', 'store_sub reg3 :l1 :l3', *ptext('fn_cf_in'),
                  ELSE, *ptext('fn_cf_zero'), 'end_try']),
          ELSE, 'eq oso_confirm 3',
          'assign :l3 oso_fin_amt', 'try_begin', '!ge :l3 0', 'assign :l3 oso_funds', 'end_try', 'val_min :l3 oso_funds', 'val_max :l3 0',
          *panel(['try_begin', 'gt :l3 0', 'assign reg1 :l3', 'assign reg2 oso_funds', 'store_sub reg3 oso_funds :l3',
                  *ptext('fn_cf_out'), ELSE, *ptext('fn_cf_zero'), 'end_try']),
          'end_try']
    fn_run = ['try_begin', 'key_clicked 1',
              'try_begin', 'gt oso_confirm 0', 'assign oso_confirm 0', me, ELSE, f'start_presentation {HQ}', 'end_try', 'end_try']
    fn_ev = ['store_trigger_param_1 :l0',
             'try_begin', 'eq oso_confirm 0',
             *[x for i, a in enumerate(AMOUNTS) for x in on(70 + i, [f'assign oso_fin_amt {a}', 'call_script oso_fin_plan 2', me])],
             *on(74, ['assign oso_fin_amt -1', 'call_script oso_fin_plan 2', me]),
             *[x for i, a in enumerate(AMOUNTS) for x in on(75 + i, [f'assign oso_fin_amt {a}', 'call_script oso_fin_plan 3', me])],
             *on(79, ['assign oso_fin_amt -1', 'call_script oso_fin_plan 3', me]),
             *on(80, [f'start_presentation {HQ}']),
             ELSE,
             *on(ok_s, ['try_begin', 'eq oso_confirm 2', 'call_script oso_deposit oso_fin_amt', ELSE, 'call_script oso_withdraw oso_fin_amt',
                        'end_try', 'assign oso_confirm 0', me]),
             *on(cancel_s, ['assign oso_confirm 0', me]),
             'end_try']
    return (rc, rc_run, rc_ev), (fn, fn_run, fn_ev)


def build(src, out, cfg, layout=None):
    so, oo = os.path.normcase(os.path.abspath(src)), os.path.normcase(os.path.abspath(out))
    if oo == so or oo.startswith(so + os.sep) or os.sep + 'modules' + os.sep in oo + os.sep:
        raise PortError(f'출력 폴더가 입력 안이거나 게임 Modules 아래다: {out}')
    limits = check_config(cfg)             # 병영 한도(숫자, 로그용)
    P, cfg = make_params(cfg)              # 이후 cfg = 숫자 자리에 변수 이름(oso_c_<키>)을 넣은 사본(P10)
    b_ = cfg['facilities']['barracks']; lim = [b_['limit'][str(lv)] for lv in range(1, b_['max'] + 1)]
    texts = TEXTS + cfg_texts(P) + TEXTS_END
    # 세이브 번호: P1~P7 변수 → P10 설정 변수 → P11 변수(지휘부 등급·지휘부와 순찰대 설정). 뒤에만 더한다
    late14 = ['op_rest', 'op_avoid', 'op_min']      # P14
    late15 = ['ar_target', 'ar_day', 'ar_min', 'op_threat']      # P15
    late16 = ['stable_cap', 'training_npc', 'op_cav', 'op_arc']  # P16
    late17 = [k for k, *_ in P if k.startswith('armory_')] + ['storage_sell', 'op_xdays']  # P17
    late24 = [k for k, *_ in P if k.startswith(('warhq_', 'quarters_'))]      # P24
    late = [k for k, *_ in P if k.startswith(('command_', 'op_')) and k not in late14 + late15 + late16 + late17 + late24]
    late13 = ['training_fee']              # P13
    allv = (VARS + [f'oso_c_{k}' for k, *_ in P if k not in late + late13 + late14 + late15 + late16 + late17 + late24] + ['oso_lv_command'] + [f'oso_c_{k}' for k in late]
            + ['oso_train_minlv'] + [f'oso_c_{k}' for k in late13 + late14]
            + ['oso_ar_on', 'oso_ar_target', 'oso_ar_day', 'oso_ar_min'] + [f'oso_c_{k}' for k in late15]
            + ['oso_tr_npc'] + [f'oso_c_{k}' for k in late16]
            + ['oso_lv_armory'] + [f'oso_c_{k}' for k in late17]
            + ['oso_lv_warhq', 'oso_lv_quarters'] + [f'oso_c_{k}' for k in late24])
    sk = [x.split()[0] for x in read_lines(os.path.join(src, 'skills.txt')) if x.startswith('skl_')]
    if sk.count(TRAINER_SKILL) != 1:
        raise PortError(f'skills.txt에 {TRAINER_SKILL}가 하나가 아니다')
    cfg['_trainer'] = (19 << 56) | sk.index(TRAINER_SKILL)      # 종류 표시 19 = 스킬
    os.makedirs(out, exist_ok=True)
    for f in os.listdir(src):
        if f.endswith('.txt'):
            shutil.copyfile(os.path.join(src, f), os.path.join(out, f))
    N = load_names(out)
    if any(x in N['script'] for x in NEW_SCRIPTS) or any(x in N['trp'] for x in STORES) or any(v.startswith('oso_') for v in N['var']):
        raise PortError('이미 OSO가 적용된 입력이다')
    need = [('menu', MENU), ('script', 'game_start'), ('script', 'wse_savegame_loaded'), ('script', 'get_knighthood_order_info'),
            ('prsnt', HOOK_PRSNT), ('p', SH), ('qst', GM_QUEST), ('var', REBUILD_VAR), ('trp', 'trp_player'), ('trp', 'trp_temp_troop'),
            ('trp', 'trp_dragon_knight'), ('trp', 'trp_kraken_knight'), ('trp', 'trp_player_knight'), ('trp', 'trp_dragon_drake'),
            ('trp', EXCHANGE_FLAG[0]), ('pt', 'pt_stronghold_patrol'), ('script', WAGE_SRC), ('p', 'p_main_party'),
            ('script', UPC_SRC), ('script', 'qgp_count'), ('script', 'qgp_take'), ('var', 'player_honor'), ('p', TEMP_PARTY), ('itm', GEM), ('itm', POUCH), ('p', RS_RIGHT), ('p', RS_LEFT),
            ('p', CENTERS[0]), ('p', CENTERS[1]), ('p', VILLAGE_FROM), ('var', 'players_kingdom'), ('fac', 'fac_player_supporters_faction'), ('fac', 'fac_noble_refugees'), *[('fac', f_) for f_ in RAIDER_FACS]]
    for kind, name in need:
        if name not in N[kind]:
            raise PortError(f'입력에 {name}이 없다')
    # P7 마구간·보급창고는 UIS(12단계) 진입 인자를 쓴다. UIS가 없으면(-NoUis) 본부에서 '상점 없음' 안내, 옛 UIS면 멈춘다
    has_uis = UIS.PRSNT in N['prsnt']
    if has_uis and ('qstr_uis_lock1' not in N['qstr'] or 'uis_pay' not in N['script'] or 'qstr_uis_title3' not in N['qstr']):
        raise PortError('입력의 UIS가 진입 인자(분류 고정·할인·지불·무기고) 이전 버전이다. 12단계부터 다시 빌드할 것')
    T = N['trp']
    if T.index('trp_player_knight') != T.index('trp_kraken_knight') + 1 or T.index('trp_kraken_knight') - T.index('trp_dragon_knight') != 18:
        raise PortError('기사단 기사 병종 배열(19개 + CKO)이 예상과 다르다')
    bad = [t for _, t in texts if not font_ok(t)]
    if bad:
        raise PortError(f'글꼴에 없는 문자: {bad}')
    mesh = {n: i for i, n in enumerate(x.split()[0] for x in read_lines(os.path.join(out, 'meshes.txt')) if x.startswith('mesh_'))}
    for m in ('mesh_load_window', 'mesh_checkbox_off', 'mesh_checkbox_on', 'mesh_white_plane'):
        if m not in mesh:
            raise PortError(f'입력에 {m}이 없다')

    ML = read_lines(os.path.join(out, 'meshes.txt')); mb_, mt_ = split_tail(ML)
    if int(mb_[0]) != len(mb_) - 1 or len(mesh) != len(mb_) - 1 or any(m in mesh for m, _ in MESHES):
        raise PortError('meshes.txt 개수가 다르거나 OSO 메시가 이미 있다')
    for m, res in MESHES:
        mesh[m] = len(mb_) - 1; mb_.append(f'{m} 0 {res} ' + ' '.join(['0.000000'] * 6 + ['1.000000'] * 3))
    mb_[0] = str(len(mb_) - 1); write_lines(os.path.join(out, 'meshes.txt'), mb_ + [''] * max(mt_, 1))

    # ---- 변수(배치 고정)
    n_in = len(N['var'])
    lay = layout or dict(base=BASE_DEFAULT, vars=[])
    if n_in > lay['base']:
        raise PortError(f'입력 변수 {n_in}개가 배치 base {lay["base"]}를 넘는다 — 앞 단계 변수가 늘었다. 배치를 새로 정하기 전 확인')
    if lay['vars'] != allv[:len(lay['vars'])]:
        raise PortError('배치 파일의 변수 순서가 생성기와 다르다(세이브 호환)')
    order = list(lay['vars']) + [v for v in allv if v not in lay['vars']]
    pads = [f'oso_pad_{i}' for i in range(lay['base'] - n_in)]
    VL = read_lines(os.path.join(out, 'variables.txt')); vb, vt = split_tail(VL)
    write_lines(os.path.join(out, 'variables.txt'), vb + pads + order + [''] * max(vt, 1))

    # ---- 보관 병종(목록 끝): trp_temp_troop 레코드를 본떠 이름만 바꿈
    TL = read_lines(os.path.join(out, 'troops.txt')); tb, tt = split_tail(TL)
    if int(tb[1].strip()) != len(T):
        raise PortError('troops.txt 개수가 이름표와 다르다')
    k = [i for i, x in enumerate(tb) if x.split()[:1] == ['trp_temp_troop']]
    if len(k) != 1:
        raise PortError('trp_temp_troop 위치가 하나가 아니다')
    rec = tb[k[0]:k[0] + 6]
    if rec[1].split()[0::2].count('-1') != len(rec[1].split()[0::2]) or rec[0].split()[8:10] != ['0', '0']:
        raise PortError('trp_temp_troop이 빈 보관 병종이 아니다(장비·승급 있음)')
    for j, name in enumerate(STORES, 1):
        h = rec[0].split(); h[0] = name; h[1] = h[2] = f'OSO_Store_{j}'
        tb += [''] + [' '.join(h)] + rec[1:]
    tb[1] = tb[1].replace(tb[1].strip(), str(len(T) + len(STORES)))
    write_lines(os.path.join(out, 'troops.txt'), tb + [''] * max(tt, 1))

    # ---- 파티 틀(목록 끝): 기사단 순찰대(P11). 관리인 순찰대 틀(병력 없음)을 본떠 이름만 바꿈
    PTL = read_lines(os.path.join(out, 'party_templates.txt')); ptb, ptt = split_tail(PTL)
    if int(ptb[1].strip()) != len(N['pt']):
        raise PortError('party_templates.txt 개수가 이름표와 다르다')
    k_ = [i for i, x in enumerate(ptb) if x.split()[:1] == ['pt_stronghold_patrol']]
    if len(k_) != 1 or any(x != '-1' for x in ptb[k_[0]].split()[6:]):
        raise PortError('pt_stronghold_patrol이 하나가 아니거나 병력이 있다')
    h_ = ptb[k_[0]].split(); h_[0] = OP_PT; h_[1] = 'Order_Patrol'
    ptb += [' '.join(h_) + ' ']; ptb[1] = ptb[1].replace(ptb[1].strip(), str(len(N['pt']) + 1))
    write_lines(os.path.join(out, 'party_templates.txt'), ptb + [''] * max(ptt, 1))

    # ---- 조립기
    amod = type('M', (), {})(); amod.kinds = dict(KINDS); amod.N = {k2: list(v) for k2, v in N.items()}
    amod.N['pt'] = list(N['pt']) + [OP_PT]
    amod.N['var'] = list(N['var']) + pads + order
    amod.N['trp'] = list(T) + STORES
    amod.N['qstr'] = list(N['qstr']) + [f'qstr_oso_{k2}' for k2, _ in texts]
    amod.N['script'] = list(N['script']) + NEW_SCRIPTS
    amod.N['prsnt'] = list(N['prsnt']) + NEW_PRSNT
    asm = lambda lines, where: assemble(lines, amod, where)  # noqa: E731
    line = lambda lines, where: ' ' + ' '.join(block_tokens(asm(lines, where))) + ' '  # noqa: E731

    # ---- 빠른 문자열
    QL = read_lines(os.path.join(out, 'quick_strings.txt')); qb, qt = split_tail(QL)
    if int(qb[0].strip()) != len(N['qstr']):
        raise PortError('quick_strings.txt 개수가 이름표와 다르다')
    qb[0] = qb[0].replace(qb[0].strip(), str(len(N['qstr']) + len(texts)))
    write_lines(os.path.join(out, 'quick_strings.txt'), qb + [f'qstr_oso_{k2} {txt(v)}' for k2, v in texts] + [''] * max(qt, 1))

    # ---- 스크립트
    SL = read_lines(os.path.join(out, 'scripts.txt')); sb, st = split_tail(SL)
    if int(sb[1].strip()) != len(N['script']):
        raise PortError('scripts.txt 개수가 이름표와 다르다')
    for name in ('game_start', 'wse_savegame_loaded'):
        h = [i for i, x in enumerate(sb) if x.split()[:1] == [name] and len(x.split()) == 2]
        if len(h) != 1:
            raise PortError(f'스크립트 {name} 위치 {len(h)}개(1개여야 함)')
        t = sb[h[0] + 1].split(); ops, end = parse_block(t, 0)
        if end != len(t):
            raise PortError(f'{name}: 연산 줄 구조가 예상과 다르다')
        sb[h[0] + 1] = ' ' + ' '.join(block_tokens(ops + asm(['call_script oso_cfg_load', 'call_script oso_init', 'call_script oso_op_restore', f'troop_set_slot {STORE} {RET_SLOT} 0'], name))) + ' '
    bodies = script_bodies(cfg, lim)
    bodies.update(p3_scripts(cfg))
    bodies.update(p4_scripts(cfg))
    bodies.update(p5_scripts(cfg, lim))
    bodies.update(p7_scripts(cfg))
    bodies.update(p8_scripts(cfg))
    bodies.update(cfg_scripts(P))
    bodies.update(p11_scripts(cfg))
    bodies.update(p17_scripts(cfg))
    bodies['oso_open_omcs'] = ['str_store_string 0 qstr_oso_no_omcs', 'assign reg0 1']      # reg0 0 열림, 1 못 엶(사유 s0)
    # 상점 열기: UIS 진입 인자(분류 고정·할인)를 넣고 상점 화면. UIS가 없으면 이 분기가 실패해 reg0 = 3(상점 없음)
    sh_ = bodies['oso_open_shop']; k_ = sh_.index('@UIS_OPEN')
    U_T, U_S = UIS.T, UIS.SLOT
    sh_[k_:k_ + 1] = ([f'troop_set_slot {U_T} {U_S["lock"]} :l2', f'troop_set_slot {U_T} {U_S["disc"]} :l3', f'troop_set_slot {U_T} {U_S["cap"]} :l4',
                       f'troop_set_slot {U_T} {U_S["funds"]} 1', f'troop_set_slot {U_T} {U_S["pay"]} 0',
                       *[f'troop_set_slot {U_T} {U_S[k]} 0' for k in ('page', 'sel', 'res', 'imod', 'hasq')],
                       'try_begin', f'eq :l2 {SHOP_LOCK["armory"]}', f'troop_set_slot {U_T} {U_S["cat"]} 0', 'end_try',
                       f'troop_set_slot {U_T} {U_S["qty"]} 1', f'str_clear {UIS.QREG}', f'troop_set_slot {STORE} {RET_SLOT} {RET_HQ}', f'start_presentation {UIS.PRSNT}']
                      if has_uis else ['eq 0 1'])
    conv, upc, src, lines, tinfo = p3_extract(out, sb, N, amod.kinds, cfg)
    pct = cfg['convert']['school_renown_pct']
    school = ['assign :l6 oso_lv_school', 'try_begin', '!eq oso_suspended 0', 'assign :l6 0', 'end_try',   # 효과 정지 중이면 0(P6)
              'val_mul :l6 %s' % pct, 'store_sub :l6 100 :l6', 'val_max :l6 0',
              'val_mul reg2 :l6', 'val_div reg2 100', 'val_max reg2 1', 'val_mul reg3 :l6', 'val_div reg3 100', 'val_max reg3 1']
    lines_ops = ['store_script_param_1 :l0', f'troop_set_slot {STORE} {LINE_SLOT} 0']
    for k, edges in lines.items():
        lines_ops += ['try_begin', f'eq :l0 {N["trp"][k]}', f'troop_set_slot {STORE} {LINE_SLOT} {len(edges)}']
        for j, (f_, t_) in enumerate(edges):
            lines_ops += [f'troop_set_slot {STORE} {LINE_SLOT + 1 + 2 * j} {N["trp"][f_]}', f'troop_set_slot {STORE} {LINE_SLOT + 2 + 2 * j} {N["trp"][t_]}']
        lines_ops += ['end_try']
    extracted = dict(
        oso_troop_wage=asm(['store_script_param_1 :l0'], 'oso_troop_wage') + wage_ops(sb, N, amod.kinds),
        oso_convert_cost=asm(['store_script_param_1 :l2'], 'oso_convert_cost') + conv + asm(school, 'oso_convert_cost'),
        oso_upgrade_cost=asm(['store_script_param_1 :l0'], 'oso_upgrade_cost') + upc,
        oso_lines=asm(lines_ops, 'oso_lines'))
    # P16(A80): UIS 잔액 조회·지불을 기사단 자금까지
    if has_uis:
        for name, ops in (('uis_balance', ['store_script_param_1 :l0', 'store_troop_gold reg0 trp_player', 'try_begin', 'eq :l0 1', 'assign reg0 oso_funds', 'end_try']),
                          ('uis_pay', ['store_script_param_1 :l0', 'store_script_param_2 :l1', 'assign :l2 0',
                                       'try_begin', 'eq :l0 1',
                                       'try_begin', 'ge oso_funds :l1', 'val_sub oso_funds :l1', 'val_add oso_wk_out :l1', f'troop_get_slot :l3 {UIS.T} {UIS.SLOT["lock"]}',
                                       f'call_script oso_log {LOG_KINDS["shop"]} 0 :l3 :l1', 'assign :l2 1', 'end_try',
                                       ELSE, 'troop_remove_gold trp_player :l1', 'assign :l2 1', 'end_try', 'assign reg0 :l2'])):
            h = [i for i, x in enumerate(sb) if x.split()[:1] == [name] and len(x.split()) == 2]
            if len(h) != 1:
                raise PortError(f'{name} 위치 {len(h)}개')
            sb[h[0] + 1] = line(ops, name)
    for n in NEW_SCRIPTS:
        sb += [f'{n} -1', ' ' + ' '.join(block_tokens(extracted[n])) + ' ' if n in EXTRACTED else line(bodies[n], n)]
    sb[1] = sb[1].replace(sb[1].strip(), str(len(N['script']) + len(NEW_SCRIPTS)))
    write_lines(os.path.join(out, 'scripts.txt'), sb + [''] * max(st, 1))

    # ---- P16 관리인 대화 줄(목록 끝, A82): 같은 상태의 기존 선택지와 같은 화자·상태
    CL = read_lines(os.path.join(out, 'conversation.txt')); cb, ct = split_tail(CL)
    k_ = [x for x in cb if x.split()[:1] == [DLG_FROM]]
    if len(k_) != 1 or int(cb[1].strip()) != len(cb) - 2:
        raise PortError(f'conversation.txt 구조 또는 {DLG_FROM} 줄 {len(k_)}개')
    h_ = k_[0].split()
    blk0 = lambda lines, w: ' '.join(block_tokens(asm(lines, w)))  # noqa: E731
    cb.append(f'{DLG_ID} {h_[1]} {h_[2]}  {blk0(["call_script oso_validate 0", "eq reg0 0"], "dlg cond")} {txt(dict(TEXTS)["dlg_hq"])}  6  '
              f'{blk0([f"troop_set_slot {STORE} {HQ_REQ} 1", f"jump_to_menu {MENU}", "finish_mission"], "dlg cons")} NO_VOICEOVER ')
    cb[1] = cb[1].replace(cb[1].strip(), str(len(cb) - 2))
    write_lines(os.path.join(out, 'conversation.txt'), cb + [''] * max(ct, 1))

    # ---- 매일 처리: 24시간 단순 트리거를 목록 끝에(기존 트리거 번호 불변, 끝에 붙인 지도 트리거는 기존 세이브에서 정상)
    TL2 = read_lines(os.path.join(out, 'simple_triggers.txt')); tb2, tt2 = split_tail(TL2)
    if not tb2[0].startswith('simple_triggers_file') or int(tb2[1].strip()) != len(tb2) - 2:
        raise PortError('simple_triggers.txt 구조가 예상과 다르다')
    tb2[1] = tb2[1].replace(tb2[1].strip(), str(int(tb2[1].strip()) + 2))
    tb2.append(f'{DAILY_HOURS:.6f}  ' + ' '.join(block_tokens(asm(['call_script oso_daily'], 'daily trigger'))) + ' ')
    tb2.append(f'{OP_TICK_HOURS:.6f}  ' + ' '.join(block_tokens(asm(['call_script oso_op_tick'], 'order patrol trigger'))) + ' ')   # P11
    write_lines(os.path.join(out, 'simple_triggers.txt'), tb2 + [''] * max(tt2, 1))

    # ---- 요새 메뉴: 머리 끝 재건 문구, 떠나기 앞 선택지 2개
    ML = read_lines(os.path.join(out, 'menus.txt')); mb, mt = split_tail(ML)
    i = [j for j, x in enumerate(mb) if x.split()[:1] == [MENU]]
    if len(i) != 1:
        raise PortError(f'{MENU} 위치 {len(i)}개')
    i = i[0]; t = mb[i].split(); head, j = parse_block(t, 4); n_opt = int(t[-1])
    if j != len(t) - 1 or n_opt != MENU_OPTIONS_EXPECT:
        raise PortError(f'{MENU} 구조가 예상과 다르다(선택지 {n_opt}개, 예상 {MENU_OPTIONS_EXPECT})')
    pre_exchange = [f'party_get_num_companions :l0 {SH}', 'val_add :l0 1', f'troop_set_slot {STORE} {PRE_EXCHANGE_SLOT} :l0']   # A39
    # P19(R19) 엔진 화면이나 상점이 닫힌 뒤: 한도 반환 다음에 표시를 읽고 바로 지운다. 이번 차례에 인원 선택이 닫혔거나(reg0) 다른 요청이 있거나 쓸 수 없으면(재건 포함) 열지 않는다
    ret = [f'troop_get_slot :l8 {STORE} {RET_SLOT}', f'troop_set_slot {STORE} {RET_SLOT} 0',
           'try_begin', 'gt :l8 0', *[f'troop_slot_eq {STORE} {s_} 0' for s_ in (EXCHANGE_REQ_SLOT, RS_REQ, HQ_REQ, LOOT_REQ_SLOT)],
           'call_script oso_validate 0', 'eq reg0 0',
           'try_begin', f'eq :l8 {RET_GARRISON}', 'assign oso_confirm 0', f'start_presentation {GARRISON}',
           ELSE, f'eq :l8 {RET_STORAGE}', 'assign oso_confirm 0', f'start_presentation {STORAGE}',
           ELSE, f'eq :l8 {RET_HQ}', 'assign oso_confirm 0', f'start_presentation {HQ}', 'end_try', 'end_try']
    head = asm(['call_script oso_op_close'], 'menu head first') + head + asm(['call_script oso_validate 0',
                 'try_begin', 'eq reg0 6', f'assign reg1 {REBUILD_VAR}', 'str_store_string 4 qstr_oso_rebuild', 'end_try',
                 'call_script oso_enforce_limit', *ret,
                 'try_begin', f'troop_slot_eq {STORE} {EXCHANGE_REQ_SLOT} 1', f'troop_set_slot {STORE} {EXCHANGE_REQ_SLOT} 0', f'troop_set_slot {STORE} {RET_SLOT} {RET_GARRISON}',
                 *pre_exchange, f'troop_set_slot {EXCHANGE_FLAG[0]} {EXCHANGE_FLAG[1]} {EXCHANGE_FLAG[2]}', 'change_screen_exchange_members 1', 'end_try',
                 'call_script oso_op_open',          # P12 인원 선택 요청
                 'try_begin', f'troop_slot_eq {STORE} {HQ_REQ} 1', f'troop_set_slot {STORE} {HQ_REQ} 0', f'start_presentation {HQ}', 'end_try',   # P16
                 # P7 창고 화면 요청: 창고 쪽 k를 엔진 전리품 화면으로
                 *[x for k, t in enumerate(STORES, 1) for x in ('try_begin', f'troop_slot_eq {STORE} {LOOT_REQ_SLOT} {k}',
                                                              f'troop_set_slot {STORE} {LOOT_REQ_SLOT} 0', f'troop_set_slot {STORE} {RET_SLOT} {RET_STORAGE}', f'change_screen_loot {t}', 'end_try')]],
                'menu head')
    mb[i] = ' '.join(t[:4] + block_tokens(head) + [str(n_opt + 2)])
    if mb[i + 1].split().count(ANCHOR) != 1:
        raise PortError(f'{MENU}에 {ANCHOR}가 하나가 아니다')
    blk = lambda lines, w: ' '.join(block_tokens(asm(lines, w)))  # noqa: E731
    hq_cond = blk(['call_script oso_validate 0', 'eq reg0 0'], 'hq cond')
    hq_cons = blk([f'start_presentation {HQ}'], 'hq cons')
    g_cond = blk(['call_script oso_validate 0', 'assign :l0 reg0', 'try_begin', 'eq :l0 6', 'assign :l0 0', 'end_try', 'eq :l0 0',
                  f'party_get_num_companions :l1 {SH}', 'call_script oso_garrison_limit', 'assign reg2 reg0', 'assign reg1 :l1'], 'garrison cond')
    g_cons = blk([f'troop_set_slot {STORE} {RET_SLOT} 0', *pre_exchange, f'troop_set_slot {EXCHANGE_FLAG[0]} {EXCHANGE_FLAG[1]} {EXCHANGE_FLAG[2]}', 'change_screen_exchange_members 1'],
                 'garrison cons')
    opts = (f'mno_oso_hq {hq_cond} {txt(TEXTS[0][1])} {hq_cons} . '
            f'mno_oso_garrison {g_cond} {txt(TEXTS[1][1])} {g_cons} . ')
    s = ' ' + mb[i + 1] + ' '; pos = s.index(f' {ANCHOR} ') + 1
    mb[i + 1] = (s[:pos] + opts + s[pos:])[1:-1]
    write_lines(os.path.join(out, 'menus.txt'), mb + [''] * max(mt, 1))

    # ---- 화면
    def place(x, y, ov='reg20'):
        return [f'position_set_x 1 {x}', f'position_set_y 1 {y}', f'overlay_set_position {ov} 1']

    def text(q, x, y, flags=TF_LEFT):
        return [f'create_text_overlay reg20 qstr_oso_{q} {flags}', *place(x, y)]

    def keep(slot):
        return [f'troop_set_slot {STORE} {UI_SLOT + slot} reg20']

    trig = lambda iv, lines, w: f'{iv}  ' + ' '.join(block_tokens(asm(lines, w))) + ' '  # noqa: E731
    # 본부: 머리(기사단·자금·주둔), 요약, 대분류 5개와 고른 분류의 기능 버튼(모두 13개), 상태 줄, 요새 메뉴로
    hq = ['presentation_set_duration 999999', 'set_fixed_point_multiplier 1000', *DONE_CHECK,
          'call_script oso_validate 1', 'assign :l10 reg1', 'assign :l11 reg2', 'assign :l12 reg3', 'assign :l13 reg4', 'assign :l14 reg5',
          *text('hq_title', 500, 690, TF_CENTER | TF_OUTLINE),
          'str_store_faction_name 1 :l12', *text('hq_head', 60, 640),
          'assign reg1 oso_funds', *text('hq_funds', 60, 605),
          f'party_get_num_companions :l1 {SH}', 'call_script oso_garrison_limit', 'assign reg2 reg0', 'assign reg1 :l1',
          *text('hq_garrison', 560, 605),
          'str_store_troop_name 2 :l10', 'str_store_troop_name 3 :l11', *text('hq_troops', 60, 545),
          'str_store_troop_name 4 :l13', 'str_store_troop_name 5 :l14', *text('hq_convert', 60, 515),
          'try_begin', 'gt oso_build_fac 0',
          *[x for i, f in enumerate(FACILITIES, 1) for x in ('try_begin', f'eq oso_build_fac {i}', f'str_store_string 1 qstr_oso_fn_{f}', 'end_try')],
          'assign reg1 oso_build_lv', 'store_current_hours :l3', 'store_sub reg2 oso_build_done :l3', 'val_max reg2 0', *text('hq_build', 60, 485),
          ELSE, *text('hq_build_none', 60, 485), 'end_try',
          'store_num_parties_of_template :l2 pt_stronghold_patrol', 'assign reg1 :l2', f'assign reg2 {cfg["patrol_max"]}',
          *text('hq_patrol', 60, 455),
          'try_begin', 'eq oso_suspended 0', *text('hq_ok', 60, 425), ELSE, *text('hq_suspended', 60, 425), 'end_try']
    # P15 대분류 5개(A79) + 고른 분류의 기능 버튼
    fidx = {k: n for n, (k, _) in enumerate(FEATURES)}
    if sorted(x for _, _, ks in CATS for x in ks) != sorted(fidx):
        raise PortError('본부 대분류가 기능 목록과 다르다')
    hq += [f'troop_set_slot {STORE} {UI_SLOT + n} -1' for n in range(len(FEATURES))]
    hq += [f'troop_get_slot :l4 {STORE} {HQ_CAT_SLOT}', f'val_clamp :l4 0 {len(CATS)}']
    hqb = lambda q_, c_, s_: [f'create_game_button_overlay reg20 qstr_oso_{q_}', 'position_set_x 1 148', 'position_set_y 1 40', 'overlay_set_size reg20 1',  # noqa: E731
                              *place(95 + 162 * c_, 350), *keep(s_)]
    hq += hqb('cat_war', len(CATS), WAR_UI)
    for c, (ck, _, ks) in enumerate(CATS):
        hq += [*hqb(f'cat_{ck}', c, HQ_CAT_UI + c),
               'try_begin', f'eq :l4 {c}', 'overlay_set_color reg20 %d' % 0xAA2200, 'end_try',
               'try_begin', f'eq :l4 {c}', f'str_store_string 0 qstr_oso_cat_{ck}', *text('hq_cat', 60, 300)]
        for j, key in enumerate(ks):
            hq += [f'create_game_button_overlay reg20 qstr_oso_f_{key}', *place(140 + 240 * j, 225), *keep(fidx[key])]
        hq += ['end_try']
    hq += [*text('hq_status', 500, 140, TF_CENTER), *keep(20),
           'create_game_button_overlay reg20 qstr_oso_hq_back', *place(500, 24), *keep(21)]
    hq_run = ['try_begin', 'key_clicked 1', 'presentation_set_duration 0', 'end_try']
    go = lambda key: (['assign oso_confirm 0', 'assign oso_rc_qty 1', 'assign oso_pm_qty 1', f'troop_set_slot {STORE} {REP_PAGE} 0',  # noqa: E731
                       *([f'troop_set_slot {STORE} {GS_SEL} 0', f'troop_set_slot {STORE} {GS_UNIT} 0'] if key == 'garrison' else []),      # P19(R22)
                       f'start_presentation {OPENS[key]}'])
    hq_ev = ['store_trigger_param_1 :l0',
             *[x for c, (_, _, ks) in enumerate(CATS) for x in (
                 f'troop_get_slot :l6 {STORE} {UI_SLOT + HQ_CAT_UI + c}', 'try_begin', 'eq :l0 :l6',
                 *(go(ks[0]) if len(ks) == 1 else [f'troop_set_slot {STORE} {HQ_CAT_SLOT} {c}', f'start_presentation {HQ}']), 'end_try')],
             f'troop_get_slot :l1 {STORE} {UI_SLOT + 21}', f'troop_get_slot :l2 {STORE} {UI_SLOT + 20}',
             'try_begin', 'eq :l0 :l1', 'presentation_set_duration 0', 'end_try',
             f'troop_get_slot :l5 {STORE} {UI_SLOT + WAR_UI}', 'try_begin', 'eq :l0 :l5', 'call_script oso_open_omcs', 'gt reg0 0', 'overlay_set_text :l2 0', 'end_try',
             # 버튼마다 분기(빠른 문자열 번호를 계산해 쓰지 않는다: 계산값의 종류 표시 처리가 실측되지 않음)
             *[x for n, (key, _) in enumerate(FEATURES) for x in (
                 f'troop_get_slot :l5 {STORE} {UI_SLOT + n}', 'try_begin', 'eq :l0 :l5',
                 *(go(key) if key in OPENS else
                   [f'call_script oso_open_shop {FACILITIES.index(key) + 1}',
                    'try_begin', 'eq reg0 1', 'str_store_string 0 qstr_oso_shop_need', ELSE, 'eq reg0 2', 'str_store_string 0 qstr_oso_shop_closed',
                    ELSE, 'eq reg0 3', 'str_store_string 0 qstr_oso_shop_no_uis', 'end_try',
                    'try_begin', 'gt reg0 0', 'overlay_set_text :l2 0', 'end_try'] if key in SHOP_LOCK else
                   [f'str_store_string 0 qstr_oso_f_{key}', 'str_store_string 0 qstr_oso_hq_soon', 'overlay_set_text :l2 0']),
                 'end_try')]]
    # 설정: 켜기 체크박스, 설명, 완료(모드 옵션으로)
    st_load = ['presentation_set_duration 999999', 'set_fixed_point_multiplier 1000',
               *text('set_title', 500, 690, TF_CENTER | TF_OUTLINE),
               f'create_check_box_overlay reg20 {mesh["mesh_checkbox_off"]} {mesh["mesh_checkbox_on"]}', *place(250, 560), *keep(30),
               'store_sub :l0 1 oso_off', 'val_clamp :l0 0 2', 'overlay_set_val reg20 :l0',
               *text('set_on', 290, 555),
               *text('set_note', 250, 500), 'position_set_x 1 800', 'position_set_y 1 800', 'overlay_set_size reg20 1',
               *text('set_note2', 250, 470), 'position_set_x 1 800', 'position_set_y 1 800', 'overlay_set_size reg20 1',      # P20(A94)
               'create_game_button_overlay reg20 qstr_oso_set_cfg', *place(500, 400), *keep(32),
               'create_game_button_overlay reg20 qstr_oso_set_done', *place(500, 24), *keep(31)]
    back = f'start_presentation {HOOK_PRSNT}'
    st_run = ['try_begin', 'key_clicked 1', back, 'end_try']
    st_ev = ['store_trigger_param_1 :l0', 'store_trigger_param_2 :l1',
             f'troop_get_slot :l2 {STORE} {UI_SLOT + 30}', f'troop_get_slot :l3 {STORE} {UI_SLOT + 31}',
             f'troop_get_slot :l4 {STORE} {UI_SLOT + 32}',
             'try_begin', 'eq :l0 :l2', 'store_sub oso_off 1 :l1', 'val_clamp oso_off 0 2',
             ELSE, 'eq :l0 :l3', back, ELSE, 'eq :l0 :l4', f'troop_set_slot {STORE} {CFG_PAGE_SLOT} 0', 'assign oso_confirm 0', f'start_presentation {CONFIG}', 'end_try']
    PL = read_lines(os.path.join(out, 'presentations.txt')); pb, pt = split_tail(PL)
    if int(pb[1].strip()) != len(N['prsnt']):
        raise PortError('presentations.txt 개수가 이름표와 다르다')
    pb[1] = pb[1].replace(pb[1].strip(), str(len(N['prsnt']) + len(NEW_PRSNT)))
    rc, fn = p2_presentations(cfg, mesh, text, place, keep)
    pm = p3_presentation(cfg, mesh, text, place, keep)
    gs = p4_presentation(cfg, mesh, text, place, keep)
    fc = p5_presentation(cfg, mesh, text, place, keep)
    trn, sto = p7_presentations(cfg, mesh, text, place, keep)
    ptr = p8_presentation(cfg, mesh, text, place, keep)
    cfgp = cfg_presentation(P, mesh, text, place, keep)
    opp = p11_presentation(cfg, mesh, text, place, keep)
    rep = p9_presentation(cfg, mesh, text, place, keep)
    stk = p17_presentation(cfg, mesh, text, place, keep)
    for name, (ld, rn, ev) in ((HQ, (hq, hq_run, hq_ev)), (SETTINGS, (st_load, st_run, st_ev)), (RECRUIT, rc), (FINANCE, fn), (PROMOTE, pm),
                               (GARRISON, gs), (FACILITY, fc), (TRAINING, trn), (STORAGE, sto), (PATROL, ptr), (CONFIG, cfgp), (OPATROL, opp), (REPORT, rep), (STOCK, stk)):
        pb += ['', f'{name} 0 {mesh["mesh_load_window"]} 3', trig('-60.000000', ld, f'{name} load'),
               trig('-61.000000', rn, f'{name} run'), trig('-62.000000', ev, f'{name} event')]
    pb, _ = split_tail(pb)
    # 모드 옵션 화면에 버튼(Pendor Tweaks·pandol 기능과 같은 방식: 불러오기 끝에 버튼, 이벤트 앞에 분기)
    h = [k2 for k2, x in enumerate(pb) if x.split()[:1] == [HOOK_PRSNT]]
    if len(h) != 1:
        raise PortError(f'{HOOK_PRSNT} 위치 {len(h)}개')
    h = h[0]; nt = int(pb[h].split()[3]); nh = 0
    for k2 in range(h + 1, h + 1 + nt):
        t = pb[k2].split(); iv = t[0]; ops, end = parse_block(t, 1)
        if end != len(t):
            raise PortError(f'{HOOK_PRSNT} 트리거 구조가 예상과 다르다')
        if float(iv) == -60.0:
            ops += asm(['create_game_button_overlay oso_ui_open qstr_oso_open', 'position_set_x 1 %d' % OPEN_BUTTON[0],
                        'position_set_y 1 %d' % OPEN_BUTTON[1], 'overlay_set_position oso_ui_open 1'], 'mod options load')
        elif float(iv) == -62.0:
            first = asm(['store_trigger_param_1 :l0', 'store_trigger_param_2 :l1'], 'mod options event')
            if ops[:2] != first:
                raise PortError(f'{HOOK_PRSNT} 이벤트 트리거 시작이 예상과 다르다')
            ops = ops[:2] + asm(['try_begin', 'eq :l0 oso_ui_open', f'start_presentation {SETTINGS}', 'end_try'], 'mod options event') + ops[2:]
        else:
            continue
        pb[k2] = f'{iv}  ' + ' '.join(block_tokens(ops)) + ' '; nh += 1
    if nh != 2:
        raise PortError(f'{HOOK_PRSNT} 훅 위치 {nh}/2')
    write_lines(os.path.join(out, 'presentations.txt'), pb + [''] * max(pt, 1))

    return dict(version=VERSION, vars=dict(base=lay['base'], order=order, pads=len(pads)), troops=STORES, scripts=NEW_SCRIPTS,
                presentations=NEW_PRSNT, menu=dict(menu=MENU, before=ANCHOR, options=['mno_oso_hq', 'mno_oso_garrison']),
                barracks_limit=limits, layout=dict(base=lay['base'], vars=order))


def main():
    a = argparse.ArgumentParser()
    a.add_argument('src'); a.add_argument('out')
    a.add_argument('--config', default=DEF_CONFIG); a.add_argument('--layout', default=DEF_LAYOUT)
    a.add_argument('--update-layout', action='store_true'); a.add_argument('--log')
    o = a.parse_args()
    cfg = load_json(o.config)
    if cfg is None:
        print('중단: 설정 파일 없음', o.config); sys.exit(1)
    lay = load_json(o.layout)
    try:
        log = build(o.src, o.out, cfg, lay)
    except PortError as e:
        print('중단:', e); sys.exit(1)
    print(f'  OSO: 변수 base {log["vars"]["base"]}(채움 {log["vars"]["pads"]}) + {len(log["vars"]["order"])}개, 병종 +{len(log["troops"])}, '
          f'스크립트 {len(log["scripts"])}개, 화면 {len(log["presentations"])}개, 요새 메뉴 선택지 +2, 병영 한도 {log["barracks_limit"]}')
    if log['layout'] != lay:
        grown = lay is None or (log['layout']['base'] == lay['base'] and log['layout']['vars'][:len(lay['vars'])] == lay['vars'])
        if o.update_layout and grown:
            with open(o.layout, 'w', encoding='utf-8') as f:
                json.dump(log['layout'], f, ensure_ascii=False, indent=1); f.write('\n')
            print('  배치 고정 목록 갱신:', o.layout)
        else:
            print('  주의: 배치 고정 목록과 다름(--update-layout으로 저장). 세이브 호환을 위해 목록을 커밋할 것')
    if o.log:
        with open(o.log, 'w', encoding='utf-8') as f:
            json.dump(log, f, ensure_ascii=False, indent=1)


if __name__ == '__main__':
    main()
