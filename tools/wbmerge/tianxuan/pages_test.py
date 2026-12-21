"""T12. Drive the integrated UIS load handler and actual buy/price scripts in memory."""
import csv
from pathlib import Path
import sys
from collections import Counter
here=Path(__file__).resolve().parent
sys.path[:0]=[str(here),str(here.parent)]
from test_uis import VM, U, IM, FACTOR, items_of, read_lines, parse_block
from protect import MOD, BASE, WORK
from catalog import check, emit


def funds():
    from oso_patch import LOG_KINDS
    data=items_of(MOD)
    vm=VM(MOD,data)
    vm.run('uis_init')
    cash,spent=[vm.N['var'].index(s) for s in ('oso_funds','oso_wk_out')]
    recorded=[]
    original=vm.run
    def collect(name,*args):
        # Check the exact call, leaving the order's activity log in memory only.
        if name=='oso_log':recorded.append(args)
        else:original(name,*args)
    vm.run=collect
    wagon=vm.N['itm'].index('itm_baggage_train')
    stone=vm.N['itm'].index('itm_stones')
    for discount,price in [(0,500),(10,450)]:
        vm.slots[vm.T,U.SLOT['disc']]=discount
        vm.run('uis_price',wagon,0)
        check((vm.regs[0],vm.regs[1])==(price,100),'wagon')
    with (WORK/'uis-discount.csv').open(encoding='utf-8-sig') as f:
        rows=[(int(r['item']),int(r['imod']),int(r['paid'])) for r in csv.DictReader(f)]
    seen=Counter()
    for i,imod,total in [(wagon,0,900),(stone,0,2),*rows]:
        kind=data[i][0]
        lock=1 if kind==1 else 2 if kind==11 and data[i][5] else 3 if kind in U.ARMS_TYPES else 0
        if not lock:continue
        seen[lock]+=1
        for k,v in dict(lock=lock,qty=2,disc=10,sel=i+1,imod=imod,pay=1,funds=1).items():
            vm.slots[vm.T,U.SLOT[k]]=v
        for available,space,result in [(total-1,2,U.RES_GOLD),(total,1,U.RES_SPACE),(total,2,U.RES_OK)]:
            vm.vars.update({cash:available,spent:13,vm.GE:77})
            vm.gold[vm.P]=17
            vm.free=space
            vm.inv.clear()
            vm.added.clear()
            recorded.clear()
            vm.run('uis_buy')
            paid=total if result==U.RES_OK else 0
            check(vm.slots[vm.T,U.SLOT['res']]==result and vm.vars[cash]==available-paid and
                  vm.vars[spent]==13+paid and vm.gold[vm.P]==17 and vm.vars[vm.GE]==77 and
                  vm.added==([(i,imod)]*2 if paid else []) and
                  recorded==([(LOG_KINDS['shop'],0,lock,paid)] if paid else []),(i,total,result,recorded))
    check(seen=={1:35,2:14,3:1016},seen)
    print('order funds, weekly expenses, callback arguments, player gold, funds and space denial',seen)


