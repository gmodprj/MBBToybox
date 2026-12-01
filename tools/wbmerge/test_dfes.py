"""중립 세력 국가화(DFES, 18단계) 시험. py -I -X utf8 test_dfes.py [17단계 출력]

1 항등: 바뀌는 파일, 기존 레코드 수·순서, 단순 트리거 수. 2 구간 변환: 순회 방문 목록과 판정 진리표. 3 해석기: 초기화, 건국, 재중립, 위기, 멸망, 쇠퇴,
처형, 재생성 차단, 문화권, 외교, 공격, 정리, 화면. 4 변이: 일부러 고장 낸 스크립트를 3이 잡는다. 5 이중 적용·Modules 출력 거부."""
import os
import shutil
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, '..', 'pctf'))
SRC = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, '..', '..', 'build', 'rv11', 'module')
sys.argv = sys.argv[:1]
import test_oso as TO  # noqa: E402
import omcs_vm as XT  # noqa: E402
import dfes_patch as P  # noqa: E402
import dfes_ranges as R  # noqa: E402
import dfes_data as D  # noqa: E402
import dfes_ui as U  # noqa: E402
from wbfmt import read_lines, load_names, parse_block, TAG_SHIFT  # noqa: E402
from port_items import PortError, OPC  # noqa: E402

bad, quiet = [], [False]


def check(c, m):
    if not c:
        bad.append(m)
        if not quiet[0] and len(bad) <= 30:
            print('  실패:', m)


class VM(TO.VM):
    STUB = {'update_troop_notes', 'update_all_notes', 'add_notification_menu', 'set_player_relation_with_faction', 'village_set_state', 'party_set_ai_state'}

    def reset(self):
        XT.reset(self)
        super().reset()
        self.asked, self.killed, self.tslot6, self.strength, self.hurt, self.health = [], {}, {}, {}, set(), {}

    def run(self, name, *args):
        a = [self.ix(x) for x in args]
        if name in self.STUB:
            self.asked.append((name, *a))
            return
        if name == 'party_calculate_strength':
            self.regs[0] = self.strength.get(a[0], 0)
            return
        if name == 'player_leave_faction':
            self.asked.append((name, *a))
            self.s('players_kingdom', 0)
            return
        if name == 'give_center_to_lord':
            self.parties[a[0]]['slots'][7] = a[1]
            return
        if name == 'create_kingdom_hero_party':
            pid = max([*self.parties, 1000]) + 1
            self.parties[pid] = dict(pt=self.N['pt'].index('pt_kingdom_hero_party'), slots={0: 13}, pris={})
            self.members[pid] = {a[0]: 1}
            self.pos[pid] = self.pos.get(a[1], 0)
            self.party_fac[pid] = self.fac_of[a[0]]
            self.tslots[(a[0], 10)] = pid
            self.s('pout_party', pid)
            return
        super().run(name, *args)

    def extra(self, n, a, v, loc):
        ix = self.ix
        if n == 'store_num_parties_destroyed_by_player':
            self.put(a[0], self.killed.get(ix(v(1)), 0), loc)
        elif n == 'set_relation':
            x, y = ix(v(0)), ix(v(1))
            self.relation[(x, y)] = self.relation[(y, x)] = v(2)
        elif n in ('display_log_message', 'troop_set_note_available', 'faction_set_note_available', 'str_store_faction_name_link', 'str_store_party_name_link', 'str_store_troop_name_link'):
            if n == 'display_log_message':
                self.msgs.append(self.text(a[0]))
            elif n.startswith('str_store'):
                self.strs[v(0)] = n[10:-10] + str(ix(v(1)))
        elif n == 'party_add_template':
            self.asked.append((n, ix(v(0)), ix(v(1))))
        elif n == 'party_count_prisoners_of_type':
            self.put(a[0], self.parties.get(ix(v(1)), {}).get('pris', {}).get(ix(v(2)), 0), loc)
        elif n == 'store_random_in_range':
            self.put(a[0], max(v(1), min(v(2) - 1, self.roll)), loc)
        else:
            return XT.extra(self, n, a, v, loc)
        return True

    def extra_cond(self, n, a, v):
        if n == 'party_template_slot_eq':
            return self.tslot6.get((self.ix(v(0)), v(1)), 0) == v(2)
        return XT.extra_cond(self, n, a, v)
    roll = 0


class G:
    """시험 세계: 도시 t(왕국 1), 성 c(왕국 2), 성 c의 마을 v, 각 영웅 부대."""
    def __init__(self, vm):
        self.vm = vm
        vm.reset()
        vm.roll = 0
        vm.relation = {}
        N = vm.N
        self.fac = lambda n: N['fac'].index('fac_' + n)
        p = N['p'].index
        self.main = p('p_main_party')
        self.t0, self.c0, self.v0, self.mine = p('p_town_1'), p('p_castle_1'), p('p_village_1'), p('p_salt_mine')
        for x in range(self.t0, self.mine):
            vm.parties[x] = dict(pt=-1, slots={54: -1, 7: -1, 61: self.fac('kingdom_1'), 19: self.fac('culture_1')}, pris={})
            vm.party_fac[x] = self.fac('kingdom_1')
            vm.pos[x] = 1000 + x * 10
            vm.members[x] = {}
        vm.parties[self.main] = dict(pt=-1, slots={}, pris={})
        vm.members[self.main] = {}
        vm.pos[self.main] = -5000
        self.S = vm.trp[D.S]
        for k in range(14, 20):
            vm.fslots[(k, 21)] = 0
            vm.fslots[(k, 10)] = k - 8
        for q in (53, 54, 55, 56, 57, 58, 151, 152):
            vm.fslots[(7, q)] = 9000 + q
        vm.day, vm.hours = 100, 2400
        for k, n in enumerate(D.NATIONS):
            for kk in range(14, 20):
                vm.relation[(self.F(k), kk)] = vm.relation[(kk, self.F(k))] = -20
            for t, pt in n['heroes']:
                vm.fac_of[vm.trp[t]] = self.F(k)
        vm.run('dfes_load')
        vm.s('dfes_on', 1)

    def F(self, k):
        return self.vm.N['fac'].index(D.NATIONS[k]['fac'])

    def get(self, k, f):
        return self.vm.tslots.get((self.S, D.BASE + D.W * k + f), 0)

    def put(self, k, f, x):
        self.vm.tslots[(self.S, D.BASE + D.W * k + f)] = x

    def party(self, k, h, at=None):
        vm = self.vm
        t, pt = D.NATIONS[k]['heroes'][h]
        pid = max([*vm.parties, 2000]) + 1
        vm.parties[pid] = dict(pt=vm.N['pt'].index(pt), slots={}, pris={})
        vm.members[pid] = {vm.trp[t]: 1, vm.trp['trp_bandit']: 200}
        vm.party_fac[pid] = self.F(k)
        vm.pos[pid] = vm.pos[at or self.t0]
        vm.strength[pid] = 100000
        return pid

    def hero(self, k, h=0):
        return self.vm.trp[D.NATIONS[k]['heroes'][h][0]]

    def vas(self, k, i=0):
        return self.vm.trp[D.VASSALS[k * D.N_VAS + i]]

    def kill(self, k, h=0):
        vm = self.vm
        t, pt = D.NATIONS[k]['heroes'][h]
        if D.NATIONS[k].get('field'):
            vm.killed[vm.N['pt'].index(pt)] = vm.killed.get(vm.N['pt'].index(pt), 0) + 1
        else:
            vm.tslot6[(vm.N['pt'].index(pt), 6)] = 1
            vm.run('dfes_dead', vm.trp[t])

    def take(self, k, pid, c):
        """원본의 함락 순서: dfes_capture → 이긴 세력을 다시 읽고 → 국가면 거점을 준다."""
        vm = self.vm
        vm.run('dfes_capture', pid, c)
        f = vm.party_fac[pid]
        if vm.fslots.get((f, D.FAC_ON), 0) == 1 or 14 <= f < 20:
            vm.party_fac[c] = f
            vm.parties[c]['slots'][7] = -1
            for v in self.vill.get(c, []):
                vm.party_fac[v] = f
        return f
    vill = {}

    def lose(self, c, f=15):
        self.vm.party_fac[c] = f
        self.vm.parties[c]['slots'][7] = -1
        for v in self.vill.get(c, []):
            self.vm.party_fac[v] = f

    def tick(self, n=1):
        for _ in range(n):
            self.vm.hours += 1
            self.vm.run('dfes_tick')


