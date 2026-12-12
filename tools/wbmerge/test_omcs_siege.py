"""OMCS 공성(P30) 시험. py -I -X utf8 test_omcs_siege.py [16단계 출력]

명령 조건·상태 전환(접근, 기다림, 포위, 합산, 강습, 재시도, 함락, 해제), 참여, 평화·국가 상태, 명령 바꾸기, 자율 공성, 무작위 시간 진행의 불변식, 화면, 변이."""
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
import test_omcs_order as TD  # noqa: E402
import test_oso as TO  # noqa: E402
import oso_patch as O  # noqa: E402
import omcs_patch as P  # noqa: E402
import omcs_core as C  # noqa: E402
import omcs_cmd as M  # noqa: E402
import omcs_army as A  # noqa: E402
import omcs_order as D  # noqa: E402
import omcs_ai as AI  # noqa: E402
import omcs_siege as SG  # noqa: E402
import omcs_ui as U  # noqa: E402
import omcs_ui_order as KO  # noqa: E402
import phase0_audit as pa  # noqa: E402

bad, quiet = [], [False]
FOE, FOE2, ALLY = TD.FOE, 26, TD.ALLY
X, CMD, JOIN = O.BESIEGED_SLOT, C.CMD_SIEGE, C.CMD_JOIN


def check(c, m):
    if not c:
        bad.append(m)
        if not quiet[0] and len(bad) <= 40:
            print('  실패:', m)


