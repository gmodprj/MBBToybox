"""외교(DPL) 20단계: DFES 확장(docs/dpl/README.md 4-3절).

DFES 자료에 새 영웅을 더하고 처치 기록 칸·영주 구간을 바꿔 DFES 스크립트를 다시 만든다(같은 이름 본문 교체, 번호 유지).
고친 본문에 규칙 훅(공격 목표 우선, 공격 확률, 강화 금지, 건국·재중립·불러오기·시간 순환)을 끼운다.
새 스크립트: 예비 영주(보충·이름·해제), 새 영웅 처치 판정, 규칙 판정."""
import contextlib
import copy

import dfes_data as D
import dfes_dsl
import dfes_state
import dfes_raid
import dfes_hooks
import dfes_power
import dfes_view
import dfes_scripts as DS
import dpl_data as DD
import dpl_colors as DC
from dfes_dsl import base, get, put, arr, arrput, tri, iff, loop, alive_party, realm, ELSE, P0, P1, PSF  # noqa: F401
from port_items import PortError

MODS = [D, dfes_dsl, dfes_state, dfes_raid, dfes_hooks, dfes_power, dfes_view]
S = DD.S


def nations():
    """새 영웅을 더한 NATIONS(복사본)."""
    out = copy.deepcopy(D.NATIONS)
    for (k, i, _), t, p in zip(DD.HEROES, DD.HERO_TRP, DD.HERO_PT):
        out[DD.KEY[k]]['heroes'].append((t, p))
    for n in out:
        if len(n['heroes']) != 3:
            raise ValueError(f'{n["key"]} 영웅 {len(n["heroes"])}명')
    return out


@contextlib.contextmanager
def extended():
    """DFES 모듈들의 자료를 잠시 바꾼다(NATIONS·SPOTS·MEN·KILL·LORDS). 끝나면 되돌린다."""
    nat = nations()
    spots, men = dict(D.SPOTS), dict(D.MEN)
    for n in nat:
        p0 = n['heroes'][0][1]
        for _, p in n['heroes'][len(n['heroes']) - len(DD.NEW.get(n['key'], [])):]:
            spots[p] = D.SPOTS[p0]
            if p0 in D.MEN:
                men[p] = D.MEN[p0]
    lords = tuple(dfes_dsl.LORDS) + ((DD.HERO_TRP[0], S),)
    new = dict(NATIONS=nat, SPOTS=spots, MEN=men, KILL=DD.KILL, LORDS=lords)
    old = [(m, k, getattr(m, k)) for m in MODS for k in new if hasattr(m, k)]
    try:
        for m, k, _ in old:
            setattr(m, k, new[k])
        yield nat
    finally:
        for m, k, v in old:
            setattr(m, k, v)


def insert_after(body, anchor, lines, name):
    hit = [i for i, x in enumerate(body) if x == anchor]
    if len(hit) != 1:
        raise ValueError(f'{name}: {anchor} 자리 {len(hit)}개')
    return body[:hit[0] + 1] + lines + body[hit[0] + 1:]


def replace_one(body, anchor, lines, name):
    hit = [i for i, x in enumerate(body) if x == anchor]
    if len(hit) != 1:
        raise ValueError(f'{name}: {anchor} 자리 {len(hit)}개')
    return body[:hit[0]] + lines + body[hit[0] + 1:]


def found_truce(body):
    """건국 휴전 칸 30 → 20. DFES(19단계)에서는 30일 휴전이지만 이 단계는 21~40을 무역으로 읽는다."""
    hit = [i for i, x in enumerate(body) if x.startswith('faction_set_slot ') and x.split()[-1] == '30']
    if len(hit) != 4:
        raise PortError(f'dfes_found: 휴전 30을 쓰는 줄이 넷이 아니라 {len(hit)}개')
    return [x[:-2] + '20' if i in hit else x for i, x in enumerate(body)]


def prio(att, tgt, dist):
    return [f'call_script dpl_prio {att} {tgt}', 'try_begin', 'eq reg0 1', f'val_div {dist} 2', 'end_try']


