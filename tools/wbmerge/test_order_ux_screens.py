"""Standalone regression on copied ui8 files. Run from the repository root."""
from pathlib import Path
from tempfile import TemporaryDirectory
import shutil
import unittest
import re
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))

import order_ux_screens as patch
import wbfmt as W


ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT / "build/tx_flags/module"
WORK = ROOT / "build/order_ux/screens"


class ScreensTest(unittest.TestCase):
    def setUp(self):
        WORK.mkdir(parents=True, exist_ok=True)
        tmp = TemporaryDirectory(dir=WORK)
        self.addCleanup(tmp.cleanup)
        self.dst = Path(tmp.name)
        self.p = self.dst / "presentations.txt"
        self.q = self.dst / "quick_strings.txt"
        for file in (self.p, self.q):
            shutil.copyfile(SOURCE / file.name, file)

    def test_display_only(self):
        old = W.read_lines(self.p)
        initial = self.q.read_bytes().splitlines()
        result = patch.apply(self.dst)
        self.assertEqual(result, {"screens": 35, "buttons": 55, "strings": 58})
        new = W.read_lines(self.p)
        self.assertEqual(len(new), len(old))
        current = self.q.read_bytes().splitlines()
        self.assertEqual(current[1:len(initial)], initial[1:])
        self.assertEqual(int(current[0]), len(current) - 1)
        fresh = current[len(initial):]
        self.assertEqual(len({x.split()[0] for x in fresh}), 58)
        labels = [x.decode().split(" ", 1)[1].replace("_", " ") for x in fresh]
        specs = [s.split(" ", 2)[2] for s in patch.ACTIONS]
        self.assertEqual([s for s in labels if s not in (*patch.GUIDE, patch.RENAME)],
                         [s.lstrip("!") for s in specs])
        font = (SOURCE / "Data/font_data.xml").read_text("utf8")
        codes = set(map(int, re.findall(r'code="(\d+)"', font)))
        for label in labels:
            for c in label:
                self.assertIn(ord(c), codes)
                self.assertLessEqual(len(c.encode("euc_kr")), 2)
            width = sum(10 if c.isascii() else 20 for c in label)
            if label in patch.GUIDE:
                self.assertLess(width * 0.81, 580)
            elif label != patch.RENAME:
                self.assertLess(width, 460 * 0.8)

        seen, changed = [], set()
        index = -1
        for a, b in zip(old, new):
            if a.startswith("prsnt_"):
                index += 1
            if a == b:
                continue
            self.assertTrue(a.startswith("-60."))
            self.assertEqual(a.split()[0], b.split()[0])
            changed.add(index)
            old_ops, _ = W.parse_block(a.split(), 1)
            ops, end = W.parse_block(b.split(), 1)
            self.assertEqual(end, len(b.split()))
            j = 0
            for expected in old_ops:
                op, args = ops[j]
                if op == 910 and args[1] >> 56 == 22 and (args[1] & W.IDX_MASK) >= len(initial)-1:
                    k = (args[1] & W.IDX_MASK) - len(initial) + 1
                    seen.append(k)
                    label = labels[k]
                    prev = initial[1 + (expected[1][1] & W.IDX_MASK)].split(b" ", 1)
                    self.assertEqual([op, args[0], args[2:]], [expected[0], expected[1][0], expected[1][2:]])
                    if label == patch.GUIDE[0]:
                        self.assertEqual((index, prev[0]), (146, b"qstr_ob_rule"))
                        self.assertEqual(ops[j+5], [730, [1, 105]])
                        self.assertEqual(ops[j+8:j+16], patch._guide_ops(args[1]+1, 82))
                        seen.append(k+1)
                        ops[j+5][1][1] = 93
                        del ops[j+8:j+16]
                    elif label == patch.RENAME:
                        self.assertEqual((index, prev[0]), (99, b"qstr_oso_od_nm_note"))
                    else:
                        self.assertEqual(prev[1].decode(), "확인")
                        if "!" + label in specs:
                            self.assertEqual(ops.pop(j+1), [921, [patch.REG20, patch.DANGER]])
                    args[1] = expected[1][1]
                self.assertEqual(ops[j], expected)
                j += 1
            self.assertEqual(j, len(ops))
        self.assertEqual(seen, list(range(58)))
        self.assertEqual(index, 147)
        self.assertEqual(changed, {int(s.split()[0]) for s in patch.ACTIONS} | {146})

    def test_changed_anchor(self):
        self.q.write_bytes(self.q.read_bytes().replace(b"qstr_nfr_pop_reset ", b"qstr_test_reset "))
        before = self.p.read_bytes(), self.q.read_bytes()
        with self.assertRaisesRegex(ValueError, "144"):
            patch.apply(self.dst)
        self.assertEqual(before, (self.p.read_bytes(), self.q.read_bytes()))

    def test_extra_strings_and_replay(self):
        n, raw = self.q.read_bytes().split(b"\r\n", 1)
        self.q.write_bytes(str(int(n)+1).encode() + b"\r\n" + raw + b"qstr_prior Extra\r\n")
        patch.apply(self.dst)
        self.assertEqual(self.q.read_bytes().splitlines()[int(n)+1], b"qstr_prior Extra")
        with self.assertRaisesRegex(ValueError, "already applied"):
            patch.apply(self.dst)

    def test_not_modules(self):
        with self.assertRaisesRegex(ValueError, "staged copy"):
            patch.apply(self.dst / "Modules" / "Dummy")


if __name__ == "__main__":
    unittest.main()
