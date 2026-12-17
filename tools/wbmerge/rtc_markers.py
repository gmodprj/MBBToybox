"""F10 전용 병사 색원과 위치 고정 깃발. RTC가 생성하는 화면 안에서만 사용한다."""
from port_items import PortError

# 플레이어 에이전트 슬롯. docs/rtc/markers/ 진행 기록의 M3 표.
CAP, USED, FLAGS, COUNT = range(4500, 4504)
PLATES, RECTS, POOL = 4510, 4530, 6800
COLORS = (0xEDAA64, 0x52DDF3, 0x91D950, 0xFFE500, 0xED70E8, 0x99FE80, 0x9DEFFE, 0xFECB9D, 0xCDBBBB)
ALLY, ENEMY = 0x8398FF, 0xFF5858
ELSE = 'else_try_begin'


def reset():
    # 새 presentation은 같은 전투여도 이전 오버레이 번호를 쓸 수 없다.
    return ['try_begin', 'get_player_agent_no :l90', 'ge :l90 0',
            *[f'agent_set_slot :l90 {s} 0' for s in (CAP, USED, COUNT)], 'end_try']


def reserve(x, y, half):
    """실제 글자 위치만 보호한다. 밀려난 이름표·대기열은 최종 위치를 넘긴다."""
    return ['try_begin', 'get_player_agent_no :l90', 'ge :l90 0',
            f'agent_get_slot :l91 :l90 {COUNT}', 'is_between :l91 0 45',
            'store_mul :l92 :l91 3', f'val_add :l92 {RECTS}',
            f'agent_set_slot :l90 :l92 {x}', 'val_add :l92 1',
            f'agent_set_slot :l90 :l92 {y}', 'val_add :l92 1',
            f'agent_set_slot :l90 :l92 {half}', 'val_add :l91 1', f'agent_set_slot :l90 {COUNT} :l91', 'end_try']


