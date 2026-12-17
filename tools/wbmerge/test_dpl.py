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
import test_oso as TO  # noqa: E402
import test_dfes as TD  # noqa: E402
import dfes_data as D  # noqa: E402
import dpl_data as DD  # noqa: E402
import dpl_patch as P  # noqa: E402
import dpl_ranges as DR  # noqa: E402
import dpl_dfes as DF  # noqa: E402
import dpl_ui as U  # noqa: E402
import dpl_colors as DC  # noqa: E402
import palette_check as PC  # noqa: E402
import oso_ui as O  # noqa: E402
import omcs_core  # noqa: E402
import omcs_growth  # noqa: E402
import oso_const  # noqa: E402
import port_features as pf  # noqa: E402
from wbfmt import read_lines, write_lines, load_names, parse_block, TAG_SHIFT, IDX_MASK  # noqa: E402
from port_items import PortError, OPC  # noqa: E402

check, bad = TD.check, TD.bad
NAT = DF.nations()


class VM(TD.VM):
    STUB = TD.VM.STUB | {'exchange_prisoners_between_factions', 'update_faction_notes', 'diplomacy_start_peace_between_kingdoms', 'give_center_to_faction',
                         'change_player_relation_with_troop', 'change_center_prosperity', 'change_player_relation_with_center'}

    def reset(self):
        super().reset()
        self.dialogs, self.lordrel, self.pw, self.relmul, self.clobber = [], 0, 1, 1, ''
        self.fcolor = {}
        self.active_prsnt = None      # 떠 있는 화면 번호(is_presentation_active)

    def extra_cond(self, n, a, v):
        if n == 'is_presentation_active':
            return self.ix(v(0)) == self.active_prsnt
        return super().extra_cond(n, a, v)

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
            if self.clobber:      # 원본 판단 스크립트가 s1을 덮는 흉내
                self.strs[1] = self.clobber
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
        elif n in ('troop_equip_items', 'position_set_z', 'set_game_menu_tableau_mesh'):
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


def menu_opts(d, m):
    """메뉴 m의 [(선택지 ID, 조건 블록, 문구, 결과 블록)]."""
    L = read_lines(os.path.join(d, 'menus.txt'))
    i = next(k for k, x in enumerate(L) if x.split()[:1] == [m])
    t, out, j = L[i + 1].split(), [], 0
    while j < len(t):
        c, k = parse_block(t, j + 1)
        q, e = parse_block(t, k + 1)
        out.append((t[j], c, t[k], q))
        j = e + 1
    return out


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
    # 활동 영주 절(DFES가 가신만 넣고 영주 표시 검사가 뒤에 없는 곳): 중립 영웅·예비 영주·새 영웅은 영주 표시가 있을 때만 통과
    act = C.block('scripts|x|0', [[ib | OR, [x, TRP | DR.V0, TRP | (DR.V0 + DR.N_V)]], [ib | OR, [x, TRP | 505, TRP | 635]], [ib, [x, TRP | 3124, TRP | 3184]]])[0]
    for t, mark, want in ((DR.V0, 0, True), (505, 0, True), (3124, 0, True), (DD.P0, 0, False), (DD.P0, 2, True), (DD.P1 - 1, 2, True), (DD.P1, 2, False), (100, 0, False), (100, 2, False),
                          (DR.H0, 0, False), (DR.H0, 2, True), (DR.H1 - 1, 0, False), (DR.H1 - 1, 2, True), (DR.H0 - 1, 2, False), (DR.H1, 2, False)):
        vm.reset()
        vm.tslots[(t, 2)] = mark
        vm.regs[0] = t
        check(vm.cond(act) == want, f'활동 영주 절: 진리표 {t} 표시 {mark}')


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
    g.rel(K1, J, 0)      # 시험 세계의 처음 관계 -20은 전쟁이라 조약을 맺지 않는다
    vm.run('dpl_treaty', K1, J, 3)
    check(vm.fslots.get((K1, 120 + J - g.PSF + 2400)) == 60 and vm.fslots.get((J, g.ts(K1))) == 60, 'DFES 국가 조약 칸')
    # 맺는 순간의 상태를 다시 본다
    def cells(a, b):
        return vm.fslots.get((a, g.ts(b)), 0), vm.fslots.get((b, g.ts(a)), 0)
    g = W(vm)
    g.rules()
    g.rel(K1, K2, -20)
    vm.run('dpl_treaty', K1, K2, 1)
    check(vm.regs.get(0) == 0 and cells(K1, K2) == (0, 0) and vm.relation[(K1, K2)] == -20 and not vm.msgs, f'조약: 전쟁 중이면 맺지 않음 {cells(K1, K2)} {vm.relation[(K1, K2)]}')
    for have, kind in ((80, 1), (40, 2), (61, 3)):
        g = W(vm)
        g.rules()
        g.treaty(K1, K2, have)
        vm.run('dpl_treaty', K1, K2, kind)
        check(vm.regs.get(0) == 2 and cells(K1, K2) == (have, have) and not vm.msgs, f'조약: 높은 조약은 낮추지 않음 {have} {kind} {cells(K1, K2)}')
    g.treaty(K1, K2, 39)
    vm.regs[0] = 9
    vm.run('dpl_treaty', K1, K2, 2)
    check(vm.regs[0] == 1 and cells(K1, K2) == (40, 40), f'조약: 맺으면 reg0 1 {vm.regs[0]} {cells(K1, K2)}')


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


