"""DFES 스크립트: 원본 스크립트가 부르는 것."""
from dfes_dsl import *  # noqa: F401,F403


def scripts():
    B = {}
    # ---- 원본 훅
    # 자동 전투에서 거점이 함락된 직후 <이긴 부대> <거점>
    B['dfes_capture'] = ['store_script_param :l0 1', 'store_script_param :l1 2', *iff('eq dfes_on 1', f'is_between :l1 {P0} {P1}', 'call_script dfes_of_party :l0', 'assign :l2 reg0', 'ge :l2 0', *base(':l2', ':l3'), *get(':l4', ':l3', STATE), f'eq :l4 {NEUTRAL}',
                         'call_script dfes_alive :l2', 'gt reg0 0', 'call_script dfes_found :l2 :l0 :l1')]
    # unique_hero_can_spawn 끝 <병종>: 영주이거나, 쇠퇴·멸망했거나, 부대가 있으면 reg34 = 0
    B['dfes_spawn_ok'] = ['store_script_param_1 :l0', 'assign :l1 reg34', 'assign :l2 reg0', 'assign :l3 reg1', 'call_script dfes_of_hero :l0', 'assign :l4 reg0',
                          *iff('ge :l4 0', *base(':l4', ':l5'), *get(':l6', ':l5', STATE), *tri(['troop_slot_eq :l0 2 2', 'assign :l1 0'], [f'ge :l6 {DECLINE}', 'assign :l1 0'],
                               ['troop_get_slot :l7 :l0 10', *alive_party(':l7'), 'party_get_num_companion_stacks :l8 :l7', 'gt :l8 0', 'party_stack_get_troop_id :l9 :l7 0', 'eq :l9 :l0', 'assign :l1 0'])), 'assign reg0 :l2', 'assign reg1 :l3', 'assign reg34 :l1']
    # 처형·은퇴 <병종>
    B['dfes_dead'] = ['store_script_param_1 :l0', 'call_script dfes_of_hero :l0', 'assign :l1 reg0', *iff('ge :l1 0', 'ge dfes_ver 1', *iff('troop_slot_eq :l0 2 2', 'call_script dfes_dismiss :l0 0'), 'troop_set_slot :l0 10 -1', 'call_script dfes_step :l1')]
    # 알림 팝업을 띄울지 <메뉴> <세력> <세력>: DFES 국가가 낀 휴전 만료·명분 만료·전쟁·평화는 플레이어 왕국의 일일 때만. 결과 dfes_mute(레지스터를 건드리지 않는다)
    B['dfes_notice'] = ['store_script_param :l0 1', 'store_script_param :l1 2', 'store_script_param :l2 3', 'assign dfes_mute 0',
                        *iff(*[f'or:eq :l0 menu_notification_{m}' for m in ('truce_expired', 'casus_belli_expired', 'war_declared')], 'eq :l0 menu_notification_peace_declared', '!eq :l1 players_kingdom', '!eq :l2 players_kingdom',
                             'assign :l3 0', *[x for v in (':l1', ':l2') for x in iff(f'is_between {v} fac_rebel_peasants fac_dragon_knights', f'faction_slot_eq {v} {FAC_ON} 1', 'assign :l3 1')], 'eq :l3 1', 'assign dfes_mute 1')]
    return B
