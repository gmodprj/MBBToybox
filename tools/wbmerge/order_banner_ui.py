"""R1 B안. 5열 2행, 선택은 미리보기만 바꾸고 적용할 때 소속과 관계를 다시 읽는다."""
import oso_ui as ui

SCREEN = 'prsnt_ob_banners'
DISPLAY = 'lion griffon dawn eventide dragon valkyrie immortal windriders falcon raven radiant clarion ebony shadow silvermist shadowwolves scorpion_assassin kraken phoenix'.split()
CHOICE, PREVIOUS = 985, 986
ROW, PREV, NEXT, APPLY = 927, 937, 938, 939
BACK, RESET, PICK, SHOWN = 987, 988, 989, 990
TEXT = dict(title='기사단 깃발 변경', current='현재 깃발  {s50}',
            rule='가입한 기사단이나 우호도 80 이상인 기사단의 깃발을 사용할 수 있습니다.',
            yes='사용 가능', no='잠김', member='가입 중', using='사용 중',
            why='가입하거나 우호도를 {reg2} 더 올리세요.', enough='우호도 조건을 충족했습니다.',
            joined='가입한 기사단입니다.', preview='미리보기', rel='우호도 {reg1}',
            page1='1 / 2 쪽', page2='2 / 2 쪽', back='뒤로', prev='이전', next='다음',
            apply='적용', reset='일반 깃발로 복귀',
            note='지도에서 내 부대의 깃발만 바뀝니다. 게임을 저장해야 유지됩니다.')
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
    return ['call_script ob_player -1', get(CHOICE, ':l0'),
            *branch(['is_between :l0 fac_dragon_knights fac_player_knights', put(PICK, ':l0')],
                    [put(PICK, faction(DISPLAY[0]))]), f'start_presentation {SCREEN}']


def dimensions(w, h):
    return [f'position_set_x 1 {w}', f'position_set_y 1 {h}', 'overlay_set_size reg20 1']


def place(x, y):
    return [f'position_set_x 1 {x}', f'position_set_y 1 {y}', 'overlay_set_position reg20 1']


def label(q, x, y, size=900, color=DARK):
    return [f'create_text_overlay reg20 qstr_ob_{q} 16', *ui.size(size), *place(x, y), *ui.color(color)]


def button(slot, q, x, y, w, enabled=True):
    return [f'create_game_button_overlay reg20 qstr_ob_{q}', *dimensions(w, 40), *place(x, y),
            *([put(slot, 'reg20')] if enabled else ui.color(0x604C37))]


def flag(mesh, key, cx, y, width, height):
    return [f'create_mesh_overlay reg20 {mesh["mesh_ob_"+key+"_ui"]}',
            *dimensions(width*10, height*10), *place(cx-width//2, y)]


def status(fac, x, y):
    return branch([f'eq :l10 {fac}', *label('using', x, y, 850, GREEN)],
                  ['eq reg2 1', *label('member', x, y, 850, GREEN)],
                  ['eq reg0 1', *label('yes', x, y, 850, GREEN)],
                  label('no', x, y, 850, RED))


def presentation(mesh, names):
    for key, value in names.items():
        if len(value) > 7:
            TEXT['line_'+key], TEXT['tail_'+key] = value.rsplit(' ', 1)
    ld = ['presentation_set_duration 999999', 'set_fixed_point_multiplier 1000',
          *[put(s, -1) for s in (*range(ROW, APPLY+1), BACK, RESET)],
          get(CHOICE, ':l10'), get(PICK, ':l11'), put(SHOWN, ':l11'),
          *ui.frame(mesh, place, 'order'), *label('title', 500, 690, 1100),
          'str_store_string 50 qstr_ob_default',
          *branch(*[[f'eq :l10 {faction(k)}', f'str_store_string 50 qstr_ob_{k}'] for k in DISPLAY]),
          *label('current', 819, 693, 830, RED), *label('rule', 500, 638),
          *ui.plate(mesh, place, 39, 211, 590, 410, ui.INK_WELL),
          *ui.card(mesh, place, 648, 145, 311, 476),
          *ui.rule(mesh, place, 660, 285, 286), *label('preview', 804, 252, 830),
          *label('note', 663, 98, 820),
          *button(BACK, 'back', 125, 24, 150),
          *branch(['gt :l10 0', *button(RESET,'reset',674,24,205)],
                  button(RESET,'reset',674,24,205,False))]
    # 목록과 상세에서 같은 자격 스크립트를 사용한다. reg0 허용, reg1 관계, reg2 가입.
    pages = []
    for page in range(2):
        keys = DISPLAY[page*10:page*10+10]
        body = [*[f'or:eq :l11 {faction(k)}' for k in keys[:-1]], f'eq :l11 {faction(keys[-1])}',
                *button(PREV,'prev',414,147,86,page==1), *label('page'+str(page+1),500,156,820),
                *button(NEXT,'next',586,147,86,page==0)]
        for i, k in enumerate(keys):
            fac = faction(k)
            x, y = 50 + 116*(i%5), 422 - 202*(i//5)
            cx = x + 52
            normal, down = mesh['mesh_ob_tile'], mesh['mesh_ob_tile_down']
            body += [*branch([f'eq :l11 {fac}', *ui.plate(mesh, place, x-3, y-3, 110, 196, (0x650B02,255)),
                              f'create_image_button_overlay reg20 {down} {down}'],
                             [f'create_image_button_overlay reg20 {normal} {down}']),
                     *dimensions(1040,1900), *place(x,y), put(ROW+i,'reg20'),
                     *flag(mesh,k,cx,y+81,32,103)]
            if len(names[k]) > 7:
                body += label('line_'+k,cx,y+59,800) + label('tail_'+k,cx,y+41,800)
            else:
                body += label(k,cx,y+50,800)
            body += [f'call_script ob_status {fac}', *label('rel',cx,y+22,800), *status(fac,cx,y+2)]
        pages.append(body)
    ld += branch(*pages)
    ld += branch(*[[f'eq :l11 {faction(k)}', *flag(mesh,k,804,301,90,300),
                    *label(k,804,218,1050,RED)] for k in DISPLAY])
    ld += ['call_script ob_status :l11', *label('rel',755,186), *status(':l11',866,186),
           *branch(['eq reg2 1', *label('joined',804,155,850)],
                   ['eq reg0 1', *label('enough',804,155,850)],
                   ['store_sub reg2 80 reg1', *label('why',804,155,850,RED)]),
           *branch(['eq :l10 :l11', *button(APPLY,'using',867,24,150,False)],
                   ['eq reg0 1', *button(APPLY,'apply',867,24,150)],
                   button(APPLY,'no',867,24,150,False))]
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