def found(vm):
    """건국 휴전: DFES가 넣는 30은 이 단계에서 무역으로 읽히므로 20(불가침)으로 맞춘다."""
    k = DD.KEY['jatu']
    g = W(vm)
    g.rules()
    ps = [g.party(k, h) for h in range(len(D.NATIONS[k]['heroes']))]
    g.take(k, ps[-1], g.t0)
    F, K2 = g.F(k), g.K[1]
    cells = vm.fslots.get((F, g.ts(K2))), vm.fslots.get((K2, g.ts(F)))
    vm.run('dpl_status', F, K2)
    check(cells == (20, 20) and (vm.regs[0], vm.regs[1]) == (1, 20), f'건국 휴전은 불가침 {cells} {vm.regs[0], vm.regs[1]}')
    with DF.extended():
        body = DF.DS.scripts('0')['dfes_found']
    i = next(j for j, x in enumerate(body) if x.startswith('faction_set_slot ') and x.endswith(' 30'))
    try:
        DF.found_truce(body[:i] + body[i + 1:])
        check(False, '건국 휴전 치환: 넷이 아니면 멈춤')
    except PortError as e:
        check('3' in str(e), f'건국 휴전 치환: 넷이 아니면 멈춤 {e}')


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
    Mn = g.nation(DD.KEY['melitine'])
    g.rel(Mn, J, 0)
    vm.run('dpl_rules')
    check((B, J) in vm.wars() and all(vm.relation[(B, f)] == 0 for f in others if f not in (J, g.F(DD.KEY['myst']))) and vm.relation[(B, g.F(DD.KEY['myst']))] == -50, f'P4 원정대 {vm.wars()}')
    check((Mn, J) in vm.wars(), f'P4 멜리틴도 {vm.wars()}')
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
             ((S_, g.DSHAR), dict(p1=1, p3=1), 0), ((K1, g.K[1]), dict(p1=1, p2=1, p3=1, p4=1), 0),
             ((B, J), dict(p4=1), 1), ((J, B), dict(p4=1), 1), ((B, J), {}, 0), ((B, K1), dict(p4=1), 0)]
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
    g.rules(p4=1)
    vm.s('dfes_on', 0)
    vm.run('dpl_nopeace', B, J)
    check(vm.regs[0] == 0, f'강화 금지: DFES 꺼짐이면 P4도 없음 {vm.regs[0]}')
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
    S0 = vm.trp[DD.S]
    vm.tslots[(S0, DD.OFFER_STEP)] = 1
    day()
    check(vm.tslots[(S0, DD.OFFER_STEP)] == 0, '제안을 낼 때 첫 단계')
    check(vm.tslots.get((S0, DD.OFFER_FAC)) == K2 and vm.tslots.get((S0, DD.OFFER_KIND)) == 1 and vm.got('add_notification_menu') == [(vm.N['menu'].index('menu_dpl_offer'), K2, 1)]
          and vm.fslots.get((g.PSF, g.ts(K2)), 0) == 0, '플레이어 나라에 제안')
    day()
    check(not vm.got('add_notification_menu') and vm.fslots.get((g.PSF, g.ts(K2)), 0) == 0, '제안은 한 번에 하나')
    # 메뉴가 뜨지 못한 제안은 3일 뒤 지운다(조약 AI를 꺼도)
    vm.s('dpl_on', 0)
    vm.day += 2
    day()
    check(vm.tslots[(S0, DD.OFFER_FAC)] == K2, '제안 칸: 이틀째는 그대로')
    vm.day += 1
    vm.tslots[(S0, DD.OFFER_STEP)] = 1
    day()
    check(vm.tslots[(S0, DD.OFFER_FAC)] == 0 and vm.tslots[(S0, DD.OFFER_STEP)] == 0, f'제안 칸: 3일 뒤 비움 {vm.tslots[(S0, DD.OFFER_FAC)]} {vm.tslots[(S0, DD.OFFER_STEP)]}')
    vm.s('dpl_on', 1)
    day()
    check(len(vm.got('add_notification_menu')) == 1 and vm.tslots[(S0, DD.OFFER_FAC)] == K2, f'제안 칸: 비운 뒤 다시 제안 {vm.got("add_notification_menu")}')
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
    # 옮기지 못한 영지는 거점 이름을 적어 알린다
    for own, siege, key in (((1, 1), -1, 'n_fief_x'), ((K2, 1), 0, 'n_fief_s')):
        g = W(vm)
        g.rules()
        g.player_king()
        vm.party_fac[g.t0], vm.party_fac[g.c0] = own
        vm.parties[g.t0]['slots'][54] = siege
        give = g.c0 if key == 'n_fief_x' else -1
        vm.run('dpl_deal', K2, 5, 0, g.t0, give)
        want = [say(vm, key, s1=f'party{p}') for p in (g.t0, give) if p != -1]
        check(vm.got('give_center_to_faction') == [] and vm.msgs == want and vm.got('diplomacy_start_peace_between_kingdoms') == [(g.PSF, K2, 1)],
              f'영지: {"주인이 바뀌면" if give != -1 else "포위 중이면"} 알림 {vm.msgs}')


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
    # 왕위를 잃었거나 상대 나라가 사라졌으면 알리고 끝(돈과 영지는 그대로)
    def back(kind, gold, then):
        g = W(vm)
        g.rules()
        g.player_king()
        g.rel(K2, g.PSF, 30)
        vm.gold = 10000
        vm.run('dpl_send', K2, kind, gold, g.t0, g.c0)
        then(g)
        vm.msgs.clear()
        vm.hours += 100
        vm.run('dpl_envoy')
        return g

    def gone(nm):
        check(vm.tslots[(S0, DD.ENV_FAC)] == 0 and vm.msgs == [say(vm, 'n_lost', s1=f'faction{K2}')] and len(vm.dialogs) == 1 and vm.gold == 10000
              and not vm.got('give_center_to_faction') and not vm.got('diplomacy_start_peace_between_kingdoms'), f'{nm} {vm.msgs} {vm.dialogs}')
    back(5, 3000, lambda g: vm.fslots.__setitem__((g.PSF, 11), -1))
    gone('사절: 왕이 아니면 알림')
    back(5, 3000, lambda g: vm.fslots.__setitem__((K2, 21), 1))
    gone('사절: 상대 나라가 사라지면 알림')
    # 사절이 오가는 동안 상태가 바뀌었다
    k1 = vm.qtext[vm.N['qstr'].index('qstr_dpl_k1')]
    g = back(1, 0, lambda g: g.treaty(g.PSF, K2, 80))
    check(vm.fslots[(g.PSF, g.ts(K2))] == 80 and vm.msgs[-1:] == [say(vm, 'n_keep', s1=f'faction{K2}', s2=k1)] and len(vm.dialogs) == 1, f'사절: 높은 조약이 있으면 없던 일 {vm.fslots[(g.PSF, g.ts(K2))]} {vm.msgs}')
    g = back(1, 0, lambda g: g.rel(g.PSF, K2, -20))
    check(vm.fslots.get((g.PSF, g.ts(K2)), 0) == 0 and vm.relation[(g.PSF, K2)] == -20 and vm.msgs[-1:] == [say(vm, 'n_void', s1=f'faction{K2}', s2=k1)] and len(vm.dialogs) == 1, f'사절: 전쟁이 나면 없던 일 {vm.msgs}')


def menu_head(d, m):
    """메뉴 m의 (글, 머리 블록)."""
    t = next(x for x in read_lines(os.path.join(d, 'menus.txt')) if x.split()[:1] == [m]).split()
    return t[2], parse_block(t, 4)[0]


def talk_lines(d):
    """conversation.txt의 {줄 이름: (줄 번호, 조건 블록)}: 선물 줄과 작별 줄."""
    out = {}
    for i, x in enumerate(read_lines(os.path.join(d, 'conversation.txt'))):
        t = x.split()
        if t and ('dpl_gift' in t[0] or t[0] in ('dlga_lord_talk:lord_leave_prison', 'dlga_lady_talk:lady_leave')):
            out.setdefault(t[0], (i, parse_block(t, 3)[0]))
    return out


