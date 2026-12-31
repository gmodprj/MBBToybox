"""국가와 이관 3단계 DPL. 현행 조립 사본 전용, docs/campaign/dpl.md."""
from pathlib import Path

import pf_hooks as H
import wbfmt as W
from dfes_dsl import iff, loop, tri, PSF
from dpl_treaty import war

ROOT = Path(__file__).resolve().parents[2] / "build" / "campaign"
STORE = "trp_dpl_store"
RULER = [f"faction_slot_eq {PSF} 21 0", f"faction_slot_eq {PSF} 11 trp_player"]
AUTHORITY = "qstr_dpl_cam_authority"


def _replace(a, old, new, count=1):
    hit = [i for i, s in enumerate(a) if s == old[0] and a[i:i+len(old)] == old]
    if len(hit) != count:
        raise ValueError(f"외교 기준 연산 불일치 {old} {len(hit)} / {count}")
    for i in reversed(hit):
        a[i:i+len(old)] = new


def _realm(f):
    # dfes_fall은 중립 복귀 시 21도 0으로 만든다. 현재 국가 표식이 반드시 필요하다.
    return [f"is_between {f} {PSF} fac_tx_0035", f"faction_slot_eq {f} 21 0",
            f"or:is_between {f} {PSF} fac_kingdoms_end", f"faction_slot_eq {f} 300 1"]


def _enemy(f):
    return [f"!eq {f} {PSF}", *_realm(f)]


def _p4(a, fields):
    for field in fields:
        old = [f"or:eq {field} fac_inquisition", f"eq {field} fac_heretics"]
        _replace(a, old, [f"or:is_between {field} fac_tx_0007 fac_tx_0020",
                          f"or:is_between {field} fac_tx_0029 fac_tx_0035", *old])


def _rules(a):
    # 기존 원정대 둘만 공격한다. 96~104는 이관 국가가 아니다.
    old = ["call_script diplomacy_start_war_between_kingdoms fac_melitine fac_heretics 1",
           "end_try", "end_try", "end_try"]
    extra = []
    for actor in ("fac_barclay", "fac_melitine"):
        extra += iff(f"faction_slot_eq {actor} 300 1", f"faction_slot_eq {actor} 21 0",
                     *loop(":l20", "fac_tx_0007", "fac_tx_0035",
                           "!is_between :l20 fac_tx_0020 fac_tx_0029",
                           "faction_slot_eq :l20 300 1", "faction_slot_eq :l20 21 0",
                           f"store_relation :l1 {actor} :l20", "gt :l1 -30", *war(actor, ":l20")))
    _replace(a, old, [*old[:2], *extra, *old[2:]])


def _pool(a):
    old = ["eq :l26 -1", "!troop_slot_eq :l25 2 2"]
    _replace(a, old, [*old, "store_faction_of_troop :l27 :l25", "eq :l27 :l4"])
    old = ["eq :l16 1", "assign :l11 :l12"]
    _replace(a, old, [old[0], "store_faction_of_troop :l27 :l14", "eq :l27 fac_commoners",
                      "!troop_slot_ge :l14 8 1", "call_script tx_free_leader :l14", "eq reg0 1", old[1]])


def _release(a):
    old = ["troop_slot_eq :l25 2 2", "call_script dfes_dismiss :l25 1"]
    _replace(a, old, [old[0], "store_faction_of_troop :l26 :l25", "eq :l26 :l8", old[1]])


def _leader(p, t):
    return [f"party_get_num_companion_stacks :l40 {p}", "gt :l40 0",
            f"party_stack_get_troop_id :l40 {p} 0", f"eq :l40 {t}"]


def _mine(p, t):
    return [*RULER, f"troop_slot_eq {t} 2 2", f"!troop_slot_ge {t} 8 1",
            f"store_faction_of_troop :l40 {t}", f"eq :l40 {PSF}",
            f"store_faction_of_party :l40 {p}", f"eq :l40 {PSF}"]


