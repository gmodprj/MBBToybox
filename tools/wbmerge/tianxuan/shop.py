"""Extend only the reviewed UIS, PCTF and OSO call sites."""
import sys
from pathlib import Path
from itertools import groupby

HERE=Path(__file__).resolve().parent
sys.path[:0]=[str(HERE),str(HERE.parent)]
import phoenix_armor as ph
from catalog import Catalog, check
from probe import lines, write, WORK
from people import overlay

NEG=1<<31
OR=1<<30
LOCAL=17<<56
OLD=3065
LIMIT=4316


def blocked(c,column):
    # OSO stores both merchandise and wearable gear, including unsold equipment.
    columns=('UIS','PCTF') if column=='storage' else (column,)
    ids=[m['target'] for m in c.map['items'] if all(m[k]!='후보' for k in columns)]
    for _,group in groupby(enumerate(ids),lambda x:x[1]-x[0]):
        a=[v for _,v in group]
        yield a[0],a[-1]+1


def guards(c,column,var):
    return [[NEG|33,[var,lo,hi]] for lo,hi in blocked(c,column)]


def extend(c,k,ops):
    if k=='uis_match':
        check(ops[3]==[4,[]] and ops[4][0]==NEG|33,k)
        return ops[:4]+guards(c,'UIS',LOCAL)+ops[4:]
    if k=='uis_buy':
        check(ops[3]==[2106,[LOCAL,1]],k)
        return ops[:4]+[[NEG|30,[LOCAL,LIMIT]]]+guards(c,'UIS',LOCAL)+ops[4:]
    if k=='pctf_item_allowed':
        check(ops[-5]==[31,[LOCAL+3,0]],k)
        return ops[:-4]+guards(c,'PCTF',LOCAL)+ops[-4:]
    out=[]
    seen=[]
    for op,args in ops:
        if OLD in args:
            check(args[-1]==OLD and (op,args[0]-LOCAL,*args[1:-1])==ph.BOUNDS[k][len(seen)][:-1],k)
            args=[*args[:-1],LIMIT]
            seen.append(op)
            if k=='pctf_validate':
                check(out[-1]==[OR|31,[LOCAL+18,2835]],k)
                # PCTF stores the low word as item_id+1.
                out.extend([[OR|33,[LOCAL+18,lo+1,hi+1]] for lo,hi in blocked(c,'PCTF')])
        out.append([op,args])
        if k=='prepare_dummy_and_wardrobe_for_upgrade' and op==6 and args[-1]==LIMIT:
            out.extend(guards(c,'PCTF',args[0]))
        if k=='oso_ei_import' and op==33 and args[-1]==LIMIT:
            out.extend(guards(c,'storage',args[0]))
    check(seen==[x[0] for x in ph.BOUNDS[k]],k)
    return out


def patch(c,presentation=False):
    filename='presentations.txt' if presentation else 'scripts.txt'
    a=lines(filename)
    wanted={k for k in ph.BOUNDS if k.startswith('prsnt_')==presentation}
    if not presentation:wanted.update(['uis_match','uis_buy','pctf_item_allowed'])
    for j,l in enumerate(a):
        if not l.strip():continue
        key=l.split(None,1)[0]
        if key not in wanted:continue
        tok=a[j+1].split()
        ops,end=ph.parse_block(tok,int(presentation))
        check(end==len(tok),key)
        body=extend(c,key,ops)
        prefix=tok[0]+'  ' if presentation else ' '
        a[j+1]=prefix+' '.join(ph.block_tokens(body))+' '
        wanted.remove(key)
    check(not wanted,wanted)
    return a


def test(c):
    for col in ('UIS','PCTF'):
        ranges=list(blocked(c,col))
        wanted={m['target'] for m in c.map['items'] if m[col]=='후보'}
        found={i for i in range(OLD,LIMIT) if not any(lo<=i<hi for lo,hi in ranges)}
        check(wanted==found and {4095,4096}<=found and not {3065,4315}&found,col)
        print(col,len(found),min(found),max(found),len(ranges))
    for flag in (True,False):patch(c,flag)


if __name__=='__main__':
    test(Catalog())
