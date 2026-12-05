"""OMCS 직접 명령(P28): 검사·저장·실행·취소·긴급 후퇴, 목표 목록, 세력 맞추기. docs/omcs/OMCS_08_ORDERS.md."""
import oso_patch as O
import omcs_core as C
import omcs_cmd as M
import omcs_army as A

ELSE, S1, S2, S3, SH, C0 = C.ELSE, C.S1, C.S2, C.S3, C.SH, C.C0
fget, fset = C.fget, C.fset
NAMES_CMD = ['없음', '플레이어 추종', '지정 장소 이동', '지역 순찰', '영지 방어', '적군 공격', '영지 공략', '공성전 참여', '아군과 합류', '요새로 복귀', '대기와 휴식', '병력 보충', '해산', '긴급 후퇴']
STATE_OF = {1: 1, 2: 2, 3: 3, 4: 4, 5: 5, 6: 2, 7: 2, 8: 8, 9: 11, 10: 0, 11: 9, 12: 11, 13: 10}
A_KEY = 27                                        # 목표 파티 확인(파티 번호 재사용 검사): 영웅이 이끌면 병종 + 1, 아니면 -(틀 + 1)
BH_HOLD, BH_TRAVEL, BH_PATROL, BH_ATTACK, BH_ESCORT = 0, 1, 3, 4, 10
LORD_PARTY, ACCOMPANY = 13, 11                    # 원본 파티 종류(영주 부대), 파티 행동 상태(동행)
NEAR, ATTACK_DIST = 3, 40
RADII = [5, 10, 15, 20]
OD_N, OD_AT, OD_KEY, OD_MAX = 899, 900, 970, 60   # store_3: 목표 목록
OD_OWN = 1035                  # store_3: 목표 소유 필터(OSO_22: 0 전체, 1 우리 나라, 2 내 영지, 3 다른 나라)
OWNS_ = ['전체', '우리 나라', '내 영지', '다른 나라']
KINDS_ = ['전체', '도시', '성', '마을']
VARS = ['omcs_od_cmd', 'omcs_od_kind', 'omcs_od_page', 'omcs_od_sel', 'omcs_od_rad']
JOIN_SCRIPT = 'let_nearby_parties_join_current_battle'
CASTLE_FROM = 'p_castle_1'
OWN = [C.PT, O.OP_PT, 'pt_stronghold_patrol']      # 우리 부대: 세력이 어긋나 있어도 공격 대상이 아니다


