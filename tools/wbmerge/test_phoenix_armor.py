"""Final module checks for Phoenix B. Run from the repository root with -I -B."""

import io
from pathlib import Path
import sys
from statistics import mean
import tempfile
from unittest.mock import patch

from PIL import Image

sys.path[:0] = [str(Path("tools/wbmerge").resolve()), str(Path("tools/pctf").resolve())]
import brf
import brfmesh
import phoenix_armor as A
import oso_orders as OD
import test_oso_eximp as EI
import test_uis as UI
from pf_settings import font_ok
from port_items import KINDS
from wbfmt import load_names, parse_block


def failure(fn, *args):
    try:
        fn(*args)
    except ValueError:
        return
    raise AssertionError("Expected rejection")


def test_build(src, dst, delta, repeat):
    prior = A.manifest(src)
    changes = A.inventory(delta / "module")
    assert changes == A.inventory(repeat / "module") and len(changes) == 9
    assert (delta / "changes.csv").read_bytes() == (repeat / "changes.csv").read_bytes()
    assert A.inventory(dst) == prior | changes
    for bad in (changes, prior | {"scripts.txt": "tampered"}):
        with tempfile.TemporaryDirectory(dir=A.BUILD) as folder:
            target = Path(folder) / "unexpected"
            with patch.object(A, "inventory", return_value=bad):
                failure(A.generate, src, target)
            assert not target.exists()
    failure(A.generate, src, delta)
    failure(A.definitions, (dst / "item_kinds1.txt").read_bytes(), b"")
    print("T01 repeat, duplicate, altered snapshot, output set OK")
    before = (src / "item_kinds1.txt").read_bytes().splitlines()
    after = (dst / "item_kinds1.txt").read_bytes().splitlines()
    assert after[1] == b"2837" and after[2 : len(before)] == before[2:]
    rows = [s.split() for s in after if s.lstrip().startswith(b"itm_")]
    assert len(rows) == 2837 and rows[2834][0] == b"itm_qualis_pouch"
    for i, j, flags in [(725, 2835, 15), (776, 2836, 3854)]:
        idx = 4 + int(rows[i][3]) * 2
        assert rows[i][3:idx:2] == rows[j][3:idx:2]
        assert int(rows[j][idx]) == flags and rows[i][idx + 1 :] == rows[j][idx + 1 :]
        assert int(rows[j][idx + 3]) == 973078948
        assert rows[j][4:idx:2] == (
            [b"mbb_phoenix_gauntletsL"] * 2 if i == 725 else [b"mbb_phoenix_greaves"]
        )
        assert sum(s[0] == rows[j][0] for s in rows) == 1
    for lang in ("ko", "en"):
        name = f"languages/{lang}/item_kinds.csv"
        d = (dst / name).read_bytes()
        assert d.startswith((src / name).read_bytes())
        vals = d.decode("utf-8-sig").splitlines()
        for _, key, _, _, _, _, _, ko in A.PARTS:
            for suffix in ("", "_pl"):
                line = f"itm_{key}{suffix}|불사조 기사 {ko}"
                assert vals.count(line) == 1 and font_ok(line.split("|")[1])
    print("T02-03 existing items and two languages OK")
    return rows


def meshset(blob):
    recs, end = brfmesh.read_meshes(blob, brf.find_section(blob, "mesh"))
    assert blob[end:] == brf.wlp("end")
    return {
        r["name"]: (
            r["material"],
            blob[r["start"] + len(brf.wlp(r["name"])) + 4 + len(brf.wlp(r["material"])) : r["end"]],
        )
        for r in recs
    }


def check_names(names):
    expected = {k + suffix for k, suffixes in A.SUFFIXES.items() for suffix in suffixes}
    A.require(len(names) == 15 and set(names) == expected, "Missing LOD")


