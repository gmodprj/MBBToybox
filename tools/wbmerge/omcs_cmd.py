"""OMCS 지휘관(P25): 모집, 이름·얼굴·능력치·장비, 목록 만들기, 퇴역, 군사 예산 배정·회수. 이름표는 omcs_names.py."""
import os
import oso_patch as O
import omcs_core as C
import omcs_names as NM
from wbfmt import read_lines

ELSE = C.ELSE
VARS = ['omcs_rc_rank', 'omcs_rc_slot', 'omcs_rc_sex', 'omcs_rc_name', 'omcs_ls_rank', 'omcs_ls_state', 'omcs_ls_sort', 'omcs_ls_page', 'omcs_ls_q', 'omcs_sel', 'omcs_amt']
C_NAME, C_SEX, C_LOYAL, C_EXP, C_WIN, C_SIEGE, C_DAY, C_COST, C_FAC, C_UNPAID = 4, 5, 8, 10, 11, 12, 13, 17, 16, 15
LOYAL0 = 60
LS_N, LS_AT, LS_KEY = 299, 300, 380       # store_3: 목록 수, 지휘관 번호, 정렬 값
QTRP = 'trp_omcs_tmp_2'                    # 검색어를 복수형 이름에 둔다(글자 레지스터는 화면 사이에 남지 않음)
KTRP = 'trp_omcs_tmp_1'                    # 장비 고르기: 슬롯 0 후보 수, 1~ 후보, 100 + 종류 = 고른 아이템
NAME_MAX = 16                              # 글자 수 한도(str_length는 글자 수를 센다, 2026-11-30 게임 내)
LIST_ROWS = 10
STATES = ['전체', '활동', '대기', '작전 중', '포로', '부상', '영주']
SORTS = ['계급', '이름', '충성도', '군대 규모', '전투 경험', '영주 먼저', '상태']
N_ORD = len(NM.ORDERS)
# 계급별 능력치(기본 + 계급 x 증가). 능력치 0 힘, 1 민첩, 2 지능, 3 매력
ATTR = [(18, 2), (15, 2), (12, 1), (14, 3)]
PROF = (250, 45)
N_PROF = 7                                  # 무기 숙련 7종(6 화기까지, 2026-12-02 사용자 지시로 화기 추가)
SKILLS = [('skl_leadership', 4, 1), ('skl_tactics', 3, 1), ('skl_trainer', 3, 1), ('skl_pathfinding', 2, 1), ('skl_engineer', 2, 1)]      # 여기까지 +-1 무작위
SKILLS2 = [('skl_riding', 4, 1), ('skl_ironflesh', 4, 1), ('skl_power_strike', 4, 1), ('skl_shield', 4, 1), ('skl_athletics', 4, 1), ('skl_weapon_master', 4, 1), ('skl_power_draw', 3, 1), ('skl_power_throw', 3, 1), ('skl_horse_archery', 3, 1)]
# 아이템 종류 → 칸. 1 말, 2 한손, 3 양손, 4 장병기, 5 화살, 6 볼트, 7 방패, 8 활, 9 석궁, 10 투척, 12 머리, 13 몸, 14 발, 15 손
WEAR = {12: 4, 13: 5, 14: 6, 15: 7, 1: 8}


def kit_tables(src, N):
    """기사단마다 기사·하사관이 쓰는 장비 종류별 후보(빌드 때 troops.txt에서)."""
    T = read_lines(os.path.join(src, 'troops.txt')); at = {x.split()[0]: k for k, x in enumerate(T) if x.startswith('trp_')}
    items = [x.split() for x in read_lines(os.path.join(src, 'item_kinds1.txt')) if x.split()[:1] and x.split()[0].startswith('itm_')]
    ty = {}
    for i, t in enumerate(items):
        if t[0] != N['itm'][i].split('#')[0]:
            raise O.PortError('item_kinds1.txt 순서')
        ty[i] = int(t[3 + 1 + 2 * int(t[3])]) & 0xFF
    kn, dr = N['trp'].index('trp_dragon_knight'), N['trp'].index('trp_dragon_drake'); out = []
    for i in range(N_ORD):
        a = []
        for b in (kn, dr):
            for v in T[at[N['trp'][b + i]] + 1].split()[0::2]:
                v = int(v)
                if v >= 0 and ty[v] in (1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 12, 13, 14, 15) and v not in a:
                    a.append(v)
        # 말은 기사가 쓰는 기사단만(하사관만 말을 타는 곳은 없음)
        if len(a) > 95 or not {ty[v] for v in a} >= {12, 13, 14} or not {ty[v] for v in a} & {2, 3, 4}:
            raise O.PortError(f'{N["trp"][kn + i]}: 장비 후보가 모자라거나 많다({len(a)})')
        out.append(a)
    return out, ty


def skill_ids(src, names):
    sk = [x.split()[0] for x in read_lines(os.path.join(src, 'skills.txt')) if x.startswith('skl_')]
    for n in names:
        if sk.count(n) != 1:
            raise O.PortError(f'skills.txt에 {n}이 하나가 아니다')
    return {n: (19 << 56) | sk.index(n) for n in names}


