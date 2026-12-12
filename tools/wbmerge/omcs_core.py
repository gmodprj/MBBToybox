"""OMCS 기록 구조와 기반 스크립트(P24). omcs_patch.py가 조립한다. docs/omcs/OMCS_01_DESIGN.md 4절."""
import oso_patch as O

N_CMD, C0 = 60, 'trp_omcs_cmd_01'
S1, S2, S3 = ('trp_omcs_store_1', 'trp_omcs_store_2', 'trp_omcs_store_3')     # 지휘관, 군대, 그룹·요약
CB, CW, AB, AW, GB, GW, N_GRP = 100, 32, 100, 64, 100, 16, 12
PT, ELSE, SH, PSF = 'pt_omcs_army', 'else_try_begin', O.SH, 'fac_player_supporters_faction'
# 지휘관 칸
C_STATE, C_ORDER, C_RANK, C_LORD = 0, 1, 2, 3
CS_NONE, CS_WAIT, CS_ARMY, CS_PRISONER, CS_WOUNDED, CS_RETIRE = range(6)
# 군대 칸
A_PARTY, A_BORN, A_CMD, A_TARGET, A_RADIUS, A_STATE, A_GROUP, A_FLAG = 0, 1, 9, 10, 11, 12, 13, 25
FLAG_FROZEN = 2
# 그룹 칸: 있음, 이름 번호, 지도자, 임무, 목표 거점, 목표 파티, 집결지, 상태, 만든 날
G_ON, G_LEADER = 0, 2
# 명령 번호(7-2절 순서). 0 = 없음
CMD_FOLLOW, CMD_MOVE, CMD_PATROL, CMD_DEFEND, CMD_ATTACK, CMD_SIEGE, CMD_JOIN, CMD_REGROUP, CMD_RETURN, CMD_IDLE, CMD_REINF, CMD_DISBAND, CMD_RETREAT = range(1, 14)
BORN_SLOT = 900                # 군대 파티 슬롯: 만든 시각(파티 번호 재사용 검사)
SUM = 10                       # store_3 10~15 요약: 지휘관, 군대, 총 병력, 정예, 작전 중, 대기 중
MODE_KING, MODE_VASSAL, MODE_MERC, MODE_FREE = range(4)
CENTERS = O.CENTERS
VARS = ['omcs_off', 'omcs_frozen', 'omcs_budget', 'omcs_remote', 'omcs_wk_in', 'omcs_wk_out', 'omcs_wk_pay', 'omcs_lw_in', 'omcs_lw_out', 'omcs_lw_pay']
RANKS = O.CMD_RANKS
FIELDS = [('base', 1, 1000, '기본 병력 (명)'), ('extra', 0, 300, '증원 한도 (기본 병력의 %)'), ('elite', 0, 100, '정예 비율 기본값 (%)'),
          ('cost', 0, 10000000, '모집 비용 (디나르)'), ('wage', 0, 100000, '주급 (디나르)'), ('equip', 0, 10000000, '장비 값 상한 (0 = 제한 없음)'),
          ('level', 1, 63, '시작 레벨')]


def params(cfg):
    """설정 목록 [(키, 기본값, 최소, 최대, 이름, 쪽)]. 변수 omcs_c_<키>."""
    P = [(f'r{r}_{k}', d[k], lo, hi, lab, r) for r, d in enumerate(cfg['ranks']) for k, lo, hi, lab in FIELDS]
    for k, v, lo, hi, _, _ in P:
        if not (isinstance(v, int) and lo <= v <= hi):
            raise O.PortError(f'omcs.json {k} = {v}: 허용 범위 {lo}~{hi} 밖')
    if len(cfg['ranks']) != len(RANKS):
        raise O.PortError('omcs.json 계급 수')
    return P


addr = lambda reg, i, b, w, k=0: [f'store_mul {reg} {i} {w}', f'val_add {reg} {b + k}']  # noqa: E731
fget = lambda dst, s, base, k: [f'store_add :l90 {base} {k}', f'troop_get_slot {dst} {s} :l90']  # noqa: E731
fset = lambda s, base, k, v: [f'store_add :l90 {base} {k}', f'troop_set_slot {s} :l90 {v}']  # noqa: E731


