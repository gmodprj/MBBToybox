"""외교(DPL) 구간 확장(빌드 20단계, docs/dpl/README.md 4-2절).

DFES가 넓힌 영주 순회·판정(가신 V0~, 중립 영웅 H0~H1)에 이 단계의 영주 구간(새 영웅·예비 영주 P0~P1)을 더한다.
P 구간은 중립 영웅처럼 영주 표시(병종 슬롯 2 = 2)가 있을 때만 영주로 친다. 사용처는 dpl_ranges.json과 대조한다."""
import json
import os

from wbfmt import read_lines, write_lines, parse_block, block_tokens, TAG_SHIFT, IDX_MASK
from port_items import OPC, PortError, op_name
import omcs_ranges as RG
import dfes_ranges as DR
import dpl_data as DD

HERE = os.path.dirname(os.path.abspath(__file__))
LIST = os.path.join(HERE, 'dpl_ranges.json')
NEG, OR, TRP = RG.NEG, RG.OR, DR.TRP
C0, N_CMD, V0, N_V, H0, H1, GAP = DR.C0, DR.N_CMD, DR.V0, DR.N_V, DR.H0, DR.H1, DR.GAP
P0, P1, NP = DD.P0, DD.P1, DD.NP
op = DR.op
OWN = ('dfes_', 'dpl_', 'omcs_', 'oso_', 'rtc_')      # 자기 구간 스크립트(DFES 스크립트는 이 단계가 다시 만든다)


def show(a):
    t = a >> TAG_SHIFT if a > 0 else 0
    return 'l' if t == 17 else f'{t}:{a & IDX_MASK}' if t else str(a)


