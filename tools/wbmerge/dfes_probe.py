"""DFES 게임 내 판정(18단계 출력에 임시 메뉴, 정식 빌드에 넣지 않음). 사용: py -I -X utf8 dfes_probe.py <18단계 출력> <새 폴더>
야영 메뉴에 'DFES 판정'. 세이브 p23. 결과는 dfesprobe1~9.json(번호 = 기록을 누른 차례)."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from wbfmt import load_names  # noqa: E402
from pf_settings import txt  # noqa: E402
from omcs_probe_kit import q, Out  # noqa: E402
import dfes_data as D  # noqa: E402

src, out = sys.argv[1], sys.argv[2]
assert os.sep + 'modules' + os.sep not in os.path.abspath(out).lower() + os.sep
N = load_names(src)
J = next(i for i, n in enumerate(D.NATIONS) if n['key'] == 'jatu')
A = next(i for i, n in enumerate(D.NATIONS) if n['key'] == 'advent')
S, ELSE = D.S, 'else_try_begin'
sl = lambda k, f: D.BASE + D.W * k + f  # noqa: E731
say = lambda s: f'display_message {q("DFES " + s)}'  # noqa: E731


def siege(k, h):
    """세력 k의 영웅 h를 플레이어에게서 가장 가까운 적 거점 옆에 두고 수비를 10명으로 줄인다. 거점은 칸 60에 적는다."""
    t, pt = D.NATIONS[k]['heroes'][h]
    F = D.NATIONS[k]['fac']
    return ['assign dfes_on 1', 'assign dfes_day 0', 'assign :l1 -1', 'assign :l2 1000000', 'try_for_range :l3 p_town_1 p_village_1', 'store_faction_of_party :l4 :l3', 'is_between :l4 fac_kingdom_1 fac_kingdoms_end', 'party_slot_eq :l3 54 -1',
            f'store_relation :l5 {F} :l4', '!ge :l5 0', 'store_distance_to_party_from_party :l6 :l3 p_main_party', '!ge :l6 :l2', 'assign :l2 :l6', 'assign :l1 :l3', 'end_try',
            'set_spawn_radius 2', f'spawn_around_party :l1 {pt}', 'assign :l7 reg0', f'party_add_members :l7 trp_jatu_warlord 200', 'party_clear :l1', 'party_add_members :l1 trp_farmer 10',
            f'troop_set_slot {S} {sl(k, D.TGT + h)} :l1', 'store_current_day :l8', f'troop_set_slot {S} {sl(k, D.TIME + h)} :l8', f'troop_set_slot {S} {sl(k, 60)} :l1', f'troop_set_slot {S} {sl(k, 61)} :l7', 'str_store_party_name 1 :l1', say('목표 {s1}'), f'troop_set_health {t} 100']


def field(k, f, r):
    return [f'troop_get_slot {r} {S} {sl(k, f)}']


def stat(k):
    F = D.NATIONS[k]['fac']
    nm = D.NATIONS[k]['key']
    hs = [t for t, _ in D.NATIONS[k]['heroes']]
    vs = D.VASSALS[k * 4:k * 4 + 4]
    L, kv = [], {}
    r = 10

    def add(key, ops, val=None):
        nonlocal r
        reg = f':l{r}'
        L.extend([f'assign {reg} -9', *[o.replace('@', reg) for o in ops]])
        kv[f'{nm}_{key}'] = reg
        r += 1
    for key, f in dict(state=D.STATE, hist=D.HIST, alive=D.ALIVE, terr=D.TERR, rob=D.ROB, tgt=D.TGT, castle=60).items():
        add(key, field(k, f, '@'))
    for key, i in dict(on=300, king=11, marshal=8, ai=4, aiobj=5, army=80, t41=41, r77=77, cul=10).items():
        add(key, [f'faction_get_slot @ {F} {i}'])
    for i, t in enumerate(hs + vs):
        for key, z in dict(occ=2, pris=8, party=10, gold=11).items():
            add(f'{"h" if i < len(hs) else "v"}{i}_{key}', [f'troop_get_slot @ {t} {z}'])
        add(f'm{i}', [f'troop_get_slot :l9 {t} 10', 'try_begin', 'gt :l9 0', 'party_is_active :l9', 'party_get_num_companions @ :l9', 'end_try'])
        add(f's{i}', [f'troop_get_slot :l9 {t} 10', 'try_begin', 'gt :l9 0', 'party_is_active :l9', 'party_get_slot @ :l9 4', 'end_try'])
    for i in range(1, 6):
        add(f'rel{i}', [f'store_relation @ {F} fac_kingdom_{i}'])
        add(f'truce{i}', [f'faction_get_slot @ {F} {120 + i}'])
    add('cast_fac', [*field(k, 60, ':l9'), 'store_faction_of_party @ :l9'])
    add('cast_lord', [*field(k, 60, ':l9'), 'party_get_slot @ :l9 7'])
    add('cast_men', [*field(k, 60, ':l9'), 'party_get_num_companions @ :l9'])
    add('vill', ['assign @ 0', 'try_for_range :l9 p_village_1 p_salt_mine', f'store_faction_of_party :l8 :l9', f'eq :l8 {F}', 'val_add @ 1', 'end_try'])
    add('vill61', ['assign @ 0', 'try_for_range :l9 p_village_1 p_salt_mine', f'party_slot_eq :l9 61 {F}', 'val_add @ 1', 'end_try'])
    add('vol', ['assign @ 0', 'try_for_range :l9 p_village_1 p_salt_mine', f'store_faction_of_party :l8 :l9', f'eq :l8 {F}', 'party_get_slot @ :l9 26', 'end_try'])
    add('bands', ['assign @ 0', 'try_for_parties :l9', 'gt :l9 p_spawn_points_end', 'store_faction_of_party :l8 :l9', f'eq :l8 {F}', 'val_add @ 1', 'end_try'])
    add('dup', ['assign @ 0', 'try_for_parties :l9', 'gt :l9 p_spawn_points_end', 'party_is_active :l9', f'party_count_members_of_type :l8 :l9 {hs[0]}', 'gt :l8 0', 'val_add @ 1', 'end_try'])
    return L, kv


def dump():
    L, kv = [], {}
    f = []
    for k in (J, A):
        a, b = stat(k)
        f.append([*a, 'dict_create :l120', f'dict_load_file_json :l120 {q("dfesprobe{reg40}")} 2', 'store_current_hours :l9', f'dict_set_int :l120 {q("hours")} :l9', *[f'dict_set_int :l120 {q(x)} {y}' for x, y in b.items()], f'dict_save_json :l120 {q("dfesprobe{reg40}")}', 'dict_free :l120'])
    return [f'troop_get_slot reg40 {S} 95', 'val_add reg40 1', f'troop_set_slot {S} 95 reg40', *f[0], *f[1], say('기록 {reg40}')]


def kill(k):
    return [x for t, pt in D.NATIONS[k]['heroes'] for x in (f'party_template_set_slot {pt} 6 1', f'call_script dfes_dead {t}')] + [say('영웅 전멸')]


def lose(k):
    return ['try_for_range :l1 p_town_1 p_village_1', 'store_faction_of_party :l2 :l1', f'eq :l2 {D.NATIONS[k]["fac"]}', *field(k, D.ROB, ':l3'), 'call_script give_center_to_faction :l1 :l3', 'end_try', say('영토 상실')]


OPTS = [('sj', '1. 자투 공격', siege(J, 0)), ('sa', '2. 모험가 공격', siege(A, 0)), ('st', '3. 기록', dump()), ('lj', '4. 자투 영토 상실', lose(J)), ('kj', '5. 자투 영웅 전멸', kill(J)), ('la', '6. 모험가 영토 상실', lose(A)), ('ka', '7. 모험가 영웅 전멸', kill(A)),
        ('tk', '8. 1시간 판정', ['call_script dfes_tick', say('판정')]), ('auto', '9. 자유 진행', ['assign dfes_on 1', 'assign dfes_day 0', 'assign dfes_chance 100', 'assign dfes_ratio 50', say('자유 진행')])]
O_ = Out(src, out, N)


def menus(L):
    L[1] = L[1].replace(L[1].strip(), str(int(L[1]) + 1))
    i = next(k for k, x in enumerate(L) if x.startswith('menu_camp '))
    h = L[i].split()
    o = lambda a, b, c: f'mno_omcsq_{a} 0 {txt("{!}" + b)} {O_.blk(c, a)} . '  # noqa: E731
    L += [f'menu_omcsq {h[1]} {txt("{!}DFES 판정")} {h[3]} 0 {len(OPTS) + 1}', ' ' + ''.join(o(*x) for x in OPTS) + o('out', '지도로', ['change_screen_map'])]
    L[i] = L[i][:L[i].rfind(h[-1])] + str(int(h[-1]) + 1)
    L[i + 1] = ' ' + o('go', 'DFES 판정', ['jump_to_menu menu_omcsq']) + L[i + 1].lstrip()
    return L


O_.edit('menus.txt', menus)
O_.edit('quick_strings.txt', O_.strings)
print('선택지', len(OPTS))
