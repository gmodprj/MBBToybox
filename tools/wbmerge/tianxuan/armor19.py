"""Interpret the isolated armor block with fixed rolls and real compiled item values."""
from battle19 import *
from catalog import emit
from collections import defaultdict
from itertools import permutations

def test(root,out):
    items=[s.split() for s in rows(root,'item_kinds1.txt') if s.strip().startswith('itm_')]
    mt=rows(root,'mission_templates.txt')
    co=parts(mt[657])[2]
    base=parts(rows(B,'mission_templates.txt')[656])[2]
    assert co[:10]+co[-14:]==base
    seq=co[10:-14]
    def run(equip,bone,rolls,victim=3589,attacker=0,gate=701,dep=0,power=0,amount=100):
        env=defaultdict(int,{L:4002,L+1:1,L+2:2,L+3:amount,L+4:bone,G+2918:dep})
        state={1:victim,2:attacker}
        removed=[]
        rng=list(rolls)
        stack=[]
        active=True
        chain=False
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
            a=[env[v] if v>>56 in (2,17) else v-T if v>>56==5 else v for v in args]
            dest=args[0]
            ok=True
            if n==540:ok=gate==701
            elif n==520:env[dest]=power
            elif n==31:ok=a[0]==a[1]
            elif n==32:ok=a[0]>a[1]
            elif n==30:ok=a[0]>=a[1]
            elif n==33:ok=a[1]<=a[0]<a[2]
            elif n in (1712,1704,1710,1788):pass
            elif n==1718:env[dest]=state[a[1]]
            elif n==1770:env[dest]=a[1]
            elif n==1570:env[dest]=2
            elif n==1700:env[dest]=2
            elif n==714:ok=False
            elif n==1804:env[dest]=equip.get(a[2],-1)
            elif n in (2703,2704):
                r=items[a[1]]
                env[dest]=int(r[10+2*int(r[3])+n-2703])
            elif n==1774:removed.append(a[1])
            elif n==2105:env[dest]+=a[1]
            elif n==2106:env[dest]-=a[1]
            elif n==2107:env[dest]*=a[1]
            elif n==2108:env[dest]=int(a[0]/a[1])
            elif n==2121:env[dest]=a[1]-a[2]
            elif n==2122:env[dest]=a[1]*a[2]
            elif n==2133:env[dest]=a[1]
            elif n==2135:env[dest]=rng.pop(0)
            else:raise AssertionError(n)
            if x&NEG:ok=not ok
            if x&(1<<30):chain=chain or ok
            else:active,chain=chain or ok,False
        assert not stack and not chain and env[L]==4002
        return env[L+3],removed,len(rolls)-len(rng)
    log=[]
    for mask in range(8):
        parts_on=[(i+4,item) for i,item in enumerate([3720,3869,3902]) if mask&(1<<i)]
        for order in permutations(parts_on):
            e=dict(order)
            head=run(e,9,[55,40,10])
            body=run(e,8,[19,40])
            assert head[0]==(0 if mask&1 else 100)
            assert body[0]==(100 if mask&2 else 300)
            assert run(e,9,[55,40,10],victim=1)==(100,[],0)
            assert run(e,9,[],gate=0)==run(e,9,[],dep=2)==(100,[],0)
            e.clear()
            assert run(e,8,[19,40])[0]==300
        log.append(dict(mask=mask,equipment=parts_on,head=head[0],body=body[0],after_clear=300))
    assert run({},9,[],victim=3590)[0]==0
    assert run({},7,[],victim=0,attacker=3589,power=20)[0]==80
    assert run({4:3720},9,[55,40,20,0],amount=300)[:2]==(120,[3720])
    emit(out/'armor.csv',log)
    print('8 combinations, order and removal, head/body, power, deployment and non-TX controls OK')
