"""OMCS 화면(P25): 지휘관 목록, 모집, 상세, 군사 예산. 화면 도구는 omcs_ui.presentations가 넘긴다."""
import oso_patch as O
import omcs_core as C
import omcs_cmd as M
import omcs_army as A

ELSE = C.ELSE
LIST, RECRUIT, DETAIL, BUDGET = 'prsnt_omcs_list', 'prsnt_omcs_recruit', 'prsnt_omcs_detail', 'prsnt_omcs_budget'
NEW_PRSNT = [LIST, RECRUIT, DETAIL, BUDGET]
UL, UR, UD, UB = 1100, 1140, 1180, 1220        # 화면 슬롯(oso_store_1)
CF_RECRUIT, CF_RETIRE, CF_IN, CF_OUT = 21, 22, 23, 24
PORTRAIT = 'tab_troop_note_mesh'
DETAIL_BTN = [('rank', '계급 관리'), ('equip', '지휘관 장비'), ('army', '군대 상세'), ('order', '군사 명령'), ('lord', '영주 신분'), ('loyal', '충성도 정보'), ('retire', '퇴역'), ('list', '목록으로')]
RC_WHY = {1: '지금은 모집할 수 없습니다.', 2: '유지비 부족으로 시설 효과가 멈춰 모집할 수 없습니다.', 3: '군사 본부 등급이 모자랍니다.', 4: '빈 자리가 없습니다 (지휘관 60명이 한도).', 5: '군사 예산이 모자랍니다 (군사 예산에서 배정).', 6: '모집은 요새에서만 할 수 있습니다.',
          7: '함께 편성할 병력이 없습니다.', 8: '군사 예산이 지휘관과 병력 비용보다 모자랍니다.'}
RT_WHY = {1: '퇴역은 요새에서만 처리합니다.', 2: '포로인 지휘관은 퇴역할 수 없습니다.', 3: '군대를 먼저 해산해야 합니다.', 4: '영주를 먼저 해임해야 합니다.', 5: '없는 지휘관입니다.'}
TEXTS = [
    ('ls_title', '지휘관 관리'), ('ls_q', '검색:'), ('ls_clear', '지우기'), ('ls_n', '지휘관 {reg1}명 ({reg2}/{reg3}쪽)'), ('ls_rank', '계급: {s1}'), ('ls_state', '상태: {s1}'), ('ls_sort', '정렬: {s1}'), ('ls_next', '바꾸기'),
    ('ls_row', '{s1} ({s2}), {s4}, 병력 {reg1}, 충성도 {reg2}'), ('ls_none', '조건에 맞는 지휘관이 없습니다.'), ('ls_recruit', '모집'), ('ls_back', '지휘 본부로'), ('ls_hint', '지휘관을 누르면 상세 화면이 열립니다.'), ('ls_all', '전체'),
    *[(f'lst_{i}', s) for i, s in enumerate(M.STATES)], *[(f'lso_{i}', s) for i, s in enumerate(M.SORTS)],
    ('rc_title', '지휘관 모집'), ('rc_row', '{s1}: {reg1} 디나르'), ('rc_free', '빈 자리 {reg1}/{reg2}'), ('rc_d1', '기본 병력 {reg1}명, 증원 한도 {reg2}명'), ('rc_d2', '정예 비율 {reg1}%, 시작 레벨 {reg2}'), ('rc_d3', '주급 {reg1} 디나르'),
    ('rc_d4', '장비 값 상한 {reg1} 디나르'), ('rc_d4n', '장비 값 상한 없음'), ('rc_d5', '군사 본부 {reg1}등급 필요'), ('rc_name', '이름:'), ('rc_sex', '성별: {s1}'), ('rc_m', '남성'), ('rc_f', '여성'), ('rc_r1', '이름 다시 뽑기'), ('rc_r2', '얼굴 다시 뽑기'),
    ('rc_go', '모집'), ('rc_back', '목록으로'), ('rc_ready', '모집할 수 있습니다.'), ('rc_cf', '{s1}: {s2}(으)로 모집합니다.^군사 예산 {reg1} -> {reg2} 디나르 (병력은 따로 편성)'), ('rc_cfa', '{s1}: {s2}(으)로 모집하고 군대를 편성합니다.^주둔군에서 {reg3}명, 모집 {reg4}명^군사 예산 {reg1} -> {reg2} 디나르'),
    ('rc_army', '군대: {s1}'), ('rc_a0', '나중에 편성'), ('rc_a1', '함께 편성'), ('rc_acost', '목표 {reg1}명, 주둔군 {reg2}, 모집 {reg3}, 비용 {reg4}'), ('rc_aset', '편성 설정'), ('rc_bad', '모집하지 못했습니다. 다시 확인하십시오.'), ('nm_bad', '쓸 수 없는 이름입니다.'),
    *[(f'rcw_{k}', v) for k, v in RC_WHY.items()], *[(f'rtw_{k}', v) for k, v in RT_WHY.items()],
    ('dt_title', '지휘관 상세 정보'), ('dt_rank', '계급: {s2}'), ('dt_state', '상태: {s4}'), ('dt_loyal', '충성도: {reg1} ({s1})'), ('dt_lv', '레벨 {reg1}, 복무 {reg2}일'), ('dt_attr', '근력 {reg1}, 민첩 {reg2}, 지력 {reg3}, 매력 {reg4}'), ('dt_prof1', '한손 무기 {reg1}, 양손 무기 {reg2}, 장병기 {reg3}, 활 {reg4}'), ('dt_prof2', '쇠뇌 {reg5}, 투척 무기 {reg6}, 화기 {reg7}'),
    ('dt_sk', '지도력 {reg1}, 전술 {reg2}, 훈련 {reg3}, 길찾기 {reg4}, 공성 {reg5}'), ('dt_exp', '지휘 경험 {reg1}, 승리 {reg2}회, 공성 {reg3}회'), ('dt_wage', '주급 {reg1} 디나르, 모집 비용 {reg2} 디나르'), ('dt_army', '지휘 군대: 병력 {reg1}명'), ('dt_noarmy', '지휘 군대: 없음'),
    ('dt_prev', '이전'), ('dt_nextc', '다음'), ('dt_page', '{reg1}/{reg2}'), ('dt_soon', '{s0}: 아직 열리지 않은 화면입니다.'), ('dt_cf', '{s1}: 퇴역합니다. 모집 비용은 돌려받지 않습니다.^장비 {reg1}개는 창고로 가고, 자리가 없는 {reg2}개는 사라집니다.'),
    ('dt_where', '포로로 잡힌 곳: {s1}'),
    *[(f'lo_{i}', s) for i, s in enumerate(['이탈 위험', '불안정', '보통', '충성', '절대 충성'])], *[(f'db_{k}', v) for k, v in DETAIL_BTN],
    ('bg_title', '군사 예산'), ('bg_now', '군사 예산 {reg1} 디나르'), ('bg_week', '이번 주: 순배정 {reg1}, 모집과 병력 {reg2}, 유지비 {reg3}, 주급 {reg4}'), ('bg_last', '지난주: 순배정 {reg1}, 모집과 병력 {reg2}, 유지비 {reg3}, 주급 {reg4}'), ('bg_up', '예상 군대 유지비 {reg1} 디나르 (군대 {reg2}개)'), ('bg_total', '한 주 예상 지출 {reg1} 디나르 (하루 {reg2})'), ('bg_dur', '유지할 수 있는 기간: {reg1}주'), ('bg_dur_inf', '유지할 수 있는 기간: 지출 없음'), ('bg_short', '다음 정산에 군사 예산이 모자랍니다'), ('bg_fac', '시설 유지비 {reg1} 디나르는 기사단 자금에서 냅니다.'), ('bg_det', '군대별 보기'), ('bg_wage', '예상 주급 합계 {reg1} 디나르 (지휘관 {reg2}명, 숙소 할인 포함)'), ('bg_in', '배정'), ('bg_out', '회수'),
    ('bg_note', '정산은 7일마다 시설 유지비 다음에 하고, 높은 계급부터 냅니다.'),
    ('bg_cf1', '기사단 자금에서 {reg1} 디나르를 군사 예산에 배정합니다.^기사단 자금 {reg2} -> {reg3} 디나르'), ('bg_cf2', '군사 예산에서 {reg1} 디나르를 기사단 자금으로 회수합니다.^군사 예산 {reg2} -> {reg3} 디나르'), ('bg_zero', '옮길 금액이 없습니다.')]