def looks(src):
    """skins.txt: 남성·여성 머리 모양 수, 남성 수염 수."""
    L = read_lines(os.path.join(src, 'skins.txt')); m = next(i for i, x in enumerate(L) if x.split()[:1] == ['man']); w = next(i for i, x in enumerate(L) if x.split()[:1] == ['woman'])
    hm, hw, b = int(L[m + 3]), int(L[w + 3]), int(L[m + 5])
    if not (1 <= hm <= 63 and 1 <= hw <= 63 and 1 <= b <= 63):
        raise O.PortError(f'skins.txt 머리 {hm}·{hw}, 수염 {b}')
    return hm, hw, b


def scripts(src, N):
    addr, fget, fset, S1, S2, S3, C0 = C.addr, C.fget, C.fset, C.S1, C.S2, C.S3, C.C0
    kits, ty = kit_tables(src, N); sk = skill_ids(src, [s for s, _, _ in SKILLS + SKILLS2]); hm, hw, nb = looks(src)
    B = {}

    def disp(reg, n, f):
        return [x for i in range(n) for x in ('try_begin', f'eq {reg} {i}', *f(i), 'end_try')]

    def cmdof(i, t, r):
        return [f'store_add {t} {C0} {i}', *addr(r, i, C.CB, C.CW)]
    # <기사 병종> → reg0 기사단 번호(0~18), s3 짧은 이름
    B['omcs_order'] = ['store_script_param_1 :l0', 'val_sub :l0 trp_dragon_knight', f'val_clamp :l0 0 {N_ORD}', *disp(':l0', N_ORD, lambda i: [f'str_store_string 3 qstr_omcs_o_{i}']), 'assign reg0 :l0']
    B['omcs_given'] = ['store_script_param_1 :l0', 'str_clear 5', *[x for i, _ in NM.NAMES for x in ('try_begin', f'eq :l0 {i}', f'str_store_string 5 qstr_omcs_g_{i}', 'end_try')]]
    # <지휘관 번호> → s1 이름, s2 칭호(불사조 군단장), s4 상태
    B['omcs_names'] = ['store_script_param_1 :l0', *cmdof(':l0', ':l1', ':l2'), *fget(':l3', S1, ':l2', C.C_ORDER), 'call_script omcs_order :l3', *fget(':l4', S1, ':l2', C.C_RANK), f'val_clamp :l4 0 {len(C.RANKS)}',
                       *disp(':l4', len(C.RANKS), lambda i: [f'str_store_string 4 qstr_oso_rank_{i}']), 'str_store_string 2 qstr_omcs_title_fmt', 'str_store_troop_name 1 :l1',
                       *fget(':l5', S1, ':l2', C.C_STATE), 'str_store_string 4 qstr_omcs_s_none',
                       'try_begin', f'eq :l5 {C.CS_PRISONER}', 'str_store_string 4 qstr_omcs_s_pris', ELSE, f'eq :l5 {C.CS_WOUNDED}', 'str_store_string 4 qstr_omcs_s_hurt', ELSE, f'eq :l5 {C.CS_RETIRE}', 'str_store_string 4 qstr_omcs_s_ret',
                       ELSE, f'eq :l5 {C.CS_ARMY}', *addr(':l6', ':l0', C.AB, C.AW), *fget(':l7', S2, ':l6', C.A_STATE), 'str_store_string 4 qstr_omcs_s_idle', 'try_begin', 'gt :l7 0', 'str_store_string 4 qstr_omcs_s_act', 'end_try', 'end_try',
                       *fget(':l8', S1, ':l2', C.C_LORD), 'try_begin', 'eq :l8 1', 'try_begin', f'eq :l5 {C.CS_ARMY}', '!gt :l7 0', 'str_store_string 4 qstr_omcs_s_free', 'end_try', 'str_store_string 4 qstr_omcs_s_lord', 'end_try']
    # <지휘관 번호> → reg0 주급(숙소 할인)
    B['omcs_wage'] = ['store_script_param_1 :l0', *addr(':l1', ':l0', C.CB, C.CW), *fget(':l2', S1, ':l1', C.C_RANK), 'call_script omcs_rank_wage :l2']
    B['omcs_rank_wage'] = ['store_script_param_1 :l0', 'assign :l1 0', *disp(':l0', len(C.RANKS), lambda i: [f'assign :l1 omcs_c_r{i}_wage']), 'assign :l2 oso_lv_quarters',
                           'val_mul :l2 oso_c_quarters_wage', 'store_sub :l3 100 :l2', 'val_max :l3 0', 'val_mul :l1 :l3', 'val_div :l1 100', 'assign reg0 :l1']
    # 빈 자리 → reg0(없으면 -1), reg1 빈 자리 수. 레벨은 내릴 수 없어 시작 레벨 이하인 자리를 먼저
    B['omcs_rc_find'] = ['store_script_param_1 :l0', 'assign :l1 1', *disp(':l0', len(C.RANKS), lambda i: [f'assign :l1 omcs_c_r{i}_level']), 'assign :l2 -1', 'assign :l3 -1', 'assign :l4 0',
                         f'try_for_range :l5 0 {C.N_CMD}', *cmdof(':l5', ':l6', ':l7'), *fget(':l8', S1, ':l7', C.C_STATE), 'eq :l8 0', '!troop_slot_ge :l6 8 0', '!troop_slot_ge :l6 10 1', 'val_add :l4 1',
                         'try_begin', 'eq :l3 -1', 'assign :l3 :l5', 'end_try', 'store_character_level :l9 :l6', 'ge :l1 :l9', 'eq :l2 -1', 'assign :l2 :l5', 'end_try',
                         'try_begin', 'eq :l2 -1', 'assign :l2 :l3', 'end_try', 'assign reg0 :l2', 'assign reg1 :l4']
    # 후보의 이름·얼굴 뽑기 <1 이름, 2 얼굴, 3 둘 다>. 빈 자리에만 손댄다
    used = [f'try_for_range :l20 0 {C.N_CMD}', *addr(':l21', ':l20', C.CB, C.CW), *fget(':l22', S1, ':l21', C.C_STATE), 'gt :l22 0', *fget(':l22', S1, ':l21', C_NAME), 'eq :l22 :l8', 'assign :l9 1', 'end_try']
    # 40번 뽑아 못 찾았을 때(수정 지시서 5 OMCS-C03): 그 문화의 이름표를 처음부터 차례로 훑는다. scan(0) 자기 성별, scan(1) 다른 성별. 난수를 쓰지 않는다.
    # 두 이름표가 모두 쓰였으면 omcs_rc_name은 40번째에 뽑은(겹치는) 이름 그대로다. :l16~:l18은 이 스크립트에서 여기만 쓴다
    span = lambda female: (60, 60 + len(NM.FEMALE['west'])) if female else (0, len(NM.MALE['west']))  # noqa: E731
    scan = lambda other: ['try_begin', 'eq :l10 0', 'assign :l16 %d' % span(other)[0], 'assign :l17 %d' % span(other)[1], 'try_begin', 'eq omcs_rc_sex 1', 'assign :l16 %d' % span(not other)[0], 'assign :l17 %d' % span(not other)[1], 'end_try',  # noqa: E731
                          'store_mul :l11 :l5 100', 'try_for_range :l18 :l16 :l17', 'eq :l10 0', 'store_add :l8 :l11 :l18', 'assign :l9 0', *used, 'eq :l9 0', 'assign omcs_rc_name :l8', 'assign :l10 1', 'end_try', 'end_try']
    B['omcs_rc_roll'] = [
        'store_script_param_1 :l0', 'try_begin', 'ge omcs_rc_slot 0', *cmdof('omcs_rc_slot', ':l1', ':l2'), *fget(':l3', S1, ':l2', C.C_STATE), 'eq :l3 0',
        'call_script oso_validate 0', 'call_script omcs_order reg1', 'assign :l4 reg0', 'assign :l5 0', 'assign :l6 0',
        *disp(':l4', N_ORD, lambda i: [f'assign :l5 {NM.CULTURES.index(NM.ORDERS[i][1])}', f'assign :l6 {20 * (NM.ORDERS[i][2] - 1)}']),
        'try_begin', '!eq :l0 2', 'assign :l10 0',
        'try_for_range :l7 0 40', 'eq :l10 0', 'store_random_in_range :l8 0 %d' % len(NM.MALE['west']), 'try_begin', 'eq omcs_rc_sex 1', 'store_random_in_range :l8 60 %d' % (60 + len(NM.FEMALE['west'])), 'end_try',
        'store_mul :l11 :l5 100', 'val_add :l8 :l11', 'assign :l9 0', *used, 'assign omcs_rc_name :l8', 'try_begin', 'eq :l9 0', 'assign :l10 1', 'end_try', 'end_try',
        *scan(0), *scan(1),
        'call_script omcs_given omcs_rc_name', 'call_script omcs_order reg1', 'str_store_string 6 qstr_omcs_name_fmt', 'troop_set_name :l1 6', 'troop_set_plural_name :l1 6', 'end_try',
        'try_begin', '!eq :l0 1', 'store_random_in_range :l12 0 20', 'val_add :l12 :l6', 'store_add :l13 trp_knight_1_1 :l12', 'try_begin', 'eq omcs_rc_sex 1', 'store_add :l13 trp_kingdom_1_lady_1 :l12', 'end_try',
        'troop_set_type :l1 omcs_rc_sex', 'str_store_troop_face_keys 6 :l13',
        'try_begin', 'eq omcs_rc_sex 1', f'store_random_in_range :l14 1 {hw + 1}', 'face_keys_set_hair 6 :l14', 'store_random_in_range :l14 2 30', 'face_keys_set_age 6 :l14',
        ELSE, f'store_random_in_range :l14 1 {hm + 1}', 'face_keys_set_hair 6 :l14', f'store_random_in_range :l14 0 {nb + 1}', 'face_keys_set_beard 6 :l14', 'store_random_in_range :l14 8 44', 'face_keys_set_age 6 :l14', 'end_try',
        'store_random_in_range :l14 0 64', 'face_keys_set_hair_color 6 :l14', 'try_for_range :l15 0 8', 'store_random_in_range :l14 2 6', 'face_keys_set_morph_key 6 :l15 :l14', 'end_try',
        'troop_set_face_keys :l1 6', 'end_try', 'end_try']
    # 기사단 장비 고르기 <기사 병종> <계급> → tmp_1 120~128(칸마다 아이템, -1 없음): 종류마다 값 상한 안에서 가장 비싼 것(없으면 가장 싼 것)
    put = lambda slot, t: [f'troop_get_slot :l9 {KTRP} {100 + t}', f'troop_set_slot {KTRP} {120 + slot} :l9']  # noqa: E731
    wpn = lambda t: ['try_begin', '!ge :l10 4', f'troop_get_slot :l9 {KTRP} {100 + t}', 'ge :l9 0', 'store_add :l16 :l10 120', f'troop_set_slot {KTRP} :l16 :l9', 'val_add :l10 1', 'end_try']  # noqa: E731
    has = lambda t: f'troop_slot_ge {KTRP} {100 + t} 0'  # noqa: E731
    B['omcs_kit'] = [
        'store_script_param :l0 1', 'store_script_param :l20 2', 'call_script omcs_order :l0', 'assign :l2 reg0',
        'assign :l3 0', *disp(':l20', len(C.RANKS), lambda i: [f'assign :l3 omcs_c_r{i}_equip']),
        *disp(':l2', N_ORD, lambda i: [f'troop_set_slot {KTRP} 0 {len(kits[i])}', *[f'troop_set_slot {KTRP} {k} {N["itm"][v]}' for k, v in enumerate(kits[i], 1)]]),
        'try_for_range :l4 100 129', f'troop_set_slot {KTRP} :l4 -1', 'end_try',
        f'troop_get_slot :l5 {KTRP} 0', 'val_add :l5 1', 'try_for_range :l4 1 :l5', f'troop_get_slot :l6 {KTRP} :l4', 'item_get_type :l7 :l6', 'val_add :l7 100', f'troop_get_slot :l8 {KTRP} :l7', 'store_item_value :l11 :l6',
        'try_begin', '!ge :l8 0', f'troop_set_slot {KTRP} :l7 :l6', ELSE, 'store_item_value :l12 :l8',
        # 지금 것이 상한을 넘으면 더 싼 쪽, 아니면 상한 안의 더 비싼 쪽(0 = 제한 없음)
        'assign :l13 0', 'try_begin', 'gt :l3 0', 'gt :l12 :l3', '!ge :l11 :l12', 'assign :l13 1', ELSE, 'gt :l11 :l12', 'assign :l14 1', 'try_begin', 'gt :l3 0', 'gt :l11 :l3', 'assign :l14 0', 'end_try', 'eq :l14 1', 'assign :l13 1', 'end_try',
        'eq :l13 1', f'troop_set_slot {KTRP} :l7 :l6', 'end_try', 'end_try',
        *[x for t, s in WEAR.items() for x in ('try_begin', has(t), *put(s, t), 'end_try')],
        'assign :l10 0', 'assign :l15 0', 'try_begin', has(2), *wpn(2), 'assign :l15 1', ELSE, has(3), *wpn(3), ELSE, *wpn(4), 'assign :l15 2', 'end_try',
        'try_begin', has(8), has(5), *wpn(8), *wpn(5), ELSE, has(9), has(6), *wpn(9), *wpn(6), 'end_try',
        'try_begin', 'eq :l15 1', has(7), *wpn(7), 'end_try',
        'try_begin', '!eq :l15 2', has(4), *wpn(4), 'end_try', 'try_begin', 'eq :l15 1', has(3), *wpn(3), 'end_try', 'try_begin', has(10), *wpn(10), 'end_try']
    # 장비 <지휘관 번호> <계급>: 고른 기사단 장비를 칸에 바로 넣는다
    B['omcs_rc_equip'] = ['store_script_param :l0 1', 'store_script_param :l20 2', *cmdof(':l0', ':l1', ':l21'), 'call_script oso_validate 0', 'call_script omcs_kit reg1 :l20', 'troop_clear_inventory :l1', f'try_for_range :l4 0 {O.EQUIP_SLOTS}', 'troop_set_inventory_slot :l1 :l4 -1', 'end_try', 'troop_set_auto_equip :l1 0',
                          'try_for_range :l4 0 9', 'store_add :l5 :l4 120', f'troop_get_slot :l6 {KTRP} :l5', 'gt :l6 0', 'troop_set_inventory_slot :l1 :l4 :l6', 'end_try']
    # 능력치 <지휘관 번호> <계급>: 레벨은 시작 레벨까지 올리기만, 나머지는 값으로 정한다
    B['omcs_rc_stats'] = [
        'store_script_param :l0 1', 'store_script_param :l1 2', f'store_add :l2 {C0} :l0', 'assign :l3 1', *disp(':l1', len(C.RANKS), lambda i: [f'assign :l3 omcs_c_r{i}_level']),
        'try_for_range :l4 0 3000', 'store_character_level :l5 :l2', '!ge :l5 :l3', 'troop_get_xp :l6 :l2', 'val_div :l6 50', 'val_max :l6 200', 'add_xp_to_troop :l6 :l2', 'end_try',
        *[x for a, (b, g) in enumerate(ATTR) for x in (f'store_mul :l7 :l1 {g}', f'val_add :l7 {b}', f'troop_set_attribute :l2 {a} :l7')],
        *[x for p in range(N_PROF) for x in (f'store_mul :l7 :l1 {PROF[1]}', f'val_add :l7 {PROF[0]}', f'troop_set_proficiency :l2 {p} :l7')],
        *[x for s, b, g in SKILLS for x in (f'store_mul :l7 :l1 {g}', f'val_add :l7 {b}', 'store_random_in_range :l8 -1 2', 'val_add :l7 :l8', 'val_clamp :l7 1 11', f'troop_set_skill :l2 {sk[s]} :l7')],
        *[x for s, b, g in SKILLS2 for x in (f'store_mul :l7 :l1 {g}', f'val_add :l7 {b}', 'val_clamp :l7 1 11', f'troop_set_skill :l2 {sk[s]} :l7')],
        'troop_set_attribute_points :l2 0', 'troop_set_skill_points :l2 0', 'troop_set_proficiency_points :l2 0', 'troop_set_health :l2 100']
    # 모집 화면을 새로 열 때·계급을 바꿀 때: 후보 자리 고르기. 자리가 바뀌면 새로 뽑는다
    B['omcs_rc_prep'] = [f'val_clamp omcs_rc_rank 0 {len(C.RANKS)}', 'call_script omcs_rc_find omcs_rc_rank', 'assign :l0 reg0',
                         'try_begin', '!eq :l0 omcs_rc_slot', 'assign omcs_rc_slot :l0', 'ge :l0 0', 'call_script omcs_rc_roll 3', 'end_try',
                         'try_begin', 'ge omcs_rc_slot 0', 'call_script omcs_rc_equip omcs_rc_slot omcs_rc_rank', 'end_try']
    B['omcs_rc_open'] = ['assign omcs_rc_slot -1', 'call_script oso_validate 0', 'try_begin', 'gt reg1 0', 'troop_get_type omcs_rc_sex reg1', 'val_clamp omcs_rc_sex 0 2', 'end_try',
                         'try_begin', 'store_sub :l0 oso_lv_warhq 1', 'gt omcs_rc_rank :l0', 'assign omcs_rc_rank :l0', 'end_try', 'call_script omcs_rc_prep', 'call_script omcs_draft_new -1 omcs_rc_rank', f'troop_set_slot {S3} 511 0']
    # 모집 가능 → reg0 0 가능, 1 사용 불가, 2 효과 정지, 3 본부 등급, 4 빈 자리 없음, 5 예산, 6 요새가 아님. reg1 비용
    B['omcs_rc_check'] = ['assign :l0 0', 'assign :l1 0', *disp('omcs_rc_rank', len(C.RANKS), lambda i: [f'assign :l1 omcs_c_r{i}_cost']), 'call_script omcs_avail', 'assign :l2 reg0', 'assign :l5 0',
                          'try_begin', f'is_between omcs_rc_slot 0 {C.N_CMD}', *cmdof('omcs_rc_slot', ':l3', ':l4'), *fget(':l6', S1, ':l4', C.C_STATE), 'eq :l6 0', 'assign :l5 1', 'end_try',
                          'try_begin', '!eq :l2 0', 'assign :l0 1', ELSE, '!eq omcs_remote 0', 'assign :l0 6', ELSE, '!eq oso_suspended 0', 'assign :l0 2', ELSE, '!gt oso_lv_warhq omcs_rc_rank', 'assign :l0 3',
                          ELSE, 'eq :l5 0', 'assign :l0 4', ELSE, '!ge omcs_budget :l1', 'assign :l0 5', 'end_try', 'assign reg0 :l0', 'assign reg1 :l1']
    # 모집 → reg0 1 성공. 검사를 모두 통과한 뒤에만 바꾼다
    rec = lambda k, v: fset(S1, ':l2', k, v)  # noqa: E731
    B['omcs_recruit'] = [
        'assign :l9 0', 'call_script omcs_rc_check', 'try_begin', 'eq reg0 0', 'assign :l0 reg1', *cmdof('omcs_rc_slot', ':l1', ':l2'), 'val_sub omcs_budget :l0', 'val_add omcs_wk_out :l0',
        f'try_for_range :l3 0 {C.CW}', 'store_add :l4 :l2 :l3', f'troop_set_slot {S1} :l4 0', 'end_try',
        *addr(':l5', 'omcs_rc_slot', C.AB, C.AW), f'try_for_range :l3 0 {C.AW}', 'store_add :l4 :l5 :l3', f'troop_set_slot {S2} :l4 0', 'end_try', *fset(S2, ':l5', C.A_GROUP, '-1'),
        'call_script omcs_mode', 'assign :l6 reg1', 'call_script oso_validate 0', 'assign :l7 reg1', 'assign :l8 reg3',
        *rec(C.C_ORDER, ':l7'), *rec(C.C_RANK, 'omcs_rc_rank'), *rec(C_NAME, 'omcs_rc_name'), *rec(C_SEX, 'omcs_rc_sex'), *rec(C_LOYAL, str(LOYAL0)), 'store_current_day :l3', *rec(C_DAY, ':l3'), *rec(C_FAC, ':l6'), *rec(C_COST, ':l0'),
        'troop_set_faction :l1 :l8', *[f'troop_set_slot :l1 {s} {v}' for s, v in ((2, 0), (8, -1), (10, -1), (31, -1))],
        'call_script omcs_rc_stats omcs_rc_slot omcs_rc_rank', 'call_script omcs_rc_equip omcs_rc_slot omcs_rc_rank', *rec(C.C_STATE, str(C.CS_WAIT)),
        f'call_script oso_log {O.LOG_KINDS["cmd_recruit"]} :l1 1 :l0', 'call_script omcs_names omcs_rc_slot', 'assign reg1 :l0', *O.paid_msg(':l0', 'omcs_rc_done', O.NOTE_NEWS), 'assign omcs_sel omcs_rc_slot', 'assign omcs_rc_slot -1', 'assign :l9 1', 'end_try',
        'assign reg0 :l9']
    # 이름 바꾸기 <지휘관 번호>, 새 이름 = s0 → reg0 1 성공
    B['omcs_rename'] = ['store_script_param_1 :l0', 'assign :l1 0', 'str_store_trim 1 0', 'try_begin', '!str_is_empty 1', 'str_length :l2 1', f'!gt :l2 {NAME_MAX}', *cmdof(':l0', ':l3', ':l4'),
                        'troop_set_name :l3 1', 'troop_set_plural_name :l3 1', *fset(S1, ':l4', C_NAME, '-1'), 'assign :l1 1', 'call_script omcs_army_name :l0', 'end_try', 'assign reg0 :l1']
    # 퇴역 검사 <지휘관 번호> → reg0 0 가능, 1 사용 불가·요새 아님, 2 포로, 3 군대 있음, 4 영주, 5 빈 자리. reg1 장비 수, reg2 창고에 못 들어가는 수
    free = ['call_script oso_storage_pages', f'store_add :l20 {O.STORE} reg0', 'assign :l21 0', f'try_for_range :l22 {O.STORE} :l20', 'store_free_inventory_capacity :l23 :l22', 'val_add :l21 :l23', 'end_try']
    n_items = ['assign :l24 0', 'troop_get_inventory_capacity :l25 :l1', 'try_for_range :l26 0 :l25', 'troop_get_inventory_slot :l27 :l1 :l26', 'gt :l27 0', 'val_add :l24 1', 'end_try']
    B['omcs_retire_check'] = [
        'store_script_param_1 :l0', *cmdof(':l0', ':l1', ':l2'), 'assign :l3 0', 'call_script omcs_avail', 'assign :l4 reg0', 'call_script omcs_army_ok :l0', 'assign :l5 reg0', *fget(':l6', S1, ':l2', C.C_STATE), *fget(':l7', S1, ':l2', C.C_LORD),
        'try_begin', '!is_between :l6 1 6', 'assign :l3 5', ELSE, '!eq :l4 0', 'assign :l3 1', ELSE, '!eq omcs_remote 0', 'assign :l3 1', ELSE, 'troop_slot_ge :l1 8 0', 'assign :l3 2', ELSE, 'eq :l5 1', 'assign :l3 3', ELSE, 'eq :l7 1', 'assign :l3 4', 'end_try',
        *free, *n_items, 'assign reg0 :l3', 'assign reg1 :l24', 'store_sub reg2 :l24 :l21', 'val_max reg2 0']
    B['omcs_items_back'] = [
        'store_script_param_1 :l0', f'store_add :l1 {C0} :l0', 'call_script oso_storage_pages', f'store_add :l20 {O.STORE} reg0', 'troop_get_inventory_capacity :l25 :l1',
        'try_for_range :l26 0 :l25', 'troop_get_inventory_slot :l27 :l1 :l26', 'gt :l27 0', 'troop_get_inventory_slot_modifier :l28 :l1 :l26', 'assign :l29 0',
        f'try_for_range :l22 {O.STORE} :l20', 'eq :l29 0', 'store_free_inventory_capacity :l23 :l22', 'gt :l23 0', 'troop_add_item :l22 :l27 :l28', 'assign :l29 1', 'end_try',
        'troop_set_inventory_slot :l1 :l26 -1', 'end_try']
    B['omcs_retire'] = [
        'store_script_param_1 :l0', 'call_script omcs_retire_check :l0', 'assign :l9 0', 'try_begin', 'eq reg0 0', *cmdof(':l0', ':l1', ':l2'), 'call_script omcs_names :l0',
        'call_script omcs_items_back :l0',
        'call_script omcs_order_clear :l0', f'try_for_range :l3 0 {C.CW}', 'store_add :l4 :l2 :l3', f'troop_set_slot {S1} :l4 0', 'end_try',
        *addr(':l5', ':l0', C.AB, C.AW), f'try_for_range :l3 0 {C.AW}', 'store_add :l4 :l5 :l3', f'troop_set_slot {S2} :l4 0', 'end_try', *fset(S2, ':l5', C.A_GROUP, '-1'),
        'troop_set_slot :l1 2 0', 'troop_set_slot :l1 8 -1', 'troop_set_slot :l1 10 -1', f'call_script oso_log {O.LOG_KINDS["cmd_retire"]} :l1 0 0', f'display_message qstr_omcs_ret_done {O.NOTE_NEWS}', 'assign :l9 1', 'end_try', 'assign reg0 :l9']
    # 목록: 거르고 정렬해 store_3 300~에 지휘관 번호. 정렬 값이 큰 것부터, 같으면 번호순
    key = lambda n, ops: ['try_begin', f'eq omcs_ls_sort {n}', *ops, 'end_try']  # noqa: E731
    B['omcs_list'] = [
        'assign :l0 0', 'str_store_troop_name_plural 7 ' + QTRP,
        f'try_for_range :l1 0 {C.N_CMD}', *cmdof(':l1', ':l2', ':l3'), *fget(':l4', S1, ':l3', C.C_STATE), 'gt :l4 0', *fget(':l5', S1, ':l3', C.C_RANK), *fget(':l6', S1, ':l3', C.C_LORD),
        'assign :l7 1', 'try_begin', 'gt omcs_ls_rank 0', 'store_sub :l8 omcs_ls_rank 1', '!eq :l5 :l8', 'assign :l7 0', 'end_try', 'eq :l7 1',
        'call_script omcs_army_ok :l1', 'assign :l9 reg0', 'assign :l10 0', 'assign :l11 0', *addr(':l12', ':l1', C.AB, C.AW),
        'try_begin', 'eq :l9 1', 'party_get_num_companions :l10 reg1', *fget(':l11', S2, ':l12', C.A_STATE), 'end_try',
        # 상태 거르기: 1 활동(대기·군대), 2 대기(군대 없음 또는 군대가 대기, 영주는 아님), 3 작전 중(영주의 군대 포함), 4 포로, 5 부상, 6 영주
        'try_begin', 'eq omcs_ls_state 1', f'!is_between :l4 {C.CS_WAIT} {C.CS_ARMY + 1}', 'assign :l7 0', ELSE, 'eq omcs_ls_state 2', 'assign :l13 0', 'try_begin', f'eq :l4 {C.CS_WAIT}', 'assign :l13 1', ELSE, f'eq :l4 {C.CS_ARMY}', 'eq :l11 0', 'assign :l13 1', 'end_try', 'try_begin', 'eq :l6 1', 'assign :l13 0', 'end_try', 'eq :l13 0', 'assign :l7 0',
        ELSE, 'eq omcs_ls_state 3', 'assign :l13 0', 'try_begin', 'gt :l11 0', 'assign :l13 1', ELSE, 'eq :l6 1', 'eq :l9 1', 'assign :l13 1', 'end_try', 'eq :l13 0', 'assign :l7 0', ELSE, 'eq omcs_ls_state 4', f'!eq :l4 {C.CS_PRISONER}', 'assign :l7 0', ELSE, 'eq omcs_ls_state 5', f'!eq :l4 {C.CS_WOUNDED}', 'assign :l7 0', ELSE, 'eq omcs_ls_state 6', '!eq :l6 1', 'assign :l7 0', 'end_try',
        'eq :l7 1', 'try_begin', 'eq omcs_ls_q 1', 'str_store_troop_name 8 :l2', '!str_contains 8 7 1', 'assign :l7 0', 'end_try', 'eq :l7 1',
        'assign :l14 0', *key(0, ['assign :l14 :l5']), *key(2, fget(':l14', S1, ':l3', C_LOYAL)), *key(3, ['assign :l14 :l10']), *key(4, fget(':l14', S1, ':l3', C_EXP)), *key(5, ['assign :l14 :l6']), *key(6, ['store_sub :l14 0 :l4']),
        f'store_add :l15 {LS_AT} :l0', f'troop_set_slot {S3} :l15 :l1', f'store_add :l15 {LS_KEY} :l0', f'troop_set_slot {S3} :l15 :l14', 'val_add :l0 1', 'end_try',
        f'troop_set_slot {S3} {LS_N} :l0',
        # 이름순: 나보다 앞선 이름의 수를 뒤집어 값으로
        'try_begin', 'eq omcs_ls_sort 1', 'try_for_range :l1 0 :l0', f'store_add :l2 {LS_AT} :l1', f'troop_get_slot :l3 {S3} :l2', f'val_add :l3 {C0}', 'str_store_troop_name 8 :l3', 'assign :l4 0',
        'try_for_range :l5 0 :l0', '!eq :l5 :l1', f'store_add :l6 {LS_AT} :l5', f'troop_get_slot :l7 {S3} :l6', f'val_add :l7 {C0}', 'str_store_troop_name 9 :l7', 'str_compare :l8 9 8', '!ge :l8 0', 'val_sub :l4 1', 'end_try',
        f'store_add :l6 {LS_KEY} :l1', f'troop_set_slot {S3} :l6 :l4', 'end_try', 'end_try',
        # 삽입 정렬(안정)
        'try_for_range :l1 1 :l0', f'store_add :l2 {LS_AT} :l1', f'troop_get_slot :l3 {S3} :l2', f'store_add :l2 {LS_KEY} :l1', f'troop_get_slot :l4 {S3} :l2', 'assign :l5 :l1', 'assign :l6 0',
        'try_for_range :l7 0 :l1', 'eq :l6 0', 'store_sub :l8 :l5 1', f'store_add :l9 {LS_KEY} :l8', f'troop_get_slot :l10 {S3} :l9',
        'try_begin', 'ge :l10 :l4', 'assign :l6 1', ELSE, f'store_add :l11 {LS_AT} :l8', f'troop_get_slot :l12 {S3} :l11', f'store_add :l13 {LS_AT} :l5', f'troop_set_slot {S3} :l13 :l12', f'store_add :l13 {LS_KEY} :l5', f'troop_set_slot {S3} :l13 :l10', 'assign :l5 :l8', 'end_try', 'end_try',
        f'store_add :l13 {LS_AT} :l5', f'troop_set_slot {S3} :l13 :l3', f'store_add :l13 {LS_KEY} :l5', f'troop_set_slot {S3} :l13 :l4', 'end_try', 'assign reg0 :l0']
    # 군사 예산 <1 배정, 2 회수>, 금액 omcs_amt(-1 전부) → reg0 옮길 금액
    B['omcs_bg_plan'] = ['store_script_param_1 :l0', 'assign :l1 omcs_amt', 'assign :l2 oso_funds', 'assign :l3 omcs_budget', 'try_begin', 'eq :l0 2', 'assign :l2 omcs_budget', 'assign :l3 oso_funds', 'end_try',
                         'try_begin', '!ge :l1 0', 'assign :l1 :l2', 'end_try', 'val_min :l1 :l2', f'store_sub :l4 {O.FUNDS_CAP} :l3', 'val_min :l1 :l4', 'val_max :l1 0', 'assign reg0 :l1']
    B['omcs_bg_move'] = ['store_script_param_1 :l0', 'call_script omcs_bg_plan :l0', 'assign :l1 reg0', 'call_script omcs_avail', 'try_begin', 'eq reg0 0', 'eq omcs_remote 0', 'gt :l1 0', 'assign reg1 :l1',
                         'try_begin', 'eq :l0 1', 'val_sub oso_funds :l1', 'val_add omcs_budget :l1', 'val_add omcs_wk_in :l1', f'call_script oso_log {O.LOG_KINDS["bg_in"]} 0 0 :l1', f'display_message qstr_omcs_bg_done1 {O.NOTE_NEWS}',
                         ELSE, 'val_sub omcs_budget :l1', 'val_add oso_funds :l1', 'val_sub omcs_wk_in :l1', f'call_script oso_log {O.LOG_KINDS["bg_out"]} 0 0 :l1', f'display_message qstr_omcs_bg_done2 {O.NOTE_NEWS}', 'end_try',
                         ELSE, 'assign :l1 0', 'end_try', 'assign reg0 :l1']
    return B


