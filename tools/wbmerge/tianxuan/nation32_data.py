"""Compile approved 3.0 and 3.1 rosters. All numbers refer to P6, never renumber P6 tables."""
import re, csv,sys
from types import SimpleNamespace
from nation32_base import ROOT,WORK
sys.path.insert(0,str(ROOT/'tools/wbmerge'))
import dfes_data as D,nfr_data as NF
from wbfmt import read_lines
def approved(pattern):
    s=next((ROOT/'docs/tianxuan').glob('*19세력*'+pattern+'*계획*.md')).read_text('utf8')
    assert '승인 완료' in s or '3.0 승인' in s
    return {int(line.split('|')[1]):[v.strip() for v in line.split('|')[2:-1]]
            for line in s.splitlines() if re.match(r'^\| (1[3-9]|2[0-9]|3[01]) \|',line)}
def roster(src,N):
    countries=approved('국가화')
    grades=approved('지위와')
    troops=read_lines(src/'troops.txt')
    pts=read_lines(src/'party_templates.txt')
    assert len(N['trp'])==4695 and len(N['pt'])==425
    tr=N['trp']
    more=[];templates=[]
    def clone(name,label,model,fac,hero,delta=0):
        assert name not in tr
        j=tr.index(model)
        t=2+7*j
        row=troops[t:t+6].copy()
        h=row[0].split()
        assert h[0]==model
        h[0]=name
        from wbfmt import _PROTECT
        h[1]=h[2]=label.replace(' ','_').encode().decode('latin1').translate(_PROTECT)
        h[4]=str((int(h[4])&~0x8090)|(16 if hero else 0))
        h[7:10]=[str(fac),'0','0']
        row[0]=' '.join(h)
        a=row[2].split()
        a[-1]=str(int(a[-1])+delta)
        row[2]='  '+' '.join(a)
        more.extend(['',*row]);tr.append(name)
        return name
    def template(name,fac,units):
        assert name not in N['pt'] and 0<len(units)<=6
        N['pt'].append(name)
        templates.append(f'{name} {{!}}{name[3:]} 0 0 {fac} 0 '+' '.join(f'{tr.index(t)} {a} {b} 0' for t,a,b in units)+' -1'*(6-len(units))+' ')
        return name
    def tx(i):return f'trp_tx_{int(i):04d}'
    models={13:[(160,-8),(161,-4)],20:[(65,-16),(65,-7)],21:[(98,-10)],22:[(188,-9),(187,6)],25:[(197,-9),(198,6)]}
    nations=[]
    for k in range(13,32):
        name,pair,leaders,patrol,_=countries[k]
        ident,title,area,*tiers=grades[k]
        f=int(ident)
        assert title==name and int(pair.split('→')[1])==f and len(tiers)==4
        key=f'tx{k}'
        def unit(t,i):
            if t.isdecimal():return tx(t)
            model,delta=models[k].pop(0)
            return clone(f'trp_{key}_unit{i}',t.rstrip('+'),tx(model),f,False,delta)
        tt=[[unit(t,i) for t in group.split(',')] for i,group in enumerate(tiers)]
        heroes=[];vas=[];pool=[]
        for i,h in enumerate(leaders.split(' / ')):
            m=re.search(r'(\d+)$',h)
            troop=tx(m[1]) if m else clone(f'trp_{key}_chief{i}',h.rstrip('+'),next(x for x in reversed(tt[3]+tt[2]+tt[1]) if x.startswith('trp_tx_')),f,True)
            # Unique template per seat keeps capture, death and co-leaders independent.
            pt=template(f'pt_{key}_chief{i}',f,[(troop,1,1),(tt[0][0],40,70),(tt[1][0],30,55),(tt[2][0],20,40),(tt[3][0],10,20)])
            heroes.append((troop,pt))
        if k<26:
            for i,job in enumerate(('선봉장','수비장','좌군장','우군장')):
                vas.append(clone(f'trp_{key}_v{i}',name+' '+job,next(x for x in tt[2]+tt[1] if x.startswith('trp_tx_')),f,True))
        else:
            first=306+(k-26)*20
            vas=list(map(tx,range(first,first+4)))
            pool=list(map(tx,range(first+4,first+18)))
        tiers=[tt[i][0][4:] for i in [0,1,1,2,3]]
        n=dict(key=key,fac=N['fac'][f],heroes=heroes,tiers=tiers,elite=tiers[-2:])
        for c,st in D.reinf_stacks(n).items():template(f'pt_dfes_{key}_{c}',1,st)
        NF.TIERS[key]=tt
        NF.KEYS.append(key)
        nations.append(SimpleNamespace(k=k,f=f,name=name,vas=vas,pool=pool,n=n,tiers=tt,heroes=heroes))
    for z in nations:
        for kind in NF.PT_KIND:
            members=NF.template_troops(z.k,kind)
            template(f'pt_nfr_tx{z.k}_{kind}',1,[(t,a,b) for t,(a,b) in zip(members,NF.stack_size(kind,len(members)))])
    assert len(tr)==4775 and len(templates)==228
    for s in ('rel','ext','state','dpl'):
        clone('trp_tx32_'+s,'TX32_'+s,'trp_nfr_store',0,False)
    assert len({t for z in nations for t,p in z.heroes})==57
    assert len({t for z in nations for t in z.vas+z.pool})==160
    troops[1]=str(len(tr));pts[1]=str(len(N['pt']))
    troops=troops[:2+7*4695-1]+more+['','']
    pts=pts[:max(i for i,v in enumerate(pts) if v.strip())+1]+templates+['']
    NF.N=32
    NF.KEY={n:i for i,n in enumerate(NF.KEYS)}
    assert not NF.check(set(tr),troops),NF.check(set(tr),troops)
    return nations,troops,pts
