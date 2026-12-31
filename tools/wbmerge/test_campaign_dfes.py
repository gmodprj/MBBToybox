"""Exercise assembled 13+19 DFES transitions against a disposable world."""
import copy
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
_args = sys.argv.copy()
import test_dfes as T
from pf_hooks import sym
from port_items import KINDS

sys.argv[:] = _args


class VM(T.VM):
    # dpl_load, dpl_found and tx32_init still run. No presentation is open.
    STUB = T.VM.STUB | {'dpl_name', 'dpl_rules', 'dpl_release', 'nfr_tell', 'tx_cycle', 'dpl_tick'}
    draws = 0

    def run(self, name, *args):
        if name == 'lift_siege':
            self.parties[args[0]]['slots'][54] = -1
        if name == 'give_center_to_faction':
            self.party_fac[args[0]] = args[1]
            return
        super().run(name, *args)

    def extra(self, n, a, v, loc):
        if n == 'faction_set_color':
            return True
        if n == 'store_random_in_range':
            self.draws += 1
        return super().extra(n, a, v, loc)

    def extra_cond(self, n, a, v):
        if n == 'party_is_active':
            return v(0) in self.parties and self.parties[v(0)].get('active', True)
        if n == 'faction_slot_ge':
            return self.fslots.get((v(0), v(1)), 0) >= v(2)
        if n == 'is_presentation_active':
            return False
        return super().extra_cond(n, a, v)


class World(T.G):
    def __init__(self, vm):
        super().__init__(vm)
        self.tx = vm.trp['trp_tx32_state']
        self.ext = vm.trp['trp_tx32_ext']
        self.garrison = vm.N['p'].index('p_garrison_plus_lords')
        vm.strength[self.garrison] = 50000
        for k in range(13, 32):
            for f in range(15, 20):
                vm.relation[self.get(k, 0), f] = vm.relation[f, self.get(k, 0)] = 0
        self.initial = {name: copy.deepcopy(getattr(vm, name)) for name in (
            'tslots', 'fslots', 'tslot6', 'killed', 'party_fac', 'fac_of', 'parties', 'members',
            'companions', 'pos', 'strength', 'vars', 'relation', 'regs', 'day', 'hours', 'roll')}

    def reset(self):
        for name, value in self.initial.items():
            setattr(self.vm, name, copy.deepcopy(value))
        self.vm.asked.clear()
        self.vm.calls.clear()

    def get(self, k, offset):
        return self.vm.tslots.get((self.S if k < 13 else self.tx, 100+64*k+offset), 0)

    def expedition(self, k):
        return tuple(self.vm.tslots.get((self.ext, col+k), 0) for col in (320, 352, 386, 418))

    def spawn(self, k, seat=0):
        v = self.vm
        t, pt = self.get(k, 2+seat), self.get(k, 5+seat)
        p = max([2000, *v.parties])+1
        v.parties[p] = dict(pt=pt, slots={}, pris={}, banner=0)
        v.members[p] = {t: 1, v.trp['trp_bandit']: 200}
        v.party_fac[p] = self.get(k, 0)
        v.pos[p] = v.pos[self.t0]-20
        v.strength[p] = 60001
        v.run('tx_neutral_flag', p)
        return p


