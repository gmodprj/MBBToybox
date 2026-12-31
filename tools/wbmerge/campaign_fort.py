"""OSO 101에서 동명 파일의 확인 대상과 사용자가 고른 행을 구분한다."""
from pathlib import Path

import oso_sets as se
import pf_hooks as H
import wbfmt as W

ROOT = Path(__file__).resolve().parents[2] / "build" / "campaign"
PENDING = 96  # trp_oso_store_3의 설정용 95 옆. 0은 없음, 1~10은 동명 파일.
LABEL = "qstr_cfort_selected"
CLEAR = f"troop_set_slot {se.S3} {PENDING} 0"
SAVE = f"eq oso_confirm {se.CF_SAVE}"
NAME = "call_script oso_set_name :l30"


def apply(dst):
    dst = Path(dst).absolute()
    p, q = dst / "presentations.txt", dst / "quick_strings.txt"
    if (ROOT not in dst.parents or dst == ROOT / "base" or dst.resolve() != dst or
            any(f.is_symlink() or f.is_junction() or f.stat().st_nlink != 1 for f in (p, q))):
        raise ValueError("격리 사본만 허용합니다.")
    mod = H.Module(dst, W.load_names(dst))
    rows, qs = W.read_lines(p), W.read_lines(q)
    if LABEL in mod.N["qstr"] or qs[-1] or int(qs[0]) != len(qs)-2 or int(qs[0]) != len(mod.N["qstr"]):
        raise ValueError("빠른 문자열 불일치 또는 중복 적용")
    mod.N["qstr"].append(LABEL)
    qs.insert(-1, LABEL + " " + "목록에서_고른_자리_{reg1}번_·_{s3}".encode().decode(W.ENC))
    qs[0] = W.header_like(qs[0], len(qs)-2)
    start, = (i for i, row in enumerate(rows) if row.startswith(se.PRSNT + " "))

    def replace(old, new, count=1):
        a = H.assemble(old, mod, se.PRSNT)
        hits = [i for i in range(len(ops)) if ops[i:i+len(a)] == a]
        if len(hits) != count:
            raise ValueError((old, hits))
        for i in reversed(hits):
            ops[i:i+len(a)] = H.assemble(new, mod, se.PRSNT)

    def target(show):
        # 선택은 그대로 두고 팝업에 넘길 지역 번호만 바꾼다.
        lines = ["assign :l31 0", "try_begin", SAVE,
                 f"troop_get_slot :l31 {se.S3} {PENDING}",
                 f"is_between :l31 1 {se.N_FILES+1}", "val_sub :l31 1"]
        if show:
            lines += ["try_begin", "ge :l30 0", "!eq :l30 :l31", NAME, "store_add reg1 :l30 1",
                      f"create_text_overlay reg20 {LABEL} 16", "position_set_x 1 500",
                      "position_set_y 1 594", "overlay_set_position reg20 1", "end_try"]
        return lines + ["assign :l30 :l31", "end_try", NAME]

    for offset, code in enumerate((60, 61, 62), 1):
        tokens = rows[start+offset].split()
        ops, end = W.parse_block(tokens, 1)
        if end != len(tokens) or float(tokens[0]) != -code:
            raise ValueError((se.PRSNT, code))
        if code == 60:
            replace(["eq oso_confirm 0"], ["eq oso_confirm 0", CLEAR])
            replace(["else_try_begin", NAME], ["else_try_begin", *target(True)])
        else:
            reset = "assign oso_confirm 0"
            replace([reset], [CLEAR, reset], 1 if code == 61 else 2)
        if code == 62:
            confirm = f"assign oso_confirm {se.CF_SAVE}"
            replace(["eq reg1 1", f"troop_set_slot {se.S3} {se.SEL_SLOT} reg0", confirm],
                    ["eq reg1 1", "store_add :l31 reg0 1", f"troop_set_slot {se.S3} {PENDING} :l31", confirm])
            replace(["else_try_begin", confirm], ["else_try_begin", CLEAR, confirm])
            replace([NAME], target(False))
            # 동명 파일이 확인 중 사라졌거나 이름이 바뀌면 쓰지 않는다.
            write = "call_script oso_set_write :l30"
            bad = f"display_message qstr_oso_fs_bad {se.NOTE_BAD}"
            replace(["else_try_begin", write],
                    ["else_try_begin", "!eq reg0 1", bad,
                     "else_try_begin", f"troop_get_slot :l31 {se.S3} {PENDING}", "!eq :l31 0",
                     "!str_equals 3 23", bad, "else_try_begin", write])
            reg = "call_script oso_set_reg :l30"
            replace([reg], [reg, f"troop_set_slot {se.S3} {se.SEL_SLOT} :l30"])
        rows[start+offset] = " ".join([tokens[0], *W.block_tokens(ops)])
    W.write_lines(p, rows)
    W.write_lines(q, qs)
    return {"changed": [se.PRSNT], "strings": 1}
