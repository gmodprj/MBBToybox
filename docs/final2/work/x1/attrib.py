# 옛 단계(9~18) 비교: 단계 폴더마다 뜻 비교를 돌리고, 달라진 기존 레코드가 처음 달라지는 단계를 찾는다
# 사용: py -I -X utf8 attrib.py <fin7 폴더> <새 빌드 폴더> <결과 폴더>
import collections
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
A, B, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
ORDER = ['09_pctf', '10_features', '11_tweaks', '12_uis', 'base14', 'base15', 'base16', 'base17']
LABEL = {'09_pctf': '9 PCTF', '10_features': '10 pandol 기능', '11_tweaks': '11 Tweaks', '12_uis': '12 UIS', 'base14': '14 latefix까지', 'base15': '15 쿠알리스까지',
         'base16': '16 OSO까지', 'base17': '17 OMCS까지', 'base18': '18 DFES'}

for s in ORDER:
    r = subprocess.run([sys.executable, '-I', '-X', 'utf8', os.path.join(HERE, 'sem_diff.py'), os.path.join(A, s), os.path.join(B, s),
                        os.path.join(OUT, f'old_{s}.md'), '--json', os.path.join(OUT, f'old_{s}.json')], capture_output=True, text=True, encoding='utf-8')
    print(s, (r.stdout.strip().splitlines() or [r.stderr[-300:]])[-1])
    if r.returncode:
        raise SystemExit(r.stderr[-2000:])


def key_of(h):
    return h.split('`')[1].split('@')[0]


seen = {}
for s in ORDER:
    r = json.load(open(os.path.join(OUT, f'old_{s}.json'), encoding='utf-8'))
    for f, d in r['files'].items():
        for k, _ in d['changed']:
            seen.setdefault((f, k), s)
    for f, d in r['raw'].items():
        if isinstance(d, dict):
            for h in d['hunks']:
                seen.setdefault((f, key_of(h)), s)
        else:
            seen.setdefault((f, '(파일)'), s)
fin = json.load(open(os.path.join(OUT, 'sem_fin7_base18.json'), encoding='utf-8'))
rows = []
for f, d in fin['files'].items():
    for k, why in d['changed']:
        rows.append((seen.get((f, k), 'base18'), f, k, why))
for f, d in fin['raw'].items():
    if isinstance(d, dict):
        for h in d['hunks']:
            rows.append((seen.get((f, key_of(h)), 'base18'), f, key_of(h), h.split(' `')[0]))
    else:
        rows.append((seen.get((f, '(파일)'), 'base18'), f, '(파일)', d))
rows.sort(key=lambda r: ((ORDER + ['base18']).index(r[0]), r[1]))
md = ['| 처음 달라지는 단계 | 파일 | 레코드 | 차이 |', '| --- | --- | --- | --- |']
md += [f'| {LABEL[s]} | `{f}` | `{k}` | {w} |' for s, f, k, w in rows]
with open(os.path.join(OUT, 'old_attrib.md'), 'w', encoding='utf-8', newline='\n') as fh:
    fh.write('\n'.join(md) + '\n')
print(len(rows), '줄', dict(collections.Counter(LABEL[r[0]] for r in rows)))
