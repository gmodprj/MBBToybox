"""F10 명령 띠. 그리기와 클릭은 같은 ROWS와 rects를 쓴다. 좌표는 1000 x 750, 좌하단 원점."""
import rtc_units as U
import rtc_split as SP

iff, get, put, ELSE = U.iff, U.get, U.put, U.ELSE

# 플레이어 에이전트 전용. 나누기 창 3090~3098과 규칙 3110 사이.
S_GROUP, S_DRAWN, S_CONFIRM, S_POINT, S_FIRE, S_LIMIT = range(3099, 3105)
MOVE, FORM, FIRE, GEAR = range(1, 5)
Z_ITEM = 100
LEFT, RIGHT, BOTTOM, HEIGHT, TIP_FLOOR = 370, 750, 80, 101, 198
PANEL = (LEFT, BOTTOM, RIGHT, BOTTOM + HEIGHT)
TABS = ('이동', '진형', '사격', '무장')
LABEL = ('위치 지정', '따라와', '돌격', '말 타기', '말 내리기', '10보 전진', '10보 후퇴',
         '밀집', '산개', '둔기만', '무기 자유', '제자리 사수', '사격 중지', '자유 사격',
         '전장 퇴각', '근접 무기', '원거리 무기', '지시 사격', '전원 발사', '좌익 발사',
         '중앙 발사', '우익 발사', '1열', '2열', '3열', '4열', '5열')
ROWS = {
    MOVE: ((0, 1, 2, 11), (5, 6, 14)),
    FORM: ((22, 23, 24, 25, 26), (7, None, 8)),
    FIRE: ((12, 13, 17), (18, 19, 20, 21)),
    GEAR: ((15, 16, 9), (10, 3, 4)),
}
TEXTS = [
    *[(f'ord_tab{i}', f'F{i}    {t}') for i, t in enumerate(TABS, 1)],
    *[(f'ord_{i}', t) for i, t in enumerate(LABEL)],
    ('ord_gap', '간격 0'), ('ord_yes', '퇴각 확정'), ('ord_warn', '다시 누르면 선택 부대 퇴각'),
    ('ord_none', '명령 대상 없음'), ('ord_unit', '부대를 먼저 선택하세요'),
    ('ord_kind', '선택 병종만'), ('ord_team', '선택 부대  {reg1}명'),
    ('ord_scope', '소속 부대 전체  {reg1}명'), ('ord_dep', '배치 중   위치 지정과 진형만 가능'),
    ('ord_point', '이동할 지면을 클릭하거나 끌어 방향 지정'),
    ('ord_wait', '지시 사격을 선택한 뒤 발사'), ('ord_direct', '지시사격'),
    ('ord_follow', '대역이 없으면 따라올 수 없습니다.'),
    ('ord_sent', '전장 지휘: {s1}  ({reg1}명)'),
]
NAMES = ['rtc_ord_read', 'rtc_ord_click', 'rtc_ord_layout']
COUNT = max(sum(x is not None for row in rows for x in row) for rows in ROWS.values())
GAP = COUNT * U.BTN_OV
HEADER = GAP + 2
TAB0, TAB_SIZE = HEADER + 2, 9   # 바탕, 글, 꺾쇠를 그리는 7개 조각
GOLD, DARK = 0x1D1002, U.CARD_INK[0]


def rects(group):
    """각 항목의 (명령 번호, x, y, 폭). None은 진형 간격 표시."""
    for row, orders in enumerate(ROWS[group]):
        for j, order in enumerate(orders):
            x = LEFT + 4 + 376 * j // len(orders)
            yield order, x, BOTTOM + 39 - 35 * row, LEFT + 376 * (j + 1) // len(orders) - x


def at(off):
    return f'store_add :l20 rtc_bt0 {off}'


def place(x, y):
    return [f'position_set_x 1 {x}', f'position_set_y 1 {y}', 'overlay_set_position :l20 1']


def size(w, h):
    return [f'position_set_x 1 {w}', f'position_set_y 1 {h}', 'overlay_set_size :l20 1']