# ---------------------------------------------------------------- 2. 구간 변환
def ranges(vm):
    C = R.Conv()
    L = lambda i: (17 << TAG_SHIFT) | i  # noqa: E731
    REG = lambda i: (1 << TAG_SHIFT) | i  # noqa: E731
    tf, en = OPC['try_for_range'], OPC['end_try']

    def run(ops):
        vm.ops(ops)
    for lo in (14, 15):
        for on in ((), (25,), (37, 41), tuple(range(25, 44))):
            vm.reset()
            for f in on:
                vm.fslots[(f, 300)] = 1
            body = [[OPC['val_mul'], [REG(0), 64]], [OPC['val_add'], [REG(0), L(0)]]]
            seen = []
            # 방문할 때마다 슬롯에 남긴다
            body = [[OPC['faction_set_slot'], [L(0), 999, 1]], [OPC['val_add'], [REG(0), 1]]]
            ops, ch = C.factions('scripts|x|0', [[tf, [L(0), R.FAC | lo, R.FAC | 20]], *body, [en, []]])
            run(ops)
            seen = sorted(k[0] for k, x in vm.fslots.items() if k[1] == 999)
            check(ch and seen == list(range(lo, 20)) + sorted(on) and vm.regs[0] == len(seen), f'세력 순회 {lo} {on}: {seen}')
    for neg in (0, R.NEG):
        for alt in (None, 0, 1):      # 앞에 or: 조건(거짓·참)
            for x in (-1, 0, 13, 14, 19, 20, 25, 30, 43, 44):
                for on in (0, 1):
                    vm.reset()
                    vm.fslots[(x, 300)] = on
                    vm.regs[1], vm.regs[2] = x, alt or 0
                    t = [[OPC['is_between'] | neg, [REG(1), R.FAC | 14, R.FAC | 20]]]
                    if alt is not None:
                        t = [[OPC['eq'] | R.OR, [REG(2), 1]]] + t
                    ops, _ = C.factions('scripts|x|0', t)
                    want = (14 <= x < 20 or (25 <= x < 44 and on == 1)) != bool(neg) or alt == 1
                    check(vm.cond(ops) == want, f'세력 판정 neg={bool(neg)} alt={alt} x={x} on={on}')
    for b in (120, 130, 140):
        for f in (14, 19, 25, 43):
            vm.reset()
            ops, _ = C.factions('scripts|x|0', [[OPC['store_add'], [L(0), f, b]], [OPC['val_sub'], [L(0), R.FAC | 14]], [OPC['assign'], [REG(0), L(0)]]])
            run(ops)
            check(vm.regs[0] == b + f - 14 + (b * 20 if f >= 25 else 0), f'배열 자리 {b} {f}')
    # 영주: OMCS 모양
    P_ = R.TRP
    for a, b in ((505, 635), (530, 736), (505, 630), (525, 635)):
        vm.reset()
        for t in (3124, 3150, 3189, 3240, 300, 318):
            vm.tslots[(t, 2)] = 2
        hd = [[tf, [L(0), P_ | a, P_ | (b + 60)]], R.op('try_begin'), R.op('ge', L(0), P_ | b), R.op('val_add', L(0), 3124 - b), R.op('end_try'),
              [OPC['ge'] | R.NEG | R.OR, [L(0), P_ | 3124]], R.op('troop_slot_eq', L(0), 2, 2)]
        ops, ch = C.troops('scripts|x|0', hd + [[OPC['troop_set_slot'], [L(0), 999, 1]], [en, []]])
        run(ops)
        seen = sorted(k[0] for k, x in vm.tslots.items() if k[1] == 999)
        check(ch and seen == sorted([300, 318, 3124, 3150, 3189, 3240] + list(range(a, b))), f'영주 순회 {a}~{b}: {len(seen)} {seen[:4]} {seen[-6:]}')
    for neg in (0, 1):
        for x in (299, 300, 318, 319, 504, 505, 634, 635, 3124, 3183, 3184, 3188, 3189, 3240, 3241):
            for s in (0, 2):
                vm.reset()
                vm.tslots[(x, 2)] = s
                vm.regs[1] = x
                A = lambda o: [OPC['is_between'] | o, [REG(1), P_ | 505, P_ | 635]]  # noqa: E731
                B = lambda o: [OPC['is_between'] | o, [REG(1), P_ | 3124, P_ | 3184]]  # noqa: E731
                if neg:
                    t = [A(R.NEG), B(R.NEG | R.OR), [OPC['troop_slot_eq'] | R.NEG, [REG(1), 2, 2]]]
                else:
                    t = [A(R.OR), B(0), A(R.OR), R.op('troop_slot_eq', REG(1), 2, 2)]
                ops, ch = C.troops('scripts|x|0', t)
                want = 505 <= x < 635 or (s == 2 and (3124 <= x < 3184 or 3189 <= x < 3241 or 300 <= x < 319))
                check(ch and vm.cond(ops) == (want != bool(neg)), f'영주 판정 neg={neg} x={x} s={s}')


