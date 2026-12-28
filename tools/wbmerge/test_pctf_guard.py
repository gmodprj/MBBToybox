"""Replay compiled v5 transfers with the real table and read-only local backup."""
from pathlib import Path
from copy import deepcopy
import json
import shutil
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pctf_guard as M
from pctf_guard import ROOT, BASE, C, L, op, begin, alt, end, tagged
import test_core as T

DST = ROOT / "build/complete_checks/guard"
BACKUP = ROOT / "backup/order_ux_2026-12-28/profile/WSE/Prophesy of Pendor Complete"
OR = 0x40000000


def lower(block):
    """Original test_core lacks OR and is_between. Expand their exact comparisons."""
    result, group = [], []
    for cmd in block:
        o, *args = cmd
        if o & OR or group:
            group.append((o & ~OR, *args))
            if o & OR:
                continue
            result.append(begin)
            for j, (a, v, *values) in enumerate(group):
                if j:
                    result.append(alt)
                if a == 33:
                    result.extend([op("ge", v, values[0]), op("gt", values[1], v)])
                else:
                    assert a in (31, 32)
                    result.append((a, v, *values))
                result.append(op("assign", L(62), 1))
            result.extend([alt, op("assign", L(62), 0), end, op("eq", L(62), 1)])
            group = []
        elif o == C.NEG | 33:
            v, lo, hi = args
            result.extend([begin, op("gt", lo, v), op("assign", L(62), 1),
                           alt, op("ge", v, hi), op("assign", L(62), 1),
                           alt, op("assign", L(62), 0), end, op("eq", L(62), 1)])
        else:
            result.append(cmd)
    assert not group
    return result


class VM(T.VM):
    def __init__(self, dst):
        super().__init__()
        self.qname = {tagged("qstr", i): s.split()[0][10:]
                      for i, s in enumerate(C.read_lines(dst/"quick_strings.txt")[1:]) if s.startswith("qstr_pctf_")}
        # Render the fixed decimal-only key with the VM's existing formatter.
        T.C.QSTR["xk_number"] = "{!}{reg1}"
        self.qname[next(k for k, v in self.qname.items() if v == "ws_lv_hint")] = "xk_number"
        lines = C.read_lines(dst/"scripts.txt")
        T.C.SCRIPTS = [s.split()[0] for s in lines if s.endswith(" -1") and len(s.split()) == 2]
        assert len(T.C.SCRIPTS) == int(lines[1])
        self.scripts.clear()
        for name in T.C.SCRIPTS:
            if name.startswith("pctf_") or name == "wse_game_saved":
                ops = M.decode(lines[lines.index(name+" -1")+1])
                self.scripts[name] = lower(ops) if name in ("pctf_validate", "pctf_item_allowed") else ops
        items = [s.split() for s in C.read_lines(dst/"item_kinds1.txt") if s.lstrip().startswith("itm_")]
        assert len(items) == 4316
        for i, cols in enumerate(items):
            off = 4 + 2*int(cols[3])
            T.ITEM_TYPES[i] = int(cols[off]) & 255
            T.ITEM_IMODS[i] = {k for k in range(43) if int(cols[off+3]) & (1 << k)}

    def dict_op(self, n, a, v, loc, neg):
        if n == "dict_get_int":
            try:
                num = int(self.dicts[v(1)].get(self.key(a[2]), v(3)))
            except (ValueError, TypeError):
                num = 0
            self.put(a[0], num, loc)
        elif n == "dict_get_str":
            self.strs[a[0]] = str(self.dicts[v(1)].get(self.key(a[2]), ""))
        else:
            super().dict_op(n, a, v, loc, neg)

    def state(self):
        return deepcopy((self.slots, self.names, self.gear, self.gmod, self.stats, self.inv,
                         self.levels, self.classes, self.stacks, self.xp, self.files))

    def transfer(self, data, err=0, n=3):
        self.files["pctfshared"+str(n)] = data
        before = self.state()
        self.run("pctf_x_import", n)
        assert (self.regs[0], self.regs[3]) == (int(not err), err), (n, self.regs, err)
        if err:
            assert self.state() == before
        assert all(d is None for d in self.dicts.values())


def read(i):
    return json.loads((BACKUP / ("pctfshared"+(str(i) if i else "")+".json")).read_text("utf-8-sig"))


def prepare():
    DST.mkdir(exist_ok=True, parents=True)
    for name in ("scripts.txt", "item_kinds1.txt", "quick_strings.txt"):
        file = DST / name
        assert not file.is_symlink() and (not file.exists() or file.stat().st_nlink == 1)
        shutil.copyfile(BASE/name, file)
    print(M.apply(DST), flush=True)
    return DST