def load(R, mesh):
    def plate(w, h, color):
        return [f'create_mesh_overlay :l20 {mesh["mesh_white_plane"]}', f'overlay_set_color :l20 {color}',
                'overlay_set_alpha :l20 248', *size(w * 50, h * 50)]

    def label(q, sz):
        return [f'create_text_overlay :l20 {R.Q[q]} {R.TF_CENTER | R.TF_OUTLINE}',
                f'overlay_set_color :l20 {R.HINT_INK}', *size(sz, sz)]

    hide = 'overlay_set_display :l20 0'
    out = ['get_player_agent_no :l9', *iff('ge :l9 0', *reset(), *put(S_DRAWN, 0)),
           f'try_for_range :l21 0 {COUNT}', *plate(1, 1, R.SEL_INK), hide,
           *iff('eq :l21 0', 'assign rtc_bt0 :l20'), *plate(1, 1, DARK), hide, *label('ord_0', 890), hide, 'end_try',
           *plate(121, 32, DARK), *place(499, 84), hide, *label('ord_gap', 810), *place(560, 90), hide,
           *plate(RIGHT - LEFT, 26, DARK), *place(LEFT, 155), hide, *label('ord_none', 780), *place(560, 158), hide]
    for i, x in enumerate(R.BTN_XS):
        out += [*plate(R.BTN_W, R.BTN_H, DARK), *place(x, R.BTN_Y), *label(f'ord_tab{i+1}', 920), *place(x + 51, R.BTN_Y + 5)]
        # ^는 워밴드의 줄바꿈 기호다. 글꼴을 타지 않는 작은 꺾쇠를 만든다.
        for j in range(-3, 4):
            out += [*plate(2, 3, U.FIRE_INK), *place(x + 103 + j * 2, 32 - abs(j) * 2)]
    return out


def reset():
    return [*put(S_GROUP, 0), *put(S_CONFIRM, 0), *put(S_POINT, 0), *put(S_LIMIT, 0), *put(U.S_DIRTY, 1)]


