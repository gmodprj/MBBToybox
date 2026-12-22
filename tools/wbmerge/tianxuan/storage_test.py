"""P5 T12/14/16. OSO storage import, preview and trade policy, all in memory."""
import sys
import csv
from pathlib import Path
from collections import Counter

here=Path(__file__).resolve().parent
sys.path[:0]=[str(here),str(here.parent)]
from test_oso_eximp import World, TO, O, res
from catalog import WORK, check, emit
from protect import MOD, read, sha


def main(version):
    check(version in ('p5c','p5e','p5g','p5h','p5k','p5l','p6'),'candidate')
    check(sha(MOD/'scripts.txt')==read(WORK/version/'manifest.json')['scripts.txt'],'runtime version')
    with (WORK/'trade-test.csv').open(encoding='utf-8-sig') as f:
        data={int(r['item']):r for r in csv.DictReader(f)}
    check(sorted(data)==list(range(3065,4316)),'catalog')
    labels=Counter((r['uis'],r['pctf']) for r in data.values())
    check(labels=={('1','1'):1050,('0','0'):141,('1','0'):48,('0','1'):12},labels)
    vm=TO.VM(str(MOD))
    world=World(vm)
    store=vm.trp[O.STORE]
    tests=[]
    # Model a blank storage page with a preexisting occupied first cell on import.
    def empty():
        world.make('trp_dragon_knight',levels={'storage':2})
        vm.inv.clear()
    for start in range(3065,4316,75):
        batch=list(range(start,min(4316,start+75)))
        empty()
        originals={100:[100,7,1]}
        for i in batch:
            r=data[i]
            stack=int(r['kind'])==11
            vm.items[i]=(int(r['kind']),100,0,5 if stack else 1)
            originals[i]=[i,0,3 if stack else 1]
        for k,value in enumerate(originals.values(),10):
            vm.inv[store,k]=value.copy()
        vm.run('oso_ei_export',1,2)
        check(vm.regs[0]==0,'export')
        file=vm.files['osoexport1']
        check(file['nitm']==4316 and file['items']==len(originals)
              and [file[f'i{k}'] for k in range(file['items'])]==list(originals),'exported IDs')
        empty()
        vm.inv[store,10]=[101,0,1]
        vm.run('oso_ei_import',1,2,0)
        preview=res(vm)
        check(vm.regs[0]==0 and vm.inv=={(store,10):[101,0,1]} and not vm.g('oso_ei_done'),'preview')
        vm.run('oso_ei_import',1,2,1)
        result=res(vm)
        check(vm.regs[0]==0 and result==preview and not result['iover'] and
              vm.inv[store,10]==[101,0,1],'apply')
        actual=[v for k,v in sorted(vm.inv.items()) if k!=(store,10)]
        expected=[100]+[i for i in batch if data[i]['pctf']=='1' or version!='p5c' and data[i]['uis']=='1']
        check(actual==[originals[i] for i in expected] and result['items']==len(expected)
              and result['bad']==len(originals)-len(expected),(start,result,actual[:4],expected[:4]))
        vm.run('oso_ei_import',1,2,1)
        check(vm.regs[0]==5,'duplicate import')
        for i in batch:
            tests.append(dict(item=i,ko=data[i]['ko'],uis=data[i]['uis'],pctf=data[i]['pctf'],
                              restored=int(i in expected),batch=start))
    emit(WORK/(version+'-storage.csv'),tests)
    print(version,'records',len(tests),'restored',sum(r['restored'] for r in tests),
          'skipped sale items',sum(r['uis']=='1' and not r['restored'] for r in tests))


if __name__=='__main__':main(sys.argv[1])