def gifts(vm, d):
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
    check(vm.regs[0] == 2 and vm.gold == 500, f'선물 돈 모자람 {vm.regs[0]}')
    # 관계가 상한이면 돈·대기·관계(배율의 나머지)를 건드리지 않고 알린다
    def give(shown, base, mul):
        W(vm)
        vm.gold, vm.relmul, vm.lordrel = 6000, mul, shown
        vm.tslots[(t, 22)] = base
        vm.run('dpl_gift', t, 5000)
        return vm.regs[0], vm.gold, len(vm.got('change_player_relation_with_troop')), vm.tslots.get((vm.trp[DD.S], DD.GIFT_AT + t), 0), vm.lordrel
    for nm, shown, base in (('보이는 관계 100', 100, 0), ('원 관계 100', 50, 100)):
        got = give(shown, base, 1)
        check(got == (3, 6000, 0, 0, shown) and vm.msgs[-1:] == [say(vm, 'n_gift_full', s1=f'troop{t}')], f'선물: {nm}이면 보내지 않음 {got} {vm.msgs}')
    got = give(50, 0, 0)
    check(got == (1, 1000, 1, vm.day + 7, 50) and vm.msgs[-1:] == [say(vm, 'n_gift', s1=f'troop{t}', reg1=0)], f'선물: 배율로 0이어도 받는다 {got} {vm.msgs}')
    # 선물 대화 줄의 조건
    lines = talk_lines(d)
    picks = [lines[f'dlga_{w}_talk:dpl_gift_{w}_{n}'][1] for w in ('lord', 'lady') for n in (1000, 3000)]
    for nm, rel, shown, base, sent, want in (('평소에는 보임', 0, 0, 0, 0, True), ('전쟁 중인 세력은 숨김', -5, 0, 0, 0, False), ('대기 중 숨김', 0, 0, 0, 1, False),
                                             ('대기가 끝나면 보임', 0, 0, 0, 8, True), ('상한이면 숨김', 0, 100, 0, 0, False), ('원 관계 상한이면 숨김', 0, 50, 100, 0, False)):
        W(vm)
        vm.fac_of[t] = g.K[0]
        g.rel(g.K[0], vm.N['fac'].index('fac_player_faction'), rel)
        vm.s('g_talk_troop', t)
        vm.gold = 6000
        if sent:
            vm.run('dpl_gift', t, 1000)
            vm.day += sent - 1
        vm.lordrel = shown
        vm.tslots[(t, 22)] = base
        got = [vm.cond(c) for c in picks]
        check(got == [want] * 4, f'선물 줄: {nm} {got}')
    g = W(vm)
    vm.gold = 3000
    vm.run('dpl_donate', g.t0)
    check(vm.gold == 1000 and vm.got('change_center_prosperity') == [(g.t0, 3)] and vm.got('change_player_relation_with_center') == [(g.t0, 2)], '기부')
    vm.run('dpl_donate', g.t0)
    check(vm.msgs[-1:] == [say(vm, 'n_donate_wait')], f'기부 대기 알림 {vm.msgs[-1:]}')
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
    # 예비 영주가 바닥나면(모든 이름 칸이 참) 아무도 임명하지 않는다
    def nation(n):
        """새 세계: k가 거점 n + 1개를 가진 국가."""
        g = W(vm)
        g.rules(pool=1)
        vm.s('dfes_on', 1)
        ps = [g.party(k, h) for h in range(len(D.NATIONS[k]['heroes']))]
        g.take(k, ps[-1], g.t0)
        for c in castles[:n]:
            vm.party_fac[c] = g.F(k)
        return g

    def days_on(n):
        for _ in range(n):
            vm.day += 3
            vm.run('dpl_pool_day', k)
    nation(4)
    n0 = lords()
    for j in range(DD.N_POOL):
        vm.tslots[(S0, DD.NAME_AT + j)] = k * 100 + 1
    days_on(1)
    check(lords() == n0, f'예비 영주가 바닥나면 임명 없음 {n0} → {lords()}')
    # 해제할 때 다른 나라로 옮겨 간 사람은 그대로 둔다
    g = nation(4)
    days_on(2)
    a, b = (vm.trp[DD.POOL[j]] for j in (0, 1))
    check(vm.fac_of[a] == vm.fac_of[b] == g.F(k), '해제 준비: 둘 임명')
    vm.fac_of[a] = g.K[0]
    keep = vm.tslots[(S0, DD.NAME_AT)]
    vm.run('dpl_release', k)
    com = vm.N['fac'].index('fac_commoners')
    check((vm.fac_of[a], vm.tslots[(a, 2)], vm.tslots[(S0, DD.NAME_AT)], vm.tnames[a]) == (g.K[0], 2, keep, DD.NAMES[k][0])
          and (vm.fac_of[b], vm.tslots[(b, 2)], vm.tslots[(S0, DD.NAME_AT + 1)], vm.tnames[b]) == (com, 0, 0, '예비 영주'),
          f'해제: 옮겨 간 영주는 그대로 {vm.fac_of[a], vm.tslots[(a, 2)], vm.tslots[(S0, DD.NAME_AT)], vm.tnames[a]} {vm.fac_of[b], vm.tslots[(b, 2)]}')
    # 다시 임명되는 예비 영주는 앞서 걸치던 장비를 벗는다(착용 칸 0~9)
    nation(4)
    vm.inv[(p0, 0)], vm.inv[(p0, 9)] = [1, 0, 1], [1, 0, 1]
    days_on(1)
    check(vm.tslots.get((p0, 2)) == 2 and all((p0, j) not in vm.inv for j in range(10)), f'임명: 옛 장비를 벗김 {vm.tslots.get((p0, 2))} {[j for j in range(10) if (p0, j) in vm.inv]}')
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


def game(vm, src, out):
    ranges(vm, src)
    load(vm)
    treaty(vm)
    join(vm)
    status(vm)
    found(vm)
    expire(vm)
    rules(vm)
    gates(vm)
    ai(vm)
    accept(vm)
    deal(vm)
    envoy(vm)
    gifts(vm, out)
    orders(vm)
    pool(vm)
    heroes(vm)
    ticks(vm)


