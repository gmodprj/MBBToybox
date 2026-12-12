# G1b 판정 보조. 단위 보고서의 지적 표를 모으고, 인용한 파일:줄을 저장소에서 읽어 보여 준다.
# 사용: py -I -X utf8 g1b_tool.py <저장소> parse            → all_findings.json, 요약
#       py -I -X utf8 g1b_tool.py <저장소> show <ID>...     → 지적 글과 인용 줄
#       py -I -X utf8 g1b_tool.py <저장소> refcheck         → 인용 줄이 파일 범위 안인지
import sys, os, re, json, glob
R = sys.argv[1]; G = os.path.join(R, 'build', 'final2', 'g1b')
ABBR = {'SAI': {'SP': 'tools/wbmerge/sai_patch.py', 'TS': 'tools/wbmerge/test_sai.py', 'TR': 'tools/wbmerge/test_rtc.py', 'RP': 'tools/wbmerge/rtc_patch.py',
                'HO': 'tools/wbmerge/third_party/wreck/header_operations.py', 'FEATURES': 'docs/FEATURES.md', 'TRB': 'docs/TROUBLESHOOTING.md', 'S04': 'docs/sai/SAI_04_IMPL_START.md'},
        'OSO2': {'W/': 'tools/wbmerge/', 'D/': 'docs/oso/'}}
SEARCH = ['tools/wbmerge', 'tools/pctf', 'tools/pctf/trees', 'tools', 'docs', 'docs/dpl', 'docs/nfr', 'docs/sai', 'docs/rtc', 'docs/oso', 'docs/final2/work', '.', 'games']
def cells(ln): return [c.strip() for c in ln.strip().strip('|').split('|')]
def parse():
    out = []
    for f in sorted(glob.glob(os.path.join(G, '*.md'))):
        u = os.path.basename(f)[:-3]
        if u in ('BRIEF', 'X_SUMMARY'): continue
        head = None
        for ln in open(f, encoding='utf-8'):
            if not ln.startswith('|'): head = None; continue
            c = cells(ln)
            if c and c[0] == 'ID': head = c; continue
            if head and re.fullmatch(r'[A-Z0-9]+-[CTDXU]\d+', c[0]) and len(c) >= len(head) - 1:
                d = dict(zip(head, c)); d['_unit'] = u; d['_raw'] = ln.strip(); out.append(d)
    return out
def sev(d): return next((v for k, v in d.items() if k.startswith('심각도')), '?')[:1]
def resolve(unit, name):
    name = name.replace('\\', '/')
    for a, b in ABBR.get(unit, {}).items():
        if a.endswith('/') and name.startswith(a): name = b + name[len(a):]
        elif name == a: name = b
    if os.path.isfile(os.path.join(R, name)): return name
    for s in SEARCH:
        p = os.path.join(R, s, name)
        if os.path.isfile(p): return (s + '/' + name).replace('./', '')
    return None
REF = re.compile(r'`?((?:[A-Za-z]:)?[\w./\\가-힣-]+\.(?:py|md|ps1|sh|json|txt|ini)|SP|TS|TR|RP|HO|FEATURES|TRB|S04)`?:((?:`?:?\d+(?:[-~]\d+)?`?(?:[·,] ?(?=`?:?\d))?)+)')
def refs(d):
    txt = ' '.join(v for k, v in d.items() if not k.startswith('_') and k != 'ID')
    res = []
    for m in REF.finditer(txt):
        f = resolve(d['_unit'], m.group(1))
        for a, b in re.findall(r'(\d+)(?:[-~](\d+))?', m.group(2)):
            res.append((m.group(1), f, int(a), int(b or a)))
    seen = []; [seen.append(x) for x in res if x not in seen]
    return seen
cmd = sys.argv[2]; F = parse()
if cmd == 'parse':
    json.dump(F, open(os.path.join(G, 'all_findings.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    import collections
    c = collections.Counter((d['_unit'], sev(d)) for d in F)
    for u in sorted({d['_unit'] for d in F}): print(u, {s: c[(u, s)] for s in '상중하' if c[(u, s)]}, sum(c[(u, s)] for s in '상중하?'))
    print('합', len(F))
elif cmd == 'show':
    W = int(os.environ.get('W', '230'))
    for i in sys.argv[3:]:
        d = next(x for x in F if x['ID'] == i)
        prob = next(v for k, v in d.items() if k.startswith('문제'))
        print(f"##### {i} [{sev(d)}] {prob[:int(os.environ.get('PW', 700))]}")
        fix = next((v for k, v in d.items() if k.startswith('고치는')), '')
        print('   고침:', fix[:int(os.environ.get('FW', 260))])
        for name, f, a, b in refs(d)[:int(os.environ.get('NR', 10))]:
            if not f: print(f'   ?? {name}:{a}'); continue
            L = open(os.path.join(R, f), encoding='utf-8', errors='replace').read().split('\n')
            b = min(b, a + int(os.environ.get('NL', 9)))
            for n in range(a, b + 1):
                if 1 <= n <= len(L): print(f'   {os.path.basename(f)}:{n}: {L[n - 1].strip()[:W]}')
elif cmd == 'refcheck':
    bad = tot = nores = 0
    for d in F:
        for name, f, a, b in refs(d):
            tot += 1
            if not f: nores += 1; print('  못 찾음', d['ID'], name); continue
            n = sum(1 for _ in open(os.path.join(R, f), encoding='utf-8', errors='replace'))
            if b > n + 1: bad += 1; print('  범위 밖', d['ID'], f, a, b, n)
    print('인용', tot, '못 찾음', nores, '범위 밖', bad)
