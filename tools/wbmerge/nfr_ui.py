"""NFR 화면 4종: 현황(prsnt_nfr), 모집(prsnt_nfr_recruit), 설정(prsnt_nfr_settings), 시험·치트(prsnt_nfr_cheat). OSO 화면 도구(장식·아이콘)를 쓴다.

공통 틀(docs/final/10_design/RULES.md): 왼쪽 위 아이콘, 제목, 하단 바, 실행 버튼 맨 아래 줄(y 22), 왼쪽 아래 알림 구역(x 20~360, y 85~190) 비움."""
import oso_patch as O
import nfr_data as NF
from nfr_logic import cfg, fget, fput, fac_of, rank_name, S, quote_ops
from dfes_dsl import tri, iff, loop

STATUS, RECRUIT, SETTINGS, CHEAT = 'prsnt_nfr', 'prsnt_nfr_recruit', 'prsnt_nfr_settings', 'prsnt_nfr_cheat'
SCREENS = [STATUS, RECRUIT, SETTINGS, CHEAT]
UI = NF.UI
TAB, FRESH, VIS = NF.TAB, NF.FRESH, NF.VIS
VROWS = NF.VROWS                   # 모집 화면에 한 번에 보이는 줄(두 열 x 7)
CLASS_NAMES = ['보병', '궁병', '기병', '기타']     # troop_get_class 0·1·2, 그 밖(3~8 사용자 분류)
ACTS = ['c_move', 'c_found', 'c_rel_up', 'c_rel_dn', 'c_rel80', 'c_p10', 'c_p50', 'c_p0', 'c_week', 'c_free']
NEED = [1, 3, 5, 7]                # 등급 t가 열리는 지위