# DFES 시나리오(test_dfes)를 이 단계 출력에서 다시 돌릴 때 달라지는 것: 세력마다 영웅이 셋이라 둘만 쓰러뜨려서는 위기·멸망이 아니고, 처지 번호가 하나씩 밀린다
DFES_DIFF = ('국가 위기', '위기 존속', '위기 → 멸망, 부대 소멸', '멸망 알림 하나', '멸망은 영구', '동시 상실 → 멸망', '이단 영웅 하나', '이단 위기', '이단 기준선', '위기에는 원수 없음',
             '이단 출현 조건 kill', '이단 출현 조건 map', '처지 ', '처지: 가신 포로', '처지: 사망·대기·미임명', '처지: 거점 수', '갇힌 곳', '포로가 아니면 갇힌 곳을 쓰지 않음', '현황 문구',
             '두 신생국의 휴전', *[f'{n["key"]} 외교' for n in D.NATIONS])      # 건국 휴전은 30일이 아니라 20일(불가침)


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
    check(not odd and len(diff) == 36, f'DFES 회귀 {len(diff)}건, 예상 밖 {odd[:5]}')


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
        vm.ovcol.clear()
        vm.ovmesh.clear()
        vm.ovrow.clear()
        vm.ops(P_[nm][0])
        return [o[1] for o in vm.overlays.values() if o[1]]

    def esc(nm):
        vm.opened, vm.closed, vm.key = [], False, 1
        vm.ops(P_[nm][1])
        vm.key = None
        return vm.opened

    def wells():
        return [tuple(round(x) for x in b[1:]) for b in TO.mesh_boxes(vm) if b[0].startswith('목록 바탕')]

    def lines(at, n):
        """줄 요소 at~at+n-1 가운데 그려진 수."""
        return sum(slot(at + i) != -1 for i in range(n))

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
    check(wells() == [(52, 498, 201, 629)], f'외교 목록 바탕 {wells()}')
    for i in range(n_rows):
        show(MAIN)
        f = vm.tslots[(S0, U.ROWF + i)]
        check(press(MAIN, U.ROWUI + i) == [MAIN] and vm.tslots[(S0, DD.SEL)] == f, f'나라 줄 {i}')
    vm.tslots[(S0, DD.SEL)] = K2
    show(MAIN)
    check(press(MAIN, 12) == [MAIN] and vm.tslots[(S0, DD.ENV_FAC)] == K2 and vm.tslots[(S0, DD.ENV_KIND)] == 2, '조약 버튼 → 사절')
    show(MAIN)
    check(slot(11) == -1 and slot(21) != -1, '사절 중: 선전포고는 보임')
    vm.tslots[(S0, DD.SEL)] = K1
    show(MAIN)
    check(slot(11) == -1 and slot(21) != -1, '사절 중: 다른 나라에도 선전포고는 보임')
    layout(vm, '외교(사절 중)')
    vm.tslots[(S0, DD.SEL)] = K2
    vm.tslots[(S0, DD.ENV_FAC)] = 0
    g.treaty(g.PSF, K2, 30)
    show(MAIN)
    check(slot(11) == -1 and slot(12) == -1 and slot(13) != -1 and slot(14) != -1, '이미 맺은 단계 아래는 숨김')
    show(MAIN)
    check(press(MAIN, 21) == [MAIN] and vm.tslots[(S0, DD.POP)] == 1, '선전포고 확인 창')
    t = [x for x in show(MAIN) if '명분 없이' in x]
    check(len(t) == 1 and all(TD.width(x, 900) <= 680 for x in t[0].split('^')), f'선전포고 확인 글 {t} {[TD.width(x, 900) for q in t for x in q.split("^")]}')
    other = [i for i in (11, 12, 13, 14, 21, 22, 23, 30, 31, 32, *range(U.ROWUI, U.ROWUI + 20)) if slot(i) != -1]
    check(not other and slot(40) != -1 and slot(41) != -1, f'확인 창: 본문 없음 {other}')
    layout(vm, '외교 확인 창')
    check(sum(a == 0 for a in vm.ovalpha.values()) == 1, f'확인 창: 하단 띠를 숨김 {vm.ovalpha}')
    check(press(MAIN, 41) == [MAIN] and vm.tslots[(S0, DD.POP)] == 0 and not vm.wars(), '확인 창: 취소')
    vm.tslots[(S0, DD.POP)] = 1
    check(esc(MAIN) == [MAIN] and not vm.closed and vm.tslots[(S0, DD.POP)] == 0, '확인 창: Esc')
    for nm, at, key, v in (('이미 전쟁 중이면', vm.relation, (g.PSF, K2), -20), ('국왕이 아니면', vm.fslots, (g.PSF, 11), -1)):
        old = at.get(key, 0)
        vm.tslots[(S0, DD.POP)] = 1
        show(MAIN)
        at[key] = v
        check(press(MAIN, 40) == [MAIN] and not vm.wars() and vm.tslots[(S0, DD.POP)] == 0, f'확인: {nm} 선전포고 없음 {vm.wars()}')
        at[key] = old
        vm.asked.clear()
    vm.tslots[(S0, DD.POP)] = 1
    show(MAIN)
    check(press(MAIN, 40) == [MAIN] and vm.wars() == [(g.PSF, K2)] and vm.tslots[(S0, DD.POP)] == 0, '선전포고')
    g.rel(g.PSF, K2, -10)
    show(MAIN)
    check(slot(20) != -1 and slot(11) == -1 and slot(21) == -1, '전쟁 중엔 강화 버튼')
    c = TO.text_color(vm, say(vm, 'st5'))
    check(c and set(c) == {0x9A4800}, f'전쟁 글자색은 고른 줄과 다르다 {c}')
    check(press(MAIN, 20) == [TERMS] and vm.tslots[(S0, DD.TERMS_FAC)] == K2 and vm.tslots[(S0, DD.TERMS_FROM)] == 0, '강화 조건으로')
    vm.gold = 50000
    vm.party_fac[g.t0] = K2
    vm.party_fac[g.c0] = g.PSF
    t = show(TERMS)
    layout(vm, '강화 조건')
    check(f'강화 조건: {vm.N["fac"][K2]}' in t and 'Esc: 취소' in t and 'Esc: 닫기' not in t, f'강화 조건: 제목과 Esc 안내 {[x for x in t if "강화 조건" in x or "Esc" in x]}')
    check(press(TERMS, 3) == [TERMS] and press(TERMS, 4) == [TERMS] and vm.tslots[(S0, DD.TERMS_GOLD)] == 6000, '공물 버튼')
    for el, n, want in ((4, 11, 50000), (1, 21, -50000)):
        for _ in range(n):
            show(TERMS)
            press(TERMS, el)
        check(vm.tslots[(S0, DD.TERMS_GOLD)] == want, f'공물 끝값 {want} {vm.tslots[(S0, DD.TERMS_GOLD)]}')
    vm.tslots[(S0, DD.TERMS_GOLD)] = 6000
    # 영지 순환: 다음(6·8)은 앞으로, 이전(5·7)은 거꾸로(없음 → 마지막)
    keep = dict(vm.party_fac)
    for p in range(g.t0, g.t0 + 3):
        vm.party_fac[p] = K2
    vm.party_fac[g.c0 + 1] = g.PSF
    own = lambda f: [p for p in range(g.t0, g.v0) if vm.party_fac.get(p) == f]  # noqa: E731

    def turn(sl, *els):
        seen = []
        for i in els:
            show(TERMS)
            press(TERMS, i)
            seen.append(vm.tslots[(S0, sl)])
        return seen
    w, v = own(K2), own(g.PSF)
    check(len(w) == 3 and len(v) == 2, f'영지 순환 준비 {w} {v}')
    for nm, sl, p, nx, pv in (('요구', DD.TERMS_WANT, w, 6, 5), ('양도', DD.TERMS_GIVE, v, 8, 7)):
        vm.tslots[(S0, sl)] = -1
        got = turn(sl, nx, nx, pv)
        check(got == [p[0], p[1], p[0]], f'{nm} 영지: 다음·다음·이전 {got}')
        got = turn(sl, pv, pv)
        check(got == [-1, p[-1]], f'{nm} 영지: 없음에서 이전은 마지막 {got}')
        got = turn(sl, *[pv] * len(p), *[nx] * (len(p) + 1))
        check(got == [*p[:-1][::-1], -1, *p, -1], f'{nm} 영지: 한 바퀴 {got}')
    vm.party_fac = keep
    vm.tslots[(S0, DD.TERMS_WANT)], vm.tslots[(S0, DD.TERMS_GIVE)] = g.t0, g.c0
    show(TERMS)
    check(press(TERMS, 9) == [MAIN] and vm.tslots[(S0, DD.ENV_KIND)] == 5 and vm.tslots[(S0, DD.ENV_GOLD)] == 6000, '강화 사절')
    # 상대 사절의 강화 제안에서 연 조건 화면(FROM 1): 바로 평가
    vm.tslots[(S0, DD.ENV_FAC)] = 0
    terms = next(o for o in menu_opts(d, 'menu_question_peace_offer') if o[0] == 'mno_dpl_peace_terms')[1]

    def line(f):
        vm.s('g_notification_menu_var1', f)
        return vm.cond(terms)
    check(line(K2), '조건 줄: 처음에는 보임')
    for i, v in ((DD.TERMS_FROM, 1), (DD.TERMS_GOLD, 0), (DD.TERMS_WANT, -1), (DD.TERMS_GIVE, -1), (U.DONE, 0)):
        vm.tslots[(S0, i)] = v
    vm.pw, vm.roll, vm.clobber = -1, 29, '덮인 글'
    show(TERMS)
    press(TERMS, 9)
    check(vm.closed and vm.tslots[(S0, U.DONE)] == 0 and vm.msgs[-1] == say(vm, 't_no', s1=f'faction{K2}'), f'거절 줄의 이름 {vm.msgs[-1:]}')
    vm.pw, vm.roll, vm.clobber = 1, 0, ''
    check(not line(K2), '조건 줄: 거절 뒤 숨김')
    check(line(K1), '조건 줄: 다른 나라의 제안에는 보임')
    vm.day += 1
    check(line(K2), '조건 줄: 날이 바뀌면 보임')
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
    ruler = vm.fslots[(K2, 11)]
    vm.fslots[(K2, 11)] = vm.trp[D.NATIONS[1]['heroes'][0][0]]
    check(press(MAIN, 22) == [MAIN] and vm.gold == 2000, 'D03 표시 이후 군주가 바뀌면 지출 없음')
    vm.fslots[(K2, 11)] = ruler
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
    vm.tslots[(S0, DD.LPAGE)] = 1
    check(press(MAIN, 30) == [LORDS] and vm.tslots[(S0, DD.LPAGE)] == 0, '전령 화면으로, 새로 열면 1쪽')
    t = show(LORDS)
    layout(vm, '전령')
    check(wells() == [(56, 488, 207, 625)], f'전령 목록 바탕 {wells()}')
    check('Esc: 외교로' in t and 'Esc: 닫기' not in t, f'전령: Esc 안내 {[x for x in t if "Esc" in x]}')
    check(esc(LORDS) == [MAIN], '전령: Esc는 외교로')
    check(press(LORDS, 0) == [LORDS] and vm.tslots[(S0, U.LSEL)] == t0, '영주 고르기')
    show(LORDS)
    check(any(x.startswith('영주를 고르고') for x in t), 'D03 전령 대상이 있으면 조작 안내')
    vm.tslots[(t0, 10)] = -1
    empty = show(LORDS)
    check('전령을 보낼 영주가 없습니다.' in empty and not any(x.startswith('영주를 고르고') for x in empty), 'D03 후보 0명은 빈 사유만 표시')
    check(slot(31) == -1 and vm.tslots[(S0, U.LSEL)] == -1, 'D03 전령 대상 소멸 시 선택과 명령 해제')
    vm.tslots[(t0, 10)] = 3001
    show(LORDS)
    press(LORDS, 0)
    show(LORDS)
    layout(vm, '전령 고름')
    at = [vm.ovpos[slot(30 + i)] for i in range(4)]
    check(at == [(660, 146), (850, 146), (660, 100), (850, 100)], f'전령 명령 버튼 자리 {at}')
    check(press(LORDS, 31) == [LORDS] and vm.parties[3001]['slots'][DD.ORDER_SLOT] == 1, '따르라 명령')
    check(press(LORDS, 41) == [] and vm.closed, '전령 닫기')
    vm.tslots[(t0, 2)] = 0
    t = show(LORDS)
    check(wells() == [] and say(vm, 'l_none') in t, f'전령 목록 바탕: 영주가 없으면 없음 {wells()}')
    vm.tslots[(t0, 2)] = 2
    # 규칙
    show(MAIN)
    vm.tslots[(S0, DD.RPOP)] = 1
    check(press(MAIN, 31) == [RULES] and vm.tslots[(S0, U.FROM)] == 0, '규칙 화면으로')
    check(vm.tslots[(S0, DD.RPOP)] == 0, '규칙: 열 때 확인 창 없음')
    vm.tslots[(S0, DD.RPOP)] = 0
    t = show(RULES)
    layout(vm, '규칙')
    check('완료' in t and 'Esc: 완료' in t and '닫기' not in t and 'Esc: 닫기' not in t, f'규칙: 완료와 Esc 안내 {[x for x in t if "Esc" in x or x in ("완료", "닫기")]}')
    c = TO.text_color(vm, '기본값')
    check(c == [O.RED], f'기본값 글자색 {c}')
    press(RULES, 0, 0)
    press(RULES, 10, 7)
    check(vm.g('dpl_on') == 0 and vm.g('dpl_pool_days') == 7, '규칙 바꾸기')
    press(RULES, 10, 99)
    check(vm.g('dpl_pool_days') == DD.POOL_DAYS[2], '보충 간격 상한')
    press(RULES, 10, 7)
    got = press(RULES, 20), vm.g('dpl_on'), vm.g('dpl_pool_days'), vm.tslots[(S0, DD.RPOP)]
    check(got == ([RULES], 0, 7, 1), f'기본값: 확인 창을 거침 {got}')
    show(RULES)
    other = [i for i in (0, 10, 20, 21) if slot(i) != -1]
    check(not other and slot(40) != -1 and slot(41) != -1, f'기본값: 확인 창만 보임 {other}')
    layout(vm, '규칙 확인 창')
    if slot(40) != -1:
        check(press(RULES, 41) == [RULES] and (vm.g('dpl_on'), vm.g('dpl_pool_days'), vm.tslots[(S0, DD.RPOP)]) == (0, 7, 0), '기본값: 취소')
        vm.tslots[(S0, DD.RPOP)] = 1
        check(esc(RULES) == [RULES] and not vm.closed and vm.tslots[(S0, DD.RPOP)] == 0 and vm.g('dpl_on') == 0, f'기본값: Esc는 창만 닫음 {vm.opened}')
        vm.tslots[(S0, DD.RPOP)] = 1
        show(RULES)
        check(press(RULES, 40) == [RULES] and (vm.g('dpl_on'), vm.g('dpl_pool_days'), vm.tslots[(S0, DD.RPOP)]) == (1, DD.POOL_DAYS[0], 0), '기본값: 확인')
    show(RULES)
    check(press(RULES, 21) == [MAIN], '규칙 닫기 → 외교')
    vm.tslots[(S0, U.FROM)] = 1
    check(press(RULES, 21) == ['prsnt_dfes'], '규칙 닫기 → DFES 현황')
    # DFES 현황 하단의 버튼에서 열고 되돌아가기
    vm.tslots[(S0, U.FROM)] = 0
    show('prsnt_dfes')
    ov, vm.opened = vm.tslots[(vm.trp[D.S], 55)], []
    vm.tslots[(S0, DD.RPOP)] = 1
    check(vm.overlays[ov][1] == say(vm, 'b_rules'), f'현황의 외교 규칙 버튼: 글 {vm.overlays[ov]}')
    vm.ops(P_['prsnt_dfes'][2], ov, 0)
    check(vm.opened == [RULES] and vm.tslots[(S0, U.FROM)] == 1, f'현황의 외교 규칙 버튼 {vm.opened} {vm.tslots[(S0, U.FROM)]}')
    check(vm.tslots[(S0, DD.RPOP)] == 0, '현황에서 규칙을 열 때 확인 창 없음')
    vm.tslots[(S0, DD.RPOP)] = 0
    show(RULES)
    check(press(RULES, 21) == ['prsnt_dfes'], '현황의 외교 규칙 버튼: 닫으면 현황')
    show(RULES)
    vm.opened, vm.key = [], 1
    vm.ops(P_[RULES][1])
    vm.key = None
    check(vm.opened == ['prsnt_dfes'], f'현황의 외교 규칙 버튼: Esc도 현황 {vm.opened}')
    # 국왕이 아니면 행동 버튼 없음
    vm.fslots[(g.PSF, 11)] = -1
    t = show(MAIN)
    check(all(slot(i) == -1 for i in (11, 12, 13, 14, 20, 21, 30)) and slot(31) != -1, f'국왕 아님: 버튼 없음 {[slot(i) for i in (11, 12, 13, 14, 20, 21, 30, 31)]}')
    layout(vm, '외교(국왕 아님)')
    # 문구: 받침이 정해진 낱말 뒤의 조사는 하나만
    for k in ('n_treaty', 'n_treaty_me'):
        s = vm.qtext[vm.N['qstr'].index(f'qstr_dpl_{k}')]
        check('{s3}을 맺었습니다' in s and '을(를)' not in s, f'조약 이름 뒤 조사 {k} {s}')
    # 나라 19개: 쪽 나눔
    g = W(vm)
    g.player_king()
    F = [g.nation(k) for k in range(D.N)]
    nations = [g.PSF, *g.K, *sorted(F)]
    vm.tslots[(S0, DD.SEL)], vm.tslots[(S0, DD.POP)], vm.tslots[(S0, DD.PAGE)] = g.K[0], 0, 0
    t = show(MAIN)
    got = lines(U.ROWUI, 20), slot(42) != -1, slot(43) != -1, '1 / 2쪽' in t
    check(got == (16, False, True, True), f'외교 19줄: 1쪽 16줄 {got}')
    layout(vm, '외교 1쪽')
    if slot(43) != -1:
        check(press(MAIN, 43) == [MAIN] and vm.tslots[(S0, DD.PAGE)] == 1, '외교: 다음 쪽')
        t = show(MAIN)
        got = lines(U.ROWUI, 20), slot(42) != -1, slot(43) != -1, '2 / 2쪽' in t
        check(got == (3, True, False, True), f'외교 19줄: 2쪽 3줄 {got}')
        layout(vm, '외교 2쪽')
        check(vm.tslots[(S0, DD.SEL)] == -1 and slot(22) == slot(23) == -1, '쪽 변경 시 이전 선물 대상 없음')
        check(press(MAIN, U.ROWUI) == [MAIN] and vm.tslots[(S0, DD.SEL)] == nations[16], f'외교 2쪽: 줄을 고르면 그 나라 {vm.tslots[(S0, DD.SEL)]} {nations[16]}')
        show(MAIN)
        check(press(MAIN, 42) == [MAIN] and vm.tslots[(S0, DD.PAGE)] == 0, '외교: 이전 쪽')
        vm.tslots[(S0, DD.PAGE)] = 1
        for f in F[6:]:
            vm.fslots[(f, D.FAC_ON)] = 0
        show(MAIN)
        got = vm.tslots[(S0, DD.PAGE)], lines(U.ROWUI, 20), slot(42), slot(43)
        check(got == (0, 12, -1, -1), f'외교: 나라가 줄면 1쪽 {got}')
    vm.tslots[(S0, DD.PAGE)], vm.opened = 1, []
    vm.ops(next(o for o in menu_opts(d, P.CAMP_MENU) if o[0] == U.CAMP_OPT)[3])
    check(vm.tslots[(S0, DD.PAGE)] == 0 and vm.opened == [MAIN], f'외교: 야영에서 열면 1쪽 {vm.tslots[(S0, DD.PAGE)]} {vm.opened}')
    # 영주 30명: 쪽 나눔
    g = W(vm)
    g.player_king()
    L30 = [t for t in range(1, DD.P1) if (t, 2) not in vm.tslots][:30]
    for i, t in enumerate(L30):
        vm.fac_of[t], vm.tslots[(t, 2)], vm.tslots[(t, 10)] = g.PSF, 2, 4000 + i
        vm.parties[4000 + i], vm.pos[4000 + i] = dict(pt=0, slots={}, pris={}), 0
    vm.tslots[(S0, U.LSEL)], vm.tslots[(S0, DD.LPAGE)] = -1, 0
    t = show(LORDS)
    got = lines(0, 30), slot(42) != -1, slot(43) != -1, '1 / 2쪽' in t
    check(got == (22, False, True, True), f'전령 30명: 1쪽 22줄 {got}')
    layout(vm, '전령 1쪽')
    check(wells() == [(56, 488, 207, 625), (506, 938, 207, 625)], f'전령 목록 바탕: 두 열 {wells()}')
    if slot(43) != -1:
        check(press(LORDS, 43) == [LORDS] and vm.tslots[(S0, DD.LPAGE)] == 1, '전령: 다음 쪽')
        show(LORDS)
        got = lines(0, 30), slot(42) != -1, slot(43) != -1
        check(got == (8, True, False), f'전령 30명: 2쪽 8줄 {got}')
        layout(vm, '전령 2쪽')
        check(press(LORDS, 0) == [LORDS] and vm.tslots[(S0, U.LSEL)] == L30[22], f'전령 2쪽: 고르기 {vm.tslots[(S0, U.LSEL)]} {L30[22]}')
        show(LORDS)
        layout(vm, '전령 2쪽 고름')
        press(LORDS, 31)
        check(vm.parties[4022]['slots'].get(DD.ORDER_SLOT) == DD.ORD_FOLLOW, f'전령 2쪽: 명령 {vm.parties[4022]["slots"]}')
        show(LORDS)
        check(press(LORDS, 42) == [LORDS] and vm.tslots[(S0, DD.LPAGE)] == 0, '전령: 이전 쪽')
    donate_lines(vm, d)
    offer(vm, d)
    notes(vm, d)
    TO.zone_sweep(check, 'test_dpl')


