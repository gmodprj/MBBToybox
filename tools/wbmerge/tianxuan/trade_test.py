"""T12/T14. Exercise the assembled UIS and PCTF operations without file I/O in game."""
from pathlib import Path
import sys
here=Path(__file__).resolve().parent
sys.path[:0]=[str(here),str(here.parent)]
import test_uis as u
from protect import MOD
from catalog import Catalog,WORK,check,emit
from folio import L,op
from shop import LIMIT


def main():
    c=Catalog()
    m=str(MOD)
    items=u.items_of(m)
    vm=u.VM(m,items)
    vm.run('uis_init')
    vm.gold[0]=2000000000
    vm.free=5000
    s=vm.scripts['pctf_item_allowed']
    check(s[:2]==[op(23,L,1),op(23,L+1,2)],'parameter convention')
    # UIS interpreter only has the two dedicated parameter opcodes.
    s[:2]=[op(21,L),op(22,L+1)]
    wanted=[]
    result=[]
    for i in range(1,LIMIT):
        if i==2834:continue
        vm.run('uis_match',i,0)
        sale=vm.regs[0]
        if sale:wanted.append(i)
        if i<3065:continue
        r=c.map['items'][i-3065]
        check(sale==int(r['UIS']=='후보'),('uis',i))
        a=r['kind']
        vm.run('pctf_item_allowed',i,a)
        allowed=vm.regs[0]
        check(allowed==int(r['PCTF']=='후보'),('pctf',i))
        vm.run('pctf_item_allowed',i,a%18+1)
        check(vm.regs[0]==0,('wrong type',i))
        vm.slots[vm.T,208]=i+1
        start=vm.gold[0]
        vm.added.clear()
        vm.run('uis_buy')
        paid=start-vm.gold[0]
        check(vm.added==([(i,0)] if sale else []) and paid==(items[i][3]*u.FACTOR//100 if sale else 0),
              ('buy',i,vm.added,paid))
        result.append(dict(source=i-3065,item=i,ko=r['ko'],kind=a,uis=sale,paid=paid,pctf=allowed,
                           page=(len(wanted)-1)//35+1 if sale else '',cell=(len(wanted)-1)%35+1 if sale else '',
                           test='T12 T14 모의 / 가격 계수 '+str(u.FACTOR)))
    vm.run('uis_count')
    check(len(wanted)==vm.regs[0]==4098,'count')
    for gold,free in [(0,1),(5000000,0)]:
        vm.gold[0]=gold
        vm.free=free
        vm.slots[vm.T,208]=4047
        vm.added.clear()
        vm.run('uis_buy')
        check(not vm.added and vm.gold[0]==gold,'failed purchase')
    emit(WORK/'trade-test.csv',result)
    print(len(result),sum(r['uis'] for r in result),sum(r['pctf'] for r in result),'OK')


if __name__=='__main__':main()
