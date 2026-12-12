"""중립 국가 지위·모집(NFR, 23단계 nfr_patch.py) 시험. 사용: py -I -X utf8 test_nfr.py <22단계 출력(체인 출력의 base22)>

1 자료: 등급표(입력에 있음·영웅 아님·네 등급), 지위, 부대 틀 이름.
2 범위: 바뀐 파일, 기존 줄 그대로, 새 기록이 끝에만, 변수 base.
3 해석기: 영웅·가신 보충, 점수·지위, 모집 계산, 화면, 여는 곳.
4 중단 조건: 다시 적용, 22단계 출력이 아님, Modules 아래 출력."""
import os
import shutil
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
SRC = sys.argv[1] if len(sys.argv) > 1 else None
sys.argv = sys.argv[:1]
from wbfmt import read_lines, load_names, parse_block  # noqa: E402
from port_items import KINDS  # noqa: E402
from pf_hooks import sym  # noqa: E402
from pf_settings import txt  # noqa: E402
import nfr_data as NF  # noqa: E402
import dfes_data as D  # noqa: E402
import test_dpl as TP  # noqa: E402

FAIL = []


def check(ok, msg):
    print(('  ok   ' if ok else '  FAIL ') + msg)
    if not ok:
        FAIL.append(msg)


def script_ops(d):
    """스크립트 이름 → 기호 연산 목록."""
    N = load_names(d)
    L = read_lines(os.path.join(d, 'scripts.txt'))
    return {L[k].split()[0]: [sym(o, N, KINDS) for o in parse_block(L[k + 1].split(), 0)[0]] for k in range(2, len(L) - 1) if L[k].split()[1:] == ['-1']}


class VM(TP.VM):
    def extra(self, n, a, v, loc):
        if n == 'quest_get_slot':
            self.put(a[0], self.qslots.get((self.ix(v(1)), v(2)), 0), loc)
            return True
        return super().extra(n, a, v, loc)

    def pts(self, k):
        return self.tslots.get((self.trp[NF.S], NF.FB + NF.FW * k + NF.PTS), 0)

    def set_pts(self, k, x, shown=None):
        self.tslots[(self.trp[NF.S], NF.FB + NF.FW * k + NF.PTS)] = x
        if shown is not None:
            self.tslots[(self.trp[NF.S], NF.FB + NF.FW * k + NF.SHOWN)] = shown


class W(TP.W):
    def nation(self, k):
        F = super().nation(k)
        self.put(k, D.STATE, D.NATION)
        return F

    def neutral(self, k):
        self.put(k, D.STATE, D.NEUTRAL)

    def lord_party(self, leader, slot0=13, fac=None, pt=-1, n=50):
        vm = self.vm
        pid = max([*vm.parties, 3000]) + 1
        vm.parties[pid] = dict(pt=pt, slots={0: slot0}, pris={})
        vm.members[pid] = {leader: 1} if leader >= 0 else {}
        vm.companions[pid] = n
        if fac is not None:
            vm.party_fac[pid] = fac
        return pid


def pt_name(vm, i):
    return vm.N['pt'][i]


def reinforce(out):
    print('3-1 영웅·가신 보충')
    vm = VM(out)
    g = W(vm)
    k = NF.KEY['singal']
    F = g.nation(k)
    orig = vm.N['pt'].index('pt_dfes_singal_a')
    hero, dhero = vm.trp['trp_hero_burilgi'], vm.trp['trp_dpl_h_singal_1']
    vas, pool = vm.trp['trp_dfes_singal_1'], vm.trp['trp_dpl_p_001']
    for t in (hero, dhero, vas, pool):
        vm.fac_of[t] = F
    pid = g.lord_party(hero)

    def pick(roll, leader, slot0=13):
        vm.roll = roll
        vm.parties[pid]['slots'][0] = slot0
        vm.run('nfr_pick', pid, leader, orig)
        return pt_name(vm, vm.regs[0])
    got = [pick(r, hero) for r in (0, 1, 49, 50, 84, 85, 99)]
    want = ['pt_nfr_singal_h1', 'pt_nfr_singal_h1b', 'pt_nfr_singal_h1c'] + ['pt_nfr_singal_h2'] * 2 + ['pt_nfr_singal_h3'] * 2
    check(got == want, f'원작 영웅 50/35/15, 상위는 묶음 셋 중 하나 {got}')
    check(pick(60, dhero) == 'pt_nfr_singal_h2', '외교 새 영웅도 영웅')
    check([pick(9, vas), pick(10, vas)] == ['pt_nfr_singal_v', 'pt_dfes_singal_a'], '가신 10%')
    check(pick(0, pool) == 'pt_nfr_singal_v', '예비 영주도 가신')
    check(pick(0, hero, slot0=2) == 'pt_dfes_singal_a', '주둔군(슬롯 0 = 2)은 그대로')
    vm.s('nfr_off', 1)
    check(pick(0, hero) == 'pt_dfes_singal_a', '끄면 그대로')
    vm.s('nfr_off', 0)
    vm.s('nfr_d_h1', 10)
    check(pick(55, hero) == 'pt_nfr_singal_h1c', '상위 비율 설정 +10 → 난수 55도 상위')
    vm.s('nfr_d_h1', 0)
    vm.s('nfr_d_vassal', 90)
    check(pick(99, vas) == 'pt_nfr_singal_v', '가신 확률 100%')
    vm.s('nfr_d_vassal', 0)
    a = NF.KEY['advent']
    vm.fac_of[vm.trp['trp_dfes_advent_1']] = g.F(a)
    check(pick(0, vm.trp['trp_dfes_advent_1']) == 'pt_dfes_singal_a', '국가가 아닌 세력의 가신은 그대로')
    g.neutral(k)
    check(pick(0, hero) == 'pt_dfes_singal_a', 'pick_fallen: 국가가 무너지면 그대로')

    print('3-2 이단자 야전 부대')
    h = NF.KEY['heretic']
    g.nation(h)
    PL = read_lines(os.path.join(out, 'party_templates.txt'))
    me, ms = NF.template_min(PL, 'pt_eyegrim'), NF.template_min(PL, 'pt_three_seers')
    check(me > 60 and ms > 60, f'야전 틀 최소 인원 {me} {ms}')
    pe = g.lord_party(-1, slot0=0, pt=vm.N['pt'].index('pt_eyegrim'), n=me - 1)
    ps = g.lord_party(-1, slot0=0, pt=vm.N['pt'].index('pt_three_seers'), n=ms)

    def field():
        vm.asked.clear()
        vm.roll = 90
        vm.run('nfr_field', h)
        return [(p, pt_name(vm, t)) for n_, p, t in vm.asked if n_ == 'party_add_template']
    check(field() == [(pe, 'pt_nfr_heretic_h3')], f'원래 틀 최소 인원 아래는 보충, 그 이상은 그대로 {field()}')
    vm.asked.clear()
    vm.run('nfr_field', k)
    check(not vm.asked, '이단자가 아닌 세력 번호는 없음')
    g.neutral(h)
    check(field() == [], '국가가 아니면 없음')


