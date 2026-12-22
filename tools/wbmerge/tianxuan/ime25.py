"""2.5 A. Offline p23 only. Reuse the native textbox and all original drawing."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from ime23 import (Native, FOLIO, SHOP, UIS, STORE, LEN, EDITED, FOCUS, FRAME, VALID,
                   KEYS, LIMIT, L, REG, NEG, YES, NO, op, make, get, eq, branch,
                   PENDING, WAIT, ROOT22, read)
from ime22 import choices, VAL, setv, FONT
from ime22_probe import sha

# s36 raw control, s37 expected, s38 left, s31 live syllables, s39 right.
# s40..44 scratch. These two presentations are mutually exclusive.
RAW, EXPECT, LEFT, RIGHT, TEMP, TAIL, AT, LETTER, MATCH = range(36,45)
LIVE = 31
PREFIX = 'mix25s'


def copy(dst, src):
    return op(2320,dst,src)


def clear(dst):
    return op(2319,dst)


def sub(dst, src, start, length):
    return [op(4),op(32,length,0),op(4220,dst,src,start,length),op(5),clear(dst),op(3)]


class Mixed(Native):
    late_native = False

    def click_boundary(self,shop,x,px):
        # The two native 919 controls have different vertical scales.
        # All 2350 supported Hangul syllables use the same advance. Only
        # accept clicks close to a boundary in a fully visible short run.
        assert sha(FONT)=='a9b2b438982911c044c1848e48c8abd4b38f2953cd6fee947f6b1e1e28cb534e'
        length,index,code,ok = range(L+43,L+47)
        advance = 14 if shop else 16
        points = []
        for i in range(7):
            edge = x+4+advance*i
            points.append((op(33,px,edge-4,edge+5),[op(30,length,i),self.commit,
                           op(1,self.split[1][0],i)]))
        return [op(4),YES(VALID),op(540,STORE,PENDING,-1),
                op(4207,length,EXPECT),op(33,length,1,7),setv(ok,1),
                op(6,index,0,length),op(4210,code,EXPECT,index),
                *branch(op(NEG|33,code,44032,55204),setv(ok,0)),op(3),
                eq(ok,1),*choices(points),op(3)]

    def keyboard(self):
        keyboard = super().keyboard()
        # Obtain the actual letter (including case) from the native event.
        k, length, index, diff, end, offset = range(L,L+6)
        lookup = choices([(eq(k,v),[copy(MATCH,self.q(c))]) for c,v in VAL.items() if v<50])
        # A native edit may arrive at a different position from the tracked
        # keyboard offset. Trust it only if one matching letter accounts for
        # the entire difference, including the unchanged suffix.
        found,remain,nextpos = L+6,L+7,L+8
        inside = [
            eq(length,end),op(32,end,0),op(4220,TEMP,RAW,0,end),
            op(4212,diff,TEMP,EXPECT,0),op(NEG|31,diff,0),
            setv(found,-1),op(6,index,0,end),eq(found,-1),
            op(4220,TEMP,RAW,index,1),op(4220,TAIL,EXPECT,index,1),
            op(4212,diff,TEMP,TAIL,0),op(NEG|31,diff,0),setv(found,index),op(3),
            op(30,found,0),op(4220,LETTER,RAW,found,1),
            op(4212,diff,LETTER,MATCH,1),eq(diff,0),
            op(2121,remain,end,found),op(2120,nextpos,found,1),
            op(4220,TEMP,RAW,nextpos,remain),op(4220,TAIL,EXPECT,found,remain),
            op(4212,diff,TEMP,TAIL,0),eq(diff,0),setv(REG+56,found),setv(REG+57,1)]
        self.match = self.script('match',[
            op(21,k),setv(REG+56,-1),setv(REG+57,0),op(4207,length,RAW),op(4207,end,EXPECT),
            op(4),op(32,length,end),*lookup,op(2106,length,1),
            op(4),*inside,op(5),
            op(4220,LETTER,RAW,length,1),op(4212,diff,LETTER,MATCH,1),
            op(4),eq(diff,0),setv(REG+57,1),
            op(5),op(4207,offset,LEFT),op(4207,index,LIVE),op(2105,offset,index),
            op(32,length,offset),op(4220,LETTER,RAW,offset,1),
            op(4212,diff,LETTER,MATCH,1),eq(diff,0),setv(REG+57,1),op(3),op(3),op(3)])
        self.render = self.script('render',[
            self.compose,copy(EXPECT,self.q('{s38}{s31}{s39}'))])
        self.commit = self.script('commit',[
            copy(TEMP,self.q('{s38}{s31}')),copy(LEFT,TEMP),clear(LIVE),make(LEN,0)])
        # Use character counts. Never pass a negative index to the engine.
        self.split = self.script('split',[
            op(21,index),op(4207,end,EXPECT),op(2111,index,0),
            *branch(op(32,index,end),setv(index,end)),op(2106,end,index),
            *sub(LEFT,EXPECT,0,index),*sub(RIGHT,EXPECT,index,end)])
        return keyboard

    def presentations(self,head,a,w,c):
        shop = head==SHOP
        x,y,width,height = (124,602,200,25) if shop else (666,612,139,29)
        obj,slot = (UIS,212) if shop else (STORE,6)
        query = 70 if shop else 57
        i = 304 if shop else 506
        assert a[i][0]==919 and a[i+1][1][:2]==[obj,slot]
        assert a[i+2:i+4]==[op(729,1,x),op(730,1,y)]
        a.extend([make(FOCUS,0),make(EDITED,0),make(LEN,0),make(VALID,1),make(PENDING,-1)])
        scope = [op(540,UIS,229,0)] if shop else []
        box,n,where,tick,delta,px,py,first,wait,diff,pos,nav,changed = range(L+30,L+43)
        count,key = REG+58,REG+59
        start,stop = (74,87) if shop else (50,56)
        native = c[start:stop]
        assert native[1][0]==4229 and native[2][0]==4217 and native[-1][0]==900
        apply = [op(4),YES(EDITED),op(4),YES(VALID),op(540,STORE,PENDING,-1),
                 op(4217,query,EXPECT),make(FOCUS,0),*native[3:],op(3),op(5),*native,op(3)]
        c[start:stop]=[op(4),*scope,*apply,op(5),*native,op(3)] if shop else apply

        def append(k):
            return branch(op(NEG|30,n,LIMIT),op(2120,where,n,KEYS),make(where,k),
                          op(2105,n,1),make(LEN,n),self.render)
        def accept(k):
            return [op(1,self.match[1][0],k),eq(REG+57,1),YES(VALID),
                    self.commit,*branch(op(30,REG+56,0),op(1,self.split[1][0],REG+56)),
                    setv(n,0),copy(TEMP,self.q('{s38}{s43}')),
                    copy(LEFT,TEMP),self.render,make(PENDING,-1)]
        sync = [copy(LEFT,RAW),copy(EXPECT,RAW),clear(LIVE),clear(RIGHT),
                make(EDITED,1),make(VALID,1),make(LEN,0),make(PENDING,-1)]
        # Resolve delayed native output before consuming the next scan. If a
        # second key arrives first, the earlier unmatched scan belongs to IME.
        # The optional isolated trial retains the last tentative scan for
        # three more idle frames. WAIT 0..2 is reserved for pending keys.
        retry, arm, click_reset = [], [], []
        native_change = []
        if self.late_native:
            # Resolving the previous Korean stroke may shorten "[r]" to
            # "가". An unchanged field still holds the old bracketed text.
            # Do not mistake its r for a newly typed English character.
            native_change = [op(NEG|31,changed,0)]
            end, length, scan = L+47,L+48,L+49
            cancel = [make(WAIT,0)]
            click_reset = branch(op(540,STORE,PENDING,-1),*cancel)
            arm = [*cancel,*branch(eq(count,0),eq(nav,0),YES(VALID),
                                   op(NEG|30,n,LIMIT),make(WAIT,5))]
            # Only undo a single tentative stroke for a native append to
            # the exact current text. Never trim a suffix or an IME commit.
            retry = [op(4),eq(first,-1),get(wait,WAIT),op(33,wait,3,6),*cancel,
                     eq(count,0),eq(nav,0),op(32,n,0),
                     op(4),eq(changed,0),op(32,wait,3),op(2106,wait,1),make(WAIT,wait),
                     op(5),op(4207,end,EXPECT),op(4207,length,RAW),op(2106,length,1),
                     eq(length,end),op(32,end,0),op(4220,TEMP,RAW,0,end),
                     op(4212,diff,TEMP,EXPECT,0),eq(diff,0),
                     op(2120,where,n,KEYS-1),get(scan,where),
                     op(1,self.match[1][0],scan),eq(REG+57,1),eq(REG+56,-1),
                     op(2106,n,1),make(LEN,n),self.render,self.commit,
                     copy(TEMP,self.q('{s38}{s43}')),copy(LEFT,TEMP),self.render,
                     op(3),op(3)]
        resolve = [*retry,op(4),op(30,first,0),
                   op(4),eq(count,0),eq(nav,0),*accept(first),
                   op(5),eq(count,0),eq(nav,0),get(wait,WAIT),op(32,wait,0),
                   op(2106,wait,1),make(WAIT,wait),
                   op(5),make(PENDING,-1),*arm,*append(first),op(3),op(3)]
        move = [self.commit,op(4207,pos,LEFT),
                *choices([(eq(nav,203),[op(2106,pos,1)]),(eq(nav,205),[op(2105,pos,1)]),
                          (eq(nav,199),[setv(pos,0)]),(eq(nav,207),[op(4207,pos,EXPECT)])]),
                op(1,self.split[1][0],pos)]
        back = [op(4),op(32,n,0),op(2106,n,1),make(LEN,n),self.render,
                op(5),op(4207,pos,LEFT),op(32,pos,0),op(2106,pos,1),
                *sub(TEMP,LEFT,0,pos),copy(LEFT,TEMP),self.render,op(3)]
        delete = [self.commit,op(4207,pos,RIGHT),op(32,pos,0),op(2106,pos,1),
                  *sub(TEMP,RIGHT,1,pos),copy(RIGHT,TEMP),self.render]
        w[2:2] = [make(FOCUS,0)]
        w += [op(4),*scope,op(520,box,obj,slot),op(3035,tick),
              op(4),op(71,224),make(FOCUS,0),*click_reset,
              op(2124,1000),op(75,5),op(726,px,5),op(727,py,5),
              op(33,px,x,x+width),op(33,py,y,y+height),make(FOCUS,1),make(FRAME,tick),
              op(4229,RAW,box),op(4),NO(EDITED),*sync,
              op(5),op(4212,diff,RAW,EXPECT,0),op(NEG|31,diff,0),*sync,op(3),
              *self.click_boundary(shop,x,px),op(3),
              YES(FOCUS),get(delta,FRAME),make(FRAME,tick),op(2106,tick,delta),
              *branch(op(32,tick,500),make(FOCUS,0)),
              *[instr for k in (15,29,157,56,184,225)
                for instr in branch(op(71,k),make(FOCUS,0),make(PENDING,-1))],
              YES(FOCUS),get(n,LEN),get(first,PENDING),op(4229,RAW,box),
              self.keyboard_fn,setv(nav,0),op(4212,changed,RAW,EXPECT,0),
              *[instr for k in (203,205,199,207,211) for instr in branch(op(71,k),setv(nav,k))],
              *resolve,
              op(4),op(32,nav,0),YES(VALID),op(4),eq(nav,211),*delete,op(5),*move,op(3),
              op(5),eq(count,1),
              op(4),eq(key,71),*apply,
              op(5),eq(key,70),*back,
              op(5),op(33,key,50,61),*append(key),
              op(5),op(33,key,0,50),op(4),*native_change,*accept(key),
              op(5),make(PENDING,key),make(WAIT,2),op(3),op(3),
              op(5),op(32,count,1),op(NEG|31,changed,0),*sync,op(3),
              YES(FOCUS),op(4212,diff,RAW,EXPECT,0),op(NEG|31,diff,0),op(920,box,EXPECT),op(3)]


class LateMixed(Mixed):
    late_native = True


def build_pair(prefix, variant=Mixed):
    assert __debug__
    for source in 'ab':
        variant(prefix+source,source).build()
    assert read(ROOT22/(prefix+'a')/'manifest.json')==read(ROOT22/(prefix+'b')/'manifest.json')


if __name__=='__main__':
    build_pair(PREFIX)