def notes(vm, d):
    """V035: 양피지 화면·메뉴 위 알림은 어두운 색, 지도·대화에서 뜨는 알림은 예전의 밝은 색."""
    C_ = TO.note_colors(d, 'dpl_')
    of = lambda w: {q[9:]: c for q, c in C_.get(w, [])}  # noqa: E731
    ME = 0xFFEE66
    got = of('prsnt_dpl_terms')
    check(got == dict(t_nogold=O.NOTE_BAD, t_yes=O.NOTE_NEWS, t_no=O.NOTE_BAD), f'알림 색: 강화 조건의 세 알림 모두 어둡게 {got}')
    got = {**of('dpl_send'), **of('dpl_order')}
    check(got == {k: O.NOTE_NEWS for k in ('n_sent', 'n_ord0', 'n_ord1', 'n_ord2', 'n_ord3')}, f'알림 색: 사절 출발·전령 {got}')
    got = of('dpl_donate')
    check(got == dict(n_donate_wait=O.NOTE_BAD, n_nogold2=O.NOTE_BAD, n_donate=O.NOTE_NEWS), f'알림 색: 기부 {got}')
    for w in ('dpl_treaty', 'dpl_envoy', 'dpl_join', 'dpl_daily', 'dpl_appoint', 'dpl_hero_check', 'dpl_deal', 'dpl_appear_new', 'menu_dpl_offer.mno_dpl_offer_ok'):
        got = {c for _, c in C_.get(w, [])}
        check(got and got <= {D.COLOR_NEWS, D.COLOR_BAD, ME}, f'알림 색: 지도 알림은 그대로 {w} {got}')
    got = sorted((q[9:], c) for q, c in C_['dpl_gift'])
    want = sorted((q, c) for q, dark, now in (('n_gift_wait', O.NOTE_BAD, D.COLOR_BAD), ('n_nogold2', O.NOTE_BAD, D.COLOR_BAD), ('n_gift_full', O.NOTE_BAD, D.COLOR_BAD),
                                              ('n_gift', O.NOTE_NEWS, D.COLOR_NEWS)) for c in (dark, now))
    check(got == want, f'알림 색: 선물은 네 알림 모두 두 색 {got}')
    more = set(C_) - {'prsnt_dpl_terms', 'dpl_send', 'dpl_order', 'dpl_donate', 'dpl_treaty', 'dpl_envoy', 'dpl_join', 'dpl_daily', 'dpl_appoint', 'dpl_hero_check', 'dpl_deal',
                      'menu_dpl_offer.mno_dpl_offer_ok', 'dpl_gift', 'dpl_appear_new'}
    check(not more, f'알림 색: 판정이 없는 자리 {more}')
    t = vm.trp[D.NATIONS[0]['heroes'][0][0]]
    main_ = vm.N['prsnt'].index(U.SCREENS[0])
    for nm, act, news, bad_ in (('화면 위 선물은 어둡게', main_, O.NOTE_NEWS, O.NOTE_BAD), ('대화의 선물은 밝게', None, D.COLOR_NEWS, D.COLOR_BAD),
                                ('다른 화면이 떠 있으면 밝게', main_ + 1, D.COLOR_NEWS, D.COLOR_BAD)):
        W(vm)
        vm.active_prsnt = act
        got = []
        for gold, shown in ((6000, 0), (6000, 0), (10, 0), (6000, 100)):      # 줌, 7일 대기, 돈 모자람, 관계 상한
            if gold == 10 or shown:
                vm.day += 8
            vm.gold, vm.lordrel = gold, shown
            vm.run('dpl_gift', t, 1000)
            got.append((vm.regs[0], vm.msgcol[-1]))
            check(len(vm.msgcol) == len(vm.msgs), f'알림 색 기록의 길이 {len(vm.msgcol)} {len(vm.msgs)}')
        check(got == [(1, news), (0, bad_), (2, bad_), (3, bad_)], f'알림 색: {nm} {got}')
    vm.active_prsnt = None


