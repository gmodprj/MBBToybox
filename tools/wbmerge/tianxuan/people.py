"""P3. Append to the ui8 tables in a separate trial, retaining both source affiliations."""
from pathlib import Path
import sys
import zipfile

sys.path.insert(0,str(Path(__file__).resolve().parent))
from catalog import Catalog, SOURCE, check, emit, records, stacks, CANDIDATES
from protect import WORK, MOD, read, save, sha
from probe import B, lines, factions, write
from build import language

ICONS={0:'player',2:'gray_knight',3:'knight_mounted',4:'kingdom_hero',5:'kingdom_hero',
       6:'peasant',7:'steppe_bandits',9:'knight_foot',10:'woman',37:'mule',38:'cattle',188:'bandit_lair'}


def troop(c,i):
    m=c.map['troops'][i]
    r=c.rows['troops'][i].copy()
    r[:3]=[m['id']]+[m['ko'].replace(' ','_')]*2
    # Encoded scene/entry points must not overwrite PoP merchants.
    # Keep the originals on the route ledger until a tested encounter exists.
    r[5]='0'
    r[7]=str(76+int(r[7]))
    r[8:]=[str(3385+int(v)) if v!='0' else v for v in r[8:]]
    inv,*rest=c.bodies[i]
    inv=inv.copy()
    for j in range(0,len(inv),2):
        if inv[j]=='-1':continue
        check(int(inv[j]) not in (1189,1190,1191),i)
        inv[j]=str(3065+int(inv[j]))
    return ['',' '.join(r),'  '+' '.join(inv),*['  '+' '.join(a) for a in rest]]


def party(c,i,icons):
    m=c.map['party_templates'][i]
    r=c.rows['party_templates'][i].copy()
    r[:2]=[m['id'],m['ko'].replace(' ','_')]
    fl=int(r[2])
    icon=icons.index(ICONS[fl&255])
    check(icon<256 and r[3]=='0',i)
    r[2]=str((fl&~255)|icon)
    r[4]=str(76+int(r[4]))
    for j,t,*_ in stacks(r):r[j]=str(t+3385)
    return ' '.join(r)


def review(c):
    scripts=[]
    with zipfile.ZipFile(SOURCE,metadata_encoding='gb18030') as z:
        src=records(z,'scripts.txt')
        for name,ops in zip(src[2::2],src[3::2]):
            if 'spawn_' not in name:continue
            tags=[int(n) for n in ops.split()]
            pts={n%(1<<56) for n in tags if n>>56==8}
            scripts.append((name.split()[0],pts))
    rows=[]
    for i,m in enumerate(c.map['factions']):
        parties=m['templates']
        matching=[key for key,ids in scripts if ids.intersection(parties)]
        named=[x for x in m['members'] if 199<=x<=223 or 298<=x<=423]
        in_stack=sorted({t for j in parties for _,t,*_ in stacks(c.rows['party_templates'][j])
                         if 199<=t<=223 or 298<=t<=423})
        candidates=sorted(set(named+in_stack))
        if i in CANDIDATES:
            reason='전용 지휘관 부족' if len(candidates)<3 else '지휘관 3인 초과' if len(candidates)>3 else '출현·점령·외교 검증 전'
            if 29<=i<=34:reason+=' / 왕조 동적 부대 검증 전'
        else:reason=m['role']+' / 국가 후보 미선정'
        rows.append(dict(source=i,ko=m['ko'],target=76+i,units=len(m['members']),templates=parties,
                         spawn_refs=matching,affiliated=named,commanders_in_templates=in_stack,
                         review=reason,nation='보류',test='T08 T09 T10 T11'))
    emit(WORK/'countries.csv',rows)


