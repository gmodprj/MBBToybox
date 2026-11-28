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
- 화면: prsnt_oso_hq(요약 + 기능 버튼 11개는 '준비 중' 안내 + 요새 메뉴로), prsnt_oso_settings(켜기 체크박스, 모드 옵션에서 진입).
  모드 옵션 화면(prsnt_mod_options)에 '기사단 요새' 버튼.
- 초기화 oso_init(game_start·wse_savegame_loaded 끝): oso_version < 1이면 기본값(병영 1, 나머지 0, 자금 0, 정지 0, oso_last_day = 오늘).
  oso_off는 건드리지 않는다(0 = 켬. 기존 세이브의 새 변수는 0이라 켜진 상태로 시작, A14).
- 보관 병종 trp_oso_store_1~3(병종 목록 끝, trp_temp_troop을 본뜸): 슬롯 = 화면·기록·캐시, 인벤토리 = 창고 쪽(P5).
- 새 변수는 배치 고정 파일(oso_layout.json)의 base 뒤(세이브 호환). 이미 적용된 입력은 거부, 게임 Modules 아래로는 출력하지 않는다.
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

DEF_CONFIG = os.path.join(HERE, 'oso.json')
DEF_LAYOUT = os.path.join(HERE, 'oso_layout.json')
BASE_DEFAULT = 2000
VERSION = 1
FACILITIES = ['barracks', 'training', 'school', 'storage', 'stable', 'supply', 'admin', 'infirmary']   # 의무실은 A33(P1 실측 뒤 추가)
# 변수 순서 = 세이브 번호(oso_layout.json). 새 변수는 끝에만 더한다
VARS = (['oso_version', 'oso_off', 'oso_funds', 'oso_last_day', 'oso_suspended']
        + [f'oso_lv_{f}' for f in FACILITIES[:7]] + ['oso_ui_open']                                     # P1
        + ['oso_wk_in', 'oso_wk_wd', 'oso_wk_out', 'oso_lw_in', 'oso_lw_wd', 'oso_lw_out',               # P2 장부(이번 주·지난주)
           'oso_rc_troop', 'oso_rc_dest', 'oso_rc_qty', 'oso_confirm', 'oso_fin_amt', 'oso_lv_infirmary'])
STORES = ['trp_oso_store_1', 'trp_oso_store_2', 'trp_oso_store_3']
STORE = STORES[0]
UI_SLOT = 0                    # trp_oso_store_1 슬롯 0~99: 화면 오버레이 번호(OSO_11 2절)
MENU, ANCHOR = 'menu_stronghold', 'mno_town_leave'
MENU_OPTIONS_EXPECT = 15       # 2026-11-28 실측. 다르면 다른 생성기가 요새 메뉴를 바꾼 것이니 멈춘다
HQ, SETTINGS, HOOK_PRSNT = 'prsnt_oso_hq', 'prsnt_oso_settings', 'prsnt_mod_options'
RECRUIT, FINANCE = 'prsnt_oso_recruit', 'prsnt_oso_finance'
NEW_PRSNT = [HQ, SETTINGS, RECRUIT, FINANCE]
NEW_SCRIPTS = ['oso_validate', 'oso_init', 'oso_garrison_limit',
               'oso_troop_wage', 'oso_upkeep', 'oso_log', 'oso_recruit_calc', 'oso_recruit_do', 'oso_deposit', 'oso_withdraw']
OPENS = {'recruit': RECRUIT, 'finance': FINANCE}      # 본부 기능 버튼 중 화면이 있는 것(나머지는 '준비 중')
WAGE_SRC = 'game_get_troop_wage'
# 원본 주급 공식 구간에 허용하는 연산(값 계산·조회만). 다른 연산이 섞이면 생성기가 멈춘다
WAGE_OPS = {'try_begin', 'else_try_begin', 'end_try', 'eq', 'gt', 'ge', 'is_between', 'assign', 'store_character_level', 'val_add', 'val_mul',
            'val_div', 'val_max', 'troop_get_slot', 'troop_is_mounted', 'store_skill_level', 'store_mul', 'store_sub'}
