"""OSO 생성기: 화면 공통 도구. 조립과 실행은 oso_patch.py(모두 거기서 다시 내보낸다)."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from oso_const import *  # noqa: E402,F401,F403
import re  # noqa: E402

# A123 화면 장식(2026-12-01): 판·구분선·하단 바·아이콘. mesh_white_plane은 크기 1000 = 20단위. 장식 메시는 글자·버튼보다 먼저 만든다
INK, INK_LINE, INK_CARD, INK_BAR = 0x0A0502, (0x5A4630, 0x90), (0x2B1D12, 0x1C), (0x2C2418, 0x70)      # 아이콘 색, (색, 불투명도)
INK_WELL = (0x18120C, 0xD8)       # 어두운 목록 바탕(안 A): 그림자·검은 테 흡수
INK_WELL_TOP = (0x0C0805, 0xE8)   # 위·왼쪽 음각 그림자 선
INK_WELL_EDGE = (0x5A4630, 0xA0)  # 아래·오른쪽 테두리 선
WELL_TEXT = 0xD4C4A8              # 어두운 바탕 위 빈 목록 안내 등 보조 글자색
WELL_PAD = (6, 6, 6, 8)           # 좌, 우, 위, 아래 여백
RED, MUTED, GREEN = 0xAA2200, 0x4E3D2C, 0x1D6A2E      # 고른 것·경고, 안내, 충족
NOTE_NEWS, NOTE_BAD, NOTE_ME = 0x1A2F6B, 0x8A1C00, 0x6E3400      # 자체 양피지 화면·게임 메뉴 위에 뜨는 알림: 소식, 거절·모자람, 플레이어 일. 지도·대화·전투·어두운 원본 창 위 알림은 밝은 색 그대로(최종 검수 2차 V035)
TF_RIGHT = 8
FOOT = (36, 14, 928, 60)       # 하단 바: 왼쪽 아래 x·y, 너비, 높이. 하단 버튼 줄(y 24)이 이 위에 놓인다
FOOT_L = ':l89'                # 하단 바 띠의 오버레이 번호를 두는 지역 변수(불러오기 블록 안에서만 쓴다. 화면들이 쓰는 :l0~:l70·:l90·:l91과 겹치지 않는다)
NOTE_X = 370                   # 왼쪽 아래 엔진 알림 구역(x 20~360, y 85~190) 오른쪽: y 190 아래에 놓는 안내·상태 줄은 왼쪽 정렬로 여기서 시작한다(수정 지시서 3)


def color(c, ov='reg20'):
    return [f'overlay_set_color {ov} {c}']


def size(s, ov='reg20'):
    """글자 크기(1000이 기본, 800보다 작게 쓰지 않는다)."""
    return [f'position_set_x 1 {s}', f'position_set_y 1 {s}', f'overlay_set_size {ov} 1']


def plate(mesh, place, x, y, w, h, ink=INK_CARD):
    return [f'create_mesh_overlay reg20 {mesh["mesh_white_plane"]}', f'overlay_set_color reg20 {ink[0]}', f'overlay_set_alpha reg20 {ink[1]}',
            f'position_set_x 1 {w * 50}', f'position_set_y 1 {h * 50}', 'overlay_set_size reg20 1', *place(x, y)]


def rule(mesh, place, x, y, w, h=2):
    """구분선. 세로선은 w=2로."""
    return plate(mesh, place, x, y, w, h, INK_LINE)


def card(mesh, place, x, y, w, h):
    """옅은 판과 위아래 선. 관련된 글자·버튼을 한 묶음으로 보이게 한다. (x, y)는 왼쪽 아래."""
    return [*plate(mesh, place, x, y, w, h), *rule(mesh, place, x, y, w), *rule(mesh, place, x, y + h - 2, w)]


def list_well(mesh, place, k, y_top, n_rows, pitch=ROW_P, x=None, w=None, dy=ROW_DY, pad=WELL_PAD, row_h=ROW_H):
    """목록 줄 버튼 뒤 어두운 홈(안 A). k='s'|'l'(커스텀 폭은 k=None, x=..., w=..., dy=...).
    y_top은 맨 윗줄 글자의 y(row/row_button과 동일 기준), row_h는 줄 그림의 높이. row_button·빈 안내 글자보다 먼저 둔다."""
    rx = ROW_X[k] if x is None else x
    rw = ROW_WIDTHS[k] if w is None else w
    pl, pr, pt, pb = pad
    wx, ww = rx - pl, rw + pl + pr
    wy = y_top + dy - pitch * (n_rows - 1) - pb
    wh = pitch * (n_rows - 1) + row_h + pt + pb
    return [
        *plate(mesh, place, wx, wy, ww, wh, INK_WELL),
        *plate(mesh, place, wx, wy + wh - 2, ww, 2, INK_WELL_TOP),
        *plate(mesh, place, wx, wy + 2, 2, wh - 4, INK_WELL_TOP),
        *plate(mesh, place, wx, wy, ww, 2, INK_WELL_EDGE),
        *plate(mesh, place, wx + ww - 2, wy + 2, 2, wh - 4, INK_WELL_EDGE),
    ]


# 화면 제목의 아이콘(A124): 모든 화면에 하나. 제목 문구 키 → 이름
# DSN-34: 그 화면으로 들어가는 버튼의 아이콘과 같은 그림(주둔군·시설 = 본부의 기능 버튼, 창고 재고 = 창고 화면의 재고 버튼)
TITLE_ICON = dict(gs_title='army', tr_title='training', sto_title='storage', stk_title='checklist', pt_title='patrol', op_title='command', rp_title='report', fc_title='workshop',
                  pm_title='promote', rc_title='recruit', fn_title='finance', ei_title='export_castle')


def frame(mesh, place, ic, foot=False):
    """화면 틀: 제목 아래 선, 하단 바, 왼쪽 위 제목 아이콘. foot=True(OSO·OMCS 화면)면 하단 바 띠의 오버레이 번호를 FOOT_L에 둔다(확인 패널이 뜨면 panel이 띠를 숨긴다, DSN-29). 같은 틀을 쓰는 DFES·보석 꺼내기 화면은 panel을 쓰지 않으므로 켜지 않는다(생성 결과 그대로)."""
    return [*rule(mesh, place, 50, 678, 900), *plate(mesh, place, *FOOT, INK_BAR), *([f'assign {FOOT_L} reg20'] if foot else []), *icon(mesh, place, ic, 54, 682, 38)]


def icon(mesh, place, name, x, y, h=40, c=INK):
    """아이콘(ui_icons.py의 NAMES): 왼쪽 아래 (x, y), 높이 h(너비는 h x 0.7). 아이콘 메시가 없는 빌드에서는 그리지 않는다."""
    c = 0x600000 if c == RED else c            # 메시는 지정값보다 밝게 나온다(게임 내)
    m = mesh.get(f'mesh_ic_{name}')
    if m is None and 'mesh_ic_barracks' in mesh:
        raise KeyError(f'없는 아이콘: {name}')
    return [] if m is None else [f'create_mesh_overlay reg20 {m}', f'overlay_set_color reg20 {c}', *size(h * 10), *place(x, y)]


def tb_width(q):
    """작은 버튼 너비: 좁으면 글자가 함께 줄어든다(게임 내 실측). 치환 토큰은 세 글자로 본다."""
    t = re.sub(r'[{][^}]*[}]', '000', TEXT_OF[q])
    return max(56 if t.isdigit() else 92, sum(16 if ord(c) > 127 else 9 for c in t) + 46)


def ui_kit(mesh, text, place, keep):
    """화면 공통 도구: 슬롯 비우기, 머리(검사·제목·자금), 글자·게임 버튼, 확인 패널, 이벤트 분기, 패널 문구."""
    ok_s, cancel_s = CONFIRM_SLOTS

    def reset(slots):
        return [f'troop_set_slot {STORE} {UI_SLOT + k} -1' for k in slots]

    def head(title, pick=False):
        # 사용 불가면 닫는다. :l20·:l21 = 변환 원본(기사·하사관), :l22·:l23 = 기사·하사관. pick: 모집소·승급소는 고른 기사단(OSO_19)
        return ['presentation_set_duration 999999', 'set_fixed_point_multiplier 1000',
                'call_script oso_validate 1', *(['call_script oso_ord_pick'] if pick else []), 'try_begin', '!eq reg0 0', 'presentation_set_duration 0', 'end_try',
                'assign :l20 reg4', 'assign :l21 reg5', 'assign :l22 reg1', 'assign :l23 reg2',
                *frame(mesh, place, TITLE_ICON[title], foot=True), *text(title, 500, 690, TF_CENTER | TF_OUTLINE), 'assign reg1 oso_funds', *text('hq_funds', 60, 640)]

    def tbutton(q, x, y, slot, w=None):  # 작은 버튼: 게임 버튼을 글자 길이에 맞춰 줄인 것(x = 왼쪽 끝, y = 같은 줄 글자의 y). 글자만 있는 버튼은 쓰지 않는다(A120)
        w = w or tb_width(q)
        return [f'create_game_button_overlay reg20 qstr_oso_{q}', f'position_set_x 1 {w}', f'position_set_y 1 {TB_H}', 'overlay_set_size reg20 1',
                *place(x + w // 2, y + 13 - TB_H // 2), *keep(slot)]

    def gbutton(q, x, y, slot, w=None, h=42):      # x = 가운데, y = 아래. w를 주면 크기를 정한다(글자가 줄지 않게 넓히는 용도)
        return [f'create_game_button_overlay reg20 qstr_oso_{q}', *([f'position_set_x 1 {w}', f'position_set_y 1 {h}', 'overlay_set_size reg20 1'] if w else []), *place(x, y), *keep(slot)]

    def panel(body, ok=True):
        # A121: 원본 예/아니오 팝업과 같은 판(message_window)·긴 버튼(longer_button). 글자·버튼이 판 위에 그려지도록 본문은 만들지 않는다
        x, y, w, h = POPUP
        # DSN-29: 본문과 하단 버튼을 그리지 않으므로 빈 하단 바 띠도 숨긴다(frame이 FOOT_L에 번호를 둔다. panel을 쓰는 화면은 모두 frame(..., foot=True) 뒤에 panel을 부른다)
        return [f'overlay_set_alpha {FOOT_L} 0',
                f'create_mesh_overlay reg20 {mesh["mesh_oso_popup"]}', f'position_set_x 1 {w * 1000 // 693}', f'position_set_y 1 {h * 1000 // 436}',
                'overlay_set_size reg20 1', *place(x, y), *body,
                *(pbutton('ok', POPUP_OK_Y, ok_s) if ok else []), *pbutton('cancel', POPUP_CANCEL_Y, cancel_s)]

    def pbutton(q, y, slot):
        w, h = POPUP_BTN
        return [*image_button(mesh, place, 500 - w // 2, y, w, h), *keep(slot), *text(q, 500, y + h // 2 - 13, TF_CENTER)]

    def ptext(q, x=500, y=POPUP_TEXT_Y):
        return text(q, x, y, TF_CENTER)

    def on(slot, acts):
        return [f'troop_get_slot :l2 {STORE} {UI_SLOT + slot}', 'try_begin', 'eq :l0 :l2', *acts, 'end_try']
    return reset, head, tbutton, gbutton, panel, on, ptext


def row_button(mesh, place, k, y, cond, x=None):
    """목록 줄(A122): 파티 화면 부대 목록과 같은 줄. 고른 줄(cond)은 눌린 모양. y는 같은 줄 글자의 y(지역 변수면 ROW_DY를 더해 넣는다).
    x는 줄 왼쪽 끝(주지 않으면 ROW_X[k]. 목록을 다른 열에 둘 때만 준다)."""
    n, d = mesh[f'mesh_oso_row_{k}'], mesh[f'mesh_oso_row_{k}_down']
    return ['try_begin', *cond, f'create_image_button_overlay reg20 {d} {d}', ELSE, f'create_image_button_overlay reg20 {n} {d}', 'end_try',
            'position_set_x 1 1000', 'position_set_y 1 1000', 'overlay_set_size reg20 1', *place(ROW_X[k] if x is None else x, y + ROW_DY if isinstance(y, int) else y)]


def image_button(mesh, place, x, y, w, h):
    """longer_button 이미지 버튼: 몸통 왼쪽 아래 (x, y), 너비 w, 높이 h(실측 2026-11-30: 크기 1000 = 몸통 700 x 75, 몸통 아래가 기준점보다 2 아래).
    y가 지역 변수면 2를 더한 값을 넣어 부른다."""
    return [f'create_image_button_overlay reg20 {mesh["mesh_oso_button"]} {mesh["mesh_oso_button_down"]}',
            f'position_set_x 1 {w * 1000 // 700}', f'position_set_y 1 {h * 1000 // 75}', 'overlay_set_size reg20 1', *place(x, y + 2 if isinstance(y, int) else y)]


def ui_ext(mesh, text, place, keep):
    """목록 줄 버튼과 숫자 입력칸(A120). row: 긴 버튼 + 왼쪽 정렬 글자(끝의 reg20 = 글자, 선택 색을 칠하는 곳).
    num: 다섯 자리 이상이 들어갈 수 있으면 글자 상자(숫자 상자는 폭을 못 바꿔 네 자리까지만 보임), 아니면 숫자 상자. on_num: 그 이벤트."""
    def row(q, k, y, slot, cond, x=None):      # x = 줄 왼쪽 끝(주지 않으면 ROW_X[k]). 글자는 줄 가운데
        return [*row_button(mesh, place, k, y, cond, x), *keep(slot), *text(q, ROW_CX[k] if x is None else x + ROW_WIDTHS[k] // 2, y, TF_CENTER), 'try_begin', *cond, f'overlay_set_color reg20 {ROW_SEL}', 'end_try']

    def num(lo, hi, x, y, slot, val, w=100):
        if isinstance(hi, int) and hi <= 10000:
            return [f'create_number_box_overlay reg20 {lo} {hi}', *place(x, y), *keep(slot), f'overlay_set_val reg20 {val}']
        return ['create_simple_text_box_overlay reg20', f'position_set_x 1 {w}', 'position_set_y 1 1000', 'overlay_set_size reg20 1', *place(x, y + 1), *keep(slot),
                f'assign reg19 {val}', 'overlay_set_text reg20 qstr_oso_num']

    def on_num(slot, lo, hi, val, acts):
        # 글자 상자는 Enter나 바깥을 누를 때만 이벤트가 온다(실측). 화면을 다시 열면 함께 누른 버튼이 사라지므로 글자만 고친다
        get = f'troop_get_slot :l2 {STORE} {UI_SLOT + slot}'
        if hi <= 10000 and lo == 0:
            return [get, 'try_begin', 'eq :l0 :l2', *acts, 'end_try']
        return [get, 'try_begin', '!eq :l2 -1', 'eq :l0 :l2', f'assign :l1 {val}',
                'try_begin', 'str_is_integer 0', 'str_to_num :l1 0 0', 'end_try', f'val_clamp :l1 {lo} {hi}', *acts,
                get, f'assign reg19 {val}', 'overlay_set_text :l2 qstr_oso_num', 'end_try']
    return row, num, on_num
