"""격리 사본과 실제 명령 검증. python -I -B -X utf8 tools/wbmerge/test_order_ux_pctf.py [합본 경로]"""
import sys
import shutil
import re
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import order_ux_pctf as M
import test_core as T
from wbfmt import parse_block

C, tag = M.C, M.tagged
BASE = Path(__file__).resolve().parents[2]
SRC = BASE/"build/tx_flags/module"
DST = BASE/"build/order_ux/pctf/test"
FILES = ("scripts.txt", "quick_strings.txt", "presentations.txt", "meshes.txt", "troops.txt")


class ScreenVM(T.VM):
    """설치본 ID를 연결하고 WSE2 4207과 4220의 범위를 모사한다."""
    def __init__(self, dst):
        super().__init__()
        self.qname.clear()
        strings = (dst/"quick_strings.txt").read_text(encoding="utf8").splitlines()
        for i, line in enumerate(strings[1:]):
            key, val = line.split(" ", 1)
            if key.startswith("qstr_pctf_"):
                key = key[10:]
                self.qname[tag("qstr", i)] = key
                T.C.QSTR[key] = val.replace("_", " ")
        scripts = C.read_lines(dst/"scripts.txt")
        T.C.SCRIPTS = []
        for i, line in enumerate(scripts):
            if not line.endswith(" -1") or len(line.split()) != 2:
                continue
            key = line.split()[0]
            T.C.SCRIPTS.append(key)
            if key.startswith("pctf_"):
                ops, _ = parse_block(scripts[i+1].split(), 0)
                self.scripts[key] = [(op, *a) for op, a in ops]
        assert len(T.C.SCRIPTS) == int(scripts[1])
        self.substring = tag("script", len(T.C.SCRIPTS))
        T.C.SCRIPTS.append("_substring")
        length = tag("script", len(T.C.SCRIPTS))
        T.C.SCRIPTS.append("_length")

        def simulate(op):
            if op[0] == self.o["str_length"]:
                assert op[1] == M.R(4)
                return self.o["call_script"], length, op[2]
            if op[0] == self.o["str_store_substring"]:
                return self.o["call_script"], self.substring, *op[1:]
            return op
        self.screens = {}
        p = C.read_lines(dst/"presentations.txt")
        for key in M.SOURCE + ("routes",):
            i = next(i for i, line in enumerate(p) if line.startswith("prsnt_pctf_"+key+" "))
            arr = [M.decode(line) for line in p[i+1:i+4]]
            self.screens[key] = [[simulate(op) for op in ops] for ops in arr]
        self.plane = tag("mesh", [s.split()[0] for s in C.read_lines(dst/"meshes.txt")
                                   if s.startswith("mesh_")].index("mesh_white_plane"))
        self.pids = [s.split()[0] for s in p if s.startswith("prsnt_")]
        self.calls = self.shots = 0

    def run(self, name, *args):
        if name == "_length":
            self.regs[4] = len(self.strs[args[0]])
        elif name == "_substring":
            dst, src, i, n = args
            assert 0 <= i <= i+n <= len(self.strs[src]), (i, n, self.strs[src])
            self.strs[dst] = self.strs[src][i:i+n]
        else:
            super().run(name, *args)

    def draw(self, which="routes"):
        self.shots += 1
        items = T.shot(self, self.screens[which][0], self.plane)
        seen = []
        for ov, kind, key, box in items:
            if kind in ("plate", "rule"):
                continue
            if which != "routes" and not str(key).startswith("routes_"):
                continue
            x, r, y, t = box
            assert 0 <= x < r <= 1000 and 0 <= y < t <= 750 and T.zone_free(box), (which, key, box)
            earlier = seen if which == "routes" else [a for a in items if a[0] != ov and a[1] not in ("plate", "rule")]
            for ov2, kind2, key2, (x2,r2,y2,t2) in earlier:
                assert min(r, r2) <= max(x, x2) or min(t, t2) <= max(y, y2), (which, key, box, key2, (x2,r2,y2,t2))
            seen.append((ov, kind, key, box))
        return {key: txt for key, flags, txt in self.labels.values() if isinstance(key, str)}

    def act(self, origin, dest, ov=None):
        self.calls += 1
        self.trigger = ov
        self.clicked_keys = {1} if ov is None else set()
        ops = self.screens[origin][2 if ov is None else 1]
        self.opened.clear()
        self.block(ops, 0, len(ops), {}, [])
        assert self.opened == [self.pids.index("prsnt_pctf_"+dest)], (origin, dest, ov, self.opened)

    def click(self, k, dest="routes"):
        assert self.slot(M.OV+k) >= 0, k
        self.act("routes", dest, self.slot(M.OV+k))

    def graph(self, count, edges, root=1, pick=1):
        self.slots = {C.S_TREES:1, C.G_TREE_BASE:root, M.PICK:pick, M.FIRST:pick, M.GROUP:-1, M.PATH:-1,
                      C.UI_E_NODE:pick, C.UI_U_TROOP:pick, C.WS_POOL:pick}
        self.stacks = [[T.POOL+pick-1, 10, 0, 3]]
        for j in range(count):
            self.slots[C.G_NODE_BASE+j*6] = 1
            self.names[T.POOL+j] = "병종"+str(j+1)
        for src, children in edges.items():
            for j, child in enumerate(children):
                self.slots[C.G_NODE_BASE+(src-1)*6+2+j] = child
                if 1 <= child <= C.POOL:
                    k = C.G_NODE_BASE+(child-1)*6+1
                    self.slots[k] = self.slot(k)+1
        self.names[1885] = "불사조 군단"

    def rows(self, ix, n):
        return [self.slot(M.VAL+i) for i in range(ix,ix+n) if self.slot(M.OV+i) != -1]

    def state(self):
        return {i:v for i,v in self.slots.items() if v and
                any(a <= i < b for a,b in C.SHARED_RANGES + ((C.G_SNAP,C.G_SNAP+1640),))}


