"""OMCS 작전 그룹(P31) 시험. py -I -X utf8 test_omcs_group.py [16단계 출력]

생성·구성원·지도자·이름, 임무 전달·집결·끝·취소, 개별 임무 우선과 복귀, 해산·포로·영주 전환의 정합, 총사령관 효과, 회의 제안, 화면, 무작위 진행, 변이."""
import json
import os
import random
import shutil
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, '..', 'pctf'))
import test_omcs_core as TC  # noqa: E402
import test_omcs_cmd as TM  # noqa: E402
import test_omcs_army as TA  # noqa: E402
import test_omcs_siege as TS  # noqa: E402
import test_oso as TO  # noqa: E402
import oso_patch as O  # noqa: E402
import omcs_patch as P  # noqa: E402
import omcs_core as C  # noqa: E402
import omcs_cmd as M  # noqa: E402
import omcs_army as A  # noqa: E402
import omcs_order as D  # noqa: E402
import omcs_ai as AI  # noqa: E402
import omcs_group as GR  # noqa: E402
import omcs_ui as U  # noqa: E402
import omcs_ui_army as KA  # noqa: E402
import omcs_ui_order as KO  # noqa: E402
import phase0_audit as pa  # noqa: E402

bad, quiet = [], [False]
X = O.BESIEGED_SLOT


def check(c, m):
    if not c:
        bad.append(m)
        if not quiet[0] and len(bad) <= 40:
            print('  실패:', m)


class G(TS.G):
    """독립 왕국. 군대 n개(0은 밖 30, 나머지는 요새). t1 적 도시 40, t2 우리 도시 25, v 우리 마을 30."""
    def __init__(self, vm, n=3, rank=0, **kw):
        super().__init__(vm, **kw); w = self.w
        for i in range(1, n):
            self.mk(i, rank); w.a(i, AI.A_STANCE, 0)
        vm.msgs = []; vm.skill_of = {}; vm.asked = []; vm.s('omcs_gr_sel', 0); vm.s('omcs_gr_mem', -1); vm.s('omcs_gr_mode', 0)
        for t in (self.t1, self.t2, self.v, self.c):
            vm.parties[t]['slots'].update({7: -1, 35: 0, X: -1})

    def make(self, i=0):
        self.vm.run('omcs_gr_make', i); return self.vm.regs[0], self.vm.regs[1]

    def add(self, i, g=0):
        self.vm.run('omcs_gr_add', g, i); return self.vm.regs[0]

    def grp(self, n=3):
        self.make(0)
        for i in range(1, n):
            self.add(i)
        return self

    def order(self, c, t=0, r=0, g=0):
        self.vm.run('omcs_gr_order', g, c, t, r); return self.vm.regs[0]

    def gs(self, k, v=None, g=0):
        return self.w.g(g, k, v)

    def ms(self, g=0):
        return [i for i in range(60) if self.w.a(i, C.A_GROUP) == g]

    def cm(self, *ids):
        return [self.w.a(i, C.A_CMD) for i in ids]

    def gc(self, *ids):
        return [self.w.a(i, GR.A_GC) for i in ids]

    def at(self, pos, *ids):
        for i in ids:
            self.move(pos, i)

    def info(self, g=0):
        self.vm.run('omcs_gr_info', g); return tuple(self.vm.regs[k] for k in range(4))

    def name(self, g=0):
        self.vm.run('omcs_gr_name', g); return self.vm.strs[1]

    def lost(self, i):
        self.vm.parties[self.w.a(i, 0)]['active'] = False

    def rally(self, c, g=0):
        self.vm.run('omcs_gr_rally', g, c); return self.vm.regs[0]


def member_tests(vm):
    g = G(vm, 5); w = g.w; check(g.make(0) == (0, 0) and g.gs(C.G_ON) == 1 and g.gs(C.G_LEADER) == 0 and g.ms() == [0] and g.gs(GR.G_RALLY) == -1 and g.gs(GR.G_DAY) == vm.day and g.name() == GR.GNAMES[0], f'생성 {g.gs(0)} {g.gs(2)}'); check(w.val() == 0, '생성 뒤 무결성')
    check(g.add(1) == 0 and g.add(2) == 0 and g.add(3) == 13 and g.ms() == [0, 1, 2], '세 개까지'); check(g.add(1) == 12 and g.add(7) == 1 and g.add(60) == 1 and g.add(-1) == 1 and g.add(3, 5) == 10 and g.add(3, 12) == 10 and g.add(3, -1) == 10, '거부'); w.c(0, C.C_RANK, 3); check(g.add(3) == 13, '군단장은 세 개까지'); w.c(0, C.C_RANK, 4); check(g.add(3) == 0 and g.add(4) == 0 and len(g.ms()) == 5, '총사령관은 제한 없음'); w.c(0, C.C_RANK, 0); w.val(); check(len(g.ms()) == 5, '이미 든 군대는 남음')
    vm.s('omcs_off', 1); check(g.add(4) == 3, '꺼짐')
    g = G(vm, 5); w = g.w; g.make(0); vm.s('omcs_off', 1); check(g.add(1) == 3 and g.ms() == [0], '꺼짐이면 거부'); vm.s('omcs_off', 0); g.lost(2); check(g.make(2)[0] == 1 and g.gs(C.G_ON, g=1) == 0, '군대 없는 지휘관으로 생성'); check(g.make(0)[0] == 12 and g.gs(C.G_ON, g=1) == 0, '이미 그룹에 있음'); check(g.make(1) == (0, 1) and g.name(1) == GR.GNAMES[1], '둘째 그룹의 이름'); vm.run('omcs_gr_rename', 0); check(g.name() == GR.GNAMES[2], '쓰는 이름은 건너뜀'); vm.run('omcs_gr_rename', 1); check(g.name(1) == GR.GNAMES[3], '이름 2')
    g.gs(GR.G_NAME, 11); vm.run('omcs_gr_rename', 0); check(g.name() == GR.GNAMES[0], '이름 순환')
    for k in range(2, 12):
        g.gs(C.G_ON, 1, k); g.gs(GR.G_NAME, (k + 3) % 12, k); g.gs(C.G_LEADER, 3, k)
    check(g.make(3) == (14, -1), '12개까지')
    # 지도자
    g = G(vm, 4).grp(); w = g.w; vm.run('omcs_gr_lead', 0, 2); check(vm.regs[0] == 0 and g.gs(C.G_LEADER) == 2, '지도자'); vm.run('omcs_gr_lead', 0, 3); check(vm.regs[0] == 15 and g.gs(C.G_LEADER) == 2, '구성원이 아님'); vm.run('omcs_gr_lead', 0, -1); check(vm.regs[0] == 15, '없음'); w.c(1, C.C_RANK, 2); vm.run('omcs_gr_del', 2); check(g.ms() == [0, 1] and g.gs(C.G_LEADER) == 1, '지도자를 빼면 높은 계급'); vm.run('omcs_gr_del', 0); check(g.gs(C.G_LEADER) == 1, '다른 군대를 빼도 지도자는 그대로'); vm.run('omcs_gr_del', 1); check(g.gs(C.G_ON) == 0 and g.ms() == [], '모두 빼면 그룹이 없어짐'); check(w.val() == 0, '무결성')
    # 병력 합계 구분
    g = G(vm, 3).grp(); n = [vm.companions[g.w.a(i, 0)] - 1 for i in range(3)]; g.set(3, g.t2, 5, 1); check(g.info() == (3, sum(n), n[0], 1), f'합계 {g.info()} {n}'); vm.companions[g.w.a(1, 0)] += 30; vm.run('omcs_gr_lead', 0, 1); check(g.info() == (3, sum(n) + 30, n[1] + 30, 1), '지도자의 군대'); vm.run('omcs_gr_power', 0); s = 0; x = vm.regs[0]
    for i in range(3):
        s += g.power(i)
    check(x == s > 0, '전투력 합')
    # 구성원 해산·포로·상실
    g = G(vm, 3).grp(); w = g.w; g.lost(0); vm.tslots[(w.c0, 8)] = 9; check(w.val() >= 1 and g.ms() == [1, 2] and g.gs(C.G_LEADER) == 1, '지도자 포로'); vm.run('omcs_disband', 1); g.hours(); check(g.ms() == [2] and g.gs(C.G_LEADER) == 2, '해산하면 1시간 처리에서 지도자'); g.lost(2); g.hours(); check(g.gs(C.G_ON) == 0, '아무도 없으면 없어짐'); w.val(); check(g.ms() == [] and w.val() == 0, '무결성')
    g = G(vm, 3).grp(); g.gs(C.G_LEADER, 59); g.hours(); check(g.gs(C.G_LEADER) == 0, '잘못된 지도자'); vm.run('omcs_gr_on', 12); a = vm.regs[0]; vm.run('omcs_gr_on', -1); check((a, vm.regs[0]) == (0, 0), '범위 밖')
    # 그룹 해산
    g = G(vm, 4).grp(); g.make(3); g.order(3, g.t2, 5); vm.run('omcs_gr_off', 0); check(g.gs(C.G_ON) == 0 and g.ms() == [] and g.cm(0, 1, 2) == [0, 0, 0] and g.ms(1) == [3] and g.gs(C.G_ON, g=1) == 1, '해산'); check(g.w.val() == 0, '해산 뒤 무결성')


