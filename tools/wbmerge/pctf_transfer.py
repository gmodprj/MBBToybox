"""완성 모듈의 OMCS 교환 초과분 회수 한 곳에 스택 경험치·승급 수 보존을 적용한다."""
import hashlib
from pathlib import Path

import pf_hooks as H
import wbfmt as W


NAME = "omcs_xc_close"
MOVE = "call_script omcs_move :l3 p_main_party :l16 :l14"
BUILD = Path(__file__).resolve().parents[2] / "build"
# omcs_move가 나중에 자체 보존을 추가하면 중복해서 경험치를 지급하면 안 된다.
ORIGINAL = {"omcs_move": "7a155e95956061e495bc201470b1074822a35e6b6c5393056efb940dccb9a9a5",
            NAME: "a115324f4126966657aa24ada1dc9b5f1b540a8348192adfe09868877c9b2bef"}


def _stack(party, body):
    # omcs_move는 원래 줄 전체를 지웠다가 다시 만들어 줄 번호가 달라질 수 있다.
    return [f"party_get_num_companion_stacks :l30 {party}",
            "try_for_range :l31 0 :l30",
            f"party_stack_get_troop_id :l32 {party} :l31", "eq :l32 :l16",
            *body, "end_try"]


def _split(total, part):
    # floor(total * 이동수 / 기존수). 경험치 전체와 인원을 직접 곱하지 않는다.
    return [f"store_div {part} {total} :l33", f"val_mul {part} :l36",
            f"store_mod :l39 {total} :l33", "val_mul :l39 :l36", "val_div :l39 :l33",
            f"val_add {part} :l39", f"val_sub {total} {part}"]


def _restore(party, xp, ready):
    # 경험치 가산이 승급 수를 바꾸므로, 먼저 더할 값을 정하고 승급 수를 마지막에 복원한다.
    return _stack(party, [
        f"party_stack_get_num_upgradeable :l40 {party} :l31", f"val_add :l40 {ready}",
        f"party_stack_get_size :l41 {party} :l31", "val_min :l40 :l41",
        "try_begin", f"gt {xp} 0", "set_show_messages 0",
        f"party_add_xp_to_stack {party} :l31 {xp}", "set_show_messages 1", "end_try",
        f"party_stack_set_num_upgradeable {party} :l31 :l40"])


def apply(dst):
    dst = Path(dst)
    path = dst / "scripts.txt"
    target = path.resolve()
    if (BUILD not in target.parents or target.parent == BUILD / "order_ux/module"
            or "modules" in (p.lower() for p in target.parts)
            or target != path.absolute() or path.stat().st_nlink != 1
            or any(p.is_symlink() or p.is_junction() for p in (path, *path.parents))):
        raise ValueError("설치 폴더가 아닌 격리 사본에서 조립하세요.")
    lines = W.read_lines(path)
    for name, digest in ORIGINAL.items():
        header = name + " -1"
        if lines.count(header) != 1 or hashlib.sha256(lines[lines.index(header)+1].encode('ascii')).hexdigest() != digest:
            raise ValueError(f"{name} 형식 불일치 또는 중복 적용")
    mod = H.Module(dst, W.load_names(dst))
    i = lines.index(NAME + " -1") + 1
    tokens = lines[i].split()
    ops, end = W.parse_block(tokens, 0)
    if end != len(tokens) or H.locals_in(ops).intersection(range(30, 42)):
        raise ValueError(f"{NAME} 형식 불일치 또는 중복 적용")
    k = H.find(ops, ["ge :l16 0", MOVE, "val_sub :l14 reg0", "val_add :l20 reg0"],
               mod.N, mod.kinds, NAME) + 1
    replacement = [
        "assign :l33 0",
        *_stack(":l3", ["party_stack_get_size :l33 :l3 :l31",
                        "party_stack_get_experience :l34 :l3 :l31",
                        "party_stack_get_num_upgradeable :l35 :l3 :l31"]),
        MOVE, "assign :l36 reg0",
        "try_begin", "gt :l33 0", "gt :l36 0",
        *_split(":l34", ":l37"), *_split(":l35", ":l38"),
        "try_begin", "gt :l33 :l36", *_restore(":l3", ":l34", ":l35"), "end_try",
        *_restore("p_main_party", ":l37", ":l38"),
        "end_try", "assign reg0 :l36"]
    ops[k:k+1] = H.assemble(replacement, mod, NAME)
    lines[i] = " " + " ".join(W.block_tokens(ops)) + " "
    W.write_lines(path, lines)
    return dict(script=NAME, operations=len(ops))
