"""F10 전용 병사 색원과 위치 고정 깃발. RTC가 생성하는 화면 안에서만 사용한다."""
from port_items import PortError
import rtc_options as OPT

# 플레이어 에이전트 슬롯. docs/rtc/markers/ 진행 기록의 M3 표.
CAP, USED, FLAGS, COUNT = range(4500, 4504)
LAND = 4505
TOP = 4504  # 0 미초기화, 1 상한 미도달, 2 도달. 수평 이동과 줌 명령을 구분한다.
PLATES, RECTS, POOL = 4510, 4530, 7300
COLORS = (0xEDAA64, 0x52DDF3, 0x91D950, 0xFFE500, 0xED70E8, 0x99FE80, 0x9DEFFE, 0xFECB9D, 0xCDBBBB)
ALLY, ENEMY = 0x8398FF, 0xFF5858
ELSE = 'else_try_begin'


def reset():
    # 새 presentation은 같은 전투여도 이전 오버레이 번호를 쓸 수 없다.
    return ['try_begin', 'get_player_agent_no :l90', 'ge :l90 0',
            *[f'agent_set_slot :l90 {s} 0' for s in (CAP, USED, COUNT, TOP, LAND, OUT_N, OUT_USED, *range(OUT_PTR, OUT_PTR+16), *range(LEAD, LEAD+9))], 'end_try']


def zoom_state(R):
    # cam_apply 직후. :l10은 직전 절대 Z, :l12는 이동 전 지상고, :l88은 지형 보정 전 줌 변위다.
    checks = []
    for slot, key in ((TOP, 'dot_m'), (LAND, 'land_m')):
        checks += [f'agent_get_slot :l90 :l80 {slot}', f'agent_get_slot :l92 :l80 {OPT.SLOT[key]}',
                   'val_mul :l92 100', 'try_begin', 'eq :l90 0', 'assign :l90 1',
                   *R.iff('ge :l12 :l92', 'assign :l90 2'), 'end_try',
                   'try_begin', 'or:gt :l88 0', 'or:gt 0 :l88', 'or:gt :l9 0', 'gt :l37 0',
                   'or:gt :l88 0', 'or:gt 0 :l88', f'eq :l91 {R.MAX_H}',
                   'assign :l90 1', *R.iff('ge :l91 :l92', 'assign :l90 2'),
                   'end_try', f'agent_set_slot :l80 {slot} :l90']
    return ['try_begin', 'ge :l80 0', 'set_fixed_point_multiplier 100',
            f'copy_position {R.P_GROUND} {R.P_CAM}', f'position_set_z_to_ground_level {R.P_GROUND}',
            f'position_get_z :l91 {R.P_GROUND}', 'store_sub :l91 rtc_pz :l91', *checks, 'end_try']


# 이름표가 사용할 임시 슬롯
OV, LEFT, RIGHT, LEAD = 4685, 4730, 4805, 4880


def reserve(x, y, half, overlay):
    """실제 글자 위치만 보호한다. 밀려난 이름표·대기열은 최종 위치를 넘긴다."""
    return ['try_begin', 'get_player_agent_no :l90', 'ge :l90 0',
            f'agent_get_slot :l91 :l90 {COUNT}', 'is_between :l91 0 45',
            'store_mul :l92 :l91 3', f'val_add :l92 {RECTS}',
            f'agent_set_slot :l90 :l92 {x}', 'val_add :l92 1',
            f'agent_set_slot :l90 :l92 {y}', 'val_add :l92 1',
            f'agent_set_slot :l90 :l92 {half}', f'store_add :l92 :l91 {OV}',
            f'agent_set_slot :l90 :l92 {overlay}', 'val_add :l91 1', f'agent_set_slot :l90 {COUNT} :l91', 'end_try']


def occupy(row, left, right):
    return [op for start, edge, fn in ((LEFT, left, 'min'), (RIGHT, right, 'max')) for op in (
        f'store_add :l75 {row} {start}', 'agent_get_slot :l76 :l60 :l75',
        f'val_{fn} :l76 {edge}', 'agent_set_slot :l60 :l75 :l76')]