def scripts():
    B = {}
    # 이전 빌드에서 만든 세이브(버전 1)도 2로. 그룹 칸은 0이 첫 그룹이므로 -1로
    B['omcs_init2'] = ['try_begin', '!ge omcs_version 2', f'try_for_range :l0 0 {N_CMD}', *addr(':l1', ':l0', AB, AW, A_GROUP), f'troop_set_slot {S2} :l1 -1', 'end_try',
                       f'try_for_range :l0 0 {N_GRP}', *addr(':l1', ':l0', GB, GW, G_LEADER), f'troop_set_slot {S3} :l1 -1', 'end_try',
                       'assign omcs_budget 0', 'assign omcs_version 2', 'end_try']
    # 국가 상태 → reg0 0 독립 왕국, 1 봉신, 2 용병, 3 무소속. reg1 군대 세력
    B['omcs_mode'] = ['assign :l0 %d' % MODE_FREE, f'assign :l1 {PSF}',
                      'try_begin', 'eq freelancer_state 1',
                      ELSE, f'eq players_kingdom {PSF}', f'faction_slot_eq {PSF} 21 0', f'faction_slot_eq {PSF} 11 trp_player', f'assign :l0 {MODE_KING}',
                      ELSE, f'eq players_kingdom {PSF}', f'faction_slot_eq {PSF} 21 0', f'assign :l0 {MODE_VASSAL}',       # 왕위 요구자를 돕는 반란
                      ELSE, 'gt players_kingdom 0', f'!eq players_kingdom {PSF}', 'assign :l1 players_kingdom', f'assign :l0 {MODE_MERC}',
                      'try_begin', 'eq player_has_homage 1', f'assign :l0 {MODE_VASSAL}', 'end_try', 'end_try',
                      'assign reg0 :l0', 'assign reg1 :l1']
    # 사용 가능 → reg0 0 가능, 1 꺼짐, 2 기사단장 아님 등, 3 군사 본부 없음, 4 재건 중
    B['omcs_avail'] = ['assign :l0 0', 'call_script oso_validate 0',
                       'try_begin', '!eq omcs_off 0', 'assign :l0 1', ELSE, 'eq reg0 6', 'assign :l0 4', ELSE, '!eq reg0 0', 'assign :l0 2',
                       ELSE, '!ge oso_lv_warhq 1', 'assign :l0 3', 'end_try', 'assign reg0 :l0']
    # 군대 파티가 이 지휘관의 것인가 <지휘관 번호> → reg0 1 맞음, reg1 파티
    B['omcs_army_ok'] = ['store_script_param_1 :l0', 'assign :l5 0', *addr(':l1', ':l0', AB, AW), *fget(':l2', S2, ':l1', A_PARTY), *fget(':l3', S2, ':l1', A_BORN),
                         f'store_add :l4 {C0} :l0',
                         'try_begin', 'gt :l2 0', 'party_is_active :l2', 'party_get_template_id :l6 :l2', 'assign :l9 0', 'try_begin', f'eq :l6 {PT}', 'assign :l9 1', ELSE, 'eq :l6 pt_kingdom_hero_party', 'assign :l9 1', 'end_try', 'eq :l9 1', f'party_slot_eq :l2 {BORN_SLOT} :l3',
                         'party_get_num_companion_stacks :l7 :l2', 'gt :l7 0', 'party_stack_get_troop_id :l8 :l2 0', 'eq :l8 :l4', 'assign :l5 1', 'end_try',
                         'assign reg0 :l5', 'assign reg1 :l2']
    B['omcs_order_clear'] = ['store_script_param_1 :l0', *addr(':l1', ':l0', AB, AW), *fget(':l5', S2, ':l1', A_PARTY), *fget(':l6', S2, ':l1', A_CMD), *fget(':l7', S2, ':l1', A_TARGET), *fget(':l10', S2, ':l1', 35), 'try_begin', 'eq :l10 1', *fget(':l11', S2, ':l1', 37), *fset(S2, ':l1', 36, ':l11'), 'end_try', *[x for k in (A_CMD, A_TARGET, A_RADIUS, A_STATE, 27, 14, 28, 29, 30, 33, 34, 35, 37) for x in fset(S2, ':l1', k, '0')],
                             'call_script omcs_army_ok :l0', 'try_begin', 'eq reg0 1', 'assign :l2 reg1', 'party_set_slot :l2 4 0', 'end_try', 'call_script omcs_sg_off :l5 :l6 :l7',
                             # 영주는 원본 AI가 다시 정하게 상태를 비운다
                             'try_begin', 'call_script omcs_army_ok :l0', 'eq reg0 1', 'assign :l2 reg1', *addr(':l8', ':l0', CB, CW), *fget(':l9', S1, ':l8', C_LORD), 'eq :l9 1', 'party_set_slot :l2 4 -1', 'party_set_slot :l2 5 -1', 'end_try']
    # 영주 신분 해제 <지휘관 번호>: 영지 회수, 슬롯·세력·파티(설계 9-5절)
    B['omcs_lord_release'] = [
        'store_script_param_1 :l0', 'call_script omcs_order_clear :l0', f'store_add :l1 {C0} :l0', *addr(':l2', ':l0', CB, CW),
        f'try_for_range :l3 {CENTERS[0]} {CENTERS[1]}', f'party_slot_eq :l3 {O.LORD_SLOT} :l1', 'call_script omcs_center_back :l3', 'end_try',
        'troop_set_slot :l1 2 0', *fset(S1, ':l2', C_LORD, '0'),
        f'store_faction_of_party :l4 {SH}', 'troop_set_faction :l1 :l4',
        'call_script omcs_army_ok :l0',
        'try_begin', 'eq reg0 1', 'assign :l5 reg1', 'troop_set_slot :l1 10 :l5', 'party_set_slot :l5 0 0', 'call_script omcs_mode', 'party_set_faction :l5 reg1', 'end_try', 'call_script omcs_ld_end :l0',
        f'call_script oso_log {O.LOG_KINDS["cmd_lord"]} :l1 0 0']
    B['omcs_center_back'] = ['store_script_param_1 :l0', 'store_faction_of_party :l1 :l0',
                             'try_begin', 'gt players_kingdom 0', 'eq :l1 players_kingdom', 'call_script give_center_to_lord :l0 trp_player 0',
                             ELSE, f'party_set_slot :l0 {O.LORD_SLOT} -1', 'end_try']
    # 군대 파티를 요새로 <파티>: 병력·포로를 주둔군에 넣고 파티를 없앤다(영웅은 남기지 않음)
    B['omcs_party_home'] = ['store_script_param_1 :l0', f'call_script oso_xfer_all :l0 {SH}',
                            'party_get_num_companion_stacks :l1 :l0', 'assign :l5 0',
                            'try_for_range :l2 0 :l1', 'store_sub :l3 :l1 :l2', 'val_sub :l3 1', 'party_stack_get_troop_id :l4 :l0 :l3',
                            f'!is_between :l4 {C0} {S1}', 'assign :l5 1', 'end_try',
                            'party_get_attached_to :l6 :l0', 'try_begin', 'ge :l6 0', 'party_detach :l0', 'end_try',
                            'try_begin', 'eq :l5 0', 'party_clear :l0', 'remove_party :l0', 'end_try']          # 지휘관이 아닌 영웅이 있으면 파티를 남긴다
    # 무결성(4-5절) → reg0 고친 곳 수
    cs, ar, st, pa = ':l3', ':l4', ':l5', ':l6'
    V = ['assign :l0 0', f'try_for_range :l1 0 {N_CMD}', f'store_add :l2 {C0} :l1', *addr(cs, ':l1', CB, CW), *addr(ar, ':l1', AB, AW),
         'try_begin', 'call_script omcs_ld_link :l1', 'eq reg0 1', 'val_add :l0 1', 'end_try', *fget(st, S1, cs, C_STATE), 'call_script omcs_army_ok :l1', 'assign :l7 reg0', f'assign {pa} reg1', f'assign :l8 {st}',
         'try_begin', f'!is_between {st} 0 {CS_RETIRE + 1}', f'assign {st} {CS_WAIT}', 'val_add :l0 1', 'end_try',
         # 1·2 파티 연결
         'try_begin', 'eq :l7 0', f'!eq {pa} 0',
         'try_begin', f'troop_slot_eq :l2 10 {pa}', 'troop_set_slot :l2 10 -1', 'end_try',
         *fset(S2, ar, A_PARTY, '0'), *fset(S2, ar, A_BORN, '0'), *fset(S2, ar, A_FLAG, '0'), *fset(S2, ar, A_GROUP, '-1'), 'call_script omcs_order_clear :l1', 'val_add :l0 1', 'end_try',
         'try_begin', 'eq :l7 1', f'!eq {st} {CS_NONE}',
         'try_begin', f'!eq {st} {CS_ARMY}', f'!eq {st} {CS_RETIRE}', f'assign {st} {CS_ARMY}', 'val_add :l0 1', 'end_try',
         'try_begin', f'!troop_slot_eq :l2 10 {pa}', f'troop_set_slot :l2 10 {pa}', 'val_add :l0 1', 'end_try',
         ELSE, 'eq :l7 0', f'!eq {st} {CS_NONE}', f'!eq {st} {CS_RETIRE}',
         'try_begin', 'troop_slot_ge :l2 8 0', f'assign {st} {CS_PRISONER}', ELSE, 'troop_is_wounded :l2', f'assign {st} {CS_WOUNDED}', ELSE, f'assign {st} {CS_WAIT}', 'end_try', 'end_try',
         'try_begin', f'!eq {st} :l8', *fset(S1, cs, C_STATE, st), 'end_try',
         # 4 영주 표시
         *fget(':l9', S1, cs, C_LORD), 'assign :l10 0',
         'try_begin', 'eq :l9 1', f'!eq {st} {CS_NONE}', 'troop_slot_eq :l2 2 2', 'store_faction_of_troop :l11 :l2', f'eq :l11 {PSF}', 'call_script omcs_ld_lost', 'eq reg0 0',
         ELSE, 'eq :l9 0', '!troop_slot_eq :l2 2 2', ELSE, 'assign :l10 1', 'end_try',
         'try_begin', 'eq :l10 1', 'call_script omcs_lord_release :l1', 'val_add :l0 1', 'end_try',
         'end_try',
         # 3 기록에 없는 군대 파티
         'try_for_parties :l1', 'party_is_active :l1', 'party_get_template_id :l2 :l1', f'eq :l2 {PT}', 'party_get_battle_opponent :l3 :l1', '!gt :l3 0',
         'assign :l4 -1', 'party_get_num_companion_stacks :l5 :l1',
         'try_begin', 'gt :l5 0', 'party_stack_get_troop_id :l6 :l1 0', f'is_between :l6 {C0} {S1}', f'store_sub :l4 :l6 {C0}', 'end_try',
         'assign :l7 0',
         'try_begin', 'ge :l4 0', *addr(':l8', ':l4', AB, AW), *fget(':l9', S2, ':l8', A_PARTY), *addr(':l10', ':l4', CB, CW), *fget(':l11', S1, ':l10', C_STATE),
         'try_begin', 'eq :l9 :l1', 'gt :l11 0', 'assign :l7 1',
         ELSE, 'eq :l9 0', 'gt :l11 0', 'assign :l7 1', 'store_current_hours :l12', f'party_set_slot :l1 {BORN_SLOT} :l12', *fset(S2, ':l8', A_PARTY, ':l1'), *fset(S2, ':l8', A_BORN, ':l12'),
         *fset(S1, ':l10', C_STATE, str(CS_ARMY)), 'troop_set_slot :l6 10 :l1', 'val_add :l0 1', 'end_try', 'end_try',
         'eq :l7 0',
         'try_begin', 'ge :l4 0', 'eq :l9 :l1', *fset(S2, ':l8', A_PARTY, '0'), *fset(S2, ':l8', A_BORN, '0'), 'troop_set_slot :l6 10 -1', 'end_try',
         'call_script omcs_party_home :l1', 'val_add :l0 1', 'end_try',
         # 5 영주가 아닌 지휘관의 영지
         f'try_for_range :l1 {CENTERS[0]} {CENTERS[1]}', f'party_get_slot :l2 :l1 {O.LORD_SLOT}', f'is_between :l2 {C0} {S1}', f'store_sub :l3 :l2 {C0}',
         *addr(':l4', ':l3', CB, CW), *fget(':l5', S1, ':l4', C_LORD), '!eq :l5 1', 'call_script omcs_center_back :l1', 'val_add :l0 1', 'end_try',
         # 6 그룹: 없는 그룹에 든 군대, 지도자
         f'try_for_range :l1 0 {N_CMD}', *addr(ar, ':l1', AB, AW), *fget(':l5', S2, ar, A_GROUP), '!eq :l5 -1', 'assign :l6 0',
         'try_begin', f'is_between :l5 0 {N_GRP}', *addr(':l7', ':l5', GB, GW), *fget(':l8', S3, ':l7', G_ON), 'eq :l8 1', 'assign :l6 1', 'end_try',
         'eq :l6 0', *fset(S2, ar, A_GROUP, '-1'), 'val_add :l0 1', 'end_try',
         f'try_for_range :l1 0 {N_GRP}', *addr(':l2', ':l1', GB, GW), *fget(':l5', S3, ':l2', G_ON), 'eq :l5 1', *fget(':l6', S3, ':l2', G_LEADER),
         'assign :l7 -1', 'assign :l8 -1', 'assign :l9 0',
         f'try_for_range :l10 0 {N_CMD}', *addr(ar, ':l10', AB, AW), *fget(':l11', S2, ar, A_GROUP), 'eq :l11 :l1', 'call_script omcs_army_ok :l10', 'eq reg0 1',
         'try_begin', 'eq :l10 :l6', 'assign :l9 1', 'end_try', *addr(cs, ':l10', CB, CW), *fget(':l12', S1, cs, C_RANK), 'gt :l12 :l8', 'assign :l8 :l12', 'assign :l7 :l10', 'end_try',
         'eq :l9 0', *fset(S3, ':l2', G_LEADER, ':l7'), 'val_add :l0 1',
         'try_begin', 'eq :l7 -1', *fset(S3, ':l2', G_ON, '0'), f'try_for_range :l10 0 {N_CMD}', *addr(ar, ':l10', AB, AW), *fget(':l11', S2, ar, A_GROUP), 'eq :l11 :l1', *fset(S2, ar, A_GROUP, '-1'), 'end_try', 'end_try',
         'end_try',
         # 7 명령 목표
         f'try_for_range :l1 0 {N_CMD}', *addr(ar, ':l1', AB, AW), *fget(':l2', S2, ar, A_CMD), '!eq :l2 0', 'call_script omcs_target_ok :l1', 'eq reg0 0', 'call_script omcs_order_stop :l1', 'val_add :l0 1', f'store_add :l2 {C0} :l1', f'call_script oso_log {O.LOG_KINDS["cmd_order"]} :l2 0 0', 'end_try',
         'assign reg0 :l0']
    B['omcs_validate'] = V
    # 동결(7-5절): 꺼짐·기사단장 상실·재건이면 영주가 아닌 군대를 요새(적대면 가장 가까운 우호 거점)로. 풀리면 대기
    B['omcs_tick'] = [
        'call_script oso_validate 0', 'assign :l0 reg0', 'try_begin', '!eq omcs_off 0', 'assign :l0 1', 'end_try', 'assign omcs_frozen :l0', 'call_script omcs_banner_all', 'call_script omcs_bt_tick', 'call_script omcs_ai_scan', 'call_script omcs_sg_scan',
        f'try_for_range :l1 0 {N_CMD}', *addr(':l2', ':l1', AB, AW), *fget(':l3', S2, ':l2', A_PARTY), 'gt :l3 0',
        'call_script omcs_army_ok :l1', 'eq reg0 1', *addr(':l4', ':l1', CB, CW), *fget(':l5', S1, ':l4', C_LORD),
        'call_script omcs_sg_battle :l3', '!gt reg0 0', *fget(':l7', S2, ':l2', A_FLAG),
        # 영주: 명령이 있을 때만 OMCS가 움직이고(동결이면 명령을 거둔다), 없으면 원본 AI에 맡긴다
        'try_begin', 'eq :l5 1', *fget(':l8', S2, ':l2', A_CMD), 'call_script omcs_ld_lost', 'assign :l9 reg0', 'try_begin', 'eq :l9 1', 'call_script omcs_lord_release :l1', ELSE, 'gt :l8 0', 'try_begin', '!eq :l0 0', *fset(S2, ':l2', 35, '0'), 'call_script omcs_order_clear :l1', ELSE, 'call_script omcs_army_tick :l1 :l3', 'end_try', 'end_try', ELSE, 'call_script omcs_fac_sync :l1 :l3',
        'try_begin', '!eq :l0 0', 'try_begin', f'!ge :l7 {FLAG_FROZEN}', f'val_add :l7 {FLAG_FROZEN}', *fset(S2, ':l2', A_FLAG, ':l7'), 'end_try', 'call_script omcs_go_home :l3',
        ELSE, f'ge :l7 {FLAG_FROZEN}', f'val_sub :l7 {FLAG_FROZEN}', *fset(S2, ':l2', A_FLAG, ':l7'), 'party_set_ai_behavior :l3 0', 'party_set_ai_initiative :l3 100',
        ELSE, 'call_script omcs_army_tick :l1 :l3', 'end_try', 'end_try',
        'end_try', 'try_begin', 'eq omcs_frozen 0', 'call_script omcs_gr_tick', 'end_try', 'call_script omcs_ai_tick']
    B['omcs_go_home'] = [
        'store_script_param_1 :l0', 'store_faction_of_party :l1 :l0', f'store_faction_of_party :l2 {SH}', 'store_relation :l3 :l1 :l2', f'assign :l4 {SH}',
        'try_begin', '!eq :l1 :l2', '!ge :l3 0', 'assign :l5 9999999',
        f'try_for_range :l6 {CENTERS[0]} {O.VILLAGE_FROM}', 'store_faction_of_party :l7 :l6', 'store_relation :l8 :l1 :l7', 'try_begin', 'eq :l7 :l1', 'assign :l8 1', 'end_try', 'ge :l8 0',
        'store_distance_to_party_from_party :l9 :l0 :l6', '!ge :l9 :l5', 'assign :l5 :l9', 'assign :l4 :l6', 'end_try', 'end_try',
        # 도착하면 거점 안으로(N5). 다른 거점 안에 있으면 나와서 간다
        'store_distance_to_party_from_party :l9 :l0 :l4', 'party_get_attached_to :l10 :l0',
        'try_begin', 'eq :l10 :l4', 'call_script omcs_enter :l0 :l4', ELSE, f'!ge :l9 {O.OP_ARRIVE}', 'call_script omcs_enter :l0 :l4',
        ELSE, 'try_begin', 'ge :l10 0', 'party_detach :l0', 'end_try', 'party_set_ai_behavior :l0 1', 'party_set_ai_object :l0 :l4', 'party_set_ai_initiative :l0 0', 'end_try']
    B['omcs_daily'] = ['call_script omcs_heal', 'call_script omcs_validate', 'call_script omcs_escape', 'call_script omcs_gw_daily']
    B['omcs_load'] = ['call_script omcs_cfg_load', 'call_script omcs_init', 'call_script omcs_init2', f'troop_set_slot {S3} 460 0', f'troop_set_slot {S3} 461 0', 'call_script omcs_validate', 'call_script omcs_banner_all']
    # 요약 → store_3 10~15
    B['omcs_summary'] = [
        *[f'assign :l{20 + k} 0' for k in range(6)], f'try_for_range :l0 0 {N_CMD}', *addr(':l1', ':l0', CB, CW), *fget(':l2', S1, ':l1', C_STATE), 'gt :l2 0', 'val_add :l20 1',
        'call_script omcs_army_ok :l0', 'eq reg0 1', 'assign :l3 reg1', 'val_add :l21 1', 'party_get_num_companions :l4 :l3', 'val_sub :l4 1', 'val_add :l22 :l4',
        'party_get_num_companion_stacks :l5 :l3', 'try_for_range :l6 0 :l5', 'party_stack_get_troop_id :l7 :l3 :l6', 'assign :l8 0',
        'try_begin', 'is_between :l7 trp_dragon_knight trp_player_knight', 'assign :l8 1', ELSE, 'store_sub :l10 :l7 trp_dragon_drake', 'is_between :l10 0 19', 'assign :l8 1', 'end_try',
        'eq :l8 1', 'party_stack_get_size :l9 :l3 :l6', 'val_add :l23 :l9', 'end_try',
        *addr(':l11', ':l0', AB, AW), *fget(':l12', S2, ':l11', A_STATE), *fget(':l13', S1, ':l1', C_LORD),
        # 영주의 군대는 상태 0이어도 스스로 활동하므로 작전 중으로 센다
        'try_begin', 'gt :l12 0', 'val_add :l24 1', ELSE, 'eq :l13 1', 'val_add :l24 1', ELSE, 'val_add :l25 1', 'end_try', 'end_try',
        *[f'troop_set_slot {S3} {SUM + k} :l{20 + k}' for k in range(6)]]
    # OMCS 정리: 해임 → 해산 → 퇴역. 전투 중인 군대가 있으면 그 지휘관은 남긴다 → reg0 남은 지휘관 수
    B['omcs_cleanup'] = [
        'call_script omcs_validate', 'assign :l0 0', f'try_for_range :l1 0 {N_CMD}', f'store_add :l2 {C0} :l1', *addr(':l3', ':l1', CB, CW), *fget(':l4', S1, ':l3', C_STATE), 'gt :l4 0',
        'call_script omcs_army_ok :l1', 'assign :l5 reg0', 'assign :l6 reg1', 'assign :l7 -1',
        'try_begin', 'eq :l5 1', 'party_get_battle_opponent :l7 :l6', 'end_try',
        'try_begin', 'gt :l7 0', 'val_add :l0 1',
        ELSE, *fget(':l8', S1, ':l3', C_LORD), 'try_begin', 'eq :l8 1', 'call_script omcs_lord_release :l1', 'end_try',
        'try_begin', 'eq :l5 1', 'party_get_num_companions :l9 :l6', 'val_sub :l9 1', 'call_script omcs_party_home :l6', f'call_script oso_log {O.LOG_KINDS["cmd_disband"]} :l2 :l9 0', 'end_try',
        'try_begin', 'troop_get_slot :l10 :l2 8', 'gt :l10 0', 'party_is_active :l10', 'party_remove_prisoners :l10 :l2 1', 'end_try',
        'troop_set_slot :l2 8 -1', 'troop_set_slot :l2 10 -1', 'troop_set_slot :l2 2 0', 'call_script omcs_items_back :l1',
        f'try_for_range :l11 0 {CW}', 'store_add :l12 :l3 :l11', f'troop_set_slot {S1} :l12 0', 'end_try',
        *addr(':l13', ':l1', AB, AW), f'try_for_range :l11 0 {AW}', 'store_add :l12 :l13 :l11', f'troop_set_slot {S2} :l12 0', 'end_try', *fset(S2, ':l13', A_GROUP, '-1'),
        'end_try', 'end_try',
        'try_begin', 'eq :l0 0',
        f'store_sub :l14 {O.FUNDS_CAP} oso_funds', 'assign :l15 omcs_budget', 'val_min :l15 :l14', 'val_max :l15 0', 'val_add oso_funds :l15', 'val_sub omcs_budget :l15', 'assign omcs_off 1', 'end_try',
        'call_script omcs_validate', 'assign reg0 :l0']
    # OSO_18 성채 내보내기·가져오기(16단계 빈 스크립트를 바꾼다): <1 내보낼 군사 예산 | 2 가져올 예산 중 군사 예산 몫(OMCS가 켜져 있을 때, 상한까지) | 3 넣기> <값> → reg0
    B['oso_ei_ext'] = ['store_script_param :l0 1', 'store_script_param :l1 2', 'assign reg0 0',
                       'try_begin', 'eq :l0 1', 'assign reg0 omcs_budget',
                       ELSE, 'eq :l0 2', 'eq omcs_off 0', f'store_sub :l2 {O.FUNDS_CAP} omcs_budget', 'val_max :l2 0', 'assign reg0 :l1', 'val_min reg0 :l2', 'val_max reg0 0',
                       ELSE, 'eq :l0 3', 'gt :l1 0', 'val_add omcs_budget :l1', 'assign reg0 :l1', 'end_try']
    B['oso_open_omcs'] = [
        'call_script omcs_avail', 'assign :l0 reg0',
        'try_begin', 'eq :l0 0', 'assign omcs_remote 0', 'assign oso_confirm 0', 'start_presentation prsnt_omcs_hq',
        ELSE, 'eq :l0 1', 'str_store_string 0 qstr_omcs_no_off', ELSE, 'eq :l0 3', 'str_store_string 0 qstr_omcs_no_hq', ELSE, 'str_store_string 0 qstr_omcs_no_use', 'end_try',
        'assign reg0 :l0']
    return B
