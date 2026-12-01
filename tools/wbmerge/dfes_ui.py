"""DFES 화면(prsnt_dfes): 설정과 세력 13개의 상태. OSO 화면 도구(장식·버튼)를 쓴다."""
import oso_patch as O
from dfes_data import *  # noqa: F401,F403
import dfes_data as D
import dfes_scripts as DS

SCREEN, CAMP_OPT = 'prsnt_dfes', 'mno_dfes_camp'
HEAL_MAX = next(hi for k, _, _, hi, _ in OPTS if k == 'heal')
UI = 40                                # trp_dfes_store 40~: 화면 요소 번호
NAMES_ = ['중립', '국가', '국가 위기', '쇠퇴', '멸망']
TEXTS = [('title', '중립 세력 국가화'), ('on', '중립 세력 국가화 사용'), ('note', '끄면 새 건국과 공격이 멈추고, 이미 선 국가는 남습니다.'), ('done', '닫기'), ('reset', '기본값'), ('camp', '중립 세력 국가화'),
         ('h_name', '세력'), ('h_state', '상태'), ('h_hero', '영웅'), ('h_terr', '영토'), ('h_king', '국왕'), ('h_day', '건국'), ('h_heal', '하루 보충'), ('v_name', '{s1}'), ('v_hero', '{reg1}/{reg2}'), ('v_num', '{reg1}'), ('v_day', '{reg1}일째'), ('v_dash', '-'),
         *[(f'st_{i}', s) for i, s in enumerate(NAMES_)], *[(f'c_{k}', nm) for k, _, _, _, nm in OPTS]]
COLS = (70, 225, 310, 385, 455, 705, 800)   # 열의 왼쪽
TOP, ROW = 590, 27