def transitions(g):
    v, c = g.vm, g.t0
    for k in range(32):
        g.reset()
        f, h = g.get(k, 0), g.get(k, 2)
        p = g.spawn(k)
        icon = 329+k-13 if k >= 13 else 0
        assert v.parties[p]['banner'] == icon, k
        v.run('dfes_aim', k)
        assert g.get(k, 20) == c, k
        if k >= 13:
            assert g.expedition(k) == (15, p, c, v.day) and v.relation[f, 15] == -1
        v.run('dfes_drive', k)
        assert v.parties[p]['beh'] == 1 and v.parties[p]['obj'] == c
        v.pos[p] = v.pos[c]
        v.run('dfes_drive', k)
        assert v.parties[c]['slots'][54] == p
        v.parties[p]['battle'] = 0
        v.s('dfes_on', 0)
        v.run('dfes_drive', k)
        assert g.get(k, 20) == c and v.parties[p]['beh'] == 4
        assert v.parties[c]['slots'][54] == p
        v.parties[p]['battle'] = -1
        v.run('dfes_drive', k)
        assert g.get(k, 20) == 0 and v.parties[c]['slots'][54] == -1
        assert g.expedition(k) == (0, 0, 0, 0)
        assert v.relation[f, 15] == (0 if k >= 13 else -20)
        v.run('dfes_capture', p, c)
        assert g.get(k, 9) == 0
        v.s('dfes_on', 1)
        v.run('dfes_aim', k)
        g.take(k, p, c)
        assert g.get(k, 9) == 1 and g.get(k, 10) == 1 and not g.get(k, 20)
        assert v.party_fac[c] == f and v.fslots[f, 300] == 1 and v.fslots[f, 11] > 0
        assert v.fslots[f, 122] == 20 and v.relation[f, 15] == -40
        assert v.parties[p]['banner'] == 0 and not any(g.expedition(k))
        assert v.fslots[f, 11] == (g.get(k, 8) if k == 12 else h)
        v.s('dfes_on', 0)
        v.run('dfes_step', k)
        assert g.get(k, 9) == 1 and v.fslots[f, 8] > 0
        g.lose(c)
        v.run('dfes_step', k)
        assert g.get(k, 9) == 0 and v.fslots[f, 300] == 0
        assert v.fslots[f, 11] == 0
        assert v.parties[p]['banner'] == icon
        assert v.relation[f, 15] == (0 if k >= 13 else -20)
        v.s('dfes_on', 1)
        g.take(k, p, c)
        assert g.get(k, 10) == 2
        for seat in range(3):
            pt = g.get(k, 5+seat)
            v.tslot6[pt, 6] = v.killed[pt] = 1
        v.run('dfes_step', k)
        assert g.get(k, 9) == 2 and v.fslots[f, 8] == -1
        g.lose(c)
        v.run('dfes_step', k)
        assert g.get(k, 9) == 4 and not v.parties[p]['banner']
        g.reset()
        p = g.spawn(k)
        for seat in range(3):
            pt = g.get(k, 5+seat)
            v.tslot6[pt, 6] = v.killed[pt] = 1
        v.run('dfes_step', k)
        assert g.get(k, 9) == 3 and not v.parties[p]['banner']
    print('32 rosters: siege, toggle, foundation, fall, refoundation, crisis, extinction and decline')


def reservations(g):
    v, c = g.vm, g.t0
    g.reset()
    # 모든 지휘관에게 같은 순서로 32개 거점을 보여준다.
    for i in range(32):
        v.pos[c+i] = v.pos[c]+i
    for k in (13, *range(13), *range(14, 32)):
        g.spawn(k)
        v.run('dfes_aim', k)
    assert sorted(g.get(k, 20) for k in range(32)) == list(range(c, c+32))
    for k in range(32):
        g.reset()
        p = g.spawn(k)
        t = g.get(k, 2)
        v.tslots[t, 10] = p
        v.party_fac[p] = 16
        v.run('dfes_hero_party', k, 0)
        assert v.regs[0] == -1
        v.run('dfes_of_party', p)
        assert v.regs[0] == -1
        v.party_fac[p] = g.get(k, 0)
        v.members[p] = {v.trp['trp_bandit']: 1}
        v.run('dfes_capture', p, c)
        assert g.get(k, 9) == 0
    print('32 distinct reservations, 32 wrong owners and 32 leaderless parties excluded')


