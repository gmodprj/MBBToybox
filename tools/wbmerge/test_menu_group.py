"""menu_group.py 시험(빌드 24단계, 2차 최종 검수 U17·U18).

1. 도시 메뉴 묶기: 자체 줄 셋 자리에 묶음 줄 하나(떠난다 바로 앞). 새 메뉴 둘은 목록 끝, 두 메뉴의 머리·선택지 줄 밖은 바이트 단위로 같다.
2. 묶음 줄 조건: 입력의 세 조건을 그대로 이어 붙인 '하나라도' 블록의 구조와 여덟 조합의 결과.
3. 하위 메뉴: 옮긴 줄의 조건·글·결과·문이 그대로, 돌아가기 줄, 머리 줄.
4. 멈춤과 일부: 이미 적용된 입력, 선택지 중복, 짝이 맞지 않는 조건 등은 멈추고, 묶을 줄이 하나뿐이면 원래 메뉴를 그대로 둔다.
5. 야영 보기 기능 묶기(모드 기능 메뉴): 1~4와 같은 것을 본다.

실행: py -I -X utf8 tools/wbmerge/test_menu_group.py <체인 출력의 base23(23단계 뒤 모듈)>
"""
import itertools
import os
import shutil
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import camp_menu as CM  # noqa: E402
import menu_group as MG  # noqa: E402
from pf_settings import txt  # noqa: E402
from port_items import PortError, OPC, op_name  # noqa: E402
from wbfmt import read_lines, write_lines, load_names, parse_block  # noqa: E402

fails = []
TAG = {k: v << 56 for k, v in dict(reg=1, menu=12, script=13, loc=17).items()}
J, ASSIGN, TRY, ELSE, END, EQ, CALL = (OPC[k] for k in ('jump_to_menu', 'assign', 'try_begin', 'else_try_begin', 'end_try', 'eq', 'call_script'))


def check(ok, msg):
    if not ok:
        fails.append(msg); print('  실패:', msg)


def menus(d):
    """메뉴 이름 -> (머리 토큰, 선택지 목록), 줄 목록."""
    L = read_lines(os.path.join(d, 'menus.txt')); out = {}
    for k, x in enumerate(L):
        t = x.split()
        if t and t[0].startswith('menu_') and k + 1 < len(L):
            out[t[0]] = (t, CM.parse_opts(L[k + 1]))
    return out, L


def ids(opts):
    return [o[0] for o in opts]


def plain(opts):
    """견주기 쉬운 꼴(연산을 튜플로)."""
    f = lambda ops: tuple((o[0], tuple(o[1])) for o in ops)  # noqa: E731
    return [(o[0], f(o[1]), o[2], f(o[3]), o[4]) for o in opts]


def local_free(conds):
    """세 조건에 나오는 지역 변수의 가장 큰 번호 + 1(없으면 0)."""
    used = [a & ((1 << 56) - 1) for c in conds for _, args in c for a in args if a > 0 and a >> 56 == 17]
    return max(used) + 1 if used else 0


def passes(ops, spans, truth):
    """묶음 줄 조건을 돌려 통과하는지. 제어 연산(try·else_try·end_try·assign·eq)만 스스로 처리하고,
    spans의 구간(옮긴 줄의 조건)은 truth가 참이면 모두 지나가고 거짓이면 첫 연산에서 실패한 것으로 본다."""
    start = {a: (b, t) for (a, b), t in zip(spans, truth)}; V = {}; i, depth = 0, 0

    def skip(i, level, to_else):
        """i부터 같은 깊이(level)의 다음 else_try_begin(to_else일 때)이나 end_try의 자리."""
        d = level
        while True:
            n = op_name(ops[i][0])
            if n.startswith('try_'):
                d += 1
            elif d == level and (n == 'end_try' or to_else and n == 'else_try_begin'):
                return i
            elif n == 'end_try':
                d -= 1
            i += 1
    while i < len(ops):
        if i in start and start[i][0] > i:
            end, ok = start[i]
            if ok:
                i = end; continue
            if not depth:
                return False
            i = skip(i, depth, True)
            if op_name(ops[i][0]) == 'else_try_begin':
                i += 1
            continue
        n, a = op_name(ops[i][0]), ops[i][1]
        if n == 'try_begin':
            depth += 1
        elif n == 'else_try_begin':      # 앞 갈래가 끝까지 갔다: end_try로
            i = skip(i + 1, depth, False); continue
        elif n == 'end_try':
            depth -= 1
        elif n == 'assign':
            V[a[0]] = a[1]
        elif n == 'eq':
            if V.get(a[0], 0) != a[1]:
                return False
        else:
            raise AssertionError(f'조건 구간 밖의 연산 {n}')
        i += 1
    return True


