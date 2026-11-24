"""U 유래 트리거마다 같은 목록 안 I 트리거 중 가장 비슷한 것(연산 시퀀스 유사도)을 찾는다."""
import difflib
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from wbfmt import read_lines, parse_block

MERGED = sys.argv[1]
DI = r"E:\SteamLibrary\steamapps\common\MountBlade Warband\Modules\Prophesy of Pendor Immersive"


def opseq(line, nfloat):
    t = line.split(); p = nfloat; seq = []
    while p < len(t):
        ops, p = parse_block(t, p); seq += [opc for opc, _ in ops] + [-1]
    return seq


def sections(d):
    L = read_lines(os.path.join(d, 'mission_templates.txt')); out = {}; i = 0
    while i < len(L):
        if L[i].startswith('mst_'):
            n = int(L[i + 3].split()[0])
            c, nt = (i + 3, int(L[i + 3].split()[1])) if n == 0 else (i + 3 + n, int(L[i + 3 + n].strip()))
            out[L[i].split()[0]] = [x.rstrip() for x in L[c + 1:c + 1 + nt]]; i = c + 1 + nt
        else:
            i += 1
    return out


def report(label, ilist, mlist, nfloat):
    iset = set(ilist)
    for x in mlist:
        if x and x not in iset:
            sx = opseq(x, nfloat); best = (0, None)
            for y in ilist:
                r = difflib.SequenceMatcher(a=sx, b=opseq(y, nfloat), autojunk=False).ratio()
                if r > best[0]:
                    best = (r, y)
            flag = '  <== 유사(중복 의심)' if best[0] >= 0.6 else ''
            print(f'{label}: U유래 [{x[:40]}] 연산 {len(sx)} | 최고 유사 I {best[0]:.2f} [{(best[1] or "")[:40]}]{flag}')


SI, SM = sections(DI), sections(MERGED)
for name in SM:
    report(name, SI.get(name, []), SM[name], 3)
Si = [x.rstrip() for x in read_lines(os.path.join(DI, 'simple_triggers.txt'))][2:]
Sm = [x.rstrip() for x in read_lines(os.path.join(MERGED, 'simple_triggers.txt'))][2:]
report('simple_triggers', [x for x in Si if x], Sm, 1)
