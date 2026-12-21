"""R08 and T05. Trace compiled routes and donor references without editing the candidate."""
import sys
from pathlib import Path
from collections import defaultdict, Counter, deque
import zipfile
import csv
sys.path[:0] = [str(Path(__file__).resolve().parent), str(Path(__file__).resolve().parents[1])]
from catalog import Catalog, SOURCE, WORK, emit, records
from protect import read, sha, TEST, save, BASE as BACKUP
from wbfmt import parse_block
from world import modify, DATA, L, T, PT, S
from visit_test import run
from camp_menu import parse_opts

RUN = WORK/'r19'
FINAL = RUN/'final/p5g'
MODULE = RUN/'engine/Modules'/TEST
OUT = RUN/'reach'
BASE = 3385
TRP = range(1310)


def table(path):
    with path.open(encoding='utf-8-sig') as f:
        return list(csv.DictReader(f))


def blocks(z):
    # Human line numbers. Split conditions and consequences before decoding operands.
    for key in ('scripts', 'triggers', 'simple_triggers', 'menus', 'conversation',
                'mission_templates', 'presentations'):
        data = records(z, key+'.txt')
        for i, row in enumerate(data[2:], 3):
            a = row.split()
            if not a:
                continue
            loc = f'{key}#{i}'
            if key == 'scripts':
                if i % 2:
                    owner = a[0]
                    continue
                ops, pos = parse_block(a, 0)
                yield loc+' '+owner, ops
            elif key == 'conversation':
                cond, pos = parse_block(a, 3)
                ops, pos = parse_block(a, pos+2)
                pos += 1
                yield loc, cond+ops
            elif key == 'menus':
                if i % 2:
                    ops, pos = parse_block(a, 4)
                    assert int(a[pos]) == len(parse_opts(data[i]))
                    pos += 1
                    yield loc, ops
                else:
                    for option, cond, _, ops, _ in parse_opts(row):
                        yield loc+' '+option, cond+ops
                    continue
            elif key in ('triggers', 'mission_templates'):
                if '.' not in a[0] or not a[0].lstrip('-').replace('.', '').isdigit():
                    assert key == 'mission_templates'
                    continue
                cond, pos = parse_block(a, 3)
                ops, pos = parse_block(a, pos)
                yield loc, cond+ops
            else:
                if a[0].startswith('prsnt_'):
                    continue
                ops, pos = parse_block(a, 1)
                yield loc, ops
            assert pos == len(a), (loc, pos, len(a))


def offices(refs, parties, ops):
    # Require the actual party loop, zero-based offset, add, and slot store.
    for at, start, end, pairs in ((197, 21, 43, range(216, 228, 2)), (264, 91, 201, [268])):
        op, (city, lo, hi) = ops[at]
        assert op == 6 and (lo,hi) == ((9<<56)+start, (9<<56)+end)
        assert ops[at+1] == [2121, [L+14, city, lo]]
        for pos in pairs:
            n, (dest, base, offset) = ops[pos]
            assert n == 2120 and offset == L+14 and base >> 56 == 5
            m, (party, slot, result) = ops[pos+1]
            assert m == 501 and party == city and dest == result
            for j in range(end-start):
                name = parties[2+2*(start+j)].split()[3]
                assert name == ('p_town_' if start == 21 else 'p_village_')+str(j+1)
                refs[base-T+j]['직책 계산'].add(f'scripts#4 {name} 슬롯 {slot}')