def donate_lines(vm, d):
    """도시·마을 메뉴의 기부 줄이 나오는 때."""
    g = W(vm)
    opts = {m: {o[0]: o[1] for o in menu_opts(d, m)} for m in ('menu_town', 'menu_village')}
    town, vill = opts['menu_town']['mno_dpl_donate_town'], opts['menu_village']['mno_dpl_donate_village']

    def see(cond, p, slots):
        vm.parties.setdefault(p, dict(pt=-1, slots={}, pris={}))['slots'] = dict(slots)
        vm.party_fac[p] = g.K[0]
        vm.s('current_town', p)
        return vm.cond(cond)
    for nm, sl, want in (('약탈됨', {35: 2}, False), ('약탈 중', {35: 1}, False), ('도적 점거', {35: 0, 39: 1}, False), ('평소', {35: 0, 39: 0}, True)):
        got = see(vill, g.v0, sl)
        check(got is want, f'마을 기부 줄: {nm} {got}')
    food = opts['menu_village']['mno_village_buy_food']
    check([(o[0], list(o[1])) for o in vill[:2]] == [(o[0], list(o[1])) for o in food[:2]], '마을 기부 줄: 원본과 같은 머리')
    for nm, p, sl, want in (('성에서는 숨김', g.c0, {0: 2}, False), ('도시', g.t0, {0: 3}, True)):
        got = see(town, p, sl)
        check(got is want, f'도시 기부 줄: {nm} {got}')
    used = lambda ops: {o[1][1] for o in ops if o[0] & IDX_MASK & 0x3FFFFFFF in (OPC['party_slot_eq'], OPC['party_slot_ge'], OPC['party_get_slot'])}  # noqa: E731
    check(not used(town) & {35, 39}, f'도시 기부 줄에는 마을 조건 없음 {used(town)}')
    check(0 not in used(vill), f'마을 기부 줄에는 도시 조건 없음 {used(vill)}')