def _clear(p):
    return [f"party_set_slot {p} {slot} 0" for slot in (903, 904, 905)]


def _order(a):
    old = ["troop_get_slot :l2 :l0 10", "try_begin", "gt :l2 0", "party_is_active :l2"]
    _replace(a, old, ["try_begin", "is_between :l0 1 trp_tx32_rel", "is_between :l1 0 4",
                      old[0], *old[2:], *_mine(":l2", ":l0"), *_leader(":l2", ":l0")])
    # 거점 없는 복귀·순찰은 기존 명령과 시간을 건드리지 않는다.
    write = ["party_set_slot :l2 903 :l1", "store_current_hours :l3", "val_add :l3 72",
             "party_set_slot :l2 905 :l3"]
    _replace(a, write, [])
    old = ["try_for_range :l7 p_town_1 p_village_1"]
    _replace(a, old, [*old, "ge :l1 2", "party_is_active :l7"])
    old = ["party_set_slot :l2 904 :l4"]
    _replace(a, old, ["or:is_between :l1 0 2", "gt :l4 0",
                      *tri(["eq :l1 0", *_clear(":l2")], [*write, *old])])


def _ai(a):
    # 원래 AI 결정이 :l1/:l2에 보존돼 있다. 타인이 지휘하는 부대의 명령은 지우지 않는다.
    start = a.index("party_get_slot :l5 :l3 905")
    end = a.index("assign reg0 :l1")
    a[start:end] = [
        *_leader(":l3", ":l0"), "party_get_slot :l5 :l3 905", "store_current_hours :l6",
        *tri(["!ge :l6 :l5", *_mine(":l3", ":l0"),
              *tri(["eq :l4 1", "assign :l1 11", "assign :l2 p_main_party"],
                   ["is_between :l4 2 4", "party_get_slot :l7 :l3 904",
                    "is_between :l7 p_town_1 p_village_1", "party_is_active :l7",
                    "store_faction_of_party :l8 :l7", f"eq :l8 {PSF}",
                    "assign :l1 7", *iff("eq :l4 3", "assign :l1 4"), "assign :l2 :l7"],
                   _clear(":l3"))], _clear(":l3")), "end_try"]


def _lords(a):
    old = ["troop_get_slot :l3 :l1 10", "gt :l3 0", "party_is_active :l3"]
    _replace(a, old, [*old, *_mine(":l3", ":l1"), *_leader(":l3", ":l1")], 2)
    _replace(a, ["store_add :l11 :l6 260"], ["store_add :l11 :l6 282"])
    _pager(a, 400, 466)
    for i in range(4):
        _button(a, f"o{i}", 180, (660, 850)[i % 2], 190, (646, 846)[i % 2])


def _button(a, key, width, x, new_width, new_x):
    def row(w, cx):
        return [f"create_game_button_overlay reg20 qstr_dpl_{key}",
                f"position_set_x 1 {w}", "position_set_y 1 36", "overlay_set_size reg20 1",
                f"position_set_x 1 {cx}"]
    _replace(a, row(width, x), row(new_width, new_x))


def _pager(a, left, right):
    # x 360 미만은 엔진 알림, 500은 왼쪽 판의 오른쪽 끝이다.
    _button(a, "b_prev", 60, left, 68, 394)
    _button(a, "b_next", 60, right, 68, 466)


def _main(a):
    _pager(a, 398, 462)
    _button(a, "b_g1", 130, 740, 140, 722)
    _button(a, "b_g5", 130, 880, 140, 872)
    text = ["create_text_overlay reg20 qstr_dpl_d_noking 0", "position_set_x 1 530",
            "position_set_y 1 290", "overlay_set_position reg20 1",
            "position_set_x 1 800", "position_set_y 1 800"]
    _replace(a, text, [f"create_text_overlay reg20 {AUTHORITY} 0", *text[1:4],
                       "position_set_x 1 850", "position_set_y 1 850"])