def cond_checks(entry, conds, tag):
    """묶음 줄 조건의 구조(연산 단위)와 여덟 조합."""
    f = TAG['loc'] | local_free(conds); one = [ASSIGN, [f, 1]]
    want, spans = [[ASSIGN, [f, 0]], [TRY, []]], []
    for k, c in enumerate(conds):
        want += [[ELSE, []]] if k else []
        spans.append((len(want), len(want) + len(c))); want += [[o[0], list(o[1])] for o in c] + [one]
    want += [[END, []], [EQ, [f, 1]]]
    got = [[o[0], list(o[1])] for o in entry[1]]
    check(got == want, f'{tag}: 묶음 줄 조건의 구조가 다르다(연산 {len(got)}개, 기대 {len(want)}개)')
    if got == want:
        bad = [t for t in itertools.product((False, True), repeat=len(conds)) if passes(entry[1], spans, t) != any(t)]
        check(not bad, f'{tag}: 하나라도 참일 때만 보여야 한다. 어긋난 조합 {bad}')


def sub_checks(src_opts, names, sub, back, parent, title, back_text, head_ops, flags, tag):
    """하위 메뉴의 줄과 머리."""
    head, opts = sub
    check(ids(opts) == names + [back], f'{tag} 선택지: {ids(opts)}')
    by = {o[0]: o for o in src_opts}
    check(plain(opts[:-1]) == plain([by[n] for n in names]), f'{tag}: 옮긴 줄의 조건·글·결과·문이 입력과 다르다')
    check(plain(opts[-1:]) == [(back, (), txt(back_text), ((J, (TAG['menu'] | parent,)),), '.')], f'{tag}: 돌아가기 줄 {plain(opts[-1:])}')
    ops, e = parse_block(head, 4)
    check(head[1:4] == [flags, txt(title), 'none'] and [[o[0], list(o[1])] for o in ops] == head_ops and head[e:] == [str(len(opts))], f'{tag}: 머리 줄 {head[:4]}, 연산 {len(ops)}개, 끝 {head[e:]}')


