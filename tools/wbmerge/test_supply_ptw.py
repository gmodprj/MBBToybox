"""Replay the assembled Pendor options, casualty guards and both wage paths."""
from pathlib import Path
import json
import re
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import pf_hooks as H
import pf_settings as PF
import wbfmt as W
import test_ptw_tweaks as T

BASE = HERE.parents[1] / "build/supply/base"
SETTINGS = json.loads((HERE/"tweaks.json").read_text("utf8"))["settings"]
OP = H.pi.OPC
MASK = (1 << 56)-1


class Table:
    def __init__(self, dst):
        self.m = H.Module(dst, W.load_names(dst))
        self.n = self.m.N
        self.p = W.read_lines(dst/"presentations.txt")
        self.q = [x.split(" ", 1)[1].replace("_", " ").removeprefix("{!}")
                  for x in (dst/"quick_strings.txt").read_text("utf8").splitlines()[1:] if x]

    def script(self, name):
        return self.m.scripts()[name][2]

    def screen(self, name, trig=-60):
        a = next(i for i, s in enumerate(self.p) if s.startswith("prsnt_"+name+" "))
        t = next(s.split() for s in self.p[a+1:a+4] if float(s.split()[0]) == trig)
        ops, stop = W.parse_block(t, 1)
        assert stop == len(t)
        return ops

    def sym(self, ops):
        return [H.sym(o, self.n, self.m.kinds) for o in ops]

    def run(self, body, v, world, *, parties=0, agents=0):
        # test_ptw_tweaks.mini has no party/agent enumerator. Enumerate fixed
        # fixture ids instead, preserving the original loop body and nested try.
        ext = {OP["try_for_parties"]: parties, OP["try_for_agents"]: agents}
        rows = [(OP["try_for_range"], [a[0], 0, ext[c]]) if c in ext else (c, a)
                for c, a in body]
        return T.mini(rows, v, self.n["var"], world)


