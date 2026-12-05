"""DFES 게임 내 판정 3(정식 빌드에 넣지 않음). 사용: py -I -X utf8 dfes_probe3.py <18단계 출력> <새 폴더>
야영 메뉴에 'DFES 판정'. 13개 세력 동시 건국, 무결성, 대화, 포로, 모병, 쇠퇴, 장기 기록. 결과는 dfesq1~.json."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from wbfmt import load_names  # noqa: E402
from pf_settings import txt  # noqa: E402
from omcs_probe_kit import q, Out  # noqa: E402
import dfes_data as D  # noqa: E402
import dfes_scripts as DS  # noqa: E402

src, out = sys.argv[1], sys.argv[2]
assert os.sep + 'modules' + os.sep not in os.path.abspath(out).lower() + os.sep
N = load_names(src)
S, ELSE = D.S, 'else_try_begin'
KEY = [n['key'] for n in D.NATIONS]
sl = lambda k, f: D.BASE + D.W * k + f  # noqa: E731
say = lambda s: f'display_message {q("DFES " + s)}'  # noqa: E731


def attack(k):
    """세력 k의 첫 영웅 부대를 (4 + 3k)번째 성 무렵에 두고 수비를 10명으로."""
    t, pt = D.NATIONS[k]['heroes'][0]
    F = D.NATIONS[k]['fac']
    return ['assign :l1 -1', f'store_add :l2 p_castle_1 {3 + 2 * k}', 'try_for_range :l3 :l2 p_village_1', 'eq :l1 -1', 'store_faction_of_party :l4 :l3', 'is_between :l4 fac_kingdom_1 fac_kingdoms_end', 'party_slot_eq :l3 54 -1',
            'assign :l5 0', *[x for j in range(D.N) for x in ('try_begin', f'troop_slot_eq {S} {sl(j, D.TGT)} :l3', 'assign :l5 1', 'end_try')], 'eq :l5 0', 'assign :l1 :l3', 'end_try',
            'try_begin', 'gt :l1 0', f'troop_slot_eq {S} {sl(k, D.STATE)} 0', f'party_template_slot_eq {pt} 6 0', 'store_faction_of_party :l4 :l1', f'store_relation :l5 {F} :l4', 'val_min :l5 -20', f'set_relation {F} :l4 :l5',
            f'call_script dfes_hero_party {k} 0', 'assign :l7 reg0', 'try_begin', 'gt :l7 0', 'party_relocate_near_party :l7 :l1 2', ELSE, 'set_spawn_radius 2', f'spawn_around_party :l1 {pt}', 'assign :l7 reg0', 'end_try',
            'party_add_members :l7 trp_hero_adventurer 150', 'party_clear :l1', 'party_add_members :l1 trp_farmer 10', f'troop_set_slot {S} {sl(k, D.TGT)} :l1', 'store_current_day :l8', f'troop_set_slot {S} {sl(k, D.TIME)} :l8', 'end_try']


def stat():
    L = [f'troop_get_slot reg40 {S} 95', 'val_add reg40 1', f'troop_set_slot {S} 95 reg40', 'dict_create :l120', 'store_current_hours :l9', f'dict_set_int :l120 {q("h")} :l9']
    put = lambda key, reg: f'dict_set_int :l120 {q(key)} {reg}'  # noqa: E731
    for k, n in enumerate(D.NATIONS):
        F = n['fac']
        hs = [t for t, _ in n['heroes']] if not n.get('field') else []
        vs = D.VASSALS[k * 4:k * 4 + 4]
        ls = hs + vs
        for key, f in dict(st=D.STATE, hist=D.HIST, al=D.ALIVE, te=D.TERR).items():
            L += [f'troop_get_slot :l1 {S} {sl(k, f)}', put(f'{n["key"]}.{key}', ':l1')]
        L += [f'faction_get_slot :l1 {F} 11', put(f'{n["key"]}.king', ':l1'), f'faction_get_slot :l1 {F} 8', put(f'{n["key"]}.mar', ':l1'), f'faction_get_slot :l1 {F} 4', put(f'{n["key"]}.ai', ':l1')]
        # 군대 수·포로 수·인원·어긋남(비트): 1 선두 아님, 2 세력 다름, 4 국가인데 영주 아님, 8 국가가 아닌데 영주
        L += ['assign :l10 0', 'assign :l11 0', 'assign :l12 0', 'assign :l13 0']
        for t in ls:
            alive = f'party_template_slot_eq {dict(n["heroes"])[t]} 6 0' if t in hs else 'eq 1 1'
            L += [f'troop_get_slot :l14 {t} 10', f'troop_get_slot :l15 {t} 2', f'troop_get_slot :l16 {S} {sl(k, D.STATE)}',
                  'try_begin', 'eq :l15 2', 'gt :l14 0', 'party_is_active :l14', 'val_add :l10 1', 'party_get_num_companions :l17 :l14', 'val_add :l12 :l17',
                  'try_begin', 'party_stack_get_troop_id :l18 :l14 0', f'!eq :l18 {t}', 'val_or :l13 1', 'end_try', 'try_begin', 'store_faction_of_party :l18 :l14', f'!eq :l18 {F}', 'val_or :l13 2', 'end_try', 'end_try',
                  'try_begin', 'eq :l15 2', f'troop_slot_ge {t} 8 0', 'val_add :l11 1', 'end_try',
                  'try_begin', 'is_between :l16 1 3', alive, '!eq :l15 2', 'val_or :l13 4', 'end_try', 'try_begin', '!is_between :l16 1 3', 'eq :l15 2', 'val_or :l13 8', 'end_try']
        L += [put(f'{n["key"]}.army', ':l10'), put(f'{n["key"]}.pris', ':l11'), put(f'{n["key"]}.men', ':l12'), put(f'{n["key"]}.bad', ':l13')]
        # 전쟁 중인 왕국 수(기존, DFES), 세력 부대 수, 마을·모병
        L += ['assign :l10 0', 'try_for_range :l1 fac_player_supporters_faction fac_kingdoms_end', 'faction_slot_eq :l1 21 0', f'store_relation :l2 {F} :l1', '!ge :l2 0', 'val_add :l10 1', 'end_try', put(f'{n["key"]}.war', ':l10'),
              'assign :l10 0', 'try_for_parties :l1', 'gt :l1 p_spawn_points_end', 'party_is_active :l1', 'store_faction_of_party :l2 :l1', f'eq :l2 {F}', 'val_add :l10 1', 'end_try', put(f'{n["key"]}.bands', ':l10'),
              'assign :l10 0', 'assign :l11 0', 'assign :l12 0', 'try_for_range :l1 p_village_1 p_salt_mine', 'store_faction_of_party :l2 :l1', f'eq :l2 {F}', 'val_add :l10 1', 'call_script update_npc_volunteer_troops_in_village :l1', 'call_script pf_update_volunteer_troops_in_village_new :l1',
              'party_get_slot :l3 :l1 92', f'faction_get_slot :l4 {F} 41', 'try_begin', 'gt :l3 0', *([x for x in ('assign :l5 0', *[y for i in range(5) for y in ('try_begin', f'faction_slot_eq {F} {41 + i} :l3', 'assign :l5 1', 'end_try')], 'try_begin', 'eq :l5 1', 'val_add :l11 1', ELSE, 'val_add :l12 1', 'end_try')]), 'end_try', 'end_try',
              put(f'{n["key"]}.vil', ':l10'), put(f'{n["key"]}.vok', ':l11'), put(f'{n["key"]}.vno', ':l12')]
        # 거점 주인이 다른 세력인 곳
        L += ['assign :l10 0', 'try_for_range :l1 p_town_1 p_village_1', 'store_faction_of_party :l2 :l1', f'eq :l2 {F}', 'party_get_slot :l3 :l1 7', '!eq :l3 trp_player', 'try_begin', '!gt :l3 0', 'val_add :l10 100', ELSE, 'store_faction_of_troop :l4 :l3', f'!eq :l4 {F}', 'val_add :l10 1', 'end_try', 'end_try', put(f'{n["key"]}.own', ':l10')]
    L += ['assign :l20 0', 'try_for_range :l1 p_village_1 p_salt_mine', 'store_faction_of_party :l2 :l1', 'party_get_slot :l3 :l1 61', 'assign :l4 0', 'try_begin', 'is_between :l2 fac_rebel_peasants fac_dragon_knights', f'faction_slot_eq :l2 {D.FAC_ON} 1', 'assign :l4 1', 'end_try',
          'try_begin', 'eq :l4 1', '!eq :l3 :l2', 'val_add :l20 1', ELSE, 'eq :l4 0', '!is_between :l3 fac_kingdom_1 fac_kingdoms_end', 'val_add :l20 100', 'end_try', 'end_try', put('badculture', ':l20')]
    for i in range(0, 6):
        f = 'fac_player_supporters_faction' if i == 0 else f'fac_kingdom_{i}'
        L += ['assign :l20 0', 'try_for_range :l1 p_town_1 p_village_1', 'store_faction_of_party :l2 :l1', f'eq :l2 {f}', 'val_add :l20 1', 'end_try', put(f'K{i}', ':l20'), f'faction_get_slot :l20 {f} 21', put(f'K{i}s', ':l20')]
    L += [x for key, f in (('attack', 90), ('defend', 91), ('declare', 92), ('assault', 94)) for x in (f'troop_get_slot :l20 {S} {f}', put(key, ':l20'))]
    return L + [f'dict_save_json :l120 {q("dfesq{reg40}")}', 'dict_free :l120', say('기록 {reg40}')]


def first_nation(then):
    out_ = ['assign :l50 -1', f'try_for_range :l51 0 {D.N - 1}', 'eq :l50 -1', *DS.base(':l51', ':l52'), *DS.get(':l53', ':l52', D.STATE), 'eq :l53 1', *DS.get(':l54', ':l52', D.FAC), 'faction_get_slot :l55 :l54 11', 'troop_get_slot :l56 :l55 10', 'gt :l56 0', 'party_is_active :l56', 'party_get_attached_to :l57 :l56', '!ge :l57 0', 'assign :l50 :l51', 'end_try']
    return [*out_, 'try_begin', 'ge :l50 0', *DS.base(':l50', ':l52'), *DS.get(':l54', ':l52', D.FAC), 'faction_get_slot :l55 :l54 11', 'troop_get_slot :l56 :l55 10', 'str_store_troop_name 1 :l55', *then, 'end_try']


king = first_nation(['call_script change_player_relation_with_troop :l55 60', 'set_relation :l54 fac_player_supporters_faction 10', 'set_relation :l54 fac_player_faction 10', 'party_relocate_near_party :l56 p_main_party 1', say('만남 {s1}'), 'change_screen_map', 'start_encounter :l56'])
cap = first_nation(['party_remove_members :l56 :l55 1', 'party_clear :l56', 'remove_party :l56', 'troop_set_slot :l55 10 -1', 'troop_set_slot :l55 8 p_main_party', 'party_add_prisoners p_main_party :l55 1', say('포로 {s1}')])
ROB = 'fac_kingdom_5'
free = ['try_for_range :l1 p_town_1 p_salt_mine', 'store_faction_of_party :l2 :l1', 'eq :l2 fac_player_supporters_faction', f'call_script give_center_to_faction :l1 {ROB}', 'party_set_slot :l1 7 -1', 'end_try', 'call_script deactivate_player_faction', 'assign players_kingdom 0', 'assign player_right_to_rule 0', 'try_for_range :l1 p_town_1 p_salt_mine', 'party_slot_eq :l1 7 trp_player', 'party_set_slot :l1 7 -1', 'end_try', 'assign g_player_court -1', say('무소속')]
weak = first_nation(['set_relation :l54 fac_player_supporters_faction -50', 'set_relation :l54 fac_player_faction -50', 'party_clear :l56', 'party_add_leader :l56 :l55', 'party_add_members :l56 trp_farmer 3', 'troop_set_health :l55 30', 'party_set_ai_behavior :l56 0', 'party_relocate_near_party :l56 p_main_party 1', say('약한 국왕 {s1}')])
fall = ['assign reg1 players_kingdom', f'troop_set_slot {S} 93 players_kingdom', 'try_for_range :l1 p_town_1 p_village_1', 'store_faction_of_party :l2 :l1', 'eq :l2 players_kingdom', f'call_script give_center_to_faction :l1 {ROB}', 'party_set_slot :l1 7 -1', 'end_try', say('나라 상실 {reg1}')]
siege = first_nation(['set_relation :l54 fac_player_supporters_faction -50', 'set_relation :l54 fac_player_faction -50', 'assign :l60 -1', 'try_for_range :l61 p_castle_1 p_village_1', 'store_faction_of_party :l62 :l61', 'eq :l62 :l54', 'assign :l60 :l61', 'end_try', 'gt :l60 0',
                      'try_for_parties :l63', 'party_is_active :l63', 'party_get_attached_to :l64 :l63', 'eq :l64 :l60', 'party_detach :l63', 'party_relocate_near_party :l63 p_town_1 5', 'end_try', 'party_clear :l60', 'party_add_members :l60 trp_farmer 5', 'party_relocate_near_party p_main_party :l60 1', 'str_store_party_name 2 :l60', say('공성 {s2}')])
me = [f'troop_get_slot :l1 {S} 93', 'try_begin', 'gt players_kingdom 0', 'assign :l1 players_kingdom', 'end_try', 'faction_get_slot :l2 :l1 11', 'assign reg10 -99', 'assign reg11 -99', 'try_begin', 'gt :l1 0', 'store_relation reg10 fac_player_faction :l1', 'store_relation reg11 fac_player_supporters_faction :l1', 'end_try', 'display_message ' + q('DFES 주군국 관계 {reg10} {reg11}'), 'assign reg1 players_kingdom', 'store_relation reg2 fac_player_faction fac_singalians', 'store_relation reg3 fac_player_supporters_faction fac_singalians', f'faction_get_slot reg4 fac_singalians {D.FAC_ON}', f'troop_get_slot reg5 {S} {sl(0, D.STATE)}', 'assign reg6 player_has_homage', 'troop_get_slot reg7 trp_hero_burilgi 8', 'troop_get_slot reg8 trp_hero_burilgi 2', 'store_relation reg9 fac_player_faction fac_kingdom_1',
      'display_message ' + q('DFES 소속 {reg1} 관계 {reg2} {reg3} 켜짐 {reg4} 상태 {reg5} 서약 {reg6} 포로 {reg7} 신분 {reg8} 왕국 {reg9}')]
# 뱀 교단이 국가면 그 봉신으로(주간 관계 상한 확인): 관계 20
vow = ['try_begin', 'faction_slot_eq fac_snake_cult 300 1', 'assign players_kingdom fac_snake_cult', 'assign player_has_homage 1', f'troop_set_slot {S} 93 fac_snake_cult', *[f'set_relation fac_snake_cult {f} 20' for f in ('fac_player_faction', 'fac_player_supporters_faction')], say('교단 봉신'), ELSE, say('교단은 국가가 아님'), 'end_try']
OPTS = [('all', '1. 모두 공격', ['assign dfes_on 1', 'assign dfes_day 0', *[x for k in range(D.N) for x in attack(k)], say('모두 공격')]), ('fr', '2. 무소속으로', free), ('st', '3. 기록', [*stat(), *me]), ('kg', '4. 국왕과 만남', king),
        ('wk', '5. 약한 국왕', weak), ('fl', '6. 나라 상실', fall), ('sg', '7. 공성', siege), ('df', '8. 기본 설정으로 켬', ['call_script dfes_reset', 'assign dfes_on 1', say('켬')]), ('vs', '10. 교단 봉신', vow), ('out', '9. 지도로', ['change_screen_map'])]
O_ = Out(src, out, N)


def menus(L):
    L[1] = L[1].replace(L[1].strip(), str(int(L[1]) + 1))
    i = next(k for k, x in enumerate(L) if x.startswith('menu_camp '))
    h = L[i].split()
    o = lambda a, b, c: f'mno_omcsq_{a} 0 {txt("{!}" + b)} {O_.blk(c, a)} . '  # noqa: E731
    L += [f'menu_omcsq {h[1]} {txt("{!}DFES 판정")} {h[3]} 0 {len(OPTS)}', ' ' + ''.join(o(*x) for x in OPTS)]
    L[i] = L[i][:L[i].rfind(h[-1])] + str(int(h[-1]) + 1)
    L[i + 1] = ' ' + o('go', 'DFES 판정', ['jump_to_menu menu_omcsq']) + L[i + 1].lstrip()
    return L




def quiet(L):      # 장기 진행용: 무작위 사건·주간 예산 화면을 막는다
    from wbfmt import parse_block, block_tokens
    from port_items import OPC
    rnd = {i for i, n in enumerate(N['menu']) if 'random_event' in n}
    n = 0
    for k in range(2, len(L)):
        t = L[k].split()
        if not t:
            continue
        ops, _ = parse_block(t, 1)
        if any((o[0] == OPC['jump_to_menu'] and (o[1][0] & 0xFFFFFF) in rnd) or (o[0] == OPC['start_presentation'] and 'budget' in N['prsnt'][o[1][0] & 0xFFFFFF]) for o in ops):
            n += 1
            L[k] = t[0] + '  ' + ' '.join(block_tokens([[OPC['eq'], [1, 0]]] + ops)) + ' '
    print('막은 트리거', n)
    return L


def safe(L):      # 지도 부대가 플레이어를 무시한다
    from wbfmt import parse_block, block_tokens
    from pf_hooks import assemble
    i = next(k for k, x in enumerate(L) if x.split() == ['dfes_tick', '-1']) + 1
    ops, _ = parse_block(L[i].split(), 0)
    L[i] = ' ' + ' '.join(block_tokens(assemble(['try_for_parties :l70', 'gt :l70 p_spawn_points_end', 'party_is_active :l70', 'party_ignore_player :l70 3', 'end_try'], O_.amod, 'safe') + ops)) + ' '
    return L


def hush(L):
    from wbfmt import parse_block, block_tokens
    from port_items import OPC
    i = next(k for k, x in enumerate(L) if x.split() == ['add_notification_menu', '-1']) + 1
    ops, _ = parse_block(L[i].split(), 0)
    L[i] = ' ' + ' '.join(block_tokens([ops[0], [OPC['eq'], [1, 0]]] + ops[1:] if ops[0][0] == OPC['try_begin'] else ops[:4] + [ops[4], [OPC['eq'], [1, 0]]] + ops[5:])) + ' '
    return L


def count(L):      # 횟수 세기와 10일마다 저절로 기록
    from wbfmt import parse_block, block_tokens
    from pf_hooks import assemble
    add = lambda f: [f'troop_get_slot :l99 {S} {f}', 'val_add :l99 1', f'troop_set_slot {S} {f} :l99']  # noqa: E731

    def tail(n, lines):
        i = next(k for k, x in enumerate(L) if x.split() == [n, '-1']) + 1
        ops, _ = parse_block(L[i].split(), 0)
        L[i] = ' ' + ' '.join(block_tokens(ops + assemble(lines, O_.amod, n))) + ' '
    tail('dfes_order', ['try_begin', 'ge :l3 0', 'eq :l1 2', *add(90), 'else_try_begin', 'ge :l3 0', 'eq :l1 5', *add(91), 'end_try'])
    tail('dfes_assault', ['try_begin', 'eq :l3 1', *add(94), 'end_try'])
    tail('diplomacy_start_war_between_kingdoms', ['try_begin', 'is_between :l0 fac_rebel_peasants fac_dragon_knights', *add(92), 'end_try'])
    tail('dfes_tick', ['store_mod :l1 dfes_cnt 240', 'eq :l1 0', 'eq dfes_on 1', *stat()])
    return L


if len(sys.argv) > 3:
    O_.edit('scripts.txt', count)
    O_.edit('simple_triggers.txt', quiet)
    O_.edit('scripts.txt', hush)
    O_.edit('scripts.txt', safe)
O_.edit('menus.txt', menus)
O_.edit('quick_strings.txt', O_.strings)
print('선택지', len(OPTS))
