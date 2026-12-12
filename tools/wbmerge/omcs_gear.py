"""OMCS 지휘관 장비(P27): 구입·지급·벗기기·계급 장비 일괄 구입·평가와 화면. docs/omcs/OMCS_10_GEAR.md."""
import os
import oso_patch as O
import omcs_core as C
import omcs_cmd as M
import omcs_army as A
import imods as IM
from wbfmt import read_lines

ELSE, S1, S2, S3, C0, SH, KTRP = C.ELSE, C.S1, C.S2, C.S3, C.C0, C.SH, M.KTRP
fget, fset = C.fget, C.fset
# 후보 묶음: 아이템 종류(1 말, 2 한손, 3 양손, 4 장병기, 5 화살, 6 볼트, 7 방패, 8 활, 9 석궁, 10 투척, 12~15 방어구). 앞의 9개가 무기 칸
GT = [2, 3, 4, 7, 8, 5, 9, 6, 10, 12, 13, 14, 15, 1]
GN = ['한손 무기', '양손 무기', '장병기', '방패', '활', '화살', '석궁', '볼트', '투척 무기', '투구', '갑옷', '신발', '장갑', '군마']
N_WPN, N_SLOT = 9, 9
SLOTS = ['무기 1', '무기 2', '무기 3', '무기 4', '투구', '갑옷', '신발', '장갑', '군마']
TAB_N, TAB, LIST_N, LIST = 199, 200, 1499, 1500          # tmp_1 슬롯: 묶음의 아이템 수와 값이 큰 순서, 지금 쪽의 후보 수와 후보
COLS, ROWS = 6, 4
GRID_Y, CELL_H = 482, 77       # 후보 격자 맨 윗줄 칸의 아래 y, 칸 높이(inv_slot 크기 780의 게임 내 실측. 줄 간격은 74)
SEL, GOLD = 0xFFB01010, 0xFFE0B040                       # 고른 칸 글자, 고른 후보 테두리
PAGE = COLS * ROWS
IMOD = [0] + list(reversed(IM.AUTO_ORDER))               # 고를 수 있는 접두사(나쁜 것 제외), 값 배율이 낮은 것부터
REQ = {'masterwork': 4, 'strong': 2, 'champion': 2}      # 접두사가 더하는 요구 능력치
AUTO_PCT = [100, 200, 400, 700, 1500]                    # 계급 장비의 접두사 값 배율 한도(계급별)
RATES = [('일반', 0), ('고급', 5000), ('최상급', 20000), ('희귀', 44000), ('영웅급', 76000), ('최고급 영웅', 140000)]
VARS = ['omcs_gr_slot', 'omcs_gr_kind', 'omcs_gr_src', 'omcs_gr_page', 'omcs_gr_pick', 'omcs_gr_mod']
WHY = {1: '장비는 요새에서만 바꿀 수 있습니다.', 2: '포로인 지휘관의 장비는 바꿀 수 없습니다.', 3: '군대가 요새에 있어야 장비를 바꿀 수 있습니다.', 4: '장비를 바꿀 수 없는 지휘관입니다.',
       10: '후보에서 장비를 고르십시오.', 11: '장비 값이 계급의 상한을 넘습니다.', 12: '이 칸에 넣을 수 없는 장비입니다.', 13: '요구 능력치가 모자랍니다.', 14: '군사 예산이 모자랍니다.', 15: '창고에 빈칸이 없습니다.', 16: '유지비 부족으로 구입할 수 없습니다.',
       17: '이 장비에 쓸 수 없는 강화입니다.', 18: '이미 같은 장비를 쓰고 있습니다.', 19: '이 칸은 비어 있습니다.', 20: '바꿀 장비가 없습니다.'}


def tables(src, N):
    """묶음마다 살 수 있는 아이템(고유 장비 제외, 값 있는 것)을 값이 큰 순서로."""
    out = {t: [] for t in GT}
    for i, x in enumerate([x.split() for x in read_lines(os.path.join(src, 'item_kinds1.txt')) if x.split()[:1] and x.split()[0].startswith('itm_')]):
        k = 4 + 2 * int(x[3]); f, v = int(x[k]), int(x[k + 2])
        if f & 0xFF in out and not f & 0x1000 and v > 0:
            out[f & 0xFF].append((-v, i))
    r = [[i for _, i in sorted(out[t])] for t in GT]
    if max(map(len, r)) > LIST_N - TAB or min(map(len, r)) < 1:
        raise O.PortError(f'장비 후보 수 {list(map(len, r))}')
    return r


