"""완성 모듈의 군사 회의·군대·관계·병력 정산 시험. test_supply_army.py <모듈>"""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
argv = sys.argv
try:
    import test_omcs_group as T
    import test_omcs_lord as L
    from test_pctf_transfer import Exchange
    import supply_army_probe
    import pf_hooks as H
    import wbfmt as W
finally:
    sys.argv = argv


class VM(T.VM, L.VM, Exchange):
    """군기와 장비 표시만 별도 회귀에 맡긴다. B69의 본체는 실제 표를 실행한다."""
    def run(self, name, *args):
        if name in ("ob_owned", "ob_player", "ob_stronghold", "ob_field", "tx_neutral_flag"):
            return
        super().run(name, *args)


def screens(dst, m):
    rows = W.read_lines(dst / "presentations.txt")
    blocks = {}
    for name in ("prsnt_omcs_army", "prsnt_omcs_council"):
        i, = [i for i, row in enumerate(rows) if row.startswith(name + " ")]
        blocks[name] = [W.parse_block(rows[i+k].split(), 1)[0] for k in range(1, 4)]

    def load(name):
        for d in [m.overlays, m.ovpos, m.ovsize, m.ovflag, m.ovrow]:
            d.clear()
        m.next_ov = 0
        m.opened = []
        m.ops(blocks[name][0])
        assert not T.TO.overlaps(m), T.TO.overlaps(m)
        for b in T.TO.boxes(m):
            assert 0 <= b[1] < b[2] <= 1000 and 0 <= b[3] < b[4] <= 750, b
        return [x[1] for x in m.overlays.values() if x[1]]

    def click(row):
        button = m.tslots[m.trp[T.O.STORE], T.GR.UC + row]
        assert button >= 0
        m.ops(blocks[T.GR.COUNCIL][2], button, 0)

    # F09. 한 번도 두 건 이상을 거치지 않고 0→1로. 실제 단추를 통해 지시한다.
    g = T.G(m, 2).grp(2)
    w = g.w
    m.s("omcs_co_sel", -1)
    m.s("omcs_co_grp", 0)
    assert "명령" not in load(T.GR.COUNCIL)
    assert m.tslots[w.s3, T.GR.CP_N] == 0
    w.c(0, 2, 3)
    assert "명령" in load(T.GR.COUNCIL)
    assert m.tslots[w.s3, T.GR.CP_N] == 1 and m.tslots[w.s3, T.GR.CP+1] == g.t1
    click(0)
    assert any(s.startswith("1번 제안 선택") for s in load(T.GR.COUNCIL))
    click(4)
    assert m.opened == [T.GR.GROUP] and g.gs(T.GR.G_CMD) == 6 and g.gs(T.GR.G_TGT) == g.t1
    assert [g.rec(i)[:2] for i in (0, 1)] == [(6, g.t1)] * 2
    m.run("omcs_gr_stop", 0)
    load(T.GR.COUNCIL)
    click(0)
    m.party_fac[g.t1] = w.psf
    load(T.GR.COUNCIL)
    assert m.tslots[w.s3, T.GR.CP+1] == g.c and m.g("omcs_co_sel") == -1
    click(4)
    assert g.gs(T.GR.G_CMD) == 0
    click(0)
    load(T.GR.COUNCIL)
    m.party_fac[g.c] = w.psf
    click(4)
    assert g.gs(T.GR.G_CMD) == 0 and g.cm(0, 1) == [0, 0]
    assert "명령" not in load(T.GR.COUNCIL)
    assert m.g("omcs_co_sel") == -1
    m.s("omcs_sel", 1)
    assert any(s.startswith("최근 보충 50명") for s in load(T.KA.ARMY))
    w.a(1, 45, 0)
    assert any(s.startswith("보충 기록 없음") for s in load(T.KA.ARMY))
    w.a(1, 45, 1)
    w.a(1, 43, 9999)
    w.a(1, 44, 2147483647)
    w.a(1, 25, 1)
    m.run("omcs_army_tick", 1, w.a(1, 0))
    assert any(s.endswith("귀환 사유 유지비 부족") for s in load(T.KA.ARMY))
    for cmd in (9, 11, 12):
        g = T.G(m, 1)
        m.run("omcs_cmd_home", 0, cmd)
        assert g.w.a(0, 46) == cmd


