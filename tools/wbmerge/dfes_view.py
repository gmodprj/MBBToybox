"""DFES 스크립트: 화면이 읽는 조회(값을 바꾸지 않는다)."""
from dfes_dsl import *  # noqa: F401,F403
import dfes_data as D

DEAD, WAIT, ACTIVE, PRISON, IDLE, NOLORD = range(6)      # 사망, 출현 대기, 활동, 포로, 부대 없음(재편 중), 미임명


def scripts():
    B = {}
    # reg1~reg5 국가·위기·쇠퇴·멸망·중립의 수, reg6 전쟁 중인 국가 수, reg7 다음 영웅 출현까지 날수(0 = 간격 설정 없음, -1 = 기능 꺼짐)
    B['dfes_census'] = ['assign :l9 0', *[f'assign :l{i} 0' for i in range(1, 6)],
                        *loop(':l0', 0, D.N, *base(':l0', ':l10'), *get(':l11', ':l10', STATE), *get(':l12', ':l10', FAC),
                              *[x for i, r in ((NATION, 1), (CRISIS, 2), (DECLINE, 3), (EXTINCT, 4), (NEUTRAL, 5)) for x in iff(f'eq :l11 {i}', f'val_add :l{r} 1')],
                              f'is_between :l11 {NATION} {DECLINE}', *at_war(':l12', ':l13'), 'eq :l13 1', 'val_add :l9 1'),
                        'assign :l14 -1', *iff('eq dfes_on 1', 'assign :l14 0', 'gt dfes_appear 0', 'store_mul :l15 dfes_appear 24', 'store_mod :l16 dfes_cnt :l15', 'store_sub :l14 :l15 :l16', 'val_add :l14 23', 'val_div :l14 24'),
                        *[f'assign reg{i} :l{i}' for i in range(1, 6)], 'assign reg6 :l9', 'assign reg7 :l14']
    # 영웅·가신의 처지 <k> <순번: 영웅 0~, 가신은 영웅 수 뒤로 4명> → reg0 처지(위의 번호), reg1 병종, reg2 가진 거점 수. s1 이름, s2 갇힌 곳(포로일 때)
    B['dfes_fate'] = ['store_script_param :l0 1', 'store_script_param :l1 2', *base(':l0', ':l2'), *get(':l3', ':l2', NH), *get(':l4', ':l2', FIELD), f'assign :l5 {IDLE}', 'assign :l7 0',
                      *tri(['!ge :l1 :l3', *arr(':l6', ':l2', H, ':l1'), *arr(':l8', ':l2', PT, ':l1'),
                            *tri(['eq :l4 1', *arr(':l9', ':l2', KILL, ':l1'), 'store_num_parties_destroyed_by_player :l10 :l8', 'gt :l10 :l9', f'assign :l5 {DEAD}'],
                                 ['eq :l4 0', '!party_template_slot_eq :l8 6 0', f'assign :l5 {DEAD}'],
                                 ['call_script dfes_cell :l6', 'ge reg0 0', f'assign :l5 {PRISON}', 'assign :l7 reg0'],
                                 ['troop_slot_eq :l6 2 2', 'troop_slot_ge :l6 8 1', f'assign :l5 {PRISON}', 'troop_get_slot :l7 :l6 8'],
                                 ['call_script dfes_hero_party :l0 :l1', 'gt reg0 0', f'assign :l5 {ACTIVE}'],
                                 ['!troop_slot_eq :l6 2 2', f'assign :l5 {WAIT}'])],
                           [*get(':l6', ':l2', V), 'val_add :l6 :l1', 'val_sub :l6 :l3',
                            *tri(['!troop_slot_eq :l6 2 2', f'assign :l5 {NOLORD}'],
                                 ['call_script dfes_cell :l6', 'ge reg0 0', f'assign :l5 {PRISON}', 'assign :l7 reg0'],
                                 ['troop_slot_ge :l6 8 1', f'assign :l5 {PRISON}', 'troop_get_slot :l7 :l6 8'],
                                 ['troop_get_slot :l8 :l6 10', *alive_party(':l8'), f'assign :l5 {ACTIVE}'])]),
                      'assign :l11 0', *loop(':l12', P0, P1, 'party_slot_eq :l12 7 :l6', 'val_add :l11 1'),
                      'str_store_troop_name 1 :l6', *iff(f'eq :l5 {PRISON}', 'str_store_party_name 2 :l7'), 'assign reg0 :l5', 'assign reg1 :l6', 'assign reg2 :l11']
    # 전쟁 중인 나라 <k> → reg0 수, s10~s12 처음 세 나라의 이름
    B['dfes_wars'] = ['store_script_param_1 :l0', *base(':l0', ':l1'), *get(':l2', ':l1', FAC), *get(':l3', ':l1', STATE), 'assign :l4 0',
                      *iff(f'is_between :l3 {NATION} {DECLINE}', *loop(':l5', PSF, 'fac_dragon_knights', '!eq :l5 :l2', *realm(':l5', ':l6'), 'eq :l6 1', 'faction_slot_eq :l5 21 0', 'store_relation :l7 :l2 :l5', '!ge :l7 0',
                           *[x for i in range(3) for x in iff(f'eq :l4 {i}', f'str_store_faction_name {10 + i} :l5')], 'val_add :l4 1')), 'assign reg0 :l4']
    # 지금 노리는 거점 <k> → reg0(-1 없음). 국가는 세력 AI의 공격 목표, 중립은 영웅 부대의 목표
    B['dfes_goal'] = ['store_script_param_1 :l0', *base(':l0', ':l1'), *get(':l2', ':l1', FAC), *get(':l3', ':l1', STATE), 'assign :l4 -1',
                      *tri([f'eq :l3 {NATION}', *iff('faction_slot_eq :l2 4 2', 'faction_get_slot :l5 :l2 5', 'gt :l5 0', 'assign :l4 :l5')],
                           [f'eq :l3 {NEUTRAL}', *loop(':l6', 0, 3, *arr(':l5', ':l1', TGT, ':l6'), 'eq :l4 -1', 'gt :l5 0', 'assign :l4 :l5')]), 'assign reg0 :l4']
    return B
