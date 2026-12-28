"""PCTF 승급 경로. 조립한 작업 사본의 화면과 문구만 확장한다."""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "pctf"))
import pctf_const as C
from pctf_const import local as L, reg as R, tagged
from pctf_ui import Kit, INK, RED, MUTED
from wbfmt import parse_block, header_like

ROUTES = "prsnt_pctf_routes"
SOURCE = ("editor", "workshop", "preview", "upgrade")
# 조회 화면은 S01/S10, S11과 동시에 열리지 않는다. 원래 화면은 돌아갈 때
# 겹침 표를 다시 만든다. G_WORK는 검증/연결 때마다 초기화하는 탐색 전용 표다.
OPEN, FROM, FIRST, PICK, GROUP, PATH, UP = range(C.UI_SCREEN_OV, C.UI_SCREEN_OV+7)
OV, VAL, META, QUEUE = C.E_OV, C.E_VAL, C.G_WORK, C.G_WORK+C.POOL
RESET, SELECT, BACK = 29, 30, 31
WORDS = dict(
    title="승급 경로", group="같은 트리 {reg1}종 / 단계순", path="시작부터 최단 경로",
    up="승급 전 {reg1}종", down="승급 후 {reg1}종", stage="{reg1}", loose="-",
    unit="{reg2}  {s1}", on="> {reg2}  {s1}", page="{reg1} / {reg2}",
    head="트리 {reg1}  {s2}    /    선택 {reg2}  {s3}    /    레벨 {reg3}",
    lost="시작 병종과 연결되지 않았습니다.", root="시작 병종", terminal="마지막 병종",
    no_up="승급 전 병종 없음", hint="다른 경로는 승급 전 병종을 눌러 보십시오.",
    reset="처음 선택", choose="여기서 편집", info="승급 전 {reg1}종 / 후 {reg2}종",
    empty="트리에 속하지 않은 병종입니다.",
    none="이 트리에는 병종이 없습니다.")


def decode(line):
    tok = line.split()
    data, end = parse_block(tok, 1)
    if end != len(tok):
        raise ValueError("unexpected trigger suffix")
    return [(op, *args) for op, args in data]


def entry(k, c, name, load, event):
    """기존 명령 본문을 변경하지 않고 새 버튼 이벤트만 분기한다."""
    o, q, d = k.op, c["q"], c["data"]
    get = lambda x, slot: o("troop_get_slot", x, d, slot)
    put = lambda slot, x: o("troop_set_slot", d, slot, x)
    start, end = o("try_begin"), o("try_end")
    x, y = {"editor": (898, 630), "workshop": (876, 688),
            "preview": (665, 24), "upgrade": (665, 24)}[name]
    cond, resolve = [], []
    if name == "editor":
        cond = [o("troop_slot_eq", d, C.UI_E_MODE, C.E_NORMAL)]
        # 빈 선택이면 시작 병종, 없으면 소속 첫 병종. 빈 트리는 안내한다.
        resolve = [get(L(51), C.UI_E_NODE), start, o("eq", L(51), 0),
                   get(L(52), C.UI_S10_TREE), o("store_add", L(53), C.G_TREE_BASE, L(52)),
                   get(L(54), L(53)), o("val_add", L(52), 1),
                   o("try_for_range", L(53), 0, C.POOL),
                   o("store_mul", L(55), L(53), C.G_NODE_STRIDE),
                   o("val_add", L(55), C.G_NODE_BASE), o("troop_slot_eq", d, L(55), L(52)),
                   o("store_add", L(56), L(53), 1),
                   start, o("eq", L(51), 0), o("assign", L(51), L(56)),
                   o("else_try"), o("eq", L(54), L(56)), o("assign", L(51), L(56)), end,
                   end, end]
    elif name == "upgrade":
        resolve = [get(L(51), C.UI_U_TROOP)]
        cond = [*resolve, o("gt", L(51), 0)]
    else:
        if name == "workshop":
            cond = [get(L(52), C.UI_WS_PREVIEW_OV), o("ge", L(52), 0)]
        resolve = [o("call_script", c["selected"]), o("store_add", L(51), R(0), 1)]
    k.L = L(59)
    # S20/S25/S33은 조회 전부터 승급 전후 수를 알 수 있게 한다.
    hint = []
    if name != "editor":
        hint = [*resolve, o("store_sub", L(52), L(51), 1),
                o("val_mul", L(52), C.G_NODE_STRIDE), o("val_add", L(52), C.G_NODE_BASE),
                o("store_add", L(53), L(52), C.N_PARENTS), get(R(1), L(53)),
                o("assign", R(2), 0), o("try_for_range", L(54), 0, 4),
                o("store_add", L(53), L(52), C.N_CHILD), o("val_add", L(53), L(54)),
                get(L(55), L(53)), o("gt", L(55), 0), o("val_add", R(2), 1), end,
                o("create_text_overlay", k.L, q["info"], 16), *k.place(k.L, x-201, y+6),
                *k.size(800), *k.color(INK)]
    visible = [put(OPEN, -1), start, *cond, *hint, *k.icon("link", x-93, y+3, 30),
               o("create_game_button_overlay", k.L, q["title"]), put(OPEN, k.L),
               *k.size(132, 36), *k.place(k.L, x, y), end]
    click = [o("store_trigger_param_1", L(50)), start, o("ge", L(50), 0),
             o("troop_slot_eq", d, OPEN, L(50)), *resolve,
             start, o("gt", L(51), 0), o("ge", C.POOL, L(51)),
             put(FROM, SOURCE.index(name)), put(FIRST, L(51)), put(PICK, L(51)),
             put(GROUP, -1), put(PATH, -1), put(UP, 0), o("start_presentation", c["routes"]),
             o("else_try"), o("display_message", q["none"], C.NOTE_NEWS), end,
             o("else_try"), *event, end]
    return load + visible, click


