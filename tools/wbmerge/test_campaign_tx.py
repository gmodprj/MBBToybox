"""Check TX source mappings, sales, restoration, encounter credit and field exits offline."""
from collections import Counter
from pathlib import Path
from copy import deepcopy
import sys

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE),str(HERE/'tianxuan')]
from catalog import Catalog, emit
from folio import L, op, records
from world import routes
import wbfmt as W
import rewards19 as R
import visit_test
import paths19
import exit24_test as X
from test_supply_shop import Shop, U
from test_oso_eximp import World, TO, O, res
from protect import ROOT


def trade(folder, items):
    m = Shop(folder)
    m.run('uis_init')
    m.gold[m.P], m.free = 2000000000, 5000
    m.vars[m.money] = m.vars[m.expense] = 0
    code = m.scripts['pctf_item_allowed']
    assert code[:2] == [op(23,L,1),op(23,L+1,2)]
    code[:2] = [op(21,L),op(22,L+1)]  # Interpreter parameter convention.
    policy = {}
    for row in items:
        i, kind = row['target'], row['kind']
        m.run('uis_match',i,0)
        sale = m.regs[0]
        m.run('pctf_item_allowed',i,kind)
        allowed = m.regs[0]
        assert (sale,allowed) == (row['UIS']=='후보',row['PCTF']=='후보'), i
        m.run('pctf_item_allowed',i,kind%18+1)
        assert not m.regs[0], i
        policy[i] = sale,allowed
    assert Counter(policy.values()) == {(1,1):1050,(1,0):48,(0,1):12,(0,0):141}
    m.draw()
    for pos, x in [(0,603),(4,603),(5,191),(34,191)]:
        sel = m.slots[m.T,U.ITM+pos]+1
        m.set(sel=sel,qty=1)
        m.draw()
        start = m.resources()
        m.click('buy')
        assert '쪽' in m.draw() and m.get('cells')==0
        assert m.pos[m.button('buy')]==(x,186) and m.pos[m.button('close')]==(x+206,186)
        icons = [(m.pos[k][0],i) for k,(name,i) in m.overlays.items() if name=='icon']
        assert len(icons)==25 and sel-1 in dict((i,v) for v,i in icons)
        assert all(px<=400 if x==603 else px>=605 for px,_ in icons)
        m.click('close')
        assert m.get('sel')==sel and m.get('res')==0 and m.resources()==start
    return policy


def restore(folder, items, policy):
    vm = TO.VM(str(folder))
    world = World(vm)
    store = vm.trp[O.STORE]
    def empty():
        world.make('trp_dragon_knight', levels={'storage':2})
        vm.inv.clear()
    total = 0
    for start in range(0,len(items),75):
        empty()
        contents = {100:[100,7,1]}
        for row in items[start:start+75]:
            i, kind = row['target'], row['kind']
            vm.items[i] = (kind,100,0,5 if kind==11 else 1)
            contents[i] = [i,0,3 if kind==11 else 1]
        for k, entry in enumerate(contents.values(),10):
            vm.inv[store,k] = entry.copy()
        vm.run('oso_ei_export',1,2)
        data = vm.files['osoexport1']
        assert vm.regs[0]==0 and [data[f'i{k}'] for k in range(data['items'])]==list(contents)
        empty()
        vm.inv[store,10] = [101,0,1]
        vm.run('oso_ei_import',1,2,0)
        preview = res(vm)
        assert vm.regs[0]==0 and vm.inv=={(store,10):[101,0,1]} and not vm.g('oso_ei_done')
        vm.run('oso_ei_import',1,2,1)
        assert vm.regs[0]==0 and res(vm)==preview and vm.inv[store,10]==[101,0,1]
        expected = [v for i,v in contents.items() if i==100 or any(policy[i])]
        assert [v for k,v in sorted(vm.inv.items()) if k!=(store,10)] == expected
        assert not preview['iover'] and preview['bad']==len(contents)-len(expected)
        total += len(expected)-1
        snapshot = deepcopy(vm.inv)
        vm.run('oso_ei_import',1,2,1)
        assert vm.regs[0]==5 and vm.inv==snapshot
    assert total==1110


def credit(folder):
    R.test(folder)
    R.all_rolls(folder)
    model = R.Campaign(R.rows(folder,'triggers.txt')[47:])
    model.run(0)
    for j in range(19):
        old = model.bag.copy()
        model.run(j+1)  # retreat, loss or ally credit, no change in player count
        assert old==model.bag and model.slots[310+j]==0
        model.count[371+j] += 1
        model.space=0
        model.run(j+1)
        assert old==model.bag and model.slots[310+j]==0
        model = deepcopy(model)
        model.space=99
        model.run(j+1)
        assert len(model.bag)>len(old) and model.slots[310+j]==1
        old = model.bag.copy()
        model = deepcopy(model)
        model.run(j+1)
        assert model.bag==old
    mt = X.rows(folder,X.MT)
    assert mt[583:706]==X.rows(X.ROOT24/'a',X.MT)[583:706]
    X.boundary(mt)
    assert X.script_exits(mt,X.rows(folder,'scripts.txt'))==136
    X.verify(X.ROOT24/'a',X.RUN/'p5k')


def main(folder):
    c = Catalog()
    names = W.load_names(folder)
    out = ROOT/'build/campaign'
    rows = []
    for key,tag,count in [('items','itm',1251),('troops','trp',1310),
                          ('party_templates','pt',113),('factions','fac',49)]:
        assert len(c.map[key])==count
        for r in c.map[key]:
            assert names[tag][r['target']]==r['id']
            rows.append({'type':key, **{k:r.get(k,'') for k in
                ('source','key','target','id','ko','role','meshes','UIS','PCTF')}})
    entries = list(records(c))
    assert Counter(t for t,*_ in entries)=={1:49,2:993,3:317,4:1251}
    assert Counter(t for t,r,*_ in entries if '후예' in r['ko'])=={2:1,3:2,4:9}
    parties = Counter(r['party_id'] for r in routes(c))
    assert len(parties)==44 and parties[392]==6 and sum(parties.values())==49, parties
    emit(out/'mapping.csv',rows)
    visit_test.main(folder)
    paths19.cycle(folder,out)
    credit(folder)
    restore(folder,c.map['items'],trade(folder,c.map['items']))
    print('TX mapping 2723, folio 2610, routes 49, awards 55, UIS 1098, PCTF 1062, OSO 1110, popup L/R OK')


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    main(Path(sys.argv[1]).resolve())
