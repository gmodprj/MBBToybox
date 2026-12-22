"""Read back both artifacts. Simulate exit control flow, not combat or engine timing."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from exit24 import MT, ROOT24, EXITS, IDLE, patch, PIN
from resume19 import RUN, op, put, sha, rows, parts, L, load, modify, test, read
from ime22_test import blocks


def simulate(code, initial, nearby_call, win=False, lost=False, ask=False, dead=False,
             clear=False, answer=0, ground=False):
    g = 2 << 56
    env = {g+448: win, g+436: lost, g+1349: ask, g+274: 0, L: answer, L+1: 21}
    slot = dict(enumerate(initial, 200))
    slot.update({301: 2, 302: 7, 303: 1, 304: 4})
    writes, exits, questions = [], [], []

    def run(seq):
        for n, a in seq:
            if n == 4:
                any(run(branch) for branch in a[1])
            elif n in (30, 31, 32):
                x, y = (env.get(k, k) for k in a)
                if not {30: x >= y, 31: x == y, 32: x > y}[n]:
                    return False
            elif (n == 1006 and not dead) or (n == 545 and not ground):
                return False
            elif n == 1 and a == [nearby_call] and not clear:
                return False
            elif n == 500:
                assert op(n, *a) == put(a[1], a[2])
                slot[a[1]] = a[2]
                writes.append(a[1])
            elif n == 1907:
                exits.append((a[0], tuple(slot[i] for i in range(200, 206))))
            elif n == 1121:
                questions.append(a)
            elif n == 2133:
                env[a[0]] = env.get(a[1], a[1])
            else:
                assert n in (1, 505, 545, 1006, 1106, 1700, 1712, 1906, 2071, 2320, 2370, 2402)
        return True

    run(blocks(code))
    assert [slot[i] for i in range(301, 305)] == [2, 7, 1, 4]
    return writes, exits, len(questions)


def script_exits(mt, scripts):
    pending = [instr for j in range(583, 706) for seq in parts(mt[j])[1:] for instr in seq]
    seen = set()
    while pending:
        n, args = pending.pop()
        if n & 0x3fffffff == 1 and args[0] >> 56 == 13 and args[0] not in seen:
            seen.add(args[0])
            body = modify(scripts, 3+2*(args[0]-(13 << 56)))
            assert all(num != 1907 for num, _ in body)
            pending.extend(body)
    return len(seen)


def boundary(mt):
    # Check the precise guards. This cannot tell whether the engine ticks
    # a living Xing Tian again between finish_mission(1) and mission teardown.
    active = test(200, 701)
    assert active in parts(mt[657])[2] and parts(mt[705])[1] == [active]
    assert parts(mt[697])[2] == [put(200, 701)] + parts(mt[698])[2][1:]
    assert parts(mt[702])[1][:2] == [read(L+22, 203), op(31, L+22, 1)]
    guard = parts(mt[701])[1]
    assert active not in guard
    assert guard[7:12] == [op(31, L+2, (5 << 56)+3590), put(201, L+1),
                           op(1710, 11, L+1), op(1770, L+22, L+1), put(202, L+22)]
    assert parts(mt[617])[0] == ['1.000000', '60.000000', '100000000.000000']


def verify(dest, source):
    for name, digest in load(dest/'manifest.json').items():
        assert sha(dest/name) == digest
    scripts = rows(dest, 'scripts.txt')
    near, = [i for i in range(int(scripts[1])) if scripts[2+2*i].split()[0] == 'cf_check_enemies_nearby']
    before, after = rows(source, MT), rows(dest, MT)
    assert sha(source/MT) == PIN and patch(source/MT) == (dest/MT).read_bytes()
    assert len(before) == len(after)
    assert script_exits(after, scripts) == 136
    boundary(after)
    assert [j for j, (a, b) in enumerate(zip(before, after)) if a != b] == [605, 610, 617]
    for j in (605, 610, 617):
        t, c, body = parts(after[j])
        for row, i in EXITS:
            if row == j:
                assert body[i:i+6] == [put(200+n, x) for n, x in enumerate(IDLE)]
                del body[i:i+6]
        assert (t, c, body) == parts(before[j])
    cases = [(605, dict(win=True), 0, 0), (605, dict(lost=True), 0, 0),
             (605, dict(dead=True), 0, 0), (610, {}, 0, 0), (617, {}, 1, 0),
             (605, {}, None, 0), (605, dict(ask=True), None, 1),
             (605, dict(clear=True), None, 1), (610, dict(answer=1), None, 0)]
    for state in [(701, 15, 0, 2, 3, 31), (701, -1, -1, 0, 3, -1),
                  (701, 22, 1, 1, 0, 57), IDLE]:
        for ground in (True, False):
            for j, args, delay, prompts in cases:
                got = simulate(parts(after[j])[2], state, (13 << 56)+near, ground=ground, **args)
                assert got == (list(range(200, 206)) if delay is not None else [],
                               [(delay, IDLE)] if delay is not None else [], prompts), (j, args, got)
    print(dest.name, '72 cases; only 30 writes at five exits')


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    for out, src in [('a', 'p5k'), ('b', 'p5l')]:
        verify(ROOT24/out, RUN/src)
        try:
            patch(ROOT24/out/MT)
        except ValueError:
            pass
        else:
            raise AssertionError('repatch accepted')
    assert load(ROOT24/'a/manifest.json') == load(ROOT24/'b/manifest.json')