def order_tests(vm):
    # 전달: 모두에게 개별 명령
    for c, t, r in ((1, None, 0), (3, 't2', 10), (4, 't2', 0), (10, None, 0)):
        g = G(vm, 3).grp(); g.at(60, 1, 2); s0 = g.gs(GR.G_SER); check(g.order(c, getattr(g, t) if t else 0, r) == 0 and g.cm(0, 1, 2) == [c] * 3 and g.gc(0, 1, 2) == [1] * 3 and g.gs(GR.G_SER) == s0 + 1 and g.gs(GR.G_STATE) == 2, f'임무 {c} {g.cm(0, 1, 2)}'); check(all(g.w.a(i, C.A_RADIUS) == r for i in range(3)), '반경'); g.hours(3); check(g.cm(0, 1, 2) == [c] * 3 and g.gs(GR.G_CMD) == c, f'이어짐 {c}')
    g = G(vm, 3).grp(); e = g.foe(60); check(g.order(5, e) == 0 and [g.w.a(i, C.A_TARGET) for i in range(3)] == [e] * 3, '공격'); vm.parties[e]['active'] = False; g.hours(); check(g.gs(GR.G_CMD) == 0 and g.cm(0, 1, 2) == [0] * 3 and g.said('임무를 마칩니다'), '적이 사라짐')
    g = G(vm, 3).grp(); e = g.foe(60); g.order(5, e); vm.members[e] = {vm.trp['trp_knight_1_1']: 1}; vm.flags[vm.trp['trp_knight_1_1']] = 16; g.hours(); check(g.gs(GR.G_CMD) == 0, '번호를 다른 부대가 씀')
    # 거부
    for nm, fn, a, why in [('꺼짐', lambda: vm.s('omcs_off', 1), (3, 't2'), 3), ('없는 그룹', lambda: g.gs(C.G_ON, 0), (3, 't2'), 10), ('공략 봉신', lambda: g.mode('vassal'), (6, 't1'), 8), ('참여 용병', lambda: g.mode('merc'), (7, 't1'), 9), ('목표 없음', lambda: None, (3, 0), 11), ('목표 -1', lambda: None, (2, -1), 11), ('부대를 순찰', lambda: None, (3, 'e'), 11), ('거점을 공격', lambda: None, (5, 't1'), 11), ('우리 편 공격', lambda: None, (5, 'a'), 11), ('없는 부대', lambda: None, (5, 'x'), 11)]:
        g = G(vm, 3).grp(); e = g.foe(60); al = g.foe(60, fac=g.w.psf); x = g.foe(60); vm.parties[x]['active'] = False; fn(); t = {'e': e, 'a': al, 'x': x, 0: 0, -1: -1}.get(a[1]); t = getattr(g, a[1]) if t is None else t; check(g.order(a[0], t) == why and g.gs(GR.G_CMD) == 0 and g.cm(0, 1, 2) == [0, 0, 0], f'거부 {nm}: {vm.regs[0]}')
    g = G(vm, 3).grp(); g.mode('vassal'); vm.party_fac[g.t1] = TS.FOE; g.slot(g.t1, X, g.lord(40, fac=TS.ALLY)); g.hours(); check(g.order(7, g.t1) == 0, '봉신은 참여할 수 있음')
    # 이동: 모두 도착하면 끝. 먼저 온 군대에 다시 내리지 않음
    g = G(vm, 3).grp(); g.at(60, 1, 2); g.order(2, g.t2); g.at(25, 0); g.hours(); check(g.cm(0, 1, 2) == [0, 2, 2] and g.w.a(0, GR.A_DONE) == g.gs(GR.G_SER) and g.gs(GR.G_CMD) == 2, '하나 도착'); g.hours(2); check(g.cm(0) == [0], '다시 내리지 않음'); g.at(25, 1, 2); g.hours(); check(g.gs(GR.G_CMD) == 0 and g.gc(0, 1, 2) == [0] * 3 and g.said('임무를 마쳤습니다'), '모두 도착하면 끝')
    g = G(vm, 2).grp(2); g.at(25, 0, 1); check(g.order(2, g.t2) == 0 and g.gs(GR.G_CMD) == 0 and g.cm(0, 1) == [0, 0], '이미 와 있으면 바로 끝'); n = len([m for m in vm.msgs if '임무를 마쳤습니다' in m]); check(n == 1, f'알림 한 번 {n}')
    # 개별 임무 우선과 복귀
    g = G(vm, 3).grp(); g.at(60, 1, 2); g.order(3, g.t2, 5); check(g.set(2, g.v, 0, 1) == 0 and g.cm(0, 1, 2) == [3, 2, 3] and g.gc(0, 1, 2) == [1, 0, 1], '직접 명령이 앞섬'); g.hours(3); check(g.cm(1) == [2] and g.info()[3] == 1, '개별 임무는 그대로'); vm.run('omcs_order_name', 1); a = vm.strs[3]; vm.run('omcs_order_name', 0); check((a, vm.strs[3]) == ('지정 장소 이동 (개별 임무)', '지역 순찰 (그룹 임무)'), f'표시 {a} {vm.strs[3]}'); g.at(30, 1); g.hours(); check(g.cm(1) == [3] and g.gc(1) == [1], f'끝나면 그룹으로 {g.cm(1)}')
    g.set(4, g.t2, 0, 2); vm.run('omcs_order_stop', 2); g.hours(); check(g.cm(2) == [3], '취소해도 그룹으로'); g.w.a(1, A.A_AUTO, 0); vm.run('omcs_cmd_home', 1, C.CMD_RETURN); check(g.cm(1) == [9] and g.gc(1) == [0], '귀환은 개별 임무'); g.at(1, 1); g.hours(2); check(g.cm(1) == [3], f'귀환 뒤 그룹으로 {g.cm(1)}')
    # 그룹이 내린 명령을 군대에서 취소하면 그 임무는 다시 받지 않는다. 새 임무는 받는다
    g = G(vm, 3).grp(); g.at(60, 1, 2); g.order(3, g.t2, 5); vm.run('omcs_order_stop', 1); g.hours(2); check(g.cm(0, 1, 2) == [3, 0, 3], '취소한 군대'); g.order(4, g.t2); check(g.cm(0, 1, 2) == [4, 4, 4], '새 임무는 모두에게')
    # 임무 취소
    vm.run('omcs_gr_stop', 0); check(g.cm(0, 1, 2) == [0] * 3 and g.gs(GR.G_CMD) == 0 and g.gs(GR.G_STATE) == 0, '임무 취소'); g.order(3, g.t2, 5); g.set(2, g.v, 0, 1); vm.parties[g.w.a(2, 0)]['battle'] = 5; vm.run('omcs_gr_stop', 0); check(g.cm(0, 1, 2) == [0, 2, 3], '개별 임무와 전투 중인 군대는 남음'); g.hours(); check(g.cm(2) == [3], '아직 전투'); vm.parties[g.w.a(2, 0)]['battle'] = -1; g.hours(); check(g.cm(0, 1, 2) == [0, 2, 0], '전투가 끝나면 거둠')
    # 빠진 군대의 명령
    g = G(vm, 3).grp(); g.at(60, 1, 2); g.order(3, g.t2, 5); vm.run('omcs_gr_del', 1); check(g.cm(0, 1, 2) == [3, 0, 3], '빼면 거둠'); vm.parties[g.w.a(2, 0)]['battle'] = 5; vm.run('omcs_gr_del', 2); check(g.cm(2) == [3], '전투 중'); vm.parties[g.w.a(2, 0)]['battle'] = -1; g.hours(); check(g.cm(2) == [0], '나중에 거둠'); g.add(1); check(g.cm(1) == [3] and g.gc(1) == [1], '들어오면 임무를 받음')
    # 유지비 부족·전투·동결
    g = G(vm, 3).grp(); g.at(60, 1, 2); g.w.a(1, C.A_FLAG, 1); vm.parties[g.w.a(2, 0)]['battle'] = 4; g.order(3, g.t2, 5); check(g.cm(0, 1, 2) == [3, 0, 0], '못 받는 군대'); g.hours(); check(g.cm(1, 2) == [0, 0], '아직'); g.w.a(1, C.A_FLAG, 0); vm.parties[g.w.a(2, 0)]['battle'] = -1; g.hours(); check(g.cm(0, 1, 2) == [3] * 3, '나중에 받음'); vm.s('omcs_off', 1); vm.run('omcs_gr_run', 0); check(g.cm(0, 1, 2) == [3] * 3, '꺼짐'); vm.party_fac[g.sh] = g.w.kf; g.hours(2); check(g.gs(GR.G_CMD) == 3, '동결 중에도 임무는 남음'); vm.s('omcs_off', 0); g.hours(2); check(g.cm(0, 1, 2) == [3] * 3, '풀리면 이어감')
    g = G(vm, 2).grp(2); g.at(60, 1); vm.s('omcs_frozen', 1); g.order(3, g.t2, 5); check(g.cm(0, 1) == [0, 0], '동결이면 전달하지 않음')
    # 최종 검수 OMCS-C02: 그룹 임무를 하던 군대가 주간 정산에서 유지비를 못 내면 명령을 거두되 마친 것으로 적지 않는다. 다음 정산에 내면 같은 임무를 다시 받는다
    vm.s('omcs_frozen', 0); g = G(vm, 3).grp(); g.at(60, 1, 2); g.order(3, g.t2, 5); st = lambda k: [g.w.a(i, k) for i in range(3)]; got0 = st(GR.A_GOT); done0 = st(GR.A_DONE)  # noqa: E731
    check(g.cm(0, 1, 2) == [3] * 3 and g.gc(0, 1, 2) == [1] * 3 and all(x > 0 for x in got0) and done0 != got0, f'OMCS-C02 준비: 세 군대가 그룹 임무 중 {g.cm(0, 1, 2)} {got0} {done0}')
    b_ = vm.g('omcs_budget'); vm.s('omcs_budget', 0); vm.run('omcs_settle')
    check(g.cm(0, 1, 2) == [0] * 3 and [x % 2 for x in st(C.A_FLAG)] == [1] * 3, f'OMCS-C02 준비: 유지비를 못 내면 명령을 거둠 {g.cm(0, 1, 2)} {st(C.A_FLAG)}')
    check(st(GR.A_DONE) == done0, f'OMCS-C02: 미납으로 거둔 임무를 마친 것으로 적음(마친 번호 {st(GR.A_DONE)}, 받은 번호 {got0})')
    g.hours(2); check(g.cm(0, 1, 2) == [0] * 3 and g.gs(GR.G_CMD) == 3, f'미납 중에는 받지 않고 그룹 임무는 남음 {g.cm(0, 1, 2)} {g.gs(GR.G_CMD)}')
    vm.s('omcs_budget', 10 ** 8); vm.run('omcs_settle'); check([x % 2 for x in st(C.A_FLAG)] == [0] * 3, '다음 정산에 내면 미납 표시가 풀림'); g.at(60, 0, 1, 2); g.hours(2)
    check(g.cm(0, 1, 2) == [3] * 3, f'OMCS-C02: 유지비를 낸 뒤 같은 그룹 임무를 다시 받지 못함 {g.cm(0, 1, 2)} 마친 번호 {st(GR.A_DONE)}'); vm.s('omcs_budget', b_)
    # 공격 임무: 명령을 받을 수 없게 된 목표(평화)
    g = G(vm, 3).grp(); e = g.foe(60); g.order(5, e); vm.relation[TS.FOE] = 0; vm.relation[(g.w.psf, TS.FOE)] = 0; g.hours(2); check(g.cm(0, 1, 2) == [0] * 3 and g.gs(GR.G_CMD) == 0, '평화')
    # 공략: 합산해 포위하고 함락하면 끝
    g = G(vm, 2, n_def=0) if False else G(vm, 2); g.grp(2); g.at(40, 0, 1); check(g.order(6, g.t1) == 0 and g.cm(0, 1) == [6, 6], f'공략 {vm.regs[0]}'); g.hours(); check(g.slot(g.t1) in (g.w.a(0, 0), g.w.a(1, 0)), '포위'); g.set(7, g.t1, 0, 1) if False else None; vm.party_fac[g.t1] = g.w.psf; g.slot(g.t1, X, -1); g.hours(); check(g.gs(GR.G_CMD) == 0 and g.cm(0, 1) == [0, 0], '함락하면 끝')
    g = G(vm, 2).grp(2); g.at(40, 0, 1); g.order(6, g.t1); g.hours(); g.mode('vassal'); g.hours(2); check(g.gs(GR.G_CMD) == 0, '국가 상태가 바뀌면 끝')
    # 영주 전환
    g = G(vm, 2).grp(2); g.move(1); g.order(3, g.t2, 5); vm.tslots[(g.w.player, 13)] = 5; vm.fslots[(g.w.psf, 10)] = 7; vm.s('g_player_court', -1); vm.run('omcs_ld_appoint', 0); check(vm.regs[0] == 0 and g.ms() == [0, 1] and g.w.a(0, C.A_CMD) == 0 and g.w.a(0, GR.A_DONE) == 0, f'영주가 되어도 구성원 {vm.regs[0]}'); g.hours(); check(g.cm(0, 1) == [3, 3] and g.gc(0) == [1], '영주도 임무를 받음'); g.mode('free'); g.hours(); check(g.w.c(0, C.C_LORD) == 0 and g.ms() == [0, 1] and g.w.val() == 0, '해임되어도 구성원')
    # 동결이면 영주의 명령을 거두고, 풀리면 다시 받는다
    g = G(vm, 2).grp(2); g.w.lord(0); g.order(3, g.t2, 5); vm.s('omcs_off', 1); g.hours(); check(g.cm(0) == [0], '동결이면 영주의 명령을 거둠'); vm.s('omcs_off', 0); g.hours(2); check(g.cm(0) == [3], f'풀리면 다시 {g.cm(0)}')


