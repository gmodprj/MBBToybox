"""기존 공방 148에서 선택한 경유지와 목록 위치를 보존한다."""
from pathlib import Path
import order_ux_pctf as M
from order_ux_pctf import C, L, Kit, tagged, header_like

VIA = M.BACK + 1
HOLD_GROUP, HOLD_PATH, CHANGED = range(M.UP+1, M.UP+4)
# 같은 시간에 동작하지 않는 트리 복제의 임시 대응표다. 복제도 진입 때 비운다.
# 병종마다 직전 목록 쪽 × 512 + 경유할 직전 병종. 0이면 기본 최단 경로.
MEM = C.CLONE_MAP - 1
WORDS = dict(path="시작부터 선택 경로", hint="이름은 이동 · 번호는 목표를 유지하고 경유지 변경",
             via="{reg2} 경유", active="{reg2} 선택",
             tree="트리 {reg1}  {s2}...   /   선택 {reg2}  {s3}   /   레벨 {reg3}",
             unit="트리 {reg1}  {s2}   /   선택 {reg2}  {s3}...   /   레벨 {reg3}",
             both="트리 {reg1}  {s2}...   /   선택 {reg2}  {s3}...   /   레벨 {reg3}")


def patch(c, k, q, a, b):
    o, d = k.op, c["data"]
    k.L = L(59)
    get = lambda x, slot: o("troop_get_slot", x, d, slot)
    put = lambda slot, x: o("troop_set_slot", d, slot, x)
    begin, alt, end = o("try_begin"), o("else_try"), o("try_end")
    pick, root, i, cur, depth, pos, page = map(L, (0, 2, 4, 5, 8, 9, 10))
    idx, parent, count, steps, first, x = map(L, range(30, 36))
    # 원본 전체 대조 외에 아래 삽입 위치가 가리키는 연산도 확인한다.
    for number, anchor in [(1, o("try_for_range", i, 0, VIA)), (220, o("create_text_overlay", k.L, c["q"]["head"], 16)),
                           (360, o("val_div", depth, 512)), (372, get(page, M.PATH)),
                           (442, o("store_add", L(57), M.META-1, cur)), (515, o("str_store_troop_name", 1, L(53))),
                           (680, o("gt", L(12), 1)), (691, get(L(20), M.FIRST))]:
        if a[number] != anchor:
            raise ValueError(f"148 load anchor {number}")
    if b[2] != a[1] or b[69] != o("eq", i, M.RESET) or b[75] != put(M.PICK, L(1)):
        raise ValueError("148 click anchor")
    scan = o("try_for_range", i, 0, VIA+3)
    # 네 진입점은 OPEN에 항상 유효한 버튼 번호를 쓴다. 자체 갱신과 구별한다.
    init = [begin, get(idx, M.OPEN), o("ge", idx, 0), put(M.OPEN, -1),
            put(HOLD_GROUP, 0), put(HOLD_PATH, 0), put(CHANGED, 0),
            o("try_for_range", idx, MEM+1, MEM+1+C.POOL), put(idx, 0), end, end]
    # 가운데 경로만 사용자 지정 경유지를 따른다. 왼쪽 순서와 단계는 최단 기준이다.
    # 왼쪽을 그린 뒤 비는 QUEUE에 역순으로 수집한다. 합류가 여러 번이어도 유지한다.
    chain = [o("assign", count, 0), o("assign", cur, pick), o("assign", first, 0),
             begin, o("gt", depth, 0), o("try_for_range", i, 0, C.POOL),
             o("store_add", idx, M.QUEUE, i), put(idx, cur),
             begin, o("eq", cur, root), o("store_add", count, i, 1), o("break_loop"), end,
             o("store_add", idx, MEM, cur), get(parent, idx), o("val_mod", parent, 512),
             begin, o("eq", parent, 0), o("store_add", idx, M.META-1, cur),
             get(parent, idx), o("val_mod", parent, 512), end,
             begin, o("eq", parent, 0), o("break_loop"), end,
             o("assign", cur, parent), end, end,
             begin, o("gt", count, 0), o("assign", depth, count),
             begin, o("gt", count, 1), get(first, M.QUEUE+1), end, end]
    # 0이거나 최초에 닿지 못한 순환은 원래 역추적을 쓴다.
    following = [begin, o("eq", count, 0), *a[442:445], alt, o("store_add", idx, i, 1),
                 o("gt", count, idx), o("val_add", idx, M.QUEUE), get(cur, idx), end]
    clamp = [o("store_sub", steps, depth, 1), o("val_div", steps, 8),
             begin, o("gt", page, steps), o("assign", page, steps), put(M.PATH, page), end]
    # 직전 병종 이름은 원래 폭을 보존한다. 현재 세 행의 번호를 하단에 재사용한다.
    via = [begin, o("gt", depth, 0), o("try_for_range", pos, 0, 3),
           o("store_add", idx, M.OV+16, pos), get(parent, idx), o("ge", parent, 0),
           o("store_add", idx, M.VAL+16, pos), get(cur, idx),
           o("store_add", idx, M.META-1, cur), get(parent, idx), o("gt", parent, 0),
           o("assign", M.R(2), cur), o("store_mul", x, pos, 103), o("val_add", x, 714),
           begin, o("eq", first, cur), o("create_game_button_overlay", k.L, q["active"]), *k.color(M.RED),
           alt, o("create_game_button_overlay", k.L, q["via"]), end,
           o("store_add", idx, M.OV+VIA, pos), put(idx, k.L),
           *k.size(96, 36), *k.place(k.L, x, 144), end, end]
    # 원래 이름과 조회용 s2/s3은 건드리지 않는다. 잘린 쪽에만 점을 붙인다.
    def title(key):
        return o("create_text_overlay", k.L, q[key], 16)
    head = [o("assign", idx, 0), *a[199:205], o("val_add", idx, 1), *a[205:214],
            o("val_add", idx, 2), *a[214:220], begin, o("eq", idx, 1), title("tree"),
            alt, o("eq", idx, 2), title("unit"), alt, o("eq", idx, 3), title("both"),
            alt, a[220], end]
    load = [a[0], *init, scan, *a[2:199], *head, *a[221:361], *chain, *a[361:373], *clamp,
            *a[373:442], *following, *a[445:681], *via, *a[681:690],
            begin, get(idx, CHANGED), begin, *a[691:693], o("assign", idx, 1), end,
            o("eq", idx, 1), *a[693:]]
    replacements = {c["q"][name]:q[name] for name in ("hint", "path")}
    load = [tuple(replacements.get(n, n) for n in t) for t in load]
    fresh = b[79]
    # 선택한 경유지만 바꾼다. 직전의 페이지는 해당 병종으로 돌아왔을 때도 유지한다.
    def prefer(child, source):
        return [o("store_add", idx, MEM, child), get(parent, idx),
                o("val_div", parent, 512), o("val_mul", parent, 512),
                o("val_add", parent, source), put(idx, parent), put(CHANGED, 1)]

    event = [*b[:2], scan, *b[3:31]]
    for j in range(6):
        ix = 31 + j*6
        event += b[ix:ix+5]
        if j < 4:
            event += [put((HOLD_GROUP, HOLD_PATH)[j//2], 1), put(CHANGED, 1)]
        event += [fresh]
    old, new = L(2), L(1)
    event += [alt, o("eq", i, M.RESET), get(new, M.FIRST), put(M.OPEN, 0), *b[75:80],
              alt, o("ge", i, VIA), get(old, M.PICK),
              o("store_add", idx, M.VAL+16-VIA, i), get(new, idx), *prefer(old, new),
              begin, o("troop_slot_eq", d, HOLD_PATH, 0), put(M.PATH, -1), end, fresh,
              alt, *b[72:74], get(old, M.PICK), begin, (C.NEG | o("eq")[0], old, new),
              o("store_add", idx, MEM, old), get(parent, idx), o("val_mod", parent, 512),
              get(steps, M.UP), o("val_mul", steps, 512), o("val_add", steps, parent), put(idx, steps),
              begin, o("ge", i, 19), o("gt", 23, i), *prefer(new, old), end,
              o("store_add", idx, MEM, new), get(steps, idx), o("val_div", steps, 512),
              put(M.UP, steps), put(M.PICK, new),
              begin, o("troop_slot_eq", d, HOLD_GROUP, 0), put(M.GROUP, -1), end,
              begin, o("troop_slot_eq", d, HOLD_PATH, 0), put(M.PATH, -1), end,
              end, fresh, *b[80:]]
    return load, event


def apply(dst):
    dst = Path(dst).resolve()
    p, s = dst/"presentations.txt", dst/"quick_strings.txt"
    if "modules" in (a.lower() for a in dst.parts) or dst == Path(__file__).resolve().parents[2]/"build/campaign/base":
        raise ValueError("Use a staging copy")
    if any(f.is_symlink() or f.stat().st_nlink != 1 for f in (p, s)):
        raise ValueError("Linked output")
    C.check_slot_ranges()
    c = M.context(dst)
    lines, strings = C.read_lines(p), C.read_lines(s)
    if (c["p"][148] != M.ROUTES or int(lines[1]) != len(c["p"]) or lines[-1] or strings[-1]
            or int(strings[0]) != len(c["strings"]) or "qstr_pctf_routes_cam_via" in c["strings"]):
        raise ValueError("Already patched or mismatched table")
    c["routes"] = tagged("prsnt", 148)
    c["q"].update({key:tagged("qstr", c["strings"].index("qstr_pctf_routes_"+key)) for key in M.WORDS})
    q = {key:tagged("qstr", len(c["strings"])+j) for j,key in enumerate(WORDS)}
    k = Kit(C.load_opcodes(), c)
    i = next(i for i,line in enumerate(lines) if line.startswith(M.ROUTES+" "))
    orig = M.routes(k, c)
    if any(not line.startswith(f"{time}.") or M.decode(line) != ops for time,line,ops in
           zip((-60,-62,-61), lines[i+1:i+4], orig)):
        raise ValueError("Unexpected route presentation")
    for j, ops in enumerate(patch(c, k, q, *orig[:2]), 1):
        lines[i+j] = lines[i+j].split()[0]+"  "+C.block(ops)+" "
    strings[0] = header_like(strings[0], len(c["strings"])+len(WORDS))
    strings[-1:] = ["qstr_pctf_routes_cam_"+k+" "+C.txt("{!}"+v) for k,v in WORDS.items()]+[""]
    C.write_lines(p, lines)
    C.write_lines(s, strings)
