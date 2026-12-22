"""Generate the approved B2 presentations for the offline p23 test only."""
import sys
from pathlib import Path
from xml.etree import ElementTree

sys.path.insert(0,str(Path(__file__).resolve().parent))
from ime22_probe import (Variant, FOLIO, SHOP, UIS, RUN, STORE, op, setv, get, make,
                         S, REG, L, NEG, branch, eq, size, place, block, modify)
from codex20 import plate

# 4302 is temporary folio storage. Never touch faction 70..119 or rows 200+.
MODE, SHOPMODE, FOCUS, LEN, VALID, BOX, TOGGLE, EDITED, FRAME = range(120,129)
KEYS = 150
LIMIT = 40
FIRST = 'rRseEfaqQtTdwWczxvg'
MID = 'k o i O j p u P h hk ho hl y n nj np nl b m ml l'.split()
LAST = ['']+'r R rt s sw sg e f fr fa fq ft fx fv fg a q qt t T d w c z x v g'.split()
VAL = {**{c:i for i,c in enumerate(FIRST)}, **{c:20+i for i,c in enumerate(MID) if len(c)==1},
       **{c:50+i for i,c in enumerate('0123456789 ')}}
SCANS = {start+i:c for start,row in [(2,'1234567890'),(16,'qwertyuiop'),
         (30,'asdfghjkl'),(44,'zxcvbnm'),(57,' ')] for i,c in enumerate(row)}
FONT = RUN/'cleanK/engine/Modules/RTC_Surface_B1/Data/font_data.xml'
YES = lambda slot: op(540,STORE,slot,1)
NO = lambda slot: op(540,STORE,slot,0)


def glyphs():
    known = {int(r.attrib['code']) for r in ElementTree.parse(FONT).iter('character')}
    table = ''.join(chr(i) if i in known else '?' for i in range(44032,55204))
    assert len(table)-table.count('?') == 2350 and all(c in table for c in '후훙예')
    return table


def choices(pairs):
    a = [op(4)]
    for test,body in pairs:
        if len(a)>1:
            a.append(op(5))
        a.extend([test,*body])
    return a+[op(3)]