def generate(c,out):
    out.mkdir(exist_ok=True)
    for k in ['factions','troops','party_templates']:
        language(out,k,c.map[k],k=='troops')
    fac=factions([(m['id'],m['ko'].replace(' ','_'),r[3],c.rels[i])
                  for i,(m,r) in enumerate(zip(c.map['factions'],c.rows['factions']))])
    for i,r in enumerate(c.rows['factions']):
        header=fac[154+2*i].split()
        header[-2]=r[2]
        fac[154+2*i]=' '.join(header)+' '
    write(out/'factions.txt',fac)
    tr=lines('troops.txt')
    tr[1]='4695'
    for i in range(1310):tr.extend(troop(c,i))
    write(out/'troops.txt',tr)
    icons=[l.split()[0] for l in lines('map_icons.txt')[2:] if l and l[0].isalpha()]
    check(len(icons)==329,'icons')
    pts=lines('party_templates.txt')
    pts[1]='425'
    pts.extend(party(c,i,icons) for i in range(113))
    write(out/'party_templates.txt',pts)
    review(c)


def verify(c,rels):
    check([r[76:] for r in rels[76:]]==c.rels,'internal matrix')
    fac=(MOD/'factions.txt').read_text('utf8').splitlines()
    for i,r in enumerate(c.rows['factions']):
        check(fac[154+2*i].split()[-2:]==r[2:],('flags/color',i))
    a=(MOD/'troops.txt').read_text('utf8').splitlines()
    check(int(a[1])==4695 and a[2:23696]==lines('troops.txt')[2:],'base troops')
    edges=0
    for i,(r,b) in enumerate(zip(c.rows['troops'],c.bodies)):
        j=23697+i*7
        tr=a[j].split()
        check(tr[0]==c.map['troops'][i]['id'] and tr[3:5]==r[3:5] and int(tr[7])==76+int(r[7]),i)
        check([v.split() for v in a[j+2:j+6]]==b[1:],i)
        inv=a[j+1].split()
        check(inv[1::2]==b[0][1::2] and [int(v)-3065 if v!='-1' else -1 for v in inv[::2]]
              ==list(map(int,b[0][::2])),i)
        check([int(v)-3385 if v!='0' else 0 for v in tr[8:]]==list(map(int,r[8:])),i)
        edges+=sum(v!='0' for v in tr[8:])
    check(edges==89,edges)
    seen=set()
    def walk(t,path):
        check(t not in path,('cycle',path,t))
        if t in seen:return
        for u in c.map['troops'][t]['upgrade']:
            if u:walk(u,path+[t])
        seen.add(t)
    for i in range(1310):walk(i,[])
    pts=(MOD/'party_templates.txt').read_text('utf8').splitlines()
    check(int(pts[1])==425 and len(pts)==427 and pts[2:314]==lines('party_templates.txt')[2:],'templates')
    for i,src in enumerate(c.rows['party_templates']):
        r=pts[i+314].split()
        check(r[5]==src[5] and int(r[4])==76+int(src[4]),i)
        for j,t,*_ in stacks(src):
            check(int(r[j])==3385+t and r[j+1:j+4]==src[j+1:j+4],i)
    print('troops 1310, upgrade paths 89, templates 113, matrix 125x125')


def overlay(out,prev):
    # Only the listed differences in this stage are written.
    prior=read(prev/'manifest.json')
    base=read(B.parent/'module.json')
    changes={f.relative_to(out).as_posix():sha(f) for f in sorted(out.rglob('*'))
             if f.is_file() and f.name!='manifest.json'}
    for k in changes:
        path=MOD/k
        check(path.resolve().is_relative_to(MOD) and path.stat().st_nlink==1,k)
        check(sha(path)==prior.get(k,base.get(k)),k)
    for k,v in changes.items():
        (MOD/k).write_bytes((out/k).read_bytes())
        check(sha(MOD/k)==v,k)
    save(out/'manifest.json',dict(prior,**changes))


if __name__=='__main__':
    c=Catalog()
    out=WORK/'p3'
    generate(c,out)
    if '--apply' in sys.argv:overlay(out,WORK/'p2')