def movements(m):
    # 부상자 우선/건강한 병사 우선 모두 기존 해석기의 원래 동작으로 대조한다.
    for first in (True, False):
        for fit in (True, False):
            for cap in (0, 1, 3, 7):
                g = T.G(m, 2)
                a, b = (g.w.a(i, 0) for i in (0, 1))
                t = next(t for t, n in m.members[a].items() if n >= 6)
                m.wounded_first = first
                m.wounded[a, t] = 2
                m.add_cap[b] = cap
                before, dest = m.members[a][t], m.members[b][t]
                moved = min(cap, 5, before - (2 if fit else 0))
                m.run("omcs_move_fit" if fit else "omcs_move", a, b, t, 5)
                assert m.regs[0] == moved
                assert m.members[a][t] == before-moved and m.members[b][t] == dest+moved
                injury = 0 if fit else min(2, moved)
                assert m.wounded.get((b, t), 0) == injury and m.wounded.get((a, t), 0) == 2-injury
    # 두 요청자가 같은 원천을 사용해도 이전 건에서 가져간 병력을 다시 넘기지 않는다.
    g = T.G(m, 2)
    a, b = (g.w.a(i, 0) for i in (0, 1))
    t = g.w.sol
    g.gar(m={t: (9, 2)})
    for dest, expected in [(a, 5), (b, 2), (a, 0)]:
        m.run("omcs_move_fit", g.sh, dest, t, 5)
        assert m.regs[0] == expected
    assert m.members[g.sh][t] == m.wounded[g.sh, t] == 2
    for preset in (True, False):
        for cap in (0, 1, 100):
            g = T.TA.G(m)
            p = g.mk(0)
            m.members[p] = {g.w.c0: 1}
            m.companions[p] = 1
            m.add_cap[p] = cap
            m.run("omcs_draft_load", 0)
            if preset:
                store = m.trp["trp_oso_store_8"]
                for slot, v in enumerate((1, g.u[0], 5), start=400):
                    m.tslots[store, slot] = v
            budget, out = m.g("omcs_budget"), m.g("omcs_wk_out")
            m.run("omcs_fill", 0, 0, 1000000)
            num, cost = m.regs[1], m.regs[2]
            assert m.regs[0] == 1 and m.companions[p] == num + 1
            assert budget - m.g("omcs_budget") == cost == m.g("omcs_wk_out") - out
            assert [g.w.a(0, i) for i in range(43, 46)] == [num, cost, 1]
            if preset:
                assert num == min(5, cap) and cost == num * m.tslots[store, 550]
            else:
                assert num == sum(min(n, cap) for n in g.col(640))
                assert cost == sum(min(n, cap)*price for n, price in zip(g.col(640), g.col(660)))


def disband(m):
    for first in (False, True):
        for cap in (0, 1, 2, 6, 19):
            g = T.TA.G(m)
            p = g.mk(0)
            w = g.w
            m.wounded_first = first
            soldiers = [t for t in m.members[p] if t != w.c0]
            g.gar(m={t: (5, 3) for t in soldiers})
            for t in soldiers:
                m.wounded[p, t] = 1
            m.parties[p]["pris"] = {w.sol: 2}
            m.add_cap[g.sh] = cap

            def state():
                return (dict(m.members[p]), dict(m.members[g.sh]), w.c(0, T.M.C_LOYAL),
                        w.a(0, T.A.A_TARGET_N), w.a(0, 0), w.c(0, 0), m.g("omcs_budget"),
                        [m.wounded[q, t] for q in (p, g.sh) for t in soldiers],
                        m.tslots[w.c0, 10], dict(m.parties[p]["pris"]))

            before = state()
            m.run("omcs_cmd_home", 0, 12)
            assert state() == before and w.a(0, 9) == 0, (cap, state(), before)
            assert m.parties[p].get("active", True) and w.val() == 0
            assert any("해산을 취소했습니다" in s for s in m.msgs)
            del m.add_cap[g.sh]
            m.run("omcs_cmd_home", 0, 12)
            assert not m.parties[p]["active"] and w.a(0, 0) == 0
            assert all(m.members[g.sh][t] == 5 + before[0][t] and m.wounded[g.sh, t] == 4 for t in soldiers)
            assert m.parties[g.sh]["pris"][w.sol] == 2
            m.run("omcs_retire", 0)
            assert m.regs[0] == 1 and not any(w.a(0, k) for k in range(43, 47))


