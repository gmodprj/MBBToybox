"""OMCS 화면(P24: 본부, 설정, 수치 설정). OSO 화면 도구(oso_patch.ui_kit)를 그대로 쓴다. 문구 키 'omcs_x' → qstr_omcs_x."""
import re
import oso_patch as O
import omcs_core as C
import omcs_cmd as M
import omcs_ui_cmd as K
import omcs_army as A
import omcs_ui_army as KA
import omcs_order as D
import omcs_ui_order as KO
import omcs_ai as AI
import omcs_gear as G
import omcs_siege as SG
import omcs_lord as LD
import omcs_group as GR
import omcs_growth as GW
import omcs_preset as PSO

HQ, SETTINGS, CONFIG = 'prsnt_omcs_hq', 'prsnt_omcs_settings', 'prsnt_omcs_config'
NEW_PRSNT = [HQ, SETTINGS, CONFIG] + K.NEW_PRSNT + KA.NEW_PRSNT + KO.NEW_PRSNT + [AI.SCREEN, G.SCREEN] + LD.NEW_PRSNT + GR.NEW_PRSNT + GW.NEW_PRSNT
U = 1000                       # trp_oso_store_1 화면 슬롯: 1000~1019 본부, 1040 OSO 설정의 버튼, 1050~ 설정
ENTRY_SLOT, SET_UI = 1040, 1050
CF_CLEAN = 20                  # 확인 패널 번호(oso_confirm)
ELSE = 'else_try_begin'
BUTTONS = [('cmd', '지휘관 관리', 'any'), ('army', '군대 관리', 'any'), ('order', '군사 명령', 'any'), ('group', '작전 관리', 'any'), ('lord', '영주 관리', 'king'), ('budget', '군사 예산', 'sh')]
OPEN = {'cmd': K.LIST, 'army': KA.ARMIES, 'order': KA.ARMIES, 'group': GR.GROUPS, 'lord': LD.LORDS, 'budget': K.BUDGET}        # 화면이 있는 버튼
MODES = ['독립 왕국', '봉신', '용병', '무소속']
TEXTS = [
    ('title', '군사 지휘 본부'), ('head', '기사단장: {s1}'), ('mode', '국가 상태: {s1}'), ('lv', '군사 본부 {reg1}등급 (모집 계급: {s1}까지)'), ('quarters', '지휘관 숙소 {reg1}등급'),
    ('n_cmd', '지휘관 {reg1}/{reg2}명'), ('n_army', '군대 {reg1}개'), ('n_troop', '총 병력 {reg1}명'), ('n_elite', '정예 병력 {reg1}명'), ('n_act', '작전 중 {reg1}개'), ('n_wait', '대기 중 {reg1}개'),
    ('budget', '군사 예산 {reg1} 디나르'), ('funds', '기사단 자금 {reg1} 디나르'), ('susp', '유지비 부족: 새 모집과 승급을 할 수 없습니다'),
    ('status', '버튼을 누르면 해당 화면으로 갑니다.'), ('status_r', '야영지에서는 조회와 명령만 할 수 있습니다.'),
    ('soon', '그룹 생성을 눌러 새 작전 그룹을 만듭니다.'), ('at_sh', '{s0}: 요새에서만 할 수 있습니다.'), ('need_king', '{s0}: 독립 왕국의 국왕일 때만 할 수 있습니다.'),
    ('back', '기사단 본부로'), ('back_r', '야영지로'), ('camp', '기사단 군사 지휘'),
    ('no_off', '군사 지휘 기능이 꺼져 있습니다 (설정에서 켭니다).'), ('no_hq', '군사 본부가 없습니다 (시설에서 1등급 이상 건설).'), ('no_use', '지금은 군사 지휘 본부를 열 수 없습니다.'),
    ('open_set', '군사 지휘 설정'), ('set_title', '군사 지휘 설정'), ('set_on', '군사 지휘 기능 사용'),
    ('set_note', '끄면 군사 지휘 본부가 닫히고 군대는 요새로 돌아와 기다립니다. 기록은 남습니다.'), ('set_cfg', '수치 설정'), ('set_clean', '군사 지휘 정리'),
    ('clean_note', '정리: 영주 해임, 군대 해산, 지휘관 퇴역을 차례로 하고 기능을 끕니다.'),
    ('cf_clean', '지휘관 {reg1}명과 군대 {reg2}개를 모두 정리합니다.^병력은 요새 주둔군으로 가고, 되돌릴 수 없습니다.'),
    ('clean_done', '군사 지휘를 모두 정리했습니다.'), ('clean_left', '전투 중인 지휘관 {reg1}명이 남았습니다. 전투가 끝난 뒤 다시 하십시오.'),
    ('cfg_common', '공용'), ('hq_pend', '보충 승인을 기다리는 군대 {reg1}개'),
    ('cfg_title', '군사 지휘 수치 설정'), ('cfg_note', '바꾼 값은 바로 저장됩니다 (모든 세이브 공용).'), ('cfg_file', '{!}omcsconfig'),
    *[(f'b_{k}', v) for k, v, _ in BUTTONS], *[(f'm_{i}', v) for i, v in enumerate(MODES)],
    ('open_set_desc', '지휘관 모집, 승급, 예산 수치 조정')]
