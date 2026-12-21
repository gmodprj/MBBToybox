"""Run compiled candidate branches in memory without writing a game profile."""
from patch19 import *
import visit_test as v
from shared_test import core, C, tagged
from world import TOWN,VISITOR,routes,Catalog
from copy import deepcopy

def callback_test(root,old=False):
    s=rows(root,'scripts.txt')
    cb=modify(s,s.index('wse_game_saved -1')+1)
    def call(m,expected=0,fail=False):
        m.msgs.clear()
        exports=[]
        run=m.run
        def observe(name,*args):
            if name=='pctf_x_export':
                exports.append(args)
                if fail:
                    m.put(tagged('reg',0),0,{})
                    return
            return run(name,*args)
        m.run=observe
        standard=C.saved_ops(m.o,tagged('trp',core.DATA),m.sid,m.q)
        ins=[]
        for n,a in cb:
            if n==1:
                assert a==[(13<<56)+((s.index('pctf_x_export -1')-2)//2),L]
                ins.append(standard[4])
            elif n==1106:
                assert a==modify(rows(OLD,'scripts.txt'),s.index('wse_game_saved -1')+1)[6][1]
                ins.append(standard[6])
            elif n==540:
                ins.extend([(520,L+1,*a[:2]),(31,L+1,a[2])])
            else:ins.append((n,*a))
        try:m.block(ins,0,len(ins),{},[])
        finally:m.run=run
        assert exports==[(m.slot(C.X_FILE),)]*expected,exports
        return list(m.msgs)
    files={}
    m=core.VM(files)
    assert call(m,int(old))==(['e_list'] if old else []) and not files
    if old:return
    m.run('pctf_initialize')
    assert not call(m,1) and 'pctfshared' in files
    before=deepcopy(files)
    assert call(m,1,True)==['e_list'] and files==before
    for k,value in [(0,1),(1,4),(14350,0),(4445,1)]:
        prior=m.slot(k)
        m.slots[k]=value
        assert call(m,int(k==4445))==['e_list'] and before==files,k
        m.slots[k]=prior
    m.slots[C.X_OFF]=1
    assert call(m)==[] and before==files
    fresh=core.VM(files)
    assert call(fresh)==[] and before==files
    fresh.run('wse_savegame_loaded')
    assert 'x_auto_loaded' in fresh.msgs and not call(fresh,1)
    print('PCTF fresh, valid, mismatched, pending, editing, disabled, existing OK')

def dialogs(root,old=False):
    d=rows(root,'conversation.txt')
    pairs=[]
    for row in d[2:6]:
        a=row.split()
        co,i=parse_block(a,3)
        result,j=parse_block(a,i+2)
        assert j==len(a)-1
        pairs.append((co,result))
    slots={(DATA,VISITOR):4095,(DATA,TOWN):22}
    v.run(pairs[0][1],slots,22,17,4095)
    if old:
        assert slots[SEEN,0]==1 and (SEEN,4095) not in slots
        print('p5e reproduced blank save warning + 4095 -> slot 0')
        return
    assert slots[SEEN,4095]==1 and (SEEN,0) not in slots
    v.main(root)
    c=Catalog()
    for p in routes(c):
        row=c.map['party_templates'][p['template']]
        lead=3385+(p['heroes'] or [row['units'][0][0]])[0]
        party=(100,312+p['template'],76+p['faction'],lead)
        slots={(SEEN,0):7}
        for repeat in (0,1):
            for j,(co,res) in enumerate(pairs[2:]):
                assert bool(v.run(co,slots,22,0,lead,2,party))==(repeat==j)
            for wrong in [(0,*party[1:]),(100,100,90,lead),(100,party[1],1,lead),(100,party[1],83 if party[2]>104 else 110,lead),(100,*party[1:3],lead+1)]:
                before=slots.copy()
                v.run(pairs[2+repeat][1],slots,22,0,lead,2,wrong)
                assert before==slots
            v.run(pairs[2+repeat][1],slots,22,0,lead,2,party)
            assert slots=={(SEEN,0):7,(SEEN,lead):1}
    print('49 patrol contexts, separate locals, invalid and repeat OK')
if __name__=='__main__':
    root=WORK/sys.argv[1]
    callback_test(root,root==OLD)
    dialogs(root,root==OLD)
