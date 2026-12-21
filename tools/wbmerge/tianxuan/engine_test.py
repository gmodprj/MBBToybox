"""T04/07/12/14. Temporary readback on entering the trial folio. Never ship."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from folio import Folio, Catalog, REG, S, L, op, eq, setv, check, WORK, overlay


class Readback(Folio):
    def index(self):
        super().index()
        helper=(5<<56)+4
        for i,name in [(925,'uis_match'),(817,'pctf_item_allowed')]:
            check(self.scripts[2+2*i].split()[0]==name,name)
        test=[setv(REG+n,0) for n in range(41,48)]
        for n,key in enumerate([200,203,229]):
            test.extend([op(520,L+n,helper,key),op(500,helper,key,0)])
        for j in range(0,len(self.records),45):
            body=[]
            for i,(kind,r,_,_) in enumerate(self.records[j:j+45],j):
                t=r['target']
                body.extend([op(1,self.script_ids['name'],i),op(2320,9,self.q(r['ko'])),
                             op(4),op(4200,8,9),op(2105,REG+41,1),op(5),setv(REG+45,t),op(3)])
                if kind in (2,3):
                    body.extend([op(2173,L,t),op(4),eq(L,76+r['faction']),op(2105,REG+46,1),op(3)])
                if kind!=4:continue
                body.extend([op(1570,L,t),op(4),eq(L,r['kind']),op(2105,REG+42,1),op(3)])
                for fn,column,param,n in [(925,'UIS',0,43),(817,'PCTF',r['kind'],44)]:
                    body.extend([op(1,S+fn,t,param),op(4),eq(REG,int(r[column]=='후보')),
                                 op(2105,REG+n,1),op(5),setv(REG+47,t),op(3)])
            test.append(op(1,self.script('read_'+str(j),body)))
        for n,key in enumerate([200,203,229]):
            test.append(op(500,helper,key,L+n))
        self.script('readback',test)

    def show(self):
        return [op(1,self.script_ids['readback']),*super().show(),
                *self.text('시험 {reg41} / {reg42} / {reg43} / {reg44} / {reg46}   차이 {reg45} / {reg47}',250,695,720)]


if __name__=='__main__':
    dest=WORK/'p4b'
    Readback(Catalog()).build(dest)
    if '--apply' in sys.argv:overlay(dest,WORK/'p4')
