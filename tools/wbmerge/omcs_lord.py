"""OMCS 영주(P32): 임명·해임, 영지 배정·회수, 원본 AI와의 우선순위, 원본이 만든 새 부대 잇기, 화면. docs/omcs/OMCS_12_LORDS.md."""
import oso_patch as O
import omcs_core as C
import omcs_cmd as M
import omcs_army as A
from pf_hooks import wrap_locals

ELSE, S1, S2, S3, C0, SH, PSF = C.ELSE, C.S1, C.S2, C.S3, C.C0, C.SH, C.PSF
fget, fset = C.fget, C.fset
HERO_PT = 'pt_kingdom_hero_party'
FD_N, FD, FD_MAX = 2300, 2301, 200           # store_3: 영지 목록 수와 거점
LD_N, LD = 2510, 2511                        # store_3: 영주 화면의 지휘관 목록
VARS = ['omcs_ld_page', 'omcs_ld_sel', 'omcs_ld_back', 'omcs_ld_flt']
WHY = {1: '지금은 요새에서만 할 수 있습니다.', 2: '독립 왕국의 국왕일 때만 할 수 있습니다.', 3: '포로인 지휘관은 임명할 수 없습니다.', 4: '군대를 먼저 편성해야 임명할 수 있습니다.', 5: '전투나 공성 중에는 할 수 없습니다.', 6: '이미 영주입니다.', 7: '임명할 수 없는 지휘관입니다.',
       10: '영주로 임명한 뒤에 영지를 줄 수 있습니다.', 11: '지금은 줄 수 없는 영지입니다.', 12: '회수할 영지를 고르십시오.', 13: '배정할 영지를 고르십시오.', 14: '포위나 약탈 중인 영지는 바꿀 수 없습니다.'}
HOOKS = ['party_set_ai_state', 'process_hero_ai', 'change_troop_faction', 'hire_men_to_kingdom_hero_party']


