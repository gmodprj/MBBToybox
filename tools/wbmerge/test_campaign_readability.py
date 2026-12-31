"""Check the released layout, including all Pendor toggle rows and the workshop guards."""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import test_pctf_guard_ui as guards
import test_supply_shop as shop
from test_supply_ptw import Table, PF, MASK
from supply_ptw import HINTS


def alignment(dst):
    t = Table(dst)
    ops = t.screen('pf_settings')
    rows = {}
    for i, (code, args) in enumerate(ops):
        if code != 729 or args not in ([0, 92], [0, 382], [1, 441]):
            continue
        pos, x = args
        assert ops[i+1][0] == 730 and ops[i+1][1][0] == pos
        y = ops[i+1][1][1]
        row = rows.setdefault(y - {92: 0, 382: 4, 441: 2}[x], {})
        assert x not in row
        if x == 382:
            assert ops[i-1][0] == 918
            row[x] = t.n['var'][ops[i-1][1][0] & MASK].removeprefix('pf_ui_cb_')
            continue
        op, a = ops[i-4]
        assert op == 910 and a[-1] == 0
        assert ops[i-3][1][-1] == ops[i-2][1][-1] == 900
        row[x] = t.q[a[1] & MASK]
        assert x + PF.text_w(row[x], 900) < (365 if x == 92 else 760)
    assert len(rows) == len(HINTS) == 31
    assert set(rows) == set(range(41, 972, 31))
    for y, row in rows.items():
        assert row[92] and row[441] == HINTS[row[382]], (y, row)
    assert {row[382] for row in rows.values()} == set(HINTS)
    print('PASS all 31 Pendor toggle rows, matching conditions and label widths')


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('assertions required')
    dst = Path(sys.argv[1]).resolve()
    alignment(dst)
    guards.exercise(dst)
    shop.preserved(dst.parent / 'base')
    shop.pouch(dst)
    shop.shop(dst)
