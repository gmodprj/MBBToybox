"""DFES 스크립트: 국가의 힘(docs/dfes/DFES_04_POWER_REVIEW.md)."""
from dfes_dsl import *  # noqa: F401,F403
import dfes_data as D


def scripts():
    B = {}
    # 세력 → reg0 국가(위기 제외)의 번호, 아니면 -1
    B['dfes_of_fac'] = ['store_script_param_1 :l0', 'assign :l1 -1', *iff('is_between :l0 fac_rebel_peasants fac_dragon_knights', f'faction_slot_eq :l0 {FAC_ON} 1',
                        *loop(':l2', 0, D.N, *base(':l2', ':l3'), *get(':l4', ':l3', FAC), 'eq :l4 :l0', *get(':l5', ':l3', STATE), f'eq :l5 {NATION}', 'assign :l1 :l2')), 'assign reg0 :l1']
    # 거점 → reg0 1: 건국 유예 중인 하나뿐인 거점
    B['dfes_safe'] = ['store_script_param_1 :l0', 'assign :l1 0', *iff('gt dfes_grace 0', f'is_between :l0 {P0} {P1}', 'store_faction_of_party :l2 :l0', 'call_script dfes_of_fac :l2', 'assign :l3 reg0', 'ge :l3 0', *base(':l3', ':l4'),
                      'call_script dfes_terr :l3', 'eq reg0 1', *get(':l5', ':l4', FDAY), 'val_add :l5 dfes_grace', 'store_current_day :l6', '!ge :l6 :l5', 'assign :l1 1'), 'assign reg0 :l1']
    # 세력 → reg0 1: 거점이 얼마 남지 않은 왕국
    B['dfes_spare'] = ['store_script_param_1 :l0', 'assign :l1 0', *iff('is_between :l0 fac_kingdom_1 fac_kingdoms_end', 'assign :l2 0', *loop(':l3', P0, P1, 'store_faction_of_party :l4 :l3', 'eq :l4 :l0', 'val_add :l2 1'), f'!gt :l2 {D.SPARE}', 'assign :l1 1'), 'assign reg0 :l1']
    # 국가 k의 군대 <k> <원수 부대>: 30 거리 안 영주 부대의 전력 합 → reg0
    B['dfes_army'] = ['store_script_param :l0 1', 'store_script_param :l1 2', *base(':l0', ':l3'), *get(':l4', ':l3', FAC), 'assign :l2 0',
                      *[x for a, b in LORDS for x in loop(':l5', a, b, 'troop_slot_eq :l5 2 2', '!troop_slot_ge :l5 8 0', 'store_faction_of_troop :l6 :l5', 'eq :l6 :l4', 'troop_get_slot :l7 :l5 10', *alive_party(':l7'),
                                                          'store_distance_to_party_from_party :l8 :l7 :l1', '!ge :l8 30', 'call_script party_calculate_strength :l7 0', 'val_add :l2 reg0')], 'assign reg0 :l2']
    # 군대와 거점 수비의 비 <전력> <거점> → reg0 %
    B['dfes_odds'] = ['store_script_param :l0 1', 'store_script_param :l1 2', 'party_collect_attachments_to_party :l1 p_garrison_plus_lords', 'call_script party_calculate_strength p_garrison_plus_lords 0', 'assign :l2 reg0',
                      'val_div :l2 100', 'val_max :l2 1', 'val_div :l0 :l2', 'assign reg0 :l0']
    # 세력 AI의 결정을 고친다 <세력> <명령> <대상> → reg0, reg1
    since = lambda r, f: [f'store_current_hours {r}', f'faction_get_slot :l30 :l0 {f}', f'val_sub {r} :l30']  # noqa: E731
    B['dfes_order'] = ['store_script_param :l0 1', 'store_script_param :l1 2', 'store_script_param :l2 3',
                       *iff('eq dfes_on 1', 'call_script dfes_of_fac :l0', 'assign :l3 reg0', 'ge :l3 0', 'faction_get_slot :l5 :l0 8', 'gt :l5 0', 'troop_slot_eq :l5 2 2', '!troop_slot_ge :l5 8 0', 'troop_get_slot :l6 :l5 10', *alive_party(':l6'),
                            'call_script dfes_terr :l3', 'assign :l7 reg0', 'assign :l8 -1',
                            # 하나뿐인 거점이 포위되면 모두 돌아온다
                            *iff('eq :l7 1', *loop(':l9', P0, P1, 'store_faction_of_party :l10 :l9', 'eq :l10 :l0', 'party_get_slot :l11 :l9 54', *any_party(':l11'), 'assign :l8 :l9')),
                            *tri(['ge :l8 0', 'assign :l1 5', 'assign :l2 :l8'],
                                 ['gt dfes_push 0', f'!ge :l7 {D.MAXC}', 'is_between :l1 0 4', '!eq :l1 2', '!party_slot_eq :l6 4 14', *since(':l12', 96), '!ge :l12 360', 'call_script dfes_army :l3 :l6', 'assign :l13 reg0', 'assign :l14 -1',
                                  'faction_get_slot :l15 :l0 4', 'faction_get_slot :l16 :l0 5', 'assign :l17 80',
                                  # 하던 공격은 전력이 크게 밀리지 않으면 잇는다
                                  *iff('eq :l15 2', f'is_between :l16 {P0} {P1}', 'store_faction_of_party :l18 :l16', 'store_relation :l19 :l0 :l18', '!ge :l19 0', 'party_get_slot :l20 :l16 54', 'assign :l21 1',
                                       *iff(*any_party(':l20'), 'store_faction_of_party :l22 :l20', '!eq :l22 :l0', 'assign :l21 0'), 'eq :l21 1', 'call_script dfes_spare :l18', 'eq reg0 0', 'call_script dfes_odds :l13 :l16', 'store_mul :l25 dfes_push 2', 'val_div :l25 3', 'ge reg0 :l25', 'assign :l14 :l16'),
                                  *iff('eq :l14 -1', *loop(':l9', P0, P1, 'party_slot_eq :l9 54 -1', 'store_faction_of_party :l18 :l9', 'store_relation :l19 :l0 :l18', '!ge :l19 0', 'store_distance_to_party_from_party :l20 :l9 :l6', '!ge :l20 :l17',
                                                           'call_script dfes_safe :l9', 'eq reg0 0', 'call_script dfes_spare :l18', 'eq reg0 0', 'call_script dfes_odds :l13 :l9', 'ge reg0 dfes_push', 'assign :l17 :l20', 'assign :l14 :l9')),
                                  *tri(['gt :l14 0', 'assign :l1 2', 'assign :l2 :l14'],
                                       # 칠 곳이 없으면 하루 쉰 뒤 모은다
                                       ['eq :l1 0', 'eq :l15 0', *since(':l12', 97), 'ge :l12 24', *at_war(':l0', ':l21'), 'eq :l21 1', 'assign :l1 1', 'assign :l2 -1'])])),
                       'assign reg0 :l1', 'assign reg1 :l2']
    # 포위군의 돌격 판정 <세력> <원본 비율> <거점> → reg0 1: 물러나지 않고 돌격한다
    B['dfes_assault'] = ['store_script_param :l0 1', 'store_script_param :l1 2', 'store_script_param :l2 3', 'assign :l3 0',
                         *iff('eq dfes_on 1', 'gt dfes_push 0', 'call_script dfes_of_fac :l0', 'ge reg0 0',
                              # 원본이 깎은 3/4과 성 1.3·도시 1.5를 되돌린다
                              'val_mul :l1 4', 'val_div :l1 3', *tri([f'is_between :l2 {P0} p_castle_1', 'val_mul :l1 15'], ['val_mul :l1 13']), 'val_div :l1 10', 'store_mul :l4 dfes_push 2', 'val_div :l4 3', 'ge :l1 :l4', 'assign :l3 1'), 'assign reg0 :l3']
    # 강화 금지 <세력> <세력> → reg0 1: 건국 때 빼앗은 상대와 아직 싸운다
    ban = lambda a, b: iff(f'call_script dfes_of_fac {a}', 'assign :l3 reg0', 'ge :l3 0', *base(':l3', ':l4'), *get(':l5', ':l4', ROB), f'eq :l5 {b}', *get(':l6', ':l4', FDAY), 'val_add :l6 dfes_peace', 'store_current_day :l7', '!ge :l7 :l6', 'assign :l2 1')  # noqa: E731
    B['dfes_nopeace'] = ['store_script_param :l0 1', 'store_script_param :l1 2', 'assign :l2 0', *iff('gt dfes_peace 0', f'!eq :l0 {PSF}', f'!eq :l1 {PSF}', 'store_relation :l8 :l0 :l1', '!ge :l8 0', *ban(':l0', ':l1'), *ban(':l1', ':l0')), 'assign reg0 :l2']
    # 하루: 전쟁이 오래 없으면 가장 가까운 나라에 선전포고 <k>
    B['dfes_declare'] = ['store_script_param_1 :l0', *base(':l0', ':l3'), *get(':l4', ':l3', STATE), *get(':l5', ':l3', FAC),
                         *iff('gt dfes_war 0', f'eq :l4 {NATION}', *at_war(':l5', ':l6'),
                              *tri(['eq :l6 1', *put(':l3', D.CALM, 0)],
                                   [*get(':l10', ':l3', D.CALM), 'val_add :l10 1', *put(':l3', D.CALM, ':l10'), 'ge :l10 dfes_war', 'call_script dfes_terr :l0', f'!ge reg0 {D.MAXC}', 'assign :l11 -1', 'assign :l12 80',
                                    *loop(':l13', P0, P1, 'store_faction_of_party :l14 :l13', '!eq :l14 :l5', f'!eq :l14 {PSF}', '!eq :l14 players_kingdom', *realm(':l14', ':l8'), 'eq :l8 1', 'faction_slot_eq :l14 21 0', 'call_script dfes_safe :l13', 'eq reg0 0', 'call_script dfes_spare :l14', 'eq reg0 0',
                                          'call_script diplomacy_faction_get_diplomatic_status_with_faction :l5 :l14', '!ge reg0 1',
                                          *loop(':l15', P0, P1, 'store_faction_of_party :l16 :l15', 'eq :l16 :l5', 'store_distance_to_party_from_party :l17 :l15 :l13', '!ge :l17 :l12', 'assign :l12 :l17', 'assign :l11 :l14')),
                                    'gt :l11 0', *put(':l3', D.CALM, 0), 'call_script diplomacy_start_war_between_kingdoms :l5 :l11 1']))]
    # 하루: 국가의 부대·주둔군 보충과 사로잡힌 영주의 탈출 <k>
    B['dfes_mend'] = ['store_script_param_1 :l0', *base(':l0', ':l3'), *get(':l4', ':l3', STATE), *get(':l5', ':l3', FAC),
                      *iff(*get(':l12', ':l3', D.HEAL), 'gt :l12 0', f'eq :l4 {NATION}',
                           *[x for a, b in LORDS for x in loop(':l6', a, b, 'troop_slot_eq :l6 2 2', 'store_faction_of_troop :l7 :l6', 'eq :l7 :l5',
                             *tri(['troop_get_slot :l8 :l6 8', 'gt :l8 0', *players_cell(':l8', ':l13'), 'eq :l13 0', 'store_random_in_range :l9 0 100', f'!ge :l9 {D.ESCAPE}', *release(':l6')],
                                  ['troop_slot_eq :l6 8 -1', 'troop_get_slot :l8 :l6 10', *alive_party(':l8'), 'party_get_battle_opponent :l9 :l8', '!ge :l9 0',
                                   *loop(':l10', 0, ':l12', 'call_script party_get_ideal_size :l8', 'party_get_num_companions :l11 :l8', '!ge :l11 reg0', 'call_script cf_reinforce_party :l8')]))],
                           *loop(':l6', P0, P1, 'store_faction_of_party :l7 :l6', 'eq :l7 :l5', 'party_slot_eq :l6 54 -1', f'assign :l8 {D.FULL_CASTLE}', *iff('!ge :l6 p_castle_1', f'assign :l8 {D.FULL_TOWN}'),
                                 *loop(':l10', 0, ':l12', 'party_get_num_companions :l11 :l6', '!ge :l11 :l8', 'call_script cf_reinforce_party :l6')))]
    # 적정 인원 <부대> <원본 값> → reg0
    B['dfes_size_of'] = ['store_script_param :l0 1', 'store_script_param :l1 2', *iff('gt dfes_size 0', 'party_slot_eq :l0 0 13', 'store_faction_of_party :l2 :l0', 'is_between :l2 fac_rebel_peasants fac_dragon_knights', f'faction_slot_eq :l2 {FAC_ON} 1',
                                                                                     'val_mul :l1 dfes_size', 'val_div :l1 100'), 'assign reg0 :l1']
    # 내보내기 시작하는 인원 <영주> <원본 값> → reg0: 영웅의 점령군은 처음 인원까지 줄이지 않는다
    B['dfes_keep_men'] = ['store_script_param :l0 1', 'store_script_param :l1 2', *iff('gt dfes_size 100', 'troop_slot_eq :l0 2 2', 'is_between :l0 trp_hero_burilgi trp_omen_seeker',
                                                                                      *[y for n in NATIONS if not n.get('field') for t, p in n['heroes'] for y in iff(f'eq :l0 {t}', f'val_max :l1 {D.MEN[p]}')]), 'assign reg0 :l1']
    return B
