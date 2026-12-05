"""OMCS 자율 작전(P29): 적 표, 목표 고르기, 자동 후퇴·귀환, 분산 처리. docs/omcs/OMCS_09_AI.md."""
import oso_patch as O
import omcs_core as C
import omcs_cmd as M
import omcs_army as A
import omcs_order as D
import omcs_banner as BN

ELSE, S1, S2, S3, SH, C0 = C.ELSE, C.S1, C.S2, C.S3, C.SH, C.C0
fget, fset = C.fget, C.fset
# 군대 칸. 성향 0 끔, 1 공격, 2 균형, 3 방어. 자동 후퇴는 0 사용, 1 미사용(이미 있는 군대의 기본이 사용)
A_OBJ, A_STANCE, A_PRIO, A_LOSS, A_NORET, A_GOAL, A_GKEY, A_GTIME, A_SKIP, A_SKIPT = 14, 20, 21, 22, 23, 28, 29, 30, 31, 32
G_NONE, G_FIGHT, G_HOME, G_FLEE = 0, 1, 2, 3
STANCES = ['끔', '공격적', '균형형', '방어적']
PRIOS = ['왕국 방어', '적군 공격', '영지 방어', '아군 지원', '요새 보호']
LOSSES = ['낮음', '보통', '높음']
LOSS_PCT, MIN_PCT = [20, 40, 60], [80, 60, 40]       # 출발 병력에서 잃어도 되는 %, 출전에 필요한 목표 병력의 %
# 성향별 배율(왕국 방어, 적군 공격, 영지 방어, 아군 지원, 요새 보호)과 적군 공격의 거리
MULT = {1: (60, 200, 60, 100, 80), 2: (100, 100, 100, 100, 100), 3: (200, 40, 200, 150, 200)}
REACH_ATTACK = {1: 40, 2: 25, 3: 15}
REACH = [100, 0, 100, 40, 100]
PER_HOUR, CHASE, SKIP = 15, 48, 24                   # 한 시간에 판단하는 군대, 같은 적을 쫓는 시간, 놓친 적을 잊는 시간
THREAT, NEAR_SH, NEAR_C, NEAR_ALLY, GROUP = 8, 10, 6, 4, 3
T_N, T_P, T_W, T_G, T_C, T_MAX, SCAN = 1199, 1200, 1400, 1600, 1800, 120, 40
SAFE = ['pt_village_farmers', 'pt_kingdom_caravan_party', *BN.KINDS]     # 자율 작전이 건드리지 않는 부대(우리 부대는 세력이 어긋나 있어도)
VARS = ['omcs_ai_cur', 'omcs_c_ai_leash']     # 뒤에 더한 설정값은 배치 끝에
PARAMS = [('ai_new', 2, 0, 3, '새 군대의 성향 (0 끔, 1 공격, 2 균형, 3 방어)'), ('ai_r1', 130, 10, 500, '상대할 적 전투력: 공격적 (%)'), ('ai_r2', 100, 10, 500, '상대할 적 전투력: 균형형 (%)'), ('ai_r3', 80, 10, 500, '상대할 적 전투력: 방어적 (%)'),
          ('ai_d0', 110, 50, 1000, '자동 후퇴 적 전투력: 손실 낮음 (%)'), ('ai_d1', 150, 50, 1000, '자동 후퇴 적 전투력: 손실 보통 (%)'), ('ai_d2', 200, 50, 1000, '자동 후퇴 적 전투력: 손실 높음 (%)'),
          ('ai_leash', 80, 20, 300, '적군 공격, 아군 지원: 요새에서의 한계 거리')]


def params():
    return [(*p, len(C.RANKS)) for p in PARAMS]


