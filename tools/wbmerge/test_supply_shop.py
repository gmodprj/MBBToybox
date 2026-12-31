"""Run on a patched Complete directory. All tests are read-only."""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import wbfmt as W
import supply_shop as S
import test_uis as T
import test_qualis_stack as G
from supply_shop import U, Q


def triggers(d, name):
    rows = W.read_lines(d/'presentations.txt')
    i, = [i for i,l in enumerate(rows) if l.startswith(name+' ')]
    result = []
    for j in range(1,5 if name==U.PRSNT else 4):
        tokens = rows[i+j].split()
        ops, end = W.parse_block(tokens,1)
        assert end == len(tokens) and float(tokens[0]) == -59-j
        result.append(ops)
    return result


class Shop(T.VM):
    """Extend the UIS interpreter for the Complete input hooks and the OSO log call."""
    def __init__(self,d):
        super().__init__(d,T.items_of(d))
        self.load,self.frame,self.event,self.hover = triggers(d,U.PRSNT)
        self.ime = self.N['trp'].index('trp_tx_0917')
        self.money = self.N['var'].index('oso_funds')
        self.expense = self.N['var'].index('oso_wk_out')
        self.log = []
        self.keys = set()
        self.cache = {}
        self.extended = (self.load,self.frame,self.event)

    def match(self,ops,i):
        key = (id(ops),i)
        if key not in self.cache:
            self.cache[key] = super().match(ops,i)
        return self.cache[key]

    def run(self, name, *args):
        if name == 'oso_log':
            self.log.append(args)
            return
        super().run(name,*args)

    def block(self,ops,i,end,loc,args):
        if not any(ops is t for t in self.extended):
            return super().block(ops,i,end,loc,args)
        # Delegate whole branches to the original interpreter. Only emulate
        # additional operations in the three post-TX presentation triggers.
        while i < end:
            code,a = ops[i]
            name = self.opn(code)
            v = lambda k: self.val(a[k],loc)
            j = i + 1
            if name.startswith('try_'):
                j = self.match(ops,i)[1]+1
            if name == 'troop_set_slot' and v(0)==self.ime:
                self.slots[(self.ime,v(1))] = v(2)
            elif name == 'str_store_overlay_text':
                self.strs[a[0]] = self.texts.get(v(1),'')
            elif name == 'str_store_trim':
                self.strs[a[0]] = self.strs.get(a[1],'').strip()
            elif name == 'str_compare':
                self.put(a[0], int(self.strs.get(a[1],'') != self.strs.get(a[2],'')),loc)
            elif name == 'key_clicked':
                if v(0) not in self.keys:
                    raise T.Fail
            elif name == 'store_application_time':
                self.put(a[0],0,loc)
            else:
                super().block(ops,i,j,loc,args)
            i = j

    def set(self,**kw):
        for k,v in kw.items():
            self.slots[self.T,U.SLOT[k]] = v

    def get(self,k):
        return self.slots.get((self.T,U.SLOT[k]),0)

    def button(self,k):
        return self.slots[self.T,U.OV[k]]

    def draw(self):
        self.overlays.clear()
        self.next_ov = 0
        self.trig(self.load)
        return '\n'.join(s for t,s in self.overlays.values() if t=='text')

    def click(self,k,v=0):
        self.trig(self.event,self.button(k),v)

    def resources(self):
        return self.gold[self.P],self.vars[self.money],self.vars[self.expense],len(self.added),self.free


