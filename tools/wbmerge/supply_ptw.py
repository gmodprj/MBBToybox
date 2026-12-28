"""Pandol and Pendor Tweaks postprocessing for the post-PCTF Complete build."""
from pathlib import Path
import json
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
BASE = ROOT / "build/supply/base"
sys.path.insert(0, str(HERE))
import pf_hooks as H
import pf_settings as PF
import wbfmt as W

FILES = ("scripts.txt", "presentations.txt", "quick_strings.txt")
SETTINGS = json.loads((HERE/"tweaks.json").read_text("utf8"))["settings"]
HINTS = {
    "inventory_sort": "야영 / 장비와 물자",
    "auto_prisoners": "전투 뒤 구출과 포획",
    "kill_count": "전투 / 병사 포함",
    "military_report": "군사와 식량 보고",
    "patrol_alert": "순찰 알림 줄이기",
    "battle_minimap": "전투 중",
    "horses_fade_out": "전투 / 주인 없는 말",
    "blood_inc": "전투 / 강인함 기술",
    "horse_speed": "전투 / 말 부상",
    "fall_damage": "전투 / 낙마",
    "lance_break": "기수와 말 생존 시",
    "shooter_ai": "병사 AI 우선",
    "lancer_shield_ai": "전투 중",
    "weapon_exchange": "원거리 무기 고정 우선",
    "encumbrance": "전투 / 장비 무게",
    "centers_sort": "3시간마다",
    "lord_convert_prisoners": "영주 / 3일마다",
    "lord_garrison": "영주 / 3일마다",
    "lord_sell_prisoners": "영주 / 3일마다",
    "faction_restoration": "멸망 뒤 3일 주기",
    "enemy_land_slow": "세계 지도",
    "prisoner_escape": "3일마다",
    "village_assistance": "마을 행동",
    "village_recruit": "모병 갱신 3일 주기",
    "faction_relations": "야영 / 외교와 세력",
    "party_sort": "야영 / 영웅 자리 유지",
    "auto_sell": "시장 / 동료 가방",
    "disarmament": "약 5일마다",
    "lord_title": "플레이어 왕국",
    "weapon_sets": "동료 대화와 전투 전",
    "family_support": "배우자 / 매주",
}


def require(condition, note):
    if not condition:
        raise ValueError(note)


def display(q, x, y, size=780, align=0, color=0x292016):
    return [f"create_text_overlay reg20 {q} {align}",
            f"position_set_x 1 {size}", f"position_set_y 1 {size}", "overlay_set_size reg20 1",
            f"position_set_x 1 {x}", f"position_set_y 1 {y}", "overlay_set_position reg20 1",
            f"overlay_set_color reg20 {color}"]


def button(target, q):
    return [f"create_game_button_overlay {target} {q}", "position_set_x 1 188", "position_set_y 1 41",
            f"overlay_set_size {target} 1", "position_set_x 1 500", "position_set_y 1 22",
            f"overlay_set_position {target} 1"]