def regression(dst):
    src, result = [C.read_lines(p/"scripts.txt") for p in (BASE, dst)]
    assert int(result[1]) == int(src[1])+1 == 1686
    assert result[-2] == "pctf_x_preflight -1"
    changed = {src[i-1] for i in range(2, len(src)) if src[i] != result[i]}
    if dst.resolve() != DST.resolve():
        changed.discard("omcs_xc_close -1")  # tested separately by transfer
    assert changed == {"pctf_x_export -1", "pctf_x_import -1", "pctf_initialize -1"}
    vm = VM(BASE)
    vm.run("pctf_reset")
    original = read(3)
    vm.files["pctfshared1"] = read(1)
    vm.run("pctf_x_import", 1)
    assert vm.regs[0] == 1 and vm.slot(C.S_ERRORS) == 0
    for t, detached in enumerate([2, 1, 0, 0, 0, 0]):
        vm.run("pctf_g_check", t)
        assert vm.regs[2] == detached and vm.regs[1] == int(t == 5)
    vm.files["pctfshared3"] = dict(original, i3="21", i4702="271")
    vm.run("pctf_x_import", 3)
    assert vm.regs[0] == 1 and vm.slot(C.S_TREES) == 21 and vm.slot(C.S_ERRORS) > 0
    print("legacy reproduced: corruption committed, detached 2+1, empty tree 6", flush=True)

    vm = VM(dst)
    vm.run("pctf_reset")
    vm.slots[C.X_FILE] = 1
    vm.files["pctfshared1"] = read(1)
    vm.run("pctf_initialize")
    assert vm.slot(C.X_DONE) == 2 and vm.slot(C.S_TREES) == C.TREES
    assert vm.slot(C.X_OFF) == 0 and vm.slot(C.X_FILE) == 1 and vm.slot(C.S_ERRORS) == 0
    vm.run("wse_game_saved")
    assert vm.files == {"pctfshared1": read(1)}
    long_name = "붉은 불사조 군단 북방 원정대의 선봉 중갑 근위 기사"
    vm.stats[T.POOL, "p", 6] = 589
    vm.transfer(dict(original, n0=long_name))
    assert vm.slot(C.X_DONE) == 2 and vm.stats[T.POOL, "p", 6] == 589
    assert vm.names[T.POOL] == vm.names[T.HOLDERS] == long_name
    vm.run("pctf_x_export", 4)
    assert vm.regs[0] == 1 and vm.files["pctfshared4"]["n0"] == long_name
    assert vm.slot(C.X_DONE) == 2
    vm.transfer(original, n=1)
    assert vm.slot(C.X_DONE) == 1
    vm.files["pctfindex"] = {"f1": long_name, "f3": "삼", "f4": "사"}
    vm.names[vm.scripts["pctf_x_new"][1][2] & ((1 << 56)-1)] = long_name
    before = vm.state()
    vm.run("pctf_x_new")
    assert vm.regs[0] == -4 and vm.regs[1] == 1 and vm.state() == before
    print("auto protection, manual recovery, legacy sparse a/f, Korean and duplicate names OK", flush=True)
    vm.transfer({}, 1)
    vm.transfer(original, 1, 30)
    vm.transfer(original, 1, -1)
    vm.transfer(read(1), 3)
    for reason, case in [
        (1, dict(version="6")), (1, dict(pool="270x")), (1, dict(magic="")),
        (2, dict(i3="21")), (2, dict(i3="0")), (2, dict(i101="0")),
        (2, dict(i104="2")), (2, dict(i106="not-an-integer")),
        (2, dict(i106="1")), (2, dict(i106="2835")), (2, dict(i106="4317")),
        (2, dict(i106=str(1191+43*65536))), (2, dict(i106=str(65536))),
        (2, dict(i106=str(1191+29*65536))),  # modifier exists but not for this item
        (2, dict(i110="542")), (2, dict(i15540="63")), (2, dict(i16080="10")),
        (2, dict(i9500="1", i9501="41")), (2, dict(i15000="100001")),
        (3, dict(i4702="271")), (3, dict(i4703="2")), (3, dict(i4600="0")),
        (3, dict(i4707="9")), (3, dict(i4700="3")),
        (3, dict(i4702="0", i4707="0")),  # detached
        (3, dict(i4710="5")),             # duplicate child
        (3, dict(i4727="2", i4707="2")),  # reachable 2 -> 5 -> 2
        (4, dict(n0="")), (4, dict(t0="")), (4, dict(a0="1000")),
        (4, dict(a10="16")), (4, dict(f0="-1"))]:
        try:
            vm.transfer(dict(original, **case), reason)
        except AssertionError:
            print("case", case, flush=True)
            raise
    vm.transfer({k:v for k,v in original.items() if k != "a15"}, 4)
    vm.run("pctf_p_save", 0, 0)
    assert vm.regs[0] == C.P_OK
    vm.run("pctf_x_export", 8)
    assert vm.regs[0] == 1
    preset = vm.files["pctfshared8"]
    vm.transfer(dict(preset, i9503="1"), 3)
    vm.transfer(dict(preset, i9513="542"), 2)
    vm.transfer(dict(preset, i106=str(1191+17*65536)))
    assert vm.gmod[T.POOL, 0] == 17
    vm.transfer(dict(original, i4716="5", i4725="2"))  # merge 2 and 3 into 5
    for slot, value in [(4727, 2), (4707, 2)]:
        vm.slots[slot] = value
    before = deepcopy(vm.files)
    vm.run("pctf_x_export", 1)
    assert not vm.regs[0] and vm.files == before and vm.regs[3] == 3
    vm.slots[4727] = 0
    vm.slots[4707] = 1
    vm.slots[4702] = vm.slots[4707] = 0
    vm.run("pctf_x_export", 1)
    assert not vm.regs[0] and vm.files == before
    vm.slots[4702], vm.slots[4707] = 2, 1
    vm.slots[110] = 542  # body armour in head slot
    vm.run("pctf_x_export", 1)
    assert not vm.regs[0] and vm.files == before
    print("range, slot, graph, cycle, merge, import failure snapshots and export preservation OK", flush=True)
    for i in range(30):
        vm.dicts[1] = read(i)
        vm.run("pctf_x_preflight", 1)
        assert vm.regs[3] == (3 if i == 1 else 0), i
    print("backup 30: 29 accepted, 1 safely rejected (file 1)", flush=True)


if __name__ == "__main__":
    regression(Path(sys.argv[1]) if len(sys.argv) > 1 else prepare())