def boundaries(g):
    v, c = g.vm, g.t0
    for k in range(13, 32):
        g.reset()
        f, t = g.get(k, 0), g.get(k, 2)
        p = g.spawn(k)
        for place in range(c+4, g.v0):
            v.party_fac[place] = 16
        v.draws = 0
        # 순서대로 각각 한 조건만 막는다. 첫 도시 이외의 후보는 거리 80 이상이다.
        v.pos[p] = v.pos[c]-79
        for data, key, blocked, allowed in (
            (v.vars, v.var['dfes_day'], 101, 100), (v.vars, v.var['dfes_chance'], 0, 15),
            (v.parties[p], 'att', c, -1), (v.parties[p], 'battle', 0, -1),
            (v.parties[0]['pris'], t, 1, 0), (v.tslots, (t, 8), c, -1),
            (v.pos, p, v.pos[c]-80, v.pos[c]-79), (v.strength, p, 60000, 60001),
            (v.party_fac, c+3, 16, 15), (v.parties[c]['slots'], 54, 100, -1),
            (v.vars, v.var['players_kingdom'], 15, 0), (v.parties[c]['slots'], 7, 0, -1),
            (v.relation, (f, 15), 1, 0), (v.fslots, (f, 121), 20, 0),
            (v.fslots, (15, 2520+f-14), 30, 0),
        ):
            data[key] = blocked
            v.run('dfes_aim', k)
            assert g.get(k, 20) == 0 and not any(g.expedition(k)), (k, key)
            data[key] = allowed
        v.run('dfes_aim', k)
        # One draw per eligible evaluation, none before the activity day.
        assert g.get(k, 20) == c and v.draws == 15, (k, v.draws)
        v.day += 14
        v.run('dfes_drive', k)
        assert g.get(k, 20) == c
        v.day += 1
        v.run('dfes_drive', k)
        assert not g.get(k, 20) and not any(g.expedition(k)) and not v.relation[f, 15]
    # 큰 전력에서도 직접 곱셈과 같은 결과가 나야 한다.
    for d in (0, 77, 9999, 10000, 50099, 987654321, 2147483647):
        for ratio in (30, 50, 99, 120, 500):
            v.s('dfes_ratio', ratio)
            v.strength[g.garrison] = d
            for delta in (-1, 0, 1):
                attack = max(0, min(2147483647, d*ratio//100+delta))
                v.strength[p] = attack
                v.run('dfes_strong', p, c)
                assert v.regs[0] == int(attack*100 > d*ratio)
    print('19 expeditions: 15 exclusions each, days 14/15 and 105 strength boundaries')


def cancellation(g):
    v, c = g.vm, g.t0
    for why in ('new-owner', 'player', 'fief', 'truce', 'reverse', 'defeat', 'weak', 'war', 'other'):
        g.reset()
        k, f = 31, g.get(31, 0)
        p = g.spawn(k)
        v.run('dfes_aim', k)
        assert g.expedition(k) == (15, p, c, 100)
        for _ in range(2):
            v.run('dfes_load')
            assert g.expedition(k) == (15, p, c, 100) and v.relation[f, 15] == -1
        if why == 'new-owner':
            v.party_fac[c], v.relation[f, 16] = 16, -20
        elif why == 'player':
            v.s('players_kingdom', 15)
        elif why == 'fief':
            v.parties[c]['slots'][7] = 0
        elif why == 'truce':
            v.fslots[f, 121] = 1
        elif why == 'reverse':
            v.fslots[15, 2520+f-14] = 61
        elif why == 'defeat':
            v.parties[p]['active'] = False
            v.parties[c]['slots'][54] = p
        elif why == 'weak':
            v.pos[p], v.strength[p] = v.pos[c], 100
        elif why == 'war':
            v.s('dfes_on', 0)
            v.relation[f, 15] = -40
        elif why == 'other':
            v.party_fac[c+1] = 16
            g.take(k, p, c+1)
            assert v.relation[f, 16] == -40
        v.run('dfes_drive', k)
        assert not any(g.expedition(k)) and not g.get(k, 20), why
        assert v.relation[f, 15] == (-40 if why == 'war' else 0), why
        assert v.parties[c]['slots'][54] == -1, why
        v.relation[f, 15] = -1
        v.run('dfes_drive', k)
        assert v.relation[f, 15] == -1
    g.reset()
    p = g.spawn(13)
    v.party_fac[c+1], v.relation[83, 16] = 16, -20
    v.run('dfes_aim', 13)
    assert g.get(13, 20) == c+1 and not any(g.expedition(13))
    g.reset()
    p = g.spawn(13)
    v.run('dfes_aim', 13)
    v.parties[p]['active'] = False
    replacement = g.spawn(13)
    v.parties[replacement]['beh'] = 8
    v.run('dfes_drive', 13)
    assert v.parties[replacement]['beh'] == 8 and not any(g.expedition(13))
    assert v.relation[83, 15] == 0
    print('10 cancellation routes, two load hooks, no repeated rollback, hostile priority')


def personnel(g):
    v, c = g.vm, g.t0
    g.reset()
    p = g.spawn(9)
    v.party_fac[p] = 2
    g.take(9, p, c)
    assert v.party_fac[p] == 28
    g.lose(c)
    v.run('dfes_step', 9)
    assert v.party_fac[p] == 2
    for k in (0, 13, 31):
        for jail, owner in ((0, 0), (c+1, 0), (c+1, 555)):
            g.reset()
            p, captive = g.spawn(k), g.get(k, 3)
            v.parties[jail]['pris'][captive] = 1
            v.parties[jail]['slots'][7] = owner
            g.take(k, p, c)
            assert v.tslots[captive, 8] == jail and v.tslots[captive, 10] == -1
            v.tslots[captive, 8] = c+2
            g.lose(c)
            v.run('dfes_step', k)
            assert v.parties[jail]['pris'].get(captive, 0) == int(owner == 0)
        g.reset()
        p, f, t, va = g.spawn(k), g.get(k, 0), g.get(k, 2), g.get(k, 8)
        g.take(k, p, c)
        other = v.tslots[va, 10]
        v.fac_of[t] = v.party_fac[p] = v.fac_of[va] = v.party_fac[other] = 16
        v.run('dfes_step', k)
        assert v.fslots[f, 11] != t and v.fac_of[v.fslots[f, 11]] == f
        stale = v.tslots[va+1, 10]
        v.members[stale] = {v.trp['trp_bandit']: 1}
        v.party_fac[stale] = 15
        g.lose(c)
        v.run('dfes_step', k)
        v.run('dfes_step', k)
        for actor in (p, other, stale):
            assert v.parties[actor].get('active', True)
        assert v.tslots[va+1, 10] == -1
        g.take(k, g.spawn(k, 1), c)
        assert v.fac_of[t] == v.fac_of[va] == 16
        assert v.tslots[t, 2] == v.tslots[va, 2] == 2
        for who in [g.get(k, off) for off in (2, 3, 4)] + list(range(va, va+4)):
            v.fac_of[who] = 16
        v.run('dfes_step', k)
        assert v.fslots[f, 11] == -1 and v.fslots[f, 8] == -1
    print('Rufio 2/28/2, player and AI prisoners, foreign lords and recycled parties')


def z3(g):
    """Run the emitted winner gates through prisoner and captor writes, with a fixed battle outcome."""
    g.reset()
    v, c = g.vm, g.t0
    p = g.spawn(13)
    code = v.scripts['game_event_simulate_battle']
    names = [sym(x, v.N, KINDS) for x in code]
    start = names.index('!or:is_between :l29 trp_hero_burilgi trp_omen_seeker')
    add = names.index('party_add_prisoners :l24 :l29 1')
    end = names.index('troop_set_slot :l29 8 :l24')+1
    seizure = names.index('party_get_num_companion_stacks :l27 :l21')-1
    lift = names.index('call_script lift_siege :l22 0')
    transfer = names.index('call_script faction_inflict_war_damage_on_faction :l41 :l43 :l44')+1
    transferred = names.index('call_script give_center_to_faction :l22 :l41')+2
    assert names[seizure] == names[transfer] == 'try_begin'
    captive = v.trp['trp_knight_1_1']
    tx = {v.tslots[g.ext, i] for i in range(500, 717)}
    assert len(tx) == 217
    roles = [*range(300, 319), *range(v.trp['trp_dpl_h_singal_1'], v.trp['trp_dpl_store']), *sorted(tx)]
    for h in [*roles, 299, 319]:
        for active in (0, 2):
            expect = active == 2 and h in roles
            v.tslots[h, 2] = active
            v.members[p] = {h: 1}
            v.parties[p]['pris'].clear()
            v.tslots[captive, 8] = -1
            loc = {21: p, 22: c, 24: p, 29: captive, 30: 60, 41: 83}
            try:
                v.block(code, start, add+1, loc, [])
            except T.TO.Fail:
                assert not expect, (h, active)
            else:
                # The base interpreter omits the engine's accepted count in reg0.
                v.regs[0] = v.parties[p]['pris'].get(captive, 0)
                v.block(code, add+1, end, loc, [])
            assert v.tslots[captive, 8] == (p if expect else -1), (h, active)
            assert v.parties[p]['pris'].get(captive, 0) == int(expect)
            v.block(code, seizure, lift, loc, [])
            assert v.parties[c]['slots'][28] == (h if expect else -1), (h, active)
    for state in (0, 1):
        v.fslots[83, 300] = state
        v.block(code, transfer, transferred, loc, [])
        assert v.party_fac[c] == (83 if state else 15)
    print(f'Z3: {len(roles)} eligible IDs, active/inactive and two outsiders, prisoner, captor and owner')


def campaign(g):
    """60 days of hourly assembled DFES ticks, with fixed forces and map positions."""
    g.reset()
    v, c = g.vm, g.t0
    v.day = v.hours = 0
    assert [v.g('dfes_'+key) for key in ('cnt', 'day', 'ratio', 'chance')] == [0, 60, 120, 15]
    for k in range(32):
        v.pos[c+k] = 5000+200*k
        p = g.spawn(k)
        v.pos[p] = v.pos[c+k]-20
    for hour in range(1, 1441):
        v.hours, v.day = hour, hour//24
        v.run('dfes_tick')
        if hour < 1440:
            assert not any(g.get(k, 20) for k in range(32))
    assert [v.calls.count('dfes_'+n) for n in ('step', 'drive', 'aim', 'sweep')] == [46080, 46080, 7680, 1920]
    assert [g.get(k, 20) for k in range(32)] == list(range(c, c+32))
    v.s('dfes_on', 0)
    v.hours += 1
    v.run('dfes_tick')
    assert not any(g.get(k, 20) or any(g.expedition(k)) for k in range(32))
    print('60 simulated days: 1440 hourly ticks, 32 unique goals at day 60, OFF clears on tick 1441')


def verify(dst):
    if not __debug__:
        raise RuntimeError('Run without -O')
    g = World(VM(dst))
    transitions(g)
    reservations(g)
    boundaries(g)
    cancellation(g)
    personnel(g)
    z3(g)
    campaign(g)


if __name__ == '__main__':
    verify(Path(sys.argv[1]))
