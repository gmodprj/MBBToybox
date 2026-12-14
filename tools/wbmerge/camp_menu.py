"""야영 '행동을 취하기' 메뉴 정리(빌드 21단계). 20단계(외교) 뒤 모듈의 menus.txt만 고친다.

사용: py -I -X utf8 camp_menu.py <입력 모듈> <출력 폴더>

자체 모드가 선택지를 더하면서 menu_camp_action이 20개가 되어 메뉴가 잘렸다(2026-12-07 사용자 보고).
사용자 결정 '둘 다': 선택지를 하위 메뉴 둘로 옮긴다.
- '이름, 깃발, 복장'(menu_camp_names): 민간 복장, 부대·왕국 이름, 봉신 칭호, 기사단 이름, 폐허 캠프 이름, 깃발
- '모드 기능'(menu_camp_mods): 병종 공방, 전체 아이템 상점, 외교, 중립 세력 국가화, 기사단 군사 지휘, 부대 편성(전장 지휘), 소지품 정렬, 세력 관계 보기, 부대 정렬, 보석 꺼내기
옮긴 선택지는 조건·결과를 그대로 두고, 결과의 'jump_to_menu menu_camp_action'만 옮긴 하위 메뉴로 바꾼다(끝나면 그 하위 메뉴로 돌아옴).
옮긴 선택지가 여는 메뉴(FOLLOW: 민간 복장 안내, 봉신 칭호, 병종 공방)의 복귀도 같은 하위 메뉴로 바꾼다(2차 최종 검수 V057).
그 메뉴가 입력에 없으면 건너뛰고, 있는데 바꿀 이동이 없으면 멈춘다.
새 메뉴 2개는 목록 끝에만 더한다(메뉴 번호가 바뀌지 않음). 원래 메뉴에는 하위 메뉴로 가는 선택지 둘을 앞에 둔다.
하위 메뉴의 머리 연산(보석 주머니 수 맞추기, 배경)은 원래 메뉴의 것을 그대로 쓴다.
이름·깃발 쪽(원본·PoP 선택지)이 하나라도 없거나 둘 이상이면 멈춘다(앞 단계가 바뀐 것을 알아채게).
모드 기능 쪽은 빌드 스위치로 뺀 모드가 있을 수 있어 있는 것만 옮긴다(둘 이상이면 멈춘다).
하나도 없으면 여는 줄(mno_camp_mods_open)을 넣지 않는다. 그때도 menu_camp_mods는 돌아가기 한 줄짜리로 만든다(더하는 메뉴 수를 늘 둘로)."""
import argparse
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from wbfmt import read_lines, write_lines, load_names, parse_block, block_tokens  # noqa: E402
from port_items import PortError, KINDS  # noqa: E402
from pf_settings import txt, font_ok  # noqa: E402
from pf_hooks import assemble  # noqa: E402

CAMP = 'menu_camp_action'
NAMES_MENU, MODS_MENU = 'menu_camp_names', 'menu_camp_mods'
NAMES_OPTS = ['mno_camp_civilian_outfit', 'mno_action_rename_party', 'mno_action_rename_kingdom', 'mno_action_change_vassal_title',
              'mno_action_rename_order', 'mno_action_rename_old_ruins', 'mno_action_modify_banner']
MODS_OPTS = ['mno_action_pctf', 'mno_action_uis', 'mno_dpl_camp', 'mno_dfes_camp', 'mno_omcs_camp', 'mno_rtc_camp',
             'mno_pf_sort_inventory', 'mno_pf_faction_relations', 'mno_pf_sort_party', 'mno_qgp_take_out']
# 옮긴 선택지가 여는 메뉴 가운데 행동 메뉴로 돌아가던 것: 하위 메뉴 -> 메뉴들. 다른 데서는 들어오지 않는다
FOLLOW = {NAMES_MENU: ['menu_civilian_info', 'menu_lord_new_title_module'], MODS_MENU: ['menu_pctf_main']}
FIRST_KEEP = 'mno_camp_recruit_prisoners'          # 하위 메뉴로 가는 선택지는 남는 선택지 가운데 이것 앞에(맨 앞)
TEXTS = dict(
    names_title='이름, 깃발, 복장을 바꿉니다.',
    mods_title='모드 기능을 고르십시오.',
    names_open='이름, 깃발, 복장을 바꾼다.',
    mods_open='모드 기능을 연다. (병종 공방, 상점, 외교 등)',
    back='행동 메뉴로 돌아간다.',
)
NEW_OPTS = [('mno_camp_names_open', 'names_open', NAMES_MENU), ('mno_camp_mods_open', 'mods_open', MODS_MENU)]


def parse_opts(line):
    """선택지 줄 -> [(id, 조건 ops, 글, 결과 ops, 문 글)]."""
    t, p, out = line.split(), 0, []
    while p < len(t):
        oid = t[p]
        cond, e = parse_block(t, p + 1)
        text = t[e]
        cons, e2 = parse_block(t, e + 1)
        out.append((oid, cond, text, cons, t[e2]))
        p = e2 + 1
    return out


def opt_line(o):
    oid, cond, text, cons, door = o
    return f'{oid} {" ".join(block_tokens(cond))} {text} {" ".join(block_tokens(cons))} {door}'


