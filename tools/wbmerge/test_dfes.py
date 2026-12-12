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
SRC = sys.argv[1] if len(sys.argv) > 1 else None      # 17단계 뒤(체인 출력의 base17)
sys.argv = sys.argv[:1]
import test_oso as TO  # noqa: E402
import omcs_vm as XT  # noqa: E402
import dfes_patch as P  # noqa: E402
import dfes_ranges as R  # noqa: E402
import dfes_data as D  # noqa: E402
import dfes_ui as U  # noqa: E402
from wbfmt import read_lines, write_lines, load_names, parse_block, block_tokens, TAG_SHIFT  # noqa: E402
from port_items import PortError, OPC  # noqa: E402

bad, quiet = [], [False]


def check(c, m):
    if not c:
        bad.append(m)
        if not quiet[0] and len(bad) <= 30:
            print('  실패:', m)


class VM(TO.VM):
    STUB = {'update_troop_notes', 'update_all_notes', 'add_notification_menu', 'set_player_relation_with_faction', 'village_set_state', 'lift_siege', 'party_set_ai_state', 'diplomacy_start_war_between_kingdoms'}

    def reset(self):
        XT.reset(self)
        super().reset()
        self.asked, self.killed, self.tslot6, self.strength, self.hurt, self.health = [], {}, {}, {}, set(), {}

    def run(self, name, *args):
        a = [self.ix(x) for x in args]
        if name in self.STUB:
            self.asked.append((name, *a))
            return
        if name == 'diplomacy_faction_get_diplomatic_status_with_faction':
            self.regs[0] = self.status.get((a[0], a[1]), 0)
            return
        if name == 'party_get_ideal_size':
            self.regs[0] = 200
            return
        if name == 'cf_reinforce_party':
            self.asked.append((name, a[0]))
            self.members[a[0]][self.trp['trp_bandit']] = self.members[a[0]].get(self.trp['trp_bandit'], 0) + 20
            self.companions[a[0]] = self.companions.get(a[0], 0) + 20
            return
        if name == 'party_calculate_strength':
            self.regs[0] = self.strength.get(a[0], 0)
            return
        if name == 'unique_hero_can_spawn':
            self.regs[34] = int(self.tslot6.get((a[1], 6), 0) == 0 and not any(x['pt'] == a[1] and x.get('active', True) for x in self.parties.values()) and not self.parties[0]['pris'].get(a[0]))
            super().run('dfes_spawn_ok', a[0])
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
                self.msgcol[len(self.msgs):] = [a[1] if len(a) > 1 else None]      # 알림 색(msgs와 같은 길이)
                self.msgs.append(self.text(a[0]))
            elif n.startswith('str_store'):
                self.strs[v(0)] = n[10:-10] + str(ix(v(1)))
        elif n == 'party_template_set_slot':
            self.tslot6[(ix(v(0)), v(1))] = v(2)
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
    status = {}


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
        vm.s('dfes_appear', 0)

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
    check(vm.g('dfes_on') == 0 and vm.g('dfes_ver') == 3 and vm.g('dfes_appear') == 7, '처음은 꺼짐')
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
        check(all(vm.tslots.get((g.vas(k, i), 2)) == 2 and vm.fac_of[g.vas(k, i)] == F for i in range(4)) and sum(vm.tslots.get((g.vas(k, i), 10), -1) > 0 for i in range(4)) == 4, f'{n["key"]} 가신')
        if not n.get('field'):
            check(all(vm.tslots.get((g.hero(k, h), 2)) == 2 and vm.tslots[(g.hero(k, h), 10)] == ps[h] and vm.parties[ps[h]]['slots'][0] == 13 and vm.party_fac[ps[h]] == F and vm.tslots[(g.hero(k, h), 14)] == F for h in range(len(ps))), f'{n["key"]} 영웅 영주')
        else:
            check(all(vm.tslots.get((g.hero(k, h), 2), 0) == 0 and vm.party_fac[ps[h]] == F for h in range(len(ps))), f'{n["key"]} 야전 영웅')
        check(vm.fslots[(F, 10)] == F and vm.fslots[(F, 41)] == vm.trp['trp_' + n['tiers'][0]] and vm.fslots[(F, 45)] == vm.trp['trp_' + n['tiers'][4]] and vm.fslots[(F, 77)] == vm.N['pt'].index(f'pt_dfes_{n["key"]}_a') and vm.fslots[(F, 55)] == 9055, f'{n["key"]} 문화권')
        T_ = [vm.trp['trp_' + t] for t in n['tiers']]
        want = {**{41 + i: T_[i] for i in range(5)}, 48: T_[0], 49: T_[3], 51: T_[2], 52: T_[2], 21: 0, 4: 0, 5: -1, 8: -1, 99: 500, 64: 0, **{77 + i: vm.N['pt'].index(f'pt_dfes_{n["key"]}_{x}') for i, x in enumerate('abc')},
                **{q: 2400 for q in range(94, 99)}, **{q: 9000 + q for q in (53, 54, 55, 56, 57, 58, 151, 152)}}
        check(all(vm.fslots.get((F, q)) == x for q, x in want.items()), f'{n["key"]} 세력 슬롯 {[q for q, x in want.items() if vm.fslots.get((F, q)) != x]}')
        want = {**{q: -1 for q in (8, 12, 30, 31, 32, 33, 34, 38, 154)}, 2: 2, 14: F, 55: 0, 11: 40000, 18: 30, 19: 30, 48: 0, 49: 0, 52: 1, 13: vm.N['spr'].index('spr_banner_a') + 150 + k}
        for t in [g.vas(k, i) for i in range(4)] + ([] if n.get('field') else [g.hero(k)]):
            check(all(vm.tslots.get((t, q), 0) == x for q, x in want.items()) and vm.tslots[(t, 7)] >= 800, f'{n["key"]} 영주 슬롯 {t} {[q for q, x in want.items() if vm.tslots.get((t, q), 0) != x]}')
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
    # 최종 검수 DFES-C01: 재중립화 때 루피오 부대는 틀의 세력(fac_outlaws)으로 돌아가고 다른 영웅 부대는 그대로다
    import dfes_state as DS
    rows = {x.split()[0]: x.split() for x in read_lines(os.path.join(SRC, 'party_templates.txt')) if x.startswith('pt_')}
    for n in D.NATIONS:      # 틀의 세력이 국가 세력과 다른 영웅 부대는 TEMPLATE_FAC에 있는 것뿐이다
        for _, ptn in n['heroes']:
            check(vm.N['fac'][int(rows[ptn][4])] == DS.TEMPLATE_FAC.get(ptn, n['fac']), f'DFES-C01: {ptn} 틀의 세력 {vm.N["fac"][int(rows[ptn][4])]}')
    g = G(vm)
    OUT = vm.N['fac'].index('fac_outlaws')
    p = g.party(B, 0)
    vm.party_fac[p] = OUT
    pj = g.party(J, 0)
    g.take(B, p, g.t0)
    g.take(J, pj, g.c0)
    check(vm.party_fac[p] == g.F(B) and g.get(B, D.STATE) == D.NATION and g.get(J, D.STATE) == D.NATION, f'DFES-C01 준비: 건국하면 루피오 부대가 바클레이 세력 {vm.party_fac[p]}')
    g.lose(g.t0)
    g.lose(g.c0)
    g.tick()
    check(g.get(B, D.STATE) == D.NEUTRAL and vm.parties[p].get('active', True) and vm.party_fac[p] == OUT, f'DFES-C01: 재중립화 뒤 루피오 부대 세력 {vm.party_fac[p]}(fac_outlaws {OUT}이어야 함)')
    check(g.get(J, D.STATE) == D.NEUTRAL and vm.party_fac[pj] == g.F(J), f'DFES-C01: 다른 영웅 부대의 세력은 그대로 {vm.party_fac[pj]}')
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
    # 신생국이 무너지면 다른 중립 세력·신생국과의 관계와 외교 칸도 원래대로
    g = G(vm)
    ps = {k: g.party(k, 0) for k in (J, A)}
    g.take(J, ps[J], g.t0)
    vm.party_fac[g.c0] = g.F(J)
    g.take(A, ps[A], g.c0)
    FJ, FA, FE = g.F(J), g.F(A), g.F(E)
    g.tick()
    for a, b in ((FJ, FA), (FA, FJ)):
        for x in (2520, 2730, 2940):
            vm.fslots[(a, x + b - 14)] = 7
    vm.relation[(FA, FE)] = vm.relation[(FE, FA)] = 33
    check(vm.relation[(FA, FJ)] == -40 and g.get(J, D.STATE) == 1, '신생국의 전쟁')
    g.lose(g.c0)
    g.tick()
    check(g.get(A, D.STATE) == 0 and vm.relation[(FA, FJ)] == vm.relation[(FJ, FA)] == D.KIN[A][J] == -20 and vm.relation[(FA, FE)] == D.KIN[A][E] == -50, '재중립: 세력끼리의 관계')
    check(not any(vm.fslots[(a, x + b - 14)] for a, b in ((FJ, FA), (FA, FJ)) for x in (2520, 2730, 2940)), '재중립: 세력끼리의 외교 칸')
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
    check([vm.tslots[(g.vas(J, i), 10)] > 0 for i in range(4)] == [True] * 4, '건국: 가신 부대')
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
    for i in (1, 2, 3):
        vm.tslots[(g.vas(J, i), 2)] = 0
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
    # 영웅 출현: 간격, 꺼짐, 후보 조건, 자리
    allh = [(k, h) for k, n in enumerate(D.NATIONS) for h in range(len(n['heroes']))]
    pt = lambda k, h: vm.N['pt'].index(D.NATIONS[k]['heroes'][h][1])  # noqa: E731
    out = lambda: [q for q in sorted(vm.parties) if q > 1000]  # noqa: E731
    for r, (k, h) in enumerate(allh):
        g = G(vm)
        vm.roll = 0

        class Roll:      # 첫 무작위(후보)는 r, 다음(자리)은 마지막 칸
            n = 0
        old = vm.extra

        def ex(n, a, v, loc, old=old):
            if n == 'store_random_in_range':
                Roll.n += 1
                vm.put(a[0], r if Roll.n == 1 else v(2) - 1, loc)
                if Roll.n == 1:
                    check(v(2) == len(allh), '후보 수')
                return True
            return old(n, a, v, loc)
        vm.extra = ex
        for q in range(vm.N['p'].index('p_salt_mine'), vm.N['p'].index('p_spawn_points_end') + 1):
            vm.parties.setdefault(q, dict(pt=-1, slots={}, pris={}))
            vm.pos[q] = 5000 + q
        vm.run('dfes_appear_one')
        vm.extra = old
        o = out()
        s0, cnt = D.SPOTS[D.NATIONS[k]['heroes'][h][1]]
        check(len(o) == 1 and vm.parties[o[0]]['pt'] == pt(k, h) and vm.pos[o[0]] == vm.pos[vm.N['p'].index(s0) + cnt - 1] and vm.tslot6[(pt(k, h), 7)] == o[0] and len(vm.msgs) == 1, f'영웅 출현 {k} {h}')
    g = G(vm)
    vm.s('dfes_appear', 3)
    g.tick(71)
    check(out() == [], '간격 전')
    g.tick()
    check(len(out()) == 1, '간격')
    g.tick(72)
    check(len(out()) == 2 and len({vm.parties[q]['pt'] for q in out()}) == 2, '둘째는 다른 영웅')
    for why in ('off', 'zero'):
        g = G(vm)
        vm.s('dfes_appear', 0 if why == 'zero' else 1)
        vm.s('dfes_on', int(why == 'zero'))
        g.tick(48)
        check(out() == [], f'출현 없음 {why}')
    for why in ('dead', 'map', 'slot10', 'player', 'state', 'lord', 'prison', 'cell', 'none'):      # 자투 K'유다만 남기고 조건을 하나씩
        g = G(vm)
        for k, h in allh:
            if (k, h) != (J, 0):
                g.put(k, D.STATE, D.DECLINE) if k != J else vm.tslot6.__setitem__((pt(k, h), 6), 1)
        t = g.hero(J)
        n0 = 0
        if why == 'dead':
            vm.tslot6[(pt(J, 0), 6)] = 1
        elif why == 'map':
            g.party(J, 0)
            n0 = 1
        elif why == 'slot10':
            q = g.party(J, 0)
            vm.parties[q]['pt'] = vm.N['pt'].index('pt_kingdom_hero_party')
            vm.tslots[(t, 10)] = q
            n0 = 1
        elif why == 'player':
            vm.parties[g.main]['pris'] = {t: 1}
        elif why == 'state':
            g.put(J, D.STATE, D.NATION)
        elif why == 'lord':
            vm.tslots[(t, 2)] = 2
        elif why == 'prison':
            vm.tslots[(t, 8)] = g.c0
        elif why == 'cell':      # 최종 검수 DFES-C02: 성 감옥에 든 채 재중립화되어 슬롯 8이 -1인 영웅
            vm.parties[g.c0]['pris'] = {t: 1}
            vm.tslots[(t, 8)] = -1
        vm.run('dfes_appear_one')
        check(len(out()) - n0 == (1 if why == 'none' else 0), f'출현 조건 {why}')
    for why in ('kill', 'map'):      # 이단은 무찌른 횟수와 파티 수
        g = G(vm)
        for k, h in allh:
            if k != E:
                g.put(k, D.STATE, D.DECLINE)
        if why == 'kill':
            g.kill(E, 0)
            g.kill(E, 1)
        else:
            g.party(E, 0)
            g.party(E, 1)
            vm.templates.update({pt(E, 0): 1, pt(E, 1): 1})
        n0 = len(out())
        vm.run('dfes_appear_one')
        check(len(out()) == n0, f'이단 출현 조건 {why}')
    # 1판 세이브를 2판으로: 간격만 기본값
    vm.reset()
    vm.s('dfes_ver', 1)
    vm.s('dfes_day', 9)
    vm.s('dfes_on', 1)
    vm.run('dfes_load')
    check([vm.g('dfes_ver'), vm.g('dfes_appear'), vm.g('dfes_day'), vm.g('dfes_on')] == [3, 7, 9, 1] and [vm.g(f'dfes_{k}') for k, *_ in D.POWER] == [d for _, d, *_ in D.POWER], '1판 세이브')
    vm.s('dfes_appear', 0)
    vm.run('dfes_load')
    check(vm.g('dfes_appear') == 0, '2판은 건드리지 않음')
    review(vm, J, A, E)
    power(vm, J, A, E)
    # 설정 기본값
    vm.run('dfes_reset')
    check(vm.g('dfes_day') == 60 and vm.g('dfes_on') == 1, '기본값 버튼')