def scripts(tactics):
    B = {}; tc = C.CENTERS; at, put, disp, army_of, cmd_of = A.at, A.put, A.disp, A.army_of, A.cmd_of
    # <지휘관> <파티> → reg0 전투력(건강 인원 x 레벨, 전술 1마다 +3%)
    B['omcs_ai_power'] = ['store_script_param :l0 1', 'store_script_param :l1 2', 'call_script oso_op_power :l1', 'assign :l2 reg0', f'store_add :l3 {C0} :l0', f'store_skill_level :l4 {tactics} :l3', 'val_mul :l4 3', 'val_add :l4 100', 'val_mul :l2 :l4', 'val_div :l2 100', 'assign reg0 :l2']
    # 적 표: 자율 작전 군대나 명령을 받은 군대에서 거리 40(요새·거점 방어는 100) 안의 적 부대. 세력은 지금 국가 상태의 것
    B['omcs_ai_scan'] = [
        'call_script omcs_mode', 'assign :l0 reg1', 'assign :l1 0', f'troop_set_slot {S3} {T_N} 0',
        # 스스로 움직이거나 명령을 받은 군대가 없으면 살피지 않는다
        'assign :l30 omcs_co_scan', f'try_for_range :l31 0 {C.N_CMD}', *army_of(':l31', ':l32'), *fget(':l33', S2, ':l32', C.A_PARTY), 'gt :l33 0', *fget(':l34', S2, ':l32', A_STANCE), *fget(':l35', S2, ':l32', C.A_CMD), 'val_add :l34 :l35', 'val_add :l30 :l34', 'end_try',
        'try_begin', 'gt :l30 0',
        'try_for_parties :l2', f'!ge :l1 {T_MAX}', 'gt :l2 p_parties_end', 'party_is_active :l2', 'store_faction_of_party :l3 :l2', '!eq :l3 :l0', 'store_relation :l4 :l0 :l3', '!ge :l4 0',
        'party_get_attached_to :l5 :l2', '!ge :l5 0', 'party_get_num_companion_stacks :l6 :l2', 'gt :l6 0', 'party_get_template_id :l7 :l2', *[f'!eq :l7 {k}' for k in SAFE],
        # 갈래: 4 요새, 2 플레이어 영지, 0 왕국 거점, 3 아군, 1 그 밖
        'assign :l8 1', 'assign :l20 0', f'store_distance_to_party_from_party :l9 :l2 {SH}', 'try_begin', f'!gt :l9 {NEAR_SH}', 'assign :l8 4', 'assign :l20 1', 'end_try',
        f'try_for_range :l10 {tc[0]} {tc[1]}', 'assign :l11 0', 'try_begin', 'eq :l20 0', 'assign :l11 1', 'end_try', 'eq :l11 1', 'store_faction_of_party :l12 :l10', 'eq :l12 :l0', 'store_distance_to_party_from_party :l13 :l2 :l10', f'!gt :l13 {NEAR_C}',
        'try_begin', f'party_slot_eq :l10 {O.LORD_SLOT} trp_player', 'assign :l8 2', 'assign :l20 1', ELSE, 'assign :l8 0', 'end_try', 'end_try',
        'assign :l21 0', 'try_begin', '!eq :l8 1', 'assign :l21 1', 'end_try',
        f'try_for_range :l14 0 {C.N_CMD}', 'eq :l21 0', *army_of(':l14', ':l15'), *fget(':l16', S2, ':l15', C.A_PARTY), 'gt :l16 0', 'party_is_active :l16', 'store_distance_to_party_from_party :l17 :l2 :l16', f'!gt :l17 {SCAN}', 'assign :l21 1', 'end_try',
        'eq :l21 1', 'call_script oso_op_power :l2', 'assign :l18 reg0', 'gt :l18 0', *put(T_P, ':l1', ':l2'), *put(T_W, ':l1', ':l18'), *put(T_G, ':l1', ':l18'), *put(T_C, ':l1', ':l8'), 'val_add :l1 1', 'end_try',
        f'troop_set_slot {S3} {T_N} :l1',
        # 무리 전투력: 거리 3 안에서 서로 적대하지 않는 적을 합친다
        'try_for_range :l2 0 :l1', *at(':l3', T_P, ':l2'), 'store_faction_of_party :l4 :l3', 'try_for_range :l5 0 :l1', '!eq :l5 :l2', *at(':l6', T_P, ':l5'), 'store_distance_to_party_from_party :l7 :l3 :l6', f'!gt :l7 {GROUP}',
        'store_faction_of_party :l8 :l6', 'store_relation :l9 :l4 :l8', 'try_begin', 'eq :l4 :l8', 'assign :l9 1', 'end_try', 'ge :l9 0', *at(':l10', T_W, ':l5'), *at(':l11', T_G, ':l2'), 'val_add :l11 :l10', *put(T_G, ':l2', ':l11'), 'end_try', 'end_try',
        # 아군(플레이어, 영주 부대, 우리 군대) 가까이의 적은 아군 지원
        'try_for_parties :l2', 'party_is_active :l2', 'assign :l3 0', 'try_begin', 'eq :l2 p_main_party', 'assign :l3 1', ELSE, 'gt :l2 p_parties_end', 'store_faction_of_party :l4 :l2', 'eq :l4 :l0', 'try_begin', f'party_slot_eq :l2 0 {D.LORD_PARTY}', 'assign :l3 1', ELSE, 'party_get_template_id :l5 :l2', f'eq :l5 {C.PT}', 'assign :l3 1', 'end_try', 'end_try',
        'eq :l3 1', 'party_get_attached_to :l6 :l2', '!ge :l6 0', 'try_for_range :l7 0 :l1', *at(':l8', T_C, ':l7'), 'eq :l8 1', *at(':l9', T_P, ':l7'), 'store_distance_to_party_from_party :l10 :l9 :l2', f'!gt :l10 {NEAR_ALLY}', *put(T_C, ':l7', '3'), 'end_try', 'end_try', 'end_try']
    # <지휘관> <파티> <전투력> → reg0 1 = 가까이에 감당 못 할 적, reg1 1 = 손실이 허용을 넘음. 자동 후퇴를 끄면 둘 다 0
    B['omcs_ai_danger'] = [
        'store_script_param :l0 1', 'store_script_param :l1 2', 'store_script_param :l2 3', 'assign :l3 0', 'assign :l4 0', *army_of(':l0', ':l5'), *fget(':l6', S2, ':l5', A_NORET), *fget(':l7', S2, ':l5', A_LOSS),
        'try_begin', 'eq :l6 0', 'assign :l8 0', 'assign :l9 0', *disp(':l7', 3, lambda k: [f'assign :l8 omcs_c_ai_d{k}', f'assign :l9 {100 - LOSS_PCT[k]}']), 'val_mul :l8 :l2',
        'party_get_attached_to :l10 :l1', *fget(':l18', S2, ':l5', A_GOAL), 'assign :l19 1', 'try_begin', 'ge :l10 0', f'!eq :l18 {G_FLEE}', 'assign :l19 0', 'end_try', 'try_begin', 'eq :l19 1', f'troop_get_slot :l11 {S3} {T_N}', 'try_for_range :l12 0 :l11', 'eq :l3 0', *at(':l13', T_P, ':l12'), 'party_is_active :l13', 'store_distance_to_party_from_party :l14 :l13 :l1', f'!gt :l14 {THREAT}', *at(':l15', T_G, ':l12'), 'val_mul :l15 100', 'gt :l15 :l8', 'assign :l3 1', 'end_try', 'end_try',
        *fget(':l16', S2, ':l5', A.A_LEFT), 'val_mul :l16 :l9', 'party_get_num_companions :l17 :l1', 'val_sub :l17 1', 'val_mul :l17 100', 'try_begin', '!ge :l17 :l16', 'assign :l4 1', 'end_try', 'end_try', 'assign reg0 :l3', 'assign reg1 :l4']
    # 목표 고르기 <지휘관> <파티> <전투력> → reg0 표의 줄(-1 없음)
    B['omcs_ai_pick'] = [
        'store_script_param :l0 1', 'store_script_param :l1 2', 'store_script_param :l2 3', 'assign :l3 -1', 'assign :l4 0', *army_of(':l0', ':l5'), *fget(':l6', S2, ':l5', A_STANCE), *fget(':l7', S2, ':l5', A_PRIO), *fget(':l8', S2, ':l5', A_OBJ), *fget(':l9', S2, ':l5', A_SKIP), *fget(':l10', S2, ':l5', A_SKIPT), *fget(':l11', S2, ':l5', A_GOAL), 'store_current_hours :l12',
        'assign :l13 0', *[x for s in (1, 2, 3) for x in ('try_begin', f'eq :l6 {s}', f'assign :l13 omcs_c_ai_r{s}', 'end_try')], 'val_mul :l13 :l2',
        f'troop_get_slot :l14 {S3} {T_N}', 'try_for_range :l15 0 :l14', *at(':l16', T_P, ':l15'), 'party_is_active :l16', 'party_get_attached_to :l17 :l16', '!ge :l17 0', *at(':l18', T_G, ':l15'), 'store_mul :l19 :l18 100', '!gt :l19 :l13',
        'assign :l20 0', 'try_begin', 'eq :l16 :l9', '!ge :l12 :l10', 'assign :l20 1', 'end_try', 'eq :l20 0',
        *at(':l21', T_C, ':l15'), 'store_distance_to_party_from_party :l22 :l1 :l16', 'assign :l23 0', 'assign :l24 0',
        *[x for s in (1, 2, 3) for x in ('try_begin', f'eq :l6 {s}', *disp(':l21', 5, lambda c, s=s: [f'assign :l23 {REACH_ATTACK[s] if c == 1 else REACH[c]}', f'assign :l24 {MULT[s][c]}']), 'end_try')], '!gt :l22 :l23',
        # 지킬 곳이 아닌 적(적군 공격·아군 지원)은 요새에서 한계 거리 안에서만
        'assign :l34 0', 'try_begin', 'eq :l21 1', 'assign :l34 1', ELSE, 'eq :l21 3', 'assign :l34 1', 'end_try', f'store_distance_to_party_from_party :l35 :l16 {SH}', 'assign :l36 0', 'try_begin', 'eq :l34 1', 'gt :l35 omcs_c_ai_leash', 'assign :l36 1', 'end_try', 'eq :l36 0',
        'try_begin', 'eq :l21 :l7', 'val_mul :l24 2', 'end_try',
        # 전투력 비(3배까지) x 가중치 ÷ 거리. 지금 쫓는 적은 1.5배(자주 바꾸지 않게)
        'store_mul :l25 :l2 100', 'val_div :l25 :l18', 'val_min :l25 300', 'val_mul :l25 :l24', 'store_add :l26 :l22 5', 'val_div :l25 :l26', 'val_mul :l25 10', 'try_begin', f'eq :l11 {G_FIGHT}', 'eq :l16 :l8', 'val_mul :l25 3', 'val_div :l25 2', 'end_try',
        # 다른 군대가 이미 충분히 가 있으면 절반
        'assign :l27 0', f'try_for_range :l28 0 {C.N_CMD}', '!eq :l28 :l0', *army_of(':l28', ':l29'), *fget(':l30', S2, ':l29', A_GOAL), f'eq :l30 {G_FIGHT}', *fget(':l31', S2, ':l29', A_OBJ), 'eq :l31 :l16', *fget(':l32', S2, ':l29', C.A_PARTY), 'gt :l32 0', 'party_is_active :l32', 'call_script oso_op_power :l32', 'val_add :l27 reg0', 'end_try',
        'store_mul :l33 :l18 13', 'val_div :l33 10', 'try_begin', 'ge :l27 :l33', 'val_div :l25 2', 'end_try', 'val_max :l25 1',
        'gt :l25 :l4', 'assign :l4 :l25', 'assign :l3 :l15', 'end_try', 'assign reg0 :l3']
    goal = lambda g, o='0', k='0', t='0': [x for f, v in ((A_GOAL, g), (A_OBJ, o), (A_GKEY, k), (A_GTIME, t)) for x in fset(S2, ':l2', f, v)]  # noqa: E731
    st = lambda v: fset(S2, ':l2', C.A_STATE, v)  # noqa: E731
    say = lambda q, col=A.MG: [f'store_add :l40 {C0} :l0', 'str_store_troop_name 1 :l40', f'display_message qstr_omcs_{q} {col}']  # noqa: E731
    # 물러나기 <지휘관> <파티>
    B['omcs_ai_flee'] = ['store_script_param :l0 1', 'store_script_param :l1 2', *army_of(':l0', ':l2'), *fget(':l3', S2, ':l2', A_GOAL), 'try_begin', f'!eq :l3 {G_FLEE}', *say('ai_flee', A.RD), 'end_try', *goal(str(G_FLEE)), *st('10'), 'call_script omcs_refuge :l1', 'assign :l4 reg0', 'store_distance_to_party_from_party :l5 :l1 :l4', 'party_get_attached_to :l6 :l1',
                         'assign :l7 0', 'try_begin', 'eq :l6 :l4', 'assign :l7 1', ELSE, f'!ge :l5 {O.OP_ARRIVE}', 'assign :l7 1', 'end_try',
                         'try_begin', 'eq :l7 1', 'call_script omcs_enter :l1 :l4', ELSE, 'call_script omcs_release :l1', 'party_set_ai_behavior :l1 1', 'party_set_ai_object :l1 :l4', 'party_set_ai_initiative :l1 0', 'end_try']
    # 한 군대의 판단 <지휘관> <파티>. 명령이 없고 유지비 부족·동결·전투가 아닐 때만 부른다
    B['omcs_ai_step'] = [
        'store_script_param :l0 1', 'store_script_param :l1 2', *army_of(':l0', ':l2'), 'call_script omcs_ai_power :l0 :l1', 'assign :l3 reg0', 'call_script omcs_gr_bonus :l0', 'val_mul :l3 reg0', 'val_div :l3 100', 'call_script omcs_ai_danger :l0 :l1 :l3', 'assign :l4 reg0', 'assign :l5 reg1', 'call_script omcs_at_home :l1', 'assign :l6 reg0', *fget(':l7', S2, ':l2', A_GOAL), *fget(':l8', S2, ':l2', A_OBJ),
        'party_get_num_companions :l9 :l1', 'val_sub :l9 1', 'assign :l10 0', 'party_get_num_companion_stacks :l11 :l1', 'try_for_range :l12 0 :l11', 'party_stack_get_num_wounded :l13 :l1 :l12', 'val_add :l10 :l13', 'end_try', 'val_sub :l9 :l10', 'val_mul :l9 100',
        *fget(':l14', S2, ':l2', A.A_TARGET_N), *fget(':l15', S2, ':l2', A_LOSS), 'assign :l16 100', *disp(':l15', 3, lambda k: [f'assign :l16 {MIN_PCT[k]}']), 'val_mul :l14 :l16', 'store_current_hours :l17',
        # 너무 오래 쫓은 적은 잠시 잊는다. 목표가 다른 부대로 바뀌었거나 사라졌으면 버린다
        'try_begin', f'eq :l7 {G_FIGHT}', *fget(':l18', S2, ':l2', A_GTIME), f'val_add :l18 {CHASE}', 'assign :l19 0',
        'try_begin', 'ge :l17 :l18', *fset(S2, ':l2', A_SKIP, ':l8'), f'store_add :l20 :l17 {SKIP}', *fset(S2, ':l2', A_SKIPT, ':l20'), 'assign :l19 1', ELSE, 'party_is_active :l8', 'call_script omcs_party_key :l8', 'assign :l21 reg0', *fget(':l22', S2, ':l2', A_GKEY), 'eq :l21 :l22', ELSE, 'assign :l19 1', 'end_try',
        'eq :l19 1', *goal('0'), *st('0'), 'assign :l7 0', 'end_try',
        'assign :l23 0', 'try_begin', 'eq :l4 1', 'assign :l23 3', ELSE, 'eq :l5 1', 'eq :l6 0', 'assign :l23 2', ELSE, '!ge :l9 :l14', 'assign :l23 2', ELSE, f'eq :l7 {G_HOME}', 'eq :l6 0', '!ge :l9 :l14', 'assign :l23 2', 'end_try', 'assign :l24 -1',
        'try_begin', 'eq :l23 0', 'call_script omcs_ai_pick :l0 :l1 :l3', 'assign :l24 reg0', 'try_begin', '!ge :l24 0', 'assign :l23 2', 'call_script omcs_sg_auto :l0 :l1 :l3', 'eq reg0 1', 'assign :l23 9', 'end_try', 'end_try',
        'try_begin', 'eq :l23 9', ELSE, 'eq :l23 3', 'call_script omcs_ai_flee :l0 :l1',
        ELSE, 'eq :l23 2', 'try_begin', 'eq :l6 1', *goal('0'), *st('0'), ELSE, *goal(str(G_HOME)), *st(str(A.ST_RETURN)), 'end_try', 'call_script omcs_go_home :l1',
        ELSE, *at(':l25', T_P, ':l24'), *at(':l26', T_C, ':l24'), 'assign :l27 5', 'try_begin', 'eq :l26 0', 'assign :l27 4', ELSE, 'eq :l26 2', 'assign :l27 4', ELSE, 'eq :l26 4', 'assign :l27 4', 'end_try',
        'assign :l28 0', 'try_begin', f'eq :l7 {G_FIGHT}', 'eq :l8 :l25', 'assign :l28 1', 'end_try',
        'try_begin', 'eq :l28 0', 'call_script omcs_party_key :l25', 'assign :l29 reg0', *goal(str(G_FIGHT), ':l25', ':l29', ':l17'), 'end_try', *st(':l27'), 'call_script omcs_release :l1', 'party_set_ai_behavior :l1 4', 'party_set_ai_object :l1 :l25', 'party_set_ai_initiative :l1 10', 'end_try']
    # 직접 명령 중의 긴급 후퇴(B19): 감당 못 할 적이 가깝고 손실도 허용을 넘었을 때만. 명령은 남고 위험이 지나면 이어 간다 → reg0 1 후퇴 중
    B['omcs_ai_guard'] = ['store_script_param :l0 1', 'store_script_param :l1 2', 'assign :l3 0', *army_of(':l0', ':l2'), *fget(':l4', S2, ':l2', C.A_CMD),
                          'try_begin', f'is_between :l4 {C.CMD_MOVE} {C.CMD_REGROUP + 1}', 'call_script omcs_ai_power :l0 :l1', 'assign :l5 reg0', 'call_script omcs_ai_danger :l0 :l1 :l5', 'assign :l8 reg0', 'assign :l9 reg1', *fget(':l10', S2, ':l2', 33),
                          # 자율로 나선 공성은 하나만 넘어도 그만둔다
                          'try_begin', 'eq :l10 1', 'try_begin', 'eq :l8 1', 'call_script omcs_order_stop :l0', 'call_script omcs_ai_flee :l0 :l1', 'assign :l3 1', ELSE, 'eq :l9 1', 'call_script omcs_order_stop :l0', 'assign :l3 1', 'end_try',
                          ELSE, 'eq :l8 1', 'eq :l9 1', 'call_script omcs_ai_flee :l0 :l1', 'assign :l3 1', 'end_try', 'end_try',
                          'try_begin', 'eq :l3 0', *fget(':l6', S2, ':l2', A_GOAL), 'gt :l6 0', *goal('0'), 'assign :l7 0', *[x for c, s in D.STATE_OF.items() for x in ('try_begin', f'eq :l4 {c}', f'assign :l7 {s}', 'end_try')], *st(':l7'), 'end_try', 'assign reg0 :l3']
    # 1시간마다: 성향이 켜져 있고 명령이 없는 군대를 최대 15개씩 돌아가며(B18)
    B['omcs_ai_tick'] = [
        'try_begin', 'eq omcs_frozen 0', 'assign :l0 0', f'val_clamp omcs_ai_cur 0 {C.N_CMD}', 'assign :l10 omcs_ai_cur', f'try_for_range :l1 0 {C.N_CMD}', f'!ge :l0 {PER_HOUR}', 'store_add :l2 :l10 :l1', f'val_mod :l2 {C.N_CMD}', *army_of(':l2', ':l3'), *fget(':l4', S2, ':l3', A_STANCE), 'gt :l4 0', *fget(':l5', S2, ':l3', C.A_CMD), 'eq :l5 0', *fget(':l6', S2, ':l3', C.A_FLAG), 'eq :l6 0',
        'call_script omcs_army_ok :l2', 'eq reg0 1', 'assign :l7 reg1', *cmd_of(':l2', ':l8'), *fget(':l9', S1, ':l8', C.C_LORD), '!eq :l9 1', 'party_get_battle_opponent :l11 :l7', '!gt :l11 0',
        'val_add :l0 1', f'store_add omcs_ai_cur :l2 1', f'val_mod omcs_ai_cur {C.N_CMD}', 'call_script omcs_ai_step :l2 :l7', 'end_try', 'end_try']
    # 성향을 끄면 하던 일을 멈춘다 <지휘관>
    B['omcs_ai_off'] = ['store_script_param_1 :l0', *army_of(':l0', ':l1'), *fset(S2, ':l1', A_STANCE, '0'), *fget(':l2', S2, ':l1', A_GOAL), *fget(':l3', S2, ':l1', C.A_CMD), 'try_begin', 'gt :l2 0', 'eq :l3 0', 'call_script omcs_order_stop :l0', ELSE, *fget(':l4', S2, ':l1', 33), 'eq :l4 1', 'call_script omcs_order_stop :l0', 'end_try']
    return B


