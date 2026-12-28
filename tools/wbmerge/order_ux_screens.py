"""Complete ui8/P6 32세력용. 복사된 모듈에 장비·PCTF 적용 후 한 번 실행한다."""
from collections import defaultdict
from pathlib import Path

if __package__:
    from . import wbfmt as W
else:
    import wbfmt as W


# 화면 번호, 같은 확인창의 본문 키, 실행 버튼. !는 주의색을 뜻한다.
ACTIONS = """
86 oso_rc_confirm 병력 모집
87 oso_fn_cf_in 기사단 자금 입금 확인
87 oso_fn_cf_out 기사단 자금 인출 확인
88 oso_pm_cf_conv 병종 변환 확인
88 oso_pm_cf_line 승급 확인
88 oso_pm_cf_line 승급 확인
88 oso_pm_cf_all 일괄 승급 확인
89 oso_gs_cf !선택 병력 해산
90 oso_fc_cf_build 시설 건설
90 oso_fc_cf_cancel !공사 취소 확정
93 oso_pt_cf_disband !순찰대 즉시 해산
93 oso_pt_cf_return !귀환 후 해산
94 oso_cfg_cf_page !이 쪽만 초기화
94 oso_cfg_cf_all !모든 쪽 초기화
95 oso_op_cf_disband !순찰대 해산 및 편성 삭제
97 oso_stk_cf !창고 물품 판매
98 oso_ei_conf_out !파일에 내보내기
98 oso_ei_conf_in !선택 항목 가져오기
99 oso_od_cf_imp 전투력 강화
99 oso_od_cf_buy 장비 주문
99 oso_od_cf_remove !장비 제거
99 oso_od_nm_note 이름 변경
101 oso_fs_cf_load !설정 불러오기
101 oso_fs_cf_save !설정 파일 덮어쓰기
101 oso_fs_cf_del !설정 파일 삭제
102 oso_gq_cf_step !선택한 변경 적용
104 oso_ps_cf_del !공용 프리셋 삭제
106 oso_cks_cf 능력치 변경
108 omcs_cf_clean !군사 지휘 전체 정리
109 oso_cfg_cf_page !이 쪽만 초기화
109 oso_cfg_cf_all !모든 쪽 초기화
111 omcs_rc_cf 지휘관 모집
112 omcs_dt_cf !지휘관 퇴역
113 omcs_bg_cf1 군사 예산 배정 확인
113 omcs_bg_cf2 군사 예산 회수 확인
115 omcs_am_cf !군대 해산
115 omcs_am_fcf 병력 보충
116 omcs_cp_cf 편성 변경
116 omcs_cp_ncf 군대 편성
120 omcs_gr_cf 장비 변경
120 omcs_gr_cfa 계급 장비 일괄 교체
122 omcs_ld_cf1 영주 임명
122 omcs_ld_cf2 !영주 해임
122 omcs_ld_cf3 !영지 회수
123 omcs_ld_cf4 영지 배정
125 omcs_gd_cf !그룹 해산
129 omcs_rk_cf1 지휘관 승급
129 omcs_rk_cf2 !지휘관 강등
133 dfes_pop_heal !설정 일괄 적용 (32세력 포함)
135 rtc_ask !전장 지휘 설정 초기화
137 dpl_pop_war !선전포고
140 dpl_pop_reset !외교 규칙 초기화
141 sai_note !병사 AI 설정 초기화
143 nfr_rc_confirm 가능 인원만 모집
144 nfr_pop_reset !모집 설정 초기화 및 치트 끄기
""".strip().splitlines()
GUIDE = (
    "가입 또는 우호도 80 이상 / 본대 지도 깃발과 전장 머리표",
    "본인·본대 문장 방패와 갑옷은 다음 착용·전투부터 / 동료 개인 문장 유지",
)
RENAME = "이름마다 1~20자. 입력한 뒤 이름 변경을 누르세요."
DANGER = 0x66150C
REG20 = (1 << 56) + 20
QSTR = 22 << 56


def _require(condition, msg):
    if not condition:
        raise ValueError("order_ux_screens: " + msg)


