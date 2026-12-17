"""OMCS 군대 화면(P26): 군대 목록, 군대 상세, 병력 편성. 화면 도구는 omcs_ui.presentations가 넘긴다."""
import oso_patch as O
import omcs_core as C
import omcs_cmd as M
import omcs_army as A
import omcs_preset as PSO

ELSE, S3 = C.ELSE, C.S3
ARMIES, ARMY, COMPOSE = 'prsnt_omcs_armies', 'prsnt_omcs_army', 'prsnt_omcs_compose'
NEW_PRSNT = [ARMIES, ARMY, COMPOSE]
UA, UM, UC = 1260, 1300, 1340                 # 화면 슬롯(oso_store_1)
CF_DISBAND, CF_APPLY, CF_CREATE, CF_FILL = 25, 26, 27, 28
ROWS = 10
BTN = [('comp', '병력 편성'), ('fill', '병력 보충'), ('xc', '병력 넘기기'), ('back', '목록으로'), ('order', '군사 명령'), ('group', '작전 그룹'), ('home', '요새로 복귀'), ('disband', '해산')]
SRC = ['주둔군 우선', '주둔군만', '모집만']
AUTO = ['끔', '승인 후', '자동']
PRI = ['정예 먼저', '일반 먼저', '특정 병종만', '최대 병력까지']
CMD_WHY = {1: '군대가 없습니다.', 2: '전투나 공성 중인 군대에는 할 수 없습니다.', 3: '지금은 할 수 없습니다.', 4: '영주의 군대에는 할 수 없습니다.'}
NEW_WHY = {1: '군대는 요새에서만 편성할 수 있습니다.', 2: '유지비 부족으로 시설 효과가 멈춰 편성할 수 없습니다.', 3: '대기 중인 지휘관만 군대를 맡을 수 있습니다.', 4: '이미 군대가 있습니다.', 5: '데려오거나 모집할 병력이 없습니다.', 6: '군사 예산이 모자랍니다.'}
# am_order: 쓰지 않던 레코드(현재 명령: {s3})를 충성도 정보(036)의 소제목 '증가 요인'으로 다시 쓴다(수정 지시서 3 DSN-37, 레코드 번호 유지)
TEXTS = [
    ('al_title', '군대 관리'), ('al_n', '군대 {reg1}개 ({reg2}/{reg3}쪽)'), ('al_flt', '보기: {s1}'), ('al_none', '조건에 맞는 군대가 없습니다.'), ('al_hint', '군대를 누르면 상세 화면이 열립니다.^새 군대는 지휘관 상세에서 편성합니다.'), ('al_new', '대기 지휘관'),
    ('al_row', '{s1} ({s2}), 병력 {reg1}/{reg2}, 정예 {reg3}%, {s3}, {s5}'), *[(f'al_f{i}', s) for i, s in enumerate(A.A_FILTERS)],
    ('am_title', '군대 상세'), ('am_name', '{s1} 부대'), ('am_cmd', '지휘관: {s1} ({s2})'), ('am_state', '상태: {s3}'), ('am_where', '위치: {s5}'), ('am_size', '병력: {reg1}/{reg2}명 (최대 {reg3}명)'), ('am_elite', '정예: {reg1}명 (기사 {reg2}, 하사관 {reg3})'), ('am_gen', '일반: {reg1}명, 부상 {reg2}명'),
    ('am_cls', '{s1}: {reg1}명'), ('am_up', '유지비: 한 주 {reg1} 디나르 (하루 {reg2})'), ('am_set', '병력 출처: {s1}, 자동 보충: {s2}'), ('am_pri', '보충 우선: {s1}'), ('am_order', '증가 요인'),
    *[(f'mb_{k}', v) for k, v in BTN], *[(f'cw_{k}', v) for k, v in CMD_WHY.items()], *[(f'nw_{k}', v) for k, v in NEW_WHY.items()],
    ('am_cf', '{s1} 부대를 해산합니다. 요새에 돌아오면 병력 {reg1}명은 주둔군에 들어갑니다.^지휘관은 남습니다.'), ('am_fcf', '{s1} 부대에 병력을 보충합니다.^주둔군에서 {reg1}명, 모집 {reg2}명, 부상병은 교대^병력 비용 {reg3} 디나르'), ('am_full', '보충할 병력이 없습니다.'), ('am_away', '요새에 있는 군대만 보충할 수 있습니다.'),
    ('am_sh', '요새에서만 할 수 있습니다.'), ('am_called', '요새로 부릅니다.'), ('am_athome', '이미 요새에 있습니다.'), ('am_xcaway', '요새에 있거나 만난 군대만 할 수 있습니다.'),
    ('cp_title', '병력 편성'), ('cp_for', '{s1}'), ('cp_size', '목표 병력 (최대 {reg1})'), ('cp_elite', '정예 비율 % ({reg1}~{reg2})'), ('cp_ratio', '{s1} 비율 %'), ('cp_noclass', '{s1}: 이 기사단에 없음'), ('cp_sum', '비율 합계 {reg1}%'),
    ('cp_src', '병력 출처: {s1}'), ('cp_auto', '자동 보충: {s1}'), ('cp_pri', '보충 우선: {s1}'), ('cp_row', '보충할 병종: {s1}'), *[(f'cp_s{i}', s) for i, s in enumerate(SRC)], *[(f'cp_a{i}', s) for i, s in enumerate(AUTO)], *[(f'cp_p{i}', s) for i, s in enumerate(PRI)],
    ('cp_line', '{s1}: {reg1}/{reg2}'), ('cp_line2', '주둔군 +{reg3}, 모집 +{reg4}, 요새로 {reg5}'), ('cp_tot', '합계 {reg1}/{reg2}명'), ('cp_tot2', '주둔군에서 {reg1}, 모집 {reg2}, 요새로 {reg3}'), ('cp_cost', '병력 비용 {reg1} 디나르'), ('cp_up', '편성 뒤 유지비 한 주 {reg1} 디나르'),
    ('cp_apply', '적용'), ('cp_reset', '비율 초기화'), ('cp_view', '비용 다시 계산'), ('cp_cancel', '취소'), ('cp_badsum', '비율 합계가 100%가 아닙니다.'), ('cp_budget', '군사 예산이 모자랍니다.'), ('cp_saved', '설정만 저장했습니다. 병력은 요새에 돌아온 뒤 바꿉니다.'), ('cp_done', '편성을 바꿨습니다.'), ('cp_ready', '적용할 수 있습니다.'),
    ('cp_cf', '{s1} 부대의 편성을 바꿉니다.^주둔군에서 {reg1}명, 모집 {reg2}명, 요새로 {reg3}명^병력 비용 {reg4} 디나르 (군사 예산 {reg5} 디나르)'), ('cp_ncf', '{s1}: 군대를 편성합니다.^주둔군에서 {reg1}명, 모집 {reg2}명^병력 비용 {reg4} 디나르 (군사 예산 {reg5} 디나르)'),
    ('cp_remote', '편성은 요새에서만 바꿀 수 있습니다.'), ('cp_rc', '모집 화면으로 돌아가면 지휘관과 함께 편성합니다.')]
