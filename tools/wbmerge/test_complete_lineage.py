'''Negative tests for stage order, stable identities, migrations and roster cleanup.'''
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parent))
import complete_lineage as link
import nation32_build as nation


class LineageTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.states, cls.owners, _ = link.history()
        cls.base = link.ids(link.OUTPUT)

    def test_previous_candidate(self):
        # Same file count, one stale UI table.
        self.assertEqual(len(self.states['32']), len(self.states['DPL']))
        with patch.object(link, 'read', wraps=link.read) as reader:
            original = reader._mock_wraps
            reader.side_effect = lambda p: self.states['32'] if p == link.NATION/'after.json' else original(p)
            with self.assertRaisesRegex(ValueError, 'DPL'):
                link.history()

    def test_inventory(self):
        full = self.states['order-ux']
        for key in ['module.ini', 'Resource/order_equipment.brf', 'languages/ko/item_kinds.csv',
                    'Textures/tx_flag_07.dds', 'scripts.txt']:
            self.assertIn(key, full)
            with self.assertRaises(ValueError):
                link.check(full | {key: 'stale'}, full)
        with self.assertRaises(ValueError):
            link.changed(full, self.states['flags'])
        with self.assertRaises(ValueError):
            link.check(full | {'stray.txt': 'unrelated'}, full)

    def test_renumbering(self):
        for key, seq in self.base.items():
            bad = self.base | {key: [seq[1], seq[0], *seq[2:]]}
            with self.assertRaisesRegex(ValueError, key):
                link.numbers(self.base, bad)

    def test_migration(self):
        lines = link.read_lines(link.OUTPUT/'scripts.txt')
        load, start = [link.latefix._script_ops(lines, name)[1] for name in ('wse_savegame_loaded', 'game_start')]
        link.migration(self.base['var'], load, start)
        with self.assertRaises(ValueError):
            link.migration(self.base['var'], load[:2]+load[3:], start)
        with self.assertRaises(ValueError):
            link.migration(self.base['var'], load, [])

    def test_interrupted_generation(self):
        nf = nation.NF
        before = (nf.KEYS, nf.TIERS, nf.KEY, nf.N)
        def broken(*args):
            nf.KEYS.append('bad')
            nf.TIERS['bad'] = []
            nf.N = 32
            nf.KEY = {}
            raise RuntimeError('simulated stop')
        with patch.object(nation, '_build', broken):
            with self.assertRaises(RuntimeError):
                nation.build(False)
        self.assertNotIn('bad', nf.KEYS)
        self.assertNotIn('bad', nf.TIERS)
        for a, b in zip(before, (nf.KEYS, nf.TIERS, nf.KEY, nf.N)):
            self.assertIs(a, b)


if __name__ == '__main__':
    unittest.main()
