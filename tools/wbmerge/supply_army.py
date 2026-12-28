"""완성판 OMCS 보충 정산과 군사 회의. docs/supply/army.md. 빌드 사본에 한 번만 적용."""
from pathlib import Path

import pf_hooks as H
import wbfmt as W

ROOT = Path(__file__).resolve().parents[2] / "build" / "supply"
S2 = "trp_omcs_store_2"
S3 = "trp_omcs_store_3"
REASONS = {0: "없음", 1: "유지비 부족", 9: "귀환 명령", 11: "보충", 12: "해산"}
TEXT = {
    "refused": "주둔군이 병력을 받지 못해 해산을 취소했습니다.",
    "selected": "{reg51}번 제안 선택 · 명령할 때 목표를 다시 확인합니다.",
    "summary": "최근 보충 {reg51}명 · {reg52}디나르 / 귀환 사유 {s51}",
    "empty": "보충 기록 없음 / 귀환 사유 {s51}",
    **{f"cause{k}": v for k, v in REASONS.items()},
}
PREFIX = "qstr_supply_army_"


def _fill(patch, preset):
    # party_add_members가 돌려준 인원만 합계, 예산 및 프리셋 귀족 풀에 반영한다.
    soldier, qty, price, cost = (20, 23, 24, 25) if preset else (27, 13, 36, 37)
    add = f"party_add_members :l9 :l{soldier} :l{qty}"
    mul = f"store_mul :l{cost} :l{qty} :l{price}"
    patch([add], [])
    patch([mul], [add, f"assign :l{qty} reg0", mul])
    result = ["assign reg0 :l3", "assign reg1 :l4", "assign reg2 :l5"]
    patch(result, ["try_begin", "eq :l3 1", "store_mul :l46 :l0 64", "val_add :l46 143",
                   f"troop_set_slot {S2} :l46 :l4", "val_add :l46 1",
                   f"troop_set_slot {S2} :l46 :l5", "val_add :l46 1",
                   f"troop_set_slot {S2} :l46 1", "end_try", *result])


def _move(patch, fit):
    # 원 소속 실인원으로 이미 상한을 정했다. 인수 0이면 원래 묶음을 해체하지 않는다.
    add = "party_add_members :l1 :l2 " + (":l9" if fit else ":l3")
    if fit:
        patch(["try_begin", "gt :l9 0", add, "end_try"], [])
    else:
        patch([add], [])
    hero = "!troop_is_hero :l2"
    patch([hero], [hero, "!eq :l0 :l1", "party_add_members :l1 :l2 :l3",
                   "assign :l3 reg0", "gt :l3 0"])


def _disband(patch):
    # 기존 oso_xfer_all은 원본부터 지운다. 해산은 전 병종의 인수가 확인돼야 원본을 정리한다.
    loyal = "call_script omcs_loyal :l0 8"
    patch([loyal], [
        "party_get_num_companion_stacks :l20 :l2", "assign :l21 -1", "assign :l22 0",
        "try_for_range :l23 1 :l20", "eq :l21 -1",
        "party_stack_get_troop_id :l24 :l2 :l23", "party_stack_get_size :l25 :l2 :l23",
        "assign :l22 0", "try_begin", "!troop_is_hero :l24",
        "party_add_members p_snake_stronghold :l24 :l25", "assign :l22 reg0", "end_try",
        "!eq :l22 :l25", "assign :l21 :l23", "end_try",
        "try_begin", "ge :l21 1",
        # 실패한 병종까지만 해당 묶음으로부터 실제 수락한 인원을 뺀다.
        "store_add :l26 :l21 1", "try_for_range :l23 1 :l26",
        "party_stack_get_troop_id :l24 :l2 :l23", "party_stack_get_size :l25 :l2 :l23",
        "try_begin", "eq :l23 :l21", "assign :l25 :l22", "end_try", "gt :l25 0",
        "call_script oso_wounded p_snake_stronghold :l24", "assign :l27 reg0",
        "party_remove_members p_snake_stronghold :l24 :l25",
        "call_script oso_wounded p_snake_stronghold :l24", "val_sub :l27 reg0",
        "gt :l27 0", "party_wound_members p_snake_stronghold :l24 :l27", "end_try",
        "call_script omcs_order_clear :l0", "assign :l1 0",
        f"display_message {PREFIX}refused 16732240", "end_try",
        # 실패했다면 기존 바깥 try에서 빠져나간다. 성공 시 역순으로 일반병을 정리한다.
        "eq :l21 -1", "try_for_range :l23 1 :l20", "store_sub :l26 :l20 :l23",
        "party_stack_get_troop_id :l24 :l2 :l26", "party_stack_get_size :l25 :l2 :l26",
        "party_stack_get_num_wounded :l27 :l2 :l26", "party_remove_members :l2 :l24 :l25",
        "gt :l27 0", "party_wound_members p_snake_stronghold :l24 :l27", "end_try", loyal])