def scripts():
    B = {}; tc = C.CENTERS; army_of, cmd_of, at, put = A.army_of, A.cmd_of, A.at, A.put
    # 임명 검사 <지휘관> → reg0 사유(0 가능)
    B['omcs_ld_check'] = ['store_script_param_1 :l0', 'assign :l1 0', 'call_script omcs_avail', 'assign :l2 reg0', 'call_script omcs_mode', 'assign :l3 reg0', *cmd_of(':l0', ':l4'), *fget(':l5', S1, ':l4', C.C_STATE), *fget(':l6', S1, ':l4', C.C_LORD), f'store_add :l7 {C0} :l0', 'call_script omcs_army_ok :l0', 'assign :l8 reg0', 'assign :l9 reg1', *army_of(':l0', ':l10'), *fget(':l11', S2, ':l10', C.A_STATE),
                          'try_begin', '!eq :l2 0', 'assign :l1 1', ELSE, '!eq omcs_remote 0', 'assign :l1 1', ELSE, f'!eq :l3 {C.MODE_KING}', 'assign :l1 2', ELSE, f'!is_between :l5 1 {C.CS_RETIRE}', 'assign :l1 7', ELSE, 'eq :l6 1', 'assign :l1 6', ELSE, 'troop_slot_ge :l7 8 0', 'assign :l1 3', ELSE, f'eq :l5 {C.CS_PRISONER}', 'assign :l1 3', ELSE, 'eq :l8 0', 'assign :l1 4',
                          ELSE, 'call_script omcs_sg_battle :l9', 'gt reg0 0', 'assign :l1 5', ELSE, 'is_between :l11 6 8', 'assign :l1 5', 'end_try', 'assign reg0 :l1']
    # 임명 <지휘관> → reg0 사유. 군대는 그대로 영주 부대가 되고 지휘관 기록은 남는다
    B['omcs_ld_appoint'] = ['store_script_param_1 :l0', 'call_script omcs_ld_check :l0', 'assign :l1 reg0', 'try_begin', 'eq :l1 0', f'store_add :l2 {C0} :l0', *cmd_of(':l0', ':l3'), *army_of(':l0', ':l4'), *fset(S2, ':l4', 35, '0'), 'call_script omcs_order_clear :l0', 'call_script omcs_army_ok :l0', 'assign :l5 reg1', 'store_current_hours :l6',
                            f'troop_set_faction :l2 {PSF}', 'troop_set_slot :l2 2 2', 'troop_set_slot :l2 8 -1', 'troop_set_slot :l2 10 :l5', 'troop_set_slot :l2 28 1', 'troop_set_slot :l2 154 -1', 'troop_set_slot :l2 55 0', 'troop_set_slot :l2 52 3',
                            # 명성·재산, 깃발은 플레이어와 같게(A123), 문화는 왕국의 것
                            'store_character_level :l7 :l2', 'val_mul :l7 25', 'val_max :l7 1000', 'troop_set_slot :l2 7 :l7', *fget(':l8', S1, ':l3', C.C_RANK), 'val_mul :l8 2500', 'val_add :l8 2500', 'troop_set_slot :l2 11 :l8', 'troop_get_slot :l9 trp_player 13', 'troop_set_slot :l2 13 :l9', f'faction_get_slot :l10 {PSF} 10', 'troop_set_slot :l2 14 :l10',
                            *fset(S1, ':l3', C.C_LORD, '1'), *fset(S2, ':l4', C.A_FLAG, '0'), 'call_script omcs_release :l5', f'party_set_faction :l5 {PSF}', 'party_set_slot :l5 0 13', *[f'party_set_slot :l5 {k} :l6' for k in range(68, 72)], 'party_set_slot :l5 30 -1', 'party_set_slot :l5 4 -1', 'party_set_slot :l5 5 -1', 'party_set_slot :l5 8 0',
                            f'call_script troop_set_title_according_to_faction :l2 {PSF}', 'call_script update_troop_notes :l2', 'call_script calculate_troop_ai :l2', A.log('cmd_lord', ':l2', 1, 0), 'str_store_troop_name 1 :l2', f'display_message qstr_omcs_ld_done {O.NOTE_NEWS}', 'end_try', 'assign reg0 :l1']
    # 해임 검사·실행 <지휘관> → reg0 사유. 영지는 플레이어에게, 군대는 지휘관 군대로
    B['omcs_ld_free'] = ['store_script_param_1 :l0', 'assign :l1 0', 'call_script omcs_avail', 'assign :l2 reg0', *cmd_of(':l0', ':l3'), *fget(':l4', S1, ':l3', C.C_LORD), 'call_script omcs_army_ok :l0', 'assign :l5 reg0', 'assign :l6 reg1', 'try_begin', '!eq :l2 0', 'assign :l1 1', ELSE, '!eq omcs_remote 0', 'assign :l1 1', ELSE, '!eq :l4 1', 'assign :l1 7', ELSE, 'eq :l5 1', 'call_script omcs_sg_battle :l6', 'gt reg0 0', 'assign :l1 5', 'end_try', 'assign reg0 :l1']
    B['omcs_ld_dismiss'] = ['store_script_param_1 :l0', 'call_script omcs_ld_free :l0', 'assign :l1 reg0', 'try_begin', 'eq :l1 0', 'call_script omcs_lord_release :l0', 'end_try', 'assign reg0 :l1']
    # 해임 마무리 <지휘관>(omcs_lord_release 끝에서): 원수·지지, 이름, 원본이 만든 부대면 지휘관 군대 파티로 바꾼다
    B['omcs_ld_end'] = ['store_script_param_1 :l0', f'store_add :l1 {C0} :l0', *army_of(':l0', ':l2'), 'troop_set_slot :l1 154 -1', 'troop_set_slot :l1 55 0', 'call_script omcs_army_ok :l0', 'assign :l3 reg0', 'assign :l4 reg1',
                        f'try_for_range :l5 {PSF} fac_kingdoms_end', 'faction_slot_eq :l5 8 :l1', 'try_begin', 'eq :l3 1', 'party_set_marshall :l4 0', 'end_try', 'faction_set_slot :l5 8 -1', 'end_try',
                        'str_store_troop_name_plural 1 :l1', 'troop_set_name :l1 1',
                        'call_script omcs_ld_conv :l0', 'call_script omcs_army_ok :l0', 'assign :l4 reg1',
                        'try_begin', 'eq :l3 1', 'party_set_slot :l4 4 0', 'party_set_slot :l4 5 0', 'party_set_slot :l4 8 0', 'party_set_flags :l4 65536 0', 'party_set_ai_behavior :l4 0', 'party_set_ai_initiative :l4 100', *fset(S2, ':l2', C.A_FLAG, '0'), 'end_try', 'call_script omcs_army_name :l0', 'call_script omcs_banner_all', 'str_store_troop_name 1 :l1', f'display_message qstr_omcs_ld_off {A.MG}']
    # 영주가 아닌 지휘관의 부대가 원본이 만든 것이면 지휘관 군대 파티로 옮긴다 <지휘관>. 전투 중이면 다음에
    B['omcs_ld_conv'] = ['store_script_param_1 :l0', f'store_add :l1 {C0} :l0', *army_of(':l0', ':l2'), 'call_script omcs_army_ok :l0', 'assign :l3 reg0', 'assign :l4 reg1',
                         'try_begin', 'eq :l3 1', 'party_get_template_id :l6 :l4', f'!eq :l6 {C.PT}', 'call_script omcs_sg_battle :l4', '!gt reg0 0', 'set_spawn_radius 0', f'spawn_around_party :l4 {C.PT}', 'assign :l7 reg0', 'party_clear :l7', 'call_script omcs_mode', 'party_set_faction :l7 reg1', 'party_set_slot :l7 0 0', f'party_set_slot :l7 {O.LORD_SLOT} -1', 'party_get_attached_to :l8 :l4',
                         # 지휘관을 선두로, 다른 영웅, 병력·포로(부상 그대로). 잡힌 영웅은 잡은 부대 번호도 바꾼다
                         'party_add_leader :l7 :l1', 'party_remove_members :l4 :l1 1', 'party_get_num_companion_stacks :l9 :l4', 'try_for_range :l11 0 :l9', 'store_sub :l10 :l9 :l11', 'val_sub :l10 1', 'party_stack_get_troop_id :l12 :l4 :l10', 'troop_is_hero :l12', 'party_remove_members :l4 :l12 1', 'party_add_members :l7 :l12 1', 'try_begin', 'troop_slot_eq :l12 10 :l4', 'troop_set_slot :l12 10 :l7', 'end_try', 'end_try',
                         'call_script oso_xfer_all :l4 :l7', 'party_get_num_prisoner_stacks :l9 :l7', 'try_for_range :l10 0 :l9', 'party_prisoner_stack_get_troop_id :l12 :l7 :l10', 'troop_is_hero :l12', 'troop_set_slot :l12 8 :l7', 'end_try', 'party_clear :l4', 'remove_party :l4',
                         'store_current_hours :l14', f'party_set_slot :l7 {C.BORN_SLOT} :l14', *fset(S2, ':l2', C.A_PARTY, ':l7'), *fset(S2, ':l2', C.A_BORN, ':l14'), 'troop_set_slot :l1 10 :l7', 'party_set_ai_behavior :l7 0', 'try_begin', 'ge :l8 0', 'party_attach_to_party :l7 :l8', 'end_try', 'call_script omcs_army_name :l0', 'end_try']
    # 원본이 영주에게 만들어 준 새 부대를 기록에 잇는다 <지휘관> → reg0 1 이음
    B['omcs_ld_link'] = ['store_script_param_1 :l0', 'assign :l1 0', *cmd_of(':l0', ':l2'), *fget(':l3', S1, ':l2', C.C_LORD), f'store_add :l4 {C0} :l0', 'troop_get_slot :l5 :l4 10', 'call_script omcs_army_ok :l0', 'assign :l6 reg0',
                         'try_begin', 'eq :l3 0', 'eq :l6 1', 'call_script omcs_ld_conv :l0', ELSE, 'eq :l3 1', 'eq :l6 0', 'gt :l5 0', 'party_is_active :l5', 'party_get_template_id :l7 :l5', f'eq :l7 {HERO_PT}', 'party_get_num_companion_stacks :l8 :l5', 'gt :l8 0', 'party_stack_get_troop_id :l9 :l5 0', 'eq :l9 :l4',
                         *army_of(':l0', ':l10'), 'store_current_hours :l11', f'party_set_slot :l5 {C.BORN_SLOT} :l11', *fset(S2, ':l10', C.A_PARTY, ':l5'), *fset(S2, ':l10', C.A_BORN, ':l11'), *[x for k in (C.A_CMD, C.A_TARGET, C.A_STATE, C.A_FLAG) for x in fset(S2, ':l10', k, '0')], *fset(S1, ':l2', C.C_STATE, str(C.CS_ARMY)), 'assign :l1 1', 'end_try', 'assign reg0 :l1']
    # 왕국을 잃었나 → reg0 1(자유 용병 모드로 잠시 들어간 것은 아님)
    B['omcs_ld_lost'] = ['call_script omcs_mode', 'assign :l0 0', 'try_begin', f'!eq reg0 {C.MODE_KING}', '!eq freelancer_state 1', 'assign :l0 1', 'end_try', 'assign reg0 :l0']
    # 영지를 줄 수 있나 <지휘관> <거점> → reg0 1: 우리 왕국, 소유자가 플레이어·미배정·다른 지휘관 영주, 궁정·포위·약탈 아님
    B['omcs_ld_fief'] = ['store_script_param :l0 1', 'store_script_param :l1 2', 'assign :l2 0', 'try_begin', f'is_between :l1 {tc[0]} {tc[1]}', 'store_faction_of_party :l3 :l1', f'eq :l3 {PSF}', '!eq :l1 g_player_court', 'call_script omcs_ld_calm :l1', 'eq reg0 1', f'party_get_slot :l4 :l1 {O.LORD_SLOT}', f'store_add :l5 {C0} :l0', '!eq :l4 :l5',
                         'assign :l6 0', 'try_begin', 'eq :l4 trp_player', 'assign :l6 1', ELSE, '!ge :l4 0', 'assign :l6 1', ELSE, f'is_between :l4 {C0} {S1}', 'assign :l6 1', 'end_try', 'eq :l6 1', 'assign :l2 1', 'end_try', 'assign reg0 :l2']
    B['omcs_ld_calm'] = ['store_script_param_1 :l0', 'assign :l1 1', 'try_begin', f'party_slot_ge :l0 {O.BESIEGED_SLOT} 0', f'!ge :l0 {O.VILLAGE_FROM}', 'assign :l1 0', ELSE, f'ge :l0 {O.VILLAGE_FROM}', 'party_get_slot :l2 :l0 35', 'is_between :l2 1 3', 'assign :l1 0', 'end_try', 'assign reg0 :l1']
    # 영지 목록 <지휘관> <0 줄 수 있는 곳, 1 가진 곳> → reg0 수
    B['omcs_ld_list'] = ['store_script_param :l0 1', 'store_script_param :l1 2', 'assign :l2 0', f'store_add :l3 {C0} :l0', f'try_for_range :l4 {tc[0]} {tc[1]}', f'!ge :l2 {FD_MAX}', 'assign :l5 0', 'try_begin', 'eq :l1 1', 'try_begin', f'party_slot_eq :l4 {O.LORD_SLOT} :l3', 'assign :l5 1', 'end_try', ELSE, 'call_script omcs_ld_fief :l0 :l4', 'assign :l5 reg0', 'end_try', 'eq :l5 1', *put(FD, ':l2', ':l4'), 'val_add :l2 1', 'end_try', f'troop_set_slot {S3} {FD_N} :l2', 'assign reg0 :l2']
    # 배정 <지휘관> <거점> → reg0 사유. 원본 배정을 그대로 부른다
    B['omcs_ld_give'] = ['store_script_param :l0 1', 'store_script_param :l1 2', 'assign :l2 0', 'call_script omcs_avail', 'assign :l3 reg0', 'call_script omcs_mode', 'assign :l4 reg0', *cmd_of(':l0', ':l5'), *fget(':l6', S1, ':l5', C.C_LORD), 'call_script omcs_ld_fief :l0 :l1', 'assign :l7 reg0', f'store_add :l8 {C0} :l0',
                         'try_begin', '!eq :l3 0', 'assign :l2 1', ELSE, '!eq omcs_remote 0', 'assign :l2 1', ELSE, f'!eq :l4 {C.MODE_KING}', 'assign :l2 2', ELSE, '!eq :l6 1', 'assign :l2 10', ELSE, '!gt :l1 0', 'assign :l2 13', ELSE, 'eq :l7 0', 'assign :l2 11', ELSE, 'call_script give_center_to_lord :l1 :l8 0', 'try_begin', f'faction_slot_eq {PSF} 64 :l1', f'faction_set_slot {PSF} 64 -1', 'end_try', A.log('cmd_lord', ':l8', 2, 0), 'call_script omcs_loyal :l0 5', 'end_try', 'assign reg0 :l2']
    # 회수 <지휘관> <거점> → reg0 사유: 플레이어에게
    B['omcs_ld_take'] = ['store_script_param :l0 1', 'store_script_param :l1 2', 'assign :l2 0', 'call_script omcs_avail', 'assign :l3 reg0', 'call_script omcs_mode', 'assign :l4 reg0', f'store_add :l8 {C0} :l0', 'assign :l5 0', 'try_begin', f'is_between :l1 {tc[0]} {tc[1]}', f'party_slot_eq :l1 {O.LORD_SLOT} :l8', 'assign :l5 1', 'end_try', 'assign :l6 1', 'try_begin', 'eq :l5 1', 'call_script omcs_ld_calm :l1', 'assign :l6 reg0', 'end_try',
                         'try_begin', '!eq :l3 0', 'assign :l2 1', ELSE, '!eq omcs_remote 0', 'assign :l2 1', ELSE, f'!eq :l4 {C.MODE_KING}', 'assign :l2 2', ELSE, 'eq :l5 0', 'assign :l2 12', ELSE, 'eq :l6 0', 'assign :l2 14', ELSE, 'call_script omcs_center_back :l1', f'call_script troop_set_title_according_to_faction :l8 {PSF}', A.log('cmd_lord', ':l8', 3, 0), 'end_try', 'assign reg0 :l2']
    # 영주 화면 목록: omcs_ld_flt 0 전체, 1 영주, 2 임명할 수 있음 → reg0 수, reg1 영주 수, reg2 영지가 있는 영주 수, reg3 지휘관 수
    B['omcs_ld_rows'] = ['assign :l0 0', 'assign :l1 0', 'assign :l2 0', 'assign :l3 0', f'try_for_range :l4 0 {C.N_CMD}', *cmd_of(':l4', ':l5'), *fget(':l6', S1, ':l5', C.C_STATE), 'gt :l6 0', 'val_add :l3 1', *fget(':l7', S1, ':l5', C.C_LORD), 'call_script omcs_ld_fiefs :l4', 'assign :l8 reg0', 'try_begin', 'eq :l7 1', 'val_add :l1 1', 'try_begin', 'gt :l8 0', 'val_add :l2 1', 'end_try', 'end_try',
                         'assign :l9 1', 'try_begin', 'eq omcs_ld_flt 1', '!eq :l7 1', 'assign :l9 0', ELSE, 'eq omcs_ld_flt 2', 'call_script omcs_ld_check :l4', '!eq reg0 0', 'assign :l9 0', 'end_try', 'eq :l9 1', *put(LD, ':l0', ':l4'), 'val_add :l0 1', 'end_try', f'troop_set_slot {S3} {LD_N} :l0', 'assign reg0 :l0', 'assign reg1 :l1', 'assign reg2 :l2', 'assign reg3 :l3']
    B['omcs_ld_fiefs'] = ['store_script_param_1 :l0', f'store_add :l1 {C0} :l0', 'assign :l2 0', f'try_for_range :l3 {tc[0]} {tc[1]}', f'party_slot_eq :l3 {O.LORD_SLOT} :l1', 'val_add :l2 1', 'end_try', 'assign reg0 :l2']
    return B


