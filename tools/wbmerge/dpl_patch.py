"""외교(DPL) 생성기(빌드 20단계, docs/dpl/). 19단계(전장 지휘) 뒤 모듈의 txt에 붙인다.

사용: py -I -X utf8 dpl_patch.py <입력 모듈> <출력 폴더> [--update-ranges]

Diplomacy 4.3의 외교 기능(조약 사다리·참전·만료, 사절 제안, 강화 조건, 선물, 영주 전령)과 DFES 개선(세력 규칙 P1~P4, 새 영웅 20, 예비 영주 120).
- 목록 끝에만 더한다: 병종 141(새 영웅 20, 예비 영주 120, 보관 1), 파티 틀 20(새 영웅), 변수(base 3000), 스크립트, 빠른 문자열, 화면 4, 메뉴 1, 대화 10, 대화 상태 2.
  단순 트리거는 더하지 않는다(시간 순환은 dfes_tick 끝, 하루 순환은 randomly_start_war_peace_new 끝).
- DFES 스크립트는 확장 자료로 다시 만들어 같은 이름의 본문을 바꾼다(dpl_dfes.py). 구간 확장은 dpl_ranges.py(사용처 목록 dpl_ranges.json).
- 세력 색(dpl_colors.py): factions.txt의 색과 불러올 때(dpl_load) 맞추기.
- 원본 고침: 전쟁 시작 끝(참전), 영주 AI 결정 끝(전령 명령), 야영 행동 메뉴(외교), 도시·마을 메뉴(기부), 강화 제안 메뉴(조건), DFES 현황 화면(외교 규칙 버튼)."""
import argparse
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from wbfmt import read_lines, write_lines, load_names, block_tokens, parse_block, TAG_SHIFT  # noqa: E402
from port_items import split_tail, PortError, KINDS  # noqa: E402
from pf_settings import txt, font_ok  # noqa: E402
from pf_hooks import assemble, sym  # noqa: E402
import port_features as pf  # noqa: E402
import dfes_data as D  # noqa: E402
import dfes_scripts as DFS  # noqa: E402
import dpl_data as DD  # noqa: E402
import dpl_ranges as DR  # noqa: E402
import dpl_dfes as DX  # noqa: E402
import dpl_treaty as DT  # noqa: E402
import dpl_ui as DU  # noqa: E402
import dpl_colors as DC  # noqa: E402
from dfes_dsl import tri, iff  # noqa: E402

TEXTS = DT.TEXTS + DX.TEXTS + DU.TEXTS + DX.NAME_TEXTS + DU.TEXTS2
NAMES = DX.NAMES + DT.NAMES
CAMP_MENU, CAMP_BEFORE = 'menu_camp_action', 'mno_dfes_camp'
STATES = ['dpl_gift_lord', 'dpl_gift_lady']


# 끝에 훅을 붙이는 원본 스크립트: (있어야 하는 첫 연산들, 붙일 줄). 훅이 매개변수 칸 :l0~:l2를 쓰므로 머리가 다르면 멈춘다
TAIL = {'randomly_start_war_peace_new': (['store_script_param_1 :l0'], ['call_script dpl_daily :l0']),
        'diplomacy_start_war_between_kingdoms': (['store_script_param :l0 1', 'store_script_param :l1 2', 'store_script_param :l2 3'], ['call_script dpl_join :l0 :l1 :l2']),
        'npc_decision_checklist_party_ai': (['store_script_param :l0 1'], ['call_script dpl_order_ai :l0'])}


def find(L, pred, what):
    """pred가 참인 첫 줄의 번호. 없으면 무엇이 없는지 적어 멈춘다."""
    i = next((k for k, x in enumerate(L) if pred(x)), None)
    if i is None:
        raise PortError(f'입력에 {what}이(가) 없다')
    return i


