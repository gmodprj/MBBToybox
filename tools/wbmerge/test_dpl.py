"""외교(DPL, 20단계) 시험. py -I -X utf8 test_dpl.py [19단계 출력]

1 항등: 기존 레코드 수·순서, 바뀌지 않는 파일, 새 레코드 번호. 2 구간 확장: 순회 방문 목록과 판정 진리표. 3 해석기: 불러오기, 조약, 참전, 상태,
만료, 규칙 P1~P4, 강화 금지, 공격 우선, 조약 AI, 제안, 상대 평가, 결과 적용, 사절, 선물, 기부, 전령, 예비 영주(보충·상한·해제), 새 영웅 처치, 시간 순환.
4 화면: 외교·강화 조건·전령·규칙 화면의 배치와 버튼. 5 이중 적용·Modules 출력 거부."""
import os
import re
import shutil
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, '..', 'pctf'))
SRC = sys.argv[1] if len(sys.argv) > 1 else None      # 19단계 뒤(체인 출력의 base19)
sys.argv = sys.argv[:1]
import test_dfes as TD  # noqa: E402
import dfes_data as D  # noqa: E402
import dpl_data as DD  # noqa: E402
import dpl_patch as P  # noqa: E402
import dpl_ranges as DR  # noqa: E402
import dpl_dfes as DF  # noqa: E402
import dpl_ui as U  # noqa: E402
import dpl_colors as DC  # noqa: E402
import palette_check as PC  # noqa: E402
import omcs_core  # noqa: E402
import omcs_growth  # noqa: E402
import oso_const  # noqa: E402
import port_features as pf  # noqa: E402
from wbfmt import read_lines, load_names, parse_block, TAG_SHIFT, IDX_MASK  # noqa: E402
from port_items import PortError, OPC  # noqa: E402

check, bad = TD.check, TD.bad
NAT = DF.nations()


class VM(TD.VM):
    STUB = TD.VM.STUB | {'exchange_prisoners_between_factions', 'update_faction_notes', 'diplomacy_start_peace_between_kingdoms', 'give_center_to_faction',
                         'change_player_relation_with_troop', 'change_center_prosperity', 'change_player_relation_with_center'}

    def reset(self):
        super().reset()
        self.dialogs, self.lordrel, self.pw, self.relmul = [], 0, 1, 1
        self.fcolor = {}

    def run(self, name, *args):
        if name == 'troop_get_player_relation':
            self.regs[0] = self.lordrel
            return
        if name == 'change_player_relation_with_troop':
            super().run(name, *args)
            self.lordrel = max(-100, min(100, self.lordrel + args[1] * self.relmul))
            return
        if name == 'npc_decision_checklist_peace_or_war':
            self.regs[0] = self.pw
            return
        if name == 'npc_decision_checklist_party_ai':      # 원본 결정(순찰 2) 뒤에 이 단계의 덮어쓰기
            self.regs[0], self.regs[1] = 2, 0
            super().run('dpl_order_ai', *args)
            return
        super().run(name, *args)

    def extra(self, n, a, v, loc):
        if n == 'dialog_box':
            self.dialogs.append(self.text(a[0]))
            raw = self.qtext[a[0] & IDX_MASK] if a[0] >> TAG_SHIFT == 22 else ''
            # 창은 나중에 그려진다: 문장은 s100에 미리 완성돼 있고, 링크 표식(해석기에서 faction15 꼴)이 없어야 한다
            check(raw == '{s100}' and not re.search(r'\b(faction|troop|party)\d', self.dialogs[-1]), f'알림 창 문장 고정·링크 없음 {raw!r} {self.dialogs[-1]!r}')
        elif n == 'troop_equip_items':
            pass
        elif n == 'faction_set_color':
            self.fcolor[self.ix(v(0))] = v(1)
        elif n in ('troop_set_name', 'troop_set_plural_name') and a[1] >> TAG_SHIFT == 22:      # 빠른 문자열도 받는다(엔진처럼)
            (self.tnames if n == 'troop_set_name' else self.tplural)[self.ix(v(0))] = self.text(a[1])
        else:
            return super().extra(n, a, v, loc)
        return True

    def wars(self):
        return [x[1:3] for x in self.asked if x[0] == 'diplomacy_start_war_between_kingdoms']

    def got(self, name):
        return [x[1:] for x in self.asked if x[0] == name]


class W(TD.G):
    """DFES 시험 세계 + 왕국 외교. 플레이어 세력은 처음에 비활성."""
    def __init__(self, vm):
        super().__init__(vm)
        f = vm.N['fac'].index
        self.PSF = f('fac_player_supporters_faction')
        self.K = [f(f'fac_kingdom_{i}') for i in range(1, 6)]
        self.DSHAR = f(DD.DSHAR)
        vm.fslots[(self.PSF, 21)] = 1
        for t in DD.HERO_TRP:
            vm.fac_of[vm.trp[t]] = vm.N['fac'].index(NAT[DD.KEY[DD.HEROES[DD.HERO_TRP.index(t)][0]]]['fac'])
        vm.dialogs.clear()
        vm.msgs.clear()
        vm.asked.clear()

    def ts(self, t):
        """상대 t에 대한 휴전(조약) 칸."""
        x = 120 + t - self.PSF
        return x + 2400 if x >= 131 else x

    def treaty(self, a, b, x):
        self.vm.fslots[(a, self.ts(b))] = x
        self.vm.fslots[(b, self.ts(a))] = x

    def rel(self, a, b, x):
        self.vm.relation[(a, b)] = self.vm.relation[(b, a)] = x

    def only(self, *active):
        """활동 왕국을 active로 줄인다."""
        for k in self.K:
            self.vm.fslots[(k, 21)] = 0 if k in active else 1

    def nation(self, k):
        F = self.F(k)
        self.vm.fslots[(F, D.FAC_ON)] = 1
        self.vm.fslots[(F, 21)] = 0
        return F

    def player_king(self):
        vm = self.vm
        vm.fslots[(self.PSF, 21)] = 0
        vm.fslots[(self.PSF, 11)] = vm.trp['trp_player']
        vm.s('players_kingdom', self.PSF)

    def rules(self, **kw):
        for k, d, _ in DD.OPTS:
            self.vm.s(f'dpl_{k}', kw.get(k, 0))


def say(vm, key, **s):
    """문구 key를 해석기 이름표(세력 faction15, 병종 troop300)로 채운 것."""
    t = vm.qtext[vm.N['qstr'].index(f'qstr_dpl_{key}')]
    for k, x in s.items():
        t = t.replace('{' + k + '}', str(x))
    return t


