"""DFES 스크립트(docs/dfes/DFES_01_DESIGN.md 4절). 기호 줄(pf_hooks.assemble)로 쓴다."""
from dfes_data import *  # noqa: F401,F403
import dfes_data as D

ELSE = 'else_try_begin'
P0, P1, V0_, V1_ = 'p_town_1', 'p_village_1', 'p_village_1', 'p_salt_mine'
PSF, PF = 'fac_player_supporters_faction', 'fac_player_faction'
HERO_PT, CARAVAN = 'pt_kingdom_hero_party', 'pt_kingdom_caravan_party'


def base(k, b):
    """b = 세력 k의 첫 슬롯."""
    return [f'store_mul {b} {k} {W}', f'val_add {b} {D.BASE}']


def get(x, b, f):
    return [f'store_add :l90 {b} {f}', f'troop_get_slot {x} {S} :l90']


def put(b, f, v):
    return [f'store_add :l90 {b} {f}', f'troop_set_slot {S} :l90 {v}']


def arr(x, b, f, i):
    """x = 칸 f + i."""
    return [f'store_add :l90 {b} {f}', f'val_add :l90 {i}', f'troop_get_slot {x} {S} :l90']


def arrput(b, f, i, v):
    return [f'store_add :l90 {b} {f}', f'val_add :l90 {i}', f'troop_set_slot {S} :l90 {v}']


def tri(*branches):
    out = ['try_begin', *branches[0]]
    for b in branches[1:]:
        out += [ELSE, *b]
    return out + ['end_try']


def iff(*lines):
    return ['try_begin', *lines, 'end_try']


def loop(x, a, b, *body):
    return [f'try_for_range {x} {a} {b}', *body, 'end_try']


def alive_party(p):
    return [f'gt {p} 0', f'party_is_active {p}']


def news(key, color=D.COLOR_NEWS):
    return f'display_log_message qstr_dfes_{key} {color}'


def release(t):
    """포로에서 푼다(플레이어에게 잡힌 영웅은 그대로). slot 8 = -1."""
    return [f'troop_get_slot :l95 {t} 8', *iff(*alive_party(':l95'), f'party_remove_prisoners :l95 {t} 1'), f'troop_set_slot {t} 8 -1']


LORDS = ((VASSALS[0], S), ('trp_hero_burilgi', 'trp_omen_seeker'))     # 가신, 중립 영웅


def bold(t):
    """성격을 공격적인 1~3으로(신중한 원수는 수비의 3.2배를 요구한다)."""
    return iff(f'troop_get_slot :l80 {t} 52', '!is_between :l80 1 4', 'store_random_in_range :l80 1 4', f'troop_set_slot {t} 52 :l80')


def realm(x, r):
    """r = 1: 왕국이거나 DFES 국가."""
    return [f'assign {r} 0', *iff(f'is_between {x} {PSF} fac_kingdoms_end', f'assign {r} 1'), *iff(f'is_between {x} fac_rebel_peasants fac_dragon_knights', f'faction_slot_eq {x} {FAC_ON} 1', f'assign {r} 1')]


def at_war(f, r):
    """r = 1: 전쟁 중인 나라가 있다."""
    return [f'assign {r} 0', *loop(':l70', PSF, 'fac_dragon_knights', *realm(':l70', ':l71'), 'eq :l71 1', 'faction_slot_eq :l70 21 0', f'store_relation :l72 {f} :l70', '!ge :l72 0', f'assign {r} 1')]


