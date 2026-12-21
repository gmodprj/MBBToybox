"""T05/06/08/09/14, temporary campaign script calls. Never install or save."""
import sys,csv
from pathlib import Path
sys.path[:0]=[str(Path(__file__).resolve().parent),str(Path(__file__).resolve().parents[1])]
from finish19 import *
from world import G,ON,INTERVAL
from battle19 import parts,I
from books import INT,REWARDS

target=WORK/'r19/gear'
folder=target/'engine/Modules'/TEST
D=T+1209
def gear():
    # All operations in this run are local to the current game instance.
    return [op(500,D,104,1),op(6,L,106,116),op(500,D,L,0),op(3),call(812,0),
        *[setv(L+n,0) for n in range(1,7)],op(6,L,3065,4316),op(1570,L+7,L),
        call(817,L,L+7),op(4),eq(REG,1),inc(L+1),call(844,0),call(818,0,L),call(812,0),
        op(2120,L+8,L,1),setv(L+9,-1),op(6,L+10,0,9),op(2120,L+11,L+10,106),
        op(540,D,L+11,L+8),op(1541,L+12,D+1,L+10),eq(L+12,L),
        op(1542,L+12,D+1,L+10),eq(L+12,0),setv(L+9,L+10),inc(L+2),op(3),
        call(846),op(4),op(30,L+9,0),op(1541,L+12,D+1,L+9),eq(L+12,-1),
        op(2120,L+11,L+9,106),op(540,D,L+11,0),inc(L+3),
        op(5),setv(L+5,L),op(3),op(5),eq(REG,0),inc(L+4),op(3),op(3),
        *[put(840+n,L+n) for n in range(1,6)]]

def clock():
    # Hourly dispatch, with the guards in the candidate left intact.
    a=[put(0,1),put(1,1),put(2,19),put(3,0),put(4,0),setv(ON,1),setv(INTERVAL,7)]
    for i,(key,normal) in enumerate([(ON,1),(INTERVAL,7),(1,1),(2,19)]):
        change=lambda v:setv(key,v) if key>19 else put(key,v)
        a.extend([change(0),op(6,L,0,24),call(1557),op(3),change(normal)])
    a.extend([read(L,3),put(850,L),read(L,4),put(851,L)])
    for n in range(4):a.extend([op(6,L,0,24),call(1557),op(3),put(852+n,REG)])
    a.extend([read(L,112),op(4),op(32,L,0),op(132,L),op(1609,L+1,L),eq(L+1,369),
              op(2204,L+2,L),eq(L+2,95),op(1232,L),put(856,1),call(1556,12),
              put(857,REG),read(L,112),op(132,L),op(1609,L+1,L),eq(L+1,369),put(858,1),op(3)])
    return a

def bag():
    return [op(1540,L+1,T),op(6,L,10,L+1),op(1541,L+2,T,L),eq(L+2,-1),
            op(2120,L+3,L,1000),put(L+3,1),op(3)]

def awards(append):
    lines=(src/'triggers.txt').read_text('utf8').splitlines()[48:]
    assert len(lines)==20
    with (WORK/'boss18-grants.csv').open(encoding='utf-8-sig') as f:ref=list(csv.DictReader(f))
    a=[put(300,1),put(301,0),put(302,0),setv(L+4,0),op(2167,L+5,T),put(860,L+5)]
    for j,line in enumerate(lines):
        _,co,body=parts(line)
        if j<19:
            assert co[1]==op(2302,L,(8<<56)+371+j)
            co[1]=setv(L,1)
            a.append(put(310+j,0))
        check=[op(4),*co,*body,op(3)]
        once=append('grant'+str(j),check)
        a.extend([once,once])
        for row in ref:
            if int(row['line'])!=51+j:continue
            item,imod=int(row['target']),int(row['modifier'])
            a.extend([setv(L+6,0),op(6,L,10,L+1),eq(L+6,0),op(2120,L+3,L,1000),
                      test(L+3,1),op(1541,L+2,T,L),eq(L+2,item),op(1542,L+2,T,L),eq(L+2,imod),
                      op(1543,T,L,-1),inc(L+4),inc(L+6),op(3),op(4),eq(L+6,0),put(866,item),op(3)])
        if j==18:a.append(put(861,L+4))
    return a+[put(862,L+4),read(L,301),put(863,L),read(L,302),put(864,L),op(2167,L,T),put(865,L)]

