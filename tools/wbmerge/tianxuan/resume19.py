"""P5 unsaved p23 observations. Build a five-file overlay, never write into a game."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from chron19 import (Probe, SRC, RUN, rows, save, sha, load, routes, Catalog, modify,
                     block, test, branch, call, put, read, op, setv, eq, REG, P, L,
                     ON, INTERVAL, NEG, plus, place, size)
from world import DFES
from battle19 import trigger, parts
from probe import write

UI = RUN/'ui20c'
FILES = ['scripts', 'menus', 'quick_strings', 'presentations', 'mission_templates']


class Sample(Probe):
    def __init__(self, folder):
        assert folder.resolve() == folder and not folder.exists()
        self.root = folder
        self.pool = {}
        for name in FILES:
            key = name+'.txt'
            source = SRC if name in ('menus', 'mission_templates') else UI
            assert sha(source/key) == load(source/'manifest.json')[key]
            self.pool[folder/key] = rows(source,key)
            setattr(self,name,self.pool[folder/key])

    def store(self):
        self.root.mkdir()
        for f, lines in self.pool.items():
            write(f,lines)
            assert rows(self.root,f.name) == lines
        save(self.root/'manifest.json',{f.name:sha(f) for f in self.pool})


def monitor(b, nearby=False, census_only=False):
    assert not census_only or nearby
    # Only observe handles created by the real cycle. Reject recycled party IDs.
    setup = []
    for r in routes(Catalog()):
        i = r['index']
        setup += [put(800+i,r['town']),put(850+i,r['party_id']),put(900+i,76+r['faction'])]
    # Record all 13 pre-wait DFES faction IDs, states and territory counts.
    for i in range(13):
        for j,k in enumerate((0,9,14)):
            setup += [op(520,L,DFES,100+64*i+k),put(1100+3*i+j,L)]
    watch = [setv(L+14,0),setv(L+15,0),op(6,L,0,49)]
    for i,k in enumerate([100,700,800,850,900,950,1000,1050]):
        watch += [op(2120,L+20+i,L,k),read(L+1+i,L+20+i)]
    # L+1 active handle, +2 last observed handle, +3 anchor, +4 template,
    # +5 faction, +6 last distance, +7 ever closer, +8 ever within one map unit.
    watch += [op(4),op(32,L+1,0),op(132,L+1),op(1609,L+9,L+1),eq(L+9,L+4),
              op(2204,L+9,L+1),eq(L+9,L+5),op(2105,L+14,1),op(2281,L+10,L+1,L+3),
              op(4),op(NEG|31,L+2,L+1),*plus(651),put(L+21,L+1),
              op(1602,L+11,L+1),*branch(op(32,L+11,0),*plus(653)),
              op(4),eq(L+2,0),*plus(652),op(3),
              op(5),op(NEG|30,L+10,L+6),
              *branch(eq(L+7,0),put(L+26,1),*plus(660)),
              *branch(eq(L+8,0),op(NEG|30,L+10,1),put(L+27,1),*plus(661)),op(3),
              put(L+25,L+10),op(1665,L+12,L+1),*branch(eq(L+12,L+3),op(2105,L+15,1)),
              op(3),op(3),
              put(662,L+14),put(663,L+15),*branch(op(32,L+15,0),*plus(664))]
    sample = b.script('watch',watch)
    a = [*plus(650),read(L+42,650),op(2270,L+43),read(L+44,654),op(2106,L+43,L+44),
         put(655,L+43),read(L+45,3),put(657,L+45),read(L+46,4),put(658,L+46)]
    if nearby:
        # Count the 43 non-shared templates, independent of the route handles.
        census = [setv(L,0),setv(L+1,0)]
        ids = [r['party_id'] for r in routes(Catalog()) if r['party_id'] != 392]
        assert len(set(ids)) == len(ids) == 43
        for pt in ids:
            census.extend([op(2310,L+2,(8 << 56)+pt),op(2105,L,L+2),
                           *branch(op(32,L+2,1),op(2105,L+1,1))])
        census.extend([put(668,L),put(669,L+1),*branch(op(32,L+1,0),*plus(670))])
        if census_only:
            # The other six parties share template 392. Count each faction
            # separately, including parties no longer in the route table.
            census.extend([setv(L+3,0),setv(L+4,0),setv(L+5,0),op(11,L+6),
                           op(1609,L+7,L+6),eq(L+7,392),op(2204,L+8,L+6),
                           op(4),op(33,L+8,105,111),op(2105,L+3,1),
                           op(2106,L+8,105),setv(L+9,1),op(6,L+10,0,L+8),
                           op(2107,L+9,2),op(3),op(2123,L+11,L+4,L+9),
                           op(2109,L+11,2),op(4),eq(L+11,1),*plus(682),
                           op(5),op(2105,L+4,L+9),op(3),op(5),op(2105,L+5,1),
                           op(3),op(3),put(680,L+3),put(681,L+4),put(683,L+5)])
        a.append(b.script('census',census))
    for n in range(1,8):
        a.extend(branch(eq(L+42,24*n),put(670+n,REG),put(690+n,L+43)))
    a.append(sample)
    j = 3+2*1311
    ops = modify(b.scripts,j)
    assert ops[-3] == call(1557)
    ops[-2:-2] = branch(test(649,1),*a)
    b.scripts[j] = ' '+block(ops)
    assert modify(b.scripts,j) == ops
    compare = [setv(L+10,0),setv(L+11,0),setv(L+12,0)]
    for i in range(13):
        for j,k in enumerate((0,9,14)):
            compare += [op(520,L,DFES,100+64*i+k),read(L+1,1100+3*i+j),
                        *branch(eq(L,L+1),op(2105,L+10+j,1))]
    compare.extend(put(665+i,L+10+i) for i in range(3))
    check = b.script('compare',compare)

    def wait(old):
        assert old[-2:] == [op(1031,8760,5,1),op(2040)]
        # After the full observation period the same menu option shortcuts
        # to an existing patrol encounter, never to a substituted speaker.
        duration, minimum = (177,2) if census_only else (171,1)
        rest = [*branch(test(649,0),put(649,1),op(2270,L+22),put(654,L+22),
                        setv(ON,1),setv(INTERVAL,7),call(1505),put(1,1),put(2,19),
                        put(3,0),put(4,0),*setup),
                read(L+22,650),setv(L+23,duration),op(2106,L+23,L+22),op(2111,L+23,minimum),
                *old[:-2],op(1031,L+23,70,0),op(2040)]
        if census_only:
            return rest
        contact = [op(2040),op(1300,L+31)]
        if nearby:
            contact = [op(1623,L+31,P,2),op(1640,L+31,0),op(1639,L+31,0),op(2052)]
        return [read(L+30,650),op(4),op(30,L+30,168),read(L+31,100),
                op(32,L+31,0),op(132,L+31),op(1609,L+32,L+31),eq(L+32,371),
                op(2204,L+32,L+31),eq(L+32,83),*contact,op(5),
                *rest,op(3)]
    b.menu('camp','camp_wait_here',wait)
    p = b.presentations
    j = next(i+1 for i,r in enumerate(p) if r.startswith('prsnt_tx_folio '))
    a = modify(p,j,True)
    labels = [('Tick hrs rem next',[650,655,657,658]),('Spawn',range(671,678)),
              ('Hours',range(691,698)),('Made unique capt live',[651,652,653,662]),
              ('Closer zero in hits',[660,661,663,664]),('DFES id state land',[665,666,667])]
    if nearby:
        labels[-1] = ('DFES & census',[665,666,667,668,669,670])
    if census_only:
        labels = [('Clock',[650,655,657,658]),('Single',[668,669,670]),
                  ('Shared',[680,681,682,683]),('IDs',[651,652,653,662]),
                  ('Move',[660,661,663,664]),('D',[665,666,667])]
    a += [op(4),test(649,1),check]
    for n,(label,ids) in enumerate(labels):
        a.extend(read(REG+30+i,k) for i,k in enumerate(ids))
        msg = b.label(label+' '+' '.join('{reg%d}'%(30+i) for i in range(len(ids))))
        x,y = (210+252*(n%3),711-20*(n//3)) if nearby else (22+325*(n%3),730-20*(n//3))
        if census_only:
            x = 226+190*(n%3)
        a.extend([op(910,REG+20,msg,0),*size(780 if nearby else 800,800),*place(x,y),
                  op(921,REG+20,0x301f13)])
    a.append(op(3))
    p[j] = p[j].split()[0]+'  '+block(a)
    assert modify(p,j,True) == a


def field(b):
    mt = b.mission_templates
    assert mt[575].startswith('mst_lead_charge ') and mt[582] == '123' and not mt[706]
    extra = []
    for seconds in [3,8,15,30,60,90,120,180,240,300,360,420,480,600]:
        label = b.label(str(seconds)+'s TX {reg40} other {reg41} boss {reg42} HP {reg43} hand {reg44} body {reg45} win {reg46}')
        ops = [setv(REG+i,-1 if i in (42,43,44,45) else 0) for i in range(40,46)]
        ops += [op(12,L),op(1702,L),op(1704,L),op(1718,L+1,L),op(4),
                op(33,L+1,3385,4695),op(2105,REG+40,1),op(4),op(33,L+1,3587,3609),
                setv(REG+42,L+1),op(1720,REG+43,L,1),op(1726,REG+44,L,0),
                op(1804,REG+45,L,5),op(3),op(5),op(2105,REG+41,1),op(3),op(3),
                setv(REG+46,(2 << 56)+448),op(1106,label,0xff33ffee)]
        extra.append(trigger([0,seconds,100000000],[],ops))
    for t in (11,35,65):
        extra.append(trigger([0,t,100000000],[],[op(1700,L),op(1770,L+1,L),op(1790,L+1,9,2)]))
    _,_,tab = parts(mt[605])
    assert tab[2] == eq((2 << 56)+448,1) and tab[12] == op(1907,0) and tab[17] == op(5)
    extra.append(trigger([1,3,100000000],[tab[2]],tab[:17]+[op(3)]))
    mt[582] = str(123+len(extra))
    mt[706:706] = extra


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    assert sys.argv[1:] in ([], ['nearby'], ['census'])
    probe = Sample(RUN/'remaining/resume01'/(sys.argv[1] if sys.argv[1:] else 'clock'))
    monitor(probe, bool(sys.argv[1:]), sys.argv[1:] == ['census'])
    field(probe)
    probe.store()
