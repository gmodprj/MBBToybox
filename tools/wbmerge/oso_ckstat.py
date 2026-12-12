"""OSO 개인 기사단 능력치 강화(docs/oso/OSO_24_CK_STATS.md, 2026-12-06 사용자 결정).

원본 전투력 강화(10단계, 기사 병종 슬롯 162)는 모든 기사단에 같은 양을 더하므로 시작 능력치가 낮은 개인 기사단은 끝까지 올려도 중하위권이다.
B 단계별 추가 수치: 수치 설정의 '개인 기사단 강화' 4쪽. 기사·하사관의 속성(n/10)·무기 숙련도(n)·기술(n/10)을 강화 단계마다 더한다.
  소급 반영: 목표 = 단계 x 설정. 목표가 지난번 목표(병종 슬롯 LAST~)와 다를 때만 그 차이를 더하거나 뺀다. 실제로 바뀐 양은 APPLIED~에 적는다(기술 15 상한 등).
  상·하한에서 잘린 차이는 다시 넣지 않고, 뺄 때는 더했던 양까지만 뺀다. _save 병종에는 같은 양만 더한다(통째로 복사하면 불러온 직후의 txt 기본 이름이 바꾼 이름을 덮는다).
  반영 시점: 게임 시작·세이브 불러오기, 설정을 바꿀 때(oso_cfg_save), 전투력 강화 뒤(oso_imp_do), 매일(원본 작전실 대화로 강화했을 때).
A 직접 수정: 기사단 관리 → 개인 기사단 → '능력치 수정' 화면. 올린 만큼 기사단 자금(비용 무료 치트면 무료), 내린 값은 돌려받지 않는다.
치트: 치트 화면 → '개인 기사단' = 같은 화면을 비용 없이 바로 적용, 장비 고르기(원본 장비 화면, 돌아오면 바로 바꿈. 어디서든. 2026-12-10까지는 요새에서만).
바꾼 능력치·장비는 늘 _save 병종에도 쓴다(원본 detect_load_restore_custom_troops가 불러올 때 _save를 병종으로 되돌려 쓴다)."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from oso_const import *  # noqa: E402,F401,F403
from oso_ui import *  # noqa: E402,F401,F403

PRSNT = 'prsnt_oso_ckstat'
CK = STORES[3]                 # trp_oso_store_4: 화면 오버레이 0~79·확인 90·91, 상태 100~123. 거점 고르기(OSO_22)와 같은 화면용 병종(그 화면은 1~160을 열 때마다 다시 채우고 200~204만 남긴다).
                               # store_10(STORES[9])은 OMCS 군대 프리셋 편성이 0~1229를 세이브에 남기므로 쓰면 안 된다(2026-12-06 발견)
PEND = 100                     # 100~119: 화면에서 고치는 값
MODE, READY = 121, 123         # 0 기사단 화면에서(비용), 1 치트에서(무료·즉시) / 1 = 고치는 값을 병종에서 읽어 둠
APPLIED = 940                  # 기사·하사관 병종 슬롯 940~959: B로 더한 양(port_features.SLOT_RESERVED)
LAST = 960                     # 같은 병종 슬롯 960~979: 지난번 목표 + 1(0 = 아직 없음: 옛 세이브. 그때는 기록을 지난 목표로 본다)
IMP_SLOT = 162                 # 원본 강화 단계(개인 기사단은 trp_player_knight)
RET_CKSTAT = 5                 # 요새 메뉴가 다시 열 화면(oso_patch RET_SLOT 값, 치트 장비 고르기에서 돌아올 때)
RET_CKSTAT_CAMP = 6            # 같은 것을 야영 메뉴가 다시 연다(야영 쪽에서 치트 화면을 연 때)
CAMP_MENU = 'menu_camp'
CF_APPLY = 30
LOG_KIND = 52
TROOPS = (('k', '기사', 'trp_player_knight', 'trp_player_knight_save'), ('s', '하사관', 'trp_player_sergeant', 'trp_player_sergeant_save'))
ATTRS = [('str', '근력'), ('agi', '민첩'), ('int', '지력'), ('cha', '매력')]
PROFS = ['한손 무기', '양손 무기', '장병기', '활', '쇠뇌', '투척 무기', '화기']
SKILLS = [('ironflesh', '강인함'), ('power_strike', '타격술'), ('power_throw', '투척술'), ('power_draw', '궁술'), ('weapon_master', '무기 숙련'),
          ('shield', '방패'), ('athletics', '육상'), ('riding', '승마술'), ('horse_archery', '기마 궁술')]
NA, NP, NS = len(ATTRS), len(PROFS), len(SKILLS)
NST = NA + NP + NS             # 20: 0~3 속성, 4~10 숙련, 11~19 기술
LIM = ((1, 60), (0, 1000), (0, 15))      # 속성·숙련·기술 값 범위(기술 상한 = skills.txt 최대 등급 15)
LATE_KEYS = ('ckb_', 'ckc_')   # 설정 변수 중 이 묶음은 변수 목록 끝(oso_patch late25)
SCRIPTS = ['oso_ck_bonus', 'oso_cks_get', 'oso_cks_add', 'oso_cks_cost', 'oso_cks_apply', 'oso_cks_mark', 'oso_cks_show', 'oso_cks_open', 'oso_cks_equip']
COLS = (56, 356, 656)          # 세 열의 왼쪽 끝
ROW0, PITCH = 532, 34
SLOT_LABEL, SLOT_WAS = 20, 60  # 줄 이름 20~39, 원래 값 60~79 (숫자 상자 0~19)
SLOT_COST, SLOT_K, SLOT_S, SLOT_REVERT, SLOT_APPLY, SLOT_BACK, SLOT_EQ, SLOT_PREV, SLOT_NEXT = 40, 41, 42, 43, 44, 45, 46, 47, 48
SLOT_PREV5, SLOT_NEXT5 = 49, 50      # 갈래 5칸 건너뛰기
OD_BTN = 28                    # 기사단 화면(trp_oso_store_3 슬롯)의 '능력치 수정'
CH_BTN = 52                    # 치트 화면(trp_oso_store_1 화면 슬롯)의 '개인 기사단'


def kind(i):
    return 0 if i < NA else 1 if i < NA + NP else 2


def key(t, i):
    """설정 키: ckb_<k|s>_<str..|p0..p6|기술>."""
    if i < NA:
        return f'ckb_{t}_{ATTRS[i][0]}'
    if i < NA + NP:
        return f'ckb_{t}_p{i - NA}'
    return f'ckb_{t}_{SKILLS[i - NA - NP][0]}'


def name(i):
    return ATTRS[i][1] if i < NA else PROFS[i - NA] if i < NA + NP else SKILLS[i - NA - NP][1]


def page_base():
    return len(FACILITIES) + 2      # 0 일반, 1~시설, len+1 기사단 순찰대, 그 뒤 4쪽


def params(rc, put):
    """make_params에서 부른다: B 설정 40개와 A 비용 3개."""
    cb = rc['ck_boost']; pg = page_base()
    for n, (t, tn, *_r) in enumerate(TROOPS):
        d = cb['knight' if t == 'k' else 'sergeant']
        for i, (a, nm) in enumerate(ATTRS):
            put(d['attr'], a, key(t, i), 0, 30, f'{tn} {nm}: 단계당 +n/10', pg + 2 * n)
        for j, nm in enumerate(PROFS):
            put(d['prof'], j, key(t, NA + j), 0, 60, f'{tn} {nm} 숙련: 단계당 +n', pg + 2 * n)
        for j, (s, nm) in enumerate(SKILLS):
            put(d['skill'], s, key(t, NA + NP + j), 0, 15, f'{tn} {nm}: 단계당 +n/10', pg + 2 * n + 1)
    c = cb['cost']; pc = FACILITIES.index('cko') + 1      # 개인 기사단 지부 쪽에 함께
    put(c, 'attr', 'ckc_attr', 0, 100000, '능력치 수정: 속성 1 올리는 비용', pc)
    put(c, 'prof', 'ckc_prof', 0, 10000, '능력치 수정: 숙련 1 올리는 비용', pc)
    put(c, 'skill', 'ckc_skill', 0, 100000, '능력치 수정: 기술 1 올리는 비용 x 새 등급', pc)


TEXTS_CK = [
    ('cks_title', '개인 기사단 능력치 수정'), ('cks_open', '능력치 수정'), ('cks_cheat', '개인 기사단'),
    ('cks_h0', '속성'), ('cks_h1', '무기 숙련도'), ('cks_h2', '기술'),
    *[(f'cks_n{i}', name(i)) for i in range(NST)],
    ('cks_was', '({reg1})'),
    ('cks_cost', '바꾼 곳 {reg1}개, 비용 {reg2} 디나르 (기사단 자금 {reg3} 디나르)'),
    ('cks_cost_free', '바꾼 곳 {reg1}개, 비용 없음 (비용 무료 치트)'),
    ('cks_cost_cheat', '바꾼 곳 {reg1}개, 치트: 비용 없이 바로 적용'),
    ('cks_note', '올린 값만 비용이 듭니다. 내린 값은 돌려받지 못합니다.'),
    ('cks_note2', '단계별 추가 수치는 수치 설정의 개인 기사단 강화 쪽에서 정합니다.'),
    ('cks_revert', '되돌리기'), ('cks_apply', '적용'), ('cks_back', '뒤로'), ('cks_eq', '장비 고르기'),
    ('cks_eq_note', '맨 왼쪽 병사의 장비를 바꾸면 돌아올 때 바로 바뀝니다(치트).'),
    ('cks_eq_busy', '진행 중이던 {s1} 장비 교체를 바로 끝냈습니다.'),      # 2026-12-10: 옛 'cks_eq_where'(요새에서만) 자리. 빠른 문자열 번호 유지
    ('cks_eq_done', '{s1} 장비를 바꿨습니다.'),
    ('cks_eq_same', '{s1} 장비가 그대로입니다.'),
    ('cks_cf', '{s1} 능력치 {reg1}곳을 바꿉니다.'),
    ('cks_cf_short', '{s1} 능력치를 바꿀 수 없습니다.'),
    ('cks_done', '{s1} 능력치 {reg1}곳을 바꿨습니다. (기사단 자금 -{reg2} 디나르)'),
    ('cks_done_free', '{s1} 능력치 {reg1}곳을 바꿨습니다.'),
    ('cks_none', '바꾼 능력치가 없습니다.'),
    (f'rp_{LOG_KIND}', '{reg1}일: {s1} 능력치 수정 {reg2}곳, {reg3} 디나르'),
    ('cfg_pg_ck0', '개인 기사단 강화: 기사 속성, 숙련'),
    ('cfg_pg_ck1', '개인 기사단 강화: 기사 기술'),
    ('cfg_pg_ck2', '개인 기사단 강화: 하사관 속성, 숙련'),
    ('cfg_pg_ck3', '개인 기사단 강화: 하사관 기술'),
]
TEXT_OF.update(dict(TEXTS_CK))
TITLE_ICON['cks_title'] = 'improve'


def sel_troop(dst='reg0'):
    return [f'assign {dst} trp_player_knight', 'try_begin', 'eq oso_ck_troop 1', f'assign {dst} trp_player_sergeant', 'end_try']


def skill_of(i, dst, sk):
    """번호 i(지역 변수, 11~19) → 기술 번호 dst."""
    return [f'assign {dst} 0', *[x for j, (s, _) in enumerate(SKILLS) for x in ('try_begin', f'eq {i} {NA + NP + j}', f'assign {dst} {sk[s]}', 'end_try')]]


def scripts(sk):
    """sk = 기술 이름(ironflesh 등) → skills.txt 번호."""
    B = {}
    # <병종> <번호> → reg0 지금 값
    B['oso_cks_get'] = ['store_script_param :l0 1', 'store_script_param :l1 2', 'assign reg0 0',
                        'try_begin', f'!ge :l1 {NA}', 'store_attribute_level reg0 :l0 :l1',
                        ELSE, f'!ge :l1 {NA + NP}', f'store_sub :l2 :l1 {NA}', 'store_proficiency_level reg0 :l0 :l2',
                        ELSE, *skill_of(':l1', ':l2', sk), 'store_skill_level reg0 :l2 :l0', 'end_try']
    # <병종> <번호> <더할 양> → reg0 실제로 바뀐 양(범위로 자르고, 엔진 상한도 다시 읽어 확인)
    B['oso_cks_add'] = ['store_script_param :l0 1', 'store_script_param :l1 2', 'store_script_param :l2 3',
                        'call_script oso_cks_get :l0 :l1', 'assign :l3 reg0', 'store_add :l4 :l3 :l2',
                        'try_begin', f'!ge :l1 {NA}', f'val_clamp :l4 {LIM[0][0]} {LIM[0][1] + 1}',
                        ELSE, f'!ge :l1 {NA + NP}', f'val_clamp :l4 {LIM[1][0]} {LIM[1][1] + 1}',
                        ELSE, f'val_clamp :l4 {LIM[2][0]} {LIM[2][1] + 1}', 'end_try',
                        'store_sub :l5 :l4 :l3',
                        'try_begin', '!eq :l5 0',
                        'try_begin', f'!ge :l1 {NA}', 'troop_raise_attribute :l0 :l1 :l5',
                        ELSE, f'!ge :l1 {NA + NP}', f'store_sub :l6 :l1 {NA}', 'troop_raise_proficiency_linear :l0 :l6 :l5',
                        ELSE, *skill_of(':l1', ':l6', sk), 'troop_raise_skill :l0 :l6 :l5', 'end_try', 'end_try',
                        'call_script oso_cks_get :l0 :l1', 'store_sub reg0 reg0 :l3']
    # B 소급 반영: 목표(단계 x 설정, 속성·기술은 /10)가 지난번과 다를 때만 그 차이를 병종과 _save에 같은 양으로. 이름은 건드리지 않는다
    bonus = [f'troop_get_slot :l0 trp_player_knight {IMP_SLOT}', 'val_clamp :l0 0 11']
    for t, _tn, trp, save in TROOPS:
        for i in range(NST):
            bonus += [f'store_mul :l1 :l0 oso_c_{key(t, i)}', *(['val_div :l1 10'] if kind(i) != 1 else []),
                      f'troop_get_slot :l2 {trp} {APPLIED + i}', f'troop_get_slot :l5 {trp} {LAST + i}',
                      'try_begin', 'eq :l5 0', 'assign :l5 :l2', ELSE, 'val_sub :l5 1', 'end_try',
                      'try_begin', '!eq :l1 :l5', 'store_sub :l3 :l1 :l5',
                      'try_begin', '!ge :l3 0', 'store_sub :l6 0 :l2', 'val_max :l3 :l6', 'end_try',      # 더했던 양보다 많이 빼지 않는다
                      'try_begin', '!eq :l3 0', f'call_script oso_cks_add {trp} {i} :l3', 'assign :l4 reg0', 'val_add :l2 :l4', f'troop_set_slot {trp} {APPLIED + i} :l2',
                      'try_begin', '!eq :l4 0', f'call_script oso_cks_add {save} {i} :l4', 'end_try', 'end_try',
                      'store_add :l5 :l1 1', f'troop_set_slot {trp} {LAST + i} :l5', 'end_try']
    B['oso_ck_bonus'] = bonus
    # 화면의 고친 값 → reg0 비용(올린 것만, 치트·비용 무료면 0), reg1 바꾼 곳 수
    B['oso_cks_cost'] = [*sel_troop(':l0'), 'assign :l1 0', 'assign :l2 0',
                         f'try_for_range :l3 0 {NST}', 'call_script oso_cks_get :l0 :l3', 'assign :l4 reg0',
                         f'store_add :l5 :l3 {PEND}', f'troop_get_slot :l6 {CK} :l5',
                         'try_begin', '!eq :l6 :l4', 'val_add :l2 1', 'end_try',
                         'try_begin', 'gt :l6 :l4',
                         'try_begin', f'!ge :l3 {NA}', 'store_sub :l7 :l6 :l4', 'val_mul :l7 oso_c_ckc_attr',
                         ELSE, f'!ge :l3 {NA + NP}', 'store_sub :l7 :l6 :l4', 'val_mul :l7 oso_c_ckc_prof',
                         ELSE, 'store_add :l8 :l6 1', 'val_mul :l8 :l6', 'store_add :l7 :l4 1', 'val_mul :l7 :l4', 'store_sub :l7 :l8 :l7', 'val_div :l7 2', 'val_mul :l7 oso_c_ckc_skill',
                         'end_try', 'val_add :l1 :l7', 'end_try', 'end_try',
                         'try_begin', f'troop_slot_eq {CK} {MODE} 1', 'assign :l1 0', ELSE, 'eq oso_ch_free 1', 'assign :l1 0', 'end_try',
                         'assign reg0 :l1', 'assign reg1 :l2']
    # 적용 → reg0 1 = 바꿈. 자금이 모자라거나 바꾼 곳이 없으면 그대로
    B['oso_cks_apply'] = ['call_script oso_cks_cost', 'assign :l1 reg0', 'assign :l2 reg1', 'assign :l9 0',
                          'try_begin', 'gt :l2 0', 'ge oso_funds :l1', *sel_troop(':l0'),
                          'assign :l8 trp_player_knight_save', 'try_begin', 'eq oso_ck_troop 1', 'assign :l8 trp_player_sergeant_save', 'end_try',
                          f'try_for_range :l3 0 {NST}', 'call_script oso_cks_get :l0 :l3', f'store_add :l5 :l3 {PEND}', f'troop_get_slot :l6 {CK} :l5',
                          'store_sub :l7 :l6 reg0', 'try_begin', '!eq :l7 0', 'call_script oso_cks_add :l0 :l3 :l7', 'end_try', 'end_try',
                          'call_script copy_complete_troop :l0 :l8 0',
                          'try_begin', 'gt :l1 0', 'val_sub oso_funds :l1', 'val_add oso_wk_out :l1', 'end_try',
                          f'call_script oso_log {LOG_KIND} :l0 :l2 :l1',
                          'str_store_troop_name_plural 1 :l0', 'assign reg1 :l2', 'assign reg2 :l1',      # 비용 0(치트·무료)이면 자금 표기 없이
                          'try_begin', 'gt :l1 0', f'display_message qstr_oso_cks_done {NOTE_NEWS}', ELSE, f'display_message qstr_oso_cks_done_free {NOTE_NEWS}', 'end_try',
                          f'troop_set_slot {CK} {READY} 0', 'assign :l9 1', 'end_try', 'assign reg0 :l9']
    # 줄 표시 <번호>: 올리면 초록, 내리면 빨강, 그대로면 기본색. 원래 값 글자는 바뀐 줄만
    B['oso_cks_mark'] = ['store_script_param_1 :l0', *sel_troop(':l1'), 'call_script oso_cks_get :l1 :l0', 'assign :l3 reg0',
                         f'store_add :l4 :l0 {PEND}', f'troop_get_slot :l5 {CK} :l4',
                         f'store_add :l4 :l0 {SLOT_LABEL}', f'troop_get_slot :l7 {CK} :l4', f'store_add :l4 :l0 {SLOT_WAS}', f'troop_get_slot :l8 {CK} :l4',
                         'try_begin', 'ge :l7 0', 'ge :l8 0',
                         'try_begin', 'gt :l5 :l3', f'overlay_set_color :l7 {GREEN}', 'overlay_set_display :l8 1',
                         ELSE, 'gt :l3 :l5', f'overlay_set_color :l7 {RED}', 'overlay_set_display :l8 1',
                         ELSE, 'overlay_set_color :l7 0', 'overlay_set_display :l8 0', 'end_try', 'end_try']
    # 비용 줄 고치기
    B['oso_cks_show'] = ['call_script oso_cks_cost', 'assign :l1 reg0', 'assign :l2 reg1', f'troop_get_slot :l3 {CK} {SLOT_COST}',
                         'try_begin', 'ge :l3 0', 'assign reg1 :l2', 'assign reg2 :l1', 'assign reg3 oso_funds',
                         'try_begin', f'troop_slot_eq {CK} {MODE} 1', 'overlay_set_text :l3 qstr_oso_cks_cost_cheat', f'overlay_set_color :l3 {GREEN}',
                         ELSE, 'eq oso_ch_free 1', 'overlay_set_text :l3 qstr_oso_cks_cost_free', f'overlay_set_color :l3 {GREEN}',
                         ELSE, 'overlay_set_text :l3 qstr_oso_cks_cost', 'try_begin', 'gt :l1 oso_funds', f'overlay_set_color :l3 {RED}', ELSE, 'overlay_set_color :l3 0', 'end_try',
                         'end_try', 'end_try']
    # 화면 열기 <0 기사단 화면, 1 치트>
    B['oso_cks_open'] = ['store_script_param_1 :l0', f'troop_set_slot {CK} {MODE} :l0', f'troop_set_slot {CK} {READY} 0', 'assign oso_confirm 0', f'start_presentation {PRSNT}']
    # 치트 장비 고르기: 어디서든 연다(2026-12-10 사용자 수정: 치트는 요새 밖에서도). 원본 장비 화면(oso_ck_open과 같은 준비, 표시 2). 돌아오면 oso_ck_back의 치트 분기
    #   돈 내고 걸어 둔 장비 교체가 진행 중이면 매일 트리거(원본 18번)와 같은 처리로 바로 끝낸 뒤 연다. 그대로 두면 완료일에 고른 칸을 덮는다
    finish = lambda tr, sv, who: ['call_script copy_complete_troop ' + tr + ' ' + sv + ' 0',      # noqa: E731
                                  f'troop_set_inventory_slot {sv} g_pop_upgrade_{who}_slot g_pop_upgrade_{who}_item',
                                  f'call_script copy_complete_troop {sv} {tr} 1', f'assign g_pop_upgrade_{who}_days 0']
    #   이 알림은 어두운 원본 장비 창 위에 뜨므로 색을 주지 않는다(엔진 기본색, R2-C09)
    B['oso_cks_equip'] = [*sel_troop(':l0'),
                          'try_begin', 'eq oso_ck_troop 1', 'gt g_pop_upgrade_squire_days 0', *finish('trp_player_sergeant', 'trp_player_sergeant_save', 'squire'),
                          'str_store_troop_name_plural 1 :l0', 'display_message qstr_oso_cks_eq_busy',
                          ELSE, '!eq oso_ck_troop 1', 'gt g_pop_upgrade_knight_days 0', *finish('trp_player_knight', 'trp_player_knight_save', 'knight'),
                          'str_store_troop_name_plural 1 :l0', 'display_message qstr_oso_cks_eq_busy', 'end_try',
                          'assign g_pop_upgrade_troop :l0', 'call_script oso_ck_setcat oso_ck_cat', 'assign menu_control 0', 'assign oso_ck_eq 2',
                          'store_troop_gold :l3 trp_player', 'store_troop_gold :l4 trp_wardrobe', 'val_sub :l3 :l4', 'troop_add_gold trp_wardrobe :l3',
                          'set_player_troop trp_wardrobe', 'jump_to_menu menu_upgrade_screen', 'presentation_set_duration 0']
    return B


def cheat_back():
    """oso_ck_back 앞에 붙이는 치트 분기(oso_ck_eq 2): 장비 화면의 더미 장비 칸 0~8을 병종과 _save에 바로 쓴다(여러 칸을 한 번에)."""
    return ['assign oso_ck_eq 0', 'assign menu_control 0', 'assign oso_confirm 0',
            'assign :l0 trp_player_knight_save', 'try_begin', 'eq g_pop_upgrade_troop trp_player_sergeant', 'assign :l0 trp_player_sergeant_save', 'end_try',
            'assign :l4 0', 'try_for_range :l1 0 9', 'troop_get_inventory_slot :l2 g_pop_upgrade_troop_dummy :l1', 'troop_get_inventory_slot_modifier :l3 g_pop_upgrade_troop_dummy :l1',
            # 바뀐 칸 수(:l4): 아이템이 다르거나, 같은 아이템이면 수식어가 다를 때
            'troop_get_inventory_slot :l5 g_pop_upgrade_troop :l1', 'try_begin', '!eq :l5 :l2', 'val_add :l4 1',
            ELSE, 'ge :l2 0', 'troop_get_inventory_slot_modifier :l6 g_pop_upgrade_troop :l1', '!eq :l6 :l3', 'val_add :l4 1', 'end_try',
            *[x for t in ('g_pop_upgrade_troop', ':l0') for x in (f'troop_set_inventory_slot {t} :l1 :l2', 'try_begin', 'ge :l2 0', f'troop_set_inventory_slot_modifier {t} :l1 :l3', 'end_try')], 'end_try',
            'str_store_troop_name_plural 1 g_pop_upgrade_troop',
            'try_begin', 'gt :l4 0', f'display_message qstr_oso_cks_eq_done {NOTE_NEWS}', ELSE, f'display_message qstr_oso_cks_eq_same {NOTE_NEWS}', 'end_try',
            # 설정 화면을 연 길로: 요새 메뉴에서 열었으면 요새 메뉴가, 야영 쪽이면 야영 메뉴가 이 화면을 다시 연다(oso_patch camp_menu_hook, OSO2-C03)
            'try_begin', f'troop_slot_eq {STORE} {SET_FROM} 1', f'troop_set_slot {STORE} {RET_SLOT} {RET_CKSTAT}', f'jump_to_menu {MENU}',
            ELSE, f'troop_set_slot {STORE} {RET_SLOT} {RET_CKSTAT_CAMP}', f'jump_to_menu {CAMP_MENU}', 'end_try']


def hooks(B):
    """다른 스크립트에 덧붙임(CH.oso_hooks 뒤): 설정 저장 끝·매일 처음에 B 반영, 장비 화면 복귀에 치트 분기."""
    B['oso_cfg_save'] = B['oso_cfg_save'] + ['call_script oso_ck_bonus']
    B['oso_daily'] = ['call_script oso_ck_bonus'] + B['oso_daily']
    B['oso_ck_back'] = ['try_begin', 'eq oso_ck_eq 2', *cheat_back(), ELSE, *B['oso_ck_back'], 'end_try']


def presentation(mesh, text, place, ncat):
    """능력치 수정 화면(load, run, event). 오버레이 번호는 CK 슬롯 0~79."""
    keepk = lambda slot: [f'troop_set_slot {CK} {slot} reg20']  # noqa: E731
    _, _, tbutton, gbutton, panel, _, ptext = ui_kit(mesh, text, place, keepk)
    ok_s, cancel_s = CONFIRM_SLOTS
    me = f'start_presentation {PRSNT}'
    sel = lambda cond: ['try_begin', *cond, f'overlay_set_color reg20 {RED}', 'end_try']  # noqa: E731
    cheat = [f'troop_slot_eq {CK} {MODE} 1']
    ld = ['presentation_set_duration 999999', 'set_fixed_point_multiplier 1000',
          *[f'troop_set_slot {CK} {k} -1' for k in range(80)], f'troop_set_slot {CK} {ok_s} -1', f'troop_set_slot {CK} {cancel_s} -1',
          'val_clamp oso_ck_troop 0 2', f'val_clamp oso_ck_cat 0 {ncat}', *sel_troop(':l30'),
          'try_begin', f'troop_slot_eq {CK} {READY} 0', f'try_for_range :l3 0 {NST}', 'call_script oso_cks_get :l30 :l3', f'store_add :l4 :l3 {PEND}',
          f'troop_set_slot {CK} :l4 reg0', 'end_try', f'troop_set_slot {CK} {READY} 1', 'end_try',
          *frame(mesh, place, TITLE_ICON['cks_title'], foot=True), *text('cks_title', 500, 690, TF_CENTER | TF_OUTLINE),
          'assign reg1 oso_funds', *text('hq_funds', 60, 640),
          'try_begin', 'eq oso_confirm 0',
          *gbutton('od_ck_knight', 650, 626, SLOT_K, 150, 40), *sel(['eq oso_ck_troop 0']),
          *gbutton('od_ck_sergeant', 820, 626, SLOT_S, 150, 40), *sel(['eq oso_ck_troop 1']),
          *card(mesh, place, 50, 236, 900, 378), *rule(mesh, place, 64, 566, 872),
          *rule(mesh, place, COLS[1] - 8, 250, 2, 340), *rule(mesh, place, COLS[2] - 8, 250, 2, 340),
          *[x for c in range(3) for x in text(f'cks_h{c}', COLS[c] + 12, 578)]]
    rows = {0: 0, 1: 0, 2: 0}
    for i in range(NST):
        c = kind(i); r = rows[c]; rows[c] += 1
        x0, y = COLS[c], ROW0 - PITCH * r
        lo, hi = LIM[c]
        if r % 2 == 0:
            ld += plate(mesh, place, x0 - 2, y - 4, 288, 30)
        ld += [*text(f'cks_n{i}', x0 + 12, y), *keepk(SLOT_LABEL + i), *size(900),
               f'troop_get_slot :l5 {CK} {PEND + i}', f'create_number_box_overlay reg20 {lo} {hi + 1}', *place(x0 + 118, y), *keepk(i), 'overlay_set_val reg20 :l5',
               f'call_script oso_cks_get :l30 {i}', 'assign reg1 reg0', *text('cks_was', x0 + 236, y), *keepk(SLOT_WAS + i), *size(850), *color(MUTED)]
    ld += ['assign reg1 0', 'assign reg2 0', 'assign reg3 0', *text('cks_cost', 60, 200), *keepk(SLOT_COST), *size(900),
           'try_begin', *cheat,
           'call_script oso_ck_setcat oso_ck_cat', 'store_add reg1 oso_ck_cat 1', f'assign reg2 {ncat}', *text('od_ck_cat', NOTE_X + 10, 168), *size(900),
           *tbutton('od_prev5', 494, 134, SLOT_PREV5, 96), *tbutton('od_prev', 604, 134, SLOT_PREV, 96), *tbutton('od_nextc', 714, 134, SLOT_NEXT, 96), *tbutton('od_next5', 824, 134, SLOT_NEXT5, 96),
           *text('cks_eq_note', NOTE_X + 10, 104), *size(860), *color(MUTED), *text('cks_eq_note2', NOTE_X + 10, 80), *size(860), *color(MUTED),
           *gbutton('cks_eq', 200, 24, SLOT_EQ, 170, 42),
           *gbutton('cks_revert', 400, 24, SLOT_REVERT, 170, 42), *gbutton('cks_apply', 600, 24, SLOT_APPLY, 170, 42), *gbutton('cks_back', 800, 24, SLOT_BACK, 170, 42),
           ELSE,
           'try_begin', '!eq oso_ch_free 1', *text('cks_note', NOTE_X + 10, 160), *size(860), *color(MUTED), 'end_try',      # 비용 무료 치트면 비용 안내 없음
           *text('cks_note2', NOTE_X + 10, 128), *size(860), *color(MUTED),
           *icon(mesh, place, 'reset', 138, 27, 36), *gbutton('cks_revert', 260, 24, SLOT_REVERT, 190, 42),
           *icon(mesh, place, 'improve', 378, 27, 36), *gbutton('cks_apply', 500, 24, SLOT_APPLY, 190, 42),
           *gbutton('cks_back', 740, 24, SLOT_BACK, 190, 42), 'end_try',
           f'try_for_range :l3 0 {NST}', 'call_script oso_cks_mark :l3', 'end_try', 'call_script oso_cks_show',
           # 확인 패널(비용이 들 때만)
           ELSE, f'eq oso_confirm {CF_APPLY}', 'call_script oso_cks_cost', 'assign :l1 reg0', 'str_store_troop_name_plural 1 :l30',
           'assign reg2 :l1', 'assign reg3 oso_funds',
           'try_begin', 'ge oso_funds :l1', 'store_sub reg4 oso_funds :l1', *panel([*ptext('cks_cf'), *ptext('cks_cf2', 500, 390)]),
           ELSE, 'store_sub reg4 :l1 oso_funds', *panel([*ptext('cks_cf_short'), *color(RED), *ptext('cks_cf_short2', 500, 390), *color(RED)], ok=False), 'end_try',
           'end_try']
    back = [f'troop_get_slot :l3 {CK} {MODE}', 'try_begin', 'eq :l3 1', f'start_presentation {CHEAT}', ELSE, 'assign oso_od_tab 1', 'assign oso_confirm 0', f'start_presentation {ORDERS}', 'end_try']
    rn = ['try_begin', 'key_clicked 1', 'try_begin', 'gt oso_confirm 0', 'assign oso_confirm 0', me, ELSE, *back, 'end_try', 'end_try']

    def on(slot, acts):
        return [f'troop_get_slot :l2 {CK} {slot}', 'try_begin', 'eq :l0 :l2', *acts, 'end_try']
    apply = ['call_script oso_cks_cost',
             'try_begin', 'eq reg1 0', f'display_message qstr_oso_cks_none {NOTE_NEWS}',
             ELSE, 'eq reg0 0', 'call_script oso_cks_apply', me,          # 비용 없음(치트·비용 무료·내리기만): 바로
             ELSE, f'assign oso_confirm {CF_APPLY}', me, 'end_try']
    # 고친 값이 있으면 병종을 바꾸지 않는다(고치는 값 칸은 두 병종이 함께 쓴다). 색은 양피지 위 거절 알림(NOTE_BAD)
    block = ['call_script oso_cks_cost', 'try_begin', 'gt reg1 0', f'display_message qstr_oso_cks_sw_block {NOTE_BAD}', ELSE]
    ev = ['store_trigger_param_1 :l0', 'store_trigger_param_2 :l1', 'try_begin', 'eq oso_confirm 0',
          *[x for i in range(NST) for x in on(i, [f'troop_set_slot {CK} {PEND + i} :l1', f'call_script oso_cks_mark {i}', 'call_script oso_cks_show'])],      # 숫자 상자: 화면을 다시 열지 않는다
          *[x for k, s in enumerate((SLOT_K, SLOT_S)) for x in on(s, [*block, f'assign oso_ck_troop {k}', f'troop_set_slot {CK} {READY} 0', me, 'end_try'])],
          *on(SLOT_REVERT, [f'troop_set_slot {CK} {READY} 0', me]),
          *on(SLOT_APPLY, apply),
          *on(SLOT_BACK, back),
          *on(SLOT_EQ, ['call_script oso_cks_equip']),
          *on(SLOT_PREV, ['val_sub oso_ck_cat 1', 'try_begin', '!ge oso_ck_cat 0', f'assign oso_ck_cat {ncat - 1}', 'end_try', me]),
          *on(SLOT_NEXT, ['val_add oso_ck_cat 1', 'try_begin', f'ge oso_ck_cat {ncat}', 'assign oso_ck_cat 0', 'end_try', me]),
          *on(SLOT_PREV5, ['val_sub oso_ck_cat 5', 'try_begin', '!ge oso_ck_cat 0', f'val_add oso_ck_cat {ncat}', 'end_try', me]),
          *on(SLOT_NEXT5, ['val_add oso_ck_cat 5', 'try_begin', f'ge oso_ck_cat {ncat}', f'val_sub oso_ck_cat {ncat}', 'end_try', me]),
          ELSE,
          *on(ok_s, ['try_begin', f'eq oso_confirm {CF_APPLY}', 'call_script oso_cks_apply', 'end_try', 'assign oso_confirm 0', me]),
          *on(cancel_s, ['assign oso_confirm 0', me]),
          'end_try']
    return ld, rn, ev