def layout(vm, nm):
    """test_dfes.layout + 목록 줄(row_s 메시를 x·y 배율로 키운 것: 폭 424·높이 34가 배율 1194·1000일 때)."""
    rows = {ov: vm.overlays.pop(ov) for ov in list(vm.overlays) if vm.ovrow.get(ov)}
    try:
        TD.layout(vm, nm)
        box = []
        for ov in rows:
            x, y = vm.ovpos[ov]
            sx, sy = vm.ovsize[ov]
            box.append((x, y, x + sx * 424 // 1194, y + sy * 34 // 1000))
        others = [(*vm.ovpos[ov], ov) for ov, o in vm.overlays.items() if o[0] == 'create_game_button_overlay']
        for i, a in enumerate(box):
            check(a[0] >= 40 and a[2] <= 960 and a[1] >= 14 and a[3] <= 720, f'{nm} 줄 범위 {a}')
            for b in box[i + 1:]:
                check(a[2] <= b[0] or b[2] <= a[0] or a[3] <= b[1] or b[3] <= a[1], f'{nm} 줄 겹침 {a} {b}')
            for ov, o in vm.overlays.items():
                if o[0] == 'create_text_overlay' and ov in vm.ovpos:
                    x, y = vm.ovpos[ov]
                    if a[0] <= x < a[2] and a[1] <= y < a[3]:
                        check(a[0] + 30 <= x <= a[2] - 50, f'{nm} 줄 글자가 장식에 걸림 {a} {x} {o[1]}')
            for x, y, ov in others:
                sx, sy = vm.ovsize.get(ov, (0, 0))
                check(a[2] <= x - sx // 2 or x + sx // 2 <= a[0] or a[3] <= y or y + sy <= a[1], f'{nm} 줄과 버튼 겹침 {a} {vm.overlays[ov][1]}')
    finally:
        vm.overlays.update(rows)


# ---------------------------------------------------------------- 2. 구간 확장
def ranges(vm, src):
    REG = lambda i: (1 << TAG_SHIFT) | i  # noqa: E731
    C = DR.Conv()
    L = read_lines(os.path.join(src, 'scripts.txt'))
    heads = {}
    for k in range(2, len(L) - 1):
        t = L[k].split()
        if len(t) == 2 and t[1] == '-1' and not t[0].startswith(DR.OWN):
            ops = parse_block(L[k + 1].split(), 0)[0]
            for i in range(len(ops)):
                z = C.head(ops, i)
                if z is not None and z not in heads and ops[i][1][2] >> TAG_SHIFT != 17:
                    heads[z] = ops[i:i + 12]
    check(set(heads) == {True, False}, f'순회 머리 두 모양 {set(heads)}')
    x = REG(0)
    for z, h in heads.items():
        h = [[h[0][0], [x, *h[0][1][1:]]]] + [[o[0], [x if a == h[0][1][0] else a for a in o[1]]] for o in h[1:]]
        body = [[OPC['end_try'], []], [OPC['troop_set_slot'], [x, 999, 1]], [OPC['end_try'], []]]
        seen = []
        for ops in (h + body, C.block('scripts|x|0', h + body)[0]):
            vm.reset()
            vm.ops(ops)
            seen.append({t for (t, s) in vm.tslots if s == 999})
        P_ = set(range(DD.P0, DD.P1))
        check(seen[1] == seen[0] | P_ and not seen[0] & P_ and len(seen[1]) == len(seen[0]) + DD.NP, f'순회 방문 {"0부터" if z else "중간부터"} {len(seen[0])} → {len(seen[1])}')
        check(DD.S not in {vm.N["trp"][t] for t in seen[1] if t < len(vm.N['trp'])}, '보관 병종은 순회하지 않음')
    TRP, OR = DR.TRP, DR.OR
    ib = OPC['is_between']
    pos = [[ib | OR, [x, TRP | 1, TRP | 10]], [ib | OR, [x, TRP | DR.V0, TRP | (DR.V0 + DR.N_V)]], [ib | OR, [x, TRP | DR.H0, TRP | DR.H1]], [OPC['eq'], [x, -5]]]
    neg = [[ib | DR.NEG, [x, TRP | DR.H0, TRP | DR.H1]]]
    cp, cn = C.block('scripts|x|0', pos)[0], C.block('scripts|x|0', neg)[0]
    for t in (0, 5, 10, DR.V0, DR.V0 + DR.N_V, DR.H0, DR.H1 - 1, DR.H1, DD.P0 - 1, DD.P0, DD.P1 - 1, DD.P1):
        want = 1 <= t < 10 or DR.V0 <= t < DR.V0 + DR.N_V or DR.H0 <= t < DR.H1 or DD.P0 <= t < DD.P1
        vm.reset()
        vm.regs[0] = t
        check(vm.cond(cp) == want, f'긍정 판정 {t}')
        vm.regs[0] = t
        check(vm.cond(cn) == (not (DR.H0 <= t < DR.H1 or DD.P0 <= t < DD.P1)), f'부정 판정 {t}')


# ---------------------------------------------------------------- 3. 해석기
def load(vm):
    g = W(vm)
    check(vm.g('dpl_ver') == 1 and [vm.g(f'dpl_{k}') for k, *_ in DD.OPTS] == [d for _, d, _ in DD.OPTS] and vm.g('dpl_pool_days') == DD.POOL_DAYS[0], '불러오기 초깃값')
    check(all(vm.tnames.get(vm.trp[t]) == '예비 영주' for t in DD.POOL), '예비 영주 이름')
    check(all(vm.tslots.get((vm.trp[t], 2)) == 0 and vm.tslots.get((vm.trp[t], 10)) == -1 for t in DD.HERO_TRP + DD.POOL), '새 영주 슬롯 초깃값')
    # 옛 세이브: 처치 기록 16·17 → 56·57, 이단자 새 영웅의 처치 기준
    H = DD.KEY['heretic']
    i = next(j for j, (k, _, _) in enumerate(DD.HEROES) if k == 'heretic')
    vm.reset()
    b = D.BASE + D.W * H
    S0 = vm.trp[D.S]
    vm.tslots[(S0, b + 16)], vm.tslots[(S0, b + 17)] = 4, 6
    vm.killed[vm.N['pt'].index(DD.HERO_PT[i])] = 3
    vm.run('dfes_load')
    check(vm.tslots.get((S0, b + DD.KILL)) == 4 and vm.tslots.get((S0, b + DD.KILL + 1)) == 6 and vm.tslots.get((S0, b + DD.KILL + 2)) == 3, '처치 칸 옮기기')
    check(vm.tslots.get((vm.trp[DD.S], DD.HERO_KILL + i)) == 3, '새 영웅 처치 기준')
    # 두 번째 불러오기는 값을 덮지 않는다
    vm.s('dpl_on', 0)
    vm.tslots[(S0, b + DD.KILL)] = 9
    vm.run('dfes_load')
    check(vm.g('dpl_on') == 0 and vm.tslots[(S0, b + DD.KILL)] == 9, '다시 불러오기')
    # 세력 색: 옛 세이브도 불러올 때마다 새 색
    check(vm.fcolor == {vm.N['fac'].index(f): new for f, _, new in DC.COLORS}, '불러올 때 세력 색')
    return g


def treaty(vm):
    g = W(vm)
    K1, K2, K3 = g.K[:3]
    g.rules()
    g.rel(K1, K2, 10)
    g.rel(K2, K3, -10)
    g.rel(K1, K3, 5)
    vm.run('dpl_treaty', K1, K2, 4)
    check(vm.relation[(K1, K2)] == 25 and vm.fslots[(K1, g.ts(K2))] == 80 and vm.fslots[(K2, g.ts(K1))] == 80, '동맹: 관계와 조약 칸')
    check(vm.wars() == [(K1, K3)], f'동맹: 동맹국의 적에게 참전 {vm.wars()}')
    check(vm.got('exchange_prisoners_between_factions') == [(K1, K2)] and len(vm.msgs) == 1 and not vm.dialogs, '동맹: 포로 교환, 알림')
    # 관계 상한(동맹 40)과 하한(원래 관계 유지)
    g = W(vm)
    g.rules()
    g.rel(K1, K2, 38)
    vm.run('dpl_treaty', K1, K2, 1)
    check(vm.relation[(K1, K2)] == 38 and vm.fslots[(K1, g.ts(K2))] == 20 and not vm.wars(), '불가침: 관계는 줄지 않고, 참전 없음')
    # 플레이어 나라면 대화 상자
    g = W(vm)
    g.rules()
    g.player_king()
    vm.run('dpl_treaty', g.PSF, K2, 2)
    check(len(vm.dialogs) == 1 and vm.relation[(g.PSF, K2)] == 5 and vm.fslots[(g.PSF, g.ts(K2))] == 40, '플레이어 나라: 대화 상자')
    # DFES 국가의 조약 칸은 +2400
    g = W(vm)
    g.rules()
    J = g.nation(DD.KEY['jatu'])
    vm.run('dpl_treaty', K1, J, 3)
    check(vm.fslots.get((K1, 120 + J - g.PSF + 2400)) == 60 and vm.fslots.get((J, g.ts(K1))) == 60, 'DFES 국가 조약 칸')


def join(vm):
    g = W(vm)
    K1, K2, K3, K4, K5 = g.K[:5]
    g.rules(on=1)
    g.treaty(K3, K2, 50)
    g.treaty(K4, K1, 70)
    g.treaty(K5, K2, 30)
    vm.run('dpl_join', K1, K2, 1)
    check(sorted(vm.wars()) == sorted([(K3, K1), (K4, K2)]), f'참전: 방위국은 방어, 동맹국은 공격 {vm.wars()}')
    check(vm.tslots.get((vm.trp[DD.S], P.DT.JOIN)) == 0 and len(vm.msgs) == 2, '참전 표시 해제, 알림')
    # 적과 관계가 나쁘지 않을 때만, 이미 조약이 있으면 안 함
    g = W(vm)
    g.rules(on=1)
    g.treaty(K3, K2, 50)
    g.treaty(K3, K1, 10)
    g.treaty(K4, K1, 70)
    g.rel(K4, K2, -5)
    vm.run('dpl_join', K1, K2, 1)
    check(vm.wars() == [], f'참전: 양쪽 조약, 이미 전쟁 {vm.wars()}')
    for on, note in ((0, 1), (1, 0)):
        g = W(vm)
        g.rules(on=on)
        g.treaty(K3, K2, 50)
        vm.run('dpl_join', K1, K2, note)
        check(vm.wars() == [], f'참전 안 함: 조약 AI {on}, 알림 {note}')
    # 규칙이 막는 참전(성전 상대와는 화친 불가 = 참전도 하지 않음): 이단자가 방위국이어도 이단심문단 편을 들지 않는다
    g = W(vm)
    g.rules(on=1, p3=1)
    E = g.nation(DD.KEY['heretic'])
    g.rel(E, K1, 0)
    g.treaty(E, K2, 50)
    vm.run('dpl_join', K1, K2, 1)
    check(vm.wars() == [], '이단자는 조약 참전을 하지 않음')


def status(vm):
    g = W(vm)
    K1, K2 = g.K[:2]
    for slot, rel, want in ((0, 0, (5 - 5, 0)), (5, 0, (1, 5)), (20, 3, (1, 20)), (21, 3, (2, 1)), (35, 3, (2, 15)), (41, 0, (3, 1)), (80, 0, (4, 20)), (30, -1, (5, 0))):
        g.treaty(K1, K2, slot)
        g.rel(K1, K2, rel)
        vm.run('dpl_status', K1, K2)
        check((vm.regs[0], vm.regs[1]) == want, f'상태 {slot} {rel} → {(vm.regs[0], vm.regs[1])} {want}')


def expire(vm):
    for v, key in ((61, 'x_ally'), (41, 'x_def'), (21, 'x_trade'), (60, None), (1, None)):
        g = W(vm)
        g.rules()
        K1, K2 = g.K[:2]
        g.treaty(K1, K2, v)
        vm.run('dpl_daily', 1)
        check(vm.msgs == ([say(vm, key, s1=f'faction{K1}', s2=f'faction{K2}')] if key else []), f'만료 알림 {v} {vm.msgs}')
    g = W(vm)
    g.rules()
    g.treaty(g.K[0], g.K[1], 61)
    vm.run('dpl_daily', 0)
    check(not vm.msgs, '원본 인자 0이면 아무것도 안 함')


def rules(vm):
    sing, dshar = DD.SINGAL, None
    # P1
    for p1, nat, want in ((1, True, True), (0, True, False), (1, False, False)):
        g = W(vm)
        g.rules(p1=p1)
        S_ = g.nation(sing) if nat else g.F(sing)
        g.rel(S_, g.DSHAR, -20)
        vm.run('dpl_rules')
        ok = vm.got('diplomacy_start_peace_between_kingdoms') == [(S_, g.DSHAR, 1)] and vm.relation[(S_, g.DSHAR)] == 40 and vm.fslots.get((S_, g.ts(g.DSHAR))) == 80 and vm.fslots.get((g.DSHAR, g.ts(S_))) == 80
        nothing = not vm.got('diplomacy_start_peace_between_kingdoms') and vm.relation[(S_, g.DSHAR)] == -20
        check(ok if want else nothing, f'P1 싱갈-드샤르 {p1} {nat}')
    g = W(vm)
    g.rules(p1=1)
    S_ = g.nation(sing)
    g.rel(S_, g.DSHAR, 60)
    vm.run('dpl_rules')
    check(vm.relation[(S_, g.DSHAR)] == 60 and not vm.got('diplomacy_start_peace_between_kingdoms'), 'P1 관계가 좋으면 그대로')
    # P2
    g = W(vm)
    g.rules(p2=1)
    I, E, A, N = (g.nation(DD.KEY[k]) for k in ('inquis', 'heretic', 'advent', 'snake'))
    for a in (I, A):
        for b in (E, N):
            g.rel(a, b, 0)
    g.rel(A, N, -5)
    vm.run('dpl_rules')
    check(sorted(vm.wars()) == sorted([(I, E), (I, N), (A, E)]), f'P2 성전 {vm.wars()}')
    g = W(vm)
    g.rules(p2=1)
    I = g.nation(DD.KEY['inquis'])
    E = g.F(DD.KEY['heretic'])
    g.rel(I, E, 0)
    vm.run('dpl_rules')
    check(vm.wars() == [], 'P2 중립 상대는 선전포고 안 함')
    # P3: 하루에 한 나라
    for roll in (0, 2, 4):
        g = W(vm)
        g.rules(p3=1)
        E = g.nation(DD.KEY['heretic'])
        for k in g.K:
            g.rel(E, k, 0)
        vm.roll = roll
        vm.run('dpl_rules')
        check(vm.wars() == [(E, g.K[roll])], f'P3 하루 한 나라 {roll} {vm.wars()}')
    g = W(vm)
    g.rules(p3=1)
    E = g.nation(DD.KEY['heretic'])
    vm.run('dpl_rules')
    check(vm.wars() == [], 'P3 모두와 전쟁 중이면 없음')
    # P4
    g = W(vm)
    g.rules(p4=1)
    B = g.F(DD.KEY['barclay'])
    J = g.nation(DD.KEY['jatu'])
    Bn = g.nation(DD.KEY['barclay'])
    others = [g.F(k) for k in range(D.N) if k != DD.KEY['barclay']]
    for f in others:
        g.rel(Bn, f, 0)
    g.rel(Bn, g.F(DD.KEY['myst']), -50)
    vm.run('dpl_rules')
    M = g.F(DD.KEY['melitine'])
    check((B, J) in vm.wars() and all(vm.relation[(B, f)] == 0 for f in others if f not in (J, g.F(DD.KEY['myst']))) and vm.relation[(B, g.F(DD.KEY['myst']))] == -50, f'P4 원정대 {vm.wars()}')
    check(vm.relation[(M, J)] <= -30 if (M, J) in vm.relation else True, 'P4 멜리틴도')
    # DFES를 끈 세이브에서는 규칙이 돌지 않는다(U2)
    g = W(vm)
    g.rules(p3=1, p4=1)
    vm.s('dfes_on', 0)
    E = g.nation(DD.KEY['heretic'])
    for k in g.K:
        g.rel(E, k, 0)
    Bc, R = g.F(DD.KEY['barclay']), g.F(DD.KEY['rebel'])
    g.rel(Bc, R, 0)
    vm.run('dpl_daily', 1)
    check(vm.wars() == [] and vm.relation[(Bc, R)] == 0, f'DFES 꺼짐: 규칙이 돌지 않음 {vm.wars()} {vm.relation[(Bc, R)]}')
    vm.s('dfes_on', 1)


def gates(vm):
    """강화 금지(dpl_nopeace), 공격 우선(dpl_prio), 공격 확률(dpl_chance)."""
    g = W(vm)
    I, E, S_, A, J, B = (g.F(DD.KEY[k]) for k in ('inquis', 'heretic', 'singal', 'advent', 'jatu', 'barclay'))
    K1 = g.K[0]
    cases = [((I, E), dict(p2=1), 1), ((E, I), dict(p2=1), 1), ((I, E), {}, 0), ((E, K1), dict(p3=1), 1), ((K1, E), dict(p3=1), 1), ((A, J), dict(p2=1, p3=1), 0),
             ((S_, g.DSHAR), dict(p1=1, p3=1), 0), ((K1, g.K[1]), dict(p1=1, p2=1, p3=1, p4=1), 0)]
    for (a, b), kw, want in cases:
        g.rules(**kw)
        vm.run('dpl_nopeace', a, b)
        check(vm.regs[0] == want, f'강화 금지 {a} {b} {kw} → {vm.regs[0]}')
        vm.run('dfes_nopeace', a, b)
        check(vm.regs[0] >= want, f'DFES 강화 금지도 {a} {b} {kw}')
    for (a, b), kw, want in (((I, E), dict(p2=1), 1), ((A, g.F(DD.KEY['snake'])), dict(p2=1), 1), ((I, E), {}, 0), ((B, J), dict(p4=1), 1), ((B, K1), dict(p4=1), 0), ((J, B), dict(p4=1), 0)):
        g.rules(**kw)
        vm.run('dpl_prio', a, b)
        check(vm.regs[0] == want, f'공격 우선 {a} {b} {kw}')
    vm.s('dfes_chance', 30)
    for k in range(D.N):
        for p3 in (0, 1):
            g.rules(p3=p3)
            vm.run('dpl_chance', k)
            check(vm.regs[0] == (60 if p3 and k in DD.CULTS else 30), f'공격 확률 {k} {p3}')
    vm.s('dfes_chance', 70)
    g.rules(p3=1)
    vm.run('dpl_chance', DD.CULTS[0])
    check(vm.regs[0] == 100, '공격 확률 상한')
    g.rules(p3=1)
    vm.s('dfes_on', 0)
    vm.run('dpl_nopeace', E, K1)
    check(vm.regs[0] == 0, f'DFES 꺼짐: 강화 금지 없음 {vm.regs[0]}')
    vm.s('dfes_on', 1)


def ai(vm):
    def day(pw=1, roll=0, **kw):
        vm.pw, vm.roll = pw, roll
        vm.asked.clear()
        vm.run('dpl_daily', 1)
    for (slot, rel), want in (((0, 0), 1), ((0, 10), 2), ((5, 25), 3), ((25, 30), 4), ((45, 35), 4), ((15, 15), 0), ((25, 25), 3), ((60, 40), 0)):
        g = W(vm)
        K1, K2 = g.K[:2]
        g.rules(on=1)
        g.only(K1, K2)
        g.treaty(K1, K2, slot)
        g.rel(K1, K2, rel)
        day()
        got = vm.fslots.get((K1, g.ts(K2)))
        check(got == (want * 20 if want else slot), f'조약 AI 단계 {slot} {rel} → {got}')
    g = W(vm)
    K1, K2 = g.K[:2]
    g.rules(on=1)
    g.only(K1, K2)
    for pw, roll, rel, on in ((0, 0, 0, 1), (1, 1, 0, 1), (1, 0, -1, 1), (1, 0, 0, 0)):
        g.treaty(K1, K2, 0)
        g.rel(K1, K2, rel)
        vm.s('dpl_on', on)
        day(pw, roll)
        check(vm.fslots.get((K1, g.ts(K2)), 0) == 0, f'조약 AI 안 함 {pw} {roll} {rel} {on}')
    # 플레이어 나라: 제안 메뉴(한 번에 하나)
    g = W(vm)
    K2 = g.K[1]
    g.rules(on=1)
    g.only(K2)
    g.player_king()
    day()
    S0 = vm.trp[DD.S]
    check(vm.tslots.get((S0, DD.OFFER_FAC)) == K2 and vm.tslots.get((S0, DD.OFFER_KIND)) == 1 and vm.got('add_notification_menu') == [(vm.N['menu'].index('menu_dpl_offer'), K2, 1)]
          and vm.fslots.get((g.PSF, g.ts(K2)), 0) == 0, '플레이어 나라에 제안')
    day()
    check(not vm.got('add_notification_menu') and vm.fslots.get((g.PSF, g.ts(K2)), 0) == 0, '제안은 한 번에 하나')
    # 플레이어가 국왕이 아니면(봉신) 그 나라 조약은 AI가 맺는다
    g = W(vm)
    K1, K2 = g.K[:2]
    g.rules(on=1)
    g.only(K1, K2)
    vm.s('players_kingdom', K1)
    day()
    check(vm.fslots.get((K1, g.ts(K2))) == 20 and not vm.got('add_notification_menu'), '봉신이면 AI 조약')


def accept(vm):
    g = W(vm)
    K2 = g.K[1]
    g.rules()
    t0, c0 = g.t0, g.c0
    vm.party_fac[c0] = g.PSF

    def ask(kind, gold=0, want=-1, give=-1, first=0, rel=0, lord=0, pw=1, roll=0):
        g.rel(K2, g.PSF, rel)
        vm.lordrel, vm.pw, vm.roll = lord, pw, roll
        vm.run('dpl_accept', K2, kind, gold, want, give, first)
        return vm.regs[0], vm.regs[1]
    vm.fslots[(K2, 11)] = vm.trp[D.NATIONS[0]['heroes'][0][0]]
    check(ask(2, rel=20, lord=10) == (30, 1), f'조약 점수 {ask(2, rel=20, lord=10)}')
    check(ask(4, rel=0) == (-15, 0) and ask(1, rel=0, roll=20) == (-5, 0), '조약 거절')
    check(ask(1, rel=-1)[1] == 0 and ask(1, rel=-1)[0] == -1000, '전쟁 중엔 조약 없음')
    check(ask(5, gold=4000, want=t0, first=1, rel=-5) == (-5, 0), f'강화 점수(도시 요구) {ask(5, gold=4000, want=t0, first=1, rel=-5)}')
    check(ask(5, gold=4000, want=t0, give=c0, first=1, rel=-5) == (35, 1), '강화 점수(성 양도)')
    check(ask(5, rel=-5, pw=0, lord=40) == (0, 1) and ask(5, rel=-5, pw=0) == (-10, 0), '강화: 판단 0, 군주 관계')
    check(ask(5, rel=5)[0] == -1000, '평화 중엔 강화 없음')
    vm.fslots[(K2, 11)] = 0
    check(ask(2, rel=20, lord=100) == (25, 1), '군주 없으면 관계만')
    E = g.nation(DD.KEY['heretic'])
    g.rules(p3=1)
    g.rel(E, g.PSF, 50)
    vm.run('dpl_accept', E, 1, 0, -1, -1, 0)
    check(vm.regs[1] == 0, '이단자는 받지 않음')


def deal(vm):
    g = W(vm)
    K2 = g.K[1]
    g.rules()
    g.player_king()
    vm.run('dpl_deal', K2, 2, 0, -1, -1)
    check(vm.fslots.get((g.PSF, g.ts(K2))) == 40, '결과: 조약')
    vm.gold = 5000
    vm.party_fac[g.c0] = g.PSF
    vm.party_fac[g.t0] = K2
    vm.parties[g.t0]['slots'][54] = -1
    vm.run('dpl_deal', K2, 5, 1000, g.t0, g.c0)
    check(vm.got('diplomacy_start_peace_between_kingdoms') == [(g.PSF, K2, 1)] and vm.gold == 4000 and vm.got('give_center_to_faction') == [(g.t0, g.PSF), (g.c0, K2)], f'결과: 강화 {vm.got("give_center_to_faction")}')
    vm.asked.clear()
    vm.parties[g.t0]['slots'][54] = 77      # 포위 중인 도시는 넘기지 않는다
    vm.run('dpl_deal', K2, 5, -2000, g.t0, -1)
    check(vm.gold == 6000 and not vm.got('give_center_to_faction'), '결과: 공물 받기, 포위 중 도시')


def envoy(vm):
    g = W(vm)
    K2 = g.K[1]
    g.rules()
    g.player_king()
    g.rel(K2, g.PSF, 30)
    vm.gold = 10000
    S0 = vm.trp[DD.S]
    vm.run('dpl_send', K2, 2, 0, -1, -1)
    check(vm.tslots[(S0, DD.ENV_FAC)] == K2 and vm.tslots[(S0, DD.ENV_DUE)] == vm.hours + 48, '사절 출발')
    h0 = vm.hours
    vm.hours = h0 + 47
    vm.run('dpl_envoy')
    check(vm.tslots[(S0, DD.ENV_FAC)] == K2 and not vm.dialogs, '사절 가는 중')
    vm.hours = h0 + 48
    vm.run('dpl_envoy')
    check(vm.tslots[(S0, DD.ENV_FAC)] == 0 and vm.fslots.get((g.PSF, g.ts(K2))) == 40 and len(vm.dialogs) == 1, '사절 수락')
    # 거절
    g.rel(K2, g.PSF, 0)
    g.treaty(g.PSF, K2, 0)
    vm.dialogs.clear()
    vm.run('dpl_send', K2, 4, 0, -1, -1)
    vm.hours += 100
    vm.run('dpl_envoy')
    check(vm.fslots.get((g.PSF, g.ts(K2)), 0) == 0 and len(vm.dialogs) == 1 and vm.tslots[(S0, DD.ENV_FAC)] == 0, '사절 거절')
    # 공물이 모자람
    g.rel(K2, g.PSF, -5)
    vm.gold = 100
    vm.dialogs.clear()
    vm.run('dpl_send', K2, 5, 4000, -1, -1)
    vm.hours += 100
    vm.run('dpl_envoy')
    check(vm.gold == 100 and not vm.got('diplomacy_start_peace_between_kingdoms') and len(vm.dialogs) == 1, '사절: 공물 모자람')
    # 왕위를 잃으면 답 없이 끝
    vm.dialogs.clear()
    vm.run('dpl_send', K2, 1, 0, -1, -1)
    vm.fslots[(g.PSF, 11)] = -1
    vm.hours += 100
    vm.run('dpl_envoy')
    check(vm.tslots[(S0, DD.ENV_FAC)] == 0 and not vm.dialogs, f'사절: 왕이 아니면 무효 {vm.dialogs} {vm.tslots[(S0, DD.ENV_FAC)]}')


def gifts(vm):
    g = W(vm)
    t = vm.trp[D.NATIONS[0]['heroes'][0][0]]
    vm.gold = 6000
    vm.relmul, vm.lordrel = 7, -70
    vm.run('dpl_gift', t, 5000)
    check(vm.regs[0] == 1 and vm.gold == 1000 and vm.got('change_player_relation_with_troop') == [(t, 6)], '선물 5천')
    check(vm.lordrel == -28 and vm.msgs[-1] == say(vm, 'n_gift', s1=f'troop{t}', reg1=42), f'선물 알림은 실제 변화 {vm.msgs[-1:]}')
    vm.relmul, vm.lordrel = 1, 0
    vm.gold = 10000
    vm.run('dpl_gift', t, 1000)
    check(vm.regs[0] == 0 and vm.gold == 10000, '선물 7일 대기')
    vm.day += 7
    vm.run('dpl_gift', t, 1000)
    check(vm.regs[0] == 1 and vm.gold == 9000 and vm.got('change_player_relation_with_troop')[-1] == (t, 1), '선물 1천')
    vm.day += 7
    vm.gold = 500
    vm.run('dpl_gift', t, 1000)
    check(vm.regs[0] == 0 and vm.gold == 500, '선물 돈 모자람')
    vm.gold = 3000
    vm.run('dpl_donate', g.t0)
    check(vm.gold == 1000 and vm.got('change_center_prosperity') == [(g.t0, 3)] and vm.got('change_player_relation_with_center') == [(g.t0, 2)], '기부')
    vm.run('dpl_donate', g.t0)
    vm.run('dpl_donate', g.t0 + 1)
    check(vm.gold == 1000 and len(vm.got('change_center_prosperity')) == 1, '기부 대기, 돈 모자람')


def orders(vm):
    g = W(vm)
    K1 = g.K[0]
    t = vm.trp[D.NATIONS[0]['heroes'][0][0]]
    vm.fac_of[t] = K1
    pid = 3001
    vm.parties[pid] = dict(pt=0, slots={}, pris={})
    vm.pos[pid] = vm.pos[g.c0] + 3
    vm.tslots[(t, 10)] = pid
    for p in range(g.t0, g.mine):
        vm.party_fac[p] = 1
    vm.party_fac[g.t0] = vm.party_fac[g.c0] = K1
    O = DD.ORDER_SLOT
    for o, want in ((2, (7, g.c0)), (1, (11, g.main)), (3, (4, g.c0)), (0, (2, 0))):
        vm.asked.clear()
        vm.run('dpl_order', t, o)
        sl = vm.parties[pid]['slots']
        check(sl[O] == o and sl[O + 1] == g.c0 and sl[O + 2] == vm.hours + 72 and vm.got('party_set_ai_state') == [(pid, *want)], f'전령 명령 {o} {vm.got("party_set_ai_state")}')
    vm.run('dpl_order', t, 1)
    vm.hours += 72
    vm.regs[0], vm.regs[1] = 2, 0
    vm.run('npc_decision_checklist_party_ai', t)
    check((vm.regs[0], vm.regs[1]) == (2, 0) and vm.parties[pid]['slots'][O] == 0, '전령 명령 만료')
    vm.tslots[(t, 10)] = -1
    vm.run('dpl_order', t, 1)
    check(len(vm.msgs) == 5, f'부대 없는 영주에게는 안 보냄 {vm.msgs}')
    # OMCS가 같은 파티에 쓰는 슬롯(900 군대 만든 시각, 901 전투 합류 시각)과 겹치지 않는다
    vm.tslots[(t, 10)] = pid
    sl = vm.parties[pid]['slots']
    sl.clear()
    sl[900] = 1234
    vm.run('npc_decision_checklist_party_ai', t)
    check(sl[900] == 1234 and (vm.regs[0], vm.regs[1]) == (2, 0), f'전령 훅이 OMCS 만든 시각을 지우지 않음 {sl}')
    vm.run('dpl_order', t, 1)
    check(sl[900] == 1234, f'전령 명령이 OMCS 만든 시각 자리에 쓰지 않음 {sl}')
    sl.clear()
    vm.run('dpl_order', t, 2)
    sl[901] = vm.hours + 1
    vm.run('npc_decision_checklist_party_ai', t)
    check((vm.regs[0], vm.regs[1]) == (7, g.c0), f'전령 대상 거점이 전투 합류 시각에 덮이지 않음 {vm.regs[0], vm.regs[1]}')


def pool(vm):
    k = DD.KEY['jatu']
    g = W(vm)
    g.rules(pool=1)
    vm.s('dfes_on', 1)
    F = g.F(k)
    ps = [g.party(k, h) for h in range(len(D.NATIONS[k]['heroes']))]
    g.take(k, ps[-1], g.t0)
    check(g.get(k, D.STATE) == D.NATION, '건국')
    S0 = vm.trp[DD.S]
    check(vm.tslots.get((S0, DD.POOL_DAY + k)) == vm.day + 1, '첫 보충일')
    castles = [p for p in range(g.c0, g.v0)][:4]
    for c in castles:
        vm.party_fac[c] = F
    lords = lambda: sum(vm.tslots.get((t, 2)) == 2 and vm.fac_of.get(t) == F for t in range(len(vm.N['trp'])))  # noqa: E731
    n0 = lords()
    d0 = vm.tslots[(S0, DD.POOL_DAY + k)]
    vm.s('dfes_on', 0)
    vm.day += 5
    vm.run('dpl_pool_day', k)
    check(lords() == n0 and vm.tslots[(S0, DD.POOL_DAY + k)] == d0, f'DFES 꺼짐: 예비 영주 보충 없음, 다음 보충일도 그대로 {n0} → {lords()}')
    vm.day -= 5
    vm.s('dfes_on', 1)
    want = min(5 * DD.POOL_PER, DD.MAX_POOL)
    days = []
    for d in range(1, 60):
        vm.day += 1
        before = lords()
        vm.run('dpl_pool_day', k)
        if lords() > before:
            days.append(d)
    check(lords() == want and len(days) == want - n0, f'보충 목표 {n0} → {lords()} / {want}')
    check(days == list(range(1, 1 + 3 * len(days), 3)), f'보충 간격 {days[:5]}')
    p0 = vm.trp[DD.POOL[0]]
    check(vm.tslots[(S0, DD.NAME_AT)] == k * 100 + 1 and vm.tnames[p0] == DD.NAMES[k][0] and vm.fac_of[p0] == F and vm.tslots[(p0, 2)] == 2 and vm.tslots[(p0, 10)] > 0, f'예비 영주 임명 {vm.tslots[(S0, DD.NAME_AT)], vm.tnames.get(p0), vm.fac_of[p0], F, vm.tslots.get((p0, 2)), vm.tslots.get((p0, 10))}')
    check(vm.tnames[vm.trp[DD.POOL[1]]] == DD.NAMES[k][1] and vm.tslots[(S0, DD.COUNT_AT + k)] == len(days), f'이름 순서와 누계 {vm.tnames.get(vm.trp[DD.POOL[1]])} {vm.tslots.get((S0, DD.COUNT_AT + k))} {len(days)}')
    check(say(vm, 'n_lord', s1=f'troop{p0}', s2=f'faction{F}') in vm.msgs, '임명 알림')
    # 영지를 잃어도 남는다
    for c in castles:
        vm.party_fac[c] = 1
    vm.day += 30
    vm.run('dpl_pool_day', k)
    check(lords() == want, '영지를 잃어도 영주는 남음')
    # 해제: 예비로 돌아감
    vm.run('dpl_release', k)
    check(all(vm.tslots[(S0, DD.NAME_AT + j)] == 0 and vm.tnames[vm.trp[DD.POOL[j]]] == '예비 영주' and vm.tslots[(vm.trp[DD.POOL[j]], 2)] == 0
              and vm.fac_of[vm.trp[DD.POOL[j]]] == vm.N['fac'].index('fac_commoners') for j in range(len(days))), '나라가 무너지면 예비로')
    # 다른 나라에 다시 임명될 때 이름은 그 나라 것(누계는 이어짐)
    k2 = DD.KEY['myst']
    ps = [g.party(k2, h, g.t0 + 1) for h in range(len(D.NATIONS[k2]['heroes']))]
    g.take(k2, ps[-1], g.t0 + 1)
    F2 = g.F(k2)
    for c in castles:
        vm.party_fac[c] = F2
    vm.day += 1
    vm.run('dpl_pool_day', k2)
    check(vm.tnames[p0] == DD.NAMES[k2][0] and vm.fac_of[p0] == F2, f'해제된 예비 영주를 다른 나라가 씀 {vm.tnames.get(p0)} {vm.fac_of[p0]} {F2}')
    # 끄면 보충 안 함, 상한 30
    g = W(vm)
    g.rules(pool=0)
    ps = [g.party(k, h) for h in range(len(D.NATIONS[k]['heroes']))]
    g.take(k, ps[-1], g.t0)
    F = g.F(k)
    for c in range(g.c0, g.v0):
        vm.party_fac[c] = F
    vm.day += 5
    n0 = lords()
    vm.run('dpl_pool_day', k)
    check(lords() == n0, '보충 끔')
    vm.s('dpl_pool', 1)
    vm.s('dpl_pool_days', 1)
    for _ in range(80):
        vm.day += 1
        vm.run('dpl_pool_day', k)
    check(lords() == DD.MAX_POOL, f'상한 {lords()}')
    # 국가가 아니면 보충 안 함
    g = W(vm)
    g.rules(pool=1)
    vm.day += 5
    vm.run('dpl_pool_day', k)
    check(vm.tslots.get((S0, DD.NAME_AT), 0) == 0, '중립은 보충 안 함')


def heroes(vm):
    g = W(vm)
    hs = [(i, t, p) for i, ((k, _, _), t, p) in enumerate(zip(DD.HEROES, DD.HERO_TRP, DD.HERO_PT)) if not D.NATIONS[DD.KEY[k]].get('field')]
    i, t, p = hs[0]
    pt = vm.N['pt'].index(p)
    vm.run('dpl_hero_check')
    check(vm.tslot6.get((pt, 6), 0) == 0, '격파 전')
    vm.killed[pt] = 1
    vm.parties[0]['pris'][vm.trp[t]] = 1
    vm.calls.clear()
    vm.run('dpl_hero_check')
    check(vm.tslot6.get((pt, 6)) == 1 and 'dfes_dead' in vm.calls and len(vm.msgs) == 1, '새 영웅 격파 → 영구 이탈')
    vm.calls.clear()
    vm.run('dpl_hero_check')
    check('dfes_dead' not in vm.calls and len(vm.msgs) == 1, '한 번만')
    check(len(hs) == len(DD.HEROES) - sum(1 for k, _, _ in DD.HEROES if D.NATIONS[DD.KEY[k]].get('field')), '이단자 새 영웅은 DFES 처치 기록으로')
    # 새 영웅도 DFES 영웅처럼 국가 영주가 된다
    k = DD.KEY['singal']
    g = W(vm)
    pids = []
    for h, (tt, pp) in enumerate(NAT[k]['heroes']):
        pid = max([*vm.parties, 2000]) + 1
        vm.parties[pid] = dict(pt=vm.N['pt'].index(pp), slots={}, pris={})
        vm.members[pid] = {vm.trp[tt]: 1, vm.trp['trp_bandit']: 200}
        vm.party_fac[pid] = g.F(k)
        vm.pos[pid] = vm.pos[g.t0]
        vm.strength[pid] = 100000
        pids.append(pid)
    g.take(k, pids[-1], g.t0)
    F = g.F(k)
    check(all(vm.tslots.get((vm.trp[tt], 2)) == 2 and vm.fac_of[vm.trp[tt]] == F for tt, _ in NAT[k]['heroes']), '새 영웅도 영주')
    check(g.get(k, D.NH) == 3, f'영웅 수 3 {g.get(k, D.NH)}')


def appear_new(vm):
    g = W(vm)
    for q in range(vm.N['p'].index('p_salt_mine'), vm.N['p'].index('p_spawn_points_end') + 1):
        vm.parties.setdefault(q, dict(pt=-1, slots={}, pris={}))
        vm.pos[q] = 5000 + q
    newpt = {vm.N['pt'].index(p) for p in DD.HERO_PT}
    for on, ap, hours, want in ((1, 0, 168, 1), (1, 7, 168, 0), (0, 0, 168, 0), (1, 0, 167, 0)):
        g = W(vm)
        vm.s('dfes_on', on)
        vm.s('dfes_appear', ap)
        vm.s('dfes_cnt', hours)
        vm.calls.clear()
        before = set(vm.parties)
        vm.run('dpl_tick')
        made = [vm.parties[q]['pt'] for q in set(vm.parties) - before]
        check(vm.calls.count('dpl_appear_new') == want and len(made) == want and set(made) <= newpt, f'새 영웅 출현 {on} {ap} {hours} {made}')
    for _ in range(40):
        before = set(vm.parties)
        vm.run('dpl_appear_new')
        made = [vm.parties[q]['pt'] for q in set(vm.parties) - before]
        check(set(made) <= newpt, f'새 영웅만 {made}')


def ticks(vm):
    g = W(vm)
    vm.s('dpl_cnt', 0)
    n = []
    for _ in range(36):
        vm.calls.clear()
        g.tick()
        n.append(vm.calls.count('dpl_pool_day'))
    check(vm.g('dpl_cnt') == 36 and n[11] == n[35] == D.N and sum(n) == 2 * D.N and vm.calls.count('dpl_envoy') == 1 and vm.calls.count('dpl_hero_check') == 1, f'시간 순환 {sum(n)} {n} {vm.g("dpl_cnt")} {vm.calls.count("dpl_envoy")}')
    appear_new(vm)


def game(vm, src):
    ranges(vm, src)
    load(vm)
    treaty(vm)
    join(vm)
    status(vm)
    expire(vm)
    rules(vm)
    gates(vm)
    ai(vm)
    accept(vm)
    deal(vm)
    envoy(vm)
    gifts(vm)
    orders(vm)
    pool(vm)
    heroes(vm)
    ticks(vm)


# DFES 시나리오(test_dfes)를 이 단계 출력에서 다시 돌릴 때 달라지는 것: 세력마다 영웅이 셋이라 둘만 쓰러뜨려서는 위기·멸망이 아니고, 처지 번호가 하나씩 밀린다
DFES_DIFF = ('국가 위기', '위기 존속', '위기 → 멸망, 부대 소멸', '멸망 알림 하나', '멸망은 영구', '동시 상실 → 멸망', '이단 영웅 하나', '이단 위기', '이단 기준선', '위기에는 원수 없음',
             '이단 출현 조건 kill', '이단 출현 조건 map', '처지 ', '처지: 가신 포로', '처지: 사망·대기·미임명', '처지: 거점 수', '갇힌 곳', '포로가 아니면 갇힌 곳을 쓰지 않음', '현황 문구')


def dfes_again(vm, out):
    """규칙·보충을 끈 채 DFES 시나리오와 현황 화면을 다시 돌린다. 위 예상 차이 말고는 그대로여야 한다(DFES 스크립트를 다시 만든 회귀)."""
    init0 = TD.G.__init__

    def init(self, vm_):
        init0(self, vm_)
        for k, _, _ in DD.OPTS:
            vm_.s(f'dpl_{k}', 0)
    n0, src0 = len(bad), TD.SRC
    TD.G.__init__, TD.SRC, TD.quiet[0] = init, out, True
    try:
        with DF.extended():
            TD.game(vm)
            TD.screen(vm, out)
    finally:
        TD.G.__init__, TD.SRC, TD.quiet[0] = init0, src0, False
    diff = bad[n0:]
    del bad[n0:]
    odd = [x for x in diff if not x.startswith(DFES_DIFF)]
    check(not odd and len(diff) == 22, f'DFES 회귀 {len(diff)}건, 예상 밖 {odd[:5]}')


# ---------------------------------------------------------------- 4. 화면
def screen(vm, d):
    L = read_lines(os.path.join(d, 'presentations.txt'))
    P_ = {}
    for nm in U.SCREENS + ['prsnt_dfes']:
        i = next(k for k, x in enumerate(L) if x.startswith(nm + ' '))
        P_[nm] = [parse_block(L[i + 1 + k].split(), 1)[0] for k in range(3)]
    MAIN, TERMS, LORDS, RULES = U.SCREENS
    S0 = vm.trp[DD.S]
    slot = lambda i: vm.tslots[(S0, DD.UI + i)]  # noqa: E731

    def show(nm):
        vm.overlays.clear()
        vm.ovpos.clear()
        vm.ovsize.clear()
        vm.ovflag.clear()
        vm.ops(P_[nm][0])
        return [o[1] for o in vm.overlays.values() if o[1]]

    def press(nm, i, v=0):
        vm.opened = []
        vm.closed = False
        ov = slot(i)
        check(ov != -1, f'{nm} 요소 {i}')
        vm.ops(P_[nm][2], ov, v)
        return vm.opened
    g = W(vm)
    g.rules(on=1)
    g.player_king()
    K1, K2 = g.K[:2]
    vm.fslots[(K2, 11)] = vm.trp[D.NATIONS[0]['heroes'][0][0]]
    vm.tnames = {vm.trp[D.NATIONS[0]['heroes'][0][0]]: '신성재판관 라스무스스 데바티카'}
    for k in (0, 3, 5, 7, 9, 12):
        g.nation(k)
    vm.s('players_kingdom', g.PSF)
    vm.tslots[(S0, DD.SEL)] = K2
    vm.tslots[(S0, DD.SEL)] = g.PSF
    t = show(MAIN)
    check('군주: 없음' not in t and any(x.startswith('군주: ') for x in t), f'우리 나라 군주는 플레이어 {[x for x in t if x.startswith("군주")]}')
    vm.tslots[(S0, DD.SEL)] = K2
    t = show(MAIN)
    rows = [vm.tslots.get((S0, DD.UI + U.ROWUI + i), -1) for i in range(20)]
    n_rows = sum(r != -1 for r in rows)
    check(n_rows == 1 + 5 + 6 and all(slot(i) != -1 for i in (11, 12, 13, 14, 21, 22, 23, 30, 31, 32)), f'외교 화면 줄 {n_rows}')
    layout(vm, '외교')
    for i in range(n_rows):
        show(MAIN)
        f = vm.tslots[(S0, U.ROWF + i)]
        check(press(MAIN, U.ROWUI + i) == [MAIN] and vm.tslots[(S0, DD.SEL)] == f, f'나라 줄 {i}')
    vm.tslots[(S0, DD.SEL)] = K2
    show(MAIN)
    check(press(MAIN, 12) == [MAIN] and vm.tslots[(S0, DD.ENV_FAC)] == K2 and vm.tslots[(S0, DD.ENV_KIND)] == 2, '조약 버튼 → 사절')
    t = show(MAIN)
    check(slot(11) == -1 and slot(21) == -1, '사절이 나가 있으면 버튼 없음')
    vm.tslots[(S0, DD.ENV_FAC)] = 0
    g.treaty(g.PSF, K2, 30)
    show(MAIN)
    check(slot(11) == -1 and slot(12) == -1 and slot(13) != -1 and slot(14) != -1, '이미 맺은 단계 아래는 숨김')
    show(MAIN)
    check(press(MAIN, 21) == [MAIN] and vm.tslots[(S0, DD.POP)] == 1, '선전포고 확인 창')
    show(MAIN)
    check(press(MAIN, 40) == [MAIN] and vm.wars() == [(g.PSF, K2)] and vm.tslots[(S0, DD.POP)] == 0, '선전포고')
    g.rel(g.PSF, K2, -10)
    show(MAIN)
    check(slot(20) != -1 and slot(11) == -1, '전쟁 중엔 강화 버튼')
    check(press(MAIN, 20) == [TERMS] and vm.tslots[(S0, DD.TERMS_FAC)] == K2 and vm.tslots[(S0, DD.TERMS_FROM)] == 0, '강화 조건으로')
    vm.gold = 50000
    vm.party_fac[g.t0] = K2
    vm.party_fac[g.c0] = g.PSF
    show(TERMS)
    layout(vm, '강화 조건')
    check(press(TERMS, 3) == [TERMS] and press(TERMS, 4) == [TERMS] and vm.tslots[(S0, DD.TERMS_GOLD)] == 6000, '공물 버튼')
    press(TERMS, 5)
    first = vm.tslots[(S0, DD.TERMS_WANT)]
    check(vm.party_fac.get(first) == K2, f'요구 영지 순환 {first}')
    press(TERMS, 7)
    check(vm.tslots[(S0, DD.TERMS_GIVE)] == min(p for p in range(g.t0, g.v0) if vm.party_fac.get(p) == g.PSF), '양도 영지 순환')
    show(TERMS)
    check(press(TERMS, 9) == [MAIN] and vm.tslots[(S0, DD.ENV_KIND)] == 5 and vm.tslots[(S0, DD.ENV_GOLD)] == 6000, '강화 사절')
    # 상대 사절의 강화 제안에서 연 조건 화면(FROM 1): 바로 평가
    vm.tslots[(S0, DD.ENV_FAC)] = 0
    vm.tslots[(S0, DD.TERMS_FROM)] = 1
    vm.tslots[(S0, DD.TERMS_GOLD)] = 0
    vm.tslots[(S0, DD.TERMS_WANT)] = -1
    vm.tslots[(S0, DD.TERMS_GIVE)] = -1
    vm.tslots[(S0, U.DONE)] = 0
    show(TERMS)
    press(TERMS, 9)
    check(vm.closed and vm.tslots[(S0, U.DONE)] == 1 and vm.got('diplomacy_start_peace_between_kingdoms')[-1:] == [(g.PSF, K2, 1)], '제안 수락 → 매듭')
    # 선물
    vm.gold = 2000
    show(MAIN)
    check(press(MAIN, 22) == [MAIN] and vm.gold == 1000, '군주 선물')
    # 전령
    t0 = vm.trp[D.NATIONS[1]['heroes'][0][0]]
    vm.fac_of[t0] = g.PSF
    vm.tslots[(t0, 2)] = 2
    vm.tslots[(t0, 10)] = 3001
    vm.parties[3001] = dict(pt=0, slots={}, pris={})
    vm.pos[3001] = 0
    show(MAIN)
    check(press(MAIN, 30) == [LORDS], '전령 화면으로')
    show(LORDS)
    layout(vm, '전령')
    check(press(LORDS, 0) == [LORDS] and vm.tslots[(S0, U.LSEL)] == t0, '영주 고르기')
    show(LORDS)
    check(press(LORDS, 31) == [LORDS] and vm.parties[3001]['slots'][DD.ORDER_SLOT] == 1, '따르라 명령')
    check(press(LORDS, 41) == [] and vm.closed, '전령 닫기')
    # 규칙
    show(MAIN)
    check(press(MAIN, 31) == [RULES] and vm.tslots[(S0, U.FROM)] == 0, '규칙 화면으로')
    show(RULES)
    layout(vm, '규칙')
    press(RULES, 0, 0)
    press(RULES, 10, 7)
    check(vm.g('dpl_on') == 0 and vm.g('dpl_pool_days') == 7, '규칙 바꾸기')
    press(RULES, 10, 99)
    check(vm.g('dpl_pool_days') == DD.POOL_DAYS[2], '보충 간격 상한')
    check(press(RULES, 20) == [RULES] and vm.g('dpl_on') == 1 and vm.g('dpl_pool_days') == DD.POOL_DAYS[0], '기본값')
    check(press(RULES, 21) == [MAIN], '규칙 닫기 → 외교')
    vm.tslots[(S0, U.FROM)] = 1
    check(press(RULES, 21) == ['prsnt_dfes'], '규칙 닫기 → DFES 현황')
    # 국왕이 아니면 행동 버튼 없음
    vm.fslots[(g.PSF, 11)] = -1
    t = show(MAIN)
    check(all(slot(i) == -1 for i in (11, 12, 13, 14, 20, 21, 30)) and slot(31) != -1, f'국왕 아님: 버튼 없음 {[slot(i) for i in (11, 12, 13, 14, 20, 21, 30, 31)]}')
    layout(vm, '외교(국왕 아님)')


def colors(a, b):
    """factions.txt: 색 칸만 바뀌고, 새 색은 서로·고정 색과 dE2000 >= 18, 밝기 L* >= 50."""
    want = {f: new for f, _, new in DC.COLORS}
    got = {}
    for x, y in zip(a, b):
        tx, ty = x.split(' '), y.split(' ')
        diff = [j for j in range(max(len(tx), len(ty))) if tx[j:j + 1] != ty[j:j + 1]]
        for j in diff:
            fac = ty[j - 3] if j >= 3 else ''
            check(fac in want, f'factions.txt 색 아닌 칸이 바뀜 {y[:60]}')
            got[fac] = int(ty[j])
    check(got == want, f'factions.txt 색 {sorted(set(want) ^ set(got))}')
    pal = {**{f: c for f, c in want.items() if f != 'fac_noldor_castle'}, **DC.FIXED}
    d, p, q = PC.closest(pal)
    check(d >= 18, f'가장 가까운 두 세력 색 {p}·{q} dE2000 {d:.1f}')
    dark = [f for f, c in want.items() if PC.lab(c)[0] < 50]
    check(not dark, f'어두운 세력 색 {dark}')


def files(src, out):
    N0, N1 = load_names(src), load_names(out)
    for k in N0:
        check(N1[k][:len(N0[k])] == N0[k], f'{k}: 기존 순서')
    add = dict(trp=len(DD.TROOPS), pt=len(DD.HERO_PT), prsnt=4, menu=1)
    for k, n in add.items():
        check(len(N1[k]) == len(N0[k]) + n, f'{k} 개수 {len(N1[k]) - len(N0[k])}')
    check(N1['trp'].index(DD.HERO_TRP[0]) == DD.P0 and N1['trp'].index(DD.S) == DD.P1 and N1['var'].index('dpl_ver') == DD.BASE, '세이브 번호')
    check([x for x in N1['script'] if x.startswith('dpl_')] == P.NAMES, '스크립트 목록')
    for f in ('simple_triggers.txt', 'triggers.txt', 'factions.txt', 'parties.txt', 'item_kinds1.txt', 'quests.txt', 'strings.txt'):
        a, b = (read_lines(os.path.join(d, f)) for d in (src, out))
        check(len(a) == len(b) and a[:2] == b[:2], f'{f} 줄 수')
        if f == 'factions.txt':
            colors(a, b)
        elif f not in ('simple_triggers.txt', 'triggers.txt'):
            check(a == b, f'{f} 그대로')
    T0, T1 = (read_lines(os.path.join(d, 'troops.txt')) for d in (src, out))
    check(T1[2:len(T0) - 1] == T0[2:-1] or T1[2:102] == T0[2:102], '기존 병종 그대로')
    for t in DD.HERO_TRP + DD.POOL:
        i = next(k for k, x in enumerate(T1) if x.startswith(t + ' '))
        check(int(T1[i].split()[4]) & 0x10, f'{t} 영웅')
    rows = {x.split()[0]: x.split() for x in read_lines(os.path.join(out, 'party_templates.txt')) if x.startswith('pt_dpl_h_')}
    for (k, _, _), p, t in zip(DD.HEROES, DD.HERO_PT, DD.HERO_TRP):
        check(rows[p][4] == str(N1['fac'].index(NAT[DD.KEY[k]]['fac'])) and rows[p][6] == str(N1['trp'].index(t)), f'{p} 틀 세력·선두')
    C0, C1 = (read_lines(os.path.join(d, 'conversation.txt')) for d in (src, out))
    check(len(C1) == len(C0) + 8 and sum(x.startswith('dlga_') and 'dpl_gift' in x for x in C1) >= 4, '대화 8줄')
    M = read_lines(os.path.join(out, 'menus.txt'))
    for k in (U.CAMP_OPT, 'mno_dpl_peace_terms', 'mno_dpl_donate_town', 'mno_dpl_donate_village', 'menu_dpl_offer'):
        check(sum(k in x.split() for x in M) == 1, f'메뉴 {k}')


def slots(tmp):
    """파티 슬롯: 앞 단계(OMCS·OSO)와 겹치지 않고, 겹치면 빌드가 멈춘다."""
    mine = set(range(DD.ORDER_SLOT, DD.ORDER_SLOT + 3))
    use = [{omcs_core.BORN_SLOT}, {omcs_growth.JOIN_SLOT}, {oso_const.CKO_GEM_SLOT}, mine]
    check(len(set().union(*use)) == sum(map(len, use)) and set().union(*use) <= pf.SLOT_RESERVED['p'], f'파티 슬롯이 서로 겹치지 않고 모두 예약돼 있음 {use} {sorted(pf.SLOT_RESERVED["p"])}')
    hit = mine & pf.slot_usage_text(SRC)['p']
    check(not hit, f'20단계 입력이 전령 슬롯을 쓰지 않음 {sorted(hit)}')
    old = DD.ORDER_SLOT
    DD.ORDER_SLOT = 900
    try:
        P.build(SRC, os.path.join(tmp, 'slot'))
        check(False, '겹치는 전령 슬롯을 거부해야 함')
    except PortError:
        pass
    finally:
        DD.ORDER_SLOT = old


def main():
    if SRC is None:
        raise SystemExit('사용: py -I -X utf8 tools/wbmerge/test_dpl.py <체인 출력의 base19>')
    tmp = tempfile.mkdtemp(prefix='dpl_')
    out = os.path.join(tmp, 'o')
    try:
        P.build(SRC, out)
        files(SRC, out)
        slots(tmp)
        vm = VM(out)
        game(vm, SRC)
        screen(vm, out)
        dfes_again(VM(out), out)
        for src, dst in ((out, os.path.join(tmp, 'x')), (SRC, os.path.join(tmp, 'Modules', 'y'))):
            try:
                P.build(src, dst)
                check(False, '거부해야 하는 입력')
            except PortError:
                pass
        r = len(bad)
        print('기능 시험', '통과' if not r else f'실패 {r}건')
        sys.exit(1 if r else 0)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


if __name__ == '__main__':
    main()
