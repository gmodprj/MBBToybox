"""Validate a staged candidate. Keep every run in a separate evidence directory."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from candidate19 import *
import audit, people, trade_test, pages_test, equip_pages_test, storage_test, test19, rewards19, sets19
def main(root):
    newer = root in (RUN/'p5k',RUN/'p5l')
    assert not sys.flags.optimize and (newer or root in (RUN/'final/p5g',RUN/'final/p5h',WORK/'p5g',WORK/'p5h'))
    assert root.resolve()==root and RUN.resolve()==RUN
    mod=(RUN/'cleanK' if newer else RUN)/'engine/Modules'/TEST
    m=read(root/'manifest.json')
    assert fast(mod)=={**read(BASE/'module.json'),**m}
    out=RUN/('checks-'+('final-' if root.parent==RUN/'final' else '')+root.name)
    out=next(p for i in range(100) if not (p:=out.with_name(out.name+'-'+str(i))).exists())
    (out/root.name).mkdir(parents=True)
    save(out/root.name/'manifest.json',m)
    for module in [audit,people,trade_test,pages_test,equip_pages_test,storage_test]:
        module.MOD=mod
        module.WORK=out
    sys.argv=['audit','--p3','--complete']
    audit.main()
    test19.callback_test(root)
    test19.dialogs(root)
    rewards19.test(root)
    import armor19,extra19,immunity19,xingtian19,spells19,paths19
    test19.callback_test(OLD,True)
    test19.dialogs(OLD,True)
    immunity19.test(root)
    xingtian19.test(root)
    rewards19.all_rolls(root)
    rewards19.dependencies(out)
    spells19.main(root,out)
    paths19.paths(out)
    paths19.cycle(root,out)
    extra19.verify(root,out)
    armor19.test(root,out)
    sets19.RUN=out
    sets19.compare()
    trade_test.main()
    pages_test.main()
    pages_test.funds()
    equip_pages_test.main()
    storage_test.main(root.name)
    print('1.9 isolated checks complete')
if __name__=='__main__':main(WORK/sys.argv[1])