def points(out):
    print('3-4 점수와 지위')
    vm = VM(out)
    g = W(vm)
    k = NF.KEY['singal']
    F = g.nation(k)
    PFI = vm.N['fac'].index('fac_player_faction')
    vm.s('players_kingdom', 0)

    def rel(x):
        vm.relation[(F, PFI)] = vm.relation[(PFI, F)] = x

    def add(d, force=0):
        vm.run('nfr_add', k, d, force)
        return vm.pts(k)
    rel(20)
    vm.msgs.clear()
    check(add(10) == 10 and vm.msgs[-1].endswith('+10 (합계 10)'), f'관계 20: +10 {vm.msgs}')
    rel(19)
    check(add(10) == 10, '관계 19: 그대로')
    vm.s('players_kingdom', F)
    rel(0)
    check(add(5) == 15, '봉신이면 관계 0에서도')
    vm.s('players_kingdom', 0)
    rel(20)
    vm.set_pts(k, 3)
    check(add(-5) == 0 and '-3' in vm.msgs[-1], f'0 아래로 내리지 않음 {vm.msgs[-1]}')
    ranks = []
    for p in (0, 29, 30, 59, 60, 100, 149, 150, 219, 220, 299, 300, 9999):
        vm.set_pts(k, p)
        vm.run('nfr_rank', k)
        ranks.append(vm.regs[0])
    check(ranks == [1, 1, 2, 2, 3, 4, 4, 5, 5, 6, 6, 7, 7], f'지위 경계 {ranks}')
    vm.set_pts(k, 0, shown=0)
    vm.dialogs.clear()
    add(-2)
    s0 = vm.tslots.get((vm.trp[NF.S], NF.FB + NF.FW * k + NF.SHOWN), 0)
    add(10)
    check(not vm.dialogs and s0 == 1, f'처음 점수 변화(알린 지위 0)는 알림 없이 맞춤 {vm.dialogs} {s0}')
    vm.set_pts(k, 25, shown=1)
    vm.dialogs.clear()
    add(10)
    n1 = len(vm.dialogs)
    add(1)
    check(n1 == 1 and len(vm.dialogs) == 1 and '동지' in vm.dialogs[0], f'지위 바뀔 때만 알림 창 {vm.dialogs}')
    vm.run('nfr_can', k)
    check((vm.regs[0], vm.regs[1], vm.regs[2]) == (0, 20, 2), f'nfr_can 가능·관계·지위 {vm.regs[0], vm.regs[1], vm.regs[2]}')
    rel(5)
    vm.run('nfr_can', k)
    check((vm.regs[0], vm.regs[2]) == (3, 0), 'nfr_can 조건 미달')
    vm.set_pts(k, 40)
    check(add(-30, 1) == 10, '강제 감점은 조건 미달이어도(국가일 때)')
    vm.s('nfr_d_rel', -20)
    vm.run('nfr_can', k)
    check(vm.regs[0] == 0, '관계 문턱 설정 0')
    vm.s('nfr_d_rel', 0)
    rel(20)
    vm.s('nfr_off', 1)
    vm.run('nfr_can', k)
    check(vm.regs[0] == 1 and add(10) == 10, '끄면 1, 점수 그대로')
    vm.s('nfr_off', 0)
    g.neutral(k)
    vm.run('nfr_can', k)
    check(vm.regs[0] == 2 and add(10) == 10 and add(-30, 1) == 10, 'points_fallen: 국가 아님 → 오르지도 깎이지도 않음, 점수는 남음')
    g.nation(k)

    print('3-5 퀘스트')
    lord = vm.trp['trp_dfes_singal_1']
    vm.fac_of[lord] = F
    vm.tslots[(lord, 2)] = 2
    q = 5
    vm.qslots[(q, 6)] = lord
    vm.set_pts(k, 100, shown=4)
    for pct, want in ((100, 110), (74, 110), (0, 110), (75, 117), (-1, 112)):
        vm.run('nfr_quest', q, pct)
        check(vm.pts(k) == want, f'퀘스트 {pct} → {want} ({vm.pts(k)}, 75% 미만은 없음)')
    vm.tslots[(lord, 2)] = 0
    vm.run('nfr_quest', q, 100)
    check(vm.pts(k) == 112, '영주가 아니면 없음')
    vm.tslots[(lord, 2)] = 2
    vm.fac_of[lord] = g.F(NF.KEY['advent'])
    vm.run('nfr_quest', q, 100)
    check(vm.pts(k) == 112, '국가가 아닌 세력 영주면 없음')

    print('3-6 전투')
    E = vm.N['fac'].index('fac_kingdom_1')
    ep = g.lord_party(-1, slot0=0, fac=E)
    cas = vm.N['p'].index('p_total_enemy_casualties')
    vm.relation[(E, F)] = vm.relation[(F, E)] = -10
    vm.s('g_enemy_party', ep)
    vm.hours = 1000

    def battle(won, n_cas, fresh=True):
        if fresh:
            vm.hours += 1
        vm.companions[cas] = n_cas
        b = vm.pts(k)
        vm.run('nfr_battle', won)
        return vm.pts(k) - b
    vm.set_pts(k, 100, shown=4)
    got = [battle(1, 90), battle(1, 90, fresh=False), battle(1, 600), battle(0, 10)]
    check(got == [4, 0, 10, -2], f'battle_once·승리·최대·패배 {got}')
    vm.relation[(E, F)] = vm.relation[(F, E)] = 5
    check(battle(1, 90) == 0, '전쟁 중이 아닌 상대는 없음')
    vm.party_fac[ep] = F
    rel(0)
    check(battle(1, 90) == -30, '그 나라와 싸움 −30(조건 미달이어도)')
    rel(20)

    print('3-7 선물·기부')
    vm.set_pts(k, 100, shown=4)
    vm.run('nfr_gift', F, 3000)
    a1 = vm.pts(k)
    vm.run('nfr_gift', F, 20000)
    check((a1, vm.pts(k)) == (103, 113), f'선물 3천 +3, 2만 +10 {a1, vm.pts(k)}')
    vm.run('nfr_gift', F, 999)
    check(vm.pts(k) == 113, '1천 미만은 없음')
    t = vm.trp['trp_hero_burilgi']
    vm.gold = 10000
    vm.run('dpl_gift', t, 3000)
    check(vm.regs[0] == 1 and vm.pts(k) == 116 and vm.gold == 7000, f'외교 선물 끝 갈고리, reg0 유지 {vm.regs[0]} {vm.pts(k)}')
    vm.run('dpl_gift', t, 3000)
    check(vm.regs[0] == 0 and vm.pts(k) == 116, '선물 실패(7일)면 없음')
    town = g.t0
    vm.party_fac[town] = F
    vm.run('dpl_donate', town)
    check(vm.pts(k) == 118 and vm.gold == 5000, f'기부 2천 +2 {vm.pts(k)}')
    vm.run('dpl_donate', town)
    check(vm.pts(k) == 118, '기부 실패(7일)면 없음')


