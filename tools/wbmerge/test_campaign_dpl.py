"""격리·합본의 실제 DPL 명령과 화면 조건을 실행한다. test_campaign_dpl.py <dir>"""
from itertools import combinations
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
argv = sys.argv
try:
    import test_dpl as T
    import pf_hooks as H
    import wbfmt as W
    from port_items import KINDS
finally:
    sys.argv = argv


class World(T.W):
    def __init__(self, vm):
        super().__init__(vm)
        self.player_king()
        self.rules()
        self.store = vm.trp[T.DD.S]
        self.fac32 = [vm.tslots[self.state(i), 100+i*64] for i in range(32)]
        assert self.fac32 == [self.F(k) for k in range(13)] + list(range(83, 96)) + list(range(105, 111))
        self.roles = [vm.tslots[vm.trp["trp_tx32_ext"], i] for i in range(500, 717)]
        assert len(set(self.roles)) == 217 and all(vm.flags[t] & 16 for t in self.roles)

    def state(self, k):
        return self.vm.trp["trp_dfes_store" if k < 13 else "trp_tx32_state"]

    def active(self, k, flag=1):
        f = self.fac32[k]
        self.vm.fslots[f, 300] = flag
        self.vm.fslots[f, 21] = 0
        self.vm.tslots[self.state(k), 109 + k*64] = flag
        return f

    def lord(self, i):
        t, p, m = self.roles[i], 2000+i, self.vm
        m.tslots[t, 2], m.tslots[t, 8], m.tslots[t, 10] = 2, -1, p
        m.fac_of[t] = m.party_fac[p] = self.PSF
        m.parties[p] = dict(pt=0, slots={}, pris={})
        m.members[p] = {t: 1}
        m.pos[p] = m.pos[self.c0]+1
        return t, p