O.TEXT_OF.update({f'omcs_{k}': v for k, v in TEXTS})


def fix(ops):
    return [x.replace('qstr_oso_omcs_', 'qstr_omcs_') for x in ops]


# 수치 설정의 쪽 제목(쪽 번호 순서): 계급 5쪽, 공용, 공성, 성장, 승급 조건 2쪽. OSO 설정 화면 생성기(oso_screens.cfg_presentation)는 0쪽에 cfg_pg0, n쪽(1~)에
# 시설 이름 qstr_oso_fn_<FACILITIES[n-1]>을 제목으로 쓰고, conv가 그것을 이 표의 이름으로 바꾼다. 표를 넘는 쪽은 바뀌지 않아 OSO 시설 이름이 제목으로 나온다
CFG_TITLES = [*[f'qstr_oso_rank_{i}' for i in range(len(C.RANKS))], 'qstr_omcs_cfg_common', *[f'qstr_omcs_cfg_{q}' for q in ('siege', 'gw', 'rk1', 'rk2')]]


def check_cfg_pages(P):
    """매개변수 표 P의 쪽 수를 돌려준다. 쪽 제목 표(CFG_TITLES)가 다루는 쪽 수를 넘으면 멈춘다(수정 지시서 5 OMCS-C05)."""
    n = max((x[5] for x in P if x[5] >= 0), default=-1) + 1
    if n > len(CFG_TITLES) or len(CFG_TITLES) - 1 > len(O.FACILITIES):
        raise O.PortError(f'OMCS 수치 설정이 {n}쪽인데 쪽 제목은 {len(CFG_TITLES)}쪽까지만 있다(omcs_ui.CFG_TITLES에 제목을 더해야 한다)')
    return n


def conv(ops):
    """oso_patch의 설정 생성기 결과를 OMCS 이름으로."""
    m = {'qstr_oso_cfg_pg0': CFG_TITLES[0], 'qstr_oso_cfg_title': 'qstr_omcs_cfg_title', 'qstr_oso_cfg_note': 'qstr_omcs_cfg_note', 'qstr_oso_cfg_file': 'qstr_omcs_cfg_file',
         'oso_cfg_save': 'omcs_cfg_save', 'oso_cfg_default': 'omcs_cfg_default', O.CONFIG: CONFIG, O.SETTINGS: SETTINGS,
         **{f'qstr_oso_fn_{O.FACILITIES[i - 1]}': CFG_TITLES[i] for i in range(1, len(CFG_TITLES))}}

    def word(w):
        if w in m:
            return m[w]
        return re.sub(r'^qstr_oso_(ck|cl)_', r'qstr_omcs_\1_', re.sub(r'^oso_c_', 'omcs_c_', w))
    return [' '.join(word(w) for w in x.split()) for x in ops]


def cfg_scripts(P):
    return {k.replace('oso_', 'omcs_'): conv(v) for k, v in O.cfg_scripts(P).items()}


def all_texts(P):
    return TEXTS + O.cfg_texts(P) + M.TEXTS + K.TEXTS + A.TEXTS + KA.TEXTS + D.TEXTS + KO.TEXTS + AI.TEXTS + AI.UTEXTS + G.TEXTS + G.UTEXTS + SG.TEXTS + LD.TEXTS + LD.UTEXTS + GR.TEXTS + GR.UTEXTS + GW.TEXTS + GW.UTEXTS + PSO.TEXTS


