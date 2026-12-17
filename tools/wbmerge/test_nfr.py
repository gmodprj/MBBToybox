"""중립 국가 지위·모집(NFR, 23단계 nfr_patch.py) 시험. 사용: py -I -X utf8 test_nfr.py <22단계 출력(체인 출력의 base22)>

1 자료: 등급표(입력에 있음·영웅 아님·네 등급), 지위, 부대 틀 이름.
2 범위: 바뀐 파일, 기존 줄 그대로, 새 기록이 끝에만, 변수 base.
3 해석기: 영웅·가신 보충, 점수·지위, 모집 계산, 화면, 여는 곳.
4 중단 조건: 다시 적용, 22단계 출력이 아님, Modules 아래 출력."""
import os
import re
import shutil
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
SRC = sys.argv[1] if len(sys.argv) > 1 else None
sys.argv = sys.argv[:1]
from wbfmt import read_lines, write_lines, load_names, parse_block, block_tokens, TAG_SHIFT, IDX_MASK  # noqa: E402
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
    def reset(self):
        super().reset()
        self.qmark = {}      # 퀘스트 번호 → 'ok'(성공 표시)·'fail'(실패 표시), 없으면 표시 없음
        self.boxraw = []     # 지위 알림 창의 문구 원문(나라마다 다른 문자열 칸)

    def extra_cond(self, n, a, v):
        if n in ('check_quest_succeeded', 'check_quest_failed'):
            return self.qmark.get(self.ix(v(0))) == ('ok' if n == 'check_quest_succeeded' else 'fail')
        return super().extra_cond(n, a, v)

    def extra(self, n, a, v, loc):
        raw = self.qtext[a[0] & IDX_MASK] if n == 'dialog_box' and a[0] >> TAG_SHIFT == 22 else ''
        if raw in [f'{{s{103 + k}}}' for k in range(NF.N)]:
            self.dialogs.append(self.text(a[0]))
            self.boxraw.append(raw)
            check(not re.search(r'\b(faction|troop|party)\d', self.dialogs[-1]), f'지위 알림 창 문장에 링크 없음 {self.dialogs[-1]!r}')
            return True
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
    g.put(h, D.HEAL, 1)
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
    vm.companions[pe] = me
    pn = g.lord_party(-1, slot0=0, pt=vm.N['pt'].index('pt_dpl_h_heretic_1'), n=1)
    check(field() == [(pn, 'pt_nfr_heretic_h3')], f'20단계의 새 영웅(모르테스) 부대도 보충 {field()}')
    vm.companions[pe] = me - 1
    vm.parties.pop(pn)
    mend = []
    for x in (0, 1):
        g.put(h, D.HEAL, x)
        vm.asked.clear()
        vm.run('dfes_mend', h)
        mend.append([pt_name(vm, t) for n_, p, t in [x_ for x_ in vm.asked if x_[0] == 'party_add_template'] if p == pe])
    check(mend == [[], ['pt_nfr_heretic_h3']], f'그 세력의 DFES 하루 보충이 0이면 야전 부대도 보충하지 않음 {mend}')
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
        vm.run('nfr_add', k, d, force, 0)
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

    boxes(out)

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
    got = []
    for d, pct in ((0, 100), (0, 75), (1, 75), (1, 100)):
        vm.s('nfr_d_q_ok', d - NF.DEF['q_ok'])
        vm.set_pts(k, 100, shown=4)
        vm.run('nfr_quest', q, pct)
        got.append(vm.pts(k))
    vm.s('nfr_d_q_ok', 0)
    vm.set_pts(k, 112, shown=4)
    check(got == [100, 100, 101, 101], f'퀘스트 성공 설정 0이면 없음, 1이면 최소 +1 {got}')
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
    foes, ja, ot = [], g.F(NF.KEY['jatu']), g.F(NF.KEY['mett'])
    g.nation(NF.KEY['mett'])
    for e, r in ((vm.N['fac'].index('fac_outlaws'), -10), (ja, -10), (E, -10), (ot, -10), (E, 5)):
        vm.party_fac[ep] = e
        vm.relation[(e, F)] = vm.relation[(F, e)] = r
        foes.append(battle(1, 90))
    check(foes == [0, 0, 4, 4, 0] and vm.fslots.get((ja, D.FAC_ON), 0) == 0, f'전쟁 중인 왕국·국가의 부대만(산적, 국가 아닌 세력, 왕국, 다른 국가, 관계 5인 왕국) {foes}')
    g.neutral(NF.KEY['mett'])
    vm.fslots[(ot, D.FAC_ON)] = 0
    vm.party_fac[ep] = E
    vm.relation[(E, F)] = vm.relation[(F, E)] = -10
    vm.set_pts(k, 100, shown=4)
    got = [battle(0, 90), battle(1, 90, fresh=False), battle(1, 90, fresh=False)]
    check(got == [-2, 4, 0], f'같은 시각·같은 부대라도 승패가 다르면 세고, 같은 결과는 한 번만 {got}')
    vm.party_fac[ep] = F
    rel(0)
    check(battle(1, 90) == -30, '그 나라와 싸움 −30(조건 미달이어도)')
    rel(20)

    print('3-7 선물·기부')
    vm.set_pts(k, 100, shown=4)
    vm.run('nfr_gift', F, 3000, 0)
    a1 = vm.pts(k)
    vm.run('nfr_gift', F, 20000, 0)
    check((a1, vm.pts(k)) == (103, 113), f'선물 3천 +3, 2만 +10 {a1, vm.pts(k)}')
    vm.run('nfr_gift', F, 999, 0)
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


def boxes(out):
    """지위 알림 창: 엔진은 창을 그릴 때 문장을 채우므로 나라마다 제 문자열 칸(103 + 번호)에 문장이 남아 있어야 한다."""
    vm = VM(out)
    g = W(vm)
    ks = [NF.KEY['singal'], NF.KEY['advent'], NF.KEY['heretic']]
    P_ = vm.N['fac'].index('fac_player_faction')
    vm.s('players_kingdom', 0)
    for k in ks:
        F = g.nation(k)
        vm.relation[(F, P_)] = vm.relation[(P_, F)] = 20
        vm.set_pts(k, 29, shown=1)
        vm.run('nfr_add', k, 1, 1, 0)
    left = [vm.strs.get(103 + k, '') for k in ks]
    check(all(vm.N['fac'][g.F(k)] in s for k, s in zip(ks, left)) and len(set(left)) == 3, f'한 프레임에 세 나라 지위가 바뀌어도 문장이 나라마다 남음 {left}')
    check(vm.boxraw == [f'{{s{103 + k}}}' for k in ks], f'창 문구가 나라마다 제 칸을 가리킴 {vm.boxraw}')
    import nfr_logic as LG
    got = [vm.dialogs[-1]]
    vm.set_pts(ks[0], 149, shown=4)
    vm.run('nfr_add', ks[0], 1, 1, 0)
    got.append(vm.dialogs[-1])
    check('지위가 동지로 바뀌었습니다' in got[0] and '지위가 지휘관으로 바뀌었습니다' in got[1] and '(으)로' not in got[0] + got[1], f'지위 이름에 맞는 조사 {got}')
    ro = [dict(LG.TEXTS2).get(f'rkto{i}') for i in range(1, 8)]
    check(ro == ['협력자로', '동지로', '전사로', '정예 전사로', '지휘관으로', '장군으로', '수호자로'] and '(으)로' not in dict(LG.TEXTS)['rank_new'], f'조사를 붙인 지위 이름 {ro}')


