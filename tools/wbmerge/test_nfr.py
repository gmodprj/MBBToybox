"""중립 국가 지위·모집(NFR, 23단계 nfr_patch.py) 시험. 사용: py -I -X utf8 test_nfr.py [22단계 출력(기본 build\\sai5\\module)]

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
SRC = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, 'build', 'sai5', 'module')
sys.argv = sys.argv[:1]
from wbfmt import read_lines, load_names, parse_block  # noqa: E402
from port_items import KINDS  # noqa: E402
from pf_hooks import sym  # noqa: E402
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
    got = [pick(r, hero) for r in (0, 49, 50, 84, 85, 99)]
    want = ['pt_nfr_singal_h1'] * 2 + ['pt_nfr_singal_h2'] * 2 + ['pt_nfr_singal_h3'] * 2
    check(got == want, f'원작 영웅 50/35/15 {got}')
    check(pick(60, dhero) == 'pt_nfr_singal_h2', '외교 새 영웅도 영웅')
    check([pick(9, vas), pick(10, vas)] == ['pt_nfr_singal_v', 'pt_dfes_singal_a'], '가신 10%')
    check(pick(0, pool) == 'pt_nfr_singal_v', '예비 영주도 가신')
    check(pick(0, hero, slot0=2) == 'pt_dfes_singal_a', '주둔군(슬롯 0 = 2)은 그대로')
    vm.s('nfr_off', 1)
    check(pick(0, hero) == 'pt_dfes_singal_a', '끄면 그대로')
    vm.s('nfr_off', 0)
    vm.s('nfr_d_h1', 10)
    check(pick(55, hero) == 'pt_nfr_singal_h1', '상위 비율 설정 +10 → 난수 55도 상위')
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
    pe = g.lord_party(-1, slot0=0, pt=vm.N['pt'].index('pt_eyegrim'), n=30)
    ps = g.lord_party(-1, slot0=0, pt=vm.N['pt'].index('pt_three_seers'), n=60)

    def field():
        vm.asked.clear()
        vm.roll = 90
        vm.run('nfr_field', h)
        return [(p, pt_name(vm, t)) for n_, p, t in vm.asked if n_ == 'party_add_template']
    check(field() == [(pe, 'pt_nfr_heretic_h3')], f'인원 30은 보충, 60은 그대로 {field()}')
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
    for pct, want in ((100, 110), (50, 115), (-1, 110)):
        vm.run('nfr_quest', q, pct)
        check(vm.pts(k) == want, f'퀘스트 {pct} → {want} ({vm.pts(k)})')
    vm.tslots[(lord, 2)] = 0
    vm.run('nfr_quest', q, 100)
    check(vm.pts(k) == 110, '영주가 아니면 없음')
    vm.tslots[(lord, 2)] = 2
    vm.fac_of[lord] = g.F(NF.KEY['advent'])
    vm.run('nfr_quest', q, 100)
    check(vm.pts(k) == 110, '국가가 아닌 세력 영주면 없음')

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
    check(left(1, 0) == [-1] * 4, '무료 모드는 무제한')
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
    check(len(NF.PTS_ALL) == 52 and len(set(NF.PTS_ALL)) == 52, '부대 틀 52개')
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
    check(B['pt'][len(A['pt']):len(A['pt']) + 52] == NF.PTS_ALL, '부대 틀 52개가 순서대로')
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


def main():
    data(SRC)
    import nfr_patch as P
    tmp = tempfile.mkdtemp(prefix='nfr_')
    try:
        out = os.path.join(tmp, 'o')
        P.build(SRC, out)
        files(SRC, out)
        reinforce(out)
        points(out)
        recruit(out)
        hooks(SRC, out)
        reject(SRC, tmp)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    FAIL.extend(TP.bad)      # 해석기 안의 검사(알림 창 문장 고정 등)
    print('기능 시험', '통과' if not FAIL else f'실패 {len(FAIL)}건 {FAIL[:5]}')
    sys.exit(1 if FAIL else 0)


if __name__ == '__main__':
    main()