def scripts(src, N):
    B = {}; sk = M.skill_ids(src, ['skl_riding', 'skl_power_draw', 'skl_power_throw', 'skl_shield']); tab = tables(src, N); disp = A.disp
    pages = ['call_script oso_storage_pages', f'store_add :l40 {O.STORE} reg0']
    # <묶음 번호>: 후보 표를 tmp_1에
    B['omcs_gear_tab'] = ['store_script_param_1 :l0', f'troop_set_slot {KTRP} {TAB_N} 0', *disp(':l0', len(GT), lambda g: [f'troop_set_slot {KTRP} {TAB_N} {len(tab[g])}', *[f'troop_set_slot {KTRP} {TAB + k} {N["itm"][v]}' for k, v in enumerate(tab[g])]])]
    # <아이템> <접두사> → reg0 값, reg1 접두사 배율
    B['omcs_gear_price'] = ['store_script_param :l0 1', 'store_script_param :l1 2', 'store_item_value :l2 :l0', 'assign :l3 100', *[x for i, (_, _, p, _) in enumerate(IM.IMODS) if p != 100 for x in ('try_begin', f'eq :l1 {i}', f'assign :l3 {p}', 'end_try')],
                            'val_mul :l2 :l3', 'val_div :l2 100', 'assign reg0 :l2', 'assign reg1 :l3']
    # <아이템> <접두사> → reg0 1 이 장비에 붙일 수 있음
    B['omcs_gear_imod'] = ['store_script_param :l0 1', 'store_script_param :l1 2', 'assign :l2 0', 'item_get_type :l3 :l0',
                           *[x for i in IMOD for x in ('try_begin', f'eq :l1 {i}', *([] if i == 0 else ['assign :l4 0', 'try_begin', f'item_has_modifier :l0 {i}', 'assign :l4 1', 'end_try', *[y for t, st in IM.STAGES.items() if i in st and t in GT for y in ('try_begin', f'eq :l3 {t}', 'assign :l4 1', 'end_try')], 'eq :l4 1']), 'assign :l2 1', 'end_try')], 'assign reg0 :l2']
    # <병종> <아이템> <접두사> → reg0 1 요구 능력치를 채움
    B['omcs_gear_use'] = ['store_script_param :l0 1', 'store_script_param :l1 2', 'store_script_param :l2 3', 'item_get_type :l3 :l1', 'item_get_difficulty :l4 :l1', 'store_attribute_level :l5 :l0 0',
                          *[x for t, s in ((1, 'skl_riding'), (8, 'skl_power_draw'), (10, 'skl_power_throw'), (7, 'skl_shield')) for x in ('try_begin', f'eq :l3 {t}', f'store_skill_level :l5 {sk[s]} :l0', 'end_try')],
                          *[x for k, v in REQ.items() for x in ('try_begin', 'gt :l4 0', f'eq :l2 {IM.IMOD[k]}', f'val_add :l4 {v}', 'end_try')],
                          'try_begin', 'is_between :l3 5 7', 'assign :l4 0', 'end_try', 'assign reg0 0', 'try_begin', 'ge :l5 :l4', 'assign reg0 1', 'end_try']
    # <지휘관> → reg0 사유(0 가능), reg1 값 상한(0 제한 없음)
    B['omcs_gear_check'] = ['store_script_param_1 :l0', 'assign :l1 0', 'call_script omcs_avail', 'assign :l2 reg0', *A.cmd_of(':l0', ':l3'), *fget(':l4', S1, ':l3', C.C_STATE), *fget(':l5', S1, ':l3', C.C_RANK), f'store_add :l6 {C0} :l0', 'call_script omcs_army_ok :l0', 'assign :l7 reg0', 'assign :l8 reg1', 'assign :l9 1',
                            'try_begin', 'eq :l7 1', 'call_script omcs_at_home :l8', 'assign :l9 reg0', 'party_get_battle_opponent :l10 :l8', 'gt :l10 0', 'assign :l9 0', 'end_try',
                            'try_begin', '!eq :l2 0', 'assign :l1 1', ELSE, '!eq omcs_remote 0', 'assign :l1 1', ELSE, f'!is_between :l4 1 {C.CS_RETIRE}', 'assign :l1 4', ELSE, 'troop_slot_ge :l6 8 0', 'assign :l1 2', ELSE, f'eq :l4 {C.CS_PRISONER}', 'assign :l1 2', ELSE, 'eq :l9 0', 'assign :l1 3', 'end_try',
                            'assign :l11 0', *disp(':l5', len(C.RANKS), lambda i: [f'assign :l11 omcs_c_r{i}_equip']), 'assign reg0 :l1', 'assign reg1 :l11']
    # <칸> → reg0 첫 묶음, reg1 끝 묶음 + 1
    B['omcs_gear_groups'] = ['store_script_param_1 :l0', 'assign reg0 0', f'assign reg1 {N_WPN}', 'try_begin', 'ge :l0 4', f'store_add reg0 :l0 {N_WPN - 4}', 'store_add reg1 reg0 1', 'end_try']
    # 지금 고른 칸·종류를 범위 안으로 → reg0 묶음 번호
    B['omcs_gear_kind'] = [f'val_clamp omcs_gr_slot 0 {N_SLOT}', 'call_script omcs_gear_groups omcs_gr_slot', 'val_clamp omcs_gr_kind reg0 reg1', 'assign reg0 omcs_gr_kind']
    # 칸을 고른다 <지휘관> <칸>: 종류를 지금 낀 장비에 맞춤
    B['omcs_gear_sel'] = ['store_script_param :l0 1', 'store_script_param :l1 2', f'val_clamp :l1 0 {N_SLOT}', 'assign omcs_gr_slot :l1', 'assign omcs_gr_page 0', 'assign omcs_gr_pick -1', 'assign omcs_gr_mod 0', f'store_add :l2 {C0} :l0', 'troop_get_inventory_slot :l3 :l2 :l1',
                          'try_begin', 'gt :l3 0', 'item_get_type :l4 :l3', *[x for k, t in enumerate(GT) for x in ('try_begin', f'eq :l4 {t}', f'assign omcs_gr_kind {k}', 'end_try')], 'end_try', 'call_script omcs_gear_kind']
    # 후보 번호 → reg0 아이템(-1 없음), reg1 접두사, reg2 가진 병종(구입이면 -1), reg3 그 칸. 소지품 = (순서 x 1000 + 칸), 순서 0 플레이어, 1~ 창고
    B['omcs_gear_item'] = ['store_script_param_1 :l0', 'assign :l1 -1', 'assign :l2 0', 'assign :l3 -1', 'assign :l4 -1',
                           'try_begin', 'eq omcs_gr_src 0', 'gt :l0 0', 'assign :l1 :l0', 'assign :l2 omcs_gr_mod',
                           ELSE, 'ge :l0 0', '!eq omcs_gr_src 0', 'store_div :l5 :l0 1000', 'store_mod :l4 :l0 1000', *pages, 'assign :l3 trp_player', 'try_begin', 'gt :l5 0', f'store_add :l3 {O.STORE} :l5', 'val_sub :l3 1', 'end_try',
                           'assign :l6 1', 'try_begin', 'gt :l5 0', 'ge :l3 :l40', 'assign :l6 0', 'end_try',
                           'try_begin', 'eq :l6 1', f'ge :l4 {O.EQUIP_SLOTS}', 'troop_get_inventory_capacity :l7 :l3', '!ge :l4 :l7', 'troop_get_inventory_slot :l1 :l3 :l4', 'troop_get_inventory_slot_modifier :l2 :l3 :l4', 'end_try', 'end_try',
                           'assign reg0 :l1', 'assign reg1 :l2', 'assign reg2 :l3', 'assign reg3 :l4']
    # 후보 목록 <지휘관> → reg0 모두 몇 개, reg1 쪽 수. 지금 쪽의 후보를 tmp_1 1500~에
    add = ['store_sub :l20 :l10 :l11', 'try_begin', f'is_between :l20 0 {PAGE}', f'val_add :l20 {LIST}', f'troop_set_slot {KTRP} :l20 :l12', 'end_try', 'val_add :l10 1']
    walk = ['call_script omcs_gear_kind', 'call_script omcs_gear_tab reg0', f'troop_get_slot :l3 {KTRP} {TAB_N}',
            'assign :l10 0', f'store_mul :l11 omcs_gr_page {PAGE}', f'try_for_range :l4 {LIST} {LIST + PAGE}', f'troop_set_slot {KTRP} :l4 -1', 'end_try', 'call_script omcs_gear_check :l0', 'assign :l5 reg1',
            'try_begin', 'eq omcs_gr_src 0',
            f'val_add :l3 {TAB}', f'try_for_range :l4 {TAB} :l3', f'troop_get_slot :l12 {KTRP} :l4', 'assign :l6 1', 'try_begin', 'gt :l5 0', 'store_item_value :l7 :l12', 'gt :l7 :l5', 'assign :l6 0', 'end_try', 'eq :l6 1', 'call_script omcs_gear_use :l1 :l12 0', 'eq reg0 1', *add, 'end_try',
            ELSE, *pages, f'store_sub :l41 :l40 {O.STORE}', 'val_add :l41 1', 'assign :l42 0', *[x for k, t in enumerate(GT) for x in ('try_begin', f'eq omcs_gr_kind {k}', f'assign :l42 {t}', 'end_try')],
            'try_for_range :l4 0 :l41', 'assign :l8 trp_player', 'try_begin', 'gt :l4 0', f'store_add :l8 {O.STORE} :l4', 'val_sub :l8 1', 'end_try', 'troop_get_inventory_capacity :l9 :l8', 'val_min :l9 1000',
            f'try_for_range :l13 {O.EQUIP_SLOTS} :l9', 'troop_get_inventory_slot :l14 :l8 :l13', 'gt :l14 0', 'item_get_type :l15 :l14', 'eq :l15 :l42', 'store_mul :l12 :l4 1000', 'val_add :l12 :l13', *add, 'end_try', 'end_try', 'end_try']
    B['omcs_gear_list'] = ['store_script_param_1 :l0', f'store_add :l1 {C0} :l0', 'val_max omcs_gr_page 0', *walk, f'store_add :l16 :l10 {PAGE - 1}', f'val_div :l16 {PAGE}', 'val_max :l16 1',
                           # 쪽이 줄었으면 마지막 쪽으로 다시
                           'try_begin', 'ge omcs_gr_page :l16', 'store_sub omcs_gr_page :l16 1', *walk, 'end_try', 'assign reg0 :l10', 'assign reg1 :l16', f'troop_set_slot {KTRP} {LIST_N} :l10']
    # 창고로 <병종> <칸> → reg0 1 성공(빈 칸이면 0, 창고가 차면 0). 접두사와 남은 양을 그대로
    put = ['troop_set_inventory_slot :l21 :l23 :l5', 'troop_set_inventory_slot_modifier :l21 :l23 :l6', 'try_begin', 'gt :l7 1', 'troop_inventory_slot_set_item_amount :l21 :l23 :l8', 'end_try']
    grab = lambda t, s: [f'troop_get_inventory_slot :l5 {t} {s}', f'troop_get_inventory_slot_modifier :l6 {t} {s}', f'troop_inventory_slot_get_item_max_amount :l7 {t} {s}', 'assign :l8 0', 'try_begin', 'gt :l7 1', f'troop_inventory_slot_get_item_amount :l8 {t} {s}', 'end_try']  # noqa: E731
    B['omcs_gear_back'] = ['store_script_param :l0 1', 'store_script_param :l1 2', 'assign :l9 0', 'troop_get_inventory_slot :l5 :l0 :l1', 'try_begin', 'gt :l5 0', *grab(':l0', ':l1'), *pages,
                           f'try_for_range :l21 {O.STORE} :l40', 'eq :l9 0', 'store_free_inventory_capacity :l10 :l21', 'gt :l10 0', 'troop_get_inventory_capacity :l22 :l21',
                           f'try_for_range :l23 {O.EQUIP_SLOTS} :l22', 'eq :l9 0', 'troop_get_inventory_slot :l24 :l21 :l23', '!gt :l24 0', *put, 'assign :l9 1', 'end_try', 'end_try',
                           'try_begin', 'eq :l9 1', 'troop_set_inventory_slot :l0 :l1 -1', 'end_try', 'end_try', 'assign reg0 :l9']
    B['omcs_gear_free'] = [*pages, 'assign :l1 0', f'try_for_range :l21 {O.STORE} :l40', 'store_free_inventory_capacity :l10 :l21', 'val_max :l10 0', 'val_add :l1 :l10', 'end_try', 'assign reg0 :l1']
    # 새 장비를 칸에 <병종> <칸> <아이템> <접두사>. 화살·볼트·투척은 가득
    B['omcs_gear_put'] = ['store_script_param :l0 1', 'store_script_param :l1 2', 'store_script_param :l2 3', 'store_script_param :l3 4', 'troop_set_inventory_slot :l0 :l1 :l2', 'troop_set_inventory_slot_modifier :l0 :l1 :l3',
                          'troop_inventory_slot_get_item_max_amount :l4 :l0 :l1', 'try_begin', 'gt :l4 1', 'troop_inventory_slot_set_item_amount :l0 :l1 :l4', 'end_try']
    # 고른 후보를 지금 칸에 넣을 수 있나 <지휘관> → reg0 사유, reg1 비용
    B['omcs_gear_try'] = [
        'store_script_param_1 :l0', f'store_add :l1 {C0} :l0', 'call_script omcs_gear_check :l0', 'assign :l2 reg0', 'assign :l3 reg1', 'call_script omcs_gear_kind', 'call_script omcs_gear_item omcs_gr_pick', 'assign :l4 reg0', 'assign :l5 reg1', 'assign :l6 reg2',
        'assign :l7 0', 'try_begin', 'gt :l4 0', 'eq omcs_gr_src 0', 'call_script omcs_gear_price :l4 :l5', 'assign :l7 reg0', 'end_try', 'troop_get_inventory_slot :l8 :l1 omcs_gr_slot', 'assign :l9 0', 'try_begin', 'gt :l8 0', 'troop_get_inventory_slot_modifier :l9 :l1 omcs_gr_slot', 'end_try',
        'assign :l10 :l2', 'try_begin', 'eq :l2 0', 'try_begin', '!gt :l4 0', 'assign :l10 10', ELSE,
        # 칸에 맞는 종류, 값 상한(접두사 없는 값), 고유 장비는 구입 불가, 요구 능력치
        'item_get_type :l11 :l4', 'assign :l12 -1', *[x for k, t in enumerate(GT) for x in ('try_begin', f'eq :l11 {t}', f'assign :l12 {k}', 'end_try')], 'call_script omcs_gear_groups omcs_gr_slot', 'assign :l13 0', 'try_begin', 'ge :l12 reg0', '!ge :l12 reg1', 'assign :l13 1', 'end_try',
        'try_begin', 'eq omcs_gr_src 0', 'item_has_property :l4 4096', 'assign :l13 0', 'end_try',
        'store_item_value :l14 :l4', 'assign :l15 1', 'try_begin', 'gt :l3 0', 'gt :l14 :l3', 'assign :l15 0', 'end_try', 'call_script omcs_gear_use :l1 :l4 :l5', 'assign :l16 reg0',
        'assign :l17 1', 'try_begin', 'eq omcs_gr_src 0', 'call_script omcs_gear_imod :l4 :l5', 'assign :l17 reg0', 'end_try', 'call_script omcs_gear_free', 'assign :l18 reg0',
        'assign :l19 0', 'try_begin', 'eq omcs_gr_src 0', 'eq :l4 :l8', 'eq :l5 :l9', 'assign :l19 1', 'end_try',
        'try_begin', 'eq :l13 0', 'assign :l10 12', ELSE, 'eq :l15 0', 'assign :l10 11', ELSE, 'eq :l17 0', 'assign :l10 17', ELSE, 'eq :l16 0', 'assign :l10 13', ELSE, 'eq :l19 1', 'assign :l10 18',
        ELSE, 'eq omcs_gr_src 0', '!eq oso_suspended 0', 'assign :l10 16', ELSE, 'gt :l7 omcs_budget', 'assign :l10 14',
        # 빠진 장비가 들어갈 창고 빈칸. 창고에서 꺼내는 것이면 그 자리로 들어간다
        ELSE, 'gt :l8 0', '!gt :l18 0', 'assign :l20 1', 'try_begin', '!eq omcs_gr_src 0', '!eq :l6 trp_player', 'assign :l20 0', 'end_try', 'eq :l20 1', 'assign :l10 15', 'end_try', 'end_try', 'end_try', 'assign reg0 :l10', 'assign reg1 :l7']
    # 구입 알림: 비용이 0이면(치트 '비용, 유지비 면제') 예산 글을 뺀다
    paid = lambda v: ['try_begin', f'eq {v} 0', f'display_message qstr_omcs_gr_done0 {O.NOTE_NEWS}', ELSE, f'display_message qstr_omcs_gr_done {O.NOTE_NEWS}', 'end_try']  # noqa: E731
    # 실행 <지휘관> → reg0 1 성공. 검사를 다시 하고 통과한 뒤에만 바꾼다
    B['omcs_gear_do'] = [
        'store_script_param_1 :l0', f'store_add :l1 {C0} :l0', 'assign :l19 0', 'call_script omcs_gear_try :l0', 'assign :l2 reg1', 'try_begin', 'eq reg0 0', 'call_script omcs_gear_item omcs_gr_pick', 'assign :l3 reg0', 'assign :l4 reg1', 'assign :l11 reg2', 'assign :l12 reg3',
        'assign :l20 1', 'try_begin', 'eq omcs_gr_src 0', 'troop_get_inventory_slot :l13 :l1 omcs_gr_slot', 'try_begin', 'gt :l13 0', 'call_script omcs_gear_back :l1 omcs_gr_slot', 'assign :l20 reg0', 'end_try',
        'eq :l20 1', 'call_script omcs_gear_put :l1 omcs_gr_slot :l3 :l4', 'val_sub omcs_budget :l2', 'val_add omcs_wk_out :l2', 'assign :l19 1',
        ELSE, '!eq omcs_gr_src 0', *grab(':l11', ':l12'), 'assign :l14 :l5', 'assign :l15 :l6', 'assign :l16 :l7', 'assign :l17 :l8', 'troop_set_inventory_slot :l11 :l12 -1',
        # 먼저 꺼내 자리를 만들고, 낀 장비를 창고로
        'troop_get_inventory_slot :l13 :l1 omcs_gr_slot', 'try_begin', 'gt :l13 0', 'call_script omcs_gear_back :l1 omcs_gr_slot', 'assign :l20 reg0', 'end_try',
        'assign :l21 :l1', 'assign :l23 omcs_gr_slot', 'try_begin', 'eq :l20 0', 'assign :l21 :l11', 'assign :l23 :l12', ELSE, 'assign :l19 1', 'end_try',
        'assign :l5 :l14', 'assign :l6 :l15', 'assign :l7 :l16', 'assign :l8 :l17', *put, 'end_try',
        'try_begin', 'eq :l19 1', 'str_store_troop_name 1 :l1', 'assign reg1 :l2', 'try_begin', 'eq omcs_gr_src 0', 'call_script omcs_gw_gear :l0', 'str_store_troop_name 1 :l1', 'assign reg1 :l2', *paid(':l2'), ELSE, f'display_message qstr_omcs_gr_done0 {O.NOTE_NEWS}', 'end_try', 'assign omcs_gr_pick -1', 'assign omcs_gr_mod 0', 'end_try', 'end_try', 'assign reg0 :l19']
    # 벗기기 <지휘관> → reg0 사유(0 성공)
    B['omcs_gear_off'] = ['store_script_param_1 :l0', f'store_add :l1 {C0} :l0', 'call_script omcs_gear_check :l0', 'assign :l2 reg0', f'val_clamp omcs_gr_slot 0 {N_SLOT}', 'try_begin', 'eq :l2 0', 'troop_get_inventory_slot :l3 :l1 omcs_gr_slot',
                          'try_begin', '!gt :l3 0', 'assign :l2 19', ELSE, 'call_script omcs_gear_back :l1 omcs_gr_slot', 'eq reg0 0', 'assign :l2 15', 'end_try', 'end_try', 'assign reg0 :l2']
    # 평가 <지휘관> → reg0 장비 값 합(접두사 포함), reg1 등급
    B['omcs_gear_rate'] = ['store_script_param_1 :l0', f'store_add :l1 {C0} :l0', 'assign :l2 0', f'try_for_range :l3 0 {N_SLOT}', 'troop_get_inventory_slot :l4 :l1 :l3', 'gt :l4 0', 'troop_get_inventory_slot_modifier :l5 :l1 :l3', 'call_script omcs_gear_price :l4 :l5', 'val_add :l2 reg0', 'end_try',
                           'assign :l6 0', *[x for k, (_, v) in enumerate(RATES) if k for x in ('try_begin', f'ge :l2 {v}', f'assign :l6 {k}', 'end_try')], 'assign reg0 :l2', 'assign reg1 :l6']
    # 계급 장비 <지휘관> <0 계산, 1 실행> → reg0 사유, reg1 비용, reg2 바꿀 칸, reg3 창고로 갈 수. 기사단 장비에 계급별 접두사. 빈 칸이거나 종류가 같고 더 싼 것만 바꾼다
    B['omcs_gear_auto'] = [
        'store_script_param :l0 1', 'store_script_param :l1 2', f'store_add :l2 {C0} :l0', 'call_script omcs_gear_check :l0', 'assign :l3 reg0', *A.cmd_of(':l0', ':l4'), *fget(':l5', S1, ':l4', C.C_RANK), *fget(':l6', S1, ':l4', C.C_ORDER), 'call_script omcs_kit :l6 :l5', 'assign :l7 100', *disp(':l5', len(C.RANKS), lambda i: [f'assign :l7 {AUTO_PCT[i]}']),
        'assign :l8 0', 'assign :l9 0', 'assign :l10 0', f'try_for_range :l11 0 {N_SLOT}', 'store_add :l12 :l11 130', f'troop_set_slot {KTRP} :l12 -1', 'store_add :l13 :l11 120', f'troop_get_slot :l14 {KTRP} :l13', 'gt :l14 0',
        'assign :l15 0', *[x for i in IMOD[1:] for x in ('try_begin', f'ge :l7 {IM.IMODS[i][2]}', f'call_script omcs_gear_imod :l14 {i}', 'eq reg0 1', f'call_script omcs_gear_use :l2 :l14 {i}', 'eq reg0 1', f'assign :l15 {i}', 'end_try')],
        'call_script omcs_gear_price :l14 :l15', 'assign :l16 reg0', 'troop_get_inventory_slot :l17 :l2 :l11', 'assign :l18 1',
        'try_begin', 'gt :l17 0', 'troop_get_inventory_slot_modifier :l19 :l2 :l11', 'call_script omcs_gear_price :l17 :l19', 'assign :l20 reg0', 'item_get_type :l21 :l17', 'item_get_type :l22 :l14',
        'try_begin', '!eq :l21 :l22', 'assign :l18 0', ELSE, 'ge :l20 :l16', 'assign :l18 0', ELSE, 'val_add :l10 1', 'end_try', 'end_try',
        'eq :l18 1', f'troop_set_slot {KTRP} :l12 :l15', 'val_add :l8 :l16', 'val_add :l9 1', 'end_try',
        'call_script omcs_gear_free', 'try_begin', 'eq :l3 0', 'try_begin', 'eq :l9 0', 'assign :l3 20', ELSE, '!eq oso_suspended 0', 'assign :l3 16', ELSE, 'gt :l8 omcs_budget', 'assign :l3 14', ELSE, '!ge reg0 :l10', 'assign :l3 15', 'end_try', 'end_try',
        'try_begin', 'eq :l3 0', 'eq :l1 1', f'try_for_range :l11 0 {N_SLOT}', 'store_add :l12 :l11 130', f'troop_get_slot :l15 {KTRP} :l12', 'ge :l15 0', 'store_add :l13 :l11 120', f'troop_get_slot :l14 {KTRP} :l13', 'troop_get_inventory_slot :l17 :l2 :l11', 'try_begin', 'gt :l17 0', 'call_script omcs_gear_back :l2 :l11', 'end_try', 'call_script omcs_gear_put :l2 :l11 :l14 :l15', 'end_try',
        'val_sub omcs_budget :l8', 'val_add omcs_wk_out :l8', 'call_script omcs_gw_gear :l0', 'str_store_troop_name 1 :l2', 'assign reg1 :l8', *paid(':l8'), 'end_try', 'assign reg0 :l3', 'assign reg1 :l8', 'assign reg2 :l9', 'assign reg3 :l10']
    # 접두사 바꾸기: 고른 아이템에 붙일 수 있는 다음 접두사
    n = len(IMOD)
    B['omcs_gear_next'] = ['assign :l0 omcs_gr_mod', 'assign :l1 0', *[x for k, i in enumerate(IMOD) for x in ('try_begin', f'eq :l0 {i}', f'assign :l1 {k}', 'end_try')], 'assign :l2 0',
                           'try_begin', 'eq omcs_gr_src 0', 'gt omcs_gr_pick 0', f'try_for_range :l3 1 {n + 1}', 'eq :l2 0', 'store_add :l4 :l1 :l3', f'val_mod :l4 {n}', 'assign :l5 0', *[x for k, i in enumerate(IMOD) for x in ('try_begin', f'eq :l4 {k}', f'assign :l5 {i}', 'end_try')], 'call_script omcs_gear_imod omcs_gr_pick :l5', 'eq reg0 1', 'assign omcs_gr_mod :l5', 'assign :l2 1', 'end_try', 'end_try']
    # <아이템> <접두사> → s5 이름
    B['omcs_gear_name'] = ['store_script_param :l0 1', 'store_script_param :l1 2', 'str_store_string 5 qstr_omcs_gr_none', 'try_begin', 'gt :l0 0', 'str_store_item_name 1 :l0', 'str_store_string_reg 5 1', 'assign :l2 0', *[x for i, m in enumerate(IM.IMODS) if m[1] for x in ('try_begin', f'eq :l1 {i}', f'str_store_string 4 qstr_uis_pre{i}', 'assign :l2 1', 'end_try')], 'try_begin', 'eq :l2 1', 'str_store_string 5 qstr_omcs_gr_pre', 'end_try', 'end_try']
    return B