LOG_SLOT = 100                 # trp_oso_store_1 슬롯 100 = 기록 누계, 101~ = 기록(5칸 x log_size)
LOG_KINDS = {'recruit': 1, 'deposit': 2, 'withdraw': 3}
FUNDS_CAP = 1000000000
AMOUNTS = [1000, 10000, 100000, 1000000]
QTYS = [1, 5, 10, 25, 50]
CONFIRM_SLOTS = (90, 91)       # 확인 패널 확인·취소(모집·재정 공용)
OPEN_BUTTON = (500, 64)        # 모드 옵션: 'pandol 기능'(200, 24), '완료'(500, 24), 'Pendor Tweaks'(800, 24) 위 줄
SH = 'p_snake_stronghold'
GM_QUEST = 'qst_order_grandmaster'
REBUILD_VAR = 'order_stronghold_upgrade_days'
EXCHANGE_FLAG = ('trp_quick_battle_6_player', 406, 12)   # 교환 화면 확장 표식(성 주둔군 선택지와 같은 값)
SLOT_ORDER, SLOT_RANK = 162, 72                           # trp_player 소속 기사, 세력 계급
ELSE = 'else_try_begin'
TF_CENTER, TF_LEFT, TF_OUTLINE = 16, 0, 65536
FEATURES = [('recruit', '모집소'), ('promote', '승급소'), ('garrison', '주둔군'), ('training', '훈련'), ('facility', '시설'),
            ('finance', '재정'), ('storage', '창고'), ('stable', '마구간'), ('supply', '보급'), ('patrol', '순찰대'), ('report', '보고서')]
TEXTS = [
    ('opt_hq', '기사단 본부'),
    ('opt_garrison', '주둔군 관리 ({reg1}/{reg2})'),
    ('rebuild', '{s4}^^요새 재건이 끝날 때까지 {reg1}일 남았습니다. 그동안은 주둔군 관리만 할 수 있습니다.'),
    ('hq_title', '기사단 본부'),
    ('hq_head', '{s1} 기사단장'),
    ('hq_funds', '기사단 자금 {reg1} 데나르'),
    ('hq_garrison', '주둔군 {reg1}/{reg2}명'),
    ('hq_troops', '기사 {s2}, 하사관 {s3}'),
    ('hq_convert', '변환 원본: 기사 <- {s4}, 하사관 <- {s5}'),
    ('hq_build_none', '건설: 진행 중인 공사 없음'),
    ('hq_patrol', '순찰대 {reg1}/{reg2}개'),
    ('hq_ok', '시설 상태: 정상'),
    ('hq_suspended', '시설 상태: 유지비 부족으로 효과 정지'),
    ('hq_status', '기능 버튼을 누르면 해당 화면으로 갑니다.'),
    ('hq_soon', '{s0}: 준비 중인 기능입니다(다음 단계에서 열림).'),
    ('hq_back', '요새 메뉴로'),
    ('set_title', '기사단 요새 설정'),
    ('set_on', '기사단 요새 기능 사용'),
    ('set_note', '끄면 요새 메뉴의 기사단 본부와 주둔군 관리 선택지가 사라집니다. 시설 등급과 자금은 그대로 남습니다.'),
    ('set_done', '완료'),
    ('open', '기사단 요새'),
    # P2 모집소
    ('rc_title', '모집소'),
    ('rc_knight', '기사'), ('rc_sergeant', '하사관'), ('rc_party', '부대로'), ('rc_garrison', '주둔군으로'),
    ('rc_troop', '병종: {s1} (레벨 {reg1})'),
    ('rc_wage', '주급 {reg1} 데나르, 1명 모집가 {reg2} 데나르 (주급 x {reg3})'),
    ('rc_path', '변환 경로: {s2} -> {s1} (작전실 또는 승급소)'),
    ('rc_to_party', '배치: 부대 (빈 자리 {reg1}명)'),
    ('rc_to_garrison', '배치: 요새 주둔군 (빈 자리 {reg1}명)'),
    ('rc_max_funds', '모집 가능 최대 {reg1}명 (제한: 기사단 자금)'),
    ('rc_max_party', '모집 가능 최대 {reg1}명 (제한: 부대 빈 자리)'),
    ('rc_max_garrison', '모집 가능 최대 {reg1}명 (제한: 주둔 한도)'),
    ('rc_qty', '수량'),
    ('rc_total', '합계 {reg1} 데나르, 늘어나는 주급 {reg2} 데나르'),
    ('rc_max', '최대'),
    ('rc_go', '모집'),
    ('rc_none', '지금은 모집할 수 없습니다.'),
    ('rc_confirm', '{s1} {reg1}명을 {s2}에 모집합니다.^기사단 자금 {reg2} -> {reg3} 데나르'),
    ('rc_party_name', '부대'), ('rc_garrison_name', '요새 주둔군'),
    ('rc_done', '{s1} {reg1}명을 모집했습니다. (기사단 자금 -{reg2} 데나르)'),
    ('rc_fail', '모집하지 못했습니다(자금 또는 자리가 바뀜). 다시 확인하세요.'),
    ('to_hq', '본부로'),
    ('ok', '확인'), ('cancel', '취소'),
    # P2 재정
    ('fn_title', '재정'),
    ('fn_gold', '소지금 {reg1} 데나르'),
    ('fn_week', '이번 주: 입금 {reg1}, 인출 {reg2}, 지출 {reg3} 데나르'),
    ('fn_last', '지난주: 입금 {reg1}, 인출 {reg2}, 지출 {reg3} 데나르'),
    ('fn_upkeep', '예상 주간 시설 유지비 {reg1} 데나르 (7일마다 정산, 정산은 다음 단계에서 시작)'),
    ('fn_in', '입금'), ('fn_out', '인출'), ('fn_all', '전액'),
    ('fn_cf_in', '기사단 자금에 {reg1} 데나르를 입금합니다.^소지금 {reg2} -> {reg3} 데나르'),
    ('fn_cf_out', '기사단 자금에서 {reg1} 데나르를 인출합니다.^기사단 자금 {reg2} -> {reg3} 데나르'),
    ('fn_cf_zero', '옮길 금액이 없습니다.'),
    ('fn_done_in', '기사단 자금에 {reg1} 데나르를 입금했습니다.'),
    ('fn_done_out', '기사단 자금에서 {reg1} 데나르를 인출했습니다.'),
] + [(f'f_{k}', v) for k, v in FEATURES] + [(f'amt_{a}', f'{a:,}') for a in AMOUNTS] + [(f'qty_{q}', str(q)) for q in QTYS]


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
    return lim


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
            'store_current_day :l0', 'assign oso_last_day :l0', f'assign oso_version {VERSION}', 'end_try']
    limit = ['assign :l0 oso_lv_barracks', f'val_clamp :l0 1 {len(lim) + 1}', f'assign reg0 {lim[0]}']
    for lv, n in enumerate(lim[1:], 2):
        limit += ['try_begin', f'eq :l0 {lv}', f'assign reg0 {n}', 'end_try']
    return dict(oso_validate=validate, oso_init=init, oso_garrison_limit=limit, **p2_scripts(cfg))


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
    return dict(oso_upkeep=upkeep, oso_log=log, oso_recruit_calc=calc, oso_recruit_do=do, oso_deposit=deposit, oso_withdraw=withdraw)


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


