"""camp_menu.py 시험(빌드 21단계, 2026-12-07).

1. 20단계 뒤 모듈에 돌리면 menu_camp_action에서 이름·깃발·복장 7개와 모드 선택지가 빠지고 하위 메뉴로 가는 선택지 둘이 생긴다.
   새 메뉴 2개는 목록 끝에 붙고 다른 메뉴 줄은 그대로다(메뉴 번호가 바뀌지 않음).
2. 옮긴 선택지는 조건·글이 그대로이고, 결과의 '행동 메뉴로 돌아가기'만 그 하위 메뉴로 바뀐다. 하위 메뉴마다 돌아가기 선택지가 있다.
3. 이미 적용된 입력, 이름·깃발 선택지가 빠진 입력은 멈춘다. 모드 선택지가 일부 빠진 입력(빌드 스위치)은 있는 것만 옮긴다.

실행: py -I -X utf8 tools/wbmerge/test_camp_menu.py [<20단계 뒤 모듈 폴더>] (기본 build/fin32/module)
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
SRC = ARGS[0] if ARGS else os.path.join(HERE, '..', '..', 'build', 'fin32', 'module')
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
    same = all(LA[k] == LB[k] for k in range(2, len(LB)) if k not in (ca, ca + 1) and LB[k].strip())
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
    # 화면을 닫으면 엔진이 띄운 메뉴(이제 하위 메뉴)로 돌아온다. 다른 메뉴(민간 복장·칭호·기사단 이름·병종 공방)의 '돌아가기'는 행동 메뉴로 간다.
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
    try:
        CM.build(SRC, SRC)
        check(False, '출력이 입력과 같아도 멈추지 않았다')
    except PortError:
        pass
finally:
    shutil.rmtree(tmp, ignore_errors=True)

print('결과:', '통과' if not fails else f'실패 {len(fails)}건')
sys.exit(1 if fails else 0)
