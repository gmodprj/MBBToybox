"""T03/T07. Interpret only the visitor and first/repeat dialogue subset from the staged txt."""
import sys
from pathlib import Path
from collections import defaultdict
sys.path[:0]=[str(Path(__file__).resolve().parent),str(Path(__file__).resolve().parents[1])]
from wbfmt import parse_block
from world import G,L,DATA,SEEN,TOWN,VISITOR,modify
from protect import MOD,WORK
from catalog import Catalog,check,emit


def run(code,slots,town,seat,speaker=0,context=14,party=(0,0,0,0)):
    env={G+271:town,G+198:context,G+408:party[0]}
    calls=[]
    active=True
    stack=[]
    matched=False
    for op,a in code:
        if op==4:
            stack.append([active,active])
        elif op==5:
            stack[-1][1]=stack[-1][1] and not active
            active=stack[-1][1]
        elif op==3:
            active=stack.pop()[0]
        elif active:
            v=[env.get(x,0 if x>>56==17 else x) for x in a]
            if op==21:env[a[0]]=town
            elif op==22:env[a[0]]=seat
            elif op==2122:env[a[0]]=v[1]*v[2]
            elif op==1073741855:matched=matched or v[0]==v[1]
            elif op==31:
                active=matched or v[0]==v[1]
                matched=False
            elif op==33:active=v[1]<=v[0]<v[2]
            elif op==540:active=slots.get(tuple(v[:2]),0)==v[2]
            elif op==500:slots[tuple(v[:2])]=v[2]
            elif op==520:env[a[0]]=slots.get(tuple(v[1:]),0)
            elif op==2105:env[a[0]]+=v[1]
            elif op==2106:env[a[0]]-=v[1]
            elif op==2109:env[a[0]]%=v[1]
            elif op==2120:env[a[0]]=v[1]+v[2]
            elif op==2133:env[a[0]]=v[1]
            elif op==132:active=v[0]>0
            elif op in (1609,2204,1652):env[a[0]]=party[{1609:1,2204:2,1652:3}[op]]
            elif op==2335:pass
            elif op==2200:env[a[0]]=speaker
            elif op in (1263,2322):calls.append((op,*v))
            else:raise ValueError((op,a))
    check(not stack,'structure')
    return calls


def main(root=MOD):
    src=(root/'scripts.txt').read_text('utf8').splitlines()
    code=modify(src,src.index('tx_visitor -1')+1)
    dialogs=(root/'conversation.txt').read_text('utf8').splitlines()[2:4]
    tests=[]
    for row in dialogs:
        t=row.split()
        cond,i=parse_block(t,3)
        check(t[1:3]==['4095','0'] and t[i+1]=='2386','generic')
        result,j=parse_block(t,i+2)
        check(j+1==len(t) and [500,[SEEN,L,1]] in result,'conversation record')
        tests.append((cond,result))
    slots={}
    actors=[r for r in Catalog().map['troops'] if int(r['scene'])]
    wanted={r['target']:r for r in actors}
    found={}
    for t in range(22,40):
        for n in range(77):
            key=(DATA,20+t-22)
            before=slots.get(key,0)
            for city,seat in [(21,17),(40,18),(t,16),(t,25)]:
                check(run(code,slots,city,seat)==[] and slots.get(key,0)==before
                      and slots[DATA,VISITOR]==slots[DATA,TOWN]==0,(city,seat))
            seat=17+n%8
            calls=run(code,slots,t,seat)
            who=slots[DATA,VISITOR]
            check(calls==[(1263,seat,who)] and who in wanted and slots[DATA,TOWN]==t,(t,calls))
            check(who not in found,'duplicate')
            for repeat in [0,1]:
                hits=[]
                for idx,(cond,result) in enumerate(tests):
                    if run(cond,slots,t,seat,who)==[(2322,8,who)]:hits.append(idx)
                    for x,y,z in [(t,who-1,14),(t,who+1,14),(t+1,who,14),(t,who,2),(t,1,14)]:
                        check(not run(cond,slots,x,seat,y,z),'wrong speaker')
                check(hits==[repeat],(who,hits))
                prior=slots.copy()
                run(tests[repeat][1],slots,t,seat,who+1)
                run(tests[repeat][1],slots,t+1,seat,who)
                check(prior==slots,'wrong recipient')
                run(tests[repeat][1],slots,t,seat,who)
                check(slots=={**prior,(SEEN,who):1},'result scope')
            found[who]=dict(town=t,visit=n+1,seat=seat,target=who,ko=wanted[who]['ko'],test='T03 T07 순환·초면·재회 모의 일치')
            if not slots[key]:break
        else:raise ValueError('did not wrap')
    check(set(found)==set(wanted) and len(found)==76 and {4094,4095,4096}<=found.keys(),'coverage')
    if root==MOD:emit(WORK/'visitor-test.csv',list(found.values()))
    print('18 towns / 76 visitors / 152 speaker pairs OK, including 4094..4096')


if __name__=='__main__':main()