class Conv:
    def __init__(self):
        self.rows = []

    def note(self, where, act, o):
        self.rows.append([where, act, ' '.join([op_name(o[0])] + [show(a) for a in o[1]])])

    @staticmethod
    def head(ops, i):
        """DFES가 만든 순회 머리 [순회, try, ge x b, val_add, try, ge x C0+60, val_add GAP, try, ge x V0+52, val_sub, end, end]이면 (0부터 도는가)."""
        if i + 11 >= len(ops) or op_name(ops[i][0]) not in ('try_for_range', 'try_for_range_backwards'):
            return None
        x = ops[i][1][0]
        want = [op('try_begin'), op('ge', x, TRP | (C0 + N_CMD)), op('val_add', x, GAP), op('try_begin'), op('ge', x, TRP | (V0 + N_V))]
        if ops[i + 4:i + 9] != want or ops[i + 10] != op('end_try') or ops[i + 11] != op('end_try'):
            return None
        if ops[i + 9] == op('val_sub', x, V0 + N_V - H0):
            return ops[i][1][1] >> TAG_SHIFT != 5
        raise PortError(f'순회 머리 모양 {ops[i + 9]}')

    def block(self, where, ops):
        if where.split('|')[1].startswith(OWN):
            return ops, False
        out, i, ch, bump = [], 0, False, set()
        for k in range(len(ops)):          # 끝을 변수에 담은 순회: DFES가 늘린 그 대입을 더 늘린다
            z = self.head(ops, k)
            if z is not None and ops[k][1][2] >> TAG_SHIFT == 17:
                if z:
                    raise PortError(f'{where}: 0부터 도는 순회의 끝이 변수')
                e = ops[k][1][2]
                j = next((q for q in range(k - 1, -1, -1) if ops[q][1][:1] == [e] and op_name(ops[q][0]) in ('assign', 'store_add')), None)
                if j is None:
                    raise PortError(f'{where}: 순회 끝 대입을 찾지 못함')
                bump.add(j)
        while i < len(ops):
            o = ops[i]
            z = self.head(ops, i)
            if z is not None:
                x, a, e = o[1]
                out.append([o[0], [x, a, e if e >> TAG_SHIFT == 17 else e + NP]])
                out += ops[i + 1:i + 9]
                if z:      # 0부터: 가신 다음은 곧바로 P 구간(중립 영웅은 이미 지났다)
                    out.append(op('val_add', x, P0 - (V0 + N_V)))
                else:      # 영웅 다음에 P 구간
                    out += [ops[i + 9], op('try_begin'), op('ge', x, TRP | H1), op('val_add', x, P0 - H1), op('end_try')]
                out += ops[i + 10:i + 12]
                self.note(where, 'loop0' if z else 'loop', o)
                i += 12
                ch = True
                continue
            if i in bump:
                a = list(o[1])
                a[2 if op_name(o[0]) == 'store_add' else 1] += NP
                out.append([o[0], a])
                self.note(where, 'bump', o)
                i += 1
                ch = True
                continue
            j = DR.clauses(ops, i)
            cl = ops[i:j + 1]
            # 긍정 판정: DFES가 [or:V, or:H]를 넣은 곳에 or:P
            pos = [q for q in range(1, len(cl)) if op_name(cl[q][0]) == 'is_between' and not cl[q][0] & NEG and cl[q][0] & OR and cl[q][1][1:] == [TRP | H0, TRP | H1]
                   and cl[q - 1][1][1:] == [TRP | V0, TRP | (V0 + N_V)] and cl[q - 1][1][0] == cl[q][1][0]]
            if pos:
                q = pos[0]
                out += cl[:q + 1] + [[OPC['is_between'] | OR, [cl[q][1][0], TRP | P0, TRP | P1]]] + cl[q + 1:]
                self.note(where, 'test', cl[q])
                i, ch = j + 1, True
                continue
            # 활동 영주 판정: DFES가 가신 V만 넣은 절(뒤에 영주 표시 검사가 없는 곳). 중립 영웅 H도 국가 영주면 표시가 있다.
            # A or ((H or P) and 표시) = (A or H or P) and (A or 표시)
            act = [q for q in range(len(cl)) if op_name(cl[q][0]) == 'is_between' and not cl[q][0] & NEG and cl[q][1][1:] == [TRP | V0, TRP | (V0 + N_V)]
                   and not (q + 1 < len(cl) and op_name(cl[q + 1][0]) == 'is_between' and not cl[q + 1][0] & NEG and cl[q + 1][1] == [cl[q][1][0], TRP | H0, TRP | H1])]
            if act:
                t = cl[act[0]]
                x, any_ = t[1][0], [[o_[0] | OR, o_[1]] for o_ in cl]
                out += any_ + [[OPC['is_between'] | OR, [x, TRP | H0, TRP | H1]], op('is_between', x, TRP | P0, TRP | P1)]
                out += any_ + [op('troop_slot_eq', x, 2, 2)]
                self.note(where, 'test_active', t)
                i, ch = j + 1, True
                continue
            # 부정 판정: !is_between x H0 H1이 든 절 다음에 같은 절을 P로
            hit = [t for t in cl if op_name(t[0]) == 'is_between' and t[0] & NEG and t[1][1:] == [TRP | H0, TRP | H1]]
            if hit:
                t = hit[0]
                out += cl + [[q[0], [t[1][0], TRP | P0, TRP | P1]] if q is t else q for q in cl]
                self.note(where, 'not', t)
                i, ch = j + 1, True
                continue
            out += cl
            i = j + 1
        return out, ch


def convert(src, out, update=False):
    C, cache, changed = Conv(), {}, {}
    for f, k, name, kind, n_opt in RG.lines_of(src):
        if f not in cache:
            cache[f] = read_lines(os.path.join(src, f + '.txt'))
        ln = cache[f][k]
        t = ln.split()
        parts, last, hit = [], 0, False
        for bi, (s, e) in enumerate(RG.spans(kind, t, n_opt)):
            ops, _ = parse_block(t, s)
            new, ch = C.block(f'{f}|{name}|{bi}', ops)
            parts += t[last:s] + (block_tokens(new) if ch else t[s:e])
            last = e
            hit |= ch
        if hit:
            parts += t[last:]
            lead = ln[:len(ln) - len(ln.lstrip(' '))]
            cache[f][k] = lead + ' '.join(parts) + (' ' if ln.endswith(' ') else '')
            changed.setdefault(f, []).append(name)
    if update:
        with open(LIST, 'w', encoding='utf-8', newline='\n') as fo:
            fo.write('[\n' + ',\n'.join(json.dumps(r, ensure_ascii=False) for r in C.rows) + '\n]\n')
    with open(LIST, encoding='utf-8') as fi:
        want = json.load(fi)
    if want != C.rows:
        raise PortError(f'사용처가 목록(dpl_ranges.json)과 다르다: {len(want)} / {len(C.rows)}건 {[(a, b) for a, b in zip(want, C.rows) if a != b][:2]}')
    for f in changed:
        write_lines(os.path.join(out, f + '.txt'), cache[f])
    return C.rows, changed
