"""1.9 only. Instrument a fresh workspace copy for an offline, unsaved session."""
from pathlib import Path
import sys
sys.path[:0]=[str(Path(__file__).resolve().parent),str(Path(__file__).resolve().parents[1])]
from world import T,S,L,DATA,REG,NEG,op,eq,setv,block,modify,put,read,branch,routes
from folio import TAG,place,size
from protect import WORK,BASE,TEST,sha,save,read as load
from catalog import Catalog
from readback_test import probe
from probe import write

root=WORK/'r19/finish'
mod=root/'engine/Modules'/TEST
src=WORK/'r19/final/p5g'
helper=T+4
def call(i,*p):return op(1,S+i,*p)
def inc(v):return op(2105,v,1)
def test(k,v):return op(540,DATA,k,v)
def inv():
    # Remember only originally empty cells. Never touch pre-existing equipment.
    a=[call(924),op(1107,0),op(2149,L+10,T),op(1528,T,10000000),op(1540,L+1,T),op(2167,L+2,T),
       put(810,L+2),setv(L+3,0),setv(L+4,0),setv(L+5,0),setv(L+6,0),
       op(6,L+7,10,L+1),op(1541,L+8,T,L+7),op(NEG|30,L+8,0),
       op(2120,L+9,L+7,1000),put(L+9,1),op(3)]
    for k in [200,203,207,209,228,229,337,384]:a.append(op(500,helper,k,int(k==209)))
    return a+[op(6,L,3065,4316),op(32,L+2,0),op(2120,L+8,L,1),op(500,helper,208,L+8),
       op(500,helper,216,0),call(925,L,0),setv(L+11,REG),op(2149,L+12,T),call(928),
       op(2149,L+13,T),op(2106,L+12,L+13),op(2167,L+14,T),
       op(4),eq(L+11,1),op(540,helper,216,1),op(32,L+12,0),op(540,helper,218,L+12),
       inc(L+14),eq(L+14,L+2),inc(L+3),
       op(6,L+7,10,L+1),op(2120,L+9,L+7,1000),test(L+9,1),op(1541,L+8,T,L+7),eq(L+8,L),
       op(1542,L+8,T,L+7),eq(L+8,0),op(1543,T,L+7,-1),inc(L+4),op(3),op(1528,T,L+12),
       op(5),eq(L+11,0),op(540,helper,216,0),eq(L+12,0),eq(L+14,L+2),inc(L+5),
       op(5),setv(L+6,L),op(3),op(3),op(1529,T,10000000),op(1107,1),
       op(2149,L+13,T),op(2106,L+13,L+10),op(2167,L+14,T),
       *[put(811+i,L+k) for i,k in enumerate([3,4,5,6,13,14])]]

def patrol(c):
    a=[setv(L+k,0) for k in range(10)]
    for r in routes(c):
        i=r['index']
        a.extend([call(1556,i),op(4),eq(REG,1),inc(L),read(L+10,100+i),op(32,L+10,0),
                  op(132,L+10),op(1609,L+11,L+10),eq(L+11,r['party_id']),
                  op(2204,L+12,L+10),eq(L+12,76+r['faction']),op(1601,L+13,L+10),
                  op(32,L+13,0),op(1602,L+14,L+10),op(2105,L+4,L+13),op(2105,L+5,L+14),
                  inc(L+(3 if r['party_id']==392 else 2 if r['heroes'] else 1))])
        for h in r['heroes']:
            a.extend([op(1630,L+15,L+10,3385+h),eq(L+15,1),inc(L+6)])
        a.extend([call(1556,i),eq(REG,0),test(100+i,L+10),inc(L+7),op(5),setv(L+8,i+1),op(3)])
    assert len(a)<1800
    return a+[put(820+k,L+k) for k in range(9)]

def main():
    assert not sys.flags.optimize and root.resolve()==root and mod.resolve()==mod
    files=['scripts.txt','presentations.txt','quick_strings.txt']
    manifest=load(src/'manifest.json')
    for f in files:
        p=mod/f
        assert p.resolve()==p and p.stat().st_nlink==1 and sha(p)==manifest[f]==sha(src/f)
    tmp=root/'readback'
    probe(tmp,True,src)
    s,prs,q=[(tmp/f).read_text('utf8').splitlines() for f in files]
    def append(name,ops):
        i=int(s[1])
        assert len(s)==2+2*i and len(ops)<1800
        s.extend(['tx_finish_'+name+' -1',' '+block(ops)])
        s[1]=str(i+1)
        return call(i)
    for i,n in [(1556,'tx_spawn'),(924,'uis_init'),(925,'uis_match'),(928,'uis_buy')]:
        assert s[2+2*i]==n+' -1'
    j=s.index('tx_prepare -1')+1
    a=modify(s,j)
    # The only four book buffs for these records are on the booksellers.
    # Count the base levels using the original expected values, with the skill modifier suppressed.
    dry=root/'base'
    probe(dry,False,src)
    raw=(dry/files[0]).read_text('utf8').splitlines()
    pos=s.index('game_get_skill_modifier_for_troop -1')+1
    hook=modify(s,pos)
    assert hook[-1]==op(2075,L+2)
    s[pos]=' '+block(hook[:-1]+branch(test(801,1),setv(L+2,0))+hook[-1:])
    extra=[put(801,1),setv(REG+41,0),setv(REG+49,0)]
    for i in range(0,1310,12):
        row=raw.index(f'tx_read_units_{i} -1')+1
        extra.append(append('base_'+str(i),modify(raw,row)))
    extra.extend([put(802,REG+41),put(803,REG+49),put(801,0),
                  append('buy',inv()),append('patrol',patrol(Catalog())),put(800,1)])
    s[j]=' '+block(a[:9]+branch(test(800,0),*extra)+a[9:])
    j=next(i for i,v in enumerate(prs) if v.startswith('prsnt_tx_folio '))+1
    a=modify(prs,j,True)
    for n,(name,keys) in enumerate([('BASE',[802,803]),('BUY',range(810,817)),('MAP',range(820,829))]):
        a.extend(read(REG+33+i,k) for i,k in enumerate(keys))
        label=name+' '+' '.join('{reg%d}'%(33+i) for i,k in enumerate(keys))
        key=TAG+int(q[0])
        q[0]=str(int(q[0])+1)
        q.append(f'qstr_tx_finish_{n} {{!}}'+label.replace(' ','_'))
        a.extend([op(910,REG+20,key,0),*size(740,740),*place(215 if n!=1 else 410,728-(n//2)*16),
                  op(921,REG+20,0x301f13)])
    prs[j]=prs[j].split()[0]+'  '+block(a)
    for f,r in zip(files,[s,prs,q]):write(mod/f,r)
    save(root/'probe.json',{f:sha(mod/f) for f in files})
    print('ready',s[1])
if __name__=='__main__':main()
