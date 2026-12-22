"""Extend only already guarded DFES/DPL ranges. Keep every other P6 interval intact."""
from nation32 import *
import omcs_ranges as RG
from dfes_ranges import op,OPC,FAC,TRP,NEG,OR,op_name
from collections import Counter

def convert(m):
    counts=Counter()
    ext=TRP|m.N['trp'].index(E)
    # Some callers test -1 for an unknown parent. Range comparisons are safe for that sentinel.
    spans=[]
    for idx in sorted(m.N['trp'].index(t) for t in m.lords):
        if spans and spans[-1][1]==idx:spans[-1][1]+=1
        else:spans.append([idx,idx+1])
    def rewrite(o):
        changes={}
        after={}
        def bump(i):
            a,b=o[i]
            changes[i]=[a,b[:-1]+[b[-1]+217]]
        for i,(code,args) in enumerate(o):
            typ=op_name(code)
            if typ=='is_between' and args[1:]==[FAC|25,FAC|44]:
                x=args[0]
                if any(t[1]==[x,300,1] for t in o[max(0,i-8):i+9]):
                    changes[i]=[code,[x,FAC|25,FAC|111]]
                    counts['realm']+=1
            if typ=='is_between' and args[1:]==[TRP|3243,TRP|3383] and not code&NEG:
                changes[i]=[code|OR,args]
                after[i]=[[code|OR,[args[0],TRP|lo,TRP|hi]] for lo,hi in spans]
                after[i][-1][0]=code
                counts['role']+=1
            if typ not in ('try_for_range','try_for_range_backwards'):continue
            x,b,e=args
            if b in (FAC|14,FAC|15) and e==FAC|39 and o[i+6:i+7]==[op('faction_slot_eq',x,300,1)]:
                changes[i]=[code,[x,b,FAC|106]]
                counts['fac_loop']+=1
            if o[i+8:i+9]!=[op('ge',x,TRP|3241)] or o[i+6]!=op('val_add',x,5):continue
            j=i+9
            if o[j]==op('val_sub',x,2941):
                assert o[j+3]==op('val_add',x,2924)
                j+=4
            else:assert o[j]==op('val_add',x,2)
            if e>>56==17:
                k=next(k for k in range(i-1,-1,-1) if o[k][1][:1]==[e] and op_name(o[k][0]) in ('store_add','assign'))
                bump(k)
            else:bump(i)
            after[j]=[op('try_begin'),op('ge',x,TRP|3383),op('val_sub',x,2883),op('troop_get_slot',x,ext,x),op('end_try')]
            counts['lord_loop']+=1
        if changes:return flatten([changes.get(i,v),*after.get(i,[])] for i,v in enumerate(o))
    cache={'scripts':m.s,'presentations':m.pr,**m.out}
    for f,j,n,kind,opt in RG.lines_of(BASE):
        if f not in cache:cache[f]=read_lines(BASE/(f+'.txt'))
        if n in m.b:continue
        line=cache[f][j]
        if not any(x in line for x in [str(FAC|44),str(FAC|39),str(TRP|3241),str(TRP|3383)]):continue
        t=line.split();edited=False
        for l,r in reversed(RG.spans(kind,t,opt)):
            p=rewrite(parse_block(t,l)[0])
            if p:
                t[l:r]=block_tokens(p)
                edited=True
        if edited:
            cache[f][j]=line[:len(line)-len(line.lstrip())]+' '.join(t)+(' ' if line.endswith(' ') else '')
            m.out[f]=cache[f]
    print(dict(counts))
    save(W/'ranges.json',dict(counts))

def codex(m):
    # Country detail flyout. 49 source records, exactly 19 are registered.
    n='tx_sheet_0'
    a=m.decode(m.s[3+2*m.N['script'].index(n)])
    idx=[i for i,x in enumerate(a) if x=='create_text_overlay reg20 qstr_txc_15181 0']
    assert len(idx)==49
    m.q('tx32_facstatus','{s67} · 지위와 모집')
    for z in reversed(m.z):
        j=idx[z.f-76]
        a[j:j+1]=[f'troop_get_slot :l68 trp_tx32_state {109+64*z.k}',*tri(*[[f'eq :l68 {v}',f'str_store_string 67 qstr_dfes_st_{v}'] for v in range(5)]),'create_text_overlay reg20 qstr_tx32_facstatus 0']
    m.b[n]=a
