"""py -I -B -X utf8 tools/wbmerge/test_campaign_nfr.py <Complete 사본>. 게임 표는 읽기만 한다."""
from collections import defaultdict
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE/'tianxuan')]
TARGET = Path(sys.argv[1]) if len(sys.argv) == 2 else None
import campaign_nfr as C
import dfes_data as D
import nfr_data as N
import nfr_ui as U
import test_nfr as T
import wbfmt as W
from test_oso import text_width


def base(k):
    return 100+16*k if k < 13 else 800+16*(k-13)


class World(T.W):
    def __init__(self, vm, dst):
        super().__init__(vm)
        self.store = vm.trp[N.S]
        self.player = self.fac('player_faction')
        self.panels = {}
        lines = W.read_lines(dst/'presentations.txt')
        for name in U.SCREENS:
            i, = [i for i, row in enumerate(lines) if row.startswith(name+' ')]
            self.panels[name] = [W.parse_block(row.split(), 1)[0] for row in lines[i+1:i+4]]
        vm.s('players_kingdom', 0)
        for k in range(32):
            assert self.get(k, D.FAC) == self.F(k), k
            self.nation(k)
            self.relation(k, 20)
        vm.free[self.main] = 10000
        vm.gold = 10000000

    def F(self, k):
        if k < 13:
            return super().F(k)
        return 83+k-13 if k < 26 else 105+k-26

    def state(self, k, f):
        return self.vm.trp[D.S if k < 13 else 'trp_tx32_state'], 100+k*64+f

    def get(self, k, f):
        return self.vm.tslots.get(self.state(k, f), 0)

    def put(self, k, f, x):
        self.vm.tslots[self.state(k, f)] = x

    def relation(self, k, r):
        self.rel(self.F(k), self.player, r)

    def slot(self, i):
        return self.vm.tslots.get((self.store, i), 0)

    def set(self, i, v):
        self.vm.tslots[self.store, i] = v

    def run(self, name, *args):
        self.vm.run('nfr_'+name, *args)
        return self.vm.regs.get(0)

    def left(self, k):
        return [self.run('left', k, i) for i in range(4)]

    def show(self, name=U.RECRUIT):
        v = self.vm
        for a in (v.overlays, v.ovpos, v.ovsize, v.ovflag, v.ovcol, v.ovalpha):
            a.clear()
        v.opened, v.closed, v.hidden = [], False, set()
        v.ops(self.panels[name][0])
        for i, (_, msg, *_) in v.overlays.items():
            if not msg or i not in v.ovpos:
                continue
            x, y = v.ovpos[i]
            if x == 390 and y in (170, 143, 116):
                assert x+text_width(msg)*v.ovsize[i][0]/1000 <= 950, msg
        return self.visible()

    def visible(self):
        return ' | '.join(o[1] for i, o in self.vm.overlays.items() if o[1] and i not in self.vm.hidden)

    def press(self, i, name=U.RECRUIT):
        ov = self.slot(N.UI+i)
        assert ov >= 0 and ov not in self.vm.hidden, (name, i, self.visible())
        self.vm.ops(self.panels[name][2], ov, 0)

    def open(self, k):
        self.set(N.SEL, k)
        self.set(N.FRESH, 1)
        return self.show()

    def type(self, *values):
        for i, n in enumerate(values):
            self.vm.overlays[self.slot(N.UI+10+i)][2] = n
        self.vm.ops(self.panels[U.RECRUIT][1])
        return self.visible()

    def rows(self):
        return [(self.slot(N.ROWT+i), self.slot(N.ROWG+i)) for i in range(self.slot(N.NROW))]