NAMES = ['omcs_ai_power', 'omcs_ai_scan', 'omcs_ai_danger', 'omcs_ai_pick', 'omcs_ai_flee', 'omcs_ai_step', 'omcs_ai_guard', 'omcs_ai_tick', 'omcs_ai_off']
TEXTS = [('ai_flee', '{s1}: 강한 적을 피해 물러납니다.'), ('ai_s0', '없음'), *[(f'ai_s{k}', f'자율 작전 ({STANCES[k]})') for k in (1, 2, 3)]]

# ---- 화면
SCREEN, UI, CF = 'prsnt_omcs_ai', 1460, 0
LINES = [('st', A_STANCE, 4), ('pr', A_PRIO, 5), ('lo', A_LOSS, 3), ('au', A.A_AUTO, 3), ('re', A_NORET, 2)]
UTEXTS = [('au_title', '자율 작전'), ('au_st', '작전 성향: {s1}'), ('au_pr', '작전 우선순위: {s1}'), ('au_lo', '병력 손실 허용: {s1}'), ('au_au', '자동 보충: {s1}'), ('au_re', '자동 후퇴: {s1}'), *[(f'au_st{i}', s) for i, s in enumerate(STANCES)], *[(f'au_pr{i}', s) for i, s in enumerate(PRIOS)],
          *[(f'au_lo{i}', s) for i, s in enumerate(LOSSES)], *[(f'au_au{i}', s) for i, s in enumerate(['끔', '승인 후', '자동'])], *[(f'au_re{i}', s) for i, s in enumerate(['켬', '끔'])],      # 수정 지시서 7 DSN-54: 켜기/끄기 항목의 값은 켬·끔(앞 자동·끔). 저장 값(0 사용, 1 미사용)은 그대로
          ('au_note', '명령이 없을 때만 스스로 움직입니다. 바꾼 값은 바로 적용됩니다.'), ('au_d0', '스스로 움직이지 않습니다.'), ('au_d1', '먼 적도 찾아 공격하고,^조금 강한 적도 상대합니다.'), ('au_d2', '상대할 만한 적을 막고 공격합니다.'), ('au_d3', '영지와 아군, 요새를 먼저 지킵니다.'),
          ('au_bad', '이 군대에는 바꿀 수 없습니다.')]
