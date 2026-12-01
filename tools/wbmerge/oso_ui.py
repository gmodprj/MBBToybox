"""OSO 생성기: 화면 공통 도구. 조립과 실행은 oso_patch.py(모두 거기서 다시 내보낸다)."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from oso_const import *  # noqa: E402,F401,F403


def ui_kit(mesh, text, place, keep):
    """화면 공통 도구: 슬롯 비우기, 머리(검사·제목·자금), 글자·게임 버튼, 확인 패널, 이벤트 분기, 패널 문구."""
    ok_s, cancel_s = CONFIRM_SLOTS

    def reset(slots):
        return [f'troop_set_slot {STORE} {UI_SLOT + k} -1' for k in slots]

    def head(title):
        # 사용 불가면 닫는다. :l20·:l21 = 변환 원본(기사·하사관), :l22·:l23 = 기사·하사관
        return ['presentation_set_duration 999999', 'set_fixed_point_multiplier 1000',
                'call_script oso_validate 1', 'try_begin', '!eq reg0 0', 'presentation_set_duration 0', 'end_try',
                'assign :l20 reg4', 'assign :l21 reg5', 'assign :l22 reg1', 'assign :l23 reg2',
                *text(title, 500, 690, TF_CENTER | TF_OUTLINE), 'assign reg1 oso_funds', *text('hq_funds', 60, 640)]

    def tbutton(q, x, y, slot, w=None):  # 작은 버튼: 게임 버튼을 글자 길이에 맞춰 줄인 것(x = 왼쪽 끝, y = 같은 줄 글자의 y). 글자만 있는 버튼은 쓰지 않는다(A120)
        w = w or max(56, 12 * len(TEXT_OF[q]) + 36)
        return [f'create_game_button_overlay reg20 qstr_oso_{q}', f'position_set_x 1 {w}', f'position_set_y 1 {TB_H}', 'overlay_set_size reg20 1',
                *place(x + w // 2, y + 13 - TB_H // 2), *keep(slot)]

    def gbutton(q, x, y, slot):
        return [f'create_game_button_overlay reg20 qstr_oso_{q}', *place(x, y), *keep(slot)]

    def panel(body):
        # A121: 원본 예/아니오 팝업과 같은 판(message_window)·긴 버튼(longer_button). 글자·버튼이 판 위에 그려지도록 본문은 만들지 않는다
        x, y, w, h = POPUP
        return [f'create_mesh_overlay reg20 {mesh["mesh_oso_popup"]}', f'position_set_x 1 {w * 1000 // 693}', f'position_set_y 1 {h * 1000 // 436}',
                'overlay_set_size reg20 1', *place(x, y), *body,
                *pbutton('ok', POPUP_OK_Y, ok_s), *pbutton('cancel', POPUP_CANCEL_Y, cancel_s)]

    def pbutton(q, y, slot):
        w, h = POPUP_BTN
        return [*image_button(mesh, place, 500 - w // 2, y, w, h), *keep(slot), *text(q, 500, y + h // 2 - 13, TF_CENTER)]

    def ptext(q, x=500, y=POPUP_TEXT_Y):
        return text(q, x, y, TF_CENTER)

    def on(slot, acts):
        return [f'troop_get_slot :l2 {STORE} {UI_SLOT + slot}', 'try_begin', 'eq :l0 :l2', *acts, 'end_try']
    return reset, head, tbutton, gbutton, panel, on, ptext


def row_button(mesh, place, k, y, cond):
    """목록 줄(A122): 파티 화면 부대 목록과 같은 줄. 고른 줄(cond)은 눌린 모양. y는 같은 줄 글자의 y(지역 변수면 ROW_DY를 더해 넣는다)."""
    n, d = mesh[f'mesh_oso_row_{k}'], mesh[f'mesh_oso_row_{k}_down']
    return ['try_begin', *cond, f'create_image_button_overlay reg20 {d} {d}', ELSE, f'create_image_button_overlay reg20 {n} {d}', 'end_try',
            'position_set_x 1 1000', 'position_set_y 1 1000', 'overlay_set_size reg20 1', *place(ROW_X[k], y + ROW_DY if isinstance(y, int) else y)]


def image_button(mesh, place, x, y, w, h):
    """longer_button 이미지 버튼: 몸통 왼쪽 아래 (x, y), 너비 w, 높이 h(실측 2026-11-30: 크기 1000 = 몸통 700 x 75, 몸통 아래가 기준점보다 2 아래).
    y가 지역 변수면 2를 더한 값을 넣어 부른다."""
    return [f'create_image_button_overlay reg20 {mesh["mesh_oso_button"]} {mesh["mesh_oso_button_down"]}',
            f'position_set_x 1 {w * 1000 // 700}', f'position_set_y 1 {h * 1000 // 75}', 'overlay_set_size reg20 1', *place(x, y + 2 if isinstance(y, int) else y)]


def ui_ext(mesh, text, place, keep):
    """목록 줄 버튼과 숫자 입력칸(A120). row: 긴 버튼 + 왼쪽 정렬 글자(끝의 reg20 = 글자, 선택 색을 칠하는 곳).
    num: 다섯 자리 이상이 들어갈 수 있으면 글자 상자(숫자 상자는 폭을 못 바꿔 네 자리까지만 보임), 아니면 숫자 상자. on_num: 그 이벤트."""
    def row(q, k, y, slot, cond):
        return [*row_button(mesh, place, k, y, cond), *keep(slot), *text(q, ROW_CX[k], y, TF_CENTER), 'try_begin', *cond, f'overlay_set_color reg20 {ROW_SEL}', 'end_try']

    def num(lo, hi, x, y, slot, val, w=100):
        if isinstance(hi, int) and hi <= 10000:
            return [f'create_number_box_overlay reg20 {lo} {hi}', *place(x, y), *keep(slot), f'overlay_set_val reg20 {val}']
        return ['create_simple_text_box_overlay reg20', f'position_set_x 1 {w}', 'position_set_y 1 900', 'overlay_set_size reg20 1', *place(x, y + 3), *keep(slot),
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