def dots(R, mesh):
    """run 마지막. :l60 = 플레이어, :l61~63 = 할당·직전 수·지금 수, :l64 = 병사.
    화면 밖이면 할당하지 않는다. 리소스는 화면마다 한 번, 동시 표시 최대치만큼만 늘린다."""
    # white_dot의 원본 지도 크기 200을 기준으로 와이드 화면의 세로 축을 보정한다.
    layers = []
    for w, h, ink in ((270, 385, 0x020407), (185, 265, None)):
        layers += [f'create_mesh_overlay :l77 {mesh["mesh_white_dot"]}', f'position_set_x 1 {w}',
                   f'position_set_y 1 {h}', 'overlay_set_size :l77 1']
        if ink is not None:
            layers += [f'overlay_set_color :l77 {ink}', 'agent_set_slot :l60 :l76 :l77']
    colors = [op for k, color in enumerate(COLORS) for op in
              ([ELSE] if k else []) + [f'eq :l68 {k}', f'assign :l69 {color}']]
    return ['try_begin', 'get_player_agent_no :l60', 'ge :l60 0', 'assign :l59 reg0',
            f'agent_get_slot :l61 :l60 {CAP}', f'agent_get_slot :l62 :l60 {USED}', 'assign :l63 0',
            'try_begin', 'eq rtc_mark 1', 'set_fixed_point_multiplier 100',
            f'copy_position {R.P_GROUND} {R.P_CAM}', f'position_set_z_to_ground_level {R.P_GROUND}',
            f'position_get_z :l65 {R.P_GROUND}', 'store_sub :l65 rtc_pz :l65', f'eq :l65 {R.MAX_H}',
            f'agent_get_slot :l78 :l60 {COUNT}',
            'try_for_agents :l64', 'agent_is_alive :l64', 'agent_is_human :l64', '!eq :l64 rtc_ag',
            'set_fixed_point_multiplier 100', f'agent_get_position {R.P_PK} :l64',
            'agent_get_horse :l65 :l64', 'assign :l66 200', *R.iff('ge :l65 0', 'assign :l66 285'),
            f'position_move_z {R.P_PK} :l66 1', f'position_transform_position_to_local {R.P_LOC} {R.P_CAM} {R.P_PK}',
            f'position_get_y :l65 {R.P_LOC}', f'gt :l65 {R.FRONT}', 'set_fixed_point_multiplier 1000',
            f'position_get_screen_projection {R.P_SCR} {R.P_PK}',
            f'position_get_x :l70 {R.P_SCR}', f'position_get_y :l71 {R.P_SCR}',
            f'is_between :l70 {R.MK_X0 + 3} {R.MK_X1 - 3}', f'is_between :l71 {R.MK_Y0 + 4} {R.MK_Y1 - 4}',
            f'or:ge :l70 {R.MK_NX + 3}', f'ge :l71 {R.MK_NY + 4}',
            'store_sub :l72 :l71 3', 'call_script rtc_zone_hit :l70 :l72 3', 'eq reg0 0',
            'store_add :l72 :l71 3', 'call_script rtc_zone_hit :l70 :l72 3', 'eq reg0 0',
            # 글자 기준점은 줄 아래쪽이다.
            'assign :l73 0', 'try_for_range :l74 0 :l78', 'store_mul :l75 :l74 3', f'val_add :l75 {RECTS + 1}',
            'agent_get_slot :l72 :l60 :l75', 'store_sub :l72 :l71 :l72', 'is_between :l72 -3 17',
            'val_sub :l75 1', 'agent_get_slot :l72 :l60 :l75', 'val_sub :l72 :l70', 'val_abs :l72',
            'val_add :l75 2', 'agent_get_slot :l75 :l60 :l75', 'val_add :l75 3', '!gt :l72 :l75',
            'assign :l73 1', 'end_try', 'eq :l73 0',
            # 원본 update_agent_position_on_map과 같은 순서. 도주 여부는 색원에 영향 없음.
            'agent_get_party_id :l67 :l64', 'assign :l69 -1',
            'try_begin', 'eq :l67 p_main_party', 'agent_get_division :l68 :l64',
            'try_begin', *colors, 'end_try', ELSE, 'agent_is_ally :l64', f'assign :l69 {ALLY}',
            ELSE, f'assign :l69 {ENEMY}', 'end_try', 'ge :l69 0',
            f'store_add :l76 :l63 {POOL}', *R.iff('ge :l63 :l61', *layers, 'val_add :l61 1'),
            'agent_get_slot :l77 :l60 :l76', f'overlay_set_position :l77 {R.P_SCR}',
            'overlay_set_display :l77 1', 'val_add :l77 1', 'overlay_set_color :l77 :l69',
            f'overlay_set_position :l77 {R.P_SCR}', 'overlay_set_display :l77 1', 'val_add :l63 1',
            'end_try', 'end_try',
            'try_for_range :l74 :l63 :l62', f'store_add :l76 :l74 {POOL}', 'agent_get_slot :l77 :l60 :l76',
            'overlay_set_display :l77 0', 'val_add :l77 1', 'overlay_set_display :l77 0', 'end_try',
            f'agent_set_slot :l60 {CAP} :l61', f'agent_set_slot :l60 {USED} :l63',
            f'agent_set_slot :l60 {COUNT} 0', 'assign reg0 :l59', 'end_try', 'set_fixed_point_multiplier 1000']




# 각 부대는 번호판 배경, 색 띠, 숫자와 깃대를 잇는 점 8개를 쓴다.
LINK = 8
STRIDE = LINK + 3
ANCHOR = 4670
DX, DY = 17, 21


