"""Exercise native field events and check all other presentation rows."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from ime22_test import Machine, blocks, FOLIO, SHOP, STORE, UIS, rows, modify, ROOT22
from ime23 import FOCUS, EDITED, LEN


def test(name):
    folder=ROOT22/name
    p=rows(folder,'presentations.txt')
    old=rows(ROOT22.parent/'ui20c','presentations.txt')
    for head,slot,point,query in [(FOLIO,(STORE,6),(739,622),57),(SHOP,(UIS,212),(200,611),70)]:
        j=p.index(head)
        assert modify(p,j+1,True)[:-5]==modify(old,j+1,True)
        old[j+1:j+4]=p[j+1:j+4]
        w=blocks(modify(p,j+2,True))
        for english in (False,True):
            m=Machine(folder)
            m.slots[slot]=888
            m.boxes[888]=''
            m.mouse=(851,270)
            m.stroke(w,[224])
            m.stroke(w,'g')
            assert m.slots[STORE,FOCUS]==0 and m.boxes[888]==''
            m.mouse=point
            m.stroke(w,[224])
            assert m.slots[STORE,FOCUS]==1
            if english:
                for ch in 'gndP':
                    m.stroke(w,ch)
                    m.stroke(w,[])
                    m.boxes[888]+=ch
                    m.stroke(w,[])
                    m.stroke(w,[])
                assert m.boxes[888]=='gndP'
            else:
                for ch,want in zip(['g','n','d','P',[14],'P'],['[g]','후','훙','후예','훙','후예']):
                    m.stroke(w,ch)
                    if ch=='P':m.boxes[888]+='예'
                    for _ in range(3):m.stroke(w,[])
                    assert m.boxes[888]==want,(ch,m.boxes[888])
            assert not m.events
            m.stroke(w,[28])
            assert m.text[query]==('gndP' if english else '후예')
            assert m.events.count(900)==1
        m=Machine(folder)
        m.slots[slot]=888
        m.boxes[888]=''
        m.mouse=point
        m.stroke(w,[224])
        for raw,want in [('gndP','후예'),('gn dP','후 예'),('gndP12','후예12'),
                         ('rkqtdl','값이'),('gksrmf','한글'),('gngn','후후')]:
            for ch in raw:m.stroke(w,ch)
            assert m.boxes[888]==want
            for _ in raw:m.stroke(w,[14])
            assert m.boxes[888]==''
            assert m.slots[STORE,LEN]==m.slots[STORE,EDITED]==0
        m.stroke(w,[15])
        assert m.slots[STORE,FOCUS]==0 and not m.events
        if head==SHOP:
            m.slots[UIS,229]=1
            m.stroke(w,[224])
            for ch in 'gndP':m.stroke(w,ch)
            assert m.boxes[888]=='' and m.slots[STORE,FOCUS]==0
    assert p==old
    print(name,'native overlays, Korean and English inputs, focus and Enter OK')


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    for name in sys.argv[1:] or ('native23e','native23f'):
        test(name)
