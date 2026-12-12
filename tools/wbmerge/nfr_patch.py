"""중립 국가 지위·모집(NFR) 생성기(빌드 23단계, docs/nfr/). 22단계(병사 AI) 뒤 모듈의 txt에 붙인다.

사용: py -I -X utf8 nfr_patch.py <입력 모듈> <출력 폴더>

- 국가가 된 중립 세력(DFES)의 영웅은 상위·최상위·특수 틀(50/35/15, 상위는 묶음 셋 중 하나), 가신은 10%로 정예 틀(최상위 + 상위)을 보충받는다(원본 cf_reinforce_party 분기).
- 플레이어는 그 나라 지위 점수(퀘스트·전투·선물·기부)로 지위 1~7을 얻고, 지위가 여는 등급까지 주간 한도 안에서 모집한다.
- 목록 끝에만 더한다: 병종 1(보관), 부대 틀 78(세력마다 6), 변수(base 3200까지 채움 칸 nfr_gap_* 뒤), 스크립트, 빠른 문자열, 화면, 메뉴, 대화, 대화 상태.
  단순 트리거는 더하지 않는다.
설계는 docs/nfr/NFR_01_DESIGN.md, 계획은 docs/nfr/NFR_PLAN.md."""
import argparse
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from wbfmt import read_lines, write_lines, load_names, block_tokens, parse_block  # noqa: E402
from port_items import split_tail, PortError, KINDS  # noqa: E402
from pf_settings import txt, font_ok  # noqa: E402
from pf_hooks import assemble, sym  # noqa: E402
import nfr_data as NF  # noqa: E402
import nfr_logic as LG  # noqa: E402
import nfr_ui as UI  # noqa: E402

S = NF.S
CHANGED = ['troops.txt', 'party_templates.txt', 'variables.txt', 'scripts.txt', 'quick_strings.txt', 'menus.txt', 'presentations.txt', 'dialog_states.txt', 'conversation.txt']
# 여는 곳: 야영 모드 기능(DFES 다음), 도시·성 메뉴(나가기 앞), 영주 대화, 대화 뒤 화면을 여는 메뉴
CAMP = ('menu_camp_mods', 'mno_dfes_camp', 'mno_omcs_camp')       # (메뉴, 바로 앞 선택지, 바로 뒤 선택지)
TOWNS = (('menu_town', 'mno_town_leave', 'mno_nfr_town', 'current_town'), ('menu_castle_outside', 'mno_castle_leave', 'mno_nfr_castle', 'g_encountered_party'))
OPEN_MENU = 'menu_nfr_open'
STATES = ['nfr_ask']
ENTRY = dict(camp=dict(UI.TEXTS)['camp'], town='{s1} 병영 (지위에 따른 모집)', ask='{s1} 병영에서 병력을 청하러 왔습니다.', answer='좋소. 우리 병영을 쓰시오.',
             open='병영', back='돌아간다')
NAMES = LG.NAMES
# 원본 스크립트 갈고리: 기호 연산 줄(anchor) 바로 앞에 넣는 것, 끝에 붙이는 것
BEFORE = {'cf_reinforce_party': (['try_begin', 'gt :l8 0', 'party_add_template :l0 :l8'], ['call_script nfr_pick :l0 :l3 :l8', 'assign :l8 reg0'])}
TAIL = {'dfes_mend': ['call_script nfr_field :l0'],
        'dfes_tick': ['call_script nfr_tell'],      # 지도에서 한 시간마다: 전투 뒤 미뤄 둔 지위 알림(X4)
        'dpl_gift': ['assign :l20 reg0', 'try_begin', 'eq :l20 1', 'store_faction_of_troop :l21 :l0', 'call_script nfr_gift :l21 :l1 0', 'end_try', 'assign reg0 :l20'],
        'dpl_donate': ['store_troop_gold :l21 trp_player', 'store_sub :l22 :l20 :l21', 'try_begin', 'ge :l22 2000', 'store_faction_of_party :l23 :l0', 'call_script nfr_gift :l23 :l22 1', 'end_try']}