def mini_load(R, ops, mesh):
    """판과 병사 점은 PoP 그대로. 복제한 블록 끝의 세 기만 대체한다."""
    types = ('infantry', 'archers', 'cavalry')
    old = [f'create_mesh_overlay g_battle_map_{t}_order_flag {(20 << 56) + mesh["mesh_flag_" + t]}' for t in types]
    old += [f'overlay_set_alpha g_battle_map_{t}_order_flag 0' for t in types]
    old += [f'call_script {s}' for s in R.MINI_SCRIPTS] + ['end_try']
    if ops[-len(old):] != old or any('order_flag' in x for x in ops[:-len(old)]):
        raise PortError('RTC 작은 지도 깃발 생성·갱신 구조 변경')
    # 기존 숫자 문자열을 사용해 뒤 단계의 문자열 번호를 보존한다.
    plane, dot = mesh['mesh_white_plane'], mesh['mesh_white_dot']
    return [*ops[:-len(old)], 'call_script pf_update_order_panel_map',
            'get_player_agent_no :l31', 'try_begin', 'ge :l31 0', 'assign :l32 reg2',
            'set_fixed_point_multiplier 1000', 'try_for_range :l33 0 9',
            f'store_add :l34 :l33 {ANCHOR}', 'agent_set_slot :l31 :l34 -2',
            f'create_mesh_overlay :l35 {plane}', *R.iff('eq :l33 0', f'agent_set_slot :l31 {FLAGS} :l35'),
            'position_set_x 1 750', 'position_set_y 1 950', 'overlay_set_size :l35 1',
            'overlay_set_color :l35 132873', 'overlay_set_display :l35 0',
            f'create_mesh_overlay :l35 {plane}', 'position_set_x 1 100', 'overlay_set_size :l35 1',
            'try_begin', *[x for k, c in enumerate(COLORS) for x in
                           ([ELSE] if k else []) + [f'eq :l33 {k}', f'overlay_set_color :l35 {c}']], 'end_try',
            'overlay_set_display :l35 0', 'store_add reg2 :l33 1',
            f'create_text_overlay :l35 qstr_{{reg2}} {R.TF_CENTER | R.TF_OUTLINE}',
            'position_set_x 1 830', 'position_set_y 1 830', 'overlay_set_size :l35 1',
            f'overlay_set_color :l35 {R.HINT_INK}', 'overlay_set_display :l35 0',
            'position_set_x 1 95', 'position_set_y 1 135',
            f'try_for_range :l36 0 {LINK}', f'create_mesh_overlay :l35 {dot}',
            'overlay_set_size :l35 1', 'overlay_set_color :l35 15128775', 'overlay_set_display :l35 0',
            'end_try', 'end_try', 'assign reg2 :l32', 'end_try', 'end_try']


def anchors(R):
    """목표가 없으면 -1. 부대 전체의 고수와 줄 유지(일부 병종 돌격 포함)만 사용한다."""
    targets = []
    for k in range(9):
        targets += [
            'assign :l35 -1', 'try_begin', f'gt rtc_fn{k} 0',
            f'team_get_movement_order :l36 :l32 {k}', f'store_and :l37 rtc_bh {1 << k}',
            f'agent_get_slot :l38 :l31 {R.KD.S_BO+k}', 'assign :l39 0',
            'try_begin', 'gt :l37 0', f'eq rtc_pk{k} 1',
            f'or:eq :l36 {R.ORD_STAND}', f'eq :l36 {R.ORD_CHARGE}',
            *R.iff(f'eq :l36 {R.ORD_STAND}', 'assign :l39 1', ELSE,
                   f'eq :l38 {R.ORD_CHARGE+1}', 'assign :l39 1'),
            'eq :l39 1', 'set_fixed_point_multiplier 100', 'init_position 1',
            f'position_set_x 1 rtc_cx{k}', f'position_set_y 1 rtc_cy{k}',
            ELSE, f'eq :l36 {R.ORD_HOLD}', f'team_get_order_position 1 :l32 {k}', 'assign :l39 1', 'end_try',
            'eq :l39 1', 'set_fixed_point_multiplier 1000', 'call_script convert_3d_pos_to_map_pos',
            'position_get_x :l36 0', 'position_get_y :l37 0', 'store_mul :l35 :l37 1000', 'val_add :l35 :l36',
            'end_try', *R.iff(f'!agent_slot_eq :l31 {ANCHOR+k} :l35', 'assign :l33 1',
                              f'agent_set_slot :l31 {ANCHOR+k} :l35')]
    return targets