def recruit(out):
    print('3-8 주간 한도')
    vm = VM(out)
    g = W(vm)
    k = NF.KEY['advent']
    F = g.nation(k)
    PFI = vm.N['fac'].index('fac_player_faction')
    vm.s('players_kingdom', 0)
    St = vm.trp[NF.S]
    vm.hours = 5000

    def setup(rank, rel):
        vm.relation[(F, PFI)] = vm.relation[(PFI, F)] = rel
        vm.set_pts(k, NF.RANKS[rank - 1], shown=rank)

    def left(rank, rel):
        setup(rank, rel)
        out_ = []
        for t in range(4):
            vm.run('nfr_left', k, t)
            out_.append(vm.regs[0])
        return out_
    got = {(r, rel): left(r, rel) for r, rel in ((1, 20), (2, 39), (3, 20), (4, 45), (6, 60), (7, 79), (7, 80))}
    want = {(1, 20): [10, 0, 0, 0], (2, 39): [20, 0, 0, 0], (3, 20): [30, 6, 0, 0], (4, 45): [60, 18, 0, 0], (6, 60): [120, 48, 16, 0],
            (7, 79): [140, 60, 24, 6], (7, 80): [-1, -1, -1, -1]}
    check(got == want, f'한도(지위·관계 배율·무제한) {got}')
    vm.s('nfr_free', 1)
    vm.s('nfr_cheat', 1)
    check(left(1, 0) == [-1] * 4, '무료 모드는 무제한')
    vm.s('nfr_cheat', 0)
    check(left(1, 0) == [0] * 4 and vm.g('nfr_free') == 0, 'NFR 치트가 꺼지면 무료도 꺼짐(조건대로)')
    vm.s('nfr_free', 1)
    vm.run('nfr_cost', vm.trp[NF.TIERS['advent'][1][0]])
    check(vm.regs[0] > 0 and vm.g('nfr_free') == 0, 'NFR 치트가 꺼지면 값도 원래대로')
    vm.s('nfr_free', 1)
    vm.s('cheat_mode', 1)
    check(left(1, 0) == [0] * 4 and vm.g('nfr_free') == 0, '게임 치트 모드만 켜져 있으면 무료가 아님(NFR 치트와 무관)')
    vm.s('cheat_mode', 0)
    vm.s('nfr_cheat', 1)
    vm.s('nfr_free', 0)
    check(left(3, 5) == [0] * 4, '조건 미달은 0')

    print('3-9 주 초기화')
    setup(1, 20)
    base = NF.FB + NF.FW * k
    vm.tslots[(St, base + NF.WEEK)] = vm.hours
    vm.tslots[(St, base + NF.CNT0)] = 7
    vm.hours += 167
    vm.run('nfr_left', k, 0)
    a = vm.regs[0]
    vm.hours += 1
    vm.run('nfr_left', k, 0)
    check((a, vm.regs[0], vm.tslots[(St, base + NF.WEEK)]) == (3, 10, vm.hours), f'167시간 유지, 168시간 초기화 {a, vm.regs[0]}')

    print('3-10 모집')
    main = g.main
    up = vm.trp[NF.TIERS['advent'][1][0]]
    low = vm.trp[NF.TIERS['advent'][0][0]]
    vm.run('nfr_cost', up)
    c_up = vm.regs[0]
    vm.run('nfr_cost', low)
    c_low = vm.regs[0]
    lv = vm.level[up]
    want_c = ((lv + 5) ** 2 + 40) // 5
    check(c_up in (want_c, want_c * 2) and c_low > 0, f'1명 값 = 원본 고용비(레벨, 기마 x2) {c_up} {c_low} 레벨 {lv}')
    vm.s('nfr_free', 1)
    vm.s('nfr_cheat', 1)
    vm.run('nfr_cost', up)
    check(vm.regs[0] == 0, '무료 모드 값 0')
    vm.s('nfr_free', 0)

    def rows(*r):
        for i, (t, n, tier) in enumerate(r):
            vm.tslots[(St, NF.ROWT + i)] = t
            vm.tslots[(St, NF.ROWN + i)] = n
            vm.tslots[(St, NF.ROWG + i)] = tier
        vm.tslots[(St, NF.NROW)] = len(r)

    def buy():
        vm.msgs.clear()
        vm.run('nfr_buy', k)
        return vm.regs[0]
    setup(3, 20)
    vm.tslots[(St, base + NF.WEEK)] = vm.hours
    for t in range(4):
        vm.tslots[(St, base + NF.CNT0 + t)] = 0
    vm.members[main] = {}
    vm.free[main] = 100
    vm.gold = 100000
    rows((up, 3, 1))
    n = buy()
    check(n == 3 and vm.gold == 100000 - 3 * c_up and vm.members[main].get(up) == 3 and vm.tslots[(St, base + NF.CNT0 + 1)] == 3, f'buy: 상위 3명 {n} {vm.msgs}')
    check(vm.tslots[(St, NF.ROWN)] == 0, '모집 뒤 수량 0')
    rows((up, 5, 1))
    n = buy()
    check(n == 3 and vm.members[main][up] == 6 and any('일부' in m for m in vm.msgs), f'주간 한도(남은 3)만 {n} {vm.msgs}')
    vm.tslots[(St, base + NF.CNT0)] = 0
    vm.free[main] = 2
    g0 = vm.gold
    rows((low, 5, 0))
    n = buy()
    check(n == 2 and vm.gold == g0 - 2 * c_low and any('일부' in m for m in vm.msgs), f'buy_capacity: 자리 2 {n}')
    vm.free[main] = 100
    vm.gold = c_low * 2 - 1
    rows((low, 2, 0))
    m0 = dict(vm.members[main])
    n = buy()
    check(n == 0 and vm.gold == c_low * 2 - 1 and vm.members[main] == m0 and any('돈이 모자랍니다' in m for m in vm.msgs), f'buy_gold {vm.msgs}')
    rows((low, 0, 0))
    check(buy() == 0 and any('고르십시오' in m for m in vm.msgs), '고른 것 없음')
    sp = vm.trp[NF.TIERS['advent'][3][0]]
    setup(1, 0)
    vm.s('nfr_free', 1)
    vm.gold = 0
    rows((sp, 4, 3), (up, 2, 1))
    cnt = [vm.tslots.get((St, base + NF.CNT0 + t), 0) for t in range(4)]
    n = buy()
    check(n == 6 and vm.gold == 0 and vm.members[main].get(sp) == 4 and [vm.tslots.get((St, base + NF.CNT0 + t), 0) for t in range(4)] == cnt, f'buy_free: 무료·잠김 무시·수 그대로 {n}')
    vm.s('nfr_free', 0)


KO = ['싱갈 부족', '모험가단', '무법 기사', '농민 반란군', '안개산 부족', '뱀 교단', '자투', '메텐하임 변절자', '베카비아 왕국', '바클레이 제국', '멜리틴 제국', '이단심문단', '이단자들']


class SVM(VM):
    """화면 시험: 원본의 큰 스크립트(거점 넘기기·관계 바꾸기)는 결과만 흉내 낸다."""
    def run(self, name, *args):
        if name == 'give_center_to_faction':
            self.gave.append(args)
            self.party_fac[args[0]] = args[1]
            return
        if name in ('change_player_relation_with_faction', 'set_player_relation_with_faction'):
            P = self.N['fac'].index('fac_player_faction')
            r = args[1] + (self.relation.get((args[0], P), 0) if name.startswith('change') else 0)
            self.relation[(args[0], P)] = self.relation[(P, args[0])] = max(-100, min(100, r))
            return
        return super().run(name, *args)

    def extra(self, n, a, v, loc):
        if n == 'finish_mission':
            self.jumped.append(n)
            return True
        if n == 'get_player_agent_no':
            self.put(a[0], getattr(self, 'agent', -1), loc)
            return True
        return super().extra(n, a, v, loc)


def menu_options(d, m):
    """메뉴 m → (머리 선택지 수, [(선택지, 조건, 문구, 결과)])."""
    L = read_lines(os.path.join(d, 'menus.txt'))
    i = next(k for k, x in enumerate(L) if x.split()[:1] == [m])
    t, out, j = L[i + 1].split(), [], 0
    while j < len(t):
        c, k = parse_block(t, j + 1)
        q, e = parse_block(t, k + 1)
        out.append((t[j], c, t[k], q))
        j = e + 1
    return int(L[i].split()[-1]), out