def dfes_bodies(banner0):
    """확장 자료로 다시 만든 DFES 스크립트 본문(이름 → 기호 줄)."""
    with extended():
        B = DS.scripts(banner0)
    # 새 영웅만 고르는 출현(원본 dfes_appear_one과 같은 본문에 병종 구간 판정을 더함). dpl_patch가 꺼내 새 스크립트로 붙인다
    hit = [i for i, x in enumerate(B['dfes_appear_one']) if x == 'eq :l10 1']
    if len(hit) != 2:
        raise ValueError(f'dfes_appear_one: eq :l10 1 자리 {len(hit)}개')
    ap = list(B['dfes_appear_one'])
    for i in reversed(hit):
        ap.insert(i + 1, f'is_between :l7 {DD.HERO_TRP[0]} {DD.POOL[0]}')
    B['dpl_appear_new'] = ap
    # 중립 영웅의 공격: 확률(P3), 목표 거리(P2·P4)
    B['dfes_aim'] = replace_one(B['dfes_aim'], '!ge :l9 dfes_chance', ['call_script dpl_chance :l0', '!ge :l9 reg0'], 'dfes_aim')
    B['dfes_aim'] = insert_after(B['dfes_aim'], 'store_distance_to_party_from_party :l18 :l15 :l10', prio(':l12', ':l16', ':l18'), 'dfes_aim')
    B['dfes_order'] = insert_after(B['dfes_order'], 'store_distance_to_party_from_party :l20 :l9 :l6', prio(':l0', ':l18', ':l20'), 'dfes_order')
    # 점령군 보정: 중립 영웅 구간(H) 판정은 P 구간의 새 영웅을 빼므로 지운다(뒤의 영웅별 분기가 같은 일을 한다)
    B['dfes_keep_men'] = replace_one(B['dfes_keep_men'], 'is_between :l0 trp_hero_burilgi trp_omen_seeker', [], 'dfes_keep_men')
    B['dfes_nopeace'] +=['call_script dpl_nopeace :l0 :l1', *iff('eq reg0 1', 'assign :l2 1'), 'assign reg0 :l2']
    B['dfes_found'] = found_truce(B['dfes_found']) + ['call_script dpl_found :l0']
    B['dfes_fall'] += ['call_script dpl_release :l0']
    B['dfes_load'] += ['call_script dpl_load']
    B['dfes_tick'] += ['call_script dpl_tick']
    return B


# ------------------------------------------------------------------ 새 스크립트
def fac_of(k):
    return D.NATIONS[k]['fac']


def is_fac(var, ks):
    """var가 세력 목록 ks 가운데 하나(or 사슬)."""
    return [f'or:eq {var} {fac_of(k)}' for k in ks[:-1]] + [f'eq {var} {fac_of(ks[-1])}']


def is_dfes_fac(var):
    return is_fac(var, list(range(D.N)))


