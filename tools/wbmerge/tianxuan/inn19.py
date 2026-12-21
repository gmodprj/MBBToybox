"""R03/R08 offline p23 copy. Visit each tavern in order without saving."""
import sys
from pathlib import Path
import csv
from collections import Counter
sys.path[:0] = [str(Path(__file__).resolve().parent), str(Path(__file__).resolve().parents[1])]
from protect import TEST
from patch19 import RUN, WORK, rows, replace, sha, read, save, parse_block
from world import L, G, S, REG, DATA, op, setv, eq, block, NEG, camp_menu, put, branch
from battle19 import take, trigger, TAG, parts, I
from catalog import Catalog

STAGE = RUN/'inn'
SRC = RUN/'final/p5g'
FILES = ['menus.txt', 'mission_templates.txt', 'quick_strings.txt']


def table(path):
    with path.open(encoding='utf-8-sig') as f:
        return list(csv.DictReader(f))


def plus(k):
    return [take(L+60,k), op(2105,L+60,1), put(k,L+60)]


def trial(observe=False):
    c = Catalog()
    people = table(RUN/'reach/routes.csv')
    planned = sorted((int(x['주점 도시 번호']),int(x['주점 순번']),int(x['등록 번호']))
                     for x in people if x['격리 출현 경로']=='주점')
    assert planned == [(int(x['town']),int(x['visit']),int(x['target']))
                       for x in table(WORK/'visitor-test.csv')]
    assert len(planned) == 76
    assert len({x[2] for x in planned}) == 76
    m, mt, q = [rows(SRC,k) for k in FILES]
    def message(s):
        i = int(q[0])
        q[0] = str(i+1)
        q.append('qstr_inn19_'+str(i)+' {!}'+s.replace(' ','_'))
        return op(1106,TAG+i,0xff33ffee)
    def menu(key):
        return next(i for i,x in enumerate(m) if x.startswith('menu_'+key+' '))
    j = menu('camp_world')
    key = (12<<56)+sum(x.startswith('menu_') for x in m[:j])
    opts = camp_menu.parse_opts(m[j+1])
    go = next(r[3] for r in opts if r[0]=='mno_tx_folio')
    inn = next(r[3] for r in camp_menu.parse_opts(m[menu('town')+1]) if r[0]=='mno_town_tavern')
    if observe:
        assert rows(SRC,'scripts.txt')[2+2*353].split()[0]=='cf_enter_center_location_bandit_check'
        assert inn[3:6]==[op(5),op(1,S+353),op(5)]
        inn[4]=eq(1,0)  # Only the repeated test entry, never the original town option.
    assert inn[-3:] == [op(1,S+1558,G+271,L+2),op(2048),op(3)]
    # 600 = phase (1 enter, 2 scene, 3 finished), 601 = attempt number.
    # Do not override the seat the existing town script has picked.
    go[:] = [op(4),op(540,DATA,600,0),put(600,1),op(2060,key),op(5),*go,op(3)]
    m[j+1] = ' '+' '.join(camp_menu.opt_line(o) for o in opts)+' '
    header = m[j].split()
    body,end = parse_block(header,4)
    assert end == len(header)-1 and int(header[-1]) == len(opts)
    body.extend([op(4),op(540,DATA,600,1),take(L+45,601),op(NEG|30,L+45,76),put(600,2),op(4)])
    allowed = {}
    for n,(city,rank,t) in enumerate(planned):
        if n:
            body.append(op(5))
        body.extend([eq(L+45,n),setv(G+271,city),put(602,t)])
        clothes = tuple(3065+i for i in c.map['troops'][t-3385]['items'] if c.map['items'][i]['kind']==13)
        assert clothes
        allowed.setdefault(clothes,[]).append(t)
    normal = (3764,3765)
    assert len(allowed[normal]) == 74
    body.extend([op(3),*inn[:-3],put(603,L+2),*inn[-3:],op(3)])
    m[j] = ' '.join(header[:4]+[block(body),header[-1]])
    assert parse_block(m[j].split(),4)[0] == body and len(body) < 1700
    assert len(camp_menu.parse_opts(m[j+1])) == len(opts)
    # Compare expected, stored and live actor IDs with the live scene entry number.
    probe = [take(L,602),take(L+1,40),take(L+2,603),put(610,-1),put(611,-1),
             setv(L+3,0),setv(L+4,-1),setv(L+5,-1),op(12,L+6),op(1704,L+6),
             op(1718,L+7,L+6),eq(L+7,L),op(2105,L+3,1),op(1804,L+4,L+6,5),
             op(1717,L+5,L+6),op(3),put(610,L+4),put(611,L+5),*plus(601),
             op(4),op(33,L+2,17,25),eq(L,L+1),op(540,DATA,41,G+271),*plus(604),
             eq(L+3,1),*plus(605),*branch(eq(L+2,L+5),*plus(606)),
             *branch(op(30,L+4,0),*plus(607)),op(4)]
    for clothes,trps in allowed.items():
        if clothes == normal:
            continue
        assert len(trps)==1
        probe.extend([eq(L,trps[0]),op(4),*[op((1<<30)|31,L+4,x) for x in clothes[:-1]],
                      eq(L+4,clothes[-1]),*plus(608),op(5),put(609,L),op(3),op(5)])
    probe.extend([op(4),op((1<<30)|31,L+4,3764),eq(L+4,3765),*plus(608),
                  op(5),put(609,L),op(3),op(3),op(5),put(612,L),op(3),
                  take(L+8,601),op(4),eq(L+8,76),put(600,3),op(5),put(600,1),op(3)])
    display = [*[take(REG+40+i,k) for i,k in enumerate((601,604,605,606,607,608,609,612,602,610,603,611))],
               message('INN {reg40} selected {reg41} live {reg42} entry {reg43} body {reg44} match {reg45}'),
               message('Mismatch {reg46} absent {reg47} current {reg48} wear {reg49} seat {reg50} at {reg51}')]
    assert mt[51]=='18'
    if observe:
        # Sample the scene actor before the production guard inspects the empty slot.
        times,cond,guard=parts(mt[69])
        assert guard[7:9]==[op(1804,L+2,L,5),op(NEG|30,L+2,0)]
        guard[8:8]=[op(4),eq(L+1,4117),*plus(626),
                    *branch(op(NEG|30,L+2,0),*plus(627)),op(1541,L+4,L+1,5),
                    *branch(eq(L+4,-1),*plus(628)),op(2165,L+5,I+3306,L+1),
                    *branch(op(32,L+5,0),*plus(629)),op(5),
                    *plus(620),*branch(op(NEG|30,L+2,0),*plus(621)),
                    op(1541,L+4,L+1,5),*branch(eq(L+4,-1),*plus(622)),
                    op(2165,L+5,I+3764,L+1),op(2165,L+6,I+3765,L+1),
                    *branch(op(32,L+5,0),*plus(623)),*branch(op(32,L+6,0),*plus(624)),op(3)]
        mt[69]=trigger(times,cond,guard)
        # Count after-state only for the actual visitor. Retry a full tavern up to 8 times.
        end = probe.index(take(L+8,601))
        probe[end:end]=[op(4),eq(L,L+1),eq(L+3,1),op(1541,L+9,L,5),
                        *branch(op(33,L,4095,4117),eq(L+9,-1),*plus(625)),
                        *branch(eq(L,4117),eq(L+9,-1),*plus(630)),op(5),
                        put(631,L),put(632,L+1),put(633,L+2),take(L+10,634),
                        op(NEG|30,L+10,8),eq(L+1,0),op(NEG|33,L+2,17,25),
                        *plus(634),take(L+11,601),op(2106,L+11,1),put(601,L+11),op(3)]
        display.extend([*[take(REG+52+i,620+i) for i in range(6)],
                        message('Market {reg52} bare {reg53} slot {reg54} A {reg55} B {reg56} after {reg57}'),
                        *[take(REG+40+i,626+i) for i in range(9)],
                        message('Salt {reg40} bare {reg41} slot {reg42} own {reg43} after {reg44} Miss {reg45} got {reg46} seat {reg47} retry {reg48}')])
    mt[51]='21'
    mt[70:70]=[trigger([0,0.65,100000000],[op(540,DATA,600,2)],probe+display),
               trigger([0,1.35,100000000],[op(540,DATA,600,1)], [op(1907,0)]),
               trigger([4,0,0],[op(540,DATA,600,3)],display)]
    print('expected',len(planned),len(Counter(x[0] for x in planned)),len(body))
    return m,mt,q


def main(observe=False):
    assert not sys.flags.optimize
    result = trial(observe)
    if '--check' in sys.argv:
        return
    mod = STAGE/'engine/Modules'/TEST
    manifest = read(SRC/'manifest.json')
    assert mod.resolve()==mod and not (STAGE/'probe.json').exists()
    for k in FILES:
        p=mod/k
        assert p.resolve()==p and p.stat().st_nlink==1 and sha(p)==manifest[k]==sha(SRC/k)
    for k,r in zip(FILES,result):
        replace(mod,k,r)
    save(STAGE/'probe.json',{k:sha(mod/k) for k in FILES})


if __name__=='__main__':
    main()
