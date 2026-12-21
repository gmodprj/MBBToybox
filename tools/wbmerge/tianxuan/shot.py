"""T06, tests for the five hand-origin AI shots. No mission or ground target code."""
import sys
import zipfile
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from catalog import Catalog,SOURCE,records,emit,WORK
from folio import L,S,REG,op,check,eq,setv,ph,block,lines,write
from equipment import DEFER

NIGHT=(982,985)
MASK=(1<<56)-1


def source(c):
    with zipfile.ZipFile(SOURCE,metadata_encoding='gb18030') as z:
        a=records(z,'scripts.txt')
        mt=records(z,'mission_templates.txt')
    arc=[l for l in mt if str((4<<56)+981) in l]
    check(len(arc)==9 and all(l.startswith('3.000000 ') and str((4<<56)+997) in l for l in arc),'held')
    helpers={}
    for i,k in [(658,'power_draw_skill_speed_fixed'),(659,'h_archery_skill_speed_fixed'),(661,'get_ammo_speed')]:
        check(a[i*2+2].split()[0]==k,k)
        helpers[S+i]=ph.parse_block(a[i*2+3].split(),0)[0]
    shots={}
    for i in DEFER:
        raw,=c.blocks[i][1]
        w=raw.split()
        ops,end=ph.parse_block(w,1)
        check(end==len(w) and float(w[0])==-51 and c.map['items'][i]['kind']==8,i)
        check(ops[:2]==[op(2071,L),op(1707,L)] and ops[-2]==op(1829,L,3,L+12,L+1,L+6,L+10,L+11),i)
        check([x for x in ops if x[0]==1]==[op(1,S+661,L,L+1,0)],i)
        check(ops[28:33]==[op(2076,2,L,9,1),op(722,2,15,1),op(720,2,1,1),op(1709,3,L),op(718,2,3)],i)
        check((op(2273) in ops)==(i in NIGHT),i)
        # The trigger is also called with empty quivers. Do not synthesize a missile
        # without a matching used stack. Preserve the source's launcher and speed.
        ops[28:28]=[op(32,L+10,0)]
        ops[2:2]=[setv(L+10,-1),setv(L+6,0),setv(L+11,0),op(2124,1000)]
        ops.insert(ops.index(op(2108,L+12,10))+1,op(2124,1000))
        shots[i]=ops
    for body in [*helpers.values(),*shots.values()]:
        for n,args in body:
            for x in args:
                check(x>>56 in (-1,0,1,13,17) and (x>>56!=13 or x in helpers),(n,x))
    return helpers,shots


