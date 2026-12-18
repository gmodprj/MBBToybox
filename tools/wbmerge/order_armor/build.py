"""승인한 19개 기사단 손발과 PCTF 군단을 별도 경로에 생성한다.

사용: py -I -B -X utf8 tools/wbmerge/order_armor/build.py BACKUP build/armor_sets/RELEASE
BACKUP은 b3 모듈과 공용 파일을 포함하는 orders_fit_2026-12-18 형식이다.
Node에서 playwright 및 설치된 Chromium을 찾을 수 있어야 한다.
"""

import argparse
import base64
import csv
import hashlib
import json
import shutil
import struct
import subprocess
import sys
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path[:0] = [str(HERE.parent), str(ROOT / "tools/pctf")]
import brf
import brfmesh
import phoenix_armor as ph
import tree_cfg as cfg

B3_HASH = "afe44bdb7009c0d337356cc07ae855578dff1a89640f920cdb0572bb8df5d2d7"
SLOTS = [4, *range(10, 28)]
C = cfg.C


def get(p):
    return json.loads(p.read_text("utf-8-sig"))


def save(p, data):
    p.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf8")


def b64(buf):
    return base64.b64encode(buf).decode("ascii")


def model_part(data, rec, suffix):
    """Read the bind pose and project it into the approved standing pose."""
    _, p = brf.lp(data, rec["start"])
    _, p = brf.lp(data, p + 4)

    def take(fmt):
        nonlocal p
        layout = struct.Struct("<" + fmt)
        value = layout.unpack_from(data, p)
        p += layout.size
        return value

    def number():
        return take("I")[0]

    points = [take("3f") for _ in range(number())]
    weights = defaultdict(list)
    for _ in range(number()):
        bone = number()
        for _ in range(number()):
            point, factor = take("If")
            if factor:
                weights[point].append((bone, factor))
    for _ in range(number()):
        number()
        for _ in range(2):
            n = number()
            p += n * 12
    count = number()
    (stride,) = [
        size
        for size in (41, 28, 36, 49)
        if p + size * count + 4 < rec["end"]
        and p + size * count + 4 + 12 * brfmesh.u32(data, p + size * count) == rec["end"]
    ]

    def pose(index):
        x, y, z = points[index]
        if suffix == "Lx":
            return 0.323 + x, z, 0.923 + (y - 0.19) * 0.78
        if suffix:
            side = -1 if suffix == "L" else 1
            x *= -side
            return (
                side * (0.315 - 0.69 * x + 0.723 * z + 0.085 * y),
                0.051 + 0.723 * x + 0.69 * z + 0.105 * y,
                -0.99 * y + 0.926 + 0.073 * z,
            )
        if not weights[index]:
            return x, y, z
        parts = []
        for bone, weight in weights[index]:
            shift = (-1 if bone < 4 else 1) * (0.95 - z) if 1 <= bone <= 6 else 0
            parts.append([(x + 0.073 * shift) * weight, (y + 0.04 * shift) * weight, z * weight])
        return tuple(map(sum, zip(*parts)))

    buf = bytearray()
    for i in range(count):
        loc = p + i * stride
        idx = brfmesh.u32(data, loc)
        uv = struct.unpack_from("<2f", data, loc + (33 if stride >= 41 else 20))
        buf.extend(struct.pack("<5f", *pose(idx), *uv))
    return dict(v=b64(buf), tri=b64(data[p + count * stride + 4 : rec["end"]]))


def bake(source, dest, orders):
    bundle = (source / "Resource/mbb_phoenix_b.brf").read_bytes()
    records = brfmesh.read_meshes(bundle, brf.find_section(bundle, "mesh"))[0]
    meshes = {r["name"]: r for r in records}
    geo, textures = {}, {}
    for i, key, _, _, _, name, _, _ in ph.PARTS:
        suffixes = ["L", "R", "Lx"] if key == ph.HAND else [""]
        geo[i] = [model_part(bundle, meshes[key + s], s) for s in suffixes]
        for k, tex in [(0, name), (2, "pa_pop_gauntlets_01_s" if i == 725 else name + "_s")]:
            textures[f"{i}_{k}"] = b64((source / "Textures" / (tex + ".dds")).read_bytes())
    save(dest / "input.json", dict(V=geo, T=textures, orders=orders))
    subprocess.run(["node", str(HERE / "bake.cjs"), str(dest)], check=True)


def prepare(backup, dest):
    source = backup / "module"
    manifest = ph.inventory(source)
    digest = hashlib.sha256(json.dumps(manifest, sort_keys=True).encode()).hexdigest()
    ph.require(digest == B3_HASH, "Expected unmodified b3 module backup")
    ph.require(
        dest.resolve() == dest and dest.is_relative_to(ph.BUILD) and not dest.exists(),
        "Choose a new folder under build/armor_sets",
    )
    orders = get(HERE / "orders.json")
    assert [o["slot"] for o in orders] == SLOTS
    dest.mkdir(parents=True)
    bake(source, dest, orders)
    return orders