def boundaries(g):
    v = g.vm
    for k in range(32):
        for r, p in enumerate((30, 60, 100, 150, 220, 300), 2):
            for points, want in ((p-1, r-1), (p, r)):
                g.run('cheat_pts', k, points, 0)
                assert g.run('rank', k) == want, (k, p, points)
        for points, rel, left in [(60, 35, [30, 6, 0, 0]), (150, 65, [100, 36, 8, 0]),
                                  (299, 79, [120, 48, 16, 0]), (299, 80, [120, 48, 16, 0]),
                                  (300, 79, [140, 60, 24, 6]), (300, 80, [-1]*4)]:
            g.run('cheat_pts', k, points, 0)
            g.relation(k, rel)
            assert g.left(k) == left, (k, points, rel)
        g.relation(k, 19)
        assert g.run('can', k) == 3 and g.left(k) == [0]*4
        v.s('players_kingdom', g.F(k))
        assert g.run('can', k) == 0 and g.left(k) == [70, 30, 12, 3]
        v.s('players_kingdom', 0)
        g.relation(k, 20)
        g.set(base(k)+2, v.hours-167)
        for j in range(4):
            g.set(base(k)+3+j, 1)
        assert g.left(k) == [69, 29, 11, 2]
        v.hours += 1
        assert g.left(k) == [70, 30, 12, 3] and g.slot(base(k)+2) == v.hours
    print('32세력 지위 192쌍, 한도 192조합, 관계 19·20/봉신, 167·168시간 확인')


def roster(g, dst):
    v = g.vm
    pt = [x.split() for x in W.read_lines(dst/'party_templates.txt') if x.startswith('pt_')]
    shared = defaultdict(list)
    rows = []
    for k in range(32):
        screen = g.open(k)
        assert '관계 80 이상' in screen and f'{168-(31-k)}시간 뒤' in screen, (k, screen)
        current = g.rows()
        assert 4 <= len(current) <= 60
        tiers = [[t for t, j in current if j == tier] for tier in range(4)]
        assert len(set(t for t, _ in current)) == len(current)
        for j, tier in enumerate(tiers):
            assert 1 <= len(tier) <= 14
            assert all(t and not v.flags[t] & 16 for t in tier), (k, j, tier)
            g.press(j)
            g.show()
            assert g.slot(N.TAB) == j and sum(g.slot(410+i) >= 0 for i in range(14)) == len(tier)
        key = N.KEYS[k] if k < 13 else f'tx{k}'
        if k < 13:
            assert tiers == [[v.trp[t] for t in tier] for tier in N.TIERS[key]]
        first = 234+6*k if k < 13 else 539+6*(k-13)
        for offset, kind in enumerate(('h1', 'h2', 'h3', 'v', 'h1b', 'h1c')):
            row = pt[first+offset]
            assert row[0] == f'pt_nfr_{key}_{kind}'
            values = [int(x) for x in row[6:] if x != '-1']
            items = values[::4]
            if offset in (0, 4, 5):
                want = tiers[1] if len(tiers[1]) <= 6 else tiers[1][(0, 4, 5).index(offset)::3]
            elif offset == 3:
                top = tiers[2][:3]
                want = top+tiers[1][:6-len(top)]
            else:
                want = tiers[offset+1][:6]
            assert items == want and all(0 < a <= b for a, b in zip(values[1::4], values[2::4]))
        rows.append(current)
        if k >= 13:
            for i, (t, j) in enumerate(current):
                shared[t].append((k, i, j))
    assert len({t for group in rows for t, _ in group}) == 269 and sum(map(len, rows)) == 292
    common = {t: group for t, group in shared.items() if len(group) > 1}
    assert len(shared) == 119 and len(common) == 12
    print('현행 병영 128탭 292행 269종, 증원 틀 78+114 대조')
    return common


def prices(g, common):
    v = g.vm
    for k in range(32):
        g.open(k)
        cost = g.run('cost', g.slot(N.ROWT))
        assert cost > 0
        start = v.gold
        g.type(1)
        g.press(30)
        assert start-v.gold == cost and g.left(k) == [69, 30, 12, 3]
        assert g.slot(base(k)+C.PAID) == 1 and g.slot(base(k)) == 300
        g.neutral(k)
        assert g.left(k) == [0]*4 and g.run('can', k) == 2
        g.nation(k)
        assert g.left(k) == [69, 30, 12, 3] and g.slot(base(k)) == 300
    paid = sum(g.slot(base(k)+C.PAID) for k in range(13))
    for t, pair in common.items():
        assert len(pair) == 2
        for k, row, j in pair:
            g.open(k)
            cost = g.run('cost', t)
            gold = v.gold
            have = v.members[g.main].get(t, 0)
            prev = {a: g.left(a) for a, _, _ in pair}
            g.set(N.ROWN+row, 1)
            assert g.run('buy', k) == 1 and v.members[g.main][t] == have+1
            assert gold-v.gold == cost > 0
            prev[k][j] -= 1
            assert all(g.left(a) == expected for a, expected in prev.items()), (t, pair, k)
    assert paid == sum(g.slot(base(k)+C.PAID) for k in range(13)) == 13
    assert all(g.left(k) == [69, 30, 12, 3] for k in range(13))
    print('32세력 병영 1명 결제와 몰락·재건 후 잔량, 공용 12종 양국 24회 연속 결제 확인')