def scripts():
    B = {}; tc = C.CENTERS
    key = lambda p, d: ['assign ' + d + ' 0', f'party_get_num_companion_stacks :l80 {p}', f'party_get_template_id :l81 {p}', f'store_sub {d} -1 :l81',  # noqa: E731
                        'try_begin', 'gt :l80 0', f'party_stack_get_troop_id :l82 {p} 0', 'troop_is_hero :l82', f'store_add {d} :l82 1', 'end_try']
    B['omcs_party_key'] = ['store_script_param_1 :l0', *key(':l0', ':l1'), 'assign reg0 :l1']
    # 명령 목표가 아직 유효한가 <지휘관> → reg0 1 유효(명령 없음 포함)
    B['omcs_target_ok'] = [
        'store_script_param_1 :l1', *A.army_of(':l1', ':l0'), *fget(':l2', S2, ':l0', C.A_CMD), *fget(':l3', S2, ':l0', C.A_TARGET), *fget(':l13', S2, ':l0', A_KEY), 'call_script omcs_army_ok :l1', 'assign :l7 reg0', 'assign :l8 reg1', 'assign :l5 0',
        'try_begin', 'eq :l2 0', 'assign :l5 1', ELSE, 'eq :l7 1',
        'try_begin', f'is_between :l2 {C.CMD_MOVE} {C.CMD_DEFEND + 1}', f'is_between :l3 {tc[0]} {tc[1]}', 'assign :l5 1',
        ELSE, f'is_between :l2 {C.CMD_SIEGE} {C.CMD_JOIN + 1}', f'is_between :l3 {tc[0]} {O.VILLAGE_FROM}', 'assign :l5 2',
        ELSE, f'eq :l2 {C.CMD_ATTACK}', 'gt :l3 0', 'party_is_active :l3', 'assign :l5 2',
        ELSE, f'eq :l2 {C.CMD_REGROUP}', 'gt :l3 0', 'party_is_active :l3', 'assign :l5 3',
        ELSE, f'is_between :l2 {C.CMD_FOLLOW} {C.CMD_RETREAT + 1}', f'!is_between :l2 {C.CMD_MOVE} {C.CMD_REGROUP + 1}', 'assign :l5 1', 'end_try',
        'store_faction_of_party :l9 :l8',
        # 파티 번호를 다른 부대가 다시 쓰면 끝난 것
        'try_begin', 'ge :l5 2', f'!is_between :l3 {tc[0]} {tc[1]}', '!eq :l13 0', *key(':l3', ':l14'), '!eq :l14 :l13', 'assign :l5 0', 'end_try',
        'try_begin', 'eq :l5 2', 'store_faction_of_party :l10 :l3', 'store_relation :l11 :l9 :l10', 'ge :l11 0', 'assign :l15 0', 'try_begin', f'is_between :l2 {C.CMD_SIEGE} {C.CMD_JOIN + 1}', 'eq :l9 :l10', 'assign :l15 1', 'end_try', 'eq :l15 0', 'assign :l5 0',      # 우리 것이 된 거점은 omcs_sg_run이 함락으로 마무리
        ELSE, 'eq :l5 3', 'store_faction_of_party :l10 :l3', '!eq :l9 :l10', 'store_relation :l11 :l9 :l10', '!ge :l11 0', 'assign :l5 0',
        ELSE, f'eq :l2 {C.CMD_DEFEND}', 'eq :l5 1', 'store_faction_of_party :l10 :l3', '!eq :l9 :l10', 'store_relation :l11 :l9 :l10', '!ge :l11 0', 'assign :l5 0', 'end_try',
        'end_try', 'try_begin', 'gt :l5 0', 'assign :l5 1', 'end_try', 'assign reg0 :l5']
    # 명령을 지우고 그 자리에서 멈춤(거점 안이면 그대로)
    B['omcs_order_stop'] = ['store_script_param_1 :l0', 'call_script omcs_order_clear :l0', 'call_script omcs_army_ok :l0', 'try_begin', 'eq reg0 1', 'assign :l1 reg1', 'party_set_ai_behavior :l1 0', 'party_get_attached_to :l2 :l1', 'assign :l3 100', 'try_begin', 'ge :l2 0', 'assign :l3 0', 'end_try', 'party_set_ai_initiative :l1 :l3', 'end_try']
    # <지휘관> <명령> → reg0 0 가능, 1~4 omcs_cmd_check, 5 유지비 부족, 6 동결, 8 독립 왕국 아님, 9 아직 없음
    B['omcs_order_check'] = ['store_script_param :l0 1', 'store_script_param :l1 2', 'call_script omcs_sg_check :l0', 'assign :l2 reg0', *A.army_of(':l0', ':l3'), *fget(':l4', S2, ':l3', C.A_FLAG), 'call_script omcs_mode', 'assign :l5 reg0',
                             'assign :l6 0', 'try_begin', f'is_between :l1 {C.CMD_RETURN} {C.CMD_RETREAT + 1}', f'!eq :l1 {C.CMD_IDLE}', 'assign :l6 1', 'end_try',
                             'try_begin', '!eq :l2 0', ELSE, f'ge :l4 {C.FLAG_FROZEN}', f'!eq :l1 {C.CMD_DISBAND}', 'assign :l2 6', ELSE, 'eq :l4 1', 'eq :l6 0', 'assign :l2 5', ELSE, f'eq :l1 {C.CMD_SIEGE}', f'!eq :l5 {C.MODE_KING}', 'assign :l2 8',
                             ELSE, f'eq :l1 {C.CMD_JOIN}', f'gt :l5 {C.MODE_VASSAL}', 'assign :l2 9', 'end_try', 'assign reg0 :l2']
    # 명령 내리기 <지휘관> <명령> <목표> <반경> → reg0 0 성공, 7 목표 무효, 그 밖은 order_check
    B['omcs_order_set'] = ['store_script_param :l0 1', 'store_script_param :l1 2', 'store_script_param :l2 3', 'store_script_param :l3 4', 'call_script omcs_order_check :l0 :l1', 'assign :l4 reg0', *A.army_of(':l0', ':l5'),
                           'try_begin', 'eq :l4 0', *[x for j, k in enumerate((C.A_CMD, C.A_TARGET, C.A_RADIUS, A_KEY)) for x in fget(f':l{20 + j}', S2, ':l5', k)],
                           *fset(S2, ':l5', C.A_CMD, ':l1'), *fset(S2, ':l5', C.A_TARGET, ':l2'), *fset(S2, ':l5', C.A_RADIUS, ':l3'), 'assign :l6 0',
                           'try_begin', 'gt :l2 0', f'!is_between :l2 {tc[0]} {tc[1]}', 'party_is_active :l2', 'call_script omcs_party_key :l2', 'assign :l6 reg0', 'end_try', *fset(S2, ':l5', A_KEY, ':l6'),
                           'call_script omcs_target_ok :l0', 'assign :l7 reg0',
                           'try_begin', f'eq :l1 {C.CMD_REGROUP}', *fget(':l8', S2, ':l5', C.A_PARTY), 'eq :l2 :l8', 'assign :l7 0', 'end_try', 'try_begin', f'is_between :l1 {C.CMD_SIEGE} {C.CMD_JOIN + 1}', *fget(':l8', S2, ':l5', C.A_PARTY), 'call_script omcs_sg_ok :l8 :l1 :l2', 'assign :l7 reg0', 'end_try',
                           'try_begin', 'eq :l7 0', *[x for j, k in enumerate((C.A_CMD, C.A_TARGET, C.A_RADIUS, A_KEY)) for x in fset(S2, ':l5', k, f':l{20 + j}')], 'assign :l4 7',
                           ELSE, 'assign :l9 0', *[x for c, s in STATE_OF.items() for x in ('try_begin', f'eq :l1 {c}', f'assign :l9 {s}', 'end_try')], *fset(S2, ':l5', C.A_STATE, ':l9'), f'store_add :l10 {C0} :l0', A.log('cmd_order', ':l10', 0, 0), 'call_script omcs_gw_act :l0',
                           *fget(':l8', S2, ':l5', C.A_PARTY), 'assign :l12 0', 'try_begin', f'is_between :l1 {C.CMD_SIEGE} {C.CMD_JOIN + 1}', 'eq :l21 :l2', 'assign :l12 1', 'end_try', 'try_begin', 'eq :l12 0', 'call_script omcs_sg_off :l8 :l20 :l21', 'end_try', *fset(S2, ':l5', 33, '0'), *fset(S2, ':l5', 34, '0'), *fset(S2, ':l5', 35, '0'), *fset(S2, ':l5', 37, '0'),
                           'party_set_slot :l8 4 0', 'call_script omcs_army_tick :l0 :l8', 'end_try', 'end_try', 'assign reg0 :l4']
    B['omcs_release'] = ['store_script_param_1 :l0', 'party_get_attached_to :l1 :l0', 'try_begin', 'ge :l1 0', 'party_detach :l0', 'end_try']
    # 가까운 안전한 거점 <파티> → reg0 (요새 또는 우호 도시·성, 포위된 곳 제외)
    B['omcs_refuge'] = ['store_script_param_1 :l0', 'store_faction_of_party :l1 :l0', f'assign :l2 {SH}', 'assign :l3 1000000', f'store_faction_of_party :l4 {SH}', 'store_relation :l5 :l1 :l4', 'try_begin', 'eq :l1 :l4', 'assign :l5 1', 'end_try',
                        'try_begin', 'ge :l5 0', f'store_distance_to_party_from_party :l3 :l0 {SH}', 'end_try',
                        f'try_for_range :l6 {tc[0]} {O.VILLAGE_FROM}', f'party_slot_eq :l6 {O.BESIEGED_SLOT} -1', 'store_faction_of_party :l7 :l6', 'assign :l8 0', 'try_begin', 'eq :l7 :l1', 'assign :l8 1', ELSE, 'store_relation :l9 :l1 :l7', 'gt :l9 0', 'assign :l8 1', 'end_try', 'eq :l8 1',
                        'store_distance_to_party_from_party :l10 :l0 :l6', '!ge :l10 :l3', 'assign :l3 :l10', 'assign :l2 :l6', 'end_try', 'assign reg0 :l2']
    go = lambda bh, obj, ini: [f'party_set_ai_behavior :l1 {bh}', f'party_set_ai_object :l1 {obj}', f'party_set_ai_initiative :l1 {ini}']  # noqa: E731
    done = lambda q, col=A.MG: ['call_script omcs_order_clear :l0', 'str_store_troop_name 1 :l6', f'display_message qstr_omcs_{q} {col}']  # noqa: E731
    # 명령 실행 <지휘관> <파티>: 1시간마다, 명령을 내린 때. 귀환·보충·해산은 omcs_army_tick이 한다
    B['omcs_order_run'] = [
        'store_script_param :l0 1', 'store_script_param :l1 2', *A.army_of(':l0', ':l2'), *fget(':l3', S2, ':l2', C.A_CMD), *fget(':l4', S2, ':l2', C.A_TARGET), *fget(':l5', S2, ':l2', C.A_RADIUS), f'store_add :l6 {C0} :l0', 'call_script omcs_target_ok :l0', 'assign :l7 reg0',
        'try_begin', 'eq :l7 0', 'call_script omcs_order_stop :l0', 'str_store_troop_name 1 :l6', f'display_message qstr_omcs_od_lost {A.RD}', A.log('cmd_order', ':l6', 0, 0),
        ELSE, f'is_between :l3 {C.CMD_SIEGE} {C.CMD_JOIN + 1}', 'call_script omcs_sg_run :l0 :l1',
        ELSE, f'eq :l3 {C.CMD_FOLLOW}', 'call_script omcs_release :l1', f'party_set_slot :l1 4 {ACCOMPANY}', 'party_set_slot :l1 5 p_main_party', *go(BH_ESCORT, 'p_main_party', 10),
        # 이동: 우호 도시·성이면 안으로, 마을·적대 거점이면 앞까지
        ELSE, f'eq :l3 {C.CMD_MOVE}', 'store_distance_to_party_from_party :l8 :l1 :l4', 'party_get_attached_to :l9 :l1', 'store_faction_of_party :l10 :l1', 'store_faction_of_party :l11 :l4', 'store_relation :l12 :l10 :l11', 'try_begin', 'eq :l10 :l11', 'assign :l12 1', 'end_try',
        'try_begin', f'ge :l4 {O.VILLAGE_FROM}', 'assign :l12 0', 'end_try',
        'try_begin', 'eq :l9 :l4', 'assign :l8 0', 'end_try',
        'try_begin', 'gt :l12 0', f'!ge :l8 {O.OP_ARRIVE}', 'call_script omcs_enter :l1 :l4', *done('od_arrive'),
        ELSE, '!gt :l12 0', f'!ge :l8 {NEAR}', 'party_set_ai_behavior :l1 0', 'party_set_ai_initiative :l1 100', *done('od_arrive'),
        ELSE, 'call_script omcs_release :l1', *go(BH_TRAVEL, ':l4', 0), 'end_try',
        ELSE, f'eq :l3 {C.CMD_PATROL}', 'call_script omcs_release :l1', 'val_max :l5 1', *go(BH_PATROL, ':l4', 100), 'party_set_ai_patrol_radius :l1 :l5',
        # 방어: 거점 가까이에서 지킨다(멀면 곧장 이동)
        ELSE, f'eq :l3 {C.CMD_DEFEND}', 'call_script omcs_release :l1', 'store_distance_to_party_from_party :l8 :l1 :l4', 'try_begin', 'gt :l8 10', *go(BH_TRAVEL, ':l4', 0), ELSE, *go(BH_PATROL, ':l4', 100), f'party_set_ai_patrol_radius :l1 {NEAR}', 'end_try',
        ELSE, f'eq :l3 {C.CMD_ATTACK}', 'call_script omcs_release :l1', *go(BH_ATTACK, ':l4', 10),
        ELSE, f'eq :l3 {C.CMD_REGROUP}', 'store_distance_to_party_from_party :l8 :l1 :l4', 'party_get_attached_to :l9 :l1', 'party_get_attached_to :l13 :l4',
        'assign :l14 0', 'try_begin', 'ge :l9 0', 'eq :l9 :l13', 'assign :l14 1', ELSE, f'!ge :l8 {O.OP_ARRIVE}', 'assign :l14 1', 'end_try',
        'try_begin', 'eq :l14 1', 'try_begin', '!ge :l9 0', 'party_set_ai_behavior :l1 0', 'party_set_ai_initiative :l1 100', 'end_try', *done('od_arrive'),
        ELSE, 'call_script omcs_release :l1', *go(BH_TRAVEL, ':l4', 0), 'end_try',
        ELSE, f'eq :l3 {C.CMD_IDLE}', 'party_get_attached_to :l9 :l1', 'party_set_ai_behavior :l1 0', 'try_begin', '!ge :l9 0', 'party_set_ai_initiative :l1 100', 'end_try',
        ELSE, f'eq :l3 {C.CMD_RETREAT}', 'call_script omcs_refuge :l1', 'assign :l8 reg0', 'store_distance_to_party_from_party :l10 :l1 :l8', 'party_get_attached_to :l9 :l1', 'assign :l11 0', 'try_begin', 'eq :l9 :l8', 'assign :l11 1', ELSE, f'!ge :l10 {O.OP_ARRIVE}', 'assign :l11 1', 'end_try',
        'try_begin', 'eq :l11 1', 'call_script omcs_enter :l1 :l8', *done('od_safe'), ELSE, 'call_script omcs_release :l1', *go(BH_TRAVEL, ':l8', 0), 'end_try', 'end_try']
    # 세력 맞추기(7-5절): 국가 상태가 바뀌면 영주가 아닌 군대의 세력을 바꾼다. 목표는 뒤이은 omcs_order_run이 다시 본다 <지휘관> <파티>
    B['omcs_fac_sync'] = ['store_script_param :l0 1', 'store_script_param :l1 2', 'call_script omcs_mode', 'assign :l2 reg1', 'store_faction_of_party :l3 :l1', 'try_begin', '!eq :l2 :l3', 'party_set_faction :l1 :l2', *A.cmd_of(':l0', ':l4'), *fset(S1, ':l4', M.C_FAC, ':l2'), 'end_try']
    # <지휘관> → s3 명령, s5 목표
    B['omcs_order_name'] = ['store_script_param_1 :l0', *A.army_of(':l0', ':l1'), *fget(':l2', S2, ':l1', C.A_CMD), *fget(':l3', S2, ':l1', C.A_TARGET), 'str_store_string 3 qstr_omcs_oc_0', *A.disp(':l2', len(NAMES_CMD), lambda i: [f'str_store_string 3 qstr_omcs_oc_{i}']), 'str_store_string 5 qstr_omcs_od_none',
                            'try_begin', f'is_between :l2 {C.CMD_MOVE} {C.CMD_REGROUP + 1}', 'gt :l3 0', 'party_is_active :l3', 'str_store_party_name 5 :l3', 'end_try',
                            'try_begin', 'eq :l2 0', *fget(':l4', S2, ':l1', 20), *A.disp(':l4', 4, lambda k: [f'str_store_string 3 qstr_omcs_ai_s{k}']), *fget(':l5', S2, ':l1', 28), 'eq :l5 1', *fget(':l6', S2, ':l1', 14), 'gt :l6 0', 'party_is_active :l6', 'str_store_party_name 5 :l6', 'end_try',
                            # 작전 그룹의 군대: 그룹이 내린 명령과 개별 임무를 구분한다
                            *fget(':l7', S2, ':l1', C.A_GROUP), 'try_begin', 'gt :l2 0', 'call_script omcs_gr_on :l7', 'eq reg0 1', *fget(':l8', S2, ':l1', 35), 'try_begin', 'eq :l8 1', 'str_store_string 3 qstr_omcs_gx_mine', ELSE, 'str_store_string 3 qstr_omcs_gx_own', 'end_try', 'end_try']
    # 목표 고르기의 공성 안내 <지휘관> <거점> → reg1 우리 전투력(이 군대 포함), reg2 포위에 필요, reg3 강습에 필요
    B['omcs_od_siege'] = ['store_script_param :l0 1', 'store_script_param :l1 2', 'call_script omcs_army_ok :l0', 'assign :l2 reg1', 'assign :l3 0', 'assign :l4 0', 'assign :l5 0', 'try_begin', 'eq reg0 1', f'is_between :l1 {tc[0]} {O.VILLAGE_FROM}', 'store_faction_of_party :l6 :l2', 'call_script omcs_sg_att :l1 :l6', 'assign :l3 reg0', 'assign :l7 1',
                          *A.army_of(':l0', ':l8'), *fget(':l9', S2, ':l8', C.A_CMD), *fget(':l10', S2, ':l8', C.A_TARGET), 'try_begin', f'is_between :l9 {C.CMD_SIEGE} {C.CMD_JOIN + 1}', 'eq :l10 :l1', 'store_distance_to_party_from_party :l11 :l2 :l1', '!gt :l11 5', 'assign :l7 0', 'end_try', 'try_begin', 'eq :l7 1', 'call_script omcs_ai_power :l0 :l2', 'val_add :l3 reg0', 'end_try',
                          'call_script omcs_sg_def :l1', 'assign :l12 reg0', 'store_mul :l4 :l12 omcs_c_sg_need', 'val_div :l4 100', 'store_mul :l5 :l12 omcs_c_sg_assault', 'val_div :l5 100', 'end_try', 'assign reg1 :l3', 'assign reg2 :l4', 'assign reg3 :l5']
    # ---- 목표 목록: 가까운 순서로 최대 60개
    B['omcs_od_add'] = ['store_script_param :l0 1', 'store_script_param :l1 2', f'troop_get_slot :l2 {S3} {OD_N}', 'assign :l3 1',
                        'try_begin', f'ge :l2 {OD_MAX}', *A.at(':l4', OD_KEY, OD_MAX - 1), 'ge :l1 :l4', 'assign :l3 0', 'end_try',
                        'try_begin', 'eq :l3 1', 'try_begin', f'!ge :l2 {OD_MAX}', 'val_add :l2 1', f'troop_set_slot {S3} {OD_N} :l2', 'end_try', 'store_sub :l5 :l2 1', 'assign :l6 0', 'assign :l10 :l5',
                        'try_for_range :l7 0 :l10', 'eq :l6 0', 'store_sub :l8 :l5 1', *A.at(':l9', OD_KEY, ':l8'), 'try_begin', 'gt :l9 :l1', *A.put(OD_KEY, ':l5', ':l9'), *A.at(':l9', OD_AT, ':l8'), *A.put(OD_AT, ':l5', ':l9'), 'assign :l5 :l8', ELSE, 'assign :l6 1', 'end_try', 'end_try',
                        *A.put(OD_KEY, ':l5', ':l1'), *A.put(OD_AT, ':l5', ':l0'), 'end_try']
    B['omcs_od_list'] = [
        'store_script_param_1 :l0', f'troop_set_slot {S3} {OD_N} 0', 'call_script omcs_army_ok :l0', 'try_begin', 'eq reg0 1', 'assign :l1 reg1', 'store_faction_of_party :l2 :l1',
        'try_begin', f'is_between omcs_od_cmd {C.CMD_MOVE} {C.CMD_DEFEND + 1}',
        f'try_for_range :l3 {tc[0]} {tc[1]}', 'assign :l4 3', 'try_begin', f'!ge :l3 {CASTLE_FROM}', 'assign :l4 1', ELSE, f'!ge :l3 {O.VILLAGE_FROM}', 'assign :l4 2', 'end_try',
        'assign :l5 1', 'try_begin', 'gt omcs_od_kind 0', '!eq omcs_od_kind :l4', 'assign :l5 0', 'end_try',
        # 소유 필터(OSO_22): :l13 2 내 영지, 1 우리 나라(군대 세력), 0 다른 나라
        f'troop_get_slot :l12 {S3} {OD_OWN}', 'assign :l13 0', 'try_begin', f'party_slot_eq :l3 {O.LORD_SLOT} trp_player', 'assign :l13 2', ELSE, 'store_faction_of_party :l6 :l3', 'eq :l6 :l2', 'assign :l13 1', 'end_try',
        'try_begin', 'eq :l12 1', '!ge :l13 1', 'assign :l5 0', ELSE, 'eq :l12 2', '!eq :l13 2', 'assign :l5 0', ELSE, 'eq :l12 3', '!eq :l13 0', 'assign :l5 0', 'end_try',
        'try_begin', f'eq omcs_od_cmd {C.CMD_DEFEND}', 'store_faction_of_party :l6 :l3', '!eq :l6 :l2', 'store_relation :l7 :l2 :l6', '!ge :l7 1', 'assign :l5 0', 'end_try',
        'eq :l5 1', 'store_distance_to_party_from_party :l8 :l1 :l3', 'call_script omcs_od_add :l3 :l8', 'end_try',
        ELSE, f'is_between omcs_od_cmd {C.CMD_SIEGE} {C.CMD_JOIN + 1}', f'try_for_range :l3 {tc[0]} {O.VILLAGE_FROM}', 'call_script omcs_sg_ok :l1 omcs_od_cmd :l3', 'eq reg0 1', 'store_distance_to_party_from_party :l8 :l1 :l3', 'call_script omcs_od_add :l3 :l8', 'end_try',
        ELSE, 'try_for_parties :l3', 'gt :l3 p_parties_end', '!eq :l3 :l1', f'!is_between :l3 {tc[0]} {tc[1]}', 'party_is_active :l3', 'party_get_num_companion_stacks :l9 :l3', 'gt :l9 0', 'store_faction_of_party :l6 :l3', 'store_relation :l7 :l2 :l6', 'assign :l5 0', 'store_distance_to_party_from_party :l8 :l1 :l3', 'party_get_attached_to :l10 :l3',
        'try_begin', f'eq omcs_od_cmd {C.CMD_ATTACK}', '!ge :l7 0', '!ge :l10 0', '!eq :l6 :l2', f'!gt :l8 {ATTACK_DIST}', 'party_get_template_id :l11 :l3', *[f'!eq :l11 {k}' for k in OWN], 'assign :l5 1',
        ELSE, f'eq omcs_od_cmd {C.CMD_REGROUP}', 'eq :l6 :l2', 'try_begin', f'party_slot_eq :l3 0 {LORD_PARTY}', 'assign :l5 1', ELSE, 'party_get_template_id :l11 :l3', f'eq :l11 {C.PT}', 'assign :l5 1', 'end_try', 'end_try',
        'eq :l5 1', 'call_script omcs_od_add :l3 :l8', 'end_try', 'end_try', 'end_try', f'troop_get_slot reg0 {S3} {OD_N}']
    return B