def build_module(S, W, O, pack):
    """Keep all old IDs and extend only the known upper bounds of the b3 scripts."""
    pairs = [(696, 755), (708, 761), (2056, 766), (2055, 775), (2057, 1840), (1789, 1790)]
    labels = ["경량", "강철", "돌격", "중장", "근위", "전설"]
    count = 2837 + len(pack) * 12
    effect = {1789: [], 1790: []}

    for folder in ["Resource", "Textures", "languages/en", "languages/ko"]:
        (O / folder).mkdir(parents=True, exist_ok=True)

    raw = (S / "item_kinds1.txt").read_bytes()
    items = [l.split() for l in raw.splitlines() if l.lstrip().startswith(b"itm_")]
    assert len(items) == 2837
    names = (S / "languages/ko/item_kinds.csv").read_bytes()
    assert names == (S / "languages/en/item_kinds.csv").read_bytes()
    src = (S / "Resource/mbb_phoenix_b.brf").read_bytes()

    def section(f, s):
        return f(src, brf.find_section(src, s))[0]

    textures = section(brf.read_textures, "texture")
    materials = section(brf.read_materials, "material")
    meshes = section(brfmesh.read_meshes, "mesh")
    extra = {}
    newtex = []
    newmat = []
    newmesh = []
    for j, o in enumerate(pack):
        slug = o["slug"]
        short = o["name"].removesuffix(" 기사단")
        for hand, old, base, part in [(True, ph.HAND, 725, 0), (False, ph.LEG, 776, 1)]:
            key = old if j == 0 else "mbb_ord_" + slug + ("_gauntlets" if hand else "_greaves")
            for suffix in ("", "_s"):
                tx = key + suffix + ".dds"
                newtex.append((tx, dict(textures)[old + ".dds"]))
                d = (W / "maps" / f"{slug}_{base}{suffix}.dds").read_bytes()
                assert len(d) == 174904 and d[84:88] == b"DXT1"
                (O / "Textures" / tx).write_bytes(d)
            (m,) = [v for v in materials if v["name"] == old]
            samp = m["tex"][:]
            samp[0] = key
            samp[4] = key + "_s"
            newmat.append(
                dict(
                    m,
                    name=key,
                    tex=samp,
                    floats=struct.pack(
                        "<4f", o["power"], *([o["polish"] * (0.48 if hand else 0.93)] * 3)
                    ),
                )
            )
            for suffix in ph.SUFFIXES[old]:
                (rec,) = [v for v in meshes if v["name"] == old + suffix]
                pos = rec["start"] + len(brf.wlp(old + suffix))
                assert rec["material"] == old
                newmesh.append(
                    brf.wlp(key + suffix)
                    + src[pos : pos + 4]
                    + brf.wlp(key)
                    + src[pos + 4 + len(brf.wlp(old)) : rec["end"]]
                )
            for tier, pair in enumerate(pairs):
                source = pair[part]
                nid = 2837 + 12 * j + tier * 2 + part
                if source in effect:
                    effect[source].append(nid)
                item = items[source]
                geom = items[2835 + part]
                start = 4 + 2 * int(item[3])
                end = 4 + 2 * int(geom[3])
                ident = key + "_v" + str(tier + 1)
                en = (
                    slug.capitalize()
                    + "_"
                    + ["Light", "Steel", "Assault", "Heavy", "Guard", "Legendary"][tier]
                    + "_"
                    + ("Gauntlets" if hand else "Greaves")
                )
                it = [
                    ("itm_" + ident).encode(),
                    en.encode(),
                    en.encode(),
                    *geom[3:end],
                    str(int(item[start]) & ~65536).encode(),
                    *item[start + 1 :],
                ]
                for idx in range(4, end, 2):
                    it[idx] = (key + ("L" if hand else "")).encode()
                ko = short + " " + labels[tier] + " " + ("건틀릿" if hand else "그리브")
                assert it[0] + b"|" not in names and ("|" + ko + "\n").encode() not in names
                for suffix in ("", "_pl"):
                    names += ("itm_" + ident + suffix + "|" + ko + "\n").encode()
                extra[nid] = b"\r\n " + b" ".join(it) + b"\r\n 0\r\n0\r\n"
                if "entries" not in o:
                    o["entries"] = {}
                o["entries"][nid] = [it[0].decode(), ko, source]
    for lang in ["en", "ko"]:
        (O / "languages" / lang / "item_kinds.csv").write_bytes(names)
    # Each item inherits the correct per-order mesh. Emit by item index, independent of material order.
    prefix = raw.replace(b"\r\n2837\r\n", f"\r\n{count}\r\n".encode(), 1)
    (O / "item_kinds1.txt").write_bytes(prefix + b"".join(extra[n] for n in range(2837, count)))
    f = O / "Resource/mbb_phoenix_b.brf"
    brf.write_brf(f, newtex, newmat)
    f.write_bytes(
        f.read_bytes().removesuffix(brf.wlp("end"))
        + brf.wlp("mesh")
        + struct.pack("<I", len(newmesh))
        + b"".join(newmesh)
        + brf.wlp("end")
    )
    b = f.read_bytes()
    assert len(brfmesh.read_meshes(b, brf.find_section(b, "mesh"))[0]) == 285
    assert len(set(a for a, _ in newtex)) == 76 and len(newmat) == 38

    def patch(fn):
        prs = fn.startswith("p")
        l = (S / fn).read_bytes().splitlines(keepends=True)
        seen = Counter()
        for j, z in enumerate(l):
            w = z.split(None, 1)
            if not w:
                continue
            k = w[0].decode("ascii", "ignore")
            if k not in ph.BOUNDS and k not in [
                "game_get_item_extra_text",
                "game_get_skill_modifier_for_troop",
            ]:
                continue
            a = l[j + 1].decode().split()
            ops, end = ph.parse_block(a, int(prs))
            assert end == len(a)
            out = []
            skip_until = 0
            for idx, (op, args) in enumerate(ops):
                if idx < skip_until:
                    continue
                if k in ph.BOUNDS and 2837 in args:
                    assert args[-1] == 2837 and op in [q[0] for q in ph.BOUNDS[k]]
                    args = [*args[:-1], count]
                    seen[k] += 1
                if k.startswith("game_") and args and args[-1] - (4 << 56) in effect:
                    orig = args[-1] - (4 << 56)
                    seen[k] += 1
                    if op == 31:
                        assert [o for o, _ in ops[idx + 1 : idx + 4]] == [60, 2075, 5]
                        for nid in effect[orig]:
                            out.extend([[op, [*args[:-1], (4 << 56) + nid]], *ops[idx + 1 : idx + 4]])
                    else:
                        assert op == 1 and ops[idx - 1] == [4, []] and ops[idx + 3] == [3, []]
                        # Use else_try so different legendary appearances cannot stack the same bonus.
                        out.extend(ops[idx : idx + 3])
                        for nid in effect[orig]:
                            out.extend(
                                [[5, []], [1, [*args[:-1], (4 << 56) + nid]], *ops[idx + 1 : idx + 3]]
                            )
                        skip_until = idx + 3
                        continue
                out.append([op, args])
            l[j + 1] = (
                (a[0] + "  " if prs else " ") + " ".join(ph.block_tokens(out)) + " \r\n"
            ).encode()
        expected = {n: len(v) for n, v in ph.BOUNDS.items() if n.startswith("prsnt_") == prs}
        if not prs:
            expected.update(game_get_item_extra_text=4, game_get_skill_modifier_for_troop=2)
        assert seen == expected, (seen, expected)
        (O / fn).write_bytes(b"".join(l))

    patch("scripts.txt")
    patch("presentations.txt")
    print("generated", count, len(newtex))
    save(W / "catalog.json", pack)