# 2차 최종 검수에서 더한 문구. 17단계 문구 목록의 맨 끝에 붙는다(omcs_patch). 새 문구는 이 목록 끝에만 더한다
TEXTS_F2 = [('ar_new_free', '{s1}: 군대를 편성했습니다. (병력 {reg1}명)'), ('ar_fill_free', '{s1}: 병력 {reg1}명을 보충했습니다.'),
            ('rc_done_free', '{s1} ({s2}): 지휘관으로 모집했습니다.'), ('gw_rank_free', '{s1}: {s2}(으)로 승급했습니다.'),
            ('bg_cap', '군사 예산이 상한(10억 디나르)이라 더할 수 없습니다.')]


def presentations(P, mesh, sk):
    check_cfg_pages(P)

    def place(x, y, ov='reg20'):
        return [f'position_set_x 1 {x}', f'position_set_y 1 {y}', f'overlay_set_position {ov} 1']

    def text(q, x, y, flags=O.TF_LEFT):
        return [f'create_text_overlay reg20 qstr_oso_{q} {flags}', *place(x, y)]

    def keep(s):
        return [f'troop_set_slot {O.STORE} {s} reg20']
    reset, _, tbutton, gbutton, panel, on, ptext = O.ui_kit(mesh, text, place, keep)
    ok_s, cancel_s = O.CONFIRM_SLOTS
    red = O.color(O.RED)
    danger = O.color(0xA01818)

    def names(reg, s, pre, n):
        return [x for i in range(n) for x in ('try_begin', f'eq {reg} {i}', f'str_store_string {s} qstr_oso_{pre}{i}', 'end_try')]

    def sm(k):
        return f'troop_get_slot reg1 {C.S3} {C.SUM + k}'
    # ---- 본부. 문구: 머리(기사단·국가 상태·등급), 요약, 버튼 6개, 상태 줄
    ld = ['presentation_set_duration 999999', 'set_fixed_point_multiplier 1000', *reset([U + k for k in range(10)] + [ok_s, cancel_s]),
          'call_script omcs_avail', 'try_begin', '!eq reg0 0', 'presentation_set_duration 0', 'end_try',
          'call_script omcs_validate', 'call_script omcs_summary', 'call_script oso_validate 0', 'assign :l10 reg3', 'call_script omcs_mode', 'assign :l11 reg0',
          *O.frame(mesh, place, 'cmd', foot=True),
          *O.card(mesh, place, 50, 586, 900, 82),
          *O.card(mesh, place, 50, 420, 435, 154), *O.card(mesh, place, 515, 420, 435, 154),
          *O.card(mesh, place, 50, 178, 900, 194),
          *[x for i, (k, _, _) in enumerate(BUTTONS) for x in O.icon(mesh, place, k, 86 + 300 * (i % 3), 315 - 60 * (i // 3), 38)], *O.icon(mesh, place, 'preset', 86, 195, 38),
          *text('omcs_title', 500, 690, O.TF_CENTER | O.TF_OUTLINE), 'str_store_faction_name 1 :l10', *text('omcs_head', 66, 634), *names(':l11', 1, 'omcs_m_', 4), *text('omcs_mode', 530, 634),
          'assign :l12 oso_lv_warhq', 'val_sub :l12 1', f'val_clamp :l12 0 {len(C.RANKS)}', *names(':l12', 1, 'rank_', len(C.RANKS)), 'assign reg1 oso_lv_warhq', *text('omcs_lv', 66, 600),
          'assign reg1 oso_lv_quarters', *text('omcs_quarters', 530, 600),
          sm(0), f'assign reg2 {C.N_CMD}', *text('omcs_n_cmd', 66, 538), sm(1), *text('omcs_n_army', 66, 504), sm(2), *text('omcs_n_troop', 66, 470), sm(3), *text('omcs_n_elite', 66, 436),
          sm(4), *text('omcs_n_act', 531, 538), sm(5), *text('omcs_n_wait', 531, 504), 'assign reg1 omcs_budget', *text('omcs_budget', 531, 470), 'assign reg1 oso_funds', *text('omcs_funds', 531, 436),
          'try_begin', '!eq oso_suspended 0', *text('omcs_susp', 60, 384), *red, 'end_try',
          'call_script omcs_pending', 'try_begin', 'gt reg0 0', 'assign reg1 reg0', *text('omcs_hq_pend', 530, 384), *red, 'end_try',
          *[x for i, (k, _, _) in enumerate(BUTTONS) for x in gbutton(f'omcs_b_{k}', 214 + 300 * (i % 3), 312 - 60 * (i // 3), U + i, 186, 44)], *gbutton('omcs_ps_hq', 214, 192, U + 8, 186, 44),
          'try_begin', 'eq omcs_remote 0', *text('omcs_status', 664, 203, O.TF_CENTER), *O.size(880), *O.color(O.MUTED), *keep(U + 6), *gbutton('omcs_back', 500, 24, U + 7, 190, 42),
          ELSE, *text('omcs_status_r', 664, 203, O.TF_CENTER), *O.size(880), *O.color(O.MUTED), *keep(U + 6), *gbutton('omcs_back_r', 500, 24, U + 7, 190, 42), 'end_try']
    leave = ['try_begin', 'eq omcs_remote 0', f'start_presentation {O.HQ}', ELSE, 'presentation_set_duration 0', 'end_try']
    rn = ['try_begin', 'key_clicked 1', *leave, 'end_try']
    ev = ['store_trigger_param_1 :l0', f'troop_get_slot :l5 {O.STORE} {U + 6}']
    for i, (k, _, where) in enumerate(BUTTONS):
        act = [f'str_store_string 0 qstr_omcs_b_{k}', 'assign :l6 0']
        if where != 'any':
            act += ['try_begin', '!eq omcs_remote 0', 'str_store_string 0 qstr_omcs_at_sh', 'assign :l6 1', 'end_try']
        if where == 'king':
            act += ['try_begin', 'eq :l6 0', 'call_script omcs_mode', f'!eq reg0 {C.MODE_KING}', 'str_store_string 0 qstr_omcs_need_king', 'assign :l6 1', 'end_try']
        ev += on(U + i, [*act, *(['try_begin', 'eq :l6 0', 'assign oso_confirm 0', *(['assign omcs_ls_page 0'] if k == 'cmd' else ['assign omcs_al_page 0', 'assign omcs_cp_back 0'] if k in ('army', 'order') else ['assign omcs_ld_page 0'] if k == 'lord' else ['assign omcs_gp_page 0'] if k == 'group' else []), f'start_presentation {OPEN[k]}', ELSE, 'overlay_set_text :l5 0', 'end_try'] if k in OPEN else
                                ['try_begin', 'eq :l6 0', 'str_store_string 0 qstr_omcs_dt_soon', 'end_try', 'overlay_set_text :l5 0'])])      # 화면이 없는 버튼의 안내(지금은 그런 버튼이 없다): 같은 글의 dt_soon을 쓴다. soon 레코드는 작전 관리의 안내로 다시 쓴다(DSN-37)
    ev += on(U + 7, leave)
    ev += on(U + 8, ['assign oso_confirm 0', 'call_script oso_ps_open 2 0 0'])       # OSO_23 군대 프리셋
    out = {HQ: (ld, rn, ev)}
    # ---- 설정
    s = SET_UI
    me = f'start_presentation {SETTINGS}'
    back = f'start_presentation {O.SETTINGS}'
    small = O.size(850)
    ld = ['presentation_set_duration 999999', 'set_fixed_point_multiplier 1000', *reset([s + k for k in range(6)] + [ok_s, cancel_s]),
          *O.frame(mesh, place, 'settings', foot=True),
          *text('omcs_set_title', 500, 690, O.TF_CENTER | O.TF_OUTLINE),
          'try_begin', f'eq oso_confirm {CF_CLEAN}', 'call_script omcs_summary', f'troop_get_slot reg2 {C.S3} {C.SUM + 1}', sm(0), *panel(ptext('omcs_cf_clean')),
          ELSE,
          *O.card(mesh, place, 120, 446, 760, 174), *O.card(mesh, place, 120, 210, 760, 216),
          *O.icon(mesh, place, 'settings', 357, 344, 36), *O.icon(mesh, place, 'clear', 357, 244, 36, O.RED),      # DSN-33: 위험 버튼(군사 지휘 정리)의 아이콘은 붉은색
          f'create_check_box_overlay reg20 {mesh["mesh_checkbox_off"]} {mesh["mesh_checkbox_on"]}', *place(160, 574), *keep(s),
          'store_sub :l0 1 omcs_off', 'val_clamp :l0 0 2', 'overlay_set_val reg20 :l0',
          *text('omcs_set_on', 200, 568),
          # 치트 사용(OSO2-U03): 기사단 요새 설정 화면과 같은 값. 켜면 같은 치트 화면을 여는 버튼
          f'create_check_box_overlay reg20 {mesh["mesh_checkbox_off"]} {mesh["mesh_checkbox_on"]}', *place(524, 574), *keep(s + 4), 'overlay_set_val reg20 oso_cheat', *text('set_cheat', 560, 568),
          'try_begin', 'eq oso_cheat 1', *tbutton('ch_open', 700, 568, s + 5, 96), 'end_try',
          *text('omcs_set_note', 160, 514), *small, *O.color(O.MUTED), *text('omcs_clean_note', 160, 474), *small, *O.color(O.MUTED),
          *gbutton('omcs_set_cfg', 500, 340, s + 1, 220, 44), *gbutton('omcs_set_clean', 500, 240, s + 2, 220, 44), *danger, *gbutton('set_done', 500, 24, s + 3, 180, 42), 'end_try']
    rn = ['try_begin', 'key_clicked 1', 'try_begin', 'gt oso_confirm 0', 'assign oso_confirm 0', me, ELSE, back, 'end_try', 'end_try']
    ev = ['store_trigger_param_1 :l0', 'store_trigger_param_2 :l1', 'try_begin', 'eq oso_confirm 0',
          *on(s, ['store_sub omcs_off 1 :l1', 'val_clamp omcs_off 0 2']), *on(s + 1, [f'troop_set_slot {O.STORE} {O.CFG_PAGE_SLOT} 0', f'start_presentation {CONFIG}']),
          *on(s + 2, [f'assign oso_confirm {CF_CLEAN}', me]), *on(s + 3, [back]),
          *on(s + 4, [*O.CH.USE_ACTS, me]), *on(s + 5, [f'start_presentation {O.CH.PRSNT}']),
          ELSE, *on(ok_s, ['assign oso_confirm 0', 'call_script omcs_cleanup', 'assign reg1 reg0', 'try_begin', 'eq reg1 0', f'display_message qstr_omcs_clean_done {O.NOTE_NEWS}',
                           ELSE, f'display_message qstr_omcs_clean_left {O.NOTE_BAD}', 'end_try', me]), *on(cancel_s, ['assign oso_confirm 0', me]), 'end_try']
    out[SETTINGS] = (ld, rn, ev)
    out[CONFIG] = tuple(conv(x) for x in O.cfg_presentation(P, mesh, text, place, keep, 'settings'))      # 제목 아이콘 = 이 설정 화면의 '수치 설정' 버튼 아이콘(DSN-34)
    out.update(K.presentations(mesh, place, text, keep, sk, HQ))
    out.update(KA.presentations(mesh, place, text, keep, HQ))
    out.update(KO.presentations(mesh, place, text, keep, KA.ARMY))
    out.update(AI.presentation(mesh, place, text, keep, KO.ORDERS))
    out.update(G.presentation(mesh, place, text, keep, K.DETAIL))
    out.update(LD.presentations(mesh, place, text, keep, HQ, K.DETAIL))
    out.update(GR.presentations(mesh, place, text, keep, HQ, KA.ARMIES, KA.ARMY))
    out.update(GW.presentations(mesh, place, text, keep, K.DETAIL, K.LIST))
    # ---- OSO 설정 화면의 버튼
    entry_ld = [*O.icon(mesh, place, 'cmd', 357, 333, 36), *gbutton('omcs_open_set', 500, 330, ENTRY_SLOT, 220, 42), *text('omcs_open_set_desc', 632, 339), *O.size(860), *O.color(O.MUTED)]
    entry_ev = on(ENTRY_SLOT, ['assign oso_confirm 0', me])
    return {k: tuple(fix(x) for x in v) for k, v in out.items()}, fix(entry_ld), fix(entry_ev)
