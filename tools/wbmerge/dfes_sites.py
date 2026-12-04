"""DFES가 원본 레코드에 끼우는 자리: 스크립트 훅, 조우 대사, 포위 판정, 업적·구출 메뉴. 자리를 못 찾거나 여러 개면 멈춘다(PortError)."""
import os

from wbfmt import read_lines, parse_block, block_tokens, TAG_SHIFT
from port_items import PortError
from pf_hooks import wrap_locals
import dfes_ranges as DR
import dfes_data as D

SIM_ANCHOR = [(41, 21), (26, 22)]        # game_event_simulate_battle: store_faction_of_party :l41 :l21, :l26 :l22
loc = lambda i: (17 << TAG_SHIFT) | i  # noqa: E731


def hook_scripts(L, asm, sym_):
    """scripts.txt의 기존 스크립트에 호출을 끼운다(L을 고친다)."""
    at = lambda n: next(k for k, x in enumerate(L) if x.split() == [n, '-1']) + 1  # noqa: E731
    def hook(n, fn):
        ops, _ = parse_block(L[at(n)].split(), 0)
        L[at(n)] = ' ' + ' '.join(block_tokens(fn(ops))) + ' '
    tail = lambda *x: lambda ops: ops + asm(list(x), 'hook')  # noqa: E731
    # :l90~을 쓰는 훅은 wrap으로 끼운다: 원본(앞 단계가 고친 것 포함)이 :l90 이상을 쓰면 멈춘다(수정 지시서 5 OMCS-C06)
    wrap = lambda n, fn: hook(n, lambda ops: (wrap_locals(f'DFES 훅 {n}', ops), fn(ops))[1])  # noqa: E731
    for n in ('game_start', 'wse_savegame_loaded'):
        hook(n, tail('call_script dfes_load'))
    hook('unique_hero_can_spawn', tail('call_script dfes_spawn_ok :l0'))
    hook('signature_repression_for_death_and_defeat', tail('call_script dfes_dead :l0'))
    # 알림: 첫 조건(무한 야영) 바로 뒤에 거름을 둔다
    def notice(ops):
        if ops[0][0] != DR.OPC['try_begin'] or ops[1][0] != DR.OPC['eq']:
            raise PortError('add_notification_menu 머리')
        p = [asm([f'store_script_param :l{90 + i} {i + 1}'], 'notice')[0] for i in range(3)]
        return p + asm(['call_script dfes_notice :l90 :l91 :l92'], 'notice') + ops[:2] + asm(['eq dfes_mute 0'], 'notice') + ops[2:]
    wrap('add_notification_menu', notice)
    # 관계를 '맞추는' 원본 스크립트에는 Pendor Tweaks의 변화 배율을 곱하지 않는다(목표값을 넘는다)
    wrap('set_player_relation_with_faction', lambda ops: asm(['assign :l90 ptw_relation_pct', 'assign ptw_relation_pct 0'], 'rel') + ops + asm(['assign ptw_relation_pct :l90'], 'rel'))
    # 국가의 힘: 세력 AI 결정, 공격 대상 거르기, 강화 금지, 부대 크기
    def put_after(*anchor):
        def fn(ops, new):
            hit = [i for i in range(len(ops) - len(anchor) + 1) if [sym_(o) for o in ops[i:i + len(anchor)]] == list(anchor)]
            if len(hit) != 1:
                raise PortError(f'{anchor} 자리 {len(hit)}개')
            i = hit[0] + len(anchor)
            return ops[:i] + asm(new, 'power') + ops[i:]
        return fn
    hook('decide_faction_ai', lambda ops: put_after('call_script npc_decision_checklist_faction_ai_alt :l43', 'assign :l44 reg0', 'assign :l45 reg1')(ops, ['call_script dfes_order :l0 :l44 :l45', 'assign :l44 reg0', 'assign :l45 reg1']))
    wrap('npc_decision_checklist_evaluate_enemy_center_for_attack', tail('assign :l90 reg0', 'assign :l91 reg1', 'assign :l92 reg2', 'call_script dfes_safe :l1', 'try_begin', 'eq reg0 1', 'assign :l90 -1', 'end_try', 'assign reg0 :l90', 'assign reg1 :l91', 'assign reg2 :l92'))
    hold = 'str_s12s15_feels_that_reg4shehe_must_pursue_the_war_against_s16_for_a_little_while_longer_for_the_sake_of_honor'
    wrap('npc_decision_checklist_peace_or_war', tail('assign :l90 reg0', 'assign :l91 reg1', 'call_script dfes_nopeace :l0 :l1', 'try_begin', 'eq reg0 1', 'gt :l90 -1', 'assign :l90 -1', f'assign :l91 {hold}', f'str_store_string 14 {hold}', 'end_try', 'assign reg0 :l90', 'assign reg1 :l91'))
    hook('party_get_ideal_size', tail('call_script dfes_size_of :l0 reg0'))
    hook('hire_men_to_kingdom_hero_party', lambda ops: put_after('store_mul :l5 :l4 3', 'val_div :l5 2')(ops, ['call_script dfes_keep_men :l0 :l5', 'assign :l5 reg0']))
    hook('omcs_tick', lambda ops: asm(['call_script dfes_tick'], 'tick') + ops)

    def sim(ops):
        sf = DR.OPC['store_faction_of_party']
        hit = [i for i in range(len(ops) - 1) if all(ops[i + q] == [sf, [loc(a), loc(b)]] for q, (a, b) in enumerate(SIM_ANCHOR))]
        if len(hit) != 1:
            raise PortError(f'자동 전투의 함락 자리 {len(hit)}개')
        ops = ops[:hit[0]] + asm(['call_script dfes_capture :l21 :l22'], 'sim') + ops[hit[0]:]
        # 포로 예외: 국가 영주(슬롯 2 = 2)인 영웅은 잡힌다
        ex = [i for i, o in enumerate(ops) if o == [DR.OPC['is_between'] | DR.NEG, [loc(29), DR.TRP | DR.H0, DR.TRP | DR.H1]]]
        if len(ex) != 1:
            raise PortError(f'자동 전투의 포로 예외 {len(ex)}개')
        e = ops[ex[0]]
        return ops[:ex[0]] + [[e[0] | DR.OR, e[1]], DR.op('troop_slot_eq', loc(29), 2, 2)] + ops[ex[0] + 1:]
    hook('game_event_simulate_battle', sim)