def move_labels(R, mesh):
    # 가까운 위·아래, 좌·우 순. 띠 안에서는 양끝 사이도 점유한 것으로 보수적으로 본다.
    # 긴 이름표를 놓기 어려우면 대형 번호와 원래 위치를 향한 점 셋을 표시한다.
    compact = [x for k in range(9) for x in R.iff(
        f'eq :l89 rtc_ol{k}', 'assign :l94 reg1', f'assign reg1 {k+1}',
        f'str_store_string 2 {R.Q["mk_ord"]}', 'overlay_set_text :l89 2', 'assign reg1 :l94',
        'assign rtc_mkf -1', f'agent_get_slot :l95 :l60 {LEAD+k}',
        *R.iff('eq :l95 0', 'try_for_range :l96 0 3', f'create_mesh_overlay :l97 {mesh["mesh_white_dot"]}',
               'position_set_x 1 80', 'position_set_y 1 115', 'overlay_set_size :l97 1',
               *R.iff('eq :l96 0', 'assign :l95 :l97', f'agent_set_slot :l60 {LEAD+k} :l95'), 'end_try'),
        'try_for_range :l96 1 4', 'store_sub :l97 :l70 :l80', 'val_mul :l97 :l96', 'val_div :l97 4',
        'val_add :l97 :l80', 'position_set_x 1 :l97', 'store_sub :l97 :l71 :l81',
        'val_mul :l97 :l96', 'val_div :l97 4', 'val_add :l97 :l81', 'position_set_y 1 :l97',
        'overlay_set_position :l95 1', 'overlay_set_display :l95 1', 'val_add :l95 1', 'end_try')]
    return ['set_fixed_point_multiplier 1000', 'try_for_range :l79 0 :l78',
            f'store_add :l89 :l79 {OV}', 'agent_get_slot :l89 :l60 :l89',
            'store_mul :l73 :l79 3', f'val_add :l73 {RECTS}', 'agent_get_slot :l80 :l60 :l73',
            'val_add :l73 1', 'agent_get_slot :l81 :l60 :l73', 'val_add :l73 1', 'agent_get_slot :l82 :l60 :l73',
            'assign :l83 0', 'try_for_range :l84 0 26', 'eq :l83 0',
            *R.iff('eq :l84 13', f'!eq :l82 {R.W_LAB}', 'assign :l83 -1'), 'eq :l83 0',
            'store_mod :l85 :l84 13', 'assign :l70 :l80', 'assign :l71 :l81', 'assign :l86 :l82',
            *R.iff('ge :l84 13', f'assign :l86 {R.W_ORD}'),
            'store_add :l87 :l85 1', 'val_div :l87 2', 'store_mod :l88 :l85 2',
            *R.iff('eq :l88 0', 'val_mul :l87 -1'),
            'try_begin', '!ge :l85 9', 'val_mul :l87 24', 'val_add :l71 :l87',
            ELSE, 'val_mul :l87 20', 'val_add :l70 :l87', 'end_try',
            'store_sub :l90 :l70 :l86', 'val_sub :l90 4', 'store_add :l91 :l70 :l86', 'val_add :l91 4',
            'ge :l90 0', '!ge :l91 1000', f'is_between :l71 {R.MK_Y0} {R.MK_Y1-15}',
            f'or:ge :l90 {R.MK_NX}', f'ge :l71 {R.MK_NY}', 'call_script rtc_zone_hit :l70 :l71 :l86', 'eq reg0 0',
            'store_add :l72 :l71 15', 'call_script rtc_zone_hit :l70 :l72 :l86', 'eq reg0 0',
            'store_sub :l92 :l71 4', 'val_div :l92 10', 'store_add :l93 :l71 27', 'val_div :l93 10',
            'assign :l72 0', 'try_for_range :l74 :l92 :l93',
            f'store_add :l75 :l74 {LEFT}', 'agent_get_slot :l76 :l60 :l75', '!gt :l76 :l91',
            f'store_add :l75 :l74 {RIGHT}', 'agent_get_slot :l76 :l60 :l75', 'ge :l76 :l90',
            'assign :l72 1', 'end_try', 'eq :l72 0', 'assign :l83 1',
            'try_for_range :l74 :l92 :l93', *occupy(':l74', ':l90', ':l91'), 'end_try',
            # 이동한 글자의 최종 위치를 이 프레임의 지형 고도 표시와 대조한다.
            *R.iff('gt :l84 0', 'store_mul :l73 :l79 3', f'val_add :l73 {RECTS}',
                   'agent_set_slot :l60 :l73 :l70', 'val_add :l73 1', 'agent_set_slot :l60 :l73 :l71'),
            *R.iff('ge :l84 13', *compact),
            'position_set_x 1 :l70', 'position_set_y 1 :l71', 'overlay_set_position :l89 1', 'end_try', 'end_try']


