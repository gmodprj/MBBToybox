"""P5 T04/05/07/12/14/15. Disposable p23 readback, only in the isolated runtime."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from folio import L, S, REG, TAG, op, eq, setv, block, place, size
from world import modify
from protect import MOD, WORK, BASE, read, sha, inventory
from catalog import Catalog, check, SOURCE, records
import zipfile
from folio import ph
from probe import write
from people import overlay


def book_levels(c):
    with zipfile.ZipFile(SOURCE,metadata_encoding='gb18030') as z:
        scripts=records(z,'scripts.txt')
    j=next(i for i,l in enumerate(scripts) if l.startswith('game_get_skill_modifier_for_troop '))
    ops,end=ph.parse_block(scripts[j+1].split(),0)
    check(end==len(scripts[j+1].split()) and ops[18:]==[op(3),op(2075,L+2)],'source books')
    buffs={}
    for index,(book,skill) in enumerate([(88,11),(89,17),(90,10)]):
        start=4+index*5
        check(ops[start:start+4]==[eq(L+1,(19<<56)+skill),op(1,S+430,L,(4<<56)+book),
              op(32,REG,0),op(2105,L+2,1)],book)
        for r in c.map['troops']:
            if book in r['items']:
                check(r['skills'][skill]==0,'bookseller base')
                buffs[r['target'],skill]=1
    check(set(buffs)=={(3659,10),(3659,11),(3659,17),(3660,11)},buffs)
    return buffs


def probe(dst,books,source=None):
    c=Catalog()
    buffs=book_levels(c) if books else {}
    if source is None:source=WORK/'p5c'
    dst.mkdir()
    scripts,prs,qs=[(source/(x+'.txt')).read_text('utf8').splitlines()
                    for x in ('scripts','presentations','quick_strings')]
    calls=[setv(REG+n,0) for n in range(41,50)]
    def add(key,body):
        idx=int(scripts[1])
        check(len(scripts)==2+2*idx and len(body)<1800,key)
        scripts.extend(['tx_read_'+key+' -1',' '+block(body)+' '])
        scripts[1]=str(idx+1)
        calls.append(op(1,S+idx))
    def count(a,b,reg,who):
        return [op(4),eq(a,b),op(2105,REG+reg,1),op(5),setv(REG+49,who),op(3)]
    # Six 4-bit skill levels per non-negative 24-bit literal. Check each level,
    # including zeros, against store_skill_level for the loaded troop.
    for j in range(0,1310,12):
        body=[]
        for row in c.map['troops'][j:j+12]:
            t=row['target']
            for start in range(0,42,6):
                packed=sum((v+buffs.get((t,start+k),0))<<(4*k)
                           for k,v in enumerate(row['skills'][start:start+6]))
                body.extend([setv(L,packed),op(6,L+1,start,start+6),op(2170,L+2,L+1,t),
                             op(2119,L+3,L,16),op(2108,L,16),
                             *count(L+2,L+3,41,t),op(3)])
            for k,up in enumerate(row['upgrade']):
                body.extend([op(1561,L,t,k),*count(L,3385+up if up else 0,42,t)])
            body.extend([op(2173,L,t),*count(L,76+row['faction'],43,t)])
        add('units_'+str(j),body)
    for idx,name in [(925,'uis_match'),(817,'pctf_item_allowed')]:
        check(scripts[2+idx*2].split()[0]==name,name)
    helper=(5<<56)+4
    for n,key in enumerate([200,203,229]):
        calls.extend([op(520,L+n,helper,key),op(500,helper,key,0)])
    for j in range(0,1251,36):
        body=[]
        for row in c.map['items'][j:j+36]:
            i=row['target']
            for code,k,n in [(2701,'price',44),(2702,'requirement',45),(1570,'kind',46)]:
                body.extend([op(code,L,i),*count(L,int(row[k]),n,i)])
            for idx,k,arg,n in [(925,'UIS',0,47),(817,'PCTF',row['kind'],48)]:
                body.extend([op(1,S+idx,i,arg),*count(REG,int(row[k]=='후보'),n,i)])
        add('items_'+str(j),body)
    for n,key in enumerate([200,203,229]):
        calls.append(op(500,helper,key,L+n))
    for n,(troop,skill) in enumerate(sorted(buffs)):
        calls.append(op(2170,REG+50+n,skill,troop))
    pos=scripts.index('tx_prepare -1')+1
    scripts[pos]=' '+block(modify(scripts,pos)+calls)+' '
    offset=next(j for j,r in enumerate(prs) if r.startswith('prsnt_tx_folio '))+1
    label='P5 {reg41} {reg42} {reg43} / {reg44} {reg45} {reg46} {reg47} {reg48} / {reg49}'
    if books:label+=' / {reg50} {reg51} {reg52} {reg53}'
    qid=TAG+int(qs[0])
    qs[0]=str(int(qs[0])+1)
    qs.append('qstr_tx_probe {!}'+label.replace(' ','_'))
    header=[op(910,REG+20,qid,0),*size(695,695),*place(234,696),op(921,REG+20,0x301f13)]
    prs[offset]=prs[offset].split()[0]+'  '+block(modify(prs,offset,True)+header)
    for name,rows in [('scripts',scripts),('presentations',prs),('quick_strings',qs)]:
        write(dst/(name+'.txt'),rows)


def stage(name,prev,measure):
    dest=WORK/name
    check(not dest.exists() and MOD.resolve()==MOD and MOD.is_relative_to(WORK),'paths')
    expected=read(WORK/'p5c/manifest.json')
    check(expected==read(WORK/'p5d/manifest.json'),'candidates')
    if measure:
        if prev=='p5a':
            check(inventory(MOD)==dict(read(BASE/'module.json'),**read(WORK/prev/'manifest.json')),'preflight')
        probe(dest,name=='p5books')
    else:
        dest.mkdir()
        for f in ('scripts.txt','presentations.txt','quick_strings.txt'):
            src=WORK/'p5c'/f
            check(sha(src)==expected[f],f)
            (dest/f).write_bytes(src.read_bytes())
    overlay(dest,WORK/prev)
    now=read(dest/'manifest.json')
    check(set(now)==set(expected),'paths')
    check({k for k,v in now.items() if expected[k]!=v}==(
          {'scripts.txt','presentations.txt','quick_strings.txt'} if measure else set()),'delta')
    print(name,'instrumented' if measure else 'clean p5c',flush=True)


if __name__=='__main__':
    if sys.argv[1:]==['probe']:stage('p5read','p5a',True)
    elif sys.argv[1:]==['books']:stage('p5books','p5read',True)
    elif sys.argv[1:]==['clean']:stage('p5clean','p5books',False)
    else:raise ValueError('probe, books or clean')
