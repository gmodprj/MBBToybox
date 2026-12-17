"""야영지 기사단 현황과 깃발. OSO의 표시 문구와 조회 규칙만 공유한다."""
import oso_gmq as gq
import oso_ui as ui
from order_banner_assets import ORDERS

SCREEN = 'prsnt_ob_banners'
DISPLAY = tuple(ORDERS)  # 기사 병종·세력 순서. 26단계에서 세력 번호를 대조한다.
CHOICE, PREVIOUS = 985, 986
ROW, PREV, NEXT, APPLY = 927, 937, 938, 939
BACK, RESET, PICK, SHOWN = 987, 988, 989, 990
TEXT = dict(title='기사단 현황과 깃발', current='현재 깃발  {s50}',
            rule='가입한 기사단이나 우호도 80 이상인 기사단의 깃발을 사용할 수 있습니다.',
            yes='사용 가능', no='잠김', member='가입 중', using='사용 중',
            why='가입하거나 우호도를 {reg2} 더 올리세요.', enough='우호도 조건을 충족했습니다.',
            joined='가입한 기사단입니다.', preview='미리보기', rel='우호도 {reg1}',
            page1='1 / 2 쪽', page2='2 / 2 쪽', back='뒤로', prev='이전', next='다음',
            apply='깃발 적용', reset='일반 깃발로 복귀',
            note='지도에서 내 부대의 깃발만 바뀝니다. 게임을 저장해야 유지됩니다.')
# r1b의 빠른 문자열 번호와 순서를 보존한 뒤 새 문구만 붙인다.
for key, value in ORDERS.items():
    if len(value) > 7:
        TEXT['line_'+key], TEXT['tail_'+key] = value.rsplit(' ', 1)
TEXT.update(quest='기사단장 퀘스트', origin='시작 거점  {s5}', near='요새 근처  {s4}',
            missing='확인할 수 없음', flag_rel='깃발 우호도 {reg1}', locked='가입 또는 우호도 {reg2} 추가 필요',
            caution='관계 음수 시 대화 중 제명 주의')
DARK, RED, GREEN = 0x231408, 0x731708, 0x123C1C


def faction(key):
    return f'fac_{key}_knights'


def put(slot, value):
    return f'troop_set_slot trp_player {slot} {value}'


def get(slot, dest):
    return f'troop_get_slot {dest} trp_player {slot}'


def branch(*arms):
    ops = ['try_begin']
    for i, arm in enumerate(arms):
        if i:
            ops.append('else_try_begin')
        ops.extend(arm)
    return [*ops, 'end_try']


def open_screen():
    # 열기만 해서는 본대 깃발을 되돌리거나 관계를 바꾸지 않는다.
    return [get(CHOICE, ':l0'), get(ui.SLOT_ORDER, ':l1'),
            *branch([f'is_between :l1 {gq.K0} {gq.K_END}', 'store_faction_of_troop :l2 :l1',
                     'is_between :l2 fac_dragon_knights fac_player_knights', put(PICK, ':l2')],
                    ['is_between :l0 fac_dragon_knights fac_player_knights', put(PICK, ':l0')],
                    [put(PICK, faction(DISPLAY[0]))]), f'start_presentation {SCREEN}']


def dimensions(w, h):
    return [f'position_set_x 1 {w}', f'position_set_y 1 {h}', 'overlay_set_size reg20 1']


def place(x, y):
    return [f'position_set_x 1 {x}', f'position_set_y 1 {y}', 'overlay_set_position reg20 1']


def label(q, x, y, size=900, color=DARK, align=0):
    name = 'qstr_oso_' + q if q.startswith('gq_') else 'qstr_ob_' + q
    return [f'create_text_overlay reg20 {name} {align}', *ui.size(size), *place(x, y), *ui.color(color)]


def button(slot, q, x, y, w, enabled=True):
    return [f'create_game_button_overlay reg20 qstr_ob_{q}', *dimensions(w, 40), *place(x, y),
            *([put(slot, 'reg20')] if enabled else ui.color(0x604C37))]


