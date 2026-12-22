"""Instrument a disposable unsaved encounter. No presentation or label edits."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from exit24 import ROOT24, MT, IDLE, EXITS
from resume19 import (Sample, rows, read, L, put, plus, parts, trigger, op,
                      REG, block, load, sha, test, branch, setv, eq, P, NEG)
from xt19 import encounter


def snapshot(start):
    return [cmd for i in range(6) for cmd in (read(L+77, 200+i), put(start+i, L+77))]


def control(b):
    # Move one existing, free, non-quest outlaw band close to the party.
    # The base PoP roster and the native battle outcome are left alone.
    def choose(old):
        assert old[-2:] == [op(1031, 8760, 5, 1), op(2040)]
        return [
            op(4), test(750, 0), setv(L+42, 50), setv(L+43, -1),
            op(11, L+45), op(132, L+45), op(1609, L+44, L+45),
            op((1 << 30) | 31, L+44, 6), eq(L+44, 9),
            op(2204, L+44, L+45), eq(L+44, 2),
            op(1680, L+44, L+45), eq(L+44, -1),
            op(1694, L+44, L+45), eq(L+44, -1),
            op(1601, L+44, L+45), op(32, L+44, 0), op(NEG | 30, L+44, L+42),
            setv(L+42, L+44), setv(L+43, L+45), op(3),
            op(32, L+43, 0), op(1623, L+43, P, 2), op(1640, L+43, 0),
            op(1639, L+43, 0), put(990, 1), op(3), op(2052)]
    b.menu('camp', 'camp_wait_here', choose)


def trial(index):
    if not __debug__:
        raise RuntimeError('Enable assertions')
    src = ROOT24/'a'
    assert sha(src/MT) == load(src/'manifest.json')[MT]
    if index is None:
        b = Sample(ROOT24/'control')
        control(b)
    else:
        b = Sample(ROOT24/f'route{index:02}')
        encounter(b, index)
    mt = b.mission_templates
    mt[:] = rows(src, MT)
    reset = [put(200+i, x) for i, x in enumerate(IDLE)]
    for j in (605, 610, 617, 697, 698):
        t, c, a = parts(mt[j])
        if j == 697:
            a += plus(750) + snapshot(760)
        elif j == 698:
            a += plus(751)
        else:
            for n, (row, i) in reversed(list(enumerate(EXITS, 1))):
                if row != j:
                    continue
                k = i + 6*sum(1 for r, p in EXITS if r == j and p < i)
                assert a[k:k+7] == reset+[op(1907, EXITS[row, i])]
                a[k+6:k+6] = snapshot(778) + plus(753) + [put(754, n)]
                a[k:k] = snapshot(772)
            if j == 605:
                a[:0] = plus(752) + snapshot(766)
        mt[j] = trigger(t, c, a)
        assert parts(mt[j]) == (t, c, a)

    # Cache the actual debrief separately. No dependence on menu text or a save.
    head = b.menus[160].split()
    assert head[0] == 'menu_battle_debrief' and head[-1] == '1'
    ops = snapshot(784) + plus(755)
    head[4] = str(int(head[4])+len(ops))
    b.menus[160] = ' '.join(head[:-1]+block(ops).split()[1:]+head[-1:])
    # Reuse the normal transient message stream only on a post-battle camp visit.
    report = []
    for name, first in [('In Out Tab End Path Result', 750), ('Entry', 760),
                        ('Last Tab', 766), ('Before', 772), ('After', 778),
                        ('Result', 784), ('Map', 200)]:
        report.extend(read(REG+40+i, first+i) for i in range(6))
        msg = b.label(name+' '+' '.join('{reg%d}'%(40+i) for i in range(6)))
        report.append(op(1106, msg, 0xff33ffff))
    b.menu('camp', 'camp_wait_here', lambda a: branch(test(990, 1), *report) + a)
    b.store()
    for name in ['scripts.txt', 'presentations.txt']:
        assert sha(b.root/name) == sha(src/name)
    print(b.root)


if __name__ == '__main__':
    for arg in sys.argv[1:]:
        trial(None if arg == 'control' else int(arg))
