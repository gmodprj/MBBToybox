"""Per-route unsaved p23 test, retaining normal Tab and reporting skill calls."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from xt19 import (Sample, RUN, encounter, observe, field, verify, debrief, parts,
                  trigger, plus, op, L, branch)


def trial(index):
    b = Sample(RUN/'remaining/resume02'/f'route{index:02}')
    mt = b.mission_templates
    before = mt.copy()
    encounter(b,index)
    observe(b)
    field(b)
    verify(before,mt)
    # Remove the victory shortcut. Exit via the unchanged native Tab event.
    mt.pop(723)
    mt[582]='140'
    assert mt[605]==before[605] and mt[723:]==before[706:]
    debrief(b,False)
    # For routes other than Xing Tian reuse his eight unused damage counters.
    assert index!=2
    for j in (703,704):
        t,conditions,body=parts(mt[j])
        edited=[]
        for n,args in body:
            if n==1722:
                assert j==703 and args[-1]==500
                edited.append(op(1720,L+61,args[1],1))
            edited.append([n,args])
            if n==1106:
                edited+=plus(760 if j==703 else 761)
            if n==1722:
                edited += [op(1720,L+62,args[1],1),*plus(762),
                           *branch(op(32,L+61,L+62),*plus(763))]
            if n in (2091,2093,1734):
                edited += plus({2091:764,2093:765,1734:766}[n])
        mt[j]=trigger(t,conditions,edited)
        assert parts(mt[j])[2]==edited
    b.store()


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    trial(int(sys.argv[1]))