def books(append):
    tr=modify((src/'simple_triggers.txt').read_text('utf8').splitlines(),89,True)
    assert tr[0]==op(NEG|37) and tr[-2]==op(3) and tr[-3][0]==1120 and tr[-8]==op(3)
    # Omit map-only state, quest notification and popup.
    readbook=append('complete',[op(4),*tr[1:-7],tr[-1],op(3)])
    a=[op(2172,L+3,T,2),put(870,L+3),op(6,L,10,L+1),op(2120,L+2,L,1000),test(L+2,1),
       op(1541,L+2,T,L),eq(L+2,-1),setv(L+4,L),op(3),
       *[setv(L+k,0) for k in (7,8,9,10)]]
    for j,skill in enumerate(REWARDS):
        it=3146+j
        def level(k):return op(2170,L+k,skill,T) if skill is not None else op(2172,L+k,T,2)
        a.extend([level(5),op(1543,T,L+4,it)])
        if j<7:
            a.extend([op(507,it,4,INT[j]),op(507,it,3,0),op(507,it,2,993),setv(G+289,it),readbook,
                      level(6),op(4),op(547,it,3,1),inc(L+7),op(32,L+6,L+5),inc(L+8),op(3),
                      setv(G+289,it),readbook,level(11),op(4),eq(L+11,L+6),op(547,it,3,1),inc(L+9),op(3)])
        else:
            a.extend([level(6),op(1530,T,it,0),level(11),op(1531,T,it),op(1531,T,it),level(12),
                      op(4),eq(L+6,L+11),eq(L+12,L+5),inc(L+5),eq(L+5,L+6),inc(L+10),op(3)])
        a.append(op(1543,T,L+4,-1))
    return a+[put(871+k,L+7+k) for k in range(4)]

def main():
    assert not sys.flags.optimize and folder.resolve()==folder
    files=['scripts.txt','presentations.txt','quick_strings.txt']
    manifest=load(src/'manifest.json')
    for f in files:
        p=folder/f
        assert p.resolve()==p and p.stat().st_nlink==1 and sha(p)==manifest[f]==sha(src/f)
    s,prs,q=[(src/f).read_text('utf8').splitlines() for f in files]
    def append(key,ops):
        i=int(s[1])
        assert len(s)==2+2*i and len(ops)<1800
        s.extend(['tx_gear_'+key+' -1',' '+block(ops)])
        s[1]=str(i+1)
        return call(i)
    for i,n in [(812,'pctf_apply_equipment'),(818,'pctf_place_item'),(844,'pctf_eq_begin'),
                (846,'pctf_eq_cancel'),(1557,'tx_cycle')]:assert s[2+2*i]==n+' -1'
    j=s.index('tx_prepare -1')+1
    new=[put(839,1),op(1107,0),append('equip',gear()),append('time',clock()),
         append('loot',bag()+awards(append)),append('book',bag()+books(append)),op(1107,1)]
    s[j]=' '+block(modify(s,j)+branch(test(839,0),*new))
    j=next(i for i,v in enumerate(prs) if v.startswith('prsnt_tx_folio '))+1
    a=modify(prs,j,True)
    for name,start,n,x,y in [('EQ',841,5,200,710),('H',850,9,200,690),('G',860,7,516,710),('B',870,5,516,690)]:
        a.extend(read(REG+30+i,start+i) for i in range(n))
        label=name+' '+' '.join('{reg%d}'%(30+i) for i in range(n))
        key=TAG+int(q[0])
        q[0]=str(int(q[0])+1)
        q.append(f'qstr_tx_gear_{name.lower()} {{!}}'+label.replace(' ','_'))
        a.extend([op(910,REG+20,key,0),*size(815,815),*place(x,y),op(921,REG+20,0x301f13)])
    prs[j]=prs[j].split()[0]+'  '+block(a)
    for f,r in zip(files,[s,prs,q]):write(folder/f,r)
    save(target/'probe.json',{f:sha(folder/f) for f in files})
    print('ready',s[1])
if __name__=='__main__':main()