NAMES = ['omcs_kit', 'omcs_gear_tab', 'omcs_gear_price', 'omcs_gear_imod', 'omcs_gear_use', 'omcs_gear_check', 'omcs_gear_groups', 'omcs_gear_kind', 'omcs_gear_sel', 'omcs_gear_item', 'omcs_gear_list', 'omcs_gear_back', 'omcs_gear_free', 'omcs_gear_put', 'omcs_gear_try', 'omcs_gear_do', 'omcs_gear_off', 'omcs_gear_rate', 'omcs_gear_auto', 'omcs_gear_next', 'omcs_gear_name']
TEXTS = [('gr_done', '{s1}: 장비를 바꾸었습니다. (군사 예산 -{reg1} 디나르)'), ('gr_done0', '{s1}: 장비를 바꾸었습니다.'), ('gr_none', '비어 있음'), ('gr_pre', '{s4} {s1}')]

# ---- 화면
SCREEN, UI, CF_GEAR, CF_AUTO = 'prsnt_omcs_gear', 1500, 29, 30
U_CELL, U_ICON, U_BTN, U_ROW = UI + 10, UI + 40, UI + 70, UI + 80       # 왼쪽 칸 버튼 0~8, 후보 칸, 후보 그림, 그 밖
UTEXTS = [('gr_title', '지휘관 장비'), ('gr_head', '{s1} ({s2})'), ('gr_cap', '장비 값 상한 {reg1} 디나르'), ('gr_cap0', '장비 값 상한 없음'), ('gr_rate', '장비 평가: {s1} (값 {reg1})'), ('gr_src0', '출처: 구입'), ('gr_src1', '출처: 보유품'), ('gr_kind', '{s1}'), ('gr_name', '{s5}'),
          *[(f'gr_s{i}', s) for i, s in enumerate(SLOTS)], *[(f'gr_g{i}', s) for i, s in enumerate(GN)], *[(f'gr_r{i}', s) for i, (s, _) in enumerate(RATES)], ('gr_off', '벗기기'), ('gr_auto', '계급 장비 구입'), ('gr_buy', '구입'), ('gr_give', '지급'),
          ('gr_page', '{reg1}/{reg2}쪽, {reg3}개'), ('gr_empty', '조건에 맞는 장비가 없습니다.'), ('gr_mod', '강화: {s1}'), ('gr_mod0', '없음'), ('gr_cost', '값 {reg1} 디나르'), ('gr_free', '가진 장비라 비용이 없습니다.'), ('gr_num', '{reg1}'), ('gr_ready', '바꿀 수 있습니다.'), ('gr_ok', '장비를 창고로 보냈습니다.'),
          ('gr_cf', '{s1}: {s6} -> {s5}^군사 예산 {reg1} -> {reg2} 디나르{s7}'), ('gr_cfg', '{s1}: {s6} -> {s5}^가진 장비를 지급합니다.{s7}'), ('gr_cfb', '^빠진 장비는 창고로 갑니다.'), ('gr_cfa', '{s1}: 장비 {reg3}칸을 계급 장비로 바꿉니다.^군사 예산 {reg1} -> {reg2} 디나르^빠진 장비 {reg4}개는 창고로 갑니다.'), *[(f'grw_{k}', v) for k, v in WHY.items()]]
