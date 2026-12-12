"""OSO 생성기: 스크립트 생성. 조립과 실행은 oso_patch.py(모두 거기서 다시 내보낸다)."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from oso_const import *  # noqa: E402,F401,F403
from oso_ui import *  # noqa: E402,F401,F403


def cfg_fix(P):
    """값 사이 제약을 맞추는 연산(최종 검수 OSO-C03). oso_const.check_config가 빌드 때만 보던 제약을 게임 안에서도 지킨다:
    병영 한도는 등급에 따라 줄지 않는다. 등급 2부터 차례로, 앞 등급 값보다 작으면 앞 등급 값으로 올린다(기본값에서는 아무것도 바뀌지 않는다).
    check_config가 보는 값 사이 제약은 이것 하나다. 범위는 화면과 읽기가 이미 자른다. 그런 값이 없는 목록(OMCS 수치 설정)에서는 빈 목록."""
    w = 'barracks_limit'
    lv = sorted(int(k[len(w):]) for k, *_ in P if k.startswith(w) and k[len(w):].isdigit())
    return [f'val_max oso_c_{w}{b} oso_c_{w}{a}' for a, b in zip(lv, lv[1:])]


def cfg_scripts(P):
    """P10: 기본값 넣기, 공용 파일에서 읽기(없는 키는 기본값, 범위로 자름), 공용 파일에 쓰기.
    읽은 직후와 쓰기 직전에 값 사이 제약(cfg_fix)을 맞춘다. 값을 바꾸는 곳(수치 설정 화면, 설정 파일 불러오기)은 모두 바꾼 직후 oso_cfg_save를 부른다.
    새 스크립트를 따로 두지 않는 까닭: 16단계 스크립트 수가 바뀌면 뒤 단계(OMCS, DFES) 스크립트 번호가 모두 밀린다."""
    dflt = [f'assign oso_c_{k} {d}' for k, d, *_ in P]
    load = ['dict_create :l0', 'dict_load_file_json :l0 qstr_oso_cfg_file']
    for k, d, lo, hi, *_ in P:
        load += [f'dict_get_int oso_c_{k} :l0 qstr_oso_ck_{k} {d}', f'val_clamp oso_c_{k} {lo} {hi + 1}']
    load += [*cfg_fix(P), 'dict_free :l0']
    save = [*cfg_fix(P), 'dict_create :l0', *[f'dict_set_int :l0 qstr_oso_ck_{k} oso_c_{k}' for k, *_ in P],
            'dict_save_json :l0 qstr_oso_cfg_file', 'dict_free :l0']
    return dict(oso_cfg_default=dflt, oso_cfg_load=load, oso_cfg_save=save)


def cfg_texts(P):
    return [(f'ck_{k}', '{!}' + k) for k, *_ in P] + [(f'cl_{k}', lab) for k, _d, _lo, _hi, lab, _pg in P if lab]


def script_bodies(cfg, lim):
    validate = [
        'store_script_param_1 :l0', 'assign :l1 0',
        f'troop_get_slot :l2 trp_player {SLOT_ORDER}', 'store_faction_of_troop :l3 :l2', f'store_faction_of_party :l4 {SH}',
        'try_begin', '!eq oso_off 0', '!eq :l0 2', 'assign :l1 1',      # 모드 0 판정, 1 변환 원본까지, 2 = 기능을 껐어도 자격만 본다(요새 메뉴의 설정 줄, U14)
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
        # A150: 변환 원본 = 그 기사단의 귀족 한 종(oso_nb_troop은 reg0을 쓰므로 사유를 되돌린다)
        'assign :l5 reg0', 'call_script oso_nb_troop :l2', 'assign reg4 reg0', 'assign reg5 reg0', 'assign reg0 :l5',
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
            'assign oso_version 3', 'end_try',
            # 4(OSO_23 A132): 순찰대 기록·기본 인원을 trp_oso_store_1에서 trp_oso_store_5로(번호·칸 그대로), 옛 자리는 0으로
            'try_begin', '!ge oso_version 4',
            f'try_for_range :l0 0 {OLD_OP_N * OP_W}', f'store_add :l1 :l0 {OLD_OP_BASE}', f'troop_get_slot :l2 {STORE} :l1', f'store_add :l3 :l0 {OP_BASE}',
            f'troop_set_slot {OPS} :l3 :l2', f'troop_set_slot {STORE} :l1 0', 'end_try',
            f'try_for_range :l0 0 {OLD_OP_N * RS_W}', f'store_add :l1 :l0 {OLD_RS_BASE}', f'troop_get_slot :l2 {STORE} :l1', f'store_add :l3 :l0 {RS_BASE}',
            f'troop_set_slot {OPS} :l3 :l2', f'troop_set_slot {STORE} :l1 0', 'end_try',
            'assign oso_version 4', 'end_try']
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
    # OSO_19: oso_ord_pick(고른 기사단), 병종 2 = 귀족 신병(값 고정, 요새 인원까지, 제한 사유 4)
    calc = ['call_script oso_validate 0', 'call_script oso_ord_pick', 'assign :l0 reg1', 'try_begin', 'eq oso_rc_troop 1', 'assign :l0 reg2', 'end_try',
            'try_begin', 'eq oso_rc_troop 2', 'call_script oso_nb_troop reg1', 'assign :l0 reg0', 'end_try',
            'call_script oso_troop_wage :l0', 'assign :l1 reg0',
            f'store_mul :l2 :l1 {mk}', 'try_begin', 'eq oso_rc_troop 1', f'store_mul :l2 :l1 {ms}', 'end_try',
            'try_begin', 'eq oso_rc_troop 2', f'assign :l2 {cfg["orders"]["noble_price"]}', 'end_try',
            'try_begin', 'eq oso_rc_dest 0', 'party_get_free_companions_capacity :l3 p_main_party', 'assign :l7 2',
            ELSE, 'call_script oso_garrison_limit', f'party_get_num_companions :l4 {SH}', 'store_sub :l3 reg0 :l4', 'assign :l7 3', 'end_try',
            'val_max :l3 0', 'store_add :l5 :l3 1', 'try_begin', 'gt :l2 0', 'store_div :l5 oso_funds :l2', 'end_try',   # 값 0이면 자금 제한 없음
            'assign :l6 :l3', 'try_begin', 'ge :l3 :l5', 'assign :l6 :l5', 'assign :l7 1', 'end_try',
            'try_begin', 'eq oso_rc_troop 2', 'gt :l6 oso_nb_pool', 'assign :l6 oso_nb_pool', 'assign :l7 4', 'end_try', 'val_max :l6 0',
            'assign reg10 :l0', 'assign reg11 :l1', 'assign reg12 :l2', 'assign reg13 :l3', 'assign reg14 :l6', 'assign reg15 :l7']
    do = ['call_script oso_recruit_calc', 'assign :l0 oso_rc_qty', 'assign :l1 reg10', 'assign :l2 reg12', 'assign :l3 reg14', 'assign :l9 0',
          'try_begin', 'ge :l0 1', 'ge :l3 :l0', 'store_mul :l4 :l2 :l0', 'ge oso_funds :l4',
          'val_sub oso_funds :l4', 'val_add oso_wk_out :l4',
          'try_begin', 'eq oso_rc_dest 0', 'party_add_members p_main_party :l1 :l0', ELSE, f'party_add_members {SH} :l1 :l0', 'end_try',
          'try_begin', 'eq oso_rc_troop 2', 'val_sub oso_nb_pool :l0', 'val_max oso_nb_pool 0', 'end_try',
          f'call_script oso_log {LOG_KINDS["recruit"]} :l1 :l0 :l4',
          'str_store_troop_name 1 :l1', 'assign reg1 :l0', 'assign reg2 :l4', *paid_msg(':l4', 'oso_rc_done', NOTE_NEWS), 'assign :l9 1',
          'end_try',
          'try_begin', 'eq :l9 0', f'display_message qstr_oso_rc_fail {NOTE_BAD}', 'end_try', 'assign reg0 :l9']
    deposit = ['store_script_param_1 :l0', 'store_troop_gold :l1 trp_player',
               'try_begin', '!ge :l0 0', 'assign :l0 :l1', 'end_try', 'val_min :l0 :l1',
               f'store_sub :l2 {FUNDS_CAP} oso_funds', 'val_min :l0 :l2', 'val_max :l0 0',
               'try_begin', 'gt :l0 0', 'troop_remove_gold trp_player :l0', 'val_add oso_funds :l0', 'val_add oso_wk_in :l0',
               f'call_script oso_log {LOG_KINDS["deposit"]} 0 0 :l0', 'assign reg1 :l0', f'display_message qstr_oso_fn_done_in {NOTE_NEWS}', 'end_try',
               'assign reg0 :l0']
    withdraw = ['store_script_param_1 :l0',
                'try_begin', '!ge :l0 0', 'assign :l0 oso_funds', 'end_try', 'val_min :l0 oso_funds', 'val_max :l0 0',
                'try_begin', 'gt :l0 0', 'val_sub oso_funds :l0', 'val_add oso_wk_wd :l0', 'troop_add_gold trp_player :l0',
                f'call_script oso_log {LOG_KINDS["withdraw"]} 0 0 :l0', 'assign reg1 :l0', f'display_message qstr_oso_fn_done_out {NOTE_NEWS}', 'end_try',
                'assign reg0 :l0']
    # P19(R21) <2 입금·3 인출>: oso_fin_amt로 실제 옮겨질 금액이 있으면 확인 패널, 없으면 알림만
    fplan = ['store_script_param_1 :l0', 'assign :l1 oso_fin_amt', 'store_troop_gold :l2 trp_player',
             'try_begin', 'eq :l0 3', 'assign :l2 oso_funds', 'end_try', 'try_begin', '!ge :l1 0', 'assign :l1 :l2', 'end_try', 'val_min :l1 :l2',
             'try_begin', 'eq :l0 2', f'store_sub :l3 {FUNDS_CAP} oso_funds', 'val_min :l1 :l3', 'end_try',
             'try_begin', 'gt :l1 0', 'assign oso_confirm :l0',
             ELSE, 'eq :l0 2', f'ge oso_funds {FUNDS_CAP}', 'gt :l2 0', f'display_message qstr_oso_fn_cap {NOTE_BAD}',      # 받는 쪽이 상한
             ELSE, f'display_message qstr_oso_fn_cf_zero {NOTE_BAD}', 'end_try']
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
    plan = ['call_script oso_validate 1', 'call_script oso_ord_pick', 'assign :l0 reg1', 'assign :l1 reg2', 'assign :l2 reg4', 'assign :l3 reg5',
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
           f'display_message qstr_oso_pm_done_conv {NOTE_NEWS}',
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
           'str_store_troop_name 1 :l3', 'assign reg1 :l5', 'assign reg2 :l7', *paid_msg(':l7', 'oso_pm_done_line', NOTE_NEWS),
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
    qplan = ['call_script oso_validate 0', 'call_script oso_ord_pick', 'assign :l0 reg1', 'assign :l1 reg2', *party,
             'call_script oso_healthy :l6 :l1', 'assign :l7 reg0',
             'call_script oso_troop_wage :l0', f'store_mul :l2 reg0 {mk}', 'call_script oso_troop_wage :l1', f'store_mul :l3 reg0 {ms}',
             'val_sub :l2 :l3', 'val_max :l2 1', 'store_div :l4 oso_funds :l2', 'val_min :l4 :l7', 'val_max :l4 0',
             'assign reg30 :l1', 'assign reg31 :l0', 'assign reg32 :l7', 'assign reg33 :l2', 'assign reg34 :l4']
    qdo = ['store_script_param_1 :l0', 'call_script oso_validate 0', 'try_begin', 'eq reg0 0', 'call_script oso_squire_plan', 'val_min :l0 reg34', 'gt :l0 0',
           'assign :l1 reg30', 'assign :l2 reg31', 'store_mul :l3 reg33 :l0', *party,
           'val_sub oso_funds :l3', 'val_add oso_wk_out :l3', 'call_script oso_move :l6 :l1 :l2 :l0',
           f'call_script oso_log {LOG_KINDS["line"]} :l2 :l0 :l3',
           'str_store_troop_name 1 :l2', 'assign reg1 :l0', 'assign reg2 :l3', *paid_msg(':l3', 'oso_pm_done_line', NOTE_NEWS), 'end_try']
    # P19(R21) <4 변환·5 원본 계열·12 하사관·6 가능한 모두>: 실행할 인원이 있으면 확인 패널, 없으면 알림만
    mplan = ['store_script_param_1 :l0', 'assign :l1 oso_pm_qty',
             'try_begin', 'eq :l0 4', 'call_script oso_convert_plan', 'store_add :l1 reg36 reg37',
             ELSE, 'eq :l0 5', 'call_script oso_line_plan oso_pm_row', 'val_min :l1 reg34',
             ELSE, 'eq :l0 12', 'call_script oso_squire_plan', 'val_min :l1 reg34',
             ELSE, 'call_script oso_line_all 0', 'assign :l1 reg0', 'end_try',
             'try_begin', 'gt :l1 0', 'assign oso_confirm :l0', ELSE, f'display_message qstr_oso_pm_cf_zero {NOTE_BAD}', 'end_try']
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
               'try_begin', 'eq :l18 1', f'display_message qstr_oso_gs_moved_susp {NOTE_NEWS}', ELSE, f'display_message qstr_oso_gs_moved {NOTE_NEWS}', 'end_try',
               'end_try',
               'try_begin', 'gt :l3 0', 'assign reg1 :l3', f'display_message qstr_oso_gs_over {NOTE_BAD}', 'end_try',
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
            'end_try', *[x for m in range(3) for x in ('try_begin', f'eq :l14 {m}', f'display_message qstr_oso_gs_sorted{m} {NOTE_NEWS}', 'end_try')]]
    # 해산 <병종> <인원(음수 = 전부)>(A67): 부상병부터, 영웅 제외, 환급 없음. 스택을 통째로 다시 넣어 부상 수를 맞춘다 → reg0 해산 인원
    dismiss = ['store_script_param :l0 1', 'store_script_param :l1 2', 'assign :l9 0', 'try_begin', 'gt :l0 0', '!troop_is_hero :l0',
               f'call_script oso_wounded {SH} :l0', 'assign :l2 reg0', f'call_script oso_healthy {SH} :l0', 'store_add :l3 reg0 :l2',
               'try_begin', '!ge :l1 0', 'assign :l1 :l3', 'end_try', 'val_min :l1 :l3', 'gt :l1 0',
               'store_sub :l4 :l3 :l1', 'val_sub :l2 :l1', f'party_remove_members {SH} :l0 :l3',
               'try_begin', 'gt :l4 0', f'party_add_members {SH} :l0 :l4', 'try_begin', 'gt :l2 0', f'party_wound_members {SH} :l0 :l2', 'end_try', 'end_try',
               f'call_script oso_log {LOG_KINDS["dismiss"]} :l0 :l1 0', 'assign :l9 :l1',
               'str_store_troop_name 1 :l0', 'assign reg1 :l1', f'display_message qstr_oso_gs_dismissed {NOTE_NEWS}', 'end_try', 'assign reg0 :l9']
    return dict(oso_garrison_wage=wage, oso_enforce_limit=enforce, oso_sort_garrison=sort, oso_dismiss=dismiss)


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
            'try_begin', f'eq :l0 {idx["command"]}', 'gt :l1 0', *op_allow(fac['command'], 'reg1', ':l1'),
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
             *names(':l0', 1), 'assign reg1 :l1', 'assign reg2 :l3', f'display_message qstr_oso_fc_started {NOTE_NEWS}', 'assign :l9 1',
             'end_try', 'assign reg0 :l9']
    cancel = ['assign :l9 0', 'try_begin', 'gt oso_build_fac 0',
              f'store_mul :l0 oso_build_paid {refund}', 'val_div :l0 100', f'store_sub :l1 {FUNDS_CAP} oso_funds', 'val_min :l0 :l1', 'val_max :l0 0', 'val_add oso_funds :l0', 'val_add oso_wk_in :l0',      # A98
              f'call_script oso_log {LOG_KINDS["build_cancel"]} oso_build_fac oso_build_lv :l0',
              'assign oso_build_fac 0', 'assign oso_build_lv 0', 'assign oso_build_paid 0', 'assign oso_build_done 0',
              'assign reg1 :l0', f'display_message qstr_oso_fc_canceled {NOTE_NEWS}', 'assign :l9 1', 'end_try', 'assign reg0 :l9']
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
              # 운영비가 0이면 낸 것으로 본다(최종 검수 OSO-C02): 아래 상태 전환 루프는 운영비와 상관없이 돈다
              'call_script oso_op_cost', 'assign :l1 reg0', 'assign :l6 1',
              'try_begin', 'gt :l1 0',
              'try_begin', 'ge oso_funds :l1', 'val_sub oso_funds :l1', 'val_add oso_wk_out :l1', f'call_script oso_log {LOG_KINDS["op_upkeep"]} 0 0 :l1',
              'assign reg1 :l1', 'display_message qstr_oso_op_paid 4474111',
              ELSE, 'assign :l6 0', f'call_script oso_log {LOG_KINDS["op_unpaid"]} 0 0 :l1', 'assign reg1 :l1', 'display_message qstr_oso_op_unpaid 16732240', 'end_try', 'end_try',
              # 못 냈으면 해산 중이 아닌 순찰대를 불러 운영비 대기로, 냈으면 부르던 순찰대를 보충 복귀로 되돌린다(A64)
              f'try_for_range :l2 0 {OP_MAX}', f'store_mul :l3 :l2 {OP_W}', f'val_add :l3 {OP_BASE}', f'troop_get_slot :l4 {OPS} :l3',
              f'val_add :l3 {F_STATE}', f'troop_get_slot :l5 {OPS} :l3',
              # P20(A92): 못 냈으면 재편성 대기(파티 없음)도 운영비 대기로
              'try_begin', 'eq :l6 0', 'eq :l4 0', f'eq :l5 {ST_WAIT}', f'troop_set_slot {OPS} :l3 {ST_UNPAID}', 'end_try',
              'gt :l4 0',
              'try_begin', 'eq :l6 0', f'!eq :l5 {ST_DISBAND}', f'troop_set_slot {OPS} :l3 {ST_RECALL}', 'call_script oso_op_set_ai :l2',
              ELSE, 'eq :l6 1', f'eq :l5 {ST_RECALL}', f'troop_set_slot {OPS} :l3 {ST_REFILL}', 'call_script oso_op_set_ai :l2', 'end_try',
              'end_try',
              # 운영비 대기: 기본 인원의 한 주 운영비를 낼 수 있으면 재편성 대기로(먼저 풀린 순찰대 몫은 뺀다)
              'try_begin', 'eq :l6 1', 'assign :l7 oso_funds', f'try_for_range :l2 0 {OP_MAX}', f'store_mul :l3 :l2 {OP_W}', f'val_add :l3 {OP_BASE + F_STATE}',
              f'troop_slot_eq {OPS} :l3 {ST_UNPAID}', 'call_script oso_op_rcost :l2', 'ge :l7 reg0', 'val_sub :l7 reg0',
              f'troop_set_slot {OPS} :l3 {ST_WAIT}', 'end_try', 'end_try',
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
            f'call_script oso_log {LOG_KINDS["sell"]} 0 :l1 :l2', *name(':l0'), 'assign reg1 :l1', 'assign reg2 :l2', f'display_message qstr_oso_stk_sold {NOTE_NEWS}',
            ELSE, 'assign :l1 0', 'assign :l2 0', f'display_message qstr_oso_stk_cap {NOTE_BAD}', 'end_try', 'end_try',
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
            *name(':l0'), 'try_begin', 'gt :l1 0', 'assign reg1 :l1', f'display_message qstr_oso_stk_moved {NOTE_NEWS}', 'end_try',
            'try_begin', 'gt :l2 0', 'assign reg1 :l2', f'display_message qstr_oso_stk_full {NOTE_BAD}',
            ELSE, 'eq :l11 1', 'eq :l1 0', f'display_message qstr_oso_stk_none {NOTE_BAD}', 'end_try', 'assign reg0 :l1', 'assign reg1 :l2']
    return dict(oso_stock_class=cls, oso_stock_price=price, oso_stock_count=count, oso_stock_sell=sell, oso_stock_put=put_)


def p8_scripts(cfg):
    """P8: 순찰대 목록, 귀환(원본 트리거에서 빼고 요새로), 해산(포로는 요새로, 병력 제거, A19), 귀환한 순찰대 도착 확인."""
    T_ = PATROL_TARGET_SLOT
    lst = ['assign :l0 0', *[f'troop_set_slot {STORE} {PATROL_LIST_SLOT + k} -1' for k in range(cfg['patrol_max'])],
           'try_for_parties :l1', f'!ge :l0 {cfg["patrol_max"]}', 'party_is_active :l1', 'party_get_template_id :l2 :l1', f'eq :l2 {PATROL_PT}',
           f'store_add :l3 :l0 {PATROL_LIST_SLOT}', f'troop_set_slot {STORE} :l3 :l1', 'val_add :l0 1', 'end_try', 'assign reg0 :l0']
    ret = ['store_script_param_1 :l0', 'try_begin', 'party_is_active :l0', f'party_slot_ge :l0 {T_} 1',
           f'party_set_slot :l0 {T_} 0', f'party_set_ai_behavior :l0 {AI_TRAVEL_TO_PARTY}', f'party_set_ai_object :l0 {SH}',
           'party_get_num_companions :l1 :l0', f'call_script oso_log {LOG_KINDS["patrol_return"]} 0 :l1 0',
           'str_store_party_name 1 :l0', f'display_message qstr_oso_pt_returned {NOTE_NEWS}', 'end_try']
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


def alive(q, t):
    """우리 순찰대인지: 사라진 파티 번호를 다른 부대가 다시 쓸 수 있어 틀까지 본다."""
    return [f'party_is_active {q}', f'party_get_template_id {t} {q}', f'eq {t} {OP_PT}']


def p11_scripts(cfg):
    """P11 기사단 순찰대: 병력 이동(건강만/전부), 허용 수, 기본 설정, 편성(주둔군에서, A50·A54), 행동 지정, 목표 찾기(임무 1~3),
    도착 처리(포로 인계·보충 A57 / 해산), 1시간 판단(전멸·자동 복귀 A56·목표, P14), 주간 운영비(A51)."""
    cm, op = cfg['facilities']['command'], cfg['order_patrol']
    base = lambda k, dst: [f'store_mul {dst} {k} {OP_W}', f'val_add {dst} {OP_BASE}']  # noqa: E731
    get = lambda b, f_, dst: [f'store_add {dst} {b} {f_}', f'troop_get_slot {dst} {OPS} {dst}']  # noqa: E731
    put = lambda b, f_, val, tmp: [f'store_add {tmp} {b} {f_}', f'troop_set_slot {OPS} {tmp} {val}']  # noqa: E731
    rs = lambda k, dst: [f'store_mul {dst} {k} {RS_W}', f'val_add {dst} {RS_BASE}']  # noqa: E731
    # 기본 인원 i번째 (병종, 인원)
    ent = lambda rb, i, t, c, tmp: [f'store_mul {tmp} {i} 2', f'val_add {tmp} {rb}', f'val_add {tmp} 1', f'troop_get_slot {t} {OPS} {tmp}',  # noqa: E731
                                    f'val_add {tmp} 1', f'troop_get_slot {c} {OPS} {tmp}']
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
    allowed = ['assign reg0 0', 'try_begin', 'eq oso_suspended 0', *op_allow(cm, 'reg0', 'oso_lv_command'), 'end_try']
    # <번호>: 처음이면(반경 0) 기본값. 기준 거점 = 요새에서 가장 가까운 도시·성·마을. P11 세이브의 파티는 지금 병력을 기본 인원으로(A65)
    dflt = ['store_script_param_1 :l0', *base(':l0', ':l1'), *get(':l1', F_RADIUS, ':l2'),
            'try_begin', 'eq :l2 0',
            *put(':l1', F_RET, op['return_pct'], ':l3'),
            *put(':l1', F_RADIUS, op['radius'], ':l3'), *put(':l1', F_MISSION, 0, ':l3'), *put(':l1', F_FAC, 0, ':l3'),
            'assign :l4 -1', 'assign :l5 1000000', f'try_for_range :l6 {c0} {c1}', f'store_distance_to_party_from_party :l7 :l6 {SH}',
            '!ge :l7 :l5', 'assign :l5 :l7', 'assign :l4 :l6', 'end_try', *put(':l1', F_ANCHOR, ':l4', ':l3'),
            'end_try',
            *rs(':l0', ':l8'), 'try_begin', f'troop_slot_eq {OPS} :l8 0', *get(':l1', F_PARTY, ':l9'),
            'try_begin', 'gt :l9 0', *alive(':l9', ':l10'), 'call_script oso_op_save :l0 :l9',
            ELSE, *put(':l1', F_SIZE, 0, ':l3'), 'end_try', 'end_try']
    # <번호> <병종> → reg0 기본 인원
    basec = ['store_script_param :l0 1', 'store_script_param :l1 2', 'assign :l9 0', *rs(':l0', ':l2'), f'troop_get_slot :l3 {OPS} :l2',
             'try_for_range :l4 0 :l3', *ent(':l2', ':l4', ':l5', ':l6', ':l7'), 'eq :l5 :l1', 'assign :l9 :l6', 'end_try', 'assign reg0 :l9']
    # <번호> <파티>: 파티의 병종별 인원을 기본 인원으로 저장(20개 병종, 500명까지) → reg0 저장한 합계, reg1 1 = 넘은 몫을 뺌
    save = ['store_script_param :l0 1', 'store_script_param :l1 2', *rs(':l0', ':l2'), 'assign :l3 0', 'assign :l4 0', 'assign :l11 0',
            'party_get_num_companion_stacks :l5 :l1', 'try_for_range :l6 0 :l5', 'party_stack_get_troop_id :l7 :l1 :l6', '!troop_is_hero :l7',
            'party_stack_get_size :l8 :l1 :l6', f'store_sub :l9 {RS_TOTAL} :l4',
            'try_begin', f'ge :l3 {RS_MAX}', 'assign :l9 0', 'end_try',
            'try_begin', 'gt :l8 :l9', 'assign :l8 :l9', 'assign :l11 1', 'end_try',
            'gt :l8 0', 'store_mul :l10 :l3 2', 'val_add :l10 :l2', 'val_add :l10 1', f'troop_set_slot {OPS} :l10 :l7',
            'val_add :l10 1', f'troop_set_slot {OPS} :l10 :l8', 'val_add :l3 1', 'val_add :l4 :l8', 'end_try',
            f'troop_set_slot {OPS} :l2 :l3', *base(':l0', ':l12'), *put(':l12', F_SIZE, ':l4', ':l13'), *put(':l12', F_PRESET, 0, ':l13'), 'assign reg0 :l4', 'assign reg1 :l11']      # OSO_23: 손으로 고르면 프리셋 표시를 지움
    # <번호> → reg0 지금 주둔군으로 채울 수 있는 인원, reg1 출동에 필요한 인원(기본 인원 x 복귀 기준 %, 1 이상)
    avail = ['store_script_param_1 :l0', *rs(':l0', ':l1'), f'troop_get_slot :l2 {OPS} :l1', 'assign :l3 0',
             'try_for_range :l4 0 :l2', *ent(':l1', ':l4', ':l5', ':l6', ':l7'), f'call_script oso_healthy {SH} :l5', 'val_min :l6 reg0', 'val_add :l3 :l6', 'end_try',
             *base(':l0', ':l8'), *get(':l8', F_SIZE, ':l9'), *get(':l8', F_RET, ':l10'), 'val_mul :l9 :l10', 'val_div :l9 100', 'val_max :l9 1',
             'call_script oso_ps_opcan :l0 0', 'val_add :l3 reg0',      # OSO_23: 프리셋 순찰대는 모집할 수 있는 인원도 센다
             'assign reg0 :l3', 'assign reg1 :l9']
    # <번호> <파티>: 병종마다 기본 인원까지 주둔군 건강 병력으로 채움(다른 병종으로 대신하지 않음). 같은 병종 포로를 세지 않게 스택으로 센다
    pick = ['store_script_param :l0 1', 'store_script_param :l1 2', *rs(':l0', ':l2'), f'troop_get_slot :l3 {OPS} :l2', 'assign :l11 0',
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
            *rs(':l0', ':l12'), f'troop_get_slot :l13 {OPS} :l12',
            'try_for_range :l4 0 :l13', *ent(':l12', ':l4', ':l6', ':l14', ':l15'),
            'call_script oso_wounded :l2 :l6', 'assign :l8 reg0', f'call_script oso_healthy {SH} :l6', 'assign :l16 reg0',
            'assign :l9 :l8', 'val_min :l9 :l16', 'gt :l9 0',
            'call_script oso_healthy :l2 :l6', 'store_add :l7 reg0 :l8', f'call_script oso_wounded {SH} :l6', 'assign :l17 reg0', 'val_add :l16 :l17',
            'val_sub :l8 :l9', 'val_add :l17 :l9', *redo(':l2', ':l6', ':l7', ':l7', ':l8'), *redo(SH, ':l6', ':l16', ':l16', ':l17'), 'end_try',
            'call_script oso_op_pick :l0 :l2', 'call_script oso_ps_opfill :l0 :l2',
            'try_begin', 'party_get_num_companions :l18 :l2', 'eq :l18 0', f'call_script oso_xfer_all :l2 {SH}', 'remove_party :l2',
            *put(':l1', F_PARTY, 0, ':l3'), *put(':l1', F_STATE, ST_WAIT, ':l3'), 'end_try', 'end_try']
    # <번호>: 완전 해체 — 기본 인원·상태를 지움
    clear = ['store_script_param_1 :l0', *base(':l0', ':l1'), *rs(':l0', ':l2'), f'troop_set_slot {OPS} :l2 0',
             *[x for f_ in (F_SIZE, F_PARTY, F_STATE, F_TARGET, F_REST, F_FORMED, F_STREAK, F_SAFE, F_XEND, F_PRESET) for x in put(':l1', f_, 0, ':l3')],
             f'call_script oso_log {LOG_KINDS["op_disband"]} 0 0 0', 'store_add reg1 :l0 1', 'display_message qstr_oso_op_disbanded 4474111']
    # <번호> → reg0 기본 인원의 한 주 운영비
    rcost = ['store_script_param_1 :l0', *rs(':l0', ':l1'), f'troop_get_slot :l2 {OPS} :l1', 'assign :l3 0',
             'try_for_range :l4 0 :l2', *ent(':l1', ':l4', ':l5', ':l6', ':l7'), 'call_script oso_troop_wage :l5', 'val_mul reg0 :l6', 'val_add :l3 reg0', 'end_try',
             f'val_mul :l3 {op["upkeep_pct"]}', 'val_div :l3 100', 'assign reg0 :l3']
    # 요새 메뉴 머리: 인원 선택 열기(사본만). 파티가 없는 순찰대는 주둔군이 기본 인원까지 품고 있으므로 왼쪽에서 그만큼 뺀다
    opn = [f'troop_get_slot :l0 {STORE} {RS_REQ}', 'try_begin', 'is_between :l0 1 %d' % (OP_MAX + 1), f'troop_set_slot {STORE} {RS_REQ} 0',
           f'troop_set_slot {STORE} {RS_OPEN} :l0', 'val_sub :l0 1', *base(':l0', ':l1'), *get(':l1', F_PARTY, ':l2'), *rs(':l0', ':l3'),
           f'party_clear {RS_RIGHT}', f'party_clear {RS_LEFT}', f'troop_get_slot :l4 {OPS} :l3',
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
           'try_begin', f'party_get_num_companions :l2 {RS_RIGHT}', 'eq :l2 0', f'display_message qstr_oso_op_zero {NOTE_BAD}',
           ELSE, f'call_script oso_op_save :l0 {RS_RIGHT}', 'assign :l3 reg0', 'assign :l4 reg1',
           f'call_script oso_log {LOG_KINDS["op_roster"]} 0 :l3 0', 'store_add reg1 :l0 1', 'assign reg2 :l3', f'display_message qstr_oso_op_saved {NOTE_NEWS}',
           'try_begin', 'eq :l4 1', f'display_message qstr_oso_op_cut {NOTE_BAD}', 'end_try',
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
            'call_script oso_op_pick :l0 :l3', 'assign :l5 reg0', 'call_script oso_ps_opfill :l0 :l3', 'val_add :l5 reg0',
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
            # 최종 검수 OSO-C01: 자동 출동(oso_op_form)과 같은 순서로 주둔군 몫 다음에 프리셋 모집 몫. oso_op_avail이 모집 몫까지 세므로 여기서도 채워야 한다
            ELSE, f'!eq :l3 {ST_RECALL}', 'eq :l19 1', 'call_script oso_op_avail :l0', 'ge reg0 reg1', 'call_script oso_op_pick :l0 :l2', 'assign :l4 reg0',
            'call_script oso_ps_opfill :l0 :l2', 'val_add :l4 reg0',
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
            ELSE, f'display_message qstr_oso_op_xnone {NOTE_BAD}', 'end_try', 'assign reg0 :l15']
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
    rpower = ['store_script_param_1 :l0', *rs(':l0', ':l1'), f'troop_get_slot :l2 {OPS} :l1', 'assign :l3 0',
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
    lines = {k: line_edges(info, parents, sk, ss, T, T[k]) for k, (sk, ss) in src.items()}
    return conv, upc, src, lines, info


def troop_parents(info):
    parents = {}
    for i, d in info.items():
        for u in d['up']:
            if u:
                parents.setdefault(u, []).append(i)
    return parents


def line_edges(info, parents, sk, ss, T, who):
    """변환 원본 두 병종(sk, ss)에서 거슬러 올라간 원본 계열(같은 세력·영웅 아님, 깊이 10)의 승급 단계. 아래 병종 레벨이 높은 것부터."""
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
        raise PortError(f'{who} 원본 계열에 PCTF 비용 범위 병종: {bad}')
    if len(edges) > LINE_MAX:
        raise PortError(f'{who} 원본 계열 단계 {len(edges)}개 > 화면 {LINE_MAX}줄')
    return edges
