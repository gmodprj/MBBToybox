"""Build isolated 1.9 outputs and verify before staging a workspace-only runtime."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from patch19 import *
import battle19, mesh19
from protect import RUNTIME, TEST, GAME
import os

def fast(path):
    assert path.resolve()==path
    result={}
    for root,dirs,files in os.walk(path):
        folder=Path(root)
        for k in dirs:
            p=folder/k
            assert not p.is_symlink() and not p.is_junction()
        for k in files:
            p=folder/k
            assert not p.is_symlink() and p.stat().st_nlink==1
            result[p.relative_to(path).as_posix()]=sha(p)
    return result

def candidate(dest):
    manifest=build(dest)
    evidence=mesh19.fix(dest)
    print('assets',len(evidence['body_weights']),len(evidence['horse_weights']),flush=True)
    evidence['triggers']=battle19.install(dest)
    updated=fast(dest)
    delta={k for k in updated if updated[k]!=manifest.get(k)}
    assert delta=={'scripts.txt','conversation.txt','Resource/tx_meshes_0.brf','Resource/tx_meshes_1.brf',
                   'sounds.txt','particle_systems.txt','mission_templates.txt','triggers.txt','scene_props.txt',
                   'quick_strings.txt',*('Sounds/tx_kafei_xingtian_'+r for r in ['jineng.ogg','taunt1.mp3','taunt2.mp3'])},delta
    save(dest/'manifest.json',updated)
    save((dest.parent if dest.parent==RUN/'final' else RUN)/(dest.name+'-audit.json'),dict(evidence,delta={k:updated[k] for k in sorted(delta)}))
    print('candidate',dest.name,len(updated),flush=True)

def stage(src):
    target=RUN/'engine'
    assert not target.exists() and target.resolve()==target
    assert sha(RUNTIME/'mb_warband_wse2_x64.exe')==read(BASE/'version.json')['exe']
    assert not any(p.is_symlink() or p.is_junction() for p in RUNTIME.iterdir())
    shutil.copytree(RUNTIME,target,ignore=lambda p,n:['Modules','Logs','Dumps','rgl_log.txt'] if Path(p)==RUNTIME else [],symlinks=True)
    for name in ['Logs','Dumps']:(target/name).mkdir()
    mod=target/'Modules'/TEST
    shutil.copytree(BASE/'module',mod,symlinks=True)
    assert fast(mod)==read(BASE/'module.json')
    apply_candidate(src,mod)
    ini=(WORK/'trial.ini').read_bytes()
    assert b'bWindowed=true' in ini and b'bMaximized=false' in ini
    (RUN/'trial.ini').write_bytes(ini.replace(b'bBackupOnExit=true',b'bBackupOnExit=false'))
    print('workspace staged',flush=True)

def apply_candidate(src,mod):
    assert mod==RUN/'engine/Modules'/TEST and mod.resolve()==mod
    data=read(src/'manifest.json')
    assert src.resolve()==src and src.is_relative_to(WORK)
    for k,h in data.items():
        p=mod/k
        assert p.resolve()==p and p.is_relative_to(mod) and (not p.exists() or p.stat().st_nlink==1)
        assert sha(src/k)==h
        shutil.copyfile(src/k,p)
    assert fast(mod)=={**read(BASE/'module.json'),**data}

if __name__=='__main__':
    assert sys.flags.optimize==0
    dest=WORK/sys.argv[1]
    if sys.argv[2]=='build':candidate(dest)
    elif sys.argv[2]=='stage':stage(dest)
