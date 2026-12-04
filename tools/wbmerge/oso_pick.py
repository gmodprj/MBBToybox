"""OSO_22 기사단 순찰대 거점 고르기(결정 A131, 사용자 의견 2026-12-03).

순찰대 화면의 '기준 거점'·'원정 대상' 바꾸기(한 칸씩 넘기기)를 목록에서 고르는 화면으로 바꾼다. 군사 명령 목표 고르기(OMCS)와 같은 구조에
종류(전체·도시·성·마을)·소유(전체·우리 나라·내 영지·다른 나라) 탭 필터를 둔다. 원정 대상은 원본 규칙대로 적 도시·성만.
상태는 trp_oso_store_4 슬롯(창고 쪽 병종, 슬롯은 비어 있음): N 0, 거점 1~60, 거리 101~160, 용도 200(1 기준 거점, 2 원정), 종류 201,
소유 202(값 + 1, 0이면 처음 = 우리 나라), 쪽 203, 고른 거점 204. 화면 오버레이 번호는 trp_oso_store_3 0~79. 새 전역 변수 없음.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from oso_const import *  # noqa: E402,F401,F403
from oso_ui import *  # noqa: E402,F401,F403

PRSNT = 'prsnt_oso_pick'
P = STORES[3]
S3 = STORES[2]
N_SLOT, C_SLOT, D_SLOT, PURPOSE, KIND, OWN, PAGE, SEL = 0, 1, 101, 200, 201, 202, 203, 204
MAX, ROWS = 60, 8
KINDS = ['전체', '도시', '성', '마을']
OWNS = ['전체', '우리 나라', '내 영지', '다른 나라']
OWN_DEFAULT = 1                          # 기준 거점을 처음 열면 '우리 나라'
CASTLE_FROM = 'p_castle_1'
SCRIPTS = ['oso_pick_add', 'oso_pick_list', 'oso_pick_open', 'oso_pick_apply']
TEXTS_PK = [('pk_t1', '기준 거점 고르기'), ('pk_t2', '원정 대상 고르기'), ('pk_kind', '종류'), ('pk_own', '소유'),
            *[(f'pk_k{i}', t) for i, t in enumerate(KINDS)], *[(f'pk_o{i}', t) for i, t in enumerate(OWNS)],
            ('pk_enemy', '원정 대상은 적 도시와 성만 나옵니다'),
            ('pk_n', '{reg1}개 ({reg2}/{reg3}쪽), 요새에서 가까운 순서'), ('pk_n60', '가까운 60개 ({reg2}/{reg3}쪽), 요새 기준'),
            ('pk_row', '{s1} ({s2}), 거리 {reg1}'), ('pk_none', '조건에 맞는 거점이 없습니다.'),
            ('pk_sel', '고른 거점: {s1}'), ('pk_pick', '거점을 고르고 정하기를 누릅니다.'),
            ('pk_set', '정하기'), ('pk_back', '뒤로'), ('pk_prev', '이전'), ('pk_next', '다음'), ('op_pick', '고르기')]
TEXT_OF.update({f'oso_{k}': v for k, v in TEXTS_PK})
TITLE_ICON['pk_t1'] = 'compass'
TF_RIGHT = 8


def g(dst, slot):
    return [f'troop_get_slot {dst} {P} {slot}']


def s(slot, val):
    return [f'troop_set_slot {P} {slot} {val}']


def own_ok(c, fac, code, t1):
    """소유 필터 code(0 전체, 1 우리 나라, 2 내 영지, 3 다른 나라)에 c가 맞지 않으면 :l10을 0으로. fac = 순찰대 세력.
    (try 블록 안 조건 실패는 반복을 건너뛰지 않으므로 표시 변수로 판정한다)"""
    return ['assign :l29 0', 'try_begin', f'party_slot_eq {c} {LORD_SLOT} trp_player', 'assign :l29 2', ELSE,
            f'store_faction_of_party {t1} {c}', f'eq {t1} {fac}', 'assign :l29 1', 'end_try',      # :l29 2 내 영지, 1 우리 나라(내 것 아님), 0 다른 나라
            'try_begin', f'eq {code} 1', '!ge :l29 1', 'assign :l10 0', ELSE, f'eq {code} 2', '!eq :l29 2', 'assign :l10 0',
            ELSE, f'eq {code} 3', '!eq :l29 0', 'assign :l10 0', 'end_try']


def scripts():
    B = {}
    # <거점> <거리>: 가까운 순으로 끼워 넣고 MAX개만 남긴다
    B['oso_pick_add'] = ['store_script_param :l0 1', 'store_script_param :l1 2', *g(':l2', N_SLOT), 'assign :l3 1',
                         'try_begin', f'ge :l2 {MAX}', f'troop_get_slot :l4 {P} {D_SLOT + MAX - 1}', 'ge :l1 :l4', 'assign :l3 0', 'end_try',
                         'try_begin', 'eq :l3 1', 'try_begin', f'!ge :l2 {MAX}', 'val_add :l2 1', *s(N_SLOT, ':l2'), 'end_try',
                         'store_sub :l5 :l2 1', 'assign :l6 0', 'assign :l10 :l5',
                         'try_for_range :l7 0 :l10', 'eq :l6 0', 'store_sub :l8 :l5 1', f'store_add :l11 :l8 {D_SLOT}', f'troop_get_slot :l9 {P} :l11',
                         'try_begin', 'gt :l9 :l1', f'store_add :l12 :l5 {D_SLOT}', f'troop_set_slot {P} :l12 :l9',
                         f'store_add :l11 :l8 {C_SLOT}', f'troop_get_slot :l9 {P} :l11', f'store_add :l12 :l5 {C_SLOT}', f'troop_set_slot {P} :l12 :l9', 'assign :l5 :l8',
                         ELSE, 'assign :l6 1', 'end_try', 'end_try',
                         f'store_add :l12 :l5 {D_SLOT}', f'troop_set_slot {P} :l12 :l1', f'store_add :l12 :l5 {C_SLOT}', f'troop_set_slot {P} :l12 :l0', 'end_try']
    # 지금 용도·필터로 목록을 만든다 → reg0 개수
    B['oso_pick_list'] = [*s(N_SLOT, 0), *g(':l0', PURPOSE), *g(':l1', KIND), *g(':l2', OWN), 'val_sub :l2 1', 'try_begin', '!ge :l2 0', f'assign :l2 {OWN_DEFAULT}', 'end_try',
                          'call_script oso_op_faction', 'assign :l3 reg0', f'assign :l4 {CENTERS[1]}', 'try_begin', 'eq :l0 2', f'assign :l4 {VILLAGE_FROM}', 'end_try',
                          f'try_for_range :l5 {CENTERS[0]} :l4',
                          'assign :l6 3', 'try_begin', f'!ge :l5 {CASTLE_FROM}', 'assign :l6 1', ELSE, f'!ge :l5 {VILLAGE_FROM}', 'assign :l6 2', 'end_try',
                          'assign :l10 1', 'try_begin', 'gt :l1 0', '!eq :l1 :l6', 'assign :l10 0', 'end_try',
                          'try_begin', 'eq :l0 2',      # 원정: 적 도시·성(원본 oso_op_xset과 같은 판정)
                          'store_faction_of_party :l7 :l5', 'store_relation :l8 :l3 :l7', 'try_begin', 'eq :l7 :l3', 'assign :l10 0', ELSE, 'ge :l8 0', 'assign :l10 0', 'end_try',
                          ELSE, *own_ok(':l5', ':l3', ':l2', ':l7'), 'end_try',
                          'eq :l10 1', f'store_distance_to_party_from_party :l9 :l5 {SH}', 'call_script oso_pick_add :l5 :l9', 'end_try', *g('reg0', N_SLOT)]
    # <용도> <지금 거점>: 화면을 연다(필터는 지난번 값, 쪽은 처음, 고른 것은 지금 거점)
    B['oso_pick_open'] = ['store_script_param :l0 1', 'store_script_param :l1 2', *s(PURPOSE, ':l0'), *s(PAGE, 0), *s(SEL, ':l1'),
                          'try_begin', 'eq :l0 2', *g(':l2', KIND), 'eq :l2 3', *s(KIND, 0), 'end_try',
                          f'start_presentation {PRSNT}']
    # <순찰대 번호>: 고른 거점을 적용 → reg0 1 바꿈
    base = lambda dst: [f'store_mul {dst} :l0 {OP_W}', f'val_add {dst} {OP_BASE}']  # noqa: E731
    B['oso_pick_apply'] = ['store_script_param_1 :l0', *g(':l1', SEL), *g(':l2', PURPOSE), 'assign reg0 0', *base(':l3'),
                           'try_begin', 'gt :l1 0',
                           'try_begin', 'eq :l2 1', f'store_add :l4 :l3 {F_ANCHOR}', f'troop_set_slot {OPS} :l4 :l1', 'assign reg0 1',
                           ELSE, f'store_add :l4 :l3 {F_XC}', f'troop_set_slot {OPS} :l4 :l1', 'call_script oso_op_xset :l0 0', 'end_try',
                           f'store_add :l4 :l3 {F_PARTY}', f'troop_get_slot :l5 {OPS} :l4', 'try_begin', 'gt :l5 0',
                           f'store_add :l4 :l3 {F_TARGET}', f'troop_set_slot {OPS} :l4 0', 'call_script oso_op_set_ai :l0', 'end_try', 'end_try']
    return B


def presentation(mesh, text, place):
    keep3 = lambda slot: [f'troop_set_slot {S3} {slot} reg20']  # noqa: E731
    _, _, tbutton, gbutton, _, _, _ = ui_kit(mesh, text, place, keep3)
    me, back = f'start_presentation {PRSNT}', f'start_presentation {OPATROL}'

    def on3(slot, acts):
        return [f'troop_get_slot :l2 {S3} {slot}', 'try_begin', 'eq :l0 :l2', *acts, 'end_try']
    red = ['overlay_set_color reg20 %d' % RED]
    ld = ['presentation_set_duration 999999', 'set_fixed_point_multiplier 1000', *[f'troop_set_slot {S3} {k} -1' for k in range(30)],
          'call_script oso_pick_list', 'assign :l10 reg0', *g(':l11', PURPOSE), *g(':l12', KIND), *g(':l13', OWN), 'val_sub :l13 1',
          'try_begin', '!ge :l13 0', f'assign :l13 {OWN_DEFAULT}', 'end_try',
          f'store_add :l14 :l10 {ROWS - 1}', f'val_div :l14 {ROWS}', 'val_max :l14 1', *g(':l15', PAGE), 'store_sub :l16 :l14 1', 'val_clamp :l15 0 :l14', 'val_min :l15 :l16', *s(PAGE, ':l15'),
          'try_begin', 'eq :l11 2', *frame(mesh, place, 'move', foot=True), ELSE, *frame(mesh, place, TITLE_ICON['pk_t1'], foot=True), 'end_try',
          'try_begin', 'eq :l11 2', *text('pk_t2', 500, 690, TF_CENTER | TF_OUTLINE), ELSE, *text('pk_t1', 500, 690, TF_CENTER | TF_OUTLINE), 'end_try',
          *card(mesh, place, 50, 574, 900, 96),
          *list_well(mesh, place, 'l', 498, ROWS, 38),
          *card(mesh, place, 394, 88, 556, 72),
          # 종류 탭(원정은 마을 없음)
          *text('pk_kind', 66, 631), *size(920), *color(MUTED)]
    for i in range(len(KINDS)):
        cond = ['eq :l11 2'] if i == 3 else []
        ld += ['try_begin', *(['!eq :l11 2'] if cond else []), *tbutton(f'pk_k{i}', 128 + 122 * i, 631, i, 114), 'try_begin', f'eq :l12 {i}', *red, 'end_try', 'end_try']
    ld += ['try_begin', 'eq :l11 2', *text('pk_enemy', 66, 587), *size(900), *color(MUTED), ELSE, *text('pk_own', 66, 587), *size(920), *color(MUTED)]
    for i in range(len(OWNS)):
        ld += [*tbutton(f'pk_o{i}', 128 + 122 * i, 587, 4 + i, 114), 'try_begin', f'eq :l13 {i}', *red, 'end_try']
    ld += ['end_try',
           'assign reg1 :l10', 'store_add reg2 :l15 1', 'assign reg3 :l14',
           'try_begin', f'ge :l10 {MAX}', *text('pk_n60', 946, 544, TF_RIGHT), ELSE, *text('pk_n', 946, 544, TF_RIGHT), 'end_try', *size(880), *color(MUTED),
           'try_begin', 'eq :l10 0', *text('pk_none', 500, 366, TF_CENTER), *color(WELL_TEXT), 'end_try',
           *g(':l17', SEL), f'store_mul :l18 :l15 {ROWS}']
    for r in range(ROWS):
        y = 498 - 38 * r
        ld += ['try_begin', f'store_add :l19 :l18 {r}', 'gt :l10 :l19', f'store_add :l20 :l19 {C_SLOT}', f'troop_get_slot :l21 {P} :l20',
               f'store_add :l20 :l19 {D_SLOT}', f'troop_get_slot reg1 {P} :l20', 'str_store_party_name 1 :l21', 'store_faction_of_party :l22 :l21', 'str_store_faction_name 2 :l22',
               *row_button(mesh, place, 'l', y, ['eq :l17 :l21']), *keep3(10 + r), *text('pk_row', ROW_CX['l'], y, TF_CENTER), *size(920),
               'try_begin', 'eq :l17 :l21', f'overlay_set_color reg20 {ROW_SEL}', 'end_try', 'end_try']
    ld += ['try_begin', 'gt :l15 0', *tbutton('pk_prev', 394, 178, 20, 96), 'end_try',
           'try_begin', '!ge :l15 :l16', *tbutton('pk_next', 510, 178, 21, 96), 'end_try',
           'try_begin', 'gt :l17 0', 'party_is_active :l17', 'str_store_party_name 1 :l17', *text('pk_sel', 412, 114), *size(920),
           *icon(mesh, place, 'check', 222, 27, 36), *gbutton('pk_set', 350, 24, 22, 190, 42), *gbutton('pk_back', 650, 24, 23, 190, 42),
           ELSE, *text('pk_pick', 412, 114), *size(900), *color(MUTED), *gbutton('pk_back', 500, 24, 23, 190, 42), 'end_try']
    run = ['try_begin', 'key_clicked 1', back, 'end_try']
    ev = ['store_trigger_param_1 :l0', *g(':l15', PAGE),
          # 탭을 바꾸면 고른 거점을 비운다(최종 검수 OSX-C11: 바뀐 목록에 없는 거점이 '정하기'로 정해지지 않게)
          *[x for i in range(len(KINDS)) for x in on3(i, [*s(KIND, i), *s(PAGE, 0), *s(SEL, 0), me])],
          *[x for i in range(len(OWNS)) for x in on3(4 + i, [*s(OWN, i + 1), *s(PAGE, 0), *s(SEL, 0), me])],
          *[x for r in range(ROWS) for x in on3(10 + r, [f'store_mul :l3 :l15 {ROWS}', f'val_add :l3 {r + C_SLOT}', f'troop_get_slot :l4 {P} :l3', *s(SEL, ':l4'), me])],
          *on3(20, ['val_sub :l15 1', *s(PAGE, ':l15'), me]), *on3(21, ['val_add :l15 1', *s(PAGE, ':l15'), me]),
          *on3(22, [f'troop_get_slot :l5 {STORE} {OP_SEL_SLOT}', f'val_clamp :l5 0 {OP_MAX}', 'call_script oso_pick_apply :l5', back]),
          *on3(23, [back])]
    return ld, run, ev