def ui(t):
    vals, overlays = {}, {}
    target, code, seq = 0, 0, 0
    btn = 0
    x = y = 0
    edit = ""
    opened = []
    keys = {"ptw_reset", "ptw_validate"}

    def world(n, a, val, put):
        nonlocal x, y, seq
        def text(s):
            if s >> 56 == 22:
                return re.sub(r"\{reg(\d+)\}", lambda m:str(vals["reg"+m[1]]), t.q[s & MASK])
            return ""
        if n in ("presentation_set_duration", "set_fixed_point_multiplier", "str_clear",
                 "overlay_set_alpha", "overlay_set_color", "overlay_set_area_size", "set_container_overlay"):
            return
        if n.startswith("create_"):
            seq += 1
            put(a[0], seq)
            overlays[seq] = dict(kind=n, text=text(a[1]) if len(a) > 1 else "")
        elif n == "position_set_x":
            x = val(a[1])
        elif n == "position_set_y":
            y = val(a[1])
        elif n == "overlay_set_position":
            overlays[val(a[0])]["xy"] = (x, y)
        elif n == "overlay_set_size":
            overlays[val(a[0])]["size"] = (x, y)
        elif n == "overlay_set_val":
            overlays[val(a[0])]["value"] = val(a[1])
        elif n == "overlay_set_text":
            overlays[val(a[0])]["text"] = text(a[1])
        elif n == "store_trigger_param_1":
            put(a[0], btn)
        elif n == "store_trigger_param_2":
            put(a[0], code)
        elif n == "start_presentation":
            opened.append(val(a[0]))
        elif n == "key_clicked":
            return val(a[0]) == 1
        elif n == "str_is_integer":
            return re.fullmatch("-?[0-9]+", edit) is not None
        elif n == "str_to_num":
            put(a[0], int(edit))
        elif n == "call_script":
            name = t.n["script"][val(a[0])]
            assert name in keys
            T.run_ops(t.script(name), vals, t.n["var"])
        else:
            raise AssertionError((n, a))

    def action(page, trigger, button=None, value=0, txt=""):
        nonlocal btn, code, edit, seq
        if trigger == -60:
            overlays.clear()
            seq = 0
        btn, code, edit = vals[button] if button else 0, value, txt
        opened.clear()
        assert t.run(t.screen(page, trigger), vals, world)
        return list(opened)

    pf, pt = "pf_settings", "ptw_settings"
    action(pf, -60)
    toggle = [s.split()[1:] for s in t.sym(t.screen(pf)) if s.startswith("overlay_set_val pf_ui_cb_")]
    assert len(toggle) == 31 and "선택 0 / 31" in overlays[vals["pf_ui_open"]]["text"]
    for i, (button, setting) in enumerate(toggle, 1):
        action(pf, -62, button, 1)
        assert vals[setting] == 1 and f"선택 {i} / 31" in overlays[vals["pf_ui_open"]]["text"]
    for button, setting in toggle:
        action(pf, -62, button, 0)
        assert vals[setting] == 0
    assert action(pf, -62, "pf_ui_done") == action(pf, -61) == [55]
    hints = [ov for ov in overlays.values() if ov.get("xy", (0,))[0] in (534, 441)]
    assert len(hints) == 31
    for ov in hints:
        assert PF.text_w(ov["text"], ov["size"][0]) + ov["xy"][0] < 760

    def current():
        return [vals["ptw_"+s["key"]] for s in SETTINGS]

    defaults = [s["default"] for s in SETTINGS]
    for s in SETTINGS:
        vals["ptw_"+s["key"]] = 0
    T.run_ops(t.script("ptw_validate"), vals, t.n["var"])
    assert current() == defaults
    action(pt, -60)
    inline = "store_sub ptw_ui_open reg20 1" in t.sym(t.screen(pt))
    assert overlays[vals["ptw_ui_open"]]["xy"] == ((841, 2016) if inline else (500, 22))
    assert action(pt, -62, "ptw_ui_wage_pct", txt="40001") == []
    assert vals["ptw_wage_pct"] == 40000
    action(pt, -62, "ptw_ui_wage_pct", txt="abc")
    assert vals["ptw_wage_pct"] == 40000
    action(pt, -62, "ptw_ui_wage_pct", txt="0")
    assert vals["ptw_wage_pct"] == 1
    if inline:
        from test_campaign_ptw import check_inline
        check_inline(action, vals, overlays, current, defaults)
    else:
        assert action(pt, -62, "ptw_ui_reset") == [81]
        action(pt, -60)
        assert action(pt, -61) == [81] and vals["ptw_wage_pct"] == 1
        action(pt, -60)
        action(pt, -62, "ptw_ui_reset")
        action(pt, -60)
        assert action(pt, -62, "ptw_ui_reset") == [81] and current() == defaults
    for key in ("min", "max", "default", "custom"):
        for s in SETTINGS:
            v = s[key] if key != "custom" else min(s["max"], max(s["min"], 50))
            vals["ptw_"+s["key"]] = v
        vals["ptw_acc_food_use_pct"] = 71
        action(pt, -60)
        snap = current()
        rows = {}
        ordered = [s for cat in dict.fromkeys(s["cat"] for s in SETTINGS) for s in SETTINGS if s["cat"] == cat]
        if inline:
            for i, s in enumerate(ordered):
                raw, result = [overlays[vals["ptw_ui_open"]+2*i+j] for j in (0, 1)]
                y = raw["xy"][1]
                assert raw["xy"] == (841, y) and result["xy"] == (892, y)
                assert y not in rows
                rows[y] = {340: vals["ptw_"+s["key"]], 430: raw["text"], 525: result["text"]}
        else:
            assert action(pt, -62, "ptw_ui_open") == [81]
            assert vals["ptw_ui_open"] == -2
            action(pt, -60)
            for ov in overlays.values():
                if ov["kind"] != "create_text_overlay" or ov.get("size") != (750, 750):
                    continue
                ox, oy = ov["xy"]
                assert ox not in rows.setdefault(oy, {})
                rows[oy][ox] = ov["text"]
            assert len(rows) == 45 and all(len(cols) == 6 for cols in rows.values())
        for oy, setting in zip(sorted(rows, reverse=True), ordered):
            row = rows[oy]
            k = setting["key"]
            v, raw, final = (int(row[c]) for c in (340, 430, 525))
            assert v == vals["ptw_"+k]
            if k.startswith("build_time_"):
                expected = (raw*v+99)//100
            elif k in ("player_xp_pct", "hero_xp_pct", "troop_xp_pct", "prof_pct", "battle_xp_pct", "train_xp_pct"):
                expected = raw + int(raw*(v-100)/100)
            elif setting["kind"] == "pct" or k == "garrison_wage_pct":
                expected = raw*v//100
            elif setting["kind"] == "val":
                expected = v
            else:
                expected = raw+v
                if k in ("party_size_add", "prisoner_limit_add"):
                    expected = max(int(k == "party_size_add"), expected)
                if k == "morale_add":
                    expected = min(99, max(0, expected))
            assert final == expected, (key, k, row, expected)
        assert current() == snap and vals["ptw_acc_food_use_pct"] == 71
        if inline:
            assert action(pt, -61) == [55]
        elif key == "max":
            assert action(pt, -61) == [81]
        else:
            assert action(pt, -62, "ptw_ui_done") == [81]
    action(pt, -60)
    assert action(pt, -62, "ptw_ui_done") == [55]
    assert action(pt, -61) == [55]
    print("UI: 31 off/on/off, 45 x 4 samples, old zero, text bounds, reset, cancel, Esc OK")