def resources(src, dst):
    data = (dst / "Resource/mbb_phoenix_b.brf").read_bytes()
    meshes = meshset(data)
    check_names(meshes)
    failure(check_names, set(meshes) - {A.HAND + "R.lod2"})
    tex = dict(brf.read_textures(data, brf.find_section(data, "texture"))[0])
    mats = brf.read_materials(data, brf.find_section(data, "material"))[0]
    assert len(tex) == len(mats) == 2
    assert (dst / "module.ini").read_bytes() == (
        src / "module.ini"
    ).read_bytes() + b"load_mod_resource = mbb_phoenix_b" + b"\r\n"
    for _, key, base, source, mat, diff, _, _ in A.PARTS:
        orig = (src / "Resource" / (source + ".brf")).read_bytes()
        records = brfmesh.read_meshes(orig, brf.find_section(orig, "mesh"))[0]
        for suffix in A.SUFFIXES[key]:
            (r,) = [r for r in records if r["name"] == base + suffix]
            pos = r["start"] + len(brf.wlp(r["name"])) + 4 + len(brf.wlp(mat))
            assert meshes[key + suffix] == (key, orig[pos : r["end"]])
        (prev,) = [
            m
            for m in brf.read_materials(orig, brf.find_section(orig, "material"))[0]
            if m["name"] == mat
        ]
        (cur,) = [m for m in mats if m["name"] == key]
        assert cur == dict(prev, name=key, tex=[key] + prev["tex"][1:])
        assert (
            tex[key + ".dds"]
            == dict(brf.read_textures(orig, brf.find_section(orig, "texture"))[0])[diff + ".dds"]
        )
        for name in cur["tex"]:
            if name != "none":
                assert (dst / "Textures" / (name + ".dds")).is_file(), name
        raw = (dst / "Textures" / (key + ".dds")).read_bytes()
        initial = (src / "Textures" / (diff + ".dds")).read_bytes()
        assert raw[:128] == initial[:128] and raw[28] == 9 and raw[84:88] == b"DXT1"
        assert len(raw) == len(initial) == 128 + sum(8 * max(1, 64 >> j) ** 2 for j in range(9))
        image = Image.open(io.BytesIO(raw))
        assert image.getextrema()[3] == (255, 255)
        assert raw[-16:] == initial[-16:]  # Unmodified 2x2 and 1x1 mip tail.
        hand = key == A.HAND
        zones = (
            [(126, 32, 147, 42), (153, 32, 157, 42), (126, 47, 150, 48)]
            if hand
            else [(161, 98, 165, 124), (162, 141, 169, 145), (180, 85, 185, 118)]
        )
        for box, target in zip(zones, [(70, 23, 17), (50, 18, 15), (79, 79, 78)]):
            a, b, c, d = box
            pixels = [image.getpixel((x, y)) for x in range(a, c) for y in range(b, d)]
            avg = tuple(round(mean(v)) for v in zip(*pixels))[:3]
            print("T05", key, box, avg, "target", target)
            assert len(pixels) >= 20 and max(abs(i - j) for i, j in zip(avg, target)) <= 12
    print("T04-05 all LODs, rigging, materials and colour samples OK")


def bounds(src, dst):
    matched = []
    for file in ["scripts.txt", "presentations.txt"]:
        pre, post = [(p / file).read_bytes().splitlines() for p in (src, dst)]
        assert len(pre) == len(post)
        diff = [i for i in range(len(pre)) if pre[i] != post[i]]
        assert len(diff) == (8 if file == "scripts.txt" else 2)
        for i in diff:
            key = pre[i - 1].split()[0].decode()
            old, new = [parse_block(l.split(), int(file.startswith("p")))[0] for l in (pre[i], post[i])]
            matched.append(key)
            restored = []
            while new:
                op, args = new.pop(0)
                if key == "pctf_validate" and op == 0x4000001F and args == [A.LOCAL + 18, 2835]:
                    op, args = new.pop(0)
                    assert op == 32 and args == [A.LOCAL + 18, 2837]
                    # Engine this_or_next tests item+1 before the existing slot check.
                    assert [(n, n == 2835 or n > args[-1]) for n in range(2834, 2839)] == [
                        (2834, False),
                        (2835, True),
                        (2836, False),
                        (2837, False),
                        (2838, True),
                    ]
                    args[-1] = 2834
                elif args and args[-1] == 2837:
                    if op == 6 and args[1] == 1:
                        assert new.pop(0) == [0x8000001F, [args[0], 2834]]
                        args[-1] = 2834
                    else:
                        args[-1] = 2835
                restored.append([op, args])
            assert restored == old, key
    assert sorted(matched) == sorted(A.BOUNDS)
    print("T06 10 bounded records reverted in memory; exact operation match")


def localized(path):
    names = dict(
        l.split("|", 1)
        for l in (path / "languages/ko/item_kinds.csv").read_text(encoding="utf-8-sig").splitlines()
        if "|" in l
    )
    items = UI.items_of(path)
    vm = UI.VM(str(path), items)
    vm.run("uis_init")
    for i, key in enumerate(vm.N["itm"]):
        t = items[i]
        items[i] = (*t[:2], names.get(key, t[2]), *t[3:])
    results = []
    for cat, query in [
        (0, ""),
        (10, ""),
        (0, "불사조"),
        (10, "불사조"),
        (10, "불사조 기사 건틀릿"),
        (10, "불사조 기사 그리브"),
    ]:
        vm.slots[vm.T, UI.U.SLOT["cat"]] = cat
        vm.slots[vm.T, UI.U.SLOT["hasq"]] = int(bool(query))
        vm.strs[UI.U.QREG] = query
        vm.run("uis_count")
        results.append(vm.regs[0])
    return results