def encounter_talk(L, N, asm, src):
    # 영주가 된 중립 영웅·가신은 파티 틀·세력에 묶인 원본 조우 대사(start 상태) 대신 영주 대화로 간다
    states = [x for x in read_lines(os.path.join(src, 'dialog_states.txt')) if x.strip()]
    st, gen = states.index('start'), states.index('generic_response_1')
    fac = {N['fac'].index(n['fac']) for n in D.NATIONS}
    add = asm(['!troop_slot_eq g_talk_troop 2 2'], 'talk')
    enc = (2 << TAG_SHIFT) | N['var'].index('g_encountered_party_faction')
    n_pt = n_fac = 0
    for k in range(2, len(L)):
        t = L[k].split()
        if not t or int(t[2]) != st:
            continue
        ops, i = parse_block(t, 3)
        is_pt = bool(int(t[1]) & 0x20000)
        is_fac = int(t[i + 1]) == gen and any(o[0] & 0x3FFFFFFF == DR.OPC['eq'] and o[1][0] == enc and (o[1][1] & 0xFFFFFFFF) in fac for o in ops)
        if is_pt or is_fac:
            n_pt, n_fac = n_pt + is_pt, n_fac + (is_fac and not is_pt)
            L[k] = ' '.join(t[:3] + block_tokens(add + ops) + t[i:]) + (' ' if L[k].endswith(' ') else '')
    if n_pt < 20 or n_fac < 5:
        raise PortError(f'조우 대사 {n_pt}·{n_fac}줄')
    return L


