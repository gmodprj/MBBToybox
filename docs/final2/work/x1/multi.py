# 여러 단계가 고친 기존 레코드: 옛 단계 전체(9~18)가 건드리는 집합과 새 단계(19~23)가 건드린 집합을 맞댄다
import json, os, sys, collections
OUT = sys.argv[1]
def changed(name):
    r = json.load(open(os.path.join(OUT, name), encoding='utf-8'))
    return {(f, k) for f, d in r['files'].items() for k, _ in d['changed']}, r
old, _ = changed('pre9_base18.json'); old7, _ = changed('pre9_fin7.json')
NAMES = {'19_rtc': '19 전장 지휘', '20_dpl': '20 외교', '21_menu': '21 야영 메뉴', '22_sai': '22 병사 AI', '23_nfr': '23 중립 국가'}
touch = collections.defaultdict(list); per = {}
for s in NAMES:
    c, r = changed(f'new_{s}.json'); per[s] = (c, r)
    for x in c: touch[x].append(s)
print('옛 단계가 건드리는 기존 레코드', len(old), '(fin7 때', len(old7), ')')
newhook = sorted(old - old7); print('fin7 뒤 옛 단계가 새로 건드린 원본 레코드', len(newhook), newhook)
gone = sorted(old7 - old); print('fin7 때는 건드렸는데 지금은 원본과 같은 것', len(gone), gone)
rows = []
for x, ss in sorted(touch.items()):
    o = x in old
    if len(ss) > 1 or o:
        rows.append((x[0], x[1], ss, o))
md = ['| 파일 | 레코드 | 고친 새 단계 | 옛 단계(9~18)도 고침 |', '| --- | --- | --- | --- |']
md += [f'| `{f}` | `{k}` | {", ".join(NAMES[s] for s in ss)} | {"예" if o else "아니오"} |' for f, k, ss, o in rows]
open(os.path.join(OUT, 'multi.md'), 'w', encoding='utf-8', newline='\n').write('\n'.join(md) + '\n')
cnt = ['| 단계 | 뜻이 달라진 기존 레코드(파일별) | 없어진 레코드 | 자리가 바뀐 이름 |', '| --- | --- | --- | --- |']
for s, (c, r) in per.items():
    by = collections.Counter(f for f, _ in c)
    lost = sum(len(d.get('only_a', [])) for d in r['files'].values())
    moved = sum(len(v['moved']) for v in r['order'].values())
    cnt.append(f'| {NAMES[s]} | {", ".join(f"{f} {n}" for f, n in sorted(by.items())) or "없음"} (모두 {len(c)}) | {lost} | {moved} |')
open(os.path.join(OUT, 'new_counts.md'), 'w', encoding='utf-8', newline='\n').write('\n'.join(cnt) + '\n')
print('\n'.join(cnt)); print('여러 단계가 고친 레코드', len(rows), '그 가운데 새 단계 둘 이상', sum(1 for r in rows if len(r[2]) > 1))
