"""Release four existing Warband tables only after regenerating the tested patch."""
from pathlib import Path
from tempfile import TemporaryDirectory
import shutil
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import supply_release as S
from supply_release import lineage, require, files, sha, save, check, read, idle, GAME, LIVE, TARGET
from campaign_trial import WORK, BK, CAND, QA, QA_KEYS, W
import campaign_dfes
import campaign_dpl
import campaign_nfr
import campaign_tx
import campaign_readability
import campaign_fort
import campaign_ptw
import campaign_routes

BASE = WORK/'base'
TABLES = ('quick_strings.txt','scripts.txt','presentations.txt','menus.txt')
PIN = '8ee47fccb05b5e06b72cd7b0c4132ed5063a514e6126485ce8b1305d85c7e984'
LOG = WORK/'runtime/rgl_log.txt'


def baseline():
    before = read(BK/'module.json')
    require(lineage.digest(before)==PIN,'wrong release')
    check(before,read(S.BK/'after.json'))
    return before


def protected():
    S.protected()
    check(read(S.BK/'profile.json'),read(BK/'profile.json'))
    require(sha(GAME/'mb_warband_wse2_x64.exe')==read(BK/'version.json')['exe'],'WSE2')


def reproduce():
    before = baseline()
    tables = {k:v for k,v in before.items() if '/' not in k and k.endswith('.txt')}
    require(len(tables)==34 and WORK.resolve()==WORK,'work area')
    check(files(BASE),tables)
    with TemporaryDirectory(dir=WORK) as tmp:
        new = Path(tmp)/'candidate'
        shutil.copytree(BASE,new)
        for patch in (campaign_dfes,campaign_dpl,campaign_nfr,campaign_tx,
                      campaign_readability,campaign_fort,campaign_ptw,campaign_routes):
            patch.apply(new)
        require(lineage.ids(BASE)==lineage.ids(new),'number or name changed')
        result = files(new)
        delta = {k:v for k,v in result.items() if tables[k]!=v}
        require(set(result)==set(tables) and set(delta)==set(TABLES),delta)
        if not CAND.exists():
            new.rename(CAND)
        check(files(CAND),result)
        return delta


def trial():
    require(QA.resolve()==QA and not (GAME/'Modules'/QA.name).exists(),'trial location')
    require(sha(WORK/'runtime/mb_warband_wse2_x64.exe')==read(BK/'version.json')['exe'],'trial exe')
    # The fixture appends scripts and changes only the two QA menu bodies.
    for key in ('scripts.txt','menus.txt'):
        a,b = [W.read_lines(folder/key) for folder in (CAND,QA)]
        if key=='scripts.txt':
            require(int(b[1])==int(a[1])+3 and b[0]==a[0] and a[2:]==b[2:len(a)]
                    and b[len(a)::2][:3]==[k+' -1' for k in QA_KEYS],key)
        else:
            rows = {i for i,x in enumerate(a) if x.startswith(('menu_start_game_0 ','menu_camp '))}
            diff = {i for i,(x,y) in enumerate(zip(a,b,strict=True)) if x!=y}
            require(len(rows)==2 and diff==rows|{i+1 for i in rows},key)
    for f in CAND.glob('*.txt'):
        if f.name not in ('scripts.txt','menus.txt'):
            require(sha(f)==sha(QA/f.name),f.name)
    log = LOG.read_bytes()
    require(all(x in log for x in (b'--module Campaign_QA ',br'EFFECT file=Modules\Campaign_QA',
            b'Loading module resource order_equipment',b'Launching game...',b'Closing log file'))
            and not any(x in log.upper() for x in (b'SCRIPT ERROR',b'ERROR:',b'EXCEPTION_ACCESS')), 'trial log')
    return sha(LOG)


def install():
    idle()
    require(not (BK/'after.json').exists(),'already installed')
    before = baseline()
    patch = reproduce()
    check(read(WORK/'passed.json'),patch|{'log':trial()})
    check(files(BK/'module'),before)
    check(files(BK/'profile'),read(BK/'profile.json'))
    check(files(TARGET),before)
    protected()
    shutil.copyfile(LOG,BK/'trial.log')
    save(BK/'patch.json',patch)
    idle()
    written = []
    try:
        for key in TABLES:
            p = TARGET/key
            require(p.resolve()==p and p.stat().st_nlink==1 and sha(p)==before[key],p)
            written.append(key)
            shutil.copyfile(CAND/key,p)
            require(sha(p)==patch[key],key)
        result = files(TARGET)
        check(result,before|patch)
        protected()
        save(BK/'after.json',result)
    except BaseException:
        for key in reversed(written):
            shutil.copyfile(BK/'module'/key,TARGET/key)
        check(files(TARGET),before)
        raise
    print('Released',len(result),'protected',len(read(BK/'profile.json')))


if __name__=='__main__':
    require(__debug__,'Run without -O')
    if sys.argv[1:]==['stage']:
        print(reproduce())
    elif sys.argv[1:]==['install']:
        install()
    elif sys.argv[1:]==['verify-live']:
        expected = baseline()|reproduce()
        check(read(BK/'after.json'),expected)
        if (BK/'final.json').exists():
            import campaign_slots
            first, patch = campaign_slots.stage()
            check(first,expected)
            expected.update(patch)
            check(read(BK/'final.json'),expected)
            if (BK/'contrast.json').exists():
                _, patch = campaign_slots.edge()
                expected.update(patch)
                check(read(BK/'contrast.json'),expected)
        check(files(TARGET),expected)
        protected()
        print('Verified installed module and protected files')
    else:
        raise SystemExit('campaign_release.py stage | install | verify-live')