def fit(B, W, O, T, F):
    """Recompile source specs, reject edits in the supplied backup and compare every slot."""
    orig = cfg.Module(str(B / "module"))
    m = cfg.Module(str(F))
    assert len(m.items) == 3065
    catalog = get(W / "catalog.json")
    T.mkdir()
    with (ROOT / "docs/armor_sets/orders/order-pairs.csv").open(encoding="utf-8-sig") as stream:
        pairs = defaultdict(set)
        for row in list(csv.reader(stream))[1:]:
            pairs[row[0]].add((int(row[3]), int(row[4])))
    rows = []
    specdir = W / "specs"
    specdir.mkdir(exist_ok=True)
    oldtxt = [
        z.split()
        for z in (F / "item_kinds1.txt").read_text("utf-8-sig").splitlines()
        if z.lstrip().startswith("itm_")
    ]

    def idx(i):
        return oldtxt[i][4 + 2 * int(oldtxt[i][3]) :]

    for a in catalog:
        for x, (ident, ko, src) in a["entries"].items():
            i = int(x)
            assert (
                m.items[i] == ident
                and m.name(i) == ko
                and idx(i)[1:] == idx(src)[1:]
                and int(idx(i)[0]) == (int(idx(src)[0]) & ~65536)
            )
            assert (i in m.effect) == (src in orig.effect) and m.effect_lines.get(
                i
            ) == orig.effect_lines.get(src)
    for sp in sorted((ROOT / "tools/pctf/trees").rglob("*.json")):
        s = get(sp)
        slot = s["file"]["slot"]
        a = catalog[0] if slot == 3 else next(o for o in catalog if o["slot"] == slot)
        by = {src: int(k) for k, (_, _, src) in a["entries"].items()}
        name = f"pctfshared{slot}.json"
        src = B / "profile/WSE" / "Prophesy of Pendor Complete" / name
        live = cfg.load_shared(str(src))
        d, plan = cfg.compile_spec(s, orig)
        assert {k: str(v) for k, v in live.items()} == {k: str(v) for k, v in d.items()}
        before = cfg.check_requirements(s, orig, d, plan)
        changes = set()
        for tr, n, p in plan:
            if n.get("grade", 2) < 2 or slot == 3 and p < 4:
                continue
            pb = C.PROFILE_BASE + p * C.PROFILE_STRIDE + C.F_EQUIP
            ids = [cfg.ival(d, pb + k) % C.IMOD_MUL - 1 for k in range(9)]
            accepted = pairs[a["name"]]
            if slot != 3:
                assert tuple(ids[4:6]) in accepted
            else:
                assert ids[5] in [x[1] for x in accepted]
            target = [by[ids[k]] for k in [7, 6]]
            assert all(int(idx(i)[9]) <= n["stats"]["힘"] for i in target)
            for k, key in [(7, "손"), (6, "발")]:
                ident = m.items[by[ids[k]]]
                suf = n["equip"][key].partition("@")
                n["equip"][key] = ident + suf[1] + suf[2]
                changes.add("i" + str(pb + k))
            rows.append(
                [
                    slot,
                    p,
                    n["name"],
                    ids[4],
                    ids[5],
                    ids[7],
                    ids[6],
                    *target,
                    m.name(target[0]),
                    m.name(target[1]),
                    n["stats"]["힘"],
                    ids[8],
                ]
            )
        new, np = cfg.compile_spec(s, m)
        assert {k for k in new if new[k] != d[k]} == changes and new.keys() == d.keys()
        assert all(new[k] // C.IMOD_MUL == d[k] // C.IMOD_MUL for k in changes)
        assert not cfg.check_shared(new, m) and cfg.check_shared(new, orig)
        assert not cfg.check_policy(s, new, m, np), cfg.check_policy(s, new, m, np)[:2]
        after = cfg.check_requirements(s, m, new, np)
        assert len(after) == len(before), (slot, len(before), len(after))
        data = get(src)
        for k in changes:
            data[k] = str(new[k]) if isinstance(data[k], str) else new[k]
        save(T / name, data)
        save(specdir / sp.name, s)
        check = cfg.load_shared(str(T / name))
        assert all(str(v) == str(check[k]) for k, v in new.items())
        back = cfg.extract(check, m, slot)
        rr, _ = cfg.compile_spec(back, m)
        assert all(rr.get(k) == new[k] for k in changes)
        assert len(changes) == (62 if slot == 3 else 168)
        print("PCTF", slot, "assigned", len(changes) // 2, "existing warnings", len(after), flush=True)
    with (W / "assignment.csv").open("w", encoding="utf-8-sig", newline="") as f:
        wr = csv.writer(f)
        wr.writerow(
            [
                "군단",
                "Pool",
                "병종",
                "투구",
                "갑옷",
                "이전 장갑",
                "이전 신발",
                "장갑 번호",
                "신발 번호",
                "장갑",
                "신발",
                "힘",
                "말",
            ]
        )
        wr.writerows(rows)
    assert len(rows) == 1627 and len({i for r in rows for i in r[7:9]}) == 228
    print(len(rows), "PASS")
    save(W / "delta.json", ph.inventory(O))
    save(W / "shared.json", ph.inventory(T))


def main():
    if not __debug__:
        raise SystemExit("Validation requires assertions. Do not use -O.")
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("backup", type=Path)
    cli.add_argument("dest", type=Path)
    args = cli.parse_args()
    dest = args.dest.absolute()
    backup = args.backup.resolve()
    pack = prepare(backup, dest)
    source = backup / "module"
    delta = dest / "module"
    build_module(source, dest, delta, pack)
    # Read only the module text needed by tree_cfg. Never copy or modify the live game.
    check = dest / "check"
    check.mkdir()
    for p in source.glob("*.txt"):
        shutil.copy2(p, check / p.name)
    shutil.copytree(source / "languages", check / "languages")
    for p in delta.rglob("*"):
        if p.is_file() and p.suffix in (".txt", ".csv"):
            shutil.copy2(p, check / p.relative_to(delta))
    fit(backup, dest, delta, dest / "shared", check)


if __name__ == "__main__":
    main()
