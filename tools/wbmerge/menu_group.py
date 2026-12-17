"""도시 메뉴와 야영 '모드 기능' 메뉴의 자체 줄 묶기(빌드 24단계). 23단계(중립 국가 모집) 뒤 모듈의 메뉴와 소지품 정렬 성공 문구만 고친다.

사용: py -I -X utf8 tools/wbmerge/menu_group.py <23단계까지 적용한 모듈> <출력 폴더>

자체 모드 줄 때문에 한 화면(9줄)을 넘던 두 메뉴를 하위 메뉴로 줄인다(2차 최종 검수 U17·U18, 사용자 결정).
- 도시(와 성 안) 메뉴 menu_town: 보석 꺼내기(15단계), 기부(20단계), 병영(23단계) → '떠난다' 바로 앞의 한 줄 → 새 메뉴 menu_town_mods
- 야영 모드 기능 메뉴 menu_camp_mods: 소지품 정렬, 세력 관계 보기, 부대 정렬, 보석 꺼내기(2026-12-14, 부대 편성 줄이 늘어 9줄을 지키려고) → 첫 줄이 있던 자리의 한 줄 → 새 메뉴 menu_camp_view
묶음 줄은 옮긴 줄 가운데 하나라도 조건이 맞을 때만 보인다. 조건은 여기에 적지 않고 입력 모듈의 그 줄에서 읽어 이어 붙인다(앞 단계가 조건을 바꾸면 저절로 따라간다).
옮긴 줄의 조건과 글을 보존한다. 복귀지는 하위 메뉴로 바꾸고 정렬 결과는 그 메뉴의 본문에 표시한다. 하위 메뉴에서 연 화면을 닫으면 하위 메뉴로 돌아온다.
묶을 줄이 하나 이하면 원래 메뉴를 그대로 둔다. 그때도 새 메뉴 둘은 돌아가기 한 줄짜리로 만든다(더하는 메뉴 수를 늘 둘로).
새 메뉴는 목록 맨 끝에만 더한다(메뉴 번호는 세이브에 남는다: nfr_data.BACK). 그래서 메뉴를 만드는 다른 단계(21·23단계) 뒤에 두었다.
앞으로 더하는 메뉴도 앞 단계가 아니라 이 두 메뉴 뒤에 둔다.
자기 소유 도시는 원본 줄이 9개라 묶어도 10줄이다(2026-12-12 사용자 결정 U21로 받아들임).
마을 메뉴와 성 밖 메뉴는 자체 줄이 하나씩이라 묶지 않는다. 야영 메뉴 menu_camp는 읽지도 쓰지도 않는다."""
import argparse
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from wbfmt import read_lines, write_lines, load_names, parse_block, block_tokens, TAG_SHIFT, IDX_MASK  # noqa: E402
from port_items import PortError, KINDS  # noqa: E402
from pf_settings import txt, font_ok  # noqa: E402
from pf_hooks import assemble, opname, is_open  # noqa: E402
from camp_menu import parse_opts, opt_line  # noqa: E402

TOWN, TOWN_MENU = 'menu_town', 'menu_town_mods'
TOWN_OPTS = ['mno_qgp_take_out_town', 'mno_dpl_donate_town', 'mno_nfr_town']
TOWN_ANCHOR = 'mno_town_leave'                     # 묶음 줄은 이 줄 바로 앞
TOWN_OPEN, TOWN_BACK = 'mno_town_mods_open', 'mno_town_mods_back'
CAMP_MODS, VIEW_MENU = 'menu_camp_mods', 'menu_camp_view'
VIEW_OPTS = ['mno_pf_sort_inventory', 'mno_pf_faction_relations', 'mno_pf_sort_party', 'mno_qgp_take_out']
VIEW_ANCHOR = 'mno_camp_mods_back'                 # 맨 아래에 남는 돌아가기
VIEW_OPEN, VIEW_BACK = 'mno_camp_view_open', 'mno_camp_view_back'
TEXTS = dict(
    town_open='모드 기능을 연다.',                     # 성 메뉴도 이 문구를 쓴다(성에 없는 기능 이름을 적지 않는다)
    town_title='모드 기능을 고르십시오.',
    town_back='돌아간다.',                         # 성 안 메뉴도 menu_town이라 '도시'를 넣지 않는다
    view_open='정렬과 보기 기능을 연다. (소지품, 부대, 세력 관계, 보석)',
    view_title='정렬과 보기 기능을 고르십시오.',
    view_back='모드 기능으로 돌아간다.',
)
LOCAL_TAG = 17
SORT_STATUS = 94  # 보기 메뉴에 들어갈 때 비우고 소지품 정렬이 끝나면 한 줄만 갱신한다.


