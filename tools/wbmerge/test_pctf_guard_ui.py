"""UI-only VM tests. Optional argument is an already patched combined candidate."""
import re
from pathlib import Path
import shutil
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
import pctf_guard_ui as G
import test_order_ux_pctf as P

C, T, tag = G.C, P.T, G.tagged
SRC = Path(__file__).resolve().parents[2] / "build/order_ux/module"
DST = SRC.parents[1] / "complete_checks/ui"
SCREENS = ("main", "check", "settings", "presets")


class VM(P.ScreenVM):
    def __init__(self, dst):
        super().__init__(dst)
        self.response = None
        self.imports = []
        self.exports = []
        p = C.read_lines(dst/"presentations.txt")
        for name in SCREENS:
            i = next(i for i, line in enumerate(p) if line.startswith("prsnt_pctf_"+name+" "))
            def simulate(op):
                if op[0] == 4207:
                    assert op[1] == G.R(4)
                    return 1, self.substring+1, op[2]
                if op[0] == 4220:
                    return 1, self.substring, *op[1:]
                return op
            self.screens[name] = [[simulate(op) for op in G.decode(r)] for r in p[i+1:i+4]]
        self.ctx = G.context(dst)

    def run(self, name, *args):
        if name == "pctf_x_import" and self.response is not None:
            self.imports.append(args)
            self.regs[0], self.regs[3] = self.response
        elif name == "pctf_x_export":
            self.exports.append(args)
            self.regs[0] = 1
        elif name == "_length" and not self.strs.get(args[0]):
            self.regs[4] = 0
        else:
            super().run(name, *args)

    def view(self, name):
        self.shots += 1
        boxes = T.shot(self, self.screens[name][0], self.plane)
        for ix, (ov, kind, key, b) in enumerate(boxes):
            if not str(key).startswith("guard_"):
                continue
            x, r, y, t = b
            assert 0 <= x < r <= 1000 and 0 <= y < t <= 750 and T.zone_free(b), (name, key, b)
            for ov2, kind2, key2, (l, rr, bot, top) in boxes:
                if ov == ov2 or kind2 in ("plate", "rule"):
                    continue
                assert min(r, rr) <= max(x, l) or min(t, top) <= max(y, bot), (key, b, key2, (l,rr,bot,top))
        return [txt for key, _, txt in self.labels.values() if str(key).startswith("guard_")]

    def hit(self, name, slot, dest=None):
        if slot is not None:
            assert self.slot(slot) >= 0
        self.act(name, dest or name, self.slot(slot) if slot is not None else None)


def check(dst):
    chars = set(map(int, re.findall(r'code="(\d+)"', (SRC/"Data/font_data.xml").read_text("utf8"))))
    missing = {c for w in G.WORDS.values() for c in w if ord(c) > 127 and ord(c) not in chars}
    assert not missing, missing
    before, after = [C.read_lines(d/"presentations.txt") for d in (SRC, dst)]
    assert len(before) == len(after)
    for a, b in zip(before, after):
        if a.startswith("prsnt_"):
            name = a.split()[0]
        if a != b:
            assert a.startswith("-") and name in {"prsnt_pctf_"+k for k in SCREENS}
    q0, q1 = [C.read_lines(d/"quick_strings.txt") for d in (SRC, dst)]
    assert q0[1:-1] == q1[1:len(q0)-1]
    exercise(dst)