def cost(vm, t):
    vm.run('nfr_cost', t)
    return vm.regs[0]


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
    vm.s('nfr_free', 1)
    vm.s('nfr_off', 1)
    vm.run('nfr_left', k, 3)
    check(vm.regs[0] == 0 and vm.g('nfr_free') == 0, f'기능을 끄면 무료 모집도 꺼짐 {vm.regs[0]} {vm.g("nfr_free")}')
    vm.s('nfr_off', 0)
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

    up2 = vm.trp[NF.TIERS['advent'][1][1]]
    num = lambda i: vm.tslots.get((St, NF.ROWN + i), 0)  # noqa: E731
    week = lambda t: vm.tslots.get((St, base + NF.CNT0 + t), 0)  # noqa: E731

    def case(room, gold, *r, cnt=(0, 0, 0, 0)):
        """지위 3·관계 20(한도 30/6/0/0)에서 자리·돈·이번 주 수를 정하고 모집 → (돌려준 수, 문구)."""
        setup(3, 20)
        vm.members[main], vm.free[main], vm.gold = {}, room, gold
        vm.tslots[(St, base + NF.WEEK)] = vm.hours
        for t, x in enumerate(cnt):
            vm.tslots[(St, base + NF.CNT0 + t)] = x
        rows(*r)
        return buy(), list(vm.msgs)
    r = case(0, 100000, (low, 5, 0))
    check(r == (0, ['부대에 남은 자리가 없어 모집하지 못했습니다.']) and num(0) == 5, f'자리 0: 문구 한 줄, 수량 그대로 {r} {num(0)}')
    r = case(100, 100000, (low, 5, 0), cnt=(30, 0, 0, 0))
    check(r == (0, ['이번 주 한도가 남지 않아 모집하지 못했습니다.']) and num(0) == 5, f'한도 0: 문구 한 줄, 수량 그대로 {r} {num(0)}')
    r = case(100, 1, (low, 99, 0))
    check(r[0] == 0 and len(r[1]) == 1 and r[1][0] == f'돈이 모자랍니다. ({30 * c_low} 디나르 필요)' and num(0) == 99, f'돈 부족: 문구 한 줄, 수량 그대로 {r} {num(0)}')
    r = case(2, 100000, (low, 5, 0))
    check(r[0] == 2 and len(r[1]) == 2 and '일부만' in r[1][0] and r[1][1].startswith('2명을 모집했습니다.'), f'자리 2: 일부만 + 모집한 수 두 줄 {r}')
    case(100, 1, (low, 5, 0), (up, 0, 1))
    r = case(100, 100000, (low, 0, 0), (up, 2, 1))
    check(r[0] == 2 and vm.members[main] == {up: 2}, f'돈 부족으로 끝난 모집의 값이 다음 모집에 남지 않음 {r} {vm.members[main]}')
    r = case(2, 100000, (low, 5, 0), (up, 5, 1))
    check(r[0] == 2 and (num(0), num(1)) == (0, 0), f'자리 때문에 0명이 된 줄도 모집 뒤 수량이 비워짐 {r} {num(0), num(1)}')

    vm.add_cap[main] = 2
    r = case(100, 100000, (up, 5, 1))
    check(r[0] == 2 and vm.gold == 100000 - 2 * c_up and week(1) == 2 and r[1][-1].startswith('2명을 모집했습니다.') and num(0) == 0, f'실제로 들어온 2명만 돈·주간 수·알림에 {r} {100000 - vm.gold} {week(1)}')
    r = case(100, 100000, (up, 3, 1), (up2, 1, 1))
    check(r[0] == 3 and vm.gold == 100000 - 2 * c_up - cost(vm, up2) and week(1) == 3, f'줄마다 들어온 수로 셈 {r} {100000 - vm.gold} {week(1)}')
    vm.add_cap[main] = 0
    r = case(100, 100000, (up, 5, 1))
    check(r == (0, ['부대에 남은 자리가 없어 모집하지 못했습니다.']) and vm.gold == 100000 and week(1) == 0 and num(0) == 5, f'한 명도 안 들어오면 실패 문구 한 줄, 돈·주간 수·수량 그대로 {r} {vm.gold} {week(1)} {num(0)}')
    vm.add_cap.clear()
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
        if n == 'overlay_get_val':
            self.put(a[0], self.overlays[v(1)][2], loc)
            return True
        if n == 'overlay_set_display':
            self.hidden.discard(v(0)) if v(1) else self.hidden.add(v(0))
            return True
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
        for v in ('nfr_off', 'nfr_cheat', 'nfr_free'):
            vm.s(v, 1)
        check(not ok(o1[i][1]), f'{oid} 조건: 기능을 끄면 무료 모집이 켜져 있어도 숨김')
        for v in ('nfr_off', 'nfr_cheat', 'nfr_free'):
            vm.s(v, 0)
        check(ok(o1[i][3]) and vm.opened == [U.RECRUIT] and (sl(NF.SEL), sl(NF.FROM), sl(NF.FRESH)) == (a, 2, 1), f'{oid} → 모집 화면(메뉴에서)')
    # 영주 대화
    A = [x for x in read_lines(os.path.join(src, 'conversation.txt'))]
    B = [x for x in read_lines(os.path.join(out, 'conversation.txt'))]
    st = [x for x in read_lines(os.path.join(out, 'dialog_states.txt')) if x.strip()]
    new = [x for x in B if x.startswith('dlga_') and x not in A]
    a_, b_ = [x for x in A if x.strip()], [x for x in B if x.strip()]
    i = next((j for j, x in enumerate(b_) if x.startswith('dlga_lord_talk:nfr_ask ')), -1)
    nxt = b_[i + 1].split()[0] if 0 <= i < len(b_) - 1 else ''
    check(int(B[1]) == int(A[1]) + 2 and len(new) == 2 and st[-1] == 'nfr_ask' and [x for x in b_[2:] if x not in new] == a_[2:] and b_[-1].startswith('dlga_nfr_ask:close_window ')
          and nxt == 'dlga_lord_talk:lord_leave_prison', f'대화 2줄(선택지는 작별 줄 바로 위, 답은 끝), 상태 nfr_ask, 나머지 그대로 {len(new)} 다음 줄 {nxt}')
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
        for d in (vm.overlays, vm.ovpos, vm.ovsize, vm.ovflag, vm.ovcol, vm.ovalpha):
            d.clear()
        vm.opened, vm.closed = [], False
        vm.hidden = set()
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

    def find(s):
        """글에 s가 든 요소 → [(글자색, (x, y), 크기)]."""
        return [(vm.ovcol.get(ov), vm.ovpos[ov], vm.ovsize[ov][0]) for ov, o in vm.overlays.items() if o[1] and s in o[1]]

    def box(i):
        """버튼 요소 i의 (왼쪽 끝, 오른쪽 끝)."""
        x, w = vm.ovpos[slot(i)][0], vm.ovsize[slot(i)][0]
        return x - w // 2, x + w // 2
    RED, MUTED, GREEN = U.O.RED, U.O.MUTED, U.O.GREEN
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
    check('닫기' in t and 'Esc: 닫기' in t, '현황: 화면이 닫히므로 닫기')
    check([c for c, *_ in find('사용 중')] == [GREEN] and '사용 정지' not in t and any('지위 점수가 쌓입니다' in x for x in t), f'현황: 사용 중(초록)과 점수 조건 안내 {find("사용 중")}')
    vm.s('dfes_on', 0)
    t = show(STATUS)
    layout(vm, '현황(DFES 꺼짐)')
    check([c for c, *_ in find('국가화가 꺼져')] == [MUTED] and not any('지위 점수가 쌓입니다' in x for x in t), '현황: DFES가 꺼져 있으면 켜는 곳 안내')
    vm.s('dfes_on', 1)
    vm.s('nfr_free', 1)
    vm.s('nfr_cheat', 1)
    t = show(STATUS)
    layout(vm, '현황(무료·치트)')
    check(all(slot(k) != -1 for k in range(NF.N)) and slot(21) != -1 and any('어디서나' in x for x in t), '무료 모드: 줄마다 모집 버튼, 치트 버튼')
    check([c for c, *_ in find('치트:')] == [MUTED], f'현황: 무료 안내는 흐린 색 {find("치트:")}')
    check(press(STATUS, m) == [RECRUIT] and (sl(NF.SEL), sl(NF.FROM), sl(NF.FRESH)) == (m, 0, 1), '줄 모집 → 모집 화면(그 나라, 현황에서)')
    show(STATUS)
    vm.tslots[(St, NF.RPOP)] = 1
    check(press(STATUS, 20) == [SETTINGS] and sl(NF.RPOP) == 0 and press(STATUS, 21) == [CHEAT], '설정(늘 평소 상태로)·치트 버튼')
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
    check([c for c, *_ in find('사용 정지')] == [MUTED] and '사용 중' not in t, '현황: 기능을 끄면 사용 정지(흐린 색)')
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
    HD = ('병종', '레벨', '병과', '값(디나르)', '수')

    def heads(n):
        h = [[p for ov, p in vm.ovpos.items() if vm.overlays[ov][1] == x] for x in HD]
        row = [p[1] for ov, p in vm.ovpos.items() if vm.overlays[ov][1] == '멜리틴 충격 보병 대장']
        check([len(x) for x in h] == [n] * 5 and {p[1] for x in h for p in x} == {508} and row and max(row) <= 478, f'목록 열 머리 {n}벌(y 508), 줄은 그 아래 {[len(x) for x in h]} {max(row)}')

    def tabs(cur):
        k = [vm.overlays.get(slot(i), ('없음',))[0] for i in range(4)]
        c = [vm.ovcol.get(slot(i)) for i in range(4)]
        check(k == ['create_game_button_overlay'] * 4 and c == [0x610808 if i == cur else None for i in range(4)], f'탭 넷이 모두 버튼, 고른 탭만 짙은 붉은 글자 {k} {c}')
    heads(1)
    tabs(0)
    esc = find('Esc: ')[0]
    check('뒤로' in t and 'Esc: 뒤로' in t and '닫기' not in t, '현황에서 연 병영: 뒤로')
    check(slot(30) == -1, '수량 0이면 결제 버튼 숨김')
    s_ = find('모든 탭에 넣은 수량의 합계입니다.')
    check(len(s_) == 1 and s_[0][0] == MUTED and s_[0][1][1] == 78 and s_[0][1][0] - TP.TD.width('모든 탭에 넣은 수량의 합계입니다.', 800) // 2 >= 493, f'합계가 모든 탭의 수량이라는 안내 {s_}')
    # F06 같은 등급에서 39명과 3명을 요청해도 주간 한도는 40명이다.
    vm.tslots[(St, NF.ROWN)], vm.tslots[(St, NF.ROWN + 1)] = 39, 3
    vm.run('nfr_cost', vm.trp[gen[0]])
    expected = 39 * vm.regs[0]
    vm.run('nfr_cost', vm.trp[gen[1]])
    expected += vm.regs[0]
    t = show(RECRUIT)
    check(box(30) == (460, 760) and esc[1][0] + TP.TD.width('Esc: 뒤로', 800) // 2 < 460, '모집 버튼 폭 300, Esc 간격')
    check(f'모집 ({expected} 디나르)' in t and any('요청 42명' in x and '가능 40명' in x for x in t), 'F06 한도 초과 견적')
    vm.free[g.main] = 0
    press(RECRUIT, 30)
    check(vm.gold == 100000 and sl(NF.ROWN) == 39, 'F06 확정 직전 정원 변경 시 결제 없음')
    show(RECRUIT)
    check(slot(30) == -1, 'F06 정원 0에서 모집 버튼 없음')
    vm.free[g.main] = 50
    vm.tslots[(St, NF.ROWN)], vm.tslots[(St, NF.ROWN + 1)] = 0, 0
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
    heads(2)
    tabs(1)
    j = sl(NF.VIS)
    check(press(RECRUIT, 10, 3) == [RECRUIT] and sl(NF.ROWN + j) == 3 and vm.trp[up[0]] == sl(NF.ROWT + j), '수량 상자 → 줄 수량')
    t = show(RECRUIT)
    vm.run('nfr_cost', vm.trp[up[0]])
    c = vm.regs[0]
    check(any(f'모집 ({3 * c} 디나르)' == x for x in t) and kinds('create_number_box_overlay')[0][2] == 3, f'합계 버튼과 상자 값 {3 * c}')
    vm.tslots[(St, NF.TAB)] = 0
    t = show(RECRUIT)
    check(f'모집 ({3 * c} 디나르)' in t, '다른 탭으로 바꿔도 합계는 그대로')
    vm.tslots[(St, NF.TAB)] = 1
    show(RECRUIT)
    check(press(RECRUIT, 30) == [RECRUIT] and vm.members[g.main].get(vm.trp[up[0]]) == 3 and vm.gold == 100000 - 3 * c, '모집 버튼 → 모집')
    vm.tslots[(St, NF.TAB)] = 2
    t = show(RECRUIT)
    layout(vm, '모집 잠김')
    check(not kinds('create_number_box_overlay') and [c_ for c_, *_ in find('지위 지휘관 이상에서 열립니다.')] == [MUTED], f'잠긴 등급: 상자 없음, 여는 지위 이름(흐린 색) {find("이상에서 열립니다")}')
    vm.relation[(Fa, PFI)] = vm.relation[(PFI, Fa)] = 5
    vm.tslots[(St, NF.TAB)] = 0
    t = show(RECRUIT)
    check(not kinds('create_number_box_overlay') and [c_ for c_, *_ in find('관계가 20 이상')] == [MUTED], '조건 미달: 상자 없음, 까닭(흐린 색)')
    vm.relation[(Fa, PFI)] = vm.relation[(PFI, Fa)] = 30
    vm.tslots[(St, NF.ROWN)], vm.tslots[(St, NF.ROWN + 1)] = 39, 3
    before = vm.gold
    show(RECRUIT)
    press(RECRUIT, 30)
    check(vm.gold == before, 'F06 일부 모집은 확인 전 차감 없음')
    show(RECRUIT)
    if slot(46) >= 0:
        press(RECRUIT, 46)
    got = [vm.members[g.main].get(vm.trp[x], 0) for x in gen[:2]]
    check(got == [39, 1] and sl(fb + NF.CNT0) == 40 and before - vm.gold == expected,
          f'F06 표시 금액과 실제 차감, 한도, 순서 {expected} {before - vm.gold} {got}')
    print(f'F06 39+3 → {got}, 견적 {expected}, 차감 {before - vm.gold}')
    t = show(RECRUIT)
    layout(vm, '모집 한도 다 씀')
    check(slot(30) == -1, 'F06 소진 탭에 모집 버튼 없음')
    check(not kinds('create_number_box_overlay') and [c_ for c_, *_ in find('이번 주 이 등급의 한도를 다 썼습니다.')] == [MUTED], '한도 다 씀: 상자 없음, 까닭(흐린 색)')
    # D246~255의 실제 단가 96·266을 별도 시험 데이터로 재현한다. 비용 스크립트는 그대로 실행한다.
    t1, t2 = (vm.trp[x] for x in gen[:2])
    old = vm.level[t1], vm.level[t2], vm.flags[t1], vm.flags[t2]
    vm.level[t1], vm.level[t2] = 16, 20
    vm.flags[t1] &= ~0x400
    vm.flags[t2] |= 0x400
    vm.members[g.main], vm.free[g.main], vm.gold = {}, 4406, 100000
    vm.tslots[(St, fb + NF.CNT0)] = 0
    vm.tslots[(St, NF.ROWN)], vm.tslots[(St, NF.ROWN + 1)] = 39, 3
    t = show(RECRUIT)
    # 같은 단가와 입력으로 초점 이탈 이벤트 이전의 매 프레임 표시를 검사한다.
    vm.tslots[(St, NF.ROWN)], vm.tslots[(St, NF.ROWN + 1)] = 0, 0
    show(RECRUIT)
    def typing(q1, q2, count, cost):
        vm.overlays[slot(10)][2], vm.overlays[slot(11)][2] = q1, q2
        vm.ops(P_[RECRUIT][1])
        visible = [o[1] for i, o in vm.overlays.items() if i not in vm.hidden and o[1]]
        summary = f'요청 {q1 + q2}명  가능 {count}명  제외 {q1 + q2 - count}명'
        check(not vm.opened and vm.gold == 100000 and not vm.members[g.main], 'F06 입력 중 화면과 잔액 유지')
        if count:
            check(any(summary in s for s in visible) and f'모집 ({cost} 디나르)' in visible and slot(30) >= 0,
                  f'F06 즉시 갱신 {summary} 비용 {cost}')
        else:
            check(slot(30) == -1 and not any('모집 (' in s for s in visible), 'F06 수량을 지우면 결제 숨김')
        return visible
    typing(39, 0, 39, 3744)
    typing(39, 1, 40, 4010)
    typing(39, 3, 40, 4010)
    count_ov = len(vm.overlays)
    typing(0, 0, 0, 0)
    typing(39, 3, 40, 4010)
    check(len(vm.overlays) == count_ov, 'F06 연속 변경 때 요소 재사용')
    # 같은 비용과 총원이어도 클릭 직전 입력 구성이 바뀌면 결제를 보류한다.
    if slot(30) >= 0:
        vm.overlays[slot(11)][2] = 2
        press(RECRUIT, 30)
        check(vm.gold == 100000 and sl(NF.ROWN + 1) == 2, 'F06 결제 직전 재확인')
    vm.tslots[(St, NF.ROWN)], vm.tslots[(St, NF.ROWN + 1)] = 39, 3
    t = show(RECRUIT)
    check('모집 (4010 디나르)' in t and any('제외 2명' in x for x in t), 'F06 D246~255 표시 4010')
    press(RECRUIT, 30)
    t = show(RECRUIT)
    check(vm.gold == 100000 and slot(30) == -1 and slot(10) == -1 and
          any('42명 중 40명' in x and '4010디나르' in x for x in t), 'F06 일부 모집 확인창 수량·금액 일치')
    if slot(47) >= 0:
        layout(vm, '일부 모집 확인')
        press(RECRUIT, 47)
        for action in ('Esc', '정원 변경', '확인'):
            show(RECRUIT)
            check(sl(NF.ROWN) == 39 and sl(NF.ROWN + 1) == 3 and vm.gold == 100000 and
                  not vm.members[g.main] and sl(fb + NF.CNT0) == 0, f'F06 {action} 전 입력·잔액·인원·한도 보존')
            press(RECRUIT, 30)
            show(RECRUIT)
            if action == 'Esc':
                vm.key = 1
                vm.ops(P_[RECRUIT][1])
                vm.key = 0
            else:
                if action == '정원 변경':
                    vm.free[g.main] = 1
                press(RECRUIT, 46)
                vm.free[g.main] = 4406
    check(vm.gold == 95990 and vm.members[g.main] == {t1: 39, t2: 1} and sl(fb + NF.CNT0) == 40,
          f'F06 D246~255 차감 4010, 40명. 남은 금액 {vm.gold}')
    for free in (0, 1):
        vm.s('nfr_cheat', free)
        vm.s('nfr_free', free)
        for room in (0, 1):
            vm.tslots[(St, fb + NF.CNT0)] = 39
            vm.tslots[(St, NF.ROWN)], vm.tslots[(St, NF.ROWN + 1)] = 2, 0
            vm.members[g.main], vm.free[g.main], vm.gold = {}, room, 100000
            t = show(RECRUIT)
            cost = 0 if free else 96
            check((slot(30) >= 0) == bool(room) and (not room or f'모집 ({cost} 디나르)' in t),
                  f'D07 무료 {free}, 자리 {room}, 결제 가능 여부')
            if room:
                press(RECRUIT, 30)
                show(RECRUIT)
                check(slot(46) >= 0 and vm.gold == 100000, 'D07 일부 모집은 확인 대기')
                if slot(46) >= 0:
                    press(RECRUIT, 46)
            check(vm.gold == 100000 - cost * room and sum(vm.members[g.main].values()) == room and
                  sl(fb + NF.CNT0) == 39 + room * (1 - free), f'D07 무료 {free}, 자리 {room}, 차감과 잔여')
    vm.s('nfr_cheat', 0)
    vm.s('nfr_free', 0)
    vm.tslots[(St, NF.ROWN)] = 0
    vm.members[g.main], vm.free[g.main], vm.gold = {}, 4406, 100000
    vm.level[t1], vm.level[t2], vm.flags[t1], vm.flags[t2] = old
    vm.tslots[(St, fb + NF.CNT0)] = 0
    vm.s('nfr_off', 1)
    t = show(RECRUIT)
    check(not kinds('create_number_box_overlay') and [c_ for c_, *_ in find('이 기능이 꺼져 있습니다. (설정)')] == [MUTED], '기능을 끄면: 상자 없음, 까닭(흐린 색)')
    vm.s('nfr_off', 0)
    g.neutral(a)
    vm.fslots[(Fa, D.FAC_ON)] = 0
    t = show(RECRUIT)
    check(not kinds('create_number_box_overlay') and [c_ for c_, *_ in find('이 나라는 지금 국가가 아닙니다.')] == [MUTED], '국가가 아니면: 상자 없음, 까닭(흐린 색)')
    g.nation(a)
    vm.relation[(Fa, PFI)] = vm.relation[(PFI, Fa)] = 5
    vm.s('nfr_free', 1)
    vm.s('nfr_cheat', 1)
    vm.tslots[(St, NF.TAB)] = 3
    t = show(RECRUIT)
    layout(vm, '모집 무료')
    check(len(kinds('create_number_box_overlay')) == len(NF.TIERS['advent'][3]) and [c_ for c_, *_ in find('치트:')] == [MUTED], f'무료 모드: 특수도 상자, 안내는 흐린 색 {find("치트:")}')
    vm.s('nfr_free', 0)
    vm.s('nfr_cheat', 0)
    vm.relation[(Fa, PFI)] = vm.relation[(PFI, Fa)] = 30
    vm.tslots[(St, NF.TAB)] = 0
    show(RECRUIT)
    check(press(RECRUIT, 31) == [STATUS], '현황에서 열었으면 닫기 → 현황')
    vm.tslots[(St, NF.FROM)] = 1
    t = show(RECRUIT)
    check('닫기' in t and 'Esc: 닫기' in t and '뒤로' not in t, '대화·메뉴에서 연 병영: 닫기')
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
    check('완료' in t and 'Esc: 완료' in t and '닫기' not in t, '설정: 완료')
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
    check(vm.g('nfr_off') == 1 and vm.g('nfr_free') == 0, f'체크 끄기 → nfr_off 1, 무료 모집도 끔 {vm.g("nfr_free")}')
    press(SETTINGS, 0, 1)
    i = [k for k, *_ in NF.OPTS].index('rel') + 1
    press(SETTINGS, i, 30)
    a1 = vm.g('nfr_d_rel')
    press(SETTINGS, i, 999)
    check((vm.g('nfr_off'), a1, vm.g('nfr_d_rel')) == (0, 10, 80), f'설정 값은 기본과의 차, 범위로 자름 {a1, vm.g("nfr_d_rel")}')
    vm.s('nfr_free', 1)
    vals = lambda: (vm.g('nfr_d_rel'), vm.g('nfr_cheat'), vm.g('nfr_free'))  # noqa: E731

    def esc():
        vm.key, vm.opened, vm.closed = 1, [], False
        vm.ops(P_[SETTINGS][1])
        vm.key = 0
        return vm.opened
    show(SETTINGS)
    check(vm.ovcol.get(slot(20)) == RED, f'기본값은 붉은 글자 {vm.ovcol.get(slot(20))}')
    r = press(SETTINGS, 20)
    check(r == [SETTINGS] and sl(NF.RPOP) == 1 and vals() == (80, 1, 1), f'기본값을 누르면 값은 그대로, 확인 창 상태 {r} {sl(NF.RPOP)} {vals()}')
    t = show(SETTINGS)
    layout(vm, '설정 확인 창')
    n = [len(kinds(f'create_{x}_overlay')) for x in ('check_box', 'number_box', 'game_button', 'image_button')]
    check(n == [0, 0, 0, 2] and [x for x in t if x in ('설정을 모두 기본값으로 되돌리고 치트 사용을 끕니다.', '확인', '취소')] == ['설정을 모두 기본값으로 되돌리고 치트 사용을 끕니다.', '확인', '취소']
          and slot(20) == slot(21) == -1 and slot(22) != -1 and slot(23) != -1, f'확인 창: 뒤의 칸·버튼 없이 물음과 확인·취소만 {n} {t}')
    check(0 in vm.ovalpha.values(), f'확인 창: 하단 바 띠를 숨김 {vm.ovalpha}')
    r = press(SETTINGS, 23)
    check(r == [SETTINGS] and sl(NF.RPOP) == 0 and vals() == (80, 1, 1), f'취소: 값 그대로 설정 화면으로 {r} {vals()}')
    show(SETTINGS)
    press(SETTINGS, 20)
    show(SETTINGS)
    r = esc()
    check(r == [SETTINGS] and sl(NF.RPOP) == 0 and vals() == (80, 1, 1), f'확인 창의 Esc: 값 그대로 설정 화면으로 {r} {vals()}')
    show(SETTINGS)
    check(esc() == [STATUS], '평소 상태의 Esc → 현황')

    def reset():
        show(SETTINGS)
        press(SETTINGS, 20)
        show(SETTINGS)
        return press(SETTINGS, 22)
    r = reset()
    check(r == [SETTINGS] and sl(NF.RPOP) == 0 and vals() == (0, 0, 0) and vm.g('nfr_off') == 0, f'확인: 기본값(치트·무료도 끔) {r} {vals()}')
    ih = {k: i for i, (k, *_) in enumerate(NF.OPTS, 1)}
    for a_, b_ in (('h1', 'h2'), ('h2', 'h1')):
        show(SETTINGS)
        r1 = press(SETTINGS, ih[a_], 80)
        r2 = press(SETTINGS, ih[b_], 80)
        check((vm.g('nfr_d_h1') + 50, vm.g('nfr_d_h2') + 35) == (80, 20) and SETTINGS in r1 + r2, f'{a_}·{b_} 차례로 80: 최상위는 100 - 상위까지, 줄면 화면을 다시 엶 {vm.g("nfr_d_h1") + 50, vm.g("nfr_d_h2") + 35} {r1} {r2}')
        check(press(SETTINGS, ih['h2'], 20) == [], '줄지 않으면 다시 열지 않음')
        pts = []
        for roll, h2 in ((79, 20), (99, 20), (94, 15), (95, 15)):
            press(SETTINGS, ih['h2'], h2)
            vm.roll = roll
            vm.run('nfr_hero_pt', a)
            pts.append(pt_name(vm, vm.regs[0]).split('_')[-1][:2])
        check(pts == ['h1', 'h2', 'h2', 'h3'], f'비율대로 고름: 80·20이면 특수 0%, 80·15이면 특수 5% {pts}')
        reset()
    vm.s('nfr_d_h1', 30)
    vm.s('nfr_d_h2', 45)
    t = show(SETTINGS)
    check(vm.g('nfr_d_h2') == -15 and [x[2] for x in kinds('create_number_box_overlay')][ih['h2'] - 1] == 20 and any('합은 100을 넘지' in x for x in t), f'옛 세이브의 넘는 값은 화면을 열면 맞춤 {vm.g("nfr_d_h2")}')
    reset()
    show(SETTINGS)
    check(press(SETTINGS, 21) == [STATUS], '설정 완료 → 현황')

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
    check('뒤로' in t and 'Esc: 뒤로' in t and '닫기' not in t, '치트: 뒤로')
    check(all(470 <= box(i)[0] < box(i)[1] <= 950 for i in range(30, 37)), '지위 버튼은 왼쪽 연속 알림 밖')
    xs = [box(i) for i in range(NF.N)]
    check(min(x[0] for x in xs) >= 50 and max(x[1] for x in xs) <= 460, f'세력 버튼 13개가 왼쪽 카드(50~460) 안 {min(x[0] for x in xs)} {max(x[1] for x in xs)}')
    c = [vm.ovcol.get(slot(i)) for i in range(NF.N)]
    check(c == [RED if i == m else None for i in range(NF.N)], f'고른 세력만 붉은 글자 {c}')
    c = [vm.ovcol.get(slot(i)) for i in range(20, 30)]
    check(c == [RED if i in (27, 28) else None for i in range(20, 30)], f'점수 0으로·한도 초기화만 붉은 글자 {c}')
    vm.set_pts(m, 60)
    t = show(CHEAT)
    h_ = find('지위 점수 60')
    check(len(h_) == 1 and h_[0][2] == 800 and any('국가, 전사, 지위 점수 60' in x for x in t), f'치트 머리에 점수로 계산한 지위 이름 {[x for x in t if "지위 점수" in x]}')
    layout(vm, '치트(지위 이름)')
    vm.set_pts(m, 100000)
    show(CHEAT)
    layout(vm, '치트(여섯 자리 점수)')
    vm.set_pts(m, 0)
    show(CHEAT)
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
    cheat_move(out, P_[CHEAT])
    cheat_found(out)
    n0 = vm.pts(a)
    vm.tslots[(St, NF.CSEL)] = a
    vm.ops(P_[CHEAT][2], slot(26), 0)
    check(vm.pts(a) == n0, 'NFR 치트가 꺼지면 버튼도 무시')


def notes(out):
    """V035: 모집·치트 화면 위 알림은 어둡게, 어디서나 뜨는 지위 점수·지위 알림은 두 색을 다 가진다(가르는 것은 colors()가 본다)."""
    print('3-11-2 알림 색')
    TO = TP.TO
    TO.note_check(check, out, 'nfr_', ['nfr_buy', 'nfr_cheat_found', 'nfr_cheat_move', 'prsnt_nfr_recruit'], {'nfr_add': [D.COLOR_NEWS, D.COLOR_BAD, TO.O.NOTE_NEWS, TO.O.NOTE_BAD], 'nfr_tell': [D.COLOR_NEWS, D.COLOR_BAD]})
    news = {'qstr_nfr_bought', 'qstr_nfr_c_moved', 'qstr_nfr_c_spawned', 'qstr_nfr_c_founded'}
    bad_ = [(w, q, c) for w, x in TO.note_colors(out, 'nfr_').items() if w not in ('nfr_add', 'nfr_tell') for q, c in x if c != (TO.O.NOTE_NEWS if q in news else TO.O.NOTE_BAD)]
    check(not bad_, f'알림 색: 한 일은 남색, 안 되는 까닭은 짙은 빨강 {bad_[:4]}')
    got = sorted(TO.note_colors(out, 'nfr_')['nfr_add'])
    up, down = (D.COLOR_NEWS, TO.O.NOTE_NEWS), (D.COLOR_BAD, TO.O.NOTE_BAD)
    want = sorted([('qstr_nfr_pts_up', c) for c in up] + [('qstr_nfr_pts_down', c) for c in down] + [('qstr_nfr_rank_new', c) for c in up + down])
    check(got == want, f'지위 점수·지위 알림: 줄마다 밝은 색·어두운 색 하나씩 {got}')
    got = sorted(TO.note_colors(out, 'nfr_').get('nfr_tell', []))
    check(got == sorted([('qstr_nfr_pts_up', up[0]), ('qstr_nfr_pts_down', down[0]), ('qstr_nfr_rank_new', up[0]), ('qstr_nfr_rank_new', down[0])]), f'지도에서 내는 지위 알림: 밝은 색만 {got}')
    N, calls = load_names(out), {'nfr_add': [], 'nfr_gift': []}
    for _, w, ops in TO.pa.walk(out):
        for o_, a in ops:
            if a and TO.REV.get(o_ & 0x3FFFFFFF) == 'call_script' and N['script'][a[0] & IDX_MASK] in calls:
                calls[N['script'][a[0] & IDX_MASK]].append((w, len(a) - 1))
    check(len(calls['nfr_add']) == 4 and {n for _, n in calls['nfr_add']} == {4}, f'nfr_add 호출은 모두 인자 넷 {calls["nfr_add"]}')
    check(sorted(calls['nfr_gift']) == [('dpl_donate', 3), ('dpl_gift', 3)], f'nfr_gift 호출은 모두 인자 셋 {calls["nfr_gift"]}')


def colors(out):
    """W1·W3(G6): 지위 점수·지위 알림은 양피지 위(메뉴, 외교 화면)에서 어둡게, 지도·대화·전투에서 밝게. 지위가 바뀌면 기록 줄도 하나."""
    print('3-8-2 지위 알림 색과 기록 줄')
    O = TP.TO.O
    UP, DOWN, UPD, DOWND = D.COLOR_NEWS, D.COLOR_BAD, O.NOTE_NEWS, O.NOTE_BAD
    vm = VM(out)
    g = W(vm)
    k = NF.KEY['singal']
    F = g.nation(k)
    PFI, K1 = vm.N['fac'].index('fac_player_faction'), vm.N['fac'].index('fac_kingdom_1')
    vm.relation[(F, PFI)] = vm.relation[(PFI, F)] = 20
    vm.relation[(K1, F)] = vm.relation[(F, K1)] = -10
    vm.s('players_kingdom', 0)
    lord, q, town = vm.trp['trp_dfes_singal_1'], 5, g.t0
    vm.fac_of[lord] = F
    vm.tslots[(lord, 2)] = 2
    vm.qslots[(q, 6)] = lord
    vm.s('g_enemy_party', g.lord_party(-1, slot0=0, fac=K1))
    vm.companions[vm.N['p'].index('p_total_enemy_casualties')] = 90
    vm.party_fac[town] = F
    screen_ = vm.N['prsnt'].index

    def said(script, *args, at=110, shown=4, on=None):
        """→ 이 모드의 알림 [(문구, 색)]. on = 떠 있는 화면."""
        vm.set_pts(k, at, shown=shown)
        vm.hours += 1
        vm.day += 8
        vm.gold = 50000
        vm.active_prsnt = None if on is None else screen_(on)
        vm.msgs.clear()
        vm.msgcol.clear()
        vm.dialogs.clear()
        vm.run(script, *args)
        vm.active_prsnt = None
        return [(m, c) for m, c in zip(vm.msgs, vm.msgcol, strict=True) if '지위' in m]

    def col(*a, **kw):
        return [c for _, c in said(*a, **kw)]
    check([col('nfr_add', k, 5, 0, 1), col('nfr_add', k, -5, 0, 1)] == [[UPD], [DOWND]], '점수 알림: 메뉴면 어두운 색')
    check([col('nfr_add', k, 5, 0, 0), col('nfr_add', k, -5, 0, 0)] == [[UP], [DOWN]], '점수 알림: 메뉴가 아니면 밝은 색')
    check([col('nfr_add', k, x, 0, 0, on='prsnt_dpl') for x in (5, -5)] == [[UPD], [DOWND]], '점수 알림: 외교 화면이 떠 있으면 어두운 색')
    check(col('nfr_add', k, 5, 0, 0, on='prsnt_nfr') == [UP], '점수 알림: 다른 화면은 조건이 아님')
    r = said('dpl_donate', town)
    check([c for _, c in r] == [UPD] and '+2 ' in r[0][0], f'기부(마을·도시 메뉴): 어두운 색 {r}')
    r = [col('nfr_battle', 1), col('nfr_battle', 0)]
    check(r == [[], []], f'승리·패배 메뉴: 바로 알리지 않음(지도로 돌아온 뒤 held()) {r}')
    r = [col('dpl_gift', lord, 3000, on='prsnt_dpl'), col('dpl_gift', lord, 3000)]
    check(r == [[UPD], [UP]], f'선물: 외교 화면에서 어둡게, 대화에서 밝게 {r}')
    r = [col('nfr_quest', q, 100), col('nfr_quest', q, -1)]
    check(r == [[UP], [DOWN]], f'퀘스트: 밝은 색 {r}')
    for d, at, shown, nm, light, dark in ((3, 98, 3, '정예 전사로', UP, UPD), (-3, 101, 4, ' 전사로', DOWN, DOWND)):
        for menu, c in ((0, light), (1, dark)):
            r = said('nfr_add', k, d, 0, menu, at=at, shown=shown)
            check([x for _, x in r] == [c, c] and len(vm.dialogs) == 1 and r[1][0] == vm.dialogs[0] and f'지위가 {nm.strip()} 바뀌었습니다' in r[1][0] and f'지위 점수 {at + d}' in r[1][0],
                  f'지위가 {"오르면" if d > 0 else "내리면"} 창과 같은 문장이 기록 줄에도 하나({"메뉴" if menu else "지도"}) {r} {vm.dialogs}')
    r = said('dpl_donate', town, at=98, shown=3)
    check([c for _, c in r] == [UPD, UPD] and '정예 전사로' in r[-1][0], f'기부로 지위가 오르면 메뉴 위 어두운 기록 줄 {r}')
    r = [(len(said('nfr_add', k, 5, 0, 0)), len(vm.dialogs)), (len(said('nfr_add', k, 5, 0, 0, at=98, shown=0)), len(vm.dialogs))]
    check(r == [(1, 0), (1, 0)], f'지위가 그대로거나 처음 맞출 때(알린 지위 0)는 점수 줄만 {r}')


def held(out):
    """X4(지시서 7): 전투의 점수는 바로 반영하고 알림과 지위 비교는 지도의 한 시간 순환(dfes_tick 끝의 nfr_tell)에서 밝은 색으로 한다."""
    print('3-8-3 전투 뒤 지위 알림은 지도에서')
    UP, DOWN = D.COLOR_NEWS, D.COLOR_BAD
    vm = VM(out)
    g = W(vm)
    k, k2 = NF.KEY['singal'], NF.KEY['mett']
    F, F2 = g.nation(k), g.nation(k2)
    PFI, K1 = vm.N['fac'].index('fac_player_faction'), vm.N['fac'].index('fac_kingdom_1')
    for f in (F, F2):
        vm.relation[(f, PFI)] = vm.relation[(PFI, f)] = 20
    vm.relation[(K1, F)] = vm.relation[(F, K1)] = -10
    vm.relation[(K1, F2)] = vm.relation[(F2, K1)] = 10
    vm.s('players_kingdom', 0)
    vm.s('dfes_ver', 0)      # DFES·외교의 시간 순환은 쉬게 하고 끝에 붙은 호출만 본다
    vm.s('dpl_ver', 0)
    ep = g.lord_party(-1, slot0=0, fac=K1)
    vm.s('g_enemy_party', ep)
    cas, St = vm.N['p'].index('p_total_enemy_casualties'), vm.trp[NF.S]
    cell = lambda f, j=k: vm.tslots.get((St, NF.FB + NF.FW * j + f), 0)  # noqa: E731
    HOLD = getattr(NF, 'HOLD', 7)

    def run(script, *args):
        """→ 이 모드의 새 알림 [(문구, 색)]. 창은 vm.dialogs."""
        vm.msgs.clear()
        vm.msgcol.clear()
        vm.dialogs.clear()
        vm.run(script, *args)
        return [(m, c) for m, c in zip(vm.msgs, vm.msgcol, strict=True) if '지위' in m]

    def fight(won, n=90):
        vm.hours += 1
        vm.companions[cas] = n
        return run('nfr_battle', won), len(vm.dialogs)

    def tick():
        return run('dfes_tick')
    vm.set_pts(k, 100, shown=4)
    r = fight(1)
    check(r == ([], 0) and vm.pts(k) == 104 and cell(HOLD) == 4, f'이긴 직후: 점수는 올랐고 알림은 없음 {r} {vm.pts(k)} {cell(HOLD)}')
    r = tick()
    check(len(r) == 1 and r[0][1] == UP and '+4 (합계 104)' in r[0][0] and cell(HOLD) == 0, f'지도의 한 시간 순환: 밝은 색 한 줄 {r}')
    check(tick() == [], '다음 순환에는 없음')
    vm.set_pts(k, 100, shown=4)
    fight(1), fight(1, 600)
    r = tick()
    check([c for _, c in r] == [UP] and '+14 (합계 114)' in r[0][0], f'두 전투가 이어지면 합친 값으로 한 줄 {r}')
    vm.set_pts(k, 150, shown=5)
    fight(1), fight(0)
    r = tick()
    check([c for _, c in r] == [UP] and '+2 (합계 152)' in r[0][0], f'이기고 지면 합친 값 {r}')
    for at, shown, won, nm, color, tail in ((98, 3, 1, '정예 전사로', UP, '+4 (합계 102)'), (101, 4, 0, ' 전사로', DOWN, '-2 (합계 99)')):
        vm.set_pts(k, at, shown=shown)
        r0 = fight(won)
        s0 = cell(NF.SHOWN)
        r = tick()
        check(r0 == ([], 0) and s0 == shown and [c for _, c in r] == [color, color] and tail in r[0][0] and len(vm.dialogs) == 1 and r[1][0] == vm.dialogs[0]
              and f'지위가 {nm.strip()} 바뀌었습니다' in r[1][0] and cell(NF.SHOWN) == shown + won * 2 - 1, f'지위가 바뀌는 전투: 지도에서 기록 줄과 창이 하나씩 {r0} {r} {vm.dialogs}')
        check(tick() == [] and not vm.dialogs, '지위 알림도 한 번만')
    vm.set_pts(k, 1, shown=1)
    fight(0)
    r = tick()
    check(vm.pts(k) == 0 and len(r) == 1 and '-1 (합계 0)' in r[0][0], f'0에서 막힌 만큼만 알림 {r}')
    vm.party_fac[ep] = F
    vm.set_pts(k, 200, shown=5)
    r0 = fight(1)
    r = tick()
    check(r0 == ([], 0) and vm.pts(k) == 170 and [c for _, c in r] == [DOWN] and '-30 (합계 170)' in r[0][0], f'그 나라와 싸움도 지도에서 {r}')
    vm.party_fac[ep] = K1
    vm.set_pts(k, 100, shown=0)
    r0 = fight(1)
    r = tick()
    check(r0 == ([], 0) and len(r) == 1 and not vm.dialogs and cell(NF.SHOWN) == 4, f'처음 맞출 때(알린 지위 0)는 점수 줄만 {r} {cell(NF.SHOWN)}')
    vm.relation[(K1, F2)] = vm.relation[(F2, K1)] = -10
    vm.set_pts(k, 100, shown=4)
    vm.set_pts(k2, 200, shown=5)
    fight(1)
    r = tick()
    check(len(r) == 2 and '(합계 104)' in r[0][0] and '(합계 204)' in r[1][0] and vm.N['fac'][F] in r[0][0] and vm.N['fac'][F2] in r[1][0], f'두 나라면 나라마다 한 줄 {r}')
    vm.set_pts(k, 100, shown=4)
    fight(1)
    vm.s('nfr_off', 1)
    r = tick()
    vm.s('nfr_off', 0)
    check(r == [] and cell(HOLD) == 0 == cell(HOLD, k2) and tick() == [], f'기능을 끄면 알리지 않고 비우기만 {r}')
    vm.set_pts(k, 100, shown=4)
    check(tick() == [] and cell(NF.SHOWN) == 4, '옛 세이브(빈 칸)는 아무 일도 없음')


def cheat_move(out, scr):
    """치트 `영웅 부대 부르기`: 새 영웅의 부대도 찾고, 새로 낼 때는 DFES 출현 조건을 지킨다(사례마다 새 세계)."""
    def world(key, state=D.NEUTRAL):
        vm = SVM(out)
        vm.gave = []
        g = W(vm)
        k = NF.KEY[key]
        vm.s('nfr_cheat', 1)
        vm.tslots[(vm.trp[NF.S], NF.CSEL)] = k
        g.put(k, D.STATE, state)
        return vm, g, k, vm.N['pt'].index(D.NATIONS[k]['heroes'][0][1])

    def move(vm):
        """→ (늘어난 부대 수, 알림)."""
        n, ov = len(vm.parties), 900
        vm.msgs.clear()
        vm.tslots[(vm.trp[NF.S], NF.UI + 20)] = ov
        vm.ops(scr[2], ov, 0)
        return len(vm.parties) - n, list(vm.msgs)
    vm, g, k, _ = world('singal')
    pid = g.lord_party(vm.trp['trp_dpl_h_singal_1'], slot0=0, fac=g.F(k), pt=vm.N['pt'].index('pt_dpl_h_singal_1'))
    vm.pos[pid] = -3000
    vm.run('nfr_hero_party', k)
    check(vm.regs[0] == pid, f'부르기: 20단계 새 영웅의 부대도 찾음 {vm.regs[0]} {pid}')
    vm, g, k, pt = world('robber')
    vm.tslot6[(pt, 6)] = 1
    r = move(vm)
    check(r[0] == 0 and len(r[1]) == 1 and '부를 수 없습니다' in r[1][0], f'영구 이탈한 영웅은 새로 내지 않음 {r}')
    vm, g, k, pt = world('robber', D.DECLINE)
    r = move(vm)
    check(r[0] == 0 and len(r[1]) == 1 and '부를 수 없습니다' in r[1][0], f'쇠퇴한 세력은 새로 내지 않음 {r}')
    import dpl_data as DD
    got = []
    for base in (0, 1):      # 처치 기록(세력 칸)보다 처치 수가 많으면 내지 않고, 같으면 낸다
        vm, g, k, pt = world('heretic')
        vm.tslots[(g.S, D.BASE + D.W * k + DD.KILL)] = base
        vm.killed[pt] = 1
        got.append(move(vm)[0])
    check(got == [0, 1], f'이단자(야전 세력): 처치 기록을 넘긴 영웅은 새로 내지 않음 {got}')
    for town in (True, False):      # X10(지시서 7): 거점에 들어가 있는 부대는 떼어야 옮겨진다
        vm, g, k, _ = world('singal')
        pid = g.lord_party(vm.trp['trp_dpl_h_singal_1'], slot0=0, fac=g.F(k), pt=vm.N['pt'].index('pt_dpl_h_singal_1'))
        vm.pos[pid], vm.pos[g.main] = -3000, 50
        if town:
            vm.parties[pid]['att'] = g.t0
        seq, real = [], vm.extra

        def extra(n, a, v, loc):      # 떼는 연산이 불린 때의 자리를 적는다(옮기기 앞이어야 한다)
            if n == 'party_detach':
                seq.append((vm.ix(v(0)), vm.pos[pid]))
            return real(n, a, v, loc)
        vm.extra = extra
        r = move(vm)
        check(r[0] == 0 and len(r[1]) == 1 and 'att' not in vm.parties[pid] and seq == ([(pid, -3000)] if town else []) and vm.pos[pid] == 53,
              f'부르기: {"거점에 붙은 부대는 떼고 옮김" if town else "붙어 있지 않으면 떼지 않고 옮김"} {r} {seq} {vm.parties[pid].get("att")} {vm.pos[pid]}')


def cheat_found(out):
    """치트 `즉시 건국`: 플레이어 쪽 거점은 고르지 않고, 실패 문구는 까닭마다 다르다."""
    def world(hero=True):
        vm = SVM(out)
        vm.gave = []
        g = W(vm)
        k = NF.KEY['robber']
        g.neutral(k)
        vm.fslots[(g.F(k), D.FAC_ON)] = 0
        vm.s('nfr_cheat', 1)
        vm.s('dfes_on', 1)
        if hero:
            vm.pos[g.party(k, 0)] = vm.pos[g.t0]
        vm.pos[g.main] = vm.pos[g.c0] + 1
        vm.msgs.clear()
        return vm, g, k

    def near(vm, g, skip):
        return min((c for c in range(g.t0, g.v0) if c not in skip), key=lambda c: abs(vm.pos[c] - vm.pos[g.main]) if c in vm.pos else 99)
    for who in ('fac_player_supporters_faction', 'players_kingdom'):
        vm, g, k = world()
        f = g.PSF if who.startswith('fac_') else g.K[1]
        vm.party_fac[g.c0] = f
        if f != g.PSF:
            vm.s('players_kingdom', f)
        want = near(vm, g, [c for c in range(g.t0, g.v0) if vm.party_fac.get(c, 0) == f])
        vm.run('nfr_cheat_found', k)
        check(vm.gave == [(want, g.F(k))] and vm.party_fac[g.c0] == f, f'즉시 건국: 가장 가까운 거점이 {who} 것이면 그다음 거점 {vm.gave} {want}')
    vm, g, k = world()
    for c in range(g.t0, g.v0):
        vm.party_fac[c] = g.PSF if c % 2 else g.F(k)
    vm.run('nfr_cheat_found', k)
    check(vm.gave == [] and vm.msgs == ['차지할 수 있는 도시나 성이 없습니다.'], f'즉시 건국: 고를 거점이 없으면 문구 한 줄 {vm.msgs}')
    vm, g, k = world(hero=False)
    vm.run('nfr_cheat_found', k)
    check(vm.gave == [] and vm.msgs == ['이 나라의 영웅 부대가 지도에 없습니다. 먼저 영웅 부대 부르기를 누르십시오.'], f'즉시 건국: 영웅 부대가 없으면 부르라는 문구 {vm.msgs}')
    vm, g, k = world()
    vm.s('dfes_on', 0)
    vm.run('nfr_cheat_found', k)
    check(vm.gave == [] and len(vm.msgs) == 1 and '건국하지 못했습니다' in vm.msgs[0], f'즉시 건국: DFES가 꺼져 있으면 건국하지 못함 {vm.msgs}')
    got = []
    for on in ('prsnt_nfr_cheat', None, 'prsnt_dpl'):      # W5(G6): 치트 화면 위의 건국 소식만 어둡게
        vm, g, k = world()
        vm.active_prsnt = None if on is None else vm.N['prsnt'].index(on)
        vm.msgcol.clear()
        vm.run('nfr_cheat_found', k)
        got.append([c for m, c in zip(vm.msgs, vm.msgcol, strict=True) if '건국을 선포했습니다' in m])
    check(got == [[TP.TO.O.NOTE_NEWS], [D.COLOR_NEWS], [D.COLOR_NEWS]], f'건국 소식: 치트 화면 위에서만 어두운 색, 한 줄 {got}')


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
    check(B['dfes_tick'] == A['dfes_tick'] + ['call_script nfr_tell'] and A['dfes_tick'][-2:] == ['end_try', 'call_script dpl_tick'], 'DFES 한 시간 순환 끝에 전투 뒤 지위 알림(블록 밖)')
    check([x for x in B['nfr_battle'] if x.startswith('call_script nfr_add')] == ['call_script nfr_add :l7 :l9 1 2', 'call_script nfr_add :l7 :l9 0 2'], '전투의 점수는 알림을 미룬다(넷째 값 2)')
    check(B['finish_quest'][:3] == A['finish_quest'][:2] + ['call_script nfr_quest_fin :l0 :l1'] and B['finish_quest'][3:] == A['finish_quest'][2:], '퀘스트 성공 머리')
    check(B['fail_quest'][:2] == A['fail_quest'][:1] + ['call_script nfr_quest :l0 -1'] and B['fail_quest'][2:] == A['fail_quest'][1:], '퀘스트 실패 머리')
    check(B['dpl_gift'][:len(A['dpl_gift'])] == A['dpl_gift'] and B['dpl_donate'][1] == 'store_troop_gold :l20 trp_player', '외교 선물·기부 갈고리')
    news = f'display_log_message qstr_dfes_n_found {D.COLOR_NEWS}'
    i = A['dfes_found'].index(news)
    two = ['try_begin', 'is_presentation_active prsnt_nfr_cheat', f'display_log_message qstr_dfes_n_found {TP.TO.O.NOTE_NEWS}', 'else_try_begin', news, 'end_try']
    check(B['dfes_found'] == A['dfes_found'][:i] + two + A['dfes_found'][i + 1:], 'DFES 건국: 소식 한 줄만 두 갈래, 나머지 그대로')
    for m, w in (('menu_total_victory', 1), ('menu_total_defeat', 0)):
        a, b = menu_ops(src, m), menu_ops(out, m)
        check(unmark(b)[0] == [f'call_script nfr_battle {w}'] + a, f'{m} 머리')
    two = {n: sum(o.split()[0] == 'party_stack_get_troop_id' and len(o.split()) == 3 for o in x) for n, x in B.items()}
    check({n: c for n, c in two.items() if c} == {'cf_reinforce_party': 2}, f'둘짜리 묶음 병종 연산은 원본 두 곳뿐 {({n: c for n, c in two.items() if c})}')
    reinforce_run(out)
    quest_ends(out, A, B)
    quest_menus(src, out)


QENDS = {'finish_quest': 3, 'finish_quest_simple': 4, 'end_quest': 2, 'fail_quest': 2, 'abort_quest': 7}      # 퀘스트를 끝내는 스크립트: 점수 갈고리까지의 머리 연산 수
MARK = [f'troop_set_slot {NF.S} 12 1', f'troop_set_slot {NF.S} 12 0']      # 메뉴에서 끝나는 퀘스트 표시(W6)


def qcall(x):
    """기호 연산 x가 퀘스트를 끝내는 스크립트의 직접 호출인지."""
    return x.split()[0] == 'call_script' and x.split()[1] in QENDS


def unmark(ops):
    """→ (표시로 감싼 것을 벗긴 연산, 감싼 호출들)."""
    o_, got, i = [], [], 0
    while i < len(ops):
        if ops[i] == MARK[0] and i + 2 < len(ops) and qcall(ops[i + 1]) and ops[i + 2] == MARK[1]:
            o_.append(ops[i + 1])
            got.append(ops[i + 1])
            i += 3
        else:
            o_.append(ops[i])
            i += 1
    return o_, got


def menu_parts(d):
    """menus.txt의 [(메뉴, 조각 이름, 종류, 기호 연산 또는 낱말, 원래 연산)]. 조각 이름은 메뉴 머리면 '', 선택지면 'mno_…'. 종류: 머리·결과·조건(연산), 글(연산 블록이 아닌 낱말)."""
    N, L, res = load_names(d), read_lines(os.path.join(d, 'menus.txt')), []
    words = lambda x: [w for w in x.split(' ') if w]  # noqa: E731
    S_ = lambda ops: [sym(o, N, KINDS) for o in ops]  # noqa: E731
    for i in range(2, len(L) - 1):
        t = words(L[i])
        if not t or not t[0].startswith('menu_'):
            continue
        ops, j = parse_block(t, 4)
        res += [(t[0], '', '머리', S_(ops), ops), (t[0], '', '글', t[1:4], None)]
        o, j, n = words(L[i + 1]), 0, int(t[j])
        for _ in range(n):
            c, e = parse_block(o, j + 1)
            q, f = parse_block(o, e + 1)
            res += [(t[0], o[j], '조건', S_(c), c), (t[0], o[j], '결과', S_(q), q), (t[0], o[j], '글', [o[e], o[f]], None)]
            j = f + 1
        check(j == len(o), f'{t[0]} 선택지 수') if j != len(o) else None
    return res


class QVM(VM):
    """퀘스트를 끝내는 원본 스크립트는 점수 갈고리까지의 머리만 돌린다(나머지는 해석기에 없는 원본 연산이 많다)."""
    def run(self, name, *args):
        if name in QENDS:
            self.block(self.scripts[name], 0, QENDS[name], {}, list(args))
            return
        super().run(name, *args)


def quest_menus(src, out):
    """W6(G6): 원본 메뉴가 직접 끝내는 퀘스트의 지위 알림은 어둡게, 스크립트·대화에서 끝나면 밝게."""
    print('3-5c 메뉴에서 끝나는 퀘스트')
    P0, P1 = menu_parts(src), menu_parts(out)
    sites = [(m, o, x) for m, o, kind, ops, _ in P0 if kind in ('머리', '결과') for x in ops if qcall(x)]
    menus = sorted({m for m, _, _ in sites})
    check(len(sites) == 20 and menus == sorted(f'menu_{x}' for x in (
        'camp_vader camp_quests35 total_victory besiegers_camp_with_allies village_infest_bandits_result village_infestation_removed town_tournament collect_taxes_failed '
        'train_peasants_against_bandits_attack_result train_peasants_against_bandits_success kingdom_army_quest_join_siege_order kingdom_army_follow_failed bandit_lair').split()),
        f'원본 메뉴의 직접 호출 {len(sites)}자리 {menus}')
    got = [(m, o, x) for m, o, kind, ops, _ in P1 if kind in ('머리', '결과') for x in unmark(ops)[1]]
    bare = [(m, o, x) for m, o, kind, ops, _ in P1 if kind != '글' for x in ops if qcall(x)]
    check(got == sites and bare == sites, f'직접 호출이 모두 표시로 감싸임 {len(got)} {len(bare)}')
    mine = ('mno_nfr_camp', 'mno_nfr_town', 'mno_nfr_castle', 'mno_nfr_open_back')
    rest = [(m, o, kind, unmark(x)[0] if kind != '글' else x) for m, o, kind, x, _ in P1 if o not in mine and m != 'menu_nfr_open']
    rest = [(m, o, kind, x[1:] if kind == '머리' and x[:1] in (['call_script nfr_battle 1'], ['call_script nfr_battle 0']) else x) for m, o, kind, x in rest]
    diff = [a[:3] for a, b in zip(P0, rest) if a[:4] != b]
    check(len(P0) == len(rest) and not diff, f'감싼 것을 벗기면 메뉴가 입력과 같음 {len(P0)} {len(rest)} {diff[:3]}')
    N = load_names(out)
    marks = [w for _, w, ops in TP.TO.pa.walk(out) for o_ in ops if sym(o_, N, KINDS) in MARK]
    check(len(marks) == 2 * len(sites) and all(w.startswith('menu_') for w in marks), f'표시는 메뉴에만 {len(marks)} {sorted({w for w in marks if not w.startswith("menu_")})}')

    # 감싼 세 연산을 그대로 돌린다
    O = TP.TO.O
    vm = QVM(out)
    g = W(vm)
    k = NF.KEY['singal']
    F, PFI = g.nation(k), vm.N['fac'].index('fac_player_faction')
    vm.relation[(F, PFI)] = vm.relation[(PFI, F)] = 20
    vm.s('players_kingdom', 0)
    lord, St = vm.trp['trp_dfes_singal_1'], vm.trp[NF.S]
    vm.fac_of[lord] = F
    vm.tslots[(lord, 2)] = 2

    def end(x, ops):
        """호출 x(기호)를 담은 원래 연산 ops를 돌린 → (점수 변화, 알림 색들, 끝난 뒤 표시 칸)."""
        q = vm.N['quest'].index(x.split()[2]) if 'quest' in vm.N else next(o for o in ops if o[0] & 0x3FFFFFFF == 1)[1][1] & IDX_MASK
        vm.qslots[(q, 6)] = lord
        vm.qmark = {q: 'ok'} if x.split()[1] == 'end_quest' else {}
        vm.set_pts(k, 110, shown=4)
        vm.msgs.clear()
        vm.msgcol.clear()
        vm.ops(ops)
        return vm.pts(k) - 110, list(vm.msgcol), vm.tslots.get((St, 12), 0)
    near = lambda ops, raw, i: raw[i - (ops[max(0, i - 1)] == MARK[0]):i + 1 + (ops[i + 1:i + 2] == MARK[1:])]      # 호출과 그것을 감싼 표시  # noqa: E731
    bad, light = [], []
    for m, o, kind, ops, raw in P1:
        for i, x in enumerate(ops):
            if kind not in ('머리', '결과') or not qcall(x):
                continue
            n = x.split()
            up = {'end_quest': 10, 'fail_quest': -5, 'abort_quest': -5}.get(n[1]) or (10 if int(n[3]) >= 75 else 0)
            want = (up, [] if not up else [O.NOTE_NEWS if up > 0 else O.NOTE_BAD], 0)
            r = end(x, near(ops, raw, i))
            if r != want:
                bad.append((m, o, x, r, want))
            r = end(x, raw[i:i + 1])
            if r != (up, [] if not up else [D.COLOR_NEWS if up > 0 else D.COLOR_BAD], 0):
                light.append((m, o, x, r))
    check(not bad, f'메뉴에서 끝나는 퀘스트 20자리: 어두운 색, 끝난 뒤 표시 칸 0 {len(bad)} {bad[:2]}')
    check(not light, f'같은 호출을 표시 없이(스크립트에서, 옛 세이브) 부르면 밝은 색 {len(light)} {light[:2]}')
    talk = [(w, o_) for _, w, ops in TP.TO.pa.walk(out) if w.startswith('dlga_') for o_ in ops if qcall(sym(o_, N, KINDS)) and re.fullmatch(r'call_script finish_quest(_simple)? qst_\w+ 100', sym(o_, N, KINDS))]
    got = {str(end(sym(o_, N, KINDS), [o_])) for _, o_ in talk}
    check(len(talk) > 0 and got == {str((10, [D.COLOR_NEWS], 0))}, f'대화에서 끝나는 퀘스트 {len(talk)}자리: 밝은 색 {got}')
    vm.tslots[(St, 12)] = 0
    m, o, kind, ops, raw = next(x for x in P1 if x[0] == 'menu_collect_taxes_failed' and x[2] == '머리')
    i = next(i for i, x in enumerate(ops) if qcall(x))
    vm.s('nfr_off', 1)
    r = end(ops[i], near(ops, raw, i))
    check(r == (0, [], 0), f'기능을 꺼도 표시 칸은 0으로 돌아옴 {r}')


def reinforce_run(out):
    """원본 cf_reinforce_party를 처음부터 첫 틀 붙이기까지 그대로 돌린다: 앞 단계가 :l3(선두 병종)·:l8(고른 틀)의 뜻을 바꾸면 실패한다."""
    from test_oso import REV
    vm = VM(out)
    g = W(vm)
    ops = vm.scripts['cf_reinforce_party']
    i = [REV[c & 0x3FFFFFFF] for c, _ in ops].index('party_add_template')
    k, a = NF.KEY['singal'], NF.KEY['advent']
    F = g.nation(k)

    def run(t, f, roll):
        t = vm.trp[t]
        vm.fac_of[t] = f
        vm.tslots[(t, 14)] = f      # 원본이 보충 틀을 찾는 세력 칸 77~79
        for x, s in enumerate('abc'):
            vm.fslots[(f, 77 + x)] = vm.N['pt'].index(f'pt_dfes_{"singal" if f == F else "advent"}_{s}')
        pid = g.lord_party(t, fac=f)
        vm.asked.clear()
        vm.roll = roll
        try:
            vm.block(ops, 0, i + 1, {}, [pid])
        except IndexError as e:      # 해석기가 못 돌리는 연산
            return f'멈춤 {e}'
        return [pt_name(vm, x[2]) for x in vm.asked if x[0] == 'party_add_template' and x[1] == pid]
    for what, args, want in (('국가 영웅(난수 0)', ('trp_hero_burilgi', F, 0), 'h1'), ('국가 영웅(난수 60)', ('trp_hero_burilgi', F, 60), 'h2'), ('국가 영웅(난수 90)', ('trp_hero_burilgi', F, 90), 'h3'),
                             ('국가 가신(난수 0)', ('trp_dfes_singal_1', F, 0), 'v')):
        r = run(*args)
        check(r == [f'pt_nfr_singal_{want}'], f'원본 보충 전체 실행: {what} 부대에 붙은 틀 {r}')
    r = run('trp_dfes_advent_1', g.F(a), 0)
    check(r == ['pt_dfes_advent_a'], f'원본 보충 전체 실행: 국가가 아닌 세력의 영주는 원래 틀 {r}')


def quest_ends(out, A, B):
    """퀘스트가 실제로 끝나는 길: 원본 스크립트의 머리 조각을 그대로 돌린다(전체는 해석기에 없는 원본 연산이 많다)."""
    print('3-5b 퀘스트가 끝나는 길')
    uses = lambda S_, op: sorted(n for n, x in S_.items() if any(o.split()[0] == op for o in x))  # noqa: E731
    ends = {op: uses(B, op) for op in ('complete_quest', 'fail_quest', 'cancel_quest')}
    check(ends == dict(complete_quest=['end_quest'], fail_quest=['abort_quest', 'fail_quest'], cancel_quest=['cancel_quest']), f'퀘스트 끝점 스크립트 {ends}')
    five = ('finish_quest', 'finish_quest_simple', 'fail_quest', 'abort_quest', 'end_quest')
    none = [n for n in five if not any(o.startswith('call_script nfr_quest') for o in B[n])]
    check(none == [], f'끝 길 다섯 스크립트에 점수 갈고리 {none}')
    check(B['finish_quest_simple'][:4] == A['finish_quest_simple'][:3] + ['call_script nfr_quest_fin :l0 :l1'] and B['finish_quest_simple'][4:] == A['finish_quest_simple'][3:], '완료율로 끝내는 길(simple) 머리')
    check(B['end_quest'][:2] == ['store_script_param :l0 1', 'call_script nfr_quest_end :l0'] and B['end_quest'][2:] == A['end_quest'][1:], '퀘스트 끝 머리')
    ab = ['try_begin', 'gt :l1 0', '!check_quest_failed :l0', 'call_script nfr_quest :l0 -1', 'end_try']
    check(B['abort_quest'][2:7] == ab and B['abort_quest'][:2] + B['abort_quest'][7:] == A['abort_quest'], '포기·기한 초과 머리')
    check(len([n for n in B if n.startswith('nfr_')]) == 21 and [n for n in B if n not in A][-1] == 'nfr_tell', f'스크립트 {len([n for n in B if n.startswith("nfr_")])}개')

    def world(mark=None, off=0):
        vm = VM(out)
        g = W(vm)
        k, q = NF.KEY['singal'], 5
        F = g.nation(k)
        P_ = vm.N['fac'].index('fac_player_faction')
        vm.relation[(F, P_)] = vm.relation[(P_, F)] = 20
        vm.s('players_kingdom', 0)
        vm.s('nfr_off', off)
        lord = vm.trp['trp_dfes_singal_1']
        vm.fac_of[lord] = F
        vm.tslots[(lord, 2)] = 2
        vm.qslots[(q, 6)] = lord
        vm.set_pts(k, 100, shown=4)
        if mark:
            vm.qmark[q] = mark
        vm.regs[0], vm.regs[1], vm.regs[2] = 111, 222, 333
        vm.strs[1], vm.strs[2] = '의뢰 영주 이름', '둘째 문자열'

        def head(name, n, *args):
            vm.block(vm.scripts[name], 0, n, {}, [q, *args])
            return vm.pts(k)
        same = lambda: (vm.regs[0], vm.regs[1], vm.regs[2], vm.strs[1], vm.strs[2]) == (111, 222, 333, '의뢰 영주 이름', '둘째 문자열')  # noqa: E731
        return vm, head, same, q
    for name, n in (('finish_quest_simple', 4), ('finish_quest', 3)):
        vm, head, same, q = world('ok')
        got = [head(name, n, 100), head('end_quest', 2)]
        check(got == [110, 110] and same(), f'{name} 완료율 100 → +10, 이어진 end_quest에서 두 번 세지 않음, reg0~2·문자열 1·2 그대로 {got}')
        vm, head, same, q = world('ok')
        got = [head(name, n, 40), head('end_quest', 2)]
        check(got == [100, 100], f'{name} 완료율 40 → 성공 표시가 있어도 없음 {got}')
    got = {}
    for mark in ('ok', None, 'fail'):
        vm, head, same, q = world(mark)
        got[mark] = head('end_quest', 2)
        check(same(), f'end_quest 머리(표시 {mark}): reg0~2·문자열 1·2 그대로')
    check(got == {'ok': 110, None: 100, 'fail': 100}, f'완료율 없이 끝남: 성공 표시만 100% {got}')
    vm, head, same, q = world('ok', off=1)
    got = [head('finish_quest_simple', 4, 100), head('end_quest', 2)]
    check(got == [100, 100] and vm.tslots.get((vm.trp[NF.S], NF.QDONE), 0) == 0 and same(), f'기능을 끄면 없음, 끝난 뒤 표시 칸 0 {got}')
    got = []
    for mark, kind in ((None, 1), (None, 2), (None, 0), ('fail', 1)):
        vm, head, same, q = world(mark)
        got.append(head('abort_quest', 7, kind))
        check(same(), f'abort_quest 머리(종류 {kind}): reg0~2·문자열 1·2 그대로')
    check(got == [95, 95, 100, 100], f'포기·실패 종류는 -5, 사정으로 끝나거나 이미 실패한 것은 없음 {got}')
    vm, head, same, q = world()
    got = [head('fail_quest', 2)]
    vm.qmark[q] = 'fail'
    got += [head('abort_quest', 7, 1), head('end_quest', 2)]
    check(got == [95, 95, 95], f'실패 뒤 포기해도 한 번만 깎임 {got}')


def data(src):
    print('1 자료')
    import nfr_ui as U
    N = load_names(src)
    word = lambda f, w: w in open(os.path.join(HERE, f), encoding='utf-8').read()  # noqa: E731
    dead = [hasattr(NF, 'ROWS'), hasattr(U, 'cfg_reg'), word('nfr_logic.py', 'ELSE'), word('test_nfr.py', 'HOOK' + 'ED')]
    check(dead == [False] * 4, f'쓰이지 않는 이름이 없음 {dead}')
    err = NF.check(N['trp'], read_lines(os.path.join(src, 'troops.txt')))
    check(err == [], f'등급표 검사 {err[:5]}')
    keep = NF.TIERS['singal'][3]
    NF.TIERS['singal'][3] = ['trp_hero_burilgi', 'trp_no_such']
    e2 = NF.check(N['trp'], read_lines(os.path.join(src, 'troops.txt')))
    NF.TIERS['singal'][3] = keep
    check(any('영웅 병종 trp_hero_burilgi' in x for x in e2) and any('병종 없음 trp_no_such' in x for x in e2), f'검사가 영웅·없는 병종을 잡음 {e2}')
    check(len(NF.TIERS) == 13 and all(len(NF.TIERS[k]) == 4 and all(NF.TIERS[k]) for k in NF.KEYS), '13세력 x 4등급, 빈 칸 없음')
    used = [NF.PTS, NF.SHOWN, NF.WEEK, *[NF.CNT0 + t for t in range(4)], getattr(NF, 'HOLD', None)]
    check(used[-1] == 7 and len(set(used)) == len(used) and max(used) < NF.FW, f'세력 칸이 겹치지 않고 한 세력의 몫 안에 든다 {used}')
    check(len(NF.PTS_ALL) == 78 and len(set(NF.PTS_ALL)) == 78, '부대 틀 78개(세력마다 6)')
    bad_v, bad_h, bad_s = [], [], []
    for k, key in enumerate(NF.KEYS):
        up, top = NF.TIERS[key][1], NF.TIERS[key][2]
        v = NF.template_troops(k, 'v')
        if not (set(v) & set(top)) or not set(v) <= set(up) | set(top) or len(v) > 6:
            bad_v.append(key)
        hs = [NF.template_troops(k, x) for x in ('h1', 'h1b', 'h1c')]
        if sorted({t for h in hs for t in h}) != sorted(up) or any(len(h) > 6 or not h for h in hs):
            bad_h.append(key)
        if not (hs[0] == hs[1] == hs[2] if len(up) <= 6 else sum(len(set(h)) for h in hs) == len(set(up))):
            bad_s.append(key)
    check(not bad_v, f'가신 정예 틀에 최상위가 들어감(6칸 이하) {bad_v}')
    check(not bad_h, f'상위 틀 묶음 셋을 합치면 상위 전부(묶음마다 6칸 이하) {bad_h}')
    check(not bad_s, f'상위 틀 묶음 셋은 모두 같거나(상위 6종 이하) 서로 겹치지 않음 {bad_s}')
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
    check(NF.FIELD_PT == ['pt_eyegrim', 'pt_three_seers', 'pt_dpl_h_heretic_1'], f'야전 틀에 20단계의 새 영웅 {NF.FIELD_PT}')


def files(src, out):
    print('2 범위')
    import nfr_patch as P
    A, B = load_names(src), load_names(out)
    same = [f for f in sorted(os.listdir(src)) if f.endswith('.txt') and f not in P.CHANGED]
    diff = [f for f in same if open(os.path.join(src, f), 'rb').read() != open(os.path.join(out, f), 'rb').read()]
    check(diff == [], f'바꾸지 않는 파일 그대로 {diff}')
    for f in P.CHANGED:
        if f in ('scripts.txt', 'menus.txt', 'conversation.txt'):      # 갈고리·가운데에 끼운 줄이 있는 파일(다른 단언이 본다)
            continue      # 원본 스크립트 본문·메뉴는 hooks()·entries()가 본다
        a, b = read_lines(os.path.join(src, f)), read_lines(os.path.join(out, f))
        a = [x for x in a if x.strip()]
        b = [x for x in b if x.strip()]
        cnt = {'troops.txt': [1], 'party_templates.txt': [1], 'variables.txt': [], 'scripts.txt': [1], 'quick_strings.txt': [0], 'presentations.txt': [1],
               'menus.txt': [1], 'conversation.txt': [1], 'dialog_states.txt': []}.get(f, [])
        bad = [i for i, x in enumerate(a) if i not in cnt and i < len(b) and b[i] != x]
        check(not bad, f'{f}: 기존 줄 그대로(갈고리 제외) {bad[:3]}')
    for kind in ('trp', 'pt', 'var', 'script', 'qstr', 'prsnt', 'menu'):
        check(B[kind][:len(A[kind])] == A[kind], f'{kind}: 기존 순서 그대로, 끝에 {len(B[kind]) - len(A[kind])}개')
    check(B['trp'][-1] == NF.S and B['trp'].index(NF.S) == len(A['trp']), '보관 병종 번호 = 입력 병종 수')
    check(B['pt'][len(A['pt']):len(A['pt']) + len(NF.PTS_ALL)] == NF.PTS_ALL, f'부대 틀 {len(NF.PTS_ALL)}개가 순서대로')
    check(B['var'].index('nfr_off') == NF.BASE and B['var'][len(A['var'])] == 'nfr_gap_0', '변수 base 3200, 채움 칸')
    L = read_lines(os.path.join(out, 'party_templates.txt'))
    ok, sums = True, []
    for k, key in enumerate(NF.KEYS):
        for kind, pid in zip(NF.PT_KIND, NF.PT[k]):
            t = next(x for x in L if x.split()[:1] == [pid]).split()
            st = [int(x) for x in t[6:] if x != '-1']
            ids = [B['trp'][st[i]] for i in range(0, len(st), 4)]
            want = NF.template_troops(k, kind)
            got = [(st[i + 1], st[i + 2]) for i in range(0, len(st), 4)]
            ok &= ids == want and got == NF.stack_size(kind, len(want)) and len(t) == 6 + len(st) + 6 - len(ids)
            lo, hi = (max(3, len(ids)), 6) if kind == 'h3' else (8, 15)
            if (sum(a for a, _ in got), sum(b for _, b in got)) != (lo, hi) or any(a < 1 or a > b for a, b in got):
                sums.append((pid, got))
    check(ok, '틀 병력 = 등급표, 인원 범위, 빈 칸 -1')
    check(not sums, f'틀 78개의 인원 합 8~15(특수 3~6, 4종이면 4~6), 병종마다 1 이상 {len(sums)} {sums[:3]}')
    hs = [NF.stack_size('h1', 6), NF.stack_size('h3', 2), NF.stack_size('h3', 4)]
    check(hs == [[(2, 3), (2, 3), (1, 3), (1, 2), (1, 2), (1, 2)], [(2, 3), (1, 3)], [(1, 2), (1, 2), (1, 1), (1, 1)]], f'틀 인원 {hs}')
    tot = {(k, n): tuple(sum(x[i] for x in NF.stack_size(k, n)) for i in (0, 1)) if isinstance(NF.stack_size(k, n), list) else None for k in NF.PT_KIND for n in range(1, 7)}
    check(all(x == ((max(3, n), 6) if k == 'h3' else (8, 15)) for (k, n), x in tot.items()), f'병종 수 1~6의 인원 합 {[(k, x) for k, x in tot.items() if k[0] in ("h1", "h3")]}')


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
    # 건국 소식 줄이 정확히 하나가 아니면 멈춘다
    N = load_names(src)
    for n in (0, 2):
        s = os.path.join(tmp, f'news{n}')
        shutil.copytree(src, s)
        L = read_lines(os.path.join(s, 'scripts.txt'))
        i = next(j for j, x in enumerate(L) if x.split() == ['dfes_found', '-1']) + 1
        ops = parse_block(L[i].split(), 0)[0]
        hit = [j for j, o in enumerate(ops) if sym(o, N, KINDS) == f'display_log_message qstr_dfes_n_found {D.COLOR_NEWS}']
        assert len(hit) == 1
        L[i] = ' ' + ' '.join(block_tokens(ops[:hit[0]] + [ops[hit[0]]] * n + ops[hit[0] + 1:])) + ' '
        write_lines(os.path.join(s, 'scripts.txt'), L)
        try:
            P.build(s, os.path.join(tmp, f'news{n}_out'))
            why = '멈추지 않음'
        except PortError as e:
            why = str(e)
        check(why.startswith('dfes_found') and f'{n}곳' in why, f'거부: 건국 소식 줄이 {n}개 ({why})')


def reject_quest(src, tmp):
    """W6: 퀘스트를 끝내는 호출이 조건 블록에 있거나 하나도 없으면 멈춘다."""
    import nfr_patch as P
    from port_items import PortError
    N = load_names(src)
    isq = lambda o: qcall(sym(o, N, KINDS))  # noqa: E731
    for kind in ('조건 블록 안', '하나도 없음'):
        s = os.path.join(tmp, 'q' + str(len(kind)))
        shutil.copytree(src, s)
        L, call = read_lines(os.path.join(s, 'menus.txt')), None
        for i in range(2, len(L) - 1):
            t = L[i].split()
            if not t or not t[0].startswith('menu_'):
                continue
            o, j, new, hit = L[i + 1].split(), 0, [], False
            while j < len(o):
                c, e = parse_block(o, j + 1)
                q, f = parse_block(o, e + 1)
                one = next((x for x in q if isq(x)), None)
                if one and kind == '하나도 없음':
                    q, hit = [x for x in q if not isq(x)], True
                elif one and call is None:
                    c, call, hit = c + [one], one, True
                new += [o[j], *block_tokens(c), o[e], *block_tokens(q), o[f]]
                j = f + 1
            if hit:
                L[i + 1] = ' ' + ' '.join(new) + ' '
            ops, j = parse_block(t, 4)
            if kind == '하나도 없음' and any(map(isq, ops)):
                L[i] = ' '.join(t[:4] + block_tokens([x for x in ops if not isq(x)]) + t[j:]) + ' '
        write_lines(os.path.join(s, 'menus.txt'), L)
        try:
            P.build(s, s + '_out')
            why = '멈추지 않음'
        except PortError as e:
            why = str(e)
        check('퀘스트를 끝내는 호출' in why, f'거부: 메뉴의 퀘스트 호출이 {kind} ({why})')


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
        for script, args in (('nfr_quest', (q, -1)), ('nfr_quest', (q, 100)), ('nfr_gift', (F, 3000, 0)), ('nfr_battle', (1,))):
            r, s, m = call(off, 100, 4, script, *args)
            want = 0 if off or script == 'nfr_battle' else 2 if args == (q, -1) else 1      # 전투는 지도에서 알린다. 실패는 100 → 95로 지위도 내려가 지위 줄이 하나 더
            said = len(m) == want and all(x.startswith(name) for x in m)
            check(r == regs and s == strs and said, f'{"꺼짐" if off else "켜짐"} {script} {args}: reg0~2·문자열 1·2 그대로, 알림 {want}줄 {r} {s} {m}')
        # 바로 위 전투(+4)가 남긴 알림: 꺼져 있으면 위 전투가 점수를 움직이지 않았으니 칸을 손으로 채워 비우기만 하는지 본다
        hold = (vm.trp[NF.S], NF.FB + NF.FW * k + getattr(NF, 'HOLD', 7))
        if off:
            vm.tslots[hold] = 4
        r, s, m = call(off, 104, 4, 'nfr_tell')
        check(r == regs and s == strs and len(m) == 1 - off and vm.tslots[hold] == 0, f'{"꺼짐" if off else "켜짐"} nfr_tell: reg0~2·문자열 1·2 그대로, 알림 {1 - off}줄 {r} {s} {m}')
        lp = g.lord_party(lord, slot0=13, fac=F)
        r, s, m = call(off, 100, 4, 'nfr_pick', lp, lord, 7)
        want = 7 if off else vm.N['pt'].index('pt_nfr_singal_v')
        check(r == (want, *regs[1:]) and s == strs and m == [], f'{"꺼짐" if off else "켜짐"} nfr_pick: reg0만 돌려줌 {r} {s}')
    vm.dialogs.clear()
    r, s, m = call(0, 29, 1, 'nfr_gift', F, 3000, 0)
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
        colors(out)
        held(out)
        recruit(out)
        screen(out)
        notes(out)
        entries(SRC, out)
        hooks(SRC, out)
        reject(SRC, tmp)
        reject_quest(SRC, tmp)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    FAIL.extend(TP.bad)      # 해석기 안의 검사(알림 창 문장 고정 등)
    print('기능 시험', '통과' if not FAIL else f'실패 {len(FAIL)}건 {FAIL[:5]}')
    sys.exit(1 if FAIL else 0)


if __name__ == '__main__':
    main()
