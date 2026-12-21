"""Approved P5 T13/14/16 trial. No writes to Complete, saves or the old profile."""
import sys
import shutil
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from protect import GAME, MOD, WORK, BASE, TEST, sha, read, save, inventory, check, main

NAME='TX_Test_01'
TARGET=GAME/'Modules'/NAME
LOGS=['rgl_log.txt','mb_warband_wse2_x64_d3d9.log','Logs']
SAFE=BASE/'trial16'
RUN=WORK/'trial16'


def paths(doc):
    home=doc/'Mount&Blade Warband WSE2'
    return [home/NAME,home/'WSE'/NAME]


def baseline():
    return dict(read(BASE/'module.json'),**read(WORK/'p5a/manifest.json'))


def verify(path):
    if path.resolve()!=path or path.is_junction() or path.is_symlink():
        raise ValueError(path)
    check(inventory(path),baseline())
    print(path.name,len(baseline()),'verified',flush=True)


def prepare(doc):
    if any(p.exists() or p.is_symlink() or p.is_junction() for p in [SAFE,RUN,TARGET,*paths(doc)]):
        raise ValueError('new paths required')
    RUN.mkdir()
    SAFE.mkdir()
    current=inventory(GAME,LOGS)
    for k in current:
        dst=SAFE/'logs'/k
        dst.parent.mkdir(parents=True,exist_ok=True)
        shutil.copy2(GAME/k,dst)
    check(inventory(SAFE/'logs'),current)
    save(SAFE/'logs.json',current)
    shutil.copy2(WORK/'trial.ini',SAFE/'trial.ini')
    ini=(SAFE/'trial.ini').read_bytes()
    if ini.count(b'bBackupOnExit=true')!=1 or b'sStoragePath=\r\n' not in ini:
        raise ValueError('unexpected config')
    (RUN/'test.ini').write_bytes(ini.replace(b'bBackupOnExit=true',b'bBackupOnExit=false'))
    main(doc,False)
    verify(MOD)
    print('trial prepared',flush=True)


def stage(doc):
    if any(p.exists() or p.is_symlink() or p.is_junction() for p in [TARGET,*paths(doc)]):
        raise ValueError('trial name in use')
    if TARGET.resolve()!=TARGET or GAME.resolve()!=GAME:raise ValueError(TARGET)
    check(inventory(GAME,LOGS),read(SAFE/'logs.json'))
    check(inventory(SAFE/'logs'),read(SAFE/'logs.json'))
    if not (RUN/'ready.json').exists():raise ValueError('preflight')
    check(read(RUN/'ready.json'),baseline())
    shutil.copytree(MOD,TARGET,symlinks=True)
    verify(TARGET)


def collect(doc,n):
    if n not in ('first','initial','reload1','reload2','last','failed'):raise ValueError(n)
    out=RUN/n
    out.mkdir()
    for k in LOGS[:2]:
        shutil.copy2(GAME/k,out/k)
    lines=(out/'rgl_log.txt').read_text('utf8',errors='replace').splitlines()
    if not any('--module '+NAME in l for l in lines) or 'Closing log file' not in lines[-1]:
        raise ValueError('wrong session or game still running')
    import re
    from collections import Counter
    def issues(a):
        return Counter(l.split(' - ',1)[-1].replace(NAME,TEST) for l in a if re.search('WARNING|ERROR|failed|unable',l,re.I))
    old=(WORK/'p1/new.log').read_text('utf8',errors='replace').splitlines()
    print('additional log issues',(issues(lines)-issues(old)).most_common(12))
    print([l for l in lines if re.search('sav(e|ing)|loading game|closing log',l,re.I)][-12:])
    for p,k in zip(paths(doc),['profile','wse']):
        info=inventory(p) if p.exists() else {}
        save(out/(k+'.json'),info)
        print(k,list(info)[:12])
    after=inventory(GAME,LOGS)
    old=read(SAFE/'logs.json')
    newlogs=after.keys()-old.keys()
    missing=old.keys()-after.keys()
    check({k:v for k,v in after.items() if k in old and k.startswith('Logs/')},
          {k:v for k,v in old.items() if k in after and k.startswith('Logs/')})
    if len(newlogs)>1 or len(missing)>len(newlogs):raise ValueError('unexpected rotation')
    for k in newlogs:
        if not re.fullmatch(r'Logs/rgl_log_21\.12\.2026_[0-9.]+\.txt',k) or after[k]!=sha(out/LOGS[0]):
            raise ValueError(k)
    for k in missing:
        if not k.startswith('Logs/rgl_log_'):raise ValueError(k)
    print('rotation',newlogs,missing)
    save(out/'after.json',after)


def restore(n):
    old=read(SAFE/'logs.json')
    check(inventory(SAFE/'logs'),old)
    if n not in ('initial','reload1','reload2','last','failed'):raise ValueError(n)
    after=read(RUN/n/'after.json')
    check(inventory(GAME,LOGS),after)
    for k in after.keys()-old.keys():
        path=GAME/k
        dest=RUN/n/'rotated.txt'
        if (path.resolve().parent!=GAME/'Logs' or path.resolve()!=path or dest.exists()
            or dest.resolve()!=dest or sha(path)!=sha(RUN/n/LOGS[0])):raise ValueError(k)
        path.rename(dest)
    for k in old.keys()-after.keys():
        if (GAME/k).resolve().parent!=GAME/'Logs' or (GAME/k).exists():raise ValueError(k)
        shutil.copy2(SAFE/'logs'/k,GAME/k)
    for k in LOGS[:2]:
        if sha(GAME/k)!=sha(RUN/n/k):raise ValueError(k)
        shutil.copy2(SAFE/'logs'/k,GAME/k)
    check(inventory(GAME,LOGS),old)
    print('restored logs',len(old))


if __name__=='__main__':
    doc=Path(sys.argv[1])
    action=sys.argv[2]
    if action=='prepare':
        prepare(doc)
        save(RUN/'ready.json',baseline())
    elif action=='stage':stage(doc)
    elif action=='collect':collect(doc,sys.argv[3])
    elif action=='restore':restore(sys.argv[3])
    elif action=='check':verify(TARGET)
    elif action=='post':
        if TARGET.exists():raise ValueError('trial not archived')
        verify(RUN/NAME)
        main(doc,False)
        check(inventory(GAME,LOGS),read(SAFE/'logs.json'))
    else:raise ValueError(action)
