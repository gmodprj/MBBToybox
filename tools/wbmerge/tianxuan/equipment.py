"""P2 full items, effect resources and explicit closed set of remapped references."""
from pathlib import Path
import sys
import zipfile
import re

sys.path.insert(0,str(Path(__file__).resolve().parent))
from build import brfs, language, item, apply_stage, tx
from catalog import Catalog, records, emit, SOURCE, PREFIX, check
from protect import WORK, save
from probe import lines, write
from resources import analyze

PARTICLES=(10,13,30,61,62,63,64,65,66,67)
DEFER=(973,981,982,984,985)
MASK=(1<<56)-1


def sounds(out,z):
    dest=lines('sounds.txt')
    src=records(z,'sounds.txt')
    num=int(dest[1])
    count=int(dest[num+2])
    check(len(dest)==num+3+count,'sounds.txt')
    files={p.lower():p for p in z.namelist()}
    paths=out/'Sounds'
    paths.mkdir(exist_ok=True)
    extra=[]
    mapped={}
    for j,i in enumerate((41,126)):
        row=src[int(src[1])+3+i].split()
        row[0]='snd_tx_'+row[0][4:]
        mapped[i]=count+j
        for p in range(3,len(row),2):
            kind=src[2+int(row[p])].split()
            s=kind[0].lower()
            key=tx(s)
            check(Path(key).name==key and key.endswith(('.ogg','.wav')),key)
            payload=z.read(files[(PREFIX+'Sounds/'+s).lower()])
            check(payload[:4] in (b'OggS',b'RIFF'),key)
            (paths/key).write_bytes(payload)
            row[p]=str(num+len(extra))
            extra.append(' '+key+' '+kind[1])
        dest.append(' '.join(row))
    dest[1]=str(num+len(extra))
    dest[2+num:3+num]=extra+[str(count+len(mapped))]
    write(out/'sounds.txt',dest)
    return mapped


def particles(out,src,deps):
    rows=lines('particle_systems.txt')
    num=int(rows[1])
    check(len(rows)==num*8+2,len(rows))
    mapped={}
    for i in PARTICLES:
        block=src[2+8*i:10+8*i]
        r=block[0].split()
        check(r[0].startswith('psys_'),i)
        r[0]='psys_tx_'+r[0][5:]
        if not deps[0][r[2].lower()]['shared']:r[2]=tx(r[2])
        rows.extend([' '.join(r),*block[1:]])
        mapped[i]=num+len(mapped)
    rows[1]=str(num+len(mapped))
    write(out/'particle_systems.txt',rows)
    return mapped


def triggers(c,z,sound,psys):
    old=records(z,'scripts.txt')[2::2]
    new=lines('scripts.txt')[2::2]
    oldtab=records(z,'tableau_materials.txt')[1:]
    newtab=lines('tableau_materials.txt')[1:]
    check(old[413].split()[0]==new[416].split()[0]=='shield_item_set_banner','tableau script')
    check(c.rows['troops'][223][0]=='trp_lophier','agent')
    ledger=[]
    effects={}
    for i,(_,fx) in enumerate(c.blocks):
        effects[i]=[]
        for line in fx:
            parts=line.split()
            event=int(float(parts[0]))
            held=i in DEFER
            refs=[]
            for j,v in enumerate(parts[2:],2):
                n=int(v)
                tag=n>>56
                key=n&MASK
                if tag in (0,17,-1):continue
                refs.append((tag,key))
                if held:continue
                if tag==24:
                    check(oldtab[key].split()[0]==newtab[key].split()[0],key)
                    continue
                if tag==13:dest={413:416}[key]
                elif tag==14:dest=psys[key]
                elif tag==16:dest=sound[key]
                elif tag==5:dest={223:3608}[key]
                else:raise ValueError((i,tag,key))
                parts[j]=str((tag<<56)+dest)
            if held:
                check(event==-51 and (13,661) in refs,i)
            else:
                effects[i].append(' '.join(parts))
            role=('발사 분리 검증 보류' if held else '문장' if (13,413) in refs else
                  {561:'횃불',560:'발사음과 연기',1004:'소락 명중 입자',1234:'협동 전용 소리'}[i])
            ledger.append(dict(source=i,target=i+3065,ko=c.map['items'][i]['ko'],event=event,
                               type=role,refs=refs,linked=not held,test='T06 미확인'))
    check(len(ledger)==38 and sum(len(a) for a in effects.values())==33,'effect count')
    emit(WORK/'effects.csv',ledger)
    return effects


def generate(out):
    out.mkdir(exist_ok=True)
    c=Catalog()
    with zipfile.ZipFile(SOURCE,metadata_encoding='gb18030') as z:
        src=records(z,'particle_systems.txt')
        extras=sorted({src[i*8+2].split()[2].lower() for i in PARTICLES})
        deps=analyze(c,range(1251),True,extras)
        save(WORK/'resources/resolved.json',deps)
        brfs(out,deps)
        effects=triggers(c,z,sounds(out,z),particles(out,src,deps))
    rows=lines('item_kinds1.txt')
    rows[1]='4316'
    for i in range(1251):
        rows.extend(['',*item(c,i,deps[0],effects[i])])
    write(out/'item_kinds1.txt',rows)
    language(out,'item_kinds',c.map['items'],True)
    for f in ['troops.txt','factions.txt','party_templates.txt']:
        (out/f).write_bytes((WORK/'p1'/f).read_bytes())


if __name__=='__main__':
    out=WORK/'p2'
    generate(out)
    if '--apply' in sys.argv:apply_stage(out,WORK/'pilot')
