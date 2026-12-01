"""PCTF 생성기: 화면 공통 도구. 조립과 실행은 core_patch.py(모두 거기서 다시 내보낸다)."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pctf_const import *  # noqa: E402,F401,F403


def ws_focus(o, c, pool1, tree1):
    """공방을 열기 전에 선택 병종(Pool+1)과 트리 필터(트리+1)를 정하고 다른 필터·검색을 비운다."""
    D, q = c['data'], c['q']
    op = lambda name, *a: (o[name], *a)
    return [op('troop_set_slot', D, WS_POOL, pool1), op('troop_set_slot', D, WS_FTREE, tree1),
            op('troop_set_slot', D, WS_TAB, 0), op('troop_set_slot', D, WS_FTYPE, 0),
            op('troop_set_slot', D, WS_FPROF, 0), op('troop_set_slot', D, WS_PAGE, 0), op('troop_set_slot', D, WS_DIALOG, 0),
            op('str_store_string', 6, q['blank']), op('troop_set_name', c.get('search_ws', 0), 6)]


def with_status(o, c, load, event):
    """화면 이벤트의 결과 알림을 보관해 다음 그리기에서 왼쪽 위에 한 번 보여 준다(게임 메시지는 그대로 둔다)."""
    holder, q = c.get('status_holder', 0), c['q']
    # 이벤트마다 먼저 비운다. 다시 그리지 않는 분기의 알림이 나중 화면에 뒤늦게 뜨지 않게 한다.
    out = [(o['str_store_string'], 15, q['blank']), (o['troop_set_name'], holder, 15)]
    for x in event:
        out.append(x)
        if x[0] == o['display_message']:
            out += [(o['str_store_string'], 15, x[1]), (o['troop_set_name'], holder, 15)]
    show = [(o['str_store_troop_name'], 15, holder),
            (o['try_begin'],), (NEG | o['str_is_empty'], 15),
            (o['create_text_overlay'], local(70), q['status_line'], 0),
            (o['position_set_x'], 1, 15), (o['position_set_y'], 1, 708), (o['overlay_set_position'], local(70), 1),
            (o['position_set_x'], 1, 800), (o['position_set_y'], 1, 800), (o['overlay_set_size'], local(70), 1),
            (o['str_store_string'], 15, q['blank']), (o['troop_set_name'], holder, 15),
            (o['try_end'],)]
    k = 1 if load and load[0][0] == o['set_fixed_point_multiplier'] else 0
    return load[:k] + show + load[k:], out