# 대형별 왼쪽 끝(묶음 기준), 폭, 깊이. 병종 선택은 최대 16묶음.
OUT_N, OUT_WIDTH, OUT_USED, OUT_PTR, OUT_DATA = 4890, 4891, 4892, 4900, 4920


def outline_group(n, per, width, spacing, total):
    """배치 계산의 읽기 전용 분기. :l9 플레이어, :l34~36 임시."""
    return [f'agent_get_slot :l34 :l9 {OUT_N}', 'store_mul :l35 :l34 3', f'val_add :l35 {OUT_DATA}',
            f'store_sub :l36 {total} {width}', 'agent_set_slot :l9 :l35 :l36', 'val_add :l35 1',
            f'agent_set_slot :l9 :l35 {width}', 'val_add :l35 1', f'store_sub :l36 {n} 1',
            f'val_div :l36 {per}', f'val_mul :l36 {spacing}', 'agent_set_slot :l9 :l35 :l36',
            'val_add :l34 1', f'agent_set_slot :l9 {OUT_N} :l34', f'agent_set_slot :l9 {OUT_WIDTH} {total}']


def outline(R, mesh):
    """C안. 지면에 투영한 앞줄 13점, 뒷줄 9점, 양쪽 각 5점. 끝점 포함."""
    return ['try_begin', 'ge :l16 0', 'assign :l40 0',
            f'agent_get_slot :l41 :l16 {OUT_USED}', 'try_begin', 'eq rtc_ldn 2', 'eq rtc_lok 1', *OPT.on('outline'),
            f'agent_get_slot :l40 :l16 {OUT_N}', f'agent_get_slot :l42 :l16 {OUT_WIDTH}', 'val_div :l42 -2',
            *R.at_lg(R.P_R0), f'position_rotate_z_floating {R.P_R0} rtc_lyw',
            'try_for_range :l43 0 :l40', f'store_add :l44 :l43 {OUT_PTR}', 'agent_get_slot :l45 :l16 :l44',
            'try_begin', 'eq :l45 0', 'set_fixed_point_multiplier 1000', 'try_for_range :l46 0 32',
            f'create_mesh_overlay :l47 {mesh["mesh_white_dot"]}',
            *R.iff('eq :l46 0', 'assign :l45 :l47', 'agent_set_slot :l16 :l44 :l45'),
            'try_begin', '!ge :l46 13', 'position_set_x 1 175', 'position_set_y 1 250',
            f'overlay_set_color :l47 {R.SEL_INK}', ELSE, 'position_set_x 1 120', 'position_set_y 1 170',
            f'overlay_set_color :l47 {R.HINT_INK}', 'end_try', 'overlay_set_size :l47 1', 'end_try', 'end_try',
            'store_mul :l46 :l43 3', f'val_add :l46 {OUT_DATA}', 'agent_get_slot :l47 :l16 :l46',
            'val_add :l47 :l42', 'val_add :l46 1', 'agent_get_slot :l48 :l16 :l46', 'val_add :l46 1',
            'agent_get_slot :l49 :l16 :l46', 'val_mul :l49 -1',
            'try_for_range :l50 0 32', 'store_add :l51 :l45 :l50', 'assign :l52 0', 'assign :l53 0',
            'try_begin', 'or:eq :l50 0', 'or:gt :l48 0', 'ge :l50 13',
            'or:gt 13 :l50', '!eq :l49 0', 'or:gt 14 :l50', 'or:gt :l48 0', 'is_between :l50 22 27',
            'try_begin', '!ge :l50 13', 'store_mul :l52 :l48 :l50', 'val_div :l52 12',
            ELSE, '!ge :l50 22', 'store_sub :l52 :l50 13', 'val_mul :l52 :l48', 'val_div :l52 8', 'assign :l53 :l49',
            ELSE, 'store_sub :l53 :l50 22', 'store_mod :l53 :l53 5', 'val_add :l53 1', 'val_mul :l53 :l49', 'val_div :l53 6',
            *R.iff('ge :l50 27', 'assign :l52 :l48'), 'end_try',
            'set_fixed_point_multiplier 100', 'val_add :l52 :l47', f'copy_position {R.P_PK} {R.P_R0}',
            f'position_move_x {R.P_PK} :l52', f'position_move_y {R.P_PK} :l53', f'position_set_z_to_ground_level {R.P_PK}',
            f'position_move_z {R.P_PK} {R.ORDER_Z} 1', f'call_script rtc_mark_at :l51 {R.W_DOT}',
            ELSE, 'overlay_set_display :l51 0', 'end_try', 'end_try', 'end_try', 'end_try',
            'try_for_range :l43 :l40 :l41', f'store_add :l44 :l43 {OUT_PTR}', 'agent_get_slot :l45 :l16 :l44',
            'try_for_range :l50 0 32', 'overlay_set_display :l45 0', 'val_add :l45 1', 'end_try', 'end_try',
            f'agent_set_slot :l16 {OUT_USED} :l40', 'end_try']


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
            f'try_for_range :l73 {LEAD} {LEAD+9}', 'agent_get_slot :l74 :l60 :l73', 'gt :l74 0',
            'try_for_range :l75 0 3', 'overlay_set_display :l74 0', 'val_add :l74 1', 'end_try', 'end_try',
            'try_begin', 'eq rtc_mark 1', 'set_fixed_point_multiplier 100',
            f'agent_slot_eq :l60 {TOP} 2', *OPT.on('dots',':l60'),
            f'agent_get_slot :l78 :l60 {COUNT}',
            *R.iff('gt :l78 0', f'try_for_range :l73 {LEFT} {RIGHT}', 'agent_set_slot :l60 :l73 1001',
                   'store_add :l74 :l73 75', 'agent_set_slot :l60 :l74 -1', 'end_try'),
            'try_for_agents :l64', 'agent_is_alive :l64', 'agent_is_human :l64', '!eq :l64 rtc_ag',
            'set_fixed_point_multiplier 100', f'agent_get_position {R.P_PK} :l64',
            'agent_get_horse :l65 :l64', 'assign :l66 200', *R.iff('ge :l65 0', 'assign :l66 285'),
            f'position_move_z {R.P_PK} :l66 1', f'position_transform_position_to_local {R.P_LOC} {R.P_CAM} {R.P_PK}',
            f'position_get_y :l65 {R.P_LOC}', f'gt :l65 {R.FRONT}', 'set_fixed_point_multiplier 1000',
            f'position_get_screen_projection {R.P_SCR} {R.P_PK}',
            f'position_get_x :l70 {R.P_SCR}', f'position_get_y :l71 {R.P_SCR}',
            f'is_between :l70 {R.MK_X0 + 3} {R.MK_X1 - 3}', f'is_between :l71 {R.MK_Y0 + 4} {R.MK_Y1 - 4}',
            'store_sub :l72 :l71 3', 'call_script rtc_zone_hit :l70 :l72 3', 'eq reg0 0',
            'store_add :l72 :l71 3', 'call_script rtc_zone_hit :l70 :l72 3', 'eq reg0 0',
            # 원본 update_agent_position_on_map과 같은 순서. 도주 여부는 색원에 영향 없음.
            'agent_get_party_id :l67 :l64', 'assign :l69 -1',
            'try_begin', 'eq :l67 p_main_party', 'agent_get_division :l68 :l64',
            'try_begin', *colors, 'end_try', ELSE, 'agent_is_ally :l64', f'assign :l69 {ALLY}',
            ELSE, f'assign :l69 {ENEMY}', 'end_try', 'ge :l69 0',
            *R.iff('gt :l78 0', 'store_div :l74 :l71 10', *occupy(':l74', ':l70', ':l70')),
            f'store_add :l76 :l63 {POOL}', *R.iff('ge :l63 :l61', *layers, 'val_add :l61 1'),
            'agent_get_slot :l77 :l60 :l76', f'overlay_set_position :l77 {R.P_SCR}',
            'overlay_set_display :l77 1', 'val_add :l77 1', 'overlay_set_color :l77 :l69',
            f'overlay_set_position :l77 {R.P_SCR}', 'overlay_set_display :l77 1', 'val_add :l63 1',
            'end_try', *R.iff('gt :l63 0', *move_labels(R, mesh)), 'end_try',
            'try_for_range :l74 :l63 :l62', f'store_add :l76 :l74 {POOL}', 'agent_get_slot :l77 :l60 :l76',
            'overlay_set_display :l77 0', 'val_add :l77 1', 'overlay_set_display :l77 0', 'end_try',
            f'agent_set_slot :l60 {CAP} :l61', f'agent_set_slot :l60 {USED} :l63',
            *R.LAND.fit_heights(R), f'agent_set_slot :l60 {COUNT} 0', 'assign reg0 :l59', 'end_try', 'set_fixed_point_multiplier 1000']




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
