"""격리 시험용 시작 메뉴 전용 F09. 임시 세계의 세력·거점·부대가 바뀌므로 배포 금지."""


def probe() -> list[str]:
    """pf_hooks.assemble에 넘길 명령. reg60~69 기대값은 0,1,6,T,0,6,T,T,6,T."""
    own = 'fac_player_supporters_faction'
    target = 'p_town_1'
    foe = 'fac_kingdom_1'
    return [
        'assign omcs_off 0', 'assign oso_off 0', 'assign oso_lv_warhq 1',
        'assign omcs_frozen 0', 'assign freelancer_state 0', 'assign order_stronghold_upgrade_days 0',
        f'assign players_kingdom {own}', f'faction_set_slot {own} 21 0', f'faction_set_slot {own} 11 trp_player',
        'quest_set_slot qst_order_grandmaster 11 6', 'troop_set_slot trp_player 162 trp_dragon_knight',
        'store_faction_of_troop :l80 trp_dragon_knight', 'faction_set_slot :l80 72 7',
        'enable_party p_snake_stronghold', 'party_set_faction p_snake_stronghold :l80',
        'assign oso_c_op_arc 100', 'assign oso_c_op_cav 100', 'assign omcs_c_sg_assault 200',
        # 지도 초기화 시점에 무관하게 근처 적 부대와 다른 공략 후보가 없는 단일 제안 환경.
        'try_for_parties :l81', 'gt :l81 p_parties_end', 'party_is_active :l81',
        f'party_set_faction :l81 {own}', 'end_try',
        'try_for_range :l81 p_town_1 p_village_1', f'party_set_faction :l81 {own}', 'end_try',
        # 방어력은 주둔군뿐 아니라 도시에 붙은 별동대까지 포함한다.
        f'enable_party {target}', f'party_get_num_companions reg85 {target}', 'assign reg86 0',
        'try_for_parties :l81', 'party_is_active :l81', 'party_get_attached_to :l88 :l81',
        f'eq :l88 {target}', 'party_detach :l81', 'val_add reg86 1', 'end_try',
        f'party_clear {target}', f'party_set_slot {target} 54 -1',
        'spawn_around_party p_snake_stronghold pt_omcs_army', 'assign :l82 reg0',
        'party_clear :l82', f'party_set_faction :l82 {own}', 'party_set_slot :l82 900 1',
        'party_add_leader :l82 trp_omcs_cmd_01', 'troop_set_slot trp_omcs_cmd_01 10 :l82',
        'party_add_members :l82 trp_dragon_knight 750', 'troop_set_slot trp_omcs_store_1 100 2',
        'troop_set_slot trp_omcs_store_1 102 4', 'troop_set_slot trp_omcs_store_2 100 :l82',
        'troop_set_slot trp_omcs_store_2 101 1', 'troop_set_slot trp_omcs_store_2 113 0',
        'troop_set_slot trp_omcs_store_3 100 1', 'troop_set_slot trp_omcs_store_3 102 0',
        'troop_set_slot trp_omcs_store_3 106 -1', 'assign omcs_co_sel -1',
        'call_script omcs_council', 'assign :l83 reg0',
        f'party_set_faction {target} {foe}', f'set_relation {own} {foe} -40',
        'call_script omcs_council', 'assign :l84 reg0',
        # 게임 시작 전 표본에서 제안이 없을 때 원인을 좁힌다. 실제 회의 결과 이후에만 조회한다.
        'assign reg70 reg1', 'call_script omcs_army_ok 0', 'assign reg71 reg0',
        'assign reg72 :l82', 'assign reg73 -1', 'assign reg74 -1', 'assign reg75 0', 'assign reg82 0',
        'try_begin', 'gt :l82 0', 'party_is_active :l82', 'party_get_template_id reg73 :l82',
        'party_get_num_companions reg82 :l82', 'party_get_num_companion_stacks :l88 :l82',
        'gt :l88 0', 'party_stack_get_troop_id reg74 :l82 0',
        'call_script omcs_ai_power 0 :l82', 'assign reg75 reg0', 'end_try',
        'call_script omcs_mode', 'assign reg76 reg0', f'store_faction_of_party reg77 {target}',
        'store_relation reg78 reg1 reg77', f'call_script omcs_sg_def {target}', 'assign reg79 reg0',
        'assign reg87 reg1',
        f'call_script omcs_sg_who {target} {own}', 'assign reg80 reg0',
        'troop_get_slot reg81 trp_omcs_store_2 125', 'troop_get_slot reg83 trp_omcs_store_1 102',
        'call_script omcs_avail', 'assign reg84 reg0',
        'troop_get_slot :l85 trp_omcs_store_3 2690', 'troop_get_slot :l86 trp_omcs_store_3 2691',
        'assign :l87 -1', 'try_begin', 'eq :l84 1', 'eq :l85 6', f'eq :l86 {target}',
        'call_script omcs_gr_order 0 :l85 :l86 0', 'assign :l87 reg0', 'end_try',
        'assign reg60 :l83', 'assign reg61 :l84', 'assign reg62 :l85', 'assign reg63 :l86',
        'assign reg64 :l87', 'troop_get_slot reg65 trp_omcs_store_3 103',
        'troop_get_slot reg66 trp_omcs_store_3 104', f'assign reg67 {target}',
        'troop_get_slot reg68 trp_omcs_store_2 109', 'troop_get_slot reg69 trp_omcs_store_2 110',
    ]