def review(vm, J, A, E):
    """2026-12-02 재검수에서 찾은 결함과 화면 조회."""
    M = vm.N['p'].index('p_main_party')
    # 플레이어(번호 0)와 전투 중인 가신 부대·상단은 없애지 않고, 전투가 끝나면 없앤다
    g = G(vm)
    g.take(J, g.party(J, 0), g.t0)
    vp = vm.tslots[(g.vas(J), 10)]
    vm.parties[vp]['battle'] = M
    vm.parties[1900] = dict(pt=vm.N['pt'].index('pt_kingdom_caravan_party'), slots={}, pris={}, battle=M)
    vm.party_fac[1900] = g.F(J)
    g.lose(g.t0)
    g.tick()
    check(vm.parties[vp].get('active', True) and vm.parties[1900].get('active', True), '플레이어와 전투 중인 부대')
    vm.parties[vp].pop('battle')
    g.tick()
    check(not vm.parties[vp].get('active', True) and vm.tslots[(g.vas(J), 10)] == -1, '전투가 끝난 가신 부대')
    # 수정 지시서 5 DFES-C03: 무너질 때 전투 중이던 상단은 전투가 끝난 뒤의 하루 정리(dfes_sweep)에서 없어진다. 아직 전투 중인 상단, 다른 세력(원본 왕국, 지금 국가인 세력)의 상단은 그대로
    cv = vm.N['pt'].index('pt_kingdom_caravan_party'); act = lambda p: vm.parties[p].get('active', True)  # noqa: E731
    g.take(A, g.party(A, 0), g.c0)
    for p, f, b in ((1901, g.F(J), 5), (1902, 15, None), (1903, g.F(A), None)):
        vm.parties[p] = dict(pt=cv, slots={}, pris={}, **({'battle': b} if b is not None else {})); vm.party_fac[p] = f
    check(g.get(J, D.STATE) == D.NEUTRAL and g.get(A, D.STATE) == D.NATION and act(1900) and 'battle' in vm.parties[1900], f'DFES-C03 준비: 무너진 세력 {g.get(J, D.STATE)}, 국가 {g.get(A, D.STATE)}')
    g.tick(25); check(act(1900) and act(1901), 'DFES-C03: 전투 중인 상단은 정리에서 건드리지 않는다')
    vm.parties[1900].pop('battle'); g.tick(25)
    check(not act(1900), 'DFES-C03: 무너질 때 전투 중이던 상단이 전투가 끝난 뒤의 정리에서 지워져야 한다')
    check(act(1901) and act(1902) and act(1903), f'DFES-C03: 아직 전투 중인 상단·다른 세력의 상단은 그대로 {[act(p) for p in (1901, 1902, 1903)]}')
    vm.parties[1901].pop('battle'); g.tick(25); check(not act(1901) and act(1902) and act(1903), 'DFES-C03: 나중에 전투가 끝난 상단도 다음 정리에서')
    # 수정 지시서 5 DFES-C04: AI 부대의 포로인 가신(원본의 포로 칸 = 병종 슬롯 8)이 있을 때 건국하면 그 가신의 부대를 새로 만들지 않는다. 포로가 아닌 가신은 그대로 부대를 받는다
    g = G(vm); hp = vm.N['pt'].index('pt_kingdom_hero_party'); v0, v1, v2 = g.vas(J), g.vas(J, 1), g.vas(J, 2)
    vm.parties[1950] = dict(pt=hp, slots={}, pris={v0: 1}); vm.party_fac[1950] = 15; vm.tslots[(v0, 8)] = 1950
    vm.parties[1951] = dict(pt=hp, slots={}, pris={}); vm.party_fac[1951] = 15; vm.tslots[(v2, 8)] = 1951      # 칸만 남고 실제로는 잡혀 있지 않은 가신
    g.take(J, g.party(J, 0), g.t0)
    own = lambda t: [q for q, x in vm.parties.items() if x.get('active', True) and t in vm.members.get(q, {})]  # noqa: E731
    check(g.get(J, D.STATE) == D.NATION, 'DFES-C04 준비: 건국')
    check(own(v0) == [] and vm.tslots[(v0, 10)] == -1, f'DFES-C04: AI 부대의 포로인 가신의 부대가 새로 생겼다 {own(v0)}')
    check(vm.tslots[(v0, 8)] == 1950 and vm.parties[1950]['pris'].get(v0) == 1 and vm.tslots[(v0, 2)] == 2, f'DFES-C04: 포로 칸은 잡은 부대 그대로, 신분은 영주 {vm.tslots[(v0, 8)]}')
    check(len(own(v1)) == 1 and vm.tslots[(v1, 10)] == own(v1)[0] and vm.tslots[(v1, 8)] == -1, f'DFES-C04: 포로가 아닌 가신은 부대를 받는다 {own(v1)}')
    check(len(own(v2)) == 1 and vm.tslots[(v2, 8)] == -1, f'DFES-C04: 포로 칸만 남은(실제로는 잡혀 있지 않은) 가신은 고치기 전처럼 부대를 받는다 {own(v2)}')
    # 남은 가신 부대는 다시 건국할 때 그대로 쓴다(복제하지 않는다)
    g = G(vm)
    g.take(J, g.party(J, 0), g.t0)
    vp = vm.tslots[(g.vas(J), 10)]
    vm.parties[vp]['battle'] = 5
    g.lose(g.t0)
    g.tick()
    g.take(J, g.party(J, 1), g.t0)
    n = sum(g.vas(J) in vm.members.get(q, {}) and x.get('active', True) for q, x in vm.parties.items())
    check(vm.tslots[(g.vas(J), 10)] == vp and n == 1, f'가신 부대 복제 {n}')
    # 감옥에 든 영웅: 건국, 이송, 재중립화, 탈출
    g = G(vm)
    vm.parties[g.c0]['pris'] = {g.hero(J, 1): 1}
    vm.parties[g.c0]['slots'][7] = 0
    vm.party_fac[g.c0] = 14
    g.take(J, g.party(J, 0), g.t0)
    check(vm.tslots[(g.hero(J, 1), 8)] == g.c0 and vm.tslots[(g.hero(J, 1), 10)] == -1, '건국: 감옥의 영웅')
    vm.roll = 0
    vm.run('dfes_mend', J)
    check(vm.parties[g.c0]['pris'].get(g.hero(J, 1)) == 1 and vm.tslots[(g.hero(J, 1), 8)] == g.c0, '플레이어의 감옥에서는 탈출하지 않음')
    g.lose(g.t0)
    g.tick()
    check(vm.parties[g.c0]['pris'].get(g.hero(J, 1)) == 1 and g.get(J, D.STATE) == 0, '재중립화: 플레이어의 감옥은 그대로')
    g = G(vm)
    vm.parties[M]['pris'] = {g.hero(J, 1): 1}
    g.take(J, g.party(J, 0), g.t0)
    vm.parties[M]['pris'] = {}
    vm.parties[g.c0]['pris'] = {g.hero(J, 1): 1}
    g.tick()
    check(vm.tslots[(g.hero(J, 1), 8)] == g.c0, '부대에서 감옥으로 옮긴 영웅')
    # 국왕이 바뀌어도 원수(플레이어 포함)는 그대로, 명성은 깎이지 않는다
    g = G(vm)
    ps = [g.party(J, 0), g.party(J, 1)]
    g.take(J, ps[0], g.t0)
    vm.s('players_kingdom', g.F(J))
    vm.fslots[(g.F(J), 8)] = 0
    vm.tslots[(g.hero(J, 1), 7)] = 3000
    g.kill(J, 0)
    check(vm.fslots[(g.F(J), 11)] == g.hero(J, 1) and vm.tslots[(g.hero(J, 1), 7)] == 3000 and vm.fslots[(g.F(J), 8)] == 0, '국왕 교체')
    # 신생국에게서 빼앗으면 휴전 칸을 비우고 더 나쁜 관계는 낫게 하지 않는다
    g = G(vm)
    g.take(J, g.party(J, 0), g.t0)
    FJ, FA = g.F(J), g.F(A)
    vm.relation[(FA, FJ)] = vm.relation[(FJ, FA)] = -70
    vm.fslots[(FA, 2520 + FJ - 14)] = vm.fslots[(FJ, 2520 + FA - 14)] = 20
    g.take(A, g.party(A, 0), g.t0)
    check(vm.relation[(FA, FJ)] == -70 and vm.fslots[(FA, 2520 + FJ - 14)] == 0 == vm.fslots[(FJ, 2520 + FA - 14)], '신생국에게서 빼앗음')
    # 재중립화: 플레이어 왕국과의 외교 칸과 전쟁 피해 칸. 플레이어 왕국과의 관계는 그대로
    g = G(vm)
    F = g.F(J)
    g.take(J, g.party(J, 0), g.t0)
    for kk in range(14, 20):
        for x in (120, 130, 140):
            vm.fslots[(F, x + kk - 14)] = 9
        for x in (2520, 2730, 2940):
            vm.fslots[(kk, x + F - 14)] = 9
    vm.relation[(F, 14)] = -33
    g.lose(g.t0)
    g.tick()
    left = [(x, kk) for kk in range(14, 20) for x in (120, 130, 140) if vm.fslots[(F, x + kk - 14)]] + [(x, kk) for kk in range(14, 20) for x in (2520, 2730, 2940) if vm.fslots[(kk, x + F - 14)]]
    check(not left and vm.relation[(F, 14)] == -33, f'재중립화: 외교 칸 전부 {left}')
    # 봉신의 나라에서 빈 거점은 72시간 뒤에 AI 영주에게
    for pk, n, want in ((1, 71, False), (1, 72, True), (0, 1, True)):
        g = G(vm)
        g.take(J, g.party(J, 0), g.t0)
        vm.s('players_kingdom', g.F(J) if pk else 0)
        g.tick(n)
        check((vm.parties[g.t0]['slots'][7] > 0) == want, f'빈 거점 {pk} {n}')
    # 이단: 꺼 둔 동안 무찌른 것은 세지 않는다. 건국한 적이 있거나 켜져 있으면 센다
    for on, hist, want in ((0, 0, 2), (0, 1, 0), (1, 0, 0)):
        g = G(vm)
        vm.s('dfes_on', on)
        g.put(E, D.HIST, hist)
        g.kill(E, 0)
        g.kill(E, 1)
        g.tick()
        vm.run('dfes_alive', E)
        check(vm.regs[0] == want, f'이단 기준선 {on} {hist}')
    # 중립 영웅: 유예 중인 나라는 노리지 않고, 이미 다른 곳을 포위했으면 새 목표를 고르지 않는다. 포기하면 포위를 푼다
    for why, want in (('ok', True), ('safe', False), ('siege', False)):
        g = G(vm)
        g.take(A, g.party(A, 0), g.t0)
        vm.s('dfes_grace', 20 if why == 'safe' else 0)
        p = g.party(J, 0)
        for x in range(g.t0 + 1, g.v0):
            vm.pos[x] = 100000
        vm.relation[(g.F(J), g.F(A))] = vm.relation[(g.F(A), g.F(J))] = -20
        if why == 'siege':
            vm.parties[g.c0]['slots'][54] = p
        vm.strength[vm.N['p'].index('p_garrison_plus_lords')] = 1000
        vm.run('dfes_aim', J)
        check((g.get(J, D.TGT) == g.t0) == want, f'중립 영웅의 목표 {why}')
    g = G(vm)
    p = g.party(J, 0)
    g.put(J, D.TGT, g.t0)
    vm.parties[g.t0]['slots'][54] = p
    vm.s('dfes_on', 0)
    vm.run('dfes_drive', J)
    check(('lift_siege', g.t0, 1) in vm.asked, '포기하면 포위를 푼다')
    # 화면 조회
    g = G(vm)
    ps = [g.party(J, 0)]
    g.take(J, ps[0], g.t0)
    g.take(A, g.party(A, 0), g.c0)
    vm.run('dfes_census')
    got = [vm.regs[i] for i in range(1, 8)]
    check(got == [2, 0, 0, 0, 11, 2, 0], f'집계 {got}')
    g.put(E, D.STATE, 2)
    g.put(0, D.STATE, 3)
    g.put(2, D.STATE, 4)
    vm.s('dfes_appear', 7)
    vm.s('dfes_cnt', 25)
    vm.run('dfes_census')
    got = [vm.regs[i] for i in range(1, 8)]
    check(got[:5] == [2, 1, 1, 1, 8] and got[6] == 6, f'집계 2 {got}')
    vm.s('dfes_on', 0)
    vm.run('dfes_census')
    check(vm.regs[7] == -1, '집계: 꺼짐')

    def fate(k, i):
        vm.run('dfes_fate', k, i)
        return vm.regs[0], vm.regs[1]
    check(fate(J, 0) == (2, g.hero(J, 0)) and fate(J, 1) == (4, g.hero(J, 1)) and fate(J, 2) == (2, g.vas(J, 0)), f'처지 {fate(J, 0)} {fate(J, 1)} {fate(J, 2)}')
    vm.tslots[(g.vas(J, 0), 8)] = g.c0
    check(fate(J, 2)[0] == 3, '처지: 가신 포로')
    vm.tslots[(g.hero(J, 0), 8)] = g.c0
    check(fate(J, 0)[0] == 3, '처지: 영웅 포로')
    vm.parties[M]['pris'] = {g.hero(J, 1): 1}
    check(fate(J, 1)[0] == 3, '처지: 플레이어의 포로')
    g.kill(J, 1)
    vm.parties[M]['pris'] = {}
    check(fate(J, 1)[0] == 0 and fate(E, 0)[0] == 1 and fate(E, 2)[0] == 5, '처지: 사망·대기·미임명')
    g.kill(E, 0)
    check(fate(E, 0)[0] == 0, '처지: 이단 사망')
    vm.parties[g.t0 + 5]['slots'][7] = g.vas(J, 1)
    vm.run('dfes_fate', J, 3)
    check(vm.regs[2] == 1, '처지: 거점 수')
    vm.relation[(g.F(J), 14)] = 0
    vm.run('dfes_wars', J)
    check(vm.regs[0] == 1 and vm.strs[10] == 'fac_kingdom_1', f'전쟁 {vm.regs[0]}')
    vm.fslots.update({(g.F(J), 4): 2, (g.F(J), 5): g.c0})
    for k, want in ((J, g.c0), (A, -1), (3, -1)):
        vm.run('dfes_goal', k)
        check(vm.regs[0] == want, f'목표 {k}')
    # 전쟁 상대: DFES 국가는 세고 중립 세력은 세지 않는다. 이름은 처음 세 나라만
    g = G(vm)
    g.take(J, g.party(J, 0), g.t0)
    F, FA = g.F(J), g.F(A)
    for kk in range(14, 20):
        vm.relation[(F, kk)] = 0
    vm.relation[(F, FA)] = -40
    vm.run('dfes_wars', J)
    n0 = vm.regs[0]
    vm.run('dfes_census')
    c0 = vm.regs[6]
    vm.fslots.update({(FA, D.FAC_ON): 1, (FA, 21): 0})
    vm.run('dfes_wars', J)
    n1, nm = vm.regs[0], vm.strs[10]
    vm.run('dfes_census')
    check((n0, c0, n1, vm.regs[6], nm) == (0, 0, 1, 1, 'fac_adventurers'), f'신생국과의 전쟁 {(n0, c0, n1, vm.regs[6], nm)}')
    for kk in (15, 16, 17):
        vm.relation[(F, kk)] = -40
    vm.run('dfes_wars', J)
    check(vm.regs[0] == 4 and [vm.strs[i] for i in (10, 11, 12)] == [f'fac_kingdom_{i}' for i in (1, 2, 3)], '전쟁 이름 셋')
    g.put(J, D.STATE, 0)
    vm.run('dfes_wars', J)
    check(vm.regs[0] == 0, '중립은 전쟁 없음')
    # 포로가 갇힌 곳의 이름
    g = G(vm)
    g.take(J, g.party(J, 0), g.t0)
    vm.tslots[(g.vas(J, 0), 8)] = g.c0
    vm.strs[2] = ''
    vm.run('dfes_fate', J, 2)
    check(vm.strs[2] == 'p_castle_1', '갇힌 곳')
    vm.strs[2] = 'x'
    vm.run('dfes_fate', J, 3)
    check(vm.strs[2] == 'x', '포로가 아니면 갇힌 곳을 쓰지 않음')
    # AI 왕국의 성에 갇힌 영주와, 부대에 잡힌 영주는 탈출한다(부대의 칸 7은 거점 주인이 아니다)
    for where in ('castle', 'party'):
        g = G(vm)
        g.take(J, g.party(J, 0), g.t0)
        x = g.c0 if where == 'castle' else g.party(A, 0)
        vm.parties[x]['slots'][7] = -1 if where == 'castle' else 0
        vm.tslots[(g.vas(J, 0), 8)] = x
        vm.parties[x]['pris'] = {g.vas(J, 0): 1}
        vm.roll = 0
        vm.run('dfes_mend', J)
        check(vm.tslots[(g.vas(J, 0), 8)] == -1, f'탈출 {where}')
    # 빈 거점의 기다림은 주인이 생기면 처음부터 다시 센다
    g = G(vm)
    g.take(J, g.party(J, 0), g.t0)
    vm.s('players_kingdom', g.F(J))
    g.tick(72)
    check(vm.parties[g.t0]['slots'][7] > 0 and vm.parties[g.t0]['slots'].get(D.EMPTY, 0) == 0, '기다림 초기화')
    # 최종 검수 DFES-C05: 72시간이 차기 전에 다른 경로로 주인이 생겨도 기다린 시간을 0으로 돌린다
    for who in ('vassal', 'player'):
        g = G(vm)
        g.take(J, g.party(J, 0), g.t0)
        vm.s('players_kingdom', g.F(J))
        g.tick(10)
        e0 = vm.parties[g.t0]['slots'].get(D.EMPTY, 0)
        check(0 < e0 < D.WAIT_GRANT and vm.parties[g.t0]['slots'][7] < 0, f'DFES-C05 준비: 주인 없이 기다리는 중 {e0}')
        vm.parties[g.t0]['slots'][7] = g.vas(J, 0) if who == 'vassal' else vm.trp['trp_player']
        g.tick()
        check(vm.parties[g.t0]['slots'].get(D.EMPTY, 0) == 0, f'DFES-C05: 주인({who})이 생겨도 기다린 시간이 남음 {vm.parties[g.t0]["slots"].get(D.EMPTY, 0)}')
    g = G(vm)
    g.put(3, D.TGT, g.t0)
    vm.run('dfes_goal', 3)
    check(vm.regs[0] == g.t0, '목표: 중립')