def entries(src, out):
    print('3-12 여는 곳')
    import nfr_patch as P
    import nfr_ui as U
    from test_oso import Fail
    vm = SVM(out)
    vm.gave = []
    g = W(vm)
    St = vm.trp[NF.S]
    PFI = vm.N['fac'].index('fac_player_faction')
    sl = lambda i: vm.tslots.get((St, i), 0)  # noqa: E731

    def ok(ops):
        vm.opened, vm.jumped = [], []
        try:
            vm.ops(ops)
            return True
        except Fail:
            return False
    n0, o0 = menu_options(src, 'menu_camp_mods')
    n1, o1 = menu_options(out, 'menu_camp_mods')
    ids = [x[0] for x in o1]
    i = ids.index('mno_nfr_camp')
    check(n1 == n0 + 1 == len(o1) and ids[i - 1:i + 2] == ['mno_dfes_camp', 'mno_nfr_camp', 'mno_omcs_camp'] and [x for x in o1 if x[0] != 'mno_nfr_camp'] == o0,
          f'야영 모드 기능: DFES 다음, 나머지 그대로 {ids[i - 1:i + 2]}')
    check(ok(o1[i][3]) and vm.opened == [U.STATUS] and o1[i][2] == txt(P.ENTRY['camp']), '야영 선택지 → 현황')
    a = NF.KEY['advent']
    Fa = g.nation(a)
    vm.s('players_kingdom', 0)
    vm.hours = 5000
    for menu, before, oid, center in P.TOWNS:
        n0, o0 = menu_options(src, menu)
        n1, o1 = menu_options(out, menu)
        ids = [x[0] for x in o1]
        i = ids.index(oid)
        check(n1 == n0 + 1 and ids[i + 1] == before and [x for x in o1 if x[0] != oid] == o0, f'{menu}: {before} 앞, 나머지 그대로')
        c = g.t0 if center == 'current_town' else g.c0
        vm.s(center, c)
        vm.party_fac[c] = Fa
        res = []
        for rel, free, fac, cm in ((30, 0, Fa, 0), (5, 0, Fa, 0), (5, 1, Fa, 1), (30, 0, g.F(NF.KEY['robber']), 0), (5, 1, Fa, 0)):
            vm.relation[(Fa, PFI)] = vm.relation[(PFI, Fa)] = rel
            vm.s('nfr_free', free)
            vm.s('nfr_cheat', cm)
            vm.party_fac[c] = fac
            res.append(ok(o1[i][1]))
        vm.s('nfr_free', 0)
        vm.s('nfr_cheat', 0)
        vm.party_fac[c] = Fa
        vm.relation[(Fa, PFI)] = vm.relation[(PFI, Fa)] = 30
        ok(o1[i][1])
        check(res == [True, False, True, False, False] and vm.strs.get(1) == 'fac_adventurers', f'{oid} 조건: 국가·조건 충족(또는 NFR 치트의 무료)만 {res}')
        check(ok(o1[i][3]) and vm.opened == [U.RECRUIT] and (sl(NF.SEL), sl(NF.FROM), sl(NF.FRESH)) == (a, 2, 1), f'{oid} → 모집 화면(메뉴에서)')
    # 영주 대화
    A = [x for x in read_lines(os.path.join(src, 'conversation.txt'))]
    B = [x for x in read_lines(os.path.join(out, 'conversation.txt'))]
    st = [x for x in read_lines(os.path.join(out, 'dialog_states.txt')) if x.strip()]
    new = [x for x in B if x.startswith('dlga_') and x not in A]
    a_, b_ = [x for x in A if x.strip()], [x for x in B if x.strip()]
    check(int(B[1]) == int(A[1]) + 2 and len(new) == 2 and st[-1] == 'nfr_ask' and b_[2:len(a_)] == a_[2:] and b_[len(a_):] == new, f'대화 2줄 끝에, 상태 nfr_ask {len(new)}')
    dl = {}
    for x in new:
        t = x.split()
        c, j = parse_block(t, 3)
        q, _ = parse_block(t, j + 2)
        dl[t[0]] = (int(t[1]), st[int(t[2])], c, t[j], st[int(t[j + 1])], q)
    ask, ans = dl['dlga_lord_talk:nfr_ask'], dl['dlga_nfr_ask:close_window']
    check(ask[1] == 'lord_talk' and ask[4] == 'nfr_ask' and ans[1] == 'nfr_ask' and ans[4] == 'close_window' and ask[0] & 0x10000 and not ans[0] & 0x10000, '대화 흐름: 영주 대화 → 플레이어 → 영주 답 → 닫기')
    lord = vm.trp['trp_dfes_advent_1']
    vm.fac_of[lord] = Fa
    vm.s('g_talk_troop', lord)
    res = []
    for occ, rel in ((2, 30), (0, 30), (2, 5)):
        vm.tslots[(lord, 2)] = occ
        vm.relation[(Fa, PFI)] = vm.relation[(PFI, Fa)] = rel
        res.append(ok(ask[2]))
    vm.tslots[(lord, 2)] = 2
    vm.relation[(Fa, PFI)] = vm.relation[(PFI, Fa)] = 30
    check(res == [True, False, False], f'대화 조건: 국가 영주 + 점수 조건 {res}')
    L = read_lines(os.path.join(out, 'menus.txt'))
    mi =next(k for k, x in enumerate(L) if x.split()[:1] == [P.OPEN_MENU])
    mops = parse_block(L[mi].split(), 4)[0]
    _, mo = menu_options(out, P.OPEN_MENU)

    # open_back: 장면 안(도시)에서 → 모집 화면 → 돌아오면 도시 메뉴, 지도에서 → 만남 떠나기
    vm.agent = 5
    vm.s('talk_context', 1)  # tc_court_talk
    vm.s('current_town', g.t0)
    ok(ans[5])
    check(vm.jumped == [P.OPEN_MENU, 'finish_mission'] and (sl(NF.SEL), sl(NF.FROM), sl(NF.PEND), sl(NF.BACK)) == (a, 1, 1, vm.N['menu'].index('menu_town')), f'장면 안: 메뉴로 넘기고 임무 끝 {vm.jumped}')
    ok(mops)
    check(vm.opened == [U.RECRUIT] and sl(NF.PEND) == 0 and vm.jumped == [], '대화 뒤 메뉴 → 모집 화면')
    ok(mops)
    check(vm.opened == [] and vm.jumped == ['menu_town'] and sl(NF.BACK) == 0, '돌아오면 도시 메뉴')
    vm.s('current_town', g.c0)
    ok(ans[5])
    check(sl(NF.BACK) == vm.N['menu'].index('menu_castle_outside'), '성 안이면 성 메뉴')
    # 게임 확인(2026-12-09): 지도 만남에서도 get_player_agent_no가 0 이상이고 current_town은 지난 도시로 남는다
    vm.s('talk_context', 2)  # tc_party_encounter
    ok(ans[5])
    check(vm.jumped == [P.OPEN_MENU] and sl(NF.BACK) == 0, '지도 만남(옛 행위자 번호가 남아도): 임무 끝 없음, BACK 0')
    vm.s('talk_context', 14)  # tc_tavern_talk
    ok(ans[5])
    check(vm.jumped == [P.OPEN_MENU, 'finish_mission'] and sl(NF.BACK) == vm.N['menu'].index('menu_castle_outside'), '주점 대화는 장면 안')
    vm.s('talk_context', 3)  # tc_castle_gate
    vm.s('g_encountered_party', g.c0)
    ok(ans[5])
    check(vm.jumped == [P.OPEN_MENU] and sl(NF.BACK) == vm.N['menu'].index('menu_castle_outside'), '성문 대화: 임무 끝 없음, 성 바깥 메뉴로')
    vm.s('g_encountered_party', g.t0)
    ok(ans[5])
    check(sl(NF.BACK) == 0, '성문 대화인데 만난 곳이 성이 아니면 BACK 0')
    vm.s('talk_context', 2)
    ok(ans[5])
    ok(mops)
    ok(mops)
    check(vm.jumped == ['leave_encounter', 'change_screen_return'], '지도 만남: 돌아오면 만남 떠나기')
    vm.tslots[(St, NF.BACK)] = vm.N['menu'].index('menu_town')
    ok(mo[0][3])
    check(vm.jumped == ['menu_town'] and mo[0][0] == 'mno_nfr_open_back', '메뉴의 돌아가기 선택지')


