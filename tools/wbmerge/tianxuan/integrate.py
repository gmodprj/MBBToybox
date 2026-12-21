"""P5. Rebuild two fresh local candidates. No deployment outside WORK."""
import csv
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import equipment
import people
import world
from catalog import Catalog,WORK,emit,check
from protect import BASE,MOD,save,read,inventory,sha
from build import apply_stage
from probe import lines
from world import modify, L
from shop import guards


def inspect(out,c):
    files=inventory(out)
    base=read(BASE/'module.json')
    check(not set(files).intersection({'mission_templates.txt','skills.txt','variables.txt','triggers.txt'}),'shared hook')
    check(all(k in base or k.lower().startswith(('resource/tx_','textures/tx_','sounds/tx_')) for k in files),'paths')
    a=(out/'scripts.txt').read_text('utf8').splitlines()
    src=lines('scripts.txt')
    check(a[2:len(src):2]==src[2::2],'script order')
    check(not any(l.startswith(('tx_read_','tx_readback ','tx_exercise ')) for l in a[2::2]),'trial code')
    dialogs=(out/'dialog_states.txt').read_text('utf8').splitlines()
    check(dialogs[:2386]==lines('dialog_states.txt'),'state order')
    check((out/'conversation.txt').read_text('utf8').splitlines()[10:]==lines('conversation.txt')[2:],'dialog order')
    changed=[src[j-1].split()[0] for j in range(3,len(src),2) if src[j]!=a[j]]
    print('script changes',changed)
    new=read(WORK/'p4test/manifest.json')
    check(set(new)<=files.keys(),'missing staged paths')
    save(out/'manifest.json',files)
    return files


def rebuild(dest):
    check(not dest.exists(),'Use a new build path')
    c=Catalog()
    equipment.generate(dest)
    people.generate(c,dest)
    world.build(dest,complete=True)
    manifest=inspect(dest,c)
    base=read(BASE/'module.json')
    emit(WORK/(dest.name+'-delta.csv'),[dict(path=k,old=base.get(k,''),new=v) for k,v in manifest.items()])
    with (WORK/'effects.csv').open(encoding='utf-8-sig') as f:
        ledger=list(csv.DictReader(f))
    for r in ledger:
        if int(r['source']) in equipment.DEFER:
            r.update(linked=True,type='병사 직사 추가 발사',test='T06 모의 시험 통과 / 전투 미확인')
    emit(WORK/'effects-final.csv',ledger)
    print('candidate',len(manifest),'files')


def apply(a,b,previous):
    left=read(a/'manifest.json')
    right=read(b/'manifest.json')
    check(left==right,'different candidates')
    for k in left:
        check(sha(a/k)==sha(b/k)==left[k],k)
    apply_stage(a,previous)
    base=read(BASE/'module.json')
    check(inventory(MOD)==dict(base,**left),'trial drift')
    print('verified both outputs and isolated module')


def stage_storage():
    # Accept the 1.7 change only if every other file and every other operation
    # still matches the uninstrumented p5c candidate.
    a,b=WORK/'p5e',WORK/'p5f'
    previous=read(WORK/'p5c/manifest.json')
    new=read(a/'manifest.json')
    check(new==read(b/'manifest.json') and previous.keys()==new.keys(),'candidate inventory')
    check([k for k in new if new[k]!=previous[k]]==['scripts.txt'],'non-script delta')
    for k,v in new.items():
        check(sha(a/k)==sha(b/k)==v,k)
    src=(WORK/'p5c/scripts.txt').read_text('utf8').splitlines()
    dst=(a/'scripts.txt').read_text('utf8').splitlines()
    j=src.index('oso_ei_import -1')+1
    check(src[:j]==dst[:j] and src[j+1:]==dst[j+1:],'other scripts')
    c=Catalog()
    ops=modify(src,j)
    i=ops.index([33,[L+21,0,4316]])+1
    old=guards(c,'PCTF',L+21)
    check(ops[i:i+len(old)]==old,'original OSO check')
    ops[i:i+len(old)]=guards(c,'storage',L+21)
    check(ops==modify(dst,j),'other import operations')
    check(MOD.resolve()==MOD and MOD.is_relative_to(WORK),'isolated runtime')
    check(read(WORK/'p5clean/manifest.json')==previous,'missing clean trial')
    target=MOD/'scripts.txt'
    check(target.resolve()==target and target.stat().st_nlink==1 and
          sha(target)==previous['scripts.txt'],'runtime changed')
    target.write_bytes((a/'scripts.txt').read_bytes())
    check(sha(target)==new['scripts.txt'],'stage')
    print('1.7 isolated OSO import only, both manifests verified')


if __name__=='__main__':
    if len(sys.argv)==2 and sys.argv[1] in ('p5a','p5b','p5c','p5d','p5e','p5f'):rebuild(WORK/sys.argv[1])
    elif sys.argv[1:]==['--stage-storage']:stage_storage()
    elif sys.argv[1:]==['--apply']:apply(WORK/'p5a',WORK/'p5b',WORK/'p4test')
    else:raise ValueError('p5a through p5f, --stage-storage or --apply (p5a/p5b only)')