def build(src, out, update=False):
    so, oo = os.path.normcase(os.path.abspath(src)), os.path.normcase(os.path.abspath(out))
    if oo == so or oo.startswith(so + os.sep) or os.sep + 'modules' + os.sep in oo + os.sep:
        raise PortError(f'출력 폴더가 입력 안이거나 게임 Modules 아래다: {out}')
    N = load_names(src)
    if DD.S in N['trp']:
        raise PortError('이미 외교가 적용된 입력이다')
    if 'trp_rtc_decoy' not in N['trp'] or len(N['trp']) != DD.P0 or len(N['var']) > DD.BASE or 'dfes_tick' not in N['script']:
        raise PortError(f'19단계 출력이 아니다(병종 {len(N["trp"])}, 변수 {len(N["var"])})')
    clash = sorted(pf.slot_usage_text(src)['p'] & set(range(DD.ORDER_SLOT, DD.ORDER_SLOT + 3)))
    if clash:
        raise PortError(f'파티 슬롯 {clash}을 입력이 이미 쓴다: dpl_data.ORDER_SLOT을 옮길 것')
    keys = [k for k, _ in TEXTS]
    if len(set(keys)) != len(keys):
        raise PortError(f'문구 키 중복 {[k for k in keys if keys.count(k) > 1][:5]}')
    bad = [t for _, t in TEXTS if not font_ok(t)] + [nm for _, _, nm in DD.HEROES if not font_ok(nm)]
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

    ti = {n: i for i, n in enumerate(N['trp'])}
    fi = lambda f: N['fac'].index(f)  # noqa: E731

    # ---- 병종: 새 영웅·예비 영주는 정예 병종의 장비·능력·얼굴을 빌린 영웅, 끝에 보관 병종
    def troops(L):
        at = {x.split()[0]: i for i, x in enumerate(L) if x.startswith('trp_')}

        def hero(model, tid, name, fac):
            s = at[model]
            h = L[s].split()
            h[0], h[1], h[2] = tid, txt(name), txt(name)
            h[4] = str((int(h[4]) | 0x10) & ~0x8000)
            h[7], h[8], h[9] = str(fac), '0', '0'
            face = L[s + 5].split()
            return ['', ' '.join(h), *L[s + 1:s + 5], '  ' + ' '.join(face[:4] + face[:4]) + ' ']
        add = []
        for (k, i, nm), tid in zip(DD.HEROES, DD.HERO_TRP):
            n = D.NATIONS[DD.KEY[k]]
            add += hero(D.troop(n['elite'][(i + 1) % 2]), tid, nm, fi(n['fac']))
        for j, tid in enumerate(DD.POOL):
            n = D.NATIONS[j % D.N]
            add += hero(D.troop(n['elite'][(j // D.N) % 2]), tid, '예비 영주', fi('fac_commoners'))
        s = at[D.S]
        h = L[s].split()
        h[0], h[1], h[2] = DD.S, 'DPL_store', 'DPL_store'
        add += ['', ' '.join(h), *L[s + 1:s + 6]]
        L[1] = L[1].replace(L[1].strip(), str(len(N['trp']) + len(DD.TROOPS)))
        return L + add

    # ---- 파티 틀: 그 세력 첫 영웅 틀의 병력, 선두만 새 영웅
    def templates(L):
        at = {x.split()[0]: i for i, x in enumerate(L) if x.startswith('pt_')}
        add = []
        for (k, i, nm), tid, pid in zip(DD.HEROES, DD.HERO_TRP, DD.HERO_PT):
            p0 = D.NATIONS[DD.KEY[k]]['heroes'][0][1]
            t = L[at[p0]].split()
            if t[6] != str(ti[D.NATIONS[DD.KEY[k]]['heroes'][0][0]]) and not D.NATIONS[DD.KEY[k]].get('field'):
                raise PortError(f'{p0}의 선두가 영웅이 아니다')
            t[0], t[1], t[6] = pid, txt(nm), str(DD.P0 + DD.HERO_TRP.index(tid))
            t[4] = str(fi(D.NATIONS[DD.KEY[k]]['fac']))      # 틀 세력 = 나라(루피오 틀은 fac_outlaws라 그대로 복사하면 안 된다, dfes_state.TEMPLATE_FAC)
            add.append(' '.join(t) + ' ')
        L[1] = L[1].replace(L[1].strip(), str(len(N['pt']) + len(add)))
        return L + add
    edit('troops.txt', troops)
    edit('party_templates.txt', templates)
    pads = [f'dpl_gap_{i}' for i in range(DD.BASE - len(N['var']))]
    edit('variables.txt', lambda L: L + pads + DD.VARS)

    def err(m):
        raise PortError(m)
    edit('factions.txt', lambda L: DC.factions(L, err))

    amod = type('M', (), {})()
    amod.kinds = dict(KINDS)
    amod.N = {k: list(v) for k, v in N.items()}
    amod.N['trp'] += DD.TROOPS
    amod.N['pt'] += DD.HERO_PT
    amod.N['var'] += pads + DD.VARS
    amod.N['script'] += NAMES
    amod.N['qstr'] += [f'qstr_dpl_{k}' for k, _ in TEXTS]
    amod.N['prsnt'] += DU.SCREENS
    amod.N['menu'] += ['menu_dpl_offer']
    sym_ = lambda o: sym(o, amod.N, amod.kinds)  # noqa: E731
    asm = lambda L_, w: assemble(L_, amod, w)  # noqa: E731
    blk = lambda L_, w: ' '.join(block_tokens(asm(L_, w)))  # noqa: E731
    banner0 = f'{(15 << TAG_SHIFT) | (N["spr"].index("spr_banner_a") + 150)}'

    def qs(L):
        if int(L[0]) != len(N['qstr']):
            raise PortError('quick_strings.txt 개수')
        L[0] = L[0].replace(L[0].strip(), str(len(N['qstr']) + len(TEXTS)))
        return L + [f'qstr_dpl_{k} {txt(v)}' for k, v in TEXTS]

    def scripts(L):
        if int(L[1]) != len(N['script']):
            raise PortError('scripts.txt 개수')
        at = lambda n: find(L, lambda x: x.split() == [n, '-1'], f'스크립트 {n}') + 1  # noqa: E731
        for n, (head, lines) in TAIL.items():
            ops, _ = parse_block(L[at(n)].split(), 0)
            if ops[:len(head)] != asm(head, 'hook'):
                raise PortError(f'{n}의 첫 연산이 다르다(기대 {head})')
            L[at(n)] = ' ' + ' '.join(block_tokens(ops + asm(lines, 'hook'))) + ' '
        # DFES 본문 교체(같은 이름, 번호 유지)
        bodies = DX.dfes_bodies(banner0)
        extra = {'dpl_appear_new': bodies.pop('dpl_appear_new')}
        if sorted(bodies) != sorted(DFS.NAMES):
            raise PortError(f'DFES 스크립트 목록 {set(bodies) ^ set(DFS.NAMES)}')
        for n in DFS.NAMES:
            L[at(n)] = ' ' + blk(bodies[n], n) + ' '
        new = {**DX.scripts(), **DT.scripts(), **extra}
        if sorted(new) != sorted(NAMES):
            raise PortError(f'스크립트 목록 {set(new) ^ set(NAMES)}')
        for n in NAMES:
            L += [f'{n} -1', ' ' + blk(new[n], n) + ' ']
        L[1] = L[1].replace(L[1].strip(), str(len(N['script']) + len(NAMES)))
        return L

    T = dict(TEXTS)
    S = DD.S

    def opt(oid, text, ops, cond=()):
        return f'{oid} {blk(list(cond), oid) if cond else "0"} {txt(text)} {blk(ops, oid)} . '

    def insert_opt(L, menu, before, line):
        i = find(L, lambda x: x.split()[:1] == [menu], f'메뉴 {menu}')
        n = L[i].split()[-1]
        s = ' ' + L[i + 1] + ' '
        if s.count(f' {before} ') != 1:
            raise PortError(f'{menu}에 {before}가 하나가 아니다')
        L[i] = L[i][:L[i].rindex(n)] + str(int(n) + 1)
        p = s.index(f' {before} ') + 1
        L[i + 1] = (s[:p] + line + s[p:])[1:-1]

    def menus(L):
        insert_opt(L, CAMP_MENU, CAMP_BEFORE, opt(DU.CAMP_OPT, T['camp'], [f'troop_set_slot {S} {DD.POP} 0', f'troop_set_slot {S} {DD.PAGE} 0', f'start_presentation {DU.MAIN}']))
        donate = ['store_faction_of_party :l0 current_town', 'store_relation :l1 :l0 fac_player_faction', 'ge :l1 0']
        # 도시 메뉴는 성과 함께 쓴다(파티 슬롯 0: 3 도시). 마을은 평소일 때만: 원본 '농민에게서 보급품을 산다'와 같은 조건(슬롯 35 약탈, 39 도적)
        insert_opt(L, 'menu_town', 'mno_town_leave', opt('mno_dpl_donate_town', T['town_gift'], ['call_script dpl_donate current_town'], ['party_slot_eq current_town 0 3', *donate]))
        insert_opt(L, 'menu_village', 'mno_village_leave', opt('mno_dpl_donate_village', T['town_gift'], ['call_script dpl_donate current_town'],
                                                              ['party_slot_eq current_town 35 0', '!party_slot_ge current_town 39 1', *donate]))
        # 강화 제안 메뉴: 조건을 내건다. 조건 화면에서 매듭지으면 수락·거절을 숨기고 메뉴를 닫는다
        i = find(L, lambda x: x.split()[:1] == ['menu_question_peace_offer'], '메뉴 menu_question_peace_offer')
        t = L[i].split()
        ops, j = parse_block(t, 4)
        pre = asm(['try_begin', f'troop_slot_eq {S} {DU.DONE} 1', f'troop_set_slot {S} {DU.DONE} 0', 'change_screen_return', 'end_try'], 'peace')
        L[i] = ' '.join(t[:4] + block_tokens(pre + ops) + t[j:])
        terms = [f'troop_set_slot {S} {DD.TERMS_FAC} g_notification_menu_var1', f'troop_set_slot {S} {DD.TERMS_GOLD} 0', f'troop_set_slot {S} {DD.TERMS_WANT} -1',
                 f'troop_set_slot {S} {DD.TERMS_GIVE} -1', f'troop_set_slot {S} {DD.TERMS_FROM} 1', f'troop_set_slot {S} {DU.DONE} 0', f'start_presentation {DU.TERMS}']
        # 오늘 이 나라에 낸 조건이 거절됐으면 줄을 숨긴다(원본의 수락·거절은 남는다)
        fresh = [f'troop_get_slot :l0 {S} {DD.TRIED_FAC}', f'troop_get_slot :l1 {S} {DD.TRIED_DAY}', 'store_current_day :l2', 'assign :l3 1',
                 *iff('eq :l0 g_notification_menu_var1', 'eq :l1 :l2', 'assign :l3 0'), 'eq :l3 1']
        insert_opt(L, 'menu_question_peace_offer', 'mno_peace_offer_reject', opt('mno_dpl_peace_terms', T['q_terms'], terms, fresh))
        # 사절의 조약 제안(알림 메뉴)
        kinds = DT.kind_name('g_notification_menu_var2', 2)
        step = lambda n: f'troop_set_slot {S} {DD.OFFER_STEP} {n}'  # noqa: E731
        at_ = lambda n: [f'troop_slot_eq {S} {DD.OFFER_STEP} {n}']  # noqa: E731
        clear = [f'troop_set_slot {S} {DD.OFFER_FAC} 0', 'change_screen_return']
        # 맺지 못했으면(reg0 0 전쟁 중, 2 더 높은 조약) 알린다. 메뉴 머리가 담은 s1·s2는 누를 때까지 덮일 수 있어 다시 담는다
        note = tri(*[[f'eq reg0 {r}', 'str_store_faction_name_link 1 g_notification_menu_var1', *kinds, DT.news(q, D.COLOR_BAD)] for r, q in ((0, 'n_void'), (2, 'n_keep'))])
        # 한 메뉴를 두 단계로 쓴다(OFFER_STEP): 받을지 → 같은 내용을 다시 보이고 맺을지. 깃발은 원본 강화 제안 메뉴와 같은 자리
        top = ['str_store_faction_name_link 1 g_notification_menu_var1', *kinds, 'store_mul reg1 g_notification_menu_var2 20', 'str_clear 3',
               *[x for n in (3, 4) for x in iff(f'eq g_notification_menu_var2 {n}', f'str_store_string 3 qstr_dpl_q_join{n}')],
               *tri([*at_(1), 'str_store_string 5 qstr_dpl_q_sure'], ['str_store_string 5 qstr_dpl_q_offer']),
               'set_fixed_point_multiplier 100', 'position_set_x 0 65', 'position_set_y 0 30', 'position_set_z 0 170',
               'set_game_menu_tableau_mesh tab_faction_note_mesh_banner g_notification_menu_var1 0']
        head = f'menu_dpl_offer 4096 {{s5}} none {blk(top, "offer")}'
        body = ' ' + ' '.join([opt('mno_dpl_offer_yes', T['q_yes'], [step(1), 'jump_to_menu menu_dpl_offer'], at_(0)), opt('mno_dpl_offer_no', T['q_no'], [step(0), *clear], at_(0)),
                               opt('mno_dpl_offer_ok', T['q_ok'], [step(0), 'call_script dpl_treaty fac_player_supporters_faction g_notification_menu_var1 g_notification_menu_var2', *note, *clear], at_(1)),
                               opt('mno_dpl_offer_back', T['q_back'], [step(0), 'jump_to_menu menu_dpl_offer'], at_(1))])
        if int(L[1]) != len(N['menu']):
            raise PortError('menus.txt 개수')
        L[1] = L[1].replace(L[1].strip(), str(len(N['menu']) + 1))
        return L + [head + ' 4', body]

    def states(L):
        return L + STATES

    def talk(L):
        st = [x for x in read_lines(os.path.join(src, 'dialog_states.txt')) if x.strip()]
        sid = lambda s: find(st + STATES, lambda x: x == s, f'대화 상태 {s}')  # noqa: E731
        # 선물 줄: 플레이어와 전쟁 중이 아닌 세력, 7일 대기가 끝났고, 관계가 상한(dpl_gift와 같은 판정) 아래일 때만
        can = blk(['store_faction_of_troop :l0 g_talk_troop', 'store_relation :l1 :l0 fac_player_faction', 'ge :l1 0',
                   f'store_add :l2 g_talk_troop {DD.GIFT_AT}', f'troop_get_slot :l3 {S} :l2', 'store_current_day :l4', '!gt :l3 :l4',
                   'call_script troop_get_player_relation g_talk_troop', 'troop_get_slot :l5 g_talk_troop 22', '!ge :l5 100', '!ge reg0 100'], 'gift')
        add, n = [], int(L[1])
        for who, frm, back, bye in (('lord', 'lord_talk', 'lord_pretalk', 'dlga_lord_talk:lord_leave_prison'), ('lady', 'lady_talk', 'lady_pretalk', 'dlga_lady_talk:lady_leave')):
            pick = []
            for amt, q in ((1000, 'g_lord1'), (3000, 'g_lord3')):
                ops = [f'call_script dpl_gift g_talk_troop {amt}', f'troop_set_slot {S} {DU.GIFT_OK} reg0']
                pick.append(f'dlga_{frm}:dpl_gift_{who}_{amt} 69631 {sid(frm)}  {can} {txt(T[q])}  {sid("dpl_gift_" + who)}  {blk(ops, "gift")}  NO_VOICEOVER ')
            # 선택지는 작별 줄 바로 위, 답 줄은 끝에. 마지막 답은 조건이 없어 받지 않은 모든 까닭에 나온다
            at = [i for i, x in enumerate(L) if x.split()[:1] == [bye]]
            if len(at) != 1:
                raise PortError(f'대화 줄 {bye}가 하나가 아니다({len(at)})')
            L = L[:at[0]] + pick + L[at[0]:]
            for ok, q, cond in ((1, 'g_ok', blk([f'troop_slot_eq {S} {DU.GIFT_OK} 1'], 'gift')), (2, 'g_poor', blk([f'troop_slot_eq {S} {DU.GIFT_OK} 2'], 'gift')), (0, 'g_no', '0')):
                add.append(f'dlga_dpl_gift_{who}:{back}.{ok} 4095 {sid("dpl_gift_" + who)}  {cond} {txt(T[q])}  {sid(back)}  0  NO_VOICEOVER ')
        L[1] = L[1].replace(L[1].strip(), str(n + len(add) + 4))
        return L + add

    def pres(L):
        if int(L[1]) != len(N['prsnt']):
            raise PortError('presentations.txt 개수')
        mesh = {n: k for k, n in enumerate(x.split()[0] for x in read_lines(path('meshes.txt')) if x.startswith('mesh_'))}
        # DFES 현황 화면 하단에 '외교 규칙' 버튼
        i = find(L, lambda x: x.split()[:1] == ['prsnt_dfes'], '화면 prsnt_dfes')
        btn = ['create_game_button_overlay reg20 qstr_dpl_b_rules', 'position_set_x 1 150', 'position_set_y 1 42', 'overlay_set_size reg20 1',
               'position_set_x 1 330', 'position_set_y 1 22', 'overlay_set_position reg20 1', f'troop_set_slot {D.S} 55 reg20']
        hit = ['try_begin', f'troop_get_slot :l2 {D.S} 55', '!eq :l2 -1', 'eq :l0 :l2', f'troop_set_slot {S} {DU.FROM} 1', f'troop_set_slot {S} {DD.RPOP} 0', f'start_presentation {DU.RULES}', 'end_try']
        for k, extra in ((i + 1, btn), (i + 3, hit)):
            t = L[k].split()
            ops, j = parse_block(t, 1)
            L[k] = t[0] + '  ' + ' '.join(block_tokens(ops + asm(extra, 'dfes_btn'))) + ' '
        L[1] = L[1].replace(L[1].strip(), str(len(N['prsnt']) + len(DU.SCREENS)))
        for nm, scr in zip(DU.SCREENS, DU.presentations(mesh), strict=True):
            L = L + ['', f'{nm} 0 {mesh["mesh_load_window"]} 3', *[f'{iv}  {blk(o, nm)} ' for iv, o in zip(('-60.000000', '-61.000000', '-62.000000'), scr)]]
        return L

    edit('quick_strings.txt', qs)
    edit('scripts.txt', scripts)
    edit('menus.txt', menus)
    edit('dialog_states.txt', states)
    edit('conversation.txt', talk)
    edit('presentations.txt', pres)
    return rows, changed


def main():
    a = argparse.ArgumentParser()
    a.add_argument('src')
    a.add_argument('out')
    a.add_argument('--update-ranges', action='store_true')
    o = a.parse_args()
    try:
        rows, changed = build(o.src, o.out, o.update_ranges)
    except PortError as e:
        print('중단:', e)
        sys.exit(1)
    act = {}
    for r in rows:
        act[r[1]] = act.get(r[1], 0) + 1
    print(f'  DPL: 새 영웅 {len(DD.HEROES)}, 예비 영주 {DD.N_POOL}, 사용처 {act}, 바뀐 레코드 {sum(len(v) for v in changed.values())}개')


if __name__ == '__main__':
    main()
