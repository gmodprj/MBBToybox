"""1.8. Instrument only a fresh TX_Test_02 module. Never load an existing campaign."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from trial18 import RUN,source,t,TARGET
from protect import read,sha,save
from world import L,S,REG,T,P,DATA,G,modify,op,setv,block,eq,put,branch
from folio import TAG,size,place
from catalog import check
from probe import write

D=T+1209
STORE=T+3114
ROWS=[*range(3146,3190),4267,4293,4294,4295,100,3400,3910,4095,4096,4277]
def call(i,*args):return op(1,S+i,*args)
def slot(key):return op(540,DATA,key,0)
def cap(k,v):return put(710+k,v)
def show(k):return op(520,REG+33+k,DATA,710+k)

def warehouse():
    # Start on a newly created save (export) or a reload of that same save (import).
    # Neither branch is allowed to clear or replace an occupied slot.
    a=[op(4),slot(700),op((1<<30)|540,DATA,701,1),op(540,DATA,702,1),put(700,1),cap(10,-1),
       op(500,T,162,T+328),op(2173,L,T+328),op(1620,P+177,L),
       op(502,L,72,7),op(506,(7<<56)+67,11,6),setv(G+2008,2),
       call(942,0),cap(10,REG),eq(REG,0),eq(G+2197,0),eq(G+2269,0),
       op(1540,L,STORE),cap(11,L),op(30,L,11+len(ROWS)),setv(L+4,0),
       op(6,L+1,10,L),op(1541,L+2,STORE,L+1),op(30,L+2,0),op(2105,L+4,1),op(3),
       eq(L+4,0),call(1036,1,2,0),cap(12,REG),op(4),eq(REG,2),op(540,DATA,701,1)]
    for k,item in enumerate(ROWS,10):
        a.append(op(1543,STORE,k,item))
        if item==3910:a.append(op(1544,STORE,k,18))
        if item==3181:a.append(op(1534,STORE,k,37))
    a.extend([call(1035,1,2),cap(13,REG),op(5),eq(REG,0),op(540,DATA,702,1),
              op(520,L+1,STORE+1,113),cap(14,L+1),eq(L+1,len(ROWS)),
              op(1541,L+1,STORE,10),cap(15,L+1),op(1<<31|30,L+1,0),
              op(1543,STORE,10,101),call(1036,1,2,1),cap(16,REG),
              op(520,L+1,STORE+1,113),cap(17,L+1),cap(18,G+2197),
              op(1541,L+1,STORE,10),cap(19,L+1),setv(L+5,0)])
    for k,item in enumerate(ROWS,11):
        a.extend([op(4),op(1541,L+2,STORE,k),eq(L+2,item),
                  op(1542,L+2,STORE,k),eq(L+2,18 if item==3910 else 0)])
        if item==3181:a.extend([op(1537,L+2,STORE,k),cap(21,L+2),eq(L+2,37)])
        a.extend([op(2105,L+5,1),op(5),cap(23,item),op(3)])
    a.extend([cap(20,L+5),call(1036,1,2,1),cap(22,REG),op(3),op(3)])
    return a

def build():
    base=t.MOD
    check(not TARGET.exists() and base.resolve()==base and base.is_relative_to(RUN),'path')
    check(read(RUN/'original.json')==source,'copy')
    new=source.copy()
    files=['scripts.txt','presentations.txt','quick_strings.txt']
    for f in files:
        p=base/f
        check(p.resolve()==p and p.stat().st_nlink==1 and sha(p)==source[f],f)
    scripts,prs,qs=[(base/f).read_text('utf8').splitlines() for f in files]
    def idx(key):return scripts.index(key+' -1')+1
    for n,name in [(804,'pctf_initialize'),(853,'pctf_x_export'),(942,'oso_validate'),
                   (1035,'oso_ei_export'),(1036,'oso_ei_import')]:
        check(idx(name)==3+2*n,name)
    old=modify(scripts,idx('wse_game_saved'))
    check(len(old)==8 and old[4]==call(853,L) and old[5]==eq(REG,0),'unexpected save callback')
    before=[op(4),slot(701),put(701,1),cap(0,1)]
    for i,k in enumerate([14351,0,1,4445,14352],1):
        before.extend([op(520,L+2,D,k),cap(i,L+2)])
    before.extend([put(703,1),op(3)])
    after=[op(4),op(540,DATA,703,1),cap(6,REG),put(703,0),op(3)]
    scripts[idx('wse_game_saved')]=' '+block(before+old+after)
    j=idx('wse_savegame_loaded')
    scripts[j]=' '+block(modify(scripts,j)+[put(702,1),cap(24,1)])
    j=idx('tx_prepare')
    # Test the initialized control after the normal first callback. File 0 is
    # the private test profile's default tree. Do not rerun after a reload.
    probe=[op(4),slot(700),slot(702),op(540,DATA,701,1),op(540,DATA,716,0),
           op(540,D,0,0),call(804),op(520,L+2,D,0),cap(7,L+2),
           op(520,L+2,D,1),cap(8,L+2),call(853,0),cap(9,REG),op(3)]
    scripts[j]=' '+block(modify(scripts,j)+probe+warehouse()+[show(k) for k in range(25)])
    j=next(i for i,x in enumerate(prs) if x.startswith('prsnt_tx_folio '))+1
    a=modify(prs,j,True)+[show(k) for k in range(25)]
    for n,nums in enumerate([list(range(10)),list(range(10,25))]):
        label=('PCTF' if not n else 'OSO')+' '+' '.join('{reg%d}'%(33+i) for i in nums)
        key=TAG+int(qs[0])
        qs[0]=str(int(qs[0])+1)
        qs.append(f'qstr_tx18_{n} {{!}}'+label.replace(' ','_'))
        a.extend([op(910,REG+20,key,0),*size(665,665),*place(215,707-n*15),op(921,REG+20,0x301f13)])
    prs[j]=prs[j].split()[0]+'  '+block(a)
    for f,rows in zip(files,[scripts,prs,qs]):
        write(base/f,rows)
        new[f]=sha(base/f)
    save(RUN/'expected.json',new)
    save(RUN/'ready.json',new)
    print('private fixture',len(ROWS))

if __name__=='__main__':build()
