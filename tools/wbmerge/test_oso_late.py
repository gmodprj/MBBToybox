"""16단계(기사단 요새) 계약을 끝 모듈에서 본다: 뒤 단계가 16단계가 정한 것을 어긋나게 하지 않았는지(2차 최종 검수 OSO2-X01·X02).

사용: py -I -X utf8 tools/wbmerge/test_oso_late.py <체인 출력의 module 폴더>

1. 상점 순회 끝: 장비 개선 상점(prepare_dummy_and_wardrobe_for_upgrade)의 아이템 순회 끝 = 끝 모듈의 아이템 수.
   16단계가 그때의 아이템 수로 굳히므로 뒤 단계가 아이템을 더하면 그 아이템은 상점에 나오지 않는다.
2. 야영 메뉴(menu_camp) 머리의 OSO 복귀 훅: 여섯 연산이 이어서 있고, 그 앞에 화면을 바꾸는 연산이 없다."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, '..', 'pctf'))
import oso_ckstat as C  # noqa: E402
import oso_orders as OD  # noqa: E402
import oso_patch as O  # noqa: E402
from pf_hooks import sym  # noqa: E402
from port_items import KINDS  # noqa: E402
from wbfmt import load_names, parse_block, read_lines  # noqa: E402

fails = []


def check(ok, msg):
    if not ok:
        fails.append(msg); print('  실패:', msg)


def shop_end_ok(ops, n_items):
    """상점 스크립트의 아이템 순회(try_for_range :l9 0 <끝>)가 하나이고 끝이 아이템 수와 같은가."""
    ends = [int(x.split()[3]) for x in ops if x.startswith('try_for_range :l9 0 ')]
    return ends == [n_items]


def main():
    if len(sys.argv) < 2:
        raise SystemExit('사용: py -I -X utf8 tools/wbmerge/test_oso_late.py <체인 출력의 module 폴더>')
    d = os.path.abspath(sys.argv[1]); N = load_names(d); k2 = dict(KINDS); k2[20] = 'mesh'

    def decode(ops):
        return [sym(o, N, k2) for o in ops]
    print('[1] 상점 순회 끝')
    L = read_lines(os.path.join(d, 'scripts.txt')); i = [k for k, x in enumerate(L) if x.split()[:1] == [OD.WARDROBE]]
    check(len(i) == 1, f'{OD.WARDROBE} 위치 {len(i)}개')
    s = decode(parse_block(L[i[0] + 1].split(), 0)[0]); n = len(OD.shop_items(d))
    check(n == len(N['itm']) and shop_end_ok(s, n), f'상점 순회 끝 = 끝 모듈의 아이템 수 {n}: {[x for x in s if x.startswith("try_for_range :l9 ")]}')
    check(not shop_end_ok(s, n + 1), '아이템이 하나 늘면 걸린다(검사가 실제로 가르는지)')
    print('[2] 야영 메뉴 머리의 OSO 복귀 훅')
    t = [x for x in read_lines(os.path.join(d, 'menus.txt')) if x.split()[:1] == [C.CAMP_MENU]]
    check(len(t) == 1, f'{C.CAMP_MENU} {len(t)}개')
    raw = parse_block(t[0].split(), 4)[0]; m = decode(raw)
    hook = [f'troop_get_slot :l8 {O.STORE} {O.RET_SLOT}', 'try_begin', f'eq :l8 {C.RET_CKSTAT_CAMP}', f'troop_set_slot {O.STORE} {O.RET_SLOT} 0', f'start_presentation {C.PRSNT}', 'end_try']
    at = [k for k in range(len(m)) if m[k:k + len(hook)] == hook]
    check(len(at) == 1, f'복귀 훅 여섯 연산이 한 번 이어서 있음 {at}: {m}')
    check(bool(at) and not O.screen_ops(raw[:at[0]]), f'복귀 훅 앞에 화면을 바꾸는 연산이 없음 {m[:at[0]] if at else m}')
    check(O.screen_ops(raw), '화면을 바꾸는 연산을 알아본다(훅의 start_presentation)')
    print('결과:', '통과' if not fails else f'실패 {len(fails)}건')
    sys.exit(1 if fails else 0)


if __name__ == '__main__':
    main()