# 머리(매개변수를 읽은 연산들 바로 뒤)에 넣는 것: (있어야 하는 앞 연산, 넣을 줄)
HEAD = {'finish_quest': (['store_script_param_1 :l0', 'store_script_param_2 :l1'], ['call_script nfr_quest_fin :l0 :l1']),
        'finish_quest_simple': (['store_script_param_1 :l0', 'store_script_param_2 :l1', 'val_clamp :l1 0 101'], ['call_script nfr_quest_fin :l0 :l1']),
        'end_quest': (['store_script_param :l0 1'], ['call_script nfr_quest_end :l0']),
        'fail_quest': (['store_script_param :l0 1'], ['call_script nfr_quest :l0 -1']),
        # 종류 0(사정으로 끝남)은 원본도 관계를 깎지 않는다. 1 포기·기한 초과, 2 실패
        'abort_quest': (['store_script_param_1 :l0', 'store_script_param_2 :l1'], ['try_begin', 'gt :l1 0', '!check_quest_failed :l0', 'call_script nfr_quest :l0 -1', 'end_try']),
        'dpl_donate': (['store_script_param_1 :l0'], ['store_troop_gold :l20 trp_player'])}
# 한 줄을 바꾸는 것: (정확히 한 번 있어야 하는 연산, 대신 넣을 줄). 치트 화면의 즉시 건국이면 건국 소식이 양피지 위에 뜬다(W5). dfes_state.py는 19단계 시험이 원래 꼴을 단정해 그대로 둔다
FOUND = 'display_log_message qstr_dfes_n_found'
SWAP = {'dfes_found': (f'{FOUND} {LG.GOOD}', LG.tri([f'is_presentation_active {UI.CHEAT}', f'{FOUND} {LG.NOTE_NEWS}'], [f'{FOUND} {LG.GOOD}']))}
HOOK_SCRIPTS = sorted({*BEFORE, *TAIL, *HEAD, *SWAP})
# 원본 메뉴가 직접 부르는, 퀘스트를 끝내는 스크립트: 호출마다 앞뒤로 표시(QMENU)를 켜고 끈다(W6. 다른 스크립트를 거치는 것은 다루지 않는다)
QUEST_ENDS = ('finish_quest', 'finish_quest_simple', 'end_quest', 'fail_quest', 'abort_quest')
MENU_HEAD = {'menu_total_victory': ['call_script nfr_battle 1'], 'menu_total_defeat': ['call_script nfr_battle 0']}
TEXTS = LG.TEXTS + UI.TEXTS + LG.TEXTS2 + UI.TEXTS2       # 새 문구는 TEXTS2 끝에만


def check_input(src, out, N):
    so, oo = os.path.normcase(os.path.abspath(src)), os.path.normcase(os.path.abspath(out))
    if oo == so or oo.startswith(so + os.sep) or os.sep + 'modules' + os.sep in oo + os.sep:
        raise PortError(f'출력 폴더가 입력 안이거나 게임 Modules 아래다: {out}')
    if S in N['trp']:
        raise PortError('이미 NFR이 적용된 입력이다')
    if 'sai_lock_cm' not in N['var'] or 'dpl_gift' not in N['script'] or len(N['var']) > NF.BASE:
        raise PortError(f'22단계 출력이 아니다(변수 {len(N["var"])})')
    err = NF.check(N['trp'], read_lines(os.path.join(src, 'troops.txt')))
    if err:
        raise PortError(f'등급표: {err[:5]}')
    missing = [p for k in NF.KEYS for p in [f'pt_dfes_{k}_a'] if p not in N['pt']]
    if missing:
        raise PortError(f'DFES 증원 틀이 없다: {missing}')
    keys = [k for k, _ in TEXTS]
    bad = [t for _, t in TEXTS + list(ENTRY.items()) if not font_ok(t)] + sorted({k for k in keys if keys.count(k) > 1})
    if bad:
        raise PortError(f'문구(글꼴에 없는 글자·겹친 키): {bad[:5]}')


