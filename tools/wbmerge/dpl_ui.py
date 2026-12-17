"""외교(DPL) 화면 4종: 외교(나라 목록·조약·선물), 강화 조건, 영주 전령, 규칙 설정. OSO 화면 도구(장식·버튼)를 쓴다."""
import oso_patch as O
import dfes_data as D
import dpl_data as DD
from dfes_dsl import tri, iff, loop, realm, PSF

S = DD.S
MAIN, TERMS, LORDS, RULES = 'prsnt_dpl', 'prsnt_dpl_terms', 'prsnt_dpl_lords', 'prsnt_dpl_rules'
SCREENS = [MAIN, TERMS, LORDS, RULES]
CAMP_OPT = 'mno_dpl_camp'
UI = DD.UI                 # 400~: 화면 요소, 500~: 목록 줄의 세력·병종
SHOWN, KING = UI + 90, UI + 91    # 실제 그린 대상. head가 매번 -1로 비운다.
ROWF = 500
ROWUI = 50                 # 외교 화면 나라 줄의 요소 자리 UI+50~(버튼 UI+10~41과 겹치지 않게)
CX = (92, 262, 326, 384, 434)  # 나라 목록 열(이름, 상태, 남은 일, 관계, 영지). 줄은 x 58~492
FROM = 29                  # 규칙 화면을 연 곳(0 외교, 1 DFES 현황)
LSEL = 28                  # 전령 화면에서 고른 영주
GIFT_OK = 31
AMBER = 0x9A4800           # 전쟁 중 글자(dfes_ui.AMBER와 같은 값). 붉은색은 고른 줄에만 쓴다
PG, LPG = 16, 22           # 한 쪽의 줄 수(나라 목록, 영주 목록: 11줄 x 2열). 맨 아랫줄이 알림 구역(y 190) 위에서 끝난다
DONE = 32                  # 강화 조건 화면에서 상대 사절의 제안을 매듭지었다(질문 메뉴를 닫는다)
ICONS = ['crown', 'swords', 'peace', 'castle', 'knight', 'scales', 'calendar', 'map', 'prev', 'next']