def power(vm, J, A, E):
    """국가의 힘: 공격 명령, 돌격, 유예, 강화 금지, 선전포고, 부대 크기, 성격."""
    GP = vm.N['p'].index('p_garrison_plus_lords')

    def nation(day=100):
        g = G(vm)
        for x in range(g.t0, g.v0):
            vm.pos[x] = 100000 + x * 1000
        vm.pos[g.c0] = vm.pos[g.t0] + 50
        vm.day = 100
        p = g.party(J, 0)
        g.take(J, p, g.t0)
        g.tick()
        vm.day, vm.hours = day, 5000
        F = g.F(J)
        for q in (96, 97):
            vm.fslots[(F, q)] = 4900
        for t in [g.vas(J, i) for i in range(4)]:
            vm.strength[vm.tslots[(t, 10)]] = 0
        vm.strength[p], vm.strength[GP] = 60000, 50000
        return g, p, F

    def order(F, a, o=-1):
        vm.run('dfes_order', F, a, o)
        return vm.regs[0], vm.regs[1]
    g, p, F = nation()
    for a in (0, 1, 3):
        check(order(F, a) == (2, g.c0), f'국가 공격 {a}')
    for a in (-1, 4, 5, 6):
        check(order(F, a, 7) == (a, 7), f'다른 명령은 그대로 {a}')
    check(order(F, 2, 7) == (2, 7), '원본의 공격은 그대로')
    check(order(15, 0) == (0, -1) and order(g.F(A), 0) == (0, -1), '왕국·중립은 그대로')
    for why, st in dict(weak=59900, edge=60000).items():
        vm.strength[p] = st
        check(order(F, 1) == ((2, g.c0) if why == 'edge' else (1, -1)), f'전력 경계 {why}')
    # 곁의 가신은 더하고 먼 가신·포로·남의 영주는 빼고
    vm.strength[p] = 30000
    t = g.vas(J)
    q = vm.tslots[(t, 10)]
    vm.strength[q] = 30000
    vm.pos[q] = vm.pos[p] + 29
    check(order(F, 1)[0] == 2, '곁의 가신')
    vm.pos[q] = vm.pos[p] + 30
    check(order(F, 1)[0] == 1, '먼 가신')
    vm.pos[q] = vm.pos[p]
    for key, val in {(t, 8): 5, (t, 2): 0}.items():
        o = vm.tslots[key]
        vm.tslots[key] = val
        check(order(F, 1)[0] == 1, f'가신 {key[1]}')
        vm.tslots[key] = o
    vm.fac_of[t] = 15
    check(order(F, 1)[0] == 1, '남의 영주')
    vm.fac_of[t] = F
    vm.parties[q]['active'] = False
    check(order(F, 1)[0] == 1, '사라진 부대')
    for why in ('off', 'push', 'many', 'flee', 'tired', 'far', 'peace', 'sieged', 'state', 'nomar', 'pris', 'nopt', 'notlord', 'player'):
        g, p, F = nation()
        k = g.hero(J)
        if why == 'off':
            vm.s('dfes_on', 0)
        elif why == 'push':
            vm.s('dfes_push', 0)
        elif why == 'many':
            for i in range(D.MAXC):
                vm.party_fac[g.t0 + i] = F
        elif why == 'flee':
            vm.parties[p]['slots'][4] = 14
        elif why == 'tired':
            vm.fslots[(F, 96)] = 5000 - 360
        elif why == 'far':
            vm.pos[g.c0] = vm.pos[p] + 80
        elif why == 'peace':
            vm.relation[(F, 15)] = vm.relation[(15, F)] = 0
        elif why == 'sieged':
            vm.parties[g.c0]['slots'][54] = 99
        elif why == 'state':
            g.put(J, D.STATE, D.CRISIS)
        elif why == 'nomar':
            vm.fslots[(F, 8)] = -1
        elif why == 'player':
            vm.fslots[(F, 8)] = 0
        elif why == 'pris':
            vm.tslots[(k, 8)] = 5
        elif why == 'nopt':
            vm.tslots[(k, 10)] = -1
        elif why == 'notlord':
            vm.tslots[(k, 2)] = 0
        check(order(F, 1) == (1, -1), f'공격하지 않음 {why}')
    g, p, F = nation()
    for i in range(1, D.MAXC - 1):
        vm.party_fac[g.t0 + i] = F
    check(order(F, 1)[0] == 2, '거점 9곳까지')
    # 칠 곳이 없으면 하루 뒤 모은다
    for h, rel, st, a, want in ((24, -40, 0, 0, 1), (23, -40, 0, 0, 0), (24, 0, 0, 0, 0), (24, -40, 1, 0, 0), (24, -40, 0, 3, 3)):
        g, p, F = nation()
        vm.strength[p] = 100
        vm.fslots[(F, 97)] = 5000 - h
        vm.fslots[(F, 4)] = st
        for kk in range(14, 20):
            vm.relation[(F, kk)] = 0
        vm.relation[(F, 15)] = rel
        check(order(F, a)[0] == want, f'집결 {h} {rel} {st} {a}')
    g, p, F = nation()      # DFES 국가와의 전쟁도 전쟁, 없어진 나라와의 전쟁은 아니다
    vm.strength[p] = 100
    for kk in range(14, 20):
        vm.relation[(F, kk)] = 0
    vm.relation[(F, g.F(A))] = -40
    check(order(F, 0)[0] == 0, '중립과의 전쟁은 세지 않음')
    vm.fslots[(g.F(A), 300)] = 1
    check(order(F, 0)[0] == 1, '국가와의 전쟁')
    vm.fslots[(g.F(A), 21)] = 1
    check(order(F, 0)[0] == 0, '죽은 나라와의 전쟁')
    # 하던 공격 잇기: 전력 80%까지
    for st, who, rel, cur, want in ((40000, 0, -40, 2, 2), (39500, 0, -40, 2, 1), (40000, 15, -40, 2, 1), (40000, 1, -40, 2, 2), (40000, 0, 0, 2, 1), (40000, 0, -40, 1, 1)):
        g, p, F = nation()
        vm.strength[p] = st
        vm.fslots[(F, 4)], vm.fslots[(F, 5)] = cur, g.c0
        if who:
            vm.parties[g.c0]['slots'][54] = q = g.party(A, 0)
            vm.party_fac[q] = F if who == 1 else 15
        vm.relation[(F, 15)] = rel
        check(order(F, 1)[0] == want, f'공격 잇기 {st} {who} {rel} {cur}')
    # 수도 방어
    for own, n, act, want in ((None, 1, True, 5), (None, 2, True, 2), (None, 1, False, 2)):
        g, p, F = nation()
        q = g.party(A, 0)
        vm.parties[q]['active'] = act
        vm.parties[g.t0]['slots'][54] = q
        if n == 2:
            vm.party_fac[g.t0 + 1] = F
        check(order(F, 1) == ((5, g.t0) if want == 5 else (2, g.c0)), f'수도 방어 {n} {act}')
    g, p, F = nation()
    vm.parties[g.t0]['slots'][54] = 0
    check(order(F, 1) == (5, g.t0), '플레이어의 포위에도 수도 방어')
    g, p, F = nation()
    vm.fslots[(F, 4)], vm.fslots[(F, 5)] = 2, g.c0
    vm.strength[p] = 45000
    vm.parties[g.c0]['slots'][54] = 0
    vm.party_fac[0] = 14
    check(order(F, 1)[0] == 1, '플레이어가 포위한 곳은 잇지 않음')
    # 건국 유예
    for day, n, gr, c, want in ((119, 1, 20, 0, 1), (120, 1, 20, 0, 0), (119, 2, 20, 0, 0), (119, 1, 0, 0, 0), (119, 1, 20, 1, 0)):
        g, p, F = nation(day)
        vm.s('dfes_grace', gr)
        if n == 2:
            vm.party_fac[g.t0 + 1] = F
        vm.run('dfes_safe', g.c0 if c else g.t0)
        check(vm.regs[0] == want, f'유예 {day} {n} {gr} {c}')
    g, p, F = nation(101)
    g.put(J, D.STATE, D.CRISIS)
    vm.run('dfes_safe', g.t0)
    check(vm.regs[0] == 0, '위기는 유예 없음')
    vm.run('dfes_safe', g.v0)
    check(vm.regs[0] == 0, '마을은 유예 없음')
    g, p, F = nation(101)      # 다른 국가의 공격 대상에서도 빠진다
    FA = g.F(A)
    q = g.party(A, 0, g.c0)
    g.take(A, q, g.c0)
    vm.strength[q] = 60000
    g.tick()
    vm.hours, vm.relation[(FA, F)], vm.fslots[(FA, 96)] = 5000, -40, 4900
    for kk in range(14, 20):
        vm.relation[(FA, kk)] = 0
    check(order(FA, 1)[0] == 1, '유예 거점은 다른 국가도 치지 않음')
    vm.s('dfes_grace', 0)
    check(order(FA, 1) == (2, g.t0), '유예가 없으면 침')
    # 돌격: 성 100 x 4/3 x 1.3 = 172%, 도시 100 x 4/3 x 1.5 = 199%. 문턱은 설정의 2/3(80%)
    for fac, x, c, on, push, want in (('F', 47, 'c', 1, 120, 1), ('F', 46, 'c', 1, 120, 0), ('F', 41, 't', 1, 120, 1), ('F', 40, 't', 1, 120, 0), ('F', 99, 'c', 0, 120, 0), ('F', 99, 'c', 1, 0, 0), (15, 99, 'c', 1, 120, 0)):
        g, p, F = nation()
        vm.s('dfes_on', on)
        vm.s('dfes_push', push)
        vm.run('dfes_assault', F if fac == 'F' else fac, x, g.c0 if c == 'c' else g.t0)
        check(vm.regs[0] == want, f'돌격 {fac} {x} {c} {on} {push}')
    # 강화 금지
    for day, rel, pc, swap, o, want in ((159, -40, 60, 0, 15, 1), (160, -40, 60, 0, 15, 0), (159, 0, 60, 0, 15, 0), (159, -40, 0, 0, 15, 0), (159, -40, 60, 1, 15, 1), (159, -40, 60, 0, 16, 0), (159, -40, 60, 0, 14, 0), (159, -40, 60, 1, 14, 0)):
        g, p, F = nation(day)
        vm.s('dfes_peace', pc)
        if o == 14:
            g.put(J, D.ROB, 14)
        for a, b in ((F, o), (o, F)):
            vm.relation[(a, b)] = rel
        vm.run('dfes_nopeace', *((o, F) if swap else (F, o)))
        check(vm.regs[0] == want, f'강화 금지 {day} {rel} {pc} {swap} {o}')
    # 선전포고
    for why in ('ok', 'spare', 'war', 'zero', 'many', 'player', 'own', 'far', 'truce', 'dead', 'safe', 'dfes', 'state', 'soon', 'off', 'neutral'):
        g, p, F = nation(200)
        FA = g.F(A)
        for kk in range(14, 20):
            vm.relation[(F, kk)] = 0
        for x in range(g.t0 + 1, g.v0):
            vm.party_fac[x] = 2
        for x in range(g.c0, g.c0 + D.SPARE + 1):
            vm.party_fac[x] = 17
        vm.status = {}
        g.put(J, D.CALM, 14)
        want = {}
        if why == 'war':
            vm.relation[(F, 18)] = -10
        elif why == 'spare':
            vm.party_fac[g.c0 + 1] = 2
        elif why == 'zero':
            vm.s('dfes_war', 0)
        elif why == 'many':
            for i in range(D.MAXC):
                vm.party_fac[g.t0 + i] = F
        elif why == 'player':
            vm.s('players_kingdom', 17)
        elif why == 'own':
            for x in range(g.c0, g.c0 + 4):
                vm.party_fac[x] = 14
        elif why == 'far':
            vm.pos[g.c0] = vm.pos[g.t0] + 80
        elif why == 'truce':
            vm.status[(F, 17)] = 1
        elif why == 'dead':
            vm.fslots[(17, 21)] = 1
        elif why in ('dfes', 'safe', 'neutral'):
            vm.party_fac[g.c0] = FA
            vm.relation[(F, FA)] = 0
            if why != 'neutral':
                g.put(A, D.STATE, D.NATION)
                vm.fslots[(FA, 300)] = 1
                vm.fslots[(FA, 21)] = 0
                g.put(A, D.FDAY, 190 if why == 'safe' else 100)
        elif why == 'state':
            g.put(J, D.STATE, D.CRISIS)
        elif why == 'soon':
            g.put(J, D.CALM, 13)
        elif why == 'off':
            vm.s('dfes_on', 0)
        n0 = len(vm.asked)
        if why == 'off':
            vm.s('dfes_cnt', 23)
            g.tick()
        else:
            vm.run('dfes_declare', J)
        new = [a for a in vm.asked[n0:] if a[0] == 'diplomacy_start_war_between_kingdoms']
        check(new == ([('diplomacy_start_war_between_kingdoms', F, FA if why == 'dfes' else 17, 1)] if why in ('ok', 'dfes') else []), f'선전포고 {why} {new}')
        check(g.get(J, D.CALM) == dict(ok=0, dfes=0, war=0, zero=14, state=14, soon=14, off=14).get(why, 15), f'선전포고 {why} 날수 {g.get(J, D.CALM)}')
    for on, want in ((1, 0), (0, 6)):      # DFES 국가와 싸우면 전쟁, 중립 세력과의 적대는 전쟁이 아니다
        g, p, F = nation(200)
        for kk in range(14, 20):
            vm.relation[(F, kk)] = 0
        vm.relation[(F, g.F(A))], vm.fslots[(g.F(A), 300)], vm.fslots[(g.F(A), 21)] = -40, on, 0
        g.put(J, D.CALM, 5)
        vm.run('dfes_declare', J)
        check(g.get(J, D.CALM) == want, f'신생국과의 전쟁 {on}')
    g = G(vm)
    g.put(J, D.CALM, 9)
    g.take(J, g.party(J, 0), g.t0)
    check(g.get(J, D.CALM) == 0, '건국: 평화 날수')
    g, p, F = nation(200)      # 하루에 한 번 부른다
    for kk in range(14, 20):
        vm.relation[(F, kk)] = 0
    g.put(J, D.CALM, 0)
    g.tick(48)
    check(g.get(J, D.CALM) == 2, '날수는 하루에 하나')
    # 거점 3곳 이하인 왕국은 치지 않는다(하던 공격도)
    for n, cur, want in ((3, 0, 1), (4, 0, 2), (3, 2, 1), (4, 2, 2)):
        g, p, F = nation()
        for x in range(g.t0 + 1, g.v0):
            vm.party_fac[x] = 2
        for x in range(g.c0, g.c0 + n):
            vm.party_fac[x] = 15
        if cur:
            vm.fslots[(F, 4)], vm.fslots[(F, 5)] = 2, g.c0
            vm.strength[p] = 45000
        check(order(F, 1)[0] == want, f'남은 왕국 {n} {cur}')
    g, p, F = nation()
    for x in range(g.t0, g.v0):
        vm.party_fac[x] = 2
    vm.party_fac[g.t0] = g.F(A)
    vm.run('dfes_spare', g.F(A))
    check(vm.regs[0] == 0, '남은 국가는 왕국이 아님')
    # 하루 보충
    for why in ('ok', 'zero', 'state', 'battle', 'full', 'other', 'sieged', 'gone', 'notlord', 'off', 'player'):
        g, p, F = nation()
        BD = vm.trp['trp_bandit']
        for i in range(4):
            vm.members[vm.tslots[(g.vas(J, i), 10)]] = {g.vas(J, i): 1}
        q = vm.tslots[(g.vas(J), 10)]
        vm.members[p] = {g.hero(J): 1, BD: 150}
        vm.members[g.t0], vm.members[g.c0] = {BD: D.FULL_TOWN - 30}, {}
        vm.companions = {p: 151, q: 1, g.t0: D.FULL_TOWN - 30}
        n0 = len(vm.asked)
        if why == 'zero':
            g.put(J, D.HEAL, 0)
        elif why == 'state':
            g.put(J, D.STATE, D.CRISIS)
        elif why == 'battle':
            vm.parties[p]['battle'] = vm.parties[q]['battle'] = 5
        elif why == 'full':
            vm.companions.update({p: 200, q: 191, g.t0: D.FULL_TOWN})
        elif why == 'other':
            vm.fac_of[g.hero(J)] = vm.fac_of[g.vas(J)] = 15
        elif why == 'sieged':
            vm.parties[g.t0]['slots'][54] = 7
        elif why == 'gone':
            vm.parties[p]['active'] = vm.parties[q]['active'] = False
        elif why == 'notlord':
            vm.tslots[(g.hero(J), 2)] = vm.tslots[(g.vas(J), 2)] = 0
        elif why == 'player':
            vm.tslots[(g.hero(J), 8)] = vm.tslots[(g.vas(J), 8)] = 0
        if why == 'off':
            vm.s('dfes_on', 0)
            vm.s('dfes_cnt', 23)
            g.tick()
        else:
            vm.run('dfes_mend', J)
        got = [a[1] for a in vm.asked[n0:] if a[0] == 'cf_reinforce_party']
        want = dict(zero=(0, 0, 0), state=(0, 0, 0), off=(0, 0, 0), full=(0, 1, 0), battle=(0, 0, 2), other=(0, 0, 2), gone=(0, 0, 2), notlord=(0, 0, 2), player=(0, 0, 2), sieged=(2, 2, 0)).get(why, (2, 2, 2))
        want = tuple(x and 1 for x in want)
        check(g.get(A, D.HEAL) == 1, '다른 세력 값')
        check((got.count(p), got.count(q), got.count(g.t0)) == want and got.count(g.c0) == 0, f'보충 {why} {(got.count(p), got.count(q), got.count(g.t0))}')
        check(len([x for x in set(got) if x not in (p, q, g.t0)]) == (0 if why in ('zero', 'state', 'off') else 3), f'보충 다른 가신 {why}')
    g, p, F = nation()
    vm.party_fac[g.c0] = F
    g.put(J, D.HEAL, 2)
    vm.companions[g.c0] = D.FULL_CASTLE - 20
    n0 = len(vm.asked)
    vm.run('dfes_mend', J)
    check(sum(a == ('cf_reinforce_party', g.c0) for a in vm.asked[n0:]) == 1, '성 보충 상한')
    vm.companions[g.c0] = 0
    g.put(J, D.HEAL, 3)
    n0 = len(vm.asked)
    vm.run('dfes_mend', J)
    check(sum(a == ('cf_reinforce_party', g.c0) for a in vm.asked[n0:]) == 3, '보충 묶음 수')
    for roll, where, st, want, va in [(*c, va) for c in ((D.ESCAPE - 1, 'c', 1, -1), (D.ESCAPE, 'c', 1, 1), (0, 'm', 1, 0), (0, 'c', 2, 1)) for va in (0, 1)]:
        g, p, F = nation()
        t, x = g.vas(J) if va else g.hero(J), g.c0 if where == 'c' else g.main
        vm.tslots[(t, 8)] = x
        vm.parties[x]['pris'] = {t: 1}
        g.put(J, D.STATE, st)
        vm.roll = roll
        vm.run('dfes_mend', J)
        check((vm.tslots[(t, 8)] == -1) == (want == -1) and bool(vm.parties[x]['pris'].get(t)) == (want != -1), f'탈출 {roll} {where} {st} {va}')
    # 부대 크기와 점령군
    g, p, F = nation()
    for sz, fac, kind, want in ((150, F, 13, 300), (100, F, 13, 200), (0, F, 13, 200), (150, 15, 13, 200), (150, g.F(A), 13, 200), (150, F, 3, 200)):
        vm.s('dfes_size', sz)
        vm.party_fac[p], vm.parties[p]['slots'][0] = fac, kind
        vm.run('dfes_size_of', p, 200)
        check(vm.regs[0] == want, f'부대 크기 {sz} {fac} {kind}')
    for k, n in enumerate(D.NATIONS):
        for t, pt in n['heroes']:
            for occ, sz, v in ((2, 150, 100), (2, 100, 100), (0, 150, 100), (2, 150, 2000)):
                vm.s('dfes_size', sz)
                vm.tslots[(vm.trp[t], 2)] = occ
                vm.run('dfes_keep_men', vm.trp[t], v)
                check(vm.regs[0] == (max(v, D.MEN[pt]) if occ == 2 and sz > 100 and not n.get('field') else v), f'점령군 {t} {occ} {sz}')
    # 성격: 새 영주와 옛 세이브
    for old, want in ((0, 1), (1, 1), (3, 3), (4, 1), (7, 1)):
        g = G(vm)
        vm.tslots[(g.hero(J), 52)] = old
        vm.tslots[(g.vas(J), 52)] = old
        g.take(J, g.party(J, 0), g.t0)
        check(vm.tslots[(g.hero(J), 52)] == want == vm.tslots[(g.vas(J), 52)], f'성격 {old}')
    g, p, F = nation()
    for t in (g.hero(J), g.vas(J)):
        vm.tslots[(t, 52)] = 5
    vm.tslots[(g.hero(A), 52)] = 5
    vm.s('dfes_ver', 2)
    vm.s('dfes_day', 9)
    vm.run('dfes_load')
    check([vm.tslots[(t, 52)] for t in (g.hero(J), g.vas(J), g.hero(A))] == [1, 1, 5] and vm.g('dfes_day') == 9, '옛 세이브의 성격')
    vm.tslots[(g.hero(J), 52)] = 5
    vm.s('dfes_push', 0)
    vm.run('dfes_load')
    check(vm.tslots[(g.hero(J), 52)] == 5 and vm.g('dfes_push') == 0, '3판은 건드리지 않음')