def _council(patch):
    # 목록이 재생성될 때 같은 줄에 다른 임무가 나타날 수 있다.
    patch(["assign omcs_co_scan 1"], [
        "assign :l50 -1", "assign :l51 -1", "try_begin",
        f"troop_get_slot :l52 {S3} 2689", "is_between omcs_co_sel 0 :l52",
        "store_mul :l53 omcs_co_sel 4", "val_add :l53 2690",
        f"troop_get_slot :l50 {S3} :l53", "val_add :l53 1",
        f"troop_get_slot :l51 {S3} :l53", "end_try", "assign omcs_co_scan 1"])
    count = f"troop_set_slot {S3} 2689 :l2"
    patch([count], [count, "try_begin", "ge :l50 0", "is_between omcs_co_sel 0 :l2",
                    "store_mul :l53 omcs_co_sel 4", "val_add :l53 2690",
                    f"troop_slot_eq {S3} :l53 :l50", "val_add :l53 1",
                    f"troop_slot_eq {S3} :l53 :l51", "else_try_begin", "assign omcs_co_sel -1", "end_try"])


def _order(patch):
    # 공격 부대의 신원·적대 검사는 기존 명령에서 처리한다. 거점은 공성 판정과 동일하게 확인한다.
    anchor = ["try_begin", "!eq :l5 0", "assign :l4 3"]
    patch(anchor, ["try_begin", "eq :l9 1", "eq :l1 4", "store_faction_of_party :l10 :l2",
                   "!eq :l10 :l7", "store_relation :l11 :l7 :l10", "!ge :l11 0", "assign :l9 0",
                   "else_try_begin", "eq :l9 1", "is_between :l1 6 8", "assign :l9 0",
                   "is_between :l2 p_town_1 p_village_1", "store_faction_of_party :l10 :l2",
                   "!eq :l10 :l7", "store_relation :l11 :l7 :l10", "!ge :l11 0",
                   "call_script omcs_sg_who :l2 :l7",
                   "try_begin", "eq :l1 6", "!eq reg0 2", "assign :l9 1",
                   "else_try_begin", "eq :l1 7", "assign :l9 1", "end_try",
                   "end_try", *anchor])


def _rally(patch):
    # 집결 중에만 확인한다. 이미 진행 중인 공성은 omcs_sg_run의 함락 판정을 유지한다.
    anchor = ["try_begin", "eq :l2 1", "gt :l3 0", "eq omcs_frozen 0"]
    patch(anchor, [*anchor, "try_begin", "eq :l7 1", "eq :l13 1", "is_between :l3 4 8",
                   "assign :l13 0", "gt :l4 0", "party_is_active :l4", "call_script omcs_mode",
                   "store_faction_of_party :l40 :l4", "store_relation :l41 reg1 :l40",
                   "try_begin", "eq :l3 4", "or:eq :l40 reg1", "ge :l41 0", "assign :l13 1",
                   "else_try_begin", "!eq :l3 4", "!eq :l40 reg1", "!ge :l41 0",
                   "assign :l13 1", "end_try", "end_try"])


def _reason(patch):
    for condition, reason in [("eq :l4 12", "12"), ("eq :l3 1", "1"), ("eq :l8 1", ":l4")]:
        patch([condition], [condition, "store_add :l90 :l2 46", f"troop_set_slot {S2} :l90 {reason}"])