def main():
    data=items_of(MOD)
    old=VM(BASE/'module',items_of(BASE/'module'))
    old.run('uis_init')
    base=[]
    for i in range(1,3065):
        old.run('uis_match',i,0)
        # The legacy presentation and count loops exclude the pouch before matching.
        if old.regs[0] and i!=2834:base.append(i)
    with (WORK/'trade-test.csv').open(encoding='utf-8-sig') as f:
        extra=[int(r['item']) for r in csv.DictReader(f) if int(r['uis'])]
    wanted=base+extra
    vm=VM(MOD,data)
    ko=dict(row.split('|',1) for row in (MOD/'languages/ko/item_kinds.csv').read_text('utf-8-sig').splitlines() if '|' in row)
    for i,key in enumerate(vm.N['itm']):
        if key in ko:data[i]=(*data[i][:2],ko[key],*data[i][3:])
    check(len(wanted)==4098 and len(set(wanted))==4098 and 121 in base and
          vm.N['itm'].index('itm_stones') in base and 2834 not in base,('legacy policy',len(base),2834 in base))
    vm.run('uis_init')
    def update(**kwargs):
        for k,v in kwargs.items():vm.slots[vm.T,U.SLOT[k]]=v
    def get(k):return vm.slots.get((vm.T,U.SLOT[k]),0)
    vm.gold[vm.P]=10**9
    p=read_lines(str(MOD/'presentations.txt'))
    j=next(i for i,row in enumerate(p) if row.split()[:1]==[U.PRSNT])
    draw=parse_block(p[j+1].split(),1)[0]
    log=[]
    def page(n,expected):
        update(page=n,sel=0)
        vm.overlays.clear()
        vm.next_ov=0
        vm.trig(draw)
        icons=[v for k,v in vm.overlays.values() if k=='icon']
        cells=[vm.slots[vm.T,U.ITM+i] for i in range(get('cells'))]
        check(icons==cells==expected and len(cells)<=35,('page',n,icons[:2],cells[:2],expected[:2]))
        log.extend(dict(page=n+1,cell=i+1,item=t) for i,t in enumerate(cells))
    # Evaluate the full match function once for each ID, then reuse ONLY its
    # result for the exact same all-items context during the page traversal.
    answers={}
    for i in range(1,len(data)):
        vm.run('uis_match',i,0)
        answers[i]=vm.regs[0]
    check([i for i,v in answers.items() if v and i!=2834]==wanted,'sale list')
    original=vm.run
    def cached(name,*args):
        if name=='uis_match':
            check(args[0]!=2834,'pouch reached matcher')
            check(args[1:]==(0,) and not any(get(k) for k in ('lock','cat','hasq','uniq')),'match context')
            vm.regs[0]=answers[args[0]]
        else:original(name,*args)
    vm.run=cached
    for i in range(0,len(wanted),35):page(i//35,wanted[i:i+35])
    vm.run=original
    check(len(log)==4098 and get('total')==4098,'page total')
    emit(WORK/'uis-pages.csv',log)
    print('pages',len(log),log[-1],flush=True)
    for n in (0,1,117):
        page(n,wanted[n*35:n*35+35])
    # Empty, duplicate names and a boundary item in Korean.
    dup=Counter(data[i][2] for i in extra).most_common(1)[0][0]
    check(sum(data[i][2]==dup for i in extra)>1,'duplicate')
    for query in ('불화살','후예','진 군기',dup,'미등록시험품없음'):
        update(hasq=1,page=999)
        vm.strs[U.QREG]=query
        vm.run('uis_count')
        ids=[i for i in wanted if query in data[i][2]]
        check(bool(ids)==(query!='미등록시험품없음') and get('total')==len(ids) and get('page')==max(0,(len(ids)-1)//35),query)
        page(0,ids[:35])
        print('query',query,len(ids),flush=True)
    vm.strs[U.QREG]=''
    update(hasq=0,page=0,cat=0)
    for lock,ids in [(1,[i for i in wanted if data[i][0]==1]),
                     (2,[i for i in wanted if data[i][0]==11 and data[i][5]]),
                     (3,[i for i in wanted if data[i][0] in U.ARMS_TYPES])]:
        update(lock=lock)
        vm.run('uis_count')
        check(get('total')==len(ids),(lock,get('total'),len(ids)))
        page(0,ids[:35])
        n=(len(ids)-1)//35
        page(n,ids[n*35:])
        print('locks',lock,len(ids),len(set(extra)&set(ids)),flush=True)
    update(lock=0,qty=2,disc=10)
    paid=[]
    for i in extra:
        ty,_,name,price,mask,_=data[i]
        choices=[k for k in IM.SHOP_ORDER if IM.shop_allows(ty,mask,k)]
        chosen=max(choices,key=lambda k:IM.IMODS[k][2])
        unit=max(1,max(1,price*IM.IMODS[chosen][2]//100*FACTOR//100)*90//100)
        update(sel=i+1,imod=chosen)
        vm.vars[vm.GE]=77
        vm.free=2
        vm.gold[vm.P]=unit*2
        vm.added.clear()
        vm.inv.clear()
        vm.run('uis_buy')
        check(vm.added==[(i,chosen)]*2 and vm.gold[vm.P]==0 and vm.vars[vm.GE]==77
              and get('res_total')==unit*2,(i,chosen,unit,vm.added,vm.gold[vm.P]))
        paid.append(dict(item=i,imod=chosen,price=price,unit=unit,paid=unit*2))
    emit(WORK/'uis-discount.csv',paid)
    print('double purchases',len(paid),'nonzero modifiers',sum(r['imod']!=0 for r in paid))


if __name__=='__main__':
    if sys.argv[1:]!=['--funds']:main()
    funds()