def sort_status(src, names, asm):
    # 성공 알림을 보내는 연산 한 곳만 옮긴다. 다른 메시지나 정렬 호출은 건드리지 않는다.
    lines = read_lines(os.path.join(src, 'scripts.txt'))
    key = 'pf_sort_troop_inventory_by_item_type'
    hits = [i + 1 for i, line in enumerate(lines) if line.split()[:1] == [key]]
    if len(hits) != 1 or 'qstr_sort_inventory' not in names['qstr']:
        raise PortError('소지품 정렬 스크립트와 완료 문구를 확인할 수 없다')
    i = hits[0]
    fields = lines[i].split()
    ops, end = parse_block(fields, 0)
    q = (22 << TAG_SHIFT) | names['qstr'].index('qstr_sort_inventory')
    log = [j for j, (op, args) in enumerate(ops) if op == 1105 and args and args[0] == q]
    if len(log) != 1 or end != len(fields):
        raise PortError('소지품 정렬 성공 알림이 한 곳이어야 한다')
    ops[log[0]] = asm([f'str_store_string {SORT_STATUS} qstr_sort_inventory'], key)[0]
    lines[i] = ' ' + ' '.join(block_tokens(ops)) + ' '
    return lines


def any_of(conds, asm, where):
    """조건 블록들 가운데 하나라도 맞으면 통과하는 조건. 블록은 그대로 이어 붙이고 결과는 쓰지 않는 지역 변수에 둔다."""
    for oid, ops in conds:
        if sum(is_open(o[0]) for o in ops) != sum(opname(o[0]) == 'end_try' for o in ops):
            raise PortError(f'{where}: {oid} 조건의 try와 end_try 수가 다르다(이어 붙일 수 없다)')
    used = [a & IDX_MASK for _, ops in conds for _, args in ops for a in args if a > 0 and a >> TAG_SHIFT == LOCAL_TAG]
    f = f':l{max(used) + 1 if used else 0}'
    out = asm([f'assign {f} 0', 'try_begin'], where)
    for k, (_, ops) in enumerate(conds):
        out += (asm(['else_try_begin'], where) if k else []) + ops + asm([f'assign {f} 1'], where)
    return out + asm(['end_try', f'eq {f} 1'], where)