O.TEXT_OF.update({f'omcs_{k}': v for k, v in TEXTS})
SMALL = ['position_set_x 1 800', 'position_set_y 1 800', 'overlay_set_size reg20 1']
RED = 'overlay_set_color reg20 %d' % 0xAA2200


def presentations(mesh, place, text, keep, sk, hq):
    reset, _, tbutton, gbutton, panel, on, ptext = O.ui_kit(mesh, text, place, keep)
    row, num, on_num = O.ui_ext(mesh, text, place, keep)
    ok_s, cancel_s = O.CONFIRM_SLOTS
    head = ['presentation_set_duration 999999', 'set_fixed_point_multiplier 1000', 'call_script omcs_avail', 'try_begin', '!eq reg0 0', 'presentation_set_duration 0', 'end_try', 'call_script omcs_validate']

    def names(reg, s, pre, n):
        return [x for i in range(n) for x in ('try_begin', f'eq {reg} {i}', f'str_store_string {s} qstr_oso_{pre}{i}', 'end_try')]

    def box(x, y, w, slot):
        return ['create_simple_text_box_overlay reg20', f'position_set_x 1 {w}', 'position_set_y 1 1050', 'overlay_set_size reg20 1', *place(x, y + 1), *keep(slot)]

    def portrait(trp, x, y, size):
        return [f'create_mesh_overlay_with_tableau_material reg20 -1 {PORTRAIT} {trp}', f'position_set_x 1 {size}', f'position_set_y 1 {size}', 'overlay_set_size reg20 1', *place(x, y)]

    def cell(s3, k, reg, base):
        return [f'store_add :l90 {base} {k}', f'troop_get_slot {reg} {s3} :l90']
    out = {}
    esc = lambda me, back: ['try_begin', 'key_clicked 1', 'try_begin', 'gt oso_confirm 0', 'assign oso_confirm 0', f'start_presentation {me}', ELSE, f'start_presentation {back}', 'end_try', 'end_try']  # noqa: E731

    # ---- 목록
    R = M.LIST_ROWS
    ld = [*head, *reset([UL + k for k in range(R + 12)]), 'call_script omcs_list', 'assign :l0 reg0', f'store_add :l1 :l0 {R - 1}', f'val_div :l1 {R}', 'val_max :l1 1', 'val_clamp omcs_ls_page 0 :l1',
          *O.frame(mesh, place, 'cmd', foot=True), *O.card(mesh, place, 50, 588, 900, 84), *O.list_well(mesh, place, 'l', 545, R, 38),
          *text('omcs_ls_title', 500, 690, O.TF_CENTER | O.TF_OUTLINE),
          *text('omcs_ls_q', 64, 638), *box(126, 638, 210, UL + R), 'str_clear 1', 'try_begin', 'eq omcs_ls_q 1', f'str_store_troop_name_plural 1 {M.QTRP}', 'end_try', 'overlay_set_text reg20 1',
          *tbutton('omcs_ls_clear', 350, 638, UL + R + 1, 96), 'assign reg1 :l0', 'store_add reg2 omcs_ls_page 1', 'assign reg3 :l1', *text('omcs_ls_n', 720, 638),
          'str_store_string 1 qstr_oso_omcs_ls_all', 'try_begin', 'gt omcs_ls_rank 0', 'store_sub :l2 omcs_ls_rank 1', *names(':l2', 1, 'rank_', len(C.RANKS)), 'end_try', *text('omcs_ls_rank', 64, 598), *tbutton('omcs_ls_next', 240, 598, UL + R + 2, 96),
          *names('omcs_ls_state', 1, 'omcs_lst_', len(M.STATES)), *text('omcs_ls_state', 364, 598), *tbutton('omcs_ls_next', 544, 598, UL + R + 3, 96),
          *names('omcs_ls_sort', 1, 'omcs_lso_', len(M.SORTS)), *text('omcs_ls_sort', 668, 598), *tbutton('omcs_ls_next', 844, 598, UL + R + 4, 96),
          'try_begin', 'eq :l0 0', *text('omcs_ls_none', 500, 360, O.TF_CENTER), *O.color(O.WELL_TEXT), 'end_try', f'store_mul :l3 omcs_ls_page {R}']
    for r in range(R):
        ld += ['try_begin', f'store_add :l4 :l3 {r}', '!ge :l4 :l0', f'val_add :l4 {M.LS_AT}', f'troop_get_slot :l5 {C.S3} :l4', 'call_script omcs_army_ok :l5', 'assign :l6 0', 'try_begin', 'eq reg0 1', 'party_get_num_companions :l6 reg1', 'val_sub :l6 1', 'end_try',
               'call_script omcs_names :l5', *C.addr(':l7', ':l5', C.CB, C.CW), *C.fget('reg2', C.S1, ':l7', M.C_LOYAL), 'assign reg1 :l6', *row('omcs_ls_row', 'l', 545 - 38 * r, UL + r, ['eq :l5 omcs_sel', 'eq 0 1']), 'end_try']
    ld += ['try_begin', 'gt omcs_ls_page 0', *tbutton('gs_prev', 365, 126, UL + R + 5, 92), 'end_try', 'store_sub :l8 :l1 1', 'try_begin', '!ge omcs_ls_page :l8', *tbutton('gs_next', 543, 126, UL + R + 6, 92), 'end_try',
           'try_begin', 'gt :l0 0', *text('omcs_ls_hint', O.NOTE_X, 88), *O.size(850), *O.color(O.MUTED), 'end_try',
           'try_begin', 'eq omcs_remote 0', *O.icon(mesh, place, 'recruit', 222, 27, 36), *gbutton('omcs_ls_recruit', 340, 24, UL + R + 7, 170, 42), 'end_try', *gbutton('omcs_ls_back', 660, 24, UL + R + 8, 185, 42)]
    me = f'start_presentation {LIST}'
    cyc = lambda v, n: [f'val_add {v} 1', f'val_mod {v} {n}', 'assign omcs_ls_page 0', me]  # noqa: E731
    ev = ['store_trigger_param_1 :l0', 'assign :l9 0',
          # 글자 상자는 화면이 열려 있는 동안 s0으로 글자를 준다
          *on(UL + R, ['!eq :l2 -1', 'assign omcs_ls_q 0', 'try_begin', '!str_is_empty 0', 'assign omcs_ls_q 1', f'troop_set_plural_name {M.QTRP} 0', 'end_try', 'assign omcs_ls_page 0', 'assign :l9 1', me]),
          *on(UL + R + 1, ['assign omcs_ls_q 0', 'assign omcs_ls_page 0', me]),
          *on(UL + R + 2, cyc('omcs_ls_rank', len(C.RANKS) + 1)), *on(UL + R + 3, cyc('omcs_ls_state', len(M.STATES))), *on(UL + R + 4, cyc('omcs_ls_sort', len(M.SORTS))),
          *on(UL + R + 5, ['val_sub omcs_ls_page 1', me]), *on(UL + R + 6, ['val_add omcs_ls_page 1', me]),
          *[x for r in range(R) for x in on(UL + r, ['!eq :l2 -1', f'store_mul :l3 omcs_ls_page {R}', f'val_add :l3 {r + M.LS_AT}', f'troop_get_slot omcs_sel {C.S3} :l3', 'assign oso_confirm 0', f'start_presentation {DETAIL}'])],
          *on(UL + R + 7, ['assign oso_confirm 0', 'call_script omcs_rc_open', f'start_presentation {RECRUIT}']), *on(UL + R + 8, [f'start_presentation {hq}'])]
    out[LIST] = (ld, ['try_begin', 'key_clicked 1', f'start_presentation {hq}', 'end_try'], ev)

    # ---- 모집
    me = f'start_presentation {RECRUIT}'
    val = lambda reg, f: [x for i in range(len(C.RANKS)) for x in ('try_begin', f'eq omcs_rc_rank {i}', f'assign {reg} omcs_c_r{i}_{f}', 'end_try')]  # noqa: E731
    rc_x = 50 + (434 - O.ROW_WIDTHS['s']) // 2      # DSN-35(추가 작업 D): 계급 목록의 바탕은 아래 설명 상자와 같은 좌우 끝(50~484), 줄(메시 폭 355 고정)은 그 가운데(왼쪽 끝 89)
    ld = [*head, *reset([UR + k for k in range(14)] + [ok_s, cancel_s]), 'call_script omcs_rc_prep',
          *O.frame(mesh, place, 'recruit', foot=True), *text('omcs_rc_title', 500, 690, O.TF_CENTER | O.TF_OUTLINE), 'assign reg1 omcs_budget', *text('omcs_bg_now', 60, 646),
          'call_script omcs_rc_find omcs_rc_rank', f'assign reg2 {C.N_CMD}', *text('omcs_rc_free', 560, 646),
          'try_begin', 'eq oso_confirm 0',
          *O.card(mesh, place, 50, 182, 434, 230), *O.card(mesh, place, 500, 152, 450, 474), *O.list_well(mesh, place, 's', 588, len(C.RANKS), 40, x=50 + O.WELL_PAD[0], w=434 - O.WELL_PAD[0] - O.WELL_PAD[1]),
          *[x for i in range(len(C.RANKS)) for x in (f'str_store_string 1 qstr_oso_rank_{i}', f'assign reg1 omcs_c_r{i}_cost', 'try_begin', 'eq oso_ch_mfree 1', 'assign reg1 0', 'end_try', *row('omcs_rc_row', 's', 588 - 40 * i, UR + i, [f'eq omcs_rc_rank {i}'], rc_x))],
          *val('reg1', 'base'), *val(':l1', 'extra'), 'val_mul :l1 reg1', 'store_div reg2 :l1 100', *text('omcs_rc_d1', 62, 384), *val('reg1', 'elite'), *val('reg2', 'level'), *text('omcs_rc_d2', 62, 356),
          'call_script omcs_rank_wage omcs_rc_rank', 'assign reg1 reg0', *text('omcs_rc_d3', 62, 328), *val('reg1', 'equip'), 'try_begin', 'gt reg1 0', *text('omcs_rc_d4', 62, 300), ELSE, *text('omcs_rc_d4n', 62, 300), 'end_try',
          'store_add reg1 omcs_rc_rank 1', *text('omcs_rc_d5', 62, 272),
          'str_store_string 1 qstr_oso_omcs_rc_a0', 'try_begin', f'troop_slot_eq {C.S3} {A.D_WITH} 1', 'str_store_string 1 qstr_oso_omcs_rc_a1', 'end_try', *text('omcs_rc_army', 62, 234), *tbutton('omcs_ls_next', 256, 234, UR + 12, 92), *tbutton('omcs_rc_aset', 356, 234, UR + 13, 120),
          'try_begin', f'troop_slot_eq {C.S3} {A.D_WITH} 1', 'call_script omcs_plan -1 1 0', *[f'troop_get_slot reg{j} {C.S3} {k}' for j, k in enumerate((A.D_T, A.SUM_G, A.SUM_R, A.SUM_C), 1)], *text('omcs_rc_acost', 62, 196), 'end_try',
          'try_begin', 'ge omcs_rc_slot 0', f'store_add :l2 {C.C0} omcs_rc_slot',
          *O.icon(mesh, place, 'rename', 514, 500, 30), *O.icon(mesh, place, 'reset', 732, 500, 30),
          *text('omcs_rc_name', 516, 590), *box(576, 590, 230, UR + 5), 'str_store_troop_name 1 :l2', 'overlay_set_text reg20 1',
          'str_store_string 1 qstr_oso_omcs_rc_m', 'try_begin', 'eq omcs_rc_sex 1', 'str_store_string 1 qstr_oso_omcs_rc_f', 'end_try', *text('omcs_rc_sex', 516, 548), *tbutton('omcs_ls_next', 710, 548, UR + 6, 96),      # DSN-35: 오른쪽 끝을 이름 입력칸(576 + 230)에 맞춘다
          *tbutton('omcs_rc_r1', 542, 502, UR + 7, 176), *tbutton('omcs_rc_r2', 760, 502, UR + 8, 176), *portrait(':l2', 560, 166, 940), 'end_try',
          'call_script omcs_rc_army', 'try_begin', 'eq reg0 0', *O.icon(mesh, place, 'recruit', 222, 27, 36), *text('omcs_rc_ready', O.NOTE_X, 102), *O.size(880), *keep(UR + 11), *gbutton('omcs_rc_go', 340, 24, UR + 9, 170, 42), ELSE, 'assign :l3 reg0',
          *[x for k in RC_WHY for x in ('try_begin', f'eq :l3 {k}', *text(f'omcs_rcw_{k}', O.NOTE_X, 102), *O.size(880), *keep(UR + 11), RED, 'end_try')], 'end_try', *gbutton('omcs_rc_back', 660, 24, UR + 10, 170, 42),
          ELSE, f'eq oso_confirm {CF_RECRUIT}', f'store_add :l2 {C.C0} omcs_rc_slot', *names('omcs_rc_rank', 2, 'rank_', len(C.RANKS)), 'str_store_troop_name 1 :l2', 'call_script omcs_rc_army', 'assign :l4 reg1', 'assign reg1 omcs_budget', 'store_sub reg2 omcs_budget :l4', f'troop_get_slot reg3 {C.S3} {A.SUM_G}', f'troop_get_slot reg4 {C.S3} {A.SUM_R}',
          *panel(['try_begin', f'troop_slot_eq {C.S3} {A.D_WITH} 1', *ptext('omcs_rc_cfa'), ELSE, *ptext('omcs_rc_cf'), 'end_try']), 'end_try']
    ev = ['store_trigger_param_1 :l0', 'try_begin', 'eq oso_confirm 0', *[x for i in range(len(C.RANKS)) for x in on(UR + i, [f'assign omcs_rc_rank {i}', 'call_script omcs_draft_new -1 omcs_rc_rank', me])],
          *on(UR + 12, ['!eq :l2 -1', f'troop_get_slot :l3 {C.S3} {A.D_WITH}', 'store_sub :l3 1 :l3', 'val_clamp :l3 0 2', f'troop_set_slot {C.S3} {A.D_WITH} :l3', me]), *on(UR + 13, ['!eq :l2 -1', 'ge omcs_rc_slot 0', 'start_presentation prsnt_omcs_compose']),
          *on(UR + 5, ['!eq :l2 -1', 'ge omcs_rc_slot 0', 'call_script omcs_rename omcs_rc_slot', f'store_add :l3 {C.C0} omcs_rc_slot', 'str_store_troop_name 1 :l3', f'troop_get_slot :l4 {O.STORE} {UR + 11}',
                       'try_begin', 'eq reg0 1', 'assign omcs_rc_name -1', ELSE, 'overlay_set_text :l4 qstr_oso_omcs_nm_bad', 'end_try', f'troop_get_slot :l5 {O.STORE} {UR + 5}', 'overlay_set_text :l5 1']),
          *on(UR + 6, ['store_sub omcs_rc_sex 1 omcs_rc_sex', 'val_clamp omcs_rc_sex 0 2', 'call_script omcs_rc_roll 3', me]), *on(UR + 7, ['call_script omcs_rc_roll 1', me]), *on(UR + 8, ['call_script omcs_rc_roll 2', me]),
          *on(UR + 9, ['!eq :l2 -1', 'call_script omcs_rc_army', 'try_begin', 'eq reg0 0', f'assign oso_confirm {CF_RECRUIT}', 'end_try', me]), *on(UR + 10, [f'start_presentation {LIST}']),
          ELSE, *on(ok_s, ['assign oso_confirm 0', 'call_script omcs_recruit_all', 'try_begin', 'eq reg0 1', f'start_presentation {DETAIL}', ELSE, f'display_message qstr_oso_omcs_rc_bad {O.NOTE_BAD}', me, 'end_try']), *on(cancel_s, ['assign oso_confirm 0', me]), 'end_try']
    out[RECRUIT] = (ld, esc(RECRUIT, LIST), ev)

    # ---- 상세
    me = f'start_presentation {DETAIL}'; i_ = 'omcs_sel'
    skill = lambda k: sk[M.SKILLS[k][0]]  # noqa: E731
    # 수정 지시서 7 DSN-51: 2·3열의 아이콘이 앞 열 버튼보다 자기 버튼에 가깝게. 묶음을 왼쪽으로 10(아이콘 x 372 -> 362, 구역 끝 360 밖), 열 간격 193 -> 200, 아이콘~버튼 31 -> 27(DBO).
    # 상자로 잰 틈: 자기 버튼 3.2(앞 7.2), 앞 열 버튼 13(앞 2). 버튼 폭 160과 3열 버튼의 오른쪽 끝 949는 그대로
    DBX, DBP, DBW, DBO = 362, 200, 160, 27      # DSN-07: 버튼 묶음(아이콘 왼쪽 끝 x, 열 간격, 버튼 폭, 아이콘 왼쪽 끝에서 버튼 왼쪽 끝까지). 알림 구역(x 20~360) 오른쪽
    d_icons = {'rank': 'promote', 'equip': 'equip', 'army': 'army', 'order': 'order', 'lord': 'lord', 'loyal': 'loyal'}
    ld = [*head, *reset([UD + k for k in range(16)] + [ok_s, cancel_s]), f'val_clamp {i_} 0 {C.N_CMD}', *C.addr(':l1', i_, C.CB, C.CW), f'store_add :l2 {C.C0} {i_}', *cell(C.S1, C.C_STATE, ':l3', ':l1'),
          'try_begin', '!gt :l3 0', f'start_presentation {LIST}', 'end_try',
          *O.frame(mesh, place, 'cmd', foot=True), *text('omcs_dt_title', 500, 690, O.TF_CENTER | O.TF_OUTLINE),
          'try_begin', 'eq oso_confirm 0', 'gt :l3 0',
          *O.card(mesh, place, 50, 526, 530, 142), *O.card(mesh, place, 50, 302, 530, 216), *O.card(mesh, place, 50, 230, 530, 64), *O.card(mesh, place, 600, 230, 350, 396),
          *[x for k, (b, _) in enumerate(DETAIL_BTN[:6]) for x in O.icon(mesh, place, d_icons[b], DBX + DBP * (k % 3), 183 - 48 * (k // 3), 34)],
          *O.icon(mesh, place, 'remove', 57, 27, 36, O.RED),      # DSN-33: 퇴역(위험 버튼)의 아이콘은 붉은색
          *text('omcs_rc_name', 66, 636), 'str_store_troop_name 1 :l2', 'try_begin', 'eq omcs_remote 0', *box(134, 636, 230, UD + 8), 'str_store_troop_name 1 :l2', 'overlay_set_text reg20 1', ELSE, 'str_store_string_reg 5 1', 'create_text_overlay reg20 5 0', *place(134, 636), 'end_try',
          f'call_script omcs_names {i_}', *text('omcs_dt_rank', 66, 602), *text('omcs_dt_state', 66, 568),
          *cell(C.S1, M.C_LOYAL, 'reg1', ':l1'), 'assign :l4 0', *[x for k, v in ((1, 30), (2, 50), (3, 75), (4, 90)) for x in ('try_begin', f'ge reg1 {v}', f'assign :l4 {k}', 'end_try')], *names(':l4', 1, 'omcs_lo_', 5), *text('omcs_dt_loyal', 66, 534),
          'store_character_level reg1 :l2', 'store_current_day :l5', *cell(C.S1, M.C_DAY, ':l6', ':l1'), 'store_sub reg2 :l5 :l6', *text('omcs_dt_lv', 66, 488),
          *[f'store_attribute_level reg{a + 1} :l2 {a}' for a in range(4)], *text('omcs_dt_attr', 66, 458), *[f'store_skill_level reg{k + 1} {skill(k)} :l2' for k in range(5)], *text('omcs_dt_sk', 66, 428),
          *[f'store_proficiency_level reg{p + 1} :l2 {p}' for p in range(M.N_PROF)], *text('omcs_dt_prof1', 66, 398), *text('omcs_dt_prof2', 66, 368),   # 숙련 7종(2026-12-02 사용자 지시)
          *cell(C.S1, M.C_EXP, 'reg1', ':l1'), *cell(C.S1, M.C_WIN, 'reg2', ':l1'), *cell(C.S1, M.C_SIEGE, 'reg3', ':l1'), *text('omcs_dt_exp', 66, 338),
          f'call_script omcs_wage {i_}', 'assign reg1 reg0', *cell(C.S1, M.C_COST, 'reg2', ':l1'), *text('omcs_dt_wage', 66, 308),
          f'call_script omcs_army_ok {i_}', 'try_begin', 'eq reg0 1', 'party_get_num_companions :l7 reg1', 'val_sub :l7 1', 'assign reg1 :l7', *text('omcs_dt_army', 66, 264), ELSE, *text('omcs_dt_noarmy', 66, 264), 'end_try',
          'troop_get_slot :l8 :l2 8', 'try_begin', f'eq :l3 {C.CS_PRISONER}', 'gt :l8 0', 'party_is_active :l8', 'str_store_party_name 1 :l8', *text('omcs_dt_where', 66, 234), 'end_try',
          *portrait(':l2', 625, 266, 940),
          *[x for k, (b, _) in enumerate(DETAIL_BTN[:6]) for x in gbutton(f'omcs_db_{b}', DBX + DBO + DBW // 2 + DBP * (k % 3), 180 - 48 * (k // 3), UD + k, DBW, 40)],
          *gbutton('omcs_db_retire', 175, 24, UD + 6, 170, 42), *O.color(0xA01818),
          *gbutton('omcs_db_list', 845, 24, UD + 7, 170, 42),
          # 목록 순서로 앞뒤 지휘관
          'call_script omcs_list', 'assign :l9 reg0', 'assign :l10 -1', f'try_for_range :l11 0 :l9', f'store_add :l12 :l11 {M.LS_AT}', f'troop_slot_eq {C.S3} :l12 {i_}', 'assign :l10 :l11', 'end_try',
          'try_begin', 'ge :l10 0', 'store_add reg1 :l10 1', 'assign reg2 :l9', *text('omcs_dt_page', 775, 640, O.TF_CENTER), 'try_begin', 'gt :l10 0', *tbutton('omcs_dt_prev', 606, 640, UD + 9, 96), 'end_try', 'store_sub :l13 :l9 1', 'try_begin', '!ge :l10 :l13', *tbutton('omcs_dt_nextc', 848, 640, UD + 10, 96), 'end_try', 'end_try',
          'str_clear 1', 'create_text_overlay reg20 1 0', *place(O.NOTE_X, 86), *O.size(880), *keep(UD + 11),
          ELSE, f'eq oso_confirm {CF_RETIRE}', f'call_script omcs_retire_check {i_}', 'val_sub reg1 reg2', 'str_store_troop_name 1 :l2', *panel(ptext('omcs_dt_cf')), 'end_try']
    step = lambda d: ['!eq :l2 -1', 'call_script omcs_list', 'assign :l9 reg0', 'assign :l10 -1', 'try_for_range :l11 0 :l9', f'store_add :l12 :l11 {M.LS_AT}', f'troop_slot_eq {C.S3} :l12 {i_}', 'assign :l10 :l11', 'end_try',  # noqa: E731
                      'ge :l10 0', f'val_add :l10 {d}', 'is_between :l10 0 :l9', f'store_add :l12 :l10 {M.LS_AT}', f'troop_get_slot {i_} {C.S3} :l12', me]
    ev = ['store_trigger_param_1 :l0', f'troop_get_slot :l5 {O.STORE} {UD + 11}', 'try_begin', 'eq oso_confirm 0',
          *on(UD + 8, ['!eq :l2 -1', f'call_script omcs_rename {i_}', f'store_add :l3 {C.C0} {i_}', 'str_store_troop_name 1 :l3', 'str_clear 2', 'try_begin', 'eq reg0 0', 'str_store_string 2 qstr_oso_omcs_nm_bad', 'end_try', 'overlay_set_text :l5 2',
                       f'troop_get_slot :l4 {O.STORE} {UD + 8}', 'overlay_set_text :l4 1']),
          *on(UD + 9, step(-1)), *on(UD + 10, step(1))]
    for k, (b, _) in enumerate(DETAIL_BTN):
        if b == 'list':
            act = [f'start_presentation {LIST}']
        elif b == 'retire':
            act = [f'call_script omcs_retire_check {i_}', 'assign :l6 reg0', 'try_begin', 'eq :l6 0', f'assign oso_confirm {CF_RETIRE}', me, ELSE, *[x for w in RT_WHY for x in ('try_begin', f'eq :l6 {w}', f'str_store_string 0 qstr_oso_omcs_rtw_{w}', 'end_try')], 'overlay_set_text :l5 0', 'end_try']
        elif b == 'army':      # 군대가 있으면 군대 상세, 없으면 새 편성
            act = [f'call_script omcs_army_ok {i_}', 'try_begin', 'eq reg0 1', 'assign omcs_cp_back 0', 'start_presentation prsnt_omcs_army',
                   ELSE, '!eq omcs_remote 0', 'overlay_set_text :l5 qstr_oso_omcs_nw_1', ELSE, f'call_script omcs_draft_load {i_}', 'start_presentation prsnt_omcs_compose', 'end_try']
        elif b == 'order':
            act = [f'call_script omcs_army_ok {i_}', 'try_begin', 'eq reg0 1', 'assign omcs_cp_back 0', 'start_presentation prsnt_omcs_orders', ELSE, 'overlay_set_text :l5 qstr_oso_omcs_ow_1', 'end_try']
        elif b == 'lord':
            act = ['!eq :l2 -1', 'assign omcs_ld_back 1', 'assign omcs_ld_sel -1', 'assign omcs_ld_page 0', 'assign oso_confirm 0', 'start_presentation prsnt_omcs_lord']
        elif b in ('rank', 'loyal'):
            act = ['!eq :l2 -1', 'assign oso_confirm 0', f'start_presentation prsnt_omcs_{b}']
        elif b == 'equip':
            act = ['!eq :l2 -1', 'assign omcs_gr_src 0', f'call_script omcs_gear_sel {i_} 0', 'start_presentation prsnt_omcs_gear']
        else:
            act = [f'str_store_string 0 qstr_oso_omcs_db_{b}', 'str_store_string 0 qstr_oso_omcs_dt_soon', 'overlay_set_text :l5 0']
        ev += on(UD + k, act)
    ev += [ELSE, *on(ok_s, ['assign oso_confirm 0', f'call_script omcs_retire {i_}', f'start_presentation {LIST}']), *on(cancel_s, ['assign oso_confirm 0', me]), 'end_try']
    out[DETAIL] = (ld, esc(DETAIL, LIST), ev)

    # ---- 군사 예산
    me = f'start_presentation {BUDGET}'; am = O.AMOUNTS
    ld = [*head, *reset([UB + k for k in range(13)] + [ok_s, cancel_s]),
          *O.frame(mesh, place, 'budget', foot=True), *text('omcs_bg_title', 500, 690, O.TF_CENTER | O.TF_OUTLINE),
          'try_begin', 'eq oso_confirm 0',
          *O.card(mesh, place, 50, 610, 435, 58), *O.card(mesh, place, 515, 610, 435, 58),
          *O.card(mesh, place, 50, 526, 900, 74), *O.card(mesh, place, 50, 354, 900, 162),
          *O.card(mesh, place, 50, 200, 900, 144), *O.rule(mesh, place, 774, 212, 2, 120),
          *O.icon(mesh, place, 'save', 64, 291, 30), *O.icon(mesh, place, 'load', 64, 229, 30), *O.icon(mesh, place, 'army', 214, 27, 36),
          'assign reg1 omcs_budget', *text('omcs_bg_now', 66, 628), 'assign reg1 oso_funds', *text('omcs_funds', 531, 628),
          'assign reg1 omcs_wk_in', 'assign reg2 omcs_wk_out', 'assign reg3 omcs_wk_up', 'assign reg4 omcs_wk_pay', *text('omcs_bg_week', 66, 566), 'assign reg1 omcs_lw_in', 'assign reg2 omcs_lw_out', 'assign reg3 omcs_lw_up', 'assign reg4 omcs_lw_pay', *text('omcs_bg_last', 66, 534),
          'call_script omcs_week_cost', 'assign :l1 reg0', 'assign :l2 reg1', 'assign :l3 reg2', 'assign :l4 reg3', 'assign reg1 :l2', 'assign reg2 :l4', *text('omcs_bg_up', 66, 482), 'assign reg1 :l1', 'assign reg2 :l3', *text('omcs_bg_wage', 66, 452),
          'store_add :l5 :l1 :l2', 'assign reg1 :l5', 'store_div reg2 :l5 7', *text('omcs_bg_total', 66, 422), 'try_begin', 'gt :l5 0', 'store_div reg1 omcs_budget :l5', *text('omcs_bg_dur', 66, 392), 'try_begin', 'gt :l5 omcs_budget', *text('omcs_bg_short', 520, 392), RED, 'end_try', ELSE, *text('omcs_bg_dur_inf', 66, 392), 'end_try',
          'call_script oso_upkeep', 'assign reg1 reg0', *text('omcs_bg_fac', 66, 362), *text('omcs_bg_note', O.NOTE_X, 130), *keep(UB + 12), *O.size(880), *O.color(O.MUTED),
          *text('omcs_bg_in', 93, 294), *[x for i, a in enumerate(am) for x in tbutton(f'amt_{a}', 154 + 150 * i, 294, UB + i, 134)], *tbutton('fn_all', 804, 294, UB + 4, 120),
          *text('omcs_bg_out', 93, 232), *[x for i, a in enumerate(am) for x in tbutton(f'amt_{a}', 154 + 150 * i, 232, UB + 5 + i, 134)], *tbutton('fn_all', 804, 232, UB + 9, 120), *O.color(0xA01818),
          *gbutton('omcs_bg_det', 340, 24, UB + 11, 185, 42), *gbutton('omcs_ls_back', 660, 24, UB + 10, 185, 42)]
    for c, f, q, to, cap in ((CF_IN, 'oso_funds', 'omcs_bg_cf1', 'omcs_budget', 'omcs_bg_cap'), (CF_OUT, 'omcs_budget', 'omcs_bg_cf2', 'oso_funds', 'fn_cap')):      # to = 받는 쪽, cap = 받는 쪽이 상한일 때의 문구
        ld += [ELSE, f'eq oso_confirm {c}', f'call_script omcs_bg_plan {1 if c == CF_IN else 2}', 'assign :l6 reg0', *panel(['try_begin', 'gt :l6 0', 'assign reg1 :l6', f'assign reg2 {f}', f'store_sub reg3 {f} :l6', *ptext(q),
                                                        ELSE, f'ge {to} {O.FUNDS_CAP}', f'gt {f} 0', *ptext(cap), ELSE, *ptext('omcs_bg_zero'), 'end_try'])]
    ld += ['end_try']
    def ask(c, a):
        direction, source, cap = ((1, 'oso_funds', 'omcs_bg_cap') if c == CF_IN
                                  else (2, 'omcs_budget', 'fn_cap'))
        return ['!eq :l2 -1', f'assign omcs_amt {a}', f'call_script omcs_bg_plan {direction}',
                'try_begin', 'gt reg0 0', f'assign oso_confirm {c}', me,
                ELSE, f'troop_get_slot :l5 {O.STORE} {UB + 12}',
                'try_begin', f'gt {source} 0', f'overlay_set_text :l5 qstr_oso_{cap}',
                ELSE, 'overlay_set_text :l5 qstr_oso_omcs_bg_zero', 'end_try', 'end_try']
    ev = ['store_trigger_param_1 :l0', 'try_begin', 'eq oso_confirm 0', *[x for i, a in enumerate([*am, -1]) for x in (*on(UB + i, ask(CF_IN, a)), *on(UB + 5 + i, ask(CF_OUT, a)))], *on(UB + 10, [f'start_presentation {hq}']), *on(UB + 11, ['assign omcs_al_page 0', 'assign omcs_cp_back 0', 'start_presentation prsnt_omcs_armies']),
          ELSE, *on(ok_s, ['assign :l7 1', 'try_begin', f'eq oso_confirm {CF_OUT}', 'assign :l7 2', 'end_try', 'call_script omcs_bg_move :l7', 'assign oso_confirm 0', me]), *on(cancel_s, ['assign oso_confirm 0', me]), 'end_try']
    out[BUDGET] = (ld, esc(BUDGET, hq), ev)
    return out
