# X-Q2: 14단계의 옛 세이브 변수 옮기기 연산이 fin7과 어떻게 다른지
import os, sys
sys.path.insert(0, sys.argv[1])
from wbfmt import parse_block, read_lines
def ops(d):
    L = read_lines(os.path.join(d, 'scripts.txt'))
    k = next(i for i, x in enumerate(L) if x.split() == ['wse_savegame_loaded', '-1'])
    tok = L[k + 1].split(); o, _ = parse_block(tok, 0); return o
def names(d):
    return [x.strip() for x in read_lines(os.path.join(d, 'variables.txt'))[2:] if x.strip()] if False else [x.strip() for x in read_lines(os.path.join(d, 'variables.txt')) if x.strip()]
a, b = ops(sys.argv[2]), ops(sys.argv[3]); na, nb = names(sys.argv[2]), names(sys.argv[3])
print('연산 수', len(a), len(b))
def head(o, n):
    r = []
    for op, args in o:
        r.append((op, [x & ((1 << 56) - 1) if x >> 56 else x for x in args]))
        if op == 3 and len(r) > 3: break
    return r
ha, hb = head(a, na), head(b, nb)
print('옮기기 묶음 길이', len(ha), len(hb))
sa = {(op, tuple(x)) for op, x in ha}; sb = {(op, tuple(x)) for op, x in hb}
for op, x in sorted(sb - sa): print('새 빌드에만', op, x, [nb[i] if 0 <= i < len(nb) else i for i in x])
for op, x in sorted(sa - sb): print('fin7에만', op, x, [na[i] if 0 <= i < len(na) else i for i in x])
