"""A안. safe 배치 화면은 유지하고 배치 종료와 새 화면에 같은 위치를 적용한다."""
from port_items import PortError
from rtc_units import over

DY = 29
BASE = 606
Y = BASE + DY
BUTTONS = (398, 514)


def unique(text, key, count=1):
    if text.count(key) != count:
        raise PortError('safe HUD structure changed: ' + key)
    return text.index(key)


def move():
    """두 버튼은 텍스트가 바로 다음 번호다. 범례를 끈 상태는 번호를 읽지 않는다."""
    def place(x, y):
        return [f'position_set_x 1 {x}', f'position_set_y 1 {y}', 'overlay_set_position :l94 1']
    ops = ['try_begin', '!eq rtc_dep 2', 'get_player_agent_no :l91', 'ge :l91 0',
           'set_fixed_point_multiplier 1000']
    for i, x in enumerate(BUTTONS):
        ops += [f'agent_get_slot :l94 :l91 {6853+i}', *place(x,Y),
                'val_add :l94 1', *place(x+55,Y+7)]
    ops += ['try_begin', '!agent_slot_eq :l91 6821 1', 'agent_get_slot :l94 :l91 6835',
            *place(394,588+DY), 'val_add :l94 1', *place(394,569+DY)]
    for j in range(40):
        ops += ['val_add :l94 1', *place(498+round(j*5.5),564+DY)]
    return [*ops, 'end_try', 'set_fixed_point_multiplier 100', 'end_try']


def load(ops, text, asm):
    for slot in (6835,6853,6854):
        unique(text,f'agent_set_slot :l91 {slot} :l94')
    for y,n in [(564,40),(569,1),(588,1),(606,3),(613,3)]:
        unique(text,f'position_set_y 1 {y}',n)
    return ops+asm(move())


def finish(ops, text, asm):
    start = unique(text,'overlay_set_display rtc_ui_go 0')
    if text[start-2:start] != ['is_presentation_active prsnt_rtc_cam','ge rtc_ui_go 0']:
        raise PortError('Missing presentation guard')
    # The click and Enter paths both finish here. Hide both layers immediately.
    code = ['assign rtc_ldn 0', 'store_add :l94 rtc_ui_go 1','overlay_set_display :l94 0', *move()]
    return ops[:start+1]+asm(code)+ops[start+1:]


def run(ops, text, asm):
    unique(text,'is_between :l3 604 643',2)
    unique(text,'is_between :l3 606 641')
    new = list(ops)
    i = unique(text, 'or:gt 354 :l60')
    if text[i+1:i+4] != ['or:ge :l60 781', 'gt 544 :l61', 'call_script rtc_zone_hit :l60 :l61 16']:
        raise PortError('Unexpected height label guard')
    # Only move the occlusion boundary. Keep the projected world coordinates.
    new[i:i+3] = asm(['assign :l94 544', 'try_begin', '!eq rtc_dep 2',
                      f'val_add :l94 {DY}', 'end_try', *text[i:i+2], 'gt :l94 :l61'])
    for x in reversed(BUTTONS):
        i = unique(text, f'is_between :l2 {x-2} {x+112}') + 1
        if text[i:i+2] != ['is_between :l3 604 643', 'assign :l32 4']:
            raise PortError('Unexpected input mask')
        new[i:i+2] = asm(['try_begin', 'eq rtc_dep 2', *text[i:i+2],
                          'else_try_begin', '!eq rtc_dep 2', f'is_between :l3 {Y-2} {Y+37}',
                          'assign :l32 4', 'end_try'])
    return new


def zone(ops, text, asm):
    # Marker tests supply x bounds and bottom/top. Keep inactive legends transparent.
    start=unique(text,'ge :l4 440')
    end=unique(text,'!ge :l1 641')+1
    if text[start:end] != over((440,606,559,641)):
        raise PortError('safe GO area changed')
    zones = [*over((396,604,749,643)), 'else_try_begin', '!eq rtc_dep 2',
             *over((396,Y-2,626,Y+37))]
    for state, shift in [('eq',0),('!eq',DY)]:
        zones += ['else_try_begin',state+' rtc_dep 2',*over((388,560+shift,727,604+shift)),
                  'get_player_agent_no :l9','ge :l9 0','agent_slot_eq :l9 6836 1']
    return ops[:start]+asm(zones)+ops[end:]


def drag(ops, text, asm):
    """실제 포인터가 지면인 경우, 위로 투영된 화살촉이 HUD와 겹쳐도 놓기를 취소하지 않는다."""
    i = unique(text, 'eq reg0 0')
    if text[i-2:i+2] != ['call_script rtc_mark_at :l18 5', 'try_begin',
                         'eq reg0 0', 'assign rtc_lok -1']:
        raise PortError('Unexpected arrow visibility test')
    # rtc_mark_at returns projected x/y in reg1/2. Preserve its screen limits and
    # the old deployment GO guard. The input handler still rejects HUD releases.
    code = ['try_begin', '!eq rtc_dep 2', 'is_between reg1 391 631',
            f'is_between reg2 {Y-2} 660', 'else_try_begin', 'eq rtc_dep 2',
            'is_between reg1 391 754', 'is_between reg2 604 643',
            'or:gt 435 reg1', 'or:ge reg1 564', '!is_between reg2 606 641']
    for state, shift in [('eq',0),('!eq',DY)]:
        code += ['else_try_begin', state+' rtc_dep 2', 'is_between reg1 383 732',
                 f'is_between reg2 {560+shift} {604+shift}',
                 'agent_slot_eq :l9 6836 1']
    code += ['else_try_begin', 'assign rtc_lok -1', 'end_try']
    return ops[:i+1]+asm(code)+ops[i+2:]
