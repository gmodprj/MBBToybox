"""DFES 스크립트: 조회, 영주 신분, 건국·재중립·멸망, 상태 판정, 1시간 순환."""
from dfes_dsl import *  # noqa: F401,F403
import dfes_data as D

# 부대 틀의 세력이 국가 세력과 다른 영웅 부대(틀 → 틀의 세력). 건국 때 국가 세력이 된 부대를 재중립화 때 되돌린다(최종 검수 DFES-C01).
# 입력 party_templates.txt와 맞는지는 test_dfes.py가 본다
TEMPLATE_FAC = {'pt_barclay_rufio': 'fac_outlaws'}


def scripts(banner0):
    B = {}
    # ---- 표와 초깃값. game_start와 세이브를 열 때
    ld = []
    for k, n in enumerate(NATIONS):
        b = D.BASE + W * k
        ld += [f'troop_set_slot {S} {b + FAC} {n["fac"]}', f'troop_set_slot {S} {b + NH} {len(n["heroes"])}', f'troop_set_slot {S} {b + V} {VASSALS[k * N_VAS]}', f'troop_set_slot {S} {b + FIELD} {int(bool(n.get("field")))}']
        ld += [f'troop_set_slot {S} {b + D.KIN_AT + j} {x}' for j, x in enumerate(D.KIN[k])]
        for i, (t, p) in enumerate(n['heroes']):
            ld += [f'troop_set_slot {S} {b + H + i} {t}', f'troop_set_slot {S} {b + PT + i} {p}']
    first = []
    for k, n in enumerate(NATIONS):
        b = D.BASE + W * k
        if n.get('field'):
            for i, (t, p) in enumerate(n['heroes']):
                first += [f'store_num_parties_destroyed_by_player :l1 {p}', f'troop_set_slot {S} {b + KILL + i} :l1']
    first += loop(':l1', VASSALS[0], S, *[f'troop_set_slot :l1 {s} -1' for s in (8, 10, 12, 30, 31, 32, 33, 34, 38, 154)], 'troop_set_slot :l1 2 0', 'troop_set_note_available :l1 0')
    B['dfes_load'] = ld + iff('!ge dfes_ver 1', 'assign dfes_ver 1', 'assign dfes_on 0', *[f'assign dfes_{k} {d}' for k, d, *_ in CONF], *first) + iff('!ge dfes_ver 2', 'assign dfes_ver 2', f'assign dfes_appear {D.APPEAR[1]}')
    B['dfes_load'] += iff('!ge dfes_ver 3', 'assign dfes_ver 3', *[f'assign dfes_{k} {d}' for k, d, *_ in D.POWER], *[x for a, b in LORDS for x in loop(':l1', a, b, 'troop_slot_eq :l1 2 2', *bold(':l1'))], 'call_script dfes_heal_all')
    # ---- 조회
    B['dfes_alive'] = ['store_script_param_1 :l0', *base(':l0', ':l1'), *get(':l2', ':l1', NH), *get(':l3', ':l1', FIELD), 'assign :l4 0',
                       *loop(':l5', 0, ':l2', *arr(':l6', ':l1', PT, ':l5'),
                             *tri(['eq :l3 1', *arr(':l7', ':l1', KILL, ':l5'), 'store_num_parties_destroyed_by_player :l8 :l6', '!gt :l8 :l7', 'val_add :l4 1'],
                                  ['eq :l3 0', 'party_template_slot_eq :l6 6 0', 'val_add :l4 1'])), 'assign reg0 :l4']
    B['dfes_terr'] = ['store_script_param_1 :l0', *base(':l0', ':l1'), *get(':l2', ':l1', FAC), 'assign :l3 0',
                      *loop(':l4', P0, P1, 'store_faction_of_party :l5 :l4', 'eq :l5 :l2', 'val_add :l3 1'), 'assign reg0 :l3']
    # 병종 → reg0 세력(-1), reg1 영웅 순번
    B['dfes_of_hero'] = ['store_script_param_1 :l0', 'assign :l1 -1', 'assign :l2 -1',
                         *loop(':l3', 0, D.N, *base(':l3', ':l4'), *get(':l5', ':l4', NH), *loop(':l6', 0, ':l5', *arr(':l7', ':l4', H, ':l6'), 'eq :l7 :l0', 'assign :l1 :l3', 'assign :l2 :l6')), 'assign reg0 :l1', 'assign reg1 :l2']
    # 파티 → reg0 세력(-1): 영웅의 틀이거나 선두가 영웅
    B['dfes_of_party'] = ['store_script_param_1 :l0', 'assign :l1 -1', *iff(*alive_party(':l0'), 'party_get_template_id :l2 :l0', 'assign :l3 -1', *iff('party_get_num_companion_stacks :l4 :l0', 'gt :l4 0', 'party_stack_get_troop_id :l3 :l0 0'),
                          *loop(':l5', 0, D.N, *base(':l5', ':l6'), *get(':l7', ':l6', NH), *loop(':l8', 0, ':l7', *arr(':l9', ':l6', H, ':l8'), *arr(':l10', ':l6', PT, ':l8'), 'or:eq :l9 :l3', 'eq :l10 :l2', 'assign :l1 :l5'))), 'assign reg0 :l1']
    # 세력 k의 영웅 i의 부대 → reg0(-1)
    B['dfes_hero_party'] = ['store_script_param :l0 1', 'store_script_param :l1 2', *base(':l0', ':l2'), *arr(':l3', ':l2', H, ':l1'), *arr(':l4', ':l2', PT, ':l1'), 'assign :l5 -1',
                            *iff('troop_get_slot :l6 :l3 10', *alive_party(':l6'), 'party_get_num_companion_stacks :l7 :l6', 'gt :l7 0', 'party_stack_get_troop_id :l8 :l6 0', 'eq :l8 :l3', 'assign :l5 :l6'),
                            *iff('eq :l5 -1', 'try_for_parties :l9', 'gt :l9 p_spawn_points_end', 'party_is_active :l9', 'party_get_template_id :l10 :l9', 'eq :l10 :l4', 'party_count_members_of_type :l11 :l9 :l3', 'gt :l11 0', 'assign :l5 :l9', 'end_try'), 'assign reg0 :l5']
    # ---- 영주 신분 <병종> <세력 k> <부대(-1 없음)>
    # 원본의 포로 칸(병종 슬롯 8 = 잡은 부대. game_event_simulate_battle이 적고 remove_troop_from_prison이 -1로 한다)을 지우기 전에 :l10에 읽어 둔다(수정 지시서 5 DFES-C04)
    B['dfes_appoint'] = ['store_script_param :l0 1', 'store_script_param :l1 2', 'store_script_param :l2 3', 'troop_get_slot :l10 :l0 8', *base(':l1', ':l3'), *get(':l4', ':l3', FAC), 'troop_set_faction :l0 :l4',
                         'troop_set_slot :l0 2 2', 'troop_set_slot :l0 14 :l4', *[f'troop_set_slot :l0 {s} -1' for s in (8, 10, 12, 30, 31, 32, 33, 34, 38, 154)], 'troop_set_slot :l0 55 0',
                         'troop_get_slot :l5 :l0 7', 'val_max :l5 800', 'troop_set_slot :l0 7 :l5', 'troop_set_slot :l0 11 40000', f'store_add :l6 {banner0} :l1', 'troop_set_slot :l0 13 :l6',
                         *iff('!troop_slot_ge :l0 52 1', 'store_random_in_range :l7 1 7', 'troop_set_slot :l0 52 :l7', 'store_random_in_range :l7 0 10000', 'troop_set_slot :l0 48 :l7', 'troop_set_slot :l0 49 :l7', 'store_random_in_range :l7 30 55', 'troop_set_slot :l0 18 :l7', 'troop_set_slot :l0 19 :l7'), *bold(':l0'),
                         'troop_set_slot :l0 28 0', 'troop_set_note_available :l0 1',
                         'call_script dfes_cell :l0', 'assign :l8 reg0',
                         # AI 쪽 부대의 포로(포로 칸의 부대가 살아 있고 실제로 그 병종을 포로로 데리고 있을 때)도 플레이어 감옥과 같이: 포로 칸을 되살리고 부대를 붙이지 않는다
                         *iff('!ge :l8 0', *alive_party(':l10'), 'party_count_prisoners_of_type :l11 :l10 :l0', 'gt :l11 0', 'assign :l8 :l10'),
                         *tri(['ge :l8 0', 'troop_set_slot :l0 8 :l8'],
                              [*alive_party(':l2'), 'troop_set_slot :l0 10 :l2', 'troop_set_slot :l0 28 1', 'party_set_faction :l2 :l4', 'party_set_slot :l2 0 13', 'store_current_hours :l9', *[f'party_set_slot :l2 {s} :l9' for s in range(68, 72)],
                               'party_set_slot :l2 30 -1', 'party_set_slot :l2 4 -1', 'party_set_slot :l2 5 -1', 'party_set_slot :l2 8 0', 'party_set_ai_initiative :l2 100']),
                         'call_script update_troop_notes :l0']
    # 영주 신분을 거둔다 <병종> <1이면 부대를 없앤다(가신)>
    B['dfes_dismiss'] = ['store_script_param :l0 1', 'store_script_param :l1 2', 'troop_set_slot :l0 2 0', 'troop_set_slot :l0 28 0',
                         *tri(['party_count_prisoners_of_type :l2 p_main_party :l0', 'gt :l2 0', *iff('eq :l1 1', 'party_remove_prisoners p_main_party :l0 1'), 'troop_set_slot :l0 8 -1'],
                              ['eq :l1 0', 'troop_get_slot :l7 :l0 8', *players_cell(':l7', ':l8'), 'eq :l8 1', 'troop_set_slot :l0 8 -1'], release(':l0')),
                         *loop(':l3', P0, V1_, 'party_slot_eq :l3 7 :l0', 'party_set_slot :l3 7 -1'),
                         'troop_get_slot :l4 :l0 10',
                         *iff(*alive_party(':l4'), 'party_get_battle_opponent :l5 :l4', 'party_get_attached_to :l6 :l4', *iff('!ge :l5 0', 'ge :l6 0', 'party_detach :l4'),
                              *tri(['eq :l1 1', '!ge :l5 0', 'party_clear :l4', 'remove_party :l4', 'troop_set_slot :l0 10 -1'],
                                   ['party_set_slot :l4 0 0', 'party_set_slot :l4 4 0', 'party_set_slot :l4 5 -1', 'party_set_marshall :l4 0', 'party_set_ai_behavior :l4 2', 'party_set_ai_initiative :l4 100', 'party_set_flags :l4 65536 0',
                                    # 틀의 세력이 국가 세력과 다른 부대는 틀의 세력으로 되돌린다(최종 검수 DFES-C01)
                                    'party_get_template_id :l9 :l4', *[x for pt_, f_ in TEMPLATE_FAC.items() for x in iff(f'eq :l9 {pt_}', f'party_set_faction :l4 {f_}')]])),
                         'troop_set_note_available :l0 0']
    # 플레이어의 부대나 성·도시 감옥에 갇힌 곳 <병종> → reg0(-1 없음)
    B['dfes_cell'] = ['store_script_param_1 :l0', 'assign :l1 -1', *loop(':l2', P0, P1, 'party_count_prisoners_of_type :l3 :l2 :l0', 'gt :l3 0', 'assign :l1 :l2'),
                      *iff('party_count_prisoners_of_type :l3 p_main_party :l0', 'gt :l3 0', 'assign :l1 p_main_party'), 'assign reg0 :l1']
    # 국왕 고르기 <k> <먼저 볼 병종(-1)>
    B['dfes_king'] = ['store_script_param :l0 1', 'store_script_param :l1 2', *base(':l0', ':l2'), *get(':l3', ':l2', FAC), *get(':l4', ':l2', NH), *get(':l5', ':l2', V), 'assign :l6 -1',
                      *iff('gt :l1 0', 'troop_slot_eq :l1 2 2', 'assign :l6 :l1'),
                      *loop(':l7', 0, ':l4', *arr(':l8', ':l2', H, ':l7'), 'eq :l6 -1', 'troop_slot_eq :l8 2 2', 'assign :l6 :l8'),
                      f'store_add :l9 :l5 {N_VAS}', *loop(':l7', ':l5', ':l9', 'eq :l6 -1', 'troop_slot_eq :l7 2 2', 'assign :l6 :l7'),
                      *iff('gt :l6 0', 'faction_set_slot :l3 11 :l6', 'troop_get_slot :l11 :l6 7', 'val_max :l11 1200', 'troop_set_slot :l6 7 :l11', 'troop_get_slot :l10 :l6 13', 'val_sub :l10 spr_banner_a', 'val_add :l10 411', 'faction_set_slot :l3 15 :l10')]
    # ---- 건국 <k> <부대> <거점>. 거점을 세력에 주는 것은 원본이 이어서 한다
    tiers = []
    for k, n in enumerate(NATIONS):
        t = [troop(x) for x in n['tiers']]
        tiers += ['try_begin', f'eq :l0 {k}', *[f'faction_set_slot :l4 {41 + i} {x}' for i, x in enumerate(t)], f'faction_set_slot :l4 48 {t[0]}', f'faction_set_slot :l4 49 {t[3]}', f'faction_set_slot :l4 51 {t[2]}', f'faction_set_slot :l4 52 {t[2]}',
                  *[f'faction_set_slot :l4 {77 + i} {REINF[k * 3 + i]}' for i in range(3)], 'end_try']
    B['dfes_found'] = ['store_script_param :l0 1', 'store_script_param :l1 2', 'store_script_param :l2 3', *base(':l0', ':l3'), *get(':l4', ':l3', FAC), 'store_faction_of_party :l5 :l2',
                       *put(':l3', STATE, NATION), *get(':l6', ':l3', HIST), 'val_add :l6 1', *put(':l3', HIST, ':l6'), 'store_current_day :l7', *put(':l3', FDAY, ':l7'), *put(':l3', ROB, ':l5'),
                       *[x for i in range(3) for x in put(':l3', TGT + i, 0)],
                       f'faction_set_slot :l4 {FAC_ON} 1', 'faction_set_slot :l4 21 0', 'faction_set_slot :l4 10 :l4', 'faction_set_slot :l4 4 0', 'faction_set_slot :l4 5 -1', 'faction_set_slot :l4 8 -1', 'faction_set_slot :l4 99 500', 'faction_set_slot :l4 64 0',
                       'store_current_hours :l8', *[f'faction_set_slot :l4 {s} :l8' for s in range(94, 99)], *tiers,
                       # 주민·악사는 빼앗긴 왕국의 것
                       'faction_get_slot :l9 :l5 10', *iff('!gt :l9 0', 'assign :l9 fac_culture_6'), *[x for s in (53, 54, 55, 56, 57, 58, 151, 152) for x in (f'faction_get_slot :l10 :l9 {s}', f'faction_set_slot :l4 {s} :l10')],
                       # 외교: 관계를 적어 두고, 빼앗긴 왕국과 전쟁, 나머지와 30일 휴전
                       *loop(':l11', PSF, 'fac_kingdoms_end', 'store_relation :l12 :l4 :l11', f'store_sub :l13 :l11 {PSF}', *arrput(':l3', REL, ':l13', ':l12'), f'store_sub :l14 :l4 {PSF}', 'val_add :l14 2520', 'store_add :l15 :l13 120',
                             *tri(['eq :l11 :l5', 'val_min :l12 -40', 'set_relation :l4 :l11 :l12', 'faction_set_slot :l11 :l14 0', 'faction_set_slot :l4 :l15 0'],
                                  [f'eq :l11 {PSF}'],
                                  ['val_max :l12 0', 'set_relation :l4 :l11 :l12', 'faction_set_slot :l11 :l14 30', 'faction_set_slot :l4 :l15 30'])),
                       *loop(':l11', 'fac_rebel_peasants', 'fac_dragon_knights', '!eq :l11 :l4', f'faction_slot_eq :l11 {FAC_ON} 1',
                             *tri(['eq :l11 :l5', 'store_relation :l12 :l4 :l11', 'val_min :l12 -40', 'set_relation :l4 :l11 :l12',
                                   f'store_sub :l13 :l11 {PSF}', 'val_add :l13 2520', 'faction_set_slot :l4 :l13 0', f'store_sub :l14 :l4 {PSF}', 'val_add :l14 2520', 'faction_set_slot :l11 :l14 0'],
                                  ['store_relation :l12 :l4 :l11', 'val_max :l12 0', 'set_relation :l4 :l11 :l12', f'store_sub :l13 :l11 {PSF}', 'val_add :l13 2520', 'faction_set_slot :l4 :l13 30', f'store_sub :l14 :l4 {PSF}', 'val_add :l14 2520', 'faction_set_slot :l11 :l14 30'])),
                       *iff('or:eq :l5 players_kingdom', f'eq :l5 {PSF}', *[f'set_relation :l4 {f} -40' for f in (PF, PSF, 'fac_player_knights')]),
                       'faction_set_note_available :l4 1',
                       # 영웅
                       'assign :l16 -1', *iff('party_get_num_companion_stacks :l17 :l1', 'gt :l17 0', 'party_stack_get_troop_id :l16 :l1 0'),
                       *get(':l18', ':l3', NH), *get(':l19', ':l3', FIELD), 'party_set_faction :l1 :l4',
                       *loop(':l20', 0, ':l18', *arr(':l21', ':l3', PT, ':l20'), *arr(':l22', ':l3', H, ':l20'),
                             *tri(['eq :l19 1', 'call_script dfes_hero_party :l0 :l20', 'assign :l23 reg0', *iff(*alive_party(':l23'), 'party_set_faction :l23 :l4')],
                                  ['party_template_slot_eq :l21 6 0', 'call_script dfes_hero_party :l0 :l20', 'assign :l23 reg0', 'call_script dfes_appoint :l22 :l0 :l23'])),
                       # 가신 4명
                       *get(':l24', ':l3', V), f'store_add :l25 :l24 {N_VAS}', *loop(':l26', ':l24', ':l25', 'assign :l34 -1', 'troop_get_slot :l35 :l26 10', *iff(*alive_party(':l35'), 'assign :l34 :l35'), 'call_script dfes_appoint :l26 :l0 :l34',
                                                                                    *iff('!troop_slot_ge :l26 8 0', 'eq :l34 -1', 'call_script create_kingdom_hero_party :l26 :l2', *iff('gt pout_party 0', 'call_script party_set_ai_state pout_party 7 :l2'))), *put(':l3', D.CALM, 0),
                       'call_script dfes_king :l0 :l16',
                       # 건국 주둔군
                       'assign :l28 6', *iff(f'is_between :l2 {P0} p_castle_1', 'assign :l28 12'), 'val_mul :l28 dfes_garr', 'val_div :l28 100', 'faction_get_slot :l29 :l4 77', 'faction_get_slot :l30 :l4 78',
                       *loop(':l31', 0, ':l28', 'party_add_template :l2 :l29', 'store_mod :l32 :l31 3', *iff('eq :l32 0', 'party_add_template :l2 :l30')),
                       'str_store_faction_name_link 1 :l4', 'str_store_party_name_link 2 :l2', 'faction_get_slot :l33 :l4 11', 'str_store_troop_name_link 3 :l33', news('n_found'),
                       'assign g_recalculate_ais 1']
    # ---- 재중립화 <k> <1 알림 없이>
    B['dfes_fall'] = ['store_script_param :l0 1', 'store_script_param :l1 2', *base(':l0', ':l3'), *get(':l4', ':l3', FAC),
                      # 나라가 무너진 것이라 탈주 벌점(관계·국왕)은 붙이지 않는다
                      *iff('eq players_kingdom :l4', f'store_relation :l21 {PF} :l4', 'val_max :l21 0', 'assign player_has_homage 0', f'faction_set_slot :l4 {FAC_ON} 0', 'call_script player_leave_faction 0', *[f'set_relation :l4 {f} :l21' for f in (PF, PSF, 'fac_player_knights')]),
                      f'faction_set_slot :l4 {FAC_ON} 0', 'faction_set_slot :l4 21 0', 'faction_set_slot :l4 11 0', 'faction_set_slot :l4 8 -1', 'faction_set_slot :l4 4 0', 'faction_set_note_available :l4 0',
                      *loop(':l5', PSF, 'fac_kingdoms_end', f'store_sub :l6 :l5 {PSF}', *iff(f'!eq :l5 {PSF}', *arr(':l7', ':l3', REL, ':l6'), 'set_relation :l4 :l5 :l7'), 'store_add :l8 :l6 140', 'faction_set_slot :l4 :l8 0', 'store_add :l8 :l6 120', 'faction_set_slot :l4 :l8 0', 'store_add :l8 :l6 130', 'faction_set_slot :l4 :l8 0',
                            f'store_sub :l9 :l4 {PSF}', 'store_add :l8 :l9 2520', 'faction_set_slot :l5 :l8 0', 'store_add :l8 :l9 2730', 'faction_set_slot :l5 :l8 0', 'store_add :l8 :l9 2940', 'faction_set_slot :l5 :l8 0'),
                      # 다른 중립 세력·신생국: 처음 관계로, 휴전·명분 칸은 양쪽 다 비운다
                      *loop(':l5', 0, D.N, '!eq :l5 :l0', *base(':l5', ':l6'), *get(':l7', ':l6', FAC), *arr(':l8', ':l3', D.KIN_AT, ':l5'), 'set_relation :l4 :l7 :l8',
                            *[x for a, b in ((':l4', ':l7'), (':l7', ':l4')) for q in (2520, 2730, 2940) for x in (f'store_sub :l9 {b} {PSF}', f'val_add :l9 {q}', f'faction_set_slot {a} :l9 0')]),
                      *get(':l10', ':l3', NH), *get(':l11', ':l3', FIELD), *loop(':l12', 0, ':l10', *arr(':l13', ':l3', H, ':l12'), 'eq :l11 0', 'troop_slot_eq :l13 2 2', 'call_script dfes_dismiss :l13 0'),
                      *get(':l14', ':l3', V), f'store_add :l15 :l14 {N_VAS}', *loop(':l12', ':l14', ':l15', 'call_script dfes_dismiss :l12 1'),
                      'try_for_parties :l16', 'gt :l16 p_spawn_points_end', 'party_is_active :l16', 'store_faction_of_party :l17 :l16', 'eq :l17 :l4', 'party_get_template_id :l18 :l16', f'eq :l18 {CARAVAN}', 'party_get_battle_opponent :l19 :l16', '!ge :l19 0', 'remove_party :l16', 'end_try',
                      *put(':l3', STATE, NEUTRAL), 'store_current_day :l20', *put(':l3', LDAY, ':l20'),
                      *iff('eq :l1 0', 'str_store_faction_name_link 1 :l4', news('n_fall')), 'call_script update_all_notes', 'assign g_recalculate_ais 1']
    B['dfes_extinct'] = ['store_script_param_1 :l0', *base(':l0', ':l3'), *get(':l4', ':l3', FAC), *iff(f'faction_slot_eq :l4 {FAC_ON} 1', 'call_script dfes_fall :l0 1'), *put(':l3', STATE, EXTINCT),
                         'str_store_faction_name_link 1 :l4', news('n_extinct', D.COLOR_BAD), 'call_script dfes_sweep :l0']
    # ---- 하루 정리 <k>: 쇠퇴 35%, 멸망 전부
    B['dfes_sweep'] = ['store_script_param_1 :l0', *base(':l0', ':l3'), *get(':l4', ':l3', FAC), *get(':l5', ':l3', STATE),
                       *iff(f'ge :l5 {DECLINE}', 'try_for_parties :l6', 'gt :l6 p_spawn_points_end', 'party_is_active :l6', 'store_faction_of_party :l7 :l6', 'eq :l7 :l4', 'party_get_template_id :l8 :l6', 'or:is_between :l8 pt_sea_raider_army pt_refugees', f'eq :l8 {HERO_PT}', '!is_between :l8 pt_player_merc_mettenheim pt_ren_knights',
                            'party_get_attached_to :l9 :l6', '!ge :l9 0', 'party_get_battle_opponent :l10 :l6', '!ge :l10 0', 'store_distance_to_party_from_party :l11 :l6 p_main_party', 'ge :l11 8', 'store_random_in_range :l12 0 100', f'or:eq :l5 {EXTINCT}', '!ge :l12 35', 'remove_party :l6', 'end_try'),
                       # 국가가 아닐 때(무너진 뒤) 남은 그 세력의 상단: 무너질 때 전투 중이라 dfes_fall이 지우지 못한 것(수정 지시서 5 DFES-C03). 조건은 dfes_fall과 같다(전투 중이면 두고 다음 정리에서)
                       *iff(f'!is_between :l5 {NATION} {DECLINE}', 'try_for_parties :l6', 'gt :l6 p_spawn_points_end', 'party_is_active :l6', 'store_faction_of_party :l7 :l6', 'eq :l7 :l4', 'party_get_template_id :l8 :l6', f'eq :l8 {CARAVAN}',
                            'party_get_battle_opponent :l10 :l6', '!ge :l10 0', 'remove_party :l6', 'end_try')]
    # ---- 국가 유지 <k>: 국왕, 영웅 신분, 주인 없는 거점
    B['dfes_keep'] = ['store_script_param_1 :l0', *base(':l0', ':l3'), *get(':l4', ':l3', FAC), *get(':l5', ':l3', NH), *get(':l6', ':l3', FIELD), *get(':l7', ':l3', V), f'store_add :l8 :l7 {N_VAS}',
                      *loop(':l9', 0, ':l5', *arr(':l10', ':l3', H, ':l9'), *arr(':l11', ':l3', PT, ':l9'), 'eq :l6 0', 'party_template_slot_eq :l11 6 0', '!troop_slot_eq :l10 2 2', 'call_script dfes_hero_party :l0 :l9', 'assign :l12 reg0', 'call_script dfes_appoint :l10 :l0 :l12'),
                      # 플레이어가 풀어 준 영웅(원본 보석·장비 대화는 포로 칸을 지우지 않는다)
                      *loop(':l9', 0, ':l5', *arr(':l10', ':l3', H, ':l9'), 'eq :l6 0', 'troop_slot_eq :l10 2 2', 'troop_slot_eq :l10 8 p_main_party', 'party_count_prisoners_of_type :l12 p_main_party :l10', '!gt :l12 0', 'call_script dfes_cell :l10', *tri(['ge reg0 0', 'troop_set_slot :l10 8 reg0'], ['troop_set_slot :l10 8 -1', 'troop_set_slot :l10 10 -1'])),
                      'faction_get_slot :l13 :l4 11', 'assign :l14 1', *iff('gt :l13 0', 'troop_slot_eq :l13 2 2', 'store_faction_of_troop :l15 :l13', 'eq :l15 :l4', 'assign :l14 0'), *iff('eq :l14 1', 'call_script dfes_king :l0 -1'),
                      # 주인이 있는 거점은 주인 없이 지난 시간을 0으로(최종 검수 DFES-C05): 72시간이 차기 전에 다른 경로로 주인이 생긴 경우
                      *loop(':l16', P0, P1, f'party_slot_ge :l16 {D.EMPTY} 1', 'store_faction_of_party :l17 :l16', 'eq :l17 :l4', 'party_get_slot :l18 :l16 7', 'ge :l18 0', f'party_set_slot :l16 {D.EMPTY} 0'),
                      *loop(':l16', P0, P1, 'store_faction_of_party :l17 :l16', 'eq :l17 :l4', '!party_slot_eq :l16 7 trp_player', 'party_get_slot :l18 :l16 7', '!gt :l18 0',
                            'assign :l27 1', *iff('eq players_kingdom :l4', f'party_get_slot :l28 :l16 {D.EMPTY}', 'val_add :l28 1', f'party_set_slot :l16 {D.EMPTY} :l28', f'!ge :l28 {D.WAIT_GRANT}', 'assign :l27 0'), 'eq :l27 1', f'party_set_slot :l16 {D.EMPTY} 0',
                            # 거점이 가장 적은 영웅·가신에게
                            'assign :l19 -1', 'assign :l20 1000', f'store_add :l21 :l5 {N_VAS}',
                            *loop(':l22', 0, ':l21', *tri(['!ge :l22 :l5', *arr(':l23', ':l3', H, ':l22')], ['store_sub :l24 :l22 :l5', 'store_add :l23 :l7 :l24']), 'troop_slot_eq :l23 2 2', 'store_faction_of_troop :l15 :l23', 'eq :l15 :l4',
                                  'assign :l25 0', *loop(':l26', P0, P1, 'party_slot_eq :l26 7 :l23', 'val_add :l25 1'), '!ge :l25 :l20', 'assign :l20 :l25', 'assign :l19 :l23'),
                            'gt :l19 0', 'call_script give_center_to_lord :l16 :l19 0')]
    # 원수 <k>: 국가면 국왕(활동 중), 아니면 활동 중인 영웅·가신. 원본은 정치 쟁점으로 뽑는데 영주가 적은 새 나라에서는 열리지 않는다. 위기에는 두지 않는다
    ok = lambda t: [f'gt {t} 0', f'troop_slot_eq {t} 2 2', f'!troop_slot_ge {t} 8 0', f'troop_get_slot :l20 {t} 10', *alive_party(':l20'), f'store_faction_of_troop :l21 {t}', 'eq :l21 :l4']  # noqa: E731
    B['dfes_marshal'] = ['store_script_param_1 :l0', *base(':l0', ':l3'), *get(':l4', ':l3', FAC), *get(':l5', ':l3', STATE), 'faction_get_slot :l6 :l4 8',
                         *tri([f'!eq :l5 {NATION}', *iff('!eq :l6 -1', *iff('gt :l6 0', 'troop_get_slot :l20 :l6 10', *alive_party(':l20'), 'party_set_marshall :l20 0'), 'faction_set_slot :l4 8 -1')],
                              ['assign :l7 0', *iff('eq :l6 trp_player', 'eq players_kingdom :l4', 'assign :l7 1'), *iff(*ok(':l6'), 'assign :l7 1'),
                               *iff('eq :l7 0', 'assign :l8 -1', 'faction_get_slot :l9 :l4 11', *iff(*ok(':l9'), 'assign :l8 :l9'),
                                    *get(':l10', ':l3', NH), *loop(':l11', 0, ':l10', 'eq :l8 -1', *arr(':l12', ':l3', H, ':l11'), *ok(':l12'), 'assign :l8 :l12'),
                                    *get(':l10', ':l3', V), f'store_add :l11 :l10 {N_VAS}', *loop(':l12', ':l10', ':l11', 'eq :l8 -1', *ok(':l12'), 'assign :l8 :l12'),
                                    *iff('gt :l6 0', 'troop_get_slot :l20 :l6 10', *alive_party(':l20'), 'party_set_marshall :l20 0'), 'faction_set_slot :l4 8 :l8',
                                    *iff('gt :l8 0', 'troop_get_slot :l20 :l8 10', 'party_set_marshall :l20 1', 'faction_set_slot :l4 64 0'))])]
    # ---- 상태 판정 <k>
    ext = 'call_script dfes_extinct :l0'
    B['dfes_step'] = ['store_script_param_1 :l0', *base(':l0', ':l3'), *get(':l4', ':l3', STATE), *get(':l5', ':l3', FAC),
                      # 이단: 꺼 둔 동안 무찌른 것은 세지 않는다
                      *iff('eq dfes_on 0', f'eq :l4 {NEUTRAL}', *get(':l9', ':l3', FIELD), 'eq :l9 1', *get(':l9', ':l3', HIST), 'eq :l9 0', *get(':l9', ':l3', NH),
                           *loop(':l10', 0, ':l9', *arr(':l11', ':l3', PT, ':l10'), 'store_num_parties_destroyed_by_player :l12 :l11', *arrput(':l3', KILL, ':l10', ':l12'))),
                      # 재중립화 때 전투 중이라 남은 가신 부대
                      *iff(f'!is_between :l4 {NATION} {DECLINE}', *get(':l9', ':l3', V), f'store_add :l10 :l9 {N_VAS}',
                           *loop(':l11', ':l9', ':l10', 'troop_get_slot :l12 :l11 10', *alive_party(':l12'), 'party_stack_get_troop_id :l13 :l12 0', 'eq :l13 :l11', 'party_get_battle_opponent :l13 :l12', '!ge :l13 0',
                                 'party_clear :l12', 'remove_party :l12', 'troop_set_slot :l11 10 -1')),
                      *iff(f'!ge :l4 {EXTINCT}', 'call_script dfes_alive :l0', 'assign :l6 reg0', *put(':l3', ALIVE, ':l6'),
                           *iff(f'is_between :l4 {NATION} {DECLINE}', 'call_script dfes_terr :l0', 'assign :l7 reg0', *put(':l3', TERR, ':l7'),
                                *tri(['!gt :l7 0', *tri(['gt :l6 0', 'call_script dfes_fall :l0 0'], [ext]), *put(':l3', TERR, 0)],
                                     ['!gt :l6 0', f'eq :l4 {NATION}', *put(':l3', STATE, CRISIS), 'str_store_faction_name_link 1 :l5', news('n_crisis', D.COLOR_BAD), 'call_script dfes_keep :l0'],
                                     ['call_script dfes_keep :l0']),
                                *get(':l4', ':l3', STATE), *iff(f'eq :l4 {CRISIS}', 'faction_set_slot :l5 4 0', 'faction_set_slot :l5 5 -1'), *iff(f'is_between :l4 {NATION} {DECLINE}', 'call_script dfes_marshal :l0')),
                           *iff(f'eq :l4 {NEUTRAL}', '!gt :l6 0', *get(':l8', ':l3', HIST), *tri(['gt :l8 0', ext], ['eq dfes_on 1', *put(':l3', STATE, DECLINE), 'str_store_faction_name_link 1 :l5', news('n_decline', D.COLOR_BAD)])))]
    # ---- 마을 문화권
    B['dfes_villages'] = loop(':l0', V0_, V1_, 'store_faction_of_party :l1 :l0', 'assign :l2 0', *iff('is_between :l1 fac_rebel_peasants fac_dragon_knights', f'faction_slot_eq :l1 {FAC_ON} 1', 'assign :l2 1'),
                              *tri(['eq :l2 1', '!party_slot_eq :l0 61 :l1', *iff(f'!party_slot_ge :l0 {V61} 1', 'party_get_slot :l3 :l0 61', 'val_add :l3 1', f'party_set_slot :l0 {V61} :l3', 'party_get_slot :l3 :l0 19', 'val_add :l3 1', f'party_set_slot :l0 {V19} :l3'),
                                    'party_set_slot :l0 61 :l1', 'party_set_slot :l0 19 :l1'],
                                   ['eq :l2 0', f'party_slot_ge :l0 {V61} 1', f'party_get_slot :l3 :l0 {V61}', 'val_sub :l3 1', 'party_set_slot :l0 61 :l3', f'party_get_slot :l3 :l0 {V19}', 'val_sub :l3 1', 'party_set_slot :l0 19 :l3', f'party_set_slot :l0 {V61} 0', f'party_set_slot :l0 {V19} 0']))
    # ---- 1시간
    all_ = lambda s: loop(':l0', 0, D.N, f'call_script {s} :l0')  # noqa: E731
    B['dfes_tick'] = iff('ge dfes_ver 1', 'val_add dfes_cnt 1', *all_('dfes_step'), 'call_script dfes_villages', *all_('dfes_drive'),
                         *iff('store_mod :l1 dfes_cnt 6', 'eq :l1 0', 'eq dfes_on 1', *all_('dfes_aim')), *iff('store_mod :l1 dfes_cnt 24', 'eq :l1 0', *all_('dfes_sweep')),
                         *iff('eq dfes_on 1', 'gt dfes_appear 0', 'store_mul :l2 dfes_appear 24', 'store_mod :l1 dfes_cnt :l2', 'eq :l1 0', 'call_script dfes_appear_one'),
                         *iff('store_mod :l1 dfes_cnt 24', 'eq :l1 0', 'eq dfes_on 1', *all_('dfes_declare'), *all_('dfes_mend')))
    # '모든 세력' 값을 세력마다 적는다
    B['dfes_heal_all'] = loop(':l0', 0, D.N, *base(':l0', ':l3'), *put(':l3', D.HEAL, 'dfes_heal'))
    B['dfes_reset'] = [f'assign dfes_{k} {d}' for k, d, *_ in OPTS] + ['call_script dfes_heal_all']
    return B
