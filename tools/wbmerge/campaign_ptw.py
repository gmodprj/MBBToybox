"""Keep examples and reset confirmation in the original PTW settings list."""
from pathlib import Path

import pf_hooks as H
import wbfmt as W
from supply_ptw import ROOT, SETTINGS, display, require, sample


def apply(dst):
    path = Path(dst).absolute() / "presentations.txt"
    require(ROOT/"build" in path.resolve().parents and path.resolve() == path
            and path.parent != ROOT/"build/campaign/base" and path.stat().st_nlink == 1
            and not any(p.is_symlink() or p.is_junction() for p in path.parents), path)
    module = H.Module(path.parent, W.load_names(path.parent))
    lines = W.read_lines(path)
    require(module.N["prsnt"][81] == "prsnt_ptw_settings", "PTW position")
    a = next(i for i, row in enumerate(lines) if row.startswith("prsnt_ptw_settings "))
    triggers = {int(float(lines[i].split()[0])): i for i in range(a+1, a+4)}

    def read(trig):
        tokens = lines[triggers[trig]].split()
        ops, end = W.parse_block(tokens, 1)
        require(end == len(tokens), trig)
        return [H.sym(op, module.N, module.kinds) for op in ops]

    def write(trig, ops):
        i = triggers[trig]
        compiled = H.assemble(ops, module, "campaign_ptw")
        lines[i] = lines[i].split()[0]+"  "+" ".join(W.block_tokens(compiled))+" "

    old, events = read(-60), read(-62)
    require("eq ptw_ui_open -2" in old and len(SETTINGS) == 45, "supply PTW expected")
    labels = [s.split()[2] for s in old if s.startswith("create_text_overlay reg20 ")][8:-1]
    require(len(labels) == 45*6, "example columns")
    start = old.index("else_try_begin", old.index("eq ptw_ui_open -1"))+1
    end = old.index("set_container_overlay -1", start)
    load = old[:2] + old[start:end]
    note = load.index("create_text_overlay reg1 qstr_supply_ptw_note 16")
    load[note+4] = "position_set_x 0 365"
    load[note+7:note+7] = [
        *display("qstr_supply_ptw_column_1", 795, 660, 780, 16, 0x600000),
        *display("qstr_supply_ptw_column_2", 891, 660, 780, 8, 0x600000),
        *display("qstr_supply_ptw_column_3", 942, 660, 780, 8, 0x600000)]
    begin = events.index("eq :l0 ptw_ui_party_size_add")-1
    edits = events[begin:events.index("assign ptw_ui_open -1")-2]
    order = sorted(SETTINGS, key=lambda s: list(dict.fromkeys(t["cat"] for t in SETTINGS)).index(s["cat"]))
    # Consecutive text overlays in pairs: base and result.
    # The first ID doubles as the reset flag. No new saved globals.
    refresh = []
    status = 2*len(order)
    for i, setting in enumerate(order):
        k = setting["key"]
        button = "ptw_ui_"+k
        at, = [j for j, op in enumerate(load) if op.startswith("create_") and op.split()[1] == button]
        y = int(load[at-2].split()[-1])
        require(load[at-2].startswith("position_set_y 0 ") and load[at-1] == "overlay_set_position reg1 0", k)
        calc = sample(setting)[1]
        name, _, base, result, mode, when = labels[6*i:6*i+6]
        require(base == labels[2] and result == labels[3], k)
        load += calc + display(base, 841, y, 740, 8) + display(result, 892, y, 740, 8, 0x154728)
        if not i:
            load += ["store_sub ptw_ui_open reg20 1"]
        update = calc + [f"store_add :l3 ptw_ui_open {2*i+1}", f"overlay_set_text :l3 {result}"]
        feedback = []
        for j, text in enumerate((name, mode, when)):
            feedback += [f"store_add :l3 ptw_ui_open {status+j}", f"overlay_set_text :l3 {text}"]
        if not i:
            initial = feedback
        j = edits.index("eq :l0 "+button)
        if load[at].startswith("create_simple"):
            j = edits.index("overlay_set_text "+button+" str_reg1", j)
            refresh += ["assign reg1 ptw_"+k, "overlay_set_text "+button+" str_reg1"]
        else:
            j = edits.index("assign ptw_"+k+" :l1", j)
            refresh += [f"overlay_set_val {button} ptw_{k}"]
        require(edits[j+1] == "end_try", k)
        edits[j+1:j+1] = update + feedback
        refresh += update

    load += ["set_container_overlay -1", *display(labels[0], 610, 172, 760, 8),
             *display(labels[4], 675, 172, 760, 16), *display(labels[5], 752, 172, 760),
             *display("qstr_supply_ptw_example", 500, 78, 780, 16),
             *display("qstr_supply_ptw_details", 672, 126, 735, 16),
             *old[end+1:old.index("create_game_button_overlay ptw_ui_open qstr_supply_ptw_preview")]]
    def prompt(pending):
        q, yes, no = (("qstr_ptw_ask", "qstr_ptw_yes", "qstr_ptw_no") if pending else
                      ("qstr_supply_ptw_example", "qstr_ptw_reset", "str_done"))
        return [f"store_add :l3 ptw_ui_open {status+3}", f"overlay_set_text :l3 {q}",
                f"overlay_set_text ptw_ui_reset {yes}", f"overlay_set_text ptw_ui_done {no}"]

    negate = "val_mul ptw_ui_open -1"
    cancel = [negate, *prompt(False)]
    click = events[:2]+["try_begin", "eq :l0 ptw_ui_reset", "try_begin", "gt 0 ptw_ui_open",
                       *cancel, "call_script ptw_reset", *refresh, *initial,
                       "else_try_begin", *prompt(True), negate, "end_try",
                       "else_try_begin", "eq :l0 ptw_ui_done", "try_begin", "gt 0 ptw_ui_open",
                       *cancel, "else_try_begin", "call_script ptw_validate",
                       "start_presentation prsnt_mod_options", "end_try", "else_try_begin",
                       "try_begin", "gt 0 ptw_ui_open", *cancel, "end_try", *edits, "end_try"]
    esc = ["try_begin", "key_clicked 1", "try_begin", "gt 0 ptw_ui_open", *cancel,
           "else_try_begin", "start_presentation prsnt_mod_options", "end_try", "end_try"]
    write(-60, load)
    write(-62, click)
    write(-61, esc)
    W.write_lines(path, lines)
    return {"presentations": [81], "settings": len(order), "quick_strings": 0}