def status(g):
    v = g.vm
    for first in (0, 13, 26):
        g.set(780, first)
        g.neutral(first)
        g.relation(first+1, 19)
        screen = g.show(U.STATUS)
        assert '국가일 때만 모집' in screen and '봉신 또는 관계 20 필요' in screen
        v.s('nfr_off', 1)
        assert '모집 정지' in g.show(U.STATUS)
        v.s('nfr_off', 0)
        v.s('nfr_free', 1)
        v.s('nfr_cheat', 1)
        g.show(U.STATUS)
        g.press(0, U.STATUS)
        assert g.slot(N.SEL) == first and '무료 모집 중' in g.show()
        g.press(31)
        assert v.opened[-1] == U.STATUS and g.slot(780) == first
        g.nation(first)
        g.relation(first+1, 20)
        v.s('nfr_cheat', 0)
        assert g.run('can', first) == 0 and v.g('nfr_free') == 0
    print('13·13·6 현황 자격, 정지 및 무료 병영 복귀 확인')


def inspect_status(g):
    v = g.vm
    for k, p, rel in [(26, 300, 80), (31, 150, 60)]:
        g.run('cheat_pts', k, p, 0)
        g.relation(k, rel)
        g.set(base(k)+14, 1)
    for k in range(32):
        g.left(k)  # 기존 현황이 처음 조회할 때 실행하는 168시간 자동 갱신을 먼저 마친다.
    gold, members = v.gold, dict(v.members[g.main])
    before = [[g.slot(base(k)+i) for i in range(16)] for k in range(32)]
    g.set(780, 0)
    g.show(U.STATUS)
    for first in (13, 26, 0):
        g.press(13+first//13, U.STATUS)
        rows = min(13, 32-first)
        assert '나라 선택 · 기록' in g.show(U.STATUS) and g.slot(C.FOCUS) == first
        assert all(g.slot(C.NAME_BTN+i) == -1 for i in range(rows, 13))
        for row in range(rows-1, -1, -1):
            k = first+row
            ov = g.slot(C.NAME_BTN+row)
            assert v.ovpos[ov] == (150, 563-30*row) and v.ovsize[ov] == (180, 26)
            g.press(C.NAME_BTN+row-N.UI, U.STATUS)
            assert v.opened == [U.STATUS] and g.slot(C.FOCUS) == k
            visible = g.show(U.STATUS)
            assert g.slot(780) == first and '최근 점수 변동' in visible and '이 병영 누적' in visible
            assert v.ovcol[g.slot(C.NAME_BTN+row)] == 0x610808
            assert sum(v.ovcol.get(g.slot(C.NAME_BTN+r)) == 0x610808 for r in range(rows)) == 1
            title = (76, 353) if first == 26 else (388, 165)
            assert any(v.ovpos[i] == title and msg.startswith(v.N['fac'][g.F(k)]+' ')
                       for i, (_, msg, *_) in v.overlays.items() if msg)
            if k == 26:
                assert all(t in visible for t in ('수호자  300점', '관계 80', '주간 제한 없음', '+300 / - / -'))
            if k == 31:
                assert all(t in visible for t in ('지휘관  150점', '관계 60', '장군까지 70점', '+150 / - / -'))
            for i, (_, msg, *_) in v.overlays.items():
                if not msg:
                    continue
                x, y = v.ovpos[i]
                if y in (353, 316, 279, 233, 202, 150, 165, 140, 115, 90) and x in (76, 500, 370, 388):
                    assert y > 190 or x >= 370
                    assert all(x+text_width(line)*v.ovsize[i][0]/1000 <= 950 for line in msg.split('^')), msg
    assert before == [[g.slot(base(k)+i) for i in range(16)] for k in range(32)]
    assert gold == v.gold and members == v.members[g.main]
    print('현황 32개 나라 이름 버튼, 페이지·선택색·하단 글자 폭·한과 주의 조건과 기록·무결제 확인')


def notices(g):
    v = g.vm
    for k in (0, 12, 13, 31):
        g.run('cheat_pts', k, 29, 0)
        g.run('add', k, 1, 1, 2 if k in (12, 31) else 0)
    assert not v.dialogs
    for k in (0, 13, 12, 31):
        old = len(v.dialogs)
        v.hours += 1
        v.regs.update({0: 70, 1: 71, 2: 72})
        g.run('tell')
        g.run('tell')
        assert len(v.dialogs) == old+1 and v.N['fac'][g.F(k)] in v.dialogs[-1]
        assert '동지로' in v.dialogs[-1] and '30' in v.dialogs[-1]
        assert [v.regs[i] for i in range(3)] == [70, 71, 72]
    assert all(g.slot(base(k)+N.HOLD) == 0 for k in range(32))
    assert v.tslots[v.trp['trp_tx32_ext'], 801] == 0
    k = 31
    g.run('cheat_pts', k, 298, 0)
    g.run('add', k, -2, 0, 0)
    g.run('gift', g.F(k), 3000, 0)
    text = g.open(k)
    assert '수호자까지 1점 남음 (300점)' in text and '+3 / -2 / +268' in text, text
    g.run('add', k, 1, 0, 0)
    g.relation(k, 79)
    assert '관계 80 이상' in g.show()
    g.relation(k, 80)
    assert '주간 제한 없음' in g.show()
    g.run('add', k, -400, 1, 0)
    g.run('add', k, -5, 1, 0)
    assert '-300 / +1 / +3' in g.show() and g.slot(base(k)) == 0
    print('지도 알림 4건 순서·시각 중복 방지, 점수 하한과 최근 3회 이력 확인')


def reinforcements(g, dst):
    v = g.vm
    for k in range(32):
        first = 234+6*k if k < 13 else 539+6*(k-13)
        for roll, off in [(0, 0), (1, 4), (49, 5), (50, 1), (84, 1), (85, 2), (99, 2)]:
            v.roll = roll
            assert g.run('hero_pt', k) == first+off, (k, roll, off)
        v.s('nfr_d_h1', 30)
        v.s('nfr_d_h2', -15)
        assert g.run('hero_pt', k) == first+1
        v.s('nfr_d_h1', 0)
        v.s('nfr_d_h2', 0)
        if k == 12:
            continue
        f = g.F(k)
        h, a = g.get(k, 2), g.get(k, 8)
        v.fac_of[h] = v.fac_of[a] = f
        p = g.lord_party(h, fac=f)
        counts = g.left(k)
        assert g.run('pick', p, h, 1) == first+2, (k, h)
        v.tslots[h, 8] = p+1
        assert g.run('pick', p, h, 1) == 1
        v.tslots[h, 8] = -1
        for prison in (g.main, g.t0):
            v.parties[prison]['pris'][h] = 1
            assert g.run('pick', p, h, 1) == 1
            del v.parties[prison]['pris'][h]
        v.members[p].clear()
        assert g.run('pick', p, h, 1) == 1
        v.members[p][h] = 1
        v.party_fac[p] = g.F((k+1)%32)
        assert g.run('pick', p, h, 1) == 1
        v.party_fac[p] = f
        assert g.run('pick', p, h, 1) == first+2
        v.members[p] = {a: 1}
        v.roll = 9
        assert g.run('pick', p, a, 1) == first+3, (k, a)
        v.roll = 10
        assert g.run('pick', p, a, 1) == 1 and counts == g.left(k)
    g.put(12, D.HEAL, 1)
    templates = W.read_lines(dst/'party_templates.txt')
    expected = []
    for key in N.FIELD_PT:
        required = N.template_min(templates, key)
        pt = v.N['pt'].index(key)
        expected.append(g.lord_party(-1, 0, g.F(12), pt, required-1))
        g.lord_party(-1, 0, g.F(12), pt, required)
        g.lord_party(-1, 0, g.F(13), pt, required-1)
    v.asked.clear()
    g.run('field', 12)
    assert sorted(p for p, _ in v.got('party_add_template')) == expected
    print('32세력 증원 비율 50/35/15·80/20/0, 포로·귀속·복귀, 이단자 3개 야전 틀 결원 확인')


def mixed(g):
    k = 31
    v = g.vm
    g.relation(k, 80)
    before = [g.slot(base(k)+3+i) for i in range(4)]
    start, total = v.gold, 0
    g.open(k)
    for j in range(4):
        g.press(j)
        g.show()
        troop = next(t for t, tier in g.rows() if tier == j)
        total += g.run('cost', troop)
        assert f'요청 {j+1}명' in g.type(1)
    assert total > 0 and f'모집 ({total} 디나르)' in g.visible()
    g.press(30)
    assert start-v.gold == total and g.left(k) == [-1]*4
    assert all(g.slot(N.ROWN+i) == 0 for i in range(len(g.rows())))
    g.relation(k, 79)
    assert g.left(k) == [quota-used-1 for quota, used in zip([140, 60, 24, 6], before)]
    print('유료 4탭 혼합 합계 및 관계 80→79에서 주간 사용량 보존 확인')


def transactions(g):
    v = g.vm
    k = 0
    g.run('cheat_pts', k, 100, 0)
    g.set(base(k)+2, v.hours-167)
    g.set(base(k)+3, 0)
    g.set(base(k)+C.PAID, 0)
    assert '1시간 뒤 한도 초기화' in g.open(k)
    t1, t2 = [t for t, j in g.rows() if j == 0]
    # D246~255 시험만 두 단가의 원래 레벨과 기마 플래그를 모사한다.
    v.level[t1], v.level[t2] = 16, 20
    v.flags[t1] &= ~0x400
    v.flags[t2] |= 0x400
    v.members[g.main], v.free[g.main], v.gold = {}, 4408, 100000
    g.show()
    assert '3744 디나르' in g.type(39, 0)
    assert '4010 디나르' in g.type(39, 1)
    assert '제외 2명' in g.type(39, 3)
    for action in ('cancel', 'esc', 'funds', 'room', 'relation', 'confirm'):
        assert v.gold == 100000 and g.left(k)[0] == 40 and not v.members[g.main]
        assert '4010 디나르' in g.show()
        g.press(30)
        popup = g.show()
        assert '42명 중 40명을 4010디나르' in popup and v.N['fac'][g.F(k)]+' 병영' in popup
        assert g.slot(410) == g.slot(430) == -1 and '가능 인원만 모집' in popup
        if action == 'cancel':
            g.press(47)
        elif action == 'esc':
            v.key = 1
            v.ops(g.panels[U.RECRUIT][1])
            v.key = 0
        else:
            if action == 'funds':
                v.gold = 4009
            elif action == 'room':
                v.free[g.main] = 39
            elif action == 'relation':
                g.relation(k, 19)
            g.press(46)
            if action == 'funds':
                assert v.gold == 4009
                v.gold = 100000
            elif action == 'room':
                v.free[g.main] = 4408
            elif action == 'relation':
                g.relation(k, 20)
        assert g.slot(N.FRESH) == 0
    assert v.gold == 95990 and v.members[g.main] == {t1: 39, t2: 1} and v.free[g.main] == 4368
    assert '유료 40명, 무료 0명' in g.show() and g.slot(430) == g.slot(410) == -1
    assert g.slot(base(k)+3) == 40 and g.slot(base(k)) == 100
    # 같은 총액과 총원, 다른 병종인 무료 견적을 확인 직전에 바꾼다.
    v.s('nfr_cheat', 1)
    v.s('nfr_free', 1)
    v.free[g.main] = 2
    g.open(k)
    g.type(2, 1)
    g.press(30)
    g.show()
    g.set(N.ROWN, 1)
    g.set(N.ROWN+1, 2)
    g.press(46)
    assert '조건이 바뀌었습니다' in v.msgs[-1] and v.members[g.main] == {t1: 39, t2: 1}
    g.show()
    g.press(30)
    g.show()
    v.s('nfr_cheat', 0)
    g.press(46)
    assert v.gold == 95990 and v.free[g.main] == 2 and v.g('nfr_free') == 0
    v.s('nfr_cheat', 1)
    v.s('nfr_free', 1)
    g.open(k)
    g.type(1, 1)
    g.press(30)
    assert '유료 40명, 무료 2명' in g.show() and v.gold == 95990
    v.s('nfr_cheat', 0)
    assert g.left(k)[0] == 0
    v.hours += 1
    v.free[g.main] = 10
    assert g.left(k)[0] == 40
    g.open(k)
    g.type(5, 0)
    v.add_cap[g.main] = 0
    g.press(30)
    assert v.gold == 95990 and g.slot(N.ROWN) == 5 and g.left(k)[0] == 40
    v.add_cap[g.main] = 2
    g.show()
    g.press(30)
    assert v.gold == 95990-192 and g.left(k)[0] == 38 and g.slot(N.ROWN) == 0
    assert '유료 42명, 무료 2명' in g.show()
    print('39+3 요청 → 39+1 합류 및 4010 차감, 취소·Esc·금액·정원·관계·행 변경 방어, 실합류 0·2명 확인')


def sources(g):
    v = g.vm
    heroes = {g.get(k, i) for k in range(13, 32) for i in (2, 3, 4)}
    roles = {v.tslots[v.trp['trp_tx32_ext'], i] for i in range(500, 717)}
    assert len(roles) == 217 and len(heroes) == 57 and heroes <= roles
    assert all(g.run('kind', t) == (1 if t in heroes else 2) for t in roles)
    for fac in (82, 96, 104, 111):
        v.run('dfes_of_fac', fac)
        assert v.regs[0] == -1
    # 16칸의 처음과 끝은 UI 영역과 겹치지 않는다.
    for k in range(32):
        g.set(base(k), 100+k)
        g.set(base(k)+N.WEEK, v.hours-k)
        g.set(base(k)+15, 50+k)
    for first in (0, 13, 26):
        g.set(780, first)
        g.show(U.STATUS)
        for k in range(first, min(32, first+13)):
            g.open(k)
            assert g.slot(780) == first
    for k in range(32):
        assert (g.slot(base(k)), g.slot(base(k)+2), g.slot(base(k)+15)) == (100+k, v.hours-k, 50+k)
        g.run('cheat_pts', k, 300, 0)
        for rel, expected in [(39, [70, 30, 12, 3]), (40, [105, 45, 18, 4]),
                              (59, [105, 45, 18, 4]), (60, [140, 60, 24, 6])]:
            g.relation(k, rel)
            assert g.left(k) == expected
        lord = g.get(k, 8)
        v.fac_of[lord], v.tslots[lord, 2], v.qslots[5, 6] = g.F(k), 2, lord
        g.run('cheat_pts', k, 100, 0)
        for pct, want in [(74, 100), (75, 107), (100, 117), (-1, 112)]:
            v.qmark[5] = 'ok' if pct >= 0 else 'fail'
            g.run('quest_fin', 5, pct)
            g.run('quest_end', 5)
            assert g.slot(base(k)) == want, (k, pct)
        for amount, want in [(999, 112), (1000, 113), (1999, 114), (2000, 116), (50000, 126)]:
            g.run('gift', g.F(k), amount, 0)
            assert g.slot(base(k)) == want, (k, amount)
    foe = g.fac('kingdom_1')
    enemy = g.lord_party(-1, slot0=0, fac=foe)
    v.s('g_enemy_party', enemy)
    for k in range(32):
        g.rel(g.F(k), foe, -10)
    for won, casualties, change in [(1, 29, 1), (1, 30, 2), (1, 600, 10), (0, 30, -2)]:
        v.hours += 1
        v.companions[v.N['p'].index('p_total_enemy_casualties')] = casualties
        previous = [g.slot(base(k)) for k in range(32)]
        g.run('battle', won)
        g.run('battle', won)
        assert all(g.slot(base(k)) == previous[k]+change for k in range(32))
    for k in (0, 12, 13, 25, 26, 31):
        g.relation(k, 0)
        v.party_fac[enemy] = g.F(k)
        v.hours += 1
        previous = g.slot(base(k))
        g.run('battle', 1)
        assert g.slot(base(k)) == previous-30
    print('천현열전 역할 217개, 슬롯 경계·배율 39/40/59/60, 퀘스트·선물·전투 중복과 직접 공격 감점 확인')


def main(dst):
    assert dst and __debug__, '경로 필요, -O 사용 금지'
    v = T.SVM(str(dst))
    g = World(v, dst)
    boundaries(g)
    common = roster(g, dst)
    prices(g, common)
    status(g)
    mixed(g)
    notices(g)
    reinforcements(g, dst)
    transactions(g)
    sources(World(v, dst))
    inspect_status(World(v, dst))
    assert not T.FAIL and not T.TP.bad
    print('PASS campaign_nfr')


if __name__ == '__main__':
    main(TARGET)
