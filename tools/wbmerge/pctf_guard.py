"""Validate the PCTF v5 dictionary before committing either side of a transfer."""
from pathlib import Path
import hashlib
import sys

ROOT = Path(__file__).resolve().parents[2]
BASE = ROOT / "build/order_ux/module"
SOURCE = "1d56de6b1f82c7523987cfc728bdf31fb00d6a6862a23262b159de1a65fc9749"
sys.path.insert(0, str(ROOT / "tools/pctf"))
import pctf_const as C
from pctf_const import local as L, reg as R, tagged
from wbfmt import parse_block

O = C.load_opcodes()
O.update(C.WSE_JSON)
op = C.ops_of(O)
begin, alt, end = op("try_begin"), op("else_try"), op("try_end")
D = tagged("trp", 1209)
K, V = C.X_KEY, C.X_VAL


def generate(sid, q):
    """One validator for the immutable candidate and a private Kahn work queue."""
    code = []
    add = code.append
    error, data, work = L(60), L(0), L(1)

    def setv(dst, value):
        add(op("assign", dst, value))

    def calc(dst, base, step, i):
        add(op("store_mul", dst, step, i))
        add(op("val_add", dst, base))

    def loop(var, n):
        add(op("try_for_range", var, 0, n))
        add(op("eq", error, 0))

    def check(*conds):
        # In Warband a failed condition inside a loop continues with its next
        # iteration. Latch the first error so a later pass cannot hide it.
        code.extend([begin, *conds, alt, op("assign", error, reason), end])

    def bounds(value, lo, hi):
        check(op("ge", value, lo), op("ge", hi, value))

    def key(base, offset=0, kind="i"):
        add(op("store_add", R(1), base, offset))
        add(op("str_store_string", K, q["xk_" + kind]))

    def fetch(dst, base, offset=0, kind="i"):
        key(base, offset, kind)
        add(op("dict_get_int", dst, data, K, 0))
        # The WSE dictionary stores decimal strings. A parser fallback to zero
        # must not turn text/overflow into a legal empty field.
        code.extend([begin, op("dict_has_key", data, K), op("dict_get_str", V, data, K),
                     op("assign", R(1), dst), op("str_store_string", 24, q["ws_lv_hint"])])
        check(op("str_equals", V, 24))
        add(end)

    def field(base, offset, lo, hi, dst=L(57)):
        fetch(dst, base, offset)
        bounds(dst, lo, hi)

    def name(kind, i):
        key(i, 0, kind)
        check(op("dict_has_key", data, K), op("dict_get_str", V, data, K),
              (C.NEG | O["str_is_empty"], V))

    def equipment(base, flag):
        loop(L(40), C.EQUIP_SLOTS)
        add(op("store_add", L(41), base, L(40)))
        fetch(L(42), L(41), C.F_EQUIP)
        add((C.NEG | O["eq"], L(42), 0))
        add(op("store_div", L(43), L(42), C.IMOD_MUL))
        add(op("store_mod", L(44), L(42), C.IMOD_MUL))
        bounds(L(42), 1, C.IM.N_IMODS * C.IMOD_MUL - 1)
        bounds(L(44), 2, 4316)  # item 0 is itm_no_item
        check(op("eq", flag, 1))
        add(op("eq", error, 0))
        add(op("val_sub", L(44), 1))
        add(op("item_get_type", L(45), L(44)))
        add(op("call_script", sid["pctf_item_allowed"], L(44), L(45)))
        check(op("eq", R(0), 1))
        add(op("call_script", sid["pctf_slot_accepts"], L(40), L(45)))
        check(op("eq", R(0), 1))
        add(op("gt", L(43), 0))
        check(op("item_has_modifier", L(44), L(43)))
        add(end)

    def graph(count, base, preset=False):
        # Work keys i0..269 = indegrees, i270..539 = queue. Graph ids are
        # 1-based, queue and work indices are zero-based. Never touch G_WORK.
        stride = C.PN_STRIDE if preset else C.G_NODE_STRIDE
        first = C.PN_CHILD if preset else C.N_CHILD
        i, node, owner, child, par, root, total, tail = map(L, range(20, 28))
        setv(total, 0)
        setv(tail, 0)
        loop(i, count)
        key(i)
        add(op("dict_set_int", work, K, 0))
        add(end)
        if not preset:
            loop(i, C.MAX_TREES)
            field(C.G_TREE_BASE, i, 0, count, root)
            add(op("gt", root, 0))
            check(op("gt", L(2), i))
            calc(node, base-stride, stride, root)
            fetch(owner, node)
            add(op("val_add", owner, -1))
            check(op("eq", owner, i))
            add(end)

        loop(i, count)
        calc(node, base, stride, i)
        if not preset:
            field(node, C.N_OWNER, 0, L(2), owner)
        for j in range(C.G_MAX_CHILDREN):
            field(node, first+j, 0, count, child)
            setv(L(30+j), child)
            code.extend([begin, op("gt", child, 0), op("eq", error, 0)])
            for previous in range(j):
                check((C.NEG | O["eq"], child, L(30+previous)))
            if not preset:
                calc(L(28), base-stride, stride, child)
                fetch(L(29), L(28))
                check(op("gt", owner, 0), op("eq", owner, L(29)))
            key(child, -1)
            code.extend([op("dict_get_int", par, work, K, 0), op("val_add", par, 1),
                         op("dict_set_int", work, K, par), end])
        add(end)

        loop(i, count)
        key(i)
        add(op("dict_get_int", par, work, K, 0))
        if not preset:
            calc(node, base, stride, i)
            fetch(L(28), node, C.N_PARENTS)
            check(op("eq", par, L(28)))
            fetch(owner, node)
            add(op("gt", owner, 0))
            fetch(root, owner, C.G_TREE_BASE-1)
        else:
            setv(root, L(16))
        add(op("val_add", total, 1))
        add(op("store_add", L(28), i, 1))
        code.extend([begin, op("eq", root, L(28))])
        check(op("eq", par, 0))
        key(tail, C.POOL)
        code.extend([op("dict_set_int", work, K, i), op("val_add", tail, 1), alt])
        check(op("gt", par, 0))
        code.extend([end, end])

        loop(i, count)
        add((C.NEG | O["ge"], i, tail))
        key(i, C.POOL)
        add(op("dict_get_int", L(28), work, K, 0))
        calc(node, base, stride, L(28))
        loop(L(29), C.G_MAX_CHILDREN)
        add(op("store_add", L(28), node, first))
        fetch(child, L(28), L(29))
        add(op("gt", child, 0))
        key(child, -1)
        code.extend([op("dict_get_int", par, work, K, 0), op("val_sub", par, 1),
                     op("dict_set_int", work, K, par), op("eq", par, 0)])
        key(tail, C.POOL)
        code.extend([op("val_sub", child, 1), op("dict_set_int", work, K, child),
                     op("val_add", tail, 1), end, end])
        check(op("eq", tail, total))

    add(op("store_script_param", data, 1))
    add(op("dict_create", work))
    setv(error, 0)
    reason = 2
    field(0, C.S_ENABLED, 0, 1)
    field(0, C.S_TREES, 1, C.MAX_TREES, L(2))
    field(0, C.ACTIVE_TREE, 0, L(2))
    field(0, C.SET_COST, -1, 2147483647)
    loop(L(3), C.TREES)
    calc(L(4), C.TREE_BASE, C.TREE_STRIDE, L(3))
    calc(L(5), 1210, C.NODES, L(3))
    field(L(4), C.T_ROOT, L(5), L(5))
    field(L(4), C.T_NODES, C.NODES, C.NODES)
    add(end)
    loop(L(3), C.MAX_TREES)
    calc(L(4), C.R_BASE, C.R_STRIDE, L(3))
    field(L(4), 0, 0, 1)
    field(L(4), 1, -1, 2147483647)
    add(end)
    loop(L(3), C.POOL)
    calc(L(4), C.PROFILE_BASE, C.PROFILE_STRIDE, L(3))
    setv(L(5), 0)
    setv(L(6), 0)
    code.extend([begin, op("gt", C.WIRED, L(3)), op("store_div", L(5), L(3), C.NODES),
                 op("store_mod", L(6), L(3), C.NODES), op("val_add", L(5), 1), op("val_add", L(6), 1), end])
    field(L(4), C.F_TREE, L(5), L(5))
    field(L(4), C.F_NODE, L(6), L(6))
    field(L(4), C.F_EDITED, 0, 1)
    field(L(4), C.F_TYPE, 0, len(C.TYPE_NAMES)-1)
    field(L(4), C.F_EQUIP_SET, 0, 1, L(7))
    equipment(L(4), L(7))
    calc(L(5), C.UW_BASE, C.UW_STRIDE, L(3))
    field(L(5), C.UW_COST, 0, C.UW_MAX_COST)
    field(L(5), C.UW_WAGE, 0, C.UW_MAX_WAGE)
    for base, limit in [(C.LV_BASE, C.LV_MAX), (C.UXP_BASE, C.UXP_MAX), (C.CLS_BASE, C.CLS_MAX)]:
        field(base, L(3), 0, limit)
    add(end)
    reason = 3
    code.extend([begin, op("eq", error, 0)])
    graph(C.POOL, C.G_NODE_BASE)
    add(end)
    reason = 4
    loop(L(3), C.MAX_TREES)
    add(op("gt", L(2), L(3)))
    name("t", L(3))
    add(end)
    loop(L(3), C.POOL)
    calc(L(4), C.PROFILE_BASE, C.PROFILE_STRIDE, L(3))
    fetch(L(5), L(4), C.F_EDITED)
    code.extend([begin, op("eq", L(5), 1)])
    name("n", L(3))
    add(end)
    calc(L(4), C.G_NODE_BASE, C.G_NODE_STRIDE, L(3))
    fetch(L(6), L(4))
    calc(L(4), 0, len(C.STAT_ROWS), L(3))
    setv(L(7), 0)
    loop(L(8), len(C.STAT_ROWS))
    key(L(4), L(8), "a")
    add(op("dict_has_key", data, K))
    add(op("val_add", L(7), 1))
    fetch(L(9), L(4), L(8), "a")
    code.extend([begin, op("gt", 4, L(8))])
    bounds(L(9), 3, C.ATTR_MAX)
    code.extend([alt, op("gt", 10, L(8))])
    bounds(L(9), 0, C.PROF_MAX)
    add(alt)
    bounds(L(9), 0, C.SKILL_MAX)
    code.extend([end, end, begin, op("eq", L(7), 0)])
    check(op("eq", L(6), 0))
    add(alt)
    check(op("eq", L(7), len(C.STAT_ROWS)))
    add(end)
    fetch(L(9), L(3), 0, "f")
    bounds(L(9), 0, C.PROF_MAX)
    add(end)

    # p_delete only clears the active bit. Ignore stale payload in retired slots.
    reason = 2
    loop(L(12), C.PRESETS)
    calc(L(13), C.PS_BASE, C.PS_STRIDE, L(12))
    field(L(13), 0, 0, 1, L(14))
    add(op("eq", L(14), 1))
    field(L(13), 1, 1, C.PRESET_NODES, L(15))
    field(L(13), 2, 1, L(15), L(16))
    add(op("eq", error, 0))
    add(op("val_add", L(13), C.PS_META))
    loop(L(17), L(15))
    calc(L(18), L(13), C.PN_STRIDE, L(17))
    field(L(18), C.PN_TYPE, 0, len(C.TYPE_NAMES)-1)
    field(L(18), C.PN_EQSET, 0, 1, L(19))
    equipment(L(18), L(19))
    reason = 4
    calc(L(19), L(17), C.PRESET_NODES, L(12))
    name("pn", L(19))
    field(L(19), C.PSF_BASE, 0, C.PROF_MAX)
    for row, (_, _, _, _, lo, hi) in enumerate(C.STAT_ROWS):
        field(L(18), C.PN_STATS+row, lo, hi)
    add(end)
    reason = 3
    add(op("eq", error, 0))
    graph(L(15), L(13), True)
    add(end)
    add(op("dict_free", work))
    setv(R(3), error)
    return code

