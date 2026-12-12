"""camp_menu.py 시험(빌드 21단계, 2026-12-07).

1. 20단계 뒤 모듈에 돌리면 menu_camp_action에서 이름·깃발·복장 7개와 모드 선택지가 빠지고 하위 메뉴로 가는 선택지 둘이 생긴다.
   새 메뉴 2개는 목록 끝에 붙고 다른 메뉴 줄은 그대로다(메뉴 번호가 바뀌지 않음).
2. 옮긴 선택지는 조건·글이 그대로이고, 결과의 '행동 메뉴로 돌아가기'만 그 하위 메뉴로 바뀐다. 하위 메뉴마다 돌아가기 선택지가 있다.
   옮긴 선택지가 여는 메뉴(민간 복장 안내, 봉신 칭호, 병종 공방)의 복귀도 그 하위 메뉴로 바뀌어 행동 메뉴로 가는 이동은 세 곳만 남는다(V057).
3. 이미 적용된 입력, 이름·깃발 선택지가 빠지거나 둘인 입력, 모드 선택지가 둘인 입력, 새 선택지 이름이 이미 있는 입력, 머리 줄 구조가 다른 입력은 멈춘다.
   모드 선택지가 일부 빠진 입력(빌드 스위치)은 있는 것만 옮기고, 하나도 없으면 하위 메뉴를 여는 줄 없이 끝난다.
   옮긴 선택지가 여는 메뉴(FOLLOW)는 있는데 바꿀 이동이 없으면 멈추고, 그 메뉴가 없으면 건너뛴다.
4. 결과에 '행동 메뉴로 돌아가기'가 있는 만든 입력에서 그 이동이 옮긴 하위 메뉴로 바뀐다(지금 입력의 옮긴 선택지에는 그 이동이 없다).

실행: py -I -X utf8 tools/wbmerge/test_camp_menu.py <20단계 뒤 모듈 폴더(체인 출력의 base20)>
"""
import os
import shutil
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import camp_menu as CM  # noqa: E402
from port_items import PortError  # noqa: E402
from wbfmt import read_lines, write_lines, load_names  # noqa: E402

ARGS = [a for a in sys.argv[1:] if not a.startswith('--')]
SRC = ARGS[0] if ARGS else None
if SRC is None:
    raise SystemExit('사용: py -I -X utf8 tools/wbmerge/test_camp_menu.py <체인 출력의 base20>')
if not os.path.exists(os.path.join(SRC, 'menus.txt')):
    raise SystemExit(f'입력 없음: {SRC}')
fails = []
MENU_TAG = 12 << 56
JUMP = 2060


def check(ok, msg):
    if not ok:
        fails.append(msg); print('  실패:', msg)


def copy(dst):
    os.makedirs(dst)
    for f in os.listdir(SRC):
        if f.endswith('.txt'):
            shutil.copyfile(os.path.join(SRC, f), os.path.join(dst, f))
    return dst


def menus(d):
    """메뉴 이름 -> (머리 토큰, 선택지 목록)."""
    L = read_lines(os.path.join(d, 'menus.txt'))
    out = {}
    for k, x in enumerate(L):
        t = x.split()
        if t and t[0].startswith('menu_') and k + 1 < len(L):
            out[t[0]] = (t, CM.parse_opts(L[k + 1]))
    return out, L


def jumps(ops):
    return [a[0] - MENU_TAG for opc, a in ops if opc == JUMP]


def camp_opts(d, edit, extra=0):
    """만든 입력: menu_camp_action의 선택지 목록을 edit(목록)의 결과로 바꿔 쓴다. 머리 줄 끝의 선택지 수는 실제 수 + extra."""
    p = os.path.join(d, 'menus.txt'); L = read_lines(p)
    k = [i for i, x in enumerate(L) if x.split()[:1] == [CM.CAMP]][0]
    opts = edit(CM.parse_opts(L[k + 1]))
    L[k] = ' '.join(L[k].split()[:-1] + [str(len(opts) + extra)])
    L[k + 1] = ' ' + ' '.join(CM.opt_line(o) for o in opts) + ' '
    write_lines(p, L)
    return d


def refuses(d):
    try:
        CM.build(d, d + '_out')
    except PortError as e:
        return str(e)
    return None


