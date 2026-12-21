"""Temporary in-engine checks. Run only in a disposable, no-save trial."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from world import (REG, T, PT, P, G, DATA, ON, INTERVAL, DAYS, COUNT, HOURS, CURSOR,
                   Folio, op, L, setv, eq, read, put, build, branch, routes, WORK, overlay)
from people import generate


class Trial(Folio):
    def index(self):
        super().index()
        # Keep the real controls intact. Only the no-save test stages a forced cycle.
        cycle=self.script_ids['cycle']
        a=[op(1,self.script_ids['config']),setv(L,ON),setv(L+1,INTERVAL)]
        for k in (DAYS,COUNT,HOURS,CURSOR):a.append(read(L+2+k,k))
        for n in range(41,50):a.append(setv(REG+n,0))
        for enabled,interval,days,count in [(0,7,1,1),(1,0,1,1),(1,7,0,1),(1,7,1,0)]:
            a.extend([setv(ON,enabled),setv(INTERVAL,interval),put(DAYS,days),put(COUNT,count),
                      put(HOURS,23),op(1,cycle),*branch(eq(REG,0),op(540,DATA,HOURS,23),op(2105,REG+41,1))])
        a.extend([put(HOURS,22),put(COUNT,19),op(1,cycle),
            *branch(eq(REG,0),op(540,DATA,HOURS,23),op(2105,REG+41,1))])
        for n in range(4):
            a.extend([put(HOURS,23),op(1,cycle),setv(REG+42+n,REG)])
        a.extend([setv(ON,L),setv(INTERVAL,L+1)])
        for k in (DAYS,COUNT,HOURS,CURSOR):a.append(put(k,L+2+k))
        for r in routes(self.c):
            a.extend([read(L+20,100+r['index']),op(4),op(32,L+20,0),op(132,L+20),
                op(1609,L+21,L+20),eq(L+21,r['party_id']),op(2204,L+22,L+20),eq(L+22,76+r['faction']),
                op(1650,L+23,L+20),op(32,L+23,0),op(2105,REG+46,1)])
            for h in r['heroes']:
                a.extend([op(1630,L+24,L+20,3385+h),eq(L+24,1),op(2105,REG+47,1)])
            a.append(op(3))
        a.extend([op(6,L+30,76,125),op(2190,L+31,L+30,13),eq(L+31,0),op(2105,REG+48,1),op(3)])
        a.extend([op(6,L+30,3385,4695),op(6,L+31,0,42),op(2170,L+32,L+31,L+30),
                  op(2105,REG+49,L+32),op(3),op(3)])
        for n in range(41,50):a.append(put(200+n,REG+n))
        self.script('exercise',a)
        print('expected skill sum',sum(sum(t['skills']) for t in self.c.map['troops']))

    def show(self):
        return [*branch(op(540,DATA,240,0),put(240,1),op(1,self.script_ids['exercise'])),
                *super().show(),*[read(REG+n,200+n) for n in range(41,50)],
                *self.text('시험 {reg41} / {reg42} {reg43} {reg44} {reg45} / {reg46} {reg47} {reg48} / {reg49}',238,695,830)]


if __name__=='__main__':
    from catalog import Catalog
    dest=WORK/'p4test'
    generate(Catalog(),dest)
    build(dest,Trial)
    if '--apply' in sys.argv:overlay(dest,WORK/'p4b')