def exercise(dst):
    vm = VM(dst)
    long = "불사조기사단근위대와정예수호대" * 3
    vm.graph(12, {i:[i+1] for i in range(1,11)})
    vm.slots.update({C.ACTIVE_TREE:1, C.S_STATE:C.STATE_INVALID, C.S_ERRORS:1,
                     C.S_TREES:20, C.G_TREE_BASE+16:C.POOL+1})
    for j in range(20):
        vm.names[vm.ctx["tree_names"]+j] = long
    vm.names[T.POOL] = long
    assert any("트리 17" in s for s in vm.view("main"))
    vm.hit("main", C.UI_SCREEN_OV+C.S01_CHECK, "check")
    assert vm.slot(C.UI_T_PAGE) == 2
    assert any("17." in s and "손상 1" in s for s in vm.view("check"))
    vm.trigger = vm.slot(C.C_OV)
    vm.opened.clear()
    event = vm.screens["check"][1]
    vm.block(event, 0, len(event), {}, [])
    assert not vm.opened and "guard_repair" in vm.msgs
    vm.slots[C.UI_T_PAGE] = 0
    lines = vm.view("check")
    assert "12번 편집" in lines and any("미연결 1" in s for s in lines)
    short = long[:7]+"..."+long[-3:] if "abbr" in vm.qname.values() else long[:12]
    assert any(s.startswith("1. "+short+"   12종   시작 "+short+"   ") for s in lines), lines
    wide = G.WORDS["row"].format(reg1=20, s8="가"*12, reg2=270, s9="가"*12, reg3=270, reg4=9999)
    assert 60 + T.glyph_w(wide, 18, 8, 9)*.88 < 802
    vm.hit("check", C.C_OV, "editor")
    assert vm.slot(C.UI_E_NODE) == 12 and vm.slot(C.UI_E_PAGE) == 1
    assert vm.names[T.POOL] == long
    vm.slots[C.G_TREE_BASE+16] = 0
    assert any("장비" in s for s in vm.view("main"))
    vm.slots[C.S_STATE] = C.STATE_VALID
    vm.view("main")
    vm.slots.update({C.UI_P_SLOT:1, C.UI_P_TREE:0})
    for mode in [1,2]:
        vm.slots[C.UI_P_MODE] = mode
        assert any("슬롯 2" in s for s in vm.view("presets"))
        vm.hit("presets", None)
        assert vm.slot(C.UI_P_MODE) == 0

    index = {"f1": "단", "f29": long}
    vm.files = {"pctfindex": index.copy()}
    vm.slots.update({C.X_SEL:2, C.X_OFF:1, C.X_FILE:29, C.X_PENDING:30})
    for mode in range(1,7):
        for escape in (False, True):
            vm.slots.update({C.UI_SET_MODE:mode, C.X_PENDING:30})
            labels = vm.view("settings")
            if mode >= 2:
                assert any(("파일 30" if mode == 6 else "파일 2") in s for s in labels), labels
            if mode == 6:
                assert any("이미" in s for s in labels)
            assert vm.slot(C.SET_OV+C.K_SET_X_LIST) == -1
            vm.hit("settings", None if escape else C.SET_OV+C.K_SET_CANCEL)
            assert not vm.slot(C.UI_SET_MODE) and not vm.slot(C.X_PENDING)
            assert vm.files == {"pctfindex": index} and vm.slot(C.X_SEL) == 2 and not vm.imports

    for mode in (C.SET_M_SYNC, C.SET_M_LOAD):
        for code in (1,2,3,4,0):
            vm.slots.update({C.UI_SET_MODE:mode, C.X_OFF:1, C.X_FILE:29, C.X_DONE:2})
            vm.response = (int(not code), code)
            vm.view("settings")
            vm.hit("settings", C.SET_OV+C.K_SET_OK)
            assert vm.imports[-1] == (1,)
            if code:
                assert "guard_failed"+str(code) in vm.msgs, vm.msgs
            change = not code and mode == C.SET_M_SYNC
            assert vm.slot(C.X_DONE) == (1 if change else 2)
            assert (vm.slot(C.X_FILE), vm.slot(C.X_OFF)) == ((1,0) if change else (29,1))
    vm.slots[C.X_OFF] = 0
    assert any("자동 기록 중지" in s for s in vm.view("settings"))
    vm.slots[C.X_DONE] = 1
    assert any("자동 동기화 중" in s for s in vm.view("settings"))
    assert vm.files == {"pctfindex": index}
    for done, off in ((2,0), (1,0), (1,1)):
        for esc in (False, True):
            vm.view("main")
            vm.slots.update({C.X_DONE:done, C.X_OFF:off})
            vm.trigger = vm.slot(C.UI_SCREEN_OV+C.S01_CAMP)
            vm.clicked_keys = {1} if esc else set()
            vm.exports.clear()
            vm.menu = None
            event = vm.screens["main"][2 if esc else 1]
            vm.block(event, 0, len(event), {}, [])
            vm.calls += 1
            assert vm.closed and vm.menu is not None
            assert vm.exports == ([(29,)] if (done,off) == (1,0) else [])
    vm.slots.update({C.X_OFF:1, C.X_DONE:2, C.X_FILE:29})
    vm.view("settings")
    vm.strs[0] = long
    vm.trigger = vm.slot(C.SET_OV+C.K_SET_X_NAME)
    event = vm.screens["settings"][1]
    vm.block(event, 0, len(event), {}, [])
    vm.calls += 1
    vm.hit("settings", C.SET_OV+C.K_SET_X_NEW)
    assert vm.slot(C.X_PENDING) == 30 and vm.slot(C.X_SEL) == 2
    assert any("파일 30" in s for s in vm.view("settings"))
    vm.hit("settings", None)
    assert not vm.slot(C.X_PENDING) and vm.slot(C.X_SEL) == 2
    assert not vm.exports and vm.files == {"pctfindex":index}
    if "pctf_x_preflight" in vm.scripts:
        vm.response = None
        vm.slots[C.UI_SET_MODE] = C.SET_M_SYNC
        vm.view("settings")
        vm.hit("settings", C.SET_OV+C.K_SET_OK)
        assert vm.msgs[-1] == "guard_failed1"
        assert (vm.slot(C.X_FILE), vm.slot(C.X_OFF), vm.slot(C.X_DONE)) == (29,1,2)
        print("combined script: missing file rejected")
    print(vm.shots, "states", vm.calls, "actions", len(vm.imports), "import responses")


if __name__ == "__main__":
    if len(sys.argv) > 1:
        check(Path(sys.argv[1]))
    else:
        DST.mkdir(parents=True, exist_ok=True)
        for name in P.FILES:
            shutil.copyfile(SRC/name, DST/name)
        G.apply(DST)
        check(DST)
        try:
            G.apply(DST)
        except ValueError as ex:
            assert "already applied" in str(ex)
        else:
            raise AssertionError("double patch")