def layout(vm, nm):
    """test_dpl.layout + 게임 버튼 폭 50 이상(PCTF 규칙 50~300. 폭 40이면 엔진이 글자를 줄여 숫자가 안 보였다, 게임 확인 2026-12-09)."""
    TP.layout(vm, nm)
    for ov, o in vm.overlays.items():
        if o[0] == 'create_game_button_overlay' and ov in vm.ovsize:
            check(vm.ovsize[ov][0] >= 50, f'{nm} 버튼 폭 50 미만 {vm.ovsize[ov]} {o[1]}')


def screen(out):
    print('3-11 화면')
    import nfr_ui as U
    vm = SVM(out)
    vm.gave = []
    g = W(vm)
    L = read_lines(os.path.join(out, 'presentations.txt'))
    P_ = {}
    for nm in U.SCREENS:
        i = next(k for k, x in enumerate(L) if x.startswith(nm + ' '))
        P_[nm] = [parse_block(L[i + 1 + k].split(), 1)[0] for k in range(3)]
    STATUS, RECRUIT, SETTINGS, CHEAT = U.SCREENS
    St = vm.trp[NF.S]
    PFI = vm.N['fac'].index('fac_player_faction')
    names = sorted(((n['fac'], KO[k]) for k, n in enumerate(D.NATIONS)), key=lambda x: -len(x[0]))
    vm.tnames = {vm.trp[t]: '멜리틴 충격 보병 대장' for key in NF.KEYS for tier in NF.TIERS[key] for t in tier}
    slot = lambda i: vm.tslots.get((St, NF.UI + i), -1)  # noqa: E731
    sl = lambda i: vm.tslots.get((St, i), 0)  # noqa: E731

    def show(nm):
        for d in (vm.overlays, vm.ovpos, vm.ovsize, vm.ovflag):
            d.clear()
        vm.opened, vm.closed = [], False
        vm.ops(P_[nm][0])
        for o in vm.overlays.values():
            for f, s in names:
                o[1] = o[1].replace(f, s) if o[1] else o[1]
        return [o[1] for o in vm.overlays.values() if o[1]]

    def press(nm, i, v=0):
        vm.opened, vm.closed = [], False
        ov = slot(i)
        check(ov != -1, f'{nm} 요소 {i}')
        vm.ops(P_[nm][2], ov, v)
        return vm.opened

    def kinds(k):
        return [o for o in vm.overlays.values() if o[0] == k]
    a, m = NF.KEY['advent'], NF.KEY['mett']
    Fa, Fm = g.nation(a), g.nation(m)
    vm.relation[(Fa, PFI)] = vm.relation[(PFI, Fa)] = 30
    vm.s('players_kingdom', 0)
    vm.hours = 5000
    vm.set_pts(a, 100, shown=4)
    fb = NF.FB + NF.FW * a
    vm.tslots[(St, fb + NF.WEEK)] = vm.hours - 30
    vm.free[g.main] = 50
    vm.gold = 100000

    # 현황
    t = show(STATUS)
    layout(vm, '현황')
    check('모험가단' in t and '메텐하임 변절자' in t and '정예 전사' in t and t.count('국가') >= 2 and '중립' in t, f'현황 줄 {t[:12]}')
    check(all(slot(k) == -1 for k in range(NF.N)) and slot(21) == -1 and slot(20) != -1, '무료·치트가 아니면 줄 모집·치트 버튼 없음')
    vm.s('nfr_free', 1)
    vm.s('nfr_cheat', 1)
    t = show(STATUS)
    layout(vm, '현황(무료·치트)')
    check(all(slot(k) != -1 for k in range(NF.N)) and slot(21) != -1 and any('어디서나' in x for x in t), '무료 모드: 줄마다 모집 버튼, 치트 버튼')
    check(press(STATUS, m) == [RECRUIT] and (sl(NF.SEL), sl(NF.FROM), sl(NF.FRESH)) == (m, 0, 1), '줄 모집 → 모집 화면(그 나라, 현황에서)')
    show(STATUS)
    check(press(STATUS, 20) == [SETTINGS] and press(STATUS, 21) == [CHEAT], '설정·치트 버튼')
    press(STATUS, 22)
    check(vm.closed, '현황 닫기')
    vm.s('nfr_cheat', 0)
    t = show(STATUS)
    check(all(slot(k) == -1 for k in range(NF.N)) and not any('어디서나' in x for x in t) and vm.g('nfr_free') == 0, 'NFR 치트를 끄면 무료 모집도 꺼짐(줄 버튼 없음)')
    vm.s('cheat_mode', 1)
    show(STATUS)
    check(slot(21) == -1, '게임 치트 모드만으로는 치트 버튼 없음')
    vm.s('cheat_mode', 0)
    vm.s('nfr_off', 1)
    t = show(STATUS)
    check(t.count('국가') == 2 and t.count('중립') == NF.N - 2, f'기능을 꺼도 상태 글자는 DFES 국가 여부 {t.count("국가")}')
    vm.s('nfr_off', 0)

    # 모집
    vm.tslots[(St, NF.SEL)], vm.tslots[(St, NF.FROM)], vm.tslots[(St, NF.FRESH)] = a, 0, 1
    vm.tslots[(St, NF.ROWN + 2)] = 9
    t = show(RECRUIT)
    layout(vm, '모집 일반')
    gen = NF.TIERS['advent'][0]
    check(sl(NF.TAB) == 0 and sl(NF.FRESH) == 0 and sl(NF.ROWN + 2) == 0, 'recruit_fresh: 새로 열면 첫 탭, 수량 비움')
    check(len(kinds('create_number_box_overlay')) == min(len(gen), U.VROWS) and any('일반 40, 상위 12, 최상위 0, 특수 0' in x for x in t), f'일반 줄 상자, 남은 수 {[x for x in t if "남은 수" in x]}')
    check(sum(t.count(c) for c in U.CLASS_NAMES) == len(gen), f'줄마다 병과 하나 {[t.count(c) for c in U.CLASS_NAMES]}')
    cls0 = dict(vm.cls)
    vm.cls.update({vm.trp[x]: 0 for x in gen})
    vm.cls.update({vm.trp[gen[0]]: 2, vm.trp[gen[1]]: 1, vm.trp[gen[2]]: 5})
    t = show(RECRUIT)
    check([t.count(c) for c in U.CLASS_NAMES] == [len(gen) - 3, 1, 1, 1], f'병과 보병·궁병·기병·그 밖 {[t.count(c) for c in U.CLASS_NAMES]}')
    vm.cls = cls0
    t = show(RECRUIT)
    check(any('정예 전사' in x and '관계 30' in x for x in t), '머리: 지위·관계')
    check(press(RECRUIT, 1) == [RECRUIT] and sl(NF.TAB) == 1, '상위 탭')
    t = show(RECRUIT)
    layout(vm, '모집 상위')
    up = NF.TIERS['advent'][1]
    check(len(kinds('create_number_box_overlay')) == min(len(up), U.VROWS), f'상위 줄 {len(up)}')
    j = sl(NF.VIS)
    check(press(RECRUIT, 10, 3) == [RECRUIT] and sl(NF.ROWN + j) == 3 and vm.trp[up[0]] == sl(NF.ROWT + j), '수량 상자 → 줄 수량')
    t = show(RECRUIT)
    vm.run('nfr_cost', vm.trp[up[0]])
    c = vm.regs[0]
    check(any(f'모집 ({3 * c} 디나르)' == x for x in t) and kinds('create_number_box_overlay')[0][2] == 3, f'합계 버튼과 상자 값 {3 * c}')
    check(press(RECRUIT, 30) == [RECRUIT] and vm.members[g.main].get(vm.trp[up[0]]) == 3 and vm.gold == 100000 - 3 * c, '모집 버튼 → 모집')
    vm.tslots[(St, NF.TAB)] = 2
    t = show(RECRUIT)
    layout(vm, '모집 잠김')
    check(not kinds('create_number_box_overlay') and any('지위 5 이상에서 열립니다' in x for x in t), '잠긴 등급: 상자 없음, 여는 지위')
    vm.relation[(Fa, PFI)] = vm.relation[(PFI, Fa)] = 5
    vm.tslots[(St, NF.TAB)] = 0
    t = show(RECRUIT)
    check(not kinds('create_number_box_overlay') and any('관계가 20 이상' in x for x in t), '조건 미달: 상자 없음, 까닭')
    vm.s('nfr_free', 1)
    vm.s('nfr_cheat', 1)
    vm.tslots[(St, NF.TAB)] = 3
    t = show(RECRUIT)
    layout(vm, '모집 무료')
    check(len(kinds('create_number_box_overlay')) == len(NF.TIERS['advent'][3]) and any('무료' in x for x in t), '무료 모드: 특수도 상자')
    vm.s('nfr_free', 0)
    vm.s('nfr_cheat', 0)
    vm.relation[(Fa, PFI)] = vm.relation[(PFI, Fa)] = 30
    vm.tslots[(St, NF.TAB)] = 0
    show(RECRUIT)
    check(press(RECRUIT, 31) == [STATUS], '현황에서 열었으면 닫기 → 현황')
    vm.tslots[(St, NF.FROM)] = 1
    show(RECRUIT)
    check(press(RECRUIT, 31) == [] and vm.closed, '대화·메뉴에서 열었으면 닫기 → 닫힘')
    vm.key = 1
    vm.opened, vm.closed = [], False
    vm.ops(P_[RECRUIT][1])
    check(vm.closed, 'Esc 닫기')
    vm.key = 0

    # 설정
    t = show(SETTINGS)
    layout(vm, '설정')
    cb = kinds('create_check_box_overlay')
    check(len(kinds('create_number_box_overlay')) == len(NF.OPTS) and [x[2] for x in cb] == [1, 0] and any('치트 사용' in x for x in t), f'설정: 상자 10개, 켜기 체크, 치트 체크(꺼짐) {[x[2] for x in cb]}')
    press(SETTINGS, 18, 1)
    c1 = vm.g('nfr_cheat')
    t = show(STATUS)
    check(c1 == 1 and slot(21) != -1 and vm.g('cheat_mode') == 0, '치트 체크 켜기 → 게임 치트 모드 없이 현황에 치트 버튼')
    show(SETTINGS)
    check([x[2] for x in kinds('create_check_box_overlay')] == [1, 1], '치트 체크가 켜진 값으로 보임')
    vm.s('nfr_free', 1)
    press(SETTINGS, 18, 0)
    check((vm.g('nfr_cheat'), vm.g('nfr_free')) == (0, 0), '치트 체크 끄기 → 무료 모집도 끔')
    show(STATUS)
    check(slot(21) == -1, '치트를 끄면 현황의 치트 버튼 없음')
    show(SETTINGS)
    press(SETTINGS, 18, 1)
    vm.s('nfr_free', 1)
    show(SETTINGS)
    press(SETTINGS, 0, 0)
    check(vm.g('nfr_off') == 1, '체크 끄기 → nfr_off 1')
    press(SETTINGS, 0, 1)
    i = [k for k, *_ in NF.OPTS].index('rel') + 1
    press(SETTINGS, i, 30)
    a1 = vm.g('nfr_d_rel')
    press(SETTINGS, i, 999)
    check((vm.g('nfr_off'), a1, vm.g('nfr_d_rel')) == (0, 10, 80), f'설정 값은 기본과의 차, 범위로 자름 {a1, vm.g("nfr_d_rel")}')
    check(press(SETTINGS, 20) == [SETTINGS] and (vm.g('nfr_d_rel'), vm.g('nfr_cheat'), vm.g('nfr_free')) == (0, 0, 0), '기본값(치트·무료도 끔)')
    check(press(SETTINGS, 21) == [STATUS], '설정 닫기 → 현황')

    # 치트
    show(CHEAT)
    check(vm.closed, 'NFR 치트가 꺼져 있으면 바로 닫힘')
    vm.s('cheat_mode', 1)
    show(CHEAT)
    check(vm.closed, '게임 치트 모드만으로는 치트 화면이 열리지 않음')
    vm.s('cheat_mode', 0)
    vm.s('nfr_cheat', 1)
    vm.tslots[(St, NF.CSEL)] = m
    t = show(CHEAT)
    layout(vm, '치트')
    check(not vm.closed and any(x.startswith('메텐하임 변절자: 국가') for x in t), f'치트 머리 {[x for x in t if ":" in x][:3]}')
    check(press(CHEAT, a) == [CHEAT] and sl(NF.CSEL) == a, '나라 고르기')
    show(CHEAT)
    vm.set_pts(a, 100, shown=4)
    press(CHEAT, 25)
    p1 = vm.pts(a)
    press(CHEAT, 26)
    p2 = vm.pts(a)
    press(CHEAT, 27)
    check((p1, p2, vm.pts(a)) == (110, 160, 0), f'점수 +10·+50·0 {p1, p2, vm.pts(a)}')
    vm.dialogs.clear()
    press(CHEAT, 29 + 5)
    check(vm.pts(a) == NF.RANKS[4] and sl(fb + NF.SHOWN) == 5 and not vm.dialogs, '지위 5 바로 정하기(알림 없이)')
    press(CHEAT, 24)
    r1 = vm.relation[(Fa, PFI)]
    press(CHEAT, 22)
    r2 = vm.relation[(Fa, PFI)]
    press(CHEAT, 23)
    check((r1, r2, vm.relation[(Fa, PFI)]) == (80, 90, 80), f'관계 80·+10·-10 {r1, r2}')
    vm.tslots[(St, fb + NF.WEEK)] = vm.hours
    vm.tslots[(St, fb + NF.CNT0 + 1)] = 5
    press(CHEAT, 28)
    check(sl(fb + NF.WEEK) == vm.hours and sl(fb + NF.CNT0 + 1) == 0, '이번 주 한도 초기화')
    press(CHEAT, 29)
    f1 = vm.g('nfr_free')
    press(CHEAT, 29)
    check((f1, vm.g('nfr_free')) == (1, 0), '무료 모집 켜기·끄기')
    r = NF.KEY['robber']
    vm.tslots[(St, NF.CSEL)] = r
    show(CHEAT)
    vm.msgs.clear()
    vm.tslots[(g.hero(r), 8)] = 1
    n_p = len(vm.parties)
    press(CHEAT, 20)
    check(any('부를 수 없습니다' in x for x in vm.msgs) and len(vm.parties) == n_p, '포로인 영웅은 내지 않음')
    vm.tslots[(g.hero(r), 8)] = -1
    rpt = vm.N['pt'].index(D.NATIONS[r]['heroes'][0][1])
    press(CHEAT, 20)
    sp = [p for p, x in vm.parties.items() if x['pt'] == rpt]
    check(len(sp) == 1 and vm.pos[sp[0]] == vm.pos[g.main] and vm.tslot6.get((rpt, 7)) == sp[0] and any('냈습니다' in x for x in vm.msgs), f'중립이고 지도에 없으면 곁에 냄 {sp}')
    vm.parties.pop(sp[0])
    hp = g.party(r, 0)
    vm.pos[hp] = -3000
    press(CHEAT, 20)
    check(vm.pos[hp] == vm.pos[g.main] + 3, '지도에 있으면 곁으로 옮김')
    vm.pos[hp] = vm.pos[g.t0]
    vm.pos[g.main] = vm.pos[g.c0] + 1
    vm.party_fac[g.c0] = vm.party_fac[g.t0]
    press(CHEAT, 21)
    check(g.get(r, D.STATE) == D.NATION and vm.gave == [(g.c0, g.F(r))] and vm.party_fac[g.c0] == g.F(r), f'즉시 건국: 플레이어에게 가장 가까운 거점(영웅 부대 곁 거점이 아님) {vm.gave} {g.get(r, D.STATE)}')
    vm.msgs.clear()
    press(CHEAT, 21)
    check(any('이미 국가' in x for x in vm.msgs) and len(vm.gave) == 1, '이미 국가면 그대로')
    vm.parties.pop(hp)
    vm.msgs.clear()
    n_p = len(vm.parties)
    press(CHEAT, 20)
    check(any('부를 수 없습니다' in x for x in vm.msgs) and len(vm.parties) == n_p, '국가가 된 뒤에는 새로 내지 않음(영주 부대만)')
    vm.s('nfr_cheat', 0)
    n0 = vm.pts(a)
    vm.tslots[(St, NF.CSEL)] = a
    vm.ops(P_[CHEAT][2], slot(26), 0)
    check(vm.pts(a) == n0, 'NFR 치트가 꺼지면 버튼도 무시')