def _actions(a):
    old = ["troop_slot_eq trp_dpl_store 490 :l61", "faction_slot_eq :l61 21 0",
           "store_relation :l3 fac_player_supporters_faction :l61"]
    _replace(a, old, [old[0], *_enemy(":l61"), old[2]])
    for i in range(1, 5):
        old = [f"call_script dpl_send :l61 {i} 0 -1 -1"]
        _replace(a, old, iff("troop_slot_eq trp_dpl_store 490 :l61", *old))


def _send(a):
    # 한 번에 한 사절. 이미 전쟁/강화가 바뀌었다면 파견하지 않는다.
    a[5:] = iff(*RULER, *_enemy(":l0"), f"!troop_slot_ge {STORE} 0 1",
                "is_between :l1 1 6", f"call_script dpl_status {PSF} :l0",
                "assign :l7 0", *iff("eq :l1 5", "eq reg0 5", "assign :l7 1"),
                *iff("!eq :l1 5", "gt :l1 reg0", "assign :l7 1"), "eq :l7 1", *a[5:])


def _envoy(a):
    old = ["call_script dpl_ruler", "try_begin", "or:eq reg0 0", "!faction_slot_eq :l2 21 0"]
    _replace(a, old, ["assign :l20 0", *iff(*RULER, *_enemy(":l2"), "assign :l20 1"),
                      "try_begin", "eq :l20 0"])


def _accept(a):
    a[6:] = ["assign reg0 -1000", "assign reg1 0", *iff(*RULER, *_enemy(":l0"), *a[6:])]


def _gift(a):
    # 대화와 외교 화면에서 금액·수신 자격이 다르다. 성공한 원문만 nfr_gift에 도달한다.
    a[3:] = iff("is_between :l0 1 trp_tx32_rel", "troop_is_hero :l0",
                "store_faction_of_troop :l30 :l0", "assign :l31 0",
                *tri(["is_presentation_active prsnt_dpl", *_realm(":l30"),
                      "faction_slot_eq :l30 11 :l0", "troop_slot_eq trp_dpl_store 20 :l30",
                      "or:eq :l1 1000", "eq :l1 5000", "assign :l31 1"],
                     ["!is_presentation_active prsnt_dpl", "eq :l0 g_talk_troop",
                      "store_relation :l32 :l30 fac_player_faction", "ge :l32 0",
                      "or:eq :l1 1000", "eq :l1 3000", "assign :l31 1"]),
                "eq :l31 1", *a[3:])


def _donate(a):
    a[1:] = iff("eq :l0 current_town", "is_between :l0 p_town_1 p_salt_mine", "party_is_active :l0",
                "store_faction_of_party :l30 :l0", "store_relation :l31 :l30 fac_player_faction",
                "ge :l31 0", "assign :l32 0",
                *tri(["is_between :l0 p_town_1 p_castle_1", "party_slot_eq :l0 0 3", "assign :l32 1"],
                     ["is_between :l0 p_village_1 p_salt_mine", "party_slot_eq :l0 35 0",
                      "!party_slot_ge :l0 39 1", "assign :l32 1"]), "eq :l32 1", *a[1:])


def _offer(tokens, mod):
    """대기열에 남은 예전 질문은 새 제안과 단계를 건드리지 않고 닫는다."""
    f, kind = "g_notification_menu_var1", "g_notification_menu_var2"
    match = [f"troop_slot_eq {STORE} 10 {f}", f"troop_slot_eq {STORE} 11 {kind}"]
    valid = [*RULER, *_enemy(f), f"is_between {kind} 1 5", "store_current_day :l31",
             f"troop_get_slot :l32 {STORE} 12", "val_sub :l31 :l32", "is_between :l31 0 3",
             f"call_script dpl_nopeace {PSF} {f}", "eq reg0 0"]
    for key, step in (("yes", 0), ("no", 0), ("ok", 1), ("back", 1)):
        option = "mno_dpl_offer_" + key
        _, j = W.parse_block(tokens, tokens.index(option)+1)
        ops, end = W.parse_block(tokens, j+1)
        body = [H.sym(op, mod.N, mod.kinds) for op in ops]
        if body[0] != f"troop_set_slot {STORE} 13 {1 if key == 'yes' else 0}":
            raise ValueError(option)
        guard = [*match, f"troop_slot_eq {STORE} 13 {step}"]
        if key in ("yes", "ok"):
            guard += valid
        new = tri([*guard, *body], [*iff(*match, f"troop_set_slot {STORE} 13 0",
                                         f"troop_set_slot {STORE} 10 0"), "change_screen_return"])
        tokens[j+1:end] = W.block_tokens(H.assemble(new, mod, option))