def offer(vm, d):
    """사절의 조약 제안 메뉴(menu_dpl_offer): 받아들이는 순간의 상태를 다시 본다."""
    S0 = vm.trp[DD.S]
    opts = {o[0].removeprefix('mno_dpl_offer_'): (o[1], o[3]) for o in menu_opts(d, 'menu_dpl_offer')}
    head = menu_head(d, 'menu_dpl_offer')[1]
    STEP = (S0, DD.OFFER_STEP)

    def offered(kind=3):
        g = W(vm)
        g.rules()
        g.player_king()
        K2 = g.K[1]
        g.rel(g.PSF, K2, 10)
        vm.s('g_notification_menu_var1', K2)
        vm.s('g_notification_menu_var2', kind)
        vm.tslots[(S0, DD.OFFER_FAC)], vm.tslots[STEP] = K2, 0
        return lambda: (vm.fslots.get((g.PSF, g.ts(K2)), 0), vm.tslots[(S0, DD.OFFER_FAC)], vm.tslots[STEP]), K2
    for kind, key in ((1, None), (2, None), (3, 'q_join3'), (4, 'q_join4')):
        _, K2 = offered(kind)
        for step, top in ((0, '조약 제안을 받았습니다^^'), (1, '조약을 맺습니다^^')):
            vm.tslots[STEP] = step
            vm.ops(head)
            s = vm.strs.get(5, '')
            check(vm.regs.get(1) == kind * 20 and vm.strs.get(3, '') == (say(vm, key) if key else '') and s.startswith(top) and f' {kind * 20}일 동안' in s and f'faction{K2}' in s
                  and s.count(vm.strs[3]) >= 1 and '{' not in s, f'제안 메뉴: 기한과 참전 글 {kind} {step} {vm.regs.get(1)} {s}')
    if len(opts) < 4:
        st, _ = offered()
        vm.ops(opts['yes'][1])
        check(False, f'제안 메뉴: 받아들인다는 확인 단계로 {st()} {vm.jumped[-1:]}')
        return
    for step, want in ((0, ['yes', 'no']), (1, ['ok', 'back'])):
        offered()
        vm.tslots[STEP] = step
        got = [k for k, (c, _) in opts.items() if vm.cond(c)]
        check(got == want, f'제안 메뉴: 단계마다 보이는 줄 {step} {got}')
    for k, step, jump, want, nm in (('yes', 0, ['menu_dpl_offer'], (0, 'K2', 1), '받아들인다는 확인 단계로'), ('ok', 1, ['change_screen_return'], (60, 0, 0), '조약을 맺는다'),
                                    ('back', 1, ['menu_dpl_offer'], (0, 'K2', 0), '다시 생각한다'), ('no', 0, ['change_screen_return'], (0, 0, 0), '거절')):
        st, K2 = offered()
        vm.tslots[STEP] = step
        vm.jumped = []
        vm.ops(opts[k][1])
        check(st() == tuple(K2 if x == 'K2' else x for x in want) and vm.jumped == jump, f'제안 메뉴: {nm} {st()} {vm.jumped}')
    yes = opts['ok'][1]
    k1 = vm.qtext[vm.N['qstr'].index('qstr_dpl_k1')]
    for rel, have, want, key, nm in ((-20, 0, 0, 'n_void', '전쟁 중이면 없던 일'), (10, 50, 50, 'n_keep', '높은 조약이 있으면 없던 일'), (10, 0, 20, None, '평소에는 조약')):
        g = W(vm)
        g.rules()
        g.player_king()
        K2 = g.K[1]
        g.rel(g.PSF, K2, rel)
        g.treaty(g.PSF, K2, have)
        vm.s('g_notification_menu_var1', K2)
        vm.s('g_notification_menu_var2', 1)
        vm.tslots[(S0, DD.OFFER_FAC)] = K2
        vm.strs[1] = vm.strs[2] = '덮인 글'
        vm.ops(yes)
        got = vm.fslots[(g.PSF, g.ts(K2))], vm.relation[(g.PSF, K2)], vm.tslots[(S0, DD.OFFER_FAC)]
        check(got == (want, rel, 0) and (key is None or vm.msgs[-1:] == [say(vm, key, s1=f'faction{K2}', s2=k1)]), f'제안 수락: {nm} {got} {vm.msgs}')


