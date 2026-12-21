"""T01, T02, T04, T05, T07 and T08. Read-only checks on generated txts."""
import sys
from pathlib import Path
import zipfile
import re
from collections import Counter, defaultdict

sys.path.insert(0,str(Path(__file__).resolve().parent))
from catalog import Catalog, WORK, TABLES, emit, check, records, SOURCE, stacks
from probe import lines
from protect import MOD, save
from equipment import DEFER


def dependencies():
    # A tag index is discovery evidence, not proof that an effect fires.
    hits=[]
    people=[]
    with zipfile.ZipFile(SOURCE,metadata_encoding='gb18030') as z:
        for kind in ['scripts','mission_templates','triggers','simple_triggers','menus','conversation','presentations']:
            text=records(z,kind+'.txt')
            owner=''
            for j,l in enumerate(text):
                if kind=='scripts' and j>=2 and j%2==0:
                    owner=l.split()[0]
                    continue
                if l.startswith(('mst_','menu_','prsnt_','dlga_')):owner=l.split()[0]
                if not l.strip():continue
                refs=defaultdict(set)
                for v in re.findall(r'(?<!\S)\d{17,19}(?=\s|$)',l):
                    n=int(v)
                    typ=n>>56
                    if typ in (4,5,6,8,13,19):refs[typ].add(n&((1<<56)-1))
                if refs[5] or refs[8]:
                    people.append(dict(table=kind,line=j+1,owner=owner,troops=sorted(refs[5]),
                                       templates=sorted(refs[8]),test='T07 T08 태그 위치'))
                if not refs[4] and not (kind=='scripts' and ('spawn_' in owner or owner=='get_ammo_speed')):continue
                hits.append(dict(table=kind,line=j+1,owner=owner,items=sorted(refs[4]),troops=sorted(refs[5]),
                                 factions=sorted(refs[6]),parties=sorted(refs[8]),scripts=sorted(refs[13]),
                                 skills=sorted(refs[19]),test='T05 T06 T08 미확인'))
    emit(WORK/'references.csv',hits)
    emit(WORK/'people-references.csv',people)
    print('people/template tag groups',len(people))
    print('source reference groups',len(hits))


def matrix(rows):
    check(len(rows)==125 and all(len(r)==125 for r in rows),'shape')
    for j,a in enumerate(lines('factions.txt')[3::2]):
        check(rows[j][:76]==a.split(),j)
    for i,row in enumerate(rows):
        check(all(float(x)==0 for x in (row[76:] if i<76 else row[:76])),i)


def disjoint(mapping):
    for k,rows in mapping.items():
        pre,n,offset=TABLES[k]
        check(len(rows)==n and {r['target'] for r in rows}==set(range(offset,offset+n)),k)
        check(len({r['id'] for r in rows})==n,k)
        check(len({(r['key'],r['occurrence']) for r in rows})==n,k)


def mutations(c,rows):
    bad=rows.copy()
    bad[0]=bad[0].copy()
    bad[0][76]='1'
    items=c.map['items']
    broken=dict(c.map,items=[dict(items[0],target=3066),*items[1:]])
    for fun,arg in ((matrix,bad),(disjoint,broken),(lambda a:list(stacks(a)),['pt_invalid']*6+['1310','1','1','0']+['-1']*5)):
        try:fun(arg)
        except ValueError:continue
        raise AssertionError(fun)


def check_items(c):
    complete='--complete' in sys.argv
    a=(MOD/'item_kinds1.txt').read_text('utf8').splitlines()
    idx=[j for j,l in enumerate(a) if l.strip().startswith('itm_')]+[len(a)]
    check(int(a[1])==4316 and len(idx)==4317,'item count')
    check(a[2:len(lines('item_kinds1.txt'))]==lines('item_kinds1.txt')[2:],'base items')
    count=0
    for i,src in enumerate(c.rows['items']):
        j=idx[3065+i]
        r=a[j].split()
        n=4+2*int(src[3])
        check(r[0]==c.map['items'][i]['id'] and r[3:n:2]==src[3:n:2] and r[n:]==src[n:],i)
        allow,fx=c.blocks[i]
        check(int(a[j+1])==len(allow),i)
        if allow:check(list(map(int,a[j+2].split()))==[76+f for f in allow],i)
        pos=j+2+bool(allow)
        check(int(a[pos])==(0 if i in DEFER and not complete else len(fx)),i)
        check(len([l for l in a[pos+1:idx[3066+i]] if l.strip()])==int(a[pos]),i)
        count+=int(a[pos])
    check(count==(38 if complete else 33),'triggers')
    check((MOD/'skills.txt').read_bytes().decode('utf-8-sig').splitlines()==lines('skills.txt'),'base skills')
    check(not any(m['above_base'] for m in c.map['skills']),'skill overflow')
    print('items 1251, triggers',count,'common skills 42')


def names(c,k):
    name='item_kinds' if k=='items' else k
    expected={m['id']+suffix:m['ko'] for m in c.map[k] for suffix in
              (['','_pl'] if k in ('items','troops') else [''])}
    for lang in ('en','ko'):
        src=(MOD/'languages'/lang/(name+'.csv')).read_text('utf-8-sig')
        pairs=[l.split('|',1) for l in src.splitlines() if l.startswith(TABLES[k][0]+'_tx_')]
        check(len(pairs)==len(expected) and dict(pairs)==expected,(lang,k))


def main():
    c=Catalog()
    disjoint(c.map)
    a=(MOD/'factions.txt').read_text('utf8').splitlines()
    rows=[l.split() for l in a[3::2]]
    matrix(rows)
    mutations(c,rows)
    check_items(c)
    names(c,'items')
    if '--p3' in sys.argv:
        from people import verify
        verify(c,rows)
        for k in ('troops','factions','party_templates'):names(c,k)
    if '--refs' in sys.argv:dependencies()
    print('ledger, matrix, translations and 3 negative tests OK')


if __name__=='__main__':
    main()
