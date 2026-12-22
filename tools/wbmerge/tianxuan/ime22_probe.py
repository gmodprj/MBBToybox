"""2.2 temporary observations on the approved A control. No game writes."""
import shutil
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from ime21 import FOLIO, SHOP, UIS, TARGET, replace
from codex20 import (RUN, FILES, read, sha, rows, save, modify, block, op, eq,
                     make, get, setv, L, REG, TAG, size, place, branch, NEG, S)
from folio import STORE
ROOT22 = RUN/'ime22'


class Variant:
    def __init__(self, name, source='a'):
        self.src = TARGET/source
        self.dest = ROOT22/name
        assert self.dest.parent == ROOT22 and not self.dest.exists()
        for f in FILES:
            assert sha(self.src/f) == read(self.src/'manifest.json')[f]
        self.s,self.p,self.qs = [rows(self.src,f) for f in FILES]
        self.cache = {}

    def q(self, value):
        assert len(value.encode()) < 900
        if value not in self.cache:
            k = len(self.qs)-1
            self.qs.append(f'qstr_ime22_{k} {{!}}'+value.replace(' ','_'))
            self.cache[value] = TAG+k
        return self.cache[value]

    def patch(self, head, fn):
        i = self.p.index(head)
        ops = [modify(self.p,i+j,True) for j in (1,2,3)]
        fn(head,*ops)
        for j,seq in enumerate(ops,i+1):
            self.p[j] = self.p[j].split()[0]+'  '+block(seq)
            assert modify(self.p,j,True) == seq

    def write(self):
        self.dest.mkdir()
        self.qs[0] = str(len(self.qs)-1)
        for f,data in zip(FILES,[self.s,self.p,self.qs]):
            shutil.copyfile(self.src/f,self.dest/f)
            replace(self.dest,f,data)
            assert rows(self.dest,f)==data
        save(self.dest/'manifest.json',{f:sha(self.dest/f) for f in FILES})

    def probe(self,head,a,w,c):
        shop = head==SHOP
        # 70..119 faction selection, 200..2809 full folio row indices.
        base = 140 if shop else 120
        def inc(k):
            return [get(L+55,base+k),op(2105,L+55,1),make(base+k,L+55)]
        # Observe only lengths, known sample word IDs and the four designated keys.
        def inspect(s,k):
            result=[op(4207,L+56,s),make(base+k,L+56),make(base+k+1,0)]
            for j,word in enumerate(['후','훙','예','후예','g','gn','gnd','gndP','후 ','후 예'],1):
                result += [op(4212,L+57,s,self.q(word),0),*branch(eq(L+57,0),make(base+k+1,j))]
            return result
        a += [*inc(1),op(910,REG+20,self.q('A'),0),make(base,REG+20),*size(745,780),
              *place(62 if shop else 243,674 if shop else 701),op(921,REG+20,0x291a13)]
        j = 71 if shop else 59
        assert c[j] == op(5)
        c[j:j] = [*inc(6),*inspect(0,7)]
        label=self.q('A{reg40}  Box {reg41}/{reg42}  E{reg45} {reg46}/{reg47}  Apply {reg43}/{reg44}  GNDP {reg48} {reg49} {reg50} {reg51}  S{reg52} T{reg53} Up{reg54} Hold {reg55}/{reg56}')
        w += [(op(520,L+54,UIS,212) if shop else get(L+54,6)),op(4229,8,L+54),
              *inspect(8,2),*inspect(70 if shop else 57,4)]
        for j,key in enumerate((34,49,32,25,42,15),9):
            w += branch(op(71,key),*inc(j))
        w += [*branch(op(3101,34),*inc(15)),*branch(op(70,34),*inc(16)),
              *branch(op(70,42),*inc(17)),get(L+54,base),
              *[get(REG+39+k,base+k) for k in range(1,18)],op(920,L+54,label)]


if __name__ == '__main__':
    assert __debug__
    b=Variant('keys')
    for h in (FOLIO,SHOP):
        b.patch(h,b.probe)
    b.write()
