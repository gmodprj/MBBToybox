"""Exercise confirmation, inline edits and examples against assembled PTW 81."""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from test_supply_ptw import SETTINGS, Table, ui


def check_inline(action, vals, overlays, current, defaults):
    pt = "ptw_settings"
    first = vals["ptw_ui_open"]
    reset, done = "ptw_ui_reset", "ptw_ui_done"
    ordered = [s for c in dict.fromkeys(s["cat"] for s in SETTINGS) for s in SETTINGS if s["cat"] == c]
    wage = next(i for i, s in enumerate(ordered) if s["key"] == "wage_pct")
    value = overlays[first + 2*wage+1]
    assert value["text"] == "1"
    original = current()
    for trigger, button in [(-61, None), (-62, done)]:
        assert not action(pt, -62, reset)
        assert vals["ptw_ui_open"] == -first and "기본값" in overlays[first+93]["text"]
        assert overlays[vals[done]]["text"] == "취소"
        assert not action(pt, trigger, button)
        assert vals["ptw_ui_open"] == first and current() == original
    assert not action(pt, -62, reset)
    assert not action(pt, -62, "ptw_ui_wage_pct", txt="40000")
    assert vals["ptw_ui_open"] == first and value["text"] == "40400"
    assert "주급" in overlays[first+90]["text"] and overlays[first+91]["text"] == "기납 차감 전"
    assert not action(pt, -62, reset) and not action(pt, -62, reset)
    assert current() == defaults and value["text"] == "101"
    before = [overlays[first + 2*i+1]["text"] for i in range(45)]
    changed = {}
    for i, s in enumerate(ordered):
        key = "ptw_ui_"+s["key"]
        x, y = overlays[vals[key]]["xy"]
        assert x == 700 and y - overlays[first+2*i]["xy"][1] in (0, 1)
        v = s["max"] if s["default"] != s["max"] else s["min"]
        assert not action(pt, -62, key, v, str(v))
        assert vals["ptw_"+s["key"]] == v
        assert overlays[first+90]["text"] and overlays[first+92]["text"]
        changed[i] = overlays[first + 2*i+1]["text"]
        assert all(overlays[first + 2*j+1]["text"] == text for j, text in changed.items())
        assert all(overlays[first + 2*j+1]["text"] == before[j] for j in range(i+1,45))
    # A fresh entry with the same values must yield exactly the 45 live results.
    assert not action(pt, -60)
    assert all(overlays[first + 2*i+1]["text"] == text for i, text in changed.items())
    assert not action(pt, -62, reset) and not action(pt, -62, reset)
    assert current() == defaults
    for setting in ordered:
        ov = overlays[vals["ptw_ui_"+setting["key"]]]
        if "value" in ov:
            assert ov["value"] == setting["default"]
    assert [overlays[first+2*i+1]["text"] for i in range(45)] == before
    print("PTW 81: 45 live controls, inline reset, Esc / cancel / edit while pending OK")


if __name__ == "__main__":
    table = Table(Path(sys.argv[1]))
    assert "store_sub ptw_ui_open reg20 1" in table.sym(table.screen("ptw_settings"))
    for trig in (-60, -61, -62):
        assert "start_presentation prsnt_ptw_settings" not in table.sym(table.screen("ptw_settings", trig))
    ui(table)