TEXTS = [
    ('camp', '외교 (조약과 선물, 영주 전령)'),
    ('m_title', '외교'), ('h_name', '나라'), ('h_st', '상태'), ('h_day', '남은 일'), ('h_rel', '관계'), ('h_terr', '영지'),
    ('v_s1', '{s1}'), ('v_num', '{reg1}'), ('v_dash', '-'), ('v_day', '{reg1}일'),
    ('st0', '평화'), ('st1', '불가침'), ('st2', '무역'), ('st3', '방위'), ('st4', '동맹'), ('st5', '전쟁'), ('st_me', '우리 나라'),
    ('pick', '왼쪽 목록에서 나라를 고르십시오.'),
    ('d_name', '{s1}'), ('d_king', '군주: {s1}'), ('d_king0', '군주: 없음'), ('d_size', '영지 {reg1}곳, 영주 {reg2}명'),
    ('d_rel', '플레이어와의 관계: {reg1}'), ('d_st', '우리 쪽과: {s2}'), ('d_st_d', '우리 쪽과: {s2} ({reg1}일 남음)'),
    ('d_tr_hd', '맺은 조약'), ('d_tr', '{s1}: {s2} ({reg1}일)'), ('d_tr0', '맺은 조약이 없습니다.'), ('d_tr_more', '외 {reg1}개'),
    ('d_act', '사절 보내기'), ('d_envoy', '사절이 {s1}에 가 있습니다.'), ('d_noking', '조약 제안과 선전포고는 자기 나라의 국왕만 할 수 있습니다.'),
    ('b_k1', '불가침'), ('b_k2', '무역'), ('b_k3', '방위'), ('b_k4', '동맹'), ('b_peace', '강화 조건'), ('b_war', '선전포고'),
    ('d_gift', '군주에게 선물'), ('b_g1', '1천 디나르'), ('b_g5', '5천 디나르'),
    ('b_lords', '영주 전령'), ('b_rules', '외교 규칙'), ('done', '닫기'), ('esc', 'Esc: 닫기'),
    ('pop_war', '{s1}에 선전포고합니다.^명분 없이 선전포고하면 명예를 1 잃고, 맺어 둔 조약을 깨면 5 잃습니다.'), ('ok', '확인'), ('cancel', '취소'),
    # 강화 조건
    ('t_title', '강화 조건: {s1}'), ('t_gold', '공물'), ('t_g0', '공물 없음'), ('t_gp', '우리가 {reg1} 디나르를 준다'), ('t_gm', '상대가 {reg1} 디나르를 준다'),
    ('t_want', '요구할 영지'), ('t_give', '넘겨줄 영지'), ('t_none', '없음'),
    ('b_m5', '-5천'), ('b_m1', '-1천'), ('b_p1', '+1천'), ('b_p5', '+5천'), ('b_prev', '이전'), ('b_next', '다음'),
    ('t_hint', '사절이 2~4일 뒤 답을 가져옵니다. 공물은 받아들여질 때 냅니다.'), ('t_hint2', '강화를 청한 상대의 사절이 곧바로 답합니다.'),
    ('b_send', '사절 보내기'), ('b_offer', '조건 제시'), ('t_nogold', '가진 돈보다 많은 공물은 줄 수 없습니다.'),
    ('t_yes', '{s1}이(가) 조건을 받아들여 강화했습니다.'), ('t_no', '{s1}의 사절이 조건을 거절했습니다.'),
    # 영주 전령
    ('l_title', '영주 전령'), ('l_hint', '영주를 고르고 명령을 고르십시오. 명령은 3일 동안 이어집니다.'), ('l_none', '전령을 보낼 영주가 없습니다.'),
    ('o0', '자유 행동'), ('o1', '나를 따르라'), ('o2', '가까운 거점으로'), ('o3', '거점 주변 순찰'), ('l_row', '{s1}'), ('l_ord', '{s2}'),
    ('b_back', '외교로'),
    # 규칙
    ('r_title', '외교 규칙'), *[(f'r_{k}', lb) for k, _, lb in DD.OPTS],
    ('r_days', '예비 영주 보충 간격 (일)'), ('r_days_r', f'기본 {DD.POOL_DAYS[0]}, {DD.POOL_DAYS[1]}~{DD.POOL_DAYS[2]}'),
    ('r_note', '규칙은 다음 날부터 적용됩니다. 끈 규칙은 이미 일어난 전쟁과 조약을 되돌리지 않습니다.'),
    ('r_pool_note', f'건국한 나라는 영지 수 x {DD.POOL_PER}명(최대 {DD.MAX_POOL}명)까지 공용 예비 영주 {DD.N_POOL}명에서 영주를 받습니다.'),
    ('b_reset', '기본값'),
    # 메뉴·대화
    ('q_offer', '조약 제안을 받았습니다^^{s1}의 사절이 {s2}을 제안합니다. 조약은 20일마다 한 단계씩 낮아지며, 모두 {reg1}일 동안 서로 전쟁을 하지 않습니다.{s3}'),
    ('q_yes', '받아들인다'), ('q_no', '거절한다'), ('q_terms', '조건을 내건다 (공물, 영지)'),
    ('g_lord1', '작은 선물을 드리고 싶습니다. (1천 디나르)'), ('g_lord3', '귀한 선물을 드리고 싶습니다. (3천 디나르)'),
    ('g_ok', '마음 써 주어 고맙소. 잊지 않겠소.'), ('g_no', '지금은 받지 않겠소.'),
    ('town_gift', '주민에게 기부한다 (2천 디나르, 번영)'),
]
# 나중에 더한 문구. 이 단계 문구의 맨 끝(예비 영주 이름 음절 뒤)에 붙여 앞 문구의 번호를 그대로 둔다
TEXTS2 = [
    ('n_void', '{s1}과(와) 전쟁이 나서 {s2} 제안은 없던 일이 되었습니다.'),
    ('n_keep', '{s1}과(와)는 이미 더 높은 조약을 맺고 있어 {s2} 제안은 없던 일이 되었습니다.'),
    ('n_lost', '사절이 돌아왔지만 {s1}에 낸 제안은 없던 일이 되었습니다. 공물과 영지는 그대로입니다.'),
    ('n_fief_x', '{s1}의 주인이 바뀌어 영지 이전은 이루어지지 않았습니다.'),
    ('n_fief_s', '{s1}이(가) 포위당하고 있어 영지 이전은 이루어지지 않았습니다.'),
    ('n_gift_full', '{s1}과(와)의 관계는 더 오를 수 없어 선물을 보내지 않았습니다.'),
    ('l_page', '{reg1} / {reg2}쪽'), ('l_esc', 'Esc: 외교로'),
    ('pop_reset', f'외교 규칙 {len(DD.OPTS)}개와 예비 영주 보충 간격을 기본값으로 되돌립니다.'),
    ('r_done', '완료'), ('r_esc', 'Esc: 완료'), ('t_esc', 'Esc: 취소'),
    ('n_donate_wait', '기부는 7일에 한 번만 할 수 있습니다.'), ('g_poor', '선물을 마련할 돈이 모자라 보이는구려.'),
    ('q_join3', '^방위 조약: 한쪽이 공격받으면 다른 쪽이 공격한 나라에 선전포고합니다.'),
    ('q_join4', '^동맹: 한쪽이 공격받거나 전쟁을 시작하면 다른 쪽도 그 상대에 선전포고합니다.'),
    ('q_sure', '조약을 맺습니다^^{s1}과(와) {s2}을 맺습니다. 조약은 20일마다 한 단계씩 낮아지며, 모두 {reg1}일 동안 서로 전쟁을 하지 않습니다.{s3}^^기한이 끝나기 전에 선전포고하면 조약을 깬 것이 되어 명예를 잃습니다.'),
    ('q_ok', '조약을 맺는다'), ('q_back', '다시 생각한다'),
]