def build(src, out):
    so, oo = os.path.normcase(os.path.abspath(src)), os.path.normcase(os.path.abspath(out))
    if oo == so or oo.startswith(so + os.sep) or os.sep + 'modules' + os.sep in oo + os.sep:
        raise PortError(f'출력 폴더가 입력 안이거나 게임 Modules 아래다: {out}')
    N = load_names(src)
    if NAMES_MENU in N['menu'] or MODS_MENU in N['menu']:
        raise PortError('이미 메뉴 정리가 적용된 입력이다')
    bad = [t for t in TEXTS.values() if not font_ok(t)]
    if bad:
        raise PortError(f'글꼴에 없는 문자: {bad}')
    amod = type('M', (), {})()
    amod.kinds = dict(KINDS)
    amod.N = {k: list(v) for k, v in N.items()}
    amod.N['menu'] += [NAMES_MENU, MODS_MENU]
    asm = lambda lines, w: assemble(lines, amod, w)  # noqa: E731
    jump_camp = asm([f'jump_to_menu {CAMP}'], 'jump')[0]

    L = read_lines(os.path.join(src, 'menus.txt'))
    if int(L[1]) != len(N['menu']):
        raise PortError('menus.txt 개수')
    hit = [k for k, x in enumerate(L) if x.split()[:1] == [CAMP]]
    if len(hit) != 1:
        raise PortError(f'{CAMP} {len(hit)}개')
    i = hit[0]
    head = L[i].split()
    hops, he = parse_block(head, 4)
    if head[he:] != [head[-1]] or int(head[-1]) != len(parse_opts(L[i + 1])):
        raise PortError(f'{CAMP} 머리 줄 구조가 예상과 다르다')
    opts = parse_opts(L[i + 1])
    ids = [o[0] for o in opts]
    for oid in NAMES_OPTS + [FIRST_KEEP]:
        if ids.count(oid) != 1:
            raise PortError(f'{CAMP}에 {oid}가 {ids.count(oid)}개')
    if any(ids.count(oid) > 1 for oid in MODS_OPTS):
        raise PortError(f'{CAMP}에 모드 선택지가 둘 이상 있다')
    mods_here = [oid for oid in MODS_OPTS if oid in ids]
    if any(oid.startswith('mno_camp_names_') or oid.startswith('mno_camp_mods_') for oid in ids):
        raise PortError('새 선택지 이름이 이미 있다')
    by = {o[0]: o for o in opts}

    def moved(oid, to):
        o = by[oid]
        jt = asm([f'jump_to_menu {to}'], 'jump')[0]
        return (o[0], o[1], o[2], [jt if op == jump_camp else op for op in o[3]], o[4])
    names = [moved(oid, NAMES_MENU) for oid in NAMES_OPTS]
    mods = [moved(oid, MODS_MENU) for oid in mods_here]
    keep = [o for o in opts if o[0] not in NAMES_OPTS + mods_here]
    k0 = [o[0] for o in keep].index(FIRST_KEEP)
    entry = [(oid, [], txt(TEXTS[t]), asm([f'jump_to_menu {to}'], oid), '.') for oid, t, to in NEW_OPTS if to != MODS_MENU or mods_here]
    keep = keep[:k0] + entry + keep[k0:]
    back = lambda menu: (f'{menu.replace("menu_", "mno_")}_back', [], txt(TEXTS['back']), [jump_camp], '.')  # noqa: E731

    L[i] = ' '.join(head[:he] + [str(len(keep))])
    L[i + 1] = ' ' + ' '.join(opt_line(o) for o in keep) + ' '
    follow = []
    for sub, menus in FOLLOW.items():
        jt = asm([f'jump_to_menu {sub}'], 'jump')[0]
        for m in menus:
            if m not in N['menu']:
                continue
            k = next(k for k, x in enumerate(L) if x.split()[:1] == [m])
            lst = parse_opts(L[k + 1]); n = sum(op == jump_camp for o in lst for op in o[3])
            if not n:
                raise PortError(f'{m}에 {CAMP}로 가는 이동이 없다')
            L[k + 1] = ' ' + ' '.join(opt_line((*o[:3], [jt if op == jump_camp else op for op in o[3]], o[4])) for o in lst) + ' '
            follow.append((m, n))
    body, tail = [], 0
    while L and not L[-1].strip():
        L.pop(); tail += 1
    for menu, title, lst in ((NAMES_MENU, 'names_title', names), (MODS_MENU, 'mods_title', mods)):
        lst = lst + [back(menu)]
        body += [' '.join([menu, head[1], txt(TEXTS[title]), head[3], *block_tokens(hops), str(len(lst))]),
                 ' ' + ' '.join(opt_line(o) for o in lst) + ' ']
    L[1] = L[1].replace(L[1].strip(), str(len(N['menu']) + 2))
    os.makedirs(out, exist_ok=True)
    write_lines(os.path.join(out, 'menus.txt'), L + body + [''] * max(tail, 1))
    return dict(kept=[o[0] for o in keep], names=[o[0] for o in names], mods=[o[0] for o in mods], follow=follow)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('src')
    ap.add_argument('out')
    a = ap.parse_args()
    try:
        log = build(a.src, a.out)
    except PortError as e:
        raise SystemExit(f'메뉴 정리 실패: {e}')
    print(f'  행동 메뉴 {len(log["kept"])}개, 이름·깃발 {len(log["names"])}개, 모드 기능 {len(log["mods"])}개, 복귀를 바꾼 메뉴 {len(log["follow"])}개')


if __name__ == '__main__':
    main()