def p2_presentations(cfg, mesh, text, place, keep):
    """P2 화면: 모집소·재정. 각 화면은 (불러오기, 매 프레임, 이벤트) 연산 기호 목록을 돌려준다.
    확인 패널: 실행 버튼이 oso_confirm(1 모집, 2 입금, 3 인출)을 켜고 화면을 다시 열면, 불러오기 끝에 겹침 판·문구·확인·취소를 만든다.
    패널이 떠 있는 동안 이벤트는 확인·취소만 받는다. 불러오기 첫머리에서 이 화면이 쓰는 슬롯을 -1로 비워 지난 화면의 번호와 섞이지 않게 한다."""
    mk, ms = cfg['recruit']['wage_mul_knight'], cfg['recruit']['wage_mul_sergeant']
    ok_s, cancel_s = CONFIRM_SLOTS

    def reset(slots):
        return [f'troop_set_slot {STORE} {UI_SLOT + k} -1' for k in slots]

    def head(title):
        return ['presentation_set_duration 999999', 'set_fixed_point_multiplier 1000',
                'call_script oso_validate 1', 'try_begin', '!eq reg0 0', 'presentation_set_duration 0', 'end_try',
                'assign :l20 reg4', 'assign :l21 reg5',
                *text(title, 500, 690, TF_CENTER | TF_OUTLINE), 'assign reg1 oso_funds', *text('hq_funds', 60, 640)]

    def tbutton(q, x, y, slot):          # 글자 버튼(작은 수량·금액 버튼)
        return [f'create_button_overlay reg20 qstr_oso_{q} 0', *place(x, y), *keep(slot)]

    def gbutton(q, x, y, slot):
        return [f'create_game_button_overlay reg20 qstr_oso_{q}', *place(x, y), *keep(slot)]

    def panel(body):
        # 어두운 테두리 + 밝은 불투명 판(2026-11-28 게임 내: 반투명 검은 판은 검은 글씨가 안 보이고 아래 버튼이 비쳤다)
        plane = lambda x, y, w, h, color: [  # noqa: E731
            f'create_mesh_overlay reg20 {mesh["mesh_white_plane"]}', f'position_set_x 1 {w * 50}', f'position_set_y 1 {h * 50}',
            'overlay_set_size reg20 1', *place(x, y), f'overlay_set_color reg20 {color}', 'overlay_set_alpha reg20 255']
        return [*plane(194, 214, 612, 292, 0x3A2A1A), *plane(200, 220, 600, 280, 0xEFE4C8),
                *body, *gbutton('ok', 380, 250, ok_s), *gbutton('cancel', 620, 250, cancel_s)]

    def on(slot, acts):
        return [f'troop_get_slot :l2 {STORE} {UI_SLOT + slot}', 'try_begin', 'eq :l0 :l2', *acts, 'end_try']

    # ---------------- 모집소 (슬롯 40~52)
    me = f'start_presentation {RECRUIT}'
    rc = [*head('rc_title'), *reset(list(range(40, 53)) + [ok_s, cancel_s]),
          'call_script oso_recruit_calc', 'assign :l10 reg10', 'assign :l11 reg11', 'assign :l12 reg12', 'assign :l13 reg13',
          'assign :l14 reg14', 'assign :l15 reg15',
          'try_begin', 'ge :l14 1', 'store_add :l16 :l14 1', 'val_clamp oso_rc_qty 1 :l16', ELSE, 'assign oso_rc_qty 0', 'end_try',
          f'party_get_num_companions :l1 {SH}', 'call_script oso_garrison_limit', 'assign reg2 reg0', 'assign reg1 :l1',
          *text('hq_garrison', 560, 640),
          # 패널이 떠 있으면 본문을 만들지 않는다(2026-11-28 게임 내: 글자 버튼은 메시 판 위에 그려져 패널을 뚫고 보임)
          'try_begin', 'eq oso_confirm 0',
          *gbutton('rc_knight', 150, 580, 40), *gbutton('rc_sergeant', 350, 580, 41),
          *gbutton('rc_party', 620, 580, 42), *gbutton('rc_garrison', 840, 580, 43),
          'store_character_level :l17 :l10', 'str_store_troop_name 1 :l10', 'assign reg1 :l17', *text('rc_troop', 60, 515),
          'assign reg1 :l11', 'assign reg2 :l12', f'assign reg3 {mk}', 'try_begin', 'eq oso_rc_troop 1', f'assign reg3 {ms}', 'end_try',
          *text('rc_wage', 60, 485),
          'str_store_troop_name 2 :l20', 'try_begin', 'eq oso_rc_troop 1', 'str_store_troop_name 2 :l21', 'end_try',
          *text('rc_path', 60, 455),
          'assign reg1 :l13', 'try_begin', 'eq oso_rc_dest 0', *text('rc_to_party', 60, 425), ELSE, *text('rc_to_garrison', 60, 425), 'end_try',
          'assign reg1 :l14', 'try_begin', 'eq :l15 1', *text('rc_max_funds', 60, 395),
          ELSE, 'eq :l15 2', *text('rc_max_party', 60, 395), ELSE, *text('rc_max_garrison', 60, 395), 'end_try',
          'try_begin', 'ge :l14 1',
          *text('rc_qty', 60, 330), 'store_add :l16 :l14 1', 'create_number_box_overlay reg20 1 :l16', *place(140, 325),
          'overlay_set_val reg20 oso_rc_qty', *keep(44),
          *[x for i, q in enumerate(QTYS) for x in tbutton(f'qty_{q}', 360 + 70 * i, 330, 45 + i)],
          *tbutton('rc_max', 360 + 70 * len(QTYS), 330, 50),
          'store_mul :l18 :l12 oso_rc_qty', 'store_mul :l19 :l11 oso_rc_qty', 'assign reg1 :l18', 'assign reg2 :l19', *text('rc_total', 60, 280),
          *gbutton('rc_go', 300, 24, 51),
          ELSE, *text('rc_none', 60, 330), 'end_try',
          *gbutton('to_hq', 700, 24, 52),
          ELSE, 'eq oso_confirm 1', 'ge oso_rc_qty 1',
          *panel(['str_store_troop_name 1 :l10', 'str_store_string 2 qstr_oso_rc_party_name',
                  'try_begin', 'eq oso_rc_dest 1', 'str_store_string 2 qstr_oso_rc_garrison_name', 'end_try',
                  'assign reg1 oso_rc_qty', 'assign reg2 oso_funds', 'store_mul :l18 :l12 oso_rc_qty', 'store_sub reg3 oso_funds :l18',
                  *text('rc_confirm', 500, 360, TF_CENTER)]),
          'end_try']
    rc_run = ['try_begin', 'key_clicked 1',
              'try_begin', 'gt oso_confirm 0', 'assign oso_confirm 0', me, ELSE, f'start_presentation {HQ}', 'end_try', 'end_try']
    rc_ev = ['store_trigger_param_1 :l0', 'store_trigger_param_2 :l1',
             'try_begin', 'eq oso_confirm 0',
             *on(40, ['assign oso_rc_troop 0', me]), *on(41, ['assign oso_rc_troop 1', me]),
             *on(42, ['assign oso_rc_dest 0', me]), *on(43, ['assign oso_rc_dest 1', me]),
             *on(44, ['assign oso_rc_qty :l1', me]),
             *[x for i, q in enumerate(QTYS) for x in on(45 + i, [f'assign oso_rc_qty {q}', me])],
             *on(50, ['assign oso_rc_qty 999999', me]),
             *on(51, ['try_begin', 'ge oso_rc_qty 1', 'assign oso_confirm 1', 'end_try', me]),
             *on(52, [f'start_presentation {HQ}']),
             ELSE,
             *on(ok_s, ['call_script oso_recruit_do', 'assign oso_confirm 0', me]),
             *on(cancel_s, ['assign oso_confirm 0', me]),
             'end_try']

    # ---------------- 재정 (슬롯 70~80)
    me = f'start_presentation {FINANCE}'
    fn = [*head('fn_title'), *reset(list(range(70, 81)) + [ok_s, cancel_s]),
          'store_troop_gold :l1 trp_player', 'assign reg1 :l1', *text('fn_gold', 560, 640),
          'assign reg1 oso_wk_in', 'assign reg2 oso_wk_wd', 'assign reg3 oso_wk_out', *text('fn_week', 60, 560),
          'assign reg1 oso_lw_in', 'assign reg2 oso_lw_wd', 'assign reg3 oso_lw_out', *text('fn_last', 60, 530),
          'call_script oso_upkeep', 'assign reg1 reg0', *text('fn_upkeep', 60, 500),
          'try_begin', 'eq oso_confirm 0',
          *text('fn_in', 60, 410), *[x for i, a in enumerate(AMOUNTS) for x in tbutton(f'amt_{a}', 220 + 130 * i, 410, 70 + i)],
          *tbutton('fn_all', 220 + 130 * len(AMOUNTS), 410, 74),
          *text('fn_out', 60, 350), *[x for i, a in enumerate(AMOUNTS) for x in tbutton(f'amt_{a}', 220 + 130 * i, 350, 75 + i)],
          *tbutton('fn_all', 220 + 130 * len(AMOUNTS), 350, 79),
          *gbutton('to_hq', 500, 24, 80),
          # 확인 패널: 실제로 옮겨질 금액(소지금·자금·상한으로 줄인 값)을 보인다
          ELSE, 'eq oso_confirm 2',
          'assign :l3 oso_fin_amt', 'try_begin', '!ge :l3 0', 'assign :l3 :l1', 'end_try', 'val_min :l3 :l1',
          f'store_sub :l4 {FUNDS_CAP} oso_funds', 'val_min :l3 :l4', 'val_max :l3 0',
          *panel(['try_begin', 'gt :l3 0', 'assign reg1 :l3', 'assign reg2 :l1', 'store_sub reg3 :l1 :l3', *text('fn_cf_in', 500, 360, TF_CENTER),
                  ELSE, *text('fn_cf_zero', 500, 360, TF_CENTER), 'end_try']),
          ELSE, 'eq oso_confirm 3',
          'assign :l3 oso_fin_amt', 'try_begin', '!ge :l3 0', 'assign :l3 oso_funds', 'end_try', 'val_min :l3 oso_funds', 'val_max :l3 0',
          *panel(['try_begin', 'gt :l3 0', 'assign reg1 :l3', 'assign reg2 oso_funds', 'store_sub reg3 oso_funds :l3',
                  *text('fn_cf_out', 500, 360, TF_CENTER), ELSE, *text('fn_cf_zero', 500, 360, TF_CENTER), 'end_try']),
          'end_try']
    fn_run = ['try_begin', 'key_clicked 1',
              'try_begin', 'gt oso_confirm 0', 'assign oso_confirm 0', me, ELSE, f'start_presentation {HQ}', 'end_try', 'end_try']
    fn_ev = ['store_trigger_param_1 :l0',
             'try_begin', 'eq oso_confirm 0',
             *[x for i, a in enumerate(AMOUNTS) for x in on(70 + i, [f'assign oso_fin_amt {a}', 'assign oso_confirm 2', me])],
             *on(74, ['assign oso_fin_amt -1', 'assign oso_confirm 2', me]),
             *[x for i, a in enumerate(AMOUNTS) for x in on(75 + i, [f'assign oso_fin_amt {a}', 'assign oso_confirm 3', me])],
             *on(79, ['assign oso_fin_amt -1', 'assign oso_confirm 3', me]),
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
    lim = check_config(cfg)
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
            ('trp', EXCHANGE_FLAG[0]), ('pt', 'pt_stronghold_patrol'), ('script', WAGE_SRC), ('p', 'p_main_party')]
    for kind, name in need:
        if name not in N[kind]:
            raise PortError(f'입력에 {name}이 없다')
    T = N['trp']
    if T.index('trp_player_knight') != T.index('trp_kraken_knight') + 1 or T.index('trp_kraken_knight') - T.index('trp_dragon_knight') != 18:
        raise PortError('기사단 기사 병종 배열(19개 + CKO)이 예상과 다르다')
    bad = [t for _, t in TEXTS if not font_ok(t)]
    if bad:
        raise PortError(f'글꼴에 없는 문자: {bad}')
    mesh = {n: i for i, n in enumerate(x.split()[0] for x in read_lines(os.path.join(out, 'meshes.txt')) if x.startswith('mesh_'))}
    for m in ('mesh_load_window', 'mesh_checkbox_off', 'mesh_checkbox_on', 'mesh_white_plane'):
        if m not in mesh:
            raise PortError(f'입력에 {m}이 없다')

    # ---- 변수(배치 고정)
    n_in = len(N['var'])
    lay = layout or dict(base=BASE_DEFAULT, vars=[])
    if n_in > lay['base']:
        raise PortError(f'입력 변수 {n_in}개가 배치 base {lay["base"]}를 넘는다 — 앞 단계 변수가 늘었다. 배치를 새로 정하기 전 확인')
    if lay['vars'] != VARS[:len(lay['vars'])]:
        raise PortError('배치 파일의 변수 순서가 생성기와 다르다(세이브 호환)')
    order = list(lay['vars']) + [v for v in VARS if v not in lay['vars']]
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

    # ---- 조립기
    amod = type('M', (), {})(); amod.kinds = dict(KINDS); amod.N = {k2: list(v) for k2, v in N.items()}
    amod.N['var'] = list(N['var']) + pads + order
    amod.N['trp'] = list(T) + STORES
    amod.N['qstr'] = list(N['qstr']) + [f'qstr_oso_{k2}' for k2, _ in TEXTS]
    amod.N['script'] = list(N['script']) + NEW_SCRIPTS
    amod.N['prsnt'] = list(N['prsnt']) + NEW_PRSNT
    asm = lambda lines, where: assemble(lines, amod, where)  # noqa: E731
    line = lambda lines, where: ' ' + ' '.join(block_tokens(asm(lines, where))) + ' '  # noqa: E731

    # ---- 빠른 문자열
    QL = read_lines(os.path.join(out, 'quick_strings.txt')); qb, qt = split_tail(QL)
    if int(qb[0].strip()) != len(N['qstr']):
        raise PortError('quick_strings.txt 개수가 이름표와 다르다')
    qb[0] = qb[0].replace(qb[0].strip(), str(len(N['qstr']) + len(TEXTS)))
    write_lines(os.path.join(out, 'quick_strings.txt'), qb + [f'qstr_oso_{k2} {txt(v)}' for k2, v in TEXTS] + [''] * max(qt, 1))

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
        sb[h[0] + 1] = ' ' + ' '.join(block_tokens(ops + asm(['call_script oso_init'], name))) + ' '
    bodies = script_bodies(cfg, lim)
    wage = asm(['store_script_param_1 :l0'], 'oso_troop_wage') + wage_ops(sb, N, amod.kinds)
    for n in NEW_SCRIPTS:
        sb += [f'{n} -1', ' ' + ' '.join(block_tokens(wage)) + ' ' if n == 'oso_troop_wage' else line(bodies[n], n)]
    sb[1] = sb[1].replace(sb[1].strip(), str(len(N['script']) + len(NEW_SCRIPTS)))
    write_lines(os.path.join(out, 'scripts.txt'), sb + [''] * max(st, 1))

    # ---- 요새 메뉴: 머리 끝 재건 문구, 떠나기 앞 선택지 2개
    ML = read_lines(os.path.join(out, 'menus.txt')); mb, mt = split_tail(ML)
    i = [j for j, x in enumerate(mb) if x.split()[:1] == [MENU]]
    if len(i) != 1:
        raise PortError(f'{MENU} 위치 {len(i)}개')
    i = i[0]; t = mb[i].split(); head, j = parse_block(t, 4); n_opt = int(t[-1])
    if j != len(t) - 1 or n_opt != MENU_OPTIONS_EXPECT:
        raise PortError(f'{MENU} 구조가 예상과 다르다(선택지 {n_opt}개, 예상 {MENU_OPTIONS_EXPECT})')
    head += asm(['call_script oso_validate 0',
                 'try_begin', 'eq reg0 6', f'assign reg1 {REBUILD_VAR}', 'str_store_string 4 qstr_oso_rebuild', 'end_try'], 'menu head')
    mb[i] = ' '.join(t[:4] + block_tokens(head) + [str(n_opt + 2)])
    if mb[i + 1].split().count(ANCHOR) != 1:
        raise PortError(f'{MENU}에 {ANCHOR}가 하나가 아니다')
    blk = lambda lines, w: ' '.join(block_tokens(asm(lines, w)))  # noqa: E731
    hq_cond = blk(['call_script oso_validate 0', 'eq reg0 0'], 'hq cond')
    hq_cons = blk([f'start_presentation {HQ}'], 'hq cons')
    g_cond = blk(['call_script oso_validate 0', 'assign :l0 reg0', 'try_begin', 'eq :l0 6', 'assign :l0 0', 'end_try', 'eq :l0 0',
                  f'party_get_num_companions :l1 {SH}', 'call_script oso_garrison_limit', 'assign reg2 reg0', 'assign reg1 :l1'], 'garrison cond')
    g_cons = blk([f'troop_set_slot {EXCHANGE_FLAG[0]} {EXCHANGE_FLAG[1]} {EXCHANGE_FLAG[2]}', 'change_screen_exchange_members 1'],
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
    # 본부: 머리(기사단·자금·주둔), 요약, 기능 버튼 11개(4열), 상태 줄, 요새 메뉴로
    hq = ['presentation_set_duration 999999', 'set_fixed_point_multiplier 1000',
          'call_script oso_validate 1', 'assign :l10 reg1', 'assign :l11 reg2', 'assign :l12 reg3', 'assign :l13 reg4', 'assign :l14 reg5',
          *text('hq_title', 500, 690, TF_CENTER | TF_OUTLINE),
          'str_store_faction_name 1 :l12', *text('hq_head', 60, 640),
          'assign reg1 oso_funds', *text('hq_funds', 60, 605),
          f'party_get_num_companions :l1 {SH}', 'call_script oso_garrison_limit', 'assign reg2 reg0', 'assign reg1 :l1',
          *text('hq_garrison', 560, 605),
          'str_store_troop_name 2 :l10', 'str_store_troop_name 3 :l11', *text('hq_troops', 60, 545),
          'str_store_troop_name 4 :l13', 'str_store_troop_name 5 :l14', *text('hq_convert', 60, 515),
          *text('hq_build_none', 60, 485),
          'store_num_parties_of_template :l2 pt_stronghold_patrol', 'assign reg1 :l2', f'assign reg2 {cfg["patrol_max"]}',
          *text('hq_patrol', 60, 455),
          'try_begin', 'eq oso_suspended 0', *text('hq_ok', 60, 425), ELSE, *text('hq_suspended', 60, 425), 'end_try']
    for n, (key, _) in enumerate(FEATURES):
        x, y = 140 + 240 * (n % 4), 350 - 60 * (n // 4)
        hq += [f'create_game_button_overlay reg20 qstr_oso_f_{key}', *place(x, y), *keep(n)]
    hq += [*text('hq_status', 500, 140, TF_CENTER), *keep(20),
           'create_game_button_overlay reg20 qstr_oso_hq_back', *place(500, 24), *keep(21)]
    hq_run = ['try_begin', 'key_clicked 1', 'presentation_set_duration 0', 'end_try']
    hq_ev = ['store_trigger_param_1 :l0',
             f'troop_get_slot :l1 {STORE} {UI_SLOT + 21}', f'troop_get_slot :l2 {STORE} {UI_SLOT + 20}',
             'try_begin', 'eq :l0 :l1', 'presentation_set_duration 0', 'end_try',
             # 버튼마다 분기(빠른 문자열 번호를 계산해 쓰지 않는다: 계산값의 종류 표시 처리가 실측되지 않음)
             *[x for n, (key, _) in enumerate(FEATURES) for x in (
                 f'troop_get_slot :l5 {STORE} {UI_SLOT + n}', 'try_begin', 'eq :l0 :l5',
                 *(['assign oso_confirm 0', 'assign oso_rc_qty 1', f'start_presentation {OPENS[key]}'] if key in OPENS else
                   [f'str_store_string 0 qstr_oso_f_{key}', 'str_store_string 0 qstr_oso_hq_soon', 'overlay_set_text :l2 0']),
                 'end_try')]]
    # 설정: 켜기 체크박스, 설명, 완료(모드 옵션으로)
    st_load = ['presentation_set_duration 999999', 'set_fixed_point_multiplier 1000',
               *text('set_title', 500, 690, TF_CENTER | TF_OUTLINE),
               f'create_check_box_overlay reg20 {mesh["mesh_checkbox_off"]} {mesh["mesh_checkbox_on"]}', *place(250, 560), *keep(30),
               'store_sub :l0 1 oso_off', 'val_clamp :l0 0 2', 'overlay_set_val reg20 :l0',
               *text('set_on', 290, 555),
               *text('set_note', 250, 500), 'position_set_x 1 800', 'position_set_y 1 800', 'overlay_set_size reg20 1',
               'create_game_button_overlay reg20 qstr_oso_set_done', *place(500, 24), *keep(31)]
    back = f'start_presentation {HOOK_PRSNT}'
    st_run = ['try_begin', 'key_clicked 1', back, 'end_try']
    st_ev = ['store_trigger_param_1 :l0', 'store_trigger_param_2 :l1',
             f'troop_get_slot :l2 {STORE} {UI_SLOT + 30}', f'troop_get_slot :l3 {STORE} {UI_SLOT + 31}',
             'try_begin', 'eq :l0 :l2', 'store_sub oso_off 1 :l1', 'val_clamp oso_off 0 2',
             ELSE, 'eq :l0 :l3', back, 'end_try']
    PL = read_lines(os.path.join(out, 'presentations.txt')); pb, pt = split_tail(PL)
    if int(pb[1].strip()) != len(N['prsnt']):
        raise PortError('presentations.txt 개수가 이름표와 다르다')
    pb[1] = pb[1].replace(pb[1].strip(), str(len(N['prsnt']) + len(NEW_PRSNT)))
    rc, fn = p2_presentations(cfg, mesh, text, place, keep)
    for name, (ld, rn, ev) in ((HQ, (hq, hq_run, hq_ev)), (SETTINGS, (st_load, st_run, st_ev)), (RECRUIT, rc), (FINANCE, fn)):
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
                barracks_limit=lim, layout=dict(base=lay['base'], vars=order))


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