NAMES = ['omcs_party_key', 'omcs_target_ok', 'omcs_order_stop', 'omcs_order_check', 'omcs_order_set', 'omcs_release', 'omcs_refuge', 'omcs_order_run', 'omcs_fac_sync', 'omcs_order_name', 'omcs_od_add', 'omcs_od_list']
TEXTS = [('od_lost', '{s1}: 명령 목표가 사라지거나 적이 아니게 되어 멈췄습니다.'), ('od_arrive', '{s1}: 목적지에 도착했습니다.'), ('od_safe', '{s1}: 안전한 거점으로 물러났습니다.'), ('od_none', '-'), *[(f'oc_{i}', s) for i, s in enumerate(NAMES_CMD)]]


def join_hook(ops, sym_of, asm):
    """플레이어 전투 참가: 원본은 영주 부대만 부른다. 우리 군대도 같은 판정을 받게 한다(관계·거리·세력 조건은 원본 그대로)."""
    S = [sym_of(o) for o in ops]
    if S.count('assign :l16 0') != 1:
        raise A.PortError(f'{JOIN_SCRIPT} 구조')
    i = S.index('assign :l16 0')
    if S[i + 1] != 'try_begin' or S[i + 5:i + 7] != ['assign :l16 1', 'end_try']:
        raise A.PortError(f'{JOIN_SCRIPT} 구조: {S[i:i + 8]}')
    add = asm(['try_begin', 'party_get_template_id :l90 :l2', f'eq :l90 {C.PT}', 'assign :l16 1', 'end_try'], JOIN_SCRIPT)
    return ops[:i + 7] + add + ops[i + 7:]