O.TEXT_OF.update({f'omcs_{k}': v for k, v in UTEXTS})


def presentation(mesh, place, text, keep, back):
    reset, _, tbutton, gbutton, panel, on, ptext = O.ui_kit(mesh, text, place, keep)
    ok_s, cancel_s = O.CONFIRM_SLOTS; me = f'start_presentation {SCREEN}'; i_ = 'omcs_sel'; cell_m = mesh['mesh_inv_slot']; st = U_BTN + 9
    small = lambda sz=800: [f'position_set_x 1 {sz}', f'position_set_y 1 {sz}', 'overlay_set_size reg20 1']  # noqa: E731
    put = lambda x, y: ['position_set_x 1 ' + x, 'position_set_y 1 ' + y, 'overlay_set_position reg20 1']  # noqa: E731
    # 고른 후보: 옅은 금색 바탕과 테두리(전체 아이템 상점과 같은 방식, 흰 판 크기 1.0 = 20단위)
    hl = lambda dx, dy, w, h, al=None: [f'create_mesh_overlay reg20 {mesh["mesh_white_plane"]}', f'overlay_set_color reg20 {GOLD}', *([f'overlay_set_alpha reg20 {al}'] if al else []), f'position_set_x 1 {w * 50}', f'position_set_y 1 {h * 50}', 'overlay_set_size reg20 1', f'store_add :l27 :l17 {dx}', f'store_add :l28 :l18 {dy}', *put(':l27', ':l28')]  # noqa: E731
    names = lambda reg, s, pre, n: [x for i in range(n) for x in ('try_begin', f'eq {reg} {i}', f'str_store_string {s} qstr_oso_omcs_{pre}{i}', 'end_try')]  # noqa: E731
    pre1 = lambda reg: ['str_store_string 1 qstr_oso_omcs_gr_mod0', *[x for i, m in enumerate(IM.IMODS) if m[1] for x in ('try_begin', f'eq {reg} {i}', f'str_store_string 1 qstr_uis_pre{i}', 'end_try')]]  # noqa: E731
    why = lambda reg, act: [x for w in WHY for x in ('try_begin', f'eq {reg} {w}', *act(w), 'end_try')]  # noqa: E731
    ld = ['presentation_set_duration 999999', 'set_fixed_point_multiplier 1000', 'close_item_details', 'call_script omcs_avail', 'try_begin', '!eq reg0 0', 'presentation_set_duration 0', 'end_try', 'call_script omcs_validate', *reset([UI + k for k in range(90)] + [ok_s, cancel_s]), f'val_clamp {i_} 0 {C.N_CMD}', 'val_clamp omcs_gr_src 0 2',
          *C.addr(':l3', i_, C.CB, C.CW), *fget(':l4', S1, ':l3', C.C_STATE), 'assign :l30 0', 'try_begin', 'gt :l4 0', 'assign :l30 1', 'end_try', 'try_begin', 'eq :l30 0', f'start_presentation {back}', 'end_try', f'store_add :l31 {C0} {i_}',
          *O.frame(mesh, place, 'equip', foot=True), *text('omcs_gr_title', 500, 690, O.TF_CENTER | O.TF_OUTLINE),
          'try_begin', 'eq :l30 1', 'eq oso_confirm 0',
          *O.card(mesh, place, 50, 606, 900, 64), *O.card(mesh, place, 46, 236, 418, 362), *O.rule(mesh, place, 54, 439, 402), *O.rule(mesh, place, 54, 281, 402),
          'call_script omcs_gear_item omcs_gr_pick', 'try_begin', 'gt reg0 0', *O.card(mesh, place, 480, 130, 468, 82), 'end_try',
          *O.icon(mesh, place, 'remove', 50, 196, 30, O.RED), *O.icon(mesh, place, 'equip', 247, 196, 30),      # DSN-33: 벗기기(위험 버튼)의 아이콘은 붉은색
          f'call_script omcs_names {i_}', *text('omcs_gr_head', 64, 642), 'assign reg1 omcs_budget', *text('omcs_bg_now', 540, 642), f'call_script omcs_gear_check {i_}', 'try_begin', 'gt reg1 0', *text('omcs_gr_cap', 64, 614), ELSE, *text('omcs_gr_cap0', 64, 614), 'end_try',
          f'call_script omcs_gear_rate {i_}', 'assign :l5 reg0', 'assign :l6 reg1', *names(':l6', 1, 'gr_r', len(RATES)), 'assign reg1 :l5', *text('omcs_gr_rate', 540, 614)]
    slot_y = (562, 524, 486, 448, 404, 366, 328, 290, 246)
    for k in range(N_SLOT):
        y = slot_y[k]
        ld += [*tbutton(f'omcs_gr_s{k}', 54, y, UI + k, 102), 'try_begin', f'eq omcs_gr_slot {k}', f'overlay_set_color reg20 {SEL}', 'end_try', f'troop_get_inventory_slot :l7 :l31 {k}', 'assign :l8 0', 'try_begin', 'gt :l7 0', f'troop_get_inventory_slot_modifier :l8 :l31 {k}', 'end_try', 'call_script omcs_gear_name :l7 :l8', 'try_begin', 'gt :l7 0', 'create_mesh_overlay_with_item_id reg20 :l7', *small(330), *place(178, y + 12), *keep(U_ROW + k), 'end_try', *text('omcs_gr_name', 202, y + 2), *small(), 'try_begin', f'eq omcs_gr_slot {k}', f'overlay_set_color reg20 {SEL}', 'end_try']
    ld += [*tbutton('omcs_gr_off', 79, 198, U_BTN, 96), *O.color(0xA01818), *tbutton('omcs_gr_auto', 276, 198, U_BTN + 1, 186),
           'try_begin', 'eq omcs_gr_src 0', *text('omcs_gr_src0', 480, 570), ELSE, *text('omcs_gr_src1', 480, 570), 'end_try', *tbutton('omcs_ls_next', 608, 570, U_BTN + 2, 92),      # DSN-15: 바꾸기 버튼(아래 끝 565)과 격자 위 끝(482 + 77) 사이 6
           f'call_script omcs_gear_list {i_}', 'assign :l10 reg0', 'assign :l11 reg1', *names('omcs_gr_kind', 1, 'gr_g', len(GN)), *text('omcs_gr_kind', 724, 570), 'try_begin', '!ge omcs_gr_slot 4', *tbutton('omcs_ls_next', 855, 570, U_BTN + 3, 92), 'end_try',
           'try_begin', 'eq :l10 0', *text('omcs_gr_empty', 714, 410, O.TF_CENTER), *O.color(O.MUTED), 'end_try',
           f'try_for_range :l12 0 {PAGE}', f'store_add :l13 :l12 {LIST}', f'troop_get_slot :l14 {KTRP} :l13', 'ge :l14 0', 'call_script omcs_gear_item :l14', 'gt reg0 0', 'assign :l15 reg0', 'assign :l16 reg1', 'try_begin', 'eq omcs_gr_src 0', 'assign :l16 0', 'end_try',
           f'store_mod :l17 :l12 {COLS}', 'val_mul :l17 78', 'val_add :l17 480', f'store_div :l18 :l12 {COLS}', 'val_mul :l18 -74', f'val_add :l18 {GRID_Y}',
           f'create_image_button_overlay reg20 {cell_m} {cell_m}', *small(780), *put(':l17', ':l18'), f'store_add :l19 :l12 {O.UI_SLOT + U_CELL}', f'troop_set_slot {O.STORE} :l19 reg20', 'try_begin', 'eq :l14 omcs_gr_pick', *hl(0, 0, 77, 69, 0x50), *hl(0, 0, 77, 3), *hl(0, 66, 77, 3), *hl(0, 0, 3, 69), *hl(74, 0, 3, 69), 'end_try',
           'create_mesh_overlay_with_item_id reg20 :l15', *small(620), 'store_add :l20 :l17 37', 'store_add :l21 :l18 40', *put(':l20', ':l21'), f'store_add :l19 :l12 {O.UI_SLOT + U_ICON}', f'troop_set_slot {O.STORE} :l19 reg20',
           'call_script omcs_gear_price :l15 :l16', 'assign reg1 reg0', *text('omcs_gr_num', 500, 500, O.TF_CENTER), *small(600), f'overlay_set_color reg20 {0xFFFFF0B8}', 'store_add :l21 :l18 2', *put(':l20', ':l21'), 'end_try',
           'try_begin', 'gt omcs_gr_page 0', *tbutton('gs_prev', 480, 224, U_BTN + 4, 92), 'end_try', 'store_add reg1 omcs_gr_page 1', 'assign reg2 :l11', 'assign reg3 :l10', *text('omcs_gr_page', 714, 224, O.TF_CENTER), 'store_sub :l22 :l11 1', 'try_begin', '!ge omcs_gr_page :l22', *tbutton('gs_next', 855, 224, U_BTN + 5, 92), 'end_try',
           f'call_script omcs_gear_try {i_}', 'assign :l23 reg0', 'assign :l24 reg1', 'call_script omcs_gear_item omcs_gr_pick', 'assign :l25 reg0', 'assign :l26 reg1',
           'try_begin', 'gt :l25 0', 'call_script omcs_gear_name :l25 :l26', *text('omcs_gr_name', 490, 182), 'try_begin', 'eq omcs_gr_src 0', *pre1('omcs_gr_mod'), *text('omcs_gr_mod', 490, 142), *tbutton('omcs_ls_next', 664, 142, U_BTN + 6, 92), 'assign reg1 :l24', *text('omcs_gr_cost', 766, 142), ELSE, *text('omcs_gr_free', 490, 142), 'end_try', 'end_try',
           # DSN-13: 구매·지급 버튼은 늘 보인다(하단 바 두 버튼이 x 500 기준 대칭). 할 수 없을 때 누르면 상태 줄에 사유만 띄운다
           *O.icon(mesh, place, 'budget', 222, 27, 36), 'try_begin', 'eq :l23 0', *text('omcs_gr_ready', O.NOTE_X, 92), *O.size(850), *keep(st), ELSE, *why(':l23', lambda w: [*text(f'omcs_grw_{w}', O.NOTE_X, 92), *O.size(850), *(O.color(O.MUTED) if w == 10 else []), *keep(st)]), 'end_try',      # 수정 지시서 7 DSN-52: 처음 상태의 10번 안내(후보에서 장비를 고르십시오.)는 흐린 색
           'try_begin', 'eq omcs_gr_src 0', *gbutton('omcs_gr_buy', 340, 24, U_BTN + 7, 170, 42), ELSE, *gbutton('omcs_gr_give', 340, 24, U_BTN + 7, 170, 42), 'end_try', *gbutton('omcs_ot_back', 660, 24, U_BTN + 8, 170, 42),
           ELSE, 'eq :l30 1', f'eq oso_confirm {CF_GEAR}', f'call_script omcs_gear_try {i_}', 'assign :l24 reg1', f'troop_get_inventory_slot :l7 :l31 omcs_gr_slot', 'assign :l8 0', 'try_begin', 'gt :l7 0', 'troop_get_inventory_slot_modifier :l8 :l31 omcs_gr_slot', 'end_try', 'call_script omcs_gear_name :l7 :l8', 'str_store_string_reg 6 5', 'call_script omcs_gear_item omcs_gr_pick', 'call_script omcs_gear_name reg0 reg1',
           'str_store_troop_name 1 :l31', 'assign reg1 omcs_budget', 'store_sub reg2 omcs_budget :l24', 'str_clear 7', 'try_begin', 'gt :l7 0', 'str_store_string 7 qstr_oso_omcs_gr_cfb', 'end_try', *panel(['try_begin', 'eq omcs_gr_src 0', *ptext('omcs_gr_cf'), ELSE, *ptext('omcs_gr_cfg'), 'end_try']),
           ELSE, 'eq :l30 1', f'eq oso_confirm {CF_AUTO}', f'call_script omcs_gear_auto {i_} 0', 'assign :l24 reg1', 'assign :l26 reg2', 'assign :l27 reg3', 'str_store_troop_name 1 :l31', 'assign reg1 omcs_budget', 'store_sub reg2 omcs_budget :l24', 'assign reg3 :l26', 'assign reg4 :l27', *panel(ptext('omcs_gr_cfa')), 'end_try']
    msg = [f'troop_get_slot :l5 {O.STORE} {O.UI_SLOT + st}']
    # 수정 지시서 7 DSN-52: 버튼을 눌러 뜬 사유는 모두 글자의 기본색(검정 0)으로 되돌린다. 처음 안내(흐린 색 10번)와 구입을 눌러 뜬 10번이 색으로 갈린다. 새 변수·문구 없음
    tell = lambda reg: why(reg, lambda w: [*msg, f'overlay_set_text :l5 qstr_oso_omcs_grw_{w}', 'overlay_set_color :l5 0'])  # noqa: E731
    fresh = ['assign omcs_gr_page 0', 'assign omcs_gr_pick -1', 'assign omcs_gr_mod 0']
    ev = ['store_trigger_param_1 :l0', 'try_begin', 'eq oso_confirm 0', *[x for k in range(N_SLOT) for x in on(UI + k, ['!eq :l2 -1', f'call_script omcs_gear_sel {i_} {k}', me])],
          *on(U_BTN, ['!eq :l2 -1', f'call_script omcs_gear_off {i_}', 'assign :l6 reg0', 'try_begin', 'eq :l6 0', f'display_message qstr_oso_omcs_gr_ok {O.NOTE_NEWS}', me, ELSE, *tell(':l6'), 'end_try']),
          *on(U_BTN + 1, ['!eq :l2 -1', f'call_script omcs_gear_auto {i_} 0', 'assign :l6 reg0', 'try_begin', 'eq :l6 0', f'assign oso_confirm {CF_AUTO}', me, ELSE, *tell(':l6'), 'end_try']),
          *on(U_BTN + 2, ['!eq :l2 -1', 'store_sub omcs_gr_src 1 omcs_gr_src', 'val_clamp omcs_gr_src 0 2', *fresh, me]), *on(U_BTN + 3, ['!eq :l2 -1', 'val_add omcs_gr_kind 1', f'val_mod omcs_gr_kind {N_WPN}', *fresh, me]),
          *on(U_BTN + 4, ['!eq :l2 -1', 'val_sub omcs_gr_page 1', me]), *on(U_BTN + 5, ['!eq :l2 -1', 'val_add omcs_gr_page 1', me]), *on(U_BTN + 6, ['!eq :l2 -1', 'call_script omcs_gear_next', me]),
          *on(U_BTN + 7, ['!eq :l2 -1', f'call_script omcs_gear_try {i_}', 'assign :l6 reg0', 'try_begin', 'eq :l6 0', f'assign oso_confirm {CF_GEAR}', me, ELSE, *tell(':l6'), 'end_try']), *on(U_BTN + 8, [f'start_presentation {back}']),
          f'try_for_range :l8 0 {PAGE}', f'store_add :l9 :l8 {O.UI_SLOT + U_CELL}', f'troop_get_slot :l10 {O.STORE} :l9', '!eq :l10 -1', 'eq :l10 :l0', f'store_add :l11 :l8 {LIST}', f'troop_get_slot omcs_gr_pick {KTRP} :l11', 'assign omcs_gr_mod 0', me, 'end_try',
          ELSE, *on(ok_s, ['try_begin', f'eq oso_confirm {CF_AUTO}', f'call_script omcs_gear_auto {i_} 1', ELSE, f'call_script omcs_gear_do {i_}', 'end_try', 'assign oso_confirm 0', me]), *on(cancel_s, ['assign oso_confirm 0', me]), 'end_try']
    # 마우스 올림: 게임 기본 정보창(왼쪽 칸은 낀 장비, 오른쪽은 후보)
    hv = ['store_trigger_param_1 :l0', 'store_trigger_param_2 :l1', 'assign :l2 -1', 'assign :l3 0', f'store_add :l31 {C0} {i_}',
          *[x for k in range(N_SLOT) for x in ('try_begin', f'troop_slot_eq {O.STORE} {O.UI_SLOT + U_ROW + k} :l0', f'troop_get_inventory_slot :l2 :l31 {k}', 'try_begin', 'gt :l2 0', f'troop_get_inventory_slot_modifier :l3 :l31 {k}', 'end_try', 'end_try')],
          f'try_for_range :l4 0 {PAGE}', 'assign :l5 0', *[x for b in (U_CELL, U_ICON) for x in (f'store_add :l6 :l4 {O.UI_SLOT + b}', 'try_begin', f'troop_slot_eq {O.STORE} :l6 :l0', 'assign :l5 1', 'end_try')], 'eq :l5 1', f'store_add :l6 :l4 {LIST}', f'troop_get_slot :l7 {KTRP} :l6', 'call_script omcs_gear_item :l7', 'assign :l2 reg0', 'assign :l3 reg1', 'try_begin', 'eq omcs_gr_src 0', '!eq :l7 omcs_gr_pick', 'assign :l3 0', 'end_try', 'end_try',
          'try_begin', 'gt :l2 0', 'try_begin', 'eq :l1 0', 'overlay_get_position 0 :l0', 'show_item_details_with_modifier :l2 :l3 0 100', ELSE, 'close_item_details', 'end_try', 'end_try']
    rn = ['try_begin', 'key_clicked 1', 'close_item_details', 'try_begin', 'gt oso_confirm 0', 'assign oso_confirm 0', me, ELSE, f'start_presentation {back}', 'end_try', 'end_try']
    return {SCREEN: (ld, rn, ev, hv)}