def main(src):
    print('입력:', src)
    tmp = tempfile.mkdtemp(prefix='mg_')

    def edit(menu, fn, tag, extra=0):
        """만든 입력: menu의 선택지 목록을 fn(목록)의 결과로 바꿔 쓴다. 머리 줄 끝의 수는 실제 수 + extra."""
        d = os.path.join(tmp, tag); os.makedirs(d)
        for f in os.listdir(src):
            if f.endswith('.txt'):
                shutil.copyfile(os.path.join(src, f), os.path.join(d, f))
        p = os.path.join(d, 'menus.txt'); L = read_lines(p); k = next(i for i, x in enumerate(L) if x.split()[:1] == [menu])
        opts = fn(CM.parse_opts(L[k + 1])); L[k] = ' '.join(L[k].split()[:-1] + [str(len(opts) + extra)])
        L[k + 1] = ' ' + ' '.join(CM.opt_line(o) for o in opts) + ' '
        write_lines(p, L); return d

    def stops(tag, why, d, out=None):
        try:
            MG.build(d, out or d + '_out'); got = None
        except PortError as e:
            got = str(e)
        check(got is not None and why in got, f'{tag}: 사유 {got}(기대 "{why}")')
    drop = lambda names: lambda o: [x for x in o if x[0] not in names]  # noqa: E731
    twice = lambda oid: lambda o: o + [next(x for x in o if x[0] == oid)]  # noqa: E731
    cond = lambda oid, ops: lambda o: [(x[0], ops + x[1], *x[2:]) if x[0] == oid else x for x in o]  # noqa: E731
    tail_op = lambda oid, op: lambda o: [(*x[:3], list(x[3]) + [op], x[4]) if x[0] == oid else x for x in o]  # noqa: E731
    try:
        N = load_names(src); nm = len(N['menu']); before, LB = menus(src); at = N['menu'].index
        out = os.path.join(tmp, 'out'); log = MG.build(src, out); after, LA = menus(out)
        ti, vi = nm, nm + 1      # 새 메뉴 번호
        print('1. 도시 메뉴 묶기')
        check(set(os.listdir(out)) == {'menus.txt', 'scripts.txt'}, 'F11 메뉴와 정렬 알림 스크립트만 출력')
        old = read_lines(os.path.join(src, 'scripts.txt'))
        new = read_lines(os.path.join(out, 'scripts.txt')) if os.path.exists(os.path.join(out, 'scripts.txt')) else old
        row = next(i for i, line in enumerate(old) if line.startswith('pf_sort_troop_inventory_by_item_type ')) + 1
        q = (22 << 56) | N['qstr'].index('qstr_sort_inventory')
        check(len(old) == len(new) and [i for i, pair in enumerate(zip(old, new)) if pair[0] != pair[1]] == [row], 'F11 정렬 외 스크립트 불변')
        a, _ = parse_block(old[row].split(), 0)
        b, _ = parse_block(new[row].split(), 0)
        check(sum(x[0] == 1105 and x[1][0] == q for x in a) == 1 and
              [(x[0], list(x[1])) for x in b] == [(2320, [94, q]) if x[0] == 1105 and x[1][0] == q else (x[0], list(x[1])) for x in a],
              'F11 정렬 알고리즘 보존, 성공 한 줄만 메뉴 본문으로')
        got = [x.split()[0] for x in LA if x.startswith('menu_')]
        check(int(LA[1]) == nm + 2 == len(got), f'메뉴 수 {LA[1]} != {nm + 2}')
        check(got[-2:] == ['menu_town_mods', 'menu_camp_view'] and got[:-2] == N['menu'], f'새 메뉴는 끝에, 기존 메뉴 순서는 그대로: 끝 {got[-2:]}')
        at_line = {m: next(k for k, x in enumerate(LB) if x.split()[:1] == [m]) for m in (MG.TOWN, MG.CAMP_MODS)}
        mine = {k + d for k in at_line.values() for d in (0, 1)}
        check([k for k in range(2, len(LB)) if LB[k].strip() and LA[k] != LB[k]] == sorted(mine), '도시·모드 기능 메뉴의 머리·선택지 줄 밖의 줄이 바뀌었다')
        tb, ta = before[MG.TOWN][1], after[MG.TOWN][1]
        check([n for n in MG.TOWN_OPTS if n in ids(tb)] == MG.TOWN_OPTS == log['town'], f'입력에 도시 쪽 자체 줄 셋이 다 있어야 한다: {log["town"]}')
        rest = [n for n in ids(tb) if n not in MG.TOWN_OPTS]; k = rest.index('mno_town_leave')
        check(ids(ta) == rest[:k] + ['mno_town_mods_open'] + rest[k:], f'도시 메뉴 순서: {ids(ta)[-6:]}')
        check(plain([o for o in ta if o[0] != 'mno_town_mods_open']) == plain([o for o in tb if o[0] in rest]), '도시 메뉴에 남은 줄의 내용이 바뀌었다')
        check(before[MG.TOWN][0][:-1] == after[MG.TOWN][0][:-1] and int(after[MG.TOWN][0][-1]) == len(ta) == len(tb) - 2, '도시 메뉴 머리 줄(선택지 수만 다름)')
        entry = next(o for o in ta if o[0] == 'mno_town_mods_open')
        check(plain([entry])[0][2:] == (txt('모드 기능을 연다.'), ((J, (TAG['menu'] | ti,)),), '.'), '도시 묶음 줄의 글·결과')
        print('2. 묶음 줄 조건')
        by = {o[0]: o for o in tb}
        cond_checks(entry, [by[n][1] for n in MG.TOWN_OPTS], '도시')
        print('3. 하위 메뉴')
        call = lambda s: [CALL, [TAG['script'] | N['script'].index(s)]]  # noqa: E731
        sub_checks(tb, MG.TOWN_OPTS, after[MG.TOWN_MENU], 'mno_town_mods_back', at(MG.TOWN), '모드 기능을 고르십시오.', '돌아간다.', [call('qgp_sync'), call('set_town_picture')], '4096', '도시 하위 메뉴')
        print('4. 멈춤과 일부')
        d = edit(MG.TOWN, lambda o: o, 'again'); shutil.copyfile(os.path.join(out, 'menus.txt'), os.path.join(d, 'menus.txt'))
        stops('이미 적용된 입력', '이미 메뉴 묶기가 적용된 입력', d)
        stops('출력이 입력과 같음', '출력 폴더가 입력 안', src, src)
        stops('도시 선택지 중복', '둘 이상', edit(MG.TOWN, twice('mno_dpl_donate_town'), 'dup'))
        stops('도시 기준 줄 없음', 'mno_town_leave가 0개', edit(MG.TOWN, drop(['mno_town_leave']), 'noleave'))
        stops('새 선택지 이름이 이미 있음', '새 선택지 이름이 이미 있다', edit(MG.TOWN, lambda o: o + [('mno_town_mods_open', *o[0][1:])], 'newid'))
        stops('머리 줄의 선택지 수가 다름', '머리 줄 구조', edit(MG.TOWN, lambda o: o, 'count', 1))
        stops('try와 end_try의 짝', 'try와 end_try 수가 다르다', edit(MG.TOWN, cond('mno_dpl_donate_town', [[TRY, []]]), 'try'))
        d = edit(MG.TOWN, lambda o: o, 'num'); p = os.path.join(d, 'menus.txt'); L = read_lines(p); L[1] = str(nm + 1); write_lines(p, L)
        stops('메뉴 수가 다름', 'menus.txt 개수', d)
        for left in ([], ['mno_dpl_donate_town']):
            d = edit(MG.TOWN, drop([n for n in MG.TOWN_OPTS if n not in left]), f'few{len(left)}'); r = MG.build(d, d + '_out'); b, _ = menus(d); a, LM = menus(d + '_out')
            check(r['town'] == [] and a[MG.TOWN] == b[MG.TOWN] and ids(a[MG.TOWN_MENU][1]) == ['mno_town_mods_back'] and int(LM[1]) == nm + 2, f'묶을 줄 {len(left)}개: 도시 메뉴 그대로, 하위 메뉴는 돌아가기뿐, 메뉴 수 + 2')
        d = edit(MG.TOWN, drop(['mno_nfr_town']), 'two'); r = MG.build(d, d + '_out'); a, _ = menus(d + '_out')
        check(r['town'] == MG.TOWN_OPTS[:2] and ids(a[MG.TOWN_MENU][1]) == MG.TOWN_OPTS[:2] + ['mno_town_mods_back'], f'묶을 줄 2개(병영을 뺀 빌드): {r["town"]}')
        cond_checks(next(o for o in a[MG.TOWN][1] if o[0] == 'mno_town_mods_open'), [by[n][1] for n in MG.TOWN_OPTS[:2]], '도시 줄 2개')
        d = edit(MG.TOWN, tail_op('mno_dpl_donate_town', [J, [TAG['menu'] | at(MG.TOWN)]]), 'jump'); MG.build(d, d + '_out'); a, _ = menus(d + '_out')
        o = next(x for x in a[MG.TOWN_MENU][1] if x[0] == 'mno_dpl_donate_town')
        check(plain([o])[0][3] == plain([by['mno_dpl_donate_town']])[0][3] + ((J, (TAG['menu'] | ti,)),), '결과의 도시 메뉴로 가기가 하위 메뉴로 바뀌지 않았다')
        mid = lambda o: [y for x in o for y in ([('mno_zz_mid', [], 'x', [], '.'), x] if x[0] == 'mno_town_leave' else [x])]  # noqa: E731
        d = edit(MG.TOWN, mid, 'mid'); MG.build(d, d + '_out'); a, _ = menus(d + '_out')
        check(ids(a[MG.TOWN][1])[k - 1:k + 3] == [rest[k - 1], 'mno_zz_mid', 'mno_town_mods_open', 'mno_town_leave'], f'다른 줄이 끼어도 묶음 줄은 떠난다 바로 앞: {ids(a[MG.TOWN][1])[k - 1:k + 3]}')
        extra = [[EQ, [TAG['reg'] | 5, 7]]]      # 앞 단계가 조건을 바꾸면(DPL의 기부 조건) 묶음 줄도 따라간다
        d = edit(MG.TOWN, cond('mno_dpl_donate_town', extra), 'follow'); MG.build(d, d + '_out'); a, _ = menus(d + '_out')
        cond_checks(next(x for x in a[MG.TOWN][1] if x[0] == 'mno_town_mods_open'), [(extra if n == 'mno_dpl_donate_town' else []) + by[n][1] for n in MG.TOWN_OPTS], '바뀐 조건을 따라감')
        print('5. 야영 보기 기능 묶기')
        cb, ca = before[MG.CAMP_MODS][1], after[MG.CAMP_MODS][1]
        check(log['view'] == MG.VIEW_OPTS, f'입력에 보기 줄 넷이 다 있어야 한다: {log["view"]}')
        want = [n if n != MG.VIEW_OPTS[0] else 'mno_camp_view_open' for n in ids(cb) if n not in MG.VIEW_OPTS[1:]]
        check(ids(ca) == want and ids(ca)[-1] == 'mno_camp_mods_back', f'모드 기능 메뉴 순서: {ids(ca)}')
        check(len(ca) == len(cb) - 3 <= 9 and int(after[MG.CAMP_MODS][0][-1]) == len(ca), f'모드 기능 메뉴 줄 수 {len(cb)} → {len(ca)}(조건부 줄이 다 켜져도 9줄 이하)')
        check(before[MG.CAMP_MODS][0][:-1] == after[MG.CAMP_MODS][0][:-1], '모드 기능 메뉴의 머리 줄은 선택지 수만 다르다')
        check(plain([o for o in ca if o[0] != 'mno_camp_view_open']) == plain([o for o in cb if o[0] not in MG.VIEW_OPTS]), '모드 기능 메뉴에 남은 줄의 내용이 바뀌었다')
        entry = next(o for o in ca if o[0] == 'mno_camp_view_open')
        check(plain([entry])[0][2:] == (txt('정렬과 보기 기능을 연다. (소지품, 부대, 세력 관계, 보석)'), ((OPC['str_clear'], (94,)), (J, (TAG['menu'] | vi,))), '.'), 'F11 새 진입 시 이전 성공 문구 비움')
        cby = {o[0]: o for o in cb}; cond_checks(entry, [cby[n][1] for n in MG.VIEW_OPTS], '야영')
        hops = [[o[0], list(o[1])] for o in parse_block(before[MG.CAMP_MODS][0], 4)[0]]
        expected_view = [(*o[:3], list(o[3]) + [[J, [TAG['menu'] | vi]]], o[4]) if o[0] == 'mno_pf_sort_inventory' else o for o in cb]
        sub_checks(expected_view, MG.VIEW_OPTS, after[MG.VIEW_MENU], 'mno_camp_view_back', at(MG.CAMP_MODS), '정렬과 보기 기능을 고르십시오.^{s94}', '모드 기능으로 돌아간다.', hops, before[MG.CAMP_MODS][0][1], '보기 하위 메뉴')
        stops('보기 선택지 중복', '둘 이상', edit(MG.CAMP_MODS, twice('mno_pf_sort_party'), 'vdup'))
        stops('모드 기능 메뉴의 돌아가기 없음', 'mno_camp_mods_back가 0개', edit(MG.CAMP_MODS, drop(['mno_camp_mods_back']), 'vback'))
        d = edit(MG.CAMP_MODS, drop(MG.VIEW_OPTS[1:]), 'vone'); r = MG.build(d, d + '_out'); b, _ = menus(d); a, LM = menus(d + '_out')
        check(r['view'] == [] and a[MG.CAMP_MODS] == b[MG.CAMP_MODS] and ids(a[MG.VIEW_MENU][1]) == ['mno_camp_view_back'] and int(LM[1]) == nm + 2, '보기 줄 하나: 모드 기능 메뉴 그대로, 하위 메뉴는 돌아가기뿐')
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    print('결과:', '통과' if not fails else f'실패 {len(fails)}건')
    sys.exit(1 if fails else 0)


if __name__ == '__main__':
    ARGS = [a for a in sys.argv[1:] if not a.startswith('--')]
    if not ARGS:
        raise SystemExit('사용: py -I -X utf8 tools/wbmerge/test_menu_group.py <체인 출력의 base23>')
    if not os.path.exists(os.path.join(ARGS[0], 'menus.txt')):
        raise SystemExit(f'입력 없음: {ARGS[0]}')
    main(os.path.abspath(ARGS[0]))
