"""모듈 하나의 레코드를 그 모듈 이름표로 해석해 번호와 무관한 심볼 형태로 만든다(검증·테스트용).
태그 피연산자, 시그니처로 판정한 태그 없는 ID(sigs.UNTAGGED_KINDS), 대화 화자·상태 필드를 해석한다."""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from wbfmt import read_lines, load_names, parse_block, TAG_NAMES, TAG_SHIFT, IDX_MASK
from sigs import param_kinds, UNTAGGED_KINDS


class Decoder:
    def __init__(self, d):
        self.d = d; self.N = load_names(d)

    def name(self, kind, i):
        lst = self.N.get(kind)
        return lst[i] if lst is not None and 0 <= i < len(lst) else f'{kind}#out{i - len(lst) if lst else i}'

    def op(self, opc, args):
        kinds = param_kinds(opc) or []; res = []
        for j, a in enumerate(args):
            tag = a >> TAG_SHIFT if a > 0 else 0
            if tag in TAG_NAMES and TAG_NAMES[tag] in self.N:
                res.append((TAG_NAMES[tag], self.name(TAG_NAMES[tag], a & IDX_MASK)))
            elif a >= 0 and tag == 0 and j < len(kinds) and kinds[j] in UNTAGGED_KINDS and kinds[j] in self.N and a < len(self.N[kinds[j]]):
                res.append(('#u', kinds[j], self.N[kinds[j]][a]))
            else:
                res.append(a)
        return (opc, tuple(res))

    def ops(self, ops):
        return tuple(self.op(o, a) for o, a in ops)

    def scripts(self):
        L = read_lines(os.path.join(self.d, 'scripts.txt')); out = {}
        for k in range(2, len(L) - 1):
            if L[k].endswith(' -1') and ' ' not in L[k][:-3]:
                out[L[k][:-3]] = self.ops(parse_block(L[k + 1].split(), 0)[0])
        return out

    def speaker(self, v):
        low = v & 0xfff; other = v >> 20; flags = v & ~0xfff & ((1 << 20) - 1)
        lo = low if low == 0xfff else self.name('pt' if v & 0x20000 else 'trp', low)
        return (flags, lo, self.name('trp', other) if other else 0)

    def conversation(self):
        L = read_lines(os.path.join(self.d, 'conversation.txt')); n = int(L[1].strip())
        body = [x for x in L[2:] if x.strip()][:n]; out = {}; seen = {}
        for ln in body:
            t = ln.split(); cid = t[0]; seen[cid] = seen.get(cid, 0) + 1
            key = cid if seen[cid] == 1 else f'{cid}#{seen[cid]}'
            cond, i = parse_block(t, 3); cons, j = parse_block(t, i + 2)
            out[key] = (self.speaker(int(t[1])), self.name('state', int(t[2])), self.ops(cond), t[i],
                        self.name('state', int(t[i + 1])), self.ops(cons))
        return out