TEXTS = [
    ('camp', '중립 국가 지위와 모집'),
    ('st_title', '중립 국가 지위와 모집'), ('h_name', '나라'), ('h_st', '상태'), ('h_rank', '지위'), ('h_pts', '점수'), ('h_rel', '관계'),
    ('h_left', '이번 주 남은 수 (일반/상위/최상위/특수)'), ('v_s1', '{s1}'), ('v_s2', '{s2}'), ('v_num', '{reg1}'), ('v_dash', '-'),
    ('nat', '국가'), ('neu', '중립'), ('inf', '무제한'), ('num', '{reg1}'), ('v_left', '{s10} / {s11} / {s12} / {s13}'),
    ('b_rec', '모집'), ('b_set', '설정'), ('b_cheat', '치트'), ('done', '닫기'), ('esc', 'Esc: 닫기'),
    ('st_note', '그 나라가 국가이고, 봉신이거나 관계가 {reg1} 이상이면 지위 점수가 쌓입니다.^그 나라 영주 대화나 도시나 성 메뉴에서 모집합니다.'),
    ('st_free', '치트: 어디서나 조건 없이 무료로 모집합니다. 줄의 모집 버튼을 누르십시오.'),
    # 모집
    ('rc_title', '{s1} 병영'), ('rc_h1', '지위 {s2} (점수 {reg1}), 관계 {reg2}, {reg3}일 뒤 한도 초기화'), ('rc_free', '치트: 조건과 한도 없이 무료로 모집합니다.'),
    ('rc_h2', '이번 주 남은 수: 일반 {s10}, 상위 {s11}, 최상위 {s12}, 특수 {s13}'), ('rc_h3', '부대 남은 자리 {reg1}명, 가진 돈 {reg2} 디나르'),
    *[(f't{t}', nm) for t, nm in enumerate(NF.TIER_NAMES)], ('rc_lv', 'Lv {reg1}'), *[(f'cls{i}', nm) for i, nm in enumerate(CLASS_NAMES)],
    ('rc_locked', '지위 {s3} 이상에서 열립니다.'), ('rc_full', '이번 주 이 등급의 한도를 다 썼습니다.'),
    ('rc_c1', '이 기능이 꺼져 있습니다. (설정)'), ('rc_c2', '이 나라는 지금 국가가 아닙니다.'), ('rc_c3', '이 나라의 봉신이거나 관계가 {reg1} 이상이어야 모집할 수 있습니다.'),
    ('b_buy', '모집 ({reg1} 디나르)'),
    # 설정
    ('set_title', '중립 국가 지위와 모집 설정'), ('set_on', '켜기 (국가 영웅과 가신 보충, 지위 점수, 모집)'), ('set_cheat', '치트 사용 (현황 화면에 치트 버튼)'), *[(f'opt_{k}', lb) for k, _, _, _, lb in NF.OPTS],
    ('opt_rng', '기본 {reg1}, {reg2}~{reg3}'), ('b_reset', '기본값'), ('set_note', '영웅 보충의 특수 비율은 100에서 상위와 최상위 비율을 뺀 나머지입니다. 상위와 최상위의 합은 100을 넘지 못합니다.'),
    # 치트
    ('ch_title', '시험과 치트'), ('ch_head', '{s1}: {s2}, {s4}, 지위 점수 {reg1}, 관계 {reg2}'),
    ('c_move', '영웅 부대 부르기'), ('c_found', '즉시 건국 (가까운 거점)'), ('c_rel_up', '관계 +10'), ('c_rel_dn', '관계 -10'), ('c_rel80', '관계 80으로'),
    ('c_p10', '지위 점수 +10'), ('c_p50', '지위 점수 +50'), ('c_p0', '지위 점수 0으로'), ('c_week', '이번 주 한도 초기화'), ('c_free', '조건 없이 모집: {s3}'),
    ('on', '켬'), ('off', '끔'), ('c_rank', '지위 바로 정하기'), *[(f'c_r{r}', f'지위 {r}') for r in range(1, 8)],
    ('ch_note', '설정에서 치트를 켰을 때만 보입니다. 바꾼 값은 세이브에 남습니다.'),
    ('c_moved', '{s1}을(를) 당신 곁으로 옮겼습니다.'), ('c_nohero', '이 나라의 영웅 부대를 부를 수 없습니다. (영웅이 포로이거나 부대 없이 머묾)'), ('c_spawned', '{s1}을(를) 당신 곁에 냈습니다.'), ('c_already', '이미 국가입니다.'),
    ('c_founded', '{s1}을(를) 차지해 나라를 세웠습니다.'), ('c_fail', '건국하지 못했습니다. (DFES가 꺼져 있거나 세력이 남아 있지 않음)'),
]
# 나중에 더한 문구(nfr_logic.TEXTS2 다음에 붙는다). 새 문구는 끝에만
TEXTS2 = [
    ('c_f_nohero', '이 나라의 영웅 부대가 지도에 없습니다. 먼저 영웅 부대 부르기를 누르십시오.'), ('c_f_nocenter', '차지할 수 있는 도시나 성이 없습니다.'),
    ('ok', '완료'), ('esc_ok', 'Esc: 완료'), ('back', '뒤로'), ('esc_back', 'Esc: 뒤로'),
    ('pop_reset', '설정을 모두 기본값으로 되돌리고 치트 사용을 끕니다.'), ('pop_ok', '확인'), ('pop_cancel', '취소'),
    ('hd_name', '병종'), ('hd_lv', '레벨'), ('hd_cls', '병과'), ('hd_cost', '값(디나르)'), ('hd_n', '수'),
    ('rc_sum', '모든 탭에 넣은 수량의 합계입니다.'),
    ('rc_quote', '모든 탭  요청 {reg1}명  가능 {reg2}명  제외 {reg3}명'),
    ('rc_confirm', '{reg1}명 중 {reg2}명을 {reg3}디나르에 모집할까요?'),
    ('rc_room', '부대에 빈자리가 없습니다.'),
    ('rc_changed', '모집 조건이 바뀌었습니다. 수량과 비용을 다시 확인하십시오.'),
    ('st_on', '사용 중'), ('st_off', '사용 정지'), ('st_dfes', '중립 세력 국가화가 꺼져 있어 새 나라가 생기지 않습니다.^모드 기능의 중립 세력 국가화에서 규칙 설정을 열어 켭니다.'),
]