def scripts(banner0):
    B = {}
    # ---- 표와 초깃값. game_start와 세이브를 열 때
    ld = []
    for k, n in enumerate(NATIONS):
        b = D.BASE + W * k
        ld += [f'troop_set_slot {S} {b + FAC} {n["fac"]}', f'troop_set_slot {S} {b + NH} {len(n["heroes"])}', f'troop_set_slot {S} {b + V} {VASSALS[k * N_VAS]}', f'troop_set_slot {S} {b + FIELD} {int(bool(n.get("field")))}']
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
    B['dfes_appoint'] = ['store_script_param :l0 1', 'store_script_param :l1 2', 'store_script_param :l2 3', *base(':l1', ':l3'), *get(':l4', ':l3', FAC), 'troop_set_faction :l0 :l4',
                         'troop_set_slot :l0 2 2', 'troop_set_slot :l0 14 :l4', *[f'troop_set_slot :l0 {s} -1' for s in (8, 10, 12, 30, 31, 32, 33, 34, 38, 154)], 'troop_set_slot :l0 55 0',
                         'troop_get_slot :l5 :l0 7', 'val_max :l5 800', 'troop_set_slot :l0 7 :l5', 'troop_set_slot :l0 11 40000', f'store_add :l6 {banner0} :l1', 'troop_set_slot :l0 13 :l6',
                         *iff('!troop_slot_ge :l0 52 1', 'store_random_in_range :l7 1 7', 'troop_set_slot :l0 52 :l7', 'store_random_in_range :l7 0 10000', 'troop_set_slot :l0 48 :l7', 'troop_set_slot :l0 49 :l7', 'store_random_in_range :l7 30 55', 'troop_set_slot :l0 18 :l7', 'troop_set_slot :l0 19 :l7'), *bold(':l0'),
                         'troop_set_slot :l0 28 0', 'troop_set_note_available :l0 1',
                         *tri(['party_count_prisoners_of_type :l8 p_main_party :l0', 'gt :l8 0', 'troop_set_slot :l0 8 p_main_party'],
                              [*alive_party(':l2'), 'troop_set_slot :l0 10 :l2', 'troop_set_slot :l0 28 1', 'party_set_faction :l2 :l4', 'party_set_slot :l2 0 13', 'store_current_hours :l9', *[f'party_set_slot :l2 {s} :l9' for s in range(68, 72)],
                               'party_set_slot :l2 30 -1', 'party_set_slot :l2 4 -1', 'party_set_slot :l2 5 -1', 'party_set_slot :l2 8 0', 'party_set_ai_initiative :l2 100']),
                         'call_script update_troop_notes :l0']
    # 영주 신분을 거둔다 <병종> <1이면 부대를 없앤다(가신)>
    B['dfes_dismiss'] = ['store_script_param :l0 1', 'store_script_param :l1 2', 'troop_set_slot :l0 2 0', 'troop_set_slot :l0 28 0',
                         *tri(['party_count_prisoners_of_type :l2 p_main_party :l0', 'gt :l2 0', *iff('eq :l1 1', 'party_remove_prisoners p_main_party :l0 1'), 'troop_set_slot :l0 8 -1'], release(':l0')),
                         *loop(':l3', P0, V1_, 'party_slot_eq :l3 7 :l0', 'party_set_slot :l3 7 -1'),
                         'troop_get_slot :l4 :l0 10',
                         *iff(*alive_party(':l4'), 'party_get_battle_opponent :l5 :l4', 'party_get_attached_to :l6 :l4', *iff('ge :l6 0', 'party_detach :l4'),
                              *tri(['eq :l1 1', '!gt :l5 0', 'party_clear :l4', 'remove_party :l4', 'troop_set_slot :l0 10 -1'],
                                   ['party_set_slot :l4 0 0', 'party_set_slot :l4 4 0', 'party_set_slot :l4 5 -1', 'party_set_marshall :l4 0', 'party_set_ai_behavior :l4 2', 'party_set_ai_initiative :l4 100', 'party_set_flags :l4 65536 0'])),
                         'troop_set_note_available :l0 0']
    # 국왕 고르기 <k> <먼저 볼 병종(-1)>
    B['dfes_king'] = ['store_script_param :l0 1', 'store_script_param :l1 2', *base(':l0', ':l2'), *get(':l3', ':l2', FAC), *get(':l4', ':l2', NH), *get(':l5', ':l2', V), 'assign :l6 -1',
                      *iff('gt :l1 0', 'troop_slot_eq :l1 2 2', 'assign :l6 :l1'),
                      *loop(':l7', 0, ':l4', *arr(':l8', ':l2', H, ':l7'), 'eq :l6 -1', 'troop_slot_eq :l8 2 2', 'assign :l6 :l8'),
                      f'store_add :l9 :l5 {N_VAS}', *loop(':l7', ':l5', ':l9', 'eq :l6 -1', 'troop_slot_eq :l7 2 2', 'assign :l6 :l7'),
                      *iff('gt :l6 0', 'faction_set_slot :l3 11 :l6', 'faction_set_slot :l3 8 -1', 'troop_set_slot :l6 7 1200', 'troop_get_slot :l10 :l6 13', 'val_sub :l10 spr_banner_a', 'val_add :l10 411', 'faction_set_slot :l3 15 :l10')]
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
                             *tri(['eq :l11 :l5', 'set_relation :l4 :l11 -40'],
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
                       *get(':l24', ':l3', V), f'store_add :l25 :l24 {N_VAS}', *loop(':l26', ':l24', ':l25', 'call_script dfes_appoint :l26 :l0 -1',
                                                                                    *iff('!troop_slot_ge :l26 8 0', 'call_script create_kingdom_hero_party :l26 :l2', *iff('gt pout_party 0', 'call_script party_set_ai_state pout_party 7 :l2'))), *put(':l3', D.CALM, 0),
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
                      *loop(':l5', 'fac_kingdom_1', 'fac_kingdoms_end', f'store_sub :l6 :l5 {PSF}', *arr(':l7', ':l3', REL, ':l6'), 'set_relation :l4 :l5 :l7', 'store_add :l8 :l6 120', 'faction_set_slot :l4 :l8 0', 'store_add :l8 :l6 130', 'faction_set_slot :l4 :l8 0',
                            f'store_sub :l9 :l4 {PSF}', 'store_add :l8 :l9 2520', 'faction_set_slot :l5 :l8 0', 'store_add :l8 :l9 2730', 'faction_set_slot :l5 :l8 0', 'store_add :l8 :l9 2940', 'faction_set_slot :l5 :l8 0'),
                      *get(':l10', ':l3', NH), *get(':l11', ':l3', FIELD), *loop(':l12', 0, ':l10', *arr(':l13', ':l3', H, ':l12'), 'eq :l11 0', 'troop_slot_eq :l13 2 2', 'call_script dfes_dismiss :l13 0'),
                      *get(':l14', ':l3', V), f'store_add :l15 :l14 {N_VAS}', *loop(':l12', ':l14', ':l15', 'call_script dfes_dismiss :l12 1'),
                      'try_for_parties :l16', 'gt :l16 p_spawn_points_end', 'party_is_active :l16', 'store_faction_of_party :l17 :l16', 'eq :l17 :l4', 'party_get_template_id :l18 :l16', f'eq :l18 {CARAVAN}', 'party_get_battle_opponent :l19 :l16', '!gt :l19 0', 'remove_party :l16', 'end_try',
                      *put(':l3', STATE, NEUTRAL), 'store_current_day :l20', *put(':l3', LDAY, ':l20'),
                      *iff('eq :l1 0', 'str_store_faction_name_link 1 :l4', news('n_fall')), 'call_script update_all_notes', 'assign g_recalculate_ais 1']
    B['dfes_extinct'] = ['store_script_param_1 :l0', *base(':l0', ':l3'), *get(':l4', ':l3', FAC), *iff(f'faction_slot_eq :l4 {FAC_ON} 1', 'call_script dfes_fall :l0 1'), *put(':l3', STATE, EXTINCT),
                         'str_store_faction_name_link 1 :l4', news('n_extinct', D.COLOR_BAD), 'call_script dfes_sweep :l0']
    # ---- 하루 정리 <k>: 쇠퇴 35%, 멸망 전부
    B['dfes_sweep'] = ['store_script_param_1 :l0', *base(':l0', ':l3'), *get(':l4', ':l3', FAC), *get(':l5', ':l3', STATE),
                       *iff(f'ge :l5 {DECLINE}', 'try_for_parties :l6', 'gt :l6 p_spawn_points_end', 'party_is_active :l6', 'store_faction_of_party :l7 :l6', 'eq :l7 :l4', 'party_get_template_id :l8 :l6', 'or:is_between :l8 pt_sea_raider_army pt_refugees', f'eq :l8 {HERO_PT}', '!is_between :l8 pt_player_merc_mettenheim pt_ren_knights',
                            'party_get_attached_to :l9 :l6', '!ge :l9 0', 'party_get_battle_opponent :l10 :l6', '!ge :l10 0', 'store_distance_to_party_from_party :l11 :l6 p_main_party', 'ge :l11 8', 'store_random_in_range :l12 0 100', f'or:eq :l5 {EXTINCT}', '!ge :l12 35', 'remove_party :l6', 'end_try')]
    # ---- 국가 유지 <k>: 국왕, 영웅 신분, 주인 없는 거점
    B['dfes_keep'] = ['store_script_param_1 :l0', *base(':l0', ':l3'), *get(':l4', ':l3', FAC), *get(':l5', ':l3', NH), *get(':l6', ':l3', FIELD), *get(':l7', ':l3', V), f'store_add :l8 :l7 {N_VAS}',
                      *loop(':l9', 0, ':l5', *arr(':l10', ':l3', H, ':l9'), *arr(':l11', ':l3', PT, ':l9'), 'eq :l6 0', 'party_template_slot_eq :l11 6 0', '!troop_slot_eq :l10 2 2', 'call_script dfes_hero_party :l0 :l9', 'assign :l12 reg0', 'call_script dfes_appoint :l10 :l0 :l12'),
                      # 플레이어가 풀어 준 영웅(원본 보석·장비 대화는 포로 칸을 지우지 않는다)
                      *loop(':l9', 0, ':l5', *arr(':l10', ':l3', H, ':l9'), 'eq :l6 0', 'troop_slot_eq :l10 2 2', 'troop_slot_eq :l10 8 p_main_party', 'party_count_prisoners_of_type :l12 p_main_party :l10', '!gt :l12 0', 'troop_set_slot :l10 8 -1', 'troop_set_slot :l10 10 -1'),
                      'faction_get_slot :l13 :l4 11', 'assign :l14 1', *iff('gt :l13 0', 'troop_slot_eq :l13 2 2', 'store_faction_of_troop :l15 :l13', 'eq :l15 :l4', 'assign :l14 0'), *iff('eq :l14 1', 'call_script dfes_king :l0 -1'),
                      *loop(':l16', P0, P1, 'store_faction_of_party :l17 :l16', 'eq :l17 :l4', '!party_slot_eq :l16 7 trp_player', 'party_get_slot :l18 :l16 7', '!gt :l18 0',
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
    # ---- 공격 목표 고르기 <k>. 병력 비교 → reg0 1 이길 만함
    B['dfes_strong'] = ['store_script_param :l0 1', 'store_script_param :l1 2', 'call_script party_calculate_strength :l0 0', 'assign :l2 reg0', 'party_collect_attachments_to_party :l1 p_garrison_plus_lords', 'call_script party_calculate_strength p_garrison_plus_lords 0', 'assign :l3 reg0',
                        'val_div :l2 100', 'val_div :l3 100', 'val_mul :l2 100', 'val_mul :l3 dfes_ratio', 'assign :l4 0', *iff('gt :l2 :l3', 'assign :l4 1'), 'assign reg0 :l4']
    B['dfes_aim'] = ['store_script_param_1 :l0', *base(':l0', ':l3'), *get(':l4', ':l3', STATE), *get(':l5', ':l3', NH), 'store_current_day :l6',
                     *iff(f'eq :l4 {NEUTRAL}', 'ge :l6 dfes_day', *loop(':l7', 0, ':l5', *arr(':l8', ':l3', TGT, ':l7'), 'eq :l8 0', 'store_random_in_range :l9 0 100', '!ge :l9 dfes_chance', 'call_script dfes_hero_party :l0 :l7', 'assign :l10 reg0', *alive_party(':l10'),
                           'party_get_battle_opponent :l11 :l10', '!ge :l11 0', 'store_faction_of_party :l12 :l10', 'assign :l13 -1', 'assign :l14 80',
                           *loop(':l15', P0, P1, 'party_slot_eq :l15 54 -1', 'store_faction_of_party :l16 :l15', 'store_relation :l17 :l12 :l16', '!ge :l17 0', 'store_distance_to_party_from_party :l18 :l15 :l10', '!ge :l18 :l14', 'call_script dfes_strong :l10 :l15', 'eq reg0 1', 'assign :l14 :l18', 'assign :l13 :l15'),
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
                                  ['!eq :l11 2', *arrput(':l3', TGT, ':l7', 0), *iff(*alive_party(':l10'), f'eq :l4 {NEUTRAL}', 'party_set_ai_behavior :l10 2', 'party_set_ai_initiative :l10 100')]))]
    # ---- 1시간
    all_ = lambda s: loop(':l0', 0, D.N, f'call_script {s} :l0')  # noqa: E731
    B['dfes_tick'] = iff('ge dfes_ver 1', 'val_add dfes_cnt 1', *all_('dfes_step'), 'call_script dfes_villages', *all_('dfes_drive'),
                         *iff('store_mod :l1 dfes_cnt 6', 'eq :l1 0', 'eq dfes_on 1', *all_('dfes_aim')), *iff('store_mod :l1 dfes_cnt 24', 'eq :l1 0', *all_('dfes_sweep')),
                         *iff('eq dfes_on 1', 'gt dfes_appear 0', 'store_mul :l2 dfes_appear 24', 'store_mod :l1 dfes_cnt :l2', 'eq :l1 0', 'call_script dfes_appear_one'),
                         *iff('store_mod :l1 dfes_cnt 24', 'eq :l1 0', 'eq dfes_on 1', *all_('dfes_declare'), *all_('dfes_mend')))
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
    # ---- 영웅 출현: 지도에 없는 생존 영웅(중립 세력) 가운데 하나를 원본 출현 자리에
    spots = [y for n in NATIONS for t, p in n['heroes'] for y in ('try_begin', f'eq :l8 {p}', f'assign :l12 {D.SPOTS[p][0]}', f'assign :l13 {D.SPOTS[p][1]}', 'end_try')]
    can = ['assign :l10 0', *tri(['eq :l6 1', *arr(':l9', ':l3', KILL, ':l5'), 'store_num_parties_destroyed_by_player :l11 :l8', '!gt :l11 :l9', 'store_num_parties_of_template :l11 :l8', '!gt :l11 0', 'assign :l10 1'],
                                 ['eq :l6 0', 'call_script dfes_hero_party :l0 :l5', 'eq reg0 -1', '!troop_slot_ge :l7 8 1', 'call_script unique_hero_can_spawn :l7 :l8', 'eq reg34 1', 'assign :l10 1'])]
    each = lambda *body: loop(':l0', 0, D.N, *base(':l0', ':l3'), *get(':l4', ':l3', STATE), f'eq :l4 {NEUTRAL}', *get(':l14', ':l3', NH), *get(':l6', ':l3', FIELD),  # noqa: E731
                              *loop(':l5', 0, ':l14', *arr(':l7', ':l3', H, ':l5'), *arr(':l8', ':l3', PT, ':l5'), *can, 'eq :l10 1', *body))
    B['dfes_appear_one'] = ['assign :l1 0', *each('val_add :l1 1'),
                            *iff('gt :l1 0', 'store_random_in_range :l2 0 :l1', *each(*iff('eq :l2 0', 'assign :l12 p_town_1', 'assign :l13 18', *spots, 'store_random_in_range :l15 0 :l13', 'val_add :l15 :l12', 'set_spawn_radius 4', 'spawn_around_party :l15 :l8', 'assign :l16 reg0',
                                 'party_template_set_slot :l8 7 :l16', 'str_store_troop_name_link 1 :l7', *get(':l17', ':l3', FAC), 'str_store_faction_name_link 2 :l17', news('n_appear')), 'val_sub :l2 1'))]
    # ---- 국가의 힘(docs/dfes/DFES_04_POWER_REVIEW.md)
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
                            *iff('eq :l7 1', *loop(':l9', P0, P1, 'store_faction_of_party :l10 :l9', 'eq :l10 :l0', 'party_get_slot :l11 :l9 54', *alive_party(':l11'), 'assign :l8 :l9')),
                            *tri(['ge :l8 0', 'assign :l1 5', 'assign :l2 :l8'],
                                 ['gt dfes_push 0', f'!ge :l7 {D.MAXC}', 'is_between :l1 0 4', '!eq :l1 2', '!party_slot_eq :l6 4 14', *since(':l12', 96), '!ge :l12 360', 'call_script dfes_army :l3 :l6', 'assign :l13 reg0', 'assign :l14 -1',
                                  'faction_get_slot :l15 :l0 4', 'faction_get_slot :l16 :l0 5', 'assign :l17 80',
                                  # 하던 공격은 전력이 크게 밀리지 않으면 잇는다
                                  *iff('eq :l15 2', f'is_between :l16 {P0} {P1}', 'store_faction_of_party :l18 :l16', 'store_relation :l19 :l0 :l18', '!ge :l19 0', 'party_get_slot :l20 :l16 54', 'assign :l21 1',
                                       *iff(*alive_party(':l20'), 'store_faction_of_party :l22 :l20', '!eq :l22 :l0', 'assign :l21 0'), 'eq :l21 1', 'call_script dfes_spare :l18', 'eq reg0 0', 'call_script dfes_odds :l13 :l16', 'store_mul :l25 dfes_push 2', 'val_div :l25 3', 'ge reg0 :l25', 'assign :l14 :l16'),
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
                             *tri(['troop_get_slot :l8 :l6 8', 'gt :l8 0', 'store_random_in_range :l9 0 100', f'!ge :l9 {D.ESCAPE}', *release(':l6')],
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
    # '모든 세력' 값을 세력마다 적는다
    B['dfes_heal_all'] = loop(':l0', 0, D.N, *base(':l0', ':l3'), *put(':l3', D.HEAL, 'dfes_heal'))
    B['dfes_reset'] = [f'assign dfes_{k} {d}' for k, d, *_ in OPTS] + ['call_script dfes_heal_all']
    return B


NAMES = ['dfes_load', 'dfes_alive', 'dfes_terr', 'dfes_of_hero', 'dfes_of_party', 'dfes_hero_party', 'dfes_appoint', 'dfes_dismiss', 'dfes_king', 'dfes_found', 'dfes_fall', 'dfes_extinct', 'dfes_sweep', 'dfes_keep', 'dfes_step',
         'dfes_villages', 'dfes_strong', 'dfes_aim', 'dfes_drive', 'dfes_tick', 'dfes_capture', 'dfes_spawn_ok', 'dfes_dead', 'dfes_reset', 'dfes_notice', 'dfes_marshal', 'dfes_appear_one',
         'dfes_of_fac', 'dfes_safe', 'dfes_spare', 'dfes_army', 'dfes_odds', 'dfes_order', 'dfes_assault', 'dfes_nopeace', 'dfes_declare', 'dfes_mend', 'dfes_heal_all', 'dfes_size_of', 'dfes_keep_men']
TEXTS = [('n_found', '{s3}이(가) {s2}을(를) 점령하고 {s1}의 건국을 선포했습니다!'), ('n_appear', '{s2}의 {s1}이(가) 모습을 드러냈습니다.'), ('n_fall', '{s1}은(는) 영토를 모두 잃고 다시 중립 세력이 되었습니다.'), ('n_crisis', '{s1}은(는) 영웅을 모두 잃어 국가 위기에 빠졌습니다.'),
         ('n_decline', '{s1}은(는) 영웅을 모두 잃고 쇠퇴합니다.'), ('n_extinct', '{s1}은(는) 멸망했습니다.'), ('n_siege', '{s1}이(가) {s2}을(를) 포위합니다!')]