class G(TD.G):
    """독립 왕국. 적 도시 t1(40)과 적 성 c(70). 수비 10명(요새 주둔군과 같은 병종). 군대 0은 밖(30)."""
    def __init__(self, vm, king=True, n=10):
        super().__init__(vm); w = self.w; self.c = vm.N['p'].index('p_castle_1'); vm.parties[vm.mainp]['slots'] = {}; vm.pos[vm.mainp] = 500; vm.hours = 240; vm.lifted = 0; vm.relation[FOE2] = -10; vm.relation[(w.psf, FOE2)] = -10
        self.garr(self.t1, n); vm.parties[self.c] = dict(pt=-1, slots={}, pris={}); vm.pos[self.c] = 70; vm.party_fac[self.c] = FOE; self.garr(self.c, n)
        for t in (self.t1, self.t2, self.c):
            vm.parties[t]['slots'].update({X: -1, 64: 0})
        self.mode('king' if king else 'vassal'); w.a(0, AI.A_STANCE, 0); self.out(30); vm.msgs = []

    def mode(self, m):
        vm, w = self.vm, self.w; vm.s('player_has_homage', int(m == 'vassal'))
        if m == 'king':
            vm.s('players_kingdom', w.psf); vm.fslots[(w.psf, 11)] = w.player; vm.fslots[(w.psf, 21)] = 0
        else:
            vm.s('players_kingdom', {'vassal': ALLY, 'merc': ALLY, 'free': 0}[m]); vm.fslots[(w.psf, 21)] = -1
            if m != 'free':
                vm.relation[ALLY] = 5; vm.relation[(ALLY, FOE)] = -10; vm.relation[(ALLY, w.psf)] = 5; vm.relation[(w.psf, ALLY)] = 5

    def garr(self, c, n):
        self.vm.members[c] = {self.w.sol: n}; self.vm.companions[c] = n

    def slot(self, c, k=X, v=None):
        if v is not None:
            self.vm.parties[c]['slots'][k] = v
        return self.vm.parties[c]['slots'].get(k, 0)

    def ps(self, k, i=0):
        return self.vm.parties[self.w.a(i, 0)]['slots'].get(k, 0)

    def q(self, i=0):
        x = self.vm.parties[self.w.a(i, 0)]; return x.get('beh'), x.get('obj'), x.get('ini')

    def state(self, i=0):
        return self.w.a(i, C.A_CMD), self.w.a(i, C.A_STATE)

    def move(self, pos, i=0):
        p = self.w.a(i, 0); self.vm.parties[p].pop('att', None); self.vm.pos[p] = pos

    def hours(self, k=1):
        for _ in range(k):
            self.vm.hours += 1; self.tick()

    def power(self, i=0):
        self.vm.run('omcs_ai_power', i, self.w.a(i, 0)); return self.vm.regs[0]

    def defp(self, c):
        self.vm.run('omcs_sg_def', c); return self.vm.regs[0], self.vm.regs[1]

    def said(self, s):
        return any(s in m for m in self.vm.msgs)

    def need(self, c, pct, delta=0):
        """수비가 (공격 x 100) / pct가 되게: 전투력 계산을 바꿔 경계를 만든다."""
        vm = self.vm; pw = self.power(); vm.s('omcs_c_sg_need', pw * 100 // self.defp(c)[0] + delta if pct == 'need' else vm.g('omcs_c_sg_need'))

    def lord(self, pos, fac=None, st=1, obj=None):
        p = self.foe(pos, n=100, fac=self.w.psf if fac is None else fac, typ=13); self.vm.parties[p]['slots'].update({4: st, 5: self.t1 if obj is None else obj, 8: 0}); return p


def power_tests(vm):
    g = G(vm); w = g.w; lv = vm.level[w.sol]; vm.run('oso_op_power', g.t1); base = vm.regs[0]; check(g.defp(g.t1) == (base * 130 // 100, 10) and g.defp(g.c) == (base * 150 // 100, 10) and base > 0 and lv > 0, f'수비 전투력 {g.defp(g.t1)} {base}')
    e = g.foe(40, n=30); vm.parties[e]['att'] = g.t1; vm.run('oso_op_power', e); x = vm.regs[0]; check(g.defp(g.t1) == ((base + x) * 130 // 100, 40), '안의 부대 포함'); vm.wounded[(g.t1, w.sol)] = 4; check(g.defp(g.t1)[1] == 36, '부상 제외'); g = G(vm, n=0); check(g.defp(g.t1) == (1, 0), '빈 거점')
    # 공격 전투력: 명령을 받은 우리 군대·영주·플레이어만
    g = G(vm); att = lambda: (vm.run('omcs_sg_att', g.t1, g.w.psf), vm.regs[0])[1]; check(att() == 0, '아무도 없음'); g.w.a(0, C.A_CMD, CMD); g.w.a(0, C.A_TARGET, g.t1); g.move(35); pw = g.power(); check(att() == pw, '거리 5'); g.move(34); check(att() == 0, '거리 6'); g.move(40); g.w.a(0, C.A_CMD, JOIN); check(att() == pw, '참여'); g.w.a(0, C.A_CMD, 3); check(att() == 0, '순찰'); g.w.a(0, C.A_CMD, CMD); g.w.a(0, C.A_TARGET, g.c); check(att() == 0, '다른 거점'); g.w.a(0, C.A_TARGET, g.t1); vm.parties[g.p]['att'] = g.sh; check(att() == 0, '거점 안'); g.move(40); vm.party_fac[g.p] = ALLY; check(att() == 0, '다른 세력'); vm.party_fac[g.p] = g.w.psf
    l = g.lord(38); vm.run('oso_op_power', l); lp = vm.regs[0]; check(att() == pw + lp, '영주'); vm.parties[l]['slots'][4] = 4; check(att() == pw, '공성이 아닌 영주'); vm.parties[l]['slots'].update({4: 1, 5: g.c}); check(att() == pw, '다른 거점의 영주'); vm.parties[l]['slots'][5] = g.t1; vm.pos[l] = 46; check(att() == pw, '먼 영주'); vm.pos[l] = 45; check(att() == pw + lp, '영주 거리 5'); vm.party_fac[l] = ALLY; check(att() == pw, '다른 세력 영주')
    g.slot(g.t1, X, vm.mainp); vm.pos[vm.mainp] = 41; vm.members[vm.mainp] = {g.w.sol: 20}; vm.run('oso_op_power', vm.mainp); x = vm.regs[0]; check(att() == pw + x and x > 0, '포위한 플레이어'); vm.pos[vm.mainp] = 46; check(att() == pw, '먼 플레이어')
    for who, want in ((-1, 0), ('me', 1), ('foe2', 2), ('player', 1), ('dead', 0)):
        g = G(vm); e = g.foe(40, fac=FOE2); pid = {'me': g.p, 'foe2': e, 'player': vm.mainp, 'dead': e}.get(who, -1)
        if who == 'dead':
            vm.parties[e]['active'] = False
        g.slot(g.t1, X, pid); vm.run('omcs_sg_who', g.t1, g.w.psf); check(vm.regs[0] == want and vm.regs[1] == pid, f'포위한 쪽 {who}')


def order_tests(vm):
    # 내릴 수 있는 조건: 국가 상태, 목표
    for m, a, b in (('king', 0, 0), ('vassal', 8, 0), ('merc', 8, 9), ('free', 8, 9)):
        g = G(vm); g.mode(m); vm.run('omcs_order_check', 0, CMD); x = vm.regs[0]; vm.run('omcs_order_check', 0, JOIN); check((x, vm.regs[0]) == (a, b), f'국가 상태 {m} {x} {vm.regs[0]}')
    g = G(vm)
    for nm, t, want in (('적 도시', g.t1, 0), ('적 성', g.c, 0), ('우리 도시', g.t2, 7), ('마을', g.v, 7), ('요새', g.sh, 7), ('없음', 0, 7)):
        g = G(vm); check(g.set(CMD, t) == want, f'공략 목표 {nm}: {vm.regs[0]}')
    g = G(vm); vm.party_fac[g.t1] = ALLY; check(g.set(CMD, g.t1) == 7, '중립 도시'); g = G(vm); e = g.foe(40, fac=FOE2); g.slot(g.t1, X, e); check(g.set(CMD, g.t1) == 7, '남이 포위한 곳'); check(g.set(JOIN, g.t1) == 7, '남의 포위에는 참여하지 않음'); g.slot(g.t1, X, -1); check(g.set(JOIN, g.t1) == 7, '포위가 없음'); g.slot(g.t1, X, g.lord(40)); check(g.set(JOIN, g.t1) == 0 and g.state() == (JOIN, 2), '영주의 포위에 참여'); g = G(vm); g.slot(g.t1, X, vm.mainp); check(g.set(JOIN, g.t1) == 0, '플레이어의 포위에 참여')
    # 접근 → 포위 시작
    g = G(vm); check(g.set(CMD, g.t1) == 0 and g.state() == (CMD, 2) and g.q() == (1, g.t1, 0) and g.slot(g.t1) == -1, f'접근 {g.state()} {g.q()}'); g.move(37); g.hours(); check(g.slot(g.t1) == -1 and g.q()[0] == 1, '거리 3은 아직'); g.move(38); g.hours(); check(g.slot(g.t1) == g.p and g.slot(g.t1, 64) == vm.hours and g.slot(g.t1, 35) == 5 and g.state() == (CMD, 6) and g.q()[0] == 0 and g.q()[2] == 0 and (g.ps(4), g.ps(5)) == (1, g.t1) and g.said('포위를 시작했습니다'), f'포위 {g.state()} {g.slot(g.t1)}')
    h = g.slot(g.t1, 64); g.move(44); g.hours(); check(g.state() == (CMD, 6) and g.slot(g.t1, 64) == h and g.q()[0] == 0, '거리 5 안이면 계속 포위'); g.move(46); g.hours(); check(g.state() == (CMD, 2) and g.q() == (1, g.t1, 0), '멀어지면 다시 다가감')
    # 전투력 경계와 기다림
    g = G(vm); g.set(CMD, g.t1); g.move(40); pw, d = g.power(), g.defp(g.t1)[0]; vm.s('omcs_c_sg_need', pw * 100 // d); g.hours(); check(g.slot(g.t1) == g.p, '포위 경계')
    g = G(vm); g.set(CMD, g.t1); g.move(40); vm.s('omcs_c_sg_need', pw * 100 // d + 1); g.hours(); check(g.slot(g.t1) == -1 and g.state() == (CMD, 2) and g.said('앞에서 기다립니다') and g.q()[0] == 0, '모자라면 기다림'); k = len(vm.msgs); g.hours(3); check(len(vm.msgs) == k, '기다림 알림은 한 번')
    # 두 군대를 합산: 모자라던 군대가 둘이 되면 포위
    p2 = g.mk(1, 0); g.w.a(1, AI.A_STANCE, 0); check(g.set(CMD, g.t1, 0, 1) == 0, '둘째 명령'); g.move(41, 1); g.hours(); check(g.slot(g.t1) == g.p and g.state(1) == (CMD, 6) and g.state() == (CMD, 6), f'합산 {g.slot(g.t1)} {g.state(1)}'); check((g.ps(4, 1), g.ps(5, 1)) == (1, g.t1), '둘째도 공성 표시')
    # 남이 먼저 포위하면 기다림
    g = G(vm); g.set(CMD, g.t1); e = g.foe(40, fac=FOE2); g.slot(g.t1, X, e); g.move(40); g.hours(); check(g.slot(g.t1) == e and g.state() == (CMD, 2) and g.q()[0] == 0, '남의 포위 앞에서 기다림'); vm.parties[e]['active'] = False; g.hours(); check(g.slot(g.t1) == g.p, '남이 사라지면 포위')
    # 강습: 시간과 전투력
    g = G(vm); g.set(CMD, g.t1); g.move(40); g.hours(); vm.s('omcs_c_sg_assault', 100); g.hours(23); check(g.q()[0] == 0, '24시간 전'); g.hours(1); check(g.q() == (4, g.t1, 0) and g.ps(8) == 1 and vm.parties[g.p]['flag'] == 1 and g.said('강습을 시작합니다'), f'강습 {g.q()}')
    pw, d = g.power(), g.defp(g.t1)[0]
    for delta, want in ((0, 4), (1, 0)):
        g = G(vm); g.set(CMD, g.t1); g.move(40); g.hours(); vm.s('omcs_c_sg_assault', pw * 100 // d + delta); g.hours(25); check(g.q()[0] == want, f'강습 전투력 경계 {delta}')
    # 강습 중: 붙지 않으면 6시간 뒤 되돌리고 다시 센다. 전투 중에는 손대지 않는다
    g = G(vm); g.set(CMD, g.t1); g.move(40); g.hours(); vm.s('omcs_c_sg_assault', 100); g.hours(24); t0 = vm.hours; g.hours(5); check(g.q()[0] == 4 and g.ps(8) == 1, '5시간은 그대로'); g.hours(1); check(g.q()[0] == 0 and g.ps(8) == 0 and g.slot(g.t1, 64) == vm.hours == t0 + 6 and vm.parties[g.p]['flag'] == 0, f'6시간에 되돌림 {g.q()}'); g.hours(23); check(g.q()[0] == 0, '다시 셈'); g.hours(1); check(g.q()[0] == 4, '두 번째 강습'); vm.parties[g.p]['battle'] = g.t1; vm.parties[g.p]['beh'] = 77; g.hours(9); check(g.q()[0] == 77, '전투 중'); vm.parties[g.p]['battle'] = -1; g.hours(); check(g.q()[0] == 0 and g.ps(8) == 0, '물리쳐진 뒤')
    # 함락: 공로, 상태 정리, 명령 끝
    for st in ('포위', '강습'):
        g = G(vm); g.set(CMD, g.t1); g.move(40); g.hours(); vm.s('omcs_c_sg_assault', 100)
        if st == '강습':
            g.hours(24)
        g.slot(g.t1, X, -1); vm.party_fac[g.t1] = g.w.psf; check(g.w.val() == 0 and g.state()[0] == CMD, '무결성이 함락 마무리를 가로채지 않음'); n = g.w.c(0, M.C_SIEGE); g.hours(); check(g.w.c(0, M.C_SIEGE) == n + 1 and g.state() == (0, 0) and g.said('함락에 공을') and g.ps(8) == 0 and g.ps(4) == 0 and vm.parties[g.p]['flag'] == 0 and vm.lifted == 0 and g.q()[0] == 0, f'함락 {st} {g.state()}'); g.hours(); check(g.w.c(0, M.C_SIEGE) == n + 1, '공로는 한 번')
    # 함락·평화 뒤에도 엔진이 그 거점을 전투 상대로 돌려주면 전투로 치지 않는다
    for nm, fn, won in (('함락', lambda: (vm.party_fac.update({g.t1: g.w.psf}), vm.relation.update({(g.w.psf, g.w.psf): -100})), 1), ('평화', lambda: vm.relation.update({(g.w.psf, FOE): 0, (g.w.pf, FOE): 0}), 0), ('우호', lambda: vm.relation.update({(g.w.psf, FOE): 5, (g.w.pf, FOE): 5}), 0)):
        g = G(vm); g.set(CMD, g.t1); g.move(40); g.hours(); vm.s('omcs_c_sg_assault', 100); g.hours(24); vm.parties[g.p]['battle'] = g.t1; g.hours(); check(g.state()[0] == CMD, '전투 중에는 그대로'); fn(); vm.run('omcs_sg_check', 0); check(vm.regs[0] == 0, f'남은 전투 상대 {nm}: 명령'); g.hours(); check(g.state()[0] == 0 and g.q()[0] == 0 and g.w.c(0, M.C_SIEGE) == won, f'남은 전투 상대 {nm} {g.state()}')
    vm.relation.pop((g.w.psf, g.w.psf), None)
    for opp, want in ((-1, -1), (0, 0), (g.t1, 'self'), (1999, 1999)):
        g = G(vm); vm.parties[g.p]['battle'] = opp; vm.run('omcs_sg_battle', g.p); check(vm.regs[0] == (opp if want == 'self' else want), f'전투 상대 {opp}')
    g = G(vm); g.set(CMD, g.t1); vm.party_fac[g.t1] = g.w.psf; g.hours(); check(g.w.c(0, M.C_SIEGE) == 0 and g.state()[0] == 0, '가는 길에 함락되면 공로 없음')
    # 승산이 없어지면 푼다(필요의 절반 미만)
    for delta, want in ((0, 1), (1, 0)):
        g = G(vm); g.set(CMD, g.t1); g.move(40); g.hours(); pw, d = g.power(), g.defp(g.t1)[0]; vm.s('omcs_c_sg_need', pw * 200 // d + delta); g.hours(); check((g.slot(g.t1) == g.p) == bool(want) and (g.state()[0] == CMD) == bool(want) and vm.lifted == 1 - want and g.said('승산이 없어') != bool(want), f'해제 경계 {delta} {vm.lifted}')
    # 정확한 경계: 수비 전투력을 정해 놓고
    real = vm.run

    def fixed(d):
        def run(name, *a):
            real(name, *a)
            if name == 'omcs_sg_def':
                vm.regs[0] = d
        vm.run = run
    for what, mul, add, want in (('포위', 1, 0, 1), ('포위', 1, 1, 0), ('강습', 1, 0, 4), ('강습', 1, 1, 0), ('해제', 2, 0, 1), ('해제', 2, 1, 0)):
        g = G(vm); g.set(CMD, g.t1); g.move(40); pw = g.power(); vm.s('omcs_c_sg_need', 100 if what != '강습' else 50); vm.s('omcs_c_sg_assault', 100 if what == '강습' else 1000)
        if what != '포위':
            g.hours()
        fixed(pw * mul + add); g.hours(1 if what != '강습' else 25); vm.run = real; check((g.q()[0] if what == '강습' else int(g.slot(g.t1) == g.p)) == want, f'정확한 경계 {what} {add}')
    # 평화·국가 상태·취소·다른 명령이면 해제
    def peace():
        vm.relation[(g.w.psf, FOE)] = vm.relation[(g.w.pf, FOE)] = 0
    for nm, fn, lost in (('평화', peace, 1), ('봉신', lambda: g.mode('vassal'), 1), ('무소속', lambda: g.mode('free'), 1), ('취소', lambda: vm.run('omcs_order_stop', 0), 0), ('순찰', lambda: g.set(3, g.t2, 5), 0), ('후퇴', lambda: g.set(13), 0), ('다른 거점', lambda: g.set(CMD, g.c), 0)):
        g = G(vm); g.set(CMD, g.t1); g.move(40); g.hours(); check(g.slot(g.t1) == g.p, '준비'); fn(); g.hours(); check(g.slot(g.t1) == -1 and vm.lifted == 1 and g.ps(8) == 0, f'해제 {nm} {g.slot(g.t1)} {vm.lifted}'); check(not lost or g.state()[0] == 0 and g.said('명령 목표가'), f'명령 끝 {nm}')
    g = G(vm); g.set(CMD, g.t1); g.move(40); g.hours(); check(g.set(CMD, g.t1) == 0 and vm.lifted == 0 and g.slot(g.t1) == g.p and g.state()[1] in (2, 6), '같은 명령은 포위를 풀지 않음'); g.hours(); check(g.state() == (CMD, 6), '계속 포위'); check(g.set(4, g.t1) == 7 and g.slot(g.t1) == g.p and vm.lifted == 0 and g.state()[0] == CMD, '거부된 명령은 포위를 풀지 않음')
    # 포위를 이끌던 군대가 빠지면 다른 군대가 잇는다
    g = G(vm); g.mk(1, 0); g.w.a(1, AI.A_STANCE, 0); g.set(CMD, g.t1); g.set(CMD, g.t1, 0, 1); g.move(40); g.move(41, 1); g.hours(2); p2 = g.w.a(1, 0); vm.run('omcs_order_stop', 0); check(g.slot(g.t1) == p2 and vm.lifted == 0, f'이어받음 {g.slot(g.t1)}'); g.hours(); check(g.state(1) == (CMD, 6), '이어서 포위'); g.move(46, 1); g.move(40); g.set(CMD, g.t1); g.slot(g.t1, X, g.p); vm.run('omcs_order_stop', 0); check(g.slot(g.t1) == -1 and vm.lifted == 1, '먼 군대에는 넘기지 않음')
    g = G(vm); g.mk(1, 0); g.w.a(1, AI.A_STANCE, 0); g.set(CMD, g.t1); g.set(CMD, g.t1, 0, 1); g.move(40); g.move(41, 1); g.hours(2); vm.parties[g.p]['active'] = False; g.hours(); check(g.slot(g.t1) == g.w.a(1, 0), '이끌던 군대가 전멸하면 둘째가 다시 포위')
    # 공성 중 명령 검사: 포위 중에는 명령을 바꿀 수 있고 해산은 거부, 전투 중에는 모두 거부
    g = G(vm); g.set(CMD, g.t1); g.move(40); g.hours(); vm.run('omcs_sg_check', 0); a = vm.regs[0]; vm.run('omcs_cmd_check', 0); check((a, vm.regs[0]) == (0, 2), '포위 중 검사'); vm.run('omcs_cmd_home', 0, C.CMD_DISBAND); check(vm.regs[0] == 2 and g.state()[0] == CMD, '포위 중 해산 거부'); vm.parties[g.p]['battle'] = g.t1; vm.run('omcs_sg_check', 0); check(vm.regs[0] == 2, '강습 중 거부'); g.w.lord(0); vm.run('omcs_sg_check', 0); check(vm.regs[0] == 2, '영주도 전투 중 거부'); vm.parties[g.p]['battle'] = -1; vm.run('omcs_sg_check', 0); check(vm.regs[0] == 0, '영주도 명령'); vm.run('omcs_cmd_home', 0, C.CMD_DISBAND); check(vm.regs[0] == 4, '영주 해산 거부')


def join_tests(vm):
    # 영주의 포위에 참여: 접근 → 합류 → 영주가 강습하면 함께 → 함락
    for m in ('king', 'vassal'):
        g = G(vm); g.mode(m); fac = g.w.psf if m == 'king' else ALLY; g.hours(); l = g.lord(40, fac=fac); g.slot(g.t1, X, l); check(g.set(JOIN, g.t1) == 0 and g.q() == (1, g.t1, 0), f'참여 접근 {m} {vm.regs[0]}'); g.move(38); g.hours(); check(g.state() == (JOIN, 7) and g.q()[0] == 0 and (g.ps(4), g.ps(5)) == (1, g.t1) and g.slot(g.t1) == l, f'합류 {m} {g.state()}'); g.hours(40); check(g.q()[0] == 0 and g.slot(g.t1) == l, '영주가 정하기 전에는 강습하지 않음'); vm.parties[l]['slots'][8] = 1; g.hours(); check(g.q() == (4, g.t1, 0) and g.ps(8) == 1, f'함께 강습 {m}'); vm.parties[l]['slots'][8] = 0; g.hours(6); check(g.q()[0] == 0 and g.ps(8) == 0, '강습이 그치면 되돌림'); vm.parties[l]['battle'] = g.t1; g.hours(); check(g.q()[0] == 4, '이미 싸우는 영주와 함께'); g.slot(g.t1, X, -1); vm.party_fac[g.t1] = fac; g.hours(); check(g.w.c(0, M.C_SIEGE) == 1 and g.state() == (0, 0), f'함락 공로 {m}')
    g = G(vm); l = g.lord(40); g.slot(g.t1, X, l); g.set(JOIN, g.t1); g.move(39); g.hours(); g.slot(g.t1, X, -1); g.hours(); check(g.state()[0] == 0 and g.said('공성전이 끝났습니다'), '포위가 풀리면 끝'); g = G(vm); l = g.lord(40); g.slot(g.t1, X, l); g.set(JOIN, g.t1); e = g.foe(40, fac=FOE2); g.slot(g.t1, X, e); g.hours(); check(g.state()[0] == 0, '남의 포위가 되면 끝'); g = G(vm); l = g.lord(40); g.slot(g.t1, X, l); g.set(JOIN, g.t1); g.mode('free'); g.hours(); check(g.state()[0] == 0, '무소속이 되면 끝')
    # 플레이어의 포위: 강습은 전투 참가가 부르므로 기다린다
    g = G(vm); g.slot(g.t1, X, vm.mainp); vm.pos[vm.mainp] = 40; vm.parties[vm.mainp]['battle'] = g.t1; check(g.set(JOIN, g.t1) == 0, '플레이어 포위'); g.move(40); g.hours(3); check(g.state() == (JOIN, 7) and g.q()[0] == 0, '플레이어 곁에서 기다림')
    # 우리 군대의 포위에 다른 군대가 참여, 강습을 함께
    g = G(vm); g.mk(1, 0); g.w.a(1, AI.A_STANCE, 0); g.set(CMD, g.t1); g.move(40); g.hours(); check(g.set(JOIN, g.t1, 0, 1) == 0, '우리 포위에 참여'); g.move(40, 1); vm.s('omcs_c_sg_assault', 100); g.hours(); check(g.state(1) == (JOIN, 7), '합류'); g.hours(23); check(g.q(0)[0] == 4 and g.q(1)[0] == 4, f'함께 강습 {g.q(0)} {g.q(1)}')
    # 동결: 요새로 돌아가고 명령은 남는다
    g = G(vm); g.set(CMD, g.t1); g.move(40); g.hours(); vm.party_fac[g.sh] = g.w.kf; vm.s('omcs_off', 1); g.hours(); check(g.q()[0] == 1 and g.w.a(0, C.A_CMD) == CMD, '동결 귀환')
    # 목록과 안내
    g = G(vm); vm.s('omcs_od_cmd', CMD); lst = lambda: (vm.run('omcs_od_list', 0), [g.d(D.OD_AT + j) for j in range(vm.regs[0])])[1]; got = lst(); check(g.t1 in got and g.c in got and g.t2 not in got and got.index(g.t1) < got.index(g.c), f'공략 목록 {got}'); vm.s('omcs_od_cmd', JOIN); check(lst() == [], '참여할 곳 없음'); g.slot(g.c, X, g.lord(70, obj=g.c)); check(lst() == [g.c], '참여 목록')
    g = G(vm); vm.run('omcs_od_siege', 0, g.t1); a = [vm.regs[k] for k in (1, 2, 3)]; pw, d = g.power(), g.defp(g.t1)[0]; check(a == [pw, d * 150 // 100, d * 200 // 100], f'안내 {a}'); g.set(CMD, g.t1); g.move(40); vm.run('omcs_od_siege', 0, g.t1); check(vm.regs[1] == pw, '이미 붙어 있으면 한 번만')


def auto_tests(vm):
    def new(st=1, **kw):
        g = G(vm, **kw); g.w.a(0, AI.A_STANCE, st); g.w.a(0, A.A_LEFT, 50); return g
    g = new(); g.hours(); check(g.state()[0] == CMD and g.w.a(0, C.A_TARGET) == g.t1 and g.w.a(0, SG.A_SELF) == 1 and g.said('공성에 나섭니다') and g.q() == (1, g.t1, 0) and g.w.a(0, AI.A_GOAL) == 0 and g.state()[1] == 2, f'자율 공성 {g.state()} {vm.msgs[-2:]}'); g.move(40); g.hours(); check(g.slot(g.t1) == g.p, '자율 포위')
    for nm, kw, st, fn in (('균형형', {}, 2, None), ('방어적', {}, 3, None), ('끔', {}, 0, None), ('봉신', dict(king=False), 1, None), ('수비가 강함', dict(n=500), 1, None), ('한계 거리 밖', {}, 1, lambda: vm.s('omcs_c_ai_leash', 39)), ('남이 포위', {}, 1, lambda: [g.slot(t, X, g.foe(40, fac=FOE2)) for t in (g.t1, g.c)])):
        g = new(st, **kw)
        if fn:
            fn()
        g.hours(); check(g.w.a(0, SG.A_SELF) == 0 and g.state()[0] == 0, f'나서지 않음 {nm} {g.state()}')
    for delta, want in ((0, 1), (-1, 0)):      # 표의 필요 전투력 경계
        g = new(); vm.run('omcs_sg_scan'); n = g.d(SG.CT_N); pw = g.power(); [vm.tslots.update({(g.w.s3, SG.CT_D + k): pw - delta}) for k in range(n)]; vm.run('omcs_sg_auto', 0, g.p, pw); check(n >= 2 and vm.regs[0] == want, f'자율 경계 {delta} {n}')
    # 가까운 적이 있으면 공성보다 먼저
    g = new(); e = g.foe(33, n=3); g.hours(); check(g.w.a(0, AI.A_GOAL) == 1 and g.w.a(0, AI.A_OBJ) == e and g.state()[0] == 0, '적군 공격이 먼저')
    # 참여: 균형형도, 가까운 포위에
    for st in (1, 2, 3):
        g = new(st); g.slot(g.t1, X, g.lord(40)); vm.s('omcs_c_sg_assault', 100000); g.hours(); check((g.state()[0] == JOIN) == (st < 3) and (g.w.a(0, SG.A_SELF) == 1) == (st < 3), f'자율 참여 {st} {g.state()}')
    g = new(3); g.slot(g.t1, X, g.lord(40)); g.mk(1, 0); g.w.a(1, AI.A_STANCE, 2); vm.run('omcs_sg_scan'); check(g.d(SG.CT_N) > 0, '다른 군대가 만든 표'); vm.run('omcs_sg_auto', 0, g.p, 100000); check(vm.regs[0] == 0, '방어적은 표가 있어도 나서지 않음')
    for pos, want in ((0, 1), (-1, 0)):      # 거리 40 경계
        g = new(2); vm.run('omcs_sg_scan'); g.slot(g.t1, X, g.lord(40)); g.move(pos); vm.run('omcs_sg_scan'); vm.run('omcs_sg_auto', 0, g.p, 100); check(vm.regs[0] == want, f'참여 거리 {pos}')
    g = new(2, king=False); g.hours(); g.slot(g.t1, X, g.lord(40, fac=ALLY)); g.move(30); g.hours(); check(g.state()[0] == JOIN, f'봉신의 자율 참여 {g.state()}')
    # 스스로 나선 공성은 위험이나 손실 하나만 넘어도 그만둔다(직접 명령은 둘 다)
    for self_, danger, loss in ((1, 1, 0), (1, 0, 1), (0, 1, 0), (0, 0, 1)):
        g = new(1 if self_ else 0); g.hours() if self_ else g.set(CMD, g.t1); check(g.state()[0] == CMD, '준비'); g.move(20)
        if danger:
            g.foe(25, n=600)
        if loss:
            g.w.a(0, A.A_LEFT, 200)
        vm.s('omcs_c_sg_assault', 100000); g.hours(); check((g.state()[0] == CMD) == (not self_), f'자율 공성의 위험·손실 {self_} {danger} {loss}: {g.state()}')
    # 기다려야 하면(전투력이 모자라게 되면) 그만둔다, 성향을 끄면 그만둔다, 직접 명령이 되면 자율 표시가 지워진다
    g = new(); g.hours(); g.move(40); g.garr(g.t1, 300); vm.s('omcs_c_sg_assault', 100000); g.hours(); check(g.state()[0] == 0 and not g.said('앞에서 기다립니다'), '자율은 기다리지 않음'); g = new(); g.hours(); g.move(40); g.hours(); vm.run('omcs_ai_off', 0); check(g.state()[0] == 0 and g.slot(g.t1) == -1 and vm.lifted == 1, '끄면 포위를 품'); g = new(); g.set(CMD, g.t1); vm.run('omcs_ai_off', 0); check(g.state()[0] == CMD, '직접 명령은 꺼도 남음'); g = new(); g.hours(); check(g.set(3, g.t2, 5) == 0 and g.w.a(0, SG.A_SELF) == 0, '직접 명령이 자율 표시를 지움')
    # 표: 자율 작전이 필요할 때만
    for st, cmd, want in ((1, 0, 1), (2, 0, 0), (0, 0, 0), (3, 0, 0), (1, 3, 0)):
        g = new(st); g.w.a(0, C.A_CMD, cmd); vm.run('omcs_sg_scan'); check((g.d(SG.CT_N) > 0) == bool(want), f'표 {st} {cmd}')
    g = new(1); p = vm.N['p']; [(vm.parties.setdefault(i, dict(pt=-1, slots={}, pris={})), vm.parties[i]['slots'].update({X: -1}), vm.pos.update({i: 50}), vm.party_fac.update({i: FOE}), vm.members.update({i: {g.w.sol: 5}})) for i in range(p.index('p_town_1'), p.index('p_village_1'))]; vm.run('omcs_sg_scan'); check(g.d(SG.CT_N) == min(SG.CT_MAX, p.index('p_village_1') - p.index('p_town_1')), '표 한도')


def long_tests(vm):
    """여러 군대·영주가 얽힌 200시간: 무결성 0, 포위 칸은 살아 있는 부대나 -1, 병력 총량 불변."""
    rnd = random.Random(9); g = G(vm); vm.s('omcs_budget', 10 ** 9); vm.s('omcs_c_sg_assault', 100)
    for i in range(1, 6):
        g.mk(i, 0); g.w.a(i, AI.A_STANCE, i % 4)
    ce = vm.N['p'].index('p_collective_enemy')

    def total():
        vm.members.pop(ce, None); vm.companions.pop(ce, None); return g.total()
    tot = total(); seen = set()
    for h in range(200):
        i = rnd.randrange(6); r = rnd.random()
        if r < .15:
            g.set(CMD, rnd.choice((g.t1, g.c)), 0, i)
        elif r < .22:
            g.set(JOIN, rnd.choice((g.t1, g.c)), 0, i)
        elif r < .26:
            vm.run('omcs_order_stop', i)
        for k in range(6):
            x = vm.parties[g.w.a(k, 0)]; o = x.get('obj')
            if x.get('beh') in (1, 4) and 'att' not in x and o in vm.pos:
                vm.pos[g.w.a(k, 0)] += max(-5, min(5, vm.pos[o] - vm.pos[g.w.a(k, 0)]))
        g.hours(); check(g.w.val() == 0 and total() == tot, f'연속 {h}')
        for c in (g.t1, g.c):
            s = g.slot(c); seen.add(s); check(s == -1 or vm.parties[s].get('active', True), f'포위 칸 {h} {s}')
            for k in range(6):
                if s == g.w.a(k, 0):
                    check(g.w.a(k, C.A_CMD) in (CMD, JOIN) and g.w.a(k, C.A_TARGET) == c, f'포위 부대의 명령 {h} {k}')
    check(len(seen) > 2, '포위가 실제로 있었음')


def ui_tests(out):
    vm = TC.VM(out); TM.load_items(out, vm); S = {}; T = vm.trp
    for f, name, ops in pa.walk(out):
        if f == 'presentations' and name in U.NEW_PRSNT:
            S.setdefault(name, []).append(ops)
    ov = lambda k: vm.tslots[(T[O.STORE], k)]  # noqa: E731

    def load(n):
        vm.overlays.clear(); vm.ovpos.clear(); vm.ovsize.clear(); vm.ovflag.clear(); vm.ovrow.clear(); vm.next_ov = 0; vm.opened = []; vm.ops(S[n][0]); x = TO.overlaps(vm); check(not x, f'{n} 겹침 {x[:4]}')
        for b in TO.boxes(vm):
            check(b[1] >= 0 and b[2] <= 1000 and b[3] >= 0 and b[4] <= 750, f'{n} 화면 밖 {b}')
        return [o[1] for o in vm.overlays.values() if o[1]]
    click = lambda n, k: vm.ops(S[n][2], ov(k), 0)  # noqa: E731
    B = {n: KO.UO + k for k, (_, n) in enumerate(KO.BTN)}; st = KO.UO + len(KO.BTN); Y = KO.UT; g = G(vm); vm.s('omcs_sel', 0); load(KO.ORDERS); click(KO.ORDERS, B[CMD]); check(vm.opened == [KO.TARGET], '공략 → 목표'); t = load(KO.TARGET); check('목표 고르기: 영지 공략' in t and any('수비 10명, 거리 10' in x for x in t), f'목표 줄 {t}'); click(KO.TARGET, Y); t = load(KO.TARGET); vm.run('omcs_od_siege', 0, g.t1); check(f'전투력 {vm.regs[1]}, 포위에 필요 {vm.regs[2]}, 강습에 필요 {vm.regs[3]}' in t and any(x.startswith(('목표: ', '고른 목표: ')) and 'p_town_1' in x for x in t), f'전투력 안내 {t[-6:]}'); click(KO.TARGET, Y + KO.ROWS + 4); check(g.state() == (CMD, 2) and vm.opened[-1:] == [KO.ORDERS], '명령'); t = load(KO.ORDERS); check(any('현재 명령: 영지 공략' in x for x in t), '명령 표시'); g.move(40); g.hours(); t = load(KO.ORDERS); check('상태: 공성' in t, f'상태 {t[:6]}'); click(KO.ORDERS, B[0]); check(g.state()[0] == 0 and vm.lifted == 1, '포위 중 취소'); load(KO.ORDERS); click(KO.ORDERS, B[JOIN]); t = load(KO.TARGET); check('고를 수 있는 목표가 없습니다.' in t, '참여할 곳 없음')
    for m, n, why in (('vassal', CMD, 8), ('free', JOIN, 9)):
        g = G(vm); g.mode(m); vm.s('omcs_sel', 0); load(KO.ORDERS); click(KO.ORDERS, B[n]); check(vm.overlays[ov(st)][1] == KO.WHY[why] and vm.opened == [], f'거부 {m}')
    g = G(vm); vm.tslots[(T[O.STORE], O.CFG_PAGE_SLOT)] = 6; t = load(U.CONFIG); check('공성과 작전 그룹 (7/10쪽)' in t and all(p[4] in t for p in SG.PARAMS), f'설정 {t}')


def main():
    if TC.SRC is None:
        raise SystemExit('사용: py -I -X utf8 tools/wbmerge/test_omcs_siege.py <체인 출력의 base16>')
    tmp = tempfile.mkdtemp(prefix='omcs_siege_'); out = os.path.join(tmp, 'out'); lay = json.load(open(P.DEF_LAYOUT, encoding='utf-8')); P.build(TC.SRC, out, lay); N0 = TO.load_names(TC.SRC); u, kn = A.units(TC.SRC, N0); TA.UN.extend(u); TA.KNOWN.update(kn)

    def vmof(d):
        vm = TC.VM(d); TM.load_items(d, vm); return vm
    parts = [power_tests, order_tests, join_tests, auto_tests, long_tests]
    for k, (n, f) in enumerate(zip(('전투력', '공략', '참여', '자율', '연속'), parts), 1):
        print(f'[{k}] {n}'); f(vmof(out))
    print('[6] 화면'); ui_tests(out); print('[7] 변이'); quiet[0] = True; n0 = len(bad); full = {**C.scripts(), **A.scripts(TC.SRC, N0), **D.scripts(), **AI.scripts(M.skill_ids(TC.SRC, ['skl_tactics'])['skl_tactics']), **SG.scripts()}
    muts = [('omcs_sg_def', 'val_sub :l3 :l7', 'assign :l99 0', 0), ('omcs_sg_def', 'ge :l0 p_castle_1', 'eq 0 1', 0), ('omcs_sg_def', 'val_max :l1 1', 'assign :l99 0', 0), ('omcs_sg_att', 'eq :l6 :l0', 'eq 0 0', 0), ('omcs_sg_att', '!gt :l10 5', 'eq 0 0', 0), ('omcs_sg_att', '!ge :l8 0', 'eq 0 0', 0), ('omcs_sg_att', 'eq :l9 :l1', 'eq 0 0', 0), ('omcs_sg_att', 'party_slot_eq :l7 4 1', 'eq 0 0', 0), ('omcs_sg_att', 'party_slot_eq :l7 5 :l0', 'eq 0 0', 0), ('omcs_sg_who', 'party_is_active :l2', 'eq 0 0', 0), ('omcs_sg_who', 'eq :l2 p_main_party', 'eq 0 1', 0), ('omcs_sg_who', 'eq :l4 :l1', 'eq 0 0', 0),
            ('omcs_sg_ok', '!eq :l7 2', 'eq 0 0', 1), ('omcs_sg_ok', 'eq :l7 1', 'eq 0 0', 1), ('omcs_sg_ok', '!ge :l6 0', 'eq 0 0', 1), ('omcs_sg_off', f'party_set_slot :l0 {SG.ST} 0', 'assign :l99 0', 1), ('omcs_sg_off', 'party_set_flags :l0 65536 0', 'assign :l99 0', 1), ('omcs_sg_off', f'party_slot_eq :l2 {X} :l0', 'eq 0 0', 1), ('omcs_sg_off', 'gt :l4 0', 'eq 0 1', 1), ('omcs_sg_off', '!gt :l11 5', 'eq 0 0', 1), ('omcs_sg_off', 'call_script lift_siege :l2 1', 'assign :l99 0', 1), ('omcs_order_clear', 'call_script omcs_sg_off :l5 :l6 :l7', 'assign :l99 0', 1),
            ('omcs_sg_run', 'is_between :l9 6 8', 'eq 0 0', 1), ('omcs_sg_run', 'val_add :l13 1', 'assign :l99 0', 1), ('omcs_sg_run', 'eq :l11 0', 'eq 0 1', 1), ('omcs_sg_run', '!eq :l15 1', 'eq 0 1', 2), ('omcs_sg_run', 'gt :l14 :l17', 'ge :l14 :l17', 1), ('omcs_sg_run', 'eq :l15 2', 'eq 0 1', 1), ('omcs_sg_run', 'ge :l21 :l22', 'gt :l21 :l22', 1), ('omcs_sg_run', f'party_set_slot :l4 {SG.AT} :l20', 'assign :l99 0', 1), ('omcs_sg_run', 'call_script village_set_state :l4 5', 'assign :l99 0', 1), ('omcs_sg_run', 'eq :l5 1', 'eq 0 1', 3), ('omcs_sg_run', 'eq :l23 0', 'eq 0 0', 1), ('omcs_sg_run', '!ge :l20 :l25', 'eq 0 0', 1), ('omcs_sg_run', '!ge :l28 :l22', '!gt :l28 :l22', 1), ('omcs_sg_run', 'ge :l20 :l26', 'gt :l20 :l26', 1), ('omcs_sg_run', 'ge :l21 :l27', 'gt :l21 :l27', 1), ('omcs_sg_run', '!eq :l16 p_main_party', 'eq 0 0', 2), ('omcs_sg_run', 'eq :l30 :l4', 'eq 0 1', 2), ('omcs_sg_run', f'party_slot_eq :l16 {SG.ST} 1', 'eq 0 1', 2), ('omcs_sg_run', 'party_set_slot :l1 4 1', 'assign :l99 0', 1), ('omcs_sg_run', 'eq :l16 :l1', 'eq 0 0', 2),
            ('omcs_order_set', 'call_script omcs_sg_off :l8 :l20 :l21', 'assign :l99 0', 1), ('omcs_order_set', 'eq :l12 0', 'eq 0 0', 1), ('omcs_order_set', 'call_script omcs_sg_ok :l8 :l1 :l2', 'assign reg0 1', 1), ('omcs_target_ok', 'eq :l15 0', 'eq 0 0', 1), ('omcs_order_check', f'gt :l5 {C.MODE_VASSAL}', 'eq 0 1', 1), ('omcs_sg_check', '!gt reg0 0', 'eq 0 0', 1), ('omcs_sg_battle', 'eq :l2 :l3', 'eq 0 1', 1), ('omcs_sg_battle', 'ge :l5 0', 'gt :l5 0', 1), ('omcs_sg_battle', 'eq :l4 1', 'eq 0 0', 1),
            ('omcs_sg_scan', '!gt :l13 omcs_c_ai_leash', 'eq 0 0', 3), ('omcs_sg_scan', 'eq :l3 1', 'eq 0 0', 3), ('omcs_sg_scan', f'!ge :l10 {SG.CT_MAX}', 'eq 0 0', 3), ('omcs_sg_scan', 'eq :l8 0', 'eq 0 0', 3), ('omcs_sg_auto', 'ge :l2 :l11', 'gt :l2 :l11', 3), ('omcs_sg_auto', f'!gt :l13 {SG.JOIN_REACH}', 'eq 0 0', 3), ('omcs_sg_auto', 'is_between :l7 1 3', 'eq 0 0', 3), ('omcs_sg_auto', '!ge :l13 :l4', 'ge :l13 :l4', 3), ('omcs_ai_step', 'assign :l23 9', 'assign :l99 0', 3), ('omcs_ai_guard', 'eq :l10 1', 'eq 0 1', 3), ('omcs_ai_guard', 'eq :l10 1', 'eq 0 0', 3), ('omcs_ai_off', 'eq :l4 1', 'eq 0 1', 3), ('omcs_ai_off', 'eq :l4 1', 'eq 0 0', 3)]
    for k, a, b, part in muts:
        if a not in full[k]:
            print('  변이 대상 없음:', k, a); bad.append(f'변이 {k} {a}'); n0 += 1
            continue
        d = os.path.join(tmp, 'm'); old = P.BODIES.get(k); P.BODIES[k] = [b if x == a else x for x in full[k]]; TC.fast(out, d, k)
        if old is None:
            del P.BODIES[k]
        else:
            P.BODIES[k] = old
        caught = False
        try:
            parts[part](vmof(d)); caught = len(bad) > n0
        except (AssertionError, KeyError, IndexError, StopIteration, ValueError, RuntimeError, RecursionError, ZeroDivisionError):
            caught = True
        del bad[n0:]; shutil.rmtree(d, ignore_errors=True)
        if not caught:
            print('  변이를 잡지 못함:', k, a); bad.append(f'변이 {k} {a}'); n0 += 1
    TO.zone_sweep(check, 'test_omcs_siege'); shutil.rmtree(tmp, ignore_errors=True); print('결과:', '통과' if not bad else f'실패 {len(bad)}건'); sys.exit(bool(bad))


if __name__ == '__main__':
    main()
