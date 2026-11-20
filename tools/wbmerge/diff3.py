"""시퀀스 3-way 병합 (원본 base, 우선 측 I, 이식 측 U).

규칙
- 한쪽만 바꾼 구간: 그 변경을 적용
- 양쪽이 같은 변경: 한 번만 적용
- 같은 위치에 양쪽이 '삽입'만 한 경우: I 다음 U (같은 항목은 중복 제거)
- 그 밖에 겹치는 변경: I를 채택하고 U 쪽 내용은 conflicts에 기록
"""
import difflib


def hunks(base, side):
    sm = difflib.SequenceMatcher(a=base, b=side, autojunk=False)
    return [(a0, a1, side[b0:b1]) for tag, a0, a1, b0, b1 in sm.get_opcodes() if tag != 'equal']


def merge3(base, i_seq, u_seq, conflicts=None, label=''):
    hi = [(a0, a1, rep, 'I') for a0, a1, rep in hunks(base, i_seq)]
    hu = [(a0, a1, rep, 'U') for a0, a1, rep in hunks(base, u_seq)]
    allh = sorted(hi + hu, key=lambda h: (h[0], h[1]))
    # 겹치는 덩어리로 묶기
    clusters = []
    for h in allh:
        if clusters:
            c = clusters[-1]
            c0 = min(x[0] for x in c); c1 = max(x[1] for x in c)
            ov = (h[0] < c1) or (h[0] == c0 and h[1] == h[0] and c1 == c0) or (h[0] == c1 and h[1] == h[0] and any(x[0] == x[1] == h[0] for x in c))
            # 삽입(h[0]==h[1])이 덩어리 내부 지점이면 겹침
            if not ov and h[0] == h[1] and c0 < h[0] < c1:
                ov = True
            if ov:
                c.append(h); continue
        clusters.append([h])
    out = []; pos = 0
    for c in clusters:
        c0 = min(x[0] for x in c); c1 = max(x[1] for x in c)
        out.extend(base[pos:c0])
        sides = {x[3] for x in c}
        def apply(side):
            seg = []; p = c0
            for a0, a1, rep, s in sorted([x for x in c if x[3] == side], key=lambda x: (x[0], x[1])):
                seg.extend(base[p:a0]); seg.extend(rep); p = a1
            seg.extend(base[p:c1]); return seg
        if len(sides) == 1:
            out.extend(apply(sides.pop()))
        else:
            si, su = apply('I'), apply('U')
            if si == su:
                out.extend(si)
            elif c0 == c1:  # 같은 지점 삽입만
                out.extend(si); out.extend([x for x in su if x not in si])
            else:
                out.extend(si)
                if conflicts is not None:
                    conflicts.append((label, c0, c1, base[c0:c1], si, su))
        pos = c1
    out.extend(base[pos:])
    return out
