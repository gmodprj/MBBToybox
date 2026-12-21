"""P5. Join audited registration and separate evidence per source row, retaining P1."""
import ast
import csv
import sys
from collections import Counter,defaultdict,deque
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from catalog import Catalog,WORK,emit,check
from protect import read,sha,save
from world import routes
from audit import disjoint


def table(name):
    with (WORK/name).open(encoding='utf-8-sig') as f:return list(csv.DictReader(f))


def main():
    c=Catalog()
    disjoint(c.map)
    root=WORK/'proof'
    root.mkdir(exist_ok=True)
    for name,digest in read(WORK/'p1/ledger.json').items():
        check(sha(WORK/'p1'/(name+'.csv'))==digest,name)
    trade=table('trade-test.csv')
    check(len(trade)==1251 and len(table('shots.csv'))==30,'trade/shot')
    notes={int(a['source']):a['description'] for a in table('notes.csv')}
    effects=defaultdict(list)
    refs=defaultdict(list)
    for r in table('references.csv'):
        for i in ast.literal_eval(r['items']):
            check(0<=i<1251,('item reference',i))
            refs[i].append(f"{r['table']}:{r['line']}")
    for a in table('effects-final.csv'):
        check(a['linked']=='True',a)
        effects[int(a['source'])].append(a['type'])
    storage=table('p5e-storage.csv')
    check(len(storage)==len(trade),'storage coverage')
    def index_cells(key,filename):
        rows=table(filename)
        cells={int(x['item']):x for x in rows}
        check(len(rows)==len(cells) and {i for i in cells if i>=3065}==
              {int(x['item']) for x in trade if x[key]=='1'},filename)
        return cells
    grid=index_cells('pctf','pctf-pages.csv')
    shop=index_cells('uis','uis-pages.csv')
    for m,r,saved in zip(c.map['items'],trade,storage):
        i=m['source']
        check(int(r['item'])==m['target'] and r['ko']==m['ko'] and len(effects[i])==len(m['triggers']),i)
        check((r['uis']=='1')==(m['UIS']=='후보') and (r['pctf']=='1')==(m['PCTF']=='후보'),i)
        check(saved['item']==r['item'] and (saved['restored']=='1')==
              ('1' in (r['uis'],r['pctf'])),('OSO',i))
        sale=shop.get(m['target'],{})
        equip=grid.get(m['target'],{})
        check(not equip or equip['ko']==m['ko'],('PCTF',i))
        check(all(sale.get(k,'')==r[k] for k in ('page','cell')),('UIS',i))
        m.update(uis_page=sale.get('page',''),uis_cell=sale.get('cell',''),
                 pctf_slot=equip.get('slot',''),pctf_group=equip.get('group',''),
                 pctf_page=equip.get('page',''),pctf_cell=equip.get('cell',''))
        m.update(state='이름/종류/가격/요구치/상점/공방 엔진 대조',use='실전 미확인',
                 storage='모의 복원' if saved['restored']=='1' else '모의 차단',
                 description=notes.get(i,''),hooks=effects[i],tag_lines=refs.get(i,[]),
                 external='외부 효과 전수 미확인',
                 trade='구매 모의' if int(r['uis']) else '차단 모의',paid_mock=r['paid'],
                 actual={83:'p5e 천현열전 2권 구매',90:'p5e 수술대전 구매·소지 안내',
                         116:'p5e 사과 구매 100/100',142:'p5e 짐말 선택·표시',
                         845:'p5e 무거운 송 갑주 전투마 구매·장착·수치 확인',
                         1230:'p5e 화씨벽 구매',981:'구매·시착 취소',997:'구매',
                         1212:'TX_Test_01 구매·장착·공방 저장·2회 재로드'}.get(i,'미확인'))
    pools={int(x['target']):int(x['town']) for x in table('visitor-test.csv')}
    patrol=routes(c)
    leaders={i:r['index'] for r in patrol for i in r['heroes']}
    pts={k for r in patrol for k in [r['template'],*r['reinforce']]}
    fac={r['faction'] for r in patrol}
    counts=Counter()
    for m in c.map['troops']:
        i=m['source']
        paths=sorted(k for k,f in m['parties'] if k in pts)
        label=('주점 순환' if m['target'] in pools else '지도 지휘관' if i in leaders else
               '지도 병력 틀' if paths else '별도 출현 미확인')
        counts[label]+=1
        m.update(state='이름/소속/승급 양쪽/스킬 실효값 엔진 대조',route=label,town=pools.get(m['target'],''),
                 patrol=leaders.get(i,''),templates=paths,actual='개별 만남·실전 미확인')
    # Compute possible upgrade paths from the actual staged table, without claiming an encounter.
    troops=c.map['troops']
    staged=(WORK/'p5e/troops.txt').read_text('utf8').splitlines()
    reached={r['source']:[r['source']] for r in troops if r['route'] in ('지도 지휘관','지도 병력 틀')}
    pending=deque(reached)
    skills=[]
    for i,r in enumerate(troops):
        j=23697+i*7
        fields=staged[j].split()
        check(fields[0]==r['id'] and [int(x)-3385 if x!='0' else 0 for x in fields[8:]]==r['upgrade'],i)
        words=map(int,staged[j+4].split())
        values=[int(v,16) for word in words for v in reversed(f'{word&0xffffffff:08x}')][:42]
        check(values==r['skills'],('skills',i))
        skills.append(dict(source=i,target=r['target'],**{s['key']:v for s,v in zip(c.map['skills'],values)}))
    emit(WORK/'skills-readback.csv',skills)
    while pending:
        i=pending.popleft()
        for t in troops[i]['upgrade']:
            if t and t not in reached:
                reached[t]=reached[i]+[t]
                pending.append(t)
    # Distinguish a source-only template from an active route. A tagged
    # operand can also be a range endpoint, so it cannot prove a spawn.
    tags={'troops':defaultdict(list),'templates':defaultdict(list)}
    for entry in table('people-references.csv'):
        for key,dst in tags.items():
            for index in ast.literal_eval(entry[key]):
                dst[index].append(f"{entry['table']}:{entry['line']}")
    totals=Counter()
    for i,r in enumerate(troops):
        r['possible_upgrade_path']=reached.get(i,[])
        r['tag_lines']=tags['troops'].get(i,[])
        if i in reached:
            label=r['route'] if len(reached[i])==1 else '지도 병력에서 승급 연결'
        elif r['town']!='':
            label='주점 순환'
        else:
            check(not r['templates'],('untracked template',i))
            label='순환 제외 틀에만 배정' if r['parties'] else '원본 틀 배정 없음'
        r['route_basis']=label
        totals[label]+=1
    check(len(reached)==140 and sum(totals.values())==1310 and totals['주점 순환']==76,totals)
    print('route evidence',totals)
    print('map roots and upgrade paths',len(reached),'direct item tags',len(refs))
    for m in c.map['factions']:
        m.update(state='등록 · 이름 엔진 대조',route='중립 순환' if m['source'] in fac else '독립 지도 출현 제외')
    for m in c.map['party_templates']:
        m.update(state='등록 · 구조 검사',route='중립 부대/증원' if m['source'] in pts else '순환 제외')
        m['tag_lines']=tags['templates'].get(m['source'],[])
    for m in c.map['skills']:
        m.update(state='기존 공통 · 순서/병종 값 대조',runtime='p5books 실효값 대조 · 소지 효과 포함')
    check(len(pools)==76 and len(leaders)==28 and len(fac)==19 and len(pts)==62,'coverage')
    for k,rows in c.map.items():emit(root/(k+'.csv'),rows)
    save(root/'ledger.json',{k+'.csv':sha(root/(k+'.csv')) for k in c.map})
    print('rows',sum(map(len,c.map.values())),counts,'pt',len(pts),'notes',len(notes))


if __name__=='__main__':main()
