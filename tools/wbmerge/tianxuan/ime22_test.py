"""Check the actual B2 module operations in isolation with no game or profile writes."""
import sys
import re
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from ime22 import *
from ime22_probe import TAG, ROOT22, read, sha, rows, FILES, TARGET


def blocks(a):
    stack = [[]]
    for n,args in a:
        if n in (4,6):
            branches = [[]]
            stack[-1].append((n,(args,branches)))
            stack.append(branches[0])
        elif n==5:
            stack.pop()
            assert stack[-1][-1][0] == 4
            stack[-1][-1][1][1].append([])
            stack.append(stack[-1][-1][1][1][-1])
        elif n==3:
            stack.pop()
        else:
            stack[-1].append((n,args))
    assert len(stack)==1
    return stack[0]


class Machine:
    def __init__(self,d):
        scripts=rows(d,'scripts.txt')
        self.scripts={S+i:blocks(modify(scripts,3+i*2)) for i in range(1668,int(scripts[1]))}
        self.strings={TAG+i:r.split('{!}',1)[1].replace('_',' ') for i,r in enumerate(
            rows(d,'quick_strings.txt')[1:]) if '{!}' in r}
        self.text={}
        self.slots={}
        self.reg={}
        self.down=set()
        self.events=[]
        self.boxes={}

    def execute(self,body,args=()):
        env={}
        def text(k):
            if k < TAG:
                return self.text.get(k,'')
            return re.sub(r'{s(\d+)}',lambda m:self.text[int(m[1])],self.strings[k])
        def run(seq):
            for code,a in seq:
                if code==4:
                    any(run(arm) for arm in a[1])
                    continue
                if code==6:
                    (i,lo,hi),arms=a
                    for env[i] in range(env.get(lo,lo),env.get(hi,hi)):
                        run(arms[0])
                    continue
                n=code & ~NEG
                v=[env.get(k,self.reg.get(k,k)) for k in a]
                dest=a[0] if a else None
                out=self.reg if dest is not None and dest>>56==1 else env
                if n==1:self.execute(self.scripts[v[0]],v[1:])
                elif n in (21,22):out[dest]=args[n-21]
                elif n in (30,31,32,33,70,71,540,2318):
                    if n==30:ok=v[0]>=v[1]
                    elif n==31:ok=v[0]==v[1]
                    elif n==32:ok=v[0]>v[1]
                    elif n==33:ok=v[1]<=v[0]<v[2]
                    elif n==540:ok=self.slots.get(tuple(v[:2]),0)==v[2]
                    elif n==2318:ok=not text(v[0])
                    else:ok=v[0] in self.down
                    if ok==bool(code&NEG):return False
                elif n==520:out[dest]=self.slots.get(tuple(v[1:]),0)
                elif n==500:self.slots[tuple(v[:2])]=v[2]
                elif n==2133:out[dest]=v[1]
                elif n==3035:out[dest]=100
                elif n==4229:self.text[dest]=self.boxes[v[1]]
                elif n in (75,2124):pass
                elif n in (726,727):out[dest]=self.mouse[n-726]
                elif n==2105:out[dest]+=v[1]
                elif n==2106:out[dest]-=v[1]
                elif n==2111:out[dest]=max(v)
                elif n==2120:out[dest]=v[1]+v[2]
                elif n==2121:out[dest]=v[1]-v[2]
                elif n==2319:self.text[dest]=''
                elif n==2320:self.text[dest]=text(v[1])
                elif n==4207:out[dest]=len(text(v[1]))
                elif n==4210:out[dest]=ord(text(v[1])[v[2]])
                elif n==4212:out[dest]=int(text(v[1])!=text(v[2]))
                elif n==4217:self.text[dest]=text(v[1]).strip()
                elif n==4220:self.text[dest]=text(v[1])[v[2]:v[2]+v[3]]
                elif n==920:self.boxes[v[0]]=text(v[1])
                elif n in (902,900,971,1106):self.events.append(n)
                else:raise ValueError((code,a))
            return True
        return run(body)

    def stroke(self,run,ch):
        if isinstance(ch,str):
            self.down={next(k for k,x in SCANS.items() if x==ch.lower())}
            if ch.isupper():self.down.add(42)
        else:self.down=set(ch)
        self.execute(run)
        self.down.clear()


def check(base):
    m=Machine(base)
    p=rows(base,'presentations.txt')
    for h in [FOLIO,SHOP]:
        idx=p.index(h)
        a,w,c=[blocks(modify(p,idx+j,True)) for j in (1,2,3)]
        query=57 if h==FOLIO else 70
        m.text[query]='old'
        m.slots.update({(STORE,FOCUS):1,(STORE,BOX):888,(STORE,LEN):0})
        for ch,want in zip(['g','n','d','P',[14],'P'],['[g]','후','훙','후예','훙','후예']):
            m.stroke(w,ch)
            assert m.boxes[888]==want,(ch,m.boxes[888],want)
            assert m.text[query]=='old'
        m.stroke(w,[28])
        assert m.text[query]=='후예' and m.events.count(900)==1
        if h==SHOP:assert m.slots[UIS,207]==1
        m.events.clear()
        m.stroke(w,'n')
        assert m.slots[STORE,LEN]==4
        m.slots[STORE,FOCUS]=1
        m.stroke(w,[34,49])
        assert m.slots[STORE,LEN]==4 and m.events==[1106]
        m.events.clear()
        for raw,want in [('rkqt','값'),('rkqtdl','값이'),('rkrtk','각사'),('rhk','과'),
                         ('ekfr','닭'),('gksrmf','한글'),('gn dP','후 예'),('Rk','까'),('1'*40,'1'*40)]:
            m.slots[STORE,LEN]=0
            for ch in raw:m.stroke(w,ch)
            assert m.text[31]==want,(raw,m.text[31])
        m.stroke(w,'2')
        assert m.slots[STORE,LEN]==40 and m.events==[1106]
        m.events.clear()
        m.stroke(w,[15])
        assert m.slots[STORE,FOCUS]==0
    table=glyphs()
    for i,ch in enumerate(table):
        if ch=='?':continue
        raw=FIRST[i//588]+MID[i//28%21]+LAST[i%28]
        for j,key in enumerate(raw):m.slots[STORE,KEYS+j]=VAL[key]
        m.slots[STORE,LEN]=len(raw)
        m.execute(m.scripts[S+1671])
        assert m.text[31]==ch,(ch,raw,m.text[31])
    print('2350 glyphs and both frame triggers OK')


if __name__=='__main__':
    assert __debug__
    check(ROOT22/sys.argv[1])
