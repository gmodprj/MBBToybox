"""OSO·OMCS 설정 파일 저장·불러오기(OSO_20 6절, 사용자 지시 2026-12-03: PCTF 공용 파일처럼).

모드 옵션 → 기사단 요새 → `설정 파일`(prsnt_oso_sets). 이름 붙은 파일 10개(자리 0~9)에 기사단 요새 수치 설정(oso_c_*),
군사 지휘 수치 설정(omcs_c_*, 17단계가 oso_set_ext_w·oso_set_ext_r를 채운다), 치트 8개(oso_ch_*, OSO_23의 oso_ch_preset 포함)를 저장하고 불러온다.
파일: WSE2 JSON 사전 `ososet<자리>`(모든 세이브 공용, WSE 관리 폴더). 표시 이름은 목록 파일 `ososetindex`의 `f<자리>`.
파일 이름·키는 빠른 문자열(ASCII)로 고정하고 사용자가 넣는 한글 이름은 목록 파일의 값으로만 쓴다(PCTF와 같은 규칙).
불러오면 값을 범위로 자르고, 바뀐 수치 설정은 공용 자동 파일(osoconfig·omcsconfig)에도 바로 쓴다.
이름 입력은 trp_oso_store_3의 복수형 이름을 임시 칸으로 쓴다. 고른 자리는 trp_oso_store_3 슬롯 SEL_SLOT."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from oso_const import *  # noqa: E402,F401,F403
from oso_ui import *  # noqa: E402,F401,F403
import oso_cheat as CH  # noqa: E402

PRSNT = 'prsnt_oso_sets'
N_FILES = 10
MAGIC = 20261203
S3 = STORES[2]
SEL_SLOT = 95                  # trp_oso_store_3: 고른 자리(화면 슬롯 0~79, 기사단 목록 100~와 겹치지 않음)
CF_LOAD, CF_SAVE, CF_DEL = 60, 61, 62
UI0 = 50                       # trp_oso_store_1 화면 슬롯 50~: 줄 50~59, 이름 칸 60, 새 이름 저장 61, 불러오기 62, 덮어쓰기 63, 삭제 64, 완료 65
SET_SLOT = 34                  # 설정 화면의 '설정 파일' 버튼
SCRIPTS = ['oso_set_write', 'oso_set_read', 'oso_set_ext_w', 'oso_set_ext_r', 'oso_set_name', 'oso_set_reg', 'oso_set_delete', 'oso_set_new']
TEXTS_SETS = [*[(f'sf{i}', '{!}ososet%d' % i) for i in range(N_FILES)], *[(f'sk{i}', '{!}f%d' % i) for i in range(N_FILES)],
              ('sf_index', '{!}ososetindex'), ('sf_magic', '{!}magic'),
              *[(f'sk_{v}', '{!}' + v.replace('_', '')) for v in CH.VARS_CH],
              ('fs_files', '설정 파일'), ('fs_title', '설정 파일'),
              ('fs_note', '수치 설정(요새, 군사 지휘)과 치트를 파일에 저장하고 불러옵니다. 모든 세이브 공용'),
              ('fs_row', '{reg1}. {s3}'), ('fs_empty', '(빈 자리)'), ('fs_newname', '새 이름'), ('fs_new', '새 이름으로 저장'),
              ('fs_load', '불러오기'), ('fs_over', '덮어쓰기'), ('fs_del', '삭제'), ('fs_done', '완료'),
              ('fs_cf_load', '{s3} 파일의 설정을 불러옵니다.^현재 설정(수치 설정, 치트)이 파일의 값으로 바뀝니다.'),
              ('fs_cf_save', '{s3} 파일에 현재 설정을 덮어씁니다.'), ('fs_cf_del', '{s3} 파일을 지웁니다.^지운 파일은 되돌릴 수 없습니다.'),
              ('fs_saved', '설정을 {s3} 파일(자리 {reg1})에 저장했습니다.'), ('fs_loaded', '{s3} 파일의 설정을 불러왔습니다.'),
              ('fs_bad', '{s3} 파일을 읽지 못했습니다(파일이 없거나 형식이 다름).'), ('fs_deleted', '{s3} 파일을 지웠습니다.'),
              ('fs_full', '빈 자리가 없습니다. 지우거나 덮어쓰십시오.'), ('fs_noname', '이름을 먼저 입력하십시오.'), ('fs_dname', '설정 {reg2}'),
              ('fs_none', '파일을 먼저 고르십시오.'), ('fs_cur', '줄을 누르면 그 자리를 고르고, 파일이 있으면 이름을 위 칸에 넣습니다.'),      # fs_cur: 쓰지 않던 레코드(고른 자리: ...)를 목록 안내로 다시 쓴다(DSN-37, 레코드 번호 유지)
              ('fs_files_desc', '공용 설정과 치트 저장, 불러오기')]
TEXTS_SETS23 = [('sk_oso_ch_preset', '{!}osochpreset')]        # OSO_23: OSO 문구 목록 끝
TEXT_OF.update({f'oso_{k}': v for k, v in TEXTS_SETS + TEXTS_SETS23})
TITLE_ICON['fs_title'] = 'save'


def slot_branch(var, fn):
    """자리 번호(var)마다 fn(i)를 실행하는 분기(파일 이름·키가 빠른 문자열이라)."""
    return [x for i in range(N_FILES) for x in ('try_begin', f'eq {var} {i}', *fn(i), 'end_try')]


def index_open(d):
    return [f'dict_create {d}', f'dict_load_file_json {d} qstr_oso_sf_index']


def scripts(P):
    """P: OSO 수치 설정 목록(make_params). 반환: 스크립트 본문(문자열 연산)."""
    B = {}
    B['oso_set_write'] = ['store_script_param_1 :l0', 'dict_create :l1', f'dict_set_int :l1 qstr_oso_sf_magic {MAGIC}',
                          *[f'dict_set_int :l1 qstr_oso_ck_{k} oso_c_{k}' for k, *_ in P],
                          *[f'dict_set_int :l1 qstr_oso_sk_{v} {v}' for v in CH.VARS_FILE],
                          'call_script oso_set_ext_w :l1',
                          *slot_branch(':l0', lambda i: [f'dict_save_json :l1 qstr_oso_sf{i}']), 'dict_free :l1']
    # 읽기 → reg0 1 적용, 0 파일 없음·형식 다름(아무것도 바꾸지 않음). 없는 키는 지금 값 그대로
    rd = ['store_script_param_1 :l0', 'assign :l9 0', 'dict_create :l1', *slot_branch(':l0', lambda i: [f'dict_load_file_json :l1 qstr_oso_sf{i}']),
          'dict_get_int :l2 :l1 qstr_oso_sf_magic 0', 'try_begin', f'eq :l2 {MAGIC}']
    for k, _d, lo, hi, *_ in P:
        rd += [f'dict_get_int oso_c_{k} :l1 qstr_oso_ck_{k} oso_c_{k}', f'val_clamp oso_c_{k} {lo} {hi + 1}']
    # 치트는 치트 사용을 켠 세이브에서만 읽는다(OSO2-U03)
    rd += ['try_begin', 'eq oso_cheat 1', *[x for v in CH.VARS_FILE for x in (f'dict_get_int {v} :l1 qstr_oso_sk_{v} {v}', f'val_clamp {v} 0 2')], 'end_try']
    rd += ['call_script oso_set_ext_r :l1', 'call_script oso_cfg_save', 'assign :l9 1', 'end_try', 'dict_free :l1', 'assign reg0 :l9']
    B['oso_set_read'] = rd
    B['oso_set_ext_w'] = ['store_script_param_1 :l0']      # 17단계(OMCS)가 omcs_c_* 쓰기로 바꾼다
    B['oso_set_ext_r'] = ['store_script_param_1 :l0']
    # 자리 이름 → s3, reg0 1 목록에 있음
    B['oso_set_name'] = ['store_script_param_1 :l0', 'assign :l9 0', *index_open(':l1'), 'str_store_string 3 qstr_oso_fs_empty',
                         *slot_branch(':l0', lambda i: ['try_begin', f'dict_has_key :l1 qstr_oso_sk{i}', f'dict_get_str 3 :l1 qstr_oso_sk{i}', 'assign :l9 1', 'end_try']),
                         'dict_free :l1', 'assign reg0 :l9']
    # 자리 <i>에 이름 s23을 올린다
    B['oso_set_reg'] = ['store_script_param_1 :l0', *index_open(':l1'), *slot_branch(':l0', lambda i: [f'dict_set_str :l1 qstr_oso_sk{i} 23']),
                        'dict_save_json :l1 qstr_oso_sf_index', 'dict_free :l1']
    B['oso_set_delete'] = ['store_script_param_1 :l0', *index_open(':l1'),
                           *slot_branch(':l0', lambda i: [f'dict_delete_file_json qstr_oso_sf{i}', f'dict_erase :l1 qstr_oso_sk{i}']),
                           'dict_save_json :l1 qstr_oso_sf_index', 'dict_free :l1']
    # 새 이름으로 저장 → reg0 자리, -1 빈 자리 없음, -2 이름 없음. 같은 이름이 있으면 그 자리에 덮어쓴다
    nw = [f'str_store_troop_name_plural 23 {S3}', 'assign :l5 -2', 'try_begin', '!str_is_empty 23',
          *index_open(':l1'), 'assign :l2 -1', 'assign :l3 -1']
    for i in range(N_FILES):
        nw += ['try_begin', f'dict_has_key :l1 qstr_oso_sk{i}', f'dict_get_str 21 :l1 qstr_oso_sk{i}',
               'try_begin', '!ge :l2 0', 'str_equals 21 23', f'assign :l2 {i}', 'end_try',
               ELSE, '!ge :l3 0', f'assign :l3 {i}', 'end_try']
    nw += ['dict_free :l1', 'try_begin', '!ge :l2 0', 'assign :l2 :l3', 'end_try', 'assign :l5 -1', 'ge :l2 0',
           'call_script oso_set_write :l2', 'call_script oso_set_reg :l2', 'assign :l5 :l2', 'end_try', 'assign reg0 :l5']
    B['oso_set_new'] = nw
    return B


def omcs_ext(PO):
    """17단계: oso_set_ext_w·ext_r를 OMCS 수치 설정(omcs_c_*)으로 채운다. PO = OMCS 설정 목록."""
    w = ['store_script_param_1 :l0', *[f'dict_set_int :l0 qstr_omcs_ck_{k} omcs_c_{k}' for k, *_ in PO]]
    r = ['store_script_param_1 :l0']
    for k, _d, lo, hi, *_ in PO:
        r += [f'dict_get_int omcs_c_{k} :l0 qstr_omcs_ck_{k} omcs_c_{k}', f'val_clamp omcs_c_{k} {lo} {hi + 1}']
    return dict(oso_set_ext_w=w, oso_set_ext_r=r + ['call_script omcs_cfg_save'])


def presentation(mesh, text, place, keep):
    """설정 파일 화면(load, run, event)."""
    _, _, tbutton, gbutton, panel, _, ptext = ui_kit(mesh, text, place, keep)
    row, _, _ = ui_ext(mesh, text, place, keep)
    back = f'start_presentation {SETTINGS}'
    me = f'start_presentation {PRSNT}'
    ok_s, cancel_s = CONFIRM_SLOTS
    sel = f'troop_get_slot :l30 {S3} {SEL_SLOT}'
    ld = ['presentation_set_duration 999999', 'set_fixed_point_multiplier 1000', *frame(mesh, place, TITLE_ICON['fs_title'], foot=True),
          *text('fs_title', 500, 690, TF_CENTER | TF_OUTLINE), sel, f'val_clamp :l30 -1 {N_FILES}',
          *[f'troop_set_slot {STORE} {UI_SLOT + UI0 + k} -1' for k in range(16)], f'troop_set_slot {STORE} {ok_s} -1', f'troop_set_slot {STORE} {cancel_s} -1',
          'try_begin', 'eq oso_confirm 0',
          *card(mesh, place, 50, 588, 900, 54),
          *list_well(mesh, place, 'l', 540, N_FILES, 37),
          *text('fs_note', 50, 650), *size(860), *color(MUTED),
          *text('fs_cur', NOTE_X, 140), *size(850), *color(MUTED),      # DSN-37: 목록 줄을 누르면 일어나는 일(목록 아래, 알림 구역 오른쪽)
          *text('fs_newname', 70, 604), 'create_simple_text_box_overlay reg20', 'position_set_x 1 320', 'position_set_y 1 1000', 'overlay_set_size reg20 1',
          *place(176, 602), *keep(UI0 + 10), f'str_store_troop_name_plural 1 {S3}', 'overlay_set_text reg20 1',
          *icon(mesh, place, 'save', 540, 597, 34), *gbutton('fs_new', 682, 594, UI0 + 11, 220, 42)]
    for i in range(N_FILES):
        ld += ['call_script oso_set_name %d' % i, f'assign reg1 {i + 1}', *row('fs_row', 'l', 540 - 37 * i, UI0 + i, [f'eq :l30 {i}']),
               'try_begin', '!eq reg0 1', f'!eq :l30 {i}', *color(MUTED), 'end_try']      # DSN-32: 빈 자리 줄은 프리셋 목록의 빈 자리와 같은 흐린 색(고른 줄은 고른 색 그대로)
    ld += ['try_begin', 'ge :l30 0', 'call_script oso_set_name :l30',
           'try_begin', 'eq reg0 1',
           *icon(mesh, place, 'load', 68, 27, 36), *gbutton('fs_load', 186, 24, UI0 + 12, 172, 42),
           *icon(mesh, place, 'save', 300, 27, 36), *gbutton('fs_over', 418, 24, UI0 + 13, 172, 42),
           *icon(mesh, place, 'remove', 532, 27, 36, RED), *gbutton('fs_del', 650, 24, UI0 + 14, 172, 42), *color(RED),
           *gbutton('fs_done', 850, 24, UI0 + 15, 172, 42),
           ELSE,      # 빈 자리(최종 검수 OSX-C06): 덮어쓸 것이 없으므로 완료만. 저장은 '새 이름으로 저장'으로
           *gbutton('fs_done', 500, 24, UI0 + 15, 190, 42), 'end_try',
           ELSE, *gbutton('fs_done', 500, 24, UI0 + 15, 190, 42), 'end_try',
           ELSE, 'call_script oso_set_name :l30',
           'try_begin', f'eq oso_confirm {CF_LOAD}', *panel(ptext('fs_cf_load')),
           ELSE, f'eq oso_confirm {CF_SAVE}', *panel(ptext('fs_cf_save')),
           ELSE, *panel([*ptext('fs_cf_del'), *color(RED)]), 'end_try',
           'end_try']
    run = ['try_begin', 'key_clicked 1', 'try_begin', 'gt oso_confirm 0', 'assign oso_confirm 0', me, ELSE, back, 'end_try', 'end_try']

    def on(k, acts):
        return [f'troop_get_slot :l2 {STORE} {UI_SLOT + UI0 + k}', 'try_begin', '!eq :l2 -1', 'eq :l0 :l2', *acts, 'end_try']
    need = lambda cf: ['try_begin', 'ge :l30 0', f'assign oso_confirm {cf}', ELSE, f'display_message qstr_oso_fs_none {NOTE_BAD}', 'end_try', me]  # noqa: E731
    ev = ['store_trigger_param_1 :l0', sel,
          f'troop_get_slot :l2 {STORE} {ok_s}', f'troop_get_slot :l3 {STORE} {cancel_s}',
          'try_begin', 'gt oso_confirm 0', '!eq :l2 -1', 'eq :l0 :l2', 'call_script oso_set_name :l30',
          'try_begin', f'eq oso_confirm {CF_LOAD}', 'call_script oso_set_read :l30',
          'try_begin', 'eq reg0 1', f'display_message qstr_oso_fs_loaded {NOTE_NEWS}', ELSE, f'display_message qstr_oso_fs_bad {NOTE_BAD}', 'end_try',
          # 이름 칸이 비어 있으면 저장하지 않는다(최종 검수 OSX-C06: 자리의 표시 문구가 이름으로 올라가지 않게)
          ELSE, f'eq oso_confirm {CF_SAVE}', f'str_store_troop_name_plural 23 {S3}',
          'try_begin', 'str_is_empty 23', f'display_message qstr_oso_fs_noname {NOTE_BAD}',
          ELSE, 'call_script oso_set_write :l30', f'str_store_troop_name_plural 23 {S3}', 'call_script oso_set_reg :l30', 'str_store_string_reg 3 23',
          'store_add reg1 :l30 1', f'display_message qstr_oso_fs_saved {NOTE_NEWS}', 'end_try',
          ELSE, 'call_script oso_set_delete :l30', f'display_message qstr_oso_fs_deleted {NOTE_NEWS}', 'end_try',
          'assign oso_confirm 0', me,
          ELSE, 'gt oso_confirm 0', '!eq :l3 -1', 'eq :l0 :l3', 'assign oso_confirm 0', me, 'end_try',
          *[x for i in range(N_FILES) for x in on(i, [f'troop_set_slot {S3} {SEL_SLOT} {i}', 'call_script oso_set_name %d' % i,
                                                     'try_begin', 'eq reg0 1', f'troop_set_plural_name {S3} 3', 'end_try', me])],
          *on(10, [f'troop_set_plural_name {S3} 0']),
          *on(11, [f'troop_get_slot :l4 {STORE} {UI_SLOT + UI0 + 10}', 'call_script oso_set_new',
                   'try_begin', 'ge reg0 0', f'troop_set_slot {S3} {SEL_SLOT} reg0', 'store_add reg1 reg0 1', 'str_store_string_reg 3 23', f'display_message qstr_oso_fs_saved {NOTE_NEWS}',
                   ELSE, 'eq reg0 -1', f'display_message qstr_oso_fs_full {NOTE_BAD}', ELSE, f'display_message qstr_oso_fs_noname {NOTE_BAD}', 'end_try', me]),
          *on(12, need(CF_LOAD)),
          *on(13, ['try_begin', '!ge :l30 0', f'display_message qstr_oso_fs_none {NOTE_BAD}',
                   ELSE, f'str_store_troop_name_plural 23 {S3}', 'str_is_empty 23', f'display_message qstr_oso_fs_noname {NOTE_BAD}',
                   ELSE, f'assign oso_confirm {CF_SAVE}', 'end_try', me]),
          *on(14, need(CF_DEL)), *on(15, [back])]
    return ld, run, ev


def settings_button(mesh, place, gbutton, text=None):
    desc = [*text('fs_files_desc', 632, 277), *size(860), *color(MUTED)] if text is not None else []
    ld = [*icon(mesh, place, 'save', 357, 271, 36), *gbutton('fs_files', 500, 268, SET_SLOT, 220, 42), *desc]
    ev = [f'troop_get_slot :l5 {STORE} {UI_SLOT + SET_SLOT}', 'try_begin', 'eq :l0 :l5', f'troop_set_slot {S3} {SEL_SLOT} -1', 'str_clear 0', f'troop_set_plural_name {S3} 0',
          'assign oso_confirm 0', f'start_presentation {PRSNT}', 'end_try']
    return ld, ev