class Direct(Variant):
    def script(self,name,a):
        k = int(self.s[1])
        assert len(self.s) == k*2+2 and len(a)<1000
        self.s.extend(['tx_ime22_'+name+' -1',' '+block(a)+' '])
        self.s[1] = str(k+1)
        assert modify(self.s,len(self.s)-1) == a
        return op(1,S+k)

    def composer(self):
        # Look ahead to the next vowel before consuming either half of a final.
        # A failed partial composition stays editable. Never send brackets to the filter.
        idx,end,key,nxt,vowel,tail,step,row,tmp,lead = range(L,L+10)
        table = glyphs()
        pick = []
        for i in range(19):
            body = choices([(eq(vowel,j),[op(2320,32,self.q(table[t:t+28]))])
                            for j in range(21) for t in [(i*21+j)*28]])
            pick.append((eq(lead,i),body))
        # Split tables at initial boundaries to stay within the module parser limits.
        self.parts = [self.script('syllables_'+str(i),[op(21,lead),op(22,vowel),*choices(group)])
                      for i,group in enumerate([pick[:7],pick[7:14],pick[14:]])]
        letters = choices([(eq(key,k),[op(2320,33,self.q('['+c+']'))])
                           for c,k in VAL.items() if k<50])
        digits = choices([(eq(key,50+i),[op(2320,33,self.q(str(i)))]) for i in range(10)])
        doubles = [(eq(vowel,20+MID.index(c[0])),
                    [eq(tmp,VAL[c[1]]),setv(vowel,20+j),op(2105,step,1)])
                   for j,c in enumerate(MID) if len(c)==2]
        # Do not use else_try on the first half alone. Multiple pairs share it.
        def pair_checks(pairs):
            return [cmd for test,body in pairs for cmd in branch(test,*body)]
        t1 = choices([(eq(tmp,VAL[c]),[setv(tail,j),op(2105,step,1)])
                      for j,c in enumerate(LAST) if len(c)==1])
        t2 = [(eq(tail,LAST.index(c[0])),[eq(tmp,VAL[c[1]]),setv(tail,j),op(2105,step,1)])
              for j,c in enumerate(LAST) if len(c)==2]
        def look():
            return [get(tmp,step),op(2120,row,step,1),get(nxt,row)]
        # Keys are zero-based. Sentinel -1s disambiguate lookahead beyond the last stroke.
        a = [op(2319,31),make(VALID,1),get(end,LEN),op(2105,end,KEYS),make(end,-1),
             op(2120,tmp,end,1),make(tmp,-1),setv(step,KEYS),op(6,idx,KEYS,end),eq(idx,step),
             get(key,idx),op(2105,step,1),get(vowel,step),
             op(4),op(33,key,0,19),op(33,vowel,20,41),setv(lead,key),
             op(2105,step,1),get(tmp,step),*pair_checks(doubles),op(2106,vowel,20),
             setv(tail,0),*look(),op(4),op(NEG|33,nxt,20,41),*t1,op(3),
             op(4),op(32,tail,0),*look(),op(NEG|33,nxt,20,41),*pair_checks(t2),op(3),
             *choices([(op(33,lead,lo,hi),[op(1,fn[1][0],lead,vowel)]) for (lo,hi),fn in
                       zip([(0,7),(7,14),(14,19)],self.parts)]),
             op(4220,33,32,tail,1),op(4212,tmp,33,self.q('?')),
             op(4),eq(tmp,0),make(VALID,0),op(2319,35),op(6,row,idx,step),
             get(key,row),*letters,op(2320,34,self.q('{s35}{s33}')),op(2320,35,34),op(3),op(2320,33,35),op(3),
             op(5),eq(key,60),op(2320,33,self.q(' ')),
             op(5),op(33,key,50,60),*digits,
             op(5),make(VALID,0),*letters,op(3),
             op(2320,34,self.q('{s31}{s33}')),op(2320,31,34),op(3)]
        return self.script('compose',a)

    def keyboard(self):
        shift,stroke,count = L+11,L+12,L+13
        a = [setv(count,0),setv(shift,0),setv(stroke,-1),
             *branch(op(70,42),setv(shift,1)),*branch(op(70,54),setv(shift,1))]
        for scan,ch in SCANS.items():
            hit=[setv(stroke,VAL[ch]),op(2105,count,1)]
            if ch.isalpha() and ch.upper() in VAL:
                hit += branch(eq(shift,1),setv(stroke,VAL[ch.upper()]))
            a += branch(op(71,scan),*hit)
        for scan,code in [(14,70),(28,71),(156,71)]:
            a += branch(op(71,scan),setv(stroke,code),op(2105,count,1))
        a += [setv(REG+58,count),setv(REG+59,stroke)]
        return self.script('keys',a)

    def presentations(self,head,a,w,c):
        shop = head == SHOP
        mode,query,pid = (SHOPMODE,70,82) if shop else (MODE,57,147)
        start,i,end = (297,304,318) if shop else (498,506,515)
        x,y,width = (225,599,204) if shop else (735,610,139)
        tx,ty,tw = (76,599,85) if shop else (704,646,78)
        assert a[i][0]==919 and a[start][0]==910 and a[end][0]==940
        q = self.q
        box = a[i+1]
        assert box[0]==500
        normal = a[i:end]
        enabled = NO(mode)
        scope = [op(540,UIS,229,0)] if shop else []
        # The optional armory and supply stores keep the original input.
        regular = a[start:end]
        def button(label,slot,x,y,width,height=32):
            return [op(940,REG+20,q(label)),make(slot,REG+20),
                    *size(width,height),*place(x,y)]
        show = [op(4),op(2318,query),op(920,REG+20,q('이름 검색')),
                op(5),op(920,REG+20,query),op(3)]
        control = [make(FOCUS,0),make(EDITED,0),make(LEN,0),make(VALID,1),
                   make(TOGGLE,-1),make(BOX,-1),op(4),*scope,op(4),enabled,
                   *button('두벌식',TOGGLE,tx,ty,tw,30),
                   *button('이름 검색',BOX,x,y,width,34),
                   op(500,box[1][0],box[1][1],REG+20),*show,
                   op(5),*button('일반',TOGGLE,tx,ty,tw,30),*normal,op(3)]
        if shop:
            control += [op(5),*regular]
        a[start:end] = control+[op(3)]
        refresh = ([op(971)] if shop else [])+[op(900,(21<<56)+pid)]
        submit,stop = (74,87) if shop else (50,56)
        old = c[submit:stop]
        assert old[1][0]==4229 and old[2][0]==4217 and old[-1]==refresh[-1]
        commit = [op(4),YES(EDITED),self.compose,op(4217,query,31),op(3),*old[3:]]
        warn = op(1106,q('조합을 마친 뒤 검색하세요.'),0xfff4a642)
        apply = [op(4),YES(VALID),make(FOCUS,0),*commit,op(5),warn,op(3)]
        c[submit:stop] = [op(4),*scope,enabled,*apply,op(5),*old,op(3)]
        at = 2 if shop else 4
        assert c[at]==op(4)
        c[at+1:at+1] = [op(540,STORE,TOGGLE,L),get(L+20,mode),op(2121,L+20,1,L+20),
                         make(mode,L+20),*refresh,op(5),op(540,STORE,BOX,L),
                         make(FOCUS,1),op(3035,L+21),make(FRAME,L+21),op(920,L,q('입력 중')),op(4),YES(EDITED),self.compose,
                         op(920,L,31),op(3),op(5)]
        c[at:at] = [make(FOCUS,0)]
        count,stroke,n,where,widget = REG+58,REG+59,L+30,L+31,L+32
        # Recompute only after editing. The draft and committed string are separate.
        redraw = [make(EDITED,1),make(LEN,n),self.compose,get(widget,BOX),
                  op(4207,L+33,31),op(4),op(32,L+33,7),op(2106,L+33,6),
                  op(4220,34,31,L+33,6),op(920,widget,q('..{s34}')),
                  op(5),op(2318,31),op(920,widget,q('입력 중')),
                  op(5),op(920,widget,31),op(3)]
        w[2:2] = [make(FOCUS,0)]
        w += [op(4),*scope,enabled,YES(FOCUS),
              get(L+20,FRAME),op(3035,L+21),make(FRAME,L+21),op(2106,L+21,L+20),
              *branch(op(32,L+21,500),make(FOCUS,0)),
              op(4),op(71,224),op(75,5),op(726,L+21,5),op(727,L+22,5),
              op(4),op(33,L+21,x-width//2,x+width//2+1),op(33,L+22,y,y+36),
              op(5),make(FOCUS,0),op(3),op(3),
              *[cmd for k in (15,29,157,56,184,225) for cmd in branch(op(71,k),make(FOCUS,0))],
              op(4),NO(FOCUS),get(widget,BOX),op(920,widget,q('입력 중지')),
              op(4),YES(EDITED),self.compose,op(920,widget,31),op(3),op(3),
              YES(FOCUS),self.keyboard_fn,get(n,LEN),
              op(4),op(32,count,1),op(1106,q('키가 겹쳤습니다. 다시 입력하세요.'),0xffffaa55),
              op(5),eq(count,1),op(4),eq(stroke,71),*apply,
              op(5),eq(stroke,70),op(2106,n,1),op(2111,n,0),*redraw,
              op(5),op(30,n,LIMIT),op(1106,q('최대 40키까지 입력할 수 있습니다.'),0xffffaa55),
              op(5),op(2120,where,n,KEYS),make(where,stroke),op(2105,n,1),
              *redraw,op(3),op(3),op(3)]

    def build(self):
        self.compose = self.composer()
        self.keyboard_fn = self.keyboard()
        for head in (FOLIO,SHOP):
            self.patch(head,self.presentations)
        self.write()


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Assertions required')
    for src in 'ab':
        Direct('b2'+src,src).build()
