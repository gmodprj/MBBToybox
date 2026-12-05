import sys,os,re
sys.path.insert(0,r"E:\Toybox's\MBB Toybox\tools\wbmerge")
import sigs
from symdecode import Decoder
from wbfmt import *
src=sys.argv[1]; out=sys.argv[2]; os.makedirs(out,exist_ok=True)
D=Decoder(src)
names={}
for l in open(os.path.join(sigs.HERE if hasattr(sigs,'HERE') else r"E:\Toybox's\MBB Toybox\tools\wbmerge",'third_party/wreck/header_operations.py'),encoding='utf8',errors='replace'):
    m=re.match(r'^(\w+)\s*=\s*(0x[0-9a-fA-F]+|\d+)\b',l)
    if m: names.setdefault(int(m[2],0),m[1])
TN={'reg':'reg'}
def fo(o):
    c,a=o; neg='';orr=''
    if c&0x80000000: neg='!';
    if c&0x40000000: orr='or:'
    b=c&0x3fffffff
    r=[]
    for x in a:
        if isinstance(x,tuple): r.append(x[-1] if x[0]!='#u' else x[1]+'_'+x[2] if not str(x[2]).startswith(x[1]) else x[2]); r[-1]=(x[0]+':' if x[0] not in('#u',) else '')+str(r[-1])
        else:
            t=x>>56 if x>0 else 0
            if t==1:r.append(f'reg{x&(2**56-1)}')
            elif t==17:r.append(f'L{x&(2**56-1)}')
            elif t: r.append(f'<{t}:{x&(2**56-1)}>')
            else:r.append(str(x))
    return orr+neg+names.get(b,str(b))+' '+', '.join(r)
def blk(ops):
    L=[];ind=1
    for o in ops:
        b=o[0]&0x3fffffff
        if b in(3,5): ind-=1
        L.append('  '*max(ind,1)+fo(o))
        if b in(4,5,6,7,11,12,15): ind+=1
        
    return '\n'.join(L)
w=lambda f,s:open(os.path.join(out,f),'w',encoding='utf8').write(s)
w('scripts.t','\n\n'.join('SCRIPT '+k+'\n'+blk(v) for k,v in D.scripts().items()))
# simple triggers
for fn,h in(('simple_triggers.txt',1),('triggers.txt',3)):
    L=read_lines(os.path.join(src,fn)); R=[];i=0
    for ln in L[2:]:
        t=ln.split()
        if not t: continue
        if h==1:
            o,_=parse_block(t,1); R.append(f'TRIG {i} interval {t[0]}\n'+blk(D.ops(o)))
        else:
            c,j=parse_block(t,3); o,_=parse_block(t,j); R.append(f'TRIG {i} {t[:3]}\n'+blk(D.ops(c))+'\n ->\n'+blk(D.ops(o)))
        i+=1
    w(fn[:-4]+'.t','\n\n'.join(R))
R=[]
for k,v in D.conversation().items():
    R.append(f'DLG {k} spk={v[0]} {v[1]} -> {v[4]}\n'+blk(v[2])+f'\n TEXT {v[3]}\n'+blk(v[5]))
w('dlg.t','\n\n'.join(R))
for k,v in D.N.items(): w('n_'+k+'.t','\n'.join(f'{i} {x}' for i,x in enumerate(v)))
