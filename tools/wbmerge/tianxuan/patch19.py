"""Approved isolated 1.9 post-processor. Never writes the p5e source or a profile."""
import sys, shutil, csv
from pathlib import Path
sys.path[:0]=[str(Path(__file__).resolve().parent),str(Path(__file__).resolve().parents[1])]
from protect import WORK, BASE, MOD, read, save, sha, inventory
from world import op,block,L,G,T,DATA,SEEN,REG,eq,setv,modify,NEG
from wbfmt import parse_block

OLD=WORK/'p5e'
RUN=WORK/'r19'
D=T+1209
def rows(root,key):
    return (root/key).read_text('utf8').splitlines()

def replace(root,key,lines):
    p=root/key
    assert p.resolve()==p and p.stat().st_nlink==1 and p.is_relative_to(WORK)
    sep='\r\n' if b'\r\n' in p.read_bytes() else '\n'
    p.write_bytes((sep.join(lines)+sep).encode('utf8'))

def saved(src):
    i=src.index('wse_game_saved -1')+1
    code=modify(src,i)
    assert len(code)==8 and code[:4]==[op(4),op(520,L,D,14351),eq(L,0),op(520,L,D,14352)]
    assert code[4][0]==1 and code[5]==eq(REG,0) and code[6][0]==1106 and code[7]==op(3)
    # X_DONE stays unset until the first normal import attempt. Never force it.
    blank=[op(540,D,k,0) for k in [0,1,2,3,4,5,6,7,4445,8942,14350,14352]]
    # Blank => defer. Inconsistent data => use the original warning without export.
    guard=[op(4),*blank,op(5),op(540,D,0,1346585670),op(540,D,1,5),op(540,D,14350,1)]
    src[i]=block(code[:3]+guard+[op(4),*code[3:7],op(3),op(5),code[6],op(3),op(3)])
    assert modify(src,i)[-4:]==[op(5),code[6],op(3),op(3)]

def dialogue(src):
    for idx in range(2,6):
        a=src[idx].split()
        cond,i=parse_block(a,3)
        result,j=parse_block(a,i+2)
        assert result==[op(500,SEEN,L,1)] and cond[-2]==op(540,SEEN,L,idx%2)
        assert cond[1]==op(2200,L) and cond[2]==op(33,L,3385,4695)
        # Do not carry local variables across condition/consequence scopes.
        if idx>=4:
            from world import routes, Catalog
            # Pair the actual party template with its faction. Range checks alone
            # admit a different TX faction after a party changes allegiance.
            pairs=sorted({r['party_id']*128+76+r['faction'] for r in routes(Catalog())})
            assert len(pairs)==49 and cond[-3][0]==2335
            verify=[op(2122,L+4,L+1,128),op(2105,L+4,L+2)]
            verify.extend(op(31 if j==48 else (1<<30)|31,L+4,pair) for j,pair in enumerate(pairs))
            cond[-3:-3]=verify
        guard=[r for r in cond[:-2] if r[0]!=2335]
        src[idx]=' '.join(a[:3]+[block(cond)]+a[i:i+2]+[block([op(4),*guard,*result,op(3)])]+a[j:])

def build(dest):
    assert dest in [WORK/'p5g',WORK/'p5h'] or dest.parent==RUN or dest in (RUN/'final/p5g',RUN/'final/p5h')
    assert dest.resolve()==dest and not dest.exists()
    manifest=read(OLD/'manifest.json')
    dest.mkdir()
    for k,h in manifest.items():
        p=dest/k
        assert p.resolve()==p and p.is_relative_to(dest) and sha(OLD/k)==h
        p.parent.mkdir(parents=True,exist_ok=True)
        shutil.copyfile(OLD/k,p)
    for k,fn in [('scripts.txt',saved),('conversation.txt',dialogue)]:
        a=rows(dest,k)
        fn(a)
        replace(dest,k,a)
    return manifest