def _guide_ops(ref, y):
    return [
        [910, [REG20, ref, 16]],
        [729, [1, 810]], [730, [1, 810]], [925, [REG20, 1]],
        [729, [1, 660]], [730, [1, y]], [926, [REG20, 1]],
        [921, [REG20, 5127468]],
    ]


def apply(dst: Path):
    """Patch a staged copy in place. Reject stale button sets before writing."""
    dst = Path(dst).resolve()
    source = Path(__file__).resolve().parents[2] / "build/tx_flags/module"
    _require("modules" not in {s.lower() for s in dst.parts} and dst != source.resolve(),
             "use a staged copy")
    q, p = dst / "quick_strings.txt", dst / "presentations.txt"
    for path in (q, p):
        _require(not path.is_symlink() and path.stat().st_nlink == 1, "linked file")

    raw = q.read_bytes()
    n, sep, data = raw.partition(b"\r\n")
    _require(sep and data.endswith(sep), "expected CRLF")
    records = data[:-2].split(sep)
    keys = [record.partition(b" ")[0].decode("latin1") for record in records]
    _require(len(keys) == int(n) and not any(k.startswith("qstr_oux_") for k in keys),
             "bad count or already applied")
    extra = []

    def add(key, label):
        ref = QSTR + len(keys) + len(extra)
        extra.append(("qstr_oux_" + key + " " + label.replace(" ", "_")).encode("utf8"))
        return ref

    by_screen = defaultdict(list)
    for spec in ACTIONS:
        screen, anchor, action = spec.split(" ", 2)
        by_screen[int(screen)].append(("qstr_" + anchor, action))

    rows = W.read_lines(p)
    screen = -1
    pending = set(by_screen) | {146}
    renamed = guided = False
    for r, row in enumerate(rows):
        if row.startswith("prsnt_"):
            screen += 1
            if screen == 146:
                _require(row.split()[0] == "prsnt_ob_banners", "unexpected banner screen")
            continue
        if screen not in pending or not row.startswith("-60."):
            continue
        tokens = row.split()
        ops, end = W.parse_block(tokens, 1)
        _require(end == len(tokens), f"malformed screen {screen}")
        out, texts = [], []
        buttons = by_screen[screen]
        used = 0
        skip = 0
        for j, (op, args) in enumerate(ops):
            if j < skip:
                continue
            if op != 910 or args[1] >> 56 != 22:
                out.append([op, args])
                continue
            idx = args[1] & W.IDX_MASK
            key = keys[idx]
            if screen == 146 and key == "qstr_ob_rule":
                _require(not guided and ops[j:j+8] == _guide_ops(args[1], 93),
                         "banner layout changed")
                for k, y in enumerate((105, 82)):
                    out.extend(_guide_ops(add("guide_" + str(k), GUIDE[k]), y))
                guided = True
                skip = j + 8
                continue
            if screen == 99 and key == "qstr_oso_od_nm_note":
                _require(not renamed, "duplicate rename hint")
                args[1] = add("rename_hint", RENAME)
                renamed = True
            if records[idx].partition(b" ")[2] != "확인".encode("utf8"):
                texts.append(key)
                out.append([op, args])
                continue
            _require(used < len(buttons), f"unexpected button in {screen}")
            anchor, action = buttons[used]
            _require(anchor in texts and args == [REG20, QSTR + idx, 16] and
                     ops[j+1:j+4] == [[729, [1, 500]], [730, [1, 272]], [926, [REG20, 1]]],
                     f"confirmation changed in {screen} at {anchor}")
            args[1] = add(f"{screen}_{used}", action.lstrip("!"))
            out.append([op, args])
            if action.startswith("!"):
                out.append([921, [REG20, DANGER]])
            texts.clear()
            used += 1
        _require(used == len(buttons), f"button count changed in {screen}")
        rows[r] = tokens[0] + "  " + " ".join(W.block_tokens(out))
        pending.remove(screen)

    _require(not pending and renamed and guided, f"missing screen or hint {pending}")
    q.write_bytes(str(len(keys) + len(extra)).encode("ascii") + sep + data + sep.join(extra) + sep)
    W.write_lines(p, rows)
    return {"screens": len(by_screen), "buttons": len(ACTIONS), "strings": len(extra)}
