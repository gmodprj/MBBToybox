"""Offline p23. Keep the original two native controls and all drawing instructions."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from ime22 import (Direct, FOLIO, SHOP, UIS, STORE, LEN, EDITED, FOCUS, FRAME,
                   VALID, KEYS, LIMIT, L, REG, YES, NO, NEG, op, make, get,
                   eq, branch, modify)
from ime22_probe import rows, FILES, ROOT22, read, sha

PENDING = 129
WAIT = 130


class Native(Direct):
    def presentations(self,head,a,w,c):
        shop = head==SHOP
        x,y,width,height = (124,602,200,25) if shop else (666,612,139,29)
        obj,slot = (UIS,212) if shop else (STORE,6)
        query = 70 if shop else 57
        i = 304 if shop else 506
        assert a[i][0]==919 and a[i+1][1][:2]==[obj,slot]
        assert a[i+2:i+4]==[op(729,1,x),op(730,1,y)]
        # No changes to the native overlay. Initialise only private input state.
        init = [make(FOCUS,0),make(EDITED,0),make(LEN,0),make(VALID,1),make(PENDING,-1)]
        a.extend(init)
        scope = [op(540,UIS,229,0)] if shop else []
        box,n,where,tick,delta,px,py,first = range(L+30,L+38)
        count,key = REG+58,REG+59
        start,stop = (74,87) if shop else (50,56)
        native = c[start:stop]
        assert native[1][0]==4229 and native[2][0]==4217 and native[-1][0]==900
        apply = [op(4),YES(EDITED),op(4),YES(VALID),self.compose,op(4217,query,31),
                 make(FOCUS,0),*native[3:],op(3),op(5),*native,op(3)]
        c[start:stop]=[op(4),*scope,*apply,op(5),*native,op(3)] if shop else apply
        # Use the input box's own text and the game's native English events.
        # Give native text events three frames, or until the next keystroke.
        # A native IME result may be delivered *after* the frame key event.
        # Keep the expected value as a comparison cache. Always rebuild from
        # strokes on a mismatch, never clip the last character by position.
        paint = [self.compose,op(2320,37,31),op(920,box,31)]
        render = [make(LEN,n),make(EDITED,1),*paint]
        append = [op(2120,where,n,KEYS),make(where,key),op(2105,n,1),*render]
        w[2:2] = [make(FOCUS,0)]
        w += [op(4),*scope,op(520,box,obj,slot),op(3035,tick),
              op(4),op(71,224),make(FOCUS,0),make(PENDING,-1),
              op(2124,1000),op(75,5),op(726,px,5),op(727,py,5),
              op(33,px,x,x+width),op(33,py,y,y+height),make(FOCUS,1),make(FRAME,tick),op(3),
              YES(FOCUS),get(delta,FRAME),make(FRAME,tick),op(2106,tick,delta),
              *branch(op(32,tick,500),make(FOCUS,0)),
              *[instr for k in (15,29,157,56,184,225,203,205,199,207,211)
                for instr in branch(op(71,k),make(FOCUS,0),make(EDITED,0),make(LEN,0),make(PENDING,-1))],
              YES(FOCUS),get(n,LEN),get(first,PENDING),op(4229,36,box),
              op(4207,L+39,36),
              self.keyboard_fn,
              op(4),op(30,first,0),
              op(4),op(32,L+39,0),make(PENDING,-1),
              op(5),eq(count,0),get(L+40,WAIT),op(32,L+40,0),
              op(2106,L+40,1),make(WAIT,L+40),
              op(5),make(PENDING,-1),make(KEYS,first),
              make(EDITED,1),make(LEN,1),get(n,LEN),*paint,op(3),op(3),
              op(4),eq(count,1),
              op(4),eq(key,71),*apply,
              op(5),YES(EDITED),
              op(4),eq(key,70),op(2106,n,1),op(2111,n,0),*render,
              *branch(eq(n,0),make(EDITED,0)),
              op(5),op(30,n,LIMIT),*paint,
              op(5),*append,op(3),
              op(5),op(33,key,0,50),eq(L+39,0),make(PENDING,key),make(WAIT,2),op(3),
              op(5),YES(EDITED),op(4212,L+38,36,37,0),op(NEG|31,L+38,0),
              *paint,op(3),op(3)]

    def build(self):
        super().build()
        p = rows(self.src,'presentations.txt')
        for h in (FOLIO,SHOP):
            i=p.index(h)
            assert modify(self.p,i+1,True)[:-5]==modify(p,i+1,True)
            p[i+1:i+4]=self.p[i+1:i+4]
        assert p==self.p
        assert all(sha(self.dest/f)==read(self.dest/'manifest.json')[f] for f in FILES)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    Native('native23e').build()
    Native('native23f','b').build()
    assert read(ROOT22/'native23e/manifest.json')==read(ROOT22/'native23f/manifest.json')