def hook(name, ops, asm):
    """원본 스크립트 앞의 거름. 걸러지면 원본을 건너뛴다. 거름은 :l90~:l99를 쓴다: 원본이 그 번호를 쓰면 멈춘다(수정 지시서 5 OMCS-C06)."""
    wrap_locals(f'OMCS 영주 훅 {name}', ops)
    led = lambda p, d: [f'assign {d} -1', 'try_begin', f'gt {p} 0', f'party_is_active {p}', f'party_get_num_companion_stacks :l91 {p}', 'gt :l91 0', f'party_stack_get_troop_id :l92 {p} 0', f'is_between :l92 {C0} {S1}', f'store_sub {d} :l92 {C0}', 'end_try']  # noqa: E731
    idx = lambda t, d: [f'assign {d} -1', 'try_begin', f'is_between {t} {C0} {S1}', f'store_sub {d} {t} {C0}', 'end_try']  # noqa: E731
    cmd = lambda d: ['try_begin', f'ge {d} 0', f'store_mul :l94 {d} {C.AW}', f'val_add :l94 {C.AB + C.A_CMD}', f'troop_get_slot :l95 {S2} :l94', 'gt :l95 0', f'store_mul :l94 {d} {C.CW}', f'val_add :l94 {C.CB + C.C_LORD}', f'troop_slot_eq {S1} :l94 1', 'assign :l96 1', 'end_try']  # noqa: E731
    lord = lambda d: ['try_begin', f'ge {d} 0', f'store_mul :l94 {d} {C.CW}', f'val_add :l94 {C.CB + C.C_LORD}', f'troop_slot_eq {S1} :l94 1', 'assign :l96 1', 'end_try']  # noqa: E731
    pre = {'party_set_ai_state': ['store_script_param :l90 1', *led(':l90', ':l93'), *cmd(':l93')],           # 명령을 받은 영주는 원본 AI가 움직이지 않는다
           'process_hero_ai': ['store_script_param :l90 1', *idx(':l90', ':l93'), *cmd(':l93')],
           'change_troop_faction': ['store_script_param :l90 1', 'store_script_param :l97 2', *idx(':l90', ':l93'), *lord(':l93'), 'try_begin', f'eq :l97 {PSF}', 'assign :l96 0', 'end_try'],      # 망명·반역 없음(A118)
           # 병력을 깎지 않는다: 이상적 규모를 넘었거나 우리 목표 병력에 이른 부대
           'hire_men_to_kingdom_hero_party': ['store_script_param :l90 1', *idx(':l90', ':l93'), 'assign :l98 0', 'try_begin', 'ge :l93 0', 'troop_get_slot :l99 :l90 10', 'gt :l99 0', 'party_is_active :l99', 'call_script party_get_ideal_size :l99', 'assign :l97 reg0', f'store_mul :l94 :l93 {C.AW}', f'val_add :l94 {C.AB + A.A_TARGET_N}', f'troop_get_slot :l95 {S2} :l94', 'val_min :l97 :l95', 'party_get_num_companions :l98 :l99', 'ge :l98 :l97', 'assign :l96 1', 'end_try']}[name]
    return asm(['assign :l96 0', *pre, 'try_begin', 'eq :l96 0'], name) + ops + asm(['end_try'], name)


