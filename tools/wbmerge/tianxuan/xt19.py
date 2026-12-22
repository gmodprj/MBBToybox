"""P5: observe the real Xing Tian encounter and attacks in an unsaved p23 copy."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))

from resume19 import (Sample, RUN, Catalog, routes, op, test, put, setv, call, read,
                      eq, ON, INTERVAL, P, L, REG, parts, trigger, branch, plus,
                      modify, block, size, place, field)


def encounter(b, index=2):
    route = routes(Catalog())[index]
    assert route['index']==index and route['heroes']
    assert all(202<=hero<=223 for hero in route['heroes'])
    if index==2:
        assert (route['party_id'], route['faction'], route['heroes']) == (374, 9, [205])

    def go(old):
        assert old[-2:] == [op(1031,8760,5,1),op(2040)]
        return [op(4),test(990,0),put(990,1),setv(ON,1),setv(INTERVAL,7),call(1505),
                put(1,1),put(2,1),put(3,23),put(4,index),call(1557),op(3),
                read(L+45,100+index),op(4),op(32,L+45,0),op(132,L+45),
                op(1609,L+44,L+45),eq(L+44,route['party_id']),op(2204,L+44,L+45),
                eq(L+44,76+route['faction']),
                op(1623,L+45,P,2),op(1640,L+45,0),op(1639,L+45,0),op(3),op(2052)]
    b.menu('camp','camp_wait_here',go)


def observe(b):
    mt = b.mission_templates
    for j in range(697,703):
        time, co, a = parts(mt[j])
        assert not any(L+60 <= arg <= L+63 for _,args in a for arg in args)
        if j in (697,698):
            assert a[0] == put(200,701 if j == 697 else 0)
            a += plus(750+j-697)
        elif j == 699:
            assert a[-2][0] == 1969 and a[-1] == op(3)
            a[-1:-1] = plus(752)
        elif j == 700:
            assert a[-1] == put(204,3)
            a += [*plus(753),op(1720,L+61,L,1),put(754,L+61)]
        else:
            # Observe pre/post HP on the original call only. No RNG or damage changes.
            if j == 701:
                for stage in [1,2]:
                    i = a.index(put(203,stage))+1
                    a[i:i] = plus(754+stage)
            else:
                i = a.index(put(204,L+22))+1
                a[i:i] = plus(757)
                assert a[-1] == put(203,0)
                a += plus(758)
            hits = [i for i,(n,_) in enumerate(a) if n == 1722]
            assert len(hits) == 2
            for n,i in reversed(list(enumerate(hits))):
                k = 760+4*(j-701)+2*n
                target = a[i][1][1]
                a[i:i+1] = [op(1720,L+61,target,1),a[i],op(1720,L+62,target,1),
                            *plus(k),*branch(op(32,L+61,L+62),*plus(k+1))]
        mt[j] = trigger(time,co,a)
    p = b.presentations
    j = next(i+1 for i,r in enumerate(p) if r.startswith('prsnt_tx_folio '))
    a = modify(p,j,True)
    for n,(label,ids) in enumerate([
            ('In out boss hp',[750,751,753,754]),('FX',[752,755,756,757,758]),
            ('State',[200,201,202,203,204,205]),('Once',[760,761,762,763]),
            ('Triple',[764,765,766,767]),('Win',[301,302,303,304])]):
        a.extend(read(REG+30+i,k) for i,k in enumerate(ids))
        msg = b.label(label+' '+' '.join('{reg%d}'%(30+i) for i in range(len(ids))))
        a += [op(910,REG+20,msg,0),*size(750,780),*place(226+190*(n%3),711-20*(n//3)),
              op(921,REG+20,0x301f13)]
    p[j] = p[j].split()[0]+'  '+block(a)
    assert modify(p,j,True) == a


def verify(original, trial):
    # The six original trigger bodies must be subsequences with identical guards.
    assert len(trial) == len(original)+18 and trial[582] == '141'
    assert original[:582] == trial[:582] and original[583:697] == trial[583:697]
    assert original[703:706] == trial[703:706] and original[706:] == trial[724:]
    for j in range(697,703):
        time, cond, body = parts(original[j])
        changed_time, changed_cond, changed_body = parts(trial[j])
        assert (time,cond) == (changed_time,changed_cond)
        for instr in changed_body:
            if body and body[0] == instr:
                body.pop(0)
            else:
                n,args = instr
                assert n in (520,500,2105,1720,4,32,3)
                if n == 500:
                    assert 750 <= args[1] <= 767
        assert not body


def debrief(b,auto=True):
    # Only after the stock defeat and no surviving humans on the player's team.
    mt = b.mission_templates
    _,_,tab = parts(mt[605])
    assert tab[18] == eq((2<<56)+436,1) and tab[36:38] == [op(1907,0),op(5)]
    guard = [tab[18],eq((2<<56)+448,0),op(1006),setv(L+10,0),
             op(12,L),op(1702,L),op(1704,L),op(1770,L+1,L),eq(L+1,(2<<56)+465),
             op(2105,L+10,1),op(3),eq(L+10,0)]
    if auto:
        mt.insert(724,trigger([1,4,100000000],guard,guard+tab[:1]+tab[19:37]))
        mt[582] = '142'
    # Emit state even when captivity blocks camp access.
    head = b.menus[160].split()
    assert head[0]=='menu_battle_debrief' and head[2].startswith('{s11}') and head[-1]=='1'
    ops = [op(2320,35,11)]
    for label,ids in [('IO',[750,751,753,754]),('FX',[752,755,756,757,758]),
                      ('End',range(200,206)),('Hits',range(760,768)),('Win',range(301,305))]:
        ops += [read(REG+30+i,k) for i,k in enumerate(ids)]
        msg = b.label('{s35}^'+label+' '+' '.join('{reg%d}'%(30+i) for i in range(len(ids))))
        ops += [op(2320,35,msg)]
    ops.append(op(2320,11,35))
    head[4] = str(int(head[4])+len(ops))
    b.menus[160] = ' '.join(head[:-1]+block(ops).split()[1:]+head[-1:])


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    assert sys.argv[1:] in ([],['debrief'])
    b = Sample(RUN/'remaining/resume02'/('xt2' if sys.argv[1:] else 'xt'))
    original = b.mission_templates.copy()
    encounter(b)
    observe(b)
    field(b)
    verify(original,b.mission_templates)
    if sys.argv[1:]:
        debrief(b)
    b.store()