tmp = tempfile.mkdtemp(prefix='cm_')
try:
    print('1. 정리 결과')
    N = load_names(SRC)
    nm = len(N['menu'])
    before, LB = menus(SRC)
    out = os.path.join(tmp, 'out')
    log = CM.build(SRC, out)
    after, LA = menus(out)
    check(int(LA[1]) == nm + 2, f'메뉴 개수 {LA[1]} != {nm + 2}')
    names_after = [x.split()[0] for x in LA if x.split()[:1] and x.split()[0].startswith('menu_')]
    check(names_after[-2:] == [CM.NAMES_MENU, CM.MODS_MENU], f'새 메뉴가 끝에 없다: {names_after[-2:]}')
    check(names_after[:-2] == N['menu'], '기존 메뉴 순서가 바뀌었다')
    cidx = N['menu'].index(CM.CAMP)
    ni, mi = nm, nm + 1
    # 행동 메뉴 줄 외에는 그대로
    ca = [k for k, x in enumerate(LB) if x.split()[:1] == [CM.CAMP]][0]
    follow = [(m, sub) for sub, ms in CM.FOLLOW.items() for m in ms]
    fk = {k + 1 for k, x in enumerate(LB) if x.split()[:1] and x.split()[0] in dict(follow)}      # 복귀를 바꾸는 메뉴의 선택지 줄(2절에서 본다)
    same = all(LA[k] == LB[k] for k in range(2, len(LB)) if k not in {ca, ca + 1} | fk and LB[k].strip())
    check(same, '행동 메뉴 밖의 줄이 바뀌었다')
    old_ids = [o[0] for o in before[CM.CAMP][1]]
    kept = [o[0] for o in after[CM.CAMP][1]]
    mods_here = [o for o in CM.MODS_OPTS if o in old_ids]
    check(len(mods_here) == len(CM.MODS_OPTS), f'입력에 모드 선택지가 다 있어야 한다: {mods_here}')
    check(not set(kept) & set(CM.NAMES_OPTS + CM.MODS_OPTS), '옮긴 선택지가 행동 메뉴에 남았다')
    check(kept == [o for o in old_ids if o not in CM.NAMES_OPTS + CM.MODS_OPTS][:kept.index('mno_camp_names_open')]
          + ['mno_camp_names_open', 'mno_camp_mods_open']
          + [o for o in old_ids if o not in CM.NAMES_OPTS + CM.MODS_OPTS][kept.index('mno_camp_names_open'):],
          f'행동 메뉴 순서: {kept}')
    check(kept.index('mno_camp_names_open') + 2 == kept.index(CM.FIRST_KEEP), '하위 메뉴 선택지가 포로 모집 앞이 아니다')
    check(len(kept) <= 10, f'행동 메뉴가 아직 길다: {len(kept)}개')
    check(int(after[CM.CAMP][0][-1]) == len(kept), '행동 메뉴 선택지 수 칸')
    by_a = {o[0]: o for o in after[CM.CAMP][1]}
    check(jumps(by_a['mno_camp_names_open'][3]) == [ni], '이름 하위 메뉴로 가지 않는다')
    check(jumps(by_a['mno_camp_mods_open'][3]) == [mi], '모드 하위 메뉴로 가지 않는다')
    print('2. 하위 메뉴')
    by_b = {o[0]: o for o in before[CM.CAMP][1]}
    for menu, idx, ids in ((CM.NAMES_MENU, ni, CM.NAMES_OPTS), (CM.MODS_MENU, mi, mods_here)):
        head, opts = after[menu]
        got = [o[0] for o in opts]
        back = menu.replace('menu_', 'mno_') + '_back'
        check(got == ids + [back], f'{menu} 선택지: {got}')
        check(int(head[-1]) == len(opts), f'{menu} 선택지 수 칸')
        check(head[1] == before[CM.CAMP][0][1] and head[3:-1] == before[CM.CAMP][0][3:-1], f'{menu} 머리(깃발·메시·머리 연산)가 원래와 다르다')
        check(jumps({o[0]: o for o in opts}[back][3]) == [cidx], f'{back}가 행동 메뉴로 가지 않는다')
        for o in opts[:-1]:
            b = by_b[o[0]]
            check(o[1] == b[1] and o[2] == b[2] and o[4] == b[4], f'{o[0]} 조건·글이 바뀌었다')
            check(len(o[3]) == len(b[3]), f'{o[0]} 결과 길이')
            want = [idx if j == cidx else j for j in jumps(b[3])]
            check(jumps(o[3]) == want, f'{o[0]} 돌아가기 {jumps(o[3])} != {want}')
            rest = [(op, a) for op, a in o[3] if op != JUMP] == [(op, a) for op, a in b[3] if op != JUMP]
            check(rest, f'{o[0]} 돌아가기 밖의 결과가 바뀌었다')
    # 2026-12-07 기준 옮긴 선택지 가운데 결과에서 바로 행동 메뉴로 돌아가는 것은 없다(화면을 띄우거나 다른 메뉴로 간다).
    # 화면을 닫으면 엔진이 띄운 메뉴(이제 하위 메뉴)로 돌아온다. 옮긴 선택지가 여는 다른 메뉴(FOLLOW)의 복귀는 따로 바꾼다.
    check([m for m, _ in follow if m not in N['menu']] == [], f'입력에 복귀를 바꿀 메뉴가 다 있어야 한다: {follow}')
    for m, sub in follow:
        idx = {CM.NAMES_MENU: ni, CM.MODS_MENU: mi}[sub]; a, b = after[m][1], before[m][1]
        got = [j for o in a for j in jumps(o[3])]
        check(got.count(idx) == 1 and cidx not in got, f'세 메뉴의 복귀가 하위 메뉴: {m} {got}(기대 {idx})')
        back = lambda ops: [[op, [MENU_TAG | cidx] if op == JUMP and x[0] == MENU_TAG | idx else list(x)] for op, x in ops]  # noqa: E731,B023
        check([(*o[:3], back(o[3]), o[4]) for o in a] == [(*o[:3], [[op, list(x)] for op, x in o[3]], o[4]) for o in b] and after[m][0] == before[m][0],
              f'{m}: 이동 하나 밖의 내용이 바뀌었다')
    check(log.get('follow') == [(m, 1) for m, _ in follow], f'돌려주는 기록: {log.get("follow")}')
    got = [o[0] for _, opts in after.values() for o in opts if cidx in jumps(o[3])]
    check(sorted(got) == ['mno_camp_action', 'mno_camp_mods_back', 'mno_camp_names_back'], f'행동 메뉴로 가는 이동은 세 곳뿐: {got}')
    p = os.path.join(SRC, 'presentations.txt')       # 21단계는 이 파일을 쓰지 않는다(병종 공방 화면의 복귀는 9단계가 정한다)
    if os.path.exists(p):
        t = ' '.join(read_lines(p)).split(); want = [str(JUMP), '1', str(MENU_TAG | cidx)]
        got = sum(t[k:k + 3] == want for k in range(len(t)))
        check(got == 0, f'화면에서 행동 메뉴로 가는 이동은 없다: {got}개')
    print('3. 멈춤과 일부 모드')
    d = copy(os.path.join(tmp, 'again'))
    shutil.copyfile(os.path.join(out, 'menus.txt'), os.path.join(d, 'menus.txt'))
    check(refuses(d) is not None, '이미 적용된 입력에서 멈추지 않았다')
    d = copy(os.path.join(tmp, 'noname'))
    p = os.path.join(d, 'menus.txt')
    L = read_lines(p)
    L[ca + 1] = L[ca + 1].replace(' mno_action_rename_order ', ' mno_action_rename_order_x ')
    write_lines(p, L)
    check(refuses(d) is not None, '이름 선택지가 빠진 입력에서 멈추지 않았다')
    d = copy(os.path.join(tmp, 'part'))
    p = os.path.join(d, 'menus.txt')
    L = read_lines(p)
    L[ca + 1] = L[ca + 1].replace(' mno_dpl_camp ', ' mno_dpl_campx ')
    write_lines(p, L)
    r = CM.build(d, d + '_out')
    check(r['mods'] == [o for o in CM.MODS_OPTS if o != 'mno_dpl_camp'], f'일부 모드: {r["mods"]}')
    check('mno_dpl_campx' in r['kept'], '이름이 다른 선택지는 행동 메뉴에 남아야 한다')
    # 만든 입력의 멈춤 사례(CMP-T02). 선택지를 하나 더 붙일 때는 머리 줄의 수도 맞춘다(맞추지 않으면 머리 줄 구조 검사가 먼저 걸린다)
    d = camp_opts(copy(os.path.join(tmp, 'nomods')), lambda o: [x for x in o if x[0] not in CM.MODS_OPTS])
    try:
        r = CM.build(d, d + '_out')
    except PortError as e:
        check(False, f'(가) 모드 선택지 0개에서 멈춤: {e}')
    else:
        mo, LM = menus(d + '_out'); got = [o[0] for o in mo[CM.CAMP][1]]
        check(r['mods'] == [], f'(가) 모드 선택지 0개: {r["mods"]}')
        check('mno_camp_mods_open' not in got and 'mno_camp_names_open' in got, f'(가) 행동 메뉴: {got}')
        check([o[0] for o in mo[CM.MODS_MENU][1]] == ['mno_camp_mods_back'], '(가) 모드 기능 메뉴의 선택지는 돌아가기뿐')
        check(int(LM[1]) == nm + 2 == sum(x.startswith('menu_') for x in LM), f'(가) 메뉴 수 {LM[1]} != {nm + 2}')
    twice = lambda oid, new=None: lambda o: o + [(new or oid, *next(x for x in o if x[0] == oid)[1:])]      # noqa: E731  선택지 하나를 끝에 한 번 더
    for tag, edit, extra, why in (('(나) 같은 모드 선택지 둘', twice('mno_action_uis'), 0, '모드 선택지가 둘 이상'),
                                  ('(다) 같은 이름 선택지 둘', twice('mno_action_modify_banner'), 0, 'mno_action_modify_banner가 2개'),
                                  ('(라) 새 선택지 이름이 이미 있음', twice('mno_action_modify_banner', 'mno_camp_mods_x'), 0, '새 선택지 이름이 이미 있다'),
                                  ('(마) 머리 줄의 선택지 수가 다름', lambda o: o, 1, '머리 줄 구조')):
        got = refuses(camp_opts(copy(os.path.join(tmp, f'stop{len(os.listdir(tmp))}')), edit, extra))
        check(got is not None and why in got, f'{tag}: 사유 {got}(기대 "{why}")')
    for m, sub in follow:                            # 복귀를 바꾸는 메뉴(V057)
        d = copy(os.path.join(tmp, f'nojump_{m}')); p = os.path.join(d, 'menus.txt'); L = read_lines(p)
        k = next(i for i, x in enumerate(L) if x.split()[:1] == [m])
        L[k + 1] = ' ' + ' '.join(CM.opt_line((*o[:3], [x for x in o[3] if x[0] != JUMP or x[1][0] != MENU_TAG | cidx], o[4])) for o in CM.parse_opts(L[k + 1])) + ' '
        write_lines(p, L); got = refuses(d)
        check(got is not None and m in got and '이동이 없다' in got, f'메뉴는 있는데 이동이 없음({m}): 사유 {got}')
        d = copy(os.path.join(tmp, f'nomenu_{m}')); p = os.path.join(d, 'menus.txt'); L = read_lines(p)
        L[k] = L[k].replace(m, m + '_x', 1); write_lines(p, L)
        r = CM.build(d, d + '_out'); mo, _ = menus(d + '_out')
        check(r['follow'] == [(x, 1) for x, _ in follow if x != m] and mo[m + '_x'] == menus(d)[0][m + '_x'], f'메뉴가 없음({m}): {r["follow"]}')
    try:
        CM.build(SRC, SRC)
        check(False, '출력이 입력과 같아도 멈추지 않았다')
    except PortError:
        pass
    print('4. 돌아가는 곳 바꾸기(만든 입력)')
    mod_o = 'mno_pf_sort_party' if 'mno_pf_sort_party' in old_ids else mods_here[0]
    name_o = 'mno_action_rename_party'
    d = camp_opts(copy(os.path.join(tmp, 'jump')),
                  lambda o: [(*x[:3], list(x[3]) + [[JUMP, [MENU_TAG | cidx]]], x[4]) if x[0] in (mod_o, name_o) else x for x in o])
    src_o = {o[0]: o for o in menus(d)[0][CM.CAMP][1]}
    check(all(jumps(src_o[o][3])[-1:] == [cidx] for o in (mod_o, name_o)), '만든 입력에 행동 메뉴로 돌아가는 연산이 없다')
    CM.build(d, d + '_out'); dst = menus(d + '_out')[0]
    for oid, menu, idx, what in ((mod_o, CM.MODS_MENU, mi, '모드 쪽'), (name_o, CM.NAMES_MENU, ni, '이름 쪽')):
        a, b = src_o[oid][3], {o[0]: o for o in dst[menu][1]}[oid][3]
        check(jumps(b)[-1:] == [idx] and jumps(b[-1:]) == [idx] and [list(x) for x in b[:-1]] == [list(x) for x in a[:-1]],
              f'돌아가는 곳 바꾸기 {what}({oid}): 마지막 이동 {jumps(b)[-1:]}(기대 {idx}) 또는 나머지 연산이 다름')
finally:
    shutil.rmtree(tmp, ignore_errors=True)

print('결과:', '통과' if not fails else f'실패 {len(fails)}건')
sys.exit(1 if fails else 0)