def _army_ui(patch):
    anchor = "troop_set_slot trp_oso_store_1 1308 reg20"
    rows = [anchor, "store_mul :l46 omcs_sel 64", "val_add :l46 143",
            f"troop_get_slot reg51 {S2} :l46", "val_add :l46 1",
            f"troop_get_slot reg52 {S2} :l46", "val_add :l46 1",
            f"troop_get_slot :l47 {S2} :l46", "val_add :l46 1",
            f"troop_get_slot :l48 {S2} :l46", f"str_store_string 51 {PREFIX}cause0"]
    for k in REASONS:
        if k:
            rows += ["try_begin", f"eq :l48 {k}", f"str_store_string 51 {PREFIX}cause{k}", "end_try"]
    patch([anchor], [*rows, "try_begin", "eq :l47 1", f"create_text_overlay reg20 {PREFIX}summary 0",
                     "else_try_begin", f"create_text_overlay reg20 {PREFIX}empty 0", "end_try",
                     "position_set_x 1 370", "position_set_y 1 100", "overlay_set_position reg20 1",
                     "position_set_x 1 850", "position_set_y 1 850", "overlay_set_size reg20 1"])


def _council_ui(patch):
    old = "create_text_overlay reg20 qstr_omcs_co_hint 16"
    patch([old], ["try_begin", "is_between omcs_co_sel 0 :l2", "store_add reg51 omcs_co_sel 1",
                  f"create_text_overlay reg20 {PREFIX}selected 16", "else_try_begin", old, "end_try"])


def apply(dst):
    dst = Path(dst).absolute()
    files = [dst / (name + ".txt") for name in ("scripts", "presentations", "quick_strings")]
    if (ROOT not in dst.parents or dst == ROOT / "base" or dst.resolve() != dst or
            any(p.is_symlink() or p.is_junction() or p.stat().st_nlink != 1 for p in files)):
        raise ValueError("build/supply의 별도 조립 사본만 허용합니다.")
    scripts, ui, quick = files
    mod = H.Module(dst, W.load_names(dst))
    q = quick.read_text(encoding="utf-8").splitlines()
    if len(q) != int(q[0]) + 1 or any(k.startswith(PREFIX) for k in mod.N["qstr"]):
        raise ValueError("빠른 문구 수 불일치 또는 중복 적용")
    for key, value in TEXT.items():
        mod.N["qstr"].append(PREFIX + key)
        q.append(PREFIX + key + " " + value.replace(" ", "_"))
    q[0] = str(len(q) - 1)
    s, p = W.read_lines(scripts), W.read_lines(ui)
    changes = {
        "omcs_move": lambda patch: _move(patch, False),
        "omcs_move_fit": lambda patch: _move(patch, True),
        "omcs_fill": lambda patch: _fill(patch, False),
        "omcs_ps_fill": lambda patch: _fill(patch, True),
        "omcs_army_tick": _reason, "omcs_council": _council,
        "omcs_gr_order": _order, "omcs_gr_run": _rally,
        "omcs_disband": _disband,
        "prsnt_omcs_army": _army_ui, "prsnt_omcs_council": _council_ui,
    }
    for name, change in changes.items():
        offset = int(name.startswith("prsnt_"))
        rows = p if offset else s
        i, = [i + 1 for i, r in enumerate(rows) if r.startswith(name + " ")]
        tokens = rows[i].split()
        ops, end = W.parse_block(tokens, offset)
        if end != len(tokens):
            raise ValueError(name)

        def patch(anchor, replacement):
            index = H.find(ops, anchor, mod.N, mod.kinds, name)
            ops[index:index + len(anchor)] = H.assemble(replacement, mod, name)

        change(patch)
        rows[i] = (tokens[0] if offset else "") + " " + " ".join(W.block_tokens(ops)) + " "
    W.write_lines(scripts, s)
    W.write_lines(ui, p)
    quick.write_bytes(("\r\n".join(q) + "\r\n").encode("utf-8"))
    return {"changed": list(changes), "strings": len(TEXT)}