O.TEXT_OF.update({f'omcs_{k}': v for k, v in TEXTS})
RED = 'overlay_set_color reg20 %d' % 0xAA2200
SUM_WARNING = 0x610808  # 최초 표시와 재입력 때 같은 경고색
SMALL = ['position_set_x 1 800', 'position_set_y 1 800', 'overlay_set_size reg20 1']
DETAIL, RECRUIT, LIST = 'prsnt_omcs_detail', 'prsnt_omcs_recruit', 'prsnt_omcs_list'


def presentations(mesh, place, text, keep, hq):
    reset, _, tbutton, gbutton, panel, on, ptext = O.ui_kit(mesh, text, place, keep)
    row, _, _ = O.ui_ext(mesh, text, place, keep)
    ok_s, cancel_s = O.CONFIRM_SLOTS
    head = ['presentation_set_duration 999999', 'set_fixed_point_multiplier 1000', 'call_script omcs_avail', 'try_begin', '!eq reg0 0', 'presentation_set_duration 0', 'end_try', 'call_script omcs_validate']
    slot = lambda reg, k: f'troop_get_slot {reg} {S3} {k}'  # noqa: E731
    i_ = 'omcs_sel'

    def names(reg, s, pre, n):
        return [x for i in range(n) for x in ('try_begin', f'eq {reg} {i}', f'str_store_string {s} qstr_oso_{pre}{i}', 'end_try')]

    def esc(me, back):
        return ['try_begin', 'key_clicked 1', 'try_begin', 'gt oso_confirm 0', 'assign oso_confirm 0', f'start_presentation {me}', ELSE, *back, 'end_try', 'end_try']

    def status(s, q):      # 이벤트에서 상태 줄(슬롯 s)의 문구
        return [f'troop_get_slot :l5 {O.STORE} {s}', f'overlay_set_text :l5 qstr_oso_{q}']
    out = {}

    # ---- 군대 목록
    me = f'start_presentation {ARMIES}'
    ld = [*head, *reset([UA + k for k in range(ROWS + 6)]), 'call_script omcs_army_list', 'assign :l0 reg0', f'store_add :l1 :l0 {ROWS - 1}', f'val_div :l1 {ROWS}', 'val_max :l1 1', 'val_clamp omcs_al_page 0 :l1',
          *O.frame(mesh, place, 'army', foot=True), *O.card(mesh, place, 50, 616, 900, 54), *O.list_well(mesh, place, 'l', 572, ROWS, 41),
          *O.icon(mesh, place, 'cmd', 214, 27, 36),
          *text('omcs_al_title', 500, 690, O.TF_CENTER | O.TF_OUTLINE),
          *names('omcs_al_flt', 1, 'omcs_al_f', len(A.A_FILTERS)), *text('omcs_al_flt', 66, 632), *tbutton('omcs_ls_next', 236, 632, UA + ROWS, 96), 'assign reg1 :l0', 'store_add reg2 omcs_al_page 1', 'assign reg3 :l1', *text('omcs_al_n', 720, 632),
          'try_begin', 'eq :l0 0', *text('omcs_al_none', 500, 390, O.TF_CENTER), *O.color(O.WELL_TEXT), 'end_try', f'store_mul :l3 omcs_al_page {ROWS}']
    for r in range(ROWS):
        ld += ['try_begin', f'store_add :l4 :l3 {r}', '!ge :l4 :l0', f'val_add :l4 {A.AL_AT}', f'troop_get_slot :l5 {S3} :l4', 'call_script omcs_draft_load :l5', 'call_script omcs_plan :l5 0 0', slot(':l6', A.H), slot(':l7', A.H + 1), 'val_add :l6 :l7', slot(':l8', A.SIZE), slot(':l9', A.D_T),
               'call_script omcs_names :l5', 'call_script omcs_army_state :l5', 'assign reg1 :l8', 'assign reg2 :l9', 'store_mul reg3 :l6 100', 'val_max :l8 1', 'val_div reg3 :l8', *row('omcs_al_row', 'l', 572 - 41 * r, UA + r, [f'eq :l5 {i_}', 'eq 0 1']), 'end_try']
    ld += ['try_begin', 'gt omcs_al_page 0', *tbutton('gs_prev', 365, 136, UA + ROWS + 1, 92), 'end_try', 'store_sub :l8 :l1 1', 'try_begin', '!ge omcs_al_page :l8', *tbutton('gs_next', 543, 136, UA + ROWS + 2, 92), 'end_try',
           'try_begin', 'gt :l0 0', *text('omcs_al_hint', O.NOTE_X, 104), *O.size(850), *O.color(O.MUTED), 'end_try',
            *gbutton('omcs_al_new', 340, 24, UA + ROWS + 3, 185, 42), *gbutton('omcs_ls_back', 660, 24, UA + ROWS + 4, 185, 42)]
    ev = ['store_trigger_param_1 :l0', *on(UA + ROWS, ['val_add omcs_al_flt 1', f'val_mod omcs_al_flt {len(A.A_FILTERS)}', 'assign omcs_al_page 0', me]), *on(UA + ROWS + 1, ['val_sub omcs_al_page 1', me]), *on(UA + ROWS + 2, ['val_add omcs_al_page 1', me]),
          *[x for r in range(ROWS) for x in on(UA + r, ['!eq :l2 -1', f'store_mul :l3 omcs_al_page {ROWS}', f'val_add :l3 {r + A.AL_AT}', f'troop_get_slot {i_} {S3} :l3', 'assign oso_confirm 0', f'start_presentation {ARMY}'])],
          *on(UA + ROWS + 3, ['assign omcs_ls_state 2', 'assign omcs_ls_rank 0', 'assign omcs_ls_q 0', 'assign omcs_ls_page 0', f'start_presentation {LIST}']), *on(UA + ROWS + 4, [f'start_presentation {hq}'])]
    out[ARMIES] = (ld, ['try_begin', 'key_clicked 1', f'start_presentation {hq}', 'end_try'], ev)

    # ---- 군대 상세. omcs_cp_back 1 = 만남 메뉴에서 열림(뒤로 = 닫기)
    me = f'start_presentation {ARMY}'
    back = ['try_begin', 'eq omcs_cp_back 1', 'presentation_set_duration 0', ELSE, f'start_presentation {ARMIES}', 'end_try']
    arm = C.addr(':l1', i_, C.AB, C.AW); cell = lambda reg, k: C.fget(reg, C.S2, ':l1', k)  # noqa: E731
    am_grid = [(0, 'comp', 'force'), (1, 'fill', 'reinforce'), (2, 'xc', 'join'), (4, 'order', 'order'), (5, 'group', 'group'), (6, 'home', 'home')]
    lord_off = ['try_begin', 'eq :l14 1', *O.color(O.MUTED), 'end_try']      # 영주의 군대에는 할 수 없는 버튼: 흐리게(누르면 까닭이 나온다)
    ld = [*head, *reset([UM + k for k in range(12)] + [ok_s, cancel_s]), f'val_clamp {i_} 0 {C.N_CMD}', f'call_script omcs_army_ok {i_}', 'assign :l3 reg1', 'try_begin', 'eq reg0 0', *back, 'end_try',
          *O.frame(mesh, place, 'army', foot=True), *text('omcs_am_title', 500, 690, O.TF_CENTER | O.TF_OUTLINE),
          'try_begin', 'eq oso_confirm 0', f'call_script omcs_army_ok {i_}', 'eq reg0 1', *arm, *A.cmd_of(i_, ':l15'), *C.fget(':l14', C.S1, ':l15', C.C_LORD), f'store_add :l2 {C.C0} {i_}', f'call_script omcs_draft_load {i_}', f'call_script omcs_plan {i_} 0 0',
          *O.card(mesh, place, 50, 524, 465, 144), *O.card(mesh, place, 50, 404, 465, 110),
          *O.card(mesh, place, 525, 488, 425, 180), *O.card(mesh, place, 525, 404, 425, 74),
          *O.card(mesh, place, 50, 308, 900, 86),
          *[x for idx, (_, _, ic) in enumerate(am_grid) for x in O.icon(mesh, place, ic, 90 + 300 * (idx % 3), 249 - 50 * (idx // 3), 34)],
          *O.icon(mesh, place, 'remove', 57, 27, 36, O.RED),      # DSN-33: 해산(위험 버튼)의 아이콘은 붉은색
          f'call_script omcs_names {i_}', f'call_script omcs_army_state {i_}', *text('omcs_am_name', 66, 634), *text('omcs_am_cmd', 66, 600), *text('omcs_am_state', 66, 566), *text('omcs_am_where', 66, 532),
          slot(':l4', A.SIZE), slot(':l5', A.D_T), slot(':l6', A.D_RANK), 'call_script omcs_rank_info :l6', 'assign reg3 reg2', 'assign reg1 :l4', 'assign reg2 :l5', *text('omcs_am_size', 66, 480),
          slot('reg2', A.H), slot('reg3', A.H + 1), 'store_add reg1 reg2 reg3', 'store_sub :l7 :l4 reg1', *text('omcs_am_elite', 66, 446),
          'assign :l8 0', 'party_get_num_companion_stacks :l9 :l3', 'try_for_range :l10 0 :l9', 'party_stack_get_num_wounded :l11 :l3 :l10', 'val_add :l8 :l11', 'end_try', 'assign reg1 :l7', 'assign reg2 :l8', *text('omcs_am_gen', 66, 412),
          *[x for c in range(A.NC) for x in (f'str_store_string 1 qstr_omcs_cls_{c}', slot('reg1', A.H + 2 + c), *text('omcs_am_cls', 541, 634 - 33 * c), 'try_begin', 'eq reg1 0', *O.color(O.MUTED), 'end_try')],
          f'call_script omcs_upkeep {i_}', 'assign reg1 reg0', 'store_div reg2 reg1 7', *text('omcs_am_up', 541, 446),
          *cell(':l12', A.A_PRI), *names(':l12', 1, 'omcs_cp_p', 4), *text('omcs_am_pri', 541, 414),
          *cell(':l12', A.A_SRC), *names(':l12', 1, 'omcs_cp_s', 3), *cell(':l12', A.A_AUTO), *names(':l12', 2, 'omcs_cp_a', 3), *text('omcs_am_set', 66, 358), f'call_script omcs_order_name {i_}', *text('omcs_od_now', 66, 322), f'call_script omcs_names {i_}',
          *[x for idx, (k, b, _) in enumerate(am_grid) for x in gbutton(f'omcs_mb_{b}', 216 + 300 * (idx % 3), 246 - 50 * (idx // 3), UM + k, 188, 40) + (lord_off if b in ('fill', 'xc', 'home') else [])],
          *gbutton('omcs_mb_disband', 175, 24, UM + 7, 170, 42), 'try_begin', 'eq :l14 1', *O.color(O.MUTED), ELSE, *O.color(0xA01818), 'end_try',
          *gbutton('omcs_mb_back', 845, 24, UM + 3, 170, 42),
          'str_clear 1', 'create_text_overlay reg20 1 0', *place(O.NOTE_X, 140), *O.size(880), *keep(UM + 8),
          ELSE, f'eq oso_confirm {CF_DISBAND}', f'call_script omcs_army_ok {i_}', 'party_get_num_companions :l4 reg1', 'val_sub :l4 1', 'assign reg1 :l4', f'store_add :l2 {C.C0} {i_}', 'str_store_troop_name 1 :l2', *panel(ptext('omcs_am_cf')),
          ELSE, f'eq oso_confirm {CF_FILL}', f'call_script omcs_draft_load {i_}', f'call_script omcs_plan {i_} 0 omcs_budget', slot('reg1', A.SUM_G), slot('reg2', A.SUM_R), slot('reg3', A.SUM_C), f'store_add :l2 {C.C0} {i_}', 'str_store_troop_name 1 :l2', *panel(ptext('omcs_am_fcf')), 'end_try']
    st = UM + 8
    why = [x for k in CMD_WHY for x in ('try_begin', f'eq :l6 {k}', *status(st, f'omcs_cw_{k}'), 'end_try')]
    at_home = [f'call_script omcs_army_ok {i_}', 'assign :l7 reg1', 'call_script omcs_at_home :l7', 'assign :l8 reg0']
    xc_req = [f'store_add :l9 {i_} 1', f'troop_set_slot {S3} {A.XC_REQ} :l9']
    act = {'comp': ['try_begin', '!eq omcs_remote 0', *status(st, 'omcs_cp_remote'), ELSE, f'call_script omcs_draft_load {i_}', f'start_presentation {COMPOSE}', 'end_try'],
           'fill': [f'call_script omcs_cmd_check {i_}', 'assign :l6 reg0', *at_home, 'try_begin', '!eq omcs_remote 0', *status(st, 'omcs_am_sh'), ELSE, '!eq :l6 0', *why, ELSE, 'eq :l8 0', *status(st, 'omcs_am_away'),
                    ELSE, f'call_script omcs_draft_load {i_}', f'call_script omcs_plan {i_} 0 omcs_budget', slot(':l9', A.SUM_G), slot(':l10', A.SUM_R), 'val_add :l9 :l10', 'party_get_num_companion_stacks :l11 :l7', 'try_for_range :l12 0 :l11', 'party_stack_get_num_wounded :l13 :l7 :l12', 'val_add :l9 :l13', 'end_try',
                    'try_begin', '!gt :l9 0', *status(st, 'omcs_am_full'), ELSE, f'assign oso_confirm {CF_FILL}', me, 'end_try', 'end_try'],
           # 엔진 화면은 화면 이벤트에서 열리지 않는다: 요청을 남기고 닫으면 메뉴 머리가 연다
           'xc': [f'call_script omcs_cmd_check {i_}', 'assign :l6 reg0', *at_home, 'try_begin', '!eq :l6 0', *why, ELSE, 'eq omcs_cp_back 1', *xc_req, 'presentation_set_duration 0', f'jump_to_menu {A.MENU}',
                  ELSE, '!eq omcs_remote 0', *status(st, 'omcs_am_xcaway'), ELSE, 'eq :l8 0', *status(st, 'omcs_am_xcaway'), ELSE, *xc_req, 'presentation_set_duration 0', f'jump_to_menu {O.MENU}', 'end_try'],
           'order': ['start_presentation prsnt_omcs_orders'],
           'home': [f'call_script omcs_cmd_check {i_}', 'assign :l6 reg0', *at_home, 'try_begin', '!eq :l6 0', *why, ELSE, 'eq :l8 1', *status(st, 'omcs_am_athome'), ELSE, f'call_script omcs_cmd_home {i_} {C.CMD_RETURN}', f'display_message qstr_omcs_am_called {O.NOTE_NEWS}', me, 'end_try'],
           'disband': [f'call_script omcs_cmd_check {i_}', 'assign :l6 reg0', 'try_begin', '!eq :l6 0', *why, ELSE, f'assign oso_confirm {CF_DISBAND}', me, 'end_try'], 'back': back}
    act['group'] = [*C.addr(':l7', i_, C.AB, C.AW), *C.fget(':l8', C.S2, ':l7', C.A_GROUP), 'call_script omcs_gr_on :l8', 'assign :l9 reg0', 'assign omcs_gp_page 0', 'try_begin', 'eq :l9 1', 'assign omcs_gr_sel :l8', 'assign omcs_gr_mem -1', 'assign omcs_gr_back 1', 'assign oso_confirm 0', 'start_presentation prsnt_omcs_group', ELSE, 'start_presentation prsnt_omcs_groups', 'end_try']
    soon = lambda b: [f'str_store_string 0 qstr_oso_omcs_mb_{b}', 'str_store_string 0 qstr_oso_omcs_dt_soon', f'troop_get_slot :l5 {O.STORE} {st}', 'overlay_set_text :l5 0']  # noqa: E731
    ev = ['store_trigger_param_1 :l0', 'try_begin', 'eq oso_confirm 0', *[x for k, (b, _) in enumerate(BTN) for x in on(UM + k, ['!eq :l2 -1', *(act.get(b) or soon(b))])],
          ELSE, *on(ok_s, ['assign :l4 oso_confirm', 'assign oso_confirm 0', 'try_begin', f'eq :l4 {CF_DISBAND}', f'call_script omcs_cmd_home {i_} {C.CMD_DISBAND}', ELSE, f'call_script omcs_fill_auto {i_} 0', 'end_try', f'call_script omcs_army_ok {i_}', 'try_begin', 'eq reg0 1', me, ELSE, *back, 'end_try']),
          *on(cancel_s, ['assign oso_confirm 0', me]), 'end_try']
    out[ARMY] = (ld, esc(ARMY, back), ev)

    # ---- 병력 편성. D_CMD -1 = 모집 후보, 군대가 없으면 새로 편성
    me = f'start_presentation {COMPOSE}'
    yR = lambda c: 518 - 34 * c  # noqa: E731
    CP_Y, CP_P = 600, 48      # 오른쪽 위 상자의 첫 줄 y와 줄 간격(DSN-35: 첫 줄 위 여백을 왼쪽 상자의 첫 줄(y 600)과 같게)
    ready = ['assign :l30 0', slot(':l31', A.D_CMD), 'try_begin', 'ge :l31 0', 'call_script omcs_army_ok :l31', 'eq reg0 1', 'assign :l30 1', 'end_try']      # :l30 1 = 군대가 있다
    total = ['assign :l32 0', *[x for c in range(A.NC) for x in (slot(':l33', A.D_R + c), 'val_add :l32 :l33')], 'try_begin', PSO.ON, 'assign :l32 100', 'end_try']
    ps_left = [*PSO.g('reg1', PSO.DP), *text('omcs_ps_mode', 64, 600), slot(':l3', A.D_RANK), 'call_script omcs_rank_info :l3', slot('reg1', A.D_T), *text('omcs_ps_info', 64, 562),
               *text('omcs_ps_note', 64, 446), *SMALL, *O.color(O.MUTED), *text('omcs_ps_pick', 64, 354),
               slot(':l7', A.D_AUTO), *names(':l7', 1, 'omcs_cp_a', 3), *text('omcs_cp_auto', 64, 254), *tbutton('omcs_ls_next', 368, 254, UC + 8, 96)]
    ps_rows = [*PSO.g(':l42', PSO.DP), *PSO.g(':l43', PSO.PG), f'store_add :l44 :l42 {PSO.PAGE_ROWS - 1}', f'val_div :l44 {PSO.PAGE_ROWS}', 'val_max :l44 1', 'store_sub :l45 :l44 1', 'val_clamp :l43 0 :l44', 'val_min :l43 :l45',
               f'store_mul :l46 :l43 {PSO.PAGE_ROWS}', f'assign :l40 {CP_Y}']
    for u in range(PSO.PAGE_ROWS):
        ps_rows += ['try_begin', f'store_add :l47 :l46 {u}', '!ge :l47 :l42', *PSO.dpair(':l47', ':l48', ':l49', ':l50'), 'str_store_troop_name 1 :l48',
                    *PSO.eg('reg1', PSO.RH, ':l47'), *PSO.eg('reg2', PSO.RW, ':l47'), *PSO.eg('reg3', PSO.RG, ':l47'), *PSO.eg('reg4', PSO.RR, ':l47'), *PSO.eg('reg5', PSO.RX, ':l47'), *PSO.eg(':l51', PSO.RC, ':l47'),
                    *text('omcs_cp_line', 520, ':l40'), 'try_begin', 'eq :l51 0', RED, 'end_try', 'store_sub :l41 :l40 22', *text('omcs_cp_line2', 536, ':l41'), *SMALL, *O.color(O.MUTED), f'val_sub :l40 {CP_P}', 'end_try']
    ps_rows += ['try_begin', 'gt :l44 1', 'store_add reg1 :l43 1', 'assign reg2 :l44', *text('omcs_ps_page', 700, 238), *SMALL, *tbutton('omcs_ps_pg', 842, 238, UC + 17, 96), 'end_try']
    ld = [*head, *reset([UC + k for k in range(22)] + [ok_s, cancel_s]), 'call_script omcs_draft_clamp', *ready, 'call_script omcs_plan :l31 1 0',
          *O.frame(mesh, place, 'force', foot=True), *text('omcs_cp_title', 500, 690, O.TF_CENTER | O.TF_OUTLINE), 'assign :l34 :l31',
          'try_begin', '!ge :l34 0', 'assign :l34 omcs_rc_slot', 'end_try', f'store_add :l2 {C.C0} :l34', 'str_store_troop_name 1 :l2', 'assign reg1 omcs_budget',
          'try_begin', 'eq oso_confirm 0',
          *O.card(mesh, place, 50, 148, 434, 488), *O.rule(mesh, place, 64, 552, 406), *O.rule(mesh, place, 64, 344, 406),
          *O.card(mesh, place, 504, 284, 446, 352), *O.card(mesh, place, 504, 148, 446, 126),
          *O.icon(mesh, place, 'active', 56, 28, 34), *O.icon(mesh, place, 'reset', 286, 28, 34, O.RED), *O.icon(mesh, place, 'budget', 536, 28, 34),      # DSN-33: 비율 초기화(위험 버튼)의 아이콘은 붉은색
          *text('omcs_cp_for', 60, 646), *text('omcs_bg_now', 560, 646),
          *tbutton('omcs_ps_btn', 368, 354, UC + 16, 96),
          'try_begin', PSO.ON, *ps_left, ELSE,
          slot(':l3', A.D_RANK), 'call_script omcs_rank_info :l3', 'assign :l4 reg2', 'assign :l5 reg4', 'assign :l6 reg5', 'assign reg1 :l4', *text('omcs_cp_size', 64, 600), 'val_add :l4 1', slot(':l7', A.D_T),
          'create_number_box_overlay reg20 1 :l4', *place(368, 600), *keep(UC), 'overlay_set_val reg20 :l7',
          'assign reg1 :l5', 'assign reg2 :l6', *text('omcs_cp_elite', 64, 562), 'val_add :l6 1', slot(':l7', A.D_E), 'create_number_box_overlay reg20 :l5 :l6', *place(368, 562), *keep(UC + 1), 'overlay_set_val reg20 :l7']
    for c in range(A.NC):
        ld += [f'str_store_string 1 qstr_omcs_cls_{c}', 'try_begin', f'troop_slot_ge {S3} {A.CAND + 12 * c} 1', *text('omcs_cp_ratio', 64, yR(c)), slot(':l7', A.D_R + c), 'create_number_box_overlay reg20 0 101', *place(368, yR(c)), *keep(UC + 2 + c), 'overlay_set_val reg20 :l7', ELSE, *text('omcs_cp_noclass', 64, yR(c)), *O.color(O.MUTED), 'end_try']
    cyc = [(A.D_SRC, 'src', 's', 3), (A.D_AUTO, 'auto', 'a', 3), (A.D_PRI, 'pri', 'p', 4)]
    ld += [*total, 'assign reg1 :l32', *text('omcs_cp_sum', 64, 354), *keep(UC + 18), 'try_begin', '!eq :l32 100', *O.color(SUM_WARNING), 'end_try']
    for j, (k, q, p, n) in enumerate(cyc):
        ld += [slot(':l7', k), *names(':l7', 1, f'omcs_cp_{p}', n), *text(f'omcs_cp_{q}', 64, 306 - 38 * j), *tbutton('omcs_ls_next', 368, 306 - 38 * j, UC + 7 + j, 96)]
    ld += ['try_begin', f'troop_slot_eq {S3} {A.D_PRI} 2', slot(':l7', A.D_ROW), *A.at(':l8', A.TR, ':l7'), 'str_store_string 1 qstr_omcs_s_none', 'try_begin', 'gt :l8 0', 'str_store_troop_name 1 :l8', 'end_try', *text('omcs_cp_row', 64, 192), *SMALL, *tbutton('omcs_ls_next', 368, 192, UC + 10, 96), 'end_try', 'end_try']
    ld += ['try_begin', PSO.ON, *ps_rows, ELSE, f'assign :l40 {CP_Y}']
    for u in range(A.NU):
        ld += ['try_begin', slot(':l7', A.TR + u), 'gt :l7 0', 'str_store_troop_name 1 :l7', slot('reg1', A.H + u), slot('reg2', A.W + u), slot('reg3', A.G + u), slot('reg4', A.R + u), slot('reg5', A.X + u), *text('omcs_cp_line', 520, ':l40'), 'store_sub :l41 :l40 22', *text('omcs_cp_line2', 536, ':l41'), *SMALL, *O.color(O.MUTED), f'val_sub :l40 {CP_P}', 'end_try']
    ld += ['end_try', 'assign reg2 0', *[x for u in range(A.NU) for x in (slot(':l7', A.W + u), 'val_add reg2 :l7')], 'try_begin', PSO.ON, *PSO.g(':l42', PSO.DP), 'try_for_range :l47 0 :l42', *PSO.eg(':l7', PSO.RW, ':l47'), 'val_add reg2 :l7', 'end_try', 'end_try', slot('reg1', A.SIZE), *text('omcs_cp_tot', 520, 238), slot('reg1', A.SUM_G), slot('reg2', A.SUM_R), slot('reg3', A.SUM_X), *text('omcs_cp_tot2', 520, 210), slot('reg1', A.SUM_C), *text('omcs_cp_cost', 520, 182),
           'call_script omcs_plan_upkeep', 'assign reg1 reg0', *text('omcs_cp_up', 520, 154), *total, slot(':l9', A.SUM_C),
           'try_begin', '!eq :l32 100', 'str_store_string 1 qstr_oso_omcs_cp_badsum',
           ELSE, '!ge :l31 0', 'str_store_string 1 qstr_oso_omcs_cp_rc',
           ELSE, 'gt :l9 omcs_budget', 'str_store_string 1 qstr_oso_omcs_cp_budget',
           ELSE, 'str_store_string 1 qstr_oso_omcs_cp_ready', 'end_try',
            'create_text_overlay reg20 1 0', *place(O.NOTE_X, 100), *O.size(880), *keep(UC + 15),
           *gbutton('omcs_cp_apply', 163, 24, UC + 11, 150, 42), 'try_begin', PSO.ON, *gbutton('omcs_ps_auto', 403, 24, UC + 12, 170, 42), ELSE, *gbutton('omcs_cp_reset', 403, 24, UC + 12, 170, 42), 'end_try', *O.color(SUM_WARNING), *gbutton('omcs_cp_view', 663, 24, UC + 13, 190, 42), *gbutton('omcs_cp_cancel', 875, 24, UC + 14, 150, 42)]
    nums = [slot('reg1', A.SUM_G), slot('reg2', A.SUM_R), slot('reg3', A.SUM_X), slot('reg4', A.SUM_C), 'assign reg5 omcs_budget']
    ld += [ELSE, f'eq oso_confirm {CF_APPLY}', *nums, *panel(ptext('omcs_cp_cf')), ELSE, f'eq oso_confirm {CF_CREATE}', *nums, *panel(ptext('omcs_cp_ncf')), 'end_try']
    leave = [*ready, 'try_begin', '!ge :l31 0', f'start_presentation {RECRUIT}', ELSE, 'eq :l30 1', f'start_presentation {ARMY}', ELSE, f'start_presentation {DETAIL}', 'end_try']
    say = lambda q: status(UC + 15, q)  # noqa: E731
    setd = lambda k, v: [f'troop_set_slot {S3} {k} {v}']  # noqa: E731
    apply = [*total, *ready, 'try_begin', '!eq :l32 100', *say('omcs_cp_badsum'),
             ELSE, '!ge :l31 0', f'start_presentation {RECRUIT}',
             ELSE, 'eq :l30 1', 'call_script omcs_cmd_check :l31', 'assign :l6 reg0', 'call_script omcs_army_ok :l31', 'assign :l7 reg1', 'call_script omcs_at_home :l7', 'assign :l8 reg0',
             'try_begin', '!eq :l6 0', *[x for k in CMD_WHY for x in ('try_begin', f'eq :l6 {k}', *say(f'omcs_cw_{k}'), 'end_try')], ELSE, 'eq :l8 0', 'call_script omcs_draft_save :l31', *say('omcs_cp_saved'),
             ELSE, 'call_script omcs_draft_clamp', 'call_script omcs_plan :l31 1 0', slot(':l9', A.SUM_C), 'try_begin', 'gt :l9 omcs_budget', *say('omcs_cp_budget'), ELSE, f'assign oso_confirm {CF_APPLY}', me, 'end_try', 'end_try',
             ELSE, 'call_script omcs_draft_clamp', 'call_script omcs_army_check :l31', 'assign :l6 reg0', 'try_begin', 'eq :l6 0', f'assign oso_confirm {CF_CREATE}', me, ELSE, *[x for k in NEW_WHY for x in ('try_begin', f'eq :l6 {k}', *say(f'omcs_nw_{k}'), 'end_try')], 'end_try', 'end_try']
    # F08 입력 변경 시 이전 견적의 적용 가능 문구가 남지 않게 한다.
    # 재계산·적용과 같은 합계 판정으로 숫자만 갱신한다. 초안은 아직 적용하지 않는다.
    edited = [*total, f'troop_get_slot :l5 {O.STORE} {UC + 18}',
              'try_begin', 'ge :l5 0', 'assign reg1 :l32', 'overlay_set_text :l5 qstr_oso_omcs_cp_sum',
              'try_begin', 'eq :l32 100', f'overlay_set_color :l5 {O.INK}', *say('omcs_cp_view'),
              ELSE, f'overlay_set_color :l5 {SUM_WARNING}', *say('omcs_cp_badsum'), 'end_try', 'end_try']
    fields = [A.D_T, A.D_E, *(A.D_R + c for c in range(A.NC))]
    ev = ['store_trigger_param_1 :l0', 'store_trigger_param_2 :l1', 'try_begin', 'eq oso_confirm 0',
          'assign :l44 0',
          *[x for j, field in enumerate(fields) for x in on(UC + j, ['!eq :l2 -1', *setd(field, ':l1'), 'assign :l44 1'])],
          'try_begin', 'eq :l44 1', *edited, 'end_try',
          *[x for j, (k, _, _, n) in enumerate(cyc) for x in on(UC + 7 + j, [slot(':l3', k), 'val_add :l3 1', f'val_mod :l3 {n}', *setd(k, ':l3'), me])],
          # 보충할 병종: 병종이 있는 다음 줄
          *on(UC + 10, ['!eq :l2 -1', slot(':l3', A.D_ROW), 'assign :l4 0', f'try_for_range :l5 0 {A.NU}', 'eq :l4 0', 'val_add :l3 1', f'val_mod :l3 {A.NU}', *A.at(':l6', A.TR, ':l3'), 'gt :l6 0', 'assign :l4 1', 'end_try', *setd(A.D_ROW, ':l3'), me]),
          *on(UC + 11, apply), *on(UC + 12, ['try_begin', PSO.ON, *PSO.s(PSO.DP, 0), ELSE, 'call_script omcs_draft_ratio', slot(':l3', A.D_RANK), 'call_script omcs_rank_info :l3', 'assign :l3 reg3', *setd(A.D_E, ':l3'), 'end_try', me]),
          *on(UC + 16, [*ready, 'call_script oso_ps_open 2 1 :l31']),
          *on(UC + 17, [*PSO.g(':l3', PSO.DP), f'store_add :l4 :l3 {PSO.PAGE_ROWS - 1}', f'val_div :l4 {PSO.PAGE_ROWS}', 'val_max :l4 1', *PSO.g(':l5', PSO.PG), 'val_add :l5 1', 'val_mod :l5 :l4', *PSO.s(PSO.PG, ':l5'), me]), *on(UC + 13, [me]), *on(UC + 14, leave),
          ELSE, *on(ok_s, ['assign :l4 oso_confirm', 'assign oso_confirm 0', *ready, 'try_begin', f'eq :l4 {CF_APPLY}', 'call_script omcs_fill :l31 1 omcs_budget', 'try_begin', 'eq reg0 1', 'call_script omcs_draft_save :l31', f'display_message qstr_omcs_cp_done {O.NOTE_NEWS}', f'start_presentation {ARMY}', ELSE, f'display_message qstr_omcs_cp_budget {O.NOTE_BAD}', me, 'end_try',
                           ELSE, 'call_script omcs_army_create :l31', 'try_begin', 'eq reg0 1', 'assign omcs_sel :l31', 'assign omcs_cp_back 0', f'start_presentation {ARMY}', ELSE, f'display_message qstr_omcs_cp_budget {O.NOTE_BAD}', me, 'end_try', 'end_try']), *on(cancel_s, ['assign oso_confirm 0', me]), 'end_try']
    out[COMPOSE] = (ld, esc(COMPOSE, leave), ev)
    return out