def presentation(mesh):
    def place(x, y, ov='reg20'):
        return [f'position_set_x 1 {x}', f'position_set_y 1 {y}', f'overlay_set_position {ov} 1']

    def text(q, x, y, flags=O.TF_LEFT):
        return [f'create_text_overlay reg20 qstr_dfes_{q} {flags}', *place(x, y)]
    keep = lambda i: [f'troop_set_slot {D.S} {UI + i} reg20']  # noqa: E731
    small = O.size(850)

    def dyn(q, x, yreg):
        return [f'create_text_overlay reg20 qstr_dfes_{q} {O.TF_LEFT}', f'position_set_x 1 {x}', f'position_set_y 1 {yreg}', 'overlay_set_position reg20 1', *small]
    ld = ['presentation_set_duration 999999', 'set_fixed_point_multiplier 1000', *O.frame(mesh, place, 'siege'), *text('title', 500, 690, O.TF_CENTER | O.TF_OUTLINE),
          *O.card(mesh, place, 50, 242, 900, 406), *O.rule(mesh, place, 60, 616, 880), *O.card(mesh, place, 50, 70, 900, 168)]
    for (k, _), x in zip([t for t in TEXTS if t[0].startswith('h_')], COLS):
        ld += [*text(k, x, 620), *O.color(O.MUTED)]
    ld += [f'try_for_range :l0 0 {D.N}', *DS.base(':l0', ':l3'), f'store_mul :l1 :l0 {ROW}', f'store_sub :l2 {TOP} :l1', *DS.get(':l4', ':l3', FAC), *DS.get(':l5', ':l3', STATE), *DS.get(':l6', ':l3', NH),
           'call_script dfes_alive :l0', 'assign :l7 reg0', 'call_script dfes_terr :l0', 'assign :l8 reg0',
           'str_store_faction_name 1 :l4', *dyn('v_name', COLS[0], ':l2'),
           *[x for i in range(5) for x in ('try_begin', f'eq :l5 {i}', *dyn(f'st_{i}', COLS[1], ':l2'), *({1: O.color(O.GREEN), 2: O.color(O.RED), 4: O.color(O.RED)}.get(i, [])), 'end_try')],
           'assign reg1 :l7', 'assign reg2 :l6', *dyn('v_hero', COLS[2], ':l2'),
           'try_begin', f'!is_between :l5 {NATION} {DECLINE}', 'assign :l8 0', 'end_try',
           'try_begin', 'gt :l8 0', 'assign reg1 :l8', *dyn('v_num', COLS[3], ':l2'), DS.ELSE, *dyn('v_dash', COLS[3], ':l2'), 'end_try',
           'faction_get_slot :l9 :l4 11', 'try_begin', f'is_between :l5 {NATION} {DECLINE}', 'gt :l9 0', 'str_store_troop_name 1 :l9', *dyn('v_name', COLS[4], ':l2'), DS.ELSE, *dyn('v_dash', COLS[4], ':l2'), 'end_try',
           *DS.get(':l10', ':l3', HIST), *DS.get(':l11', ':l3', FDAY), 'try_begin', 'gt :l10 0', 'assign reg1 :l11', *dyn('v_day', COLS[5], ':l2'), DS.ELSE, *dyn('v_dash', COLS[5], ':l2'), 'end_try',
           *DS.get(':l12', ':l3', D.HEAL), f'create_number_box_overlay reg20 0 {HEAL_MAX + 1}', 'position_set_x 1 820', 'store_sub :l13 :l2 2', 'position_set_y 1 :l13', 'overlay_set_position reg20 1', 'overlay_set_val reg20 :l12',
           f'store_add :l14 :l0 {UI + 22}', f'troop_set_slot {D.S} :l14 reg20',
           'end_try']
    ld += [f'create_check_box_overlay reg20 {mesh["mesh_checkbox_off"]} {mesh["mesh_checkbox_on"]}', *place(72, 212), *keep(0), 'overlay_set_val reg20 dfes_on', *text('on', 104, 206), *text('note', 360, 208), *small, *O.color(O.MUTED)]
    for i, (k, d, lo, hi, nm) in enumerate(OPTS):
        x, y = 68 + 296 * (i % 3), 170 - 31 * (i // 3)
        ld += [*text(f'c_{k}', x, y + 2), *O.size(800), f'create_number_box_overlay reg20 {lo} {hi + 1}', *place(x + 208, y), *keep(1 + i), f'overlay_set_val reg20 dfes_{k}']
    ld += ['create_game_button_overlay reg20 qstr_dfes_reset', 'position_set_x 1 160', 'position_set_y 1 42', 'overlay_set_size reg20 1', *place(400, 22), *keep(20),
           'create_game_button_overlay reg20 qstr_dfes_done', 'position_set_x 1 160', 'position_set_y 1 42', 'overlay_set_size reg20 1', *place(600, 22), *keep(21)]
    on = lambda i, *acts: [f'troop_get_slot :l2 {D.S} {UI + i}', 'try_begin', 'eq :l0 :l2', *acts, 'end_try']  # noqa: E731
    ev = ['store_trigger_param_1 :l0', 'store_trigger_param_2 :l1', *on(0, 'assign dfes_on :l1'), *[x for i, (k, *_) in enumerate(OPTS) for x in on(1 + i, f'assign dfes_{k} :l1')],
          *on(20, 'call_script dfes_reset', f'start_presentation {SCREEN}'), *on(21, 'presentation_set_duration 0')]
    # 세력마다의 보충, 모두에 적용
    ev += [f'try_for_range :l3 0 {D.N}', f'store_add :l4 :l3 {UI + 22}', f'troop_get_slot :l5 {D.S} :l4', *DS.base(':l3', ':l6'),
           'try_begin', 'eq :l0 :l5', *DS.put(':l6', D.HEAL, ':l1'), 'end_try', 'end_try']
    ev += on(1 + [k for k, *_ in OPTS].index('heal'), 'call_script dfes_heal_all', f'try_for_range :l3 0 {D.N}', f'store_add :l4 :l3 {UI + 22}', f'troop_get_slot :l5 {D.S} :l4', 'overlay_set_val :l5 :l1', 'end_try')
    rn = ['try_begin', 'key_clicked 1', 'presentation_set_duration 0', 'end_try']
    return ld, rn, ev


SCREENS = [SCREEN]


def presentations(mesh):
    return [presentation(mesh)]


ICONS = ['crown', 'crisis', 'hourglass', 'ruin', 'prisoner', 'castle', 'swords', 'peace', 'skull', 'target', 'calendar', 'map', 'prev', 'next', 'knight', 'scales']