def routes(k, c):
    o, d, q = k.op, c["data"], c["q"]
    k.L = L(59)
    get = lambda x, slot: o("troop_get_slot", x, d, slot)
    put = lambda slot, x: o("troop_set_slot", d, slot, x)
    start, alt, end = o("try_begin"), o("else_try"), o("try_end")
    loop = lambda i, n: o("try_for_range", i, 0, n)

    def text(key, x, y, size=940, color=INK):
        return [o("create_text_overlay", k.L, q[key], 16), *k.place(k.L, x, y),
                *k.size(size), *k.color(color)]

    def button(key, slot, x, y, w):
        return [o("create_game_button_overlay", k.L, q[key]),
                o("store_add", L(58), OV, slot), put(L(58), k.L),
                *k.size(w, 36), *k.place(k.L, x, y)]

    def node(dest, one):
        return [o("store_mul", dest, one, C.G_NODE_STRIDE),
                o("val_add", dest, C.G_NODE_BASE-C.G_NODE_STRIDE)]

    def heading_name(base, one, dest, limit):
        # WSE2 rejects a fixed end beyond the source, even for a short Korean name.
        return [o("store_add", L(20), base-1, one), o("str_store_troop_name", 4, L(20)),
                o("str_length", R(4), 4), start, o("gt", R(4), limit),
                o("str_store_substring", dest, 4, 0, limit), alt,
                o("str_store_troop_name", dest, L(20)), end]

    def read(dest, base, i):
        return [o("store_add", L(57), base, i), get(dest, L(57))]

    def metadata(dest, one):
        return read(dest, META-1, one)

    def valid(one):
        return [o("gt", one, 0), o("ge", C.POOL, one), *node(L(55), one),
                o("troop_slot_eq", d, L(55), tree)]

    def pages(count, n, slot, key, x, y):
        return [get(L(48), slot), o("store_add", R(1), L(48), 1),
                o("store_add", R(2), count, n-1), o("val_div", R(2), n),
                start, o("gt", R(2), 1), *text("page", x, y+6, 820),
                start, o("gt", L(48), 0), *button("prev", key, x-101, y, 84), end,
                start, o("gt", R(2), R(1)), *button("next", key+1, x+101, y, 84), end, end]

    def row(one, ix, base, x, top, step=43, depth=None):
        # 번호와 함께 표시해 같은 이름의 병종도 따로 선택할 수 있다.
        return [o("store_mul", L(51), ix, step), o("store_sub", L(51), top, L(51)),
                o("store_add", L(52), base, ix), o("store_add", L(53), VAL, L(52)),
                put(L(53), one), o("assign", R(2), one),
                o("store_add", L(53), c["pool"]-1, one), o("str_store_troop_name", 1, L(53)),
                start, o("eq", one, pick), *button("on", L(52), x, L(51), 250), *k.color(RED),
                alt, *button("unit", L(52), x, L(51), 250), end,
                *([] if depth is None else [
                    o("val_add", L(51), 6), o("assign", R(1), depth),
                    start, o("gt", depth, 0), *text("stage", x-147, L(51), 800, MUTED),
                    alt, *text("loose", x-147, L(51), 800, RED), end])]

    pick, tree, root, total, i, cur, child, j, depth, pos, page, rank, nup, ndown = map(L, range(14))
    # META[병종] = 단계 * 512 + 최단 경로에서 직전 자리(1~270). 미방문은 0.
    # QUEUE에는 같은 트리에서 시작부터 닿는 병종을 한 번씩 넣고 미연결을 뒤에 붙인다.
    load = [
        o("set_fixed_point_multiplier", 1000), loop(i, BACK+1),
        o("store_add", L(20), OV, i), put(L(20), -1), end,
        get(pick, PICK), *node(L(20), pick), get(tree, L(20)),
        *k.frame("link"), *text("title", 500, 692, 1200),
        start, o("gt", tree, 0), o("ge", C.MAX_TREES, tree), get(L(20), C.S_TREES),
        o("ge", L(20), tree),
        *k.card(30, 196, 306, 404), *k.card(347, 196, 306, 404), *k.card(664, 180, 306, 420),
        *k.rule(677, 390, 280),
        *read(root, C.G_TREE_BASE-1, tree),
        loop(i, C.POOL), o("store_add", L(20), META, i), put(L(20), 0), end,
        o("assign", total, 0), start, *valid(root),
        o("store_add", L(20), META-1, root), put(L(20), 512), put(QUEUE, root),
        o("assign", total, 1), end,
        loop(i, C.POOL), o("gt", total, i), *read(cur, QUEUE, i),
        *metadata(L(20), cur), o("val_div", L(20), 512), o("val_add", L(20), 1),
        o("val_mul", L(20), 512), o("val_add", L(20), cur),
        *node(L(21), cur), o("val_add", L(21), C.N_CHILD),
        loop(j, 4), *read(child, L(21), j), *valid(child),
        o("store_add", L(22), META-1, child), o("troop_slot_eq", d, L(22), 0),
        put(L(22), L(20)), o("store_add", L(22), QUEUE, total),
        put(L(22), child), o("val_add", total, 1), end, end,
        loop(i, C.POOL), o("store_add", cur, i, 1), *valid(cur), *metadata(L(20), cur),
        o("eq", L(20), 0), o("store_add", L(22), QUEUE, total), put(L(22), cur),
        o("val_add", total, 1), end,
        # 제목과 조회 기준. 한글 12자 이상 이름도 원래 저장값에는 손대지 않는다.
        *heading_name(c["tree_names"], tree, 2, 12),
        *heading_name(c["pool"], pick, 3, 20), o("store_character_level", R(3), L(20)),
        o("assign", R(1), tree), o("assign", R(2), pick), *text("head", 500, 628, 900),
        o("assign", R(1), total), *text("group", 183, 566), *text("path", 500, 566),
        get(page, GROUP), start, o("gt", 0, page), loop(i, total),
        *read(cur, QUEUE, i), o("eq", cur, pick), o("store_div", page, i, 8),
        put(GROUP, page), end, end,
        o("val_mul", page, 8), loop(i, 8), o("store_add", pos, page, i), o("gt", total, pos),
        *read(cur, QUEUE, pos), *metadata(rank, cur), o("val_div", rank, 512),
        *row(cur, i, 0, 202, 518, depth=rank), end,
        *pages(total, 8, GROUP, 23, 183, 26),
        # 경로는 선택부터 역추적하여 위에서 아래로 표시한다.
        *metadata(depth, pick), o("val_div", depth, 512),
        start, o("eq", depth, 0), *text("lost", 500, 491, 820, RED),
        alt, get(page, PATH), start, o("gt", 0, page),
        o("store_sub", page, depth, 1), o("val_div", page, 8), put(PATH, page), end,
        o("val_mul", page, 8), o("assign", cur, pick),
        loop(i, depth), o("store_sub", rank, depth, i), o("store_sub", pos, rank, 1),
        o("val_sub", pos, page), start, o("ge", pos, 0), o("gt", 8, pos),
        *row(cur, pos, 8, 519, 518, depth=rank), end,
        *metadata(cur, cur), o("val_mod", cur, 512), end,
        *pages(depth, 8, PATH, 25, 510, 144), end,
        # 직전은 합류 수 제한 없이 3줄씩 넘긴다. 다음은 원래 슬롯 순서다.
        o("assign", nup, 0), get(page, UP), o("val_mul", page, 3),
        loop(i, C.POOL), o("store_add", cur, i, 1), *valid(cur),
        *node(L(21), cur), o("val_add", L(21), C.N_CHILD),
        loop(j, 4), *read(child, L(21), j), o("eq", child, pick),
        o("store_sub", pos, nup, page), o("val_add", nup, 1),
        start, o("ge", pos, 0), o("gt", 3, pos), *row(cur, pos, 16, 817, 526, 42), end,
        o("break_loop"), end, end,
        o("assign", R(1), nup), *text("up", 817, 568),
        start, o("eq", nup, 0), start, o("eq", pick, root), *text("root", 817, 490, 900, MUTED),
        alt, *text("no_up", 817, 490, 900, MUTED), end, end,
        *pages(nup, 3, UP, 27, 817, 400),
        o("assign", ndown, 0), *node(L(21), pick), o("val_add", L(21), C.N_CHILD),
        loop(j, 4), *read(child, L(21), j), *valid(child),
        *row(child, ndown, 19, 817, 318, 42), o("val_add", ndown, 1), end,
        o("assign", R(1), ndown), *text("down", 817, 358),
        start, o("eq", ndown, 0), *text("terminal", 817, 274, 900, MUTED), end,
        start, o("gt", nup, 1), *text("hint", 618, 99, 880, MUTED), end,
        start, get(L(20), FIRST), (C.NEG | o("eq")[0], L(20), pick),
        *button("reset", RESET, 447, 26, 154), end,
        start, o("troop_slot_eq", d, FROM, 0),
        *k.icon("edit", 558, 28, 32), *button("choose", SELECT, 676, 26, 176), end,
        alt, *text("empty", 500, 414, 960, MUTED), end,
        *button("back", BACK, 878, 26, 145), o("presentation_set_duration", 999999)]
    # 뒤로와 Esc는 호출 화면의 선택·검색·편집을 그대로 유지한다.
    back = [start]
    for idx, origin in enumerate(SOURCE):
        if idx:
            back.append(alt)
        back += [o("troop_slot_eq", d, FROM, idx), o("start_presentation", c[origin])]
    back.append(end)
    refresh = o("start_presentation", c["routes"])
    event = [o("store_trigger_param_1", L(0)), o("ge", L(0), 0),
             loop(i, BACK+1), *read(cur, OV, i), o("eq", L(0), cur),
             start, o("eq", i, BACK), *back,
             alt, o("eq", i, SELECT), o("troop_slot_eq", d, FROM, 0),
             get(L(1), PICK), put(C.UI_E_NODE, L(1)), put(C.UI_E_FILTER, 0),
             o("str_store_string", 6, q["blank"]), o("troop_set_name", c["search"], 6),
             o("call_script", c["focus"]), o("start_presentation", c["editor"])]
    for jn, slot in enumerate((GROUP, PATH, UP)):
        for pn, delta in enumerate((-1, 1)):
            event += [alt, o("eq", i, 23+jn*2+pn), get(L(1), slot),
                      o("val_add", L(1), delta), put(slot, L(1)), refresh]
    event += [alt, start, o("eq", i, RESET), get(L(1), FIRST),
              alt, *read(L(1), VAL, i), end, put(PICK, L(1)), put(GROUP, -1),
              put(PATH, -1), put(UP, 0), refresh, end, o("break_loop"), end]
    return load, event, [o("key_clicked", 1), *back]

