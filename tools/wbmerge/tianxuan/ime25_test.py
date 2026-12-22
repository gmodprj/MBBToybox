"""Exercise the generated presentation and scripts in the local opcode interpreter."""
import copy
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from ime22_test import Machine, blocks, rows, modify, FOLIO, SHOP, STORE, UIS, ROOT22
from ime25 import EXPECT, LEN, PENDING, VALID, PREFIX
from ime22 import FIRST, MID, LAST, glyphs


def test(name, late=False):
    folder = ROOT22/name
    # Machine only reads the compiled scripts and quick strings. Share those
    # tables while keeping the complete input and presentation state separate.
    base = Machine(folder)
    p = rows(folder,'presentations.txt')
    old = rows(ROOT22/'native23e','presentations.txt')
    for h,slot,point,q in [(FOLIO,(STORE,6),(739,622),57),(SHOP,(UIS,212),(200,611),70)]:
        i=p.index(h)
        assert p[i+1]==old[i+1]
        old[i+2:i+4]=p[i+2:i+4]
        w=blocks(modify(p,i+2,True))
        def start(value=''):
            m=copy.copy(base)
            m.text, m.reg, m.slots, m.boxes, m.events = {}, {}, {}, {}, []
            m.down=set()
            m.slots[slot]=888
            m.slots[STORE,PENDING]=-1
            m.boxes[888]=value
            m.mouse=point
            m.stroke(w,[224])
            return m
        def send(ch,native='',delay=0):
            for frame in range(4):
                if frame==delay:
                    m.boxes[888]+=native
                m.stroke(w,ch if frame==0 else [])
        def check(want):
            assert m.boxes[888]==m.text[EXPECT]==want,(want,m.boxes,m.text)
        def submit(s):
            check(s)
            send([28])
            assert m.text[q]==s and m.events.count(900)==1
        if late:
            for offset,syllable in enumerate(glyphs()):
                if syllable=='?':
                    continue
                lead,rem=divmod(offset,21*28)
                vowel,tail=divmod(rem,28)
                m=start('gn')
                m.stroke(w,[203])
                for ch in FIRST[lead]+MID[vowel]+LAST[tail]:
                    m.stroke(w,ch)
                for _ in range(3):
                    m.stroke(w,[])
                check('g'+syllable+'n')
                send('d')
                m.boxes[888]+='d'
                m.stroke(w,[])
                submit('g'+syllable+'dn')
            for initial,nav,expected in [('',[],'g'),('후예',[203],'후g예'),
                                         ('gn',[199],'ggn'),('후예',[207],'후예g')]:
                for delay in range(7):
                    m=start(initial)
                    if nav:send(nav)
                    send('g','g',delay)
                    if delay>=4:send([],'g',delay-4)
                    submit(expected)
            # A provisional final consonant must revert without losing
            # the preceding syllable if a matching English event arrives.
            m=start()
            for ch in 'gnd':send(ch)
            check('훙')
            send([],'d',2)
            submit('후d')
            for other in ('n','gg','후',''):
                m=start()
                send('g')
                send([],other)
                check('[g]')
            m=start()
            send('g')
            send([],'g',3)
            check('[g]')
            m=start()
            send('g')
            send('n')
            send([],'g')
            submit('후')
            m=start()
            send('g')
            m.stroke(w,[224])
            send([],'g')
            check('[g]')
            m=start('후예')
            send([203])
            send('g')
            m.boxes[888]='변경g'
            send([])
            check('후[g]예')
        m=start()
        send('g','g',2)
        send('g')
        send('n')
        submit('g후')
        m=start()
        send('g')
        send('n')
        send('g','후g')
        submit('후g')
        m=start()
        send('g','g')
        send('n','n')
        send([203])
        send('d','d')
        submit('gdn')
        for before,after in [('후예','후d예'),('후예','d후예'),('gn','gdn'),
                             ('후예d','후d예d'),('ggn','gdgn')]:
            m=start(before)
            m.stroke(w,[224])
            m.boxes[888]=after
            send('d')
            check(after)
            send([14])
            submit(before)
        m=start()
        for ch in 'gndP':send(ch)
        m.stroke(w,[224])
        m.stroke(w,'d')
        m.boxes[888]='후d예'
        send([])
        submit('후d예')
        edge,step=(128,14) if h==SHOP else (670,16)
        for word in ['후예','한글후예','후후예예후예']:
            for i in range(len(word)+1):
                m=start(word)
                m.mouse=(edge+i*step,point[1])
                m.stroke(w,[224])
                send('d','d')
                submit(word[:i]+'d'+word[i:])
        for word in ['후예후예후예후','g예','후g']:
            m=start(word)
            m.mouse=(edge+step,point[1])
            m.stroke(w,[224])
            send('d','d')
            submit(word+'d')
        m=start()
        for ch in 'gndP':send(ch)
        check('후예')
        send([203])
        send('g','g')
        check('후g예')
        send([14])
        check('후예')
        send('g','g')
        send([203])
        send([211])
        submit('후예')
        m=start('gn')
        send([199])
        send([205])
        send('g')
        send('n')
        check('g후n')
        send([207])
        send('g','g')
        send('g','g')
        submit('g후ngg')
        m=start()
        for ch in 'gngn':send(ch)
        check('후후')
        send([], '후')
        check('후후')
        for _ in range(18):
            send('g')
            send('n')
        check('후'*20)
        send('d')
        check('후'*20)
        assert m.slots[STORE,LEN]==40
        m=start()
        for ch in 'gndP':
            send(ch,ch)
        submit('gndP')
        for strokes,want in [('rkqtdl','값이'),('gksrmf','한글'),('gn 12','후 12')]:
            m=start()
            for ch in strokes:
                send(ch,ch if ch.isdigit() or ch==' ' else '')
            submit(want)
        m=start()
        send('g')
        send([28])
        assert not m.events and not m.slots[STORE,VALID]
        print(name, q,'ok')
    assert p==old


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    for suffix in 'ab':
        test(PREFIX+suffix)
    if len(sys.argv)>1:
        for suffix in 'ab':
            test(sys.argv[1]+suffix,late=True)
