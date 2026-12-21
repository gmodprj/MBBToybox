"""T05. Repeat the reading checks below and at the cap in a separate unsaved copy."""
import sys
from pathlib import Path
sys.path[:0]=[str(Path(__file__).resolve().parent),str(Path(__file__).resolve().parents[1])]
from gear19 import *
root=WORK/'r19/reading'
directory=root/'engine/Modules'/TEST

def measure(append):
    tr=modify((src/'simple_triggers.txt').read_text('utf8').splitlines(),89,True)
    assert tr[0]==op(NEG|37) and tr[-8]==op(3) and tr[-3][0]==1120
    complete=append('complete',[op(4),*tr[1:-7],tr[-1],op(3)])
    body=[op(1540,L+1,T),setv(L+4,-1),setv(L+5,-1),op(6,L,10,L+1),op(1541,L+2,T,L),
          eq(L+2,-1),setv(L+5,L+4),setv(L+4,L),op(3),op(4),op(30,L+5,10)]
    for n,sk in enumerate(REWARDS):
        getter=lambda d:op(2170,d,sk,T) if sk is not None else op(2172,d,T,2)
        body.extend([getter(L+3),put(900+n,L+3)])
    # Temporary skill levels. Never import, save, export or return to play.
    body.extend([op(3708,T,2,30),op(1107,0)])
    for high in (0,1):
        for k in range(10,17):body.append(setv(L+k,0))
        for n,sk in enumerate(REWARDS):
            item=3146+n
            getter=lambda d:op(2170,d,sk,T) if sk is not None else op(2172,d,T,2)
            start=15 if high else 1
            if sk is not None:body.append(op(3707,T,sk,start))
            body.extend([getter(L+6),op(1543,T,L+4,item)])
            if n<7:
                body.extend([op(507,item,4,INT[n]),op(507,item,3,0),op(507,item,2,993),setv(G+289,item),
                             complete,getter(L+7),setv(G+289,item),complete,getter(L+8),
                             op(4),op(547,item,3,1),inc(L+10),eq(L+7,L+8),inc(L+11),op(3),
                             op(4),op(32,L+7,L+6),inc(L+12),op(3),op(1543,T,L+4,-1)])
            else:
                body.extend([getter(L+7),op(1543,T,L+5,item),getter(L+8),
                             op(1543,T,L+4,-1),getter(L+9),op(1543,T,L+5,-1),getter(L+17),
                             op(4),eq(L+6,start),inc(L+13),eq(L+7,L+8),eq(L+7,L+9),inc(L+14),
                             eq(L+6,L+17),inc(L+15),op(3),op(4),op(32,L+7,L+6),inc(L+16),op(3),
                             put(930+high*3+n-7,L+7)])
            body.extend([op(2106,L+7,L+6),put(940+high*10+n,L+7)])
        body.extend(put(910+10*high+k,L+10+k) for k in range(7))
    return body+[op(1107,1),op(3)]

def main():
    assert not sys.flags.optimize and directory.resolve()==directory
    files=['scripts.txt','presentations.txt','quick_strings.txt']
    manifest=load(src/'manifest.json')
    for f in files:
        p=directory/f
        assert p.resolve()==p and p.stat().st_nlink==1 and sha(p)==manifest[f]==sha(src/f)
    s,prs,q=[(src/f).read_text('utf8').splitlines() for f in files]
    def append(key,ops):
        i=int(s[1])
        assert len(s)==2+2*i and len(ops)<1800
        s.extend(['tx_reading_'+key+' -1',' '+block(ops)])
        s[1]=str(i+1)
        return call(i)
    j=s.index('tx_prepare -1')+1
    new=[put(899,1),append('levels',measure(append))]
    s[j]=' '+block(modify(s,j)+branch(test(899,0),*new))
    j=next(i for i,v in enumerate(prs) if v.startswith('prsnt_tx_folio '))+1
    a=modify(prs,j,True)
    for name,start,n,x,y in [('P',900,10,196,717),('REF',930,6,562,717),('LOW',910,7,196,698),
                             ('MAX',920,7,562,698),('DL',940,10,196,680),('DM',950,10,562,680)]:
        a.extend(read(REG+30+i,start+i) for i in range(n))
        label=name+' '+' '.join('{reg%d}'%(30+i) for i in range(n))
        key=TAG+int(q[0])
        q[0]=str(int(q[0])+1)
        q.append(f'qstr_tx_reading_{name.lower()} {{!}}'+label.replace(' ','_'))
        a.extend([op(910,REG+20,key,0),*size(770,770),*place(x,y),op(921,REG+20,0x301f13)])
    prs[j]=prs[j].split()[0]+'  '+block(a)
    for f,r in zip(files,[s,prs,q]):write(directory/f,r)
    save(root/'probe.json',{f:sha(directory/f) for f in files})
    print('ready',s[1])
if __name__=='__main__':main()