def width(s, size=1000):
    """글자 폭 어림(게임에서 잰 값): 한글 18, 빈칸 8, 나머지 9."""
    return max(sum(18 if ord(c) > 127 else 8 if c == ' ' else 9 for c in x) for x in s.split('^')) * size // 1000


def layout(vm, nm):
    """화면 범위, 조작 요소 겹침, 알림 자리, 버튼 글자 폭, 글자 크기. 문구가 화면 밖으로 나가는지도 본다."""
    boxes = []
    for ov, (kind, s, _) in vm.overlays.items():
        x, y = vm.ovpos[ov]
        sx, sy = vm.ovsize.get(ov, (1000, 1000))
        if kind == 'create_game_button_overlay':
            boxes.append((x - sx // 2, y, x + sx // 2, y + sy, s))
            check(width(s) <= sx * 0.78, f'{nm} 버튼 글자 폭 {s} {width(s)}/{sx}')
        elif kind == 'create_image_button_overlay':
            row = sx == 1194
            boxes.append((x, y, x + (424 if row else sx * 700 // 1000), y + (34 if row else sy * 75 // 1000), kind))
        elif kind == 'create_number_box_overlay':
            boxes.append((x, y, x + 62, y + 30, f'상자 {y}'))
        elif kind == 'create_check_box_overlay':
            boxes.append((x, y, x + 20, y + 20, '체크'))
        elif kind == 'create_text_overlay':
            fl = vm.ovflag.get(ov) or 0
            w = width(s, sx)
            x0 = x - w // 2 if fl & 16 else x
            check(sx >= 800 and x0 >= 40 and x0 + w <= 960 and 14 <= y <= 700, f'{nm} 글자 {s} {x0}~{x0 + w} {y} {sx}')
    for i, a in enumerate(boxes):
        check(a[0] >= 40 and a[2] <= 960 and a[1] >= 14 and a[3] <= 720, f'{nm} 범위 {a}')
        check(not (a[0] < 360 and a[2] > 20 and a[1] < 190 and a[3] > 85), f'{nm} 알림 자리 {a}')
        for b in boxes[i + 1:]:
            check(a[2] <= b[0] or b[2] <= a[0] or a[3] <= b[1] or b[3] <= a[1], f'{nm} 겹침 {a} {b}')


def screen(vm, d):
    L = read_lines(os.path.join(d, 'presentations.txt'))
    P_ = {}
    for nm in U.SCREENS:
        i = next(k for k, x in enumerate(L) if x.startswith(nm + ' '))
        P_[nm] = [parse_block(L[i + 1 + k].split(), 1)[0] for k in range(3)]
    MAIN, DET, SET = U.SCREENS
    names = {vm.trp[t]: '신성재판관 라스무스스 데바티카' for n in D.NATIONS for t, _ in n['heroes']}
    names.update({vm.trp[v]: '니케포로' for v in D.VASSALS})
    vm.tnames = names

    def show(nm):
        vm.overlays.clear()
        vm.ovpos.clear()
        vm.ovsize.clear()
        vm.ops(P_[nm][0])
        return [o[1] for o in vm.overlays.values() if o[1]]
    slot = lambda i: vm.tslots[(g.S, U.UI + i)]  # noqa: E731

    def press(nm, i, v=0):
        vm.opened = []
        vm.closed = False
        ov = slot(i)
        check(ov != -1, f'{nm} 요소 {i}')
        vm.ops(P_[nm][2], ov, v)
        return vm.opened
    # 현황
    g = G(vm)
    g.take(0, g.party(0, 0), g.t0)
    t = show(MAIN)
    check('국가 1' in t and '중립 12' in t and '위기 0' in t and '건국 국가: 1/13' in t and t.count('중립') == 12 and t.count('국가') == 1 and '100일' in t and '1/1' in t and '사용 중' in t, f'현황 문구 {t[:20]}')
    check(sum(o[0] == 'create_image_button_overlay' for o in vm.overlays.values()) == D.N, '세력 줄 13개')
    layout(vm, '현황')
    for k in range(D.N):
        show(MAIN)
        check(press(MAIN, k) == [DET] and vm.tslots[(g.S, U.SEL_SLOT)] == k, f'세력 줄 {k}')
    show(MAIN)
    check(press(MAIN, 13) == [SET] and vm.tslots[(g.S, U.POP_SLOT)] == 0, '설정으로')
    show(MAIN)
    press(MAIN, 14)
    check(vm.closed, '닫기')
    vm.s('dfes_on', 0)
    t = show(MAIN)
    check('사용 정지' in t and '다음 영웅 출현: 끔' in t, '현황: 꺼짐')
    # 상세: 13개 세력 x 다섯 상태
    for k, n in enumerate(D.NATIONS):
        for st in range(5):
            g = G(vm)
            vm.tslots[(g.S, U.SEL_SLOT)] = k
            if st in (1, 2):
                g.take(k, g.party(k, 0), g.t0)
                g.tick()
            g.put(k, D.STATE, st)
            t = show(DET)
            check(U.NAMES_[st] in t and any(x.endswith('- 세력 상세') for x in t) and ('원수: 없음' in t or any('원수: ' in x for x in t)) == (st in (1, 2)), f'상세 {k} {st} {t[:8]}')
            check(sum(x.startswith('미임명') for x in t) == (0 if st in (1, 2) else 4), f'상세 가신 {k} {st}')
            check(any('야전 영웅' in x for x in t) == bool(n.get('field')), f'상세 야전 {k} {st}')
            layout(vm, f'상세 {k} {st}')
    g = G(vm)
    vm.tslots[(g.S, U.SEL_SLOT)] = 0
    for i, (a, b) in {3: (0, 12), 4: (12, 0)}.items():
        vm.tslots[(g.S, U.SEL_SLOT)] = a
        show(DET)
        check(press(DET, i) == [DET] and vm.tslots[(g.S, U.SEL_SLOT)] == b, f'이전·다음 {i}')
    show(DET)
    check(press(DET, 5) == [MAIN], '목록으로')
    show(DET)
    press(DET, 6)
    check(vm.closed, '상세 닫기')
    vm.tslots[(g.S, U.SEL_SLOT)] = 4
    for i, v, old, want in ((1, 7, 1, 7), (1, 99, 1, U.HEAL_MAX), (0, 0, 1, 0), (0, 0, 0, 0), (2, 0, 1, 2), (2, 0, U.HEAL_MAX, U.HEAL_MAX)):
        g.put(4, D.HEAL, old)
        show(DET)
        press(DET, i, v)
        check(g.get(4, D.HEAL) == want and [g.get(k, D.HEAL) for k in range(D.N) if k != 4] == [1] * 12, f'세력별 보충 {i} {old} {g.get(4, D.HEAL)}')
        check(i == 1 or vm.overlays[slot(1)][2] == want, '보충 상자 값')
    # 설정
    g = G(vm)
    vm.tslots[(g.S, U.POP_SLOT)] = 0
    t = show(SET)
    layout(vm, '설정')
    check(sum(o[0] == 'create_number_box_overlay' for o in vm.overlays.values()) == len(D.OPTS), '숫자 상자 11개')
    press(SET, 0, 0)
    check(vm.g('dfes_on') == 0, '체크박스')
    for i, (key, df, lo, hi, _) in enumerate(D.OPTS):
        if key == 'heal':
            continue
        check(f'기본 {df}' in dict(U.TEXTS)[f'r_{key}'] and f'{lo}~{hi}' in dict(U.TEXTS)[f'r_{key}'], f'범위 문구 {key}')
        for v, want in ((lo, lo), (hi, hi), (hi + 9, hi), (lo - 9, lo), (df, df)):
            show(SET)
            check(press(SET, 1 + i, v) == [] and vm.g(f'dfes_{key}') == want, f'설정 {key} {v}')
    h = 1 + [k for k, *_ in D.OPTS].index('heal')
    g.put(4, D.HEAL, 5)
    show(SET)
    press(SET, h, 3)
    check(vm.g('dfes_heal') == 1 and g.get(4, D.HEAL) == 5, '일괄 보충: 적용 전에는 그대로')
    check(press(SET, 12) == [SET] and vm.tslots[(g.S, U.POP_SLOT)] == 2, '적용 → 확인 팝업')
    t = show(SET)
    check(any('3회' in x for x in t) and sum(o[0] == 'create_image_button_overlay' for o in vm.overlays.values()) == 2 and not any(o[0] == 'create_number_box_overlay' for o in vm.overlays.values()), f'확인 팝업 {t}')
    layout(vm, '팝업')
    check(slot(12) == -1 and slot(h) == -1, '팝업에서는 본문 칸을 비운다')
    press(SET, 31)
    check(vm.tslots[(g.S, U.POP_SLOT)] == 0 and g.get(4, D.HEAL) == 5 and vm.opened == [SET], '취소')
    vm.tslots[(g.S, U.POP_SLOT)] = 2
    show(SET)
    press(SET, 30)
    check([g.get(k, D.HEAL) for k in range(D.N)] == [3] * D.N and vm.g('dfes_heal') == 3 and vm.tslots[(g.S, U.POP_SLOT)] == 0, '일괄 보충 적용')
    vm.run('dfes_load')
    g.put(2, D.HEAL, 9)
    vm.run('dfes_load')
    check(g.get(2, D.HEAL) == 9, '다시 열어도 세력별 보충 유지')
    vm.s('dfes_day', 5)
    show(SET)
    check(press(SET, 13) == [SET] and vm.g('dfes_day') == 5, '기본값은 바로 바꾸지 않는다')
    show(SET)
    press(SET, 30)
    check(vm.g('dfes_day') == 60 and [g.get(k, D.HEAL) for k in range(D.N)] == [1] * D.N and vm.tslots[(g.S, U.POP_SLOT)] == 0, '기본값 적용')
    show(SET)
    check(vm.overlays[slot(h)][2] == 1, '기본값 뒤의 일괄 보충 상자')
    check(press(SET, 14) == [MAIN], '세력 목록으로')
    # 최종 검수 DSN-21c: 085로 돌아가는 버튼 이름은 086·087 모두 '세력 목록으로', Esc 안내도 같은 낱말
    T = dict(U.TEXTS)
    check(T['btn_back'] == T['btn_list'] == '세력 목록으로' and T['esc_back'] == 'Esc: 목록으로', '복귀 버튼 이름 통일(DSN-21c)')
    check(not [k for k, v in U.TEXTS if '현황으로' in v], "화면 문구에 '현황으로'가 남지 않는다(DSN-21c)")
    # 수정 지시서 7 DSN-63: 085의 안내 문구도 다른 안내처럼 -십시오
    check(T['r_hint'] == '국왕, 가신, 목표와 보충 수정은 줄을 누르십시오' and not [k for k, v in U.TEXTS if '누르세요' in v], f"DSN-63 안내 문구의 어미 {T['r_hint']}")
    qs = [x for x in read_lines(os.path.join(d, 'quick_strings.txt')) if x.startswith('qstr_dfes_')]
    check(len(qs) == len(P.TEXTS) and not [x for x in qs if P.txt('현황으로') in x] and sum(x.endswith(' ' + P.txt('세력 목록으로')) for x in qs) == 2, "생성된 문구에도 없다(DSN-21c)")
    check(not [x for x in qs if P.txt('누르세요') in x] and sum(x.endswith(' ' + P.txt('국왕, 가신, 목표와 보충 수정은 줄을 누르십시오')) for x in qs) == 1, '생성된 문구에도 누르세요가 없다(DSN-63)')
    # DSN-34: 세력 상세의 처지 아이콘. 대기 모래시계(영웅 칸 x 68, 가신 칸 x 514)는 가는 선 그림이라 한 단계 짙은 색(U.THIN_MUTED)으로,
    # 같은 칸의 면이 채워진 흐린 아이콘(해골, 기사, 왕관)은 O.MUTED 그대로 그린다. 생성된 화면의 연산에서 읽는다
    mesh = {n: k for k, n in enumerate(x.split()[0] for x in read_lines(os.path.join(d, 'meshes.txt')) if x.startswith('mesh_'))}
    dops = [(TO.REV[o[0] & 0x3FFFFFFF], o[1]) for o in P_[DET][0]]

    def fate_icons(name):      # 아이콘 연산 묶음: 만들기, 색, 크기 3개, 자리 x, 자리 y, 자리 두기. 처지 줄(x 68·514)의 것만 [(x, 색)]
        got = []
        for i, (n, a) in enumerate(dops):
            if n == 'create_mesh_overlay' and a[1] & ((1 << TAG_SHIFT) - 1) == mesh[f'mesh_ic_{name}'] and dops[i + 1][0] == 'overlay_set_color' and dops[i + 5][0] == 'position_set_x' and dops[i + 5][1][1] in (68, 514):
                got.append((dops[i + 5][1][1], dops[i + 1][1][1]))
        return sorted(got)
    if 'mesh_ic_hourglass' in mesh:
        thin = getattr(U, 'THIN_MUTED', None)
        check(thin == 0x2B1D12 == U.O.INK_CARD[0] and thin != U.O.MUTED, f'가는 선 아이콘용 흐린 색 상수(DSN-34) {thin}')
        check(fate_icons('hourglass') == [(68, thin), (514, thin)], f'대기 모래시계 두 곳은 짙은 흐린 색(DSN-34) {fate_icons("hourglass")}')
        check(fate_icons('skull') == [(68, U.O.MUTED)] and fate_icons('knight') == sorted([(68, U.O.GREEN), (68, U.O.MUTED)])
              and fate_icons('lord') == sorted([(514, U.O.GREEN), (514, U.O.MUTED)]) and fate_icons('prisoner') == [(68, U.AMBER), (514, U.AMBER)],
              f'같은 칸의 다른 처지 아이콘 색은 그대로(DSN-34) {fate_icons("skull")} {fate_icons("knight")} {fate_icons("lord")} {fate_icons("prisoner")}')
        check(sum(n == 'create_mesh_overlay' and a[1] & ((1 << TAG_SHIFT) - 1) == mesh['mesh_ic_hourglass'] and dops[i + 1][1][1] == U.AMBER
                  for i, (n, a) in enumerate(dops)) >= 1, '쇠퇴 상태의 제목 옆 모래시계는 그대로 호박색(DSN-34)')
    show(SET)
    press(SET, 15)
    check(vm.closed, '설정 닫기')
    # Esc
    for nm, pop, want in ((DET, 0, [MAIN]), (SET, 0, [MAIN]), (SET, 1, [SET])):
        vm.tslots[(g.S, U.POP_SLOT)] = pop
        vm.opened = []
        vm.key = 1
        vm.ops(P_[nm][1])
        vm.key = None
        check(vm.opened == want and vm.tslots[(g.S, U.POP_SLOT)] == 0, f'Esc {nm} {pop} {vm.opened}')
    vm.tnames = {}
    # 화면마다 쓰는 저장 칸은 세력 자료(100~)와 판정 도구(95~)를 건드리지 않는다
    for nm in U.SCREENS:
        for b in P_[nm]:
            for o in b:
                if o[0] == OPC['troop_set_slot'] and o[1][0] & 0xFFFFFFFF == vm.trp[D.S] and o[1][1] >> TAG_SHIFT == 0:
                    check(40 <= o[1][1] < 90, f'{nm} 저장 칸 {o[1][1]}')
    # 글자·버튼 뒤에 만든 판이 없다
    for nm in U.SCREENS:
        seen = False
        for o in P_[nm][0]:
            n = TO.REV[o[0] & 0x3FFFFFFF]
            if n in ('create_game_button_overlay', 'create_number_box_overlay'):
                seen = True
            check(not (seen and n == 'create_mesh_overlay') or nm == SET, f'{nm} 글자 뒤의 판')


def files(src, out):
    N0, N1 = load_names(src), load_names(out)
    for k in N0:
        check(N1[k][:len(N0[k])] == N0[k], f'{k}: 기존 순서')
    for k, n in dict(trp=53, pt=39, prsnt=3).items():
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
    # 원본의 주간 관계 상한은 국가인 세력에 걸지 않는다(봉신이 자기 나라와 적대가 된다)
    A0, A1 = (read_lines(os.path.join(d, 'simple_triggers.txt')) for d in (src, out))
    fs = {N0['fac'].index(n['fac']) for n in D.NATIONS}
    n_cap = 0
    for x in A1[2:]:
        ops = parse_block(x.split(), 1)[0] if x.split() else []
        for i, o in enumerate(ops):
            if o[0] == OPC['set_relation'] and o[1][0] & 0xFFFFFFFF == N0['fac'].index('fac_player_faction') and o[1][1] >> TAG_SHIFT == 6 and o[1][1] & 0xFFFFFFFF in fs:
                n_cap += 1
                check(ops[i - 1] == [OPC['faction_slot_eq'] | R.NEG, [o[1][1], D.FAC_ON, 1]] and ops[i - 2][0] == OPC['gt'], '주간 관계 상한')
    check(n_cap == 7, f'주간 관계 상한 {n_cap}곳')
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


def wrap_guard(tmp):
    """수정 지시서 5 OMCS-C06: :l90~을 쓰는 DFES의 감싸는 훅 네 곳은 원본(앞 단계가 고친 것 포함)이 :l90 이상을 쓰면 멈춘다. 지금 입력은 main의 빌드가 통과한다."""
    w = os.path.join(tmp, 'w'); shutil.copytree(SRC, w); f = os.path.join(w, 'scripts.txt'); L0 = read_lines(f)
    for k, n in enumerate(('add_notification_menu', 'set_player_relation_with_faction', 'npc_decision_checklist_evaluate_enemy_center_for_attack', 'npc_decision_checklist_peace_or_war')):
        L = list(L0); i = next(j for j, x in enumerate(L) if x.split() == [n, '-1']) + 1; ops, _ = parse_block(L[i].split(), 0)
        L[i] = ' ' + ' '.join(block_tokens(ops + [[OPC['assign'], [(17 << TAG_SHIFT) | 90, 0]]])) + ' '; write_lines(f, L)
        try:
            P.build(w, os.path.join(tmp, f'w{k}')); check(False, f'OMCS-C06: {n}이 :l90을 쓰는 가짜 입력인데 감쌌다')
        except PortError as e:
            check('겹친다' in str(e) and n in str(e), f'OMCS-C06: {n} 다른 까닭으로 멈춤: {e}')


MUT = ['dfes_alive', 'dfes_terr', 'dfes_of_party', 'dfes_hero_party', 'dfes_appoint', 'dfes_dismiss', 'dfes_king', 'dfes_found', 'dfes_fall', 'dfes_extinct', 'dfes_sweep', 'dfes_keep', 'dfes_step', 'dfes_villages', 'dfes_strong', 'dfes_aim', 'dfes_drive', 'dfes_capture', 'dfes_spawn_ok', 'dfes_dead', 'dfes_marshal', 'dfes_appear_one', 'dfes_notice', 'dfes_of_fac', 'dfes_safe', 'dfes_spare', 'dfes_army', 'dfes_odds', 'dfes_order', 'dfes_assault', 'dfes_nopeace', 'dfes_declare', 'dfes_mend', 'dfes_heal_all', 'dfes_size_of', 'dfes_keep_men',
       'dfes_cell', 'dfes_census', 'dfes_fate', 'dfes_wars', 'dfes_goal']


def mutate(vm, full):
    """조건 하나를 뒤집거나 대입 하나를 빼서 3이 잡는지 본다."""
    n = live = seen = 0
    part = [int(x) for x in os.environ.get('PART', '1,0').split(',')]      # 나눠 돌리기: 조각 수,순번
    alive = []
    flip = {OPC[x] for x in ('eq', 'ge', 'gt', 'is_between', 'troop_slot_eq', 'faction_slot_eq', 'party_slot_eq', 'party_template_slot_eq', 'party_slot_ge')}
    drop = {OPC[x] for x in ('faction_set_slot', 'party_set_slot', 'set_relation', 'party_set_faction', 'party_set_ai_behavior', 'remove_party', 'troop_set_slot')}
    quiet[0] = True
    for s in MUT:
        ops = vm.scripts[s]
        idx = [i for i, o in enumerate(ops) if o[0] & 0x3FFFFFFF in flip | drop]
        for i in idx if full else idx[::7]:
            seen += 1
            if seen % part[0] != part[1]:
                continue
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
    if SRC is None:
        raise SystemExit('사용: py -I -X utf8 tools/wbmerge/test_dfes.py <체인 출력의 base17>')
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
        wrap_guard(tmp)
        r = len(bad)
        print('기능 시험', '통과' if not r else f'실패 {r}건')
        if not r and not os.environ.get("NOMUT"):
            n, live, alive = mutate(vm, bool(os.environ.get('FULL')))
            print(f'변이 {n}개 중 못 잡은 것 {live}개')
            for a in alive:
                print('   ', a)
        sys.exit(1 if r else 0)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


if __name__ == '__main__':
    main()