def evidence(c):
    refs = [defaultdict(set) for _ in TRP]
    count = Counter()
    with zipfile.ZipFile(SOURCE, metadata_encoding='gb18030') as z:
        # Scene chest inventories are troop records, not people placed at entry points.
        scenes = records(z, 'scenes.txt')
        assert len(scenes) == 2+4*int(scenes[1])
        for j in range(4, len(scenes), 4):
            size, *containers = map(int, scenes[j].split())
            assert size == len(containers)
            for x in containers:
                assert x in TRP
                refs[x]['장면 상자'].add(f'scenes#{j+1} '+scenes[j-2].split()[0])
        p = records(z, 'parties.txt')
        assert len(p[2::2]) == int(p[1].split()[0])
        for row in p[2::2]:
            a = row.split()
            assert len(a) == 22+4*int(a[21])
            for j in range(22, len(a), 4):
                if int(a[j+1]) > 0:
                    refs[int(a[j])]['시작 부대'].add(a[3])
        for line, row in enumerate(records(z, 'conversation.txt')[2:], 3):
            who = int(row.split()[1])
            # Skip anyone, repeat selectors and party template speakers.
            if who & 0x2f000 or who & 4095 == 4095:
                continue
            t = who & 4095
            assert t in TRP
            refs[t]['대화 상대 지정'].add(str(line))
        for site, ops in blocks(z):
            count[site.split('#')[0]] += 1
            if site == 'scripts#4 game_start':
                offices(refs, p, ops)
            if site == 'menus#222 mno_town_enterprise':
                assert ops[6:8] == [[2121, [L, (2<<56)+341, (9<<56)+21]],
                                    [2120, [L+1, T+888, L]]]
                assert [1263, [17, L+1]] in ops[8:]
                for i in range(22):
                    refs[888+i]['직책 계산'].add(f'menus#222 p_town_{i+1} 방문자 17')
            for idx, (op, args) in enumerate(ops, 1):
                op &= 0x3fffffff
                if op in (6, 7, 33, 2136) and len(args) == 3 and all(x >> 56 == 5 for x in args[1:]):
                    lo, hi = (x-T for x in args[1:])
                    assert 0 <= lo <= hi <= 1310
                    kind = {6:'반복', 7:'반복', 33:'범위 조건', 2136:'무작위 후보'}[op]
                    # General player-through-village initialization is not a role assignment.
                    if (lo, hi) in ((0, 887), (7, 943), (282, 777)):
                        kind = '넓은 구간 '+kind
                    for t in range(lo, hi):
                        refs[t][kind].add(f'{site} [{lo},{hi})')
                    args = args[:1]
                for k, x in enumerate(args):
                    if x >> 56 != 5:
                        continue
                    t = x-T
                    assert t in TRP
                    kind = '기타 태그'
                    if k == 1 and op in (1610, 1612, 1613):
                        kind = '직접 편성'
                    if k == 1 and op in (1611, 1614):
                        kind = '포로'
                    if k == 1 and op in (1263, 1264, 1265) or k == 0 and op == 1972:
                        kind = '장면 생성'
                    if k == 2 and op in (500, 501, 502, 503, 504, 505, 506, 507, 508):
                        kind = '슬롯 값'
                    refs[t][kind].add(f'{site} @{idx}/{op}')
    for pt in c.map['party_templates']:
        for t, low, high, flags in pt['units']:
            refs[t]['원본 틀'].add(f"{pt['source']}({low}~{high})")
    for t in c.map['troops']:
        for dst in t['upgrade']:
            if dst:
                refs[dst]['승급 전'].add(str(t['source']))
    print('parsed', dict(count))
    return refs


