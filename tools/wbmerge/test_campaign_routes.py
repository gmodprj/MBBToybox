"""Read-only regression against an assembled folder. Run with the directory as argument."""
from pathlib import Path
import re
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
import campaign_routes as X
import test_order_ux_pctf as P

C, M = X.C, X.M


def check(dst):
    font = (dst if (dst/"Data/font_data.xml").exists() else P.SRC)/"Data/font_data.xml"
    codes = set(map(int, re.findall(r'code="(\d+)"', font.read_text(encoding="utf8"))))
    assert not {ch for text in X.WORDS.values() for ch in text if ord(ch)>127 and ord(ch) not in codes}
    v = P.ScreenVM(dst)
    assert v.pids[148] == M.ROUTES
    assert X.VIA+2 < C.E_KEYS and X.CHANGED < C.UI_SCREEN_OV+22
    assert not any(a < C.CLONE_MAP+C.POOL and b > C.CLONE_MAP for a,b in C.SHARED_RANGES)

    def click(key):
        v.click(key)
        return v.draw()

    def route():
        return v.rows(8, 8)

    graph = {1:[4,2,3,5], 2:[6], 4:[6], 3:[6], 5:[6], 6:[7,8], 7:[9], 8:[9]}
    for source in M.SOURCE:
        v.graph(9, graph, pick=6)
        before = v.state()
        v.draw(source)
        v.act(source, "routes", v.slot(M.OPEN))
        assert v.draw()["routes_cam_active"] == "4 선택" and route() == [1,4,6]
        assert click(28)["routes_cam_via"] == "5 경유"
        assert v.slot(M.OV+X.VIA+1) == -1
        assert click(X.VIA)["routes_cam_active"] == "5 선택"
        assert route() == [1,5,6] and (v.slot(M.PICK),v.slot(M.UP)) == (6,1)
        click(10)  # 같은 병종
        assert v.slot(M.UP) == 1 and route() == [1,5,6]
        click(16)
        assert route() == [1,5]
        click(19)
        assert v.slot(M.UP) == 1 and route() == [1,5,6]
        click(20)
        click(19)
        assert route() == [1,5,6,8,9]
        click(X.VIA)
        assert route() == [1,5,6,7,9]
        click(M.RESET)
        assert route() == [1,4,6] and v.slot(M.UP) == 0
        click(28)
        click(16)
        click(19)
        assert route() == [1,5,6] and v.slot(M.UP) == 1
        v.act("routes", source)
        v.draw(source)
        assert before == v.state()
        v.act(source, "routes", v.slot(M.OPEN))
        v.draw()
        assert route() == [1,4,6] and v.slot(M.UP) == 0

    v.graph(21, {i:[i+1] for i in range(1,21)}, pick=19)
    v.draw()
    click(25)
    click(23)
    click(19)
    assert v.slot(M.PICK) == 20 and v.slot(M.PATH) == v.slot(M.GROUP) == 1
    assert route() == list(range(9,17))
    click(23)
    click(1)
    assert v.slot(M.PATH) == 0 and route() == [1,2]
    click(M.RESET)
    assert v.slot(M.PATH) == v.slot(M.GROUP) == 2
    # 첫 직전이 짧고 둘째가 긴 경우, 최단 경로보다 긴 경유도 끝까지 본다.
    v.graph(270, {1:[270,2], **{j:[j+1] for j in range(2,270)}}, pick=270)
    v.draw()
    assert route()==[1,270]
    click(X.VIA+1)
    assert route()==list(range(265,271)) and v.slot(M.PATH)==33
    click(25)
    assert route()==list(range(257,265))
    click(X.VIA)
    assert route()==[1,270] and v.slot(M.PATH)==0
    # 손상된 입구와 순환, 미연결 직전.
    v.graph(4, {1:[2], 2:[3], 3:[2], 4:[2]}, pick=2)
    v.draw()
    assert v.slot(M.OV+X.VIA+2)==-1
    click(X.VIA+1)
    assert route()==[1,2]
    v.graph(1, {}, root=0)
    assert "routes_lost" in v.draw()
    # 12/20 경계와 생략 부호. 저장 이름과 슬롯은 그대로 둔다.
    for t,u,key in [(12,20,"routes_head"),(13,20,"routes_cam_tree"),
                    (12,21,"routes_cam_unit"),(24,24,"routes_cam_both")]:
        v.graph(1, {})
        v.names[1885],v.names[P.T.POOL] = "가"*t,"나"*u
        text = v.draw()[key]
        assert text.count("...") == (t>12)+(u>20)
        assert "가"*min(t,12) in text and "나"*min(u,20) in text
        assert len(v.names[1885]) == t and len(v.names[P.T.POOL]) == u
    print("PASS routes",v.shots,"states",v.calls,"actions",len(X.WORDS),"new strings")


if __name__ == "__main__":
    check(Path(sys.argv[1]))