def arrange(R):
    """번호순으로 목표에 가장 가까운 빈 칸을 고른다. 지도 좌표가 변할 때만 다시 계산한다."""
    # :l40 부대, :l41~42 깃대 끝, :l43 첫 번호, :l44~45 번호판 중심
    return [f'store_add :l46 g_battle_map_width 20', f'store_add :l47 g_battle_map_height 20',
            f'store_sub :l48 {R.MAP_R} :l46', f'store_sub :l49 {R.MAP_T} :l47',
            f'val_div :l46 {DX}', f'val_div :l47 {DY}', 'store_mul :l50 :l46 :l47',
            'try_for_range :l40 0 9', f'store_mul :l43 :l40 {STRIDE}', 'val_add :l43 :l34',
            f'store_add :l51 :l40 {ANCHOR}', 'agent_get_slot :l51 :l31 :l51',
            'store_mul :l52 :l40 2', f'val_add :l52 {PLATES}', 'agent_set_slot :l31 :l52 -1',
            'assign :l53 0', 'try_begin', 'ge :l51 0', 'store_mod :l41 :l51 1000', 'store_div :l42 :l51 1000',
            'assign :l54 2000000', 'try_for_range :l55 0 :l50',
            'store_mod :l56 :l55 :l46', 'store_div :l57 :l55 :l46',
            f'val_mul :l56 {DX}', 'val_add :l56 :l48', 'val_add :l56 8',
            f'val_mul :l57 {DY}', 'val_add :l57 :l49', 'val_add :l57 10',
            'store_sub :l58 :l56 :l41', 'val_sub :l58 7', 'val_mul :l58 :l58',
            'store_sub :l59 :l57 :l42', 'val_sub :l59 16', 'val_mul :l59 :l59',
            'val_add :l58 :l59', '!ge :l58 :l54', 'assign :l60 0',
            'try_for_range :l61 0 :l40', 'store_mul :l62 :l61 2', f'val_add :l62 {PLATES}',
            'agent_slot_eq :l31 :l62 :l56', 'val_add :l62 1', 'agent_slot_eq :l31 :l62 :l57',
            'assign :l60 1', 'end_try', 'eq :l60 0', 'assign :l54 :l58',
            'assign :l44 :l56', 'assign :l45 :l57', 'assign :l53 1', 'end_try',
            'eq :l53 1', 'agent_set_slot :l31 :l52 :l44', 'val_add :l52 1', 'agent_set_slot :l31 :l52 :l45',
            # 번호판의 왼쪽 아래와 실제 목표를 잇는다. 첫 점이 정확한 목표다.
            'store_sub :l56 :l44 7', 'store_sub :l57 :l45 9',
            'position_set_x 1 :l56', 'position_set_y 1 :l57', 'overlay_set_position :l43 1',
            'store_add :l63 :l43 1', 'overlay_set_position :l63 1', 'val_add :l63 1',
            'val_add :l44 1', 'val_add :l57 1', 'position_set_x 1 :l44', 'position_set_y 1 :l57',
            'overlay_set_position :l63 1', 'val_sub :l56 :l41', 'val_sub :l57 :l42',
            f'try_for_range :l64 0 {LINK}', 'val_add :l63 1',
            'store_mul :l65 :l56 :l64', f'val_div :l65 {LINK}', 'val_add :l65 :l41',
            'store_mul :l66 :l57 :l64', f'val_div :l66 {LINK}', 'val_add :l66 :l42',
            'position_set_x 1 :l65', 'position_set_y 1 :l66', 'overlay_set_position :l63 1', 'end_try',
            'end_try', f'try_for_range :l64 0 {STRIDE}', 'store_add :l63 :l43 :l64',
            'overlay_set_display :l63 :l53', 'end_try', 'end_try']


def flags(R):
    return ['try_begin', 'get_player_agent_no :l31', 'ge :l31 0', 'agent_get_team :l32 :l31',
            'set_fixed_point_multiplier 1000', 'get_scene_boundaries 2 3', 'assign :l33 0',
            *anchors(R), 'eq :l33 1', f'agent_get_slot :l34 :l31 {FLAGS}',
            'set_fixed_point_multiplier 1000', *arrange(R), 'end_try', 'set_fixed_point_multiplier 1000']
