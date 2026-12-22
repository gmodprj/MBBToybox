"""2.1 A. Apply only submitted text in the two isolated 2A presentations."""
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from codex20 import (FILES, GO, L, PAGE, QUERY, RUN, SEL, block, eq, get,
                     make, modify, op, read, rows, save, sha)
from patch19 import replace

FOLIO = 'prsnt_tx_folio 0 243 3'
SHOP = 'prsnt_uis_main 0 243 4'
UIS = (5 << 56) + 4
TARGET = RUN / 'ime21'


def edit(ops, header):
    # Preserve the two matching conditions even for a no-op input event.
    # Falling through would send a text event into the shop's grid handler.
    def body(match, before, after):
        positions = [i + 2 for i in range(len(ops)) if ops[i:i+2] == match]
        start, = positions
        end = ops.index(op(5), start)
        assert ops[start:end] == before
        ops[start:end] = after

    if header == FOLIO:
        def match(slot):
            return [get(L+5, slot), eq(L+5, L)]
        refresh = [make(PAGE, 0), make(SEL, 0), op(900, (21 << 56) + 147)]
        body(match(QUERY), [op(4229, 57, L), *refresh], [])
        body(match(GO), [get(L+3, QUERY), op(4229, 57, L+3), *refresh],
             [get(L+3, QUERY), op(4229, 1, L+3), op(4217, 57, 1), *refresh])
    else:
        assert header == SHOP

        def match(slot):
            return [op(520, L+2, UIS, slot), eq(L, L+2)]

        def has_query(reg):
            return [op(500, UIS, 207, 1), op(4), op(2318, reg),
                    op(500, UIS, 207, 0), op(3)]
        refresh = [op(500, UIS, k, 0) for k in (201, 208, 216)]
        refresh += [op(971), op(900, (21 << 56) + 82)]
        body(match(212), [op(2320, 70, 0), *has_query(0)], [])
        body(match(213), refresh, [op(520, L+2, UIS, 212), op(4229, 1, L+2),
                                   op(4217, 70, 1), *has_query(70), *refresh])


def build(source, output):
    assert __debug__ and output.resolve() == output and output.parent == TARGET
    manifest = read(source / 'manifest.json')
    assert set(manifest) == set(FILES)
    for key in FILES:
        assert sha(source / key) == manifest[key]
    key = 'presentations.txt'
    lines = rows(source, key)
    for header in (FOLIO, SHOP):
        j = lines.index(header) + 3
        assert lines[j].startswith('-62.000000 ')
        ops = modify(lines, j, True)
        edit(ops, header)
        lines[j] = lines[j].split()[0] + '  ' + block(ops)
        assert modify(lines, j, True) == ops
    output.mkdir(parents=True)
    for name in FILES:
        shutil.copyfile(source / name, output / name)
    replace(output, key, lines)
    save(output / 'manifest.json', {f: sha(output / f) for f in FILES})


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Run with assertions enabled')
    for src, dest in [('ui20c', 'a'), ('ui20d', 'b')]:
        build(RUN / src, TARGET / dest)