def decode(line):
    words = line.split()
    ops, n = parse_block(words, 0)
    if n != len(words):
        raise ValueError("script suffix")
    return [(o, *args) for o, args in ops]


def changed_only(body):
    # Slot and stat changes are sparse. Names and worn gear on non-heroes
    # disappear on reload, so retain the final runtime reconstruction pass.
    checks = {"troop_set_attribute": "store_attribute_level",
              "troop_set_skill": "store_skill_level",
              "troop_set_proficiency": "store_proficiency_level"}
    out = []
    for cmd in body:
        if cmd == op("troop_set_slot", D, L(1), L(2)):
            out.extend([op("troop_get_slot", L(38), D, L(1)),
                        (C.NEG | O["eq"], L(38), L(2))])
        for setter, getter in checks.items():
            if cmd[0] == O[setter]:
                _, troop, stat, value = cmd
                a = [stat, troop] if setter == "troop_set_skill" else [troop, stat]
                out.extend([op(getter, L(38), *a), (C.NEG | O["eq"], L(38), value)])
        out.append(cmd)
    return out


def apply(dst):
    path = (Path(dst) / "scripts.txt")
    resolved = path.resolve()
    if (any(p.is_symlink() or p.is_junction() for p in (path, *path.parents)) or "modules" in [p.lower() for p in resolved.parts] or resolved.parent == BASE.resolve()
            or resolved != path.absolute() or path.stat().st_nlink != 1
            or ROOT / "build" not in resolved.parents):
        raise ValueError("isolated build copy required")
    if hashlib.sha256(path.read_bytes()).hexdigest() != SOURCE:
        raise ValueError("scripts.txt is not the verified order_ux input")
    lines = C.read_lines(path)
    names = [s.split()[0] for s in lines if s.endswith(" -1") and len(s.split()) == 2]
    if len(names) != int(lines[1]):
        raise ValueError("script count mismatch")
    names.append("pctf_x_preflight")
    sid = {name: tagged("script", i) for i, name in enumerate(names)}
    q = {s.split()[0][10:]: tagged("qstr", i) for i, s in
         enumerate(C.read_lines(path.parent / "quick_strings.txt")[1:]) if s.startswith("qstr_pctf_")}

    def pos(name):
        return lines.index(name+" -1")+1

    validate = op("call_script", sid["pctf_x_preflight"], L(0))
    unlock = [begin, op("troop_get_slot", L(39), D, C.X_DONE), op("eq", L(39), 2),
              op("troop_set_slot", D, C.X_DONE, 1), end]
    imp = changed_only(decode(lines[pos("pctf_x_import")]))
    exp = decode(lines[pos("pctf_x_export")])
    init = decode(lines[pos("pctf_initialize")])
    # Out-of-range indices are rejected before file access.
    limits = [op("ge", L(8), 0), op("gt", C.X_FILES, L(8))]
    a = imp.index(op("dict_load_file_json", L(0), 22))
    b = imp.index(op("try_for_range", L(1), *C.SHARED_RANGES[0]))
    header = []
    for label, expected in (("xk_magic", C.MAGIC), ("xk_version", C.VERSION), ("xk_pool", C.POOL)):
        header.extend([op("dict_has_key", L(0), q[label]),
                       op("dict_get_str", V, L(0), q[label]), op("assign", R(1), expected),
                       op("str_store_string", 24, q["ws_lv_hint"]), op("str_equals", V, 24)])
    imp[a:b] = [op("assign", R(3), 1), op("assign", R(4), 0), begin, *limits, imp[a],
                begin, op("dict_has_key", L(0), q["xk_magic"]), op("assign", R(4), 1), end,
                *header, validate, op("eq", R(3), 0)]
    a = imp.index(op("assign", L(9), 1))
    imp[a:a] = [begin, op("troop_get_slot", L(38), D, C.X_FILE), op("eq", L(38), L(8)),
                *unlock, end, op("assign", R(3), 0)]
    a = exp.index(begin)
    exp[a+1:a+1] = limits
    a = exp.index(op("dict_save_json", L(0), 22))
    b = exp.index(op("call_script", sid["pctf_x_reg"], L(8), 0))
    exp[a:b+1] = [validate, begin, op("eq", R(3), 0), exp[a], *exp[a+2:b+1],
                  op("troop_get_slot", L(38), D, C.X_FILE), op("eq", L(38), L(8)),
                  *unlock, end, op("dict_free", L(0))]
    # Preserve X_OFF and X_FILE. Existing wse_game_saved already requires
    # X_DONE == 1, and wse_savegame_loaded clears it before the next attempt.
    a = init.index(op("call_script", sid["pctf_x_import"], L(9)))+1
    init[a:a] = [begin, op("eq", R(0), 0),
                 begin, op("eq", R(4), 1), op("troop_set_slot", D, C.X_DONE, 2),
                 alt, op("call_script", sid["pctf_x_name"], L(9)), op("eq", R(0), 1),
                 op("troop_set_slot", D, C.X_DONE, 2), end, op("assign", R(0), 0), end]
    for name, body in (("pctf_x_export", exp), ("pctf_x_import", imp), ("pctf_initialize", init)):
        lines[pos(name)] = " " + C.block(body)
    new = generate(sid, q)
    lines[1] = str(len(names))
    lines.extend([names[-1]+" -1", " "+C.block(new)])
    if decode(lines[-1]) != new:
        raise ValueError("failed preflight round trip")
    C.write_lines(path, lines)
    return dict(scripts=len(names), preflight=len(new), entry=sid[names[-1]] & ((1 << 56)-1))
