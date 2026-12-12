"""OSO·OMCS 치트 설정(docs/oso/OSO_20_ORDERS_RECHECK.md 5절, 결정 A129 = 사용자 답 2026-12-03).

세이브별 체크박스(변수 0 = 꺼짐, 옛 세이브도 꺼진 채로 열린다). 진입: 모드 옵션 → 기사단 요새 → 치트.
OSO(16단계):
  oso_ch_build  즉시 건설: 공사를 시작하면 완공 시각을 지금으로 두고 바로 완공 확인.
  oso_ch_allord 모든 기사단 모집: 기사단 바꾸기 목록에 지부와 상관없이 모든 기사단과 개인 기사단.
  oso_ch_free   비용 무료: 모집·원본 계열 승급·변환(명성·보석)·하사관 -> 기사·전투력 강화(돈·명성)·장비 개선.
  oso_ch_limit  한도·조건 해제: 주둔 한도 LIMIT, 자동 승급 학교 3등급 조건, 의무실 등급과 상관없이 부상병 전부 회복.
  버튼 '기사단 자금 +100만'(상한 FUNDS_CAP).
OMCS(17단계, 변수는 OSO 배치에 둔다):
  oso_ch_rank   계급 제한 해제: 군사 본부 등급과 상관없이 모집·승급.
  oso_ch_mfree  비용·유지비 면제: 지휘관 모집·승급·보충·장비 0, 주급·군대 유지비 0.
  oso_ch_state  지휘관 상태 고정: 부상 즉시 회복, 충성도 100.
  버튼 '군사 예산 +100만'(OMCS가 치트 화면에 넣는다).
훅은 생성된 스크립트(문자열 연산)에서 표식 연산을 찾아 끼운다. 표식이 없거나 여럿이면 멈춘다."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from oso_const import *  # noqa: E402,F401,F403
from oso_ui import *  # noqa: E402,F401,F403

PRSNT = 'prsnt_oso_cheat'
VARS_CH = ['oso_ch_build', 'oso_ch_allord', 'oso_ch_free', 'oso_ch_limit', 'oso_ch_rank', 'oso_ch_mfree', 'oso_ch_state']
LIMIT = 100000                  # 한도 해제 때 주둔 한도
GIFT = 1000000                  # 자금·예산 버튼 한 번
SLOT0 = 40                      # trp_oso_store_1 화면 슬롯 40~: 체크박스 40~46, 자금 47, 완료 48, (OMCS) 예산 49
BUDGET_SLOT = SLOT0 + 9
SET_SLOT = 33                   # 설정 화면의 '치트' 버튼(치트 사용을 켰을 때만)
USE_SLOT = 36                   # 설정 화면의 '치트 사용' 칸
BTN_Y, BTN_W = 228, 256         # 아래 버튼 줄(알림 구역 y 85~190 밖): 자금·관계와 퀘스트(OSO_21)·예산, 각 왼쪽 아이콘(h 30 = 너비 21, 간격 7)
BTN_X, GQ_W = (210, 514, 818), 290      # 버튼 가운데 x, 가운데 버튼 폭(DSN-12: 문구가 길어 넓힌다. 옆 버튼은 아이콘 자리를 내려고 바깥으로 8씩)
ROWS = [('oso', 'oso_ch_build', '즉시 건설', '시설 공사를 시작하면 바로 완공'),
        ('oso', 'oso_ch_allord', '모든 기사단 모집', '지부와 상관없이 모든 기사단과 개인 기사단을 기사단 바꾸기로'),
        ('oso', 'oso_ch_free', '비용 무료', '모집, 승급, 변환, 하사관 -> 기사, 전투력 강화, 장비 개선'),
        ('oso', 'oso_ch_limit', '한도와 조건 해제', '주둔 한도 없음, 자동 승급 학교 조건 없음, 의무실 전원 회복'),
        ('omcs', 'oso_ch_rank', '계급 제한 해제', '군사 본부 등급과 상관없이 지휘관 모집, 승급'),
        ('omcs', 'oso_ch_mfree', '비용, 유지비 면제', '지휘관 모집, 승급, 보충, 장비 비용과 주급, 군대 유지비 0'),
        ('omcs', 'oso_ch_state', '지휘관 상태 고정', '부상 즉시 회복, 충성도 100')]
TEXTS_CH = [('ch_title', '치트'), ('ch_open', '치트'), ('ch_oso', '기사단 요새'), ('ch_omcs', '군사 지휘'),
            *[(f'ch_r{i}', f'{a}: {b}') for i, (_, _, a, b) in enumerate(ROWS)],
            ('ch_gift', '기사단 자금 +100만'), ('ch_gifted', '기사단 자금 {reg1} 디나르를 더했습니다.'),
            ('ch_note', '이 세이브에만 적용, 끄면 원래 규칙(지은 시설, 모집한 병력, 더한 자금은 남음)'),
            ('ch_done', '완료'), ('ch_open_desc', '이 세이브 전용 치트와 퀘스트')]
# OSO_23: 프리셋 제한 없음(A138). 변수는 OSO 배치 끝, 문구는 OSO 문구 목록 끝(TEXTS_CH23), 화면 슬롯 51(50은 관계·퀘스트 버튼)
PRESET_ROW = ('oso', 'oso_ch_preset', '프리셋 제한 없음', '모든 병종으로 구성, 사용 불가 판정 없이 모집으로 채움')
PRESET_SLOT = 51
CKS_SLOT = 52                   # OSO_24 '개인 기사단'(oso_ckstat.CH_BTN)
VARS_FILE = VARS_CH + ['oso_ch_preset']        # 설정 파일에 넣는 치트
# 치트 사용(2차 최종 검수 OSO2-U03, 사용자 결정 U8): 세이브별 변수 oso_cheat(0 = 꺼짐). 켜야 설정 화면에 '치트' 버튼이 나온다(중립 국가와 같은 방식).
# 기사단 요새 설정 화면과 군사 지휘 설정 화면(omcs_ui)이 같은 값을 본다. 끄면 켜 둔 치트도 모두 끈다
USE_ACTS = ['assign oso_cheat :l1', 'val_clamp oso_cheat 0 2', 'try_begin', 'eq oso_cheat 0', *[f'assign {v} 0' for v in VARS_FILE], 'end_try']
# 불러오기·게임 시작 끝: 치트를 켠 채 저장한 옛 세이브는 칸이 켜진 채로 연다(쓰던 치트가 버튼 없이 숨어서 돌지 않게)
OLD_SAVE = ['try_begin', 'eq oso_cheat 0', *[f'or:eq {v} 1' for v in VARS_FILE[:-1]], f'eq {VARS_FILE[-1]} 1', 'assign oso_cheat 1', 'end_try']
TEXTS_CH23 = [('ch_r_preset', '%s: %s' % PRESET_ROW[2:])]
OMCS_TEXTS = [('ch_budget', '군사 예산 +100만'), ('ch_budgeted', '군사 예산 {reg1} 디나르를 더했습니다.')]
TEXT_OF.update({f'oso_{k}': v for k, v in TEXTS_CH + TEXTS_CH23})
TITLE_ICON['ch_title'] = 'cheat'


def cheat_on(var):
    return ['try_begin', f'eq {var} 1']


def splice(B, name, marker, before=(), after=(), count=1, end=False):
    """B[name]에서 marker(연속 연산 목록)를 찾아 앞·뒤에 연산을 끼운다. 찾은 수가 count가 아니면 멈춘다.
    end=True면 marker가 스크립트의 끝 연산이어야 한다(스크립트 끝에 끼우는 훅, 최종 검수 OSX-C05): 끝이 기대한 것과 다르면 멈춘다."""
    ops = B[name]; m = list(marker); n = len(m)
    if end:
        if n == 0 or ops[-n:] != m:
            raise PortError(f'치트 훅 {name}: 스크립트 끝이 표식 {m}이 아니다(끝 {ops[-max(n, 1):]})')
        ops[len(ops) - n:] = [*before, *m, *after]
        return
    at = [i for i in range(len(ops) - n + 1) if ops[i:i + n] == m]
    if len(at) != count:
        raise PortError(f'치트 훅 {name}: 표식 {m[:2]} {len(at)}곳({count}곳이어야 함)')
    for i in reversed(at):
        ops[i:i + n] = [*before, *m, *after]


def oso_hooks(B, lim):
    """16단계 스크립트 본문(문자열 연산)에 OSO 치트를 끼운다. od_hooks 뒤에 부른다.
    lim = 등급별 병영 한도(설정 변수 이름, oso_scripts.script_bodies에 준 것과 같은 목록): 한도 스크립트의 끝 표식에 쓴다."""
    # 즉시 건설
    splice(B, 'oso_build_start', ['assign oso_build_done :l4'], after=[*cheat_on('oso_ch_build'), 'store_current_hours oso_build_done', 'end_try'])
    splice(B, 'oso_build_start', ['assign reg0 :l9'], before=[*cheat_on('oso_ch_build'), 'eq :l9 1', 'call_script oso_build_check', 'end_try'], end=True)
    splice(B, 'oso_build_start', [f'display_message qstr_oso_fc_started {NOTE_NEWS}'], before=['try_begin', '!eq oso_ch_build 1'], after=['end_try'])      # 바로 끝나는 공사는 완공 알림 하나만
    # 모든 기사단 모집: 거점 검사 결과를 1로, 개인 기사단은 시설이 없어도
    splice(B, 'oso_ord_list', ['eq :l3 1'], before=[*cheat_on('oso_ch_allord'), 'assign :l3 1', 'end_try'])
    splice(B, 'oso_ord_list', ['ge oso_lv_cko 1'], before=['or:eq oso_ch_allord 1'])
    # 비용 무료
    splice(B, 'oso_recruit_calc', ['try_begin', 'eq oso_rc_dest 0'], before=[*cheat_on('oso_ch_free'), 'assign :l2 0', 'end_try'])
    splice(B, 'oso_convert_plan', ['troop_get_slot :l10 trp_player 7'], before=[*cheat_on('oso_ch_free'), 'assign :l8 0', 'assign :l9 0', 'end_try'])
    splice(B, 'oso_convert_plan', ['store_sub :l16 :l13 :l15', 'assign :l17 0'], after=['try_begin', 'eq :l8 0', 'assign :l17 :l16', 'end_try'])
    splice(B, 'oso_squire_plan', ['store_div :l4 oso_funds :l2'], after=[*cheat_on('oso_ch_free'), 'assign :l2 0', 'assign :l4 :l7', 'end_try'])
    # 한도·조건 해제
    top = ['try_begin', f'eq :l0 {len(lim)}', f'assign reg0 {lim[-1]}', 'end_try'] if len(lim) > 1 else [f'assign reg0 {lim[0]}']       # 가장 높은 등급의 한도를 넣는 끝 연산
    for n, m in (('oso_barracks_limit', top), ('oso_garrison_limit', ['try_begin', '!eq oso_suspended 0', f'assign reg0 {lim[0]}', 'end_try'])):
        splice(B, n, m, after=[*cheat_on('oso_ch_limit'), f'assign reg0 {LIMIT}', 'end_try'], end=True)
    splice(B, 'oso_auto_promote', ['ge oso_lv_school 3'], before=['or:eq oso_ch_limit 1'])
    splice(B, 'oso_daily', ['gt oso_lv_infirmary 0'], before=['or:eq oso_ch_limit 1'])
    splice(B, 'oso_daily', ['val_max :l9 1'], after=[*cheat_on('oso_ch_limit'), 'assign :l9 :l7', 'end_try'])
    # 자금 버튼
    B['oso_ch_gift'] = [f'store_sub :l0 {FUNDS_CAP} oso_funds', f'val_min :l0 {GIFT}', 'val_max :l0 0', 'val_add oso_funds :l0',
                        'try_begin', 'eq :l0 0', f'display_message qstr_oso_fn_cap {NOTE_BAD}', ELSE, 'assign reg1 :l0', f'display_message qstr_oso_ch_gifted {NOTE_NEWS}', 'end_try']


def extracted_hooks(ex, asm):
    """원본에서 떼어 온 스크립트(연산 튜플)의 끝에 비용 0을 붙인다."""
    ex['oso_upgrade_cost'] = ex['oso_upgrade_cost'] + asm([*cheat_on('oso_ch_free'), 'assign reg0 0', 'end_try'], 'oso_upgrade_cost')
    ex['oso_imp_cost'] = ex['oso_imp_cost'] + asm([*cheat_on('oso_ch_free'), 'assign reg30 0', 'assign reg29 0', 'end_try'], 'oso_imp_cost')
    ex['oso_ck_quote'] = ex['oso_ck_quote'] + asm([*cheat_on('oso_ch_free'), 'assign temp 0', 'end_try'], 'oso_ck_quote')


def omcs_hooks(B):
    """17단계 OMCS 스크립트 본문에 치트를 끼운다."""
    # 계급 제한
    splice(B, 'omcs_rc_open', ['try_begin', 'store_sub :l0 oso_lv_warhq 1'], after=['eq oso_ch_rank 0'])
    splice(B, 'omcs_rc_check', ['!gt oso_lv_warhq omcs_rc_rank'], before=['eq oso_ch_rank 0'])
    splice(B, 'omcs_rk_check', ['store_add :l10 :l5 1', '!gt oso_lv_warhq :l10'], before=['eq oso_ch_rank 0'])
    # 비용·유지비
    splice(B, 'omcs_rc_check', ['call_script omcs_avail'], before=[*cheat_on('oso_ch_mfree'), 'assign :l1 0', 'end_try'])
    splice(B, 'omcs_rk_check', ['assign :l8 0'], before=[*cheat_on('oso_ch_mfree'), 'assign :l7 0', 'end_try'])
    splice(B, 'omcs_price', ['assign reg0 :l2'], before=[*cheat_on('oso_ch_mfree'), 'assign :l2 0', 'end_try'], end=True)
    splice(B, 'omcs_gear_try', ['call_script omcs_gear_price :l4 :l5', 'assign :l7 reg0'], after=[*cheat_on('oso_ch_mfree'), 'assign :l7 0', 'end_try'])
    # 계급 장비 일괄 구입: 비용 합(:l8)만 0. omcs_gear_price는 낀 장비와 값을 견주는 데도 쓰므로 건드리지 않는다
    splice(B, 'omcs_gear_auto', ['call_script omcs_gear_free', 'try_begin', 'eq :l3 0', 'try_begin', 'eq :l9 0'], before=[*cheat_on('oso_ch_mfree'), 'assign :l8 0', 'end_try'])
    for n, m in (('omcs_rank_wage', ['val_div :l1 100', 'assign reg0 :l1']), ('omcs_upkeep', ['end_try', 'assign reg0 :l1'])):      # 계급 주급(omcs_wage가 부름, 모집 화면 표시도 같이 0)
        splice(B, n, m, after=[*cheat_on('oso_ch_mfree'), 'assign reg0 0', 'end_try'], end=True)
    # 상태 고정
    splice(B, 'omcs_heal', ['troop_set_health :l3 :l4'], before=[*cheat_on('oso_ch_state'), 'assign :l4 100', 'end_try'])
    splice(B, 'omcs_loyal', ['val_clamp :l6 0 101'], before=[*cheat_on('oso_ch_state'), 'assign :l6 100', 'end_try'])
    B['omcs_ch_budget'] = [f'store_sub :l0 {FUNDS_CAP} omcs_budget', f'val_min :l0 {GIFT}', 'val_max :l0 0', 'val_add omcs_budget :l0',
                           'try_begin', 'eq :l0 0', f'display_message qstr_omcs_bg_cap {NOTE_BAD}', ELSE, 'assign reg1 :l0', f'display_message qstr_omcs_ch_budgeted {NOTE_NEWS}', 'end_try']


def presentation(mesh, text, place, keep):
    """치트 화면(load, run, event). 체크박스는 세이브 변수를 바로 바꾼다."""
    reset, _, _, gbutton, _, _, _ = ui_kit(mesh, text, place, keep)
    import oso_gmq as GQ
    back = f'start_presentation {SETTINGS}'
    ld = ['presentation_set_duration 999999', 'set_fixed_point_multiplier 1000',
          'try_begin', '!eq oso_cheat 1', 'presentation_set_duration 0', 'end_try',      # 치트 사용이 꺼져 있으면 닫는다(17단계가 이 블록 끝에 덧붙이므로 본문을 감싸지 않는다)
          *reset(list(range(SLOT0, SLOT0 + 10)) + [GQ.OPEN_SLOT, PRESET_SLOT, CKS_SLOT]),
          *frame(mesh, place, TITLE_ICON['ch_title'], foot=True),
          *text('ch_title', 500, 690, TF_CENTER | TF_OUTLINE)]
    # 두 묶음의 안쪽 여백을 같게: 판 위 선 → 제목 30, 제목 → 선 12, 마지막 줄 → 판 아래 14
    # (예전에는 군사 지휘 판 위가 제목에 22로 붙어 제목이 위로 치우쳐 보였다. 2026-12-05 사용자 보고)
    y = {'oso': 620, 'omcs': 402}
    ld += [*card(mesh, place, 50, 454, 900, 208), *text('ch_oso', 70, 632),
           'assign reg1 oso_funds', *text('hq_funds', 930, 634, TF_RIGHT), *size(900), *color(MUTED),
           *rule(mesh, place, 70, 620, 860),
           *card(mesh, place, 50, 296, 900, 148), *text('ch_omcs', 70, 414), *rule(mesh, place, 70, 402, 860),
           *card(mesh, place, 50, 190, 900, 98)]
    k = {'oso': 0, 'omcs': 0}
    rows = [(grp, var, SLOT0 + i, f'ch_r{i}') for i, (grp, var, _, _) in enumerate(ROWS)]
    rows.insert(4, (PRESET_ROW[0], PRESET_ROW[1], PRESET_SLOT, 'ch_r_preset'))      # OSO 줄 끝
    for grp, var, sl, q in rows:
        yy = y[grp] - 32 - 30 * k[grp]; k[grp] += 1
        ld += [f'create_check_box_overlay reg20 {mesh["mesh_checkbox_off"]} {mesh["mesh_checkbox_on"]}', *place(84, yy + 4), *keep(sl),
               f'overlay_set_val reg20 {var}', *text(q, 116, yy), *size(900)]
    g_ld, g_ev = GQ.cheat_button(gbutton, mesh, place)       # OSO_21 기사단 관계와 퀘스트
    ld += [*icon(mesh, place, 'finance', BTN_X[0] - BTN_W // 2 - 28, BTN_Y + 5, 30), *gbutton('ch_gift', BTN_X[0], BTN_Y, SLOT0 + 7, BTN_W, 42), *g_ld,
           *text('ch_note', 500, 196, TF_CENTER), *size(880), *color(MUTED),      # DSN-06: 버튼 줄 바로 아래(구역 위)
           *icon(mesh, place, 'cko', 290 - 95 - 28, 29, 32), *gbutton('cks_cheat', 290, 24, CKS_SLOT, 190, 42),      # OSO_24 개인 기사단 능력치·장비
          *gbutton('ch_done', 710, 24, SLOT0 + 8, 190, 42)]      # 닫는 버튼은 맨 오른쪽(DSN-50)
    run = ['try_begin', 'key_clicked 1', back, 'end_try']
    ev = ['store_trigger_param_1 :l0', 'store_trigger_param_2 :l1']
    for i, (_, var, _, _) in [*enumerate(ROWS), (PRESET_SLOT - SLOT0, PRESET_ROW)]:
        ev += [f'troop_get_slot :l2 {STORE} {UI_SLOT + SLOT0 + i}', 'try_begin', 'eq :l0 :l2', f'assign {var} :l1', f'val_clamp {var} 0 2', 'end_try']
    ev += [f'troop_get_slot :l2 {STORE} {UI_SLOT + SLOT0 + 7}', 'try_begin', 'eq :l0 :l2', 'call_script oso_ch_gift', f'start_presentation {PRSNT}', 'end_try',
           f'troop_get_slot :l2 {STORE} {UI_SLOT + SLOT0 + 8}', 'try_begin', 'eq :l0 :l2', back, 'end_try', *g_ev,
           f'troop_get_slot :l2 {STORE} {UI_SLOT + CKS_SLOT}', 'try_begin', 'eq :l0 :l2', 'call_script oso_cks_open 1', 'end_try']
    return ld, run, ev


def settings_button(mesh, place, gbutton, text=None):
    """설정 화면(prsnt_oso_settings)의 '치트 사용' 칸과 '치트' 버튼(켰을 때만): 불러오기 끝, 이벤트 분기."""
    desc = [*text('ch_open_desc', 632, 215), *size(860), *color(MUTED)] if text is not None else []
    use = [f'create_check_box_overlay reg20 {mesh["mesh_checkbox_off"]} {mesh["mesh_checkbox_on"]}', *place(104, 219), f'troop_set_slot {STORE} {UI_SLOT + USE_SLOT} reg20',
           'overlay_set_val reg20 oso_cheat', *(text('set_cheat', 140, 215) if text is not None else [])]
    # 이 화면은 칸을 비우지 않는다: 버튼을 그리지 않을 때 칸을 -1로 두지 않으면 지난번 번호를 받은 다른 버튼(설정 파일)이 치트 화면을 연다
    ld = [*use, 'try_begin', 'eq oso_cheat 1', *icon(mesh, place, 'cheat', 357, 209, 36), *gbutton('ch_open', 500, 206, SET_SLOT, 220, 42), *desc,
          ELSE, f'troop_set_slot {STORE} {UI_SLOT + SET_SLOT} -1', 'end_try']
    ev = [f'troop_get_slot :l5 {STORE} {UI_SLOT + USE_SLOT}', 'try_begin', 'eq :l0 :l5', *USE_ACTS, f'start_presentation {SETTINGS}', 'end_try',
          f'troop_get_slot :l5 {STORE} {UI_SLOT + SET_SLOT}', 'try_begin', 'eq oso_cheat 1', 'eq :l0 :l5', f'start_presentation {PRSNT}', 'end_try']
    return ld, ev


def omcs_entry(mesh):
    """OMCS가 치트 화면에 넣는 예산 버튼과 그 왼쪽 아이콘(17단계): (불러오기 끝에 더할 연산, 이벤트 끝에 더할 연산).
    아이콘은 OMCS가 있을 때만 그린다(OSO 단계에서 숨겨 두었다 되살리는 방식은 게임에서 보이지 않았다, 2026-12-03)."""
    place = lambda x, y: [f'position_set_x 1 {x}', f'position_set_y 1 {y}', 'overlay_set_position reg20 1']  # noqa: E731
    ld = [*icon(mesh, place, 'budget', BTN_X[2] - BTN_W // 2 - 28, BTN_Y + 5, 30),
          'create_game_button_overlay reg20 qstr_omcs_ch_budget', f'position_set_x 1 {BTN_W}', 'position_set_y 1 42', 'overlay_set_size reg20 1',
          f'position_set_x 1 {BTN_X[2]}', f'position_set_y 1 {BTN_Y}', 'overlay_set_position reg20 1', f'troop_set_slot {STORE} {UI_SLOT + BUDGET_SLOT} reg20']
    ev = [f'troop_get_slot :l2 {STORE} {UI_SLOT + BUDGET_SLOT}', 'try_begin', 'eq :l0 :l2', 'call_script omcs_ch_budget', f'start_presentation {PRSNT}', 'end_try']
    return ld, ev
