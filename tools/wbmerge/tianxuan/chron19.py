"""P5: observe hourly world ticks on an offline workspace copy. Never save."""
from pathlib import Path
import sys
sys.path[:0]=[str(Path(__file__).resolve().parent),str(Path(__file__).resolve().parents[1])]
from finish19 import *
from world import G,P,ON,INTERVAL,SEEN,camp_menu
from patch19 import RUN, rows, parse_block
from inn19 import table, plus

SRC=RUN/'p5k'
class Probe:
    def __init__(self,name,files,src=SRC):
        self.root=RUN/name
        self.mod=self.root/'engine/Modules'/TEST
        assert self.mod.resolve()==self.mod and self.root.parent==RUN
        assert not (self.root/'probe.json').exists() and not sys.flags.optimize
        self.pool={}
        for f in files.split():
            p=self.mod/(f+'.txt')
            assert p.stat().st_nlink==1 and p.resolve()==p and sha(p)==sha(src/p.name)
            self.pool[p]=rows(src,p.name)
            setattr(self,f,self.pool[p])
    def script(self,key,ops):
        s=self.scripts
        i=int(s[1])
        assert len(s)==2+2*i and len(ops)<1750
        s.extend(['tx_trial_'+key+' -1',' '+block(ops)])
        s[1]=str(i+1)
        return call(i)
    def label(self,txt):
        q=self.quick_strings
        i=int(q[0])
        q[0]=str(i+1)
        q.append('qstr_p5trial_'+str(i)+' {!}'+txt.replace(' ','_'))
        return TAG+i
    def menu(self,menu,choice,change):
        m=self.menus
        j=next(i+1 for i,x in enumerate(m) if x.startswith('menu_'+menu+' '))
        opts=camp_menu.parse_opts(m[j])
        go=next(r[3] for r in opts if r[0]=='mno_'+choice)
        go[:]=change(go[:])
        m[j]=' '+' '.join(camp_menu.opt_line(o) for o in opts)+' '
        assert next(r[3] for r in camp_menu.parse_opts(m[j]) if r[0]=='mno_'+choice)==go
    def commit(self):
        for p,lines in self.pool.items():
            write(p,lines)
        save(self.root/'probe.json',{p.name:sha(p) for p in self.pool})

def dialogs(b):
    # 2200 requires a real conversation. Feed only its return value, once per block.
    pairs=[]
    for row in rows(SRC,'conversation.txt')[2:6]:
        co,i=parse_block(row.split(),3)
        re,j=parse_block(row.split(),i+2)
        for arr in (co,re):
            assert arr.count(op(2200,L))==1
            arr[arr.index(op(2200,L))]=read(L,667)
        pairs.append((co,re))
    for kind,ctx in enumerate((14,2)):
        body=[read(L+10,667),op(520,L+11,SEEN,L+10),op(500,SEEN,L+10,0),setv(L+12,G+198),setv(G+198,ctx)]
        for repeat in (0,1):
            cond,res=pairs[2*kind+repeat]
            action=b.script(f'record{ctx}_{repeat}',res)
            body.extend(branch(*cond,action,op(540,SEEN,L+10,1),*plus(660+kind*2+repeat)))
        body.extend([setv(G+198,L+12),op(500,SEEN,L+10,L+11)])
        pairs.append(b.script('pair'+str(ctx),body))
    pool=table(RUN/'reach/routes.csv')
    people=[(int(x['주점 도시 번호']),int(x['등록 번호'])) for x in pool if x['격리 출현 경로']=='주점']
    assert len(people)==len(set(people))==76
    a=[setv(L+10,G+271),read(L+11,40),read(L+12,41)]
    for town,t in people:
        a.extend([setv(G+271,town),put(40,t),put(41,town),put(667,t),pairs[4]])
    a.extend([setv(G+271,L+10),put(40,L+11),put(41,L+12)])
    town=b.script('people',a)
    route=b.script('party',[op(21,L),op(22,L+1),op(2120,L+2,L,100),read(L+3,L+2),
        op(32,L+3,0),op(132,L+3),op(1601,L+4,L+3),op(32,L+4,0),
        op(2120,L+5,L,700),read(L+6,L+5),op(4),eq(L+6,0),*plus(651),
        op(1652,L+7,L+3,0),put(667,L+7),setv(L+8,G+408),setv(G+408,L+3),
        pairs[5],setv(G+408,L+8),op(5),*plus(652),op(3),put(L+5,L+3),
        op(1602,L+9,L+3),*branch(op(32,L+9,0),*plus(653))])
    return town,route

def campaign(name='chronicle',speed=70):
    assert (name,speed) in [('chronicle',70),('normalClock',5)]
    b=Probe(name,'scripts menus quick_strings presentations')
    s=b.scripts
    town,route=dialogs(b)
    j=3+2*1557
    a=modify(s,j)
    pos=a.index(call(1556,L+3))+1
    a[pos:pos]=branch(eq(REG,1),setv(L+10,REG),op(1,route[1][0],L+3,L+4),setv(REG,L+10))
    s[j]=' '+block(a)
    # No invocation of tx_cycle from the fixture. Sample after the real dfes_tick.
    j=3+2*1311
    a=modify(s,j)
    assert a[-3]==call(1557)
    after=[*plus(650),read(L+42,650),op(2270,L+43),read(L+44,654),
           op(2106,L+43,L+44),put(655,L+43),put(656,G+2706),read(L+45,3),put(657,L+45),
           read(L+46,4),put(658,L+46)]
    for n in range(1,8):
        after.extend(branch(eq(L+42,24*n),put(670+n,REG),read(L+47,651),put(680+n,L+47),
                            *([put(690+n,L+43)] if speed==5 else [])))
    a[-2:-2]=branch(test(649,1),*after)
    s[j]=' '+block(a)
    def wait(old):
        assert old[-2:]==[op(1031,8760,5,1),op(2040)]
        return [*branch(test(649,0),put(649,1),op(2270,L+22),put(654,L+22),put(659,G+2706),
            setv(ON,1),setv(INTERVAL,7),call(1505),put(1,1),put(2,19),put(3,0),put(4,0),town),
            read(L+22,650),setv(L+23,169),op(2106,L+23,L+22),op(2111,L+23,1),
            *old[:-2],op(1031,L+23,speed,0),op(2040)]
    b.menu('camp','camp_wait_here',wait)
    p=b.presentations
    j=next(i+1 for i,r in enumerate(p) if r.startswith('prsnt_tx_folio '))
    a=modify(p,j,True)
    labels=[('Hour',[650,655,659,656,657,658]),('New',range(671,678)),
            ('Seen',range(681,688)),('Map',[651,652,653,660,661,662,663])]
    if speed==5:
        labels[2]=('Times',range(691,698))
    for n,(label,ids) in enumerate(labels):
        a.extend(read(REG+30+i,k) for i,k in enumerate(ids))
        msg=b.label(label+' '+' '.join('{reg%d}'%(30+i) for i in range(len(ids))))
        a.extend([op(910,REG+20,msg,0),*size(835,835),*place(42+460*(n//2),708-24*(n%2)),op(921,REG+20,0x301f13)])
    p[j]=p[j].split()[0]+'  '+block(a)
    b.commit()
if __name__=='__main__':campaign()
