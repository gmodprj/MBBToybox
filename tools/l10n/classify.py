"""C의 번역 키별로 원본(B) 번역을 재사용할 수 있는지 분류.
same: 같은 키·같은 영문 / shifted: 키는 다르나 같은 기본키(.n 제거)에서 같은 영문 / textmatch: 같은 분류 안 다른 키에서 같은 영문 / need: 새로 번역"""
import json, sys, re
from collections import Counter, defaultdict
j = json.load(open(sys.argv[1], encoding='utf-8'))
B, C = j['B'], j['C']
base = lambda k: re.sub(r'\.\d+$', '', k)
tot = Counter(); out = {}
print(f"{'cat':16}{'C':>7}{'same':>7}{'shift':>7}{'text':>7}{'need':>7}{'stale':>7}")
for cat in C:
    b, c = B[cat], C[cat]
    by_base_text = defaultdict(set); by_text = defaultdict(list)
    for k, v in b.items():
        by_base_text[(base(k), v)].add(k); by_text[v].append(k)
    r = Counter(); cls = {}
    for k, v in c.items():
        if k in b and b[k] == v: t = 'same'
        elif (base(k), v) in by_base_text: t = 'shift'
        elif v in by_text: t = 'text'
        else: t = 'need'
        r[t] += 1; cls[k] = t
        # stale: 키는 B에 있지만 영문이 달라진 경우(그대로 쓰면 오역)
        if k in b and b[k] != v: r['stale'] += 1
    out[cat] = cls; tot.update(r)
    print(f"{cat:16}{len(c):>7}{r['same']:>7}{r['shift']:>7}{r['text']:>7}{r['need']:>7}{r['stale']:>7}")
print(f"{'TOTAL':16}{sum(len(x) for x in C.values()):>7}{tot['same']:>7}{tot['shift']:>7}{tot['text']:>7}{tot['need']:>7}{tot['stale']:>7}")
json.dump(out, open(sys.argv[2], 'w', encoding='utf-8'), ensure_ascii=False)
