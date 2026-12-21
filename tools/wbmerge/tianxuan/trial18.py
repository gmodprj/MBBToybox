"""1.8 fresh profile, backup and recovery, using the audited 1.6 checks."""
from pathlib import Path
import sys,shutil
sys.path.insert(0,str(Path(__file__).resolve().parent))
import trial16 as t
from protect import GAME,BASE,WORK,LIVE,MOD,inventory,check,read,save,sha,main
t.NAME='TX_Test_02'
t.TARGET=GAME/'Modules'/t.NAME
t.SAFE=BASE/'trial18'
t.RUN=WORK/'trial18'
RUN,SAFE,TARGET=t.RUN,t.SAFE,t.TARGET
t.MOD=RUN/'ready'
source=dict(read(BASE/'module.json'),**read(WORK/'p5e/manifest.json'))
def expected():
    return read(RUN/'expected.json')
t.baseline=expected

def profile(doc):
    for p,k in zip(t.paths(doc),['profile','wse']):
        check(inventory(p.parent/'TX_Test_01'),read(WORK/'trial16/reload2'/(k+'.json')))

def prepare(doc):
    if any(p.exists() or p.is_symlink() or p.is_junction() for p in [RUN,SAFE,TARGET,*t.paths(doc)]):
        raise ValueError('new trial required')
    profile(doc)
    check(inventory(GAME,t.LOGS),read(BASE/'trial16/logs.json'))
    SAFE.mkdir()
    RUN.mkdir()
    shutil.copy2(BASE/'profile/rgl_config.ini',SAFE/'rgl_config.ini')
    for k in read(BASE/'trial16/logs.json'):
        dest=SAFE/'logs'/k
        dest.parent.mkdir(parents=True,exist_ok=True)
        shutil.copy2(GAME/k,dest)
    log=inventory(SAFE/'logs')
    check(log,read(BASE/'trial16/logs.json'))
    save(SAFE/'logs.json',log)
    ini=(SAFE/'rgl_config.ini').read_bytes()
    assert ini.count(b'bBackupOnExit=true')==1 and b'sStoragePath=\r\n' in ini
    (RUN/'test.ini').write_bytes(ini.replace(b'bBackupOnExit=true',b'bBackupOnExit=false'))
    main(doc,False)
    check(inventory(MOD),source)
    print('verified p5e',flush=True)
    shutil.copytree(MOD,t.MOD,symlinks=True)
    check(inventory(t.MOD),source)
    save(RUN/'original.json',source)
    print('clean copy ready')

def config(doc,restore):
    path=doc/'Mount&Blade Warband WSE2/rgl_config.ini'
    orig=SAFE/'rgl_config.ini'
    assert sha(orig)==read(BASE/'profile.json')['rgl_config.ini']
    if sha(path)==sha(orig):
        print('original config intact')
        return
    a,b=orig.read_bytes().splitlines(keepends=True),path.read_bytes().splitlines(keepends=True)
    assert len(a)==len(b)
    diff=[(x,y) for x,y in zip(a,b) if x!=y]
    print('differences',diff,flush=True)
    assert all(x.partition(b'=')[0]==y.partition(b'=')[0] in (b'fBattleSize',b'bMaximized') for x,y in diff)
    if restore:
        assert path.resolve()==path and path.stat().st_nlink==1
        copy=RUN/('changed-'+sha(path)+'.ini')
        if not copy.exists():shutil.copy2(path,copy)
        assert sha(copy)==sha(path)
        shutil.copy2(orig,path)
        assert sha(path)==sha(orig)

if __name__=='__main__':
    doc=Path(sys.argv[1])
    cmd=sys.argv[2]
    if cmd=='prepare':prepare(doc)
    elif cmd=='stage':
        if any(p.exists() or p.is_symlink() or p.is_junction() for p in [TARGET,*t.paths(doc)]):
            raise ValueError('trial name already in use')
        check(inventory(GAME,t.LOGS),read(SAFE/'logs.json'))
        check(inventory(SAFE/'logs'),read(SAFE/'logs.json'))
        check(read(RUN/'ready.json'),expected())
        if (TARGET.resolve()!=TARGET or TARGET!=GAME/'Modules'/'TX_Test_02' or
            t.MOD.resolve()!=t.MOD or t.MOD!=RUN/'ready' or RUN.resolve()!=RUN):
            raise ValueError(TARGET)
        t.MOD.rename(TARGET)
        t.verify(TARGET)
    elif cmd=='collect':
        t.collect(doc,sys.argv[3])
        config(doc,False)
    elif cmd=='restore':t.restore(sys.argv[3])
    elif cmd=='config':config(doc,True)
    elif cmd=='archive':
        dst=RUN/t.NAME
        if TARGET.resolve()!=TARGET or dst.resolve()!=dst or dst.exists() or TARGET.parent!=GAME/'Modules':raise ValueError(TARGET)
        t.verify(TARGET)
        TARGET.rename(dst)
    elif cmd=='post':
        assert not TARGET.exists()
        t.verify(RUN/t.NAME)
        profile(doc)
        check(inventory(GAME,t.LOGS),read(SAFE/'logs.json'))
        main(doc,False)
    else:raise ValueError(cmd)
