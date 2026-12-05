"""DFES 스크립트: 중립 영웅의 공격과 출현."""
from dfes_dsl import *  # noqa: F401,F403
import dfes_data as D


def scripts():
    B = {}
    # ---- 공격 목표 고르기 <k>. 병력 비교 → reg0 1 이길 만함
    B['dfes_strong'] = ['store_script_param :l0 1', 'store_script_param :l1 2', 'call_script party_calculate_strength :l0 0', 'assign :l2 reg0', 'party_collect_attachments_to_party :l1 p_garrison_plus_lords', 'call_script party_calculate_strength p_garrison_plus_lords 0', 'assign :l3 reg0',
                        'val_div :l2 100', 'val_div :l3 100', 'val_mul :l2 100', 'val_mul :l3 dfes_ratio', 'assign :l4 0', *iff('gt :l2 :l3', 'assign :l4 1'), 'assign reg0 :l4']
    B['dfes_aim'] = ['store_script_param_1 :l0', *base(':l0', ':l3'), *get(':l4', ':l3', STATE), *get(':l5', ':l3', NH), 'store_current_day :l6',
                     *iff(f'eq :l4 {NEUTRAL}', 'ge :l6 dfes_day', *loop(':l7', 0, ':l5', *arr(':l8', ':l3', TGT, ':l7'), 'eq :l8 0', 'store_random_in_range :l9 0 100', '!ge :l9 dfes_chance', 'call_script dfes_hero_party :l0 :l7', 'assign :l10 reg0', *alive_party(':l10'),
                           'party_get_battle_opponent :l11 :l10', '!ge :l11 0', 'assign :l19 0', *loop(':l15', P0, P1, 'party_slot_eq :l15 54 :l10', 'assign :l19 1'), 'eq :l19 0', 'store_faction_of_party :l12 :l10', 'assign :l13 -1', 'assign :l14 80',
                           *loop(':l15', P0, P1, 'party_slot_eq :l15 54 -1', 'store_faction_of_party :l16 :l15', 'store_relation :l17 :l12 :l16', '!ge :l17 0', 'store_distance_to_party_from_party :l18 :l15 :l10', '!ge :l18 :l14', 'call_script dfes_safe :l15', 'eq reg0 0', 'call_script dfes_strong :l10 :l15', 'eq reg0 1', 'assign :l14 :l18', 'assign :l13 :l15'),
                           'gt :l13 0', *arrput(':l3', TGT, ':l7', ':l13'), *arrput(':l3', TIME, ':l7', ':l6')))]
    # 목표로 움직이고, 닿으면 포위 <k>
    B['dfes_drive'] = ['store_script_param_1 :l0', *base(':l0', ':l3'), *get(':l4', ':l3', STATE), *get(':l5', ':l3', NH), 'store_current_day :l6',
                       *loop(':l7', 0, ':l5', *arr(':l8', ':l3', TGT, ':l7'), 'gt :l8 0', 'call_script dfes_hero_party :l0 :l7', 'assign :l10 reg0', 'assign :l11 1',
                             *tri([f'!eq :l4 {NEUTRAL}', 'assign :l11 0'], ['eq dfes_on 0'], ['!gt :l10 0', 'assign :l11 0'], ['party_is_active :l10', *arr(':l12', ':l3', TIME, ':l7'), 'val_add :l12 15', '!gt :l6 :l12',
                                  'store_faction_of_party :l13 :l10', 'store_faction_of_party :l14 :l8', 'store_relation :l15 :l13 :l14', '!ge :l15 0', 'party_get_slot :l16 :l8 54', 'or:eq :l16 -1', 'eq :l16 :l10', 'assign :l11 2']),
                             *tri(['eq :l11 2', 'party_get_battle_opponent :l17 :l10', '!ge :l17 0', 'party_get_slot :l16 :l8 54', '!eq :l16 :l10', 'store_distance_to_party_from_party :l18 :l10 :l8',
                                   *tri(['gt :l18 4', 'party_set_ai_behavior :l10 1', 'party_set_ai_object :l10 :l8', 'party_set_ai_initiative :l10 0', 'party_set_flags :l10 65536 0'],
                                        ['call_script dfes_strong :l10 :l8', 'eq reg0 1', 'party_set_ai_behavior :l10 4', 'party_set_ai_object :l10 :l8', 'party_set_ai_initiative :l10 0', 'party_set_slot :l8 54 :l10', 'call_script village_set_state :l8 5',
                                         'str_store_party_name_link 1 :l10', 'str_store_party_name_link 2 :l8', news('n_siege'), *iff('store_faction_of_party :l14 :l8', f'or:party_slot_eq :l8 7 trp_player', f'eq :l14 {PSF}', 'call_script add_notification_menu menu_notification_center_under_siege_special :l8 :l10')],
                                        [*arrput(':l3', TGT, ':l7', 0), 'party_set_ai_behavior :l10 2', 'party_set_ai_initiative :l10 100'])],
                                  ['!eq :l11 2', *arrput(':l3', TGT, ':l7', 0), *iff(*alive_party(':l10'), f'eq :l4 {NEUTRAL}', *iff('party_slot_eq :l8 54 :l10', 'call_script lift_siege :l8 1'), 'party_set_ai_behavior :l10 2', 'party_set_ai_initiative :l10 100')]))]
    # ---- 영웅 출현: 지도에 없는 생존 영웅(중립 세력) 가운데 하나를 원본 출현 자리에
    spots = [y for n in NATIONS for t, p in n['heroes'] for y in ('try_begin', f'eq :l8 {p}', f'assign :l12 {D.SPOTS[p][0]}', f'assign :l13 {D.SPOTS[p][1]}', 'end_try')]
    can = ['assign :l10 0', *tri(['eq :l6 1', *arr(':l9', ':l3', KILL, ':l5'), 'store_num_parties_destroyed_by_player :l11 :l8', '!gt :l11 :l9', 'store_num_parties_of_template :l11 :l8', '!gt :l11 0', 'assign :l10 1'],
                                 # 플레이어 부대나 성·도시 감옥에 포로로 있는 영웅은 뺀다(최종 검수 DFES-C02): 재중립화 때 슬롯 8이 -1이 되어도 지도에 또 나오지 않게
                                 ['eq :l6 0', 'call_script dfes_hero_party :l0 :l5', 'eq reg0 -1', '!troop_slot_ge :l7 8 1', 'call_script dfes_cell :l7', '!ge reg0 0',
                                  'call_script unique_hero_can_spawn :l7 :l8', 'eq reg34 1', 'assign :l10 1'])]
    each = lambda *body: loop(':l0', 0, D.N, *base(':l0', ':l3'), *get(':l4', ':l3', STATE), f'eq :l4 {NEUTRAL}', *get(':l14', ':l3', NH), *get(':l6', ':l3', FIELD),  # noqa: E731
                              *loop(':l5', 0, ':l14', *arr(':l7', ':l3', H, ':l5'), *arr(':l8', ':l3', PT, ':l5'), *can, 'eq :l10 1', *body))
    B['dfes_appear_one'] = ['assign :l1 0', *each('val_add :l1 1'),
                            *iff('gt :l1 0', 'store_random_in_range :l2 0 :l1', *each(*iff('eq :l2 0', 'assign :l12 p_town_1', 'assign :l13 18', *spots, 'store_random_in_range :l15 0 :l13', 'val_add :l15 :l12', 'set_spawn_radius 4', 'spawn_around_party :l15 :l8', 'assign :l16 reg0',
                                 'party_template_set_slot :l8 7 :l16', 'str_store_troop_name_link 1 :l7', *get(':l17', ':l3', FAC), 'str_store_faction_name_link 2 :l17', news('n_appear')), 'val_sub :l2 1'))]
    return B
