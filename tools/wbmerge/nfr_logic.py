"""NFR 스크립트 본문(기호 줄, pf_hooks.assemble). 지역 변수 :l90~:l92는 칸 주소용으로 남긴다."""
import nfr_data as NF
import dfes_data as D
from dfes_dsl import iff, tri, loop, ELSE

S = NF.S
FIRST_PT = NF.PT[0][0]            # 부대 틀 번호 = FIRST_PT + 4k + 종류(0 상위, 1 최상위, 2 특수, 3 가신 정예)
HERETIC = NF.KEY['heretic']


def cfg(key, r):
    """r = 설정 값(기본 + 차)."""
    return [f'store_add {r} nfr_d_{key} {NF.DEF[key]}']


def fslot(k, f):
    """:l90 = 세력 k의 칸 f 번호."""
    return [f'store_mul :l90 {k} {NF.FW}', f'val_add :l90 {NF.FB + f}']


def fget(x, k, f):
    return [*fslot(k, f), f'troop_get_slot {x} {S} :l90']


def fput(k, f, v):
    return [*fslot(k, f), f'troop_set_slot {S} :l90 {v}']


def scripts():
    B = {}
    # 병종 → reg0 1 영웅, 2 가신, 0 그 밖
    B['nfr_kind'] = ['store_script_param_1 :l0', 'assign :l1 0',
                     *[x for h in NF.HEROES for x in iff(f'eq :l0 {h}', 'assign :l1 1')],
                     *[x for a, b in NF.VASSAL_RANGES for x in iff(f'is_between :l0 {a} {b}', 'assign :l1 2')],
                     'assign reg0 :l1']
    # 세력 번호 k → reg0 영웅 보충 틀(상위·최상위·특수를 설정 비율로)
    B['nfr_hero_pt'] = ['store_script_param_1 :l0', 'store_random_in_range :l1 0 100', *cfg('h1', ':l2'), *cfg('h2', ':l3'), 'val_add :l3 :l2',
                        *tri(['!ge :l1 :l2', 'assign :l4 0'], ['!ge :l1 :l3', 'assign :l4 1'], ['assign :l4 2']),
                        'store_mul reg0 :l0 4', 'val_add reg0 :l4', f'val_add reg0 {FIRST_PT}']
    # <부대> <선두 병종> <원래 틀> → reg0 붙일 틀. 국가 영웅·가신의 영주 부대만 바꾼다
    B['nfr_pick'] = ['store_script_param :l0 1', 'store_script_param :l1 2', 'store_script_param :l2 3', 'assign :l9 :l2',
                     *iff('eq nfr_off 0', 'party_slot_eq :l0 0 13', 'gt :l1 0', 'store_faction_of_troop :l3 :l1', 'call_script dfes_of_fac :l3', 'assign :l4 reg0', 'ge :l4 0',
                          'call_script nfr_kind :l1', 'assign :l5 reg0',
                          *tri(['eq :l5 1', 'call_script nfr_hero_pt :l4', 'assign :l9 reg0'],
                               ['eq :l5 2', 'store_random_in_range :l6 0 100', *cfg('vassal', ':l7'), '!ge :l6 :l7', 'store_mul :l9 :l4 4', 'val_add :l9 3', f'val_add :l9 {FIRST_PT}'])),
                     'assign reg0 :l9']
    # 세력 번호 k: 이단자 국가의 야전 영웅 부대(영주 부대가 아님)에 하루 한 번 영웅 보충 틀
    B['nfr_field'] = ['store_script_param_1 :l0',
                      *iff('eq nfr_off 0', f'eq :l0 {HERETIC}', f'call_script dfes_of_fac {D.NATIONS[HERETIC]["fac"]}', 'eq reg0 :l0',
                           'try_for_parties :l1', 'party_get_template_id :l2 :l1', *[f'or:eq :l2 {p}' for p in NF.FIELD_PT[:-1]], f'eq :l2 {NF.FIELD_PT[-1]}',
                           'party_is_active :l1', 'party_get_num_companions :l3 :l1', f'!ge :l3 {NF.FIELD_MAX}',
                           'call_script nfr_hero_pt :l0', 'party_add_template :l1 reg0', 'end_try')]
    return B


NAMES = ['nfr_kind', 'nfr_hero_pt', 'nfr_pick', 'nfr_field']