def menu_ops(d, m):
    N = load_names(d)
    t = next(x for x in read_lines(os.path.join(d, 'menus.txt')) if x.split()[:1] == [m]).split()
    return [sym(o, N, KINDS) for o in parse_block(t, 4)[0]]


def hooks(src, out):
    print('3-3 갈고리 자리')
    A, B = script_ops(src), script_ops(out)
    import nfr_patch as P
    ch = sorted(n for n in A if A[n] != B[n])
    check(ch == P.HOOK_SCRIPTS, f'바뀐 원본 스크립트 {ch}')
    b = B['cf_reinforce_party']
    i = b.index('call_script nfr_pick :l0 :l3 :l8')
    check(b[i:i + 5] == ['call_script nfr_pick :l0 :l3 :l8', 'assign :l8 reg0', 'try_begin', 'gt :l8 0', 'party_add_template :l0 :l8'] and b[:i] + b[i + 2:] == A['cf_reinforce_party'],
          '보충: 틀 붙이기 바로 앞, 나머지 그대로')
    check(B['dfes_mend'] == A['dfes_mend'] + ['call_script nfr_field :l0'], 'DFES 하루 보충 끝에 야전 부대')
    check(B['finish_quest'][:3] == A['finish_quest'][:2] + ['call_script nfr_quest :l0 :l1'] and B['finish_quest'][3:] == A['finish_quest'][2:], '퀘스트 성공 머리')
    check(B['fail_quest'][:2] == A['fail_quest'][:1] + ['call_script nfr_quest :l0 -1'] and B['fail_quest'][2:] == A['fail_quest'][1:], '퀘스트 실패 머리')
    check(B['dpl_gift'][:len(A['dpl_gift'])] == A['dpl_gift'] and B['dpl_donate'][1] == 'store_troop_gold :l20 trp_player', '외교 선물·기부 갈고리')
    for m, w in (('menu_total_victory', 1), ('menu_total_defeat', 0)):
        a, b = menu_ops(src, m), menu_ops(out, m)
        check(b == [f'call_script nfr_battle {w}'] + a, f'{m} 머리')


