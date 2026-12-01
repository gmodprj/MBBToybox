"""중립 세력 국가화(DFES) 생성기(빌드 18단계, docs/dfes/). 17단계(OMCS) 뒤 모듈의 txt에 붙인다.

사용: py -I -X utf8 dfes_patch.py <입력 모듈> <출력 폴더> [--update-ranges]

목록 끝에만 더한다: 병종 53(가신 52, 보관 1), 파티 틀 39(증원), 스크립트, 문구, 화면 1, 변수(base 2700). 단순 트리거는 더하지 않는다.
구간 확장은 dfes_ranges.py(사용처 목록 dfes_ranges.json)."""
import argparse
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from wbfmt import read_lines, write_lines, load_names, parse_block, block_tokens, TAG_SHIFT  # noqa: E402
from port_items import split_tail, PortError, KINDS  # noqa: E402
from pf_settings import txt, font_ok  # noqa: E402
from pf_hooks import assemble, sym  # noqa: E402
import dfes_ranges as DR  # noqa: E402
import dfes_data as D  # noqa: E402
import dfes_scripts as DS  # noqa: E402
import dfes_ui as DU  # noqa: E402

BASE, CAMP_MENU, CAMP_BEFORE = 2700, 'menu_camp_action', 'mno_omcs_camp'
TROOPS = D.VASSALS + [D.S]
TEXTS = DS.TEXTS + DU.TEXTS
SIM_ANCHOR = [(41, 21), (26, 22)]        # game_event_simulate_battle: store_faction_of_party :l41 :l21, :l26 :l22
loc = lambda i: (17 << TAG_SHIFT) | i  # noqa: E731


