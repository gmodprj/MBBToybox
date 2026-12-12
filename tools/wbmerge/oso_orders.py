"""OSO 생성기: 기사단 확장(docs/oso/OSO_19_ORDERS.md, 결정 A125~A128 = 사용자 답 2026-12-02).

A125 다른 기사단: 플레이어가 영주인 도시·성에 지부(거점 슬롯 289)가 있는 다른 기사단도 모집소·승급소에서 고른다(기사단 바꾸기).
     고른 기사단은 oso_ord_sel(0 = 소속 기사단). 모집·변환·원본 계열 승급·하사관 -> 기사 스크립트가 oso_validate 뒤에 oso_ord_pick을 불러
     기사·하사관·세력·변환 원본(reg1~reg5)을 고른 기사단 것으로 바꾼다. 변환 명성은 원본 작전실 공식(그 기사단과의 관계)에 학교 할인.
A126 귀족 신병: 요새 자체 인원 oso_nb_pool. 주간 정산 때 훈련장 등급 x 설정만큼 늘고(효과 정지 중 없음) 등급 x 설정이 최대.
     모집소 셋째 병종 '귀족 신병', 1명 모집가는 설정(기본 500), 기사단 자금에서. 병종은 그 기사단의 귀족(A150, NOBLE_OF_ORDER. 개인 기사단은 왕국 문화, 왕국이 없으면 펜도르).
A127 개인 기사단 지부: 시설(최대 1등급, 기본 2만·7일). 건설 조건 명예 30·쿠알리스 보석 1개(시작할 때 보석을 쓰고 취소하면 돌려준다).
     완공되면 개인 기사단(CKO)이 기사단 바꾸기 목록에 들어가고, 기사단 화면에서 장비 개선(원본 장비 화면을 그대로 쓰고 비용은 기사단 자금)·신병 성별 기준.
A128 전투력 강화: 소속 기사단, 지부가 있는 다른 기사단, 개인 기사단(지부 시설이 있을 때)을 기사단 화면에서 강화. 원본 작전실 공식·효과를 빌드 때 떼어 쓰고
     돈은 기사단 자금, 명성은 원본처럼 가용 명성(슬롯 156 누적).
상태는 trp_oso_store_3의 슬롯: 화면 0~79, 기사단 목록 100(수)·101~."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from oso_const import *  # noqa: E402,F401,F403
from oso_ui import *  # noqa: E402,F401,F403

S3 = STORES[2]
LIST_N, LIST = 100, 101
CHAPTER_SLOT = 289             # 거점의 기사단 지부(원본, 기사 병종)
IMP_SLOT = 162                 # 기사 병종의 강화 단계(원본)
PRESTIGE, PRESTIGE_USED = 7, 156
PRSNT = 'prsnt_oso_orders'
RET_ORDERS = 4                 # 요새 메뉴가 다시 열 화면(oso_patch의 RET_SLOT 값)
CF_IMP, CF_BUY, CF_REMOVE = 20, 21, 22
PREV5_BTN, NEXT5_BTN = 29, 33  # 개인 기사단 탭의 갈래 5칸 건너뛰기(26·27은 한 칸)
CKS_BTN = 28                   # 개인 기사단 탭의 '능력치 수정'(OSO_24, oso_ckstat.OD_BTN)
# 개인 기사단 이름 바꾸기(2026-12-05 사용자 요청): 확인 패널 CF_NAME, 하단 버튼 슬롯 NAME_BTN, 입력칸 슬롯 NAME_UI~+2.
# 고치는 중인 이름은 이름을 쓰지 않는 보관 병종의 복수형 이름 칸에 둔다(글자 레지스터는 화면을 다시 열면 남지 않음. oso_sets·oso_preset과 같은 방식)
CF_NAME, NAME_BTN, NAME_UI = 23, 6, 30
NAME_MAX = 20                  # 이름마다 글자 수 한도(str_length는 글자 수를 센다. OMCS 지휘관 이름 16과 같은 검사)
NAME_BUF = (STORES[1], STORES[3], STORES[9])      # 기사단, 기사, 하사관
ORDER_FAC = 'fac_player_knights'
ORDER_TROOPS = (('trp_player_knight', 'trp_player_knight_save'), ('trp_player_sergeant', 'trp_player_sergeant_save'))  # 원본 이름 짓기 화면(prsnt_name_order)이 바꾸는 병종
NOBLES = [('fac_culture_1', 'trp_sarleon_nobleman'), ('fac_culture_2', 'trp_rav_nobleman'), ('fac_culture_3', 'trp_dshar_nobleman'),
          ('fac_culture_4', 'trp_fierd_noblewoman'), ('fac_culture_5', 'trp_empire_nobleman')]
NOBLE_DEFAULT = 'trp_pendor_nobleman'
# A150(2026-12-10, 사용자 결정): 요새의 변환 원본과 귀족 신병은 기사단마다 귀족 한 종. 기사 원본(get_knighthood_order_info reg21)의 문화를 따르고,
# 원본이 여성 모험가인 매 기사단은 파이어즈베인 귀족. 개인 기사단(trp_player_knight)은 왕국 문화(NOBLES), 왕국이 없으면 펜도르.
# 원본 작전실 변환과 원본 계열 승급 표(oso_lines)는 원본 표 그대로 둔다.
NOBLE_OF_ORDER = {
    'trp_dragon_knight': 'trp_rav_nobleman', 'trp_lion_knight': 'trp_sarleon_nobleman', 'trp_empire_immortal': 'trp_empire_nobleman',
    'trp_dshar_windrider': 'trp_dshar_nobleman', 'trp_lady_valkyrie': 'trp_fierd_noblewoman', 'trp_griffon_knight': 'trp_pendor_nobleman',
    'trp_falcon_knight': 'trp_fierd_noblewoman', 'trp_raven_spear_knight': 'trp_rav_nobleman', 'trp_radiant_cross_knight': 'trp_pendor_nobleman',
    'trp_clarion_ranger': 'trp_sarleon_nobleman', 'trp_dawn_knight': 'trp_pendor_nobleman', 'trp_ebony_gauntlet': 'trp_pendor_nobleman',
    'trp_shadow_centurion': 'trp_empire_nobleman', 'trp_silvermist_ranger': 'trp_pendor_nobleman', 'trp_eventide_knight': 'trp_pendor_nobleman',
    'trp_phoenix_knight': 'trp_empire_nobleman', 'trp_shadowwolves_knight': 'trp_empire_nobleman', 'trp_scorpion_assassin_knight': 'trp_dshar_nobleman',
    'trp_kraken_knight': 'trp_fierd_noblewoman'}
VARS_OD = ['oso_ord_sel', 'oso_nb_pool', 'oso_lv_cko', 'oso_od_tab', 'oso_od_row', 'oso_ck_troop', 'oso_ck_cat', 'oso_ck_eq']
LATE_KEYS = ('cko_', 'nb_')    # 설정 변수(oso_c_*) 중 이 묶음은 변수 목록 끝에
SCRIPTS = ['oso_ord_list', 'oso_ord_ok', 'oso_ord_pick', 'oso_ord_next', 'oso_nb_troop', 'oso_nb_week',
           'oso_imp_cost', 'oso_imp_do', 'oso_ck_quote', 'oso_ck_buy', 'oso_ck_remove', 'oso_ck_setcat', 'oso_ck_open', 'oso_ck_back']
EXTRACTED_OD = {'oso_imp_cost', 'oso_imp_do', 'oso_ck_quote', 'oso_ck_buy', 'oso_ck_remove'}
UPG_MENU = 'menu_upgrade_screen'
# 원본 대화(작전실): 강화 비용(NPC 줄 조건)·효과(플레이어 줄 결과), 장비 견적(관리인 시작 줄 조건)·주문·빼기(플레이어 줄 결과), 장비 갈래 선택지
DLG_IMP_COST = 'dlga_pop2_war_room_improve_troops:pop2_war_room_improve_troops_response'
DLG_IMP_DO = 'dlga_pop2_war_room_improve_troops_response:pop2_war_room_menu'
DLG_QUOTE = 'dlga_start:pop2_upgrade_equip_confirm'
DLG_BUY = 'dlga_pop2_upgrade_equip_confirm:pop2_war_room_menu'
DLG_REMOVE = 'dlga_pop2_remove_equip_confirm:pop2_war_room_menu'
DLG_HORSE = 'dlga_pop2_war_room_buy_horses:close_window'
CAT_FROM = ('dlga_pop2_war_room_buy_armor_choice:', 'dlga_pop2_war_room_buy_weapons_choice:')

TEXTS_OD = [
    ('f_orders', dict(FEATURES)['orders']), ('fn_cko', FAC_NAMES['cko']),
    ('od_title', '기사단 관리'),
    ('od_sel', '기사단: {s1}'), ('od_next', '기사단 바꾸기'),
    ('od_tab_imp', '전투력 강화'), ('od_tab_cko', '개인 기사단'),
    ('od_imp_row', '{reg1}/10단계, 다음 {reg2} 디나르, 명성 {reg3}'),
    ('od_imp_row_max', '{reg1}/10단계 (최고)'),
    ('od_imp_help', '강화: 기사, 하사관의 속성, 숙련과 기사단 관계, 계급 점수 상승'),
    ('od_imp_note', '대상: 소속, 영지 지부, 개인 기사단(지부 완공 시)'),
    ('od_imp_go', '강화'),
    ('od_imp_why_max', '이미 최고 단계입니다.'), ('od_imp_why_funds', '기사단 자금이 모자랍니다.'), ('od_imp_why_renown', '가용 명성이 모자랍니다.'),
    ('od_cf_imp', '{s1} 전투력을 {reg1}단계로 강화합니다.^자금 -{reg2} (남는 자금 {reg4} 디나르), 명성 -{reg3} (남는 명성 {reg5})'),
    ('od_imp_done', '{s1}을(를) {reg1}단계로 강화했습니다.'),
    ('od_imp_fail', '강화하지 못했습니다(자금, 명성, 단계가 바뀜).'),
    ('od_ck_none', '개인 기사단 지부가 없습니다. 시설 화면에서 건설하십시오.'),
    ('od_ck_none2', '건설 조건: 명예 {reg1} 이상, 쿠알리스 보석 {reg2}개'),
    ('od_ck_gender', '신병 성별 기준'),
    ('od_ck_g_state', '기사: {s1}, 하사관: {s2}'),
    ('od_male', '남성'), ('od_female', '여성'),
    ('od_ck_km', '기사 남성만'), ('od_ck_kf', '기사 여성만'), ('od_ck_sm', '하사관 남성만'), ('od_ck_sf', '하사관 여성만'),
    ('od_ck_g_done', '신병 모집 기준을 바꿨습니다.'),
    ('od_ck_equip', '장비 개선'),
    ('od_ck_knight', '기사'), ('od_ck_sergeant', '하사관'),
    ('od_ck_busy', '{s1}: {s11}(으)로 교체 중, {reg1}일 남음'),
    ('od_ck_idle', '{s1}: 교체 중인 장비 없음'),
    ('od_ck_cat', '갈래: {s1} ({reg1}/{reg2})'), ('od_prev', '이전'), ('od_nextc', '다음'),
    ('od_ck_go', '장비 고르기'),
    ('od_ck_why_busy', '이 병종은 이미 장비를 바꾸는 중입니다. 끝난 뒤 다시 하십시오.'),
    ('od_ck_note', '모집, 변환, 승급은 모집소, 승급소의 기사단 바꾸기로'),
    ('od_cf_buy', '{s1}: {s3} 장비를 주문합니다.^비용 {reg1} 디나르, {reg2}일 소요 (기사단 자금 {reg3} -> {reg4})'),
    ('od_cf_buy_short', '{s1}: {s3} 장비를 주문할 수 없습니다.^비용 {reg1} 디나르 (기사단 자금 {reg3} 디나르, {reg4} 디나르 부족)'),
    ('od_cf_remove', '{s1}의 {s3} 장비를 제거합니다.'),
    ('od_ck_nochange', '바꾼 장비가 없습니다.'),
    ('od_ck_ordered', '{s1} 장비를 주문했습니다. {reg1}일 뒤 바뀝니다. (기사단 자금 -{reg2} 디나르)'),
    ('od_ck_removed', '장비에서 뺐습니다.'),
    ('od_ck_fail', '주문하지 못했습니다(기사단 자금이 모자람).'),
    ('od_renown', '가용 명성 {reg1}'),
    ('rc_noble', '귀족 신병'),
    ('rc_nb_price', '주급 {reg1} 디나르, 1명 모집가 {reg2} 디나르 (고정)'),
    ('rc_nb_pool', '귀족 신병 인원 {reg1}명 (매주 +{reg2}명, 최대 {reg3}명, 훈련장 등급에 따름)'),
    ('rc_max_noble', '모집 가능 최대 {reg1}명 (제한: 귀족 신병 인원)'),
    ('nb_week', '귀족 신병 {reg1}명이 기사단 요새를 찾아왔습니다(모두 {reg2}명).'),
    ('fx_cko', '개인 기사단 모집, 변환, 장비 개선'),
    ('rp_47', '{reg1}일: 귀족 신병 {reg2}명이 찾아옴 (모두 {reg3}명)'),
    ('rp_48', '{reg1}일: {s1} 전투력 강화 {reg2}단계, {reg3} 디나르'),
    ('rp_49', '{reg1}일: {s1} 장비 주문 ({reg2}일 뒤 교체), {reg3} 디나르'),
    ('od_imp_name', '{s1}'),
    ('od_imp_sel', '선택: {s1} (현재 {reg1}단계)'),
    ('od_imp_ready', '강화 가능: 자금 {reg2} 디나르, 명성 {reg3}'),
    ('od_ck_equip_sub', '맨 왼쪽 병사만 바꿉니다(가운데 칸은 안 씀). 요구치 미달 장비는 놓이지 않습니다.'),
    ('od_cf_remove_warn', '들인 비용과 시간은 돌려받지 못합니다.'),
    ('od_ck_building', '개인 기사단 지부를 건설 중입니다. 완공까지 {reg1}시간 남았습니다.'),
    ('od_ck_none_cost', '건설 비용: {reg1} 디나르, 건설 기간: {reg2}일'),
    ('od_ck_req_h', '조건 1 - 명예 {reg1} 이상 (현재 {reg3}: {s1})'),
    ('od_ck_req_g', '조건 2 - 쿠알리스 보석 {reg2}개 (보유 {reg4}개: {s1})'),
    ('od_ck_unlock', '완공 시: 신병 성별 기준, 장비 개선, 모집소와 승급소에서 개인 기사단 선택'),
    ('od_to_fac', '시설로 이동'),
    ('fc_cko_req', '선행 조건: 명예 {reg1} (현재 {reg3}), 보석 {reg2}개 (보유 {reg4}개)'),
    ('fc_why_cko_both', '명예와 쿠알리스 보석이 모두 모자랍니다.'),
    ('fc_why_cko_honor', '명예가 모자랍니다.'),
    ('fc_why_cko_gems', '쿠알리스 보석이 모자랍니다.'),
    ('rc_nb_pool_none', '귀족 신병 인원 {reg1}명 (훈련장 미건설, 주간 증가 없음)'),
    ('rc_nb_pool_susp', '귀족 신병 인원 {reg1}명 (시설 효과 정지 중, 주간 증가 없음)'),
    ('cfg_pg_cko', '개인 기사단 지부, 귀족 신병'),
    ('fc_cf_funds', '기사단 자금 {reg4} -> {reg5} 디나르'),
    ('fc_cf_cko_gem', '쿠알리스 보석 {reg4}개 추가 소모'),
    ('fc_cf_cancel_gem', '쿠알리스 보석 {reg3}개도 함께 돌려받습니다.'),
    ('pt_row_top', '{s1}: 병력 {reg1}명, 포로 {reg2}명'),
    ('pt_row_st', '{s2}'),
    ('pt_cf_return', '{s1}: 요새로 귀환합니다 (도착 시 해산).^병력 {reg1}명은 사라지고 포로 {reg2}명은 요새로 넘어갑니다.'),
    ('op_sel_locked', '지휘부 등급 부족으로 편성할 수 없습니다'),
    ('set_cfg_desc', '모든 세이브 공용 수치 조정'),
    ('od_nm_go', '이름 바꾸기'),
    ('od_nm_title', '개인 기사단 이름 바꾸기'),
    ('od_nm_fac', '기사단 이름'), ('od_nm_knight', '기사 이름'), ('od_nm_sergeant', '하사관 이름'),
    ('od_nm_note', f'이름마다 1~{NAME_MAX}자. 입력한 뒤 확인을 누르십시오.'),
    ('od_nm_done', '개인 기사단 이름을 바꿨습니다.'),
    ('od_nm_bad', f'이름은 1~{NAME_MAX}자여야 합니다. 바꾸지 않았습니다.'),
    ('od_nm_def', '신 기사단!'),          # 기존 세이브의 기본 세력 이름(order_names가 번역 파일과 같은지 확인)
]
TEXT_OF.update(dict(TEXTS_OD))
TITLE_ICON['od_title'] = 'order'


def _dlg(out):
    """conversation.txt: 대화 이름 → [(조건 연산, 결과 연산)] (같은 이름의 줄이 여럿일 수 있다)."""
    D = {}
    for ln in read_lines(os.path.join(out, 'conversation.txt'))[2:]:
        t = ln.split()
        if not t:
            continue
        cond, i = parse_block(t, 3)
        cons, _ = parse_block(t, i + 2)
        D.setdefault(t[0], []).append((cond, cons))
    return D


def _ctx(out, N, kinds):
    """원본 대화 읽기 도구: (대화 표, 연산 → 기호 문자열 목록, get(이름, 0 조건/1 결과) → 그 부분이 있는 줄 하나의 연산)."""
    from pf_hooks import sym
    k2 = dict(kinds); k2[20] = 'mesh'
    D = _dlg(out)

    def S(ops):
        return [sym(o, N, k2) for o in ops]

    def get(name, part):
        c = [r[part] for r in D.get(name, []) if r[part]]      # 같은 이름의 줄(예: 돌아가기) 중 그 부분이 있는 줄 하나
        if len(c) != 1:
            raise PortError(f'원본 대화 {name}: 해당 연산이 있는 줄 {len(c)}개(1개여야 함)')
        return c[0]
    return D, S, get


def extract(out, N, kinds, asm):
    """원본에서 떼어 오는 스크립트(연산 튜플). 표식이 예상과 다르면 멈춘다."""
    D, S, get = _ctx(out, N, kinds)
    town289 = lambda r: f'party_get_slot {r} current_town {CHAPTER_SLOT}'  # noqa: E731
    # 강화 비용: 첫 연산(지부 병종 읽기)을 인자로
    c = get(DLG_IMP_COST, 0); s = S(c)
    if s[0] != town289(':l0') or s[1] != f'troop_get_slot :l1 :l0 {IMP_SLOT}' or s[-2:] != ['assign reg26 :l1', 'val_add reg26 1'] or any('current_town' in x for x in s[1:]):
        raise PortError(f'원본 강화 비용 구간이 예상과 다르다: {s[:2]} ... {s[-2:]}')
    cost = asm(['store_script_param_1 :l0'], 'oso_imp_cost') + c[1:] + asm(['assign reg31 :l1'], 'oso_imp_cost')
    # 강화 효과: 첫 연산을 인자로, 소지금 차감을 기사단 자금으로(연산 하나)
    e = get(DLG_IMP_DO, 1); s = S(e)
    if s[0] != town289(':l0') or s.count('troop_remove_gold trp_player reg30') != 1 or any('current_town' in x for x in s[1:]) or s[-1] != 'troop_set_slot trp_player 156 :l4':
        raise PortError(f'원본 강화 효과 구간이 예상과 다르다: {s[:2]} ... {s[-2:]}')
    g = s.index('troop_remove_gold trp_player reg30')
    pay = asm(['val_sub oso_funds reg30', 'val_add oso_wk_out reg30'], 'oso_imp_do')
    pre = asm(['store_script_param_1 :l0', 'assign :l20 0', 'call_script oso_imp_cost :l0',
               f'troop_get_slot :l21 trp_player {PRESTIGE}', f'troop_get_slot :l22 trp_player {PRESTIGE_USED}', 'val_sub :l21 :l22',
               'try_begin', '!gt reg31 9', 'ge oso_funds reg30', 'ge :l21 reg29', 'assign :l23 reg30', 'assign :l24 reg26'], 'oso_imp_do')
    post = asm([f'call_script oso_log {LOG_KINDS["improve"]} :l0 :l24 :l23', 'store_faction_of_troop :l25 :l0', 'str_store_faction_name 1 :l25', 'assign reg1 :l24',   # 화면(fname)과 같은 기사단 이름
                f'display_message qstr_oso_od_imp_done {NOTE_NEWS}', 'assign :l20 1', 'end_try',
                'try_begin', 'eq :l20 0', f'display_message qstr_oso_od_imp_fail {NOTE_BAD}', 'end_try', 'assign reg0 :l20'], 'oso_imp_do')
    imp = pre + e[1:g] + pay + e[g + 1:] + post
    # 장비 견적: 보낸 표시를 지운 뒤부터 temp에 넣기까지(s2 문장, reg0 비용, reg1 일수)
    q = get(DLG_QUOTE, 0); s = S(q)
    a = s.index('assign pop_teleport_player_to_pos59 0') + 1
    if s[a] != 'call_script get_item_upgrade_cost_and_time pop_item' or s[-2:] != ['assign temp reg0', 'assign temp_2 reg1'] or any('g_talk_troop' in x or 'current_town' in x for x in s[a:]):
        raise PortError(f'원본 장비 견적 구간이 예상과 다르다: {s[a]} ... {s[-2:]}')
    quote = q[a:]
    b = get(DLG_BUY, 1); s = S(b)
    if s[:2] != ['assign :l0 temp', 'assign :l1 temp_2'] or s[-1] != 'troop_remove_gold trp_player :l0' or s.count('troop_remove_gold trp_player :l0') != 1:
        raise PortError(f'원본 장비 주문 결과가 예상과 다르다: {s[:2]} ... {s[-1:]}')
    buy = (asm(['assign :l9 0', 'try_begin', 'ge oso_funds temp'], 'oso_ck_buy') + b[:-1]
           + asm(['val_sub oso_funds :l0', 'val_add oso_wk_out :l0', f'call_script oso_log {LOG_KINDS["ck_order"]} g_pop_upgrade_troop :l1 :l0',
                  'str_store_troop_name_plural 1 g_pop_upgrade_troop', 'assign reg1 :l1', 'assign reg2 :l0', *paid_msg(':l0', 'oso_od_ck_ordered', NOTE_NEWS), 'assign :l9 1',
                  'end_try', 'try_begin', 'eq :l9 0', f'display_message qstr_oso_od_ck_fail {NOTE_BAD}', 'end_try', 'assign reg0 :l9'], 'oso_ck_buy'))
    r = get(DLG_REMOVE, 1); s = S(r)
    if s[0] != 'troop_set_inventory_slot g_pop_upgrade_troop pop_item_slot -1' or any('gold' in x for x in s):
        raise PortError(f'원본 장비 빼기 결과가 예상과 다르다: {s[:1]}')
    remove = r + asm([f'display_message qstr_oso_od_ck_removed {NOTE_NEWS}'], 'oso_ck_remove')
    return dict(oso_imp_cost=cost, oso_imp_do=imp, oso_ck_quote=quote, oso_ck_buy=buy, oso_ck_remove=remove)


def categories(out, N, kinds):
    """장비 갈래: 말 + 방어구·무기 선택지(결과가 갈래·최고가·최저가 세 값만인 줄) → [(대화 이름, 갈래, 최고가, 최저가)]."""
    D, S, get = _ctx(out, N, kinds)
    cats = []

    def tmm(ops, who):
        x = S(ops); v = {}
        for y in x:
            p = y.split()
            if p[0] == 'assign' and p[1] in ('g_pop_upgrade_type', 'g_pop_upgrade_max_price', 'g_pop_upgrade_min_price'):
                v[p[1]] = int(p[2])
        if len(v) != 3:
            raise PortError(f'{who} 장비 갈래 값이 셋이 아니다: {x}')
        return v['g_pop_upgrade_type'], v['g_pop_upgrade_max_price'], v['g_pop_upgrade_min_price']
    cats.append((DLG_HORSE, *tmm(get(DLG_HORSE, 1), DLG_HORSE)))
    for name in D:
        if name.startswith(CAT_FROM):
            cats.append((name, *tmm(get(name, 1), name)))
    if len(cats) < 10:
        raise PortError(f'장비 갈래가 {len(cats)}개뿐이다')
    # 원본 가격대 사이의 값 1짜리 틈을 닫는다(OSO2-C05: 값 624 투구 넷이 어느 갈래에도 들지 않았다). 아래 갈래의 최고가만 위 갈래의 최저가로 올린다.
    # 목록의 차례(갈래 번호)는 그대로 둔다
    for t in {c[1] for c in cats}:
        row = sorted((k for k in range(len(cats)) if cats[k][1] == t), key=lambda k: cats[k][3])
        for a, b in zip(row, row[1:]):
            if cats[a][2] < cats[b][3]:
                cats[a] = (*cats[a][:2], cats[b][3], cats[a][3])
    return split_cats(cats, shop_items(out))


# 장비 개선 상점 범위(2026-12-05 사용자 결정 '고유 아이템까지'·'갈래 자동 나눔'): 연습·튜토리얼·투기장 아이템과 값 0만 빼고 모두.
# 상점 병종(trp_wardrobe)은 인벤토리 관리 15라 빈칸이 최대(96)다. 한 갈래 후보가 SHOP_CAP를 넘으면 가격대로 나눈다
SHOP_CAP = 90
TRAIN = ('itm_tutorial', 'itm_practice', 'itm_arena')


def shop_items(out):
    """item_kinds1.txt → [(번호, 이름, 종류, 값)]."""
    r = []
    for x in [x.split() for x in read_lines(os.path.join(out, 'item_kinds1.txt'))]:
        if x[:1] and x[0].startswith('itm_'):
            k = 4 + 2 * int(x[3])
            r.append((len(r), x[0], int(x[k]) & 0xFF, int(x[k + 2])))
    return r


def shop_ok(item):
    return item[3] > 0 and not item[1].startswith(TRAIN)


def split_cats(cats, items):
    """후보가 SHOP_CAP를 넘는 갈래를 값 경계로 나눈다(같은 값은 한 조각에). → [(대화 이름, 갈래, 최고가, 최저가, 조각 번호, 조각 수)].
    상점은 최저가 <= 값 < 최고가를 고르므로 조각의 경계 값은 위 조각의 최저가이자 아래 조각의 최고가다. 값이 큰 조각부터(원본 갈래 순서와 같게)."""
    out = []
    for name, t, mx, mn in cats:
        vs = sorted(it[3] for it in items if it[2] == t and mn <= it[3] < mx and shop_ok(it))
        n = -(-len(vs) // SHOP_CAP) if vs else 1
        cut = []                      # 아래에서부터 조각 경계(위 조각의 최저가)
        lo = 0
        for k in range(1, n):
            j = max(lo + 1, round(len(vs) * k / n))
            while j < len(vs) and vs[j] == vs[j - 1]:
                j += 1
            if j >= len(vs):
                break
            cut.append(vs[j]); lo = j
        edges = [mn] + cut + [mx]
        parts = [(edges[k + 1], edges[k]) for k in range(len(edges) - 1)][::-1]
        for k, (hi, lo_v) in enumerate(parts):
            out.append((name, t, hi, lo_v, k + 1, len(parts)))
    for name, t, hi, lo_v, k, n in out:
        c = sum(1 for it in items if it[2] == t and lo_v <= it[3] < hi and shop_ok(it))
        if c > 96:
            raise PortError(f'{name} 조각 {k}/{n} 후보 {c}개가 상점 칸(96)을 넘는다')
    return out


def cat_labels(src, cats):
    """갈래 이름: 입력 모듈의 languages/ko(없으면 en)/dialogs.csv에서 대화 이름으로. 말은 고정."""
    lab = {}
    for lang in ('ko', 'en'):
        p = os.path.join(src, 'languages', lang, 'dialogs.csv')
        if os.path.exists(p):
            for ln in open(p, encoding='utf-8-sig', errors='replace'):
                k, _, v = ln.rstrip('\r\n').partition('|')
                lab.setdefault(k, v.strip().rstrip('.'))
            break
    out = []
    for name, _, _, _, k, n in cats:
        t = '말' if name == DLG_HORSE else lab.get(name, '')
        if not t or not font_ok(t) or '{' in t:
            t = f'갈래 {len(out) + 1}'
        out.append(t if n == 1 else f'{t} {k}/{n}')       # 나눈 갈래(split_cats)는 조각 번호를 붙인다
    return out


def scripts(cfg, cats):
    """스크립트 본문(문자열 연산). cfg는 숫자 자리에 설정 변수가 든 사본."""
    od = cfg['orders']
    B = {}
    # <소속 기사> → 슬롯 LIST_N 수, LIST~ 기사 병종(소속, 지부가 있는 다른 기사단, 개인 기사단)
    B['oso_ord_list'] = ['store_script_param_1 :l0', f'troop_set_slot {S3} {LIST} :l0', 'assign :l1 1',
                         'try_for_range :l2 trp_dragon_knight trp_player_knight', '!eq :l2 :l0', 'assign :l3 0',
                         f'try_for_range :l4 {CENTERS[0]} {VILLAGE_FROM}', 'eq :l3 0', f'party_slot_eq :l4 {LORD_SLOT} trp_player',
                         f'party_slot_eq :l4 {CHAPTER_SLOT} :l2', 'assign :l3 1', 'end_try',
                         'eq :l3 1', f'store_add :l5 :l1 {LIST}', f'troop_set_slot {S3} :l5 :l2', 'val_add :l1 1', 'end_try',
                         'try_begin', 'ge oso_lv_cko 1', f'store_add :l5 :l1 {LIST}', f'troop_set_slot {S3} :l5 trp_player_knight', 'val_add :l1 1', 'end_try',
                         f'troop_set_slot {S3} {LIST_N} :l1', 'assign reg0 :l1']
    # <기사> <소속 기사> → reg0 1 = 고를 수 있는 다른 기사단
    B['oso_ord_ok'] = ['store_script_param :l0 1', 'store_script_param :l1 2', 'call_script oso_ord_list :l1', 'assign :l2 reg0', 'assign :l3 0',
                       'try_for_range :l4 1 :l2', f'store_add :l5 :l4 {LIST}', f'troop_slot_eq {S3} :l5 :l0', 'assign :l3 1', 'end_try', 'assign reg0 :l3']
    # oso_validate 바로 뒤: 쓸 수 있고(reg0 0) 고른 기사단이 있으면 reg1~reg5를 그 기사단 것으로. 고를 수 없게 되었으면 소속으로 되돌린다
    B['oso_ord_pick'] = ['assign :l9 reg0',
                         'try_begin', 'eq :l9 0', 'gt oso_ord_sel 0', 'assign :l0 reg1', 'call_script oso_ord_ok oso_ord_sel :l0',
                         'try_begin', 'eq reg0 1',
                         'assign reg1 oso_ord_sel', 'store_sub reg2 oso_ord_sel trp_dragon_knight', 'val_add reg2 trp_dragon_drake', 'store_faction_of_troop reg3 oso_ord_sel',
                         'call_script oso_nb_troop oso_ord_sel', 'assign reg4 reg0', 'assign reg5 reg0',     # A150 변환 원본 = 그 기사단의 귀족
                         ELSE, 'assign oso_ord_sel 0', 'end_try', 'end_try', 'assign reg0 :l9']
    B['oso_ord_next'] = ['call_script oso_validate 0', 'try_begin', 'eq reg0 0', 'call_script oso_ord_list reg1', 'assign :l1 reg0', 'assign :l2 0',
                         'try_for_range :l3 1 :l1', f'store_add :l4 :l3 {LIST}', f'troop_slot_eq {S3} :l4 oso_ord_sel', 'assign :l2 :l3', 'end_try',
                         'val_add :l2 1', 'try_begin', 'ge :l2 :l1', 'assign :l2 0', 'end_try',
                         'assign oso_ord_sel 0', 'try_begin', 'gt :l2 0', f'store_add :l4 :l2 {LIST}', f'troop_get_slot oso_ord_sel {S3} :l4', 'end_try',
                         'assign oso_rc_qty 1', 'assign oso_pm_qty 1', 'assign oso_pm_row 0', 'end_try']
    # <기사> → reg0 그 기사단의 귀족(A150): 귀족 신병 병종이자 요새 변환 원본. 개인 기사단은 왕국 문화(원본 작전실 표), 표에 없으면 펜도르
    B['oso_nb_troop'] = ['store_script_param_1 :l1', f'assign reg0 {NOBLE_DEFAULT}',
                         'try_begin', 'eq :l1 trp_player_knight',
                         'assign :l0 0', 'try_begin', 'gt players_kingdom 0', 'faction_get_slot :l0 players_kingdom 10', 'end_try',
                         *[x for c, t in NOBLES for x in ('try_begin', f'eq :l0 {c}', f'assign reg0 {t}', 'end_try')],
                         *[x for k, t in NOBLE_OF_ORDER.items() for x in (ELSE, f'eq :l1 {k}', f'assign reg0 {t}')],
                         'end_try']
    # 주간 정산 끝(효과 정지가 정해진 뒤): 훈련장 등급만큼 귀족 신병이 늘어난다
    B['oso_nb_week'] = ['try_begin', 'eq oso_suspended 0', 'gt oso_lv_training 0',
                        f'store_mul :l0 oso_lv_training {od["noble_week_per_level"]}', f'store_mul :l1 oso_lv_training {od["noble_cap_per_level"]}',
                        'store_sub :l2 :l1 oso_nb_pool', 'val_min :l0 :l2', 'gt :l0 0', 'val_add oso_nb_pool :l0',
                        f'call_script oso_log {LOG_KINDS["noble"]} 0 :l0 oso_nb_pool', 'assign reg1 :l0', 'assign reg2 oso_nb_pool',
                        'display_message qstr_oso_nb_week 4474111', 'end_try']
    # 장비 갈래 <번호> → g_pop_upgrade_type·max·min, s1 이름
    B['oso_ck_setcat'] = ['store_script_param_1 :l0', f'val_clamp :l0 0 {len(cats)}',
                       *[x for i, (_, t, mx, mn, *_) in enumerate(cats) for x in ('try_begin', f'eq :l0 {i}', f'assign g_pop_upgrade_type {t}',
                                                                          f'assign g_pop_upgrade_max_price {mx}', f'assign g_pop_upgrade_min_price {mn}',
                                                                          f'str_store_string 1 qstr_oso_ck_c{i}', 'end_try')]]
    # 장비 고르기(기사단 화면): 교체 중이면 안내, 아니면 원본 장비 화면으로(원본 대화의 결과와 같은 준비). 돌아오면 oso_ck_back
    B['oso_ck_open'] = ['assign :l0 trp_player_knight', 'assign :l1 g_pop_upgrade_knight_days',
                        'try_begin', 'eq oso_ck_troop 1', 'assign :l0 trp_player_sergeant', 'assign :l1 g_pop_upgrade_squire_days', 'end_try',
                        'try_begin', 'gt :l1 0', f'display_message qstr_oso_od_ck_why_busy {NOTE_BAD}',
                        ELSE, 'call_script oso_validate 0', 'eq reg0 0', 'ge oso_lv_cko 1',
                        'assign g_pop_upgrade_troop :l0', 'call_script oso_ck_setcat oso_ck_cat', 'assign menu_control 0', 'assign oso_ck_eq 1',
                        'store_troop_gold :l2 trp_player', 'store_troop_gold :l3 trp_wardrobe', 'val_sub :l2 :l3', 'troop_add_gold trp_wardrobe :l2',
                        'set_player_troop trp_wardrobe', f'jump_to_menu {UPG_MENU}', 'presentation_set_duration 0', 'end_try']
    # 원본 장비 화면에서 돌아옴(menu_upgrade_screen이 플레이어를 되돌린 직후): 바뀐 칸을 찾아 기사단 화면의 확인 패널로
    B['oso_ck_back'] = ['assign oso_ck_eq 0', 'assign menu_control 0', 'assign oso_confirm 0',
                        'call_script find_item_to_upgrade g_pop_upgrade_troop', 'assign pop_item reg0', 'assign pop_item_slot reg1',
                        'try_begin', 'eq pop_item_slot -1', f'display_message qstr_oso_od_ck_nochange {NOTE_NEWS}',
                        ELSE, 'eq pop_item -1', f'assign oso_confirm {CF_REMOVE}',
                        ELSE, f'assign oso_confirm {CF_BUY}', 'end_try',
                        'assign oso_od_tab 1', f'troop_set_slot {STORE} {RET_SLOT} {RET_ORDERS}', f'jump_to_menu {MENU}']
    return B


def cat_texts(labels):
    return [(f'ck_c{i}', t) for i, t in enumerate(labels)]


WARDROBE = 'prepare_dummy_and_wardrobe_for_upgrade'
CAN_USE = ['call_script troop_can_use_item :l0 :l9 0', 'eq reg0 1']


SLOT65 = '!item_slot_eq :l9 65 0'
LOOP = 'try_for_range :l9 0 itm_strange_rune_dagger'


def train_ranges(items):
    """연습·튜토리얼·투기장 아이템 번호 → [(처음, 끝+1)] 이어진 구간."""
    r = []
    for i, n, _, _ in items:
        if n.startswith(TRAIN):
            if r and r[-1][1] == i:
                r[-1][1] = i + 1
            else:
                r.append([i, i + 1])
    return [tuple(x) for x in r]


def wardrobe_fix(sb, N, kinds, asm, items):
    """장비 개선 상점(원본 menu_upgrade_screen이 부르는 WARDROBE)의 거르기를 고친다. sb = scripts.txt 본문 줄(고친다).
    1) troop_can_use_item 거르기를 뺀다(2026-12-05 사용자 보고: 방패와 일부 장비가 나오지 않음). 원본 판정은 무기·방어구 종류 검사를 eq 여러 개로
       이어 써(AND) 늘 거짓이라 요구 힘이 1 이상인 무기·방어구가 모두 빠지고, 방패는 병종의 방패 숙련으로 걸렀다.
    2) (2026-12-05 사용자 보고: 머스킷·권총 등도 안 나옴, 결정 '고유 아이템까지') 아이템 범위 끝(itm_strange_rune_dagger, 1572)을 전체 아이템 수로,
       맞춤 병종용 표시(아이템 슬롯 65 = PoP의 해금 표시) 거르기를 연습·튜토리얼·투기장 아이템 구간 빼기로 바꾼다. 원본 구간 뒤의 총기(화승총·나팔총·권총)와
       이식 아이템이 모두 빠졌고 머스킷·권총·탄환 갈래는 비어 있었다. 슬롯 값은 원본 해금 대화가 쓰므로 건드리지 않는다.
    남는 조건: 종류, 연습 아이템 아님, 성별, 가격대(값 0은 최저가 1 이상으로 빠짐). 돌려주는 값: 넣은 구간 조건 수."""
    from pf_hooks import sym
    k2 = dict(kinds); k2[20] = 'mesh'
    h = [i for i, x in enumerate(sb) if x.split()[:1] == [WARDROBE] and len(x.split()) == 2]
    if len(h) != 1:
        raise PortError(f'{WARDROBE} 위치 {len(h)}개')
    t = sb[h[0] + 1].split(); ops, end = parse_block(t, 0)
    s = [sym(o, N, k2) for o in ops]
    at = [k for k in range(len(s)) if s[k:k + 2] == CAN_USE]
    if end != len(t) or len(at) != 1 or s.count('troop_add_item trp_wardrobe :l9 0') != 2 or s.count(SLOT65) != 1 or s.count(LOOP) != 1:
        raise PortError(f'{WARDROBE}의 거르기 구간이 예상과 다르다({len(at)}곳)')
    if len(items) != len(N['itm']):
        raise PortError(f'아이템 수가 다르다: item_kinds1 {len(items)}, 이름 {len(N["itm"])}')
    li = s.index(LOOP); ops[li] = [ops[li][0], ops[li][1][:2] + [len(items)]]
    tr = train_ranges(items)
    ex = asm([f'!is_between :l9 {a} {b}' for a, b in tr], WARDROBE)
    si = s.index(SLOT65)
    keep = [k for k in range(len(ops)) if not (at[0] <= k < at[0] + 2)]
    new = []
    for k in keep:
        new += ex if k == si else [ops[k]]
    sb[h[0] + 1] = ' ' + ' '.join(block_tokens(new)) + ' '
    return len(tr)


NAME_CSV = {'factions.csv': (ORDER_FAC,), 'troops.csv': tuple(k for ts in ORDER_TROOPS for t in ts for k in (t, t + '_pl'))}
# 세력 이름은 세이브에 저장된다. 번역 키를 뺀 뒤 기존 세이브에는 시작 때의 영어 이름(New Order!)이 보인다(2026-12-05 게임 내 확인).
# 이름을 정한 적 없는 세이브(players_order_name_set 0)에서만 불러올 때(wse_savegame_loaded 훅 끝) 한국어 기본 이름으로 맞춘다. 변수는 건드리지 않는다:
# 원본 작전실 대화(dlga_pop2_war_room_create_order_after)가 이 변수 0일 때 이름 짓기(menu_auto_name_order)로 보낸다
DEFAULT_NAME_OPS = ['try_begin', 'eq players_order_name_set 0', f'faction_set_name {ORDER_FAC} qstr_oso_od_nm_def', 'end_try']


def order_names(src, out):
    """개인 기사단 이름이 게임 안에서 바뀌어 보이게 한다. 번역 키가 있는 병종·세력은 실행 중에 이름을 바꿔도 엔진이 번역 이름을 보인다
    (games/mount-blade-warband.md 2026-11-25). 그래서 입력 모듈 languages\\<en·ko>의 그 키 줄을 빼고 같은 한국어를 txt 이름에 직접 쓴다
    (PCTF 보관 병종과 같은 방식). out에는 이미 troops.txt·factions.txt가 있어야 한다. 돌려주는 값: {키: 한국어 이름}. 번역 파일이 없는 입력이면 {}."""
    base = os.path.join(src, 'languages', 'en')
    if not os.path.isdir(base):
        return {}
    tr = {}
    for fn, keys in NAME_CSV.items():
        rows = open(os.path.join(base, fn), encoding='utf-8-sig').read().splitlines()
        got = dict(r.split('|', 1) for r in rows if r.split('|', 1)[0] in keys and '|' in r)
        if sorted(got) != sorted(keys):
            raise PortError(f'en {fn}에 개인 기사단 이름 번역이 모자란다: {sorted(set(keys) - set(got))}')
        tr.update(got)
    if tr[ORDER_FAC].strip().replace('_', ' ') != dict(TEXTS_OD)['od_nm_def']:
        raise PortError(f'기본 세력 이름이 번역과 다르다: {tr[ORDER_FAC]!r}')
    bad = [v for v in tr.values() if not font_ok(v.strip())]
    if bad:
        raise PortError(f'개인 기사단 이름에 글꼴 밖 글자: {bad}')
    word = lambda k: txt(tr[k].strip())  # noqa: E731     txt 파일은 latin-1로 읽고 쓴다(UTF-8 바이트 보존)
    p = os.path.join(out, 'troops.txt'); L = read_lines(p); hit = 0
    for i, x in enumerate(L):
        h = x.split(' ')
        if h[0] in NAME_CSV['troops.csv'][0::2]:
            h[1], h[2] = word(h[0]), word(h[0] + '_pl'); L[i] = ' '.join(h); hit += 1
    if hit != len(NAME_CSV['troops.csv']) // 2:
        raise PortError(f'troops.txt에서 개인 기사단 병종을 {hit}개 찾았다')
    write_lines(p, L)
    p = os.path.join(out, 'factions.txt'); L = read_lines(p); hit = 0
    for i, x in enumerate(L):
        h = x.split(' ')
        if ORDER_FAC in h:
            k = h.index(ORDER_FAC); h[k + 1] = word(ORDER_FAC); L[i] = ' '.join(h); hit += 1
    if hit != 1:
        raise PortError(f'factions.txt에서 {ORDER_FAC}를 {hit}곳 찾았다')
    write_lines(p, L)
    for lang in ('en', 'ko'):           # 16단계는 13단계 en→ko 복사 뒤라 둘 다
        for fn, keys in NAME_CSV.items():
            f = os.path.join(src, 'languages', lang, fn)
            if not os.path.exists(f):
                continue
            raw = open(f, 'rb').read()
            nl = '\r\n' if b'\r\n' in raw else '\n'
            bom = '﻿' if raw.startswith(b'\xef\xbb\xbf') else ''
            rows = [r for r in raw.decode('utf-8-sig').splitlines() if r.split('|', 1)[0] not in keys]
            os.makedirs(os.path.join(out, 'languages', lang), exist_ok=True)
            with open(os.path.join(out, 'languages', lang, fn), 'wb') as w:
                w.write((bom + nl.join(rows) + nl).encode('utf-8'))
    return tr


def presentation(cfg, mesh, text, place, ncat):
    """기사단 화면: 탭 전투력 강화·개인 기사단. 오버레이 번호는 trp_oso_store_3 슬롯 0~79."""
    keep3 = lambda slot: [f'troop_set_slot {S3} {slot} reg20']  # noqa: E731
    _, head, tbutton, gbutton, panel, _, ptext = ui_kit(mesh, text, place, keep3)
    ok_s, cancel_s = CONFIRM_SLOTS
    me = f'start_presentation {PRSNT}'
    od = cfg['orders']
    cko_ix = FACILITIES.index('cko') + 1

    def on3(slot, acts):
        return [f'troop_get_slot :l2 {S3} {slot}', 'try_begin', 'eq :l0 :l2', *acts, 'end_try']
    sel = lambda cond: ['try_begin', *cond, 'overlay_set_color reg20 %d' % RED, 'end_try']  # noqa: E731
    renown = [f'troop_get_slot :l1 trp_player {PRESTIGE}', f'troop_get_slot :l2 trp_player {PRESTIGE_USED}', 'val_sub :l1 :l2', 'val_max :l1 0']
    fname = lambda k, s: ['store_faction_of_troop :l9 %s' % k, f'str_store_faction_name {s} :l9']  # noqa: E731
    # 이름 바꾸기 패널: 줄마다 오른쪽 정렬 라벨 + 입력칸(고치는 중인 이름을 채운다)
    name_rows = [x for i, (q, b) in enumerate(zip(('od_nm_fac', 'od_nm_knight', 'od_nm_sergeant'), NAME_BUF)) for x in (
        *text(q, 410, 456 - 44 * i, TF_RIGHT),
        'create_simple_text_box_overlay reg20', 'position_set_x 1 300', 'position_set_y 1 1000', 'overlay_set_size reg20 1', *place(430, 456 - 44 * i + 1), *keep3(NAME_UI + i),
        f'str_store_troop_name_plural 1 {b}', 'overlay_set_text reg20 1')]
    name_open = [f'str_store_faction_name 1 {ORDER_FAC}', f'troop_set_plural_name {NAME_BUF[0]} 1',
                 *[x for (t, _), b in zip(ORDER_TROOPS, NAME_BUF[1:]) for x in (f'str_store_troop_name 1 {t}', f'troop_set_plural_name {b} 1')],
                 f'assign oso_confirm {CF_NAME}', me]
    # 확인: 앞뒤 빈칸을 뺀 이름이 셋 다 1~NAME_MAX자일 때만 원본 이름 짓기 화면과 같은 곳에 쓴다(단수·복수 같은 이름). 아니면 패널을 그대로 둔다(:l42)
    name_ok = ['assign :l40 1',
               *[x for i, b in enumerate(NAME_BUF) for x in (f'str_store_troop_name_plural 4 {b}', f'str_store_trim {i + 1} 4', f'str_length :l41 {i + 1}',
                                                              'try_begin', 'eq :l41 0', 'assign :l40 0', 'end_try', 'try_begin', f'gt :l41 {NAME_MAX}', 'assign :l40 0', 'end_try')],
               'try_begin', 'eq :l40 1', f'faction_set_name {ORDER_FAC} 1',
               *[x for s, ts in zip((2, 3), ORDER_TROOPS) for t in ts for x in (f'troop_set_name {t} {s}', f'troop_set_plural_name {t} {s}')],
               'assign players_order_name_set 1', f'display_message qstr_oso_od_nm_done {NOTE_NEWS}',
               ELSE, f'assign :l42 {CF_NAME}', f'display_message qstr_oso_od_nm_bad {NOTE_BAD}', 'end_try']
    ld = [*head('od_title'), *[f'troop_set_slot {S3} {k} -1' for k in range(80)] + [f'troop_set_slot {S3} {ok_s} -1', f'troop_set_slot {S3} {cancel_s} -1'],
          'call_script oso_validate 0', 'assign :l30 reg1', 'call_script oso_ord_list :l30', 'assign :l31 reg0', 'val_clamp oso_od_row 0 :l31',
          'val_clamp oso_od_tab 0 2', f'val_clamp oso_ck_cat 0 {ncat}', 'val_clamp oso_ck_troop 0 2',
          *renown, 'assign reg1 :l1', *text('od_renown', 560, 640),
          'try_begin', 'eq oso_confirm 0',
          *rule(mesh, place, 50, 626, 900),
          *gbutton('od_tab_imp', 395, 576, 0, 190, 40), *sel(['eq oso_od_tab 0']), *gbutton('od_tab_cko', 605, 576, 1, 190, 40), *sel(['eq oso_od_tab 1']),
          'try_begin', 'eq oso_od_tab 0',
          *card(mesh, place, 40, 102, 920, 464),
          *list_well(mesh, place, 'l', 488, LINE_MAX, 38),
          *rule(mesh, place, 64, 206, 872),
          *text('od_imp_note', 70, 532), *color(MUTED), *size(900),
          'assign :l34 oso_od_row', f'val_div :l34 {LINE_MAX}', f'store_add :l35 :l31 {LINE_MAX - 1}', f'val_div :l35 {LINE_MAX}', 'val_max :l35 1', f'store_mul :l36 :l34 {LINE_MAX}',
          'try_begin', 'gt :l35 1', 'store_add reg1 :l34 1', 'assign reg2 :l35', *text('gs_page', 660, 532), *color(MUTED),
          'try_begin', 'gt :l34 0', *tbutton('od_prev', 756, 532, 8, 84), 'end_try',
          'store_add :l39 :l34 1', 'try_begin', '!ge :l39 :l35', *tbutton('od_nextc', 852, 532, 9, 84), 'end_try', 'end_try']
    for i in range(LINE_MAX):
        y = 488 - 38 * i
        ld += [f'store_add :l37 :l36 {i}', 'try_begin', 'gt :l31 :l37',
               f'store_add :l38 :l37 {LIST}', f'troop_get_slot :l32 {S3} :l38', *fname(':l32', 1), 'call_script oso_imp_cost :l32',
               'assign reg1 reg31', 'assign reg2 reg30', 'assign reg3 reg29',
               *row_button(mesh, place, 'l', y, ['eq oso_od_row :l37']), *keep3(10 + i),
               *text('od_imp_name', 76, y), *size(940), 'try_begin', 'eq oso_od_row :l37', f'overlay_set_color reg20 {ROW_SEL}', 'end_try',
               'try_begin', 'gt reg31 9', *text('od_imp_row_max', 450, y),
               ELSE, *text('od_imp_row', 450, y), 'end_try',
               *size(940), 'try_begin', 'eq oso_od_row :l37', f'overlay_set_color reg20 {ROW_SEL}', 'end_try', 'end_try']
    ld += ['store_add :l33 oso_od_row %d' % LIST, f'troop_get_slot :l32 {S3} :l33', *fname(':l32', 1), 'call_script oso_imp_cost :l32', *renown,
           'assign reg1 reg31', 'assign reg2 reg30', 'assign reg3 reg29',
           *text('od_imp_sel', 390, 174),      # DSN-05: 알림 구역 밖(아래 두 줄과 같은 열)
           *text('od_imp_help', 380, 110),      # 왼쪽 아래 알림 구역(x 20~360) 밖
           *color(MUTED), *size(880),
           'try_begin', 'gt reg31 9', *text('od_imp_why_max', 390, 142), *color(RED), *gbutton('to_hq', 500, 24, 4, 190, 42),
           ELSE, '!ge oso_funds reg30', *text('od_imp_why_funds', 390, 142), *color(RED), *gbutton('to_hq', 500, 24, 4, 190, 42),
           ELSE, '!ge :l1 reg29', *text('od_imp_why_renown', 390, 142), *color(RED), *gbutton('to_hq', 500, 24, 4, 190, 42),
           ELSE, *text('od_imp_ready', 390, 142), *color(GREEN),
           *icon(mesh, place, 'improve', 222, 27, 36), *gbutton('od_imp_go', 350, 24, 2, 190, 42), *gbutton('to_hq', 650, 24, 4, 190, 42), 'end_try',
           ELSE,
           # 개인 기사단
           'try_begin', '!ge oso_lv_cko 1',
           *card(mesh, place, 50, 220, 900, 340),
           *rule(mesh, place, 70, 368, 860),
           *icon(mesh, place, 'cko', 74, 480, 64),
           *icon(mesh, place, 'workshop', 222, 27, 36),
           'try_begin', f'eq oso_build_fac {cko_ix}',
           'store_current_hours :l3', 'store_sub reg1 oso_build_done :l3', 'val_max reg1 0',
           *text('od_ck_building', 146, 512), *color(GREEN),
           ELSE,
           *text('od_ck_none', 146, 516),
           f'assign reg1 {cfg["facilities"]["cko"]["cost"]["1"]}', f'assign reg2 {cfg["facilities"]["cko"]["days"]["1"]}',
           *text('od_ck_none_cost', 146, 476), *size(940),
           f'assign reg1 {od["cko_honor"]}', 'assign reg3 player_honor', 'assign :l7 1', 'str_store_string 1 qstr_oso_fc_req_ok',
           'try_begin', f'!ge player_honor {od["cko_honor"]}', 'assign :l7 0', 'str_store_string 1 qstr_oso_fc_req_no', 'end_try',
           *text('od_ck_req_h', 146, 438), *size(940), 'try_begin', 'eq :l7 1', *color(GREEN), ELSE, *color(RED), 'end_try',
           'call_script qgp_count', 'assign reg4 reg0', f'assign reg2 {od["cko_gems"]}', 'assign :l8 1', 'str_store_string 1 qstr_oso_fc_req_ok',
           'try_begin', f'!ge reg4 {od["cko_gems"]}', 'assign :l8 0', 'str_store_string 1 qstr_oso_fc_req_no', 'end_try',
           *text('od_ck_req_g', 146, 402), *size(940), 'try_begin', 'eq :l8 1', *color(GREEN), ELSE, *color(RED), 'end_try',
           'end_try',
           *text('od_ck_unlock', 70, 326), *size(900), *color(MUTED),
           *gbutton('od_to_fac', 350, 24, 5, 190, 42), *gbutton('to_hq', 650, 24, 4, 190, 42),
           ELSE,
           *card(mesh, place, 50, 404, 900, 156), *rule(mesh, place, 70, 506, 860), *rule(mesh, place, 500, 435, 2, 36),
           *icon(mesh, place, 'gender', 70, 520, 30),
           *card(mesh, place, 50, 118, 900, 274), *rule(mesh, place, 70, 338, 860),
           *icon(mesh, place, 'equip', 70, 350, 30),
           *text('od_ck_gender', 102, 522),
           'troop_get_type :l7 trp_player_knight', 'str_store_string 1 qstr_oso_od_male', 'try_begin', '!eq :l7 0', 'str_store_string 1 qstr_oso_od_female', 'end_try',
           'troop_get_type :l8 trp_player_sergeant', 'str_store_string 2 qstr_oso_od_male', 'try_begin', '!eq :l8 0', 'str_store_string 2 qstr_oso_od_female', 'end_try',
           *text('od_ck_g_state', 520, 522), *color(MUTED),
           *tbutton('od_ck_km', 80, 440, 20, 190), *sel(['eq :l7 0']), *tbutton('od_ck_kf', 286, 440, 21, 190), *sel(['!eq :l7 0']),
           *tbutton('od_ck_sm', 524, 440, 22, 190), *sel(['eq :l8 0']), *tbutton('od_ck_sf', 730, 440, 23, 190), *sel(['!eq :l8 0']),
           *text('od_ck_equip', 102, 352), *text('od_ck_equip_sub', 210, 354), *size(880), *color(MUTED),
           *gbutton('od_ck_knight', 158, 288, 24, 176, 40), *sel(['eq oso_ck_troop 0']), *gbutton('od_ck_sergeant', 350, 288, 25, 176, 40), *sel(['eq oso_ck_troop 1']),
           *icon(mesh, place, 'improve', 642, 291, 32), *gbutton('cks_open', 760, 288, CKS_BTN, 190, 40),      # OSO_24 능력치 수정(고른 병종)
           'assign :l4 trp_player_knight', 'assign :l5 g_pop_upgrade_knight_days', 'assign :l6 g_pop_upgrade_knight_item',
           'try_begin', 'eq oso_ck_troop 1', 'assign :l4 trp_player_sergeant', 'assign :l5 g_pop_upgrade_squire_days', 'assign :l6 g_pop_upgrade_squire_item', 'end_try',
           'str_store_troop_name_plural 1 :l4',
           'try_begin', 'gt :l5 0', 'str_store_item_name_plural 11 :l6', 'assign reg1 :l5', *text('od_ck_busy', 70, 244), *color(GREEN),
           *text('od_ck_why_busy', 70, 204), *color(MUTED),
           *icon(mesh, place, 'rename', 222, 27, 36), *gbutton('od_nm_go', 350, 24, NAME_BTN, 190, 42), *gbutton('to_hq', 650, 24, 4, 190, 42),
           ELSE,
           *text('od_ck_idle', 70, 244), *color(GREEN),
           'call_script oso_ck_setcat oso_ck_cat', 'store_add reg1 oso_ck_cat 1', f'assign reg2 {ncat}', *text('od_ck_cat', 70, 202),
           *tbutton('od_prev5', 494, 202, PREV5_BTN, 96), *tbutton('od_prev', 604, 202, 26, 96), *tbutton('od_nextc', 714, 202, 27, 96), *tbutton('od_next5', 824, 202, NEXT5_BTN, 96),
           *icon(mesh, place, 'equip', 102, 27, 36), *gbutton('od_ck_go', 230, 24, 3, 190, 42),
           *icon(mesh, place, 'rename', 372, 27, 36), *gbutton('od_nm_go', 500, 24, NAME_BTN, 190, 42), *gbutton('to_hq', 770, 24, 4, 190, 42),
           'end_try',
           *text('od_ck_note', 380, 146), *color(MUTED), *size(900),
           'end_try', 'end_try',
           # 확인 패널
           ELSE, f'eq oso_confirm {CF_IMP}',
           *panel(['store_add :l33 oso_od_row %d' % LIST, f'troop_get_slot :l32 {S3} :l33', *fname(':l32', 1), 'call_script oso_imp_cost :l32', *renown,
                   'assign reg1 reg26', 'assign reg2 reg30', 'assign reg3 reg29',
                   'store_sub reg4 oso_funds reg30', 'store_sub reg5 :l1 reg29', *ptext('od_cf_imp')]),
           ELSE, f'eq oso_confirm {CF_BUY}',
           'call_script oso_ck_quote', 'set_fixed_point_multiplier 1000',
           'str_store_troop_name 1 g_pop_upgrade_troop', 'str_store_item_name_plural 3 pop_item',
           'assign reg1 temp', 'assign reg2 temp_2', 'assign reg3 oso_funds',
           'try_begin', 'ge oso_funds temp',
           'store_sub reg4 oso_funds temp', *panel([*ptext('od_cf_buy')]),
           ELSE,
           'store_sub reg4 temp oso_funds', *panel([*ptext('od_cf_buy_short'), *color(RED)], ok=False),
           'end_try',
           ELSE, f'eq oso_confirm {CF_REMOVE}',
           *panel(['str_store_troop_name 1 g_pop_upgrade_troop', 'troop_get_inventory_slot :l3 g_pop_upgrade_troop pop_item_slot',
                   'str_store_item_name_plural 3 :l3', *ptext('od_cf_remove', 500, 444), *ptext('od_cf_remove_warn', 500, 398), *color(RED)]),
           ELSE, f'eq oso_confirm {CF_NAME}',
           *panel([*ptext('od_nm_title', 500, 506), *name_rows, *ptext('od_nm_note', 500, 324), *color(MUTED)]),
           'end_try']
    rn = ['try_begin', 'key_clicked 1', 'try_begin', 'gt oso_confirm 0', 'assign oso_confirm 0', me, ELSE, f'start_presentation {HQ}', 'end_try', 'end_try']
    gender = lambda t, g: ['troop_get_type :l3 %s' % t, 'try_begin', '!eq :l3 0' if g == 0 else 'eq :l3 0',  # noqa: E731
                           'call_script select_cko_gender %s %d' % (t, g), f'display_message qstr_oso_od_ck_g_done {NOTE_NEWS}', me, 'end_try']
    ev = ['store_trigger_param_1 :l0',
          'try_begin', 'eq oso_confirm 0',
          *on3(0, ['assign oso_od_tab 0', me]), *on3(1, ['assign oso_od_tab 1', me]),
          *on3(8, ['assign :l34 oso_od_row', f'val_div :l34 {LINE_MAX}', 'val_sub :l34 1', 'val_max :l34 0', f'val_mul :l34 {LINE_MAX}', 'assign oso_od_row :l34', me]),
          *on3(9, ['assign :l34 oso_od_row', f'val_div :l34 {LINE_MAX}', 'val_add :l34 1', f'val_mul :l34 {LINE_MAX}', 'assign oso_od_row :l34', me]),
          *[x for i in range(LINE_MAX) for x in on3(10 + i, ['assign :l34 oso_od_row', f'val_div :l34 {LINE_MAX}', f'val_mul :l34 {LINE_MAX}', f'store_add oso_od_row :l34 {i}', me])],
          *on3(2, [f'assign oso_confirm {CF_IMP}', me]),
          *on3(20, gender('trp_player_knight', 0)), *on3(21, gender('trp_player_knight', 2)),
          *on3(22, gender('trp_player_sergeant', 0)), *on3(23, gender('trp_player_sergeant', 2)),
          *on3(24, ['assign oso_ck_troop 0', me]), *on3(25, ['assign oso_ck_troop 1', me]),
          *on3(26, ['val_sub oso_ck_cat 1', 'try_begin', '!ge oso_ck_cat 0', f'assign oso_ck_cat {ncat - 1}', 'end_try', me]),
          *on3(27, ['val_add oso_ck_cat 1', 'try_begin', f'ge oso_ck_cat {ncat}', 'assign oso_ck_cat 0', 'end_try', me]),
          *on3(PREV5_BTN, ['val_sub oso_ck_cat 5', 'try_begin', '!ge oso_ck_cat 0', f'val_add oso_ck_cat {ncat}', 'end_try', me]),
          *on3(NEXT5_BTN, ['val_add oso_ck_cat 5', 'try_begin', f'ge oso_ck_cat {ncat}', f'val_sub oso_ck_cat {ncat}', 'end_try', me]),
          *on3(3, ['call_script oso_ck_open']),
          *on3(CKS_BTN, ['call_script oso_cks_open 0']),
          *on3(5, [f'assign oso_fc_sel {cko_ix}', 'assign oso_confirm 0', f'start_presentation {FACILITY}']),
          *on3(4, [f'start_presentation {HQ}']),
          *on3(NAME_BTN, name_open),
          ELSE,
          *[x for i, b in enumerate(NAME_BUF) for x in on3(NAME_UI + i, [f'troop_set_plural_name {b} 0'])],     # 입력칸: 글자만 담고 화면은 다시 열지 않는다
          *on3(ok_s, ['assign :l42 0', 'try_begin', f'eq oso_confirm {CF_IMP}', 'store_add :l33 oso_od_row %d' % LIST, f'troop_get_slot :l32 {S3} :l33', 'call_script oso_imp_do :l32',
                      ELSE, f'eq oso_confirm {CF_BUY}', 'call_script oso_ck_quote', 'set_fixed_point_multiplier 1000', 'call_script oso_ck_buy',
                      ELSE, f'eq oso_confirm {CF_REMOVE}', 'call_script oso_ck_remove',
                      ELSE, f'eq oso_confirm {CF_NAME}', *name_ok, 'end_try', 'assign oso_confirm :l42', me]),
          *on3(cancel_s, ['assign oso_confirm 0', me]),
          'end_try']
    return ld, rn, ev


def sel_head(mesh, text, place):
    """모집소·승급소 제목 줄: 왼쪽에 고른 기사단 이름, 고를 기사단이 둘 이상이면 오른쪽에 '기사단 바꾸기'(슬롯 S3 60).
    화면의 head 다음에 둔다(:l22 = 고른 기사)."""
    keep3 = lambda slot: [f'troop_set_slot {S3} {slot} reg20']  # noqa: E731
    _, _, tbutton, _, _, _, _ = ui_kit(mesh, text, place, keep3)
    return [f'troop_set_slot {S3} 60 -1', 'store_faction_of_troop :l9 :l22', 'str_store_faction_name 1 :l9', *text('od_sel', 96, 692), *size(900), *color(MUTED),
            'call_script oso_validate 0', 'call_script oso_ord_list reg1', 'try_begin', 'gt reg0 1',
            *icon(mesh, place, 'switch_order', 760, 687, 32), *tbutton('od_next', 790, 690, 60, 160), 'end_try']


def sel_event(me):
    return [f'troop_get_slot :l2 {S3} 60', 'try_begin', 'eq :l0 :l2', 'call_script oso_ord_next', me, 'end_try']


def cko_lines(src_cult, info, parents, T):
    """개인 기사단 원본 계열: 문화별 변환 원본 쌍 → 단계. oso_lines의 trp_player_knight 분기(왕국 문화로 고른다)."""
    from oso_scripts import line_edges
    return {c: line_edges(info, parents, T.index(k), T.index(s), T, f'개인 기사단({c})') for c, (k, s) in src_cult.items()}


def cko_sources(out, N, kinds):
    """get_knighthood_order_info의 trp_player_knight 분기: 문화 → (기사 원본, 하사관 원본). 마지막(else)은 키 None."""
    from pf_hooks import sym
    k2 = dict(kinds); k2[20] = 'mesh'
    sb = read_lines(os.path.join(out, 'scripts.txt'))
    h = [i for i, x in enumerate(sb) if x.split()[:1] == ['get_knighthood_order_info'] and len(x.split()) == 2]
    ops, _ = parse_block(sb[h[0] + 1].split(), 0); S = [sym(o, N, k2) for o in ops]
    i = S.index('eq :l0 trp_player_knight')
    if S[i + 1] != 'faction_get_slot :l1 players_kingdom 10':
        raise PortError('get_knighthood_order_info의 개인 기사단 분기가 예상과 다르다')
    res, cur, j = {}, None, i + 2
    while True:
        x = S[j]
        if x.startswith('eq :l1 fac_culture_'):
            cur = x.split()[2]
        elif x == 'else_try_begin':
            cur = None
        elif x.startswith('assign reg21 '):
            res[cur] = [x.split()[2], None]
        elif x.startswith('assign reg22 '):
            res[cur][1] = x.split()[2]
            if cur is None:
                break
        j += 1
    if len(res) != 6:
        raise PortError(f'개인 기사단 변환 원본이 문화 {len(res)}개')
    return {c: tuple(v) for c, v in res.items()}