def context(dst):
    def ids(file, prefix):
        return [s.split()[0] for s in C.read_lines(dst/file) if s.startswith(prefix)]
    troops = ids("troops.txt", "trp_")
    meshes = ids("meshes.txt", "mesh_")
    scr = [s.split()[0] for s in C.read_lines(dst/"scripts.txt") if s.endswith(" -1") and len(s.split()) == 2]
    p = ids("presentations.txt", "prsnt_")
    strings = ids("quick_strings.txt", "qstr_")
    if "trp_pctf_data_0" not in troops or len(scr) != int(C.read_lines(dst/"scripts.txt")[1]):
        raise ValueError("PCTF base table mismatch")
    q = {k: tagged("qstr", strings.index("qstr_pctf_"+v)) for k, v in
         dict(blank="blank", prev="e_prev", next="e_next", back="e_back").items()}
    q.update({k: tagged("qstr", len(strings)+i) for i, k in enumerate(WORDS)})
    return dict(data=tagged("trp", troops.index("trp_pctf_data_0")),
                pool=troops.index("trp_pctf_t1_n01"), tree_names=troops.index("trp_pctf_tree_0"),
                search=tagged("trp", troops.index("trp_pctf_search")), q=q,
                mesh_plane=tagged("mesh", meshes.index("mesh_white_plane")),
                icons={k: tagged("mesh", meshes.index("mesh_ic_"+k)) for k in ("edit", "link")},
                selected=tagged("script", scr.index("pctf_selected")),
                focus=tagged("script", scr.index("pctf_e_focus")),
                routes=tagged("prsnt", len(p)), p=p, strings=strings,
                **{k: tagged("prsnt", p.index("prsnt_pctf_"+k)) for k in SOURCE})


