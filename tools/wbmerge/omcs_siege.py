"""OMCS 공성(P30): 영지 공략, 공성전 참여, 강습·해제·함락, 자율 공성. docs/omcs/OMCS_11_SIEGE.md.
포위는 원본 거점 칸을 쓴다: 54 포위 부대, 64 시작 시각, 35 상태(village_set_state 5). 함락·소유자·알림은 원본 처리."""
import oso_patch as O
import omcs_core as C
import omcs_cmd as M
import omcs_army as A

ELSE, S1, S2, S3, C0, SH = C.ELSE, C.S1, C.S2, C.S3, C.C0, C.SH
fget, fset = C.fget, C.fset
A_SELF, A_SGT = 33, 34                       # 군대 칸: 자율로 나선 공성(1), 강습을 시작한 시각
SG, AT, ST = O.BESIEGED_SLOT, 64, 8          # 거점 칸 54·64, 파티 칸 8(강습 시작)
NEAR, HOLD, RETRY = 3, 5, 6                  # 포위를 시작하는 거리, 포위로 치는 거리(원본과 같음), 강습이 붙지 않으면 되돌리는 시간
WALL_T, WALL_C = 130, 150                    # 원본 자동 전투의 도시·성 수비 보정
CT_N, CT_P, CT_D, CT_J, CT_MAX, JOIN_REACH = 2000, 2001, 2101, 2201, 40, 40      # store_3 자율 공성 표: 수, 거점, 필요한 전투력, 참여 여부
PARAMS = [('sg_need', 150, 50, 1000, '포위를 시작할 전투력 (수비의 %)'), ('sg_assault', 200, 50, 1000, '강습할 전투력 (수비의 %)'), ('sg_hours', 24, 1, 240, '포위 뒤 강습까지 (시간)')]
VARS = [f'omcs_c_{k}' for k, *_ in PARAMS]
PAGE = len(C.RANKS) + 1


def params():
    return [(*p, PAGE) for p in PARAMS]