def compiled(c):
    data = (FINAL/'scripts.txt').read_text('utf8').splitlines()
    pts = (FINAL/'party_templates.txt').read_text('utf8').splitlines()[314:]
    assert len(pts) == 113
    dispatch = modify(data, data.index('tx_spawn -1')+1)
    assert len(dispatch) == 150
    paths = defaultdict(set)
    active = set()
    for i in range(49):
        ix = data.index(f'tx_patrol_{i} -1')
        assert dispatch[3+i*3:5+i*3] == [[31, [L, i]], [1, [S+(ix-2)//2]]]
        seq = modify(data, ix+1)
        assert sum(op == 1100 for op, _ in seq) == 1
        for op, args in seq:
            if op == 1610:
                assert args[0] == L+4 and args[2] == 1
                paths[args[1]-T-BASE].add(f'{i} 군주')
            if op not in (1100, 1675):
                continue
            j = args[1]-PT-312
            assert 0 <= j < 113
            active.add(j)
            a = pts[j].split()
            assert a[0] == f'pt_tx_{j:04}'
            pos = 6
            for _ in range(6):
                if a[pos] == '-1':
                    pos += 1
                    continue
                t, lo, hi, flag = map(int, a[pos:pos+4])
                pos += 4
                assert t-BASE in TRP and 0 <= lo <= hi and hi > 0 and flag == 0, (i,j,t,lo,hi,flag)
                paths[t-BASE].add(f'{i} '+('증원' if op == 1675 else '편성')+f' {j}({lo}~{hi})')
            assert pos == len(a)
    assert len(paths) == 112 and set(paths) <= set(TRP)
    visitor = modify(data, data.index('tx_visitor -1')+1)
    towns = {}
    for city in range(22, 40):
        for seat in range(17, 25):
            slots = {}
            for n in range(1, 78):
                commands = run(visitor, slots, city, seat)
                assert len(commands) == 1 and commands[0][:2] == (1263, seat)
                t = commands[0][2]-BASE
                assert t in TRP and int(c.map['troops'][t]['scene'])
                assert towns.setdefault(t, (city,n)) == (city,n)
                if not slots[DATA,20+city-22]:
                    break
            else:
                raise AssertionError(city)
    assert len(towns) == 76 and not paths.keys() & towns.keys()
    troops = (FINAL/'troops.txt').read_text('utf8').splitlines()
    edges = {}
    for t in TRP:
        a = troops[23697+t*7].split()
        assert a[0] == f'trp_tx_{t:04}' and a[5] == '0'
        edges[t] = [int(v)-BASE if v != '0' else 0 for v in a[8:]]
        assert edges[t] == c.map['troops'][t]['upgrade']
    assert sum(bool(v) for a in edges.values() for v in a) == 89
    trace = {t:[t] for t in sorted(paths)}
    q = deque(trace)
    while q:
        t = q.popleft()
        for dst in edges[t]:
            if dst and dst not in trace:
                trace[dst] = trace[t]+[dst]
                q.append(dst)
    assert len(trace) == 140 and not trace.keys() & towns.keys()
    print('compiled templates, direct, upgrades, visitors', len(active), len(paths), len(trace)-len(paths),len(towns))
    return paths, trace, towns


def classify(i, row, refs):
    if row['key'].endswith(('_begin', '_end')):
        return '경계 표식'
    if 910 <= i <= 933 or 1125 <= i <= 1133:
        return '내부 보관'
    if i == 0:
        return '원본 플레이어'
    if row['role'] == '가신장' and '장면 상자' not in refs:
        return '가신장 상자 연결 미확인'
    if row['role'] in ('협동 전용','빠른 전투','빠른 전투·내부','시험'):
        return '별도 모드·시험'
    for key in ('직책 계산','장면 상자','시작 부대','직접 편성','장면 생성','원본 틀','대화 상대 지정',
                '승급 전','무작위 후보','슬롯 값','반복','범위 조건','기타 태그'):
        if refs.get(key):
            return key
    return '개별 근거 부족'


def analyze():
    assert not sys.flags.optimize
    c = Catalog()
    for k, digest in read(WORK/'proof/ledger.json').items():
        assert sha(WORK/'proof'/k) == digest
    manifest = read(FINAL/'manifest.json')
    for key in ('scripts.txt','party_templates.txt','troops.txt'):
        assert sha(FINAL/key) == manifest[key] == sha(MODULE/key)
    assert sha(MODULE/'skills.txt') == sha(BACKUP/'module/skills.txt')
    refs = evidence(c)
    paths, trace, towns = compiled(c)
    proof = table(WORK/'proof/troops.csv')
    outside = {int(r['source']) for r in table(RUN/'final/outside.csv')}
    assert len(proof) == 1310 and outside == set(TRP)-trace.keys()-towns.keys()
    assert len(outside) == 1094
    keys = sorted(set().union(*(r.keys() for r in refs)))
    log, sites = [], []
    for i, row in enumerate(c.map['troops']):
        r = refs[i]
        label = '지도 직접' if i in paths else '승급' if i in trace else '주점' if i in towns else '경로 밖'
        prior = proof[i]
        assert int(prior['source']) == i and int(prior['target']) == i+BASE
        assert prior['ko'] == row['ko']
        assert prior['route_basis'] in {'지도 직접':('지도 지휘관','지도 병력 틀'),
                 '승급':('지도 병력에서 승급 연결',),'주점':('주점 순환',),
                 '경로 밖':('순환 제외 틀에만 배정','원본 틀 배정 없음')}[label]
        if i in towns:
            assert int(prior['town']) == towns[i][0]
        for k in sorted(r):
            for site in sorted(r[k]):
                sites.append({'원본 번호':i, '등록 번호':i+BASE, '구분':k, '원본 위치':site})
        role = classify(i, row, r)
        log.append({'원본 번호':i, '등록 번호':i+BASE, '한글명':row['ko'], '원본 키':row['key'],
                    '기존 역할':row['role'], '격리 출현 경로':label,
                    '지도 순번과 원본 틀':' / '.join(sorted(paths.get(i, []))),
                    '승급 경로(등록 번호)':' → '.join(str(t+BASE) for t in trace.get(i, [])),
                    '주점 도시 번호':towns[i][0] if i in towns else '',
                    '주점 순번':towns[i][1] if i in towns else '',
                    '원본 고정 장면값':row['scene'], '경로 밖 분류':role if i in outside else '',
                    '직책 산식 결과':' / '.join(sorted(r.get('직책 계산', []))),
                    **{k+' 건수':len(r.get(k, [])) for k in keys}})
    assert len(towns) == sum(1 for row in c.map['troops'] if int(row['scene']))
    city = {i for i,r in enumerate(refs) if '직책 계산' in r}
    assert len(city) == 264 and len(city & outside) == 220 and len(city & towns.keys()) == 44
    assert all(0 <= x < 1310 for x in trace)
    print('outside', Counter(log[i]['경로 밖 분류'] for i in sorted(outside)))
    print('seneschals without a chest', [i for i in range(552,622) if not refs[i].get('장면 상자')])
    print('offices',sum(bool(r.get('직책 계산')) for r in refs))
    print('insufficient',[i for i in sorted(outside) if log[i]['경로 밖 분류']=='개별 근거 부족'])
    skills, excess = [], []
    troops = (MODULE/'troops.txt').read_text('utf8').splitlines()
    for j, s in enumerate(c.map['skills']):
        cap, target = int(s['maximum']), int(s['base_maximum'])
        values = []
        for i in TRP:
            w = int(troops[23701+7*i].split()[j//8])
            v = w >> (4*(j%8)) & 15
            assert v == c.map['troops'][i]['skills'][j] and v <= target
            values.append(v)
            if v > cap:
                excess.append({'등록 번호':BASE+i, '한글명':proof[i]['ko'], '기술':s['ko'],
                               '원본 상한':cap, '등록값':v, '격리판 상한':target,
                               '출현 경로':log[i]['격리 출현 경로']})
        skills.append({'기술 번호':j, '기술':s['ko'], '원본 상한':cap, '격리판 상한':target,
                       '원본 속성값':s['flags'], '격리판 속성값':s['base_flags'],
                       '등록 최댓값':max(values), '원본 상한 초과':sum(v > cap for v in values),
                       '격리판 상한 초과':sum(v > target for v in values)})
    assert sum(x['원본 상한'] != x['격리판 상한'] for x in skills) == 16
    assert [x['기술'] for x in skills if x['원본 속성값'] != x['격리판 속성값']] == ['설득력']
    print('excess', len(excess), len({r['등록 번호'] for r in excess}), Counter(r['기술'] for r in excess),
          Counter(r['출현 경로'] for r in excess))
    return {'routes.csv':log,'references.csv':sites,'skills.csv':skills,'above-source.csv':excess}


def main():
    files = analyze()
    if '--check' in sys.argv:
        return
    if '--write' in sys.argv:
        assert OUT.resolve() == OUT and not OUT.exists()
        OUT.mkdir()
        for name, rows in files.items():
            emit(OUT/name, rows)
        save(OUT/'ledger.json', {k:sha(OUT/k) for k in files})
    for name, rows in files.items():
        assert table(OUT/name) == [{k:str(v) for k,v in row.items()} for row in rows]
        assert sha(OUT/name) == read(OUT/'ledger.json')[name]
        print(name, len(rows), 'OK')


if __name__ == '__main__':
    main()