def build(src, out, update=False):
    so, oo = os.path.normcase(os.path.abspath(src)), os.path.normcase(os.path.abspath(out))
    if oo == so or oo.startswith(so + os.sep) or os.sep + 'modules' + os.sep in oo + os.sep:
        raise PortError(f'출력 폴더가 입력 안이거나 게임 Modules 아래다: {out}')
    N = load_names(src)
    if D.S in N['trp']:
        raise PortError('이미 DFES가 적용된 입력이다')
    if 'omcs_load' not in N['script'] or len(N['trp']) != DR.V0 or len(N['var']) > BASE:
        raise PortError(f'17단계 출력이 아니다(병종 {len(N["trp"])}, 변수 {len(N["var"])})')
    for k, (a, b) in dict(fac_player_supporters_faction=(DR.PSF, 0), fac_kingdoms_end=(DR.KEND, 0), fac_rebel_peasants=(DR.F0, 0), fac_dragon_knights=(DR.F1, 0)).items():
        if N['fac'].index(k) != a:
            raise PortError(f'{k} 번호')
    if N['trp'].index('trp_hero_burilgi') != DR.H0 or N['trp'].index('trp_omen_seeker') != DR.H1 or N['trp'].index('trp_omcs_cmd_01') != DR.C0:
        raise PortError('영웅·지휘관 번호')
    bad = [t for _, t in TEXTS if not font_ok(t)] + [x for n in D.NATIONS for x in n['names'] if not font_ok(x)]
    if bad:
        raise PortError(f'글꼴에 없는 문자: {bad}')
    os.makedirs(out, exist_ok=True)
    for f in os.listdir(src):
        if f.endswith('.txt'):
            shutil.copyfile(os.path.join(src, f), os.path.join(out, f))
    rows, changed = DR.convert(src, out, update)
    path = lambda f: os.path.join(out, f)  # noqa: E731

    def edit(f, fn):
        L, n = split_tail(read_lines(path(f)))
        L = fn(L)
        write_lines(path(f), L + [''] * max(n, 1))

    # ---- 병종: 가신은 정예 병종의 장비·능력·얼굴을 빌린 영웅, 끝에 보관 병종
    ti = {n: i for i, n in enumerate(N['trp'])}

    def troops(L):
        at = {x.split()[0]: i for i, x in enumerate(L) if x.startswith('trp_')}
        add = []
        for n in D.NATIONS:
            for i, nm in enumerate(n['names']):
                s = at[D.troop(n['elite'][i % 2])]
                h = L[s].split()
                h[0] = f'trp_dfes_{n["key"]}_{i + 1}'
                h[1] = h[2] = txt(nm)
                h[4] = str((int(h[4]) | 0x10) & ~0x8000)
                h[7], h[8], h[9] = str(N['fac'].index(n['fac'])), '0', '0'
                face = L[s + 5].split()
                add += ['', ' '.join(h), *L[s + 1:s + 5], '  ' + ' '.join(face[:4] + face[:4]) + ' ']
        s = at['trp_omcs_store_1']
        h = L[s].split()
        h[0], h[1], h[2] = D.S, 'DFES_store', 'DFES_store'
        add += ['', ' '.join(h), *L[s + 1:s + 6]]
        L[1] = L[1].replace(L[1].strip(), str(len(N['trp']) + len(TROOPS)))
        return L + add

    def templates(L):
        add = []
        for n in D.NATIONS:
            for x, st in D.reinf_stacks(n).items():
                nm = f'pt_dfes_{n["key"]}_{x}'
                add.append(f'{nm} {{!}}{nm[3:]} 0 0 1 0 ' + ' '.join(f'{ti[t]} {a} {b} 0' for t, a, b in st) + ' -1' * (6 - len(st)) + ' ')
        L[1] = L[1].replace(L[1].strip(), str(len(N['pt']) + len(add)))
        return L + add
    edit('troops.txt', troops)
    edit('party_templates.txt', templates)
    pads = [f'dfes_gap_{i}' for i in range(BASE - len(N['var']))]
    edit('variables.txt', lambda L: L + pads + D.VARS)

    amod = type('M', (), {})()
    amod.kinds = dict(KINDS)
    amod.N = {k: list(v) for k, v in N.items()}
    amod.N['trp'] += TROOPS
    amod.N['pt'] += D.REINF
    amod.N['var'] += pads + D.VARS
    amod.N['script'] += DS.NAMES
    amod.N['qstr'] += [f'qstr_dfes_{k}' for k, _ in TEXTS]
    amod.N['prsnt'] += [DU.SCREEN]
    sym_ = lambda o: sym(o, amod.N, amod.kinds)  # noqa: E731
    asm = lambda L_, w: assemble(L_, amod, w)  # noqa: E731
    blk = lambda L_, w: ' '.join(block_tokens(asm(L_, w)))  # noqa: E731
    banner0 = f'{(15 << TAG_SHIFT) | (N["spr"].index("spr_banner_a") + 150)}'

    def qs(L):
        if int(L[0]) != len(N['qstr']):
            raise PortError('quick_strings.txt 개수')
        L[0] = L[0].replace(L[0].strip(), str(len(N['qstr']) + len(TEXTS)))
        return L + [f'qstr_dfes_{k} {txt(v)}' for k, v in TEXTS]

    def scripts(L):
        if int(L[1]) != len(N['script']):
            raise PortError('scripts.txt 개수')
        at = lambda n: next(k for k, x in enumerate(L) if x.split() == [n, '-1']) + 1  # noqa: E731

        def hook(n, fn):
            ops, _ = parse_block(L[at(n)].split(), 0)
            L[at(n)] = ' ' + ' '.join(block_tokens(fn(ops))) + ' '
        tail = lambda *x: lambda ops: ops + asm(list(x), 'hook')  # noqa: E731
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
        hook('add_notification_menu', notice)
        # 관계를 '맞추는' 원본 스크립트에는 Pendor Tweaks의 변화 배율을 곱하지 않는다(목표값을 넘는다)
        hook('set_player_relation_with_faction', lambda ops: asm(['assign :l90 ptw_relation_pct', 'assign ptw_relation_pct 0'], 'rel') + ops + asm(['assign ptw_relation_pct :l90'], 'rel'))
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
        hook('npc_decision_checklist_evaluate_enemy_center_for_attack', tail('assign :l90 reg0', 'assign :l91 reg1', 'assign :l92 reg2', 'call_script dfes_safe :l1', 'try_begin', 'eq reg0 1', 'assign :l90 -1', 'end_try', 'assign reg0 :l90', 'assign reg1 :l91', 'assign reg2 :l92'))
        hold = 'str_s12s15_feels_that_reg4shehe_must_pursue_the_war_against_s16_for_a_little_while_longer_for_the_sake_of_honor'
        hook('npc_decision_checklist_peace_or_war', tail('assign :l90 reg0', 'assign :l91 reg1', 'call_script dfes_nopeace :l0 :l1', 'try_begin', 'eq reg0 1', 'gt :l90 -1', 'assign :l90 -1', f'assign :l91 {hold}', f'str_store_string 14 {hold}', 'end_try', 'assign reg0 :l90', 'assign reg1 :l91'))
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
        bodies = DS.scripts(banner0)
        if sorted(bodies) != sorted(DS.NAMES):
            raise PortError(f'스크립트 목록 {set(bodies) ^ set(DS.NAMES)}')
        for n in DS.NAMES:
            L += [f'{n} -1', ' ' + blk(bodies[n], n) + ' ']
        L[1] = L[1].replace(L[1].strip(), str(len(N['script']) + len(DS.NAMES)))
        return L

    def menus(L):
        i = next(k for k, x in enumerate(L) if x.split()[:1] == [CAMP_MENU])
        n = L[i].split()[-1]
        s = ' ' + L[i + 1] + ' '
        if s.count(f' {CAMP_BEFORE} ') != 1:
            raise PortError(f'{CAMP_MENU}에 {CAMP_BEFORE}가 하나가 아니다')
        L[i] = L[i][:L[i].rindex(n)] + str(int(n) + 1)
        p = s.index(f' {CAMP_BEFORE} ') + 1
        L[i + 1] = (s[:p] + f'{DU.CAMP_OPT} 0 {txt(dict(TEXTS)["camp"])} {blk([f"start_presentation {DU.SCREEN}"], "camp")} . ' + s[p:])[1:-1]
        return L

    def pres(L):
        if int(L[1]) != len(N['prsnt']):
            raise PortError('presentations.txt 개수')
        mesh = {n: k for k, n in enumerate(x.split()[0] for x in read_lines(os.path.join(src, 'meshes.txt')) if x.startswith('mesh_'))}
        L[1] = L[1].replace(L[1].strip(), str(len(N['prsnt']) + 1))
        scr = DU.presentation(mesh)
        return L + ['', f'{DU.SCREEN} 0 {mesh["mesh_load_window"]} 3', *[f'{iv}  {blk(o, DU.SCREEN)} ' for iv, o in zip(('-60.000000', '-61.000000', '-62.000000'), scr)]]
    def talk(L):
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
    def siege(L):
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
    edit('simple_triggers.txt', siege)
    edit('conversation.txt', talk)
    edit('quick_strings.txt', qs)
    edit('scripts.txt', scripts)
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
    edit('menus.txt', menus)
    edit('menus.txt', fix_menus)
    edit('presentations.txt', pres)
    return rows, changed


def main():
    a = argparse.ArgumentParser()
    a.add_argument('src')
    a.add_argument('out')
    a.add_argument('--update-ranges', action='store_true')
    a.add_argument('--update-layout', action='store_true', help='(build_complete.ps1 호환, 하는 일 없음)')
    o = a.parse_args()
    try:
        rows, changed = build(o.src, o.out, o.update_ranges)
    except PortError as e:
        print('중단:', e)
        sys.exit(1)
    act = {}
    for r in rows:
        act[r[1]] = act.get(r[1], 0) + 1
    print(f'  DFES: 세력 {D.N}개, 가신 {len(D.VASSALS)}명, 사용처 {act}, 바뀐 레코드 {sum(len(v) for v in changed.values())}개')


if __name__ == '__main__':
    main()