def scripts():
    B = {}; tc = C.CENTERS; at, put, army_of, cmd_of, disp = A.at, A.put, A.army_of, A.cmd_of, A.disp
    castle = 'p_castle_1'
    # <거점> → reg0 수비 전투력(주둔군과 안의 부대, 성벽 보정 포함), reg1 건강 인원
    B['omcs_sg_def'] = ['store_script_param_1 :l0', 'party_collect_attachments_to_party :l0 p_collective_enemy', 'call_script oso_op_power p_collective_enemy', 'assign :l1 reg0', f'assign :l2 {WALL_T}', 'try_begin', f'ge :l0 {castle}', f'assign :l2 {WALL_C}', 'end_try',
                        'val_mul :l1 :l2', 'val_div :l1 100', 'val_max :l1 1', 'assign :l3 0', 'party_get_num_companion_stacks :l4 p_collective_enemy', 'try_for_range :l5 0 :l4', 'party_stack_get_size :l6 p_collective_enemy :l5', 'party_stack_get_num_wounded :l7 p_collective_enemy :l5', 'val_add :l3 :l6', 'val_sub :l3 :l7', 'end_try', 'assign reg0 :l1', 'assign reg1 :l3']
    # <거점> <세력> → reg0 그 거점에 붙어 있는 우리 편 전투력(명령을 받은 우리 군대 + 포위 중인 영주 + 포위한 플레이어)
    B['omcs_sg_att'] = ['store_script_param :l0 1', 'store_script_param :l1 2', 'assign :l2 0',
                        f'try_for_range :l3 0 {C.N_CMD}', *army_of(':l3', ':l4'), *fget(':l5', S2, ':l4', C.A_CMD), f'is_between :l5 {C.CMD_SIEGE} {C.CMD_JOIN + 1}', *fget(':l6', S2, ':l4', C.A_TARGET), 'eq :l6 :l0', *fget(':l7', S2, ':l4', C.A_PARTY), 'gt :l7 0', 'party_is_active :l7', 'party_get_attached_to :l8 :l7', '!ge :l8 0', 'store_faction_of_party :l9 :l7', 'eq :l9 :l1',
                        'store_distance_to_party_from_party :l10 :l7 :l0', f'!gt :l10 {HOLD}', 'call_script omcs_ai_power :l3 :l7', 'val_add :l2 reg0', 'end_try',
                        'try_for_parties :l7', 'gt :l7 p_parties_end', 'party_is_active :l7', 'party_slot_eq :l7 0 13', 'party_slot_eq :l7 4 1', 'party_slot_eq :l7 5 :l0', 'store_faction_of_party :l9 :l7', 'eq :l9 :l1', 'store_distance_to_party_from_party :l10 :l7 :l0', f'!gt :l10 {HOLD}',
                        'assign :l13 0', 'try_begin', 'party_get_num_companion_stacks :l11 :l7', 'gt :l11 0', 'party_stack_get_troop_id :l11 :l7 0', f'is_between :l11 {C0} {S1}', f'val_sub :l11 {C0}', *army_of(':l11', ':l12'), *fget(':l13', S2, ':l12', C.A_CMD), 'end_try', f'!is_between :l13 {C.CMD_SIEGE} {C.CMD_JOIN + 1}', 'call_script oso_op_power :l7', 'val_add :l2 reg0', 'end_try',
                        'try_begin', f'party_slot_eq :l0 {SG} p_main_party', 'store_distance_to_party_from_party :l10 p_main_party :l0', f'!gt :l10 {HOLD}', 'call_script oso_op_power p_main_party', 'val_add :l2 reg0', 'end_try', 'assign reg0 :l2']
    # <거점> <세력> → reg0 0 포위 없음, 1 우리 편이 포위, 2 남이 포위. reg1 포위 부대
    B['omcs_sg_who'] = ['store_script_param :l0 1', 'store_script_param :l1 2', f'party_get_slot :l2 :l0 {SG}', 'assign :l3 0', 'try_begin', 'ge :l2 0', 'party_is_active :l2', 'assign :l3 2', 'store_faction_of_party :l4 :l2',
                        'try_begin', 'eq :l2 p_main_party', 'assign :l3 1', ELSE, 'eq :l4 :l1', 'assign :l3 1', 'end_try', 'end_try', 'assign reg0 :l3', 'assign reg1 :l2']
    # 공성 명령을 내릴 수 있는 거점인가 <파티> <명령> <거점> → reg0 1
    B['omcs_sg_ok'] = ['store_script_param :l0 1', 'store_script_param :l1 2', 'store_script_param :l2 3', 'assign :l3 0', 'try_begin', f'is_between :l2 {tc[0]} {O.VILLAGE_FROM}', 'store_faction_of_party :l4 :l0', 'store_faction_of_party :l5 :l2', '!eq :l4 :l5', 'store_relation :l6 :l4 :l5', '!ge :l6 0', 'call_script omcs_sg_who :l2 :l4', 'assign :l7 reg0',
                       'try_begin', f'eq :l1 {C.CMD_SIEGE}', '!eq :l7 2', 'assign :l3 1', ELSE, f'eq :l1 {C.CMD_JOIN}', 'eq :l7 1', 'assign :l3 1', 'end_try', 'end_try', 'assign reg0 :l3']
    # 공성에서 손을 뗀다 <파티> <하던 명령> <거점>: 포위 부대였으면 같은 거점의 다른 우리 군대에 넘기거나 푼다
    B['omcs_sg_off'] = ['store_script_param :l0 1', 'store_script_param :l1 2', 'store_script_param :l2 3', 'try_begin', f'is_between :l1 {C.CMD_SIEGE} {C.CMD_JOIN + 1}', f'is_between :l2 {tc[0]} {O.VILLAGE_FROM}', 'try_begin', 'gt :l0 0', 'party_is_active :l0', f'party_set_slot :l0 {ST} 0', 'party_set_slot :l0 4 0', 'party_set_slot :l0 5 0', 'party_set_flags :l0 65536 0', 'end_try',
                        'try_begin', 'gt :l0 0', f'party_slot_eq :l2 {SG} :l0', 'store_faction_of_party :l3 :l0', 'assign :l4 -1',
                        f'try_for_range :l5 0 {C.N_CMD}', '!ge :l4 0', *army_of(':l5', ':l6'), *fget(':l7', S2, ':l6', C.A_CMD), f'is_between :l7 {C.CMD_SIEGE} {C.CMD_JOIN + 1}', *fget(':l8', S2, ':l6', C.A_TARGET), 'eq :l8 :l2', *fget(':l9', S2, ':l6', C.A_PARTY), 'gt :l9 0', '!eq :l9 :l0', 'party_is_active :l9', 'party_get_attached_to :l12 :l9', '!ge :l12 0', 'store_faction_of_party :l10 :l9', 'eq :l10 :l3', 'store_distance_to_party_from_party :l11 :l9 :l2', f'!gt :l11 {HOLD}', 'assign :l4 :l9', 'end_try',
                        'try_begin', 'gt :l4 0', f'party_set_slot :l2 {SG} :l4', ELSE, 'call_script lift_siege :l2 1', 'end_try', 'end_try', 'end_try']
    hold = ['party_set_ai_behavior :l1 0', 'party_set_ai_initiative :l1 0']
    mark = ['party_set_slot :l1 4 1', 'party_set_slot :l1 5 :l4']
    st = lambda v: fset(S2, ':l2', C.A_STATE, v)  # noqa: E731
    say = lambda q, col: ['str_store_troop_name 1 :l6', 'str_store_party_name 2 :l4', f'display_message qstr_omcs_{q} {col}']  # noqa: E731
    strike = ['party_set_ai_behavior :l1 4', 'party_set_ai_object :l1 :l4', 'party_set_ai_initiative :l1 0', 'party_set_flags :l1 65536 1', f'party_set_slot :l1 {ST} 1', *fset(S2, ':l2', A_SGT, ':l20')]
    # 공성 명령 실행 <지휘관> <파티> (1시간마다, 명령을 내린 때. 전투 중에는 부르지 않는다)
    B['omcs_sg_run'] = [
        'store_script_param :l0 1', 'store_script_param :l1 2', *army_of(':l0', ':l2'), *fget(':l3', S2, ':l2', C.A_CMD), *fget(':l4', S2, ':l2', C.A_TARGET), *fget(':l5', S2, ':l2', A_SELF), f'store_add :l6 {C0} :l0', 'store_faction_of_party :l7 :l1', 'store_faction_of_party :l8 :l4', *fget(':l9', S2, ':l2', C.A_STATE), 'store_current_hours :l20',
        'call_script omcs_mode', 'assign :l10 reg0', 'assign :l11 1', 'try_begin', f'eq :l3 {C.CMD_SIEGE}', f'!eq :l10 {C.MODE_KING}', 'assign :l11 0', ELSE, f'gt :l10 {C.MODE_VASSAL}', 'assign :l11 0', 'end_try',
        # 함락: 포위나 강습에 붙어 있었으면 공로
        'try_begin', 'eq :l7 :l8', 'try_begin', 'is_between :l9 6 8', *cmd_of(':l0', ':l12'), *fget(':l13', S1, ':l12', M.C_SIEGE), 'val_add :l13 1', *fset(S1, ':l12', M.C_SIEGE, ':l13'), 'call_script omcs_loyal :l0 1', *say('sg_won', A.MG), 'end_try', 'call_script omcs_order_stop :l0',
        ELSE, 'eq :l11 0', 'call_script omcs_order_stop :l0', 'str_store_troop_name 1 :l6', f'display_message qstr_omcs_od_lost {A.RD}',
        ELSE, 'call_script omcs_release :l1', 'store_distance_to_party_from_party :l14 :l1 :l4', 'call_script omcs_sg_who :l4 :l7', 'assign :l15 reg0', 'assign :l16 reg1',
        # 포위가 풀렸거나 남의 포위가 됐으면 참여는 끝
        'try_begin', f'eq :l3 {C.CMD_JOIN}', '!eq :l15 1', *say('sg_end', A.RD), 'call_script omcs_order_stop :l0',
        # 가까이 갈 때까지 이동. 이미 포위하고 있으면 거리 5까지 그대로
        ELSE, 'assign :l17 %d' % (NEAR - 1), 'try_begin', 'is_between :l9 6 8', f'assign :l17 {HOLD}', 'end_try', 'gt :l14 :l17', 'party_set_ai_behavior :l1 1', 'party_set_ai_object :l1 :l4', 'party_set_ai_initiative :l1 0', f'party_set_slot :l1 {ST} 0', 'party_set_flags :l1 65536 0', *st('2'),
        # 남이 포위한 곳은 기다림
        ELSE, 'eq :l15 2', *hold, *st('2'),
        ELSE, 'call_script omcs_sg_def :l4', 'assign :l18 reg0', 'call_script omcs_sg_att :l4 :l7', 'assign :l19 reg0', 'store_mul :l21 :l19 100', 'store_mul :l22 :l18 omcs_c_sg_need',
        'try_begin', 'eq :l15 0',
        # 포위 시작(영지 공략만 여기에 온다)
        'try_begin', 'ge :l21 :l22', f'party_set_slot :l4 {SG} :l1', f'party_set_slot :l4 {AT} :l20', 'call_script village_set_state :l4 5', *mark, f'party_set_slot :l1 {ST} 0', *hold, *st('6'), *say('sg_begin', A.MG),
        ELSE, 'eq :l5 1', 'call_script omcs_order_stop :l0',
        ELSE, *hold, *st('2'), *fget(':l23', S2, ':l2', C.A_RADIUS), 'try_begin', 'eq :l23 0', *fset(S2, ':l2', C.A_RADIUS, '1'), 'assign reg1 :l19', 'store_div reg2 :l22 100', *say('sg_wait', A.RD), 'end_try', 'end_try',
        # 포위 중
        ELSE, *mark, 'assign :l24 6', 'try_begin', f'eq :l3 {C.CMD_JOIN}', 'assign :l24 7', 'end_try', *st(':l24'), *fget(':l25', S2, ':l2', A_SGT), f'val_add :l25 {RETRY}',
        'try_begin', f'party_slot_eq :l1 {ST} 1', '!ge :l20 :l25', ELSE,
        # 강습이 붙지 않았거나 물리쳐졌으면 처음부터
        'try_begin', f'party_slot_eq :l1 {ST} 1', f'party_set_slot :l1 {ST} 0', 'party_set_flags :l1 65536 0', *hold, 'try_begin', 'eq :l16 :l1', f'party_set_slot :l4 {AT} :l20', 'end_try', 'end_try',
        'try_begin', 'eq :l16 :l1', f'party_get_slot :l26 :l4 {AT}', 'val_add :l26 omcs_c_sg_hours', 'store_mul :l27 :l18 omcs_c_sg_assault', 'store_mul :l28 :l21 2',
        'try_begin', '!ge :l28 :l22', *say('sg_lift', A.RD), 'call_script omcs_loyal :l0 9', 'call_script omcs_order_stop :l0',
        ELSE, 'ge :l20 :l26', 'ge :l21 :l27', *strike, *say('sg_go', A.MG), ELSE, *hold, 'end_try',
        # 다른 부대가 이끄는 포위: 그 부대가 강습하면 함께(플레이어의 강습은 전투 참가가 부른다)
        ELSE, 'assign :l29 0', 'try_begin', '!eq :l16 p_main_party', 'party_get_battle_opponent :l30 :l16', 'try_begin', f'party_slot_eq :l16 {ST} 1', 'assign :l29 1', ELSE, 'eq :l30 :l4', 'assign :l29 1', 'end_try', 'end_try',
        'try_begin', 'eq :l29 1', *strike, ELSE, *hold, 'end_try', 'end_try', 'end_try', 'end_try', 'end_try', 'end_try']
    # 자율 공성 표(1시간마다): 요새에서 한계 거리 안의 적 도시·성
    B['omcs_sg_scan'] = ['call_script omcs_mode', 'assign :l0 reg0', 'assign :l1 reg1', f'troop_set_slot {S3} {CT_N} 0', 'assign :l2 0', 'assign :l3 0', f'try_for_range :l4 0 {C.N_CMD}', *army_of(':l4', ':l5'), *fget(':l6', S2, ':l5', 20), 'is_between :l6 1 3', *fget(':l7', S2, ':l5', C.A_PARTY), 'gt :l7 0', *fget(':l8', S2, ':l5', C.A_CMD), 'eq :l8 0', 'assign :l2 1', 'try_begin', 'eq :l6 1', 'assign :l3 1', 'end_try', 'end_try',
                         'try_begin', 'eq :l2 1', f'!gt :l0 {C.MODE_VASSAL}', f'try_for_range :l9 {tc[0]} {O.VILLAGE_FROM}', f'troop_get_slot :l10 {S3} {CT_N}', f'!ge :l10 {CT_MAX}', 'store_faction_of_party :l11 :l9', '!eq :l11 :l1', 'store_relation :l12 :l1 :l11', '!ge :l12 0', f'store_distance_to_party_from_party :l13 :l9 {SH}', '!gt :l13 omcs_c_ai_leash',
                         'call_script omcs_sg_who :l9 :l1', 'assign :l14 reg0', '!eq :l14 2', 'assign :l15 0', 'try_begin', 'eq :l14 0', f'eq :l0 {C.MODE_KING}', 'eq :l3 1', 'assign :l15 1', ELSE, 'eq :l14 1', 'assign :l15 1', 'end_try', 'eq :l15 1',
                         'assign :l16 0', 'try_begin', 'eq :l14 0', 'call_script omcs_sg_def :l9', 'store_mul :l16 reg0 omcs_c_sg_assault', 'val_div :l16 100', 'end_try', *put(CT_P, ':l10', ':l9'), *put(CT_D, ':l10', ':l16'), *put(CT_J, ':l10', ':l14'), 'val_add :l10 1', f'troop_set_slot {S3} {CT_N} :l10', 'end_try', 'end_try']
    # 자율 공성 <지휘관> <파티> <전투력> → reg0 1 나섰음. 공격적 = 공략과 참여, 균형형 = 참여만
    B['omcs_sg_auto'] = ['store_script_param :l0 1', 'store_script_param :l1 2', 'store_script_param :l2 3', 'assign :l3 -1', 'assign :l4 1000000', 'assign :l5 0', *army_of(':l0', ':l6'), *fget(':l7', S2, ':l6', 20),
                         'try_begin', 'is_between :l7 1 3', f'troop_get_slot :l8 {S3} {CT_N}', 'try_for_range :l9 0 :l8', *at(':l10', CT_P, ':l9'), *at(':l11', CT_D, ':l9'), *at(':l12', CT_J, ':l9'), 'store_distance_to_party_from_party :l13 :l1 :l10', 'assign :l14 0',
                         'try_begin', 'eq :l12 1', f'!gt :l13 {JOIN_REACH}', 'assign :l14 1', ELSE, 'eq :l12 0', 'eq :l7 1', 'ge :l2 :l11', 'assign :l14 1', 'end_try', 'eq :l14 1', '!ge :l13 :l4', 'assign :l4 :l13', 'assign :l3 :l10', 'assign :l5 :l12', 'end_try', 'end_try',
                         'assign :l15 0', 'try_begin', 'gt :l3 0', f'assign :l16 {C.CMD_SIEGE}', 'try_begin', 'eq :l5 1', f'assign :l16 {C.CMD_JOIN}', 'end_try', 'call_script omcs_order_set :l0 :l16 :l3 0', 'try_begin', 'eq reg0 0', *fset(S2, ':l6', A_SELF, '1'), f'store_add :l17 {C0} :l0', 'str_store_troop_name 1 :l17', 'str_store_party_name 2 :l3', f'display_message qstr_omcs_sg_auto {A.MG}', 'assign :l15 1', 'end_try', 'end_try', 'assign reg0 :l15']
    # 명령을 바꾸거나 거둘 때의 검사: 공성 중이라도 강습(전투) 전이면 된다 <지휘관> → reg0 omcs_cmd_check와 같음
    B['omcs_sg_check'] = ['store_script_param_1 :l0', 'call_script omcs_cmd_check :l0', 'assign :l1 reg0', 'try_begin', 'eq :l1 2', 'call_script omcs_army_ok :l0', 'assign :l2 reg1', 'eq reg0 1', 'call_script omcs_sg_battle :l2', '!gt reg0 0', 'assign :l1 0',
                            # 영주에게도 명령할 수 있다(P32)
                            ELSE, 'eq :l1 4', 'call_script omcs_army_ok :l0', 'assign :l2 reg1', 'eq reg0 1', 'call_script omcs_sg_battle :l2', 'assign :l1 2', '!gt reg0 0', 'assign :l1 0', 'end_try', 'assign reg0 :l1']
    # <파티> → reg0 전투 상대(없으면 0 이하). 함락·평화로 적이 아니게 된 거점은 전투로 치지 않는다: 공격 행동이 남은 동안 엔진이 그 거점을 상대로 계속 돌려준다(게임 내)
    B['omcs_sg_battle'] = ['store_script_param_1 :l0', 'party_get_battle_opponent :l1 :l0', 'try_begin', f'is_between :l1 {tc[0]} {tc[1]}', 'store_faction_of_party :l2 :l0', 'store_faction_of_party :l3 :l1', 'assign :l4 0', 'try_begin', 'eq :l2 :l3', 'assign :l4 1', ELSE, 'store_relation :l5 :l2 :l3', 'ge :l5 0', 'assign :l4 1', 'end_try', 'eq :l4 1', 'assign :l1 -1', 'end_try', 'assign reg0 :l1']
    return B


NAMES = ['omcs_sg_def', 'omcs_sg_att', 'omcs_sg_who', 'omcs_sg_ok', 'omcs_sg_off', 'omcs_sg_run', 'omcs_sg_scan', 'omcs_sg_auto', 'omcs_sg_check', 'omcs_sg_battle']
TEXTS = [('sg_won', '{s1}: {s2} 함락에 공을 세웠습니다.'), ('sg_begin', '{s1}: {s2}의 포위를 시작했습니다.'), ('sg_wait', '{s1}: {s2} 앞에서 기다립니다. (전투력 {reg1}, 포위에 필요 {reg2})'), ('sg_go', '{s1}: {s2}에 강습을 시작합니다.'), ('sg_lift', '{s1}: 승산이 없어 {s2}의 포위를 풉니다.'), ('sg_end', '{s1}: {s2}의 공성전이 끝났습니다.'), ('sg_auto', '{s1}: {s2} 공성에 나섭니다.'),
         ('cfg_siege', '공성과 작전 그룹')]