def build(src, out):
    so, oo = os.path.normcase(os.path.abspath(src)), os.path.normcase(os.path.abspath(out))
    if oo == so or oo.startswith(so + os.sep) or os.sep + 'modules' + os.sep in oo + os.sep:
        raise PortError(f'출력 폴더가 입력 안이거나 게임 Modules 아래다: {out}')
    N = load_names(src)
    if TOWN_MENU in N['menu'] or VIEW_MENU in N['menu']:
        raise PortError('이미 메뉴 묶기가 적용된 입력이다')
    bad = [t for t in TEXTS.values() if not font_ok(t)]
    if bad:
        raise PortError(f'글꼴에 없는 문자: {bad}')
    amod = type('M', (), {})()
    amod.kinds = dict(KINDS)
    amod.N = {k: list(v) for k, v in N.items()}
    amod.N['menu'] += [TOWN_MENU, VIEW_MENU]
    asm = lambda lines, w: assemble(lines, amod, w)  # noqa: E731

    L = read_lines(os.path.join(src, 'menus.txt'))
    if int(L[1]) != len(N['menu']):
        raise PortError('menus.txt 개수')

    def group(menu, names, anchor, at_anchor, sub, open_id, open_text, back_id):
        """menu의 names 줄을 빼고 묶음 줄 하나를 넣는다. (머리 토큰, 머리 연산의 끝 자리, 하위 메뉴로 옮길 줄)을 돌려준다."""
        hit = [k for k, x in enumerate(L) if x.split()[:1] == [menu]]
        if len(hit) != 1:
            raise PortError(f'{menu} {len(hit)}개')
        i = hit[0]; head = L[i].split(); _, he = parse_block(head, 4)
        opts = parse_opts(L[i + 1]); ids = [o[0] for o in opts]
        if head[he:] != [str(len(opts))]:
            raise PortError(f'{menu} 머리 줄 구조가 예상과 다르다')
        if ids.count(anchor) != 1:
            raise PortError(f'{menu}에 {anchor}가 {ids.count(anchor)}개')
        twice = [oid for oid in names if ids.count(oid) > 1]
        if twice:
            raise PortError(f'{menu}에 묶을 선택지가 둘 이상 있다: {twice}')
        if open_id in ids or back_id in ids:
            raise PortError(f'{menu}에 새 선택지 이름이 이미 있다')
        here = [o for o in opts if o[0] in names]
        if len(here) < 2:
            return head, he, []
        stay, go = (asm([f'jump_to_menu {m}'], menu)[0] for m in (menu, sub))
        reset = asm([f'str_clear {SORT_STATUS}'], menu) if any(o[0] == VIEW_OPTS[0] for o in here) else []
        entry = (open_id, any_of([(o[0], o[1]) for o in here], asm, menu), txt(TEXTS[open_text]), [*reset, go], '.')
        first = anchor if at_anchor else here[0][0]
        keep = []
        for o in opts:
            if o[0] == first:
                keep.append(entry)
            if o not in here:
                keep.append(o)
        L[i] = ' '.join(head[:he] + [str(len(keep))])
        L[i + 1] = ' ' + ' '.join(opt_line(o) for o in keep) + ' '
        return head, he, [(o[0], o[1], o[2], [go if op == stay else op for op in o[3]], o[4]) for o in here]

    _, _, town = group(TOWN, TOWN_OPTS, TOWN_ANCHOR, True, TOWN_MENU, TOWN_OPEN, 'town_open', TOWN_BACK)
    chead, che, view = group(CAMP_MODS, VIEW_OPTS, VIEW_ANCHOR, False, VIEW_MENU, VIEW_OPEN, 'view_open', VIEW_BACK)
    # 머리 연산: 도시 쪽은 주머니 수 맞추기(보석을 꺼내고 돌아왔을 때)와 도시 배경, 야영 쪽은 모드 기능 메뉴의 것 그대로
    sync = ['call_script qgp_sync'] if 'qgp_sync' in N['script'] else []
    town_head = ['4096', txt(TEXTS['town_title']), 'none', *block_tokens(asm(sync + ['call_script set_town_picture'], TOWN_MENU))]
    title = TEXTS['view_title']
    scripts = None
    if any(o[0] == VIEW_OPTS[0] for o in view):
        scripts = sort_status(src, N, asm)
        title += f'^{{s{SORT_STATUS}}}'
        refresh = asm([f'jump_to_menu {VIEW_MENU}'], VIEW_MENU)
        view = [(*o[:3], [*o[3], *refresh], o[4]) if o[0] == VIEW_OPTS[0] else o for o in view]
    view_head = [chead[1], txt(title), *chead[3:che]]
    body, tail = [], 0
    while L and not L[-1].strip():
        L.pop(); tail += 1
    for sub, head, lst, back_id, back_text, parent in ((TOWN_MENU, town_head, town, TOWN_BACK, 'town_back', TOWN), (VIEW_MENU, view_head, view, VIEW_BACK, 'view_back', CAMP_MODS)):
        lst = lst + [(back_id, [], txt(TEXTS[back_text]), asm([f'jump_to_menu {parent}'], sub), '.')]
        body += [' '.join([sub, *head, str(len(lst))]), ' ' + ' '.join(opt_line(o) for o in lst) + ' ']
    L[1] = L[1].replace(L[1].strip(), str(len(N['menu']) + 2))
    os.makedirs(out, exist_ok=True)
    write_lines(os.path.join(out, 'menus.txt'), L + body + [''] * max(tail, 1))
    if scripts is not None:
        write_lines(os.path.join(out, 'scripts.txt'), scripts)
    return dict(town=[o[0] for o in town], view=[o[0] for o in view])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('src')
    ap.add_argument('out')
    a = ap.parse_args()
    try:
        log = build(a.src, a.out)
    except PortError as e:
        raise SystemExit(f'메뉴 묶기 실패: {e}')
    print(f'  도시 메뉴에서 묶은 줄 {len(log["town"])}개, 야영 모드 기능에서 묶은 줄 {len(log["view"])}개')


if __name__ == '__main__':
    main()