def relation_caps(L, N, asm):
    """원본의 주간 관계 상한(이단 -15, 뱀 교단 -5, 자투 2, 나머지 10)은 국가인 세력에 걸지 않는다: 봉신이 매주 자기 나라와 적대가 된다."""
    own, fs, n = N['fac'].index('fac_player_faction'), {N['fac'].index(x['fac']) for x in D.NATIONS}, 0
    for k in range(2, len(L)):
        t = L[k].split()
        if not t:
            continue
        ops, i = parse_block(t, 1)
        new = []
        for q, o in enumerate(ops):
            if o[0] == DR.OPC['set_relation'] and o[1][0] == DR.FAC | own and o[1][1] >> TAG_SHIFT == 6 and o[1][1] & 0xFFFFFFFF in fs and ops[q - 1][0] == DR.OPC['gt']:
                new.append([DR.OPC['faction_slot_eq'] | DR.NEG, [o[1][1], D.FAC_ON, 1]])
                n += 1
            new.append(o)
        if len(new) != len(ops):
            L[k] = ' '.join([t[0], *block_tokens(new), *t[i:]]) + (' ' if L[k].endswith(' ') else '')
    if n != 7:
        raise PortError(f'주간 관계 상한 {n}곳')
    return L


def check_kin(L, N):
    """세력끼리의 처음 관계(D.KIN)가 factions.txt와 같은지."""
    ids = [N['fac'].index(x['fac']) for x in D.NATIONS]
    rel = {}
    for i, x in enumerate(L):
        for w in x.split()[:2]:
            if w in N['fac']:
                rel[N['fac'].index(w)] = i + 1
    for a, row in zip(ids, D.KIN):
        got = [round(float(v) * 100) for v in L[rel[a]].split()[:len(N['fac'])]]
        if [got[b] for b in ids] != row:
            raise PortError(f'{N["fac"][a]}의 처음 관계가 dfes_data.KIN과 다르다')


def siege_assault(L, asm, sym_):
    # 포위군의 돌격·철수: DFES 국가가 '국가 공격 전력'에 크게 못 미치지 않으면 물러나지 않고 하루 뒤부터 돌격한다
    n = 0
    for k in range(2, len(L)):
        t = L[k].split()
        if not t:
            continue
        ops, i = parse_block(t, 1)
        hit = [j for j in range(len(ops) - 1) if sym_(ops[j]) == 'store_sub :l20 175 :l17' and sym_(ops[j + 1]) == 'val_max :l20 0']
        if len(hit) == 1:
            n += 1
            ops = ops[:hit[0] + 2] + asm(['call_script dfes_assault :l3 :l17 :l1', 'try_begin', 'eq reg0 1', 'val_max :l18 35', 'assign :l20 0', 'end_try'], 'siege') + ops[hit[0] + 2:]
            L[k] = ' '.join([t[0], *block_tokens(ops), *t[i:]]) + (' ' if L[k].endswith(' ') else '')
    if n != 1:
        raise PortError(f'돌격 판정 자리 {n}개')
    return L


def fix_menus(L):
    # 업적 칸 번호 = 병종 - 505: 구간 밖(중립 영웅·가신·지휘관)은 배열을 벗어나므로 건너뛴다. 구출한 국가 영웅은 풀려난다
    n = m = 0
    for k, x in enumerate(L):
        if not x.startswith('menu_'):
            continue
        t = x.split()
        ops, j = parse_block(t, 4)
        new = []
        for i, o in enumerate(ops):
            if x.startswith('menu_total_victory ') and o == [DR.OPC['is_between'] | DR.NEG, [loc(22), DR.TRP | DR.H0, DR.TRP | DR.H1]]:
                new += [[o[0] | DR.OR, o[1]], DR.op('troop_slot_eq', loc(22), 2, 2)]
                m += 1
                continue
            new.append(o)
            if o[0] == DR.OPC['store_sub'] and o[1][2] == DR.TRP | 505 and i + 1 < len(ops) and ops[i + 1][0] in (DR.OPC['get_achievement_stat'], DR.OPC['set_achievement_stat']):
                new.append(DR.op('is_between', o[1][0], 0, 130))
                n += 1
        if len(new) != len(ops):
            L[k] = ' '.join(t[:4] + block_tokens(new) + t[j:]) + (' ' if x.endswith(' ') else '')
    if (n, m) != (2, 1):
        raise PortError(f'업적·구출 자리 {n}·{m}')
    return L