def apply(dst):
    """조립 중인 격리 사본에 한 번만 적용한다."""
    dst = Path(dst).resolve()
    source = Path(__file__).resolve().parents[2] / "build/tx_flags/module"
    if "modules" in [p.lower() for p in dst.parts] or dst == source.resolve():
        raise ValueError("Use a staging copy")
    for path in (dst/"presentations.txt", dst/"quick_strings.txt"):
        if path.is_symlink() or path.stat().st_nlink != 1:
            raise ValueError("Linked output table: "+str(path))
    C.check_slot_ranges()
    c = context(dst)
    p, q = (C.read_lines(dst/f) for f in ("presentations.txt", "quick_strings.txt"))
    if (ROUTES in c["p"] or any(s.startswith("qstr_pctf_routes_") for s in c["strings"])
            or int(p[1]) != len(c["p"]) or int(q[0]) != len(c["strings"]) or p[-1] or q[-1]):
        raise ValueError("Already patched or inconsistent tables")
    o = C.load_opcodes()
    for name in SOURCE:
        idx = next(i for i, s in enumerate(p) if s.startswith("prsnt_pctf_"+name+" "))
        mesh = p[idx].split()[2]
        if not (p[idx+1].startswith("-60.") and p[idx+2].startswith("-62.")):
            raise ValueError("Unexpected trigger layout: "+name)
        load, event = entry(Kit(o, c), c, name, decode(p[idx+1]), decode(p[idx+2]))
        p[idx+1] = "-60.000000  "+C.block(load)+" "
        p[idx+2] = "-62.000000  "+C.block(event)+" "
    p[1] = header_like(p[1], int(p[1])+1)
    p[-1:] = [f"{ROUTES} 2 {mesh} 3"] + [
        f"{t}.000000  {C.block(body)} " for t, body in zip((-60, -62, -61), routes(Kit(o, c), c))] + [""]
    q[0] = header_like(q[0], int(q[0])+len(WORDS))
    q[-1:] = [f"qstr_pctf_routes_{k} "+C.txt("{!}"+v) for k, v in WORDS.items()] + [""]
    C.write_lines(dst/"presentations.txt", p)
    C.write_lines(dst/"quick_strings.txt", q)