def rally_tests(vm):
    g = G(vm, 3).grp(); check(g.rally(g.t1) == 17 and g.gs(GR.G_RALLY) == -1 and g.rally(5) == 17 and g.rally(g.t2, 3) == 10 and g.rally(g.t2) == 0 and g.gs(GR.G_RALLY) == g.t2 and g.rally(-1) == 0 and g.gs(GR.G_RALLY) == -1, '집결지'); vm.relation[(g.w.psf, TS.ALLY)] = 0; vm.party_fac[g.t2] = TS.ALLY; check(g.rally(g.t2) == 0, '중립 거점도 됨')
    # 모두 모여 기다렸다가 함께
    g = G(vm, 3).grp(); g.rally(g.t2); g.at(60, 0, 1, 2); s = g.gs(GR.G_SER); check(g.order(3, g.v, 10) == 0 and g.gs(GR.G_STATE) == 1 and g.cm(0, 1, 2) == [2] * 3 and [g.w.a(i, C.A_TARGET) for i in range(3)] == [g.t2] * 3, f'집결 이동 {g.cm(0, 1, 2)}'); vm.run('omcs_gr_text', 0); check((vm.strs[3], vm.strs[7]) == ('지역 순찰', '집결 중') and 'p_town' in vm.strs[6] and 'village' in vm.strs[5], '문구'); g.at(25, 0); g.hours(); check(g.cm(0, 1, 2) == [10, 2, 2] and g.gs(GR.G_STATE) == 1 and g.gc(0) == [1], f'먼저 온 군대는 기다림 {g.cm(0, 1, 2)}'); g.hours(3); check(g.cm(0) == [10], '계속 기다림')
    g.at(25, 1, 2); g.hours(); check(g.gs(GR.G_STATE) == 2 and g.cm(0, 1, 2) == [3] * 3 and g.gs(GR.G_SER) == s + 2 and g.said('집결을 마치고') and [g.w.a(i, C.A_TARGET) for i in range(3)] == [g.v] * 3, f'모두 모이면 {g.cm(0, 1, 2)}'); vm.run('omcs_gr_text', 0); check(vm.strs[7] == '임무 중', '상태 문구')
    # 기다리는 한도
    g = G(vm, 3).grp(); g.rally(g.t2); g.at(60, 0, 1, 2); g.order(3, g.v, 10); g.at(25, 0); g.hours(47); check(g.gs(GR.G_STATE) == 1, '47시간'); g.hours(); check(g.gs(GR.G_STATE) == 2 and g.cm(0, 1, 2) == [3] * 3, f'48시간 {g.cm(0, 1, 2)}')
    # 개별 임무 중인 군대는 기다리지 않는다
    g = G(vm, 3).grp(); g.rally(g.t2); g.at(60, 0, 1, 2); g.set(4, g.v, 0, 2); g.order(3, g.v, 10); check(g.cm(0, 1, 2) == [2, 2, 4], '개별 임무는 그대로'); g.at(25, 0, 1); g.hours(); check(g.gs(GR.G_STATE) == 2 and g.cm(0, 1, 2) == [3, 3, 4], f'기다리지 않음 {g.cm(0, 1, 2)}'); vm.run('omcs_order_stop', 2); g.hours(); check(g.cm(2) == [3], '끝나면 임무로')
    # 이미 모여 있으면 바로, 추종·복귀·대기는 집결 없이
    g = G(vm, 2).grp(2); g.rally(g.t2); g.at(25, 0, 1); g.order(3, g.v, 10); check(g.gs(GR.G_STATE) == 2 and g.cm(0, 1) == [3, 3], f'바로 {g.cm(0, 1)}')
    for c in (1, 9, 10):
        g = G(vm, 2).grp(2); g.rally(g.t2); g.at(60, 0, 1); g.order(c); check(g.gs(GR.G_STATE) == 2 and g.cm(0, 1) == [c, c], f'집결 없이 {c} {g.cm(0, 1)}')
    # 집결 중 취소, 새 임무
    g = G(vm, 2).grp(2); g.rally(g.t2); g.at(60, 0, 1); g.order(3, g.v, 10); g.at(25, 0); g.hours(); vm.run('omcs_gr_stop', 0); check(g.cm(0, 1) == [0, 0] and g.gs(GR.G_CMD) == 0, '집결 중 취소'); g.order(4, g.v); check(g.gs(GR.G_STATE) == 1, '다시 집결'); g.rally(-1); g.order(4, g.v); check(g.gs(GR.G_STATE) == 2 and g.cm(0, 1) == [4, 4], '집결지가 없으면 바로')
    # 전투 중인 군대는 기다린다
    g = G(vm, 2).grp(2); g.rally(g.t2); g.at(25, 0); g.at(60, 1); g.order(3, g.v, 10); vm.parties[g.w.a(1, 0)]['battle'] = 3; g.hours(2); check(g.gs(GR.G_STATE) == 1, '전투 중이면 기다림')