def execute(c,i,body,helpers,ai=True,night=True,roll=0,ammo=True,mounted=False):
    # Interpret only the opcodes reachable in these five item triggers.
    # Both branches and loop bounds are evaluated. Unsupported operations fail.
    state={REG:0}
    positions={}
    missiles=[]
    weapon=3065+i
    arrow=4062
    fp=1000
    def run(code,params=()):
        nonlocal fp
        v={}
        def get(x):return v.get(x,0) if x>>56==17 else state[x] if x>>56==1 else x
        def put(x,y):
            if x>>56==1:state[x]=y
            else:v[x]=y
        def part(start,end):
            nonlocal fp
            p=start
            either=False
            while p<end:
                full,a=code[p]
                p+=1
                n=full&0x3fffffff
                if n in (4,6):
                    depth=1
                    cuts=[p-1]
                    while depth:
                        kind=code[p][0]
                        if kind in (4,6):depth+=1
                        if (kind==5 or kind==3) and depth==1:cuts.append(p)
                        if kind==3:depth-=1
                        p+=1
                    if n==4:
                        for x,y in zip(cuts,cuts[1:]):
                            if part(x+1,y):break
                    else:
                        j=get(a[1])
                        while j<get(a[2]):
                            put(a[0],j)
                            part(cuts[0]+1,cuts[1])
                            j+=1
                    continue
                b=list(map(get,a))
                if n in (31,32,30,1707,2273):
                    if n==1707:cond=ai
                    elif n==2273:cond=night
                    elif n==31:cond=b[0]==b[1]
                    elif n==32:cond=b[0]>b[1]
                    else:cond=b[0]>=b[1]
                    either|=cond!=bool(full>>31)
                    if full&(1<<30):continue
                    if not either:return False
                    either=False
                    continue
                if n==1:run(helpers[a[0]],b[1:])
                elif n==2124:fp=b[0]
                elif n in (21,22,23):put(a[0],params[b[1]-1 if n==23 else n-21])
                elif n==2133:put(a[0],b[1])
                elif n==2136:put(a[0],roll)
                elif n in (2120,2122):put(a[0],b[1]+b[2] if n==2120 else b[1]*b[2])
                elif n==2105:put(a[0],b[0]+b[1])
                elif n==2107:put(a[0],b[0]*b[1])
                elif n==2108:put(a[0],int(b[0]/b[1]))
                elif n==2110:put(a[0],min(b))
                elif n==2130:put(a[0],b[0]*fp)
                elif n==2131:put(a[0],int(b[0]/fp))
                elif n==2071:put(a[0],27)
                elif n==1726:put(a[0],weapon)
                elif n==1718:put(a[0],3587)
                elif n==1714:put(a[0],11 if mounted else -1)
                elif n in (1804,1541):put(a[0],[weapon,arrow if ammo else -1,-1,-1][b[2]])
                elif n==1542:put(a[0],0)
                elif n==1570:put(a[0],c.map['items'][b[1]-3065]['kind'])
                elif n==1977:put(a[0],99)
                elif n==2710:put(a[0],100)
                elif n==2702:put(a[0],int(c.map['items'][i]['requirement']))
                elif n==2709:put(a[0],int(c.rows['items'][i][-5]))
                elif n==2170:put(a[0],{33:12,23:6}[b[1]])
                elif n==2076:positions[b[0]]=('hand',b[1],b[2])
                elif n in (722,720):positions[b[0]]+=(n,b[1])
                elif n==1709:positions[b[0]]=('look',b[1])
                elif n==718:positions[b[0]]+=positions[b[1]]
                elif n==700:positions[b[0]]=positions[b[1]]
                elif n==1829:
                    check(positions[b[1]]==('hand',27,9,722,15,720,1,'look',27),'origin')
                    check(b[0]==27 and b[3:]==[weapon,0,arrow,0] and b[2]>0 and fp==1000,b)
                    missiles.append(b[2])
                else:raise ValueError((n,b))
            return True
        return part(0,len(code))
    run(body)
    check(fp==1000,'fixed point')
    return missiles


def verify(c,helpers,shots):
    ledger=[]
    for i,ops in shots.items():
        for ai,night,roll,ammo,mounted in [(False,True,0,True,False),(True,False,0,True,False),
                (True,True,0,False,False),(True,True,29,True,False),(True,True,30,True,True),
                (True,True,0,True,True)]:
            hit=execute(c,i,ops,helpers,ai,night,roll,ammo,mounted)
            expected=int(ai and ammo and (i not in NIGHT or (night and roll<30)))
            check(len(hit)==expected,(i,hit,expected))
            ledger.append(dict(item=i,ai=ai,night=night,roll=roll,ammo=ammo,mounted=mounted,
                               expected=expected,actual=len(hit),speed=hit,test='T06 모의 실행'))
    emit(WORK/'shots.csv',ledger)
    print('T06 isolated shot cases',len(ledger))


def install(app,out):
    helpers,shots=source(app.c)
    verify(app.c,helpers,shots)
    remap={}
    def convert(body):
        return [op(n,*[remap[x] if x>>56==13 else x for x in a]) for n,a in body]
    for old,ops in helpers.items():
        remap[old]=app.script('speed_'+str(old&MASK),convert(ops))
    src=(out/'item_kinds1.txt').read_text('utf8').splitlines()
    for i in sorted(shots,reverse=True):
        j=next(j for j,s in enumerate(src) if s.strip().startswith('itm_tx_%04d '%i))
        p=j+2+int(bool(app.c.blocks[i][0]))
        check(int(src[p])==0,i)
        src[p:p+1]=['1','-51.000000  '+block(convert(shots[i]))+' ']
    write(out/'item_kinds1.txt',src)
    for kind,r,_,text in app.records:
        if kind==4 and r['source'] in shots:
            text[text.index('추가 발사 보류')]='병사 추가 발사 / '+('야간 30%' if r['source'] in NIGHT else '한 발')


if __name__=='__main__':
    c=Catalog()
    verify(c,*source(c))