def flag(mesh, key, cx, y, width, height):
    return [f'create_mesh_overlay reg20 {mesh["mesh_ob_"+key+"_ui"]}',
            *dimensions(width*10, height*10), *place(cx-width//2, y)]


def order_list(mesh):
    # :l11 선택 세력, :l12 소속 기사. 빈 마지막 행은 버튼 자체를 만들지 않는다.
    lines = [*ui.card(mesh, place, 50, 192, 375, 434),
             *ui.list_well(mesh, place, 's', 540, 10, 37),
             *label('gq_list_head_mem', 62, 590, 870, ui.MUTED),
             *branch([f'!ge :l11 {faction(DISPLAY[10])}', 'assign :l14 0',
                      *label('page1', 316, 590, 830, ui.MUTED, 8), *button(NEXT, 'next', 370, 582, 80)],
                     ['assign :l14 10', *label('page2', 316, 590, 830, ui.MUTED, 8),
                      *button(PREV, 'prev', 370, 582, 80)])]
    for i in range(10):
        y = 540 - i * 37
        selected = 'eq :l11 :l16'
        lines += ['try_begin', f'store_add :l15 :l14 {i}', f'!ge :l15 {len(DISPLAY)}',
                  f'val_add :l15 {gq.K0}', 'store_faction_of_troop :l16 :l15',
                  'str_store_faction_name 1 :l16',
                  'store_relation reg1 :l16 fac_player_supporters_faction',
                  f'faction_get_slot reg2 :l16 {ui.SLOT_RANK}',
                  *ui.row_button(mesh, place, 's', y, [selected]), put(ROW+i, 'reg20'),
                  *branch([selected, f'assign :l17 {ui.ROW_SEL}'],
                          ['eq :l12 :l15', f'assign :l17 {GREEN}'], [f'assign :l17 {DARK}']),
                  *branch(['eq :l12 :l15', *label('gq_row_name_mem', 88, y, 840, ':l17')],
                          label('gq_row_name', 88, y, 840, ':l17')),
                  *label('gq_row_info', 387, y, 800, ':l17', 8), 'end_try']
    return lines


def details(mesh):
    # 오른쪽 위. 관계 화면과 깃발 자격이 참조하는 플레이어 세력이 다를 수 있다.
    x = 566
    return [*ui.card(mesh, place, 442, 374, 508, 252),
            *branch(*[[f'eq :l11 {faction(k)}', *flag(mesh, k, 503, 391, 76, 218)] for k in DISPLAY]),
            'str_store_faction_name 1 :l11', *label('gq_name', x, 586, 1020),
            *branch(['eq :l12 :l13', *label('gq_member', 932, 587, 830, GREEN, 8)],
                    label('gq_nomember', 932, 587, 830, ui.MUTED, 8)),
            *ui.rule(mesh, place, x, 574, 366),
            'store_relation :l18 :l11 fac_player_supporters_faction', 'assign reg1 :l18',
            *label('gq_rel', x, 543, 915),
            *branch(['!ge :l18 0', *ui.color(RED)], ['ge :l18 10', *ui.color(GREEN)]),
            f'faction_get_slot reg1 :l11 {ui.SLOT_RANK}',
            *branch(['is_between reg1 1 8', 'store_sub :l19 reg1 1', 'val_add :l19 str_order_rank_1',
                     'str_store_string 2 :l19'], ['str_store_string 2 qstr_oso_gq_none']),
            *label('gq_rank', x, 506, 915),
            f'faction_get_slot reg1 :l11 {gq.RANK_PTS}', 'assign reg2 -1',
            *branch(*[[f'!ge reg1 {v}', f'store_sub reg2 {v} reg1'] for v in (30, 60, 100, 150, 220, 300)]),
            *branch(['ge reg2 0', *label('gq_pts', x, 469, 885)], label('gq_pts_max', x, 469, 885)),
            'assign reg1 0', f'try_for_range :l20 {ui.CENTERS[0]} {ui.VILLAGE_FROM}',
            'party_slot_eq :l20 289 :l13', 'val_add reg1 1', 'end_try', *label('gq_chap', x, 432),
            *ui.rule(mesh, place, x, 421, 366), 'call_script ob_status :l11',
            *branch(['!eq :l18 reg1', *label('flag_rel', 932, 544, 820, ui.MUTED, 8)]),
            *branch(['eq reg2 1', *label('joined', x, 389, 835, GREEN)],
                    ['eq reg0 1', *label('enough', x, 389, 835, GREEN)],
                    ['store_sub reg2 80 reg1', *label('locked', x, 389, 835, RED)])]


def quest(mesh):
    # 선택된 기사단과 무관한 단일 퀘스트. 단계 0의 남은 거점 슬롯은 읽지 않는다.
    q = ui.GM_QUEST
    return [*ui.card(mesh, place, 442, 130, 508, 232),
            *ui.icon(mesh, place, 'quest', 462, 324, 30), *label('quest', 490, 328, 980),
            *ui.rule(mesh, place, 462, 316, 468),
            f'quest_get_slot :l21 {q} 11',
            'try_begin', 'is_between :l21 0 7', 'assign reg1 :l21', *gq.stage_text(3, ':l21'),
            *label('gq_stage', 462, 284, 940),
            *branch(['eq :l21 6', *ui.color(GREEN)]),
            *branch(['ge :l21 1', f'quest_get_slot :l22 {q} 6', f'is_between :l22 {gq.K0} {gq.K_END}',
                     'store_faction_of_troop :l23 :l22', 'str_store_faction_name 4 :l23',
                     *label('gq_giver', 462, 251)], label('gq_giver0', 462, 251, 880, ui.MUTED)),
            *branch(['!ge :l21 6', 'store_add reg2 :l21 1', *gq.stage_text(3, 'reg2'),
                     *label('gq_next_st', 462, 218, 880)],
                    [f'assign reg1 {ui.REBUILD_VAR}', 'gt reg1 0', *label('gq_rebuild', 462, 218, 880)],
                    label('gq_rebuilt', 462, 218, 880, GREEN)),
            *branch(['ge :l21 1', f'quest_get_slot :l24 {q} 12',
                     f'is_between :l24 {ui.CENTERS[0]} {ui.CENTERS[1]}', 'str_store_party_name 5 :l24',
                     *label('origin', 462, 185, 875, ui.MUTED)]),
            *branch(['ge :l21 3', f'quest_get_slot :l24 {q} 1',
                     f'is_between :l24 {ui.CENTERS[0]} {ui.CENTERS[1]}', 'str_store_party_name 4 :l24',
                     *label('near', 462, 152, 875, ui.MUTED)]),
            'else_try_begin', *label('missing', 462, 284, 900, ui.MUTED), 'end_try']


def presentation(mesh):
    ld = ['presentation_set_duration 999999', 'set_fixed_point_multiplier 1000',
          *[put(s, -1) for s in (*range(ROW, APPLY+1), BACK, RESET)],
          get(CHOICE, ':l10'), get(PICK, ':l11'), put(SHOWN, ':l11'), get(ui.SLOT_ORDER, ':l12'),
          'store_sub :l13 :l11 fac_dragon_knights', f'val_add :l13 {gq.K0}',
          *ui.frame(mesh, place, 'order'), *label('title', 500, 690, 1100, DARK, 16),
          *branch([f'is_between :l12 {gq.K0} {gq.K_END}', 'store_faction_of_troop :l25 :l12',
                   'str_store_faction_name 0 :l25', *label('gq_top_mem', 60, 648, 920, GREEN),
                   *branch(['store_relation :l26 :l25 fac_player_supporters_faction', '!ge :l26 0',
                            *label('caution', 370, 648, 800, RED)])],
                  label('gq_top_mem0', 60, 648, 920, ui.MUTED)),
          *branch(['is_between :l10 fac_dragon_knights fac_player_knights', 'str_store_faction_name 50 :l10'],
                  ['str_store_string 50 qstr_ob_default']),
          *label('current', 940, 648, 880, GREEN, 8), *ui.rule(mesh, place, 50, 636, 900),
          *order_list(mesh), *details(mesh),
          *button(BACK, 'back', 125, 24, 145),
          *button(RESET, 'reset', 641, 24, 220), *branch(['!gt :l10 0', put(RESET, -1), *ui.color(ui.MUTED)]),
          *branch(['eq :l10 :l11', *button(APPLY, 'using', 858, 24, 165, False)],
                  ['eq reg0 1', *button(APPLY, 'apply', 858, 24, 165)],
                  button(APPLY, 'no', 858, 24, 165, False)),
          *quest(mesh), *label('rule', 660, 93, 810, ui.MUTED, 16)]
    close = [put(PICK,0), put(SHOWN,0), 'presentation_set_duration 0']
    run = branch(['key_clicked 1', *close])
    redraw = f'start_presentation {SCREEN}'

    def clicked(slot, *ops):
        return [f'troop_slot_eq trp_player {slot} :l0', *ops]

    actions = [clicked(BACK,*close), clicked(RESET,'call_script ob_player 0',redraw),
               clicked(PREV,put(PICK,faction(DISPLAY[0])),redraw),
               clicked(NEXT,put(PICK,faction(DISPLAY[10])),redraw),
               clicked(APPLY,'!troop_slot_eq trp_player 985 :l11','call_script ob_player :l11',redraw)]
    for p in range(2):
        keys = DISPLAY[p*10:p*10+10]
        actions.append([*[f'or:eq :l11 {faction(k)}' for k in keys[:-1]], f'eq :l11 {faction(keys[-1])}',
                        *branch(*[clicked(ROW+j,put(PICK,faction(k)),redraw) for j,k in enumerate(keys)])])
    event = ['store_trigger_param_1 :l0', get(PICK,':l11'),
             *branch(['ge :l0 0', f'troop_slot_eq trp_player {SHOWN} :l11', *branch(*actions)])]
    return ld, run, event