def shop(src, dst, rows):
    old_hits, new_hits = localized(src), localized(dst)
    print("T09 Korean UIS total, hands+feet, Phoenix, scoped, exact names", old_hits, new_hits)
    assert [b - a for a, b in zip(old_hits, new_hits)] == [2, 2, 2, 2, 1, 1]
    assert new_hits[-3:] == [2, 1, 1]
    items = UI.items_of(dst)
    vm = UI.VM(str(dst), items)
    vm.run("uis_init")
    U = UI.U

    def put(k, v):
        vm.slots[vm.T, U.SLOT[k]] = v

    lines = (dst / "presentations.txt").read_bytes().splitlines()
    (i,) = [i for i, l in enumerate(lines) if l.startswith(b"prsnt_uis_main ")]
    ops = parse_block(lines[i + 1].split(), 1)[0]
    for cat, q, count in [(0, "", 2772), (10, "", 198), (10, "Phoenix", 2)]:
        put("cat", cat)
        put("hasq", int(bool(q)))
        vm.strs[U.QREG] = q
        vm.run("uis_count")
        assert vm.regs[0] == count, vm.regs[0]
        put("page", (count - 1) // 35)
        vm.overlays.clear()
        vm.trig(ops)
        icons = [v[1] for v in vm.overlays.values() if v[0] == "icon"]
        assert icons[-2:] == [2835, 2836] and 2834 not in icons
    for ref, item in [(725, 2835), (776, 2836)]:
        for mod in (0, UI.IM.IMOD["lordly"]):
            vm.run("uis_price", ref, mod)
            unit = vm.regs[0]
            vm.run("uis_price", item, mod)
            assert vm.regs[0] == unit
            put("sel", item + 1)
            put("qty", 1)
            put("imod", mod)
            for free, gold, ok in [(0, unit, False), (1, unit - 1, False), (1, unit, True)]:
                vm.free = free
                vm.gold[vm.P] = gold
                vm.inv = {}
                vm.run("uis_buy")
                assert vm.inv.get(vm.P, []) == ([item] if ok else []) and vm.gold[vm.P] == (
                    0 if ok else gold
                )
    for col in (6, 7, 8, 4):
        values = []
        for r in (670, 1092, 2835, 2836):
            w = rows[r]
            values.append(float(w[4 + int(w[3]) * 2 + col]))
        assert sum(values) == {6: 56, 7: 71, 8: 56, 4: 31.25}[col]
    for r in (2835, 2836):
        need = int(rows[r][4 + int(rows[r][3]) * 2 + 9])
        assert 14 < need <= 15
    old, new = [OD.categories(str(p), load_names(str(p)), KINDS) for p in (src, dst)]
    assert old == new
    for _, t, hi, lo, _, _ in new:
        if t in (14, 15):
            ids = [i[0] for i in OD.shop_items(dst) if i[2] == t and lo <= i[3] < hi and OD.shop_ok(i)]
            ref_ids = [
                i[0] for i in OD.shop_items(src) if i[2] == t and lo <= i[3] < hi and OD.shop_ok(i)
            ]
            more = (
                [2836] if t == 14 and lo <= 3750 < hi else [2835] if t == 15 and lo <= 1610 < hi else []
            )
            assert ids == ref_ids + more and len(ids) <= 90
            print("OSO", t, lo, hi, len(ids), ids[-1])
    print("T09-12 UIS counts/cards/price/payment and OSO split checks OK")


def exchange(src, dst):
    for a, b, ids in [(src, dst, [725, 776]), (dst, dst, [2835, 2836]), (dst, src, [2835, 2836])]:

        def world(path):
            vm = EI.TO.VM(str(path))
            w = EI.World(vm)
            w.make("trp_dragon_knight", levels=dict(storage=2))
            for k, idx in enumerate(ids):
                vm.items[idx] = (15 - k, [1610, 3750][k], 0, 1)
            return vm, vm.trp[EI.O.STORE]

        vm, store = world(a)
        for k, idx in enumerate(ids):
            vm.inv[store, 10 + k] = [idx, 27, 1]
        vm.run("oso_ei_export", 1, 2)
        f = vm.files["osoexport1"]
        assert f["nitm"] == len(vm.N["itm"]) and f["items"] == 2
        v, store = world(b)
        v.files = {"osoexport1": f}
        v.run("oso_ei_import", 1, 2, 1)
        if b == src:
            assert v.regs[0] == 4 and not v.inv
        else:
            assert v.regs[0] == 0 and [v.inv[store, 10 + k] for k in range(2)] == [
                [idx, 27, 1] for idx in ids
            ]
    print("T13 old -> new, new -> new, new -> old rejection OK")


if __name__ == "__main__":
    if not __debug__ or len(sys.argv) != 5:
        raise SystemExit(
            "사용: py -I -B -X utf8 tools/wbmerge/test_phoenix_armor.py SOURCE MODULE DELTA REPEAT (-O 제외)"
        )
    src, dst, delta, repeat = map(Path, sys.argv[1:])
    rows = test_build(src, dst, delta, repeat)
    resources(src, dst)
    bounds(src, dst)
    shop(src, dst, rows)
    exchange(src, dst)