# ---------------------------------------------------------------- 3. 해석기
def game(vm):
    J = next(i for i, n in enumerate(D.NATIONS) if n['key'] == 'jatu')
    A = next(i for i, n in enumerate(D.NATIONS) if n['key'] == 'advent')
    B = next(i for i, n in enumerate(D.NATIONS) if n['key'] == 'barclay')
    E = next(i for i, n in enumerate(D.NATIONS) if n['key'] == 'heretic')
    # 초기화
    g = G(vm)
    check([vm.g(f'dfes_{k}') for k, *_ in D.CONF] == [d for _, d, *_ in D.CONF], '기본 설정')
    vm.reset()
    vm.run('dfes_load')
    check(vm.g('dfes_on') == 0 and vm.g('dfes_ver') == 1, '처음은 꺼짐')
    check(all(vm.tslots.get((vm.trp[v], 2), 0) == 0 and vm.tslots[(vm.trp[v], 8)] == -1 for v in D.VASSALS), '가신 초깃값')
    # 꺼져 있으면 건국 없음
    g = G(vm)
    vm.s('dfes_on', 0)
    p = g.party(J, 0)
    check(g.take(J, p, g.t0) == g.F(J) and g.get(J, D.STATE) == 0 and vm.party_fac[g.t0] == 15, '꺼짐: 건국하지 않음')
    # 건국
    for k, n in enumerate(D.NATIONS):
        g = G(vm)
        g.vill = {g.t0: [g.v0, g.v0 + 1]}
        ps = [g.party(k, h) for h in range(len(n['heroes']))]
        if n['key'] == 'barclay':
            vm.party_fac[ps[0]] = 2
        f = g.take(k, ps[-1], g.t0)
        F = g.F(k)
        check(f == F and vm.party_fac[g.t0] == F and vm.fslots[(F, 300)] == 1 and g.get(k, D.STATE) == D.NATION and g.get(k, D.HIST) == 1 and g.get(k, D.FDAY) == 100, f'{n["key"]} 건국')
        king = vm.fslots[(F, 11)]
        check(king == (g.vas(k) if n.get('field') else g.hero(k, len(ps) - 1)), f'{n["key"]} 국왕')
        check(all(vm.tslots.get((g.vas(k, i), 2)) == 2 and vm.fac_of[g.vas(k, i)] == F for i in range(4)) and sum(vm.tslots.get((g.vas(k, i), 10), -1) > 0 for i in range(4)) == 2, f'{n["key"]} 가신')
        if not n.get('field'):
            check(all(vm.tslots.get((g.hero(k, h), 2)) == 2 and vm.tslots[(g.hero(k, h), 10)] == ps[h] and vm.parties[ps[h]]['slots'][0] == 13 and vm.party_fac[ps[h]] == F and vm.tslots[(g.hero(k, h), 14)] == F for h in range(len(ps))), f'{n["key"]} 영웅 영주')
        else:
            check(all(vm.tslots.get((g.hero(k, h), 2), 0) == 0 and vm.party_fac[ps[h]] == F for h in range(len(ps))), f'{n["key"]} 야전 영웅')
        check(vm.fslots[(F, 10)] == F and vm.fslots[(F, 41)] == vm.trp['trp_' + n['tiers'][0]] and vm.fslots[(F, 45)] == vm.trp['trp_' + n['tiers'][4]] and vm.fslots[(F, 77)] == vm.N['pt'].index(f'pt_dfes_{n["key"]}_a') and vm.fslots[(F, 55)] == 9055, f'{n["key"]} 문화권')
        T_ = [vm.trp['trp_' + t] for t in n['tiers']]
        want = {**{41 + i: T_[i] for i in range(5)}, 48: T_[0], 49: T_[3], 51: T_[2], 52: T_[2], 21: 0, 4: 0, 5: -1, 8: -1, 99: 500, 64: 0, **{77 + i: vm.N['pt'].index(f'pt_dfes_{n["key"]}_{x}') for i, x in enumerate('abc')},
                **{q: 2400 for q in range(94, 99)}, **{q: 9000 + q for q in (53, 54, 55, 56, 57, 58, 151, 152)}}
        check(all(vm.fslots.get((F, q)) == x for q, x in want.items()), f'{n["key"]} 세력 슬롯 {[q for q, x in want.items() if vm.fslots.get((F, q)) != x]}')
        want = {**{q: -1 for q in (8, 12, 30, 31, 32, 33, 34, 38, 154)}, 2: 2, 14: F, 55: 0, 11: 20000, 18: 30, 19: 30, 48: 0, 49: 0, 52: 1, 13: vm.N['spr'].index('spr_banner_a') + 150 + k}
        for t in [g.vas(k, i) for i in range(4)] + ([] if n.get('field') else [g.hero(k)]):
            check(all(vm.tslots.get((t, q), 0) == x for q, x in want.items()) and vm.tslots[(t, 7)] >= 500, f'{n["key"]} 영주 슬롯 {t} {[q for q, x in want.items() if vm.tslots.get((t, q), 0) != x]}')
        check(vm.tslots[(king, 7)] == 1200 and vm.fslots[(F, 15)] == 411 + 150 + k, f'{n["key"]} 국왕 값')
        if not n.get('field'):
            check(all(vm.parties[q]['slots'].get(i) == x for q in ps for i, x in {0: 13, 4: -1, 5: -1, 8: 0, 30: -1, 68: 2400, 69: 2400, 70: 2400, 71: 2400}.items()) and vm.tslots[(g.hero(k), 28)] == 1 and vm.tslots[(g.vas(k), 28)] == 0, f'{n["key"]} 부대 슬롯')
        check(vm.relation[(F, 15)] == -40 and vm.relation[(F, 16)] == 0 and vm.fslots[(16, 120 + F - 14 + 2400)] == 30 and vm.fslots[(F, 122)] == 30 and vm.fslots.get((15, 120 + F - 14 + 2400), 0) == 0 and vm.relation[(F, 14)] == -20, f'{n["key"]} 외교')
        check(sum(a[0] == 'party_add_template' and a[1] == g.t0 for a in vm.asked) == 16, f'{n["key"]} 주둔군')
        g.tick()
        check(vm.parties[g.t0]['slots'][7] > 0 and vm.parties[g.v0]['slots'][61] == F and vm.parties[g.v0]['slots'][19] == F and vm.parties[g.v0 + 5]['slots'][61] == 15, f'{n["key"]} 마을')
        check(g.get(k, D.TERR) == 1 and g.get(k, D.ALIVE) == len(ps), f'{n["key"]} 집계')
        # 재생성 차단
        for h in range(len(ps)):
            vm.regs[34] = 1
            vm.run('dfes_spawn_ok', g.hero(k, h))
            check(vm.regs[34] == (1 if n.get('field') else 0), f'{n["key"]} 재생성 차단')
    # 두 번째 점령은 건국이 아니다
    g = G(vm)
    p = g.party(J, 0)
    g.take(J, p, g.t0)
    g.take(J, p, g.c0)
    check(g.get(J, D.HIST) == 1 and vm.party_fac[g.c0] == g.F(J), '건국 뒤의 점령')
    # 영웅 없는 부대, 마을, 왕국 부대는 건국하지 않는다
    g = G(vm)
    p = g.party(J, 0)
    del vm.members[p][g.hero(J)]
    vm.parties[p]['pt'] = vm.N['pt'].index('pt_jatu_army')
    g.take(J, p, g.t0)
    check(g.get(J, D.STATE) == 0, '영웅 없는 부대')
    p = g.party(J, 0)
    vm.run('dfes_capture', p, g.v0)
    check(g.get(J, D.STATE) == 0, '마을은 영토가 아님')
    # 재중립화
    g = G(vm)
    g.vill = {g.t0: [g.v0]}
    ps = [g.party(J, 0), g.party(J, 1)]
    F = g.F(J)
    g.take(J, ps[0], g.t0)
    g.tick()
    vm.parties[900 + 1000] = dict(pt=vm.N['pt'].index('pt_kingdom_caravan_party'), slots={}, pris={})
    vm.party_fac[1900] = F
    vm.parties[g.c0]['pris'] = {g.hero(J, 1): 1}
    vm.tslots[(g.hero(J, 1), 8)] = g.c0
    vm.tslots[(g.hero(J, 1), 10)] = -1
    vm.s('players_kingdom', F)
    g.lose(g.t0)
    g.tick()
    check(g.get(J, D.STATE) == D.NEUTRAL and vm.fslots[(F, 300)] == 0 and g.get(J, D.HIST) == 1, '재중립화')
    check(all(vm.tslots[(g.hero(J, h), 2)] == 0 for h in (0, 1)) and vm.parties[ps[0]]['slots'][0] == 0 and vm.parties[ps[0]]['beh'] == 2 and vm.parties[ps[0]].get('active', True), '재중립화: 영웅')
    check(g.hero(J, 1) not in vm.parties[g.c0]['pris'] and vm.tslots[(g.hero(J, 1), 8)] == -1, '재중립화: 포로 해방')
    check(all(vm.tslots[(g.vas(J, i), 2)] == 0 for i in range(4)) and all(not x.get('active', True) for q, x in vm.parties.items() if q > 1000 and any(t in vm.members.get(q, {}) for t in [g.vas(J, i) for i in range(4)])), '재중립화: 가신')
    check(all(vm.relation[(F, kk)] == -20 for kk in range(15, 20)) and vm.fslots[(16, 120 + F - 14 + 2400)] == 0 and vm.fslots[(F, 122)] == 0, '재중립화: 관계')
    check(vm.relation[(F, 13)] == 0 and vm.relation[(F, 14)] == 0 and ('player_leave_faction', 0) in vm.asked and vm.g('players_kingdom') == 0 and not vm.parties[1900].get('active', True), '재중립화: 플레이어·상인')
    check(vm.parties[g.v0]['slots'][61] == 15 and vm.parties[g.v0]['slots'][19] == g.fac('culture_1'), '재중립화: 문화권 복원')
    vm.regs[34] = 1
    vm.run('dfes_spawn_ok', g.hero(J, 1))
    a1 = vm.regs[34]
    vm.regs[34] = 1
    vm.run('dfes_spawn_ok', g.hero(J, 0))
    check((a1, vm.regs[34]) == (1, 0), '재중립화: 부대가 있는 영웅만 재생성 차단')
    # 다시 건국
    g.take(J, ps[0], g.c0)
    check(g.get(J, D.STATE) == D.NATION and g.get(J, D.HIST) == 2 and vm.fslots[(F, 300)] == 1, '다시 건국')
    # 다른 왕국에 넘어간 마을: DFES 국가 사이
    # 위기 → 멸망
    g = G(vm)
    ps = [g.party(J, 0), g.party(J, 1)]
    F = g.F(J)
    g.take(J, ps[0], g.t0)
    g.tick()
    vm.parties[g.t0]['slots'][7] = g.hero(J)
    g.kill(J, 0)
    check(g.get(J, D.STATE) == D.NATION and vm.fslots[(F, 11)] == g.hero(J, 1) and vm.tslots[(g.hero(J), 2)] == 0, '국왕 사망 → 남은 영웅')
    check(vm.parties[g.t0]['slots'][7] not in (-1, g.hero(J)), '죽은 국왕의 거점')
    vm.fslots[(F, 4)] = 2
    g.kill(J, 1)
    check(g.get(J, D.STATE) == D.CRISIS and vm.fslots[(F, 300)] == 1 and vm.fslots[(F, 11)] == g.vas(J) and vm.fslots[(F, 4)] == 0, '국가 위기')
    g.tick(3)
    check(g.get(J, D.STATE) == D.CRISIS and vm.party_fac[g.t0] == F, '위기 존속')
    p = g.party(J, 0)
    vm.parties[p]['pt'] = vm.N['pt'].index('pt_jatu_army')
    del vm.members[p][g.hero(J)]
    g.lose(g.t0)
    g.tick()
    check(g.get(J, D.STATE) == D.EXTINCT and vm.fslots[(F, 300)] == 0 and not vm.parties[p].get('active', True), '위기 → 멸망, 부대 소멸')
    check(sum('멸망' in m for m in vm.msgs) == 1 and not any('다시 중립' in m for m in vm.msgs), '멸망 알림 하나')
    g.take(J, g.party(J, 0), g.t0)
    check(g.get(J, D.STATE) == D.EXTINCT, '멸망은 영구')
    # 국가에서 영토와 영웅을 같은 시간에 잃음
    g = G(vm)
    p = g.party(B, 0)
    g.take(B, p, g.t0)
    vm.tslot6[(vm.N['pt'].index('pt_barclay_rufio'), 6)] = 1
    g.lose(g.t0)
    g.tick()
    check(g.get(B, D.STATE) == D.EXTINCT, '동시 상실 → 멸망')
    # 중립: 쇠퇴(이력 없음)와 멸망(이력 있음)
    for hist, want in ((0, D.DECLINE), (1, D.EXTINCT)):
        g = G(vm)
        g.put(A, D.HIST, hist)
        for h in range(3):
            check(g.get(A, D.STATE) == 0, '영웅이 남은 중립')
            g.kill(A, h)
        check(g.get(A, D.STATE) == want, f'중립 영웅 전멸 이력 {hist}')
    g = G(vm)
    vm.s('dfes_on', 0)
    for h in range(3):
        g.kill(A, h)
    g.tick(30)
    check(g.get(A, D.STATE) == 0 and not vm.msgs, '꺼짐: 쇠퇴 없음')
    # 쇠퇴 정리 확률, 멀리 있는 것만
    for roll, left in ((34, 1), (35, 2)):
        g = G(vm)
        vm.roll = roll
        g.put(A, D.STATE, D.DECLINE)
        q = []
        for d in (0, 100):
            x = g.party(A, 0)
            vm.parties[x]['pt'] = vm.N['pt'].index('pt_adventurers')
            vm.members[x] = {}
            vm.pos[x] = vm.pos[g.main] + d
            q.append(x)
        g.tick(24)
        check(sum(vm.parties[x].get('active', True) for x in q) == left and vm.parties[q[0]].get('active', True), f'쇠퇴 정리 {roll}')
    # 용병단·전투 중인 부대는 남는다
    g = G(vm)
    g.put(A, D.STATE, D.EXTINCT)
    x = g.party(A, 0)
    vm.parties[x]['pt'] = vm.N['pt'].index('pt_player_merc_generic')
    y = g.party(A, 0)
    vm.parties[y]['battle'] = 5
    g.tick(24)
    check(vm.parties[x].get('active', True) and vm.parties[y].get('active', True), '정리 제외')
    g = G(vm)
    g.put(A, D.STATE, D.EXTINCT)
    x = g.party(A, 0)
    vm.parties[x]['pt'] = vm.N['pt'].index('pt_kingdom_hero_party')
    g.tick(24)
    check(not vm.parties[x].get('active', True), '멸망: 영주 틀 부대도 정리')
    # 이단: 아이그림·세 예언자는 플레이어가 무찌르면 사망
    g = G(vm)
    ps = [g.party(E, 0), g.party(E, 1)]
    g.take(E, ps[0], g.t0)
    g.kill(E, 0)
    g.tick()
    check(g.get(E, D.STATE) == D.NATION and g.get(E, D.ALIVE) == 1, '이단 영웅 하나')
    g.kill(E, 1)
    g.tick()
    check(g.get(E, D.STATE) == D.CRISIS, '이단 위기')
    # 켜기 전에 무찌른 횟수는 세지 않는다
    vm.reset()
    vm.killed[vm.N['pt'].index('pt_eyegrim')] = 3
    vm.run('dfes_load')
    vm.run('dfes_alive', E)
    check(vm.regs[0] == 2, '이단 기준선')
    # 플레이어에게 잡힌 영웅
    g = G(vm)
    ps = [g.party(J, 0)]
    vm.parties[g.main]['pris'] = {g.hero(J, 1): 1}
    g.take(J, ps[0], g.t0)
    check(vm.tslots[(g.hero(J, 1), 8)] == g.main and vm.tslots[(g.hero(J, 1), 10)] == -1, '플레이어의 포로 영웅')
    g.lose(g.t0)
    g.tick()
    check(vm.parties[g.main]['pris'].get(g.hero(J, 1)) == 1 and g.get(J, D.STATE) == 0, '재중립화해도 플레이어의 포로는 그대로')
    g = G(vm)
    ps = [g.party(J, 0)]
    vm.parties[g.main]['pris'] = {g.hero(J, 1): 1}
    g.take(J, ps[0], g.t0)
    g.tick()
    check(vm.tslots[(g.hero(J, 1), 8)] == g.main, '잡혀 있는 동안')
    vm.parties[g.main]['pris'] = {}
    g.tick()
    check(vm.tslots[(g.hero(J, 1), 8)] == -1 and vm.tslots[(g.hero(J, 1), 10)] == -1, '플레이어가 풀어 준 영웅')
    # 플레이어 왕국에서 빼앗음
    for own, kk in ((14, 14), (16, 16)):
        g = G(vm)
        vm.s('players_kingdom', kk)
        vm.party_fac[g.t0] = own
        g.take(J, g.party(J, 0), g.t0)
        check(all(vm.relation[(g.F(J), f)] == -40 for f in (13, 14, 63)), f'플레이어 왕국 {own}과 전쟁')
    # DFES 국가끼리
    g = G(vm)
    g.vill = {g.t0: [g.v0]}
    pj, pa = g.party(J, 0), g.party(A, 0)
    g.take(J, pj, g.t0)
    g.take(A, pa, g.c0)
    FJ, FA = g.F(J), g.F(A)
    check(vm.relation[(FA, FJ)] >= 0 and vm.fslots[(FA, 120 + FJ - 14 + 2400)] == 30 and vm.fslots[(FJ, 120 + FA - 14 + 2400)] == 30, '두 신생국의 휴전')
    g.tick()
    vm.party_fac[g.t0] = vm.party_fac[g.v0] = FA
    g.tick()
    check(vm.parties[g.v0]['slots'][61] == FA and g.get(J, D.STATE) == 0, '신생국끼리 점령')
    g.lose(g.t0)
    g.tick()
    check(vm.parties[g.v0]['slots'][61] == 15, '두 번 바뀐 마을도 처음 문화권으로')
    g = G(vm)
    g.take(J, g.party(J, 0), g.t0)
    g.take(A, g.party(A, 0), g.t0)
    check(vm.relation[(g.F(A), g.F(J))] == -40, '신생국에게서 빼앗으면 전쟁')
    # 공격: 시작일, 확률, 거리, 전력, 포위된 곳, 관계
    def aim(**kw):
        g = G(vm)
        vm.relation.update({(g.F(J), kk): kw.get('rel', -20) for kk in range(14, 20)})
        p = g.party(J, 0)
        vm.day, vm.roll = kw.get('day', 100), kw.get('roll', 0)
        vm.pos[p] = vm.pos[g.t0] + kw.get('d', -20)
        vm.strength[p] = kw.get('str', 100000)
        vm.strength[vm.N['p'].index('p_garrison_plus_lords')] = 50000
        vm.parties[g.t0]['slots'][54] = kw.get('sg', -1)
        if kw.get('state'):
            g.put(J, D.STATE, kw['state'])
        if kw.get('battle'):
            vm.parties[p]['battle'] = 7
        g.tick(6)
        return g, p
    g, p = aim()
    check(g.get(J, D.TGT) == g.t0, '공격 목표')
    for kw in (dict(day=59), dict(roll=15), dict(d=-90), dict(str=60000), dict(rel=0), dict(state=D.DECLINE), dict(battle=1)):
        check(aim(**kw)[0].get(J, D.TGT) == 0, f'공격하지 않음 {kw}')
    check(aim(str=60200)[0].get(J, D.TGT) == g.t0, '전력 비율 경계')
    check(aim(sg=99)[0].get(J, D.TGT) not in (0, g.t0), '포위된 곳은 건너뜀')
    g, p = aim()
    g.tick()
    check(vm.parties[p]['beh'] == 1 and vm.parties[p]['obj'] == g.t0, '목표로 이동')
    vm.pos[p] = vm.pos[g.t0] + 2
    g.tick()
    check(vm.parties[p]['beh'] == 4 and vm.parties[g.t0]['slots'][54] == p and ('village_set_state', g.t0, 5) in vm.asked, '포위 시작')
    n0 = len(vm.msgs)
    g.tick()
    check(len(vm.msgs) == n0, '포위 알림 한 번')
    g.take(J, p, g.t0)
    g.tick()
    check(g.get(J, D.STATE) == D.NATION and g.get(J, D.TGT) == 0, '포위 → 건국')
    for why in ('weak', 'peace', 'old', 'dead', 'off', 'other'):
        g, p = aim()
        vm.pos[p] = vm.pos[g.t0] + 2
        if why == 'weak':
            vm.strength[p] = 100
        elif why == 'peace':
            vm.relation[(g.F(J), 15)] = 0
        elif why == 'old':
            vm.day += 16
        elif why == 'dead':
            vm.parties[p]['active'] = False
        elif why == 'off':
            vm.s('dfes_on', 0)
        else:
            vm.parties[g.t0]['slots'][54] = 77
        vm.roll = 99
        g.tick()
        check(g.get(J, D.TGT) == 0, f'공격 포기 {why}')
    # 끈 뒤에도 국가는 판정
    g = G(vm)
    p = g.party(J, 0)
    g.take(J, p, g.t0)
    vm.s('dfes_on', 0)
    g.lose(g.t0)
    g.tick()
    check(g.get(J, D.STATE) == 0 and vm.fslots[(g.F(J), 300)] == 0, '꺼도 국가는 판정(D7)')
    # 세이브를 다시 열어도 그대로
    g = G(vm)
    g.take(J, g.party(J, 0), g.t0)
    vm.s('dfes_day', 7)
    vm.run('dfes_load')
    check(g.get(J, D.STATE) == 1 and vm.g('dfes_day') == 7 and vm.tslots[(g.vas(J), 2)] == 2, '다시 열기')
    # 되돌리기의 세부: 더러운 초깃값에서 시작해 남는 것이 없는지
    g = G(vm)
    F = g.F(J)
    for q in (8, 4, 5, 64):
        vm.fslots[(F, q)] = 77
    for kk in range(14, 20):
        vm.fslots[(kk, 120 + F - 14 + 2400)] = vm.fslots[(F, 106 + kk)] = 9
    vm.tslots.update({(g.vas(J), 55): 5})
    ps = [g.party(J, 0), g.party(J, 1)]
    vm.party_fac[ps[1]] = 2
    for i in range(3):
        g.put(J, D.TGT + i, 55)
    vm.roll = 33
    g.take(J, ps[0], g.t0)
    check([vm.fslots[(F, q)] for q in (8, 4, 5, 64)] == [-1, 0, -1, 0] and vm.fslots[(15, 120 + F - 14 + 2400)] == 0 and vm.fslots[(F, 121)] == 0 and vm.tslots[(g.vas(J), 55)] == 0, '건국: 값 초기화')
    check([g.get(J, D.TGT + i) for i in range(3)] == [0, 0, 0] and g.get(J, D.ROB) == 15 and vm.party_fac[ps[1]] == F and vm.tslots[(g.vas(J), 48)] == 33 == vm.tslots[(g.vas(J), 49)], '건국: 기록')
    check([vm.tslots[(g.vas(J, i), 10)] > 0 for i in range(4)] == [True, True, False, False], '건국: 가신 둘만 부대')
    vp = vm.tslots[(g.vas(J), 10)]
    vm.tslots[(g.vas(J, 3), 8)] = g.c0
    vm.parties[g.c0]['pris'] = {g.vas(J, 3): 1}
    for kk in range(15, 20):
        for b in (120, 130):
            vm.fslots[(F, b + kk - 14)] = 9
        for b in (2520, 2730, 2940):
            vm.fslots[(kk, b + F - 14)] = 9
    vm.parties[ps[0]]['att'] = g.t0
    vm.parties[ps[0]]['slots'][4] = vm.parties[ps[0]]['slots'][5] = 3
    vm.day = 150
    g.lose(g.t0)
    g.tick()
    check([vm.fslots[(F, q)] for q in (8, 4, 11, 21)] == [-1, 0, 0, 0] and g.get(J, D.LDAY) == 150, '재중립: 세력 값')
    check(not any(vm.fslots[(F, b + kk - 14)] for kk in range(15, 20) for b in (120, 130)) and not any(vm.fslots[(kk, b + F - 14)] for kk in range(15, 20) for b in (2520, 2730, 2940)), '재중립: 외교 배열')
    check(not vm.parties[vp].get('active', True) and vm.tslots[(g.vas(J), 10)] == -1 and vm.tslots[(g.vas(J, 3), 8)] == -1 and not vm.parties[g.c0]['pris'] and vm.tslots[(g.hero(J), 28)] == 0, '재중립: 가신 부대·포로')
    check('att' not in vm.parties[ps[0]] and [vm.parties[ps[0]]['slots'][q] for q in (4, 5)] == [0, -1], '재중립: 영웅 부대')
    # 가신이 포로로 플레이어에게 있으면 놓인다, 전투 중인 가신 부대는 없애지 않는다
    g = G(vm)
    g.take(J, g.party(J, 0), g.t0)
    vp = vm.tslots[(g.vas(J), 10)]
    vm.parties[vp]['battle'] = 5
    vm.parties[g.main]['pris'] = {g.vas(J, 2): 1}
    vm.tslots[(g.vas(J, 2), 8)] = g.main
    g.lose(g.t0)
    g.tick()
    check(vm.parties[vp].get('active', True) and vm.parties[vp]['slots'][0] == 0 and not vm.parties[g.main]['pris'] and vm.tslots[(g.vas(J, 2), 8)] == -1, '가신: 전투 중·플레이어의 포로')
    # 거점 나누기
    g = G(vm)
    g.take(J, g.party(J, 0), g.t0)
    for i in range(6):
        vm.party_fac[g.t0 + i] = g.F(J)
    g.tick()
    own = [vm.parties[g.t0 + i]['slots'][7] for i in range(6)]
    check(len(set(own)) == 6 and all(o > 0 for o in own), f'거점을 고르게 나눔 {own}')
    # 문화권 기록은 되돌린 뒤 지워진다(다른 문화권이 되어도 옛 값으로 돌아가지 않음)
    g = G(vm)
    g.vill = {g.t0: [g.v0]}
    g.take(J, g.party(J, 0), g.t0)
    g.tick()
    g.lose(g.t0)
    g.tick()
    vm.parties[g.v0]['slots'].update({61: 16, 19: 8})
    g.tick()
    check([vm.parties[g.v0]['slots'][q] for q in (61, 19)] == [16, 8], '문화권 기록 지움')
    # 플레이어 거점 포위 알림
    for own, fac, want in ((0, 15, 1), (-1, 14, 1), (-1, 15, 0)):
        g, p = aim()
        vm.relation[(g.F(J), fac)] = -20
        vm.party_fac[g.t0] = fac
        vm.parties[g.t0]['slots'][7] = own
        vm.pos[p] = vm.pos[g.t0] + 2
        g.tick()
        check(sum(a[0] == 'add_notification_menu' for a in vm.asked) == want, f'포위 알림 {own} {fac}')
    g, p = aim()
    vm.parties[p]['beh'] = 1
    vm.parties[g.t0]['slots'][54] = 77
    vm.roll = 99
    g.tick()
    check(vm.parties[p]['beh'] == 2, '포기하면 순찰')
    g, p = aim()
    vm.pos[p] = vm.pos[g.t0] + 2
    vm.strength[p] = 100
    vm.roll = 99
    g.tick()
    check(vm.parties[p]['beh'] == 2, '약하면 순찰')
    # 알림 거름: 종류 4개 x DFES 국가 여부 x 플레이어 왕국
    g = G(vm)
    g.take(J, g.party(J, 0), g.t0)
    M = vm.N['menu'].index
    for m in ('truce_expired', 'casus_belli_expired', 'war_declared', 'peace_declared', 'center_lost'):
        for a, b in ((g.F(J), 16), (16, g.F(J)), (16, 17), (g.F(A), 16)):
            for pk in (0, 16, g.F(J)):
                vm.s('players_kingdom', pk)
                vm.tslots.pop((vm.trp['trp_notification_menu_types'], 0), None)
                vm.s('g_infinite_camping', 0)
                TO.VM.run(vm, 'add_notification_menu', M('menu_notification_' + m), a, b)
                want = not (m != 'center_lost' and g.F(J) in (a, b) and pk not in (a, b))
                check((vm.tslots.get((vm.trp['trp_notification_menu_types'], 0), 0) > 0) == want, f'알림 {m} {a} {b} {pk}')
    # 원수: 국왕 → 잡히면 다른 영웅 → 가신 → 없음. 위기에는 없음, 플레이어 원수는 그대로
    g = G(vm)
    F = g.F(J)
    ps = [g.party(J, 0), g.party(J, 1)]
    g.take(J, ps[0], g.t0)
    g.tick()
    check(vm.fslots[(F, 8)] == g.hero(J, 0) and vm.marshall == (ps[0], 1), '원수 = 국왕')
    vm.tslots[(g.hero(J, 0), 8)] = g.c0
    vm.parties[ps[0]]['active'] = False
    g.tick()
    check(vm.fslots[(F, 8)] == g.hero(J, 1) and vm.marshall == (ps[1], 1), '원수 = 다른 영웅')
    vm.tslots[(g.hero(J, 0), 8)] = -1
    vm.parties[ps[0]]['active'] = True
    g.tick()
    check(vm.fslots[(F, 8)] == g.hero(J, 1), '원수는 멀쩡하면 바꾸지 않음')
    for x in ps:
        vm.parties[x]['active'] = False
    g.tick()
    check(vm.fslots[(F, 8)] == g.vas(J), '원수 = 가신')
    vm.fslots[(F, 64)] = 1
    vm.parties[vm.tslots[(g.vas(J), 10)]]['active'] = False
    g.tick()
    check(vm.fslots[(F, 8)] == g.vas(J, 1) and vm.fslots[(F, 64)] == 0, '원수 = 다음 가신')
    vm.tslots[(g.vas(J, 1), 2)] = 0
    g.tick()
    check(vm.fslots[(F, 8)] == -1, '원수 없음')
    vm.fslots[(F, 8)] = 0
    vm.s('players_kingdom', F)
    for x in ps:
        vm.parties[x]['active'] = True
    g.tick()
    check(vm.fslots[(F, 8)] == 0, '플레이어 원수는 그대로')
    vm.s('players_kingdom', 0)
    g.tick()
    check(vm.fslots[(F, 8)] == g.hero(J, 0), '떠난 플레이어 원수는 바꿈')
    for h in (0, 1):
        vm.tslot6[(vm.N['pt'].index(D.NATIONS[J]['heroes'][h][1]), 6)] = 1
    g.tick()
    check(g.get(J, D.STATE) == D.CRISIS and vm.fslots[(F, 8)] == -1 and vm.marshall[1] == 0, '위기에는 원수 없음')
    # 설정 기본값
    vm.run('dfes_reset')
    check(vm.g('dfes_day') == 60 and vm.g('dfes_on') == 1, '기본값 버튼')