def wage(t, original):
    screen = t.screen("budget_report")
    s = t.sym(screen)
    a = s.index("try_for_parties :l11", s.index("try_for_parties :l11")+1)
    b = s.index("val_add :l24 :l60")+1
    cash = s.index("val_mul :l24 -1")
    pay = s.index("eq g_apply_budget_report_to_gold 1", cash)
    budget = screen[a:b]+[[OP["end_try"], []]]+screen[cash:cash+9]+screen[pay:pay+9]
    # One stack in each party. 0 main, 1 and 2 player, 3 spouse, 4 extra
    # party under player slot 161. No other budget lines in the fixture.
    values = (75901, 301, 303, 405, 25)
    gold = 0
    troop_count = len(values)
    v = {}

    def world(n, args, val, put):
        nonlocal gold, v
        a = [val(x) for x in args]
        if n == "troop_get_slot":
            put(args[0], {30: 9, 161: 4}.get(a[-1], 0))
        elif n == "troop_get_type":
            put(args[0], 0)
        elif n == "troop_slot_eq":
            return a == [9, 2, 2]
        elif n in ("party_slot_eq", "party_slot_ge"):
            party, slot, num = a
            got = {0: (3 if 1 <= party <= 3 else 0), 7: (9 if party == 3 else 0)}.get(slot, 0)
            return got == num if n == "party_slot_eq" else got >= num
        elif n == "party_is_active":
            return a[0] == 4
        elif n == "party_get_num_companion_stacks":
            put(args[0], 1)
        elif n == "party_stack_get_troop_id":
            put(args[0], a[1]+20)
        elif n == "party_stack_get_size":
            put(args[0], 1)
        elif n == "call_script":
            callee = t.n["script"][a[0]]
            if callee == "calculate_player_faction_wage":
                local = {k:x for k,x in v.items() if not k.startswith("l")}
                saved, v = v, local
                assert t.run(t.script(callee), local, world, parties=troop_count)
                v = saved
                v["reg0"] = local["reg0"]
            else:
                assert callee == "game_get_troop_wage"
                v["reg0"] = values[a[2]]
        elif n == "troop_set_slot":
            assert a[1] == 14365
        elif n == "set_trigger_result":
            v["result"] = a[0]
        elif n == "troop_remove_gold":
            gold -= a[1]
        elif n == "troop_add_gold":
            gold += a[1]
        else:
            raise AssertionError((n, a))

    cases = 0
    for pct in (0, 1, 50, 100, 150, 40000):
        for gp in (0, 50, 150, 40000):
            amount = 75901 if gp == 40000 else 301
            values = (75901, amount, 303, 405, 25)
            for paid in (0, 1, 7, 14):
                base = dict(ptw_wage_pct=pct, ptw_garrison_wage_pct=gp, g_cur_week_half_daily_wage_payments=paid)
                v = base.copy()
                assert t.run(t.script("game_get_total_wage"), v, world, parties=troop_count)
                shown = v["result"]
                gold = 100000000
                v = dict(base, l8=1, l9=9, l24=0, l68=gold, g_apply_budget_report_to_gold=1)
                assert t.run(budget, v, world, parties=troop_count)
                charged = 100000000-gold
                want = min(75901, 2000000000//(pct or 100))*(pct or 100)//100*(14-paid)//14
                want += amount*(gp or 50)//100 + 303*(gp or 50)//100 + 405//4 + 25*120//100
                if original and gp == 40000:
                    if (pct, paid) == (0, 0):
                        assert charged == -12392040 and want == 30557632
                    continue
                assert charged == want, (pct, gp, paid, charged, want)
                if original and (pct,gp,paid) == (150,150,7):
                    assert shown != charged
                    print("Z1 before", shown, "vs charged", charged)
                if not original:
                    assert shown == charged, (pct, gp, paid, shown, charged)
                cases += 1
    if not original:
        print("Z1: budget wage sum, weekly deduction and callback agree", cases)





def lance(t):
    code = t.script("pf_lance_broke")
    assert not any("set_trigger_result" in s for s in t.sym(code))
    spear = t.n["itm"].index("itm_boar_spear")
    decoy = t.n["trp"].index("trp_rtc_decoy")

    def world(n, args, val, put):
        nonlocal rolled
        a = [val(x) for x in args]
        if n.startswith("store_trigger_param_"):
            put(args[0], (victim, rider, 49 if case == "light" else 50)[int(n[-1])-1])
        elif n == "agent_is_active":
            assert a[0] >= 0
            return a[0] != 99
        elif n == "agent_is_alive":
            return a[0] < 3 and case != "dead"+str(a[0]) and not (case == "late" and rolled)
        elif n == "agent_is_human":
            return a[0] != 2
        elif n == "agent_get_horse":
            put(args[0], -1 if case=="foot" else 2)
        elif n == "agent_get_rider":
            put(args[0], 9 if case=="wrong" else 1)
        elif n == "agent_get_troop_id":
            assert 0 <= a[1] < 5
            put(args[0], decoy if case=="dummy"+str(a[1]) else 99)
        elif n == "agent_get_wielded_item":
            put(args[0], -1 if rolled and case=="drop" else spear)
        elif n == "item_has_property":
            return False
        elif n == "store_random_in_range":
            rolled = True
            put(args[0], 50 if case=="lucky" else 0)
        elif n in ("agent_get_position", "agent_play_sound", "particle_system_burst"):
            assert rolled
        elif n in ("agent_unequip_item","agent_set_wielded_item","agent_equip_item"):
            assert a[0] == rider
            effects.append(n)
        elif n == "agent_get_item_slot":
            put(args[0], -1 if case in ("corpse","dummy3") else 100)
        elif n == "item_get_type":
            put(args[0], 2)
        elif n == "get_distance_between_positions":
            put(args[0], 1200)
        elif n == "store_faction_of_troop":
            put(args[0], 0)
        else:
            raise AssertionError((n, a))

    cases = ("off","bad_victim","bad_rider","inactive","self","dead0","dead1","dead2","wrong",
             "foot","dummy0","dummy1","late","drop","light","lucky","normal","corpse","dummy3")
    for case in cases:
        rolled = False
        effects = []
        victim = -1 if case == "bad_victim" else 0
        rider = {"bad_rider":-1, "self":0, "inactive":99}.get(case, 1)
        assert t.run(code, {"pf_g_lance_broke":int(case != "off")}, world, agents=5)
        expected = ["agent_unequip_item","agent_set_wielded_item"] if case == "normal" else []
        if case in ("corpse","dummy3"):
            expected = ["agent_unequip_item","agent_equip_item","agent_set_wielded_item"]
        assert expected == effects, (case, effects)
    for mission in ("mst_lead_charge","mst_village_attack_bandits"):
        triggers = [t.sym(a+b) for _,(a,b) in t.m.mission_triggers(mission)]
        assert ["!eq pf_g_lance_broke 0", "call_script pf_lance_broke"] in triggers
        assert ["!eq pf_g_shooter_ai 0", "eq sai_off_lock 1","eq sai_off_keep 1",
                "eq sai_off_volley 1","call_script pf_shooter_ai"] in triggers
    print("Lance:", len(cases), "cases, two SAI mission gates OK")


def sale(t):
    market = t.sym(t.script("pf_auto_sell_all"))
    assert sum(s.startswith("or:eq :l9 trp_npc_") for s in market) == 10
    assert "call_script pf_auto_sell :l9 :l0 23" in market
    gems = [t.n["itm"].index(s) for s in ("itm_qualis","itm_qualis_pouch")]

    def world(n, args, val, put):
        nonlocal gold
        a = [val(x) for x in args]
        if n in ("store_script_param_1","store_script_param_2","store_script_param"):
            put(args[0], {"store_script_param_1":1,"store_script_param_2":2,"store_script_param":23}[n])
        elif n == "store_free_inventory_capacity":
            put(args[0], capacity)
        elif n == "troop_sort_inventory":
            pass
        elif n == "troop_get_inventory_capacity":
            put(args[0], len(slots))
        elif n == "troop_get_inventory_slot":
            put(args[0], slots[a[2]])
        elif n == "troop_get_inventory_slot_modifier":
            put(args[0], 0)
        elif n == "item_get_type":
            assert a[1] not in gems
            put(args[0], 2)
        elif n == "call_script":
            v["reg0"] = 10000 if t.n["script"][a[0]] == "pf_get_item_value_with_imod_plus" else 100
        elif n == "store_troop_gold":
            put(args[0], gold)
        elif n == "troop_add_item":
            assert a[1] == 100
        elif n == "troop_set_inventory_slot":
            slots[a[1]] = a[2]
        elif n == "troop_remove_gold":
            gold -= a[1]
        elif n == "troop_add_gold":
            v["got"] += a[1]
        else:
            raise AssertionError((n, a))
    for capacity, gold in [(0,500), (2,99), (1,100)]:
        slots = [100]*10 + gems + [100]
        v = {"got":0}
        assert t.run(t.script("pf_auto_sell"), v, world)
        assert slots[:12] == [100]*10+gems
        assert (slots[12], v["got"]) == ((-1,100) if capacity == 1 else (100,0))
    print("Market: 10 companions, equipment and both gem items, capacity and gold gates OK")


def existing(t):
    stacks = [(i, i*100, i*9) for i in range(5)]
    def world(n, args, val, put):
        a = [val(x) for x in args]
        if n == "party_get_num_companion_stacks":
            put(args[0], len(stacks))
        elif n == "party_stack_get_troop_id":
            put(args[0], stacks[a[2]][0])
        elif n == "troop_is_hero":
            return a[0] in (0,2)
        elif n in ("troop_is_guarantee_horse", "troop_is_guarantee_ranged"):
            return False
        elif n == "store_character_level":
            put(args[0], a[1])
        elif n == "party_switch_stacks":
            _, i, j = a
            stacks[i], stacks[j] = stacks[j], stacks[i]
        else:
            raise AssertionError((n, a))
    ops, = [r[3] for r in t.m.menus()["menu_camp_army"][5] if r[0]=="mno_pf_sort_party"]
    assert t.run(ops, {}, world)
    assert stacks == [(i,i*100,i*9) for i in (0,4,2,3,1)]
    food = []
    for hour, ops in t.m.simple():
        if float(hour) != 168:
            continue
        s = t.sym(ops)
        if "val_add :l1 ptw_acc_food_use_pct" in s:
            i = s.index("val_add :l1 ptw_acc_food_use_pct")
            food = ops[i-4:i+6]
    v = {"ptw_food_use_pct":50}
    for result, carry in [(0,50),(1,0)]:
        v["l1"] = 1
        assert t.run(food, v, world)
        assert (v["l1"],v["ptw_acc_food_use_pct"]) == (result,carry)
    v = dict(ptw_battle_flag=1, ptw_battle_xp_pct=40000, ptw_train_xp_pct=50, ptw_troop_xp_pct=200)
    for result in (40000,100):
        assert t.run(t.script("ptw_tick")[:15], v, world)
        assert v["l18"] == result and v["ptw_battle_flag"] == 0
    print("Sort, food carry, battle to training XP and cap OK")


if __name__ == "__main__":
    target = Path(sys.argv[1]) if len(sys.argv) > 1 else BASE.parent/"ptw"
    before, after = Table(BASE), Table(target)
    for key in ("script", "prsnt", "qstr", "var"):
        assert before.n[key] == after.n[key][:len(before.n[key])]
    assert before.q == after.q[:len(before.q)]
    wage(before, True)
    wage(after, False)
    ui(after)
    lance(after)
    sale(after)
    existing(after)
