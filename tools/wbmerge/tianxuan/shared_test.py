"""T13/14. In-memory PCTF export and import. No reads or writes to game profiles."""
import csv
from pathlib import Path
import sys
from collections import defaultdict

here=Path(__file__).resolve().parent
sys.path[:0]=[str(here),str(here.parents[1]/'pctf')]
import test_core as core
from test_core import C, tagged
from catalog import check, WORK, emit
from shop import LIMIT, LOCAL, OR
from world import modify


def callback(vm):
    vm.msgs.clear()
    body=C.saved_ops(vm.o,tagged('trp',core.DATA),vm.sid,vm.q)
    vm.block(body,0,len(body),{},[])


def main():
    core.ITEMS=LIMIT
    with (WORK/'trade-test.csv').open(encoding='utf-8-sig') as f:
        rows=list(csv.DictReader(f))
    # The core VM does not implement this_or_next. Check the merged guard separately.
    s=(WORK/'p5e/scripts.txt').read_text('utf8').splitlines()
    ops=modify(s,s.index('pctf_validate -1')+1)
    spans=[a[1:] for n,a in ops if n==(OR|33) and a[0]==LOCAL+18]
    check(spans and [32,[LOCAL+18,LIMIT]] in ops,'limit')
    slots=defaultdict(list)
    for r in rows:
        i,kind=int(r['item']),int(r['kind'])
        ok=not any(lo<=i+1<hi for lo,hi in spans)
        check(ok==bool(int(r['pctf'])),i)
        if not ok:continue
        core.ITEM_TYPES[i]=kind
        slot=0 if kind in C.WEAPON_TYPES else next(k for k,t in C.ARMOR_SLOT_TYPE.items() if t==kind)
        slots[slot].append(i)
    files={}
    a=core.VM(files)
    callback(a)
    check(a.msgs==['e_list'] and not files,'uninitialized')
    a.run('pctf_initialize')
    callback(a)
    check(not a.msgs and 'pctfshared' in files,'initialized')
    a.slots[C.X_OFF]=1
    files.clear()
    callback(a)
    check(not a.msgs and not files,'sync off')
    print('callbacks uninitialized/initialized/off OK',flush=True)
    results=[]
    for batch in range((max(map(len,slots.values()))+C.POOL-1)//C.POOL):
        files={}
        a=core.VM(files)
        a.run('pctf_initialize')
        expected=[]
        for k,ids in slots.items():
            for p,i in enumerate(ids[batch*C.POOL:(batch+1)*C.POOL]):
                base=C.PROFILE_BASE+p*C.PROFILE_STRIDE
                a.slots[base+C.F_EQUIP_SET]=1
                index=base+C.F_EQUIP+k
                a.slots[index]=i+1
                expected.append((p,k,index,i))
        callback(a)
        check(not a.msgs and 'pctfshared' in files,('export',batch,a.msgs))
        b=core.VM(files)
        b.run('wse_savegame_loaded')
        check('x_auto_loaded' in b.msgs and b.slot(C.S_STATE)==C.STATE_VALID,'import')
        for p,k,index,i in expected:
            value=files['pctfshared']['i'+str(index)]
            check(value==i+1==b.slot(index) and b.gear[core.POOL+p,k]==i,(i,index))
            results.append(dict(item=i,slot=k,batch=batch,pool=p,index=index,stored=value,
                                restored=b.gear[core.POOL+p,k],test='T14 공방 모의'))
    ids={r['item'] for r in results}
    check(len(results)==len(ids)==1062 and {4095,4096,4277}<=ids,'coverage')
    emit(WORK/'shared-test.csv',sorted(results,key=lambda r:r['item']))
    print('T14',len(results),min(ids),max(ids),'batches',batch+1)


if __name__=='__main__':main()
