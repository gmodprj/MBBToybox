"""DFES 화면 3종(세력 현황·상세·설정)과 확인 팝업. OSO 화면 도구(장식·버튼)를 쓴다."""
import oso_patch as O
from dfes_data import *  # noqa: F401,F403
import dfes_data as D
import dfes_scripts as DS

SCREEN = 'prsnt_dfes'
DETAIL = 'prsnt_dfes_detail'
SETTINGS = 'prsnt_dfes_settings'
SCREENS = [SCREEN, DETAIL, SETTINGS]
CAMP_OPT = 'mno_dfes_camp'

UI = 40                                # trp_dfes_store 40~84: 화면 요소 번호(화면마다 비우고 다시 씀)
SEL_SLOT = 85                          # 고른 세력 번호 0~12
POP_SLOT = 86                          # 확인 팝업 (0 닫힘, 1 설정 기본값, 2 모든 세력 보충 적용)
HEAL_TMP_SLOT = 87                     # 일괄 보충 입력값 임시
HEAL_INIT_SLOT = 88                    # 일괄 보충 임시칸 초기화 표식 (0 미초기화, 1 초기화됨)

HEAL_MAX = next(hi for k, _, _, hi, _ in OPTS if k == 'heal')
AMBER = 0x9A4800
THIN_MUTED = 0x2B1D12                  # 가는 선 아이콘(모래시계)의 흐린 색: 선이 가늘어 O.MUTED로는 면이 채워진 왕관·해골보다 훨씬 옅게 보인다. 한 단계 짙은 갈색(oso_ui.INK_CARD의 색 값). 최종 검수 DSN-34
DEAD, WAIT, ACTIVE, PRISON, IDLE, NOLORD = range(6)

NAMES_ = ['중립', '국가', '국가 위기', '쇠퇴', '멸망']
ST_COLORS = {NEUTRAL: None, NATION: O.GREEN, CRISIS: O.RED, DECLINE: AMBER, EXTINCT: O.MUTED}
ST_ICONS = {NEUTRAL: 'map', NATION: 'crown', CRISIS: 'crisis', DECLINE: 'hourglass', EXTINCT: 'ruin'}

LEFT_COLS = (92, 196, 280, 324, 366, 426)
RIGHT_COLS = (552, 656, 740, 784, 826, 886)

# 설정 화면 3그룹 배치: (키, y, 라벨 문구, 범위 문구)
SET_G1 = [
    ('day', 494, '활동 시작일 (일)', '기본 60, 0~1000'),
    ('ratio', 438, '필요 전력 (수비의 %)', '기본 120, 50~500'),
    ('chance', 382, '6시간마다 공격 확률 (%)', '기본 15, 0~100'),
    ('garr', 326, '건국 주둔군 (%)', '기본 100, 0~500'),
]
SET_G2 = [
    ('push', 498, '국가 공격 전력 (%)', '기본 120, 0 = 원작 AI 위임, 0~500'),
    ('size', 452, '국가 부대 크기 (%)', '기본 150, 50~500'),
    ('peace', 406, '건국 뒤 강화 금지 (일)', '기본 60, 0~1000'),
    ('war', 360, '전쟁 없으면 선전포고 (일)', '기본 15, 0~1000'),
    ('grace', 314, '건국 유예 (일)', '기본 20, 0~1000'),
]