def data(src):
    print('1 자료')
    N = load_names(src)
    err = NF.check(N['trp'], read_lines(os.path.join(src, 'troops.txt')))
    check(err == [], f'등급표 검사 {err[:5]}')
    keep = NF.TIERS['singal'][3]
    NF.TIERS['singal'][3] = ['trp_hero_burilgi', 'trp_no_such']
    e2 = NF.check(N['trp'], read_lines(os.path.join(src, 'troops.txt')))
    NF.TIERS['singal'][3] = keep
    check(any('영웅 병종 trp_hero_burilgi' in x for x in e2) and any('병종 없음 trp_no_such' in x for x in e2), f'검사가 영웅·없는 병종을 잡음 {e2}')
    check(len(NF.TIERS) == 13 and all(len(NF.TIERS[k]) == 4 and all(NF.TIERS[k]) for k in NF.KEYS), '13세력 x 4등급, 빈 칸 없음')
    check(len(NF.PTS_ALL) == 78 and len(set(NF.PTS_ALL)) == 78, '부대 틀 78개(세력마다 6)')
    bad_v, bad_h = [], []
    for k, key in enumerate(NF.KEYS):
        up, top = NF.TIERS[key][1], NF.TIERS[key][2]
        v = NF.template_troops(k, 'v')
        if not (set(v) & set(top)) or not set(v) <= set(up) | set(top) or len(v) > 6:
            bad_v.append(key)
        hs = [NF.template_troops(k, x) for x in ('h1', 'h1b', 'h1c')]
        if sorted({t for h in hs for t in h}) != sorted(up) or any(len(h) > 6 or not h for h in hs):
            bad_h.append(key)
    check(not bad_v, f'가신 정예 틀에 최상위가 들어감(6칸 이하) {bad_v}')
    check(not bad_h, f'상위 틀 묶음 셋을 합치면 상위 전부(묶음마다 6칸 이하) {bad_h}')
    keep = NF.TIERS['advent'][0]
    NF.TIERS['advent'][0] = keep + ['trp_bandit'] * 10
    e3 = NF.check(N['trp'], read_lines(os.path.join(src, 'troops.txt')))
    NF.TIERS['advent'][0] = keep
    check(any('화면 14줄 초과' in x for x in e3), f'한 등급이 화면 줄 수를 넘으면 잡음 {e3[:3]}')
    check(NF.RANKS == sorted(NF.RANKS) and len(NF.RANKS) == len(NF.RANK_NAMES) == len(NF.OPEN) == 7, '지위 7단계')
    check(NF.OPEN == [0, 0, 1, 1, 2, 2, 3], '지위가 여는 등급')
    check(all(h in N['trp'] for h in NF.HEROES) and len(NF.HEROES) == len(set(NF.HEROES)), f'영웅 {len(NF.HEROES)}명이 입력에 있음')
    for a, b in NF.VASSAL_RANGES:
        i, j = N['trp'].index(a), N['trp'].index(b)
        check(i < j and all(N['trp'][x].startswith(a.rsplit('_', 2)[0]) for x in range(i, j)), f'가신 구간 {a}~{b} ({j - i}명)')
    check(all(p in N['pt'] for p in NF.FIELD_PT) and NF.FIELD_KEY == ['heretic'], '이단자 야전 부대 틀')