def shop(d):
    vm = Shop(d)
    vm.run('uis_init')
    item = vm.N['itm'].index('itm_baggage_train')
    stones = vm.N['itm'].index('itm_stones')
    vm.gold[vm.P] = vm.vars[vm.money] = 3000
    vm.vars[vm.expense] = 0
    vm.free = 10
    vm.set(sel=item+1,qty=2,disc=10,lock=2,funds=1,pay=1)
    initial = vm.resources()
    vm.draw()
    assert '900' in vm.texts[vm.button('sum')]
    first = vm.button('buy')
    assert vm.pos[first] == (820,140)
    vm.click('buy')
    assert vm.get('res') == 4 and vm.resources() == initial
    quote = vm.draw()
    assert all(s in quote for s in ('고정가 500','할인 10%','개당 450','수량 2개','기사단 자금에서 900','2100','빈칸 8칸')), quote
    if '쪽' in quote:
        # Campaign popup keeps the non-interactive grid visible, away from the first click.
        assert vm.pos[vm.button('buy')] == (603,186)
        assert vm.pos[vm.button('close')] == (809,186)
        assert vm.get('cells') == 0
    else:
        assert vm.pos[vm.button('buy')] == (400,24)
    vm.trig(vm.event, first)
    assert vm.get('res') == 4 and vm.resources()==initial
    vm.click('close')
    assert vm.get('res') == 0 and vm.resources()==initial and vm.get('sel')==item+1
    vm.set(res=4)
    vm.draw()
    vm.keys.add(1)
    vm.trig(vm.frame)
    vm.keys.clear()
    assert vm.get('res') == 0 and vm.resources()==initial
    vm.set(res=4)
    vm.draw()
    confirm = vm.button('buy')
    vm.click('buy')
    assert vm.resources()==(3000,2100,900,2,8) and vm.get('res')==1, (vm.resources(),vm.get('res'))
    assert vm.log==[(28,0,2,900)] and vm.added == [(item,0)]*2
    vm.trig(vm.event,confirm)
    assert vm.resources()==(3000,2100,900,2,8)
    vm.set(res=4,pay=0)
    assert '소지금에서 900' in vm.draw()
    vm.click('buy')
    assert vm.resources()==(2100,2100,900,4,6) and len(vm.log)==1
    # Revalidate quantity, account, item, funds, free slots and price after preview.
    for change in (dict(qty=1),dict(pay=1),dict(disc=20),dict(sel=17),dict(imod=17),
                   dict(pay=2),dict(qty=0),dict(qty=101),dict(sel=50000)):
        vm.set(res=4,pay=0,disc=10,qty=2,imod=0,sel=item+1)
        vm.draw()
        vm.set(**change)
        before = vm.resources()
        vm.click('buy')
        assert vm.resources()==before and vm.get('res')==5 and not vm.get('sel'), change
    vm.set(res=4,pay=0,disc=10,qty=2,imod=0,sel=item+1)
    vm.draw()
    vm.free = 1
    vm.click('buy')
    assert vm.get('res')==3 and len(vm.added)==4
    vm.set(res=4)
    assert '빈칸이 부족' in vm.draw() and vm.button('buy')==-1
    vm.free=10
    vm.draw()
    vm.gold[vm.P]=899
    vm.click('buy')
    assert vm.get('res')==2 and len(vm.added)==4
    vm.set(res=4)
    assert '소지금이 부족' in vm.draw() and vm.button('buy')==-1
    vm.set(pay=1)
    vm.draw()
    vm.vars[vm.money]=899
    vm.click('buy')
    assert vm.get('res')==2 and len(vm.added)==4
    vm.set(res=4)
    assert '기사단 자금이 부족' in vm.draw() and vm.button('buy')==-1
    vm.vars[vm.money]=3000
    vm.set(funds=0)
    vm.draw()
    vm.click('buy')
    assert vm.get('res')==5 and len(vm.added)==4
    print('PASS shop quote, two accounts, changed inputs, capacity, insufficient funds, repeated click, cancel/Esc')

    vm.set(lock=0,pay=0,disc=0,funds=0,res=0,sel=22,qty=1)
    vm.gold[vm.P]=2000000000
    vm.draw()
    vm.click('next')
    assert vm.get('sel')==22 and vm.get('page')==1
    vm.draw()
    vm.click('prev')
    assert vm.get('sel')==22 and not vm.get('page')
    vm.click('cat',1)
    assert not vm.get('sel')
    vm.set(cat=0,sel=22)
    vm.click('uniq',1)
    assert not vm.get('sel')
    vm.set(uniq=0,sel=22)
    vm.texts[vm.button('box')] = '  검Sword  '
    vm.click('buy')
    assert not vm.get('sel') and not vm.get('res') and vm.strs[70]=='검Sword'
    vm.set(sel=22)
    vm.slots[vm.ime,127]=1
    vm.strs[37]='  도끼Axe  '
    vm.click('buy')
    assert not vm.get('sel') and vm.strs[70]=='도끼Axe'
    vm.items[21] = (*vm.items[21][:2],'도끼AXE',*vm.items[21][3:])
    vm.draw()
    assert vm.get('total')==1 and vm.slots[vm.T,U.ITM]==21
    vm.trig(vm.event,vm.slots[vm.T,U.OVC])
    assert vm.get('sel')==22
    vm.draw()
    allowed = [m for m in U.IM.SHOP_ORDER if U.IM.shop_allows(vm.items[21][0],vm.items[21][4],m)]
    mod = allowed[-1]
    vm.click('imodbox',len(allowed)-1)
    vm.draw()
    assert vm.get('imod') == mod
    vm.run('uis_price',21,mod)
    unit=vm.regs[0]
    assert str(unit) in vm.texts[vm.button('sum')]
    assert (str(unit) in [t for k,t in vm.overlays.values() if k=='text'])
    vm.trig(vm.hover,vm.slots[vm.T,U.OVC],0)
    assert vm.details[-1]==(21,mod,T.FACTOR),vm.details[-1]
    vm.trig(vm.hover,vm.button('bigicon'),0)
    assert vm.details[-1]==(21,mod,T.FACTOR)
    vm.set(sel=23)
    vm.trig(vm.hover,vm.slots[vm.T,U.MSH],0)
    assert vm.details[-1]==(21,T.FACTOR)
    vm.set(sel=22)
    vm.click('qtybox',2)
    vm.click('buy')
    assert vm.get('res') == 4
    assert str(unit*2) in vm.draw()
    vm.click('buy')
    assert vm.added[-2:]==[(21,mod)]*2
    print('PASS mixed Korean/English search, visible text, IME buffer, page selection, filters, grid price and modifier')

    vm.set(hasq=0,cat=0,uniq=0,imod=0,disc=0,qty=1)
    before=vm.resources()
    for k,op in enumerate(vm.scripts['uis_match'][4:18]):
        assert op[0] & 0x80000000
        for i in (op[1][1],op[1][2]-1):
            vm.set(sel=i+1,res=0)
            vm.run('uis_buy')
            assert vm.resources()==before and vm.get('res')==5,(k,i)
    for i in (0,vm.N['itm'].index(Q.POUCH),len(vm.items)):
        vm.set(sel=i+1,res=0)
        vm.run('uis_buy')
        assert vm.resources()==before and vm.get('res')==5
    vm.set(sel=22,lock=1)
    vm.run('uis_buy')
    assert vm.resources()==before and vm.get('res')==5
    vm.set(lock=0,sel=3147)
    vm.run('uis_buy')
    assert vm.added[-1]==(3146,0)
    old = T.FACTOR
    try:
        for factor in (1,130,20000):
            T.FACTOR=factor
            for disc in (0,13,99,100):
                vm.set(disc=disc)
                for i in (item, stones, 1771):
                    for m,(_,_,pct,_) in enumerate(U.IM.IMODS):
                        vm.run('uis_price',i,m)
                        base = 500 if i==item else max(1,vm.items[i][3]*pct//100*factor//100)
                        assert vm.regs[0]==max(1,base*(100-disc)//100),(factor,disc,i,m,vm.regs)
        vm.set(disc=0,sel=1772,imod=17,qty=100,res=4)
        assert '한도 초과' in vm.draw() and vm.button('buy')==-1
        vm.run('uis_totals')
        assert '한도 초과' in vm.texts[vm.button('sum')]
        before=vm.resources()
        vm.run('uis_buy')
        assert vm.resources()==before
    finally:
        T.FACTOR=old
    print('PASS 14 P6 exclusion ranges, TX purchase, lock, marker, minimum and fixed prices, 1548 prices, overflow')


def pouch(d):
    load, frame, event = triggers(d,Q.PRSNT)
    vm = G.VM(d)
    gem, token = vm.itm[Q.GEM], vm.itm[Q.POUCH]

    def reset(inside, loose=0, kept=0, fill=0):
        vm.vars.clear()
        vm.inv.clear()
        vm.pslots.clear()
        vm.msgs.clear()
        vm.overlays.clear()
        vm.s('qgp_version',1)
        vm.s('qgp_pouch',inside)
        vm.s('qgp_kept',kept)
        vm.put_items(gem,loose)
        vm.put_items(token,int(inside>0))
        vm.put_items(vm.itm['itm_bread'],fill)
        vm.regs.update({0:444,1:111,2:222})

    def state():
        return vm.g('qgp_pouch'),vm.count(gem),vm.g('qgp_kept'),vm.count(token)

    def total():
        vm.run('qgp_count')
        return vm.regs[0]

    reset(5,2,2,G.CAP-6)
    vm.ops(load)
    text=' '.join(str(v[1]) for v in vm.overlays.values())
    assert ('총 7개, 주머니 5개, 낱개 2개' in text and '빈칸 3칸, 최대 3개' in text
            and '주머니부터' in text and '자동으로 넣지' in text),text
    assert vm.duration>0 and not vm.closed
    assert vm.overlays[vm.g('qgp_ov_box')][1:]==[(1,4),1]
    for cancel in ('cancel','esc'):
        vm.ops(load)
        ok=vm.g('qgp_ov_ok')
        vm.ops(event,vm.g('qgp_ov_box'),2)
        if cancel=='cancel':
            vm.ops(event,vm.g('qgp_ov_cancel'))
        else:
            # Run the emitted body of the Esc branch, bypassing only the key predicate.
            assert G.REV[frame[1][0]]=='key_clicked' and frame[1][1]==[1]
            vm.ops(frame[2:-1])
        vm.ops(event,ok)
        assert state()==(5,2,2,1) and vm.closed
    for n in (0,1,2):
        vm.ops(load)
        vm.ops(event,vm.g('qgp_ov_box'),n)
        ok=vm.g('qgp_ov_ok')
        vm.ops(event,ok)
        vm.ops(event,ok)
        done = (0,1,3)[n]
        assert state()==(5-done,2+done,2+done,1) and total()==7
    vm.ops(load)
    assert vm.g('qgp_ov_ok')==vm.g('qgp_ov_box')==-1
    vm.run('qgp_take_out',9)
    assert total()==7 and state()==(2,5,5,1)
    reset(5,4,2)
    for name,n in [('qgp_take',10),('qgp_take',-2),('qgp_give',-1),('qgp_take_out',-1),
                   ('qgp_give',0),('qgp_take',0),('qgp_take_out',0)]:
        vm.run(name,n)
        assert state()==(5,4,2,1) and not vm.msgs
    vm.run('qgp_take',6)
    assert state()==(1,2,2,1)
    vm.run('qgp_take',2)
    assert state()==(0,1,1,0)
    vm.run('qgp_give',3)
    vm.run('qgp_take',4)
    assert state()==(0,0,0,0)
    assert [vm.regs[i] for i in range(3)]==[444,111,222]
    reset(5)
    vm.run('qgp_take_out',5)
    vm.run('qgp_init')
    assert state()==(0,5,5,0)
    # Simulate a capacity estimate that overstates actual success by two.
    reset(5,fill=G.CAP-2)
    vm.free = lambda troop=None: 3
    vm.run('qgp_take_out',3)
    del vm.free
    assert state()==(4,1,1,1)
    vm.run('qgp_take',1)
    vm.run('qgp_give',2)
    assert total()==6
    print('PASS pouch total/limit, no space, inaccurate capacity, 0/1/all, cancel/Esc/double event, no-op, priority and register safety')

    for rolls in ([0,19,20,99],list(range(100)),[19]*7,[20]*7,[]):
        reset(len(rolls),2,2)
        vm.rolls=list(rolls)
        vm.pslots[77,109]=3
        vm.run('qgp_loot_pouch',77)
        lost=sum(r<20 for r in rolls)
        assert not vm.rolls and vm.pslots[77,109]==(3+lost)%5
        assert sum(vm.pslots.get((77,110+i))==gem for i in range(5))==min(5,lost)
        assert state()==(len(rolls)-lost,2,2,0)
        saved=(vm.vars.copy(),vm.slots(vm.P).copy())
        vm.run('qgp_sync')
        expected=state()
        vm.vars,vm.inv=saved[0],{vm.P:saved[1]}
        vm.run('qgp_init')
        assert state()==expected and total()==len(rolls)+2-lost
    print('PASS individual 20% loss (0..99), cyclic loot, all/none, saved variable + inventory replay')


def preserved(d):
    base = Path(__file__).resolve().parents[2]/'build'/'supply'/'base'
    names = W.load_names(d)
    assert names['prsnt'][82:84]==[U.PRSNT,Q.PRSNT]
    assert [k for k in names['qstr'] if k.startswith(S.PREFIX)]==[S.PREFIX+k for k in S.WORDS]
    if not (base/'scripts.txt').exists():
        print('SKIP reference comparison: supply/base unavailable')
        return
    old = W.load_names(base)
    for kind in ('qstr','prsnt','var','script','itm','trp'):
        assert names[kind][:len(old[kind])]==old[kind],kind
    quick = W.read_lines(base/'quick_strings.txt')[1:-1]
    assert W.read_lines(d/'quick_strings.txt')[1:1+len(quick)]==quick
    for filename in ('scripts.txt','presentations.txt'):
        before,after = [W.read_lines(p/filename) for p in (base,d)]
        for i,line in enumerate(before):
            if line.startswith(('pctf_','prsnt_pctf_')):
                length=1 if filename=='scripts.txt' else int(line.split()[-1])
                assert before[i:i+1+length]==after[i:i+1+length],line
    print('PASS original ID prefixes, original quick strings, PCTF scripts and presentations')


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('assertions required')
    directory=Path(sys.argv[1])
    preserved(directory)
    pouch(directory)
    shop(directory)