def colors(a, b):
    """factions.txt: 색 칸만 바뀌고, 새 색은 서로·고정 색과 dE2000 >= 18.5, 밝기 L* >= 54."""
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
    check(d >= 18.5, f'가장 가까운 두 세력 색 {p}·{q} dE2000 {d:.1f}')
    dark = [f for f, c in want.items() if PC.lab(c)[0] < 54]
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
    # 원본 스크립트 셋의 머리(매개변수 읽기)와 끝에 붙인 훅
    SL = read_lines(os.path.join(out, 'scripts.txt'))
    ctx = lambda *lines: [[OPC[w[0]], w[1:]] for w in (x.split() for x in lines)]  # noqa: E731
    for n, head, tail in (('randomly_start_war_peace_new', ['store_script_param_1 :l0'], 'dpl_daily :l0'),
                          ('diplomacy_start_war_between_kingdoms', ['store_script_param :l0 1', 'store_script_param :l1 2', 'store_script_param :l2 3'], 'dpl_join :l0 :l1 :l2'),
                          ('npc_decision_checklist_party_ai', ['store_script_param :l0 1'], 'dpl_order_ai :l0')):
        i = next(k for k, x in enumerate(SL) if x.split() == [n, '-1'])
        ops = parse_block(SL[i + 1].split(), 0)[0]
        arg = lambda w: (17 << TAG_SHIFT) | int(w[2:]) if w.startswith(':l') else int(w)  # noqa: E731
        got = [[o[0], list(o[1])] for o in ops[:len(head)]]
        check(got == [[op, [arg(w) for w in a]] for op, a in ctx(*head)], f'훅 셋의 결속: {n}의 머리 {got}')
        w = tail.split()
        last = ops[-1]
        check(last[0] == OPC['call_script'] and last[1][0] & IDX_MASK == N1['script'].index(w[0]) and list(last[1][1:]) == [arg(x) for x in w[1:]], f'훅 셋의 결속: {n}의 끝 {last}')
    T0, T1 = (read_lines(os.path.join(d, 'troops.txt')) for d in (src, out))
    check(T1[2:len(T0) - 1] == T0[2:-1], '기존 병종 그대로')
    for t in DD.HERO_TRP + DD.POOL:
        i = next(k for k, x in enumerate(T1) if x.startswith(t + ' '))
        check(int(T1[i].split()[4]) & 0x10, f'{t} 영웅')
    rows = {x.split()[0]: x.split() for x in read_lines(os.path.join(out, 'party_templates.txt')) if x.startswith('pt_dpl_h_')}
    for (k, _, _), p, t in zip(DD.HEROES, DD.HERO_PT, DD.HERO_TRP):
        check(rows[p][4] == str(N1['fac'].index(NAT[DD.KEY[k]]['fac'])) and rows[p][6] == str(N1['trp'].index(t)), f'{p} 틀 세력·선두')
    C0, C1 = (read_lines(os.path.join(d, 'conversation.txt')) for d in (src, out))
    check(len(C1) == len(C0) + 10 and sum(x.startswith('dlga_') and 'dpl_gift' in x for x in C1) == 10, f'대화 10줄 {len(C1) - len(C0)}')
    Q = talk_lines(out)
    for w, bye in (('lord', 'dlga_lord_talk:lord_leave_prison'), ('lady', 'dlga_lady_talk:lady_leave')):
        check(all(Q[f'dlga_{w}_talk:dpl_gift_{w}_{n}'][0] < Q[bye][0] for n in (1000, 3000)), f'선물 줄은 작별 줄 위 {w}')
        ok, no = (Q[f'dlga_dpl_gift_{w}:{w}_pretalk.{i}'] for i in (1, 0))
        check(len(ok[1]) == 1 and no[1] == [] and ok[0] < no[0], f'선물 답 줄: 기본 줄 {w} {len(no[1])}')
        poor = Q.get(f'dlga_dpl_gift_{w}:{w}_pretalk.2')
        check(poor is not None and ok[0] < poor[0] < no[0] and len(poor[1]) == 1 and dict(U.TEXTS2)['g_poor'].replace(' ', '_') in C1[poor[0]].translate(TO._RESTORE).encode('latin-1').decode('utf-8'), f'선물 답 줄: 돈 부족 {w} {poor}')
    M = read_lines(os.path.join(out, 'menus.txt'))
    for k in (U.CAMP_OPT, 'mno_dpl_peace_terms', 'mno_dpl_donate_town', 'mno_dpl_donate_village', 'menu_dpl_offer', 'mno_dpl_offer_ok', 'mno_dpl_offer_back'):
        check(sum(k in x.split() for x in M) == 1, f'메뉴 {k}')
    text, head = menu_head(out, 'menu_dpl_offer')
    check(text == '{s5}' and sum(o[0] == OPC['set_game_menu_tableau_mesh'] for o in head) == 1, f'제안 메뉴: 글과 깃발 {text[:30]}')
    ids = [o[0] for o in menu_opts(out, 'menu_dpl_offer')]
    check(ids == [f'mno_dpl_offer_{k}' for k in ('yes', 'no', 'ok', 'back')], f'제안 메뉴: 선택지 넷 {ids}')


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


def rejects(tmp, out):
    """거부해야 하는 입력: 이미 적용한 것, Modules 아래 출력, 구조가 다른 입력 사본. 중단 글에 무엇이 다른지 들어 있어야 한다."""
    def copy(nm, f, fn):
        d = os.path.join(tmp, nm)
        shutil.copytree(SRC, d)
        L = read_lines(os.path.join(d, f))
        fn(L)
        write_lines(os.path.join(d, f), L)
        return d, os.path.join(tmp, nm + '_o')

    def rename(L):
        i = next(k for k, x in enumerate(L) if x.startswith('prsnt_dfes '))
        L[i] = L[i].replace('prsnt_dfes ', 'prsnt_dfesx ', 1)

    def param(L):
        i = next(k for k, x in enumerate(L) if x.split() == ['diplomacy_start_war_between_kingdoms', '-1']) + 1
        t = L[i].split()
        check(t[4] == '1', f'거부 입력 준비: 첫 연산의 매개변수 번호 {t[:5]}')
        t[4] = '2'
        L[i] = ' ' + ' '.join(t) + ' '

    def many(L):
        while L and not L[-1].split():
            L.pop()
        L += [f'x_dpl_{j}' for j in range(DD.BASE + 1 - len(L))]
        check(len(L) == 3001, f'거부 입력 준비: 변수 {len(L)}개')
    for (src, dst), word in (((out, os.path.join(tmp, 'x')), '이미'), ((SRC, os.path.join(tmp, 'Modules', 'y')), 'Modules'),
                             (copy('noprsnt', 'presentations.txt', rename), 'prsnt_dfes'), (copy('param', 'scripts.txt', param), 'diplomacy_start_war_between_kingdoms')):
        try:
            P.build(src, dst)
            check(False, f'거부해야 하는 입력 {word}')
        except PortError as e:
            check(word in str(e), f'거부 글에 까닭이 있음 {word}: {e}')
    try:
        P.build(*copy('vars', 'variables.txt', many))
        check(False, '거부: 변수가 3000을 넘는 입력')
    except PortError as e:
        check('변수 3001' in str(e), f'거부: 변수가 3000을 넘는 입력 {e}')


def main():
    if SRC is None:
        raise SystemExit('사용: py -I -X utf8 tools/wbmerge/test_dpl.py <체인 출력의 base19>')
    tmp = tempfile.mkdtemp(prefix='dpl_')
    out = os.path.join(tmp, 'o')
    try:
        rows, _ = P.build(SRC, out)
        act = [r[0] for r in rows if r[1] == 'test_active']
        check(act == ['scripts|game_event_simulate_battle|0'] * 2, f'활동 영주 절: 기록 2건 {act}')
        files(SRC, out)
        slots(tmp)
        vm = VM(out)
        game(vm, SRC, out)
        screen(vm, out)
        dfes_again(VM(out), out)
        rejects(tmp, out)
        r = len(bad)
        print('기능 시험', '통과' if not r else f'실패 {r}건')
        sys.exit(1 if r else 0)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


if __name__ == '__main__':
    main()