def sample(s):
    """A single independent example, with zero initial carry. Never advance an accumulator."""
    k = s["key"]
    base, mode = 101, "버림"
    calc = ["store_mul reg4 reg2 reg3", "val_div reg4 100"]
    if s["kind"] == "val" and k != "garrison_wage_pct":
        base, mode, calc = s["default"], "설정값", ["assign reg4 reg2"]
        if k in ("stronghold_rebuild_days", "fief_penalty_max"):
            mode = "상한"
    elif s["kind"] == "add":
        base = {"morale_add": 50, "attr_points_add": 1, "skill_points_add": 1,
                "weapon_points_add": 15, "fief_limit_add": 10}.get(k, 101)
        mode, calc = "가감", ["store_add reg4 reg2 reg3"]
        if k == "party_size_add":
            calc += ["val_max reg4 1"]
            mode = "최소 1"
        elif k == "prisoner_limit_add":
            calc += ["val_max reg4 0"]
            mode = "최소 0"
        elif k == "morale_add":
            calc += ["val_clamp reg4 0 100"]
            mode = "범위 제한"
    elif k.startswith("build_time_"):
        calc.insert(1, "val_add reg4 99")
        mode = "올림"
    elif k in ("player_xp_pct", "hero_xp_pct", "troop_xp_pct", "prof_pct", "battle_xp_pct", "train_xp_pct"):
        # Hourly correction scales the difference, truncating towards zero.
        calc = ["store_sub reg4 reg2 100", "val_mul reg4 reg3", "val_div reg4 100", "val_add reg4 reg3"]
        mode = "차이 누적" if k == "prof_pct" else "차이 버림"
    elif k == "wage_pct":
        mode = "기납 차감 전"
    elif k == "relation_pct":
        mode = "증감만 누적"
        base = 1
    elif any(h.get("carry") for h in s["hooks"]):
        mode = "잔량 누적"
    return mode, [f"assign reg2 ptw_{k}", "try_begin", "eq reg2 0", f"assign reg2 {s['default']}",
                  "end_try", f"assign reg3 {base}", *calc]


def preview(q):
    rows = []
    cols = (12, 340, 430, 525, 555, 685)
    for j, title in enumerate(("항목", "설정값", "기준", "결과", "처리", "적용 시점")):
        rows += display(q("column_"+str(j), title), cols[j], 34*len(SETTINGS)+10, 820,
                        8 if 1 <= j <= 3 else 0, 0x600000)
    names = {"wage_pct": "본대 주급 합계 %", "party_renown_div": "부대 1명당 필요 명성",
             "fief_limit_add": "감액 기준 가감", "garrison_wage_pct": "직할 주둔군 임금 %",
             "player_xp_pct": "플레이어 경험치 %", "hero_xp_pct": "동료 경험치 %",
             "troop_xp_pct": "병사 경험치 %", "battle_xp_pct": "전투 경험치 %",
             "train_xp_pct": "전투 외 경험치 %"}
    order = sorted(SETTINGS, key=lambda s: list(dict.fromkeys(t['cat'] for t in SETTINGS)).index(s['cat']))
    for i, s in enumerate(order):
        k = s["key"]
        label = names.get(k, s["name"].split("(")[0].strip())
        mode, calc = sample(s)
        when = s["apply"].replace("다음 날, 진행 중 포함", "다음 날 / 진행 중도")
        if k == "train_xp_pct":
            when = "전투 없는 시간"
        if k == "battle_xp_pct":
            when = "전투 뒤 첫 시간"
        text = [label, "{reg2}", "{reg3}", "{reg4}", mode, when]
        rows += calc
        for j, val in enumerate(text):
            require(PF.text_w(val, 750) <= (236, 80, 80, 80, 123, 195)[j], (k, val, "wide"))
            rows += display(q("row_"+str(i)+"_"+str(j), val), cols[j], 34*(len(order)-i-1)+10,
                            750, 8 if 1 <= j <= 3 else 0, 0x154728 if j == 3 else 0x292016)
    return rows