def scripts():
    B = {}
    news = lambda key, c=D.COLOR_NEWS: f'display_log_message qstr_dpl_{key} {c}'  # noqa: E731
    # ---- 규칙 판정
    # <공격 세력> <대상 세력> → reg0 1: 공격 목표 거리를 절반으로 본다
    B['dpl_prio'] = ['store_script_param :l0 1', 'store_script_param :l1 2', 'assign :l2 0',
                     *iff('eq dpl_p2 1', *is_fac(':l0', DD.CRUSADERS), *is_fac(':l1', DD.CULTS), 'assign :l2 1'),
                     *iff('eq dpl_p4 1', *is_fac(':l0', DD.EXPED), *is_dfes_fac(':l1'), 'assign :l2 1'), 'assign reg0 :l2']
    # <k> → reg0 6시간마다 공격 확률(P3: 이단자·뱀 교단 2배)
    B['dpl_chance'] = ['store_script_param_1 :l0', 'assign :l1 dfes_chance',
                       *iff('eq dpl_p3 1', *[f'or:eq :l0 {k}' for k in DD.CULTS[:-1]], f'eq :l0 {DD.CULTS[-1]}', 'val_mul :l1 2', 'val_min :l1 100'), 'assign reg0 :l1']
    # <세력> <세력> → reg0 1: 규칙이 강화·조약을 막는다(DFES가 꺼져 있으면 0)
    pair = lambda xs, ys: iff(*is_fac(':l0', xs), *is_fac(':l1', ys), 'assign :l2 1')  # noqa: E731
    B['dpl_nopeace'] = ['store_script_param :l0 1', 'store_script_param :l1 2', 'assign :l2 0',
                        *iff('eq dfes_on 1',
                             *iff('eq dpl_p2 1', *pair(DD.CRUSADERS, DD.CULTS), *pair(DD.CULTS, DD.CRUSADERS)),
                             *iff('eq dpl_p3 1', *is_fac(':l0', DD.CULTS), 'assign :l2 1'), *iff('eq dpl_p3 1', *is_fac(':l1', DD.CULTS), 'assign :l2 1'),
                             # P4: 원정대와 다른 DFES 세력은 강화하지 않는다(강화하면 다음 날 dpl_rules가 다시 선전포고한다)
                             *[x for a, b in ((':l0', ':l1'), (':l1', ':l0')) for x in iff('eq dpl_p4 1', *is_fac(a, DD.EXPED), *is_dfes_fac(b), 'assign :l2 1')],
                             *iff('eq dpl_p1 1', *[x for a, b in ((':l0', ':l1'), (':l1', ':l0')) for x in iff(f'eq {a} {fac_of(DD.SINGAL)}', f'eq {b} {DD.DSHAR}', 'assign :l2 0')])),
                        'assign reg0 :l2']
    # ---- 예비 영주
    # <예비 순번 j> 이름을 다시 쓴다(슬롯 값으로). 이름 = 앞 음절(순번 // 5) + 뒤 음절(순번 % 5). 빠른 문자열은 번호 산술 대신 분기로 고른다
    syl = tri(*[[f'eq :l4 {k}', *tri(*[[f'eq :l7 {a}', f'str_store_string 2 qstr_dpl_sy_{k}_f_{a}'] for a in range(len(DD.SYL[n['key']][0]))]),
                 *tri(*[[f'eq :l8 {b}', f'str_store_string 3 qstr_dpl_sy_{k}_b_{b}'] for b in range(len(DD.SYL[n['key']][1]))])] for k, n in enumerate(D.NATIONS)])
    B['dpl_name'] = ['store_script_param_1 :l0', f'store_add :l1 :l0 {DD.NAME_AT}', f'troop_get_slot :l2 {S} :l1', f'store_add :l3 :l0 {DD.POOL[0]}',
                     *tri(['gt :l2 0', 'val_sub :l2 1', 'store_div :l4 :l2 100', 'store_mod :l5 :l2 100', 'store_div :l7 :l5 5', 'store_mod :l8 :l5 5', *syl,
                           'str_store_string 1 qstr_dpl_nm_fmt', 'troop_set_name :l3 1', 'troop_set_plural_name :l3 1'],
                          ['troop_set_name :l3 qstr_dpl_pool_name', 'troop_set_plural_name :l3 qstr_dpl_pool_name'])]
    elite = [y for k, n in enumerate(D.NATIONS) for y in iff(f'eq :l1 {k}', f'assign :l9 trp_{n["elite"][0]}')]
    # <예비 순번 j> <k>: 그 나라 영주로 임명
    B['dpl_appoint'] = ['store_script_param :l0 1', 'store_script_param :l1 2', f'store_add :l2 :l0 {DD.POOL[0]}', *base(':l1', ':l3'), *get(':l4', ':l3', D.FAC),
                        f'store_add :l5 :l1 {DD.COUNT_AT}', f'troop_get_slot :l6 {S} :l5', 'store_add :l7 :l6 1', f'troop_set_slot {S} :l5 :l7',
                        'store_mod :l6 :l6 30', 'store_mul :l7 :l1 100', 'val_add :l7 :l6', 'val_add :l7 1', f'store_add :l8 :l0 {DD.NAME_AT}', f'troop_set_slot {S} :l8 :l7',
                        'call_script dpl_name :l0',
                        # 장비: 그 세력 정예 병종의 것
                        # troop_clear_inventory는 가방만 비우므로 착용 칸(0~9)을 먼저 비운다
                        'assign :l9 -1', *elite, *loop(':l11', 0, 10, 'troop_set_inventory_slot :l2 :l11 -1'), 'troop_clear_inventory :l2', 'troop_get_inventory_capacity :l10 :l9',
                        *loop(':l11', 0, ':l10', 'troop_get_inventory_slot :l12 :l9 :l11', 'ge :l12 0', 'troop_get_inventory_slot_modifier :l13 :l9 :l11', 'troop_add_item :l2 :l12 :l13'),
                        'troop_equip_items :l2', 'troop_set_faction :l2 :l4', 'call_script dfes_appoint :l2 :l1 -1',
                        # 부대: 그 나라 거점 가운데 번호가 가장 낮은 곳 근처
                        'assign :l14 -1', *loop(':l15', P0, P1, 'eq :l14 -1', 'store_faction_of_party :l16 :l15', 'eq :l16 :l4', 'assign :l14 :l15'),
                        *iff('ge :l14 0', 'call_script create_kingdom_hero_party :l2 :l14', *iff('gt pout_party 0', 'call_script party_set_ai_state pout_party 7 :l14')),
                        'str_store_troop_name_link 1 :l2', 'str_store_faction_name_link 2 :l4', news('n_lord')]
    # 하루 <k>: 영주 수가 목표보다 적으면 한 명(DFES가 켜져 있을 때만. 꺼져 있는 동안 다음 보충일도 밀리지 않는다)
    lords_of = ['assign :l20 0', *[x for a, b in dfes_dsl.LORDS + ((DD.HERO_TRP[0], S),) for x in loop(':l21', a, b, 'troop_slot_eq :l21 2 2', 'store_faction_of_troop :l22 :l21', 'eq :l22 :l4', 'val_add :l20 1')]]
    B['dpl_pool_day'] = ['store_script_param_1 :l0', *base(':l0', ':l3'), *get(':l4', ':l3', D.FAC), *get(':l5', ':l3', D.STATE),
                         *iff('eq dpl_pool 1', 'eq dfes_on 1', f'eq :l5 {D.NATION}', 'store_current_day :l6', f'store_add :l7 :l0 {DD.POOL_DAY}', f'troop_get_slot :l8 {S} :l7', 'ge :l6 :l8',
                              'store_add :l9 :l6 dpl_pool_days', f'troop_set_slot {S} :l7 :l9',
                              'call_script dfes_terr :l0', f'store_mul :l10 reg0 {DD.POOL_PER}', f'val_min :l10 {DD.MAX_POOL}', *lords_of, '!ge :l20 :l10',
                              'assign :l11 -1', *loop(':l12', 0, DD.N_POOL, 'eq :l11 -1', f'store_add :l13 :l12 {DD.NAME_AT}', f'troop_slot_eq {S} :l13 0', f'store_add :l14 :l12 {DD.POOL[0]}',
                                                       '!troop_slot_eq :l14 2 2', 'troop_get_slot :l15 :l14 10', 'assign :l16 1', *iff(*alive_party(':l15'), 'assign :l16 0'), 'eq :l16 1', 'assign :l11 :l12'),
                              'ge :l11 0', 'call_script dpl_appoint :l11 :l0')]
    # <k>: 나라가 무너지면 지금도 그 나라에 속한 예비 영주를 거둔다(다른 나라로 옮겨 간 사람은 그대로)
    B['dpl_release'] = ['store_script_param_1 :l0', 'store_mul :l1 :l0 100', 'val_add :l1 1', 'store_add :l2 :l1 99', *base(':l0', ':l7'), *get(':l8', ':l7', D.FAC),
                        *loop(':l3', 0, DD.N_POOL, f'store_add :l4 :l3 {DD.NAME_AT}', f'troop_get_slot :l5 {S} :l4', 'is_between :l5 :l1 :l2', f'store_add :l6 :l3 {DD.POOL[0]}',
                              'store_faction_of_troop :l9 :l6', 'eq :l9 :l8', 'call_script dfes_dismiss :l6 1', f'troop_set_slot {S} :l4 0', 'troop_set_faction :l6 fac_commoners', 'call_script dpl_name :l3')]
    # ---- 새 영웅(이단자 제외): 플레이어가 부대를 격파하면 영구 이탈
    hero_ck = []
    for i, ((k, _, _), t, p) in enumerate(zip(DD.HEROES, DD.HERO_TRP, DD.HERO_PT)):
        if D.NATIONS[DD.KEY[k]].get('field'):
            continue
        hero_ck += iff(f'party_template_slot_eq {p} 6 0', f'store_num_parties_destroyed_by_player :l1 {p}', f'troop_get_slot :l2 {S} {DD.HERO_KILL + i}', 'gt :l1 :l2',
                       f'party_template_set_slot {p} 6 1', f'party_count_prisoners_of_type :l3 p_main_party {t}', *iff('gt :l3 0', f'party_remove_prisoners p_main_party {t} 1'),
                       f'call_script dfes_dead {t}', f'str_store_troop_name_link 1 {t}', news('n_hero_gone', D.COLOR_BAD))
    B['dpl_hero_check'] = hero_ck
    # ---- 불러오기: 처음이면 초깃값, 처치 칸 옮기기, 예비 영주 이름
    init_hero = []
    for i, ((k, _, _), t, p) in enumerate(zip(DD.HEROES, DD.HERO_TRP, DD.HERO_PT)):
        kk = DD.KEY[k]
        b = D.BASE + D.W * kk
        idx = len(D.NATIONS[kk]['heroes']) + DD.NEW[k].index(DD.HEROES[i][2])
        init_hero += [f'store_num_parties_destroyed_by_player :l1 {p}', f'troop_set_slot {S} {DD.HERO_KILL + i} :l1']
        if D.NATIONS[kk].get('field'):
            init_hero += [f'troop_set_slot {D.S} {b + DD.KILL + idx} :l1']
    move = [x for k in range(D.N) for j in range(2) for x in iff(f'troop_slot_eq {D.S} {D.BASE + D.W * k + DD.KILL + j} 0', f'troop_get_slot :l1 {D.S} {D.BASE + D.W * k + 16 + j}',
                                                                 f'troop_set_slot {D.S} {D.BASE + D.W * k + DD.KILL + j} :l1')]
    B['dpl_load'] = [*iff('!ge dpl_ver 1', 'assign dpl_ver 1', *[f'assign dpl_{k} {d}' for k, d, _ in DD.OPTS], f'assign dpl_pool_days {DD.POOL_DAYS[0]}', *move, *init_hero,
                          *loop(':l1', DD.HERO_TRP[0], S, *[f'troop_set_slot :l1 {s} -1' for s in (8, 10, 12, 30, 31, 32, 33, 34, 38, 154)], 'troop_set_slot :l1 2 0', 'troop_set_note_available :l1 0')),
                     *loop(':l1', 0, DD.N_POOL, 'call_script dpl_name :l1'), *DC.load_ops()]      # 세력 색은 세이브에 들어 있어 불러올 때마다 맞춘다
    # 건국 직후 <k>: 첫 보충일, 규칙을 바로 적용
    B['dpl_found'] = ['store_script_param_1 :l0', 'store_current_day :l1', 'val_add :l1 1', f'store_add :l2 :l0 {DD.POOL_DAY}', f'troop_set_slot {S} :l2 :l1', 'call_script dpl_rules']
    # ---- 시간 순환(dfes_tick 끝)
    B['dpl_tick'] = [*iff('ge dpl_ver 1', 'val_add dpl_cnt 1', 'call_script dpl_hero_check', 'call_script dpl_envoy',
                          *iff('eq dfes_on 1', 'eq dfes_appear 0', 'store_mod :l1 dfes_cnt 168', 'eq :l1 0', 'call_script dpl_appear_new'),
                          *iff('store_mod :l1 dpl_cnt 24', 'eq :l1 12', *loop(':l0', 0, D.N, 'call_script dpl_pool_day :l0')))]
    return B


NAMES = ['dpl_prio', 'dpl_chance', 'dpl_nopeace', 'dpl_name', 'dpl_appoint', 'dpl_pool_day', 'dpl_release', 'dpl_hero_check', 'dpl_load', 'dpl_found', 'dpl_tick', 'dpl_appear_new']
TEXTS = [('n_lord', '{s1}이(가) {s2}의 영주가 되었습니다.'), ('n_hero_gone', '{s1}은(는) 쓰러져 다시는 나타나지 않습니다.'), ('pool_name', '예비 영주')]
NAME_TEXTS = [('nm_fmt', '{s2}{s3}')] + [(f'sy_{k}_{w}_{i}', x) for k, n in enumerate(D.NATIONS) for w, xs in zip('fb', DD.SYL[n['key']]) for i, x in enumerate(xs)]