def kit(mesh):
    def place(x, y, ov='reg20'):
        return [f'position_set_x 1 {x}', f'position_set_y 1 {y}', f'overlay_set_position {ov} 1']

    def text(q, x, y, sz=850, flags=O.TF_LEFT, c=None):
        return [f'create_text_overlay reg20 qstr_nfr_{q} {flags}', *place(x, y), *O.size(sz), *(O.color(c) if c is not None else [])]

    def keep(slot):
        if isinstance(slot, int):
            return [f'troop_set_slot {S} {UI + slot} reg20']
        return [f'store_add :l89 {slot} {UI}', f'troop_set_slot {S} :l89 reg20']

    def btn(q, cx, by, slot, w, h=36):
        return [f'create_game_button_overlay reg20 qstr_nfr_{q}', f'position_set_x 1 {w}', f'position_set_y 1 {h}', 'overlay_set_size reg20 1', *place(cx, by), *keep(slot)]

    def frame(ic, foot):
        if 'mesh_ic_barracks' in mesh:
            return O.frame(mesh, place, ic, foot)
        return [*O.rule(mesh, place, 50, 678, 900), *O.plate(mesh, place, *O.FOOT, O.INK_BAR), *([f'assign {O.FOOT_L} reg20'] if foot else [])]

    def head(title, ic, foot=False):
        """foot=True면 하단 바 띠의 번호를 O.FOOT_L에 남긴다(확인 창이 뜨면 숨긴다)."""
        return ['presentation_set_duration 999999', 'set_fixed_point_multiplier 1000', *loop(':l0', UI, UI + 100, f'troop_set_slot {S} :l0 -1'),
                *frame(ic, foot), *text(title, 500, 690, 1000, O.TF_CENTER | O.TF_OUTLINE)]

    def match(slot, *acts):
        return [f'troop_get_slot :l2 {S} {UI + slot}', '!eq :l2 -1', 'eq :l0 :l2', *acts]

    def foot(close_slot, q='done', e='esc'):
        """하단 복귀 버튼 q와 Esc 글 e: 화면이 닫히면 닫기, 설정은 완료, 앞 화면으로 돌아가면 뒤로."""
        return [*text(e, 500, 34, 800, O.TF_CENTER, O.MUTED), *btn(q, 840, 22, close_slot, 160, 42)]

    def popup(q, ok_slot, cancel_slot):
        """확인 창(외교 규칙 화면과 같은 배치): 양피지 판, 물음 글 q, 확인·취소 긴 버튼."""
        x, y, w, h = O.POPUP
        bw, bh = O.POPUP_BTN
        return [f'create_mesh_overlay reg20 {mesh["mesh_oso_popup"]}', f'position_set_x 1 {w * 1000 // 693}', f'position_set_y 1 {h * 1000 // 436}', 'overlay_set_size reg20 1', *place(x, y),
                *text(q, 500, O.POPUP_TEXT_Y, 900, O.TF_CENTER),
                *O.image_button(mesh, place, 500 - bw // 2, O.POPUP_OK_Y, bw, bh), *keep(ok_slot), *text('pop_ok', 500, O.POPUP_OK_Y + bh // 2 - 13, 900, O.TF_CENTER),
                *O.image_button(mesh, place, 500 - bw // 2, O.POPUP_CANCEL_Y, bw, bh), *keep(cancel_slot), *text('pop_cancel', 500, O.POPUP_CANCEL_Y + bh // 2 - 13, 900, O.TF_CENTER)]
    return dict(place=place, text=text, keep=keep, btn=btn, head=head, match=match, foot=foot, popup=popup)


def lefts(k):
    """s10~s13 = 세력 k의 등급별 이번 주 남은 수(무제한은 글자)."""
    return [x for t in range(4) for x in (f'call_script nfr_left {k} {t}', *tri(['eq reg0 -1', f'str_store_string {10 + t} qstr_nfr_inf'],
                                                                               ['assign reg1 reg0', f'str_store_string {10 + t} qstr_nfr_num']))]


def status(mesh):
    K = kit(mesh)
    text, btn, keep = K['text'], K['btn'], K['keep']
    cols = (('h_name', 70), ('h_st', 250), ('h_rank', 330), ('h_pts', 440), ('h_rel', 510), ('h_left', 580))
    ld = [*K['head']('st_title', 'recruit'), *tri(['eq nfr_off 0', *text('st_on', 842, 688, 900, c=O.GREEN)], [*text('st_off', 842, 688, 900, c=O.MUTED)]),
          *O.card(mesh, K['place'], 50, 200, 900, 466),
          *[x for q, cx in cols for x in text(q, cx, 640, 800, c=O.MUTED)], *O.rule(mesh, K['place'], 58, 632, 884),
          *loop(':l0', 0, NF.N, 'store_mul :l4 :l0 33', 'store_sub :l4 604 :l4', *fac_of(':l1', ':l0'), 'str_store_faction_name 1 :l1', *text('v_s1', 70, ':l4', 800),
                'call_script nfr_can :l0', 'assign :l2 reg0', 'assign :l3 reg1', 'assign :l5 reg2',
                # 상태 글자는 nfr_can(꺼져 있으면 국가인지 보기 전에 1)이 아니라 DFES 국가 여부로
                'call_script dfes_of_fac :l1', *tri(['eq reg0 :l0', *text('nat', 250, ':l4', 800, c=O.GREEN)], [*text('neu', 250, ':l4', 800, c=O.MUTED)]),
                *tri(['gt :l5 0', *rank_name(':l5', 2), *text('v_s2', 330, ':l4', 800)], [*text('rk0', 330, ':l4', 800, c=O.MUTED)]),
                *fget(':l6', ':l0', NF.PTS), 'assign reg1 :l6', *text('v_num', 440, ':l4', 800), 'assign reg1 :l3', *text('v_num', 510, ':l4', 800),
                *tri(['or:eq :l2 0', 'eq nfr_free 1', *lefts(':l0'), *text('v_left', 580, ':l4', 800)], [*text('v_dash', 580, ':l4', 800, c=O.MUTED)]),
                *iff('eq nfr_free 1', 'store_sub :l7 :l4 6', 'create_game_button_overlay reg20 qstr_nfr_b_rec', 'position_set_x 1 90', 'position_set_y 1 28', 'overlay_set_size reg20 1',
                     *K['place'](895, ':l7'), *keep(':l0'))),
          *tri(['eq nfr_free 1', *text('st_free', O.NOTE_X, 160, 800, c=O.MUTED)], ['eq dfes_on 0', *text('st_dfes', O.NOTE_X, 150, 800, c=O.MUTED)],
                [*cfg('rel', 'reg1'), *text('st_note', O.NOTE_X, 150, 800, c=O.MUTED)]),
          *btn('b_set', 140, 22, 20, 150, 42), *iff('eq nfr_cheat 1', *btn('b_cheat', 310, 22, 21, 150, 42)), *K['foot'](22)]
    rn = iff('key_clicked 1', 'presentation_set_duration 0')
    m = K['match']
    ev = ['store_trigger_param_1 :l0',
          *tri(m(20, f'troop_set_slot {S} {NF.RPOP} 0', f'start_presentation {SETTINGS}'), m(21, f'start_presentation {CHEAT}'), m(22, 'presentation_set_duration 0'),
               ['assign :l4 -1', *loop(':l3', 0, NF.N, f'store_add :l2 :l3 {UI}', f'troop_get_slot :l2 {S} :l2', *iff('!eq :l2 -1', 'eq :l0 :l2', 'assign :l4 :l3')),
                *iff('ge :l4 0', *open_recruit(':l4', 0))])]
    return ld, rn, ev


def open_recruit(k, frm):
    """모집 화면을 새로 연다(수량 비움, 첫 탭)."""
    return [f'troop_set_slot {S} {NF.SEL} {k}', f'troop_set_slot {S} {NF.FROM} {frm}', f'troop_set_slot {S} {FRESH} 1', f'start_presentation {RECRUIT}']


def rows_of():
    """고른 세력(:l61)의 줄: ROWT 병종, ROWG 등급, NROW 줄 수."""
    out = []
    for k, key in enumerate(NF.KEYS):
        body, i = [], 0
        for t, tier in enumerate(NF.TIERS[key]):
            for tr in tier:
                body += [f'troop_set_slot {S} {NF.ROWT + i} {tr}', f'troop_set_slot {S} {NF.ROWG + i} {t}']
                i += 1
        out += iff(f'eq :l61 {k}', *body, f'troop_set_slot {S} {NF.NROW} {i}')
    return out


def read_quantities():
    """현재 탭의 숫자만 읽는다. 다른 탭과 잠긴 행은 보존한다."""
    return ['assign :l58 0',
            *loop(':l51', 0, VROWS, f'store_add :l52 :l51 {UI + 10}', f'troop_get_slot :l52 {S} :l52',
                  'ge :l52 0', 'overlay_get_val :l53 :l52', 'val_clamp :l53 0 100',
                  f'store_add :l54 :l51 {VIS}', f'troop_get_slot :l54 {S} :l54', f'val_add :l54 {NF.ROWN}',
                  f'!troop_slot_eq {S} :l54 :l53', f'troop_set_slot {S} :l54 :l53', 'assign :l58 1')]


def draw_quote(kit):
    """최초 화면과 입력 변경에 같은 판정 적용. 요소를 재사용해 입력 초점을 유지한다."""
    text, btn, keep = kit['text'], kit['btn'], kit['keep']

    def show(slot, q, create, colour=None):
        return [f'troop_get_slot reg20 {S} {UI + slot}',
                *tri(['eq reg20 -1', *create, *keep(slot)],
                     [f'overlay_set_text reg20 qstr_nfr_{q}', 'overlay_set_display reg20 1']),
                *(O.color(colour) if colour is not None else [])]

    def hide(slot):
        return [f'troop_get_slot :l55 {S} {UI + slot}', *iff('ge :l55 0', 'overlay_set_display :l55 0')]

    def summary(q):
        return show(42, q, text(q, 610, 78, 800, O.TF_CENTER, O.MUTED))

    def message(q, c=O.RED):
        return show(43, q, text(q, 610, 34, 800, O.TF_CENTER), c)

    # UI+30은 실제로 누를 수 있는 버튼만 담는다. UI+44는 숨긴 버튼도 기억한다.
    return ['set_fixed_point_multiplier 1000', 'assign :l0 :l61', *quote_ops(),
            f'troop_set_slot {S} {UI + 40} :l4', f'troop_set_slot {S} {UI + 41} :l5',
            *tri(['gt :l18 0', 'assign reg1 :l18', 'assign reg2 :l5', 'store_sub reg3 :l18 :l5', *summary('rc_quote')],
                 [*summary('rc_sum')]),
            *tri(['gt :l5 0', 'ge :l7 :l4', *hide(43), 'assign reg1 :l4',
                  *show(44, 'b_buy', btn('b_buy', 610, 22, 30, 300, 42)), *keep(30)],
                 [*hide(44), f'troop_set_slot {S} {UI + 30} -1',
                  *tri(['eq :l17 0', *message('rc_room', 0x420400)],
                       ['gt :l4 :l7', 'assign reg1 :l4', *message('nogold')],
                       [f'troop_slot_ge {S} {UI + 10} 0', *message('none', O.MUTED)],
                       [*hide(43)])])]


def recruit(mesh):
    K = kit(mesh)
    text, btn, keep, place = K['text'], K['btn'], K['keep'], K['place']
    back = tri([f'troop_slot_eq {S} {NF.FROM} 0', f'start_presentation {STATUS}'], ['presentation_set_duration 0'])
    ld = [f'troop_get_slot :l61 {S} {NF.SEL}', *fac_of(':l62', ':l61'), 'str_store_faction_name 1 :l62', *K['head']('rc_title', 'recruit'), *rows_of(),
          f'troop_get_slot :l60 {S} {NF.NROW}',
          *iff(f'troop_slot_eq {S} {FRESH} 1', f'troop_set_slot {S} {FRESH} 0', f'troop_set_slot {S} {TAB} 0', *loop(':l1', 0, NF.ROWN - NF.ROWT, f'store_add :l2 :l1 {NF.ROWN}', f'troop_set_slot {S} :l2 0')),
          f'troop_get_slot :l66 {S} {TAB}', 'call_script nfr_week :l61', 'call_script nfr_can :l61', 'assign :l63 reg0', 'assign :l64 reg1', 'assign :l65 reg2',
          # 머리 세 줄
          *tri(['eq nfr_free 1', *text('rc_free', 80, 640, 850, c=O.MUTED)],
               [*tri(['gt :l65 0', *rank_name(':l65', 2)], ['str_store_string 2 qstr_nfr_rk0']), *fget(':l1', ':l61', NF.PTS), 'assign reg1 :l1', 'assign reg2 :l64',
                *fget(':l2', ':l61', NF.WEEK), 'store_current_hours :l3', 'store_sub :l3 :l3 :l2', f'store_sub :l3 {NF.WEEK_HOURS} :l3', 'val_add :l3 23', 'store_div reg3 :l3 24',
                *text('rc_h1', 80, 640)]),
          *lefts(':l61'), *text('rc_h2', 80, 614), 'party_get_free_companions_capacity reg1 p_main_party', 'store_troop_gold reg2 trp_player', *text('rc_h3', 80, 588),
          *O.card(mesh, place, 50, 250, 900, 280)]
    for t in range(4):
        cx = 200 + 200 * t
        ld += [*btn(f't{t}', cx, 538, t, 150, 34), *iff(f'eq :l66 {t}', *O.color(0x610808))]
    def hdr(x0):
        """목록 열 머리(왼쪽 열 x0 64, 오른쪽 열 504)."""
        return [x for q, dx in (('hd_name', 0), ('hd_lv', 210), ('hd_cls', 255), ('hd_cost', 295), ('hd_n', 380)) for x in text(q, x0 + dx, 508, 800, c=O.MUTED)]
    # 잠김: 무료가 아니고 (조건 미달이거나 지위가 이 등급을 열지 않음)
    ld += ['call_script nfr_left :l61 :l66', 'assign :l67 reg0', 'assign :l68 0',
           *iff('eq nfr_free 0', *tri(['!eq :l63 0', 'assign :l68 1'], ['assign :l1 -1', *[x for r in range(7) for x in iff(f'eq :l65 {r + 1}', f'assign :l1 {NF.OPEN[r]}')], 'gt :l66 :l1', 'assign :l68 1'])),
           'assign :l70 0',
           *loop(':l1', 0, ':l60', f'store_add :l2 :l1 {NF.ROWG}', f'troop_get_slot :l2 {S} :l2', 'eq :l2 :l66', f'!ge :l70 {VROWS}',
                 f'store_add :l3 :l1 {NF.ROWT}', f'troop_get_slot :l3 {S} :l3', 'store_div :l4 :l70 7', 'store_mod :l5 :l70 7',
                 'store_mul :l6 :l4 440', 'val_add :l6 64', 'store_mul :l7 :l5 33', 'store_sub :l7 478 :l7',
                 'str_store_troop_name 1 :l3', *text('v_s1', ':l6', ':l7', 800), *iff('eq :l68 1', *O.color(O.MUTED)),
                 'store_character_level reg1 :l3', 'store_add :l8 :l6 210', *text('rc_lv', ':l8', ':l7', 800, c=O.MUTED),
                 'troop_get_class :l14 :l3', 'store_add :l8 :l6 255',
                 *tri(*[[f'eq :l14 {i}', *text(f'cls{i}', ':l8', ':l7', 800, c=O.MUTED)] for i in range(3)], [*text('cls3', ':l8', ':l7', 800, c=O.MUTED)]),
                 'call_script nfr_cost :l3', 'assign reg1 reg0', 'store_add :l8 :l6 295', *text('num', ':l8', ':l7', 800),
                 *iff('eq :l68 0', '!eq :l67 0', 'assign :l9 100', *iff('gt :l67 0', 'store_add :l9 :l67 1', 'val_min :l9 100'),
                      'create_number_box_overlay reg20 0 :l9', 'store_add :l8 :l6 345', 'store_sub :l10 :l7 6', *place(':l8', ':l10'),
                      f'store_add :l11 :l70 10', *keep(':l11'), f'store_add :l12 :l1 {NF.ROWN}', f'troop_get_slot :l12 {S} :l12', 'overlay_set_val reg20 :l12',
                      f'store_add :l13 :l70 {VIS}', f'troop_set_slot {S} :l13 :l1'),
                 'val_add :l70 1'),
           *iff('gt :l70 0', *hdr(64)), *iff('gt :l70 7', *hdr(504)),
           *tri(['eq :l68 1', *tri(['eq nfr_free 0', '!eq :l63 0', *tri(['eq :l63 1', *text('rc_c1', 500, 254, 850, O.TF_CENTER, O.MUTED)], ['eq :l63 2', *text('rc_c2', 500, 254, 850, O.TF_CENTER, O.MUTED)],
                                                                         [*cfg('rel', 'reg1'), *text('rc_c3', 500, 254, 850, O.TF_CENTER, O.MUTED)])],
                                     [*[x for t in range(4) for x in iff(f'eq :l66 {t}', f'str_store_string 3 qstr_nfr_rk{NEED[t]}')], *text('rc_locked', 500, 254, 850, O.TF_CENTER, O.MUTED)])],
                ['eq :l67 0', *text('rc_full', 500, 254, 850, O.TF_CENTER, O.MUTED)]),
           # 다른 탭의 유효한 선택은 현재 탭이 잠긴 경우에도 유지한다.
           *draw_quote(K),
           *tri(*[[*c, *text(e, 400, 34, 800, O.TF_CENTER, O.MUTED), *btn(q, 860, 22, 31, 140, 42)] for c, e, q in (([f'troop_slot_eq {S} {NF.FROM} 0'], 'esc_back', 'back'), ([], 'esc', 'done'))])]
    # FRESH 2는 일부만 모집 가능한 경우의 확인 단계다. 기존 입력·탭을 보존하고
    # 본문을 만들지 않아 뒤에 숨은 수량 칸이나 탭이 입력을 받지 않는다.
    pending = f'troop_slot_eq {S} {FRESH} 2'
    resume = [f'troop_set_slot {S} {FRESH} 0', f'start_presentation {RECRUIT}']
    popup = [f'troop_get_slot :l75 {S} {UI + 40}', f'troop_get_slot :l76 {S} {UI + 41}',
             f'troop_get_slot :l77 {S} {UI + 45}', *K['head']('rc_title', 'recruit', foot=True),
             f'overlay_set_alpha {O.FOOT_L} 0', f'troop_set_slot {S} {UI + 40} :l75',
             f'troop_set_slot {S} {UI + 41} :l76', f'troop_set_slot {S} {UI + 45} :l77',
             'assign reg1 :l77', 'assign reg2 :l76', 'assign reg3 :l75', *K['popup']('rc_confirm', 46, 47)]
    ld = tri([pending, *popup], ld)
    # 한도와 비용 계산은 수량이 달라진 프레임에만 한다. 화면을 다시 열지 않는다.
    rn = tri(['key_clicked 1', *tri([pending, *resume], back)],
             [f'troop_slot_ge {S} {UI + 10} 0', *read_quantities(), 'eq :l58 1',
              f'troop_get_slot :l61 {S} {NF.SEL}', *draw_quote(K)])
    m = K['match']
    valid = [f'troop_slot_eq {S} {UI + 40} :l4', f'troop_slot_eq {S} {UI + 41} :l5',
             'gt :l5 0', 'ge :l7 :l4']
    changed = [f'display_message qstr_nfr_rc_changed {O.NOTE_BAD}']
    ev = ['store_trigger_param_1 :l0', 'store_trigger_param_2 :l1', f'troop_get_slot :l61 {S} {NF.SEL}',
          *iff(f'troop_slot_eq {S} {UI + 30} :l0', 'ge :l0 0', *read_quantities()),
          *tri(*[m(t, f'troop_set_slot {S} {TAB} {t}', f'start_presentation {RECRUIT}') for t in range(4)],
               m(30, 'assign :l0 :l61', *quote_ops(),
                 *tri(['eq :l58 0', *valid,
                       *tri(['gt :l18 :l5', f'troop_set_slot {S} {UI + 45} :l18', f'troop_set_slot {S} {FRESH} 2'],
                            ['call_script nfr_buy :l61'])], changed),
                 f'start_presentation {RECRUIT}'), m(31, *back),
               m(46, pending, 'assign :l0 :l61', *quote_ops(),
                 *tri([*valid, f'troop_slot_eq {S} {UI + 45} :l18', 'call_script nfr_buy :l61'], changed),
                 *resume),
               m(47, pending, *resume),
               [*loop(':l3', 0, VROWS, f'store_add :l2 :l3 {UI + 10}', f'troop_get_slot :l2 {S} :l2', '!eq :l2 -1', 'eq :l0 :l2', f'store_add :l4 :l3 {VIS}', f'troop_get_slot :l4 {S} :l4',
                      f'val_add :l4 {NF.ROWN}', 'val_max :l1 0', f'troop_set_slot {S} :l4 :l1', f'start_presentation {RECRUIT}')])]
    return ld, rn, ev


def settings(mesh):
    K = kit(mesh)
    text, btn, keep, place = K['text'], K['btn'], K['keep'], K['place']
    # 최상위 비율은 100 - 상위 비율까지(합이 넘으면 특수가 나오지 않는다). :l4 = 맞추기 전 최상위, :l3 = 맞춘 최상위
    norm = [*cfg('h1', ':l2'), *cfg('h2', ':l3'), 'assign :l4 :l3', 'store_sub :l5 100 :l2', 'val_min :l3 :l5', f'store_sub nfr_d_h2 :l3 {NF.DEF["h2"]}']
    body = [*O.card(mesh, place, 50, 200, 900, 466),
            f'create_check_box_overlay reg20 {mesh["mesh_checkbox_off"]} {mesh["mesh_checkbox_on"]}', *place(90, 621), *keep(0), 'store_sub :l1 1 nfr_off', 'overlay_set_val reg20 :l1',
            *text('set_on', 124, 620, 900),
            # 치트 켜기(2026-12-09 사용자 수정): 게임 치트 모드와 무관한 NFR 자체 스위치, 켜면 현황 화면에 치트 버튼
            f'create_check_box_overlay reg20 {mesh["mesh_checkbox_off"]} {mesh["mesh_checkbox_on"]}', *place(640, 621), *keep(18), 'overlay_set_val reg20 nfr_cheat',
            *text('set_cheat', 674, 620, 900)]
    for i, (k, d, lo, hi, _) in enumerate(NF.OPTS, 1):
        y = 620 - 38 * i
        body += [*text(f'opt_{k}', 124, y, 850), f'create_number_box_overlay reg20 {lo} {hi + 1}', *place(600, y - 6), *keep(i), f'store_add :l1 nfr_d_{k} {d}', 'overlay_set_val reg20 :l1',
                 f'assign reg1 {d}', f'assign reg2 {lo}', f'assign reg3 {hi}', *text('opt_rng', 690, y, 800, c=O.MUTED)]
    body += [*text('set_note', 124, 214, 800, c=O.MUTED), *btn('b_reset', 140, 22, 20, 150, 42), *O.color(O.RED), *K['foot'](21, 'ok', 'esc_ok')]
    # 기본값 확인 창(RPOP 1)이 떠 있으면 본문과 하단 바 띠를 그리지 않는다. 취소·Esc는 값을 그대로 둔다
    plain = f'troop_set_slot {S} {NF.RPOP} 0'
    ld = [*K['head']('set_title', 'settings', foot=True), *norm,
          *tri([f'troop_slot_eq {S} {NF.RPOP} 1', f'overlay_set_alpha {O.FOOT_L} 0', *K['popup']('pop_reset', 22, 23)], body)]
    rn = iff('key_clicked 1', *tri([f'troop_slot_eq {S} {NF.RPOP} 1', plain, f'start_presentation {SETTINGS}'], [f'start_presentation {STATUS}']))
    m = K['match']
    ev = ['store_trigger_param_1 :l0', 'store_trigger_param_2 :l1',
          *tri(m(0, 'val_clamp :l1 0 2', 'store_sub nfr_off 1 :l1', *iff('eq :l1 0', 'assign nfr_free 0')),
               m(18, 'val_clamp :l1 0 2', 'assign nfr_cheat :l1', *iff('eq :l1 0', 'assign nfr_free 0')),
               *[m(i, f'val_clamp :l1 {lo} {hi + 1}', f'store_sub nfr_d_{k} :l1 {d}',
                   *([*norm, *iff('!eq :l3 :l4', f'start_presentation {SETTINGS}')] if k in ('h1', 'h2') else [])) for i, (k, d, lo, hi, _) in enumerate(NF.OPTS, 1)],
               m(20, f'troop_set_slot {S} {NF.RPOP} 1', f'start_presentation {SETTINGS}'),
               m(21, f'start_presentation {STATUS}'),
               m(22, 'assign nfr_off 0', 'assign nfr_cheat 0', 'assign nfr_free 0', *[f'assign nfr_d_{k} 0' for k, *_ in NF.OPTS], plain, f'start_presentation {SETTINGS}'),
               m(23, plain, f'start_presentation {SETTINGS}'))]
    return ld, rn, ev


def cheat(mesh):
    K = kit(mesh)
    text, btn, keep, place = K['text'], K['btn'], K['keep'], K['place']
    ld = [*K['head']('ch_title', 'cheat' if 'mesh_ic_cheat' in mesh else 'settings'), *iff('!eq nfr_cheat 1', 'presentation_set_duration 0'),
          f'troop_get_slot :l61 {S} {NF.CSEL}', 'val_clamp :l61 0 ' + str(NF.N), *fac_of(':l62', ':l61'),
          *O.card(mesh, place, 50, 378, 410, 288), *O.card(mesh, place, 470, 146, 480, 520)]
    for k in range(NF.N):
        cx, y = 150 + 210 * (k // 7), 620 - 38 * (k % 7)
        ld += [*fac_of(':l1', k), 'str_store_faction_name 1 :l1', *btn('v_s1', cx, y, k, 190, 34), *iff(f'eq :l61 {k}', *O.color(O.RED))]
    ld += ['str_store_faction_name 1 :l62', 'call_script nfr_can :l61', 'assign :l3 reg1', 'call_script dfes_of_fac :l62',
           *tri(['eq reg0 :l61', 'str_store_string 2 qstr_nfr_nat'], ['str_store_string 2 qstr_nfr_neu']),
           'call_script nfr_rank :l61', 'assign :l4 reg0', *rank_name(':l4', 4),      # 점수로 계산한 지위(점수 조건과 무관)
           *fget(':l1', ':l61', NF.PTS), 'assign reg1 :l1', 'assign reg2 :l3', *text('ch_head', 490, 636, 800),
           *tri(['eq nfr_free 1', 'str_store_string 3 qstr_nfr_on'], ['str_store_string 3 qstr_nfr_off'])]
    for i, q in enumerate(ACTS):
        ld += [*btn(q, 710, 586 - 36 * i, 20 + i, 300, 32), *(O.color(O.RED) if q in ('c_p0', 'c_week') else [])]
    # 지위 버튼은 연속 알림을 피해 오른쪽 카드 아래 두 줄(폭 40이면 엔진이 글자를 줄여 숫자가 안 보였다, 게임 확인 2026-12-09)
    ld += [*text('c_rank', 710, 233, 850, O.TF_CENTER)]
    for r in range(1, 8):
        ld += btn(f'c_r{r}', 560 + 100 * ((r - 1) % 4), 194 - 39 * ((r - 1) // 4), 29 + r, 90, 32)
    ld += [*text('ch_note', O.NOTE_X, 120, 800, c=O.MUTED), *K['foot'](40, 'back', 'esc_back')]
    rn = iff('key_clicked 1', f'start_presentation {STATUS}')
    m = K['match']
    me = f'start_presentation {CHEAT}'
    act = [['call_script nfr_cheat_move :l61'], ['call_script nfr_cheat_found :l61'],
           ['call_script change_player_relation_with_faction :l62 10'], ['call_script change_player_relation_with_faction :l62 -10'],
           ['call_script set_player_relation_with_faction :l62 80'],
           ['call_script nfr_cheat_pts :l61 10 1'], ['call_script nfr_cheat_pts :l61 50 1'], ['call_script nfr_cheat_pts :l61 0 0'],
           ['store_current_hours :l3', f'val_sub :l3 {NF.WEEK_HOURS}', *fput(':l61', NF.WEEK, ':l3'), 'call_script nfr_week :l61'],
           ['store_sub nfr_free 1 nfr_free']]
    ev = ['store_trigger_param_1 :l0', f'troop_get_slot :l61 {S} {NF.CSEL}', *fac_of(':l62', ':l61'),
          *iff('eq nfr_cheat 1',
               *tri(*[m(k, f'troop_set_slot {S} {NF.CSEL} {k}', me) for k in range(NF.N)],
                    *[m(20 + i, *a, me) for i, a in enumerate(act)],
                    *[m(29 + r, f'call_script nfr_cheat_pts :l61 {NF.RANKS[r - 1]} 0', me) for r in range(1, 8)],
                    m(40, f'start_presentation {STATUS}')))]
    return ld, rn, ev


def presentations(mesh):
    return [status(mesh), recruit(mesh), settings(mesh), cheat(mesh)]
