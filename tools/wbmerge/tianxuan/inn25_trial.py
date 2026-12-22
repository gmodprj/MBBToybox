"""Unsaved R03/R08. Shorten travel to the live tavern visitor. No dialogue injection."""
import csv
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
from resume19 import (Sample, RUN, L, REG, trigger, parts, test, op, read, put, eq, setv,
                      NEG, branch, sha, load)
from world import G, S, SEEN, DATA, camp_menu
from protect import WORK


def make_trial(out):
    if not __debug__ or out.parent != RUN/'remaining/resume05':
        raise ValueError('trial folder')
    with (WORK/'visitor-test.csv').open(encoding='utf-8-sig') as f:
        entries = list(csv.DictReader(f))
    priority = [4095,4117,4094,4096]
    entries.sort(key=lambda x: priority.index(int(x['target'])) if int(x['target']) in priority else 4)
    assert len({r['target'] for r in entries}) == len(entries) == 76
    b = Sample(out)
    mt = b.mission_templates
    town = next(i for i,r in enumerate(b.menus) if r.startswith('menu_town '))
    visit = next(o[3] for o in camp_menu.parse_opts(b.menus[town+1]) if o[0]=='mno_town_tavern')
    assert visit[3:6] == [op(5),op(1,S+353),op(5)]
    assert visit[-3:] == [op(1,S+1558,G+271,L+2),op(2048),op(3)]
    # The town option remains intact. Ignore random street encounters on this
    # shortcut only. Have tx_visitor choose the actor with its own seat rules.
    visit[4] = eq(1,0)
    select = [read(L+45,601),op(4)]
    for n,r in enumerate(entries):
        city,rank,target = [int(r[k]) for k in ('town','visit','target')]
        assert 22<=city<40 and rank>0
        if n:
            select.append(op(5))
        select += [eq(L+45,n),setv(G+271,city),put(city-2,rank-1),put(602,target)]
    select += [op(3)]
    b.menu('camp','camp_wait_here',lambda old:[
        op(4),read(L+45,601),op(33,L+45,0,len(entries)),*select,put(600,1),*visit,
        op(5),op(2052),op(3)])
    # Place the actual visitor ahead of the player. Use only the normal
    # interaction key in game. Do not write to SEEN, a speaker or an inventory.
    check = [read(L,602),op(540,DATA,40,L),op(540,DATA,41,G+271),
             op(1700,L+1),op(1704,L+1),op(12,L+2),op(1704,L+2),op(1718,L+3,L+2),
             eq(L+3,L),op(1710,7,L+1),op(721,7,125),op(725,7,180),
             op(1711,L+2,7),op(1713,L+2,L+1),put(603,L+2),put(600,2),
             op(1804,REG+41,L+2,5),op(1717,REG+42,L+2),setv(REG+40,L),
             op(520,REG+43,SEEN,L),op(520,REG+44,SEEN,0),
             op(1106,b.label('Visitor {reg40} body {reg41} seat {reg42} seen {reg43} zero {reg44}'),0xff33ffee),op(3)]
    after = [read(L,602),op(540,SEEN,L,1),read(L+2,603),op(1704,L+2),
             op(1718,L+3,L+2),eq(L+3,L),read(L+4,601),op(2105,L+4,1),put(601,L+4),
             put(600,3),setv(REG+40,L),op(520,REG+41,SEEN,L),op(520,REG+42,SEEN,0),
             op(1541,REG+43,L,5),
             op(1106,b.label('Visitor {reg40} seen {reg41} zero {reg42} troop body {reg43}'),0xff33ffee)]
    assert mt[51]=='18' and mt[2].startswith('mst_town_default ')
    for seq in (select,check,after):
        assert not any(n in (1920,2197,2198,2049,1025) or (n==500 and args[0]==SEEN) for n,args in seq)
    mt[51]='20'
    mt[70:70]=[trigger([0,1.5,100000000],[test(600,1)],check),
               trigger([0.2,0,0],[test(600,2),op(NEG|42)],after)]
    assert parts(mt[70])[2]==check and parts(mt[71])[2]==after
    b.store()
    for k in ['scripts.txt','presentations.txt']:
        assert sha(out/k)==load(RUN/'ui20c/manifest.json')[k]
    print(out)


if __name__=='__main__':
    make_trial(RUN/'remaining/resume05/realInn')
