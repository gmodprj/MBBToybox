"""2.4 A: derive two local P5 overlays. Never write to installed modules."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import re
import shutil
from resume19 import RUN, FILES, parts, op, put, load, save, sha, block

ROOT24 = RUN/'remaining/resume04'
MT = 'mission_templates.txt'
PIN = '06b8b36af4b9ac7bc8f940676d0e3831638fe6edd2cc50820794296f2e042a8d'
EXITS = {(605, 12): 0, (605, 36): 0, (605, 64): 0, (610, 18): 0, (617, 9): 1}
IDLE = (0, -1, -1, 0, 3, -1)


def patch(path):
    if not __debug__ or sha(path) != PIN:
        raise ValueError('Expected original p5k/l with assertions enabled')
    lines = path.read_bytes().decode('utf8').splitlines(keepends=True)
    assert lines[575].startswith('mst_lead_charge ') and lines[582].strip() == '123'
    assert not lines[706].strip()
    found = {(j, i): args[0] for j in range(583, 706)
             for i, (n, args) in enumerate(parts(lines[j])[2]) if n == 1907}
    assert found == EXITS
    time, cond, reset = parts(lines[698])
    assert float(time[0]) == -30 and not cond
    assert reset == [put(200+i, v) for i, v in enumerate(IDLE)]
    assert parts(lines[697])[2] == [put(200, 701)] + reset[1:]
    extra = ' '.join(block(reset).split()[1:]) + ' '
    for j in sorted({j for j, _ in EXITS}):
        line = lines[j]
        t, c, body = parts(line)
        tokens = list(re.finditer(r'\S+', line))
        count = 4 + sum(2+len(a) for _, a in c)
        assert int(tokens[count][0]) == len(body)
        for i in reversed([i for row, i in EXITS if row == j]):
            assert body[i-1] == op(3) and body[i-2][1][1:] == [6830, 2]
            assert body[i] == op(1907, EXITS[j, i])
            pos = tokens[count+1+sum(2+len(a) for _, a in body[:i])].start()
            line = line[:pos] + extra + line[pos:]
            body[i:i] = reset
        start, end = tokens[count].span()
        lines[j] = line[:start] + str(len(body)) + line[end:]
        assert parts(lines[j]) == (t, c, body)
    return ''.join(lines).encode('utf8')


def build():
    results = []
    for name, base, ui in [('a', 'p5k', 'ui20c'), ('b', 'p5l', 'ui20d')]:
        dest = ROOT24/name
        assert dest.resolve() == dest
        dest.mkdir()
        hashes = {}
        for key in FILES:
            filename = key+'.txt'
            src = RUN/(base if key in ('menus', 'mission_templates') else ui)/filename
            assert sha(src) == load(src.parent/'manifest.json')[filename]
            if filename == MT:
                (dest/MT).write_bytes(patch(src))
            else:
                shutil.copyfile(src, dest/filename)
            hashes[filename] = sha(dest/filename)
        save(dest/'manifest.json', hashes)
        results.append(hashes)
    assert results[0] == results[1]
    print('2.4 A x2', results[0][MT])


if __name__ == '__main__':
    build()
