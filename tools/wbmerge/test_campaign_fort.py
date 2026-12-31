"""OSO 101 실제 명령의 동명 파일과 선택 복귀. WSE 사전은 메모리에서만 만든다."""
from copy import deepcopy
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import campaign_fort as F
import test_supply_fort as T
import wbfmt as W


def verify(out):
    out = Path(out)
    s = F.se
    panel = s.PRSNT
    vm = T.BannerVM(out)
    T.P.setup(vm)
    load, hit = T.views(out, vm)
    rows = W.read_lines(out / "presentations.txt")
    i, = (i for i, row in enumerate(rows) if row.startswith(panel+" "))
    drawing = W.parse_block(rows[i+1].split(), 1)[0]
    highlight = T.P.TO.selected_ink(drawing)
    run = W.parse_block(rows[i+2].split(), 1)[0]
    event = W.parse_block(rows[i+3].split(), 1)[0]
    t, ui = vm.trp[s.S3], vm.trp[s.STORE]
    select, pending = (t, s.SEL_SLOT), (t, F.PENDING)
    vm.files = {}
    vm.tslots[select] = -1

    def click(slot):
        hit(panel, slot)

    def type_name(name):
        vm.ops(event, vm.tslots[ui, s.UI0+10], name)
        assert vm.pnames[t] == name

    def duplicate(current, dest, action):
        vm.tslots[select] = -1
        load(panel)
        if current >= 0:
            click(s.UI0+current)
            load(panel)
        before = deepcopy(vm.files)
        name = before["ososetindex"][f"f{dest}"]
        type_name(name)
        click(s.UI0+11)
        popup = load(panel)
        assert vm.tslots[select] == current and vm.tslots[pending] == dest+1
        assert f"공용 설정 {dest+1}번 · {name}^" in popup and "설정 파일 덮어쓰기" in popup
        assert not T.P.TO.overlaps(vm)
        if current >= 0 and current != dest:
            old = before["ososetindex"].get(f"f{current}", "(빈 자리)")
            assert f"목록에서 고른 자리 {current+1}번 · {old}" in popup
        else:
            assert "목록에서 고른 자리" not in popup
        assert vm.files == before and all(vm.tslots[ui, s.UI0+j] == -1 for j in range(16))
        vm.opened = []
        if action == "esc":
            vm.key = 1
            vm.ops(run)
            vm.key = -1
        else:
            if action == "stale":
                vm.files["ososetindex"][f"f{dest}"] = "변경됨"
                before = deepcopy(vm.files)
            click(s.CONFIRM_SLOTS[int(action == "cancel")])
        assert vm.opened == [panel] and vm.g("oso_confirm") == 0 and vm.tslots[pending] == 0
        expected = dest if action == "ok" else current
        assert vm.tslots[select] == expected and vm.pnames[t] == name
        if action == "ok":
            assert {k for k in before if vm.files[k] != before[k]} == {f"ososet{dest}"}
        else:
            assert vm.files == before
        lines = load(panel).splitlines()
        assert name in lines
        if expected >= 0:
            row = next(line for line in lines if line.startswith(f"{expected+1}. "))
            assert T.P.TO.text_color(vm, row) == [highlight]
        pointers = [vm.ovpos[k] for k, o in vm.overlays.items() if o[1] == ">"]
        assert pointers == ([(31, 540 - 37 * expected)] if expected >= 0 and highlight != s.ROW_SEL else [])

    for j in range(10):
        load(panel)
        type_name(f"방어 준비 {j+1}")
        click(s.UI0+11)
        assert vm.tslots[select] == j and vm.g("oso_confirm") == 0
        if j == 0:
            duplicate(9, 0, "esc")
    for current, dest in ((9, 0), (0, 9), (4, 4), (-1, 3)):
        for action in ("cancel", "esc"):
            duplicate(current, dest, action)
    vm.files["ososetindex"]["f6"] = vm.files["ososetindex"]["f2"]
    vm.s("oso_ch_free", 1)
    duplicate(7, 2, "ok")
    duplicate(3, 1, "stale")
    print("PASS 101 selection, typed name, empty row, Esc, cancel, first match, stale file")
    T.S.screen_tests(out, T.S.O.make_params(T.K.defaults()[0])[0])
    assert not T.S.fails, T.S.fails
    print("PASS direct overwrite, empty name, load, delete and navigation")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("assertions required")
    verify(sys.argv[1])
