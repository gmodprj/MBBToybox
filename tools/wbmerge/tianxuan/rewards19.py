"""Execute the compiled 1.9 campaign reward blocks, including empty local scopes."""
from battle19 import *
from collections import defaultdict, Counter

class Campaign:
    def __init__(self,code):
        self.rules=[parts(x)[1:] for x in code]
        self.slots=defaultdict(int)
        self.count=defaultdict(int)
        self.bag=[]
        self.rng=[]
        self.space=99
        self.day=0
    def execute(self,seq):
        env=defaultdict(int)
        active=True
        stack=[]
        for x,args in seq:
            n=x&0x3fffffff
            if n==4:
                stack.append((active,False))
                continue
            if n==5:
                parent,hit=stack[-1]
                stack[-1]=(parent,hit or active)
                active=parent and not (hit or active)
                continue
            if n==3:
                active=stack.pop()[0]
                continue
            if not active:continue
            a=[env[v] if v>>56==17 else v%(1<<56) if v>>56 in (4,8) else v for v in args]
            if n in [500,520,540]:
                assert DATA in a
                if n==500:
                    assert 300<=a[1]<=328
                    self.slots[a[1]]=a[2]
                elif n==520:env[args[0]]=self.slots[a[2]]
                else:active=self.slots[a[1]]==a[2]
            elif n==2302:env[args[0]]=self.count[a[1]]
            elif n==2167:env[args[0]]=self.space
            elif n==2133:env[args[0]]=a[1]
            elif n==2272:env[args[0]]=self.day
            elif n==2108:env[args[0]]//=a[1]
            elif n==2105:env[args[0]]+=a[1]
            elif n in (2135,2136):
                lo=a[1] if n==2136 else 0
                v=self.rng.pop(0) if self.rng else lo
                assert lo<=v<a[-1]
                env[args[0]]=v
            elif n in (30,31,32,33):
                active=(a[0]>=a[1] if n==30 else a[0]==a[1] if n==31 else a[0]>a[1] if n==32 else a[1]<=a[0]<a[2])
                if x&NEG:active=not active
            elif n==1530:
                assert a[0]==T and self.space>0
                self.bag.append(tuple(a[1:]))
                self.space-=1
            else:assert n==1106,n
        assert not stack
        return active
    def run(self,i):
        c,r=self.rules[i]
        if self.execute(c):self.execute(r)

def test(root):
    code=rows(root,'triggers.txt')[47:]
    assert len(code)==21
    with (WORK/'boss18-grants.csv').open(encoding='utf-8-sig') as f:
        ref=list(csv.DictReader(f))
    m=Campaign(code)
    m.run(0)
    for j in range(20):
        if j<19:m.count[371+j]=1
        wanted=[(int(r['target']),int(r['modifier'])) for r in ref if int(r['line'])==51+j]
        old=m.bag.copy()
        for space in (0,len(wanted)-1):
            m.space=space
            m.run(j+1)
            assert m.bag==old
        m.space=len(wanted)
        m.run(j+1)
        assert m.bag==old+wanted,(j,m.bag,wanted)
        m.space=20
        m.run(j+1)
        assert m.bag==old+wanted
    assert m.slots[301]==19 and m.slots[302]==1
    assert len(m.bag)==55 and len(set(i for i,_ in m.bag))==52
    for j in range(19):
        m.count[371+j]=2
        m.space=1
        before=m.bag.copy()
        m.run(j+1)
        assert before==m.bag
        m.space=2
        m.rng=[0,1,3065+800,3,3065+857]
        m.run(j+1)
        assert m.bag==before+[(3865,0),(3922,0)] and not m.rng
    assert m.slots[303]==20 and m.slots[304]==2*sum([15,10,15,18,10,10,13,8,8,5,5,5,5,5,2,3,7,10,10])
    for day,start,expected in [(14,20,20),(15,20,22),(900,65,67),(900,66,66)]:
        trial=Campaign(code)
        trial.run(0)
        trial.day=day
        trial.slots[303]=start
        trial.count[371]=1
        trial.run(1)
        trial.run(1)
        assert trial.slots[303]==expected and trial.slots[304]==15
    new=Campaign(code)
    new.count=m.count.copy()
    for j in range(21):new.run(j)
    assert not new.bag
    print('19 + completion / 55 awards / 52 ids / no duplicates or retroactive rewards')
def all_rolls(root):
    code=rows(root,'triggers.txt')[47:]
    m=Campaign(code)
    m.run(0)
    draws=0
    for j in range(19):
        m.count[371+j]=2
        for k,(a,b) in enumerate([(623,695),(724,804),(824,839),(843,858),(863,888),(900,991)]):
            for item in range(a,b):
                m.slots[310+j]=1
                m.slots[301]=19
                m.space=2
                m.bag=[]
                m.rng=[2,k,3065+item,k,3065+item]
                m.run(j+1)
                want=[] if item in (686,689,690,801,802,803) else [(3065+item,0)]*2
                assert not m.rng and m.bag==want and m.slots[310+j]==2,(j,k,item,m.bag)
                draws+=1
        m.slots[310+j]=1
        m.slots[301]=18
        m.space=1
        m.bag=[]
        m.rng=[3]
        m.run(j+1)
        assert not m.bag and not m.rng
    print('both draws, six classes, exclusions and no roll',draws)

def dependencies(out):
    from catalog import emit
    log=[]
    with zipfile.ZipFile(SOURCE,metadata_encoding='gb18030') as z:
        assert records(z,'scripts.txt')[874]=='troop_add_gold -1'
        for j,r in enumerate(records(z,'triggers.txt')[50:69]):
            _,co,ops=parts(r)
            hero,=[a[1]-T for n,a in ops if n==1610]
            gain,=[a[1] for n,a in ops if n==2105 and a[0]==G+1210]
            step=next((i for i,(n,a) in enumerate(ops) if n==520 and a[-1]==162),None)
            amt=ops[step+1][1][-1] if step is not None else 0
            assert (step is None or ops[step+1][0]==2105) and any(n==2122 and a[-1]==5000 for n,a in ops)
            assert any(n==1 and a[0]==(13<<56)+436 for n,a in ops)
            pos=next(i for i,(n,a) in enumerate(ops) if n==2122 and a[1]==G+1229)
            log.append(dict(line=j+51,template=371+j,hero=hero+3385,training=gain,
                       power='조건부 +2',excluded_slot162=amt,excluded_attributes=sum(n==1520 for n,a in ops),
                       excluded_gold_multiplier=5000,excluded_join='g1229*%s+%s'%(ops[pos][1][-1],ops[pos+1][1][-1])))
    emit(out/'reward-links.csv',log)

if __name__=='__main__':test(WORK/sys.argv[1])