TEXTS = [
    ('camp', '중립 세력 국가화 (현황과 설정)'),
    # 메인(prsnt_dfes)
    ('title', '중립 세력 국가화'),
    ('st_on', '사용 중'),
    ('st_off', '사용 정지'),
    ('sum_n', '국가 {reg1}'),
    ('sum_c', '위기 {reg1}'),
    ('sum_d', '쇠퇴 {reg1}'),
    ('sum_e', '멸망 {reg1}'),
    ('sum_u', '중립 {reg1}'),
    ('sum_tot', '건국 국가: {reg1}/13'),
    ('sum_app', '다음 영웅 출현: {reg1}일 뒤'),
    ('sum_app0', '다음 영웅 출현: 원작 주기'),
    ('sum_appx', '다음 영웅 출현: 끔'),
    ('sum_war', '전쟁 중인 나라: {reg1}개국'),
    ('sum_hint', '줄을 누르면 상세와 보충을 봅니다'),
    ('list_l', '세력 목록 (1~7)'),
    ('list_r', '세력 목록 (8~13)'),
    ('h_name', '세력'),
    ('h_state', '상태'),
    ('h_hero', '영웅'),
    ('h_terr', '영토'),
    ('h_day', '건국'),
    ('h_heal', '보충'),
    ('v_name', '{s1}'),
    ('v_hero', '{reg1}/{reg2}'),
    ('v_num', '{reg1}'),
    ('v_day', '{reg1}일'),
    ('v_dash', '-'),
    *[(f'st_{i}', s) for i, s in enumerate(NAMES_)],
    ('r_hint', '국왕, 가신, 목표와 보충 수정은 줄을 누르십시오'),      # 수정 지시서 7 DSN-63: 안내 문구의 어미는 -십시오
    ('rule_hd', '적용 중인 규칙 요약'),
    ('rule_1', '활동 시작: {reg1}일 / 필요 전력: {reg2}%'),
    ('rule_2', '공격 확률: {reg1}% / 건국 주둔군: {reg2}%'),
    ('rule_3', '국가 공격: {reg1}% / 부대 크기: {reg2}%'),
    ('rule_4', '강화 금지: {reg1}일 / 선전포고: {reg2}일'),
    ('rule_5', '건국 유예: {reg1}일 / 일괄 보충: {reg2}'),
    ('rule_6', '영웅 출현: {reg1}일 (0 = 원작 주기)'),
    ('btn_set', '규칙 설정'),
    ('esc_close', 'Esc: 닫기'),
    ('done', '닫기'),
    # 상세(prsnt_dfes_detail)
    ('d_title', '{s1} - 세력 상세'),
    ('d_gov_hd', '통치 현황'),
    ('d_dip_hd', '외교와 출현'),
    ('d_king', '국왕: {s1}'),
    ('d_king0', '국왕: 없음'),
    ('d_mar', '원수: {s1}'),
    ('d_mar_p', '원수: {s1} (플레이어)'),
    ('d_mar0', '원수: 없음'),
    ('d_terr', '보유 영토: {reg1}곳'),
    ('d_terr_d', '보유 영토: {reg1}곳  (건국일: {reg2}일째)'),
    ('d_rob', '빼앗긴 왕국: {s1}'),
    ('d_rob0', '빼앗긴 왕국: 없음'),
    ('d_prev_d', '이전 건국일: {reg1}일째 (누적 {reg2}회)'),
    ('d_goal', '공격 목표: {s1}'),
    ('d_goal0', '공격 목표: 없음'),
    ('d_grace_on', '건국 유예: {reg1}일 남음 (단일 거점 보호)'),
    ('d_grace_off', '건국 유예: 없음'),
    ('d_st_neu', '상태: 중립 세력 (거점을 점령하면 건국)'),
    ('d_st_dec', '상태: 쇠퇴 중 (영웅 부재로 해체 진행)'),
    ('d_st_ext', '상태: 멸망 (세력 소멸)'),
    ('d_war_n', '전쟁 중인 나라: {reg1}개국'),
    ('d_war0', '현재 교전 중인 왕국이 없습니다.'),
    ('d_war_s10', '- {s10}'),
    ('d_war_s11', '- {s11}'),
    ('d_war_s12', '- {s12}'),
    ('d_war_more', '외 {reg1}개국'),
    ('d_dip_none', '외교: 국가 선포 전에는 외교가 없습니다.'),
    ('d_dip_ext', '외교: 멸망하여 외교가 없습니다.'),
    ('d_app_d', '다음 영웅 출현까지: {reg1}일'),
    ('d_app_0', '다음 영웅 출현: 원작 주기 사용'),
    ('d_app_x', '다음 영웅 출현: 기능 끔'),
    ('d_heroes_hd', '소속 영웅 ({reg1}/{reg2} 생존)'),
    ('d_heroes_fd', '소속 영웅 ({reg1}/{reg2} 생존) - 야전 영웅'),
    ('d_vass_hd', '소속 가신 ({reg1}/4 활동)'),
    ('d_f_act', '활동 중'),
    ('d_f_pris', '포로'),
    ('d_f_dead', '사망'),
    ('d_f_wait', '출현 대기'),
    ('d_f_idle', '재편 대기'),
    ('d_hf_act', '야전 영웅 (영주 아님, 활동 중)'),
    ('d_hf_pris', '야전 영웅 (영주 아님, 포로: {s2})'),
    ('d_hf_dead', '야전 영웅 - 처치되어 소멸'),
    ('d_hf_wait', '야전 영웅 (영주 아님, 출현 대기)'),
    ('d_hf_idle', '야전 영웅 (영주 아님, 대기)'),
    ('d_hl_act_n', '영주 활동 중 (보유 거점 {reg1}곳)'),
    ('d_hl_act_u', '지도에서 활동 중 (중립 부대)'),
    ('d_hl_pris', '갇힌 곳: {s2}'),
    ('d_hl_dead', '전사하여 영구 이탈'),
    ('d_hl_wait', '원작 출현 조건 또는 주기 대기'),
    ('d_hl_idle', '부대 재편성 대기 (보유 거점 {reg1}곳)'),
    ('d_v_act', '활동 중 (거점 {reg1}곳)'),
    ('d_v_pris', '포로 ({s2})'),
    ('d_v_idle', '재편 대기 (거점 {reg1}곳)'),
    ('d_v_no', '미임명 (건국 시 영주 임명)'),
    ('d_heal_hd', '이 세력의 하루 보충 (0~20)'),
    ('d_heal_sub', '매일 부대와 주둔군을 보충하는 횟수입니다. (0 = 보충 안 함)'),
    ('btn_m1', '-1'),
    ('btn_p1', '+1'),
    ('btn_prev', '이전 세력'),
    ('btn_next', '다음 세력'),
    ('btn_list', '세력 목록으로'),
    # 설정(prsnt_dfes_settings) 및 확인 팝업
    ('s_title', '중립 세력 국가화 설정'),
    ('on', '중립 세력 국가화 사용'),
    ('note', '끄면 새 건국과 공격이 멈추고, 이미 선 국가는 남습니다.'),
    ('s_g1', '1. 건국 전 활동과 공격'),
    ('s_g1_note', '건국하면 영웅과 가신 4명이 영주로 임명됩니다.'),
    ('s_g2', '2. 국가 유지와 외교'),
    ('s_g3', '3. 영웅 출현과 일괄 보충'),
    *[(f'c_{k}', lb) for k, _, lb, _ in SET_G1 + SET_G2],
    *[(f'r_{k}', rg) for k, _, _, rg in SET_G1 + SET_G2],
    ('c_appear', '영웅 출현 간격 (일)'),
    ('r_appear', '기본 7, 0 = 원작 주기, 0~100'),
    ('c_heal', '모든 세력 보충'),
    ('r_heal', '주의: 적용 시 13세력 개별 값 덮어씀 (0 = 보충 안 함)'),
    ('btn_apply', '적용'),
    ('btn_reset', '모든 설정 기본값'),
    ('btn_back', '세력 목록으로'),      # 085로 돌아가는 버튼 이름은 086의 btn_list와 같다(DSN-21c)
    ('esc_back', 'Esc: 목록으로'),
    ('ok', '확인'),
    ('cancel', '취소'),
    ('pop_reset', '설정 11개와 세력 13개의 하루 보충을 모두 기본값으로 되돌립니다.^되돌린 값은 복구할 수 없습니다.'),
    ('pop_heal', '모든 세력(13개국)의 하루 보충을 {reg1}회로 바꿉니다.^개별 설정한 세력 보충 값도 모두 덮어씁니다.'),
]