def screen(vm, d):
    L = read_lines(os.path.join(d, 'presentations.txt'))
    i = next(k for k, x in enumerate(L) if x.startswith(U.SCREEN + ' '))
    ld, rn, ev = (parse_block(L[i + 1 + k].split(), 1)[0] for k in range(3))
    g = G(vm)
    g.take(0, g.party(0, 0), g.t0)
    vm.ops(ld)
    t = [o[1] for o in vm.overlays.values() if o[1]]
    check('중립' in t and '국가' in t and t.count('중립') == 12 and '1/1' in t and '100일째' in t, f'화면 문구 {t[:12]}')
    ys = [y for k, (x, y) in vm.ovpos.items() if k in vm.overlays]
    check(min(ys) >= 14 and max(ys) <= 700, f'화면 범위 {min(ys)}~{max(ys)}')
    b = vm.tslots[(g.S, U.UI)]
    vm.ops(ev, b, 0)
    check(vm.g('dfes_on') == 0, '체크박스')
    for k, (key, *_rest) in enumerate(D.CONF):
        vm.ops(ev, vm.tslots[(g.S, U.UI + 1 + k)], 77)
        check(vm.g(f'dfes_{key}') == 77, f'설정 {key}')
    vm.ops(ev, vm.tslots[(g.S, U.UI + 10)], 0)
    check(vm.g('dfes_day') == 60 and vm.opened == [U.SCREEN], '기본값')
    vm.closed = False
    vm.ops(ev, vm.tslots[(g.S, U.UI + 11)], 0)
    check(vm.closed, '닫기')


