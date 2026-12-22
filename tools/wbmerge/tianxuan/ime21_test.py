"""Regression checks on the generated A candidates. No engine or save writes."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ime21 import FILES, FOLIO, SHOP, TARGET, UIS, RUN, modify, op, read, rows, sha
from codex20 import Catalog, records
from folio import STORE

if not __debug__:
    raise RuntimeError('Run with assertions enabled')


def handler(lines, header, slot):
    code = modify(lines, lines.index(header) + 3, True)
    i, = [j + 2 for j, (n, a) in enumerate(code)
          if n == 520 and a[2] == slot and code[j+1][0] == 31]
    return code[i:code.index(op(5), i)]


def search(ops, text, shop):
    owner, box, query = (UIS, 212, 70) if shop else (STORE, 6, 57)
    s = {0: 'stale', query: 'previous'}
    slots = {box: 345, 207: 1, 201: 8, 208: 53, 216: 3, 0: 8, 3: 2}
    env = {}
    active = True
    effects = []
    for n, args in ops:
        if n == 3:
            active = True
        elif not active:
            continue
        elif n == 520:
            var, troop, index = args
            assert troop == owner and index == box
            env[var] = slots[index]
        elif n == 4229:
            assert env[args[1]] == 345
            s[args[0]] = text
            effects.append(n)
        elif n == 4217:
            s[args[0]] = s[args[1]].strip()
            effects.append(n)
        elif n == 500:
            assert args[0] == owner
            slots[args[1]] = args[2]
        elif n == 2318:
            active = not s[args[0]]
        elif n in (971, 900):
            effects.append(n)
        else:
            assert n == 4
    assert effects == ([4229, 4217, 971, 900] if shop else [4229, 4217, 900])
    assert s[query] == text.strip()
    assert all(slots[k] == 0 for k in ((201, 208, 216) if shop else (0, 3)))
    if shop:
        assert slots[207] == int(bool(text.strip()))


for src, new in [('ui20c', 'a'), ('ui20d', 'b')]:
    origin, dest = RUN/src, TARGET/new
    for f in FILES:
        assert sha(origin/f) == read(origin/'manifest.json')[f]
        assert sha(dest/f) == read(dest/'manifest.json')[f] == sha(TARGET/'a'/f)
        if f != 'presentations.txt':
            assert sha(origin/f) == sha(dest/f)
    key = 'presentations.txt'
    old, output = rows(origin, key), rows(dest, key)
    before, after = [(d/key).read_bytes().splitlines(True) for d in (origin, dest)]
    assert len(before) == len(after)
    assert {i for i, (a, b) in enumerate(zip(before, after)) if a != b} == {
        old.index(h)+3 for h in (FOLIO, SHOP)}
    for head, box, submit in [(FOLIO, 6, 14), (SHOP, 212, 213)]:
        assert handler(old, head, box) and not handler(output, head, box)
        for sample in ('', '   ', '후', '후예', '  후예 ', '여희씨', '후  예', 'g 12'):
            search(handler(output, head, submit), sample, head == SHOP)
        baseline = modify(old, old.index(head)+3, True)
        body = modify(output, output.index(head)+3, True)
        # Compare everything before and after the two adjacent handlers.
        start, end = (48, 63) if head == FOLIO else (69, 86)
        assert baseline[:start] == body[:start]
        assert body[-len(baseline[end:]):] == baseline[end:]
    print(src, new, '2 events, 16 search simulations OK')

data = list(records(Catalog()))
group = [(k, row['ko']) for k, row, members, _ in data if 7 in members]
assert len(data) == 2610 and len(group) == 17
assert [sum(k == i and '후예' in name for k, name in group) for i in range(1, 5)] == [0, 1, 2, 9]
assert not any('여희씨' in name for _, name in group)
print('Catalog 2610, group 17, 후예 0/1/2/9, 여희씨 0')
