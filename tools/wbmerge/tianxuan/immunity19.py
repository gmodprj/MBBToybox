"""Run the separate immunity/assassination trigger with donor boundaries."""
from battle19 import *
from collections import defaultdict

def test(root):
    _,co,seq=parts(rows(root,'mission_templates.txt')[705])
    assert co==[op(540,DATA,200,701)]
    def run(victim,attacker,kind=8,rider=None,roll=0):
        env=defaultdict(int)
        troops={10:victim,11:attacker,12:rider}
        stack=[]
        active=True
        chain=False
        result=hp=None
        for x,args in seq:
            n=x&0x3fffffff
            if n==4:
                stack.append((active,False))
                continue
            if n==5:
                parent,hit=stack[-1]
                stack[-1]=parent,hit or active
                active=parent and not (hit or active)
                continue
            if n==3:
                active=stack.pop()[0]
                continue
            if not active:continue
            a=[env[k] if k>>56==17 else k-T if k>>56==5 else k for k in args]
            d=args[0]
            ok=True
            if n==2071:env[d]=10
            elif n==2072:env[d]=11
            elif n==1712:ok=a[0] in troops
            elif n==1704:ok=troops[a[0]] is not None
            elif n==1715:env[d]=12 if rider is not None else -1
            elif n==1718:env[d]=troops[a[1]]
            elif n==30:ok=a[0]>=a[1]
            elif n==31:ok=a[0]==a[1]
            elif n==32:ok=a[0]>a[1]
            elif n==33:ok=a[1]<=a[0]<a[2]
            elif n==545:ok=False  # cached maximum already present
            elif n==1726:env[d]=1 if kind else -1
            elif n==1570:env[d]=kind
            elif n==2136:
                assert a[1:] == [0,100]
                env[d]=roll
            elif n==2075:result=a[0]
            elif n==1721:
                assert a==[10,0,1]
                hp=0
            else:assert n==1106,n
            if x&NEG:ok=not ok
            if x&(1<<30):chain=chain or ok
            else:active,chain=ok or chain,False
        assert not stack and not chain
        return result,hp
    for boss in (3596,3608):
        for k in (0,2,8,9,16,17):
            assert run(boss,1,k)==(0 if k in (8,9,16,17) else None,None)
            assert run(None,1,k,boss)==(0,None)
            assert run(None,1,k,boss-1)==(None,None)
    assert run(1,3605,roll=29)==(None,0)
    assert run(1,3605,roll=30)==(None,None)
    assert run(1,3606,roll=29)==(None,None)
    print('mounted and ranged immunity, Jing Ke 29/30 OK')