def check(dst):
    fonts = dst if (dst/"Data/font_data.xml").exists() else SRC
    font = set(map(int,re.findall(r'code="(\d+)"', (fonts/"Data/font_data.xml").read_text(encoding="utf8"))))
    assert not {ch for word in M.WORDS.values() for ch in word if ord(ch)>127 and ord(ch) not in font}
    v = ScreenVM(dst)
    # 비연속 자리, 4분기, 같은 거리 합류, 별도 미연결, 잘못된 다른 트리 침범 방지.
    graph = {1:[4,2,3,5], 2:[6], 4:[6], 3:[6], 5:[6], 6:[7,8,9,10], 11:[12]}
    for j, name in enumerate(M.SOURCE):
        v.graph(12, graph, pick=6)
        if name == "workshop":
            v.slots.update({C.WS_EDIT_POOL:6, C.WS_NAME_SET:1})
        before = v.state()
        v.draw(name)
        assert v.slot(M.OPEN) >= 0
        v.act(name, "routes", v.slot(M.OPEN))
        assert (v.slot(M.FROM), v.slot(M.PICK)) == (j, 6)
        v.draw()
        assert v.rows(0,8) == [1,4,2,3,5,6,7,8] and v.rows(8,8) == [1,4,6]
        assert v.rows(16,3) == [2,3,4] and v.rows(19,4) == [7,8,9,10]
        v.click(28)
        v.draw()
        assert v.rows(16,3) == [5]
        v.click(16)
        v.draw()
        assert v.rows(8,8) == [1,5]
        v.click(M.RESET)
        v.draw()
        assert v.slot(M.PICK) == 6 and (v.slot(M.OV+M.SELECT) >= 0) == (j==0)
        v.click(M.BACK, name)
        v.act("routes", name)
        v.draw(name)
        assert v.state() == before
        if name == "workshop":
            assert v.slot(C.WS_EDIT_POOL)==6 and v.slot(C.WS_NAME_SET)==1
    v.graph(12, graph, pick=1)
    v.slots[C.UI_E_DIRTY] = 1
    v.slots[C.G_SNAP] = 42
    before = v.state()
    v.draw()
    v.click(24)
    v.draw()
    assert v.rows(0,8)==[9,10,11,12]
    v.click(2)
    assert "routes_lost" in v.draw()
    v.click(19)
    v.draw()
    assert v.slot(M.PICK)==12
    v.click(M.SELECT, "editor")
    assert v.slot(C.UI_E_NODE)==12 and v.slot(C.UI_E_PAGE)==1 and v.slot(C.UI_E_DIRTY)==1 and v.state()==before
    v.slots[C.UI_E_MODE]=C.E_CONNECT
    v.draw("editor")
    assert v.slot(M.OPEN)==-1
    v.slots[C.WS_DIALOG]=C.WS_LEAVE
    v.draw("workshop")
    assert v.slot(M.OPEN)==-1
    v.graph(0, {}, root=0)
    assert "routes_empty" in v.draw()
    v.graph(2,{1:[2],2:[1,271,3]},pick=2)
    v.slots[C.G_NODE_BASE+12]=2
    v.draw()
    assert v.rows(0,8)==[1,2] and v.rows(19,4)==[1]
    v.graph(3,{1:[2],2:[3]},root=0)
    assert "routes_lost" in v.draw()
    v.graph(270, {k:[k+1] for k in range(1,270)}, pick=270)
    v.names[T.POOL+269]="가나다라마바사아자차카타파하"*2
    v.names[1885]="불사조"*6
    v.draw()
    assert v.strs[2] == v.names[1885][:12] and v.strs[3] == v.names[T.POOL+269][:20]
    assert v.rows(0,8) == v.rows(8,8) == list(range(265,271))
    v.click(25)
    v.draw()
    assert v.rows(8,8) == list(range(257,265))
    v.click(26)
    v.draw()
    v.click(23)
    v.draw()
    assert v.rows(0,8) == list(range(257,265))
    # 기존 -62 경로도 그대로 실행한다. 같은 이름, 미지정 선택, 원래 편집 취소 보호.
    v.graph(12, graph, pick=1)
    v.names[T.POOL+1] = v.names[T.POOL+2] = "성문 수비병"
    v.slots[C.UI_E_NODE] = 0
    v.draw("editor")
    v.act("editor", "routes", v.slot(M.OPEN))
    assert v.slot(M.PICK)==1
    v.draw()
    v.click(3)
    v.draw()
    assert v.slot(M.PICK)==3 and v.rows(8,8)==[1,3]
    v.click(M.BACK, "editor")
    v.draw("editor")
    assert v.slot(C.UI_E_NODE)==0
    v.act("editor","editor", v.slot(C.E_OV+2))
    assert v.slot(C.UI_E_NODE)==3
    v.slots[C.UI_E_DIRTY]=1
    v.draw("editor")
    v.act("editor","editor",v.slot(C.E_OV+C.K_BACK))
    assert v.slot(C.UI_E_MODE)==C.E_LEAVE
    v.draw("editor")
    assert v.slot(M.OPEN)==-1
    v.act("editor","editor")
    assert v.slot(C.UI_E_MODE)==C.E_NORMAL and v.slot(C.UI_E_DIRTY)==1
    # S20 -> S25 -> 뒤로. S33의 네 번째 승급 대상·수량은 별도의 선택이다.
    v.graph(12, graph, pick=6)
    v.draw("workshop")
    v.act("workshop","preview",v.slot(C.UI_WS_PREVIEW_OV))
    v.draw("preview")
    v.act("preview","workshop",v.slot(C.V_OV))
    v.gold = 1000000
    v.draw("upgrade")
    v.act("upgrade","upgrade",v.slot(C.U_OV+C.K_U_TARGET+3))
    assert v.slot(C.UI_U_TARGET)==10
    v.draw("upgrade")
    v.act("upgrade","upgrade",v.slot(C.U_OV+C.K_U_PLUS))
    v.draw("upgrade")
    assert v.slot(C.UI_U_QTY)==2
    v.act("upgrade","routes",v.slot(M.OPEN))
    v.draw()
    v.click(19)
    v.draw()
    v.click(M.BACK,"upgrade")
    v.draw("upgrade")
    assert (v.slot(C.UI_U_TARGET),v.slot(C.UI_U_QTY),v.gold)==(10,2,1000000)
    print("PASS",v.shots,"screens",v.calls,"actions",len(M.WORDS),"strings",len(v.pids),"presentations")


if __name__=="__main__":
    if len(sys.argv) > 1:
        check(Path(sys.argv[1]))
    else:
        DST.mkdir(exist_ok=True, parents=True)
        for f in FILES:
            shutil.copyfile(SRC/f,DST/f)
        M.apply(DST)
        assert (SRC/"scripts.txt").read_bytes()==(DST/"scripts.txt").read_bytes()
        for f, header in [("quick_strings.txt",0),("presentations.txt",1)]:
            a,b=[C.read_lines(d/f) for d in (SRC,DST)]
            for i,s in enumerate(a[:-1]):
                if i==header or b[i]==s: continue
                assert f=="presentations.txt" and any(a[i-j].startswith("prsnt_pctf_"+name+" ")
                                                       for name in M.SOURCE for j in (1,2))
                original,new=M.decode(a[i]),M.decode(b[i])
                assert original==new[:len(original)] or original==new[-len(original)-1:-1]
        try:
            M.apply(DST)
        except ValueError:
            pass
        else:
            raise AssertionError("duplicate patch")
        check(DST)
