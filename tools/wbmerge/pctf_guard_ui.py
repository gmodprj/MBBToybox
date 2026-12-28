"""승급 경로 적용판의 공방 검증·확인 UI. 조립 중인 복사본에만 사용한다."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from order_ux_pctf import C, L, R, tagged, context, decode, header_like


WORDS = {
    "invalid": "오류 {reg5}개 / 트리 {reg6}부터 검증 센터에서 확인하세요.",
    "other": "오류 {reg5}개 / 트리 외 병종 설정과 장비도 확인하세요.",
    "active": "활성 트리 {reg6}   {s8}",
    "row": "{reg1}. {s8}   {reg2}종   시작 {s9}   미연결 {reg3}   손상 {reg4}",
    "edit": "{reg6}번 편집",
    "help": "미연결은 승급을 잇고, 손상은 시작 병종과 승급 대상을 확인하세요.",
    "locked": "자동 기록 중지   파일 {reg6}   {s8}^대상 파일을 확인하세요. 보호 중에는 자동으로 덮어쓰지 않습니다.",
    "recover": "복구 안내",
    "repair": "시작 번호 손상 / 공방 설정에서 검증된 공용 파일을 불러오세요.",
    "cancel": "Esc 또는 취소로 변경 없이 돌아갑니다.",
    "load": "공용 파일에서 현재 공방으로 불러오기^파일 {reg6}   {s8}^^트리, 병종과 장비, 모집, 프리셋, 설정을 덮어씁니다.^되돌릴 수 없습니다. 부대 인원은 유지합니다.",
    "sync": "공용 파일로 자동 동기화 켜기^파일 {reg6}   {s8}^^지금 공방에 불러옵니다. 성공하면 이후 이 저장을 불러올 때마다^이 파일을 적용하고 저장할 때는 이 파일에 기록합니다.",
    "save": "현재 공방을 공용 파일에 덮어쓰기^파일 {reg6}   {s8}^^이전 파일은 사라집니다. 같은 파일에 동기화된 다른 저장도^다음에 불러올 때 이 내용을 적용합니다.",
    "same": "입력한 이름이 이미 있습니다^파일 {reg6}   {s8}^^이 공용 파일을 현재 공방으로 덮어씁니다.^다른 저장도 이 파일에 동기화했다면 다음에 불러올 때 바뀝니다.",
    "delete": "공용 파일 삭제^파일 {reg6}   {s8}^^모든 저장에서 이 파일을 잃습니다. 되돌릴 수 없습니다.^다른 저장의 동기화로 같은 자리에 새 파일이 생길 수 있습니다.",
    "overwrite": "덮어쓰기",
    "delete_ok": "파일 삭제",
    "sync_ok": "동기화 켜기",
    "count": "선택 {reg6}번   /   총 {reg1}개",
    "sync_on": "자동 동기화 중   파일 {reg6}   {s8}^불러올 때 이 파일을 적용하고 저장할 때 이 파일에 기록합니다.",
    "preset": "트리 {reg6}   {s8}^현재 구성을 프리셋 슬롯 {reg1}에 덮어씁니다.^^이전 프리셋을 되돌릴 수 없습니다.",
    "preset_del": "프리셋 슬롯 {reg1} 삭제^^트리와 병종은 유지합니다.",
    "failed0": "불러오기 실패 / 공용 파일과 버전을 확인하세요.",
    "failed1": "불러오기 실패 / 파일이 없거나 형식과 버전이 맞지 않습니다.",
    "failed2": "불러오기 실패 / 병종 설정과 장비 칸을 확인하세요.",
    "failed3": "불러오기 실패 / 시작 병종과 승급 연결을 확인하세요.",
    "failed4": "불러오기 실패 / 능력치와 이름을 확인하세요.",
    "unsaved": "저장하지 못했습니다. 검증 센터와 공용 파일을 확인하세요.",
}
BEGIN, ALT, END = (4,), (5,), (3,)


def require(test, message):
    if not test:
        raise ValueError("pctf_guard_ui: " + message)


def clip(src, dest, limit):
    # reg4 is also the row's damage count. Short names must bypass WSE2 4220.
    return [(2133, L(59), R(4)), (4207, R(4), src), BEGIN, (32, R(4), limit),
            (4220, dest, src, 0, limit), ALT, (2320, dest, src), END, (2133, R(4), L(59))]


def label(q, key, y, size=860):
    return [(910, L(60), q[key], 16), (729, 1, 500), (730, 1, y), (926, L(60), 1),
            (729, 2, size), (730, 2, size), (925, L(60), 2), (921, L(60), 0x4E3219)]


def first_tree(d, check):
    # Only search on a failed global check. cnt can be damaged in an old save.
    return [(2133, R(6), 0), (520, L(54), d, C.S_TREES), (2110, L(54), C.MAX_TREES),
            (6, L(53), 0, L(54)), (31, R(6), 0), (1, check, L(53)),
            (32, R(0), 0), (2120, R(6), L(53), 1), END]


def focus(d, tree):
    # Run immediately after g_check. Its visited bitmap is valid for disconnected
    # nodes only when reg2 > 0. A missing or corrupt root must never index a troop.
    return [
        (2133, R(6), 0), (2120, L(50), tree, 1),
        (2120, L(51), C.G_TREE_BASE, tree), (520, L(52), d, L(51)),
        BEGIN, (32, R(2), 0),
        (6, L(53), 0, C.POOL), (31, R(6), 0),
        (2122, L(54), L(53), C.G_NODE_STRIDE), (2105, L(54), C.G_NODE_BASE),
        (520, L(55), d, L(54)), (31, L(55), L(50)),
        (2120, L(55), C.G_WORK, L(53)), (520, L(55), d, L(55)),
        (31, L(55), 0), (2120, R(6), L(53), 1), END, END,
    ]


def load(which, ops, d, old, q, sid):
    out = []
    save_no = rows = 0
    messages = {"x_confirm": "load", "x_sync_confirm": "sync", "x_del_confirm": "delete",
                "p_confirm_over": "preset", "p_confirm_delete": "preset_del",
                "x_save_ok": "overwrite", "x_sync_ok": "sync_ok", "x_del_ok": "delete_ok"}
    for op in ops:
        key = old.get(op[2]) if op[0] in (910, 940) else None
        if which == "check" and op == (1, sid["g_check"], L(32)):
            out.extend([op, *focus(d, L(32))])
            continue
        if which == "check" and op == (32, L(2), 0):
            out.append(op)
            op = (C.NEG | 32, L(2), C.POOL)
        if key == "s01_active":
            out.extend([(520, R(6), d, C.ACTIVE_TREE), *clip(5, 8, 24)])
            key = "active"
        elif key == "s01_invalid":
            out.extend([*first_tree(d, sid["g_check"]), BEGIN, (32, R(6), 0),
                        (910, op[1], q["invalid"], 16), ALT, (910, op[1], q["other"], 16), END])
            continue
        elif key == "c_row":
            rows += 1
            out.extend([*clip(5, 8, 12), *clip(1, 9, 12)])
            key = "row"
        elif key == "c_edit":
            out.extend([BEGIN, (32, L(52), C.POOL), (940, op[1], q["recover"]),
                        ALT, (32, 0, L(52)), (940, op[1], q["recover"]),
                        ALT, (32, R(6), 0), (940, op[1], q["edit"]), ALT, op, END])
            continue
        elif key == "c_title":
            out.extend(label(q, "help", 662, 800))
        elif key == "x_count":
            out.append((520, R(6), d, C.X_SEL))
            key = "count"
        elif key == "x_sync_on":
            out.extend([(2120, R(6), L(36), 1), *clip(2, 8, 22)])
            out.extend([(520, L(57), d, C.X_DONE), BEGIN, (31, L(57), 2),
                        (910, op[1], q["locked"], 16), ALT, (910, op[1], q["sync_on"], 16), END])
            continue
        elif key in ("x_confirm", "x_sync_confirm", "x_del_confirm", "x_save_confirm"):
            out.extend([(2120, R(6), L(1), 1), *clip(3, 8, 28)])
            if key == "x_save_confirm":
                key = "save" if save_no == 0 else "same"
                save_no += 1
        elif key == "p_confirm_over":
            out.extend([(2120, R(6), L(0), 1), *clip(5, 8, 22)])
        elif key == "e_cancel":
            out.extend(label(q, "cancel", 316))
        key = messages.get(key, key)
        if key in q:
            op = (op[0], op[1], q[key], *op[3:])
        out.append(op)
    require(which != "settings" or save_no == 2, "missing same-name confirmation")
    require(which != "check" or rows == 8, "unexpected tree view")
    return out


def events(which, ops, d, old, q, sid, check_screen):
    out = []
    skip = imports = opens = 0
    for j, op in enumerate(ops):
        if j < skip:
            continue
        if which == "main" and op == (520, L(1), d, C.X_FILE):
            require(ops[j+1] == (1, sid["x_export"], L(1)), "exit export changed")
            out.extend([(520, L(57), d, C.X_DONE), (C.NEG | 31, L(57), 2)])
        if which == "main" and op == (900, check_screen):
            out.extend([(500, d, C.UI_T_PAGE, 0), BEGIN, (32, R(0), 0),
                        *first_tree(d, sid["g_check"]), (32, R(6), 0),
                        (2106, R(6), 1), (2108, R(6), C.TREE_ROWS),
                        (500, d, C.UI_T_PAGE, R(6)), END])
        if which == "check" and op == (1, sid["e_open"], L(5)):
            opens += 1
            require(ops[j+1][0] == 900, "editor opening changed")
            out.extend([(2120, L(51), C.G_TREE_BASE, L(5)), (520, L(52), d, L(51)),
                        BEGIN, (30, L(52), 0), (C.NEG | 32, L(52), C.POOL),
                        op, (1, sid["g_check"], L(5)), *focus(d, L(5)),
                        BEGIN, (32, R(6), 0), (500, d, C.UI_E_NODE, R(6)),
                        (1, sid["e_focus"]), END, ops[j+1],
                        ALT, (1106, q["repair"], C.NOTE_BAD), END])
            skip = j+2
            continue
        if which == "settings":
            if op == (500, d, C.X_FILE, L(5)):
                imports += 1
                expected = [(500, d, C.X_OFF, 0), (1, sid["x_import"], L(5)), BEGIN, (31, R(0), 1)]
                require(ops[j+1:j+5] == expected, "sync branch changed")
                out.extend(ops[j+2:j+5] + [op, ops[j+1], (500, d, C.X_DONE, 1)])
                skip = j+5
                continue
            if op == (500, d, C.UI_SET_MODE, 0) and ops[j+1][0] == 900:
                out.append((500, d, C.X_PENDING, 0))
            if op[0] == 1106 and old.get(op[1]) in ("x_nofile", "x_sync_set_new"):
                # Keep the engine message and persistent on-screen status in sync.
                require(ops[j+1] == (2320, 15, op[1]) and ops[j+2][0] == 1501, "status changed")
                for code in (1, 2, 3, 4, 0):
                    out.append(BEGIN if code == 1 else ALT)
                    if code:
                        out.append((31, R(3), code))
                    word = q["failed"+str(code)]
                    out.extend([(1106, word, *op[2:]), (2320, 15, word)])
                out.append(END)
                skip = j+2
                continue
        if op[0] in (1106, 2320) and old.get(op[1 if op[0] == 1106 else 2]) == "x_not_saved":
            op = tuple(q["unsaved"] if old.get(v) == "x_not_saved" else v for v in op)
        out.append(op)
    require(which != "check" or opens == 8, "tree button dispatch changed")
    require(which != "settings" or imports == 1, "missing sync confirmation")
    return out


def apply(dst):
    dst = Path(dst).resolve()
    base = Path(__file__).resolve().parents[2]
    require("modules" not in {p.lower() for p in dst.parts} and
            all(dst != (base/"build"/s/"module").resolve() for s in ("order_ux", "tx_flags")),
            "use a staged copy")
    p, f = dst/"presentations.txt", dst/"quick_strings.txt"
    for file in (p, f):
        require(not file.is_symlink() and file.stat().st_nlink == 1, "linked output")
    c = context(dst)
    lines, strings = C.read_lines(p), C.read_lines(f)
    require(c["p"][-1] == "prsnt_pctf_routes" and not lines[-1] and not strings[-1]
            and int(strings[0]) == len(c["strings"]), "unexpected module")
    old = {tagged("qstr", i): key[10:] for i, key in enumerate(c["strings"]) if key.startswith("qstr_pctf_")}
    require(not any(k.startswith("guard_") for k in old.values()), "already applied")
    q = {key: tagged("qstr", len(c["strings"])+i) for i, key in enumerate(WORDS)}
    scripts = [s.split()[0] for s in C.read_lines(dst/"scripts.txt") if s.endswith(" -1") and len(s.split()) == 2]
    sid = {key: tagged("script", scripts.index("pctf_"+key)) for key in ("g_check", "e_open", "e_focus", "x_import", "x_export")}
    check = tagged("prsnt", c["p"].index("prsnt_pctf_check"))
    for name in ("main", "check", "settings", "presets"):
        i = next(i for i, row in enumerate(lines) if row.startswith("prsnt_pctf_"+name+" "))
        for j in range(1, 2 if name == "presets" else 4):
            stamp = lines[i+j].split()[0]
            require(float(stamp) == (-60, -62, -61)[j-1], "trigger order")
            ops = decode(lines[i+j])
            if j == 1:
                ops = load(name, ops, c["data"], old, q, sid)
            else:
                ops = events(name, ops, c["data"], old, q, sid, check)
            lines[i+j] = stamp+"  "+C.block(ops)+" "
    strings[0] = header_like(strings[0], int(strings[0])+len(q))
    strings[-1:] = ["qstr_pctf_guard_"+k+" "+C.txt("{!}"+v) for k,v in WORDS.items()] + [""]
    C.write_lines(p, lines)
    C.write_lines(f, strings)