def files(src, out):
    print('2 범위')
    import nfr_patch as P
    A, B = load_names(src), load_names(out)
    same = [f for f in sorted(os.listdir(src)) if f.endswith('.txt') and f not in P.CHANGED]
    diff = [f for f in same if open(os.path.join(src, f), 'rb').read() != open(os.path.join(out, f), 'rb').read()]
    check(diff == [], f'바꾸지 않는 파일 그대로 {diff}')
    for f in P.CHANGED:
        if f in ('scripts.txt', 'menus.txt'):
            continue      # 원본 스크립트 본문·메뉴는 hooks()·entries()가 본다
        a, b = read_lines(os.path.join(src, f)), read_lines(os.path.join(out, f))
        a = [x for x in a if x.strip()]
        b = [x for x in b if x.strip()]
        cnt = {'troops.txt': [1], 'party_templates.txt': [1], 'variables.txt': [], 'scripts.txt': [1], 'quick_strings.txt': [0], 'presentations.txt': [1],
               'menus.txt': [1], 'conversation.txt': [1], 'dialog_states.txt': []}.get(f, [])
        bad = [i for i, x in enumerate(a) if i not in cnt and i < len(b) and b[i] != x and not getattr(P, 'HOOKED', {}).get(f, lambda *_: False)(x, b[i])]
        check(not bad, f'{f}: 기존 줄 그대로(갈고리 제외) {bad[:3]}')
    for kind in ('trp', 'pt', 'var', 'script', 'qstr', 'prsnt', 'menu'):
        check(B[kind][:len(A[kind])] == A[kind], f'{kind}: 기존 순서 그대로, 끝에 {len(B[kind]) - len(A[kind])}개')
    check(B['trp'][-1] == NF.S and B['trp'].index(NF.S) == len(A['trp']), '보관 병종 번호 = 입력 병종 수')
    check(B['pt'][len(A['pt']):len(A['pt']) + len(NF.PTS_ALL)] == NF.PTS_ALL, f'부대 틀 {len(NF.PTS_ALL)}개가 순서대로')
    check(B['var'].index('nfr_off') == NF.BASE and B['var'][len(A['var'])] == 'nfr_gap_0', '변수 base 3200, 채움 칸')
    L = read_lines(os.path.join(out, 'party_templates.txt'))
    ok = True
    for k, key in enumerate(NF.KEYS):
        for kind, pid in zip(NF.PT_KIND, NF.PT[k]):
            t = next(x for x in L if x.split()[:1] == [pid]).split()
            st = [int(x) for x in t[6:] if x != '-1']
            ids = [B['trp'][st[i]] for i in range(0, len(st), 4)]
            want = NF.template_troops(k, kind)
            lo, hi = NF.stack_size(kind, len(want))
            ok &= ids == want and all(st[i + 1] == lo and st[i + 2] == hi for i in range(0, len(st), 4)) and len(t) == 6 + len(st) + 6 - len(ids)
    check(ok, '틀 병력 = 등급표, 인원 범위, 빈 칸 -1')
    hs = [NF.stack_size(k, n) for k in ('h1', 'h3') for n in (1, 3, 6)]
    check(hs == [(8, 15), (2, 5), (1, 2), (3, 6), (1, 2), (1, 1)], f'틀 인원 {hs}')


def reject(src, tmp):
    print('4 중단 조건')
    import nfr_patch as P
    from port_items import PortError
    once = os.path.join(tmp, 'once')
    P.build(src, once)
    base21 = os.path.join(os.path.dirname(src), 'base21')
    for s, d, why in ((once, os.path.join(tmp, 'twice'), '다시 적용'), (src, os.path.join(tmp, 'Modules', 'x'), 'Modules 아래'),
                      (src, os.path.join(src, 'x'), '입력 안'), (base21, os.path.join(tmp, 'b21'), '21단계 출력')):
        try:
            P.build(s, d)
            check(False, f'거부: {why}')
        except PortError:
            check(True, f'거부: {why}')


def keep(out):
    print('3-8 갈고리가 호출자의 레지스터·문자열을 지킴')
    vm = VM(out)
    g = W(vm)
    k = NF.KEY['singal']
    F = g.nation(k)
    name = vm.N['fac'][F]
    PFI = vm.N['fac'].index('fac_player_faction')
    vm.relation[(F, PFI)] = vm.relation[(PFI, F)] = 20
    vm.s('players_kingdom', 0)
    vm.s('nfr_d_rel', 0)
    lord = vm.trp['trp_dfes_singal_1']
    vm.fac_of[lord] = F
    vm.tslots[(lord, 2)] = 2
    q = 5
    vm.qslots[(q, 6)] = lord
    K1 = vm.N['fac'].index('fac_kingdom_1')
    ep = g.lord_party(-1, slot0=0, fac=K1)
    vm.relation[(K1, F)] = vm.relation[(F, K1)] = -10
    vm.s('g_enemy_party', ep)
    vm.companions[vm.N['p'].index('p_total_enemy_casualties')] = 90
    regs, strs = (111, 222, 333), ('의뢰 영주 이름', '둘째 문자열')

    def call(off, pts, shown, script, *args):
        """→ (reg0~2, 문자열 1·2, 새 알림 줄)."""
        vm.s('nfr_off', off)
        vm.set_pts(k, pts, shown=shown)
        vm.hours += 1
        vm.regs[0], vm.regs[1], vm.regs[2] = regs
        vm.strs[1], vm.strs[2] = strs
        n = len(vm.msgs)
        vm.run(script, *args)
        return (vm.regs[0], vm.regs[1], vm.regs[2]), (vm.strs[1], vm.strs[2]), vm.msgs[n:]
    for off in (0, 1):
        for script, args in (('nfr_quest', (q, -1)), ('nfr_quest', (q, 100)), ('nfr_gift', (F, 3000)), ('nfr_battle', (1,))):
            r, s, m = call(off, 100, 4, script, *args)
            said = m == [] if off else len(m) == 1 and m[0].startswith(name)
            check(r == regs and s == strs and said, f'{"꺼짐" if off else "켜짐"} {script} {args}: reg0~2·문자열 1·2 그대로, 알림 {"없음" if off else "한 줄"} {r} {s} {m}')
        lp = g.lord_party(lord, slot0=13, fac=F)
        r, s, m = call(off, 100, 4, 'nfr_pick', lp, lord, 7)
        want = 7 if off else vm.N['pt'].index('pt_nfr_singal_v')
        check(r == (want, *regs[1:]) and s == strs and m == [], f'{"꺼짐" if off else "켜짐"} nfr_pick: reg0만 돌려줌 {r} {s}')
    vm.dialogs.clear()
    r, s, m = call(0, 29, 1, 'nfr_gift', F, 3000)
    check(len(vm.dialogs) == 1 and name in vm.dialogs[0] and '동지' in vm.dialogs[0] and r == regs and s == strs, f'지위가 바뀌는 선물: 알림 창에 세력·지위 이름, 값은 그대로 {vm.dialogs} {r} {s}')


def main():
    if SRC is None:
        raise SystemExit('사용: py -I -X utf8 tools/wbmerge/test_nfr.py <체인 출력의 base22>')
    data(SRC)
    import nfr_patch as P
    tmp = tempfile.mkdtemp(prefix='nfr_')
    try:
        out = os.path.join(tmp, 'o')
        P.build(SRC, out)
        files(SRC, out)
        reinforce(out)
        points(out)
        keep(out)
        recruit(out)
        screen(out)
        entries(SRC, out)
        hooks(SRC, out)
        reject(SRC, tmp)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    FAIL.extend(TP.bad)      # 해석기 안의 검사(알림 창 문장 고정 등)
    print('기능 시험', '통과' if not FAIL else f'실패 {len(FAIL)}건 {FAIL[:5]}')
    sys.exit(1 if FAIL else 0)


if __name__ == '__main__':
    main()
