"""OMCS 군사 명령 화면(P28): 명령 고르기, 목표 고르기. 화면 도구는 omcs_ui.presentations가 넘긴다."""
import oso_patch as O
import omcs_core as C
import omcs_army as A
import omcs_order as D

ELSE, S3 = C.ELSE, C.S3
ORDERS, TARGET = 'prsnt_omcs_orders', 'prsnt_omcs_target'
NEW_PRSNT = [ORDERS, TARGET]
UO, UT = 1400, 1430
ROWS = 8                        # OSO_22: 필터 두 줄(종류·소유 탭) 자리 때문에 10 -> 8
TAB = UT + 15                   # 종류 탭 4개, 소유 탭 4개(1445~1452)
# (버튼, 명령 번호). 0 = 취소, -1 = 자율 작전, -2 = 뒤로
BTN = [('follow', 1), ('move', 2), ('patrol', 3), ('defend', 4), ('attack', 5), ('siege', 6), ('join', 7), ('regroup', 8), ('home', 9), ('idle', 10), ('reinf', 11), ('retreat', 13), ('ai', -1), ('cancel', 0), ('back', -2)]
LABEL = {0: '명령 취소', -1: '자율 작전', -2: '뒤로', **{k: D.NAMES_CMD[k] for k in range(1, 14)}}
LABEL.update({2: '장소 이동', 10: '대기'})
WHY = {1: '군대가 없습니다.', 2: '전투나 공성 중인 군대에는 할 수 없습니다.', 3: '지금은 할 수 없습니다.', 4: '영주의 군대에는 할 수 없습니다.', 5: '유지비를 내지 못한 군대는 요새에서 기다립니다.', 6: '동결된 군대에는 명령할 수 없습니다.', 7: '그 목표에는 명령할 수 없습니다.',
       8: '독립 왕국의 국왕일 때만 할 수 있습니다.', 9: '봉신이거나 독립 왕국일 때만 할 수 있습니다.'}
TARGETED = (2, 3, 4, 5, 6, 7, 8)
# ot_kind: 쓰지 않던 레코드(보기: {s1})를 충성도 정보(036)의 소제목 '감소 요인'으로 다시 쓴다(수정 지시서 3 DSN-37, 레코드 번호 유지)
TEXTS = [('od_title', '군사 명령'), ('od_now', '현재 명령: {s3}, 목표: {s5}'), ('od_size', '병력: {reg1}/{reg2}명'), ('od_set', '{s1}: {s3} 명령을 내렸습니다.'), ('od_stop', '{s1}: 명령을 취소했습니다.'), ('od_nocmd', '내린 명령이 없습니다.'),
         ('od_hint', '직접 명령은 자율 작전보다 우선합니다.'), *[(f'ob_{k}', LABEL[n]) for k, n in BTN], *[(f'ow_{k}', v) for k, v in WHY.items()],
         ('ot_title', '목표 고르기: {s3}'), ('ot_kindl', '종류'), ('ot_ownl', '소유'), *[(f'oo_{i}', s) for i, s in enumerate(D.OWNS_)], ('ot_kind', '감소 요인'), ('ot_rad', '순찰 반경: {reg1}'), ('ot_n', '{reg1}개 ({reg2}/{reg3}쪽), 가까운 순서'), ('ot_row', '{s1} ({s2}), 거리 {reg1}'), ('ot_rowp', '{s1} ({s2}), 병력 {reg2}, 거리 {reg1}'),
         ('ot_rows', '{s1} ({s2}), 수비 {reg2}명, 거리 {reg1}'), ('ot_pow', '전투력 {reg1}, 포위에 필요 {reg2}, 강습에 필요 {reg3}'), ('ot_none', '고를 수 있는 목표가 없습니다.'), ('ot_pick', '목표를 고르고 명령을 누릅니다.'), ('ot_go', '명령'), ('ot_back', '뒤로'), ('ot_sel', '고른 목표: {s1}'), *[(f'ok_{i}', s) for i, s in enumerate(D.KINDS_)],
         ('ot_nsiege', '공성 명령은 적 도시와 성만 나옵니다.'), ('ot_natt', '적군 공격은 가까운 적 부대만 나옵니다.'), ('ot_nreg', '합류 명령은 아군 부대만 나옵니다.')]