CHANGES = {
    "dpl_prio": lambda a: _p4(a, [":l1"]),
    "dpl_nopeace": lambda a: _p4(a, [":l1", ":l0"]),
    "dpl_rules": _rules, "dpl_pool_day": _pool, "dpl_release": _release,
    "dpl_order": _order, "dpl_order_ai": _ai, "dpl_send": _send, "dpl_envoy": _envoy,
    "dpl_accept": _accept, "dpl_gift": _gift, "dpl_donate": _donate,
    "prsnt_dpl_lords": _lords, "prsnt_dpl": _actions,
}


def apply(dst):
    dst = Path(dst).absolute()
    files = [dst / f"{name}.txt" for name in ("scripts", "presentations", "menus", "quick_strings")]
    if (ROOT not in dst.parents or dst == ROOT / "base" or dst.resolve() != dst or
            any(p.is_symlink() or p.is_junction() or p.stat().st_nlink != 1 for p in files)):
        raise ValueError("build/campaign 아래의 별도 조립 사본만 허용합니다.")
    mod = H.Module(dst, W.load_names(dst))
    scripts, screens, menus, quick = map(W.read_lines, files)
    if not (quick[-1] == "" and int(quick[0]) == len(quick)-2 == len(mod.N["qstr"])) or AUTHORITY in mod.N["qstr"]:
        raise ValueError("외교 문자열 수 불일치 또는 중복 적용")
    original = quick[1 + mod.N["qstr"].index("qstr_dpl_d_noking")].split(" ", 1)[1]
    note = "조약_제안과_선전포고는^자기_나라의_국왕만_할_수_있습니다."
    if original != note.replace("^", "_").encode().decode(W.ENC).translate(W._PROTECT):
        raise ValueError("외교 안내 원문 불일치")
    quick.insert(-1, AUTHORITY + " " + note.encode().decode(W.ENC))
    mod.N["qstr"].append(AUTHORITY)
    quick[0] = str(len(mod.N["qstr"]))
    for name, edit in (*CHANGES.items(), ("prsnt_dpl", _main)):
        screen = name.startswith("prsnt_")
        rows = screens if screen else scripts
        i, = [j for j, r in enumerate(rows) if r.startswith(name + " ")]
        i += 3 if edit is _actions else 1
        t = rows[i].split()
        ops, end = W.parse_block(t, int(screen))
        if end != len(t):
            raise ValueError(name)
        a = [H.sym(op, mod.N, mod.kinds) for op in ops]
        before = dict(zip(a, ops))
        edit(a)
        # 메시 번호와 문자 인덱스 등 기존 피연산자를 원문 그대로 보존한다.
        out = [before[x] if x in before else H.assemble([x], mod, name)[0] for x in a]
        rows[i] = (t[0] if screen else "") + " " + " ".join(W.block_tokens(out)) + " "
    i, = [j+1 for j, r in enumerate(menus) if r.startswith("menu_dpl_offer ")]
    t = menus[i].split()
    _offer(t, mod)
    menus[i] = " " + " ".join(t)
    for p, rows in zip(files, (scripts, screens, menus, quick)):
        W.write_lines(p, rows)
    return {"changed": [*CHANGES, "menu_dpl_offer"], "strings": 1}