NAMES = ['omcs_ld_check', 'omcs_ld_appoint', 'omcs_ld_free', 'omcs_ld_dismiss', 'omcs_ld_end', 'omcs_ld_conv', 'omcs_ld_link', 'omcs_ld_lost', 'omcs_ld_fief', 'omcs_ld_calm', 'omcs_ld_list', 'omcs_ld_give', 'omcs_ld_take', 'omcs_ld_rows', 'omcs_ld_fiefs']
TEXTS = [('ld_done', '{s1}: 왕국의 영주로 임명했습니다.'), ('ld_off', '{s1}: 영주에서 물러나 지휘관으로 돌아왔습니다.')]

# ---- 화면
LORDS, LORD, FIEF = 'prsnt_omcs_lords', 'prsnt_omcs_lord', 'prsnt_omcs_fief'
NEW_PRSNT = [LORDS, LORD, FIEF]
UL, UO, UF, ROWS = 1600, 1630, 1660, 10
CF_APPOINT, CF_DISMISS, CF_TAKE, CF_GIVE = 31, 32, 33, 34
FLT = ['전체', '영주', '임명할 수 있음']
KINDS = ['도시', '성', '마을']
UTEXTS = [('ld_title', '영주 관리'), ('ld_nation', '국가: {s1}'), ('ld_n', '기사단 지휘관 {reg3}명, 국가 영주 {reg1}명, 영지 보유 {reg2}명'), ('ld_flt', '보기: {s1}'), ('ld_row', '{s1} ({s2}), {s4}, 병력 {reg1}, 충성도 {reg2}, 영지 {reg3}'), ('ld_none', '해당하는 지휘관이 없습니다.'), ('ld_hint', '지휘관을 누르면 임명과 영지를 다룹니다.'), ('ld_page', '{reg1}/{reg2}쪽'),
          ('lo_title', '지휘관의 영주 신분'), ('lo_head', '{s1} ({s2})'), ('lo_state', '상태: {s4}'), ('lo_loyal', '충성도 {reg1}, 병력 {reg2}명'), ('lo_is', '국가 영주 ({s1})'), ('lo_not', '영주 아님 (기사단 지휘관)'), ('lo_fiefs', '가진 영지 {reg1}곳'), ('lo_frow', '{s1} ({s2})'), ('lo_nof', '가진 영지가 없습니다.'), ('lo_can', '영주로 임명할 수 있습니다.'), ('lo_lord', '영지를 주거나 거둘 수 있습니다.'),
          ('lo_app', '영주 임명'), ('lo_dis', '영주 해임'), ('lo_give', '영지 배정'), ('lo_take', '영지 회수'), ('lo_back', '뒤로'),
          ('fd_title', '영지 배정: {s1}'), ('fd_n', '줄 수 있는 영지 {reg1}곳 ({reg2}/{reg3}쪽)'), ('fd_row', '[{s3}] {s1}, 소유자 {s2}'), ('fd_none', '줄 수 있는 영지가 없습니다.'), ('fd_pick', '영지를 고르고 배정을 누릅니다.'), ('fd_sel', '고른 영지: {s1}'), ('fd_go', '배정'), ('fd_no', '미배정'),
          ('ld_cf1', '{s1}: 왕국의 영주로 임명합니다.^군대를 그대로 이끌고, 군사 예산과 주급에서 빠집니다.^명령이 없으면 원본 영주처럼 스스로 움직입니다.'), ('ld_cf2', '{s1}: 영주에서 해임합니다.^영지 {reg1}곳은 플레이어에게 돌아오고 군대는 지휘관 군대로 돌아옵니다.'), ('ld_cf3', '{s1}: {s2}에서 영지를 거둡니다.^영지는 플레이어에게 돌아옵니다.'), ('ld_cf4', '{s2}에게 {s1}을(를) 줍니다.^소유자: {s3}'),
          *[(f'ldf_{i}', s) for i, s in enumerate(FLT)], *[(f'ldk_{i}', s) for i, s in enumerate(KINDS)], *[(f'ldw_{k}', v) for k, v in WHY.items()]]
