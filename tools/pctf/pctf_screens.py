"""PCTF 생성기: 화면(presentation) 생성. 조립과 실행은 core_patch.py(모두 거기서 다시 내보낸다)."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pctf_const import *  # noqa: E402,F401,F403
from pctf_ui import *  # noqa: E402,F401,F403
from pctf_scripts import *  # noqa: E402,F401,F403


# 밝은 양피지와 단추 위에서 경고 문구가 배경에 묻히지 않게 한다.
PAPER_WARNING = 0x610808


def build_workshop(o, c, prsnt):
    """병종 공방 Presentation의 (load, event) 연산을 만든다."""
    D, q, sid = c['data'], c['q'], c['sid']
    L = local
    neg_empty = NEG | o['str_is_empty']
    lt = NEG | o['ge']
    neq = NEG | o['eq']

    k = Kit(o, c)
    op, place = k.op, k.place

    def keep(key, ov):
        return op('troop_set_slot', D, UI_OVERLAY + key, ov)

    def button(key, label, x, y, w=180, h=38, color=None):
        return [op('create_game_button_overlay', L(9), q[label]), keep(key, L(9)),
                *k.size(w, h), *place(L(9), x, y), *(k.color(color) if color is not None else [])]

    def wbutton(key, label, x, y, w=180, h=38, color=None):
        return [op('create_game_button_overlay', L(9), q[label]), op('troop_set_slot', D, WS_OV + key, L(9)),
                *k.size(w, h), *place(L(9), x, y), *(k.color(color) if color is not None else [])]

    def wcombo(key, x, y):
        return [op('create_combo_label_overlay', L(9)), op('troop_set_slot', D, WS_OV + key, L(9)), *place(L(9), x, y)]

    def size(ov, s):
        return [op('position_set_x', 2, s), op('position_set_y', 2, s), op('overlay_set_size', ov, 2)]

    def label(key, x, y, s=900, color=None):
        """왼쪽 맞춤 글자(숫자 상자·입력칸 이름표). 글자 크기를 조금 줄여 줄을 맞춘다."""
        return [op('create_text_overlay', L(9), q[key], 0), *place(L(9), x, y), *size(L(9), s),
                *(k.color(color) if color is not None else [])]

    NX_LABEL, NX_BOX, NX_HINT = 488, 604, 732   # 오른쪽 숫자 줄: 이름표, 상자(글자 상자 폭 120), 안내

    def typed(top):
        """글자 상자의 이벤트(슬롯 번호 L(7)): s0이 숫자면 0~top으로 잘라 저장하고 아니면 전 값, 칸에는 저장한 값을 다시 쓴다."""
        return [op('troop_get_slot', L(1), D, L(7)),
                op('try_begin'), op('str_is_integer', 0), op('str_to_num', L(1), 0, 0), op('try_end'),
                op('val_max', L(1), 0), op('val_min', L(1), top), op('troop_set_slot', D, L(7), L(1)),
                op('assign', reg(1), L(1)), op('overlay_set_text', L(0), q['ws_lv_hint'])]

    pending_controls = [
        op('create_text_overlay', L(9), q['ws_dirty'], 16), *place(L(9), 254, 174), *size(L(9), 850), *k.color(PAPER_WARNING),
        *k.icon('reset', 272, 217, 32), *wbutton(WK_REVERT, 'ws_revert', 384, 214, 172, 38),
    ]
    search_ws = c.get('search_ws', 0)
    tree_names = c.get('tree_names', 0)
    load = [
        op('set_fixed_point_multiplier', 1000),
        *[op('troop_set_slot', D, UI_OVERLAY + i, -1) for i in range(10)],
        *[op('troop_set_slot', D, WS_OV + i, -1) for i in range(WS_KEYS)],
        op('troop_set_slot', D, UI_WS_STATS_OV, -1), op('troop_set_slot', D, UI_WS_PREVIEW_OV, -1),
        op('troop_get_slot', L(45), D, WS_DIALOG),
        *k.frame('workshop', bar=False),
        op('try_begin'), op('eq', L(45), 0), *k.bar(),      # 확인창에서는 하단 바 띠를 만들지 않는다(DSN-42)
        *k.rule(40, 456, 920), *k.card(56, 378, 888, 72), *k.rule(476, 166, 2, 206), *k.rule(40, 156, 920),
        op('try_end'),
        op('create_text_overlay', L(9), q['ws_title'], 16), *place(L(9), 500, 692), *k.size(1200),
        op('try_begin'), op('gt', L(45), 0),     # 확인창: 실행·취소만 보인다.
        op('call_script', sid['pctf_selected']), op('store_add', L(46), reg(0), c['pool']), op('str_store_troop_name', 1, L(46)),
        op('troop_get_slot', L(46), D, UI_CLONE), op('val_sub', L(46), 1), op('val_max', L(46), 0),
        op('val_add', L(46), c['pool']), op('str_store_troop_name', 2, L(46)),
        op('try_begin'), op('eq', L(45), WS_LEAVE),
        op('create_text_overlay', L(9), q['ws_leave'], 16), *place(L(9), 500, 440), *k.size(950),
        *wbutton(WK_OK, 'e_leave_discard', 360, 250, 185, 40, PAPER_WARNING),
        *wbutton(WK_CANCEL, 'e_leave_stay', 640, 250, 185, 40),
        op('else_try'),
        op('try_begin'), op('eq', L(45), 1), op('create_text_overlay', L(9), q['ws_confirm_paste'], 16),
        op('else_try'), op('create_text_overlay', L(9), q['ws_confirm_reset'], 16), op('try_end'),
        *place(L(9), 500, 440), *k.size(950),
        *wbutton(WK_OK, 'ws_ok', 360, 250, 185, 40, PAPER_WARNING), *wbutton(WK_CANCEL, 'e_cancel', 640, 250, 185, 40),
        op('try_end'),
        op('else_try'),
        op('troop_get_slot', L(1), D, WS_TAB), op('troop_get_slot', L(2), D, WS_FTREE),
        op('troop_get_slot', L(11), D, WS_FTYPE), op('troop_get_slot', L(12), D, WS_FPROF),
        op('troop_get_slot', L(13), D, WS_POOL), op('troop_get_slot', L(19), D, WS_PAGE),
        op('troop_get_slot', L(29), D, S_TREES),
        op('try_begin'), op('gt', L(2), L(29)), op('assign', L(2), 0), op('troop_set_slot', D, WS_FTREE, 0), op('try_end'),
        op('try_begin'), op('eq', L(13), 0),      # 예전 선택(트리 구간·번호)을 목록 선택으로 옮긴다.
        op('call_script', sid['pctf_selected']), op('store_add', L(13), reg(0), 1), op('try_end'),
        op('str_store_troop_name', 9, search_ws), op('assign', L(14), 0),
        op('try_begin'), (neg_empty, 9), op('assign', L(14), 1), op('try_end'),
        # 탭·필터·검색에 맞는 Pool 번호를 WS_MAP에 모은다.
        op('assign', L(6), 0), op('assign', L(15), -1),
        op('try_for_range', L(7), 0, POOL),
        op('assign', L(16), 1),
        op('store_mul', L(17), L(7), G_NODE_STRIDE), op('val_add', L(17), G_NODE_BASE + N_OWNER), op('troop_get_slot', L(18), D, L(17)),
        op('try_begin'), op('eq', L(1), 1), op('eq', L(18), 0), op('assign', L(16), 0), op('try_end'),
        op('try_begin'), op('eq', L(1), 2), op('gt', L(18), 0), op('assign', L(16), 0), op('try_end'),
        op('try_begin'), op('gt', L(2), 0), (neq, L(18), L(2)), op('assign', L(16), 0), op('try_end'),
        op('store_mul', L(20), L(7), PROFILE_STRIDE), op('val_add', L(20), PROFILE_BASE),
        op('try_begin'), op('gt', L(11), 0), op('store_add', L(21), L(20), F_TYPE), op('troop_get_slot', L(21), D, L(21)),
        op('val_add', L(21), 1), (neq, L(21), L(11)), op('assign', L(16), 0), op('try_end'),
        op('try_begin'), op('gt', L(12), 0),
        op('store_add', L(21), L(20), F_EDITED), op('troop_get_slot', L(21), D, L(21)),
        op('store_add', L(22), L(20), F_EQUIP_SET), op('troop_get_slot', L(22), D, L(22)), op('val_add', L(21), L(22)),
        op('try_begin'), op('eq', L(12), 1), op('eq', L(21), 0), op('assign', L(16), 0),
        op('else_try'), op('eq', L(12), 2), op('gt', L(21), 0), op('assign', L(16), 0), op('try_end'),
        op('try_end'),
        op('try_begin'), op('eq', L(14), 1), op('eq', L(16), 1),
        op('store_add', L(23), L(7), c['pool']), op('str_store_troop_name', 8, L(23)),
        (NEG | o['str_contains'], 8, 9, 1), op('assign', L(16), 0), op('try_end'),
        op('try_begin'), op('eq', L(16), 1),
        op('store_add', L(24), WS_MAP, L(6)), op('troop_set_slot', D, L(24), L(7)),
        op('store_add', L(25), L(7), 1), op('try_begin'), op('eq', L(25), L(13)), op('assign', L(15), L(6)), op('try_end'),
        op('val_add', L(6), 1),
        op('try_end'),
        op('try_end'),
        # 선택이 목록에 없으면 현재 쪽의 첫 병종을 고른다.
        op('try_begin'), op('gt', L(6), 0), (lt, L(15), 0),
        op('store_mul', L(15), L(19), WS_ROWS), op('try_begin'), op('ge', L(15), L(6)), op('assign', L(15), 0), op('try_end'),
        op('store_add', L(24), WS_MAP, L(15)), op('troop_get_slot', L(25), D, L(24)), op('val_add', L(25), 1),
        op('troop_set_slot', D, WS_POOL, L(25)),
        op('try_end'),
        op('try_begin'), op('gt', L(6), 0), op('store_div', L(19), L(15), WS_ROWS), op('troop_set_slot', D, WS_PAGE, L(19)), op('try_end'),
        op('call_script', sid['pctf_selected']), op('assign', L(0), reg(0)),
        op('store_add', L(3), L(0), c['pool']),
        op('store_mul', L(4), L(0), PROFILE_STRIDE), op('val_add', L(4), PROFILE_BASE + F_TYPE),
        op('troop_get_slot', L(5), D, L(4)),
        # 적용 전 입력: 다른 병종을 고르면 버린다.
        op('troop_get_slot', L(40), D, WS_EDIT_POOL), op('store_add', L(41), L(0), 1),
        op('try_begin'), op('gt', L(40), 0), (neq, L(40), L(41)),
        op('troop_set_slot', D, WS_EDIT_POOL, 0), op('troop_set_slot', D, WS_TYPE_BUF, 0), op('troop_set_slot', D, WS_NAME_SET, 0),
        op('display_message', q['ws_discarded'], NOTE_NEWS), op('assign', L(40), 0),
        op('try_end'),
        op('assign', L(42), L(5)), op('troop_get_slot', L(43), D, WS_TYPE_BUF),
        op('try_begin'), op('gt', L(43), 0), op('store_sub', L(42), L(43), 1), op('try_end'),
        op('troop_get_slot', L(44), D, WS_NAME_SET),
        # 찾기 구역: 필터 2x2, 이름 검색 줄, 목록 줄
        op('create_combo_label_overlay', L(9)), keep(OV_TREE, L(9)), *place(L(9), 270, 636),
        *[op('overlay_add_item', L(9), q[f'ws_tab{j}']) for j in range(len(WS_TABS))],
        op('overlay_set_val', L(9), L(1)),
        *wcombo(WK_FTREE, 730, 636), op('overlay_add_item', L(9), q['ws_all_trees']),
        op('try_for_range', L(7), 0, L(29)),
        op('store_add', L(25), tree_names, L(7)), op('str_store_troop_name', 1, L(25)), op('overlay_add_item', L(9), 1),
        op('try_end'),
        op('overlay_set_val', L(9), L(2)),
        *wcombo(WK_FTYPE, 270, 590), op('overlay_add_item', L(9), q['ws_all_types']),
        *[op('overlay_add_item', L(9), q[f'type{j}']) for j in range(len(TYPE_NAMES))],
        op('overlay_set_val', L(9), L(11)),
        *wcombo(WK_FPROF, 730, 590),
        *[op('overlay_add_item', L(9), q[f'ws_prof{j}']) for j in range(len(WS_PROFS))],
        op('overlay_set_val', L(9), L(12)),
        *label('ws_search_lbl', 44, 542),
        op('create_simple_text_box_overlay', L(9)), op('troop_set_slot', D, WS_OV + WK_SEARCH, L(9)),
        *place(L(9), 148, 537), *k.text_box(230), op('overlay_set_text', L(9), 9),
        *wbutton(WK_FIND, 'ws_find', 452, 536, 124, 36), *wbutton(WK_CLEAR, 'ws_clear', 598, 536, 144, 36),
        # 걸러진 병종 목록(한 쪽 30개)
        op('try_begin'), op('eq', L(6), 0), *[x for x in [op('create_text_overlay', L(9), q['ws_none'], 16)]], *place(L(9), 500, 482), *k.size(920),
        op('else_try'),
        op('create_combo_label_overlay', L(9)), keep(OV_NODE, L(9)), *place(L(9), 500, 480),
        op('store_mul', L(26), L(19), WS_ROWS), op('store_add', L(27), L(26), WS_ROWS), op('val_min', L(27), L(6)),
        op('try_for_range', L(7), L(26), L(27)),
        op('store_add', L(24), WS_MAP, L(7)), op('troop_get_slot', L(25), D, L(24)), op('val_add', L(25), c['pool']),
        op('str_store_troop_name', 1, L(25)), op('overlay_add_item', L(9), 1),
        op('try_end'),
        op('store_sub', L(28), L(15), L(26)), op('overlay_set_val', L(9), L(28)),
        op('assign', reg(1), L(6)), op('store_add', reg(2), L(15), 1),      # 고른 병종의 순번(걸러진 목록에서 L(15)번째, DSN-36 마)
        op('create_text_overlay', L(9), q['ws_count'], 16), *place(L(9), 830, 542), *size(L(9), 880),
        op('try_begin'), op('gt', L(19), 0), *wbutton(WK_PREV, 'ws_prev', 122, 476, 130, 36), op('try_end'),
        op('try_begin'), op('gt', L(6), L(27)), *wbutton(WK_NEXT, 'ws_next', 878, 476, 130, 36), op('try_end'),
        # 선택 병종 상세
        op('str_store_troop_name', 1, L(3)),
        op('store_character_level', reg(1), L(3)),
        op('store_add', reg(2), L(0), 1),
        op('store_mul', L(17), L(0), G_NODE_STRIDE), op('val_add', L(17), G_NODE_BASE + N_OWNER), op('troop_get_slot', L(18), D, L(17)),
        op('try_begin'), op('gt', L(18), 0), op('store_add', L(25), tree_names, L(18)), op('val_sub', L(25), 1),
        op('str_store_troop_name', 3, L(25)),
        op('else_try'), op('str_store_string', 3, q['ws_unassigned']), op('try_end'),
        op('store_mul', L(20), L(0), PROFILE_STRIDE), op('val_add', L(20), PROFILE_BASE),
        op('store_add', L(21), L(20), F_EDITED), op('troop_get_slot', L(21), D, L(21)),
        op('store_add', L(22), L(20), F_EQUIP_SET), op('troop_get_slot', L(22), D, L(22)), op('val_add', L(21), L(22)),
        op('try_begin'), op('gt', L(21), 0), op('str_store_string', 4, q['ws_edited']),
        op('else_try'), op('str_store_string', 4, q['ws_default']), op('try_end'),
    ]
    for j in range(len(TYPE_NAMES)):
        load += [op('try_begin'), op('eq', L(5), j), op('str_store_string', 2, q[f'type{j}']), op('try_end')]
    load += [
        # 선택 병종 요약 및 좌우 편집 구역
        op('create_text_overlay', L(9), q['ws_info'], 16), *place(L(9), 500, 395), *k.size(920),
        # 왼쪽: 이름·유형(적용을 눌러야 저장)
        *label('ws_name_lbl', 44, 336),
        op('create_simple_text_box_overlay', L(9)), keep(OV_BOX, L(9)), *place(L(9), 114, 331), *k.text_box(290),
        op('try_begin'), op('eq', L(44), 1), op('str_store_troop_name', 7, c.get('ws_name_buf', 0)),
        op('else_try'), op('str_store_troop_name', 7, L(3)), op('try_end'),
        op('overlay_set_text', L(9), 7),
        *label('ws_type_lbl', 44, 282),
        *k.icon('save', 48, 217, 32), *button(OV_APPLY, 'ws_apply', 171, 214, 186, 38),
        op('try_begin'), op('gt', L(40), 0),
        *pending_controls,
        op('try_end'),
        op('create_combo_label_overlay', L(9)), keep(OV_TYPE, L(9)), *place(L(9), 276, 276),
    ]
    for j in range(len(TYPE_NAMES)):
        load.append(op('overlay_add_item', L(9), q[f'type{j}']))
    load += [
        op('overlay_set_val', L(9), L(42)),
        # 오른쪽: 승급 비용·주급·승급 경험치(0은 기본, 입력 즉시 저장)와 레벨.
        # 비용·주급·경험치는 글자 상자(다섯 자리 이상. 숫자 상자는 뒤 네 자리만 보인다), Enter나 바깥을 누를 때 저장하고 다시 그리지 않는다.
        # 레벨은 숫자 상자다. 위 끝은 넣을 수 없는 값이라 상한 + 1을 준다(능력치 상자와 같은 규칙).
        op('store_mul', L(47), L(0), UW_STRIDE), op('val_add', L(47), UW_BASE),
        op('troop_get_slot', L(48), D, L(47)), op('troop_set_slot', D, L(47), 0),
        op('call_script', sid['pctf_u_cost'], L(0)), op('assign', L(49), reg(0)), op('troop_set_slot', D, L(47), L(48)),
        *label('ws_ucost', NX_LABEL, 336, 860),
        op('create_simple_text_box_overlay', L(9)), op('troop_set_slot', D, WS_OV + WK_UCOST, L(9)),
        *place(L(9), NX_BOX, 331), *k.text_box(120), op('assign', reg(1), L(48)), op('overlay_set_text', L(9), q['ws_lv_hint']),
        op('assign', reg(1), L(49)), op('assign', reg(2), L(48)), *label('ws_ucost_hint', NX_HINT, 336, 800, MUTED),
        op('val_add', L(47), 1), op('troop_get_slot', L(48), D, L(47)),
        *label('ws_wage', NX_LABEL, 290, 860),
        op('create_simple_text_box_overlay', L(9)), op('troop_set_slot', D, WS_OV + WK_WAGE, L(9)),
        *place(L(9), NX_BOX, 285), *k.text_box(120), op('assign', reg(1), L(48)), op('overlay_set_text', L(9), q['ws_lv_hint']),
        op('assign', reg(1), L(48)), *label('ws_wage_hint', NX_HINT, 290, 800, MUTED),
        op('store_add', L(47), L(0), UXP_BASE), op('troop_get_slot', L(48), D, L(47)),
        *label('ws_uxp', NX_LABEL, 244, 860),
        op('create_simple_text_box_overlay', L(9)), op('troop_set_slot', D, WS_OV + WK_UXP, L(9)),
        *place(L(9), NX_BOX, 239), *k.text_box(120), op('assign', reg(1), L(48)), op('overlay_set_text', L(9), q['ws_lv_hint']),
        op('assign', reg(1), L(48)), *label('ws_uxp_hint', NX_HINT, 244, 800, MUTED),
        # 레벨: 숫자 상자는 입력만 보관, 올리기 버튼으로 적용(낮추기는 엔진이 못 함)
        op('store_character_level', L(48), L(3)), op('assign', L(49), L(48)),
        op('troop_get_slot', L(47), D, WS_LV_POOL),
        op('try_begin'), op('eq', L(47), L(41)), op('troop_get_slot', L(49), D, WS_LV_BUF), op('try_end'),
        op('assign', reg(1), L(48)), *label('ws_level', NX_LABEL, 194, 860),
        op('create_number_box_overlay', L(9), 1, LV_MAX + 1), op('troop_set_slot', D, WS_OV + WK_LV, L(9)),
        *place(L(9), NX_BOX, 188), op('overlay_set_val', L(9), L(49)),
        *k.icon('promote', 706, 189, 32), *wbutton(WK_LV_UP, 'ws_lv_up', 816, 186, 156, 38),
        # 아래: 병종 동작(편집 화면 3개 | 하단 바 복제·초기화·닫기)
        *k.icon('equip', 368, 102, 34), *button(OV_EQUIP, 'ws_equip', 475, 100, 150, 38),
        *k.icon('stats', 569, 102, 34),
        op('create_game_button_overlay', L(9), q['ws_stats']), op('troop_set_slot', D, UI_WS_STATS_OV, L(9)),
        *k.size(164, 38), *place(L(9), 683, 100),
        *k.icon('preview', 784, 102, 34),
        op('create_game_button_overlay', L(9), q['ws_preview']), op('troop_set_slot', D, UI_WS_PREVIEW_OV, L(9)),
        *k.size(144, 38), *place(L(9), 888, 100),
        *k.icon('copy', 44, 27, 32), *button(OV_SRC, 'ws_src', 171, 24, 194, 38),
        *k.icon('load', 280, 27, 32), *button(OV_PASTE, 'ws_paste', 407, 24, 194, 38),
        *k.icon('reset', 516, 27, 32), *button(OV_RESET, 'ws_reset', 643, 24, 194, 38, PAPER_WARNING),
        op('try_end'),      # 목록이 비면 상세와 병종 동작 버튼을 만들지 않는다.
        *button(OV_CLOSE, 'ws_close', 885, 24, 135, 38),
        op('try_end'),      # 확인창이 아닐 때
        op('presentation_set_duration', 999999),
    ]

    # 캠프 메뉴에서 여는 기존 화면(mod_options, faction_troop_trees, custom_banner)과 같이
    # presentation_set_duration 0 없이 start_presentation만 호출한다.
    refresh = [op('start_presentation', tagged('prsnt', prsnt))]
    event = [
        op('store_trigger_param_1', L(0)), op('store_trigger_param_2', L(1)),
        op('call_script', sid['pctf_selected']), op('assign', L(2), reg(0)),
        op('store_mul', L(3), L(2), PROFILE_STRIDE), op('val_add', L(3), PROFILE_BASE + F_TYPE),
        op('troop_get_slot', L(4), D, UI_CLONE),
        op('store_add', L(5), L(2), 1),
        op('store_add', L(6), L(2), c['pool']),
    ]
    event += [op('troop_get_slot', L(10 + k), D, UI_OVERLAY + k) for k in range(10)]
    event.append(op('troop_get_slot', L(25), D, UI_WS_STATS_OV))
    event.append(op('troop_get_slot', L(26), D, UI_WS_PREVIEW_OV))
    event += [op('troop_get_slot', L(30 + k), D, WS_OV + k) for k in range(WK_UCOST)]
    event += [op('troop_get_slot', L(50), D, WS_OV + WK_UCOST), op('troop_get_slot', L(51), D, WS_OV + WK_WAGE),
              op('troop_get_slot', L(52), D, WS_OV + WK_LV), op('troop_get_slot', L(53), D, WS_OV + WK_LV_UP),
              op('troop_get_slot', L(54), D, WS_OV + WK_UXP)]
    event.append(op('troop_get_slot', L(41), D, WS_DIALOG))
    to_main = op('start_presentation', tagged('prsnt', c.get('main_prsnt', prsnt + 1)))
    clear_edit = [op('troop_set_slot', D, WS_EDIT_POOL, 0), op('troop_set_slot', D, WS_TYPE_BUF, 0),
                  op('troop_set_slot', D, WS_NAME_SET, 0)]

    def to_page_first(delta):
        return [op('troop_get_slot', L(7), D, WS_PAGE), op('val_add', L(7), delta), op('val_max', L(7), 0),
                op('troop_set_slot', D, WS_PAGE, L(7)), op('val_mul', L(7), WS_ROWS), op('val_add', L(7), WS_MAP),
                op('troop_get_slot', L(7), D, L(7)), op('val_add', L(7), 1), op('troop_set_slot', D, WS_POOL, L(7)), *refresh]

    def set_filter(slot):
        return [op('troop_set_slot', D, slot, L(1)), op('troop_set_slot', D, WS_PAGE, 0), *refresh]

    event += [
        op('try_begin'), op('gt', L(41), 0),      # 확인창에서는 실행·취소만 받는다.
        op('try_begin'), op('eq', L(0), L(30 + WK_OK)),
        op('troop_set_slot', D, WS_DIALOG, 0),
        op('try_begin'), op('eq', L(41), WS_LEAVE),
        *clear_edit, to_main,
        op('else_try'),
        op('try_begin'), op('eq', L(41), 1),
        op('store_sub', L(7), L(4), 1), op('call_script', sid['pctf_clone'], L(7), L(2)),
        op('str_store_troop_name', 1, L(6)), op('display_message', q['ws_cloned']),
        op('else_try'),
        op('call_script', sid['pctf_reset_troop'], L(2)), op('display_message', q['ws_was_reset']),
        op('try_end'),
        *clear_edit, *refresh, op('try_end'),
        op('else_try'), op('eq', L(0), L(30 + WK_CANCEL)), op('troop_set_slot', D, WS_DIALOG, 0), *refresh,
        op('try_end'),
        op('else_try'), op('eq', L(0), L(10 + OV_TREE)), *set_filter(WS_TAB),
        op('else_try'), op('eq', L(0), L(30 + WK_FTREE)), *set_filter(WS_FTREE),
        op('else_try'), op('eq', L(0), L(30 + WK_FTYPE)), *set_filter(WS_FTYPE),
        op('else_try'), op('eq', L(0), L(30 + WK_FPROF)), *set_filter(WS_FPROF),
        op('else_try'), op('eq', L(0), L(30 + WK_SEARCH)),
        op('str_store_string', 6, 0), op('troop_set_name', c.get('search_ws', 0), 6),
        op('else_try'), op('eq', L(0), L(30 + WK_FIND)), op('troop_set_slot', D, WS_PAGE, 0), *refresh,
        op('else_try'), op('eq', L(0), L(30 + WK_CLEAR)),
        op('str_store_string', 6, q['blank']), op('troop_set_name', c.get('search_ws', 0), 6),
        op('troop_set_slot', D, WS_PAGE, 0), *refresh,
        op('else_try'), op('eq', L(0), L(30 + WK_PREV)), *to_page_first(-1),
        op('else_try'), op('eq', L(0), L(30 + WK_NEXT)), *to_page_first(1),
        op('else_try'), op('eq', L(0), L(10 + OV_NODE)),
        op('troop_get_slot', L(7), D, WS_PAGE), op('val_mul', L(7), WS_ROWS), op('val_add', L(7), L(1)),
        op('val_add', L(7), WS_MAP), op('troop_get_slot', L(7), D, L(7)), op('val_add', L(7), 1),
        op('troop_set_slot', D, WS_POOL, L(7)), *refresh,
        op('else_try'), op('eq', L(0), L(10 + OV_TYPE)),       # 유형은 적용을 눌러야 저장한다.
        op('store_add', L(7), L(1), 1), op('troop_set_slot', D, WS_TYPE_BUF, L(7)), op('troop_set_slot', D, WS_EDIT_POOL, L(5)),
        *refresh,
        op('else_try'), op('eq', L(0), L(10 + OV_BOX)),        # 입력 중인 이름은 보관 영웅에 둬 다시 그려도 남긴다.
        op('str_store_string', 7, 0), op('str_store_troop_name', 8, L(6)),
        op('try_begin'), op('str_equals', 7, 8),
        op('troop_set_slot', D, WS_NAME_SET, 0),
        op('try_begin'), op('troop_slot_eq', D, WS_TYPE_BUF, 0), op('troop_set_slot', D, WS_EDIT_POOL, 0),
        op('try_begin'), op('ge', L(30 + WK_REVERT), 0), *refresh, op('try_end'), op('try_end'),
        op('else_try'), op('troop_set_name', c.get('ws_name_buf', 0), 7),
        op('troop_set_slot', D, WS_NAME_SET, 1), op('troop_set_slot', D, WS_EDIT_POOL, L(5)),
        # 이름만 바꿀 때도 초안과 되돌리기를 즉시 표시한다. 재입력 중 포커스는 유지한다.
        op('try_begin'), op('eq', L(30 + WK_REVERT), -1), *pending_controls, op('try_end'), op('try_end'),
        op('else_try'), op('eq', L(0), L(10 + OV_APPLY)),
        op('troop_get_slot', L(8), D, WS_NAME_SET), op('troop_get_slot', L(9), D, WS_TYPE_BUF),
        op('str_store_troop_name', 7, c.get('ws_name_buf', 0)),
        op('try_begin'), op('eq', L(8), 0), op('eq', L(9), 0), op('display_message', q['ws_nothing']),
        op('else_try'), op('eq', L(8), 1), op('str_is_empty', 7), op('display_message', q['ws_empty']),
        op('else_try'),
        op('try_begin'), op('eq', L(8), 1), op('str_store_string', 1, 7), op('call_script', sid['pctf_set_name'], L(2)), op('try_end'),
        op('try_begin'), op('gt', L(9), 0), op('val_sub', L(9), 1), op('troop_set_slot', D, L(3), L(9)),
        op('store_add', L(7), L(2), CLS_BASE), op('troop_set_slot', D, L(7), 0),     # 유형을 정하면 병과도 유형을 따른다
        op('call_script', sid['pctf_cls_apply'], L(2)), op('try_end'),
        *clear_edit, op('display_message', q['ws_applied']), *refresh,
        op('try_end'),
        op('else_try'), op('eq', L(0), L(30 + WK_REVERT)), *clear_edit, *refresh,
        op('else_try'), op('eq', L(0), L(50)),
        op('store_mul', L(7), L(2), UW_STRIDE), op('val_add', L(7), UW_BASE + UW_COST), *typed(UW_MAX_COST),
        op('else_try'), op('eq', L(0), L(51)),
        op('store_mul', L(7), L(2), UW_STRIDE), op('val_add', L(7), UW_BASE + UW_WAGE), *typed(UW_MAX_WAGE),
        op('else_try'), op('eq', L(0), L(54)),      # 승급 경험치(바로 저장, 다시 그리지 않음)
        op('store_add', L(7), L(2), UXP_BASE), *typed(UXP_MAX),
        op('else_try'), op('eq', L(0), L(52)),      # 레벨 입력은 보관만(다시 그리지 않음)
        op('troop_set_slot', D, WS_LV_BUF, L(1)), op('troop_set_slot', D, WS_LV_POOL, L(5)),
        op('else_try'), op('eq', L(0), L(53)),
        op('store_character_level', L(8), L(6)), op('assign', L(9), L(8)),
        op('assign', L(55), 0),                     # 1이면 이 병종에 넣은 숫자가 있다. 없으면 목표 칸을 바꾸지 않는다
        op('troop_get_slot', L(7), D, WS_LV_POOL),
        op('try_begin'), op('eq', L(7), L(5)), op('troop_get_slot', L(9), D, WS_LV_BUF), op('assign', L(55), 1), op('try_end'),
        op('troop_set_slot', D, WS_LV_POOL, 0),
        op('try_begin'), op('gt', L(8), L(9)), op('assign', reg(1), L(8)), op('display_message', q['ws_lv_low']),
        op('else_try'),
        op('store_add', L(7), L(2), LV_BASE),
        op('try_begin'), op('eq', L(55), 1), op('troop_set_slot', D, L(7), L(9)), op('try_end'),
        op('call_script', sid['pctf_lv_apply'], L(2)),
        op('store_character_level', reg(1), L(6)), op('str_store_troop_name', 1, L(6)), op('display_message', q['ws_lv_done']),
        op('try_end'),
        *refresh,
        op('else_try'), op('eq', L(0), L(10 + OV_SRC)),
        op('troop_set_slot', D, UI_CLONE, L(5)),
        op('str_store_troop_name', 1, L(6)), op('display_message', q['ws_src_set']),
        op('else_try'), op('eq', L(0), L(10 + OV_PASTE)),
        op('try_begin'), op('eq', L(4), 0), op('display_message', q['ws_no_src']),
        op('else_try'), op('eq', L(4), L(5)), op('display_message', q['ws_same']),
        op('else_try'), op('troop_set_slot', D, WS_DIALOG, 1), *refresh,
        op('try_end'),
        op('else_try'), op('eq', L(0), L(10 + OV_RESET)), op('troop_set_slot', D, WS_DIALOG, 2), *refresh,
        op('else_try'), op('eq', L(0), L(10 + OV_EQUIP)),
        op('call_script', sid['pctf_eq_begin'], L(2)),
        op('troop_set_slot', D, X_PAGE, 0),
        op('start_presentation', tagged('prsnt', c.get('equip_prsnt', prsnt + 12))),
        op('else_try'), op('eq', L(0), L(26)),
        op('start_presentation', tagged('prsnt', c.get('preview_prsnt', prsnt + 11))),
        op('else_try'), op('eq', L(0), L(25)),
        op('call_script', sid['pctf_s_open'], L(2)), op('troop_set_slot', D, UI_S_TAB, 0),
        op('start_presentation', tagged('prsnt', c.get('stats_prsnt', prsnt + 5))),
        op('else_try'), op('eq', L(0), L(10 + OV_CLOSE)),
        # 이름 상자가 초점을 잃는 이벤트가 먼저 도착한다. 표시 여부가 아닌 초안 소유자를 확인한다.
        op('try_begin'), op('gt', L(5), 0), op('troop_slot_eq', D, WS_EDIT_POOL, L(5)),
        op('troop_set_slot', D, WS_DIALOG, WS_LEAVE), *refresh,
        op('else_try'), to_main, op('try_end'),
        op('try_end'),
    ]
    return load, event


def build_core_screens(o, c, main_id, trees_id, workshop_id, back_menu, editor_id=3, upgrade_id=4,
                       recruit_id=6, check_id=7, help_id=8, preset_id=9, settings_id=10):
    """S01 메인과 S10 트리 관리(확인창 포함)의 (load, event) 연산을 만든다. 미구현 기능의 버튼은 만들지 않는다."""
    D, q, sid = c['data'], c['q'], c['sid']
    L = local
    neq = NEG | o['eq']

    k = Kit(o, c)
    op, place = k.op, k.place

    def text(label, x, y, sz=None, color=None):
        return [op('create_text_overlay', L(9), q[label], 16), *place(L(9), x, y),
                *(k.size(sz) if sz else []), *(k.color(color) if color is not None else [])]

    def button(key, label, x, y, w=185, h=38, color=None):
        return [op('create_game_button_overlay', L(9), q[label]),
                op('troop_set_slot', D, UI_SCREEN_OV + key, L(9)), *k.size(w, h),
                *place(L(9), x, y), *(k.color(color) if color is not None else [])]

    def owned(p, owner):
        """p번 Pool 병종이 owner(트리 번호 + 1) 소속이 아니면 실패한다. L(24)를 쓴다."""
        return [op('store_mul', L(24), p, G_NODE_STRIDE), op('val_add', L(24), G_NODE_BASE + N_OWNER),
                op('troop_get_slot', L(24), D, L(24)), op('eq', L(24), owner)]

    def count_nodes(dest, owner):
        return [op('assign', dest, 0), op('try_for_range', L(20), 0, POOL), *owned(L(20), owner),
                op('val_add', dest, 1), op('try_end')]

    def count_edited(dest, start, stop, owner=None):
        """dest에 start~stop-1 Pool 병종 중 이름·유형·장비를 편집한 수를 넣는다. L(20)~L(24)를 쓴다."""
        return [
            op('assign', dest, 0),
            op('try_for_range', L(20), start, stop),
            *(owned(L(20), owner) if owner is not None else []),
            op('store_mul', L(21), L(20), PROFILE_STRIDE), op('val_add', L(21), PROFILE_BASE),
            op('troop_get_slot', L(22), D, L(21)),
            op('store_add', L(23), L(21), F_TYPE), op('troop_get_slot', L(23), D, L(23)), op('val_add', L(22), L(23)),
            op('store_add', L(23), L(21), F_EQUIP_SET), op('troop_get_slot', L(23), D, L(23)), op('val_add', L(22), L(23)),
            op('gt', L(22), 0),
            op('val_add', dest, 1),
            op('try_end'),
        ]

    open_main = op('start_presentation', tagged('prsnt', main_id))
    open_trees = op('start_presentation', tagged('prsnt', trees_id))
    main_load = [
        op('set_fixed_point_multiplier', 1000),
        *k.frame('tree'),
        *k.card(140, 488, 720, 174),
        *k.icon('tree', 217, 427, 36), *k.icon('workshop', 527, 427, 36),
        *k.icon('promote', 217, 359, 36), *k.icon('recruit', 527, 359, 36),
        *k.icon('check', 217, 291, 36), *k.icon('checklist', 527, 291, 36),
        *k.icon('preset', 217, 223, 36), *k.icon('settings', 527, 223, 36),
        *k.icon('help', 56, 26, 34),
        *text('s01_title', 500, 692, 1200),
        op('troop_get_slot', reg(2), D, S_TREES), op('assign', reg(1), reg(2)),
        op('troop_get_slot', reg(4), D, S_POOL),
        *count_edited(reg(3), 0, POOL),
        *text('s01_summary', 500, 566, 950),
        op('troop_get_slot', L(2), D, ACTIVE_TREE),
        op('try_begin'), op('gt', L(2), 0), op('val_sub', L(2), 1), op('val_add', L(2), c.get('tree_names', 0)),
        op('str_store_troop_name', 5, L(2)), *text('s01_active', 500, 610, 950), op('try_end'),
        op('troop_get_slot', L(0), D, S_STATE), op('troop_get_slot', reg(5), D, S_ERRORS),
        op('try_begin'), op('eq', L(0), STATE_VALID), *text('s01_valid', 500, 522, 950, GREEN),
        op('else_try'), *text('s01_invalid', 500, 516, 900, DANGER), op('try_end'),
        *button(S01_TREES, 's01_trees', 365, 424, 230, 42), *button(S01_WORKSHOP, 's01_workshop', 675, 424, 230, 42),
        *button(S01_UPGRADE, 's01_upgrade', 365, 356, 230, 42), *button(S01_RECRUIT, 's01_recruit', 675, 356, 230, 42),
        *button(S01_CHECK, 's01_check', 365, 288, 230, 42), *button(S01_VALIDATE, 's01_validate', 675, 288, 230, 42),
        *button(S01_PRESET, 's01_preset', 365, 220, 230, 42), *button(S01_SETTINGS, 's01_settings', 675, 220, 230, 42),
        *button(S01_HELP, 's01_help', 165, 24, 155, 38), *button(S01_CAMP, 's01_camp', 873, 24, 155, 38),
        op('presentation_set_duration', 999999),
    ]
    ready = [op('troop_get_slot', L(1), D, S_STATE), op('eq', L(1), STATE_VALID)]
    main_event = [
        op('store_trigger_param_1', L(0)),
        *[op('troop_get_slot', L(10 + k), D, UI_SCREEN_OV + k) for k in range(10)],
        op('try_begin'), op('eq', L(0), L(10 + S01_TREES)),
        op('try_begin'), *ready, op('troop_set_slot', D, UI_DIALOG, 0), op('troop_set_slot', D, T_FILTER, 0),
        op('str_store_string', 6, q['blank']), op('troop_set_name', c.get('search_trees', 0), 6),
        op('troop_get_slot', L(3), D, ACTIVE_TREE), op('try_begin'), op('gt', L(3), 0), op('val_sub', L(3), 1), op('troop_set_slot', D, UI_S10_TREE, L(3)), op('val_div', L(3), TREE_ROWS), op('troop_set_slot', D, UI_T_PAGE, L(3)), op('try_end'), open_trees,
        op('else_try'), op('display_message', q['not_ready']), op('try_end'),
        op('else_try'), op('eq', L(0), L(10 + S01_WORKSHOP)),
        op('try_begin'), *ready, op('troop_set_slot', D, WS_DIALOG, 0), op('start_presentation', tagged('prsnt', workshop_id)),
        op('else_try'), op('display_message', q['not_ready']), op('try_end'),
        op('else_try'), op('eq', L(0), L(10 + S01_UPGRADE)),
        op('try_begin'), *ready, op('troop_set_slot', D, UI_U_PAGE, 0), op('start_presentation', tagged('prsnt', upgrade_id)),
        op('else_try'), op('display_message', q['not_ready']), op('try_end'),
        op('else_try'), op('eq', L(0), L(10 + S01_RECRUIT)),
        op('try_begin'), *ready, op('troop_set_slot', D, UI_R_MODE, 0), op('troop_get_slot', L(3), D, ACTIVE_TREE), op('try_begin'), op('gt', L(3), 0), op('val_sub', L(3), 1), op('troop_set_slot', D, UI_R_TREE, L(3)), op('val_div', L(3), TREE_ROWS), op('troop_set_slot', D, UI_T_PAGE, L(3)), op('try_end'),  op('start_presentation', tagged('prsnt', recruit_id)),
        op('else_try'), op('display_message', q['not_ready']), op('try_end'),
        op('else_try'), op('eq', L(0), L(10 + S01_HELP)), op('start_presentation', tagged('prsnt', help_id)),
        op('else_try'), op('eq', L(0), L(10 + S01_PRESET)),
        op('try_begin'), *ready, op('troop_set_slot', D, UI_P_MODE, 0), op('troop_get_slot', L(3), D, ACTIVE_TREE), op('try_begin'), op('gt', L(3), 0), op('val_sub', L(3), 1), op('troop_set_slot', D, UI_P_TREE, L(3)), op('val_div', L(3), TREE_ROWS), op('troop_set_slot', D, UI_T_PAGE, L(3)), op('try_end'),  op('start_presentation', tagged('prsnt', preset_id)),
        op('else_try'), op('display_message', q['not_ready']), op('try_end'),
        op('else_try'), op('eq', L(0), L(10 + S01_SETTINGS)),
        op('troop_set_slot', D, UI_SET_MODE, 0), op('call_script', sid['pctf_x_legacy']),
        op('start_presentation', tagged('prsnt', settings_id)),
        op('else_try'), op('eq', L(0), L(10 + S01_CHECK)),
        op('call_script', sid['pctf_validate']), op('start_presentation', tagged('prsnt', check_id)),
        op('else_try'), op('eq', L(0), L(10 + S01_VALIDATE)),
        op('call_script', sid['pctf_validate']), op('display_message', q['s01_checked']), open_main,
        op('else_try'), op('eq', L(0), L(10 + S01_CAMP)), op('call_script', sid['pctf_up_names']),
        op('try_begin'), op('troop_get_slot', L(1), D, X_OFF), op('eq', L(1), 0),
        op('troop_get_slot', L(1), D, X_FILE), op('call_script', sid['pctf_x_export'], L(1)),
        op('assign', L(55), reg(0)), op('call_script', sid['pctf_x_name'], L(1)),      # s3 = 파일 이름(reg0이 바뀌므로 결과를 먼저 옮긴다)
        op('try_begin'), op('eq', L(55), 1), op('display_message', q['x_saved']),
        op('else_try'), op('display_message', q['x_not_saved']), op('try_end'),
        op('try_end'),
        # 화면을 닫고 나가므로 상태 줄 보관을 비운다: 남으면 다음에 병종 공방을 열 때 옛 문구가 왼쪽 위에 뜬다
        op('str_store_string', 15, q['blank']), op('troop_set_name', c.get('status_holder', 0), 15),
        op('presentation_set_duration', 0), op('jump_to_menu', back_menu),
        op('try_end'),
    ]

    tree_names = c.get('tree_names', 0)

    def tree_name(reg_no, tree):
        return [op('store_add', L(29), tree_names, tree), op('str_store_troop_name', reg_no, L(29))]


    def tree_page_vars(page, count):
        return [op('troop_get_slot', page, D, UI_T_PAGE), op('troop_get_slot', count, D, S_TREES)]

    def tree_page_button(make_button, page, count, tmp, make_prev=(), make_text=()):
        """트리가 8개를 넘으면 쪽 표시와 이전·다음 트리 쪽 버튼을 만든다(끝 쪽에서는 해당 버튼 없음)."""
        return [op('try_begin'), op('gt', count, TREE_ROWS),
                op('store_add', reg(1), page, 1), op('store_add', reg(2), count, TREE_ROWS - 1), op('val_div', reg(2), TREE_ROWS),
                *make_text,
                op('try_begin'), op('gt', reg(2), reg(1)), *make_button, op('try_end'),
                op('try_begin'), op('gt', page, 0), *make_prev, op('try_end'),
                op('try_end')]

    def tree_page_next(tmp1, tmp2):
        return [op('troop_get_slot', tmp1, D, UI_T_PAGE), op('troop_get_slot', tmp2, D, S_TREES),
                op('val_add', tmp2, TREE_ROWS - 1), op('val_div', tmp2, TREE_ROWS), op('val_add', tmp1, 1),
                op('try_begin'), op('ge', tmp1, tmp2), op('assign', tmp1, 0), op('try_end'),
                op('troop_set_slot', D, UI_T_PAGE, tmp1)]

    def tree_page_prev(tmp1):
        return [op('troop_get_slot', tmp1, D, UI_T_PAGE), op('val_sub', tmp1, 1), op('val_max', tmp1, 0),
                op('troop_set_slot', D, UI_T_PAGE, tmp1)]

    search_trees = c.get('search_trees', 0)

    def filter_trees():
        """트리 관리의 보기·검색에 맞는 트리 번호를 T_MAP에, 개수를 T_SHOWN에 둔다."""
        return [
            op('troop_get_slot', L(37), D, T_FILTER), op('str_store_troop_name', 9, search_trees), op('assign', L(38), 0),
            op('try_begin'), (NEG | o['str_is_empty'], 9), op('assign', L(38), 1), op('try_end'),
            op('troop_get_slot', L(34), D, S_TREES), op('assign', L(39), 0),
            op('try_for_range', L(35), 0, L(34)),
            op('assign', L(36), 1),
            op('try_begin'), op('gt', L(37), 0),
            op('call_script', sid['pctf_g_check'], L(35)), op('store_add', L(41), reg(0), reg(1)), op('val_add', L(41), reg(2)),
            op('try_begin'), op('eq', L(37), 1), op('gt', L(41), 0), op('assign', L(36), 0),
            op('else_try'), op('eq', L(37), 2), op('eq', L(41), 0), op('assign', L(36), 0), op('try_end'),
            op('try_end'),
            op('try_begin'), op('eq', L(38), 1), op('eq', L(36), 1),
            op('store_add', L(41), tree_names, L(35)), op('str_store_troop_name', 8, L(41)),
            (NEG | o['str_contains'], 8, 9, 1), op('assign', L(36), 0), op('try_end'),
            op('try_begin'), op('eq', L(36), 1),
            op('store_add', L(41), T_MAP, L(39)), op('troop_set_slot', D, L(41), L(35)), op('val_add', L(39), 1),
            op('try_end'),
            op('try_end'),
            op('troop_set_slot', D, T_SHOWN, L(39)),
            # 현재 쪽에서만 선택을 유지한다. 걸러졌다면 보이는 첫 줄에 맞춘다.
            op('troop_get_slot', L(33), D, UI_T_PAGE), op('store_mul', L(46), L(33), TREE_ROWS),
            op('try_begin'), op('ge', L(46), L(39)), op('troop_set_slot', D, UI_T_PAGE, 0),
            op('assign', L(46), 0), op('try_end'),
            op('store_add', L(47), L(46), TREE_ROWS),
            op('try_begin'), op('gt', L(47), L(39)), op('assign', L(47), L(39)), op('try_end'),
            op('assign', L(43), 0),
            op('try_for_range', L(35), L(46), L(47)), op('store_add', L(41), T_MAP, L(35)),
            op('troop_get_slot', L(41), D, L(41)), op('eq', L(41), L(1)), op('assign', L(43), 1), op('try_end'),
            op('try_begin'), op('eq', L(43), 0), op('gt', L(39), 0),
            op('val_add', L(46), T_MAP), op('troop_get_slot', L(1), D, L(46)),
            op('troop_set_slot', D, UI_S10_TREE, L(1)), op('store_add', L(6), L(1), 1),
            *tree_name(5, L(1)), op('try_end'),
        ]

    def tree_rows(skip_selected):
        """복제 대상 고르기(skip_selected)는 모든 트리를, 일반 목록은 보기·검색에 맞는 트리만 보인다."""
        out = [*tree_page_vars(L(33), L(34))]
        if not skip_selected:
            out = [*filter_trees(), op('troop_get_slot', L(33), D, UI_T_PAGE), op('troop_get_slot', L(34), D, T_SHOWN)]
        for j in range(TREE_ROWS):
            y = 568 - j * 52
            ti = L(35)
            body = [*tree_name(5, ti), op('create_game_button_overlay', L(9), q['name5']),
                    op('troop_set_slot', D, UI_SCREEN_OV + j, L(9)), *k.size(244, 38), *place(L(9), 190, y)]
            row = [op('store_mul', ti, L(33), TREE_ROWS), op('val_add', ti, j), op('try_begin'), op('gt', L(34), ti)]
            if not skip_selected:
                row += [op('val_add', ti, T_MAP), op('troop_get_slot', ti, D, ti)]
            if skip_selected:
                row += [op('try_begin'), (neq, L(1), ti), *body, op('try_end')]
            else:
                row += body + [op('try_begin'), op('eq', L(1), ti), *k.color(RED), *text('s10_mark', 50, y + 7, 950, RED), op('try_end'),
                               op('troop_get_slot', L(28), D, ACTIVE_TREE), op('store_add', L(36), ti, 1),
                               op('try_begin'), op('eq', L(28), L(36)), *text('s10_active_mark', 352, y + 7, 850, GREEN), op('try_end')]
            out += row + [op('try_end')]
        out += tree_page_button([*button(S10_PAGE, 't_next', 350, 24, 145, 38)], L(33), L(34), L(36),
                                [*button(S10_PREV, 't_prev', 114, 24, 145, 38)], [*text('t_pages', 232, 33, 850, INK)])
        if not skip_selected:
            out += [op('try_begin'), op('eq', L(34), 0), *text('t_none', 218, 420, 900, MUTED), op('try_end')]
        return out

    def tree_controls():
        """트리 관리 일반 화면의 보기 버튼, 검색창, 찾기·지우기 버튼."""
        out = [op('troop_get_slot', L(37), D, T_FILTER)]
        for j in range(len(T_FILTERS)):
            out += [op('try_begin'), op('eq', L(37), j), op('create_game_button_overlay', L(9), q[f't_filter{j}']),
                    op('troop_set_slot', D, T_OV + TK_FILTER, L(9)), *k.size(216, 36), *place(L(9), 152, 630), op('try_end')]
        out += [op('create_simple_text_box_overlay', L(9)), op('troop_set_slot', D, T_OV + TK_SEARCH, L(9)),
                *place(L(9), 356, 631), *k.text_box(200), op('str_store_troop_name', 9, search_trees), op('overlay_set_text', L(9), 9),
                op('create_text_overlay', L(9), q['search_hint'], 0), *place(L(9), 272, 636), *k.size(900)]     # 라벨 '이름 검색'(DSN-40)
        for key, label, x, w in ((TK_FIND, 'ws_find', 630, 124), (TK_CLEAR, 'ws_clear', 776, 144)):
            out += [op('create_game_button_overlay', L(9), q[label]), op('troop_set_slot', D, T_OV + key, L(9)),
                    *k.size(w, 36), *place(L(9), x, 630)]
        return out

    trees_load = [
        op('set_fixed_point_multiplier', 1000),
        *[op('troop_set_slot', D, UI_SCREEN_OV + i, -1) for i in range(TREES + 13)],
        *[op('troop_set_slot', D, T_OV + i, -1) for i in range(T_KEYS)],
        op('troop_get_slot', L(0), D, UI_DIALOG), op('troop_get_slot', L(1), D, UI_S10_TREE),
        op('store_add', reg(1), L(1), 1), op('store_add', L(6), L(1), 1),
        *tree_name(5, L(1)),
        *k.frame('tree', bar=False),
        # 하단 바 띠: 보통 상태와, 복제 입력에서 쪽 버튼이 있을 때(트리가 한 쪽을 넘을 때)만 만든다(DSN-42).
        op('try_begin'), op('eq', L(0), 0), *k.bar(),
        op('else_try'), op('eq', L(0), D_CLONE), op('troop_get_slot', L(45), D, S_TREES), op('gt', L(45), TREE_ROWS), *k.bar(),
        op('try_end'),
        op('try_begin'), op('eq', L(0), D_RESET),     # 확인창: 배경 버튼을 만들지 않아 눌릴 수 없다.
        *count_nodes(reg(2), L(6)),
        *text('s10_confirm_title', 500, 580, 1150), *text('s10_confirm', 500, 440, 950),
        *button(S10_OK, 's10_ok', 360, 240, 185, 40, DANGER), *button(S10_CANCEL, 's10_cancel', 640, 240, 185, 40),
        op('else_try'), op('eq', L(0), D_RENAME),
        *text('s10_rename_prompt', 500, 560, 980),
        op('create_simple_text_box_overlay', L(9)), op('troop_set_slot', D, UI_SCREEN_OV + S10_BOX, L(9)),
        *place(L(9), 330, 420), *k.text_box(340), op('overlay_set_text', L(9), 5),
        *k.icon('save', 255, 313, 34), *button(S10_OK, 's10_rename_ok', 380, 310, 185, 40), *k.icon('cancel', 504, 313, 34), *button(S10_CANCEL, 's10_cancel', 630, 310, 185, 40),
        op('else_try'), op('eq', L(0), D_CLEAR),
        *count_nodes(reg(2), L(6)),
        *text('s10_clear_confirm', 500, 440, 950),
        *button(S10_OK, 's10_clear_ok', 360, 240, 200, 40, DANGER), *button(S10_CANCEL, 's10_cancel', 640, 240, 185, 40),
        op('else_try'), op('eq', L(0), D_CLONE),
        *text('s10_clone_prompt', 680, 460, 950),
        *tree_rows(True),
        *button(S10_CANCEL, 's10_cancel', 680, 300, 185, 40),
        op('else_try'),
        *k.rule(40, 616, 920), *k.rule(396, 92, 2, 518), *k.card(428, 476, 524, 128), *k.rule(428, 276, 524),
        *text('s10_title', 500, 692, 1200),
        *tree_rows(False),
        *tree_controls(),
    ]
    trees_load += [
        op('troop_get_slot', L(44), D, T_SHOWN),
        op('try_begin'), op('gt', L(44), 0),     # 보이는 트리가 없으면 상세와 동작 버튼을 만들지 않는다.
        op('store_add', reg(1), L(1), 1),       # 목록 검사(g_check)가 레지스터를 바꾸므로 다시 둔다.
        op('store_add', L(2), G_TREE_BASE, L(1)), op('troop_get_slot', L(3), D, L(2)),
        op('try_begin'), op('gt', L(3), 0),
        op('store_sub', L(4), L(3), 1), op('val_add', L(4), c['pool']), op('str_store_troop_name', 1, L(4)),
        op('else_try'), op('str_store_string', 1, q['none']),
        op('try_end'),
        *count_nodes(reg(2), L(6)),
        *count_edited(reg(3), 0, POOL, L(6)),
        *tree_name(5, L(1)),
        *k.icon('edit', 428, 417, 34), *k.icon('workshop', 708, 417, 34),
        *k.icon('rename', 428, 361, 34), *k.icon('active', 708, 361, 34),
        *k.icon('copy', 428, 305, 34),
        *k.icon('reset', 428, 213, 34), *k.icon('clear', 708, 213, 34),
        *text('s10_detail', 690, 511, 920),
        *button(S10_EDIT, 's10_edit', 566, 414, 212, 40), *button(S10_OPEN, 's10_open', 846, 414, 212, 40),
        *button(S10_RENAME, 's10_rename', 566, 358, 212, 40), *button(S10_ACTIVE, 's10_active', 846, 358, 212, 40),
        *button(S10_CLONE, 's10_clone', 566, 302, 212, 40),
        *button(S10_RESET, 's10_reset', 566, 210, 212, 40, DANGER), *button(S10_CLEAR, 's10_clear', 846, 210, 212, 40, DANGER),
        op('try_end'), *button(S10_BACK, 's10_back', 878, 24, 145, 38),
        op('try_end'),
        op('presentation_set_duration', 999999),
    ]
    keys = TREES + 13
    trees_event = [
        op('store_trigger_param_1', L(0)),
        op('troop_get_slot', L(1), D, UI_DIALOG), op('troop_get_slot', L(2), D, UI_S10_TREE),
        *[op('troop_get_slot', L(10 + k), D, UI_SCREEN_OV + k) for k in range(keys)],
        op('try_begin'), op('eq', L(1), D_RENAME),
        op('try_begin'), op('eq', L(0), L(10 + S10_BOX)), op('str_store_string', 7, 0),
        op('else_try'), op('eq', L(0), L(10 + S10_OK)),
        op('try_begin'), (NEG | o['str_is_empty'], 7),
        op('store_add', L(3), tree_names, L(2)), op('troop_set_name', L(3), 7), op('troop_set_plural_name', L(3), 7),
        op('troop_set_slot', D, UI_DIALOG, 0), op('display_message', q['s10_renamed']), open_trees,
        op('else_try'), op('display_message', q['ws_empty']),
        op('try_end'),
        op('else_try'), op('eq', L(0), L(10 + S10_CANCEL)), op('troop_set_slot', D, UI_DIALOG, 0), open_trees,
        op('try_end'),
        op('else_try'), op('eq', L(1), D_CLEAR),
        op('try_begin'), op('eq', L(0), L(10 + S10_OK)),
        op('call_script', sid['pctf_t_clear'], L(2)),
        op('troop_set_slot', D, UI_DIALOG, 0), op('display_message', q['s10_cleared']), open_trees,
        op('else_try'), op('eq', L(0), L(10 + S10_CANCEL)), op('troop_set_slot', D, UI_DIALOG, 0), open_trees,
        op('try_end'),
        op('else_try'), op('eq', L(1), D_CLONE),
        op('assign', L(6), -1),
        op('troop_get_slot', L(40), D, UI_T_PAGE), op('val_mul', L(40), TREE_ROWS),
        *[x for j in range(TREE_ROWS) for x in (op('try_begin'), op('eq', L(0), L(10 + j)), op('store_add', L(6), L(40), j), op('try_end'))],
        op('try_begin'), op('eq', L(0), L(10 + S10_PAGE)), *tree_page_next(L(41), L(42)), open_trees, op('try_end'),
        op('try_begin'), op('eq', L(0), L(10 + S10_PREV)), *tree_page_prev(L(41)), open_trees, op('try_end'),
        op('try_begin'), op('ge', L(6), 0),
        op('call_script', sid['pctf_t_clone'], L(2), L(6)), op('assign', L(7), reg(0)),
        op('try_begin'), op('eq', L(7), T_OK), op('troop_set_slot', D, UI_DIALOG, 0),
        op('troop_set_slot', D, UI_S10_TREE, L(6)), op('display_message', q['s10_cloned']), open_trees,
        op('else_try'), op('eq', L(7), T_E_NOT_EMPTY), op('display_message', q['t_err1']),
        op('else_try'), op('eq', L(7), T_E_POOL), op('display_message', q['t_err2']),
        op('else_try'), op('display_message', q['t_err3']),
        op('try_end'),
        op('else_try'), op('eq', L(0), L(10 + S10_CANCEL)), op('troop_set_slot', D, UI_DIALOG, 0), open_trees,
        op('try_end'),
        op('else_try'), op('eq', L(1), D_RESET),     # 저장된 다른 화면의 겹침 ID와 섞이지 않게 확인창 버튼만 본다.
        op('try_begin'), op('eq', L(0), L(10 + S10_OK)),
        op('store_add', L(3), L(2), 1),
        op('try_for_range', L(5), 0, POOL), *owned(L(5), L(3)),
        op('call_script', sid['pctf_reset_troop'], L(5)),
        op('try_end'),
        op('troop_set_slot', D, UI_DIALOG, 0),
        op('store_add', reg(1), L(2), 1), op('display_message', q['s10_done']), open_trees,
        op('else_try'), op('eq', L(0), L(10 + S10_CANCEL)),
        op('troop_set_slot', D, UI_DIALOG, 0), open_trees,
        op('try_end'),
        op('else_try'),
        op('assign', L(6), -1),
    ]
    trees_event += [op('troop_get_slot', L(40), D, UI_T_PAGE), op('val_mul', L(40), TREE_ROWS)]
    for j in range(TREE_ROWS):
        trees_event += [op('try_begin'), op('eq', L(0), L(10 + j)), op('store_add', L(6), L(40), j),
                        op('val_add', L(6), T_MAP), op('troop_get_slot', L(6), D, L(6)), op('try_end')]
    trees_event += [op('troop_get_slot', L(50 + k), D, T_OV + k) for k in range(T_KEYS)]
    shown_next = [op('troop_get_slot', L(41), D, UI_T_PAGE), op('troop_get_slot', L(42), D, T_SHOWN),
                  op('val_add', L(42), TREE_ROWS - 1), op('val_div', L(42), TREE_ROWS), op('val_add', L(41), 1),
                  op('try_begin'), op('ge', L(41), L(42)), op('assign', L(41), 0), op('try_end'),
                  op('troop_set_slot', D, UI_T_PAGE, L(41))]
    trees_event += [
        op('try_begin'), op('ge', L(6), 0), op('troop_set_slot', D, UI_S10_TREE, L(6)), open_trees,
        op('else_try'), op('eq', L(0), L(10 + S10_PAGE)), *shown_next, open_trees,
        op('else_try'), op('eq', L(0), L(10 + S10_PREV)), *tree_page_prev(L(41)), open_trees,
        op('else_try'), op('eq', L(0), L(50 + TK_FILTER)), op('troop_get_slot', L(3), D, T_FILTER), op('val_add', L(3), 1),
        op('store_mod', L(3), L(3), len(T_FILTERS)), op('troop_set_slot', D, T_FILTER, L(3)), op('troop_set_slot', D, UI_T_PAGE, 0), open_trees,
        op('else_try'), op('eq', L(0), L(50 + TK_SEARCH)), op('str_store_string', 6, 0), op('troop_set_name', search_trees, 6),
        op('else_try'), op('eq', L(0), L(50 + TK_FIND)), op('troop_set_slot', D, UI_T_PAGE, 0), open_trees,
        op('else_try'), op('eq', L(0), L(50 + TK_CLEAR)), op('str_store_string', 6, q['blank']), op('troop_set_name', search_trees, 6),
        op('troop_set_slot', D, UI_T_PAGE, 0), open_trees,
        op('else_try'), op('eq', L(0), L(10 + S10_OPEN)),
        op('troop_set_slot', D, UI_TREE, L(2)), op('troop_set_slot', D, UI_NODE, 0),
        op('store_add', L(3), G_TREE_BASE, L(2)), op('troop_get_slot', L(3), D, L(3)), op('store_add', L(4), L(2), 1),
        *ws_focus(o, c, L(3), L(4)),
        op('start_presentation', tagged('prsnt', workshop_id)),
        op('else_try'), op('eq', L(0), L(10 + S10_EDIT)),
        op('troop_set_slot', D, E_FROM, 0), op('call_script', sid['pctf_e_open'], L(2)), op('start_presentation', tagged('prsnt', editor_id)),
        op('else_try'), op('eq', L(0), L(10 + S10_RESET)),
        op('troop_set_slot', D, UI_DIALOG, D_RESET), open_trees,
        op('else_try'), op('eq', L(0), L(10 + S10_RENAME)),
        op('store_add', L(3), tree_names, L(2)), op('str_store_troop_name', 7, L(3)),
        op('troop_set_slot', D, UI_DIALOG, D_RENAME), open_trees,
        op('else_try'), op('eq', L(0), L(10 + S10_CLEAR)), op('troop_set_slot', D, UI_DIALOG, D_CLEAR), open_trees,
        op('else_try'), op('eq', L(0), L(10 + S10_CLONE)), op('troop_set_slot', D, UI_DIALOG, D_CLONE), open_trees,
        op('else_try'), op('eq', L(0), L(10 + S10_ACTIVE)), op('store_add', L(3), L(2), 1),
        op('troop_set_slot', D, ACTIVE_TREE, L(3)), op('display_message', q['s10_activated']), open_trees,
        op('else_try'), op('eq', L(0), L(10 + S10_BACK)), open_main,
        op('try_end'),
        op('try_end'),
    ]
    return main_load, main_event, trees_load, trees_event


def build_editor(o, c, editor_id, trees_id, workshop_id, check_id=0):
    """S11 트리 편집기의 (load, event) 연산을 만든다. 왼쪽 목록, 가운데 부모·선택·대상, 오른쪽 상세와 동작."""
    D, q, sid = c['data'], c['q'], c['sid']
    L = local
    neq = NEG | o['eq']
    lt = NEG | o['ge']

    k = Kit(o, c)
    k.L = L(16)
    op, place = k.op, k.place

    def text(label, x, y, sz=None, color=None):
        return [op('create_text_overlay', L(16), q[label], 16), *place(L(16), x, y),
                *(k.size(sz) if sz else []), *(k.color(color) if color is not None else [])]

    def action(key, label, x, y, w=185, h=38, color=None):
        """게임 기본 버튼."""
        return [op('create_game_button_overlay', L(16), q[label]),
                op('troop_set_slot', D, E_OV + key, L(16)), *k.size(w, h),
                *place(L(16), x, y), *(k.color(color) if color is not None else [])]

    def target(key_value, p_value, x, y, w=204, h=38):
        """병종 이름 버튼을 만들고 겹침 ID와 Pool 번호를 key 위치에 저장한다."""
        return [
            op('store_add', L(18), p_value, c['pool']), op('str_store_troop_name', 1, L(18)),
            op('create_game_button_overlay', L(16), q['e_name']),
            op('store_add', L(19), E_OV, key_value), op('troop_set_slot', D, L(19), L(16)),
            op('store_add', L(19), E_VAL, key_value), op('troop_set_slot', D, L(19), p_value),
            *k.size(w, h), *place(L(16), x, y),
        ]

    def node(dest, p):
        return [op('store_mul', dest, p, G_NODE_STRIDE), op('val_add', dest, G_NODE_BASE)]

    load = [
        op('set_fixed_point_multiplier', 1000),
        op('try_for_range', L(6), 0, E_KEYS),
        op('store_add', L(7), E_OV, L(6)), op('troop_set_slot', D, L(7), -1),
        op('try_end'),
        op('troop_get_slot', L(0), D, UI_S10_TREE), op('troop_get_slot', L(1), D, UI_E_NODE),
        op('troop_get_slot', L(2), D, UI_E_MODE), op('troop_get_slot', L(3), D, UI_E_PAGE),
        op('troop_get_slot', L(4), D, UI_E_DIRTY), op('store_add', L(5), L(0), 1),
        op('store_sub', L(21), L(1), 1),
        *k.frame('edit', bar=False),
        op('try_begin'), (lt, L(2), E_REMOVE), *k.bar(), op('try_end'),      # 확인창(제거·시작 지정·나가기)에서는 하단 바 띠를 만들지 않는다(DSN-42)
        op('try_begin'), op('eq', L(2), E_NORMAL),
        *k.rule(40, 616, 920), *k.rule(306, 92, 2, 518), *k.rule(742, 92, 2, 518),
        *k.icon('add', 754, 392, 32),
        op('try_begin'), op('gt', L(1), 0),
        *k.card(754, 468, 206, 142), *k.rule(760, 190, 194),
        *k.icon('link', 754, 348, 32), *k.icon('unlink', 754, 304, 32),
        *k.icon('root', 754, 260, 32), *k.icon('workshop', 754, 216, 32), *k.icon('remove', 754, 132, 32),      # 병종 편집 버튼의 아이콘은 066·067·069와 같은 모루(DSN-55)
        *k.card(378, 376, 292, 74), op('try_end'),
        op('else_try'), (lt, L(2), E_REMOVE),
        *k.rule(306, 92, 2, 578),
        op('try_end'),
        op('assign', reg(1), L(5)),
        op('store_add', L(40), c.get('tree_names', 0), L(0)), op('str_store_troop_name', 5, L(40)),
        op('try_begin'), op('eq', L(4), 1), *text('e_title_dirty', 500, 692, 1100, 0x8A4B08),
        op('else_try'), *text('e_title', 500, 692, 1150), op('try_end'),
        op('call_script', sid['pctf_g_check'], L(0)),
        op('store_add', L(30), G_TREE_BASE, L(0)), op('troop_get_slot', L(31), D, L(30)),
        op('try_begin'), op('gt', L(31), 0),
        op('store_sub', L(32), L(31), 1), op('val_add', L(32), c['pool']), op('str_store_troop_name', 1, L(32)),
        *text('e_root_ok', 540, 98, 880),      # 가장 긴 병종 이름으로도 왼쪽 끝이 알림 구역(x 360) 밖
        op('else_try'), *text('e_root_none', 540, 98, 880, 0x8A4B08), op('try_end'),
        op('str_store_troop_name', 9, c.get('search_holder', 0)), op('assign', L(44), 0),
        op('try_begin'), (NEG | o['str_is_empty'], 9), op('assign', L(44), 1), op('try_end'),
        op('try_begin'), op('eq', L(2), E_NORMAL),
        op('create_simple_text_box_overlay', L(16)), op('troop_set_slot', D, E_OV + K_SEARCH, L(16)),
        *place(L(16), 310, 631), *k.text_box(196), op('overlay_set_text', L(16), 9),
        op('create_text_overlay', L(16), q['search_hint'], 0), *place(L(16), 226, 636), *k.size(900),     # 라벨 '이름 검색'(DSN-40)
        *action(K_SEARCH_GO, 'e_search_go', 580, 630, 124, 36), *action(K_SEARCH_CLEAR, 'ws_clear', 726, 630, 144, 36),
        op('try_end'),
        op('try_begin'), (lt, L(2), E_REMOVE),      # 목록 화면
        op('troop_get_slot', L(43), D, UI_E_FILTER),
        op('try_begin'), op('eq', L(2), E_NORMAL),
        op('try_begin'), op('eq', L(43), 0), *action(K_FILTER, 'e_filter0', 128, 630, 172, 36), op('try_end'),
        op('try_begin'), op('eq', L(43), 1), *action(K_FILTER, 'e_filter1', 128, 630, 172, 36), op('try_end'),
        op('try_begin'), op('eq', L(43), 2), *action(K_FILTER, 'e_filter2', 128, 630, 172, 36), op('try_end'),
        op('try_begin'), op('eq', L(43), 3), *action(K_FILTER, 'e_filter3', 128, 630, 172, 36), op('try_end'),
        op('else_try'), op('eq', L(2), E_ADD), *text('e_list_add', 172, 636, 950),
        op('else_try'), op('eq', L(2), E_CONNECT), *text('e_list_connect', 172, 636, 950),
        op('else_try'), *text('e_list_disconnect', 172, 636, 950), op('try_end'),
        op('try_begin'), op('eq', L(2), E_CONNECT), op('call_script', sid['pctf_e_ancestors'], L(21)), op('try_end'),
        op('assign', L(6), 0), op('store_mul', L(7), L(3), E_ROWS),
        op('try_for_range', L(8), 0, POOL),
        *node(L(9), L(8)),
        op('troop_get_slot', L(10), D, L(9)),
        op('assign', L(11), 0),
        op('try_begin'), op('eq', L(2), E_NORMAL), op('eq', L(10), L(5)), op('assign', L(11), 1),
        op('assign', L(37), 0),
        op('try_for_range', L(38), 0, G_MAX_CHILDREN),
        op('store_add', L(39), L(9), N_CHILD), op('val_add', L(39), L(38)), op('troop_get_slot', L(39), D, L(39)),
        op('gt', L(39), 0), op('val_add', L(37), 1),
        op('try_end'),
        op('try_begin'), op('eq', L(43), 1), op('gt', L(31), 0),      # 미연결: Root에서 닿지 않음(g_check의 방문 표시)
        op('store_add', L(39), G_WORK, L(8)), op('troop_get_slot', L(39), D, L(39)),
        op('eq', L(39), 1), op('assign', L(11), 0),
        op('else_try'), op('eq', L(43), 2), op('gt', L(37), 0), op('assign', L(11), 0),
        op('else_try'), op('eq', L(43), 3), (lt, L(37), 2), op('assign', L(11), 0),
        op('try_end'),
        op('try_begin'), op('eq', L(44), 1), op('store_add', L(39), L(8), c['pool']), op('str_store_troop_name', 8, L(39)),
        (NEG | o['str_contains'], 8, 9, 1), op('assign', L(11), 0), op('try_end'),
        op('else_try'), op('eq', L(2), E_ADD), op('eq', L(10), 0), op('assign', L(11), 1),
        op('else_try'), op('eq', L(2), E_CONNECT), op('eq', L(10), L(5)),
        op('store_add', L(13), G_WORK, L(8)), op('troop_get_slot', L(13), D, L(13)), op('eq', L(13), 0),
        op('store_add', L(13), L(8), 1), (neq, L(13), L(31)),
        op('assign', L(42), 0),
        op('store_mul', L(14), L(21), G_NODE_STRIDE), op('val_add', L(14), G_NODE_BASE + N_CHILD),
        op('try_for_range', L(15), 0, G_MAX_CHILDREN),
        op('store_add', L(20), L(14), L(15)), op('troop_get_slot', L(20), D, L(20)),
        op('eq', L(20), L(13)), op('assign', L(42), 1),
        op('try_end'),
        op('eq', L(42), 0), op('assign', L(11), 1),
        op('else_try'), op('eq', L(2), E_DISCONNECT),
        op('store_add', L(13), L(8), 1), op('store_mul', L(14), L(21), G_NODE_STRIDE),
        op('val_add', L(14), G_NODE_BASE + N_CHILD),
        op('try_for_range', L(15), 0, G_MAX_CHILDREN),
        op('store_add', L(20), L(14), L(15)), op('troop_get_slot', L(20), D, L(20)),
        op('eq', L(20), L(13)), op('assign', L(11), 1),
        op('try_end'),
        op('try_end'),
        op('eq', L(11), 1),
        op('store_sub', L(12), L(6), L(7)), op('val_add', L(6), 1),
        op('ge', L(12), 0), op('gt', E_ROWS, L(12)),
        op('store_mul', L(17), L(12), 52), op('store_sub', L(17), 568, L(17)),
        *target(L(12), L(8), 172, L(17), LIST_BTN_W, 38),
        op('try_begin'), op('eq', L(8), L(21)), op('eq', L(2), E_NORMAL),
        *k.color(RED), op('val_add', L(17), 7), *text('e_mark', 34, L(17), 950, RED), op('try_end'),
        op('try_end'),
        op('try_begin'), op('eq', L(6), 0), (neq, L(2), E_NORMAL), *text('e_no_candidates', 620, 420, 920, MUTED), op('try_end'),
        op('store_add', reg(2), L(6), E_ROWS - 1), op('val_div', reg(2), E_ROWS), op('val_max', reg(2), 1),
        op('store_add', reg(1), L(3), 1),
        *text('e_page', 172, 33, 850, INK),
        op('try_begin'), op('gt', L(3), 0), *action(K_PREV, 'e_prev', 80, 24, 82, 38), op('try_end'),
        op('store_add', L(33), L(3), 1), op('val_mul', L(33), E_ROWS),
        op('try_begin'), op('gt', L(6), L(33)), *action(K_NEXT, 'e_next', 264, 24, 82, 38), op('try_end'),
        op('try_end'),
    ]

    center = [
        op('try_begin'), (neq, L(2), E_NORMAL),
        op('else_try'), op('eq', L(1), 0), op('eq', L(6), 0), *text('e_no_candidates', 524, 420, 920, MUTED),
        op('else_try'), op('eq', L(1), 0), *text('e_nosel', 524, 420, 950, MUTED),
        op('else_try'),
        *text('e_parents', 524, 582, 900),
        op('assign', L(37), 0),     # 표시할 부모 수를 먼저 세어 가운데 정렬한다.
        op('try_for_range', L(23), 0, POOL),
        *node(L(24), L(23)),
        op('try_for_range', L(25), 0, G_MAX_CHILDREN),
        op('store_add', L(26), L(24), N_CHILD), op('val_add', L(26), L(25)),
        op('troop_get_slot', L(27), D, L(26)), op('eq', L(27), L(1)),
        op('val_add', L(37), 1),
        op('try_end'),
        op('try_end'),
        op('try_begin'), op('gt', L(37), E_PARENTS), op('assign', L(37), E_PARENTS), op('try_end'),
        op('assign', L(22), 0),
        op('try_for_range', L(23), 0, POOL),
        *node(L(24), L(23)),
        op('try_for_range', L(25), 0, G_MAX_CHILDREN),
        op('store_add', L(26), L(24), N_CHILD), op('val_add', L(26), L(25)),
        op('troop_get_slot', L(27), D, L(26)), op('eq', L(27), L(1)),
        op('try_begin'), op('gt', E_PARENTS, L(22)),
        op('store_mul', L(28), L(22), 2), op('val_add', L(28), 1), op('val_sub', L(28), L(37)),
        op('store_add', L(29), K_PARENT, L(22)),
        op('try_begin'), op('eq', L(37), 3),
        op('val_mul', L(28), 70), op('val_add', L(28), 524),
        *target(L(29), L(23), L(28), 532, 136, 36),
        op('else_try'), op('eq', L(37), 2),
        op('val_mul', L(28), 107), op('val_add', L(28), 524),
        *target(L(29), L(23), L(28), 532, 206, 36),
        op('else_try'),
        *target(L(29), L(23), 524, 532, 244, 36),
        op('try_end'),
        op('try_end'),
        op('val_add', L(22), 1),
        op('try_end'),
        op('try_end'),
        op('try_begin'), op('eq', L(22), 0), *text('e_no_parent', 524, 540, 900, MUTED),
        op('else_try'), op('gt', L(22), E_PARENTS), op('store_sub', reg(1), L(22), E_PARENTS),
        *text('e_more_parents', 524, 502, 800, MUTED), op('try_end'),
        *text('e_down', 524, 466, 900, MUTED),
        *text('e_selected', 524, 422, 820, MUTED),
        op('store_add', L(18), L(21), c['pool']), op('str_store_troop_name', 1, L(18)),
        *text('e_name', 524, 388, 1000, RED),
        *text('e_down', 524, 344, 900, MUTED),
        *text('e_targets', 524, 314, 900),
        *node(L(24), L(21)),
        op('assign', L(29), 0),
        op('try_for_range', L(25), 0, G_MAX_CHILDREN),
        op('store_add', L(26), L(24), N_CHILD), op('val_add', L(26), L(25)),
        op('troop_get_slot', L(27), D, L(26)), op('gt', L(27), 0), op('val_sub', L(27), 1),
        op('store_mul', L(41), L(29), 44), op('store_sub', L(41), 268, L(41)),
        op('store_add', L(34), K_CHILD, L(29)),
        *target(L(34), L(27), 524, L(41), 244, 36),
        op('val_add', L(29), 1),
        op('try_end'),
        op('try_begin'), op('eq', L(29), 0), *text('e_no_target', 524, 268, 900, MUTED), op('try_end'),
        # 오른쪽 상세
        op('assign', reg(3), L(29)), op('assign', reg(2), L(22)),
        op('store_add', L(18), L(21), c['pool']), op('str_store_troop_name', 1, L(18)),
        op('store_character_level', reg(1), L(18)),
        op('store_mul', L(35), L(21), PROFILE_STRIDE), op('val_add', L(35), PROFILE_BASE + F_TYPE),
        op('troop_get_slot', L(36), D, L(35)),
    ]
    for j in range(len(TYPE_NAMES)):
        center += [op('try_begin'), op('eq', L(36), j), op('str_store_string', 2, q[f'type{j}']), op('try_end')]
    center += [*text('e_detail', 857, 502, 860), op('try_end')]
    load += center
    labels = (('e_add', K_ADD), ('e_link', K_LINK), ('e_unlink', K_UNLINK), ('e_remove', K_REMOVE), ('e_root', K_ROOT),
              ('e_troop', K_TROOP), ('e_check', K_CHECK), ('e_apply', K_APPLY), ('e_back', K_BACK))
    load += [op('try_begin'), op('eq', L(2), E_NORMAL)]
    spots = [(872, 390, 176, 36, None), (872, 346, 176, 36, None), (872, 302, 176, 36, None),
             (872, 130, 176, 36, DANGER), (872, 258, 176, 36, None), (872, 214, 176, 36, None),
             (470, 24, 155, 38, None), (674, 24, 155, 38, None), (878, 24, 145, 38, None)]
    load += [*k.icon('check', 360, 27, 32), *k.icon('save', 564, 27, 32)]
    for (label, key), (x, y, w, h, col) in zip(labels, spots):
        control = action(key, label, x, y, w, h, col)
        if key in (K_LINK, K_UNLINK, K_REMOVE, K_ROOT, K_TROOP):
            control = [op('try_begin'), op('gt', L(1), 0), *control, op('try_end')]
        load += control
    load += [
        op('else_try'), op('eq', L(2), E_ADD), op('try_begin'), op('gt', L(6), 0), *text('e_prompt_add', 620, 420, 950), op('try_end'), *action(K_CANCEL, 'e_cancel', 620, 320, 160, 40),
        op('else_try'), op('eq', L(2), E_CONNECT),
        op('store_add', L(18), L(21), c['pool']), op('str_store_troop_name', 1, L(18)),
        op('try_begin'), op('gt', L(6), 0), *text('e_prompt_connect', 620, 420, 950), op('try_end'), *action(K_CANCEL, 'e_cancel', 620, 320, 160, 40),
        op('else_try'), op('eq', L(2), E_DISCONNECT),
        op('store_add', L(18), L(21), c['pool']), op('str_store_troop_name', 1, L(18)),
        op('try_begin'), op('gt', L(6), 0), *text('e_prompt_disconnect', 620, 420, 950), op('try_end'), *action(K_CANCEL, 'e_cancel', 620, 320, 160, 40),
        op('else_try'), op('eq', L(2), E_REMOVE),
        op('store_add', L(18), L(21), c['pool']), op('str_store_troop_name', 1, L(18)),
        *text('e_confirm_remove', 500, 430, 950),
        *action(K_OK, 'e_confirm_remove_ok', 360, 240, 185, 40, DANGER), *action(K_CANCEL, 'e_cancel', 640, 240, 185, 40),
        op('else_try'), op('eq', L(2), E_ROOT),
        op('store_add', L(18), L(21), c['pool']), op('str_store_troop_name', 1, L(18)),
        *text('e_confirm_root', 500, 430, 950),
        *action(K_OK, 'e_confirm_root_ok', 360, 240, 195, 40), *action(K_CANCEL, 'e_cancel', 640, 240, 185, 40),
        op('else_try'),
        *text('e_confirm_leave', 500, 430, 950),
        *action(K_OK, 'e_leave_save', 250, 260, 190, 40), *action(K_DISCARD, 'e_leave_discard', 500, 260, 190, 40, DANGER),
        *action(K_CANCEL, 'e_leave_stay', 750, 260, 190, 40),
        op('try_end'),
        op('presentation_set_duration', 999999),
    ]

    refresh = op('start_presentation', tagged('prsnt', editor_id))

    def set_mode(m):
        return [op('troop_set_slot', D, UI_E_MODE, m), op('troop_set_slot', D, UI_E_PAGE, 0)]

    back_to_list = [op('troop_set_slot', D, UI_E_MODE, E_NORMAL), op('call_script', sid['pctf_e_focus'])]

    # 선택 노드의 대상 수를 L(13)에 넣는다.
    count_children = [
        op('store_sub', L(11), L(2), 1), *node(L(12), L(11)), op('assign', L(13), 0),
        op('try_for_range', L(14), 0, G_MAX_CHILDREN),
        op('store_add', L(15), L(12), N_CHILD), op('val_add', L(15), L(14)),
        op('troop_get_slot', L(15), D, L(15)), op('gt', L(15), 0), op('val_add', L(13), 1),
        op('try_end'),
    ]

    def report(code):
        out = []
        for j in range(1, 10):
            out += [op('try_begin'), op('eq', code, j), op('display_message', q[f'e_err{j}']), op('try_end')]
        return out

    go = [      # 저장된 이동 목적지로 간다.
        op('troop_get_slot', L(7), D, UI_E_LEAVE),
        op('troop_set_slot', D, UI_E_MODE, E_NORMAL),
        op('try_begin'), op('eq', L(7), 1),
        op('store_sub', L(8), L(2), 1),
        op('try_begin'), op('ge', L(8), WIRED), op('troop_set_slot', D, UI_TREE, TREES),
        op('store_sub', L(9), L(8), WIRED), op('troop_set_slot', D, UI_NODE, L(9)),
        op('else_try'), op('store_div', L(9), L(8), NODES), op('troop_set_slot', D, UI_TREE, L(9)),
        op('store_mod', L(9), L(8), NODES), op('troop_set_slot', D, UI_NODE, L(9)),
        op('try_end'),
        op('store_add', L(9), L(4), 1), *ws_focus(o, c, L(2), L(9)),
        op('start_presentation', tagged('prsnt', workshop_id)),
        op('else_try'), op('troop_slot_eq', D, E_FROM, 1), op('start_presentation', tagged('prsnt', check_id)),
        op('else_try'), op('start_presentation', tagged('prsnt', trees_id)),
        op('try_end'),
    ]

    def leave(dest):
        return [
            op('troop_set_slot', D, UI_E_LEAVE, dest),
            op('try_begin'), op('eq', L(3), 1), op('troop_set_slot', D, UI_E_MODE, E_LEAVE), refresh,
            op('else_try'), *go,
            op('try_end'),
        ]

    def need_sel(body):
        return [op('try_begin'), op('gt', L(2), 0), *body,
                op('else_try'), op('display_message', q['e_need_sel']), op('try_end')]

    event = [
        op('store_trigger_param_1', L(0)),
        op('troop_get_slot', L(1), D, UI_E_MODE), op('troop_get_slot', L(2), D, UI_E_NODE),
        op('troop_get_slot', L(3), D, UI_E_DIRTY), op('troop_get_slot', L(4), D, UI_S10_TREE),
        op('assign', L(5), -1),     # 누른 병종 버튼의 Pool 번호
        op('try_for_range', L(6), 0, K_CHILD + E_CHILDREN),
        op('store_add', L(7), E_OV, L(6)), op('troop_get_slot', L(8), D, L(7)),
        op('eq', L(8), L(0)),
        op('store_add', L(7), E_VAL, L(6)), op('troop_get_slot', L(5), D, L(7)),
        op('try_end'),
    ]
    ov = lambda key: [op('troop_get_slot', L(10), D, E_OV + key), op('eq', L(0), L(10))]
    event += [
        op('try_begin'), op('eq', L(1), E_NORMAL),
        op('try_begin'), op('ge', L(5), 0), op('store_add', L(6), L(5), 1),
        op('troop_set_slot', D, UI_E_NODE, L(6)), refresh,
        op('else_try'), *ov(K_FILTER), op('troop_get_slot', L(6), D, UI_E_FILTER), op('val_add', L(6), 1),
        op('store_mod', L(6), L(6), len(E_FILTERS)), op('troop_set_slot', D, UI_E_FILTER, L(6)),
        op('troop_set_slot', D, UI_E_PAGE, 0), refresh,
        op('else_try'), *ov(K_SEARCH), op('str_store_string', 7, 0), op('troop_set_name', c.get('search_holder', 0), 7),
        op('else_try'), *ov(K_SEARCH_GO), op('troop_set_slot', D, UI_E_PAGE, 0), refresh,
        op('else_try'), *ov(K_SEARCH_CLEAR), op('str_store_string', 7, q['blank']),
        op('troop_set_name', c.get('search_holder', 0), 7), op('troop_set_slot', D, UI_E_PAGE, 0), refresh,
        op('else_try'), *ov(K_ADD), *set_mode(E_ADD), refresh,
        op('else_try'), *ov(K_LINK), *need_sel([*count_children,
                                                 op('try_begin'), op('ge', L(13), G_MAX_CHILDREN),
                                                 op('display_message', q['e_err5']),
                                                 op('else_try'), *set_mode(E_CONNECT), refresh, op('try_end')]),
        op('else_try'), *ov(K_UNLINK), *need_sel([*count_children,
                                                   op('try_begin'), op('eq', L(13), 0),
                                                   op('display_message', q['e_no_children']),
                                                   op('else_try'), *set_mode(E_DISCONNECT), refresh, op('try_end')]),
        op('else_try'), *ov(K_REMOVE), *need_sel([op('troop_set_slot', D, UI_E_MODE, E_REMOVE), refresh]),
        op('else_try'), *ov(K_ROOT), *need_sel([
            op('store_sub', L(11), L(2), 1), *node(L(12), L(11)),
            op('store_add', L(13), L(12), N_PARENTS), op('troop_get_slot', L(13), D, L(13)),
            op('store_add', L(14), G_TREE_BASE, L(4)), op('troop_get_slot', L(14), D, L(14)),
            op('try_begin'), op('eq', L(14), L(2)), op('display_message', q['e_already_root']),
            op('else_try'), op('gt', L(13), 0), op('display_message', q['e_root_has_parent']),
            op('else_try'), op('troop_set_slot', D, UI_E_MODE, E_ROOT), refresh,
            op('try_end')]),
        op('else_try'), *ov(K_TROOP), *need_sel(leave(1)),
        op('else_try'), *ov(K_CHECK), op('call_script', sid['pctf_g_check'], L(4)), op('display_message', q['e_checked']),
        op('else_try'), *ov(K_APPLY),
        op('call_script', sid['pctf_e_snapshot']), op('troop_set_slot', D, UI_E_DIRTY, 0),
        op('display_message', q['e_applied']), refresh,
        op('else_try'), *ov(K_BACK), *leave(0),
        op('else_try'), *ov(K_PREV), op('troop_get_slot', L(6), D, UI_E_PAGE), op('val_sub', L(6), 1),
        op('val_max', L(6), 0), op('troop_set_slot', D, UI_E_PAGE, L(6)), refresh,
        op('else_try'), *ov(K_NEXT), op('troop_get_slot', L(6), D, UI_E_PAGE), op('val_add', L(6), 1),
        op('troop_set_slot', D, UI_E_PAGE, L(6)), refresh,
        op('try_end'),
        op('else_try'), op('eq', L(1), E_ADD),
        op('try_begin'), op('ge', L(5), 0),
        op('call_script', sid['pctf_g_add'], L(4), L(5)), op('assign', L(6), reg(0)),
        op('try_begin'), op('eq', L(6), G_OK), op('store_add', L(7), L(5), 1), op('troop_set_slot', D, UI_E_NODE, L(7)),
        op('troop_set_slot', D, UI_E_DIRTY, 1), *back_to_list, refresh,
        op('else_try'), *report(L(6)), op('try_end'),
        op('else_try'), *ov(K_PREV), op('troop_get_slot', L(6), D, UI_E_PAGE), op('val_sub', L(6), 1),
        op('val_max', L(6), 0), op('troop_set_slot', D, UI_E_PAGE, L(6)), refresh,
        op('else_try'), *ov(K_NEXT), op('troop_get_slot', L(6), D, UI_E_PAGE), op('val_add', L(6), 1),
        op('troop_set_slot', D, UI_E_PAGE, L(6)), refresh,
        op('else_try'), *ov(K_CANCEL), *back_to_list, refresh,
        op('try_end'),
        op('else_try'), op('eq', L(1), E_CONNECT),
        op('try_begin'), op('ge', L(5), 0), op('store_sub', L(9), L(2), 1),
        op('call_script', sid['pctf_g_connect'], L(9), L(5)), op('assign', L(6), reg(0)),
        op('try_begin'), op('eq', L(6), G_OK), op('store_add', L(7), L(5), 1), op('troop_set_slot', D, UI_E_NODE, L(7)),
        op('troop_set_slot', D, UI_E_DIRTY, 1), op('display_message', q['e_linked']), *back_to_list, refresh,
        op('else_try'), *report(L(6)), op('try_end'),
        op('else_try'), *ov(K_PREV), op('troop_get_slot', L(6), D, UI_E_PAGE), op('val_sub', L(6), 1),
        op('val_max', L(6), 0), op('troop_set_slot', D, UI_E_PAGE, L(6)), refresh,
        op('else_try'), *ov(K_NEXT), op('troop_get_slot', L(6), D, UI_E_PAGE), op('val_add', L(6), 1),
        op('troop_set_slot', D, UI_E_PAGE, L(6)), refresh,
        op('else_try'), *ov(K_CANCEL), *back_to_list, refresh,
        op('try_end'),
        op('else_try'), op('eq', L(1), E_DISCONNECT),
        op('try_begin'), op('ge', L(5), 0), op('store_sub', L(9), L(2), 1),
        op('call_script', sid['pctf_g_disconnect'], L(9), L(5)), op('assign', L(6), reg(0)),
        op('try_begin'), op('eq', L(6), G_OK), op('troop_set_slot', D, UI_E_DIRTY, 1), *back_to_list, refresh,
        op('else_try'), *report(L(6)), op('try_end'),
        op('else_try'), *ov(K_CANCEL), *back_to_list, refresh,
        op('try_end'),
        op('else_try'), op('eq', L(1), E_REMOVE),
        op('try_begin'), *ov(K_OK), op('store_sub', L(9), L(2), 1),
        op('call_script', sid['pctf_g_remove'], L(9)), op('assign', L(6), reg(0)),
        op('try_begin'), op('eq', L(6), G_OK), op('troop_set_slot', D, UI_E_NODE, 0), op('troop_set_slot', D, UI_E_DIRTY, 1),
        op('else_try'), *report(L(6)), op('try_end'),
        *back_to_list, refresh,
        op('else_try'), *ov(K_CANCEL), op('troop_set_slot', D, UI_E_MODE, E_NORMAL), refresh,
        op('try_end'),
        op('else_try'), op('eq', L(1), E_ROOT),
        op('try_begin'), *ov(K_OK), op('store_sub', L(9), L(2), 1),
        op('call_script', sid['pctf_g_set_root'], L(4), L(9)), op('assign', L(6), reg(0)),
        op('try_begin'), op('eq', L(6), G_OK), op('troop_set_slot', D, UI_E_DIRTY, 1),
        op('else_try'), *report(L(6)), op('try_end'),
        op('troop_set_slot', D, UI_E_MODE, E_NORMAL), refresh,
        op('else_try'), *ov(K_CANCEL), op('troop_set_slot', D, UI_E_MODE, E_NORMAL), refresh,
        op('try_end'),
        op('else_try'), op('eq', L(1), E_LEAVE),
        op('try_begin'), *ov(K_OK),
        op('call_script', sid['pctf_e_snapshot']), op('troop_set_slot', D, UI_E_DIRTY, 0), *go,
        op('else_try'), *ov(K_DISCARD),
        op('call_script', sid['pctf_e_restore']), op('troop_set_slot', D, UI_E_DIRTY, 0), *go,
        op('else_try'), *ov(K_CANCEL), op('troop_set_slot', D, UI_E_MODE, E_NORMAL), refresh,
        op('try_end'),
        op('try_end'),
    ]
    return load, event


def build_upgrade(o, c, upgrade_id, main_id):
    """S33 전용 승급의 (load, event) 연산을 만든다. 게임 기본 버튼을 기본 크기로 쓴다."""
    D, q, sid = c['data'], c['q'], c['sid']
    party = tagged('party', c['main_party'])
    L = local
    lt = NEG | o['ge']

    k = Kit(o, c)
    k.L = L(16)
    op, place = k.op, k.place

    def text(label, x, y, sz=None, color=None):
        return [op('create_text_overlay', L(16), q[label], 16), *place(L(16), x, y),
                *(k.size(sz) if sz else []), *(k.color(color) if color is not None else [])]

    def action(key, label, x, y, w=145, h=38, color=None):
        return [op('create_game_button_overlay', L(16), q[label]),
                op('troop_set_slot', D, U_OV + key, L(16)), *k.size(w, h),
                *place(L(16), x, y), *(k.color(color) if color is not None else [])]

    def target(key_value, p_value, x, y, w=220, h=38):
        return [
            op('store_add', L(18), p_value, c['pool']), op('str_store_troop_name', 1, L(18)),
            op('create_game_button_overlay', L(16), q['e_name']),
            op('store_add', L(19), U_OV, key_value), op('troop_set_slot', D, L(19), L(16)),
            op('store_add', L(19), U_VAL, key_value), op('troop_set_slot', D, L(19), p_value),
            *k.size(w, h), *place(L(16), x, y),
        ]

    load = [
        op('set_fixed_point_multiplier', 1000),
        op('try_for_range', L(0), 0, U_KEYS),
        op('store_add', L(1), U_OV, L(0)), op('troop_set_slot', D, L(1), -1),
        op('try_end'),
        op('troop_get_slot', L(1), D, UI_U_TROOP), op('troop_get_slot', L(2), D, UI_U_TARGET),
        op('troop_get_slot', L(3), D, UI_U_QTY), op('troop_get_slot', L(4), D, UI_U_PAGE),
        # 파티에서 사라진 병종의 선택을 해제한다.
        op('try_begin'), op('gt', L(1), 0), op('store_sub', L(5), L(1), 1),
        op('call_script', sid['pctf_u_find'], L(5)),
        op('try_begin'), (lt, reg(0), 0), op('assign', L(1), 0), op('assign', L(2), 0),
        op('troop_set_slot', D, UI_U_TROOP, 0), op('troop_set_slot', D, UI_U_TARGET, 0),
        op('try_end'),
        op('try_end'),
        *k.frame('promote'),
        *k.rule(398, 92, 2, 578),
        op('try_begin'), op('gt', L(1), 0),
        *k.card(418, 496, 536, 156), *k.rule(418, 314, 536),
        op('try_end'),
        *text('u_title', 500, 692, 1200),
        *text('u_list', 216, 642, 880),
        op('assign', L(6), 0), op('store_mul', L(7), L(4), U_ROWS),
        op('party_get_num_companion_stacks', L(8), party),
        op('try_for_range', L(9), 0, L(8)),
        op('party_stack_get_troop_id', L(10), party, L(9)),
        op('ge', L(10), c['pool']), op('gt', c['pool'] + POOL, L(10)),
        op('store_sub', L(11), L(10), c['pool']),
        op('store_sub', L(12), L(6), L(7)), op('val_add', L(6), 1),
        op('ge', L(12), 0), op('gt', U_ROWS, L(12)),
        op('store_mul', L(17), L(12), 54), op('store_sub', L(17), 584, L(17)),
        *target(L(12), L(11), 172, L(17), LIST_BTN_W, 38),
        op('store_add', L(13), L(11), 1),
        op('try_begin'), op('eq', L(13), L(1)), *k.color(RED), op('try_end'),
        op('val_add', L(17), 7),
        op('party_stack_get_num_upgradeable', reg(1), party, L(9)),
        op('party_stack_get_size', reg(2), party, L(9)),
        *text('u_row', 348, L(17), 900),
        op('try_begin'), op('gt', reg(1), 0), *k.color(GREEN), op('else_try'), *k.color(MUTED), op('try_end'),
        op('try_begin'), op('eq', L(13), L(1)), *text('e_mark', 34, L(17), 950, RED), op('try_end'),
        op('try_end'),
        op('try_begin'), op('eq', L(6), 0), *text('u_none', 686, 420, 950, MUTED), op('try_end'),
        op('store_add', reg(2), L(6), U_ROWS - 1), op('val_div', reg(2), U_ROWS), op('val_max', reg(2), 1),
        op('store_add', reg(1), L(4), 1),
        *text('e_page', 194, 33, 850, INK),
        op('try_begin'), op('gt', L(4), 0), *action(K_U_PREV, 'e_prev', 88, 24, 96, 38), op('try_end'),
        op('store_add', L(14), L(4), 1), op('val_mul', L(14), U_ROWS),
        op('try_begin'), op('gt', L(6), L(14)), *action(K_U_NEXT, 'e_next', 300, 24, 96, 38), op('try_end'),
        op('try_begin'), op('eq', L(1), 0),
        op('try_begin'), op('gt', L(6), 0), *text('u_nosel', 686, 420, 950, MUTED), op('try_end'),
        op('else_try'),
        op('store_sub', L(5), L(1), 1),
        op('call_script', sid['pctf_u_find'], L(5)),
        op('assign', L(20), reg(1)), op('assign', L(21), reg(2)), op('assign', L(22), reg(3)),
        op('call_script', sid['pctf_u_cost'], L(5)), op('assign', reg(4), reg(0)), op('assign', L(23), reg(0)),
        op('assign', reg(1), L(20)), op('assign', reg(2), L(21)), op('assign', reg(3), L(22)),
        op('store_add', L(18), L(5), c['pool']), op('str_store_troop_name', 1, L(18)),
        *text('u_info', 686, 535, 900),
        *text('u_targets', 686, 434, 920),
        # 대상 버튼. 현재 선택이 대상이 아니면 첫 대상을 고른다.
        op('store_mul', L(24), L(5), G_NODE_STRIDE), op('val_add', L(24), G_NODE_BASE + N_CHILD),
        op('assign', L(25), 0), op('assign', L(26), 0), op('assign', L(27), 0),
        op('try_for_range', L(28), 0, G_MAX_CHILDREN),
        op('store_add', L(29), L(24), L(28)), op('troop_get_slot', L(29), D, L(29)), op('gt', L(29), 0),
        op('val_add', L(25), 1),
        op('try_begin'), op('eq', L(26), 0), op('assign', L(26), L(29)), op('try_end'),
        op('try_begin'), op('eq', L(29), L(2)), op('assign', L(27), 1), op('try_end'),
        op('try_end'),
        op('try_begin'), op('eq', L(27), 0), op('assign', L(2), L(26)), op('troop_set_slot', D, UI_U_TARGET, L(2)), op('try_end'),
        op('assign', L(30), 0),
        op('try_for_range', L(28), 0, G_MAX_CHILDREN),
        op('store_add', L(29), L(24), L(28)), op('troop_get_slot', L(29), D, L(29)), op('gt', L(29), 0),
        op('store_sub', L(31), L(29), 1),
        op('store_mod', L(32), L(30), 2), op('store_div', L(33), L(30), 2),
        op('try_begin'), op('eq', L(33), 0), op('assign', L(34), L(25)),
        op('try_begin'), op('gt', L(34), 2), op('assign', L(34), 2), op('try_end'),
        op('else_try'), op('store_sub', L(34), L(25), 2),
        op('try_end'),
        op('try_begin'), op('eq', L(34), 1), op('assign', L(35), 686),
        op('else_try'), op('store_mul', L(35), L(32), 264), op('val_add', L(35), 554),
        op('try_end'),
        op('store_mul', L(36), L(33), 50), op('store_sub', L(36), 384, L(36)),
        op('store_add', L(37), K_U_TARGET, L(30)),
        *target(L(37), L(31), L(35), L(36), LIST_BTN_W, 38),
        op('try_begin'), op('eq', L(29), L(2)), *k.color(RED), op('try_end'),
        op('val_add', L(30), 1),
        op('try_end'),
        op('try_begin'), op('eq', L(25), 0), *text('u_no_target', 686, 392, 900, MUTED),
        op('else_try'),
        op('call_script', sid['pctf_u_max'], L(5)), op('assign', L(39), reg(0)),
        op('try_begin'), op('gt', L(3), L(39)), op('assign', L(3), L(39)), op('try_end'),
        op('try_begin'), (lt, L(3), 1), op('gt', L(39), 0), op('assign', L(3), 1), op('try_end'),
        op('troop_set_slot', D, UI_U_QTY, L(3)),
        op('assign', reg(1), L(3)), op('assign', reg(2), L(39)),
        *text('u_qty', 686, 276, 950),
        *action(K_U_MINUS, 'u_minus', 526, 222, 130, 38), *action(K_U_PLUS, 'u_plus', 686, 222, 130, 38),
        *action(K_U_MAX, 'u_max', 846, 222, 130, 38),
        op('store_mul', reg(1), L(3), L(23)), op('store_troop_gold', reg(2), c['player']),
        *text('u_total', 686, 178, 920),
        *k.icon('promote', 540, 117, 36),
        *action(K_U_DO, 'u_do', 686, 114, 225, 42),
        op('try_end'),
        op('try_end'),
        *action(K_U_BACK, 'e_back', 878, 24, 145, 38),
        op('presentation_set_duration', 999999),
    ]

    refresh = op('start_presentation', tagged('prsnt', upgrade_id))

    def ov(key):
        return [op('troop_get_slot', L(10), D, U_OV + key), op('eq', L(0), L(10))]

    event = [
        op('store_trigger_param_1', L(0)),
        op('troop_get_slot', L(1), D, UI_U_TROOP), op('troop_get_slot', L(2), D, UI_U_TARGET),
        op('troop_get_slot', L(3), D, UI_U_QTY),
        op('assign', L(4), -1), op('assign', L(5), -1),
        op('try_for_range', L(6), 0, K_U_TARGET + U_TARGETS),
        op('store_add', L(7), U_OV, L(6)), op('troop_get_slot', L(8), D, L(7)), op('eq', L(8), L(0)),
        op('assign', L(5), L(6)),
        op('store_add', L(7), U_VAL, L(6)), op('troop_get_slot', L(4), D, L(7)),
        op('try_end'),
        op('store_sub', L(9), L(1), 1),
        op('try_begin'), op('ge', L(5), K_U_TARGET),      # 승급 대상 선택
        op('store_add', L(11), L(4), 1), op('troop_set_slot', D, UI_U_TARGET, L(11)), refresh,
        op('else_try'), op('ge', L(5), 0),               # 파티 병종 선택
        op('store_add', L(11), L(4), 1), op('troop_set_slot', D, UI_U_TROOP, L(11)),
        op('troop_set_slot', D, UI_U_TARGET, 0), op('troop_set_slot', D, UI_U_QTY, 1), refresh,
        op('else_try'), *ov(K_U_MINUS), op('val_sub', L(3), 1), op('val_max', L(3), 1),
        op('troop_set_slot', D, UI_U_QTY, L(3)), refresh,
        op('else_try'), *ov(K_U_PLUS), op('val_add', L(3), 1), op('troop_set_slot', D, UI_U_QTY, L(3)), refresh,
        op('else_try'), *ov(K_U_MAX), op('call_script', sid['pctf_u_max'], L(9)),
        op('troop_set_slot', D, UI_U_QTY, reg(0)), refresh,
        op('else_try'), *ov(K_U_DO),
        op('try_begin'), op('eq', L(2), 0), op('display_message', q['u_need_target']),
        op('else_try'),
        op('store_sub', L(11), L(2), 1),
        op('call_script', sid['pctf_u_do'], L(9), L(11), L(3)), op('assign', L(12), reg(0)),
        op('try_begin'), op('eq', L(12), U_OK),
        op('store_add', L(13), L(9), c['pool']), op('str_store_troop_name', 1, L(13)),
        op('store_add', L(14), L(11), c['pool']), op('str_store_troop_name', 2, L(14)),
        op('assign', reg(1), L(3)), op('display_message', q['u_done']),
        op('troop_set_slot', D, UI_U_QTY, 1), refresh,
        op('else_try'), op('eq', L(12), U_E_STACK), op('display_message', q['u_err1']), refresh,
        op('else_try'), op('eq', L(12), U_E_EDGE), op('display_message', q['u_err2']), refresh,
        op('else_try'), op('eq', L(12), U_E_UPG), op('display_message', q['u_err4']), refresh,
        op('else_try'), op('eq', L(12), U_E_HEALTHY), op('display_message', q['u_err5']), refresh,
        op('else_try'), op('eq', L(12), U_E_GOLD), op('display_message', q['u_err6']), refresh,
        op('else_try'), op('display_message', q['u_err3']), refresh,
        op('try_end'),
        op('try_end'),
        op('else_try'), *ov(K_U_PREV), op('troop_get_slot', L(11), D, UI_U_PAGE), op('val_sub', L(11), 1),
        op('val_max', L(11), 0), op('troop_set_slot', D, UI_U_PAGE, L(11)), refresh,
        op('else_try'), *ov(K_U_NEXT), op('troop_get_slot', L(11), D, UI_U_PAGE), op('val_add', L(11), 1),
        op('troop_set_slot', D, UI_U_PAGE, L(11)), refresh,
        op('else_try'), *ov(K_U_BACK), op('start_presentation', tagged('prsnt', main_id)),
        op('try_end'),
    ]
    return load, event


def build_stats(o, c, stats_id, workshop_id):
    """S22 능력치 편집. 탭별 7행, 각 행에 이름(범위), 숫자 상자, - + 버튼. 버퍼에서 편집하고 적용 때 병종에 쓴다."""
    D, q = c['data'], c['q']
    sid = c['sid']
    L = local

    k = Kit(o, c)
    k.L = L(16)
    op, place = k.op, k.place

    def text(label, x, y, sz=None, color=None, flags=16):
        return [op('create_text_overlay', L(16), q[label], flags), *place(L(16), x, y),
                *(k.size(sz) if sz else []), *(k.color(color) if color is not None else [])]

    def action(key, label, x, y, w=185, h=38, color=None):
        return [op('create_game_button_overlay', L(16), q[label]),
                op('troop_set_slot', D, S_OV + key, L(16)), *k.size(w, h),
                *place(L(16), x, y), *(k.color(color) if color is not None else [])]

    load = [
        op('set_fixed_point_multiplier', 1000),
        *[op('troop_set_slot', D, S_OV + i, -1) for i in range(S_KEYS)],
        op('troop_get_slot', L(0), D, UI_S_TROOP), op('troop_get_slot', L(1), D, UI_S_TAB),
        op('troop_get_slot', L(2), D, UI_S_DIRTY), op('troop_get_slot', L(3), D, UI_S_MODE),
        op('store_sub', L(4), L(0), 1), op('val_add', L(4), c['pool']), op('str_store_troop_name', 1, L(4)),
        *k.frame('stats', bar=False),
        op('try_begin'), op('eq', L(3), 0), *k.bar(),      # 나가기 확인에서는 하단 바 띠를 만들지 않는다(DSN-42)
        *k.rule(40, 606, 920), *k.card(140, 190, 720, 400),
        *[x for t in range(len(STAT_TABS)) for x in (
            op('try_begin'), op('eq', L(1), t), *k.plate(185 + t * 210 - 78, 615, 156, 3, RED, 0xFF), op('try_end'))],
        op('try_end'),
        op('try_begin'), op('eq', L(2), 1), *text('s_title_dirty', 500, 692, 1100, 0x8A4B08),
        op('else_try'), *text('s_title', 500, 692, 1150), op('try_end'),
        op('try_begin'), op('eq', L(3), 1),
        *text('e_confirm_leave', 500, 430, 980),
        *action(K_S_LEAVE_SAVE, 'e_leave_save', 250, 260, 190, 40),
        *action(K_S_LEAVE_DISCARD, 'e_leave_discard', 500, 260, 190, 40, DANGER),
        *action(K_S_STAY, 'e_leave_stay', 750, 260, 190, 40),
        op('else_try'),
    ]
    for t, _ in enumerate(STAT_TABS):
        x = 185 + t * 210
        load += action(K_S_TAB + t, f'stab{t}', x, 622, 185, 38)
        load += [op('try_begin'), op('eq', L(1), t), *k.color(RED), op('try_end')]
    for t, (_, rows) in enumerate(STAT_TABS):
        load += [op('try_begin'), op('eq', L(1), t)]
        for row_i, g in enumerate(rows):
            _, _, _, step, lo, hi = STAT_ALL[g]
            y = STAT_ROW_Y0 - row_i * STAT_ROW_PITCH      # 7번째 줄의 아래 끝이 y 200(알림 구역 위, DSN-30)
            load += [
                *text(f'stat{g}', 180, y + 6, 940, flags=0),
                *action(row_i, 's_minus', 520, y, 56, 36),
                op('create_number_box_overlay', L(16), lo, hi + 1),
                op('troop_set_slot', D, S_OV + K_S_NUM + row_i, L(16)), *place(L(16), 570, y + 2),
                op('troop_get_slot', L(17), D, S_BUF + g), op('overlay_set_val', L(16), L(17)),
                *action(7 + row_i, 's_plus', 724, y, 56, 36),
            ]
        load.append(op('try_end'))
    load += [
        *k.icon('save', 46, 27, 32), *action(K_S_APPLY, 's_apply', 165, 24, 175, 38), *k.icon('reset', 270, 27, 32), *action(K_S_REVERT, 's_revert', 389, 24, 175, 38),
        *action(K_S_BACK, 's_back', 865, 24, 175, 38),
        op('try_end'),
        op('presentation_set_duration', 999999),
    ]

    refresh = op('start_presentation', tagged('prsnt', stats_id))
    to_workshop = op('start_presentation', tagged('prsnt', workshop_id))

    def ov(key):
        return [op('troop_get_slot', L(10), D, S_OV + key), op('eq', L(0), L(10))]

    event = [
        op('store_trigger_param_1', L(0)), op('store_trigger_param_2', L(6)),
        op('troop_get_slot', L(1), D, UI_S_TAB), op('troop_get_slot', L(2), D, UI_S_DIRTY),
        op('troop_get_slot', L(3), D, UI_S_TROOP), op('store_sub', L(3), L(3), 1),
        op('try_begin'), op('eq', 0, 1),
    ]
    for t, (_, rows) in enumerate(STAT_TABS):
        event += [op('else_try'), *ov(K_S_TAB + t), op('troop_set_slot', D, UI_S_TAB, t), refresh]
        for k, g in enumerate(rows):
            _, _, _, step, lo, hi = STAT_ALL[g]
            event += [      # 숫자 상자: 값만 버퍼에 쓴다(다시 그리면 입력 중인 상자가 사라진다)
                op('else_try'), op('eq', L(1), t), *ov(K_S_NUM + k),
                op('val_max', L(6), lo), op('val_min', L(6), hi),
                op('troop_set_slot', D, S_BUF + g, L(6)), op('troop_set_slot', D, UI_S_DIRTY, 1),
            ]
            for key, delta in ((k, -step), (7 + k, step)):
                event += [
                    op('else_try'), op('eq', L(1), t), *ov(key),
                    op('troop_get_slot', L(4), D, S_BUF + g), op('store_add', L(5), L(4), delta),
                    op('try_begin'), op('ge', L(5), lo), op('ge', hi, L(5)),
                    op('troop_set_slot', D, S_BUF + g, L(5)), op('troop_set_slot', D, UI_S_DIRTY, 1), refresh,
                    op('else_try'), op('assign', reg(2), lo), op('assign', reg(3), hi), op('display_message', q['s_limit']),
                    op('try_end'),
                ]
    event += [
        op('else_try'), *ov(K_S_APPLY), op('call_script', sid['pctf_s_apply']),
        op('display_message', q['s_applied']), refresh,
        op('else_try'), *ov(K_S_REVERT), op('call_script', sid['pctf_s_open'], L(3)), refresh,
        op('else_try'), *ov(K_S_BACK),
        op('try_begin'), op('eq', L(2), 1), op('troop_set_slot', D, UI_S_MODE, 1), refresh,
        op('else_try'), to_workshop, op('try_end'),
        op('else_try'), *ov(K_S_LEAVE_SAVE), op('call_script', sid['pctf_s_apply']),
        op('troop_set_slot', D, UI_S_MODE, 0), to_workshop,
        op('else_try'), *ov(K_S_LEAVE_DISCARD), op('troop_set_slot', D, UI_S_DIRTY, 0),
        op('troop_set_slot', D, UI_S_MODE, 0), to_workshop,
        op('else_try'), *ov(K_S_STAY), op('troop_set_slot', D, UI_S_MODE, 0), refresh,
        op('try_end'),
    ]
    return load, event


def visible_tree(k, data, selected, mode, qty=None):
    # 모집과 프리셋은 마지막으로 본 쪽을 공유한다. 화면 밖에 있던 대상은 이 쪽 첫 행으로 바꾼다.
    op, L = k.op, local
    return [
        op('troop_get_slot', L(30), data, UI_T_PAGE), op('troop_get_slot', L(31), data, S_TREES),
        op('store_mul', L(32), L(30), TREE_ROWS),
        op('try_begin'), op('ge', L(32), L(31)), op('assign', L(32), 0),
        op('troop_set_slot', data, UI_T_PAGE, 0), op('try_end'),
        op('store_add', L(33), L(32), TREE_ROWS), op('val_min', L(33), L(31)),
        op('troop_get_slot', L(0), data, selected),
        op('try_begin'), op('ge', L(0), L(32)), op('gt', L(33), L(0)),
        op('else_try'), op('assign', L(0), L(32)), op('troop_set_slot', data, selected, L(0)),
        op('troop_set_slot', data, mode, 0),
        *([op('troop_set_slot', data, qty, 1)] if qty is not None else []), op('try_end'),
    ]


def build_recruit(o, c, recruit_id, main_id):
    """S30~S32 모집. 트리 선택, 사용 여부와 비용 설정, 수량, 확인창, 실제 모집."""
    D, q, sid = c['data'], c['q'], c['sid']
    party = tagged('party', c['main_party'])
    L = local

    k = Kit(o, c)
    k.L = L(16)
    op, place = k.op, k.place

    def text(label, x, y, sz=None, color=None):
        return [op('create_text_overlay', L(16), q[label], 16), *place(L(16), x, y),
                *(k.size(sz) if sz else []), *(k.color(color) if color is not None else [])]

    def action(key, label, x, y, w=155, h=38, color=None):
        return [op('create_game_button_overlay', L(16), q[label]),
                op('troop_set_slot', D, R_OV + key, L(16)), *k.size(w, h),
                *place(L(16), x, y), *(k.color(color) if color is not None else [])]

    load = [
        op('set_fixed_point_multiplier', 1000),
        *[op('troop_set_slot', D, R_OV + i, -1) for i in range(R_KEYS)],
        *visible_tree(k, D, UI_R_TREE, UI_R_MODE, UI_R_QTY), op('troop_get_slot', L(1), D, UI_R_QTY),
        op('troop_get_slot', L(2), D, UI_R_MODE),
        op('store_add', L(3), G_TREE_BASE, L(0)), op('troop_get_slot', L(4), D, L(3)),
        op('try_begin'), op('gt', L(4), 0), op('store_sub', L(5), L(4), 1), op('val_add', L(5), c['pool']),
        op('str_store_troop_name', 1, L(5)),
        op('else_try'), op('str_store_string', 1, q['none']), op('try_end'),
        op('call_script', sid['pctf_r_cost'], L(0)), op('assign', L(6), reg(0)),
        op('store_mul', L(7), L(0), R_STRIDE), op('val_add', L(7), R_BASE), op('troop_get_slot', L(8), D, L(7)),
        op('party_get_free_companions_capacity', L(9), party),
        op('store_troop_gold', L(10), c['player']),
        op('party_get_num_companions', L(11), party),
        # 결제·단가 변경 후에는 남은 자리와 잔액으로 수량을 다시 제한한다.
        op('assign', L(12), L(1)), op('val_max', L(1), 1), op('val_min', L(1), L(9)),
        op('try_begin'), op('gt', L(6), 0), op('store_div', L(13), L(10), L(6)),
        op('val_min', L(1), L(13)), op('try_end'), op('val_max', L(1), 0),
        op('troop_set_slot', D, UI_R_QTY, L(1)),
        op('try_begin'), op('eq', L(2), 1), (NEG | o['eq'], L(1), L(12)),
        op('assign', L(2), 0), op('troop_set_slot', D, UI_R_MODE, 0), op('try_end'),
        *k.frame('recruit', bar=False),
        op('try_begin'), op('eq', L(2), 0), *k.bar(),      # 모집 확인에서는 하단 바 띠를 만들지 않는다(DSN-42)
        *k.rule(310, 92, 2, 578), *k.card(334, 496, 620, 156),
        *k.rule(334, 362, 620), *k.rule(334, 250, 620),
        *k.icon('recruit', 501, 133, 36),
        op('try_end'),
        *text('r_title', 500, 692, 1200),
        op('try_begin'), op('eq', L(2), 1),
        op('assign', reg(1), L(1)), op('store_mul', reg(2), L(1), L(6)),
        op('assign', reg(3), L(11)), op('store_add', reg(4), L(11), L(1)),
        *text('r_confirm_text', 500, 440, 950),
        *action(K_R_CONFIRM, 'r_confirm', 360, 240, 185, 40), *action(K_R_CANCEL, 'e_cancel', 640, 240, 185, 40),
        op('else_try'),
        *text('p_trees', 174, 642, 950),
    ]

    def tree_page_vars(page, count):
        return [op('troop_get_slot', page, D, UI_T_PAGE), op('troop_get_slot', count, D, S_TREES)]

    def tree_page_button(make_button, page, count, tmp, make_prev=(), make_text=()):
        """트리가 8개를 넘으면 쪽 표시와 이전·다음 트리 쪽 버튼을 만든다(끝 쪽에서는 해당 버튼 없음)."""
        return [op('try_begin'), op('gt', count, TREE_ROWS),
                op('store_add', reg(1), page, 1), op('store_add', reg(2), count, TREE_ROWS - 1), op('val_div', reg(2), TREE_ROWS),
                *make_text,
                op('try_begin'), op('gt', reg(2), reg(1)), *make_button, op('try_end'),
                op('try_begin'), op('gt', page, 0), *make_prev, op('try_end'),
                op('try_end')]

    def tree_page_next(tmp1, tmp2):
        return [op('troop_get_slot', tmp1, D, UI_T_PAGE), op('troop_get_slot', tmp2, D, S_TREES),
                op('val_add', tmp2, TREE_ROWS - 1), op('val_div', tmp2, TREE_ROWS), op('val_add', tmp1, 1),
                op('try_begin'), op('ge', tmp1, tmp2), op('assign', tmp1, 0), op('try_end'),
                op('troop_set_slot', D, UI_T_PAGE, tmp1)]

    def tree_page_prev(tmp1):
        return [op('troop_get_slot', tmp1, D, UI_T_PAGE), op('val_sub', tmp1, 1), op('val_max', tmp1, 0),
                op('troop_set_slot', D, UI_T_PAGE, tmp1)]

    load += tree_page_vars(L(30), L(31))
    for j in range(TREE_ROWS):
        y = 584 - j * 54
        load += [
            op('store_mul', L(32), L(30), TREE_ROWS), op('val_add', L(32), j),
            op('try_begin'), op('gt', L(31), L(32)),
            op('store_add', L(17), c.get('tree_names', 0), L(32)), op('str_store_troop_name', 5, L(17)),
            op('create_game_button_overlay', L(16), q['name5']), op('troop_set_slot', D, R_OV + j, L(16)),
            *k.size(244, 38), *place(L(16), 174, y),
            op('try_begin'), op('eq', L(0), L(32)), *k.color(PAPER_WARNING), *text('e_mark', 34, y + 7, 950, PAPER_WARNING), op('try_end'),
            op('try_end'),
        ]
    load += tree_page_button([*action(K_R_PAGE, 't_next', 350, 24, 145, 38)], L(30), L(31), L(32),
                             [*action(K_R_PREV, 't_prev', 114, 24, 145, 38)], [*text('t_pages', 232, 33, 850, INK)])
    load += [
        op('store_add', reg(1), L(0), 1), op('assign', reg(2), L(6)),
        op('store_add', L(17), c.get('tree_names', 0), L(0)), op('str_store_troop_name', 5, L(17)),
        op('try_begin'), op('eq', L(8), 1), op('str_store_string', 2, q['r_on']),
        op('else_try'), op('str_store_string', 2, q['r_off']), op('try_end'),
        *text('r_info', 556, 535, 920),
        *k.icon('active', 738, 558, 32), *action(K_R_TOGGLE, 'r_toggle', 846, 555, 155, 38),
        op('assign', reg(1), L(6)), *text('r_cost', 644, 434, 950),
        *action(K_R_COST_DOWN100, 'r_cost_down100', 416, 382, 140, 38), *action(K_R_COST_DOWN, 'r_cost_down', 568, 382, 140, 38),
        *action(K_R_COST_UP, 'r_cost_up', 720, 382, 140, 38), *action(K_R_COST_UP100, 'r_cost_up100', 872, 382, 140, 38),
        op('assign', reg(1), L(1)), *text('r_qty', 644, 324, 950),
        *action(K_R_QTY_DOWN, 'r_qty_down', 460, 272, 160, 38), *action(K_R_QTY_UP, 'r_qty_up', 644, 272, 160, 38),
        *action(K_R_QTY_MAX, 'r_qty_max', 828, 272, 160, 38),
        op('store_mul', reg(1), L(1), L(6)), op('assign', reg(2), L(10)), op('assign', reg(3), L(9)),
        *text('r_total', 644, 204, 920),
        *action(K_R_DO, 'r_do', 644, 130, 220, 42),
        *action(K_R_BACK, 'e_back', 878, 24, 145, 38),
        op('try_end'),
        op('presentation_set_duration', 999999),
    ]

    refresh = op('start_presentation', tagged('prsnt', recruit_id))

    def ov(key):
        return [op('troop_get_slot', L(10), D, R_OV + key), op('eq', L(0), L(10))]

    def cost_change(delta):
        return [op('store_mul', L(5), L(1), R_STRIDE), op('val_add', L(5), R_BASE + 1),
                op('call_script', sid['pctf_r_cost'], L(1)), op('store_add', L(6), reg(0), delta),
                op('val_max', L(6), 0), op('try_begin'), op('eq', L(6), 0), op('assign', L(6), -1), op('try_end'),
                op('troop_set_slot', D, L(5), L(6)), refresh]

    event = [
        op('store_trigger_param_1', L(0)),
        op('troop_get_slot', L(1), D, UI_R_TREE), op('troop_get_slot', L(2), D, UI_R_QTY),
        op('try_begin'), op('eq', 0, 1),
    ]
    for j in range(TREE_ROWS):
        event += [op('else_try'), *ov(j), op('troop_get_slot', L(5), D, UI_T_PAGE), op('val_mul', L(5), TREE_ROWS), op('val_add', L(5), j),
                  op('troop_set_slot', D, UI_R_TREE, L(5)), op('troop_set_slot', D, UI_R_QTY, 1), refresh]
    event += [op('else_try'), *ov(K_R_PAGE), *tree_page_next(L(5), L(6)), refresh,
              op('else_try'), *ov(K_R_PREV), *tree_page_prev(L(5)), refresh]
    event += [
        op('else_try'), *ov(K_R_TOGGLE),
        op('store_mul', L(5), L(1), R_STRIDE), op('val_add', L(5), R_BASE), op('troop_get_slot', L(6), D, L(5)),
        op('store_add', L(7), G_TREE_BASE, L(1)), op('troop_get_slot', L(7), D, L(7)),
        op('try_begin'), op('eq', L(6), 1), op('troop_set_slot', D, L(5), 0), refresh,
        op('else_try'), op('eq', L(7), 0), op('display_message', q['r_err2']),
        op('else_try'), op('troop_set_slot', D, L(5), 1), refresh,
        op('try_end'),
        op('else_try'), *ov(K_R_COST_DOWN), *cost_change(-10),
        op('else_try'), *ov(K_R_COST_UP), *cost_change(10),
        op('else_try'), *ov(K_R_COST_DOWN100), *cost_change(-100),
        op('else_try'), *ov(K_R_COST_UP100), *cost_change(100),
        op('else_try'), *ov(K_R_QTY_MAX),      # 다시 그릴 때 일반 입력과 같은 상한을 적용한다.
        op('party_get_free_companions_capacity', L(5), party),
        op('troop_set_slot', D, UI_R_QTY, L(5)), refresh,
        op('else_try'), *ov(K_R_QTY_DOWN), op('val_sub', L(2), 1), op('val_max', L(2), 1),
        op('troop_set_slot', D, UI_R_QTY, L(2)), refresh,
        op('else_try'), *ov(K_R_QTY_UP), op('val_add', L(2), 1), op('troop_set_slot', D, UI_R_QTY, L(2)), refresh,
        op('else_try'), *ov(K_R_DO),
        op('call_script', sid['pctf_r_cost'], L(1)), op('assign', L(7), reg(0)),
        op('party_get_free_companions_capacity', L(5), party), op('store_troop_gold', L(6), c['player']),
        op('try_begin'), op('gt', L(2), L(5)), op('display_message', q['r_err3']),
        op('else_try'), op('eq', L(5), 0), op('display_message', q['r_err3']),
        op('else_try'), op('gt', L(7), L(6)), op('display_message', q['r_err4']),
        op('else_try'), op('gt', L(7), 0), op('store_div', L(8), L(6), L(7)),
        op('gt', L(2), L(8)), op('display_message', q['r_err4']),
        op('else_try'), op('gt', L(2), 0), op('troop_set_slot', D, UI_R_MODE, 1),
        op('try_end'), refresh,
        op('else_try'), *ov(K_R_CANCEL), op('troop_set_slot', D, UI_R_MODE, 0), refresh,
        op('else_try'), *ov(K_R_CONFIRM),
        op('call_script', sid['pctf_r_do'], L(1), L(2)), op('assign', L(8), reg(0)),
        op('troop_set_slot', D, UI_R_MODE, 0),
        op('try_begin'), op('eq', L(8), R_OK),
        op('store_add', L(9), G_TREE_BASE, L(1)), op('troop_get_slot', L(9), D, L(9)),
        op('val_sub', L(9), 1), op('val_add', L(9), c['pool']), op('str_store_troop_name', 1, L(9)),
        op('assign', reg(1), L(2)), op('display_message', q['r_done']),
    ]
    for code in range(1, 5):
        event += [op('else_try'), op('eq', L(8), code), op('display_message', q[f'r_err{code}'])]
    event += [
        op('try_end'), refresh,
        op('else_try'), *ov(K_R_BACK), op('start_presentation', tagged('prsnt', main_id)),
        op('try_end'),
    ]
    return load, event


def build_check(o, c, check_id, main_id, editor_id):
    """S50 검증 센터. 전체 상태와 트리별 결과, 해당 트리 편집기로 이동."""
    D, q, sid = c['data'], c['q'], c['sid']
    L = local

    k = Kit(o, c)
    k.L = L(16)
    op, place = k.op, k.place

    def text(label, x, y, sz=None, color=None, flags=16):
        return [op('create_text_overlay', L(16), q[label], flags), *place(L(16), x, y),
                *(k.size(sz) if sz else []), *(k.color(color) if color is not None else [])]

    def action(key, label, x, y, w=145, h=38, color=None):
        return [op('create_game_button_overlay', L(16), q[label]),
                op('troop_set_slot', D, C_OV + key, L(16)), *k.size(w, h),
                *place(L(16), x, y), *(k.color(color) if color is not None else [])]

    def tree_page_vars(page, count):
        return [op('troop_get_slot', page, D, UI_T_PAGE), op('troop_get_slot', count, D, S_TREES)]

    def tree_page_button(make_button, page, count, tmp, make_prev=(), make_text=()):
        """트리가 8개를 넘으면 쪽 표시와 이전·다음 트리 쪽 버튼을 만든다(끝 쪽에서는 해당 버튼 없음)."""
        return [op('try_begin'), op('gt', count, TREE_ROWS),
                op('store_add', reg(1), page, 1), op('store_add', reg(2), count, TREE_ROWS - 1), op('val_div', reg(2), TREE_ROWS),
                *make_text,
                op('try_begin'), op('gt', reg(2), reg(1)), *make_button, op('try_end'),
                op('try_begin'), op('gt', page, 0), *make_prev, op('try_end'),
                op('try_end')]

    def tree_page_next(tmp1, tmp2):
        return [op('troop_get_slot', tmp1, D, UI_T_PAGE), op('troop_get_slot', tmp2, D, S_TREES),
                op('val_add', tmp2, TREE_ROWS - 1), op('val_div', tmp2, TREE_ROWS), op('val_add', tmp1, 1),
                op('try_begin'), op('ge', tmp1, tmp2), op('assign', tmp1, 0), op('try_end'),
                op('troop_set_slot', D, UI_T_PAGE, tmp1)]

    def tree_page_prev(tmp1):
        return [op('troop_get_slot', tmp1, D, UI_T_PAGE), op('val_sub', tmp1, 1), op('val_max', tmp1, 0),
                op('troop_set_slot', D, UI_T_PAGE, tmp1)]

    load = [
        op('set_fixed_point_multiplier', 1000),
        *[op('troop_set_slot', D, C_OV + i, -1) for i in range(C_KEYS)],
        *tree_page_vars(L(30), L(31)),
        *k.frame('check'),
        *k.rule(40, 624, 920),
        *k.card(42, 190, 916, 420),
    ]
    for j in range(1, TREE_ROWS, 2):
        y = CHECK_ROW_Y0 - j * CHECK_ROW_PITCH
        load += [op('store_mul', L(32), L(30), TREE_ROWS), op('val_add', L(32), j),
                 op('try_begin'), op('gt', L(31), L(32)), *k.plate(46, y - 6, 908, 48, 0x3A2B18, 0x16), op('try_end')]
    load += [
        *text('c_title', 500, 692, 1200),
        op('troop_get_slot', L(0), D, S_STATE), op('assign', L(38), 0),  # 이번 쪽의 미연결 수. 검증 상태와 별도 표시
    ]
    for j in range(TREE_ROWS):
        y = CHECK_ROW_Y0 - j * CHECK_ROW_PITCH      # 8번째 줄의 띠 아래 끝이 y 196(알림 구역 위, DSN-09)
        t = L(32)
        load += [
            op('store_mul', t, L(30), TREE_ROWS), op('val_add', t, j),
            op('try_begin'), op('gt', L(31), t),
            op('call_script', sid['pctf_g_check'], t),
            op('assign', reg(4), reg(0)), op('assign', reg(3), reg(2)), op('val_add', L(38), reg(3)),
            op('store_add', L(1), G_TREE_BASE, t), op('troop_get_slot', L(2), D, L(1)),
            op('try_begin'), op('gt', L(2), 0), op('val_sub', L(2), 1), op('val_add', L(2), c['pool']),
            op('str_store_troop_name', 1, L(2)),
            op('else_try'), op('str_store_string', 1, q['none']), op('try_end'),
            op('assign', reg(2), 0),
            op('try_for_range', L(3), 0, POOL),
            op('store_mul', L(4), L(3), G_NODE_STRIDE), op('val_add', L(4), G_NODE_BASE + N_OWNER),
            op('troop_get_slot', L(4), D, L(4)), op('store_add', L(33), t, 1), op('eq', L(4), L(33)), op('val_add', reg(2), 1),
            op('try_end'),
            op('store_add', reg(1), t, 1),
            op('store_add', L(5), c.get('tree_names', 0), t), op('str_store_troop_name', 5, L(5)),
            *text('c_row', 60, y + 6, 880, flags=0),
            op('try_begin'), op('gt', reg(4), 0), *k.color(DANGER),
            op('else_try'), op('gt', reg(2), 0), op('eq', L(2), 0), *k.color(DANGER),
            op('else_try'), op('gt', reg(3), 0), *k.color(0x703907),
            op('else_try'), op('eq', reg(2), 0), *k.color(MUTED), op('try_end'),
            *k.icon('edit', 802, y + 2, 32), *action(j, 'c_edit', 892, y, 116, 36),
            op('try_end'),
        ]
    load += [
        op('troop_get_slot', reg(1), D, S_ERRORS), op('assign', reg(2), L(38)),
        op('try_begin'), op('eq', L(0), STATE_VALID), op('str_store_string', 1, q['c_valid']),
        op('else_try'), op('str_store_string', 1, q['c_invalid']), op('try_end'),
        *text('c_summary', 500, 640, 960),
        op('try_begin'), (NEG | o['eq'], L(0), STATE_VALID), *k.color(DANGER),
        op('else_try'), op('gt', L(38), 0), *k.color(0x703907), op('else_try'), *k.color(GREEN), op('try_end'),
    ]
    load += tree_page_button([*action(K_C_PAGE, 't_next', 350, 24, 145, 38)], L(30), L(31), L(32),
                             [*action(K_C_PREV, 't_prev', 114, 24, 145, 38)], [*text('t_pages', 232, 33, 850, INK)])
    load += [
        *k.icon('check', 516, 27, 32), *action(K_C_RECHECK, 'c_recheck', 630, 24, 165, 38), *action(K_C_BACK, 'e_back', 878, 24, 145, 38),
        op('presentation_set_duration', 999999),
    ]

    def ov(key):
        return [op('troop_get_slot', L(10), D, C_OV + key), op('eq', L(0), L(10))]

    event = [op('store_trigger_param_1', L(0)), op('try_begin'), op('eq', 0, 1)]
    for j in range(TREE_ROWS):
        event += [op('else_try'), *ov(j), op('troop_get_slot', L(5), D, UI_T_PAGE), op('val_mul', L(5), TREE_ROWS), op('val_add', L(5), j),
                  op('troop_set_slot', D, E_FROM, 1), op('call_script', sid['pctf_e_open'], L(5)), op('start_presentation', tagged('prsnt', editor_id))]
    event += [op('else_try'), *ov(K_C_PAGE), *tree_page_next(L(5), L(6)), op('start_presentation', tagged('prsnt', check_id)),
              op('else_try'), *ov(K_C_PREV), *tree_page_prev(L(5)), op('start_presentation', tagged('prsnt', check_id))]
    event += [
        op('else_try'), *ov(K_C_RECHECK), op('call_script', sid['pctf_validate']),
        op('start_presentation', tagged('prsnt', check_id)),
        op('else_try'), *ov(K_C_BACK), op('start_presentation', tagged('prsnt', main_id)),
        op('try_end'),
    ]
    return load, event


def build_help(o, c, help_id, main_id):
    """S70 도움말. 실제로 구현된 조작만 설명한다."""
    D, q = c['data'], c['q']
    L = local

    k = Kit(o, c)
    k.L = L(0)
    op, place = k.op, k.place

    load = [
        op('set_fixed_point_multiplier', 1000),
        *k.frame('help'),
        *k.card(50, 190, 900, 472),      # 카드 아래 끝은 알림 구역 위(y 190)
        op('create_text_overlay', L(0), q['h_title'], 16), *place(L(0), 500, 692), *k.size(1200),
        op('create_text_overlay', L(0), q['h_text'], 0), *place(L(0), 74, HELP_TEXT_Y), *k.size(1000),      # 자리 y는 마지막 줄의 아래 끝. 첫 줄 위 끝이 카드 위쪽(662)에서 20 안팎 아래
        op('create_game_button_overlay', L(0), q['e_back']), op('troop_set_slot', D, UI_SCREEN_OV + 21, L(0)),
        *k.size(145, 38), *place(L(0), 878, 24),
        op('presentation_set_duration', 999999),
    ]
    event = [
        op('store_trigger_param_1', L(0)), op('troop_get_slot', L(1), D, UI_SCREEN_OV + 21),
        op('try_begin'), op('eq', L(0), L(1)), op('start_presentation', tagged('prsnt', main_id)), op('try_end'),
    ]
    return load, event


def build_presets(o, c, preset_id, main_id):
    """S40~S42 프리셋. 트리와 슬롯을 고르고 저장·불러오기·삭제한다. 덮어쓰기와 삭제는 확인창을 거친다."""
    D, q, sid = c['data'], c['q'], c['sid']
    L = local
    neq = NEG | o['eq']
    tree_names, preset_titles = c.get('tree_names', 0), c.get('preset_titles', 0)

    k = Kit(o, c)
    k.L = L(16)
    op, place = k.op, k.place

    def text(label, x, y, sz=None, color=None):
        return [op('create_text_overlay', L(16), q[label], 16), *place(L(16), x, y),
                *(k.size(sz) if sz else []), *(k.color(color) if color is not None else [])]

    def action(key, label, x, y, w=185, h=38, color=None):
        return [op('create_game_button_overlay', L(16), q[label]),
                op('troop_set_slot', D, P_OV + key, L(16)), *k.size(w, h),
                *place(L(16), x, y), *(k.color(color) if color is not None else [])]

    def used(dest, s):
        return [op('store_mul', dest, s, PS_STRIDE), op('val_add', dest, PS_BASE), op('troop_get_slot', dest, D, dest)]

    load = [
        op('set_fixed_point_multiplier', 1000),
        *[op('troop_set_slot', D, P_OV + i, -1) for i in range(P_KEYS)],
        *visible_tree(k, D, UI_P_TREE, UI_P_MODE), op('troop_get_slot', L(1), D, UI_P_SLOT),
        op('troop_get_slot', L(2), D, UI_P_MODE),
        op('store_add', L(3), tree_names, L(0)), op('str_store_troop_name', 5, L(3)),
        op('store_add', reg(1), L(1), 1),
        *k.frame('preset', bar=False),
        op('try_begin'), op('eq', L(2), 0), *k.bar(),      # 덮어쓰기·삭제 확인에서는 하단 바 띠를 만들지 않는다(DSN-42)
        *k.rule(310, 92, 2, 578), *k.rule(604, 92, 2, 578),
        *k.card(626, 488, 330, 128), *k.rule(642, 316, 298),
        *k.icon('save', 628, 416, 34), *k.icon('load', 628, 356, 34), *k.icon('cancel', 628, 250, 34),
        op('try_end'),
        *text('p_title', 500, 692, 1200),
        op('try_begin'), op('eq', L(2), 1), *text('p_confirm_over', 500, 440, 950),
        *action(K_P_OK, 'p_overwrite', 360, 240, 185, 40, NOTE_BAD), *action(K_P_CANCEL, 'e_cancel', 640, 240, 185, 40),
        op('else_try'), op('eq', L(2), 2), *text('p_confirm_delete', 500, 440, 950),
        *action(K_P_OK, 'p_delete', 360, 240, 185, 40, PAPER_WARNING), *action(K_P_CANCEL, 'e_cancel', 640, 240, 185, 40),
        op('else_try'),
        *text('p_trees', 174, 642, 960), *text('p_slots', 466, 642, 960),
    ]

    def tree_page_vars(page, count):
        return [op('troop_get_slot', page, D, UI_T_PAGE), op('troop_get_slot', count, D, S_TREES)]

    def tree_page_button(make_button, page, count, tmp, make_prev=(), make_text=()):
        """트리가 8개를 넘으면 쪽 표시와 이전·다음 트리 쪽 버튼을 만든다(끝 쪽에서는 해당 버튼 없음)."""
        return [op('try_begin'), op('gt', count, TREE_ROWS),
                op('store_add', reg(1), page, 1), op('store_add', reg(2), count, TREE_ROWS - 1), op('val_div', reg(2), TREE_ROWS),
                *make_text,
                op('try_begin'), op('gt', reg(2), reg(1)), *make_button, op('try_end'),
                op('try_begin'), op('gt', page, 0), *make_prev, op('try_end'),
                op('try_end')]

    def tree_page_next(tmp1, tmp2):
        return [op('troop_get_slot', tmp1, D, UI_T_PAGE), op('troop_get_slot', tmp2, D, S_TREES),
                op('val_add', tmp2, TREE_ROWS - 1), op('val_div', tmp2, TREE_ROWS), op('val_add', tmp1, 1),
                op('try_begin'), op('ge', tmp1, tmp2), op('assign', tmp1, 0), op('try_end'),
                op('troop_set_slot', D, UI_T_PAGE, tmp1)]

    def tree_page_prev(tmp1):
        return [op('troop_get_slot', tmp1, D, UI_T_PAGE), op('val_sub', tmp1, 1), op('val_max', tmp1, 0),
                op('troop_set_slot', D, UI_T_PAGE, tmp1)]

    load += tree_page_vars(L(30), L(31))
    for j in range(TREE_ROWS):
        y = 584 - j * 54
        load += [op('store_mul', L(32), L(30), TREE_ROWS), op('val_add', L(32), j),
                 op('try_begin'), op('gt', L(31), L(32)),
                 op('store_add', L(4), tree_names, L(32)), op('str_store_troop_name', 6, L(4)),
                 op('create_game_button_overlay', L(16), q['name6']), op('troop_set_slot', D, P_OV + j, L(16)),
                 *k.size(244, 38), *place(L(16), 174, y),
                 op('try_begin'), op('eq', L(0), L(32)), *k.color(PAPER_WARNING), *text('e_mark', 34, y + 7, 950, PAPER_WARNING), op('try_end'),
                 op('try_end')]
    for s in range(PRESETS):
        y = 582 - s * 66
        load += [*used(L(5), s),
                 op('assign', reg(1), s + 1),     # 슬롯 번호를 문구 앞에 붙인다(DSN-36 다)
                 op('try_begin'), op('eq', L(5), 1), op('store_add', L(4), preset_titles, s), op('str_store_troop_name', 6, L(4)),
                 op('create_game_button_overlay', L(16), q['t_page']),      # 찬 슬롯: '슬롯 n: 제목'(문구 레코드 t_page를 다시 쓴다)
                 op('else_try'), op('create_game_button_overlay', L(16), q['p_empty']), op('try_end'),
                 op('troop_set_slot', D, P_OV + K_P_SLOT + s, L(16)),
                 *k.size(254, 42), *place(L(16), 471, y),
                 op('try_begin'), op('eq', L(1), s), *k.color(PAPER_WARNING), *text('e_mark', 328, y + 9, 950, PAPER_WARNING), op('try_end')]
    load += [
        op('store_add', reg(1), L(1), 1),      # 슬롯 버튼이 reg1을 썼으므로 고른 슬롯 번호를 다시 둔다
        *used(L(5), L(1)),
        op('try_begin'), op('eq', L(5), 1),
        op('store_add', L(4), preset_titles, L(1)), op('str_store_troop_name', 6, L(4)),
        op('store_mul', L(6), L(1), PS_STRIDE), op('val_add', L(6), PS_BASE + 1), op('troop_get_slot', reg(2), D, L(6)),
        *text('p_info_used', 791, 523, 920),
        op('else_try'), *text('p_info_empty', 791, 533, 920), op('try_end'),
        *action(K_P_SAVE, 'p_save', 808, 414, 296, 38), *action(K_P_LOAD, 'p_load', 808, 354, 296, 38),
        *action(K_P_DELETE, 'p_delete', 808, 248, 296, 38, PAPER_WARNING), *action(K_P_BACK, 'e_back', 878, 24, 145, 38),
        *tree_page_button([*action(K_P_PAGE, 't_next', 350, 24, 145, 38)], L(30), L(31), L(32),
                          [*action(K_P_PREV, 't_prev', 114, 24, 145, 38)], [*text('t_pages', 232, 33, 850, INK)]),
        op('try_end'),
        op('presentation_set_duration', 999999),
    ]

    refresh = op('start_presentation', tagged('prsnt', preset_id))

    def ov(key):
        return [op('troop_get_slot', L(10), D, P_OV + key), op('eq', L(0), L(10))]

    def do_save():
        out = [op('call_script', sid['pctf_p_save'], L(1), L(2)), op('assign', L(7), reg(0)),
               op('troop_set_slot', D, UI_P_MODE, 0),
               op('try_begin'), op('eq', L(7), P_OK), op('display_message', q['p_saved']),
               op('else_try'), op('eq', L(7), P_E_TOO_MANY), op('display_message', q['p_err4']),
               op('else_try'), op('display_message', q['p_err5']), op('try_end'), refresh]
        return out

    event = [
        op('store_trigger_param_1', L(0)),
        op('troop_get_slot', L(1), D, UI_P_TREE), op('troop_get_slot', L(2), D, UI_P_SLOT),
        op('troop_get_slot', L(3), D, UI_P_MODE),
        op('try_begin'), op('eq', L(3), 1),
        op('try_begin'), *ov(K_P_OK), *do_save(),
        op('else_try'), *ov(K_P_CANCEL), op('troop_set_slot', D, UI_P_MODE, 0), refresh, op('try_end'),
        op('else_try'), op('eq', L(3), 2),
        op('try_begin'), *ov(K_P_OK), op('call_script', sid['pctf_p_delete'], L(2)),
        op('troop_set_slot', D, UI_P_MODE, 0), op('display_message', q['p_deleted']), refresh,
        op('else_try'), *ov(K_P_CANCEL), op('troop_set_slot', D, UI_P_MODE, 0), refresh, op('try_end'),
        op('else_try'), op('try_begin'), op('eq', 0, 1),
    ]
    for j in range(TREE_ROWS):
        event += [op('else_try'), *ov(j), op('troop_get_slot', L(5), D, UI_T_PAGE), op('val_mul', L(5), TREE_ROWS), op('val_add', L(5), j),
                  op('troop_set_slot', D, UI_P_TREE, L(5)), refresh]
    event += [op('else_try'), *ov(K_P_PAGE), *tree_page_next(L(5), L(6)), refresh,
              op('else_try'), *ov(K_P_PREV), *tree_page_prev(L(5)), refresh]
    for k in range(PRESETS):
        event += [op('else_try'), *ov(K_P_SLOT + k), op('troop_set_slot', D, UI_P_SLOT, k), refresh]
    event += [
        op('else_try'), *ov(K_P_SAVE), *used(L(5), L(2)),
        op('try_begin'), op('eq', L(5), 1), op('troop_set_slot', D, UI_P_MODE, 1), refresh,
        op('else_try'), *do_save(), op('try_end'),
        op('else_try'), *ov(K_P_LOAD),
        op('call_script', sid['pctf_p_load'], L(2), L(1)), op('assign', L(7), reg(0)),
        op('try_begin'), op('eq', L(7), P_OK), op('display_message', q['p_loaded']), refresh,
        op('else_try'), op('eq', L(7), P_E_EMPTY_SLOT), op('display_message', q['p_err1']),
        op('else_try'), op('eq', L(7), P_E_NOT_EMPTY), op('display_message', q['p_err2']),
        op('else_try'), op('display_message', q['p_err3']), op('try_end'),
        op('else_try'), *ov(K_P_DELETE), *used(L(5), L(2)),
        op('try_begin'), op('eq', L(5), 1), op('troop_set_slot', D, UI_P_MODE, 2), refresh,
        op('else_try'), op('display_message', q['p_err1']), op('try_end'),
        op('else_try'), *ov(K_P_BACK), op('start_presentation', tagged('prsnt', main_id)),
        op('try_end'),
        op('try_end'),
    ]
    return load, event


def build_settings(o, c, settings_id, main_id):
    """S60 설정. 위: 사용·트리 수·기본 모집 비용, 가운데: 공용 파일(목록·저장·불러오기·삭제·새 이름 저장·
    자동 동기화 대상), 아래: 전체 초기화. 되돌릴 수 없는 동작은 확인창을 거친다."""
    D, q, sid = c['data'], c['q'], c['sid']
    L = local
    lt = NEG | o['ge']

    k = Kit(o, c)
    k.L = L(16)
    op, place = k.op, k.place

    def text(label, x, y, s=None, flags=16, color=None):
        out = [op('create_text_overlay', L(16), q[label], flags), *place(L(16), x, y)]
        return out + (k.size(s) if s else []) + (k.color(color) if color is not None else [])

    def action(key, label, x, y, w=195, h=38, color=None):
        return [op('create_game_button_overlay', L(16), q[label]),
                op('troop_set_slot', D, SET_OV + key, L(16)), *k.size(w, h),
                *place(L(16), x, y), *(k.color(color) if color is not None else [])]

    def effective(dest):
        return [op('troop_get_slot', dest, D, SET_COST),
                op('try_begin'), op('eq', dest, 0), op('assign', dest, R_DEFAULT_COST),
                op('else_try'), op('eq', dest, -1), op('assign', dest, 0), op('try_end')]

    def fkey(slot):
        return [op('assign', reg(1), slot), op('str_store_string', X_KEY, q['xk_f'])]

    confirms = ((SET_M_RESET, 'set_confirm', 'set_reset_ok'), (SET_M_LOAD, 'x_confirm', 'x_load_ok'),
                (SET_M_SYNC, 'x_sync_confirm', 'x_sync_ok'), (SET_M_SAVE, 'x_save_confirm', 'x_save_ok'),
                (SET_M_DEL, 'x_del_confirm', 'x_del_ok'), (SET_M_NEW, 'x_save_confirm', 'x_save_ok'))
    load = [
        op('set_fixed_point_multiplier', 1000),
        *[op('troop_set_slot', D, SET_OV + i, -1) for i in range(SET_KEYS)],
        op('troop_get_slot', L(0), D, UI_SET_MODE),
        *k.frame('settings', bar=False),
        op('try_begin'), op('eq', L(0), 0), *k.bar(),      # 확인창에서는 하단 바 띠를 만들지 않는다(DSN-42)
        *k.card(140, 556, 720, 110),
        *k.rule(40, 428, 920), *k.rule(XF_NEW_X - 2, 188, 572),
        op('try_end'),
        *text('set_title', 500, 692, 1200),
        op('try_begin'), op('gt', L(0), 0),       # 확인창: 실행·취소만
        op('troop_get_slot', L(1), D, X_SEL),
        op('try_begin'), op('eq', L(0), SET_M_NEW), op('troop_get_slot', L(1), D, X_PENDING), op('try_end'),
        op('val_sub', L(1), 1), op('call_script', sid['pctf_x_name'], L(1)),
        *[x for mode, msg, ok in confirms for x in (
            op('try_begin'), op('eq', L(0), mode), *text(msg, 500, 440, 950),
            *action(K_SET_OK, ok, 360, 240, 185, 40, DANGER), op('try_end'))],
        *action(K_SET_CANCEL, 'e_cancel', 640, 240, 185, 40),
        op('else_try'),
        # 기본 설정
        op('troop_get_slot', L(1), D, S_ENABLED),
        op('try_begin'), op('eq', L(1), 1), op('str_store_string', 1, q['set_on']),
        op('else_try'), op('str_store_string', 1, q['set_off']), op('try_end'),
        *effective(reg(1)), op('troop_get_slot', reg(2), D, S_TREES),
        *text('set_info', 500, 582, 900),
        *k.icon('active', 36, 498, 30), *action(K_SET_TOGGLE, 'set_toggle', 162, 494, 196, 38),
        *action(K_SET_TREE_DOWN, 'set_tree_down', 612, 494, 196, 38), *action(K_SET_TREE_UP, 'set_tree_up', 838, 494, 196, 38),
        *action(K_SET_DOWN100, 'set_down100', 162, 444, 196, 38), *action(K_SET_DOWN, 'set_down', 388, 444, 196, 38),
        *action(K_SET_UP, 'set_up', 612, 444, 196, 38), *action(K_SET_UP100, 'set_up100', 838, 444, 196, 38),
        # 공용 파일: 목록 파일(pctfindex)에서 자리별 이름을 읽어 목록을 만든다.
        *text('x_head', 500, 398, 940),
        op('dict_create', L(30)), op('dict_load_file_json', L(30), q['xk_index']),
        op('troop_get_slot', L(31), D, X_SEL), op('assign', L(32), 0), op('assign', L(33), -1),
        op('try_for_range', L(34), 0, X_FILES), *fkey(L(34)),
        op('try_begin'), op('dict_has_key', L(30), X_KEY),
        op('store_add', L(35), X_MAP, L(32)), op('troop_set_slot', D, L(35), L(34)),
        op('store_add', L(36), L(34), 1), op('try_begin'), op('eq', L(36), L(31)), op('assign', L(33), L(32)), op('try_end'),
        op('val_add', L(32), 1),
        op('try_end'),
        op('try_end'),
        op('try_begin'), op('gt', L(32), 0), (lt, L(33), 0),     # 고른 파일이 없으면 첫 파일
        op('assign', L(33), 0), op('troop_get_slot', L(36), D, X_MAP), op('val_add', L(36), 1),
        op('troop_set_slot', D, X_SEL, L(36)),
        op('try_end'),
        op('try_begin'), op('eq', L(32), 0), op('troop_set_slot', D, X_SEL, 0), op('try_end'),
        op('troop_get_slot', L(37), D, X_OFF),
        op('try_begin'), op('eq', L(37), 0),
        op('troop_get_slot', L(36), D, X_FILE), *fkey(L(36)),
        op('try_begin'), op('dict_has_key', L(30), X_KEY), op('dict_get_str', 2, L(30), X_KEY),
        op('else_try'), op('eq', L(36), 0), op('str_store_string', 2, q['x_dname0']),
        op('else_try'), op('store_add', reg(2), L(36), 1), op('str_store_string', 2, q['x_dname']),
        op('try_end'),
        *text('x_sync_on', 500, 352, 850, 16, GREEN),
        op('else_try'), *text('x_sync_off', 500, 358, 850, 16, MUTED),
        op('try_end'),
        op('try_begin'), op('gt', L(32), 0),
        op('create_combo_label_overlay', L(16)), op('troop_set_slot', D, SET_OV + K_SET_X_LIST, L(16)),
        *place(L(16), 368, 294),
        op('try_for_range', L(34), 0, L(32)),
        op('store_add', L(35), X_MAP, L(34)), op('troop_get_slot', L(35), D, L(35)), *fkey(L(35)),
        op('dict_get_str', X_VAL, L(30), X_KEY), op('overlay_add_item', L(16), X_VAL),
        op('try_end'),
        op('overlay_set_val', L(16), L(33)),
        op('assign', reg(1), L(32)), op('assign', reg(2), X_FILES), *text('x_count', 670, 300, 900),
        *k.icon('save', XF_ICON[0], XF_ROW[0] + 4, 30), *action(K_SET_X_SAVE, 'x_save', XF_BTN[0], XF_ROW[0], XF_W, 38),
        *k.icon('load', XF_ICON[1], XF_ROW[0] + 4, 30), *action(K_SET_X_LOAD, 'x_load', XF_BTN[1], XF_ROW[0], XF_W, 38),
        *k.icon('cancel', XF_ICON[1], XF_ROW[1] + 4, 30), *action(K_SET_X_DEL, 'x_del', XF_BTN[1], XF_ROW[1], XF_W, 38, DANGER),
        op('else_try'), *text('x_nofiles', 500, 300, 900, 16, MUTED),
        op('try_end'),
        op('try_begin'), op('eq', L(37), 0), *k.icon('link', XF_ICON[0], XF_ROW[1] + 4, 30), *action(K_SET_X_TOGGLE, 'x_sync_btn_off', XF_BTN[0], XF_ROW[1], XF_W, 38),
        op('else_try'), op('gt', L(32), 0), *k.icon('link', XF_ICON[0], XF_ROW[1] + 4, 30), *action(K_SET_X_TOGGLE, 'x_sync_btn_on', XF_BTN[0], XF_ROW[1], XF_W, 38),
        op('try_end'),
        op('dict_free', L(30)),
        *text('x_new_lbl', XF_NEW_X, 148, 900, 0),
        op('create_simple_text_box_overlay', L(16)), op('troop_set_slot', D, SET_OV + K_SET_X_NAME, L(16)),
        *place(L(16), XF_NEW_X + 112, 143), *k.text_box(216),
        op('str_store_troop_name', 1, c.get('x_name_buf', 0)), op('overlay_set_text', L(16), 1),
        *k.icon('save', XF_NEW_X + 340, 146, 30), *action(K_SET_X_NEW, 'x_new', XF_NEW_X + 474, 142, 216, 38),
        *k.icon('clear', 42, 27, 32), *action(K_SET_RESET, 'set_reset', 209, 24, 270, 38, DANGER),
        *action(K_SET_BACK, 'ws_reserve', 878, 24, 145, 38),
        op('try_end'),
        op('presentation_set_duration', 999999),
    ]
    refresh = op('start_presentation', tagged('prsnt', settings_id))

    def ov(key):
        return [op('troop_get_slot', L(10), D, SET_OV + key), op('eq', L(0), L(10))]

    def cost(delta):
        return [*effective(L(2)), op('val_add', L(2), delta), op('val_max', L(2), 0),
                op('try_begin'), op('eq', L(2), 0), op('assign', L(2), -1), op('try_end'),
                op('troop_set_slot', D, SET_COST, L(2)), refresh]

    def need_sel(mode):
        return [op('try_begin'), (lt, L(5), 0), op('display_message', q['x_nosel']),
                op('else_try'), op('troop_set_slot', D, UI_SET_MODE, mode), refresh, op('try_end')]

    event = [
        op('store_trigger_param_1', L(0)), op('store_trigger_param_2', L(4)), op('troop_get_slot', L(1), D, UI_SET_MODE),
        op('troop_get_slot', L(5), D, X_SEL), op('val_sub', L(5), 1),       # 고른 파일 자리(-1 없음)
        op('try_begin'), op('gt', L(1), 0),
        op('try_begin'), *ov(K_SET_OK), op('troop_set_slot', D, UI_SET_MODE, 0),
        op('try_begin'), op('eq', L(1), SET_M_NEW), op('troop_get_slot', L(5), D, X_PENDING),
        op('val_sub', L(5), 1), op('try_end'),
        op('call_script', sid['pctf_x_name'], L(5)),
        op('try_begin'), op('eq', L(1), SET_M_RESET),
        op('call_script', sid['pctf_reset']), op('call_script', sid['pctf_validate']), op('display_message', q['reset_done']),
        op('else_try'), op('eq', L(1), SET_M_LOAD), op('call_script', sid['pctf_x_import'], L(5)),
        op('try_begin'), op('eq', reg(0), 1), op('display_message', q['x_loaded']),
        op('else_try'), op('display_message', q['x_nofile']), op('try_end'),
        op('else_try'), op('eq', L(1), SET_M_SYNC),
        op('troop_set_slot', D, X_FILE, L(5)), op('troop_set_slot', D, X_OFF, 0),
        op('call_script', sid['pctf_x_import'], L(5)),
        op('try_begin'), op('eq', reg(0), 1), op('display_message', q['x_sync_set']),
        op('else_try'), op('display_message', q['x_sync_set_new']), op('try_end'),
        op('else_try'), op('eq', L(1), SET_M_SAVE), op('call_script', sid['pctf_x_export'], L(5)),
        op('try_begin'), op('eq', reg(0), 1), op('display_message', q['x_saved']),
        op('else_try'), op('display_message', q['x_not_saved']), op('try_end'),
        op('else_try'), op('eq', L(1), SET_M_NEW), op('call_script', sid['pctf_x_export'], L(5)),      # 새 이름이 목록의 이름과 같아 확인을 거친 저장
        op('try_begin'), op('eq', reg(0), 1), op('display_message', q['x_saved']),
        op('store_add', L(7), L(5), 1), op('troop_set_slot', D, X_SEL, L(7)),
        op('str_store_string', 1, q['blank']), op('troop_set_name', c.get('x_name_buf', 0), 1),
        op('else_try'), op('display_message', q['x_not_saved']), op('try_end'),
        op('else_try'), op('eq', L(1), SET_M_DEL), op('call_script', sid['pctf_x_delete'], L(5)),
        op('try_begin'), op('eq', reg(0), 1), op('display_message', q['x_deleted_sync']),
        op('else_try'), op('display_message', q['x_deleted']), op('try_end'),
        op('troop_set_slot', D, X_SEL, 0),
        op('try_end'),
        refresh,
        op('else_try'), *ov(K_SET_CANCEL), op('troop_set_slot', D, UI_SET_MODE, 0), refresh, op('try_end'),
        op('else_try'), op('try_begin'), *ov(K_SET_TOGGLE), op('call_script', sid['pctf_toggle']), refresh,
        op('else_try'), *ov(K_SET_X_TOGGLE), op('troop_get_slot', L(2), D, X_OFF),
        op('try_begin'), op('eq', L(2), 0), op('troop_set_slot', D, X_OFF, 1), op('display_message', q['x_sync_unset']), refresh,
        op('else_try'), *need_sel(SET_M_SYNC), op('try_end'),
        op('else_try'), *ov(K_SET_X_SAVE), *need_sel(SET_M_SAVE),
        op('else_try'), *ov(K_SET_X_LOAD), *need_sel(SET_M_LOAD),
        op('else_try'), *ov(K_SET_X_DEL), *need_sel(SET_M_DEL),
        op('else_try'), *ov(K_SET_X_LIST),
        op('store_add', L(6), X_MAP, L(4)), op('troop_get_slot', L(6), D, L(6)), op('val_add', L(6), 1),
        op('troop_set_slot', D, X_SEL, L(6)), refresh,
        op('else_try'), *ov(K_SET_X_NAME),     # 입력 중인 이름은 보관만(다시 그리면 입력이 끊긴다)
        op('str_store_string', 1, 0), op('troop_set_name', c.get('x_name_buf', 0), 1),
        op('else_try'), *ov(K_SET_X_NEW), op('call_script', sid['pctf_x_new']), op('assign', L(6), reg(0)), op('assign', L(55), reg(1)),
        op('try_begin'), op('ge', L(6), 0),
        op('store_add', L(7), L(6), 1), op('troop_set_slot', D, X_SEL, L(7)),
        op('call_script', sid['pctf_x_name'], L(6)), op('display_message', q['x_saved']),
        op('str_store_string', 1, q['blank']), op('troop_set_name', c.get('x_name_buf', 0), 1), refresh,
        op('else_try'), op('eq', L(6), -4),    # 같은 이름이 있다: 임시 대상으로 덮어쓰기 확인창 열기(넣은 이름은 칸에 남는다)
        op('store_add', L(7), L(55), 1), op('troop_set_slot', D, X_PENDING, L(7)), op('troop_set_slot', D, UI_SET_MODE, SET_M_NEW), refresh,
        op('else_try'), op('eq', L(6), -1), op('assign', reg(1), X_FILES), op('display_message', q['x_full']),
        op('else_try'), op('eq', L(6), -2), op('display_message', q['x_noname']),
        op('else_try'), op('display_message', q['x_not_saved']),
        op('try_end'),
        op('else_try'), *ov(K_SET_DOWN), *cost(-10),
        op('else_try'), *ov(K_SET_UP), *cost(10),
        op('else_try'), *ov(K_SET_DOWN100), *cost(-100),
        op('else_try'), *ov(K_SET_UP100), *cost(100),
        op('else_try'), *ov(K_SET_RESET), op('troop_set_slot', D, UI_SET_MODE, SET_M_RESET), refresh,
        *[x for key, delta in ((K_SET_TREE_DOWN, -1), (K_SET_TREE_UP, 1)) for x in (
            op('else_try'), *ov(key), op('call_script', sid['pctf_t_count'], delta), op('assign', L(3), reg(0)),
            op('try_begin'), op('eq', L(3), 0), op('display_message', q['set_tree_done']),
            op('else_try'), op('eq', L(3), 1), op('display_message', q['set_tree_limit']),
            op('else_try'), op('display_message', q['set_tree_busy']), op('try_end'), refresh)],
        op('else_try'), *ov(K_SET_BACK), op('start_presentation', tagged('prsnt', main_id)),
        op('try_end'),
        op('try_end'),
    ]
    return load, event


def build_preview(o, c, preview_id, workshop_id):
    """S25 미리보기. 공방에서 고른 병종의 이름, 유형, 레벨, 능력치, 장비를 읽기 전용으로 보여 준다."""
    D, q, sid = c['data'], c['q'], c['sid']
    L = local

    k = Kit(o, c)
    k.L = L(16)
    op, place = k.op, k.place

    def text(label, x, y, sz=None, color=None, flags=16):
        return [op('create_text_overlay', L(16), q[label], flags), *place(L(16), x, y),
                *(k.size(sz) if sz else []), *(k.color(color) if color is not None else [])]

    load = [
        op('set_fixed_point_multiplier', 1000),
        op('call_script', sid['pctf_selected']), op('assign', L(0), reg(0)),
        op('store_add', L(1), L(0), c['pool']), op('str_store_troop_name', 1, L(1)),
        op('store_mul', L(2), L(0), PROFILE_STRIDE), op('val_add', L(2), PROFILE_BASE + F_TYPE), op('troop_get_slot', L(3), D, L(2)),
        *k.frame('preview'),
        *k.rule(40, 626, 920),
        *k.card(46, 190, 436, 422), *k.rule(66, 506, 396), *k.rule(66, 396, 396),      # 카드 아래 끝은 알림 구역 위(y 190)
        *k.card(502, 190, 452, 422),
    ]
    for ek in range(len(SLOT_NAMES)):
        y = 562 - ek * 44      # 9번째 줄(말)이 y 210: 카드 안
        load += [op('troop_get_inventory_slot', L(4), L(1), ek),
                 op('try_begin'), op('ge', L(4), 0),
                 op('create_mesh_overlay_with_item_id', L(16), L(4)),
                 *place(L(16), 542, y + 12), *k.size(360), op('try_end')]
    for j in range(len(TYPE_NAMES)):
        load += [op('try_begin'), op('eq', L(3), j), op('str_store_string', 2, q[f'type{j}']), op('try_end')]
    load += [op('store_character_level', reg(1), L(1)), *text('v_title', 500, 692, 1200), *text('v_head', 500, 642, 980, MUTED)]
    for j in range(4):
        load.append(op('store_attribute_level', reg(1 + j), L(1), j))
    load += text('v_attr', 68, 540, 920, flags=0)
    for j in range(7):
        load.append(op('store_proficiency_level', reg(1 + j), L(1), j))
    load += text('v_prof', 68, 444, 920, flags=0)
    skills = [r[1] for r in STAT_ROWS if r[0] == 2]
    for j, idx in enumerate(skills):
        load.append(op('store_skill_level', reg(1 + j), idx, L(1)))
    load += text('v_skill', 68, 286, 900, flags=0)
    for ek in range(len(SLOT_NAMES)):
        y = 562 - ek * 44      # 9번째 줄(말)이 y 210: 카드 안
        load += [op('str_store_string', 3, q[f'slotname{ek}']), op('str_store_string', 4, q['none']),
                 op('troop_get_inventory_slot', L(4), L(1), ek),
                 op('try_begin'), op('ge', L(4), 0), op('str_store_item_name', 4, L(4)), op('try_end'),
                 *text('v_item', 576, y, 900, flags=0),
                 op('try_begin'), (NEG | o['ge'], L(4), 0), *k.color(MUTED), op('try_end')]
    load += [op('create_game_button_overlay', L(16), q['e_back']), op('troop_set_slot', D, V_OV, L(16)),
             *k.size(145, 38), *place(L(16), 878, 24), op('presentation_set_duration', 999999)]
    event = [op('store_trigger_param_1', L(0)), op('troop_get_slot', L(1), D, V_OV),
             op('try_begin'), op('eq', L(0), L(1)), op('start_presentation', tagged('prsnt', workshop_id)), op('try_end')]
    return load, event


def party_tree(o, c, selected, combo, count, native, close=()):
    """부대 창에서 선택한 공방 병종의 직접 승급 경로만 읽는다. 원본 동작과 슬롯은 보존한다."""
    op, place = ui_ops(o)
    L, q = local, c['q']

    def label(key, y, size=950, color=0x23150C):
        return [op('create_text_overlay', L(48), q[key], 16),
                op('position_set_x', 1, size), op('position_set_y', 1, size),
                op('overlay_set_size', L(48), 1), op('overlay_set_color', L(48), color),
                *place(L(48), 414, y)]

    # 승급용 표시 병종(말단·대상 하나)은 같은 번호의 공방 원본으로 돌려 읽는다.
    return [
        op('assign', L(40), -1), op('try_begin'),
        op('ge', selected, c['pool']), op('gt', c['pool'] + POOL, selected),
        op('store_sub', L(40), selected, c['pool']),
        op('else_try'), op('ge', selected, c['leaf_first']), op('gt', c['leaf_first'] + POOL * 2, selected),
        op('store_sub', L(40), selected, c['leaf_first']), op('val_mod', L(40), POOL), op('try_end'),
        op('try_begin'), op('ge', L(40), 0), op('assign', combo, -1), op('assign', count, 0), *close,
        *label('e_selected', 592, 900, 0x51412A), op('str_store_troop_name', 1, selected),
        *label('e_name', 537, 1180), *label('e_targets', 444, 950, 0x51412A),
        op('store_mul', L(41), L(40), G_NODE_STRIDE), op('val_add', L(41), G_NODE_BASE + N_CHILD),
        op('assign', L(42), 0), op('try_for_range', L(43), 0, G_MAX_CHILDREN),
        op('store_add', L(44), L(41), L(43)), op('troop_get_slot', L(45), c['data'], L(44)),
        op('gt', L(45), 0), op('ge', POOL, L(45)), op('val_add', L(45), c['pool'] - 1),
        op('str_store_troop_name', 1, L(45)), op('store_mul', L(46), L(42), 48),
        op('store_sub', L(46), 390, L(46)), *label('e_name', L(46), 1020),
        op('val_add', L(42), 1), op('try_end'),
        op('try_begin'), op('eq', L(42), 0), *label('e_no_target', 390), op('try_end'),
        *label('party_tree_path', 122, 880, 0x51412A), op('else_try'), *native, op('try_end')]


def build_equip_editor(o, c, eq_id, workshop_id):
    """S23 한 화면 장비 편집기(2026-11-25 재구성). 게임 장비 화면·메뉴 왕복 없이 칸 선택 -> 후보 클릭으로 입힌다.
    왼쪽: 착용 칸 9개(아이콘), 가운데: 칸에 맞는 후보 격자(무기 칸은 분류 콤보)·강화 등급·이름 검색·쪽,
    오른쪽: 선택한 칸의 장비(접두사 이름·큰 아이콘·이 장비 강화 콤보·벗기기). 바꾼 내용은 바로 병종에 적용하고,
    취소는 공방 버튼이 보관한 장비(pctf_eq_begin)로 되돌린다. 반환: (load, run, event, hover)."""
    D, q, sid = c['data'], c['q'], c['sid']
    L = local
    lt = NEG | o['ge']
    cell, plane = c['mesh_slot'], c['mesh_plane']

    k = Kit(o, c)
    k.L = L(19)
    op, place = k.op, k.place

    def size(ov, v):
        return [op('position_set_x', 2, v), op('position_set_y', 2, v), op('overlay_set_size', ov, 2)]

    def text(label, x, y, flags=16, sz=None, color=None):
        out = [op('create_text_overlay', L(19), q[label], flags)]
        if sz:
            out += size(L(19), sz)
        out += place(L(19), x, y)
        if color is not None:
            out.append(op('overlay_set_color', L(19), color))
        return out

    def keep(key, ov):
        return op('troop_set_slot', D, XK + key, ov)

    def button(label, key, x, y, w=165, h=38, color=None):
        return [op('create_game_button_overlay', L(19), q[label]), keep(key, L(19)), *k.size(w, h),
                *place(L(19), x, y), *(k.color(color) if color is not None else [])]

    def plane_at(xv, yv, dx, dy, w, h, color, alpha=None):
        out = [op('create_mesh_overlay', L(19), plane), op('overlay_set_color', L(19), color)]
        if alpha is not None:
            out.append(op('overlay_set_alpha', L(19), alpha))
        out += [op('store_add', L(17), xv, dx), op('store_add', L(18), yv, dy), op('position_set_x', 1, L(17)),
                op('position_set_y', 1, L(18)), op('overlay_set_position', L(19), 1),
                op('position_set_x', 2, w * 50), op('position_set_y', 2, h * 50), op('overlay_set_size', L(19), 2)]
        return out

    def frame(xv, yv):
        gold = 0xFFE0B040
        # 착용 칸(mesh_inv_slot x0.70)은 화면에서 약 69x69 단위
        c_ = EQ_SLOT_W
        return (plane_at(xv, yv, 0, 0, c_, c_, gold, 0x50) + plane_at(xv, yv, 0, 0, c_, 3, gold) +
                plane_at(xv, yv, 0, c_ - 3, c_, 3, gold) + plane_at(xv, yv, 0, 0, 3, c_, gold) + plane_at(xv, yv, c_ - 3, 0, 3, c_, gold))

    def prefix(imod):
        out = [op('try_begin'), op('gt', imod, 0)]
        for i in range(1, IM.N_IMODS):
            out += [op('try_begin'), op('eq', imod, i), op('str_store_string', 4, q[f'x_pre{i}']), op('try_end')]
        return out + [op('str_store_string', 1, q['x_prename']), op('try_end')]

    def slot_name(dst, ek_var):
        out = [op('str_store_string', dst, q['slotname0'])]
        for j in range(1, len(SLOT_NAMES)):
            out += [op('try_begin'), op('eq', ek_var, j), op('str_store_string', dst, q[f'slotname{j}']), op('try_end')]
        return out

    load_query = [op('assign', L(9), 0), op('try_begin'), op('troop_slot_eq', D, X_HASQ, 1), (NEG | o['str_is_empty'], QX),
                  op('str_store_string', 9, QX), op('assign', L(9), 1), op('try_end')]
    # 공통 틀(최종 검수 DSN-23): 제목은 위쪽 가운데, 실행 버튼은 하단 바. 착용 칸·후보 격자는 왼쪽 아래 알림 구역(x 20~360, y 85~190) 위에 둔다.
    # 착용 칸 배치(칸 왼쪽 아래): 2열 x 5행. 줄 간격 94 = 칸 69 + 이름표(y+72) + 여백. 맨 아래(말) 칸의 아래 끝이 y 192
    SLOT_POS = [(x, EQ_SLOT_Y0 - r * EQ_SLOT_PITCH) for r in range(5) for x in EQ_SLOT_X][:len(SLOT_NAMES)]
    CX, RX = EQ_COL_X, EQ_RIGHT_X
    load = [op('set_fixed_point_multiplier', 1000), op('presentation_set_duration', 999999), op('close_item_details'),
            *k.frame('equip'), *k.rule(EQ_RULE_L, 190, 2, 480), *k.rule(EQ_RULE_R, 82, 2, 588), *k.rule(EQ_RULE_R + 10, 304, 284),
            op('call_script', sid['pctf_selected']), op('assign', L(0), reg(0)), op('store_add', L(1), L(0), c['pool']),
            op('str_store_troop_name', 1, L(1)), *text('x_title', 500, 692, sz=1150),
            *k.icon('reset', 44, 27, 32), *button('x_default', XK_DEFAULT, *EQ_BTN['x_default'], DANGER),
            *k.icon('cancel', 798, 27, 32), *button('x_cancel', XK_CANCEL, *EQ_BTN['x_cancel']),      # 적용 | 취소(맨 오른쪽) 순서(DSN-57). 만드는 순서는 그대로
            *k.icon('save', 628, 27, 32), *button('x_apply', XK_APPLY, *EQ_BTN['x_apply']),      # 수정 지시서 8 DSN-67: 저장 아이콘 x 636 -> 628(적용 버튼과 함께 8 왼쪽)
            op('troop_get_slot', L(2), D, X_SLOT)]
    for ek, (x, y) in enumerate(SLOT_POS):
        load += [op('create_image_button_overlay', L(19), cell, cell), *size(L(19), EQ_SLOT_SIZE), *place(L(19), x, y),
                 op('troop_set_slot', D, X_SOV + ek, L(19)),
                 op('str_store_string', 5, q[f'slotname{ek}']), *text('x_slot_label', x + EQ_SLOT_W // 2, y + EQ_SLOT_W + 3, sz=800),
                 op('try_begin'), op('eq', L(2), ek), op('assign', L(15), x), op('assign', L(16), y), *frame(L(15), L(16)), op('try_end'),
                 op('troop_set_slot', D, X_SMS + ek, -1),
                 op('troop_get_inventory_slot', L(3), L(1), ek),
                 op('try_begin'), op('ge', L(3), 0), op('create_mesh_overlay_with_item_id', L(19), L(3)), *size(L(19), 560),
                 *place(L(19), x + EQ_SLOT_W // 2, y + EQ_SLOT_W // 2 + 1), op('troop_set_slot', D, X_SMS + ek, L(19)), op('try_end')]
    # 가운데 머리: 후보 종류·무기 분류·강화 등급·검색(이름 검색 라벨 + 입력칸 + 이름 찾기 + 검색 지우기, DSN-40)
    load += [op('troop_set_slot', D, XK + XK_WGRP, -1),
             op('try_begin'), (lt, L(2), 4), *text('x_cand_w', CX, 642, flags=0, sz=880),
             op('create_combo_label_overlay', L(19)), keep(XK_WGRP, L(19)), *place(L(19), 488, 638), *k.size(880)]
    load += [op('overlay_add_item', L(19), q[f'eq_group{g}']) for g in range(WEAPON_GROUPS)]
    load += [op('troop_get_slot', L(4), D, X_WGRP), op('overlay_set_val', L(19), L(4)),
             op('else_try'), *slot_name(2, L(2)), *text('x_cand', CX, 642, flags=0, sz=880), op('try_end'),
             *text('x_ench', CX, 598, flags=0, sz=880),
             op('create_combo_label_overlay', L(19)), keep(XK_ENCH, L(19)), *place(L(19), 464, 594), *k.size(880)]
    load += [op('overlay_add_item', L(19), q[f'ench_s{j}']) for j in range(len(ENCHANTS))]
    load += [op('troop_get_slot', L(4), D, UI_EQ_IMOD), op('assign', L(5), 0)]
    for j, (_, im) in enumerate(ENCHANTS):
        if j:
            load += [op('try_begin'), op('eq', L(4), im), op('assign', L(5), j), op('try_end')]
    load += [op('overlay_set_val', L(19), L(5)),
             *text('search_hint', CX, 546, flags=0, sz=880),      # 라벨 '이름 검색'
             op('create_simple_text_box_overlay', L(19)), keep(XK_BOX, L(19)), *place(L(19), EQ_BOX[0], 541), *k.text_box(EQ_BOX[1]),
             op('str_clear', 9), *load_query, op('overlay_set_text', L(19), 9),
             *button('x_find', XK_FIND, *EQ_BTN['x_find']), *button('x_clear', XK_CLEAR, *EQ_BTN['x_clear'])]
    # 후보 격자
    load += [op('call_script', sid['pctf_q_count']), op('assign', L(20), reg(0)),
             op('troop_get_slot', L(21), D, X_PAGE), op('store_add', L(22), L(20), X_PER - 1), op('val_div', L(22), X_PER),
             op('val_max', L(22), 1), op('troop_set_slot', D, X_CELLS, 0),
             op('try_begin'), op('eq', L(20), 0), *text('x_none', 428, 350, sz=900, color=MUTED),
             op('else_try'), *load_query,
             op('store_mul', L(6), L(21), X_PER), op('store_add', L(7), L(6), X_PER),
             op('assign', L(10), 0), op('assign', L(12), 0),
             op('try_for_range', L(11), 1, c['item_count']),
             op('call_script', sid['pctf_q_match'], L(11), L(9)),
             op('try_begin'), op('eq', reg(0), 1),
             op('try_begin'), op('ge', L(10), L(6)), (lt, L(10), L(7)),
             op('store_div', L(13), L(12), X_COLS), op('store_mod', L(14), L(12), X_COLS),
             op('store_mul', L(15), L(14), EQ_GRID[2]), op('val_add', L(15), EQ_GRID[0]),
             op('store_mul', L(16), L(13), EQ_GRID[3]), op('store_sub', L(16), EQ_GRID[1], L(16)),
             op('create_image_button_overlay', L(19), cell, cell), *size(L(19), 780),
             op('position_set_x', 1, L(15)), op('position_set_y', 1, L(16)), op('overlay_set_position', L(19), 1),
             op('store_add', L(17), L(12), X_COV), op('troop_set_slot', D, L(17), L(19)),
             op('create_mesh_overlay_with_item_id', L(19), L(11)), *size(L(19), 620),
             op('val_add', L(15), 38), op('val_add', L(16), 39),
             op('position_set_x', 1, L(15)), op('position_set_y', 1, L(16)), op('overlay_set_position', L(19), 1),
             op('store_add', L(17), L(12), X_CMS), op('troop_set_slot', D, L(17), L(19)),
             op('store_add', L(17), L(12), X_CIT), op('troop_set_slot', D, L(17), L(11)),
             op('val_add', L(12), 1),
             op('try_end'),
             op('val_add', L(10), 1),
             op('try_end'),
             op('try_end'),
             op('troop_set_slot', D, X_CELLS, L(12)),
             op('try_end'),
             op('troop_set_slot', D, XK + XK_PREV, -1), op('troop_set_slot', D, XK + XK_NEXT, -1),
             op('try_begin'), op('gt', L(21), 0), *button('x_prev', XK_PREV, *EQ_BTN['x_prev']), op('try_end'),
             op('assign', reg(3), L(20)), op('store_add', reg(4), L(21), 1), op('assign', reg(5), L(22)),
             *text('x_page', 440, 33, sz=850, color=INK),
             op('try_begin'), op('store_add', L(23), L(21), 1), (lt, L(23), L(22)), *button('x_next', XK_NEXT, *EQ_BTN['x_next']), op('try_end')]
    # 오른쪽: 선택한 칸. 강화 선택기는 세로 구분선 오른쪽으로 띄운다(DSN-18: 콤보는 자리 x에서 왼쪽으로 159까지 나간다)
    load += [*slot_name(3, L(2)), *text('x_sel', RX, 642, sz=920),
             op('troop_set_slot', D, XK + XK_BIG, -1), op('troop_set_slot', D, XK + XK_SIMOD, -1), op('troop_set_slot', D, XK + XK_STRIP, -1),
             op('troop_get_inventory_slot', L(30), L(1), L(2)),
             op('try_begin'), op('ge', L(30), 0),
             op('troop_get_inventory_slot_modifier', L(31), L(1), L(2)),
             op('str_store_item_name', 1, L(30)), *prefix(L(31)), *text('x_name', RX, 606, sz=940, color=RED),
             op('create_mesh_overlay_with_item_id', L(19), L(30)), *size(L(19), 1100), *place(L(19), RX, 522), keep(XK_BIG, L(19)),
             op('create_combo_label_overlay', L(19)), keep(XK_SIMOD, L(19)), *place(L(19), EQ_SIMOD_X, 434), *k.size(EQ_SIMOD_SIZE),
             op('assign', L(32), 0), op('assign', L(33), 0)]
    for i in IM.SHOP_ORDER:
        load += [op('try_begin')] + ([] if i == 0 else [op('item_has_modifier', L(30), i)]) + [
            op('overlay_add_item', L(19), q[f'x_im{i}']), op('store_add', L(34), L(32), X_IMAP), op('troop_set_slot', D, L(34), i),
            op('try_begin'), op('eq', L(31), i), op('assign', L(33), L(32)), op('try_end'), op('val_add', L(32), 1), op('try_end')]
    load += [op('overlay_set_val', L(19), L(33)), *text('x_imod_hint', RX, 396, sz=800, color=MUTED),
             *k.icon('remove', RX - 114, 338, 34), *button('x_strip', XK_STRIP, RX, 336, 165, 38),
             op('else_try'), *text('x_empty', RX, 520, sz=900, color=MUTED),
             op('try_end'),
             *text('x_help', RX, 200, sz=800, color=MUTED)]

    reload_ = [op('close_item_details'), op('start_presentation', tagged('prsnt', eq_id))]
    back = [op('close_item_details'), op('start_presentation', tagged('prsnt', workshop_id))]
    apply_ = [op('call_script', sid['pctf_eq_end'])] + back
    run = [op('try_begin'), op('key_clicked', 1), *apply_, op('try_end')]

    def is_key(key):
        return [op('troop_get_slot', L(2), D, XK + key), op('eq', L(0), L(2))]

    def set_field_imod(item_plus1, imod_var):
        """L(3) = 장비 값(item+1 + 접두사 x MUL)을 선택 칸에 쓰고 입힌다. 기본 장비 상태면 먼저 값으로 옮긴다."""
        return [op('call_script', sid['pctf_q_real'], L(5)),
                op('troop_get_slot', L(4), D, X_SLOT), op('store_mul', L(8), L(5), PROFILE_STRIDE),
                op('val_add', L(8), PROFILE_BASE + F_EQUIP), op('val_add', L(8), L(4)),
                op('store_mul', L(3), imod_var, IMOD_MUL), op('val_add', L(3), item_plus1),
                op('troop_set_slot', D, L(8), L(3)),
                op('call_script', sid['pctf_apply_equipment'], L(5))]

    event = [op('store_trigger_param_1', L(0)), op('store_trigger_param_2', L(1)),
             op('call_script', sid['pctf_selected']), op('assign', L(5), reg(0)),
             op('try_begin'), *is_key(XK_APPLY), *apply_,
             op('else_try'), *is_key(XK_CANCEL), op('call_script', sid['pctf_eq_cancel']), *back,
             op('else_try'), *is_key(XK_DEFAULT), op('call_script', sid['pctf_default_equipment'], L(5)), *reload_,
             op('else_try'), *is_key(XK_PREV), op('troop_get_slot', L(3), D, X_PAGE), op('val_sub', L(3), 1), op('val_max', L(3), 0),
             op('troop_set_slot', D, X_PAGE, L(3)), *reload_,
             op('else_try'), *is_key(XK_NEXT), op('troop_get_slot', L(3), D, X_PAGE), op('val_add', L(3), 1),
             op('troop_set_slot', D, X_PAGE, L(3)), *reload_,
             op('else_try'), *is_key(XK_FIND), op('troop_set_slot', D, X_PAGE, 0), *reload_,
             op('else_try'), *is_key(XK_CLEAR), op('str_clear', QX), op('troop_set_slot', D, X_HASQ, 0),
             op('troop_set_slot', D, X_PAGE, 0), *reload_,
             op('else_try'), *is_key(XK_BOX), op('str_store_string', QX, 0), op('troop_set_slot', D, X_HASQ, 1),
             op('try_begin'), op('str_is_empty', 0), op('troop_set_slot', D, X_HASQ, 0), op('try_end'),
             op('else_try'), *is_key(XK_WGRP), op('troop_set_slot', D, X_WGRP, L(1)), op('troop_set_slot', D, X_PAGE, 0), *reload_,
             op('else_try'), *is_key(XK_ENCH)]
    for j, (_, im) in enumerate(ENCHANTS):
        event += [op('try_begin'), op('eq', L(1), j), op('troop_set_slot', D, UI_EQ_IMOD, im), op('try_end')]
    event += [*reload_,
              op('else_try'), *is_key(XK_STRIP), op('assign', L(6), 0), op('assign', L(7), 0), *set_field_imod(L(6), L(7)), *reload_,
              op('else_try'), *is_key(XK_SIMOD),
              op('store_add', L(7), L(1), X_IMAP), op('troop_get_slot', L(7), D, L(7)),     # 고른 접두사
              op('store_add', L(9), L(5), c['pool']), op('troop_get_slot', L(4), D, X_SLOT),
              op('troop_get_inventory_slot', L(6), L(9), L(4)), op('val_add', L(6), 1),
              *set_field_imod(L(6), L(7)), *reload_,
              op('else_try'),
              op('assign', L(10), 0),
              op('try_for_range', L(11), 0, len(SLOT_NAMES)),
              op('store_add', L(12), L(11), X_SOV), op('troop_slot_eq', D, L(12), L(0)),
              op('troop_set_slot', D, X_SLOT, L(11)), op('troop_set_slot', D, X_PAGE, 0), op('assign', L(10), 1),
              op('try_end'),
              op('try_begin'), op('eq', L(10), 1), *reload_,
              op('else_try'),
              op('troop_get_slot', L(13), D, X_CELLS),
              op('try_for_range', L(11), 0, L(13)),
              op('store_add', L(12), L(11), X_COV), op('troop_slot_eq', D, L(12), L(0)),
              op('store_add', L(12), L(11), X_CIT), op('troop_get_slot', L(14), D, L(12)),
              op('assign', L(10), 2),
              op('try_end'),
              op('eq', L(10), 2),
              op('call_script', sid['pctf_q_pick'], L(14)), op('assign', L(7), reg(0)),
              op('store_add', L(6), L(14), 1), *set_field_imod(L(6), L(7)), *reload_,
              op('try_end'),
              op('try_end')]

    hover = [op('store_trigger_param_1', L(0)), op('store_trigger_param_2', L(1)),
             op('try_begin'), op('eq', L(1), 1), op('close_item_details'),
             op('else_try'),
             op('call_script', sid['pctf_selected']), op('store_add', L(5), reg(0), c['pool']),
             op('assign', L(7), -1), op('assign', L(8), 0), op('assign', L(15), 0),
             op('try_begin'), op('troop_get_slot', L(2), D, XK + XK_BIG), op('eq', L(0), L(2)), op('assign', L(15), 1),
             op('troop_get_slot', L(4), D, X_SLOT),
             op('troop_get_inventory_slot', L(7), L(5), L(4)), op('troop_get_inventory_slot_modifier', L(8), L(5), L(4)),
             op('try_end'),
             op('try_for_range', L(11), 0, len(SLOT_NAMES)),
             op('assign', L(12), 0),
             op('store_add', L(13), L(11), X_SOV), op('try_begin'), op('troop_slot_eq', D, L(13), L(0)), op('assign', L(12), 1), op('try_end'),
             op('store_add', L(13), L(11), X_SMS), op('try_begin'), op('troop_slot_eq', D, L(13), L(0)), op('assign', L(12), 1), op('try_end'),
             op('eq', L(12), 1), op('assign', L(15), 1),
             op('troop_get_inventory_slot', L(7), L(5), L(11)), op('troop_get_inventory_slot_modifier', L(8), L(5), L(11)),
             op('try_end'),
             op('troop_get_slot', L(14), D, X_CELLS),
             op('try_for_range', L(11), 0, L(14)),
             op('assign', L(12), 0),
             op('store_add', L(13), L(11), X_COV), op('try_begin'), op('troop_slot_eq', D, L(13), L(0)), op('assign', L(12), 1), op('try_end'),
             op('store_add', L(13), L(11), X_CMS), op('try_begin'), op('troop_slot_eq', D, L(13), L(0)), op('assign', L(12), 1), op('try_end'),
             op('eq', L(12), 1),
             op('store_add', L(13), L(11), X_CIT), op('troop_get_slot', L(7), D, L(13)),
             op('call_script', sid['pctf_q_pick'], L(7)), op('assign', L(8), reg(0)),
             # 바깥 열에서는 설명이 옆 슬롯이나 오른쪽 안내를 덮지 않도록 가운데로 옮긴다.
             op('store_mod', L(16), L(11), X_COLS),
             op('try_begin'), op('eq', L(16), 0), op('assign', L(15), 1),
             op('else_try'), op('eq', L(16), X_COLS - 1), op('assign', L(15), 1), op('try_end'),
             op('try_end'),
             op('try_begin'), op('ge', L(7), 0),
             # 표시 중인 후보 격자의 가운데 칸을 쓴다. 후보가 적으면 검색 버튼을 기준으로 삼는다.
             op('try_begin'), op('eq', L(15), 1),
             op('try_begin'), op('gt', L(14), X_COLS // 2),
             op('troop_get_slot', L(13), D, X_CMS + X_COLS // 2),
             op('else_try'), op('troop_get_slot', L(13), D, XK + XK_FIND), op('try_end'),
             op('overlay_get_position', 0, L(13)),
             op('else_try'), op('overlay_get_position', 0, L(0)), op('try_end'),
             op('show_item_details_with_modifier', L(7), L(8), 0, 100), op('try_end'),
             op('try_end')]
    return load, run, event, hover