def kit(mesh):
    def place(x, y, ov='reg20'):
        return [f'position_set_x 1 {x}', f'position_set_y 1 {y}', f'overlay_set_position {ov} 1']

    def text(q, x, y, sz=850, flags=O.TF_LEFT, c=None):
        return [f'create_text_overlay reg20 qstr_dpl_{q} {flags}', *place(x, y), *O.size(sz), *(O.color(c) if c is not None else [])]

    def keep(slot):
        return [f'troop_set_slot {S} {UI + slot} reg20']

    def btn(q, cx, by, slot, w, h=36):
        return [f'create_game_button_overlay reg20 qstr_dpl_{q}', f'position_set_x 1 {w}', f'position_set_y 1 {h}', 'overlay_set_size reg20 1', *place(cx, by), *keep(slot)]

    def ic(name, x, y, h=22, c=O.INK):
        return O.icon(mesh, place, name, x, y, h, c) if f'mesh_ic_{name}' in mesh else []

    def frame(title_ic):
        # 하단 바 띠의 번호를 FOOT_L에 둔다(확인 창이 뜨면 띠를 숨긴다)
        if 'mesh_ic_barracks' in mesh:
            return O.frame(mesh, place, title_ic, foot=True)
        return [*O.rule(mesh, place, 50, 678, 900), *O.plate(mesh, place, *O.FOOT, O.INK_BAR), f'assign {O.FOOT_L} reg20']

    def head():
        return ['presentation_set_duration 999999', 'set_fixed_point_multiplier 1000', *loop(':l0', UI, UI + 140, f'troop_set_slot {S} :l0 -1')]

    def match(slot, *acts):
        return [f'troop_get_slot :l2 {S} {UI + slot}', '!eq :l2 -1', 'eq :l0 :l2', *acts]

    def row(x, y, w, slot):
        n, d = mesh['mesh_oso_row_s'], mesh['mesh_oso_row_s_down']
        return [f'create_image_button_overlay reg20 {n} {d}', f'position_set_x 1 {w * 1194 // 424}', 'position_set_y 1 720', 'overlay_set_size reg20 1', *place(x, y), *(keep(slot) if isinstance(slot, int) else [])]

    def popup(q, ok_slot, cancel_slot):
        x, y, w, h = O.POPUP
        bw, bh = O.POPUP_BTN
        return [f'create_mesh_overlay reg20 {mesh["mesh_oso_popup"]}', f'position_set_x 1 {w * 1000 // 693}', f'position_set_y 1 {h * 1000 // 436}', 'overlay_set_size reg20 1', *place(x, y),
                *text(q, 500, O.POPUP_TEXT_Y, 900, O.TF_CENTER),
                *O.image_button(mesh, place, 500 - bw // 2, O.POPUP_OK_Y, bw, bh), *keep(ok_slot), *text('ok', 500, O.POPUP_OK_Y + bh // 2 - 13, 900, O.TF_CENTER),
                *O.image_button(mesh, place, 500 - bw // 2, O.POPUP_CANCEL_Y, bw, bh), *keep(cancel_slot), *text('cancel', 500, O.POPUP_CANCEL_Y + bh // 2 - 13, 900, O.TF_CENTER)]

    def pager(pg, total, n, cx):
        """목록이 한 쪽(n줄)을 넘으면 쪽 번호와 이전(42)·다음(43) 버튼. pg = 쪽(0부터), total = 전체 수."""
        return iff(f'gt {total} {n}', f'store_add reg1 {pg} 1', f'store_add reg2 {total} {n - 1}', f'val_div reg2 {n}', *text('l_page', 372, 146, 800),
                   *iff(f'gt {pg} 0', *btn('b_prev', cx, 100, 42, 60)), *iff('gt reg2 reg1', *btn('b_next', cx + (64 if n == PG else 66), 100, 43, 60)))

    def turn(slot, scr):
        """이전·다음 버튼의 이벤트."""
        clear = f"troop_set_slot {S} {DD.SEL if scr == MAIN else LSEL} -1"
        return [match(42, f'troop_get_slot :l3 {S} {slot}', 'val_sub :l3 1', 'val_max :l3 0', f'troop_set_slot {S} {slot} :l3', clear, f'start_presentation {scr}'),
                match(43, f'troop_get_slot :l3 {S} {slot}', 'val_add :l3 1', f'troop_set_slot {S} {slot} :l3', clear, f'start_presentation {scr}')]
    return dict(place=place, text=text, keep=keep, btn=btn, ic=ic, frame=frame, head=head, match=match, row=row, popup=popup, pager=pager, turn=turn)


def first(pg, total, n, slot, base):
    """base = 이 쪽의 첫 순번. 목록이 줄어 쪽이 범위를 넘으면 그 자리에서 첫 쪽으로."""
    return [f'troop_get_slot {pg} {S} {slot}', f'store_mul {base} {pg} {n}', *iff(f'ge {base} {total}', f'assign {pg} 0', f'assign {base} 0', f'troop_set_slot {S} {slot} 0')]


def st_text(var, x, y, sz=800):
    """상태 번호(0~5)의 글자."""
    return lambda K: tri(*[[f'eq {var} {i}', *K['text'](f'st{i}', x, y, sz, c=(AMBER if i == 5 else O.GREEN if i else None))] for i in range(6)])


def view(r):
    """r = 플레이어 쪽 세력: 속한 나라(활동 중)면 그 나라, 아니면 플레이어 세력."""
    return [f'assign {r} fac_player_faction', *iff('gt players_kingdom 0', 'faction_slot_eq players_kingdom 21 0', f'assign {r} players_kingdom')]


def realms(var, tmp, *body):
    return loop(var, PSF, 'fac_dragon_knights', *realm(var, tmp), f'eq {tmp} 1', f'faction_slot_eq {var} 21 0', *body)


def main_screen(mesh):
    K = kit(mesh)
    text, btn, ic, keep, place = K['text'], K['btn'], K['ic'], K['keep'], K['place']
    ld = [*K['head'](), 'call_script dpl_ruler', 'assign :l60 reg0', f'troop_get_slot :l61 {S} {DD.SEL}', *view(':l62'), f'troop_get_slot :l63 {S} {DD.POP}',
          *K['frame']('crown'), *text('m_title', 500, 690, 1000, O.TF_CENTER | O.TF_OUTLINE)]
    # 본문. 확인 창이 떠 있으면 만들지 않는다. :l65 나라 수, :l64 쪽, :l66 이 쪽의 첫 순번
    body = ['assign :l65 0', *realms(':l66', ':l67', 'val_add :l65 1'), *first(':l64', ':l65', PG, DD.PAGE, ':l66'),
            *O.card(mesh, place, 50, 90, 450, 580), *O.card(mesh, place, 510, 90, 440, 580), *O.list_well(mesh, place, None, 604, PG, 26, x=58, w=434, dy=-5, row_h=24)]
    # 줄 메시 양 끝의 둥근 장식(폭 약 30) 안쪽에 글자를 둔다(DFES 현황 목록과 같은 들여쓰기 34)
    cols = (('h_name', CX[0]), ('h_st', CX[1]), ('h_day', CX[2]), ('h_rel', CX[3]), ('h_terr', CX[4]))
    body += [x for q, cx in cols for x in text(q, cx, 640, 800, c=O.MUTED)] + O.rule(mesh, place, 58, 632, 434)
    # 나라 목록
    draw = iff('store_sub :l67 :l0 :l66', f'is_between :l67 0 {PG}', 'store_mul :l3 :l67 26', 'store_sub :l4 604 :l3', 'store_sub :l5 :l4 5', *K['row'](58, ':l5', 434, ':l67'),
                                   f'store_add :l6 :l67 {UI + ROWUI}', f'troop_set_slot {S} :l6 reg20', f'store_add :l6 :l67 {ROWF}', f'troop_set_slot {S} :l6 :l1',
                                   'str_store_faction_name 1 :l1', *text('v_s1', CX[0], ':l4', 800), *iff('eq :l1 :l61', 'assign :l68 1', *O.color(O.RED)),
                                   *tri(['eq :l1 :l62', *text('st_me', CX[1], ':l4', 800, c=O.MUTED)],
                                        ['call_script dpl_status :l62 :l1', 'assign :l7 reg0', 'assign :l8 reg1', *st_text(':l7', CX[1], ':l4')(K),
                                         *tri(['gt :l8 0', 'assign reg1 :l8', *text('v_day', CX[2], ':l4', 800)], [*text('v_dash', CX[2], ':l4', 800)])]),
                                   'store_relation reg1 fac_player_faction :l1', *text('v_num', CX[3], ':l4', 800),
                                   'assign :l9 0', *loop(':l10', 'p_town_1', 'p_village_1', 'store_faction_of_party :l11 :l10', 'eq :l11 :l1', 'val_add :l9 1'),
                                   'assign reg1 :l9', *text('v_num', CX[4], ':l4', 800))
    body += ['assign :l68 0', 'assign :l0 0', *realms(':l1', ':l2', *draw, 'val_add :l0 1'), *K['pager'](':l64', ':l65', PG, 398)]
    body += iff('eq :l68 0', 'assign :l61 -1', f'troop_set_slot {S} {DD.SEL} -1')
    # 오른쪽: 고른 나라
    right = [f'troop_set_slot {S} {SHOWN} :l61', 'str_store_faction_name 1 :l61', *text('d_name', 530, 640, 1000), *ic('crown', 900, 638),
             'faction_get_slot :l20 :l61 11', f'troop_set_slot {S} {KING} :l20', *tri(['gt :l20 0', 'str_store_troop_name 1 :l20', *text('d_king', 530, 606)],
                                           ['eq :l61 fac_player_supporters_faction', 'eq :l60 1', 'str_store_troop_name 1 trp_player', *text('d_king', 530, 606)], [*text('d_king0', 530, 606)]),
             'assign :l21 0', *loop(':l22', 'p_town_1', 'p_village_1', 'store_faction_of_party :l23 :l22', 'eq :l23 :l61', 'val_add :l21 1'),
             'assign :l24 0', *loop(':l22', 1, DD.P1, 'troop_slot_eq :l22 2 2', 'store_faction_of_troop :l23 :l22', 'eq :l23 :l61', 'val_add :l24 1'),
             'assign reg1 :l21', 'assign reg2 :l24', *text('d_size', 530, 580),
             'store_relation reg1 fac_player_faction :l61', *text('d_rel', 530, 554),
             *iff('!eq :l61 :l62', 'call_script dpl_status :l62 :l61', 'assign :l25 reg0', 'assign :l26 reg1',
                  *tri(*[[f'eq :l25 {i}', f'str_store_string 2 qstr_dpl_st{i}'] for i in range(6)]),
                  *tri(['gt :l26 0', 'assign reg1 :l26', *text('d_st_d', 530, 528)], [*text('d_st', 530, 528)])),
             *O.rule(mesh, place, 520, 508, 420), *text('d_tr_hd', 530, 484, 850, c=O.MUTED), *ic('scales', 900, 482),
             'assign :l27 0', *realms(':l28', ':l29', '!eq :l28 :l61', 'call_script dpl_status :l61 :l28', 'is_between reg0 1 5', 'assign :l30 reg0', 'assign :l31 reg1',
                                      *iff('!ge :l27 5', 'store_mul :l32 :l27 24', 'store_sub :l33 458 :l32', 'str_store_faction_name 1 :l28',
                                           *tri(*[[f'eq :l30 {i}', f'str_store_string 2 qstr_dpl_st{i}'] for i in range(1, 5)]), 'assign reg1 :l31', *text('d_tr', 540, ':l33', 800)),
                                      'val_add :l27 1'),
             *tri(['eq :l27 0', *text('d_tr0', 540, 458, 800, c=O.MUTED)], ['gt :l27 5', 'store_sub reg1 :l27 5', *text('d_tr_more', 540, 338, 800, c=O.MUTED)]),
             *O.rule(mesh, place, 520, 326, 420)]
    # 행동: 국왕일 때 조약·강화·선전포고
    acts = [*text('d_act', 530, 302, 850, c=O.MUTED), 'call_script dpl_status fac_player_supporters_faction :l61', 'assign :l35 reg0',
            *tri([f'troop_slot_ge {S} {DD.ENV_FAC} 1', f'troop_get_slot :l34 {S} {DD.ENV_FAC}', 'str_store_faction_name 1 :l34', *text('d_envoy', 530, 270, 850, c=O.MUTED)],
                 ['eq :l35 5', *btn('b_peace', 620, 254, 20, 180)],
                 [x for i, cx in zip(range(1, 5), (568, 672, 776, 880)) for x in iff(f'gt {i} :l35', *btn(f'b_k{i}', cx, 254, 10 + i, 96))]),
            *iff('!eq :l35 5', *btn('b_war', 830, 206, 21, 180))]      # 사절이 나가 있어도 선전포고는 할 수 있다
    right += [*tri(['eq :l60 1', '!eq :l61 fac_player_supporters_faction', *acts], ['eq :l60 0', *text('d_noking', 530, 290, 800, c=O.MUTED)])]
    right += [*iff('gt :l20 0', '!eq :l20 trp_player', *text('d_gift', 530, 152, 850), *btn('b_g1', 740, 140, 22, 130), *btn('b_g5', 880, 140, 23, 130))]
    body += [*tri(['gt :l61 0', 'faction_slot_eq :l61 21 0', *right], [*text('pick', 730, 380, 900, O.TF_CENTER, O.MUTED)])]
    body += [*iff('eq :l60 1', *btn('b_lords', 150, 22, 30, 180, 42)), *btn('b_rules', 360, 22, 31, 170, 42),
             *text('esc', 560, 34, 800, O.TF_CENTER, O.MUTED), *btn('done', 840, 22, 32, 160, 42)]
    ld += tri(['eq :l63 1', f'overlay_set_alpha {O.FOOT_L} 0', f'troop_set_slot {S} {SHOWN} :l61', 'str_store_faction_name 1 :l61', *K['popup']('pop_war', 40, 41)], body)
    rn = iff('key_clicked 1', *tri([f'troop_slot_eq {S} {DD.POP} 1', f'troop_set_slot {S} {DD.POP} 0', f'start_presentation {MAIN}'], ['presentation_set_duration 0']))
    m = K['match']
    selected = ['gt :l61 0', f'troop_slot_eq {S} {SHOWN} :l61', 'faction_slot_eq :l61 21 0']
    ev = ['store_trigger_param_1 :l0', f'troop_get_slot :l61 {S} {DD.SEL}', f'troop_get_slot :l63 {S} {DD.POP}',
          # 확인 창이 떠 있으면 확인·취소만 받는다. 확정은 그 순간에도 국왕이고 아직 전쟁 중이 아닐 때만
          *tri(['eq :l63 1', *tri(m(40, f'troop_set_slot {S} {DD.POP} 0', 'call_script dpl_ruler',
                                    *iff('eq reg0 1', *selected, 'store_relation :l3 fac_player_supporters_faction :l61', 'ge :l3 0', 'call_script diplomacy_start_war_between_kingdoms fac_player_supporters_faction :l61 1'),
                                    f'start_presentation {MAIN}'),
                                  m(41, f'troop_set_slot {S} {DD.POP} 0', f'start_presentation {MAIN}'))],
               *[m(10 + i, f'call_script dpl_send :l61 {i} 0 -1 -1', f'start_presentation {MAIN}') for i in range(1, 5)],
               m(20, f'troop_set_slot {S} {DD.TERMS_FAC} :l61', f'troop_set_slot {S} {DD.TERMS_GOLD} 0', f'troop_set_slot {S} {DD.TERMS_WANT} -1', f'troop_set_slot {S} {DD.TERMS_GIVE} -1',
                 f'troop_set_slot {S} {DD.TERMS_FROM} 0', f'start_presentation {TERMS}'),
               m(21, f'troop_set_slot {S} {DD.POP} 1', f'start_presentation {MAIN}'),
               *[m(slot, *iff(*selected, 'faction_get_slot :l3 :l61 11', 'gt :l3 0', '!eq :l3 trp_player',
                               f'troop_slot_eq {S} {KING} :l3', f'call_script dpl_gift :l3 {gold}'),
                   f'start_presentation {MAIN}') for slot, gold in ((22, 1000), (23, 5000))],
               m(30, f'troop_set_slot {S} {LSEL} -1', f'troop_set_slot {S} {DD.LPAGE} 0', f'start_presentation {LORDS}'),
               m(31, f'troop_set_slot {S} {FROM} 0', f'troop_set_slot {S} {DD.RPOP} 0', f'start_presentation {RULES}'),
               m(32, 'presentation_set_duration 0'),
               *K['turn'](DD.PAGE, MAIN),
               ['assign :l4 -1', *loop(':l3', 0, PG, f'store_add :l2 :l3 {UI + ROWUI}', f'troop_get_slot :l2 {S} :l2', *iff('!eq :l2 -1', 'eq :l0 :l2', 'assign :l4 :l3')),
                *iff('ge :l4 0', f'val_add :l4 {ROWF}', f'troop_get_slot :l5 {S} :l4', f'troop_set_slot {S} {DD.SEL} :l5', f'start_presentation {MAIN}')])]
    return ld, rn, ev


def cycle(slot, fac_):
    """거점 칸 slot을 세력 fac_의 다음 도시·성으로(없음 -1 → 첫째 → … → 없음)."""
    return [f'troop_get_slot :l5 {S} {slot}', 'assign :l6 -1',
            *loop(':l7', 'p_town_1', 'p_village_1', 'eq :l6 -1', 'gt :l7 :l5', 'store_faction_of_party :l8 :l7', f'eq :l8 {fac_}', 'assign :l6 :l7'), f'troop_set_slot {S} {slot} :l6']


def cycle_prev(slot, fac_):
    """cycle의 거꾸로(없음 -1 → 마지막 → … → 첫째 → 없음). 오름차순으로 훑어 지금 값보다 작은 마지막 것이 남는다."""
    return [f'troop_get_slot :l5 {S} {slot}', 'assign :l6 -1',
            *loop(':l7', 'p_town_1', 'p_village_1', 'or:eq :l5 -1', 'gt :l5 :l7', 'store_faction_of_party :l8 :l7', f'eq :l8 {fac_}', 'assign :l6 :l7'), f'troop_set_slot {S} {slot} :l6']


def terms_screen(mesh):
    K = kit(mesh)
    text, btn, place = K['text'], K['btn'], K['place']
    ld = [*K['head'](), f'troop_get_slot :l1 {S} {DD.TERMS_FAC}', f'troop_get_slot :l2 {S} {DD.TERMS_GOLD}', f'troop_get_slot :l3 {S} {DD.TERMS_WANT}',
          f'troop_get_slot :l4 {S} {DD.TERMS_GIVE}', f'troop_get_slot :l5 {S} {DD.TERMS_FROM}',
          *K['frame']('peace'), 'str_store_faction_name 1 :l1', *text('t_title', 500, 690, 1000, O.TF_CENTER | O.TF_OUTLINE),
          *O.card(mesh, place, 120, 470, 760, 170), *O.card(mesh, place, 120, 280, 760, 170), *O.card(mesh, place, 120, 120, 760, 150),
          *text('t_gold', 150, 604, 950), *K['ic']('scales', 820, 602),
          *tri(['gt :l2 0', 'assign reg1 :l2', *text('t_gp', 150, 564, 900, c=O.RED)], ['!ge :l2 0', 'store_sub reg1 0 :l2', *text('t_gm', 150, 564, 900, c=O.GREEN)], [*text('t_g0', 150, 564, 900, c=O.MUTED)]),
          *[x for q, cx, sl in (('b_m5', 220, 1), ('b_m1', 340, 2), ('b_p1', 660, 3), ('b_p5', 780, 4)) for x in btn(q, cx, 494, sl, 100)],
          *text('t_want', 150, 414, 950), *K['ic']('castle', 820, 412),
          *tri(['ge :l3 0', 'str_store_party_name 2 :l3', *text('l_ord', 150, 374, 900, c=O.RED)], [*text('t_none', 150, 374, 900, c=O.MUTED)]),
          *btn('b_prev', 600, 304, 5, 100), *btn('b_next', 720, 304, 6, 100),
          *text('t_give', 150, 234, 950), *K['ic']('castle', 820, 232),
          *tri(['ge :l4 0', 'str_store_party_name 2 :l4', *text('l_ord', 150, 194, 900, c=O.RED)], [*text('t_none', 150, 194, 900, c=O.MUTED)]),
          *btn('b_prev', 600, 140, 7, 100), *btn('b_next', 720, 140, 8, 100),
          *tri(['eq :l5 1', *text('t_hint2', 500, 650, 800, O.TF_CENTER, O.MUTED)], [*text('t_hint', 500, 650, 800, O.TF_CENTER, O.MUTED)]),
          *tri(['eq :l5 1', *btn('b_offer', 640, 22, 9, 200, 42)], [*btn('b_send', 640, 22, 9, 200, 42)]),
          *text('t_esc', 380, 34, 800, O.TF_CENTER, O.MUTED), *btn('cancel', 860, 22, 10, 160, 42)]
    rn = iff('key_clicked 1', *tri([f'troop_slot_eq {S} {DD.TERMS_FROM} 1', 'presentation_set_duration 0'], [f'start_presentation {MAIN}']))
    m = K['match']
    gold = lambda d: [f'troop_get_slot :l3 {S} {DD.TERMS_GOLD}', f'val_add :l3 {d}', 'val_clamp :l3 -50000 50001', f'troop_set_slot {S} {DD.TERMS_GOLD} :l3', f'start_presentation {TERMS}']  # noqa: E731
    send = [f'troop_get_slot :l11 {S} {DD.TERMS_FAC}', f'troop_get_slot :l12 {S} {DD.TERMS_GOLD}', f'troop_get_slot :l13 {S} {DD.TERMS_WANT}', f'troop_get_slot :l14 {S} {DD.TERMS_GIVE}',
            f'troop_get_slot :l15 {S} {DD.TERMS_FROM}', 'store_troop_gold :l16 trp_player', 'str_store_faction_name_link 1 :l11',
            *tri(['gt :l12 :l16', f'display_message qstr_dpl_t_nogold {O.NOTE_BAD}'],
                 ['eq :l15 1', 'call_script dpl_accept :l11 5 :l12 :l13 :l14 1',
                  *tri(['eq reg1 1', 'call_script dpl_deal :l11 5 :l12 :l13 :l14', 'str_store_faction_name_link 1 :l11', f'display_log_message qstr_dpl_t_yes {O.NOTE_NEWS}', f'troop_set_slot {S} {DONE} 1'],
                       # 거절: dpl_accept가 s1을 덮었을 수 있어 다시 담는다. 이 제안에서는 조건을 다시 낼 수 없게 적어 둔다(dpl_patch의 mno_dpl_peace_terms)
                       ['str_store_faction_name_link 1 :l11', f'display_log_message qstr_dpl_t_no {O.NOTE_BAD}',
                        f'troop_set_slot {S} {DD.TRIED_FAC} :l11', 'store_current_day :l17', f'troop_set_slot {S} {DD.TRIED_DAY} :l17']), 'presentation_set_duration 0'],
                 ['call_script dpl_send :l11 5 :l12 :l13 :l14', f'start_presentation {MAIN}'])]
    ev = ['store_trigger_param_1 :l0', f'troop_get_slot :l1 {S} {DD.TERMS_FAC}',
          *tri(m(1, *gold(-5000)), m(2, *gold(-1000)), m(3, *gold(1000)), m(4, *gold(5000)),
               m(5, *cycle_prev(DD.TERMS_WANT, ':l1'), f'start_presentation {TERMS}'), m(6, *cycle(DD.TERMS_WANT, ':l1'), f'start_presentation {TERMS}'),
               m(7, *cycle_prev(DD.TERMS_GIVE, 'fac_player_supporters_faction'), f'start_presentation {TERMS}'), m(8, *cycle(DD.TERMS_GIVE, 'fac_player_supporters_faction'), f'start_presentation {TERMS}'),
               m(9, *send),
               m(10, *tri([f'troop_slot_eq {S} {DD.TERMS_FROM} 1', 'presentation_set_duration 0'], [f'start_presentation {MAIN}'])))]
    return ld, rn, ev


def lords_screen(mesh):
    K = kit(mesh)
    text, btn, place = K['text'], K['btn'], K['place']
    O_ = DD.ORDER_SLOT
    who = lambda v: [f'troop_slot_eq {v} 2 2', f'!eq {v} trp_player', f'store_faction_of_troop :l2 {v}', 'eq :l2 fac_player_supporters_faction',  # noqa: E731
                     f'troop_get_slot :l3 {v} 10', 'gt :l3 0', 'party_is_active :l3']      # 전령을 보낼 수 있는 영주와 그 부대(:l3)
    well = lambda x: O.list_well(mesh, place, None, 600, LPG // 2, 38, x=x, w=420, dy=-5, row_h=24)  # noqa: E731
    # :l63 영주 수, :l62 쪽, :l64 이 쪽의 첫 순번
    ld = [*K['head'](), f'troop_get_slot :l61 {S} {LSEL}', 'assign :l63 0', *loop(':l1', 1, DD.P1, *who(':l1'), 'val_add :l63 1'), *first(':l62', ':l63', LPG, DD.LPAGE, ':l64'),
          *K['frame']('knight'), *text('l_title', 500, 690, 1000, O.TF_CENTER | O.TF_OUTLINE),
          *O.card(mesh, place, 50, 90, 900, 580), *iff('ge :l63 1', *well(62), 'store_sub :l65 :l63 :l64', f'gt :l65 {LPG // 2}', *well(512)), *iff('gt :l63 0', *text('l_hint', 70, 640, 850, c=O.MUTED), *O.rule(mesh, place, 58, 630, 884)),
          'assign :l0 0',
          *loop(':l1', 1, DD.P1, *who(':l1'), *iff('store_sub :l65 :l0 :l64', f'is_between :l65 0 {LPG}',
                f'store_div :l4 :l65 {LPG // 2}', f'store_mod :l5 :l65 {LPG // 2}', 'store_mul :l6 :l4 450', 'val_add :l6 62', 'store_mul :l7 :l5 38', 'store_sub :l8 600 :l7', 'store_sub :l9 :l8 5',
                *K['row'](':l6', ':l9', 420, ':l65'), f'store_add :l10 :l65 {UI}', f'troop_set_slot {S} :l10 reg20', f'store_add :l10 :l65 {ROWF}', f'troop_set_slot {S} :l10 :l1',
                'str_store_troop_name 1 :l1', 'store_add :l11 :l6 34', *text('l_row', ':l11', ':l8', 800), *iff('eq :l1 :l61', f'troop_set_slot {S} {SHOWN} :l1', *O.color(O.RED)),
                f'party_get_slot :l12 :l3 {O_}', f'party_get_slot :l13 :l3 {O_ + 2}', 'store_current_hours :l14', *iff('ge :l14 :l13', 'assign :l12 0'),
                *tri(*[[f'eq :l12 {i}', f'str_store_string 2 qstr_dpl_o{i}'] for i in range(4)]), 'store_add :l11 :l6 260', *text('l_ord', ':l11', ':l8', 800, c=O.MUTED)),
                'val_add :l0 1'),
          *K['pager'](':l62', ':l63', LPG, 400),
          *iff('eq :l0 0', *text('l_none', 500, 380, 900, O.TF_CENTER, O.MUTED)),
          *iff(f'!troop_slot_eq {S} {SHOWN} :l61', f'troop_set_slot {S} {LSEL} -1', 'assign :l61 -1'),
          *iff('gt :l61 0', *[x for i, (cx, y) in enumerate(((660, 146), (850, 146), (660, 100), (850, 100))) for x in btn(f'o{i}', cx, y, 30 + i, 180)]),
          *btn('b_back', 160, 22, 40, 160, 42), *text('l_esc', 500, 34, 800, O.TF_CENTER, O.MUTED), *btn('done', 840, 22, 41, 160, 42)]
    rn = iff('key_clicked 1', f'start_presentation {MAIN}')
    m = K['match']
    ev = ['store_trigger_param_1 :l0', f'troop_get_slot :l61 {S} {LSEL}',
          *tri(*[m(30 + i, *iff('gt :l61 0', f'troop_slot_eq {S} {SHOWN} :l61', *who(':l61'), f'call_script dpl_order :l61 {i}'), f'start_presentation {LORDS}') for i in range(4)],
               m(40, f'start_presentation {MAIN}'), m(41, 'presentation_set_duration 0'), *K['turn'](DD.LPAGE, LORDS),
               ['assign :l4 -1', *loop(':l3', 0, LPG, f'store_add :l2 :l3 {UI}', f'troop_get_slot :l2 {S} :l2', *iff('!eq :l2 -1', 'eq :l0 :l2', 'assign :l4 :l3')),
                *iff('ge :l4 0', f'val_add :l4 {ROWF}', f'troop_get_slot :l5 {S} :l4', f'troop_set_slot {S} {LSEL} :l5', f'start_presentation {LORDS}')])]
    return ld, rn, ev


def rules_screen(mesh):
    K = kit(mesh)
    text, btn, place, keep = K['text'], K['btn'], K['place'], K['keep']
    lo, hi = DD.POOL_DAYS[1], DD.POOL_DAYS[2]
    back = [*tri([f'troop_slot_eq {S} {FROM} 1', 'start_presentation prsnt_dfes'], [f'start_presentation {MAIN}'])]
    body = O.card(mesh, place, 50, 90, 900, 580)      # 본문과 하단 버튼. 확인 창이 떠 있으면 만들지 않는다
    for i, (k, _, _) in enumerate(DD.OPTS):
        y = 620 - i * 56
        body += [f'create_check_box_overlay reg20 {mesh["mesh_checkbox_off"]} {mesh["mesh_checkbox_on"]}', *place(90, y + 1), *keep(i), f'overlay_set_val reg20 dpl_{k}', *text(f'r_{k}', 124, y, 900)]
    body += [*text('r_days', 124, 270, 900), *text('r_days_r', 124, 246, 800, c=O.MUTED), f'create_number_box_overlay reg20 {lo} {hi + 1}', *place(560, 262), *keep(10), 'overlay_set_val reg20 dpl_pool_days',
           *text('r_pool_note', 90, 218, 800, c=O.MUTED), *text('r_note', 90, 194, 800, c=O.MUTED),
           *btn('b_reset', 160, 22, 20, 160, 42), *O.color(O.RED), *text('r_esc', 500, 34, 800, O.TF_CENTER, O.MUTED), *btn('r_done', 840, 22, 21, 160, 42)]
    ld = [*K['head'](), f'troop_get_slot :l63 {S} {DD.RPOP}', *K['frame']('scales'), *text('r_title', 500, 690, 1000, O.TF_CENTER | O.TF_OUTLINE),
          *tri(['eq :l63 1', f'overlay_set_alpha {O.FOOT_L} 0', *K['popup']('pop_reset', 40, 41)], body)]
    shut = [f'troop_set_slot {S} {DD.RPOP} 0', f'start_presentation {RULES}']
    rn = iff('key_clicked 1', *tri([f'troop_slot_eq {S} {DD.RPOP} 1', *shut], back))
    m = K['match']
    ev = ['store_trigger_param_1 :l0', 'store_trigger_param_2 :l1', f'troop_get_slot :l63 {S} {DD.RPOP}',
          *tri(['eq :l63 1', *tri(m(40, *[f'assign dpl_{k} {d}' for k, d, _ in DD.OPTS], f'assign dpl_pool_days {DD.POOL_DAYS[0]}', *shut), m(41, *shut))],
               *[m(i, 'val_clamp :l1 0 2', f'assign dpl_{k} :l1') for i, (k, _, _) in enumerate(DD.OPTS)],
               m(10, f'val_clamp :l1 {lo} {hi + 1}', 'assign dpl_pool_days :l1'),
               m(20, f'troop_set_slot {S} {DD.RPOP} 1', f'start_presentation {RULES}'),
               m(21, *back))]
    return ld, rn, ev


def presentations(mesh):
    return [main_screen(mesh), terms_screen(mesh), lords_screen(mesh), rules_screen(mesh)]