NAMES = ['omcs_order', 'omcs_given', 'omcs_names', 'omcs_wage', 'omcs_rank_wage', 'omcs_rc_find', 'omcs_rc_roll', 'omcs_rc_equip', 'omcs_rc_stats', 'omcs_rc_prep', 'omcs_rc_open', 'omcs_rc_check', 'omcs_recruit', 'omcs_rename', 'omcs_retire_check', 'omcs_items_back', 'omcs_retire', 'omcs_list', 'omcs_bg_plan', 'omcs_bg_move']
NEEDS = ['trp_kingdom_1_lady_1', 'trp_knight_1_1', 'tab_troop_note_mesh']
TEXTS = [('title_fmt', '{s3} {s4}'), ('name_fmt', '{s3} {s5}'), ('s_none', '군대 없음'), ('s_pris', '포로'), ('s_hurt', '부상'), ('s_ret', '퇴역 처리 중'), ('s_idle', '대기'), ('s_act', '작전 중'), ('s_free', '스스로 활동 중'), ('s_lord', '{s4} (영주)'),
         ('rc_done', '{s1} ({s2}): 지휘관으로 모집했습니다. (군사 예산 -{reg1} 디나르)'), ('ret_done', '{s1}: 퇴역했습니다.'), ('bg_done1', '군사 예산에 {reg1} 디나르를 배정했습니다.'), ('bg_done2', '군사 예산에서 {reg1} 디나르를 회수했습니다.'),
         *[(f'o_{i}', n) for i, (n, _, _) in enumerate(NM.ORDERS)], *[(f'g_{i}', n) for i, n in NM.NAMES]]