O.TEXT_OF.update({f'omcs_{k}': v for k, v in UTEXTS})


def presentation(mesh, place, text, keep, back):
    reset, _, tbutton, gbutton, panel, on, ptext = O.ui_kit(mesh, text, place, keep)
    me = f'start_presentation {SCREEN}'; i_ = 'omcs_sel'; arm = C.addr(':l4', i_, C.AB, C.AW)
    ai_icons = ('attack', 'command', 'infirmary', 'reinforce', 'retreat')
    ld = ['presentation_set_duration 999999', 'set_fixed_point_multiplier 1000', 'call_script omcs_avail', 'try_begin', '!eq reg0 0', 'presentation_set_duration 0', 'end_try', 'call_script omcs_validate', *reset([UI + k for k in range(len(LINES) + 2)]), f'val_clamp {i_} 0 {C.N_CMD}', f'call_script omcs_army_ok {i_}', 'assign :l30 reg0', 'try_begin', 'eq :l30 0', f'start_presentation {back}', 'end_try',
          *O.frame(mesh, place, 'auto', foot=True), *O.card(mesh, place, 50, 540, 900, 128), *O.card(mesh, place, 50, 232, 460, 294), *O.card(mesh, place, 525, 232, 425, 294),
          *text('omcs_au_title', 500, 690, O.TF_CENTER | O.TF_OUTLINE), 'try_begin', 'eq :l30 1',
          *[x for j, ic in enumerate(ai_icons) for x in O.icon(mesh, place, ic, 64, 477 - 54 * j, 30)],
          f'call_script omcs_names {i_}', *text('omcs_am_name', 66, 632), *text('omcs_am_cmd', 66, 594), f'call_script omcs_army_state {i_}', *text('omcs_am_state', 520, 632), *text('omcs_am_where', 520, 594), f'call_script omcs_order_name {i_}', *text('omcs_od_now', 66, 556), *arm]
    for j, (k, slot, n) in enumerate(LINES):
        y = 480 - 54 * j
        ld += [*fget(':l5', S2, ':l4', slot), f'val_clamp :l5 0 {n}', *[x for v in range(n) for x in ('try_begin', f'eq :l5 {v}', f'str_store_string 1 qstr_oso_omcs_au_{k}{v}', 'end_try')], *text(f'omcs_au_{k}', 93, y), *tbutton('omcs_ls_next', 398, y, UI + j, 96)]
    ld += [*fget(':l5', S2, ':l4', A_STANCE), *[x for v in range(4) for x in ('try_begin', f'eq :l5 {v}', f'str_store_string 1 qstr_oso_omcs_au_st{v}', *text('omcs_au_st', 738, 480, O.TF_CENTER),      # DSN-37: 설명 상자의 소제목 = 설명하는 줄의 표시 문구(작전 성향: ...)
                                         *text(f'omcs_au_d{v}', 738, 360 if v == 1 else 370, O.TF_CENTER), *O.color(O.MUTED), 'end_try')], *text('omcs_au_note', 500, 198, O.TF_CENTER), *O.size(880), *O.color(O.MUTED), *keep(UI + len(LINES)), *gbutton('omcs_ot_back', 500, 24, UI + len(LINES) + 1, 170, 42), 'end_try']
    ev = ['store_trigger_param_1 :l0', *arm]
    for j, (k, slot, n) in enumerate(LINES):
        body = [*fget(':l5', S2, ':l4', slot), 'val_add :l5 1', f'val_mod :l5 {n}', *fset(S2, ':l4', slot, ':l5')]
        if k == 'st':
            body += ['try_begin', 'eq :l5 0', f'call_script omcs_ai_off {i_}', 'end_try']
        # 전투 중이어도 설정은 바꿀 수 있다. 영주·군대 없음이면 거부
        ev += on(UI + j, ['!eq :l2 -1', f'call_script omcs_cmd_check {i_}', 'assign :l6 reg0', 'assign :l7 1', *[x for w in (1, 3, 4) for x in ('try_begin', f'eq :l6 {w}', 'assign :l7 0', 'end_try')], 'try_begin', 'eq :l7 1', *body, me, ELSE, f'troop_get_slot :l8 {O.STORE} {UI + len(LINES)}', 'overlay_set_text :l8 qstr_oso_omcs_au_bad', 'end_try'])
    ev += on(UI + len(LINES) + 1, [f'start_presentation {back}'])
    return {SCREEN: (ld, ['try_begin', 'key_clicked 1', f'start_presentation {back}', 'end_try'], ev)}
