"""Local P1/P2 observations and isolated P3 regression tests (--field DIR)."""
import csv
import ctypes
from pathlib import Path
import re
import sys
from tempfile import TemporaryDirectory
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))
if __name__ == '__main__' and len(sys.argv) < 2:
    sys.exit('사용: test_aafs.py <WSE2 SDK> 또는 --field <격리 후보 모듈>')
import aafs_patch as a


class ObserverTest(unittest.TestCase):
    def test_equipment(self):
        kinds, simple = a.items(a.MODULE / 'item_kinds1.txt')
        self.assertEqual((len(kinds[5]), len(kinds[8])), (50, 71))
        self.assertIn(1111, simple[8])
        self.assertIn(1138, simple[5])
        self.assertFalse(set(simple[8]) & {1664, 1674, 1784})
        self.assertFalse(set(simple[5]) & {1682, 1749})

    def test_operations(self):
        output = a.render(a.MODULE, SDK)
        code = output['main.lua']
        self.assertNotIn('@', code)
        self.assertEqual(set(re.findall(r'\bop\.(\w+)', code)), set(a.LHS+a.CHECK+a.OTHER))
        self.assertNotRegex(code, r'add_missile|set_trigger_result|agent_set_|set_fixed_point|team_give_order')
        self.assertEqual(code.count('game.addItemTrigger(id,-101,'), 1)
        self.assertIn('game.preg[48]=saved', code)
        table = {}
        exec(output['msfiles/header_operations.py'], {'__builtins__': {}}, table)
        self.assertIn(3612, table['can_fail_operations'])
        self.assertIn(3301, table['lhs_operations'])
        self.assertNotIn(3613, table['lhs_operations'])

    def test_fixture(self):
        for src in [a.TRIAL/'fixture.lua', *(a.TRIAL/f'fixture{i}.lua' for i in range(2,23))]:
            code = a.fixture_text(src.read_text('ascii'))
            with self.assertRaises(ValueError):
                a.fixture_text(code + '\nop.add_missile()')
            with self.assertRaises(ValueError):
                a.fixture_text(code.replace('1138,-101', '1138,-80'))
        self.assertTrue((a.TRIAL/'fixture.lua').is_file())

    def test_single_header(self):
        data = {}
        exec(a.header(SDK, True, True), {'__builtins__': {}}, data)
        for op in (1900, 3620):
            self.assertIn(op, data['lhs_operations'])
            self.assertIn(op, data['can_fail_operations'])
        self.assertNotIn(1829, data['lhs_operations'])
        self.assertNotIn('add_missile', a.header(SDK, True))
        self.assertEqual(data['agent_set_item_slot_ammo'], 3305)
        self.assertEqual(data['agent_set_item_slot_modifier'], 3316)
        self.assertNotIn('agent_deliver_damage_to_agent', data)
        for name in ('store_agent_hit_points', 'agent_get_ranged_damage_modifier'):
            self.assertIn(data[name], data['lhs_operations'])
        self.assertFalse({'agent_set_hit_points', 'set_trigger_result'} & data.keys())

    def test_p2_damage_trace(self):
        for file, rev, count, first in (('T07-12.csv', 93, 40, 'look'),
                                        ('T07-12.csv', 94, 9, 'look'),
                                        ('T07-12B.csv', 104, 18, 'direct')):
            rows = self.evidence(file, 'rev', rev)
            self.assertEqual(len(rows), count)
            for n, r in enumerate(rows):
                self.assertEqual(int(r['idx']), n + 1)
                self.assertEqual(r['mode'] == first, n % 2 == 0)
                self.assertEqual((r['create'], r['result']), ('1', 'ended'))
                self.assertEqual(int(r['before']), 40 - n)
                self.assertEqual(int(r['after']), 39 - n)
                self.assertEqual(int(r['debit']), int(r['mode'] == 'direct'))
                self.assertTrue(r['creation'].startswith(r['actor'] + ',1111,0,1138,0,'))
                self.assertEqual((r['troop'], r['body'], r['mod']), ('166', '632', '0'))
                if r['hits'] == '0':
                    self.assertEqual(r['valid'], '0')
                    continue
                self.assertEqual((r['hits'], r['a'], r['v']), ('1', r['actor'], r['victim']))
                self.assertEqual((r['kind'], r['modifier'], r['gloves'], r['gmod']), ('1','100','715','0'))
                self.assertEqual(r['valid'] == '1', r['bone'] == '7')
                self.assertIn('HIT_IN/DECAP/AT_HP/HIT/', r['order'])
                self.assertEqual(r['in_dmg'], r['next_dmg'])
                self.assertEqual(r['dmg'], r['in_dmg'])
                self.assertEqual(r['hp0'], r['hp_at'])
                if r['alive'] == 'true':
                    self.assertIn(int(r['hp0']) - int(r['hp_end']) - int(r['dmg']), (0, 1))
                else:
                    self.assertEqual(r['hp_end'], '0')

    def test_p2_cancel_and_exit(self):
        log = (a.TRIAL / 'T12A.log').read_text('utf8', errors='replace')
        for n, reason in enumerate(('near', 'weapon', 'busy'), 1):
            self.assertIn(f' DROP12 {n} {reason} 0 0 40 nil nil', log)
            self.assertIn(f' VERIFY12 {n} 0 0 40 nil nil', log)
        self.assertIn(' BUSY_REJECT 97 17 1 178 40 nil nil 0', log)
        self.assertIn(' RESULT 98 direct near 0 40 40', log)
        self.assertIn(' RESULT 99 direct switch 0 40 40', log)
        self.assertIn(' CASUALTY 23 15 1 false nil nil 0', log)
        self.assertIn(' OBS12 23 wounded nil nil nil nil 0 1242', log)
        marks = re.findall(r'AAFS12 (\w+) \d+ \d+ false nil nil nil nil 0', log)
        self.assertEqual(marks, ['COUNT_BEFORE_EXIT', 'PRINT_CASUALTIES', 'PRINT_CASUALTIES'])

    def test_fixed_body_observations(self):
        samples = []
        rows = self.evidence('T07-12C.csv', 'rev', 106)
        self.assertEqual(len(rows), 40)
        self.assertEqual(sum(int(row['frames']) for row in rows), 349)
        for i, row in enumerate(rows):
            self.assertEqual(row['mode'], 'direct' if i % 2 else 'look')
            self.assertEqual(row['create'], '1')
            self.assertEqual(int(row['debit']), i % 2)
            self.assertEqual(int(row['before']) - int(row['after']), 1)
            self.assertEqual(row['result'], 'ended')
            if i % 2:
                self.assertEqual(row['restore_ms'], '0')
            if row['hits'] == '1':
                self.assertEqual(row['actor'], row['a'])
                self.assertEqual(row['victim'], row['v'])
                self.assertEqual(row['dmg'], row['in_dmg'])
                self.assertEqual(row['dmg'], row['next_dmg'])
            if row['fixed'] == '1':
                self.assertEqual(row['bone'], '7')
                self.assertEqual(row['goal'], row['target_xyz'])
                self.assertEqual(row['goal'], row['contact_xyz'])
                self.assertEqual(row['start'], row['shooter_xyz'])
                self.assertGreater(int(row['frames']), 0)
                self.assertEqual(float(row['max_anchor']), 0)
                self.assertGreater(int(row['t1']), int(row['t0']))
                self.assertEqual((row['troop'], row['body'], row['mod']), ('166','632','0'))
                samples.append(row)
        for mode in ('look', 'direct'):
            self.assertGreaterEqual(sum(row['mode'] == mode for row in samples), 10)

    def test_fixed_body_pairs(self):
        from statistics import median
        pairs = self.evidence('T07-12C-pairs.csv', 'native_rev', 106)
        self.assertEqual(len(pairs), 15)
        self.assertEqual(sum(int(r['same_target']) for r in pairs), 9)
        for row in pairs:
            self.assertEqual(int(row['native_idx']) + 1, int(row['direct_idx']))
            self.assertEqual(row['same_target'] == '1', row['native_victim'] == row['direct_victim'])
        for mode in ('native', 'direct'):
            self.assertEqual(median(int(row[mode + '_raw']) for row in pairs), 83)
            self.assertEqual(median(int(row[mode + '_dmg']) for row in pairs), 26)

    def test_second_battle_exit(self):
        log = (a.TRIAL / 'T12B.log').read_text('utf8', errors='replace')
        self.assertIn(' FREE_EVENT INIT 19,1111,0,1138,0,', log)
        self.assertIn(' CASUALTY 19 64 1 false nil nil 0', log)
        self.assertIn(' OBS12 19 wounded nil nil nil nil 0 1242', log)
        self.assertIn(' 31394 false nil nil nil nil 0', log)
        self.assertEqual(log.count(' 31478 false nil nil nil nil 0'), 2)
        self.assertNotRegex(log, r'AAFS ERROR|SCRIPT ERROR|main\.lua:\d+')

    def evidence(self, name, key, rev):
        with (a.TRIAL / name).open(encoding='utf8', newline='') as stream:
            return [r for r in csv.DictReader(stream) if r[key] == str(rev)]

    def test_single_trajectories(self):
        for rev, size in ((47, 30), (48, 30), (52, 10), (53, 10)):
            rows = self.evidence('T04B.csv', 'rev', rev)
            self.assertEqual(len(rows), size)
            self.assertGreaterEqual(sum(float(r['error']) <= 3 for r in rows), size * .9)
            for r in rows:
                self.assertEqual(r['reason'], 'ended')
                self.assertEqual((r['init'], r['debits'], r['SURFACE']), ('1', '1', '16,0'))
                self.assertEqual(int(r['before']) - int(r['after']), 1)
                self.assertEqual(int(r['anim']) - int(r['init_f']), 1)
                self.assertLess(int(r['flight']), int(r['invalid']))
                if rev == 47:
                    self.assertEqual((r['los'], r['blocked']), ('false', 'true'))
                    self.assertGreater(float(r['clear']), 1)
                    self.assertGreater(float(r['pt'].split(',')[1]), float(r['crest']))
        blocked = self.evidence('T04B.csv', 'rev', 50)
        self.assertEqual(len(blocked), 10)
        for r in blocked:
            self.assertEqual((r['init'], r['before'], r['after']), ('0','10','10'))

    def test_damage_attribution(self):
        def hits(*versions):
            return [r for v in versions for r in self.evidence('T07C.csv', 'rev', v)]
        for group in (hits(61), hits(62), hits(63), hits(64,65,66,67)):
            rows = [r for r in group if (r['bone'] == 'shield' and r['offhand'] == '1491')
                    or (r['bone'], r['armor'], r['mod']) == ('7', '632', '0')]
            self.assertEqual(len(rows), 10)
            for r in rows:
                self.assertEqual((r['dealer'], r['combat']), ('51', '1'))
                self.assertEqual(r['victim'], r['target'])
                self.assertEqual(int(r['before']) - int(r['after']), 1)

    def test_observed_recovery(self):
        for name, rev in (('T08.csv', 70), ('T08D.csv', 89), ('T08D.csv', 90)):
            rows = self.evidence(name, 'v', rev)
            self.assertEqual(len(rows), 20)
            self.assertEqual([r['ctrl'] for r in rows], ['True', 'False'] * 10)
            for r in rows:
                self.assertEqual(r['frames'], r['n'])
                if r['ctrl'] == 'True':
                    self.assertLessEqual(int(r['ms']), 500)
                    if rev != 70:
                        self.assertEqual(r['alert_f'], r['off'])
                if rev == 70:
                    self.assertEqual(int(r['before']) - int(r['after']), 1)
                    self.assertEqual(r['init'], '1')
                else:
                    self.assertEqual(r['init'], '0')
                    self.assertGreater(int(r['attempts']), 0)
                    if rev == 90:
                        self.assertEqual(r['after'], '40')

    def test_linked_field_shot(self):
        log = (a.TRIAL / 'T07C.log').read_text('utf8', errors='replace')
        start = log.index(' SIGHT ridge ', log.index(' TRIAL 81 1 '))
        end = log.index(' BACK_END 81 1 true 39 38', start)
        block = log[start:end]
        order = [' SIGHT ridge false true -1 ', ' CALL 81 56 ', ' INIT 56,1111,0,1138,0,',
                 ' RESTORE call 0', ' DEBIT 40 39', ' SURFACE 56,0 ', ' INVALID ',
                 ' BRIDGE 81 56 1 40 39', ' BACK 81 56 ', ' INIT 56,1111,0,1138,0,',
                 ' INVALID ']
        idx = 0
        for token in order:
            idx = block.index(token, idx) + len(token)
        self.assertEqual(block.count(' INIT '), 2)
        self.assertEqual(block.count(' CALL '), 1)
        self.assertEqual(block.count(' DEBIT '), 1)
        self.assertNotIn(' DUPLICATE ', block)

    def test_single_gates(self):
        text = (a.TRIAL/'T04-single.lua').read_text('ascii')
        self.assertEqual(text.count('op.add_missile'), 1)
        self.assertNotIn('op.agent_set_ammo', text)
        self.assertIn('q.siteTested', text)
        self.assertIn('q.manualTested', text)
        self.assertLess(text.index('q.phase="PROCESSING"'), text.index('pcall(op.add_missile'))
        self.assertNotIn('op.set_trigger_result', text)
        table = {}
        exec(a.header(SDK, True, True), {'__builtins__': {}}, table)
        self.assertFalse(set(re.findall(r'\bop\.(\w+)', text)) - table.keys())

    def test_lua_syntax(self):
        # Parse the local scripts without running the game, hooks or the chunks.
        lib = a.TRIAL/'runtime/lua5164.dll'
        self.assertEqual(a.digest(lib), '5de855d3518bbd78e83728c280ec63fecdefdc9c60762b460ad34c5a073c7a61')
        lua = ctypes.CDLL(str(lib))
        lua.luaL_newstate.restype = ctypes.c_void_p
        lua.luaL_loadbuffer.argtypes = [ctypes.c_void_p, ctypes.c_char_p,
                                        ctypes.c_size_t, ctypes.c_char_p]
        lua.lua_close.argtypes = [ctypes.c_void_p]
        for path in a.TRIAL.glob('*.lua'):
            with self.subTest(file=path.name):
                code = path.read_bytes()
                if path.name == 'observer.lua':
                    code = a.render(a.MODULE, SDK)['main.lua'].encode('ascii')
                state = lua.luaL_newstate()
                self.assertTrue(state)
                try:
                    self.assertEqual(lua.luaL_loadbuffer(state, code, len(code), b'trial'), 0)
                finally:
                    lua.lua_close(state)

    def test_recorded_pairs(self):
        with (a.TRIAL/'T02b.csv').open(encoding='utf8', newline='') as stream:
            rows = [r for r in csv.DictReader(stream) if r['rev']=='5']
        self.assertEqual(len(rows), 20)
        self.assertEqual(len({r['origin'] for r in rows}), 1)
        self.assertEqual(len({r['mark'] for r in rows}), 1)
        for i, row in enumerate(rows):
            self.assertEqual(int(row['number']), i+1)
            self.assertEqual(row['detail'], str(bool(i % 2)))
            self.assertEqual(row['state'].split('/')[2:8], ['1111','-1','1111','0','1138','0'])
            self.assertEqual(int(row['before']), 37-i)
            self.assertEqual(int(row['after']), 36-i)
            self.assertEqual(row['after'], row['end_qty'])
            if i % 2:
                self.assertEqual(rows[i-1]['target'], row['target'])
                self.assertTrue(row['init'].startswith('43,1111,0,1138,0,'))
                self.assertGreater(int(row['samples']), 0)
                self.assertLess(int(row['contact_ms']), int(row['invalid_ms']))
                self.assertEqual(row['surface'], '5' if row['shield'] else '1')
                self.assertNotEqual(bool(row['hit']), bool(row['shield']))
            else:
                self.assertFalse(row['init'] or row['surface'] or row['invalid_ms'])

    def test_exit_series(self):
        for name, actor, shots, direct, hits in (('A', 23, 49, 24, 47), ('B', 19, 18, 9, 18), ('C', 19, 40, 20, 40)):
            data = (a.TRIAL / f'T12{name}.log').read_text('utf8', errors='replace')
            self.assertNotRegex(data, r'AAFS ERROR|SCRIPT ERROR|main\.lua:\d+| DUPLICATE | FLIGHT_HAZARD ')
            self.assertEqual(len(re.findall(r' RESULT (?:93|94|104|106) (?:look|direct) ended 1 ', data)), shots)
            self.assertEqual(data.count(' DEBIT '), direct)
            self.assertEqual(data.count(' RESTORE call 0'), direct)
            self.assertEqual(data.count(' HIT_IN '), hits)
            self.assertEqual(data.count(' DECAP '), hits)
            event = re.search(rf' (\d+) (\d+) \d+ CASUALTY {actor} \d+ 1 false nil nil 0', data)
            after = re.search(rf' (\d+) (\d+) \d+ OBS12 {actor} wounded nil nil nil nil 0 1242', data)
            self.assertIsNotNone(event)
            self.assertIsNotNone(after)
            self.assertEqual(int(after[1]) - int(event[1]), 1)
            self.assertIn(int(after[2]) - int(event[2]), (12, 13, 15))
            marks = re.findall(r'AAFS12 (\w+) \d+ \d+ false nil nil nil nil 0', data)
            self.assertEqual(marks, ['COUNT_BEFORE_EXIT', 'PRINT_CASUALTIES', 'PRINT_CASUALTIES'])

    def test_exit_header_is_opt_in(self):
        with self.assertRaises(ValueError):
            a.header(SDK, exit_trial=True)
        ops = {}
        exec(a.header(SDK, True, True, exit_trial=True), {'__builtins__': {}}, ops)
        for name, value in [('call_script', 1), ('agent_start_running_away', 1751), ('remove_agent', 1755),
                            ('agent_deliver_damage_to_agent', 1722), ('finish_mission', 1907)]:
            self.assertEqual(ops[name], value)
            self.assertNotIn(name, a.header(SDK, True, True))

    def test_exit_trials_13(self):
        for rev, status, count in ((113, 'wounded', 12), (115, 'routed', 10), (119, 'dead', 10)):
            rows = self.evidence('T08-13.csv', 'rev', rev)
            self.assertEqual(len({row['actor'] for row in rows}), count * 2)
            for controlled in ('true', 'false'):
                group = [r for r in rows if r['controlled'] == controlled]
                self.assertEqual(len(group), count)
                for r in group:
                    self.assertEqual((r['status'], r['rounds']), (status, '40'))
                    self.assertLessEqual(int(r['duration_ms']), 500)
                    self.assertEqual(int(r['pre_frame']) + 2, int(r['stimulus_frame']))
                    self.assertEqual(r['stimulus_frame'], r['clear_frame'])
                    self.assertLess(int(r['clear_frame']), int(r['result_frame']))
        with (a.TRIAL / 'T08-13-end.csv').open(encoding='utf8', newline='') as f:
            ends = list(csv.DictReader(f))
        self.assertEqual(len(ends), 20)
        for i, r in enumerate(ends, 1):
            self.assertEqual(int(r['mission']), i)
            self.assertEqual(int(r['order']), 123000 + i)
            self.assertEqual(r['controlled'], str(bool(i % 2)).lower())
            self.assertLessEqual(int(r['duration_ms']), 500)

    def test_first_hits_13(self):
        with (a.TRIAL / 'T07-13-all.csv').open(encoding='utf8', newline='') as f:
            rows = list(csv.DictReader(f))
        self.assertEqual(len(rows), len({(r['rev'], r['victim']) for r in rows}))
        for r in rows:
            self.assertEqual((r['result'], r['create']), ('ended','1'))
            self.assertEqual(int(r['before']) - int(r['after']), 1)
            self.assertEqual(int(r['debit']), int(r['mode']=='direct'))
            if r['hits'] == '0':
                self.assertEqual(r['surface'], r['actor'] + ',0')
                self.assertEqual((r['fixed'], r['order']), ('0', 'INIT/SURFACE/INVALID'))
                self.assertEqual(r['dmg'], '')
                continue
            self.assertEqual((r['hits'], r['surface']), ('1', r['actor'] + ',1'))
            self.assertEqual((r['actor'], r['victim']), (r['a'], r['v']))
            self.assertEqual((r['hp0'], r['hp_at'], r['modifier']), ('60','60','100'))
            self.assertEqual((r['body'],r['troop'],r['mod'],r['gloves'],r['gmod']), ('632','166','0','715','0'))
            self.assertEqual((r['in_dmg'], r['next_dmg']), (r['dmg'], r['dmg']))
            self.assertIn(60 - int(r['hp_end']) - int(r['dmg']), (0,1))
            if r['fixed']=='1':
                self.assertEqual(r['bone'], '7')
                self.assertEqual(r['goal'], r['target_xyz'])
                self.assertEqual(r['goal'], r['contact_xyz'])
                self.assertEqual(float(r['max_anchor']), 0)
        for mode in ('look','direct'):
            self.assertGreaterEqual(sum(r['fixed']=='1' and r['mode']==mode for r in rows), 10)

    def test_target_trial_is_isolated(self):
        with self.assertRaises(ValueError):
            a.header(SDK, target_trial=True)
        trial = a.header(SDK, True, True, exit_trial=True, target_trial=True)
        self.assertEqual(set(trial.splitlines()), set((a.TRIAL/'header14.txt').read_text().splitlines()))
        self.assertNotIn('spawn_agent =', a.header(SDK, True, True))
        before = (a.TRIAL/'mission-before14.txt').read_bytes()
        after = a.trial_morale_guard(before)
        self.assertEqual(after, (a.TRIAL/'mission-trial14.txt').read_bytes())
        self.assertEqual(len(before.splitlines()), len(after.splitlines()))
        self.assertEqual(sum(x != y for x, y in zip(before.splitlines(), after.splitlines())), 1)
        for bad in (after, before + b' ', b''):
            with self.assertRaises(ValueError):
                a.trial_morale_guard(bad)

    def test_flight_evidence_14(self):
        log = (a.TRIAL / 'T14B.log').read_text('utf8', errors='replace')
        self.assertNotRegex(log, r'AAFS ERROR|SCRIPT ERROR|main\.lua:\d+| DUPLICATE | FLIGHT_HAZARD | OUTSIDE ')
        with (a.TRIAL / 'T07-14.csv').open(encoding='utf8', newline='') as f:
            rows = list(csv.DictReader(f))
        self.assertEqual(len(rows), len({r['victim'] for r in rows}))
        self.assertEqual(len(rows), log.count(' RESULT '))
        self.assertEqual(len(rows), log.count(' INIT '))
        self.assertEqual(sum(r['hits']=='1' for r in rows), log.count(' HIT_IN '))
        for r in rows:
            with self.subTest(revision=r['rev'], shot=r['idx']):
                self.assertEqual((r['create'], r['result']), ('1', 'ended'))
                self.assertEqual(r['creation'].split(',')[:5], [r['actor'],'1111','0','1138','0'])
                self.assertEqual(int(r['before']) - int(r['after']), 1)
                direct = r['mode'] != 'look'
                self.assertEqual(int(r['debit']), int(direct))
                if direct:
                    self.assertTrue(0 <= int(r['restore_ms']) <= 500)
                self.assertEqual((r['start'],r['goal']), (r['shooter_xyz'],r['target_xyz']))
                self.assertEqual(float(r['max_anchor']), 0)
                self.assertIn(r['body'], ('632','377'))
                self.assertEqual((r['troop'], r['mod'], r['gloves'], r['gmod']), ('166','0','715','0'))
                self.assertEqual((r['hp0'], r['modifier']), ('60','100'))
                if r['hits']=='0':
                    self.assertEqual(r['surface'],r['actor']+',0')
                    self.assertEqual(r['order'], 'INIT/DEBIT/SURFACE/INVALID' if direct else 'INIT/SURFACE/INVALID')
                    self.assertEqual(r['dmg'], '')
                    continue
                self.assertEqual((r['hits'], r['surface']), ('1', r['actor']+',1'))
                self.assertEqual((r['actor'], r['victim'], r['hp0']), (r['a'],r['v'],r['hp_at']))
                self.assertEqual((r['ammo'],r['bow'],r['wm'],r['am']), ('1138','1111','0','0'))
                self.assertEqual(r['contact_xyz'], r['goal'])
                self.assertEqual((r['in_dmg'],r['next_dmg']), (r['dmg'],r['dmg']))
                if r['alive']=='true':
                    self.assertIn(60-int(r['hp_end'])-int(r['dmg']), (0,1))
                else:
                    self.assertEqual(r['hp_end'],'0')
        eligible = [r for r in rows if r['rev']!='144' and r['fixed']=='1' and r['body']=='632']
        for mode in ('look','direct','tuned','replay'):
            self.assertGreaterEqual(sum(r['mode']==mode for r in eligible),10)
        pilot = {r['start14'] for r in rows if r['rev']=='144' and r['fixed']=='1'}
        self.assertTrue(pilot)
        for r in rows:
            if r['mode']=='replay' and int(r['rev'])<155:
                self.assertIn(r['start14'],pilot)

    def test_common_support_14(self):
        with (a.TRIAL / 'T07-14.csv').open(encoding='utf8', newline='') as f:
            rows = list(csv.DictReader(f))
        with (a.TRIAL / 'T07-14-common.csv').open(encoding='utf8', newline='') as f:
            evidence = {(r['rev'],r['idx']): r for r in csv.DictReader(f)}
        keys = ('pitch','yaw','prev_speed','x','y','z','raw')
        reviewed = set()
        for speed in ('106','107'):
            for armor in ('632','377'):
                groups = []
                for mode in ('look','replay'):
                    g = [r for r in rows if r['fixed']=='1' and r['mode']==mode and r['body']==armor
                         and 145<=int(r['rev'])<155 and (int(r['rev'])>=151)==(speed=='106')]
                    self.assertGreaterEqual(len(g),10)
                    if mode=='replay':
                        self.assertEqual({r['setting'] for r in g},{speed})
                    groups.append(g)
                for g, other in (groups, groups[::-1]):
                    limits = {k:(min(float(r[k]) for r in other), max(float(r[k]) for r in other))
                              for k in keys}
                    for r in g:
                        row_id = (r['rev'],r['idx'])
                        reviewed.add(row_id)
                        hit = evidence[row_id]
                        self.assertEqual((hit['speed'],hit['armor'],hit['mode'],hit['dmg']),
                                         (speed,armor,r['mode'],r['dmg']))
                        self.assertEqual(int(hit['shared']),int(all(lo<=float(r[k])<=hi
                                         for k,(lo,hi) in limits.items())))
        self.assertEqual(set(evidence),reviewed)

    def test_repeated_shots_14(self):
        with (a.TRIAL / 'T07-14.csv').open(encoding='utf8', newline='') as f:
            shots = [r for r in csv.DictReader(f) if int(r['rev'])>=155]
        with (a.TRIAL / 'T07-14-triples.csv').open(encoding='utf8', newline='') as f:
            results = list(csv.DictReader(f))
        self.assertEqual(len(results)*3,len(shots))
        self.assertGreaterEqual(sum(r['status']=='valid' for r in results),10)
        for i, result in enumerate(results):
            group = shots[3*i:3*i+3]
            self.assertEqual(len({r['rev'] for r in group}),1)
            self.assertEqual([r['mode'] for r in group],['look','replay','replay'])
            self.assertEqual({r['body'] for r in group},{'632'})
            self.assertEqual({r['setting'] for r in group[1:]},{'106'})
            self.assertEqual(len({r['start14'] for r in group}),1)
            valid = all(r['fixed']=='1' for r in group) and len({r['raw'] for r in group})==1
            self.assertEqual(valid, result['status']=='valid')
            for name,r in zip(('native','first','second'),group):
                for key in ('victim','bone','raw','dmg','pitch','yaw','point'):
                    self.assertEqual(result[name+'_'+key],r[key])

    def test_guard(self):
        with TemporaryDirectory(dir=a.TRIAL) as folder:
            root = Path(folder)
            (root/'item_kinds1.txt').write_bytes(b'invalid')
            with self.assertRaises(ValueError):
                a.render(root, SDK)