def build(src, out):
    N = load_names(src)
    check_input(src, out, N)
    os.makedirs(out, exist_ok=True)
    for f in os.listdir(src):
        if f.endswith('.txt'):
            shutil.copyfile(os.path.join(src, f), os.path.join(out, f))
    path = lambda f: os.path.join(out, f)  # noqa: E731
    ti = {n: i for i, n in enumerate(N['trp'])}

    def edit(f, fn):
        L, n = split_tail(read_lines(path(f)))
        L = fn(L)
        write_lines(path(f), L + [''] * max(n, 1))

    # ---- 병종: 끝에 보관 병종(외교 보관 병종 기록을 복사해 이름만 바꾼다)
    def troops(L):
        if int(L[1]) != len(N['trp']):
            raise PortError('troops.txt 개수')
        s = next(i for i, x in enumerate(L) if x.split()[:1] == ['trp_dpl_store'])
        h = L[s].split()
        h[0], h[1], h[2] = S, 'NFR_store', 'NFR_store'
        L[1] = L[1].replace(L[1].strip(), str(len(N['trp']) + 1))
        return L + ['', ' '.join(h), *L[s + 1:s + 6]]

    # ---- 부대 틀 78개: 머리는 DFES 증원 틀 a의 것, 병력은 등급표
    def templates(L):
        if int(L[1]) != len(N['pt']):
            raise PortError('party_templates.txt 개수')
        at = {x.split()[0]: i for i, x in enumerate(L) if x.startswith('pt_')}
        add = []
        for k, key in enumerate(NF.KEYS):
            head = L[at[f'pt_dfes_{key}_a']].split()[2:6]
            for kind, pid in zip(NF.PT_KIND, NF.PT[k]):
                tr = NF.template_troops(k, kind)
                sz = NF.stack_size(kind, len(tr))
                st = [f'{ti[t]} {lo} {hi} 0' for t, (lo, hi) in zip(tr, sz)] + ['-1'] * (6 - len(tr))
                add.append(' '.join([pid, txt(f'{{!}}nfr_{key}_{kind}'), *head, *st]) + ' ')
        L[1] = L[1].replace(L[1].strip(), str(len(N['pt']) + len(add)))
        return L + add

    field_min = [NF.template_min(read_lines(os.path.join(src, 'party_templates.txt')), p) for p in NF.FIELD_PT]
    pads = [f'nfr_gap_{i}' for i in range(NF.BASE - len(N['var']))]
    edit('troops.txt', troops)
    edit('party_templates.txt', templates)
    edit('variables.txt', lambda L: L + pads + NF.VARS)

    amod = type('M', (), {})()
    amod.kinds = dict(KINDS)
    amod.N = {k: list(v) for k, v in N.items()}
    amod.N['trp'] += [S]
    amod.N['pt'] += NF.PTS_ALL
    amod.N['var'] += pads + NF.VARS
    amod.N['script'] += NAMES
    amod.N['qstr'] += [f'qstr_nfr_{k}' for k, _ in TEXTS]
    asm = lambda L_, w: assemble(L_, amod, w)  # noqa: E731
    blk = lambda L_, w: ' '.join(block_tokens(asm(L_, w)))  # noqa: E731
    symb = lambda ops: [sym(o, amod.N, amod.kinds) for o in ops]  # noqa: E731

    def scripts(L):
        if int(L[1]) != len(N['script']):
            raise PortError('scripts.txt 개수')
        at = lambda n: next(k for k, x in enumerate(L) if x.split() == [n, '-1']) + 1  # noqa: E731

        def body(n):
            return parse_block(L[at(n)].split(), 0)[0]

        def put(n, ops):
            L[at(n)] = ' ' + ' '.join(block_tokens(ops)) + ' '
        for n, (anchor, lines) in BEFORE.items():
            ops = body(n)
            s = symb(ops)
            hit = [i for i in range(len(s)) if s[i:i + len(anchor)] == anchor]
            if len(hit) != 1:
                raise PortError(f'{n}: 갈고리 자리 {len(hit)}곳(1곳이어야 함)')
            put(n, ops[:hit[0]] + asm(lines, n) + ops[hit[0]:])
        for n, lines in TAIL.items():
            put(n, body(n) + asm(lines, n))
        for n, (pre, lines) in HEAD.items():
            ops = body(n)
            if symb(ops[:len(pre)]) != pre:
                raise PortError(f'{n}: 머리 연산이 다르다 {symb(ops[:len(pre)])}')
            put(n, ops[:len(pre)] + asm(lines, n) + ops[len(pre):])
        for n, (old, lines) in SWAP.items():
            ops = body(n)
            hit = [i for i, x in enumerate(symb(ops)) if x == old]
            if len(hit) != 1:
                raise PortError(f'{n}: 바꿀 줄 {len(hit)}곳(1곳이어야 함)')
            put(n, ops[:hit[0]] + asm(lines, n) + ops[hit[0] + 1:])
        new = {**LG.scripts(field_min)}
        if sorted(new) != sorted(NAMES):
            raise PortError(f'스크립트 목록 {set(new) ^ set(NAMES)}')
        for n in NAMES:
            L += [f'{n} -1', ' ' + blk(new[n], n) + ' ']
        L[1] = L[1].replace(L[1].strip(), str(len(N['script']) + len(NAMES)))
        return L
    def qs(L):
        if int(L[0]) != len(N['qstr']):
            raise PortError('quick_strings.txt 개수')
        L[0] = L[0].replace(L[0].strip(), str(len(N['qstr']) + len(TEXTS)))
        return L + [f'qstr_nfr_{k} {txt(v)}' for k, v in TEXTS]

    def opt(oid, text, ops, cond=()):
        return f'{oid} {blk(list(cond), oid) if cond else "0"} {txt(text)} {blk(ops, oid)} . '

    def insert_opt(L, menu, before, line, after=None):
        i = next(k for k, x in enumerate(L) if x.split()[:1] == [menu])
        n = L[i].split()[-1]
        s = ' ' + L[i + 1] + ' '
        if s.count(f' {before} ') != 1 or (after and s.count(f' {after} ') != 1):
            raise PortError(f'{menu}에 {before}·{after}가 하나가 아니다')
        if after and s.index(f' {after} ') > s.index(f' {before} '):
            raise PortError(f'{menu}: {after} 뒤가 {before}가 아니다')
        L[i] = L[i][:L[i].rindex(n)] + str(int(n) + 1)
        p = s.index(f' {before} ') + 1
        L[i + 1] = (s[:p] + line + s[p:])[1:-1]

    def back_ops():
        return ['try_begin', f'troop_slot_ge {S} {NF.BACK} 1', f'troop_get_slot :l0 {S} {NF.BACK}', f'troop_set_slot {S} {NF.BACK} 0', 'jump_to_menu :l0',
                'else_try_begin', 'leave_encounter', 'change_screen_return', 'end_try']

    def quest_marks(L):
        """메뉴 머리와 선택지 결과의 QUEST_ENDS 호출을 표시로 감싼다. 호출이 있는 줄만 고친다."""
        on, off = [asm([f'troop_set_slot {S} {NF.QMENU} {x}'], 'QMENU') for x in (1, 0)]
        isq = lambda x: x.split()[0] == 'call_script' and x.split()[1] in QUEST_ENDS  # noqa: E731
        count = 0

        def wrap(ops):
            nonlocal count
            out = []
            for o, x in zip(ops, symb(ops), strict=True):
                out += [*on, o, *off] if isq(x) else [o]
                count += isq(x)
            return out
        for i, x in enumerate(L):
            t = x.split()
            if not t or not t[0].startswith('menu_'):
                continue
            ops, j = parse_block(t, 4)
            new = wrap(ops)
            if len(new) != len(ops):
                L[i] = ' '.join(t[:4] + block_tokens(new) + t[j:])
            o, k, line, hit = L[i + 1].split(), 0, [], False
            while k < len(o):      # 선택지: 이름, 조건 블록, 글, 결과 블록, 문 이름
                c, e = parse_block(o, k + 1)
                if any(map(isq, symb(c))):
                    raise PortError(f'{t[0]} {o[k]}: 퀘스트를 끝내는 호출이 조건 블록에 있다')
                q, f = parse_block(o, e + 1)
                new = wrap(q)
                hit |= len(new) != len(q)
                line += [*o[k:e + 1], *block_tokens(new), o[f]]
                k = f + 1
            if hit:
                L[i + 1] = ' ' + ' '.join(line) + ' '
        if not count:
            raise PortError('menus.txt: 퀘스트를 끝내는 호출이 하나도 없다')

    def menus(L):
        if int(L[1]) != len(N['menu']):
            raise PortError('menus.txt 개수')
        quest_marks(L)
        for m, lines in MENU_HEAD.items():
            i = next(k for k, x in enumerate(L) if x.split()[:1] == [m])
            t = L[i].split()
            ops, j = parse_block(t, 4)
            L[i] = ' '.join(t[:4] + block_tokens(asm(lines, m) + ops) + t[j:])
        menu, after, before = CAMP
        insert_opt(L, menu, before, opt('mno_nfr_camp', ENTRY['camp'], [f'start_presentation {UI.STATUS}']), after)
        for menu, before, oid, center in TOWNS:
            k = ['store_faction_of_party :l0 ' + center, 'call_script dfes_of_fac :l0', 'assign :l1 reg0']
            cond = [*k, 'ge :l1 0', 'call_script nfr_can :l1', 'or:eq reg0 0', 'eq nfr_free 1', 'str_store_faction_name 1 :l0']
            insert_opt(L, menu, before, opt(oid, ENTRY['town'], [*k, 'ge :l1 0', *UI.open_recruit(':l1', 2)], cond))
        # 대화 뒤 화면을 여는 메뉴: PEND면 모집 화면, 돌아오면 BACK 메뉴(없으면 지도)
        head = [f'troop_get_slot :l0 {S} {NF.PEND}', 'try_begin', 'eq :l0 1', f'troop_set_slot {S} {NF.PEND} 0', f'start_presentation {UI.RECRUIT}',
                'else_try_begin', *back_ops(), 'end_try']
        L[1] = L[1].replace(L[1].strip(), str(len(N['menu']) + 1))
        return L + [f'{OPEN_MENU} 4096 {txt(ENTRY["open"])} none {blk(head, OPEN_MENU)} 1', ' ' + opt('mno_nfr_open_back', ENTRY['back'], back_ops())]

    def states(L):
        return L + STATES

    def talk(L):
        st = [x for x in read_lines(os.path.join(src, 'dialog_states.txt')) if x.strip()]
        sid = lambda s: (st + STATES).index(s)  # noqa: E731
        fk = ['store_faction_of_troop :l0 g_talk_troop', 'call_script dfes_of_fac :l0', 'assign :l1 reg0']
        cond = ['troop_slot_eq g_talk_troop 2 2', *fk, 'ge :l1 0', 'call_script nfr_can :l1', 'eq reg0 0', 'str_store_faction_name 1 :l0']
        # 장면 안 대화인지는 talk_context로 가린다(0 도시 걷기, 1 궁정, 14 주점, 16 정원). 지도 만남(2)에서도
        # get_player_agent_no가 0 이상이고 current_town이 지난 도시로 남아 있어 행위자 번호로는 못 가린다(게임 확인 2026-12-09).
        scene = ['assign :l3 0', 'try_begin', 'is_between talk_context 0 2', 'assign :l3 1', 'else_try_begin', 'eq talk_context 14', 'assign :l3 1',
                 'else_try_begin', 'eq talk_context 16', 'assign :l3 1', 'end_try']
        # 성문 대화(3, 성 바깥 메뉴의 면담)는 장면이 아니어서 임무를 끝내지 않고 그 성의 바깥 메뉴로 돌아간다
        back = ['assign :l2 0', *scene, 'try_begin', 'eq :l3 1', 'is_between current_town p_town_1 p_castle_1', 'assign :l2 menu_town',
                'else_try_begin', 'eq :l3 1', 'is_between current_town p_castle_1 p_village_1', 'assign :l2 menu_castle_outside',
                'else_try_begin', 'eq talk_context 3', 'is_between g_encountered_party p_castle_1 p_village_1', 'assign :l2 menu_castle_outside', 'end_try']
        cons = [*fk, f'troop_set_slot {S} {NF.SEL} :l1', f'troop_set_slot {S} {NF.FROM} 1', f'troop_set_slot {S} {NF.FRESH} 1', f'troop_set_slot {S} {NF.PEND} 1',
                *back, f'troop_set_slot {S} {NF.BACK} :l2', f'jump_to_menu {OPEN_MENU}', 'try_begin', 'eq :l3 1', 'finish_mission', 'end_try']
        add = [f'dlga_lord_talk:nfr_ask 69631 {sid("lord_talk")}  {blk(cond, "ask")} {txt(ENTRY["ask"])}  {sid("nfr_ask")}  0  NO_VOICEOVER ',
               f'dlga_nfr_ask:close_window 4095 {sid("nfr_ask")}  0 {txt(ENTRY["answer"])}  {sid("close_window")}  {blk(cons, "ask")}  NO_VOICEOVER ']
        L[1] = L[1].replace(L[1].strip(), str(int(L[1]) + len(add)))
        # 선택지는 작별 줄 바로 위(그 줄들 아래면 굴려야 보인다), 답 줄은 끝
        bye = 'dlga_lord_talk:lord_leave_prison'
        i = next((j for j, x in enumerate(L) if x.startswith(bye + ' ')), None)
        if i is None:
            raise PortError(f'conversation.txt에 {bye} 줄이 없다')
        return L[:i] + [add[0]] + L[i:] + [add[1]]

    def pres(L):
        if int(L[1]) != len(N['prsnt']):
            raise PortError('presentations.txt 개수')
        mesh = {n: k for k, n in enumerate(x.split()[0] for x in read_lines(path('meshes.txt')) if x.startswith('mesh_'))}
        lost = [m for m in ('mesh_oso_popup', 'mesh_oso_button', 'mesh_oso_button_down') if m not in mesh]      # 설정 화면의 확인 창
        if lost:
            raise PortError(f'확인 창 메시가 없다: {lost}')
        L[1] = L[1].replace(L[1].strip(), str(len(N['prsnt']) + len(UI.SCREENS)))
        for nm, scr in zip(UI.SCREENS, UI.presentations(mesh), strict=True):
            L = L + ['', f'{nm} 0 {mesh["mesh_load_window"]} 3', *[f'{iv}  {blk(o, nm)} ' for iv, o in zip(('-60.000000', '-61.000000', '-62.000000'), scr)]]
        return L
    amod.N['prsnt'] += UI.SCREENS
    amod.N['menu'] += [OPEN_MENU]
    edit('scripts.txt', scripts)
    edit('quick_strings.txt', qs)
    edit('menus.txt', menus)
    edit('presentations.txt', pres)
    edit('dialog_states.txt', states)
    edit('conversation.txt', talk)
    return dict(troops=1, templates=len(NF.PTS_ALL), pads=len(pads))


def main():
    a = argparse.ArgumentParser()
    a.add_argument('src')
    a.add_argument('out')
    o = a.parse_args()
    try:
        r = build(o.src, o.out)
    except PortError as e:
        print('중단:', e)
        sys.exit(1)
    print(f'  NFR: 보관 병종 {r["troops"]}, 부대 틀 {r["templates"]}, 채움 변수 {r["pads"]}')


if __name__ == '__main__':
    main()