def files(src, out):
    N0, N1 = load_names(src), load_names(out)
    for k in N0:
        check(N1[k][:len(N0[k])] == N0[k], f'{k}: 기존 순서')
    for k, n in dict(trp=53, pt=39, prsnt=1).items():
        check(len(N1[k]) == len(N0[k]) + n, f'{k} 개수')
    for k in ('menu_total_victory', 'menu_captivity_start_wilderness_defeat'):
        b = next(x.split() for x in read_lines(os.path.join(out, 'menus.txt')) if x.split()[:1] == [k])
        ops = parse_block(b, 4)[0]
        w = [i for i, o in enumerate(ops) if o[0] in (OPC['get_achievement_stat'], OPC['set_achievement_stat'])]
        check(w and all(ops[i - 1][0] == OPC['is_between'] and ops[i - 1][1][1:] == [0, 130] for i in w), f'{k} 업적 자리')
    L0, L1 = (read_lines(os.path.join(d, 'conversation.txt')) for d in (src, out))
    ch = [(a.split(), b.split()) for a, b in zip(L0, L1) if a != b and a.startswith('dlga_start:')]
    cond = [str(OPC['troop_slot_eq'] | R.NEG), '3', str((2 << TAG_SHIFT) | N0['var'].index('g_talk_troop')), '2', '2']
    hit = [a for a, b in ch if b[4:9] == cond]
    check(len(hit) >= 60 and all(b[3] == str(int(a[3]) + 1) and b[9:] == a[4:] for a, b in ch if b[4:9] == cond), f'조우 대사 {len(hit)}줄')
    check(N1['trp'].index(D.VASSALS[0]) == R.V0 and len(D.VASSALS) == R.N_V and N1['var'].index('dfes_ver') == P.BASE, '세이브 번호')
    for f in ('simple_triggers.txt', 'triggers.txt', 'factions.txt', 'parties.txt', 'item_kinds1.txt', 'quests.txt', 'strings.txt'):
        a, b = (read_lines(os.path.join(d, f)) for d in (src, out))
        check(len(a) == len(b) and a[:2] == b[:2], f'{f} 줄 수')
        if f not in ('simple_triggers.txt', 'triggers.txt'):
            check(a == b, f'{f} 그대로')
    T0, T1 = (read_lines(os.path.join(d, 'troops.txt')) for d in (src, out))
    check([x for x in T1[2:len(T0) - 1]] == [x for x in T0[2:-1]] or T1[2:2 + 100] == T0[2:102], '기존 병종 그대로')
    i = next(k for k, x in enumerate(T1) if x.startswith(D.VASSALS[0] + ' '))
    check(int(T1[i].split()[4]) & 0x10, '가신은 영웅')