O.TEXT_OF.update({f'omcs_{k}': v for k, v in UTEXTS})


def presentations(mesh, place, text, keep, hq, detail):
    reset, _, tbutton, gbutton, panel, on, ptext = O.ui_kit(mesh, text, place, keep)
    row, _, _ = O.ui_ext(mesh, text, place, keep)
    ok_s, cancel_s = O.CONFIRM_SLOTS; out = {}; i_ = 'omcs_sel'; me = {k: f'start_presentation {k}' for k in NEW_PRSNT}
    names = lambda reg, s, pre, n: [x for i in range(n) for x in ('try_begin', f'eq {reg} {i}', f'str_store_string {s} qstr_oso_omcs_{pre}{i}', 'end_try')]  # noqa: E731
    why = lambda reg, st: [x for k in WHY for x in ('try_begin', f'eq {reg} {k}', f'troop_get_slot :l5 {O.STORE} {st}', f'overlay_set_text :l5 qstr_oso_omcs_ldw_{k}', 'end_try')]  # noqa: E731
    head = ['presentation_set_duration 999999', 'set_fixed_point_multiplier 1000', 'call_script omcs_avail', 'try_begin', '!eq reg0 0', 'presentation_set_duration 0', 'end_try', 'call_script omcs_validate']
    pages = lambda n, k=ROWS: [f'store_add :l1 {n} {k - 1}', f'val_div :l1 {k}', 'val_max :l1 1', 'val_clamp omcs_ld_page 0 :l1', f'store_mul :l3 omcs_ld_page {k}']  # noqa: E731
    nav = lambda u, y: ['try_begin', 'gt omcs_ld_page 0', *tbutton('gs_prev', 365, y, u + ROWS + 1, 92), 'end_try', 'store_sub :l8 :l1 1', 'try_begin', '!ge omcs_ld_page :l8', *tbutton('gs_next', 543, y, u + ROWS + 2, 92), 'end_try']  # noqa: E731
    turn = lambda u, k: [*on(u + ROWS + 1, ['!eq :l2 -1', 'val_sub omcs_ld_page 1', me[k]]), *on(u + ROWS + 2, ['!eq :l2 -1', 'val_add omcs_ld_page 1', me[k]])]  # noqa: E731
    kind = lambda reg: ['assign :l20 2', 'try_begin', f'!ge {reg} {"p_castle_1"}', 'assign :l20 0', ELSE, f'!ge {reg} {O.VILLAGE_FROM}', 'assign :l20 1', 'end_try', *names(':l20', 3, 'ldk_', 3)]  # noqa: E731
    owner = lambda reg, s: [f'party_get_slot :l21 {reg} {O.LORD_SLOT}', f'str_store_string {s} qstr_oso_omcs_fd_no', 'try_begin', 'ge :l21 0', f'str_store_troop_name {s} :l21', 'end_try']  # noqa: E731
    # ---- 영주 관리(본부)
    ld = [*head, *reset([UL + k for k in range(ROWS + 6)]), 'val_clamp omcs_ld_flt 0 3', 'call_script omcs_ld_rows', 'assign :l0 reg0', *pages(':l0'),
          *O.frame(mesh, place, 'lord', foot=True), *O.card(mesh, place, 50, 594, 900, 76), *O.list_well(mesh, place, 'l', 550, ROWS, 38),
          *text('omcs_ld_title', 500, 690, O.TF_CENTER | O.TF_OUTLINE), f'str_store_faction_name 1 {PSF}', *text('omcs_ld_nation', 66, 636), 'call_script omcs_ld_rows', *text('omcs_ld_n', 66, 602),
          *names('omcs_ld_flt', 1, 'ldf_', 3), *text('omcs_ld_flt', 600, 636), *tbutton('omcs_ls_next', 840, 636, UL + ROWS, 96),
          'store_add reg1 omcs_ld_page 1', 'assign reg2 :l1', *text('omcs_ld_page', 888, 602, O.TF_CENTER),
          'try_begin', 'eq :l0 0', *text('omcs_ld_none', 500, 370, O.TF_CENTER), *O.color(O.WELL_TEXT), 'end_try']
    for r in range(ROWS):
        ld += ['try_begin', f'store_add :l4 :l3 {r}', '!ge :l4 :l0', *A.at(':l5', LD, ':l4'), 'call_script omcs_names :l5', 'call_script omcs_army_ok :l5', 'assign :l6 0', 'try_begin', 'eq reg0 1', 'party_get_num_companions :l6 reg1', 'val_sub :l6 1', 'end_try', *C.addr(':l7', ':l5', C.CB, C.CW), *fget(':l9', S1, ':l7', M.C_LOYAL), 'call_script omcs_ld_fiefs :l5', 'assign reg3 reg0', 'assign reg1 :l6', 'assign reg2 :l9', *row('omcs_ld_row', 'l', 550 - 38 * r, UL + r, [f'eq :l5 {i_}', 'eq 0 1']), 'end_try']
    ld += [*nav(UL, 130), 'try_begin', 'gt :l0 0', *text('omcs_ld_hint', O.NOTE_X, 90), *O.size(850), *O.color(O.MUTED), 'end_try',
            *gbutton('omcs_ls_back', 500, 24, UL + ROWS + 3, 185, 42)]
    ev = ['store_trigger_param_1 :l0', *on(UL + ROWS, ['!eq :l2 -1', 'val_add omcs_ld_flt 1', 'val_mod omcs_ld_flt 3', 'assign omcs_ld_page 0', me[LORDS]]), *turn(UL, LORDS),
          *[x for r in range(ROWS) for x in on(UL + r, ['!eq :l2 -1', f'store_mul :l3 omcs_ld_page {ROWS}', f'val_add :l3 {r}', *A.at(i_, LD, ':l3'), 'assign omcs_ld_back 0', 'assign omcs_ld_sel -1', 'assign oso_confirm 0', me[LORD]])], *on(UL + ROWS + 3, [f'start_presentation {hq}'])]
    out[LORDS] = (ld, ['try_begin', 'key_clicked 1', f'start_presentation {hq}', 'end_try'], ev)
    # ---- 지휘관 한 명
    leave = ['try_begin', 'eq omcs_ld_back 0', 'assign omcs_ld_page 0', me[LORDS], ELSE, f'start_presentation {detail}', 'end_try']
    st = UO + ROWS + 6; gone = [f'val_clamp {i_} 0 {C.N_CMD}', *C.addr(':l7', i_, C.CB, C.CW), *fget(':l9', S1, ':l7', C.C_STATE), *fget(':l11', S1, ':l7', C.C_LORD), 'try_begin', 'eq :l9 0', *leave, 'end_try', f'store_add :l12 {C0} {i_}']
    ld = [*head, *reset([UO + k for k in range(ROWS + 7)] + [ok_s, cancel_s]), *gone, *O.frame(mesh, place, 'lord', foot=True), *text('omcs_lo_title', 500, 690, O.TF_CENTER | O.TF_OUTLINE), 'try_begin', 'gt :l9 0', 'eq oso_confirm 0',      # DSN-16: 제목은 확인 패널 상태에서도 그린다
          *O.card(mesh, place, 50, 588, 900, 80), *O.card(mesh, place, 40, 194, 920, 384), *O.list_well(mesh, place, 'l', 504, 8),
          f'call_script omcs_names {i_}', *text('omcs_lo_head', 66, 634), *text('omcs_lo_state', 66, 600), f'call_script omcs_army_ok {i_}', 'assign :l6 0', 'try_begin', 'eq reg0 1', 'party_get_num_companions :l6 reg1', 'val_sub :l6 1', 'end_try', *fget('reg1', S1, ':l7', M.C_LOYAL), 'assign reg2 :l6', *text('omcs_lo_loyal', 490, 634),
          'try_begin', 'eq :l11 1', f'str_store_faction_name 1 {PSF}', *text('omcs_lo_is', 490, 600), ELSE, *text('omcs_lo_not', 490, 600), 'end_try', f'call_script omcs_ld_list {i_} 1', 'assign :l0 reg0', *pages(':l0', 8), 'assign reg1 :l0', *text('omcs_lo_fiefs', 66, 548), 'try_begin', 'eq :l0 0', *text('omcs_lo_nof', 500, 370, O.TF_CENTER), *O.color(O.WELL_TEXT), 'end_try']
    for r in range(8):
        ld += ['try_begin', f'store_add :l4 :l3 {r}', '!ge :l4 :l0', *A.at(':l5', FD, ':l4'), 'str_store_party_name 1 :l5', *kind(':l5'), 'str_store_string_reg 2 3', *row('omcs_lo_frow', 'l', 504 - O.ROW_P * r, UO + r, ['eq :l5 omcs_ld_sel']), 'end_try']
    ld += [*nav(UO, 154), f'call_script omcs_ld_check {i_}', 'assign :l13 reg0', 'try_begin', 'eq :l11 1',
           # DSN-13: 하단 바 버튼은 어느 상태에서나 x 500 기준 대칭(영주: 넷, 임명할 수 있음: 둘, 그 밖: 뒤로 하나). 뒤로(UO + 8)는 상태마다 한 번 그린다
           *O.icon(mesh, place, 'remove', 49, 28, 34, O.RED), *O.icon(mesh, place, 'warhq', 273, 28, 34, O.RED), *O.icon(mesh, place, 'warhq', 497, 28, 34),      # DSN-33: 영주 해임·영지 회수(위험 버튼)의 아이콘은 붉은색
           *text('omcs_lo_lord', O.NOTE_X, 102), *O.size(850), *keep(st),
           *gbutton('omcs_lo_dis', 164, 24, UO + ROWS + 5, 166, 42), *O.color(0xA01818), *gbutton('omcs_lo_take', 388, 24, UO + ROWS + 4, 166, 42), *O.color(0xA01818), *gbutton('omcs_lo_give', 612, 24, UO + ROWS + 3, 166, 42),
           *gbutton('omcs_lo_back', 836, 24, UO + 8, 166, 42),
           ELSE, 'try_begin', 'eq :l13 0', *O.icon(mesh, place, 'lord', 216, 28, 34), *text('omcs_lo_can', O.NOTE_X, 102), *O.size(850), *keep(st), *gbutton('omcs_lo_app', 340, 24, UO + ROWS, 185, 42), *gbutton('omcs_lo_back', 660, 24, UO + 8, 185, 42),
           ELSE, *[x for k in WHY for x in ('try_begin', f'eq :l13 {k}', *text(f'omcs_ldw_{k}', O.NOTE_X, 102), *O.size(850), *keep(st), 'end_try')], *gbutton('omcs_lo_back', 500, 24, UO + 8, 185, 42), 'end_try', 'end_try',
           ELSE, 'gt :l9 0', 'str_store_troop_name 1 :l12', 'try_begin', f'eq oso_confirm {CF_APPOINT}', *panel(ptext('omcs_ld_cf1')), ELSE, f'eq oso_confirm {CF_DISMISS}', f'call_script omcs_ld_fiefs {i_}', 'assign reg1 reg0', *panel(ptext('omcs_ld_cf2')), ELSE, 'str_clear 2', 'try_begin', 'gt omcs_ld_sel 0', 'str_store_party_name 2 omcs_ld_sel', 'end_try', *panel(ptext('omcs_ld_cf3')), 'end_try', 'end_try']
    ask = lambda scr, c, k: ['!eq :l2 -1', *scr, 'assign :l6 reg0', 'try_begin', 'eq :l6 0', f'assign oso_confirm {c}', me[k], ELSE, *why(':l6', st), 'end_try']  # noqa: E731
    ev = ['store_trigger_param_1 :l0', 'try_begin', 'eq oso_confirm 0', *[x for r in range(8) for x in on(UO + r, ['!eq :l2 -1', 'store_mul :l3 omcs_ld_page 8', f'val_add :l3 {r}', *A.at('omcs_ld_sel', FD, ':l3'), me[LORD]])], *turn(UO, LORD),
          *on(UO + ROWS, ask([f'call_script omcs_ld_check {i_}'], CF_APPOINT, LORD)), *on(UO + ROWS + 5, ask([f'call_script omcs_ld_free {i_}'], CF_DISMISS, LORD)),
          *on(UO + ROWS + 3, ['!eq :l2 -1', 'assign omcs_ld_page 0', 'assign omcs_ld_sel -1', me[FIEF]]),
          *on(UO + ROWS + 4, ['!eq :l2 -1', 'assign :l6 0', f'store_add :l12 {C0} {i_}', 'try_begin', '!gt omcs_ld_sel 0', 'assign :l6 12', ELSE, f'!party_slot_eq omcs_ld_sel {O.LORD_SLOT} :l12', 'assign :l6 12', ELSE, '!eq omcs_remote 0', 'assign :l6 1', ELSE, 'call_script omcs_ld_calm omcs_ld_sel', 'eq reg0 0', 'assign :l6 14', 'end_try', 'try_begin', 'eq :l6 0', f'assign oso_confirm {CF_TAKE}', me[LORD], ELSE, *why(':l6', st), 'end_try']),
          *on(UO + 8, leave),
          ELSE, *on(ok_s, ['try_begin', f'eq oso_confirm {CF_APPOINT}', f'call_script omcs_ld_appoint {i_}', ELSE, f'eq oso_confirm {CF_DISMISS}', f'call_script omcs_ld_dismiss {i_}', ELSE, f'call_script omcs_ld_take {i_} omcs_ld_sel', 'assign omcs_ld_sel -1', 'end_try', 'assign oso_confirm 0', me[LORD]]), *on(cancel_s, ['assign oso_confirm 0', me[LORD]]), 'end_try']
    out[LORD] = (ld, ['try_begin', 'key_clicked 1', 'try_begin', 'gt oso_confirm 0', 'assign oso_confirm 0', me[LORD], ELSE, *leave, 'end_try', 'end_try'], ev)
    # ---- 영지 배정
    st = UF + ROWS + 6
    ld = [*head, *reset([UF + k for k in range(ROWS + 7)] + [ok_s, cancel_s]), *gone, *O.frame(mesh, place, 'warhq', foot=True), 'str_store_troop_name 1 :l12', *text('omcs_fd_title', 500, 690, O.TF_CENTER | O.TF_OUTLINE), 'try_begin', 'gt :l9 0', 'eq oso_confirm 0',      # DSN-16
          *O.card(mesh, place, 50, 616, 900, 54), *O.list_well(mesh, place, 'l', 572, ROWS, 41),
          f'call_script omcs_ld_list {i_} 0', 'assign :l0 reg0', *pages(':l0'), 'assign reg1 :l0', 'store_add reg2 omcs_ld_page 1', 'assign reg3 :l1', *text('omcs_fd_n', 934, 632, O.TF_RIGHT), 'try_begin', 'eq :l0 0', *text('omcs_fd_none', 500, 390, O.TF_CENTER), *O.color(O.WELL_TEXT), 'end_try']
    for r in range(ROWS):
        ld += ['try_begin', f'store_add :l4 :l3 {r}', '!ge :l4 :l0', *A.at(':l5', FD, ':l4'), 'str_store_party_name 1 :l5', *owner(':l5', 2), *kind(':l5'), *row('omcs_fd_row', 'l', 572 - 41 * r, UF + r, ['eq :l5 omcs_ld_sel']), 'end_try']
    ld += [*nav(UF, 138), 'try_begin', 'gt :l0 0', 'str_store_string 1 qstr_oso_omcs_fd_pick', 'try_begin', 'gt omcs_ld_sel 0', f'call_script omcs_ld_fief {i_} omcs_ld_sel', 'eq reg0 1', 'str_store_party_name 1 omcs_ld_sel', 'str_store_string 1 qstr_oso_omcs_fd_sel', 'end_try',
           *O.icon(mesh, place, 'warhq', 222, 27, 36), *gbutton('omcs_fd_go', 340, 24, UF + ROWS + 3, 170, 42),
           'create_text_overlay reg20 1 0', *place(O.NOTE_X, 96), *O.size(850), *keep(st), *gbutton('omcs_lo_back', 660, 24, UF + ROWS + 4, 170, 42),
           ELSE, 'assign omcs_ld_sel -1', *gbutton('omcs_lo_back', 500, 24, UF + ROWS + 4, 170, 42), 'end_try',
           ELSE, 'gt :l9 0', 'str_store_troop_name 2 :l12', 'str_clear 1', 'str_clear 3', 'try_begin', 'gt omcs_ld_sel 0', 'str_store_party_name 1 omcs_ld_sel', *owner('omcs_ld_sel', 3), 'end_try', *panel(ptext('omcs_ld_cf4')), 'end_try']
    ev = ['store_trigger_param_1 :l0', 'try_begin', 'eq oso_confirm 0', *[x for r in range(ROWS) for x in on(UF + r, ['!eq :l2 -1', f'store_mul :l3 omcs_ld_page {ROWS}', f'val_add :l3 {r}', *A.at('omcs_ld_sel', FD, ':l3'), me[FIEF]])], *turn(UF, FIEF), *on(UF + ROWS + 3, ['!eq :l2 -1', 'assign :l6 13', 'try_begin', 'gt omcs_ld_sel 0', 'assign :l6 11', f'call_script omcs_ld_fief {i_} omcs_ld_sel', 'eq reg0 1', 'assign :l6 0', 'end_try',
                                                 'try_begin', 'eq :l6 0', f'assign oso_confirm {CF_GIVE}', me[FIEF], ELSE, *why(':l6', st), 'end_try']), *on(UF + ROWS + 4, ['assign omcs_ld_page 0', 'assign omcs_ld_sel -1', me[LORD]]),
          ELSE, *on(ok_s, [f'call_script omcs_ld_give {i_} omcs_ld_sel', 'assign omcs_ld_sel -1', 'assign omcs_ld_page 0', 'assign oso_confirm 0', 'try_begin', 'eq reg0 0', me[LORD], ELSE, f'display_message qstr_oso_omcs_ldw_11 {O.NOTE_BAD}', me[FIEF], 'end_try']), *on(cancel_s, ['assign oso_confirm 0', me[FIEF]]), 'end_try']
    out[FIEF] = (ld, ['try_begin', 'key_clicked 1', 'try_begin', 'gt oso_confirm 0', 'assign oso_confirm 0', me[FIEF], ELSE, 'assign omcs_ld_page 0', 'assign omcs_ld_sel -1', me[LORD], 'end_try', 'end_try'], ev)
    return out