def targets(m):
    g = T.G(m, 2).grp(2)
    assert g.order(4, g.t1) == 11
    assert g.order(6, g.t2) == 11 and g.order(6, g.v) == 11
    g.rally(g.t2)
    assert g.order(6, g.t1) == 0 and g.gs(T.GR.G_STATE) == 1
    m.relation[g.w.psf, T.TS.FOE] = 0
    m.run("omcs_gr_run", 0)
    assert g.gs(T.GR.G_CMD) == 0 and g.cm(0, 1) == [0, 0]
    assert g.order(6, g.t1) == 11
    g = L.G(m)
    g.appoint()
    m.parties[g.p]["active"] = False
    g.w.val()
    p = g.hero()
    g.w.val()
    assert g.w.a(0, 0) == p and m.parties[p]["slots"][900] == m.hours
    assert g.w.val() == 0


def diplomacy(m):
    index = m.N["fac"].index
    player = index("fac_player_faction")
    protected = [index(f"fac_custom_knights_{i}") for i in range(1, 8)]
    protected += [index(k) for k in ("fac_noldor_castle", "fac_player_knights", "fac_jatu")]
    sync = index("fac_noldor_elves")
    for role in ("vassal", "merc"):
        g = T.G(m, 1)
        g.mode(role)
        kingdom = m.g("players_kingdom")
        m.fslots[index("fac_jatu"), 300] = 1
        for f in [*protected, sync]:
            m.relation[player, f] = 37
            m.relation[kingdom, f] = -23
        m.run("omcs_banner_all")
        assert m.relation[kingdom, sync] == m.relation[sync, kingdom] == 37
        assert all(m.relation[kingdom, f] == -23 for f in protected)
        m.parties[g.p]["active"] = False
        m.relation[player, sync] = 18
        m.run("omcs_banner_all")
        assert m.relation[kingdom, sync] == 37


def verify(dst):
    dst = Path(dst)
    names = W.load_names(dst)
    H.assemble(supply_army_probe.probe(), H.Module(dst, names), "F09")
    units, known = T.A.units(dst, names)
    T.TA.UN[:] = units
    T.TA.KNOWN.update(known)
    ids = T.M.skill_ids(dst, ["skl_tactics", "skl_leadership"])
    T.TAC, T.LEA = [ids[k] & 0xffffff for k in ("skl_tactics", "skl_leadership")]
    m = VM(dst)
    m.ready = {}
    T.TM.load_items(dst, m)
    screens(dst, m)
    targets(m)
    disband(m)
    movements(m)
    diplomacy(m)
    for f in (T.TA.move_tests, T.TA.life_tests, T.member_tests, T.order_tests,
              T.rally_tests, T.extra_tests, T.more_tests):
        f(m)
        assert not (T.bad or T.TA.bad), (T.bad, T.TA.bad)
    print("OMCS 통과 · F09 0→1 실제 명령·목표, B69 용병·봉신, 재편, 이동 16건, 고용 6건, 해산 10쌍, 두 화면 및 기존 7개 시험군")


if __name__ == "__main__":
    verify(sys.argv[1])