O.TEXT_OF.update({f'omcs_{k}': v for k, v in TEXTS})


def presentations(mesh, place, text, keep, army):
    reset, _, tbutton, gbutton, panel, on, ptext = O.ui_kit(mesh, text, place, keep)
    row, _, _ = O.ui_ext(mesh, text, place, keep)
    head = ['presentation_set_duration 999999', 'set_fixed_point_multiplier 1000', 'call_script omcs_avail', 'try_begin', '!eq reg0 0', 'presentation_set_duration 0', 'end_try', 'call_script omcs_validate']
    i_ = 'omcs_sel'; out = {}

    def names(reg, s, pre, n):
        return [x for i in range(n) for x in ('try_begin', f'eq {reg} {i}', f'str_store_string {s} qstr_oso_{pre}{i}', 'end_try')]
    why = lambda reg, st: [x for k in WHY for x in ('try_begin', f'eq {reg} {k}', f'troop_get_slot :l5 {O.STORE} {st}', f'overlay_set_text :l5 qstr_oso_omcs_ow_{k}', 'end_try')]  # noqa: E731
    gone = [f'val_clamp {i_} 0 {C.N_CMD}', f'call_script omcs_army_ok {i_}', 'assign :l3 reg1', 'assign :l30 reg0', 'try_begin', 'eq :l30 0', f'start_presentation {army}', 'end_try']
    # ---- 명령
    me = f'start_presentation {ORDERS}'; st = UO + len(BTN)
    bx = (181, 404, 627, 850)
    od_icons = ('follow', 'move', 'compass', 'defend', 'attack', 'siege', 'ladder', 'join', 'home', 'idle', 'reinforce', 'retreat')
    ld = [*head, *reset([UO + k for k in range(len(BTN) + 1)]), *gone,
          *O.frame(mesh, place, 'order', foot=True),
          *O.card(mesh, place, 50, 540, 900, 128),
          *O.card(mesh, place, 50, 456, 900, 72), *O.card(mesh, place, 50, 372, 900, 72), *O.card(mesh, place, 50, 288, 900, 72), *O.card(mesh, place, 50, 194, 900, 76),
          *text('omcs_od_title', 500, 690, O.TF_CENTER | O.TF_OUTLINE), 'try_begin', 'eq :l30 1',
          *[x for k, ic in enumerate(od_icons) for x in O.icon(mesh, place, ic, 60 + 223 * (k % 4), 475 - 84 * (k // 4), 34, *([O.RED] if ic == 'retreat' else []))],      # DSN-33: 긴급 후퇴(붉은 글자 버튼)의 아이콘도 붉은색. 수정 지시서 7 DSN-53(나): 아이콘 x 64 -> 60
          *O.icon(mesh, place, 'auto', 207, 214, 36), *O.icon(mesh, place, 'cancel', 532, 214, 36, O.RED),      # DSN-33: 명령 취소(붉은 글자 버튼)의 아이콘은 붉은색
          f'call_script omcs_names {i_}', *text('omcs_am_name', 66, 632), *text('omcs_am_cmd', 66, 594),
          f'call_script omcs_army_state {i_}', *text('omcs_am_state', 600, 632), *text('omcs_am_where', 600, 594), f'call_script omcs_order_name {i_}', *text('omcs_od_now', 66, 556),
          *C.addr(':l4', i_, C.AB, C.AW), 'party_get_num_companions :l5 :l3', 'store_sub reg1 :l5 1', *C.fget('reg2', C.S2, ':l4', A.A_TARGET_N), *text('omcs_od_size', 600, 556),
          # 수정 지시서 7 추가 작업 DSN-53(나): 가장 긴 글(플레이어 추종)의 좌우 여백이 12 이상이 되게 명령 버튼 12개를 172 x 44 -> 186 x 40으로(여백 1.1 -> 12.5).
          # 버튼 가운데 높이가 그대로이게 y 470 -> 472. 아이콘과 자기 버튼의 틈 4.2, 앞 열 버튼과의 틈 9. 자율 작전·명령 취소도 글자 크기가 같게 높이 40(y 210 -> 212, 폭 그대로)
          *[x for k, (b, _) in enumerate(BTN[:12]) for x in (*gbutton(f'omcs_ob_{b}', bx[k % 4], 472 - 84 * (k // 4), UO + k, 186, 40), *(O.color(0xA01818) if b == 'retreat' else []))],
          *gbutton('omcs_ob_ai', 340, 212, UO + 12, 200, 40), *gbutton('omcs_ob_cancel', 660, 212, UO + 13, 190, 40), *O.color(0xA01818),
          *text('omcs_od_hint', O.NOTE_X, 126), *O.size(880), *O.color(O.MUTED), *keep(st),
          *gbutton('omcs_ob_back', 500, 24, UO + 14, 170, 42), 'end_try']
    ev = ['store_trigger_param_1 :l0']
    for k, (b, n) in enumerate(BTN):
        if n == -2:
            act = [f'start_presentation {army}']
        elif n == -1:
            act = ['start_presentation prsnt_omcs_ai']
        elif n == 0:
            act = [f'call_script omcs_sg_check {i_}', 'assign :l6 reg0', *C.addr(':l7', i_, C.AB, C.AW), *C.fget(':l8', C.S2, ':l7', C.A_CMD), 'try_begin', '!eq :l6 0', *why(':l6', st), ELSE, 'eq :l8 0', f'troop_get_slot :l5 {O.STORE} {st}', 'overlay_set_text :l5 qstr_oso_omcs_od_nocmd',
                   ELSE, f'call_script omcs_order_stop {i_}', f'store_add :l9 {C.C0} {i_}', 'str_store_troop_name 1 :l9', f'display_message qstr_omcs_od_stop {O.NOTE_NEWS}', me, 'end_try']
        elif n in TARGETED:
            act = [f'call_script omcs_order_check {i_} {n}', 'assign :l6 reg0', 'try_begin', '!eq :l6 0', *why(':l6', st), ELSE, 'assign omcs_gr_mode 0', f'assign omcs_od_cmd {n}', 'assign omcs_od_page 0', 'assign omcs_od_sel -1', 'assign omcs_od_kind 0', f'troop_set_slot {S3} {D.OD_OWN} 0', f'start_presentation {TARGET}', 'end_try']
        else:
            act = [f'call_script omcs_order_set {i_} {n} 0 0', 'assign :l6 reg0', 'try_begin', '!eq :l6 0', *why(':l6', st), ELSE, f'store_add :l9 {C.C0} {i_}', 'str_store_troop_name 1 :l9', f'str_store_string 3 qstr_omcs_oc_{n}', f'display_message qstr_omcs_od_set {O.NOTE_NEWS}', me, 'end_try']
        ev += on(UO + k, ['!eq :l2 -1', *act])
    out[ORDERS] = (ld, ['try_begin', 'key_clicked 1', f'start_presentation {army}', 'end_try'], ev)

    # ---- 목표
    me = f'start_presentation {TARGET}'; st = UT + ROWS + 6
    back = ['try_begin', 'gt omcs_gr_mode 0', 'try_begin', 'eq omcs_gr_mode 1', 'start_presentation prsnt_omcs_gorder', ELSE, 'start_presentation prsnt_omcs_group', 'end_try', 'assign omcs_gr_mode 0', ELSE, f'start_presentation {ORDERS}', 'end_try']
    town = [f'is_between omcs_od_cmd {C.CMD_MOVE} {C.CMD_DEFEND + 1}']; siege = [f'is_between omcs_od_cmd {C.CMD_SIEGE} {C.CMD_JOIN + 1}']
    ld = [*head, *reset([UT + k for k in range(ROWS + 7)] + [TAB + k for k in range(8)]), *gone, f'call_script omcs_od_list {i_}', 'assign :l0 reg0', f'store_add :l1 :l0 {ROWS - 1}', f'val_div :l1 {ROWS}', 'val_max :l1 1', 'val_clamp omcs_od_page 0 :l1',
          'try_begin', f'eq omcs_od_cmd {C.CMD_PATROL}', *O.frame(mesh, place, 'compass', foot=True),
          ELSE, f'eq omcs_od_cmd {C.CMD_DEFEND}', *O.frame(mesh, place, 'defend', foot=True),
          ELSE, f'eq omcs_od_cmd {C.CMD_ATTACK}', *O.frame(mesh, place, 'attack', foot=True),
          ELSE, f'eq omcs_od_cmd {C.CMD_SIEGE}', *O.frame(mesh, place, 'siege', foot=True),
          ELSE, f'eq omcs_od_cmd {C.CMD_JOIN}', *O.frame(mesh, place, 'ladder', foot=True),
          ELSE, f'eq omcs_od_cmd {C.CMD_REGROUP}', *O.frame(mesh, place, 'join', foot=True),
          ELSE, *O.frame(mesh, place, 'move', foot=True), 'end_try',
          *O.card(mesh, place, 50, 574, 900, 96),
          'try_begin', f'eq omcs_od_cmd {C.CMD_PATROL}', *O.rule(mesh, place, 634, 582, 2, 36), 'end_try',
          *O.list_well(mesh, place, 'l', 498, ROWS, 38),
          *O.card(mesh, place, 394, 88, 556, 72),
          'str_store_string 3 qstr_omcs_oc_0', *A.disp('omcs_od_cmd', len(D.NAMES_CMD), lambda n: [f'str_store_string 3 qstr_omcs_oc_{n}']), 'try_begin', 'eq omcs_gr_mode 2', *text('omcs_rally_t', 500, 690, O.TF_CENTER | O.TF_OUTLINE), ELSE, *text('omcs_ot_title', 500, 690, O.TF_CENTER | O.TF_OUTLINE), 'end_try',
          # OSO_22: 종류·소유는 넘기기 대신 탭(고른 탭은 붉은 글자)
          'try_begin', *town, f'troop_get_slot :l9 {S3} {D.OD_OWN}', *text('omcs_ot_kindl', 66, 631), *O.size(920), *O.color(O.MUTED),
          *[x for k in range(len(D.KINDS_)) for x in (*tbutton(f'omcs_ok_{k}', 128 + 122 * k, 631, TAB + k, 114), 'try_begin', f'eq omcs_od_kind {k}', f'overlay_set_color reg20 {O.RED}', 'end_try')],
          *text('omcs_ot_ownl', 66, 587), *O.size(920), *O.color(O.MUTED),
          *[x for k in range(len(D.OWNS_)) for x in (*tbutton(f'omcs_oo_{k}', 128 + 122 * k, 587, TAB + 4 + k, 114), 'try_begin', f'eq :l9 {k}', f'overlay_set_color reg20 {O.RED}', 'end_try')],
          ELSE, 'try_begin', *siege, *text('omcs_ot_nsiege', 66, 609), ELSE, f'eq omcs_od_cmd {C.CMD_ATTACK}', *text('omcs_ot_natt', 66, 609), ELSE, *text('omcs_ot_nreg', 66, 609), 'end_try', *O.size(920), *O.color(O.MUTED), 'end_try',
          'try_begin', f'eq omcs_od_cmd {C.CMD_PATROL}', f'val_clamp omcs_od_rad 0 {len(D.RADII)}', *A.disp('omcs_od_rad', len(D.RADII), lambda k: [f'assign reg1 {D.RADII[k]}']), *text('omcs_ot_rad', 830, 587, 8), *O.size(920), *tbutton('omcs_ls_next', 844, 587, UT + ROWS + 1, 92), 'end_try',
          'assign reg1 :l0', 'store_add reg2 omcs_od_page 1', 'assign reg3 :l1', *text('omcs_ot_n', 934, 631, O.TF_RIGHT), *O.size(880), *O.color(O.MUTED), 'try_begin', 'eq :l0 0', *text('omcs_ot_none', 500, 366, O.TF_CENTER), *O.color(O.WELL_TEXT), 'end_try', f'store_mul :l4 omcs_od_page {ROWS}']
    for r in range(ROWS):
        ld += ['try_begin', f'store_add :l5 :l4 {r}', '!ge :l5 :l0', *A.at(':l6', D.OD_AT, ':l5'), *A.at('reg1', D.OD_KEY, ':l5'), 'str_store_party_name 1 :l6', 'store_faction_of_party :l7 :l6', 'str_store_faction_name 2 :l7',
               'try_begin', *town, *row('omcs_ot_row', 'l', 498 - 38 * r, UT + r, ['eq :l6 omcs_od_sel']), ELSE, *siege, 'call_script omcs_sg_def :l6', 'assign reg2 reg1', *A.at('reg1', D.OD_KEY, ':l5'), *row('omcs_ot_rows', 'l', 498 - 38 * r, UT + r, ['eq :l6 omcs_od_sel']), ELSE, 'party_get_num_companions reg2 :l6', *row('omcs_ot_rowp', 'l', 498 - 38 * r, UT + r, ['eq :l6 omcs_od_sel']), 'end_try', *O.size(920), 'end_try']
    ld += ['try_begin', 'gt omcs_od_page 0', *tbutton('gs_prev', 394, 178, UT + ROWS + 2, 96), 'end_try', 'store_sub :l8 :l1 1', 'try_begin', '!ge omcs_od_page :l8', *tbutton('gs_next', 510, 178, UT + ROWS + 3, 96), 'end_try',
           'assign :l10 0', 'str_store_string 1 qstr_oso_omcs_ot_pick',
           'try_begin', 'gt :l0 0',
           *O.icon(mesh, place, 'order', 222, 27, 36), *gbutton('omcs_ot_go', 350, 24, UT + ROWS + 4, 190, 42), *gbutton('omcs_ot_back', 650, 24, UT + ROWS + 5, 190, 42),
           ELSE, 'assign omcs_od_sel -1', 'str_clear 1', *gbutton('omcs_ot_back', 500, 24, UT + ROWS + 5, 190, 42), 'end_try',
           'try_begin', 'gt omcs_od_sel 0', 'party_is_active omcs_od_sel', 'assign :l10 1',
           'try_begin', *siege, f'call_script omcs_od_siege {i_} omcs_od_sel', 'try_begin', 'eq omcs_gr_mode 1', 'assign :l31 reg2', 'assign :l32 reg3', 'call_script omcs_gr_power omcs_gr_sel', 'assign reg1 reg0', 'assign reg2 :l31', 'assign reg3 :l32', 'end_try', *text('omcs_ot_pow', 412, 96), *O.size(880), *O.color(O.MUTED), 'end_try',
           'str_store_party_name 1 omcs_od_sel', 'str_store_string 1 qstr_oso_omcs_ot_sel', 'end_try',
           'create_text_overlay reg20 1 0', 'try_begin', 'eq :l10 1', 'try_begin', *siege, *place(412, 126), ELSE, *place(412, 114), 'end_try', *O.size(920), ELSE, *place(412, 114), *O.size(900), *O.color(O.MUTED), 'end_try', *keep(st)]
    ev = ['store_trigger_param_1 :l0', *[x for k in range(len(D.KINDS_)) for x in on(TAB + k, ['!eq :l2 -1', f'assign omcs_od_kind {k}', 'assign omcs_od_page 0', 'assign omcs_od_sel -1', me])],      # 탭을 바꾸면 선택도 비운다(최종 검수 OMCS-C04)
          *[x for k in range(len(D.OWNS_)) for x in on(TAB + 4 + k, ['!eq :l2 -1', f'troop_set_slot {S3} {D.OD_OWN} {k}', 'assign omcs_od_page 0', 'assign omcs_od_sel -1', me])], *on(UT + ROWS + 1, ['!eq :l2 -1', 'val_add omcs_od_rad 1', f'val_mod omcs_od_rad {len(D.RADII)}', me]),
          *on(UT + ROWS + 2, ['!eq :l2 -1', 'val_sub omcs_od_page 1', 'assign omcs_od_sel -1', me]), *on(UT + ROWS + 3, ['!eq :l2 -1', 'val_add omcs_od_page 1', 'assign omcs_od_sel -1', me]),
          *[x for r in range(ROWS) for x in on(UT + r, ['!eq :l2 -1', f'store_mul :l3 omcs_od_page {ROWS}', f'val_add :l3 {r}', *A.at('omcs_od_sel', D.OD_AT, ':l3'), me])],
          *on(UT + ROWS + 4, ['!eq :l2 -1', 'try_begin', 'assign :l6 0', 'try_begin', 'gt omcs_od_sel 0', 'party_is_active omcs_od_sel', 'assign :l6 1', 'end_try', 'eq :l6 0',
                              f'troop_get_slot :l5 {O.STORE} {st}', 'overlay_set_text :l5 qstr_oso_omcs_gxw_11', ELSE,
                              'assign :l7 0', *A.disp('omcs_od_rad', len(D.RADII), lambda k: [f'assign :l7 {D.RADII[k]}']),
                              # 작전 그룹의 임무와 집결지도 이 화면에서 고른다
                              'try_begin', 'gt omcs_gr_mode 0', 'try_begin', 'eq omcs_gr_mode 1', 'call_script omcs_gr_order omcs_gr_sel omcs_od_cmd omcs_od_sel :l7', ELSE, 'call_script omcs_gr_rally omcs_gr_sel omcs_od_sel', 'end_try', 'assign :l6 reg0', 'try_begin', 'eq :l6 0', 'call_script omcs_gr_name omcs_gr_sel', 'str_store_string 3 qstr_omcs_oc_0', *A.disp('omcs_od_cmd', len(D.NAMES_CMD), lambda n: [f'str_store_string 3 qstr_omcs_oc_{n}']), 'try_begin', 'eq omcs_gr_mode 1', f'display_message qstr_oso_omcs_gd_set {O.NOTE_NEWS}', ELSE, f'display_message qstr_oso_omcs_gd_rset {O.NOTE_NEWS}', 'end_try', 'assign omcs_gr_mode 0', 'start_presentation prsnt_omcs_group',
                              ELSE, f'troop_get_slot :l5 {O.STORE} {st}', *[x for k in (3, 8, 9, 10, 11, 17) for x in ('try_begin', f'eq :l6 {k}', f'overlay_set_text :l5 qstr_oso_omcs_gxw_{k}', 'end_try')], 'end_try',
                              ELSE, f'call_script omcs_order_set {i_} omcs_od_cmd omcs_od_sel :l7', 'assign :l6 reg0', 'try_begin', '!eq :l6 0', *why(':l6', st),
                              ELSE, f'store_add :l9 {C.C0} {i_}', 'str_store_troop_name 1 :l9', 'str_store_string 3 qstr_omcs_oc_0', *A.disp('omcs_od_cmd', len(D.NAMES_CMD), lambda n: [f'str_store_string 3 qstr_omcs_oc_{n}']), f'display_message qstr_omcs_od_set {O.NOTE_NEWS}', f'start_presentation {ORDERS}', 'end_try', 'end_try', 'end_try']),
          *on(UT + ROWS + 5, back)]
    out[TARGET] = (ld, ['try_begin', 'key_clicked 1', *back, 'end_try'], ev)
    return out
