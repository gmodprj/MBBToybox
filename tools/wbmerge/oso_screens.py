"""OSO 생성기: 화면(presentation) 생성. 조립과 실행은 oso_patch.py(모두 거기서 다시 내보낸다)."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from oso_const import *  # noqa: E402,F401,F403
from oso_ui import *  # noqa: E402,F401,F403
from oso_scripts import *  # noqa: E402,F401,F403
import oso_orders as OD  # noqa: E402


def cfg_presentation(P, mesh, text, place, keep, ic='stats', skip=0):
    """P10 설정 화면(오버레이 470~499): 쪽마다 수치 줄(이름·숫자 상자·기본값과 범위), 이전·다음 쪽, 이 쪽 기본값, 모두 기본값, 완료."""
    reset, head, tbutton, gbutton, panel, on, ptext = ui_kit(mesh, text, place, keep)
    row, num, on_num = ui_ext(mesh, text, place, keep)
    U_ = CFG_UI - UI_SLOT
    sl = lambda k: U_ + k  # noqa: E731
    me = f'start_presentation {CONFIG}'; ok_s, cancel_s = CONFIRM_SLOTS
    danger = color(0xA01818)        # 위험 버튼의 글자색(이 쪽 기본값·모두 기본값, DSN-19)
    CFG_P = 32        # 줄 간격(DSN-28): 14줄의 마지막 줄 바탕(y - 2)이 190
    P = [x for x in P if x[5] >= 0]
    pages = sorted({pg for *_, pg in P}); n = len(pages)
    rows = {pg: [x for x in P if x[5] == pg] for pg in pages}
    if max(len(r) for r in rows.values()) > CFG_ROWS:
        raise PortError('설정 한 쪽 줄 수가 화면 줄 수를 넘는다')
    title = lambda pg: ('str_store_string 1 qstr_oso_cfg_pg0' if pg == 0 else f'str_store_string 1 qstr_oso_cfg_pg_ck{pg - len(FACILITIES) - 2}' if pg > len(FACILITIES) + 1  # noqa: E731  OSO_24 개인 기사단 강화 4쪽
                        else 'str_store_string 1 qstr_oso_cfg_pgop' if pg > len(FACILITIES)
                        else 'str_store_string 1 qstr_oso_cfg_pg_cko' if FACILITIES[pg - 1] == 'cko' else f'str_store_string 1 qstr_oso_fn_{FACILITIES[pg - 1]}')
    ld = ['presentation_set_duration 999999', 'set_fixed_point_multiplier 1000', *reset([sl(k) for k in range(0, 30)] + [ok_s, cancel_s]),
          f'troop_get_slot :l0 {STORE} {CFG_PAGE_SLOT}', f'val_clamp :l0 0 {n}',
          *frame(mesh, place, ic, foot=True), *text('cfg_title', 500, 690, TF_CENTER | TF_OUTLINE), 'try_begin', 'eq oso_confirm 0',      # DSN-34: 제목 아이콘 = 설정 화면의 '수치 설정' 버튼 아이콘(OSO stats, OMCS settings)
          *rule(mesh, place, 50, 636, 900)]
    for pg in pages:
        ld += ['try_begin', f'eq :l0 {pg}']
        for j in range(0, len(rows[pg]), 2):
            ld += plate(mesh, place, 50, 608 - CFG_P * j - 2, 900, 29)
        ld += [title(pg), f'assign reg1 {pg + 1}', f'assign reg2 {n}', *text('cfg_page', 500, 646, TF_CENTER)]
        for j, (k, d, lo, hi, *_r) in enumerate(rows[pg]):
            y = 608 - CFG_P * j
            ld += [*text(f'cl_{k}', 60, y), *size(920), *num(lo, hi + 1, 475, y, sl(j), f'oso_c_{k}', 125),
                   f'assign reg1 {d}', f'assign reg2 {lo}', f'assign reg3 {hi}', f'assign reg4 oso_c_{k}',
                   *text('cfg_range', 610, y), *keep(CFG_RANGE + j), *size(880)]
        if pg > len(FACILITIES) + 1:      # 개인 기사단 강화 4쪽: 단위 설명은 줄 아래에
            ld += [*text('cfg_ck_hint', 60, 232), *size(900), *color(MUTED)]
        ld += ['end_try']
    px, nx = (172, 724) if skip else (60, 836)      # skip: 바깥쪽에 skip쪽씩 건너뛰는 버튼(이전 5, 다음 5)
    ld += ['try_begin', 'gt :l0 0', *tbutton('cfg_prev', px, 646, sl(20), 104), *(tbutton('od_prev5', 60, 646, sl(25), 104) if skip else []), 'end_try',
           'try_begin', f'!ge :l0 {n - 1}', *tbutton('cfg_next', nx, 646, sl(21), 104), *(tbutton('od_next5', 836, 646, sl(26), 104) if skip else []), 'end_try',
           # DSN-28: 기본값 두 버튼은 하단 바, 안내문은 알림 구역 오른쪽(x 370~). 14줄(y 192까지)이 구역 위에 든다
           # 수정 지시서 7 DSN-50: 닫는 버튼(완료)이 맨 오른쪽. 이 쪽 기본값(260), 모두 기본값(500), 완료(740). 붉은 아이콘은 자기 버튼 왼쪽
           *icon(mesh, place, 'reset', 138, 27, 36, RED), *gbutton('cfg_def_page', 260, 24, sl(22), 190, 42), *danger,      # DSN-19: 이 쪽 기본값도 값을 되돌리는 위험 버튼(모두 기본값과 같은 색)
           *icon(mesh, place, 'clear', 378, 27, 36, RED), *gbutton('cfg_def_all', 500, 24, sl(23), 190, 42), *danger,
           *text('cfg_note', NOTE_X, 140), *size(920), *color(MUTED),
           *gbutton('set_done', 740, 24, sl(24), 190, 42),
           # P19(R18) 기본값 확인 패널: 14 이 쪽, 15 모두. 떠 있는 동안 본문(숫자 상자 포함)을 만들지 않는다
           ELSE, 'eq oso_confirm 14', *panel(ptext('cfg_cf_page')), ELSE, 'eq oso_confirm 15', *panel([f'assign reg1 {n}', *ptext('cfg_cf_all'), *color(RED)]), 'end_try']
    rn = ['try_begin', 'key_clicked 1', 'try_begin', 'gt oso_confirm 0', 'assign oso_confirm 0', me, ELSE, f'start_presentation {SETTINGS}', 'end_try', 'end_try']
    ev = ['store_trigger_param_1 :l0', 'store_trigger_param_2 :l1', f'troop_get_slot :l5 {STORE} {CFG_PAGE_SLOT}', 'try_begin', 'eq oso_confirm 0']
    w_lim = 'barracks_limit'; lim_lv = lambda k: int(k[len(w_lim):]) if k.startswith(w_lim) and k[len(w_lim):].isdigit() else 0  # noqa: E731
    for pg in pages:
        ev += ['try_begin', f'eq :l5 {pg}']
        for j, (k, d, lo, hi, *_r) in enumerate(rows[pg]):
            # 최종 검수 OSO-C03: 병영 한도를 바꾸면 oso_cfg_save가 뒤 등급 한도를 따라 올린다. 같은 쪽에 있는 그 줄들의 숫자와 '현재 값' 글자도 고친다
            more = []
            for j2, (k2, d2, lo2, hi2, *_r2) in enumerate(rows[pg]):
                if lim_lv(k) and lim_lv(k2) > lim_lv(k):
                    more += [f'troop_get_slot :l6 {STORE} {UI_SLOT + sl(j2)}',
                             *([f'assign reg19 oso_c_{k2}', 'overlay_set_text :l6 qstr_oso_num'] if hi2 + 1 > 10000 else [f'overlay_set_val :l6 oso_c_{k2}']),
                             f'assign reg1 {d2}', f'assign reg2 {lo2}', f'assign reg3 {hi2}', f'assign reg4 oso_c_{k2}', 'str_store_string 1 qstr_oso_cfg_range',
                             f'troop_get_slot :l6 {STORE} {CFG_RANGE + j2}', 'overlay_set_text :l6 1']
            ev += (on_num if hi >= 10000 else lambda a_, b_, c_, d_, e_: on(a_, e_))(sl(j), lo, hi + 1, f'oso_c_{k}', [f'assign oso_c_{k} :l1', f'val_clamp oso_c_{k} {lo} {hi + 1}', 'call_script oso_cfg_save',
                              f'assign reg1 {d}', f'assign reg2 {lo}', f'assign reg3 {hi}', f'assign reg4 oso_c_{k}', 'str_store_string 1 qstr_oso_cfg_range',
                              f'troop_get_slot :l6 {STORE} {CFG_RANGE + j}', 'overlay_set_text :l6 1', *more])
        ev += ['end_try']
    ev += [*on(sl(20), ['val_sub :l5 1', 'val_max :l5 0', f'troop_set_slot {STORE} {CFG_PAGE_SLOT} :l5', me]),
           *on(sl(21), ['val_add :l5 1', f'val_min :l5 {n - 1}', f'troop_set_slot {STORE} {CFG_PAGE_SLOT} :l5', me]),
           *(on(sl(25), [f'val_sub :l5 {skip}', 'val_max :l5 0', f'troop_set_slot {STORE} {CFG_PAGE_SLOT} :l5', me]) if skip else []),
           *(on(sl(26), [f'val_add :l5 {skip}', f'val_min :l5 {n - 1}', f'troop_set_slot {STORE} {CFG_PAGE_SLOT} :l5', me]) if skip else []),
           *on(sl(22), ['assign oso_confirm 14', me]), *on(sl(23), ['assign oso_confirm 15', me]),
           *on(sl(24), [f'start_presentation {SETTINGS}']), ELSE,
           *on(ok_s, ['try_begin', 'eq oso_confirm 14', *[x for pg in pages for x in ('try_begin', f'eq :l5 {pg}', *[f'assign oso_c_{k} {d}' for k, d, *_r in rows[pg]], 'end_try')],
                      ELSE, 'call_script oso_cfg_default', 'end_try', 'call_script oso_cfg_save', 'assign oso_confirm 0', me]),
           *on(cancel_s, ['assign oso_confirm 0', me]), 'end_try']
    return ld, rn, ev


def p4_presentation(cfg, mesh, text, place, keep):
    """주둔군 화면: 인원/한도, 임금 안내(A36), 레벨 필터, 병종 목록(6줄 쪽 넘김), 정렬·교환 화면·본부로. 슬롯 350~375.
    마지막으로 누른 정렬 기준은 GS_SORT_SLOT에 적어 그 버튼을 붉은 글자로 그린다(DSN-20). 이 화면을 여는 다른 곳(oso_patch의 go·ret·g_cons)이 0으로 지운다."""
    reset, head, tbutton, gbutton, panel, on, ptext = ui_kit(mesh, text, place, keep)
    row, num, on_num = ui_ext(mesh, text, place, keep)
    U = GS_UI - UI_SLOT
    sl = lambda k: U + k  # noqa: E731
    me = f'start_presentation {GARRISON}'
    sel = lambda cond: ['try_begin', *cond, 'overlay_set_color reg20 %d' % 0xAA2200, 'end_try']  # noqa: E731
    flt = ['assign :l30 0', 'assign :l31 1000',
           *[x for i, (a, b) in enumerate(GS_FILTERS) for x in ('try_begin', f'eq oso_gs_filter {i}', f'assign :l30 {a}', f'assign :l31 {b}', 'end_try')]]
    ok_s, cancel_s = CONFIRM_SLOTS
    # 고른 병종 :l20, 인원 :l21, 단위 :l22(1·5·10·전부 -1), 해산할 인원 :l23
    pickd = [f'troop_get_slot :l20 {STORE} {GS_SEL}', 'assign :l21 0', 'try_begin', 'gt :l20 0', f'call_script oso_healthy {SH} :l20', 'assign :l21 reg0',
             f'call_script oso_wounded {SH} :l20', 'val_add :l21 reg0', 'end_try',
             f'troop_get_slot :l22 {STORE} {GS_UNIT}', 'try_begin', 'eq :l22 0', 'assign :l22 1', 'end_try',
             'assign :l23 :l22', 'try_begin', '!ge :l23 0', 'assign :l23 :l21', 'end_try', 'val_min :l23 :l21']
    load = [*head('gs_title'), *reset([sl(k) for k in range(0, 26)] + [ok_s, cancel_s]), *pickd,
            'try_begin', 'eq :l21 0', f'troop_set_slot {STORE} {GS_SEL} 0', 'end_try',      # P19(R22) 고른 병종이 주둔군에서 사라졌으면 선택 없음
            'try_begin', 'eq oso_confirm 11',
            *panel(['str_store_troop_name 1 :l20', 'assign reg1 :l23', *ptext('gs_cf'), *color(RED)]), ELSE,
            *rule(mesh, place, 50, 596, 900),
            *card(mesh, place, 40, 258, 920, 286),
            *list_well(mesh, place, 'l', 474, GS_ROWS, 40),
            *rule(mesh, place, 50, 204, 900),
            *icon(mesh, place, 'force', 222, 27, 36),
            f'party_get_num_companions :l1 {SH}', 'call_script oso_garrison_limit', 'assign reg2 reg0', 'assign reg1 :l1',
            *text('hq_garrison', 560, 640),
            'call_script oso_garrison_wage', 'assign :l2 reg1', 'assign reg1 reg2',
            'try_begin', 'eq :l2 0', *text('gs_free', 60, 608), ELSE, *text('gs_paid', 60, 608), 'end_try',
            *[x for i in range(len(GS_FILTERS)) for x in (*tbutton(f'gs_f{i}', 60 + 166 * i, 556, sl(i), 152), *sel([f'eq oso_gs_filter {i}']))],
            *text('gs_head', 500, 518, TF_CENTER), *color(MUTED), *flt,
            # 조건에 맞는 스택 수 → 쪽 수
            'assign :l3 0', f'party_get_num_companion_stacks :l4 {SH}',
            'try_for_range :l5 0 :l4', f'party_stack_get_troop_id :l6 {SH} :l5', 'store_character_level :l7 :l6',
            'is_between :l7 :l30 :l31', 'val_add :l3 1', 'end_try',
            f'store_add :l8 :l3 {GS_ROWS - 1}', f'val_div :l8 {GS_ROWS}', 'val_max :l8 1', 'store_sub :l9 :l8 1',
            'val_clamp oso_gs_page 0 :l8',
            f'store_mul :l10 oso_gs_page {GS_ROWS}', f'store_add :l11 :l10 {GS_ROWS}',
            'assign :l12 0',
            'try_for_range :l5 0 :l4', f'party_stack_get_troop_id :l6 {SH} :l5', 'store_character_level :l7 :l6',
            'is_between :l7 :l30 :l31',
            'try_begin', 'is_between :l12 :l10 :l11',
            f'party_stack_get_size :l13 {SH} :l5', f'party_stack_get_num_wounded :l14 {SH} :l5', 'call_script oso_troop_wage :l6',
            'str_store_troop_name 1 :l6', 'assign reg4 reg0', 'assign reg1 :l13', 'assign reg2 :l14', 'assign reg3 :l7',
            'store_sub :l15 :l12 :l10', 'val_mul :l15 40', 'store_sub :l15 474 :l15',
            f'store_add :l19 :l15 {ROW_DY}', *row_button(mesh, place, 'l', ':l19', ['eq :l6 :l20']),
            'store_sub :l16 :l12 :l10', f'store_add :l17 :l16 {sl(10)}', f'troop_set_slot {STORE} :l17 reg20', *text('gs_row', ROW_CX['l'], ':l15', TF_CENTER),
            'try_begin', 'eq :l6 :l20', f'overlay_set_color reg20 {ROW_SEL}', 'end_try',
            f'val_add :l16 {GS_ROW_TROOP}', f'troop_set_slot {STORE} :l16 :l6',
            'end_try', 'val_add :l12 1', 'end_try',
            'try_begin', 'eq :l3 0', *text('gs_none', 500, 392, TF_CENTER), *color(WELL_TEXT), 'end_try',
            'store_add reg1 oso_gs_page 1', 'assign reg2 :l8', *text('gs_page', 190, 220, TF_CENTER),
            'try_begin', 'gt oso_gs_page 0', *tbutton('gs_prev', 60, 220, sl(4), 90), 'end_try',
            'try_begin', '!ge oso_gs_page :l9', *tbutton('gs_next', 230, 220, sl(5), 90), 'end_try',
            *text('gs_sort', 490, 220), *[x for m, (bx, k) in enumerate(((566, 6), (694, 25), (822, 9)))      # DSN-20: 마지막으로 누른 정렬 기준은 붉은 글자(필터 버튼의 고른 표시와 같다)
              for x in (*tbutton(f'gs_sort{m}', bx, 220, sl(k), 118), *sel([f'troop_slot_eq {STORE} {GS_SORT_SLOT} {m + 1}']))],
            'try_begin', 'gt :l21 0', 'str_store_troop_name 1 :l20', 'assign reg1 :l21', *text('gs_sel', 370, 166),
            *[x for i, (q, u, bx, bw) in enumerate((('qty_1', 1, 454, 72), ('qty_5', 5, 534, 72), ('qty_10', 10, 614, 72), ('gs_all', -1, 694, 96)))
              for x in (*tbutton(q, bx, 126, sl(20 + i), bw), *sel([f'eq :l22 {u}']))],
            'try_begin', '!troop_is_hero :l20', *icon(mesh, place, 'remove', 804, 123, 32, RED), *tbutton('gs_dismiss', 834, 126, sl(24), 110), *color(0xA01818), 'end_try', ELSE, *text('gs_hint', 370, 166), 'end_try',
            *gbutton('gs_exchange', 350, 24, sl(7), 190, 42), *gbutton('to_hq', 650, 24, sl(8), 190, 42), 'end_try']
    run = ['try_begin', 'key_clicked 1', 'try_begin', 'gt oso_confirm 0', 'assign oso_confirm 0', me, ELSE, f'start_presentation {HQ}', 'end_try', 'end_try']
    ev = ['store_trigger_param_1 :l0', 'try_begin', 'eq oso_confirm 0',
          *[x for i in range(len(GS_FILTERS)) for x in on(sl(i), [f'assign oso_gs_filter {i}', 'assign oso_gs_page 0', me])],
          *on(sl(4), ['val_sub oso_gs_page 1', me]), *on(sl(5), ['val_add oso_gs_page 1', me]),
          *[x for m, k in enumerate((6, 25, 9)) for x in on(sl(k), [f'call_script oso_sort_garrison {m}', f'troop_set_slot {STORE} {GS_SORT_SLOT} {m + 1}', me])],
          *[x for r in range(GS_ROWS) for x in on(sl(10 + r), [f'troop_get_slot :l3 {STORE} {GS_ROW_TROOP + r}', f'troop_set_slot {STORE} {GS_SEL} :l3', me])],
          *[x for i, u in enumerate((1, 5, 10, -1)) for x in on(sl(20 + i), [f'troop_set_slot {STORE} {GS_UNIT} {u}', me])],
          *on(sl(24), ['assign oso_confirm 11', me]),
          # 화면 안에서는 엔진 교환 화면이 열리지 않았다(2026-11-28 게임 내). 요청 표시를 남기고 요새 메뉴로 다시 들어가면 머리가 연다
          *on(sl(7), [f'troop_set_slot {STORE} {EXCHANGE_REQ_SLOT} 1', f'jump_to_menu {MENU}', 'presentation_set_duration 0']),
          *on(sl(8), [f'start_presentation {HQ}']),
          ELSE,
          # 수정 지시서 7 DSN-45: 해산은 스택을 통째로 빼고 남은 인원을 다시 넣어 그 병종이 맨 뒤로 간다. 정렬 표시(1~3)가 남아 있으면 그 기준으로 다시 정렬해 순서와 표시를 맞춘다
          *on(ok_s, [*pickd, 'call_script oso_dismiss :l20 :l23',
                     f'troop_get_slot :l3 {STORE} {GS_SORT_SLOT}', 'try_begin', 'is_between :l3 1 4', 'val_sub :l3 1', 'call_script oso_sort_garrison :l3', 'end_try',
                     'assign oso_confirm 0', me]),
          *on(cancel_s, ['assign oso_confirm 0', me]), 'end_try']
    return load, run, ev


def p7_presentations(cfg, mesh, text, place, keep):
    """훈련 화면(슬롯 400~425): 훈련장 상태, 훈련 대상 4개, 자동 승급 설정(학교 3등급). 창고 화면(430~445): 쪽별 빈칸·열기."""
    reset, head, tbutton, gbutton, panel, on, ptext = ui_kit(mesh, text, place, keep)
    row, num, on_num = ui_ext(mesh, text, place, keep)
    xp = cfg['facilities']['training']['xp_per_level']
    U_ = TR_UI - UI_SLOT; sl = lambda k: U_ + k  # noqa: E731
    me = f'start_presentation {TRAINING}'
    red = 'overlay_set_color reg20 %d' % 0xAA2200
    tr = [*head('tr_title'), *reset([sl(k) for k in range(0, 26)]),
          *rule(mesh, place, 50, 626, 900),
          'try_begin', 'eq oso_suspended 0', 'gt oso_lv_training 0', *card(mesh, place, 50, 392, 900, 224),
          ELSE, *card(mesh, place, 50, 428, 900, 188), 'end_try',
          'try_begin', 'ge oso_lv_school 3', *card(mesh, place, 50, 176, 900, 200),
          ELSE, 'eq oso_suspended 0', 'gt oso_lv_training 0', *card(mesh, place, 50, 316, 900, 60),
          ELSE, *card(mesh, place, 50, 352, 900, 60), 'end_try',
          'try_begin', '!eq oso_suspended 0', *text('tr_susp', 440, 640), red, 'end_try',
          'try_begin', 'gt oso_lv_training 0', 'assign reg1 oso_lv_training', f'store_mul reg2 oso_lv_training {xp}', *text('tr_level', 70, 578),
          ELSE, *text('tr_none', 70, 578), 'end_try',
          *text('tr_target', 70, 534),
          *[x for t in range(4) for x in (*tbutton(f'tr_t{t}', 215 + 130 * t, 534, sl(t), 115),
                                          'try_begin', f'eq oso_train_target {t}', red, 'end_try')],
          *text('tr_minlv', 70, 488), *num(0, 64, 340, 488, sl(10), 'oso_train_minlv'),
          'call_script oso_trainer', 'assign reg3 reg0', 'assign :l30 reg2', 'assign reg2 reg3',
          'try_begin', 'eq oso_tr_npc 0', *text('tr_npc0', 70, 446), ELSE, 'str_store_troop_name 1 oso_tr_npc', 'try_begin', 'eq :l30 1', *text('tr_npc', 70, 446),
          ELSE, *text('tr_npcx', 70, 446), 'end_try', 'end_try', *tbutton('ap_excl_next', 812, 446, sl(12), 120),
          'try_begin', 'eq oso_suspended 0', 'gt oso_lv_training 0', 'call_script oso_train_cost', 'assign reg2 reg0', *text('tr_fee', 70, 406), *keep(sl(11)), 'end_try',   # P19(R10)
          'try_begin', '!ge oso_lv_school 3', 'assign reg1 oso_lv_school',
          'try_begin', 'eq oso_suspended 0', 'gt oso_lv_training 0', *text('ap_locked', 70, 334), ELSE, *text('ap_locked', 70, 370), 'end_try',
          ELSE, *text('ap_head', 70, 338),
          'try_begin', 'eq oso_ap_on 1', *tbutton('ap_on', 720, 300, sl(4), 212), red, ELSE, *tbutton('ap_off', 720, 300, sl(4), 212), 'end_try',
          *text('ap_day', 70, 300), *num(0, 1001, 420, 300, sl(5), 'oso_ap_day'),
          *text('ap_cap', 70, 264), *num(0, 1000001, 420, 264, sl(6), 'oso_ap_cap', 120),
          'assign reg1 oso_ap_cap', *text('ap_cap_now', 560, 264), *keep(sl(13)),
          *text('ap_maxlv', 70, 228), *num(0, 100, 420, 228, sl(7), 'oso_ap_maxlv'),
          'str_store_string 1 qstr_oso_ap_excl_none', 'try_begin', 'gt oso_ap_excl 0', 'str_store_troop_name 1 oso_ap_excl', 'end_try',
          *text('ap_excl', 70, 192), *tbutton('ap_excl_next', 812, 192, sl(8), 120),
          'end_try',
          *gbutton('to_hq', 500, 24, sl(9), 190, 42)]
    tr_run = ['try_begin', 'key_clicked 1', f'start_presentation {HQ}', 'end_try']
    # 제외 병종 바꾸기: 원본 계열 단계의 아래 병종을 차례로(같은 병종은 건너뜀), 끝 다음은 없음
    nxt = ['call_script oso_validate 0', 'call_script oso_lines reg1', f'troop_get_slot :l3 {STORE} {LINE_SLOT}',
           'assign :l4 -1', 'try_for_range :l5 0 :l3', 'eq :l4 -1', 'store_mul :l6 :l5 2', f'val_add :l6 {LINE_SLOT + 1}',
           f'troop_get_slot :l7 {STORE} :l6', 'eq :l7 oso_ap_excl', 'assign :l4 :l5', 'end_try',
           'assign :l8 0', 'store_add :l9 :l4 1', 'try_for_range :l5 :l9 :l3', 'eq :l8 0', 'store_mul :l6 :l5 2', f'val_add :l6 {LINE_SLOT + 1}',
           f'troop_get_slot :l7 {STORE} :l6', '!eq :l7 oso_ap_excl', 'assign :l8 :l7', 'end_try', 'assign oso_ap_excl :l8']
    # 담당자 바꾸기: 부대의 동료를 차례로, 끝 다음은 없음
    nxt_npc = ['party_get_num_companion_stacks :l3 p_main_party', 'assign :l4 -1',
               'try_for_range :l5 0 :l3', 'party_stack_get_troop_id :l6 p_main_party :l5', 'gt oso_tr_npc 0', 'eq :l6 oso_tr_npc', 'assign :l4 :l5', 'end_try',
               'assign :l7 0', 'try_for_range :l5 0 :l3', 'gt :l5 :l4', 'eq :l7 0', 'party_stack_get_troop_id :l6 p_main_party :l5', 'troop_is_hero :l6', '!eq :l6 trp_player',
               f'troop_slot_eq :l6 {OCC_SLOT} {OCC_COMPANION}', 'assign :l7 :l6', 'end_try', 'assign oso_tr_npc :l7']
    tr_ev = ['store_trigger_param_1 :l0', 'store_trigger_param_2 :l1', *on(sl(12), [*nxt_npc, me]),
             *[x for t in range(4) for x in on(sl(t), [f'assign oso_train_target {t}', me])],
             *on(sl(4), ['store_sub oso_ap_on 1 oso_ap_on', 'val_clamp oso_ap_on 0 2', me]),
             *on(sl(5), ['assign oso_ap_day :l1', 'val_clamp oso_ap_day 0 1001']),
             *on_num(sl(6), 0, 1000001, 'oso_ap_cap', ['assign oso_ap_cap :l1', 'val_clamp oso_ap_cap 0 1000001', 'assign reg1 oso_ap_cap', 'str_store_string 1 qstr_oso_ap_cap_now',
                         f'troop_get_slot :l6 {STORE} {UI_SLOT + sl(13)}', 'overlay_set_text :l6 1']),
             *on(sl(7), ['assign oso_ap_maxlv :l1', 'val_clamp oso_ap_maxlv 0 100']),
             *on(sl(8), [*nxt, me]),
             *on(sl(10), ['assign oso_train_minlv :l1', 'val_clamp oso_train_minlv 0 64', 'call_script oso_train_cost', 'assign reg2 reg0',
                              'str_store_string 1 qstr_oso_tr_fee', f'troop_get_slot :l6 {STORE} {UI_SLOT + sl(11)}', '!eq :l6 -1', 'overlay_set_text :l6 1']),
             *on(sl(9), [f'start_presentation {HQ}'])]
    # 창고
    V = ST_UI - UI_SLOT; sv = lambda k: V + k  # noqa: E731
    n_pages = len(STORES)
    st = [*head('sto_title'), *reset([sv(k) for k in range(0, 16)]), 'call_script oso_storage_pages', 'assign :l9 reg0',
          *rule(mesh, place, 50, 588, 900)]
    for k in range(1, n_pages + 1):
        bx = 50 if k <= 5 else 515
        y = 526 - 62 * ((k - 1) % 5)
        st += ['try_begin', f'ge :l9 {k}', *card(mesh, place, bx, y - 12, 435, 50), *icon(mesh, place, 'storage', bx + 256, y - 3, 32), 'end_try']
    note_rows = lambda k_: ['!ge :l9 2'] if k_ == 1 else [f'eq :l9 {k_}'] if k_ < 5 else ['ge :l9 5']  # noqa: E731  왼쪽 열 줄 수(1~5)
    st += ['try_begin', 'gt oso_lv_storage 0', *[x for k_ in range(1, 6) for x in ('try_begin', *note_rows(k_), *card(mesh, place, 50, 514 - 62 * k_, 900, 50), 'end_try')],
           *icon(mesh, place, 'checklist', 209, 27, 36), 'end_try',
           'try_begin', 'gt oso_lv_storage 0', 'assign reg1 oso_lv_storage', 'assign reg2 :l9', *text('sto_level', 60, 602),
           ELSE, *text('sto_none', 60, 602), 'end_try']
    for k in range(1, n_pages + 1):
        bx = 50 if k <= 5 else 515
        y = 526 - 62 * ((k - 1) % 5)
        st += ['try_begin', f'ge :l9 {k}', f'assign reg1 {k}',
               f'store_free_inventory_capacity reg2 {STORES[k - 1]}', f'troop_get_inventory_capacity reg3 {STORES[k - 1]}',
               f'val_sub reg3 {EQUIP_SLOTS}',    # 용량에 장비 칸 10개가 들어 있다(2026-11-28 게임 내: 빈 창고 96 / 106)
               *text('sto_row', bx + 18, y), f'assign reg1 {k}', *tbutton('sto_open', bx + 286, y, sv(k), 132), 'end_try']
    st += ['try_begin', 'gt oso_lv_storage 0', *[x for k_ in range(1, 6) for x in ('try_begin', *note_rows(k_), *text('sto_note', 70, 528 - 62 * k_), *size(920), *color(MUTED), 'end_try')],
           *gbutton('sto_stock', 350, 24, sv(14), 215, 42), 'end_try', *gbutton('to_hq', 650, 24, sv(15), 190, 42)]
    st_run = ['try_begin', 'key_clicked 1', f'start_presentation {HQ}', 'end_try']
    st_ev = ['store_trigger_param_1 :l0',
             *[x for k in range(1, n_pages + 1) for x in on(sv(k), [f'troop_set_slot {STORE} {LOOT_REQ_SLOT} {k}', f'jump_to_menu {MENU}',
                                                                      'presentation_set_duration 0'])],
             *on(sv(14), ['assign oso_confirm 0', f'start_presentation {STOCK}']), *on(sv(15), [f'start_presentation {HQ}'])]
    return (tr, tr_run, tr_ev), (st, st_run, st_ev)


def p17_presentation(cfg, mesh, text, place, keep):
    """창고 재고 화면(910~925): 분류 5줄(개수·팔 수 있는 것·판매가) + 넣기·팔기, 판매 확인 패널."""
    reset, head, tbutton, gbutton, panel, on, ptext = ui_kit(mesh, text, place, keep)
    row, num, on_num = ui_ext(mesh, text, place, keep)
    ok_s, cancel_s = CONFIRM_SLOTS
    U_, n, me = STOCK_UI - UI_SLOT, len(STOCK_NAMES), f'start_presentation {STOCK}'
    get = lambda c, k, dst: f'troop_get_slot {dst} {STORE} {STOCK_N + 3 * c + k}'  # noqa: E731
    ld = [*head('stk_title'), *reset([U_ + k for k in range(16)] + [ok_s, cancel_s]), 'call_script oso_stock_count', 'try_begin', 'eq oso_confirm 0',
          *rule(mesh, place, 50, 626, 900)]
    stk_ic = ('armory', 'equip', 'stable', 'supply', 'storage')
    for c in range(n):
        y = 556 - 58 * c
        ld += [*card(mesh, place, 50, y - 12, 900, 50), *icon(mesh, place, stk_ic[c], 68, y - 4, 34)]
    ld += card(mesh, place, 50, 178, 900, 96)
    for c in range(n):
        y = 556 - 58 * c
        ld += [f'str_store_string 1 qstr_oso_stk_{c}', get(c, 0, 'reg1'), get(c, 1, 'reg2'), get(c, 2, 'reg3'), 'assign :l30 reg2', *text('stk_row', 100, y),
               *tbutton('stk_put', 695, y, U_ + c, 105), 'try_begin', 'gt :l30 0', *tbutton('stk_sell', 825, y, U_ + 5 + c, 105), *color(0xA01818), 'end_try']
    ld += [f'assign reg1 {cfg["facilities"]["storage"]["sell_pct"]}', *text('stk_note', 70, 234), *size(920), *color(MUTED),
           *text('stk_note2', 70, 198), *size(920), *color(MUTED),
           *gbutton('sto_title', 350, 24, U_ + 10, 190, 42), *gbutton('to_hq', 650, 24, U_ + 11, 190, 42), ELSE, 'eq oso_confirm 13', f'troop_get_slot :l31 {STORE} {STOCK_SEL}',
           *panel([x for c in range(n) for x in ('try_begin', f'eq :l31 {c}', f'str_store_string 1 qstr_oso_stk_{c}', get(c, 1, 'reg1'), get(c, 2, 'reg2'), 'end_try')] + ptext('stk_cf')),
           'end_try']
    rn = ['try_begin', 'key_clicked 1', 'try_begin', 'gt oso_confirm 0', 'assign oso_confirm 0', me, ELSE, f'start_presentation {STORAGE}', 'end_try', 'end_try']
    ev = ['store_trigger_param_1 :l0', 'try_begin', 'eq oso_confirm 0',
          *[x for c in range(n) for x in (*on(U_ + c, [f'call_script oso_stock_put {c}', me]), *on(U_ + 5 + c, [f'troop_set_slot {STORE} {STOCK_SEL} {c}', 'assign oso_confirm 13', me]))],
          *on(U_ + 10, [f'start_presentation {STORAGE}']), *on(U_ + 11, [f'start_presentation {HQ}']), ELSE,
          *on(ok_s, [f'troop_get_slot :l3 {STORE} {STOCK_SEL}', 'call_script oso_stock_sell :l3', 'assign oso_confirm 0', me]),
          *on(cancel_s, ['assign oso_confirm 0', me]), 'end_try']
    return ld, rn, ev


def p8_presentation(cfg, mesh, text, place, keep):
    """순찰대 화면(슬롯 450~465): 개수·관리인 안내, 순찰대 줄(병력·포로·상태) + 귀환·해산, 해산 확인 패널, 본부로."""
    reset, head, tbutton, gbutton, panel, on, ptext = ui_kit(mesh, text, place, keep)
    row, num, on_num = ui_ext(mesh, text, place, keep)
    ok_s, cancel_s = CONFIRM_SLOTS
    U_ = PT_UI - UI_SLOT
    sl = lambda k: U_ + k  # noqa: E731
    me = f'start_presentation {PATROL}'
    n = cfg['patrol_max']
    ld = [*head('pt_title'), *reset([sl(k) for k in range(0, 16)] + [ok_s, cancel_s]),
          'call_script oso_patrol_check', 'call_script oso_patrol_list', 'assign :l1 reg0',
          'assign reg1 :l1', f'assign reg2 {n}', *text('pt_count', 60, 602),
          'try_begin', 'eq oso_confirm 0',
          *rule(mesh, place, 50, 588, 900)]
    for k in range(n):
        y = 524 - 80 * k
        ld += ['try_begin', f'gt :l1 {k}', *card(mesh, place, 50, y - 24, 900, 68), *icon(mesh, place, 'remove', 818, y - 4, 32, RED), 'end_try']
    if n > 3:
        raise PortError('관리인 순찰대 줄이 3개를 넘으면 안내 상자와 겹친다')
    ld += [*card(mesh, place, 50, 236, 900, 86),
           'try_begin', 'eq :l1 0', *text('pt_none', 60, 536), 'end_try']
    for k in range(n):
        y = 524 - 80 * k
        ld += ['try_begin', f'gt :l1 {k}', f'troop_get_slot :l5 {STORE} {PATROL_LIST_SLOT + k}',
               'str_store_party_name 1 :l5', 'party_get_num_companions reg1 :l5', 'party_get_num_prisoners reg2 :l5',
               f'party_get_slot :l6 :l5 {PATROL_TARGET_SLOT}', 'get_party_ai_behavior :l7 :l5',
               'try_begin', 'eq :l6 0', 'str_store_string 2 qstr_oso_pt_st_return',
               ELSE, 'str_store_party_name 3 :l6',
               'try_begin', f'eq :l7 {AI_PATROL_PARTY}', 'str_store_string 2 qstr_oso_pt_st_patrol', ELSE, 'str_store_string 2 qstr_oso_pt_st_back', 'end_try',
               'end_try',
               *text('pt_row_top', 70, y + 12), *size(940),
               *text('pt_row_st', 70, y - 14), *size(880), *color(MUTED),
               'try_begin', 'gt :l6 0', *icon(mesh, place, 'home', 684, y - 4, 32, RED), *tbutton('pt_return', 714, y - 1, sl(1 + k), 88), *color(0xA01818), 'end_try',      # DSN-33: 귀환도 병력이 사라지는 동작. 수정 지시서 7 DSN-44: 아이콘도 붉은색
               *tbutton('pt_disband', 848, y - 1, sl(4 + k), 88), *color(0xA01818), 'end_try']
    ld += [*text('pt_note', 70, 258), *size(940), *color(MUTED), *gbutton('to_hq', 500, 24, sl(10), 190, 42),
           ELSE, 'eq oso_confirm 9',
           f'troop_get_slot :l5 {STORE} {PATROL_SEL_SLOT}',
           *panel(['str_store_party_name 1 :l5', 'party_get_num_companions reg1 :l5', 'party_get_num_prisoners reg2 :l5', *ptext('pt_cf_disband'), *color(RED)]),
           ELSE, 'eq oso_confirm 16',
           f'troop_get_slot :l5 {STORE} {PATROL_SEL_SLOT}',
           *panel(['str_store_party_name 1 :l5', 'party_get_num_companions reg1 :l5', 'party_get_num_prisoners reg2 :l5', *ptext('pt_cf_return'), *color(RED)]),
           'end_try']
    rn = ['try_begin', 'key_clicked 1',
          'try_begin', 'gt oso_confirm 0', 'assign oso_confirm 0', me, ELSE, f'start_presentation {HQ}', 'end_try', 'end_try']
    ev = ['store_trigger_param_1 :l0',
          'try_begin', 'eq oso_confirm 0',
          *[x for k in range(n) for x in on(sl(1 + k), [f'troop_get_slot :l3 {STORE} {PATROL_LIST_SLOT + k}',
                                                        f'troop_set_slot {STORE} {PATROL_SEL_SLOT} :l3', 'assign oso_confirm 16', me])],
          *[x for k in range(n) for x in on(sl(4 + k), [f'troop_get_slot :l3 {STORE} {PATROL_LIST_SLOT + k}',
                                                        f'troop_set_slot {STORE} {PATROL_SEL_SLOT} :l3', 'assign oso_confirm 9', me])],
          *on(sl(10), [f'start_presentation {HQ}']),
          ELSE,
          *on(ok_s, [f'troop_get_slot :l3 {STORE} {PATROL_SEL_SLOT}',
                     'try_begin', 'eq oso_confirm 16', 'call_script oso_patrol_return :l3', ELSE, 'call_script oso_patrol_disband :l3', 'end_try',
                     'assign oso_confirm 0', me]),
          *on(cancel_s, ['assign oso_confirm 0', me]),
          'end_try']
    return ld, rn, ev


def p11_presentation(cfg, mesh, text, place, keep):
    """기사단 순찰대 화면(오버레이 560~580): 지휘부·한도, 순찰대 칸 10개(고르기), 고른 순찰대 설정(복귀 기준·반경·임무 4·기준 거점·추적 세력),
    편성 / 복귀해 재편성 / 해산(확인 패널), 본부로."""
    reset, head, tbutton, gbutton, panel, on, ptext = ui_kit(mesh, text, place, keep)
    row, num, on_num = ui_ext(mesh, text, place, keep)
    ok_s, cancel_s = CONFIRM_SLOTS
    U_ = OP_UI - UI_SLOT
    sl = lambda k: U_ + k  # noqa: E731
    me = f'start_presentation {OPATROL}'
    c0, c1 = CENTERS
    red = 'overlay_set_color reg20 %d' % 0xAA2200
    selb = [f'troop_get_slot :l30 {STORE} {OP_SEL_SLOT}', f'val_clamp :l30 0 {OP_MAX}', f'store_mul :l31 :l30 {OP_W}', f'val_add :l31 {OP_BASE}']
    f_ = lambda fld, dst: [f'store_add {dst} :l31 {fld}', f'troop_get_slot {dst} {OPS} {dst}']  # noqa: E731
    setf = lambda fld, val: ['store_add :l29 :l31 %d' % fld, f'troop_set_slot {OPS} :l29 {val}']  # noqa: E731
    mname = lambda src, s_: [x for m in range(5) for x in ('try_begin', f'eq {src} {m}', f'str_store_string {s_} qstr_oso_op_m{m}', 'end_try')]  # noqa: E731
    tile = lambda k: sl(OP_TILE + k)  # noqa: E731

    def status(k, x, y, short, fl, sz):
        """순찰대 k(숫자 또는 변수)의 상태 글: short = 칸(OSO_23 짧은 글), 아니면 고른 순찰대 줄(예전 목록 줄 글)."""
        q = (lambda n: f'op_tile{n}') if short else (lambda n: f'op_row{n}')  # noqa: E731
        st = 'op_ts' if short else 'op_st'
        o = [f'store_mul :l33 {k} {OP_W}', f'val_add :l33 {OP_BASE}', f'troop_get_slot :l34 {OPS} :l33', f'store_add reg1 {k} 1',
             'try_begin', 'gt :l34 0', *alive(':l34', ':l57'),
             'store_add :l35 :l33 %d' % F_STATE, f'troop_get_slot :l35 {OPS} :l35',
             *[x for s_ in (1, 2, 3, 6, 7) for x in ('try_begin', f'eq :l35 {s_}', f'str_store_string 2 qstr_oso_{st}{s_}', 'end_try')]]
        if not short:
            o += ['try_begin', 'ge :l35 2', f'!eq :l35 {ST_RETREAT}', 'store_add :l36 :l33 %d' % F_SAFE, f'troop_get_slot :l36 {OPS} :l36', 'gt :l36 0',
                  'str_store_party_name 3 :l36', 'str_store_string 2 qstr_oso_op_stsafe', 'end_try',
                  'store_add :l36 :l33 %d' % F_MISSION, f'troop_get_slot :l36 {OPS} :l36', *mname(':l36', 5)]
        o += ['party_get_num_companions reg2 :l34', 'store_add :l37 :l33 %d' % F_SIZE, f'troop_get_slot reg3 {OPS} :l37',
              'assign reg4 reg2', 'party_get_num_companion_stacks :l38 :l34',
              'try_for_range :l39 0 :l38', 'party_stack_get_num_wounded :l40 :l34 :l39', 'val_sub reg4 :l40', 'end_try',
              'party_get_num_prisoners reg5 :l34', *text(q(''), x, y, fl),
              ELSE, f'store_add :l37 :l33 {F_SIZE}', f'troop_get_slot reg3 {OPS} :l37', 'gt reg3 0',
              f'store_add :l35 :l33 {F_STATE}', f'troop_get_slot :l35 {OPS} :l35', 'assign :l37 reg3',
              f'call_script oso_op_avail {k}', 'assign reg4 reg0', 'assign reg5 reg1', f'store_add reg1 {k} 1', 'assign reg3 :l37',
              f'store_add :l35 :l33 {F_REST}', f'troop_get_slot :l36 {OPS} :l35', 'store_current_hours :l35', 'val_sub :l36 :l35',
              f'store_add :l35 :l33 {F_STATE}', f'troop_get_slot :l35 {OPS} :l35',
              'try_begin', f'eq :l35 {ST_WAIT}', 'gt :l36 0', 'assign reg4 :l36', *text(q('_rest'), x, y, fl),
              ELSE, f'!eq :l35 {ST_UNPAID}', f'!ge reg3 {cfg["order_patrol"]["min_size"]}', f'assign reg4 {cfg["order_patrol"]["min_size"]}', *text(q('_small'), x, y, fl),
              ELSE, f'eq :l35 {ST_WAIT}', *text(q('_wait'), x, y, fl),
              ELSE, f'eq :l35 {ST_UNPAID}', *text(q('_unpaid'), x, y, fl),
              ELSE, *text(q('_base'), x, y, fl), 'end_try',
              # 수정 지시서 7 DSN-46: 칸의 짧은 글 (빈 자리)·잠김은 흐린 색(고른 칸은 부르는 쪽이 뒤에서 고른 색으로 덮는다). 아래 상세 줄(op_row_*)은 그대로
              ELSE, f'gt :l58 {k}', *text(q('_empty'), x, y, fl), *(color(MUTED) if short else []),
              ELSE, *text(q('_locked'), x, y, fl), *(color(MUTED) if short else []), 'end_try', *size(sz)]
        return o
    ld = [*head('op_title'), *reset([sl(k) for k in range(0, 21)] + [tile(k) for k in range(OP_MAX)] + [sl(OP_TILE + OP_MAX), ok_s, cancel_s]), *selb, 'call_script oso_op_defaults :l30',
          # P19(R9): 정지 중에는 허용 수가 0이므로 머리 줄과 빈 칸은 지휘부 등급 기준(:l58), 편성 버튼만 허용 수(:l32)
          'call_script oso_op_allowed', 'assign :l32 reg0', *op_allow(cfg['facilities']['command'], ':l58', 'oso_lv_command'),
          'assign reg1 oso_lv_command', 'assign reg2 :l58', f'assign reg3 {cfg["order_patrol"]["upkeep_pct"]}', *text('op_head', 60, 614),
          'try_begin', 'eq oso_confirm 0',
          *list_well(mesh, place, 'l', 574, 2, 42),
          *card(mesh, place, 50, 84, 900, 392),
          *rule(mesh, place, 70, 442, 860),
          *f_(F_MISSION, ':l41'), 'try_begin', 'eq :l41 1', *rule(mesh, place, 70, 242, 716), ELSE, *rule(mesh, place, 70, 242, 860), 'end_try',      # 수정 지시서 8 DSN-66
          *icon(mesh, place, 'force', 770, 401, 32),
          *[x for m, ic in enumerate(('compass', 'attack', 'defend', 'follow', 'move')) for x in icon(mesh, place, ic, 114 + 166 * m, 328, 30)],      # 수정 지시서 7 DSN-47: 임무 줄과 함께 4 위로
          'try_begin', '!eq oso_suspended 0', *text('op_susp', 460, 640), red, 'end_try']
    # OSO_23(A132) 순찰대 칸 5 x 2: 칸 글은 짧은 상태, 고른 순찰대의 자세한 상태는 카드 첫 줄
    for k in range(OP_MAX):
        x, y = 50 + 182 * (k % 5), 574 - 42 * (k // 5)
        n, d = mesh['mesh_oso_row_c'], mesh['mesh_oso_row_c_down']
        ld += ['try_begin', f'eq :l30 {k}', f'create_image_button_overlay reg20 {d} {d}', ELSE, f'create_image_button_overlay reg20 {n} {d}', 'end_try',
               'position_set_x 1 1000', 'position_set_y 1 1000', 'overlay_set_size reg20 1', *place(x, y + ROW_DY), *keep(tile(k)),
               *status(k, x + 86, y, True, TF_CENTER, 800),
               'try_begin', f'eq :l30 {k}', f'overlay_set_color reg20 {ROW_SEL}', 'end_try']
    # 고른 순찰대 설정
    ld += [*status(':l30', 70, 450, False, TF_LEFT, 860),
           *f_(F_SIZE, ':l46'), f'store_mul :l47 :l30 {RS_W}', f'val_add :l47 {RS_BASE}', f'troop_get_slot :l48 {OPS} :l47',
           'try_begin', 'gt :l46 0', 'assign reg1 :l46', 'assign reg2 :l48', *text('op_base', 70, 404), ELSE, *text('op_base_none', 70, 404), 'end_try',
           *tbutton('op_roster', 800, 404, sl(3), 130), *tbutton('op_preset', 624, 404, sl(OP_TILE + OP_MAX), 130),      # OSO_23 프리셋 고르기
           *text('op_ret', 70, 365), 'create_number_box_overlay reg20 0 101', *place(348, 365), *keep(sl(5)), *f_(F_RET, ':l40'), 'overlay_set_val reg20 :l40',
           *text('op_radius', 504, 365), 'create_number_box_overlay reg20 1 51', *place(620, 365), *keep(sl(6)), *f_(F_RADIUS, ':l40'), 'overlay_set_val reg20 :l40',
           # 수정 지시서 7 DSN-47: 임무 줄(라벨·버튼·아이콘)을 4 올렸다(앞 y 326). 버튼 아래 끝 325와 아래 줄 고르기 버튼의 위 끝 319 사이 6
           *text('op_mission', 70, 330), *size(920), *f_(F_MISSION, ':l41')]
    for m in range(5):
        ld += [*tbutton(f'op_m{m}', 140 + 166 * m, 330, sl(7 + m if m < 4 else 17), 128), 'try_begin', f'eq :l41 {m}', red, 'end_try']
    ld += [*f_(F_ANCHOR, ':l42'), 'str_store_string 3 qstr_oso_op_fac_none', 'try_begin', 'gt :l42 0', 'str_store_party_name 3 :l42', 'end_try',
           'try_begin', 'eq :l41 4', *f_(F_XC, ':l42'), 'try_begin', 'gt :l42 0', 'str_store_party_name 3 :l42', 'end_try',
           *f_(F_XDAYS, ':l53'), 'assign reg1 :l53', *f_(F_XEND, ':l54'), 'try_begin', 'gt :l54 0', 'store_current_hours :l55', 'val_sub :l54 :l55', 'val_add :l54 23', 'val_div :l54 24', 'val_max :l54 0',
           'assign reg1 :l54', 'end_try', *text('op_xrow', 70, 288), *tbutton('op_pick', 800, 288, sl(18), 130),      # OSO_22 목록에서 고르기
           *text('op_xdays', 70, 250), 'create_number_box_overlay reg20 1 61', *place(348, 250), *keep(sl(19)), 'overlay_set_val reg20 :l53', ELSE,
           *text('op_anchor', 70, 288), *tbutton('op_pick', 800, 288, sl(11), 130), 'end_try',
           'try_begin', 'eq :l41 1', *f_(F_FAC, ':l43'), 'str_store_string 4 qstr_oso_op_fac_none', 'try_begin', 'gt :l43 0', 'str_store_faction_name 4 :l43', 'end_try',
           *text('op_fac', 70, 246), *tbutton('op_next', 800, 246, sl(12), 130), 'end_try',      # 수정 지시서 7 추가 작업 DSN-64: 추적 세력 줄 y 250 -> 246(고르기 버튼 아래 끝 283과 이 버튼 위 끝 277 사이 6. 앞 2)
           *text('op_note', 70, 216), *size(920), *color(MUTED),
           'call_script oso_garrison_wage', 'try_begin', 'eq reg1 0', *text('op_wage', 70, 192), *size(920), *color(RED), 'end_try',
           *f_(F_PARTY, ':l44'), *f_(F_STATE, ':l45')]
    # 기본 인원 앞 6개 병종: 현재/기본, 나머지는 '외 n개 병종'
    for i in range(6):
        ld += ['try_begin', f'gt :l48 {i}', f'store_add :l49 :l47 {1 + 2 * i}', f'troop_get_slot :l50 {OPS} :l49', 'val_add :l49 1',
               f'troop_get_slot :l51 {OPS} :l49', 'assign :l52 0',
               'try_begin', 'gt :l44 0', *alive(':l44', ':l57'), 'call_script oso_healthy :l44 :l50', 'assign :l52 reg0',
               'call_script oso_wounded :l44 :l50', 'val_add :l52 reg0', 'end_try',
               'str_store_troop_name 1 :l50', 'assign reg1 :l52', 'assign reg2 :l51',
               *text('op_entry', 370 + 285 * (i % 2), 165 - 25 * (i // 2)), *size(920), 'end_try']
    ld += ['try_begin', 'gt :l48 6', 'store_sub reg1 :l48 6', *text('op_more', 370, 90), *size(920), *color(MUTED), 'end_try',
           'assign :l56 0',
           'try_begin', 'eq :l44 0', f'ge :l46 {cfg["order_patrol"]["min_size"]}', f'!eq :l45 {ST_UNPAID}', 'gt :l32 :l30',
           *icon(mesh, place, 'add', 92, 27, 36), *gbutton('op_form', 220, 24, sl(13), 190, 42), 'assign :l56 1',
           ELSE, 'gt :l44 0', f'eq :l45 {ST_ACTIVE}',
           *icon(mesh, place, 'home', 92, 27, 36), *gbutton('op_back', 220, 24, sl(14), 190, 42), 'assign :l56 1', 'end_try',
           'try_begin', 'or:gt :l44 0', 'gt :l46 0', f'!eq :l45 {ST_DISBAND}',
           *icon(mesh, place, 'remove', 372, 27, 36, RED), *gbutton('op_disband', 500, 24, sl(15), 190, 42), *color(0xA01818), 'assign :l56 1', 'end_try',
           'try_begin', 'eq :l56 0', *gbutton('to_hq', 500, 24, sl(16), 190, 42), ELSE, *gbutton('to_hq', 780, 24, sl(16), 190, 42), 'end_try',
           ELSE, 'eq oso_confirm 10', 'store_add reg1 :l30 1', *panel(['store_add reg1 :l30 1', *ptext('op_cf_disband')]),
           'end_try']
    rn = ['try_begin', 'key_clicked 1',
          'try_begin', 'gt oso_confirm 0', 'assign oso_confirm 0', me, ELSE, f'start_presentation {HQ}', 'end_try', 'end_try']
    live = [*f_(F_PARTY, ':l44'), 'try_begin', 'gt :l44 0', *setf(F_TARGET, 0), 'call_script oso_op_set_ai :l30', 'end_try']
    # 추적 세력 다음: 지금 번호보다 큰 적대 세력, 없으면 처음부터
    nxt_fac = [*f_(F_FAC, ':l43'), 'call_script oso_op_faction', 'assign :l52 reg0', 'assign :l53 0',
               'try_for_range :l54 1 fac_noble_refugees', 'eq :l53 0', 'gt :l54 :l43', '!eq :l54 :l52', 'store_relation :l55 :l52 :l54', '!ge :l55 0',
               'assign :l53 :l54', 'end_try',
               'try_begin', 'eq :l53 0', 'try_for_range :l54 1 fac_noble_refugees', 'eq :l53 0', '!eq :l54 :l52', 'store_relation :l55 :l52 :l54', '!ge :l55 0',
               'assign :l53 :l54', 'end_try', 'end_try', *setf(F_FAC, ':l53')]
    ev = ['store_trigger_param_1 :l0', 'store_trigger_param_2 :l1', *selb,
          'try_begin', 'eq oso_confirm 0',
          *[x for k in range(OP_MAX) for x in on(tile(k), [f'troop_set_slot {STORE} {OP_SEL_SLOT} {k}', me])],
          *on(sl(3), ['store_add :l2 :l30 1', f'troop_set_slot {STORE} {RS_REQ} :l2', f'jump_to_menu {MENU}', 'presentation_set_duration 0']),
          *on(sl(5), [*setf(F_RET, ':l1')]),
          *on(sl(6), [*setf(F_RADIUS, ':l1'), *live]),
          *[x for m in range(4) for x in on(sl(7 + m), [*setf(F_MISSION, m), *setf(F_XEND, 0), *live, me])],
          *on(sl(17), ['call_script oso_op_xset :l30 0', *live, me]), *on(sl(18), [*f_(F_XC, ':l42'), 'call_script oso_pick_open 2 :l42']),      # OSO_22
          *on(sl(19), [*setf(F_XDAYS, ':l1'), 'call_script oso_op_xset :l30 0', *live, me]),
          *on(sl(11), [*f_(F_ANCHOR, ':l42'), 'call_script oso_pick_open 1 :l42']), *on(sl(12), [*nxt_fac, *live, me]),      # OSO_22: 기준 거점은 목록에서 고르기
          *on(sl(13), ['call_script oso_op_form :l30', me]),
          *on(sl(14), [*setf(F_STATE, ST_REFILL), 'call_script oso_op_set_ai :l30', 'store_add reg1 :l30 1', f'display_message qstr_oso_op_returning {NOTE_NEWS}', me]),
          *on(sl(15), ['assign oso_confirm 10', me]),
          *on(sl(16), [f'start_presentation {HQ}']),
          *on(sl(OP_TILE + OP_MAX), ['call_script oso_ps_open 1 1 :l30']),
          ELSE,
          *on(ok_s, [*f_(F_PARTY, ':l44'), 'try_begin', 'gt :l44 0', *alive(':l44', ':l57'),
                     *setf(F_STATE, ST_DISBAND), 'call_script oso_op_set_ai :l30',
                     # 이미 요새 옆이면 바로 해산
                     f'store_distance_to_party_from_party :l56 :l44 {SH}', 'try_begin', f'!ge :l56 {OP_ARRIVE}', 'call_script oso_op_home :l30', 'end_try',
                     # 파티가 없거나 사라졌으면(전멸 직후, P19 R4) 기록만 바로 지운다
                     ELSE, 'call_script oso_op_clear :l30', 'end_try',
                     'assign oso_confirm 0', me]),
          *on(cancel_s, ['assign oso_confirm 0', me]),
          'end_try']
    return ld, rn, ev


def p9_presentation(cfg, mesh, text, place, keep):
    """P9 보고서: 기록(trp_oso_store_1 100~)을 최근 것부터 14줄씩(REP_ROWS). 오버레이 860~862."""
    reset, head, tbutton, gbutton, panel, on, ptext = ui_kit(mesh, text, place, keep)
    row, num, on_num = ui_ext(mesh, text, place, keep)
    U_, n, me = REP_UI - UI_SLOT, cfg['log_size'], f'start_presentation {REPORT}'
    ld = [*head('rp_title'), *reset([U_, U_ + 1, U_ + 2]), f'troop_get_slot :l0 {STORE} {LOG_SLOT}', 'assign :l1 :l0', f'val_min :l1 {n}',
          f'store_add :l2 :l1 {REP_ROWS - 1}', f'val_div :l2 {REP_ROWS}', 'val_max :l2 1', f'troop_get_slot :l3 {STORE} {REP_PAGE}', 'val_clamp :l3 0 :l2',
          f'troop_set_slot {STORE} {REP_PAGE} :l3', f'store_mul :l4 :l3 {REP_ROWS}',
          *rule(mesh, place, 50, 626, 900),
          *card(mesh, place, 50, 190, 900, 426)]
    for r in range(0, REP_ROWS, 2):
        ld += ['try_begin', f'store_add :l5 :l4 {r}', '!ge :l5 :l1', *plate(mesh, place, 56, 582 - 29 * r - 2, 888, 28), 'end_try']
    ld += ['assign reg1 :l1', 'store_add reg2 :l3 1', 'assign reg3 :l2', *text('rp_page', 660, 640),
           'try_begin', 'eq :l1 0', *text('rp_none', 500, 380, TF_CENTER), 'end_try']
    for r in range(REP_ROWS):
        ld += ['try_begin', f'store_add :l5 :l4 {r}', '!ge :l5 :l1', 'store_sub :l6 :l0 1', 'val_sub :l6 :l5', f'val_mod :l6 {n}', 'val_mul :l6 5',
               f'val_add :l6 {LOG_SLOT + 1}', f'troop_get_slot :l7 {STORE} :l6', *[x for d in (8, 9, 10, 11) for x in ('val_add :l6 1', f'troop_get_slot :l{d} {STORE} :l6')],
               'str_clear 1', 'try_begin', 'is_between :l8 8 11',
               *[x for i, f in enumerate(FACILITIES, 1) for x in ('try_begin', f'eq :l9 {i}', f'str_store_string 1 qstr_oso_fn_{f}', 'end_try')],
               ELSE, f'eq :l8 {LOG_KINDS["improve"]}', 'gt :l9 0', 'store_faction_of_troop :l13 :l9', 'str_store_faction_name 1 :l13',      # W7: 강화는 기사단 이름(알림·확인 창과 같게)
               ELSE, 'gt :l9 0', 'str_store_troop_name 1 :l9', 'end_try',
               'assign reg1 :l7', 'assign reg2 :l10', 'assign reg3 :l11',
               *[x for k in LOG_KINDS.values() for x in ('try_begin', f'eq :l8 {k}', *text(f'rp_{k}', 72, 582 - 29 * r), 'end_try')], 'end_try']
    # DSN-31: 이전·쪽 표시·다음을 한 묶음으로(가운데 x 500 = 목록 가운데). 1쪽에서 이전이 없어도 나머지 자리는 그대로
    ld += ['try_begin', 'gt :l3 0', *tbutton('gs_prev', 364, 104, U_, 96), 'end_try',
           'store_add reg1 :l3 1', 'assign reg2 :l2', *text('gs_page', 500, 104, TF_CENTER),
           'store_sub :l12 :l2 1', 'try_begin', '!ge :l3 :l12', *tbutton('gs_next', 540, 104, U_ + 1, 96), 'end_try',
           *gbutton('to_hq', 500, 24, U_ + 2, 190, 42)]
    rn = ['try_begin', 'key_clicked 1', f'start_presentation {HQ}', 'end_try']
    step = lambda d: [f'troop_get_slot :l3 {STORE} {REP_PAGE}', f'val_add :l3 {d}', f'troop_set_slot {STORE} {REP_PAGE} :l3', me]  # noqa: E731
    ev = ['store_trigger_param_1 :l0', *on(U_, step(-1)), *on(U_ + 1, step(1)), *on(U_ + 2, [f'start_presentation {HQ}'])]
    return ld, rn, ev


def p5_presentation(cfg, mesh, text, place, keep):
    """시설 화면: 공사 상태·유지비, 오른쪽 열에 시설 13줄, 왼쪽 열에 선택 시설 상세(현재·다음 효과, 비용·기간·유지비, 선행 조건, 못 짓는 이유),
    건설·공사 취소(확인 패널)·본부로. 슬롯 380~399.
    수정 지시서 3 DSN-02(Task 3-A): 13줄이 한눈에 보이도록 목록을 알림 구역(x 20~360, y 85~190)이 없는 오른쪽 열에 두고, 상세의 글자·버튼은 왼쪽 열의 y 192 이상에 둔다."""
    reset, head, tbutton, gbutton, panel, on, ptext = ui_kit(mesh, text, place, keep)
    row, num, on_num = ui_ext(mesh, text, place, keep)
    ok_s, cancel_s = CONFIRM_SLOTS
    U = FC_UI - UI_SLOT
    sl = lambda k: U + k  # noqa: E731
    me = f'start_presentation {FACILITY}'
    n = len(FACILITIES)
    fc_p, fc_x = 37, 589                       # 줄 간격, 줄 왼쪽 끝(줄 폭 355 → 589~944, 목록 바탕 583~950)
    fc_cw = fc_x - WELL_PAD[0] - 18 - 50       # 상세 판의 폭: x 50부터 목록 바탕 왼쪽 끝에서 18 떨어진 곳까지(515)
    dx, by = 74, 197                           # 상세 글자의 왼쪽 끝, 건설·공사 취소 버튼의 아래 끝(알림 구역 위 끝 190보다 위)
    rk = lambda i: i if i < 10 else 3 + i      # noqa: E731  10~12는 건설·취소·본부로
    sel = lambda cond: ['try_begin', *cond, 'overlay_set_color reg20 %d' % 0xAA2200, 'end_try']  # noqa: E731
    fname = lambda reg_from, s_to: [x for i, f in enumerate(FACILITIES, 1) for x in (  # noqa: E731
        'try_begin', f'eq {reg_from} {i}', f'str_store_string {s_to} qstr_oso_fn_{f}', 'end_try')]
    gname = lambda reg_from, s_to: [x for i in range(len(GRADE_NAMES)) for x in (  # noqa: E731
        'try_begin', f'eq {reg_from} {i}', f'str_store_string {s_to} qstr_oso_grade_{i}', 'end_try')]
    load = [*head('fc_title'), *DONE_CHECK, *reset([sl(k) for k in range(0, 20)] + [ok_s, cancel_s]),
            f'val_clamp oso_fc_sel 1 {n + 1}',
            'call_script oso_upkeep', 'assign reg1 reg0', *text('fc_upkeep', 560, 640),
            'try_begin', '!eq oso_suspended 0', *text('fc_susp', 560, 606), *color(RED), 'end_try',
            'try_begin', 'gt oso_build_fac 0', *fname('oso_build_fac', 1), 'assign reg1 oso_build_lv', 'store_current_hours :l1',
            'store_sub reg2 oso_build_done :l1', 'val_max reg2 0', *text('fc_building', 60, 606),
            ELSE, *text('fc_idle', 60, 606), 'end_try',
            'try_begin', 'eq oso_confirm 0',
            # 장식 카드·구분선·고른 시설 아이콘(글자·버튼보다 먼저)
            *rule(mesh, place, 50, 592, 900),
            *list_well(mesh, place, 's', 548, n, fc_p, x=fc_x),
            *card(mesh, place, 50, 94, fc_cw, 492),
            *rule(mesh, place, 70, 488, fc_cw - 40),
            *[x for i, f in enumerate(FACILITIES, 1) for x in ('try_begin', f'eq oso_fc_sel {i}', *icon(mesh, place, FAC_ICON.get(f, f), dx, 498, 72), 'end_try')],
            # 시설 줄
            *[x for i, f in enumerate(FACILITIES, 1) for x in (
                f'call_script oso_fac_info {i}', f'str_store_string 1 qstr_oso_fn_{f}', 'assign :l2 reg0', 'assign :l3 reg1', *gname(':l2', 2),
                'assign reg1 :l2', 'assign reg2 :l3',
                *row('fc_row', 's', 548 - fc_p * (i - 1), sl(rk(i)), [f'eq oso_fc_sel {i}'], fc_x), *size(900))],
            # 상세
            'call_script oso_fac_info oso_fc_sel', *[f'assign :l{10 + j} reg{j}' for j in range(8)],
            *fname('oso_fc_sel', 1), *gname(':l10', 2), 'assign reg1 :l10', *text('fc_sel', dx + 68, 522),
            'call_script oso_fac_effect oso_fc_sel :l10', *text('fc_now', dx, 452), *size(920),
            'try_begin', '!ge :l10 :l11', 'store_add :l20 :l10 1', 'call_script oso_fac_effect oso_fc_sel :l20', *text('fc_next', dx, 416), *size(920),
            'assign reg1 :l12', 'assign reg2 :l13', 'assign reg3 :l17', *text('fc_cost', dx, 378), *size(920),
            *text('fc_upkeep_add', dx, 344), *size(920),
            ELSE, *text('fc_next_max', dx, 416), *size(920), 'end_try',
            'try_begin', 'gt :l15 0', *fname(':l15', 3), 'str_store_string 5 qstr_oso_fc_req_ok',
            'try_begin', 'eq :l14 0', 'str_store_string 5 qstr_oso_fc_req_no', 'end_try', 'assign reg1 :l16', *text('fc_req', dx, 308), *size(920),
            'try_begin', 'eq :l14 1', *color(GREEN), ELSE, *color(NOTE_BAD), 'end_try',
            ELSE, f'eq oso_fc_sel {FACILITIES.index("cko") + 1}', 'eq :l10 0',
            f'assign reg1 {cfg["orders"]["cko_honor"]}', f'assign reg2 {cfg["orders"]["cko_gems"]}',
            'assign reg3 player_honor', 'call_script qgp_count', 'assign :l21 reg0', 'assign reg4 :l21',
            *text('fc_cko_req', dx, 308), *size(900),
            'try_begin', 'eq :l14 1', *color(GREEN), ELSE, *color(NOTE_BAD), 'end_try',
            'end_try',
            # 건설 가능 여부와 이유
            'try_begin', 'ge :l10 :l11', *text('fc_why_max', dx, 248), *color(NOTE_BAD),
            ELSE, 'gt oso_build_fac 0', *text('fc_why_busy', dx, 248), *color(NOTE_BAD),
            ELSE, 'eq :l14 0',
            'try_begin', f'eq oso_fc_sel {FACILITIES.index("cko") + 1}',
            'try_begin', f'!ge player_honor {cfg["orders"]["cko_honor"]}', f'!ge :l21 {cfg["orders"]["cko_gems"]}', *text('fc_why_cko_both', dx, 248), *color(NOTE_BAD),
            ELSE, f'!ge player_honor {cfg["orders"]["cko_honor"]}', *text('fc_why_cko_honor', dx, 248), *color(NOTE_BAD),
            ELSE, *text('fc_why_cko_gems', dx, 248), *color(NOTE_BAD), 'end_try',
            ELSE, *text('fc_why_req', dx, 248), *color(NOTE_BAD), 'end_try',
            ELSE, '!ge oso_funds :l12', *text('fc_why_funds', dx, 248), *color(NOTE_BAD),
            ELSE, *icon(mesh, place, 'workshop', dx, by + 4, 36), *gbutton('fc_build', dx + 126, by, sl(10), 184, 44), 'end_try',
            # 수정 지시서 7 DSN-43: 공사 중에는 건설 버튼이 그려지지 않는다(위 사유 분기의 fc_why_max·fc_why_busy가 먼저 걸린다). 공사 취소는 건설과 같은 자리, 아이콘도 붉은색
            'try_begin', 'gt oso_build_fac 0', *icon(mesh, place, 'cancel', dx, by + 4, 36, RED), *gbutton('fc_cancel', dx + 126, by, sl(11), 184, 44), *color(0xA01818), 'end_try',
            *gbutton('to_hq', 500, 24, sl(12), 190, 42),
            ELSE, 'eq oso_confirm 7',
            *panel(['call_script oso_fac_info oso_fc_sel', 'assign :l20 reg0', 'val_add :l20 1', 'assign :l21 reg2', 'assign :l22 reg3',
                    *fname('oso_fc_sel', 1), 'assign reg1 :l20', 'assign reg2 :l21', 'assign reg3 :l22',
                    'try_begin', 'eq oso_ch_build 1', *ptext('fc_cf_build_now', 500, 446), ELSE, *ptext('fc_cf_build', 500, 446), 'end_try',      # 즉시 건설 치트면 기간 대신 '바로 완공'
                    'assign reg4 oso_funds', 'store_sub reg5 oso_funds :l21', *ptext('fc_cf_funds', 500, 382), *size(920),
                    'try_begin', f'eq oso_fc_sel {FACILITIES.index("cko") + 1}', f'gt {cfg["orders"]["cko_gems"]} 0',
                    f'assign reg4 {cfg["orders"]["cko_gems"]}', *ptext('fc_cf_cko_gem', 500, 346), *size(920), *color(RED), 'end_try']),
            ELSE, 'eq oso_confirm 8',
            *panel([*fname('oso_build_fac', 1), 'assign reg1 oso_build_lv', f'store_mul reg2 oso_build_paid {cfg["cancel_refund_pct"]}',
                    'val_div reg2 100', *ptext('fc_cf_cancel', 500, 440),
                    # 돌려줄 보석 수는 oso_build_cancel과 같은 계산(최종 검수 OSX-C12: 시작 때 쓴 수, 적어 둔 것이 없으면 지금 설정값)
                    'try_begin', f'eq oso_build_fac {FACILITIES.index("cko") + 1}', *cko_refund('reg3', cfg["orders"]["cko_gems"]), 'gt reg3 0',
                    *ptext('fc_cf_cancel_gem', 500, 376), *size(920), *color(GREEN), 'end_try']),
            'end_try']
    run = ['try_begin', 'key_clicked 1',
           'try_begin', 'gt oso_confirm 0', 'assign oso_confirm 0', me, ELSE, f'start_presentation {HQ}', 'end_try', 'end_try']
    ev = ['store_trigger_param_1 :l0',
          'try_begin', 'eq oso_confirm 0',
          *[x for i in range(1, n + 1) for x in on(sl(rk(i)), [f'assign oso_fc_sel {i}', me])],
          *on(sl(10), ['assign oso_confirm 7', me]), *on(sl(11), ['assign oso_confirm 8', me]),
          *on(sl(12), [f'start_presentation {HQ}']),
          ELSE,
          *on(ok_s, ['try_begin', 'eq oso_confirm 7', 'call_script oso_build_start oso_fc_sel', ELSE, 'call_script oso_build_cancel', 'end_try',
                     'assign oso_confirm 0', me]),
          *on(cancel_s, ['assign oso_confirm 0', me]),
          'end_try']
    return load, run, ev


def p3_presentation(cfg, mesh, text, place, keep):
    """승급소: 탭(변환·원본 계열 승급), 대상(부대·주둔군), 변환 줄 2개·지불 방식·수량, 원본 계열 단계 줄·수량·가능한 모두. 슬롯 310~340."""
    reset, head, tbutton, gbutton, panel, on, ptext = ui_kit(mesh, text, place, keep)
    row, num, on_num = ui_ext(mesh, text, place, keep)
    ok_s, cancel_s = CONFIRM_SLOTS
    U = PM_UI - UI_SLOT                       # keep/on은 UI_SLOT 기준 번호를 받는다
    sl = lambda k: U + k  # noqa: E731
    me = f'start_presentation {PROMOTE}'
    sel = lambda cond: ['try_begin', *cond, 'overlay_set_color reg20 %d' % 0xAA2200, 'end_try']  # noqa: E731  선택 표시(붉은 글씨)
    row_btn = lambda q, y, k, cond: row(q, 'l', y, sl(k), cond)  # noqa: E731
    qty_row = lambda y, maxv: [  # noqa: E731
        *text('rc_qty', 70, y), *num(1, None, 135, y, sl(8), 'oso_pm_qty', 110),
        *[x for i, q in enumerate(QTYS) for x in tbutton(f'qty_{q}', 268 + 82 * i, y, sl(9 + i), 72)], *tbutton('rc_max', 684, y, sl(14), 105)]
    # 수량 글자 상자: 값과 합계 줄(sl(29))만 고친다
    qty_line = lambda plan: [f'call_script {plan}', 'assign :l31 reg34', 'assign :l33 reg33', f'val_min :l31 {QTY_MAX}', 'val_min oso_pm_qty :l31',  # noqa: E731
                             'store_mul reg1 :l33 oso_pm_qty', 'assign reg2 :l31', 'overlay_set_text :l6 qstr_oso_pm_line_total']
    qty_set = ['assign oso_pm_qty :l1', f'troop_get_slot :l6 {STORE} {UI_SLOT + sl(29)}',
               'try_begin', 'eq oso_pm_tab 1', *qty_line('oso_line_plan oso_pm_row'),
               ELSE, 'eq oso_pm_row 2', *qty_line('oso_squire_plan'),
               ELSE, 'call_script oso_convert_plan', 'assign :l31 reg32', f'val_min :l31 {QTY_MAX}', 'val_min oso_pm_qty :l31', 'call_script oso_convert_plan',
               'assign reg1 reg35', 'assign reg2 reg36', 'assign reg3 reg38', 'assign reg4 reg37', 'assign reg5 reg39', 'overlay_set_text :l6 qstr_oso_pm_conv_plan', 'end_try']
    clamp = lambda maxv: [f'val_min {maxv} {QTY_MAX}', 'try_begin', f'ge {maxv} 1', f'store_add :l16 {maxv} 1', 'val_clamp oso_pm_qty 1 :l16', ELSE,  # noqa: E731
                          'assign oso_pm_qty 0', 'end_try']
    load = [*head('pm_title', True), *reset([sl(k) for k in range(0, 31)] + [ok_s, cancel_s]), *OD.sel_head(mesh, text, place),
            'troop_get_slot :l1 trp_player 7', 'troop_get_slot :l2 trp_player 156', 'val_sub :l1 :l2', 'val_max :l1 0', 'assign reg1 :l1',
            *text('pm_renown', 430, 640), 'call_script qgp_count', 'assign reg1 reg0', *text('pm_gems', 725, 640),
            'call_script oso_lines :l22',
            'try_begin', 'eq oso_confirm 0',
            *rule(mesh, place, 50, 626, 900),
            *rule(mesh, place, 500, 582, 2, 40),
            'try_begin', 'eq oso_pm_tab 0', *list_well(mesh, place, 'l', 496, 3), *card(mesh, place, 50, 230, 900, 166), ELSE, *list_well(mesh, place, 'l', 506, LINE_MAX, 37), *card(mesh, place, 50, 138, 900, 96), 'end_try',
            *gbutton('pm_tab_conv', 143, 582, sl(0), 186, 40), *sel(['eq oso_pm_tab 0']), *gbutton('pm_tab_line', 343, 582, sl(1), 186, 40), *sel(['eq oso_pm_tab 1']),
            *gbutton('pm_party', 657, 582, sl(2), 186, 40), *sel(['eq oso_pm_party 0']), *gbutton('pm_garrison', 857, 582, sl(3), 186, 40), *sel(['eq oso_pm_party 1']),
            'store_faction_of_troop :l9 :l22', 'str_store_faction_name 4 :l9',
            'str_store_string 3 qstr_oso_pm_tab_conv', 'try_begin', 'eq oso_pm_tab 1', 'str_store_string 3 qstr_oso_pm_tab_line', 'end_try',
            'try_begin', 'eq oso_pm_party 0', *text('pm_where_party', 60, 546), ELSE, *text('pm_where_garrison', 60, 546), 'end_try',
            'try_begin', 'eq oso_pm_tab 0',
            # 변환 줄 2개(기사·하사관)
            'assign :l30 oso_pm_row',
            *[x for r in (0, 1) for x in (
                f'assign oso_pm_row {r}', 'call_script oso_convert_plan',
                f'str_store_troop_name 1 reg30', f'str_store_troop_name 2 reg31', 'assign reg1 reg32', 'assign reg2 reg33', 'assign reg3 reg34',
                'try_begin', 'eq oso_ch_free 1', *row_btn('pm_conv_row_free', 496 - ROW_P * r, 4 + r, [f'eq :l30 {r}']),
                ELSE, *row_btn('pm_conv_row', 496 - ROW_P * r, 4 + r, [f'eq :l30 {r}']), 'end_try')],
            'assign oso_pm_row :l30',
            'call_script oso_squire_plan', 'str_store_troop_name 1 reg30', 'str_store_troop_name 2 reg31', 'assign reg1 reg32', 'assign reg2 reg33',
            *row_btn('pm_squire_row', 496 - ROW_P * 2, 28, ['eq :l30 2']),
            'try_begin', 'eq oso_pm_row 2',
            'assign :l31 reg34', 'assign :l33 reg33', *clamp(':l31'),
            'try_begin', 'ge :l31 1', *qty_row(294, ':l31'), 'store_mul reg1 :l33 oso_pm_qty', 'assign reg2 :l31', *text('pm_line_total', 70, 246), *keep(sl(29)),
            *icon(mesh, place, 'promote', 222, 27, 36), *gbutton('pm_go', 350, 24, sl(15), 190, 42), *gbutton('to_hq', 650, 24, sl(17), 190, 42),
            ELSE, *text('pm_squire_none', 70, 294), *gbutton('to_hq', 500, 24, sl(17), 190, 42), 'end_try',
            ELSE,
            *tbutton('pm_mode_gem', 70, 348, sl(6), 135), *sel(['eq oso_pm_mode 0']),
            *tbutton('pm_mode_renown', 220, 348, sl(7), 135), *sel(['eq oso_pm_mode 1']),
            'call_script oso_convert_plan', 'assign :l31 reg32', *clamp(':l31'), 'call_script oso_convert_plan',
            'try_begin', 'ge :l31 1', *qty_row(294, ':l31'),
            'assign reg1 reg35', 'assign reg2 reg36', 'assign reg3 reg38', 'assign reg4 reg37', 'assign reg5 reg39', *text('pm_conv_plan', 70, 246), *keep(sl(29)),
            *icon(mesh, place, 'promote', 222, 27, 36), *gbutton('pm_go', 350, 24, sl(15), 190, 42), *gbutton('to_hq', 650, 24, sl(17), 190, 42),
            ELSE, *text('pm_conv_none', 70, 294), *gbutton('to_hq', 500, 24, sl(17), 190, 42), 'end_try', 'end_try',
            ELSE,
            # 원본 계열 단계 줄
            f'troop_get_slot :l32 {STORE} {LINE_SLOT}',
            *[x for i in range(LINE_MAX) for x in (
                'try_begin', f'gt :l32 {i}', f'call_script oso_line_plan {i}', 'str_store_troop_name 1 reg30', 'str_store_troop_name 2 reg31',
                'assign reg1 reg32', 'assign reg2 reg33', *row_btn('pm_line_row', 506 - 37 * i, 20 + i, [f'eq oso_pm_row {i}']),
                'end_try')],
            'try_begin', 'eq :l32 0', *text('pm_line_none', 500, 380, TF_CENTER), *color(WELL_TEXT), *gbutton('to_hq', 500, 24, sl(17), 190, 42),
            ELSE, 'call_script oso_line_plan oso_pm_row', 'assign :l31 reg34', 'assign :l33 reg33', *clamp(':l31'),
            'try_begin', 'ge :l31 1', *qty_row(200, ':l31'),
            'store_mul reg1 :l33 oso_pm_qty', 'assign reg2 :l31', *text('pm_line_total', 370, 154), *keep(sl(29)),
            *icon(mesh, place, 'promote', 102, 27, 36), *gbutton('pm_go', 230, 24, sl(15), 190, 42),
            *icon(mesh, place, 'checklist', 372, 27, 36), *gbutton('pm_all', 500, 24, sl(16), 190, 42),
            *gbutton('to_hq', 770, 24, sl(17), 190, 42),
            ELSE, *text('pm_line_cant', 70, 200),
            *icon(mesh, place, 'checklist', 222, 27, 36), *gbutton('pm_all', 350, 24, sl(16), 190, 42),
            *gbutton('to_hq', 650, 24, sl(17), 190, 42), 'end_try',
            'end_try',
            'end_try',
            # 확인 패널
            ELSE, 'eq oso_confirm 4',
            *panel(['call_script oso_convert_plan', 'store_add :l34 reg36 reg37',
                    'try_begin', 'gt :l34 0', 'str_store_troop_name 1 reg30', 'str_store_troop_name 2 reg31', 'assign reg1 :l34',
                    'assign reg2 reg35', 'assign reg3 reg38', 'assign reg4 reg39', *ptext('pm_cf_conv'), ELSE, *ptext('pm_cf_zero'), 'end_try']),
            ELSE, 'eq oso_confirm 5',
            *panel(['call_script oso_line_plan oso_pm_row', 'assign :l34 oso_pm_qty', 'val_min :l34 reg34',
                    'try_begin', 'gt :l34 0', 'str_store_troop_name 1 reg30', 'str_store_troop_name 2 reg31', 'assign reg1 :l34',
                    'store_mul reg2 :l34 reg33', 'assign reg3 oso_funds', 'store_sub reg4 oso_funds reg2', *ptext('pm_cf_line'),
                    ELSE, *ptext('pm_cf_zero'), 'end_try']),
            ELSE, 'eq oso_confirm 12',
            *panel(['call_script oso_squire_plan', 'assign :l34 oso_pm_qty', 'val_min :l34 reg34',
                    'try_begin', 'gt :l34 0', 'str_store_troop_name 1 reg30', 'str_store_troop_name 2 reg31', 'assign reg1 :l34',
                    'store_mul reg2 :l34 reg33', 'assign reg3 oso_funds', 'store_sub reg4 oso_funds reg2', *ptext('pm_cf_line'),
                    ELSE, *ptext('pm_cf_zero'), 'end_try']),
            ELSE, 'eq oso_confirm 6',
            *panel(['call_script oso_line_all 0', 'assign :l34 reg0', 'assign reg2 reg1', 'assign reg1 :l34',
                    'try_begin', 'gt :l34 0', *ptext('pm_cf_all', 500, 440), 'assign reg4 oso_funds', 'store_sub reg5 oso_funds reg2',
                    *ptext('fc_cf_funds', 500, 396), *size(920), ELSE, *ptext('pm_cf_zero'), 'end_try']),
            'end_try']
    run = ['try_begin', 'key_clicked 1',
           'try_begin', 'gt oso_confirm 0', 'assign oso_confirm 0', me, ELSE, f'start_presentation {HQ}', 'end_try', 'end_try']
    ev = ['store_trigger_param_1 :l0', 'store_trigger_param_2 :l1',
          'try_begin', 'eq oso_confirm 0',
          *on(sl(0), ['assign oso_pm_tab 0', 'assign oso_pm_row 0', 'assign oso_pm_qty 1', me]),
          *on(sl(1), ['assign oso_pm_tab 1', 'assign oso_pm_row 0', 'assign oso_pm_qty 1', me]),
          *on(sl(2), ['assign oso_pm_party 0', 'assign oso_pm_qty 1', me]), *on(sl(3), ['assign oso_pm_party 1', 'assign oso_pm_qty 1', me]),
          *on(sl(4), ['assign oso_pm_row 0', 'assign oso_pm_qty 1', me]), *on(sl(5), ['assign oso_pm_row 1', 'assign oso_pm_qty 1', me]), *on(sl(28), ['assign oso_pm_row 2', 'assign oso_pm_qty 1', me]),
          *on(sl(6), ['assign oso_pm_mode 0', me]), *on(sl(7), ['assign oso_pm_mode 1', me]),
          *on_num(sl(8), 1, QTY_MAX + 1, 'oso_pm_qty', qty_set),
          *[x for i, q in enumerate(QTYS) for x in on(sl(9 + i), [f'assign oso_pm_qty {q}', me])],
          *on(sl(14), ['assign oso_pm_qty 999999', me]),
          *on(sl(15), ['assign :l3 4', 'try_begin', 'eq oso_pm_tab 1', 'assign :l3 5', ELSE, 'eq oso_pm_row 2', 'assign :l3 12', 'end_try', 'call_script oso_pm_plan :l3', me]),
          *on(sl(16), ['call_script oso_pm_plan 6', me]),
          *on(sl(17), [f'start_presentation {HQ}']),
          *[x for i in range(LINE_MAX) for x in on(sl(20 + i), [f'assign oso_pm_row {i}', 'assign oso_pm_qty 1', me])],
          *OD.sel_event(me),
          ELSE,
          *on(ok_s, ['try_begin', 'eq oso_confirm 4', 'call_script oso_convert_do',
                     ELSE, 'eq oso_confirm 5', 'call_script oso_line_do oso_pm_row oso_pm_qty',
                     ELSE, 'eq oso_confirm 12', 'call_script oso_squire_do oso_pm_qty',
                     ELSE, 'eq oso_confirm 6', 'call_script oso_line_all 1', 'end_try', 'assign oso_confirm 0', me]),
          *on(cancel_s, ['assign oso_confirm 0', me]),
          'end_try']
    return load, run, ev


def p2_presentations(cfg, mesh, text, place, keep):
    """P2 화면: 모집소·재정. 각 화면은 (불러오기, 매 프레임, 이벤트) 연산 기호 목록을 돌려준다.
    확인 패널: 실행 버튼이 oso_confirm(1 모집, 2 입금, 3 인출)을 켜고 화면을 다시 열면, 불러오기 끝에 겹침 판·문구·확인·취소를 만든다.
    패널이 떠 있는 동안 이벤트는 확인·취소만 받는다. 불러오기 첫머리에서 이 화면이 쓰는 슬롯을 -1로 비워 지난 화면의 번호와 섞이지 않게 한다."""
    mk, ms = cfg['recruit']['wage_mul_knight'], cfg['recruit']['wage_mul_sergeant']
    ok_s, cancel_s = CONFIRM_SLOTS
    reset, head, tbutton, gbutton, panel, on, ptext = ui_kit(mesh, text, place, keep)
    row, num, on_num = ui_ext(mesh, text, place, keep)

    # ---------------- 모집소 (슬롯 40~52)
    me = f'start_presentation {RECRUIT}'
    ar_regs = [f'party_get_num_companions reg1 {SH}', 'assign reg2 oso_ar_target', 'assign reg3 oso_ar_day', 'assign reg4 oso_ar_min']
    ar_set = lambda k, lo, hi: [f'assign oso_ar_{k} :l1', f'val_clamp oso_ar_{k} {lo} {hi}', *ar_regs, 'str_store_string 1 qstr_oso_ar_state',  # noqa: E731
                                f'troop_get_slot :l6 {STORE} {UI_SLOT + 57}', 'overlay_set_text :l6 1']
    sel = lambda v, k: ['try_begin', f'eq oso_{v} {k}', 'overlay_set_color reg20 %d' % 0xAA2200, 'end_try']  # noqa: E731
    rc = [*head('rc_title', True), *reset(list(range(40, 60)) + [ok_s, cancel_s]), *OD.sel_head(mesh, text, place),
          'call_script oso_recruit_calc', 'assign :l10 reg10', 'assign :l11 reg11', 'assign :l12 reg12', 'assign :l13 reg13',
          'assign :l14 reg14', 'assign :l15 reg15', f'val_min :l14 {QTY_MAX}',
          'try_begin', 'ge :l14 1', 'store_add :l16 :l14 1', 'val_clamp oso_rc_qty 1 :l16', ELSE, 'assign oso_rc_qty 0', 'end_try',
          f'party_get_num_companions :l1 {SH}', 'call_script oso_garrison_limit', 'assign reg2 reg0', 'assign reg1 :l1',
          *text('hq_garrison', 560, 640),
          # 패널이 떠 있으면 본문을 만들지 않는다(2026-11-28 게임 내: 글자 버튼은 메시 판 위에 그려져 패널을 뚫고 보임)
          'try_begin', 'eq oso_confirm 0',
          *rule(mesh, place, 50, 626, 900),
          *rule(mesh, place, 534, 576, 2, 40),
          *card(mesh, place, 50, 388, 900, 174),
          'try_begin', 'eq oso_rc_troop 2', *icon(mesh, place, 'noble', 876, 496, 52), 'end_try',
          'call_script oso_garrison_wage', 'try_begin', 'eq reg1 0', *card(mesh, place, 50, 102, 900, 176), ELSE, *card(mesh, place, 50, 138, 900, 140), 'end_try',
          *gbutton('rc_knight', 123, 576, 40, 146, 40), *sel('rc_troop', 0), *gbutton('rc_sergeant', 281, 576, 41, 146, 40), *sel('rc_troop', 1),
          *gbutton('rc_noble', 439, 576, 59, 146, 40), *sel('rc_troop', 2),
          *gbutton('rc_party', 651, 576, 42, 190, 40), *sel('rc_dest', 0), *gbutton('rc_garrison', 855, 576, 43, 190, 40), *sel('rc_dest', 1),
          'store_character_level :l17 :l10', 'str_store_troop_name 1 :l10', 'assign reg1 :l17', *text('rc_troop', 70, 526),
          'assign reg1 :l11', 'assign reg2 :l12', f'assign reg3 {mk}', 'try_begin', 'eq oso_rc_troop 1', f'assign reg3 {ms}', 'end_try',
          'try_begin', 'eq oso_rc_troop 2', *text('rc_nb_price', 70, 496),
          'assign reg1 oso_nb_pool',
          'try_begin', '!eq oso_suspended 0', *text('rc_nb_pool_susp', 70, 466), *color(RED),
          ELSE, 'eq oso_lv_training 0', *text('rc_nb_pool_none', 70, 466), *color(MUTED),
          ELSE, f'store_mul reg2 oso_lv_training {cfg["orders"]["noble_week_per_level"]}', f'store_mul reg3 oso_lv_training {cfg["orders"]["noble_cap_per_level"]}',
          *text('rc_nb_pool', 70, 466), 'end_try',
          ELSE, *text('rc_wage', 70, 496),
          'str_store_troop_name 2 :l20', 'try_begin', 'eq oso_rc_troop 1', 'str_store_troop_name 2 :l21', 'end_try',
          *text('rc_path', 70, 466), 'end_try',
          'assign reg1 :l13', 'try_begin', 'eq oso_rc_dest 0', *text('rc_to_party', 70, 436), ELSE, *text('rc_to_garrison', 70, 436), 'end_try',
          'assign reg1 :l14', 'try_begin', 'eq :l15 1', *text('rc_max_funds', 70, 406),
          ELSE, 'eq :l15 2', *text('rc_max_party', 70, 406), ELSE, 'eq :l15 4', *text('rc_max_noble', 70, 406), ELSE, *text('rc_max_garrison', 70, 406), 'end_try',
          'try_begin', 'ge :l14 1',
          *text('rc_qty', 70, 340), *num(1, None, 135, 340, 44, 'oso_rc_qty', 110),
          *[x for i, q in enumerate(QTYS) for x in tbutton(f'qty_{q}', 268 + 82 * i, 340, 45 + i, 72)],
          *tbutton('rc_max', 684, 340, 50, 105),
          'store_mul :l18 :l12 oso_rc_qty', 'store_mul :l19 :l11 oso_rc_qty', 'assign reg1 :l18', 'assign reg2 :l19', *text('rc_total', 70, 294), *keep(58),
          *icon(mesh, place, 'recruit', 222, 27, 36), *gbutton('rc_go', 350, 24, 51, 190, 42), *gbutton('to_hq', 650, 24, 52, 190, 42),
          ELSE, *text('rc_none', 70, 340), *gbutton('to_hq', 500, 24, 52, 190, 42), 'end_try',
          # P15 자동 보충(슬롯 53~57)
          *text('ar_head', 70, 242), 'try_begin', 'eq oso_ar_on 1', *tbutton('ap_on', 720, 242, 53, 212), *color(RED), ELSE, *tbutton('ap_off', 720, 242, 53, 212), 'end_try',
          *text('ar_target', 70, 198), *num(1, 10001, 242, 198, 54, 'oso_ar_target', 110),
          *text('ar_day', 368, 198), *num(0, 1001, 518, 198, 55, 'oso_ar_day', 100),
          *text('ar_min', 630, 198), *num(0, 10000001, 762, 198, 56, 'oso_ar_min', 140),
          *ar_regs, *text('ar_state', 370, 154), *size(880), *keep(57),
          'call_script oso_garrison_wage', 'try_begin', 'eq reg1 0', *text('ar_wage', 370, 118), *size(900), *color(RED), 'end_try',
          ELSE, 'eq oso_confirm 1', 'ge oso_rc_qty 1',
          *panel(['str_store_troop_name 1 :l10', 'str_store_string 2 qstr_oso_rc_party_name',
                  'try_begin', 'eq oso_rc_dest 1', 'str_store_string 2 qstr_oso_rc_garrison_name', 'end_try',
                  'assign reg1 oso_rc_qty', 'assign reg2 oso_funds', 'store_mul :l18 :l12 oso_rc_qty', 'store_sub reg3 oso_funds :l18',
                  *ptext('rc_confirm'),
                  'try_begin', 'eq oso_rc_dest 1', 'call_script oso_garrison_wage', 'eq reg1 0', 'assign reg1 reg2', *ptext('rc_wage_note', 500, 356), *color(RED),
                  'end_try']),
          'end_try']
    rc_run = ['try_begin', 'key_clicked 1',
              'try_begin', 'gt oso_confirm 0', 'assign oso_confirm 0', me, ELSE, f'start_presentation {HQ}', 'end_try', 'end_try']
    rc_ev = ['store_trigger_param_1 :l0', 'store_trigger_param_2 :l1',
             'try_begin', 'eq oso_confirm 0',
             *on(40, ['assign oso_rc_troop 0', me]), *on(41, ['assign oso_rc_troop 1', me]), *on(59, ['assign oso_rc_troop 2', me]), *OD.sel_event(me),
             *on(42, ['assign oso_rc_dest 0', me]), *on(43, ['assign oso_rc_dest 1', me]),
             *on_num(44, 1, QTY_MAX + 1, 'oso_rc_qty', [
                 'assign oso_rc_qty :l1', 'call_script oso_recruit_calc', 'assign :l11 reg11', 'assign :l12 reg12', 'val_min oso_rc_qty reg14',
                 'store_mul reg1 :l12 oso_rc_qty', 'store_mul reg2 :l11 oso_rc_qty', f'troop_get_slot :l6 {STORE} {UI_SLOT + 58}', 'overlay_set_text :l6 qstr_oso_rc_total']),
             *[x for i, q in enumerate(QTYS) for x in on(45 + i, [f'assign oso_rc_qty {q}', me])],
             *on(50, ['assign oso_rc_qty 999999', me]),
             *on(51, ['try_begin', 'ge oso_rc_qty 1', 'assign oso_confirm 1', 'end_try', me]),
             *on(52, [f'start_presentation {HQ}']),
             *on(53, ['store_sub oso_ar_on 1 oso_ar_on', 'val_clamp oso_ar_on 0 2', me]),
             *on_num(54, 1, 10001, 'oso_ar_target', ar_set('target', 1, 10001)), *on(55, ar_set('day', 0, 1001)), *on_num(56, 0, 10000001, 'oso_ar_min', ar_set('min', 0, 10000001)),
             ELSE,
             *on(ok_s, ['call_script oso_recruit_do', 'assign oso_confirm 0', me]),
             *on(cancel_s, ['assign oso_confirm 0', me]),
             'end_try']

    # ---------------- 재정 (슬롯 70~80)
    me = f'start_presentation {FINANCE}'
    fn = [*head('fn_title'), *reset(list(range(70, 81)) + [ok_s, cancel_s]),
          'store_troop_gold :l1 trp_player', 'assign reg1 :l1', *text('fn_gold', 560, 640),
          'try_begin', 'eq oso_confirm 0',
          *rule(mesh, place, 50, 622, 900),
          *card(mesh, place, 50, 392, 900, 214),
          *rule(mesh, place, 70, 514, 860),
          *card(mesh, place, 50, 180, 900, 194),
          *rule(mesh, place, 756, 298, 2, 42),
          *rule(mesh, place, 756, 224, 2, 42),
          *icon(mesh, place, 'save', 70, 303, 32),
          *icon(mesh, place, 'load', 70, 229, 32),
          'assign reg1 oso_wk_in', 'assign reg2 oso_wk_wd', 'assign reg3 oso_wk_out', *text('fn_week', 70, 566),
          'assign reg1 oso_lw_in', 'assign reg2 oso_lw_wd', 'assign reg3 oso_lw_out', *text('fn_last', 70, 532),
          'call_script oso_upkeep', 'assign reg1 reg0', 'store_current_day :l2', f'store_mod :l2 :l2 {WEEK_DAYS}', f'store_sub reg2 {WEEK_DAYS} :l2',
          *text('fn_upkeep', 70, 476),
          'call_script oso_op_cost', 'assign reg1 reg0', *text('fn_op', 70, 442),
          'try_begin', 'eq oso_suspended 0', *text('fn_ok', 70, 406), ELSE, *text('fn_susp', 70, 406), *color(RED), 'end_try',
          *text('fn_in', 100, 306), *[x for i, a in enumerate(AMOUNTS) for x in tbutton(f'amt_{a}', 152 + 147 * i, 306, 70 + i, 135)],
          *tbutton('fn_all', 782, 306, 74, 120),
          *text('fn_out', 100, 232), *[x for i, a in enumerate(AMOUNTS) for x in tbutton(f'amt_{a}', 152 + 147 * i, 232, 75 + i, 135)],
          *tbutton('fn_all', 782, 232, 79, 120), *color(0xA01818),
          *gbutton('to_hq', 500, 24, 80, 190, 42),
          # 확인 패널: 실제로 옮겨질 금액(소지금·자금·상한으로 줄인 값)을 보인다
          ELSE, 'eq oso_confirm 2',
          'assign :l3 oso_fin_amt', 'try_begin', '!ge :l3 0', 'assign :l3 :l1', 'end_try', 'val_min :l3 :l1',
          f'store_sub :l4 {FUNDS_CAP} oso_funds', 'val_min :l3 :l4', 'val_max :l3 0',
          *panel(['try_begin', 'gt :l3 0', 'assign reg1 :l3', 'assign reg2 :l1', 'store_sub reg3 :l1 :l3', *ptext('fn_cf_in'),
                  ELSE, *ptext('fn_cf_zero'), 'end_try']),
          ELSE, 'eq oso_confirm 3',
          'assign :l3 oso_fin_amt', 'try_begin', '!ge :l3 0', 'assign :l3 oso_funds', 'end_try', 'val_min :l3 oso_funds', 'val_max :l3 0',
          *panel(['try_begin', 'gt :l3 0', 'assign reg1 :l3', 'assign reg2 oso_funds', 'store_sub reg3 oso_funds :l3',
                  *ptext('fn_cf_out'), ELSE, *ptext('fn_cf_zero'), 'end_try']),
          'end_try']
    fn_run = ['try_begin', 'key_clicked 1',
              'try_begin', 'gt oso_confirm 0', 'assign oso_confirm 0', me, ELSE, f'start_presentation {HQ}', 'end_try', 'end_try']
    fn_ev = ['store_trigger_param_1 :l0',
             'try_begin', 'eq oso_confirm 0',
             *[x for i, a in enumerate(AMOUNTS) for x in on(70 + i, [f'assign oso_fin_amt {a}', 'call_script oso_fin_plan 2', me])],
             *on(74, ['assign oso_fin_amt -1', 'call_script oso_fin_plan 2', me]),
             *[x for i, a in enumerate(AMOUNTS) for x in on(75 + i, [f'assign oso_fin_amt {a}', 'call_script oso_fin_plan 3', me])],
             *on(79, ['assign oso_fin_amt -1', 'call_script oso_fin_plan 3', me]),
             *on(80, [f'start_presentation {HQ}']),
             ELSE,
             *on(ok_s, ['try_begin', 'eq oso_confirm 2', 'call_script oso_deposit oso_fin_amt', ELSE, 'call_script oso_withdraw oso_fin_amt',
                        'end_try', 'assign oso_confirm 0', me]),
             *on(cancel_s, ['assign oso_confirm 0', me]),
             'end_try']
    return (rc, rc_run, rc_ev), (fn, fn_run, fn_ev)