def apply(dst):
    dst = Path(dst).absolute()
    for f in FILES:
        path = dst/f
        require(ROOT/"build" in path.resolve().parents and dst != BASE and path.resolve() == path
                and path.stat().st_nlink == 1 and "modules" not in [s.lower() for s in path.parts]
                and not any(a.is_symlink() or a.is_junction() for a in [path, *path.parents]), path)
    module = H.Module(dst, W.load_names(dst))
    names = module.N
    require(names["prsnt"][80:82] == ["prsnt_pf_settings", "prsnt_ptw_settings"]
            and names["var"][1774] == "pf_var_layout_v2" and len(SETTINGS) == 45, "Complete layout")
    scripts, screens, strings = [W.read_lines(dst/f) for f in FILES]
    require("qstr_supply_ptw_count" not in names["qstr"], "already patched")
    require(int(strings[0]) == len(names["qstr"]), "quick string count")
    additions = {}

    def q(key, text):
        if text not in additions:
            require(PF.font_ok(text), (key, text, "font"))
            label = "qstr_supply_ptw_"+key
            require(label not in names["qstr"], label)
            names["qstr"].append(label)
            additions[text] = label
        return additions[text]

    def asm(*lines):
        return H.assemble(lines, module, "supply_ptw")

    def sym(body):
        return [H.sym(o, names, module.kinds) for o in body]

    def read(name, trig=None):
        if trig is None:
            i = scripts.index(name+" -1")+1
            row = scripts[i]
        else:
            i = next(i for i, s in enumerate(screens) if s.startswith(name+" "))
            i = next(j for j in range(i+1, i+int(screens[i].split()[3])+1)
                     if float(screens[j].split()[0]) == trig)
            row = screens[i]
        ops, n = W.parse_block(row.split(), int(trig is not None))
        require(n == len(row.split()), name)
        return i, ops

    def write(line, body, script=False):
        target = scripts if script else screens
        prefix = "" if script else target[line].split()[0]+" "
        target[line] = prefix+" "+" ".join(W.block_tokens(body))+" "

    # Prevent 32-bit overflow before division at high garrison percentages.
    # Reuse l61..l63 after the per-stack loop, before the next party.
    budget_line, budget = read("prsnt_budget_report", -60)
    b = sym(budget)
    start = b.index("val_mul :l60 ptw_garrison_wage_pct")
    require(b[start+1:start+4] == ["val_div :l60 50", "end_try", "val_div :l60 2"], "garrison ratio")
    budget[start:start+4] = asm(
        "store_div :l61 :l60 100", "store_mul :l62 :l61 100", "val_sub :l60 :l62",
        "val_mul :l60 ptw_garrison_wage_pct", "val_div :l60 100",
        "store_div :l63 2000000000 ptw_garrison_wage_pct",
        "try_begin", "gt :l61 :l63", "assign :l60 2000000000",
        "else_try_begin", "val_mul :l61 ptw_garrison_wage_pct", "val_add :l60 :l61",
        "val_min :l60 2000000000", "end_try", "else_try_begin", "val_div :l60 2", "end_try")
    write(budget_line, budget)

    # Z1: mirror weekly sum of wage lines without debt, taxes or transfers.
    b = sym(budget)
    start = b.index("assign :l8 0")
    spouse_end = b.index("try_for_parties :l11", start)
    parties = b.index("try_for_parties :l11", spouse_end+1)
    final = b.index("val_mul :l60 -1", parties)
    require(b[final+1] == "val_add :l24 :l60" and b[parties+1] == "assign :l12 0"
            and "eq :l11 p_main_party" in b[parties:final]
            and "val_mul :l60 ptw_wage_pct" in b[parties:final], "wage formula")
    formula = budget[start:spouse_end] + budget[parties:final]
    require(not any(s.startswith(("create_", "troop_set_", "party_set_", "troop_remove_", "troop_add_"))
                    for s in sym(formula)), "side effects in budget")
    line, wage = read("game_get_total_wage")
    w = sym(wage)
    a = w.index("call_script calculate_player_faction_wage")
    require(w[a+1] == "troop_set_slot trp_pctf_data_0 14365 0" and w[-1] == "set_trigger_result reg0",
            "PCTF wage guard")
    write(line, wage[:a]+asm("assign :l24 0")+formula+
          asm("val_add :l24 :l60", "end_try", "assign reg0 :l24")+[wage[a+1], wage[-1]], True)

    # Hit callbacks may arrive after a dismount or death. Never set the damage
    # result here. Agent 0 is valid, and the victim can be a horse.
    line, lance = read("pf_lance_broke")
    l = sym(lance)
    require(l[3:7] == ["agent_get_position 0 :l0", "agent_get_troop_id :l3 :l1",
                       "agent_get_horse :l4 :l1", "gt :l4 -1"], "lance signature")
    check = ["ge :l0 0", "agent_is_active :l0", "agent_is_alive :l0",
             "ge :l1 0", "!eq :l0 :l1", "agent_is_active :l1", "agent_is_alive :l1",
             "agent_is_human :l1", "agent_get_troop_id :l3 :l1", "!eq :l3 trp_rtc_decoy",
             "try_begin", "agent_is_human :l0", "agent_get_troop_id :l19 :l0",
             "else_try_begin", "assign :l19 -1", "end_try", "!eq :l19 trp_rtc_decoy",
             "agent_get_horse :l4 :l1", "ge :l4 0", "agent_is_active :l4",
             "agent_is_alive :l4", "!agent_is_human :l4", "agent_get_rider :l19 :l4", "eq :l19 :l1"]
    at = l.index("agent_unequip_item :l1 :l5")
    rebuilt = lance[:3]+asm("try_begin", "!eq pf_g_lance_broke 0", *check)+lance[7:at]
    rebuilt += asm(*check, "agent_get_wielded_item :l19 :l1 0", "eq :l19 :l5", "agent_get_position 0 :l0")
    for cmd, text in zip(lance[at:], l[at:]):
        rebuilt.append(cmd)
        if text in ("try_for_agents :l12", "try_for_range :l9 0 4"):
            rebuilt += asm("eq :l8 1")
        elif text == "try_for_agents :l12 0 0":
            raise ValueError("unrecognized lance fallback")
        elif text == "agent_is_human :l12":
            rebuilt += asm("agent_get_troop_id :l20 :l12", "!eq :l20 trp_rtc_decoy")
        elif text in ("agent_set_wielded_item :l1 :l14", "agent_set_wielded_item :l1 :l18"):
            rebuilt += asm("assign :l8 0")
    write(line, rebuilt+asm("end_try"), True)

    line, seller = read("pf_auto_sell")
    j = sym(seller).index("gt :l6 -1")+1
    seller[j:j] = asm("!eq :l6 itm_qualis", "!eq :l6 itm_qualis_pouch")
    write(line, seller, True)
    line, market = read("pf_auto_sell_all")
    a = sym(market).index("call_script pf_auto_sell :l9 :l0")
    market[a:a+1] = asm("gt :l0 0", "call_script pf_auto_sell :l9 :l0 23")
    write(line, market, True)


    # PF page. Reuse the parent button id while this exclusive child page
    # is open. The parent recreates both entry ids on load.
    pf = "prsnt_pf_settings"
    line, load = read(pf, -60)
    item = sym(load)
    first = item.index("create_text_overlay reg1 qstr_pf_note 16")
    last = item.index("str_clear 0", first)
    note = q("count", "선택 {reg6} / 31    처음에는 모두 꺼짐    체크한 항목은 바로 변경됩니다.")
    count = ["assign reg6 0"]
    hints = []
    for key, hint in HINTS.items():
        i = item.index("create_text_overlay reg1 qstr_pf_"+key+" 8")
        value, = [s.split()[-1] for s in item if s.startswith("overlay_set_val pf_ui_cb_"+key+" ")]
        count += ["try_begin", f"!eq {value} 0", "val_add reg6 1", "end_try"]
        y = int(item[i+5].split()[-1])
        require(item[i+5].startswith("position_set_y 0 ") and PF.text_w(hint, 745) < 218, key)
        hints += display(q("hint_"+key, hint), 534, y+2, 745, color=0x233852)
    at = item.index("set_container_overlay -1")
    require(len(HINTS) == 31 and at > last, "toggle layout")
    load[at:at] = asm(*hints)
    pf_head = [s.replace("reg1", "pf_ui_open").replace("qstr_pf_note", note) for s in item[first:last]]
    load[first:last] = asm(*count, *pf_head)
    write(line, load)
    line, click = read(pf, -62)
    j = sym(click).index("eq :l0 pf_ui_done")-1
    click[j:j] = asm(*count, f"overlay_set_text pf_ui_open {note}")
    write(line, click)

    # PTW 81. Parent id doubles as preview entry. -1 belongs to the original
    # reset dialog. -2 is a read-only view, with its own click and Esc arms.
    ptw = "prsnt_ptw_settings"
    line, load = read(ptw, -60)
    item = sym(load)
    header = item.index("create_text_overlay reg1 qstr_ptw_title 16")
    frame = item.index("else_try_begin")+1
    scroll = item.index("str_clear 0", header)
    content = item.index("set_container_overlay reg1", scroll)+1
    rows = preview(q)
    title = q("title", "Pendor Tweaks 계산 예시")
    expl = q("example", "항목별 예시입니다. 이전 잔량은 0, 함께 쓰는 다른 배율은 100%로 계산합니다.")
    details = q("details", "전투 뒤 첫 시간에는 훈련도 전투 배율을 씁니다. 대상별 배율과 곱한 상한은 40000%입니다.")
    back = q("edit", "설정으로")
    page = [*asm("try_begin", "eq ptw_ui_open -2"), *load[frame:header],
            *asm(*display(title, 500, 690, 1000, 16), *display(expl, 500, 660, 800, 16)),
            *load[scroll:content],
            *asm(*rows, "set_container_overlay -1", *display(details, 500, 75, 780, 16),
                 *button("ptw_ui_done", back), "else_try_begin")]
    edit = q("note", "입력한 값은 항목별 시점에 적용됩니다. 계산 예시에서 기준과 결과를 비교할 수 있습니다.")
    wage_word = q("wage", "본대 주급 합계 % (기본 100, 1~40000, 주간 정산)")
    for old, new in (("qstr_ptw_note", edit), ("qstr_ptw_wage_pct", wage_word)):
        index, = [i for i, s in enumerate(item) if " "+old+" " in s]
        load[index:index+1] = asm(item[index].replace(old, new))
    require(item[-1] == "end_try", "reset layout")
    load[-1:-1] = asm(*button("ptw_ui_open", q("preview", "계산 예시")))
    write(line, load[:2]+page+load[2:]+asm("end_try"))

    leave = ["assign ptw_ui_open 0", "start_presentation prsnt_ptw_settings"]
    line, click = read(ptw, -62)
    require(sym(click)[:2] == ["store_trigger_param_1 :l0", "store_trigger_param_2 :l1"], "click signature")
    write(line, click[:2]+asm("try_begin", "eq ptw_ui_open -2", "try_begin",
                             "eq :l0 ptw_ui_done", *leave, "end_try", "else_try_begin",
                             "ge ptw_ui_open 0", "eq :l0 ptw_ui_open",
                             "assign ptw_ui_open -2", "start_presentation prsnt_ptw_settings",
                             "else_try_begin")+click[2:]+asm("end_try"))
    line, esc = read(ptw, -61)
    write(line, asm("try_begin", "eq ptw_ui_open -2", "try_begin", "key_clicked 1", *leave,
                    "end_try", "else_try_begin")+esc+asm("end_try"))

    strings[0] = str(len(names["qstr"]))
    n = len(strings)
    while n and not strings[n-1].strip():
        n -= 1
    strings[n:n] = [key+" "+PF.txt("{!}"+text) for text, key in additions.items()]
    for name, data in zip(FILES, (scripts, screens, strings)):
        W.write_lines(dst/name, data)
    return {"quick_strings": len(additions), "settings": len(SETTINGS), "toggles": len(HINTS),
            "scripts": ["game_get_total_wage", "pf_lance_broke", "pf_auto_sell", "pf_auto_sell_all"],
            "presentations": [80, 81, names["prsnt"].index("prsnt_budget_report")]}