def _make_kit(mesh):
    """세 화면이 함께 쓰는 오버레이·메시·아이콘·슬롯 도우미를 만든다."""
    def place(x, y, ov='reg20'):
        return [f'position_set_x 1 {x}', f'position_set_y 1 {y}', f'overlay_set_position {ov} 1']

    def text(q, x, y, flags=O.TF_LEFT):
        return [f'create_text_overlay reg20 qstr_dfes_{q} {flags}', *place(x, y)]

    def dyn(q, x, y, sz=850, flags=O.TF_LEFT):
        return [f'create_text_overlay reg20 qstr_dfes_{q} {flags}', *place(x, y), *O.size(sz)]

    def keep(slot):
        return [f'troop_set_slot {D.S} {UI + slot} reg20']

    def ic(name, x, y, h=24, c=O.INK):
        if f'mesh_ic_{name}' not in mesh:
            return []
        return O.icon(mesh, place, name, x, y, h, c)

    def frame(title_ic):
        if f'mesh_ic_{title_ic}' in mesh or 'mesh_ic_barracks' not in mesh:
            return O.frame(mesh, place, title_ic)
        return [*O.rule(mesh, place, 50, 678, 900), *O.plate(mesh, place, *O.FOOT, O.INK_BAR)]

    def clear_ui():
        return DS.loop(':l0', UI, SEL_SLOT, f'troop_set_slot {D.S} :l0 -1')

    def gbutton(q, cx, by, slot, w, h=42):
        return [f'create_game_button_overlay reg20 qstr_dfes_{q}',
                f'position_set_x 1 {w}', f'position_set_y 1 {h}', 'overlay_set_size reg20 1',
                *place(cx, by), *keep(slot)]

    def pbutton(q, y, slot):
        w, h = O.POPUP_BTN
        return [*O.image_button(mesh, place, 500 - w // 2, y, w, h), *keep(slot),
                *text(q, 500, y + h // 2 - 13, O.TF_CENTER)]

    def match(slot, *acts):
        return [f'troop_get_slot :l2 {D.S} {UI + slot}', '!eq :l2 -1', 'eq :l0 :l2', *acts]

    return dict(mesh=mesh, place=place, text=text, dyn=dyn, keep=keep, ic=ic, frame=frame,
                clear_ui=clear_ui, gbutton=gbutton, pbutton=pbutton, match=match)


def _state_branch(var, per_state):
    """세력 상태(0~4)별 분기."""
    return DS.tri(*[[f'eq {var} {st}', *per_state(st)] for st in range(5)])


def _build_main(K):
    """화면 1: prsnt_dfes — 요약 카드, 2열 13세력 목록, 규칙 요약, 하단 바."""
    mesh, place, dyn, keep = K['mesh'], K['place'], K['dyn'], K['keep']
    ic, frame, clear_ui, gbutton, match = K['ic'], K['frame'], K['clear_ui'], K['gbutton'], K['match']
    ld = ['presentation_set_duration 999999', 'set_fixed_point_multiplier 1000', *clear_ui(),
          'call_script dfes_census', *[f'assign :l{9 + i} reg{i}' for i in range(1, 8)]]
    # 1. 장식 메시·아이콘 전부(글자·버튼보다 먼저)
    ld += [*frame('crown'),
           *DS.tri(['eq dfes_on 1', *ic('active', 812, 686, 24, O.GREEN)],
                   [*ic('cancel', 812, 686, 24, O.RED)]),
           *O.card(mesh, place, 50, 594, 900, 76),
           *O.rule(mesh, place, 620, 628, 2, 32),
           *ic('crown', 68, 636, 20, O.GREEN), *ic('crisis', 176, 636, 20, O.RED),
           *ic('hourglass', 284, 636, 20, AMBER), *ic('ruin', 392, 636, 20, O.MUTED),
           *ic('map', 500, 636, 20, O.INK), *ic('castle', 636, 636, 20, O.INK),
           *DS.tri(['gt :l16 -1', *ic('calendar', 68, 600, 20, O.INK)],
                   [*ic('calendar', 68, 600, 20, O.MUTED)]),
           *DS.tri(['gt :l15 0', *ic('swords', 340, 600, 20, O.RED)],
                   [*ic('swords', 340, 600, 20, O.MUTED)]),
           *O.card(mesh, place, 50, 240, 440, 346),
           *O.list_well(mesh, place, None, 500, 7, 40, x=58, w=424, dy=-6),
           *O.rule(mesh, place, 58, 559, 424),
           *ic('map', 64, 563, 20, O.INK),
           *O.card(mesh, place, 510, 240, 440, 346),
           *O.list_well(mesh, place, None, 500, 6, 40, x=518, w=424, dy=-6),
           *O.rule(mesh, place, 518, 559, 424),
           *ic('map', 524, 563, 20, O.INK),
           *O.card(mesh, place, 380, 90, 570, 142),
           *O.rule(mesh, place, 390, 196, 550),
           *ic('settings', 394, 202, 22, O.INK),
           *ic('settings', 47, 31, 24, O.INK),
           *ic('cancel', 737, 31, 24, O.INK)]

    # 2. 헤더·요약 글자
    ld += [*dyn('title', 500, 690, 1000, O.TF_CENTER | O.TF_OUTLINE),
           *DS.tri(['eq dfes_on 1', *dyn('st_on', 842, 688, 900), *O.color(O.GREEN)],
                   [*dyn('st_off', 842, 688, 900), *O.color(O.RED)])]
    sum_items = [(10, 'sum_n', 88, O.GREEN), (11, 'sum_c', 196, O.RED), (12, 'sum_d', 304, AMBER),
                 (13, 'sum_e', 412, O.MUTED), (14, 'sum_u', 520, None)]
    for reg_loc, qk, x, col in sum_items:
        ld += [f'assign reg1 :l{reg_loc}', *dyn(qk, x, 638, 900), *(O.color(col) if col is not None else [])]
    ld += ['store_add :l17 :l10 :l11', 'assign reg1 :l17', *dyn('sum_tot', 656, 638, 900),
           *DS.tri(['gt :l16 0', 'assign reg1 :l16', *dyn('sum_app', 88, 602, 850)],
                   ['eq :l16 0', *dyn('sum_app0', 88, 602, 850)],
                   [*dyn('sum_appx', 88, 602, 850), *O.color(O.MUTED)]),
           'assign reg1 :l15', *dyn('sum_war', 360, 602, 850),
           *DS.tri(['gt :l15 0', *O.color(O.RED)], [*O.color(O.MUTED)]),
           *dyn('sum_hint', 636, 602, 850), *O.color(O.MUTED)]

    # 3. 좌·우 세력 목록 헤더와 13개 세력 줄 버튼(메시 row_s를 1194배 확대해 폭 424)
    ld += [*dyn('list_l', 88, 564, 900), *dyn('list_r', 548, 564, 900)]
    h_keys = ['h_name', 'h_state', 'h_hero', 'h_terr', 'h_day', 'h_heal']
    for cols in (LEFT_COLS, RIGHT_COLS):
        for qk, x in zip(h_keys, cols):
            ld += [*dyn(qk, x, 539, 800), *O.color(O.MUTED)]
    row_btn, row_dn = mesh['mesh_oso_row_s'], mesh['mesh_oso_row_s_down']
    col_off = lambda idx: [f'store_add :l22 {LEFT_COLS[idx]} :l19']  # noqa: E731
    row_text = lambda qk, idx, sz=850: [*col_off(idx), *dyn(qk, ':l22', ':l2', sz)]  # noqa: E731
    ld += [
        *DS.loop(':l0', 0, D.N,
                 *DS.base(':l0', ':l3'),
                 *DS.tri(['!ge :l0 7', 'assign :l18 :l0', 'assign :l19 0'],
                         ['store_sub :l18 :l0 7', 'assign :l19 460']),
                 'store_mul :l1 :l18 40', 'store_sub :l2 500 :l1',
                 'store_sub :l20 :l2 6', 'store_add :l21 58 :l19',
                 f'create_image_button_overlay reg20 {row_btn} {row_dn}',
                 'position_set_x 1 1194', 'position_set_y 1 1000', 'overlay_set_size reg20 1',
                 *place(':l21', ':l20'), f'store_add :l26 :l0 {UI}', f'troop_set_slot {D.S} :l26 reg20',
                 *DS.get(':l4', ':l3', FAC), *DS.get(':l5', ':l3', STATE), *DS.get(':l6', ':l3', NH),
                 'call_script dfes_alive :l0', 'assign :l7 reg0',
                 'call_script dfes_terr :l0', 'assign :l8 reg0',
                 *DS.iff(f'!is_between :l5 {NATION} {DECLINE}', 'assign :l8 0'),
                 'str_store_faction_name 1 :l4', *row_text('v_name', 0),
                 *_state_branch(':l5', lambda st: [*row_text(f'st_{st}', 1),
                                                   *(O.color(ST_COLORS[st]) if ST_COLORS[st] is not None else [])]),
                 'assign reg1 :l7', 'assign reg2 :l6', *row_text('v_hero', 2),
                 *DS.tri(['gt :l8 0', 'assign reg1 :l8', *row_text('v_num', 3)], [*row_text('v_dash', 3)]),
                 *DS.get(':l23', ':l3', HIST), *DS.get(':l24', ':l3', FDAY),
                 *DS.tri(['gt :l23 0', 'assign reg1 :l24', *row_text('v_day', 4)], [*row_text('v_dash', 4)]),
                 *DS.get(':l25', ':l3', D.HEAL), 'assign reg1 :l25', *row_text('v_num', 5)),
        *dyn('r_hint', 730, 256, 800, O.TF_CENTER), *O.color(O.MUTED),
    ]

    # 4. 우하단 읽기 전용 규칙 요약(금지구역 x 20~360, y 85~190 완전 공백) + 하단 바 버튼
    rules = [
        ('rule_1', 396, 170, 'dfes_day', 'dfes_ratio'),
        ('rule_2', 396, 140, 'dfes_chance', 'dfes_garr'),
        ('rule_3', 396, 110, 'dfes_push', 'dfes_size'),
        ('rule_4', 676, 170, 'dfes_peace', 'dfes_war'),
        ('rule_5', 676, 140, 'dfes_grace', 'dfes_heal'),
    ]
    ld += [*dyn('rule_hd', 420, 204, 900)]
    for qk, x, y, v1, v2 in rules:
        ld += [f'assign reg1 {v1}', f'assign reg2 {v2}', *dyn(qk, x, y, 800), *O.color(O.MUTED)]
    ld += ['assign reg1 dfes_appear', *dyn('rule_6', 676, 110, 800), *O.color(O.MUTED),
           *gbutton('btn_set', 140, 22, 13, 140, 42),
           *dyn('esc_close', 500, 34, 850, O.TF_CENTER), *O.color(O.MUTED),
           *gbutton('done', 840, 22, 14, 160, 42)]

    rn = DS.iff('key_clicked 1', 'presentation_set_duration 0')
    ev = [
        'store_trigger_param_1 :l0',
        *DS.tri(
            match(13, f'troop_set_slot {D.S} {POP_SLOT} 0', f'troop_set_slot {D.S} {HEAL_TMP_SLOT} dfes_heal',
                  f'troop_set_slot {D.S} {HEAL_INIT_SLOT} 1', f'start_presentation {SETTINGS}'),
            match(14, 'presentation_set_duration 0'),
            ['assign :l4 -1',
             *DS.loop(':l3', 0, D.N, f'store_add :l2 :l3 {UI}', f'troop_get_slot :l2 {D.S} :l2',
                      *DS.iff('!eq :l2 -1', 'eq :l0 :l2', 'assign :l4 :l3')),
             *DS.iff('ge :l4 0', f'troop_set_slot {D.S} {SEL_SLOT} :l4', f'start_presentation {DETAIL}')],
        ),
    ]
    return ld, rn, ev


def _detail_icons(K):
    """상세 화면의 모든 판·선·아이콘 생성(글자·버튼보다 먼저)."""
    mesh, place, ic, frame = K['mesh'], K['place'], K['ic'], K['frame']
    out = [
        *_state_branch(':l3', lambda st: frame(ST_ICONS[st])),
        *_state_branch(':l3', lambda st: ic(ST_ICONS[st], 812, 686, 24, ST_COLORS[st] or O.INK)),
        *O.card(mesh, place, 50, 492, 900, 178),
        *O.rule(mesh, place, 542, 502, 2, 160),
        *O.rule(mesh, place, 64, 638, 466),
        *O.rule(mesh, place, 554, 638, 380),
        *ic('crown', 66, 643, 20, O.INK),
        *ic('swords', 556, 643, 20, O.INK),
        *ic('calendar', 556, 499, 18, O.INK),
        *O.card(mesh, place, 50, 204, 900, 280),
        *O.rule(mesh, place, 496, 214, 2, 260),
        *O.rule(mesh, place, 60, 448, 880),
        *ic('knight', 66, 455, 22, O.INK),
        *ic('lord', 512, 455, 22, O.INK),
        # 영웅 처지 아이콘 + 가신 처지 아이콘(겸해 활동 가신 수도 센다)
        *DS.loop(':l20', 0, ':l4',
                 'call_script dfes_fate :l0 :l20', 'assign :l21 reg0',
                 'store_mul :l22 :l20 70', 'store_sub :l22 406 :l22',
                 *DS.tri([f'eq :l21 {PRISON}', *ic('prisoner', 68, ':l22', 22, AMBER)],
                         [f'eq :l21 {DEAD}', *ic('skull', 68, ':l22', 22, O.MUTED)],
                         [f'eq :l21 {WAIT}', *ic('hourglass', 68, ':l22', 22, THIN_MUTED)],
                         [f'eq :l21 {ACTIVE}', *ic('knight', 68, ':l22', 22, O.GREEN)],
                         [*ic('knight', 68, ':l22', 22, O.MUTED)])),
        *DS.loop(':l20', 0, 4,
                 'store_add :l23 :l4 :l20', 'call_script dfes_fate :l0 :l23', 'assign :l21 reg0',
                 *DS.iff(f'eq :l21 {ACTIVE}', 'val_add :l15 1'),
                 'store_mul :l22 :l20 54', 'store_sub :l22 406 :l22',
                 *DS.tri([f'eq :l21 {PRISON}', *ic('prisoner', 514, ':l22', 22, AMBER)],
                         [f'eq :l21 {ACTIVE}', *ic('lord', 514, ':l22', 22, O.GREEN)],
                         [f'eq :l21 {IDLE}', *ic('hourglass', 514, ':l22', 22, THIN_MUTED)],
                         [*ic('lord', 514, ':l22', 22, O.MUTED)])),
        *O.card(mesh, place, 380, 88, 570, 108),
        *ic('reinforce', 396, 156, 22, O.INK),
        *ic('prev', 47, 31, 24, O.INK),
        *ic('next', 227, 31, 24, O.INK),
        *ic('map', 509, 31, 24, O.INK),
        *ic('cancel', 767, 31, 24, O.INK),
    ]
    return out


def _detail_gov_dip(K):
    """상세 화면 통치·외교 카드의 글자."""
    dyn = K['dyn']
    grace_calc = [
        'assign :l17 0',
        *DS.iff('gt dfes_grace 0', 'eq :l11 1', f'eq :l3 {NATION}', 'store_current_day :l18',
                'store_add :l19 :l7 dfes_grace', '!ge :l18 :l19', 'store_sub :l17 :l19 :l18'),
        *DS.tri(['gt :l17 0', 'assign reg1 :l17', *dyn('d_grace_on', 68, 500, 850), *O.color(O.GREEN)],
                [*dyn('d_grace_off', 68, 500, 850), *O.color(O.MUTED)]),
    ]
    gov_nation = [
        'faction_get_slot :l16 :l2 11',
        *DS.tri(['gt :l16 0', 'str_store_troop_name 1 :l16', *dyn('d_king', 68, 615, 900)],
                [*dyn('d_king0', 68, 615, 900), *O.color(O.MUTED)]),
        'faction_get_slot :l16 :l2 8',
        *DS.tri(['eq :l16 trp_player', 'str_store_troop_name 1 trp_player', *dyn('d_mar_p', 68, 592, 850)],
                ['gt :l16 0', 'str_store_troop_name 1 :l16', *dyn('d_mar', 68, 592, 850)],
                [*dyn('d_mar0', 68, 592, 850), *O.color(O.MUTED)]),
        'assign reg1 :l11',
        *DS.tri(['gt :l6 0', 'assign reg2 :l7', *dyn('d_terr_d', 68, 569, 850)],
                [*dyn('d_terr', 68, 569, 850)]),
        *DS.iff('gt :l6 0',
                *DS.tri(['gt :l8 0', 'str_store_faction_name 1 :l8', *dyn('d_rob', 68, 546, 850)],
                        [*dyn('d_rob0', 68, 546, 850), *O.color(O.MUTED)])),
        'call_script dfes_goal :l0', 'assign :l13 reg0',
        *DS.tri(['gt :l13 0', 'str_store_party_name 1 :l13', *dyn('d_goal', 68, 523, 850)],
                [*dyn('d_goal0', 68, 523, 850), *O.color(O.MUTED)]),
        *grace_calc,
    ]
    gov_other = [
        *DS.tri([f'eq :l3 {NEUTRAL}', *dyn('d_st_neu', 68, 615, 900)],
                [f'eq :l3 {DECLINE}', *dyn('d_st_dec', 68, 615, 900), *O.color(AMBER)],
                [*dyn('d_st_ext', 68, 615, 900), *O.color(O.MUTED)]),
        'assign reg1 :l11', *dyn('d_terr', 68, 592, 850),
        *DS.iff('gt :l6 0', 'assign reg1 :l7', 'assign reg2 :l6', *dyn('d_prev_d', 68, 569, 850), *O.color(O.MUTED),
                *DS.iff('gt :l8 0', 'str_store_faction_name 1 :l8', *dyn('d_rob', 68, 546, 850), *O.color(O.MUTED))),
        *DS.iff(f'eq :l3 {NEUTRAL}', 'call_script dfes_goal :l0', 'assign :l13 reg0',
                *DS.tri(['gt :l6 0', 'assign :l24 523'], ['assign :l24 569']),
                *DS.tri(['gt :l13 0', 'str_store_party_name 1 :l13', *dyn('d_goal', 68, ':l24', 850)],
                        [*dyn('d_goal0', 68, ':l24', 850), *O.color(O.MUTED)])),
    ]
    dip_nation = [
        'call_script dfes_wars :l0', 'assign :l12 reg0', 'assign reg1 :l12',
        *dyn('d_war_n', 556, 615, 900),
        *DS.tri(['gt :l12 0', *O.color(O.RED)], [*O.color(O.GREEN)]),
        *DS.iff('eq :l12 0', *dyn('d_war0', 556, 592, 850), *O.color(O.GREEN)),
        *DS.iff('ge :l12 1', *dyn('d_war_s10', 556, 592, 850)),
        *DS.iff('ge :l12 2', *dyn('d_war_s11', 556, 569, 850)),
        *DS.iff('ge :l12 3', *dyn('d_war_s12', 556, 546, 850)),
        *DS.iff('gt :l12 3', 'store_sub :l25 :l12 3', 'assign reg1 :l25',
                *dyn('d_war_more', 556, 523, 850), *O.color(O.MUTED)),
    ]
    dip_other = DS.tri([f'eq :l3 {EXTINCT}', *dyn('d_dip_ext', 556, 615, 850), *O.color(O.MUTED)],
                       [*dyn('d_dip_none', 556, 615, 850), *O.color(O.MUTED)])
    return [
        *dyn('d_gov_hd', 90, 644, 900), *dyn('d_dip_hd', 580, 644, 900),
        *DS.tri([f'is_between :l3 {NATION} {DECLINE}', *gov_nation], gov_other),
        *DS.tri([f'is_between :l3 {NATION} {DECLINE}', *dip_nation], dip_other),
        *DS.tri(['gt :l14 0', 'assign reg1 :l14', *dyn('d_app_d', 578, 500, 850)],
                ['eq :l14 0', *dyn('d_app_0', 578, 500, 850), *O.color(O.MUTED)],
                [*dyn('d_app_x', 578, 500, 850), *O.color(O.MUTED)]),
    ]


def _detail_personnel(K):
    """상세 화면 인원 카드(영웅 1~3, 가신 1~4)의 글자."""
    dyn = K['dyn']
    hero_badge = DS.tri(
        [f'eq :l21 {ACTIVE}', *dyn('d_f_act', 340, ':l22', 850), *O.color(O.GREEN)],
        [f'eq :l21 {PRISON}', *dyn('d_f_pris', 340, ':l22', 850), *O.color(AMBER)],
        [f'eq :l21 {DEAD}', *dyn('d_f_dead', 340, ':l22', 850), *O.color(O.MUTED)],
        [f'eq :l21 {WAIT}', *dyn('d_f_wait', 340, ':l22', 850), *O.color(O.MUTED)],
        [*dyn('d_f_idle', 340, ':l22', 850), *O.color(O.MUTED)],
    )
    hero_field_sub = DS.tri(
        [f'eq :l21 {ACTIVE}', *dyn('d_hf_act', 94, ':l23', 800), *O.color(O.GREEN)],
        [f'eq :l21 {PRISON}', *dyn('d_hf_pris', 94, ':l23', 800), *O.color(AMBER)],
        [f'eq :l21 {DEAD}', *dyn('d_hf_dead', 94, ':l23', 800), *O.color(O.MUTED)],
        [f'eq :l21 {WAIT}', *dyn('d_hf_wait', 94, ':l23', 800), *O.color(O.MUTED)],
        [*dyn('d_hf_idle', 94, ':l23', 800), *O.color(O.MUTED)],
    )
    hero_lord_sub = DS.tri(
        [f'eq :l21 {ACTIVE}', f'is_between :l3 {NATION} {DECLINE}', 'assign reg1 :l24',
         *dyn('d_hl_act_n', 94, ':l23', 800), *O.color(O.GREEN)],
        [f'eq :l21 {ACTIVE}', *dyn('d_hl_act_u', 94, ':l23', 800), *O.color(O.GREEN)],
        [f'eq :l21 {PRISON}', *dyn('d_hl_pris', 94, ':l23', 800), *O.color(AMBER)],
        [f'eq :l21 {DEAD}', *dyn('d_hl_dead', 94, ':l23', 800), *O.color(O.MUTED)],
        [f'eq :l21 {WAIT}', *dyn('d_hl_wait', 94, ':l23', 800), *O.color(O.MUTED)],
        ['assign reg1 :l24', *dyn('d_hl_idle', 94, ':l23', 800), *O.color(O.MUTED)],
    )
    vassal_st = DS.tri(
        [f'eq :l21 {ACTIVE}', 'assign reg1 :l24', *dyn('d_v_act', 670, ':l22', 850), *O.color(O.GREEN)],
        [f'eq :l21 {PRISON}', *dyn('d_v_pris', 670, ':l22', 850), *O.color(AMBER)],
        [f'eq :l21 {IDLE}', 'assign reg1 :l24', *dyn('d_v_idle', 670, ':l22', 850), *O.color(O.MUTED)],
        [*dyn('d_v_no', 670, ':l22', 850), *O.color(O.MUTED)],
    )
    return [
        'assign reg1 :l10', 'assign reg2 :l4',
        *DS.tri(['eq :l5 1', *dyn('d_heroes_fd', 94, 456, 900)],
                [*dyn('d_heroes_hd', 94, 456, 900)]),
        'assign reg1 :l15', *dyn('d_vass_hd', 540, 456, 900),
        *DS.loop(':l20', 0, ':l4',
                 'call_script dfes_fate :l0 :l20', 'assign :l21 reg0', 'assign :l24 reg2',
                 'store_mul :l22 :l20 70', 'store_sub :l22 408 :l22', 'store_sub :l23 :l22 22',
                 *dyn('v_name', 94, ':l22', 900),
                 *DS.iff(f'!eq :l21 {ACTIVE}', f'!eq :l21 {PRISON}', *O.color(O.MUTED)),
                 *hero_badge,
                 *DS.tri(['eq :l5 1', *hero_field_sub], hero_lord_sub)),
        *DS.loop(':l20', 0, 4,
                 'store_add :l25 :l4 :l20', 'call_script dfes_fate :l0 :l25', 'assign :l21 reg0', 'assign :l24 reg2',
                 'store_mul :l22 :l20 54', 'store_sub :l22 408 :l22',
                 *dyn('v_name', 540, ':l22', 900),
                 *DS.iff(f'!eq :l21 {ACTIVE}', f'!eq :l21 {PRISON}', *O.color(O.MUTED)),
                 *vassal_st),
    ]


def _build_detail(K):
    """화면 2: prsnt_dfes_detail — 통치·외교, 소속 영웅·가신, 개별 하루 보충, 순환 버튼."""
    place, dyn, keep, clear_ui, gbutton, match = (
        K['place'], K['dyn'], K['keep'], K['clear_ui'], K['gbutton'], K['match']
    )
    ld = ['presentation_set_duration 999999', 'set_fixed_point_multiplier 1000', *clear_ui(),
          f'troop_get_slot :l0 {D.S} {SEL_SLOT}', 'val_max :l0 0', f'val_min :l0 {D.N - 1}',
          *DS.base(':l0', ':l1'),
          *DS.get(':l2', ':l1', FAC), *DS.get(':l3', ':l1', STATE), *DS.get(':l4', ':l1', NH),
          *DS.get(':l5', ':l1', FIELD), *DS.get(':l6', ':l1', HIST), *DS.get(':l7', ':l1', FDAY),
          *DS.get(':l8', ':l1', ROB), *DS.get(':l9', ':l1', D.HEAL),
          'call_script dfes_alive :l0', 'assign :l10 reg0',
          'call_script dfes_terr :l0', 'assign :l11 reg0',
          *DS.iff(f'!is_between :l3 {NATION} {DECLINE}', 'assign :l11 0'),
          'call_script dfes_census', 'assign :l14 reg7', 'assign :l15 0',
          *_detail_icons(K),
          'str_store_faction_name 1 :l2', *dyn('d_title', 500, 690, 1000, O.TF_CENTER | O.TF_OUTLINE),
          *_state_branch(':l3', lambda st: [*dyn(f'st_{st}', 842, 688, 950),
                                            *(O.color(ST_COLORS[st]) if ST_COLORS[st] is not None else [])]),
          *_detail_gov_dip(K),
          *_detail_personnel(K),
          *dyn('d_heal_hd', 424, 158, 900),
          *dyn('d_heal_sub', 396, 114, 800), *O.color(O.MUTED),
          *gbutton('btn_m1', 740, 150, 0, 56, 36),
          f'create_number_box_overlay reg20 0 {HEAL_MAX + 1}', *place(778, 154), *keep(1),
          'overlay_set_val reg20 :l9',
          *gbutton('btn_p1', 880, 150, 2, 56, 36),
          *gbutton('btn_prev', 140, 22, 3, 140, 42),
          *gbutton('btn_next', 320, 22, 4, 140, 42),
          *gbutton('btn_list', 632, 22, 5, 200, 42),
          *gbutton('done', 860, 22, 6, 140, 42)]

    rn = DS.iff('key_clicked 1', f'start_presentation {SCREEN}')
    sel_base = [f'troop_get_slot :l3 {D.S} {SEL_SLOT}', 'val_max :l3 0', f'val_min :l3 {D.N - 1}',
                *DS.base(':l3', ':l4')]
    step_heal = lambda delta: [  # noqa: E731
        *sel_base, *DS.get(':l5', ':l4', D.HEAL), f'val_{delta} :l5 1',
        'val_max :l5 0', f'val_min :l5 {HEAL_MAX}', *DS.put(':l4', D.HEAL, ':l5'),
        f'troop_get_slot :l6 {D.S} {UI + 1}', *DS.iff('!eq :l6 -1', 'overlay_set_val :l6 :l5'),
    ]
    cycle = lambda delta: [  # noqa: E731
        f'troop_get_slot :l3 {D.S} {SEL_SLOT}', 'val_max :l3 0', f'val_min :l3 {D.N - 1}',
        f'val_add :l3 {delta}', f'val_mod :l3 {D.N}', f'troop_set_slot {D.S} {SEL_SLOT} :l3',
        f'start_presentation {DETAIL}',
    ]
    ev = [
        'store_trigger_param_1 :l0', 'store_trigger_param_2 :l1',
        *DS.tri(
            match(0, *step_heal('sub')),
            match(1, *sel_base, 'val_max :l1 0', f'val_min :l1 {HEAL_MAX}', *DS.put(':l4', D.HEAL, ':l1')),
            match(2, *step_heal('add')),
            match(3, *cycle(D.N - 1)),
            match(4, *cycle(1)),
            match(5, f'start_presentation {SCREEN}'),
            match(6, 'presentation_set_duration 0'),
        ),
    ]
    return ld, rn, ev


def _build_settings(K):
    """화면 3: prsnt_dfes_settings — 3그룹 설정 화면과 확인 팝업."""
    mesh, place, dyn, keep = K['mesh'], K['place'], K['dyn'], K['keep']
    ic, frame, clear_ui, gbutton, pbutton, match = (
        K['ic'], K['frame'], K['clear_ui'], K['gbutton'], K['pbutton'], K['match']
    )
    opt_idx = {k: i for i, (k, *_) in enumerate(OPTS)}
    opt_bounds = {k: (lo, hi) for k, _, lo, hi, _ in OPTS}

    px, py, pw, ph = O.POPUP
    popup_branch = [
        f'create_mesh_overlay reg20 {mesh["mesh_oso_popup"]}',
        f'position_set_x 1 {pw * 1000 // 693}', f'position_set_y 1 {ph * 1000 // 436}',
        'overlay_set_size reg20 1', *place(px, py),
        *DS.tri(['eq :l0 1', *ic('reset', 482, 484, 36, O.RED)],
                [*ic('reinforce', 482, 484, 36, AMBER)]),
        *ic('active', 244, O.POPUP_OK_Y + 9, 28, O.GREEN),
        *ic('cancel', 244, O.POPUP_CANCEL_Y + 9, 28, O.RED),
        *DS.tri(['eq :l0 1', *dyn('pop_reset', 500, O.POPUP_TEXT_Y - 12, 950, O.TF_CENTER), *O.color(O.NOTE_BAD)],
                [f'troop_get_slot reg1 {D.S} {HEAL_TMP_SLOT}',
                 *dyn('pop_heal', 500, O.POPUP_TEXT_Y - 12, 950, O.TF_CENTER), *O.color(AMBER)]),
        *pbutton('ok', O.POPUP_OK_Y, 30),
        *pbutton('cancel', O.POPUP_CANCEL_Y, 31),
    ]

    # 본문: 메시·아이콘 전부 먼저 생성
    body_meshes = [
        *frame('settings'),
        *O.card(mesh, place, 50, 594, 900, 74),
        *O.card(mesh, place, 50, 210, 440, 372), *O.rule(mesh, place, 60, 542, 420),
        *ic('swords', 66, 548, 24, O.INK),
        *O.card(mesh, place, 510, 276, 440, 306), *O.rule(mesh, place, 520, 542, 420),
        *ic('scales', 526, 548, 24, O.INK),
        *O.card(mesh, place, 510, 90, 440, 174), *O.rule(mesh, place, 520, 228, 420),
        *ic('reinforce', 526, 234, 24, O.INK),
        *ic('active', 823, 134, 20, O.INK),
        *ic('reset', 47, 31, 24, O.RED),
        *ic('map', 509, 31, 24, O.INK),
        *ic('cancel', 767, 31, 24, O.INK),
    ]

    def num_row(k, lx, y, bx, val):
        lo, hi = opt_bounds[k]
        return [*dyn(f'c_{k}', lx, y, 850), *dyn(f'r_{k}', lx, y - 20, 800), *O.color(O.MUTED),
                f'create_number_box_overlay reg20 {lo} {hi + 1}', *place(bx, y - 6),
                *keep(1 + opt_idx[k]), f'overlay_set_val reg20 {val}']

    body_controls = [
        *dyn('s_title', 500, 690, 1000, O.TF_CENTER | O.TF_OUTLINE),
        f'create_check_box_overlay reg20 {mesh["mesh_checkbox_off"]} {mesh["mesh_checkbox_on"]}',
        *place(72, 623), *keep(0), 'overlay_set_val reg20 dfes_on',
        *dyn('on', 106, 622, 950), *dyn('note', 360, 624, 850), *O.color(O.MUTED),
        *dyn('s_g1', 96, 550, 950),
        *[x for k, y, _, _ in SET_G1 for x in num_row(k, 68, y, 382, f'dfes_{k}')],
        *dyn('s_g1_note', 68, 232, 800), *O.color(O.MUTED),
        *dyn('s_g2', 556, 550, 950),
        *[x for k, y, _, _ in SET_G2 for x in num_row(k, 528, y, 842, f'dfes_{k}')],
        *dyn('s_g3', 556, 236, 950),
        *num_row('appear', 528, 190, 842, 'dfes_appear'),
        *dyn('c_heal', 528, 136, 850), *dyn('r_heal', 528, 102, 800), *O.color(AMBER),
        f'create_number_box_overlay reg20 0 {HEAL_MAX + 1}', *place(734, 130),
        *keep(1 + opt_idx['heal']), 'overlay_set_val reg20 :l1',
        *gbutton('btn_apply', 890, 126, 12, 88, 36),
        *gbutton('btn_reset', 190, 22, 13, 240, 42), *O.color(O.RED),
        *dyn('esc_back', 410, 34, 800, O.TF_CENTER), *O.color(O.MUTED),
        *gbutton('btn_back', 632, 22, 14, 200, 42),
        *gbutton('done', 860, 22, 15, 140, 42),
    ]

    ld = ['presentation_set_duration 999999', 'set_fixed_point_multiplier 1000', *clear_ui(),
          *DS.iff(f'troop_slot_eq {D.S} {HEAL_INIT_SLOT} 0',
                  f'troop_set_slot {D.S} {HEAL_TMP_SLOT} dfes_heal',
                  f'troop_set_slot {D.S} {HEAL_INIT_SLOT} 1'),
          f'troop_get_slot :l1 {D.S} {HEAL_TMP_SLOT}',
          f'troop_get_slot :l0 {D.S} {POP_SLOT}',
          *DS.tri(['gt :l0 0', *popup_branch], [*body_meshes, *body_controls])]

    rn = DS.iff('key_clicked 1',
                f'troop_get_slot :l0 {D.S} {POP_SLOT}',
                *DS.tri(['gt :l0 0', f'troop_set_slot {D.S} {POP_SLOT} 0', f'start_presentation {SETTINGS}'],
                        [f'troop_set_slot {D.S} {HEAL_INIT_SLOT} 0', f'start_presentation {SCREEN}']))

    opt_matches = []
    for i, (k, _, lo, hi, _) in enumerate(OPTS):
        if k == 'heal':
            opt_matches.append(match(1 + i, 'val_max :l1 0', f'val_min :l1 {HEAL_MAX}',
                                     f'troop_set_slot {D.S} {HEAL_TMP_SLOT} :l1'))
        else:
            opt_matches.append(match(1 + i, f'val_max :l1 {lo}', f'val_min :l1 {hi}', f'assign dfes_{k} :l1'))

    ev = [
        'store_trigger_param_1 :l0', 'store_trigger_param_2 :l1',
        *DS.tri(
            match(0, 'val_max :l1 0', 'val_min :l1 1', 'assign dfes_on :l1'),
            *opt_matches,
            match(12, f'troop_set_slot {D.S} {POP_SLOT} 2', f'start_presentation {SETTINGS}'),
            match(13, f'troop_set_slot {D.S} {POP_SLOT} 1', f'start_presentation {SETTINGS}'),
            match(14, f'troop_set_slot {D.S} {HEAL_INIT_SLOT} 0', f'start_presentation {SCREEN}'),
            match(15, f'troop_set_slot {D.S} {HEAL_INIT_SLOT} 0', 'presentation_set_duration 0'),
            match(30, f'troop_get_slot :l3 {D.S} {POP_SLOT}',
                  *DS.tri(['eq :l3 1', 'call_script dfes_reset', f'troop_set_slot {D.S} {HEAL_TMP_SLOT} dfes_heal'],
                          ['eq :l3 2', f'troop_get_slot :l4 {D.S} {HEAL_TMP_SLOT}',
                           'val_max :l4 0', f'val_min :l4 {HEAL_MAX}',
                           'assign dfes_heal :l4', 'call_script dfes_heal_all']),
                  f'troop_set_slot {D.S} {POP_SLOT} 0', f'start_presentation {SETTINGS}'),
            match(31, f'troop_set_slot {D.S} {POP_SLOT} 0', f'start_presentation {SETTINGS}'),
        ),
    ]
    return ld, rn, ev


def presentations(mesh):
    """SCREENS 순서대로 세 화면의 (load, run, event) 목록을 돌려준다."""
    K = _make_kit(mesh)
    return [_build_main(K), _build_detail(K), _build_settings(K)]


ICONS = ['crown', 'crisis', 'hourglass', 'ruin', 'prisoner', 'castle', 'swords', 'peace', 'skull', 'target', 'calendar', 'map', 'prev', 'next', 'knight', 'scales']