MUT = ['dfes_alive', 'dfes_terr', 'dfes_of_party', 'dfes_hero_party', 'dfes_appoint', 'dfes_dismiss', 'dfes_king', 'dfes_found', 'dfes_fall', 'dfes_extinct', 'dfes_sweep', 'dfes_keep', 'dfes_step', 'dfes_villages', 'dfes_strong', 'dfes_aim', 'dfes_drive', 'dfes_capture', 'dfes_spawn_ok', 'dfes_dead']


def mutate(vm, full):
    """조건 하나를 뒤집거나 대입 하나를 빼서 3이 잡는지 본다."""
    n = live = 0
    alive = []
    flip = {OPC[x] for x in ('eq', 'ge', 'gt', 'is_between', 'troop_slot_eq', 'faction_slot_eq', 'party_slot_eq', 'party_template_slot_eq', 'party_slot_ge')}
    drop = {OPC[x] for x in ('faction_set_slot', 'party_set_slot', 'set_relation', 'party_set_faction', 'party_set_ai_behavior', 'remove_party', 'troop_set_slot')}
    quiet[0] = True
    for s in MUT:
        ops = vm.scripts[s]
        idx = [i for i, o in enumerate(ops) if o[0] & 0x3FFFFFFF in flip | drop]
        for i in idx if full else idx[::7]:
            o = ops[i]
            c = o[0] & 0x3FFFFFFF
            vm.scripts[s] = ops[:i] + ([[o[0] ^ R.NEG, o[1]]] if c in flip else []) + ops[i + 1:]
            bad.clear()
            n += 1
            try:
                game(vm)
            except Exception:      # 해석기 오류도 잡은 것
                bad.append('오류')
            if not bad:
                live += 1
                alive.append((s, i, TO.REV[c], [a if a < 1 << 56 else f'{a >> 56}:{a & 0xFFFFFFFF}' for a in o[1]]))
            vm.scripts[s] = ops
    quiet[0] = False
    bad.clear()
    return n, live, alive


def main():
    tmp = tempfile.mkdtemp(prefix='dfes_')
    out = os.path.join(tmp, 'o')
    try:
        P.build(SRC, out)
        files(SRC, out)
        vm = VM(out)
        ranges(vm)
        game(vm)
        screen(vm, out)
        for src, dst in ((out, os.path.join(tmp, 'x')), (SRC, os.path.join(tmp, 'Modules', 'y'))):
            try:
                P.build(src, dst)
                check(False, '거부해야 하는 입력')
            except PortError:
                pass
        r = len(bad)
        print('기능 시험', '통과' if not r else f'실패 {r}건')
        if not r:
            n, live, alive = mutate(vm, bool(os.environ.get('FULL')))
            print(f'변이 {n}개 중 못 잡은 것 {live}개')
            for a in alive:
                print('   ', a)
        sys.exit(1 if r else 0)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


if __name__ == '__main__':
    main()
