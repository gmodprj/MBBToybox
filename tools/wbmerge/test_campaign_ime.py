"""Replay the very same keyboard frames on the installed table and the proposed one."""
import copy
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from campaign_tx import W, SHOP, FOLIO
from ime22_test import Machine, rows, blocks, modify, S, TAG, STORE, UIS
from ime22 import FIRST, MID, LAST, glyphs
from ime25 import PENDING, EXPECT, VALID


class Query(Machine):
    def __init__(self, path):
        # New callbacks may follow a blank separator. Select the IME functions by key.
        source = rows(path,'scripts.txt')
        keys = W.load_names(path)['script']
        self.scripts = {S+keys.index(row.split()[0]):blocks(modify(source,i+1))
                        for i,row in enumerate(source) if row.startswith('tx_ime22_')}
        assert len(self.scripts)==9
        self.strings = {TAG+i:s.split('{!}',1)[1].replace('_',' ')
                        for i,s in enumerate(rows(path,'quick_strings.txt')[1:]) if '{!}' in s}

    def start(self, point, slot, frame, initial):
        m = copy.copy(self)
        m.text, m.reg, m.slots, m.boxes, m.events = {}, {}, {}, {}, []
        m.slots[slot] = 888
        m.slots[STORE,PENDING] = -1
        m.boxes[888] = initial
        m.mouse = point
        m.stroke(frame, [224])
        return m


def samples(path, patched):
    q = Query(path)
    data = rows(path,'presentations.txt')
    scores = []
    for h,slot,point,s in [(FOLIO,(STORE,6),(739,622),57),(SHOP,(UIS,212),(200,611),70)]:
        f = blocks(modify(data,data.index(h)+2,True))
        def start(s='gn'):
            return q.start(point, slot, f, s)
        m = start()
        for key in ([203],'d'):
            if key=='d':
                m.boxes[888] += 'd'
            m.stroke(f,key)
        m.stroke(f,[28])
        assert m.text[s]=='gdn'
        good = composition = 0
        for offset,ch in enumerate(glyphs()):
            if ch=='?':
                continue
            lead,r = divmod(offset,21*28)
            vowel,tail = divmod(r,28)
            m = start()
            m.stroke(f,[203])
            for k in FIRST[lead]+MID[vowel]+LAST[tail]:
                m.stroke(f,k)
            for _ in range(3):
                m.stroke(f,[])
            ok = m.boxes[888]==m.text[EXPECT]=='g'+ch+'n'
            composition += ok
            m.stroke(f,'d')
            for _ in range(3):
                m.stroke(f,[])
            m.boxes[888] += 'd'
            m.stroke(f,[])
            for _ in range(3):
                m.stroke(f,[])
            m.stroke(f,[28])
            target = 'g'+ch+'dn'
            good += (ok and m.boxes[888]==m.text[EXPECT]==m.text.get(s)==target
                     and m.events.count(900)==1)
        print(path.name,s,'composition',composition,'delayed submit',good,flush=True)
        scores.append(good)
        if patched:
            assert good==2350
            for wait in range(7):
                m=start('후예')
                m.stroke(f,[203])
                for tick in range(8):
                    if tick==wait:
                        m.boxes[888]+='g'
                    m.stroke(f,'g' if tick==0 else [])
                assert m.text[EXPECT]=='후g예'
                m.stroke(f,[14])
                assert m.boxes[888]=='후예'
                m.stroke(f,[211])
                m.stroke(f,[28])
                assert m.text[s]=='후'
            m=start('')
            for key in 'gndP':
                m.stroke(f,key)
                for _ in range(3):
                    m.stroke(f,[])
            m.stroke(f,[28])
            assert m.text[s]=='후예'
            m=start('')
            m.stroke(f,'g')
            m.stroke(f,[28])
            assert not m.slots[STORE,VALID] and not m.events
    return sum(scores)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    folder=Path(sys.argv[1]).resolve()
    result=samples(folder, folder.name!='base')
    if folder.name=='base':
        assert result<4700