def layout(R):
    """분류가 바뀔 때만 위치, 크기와 문구를 바꾼다. 여섯 칸뿐인 무장에서는 마지막 칸을 숨긴다."""
    out = ['store_script_param_1 :l0', *SP.ME, *put(S_DRAWN, ':l0'),
           'assign :l1 0', *iff('gt :l0 0', 'assign :l1 1'),
           at(HEADER), 'overlay_set_display :l20 :l1', at(HEADER + 1), 'overlay_set_display :l20 :l1',
           *[s for off in (GAP, GAP + 1) for s in (at(off), 'overlay_set_display :l20 0')],
           f'try_for_range :l1 0 {GAP}', at(':l1'), 'overlay_set_display :l20 0', 'end_try']
    for i, x in enumerate(R.BTN_XS):
        for j in range(-3, 4):
            out += [at(TAB0 + i * TAB_SIZE + 5 + j), f'assign :l2 {32 - abs(j)*2}',
                    *iff(f'eq :l0 {i+1}', f'assign :l2 {25 + abs(j)*2}'), *place(x + 103 + 2*j, ':l2')]
    for group in ROWS:
        ops = []
        for j, (o, x, y, w) in enumerate(r for r in rects(group) if r[0] is not None):
            k = j * U.BTN_OV
            ops += [at(k), *size((w + 4) * 50, 36 * 50), *place(x - 2, y - 2),
                    at(k+1), *size(w * 50, 32 * 50), *place(x, y), 'overlay_set_display :l20 1',
                    at(k+2), *place(x + w//2, y + 5), f'str_store_string 1 {R.Q[f"ord_{o}"]}',
                    'overlay_set_text :l20 1', 'overlay_set_display :l20 1']
        out += iff(f'eq :l0 {group}', *ops)
    return out


def zone():
    out = [ELSE, f'is_between :l0 {LEFT} {RIGHT}', f'is_between :l1 {BOTTOM} {BOTTOM + HEIGHT}',
           *SP.ME, *get(':l6', S_GROUP), 'gt :l6 0', 'assign reg0 4']
    for g in ROWS:
        out += iff(f'eq :l6 {g}', *[op for i, (_, x, y, w) in enumerate(r for r in rects(g) if r[0] is not None)
                                  for op in iff(f'is_between :l0 {x} {x+w}', f'is_between :l1 {y} {y+32}', f'assign reg0 {Z_ITEM+i}')])
    return out


def read(R):
    """reg0 부대 비트, reg1 병종 선택, reg2 사격, reg3 무장, reg4 승마, reg5 인원. 혼합은 -1."""
    ops = ['store_script_param_1 :l0', *SP.ME, *get(':l1', S_GROUP), *get(':l2', S_FIRE),
           *R.sel_mask(':l0', ':l3'), 'assign reg1 0',
           *iff('eq :l3 0', *R.KD.flag(R.KD.FL_KS), 'call_script rtc_kd_divs', 'assign :l3 reg0', 'assign reg1 1'),
           'assign reg0 0', 'assign reg5 0', 'assign reg2 -1', 'assign reg3 -1', 'assign reg4 -1',
           f'store_and :l4 rtc_fl {U.FL_CARD}', *iff('eq rtc_mark 1', 'assign :l4 1')]
    for i in range(9):
        ops += iff(f'store_and :l5 :l3 {1<<i}', 'gt :l5 0', 'or:eq :l4 0', f'gt rtc_fn{i} 0',
                   f'val_or reg0 {1<<i}', f'val_add reg5 rtc_fn{i}')
    def merge(reg, value):
        return ['try_begin', 'eq :l8 0', f'assign {reg} {value}', ELSE, f'!eq {reg} {value}', f'assign {reg} -1', 'end_try']
    return [*ops, 'assign :l8 0', *iff(f'ge :l1 {FIRE}', *R.per_div(':l5', ':l6', 'store_and :l7 reg0 :l6', 'gt :l7 0',
            'try_begin', f'eq :l1 {FIRE}', 'team_get_hold_fire_order :l10 :l0 :l5',
            *iff('store_and :l7 :l2 :l6', 'gt :l7 0', 'assign :l10 2'), *merge('reg2', ':l10'),
            ELSE, 'team_get_weapon_usage_order :l10 :l0 :l5', 'team_get_riding_order :l11 :l0 :l5',
            *merge('reg3', ':l10'), *merge('reg4', ':l11'), 'end_try', 'assign :l8 1'))]


def can(o):
    # read 출력이 살아 있을 때만 쓴다. 그리기와 실행의 조건을 공유한다.
    checks = ['gt reg0 0']
    if o not in (0, 7, 8, 22, 23, 24, 25, 26):
        checks.append('!eq rtc_dep 2')
    if o in (1, 3, 4, 5, 6, 9, 10, 14, 15, 16):
        checks.append('eq reg1 0')
    if o in (7, 8):
        checks.append(f'!agent_slot_eq :l9 {S_LIMIT} {o}')
    if o == 1:
        checks += ['ge rtc_dec 0', 'agent_is_alive rtc_dec']
    if o in (18, 19, 20, 21):
        checks.append('eq reg2 2')
    return checks


def fire_state(mask, order):
    """원본 사격과 RTC 타이머가 다음 프레임에 서로를 덮지 않게 한다. :l9는 플레이어."""
    return [*get(':l40', S_FIRE), f'val_or :l40 {mask}', *iff(f'!eq {order} 17', f'val_sub :l40 {mask}'),
            *put(S_FIRE, ':l40'),
            *[x for k in range(9) for x in iff(f'store_and :l41 {mask} {1<<k}', 'gt :l41 0',
                                               f'assign rtc_vm{k} 0', f'assign rtc_vf{k} 0', f'assign rtc_vt{k} 0')]]


def click(R):
    """팀과 화면 구역을 받는다. 엔진에 보내기 직전 대상, 배치와 명령 가능 여부를 다시 검사한다."""
    choose = []
    for group in ROWS:
        choose += iff(f'eq :l2 {group}', *[s for j, (o, *_) in enumerate(r for r in rects(group) if r[0] is not None)
                                        for s in iff(f'eq :l1 {Z_ITEM+j}', *can(o), f'assign :l3 {o}',
                                                     f'str_store_string 1 {R.Q[f"ord_{o}"]}')])
    return ['store_script_param_1 :l0', 'store_script_param_2 :l1', *SP.ME, *get(':l2', S_GROUP),
            'try_begin', f'!agent_slot_eq :l9 {SP.S_W} 0',
            ELSE, f'is_between :l1 {R.Z_BTN} {R.Z_BTN+4}', *reset(),
            f'store_sub :l4 :l1 {R.Z_BTN-1}', *iff('!eq :l4 :l2', *put(S_GROUP, ':l4')),
            ELSE, 'gt :l2 0', 'call_script rtc_ord_read :l0', 'assign :l3 -1', *choose,
            'assign :l4 reg0', 'assign :l5 reg1', 'assign :l6 reg5', *get(':l7', S_CONFIRM), *put(S_CONFIRM, 0),
            'try_begin', 'eq :l4 0', f'display_message {R.Q["v_none"]}',
            ELSE, 'eq :l3 -1',
            ELSE, f'eq :l2 {FORM}', 'call_script rtc_form_btn :l3',
            ELSE, 'eq :l3 14', '!eq :l7 :l4', *put(S_CONFIRM, ':l4'),
            ELSE, 'eq :l3 0', *reset(), *put(S_POINT, ':l4'), f'display_message {R.Q["ord_point"]}',
            ELSE, *iff('!eq :l3 17', *reset()), 'assign rtc_ofrm 3', 'assign rtc_fix 0',
            'try_begin', f'eq :l2 {MOVE}', 'try_begin', 'eq :l5 1',
            'try_begin', 'eq :l3 2', 'call_script rtc_kd_key :l0 0', ELSE, 'call_script rtc_kd_key :l0 1', 'end_try',
            ELSE, 'call_script rtc_kd_free :l4',
            'try_begin', 'eq :l3 2', *R.SHIFT, f'call_script rtc_q_add :l0 :l4 {R.Q_CHARGE} 0',
            ELSE, 'assign reg1 :l6', f'display_message {R.Q["ord_sent"]}', 'call_script rtc_q_clear :l4',
            'call_script rtc_sel_sync :l0', 'call_script team_give_order_from_order_panel :l9 :l3',
            *iff('eq :l3 11', 'call_script rtc_line_watch 1'), 'end_try', 'end_try',
            ELSE, 'assign reg1 :l6', f'display_message {R.Q["ord_sent"]}',
            *iff(f'eq :l2 {FIRE}', '!ge :l3 18', *fire_state(':l4', ':l3')),
            *R.per_div(':l10', ':l11', 'store_and :l12 :l4 :l11', 'gt :l12 0',
                       *R.quiet('team_give_order :l0 :l10 :l3')),
            'end_try', 'assign rtc_mkf -1', 'end_try', 'end_try']


def draw(R):
    """분류와 공통 머리말. 진형의 열 수와 간격은 기존 병종/부대 공용 계산을 쓴다."""
    def text(key):
        return f'str_store_string 1 {R.Q["ord_" + key]}'

    tabs = []
    for i in range(4):
        tabs += [at(TAB0 + TAB_SIZE*i), f'assign :l7 {DARK}',
                 *iff(f'eq :l1 {R.Z_BTN+i}', f'assign :l7 {U.HOVER_INK}'),
                 *iff(f'eq :l2 {i+1}', f'assign :l7 {GOLD}'), 'overlay_set_color :l20 :l7',
                 'val_add :l20 1', f'assign :l7 {R.HINT_INK}', *iff(f'eq :l2 {i+1}', f'assign :l7 {U.FIRE_INK}'),
                 *iff(f'!agent_slot_eq :l9 {SP.S_W} 0', f'assign :l7 {U.DIM}'), 'overlay_set_color :l20 :l7']
    active = {12: (2, 1), 13: (2, 0), 17: (2, 2), 10: (3, 0), 9: (3, 1), 15: (3, 2), 16: (3, 3),
              3: (4, 1), 4: (4, 2)}
    buttons = []
    for g in (MOVE, FIRE, GEAR):
        ops = []
        for j, (o, *_) in enumerate(rects(g)):
            ops += ['assign :l5 0', 'assign :l6 0', *iff(*can(o), 'assign :l5 1',
                    *(iff(f'eq reg{active[o][0]} {active[o][1]}', 'assign :l6 1') if o in active else [])),
                    at(j * U.BTN_OV), 'overlay_set_display :l20 :l6', 'val_add :l20 1',
                    f'assign :l7 {DARK}', *iff('eq :l6 1', f'assign :l7 {U.ROW_SEL}'),
                    *iff('eq :l5 1', f'eq :l1 {Z_ITEM+j}', f'assign :l7 {U.HOVER_INK}'),
                    'overlay_set_color :l20 :l7', 'val_add :l20 1',
                    f'assign :l7 {R.HINT_INK if o != 14 else 0xFFAC85}', *iff('eq :l5 0', f'assign :l7 {U.DIM}'),
                    'overlay_set_color :l20 :l7']
            if o == 14:
                ops += ['try_begin', 'gt :l8 0', text('yes'), ELSE, text('14'), 'end_try', 'overlay_set_text :l20 1']
        buttons += iff(f'eq :l2 {g}', *ops)
    return ['store_script_param_1 :l0', 'store_script_param_2 :l1', *SP.ME, *get(':l2', S_GROUP),
            *iff(f'!agent_slot_eq :l9 {S_DRAWN} :l2', 'set_fixed_point_multiplier 1000', 'call_script rtc_ord_layout :l2'),
            *tabs, *iff('gt :l2 0', 'call_script rtc_ord_read :l0', *get(':l8', S_CONFIRM),
            *iff('!eq :l8 reg0', 'assign :l8 0', *put(S_CONFIRM, 0)), *buttons,
            'try_begin', 'eq reg0 0', text('none'),
            ELSE, 'gt :l8 0', text('warn'),
            ELSE, 'eq rtc_dep 2', text('dep'),
            ELSE, f'eq :l2 {GEAR}', 'eq reg1 1', text('unit'),
            ELSE, f'eq :l2 {FIRE}', 'eq reg1 1', 'assign reg1 reg5', text('scope'),
            ELSE, f'eq :l2 {FIRE}', '!eq reg2 2', text('wait'),
            ELSE, 'eq reg1 1', text('kind'),
            ELSE, f'eq :l2 {MOVE}', f'eq :l1 {Z_ITEM+1}', '!ge rtc_dec 0', text('follow'),
            ELSE, 'assign reg1 reg5', text('team'), 'end_try', at(HEADER+1), 'overlay_set_text :l20 1',
            *iff(f'eq :l2 {FORM}', *U.form_draw(R)))]


def scripts(R):
    return {'rtc_ord_read': read(R), 'rtc_ord_click': click(R), 'rtc_ord_layout': layout(R)}