def extra_tests(vm):
    # 총사령관 효과: 자율 판단에만
    g = G(vm, 3).grp(); w = g.w; T = [0]; bonus = lambda i: (vm.run('omcs_gr_bonus', i), vm.regs[0])[1]  # noqa: E731
    sk = lambda i, t, l: vm.skill_of.update({(w.c0 + i, TAC): t, (w.c0 + i, LEA): l}); sk(0, 5, 7); check(bonus(0) == bonus(1) == 100, '총사령관이 아니면 없음'); w.c(0, C.C_RANK, 4); x = bonus(1); check(x == 100 + (5 + 7) * 2 == bonus(0), f'효과 {x}'); vm.s('omcs_c_gr_skill', 5); check(bonus(2) == 160, '설정'); vm.run('omcs_gr_del', 2); check(bonus(2) == 100, '그룹 밖'); g.lost(0); check(bonus(1) == 100, '지도자의 군대가 없으면'); g = G(vm, 2).grp(2); g.w.c(0, C.C_RANK, 4); g.gs(C.G_LEADER, -1); check((vm.run('omcs_gr_bonus', 1), vm.regs[0])[1] == 100, '지도자 없음')
    g = G(vm, 2).grp(2); w = g.w; w.c(0, C.C_RANK, 4); vm.skill_of[(w.c0, TAC)] = 0; vm.skill_of[(w.c0, LEA)] = 10; vm.s('omcs_c_gr_skill', 10); w.a(1, AI.A_STANCE, 2); g.at(30, 1); p1 = g.power(1); e = g.foe(33, n=1); pw = lambda: (vm.run('oso_op_power', e), vm.regs[0])[1]  # noqa: E731
    while pw() * 100 <= p1 * vm.g('omcs_c_ai_r2'):
        vm.members[e][w.sol] += 5; vm.companions[e] += 5
    w.a(1, AI.A_NORET, 1); w.a(0, AI.A_STANCE, 0); vm.run('omcs_ai_scan'); vm.run('omcs_ai_step', 1, w.a(1, 0)); a = w.a(1, AI.A_OBJ); w.c(0, C.C_RANK, 0); w.a(1, AI.A_GOAL, 0); w.a(1, AI.A_OBJ, 0); vm.run('omcs_ai_step', 1, w.a(1, 0)); check((a, w.a(1, AI.A_OBJ)) == (e, 0), f'더 강한 적도 상대 {(a, w.a(1, AI.A_OBJ))}')
    # 회의
    def co():
        vm.run('omcs_council'); n, m = vm.regs[0], vm.regs[1]; return n, m, [tuple(vm.tslots[(g.w.s3, GR.CP + 4 * k + j)] for j in range(4)) for k in range(n)]
    g = G(vm, 3); w = g.w; check(co()[:2] == (0, 0), '군단장이 없으면 제안 없음')
    for i, (r, t) in enumerate(((3, 4), (4, 9), (2, 10))):
        w.c(i, C.C_RANK, r); vm.skill_of[(w.c0 + i, TAC)] = t
    vm.run('omcs_sg_def', g.t1); dt = vm.regs[0]; vm.run('omcs_sg_def', g.c); dc = vm.regs[0]; e = g.foe(29, n=20); f = g.foe(33, n=10); n, m, L = co(); check((n, m) == (3, 2) and [x[0] for x in L] == [6, 4, 5], f'제안 {n} {m} {L}'); check(L[0][1] == g.t1 and L[0][2] == dt * 200 // 100 and L[0][3] == 1, f'공략: 가까운 곳, 전술이 가장 높은 사람 {L[0]}'); check(L[1][1] in (g.t2, g.v) and L[1][1] == g.v and L[1][3] == 0, f'방어 {L[1]}'); check(L[2][1] in (e, f) and L[2][3] == 1, f'공격 {L[2]}')
    vm.party_fac[g.t1] = g.w.psf; check(co()[2][0][1] == g.c, '남은 적 거점'); vm.party_fac[g.t1] = TS.FOE; g.slot(g.t1, X, g.foe(40, fac=TS.FOE2)); check(co()[2][0][1] == g.c, '남이 포위한 곳은 제외'); g.slot(g.t1, X, -1); g.garr(g.t1, 5000); g.garr(g.c, 5000); check([x[0] for x in co()[2]] == [4, 5], '이길 수 없는 공략은 제안하지 않음'); g.mode('vassal'); g.hours(); check(6 not in [x[0] for x in co()[2]], '봉신은 공략 제안 없음'); g.mode('king'); g.hours()
    for p in [k for k in vm.parties if k > 1000 and vm.party_fac.get(k) in (TS.FOE, TS.FOE2)]:
        vm.parties[p]['active'] = False
    g.garr(g.t1, 10); check([x[0] for x in co()[2]] == [6], '적이 없으면 공략만'); vm.relation[TS.FOE] = 0; vm.relation[(w.psf, TS.FOE)] = 0; check(co()[:2] == (0, 2), '평화면 제안 없음'); vm.relation[TS.FOE] = -10; vm.relation[(w.psf, TS.FOE)] = -10; vm.tslots[(w.c0 + 1, 8)] = 5; w.c(1, C.C_STATE, C.CS_PRISONER); check(co()[1] == 1, '포로는 의견을 내지 못함'); check(vm.g('omcs_co_scan') == 0, '표 훑기 표시')
    w.c(0, C.C_STATE, C.CS_WAIT); check(co()[1] == 1, '대기 중인 군단장도 의견')
    for i in range(3):
        w.a(i, C.A_FLAG, 1)
    check(co()[0] == 0, '움직일 군대가 없으면 제안 없음')
    e = g.foe(29, n=3000)
    for i in range(3):
        w.a(i, C.A_FLAG, 0)
    w.c(1, C.C_STATE, C.CS_ARMY); check(4 in [x[0] for x in co()[2]] and 5 not in [x[0] for x in co()[2]], '강한 적은 방어만')


def long_tests(vm):
    """무작위 400시간: 무결성 0, 칸의 관계, 병력 불변."""
    rng = random.Random(31); g = G(vm, 8); w = g.w; w.c(0, C.C_RANK, 4); w.c(5, C.C_RANK, 4); seen = set()
    for i in range(8):
        g.move(30 + i, i)
    total = sum(vm.companions[w.a(i, 0)] for i in range(8))
    for h in range(400 if not quiet[0] else 120):
        k = rng.randrange(14); i = rng.randrange(8); q = rng.randrange(3)
        if k == 0:
            g.make(i)
        elif k == 1:
            g.add(i, q)
        elif k == 2 and w.a(i, C.A_GROUP) >= 0:
            vm.run('omcs_gr_del', i)
        elif k in (3, 4) and g.gs(C.G_ON, g=q):
            c = rng.choice(GR.MISSIONS); g.order(c, {5: g.foe(50), 6: g.t1, 7: g.t1}.get(c, rng.choice((g.t2, g.v))) if c in range(2, 8) else 0, 5, q)
        elif k == 5:
            vm.run('omcs_gr_rally', q, rng.choice((g.t2, g.v, -1)))
        elif k == 6:
            g.set(rng.choice((2, 3, 4)), rng.choice((g.t2, g.v)), 5, i)
        elif k == 7:
            vm.run('omcs_order_stop', i)
        elif k == 8 and g.gs(C.G_ON, g=q):
            vm.run('omcs_gr_stop', q)
        elif k == 9 and g.gs(C.G_ON, g=q) and rng.random() < .3:
            vm.run('omcs_gr_off', q)
        elif k == 10:
            vm.parties[w.a(i, 0)]['battle'] = rng.choice((-1, -1, 7))
        else:
            g.move(rng.choice((25, 30, 60)), i)
        g.hours(); check(w.val() == 0, f'무결성 {h} {k}')
        for i in range(8):
            gi, c, gc = w.a(i, C.A_GROUP), w.a(i, C.A_CMD), w.a(i, GR.A_GC); seen.add((gc, c)); check(gi == -1 or g.gs(C.G_ON, g=gi) == 1, f'그룹 칸 {h}'); fight = vm.parties[w.a(i, 0)].get('battle', -1) > 0
            check(not gc or c > 0, f'표시만 남음 {h} {i}'); check(not gc or fight or (gi >= 0 and g.gs(GR.G_CMD, g=gi) > 0), f'그룹 임무가 없는데 그룹 명령 {h} {i}')
        check(all(g.gs(C.G_LEADER, g=q) in g.ms(q) for q in range(12) if g.gs(C.G_ON, g=q)), f'지도자 {h}'); check(sum(vm.companions[w.a(i, 0)] for i in range(8)) == total, '병력')
    check(len(seen) > 8, f'여러 상태 {len(seen)}')


def ui_tests(out):
    vm = TC.VM(out); TM.load_items(out, vm); S = {}; T = vm.trp
    for f, name, ops in pa.walk(out):
        if f == 'presentations' and name in U.NEW_PRSNT:
            S.setdefault(name, []).append(ops)
    ov = lambda k: vm.tslots.get((T[O.STORE], k), -1)  # noqa: E731

    def load(n):
        vm.overlays.clear(); vm.ovpos.clear(); vm.ovsize.clear(); vm.ovflag.clear(); vm.ovrow.clear(); vm.next_ov = 0; vm.opened = []; vm.ops(S[n][0]); x = TO.overlaps(vm); check(not x, f'{n} 겹침 {x[:4]}')
        for b in TO.boxes(vm):
            check(b[1] >= 0 and b[2] <= 1000 and b[3] >= 0 and b[4] <= 750, f'{n} 화면 밖 {b}')
        return [o[1] for o in vm.overlays.values() if o[1]]
    click = lambda n, k: (check(ov(k) >= 0, f'{n} 단추 {k} 없음'), setattr(vm, 'opened', []), vm.ops(S[n][2], ov(k), 0))  # noqa: E731

    def esc(n):
        vm.key = 1; vm.opened = []; vm.ops(S[n][1]); vm.key = None
    okb, no = O.CONFIRM_SLOTS; UG, UD, UP, UE, UC = GR.UG, GR.UD, GR.UP, GR.UE, GR.UC; Bt = {b: UD + GR.MROWS + 3 + k for k, (b, _) in enumerate(GR.BTN)}; st = UD + GR.MROWS + 11; say = lambda s: vm.overlays[ov(s)][1]  # noqa: E731
    g = G(vm, 5); w = g.w; vm.s('omcs_gp_page', 0); vm.s('oso_confirm', 0); t = load(GR.GROUPS); check('작전 그룹이 없습니다.' in t and '작전 그룹 0/12개 (1/1쪽)' in t, f'빈 목록 {t}'); check('그룹 생성을 눌러 새 작전 그룹을 만듭니다.' in t and '그룹을 누르면 구성원과 임무를 다룹니다.' not in t and not TO.overlaps(vm) and say(UG + GR.ROWS + 5) == '그룹 생성을 눌러 새 작전 그룹을 만듭니다.', f'DSN-37 그룹이 없을 때의 하단 안내 {t}'); click(GR.GROUPS, UG + GR.ROWS + 2); check(vm.opened == [GR.GPICK] and vm.g('omcs_gr_new') == 1, '생성'); t = load(GR.GPICK); check('그룹이 없는 군대 5개 (1/1쪽)' in t, f'고르기 {t[:4]}'); click(GR.GPICK, UP); check(vm.opened == [GR.GROUP] and vm.g('omcs_gr_sel') == 0 and g.ms() == [0], '첫 군대'); t = load(GR.GROUP); check('작전 그룹: 북부 방어군' in t and any(x.startswith('지도자: ') for x in t) and '군대 1개, 그룹 병력 50명' in t and '임무 없음, 목표: -' in t and '상태: 대기, 집결지: -' in t, f'상세 {t}'); t = load(GR.GROUPS); check(any(', 군대 1개, 병력 50, ' in x for x in t) and not TO.overlaps(vm), f'DSN-39 그룹 목록 줄의 병력 표기 {t} {TO.overlaps(vm)[:3]}'); load(GR.GROUP)
    click(GR.GROUP, Bt['add']); check(vm.opened == [GR.GPICK] and vm.g('omcs_gr_new') == 0, '추가'); t = load(GR.GPICK); check('그룹이 없는 군대 4개 (1/1쪽)' in t, '남은 군대'); check(TO.right_end(vm, '그룹이 없는 군대') == [934], f'DSN-35 그룹에 넣을 군대 건수는 오른쪽 정렬 {TO.right_end(vm, "그룹이 없는 군대")}'); click(GR.GPICK, UP); check(g.ms() == [0, 1] and vm.opened == [GR.GROUP], '둘째'); load(GR.GROUP); click(GR.GROUP, Bt['add']); load(GR.GPICK); click(GR.GPICK, UP); load(GR.GROUP); click(GR.GROUP, Bt['add']); check(say(st) == GR.WHY[13], '세 개까지'); esc(GR.GPICK); check(vm.opened == [GR.GROUP], '고르기 Esc'); load(GR.GPICK); click(GR.GPICK, UP); check(say(UP + GR.PROWS + 3) == GR.WHY[13], '고르기에서 거부'); click(GR.GPICK, UP + GR.PROWS + 2); check(vm.opened == [GR.GROUP], '뒤로')
    load(GR.GROUP); click(GR.GROUP, Bt['del']); check(say(st) == GR.WHY[15], '고르지 않음'); click(GR.GROUP, Bt['lead']); check(say(st) == GR.WHY[15], '고르지 않음 2'); click(GR.GROUP, Bt['stop']); check(say(st) == GR.WHY[16], '임무 없음'); click(GR.GROUP, UD + 1); check(vm.g('omcs_gr_mem') == 1, '줄 고름'); load(GR.GROUP); click(GR.GROUP, Bt['lead']); check(g.gs(C.G_LEADER) == 1, '지도자로'); load(GR.GROUP); click(GR.GROUP, Bt['del']); check(g.ms() == [0, 2] and vm.g('omcs_gr_mem') == -1, '제외'); load(GR.GROUP); click(GR.GROUP, UD + GR.MROWS + 2); check(g.name() == GR.GNAMES[1], '이름')
    # 그룹 명령
    load(GR.GROUP); click(GR.GROUP, Bt['order']); check(vm.opened == [GR.GORDER], '명령 화면'); t = load(GR.GORDER); check('그룹 명령: 동부 원정군' in t, '명령 화면 제목'); K = {n: UE + k for k, n in enumerate(GR.OBTN)}; click(GR.GORDER, K[10]); check(g.cm(0, 2) == [10, 10] and vm.opened == [GR.GROUP] and vm.msgs[-1] == '동부 원정군: 대기와 휴식 임무를 내렸습니다.', f'대기 {vm.msgs[-1]}'); load(GR.GORDER); click(GR.GORDER, K[3]); check(vm.opened == [KO.TARGET] and vm.g('omcs_gr_mode') == 1 and vm.g('omcs_sel') == g.gs(C.G_LEADER), '목표 화면'); t = load(KO.TARGET); check('목표 고르기: 지역 순찰' in t, '목표 제목'); click(KO.TARGET, KO.UT + KO.ROWS + 4) if ov(KO.UT + KO.ROWS + 4) >= 0 else None; click(KO.TARGET, KO.UT); load(KO.TARGET); click(KO.TARGET, KO.UT + KO.ROWS + 4); check(g.cm(0, 2) == [3, 3] and vm.opened == [GR.GROUP] and vm.g('omcs_gr_mode') == 0, f'순찰 {g.cm(0, 2)}'); t = load(GR.GROUP); check(any('지역 순찰 (그룹 임무)' in x for x in t), '줄의 표시')
    load(GR.GROUP); click(GR.GROUP, Bt['stop']); check(g.cm(0, 2) == [0, 0] and g.gs(GR.G_CMD) == 0, '임무 취소'); load(GR.GORDER); click(GR.GORDER, K[0]); check(vm.opened == [GR.GROUP], '명령 뒤로'); esc(GR.GORDER); check(vm.opened == [GR.GROUP], '명령 Esc'); load(GR.GORDER); click(GR.GORDER, K[4]); load(KO.TARGET); esc(KO.TARGET); check(vm.opened == [GR.GORDER] and vm.g('omcs_gr_mode') == 0, '목표 Esc → 그룹 명령'); g.mode('vassal'); load(GR.GORDER); click(GR.GORDER, K[6]); check(say(UE + len(GR.OBTN)) == GR.WHY[8], '봉신 공략'); g.mode('merc'); load(GR.GORDER); click(GR.GORDER, K[7]); check(say(UE + len(GR.OBTN)) == GR.WHY[9], '용병 참여'); g.mode('king'); g.hours()
    # 공략 안내의 전투력은 그룹 합
    load(GR.GORDER); click(GR.GORDER, K[6]); load(KO.TARGET); click(KO.TARGET, KO.UT); t = load(KO.TARGET); vm.run('omcs_gr_power', 0); pw = vm.regs[0]; check(any(x.startswith(f'전투력 {pw}, ') for x in t), f'그룹 전투력 {pw}'); click(KO.TARGET, KO.UT + KO.ROWS + 5); check(vm.opened == [GR.GORDER], '목표 뒤로')
    # 집결지
    load(GR.GROUP); click(GR.GROUP, Bt['rally']); check(vm.opened == [KO.TARGET] and vm.g('omcs_gr_mode') == 2, '집결지'); t = load(KO.TARGET); check('집결지 고르기' in t, '집결지 제목'); vm.s('omcs_od_sel', g.t1); load(KO.TARGET); click(KO.TARGET, KO.UT + KO.ROWS + 4); check(say(KO.UT + KO.ROWS + 6) == GR.WHY[17], '적대 거점'); vm.s('omcs_od_sel', g.t2); load(KO.TARGET); click(KO.TARGET, KO.UT + KO.ROWS + 4); check(g.gs(GR.G_RALLY) == g.t2 and vm.opened == [GR.GROUP], '정함'); load(GR.GROUP); click(GR.GROUP, Bt['rally']); check(g.gs(GR.G_RALLY) == -1 and vm.opened == [GR.GROUP], '없앰'); load(GR.GROUP); click(GR.GROUP, Bt['rally']); esc(KO.TARGET); check(vm.opened == [GR.GROUP] and vm.g('omcs_gr_mode') == 0, '집결지 Esc')
    # 개별 명령 화면은 그대로
    vm.s('omcs_gr_mode', 1); vm.s('omcs_sel', 0); load(KO.ORDERS); click(KO.ORDERS, KO.UO + 1); check(vm.g('omcs_gr_mode') == 0, '개별 명령'); load(KO.TARGET); click(KO.TARGET, KO.UT); load(KO.TARGET); click(KO.TARGET, KO.UT + KO.ROWS + 4); check(g.w.a(0, GR.A_GC) == 0 and g.cm(0)[0] in (0, 2) and vm.opened == [KO.ORDERS], '개별 명령 전달')
    # 군대 상세의 작전 그룹
    vm.run('omcs_order_stop', 0); vm.s('omcs_cp_back', 0); load(KA.ARMY); click(KA.ARMY, KA.UM + 5); check(vm.opened == [GR.GROUP] and vm.g('omcs_gr_back') == 1, '군대 상세 → 그룹'); load(GR.GROUP); click(GR.GROUP, Bt['back']); check(vm.opened == [KA.ARMY], '돌아감'); vm.s('omcs_sel', 3); load(KA.ARMY); click(KA.ARMY, KA.UM + 5); check(vm.opened == [GR.GROUPS], '그룹이 없으면 목록'); vm.s('omcs_gr_back', 0); esc(GR.GROUP); check(vm.opened == [GR.GROUPS], '상세 Esc')
    t = load(GR.GROUPS); check('작전 그룹 1/12개 (1/1쪽)' in t and any(x.startswith('동부 원정군 (지도자 ') and '군대 2개' in x for x in t), f'목록 {t}'); check('그룹을 누르면 구성원과 임무를 다룹니다.' in t and '그룹 생성을 눌러 새 작전 그룹을 만듭니다.' not in t, f'DSN-37 그룹이 있을 때의 하단 안내 {t}'); click(GR.GROUPS, UG); check(vm.opened == [GR.GROUP] and vm.g('omcs_gr_sel') == 0, '줄'); load(GR.GROUPS); click(GR.GROUPS, UG + GR.ROWS + 4); check(vm.opened == [U.HQ], '본부'); esc(GR.GROUPS); check(vm.opened == [U.HQ], '목록 Esc')
    # 해산
    load(GR.GROUP); click(GR.GROUP, Bt['off']); t = load(GR.GROUP); check(any('해산합니다' in x for x in t), '해산 확인'); click(GR.GROUP, no); check(g.gs(C.G_ON) == 1 and vm.g('oso_confirm') == 0, '취소'); vm.s('oso_confirm', GR.CF_OFF); esc(GR.GROUP); check(vm.g('oso_confirm') == 0 and vm.opened == [GR.GROUP], '확인 Esc'); vm.s('oso_confirm', GR.CF_OFF); load(GR.GROUP); click(GR.GROUP, okb); check(g.gs(C.G_ON) == 0 and vm.opened == [GR.GROUPS] and vm.g('oso_confirm') == 0, '해산'); load(GR.GROUP); check(vm.opened == [GR.GROUPS], '없는 그룹')
    # 많은 그룹과 구성원
    g = G(vm, 40); g.w.c(0, C.C_RANK, 4); vm.s('oso_confirm', 0); vm.s('omcs_gp_page', 0); g.make(0)
    for i in range(1, 20):
        g.add(i)
    seen = set()
    for pg in range(4):
        vm.s('omcs_gp_page', pg); load(GR.GROUP)
        for r in range(GR.MROWS):
            vm.s('omcs_gp_page', pg); load(GR.GROUP)
            if vm.g('omcs_gp_page') == pg and ov(UD + r) >= 0:
                click(GR.GROUP, UD + r); seen.add(vm.g('omcs_gr_mem'))
    check(seen == set(range(20)), f'구성원 쪽 {len(seen)}'); vm.s('omcs_gp_page', 0); load(GR.GROUP); click(GR.GROUP, UD + GR.MROWS + 1); check(vm.g('omcs_gp_page') == 1, '다음'); load(GR.GROUP); click(GR.GROUP, UD + GR.MROWS); check(vm.g('omcs_gp_page') == 0, '이전')
    for i in range(20, 31):
        check(g.make(i)[0] == 0, f'그룹 {i}')
    t = load(GR.GROUPS); check('작전 그룹 12/12개 (1/2쪽)' in t, '12개'); click(GR.GROUPS, UG + GR.ROWS + 2); check(say(UG + GR.ROWS + 5) == GR.WHY[14], '더 못 만듦'); click(GR.GROUPS, UG + GR.ROWS + 1); t = load(GR.GROUPS); check('작전 그룹 12/12개 (2/2쪽)' in t and ov(UG + 2) == -1, '2쪽')
    # 군사 회의
    vm.s('omcs_remote', 1); load(GR.GROUPS); click(GR.GROUPS, UG + GR.ROWS + 3); check(say(UG + GR.ROWS + 5) == GR.WHY[18], '야영'); vm.s('omcs_remote', 0); g = G(vm, 3); load(GR.GROUPS); click(GR.GROUPS, UG + GR.ROWS + 3); check(vm.opened == [GR.COUNCIL], '회의'); t = load(GR.COUNCIL); check('군단장 이상의 지휘관이 없어 의견이 없습니다.' in t and '명령할 그룹: 없음' in t and any(x.startswith('군대 3개, 총 병력') for x in t), f'회의 {t}'); check(ov(UC + 4) == -1 and vm.g('omcs_co_sel') == -1, '그룹·제안 없음이면 명령 숨김'); g.w.c(0, C.C_RANK, 3); g.foe(29, n=20); g.make(0); g.make(1); t = load(GR.COUNCIL); sb = [b for b in TO.boxes(vm) if b[0] == '바꾸기']; check(len(sb) == 1 and sb[0][2] == 950 - 12, f'DSN-35 군사 회의 바꾸기 버튼은 상자 오른쪽 끝(안쪽 여백 12) {sb}'); check(any('공략 (강습에 필요한 전투력 ' in x for x in t) and not TO.overlaps(vm) and any('방어 (적 전투력' in x for x in t) and any('공격 (적 전투력' in x for x in t), f'제안 {t}'); click(GR.COUNCIL, UC + 4); check(say(UC + 7) == GR.WHY[19], '고르지 않음'); click(GR.COUNCIL, UC + 1); check(vm.g('omcs_co_sel') == 1, '고름'); load(GR.COUNCIL); click(GR.COUNCIL, UC + 3); check(vm.g('omcs_co_grp') == 1, '그룹 바꾸기'); load(GR.COUNCIL); click(GR.COUNCIL, UC + 4); check(g.cm(1) == [4] and g.gc(1) == [1] and vm.opened == [GR.GROUP] and vm.g('omcs_gr_sel') == 1, f'회의에서 명령 {g.cm(1)}')
    load(GR.COUNCIL); click(GR.COUNCIL, UC + 5); check(vm.opened == [GR.GROUPS], '회의 뒤로'); esc(GR.COUNCIL); check(vm.opened == [GR.GROUPS], '회의 Esc'); g.w.c(0, C.C_RANK, 3); vm.relation[TS.FOE] = 0; vm.relation[(g.w.psf, TS.FOE)] = 0; t = load(GR.COUNCIL); check('지금 제안할 목표가 없습니다.' in t and '명령' not in t and '제안을 고르고 명령할 그룹을 정합니다.' not in t, '제안 없으면 명령 숨김')


def more_tests(vm):
    full = lambda g: [g.gs(k) for k in range(16)]  # noqa: E731
    # 지운 기록 위에 새로 만들어도 깨끗하다(임무 번호만 이어짐)
    g = G(vm, 5); w = g.w
    for k in range(1, 16):
        g.gs(k, 9)
    for i in range(2):
        w.a(i, GR.A_DONE, 4); w.a(i, GR.A_GOT, 4)
    check(g.make(1) == (0, 0) and full(g) == [1, 0, 1, 0, 0, 0, -1, 0, vm.day, 0, 0, 9, 0, 0, 0, 0], f'새 기록 {full(g)}'); check((w.a(1, GR.A_DONE), w.a(1, GR.A_GOT)) == (0, 0), '군대 칸'); vm.run('omcs_gr_off', 0); check(g.gs(C.G_LEADER) == -1, '해산 뒤 지도자'); g.lost(3); check(g.make(3)[0] == 1 and g.gs(C.G_LEADER) == -1, '실패하면 지도자 없음'); vm.tslots[(w.s3, 100 + 16 * 12)] = 1; check((vm.run('omcs_gr_on', 12), vm.regs[0])[1] == 0, '13째 그룹')
    # 낮은 계급의 지도자도 그대로, 둘째 그룹의 칸
    g = G(vm, 8); w = g.w; g.make(6); g.make(4); g.add(2, 1); g.add(3, 1); w.c(2, C.C_RANK, 2); g.hours(); check(g.gs(C.G_LEADER, g=1) == 4 and w.val() == 0, '지도자는 그대로'); check(g.add(5, 1) == 13, '둘째 그룹의 한도'); w.c(6, C.C_RANK, 4); check(g.add(5, 1) == 13, '다른 그룹의 총사령관'); w.c(4, C.C_RANK, 4); vm.skill_of[(w.c0 + 4, TAC)] = 5; check(g.add(5, 1) == 0 and (vm.run('omcs_gr_bonus', 2), vm.regs[0])[1] == 110, '둘째 그룹의 효과'); g.lost(5); check(g.info(1)[0] == 3, '잃은 군대는 세지 않음'); vm.run('omcs_gr_lead', 1, 5); check(vm.regs[0] == 15, '잃은 군대는 지도자가 아님')
    # 한 그룹의 임무·취소·해산은 다른 그룹에 닿지 않는다
    g = G(vm, 6); g.make(0); g.make(1); g.make(2); g.add(3, 1); g.at(60, 0, 1, 2, 3); g.order(3, g.t2, 5, 0); g.order(4, g.t2, 0, 1); g.order(10, 0, 0, 2); check(g.cm(0, 1, 2, 3) == [3, 4, 10, 4], '그룹마다'); vm.run('omcs_gr_stop', 1); check(g.cm(0, 1, 2, 3) == [3, 0, 10, 0] and [g.gs(k, g=1) for k in (GR.G_TGT, GR.G_KEY, GR.G_RAD, GR.G_STATE, GR.G_CMD)] == [0] * 5 and g.gs(GR.G_CMD) == 3, f'취소는 그 그룹만 {g.cm(0, 1, 2, 3)}'); e = g.foe(60); g.order(5, e, 7, 1); check(g.gs(GR.G_KEY, g=1) != 0 and g.gs(GR.G_RAD, g=1) == 7, '공격 기록'); vm.run('omcs_gr_stop', 1); check([g.gs(k, g=1) for k in (GR.G_TGT, GR.G_KEY, GR.G_RAD)] == [0] * 3, '지움')
    # 끝 판정
    g = G(vm, 2).grp(2); g.at(60, 0, 1); g.order(2, g.t2); g.set(4, g.v, 0, 1); g.at(25, 0); g.hours(2); check(g.gs(GR.G_CMD) == 2 and g.cm(0, 1) == [0, 4], '개별 임무가 남아 있으면 끝나지 않음'); vm.run('omcs_order_stop', 1); g.hours(); check(g.cm(1) == [2], '개별 임무가 끝나면 받음'); g.at(25, 1); g.hours(); check(g.gs(GR.G_CMD) == 0, '그 뒤에 끝')
    g = G(vm, 2).grp(2); g.w.a(0, C.A_FLAG, 1); g.w.a(1, C.A_FLAG, 1); g.order(3, g.t2, 5); g.hours(); check(g.gs(GR.G_CMD) == 3 and g.gs(GR.G_STATE) == 2, '아무도 못 받으면 기다림')
    g = G(vm, 3).grp(3); g.rally(g.t2); g.at(60, 0, 1, 2); g.order(3, g.v, 5); g.w.a(2, C.A_FLAG, 1); g.at(25, 0, 1); g.hours(); check(g.gs(GR.G_STATE) == 2, '집결 중 유지비가 끊긴 군대는 기다리지 않음'); g = G(vm, 2).grp(2); g.rally(g.t2); g.at(60, 0, 1); g.order(3, g.v, 5); g.w.a(0, C.A_FLAG, 1); g.w.a(1, C.A_FLAG, 1); g.hours(2); check(g.gs(GR.G_STATE) == 1, '모두 빠져도 기다림')
    g = G(vm, 2).grp(2); check(g.order(7, g.t1) == 0 and g.gs(GR.G_CMD) == 0 and g.w.a(0, GR.A_DONE) == g.gs(GR.G_SER), '포위가 없는 참여는 바로 끝')
    # 한 번 받은 명령은 다시 내리지 않는다. 바로 끝난 군대도
    g = G(vm, 2).grp(2); g.at(25, 0); g.at(60, 1); g.order(2, g.t2); check(g.w.a(0, GR.A_DONE) == g.gs(GR.G_SER) and g.w.a(1, GR.A_GOT) == g.gs(GR.G_SER), '바로 끝난 군대'); vm.calls = []; g.hours(3); check('omcs_order_set' not in vm.calls, '다시 내리지 않음'); g = G(vm, 2).grp(2); g.rally(g.t2); g.at(25, 0); g.at(60, 1); g.order(3, g.v, 5); check(g.w.a(0, C.A_CMD) in (0, 10), '집결지'); g.hours(); check((g.cm(0), g.w.a(0, GR.A_GOT)) == ([10], g.gs(GR.G_SER)), '기다리는 군대의 번호'); vm.calls = []; g.hours(3); check('omcs_order_set' not in vm.calls, '기다리는 동안 다시 내리지 않음')
    # 꺼진 채 전달하면 마친 것으로 적지 않는다. 없는 그룹·임무 없는 그룹
    g = G(vm, 2).grp(2); g.gs(GR.G_CMD, 3); g.gs(GR.G_TGT, g.t2); g.gs(GR.G_STATE, 2); g.gs(GR.G_SER, 5); vm.s('omcs_off', 1); vm.run('omcs_gr_run', 0); check(g.w.a(0, GR.A_DONE) == 0 and g.gs(GR.G_CMD) == 3, '꺼진 채'); vm.s('omcs_off', 0); g.gs(C.G_ON, 0); vm.run('omcs_gr_run', 0); check(g.cm(0, 1) == [0, 0], '없는 그룹'); g.gs(C.G_ON, 1); g.gs(GR.G_CMD, 0); vm.calls = []; vm.run('omcs_gr_run', 0); check('omcs_order_set' not in vm.calls and g.cm(0, 1) == [0, 0], '임무 없음')
    g = G(vm, 2).grp(2); e = g.foe(60); g.order(5, e); vm.msgs = []; vm.members[e] = {vm.trp['trp_knight_1_1']: 1}; vm.flags[vm.trp['trp_knight_1_1']] = 16; vm.run('omcs_gr_run', 0); check(g.said('임무를 마칩니다'), '번호를 다른 부대가 쓰면 바로')
    g = G(vm, 2).grp(2); g.mode('merc'); g.hours(); check(g.order(1) == 0, '용병도 다른 임무는 됨'); g = G(vm, 2).grp(2); vm.relation[(g.w.psf, g.w.psf)] = -5; check(g.rally(g.t2) == 0, '우리 거점은 관계와 무관')
    # 문구
    g = G(vm, 2).grp(2); text = lambda: (vm.run('omcs_gr_text', 0), [vm.strs[k] for k in (3, 5, 6, 7)])[1]  # noqa: E731
    e = g.foe(60); vm.parties[e]['name'] = '적군'; check(text() == ['임무 없음', '-', '-', '대기'], f'빈 문구 {text()}')
    for c in range(1, 14):
        g.gs(GR.G_CMD, c); g.gs(GR.G_TGT, g.t2); g.gs(GR.G_STATE, 2); t = text(); check(t[0] == D.NAMES_CMD[c] and (t[1] != '-') == (2 <= c <= 8) and t[3] == '임무 중', f'문구 {c} {t}')
    g.gs(GR.G_CMD, 5); g.gs(GR.G_TGT, e); check(text()[1] != '-', '목표'); vm.parties[e]['active'] = False; check(text()[1] == '-', '사라진 목표'); g.gs(GR.G_TGT, 0); check(text()[1] == '-', '목표 0'); g.gs(GR.G_RALLY, 0); check(text()[2] == '-', '집결지 0'); g.gs(GR.G_STATE, 1); check(text()[3] == '집결 중', '집결')
    # 회의: 표를 직접 주고 고르기를 본다
    g = G(vm, 4); w = g.w
    for i, (rk, t) in enumerate(((3, 4), (4, 9), (3, 6), (4, 1))):
        w.c(i, C.C_RANK, rk); vm.skill_of[(w.c0 + i, TAC)] = t

    def co(tab):
        vm.table = tab; vm.run('omcs_council'); n, m = vm.regs[0], vm.regs[1]; vm.table = None; return n, m, [tuple(vm.tslots[(w.s3, GR.CP + 4 * k + j)] for j in range(4)) for k in range(n)]
    a, b, c = g.foe(26), g.foe(31), g.foe(33); L = co([(a, 100, 0), (b, 300, 2), (c, 50, 1)]); check(L[:2] == (3, 3) and [x[3] for x in L[2]] == [1, 2, 0] and [x[0] for x in L[2]] == [6, 4, 5], f'전술 순서 {L}'); check(L[2][1][1:3] == (g.v, 300), f'가장 강한 적 {L[2][1]}'); L = co([(a, 400, 0), (b, 300, 2)]); check(L[2][1][1:3] == (g.t2, 400), f'가까운 우리 거점 {L[2][1]}')
    vm.pos[a] = 39; check(co([(a, 100, 0)])[2][1][1] == g.v, '적 도시 옆의 적이라도 우리 거점을 지킴'); vm.pos[a] = 26
    for k in range(5):
        check((4 in [x[0] for x in co([(a, 100, k)])[2]]) == (k in (0, 2, 4)), f'지킬 갈래 {k}')
    L = co([(a, 100, 1), (b, 100, 1)]); check(L[2][-1][:2] == (5, a), f'가까운 적 {L}'); L = co([(b, 100, 1), (a, 100, 1)]); check(L[2][-1][:2] == (5, a), '순서와 무관'); vm.parties[a]['active'] = False; check(co([(a, 100, 1), (b, 100, 1)])[2][-1][1] == b, '사라진 적'); vm.parties[a]['active'] = True; vm.pos[a] = 0; check(co([(a, 100, 1), (b, 100, 1)])[2][-1][1] == a, '요새 앞의 적'); P0 = sum(g.power(i) for i in range(4)); check(5 in [x[0] for x in co([(a, P0, 1)])[2]] and 5 not in [x[0] for x in co([(a, P0 + P0 // 50 + 1, 1)])[2]], '이길 수 있는 적'); check(co([(b, 0, 1)])[0] == 1, '전투력 0')
    vm.pos[g.t1] = 0; check(co([])[2][0][1] == g.t1, '요새 옆의 적 거점'); vm.pos[g.t1] = 40; vm.relation[(w.psf, w.psf)] = -5; vm.party_fac[g.t1] = w.psf; check(co([])[2][0][1] == g.c, '우리 거점은 목표가 아님'); vm.party_fac[g.t1] = TS.FOE
    # 힘은 움직일 수 있는 군대만
    for i in range(4):
        w.a(i, C.A_PARTY, w.a(i, 0)); g.lost(i)
    check(co([(a, 1, 1), (b, 1, 0)])[0] == 0, '군대가 하나도 없음'); g = G(vm, 2); w = g.w; w.c(0, C.C_RANK, 3); check([x[0] for x in co([])[2]] == [6], '공략'); g.mode('vassal'); vm.relation[(TS.ALLY, TS.FOE)] = -10
    check(co([])[0] == 0, '봉신은 공략을 제안하지 않음')


class VM(TC.VM):
    table = None

    def run(self, name, *args):
        if name == 'omcs_ai_scan' and self.table is not None:
            s3 = self.trp[C.S3]; self.tslots[(s3, AI.T_N)] = len(self.table)
            for k, (p, g, c) in enumerate(self.table):
                self.tslots[(s3, AI.T_P + k)], self.tslots[(s3, AI.T_W + k)], self.tslots[(s3, AI.T_G + k)], self.tslots[(s3, AI.T_C + k)] = p, g, g, c
            return
        super().run(name, *args)


TAC = LEA = 0


def main():
    if TC.SRC is None:
        raise SystemExit('사용: py -I -X utf8 tools/wbmerge/test_omcs_group.py <체인 출력의 base16>')
    global TAC, LEA
    tmp = tempfile.mkdtemp(prefix='omcs_group_'); out = os.path.join(tmp, 'out'); lay = json.load(open(P.DEF_LAYOUT, encoding='utf-8')); P.build(TC.SRC, out, lay); N0 = TO.load_names(TC.SRC); u, kn = A.units(TC.SRC, N0); TA.UN.extend(u); TA.KNOWN.update(kn)
    ids = M.skill_ids(TC.SRC, ['skl_tactics', 'skl_leadership']); TAC, LEA = (x & 0xFFFFFF for x in (ids['skl_tactics'], ids['skl_leadership']))

    def vmof(d):
        vm = VM(d); TM.load_items(d, vm); return vm
    parts = [member_tests, order_tests, rally_tests, extra_tests, more_tests, long_tests]
    for k, (n, f) in enumerate(zip(('구성원', '임무', '집결', '효과·회의', '나머지', '연속'), parts), 1):
        print(f'[{k}] {n}'); f(vmof(out))
    print('[7] 화면'); ui_tests(out); TO.zone_sweep(check, 'test_omcs_group', danger=('그룹 해산', '임무 취소')); print('[8] 변이'); quiet[0] = True; n0 = len(bad); full = {**C.scripts(), **A.scripts(TC.SRC, N0), **D.scripts(), **AI.scripts(ids['skl_tactics']), **GR.scripts(ids['skl_tactics'], ids['skl_leadership'])}; n = 0
    names = {'omcs_gr_on': 0, 'omcs_gr_info': 0, 'omcs_gr_text': 2, 'omcs_gr_bonus': 3, 'omcs_gr_fix': 0, 'omcs_gr_check': 0, 'omcs_gr_add': 1, 'omcs_gr_make': 0, 'omcs_gr_used': 0, 'omcs_gr_rename': 0, 'omcs_gr_free': 1, 'omcs_gr_del': 1, 'omcs_gr_lead': 0, 'omcs_gr_stop': 2, 'omcs_gr_off': 0, 'omcs_gr_order': 1, 'omcs_gr_rally': 2, 'omcs_gr_run': 1, 'omcs_gr_tick': 1, 'omcs_council': 3}
    muts = []
    for k, part in names.items():
        for op in dict.fromkeys(full[k]):
            h = op.split()[0].lstrip('!')
            if (k, op) in EQ:
                continue
            if h in ('eq', 'ge', 'gt', 'is_between', 'party_is_active'):
                muts += [(k, op, v, part) for v in ('eq 0 0', 'eq 0 1') if (k, op, v) not in EQ]
            elif h == 'val_add' or op.startswith(('call_script omcs_gr_free', 'call_script omcs_gr_fix', 'call_script omcs_gr_run', 'call_script omcs_gr_stop', 'call_script omcs_order_stop', 'call_script omcs_gr_add')):
                muts.append((k, op, 'assign :l99 0', part))
    # 칸 쓰기는 같은 글자라도 자리마다 하나씩
    SET = {}
    for k in ('omcs_gr_run', 'omcs_gr_order', 'omcs_gr_make', 'omcs_gr_add', 'omcs_gr_off', 'omcs_gr_stop'):
        for i, op in enumerate(full[k]):
            if op.startswith('troop_set_slot') and (k, op, full[k][:i].count(op)) not in EQ:
                SET[(k, i)] = names[k]
    for k, op, *v in EQ:      # 적어 둔 글자가 스크립트에 없으면(생성기가 바뀌면) 멈춘다
        assert k in full and full[k].count(op) > (v[0] if v and isinstance(v[0], int) else 0), (k, op, v)
    muts += [('omcs_order_clear', 'eq :l10 1', 'eq 0 0', 1), ('omcs_order_clear', 'eq :l10 1', 'eq 0 1', 1), ('omcs_tick', 'call_script omcs_gr_tick', 'assign :l99 0', 1), ('omcs_ai_step', 'call_script omcs_gr_bonus :l0', 'assign reg0 100', 3), ('omcs_ai_scan', 'assign :l30 omcs_co_scan', 'assign :l30 0', 3)]
    jobs = [(k, [b if x == a else x for x in full[k]], f'{k} {a} → {b}', p) for k, a, b, p in muts if a in full[k]] + [(k, full[k][:i] + ['assign :l99 0'] + full[k][i + 1:], f'{k} 칸 {i} ({full[k][i - 1]}; {full[k][i]})', p) for (k, i), p in SET.items()]
    jobs = [x for x in jobs if os.environ.get('MUT_NAME', '') in x[2]]; only = int(os.environ.get('MUT_PART', '-1')); step, off = (int(x) for x in os.environ.get('MUT_STEP', '1,0').split(','))
    for j, (k, body, label, part) in enumerate(jobs):
        if j % step != off or only not in (-1, part):
            continue
        d = os.path.join(tmp, 'm'); old = P.BODIES.get(k); P.BODIES[k] = body; TC.fast(out, d, k)
        if old is None:
            del P.BODIES[k]
        else:
            P.BODIES[k] = old
        n += 1; caught = False
        for f in [parts[part]] + [x for x in (more_tests, *parts[:4]) if x is not parts[part]] + [long_tests]:
            try:
                f(vmof(d)); caught = len(bad) > n0
            except (AssertionError, KeyError, IndexError, StopIteration, ValueError, RuntimeError, RecursionError, ZeroDivisionError, TypeError, TO.Fail):
                caught = True
            del bad[n0:]
            if caught:
                break
        shutil.rmtree(d, ignore_errors=True)
        if not caught:
            print('  변이를 잡지 못함:', label, flush=True); bad.append(label); n0 += 1
    print(f'  변이 {n}개', flush=True); shutil.rmtree(tmp, ignore_errors=True); print('결과:', '통과' if not bad else f'실패 {len(bad)}건'); sys.exit(bool(bad))


# 다른 조건이 같은 결과를 내는 것(범위 밖·없는 군대는 omcs_army_ok와 omcs_order_set이 다시 거른다). (스크립트, 연산 글자) 또는 (스크립트, 연산 글자, 바꿀 값).
# 자리마다 하나씩 빼는 칸 쓰기는 (스크립트, 연산 글자, 그 글자가 스크립트에서 몇 번째인지(0부터))로 적는다(수정 지시서 5 OMCS-C07)
EQ = {('omcs_gr_text', 'eq :l2 0'), ('omcs_gr_text', 'eq :l2 1', 'eq 0 0'), *[('omcs_gr_make', f'troop_set_slot {C.S3} :l90 0', n) for n in (0, 1, 2, 6, 8)], ('omcs_gr_bonus', 'is_between :l5 0 60', 'eq 0 0'), ('omcs_gr_check', 'is_between :l1 0 60', 'eq 0 0'), ('omcs_gr_check', 'is_between :l11 0 60', 'eq 0 0'), ('omcs_gr_check', 'eq :l4 1', 'eq 0 0'), ('omcs_gr_del', 'eq reg0 1', 'eq 0 0'), ('omcs_gr_free', 'eq reg0 1', 'eq 0 0'), ('omcs_gr_lead', 'is_between :l1 0 60', 'eq 0 0'), ('omcs_gr_order', 'gt :l2 0', 'eq 0 0'), ('omcs_gr_stop', 'eq reg0 1', 'eq 0 0'),
      ('omcs_gr_run', 'eq :l24 0', 'eq 0 0'), ('omcs_gr_run', 'eq :l25 0', 'eq 0 0'), ('omcs_gr_run', 'eq :l29 0', 'eq 0 0'), ('omcs_gr_run', 'eq :l29 2', 'eq 0 0'), ('omcs_gr_run', 'eq :l29 2', 'eq 0 1'), ('omcs_gr_run', 'eq :l7 2', 'eq 0 0'), ('omcs_gr_run', 'eq reg0 0', 'eq 0 0'), ('omcs_gr_run', 'eq reg0 1', 'eq 0 0'), ('omcs_gr_run', 'gt :l4 0', 'eq 0 0'), ('omcs_gr_run', 'gt reg0 0', 'eq 0 1'),
      ('omcs_gr_tick', 'eq :l3 1', 'eq 0 0'), ('omcs_gr_tick', 'eq :l5 1', 'eq 0 0'), ('omcs_gr_tick', 'eq reg0 1', 'eq 0 0'), ('omcs_council', 'gt :l17 0', 'eq 0 0'), ('omcs_council', 'gt :l21 0', 'eq 0 0')}


if __name__ == '__main__':
    main()
