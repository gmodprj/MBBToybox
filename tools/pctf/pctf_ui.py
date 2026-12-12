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
    """화면 이벤트의 결과 알림을 왼쪽 위 줄에 보여 준다(게임 메시지는 그대로 둔다). 알림이 뜨면 그 자리에서 줄 글자를 바꾸고,
    보관해 두었다가 다시 그릴 때도 한 번 보인다. 색이 없는 알림에는 양피지 위 색(NOTE_NEWS)을 붙인다(V035). 줄 글자는 늘 만들고(없으면 빈 글) 그 겹침 번호를 UI_STATUS_OV에 적는다."""
    holder, q, D = c.get('status_holder', 0), c['q'], c['data']
    if any(a == local(70) for x in event for a in x[1:]):
        raise SystemExit('상태 줄 지역 변수 70을 화면 이벤트가 쓴다')
    # 이벤트마다 보관과 화면의 줄을 먼저 비운다. 앞선 알림이 남거나 나중 화면에 뒤늦게 뜨지 않게 한다.
    out = [(o['str_store_string'], 15, q['blank']), (o['troop_set_name'], holder, 15),
           (o['troop_get_slot'], local(70), D, UI_STATUS_OV), (o['overlay_set_text'], local(70), q['blank'])]
    for x in event:
        out.append((*x, NOTE_NEWS) if x[0] == o['display_message'] and len(x) == 2 else x)
        if x[0] == o['display_message']:
            out += [(o['str_store_string'], 15, x[1]), (o['troop_set_name'], holder, 15), (o['overlay_set_text'], local(70), q['status_line'])]
    show = [(o['str_store_troop_name'], 15, holder),
            (o['create_text_overlay'], local(70), q['status_line'], 0), (o['troop_set_slot'], D, UI_STATUS_OV, local(70)),
            (o['position_set_x'], 1, 92), (o['position_set_y'], 1, 724), (o['overlay_set_position'], local(70), 1),
            (o['position_set_x'], 1, 800), (o['position_set_y'], 1, 800), (o['overlay_set_size'], local(70), 1),
            (o['str_store_string'], 15, q['blank']), (o['troop_set_name'], holder, 15)]
    k = 1 if load and load[0][0] == o['set_fixed_point_multiplier'] else 0
    return load[:k] + show + load[k:], out


def esc_run(o, c, event, slots):
    """Esc = 화면에 있는 취소(남기) 또는 뒤로 버튼. slots는 그 버튼들의 겹침 번호가 든 슬롯(앞의 것부터, 없으면 -1).
    이벤트 연산을 그대로 쓰되 누른 겹침 번호(트리거 인수 1)를 그 버튼으로, 인수 2를 0으로 바꾼다."""
    esc, tmp, D = local(90), local(91), c['data']
    out = [(o['key_clicked'], 1), (o['assign'], esc, -1)]
    for s in slots:
        out += [(o['try_begin'],), (o['eq'], esc, -1), (o['troop_get_slot'], tmp, D, s), (o['assign'], esc, tmp), (o['try_end'],)]
    out.append((o['ge'], esc, 0))
    for x in event:
        out.append((o['assign'], x[1], esc) if x[0] == o['store_trigger_param_1'] else (o['assign'], x[1], 0) if x[0] == o['store_trigger_param_2'] else x)
    return out


INK, RED, MUTED, GREEN, DANGER = 0x0A0502, 0xAA2200, 0x4E3D2C, 0x1D6A2E, 0xA01818


class Kit:
    """화면 장식·크기 도구(2026-12-01). 겹침 번호는 l9, 위치 레지스터는 2(크기)·1(자리)를 쓴다.
    장식(plate·rule·card·icon)은 글자·버튼보다 먼저 만든다."""
    def __init__(self, o, c):
        self.op, self.place = ui_ops(o); self.L = local(9); self.plane = c.get('mesh_plane', 0); self.icons = c.get('icons', {})

    def size(self, w, h=None):
        """방금 만든 겹침(l9)의 크기. 글자는 size(900)처럼, 게임 버튼은 화면 단위 size(185, 38)."""
        return [self.op('position_set_x', 2, w), self.op('position_set_y', 2, w if h is None else h), self.op('overlay_set_size', self.L, 2)]

    def text_box(self, w):
        """글자 상자: 너비는 화면 단위, 높이는 배율(1000 = 약 25단위)이라 게임 버튼과 다르다."""
        return self.size(w, 1150)

    def color(self, c):
        return [self.op('overlay_set_color', self.L, c)]

    def plate(self, x, y, w, h, c=0x2B1D12, a=0x1C):
        return [self.op('create_mesh_overlay', self.L, self.plane), *self.color(c), self.op('overlay_set_alpha', self.L, a), *self.place(self.L, x, y), *self.size(w * 50, h * 50)]

    def rule(self, x, y, w, h=2):
        return self.plate(x, y, w, h, 0x5A4630, 0x90)

    def card(self, x, y, w, h):
        return [*self.plate(x, y, w, h), *self.rule(x, y, w), *self.rule(x, y + h - 2, w)]

    def frame(self, ic, x=54, bar=True):
        """제목 아래 선, 하단 바(버튼 줄 y 24 안팎), 왼쪽 위 제목 아이콘.
        확인·입력 상태가 있는 화면은 bar=False로 부르고, 하단 바에 버튼이 있는 상태에서만 bar()를 따로 그린다(DSN-42)."""
        return [*self.rule(50, 678, 900), *(self.bar() if bar else []), *self.icon(ic, x, 682, 38)]

    def bar(self):
        """하단 바 띠."""
        return self.plate(36, 14, 928, 60, 0x2C2418, 0x70)

    def icon(self, name, x, y, h=40, c=INK):
        """아이콘(wbmerge/ui_icons.py NAMES). 왼쪽 아래 (x, y), 높이 h, 너비 h x 0.7. 메시가 없으면 그리지 않는다."""
        m = self.icons.get(name)
        if m is None and self.icons:
            raise KeyError(f'없는 아이콘: {name}')
        return [] if m is None else [self.op('create_mesh_overlay', self.L, m), *self.color(c), *self.place(self.L, x, y), *self.size(h * 10)]
