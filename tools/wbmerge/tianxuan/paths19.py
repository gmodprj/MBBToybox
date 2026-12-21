"""Audit original references and run compiled cycle timing with a simulated dispatch."""
from battle19 import *
from catalog import emit
from world import ON,INTERVAL,INIT,DAYS,COUNT,HOURS,CURSOR
from collections import defaultdict
from ast import literal_eval
from itertools import product

def paths(out):
    rows=list(csv.DictReader((WORK/'proof/troops.csv').open(encoding='utf-8-sig')))
    refs=defaultdict(list)
    for r in csv.DictReader((WORK/'people-references.csv').open(encoding='utf-8-sig')):
        for j in literal_eval(r['troops']):
            refs[j].append(r['table']+'#'+r['line']+' '+r['owner'])
    groups=['병종/용병','동적 영웅/귀족/영주/가신장/동료/왕위 요구자','현승·촌장/상인·주점/장인/주점/주민/몸값 중개','사건 인물/시작 사건/사건·보스']
    log=[]
    for r in rows:
        if r['route_basis'] not in ('원본 틀 배정 없음','순환 제외 틀에만 배정'):continue
        j=int(r['source'])
        i=next((i for i,g in enumerate(groups) if r['role'] in g.split('/')),4)
        log.append(dict(source=j,target=r['target'],name=r['ko'],role=r['role'],category=i,
                        status=r['route_basis'],templates=r['templates'],sites=refs[j],
                        result='승인 출현 경로 밖. 원본 직접 참조 있음' if refs[j] else '승인 출현 경로 밖. 동적 호출 미확인'))
    assert [sum(r['category']==i for r in log) for i in range(5)]==[58,473,259,28,276]
    print('unreachable',len(log),Counter((r['status'],bool(r['sites'])) for r in log))
    emit(out/'outside.csv',log)

def cycle(root,out):
    s=rows(root,'scripts.txt')
    def code(name):return modify(s,s.index(name+' -1')+1)
    def sid(name):return (13<<56)+(s.index(name+' -1')-2)//2
    config=code('tx_config')
    script=code('tx_cycle')
    assert script[0]==op(1,sid('tx_config'))
    assert script[1:10]==[setv(REG,0),op(4),eq(ON,1),op(32,INTERVAL,0),take(L,DAYS),op(32,L,0),take(L+1,COUNT),op(32,L+1,0),take(L+2,HOURS)]
    assert script[10:17]==[op(2105,L+2,1),put(HOURS,L+2),op(2107,L,24),op(30,L+2,L),put(HOURS,0),take(L+3,CURSOR),setv(L+4,0)]
    assert script[17:]==[op(6,L+5,0,49),op(NEG|30,L+4,L+1),op(1,sid('tx_spawn'),L+3),op(2105,L+4,REG),op(2105,L+3,1),op(2109,L+3,49),op(3),put(CURSOR,L+3),setv(REG,L+4),op(3)]
    assert config==[op(4),op(540,DATA,INIT,0),put(INIT,1),put(DAYS,INTERVAL),put(COUNT,1),op(3)]
    def invoke(on,interval,days,count,hours,cursor,busy):
        slots={DAYS:days,COUNT:count,HOURS:hours,CURSOR:cursor}
        env={ON:on,INTERVAL:interval}
        spawned=[]
        def run(seq):
            for n,a in seq:
                v=[env.get(x,0) if x>>56 in (1,2,17) else x for x in a]
                if n==31 and v[0]!=v[1] or n==32 and v[0]<=v[1] or n==30 and v[0]<v[1]:return
                if n==NEG|30 and v[0]>=v[1]:return
                if n==2133:env[a[0]]=v[1]
                if n==500:slots[a[1]]=v[2]
                if n==520:env[a[0]]=slots[a[2]]
                if n==2105:env[a[0]]+=v[1]
                if n==2107:env[a[0]]*=v[1]
                if n==2109:env[a[0]]%=v[1]
                if n==1:
                    env[REG]=int(v[1] not in busy)
                    if env[REG]:spawned.append(v[1])
        run(script[1:17])
        if L+4 in env:
            for _ in range(49):run(script[18:23])
            run(script[24:])
        return slots[HOURS],slots[CURSOR],spawned
    log=[]
    for on,interval,days,count,at in product((0,1),(0,7),(0,1,7,100),(0,1,2,19),(0,1)):
        start=max(0,days*24-2+at)
        h,p,batch=invoke(on,interval,days,count,start,48,{48,1})
        enabled=bool(on and interval and days and count)
        expected=[0,*range(2,count+1)] if enabled and at else []
        assert h==(0 if expected else start+int(enabled)) and batch==expected
        assert p==(expected[-1]+1 if expected else 48)
        log.append(dict(on=on,interval=interval,days=days,count=count,start=start,end=h,cursor=p,spawned=batch))
    assert invoke(1,7,1,19,23,48,set(range(49)))==(0,48,[])
    print('hourly clock',len(log),'plus all busy')
    emit(out/'clock.csv',log)