def field_checks(root):
    """Check the actual emitted scripts with the ui8 interpreter and synthetic actors."""
    if not __debug__:
        raise RuntimeError('Run with assertions enabled')
    import math
    import test_rtc_intra as T
    A = a
    from test_rtc_intra import t
    m = t.H.Module(root, T.B.load_names(root))

    class VM(T.VM):

        def __init__(self):
            super().__init__(m)
            self.scripts.update({n: m.sym(ops) for n, (_, _, ops) in m.scripts().items() if n.startswith('aafs_')})
            self.strings.update({A.aq(k): v for k, v in A.TXT.items()})
            self.g.update(rtc_dep=3, rtc_t0=6, rtc_fl=16)
            self.mission = 'mst_lead_charge'
            self.modifiers = {}
            self.anim = {}
            self.launched = []
            self.held = {}
            self.ncb = 1
            self.danger = False
            self.contact = False
            self.obstacle = set()
            self.shooter = None
            self.draw_writes = 0
            self.panel_writes = 0

        def op(self, n, a, loc, params):
            v = lambda k: self.val(a[k], loc)
            out = lambda x: self.put(a[0], x, loc)
            if n.startswith('overlay_set_') and 0 <= v(0) < 10:
                self.panel_writes += 1
            if n.startswith('overlay_set_') and v(0) >= 11:  # Exclude panel and target label.
                self.draw_writes += 1
            if n == 'position_has_line_of_sight_to_position':
                if v(1) == 35 and getattr(self, 'arc_hidden', False):
                    return False
                return not getattr(self, 'occluded', False)
            if n == 'val_mod':
                out(v(0) - int(v(0)/v(1))*v(1))
                return True
            if n == 'store_sqrt':
                out(int(math.sqrt(v(1) * self.mult)))
                return True
            if n == 'agent_get_ranged_damage_modifier':
                out(100)
                return True
            if n == 'agent_slot_ge':
                return self.aslot.get((v(0), v(1)), 0) >= v(2)
            if n == 'store_cur_mission_template_no':
                out(self.mission)
            elif n == 'store_current_scene':
                out(11)
            elif n == 'agent_get_item_slot_modifier':
                out(self.modifiers.get((v(1), v(2)), 0))
            elif n == 'agent_get_ammo_for_slot':
                out(self.ammo.get(v(1), 40))
            elif n == 'agent_get_wielded_item':
                out(self.held.get(v(1), 1111))
            elif n == 'agent_get_wielded_item_slot_no':
                out(0)
            elif n == 'store_mission_timer_a_msec':
                out(self.time)
            elif n == 'agent_get_animation':
                out(self.anim.get(v(1), -1))
            elif n == 'agent_set_animation':
                self.anim[v(0)] = v(1)
            elif n == 'agent_set_look_target_position':
                pass
            elif n in ('agent_get_defend_action', 'agent_get_attack_action'):
                out(0)
            elif n == 'agent_get_speed':
                self.P(v(0)).o = [0.0, 0.0, 0.0]
                if v(0) == 40:
                    self.shooter = v(1)
            elif n == 'position_get_length':
                out(round(math.hypot(*self.P(v(1)).o) * self.mult))
            elif n == 'store_skill_level':
                out(13)
            elif n == 'store_proficiency_level':
                out(440)
            elif n == 'position_get_vector_to_position':
                x = [b - c for b, c in zip(self.P(v(3)).o, self.P(v(2)).o)]
                self.P(v(1)).o = x
                out(round(math.hypot(*x) * self.mult))
            elif n == 'position_copy_origin':
                self.P(v(0)).o = self.P(v(1)).o[:]
            elif n == 'store_atan2':
                out(round(math.degrees(math.atan2(v(1), v(2))) * self.mult))
            elif n == 'cast_ray':
                if v(2) == 43:
                    origin = self.P(43).o
                    axis = self.P(43).axis(1)
                    length = v(3) / self.mult
                    assert 0 < length <= 8.01
                    self.pick_calls += 1
                    if self.pick_calls == self.block_step:
                        out(self.block_type)
                        self.P(42).o = list(origin)
                        return True
                    if axis[2] >= 0 or not 0 <= -origin[2] / axis[2] <= length:
                        return False
                    self.P(42).o = [x - d * origin[2] / axis[2] for x, d in zip(origin, axis)]
                    out(-1)
                    return True
                if hasattr(self, 'ray_points'):
                    self.ray_points.append(tuple(self.P(v(2)).o))
                if not self.contact and self.shooter not in self.obstacle:
                    return False
                out(84)
                return True
            elif n == 'teams_are_enemies':
                return v(0) != v(1)
            elif n == 'agent_get_bone_position':
                self.P(v(0)).o = self.body[v(1)].o[:]
                self.P(v(0)).o[2] += 1.47
            elif n == 'add_missile':
                self.launched.append((v(0), v(2)))
                self.cb = [v(0), 1111, 0, 1138, 0, 1]
                for z in range(self.ncb):
                    self.run_script('aafs_created')
            elif n == 'store_trigger_param_1' and hasattr(self, 'cb'):
                out(self.cb[0])
            elif n == 'store_trigger_param' and hasattr(self, 'cb'):
                out(self.cb[v(1) - 1])
            elif n == 'agent_set_item_slot_ammo':
                self.ammo[v(0)] = v(2)
            else:
                return super().op(n, a, loc, params)
            return True

    def fresh(k=4):
        v = VM()
        v.men(k, 1, 1242)
        v.g.update(rtc_dep=3, rtc_t0=6, rtc_fl=16)
        v.listen = {1}
        v.body[7].o = [-50.0, -40.0, 0.0]
        for j in range(20, 20 + k):
            v.gearof[j, 0] = 1111
            v.gearof[j, 1] = 1138
            v.body[j].o = [(j - 20) * 4.0, 0.0, 0.0]
        v.aslot[7, 3099] = 3
        return v

    def open_ui(v):
        v.call('rtc_ord_click', 1, 103)
        return (v.slot(A.STATE), v.slot(A.REASON))

    def high_arc_checks():
        # Compare the emitted VM's ray positions to a time-domain integration
        # independent of the fitted horizontal-space correction in the generator.
        for distance, height in [(38, -17.9), (40, 0), (75, -1.47), (80, 0),
                                 (120, 6), (122, 17.9)]:
            v = fresh(1)
            assert open_ui(v) == (1, 0)
            v.aslot[7, A.PY] = distance * 100
            v.aslot[7, A.PZ] = round((height + 1.47) * 100)
            v.aslot[7, A.STATE] = 2
            v.ray_points = []
            v.call('aafs_prepare', 1)
            assert v.slot(A.OK) == 1 and len(v.ray_points) == distance
            preview = list(v.ray_points)
            v.ray_points.clear()
            v.time += 1400
            v.call('aafs_settle')
            assert v.ray_points == preview and len(v.launched) == 1
            actor, speed = v.launched[0]
            assert 17000 <= speed <= 44000
            assert v.aslot[actor, A.REQUEST_SPEED] == speed
            assert v.aslot[actor, A.MISSILE_ID] == 1
            vx = speed / 1000 / math.hypot(1, 1.5)
            vz = 1.5 * vx
            x, z, t = 0., 1.47, 0.
            for i, point in enumerate(preview + [(0, distance, height + 1.47)]):
                assert abs(point[1] - i) < .03
                while i - x > 1.e-8:
                    dt = min(.005, (i - x) / vx)
                    drag = .002 * math.hypot(vx, vz)
                    ax, az = -drag * vx, -9.81 - drag * vz
                    x += (vx + .5 * ax * dt) * dt
                    z += (vz + .5 * az * dt) * dt
                    vx += ax * dt
                    vz += az * dt
                    t += dt
                assert abs(point[2] - z) < .3, (distance, height, i, point, z)
            assert t < 9 and vz < 0 and max(p[2] for p in preview) > height + 3
        for distance, height in [(37, 0), (123, 0), (75, 19), (75, -19)]:
            v = fresh(1)
            open_ui(v)
            v.aslot[7, A.PY] = distance * 100
            v.aslot[7, A.PZ] = round((height + 1.47) * 100)
            v.aslot[7, A.STATE] = 2
            v.call('aafs_prepare', 1)
            assert v.slot(A.BLOCK) == 1 and not v.launched and not v.ammo
        print('A1 high arc: sampled safety path, release speed, flight and bounds OK')

    def pick_checks():
        def pick(origin, dest, step=0, kind=-1):
            v = fresh()
            assert open_ui(v) == (1, 0)
            v.bounds = ((-1000, -1000), (1000, 1000))
            v.cam.o = list(origin)
            d = math.dist(origin, dest)
            v.ray = (origin, [(y-x)/d for x, y in zip(origin, dest)])
            v.pick_calls, v.block_step, v.block_type = 0, step, kind
            v.run_script('aafs_target')
            return v
        for mode in (0,1,2):
            for x,y in [(24,216),(216,24),(120,114)]:
                v=fresh()
                v.bounds=((24,24),(216,216))
                v.aslot[7,A.STATE]=mode
                v.P(50).o=[x,y,35]
                v.run_script('rtc_cam_apply')
                edge=5 if mode==1 else 0
                assert [v.g['rtc_px'],v.g['rtc_py']]==[max(2400+edge,min(21600-edge,i*100)) for i in [x,y]]
        print('T10 camera stays in bounds only while picking OK')
        for o in [(222, 100, 35), (189, 18, 44), (110, 98, 33), (82, 110, 50)]:
            d = (110, 139, 0)
            v = pick(o, d)
            assert v.regs[0] == 1 and v.slot(A.STATE) == 2 and v.pick_calls >= 4, (o, v.pick_calls, v.slot(18440))
            assert math.dist(d, [v.slot(k)/100 for k in (A.PX,A.PY,A.PZ)]) < .45
            for i in [1, 3]:
                for kind in [-1, 84]:
                    v = pick(o, d, i, kind)
                    assert v.regs[0] == 0 and v.slot(A.STATE) == 1 and v.pick_calls == i and not v.launched
        v = pick((0,0,20), (0,20,30))
        assert v.pick_calls == 0 and v.slot(A.STATE) == 1
        print('T10 continuous camera casts, terrain, near hits, trees, props and sky OK')

    def input_checks():
        def frame(v, x=500, y=330, zone=0, press=(), held=(), dt=16):
            v.time += dt
            v.clicked, v.down = set(press), set(held)
            v.call('aafs_input',x,y,zone)
        for mode in ('shift','drag','map','panel','card','gap','pause','right','escape','stand','charge','volley','auto','fire'):
            v = fresh()
            assert open_ui(v) == (1, 0)
            if mode in ('escape','right','stand','charge','volley','auto','fire'):
                key = {'escape':1,'right':225}.get(mode)
                frame(v, press=[key if key else v.gkey({'charge':85,'stand':86,'volley':90,'fire':91,'auto':92}[mode])])
                assert v.slot(A.STATE) == 0,mode
            else:
                frame(v, y=101 if mode in ('panel','gap') else 330, x=510 if mode=='gap' else 575,
                      zone=17 if mode in ('map','card') else 0, press=[224],held=[224,42] if mode=='shift' else [224])
                frame(v, x=575 if mode!='drag' else 588,dt=215 if mode=='pause' else 16)
                assert v.slot(A.DOWN)==0 and v.slot(18440)==0 and v.slot(A.STATE)!=2,mode
            assert not v.orders and not v.launched and not v.ammo
        for order in [0, 1, 2, 11, 14]:
            v = fresh()
            v.morder[1, 1] = 0
            v.opos[1, 1] = (12, 22, 0)
            assert open_ui(v) == (1, 0)
            v.aslot[7, A.PY] = 8000
            v.aslot[7, A.STATE] = 2
            v.call('aafs_prepare', 1)
            assert v.slot(A.STATE) == 3
            v.morder[1, 1] = order
            v.opos[1, 1] = (13, 22, 0)
            frame(v, dt=1401)
            assert v.slot(A.STATE) == 5 and v.slot(A.REASON) == 6, order
            assert not v.launched and not v.ammo and not v.orders
            assert v.morder[1, 1] == order and v.opos[1, 1] == (13,22,0)
            assert all(v.aslot[j,A.PENDING] == 0 for j in range(20,24))
        print('T12 movement and hold-point replacement during draw OK')
        print('T10/12 held keys, drag, zones, input gap, cancel and command priority OK')

    def mark_checks():
        # Force a common projected centre, preserving the actual RTC spreading loop.
        for active, aim, rows in [(0, 375, [375,397,419]), (1, 375, [279,301,323,470,492]),
                                  (1, 285, [380,402,424])]:
            v = fresh()
            v.g.update(rtc_mkf=1, rtc_bh=0)
            v.aslot[7, A.ARC_ACTIVE] = active
            v.aslot[7, A.DIV] = 8
            v.aslot[7, A.ARC_PIXELS+A.ARC_STEPS] = aim*1000+500
            v.scripts['rtc_mark_at'] = ['assign reg0 1','assign reg1 500',f'assign reg2 {aim}']
            v.scripts['rtc_zone_hit'] = ['assign reg0 0']
            for k in range(9):
                v.g['rtc_fn'+str(k)] = int(k < len(rows))
                v.g['rtc_ol'+str(k)] = 100+k
                v.g['rtc_om'+str(k)] = 110+k
                v.ovl[100+k] = {'pos': (500,aim)}
                v.ovl[110+k] = {}
            v.call('rtc_marks',1)
            ys = [v.ovl[100+k]['pos'][1] for k in range(len(rows))]
            assert ys == rows, (active, aim, ys)
        print('T10 RTC stacked labels, inactive, upper and lower aim OK')

    def panel_checks():
        v = fresh()
        assert open_ui(v) == (1,0)
        v.aslot[7,A.BASE_OV] = 0
        v.ovl = {k:{'display':0} for k in range(11+A.ARC_N)}
        v.aslot[7,A.STATE] = 2
        v.aslot[7,A.REPRESENTATIVE] = -1
        assert A.PANEL_STATE==18833 and len(A.PANEL_FIELDS)==9
        for key in (A.STATE,*A.PANEL_FIELDS):
            if key != A.STATE:
                v.aslot[7,key] = v.slot(key)+1
            v.panel_writes = 0
            v.call('aafs_show')
            assert v.panel_writes>0,key
            v.ovl[10]['display']=1
            v.panel_writes = 0
            v.call('aafs_show')
            assert v.panel_writes==0 and v.ovl[10]['display']==0,key
        for state in (1,2,3,2,4,2,5,2,0,2):
            v.aslot[7,A.STATE]=state
            v.panel_writes=0
            v.call('aafs_show')
            assert v.panel_writes>0, state
        print('T10 panel cache invalidation, marker clearance and re-entry OK')

    def settle_checks():
        # Isolate dispatch from geometry. The shot tests below use the live release script.
        for n,limit in [(20,3),(48,3),(49,4),(100,7),(300,19)]:
            v=fresh(n)
            assert open_ui(v)==(1,0)
            v.aslot[7,A.STATE]=3
            v.scripts['aafs_release']=['get_player_agent_no :l9','store_script_param_1 :l3',A.write(A.PENDING,0,':l3'),*A.bump(A.SENT)]
            for j in range(20,20+n):
                v.aslot[j,A.PENDING]=1
                v.aslot[j,A.READY]=v.time
            v.time+=1319
            v.call('aafs_settle')
            assert v.slot(A.SENT)==0
            v.time+=1
            for frame in range(1,17):
                v.call('aafs_settle')
                assert v.slot(A.SENT)==min(n,frame*limit),(n,frame,v.slot(A.SENT))
                v.time+=50
            v.call('aafs_settle')
            assert v.slot(A.STATE)==4 and v.slot(A.CANCEL)==0
            v.aslot[7,A.STATE]=3
            v.aslot[20,A.PENDING]=1
            v.time+=281
            v.call('aafs_settle')
            assert v.slot(A.SENT)==n and v.slot(A.CANCEL)==1
        print('T12 release scheduling, 1320 ms start and 2401 ms cancellation OK')

    def checks():
        settle_checks()
        panel_checks()
        mark_checks()
        pick_checks()
        input_checks()
        high_arc_checks()
        v = fresh()
        v.g['rtc_fl'] = 0
        v.run_script('aafs_open')
        assert v.slot(A.STATE) == 0 and (not v.launched) and (not v.orders)
        for flag, value in [('rtc_dreq', 2), ('rtc_dep', 1), ('rtc_dep', 2), ('rtc_t0', 3), ('rtc_cam', 0), ('rtc_on', 0)]:
            v = fresh()
            v.g[flag] = value
            assert open_ui(v) == (5, 2), (flag, v.slot(A.REASON))
            assert not v.launched and (not v.orders)
        for cases in [set(), {1, 2}, {9}]:
            v = fresh()
            v.listen = cases
            assert open_ui(v) == (5, 1)
        for count, sub in [(10, 4), (20, 8)]:
            v = fresh(count)
            v.g['rtc_fl'] |= 512
            v.listen = set()
            for i in range(sub):
                v.aslot[20 + i, 1230] = 11242
            assert open_ui(v) == (5, 1) and (not v.launched) and (not v.orders)
        for k in ['rtc_vm1', 'rtc_vt1', 'rtc_vf1']:
            v = fresh()
            v.g[k] = 1
            assert open_ui(v) == (5, 3)
        v = fresh()
        v.aslot[7, 3103] = 2
        assert open_ui(v) == (5, 3)
        v = fresh()
        v.hold[1, 1] = 1
        assert open_ui(v) == (5, 4)
        for action in ('hero', 'mounted', 'routed', 'wrongbow', 'special', 'ammo', 'extra', 'decoy', 'modifier', 'powder', 'crossbow', 'throw', 'pistol'):
            v = fresh()
            if action == 'hero':
                v.heroes.add(1242)
            if action == 'mounted':
                v.horses[20] = 69
            if action == 'routed':
                v.routed.add(20)
            if action == 'wrongbow':
                v.gearof[20, 0] = 1664
            if action == 'special':
                v.gearof[20, 1] = 1749
            if action == 'ammo':
                v.ammo[20] = 0
            if action == 'extra':
                v.gearof[20, 2] = 1138
            if action == 'decoy':
                v.g['rtc_dec'] = 20
            if action == 'modifier':
                v.modifiers[20, 0] = 1
            if action in ('powder', 'crossbow', 'throw', 'pistol'):
                v.gearof[20, 2] = 33
                v.itype[33] = {'powder': 17, 'crossbow': 9, 'throw': 10, 'pistol': 16}[action]
            assert open_ui(v) == (5, 5), (action, v.slot(A.REASON))
            assert not v.launched and (not v.orders)
        v = fresh(20)
        assert open_ui(v) == (1, 0) and v.slot(A.SIZE) == 20
        v.aslot[20, 1230] = 11242
        assert v.call('aafs_validate', 0) == 6
        v.aslot[20, 1230] = 0
        v.dead.add(20)
        v.men(1, 1, 1242, 60)
        v.gearof[60, 0] = 1111
        v.gearof[60, 1] = 1138
        assert v.call('aafs_validate', 0) == 6
        print('T09 deployment, selection, 4/10, 8/20, duplicate bags, timers, weapons, membership OK')
        for j in range(8):
            v = fresh()
            x = 418 + j % 4 * 94
            y = 125 - j // 4 * 35
            z = v.call('rtc_ui_zone', x, y)
            assert z == 100 + j, (j, x, y, z)
            if j >= 4:
                v.aslot[7, 3103] = 2
            v.call('rtc_ord_click', 1, z)
            if j == 3:
                assert not v.orders and v.slot(A.STATE) == 1
            else:
                assert v.orders and v.orders[0][3] == [12, 13, 17, None, 18, 19, 20, 21][j], (j, v.orders)
        print('T10 eight click zones, legacy commands and special interception OK')
        for count in [0, 1, 2]:
            v = fresh()
            v.ncb = count
            open_ui(v)
            v.aslot[7, A.PY] = 8000
            v.aslot[7, A.STATE] = 2
            v.call('aafs_prepare', 1)
            assert v.slot(A.OK) == 4
            v.time += 1400
            for _ in range(4):
                v.call('aafs_settle')
            assert len(v.launched) == 4 and all((30500 < t < 32500 for _, t in v.launched)), v.launched
            assert v.slot(A.STATE) == 4 and v.slot(A.SENT) == (4 if count == 1 else 0)
            assert v.slot(A.UNKNOWN) == (0 if count == 1 else 4)
            assert sum(v.ammo.values()) == (156 if count == 1 else 0)
            assert all((j not in v.fights for j in range(20, 24)))
        v = fresh()
        open_ui(v)
        v.aslot[7, A.PY] = 8000
        v.aslot[7, A.STATE] = 2
        v.contact = True
        v.call('aafs_prepare', 1)
        assert v.slot(A.BLOCK) == 4 and v.slot(A.OK) == 0
        v.contact = False
        v.call('aafs_prepare', 1)
        v.call('aafs_cancel')
        v.time += 1400
        v.call('aafs_settle')
        assert not v.launched and (not v.ammo)
        assert all((v.anim[j] == 175 for j in range(20, 24)))
        v = fresh(4)
        open_ui(v)
        v.aslot[7, A.PY] = 8000
        v.aslot[7, A.STATE] = 2
        v.aslot[7, A.LAST] = -1000
        assert [v.slot(A.ROSTER + i) for i in range(4)] == [20, 21, 22, 23]
        for _ in range(4):
            v.call('aafs_preview')
        assert v.slot(A.OK) == 4 and v.slot(A.CURSOR) == 0 and (not v.launched), (v.slot(A.OK), v.slot(A.CURSOR))
        assert v.slot(A.RAYS) >= 320
        assert v.slot(A.REPRESENTATIVE) == 21 and v.slot(A.RANGE) == 80, (v.slot(A.REPRESENTATIVE), v.slot(A.RANGE))
        v.obstacle = {21}
        v.time += 599
        v.call('aafs_preview')
        assert v.slot(A.CURSOR) == 0
        v.time += 1
        for _ in range(3):
            v.call('aafs_preview')
        assert v.slot(A.REPRESENTATIVE) == 21
        v.call('aafs_preview')
        assert v.slot(A.REPRESENTATIVE) == 22 and v.slot(A.OK) == 3, (v.slot(A.REPRESENTATIVE), v.slot(A.OK))
        print('T16 split preview, roster and ray count OK')
        v.aslot[7, A.SCENE] = 11
        v.aslot[7, A.BASE_OV] = 0
        v.ovl = {k: {'display': 0} for k in range(11 + A.ARC_N)}
        v.cam.o = [70, 40, 33]
        v.cam.rot(2, 90)
        v.cam.rot(0, -25)
        v.run_script('aafs_arc')
        count = v.slot(A.ARC_USED)
        assert 60 < count < A.ARC_N, (count, v.slot(A.ARC_DATA + 3), v.slot(A.ARC_DATA + 6), v.regs)

        def dots():
            return [v.ovl[k]['pos'] for k in range(11, 11 + v.slot(A.ARC_USED))]
        a = dots()
        strips = [v.ovl[k] for k in range(11, 11 + count) if v.ovl[k]['overlay_set_alpha'] == 66]
        assert len(strips) > 100 and max(o['overlay_set_size'][0] for o in strips) >= 1500
        assert all(o['overlay_set_size'][1] >= 50 and o['overlay_set_size'][1]%50==0 for o in strips)
        assert any(o['overlay_set_size'][1] > 50 for o in strips)
        assert all(o['overlay_set_size'][0] > 0 for o in strips)
        assert any(v.ovl[k]['overlay_set_alpha'] == 175 for k in range(11, 11 + count))
        redraw_at = v.slot(A.ARC_SIGNATURE + 7)
        v.time += 700
        for _ in range(4):
            v.call('aafs_preview')
        v.run_script('aafs_arc')
        assert v.slot(A.ARC_SIGNATURE + 7) == redraw_at
        v.time += 300
        before = v.draw_writes
        v.run_script('aafs_arc')
        assert v.slot(A.ARC_SIGNATURE + 7) > redraw_at
        assert v.draw_writes == before and dots() == a
        v.arc_hidden = True
        v.time += 1001
        v.run_script('aafs_arc')
        assert v.draw_writes > before and v.slot(A.ARC_USED) == 0
        v.arc_hidden = False
        v.time += 1001
        v.run_script('aafs_arc')
        assert dots() == a
        print('R2 static frame, partial occlusion and repaint OK')
        assert len(set(a)) > 60
        v.cam.o[0] += 15
        v.g['rtc_px'] = 8500
        v.run_script('aafs_arc')
        assert a != dots()
        v.occluded = True
        v.run_script('aafs_arc')
        assert v.slot(A.ARC_USED) == 0
        assert not any((v.ovl[k]['display'] for k in range(11, 11 + A.ARC_N)))
        v.occluded = False
        v.run_script('aafs_arc')
        assert v.slot(A.ARC_USED) > 0
        v.run_script('aafs_cancel')
        v.run_script('aafs_arc')
        assert not any((v.ovl[k]['display'] for k in range(11, 11 + A.ARC_N)))
        v.aslot[7,A.STATE] = 2
        v.occluded = True
        v.call('aafs_input', 500, 400, 0)
        assert [v.slot(x) for x in (A.OK,A.BLOCK,A.FRIEND,A.SKIP,A.REPRESENTATIVE,A.RANGE)] == [0,0,0,4,-1,0]
        assert v.slot(A.CURSOR)==0 and not v.launched
        print('A1 sampled curve, projection shift, occlusion and cleanup OK')
        print('T11/12 simulated obstacle, cancel, no double debit, callback counts 0/1/2 OK')
        for k in (1664, 1784, 1682, 1749):
            v = fresh()
            v.gearof[20, 0 if k in (1664, 1784) else 1] = k
            assert open_ui(v) == (5, 5) and (not v.orders) and (not v.launched)
        v = fresh(20)
        for a in range(20, 40):
            v.body[a].o[0] -= 38
        v.men(2, 2, 100, 60)
        for a, x in [(60, -26), (61, -22)]:
            v.body[a].o = [x * 0.9875, 1.0, 0.0]
        v.obstacle = {20, 21, 22}
        assert open_ui(v) == (1, 0)
        v.aslot[7, A.PY] = 8000
        v.aslot[7, A.STATE] = 2
        v.call('aafs_prepare', 0)
        assert (v.slot(A.OK), v.slot(A.BLOCK), v.slot(A.FRIEND), v.slot(A.SKIP)) == (15, 3, 2, 0), [v.slot(x) for x in [A.OK, A.BLOCK, A.FRIEND, A.SKIP]]
        v.call('aafs_prepare', 1)
        assert sum((v.aslot.get((a, A.PENDING), 0) for a in range(20, 40))) == 15
        v.body[60].o = [0.0, 80.0, 0.0]
        v.time += 1400
        for _ in range(7):
            v.call('aafs_settle')
        assert not v.launched and v.slot(A.CANCEL) == 15 and (not v.ammo)
        v.call('aafs_prepare', 1)
        assert v.slot(A.OK) == 0 and (not v.launched)
        print('T11 simulated 15/3/2, late ally, all held and 4 special IDs OK')
        v = fresh()
        assert open_ui(v) == (1, 0)
        v.aslot[7, A.PY] = 8000
        v.aslot[7, A.STATE] = 2
        v.men(1, 2, 100, 60)
        v.body[60].o = [-50,-40,0]
        v.call('aafs_bounds')
        assert v.aslot[60,A.OUTSIDE] == v.slot(A.SWEEP) > 0
        v.body[60].o = [0,80,0]
        v.call('aafs_prepare',1)
        assert v.slot(A.FRIEND) == 4 and not v.launched
        v.time += 301
        v.call('aafs_solve',20,2)
        assert v.regs[0] == 2
        v.call('aafs_bounds')
        assert v.aslot[60,A.OUTSIDE] != v.slot(A.SWEEP)
        v.call('aafs_solve',20,2)
        assert v.regs[0] == 2
        print('T11 preview generation expiry and independent live safety OK')
        # A live input frame may validate the roster, prepare the broad phase,
        # or solve an archer. Do not stack them on the same frame.
        v=fresh(20)
        assert open_ui(v) == (1,0)
        v.aslot[7,A.SCENE]=11
        v.aslot[7,A.STATE]=2
        v.aslot[7,A.PY]=7500
        v.aslot[7,A.LAST]=-1000
        v.aslot[7,A.BASE_OV]=0
        v.ovl={k:{'display':0} for k in range(11+A.ARC_N)}
        v.cam.o=[70,40,33]
        v.cam.rot(2,90)
        v.cam.rot(0,-25)
        ticks=[0,0,0]
        for i in range(125):
            old=v.slot(A.SWEEP),v.slot(A.RAYS)
            v.time+=16
            v.call('aafs_input',480,300,0)
            work=[v.slot(A.CHANGED),int(v.slot(A.SWEEP)!=old[0]),int(v.slot(A.RAYS)!=old[1])]
            assert sum(work)<=1,(i,work)
            ticks=[a+b for a,b in zip(ticks,work)]
        assert v.slot(A.OK)==20 and 0<ticks[1]<ticks[0] and ticks[2]>=40,ticks
        print('T16 independent validation, broad phase and preview frames',ticks)
        for size in [20, 100, 300]:
            v = fresh(size)
            assert open_ui(v) == (1, 0)
            v.aslot[7, A.PY] = 8000
            v.aslot[7, A.STATE] = 2
            v.aslot[7, A.LAST] = -1000
            v.contact = True
            step = 1
            for _ in range((size + step - 1) // step):
                before = v.slot(A.CURSOR)
                v.exec(['try_begin', 'call_script aafs_preview', 'else_try_begin', 'agent_set_slot 7 18451 -1', 'end_try'])
                assert v.slot(A.CURSOR) == (before + step if before + step < size else 0)
            assert sum((v.slot(k) for k in (A.OK, A.BLOCK, A.FRIEND, A.SKIP))) == size and (not v.launched)
        print('T16 20/100/300 no accidental reset, completed counts OK')
    checks()


if __name__ == '__main__':
    if sys.argv[1:2] == ['--field'] and len(sys.argv)==3:
        field_checks(sys.argv[2])
    else:
        SDK = Path(sys.argv.pop(1))
        unittest.main()