def treaty(m, dst):
    g = World(m)
    for i in range(32):
        g.active(i)
    # 하루 트리거의 실제 양방향 휴전 갱신부. 무작위 국경 사건은 제외한다.
    line = W.read_lines(dst / "simple_triggers.txt")[2+30]
    assert float(line.split()[0]) == 24
    ops = W.parse_block(line.split(), 1)[0]
    start = H.find(ops, ["try_for_range :l5 fac_player_supporters_faction fac_tx_0030"],
                   m.N, KINDS, "하루")
    pairs = list(combinations(g.fac32, 2))
    assert len(pairs) == 496
    for days in (1, 20, 21, 40, 41, 60, 61, 80):
        for a, b in pairs:
            g.rel(a, b, 0)
            g.treaty(a, b, days)
        m.ops(ops[start:])
        for a, b in pairs:
            for f, other in ((a, b), (b, a)):
                assert m.fslots[f, g.ts(other)] == days-1, (days, f, other)
                m.run("dpl_status", f, other)
                want = ((days+18)//20, (days-2)%20+1) if days>1 else (0, 0)
                assert (m.regs[0], m.regs[1]) == want
    g = World(m)
    g.rules(p4=1)
    actors = [g.active(i) for i in (9, 10)]
    for k in range(13, 32):
        f = g.active(k)
        for a in actors:
            for x, y in ((a, f), (f, a)):
                m.run("dpl_nopeace", x, y)
                assert m.regs[0] == 1
                m.run("dpl_prio", x, y)
                assert m.regs[0] == int(x == a)
            g.rel(a, f, -29)
            g.treaty(a, f, 80)
    for f in (82, 96, 104, 111, g.PSF):
        m.run("dpl_nopeace", f, actors[0])
        assert not m.regs[0]
    m.run("dpl_rules")
    assert sorted((a, b) for a, b in m.wars() if b >= 83) == sorted(
        (a, b) for a in actors for b in g.fac32[13:])
    for a in actors:
        for b in g.fac32[13:]:
            assert m.fslots[a, g.ts(b)] == m.fslots[b, g.ts(a)] == 0
            g.rel(a, b, -30)
    m.asked.clear()
    m.run("dpl_rules")
    assert not any(b >= 83 for _, b in m.wars())
    m.s("dfes_on", 0)
    m.run("dpl_nopeace", actors[0], 110)
    assert m.regs[0] == 0
    g = World(m)
    g.rules(on=1)
    a, b, c = g.active(0), g.active(13), g.active(31)
    for left, right in combinations((a,b,c), 2):
        g.rel(left, right, 0)
    m.run("dpl_treaty", b, c, 3)
    assert m.regs[0] == 1 and m.fslots[b,g.ts(c)] == m.fslots[c,g.ts(b)] == 60
    m.run("dpl_join", a, b, 1)
    assert m.wars() == [(c, a)] and m.tslots[g.store,27] == 0


def pool(m):
    g = World(m)
    g.rules(pool=1)
    for k in range(26, 32):
        f = g.active(k)
        t = m.trp["trp_tx_0310"] + (k-26)*20
        m.party_fac[g.t0] = f
        for u in range(t, t+14):
            m.tslots[u,2], m.fac_of[u] = 2, g.K[0]
        m.run("dpl_release", k)
        assert all(m.tslots[u,2] == 2 and m.fac_of[u] == g.K[0] for u in range(t,t+14))
        m.tslots[t,2] = m.tslots[t+1,2] = m.tslots[t+2,2] = 0
        m.fac_of[t+1] = m.fac_of[t+2] = f
        m.parties[0]["pris"][t+1] = 1
        m.run("dpl_pool_day", k)
        assert m.tslots[t,2] == m.tslots[t+1,2] == 0 and m.fac_of[t] == g.K[0]
        assert m.tslots[t+2,2] == 2 and m.tslots[t+2,10] > 0
        m.run("dpl_release", k)
        assert m.tslots[t+2,2] == 0 and m.fac_of[t+2] == f
    g = World(m)
    g.rules(pool=1)
    f = g.active(13)
    m.party_fac[g.t0] = f
    t = m.trp[T.DD.POOL[0]]
    m.fac_of[t] = g.K[0]
    m.parties[0]["pris"][t+1] = 1
    m.tslots[t+2,8] = g.c0
    for i in range(10):
        m.inv[t+3,i] = [123, 0, 0]
    m.run("dpl_pool_day", 13)
    assert all((t+3,i) not in m.inv for i in range(10))
    assert m.tslots[t+3,2] == 2 and m.fac_of[t+3] == f
    m.day += 2
    m.run("dpl_pool_day", 13)
    assert m.tslots.get((t+4,2),0) == 0
    m.day += 1
    m.run("dpl_pool_day", 13)
    assert m.tslots[t+4,2] == 2
    m.fac_of[t+3] = g.K[0]
    m.run("dpl_release", 13)
    assert m.tslots[t+3,2] == 2 and m.tslots[t+4,2] == 0


def orders(m):
    g = World(m)
    t,p = g.lord(216)
    m.party_fac[g.c0] = g.PSF
    slots = m.parties[p]["slots"]
    keep = {i: i+10 for i in (900,901,902,906,907,908)}
    slots.update(keep)
    for cmd, ai, target in ((1,11,0), (2,7,g.c0), (3,4,g.c0), (0,2,0)):
        m.run("dpl_order", t, cmd)
        assert m.got("party_set_ai_state")[-1] == (p,ai,target)
        assert slots[903] == cmd and slots[905] == (m.hours+72 if cmd else 0)
    for case in ("expiry","capture","king","defect","allegiance","prison"):
        m.run("dpl_order", t, 2)
        m.hours += 71
        m.run("npc_decision_checklist_party_ai", t)
        assert (m.regs[0],m.regs[1]) == (7,g.c0)
        if case == "expiry": m.hours += 1
        if case == "capture": m.party_fac[g.c0] = g.K[0]
        if case == "king": m.fslots[g.PSF,11] = -1
        if case == "defect": m.fac_of[t] = g.K[0]
        if case == "allegiance": m.party_fac[p] = g.K[0]
        if case == "prison": m.tslots[t,8] = g.c0
        m.regs[0],m.regs[1] = 9,37
        m.run("dpl_order_ai", t)
        assert (m.regs[0],m.regs[1]) == (9,37) and not any(slots[i] for i in (903,904,905)), case
        if case != "expiry":
            m.asked.clear()
            m.run("dpl_order", t, 2)
            assert not m.got("party_set_ai_state")
        m.party_fac[g.c0] = m.party_fac[p] = m.fac_of[t] = g.PSF
        m.fslots[g.PSF,11],m.tslots[t,8] = 0,-1
    m.members[p] = {g.roles[0]:1}
    m.run("dpl_order", t, 1)
    assert not slots[903] and all(slots[i] == x for i,x in keep.items())


def envoy(m, dst):
    g = World(m)
    s = g.store
    f = g.active(31)
    g.rel(g.PSF, f, 40)
    m.run("dpl_send",f,2,0,-1,-1)
    m.run("dpl_send",g.K[0],1,0,-1,-1)
    assert m.tslots[s,0] == f and 48 <= m.tslots[s,2]-m.hours <= 96
    m.hours = m.tslots[s,2]-1
    m.run("dpl_envoy")
    assert m.tslots[s,0] == f
    g.active(31,0)
    m.hours += 1
    m.run("dpl_envoy")
    assert m.tslots[s,0] == 0 and not m.fslots.get((g.PSF,g.ts(f)))
    assert m.dialogs[-1].endswith("공물과 영지는 그대로입니다.")
    g.active(31)
    m.run("dpl_send",f,2,0,-1,-1)
    m.hours += 97
    m.run("dpl_envoy")
    assert m.fslots[g.PSF,g.ts(f)] == 40
    g.rel(g.PSF,f,-30)
    m.party_fac[g.c0] = f
    m.parties[g.c0]["slots"][54] = 0
    m.gold = 30000
    m.run("dpl_send",f,5,24000,g.c0,-1)
    m.hours += 97
    m.run("dpl_envoy")
    assert m.gold == 6000 and not m.got("give_center_to_faction")
    assert m.got("diplomacy_start_peace_between_kingdoms") == [(g.PSF,f,1)]

    options = {x[0].removeprefix("mno_dpl_offer_"):x[3] for x in T.menu_opts(dst,"menu_dpl_offer")}
    a = g.active(13)
    m.s("g_notification_menu_var1",a)
    m.s("g_notification_menu_var2",3)
    for key in options:
        m.tslots[s,10],m.tslots[s,11],m.tslots[s,12],m.tslots[s,13] = f,3,m.day,1
        m.ops(options[key])
        assert m.tslots[s,10] == f and m.tslots[s,13] == 1
    for case in ("expired","fallen","king","kind","normal"):
        g.active(13)
        g.player_king()
        m.tslots[s,10],m.tslots[s,11],m.tslots[s,12],m.tslots[s,13] = a,3,m.day,0
        m.ops(options["yes"])
        assert m.tslots[s,13] == 1
        if case == "expired": m.day += 3
        if case == "fallen": g.active(13,0)
        if case == "king": m.fslots[g.PSF,11] = -1
        if case == "kind": m.tslots[s,11] = 4
        m.ops(options["ok"])
        assert m.tslots[s,10] == (a if case == "kind" else 0)
        assert m.fslots.get((g.PSF,g.ts(a)),0) == (60 if case == "normal" else 0)


def gifts(m):
    g = World(m)
    f,s = g.active(31),g.store
    t = m.trp["trp_tx_0410"]
    m.fac_of[t],m.fslots[f,11],m.tslots[s,20] = f,t,f
    player = g.fac("player_faction")
    score = (m.trp["trp_nfr_store"],1088)
    cooldown = (s,10000+t)
    m.gold = 30000
    g.rel(f, player, -10)
    m.s("g_talk_troop",t)
    m.run("dpl_gift",t,1000)
    assert m.gold == 30000 and not m.tslots.get(cooldown) and not m.tslots.get(score)
    m.active_prsnt = m.N["prsnt"].index("prsnt_dpl")
    m.run("dpl_gift",t,1000)
    assert m.regs[0] == 1 and m.gold == 29000
    g.rel(f,player,30)
    m.day += 7
    for amount in (0,13,3000):
        m.run("dpl_gift",t,amount)
        assert m.gold == 29000 and m.tslots[cooldown] == m.day and not m.tslots.get(score)
    m.gold = 4999
    m.run("dpl_gift",t,5000)
    assert m.regs[0] == 2 and m.gold == 4999 and m.tslots[cooldown] == m.day
    m.gold = 29000
    m.run("dpl_gift",t,5000)
    assert m.gold == 24000 and m.tslots[score] == 5
    m.day += 6
    m.run("dpl_gift",t,5000)
    assert m.gold == 24000 and m.tslots[score] == 5 and m.regs[0] == 0
    m.day += 1
    m.active_prsnt = None
    for raw,vis in ((100,0),(0,100)):
        m.tslots[t,22],m.lordrel = raw,vis
        m.run("dpl_gift",t,3000)
        assert m.regs[0] == 3 and m.gold == 24000 and m.tslots[cooldown] == m.day
    m.tslots[t,22],m.lordrel = 0,0
    m.run("dpl_gift",t,3000)
    assert m.tslots[score] == 8 and m.gold == 21000
    m.party_fac[g.v0] = m.party_fac[g.t0] = f
    m.parties[g.t0]["slots"][0] = 3
    for p,slot in ((g.c0,0),(g.v0,35),(g.v0,39)):
        m.s("current_town",p)
        m.parties[p]["slots"][slot] = 1
        m.run("dpl_donate",p)
        m.parties[p]["slots"][slot] = 0
        assert m.gold == 21000 and m.tslots[score] == 8 and not m.tslots.get((s,20000+p))
    for p in (g.t0,g.v0):
        m.s("current_town",p)
        m.run("dpl_donate",p)
        m.run("dpl_donate",p)
    assert m.gold == 17000 and m.tslots[score] == 12
    assert m.got("change_center_prosperity") == [(g.t0,3),(g.v0,3)]
    assert m.got("change_player_relation_with_center") == [(g.t0,2),(g.v0,2)]
    m.day += 7
    g.rel(f, player,-1)
    m.run("dpl_donate",g.v0)
    assert m.gold == 17000 and m.tslots[score] == 12 and m.tslots[s,20000+g.v0] == m.day
    g.rel(f, player,30)
    m.run("dpl_donate",g.v0)
    assert m.gold == 15000 and m.tslots[score] == 14 and m.tslots[s,20000+g.v0] == m.day+7


def screens(m, dst):
    g = World(m)
    s = g.store
    rows = W.read_lines(dst / "presentations.txt")
    main, lord = T.U.MAIN, T.U.LORDS
    blocks = {}
    for name in (main,lord):
        i, = [i for i,line in enumerate(rows) if line.startswith(name+" ")]
        blocks[name] = [W.parse_block(rows[i+j].split(),1)[0] for j in range(1,4)]

    def load(name):
        m.overlays.clear()
        m.active_prsnt = m.N["prsnt"].index(name)
        m.ops(blocks[name][0])
        at,n = (450,16) if name == main else (400,22)
        return [m.tslots[s,500+i] for i in range(n) if m.tslots[s,at+i] >= 0]

    def click(name,i):
        key = m.tslots[s,400+i]
        assert key >= 0, (name,i)
        m.ops(blocks[name][2],key,0)

    nations = sorted([g.PSF,*g.K,*(g.active(k) for k in range(32))])
    assert load(main) == nations[:16]
    click(main,43)
    assert load(main) == nations[16:32]
    click(main,43)
    assert load(main) == nations[32:]
    click(main,55)
    # 마지막 왕조 군주와 장수·가신 6명. 휴면 예비 영주 14명은 집계하지 않는다.
    lords = [m.trp[f"trp_tx_{i:04d}"] for i in (303,404,405,406,407,408,409)]
    for t in lords:
        m.tslots[t,2],m.fac_of[t] = 2,110
    m.fslots[110,11] = lords[0]
    m.gold = 11000
    load(main)
    assert any(x[1].endswith("영주 7명") for x in m.overlays.values() if x[1])
    assert m.tslots[s,20] == 110
    m.fslots[110,11] = lords[1]
    click(main,22)
    assert m.gold == 11000
    m.fslots[110,11] = lords[0]
    click(main,22)
    assert m.gold == 10000 and m.tslots[s,10000+lords[0]] == m.day+7
    click(main,21)
    assert not load(main) and m.tslots[s,21] == 1
    assert m.tslots[s,422] == -1
    click(main,41)
    assert m.tslots[s,21] == 0 and not m.wars()
    load(main)
    click(main,21)
    load(main)
    g.active(31,0)
    click(main,40)
    assert not m.wars() and load(main) == nations[32:-1] and m.tslots[s,20] == -1
    for j in range(217):
        g.lord(j)
    for page in range(10):
        assert load(lord) == g.roles[22*page:22*(page+1)]
        if page < 9:
            click(lord,43)
    click(lord,18)
    load(lord)
    assert m.tslots[s,28] == g.roles[-1]
    m.tslots[g.roles[-1],8] = g.c0
    click(lord,31)
    assert not m.got("party_set_ai_state")
    assert load(lord) == g.roles[198:-1] and m.tslots[s,28] == -1


def layout(m, dst):
    """긴 번역명과 최대 금액, 알림 영역, 팝업 내부 입력을 1000×750 배치 모형으로 검사한다."""
    g = World(m)
    s = g.store
    rows = W.read_lines(dst / "presentations.txt")
    main, terms, lord, rules = T.U.SCREENS
    blocks = {}
    for name in T.U.SCREENS:
        i, = [i for i,line in enumerate(rows) if line.startswith(name+" ")]
        blocks[name] = [W.parse_block(rows[i+j].split(),1)[0] for j in range(1,4)]
    longname = "신성재판관 라스무스스 데바티카"
    player_king = m.trp["trp_hero_rasmus"]
    m.tnames[player_king] = longname
    for k in range(32):
        g.active(k)

    def load(name):
        for key in ("overlays","ovpos","ovsize","ovflag","ovcol","ovmesh","ovrow","ovalpha"):
            getattr(m,key).clear()
        m.active_prsnt = m.N["prsnt"].index(name)
        m.ops(blocks[name][0])
        for k,(kind,text,value) in m.overlays.items():
            if kind == "create_game_button_overlay":
                assert T.TO.btn_slack(text,*m.ovsize[k]) >= 10, (name,text)
            if kind == "create_text_overlay":
                assert m.ovsize.get(k,(1000,1000))[0] >= 800
            if text and "fac_" in text:
                # 해석기가 넣은 영문 ID를 가장 긴 한국어 국가명으로 대체한다.
                for f in m.N["fac"]:
                    text = text.replace(f,"파이어즈베인 왕국")
                m.overlays[k] = (kind,text,value)
        T.layout(m,name)
        assert not T.bad, T.bad[:3]
        assert not T.TO.zone_hits(m), (name,T.TO.zone_hits(m))
        # DPL의 행 이미지는 실제 배율로 위 layout에서 검사했다.
        for k in list(m.overlays):
            if m.ovrow.get(k):
                m.overlays.pop(k)
        assert not T.TO.overlaps(m), (name,T.TO.overlaps(m)[:2])
        return T.TO.boxes(m)

    m.fslots[15,11],m.tslots[s,20] = player_king,15
    m.fslots[g.PSF,11] = -1
    box, = [x for x in load(main) if x[0].startswith("조약 제안과")]
    assert box[0].count("^") == 1 and box[2] <= 930 and box[3] >= 240
    g.player_king()
    for page in range(3):
        m.tslots[s,33] = page
        load(main)
    m.tslots[s,20],m.tslots[s,21] = 15,1
    popup = load(main)
    assert any("명예" in x[0] for x in popup) and sum(x[0]==T.TO.IMG for x in popup) == 2
    m.tslots[s,22] = 15
    for amount,prefix in ((50000,"우리가"),(-50000,"상대가"),(0,"공물 없음")):
        m.tslots[s,23] = amount
        assert any(x[0].startswith(prefix) for x in load(terms))
    for i in range(45):
        t,p = g.lord(i)
        m.tnames[t] = longname
        m.parties[p]["slots"].update({903:2,904:g.c0,905:m.hours+72})
    m.tslots[s,34],m.tslots[s,28] = 1,g.roles[22]
    boxes = load(lord)
    names = [x for x in boxes if x[0]==longname]
    orders = [x for x in boxes if x[0]=="가까운 거점으로" and x[3] >= 190]
    assert len(names) == len(orders) == 22
    assert all(b[1]-a[2] >= 10 for a,b in zip(names,orders))
    g.rules()
    m.s("dpl_pool_days",30)
    load(rules)
    for confirm in (41,40):
        m.ops(blocks[rules][2],m.tslots[s,420],0)
        popup = load(rules)
        assert sum(x[0]==T.TO.IMG for x in popup) == 2 and m.tslots[s,420] == -1
        assert any("보충 간격" in x[0] for x in popup)
        m.ops(blocks[rules][2],m.tslots[s,400+confirm],0)
        load(rules)
        assert m.g("dpl_pool_days") == (3 if confirm == 40 else 30)
        assert all(m.g("dpl_"+k) == int(confirm == 40) for k,_,_ in T.DD.OPTS)


def legacy(m):
    for test in (T.rules, T.gates, T.status, T.treaty, T.join, T.expire, T.ai):
        test(m)
        assert not T.bad, (test.__name__, T.bad[:3])


def main(dst):
    if not __debug__:
        raise ValueError("검증에는 Python -O를 사용하지 마십시오.")
    m = T.VM(dst)
    for f in (treaty,pool,orders,envoy,gifts,screens,layout,legacy):
        if f in (treaty,envoy,screens,layout):
            f(m,dst)
        else:
            f(m)
        assert not T.bad, T.bad[:5]
        print("DPL",f.__name__,"OK")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
