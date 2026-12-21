"""P2: generate a staged trial against the verified ui8 backup, never the installation."""
import sys
import struct
import zipfile
from pathlib import Path

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from resources import analyze, brf, read_meshes, PILOT, OUT, model
from protect import WORK, BASE, MOD, RUNTIME, save, read, sha
from catalog import Catalog, SOURCE, check
from probe import B, write, lines


def uint(n):
    return struct.pack('<I',n)


def tx(key):
    return 'tx_'+key.lower()


def transparent():
    # Uncompressed BGRA8 with an all-zero alpha channel.
    return b'DDS '+struct.pack('<31I',124,0x100f,4,4,16,0,0,*([0]*11),
        32,0x41,0,32,0xff0000,0xff00,0xff,0xff000000,0x1000,0,0,0,0)+bytes(64)


SHADERS={'tex_mul_color_alpha_lance_banner':'jzlg_tul_shaders',
         'standart_shader_bump_spec_EOS':'kafei_xiaoluo'}


def shader_records(names):
    out=bytearray()
    for key in sorted(names):
        data=(OUT/(SHADERS[key]+'.brf')).read_bytes()
        p=data.index(brf.wlp(key))
        name,start=brf.lp(data,p)
        tech,q=brf.lp(data,start+8)
        check(int.from_bytes(data[q:q+4],'little')==1,name)
        fallback,q=brf.lp(data,q+4)
        count=int.from_bytes(data[q:q+4],'little')
        q+=4+count*16
        check(0<count<=2 and brf.lp(data,q)[0] in ('tex_mul_color_alpha_hanging_on_rope','material'),name)
        out+=brf.wlp(tx(name))+data[start:q]
    return bytes(brf.wlp('shader')+uint(len(names))+out) if names else b''


def material_brf(res,materials,dds,exported):
    mats=[]
    used=set()
    for key,row in sorted(materials.items()):
        if row['shared']:continue
        vals=[]
        for s in row['tex']:
            k=s.lower().removesuffix('.dds')
            vals.append(tx(k) if k in dds else s)
        shader=row['shader']
        if shader=='tex_mul_color_alpha_lance_banner':
            # Approved 1.2. Both the BRF technique and its explicit fallback
            # failed under WSE2. Only these accessory materials are affected.
            data=(OUT/(SHADERS[shader]+'.brf')).read_bytes()
            _,start=brf.lp(data,data.index(brf.wlp(shader)))
            tech,q=brf.lp(data,start+8)
            shader,_=brf.lp(data,q+4)
            check(tech=='diffuse_lance_banner' and shader=='tex_mul_color_alpha_ffp',key)
            shader='tex_mul_color_alpha'
        elif shader in SHADERS:
            used.add(shader)
            shader=tx(shader)
        mats.append(dict(row,name=tx(key),shader=shader,tex=vals,floats=bytes.fromhex(row['floats'])))
    path=res/'tx_materials.brf'
    brf.write_brf(path,exported,mats)
    if used:
        data=path.read_bytes()
        pos=data.index(brf.wlp('material'))
        path.write_bytes(data[:pos]+shader_records(used)+data[pos:])


def brfs(out, deps):
    meshes,materials,textures,dds,missing=deps
    check(not missing,missing)
    res=out/'Resource'
    res.mkdir(exist_ok=True)
    tex=out/'Textures'
    tex.mkdir(exist_ok=True)
    exported=[]
    with zipfile.ZipFile(SOURCE,metadata_encoding='gb18030') as z:
        for key,src in sorted(dds.items()):
            payload=transparent() if src=='@transparent' else z.read(src) if src else (RUNTIME/'Textures'/(key+'.dds')).read_bytes()
            check(payload.startswith(b'DDS '),key)
            name=tx(key)+'.dds'
            check(Path(name).name==name and name.isascii(),name)
            (tex/name).write_bytes(payload)
            exported.append((name,textures[key]['flags']))
    names=['tx_materials']
    material_brf(res,materials,dds,exported)
    cache={}
    for version in (0,1):
        raw=bytearray()
        keys=[]
        for key,row in meshes.items():
            if row['shared'] or row['version']!=version:continue
            folder=RUNTIME/'CommonRes' if row['common'] else OUT
            path=folder/(row['file']+'.brf')
            if path not in cache:cache[path]=path.read_bytes()
            blob=cache[path][row['start']:row['end']]
            name,p=brf.lp(blob,0)
            mat,p=brf.lp(blob,p+4)
            check(name==row['name'] and (mat==row['material'] or mat.lower()=='mongol_lod'),name)
            mat=row['material']
            ref=mat if materials[mat.lower()]['shared'] else tx(mat)
            raw+=brf.wlp(tx(key))+uint(row['flags'])+brf.wlp(ref)+blob[p:]
            keys.append(tx(key))
        if not keys:continue
        start=brf.wlp('rfver ')+uint(1) if version else b''
        data=start+brf.wlp('mesh')+uint(len(keys))+raw+brf.wlp('end')
        new,end=read_meshes(data,len(start)+8)
        check([r['name'] for r in new]==keys and data[end:]==brf.wlp('end'),'BRF roundtrip')
        names.append('tx_meshes_'+str(version))
        (res/(names[-1]+'.brf')).write_bytes(data)
    (out/'module.ini').write_bytes((B/'module.ini').read_bytes().rstrip(b'\r\n')+b'\r\n'+
        ''.join('load_mod_resource = '+s+'\r\n' for s in names).encode())


def language(out,table,rows,plural):
    for lang in ('en','ko'):
        rel=Path('languages')/lang/(table+'.csv')
        (out/rel).parent.mkdir(exist_ok=True,parents=True)
        data=(B/rel).read_bytes().rstrip(b'\r\n')+b'\r\n'
        ext=''.join(f"{m['id']}{s}|{m['ko']}\r\n" for m in rows for s in (('','_pl') if plural else ('',)))
        (out/rel).write_bytes(data+ext.encode('utf8'))


def item(c,i,meshes,effects):
    m=c.map['items'][i]
    r=c.rows['items'][i].copy()
    r[:3]=[m['id']]+[m['ko'].replace(' ','_')]*2
    for j in range(4,4+int(r[3])*2,2):
        k=model(i,r[j].lower())
        r[j]=k
        members=[v for key,v in meshes.items() if key==k or key.startswith(k+'.')]
        check(len({v['shared'] for v in members})==1,(i,k))
        if not members[0]['shared']:r[j]=tx(k)
    allow,_=c.blocks[i]
    return [' '+' '.join(r),' '+str(len(allow))]+([' '+' '.join(str(f+76) for f in allow)] if allow else [])+[str(len(effects)),*effects]


def apply_stage(out,prev):
    before=read(BASE/'module.json')
    previous=read(prev/'manifest.json')
    manifest={f.relative_to(out).as_posix():sha(f) for f in sorted(out.rglob('*'))
              if f.is_file() and f.name!='manifest.json'}
    check(MOD.resolve()==MOD and MOD.is_relative_to(WORK),'isolated module')
    for k in manifest.keys() | previous.keys():
        f=MOD/k
        check(f.resolve().is_relative_to(MOD) and not f.is_symlink(),k)
        check((sha(f) if f.exists() else None)==previous.get(k,before.get(k)),k)
        if f.exists():check(f.stat().st_nlink==1,k)
    check(previous.keys()<=manifest.keys(),'stale stage')
    save(out/'manifest.json',manifest)
    for k,s in manifest.items():
        (MOD/k).write_bytes((out/k).read_bytes())
        check(sha(MOD/k)==s,k)
    print(len(manifest),'verified')


def pilot():
    c=Catalog()
    deps=analyze(c,PILOT)
    out=WORK/'pilot'
    out.mkdir(exist_ok=True)
    brfs(out,deps)
    tail=(WORK/'p1/item_kinds1.txt').read_text('utf8').splitlines()
    for i in sorted(PILOT,reverse=True):
        j=next(j for j,l in enumerate(tail) if l.strip().startswith(f'itm_tx_test{i} '))
        check(not c.blocks[i][0] and (not c.blocks[i][1] or i==981),i)
        tail[j:j+3]=item(c,i,deps[0],[])
    write(out/'item_kinds1.txt',tail)
    language(out,'item_kinds',[c.map['items'][i] for i in PILOT],True)
    for f in ['troops.txt','factions.txt','party_templates.txt']:
        (out/f).write_bytes((WORK/'p1'/f).read_bytes())
    apply_stage(out,WORK/'p1')


if __name__=='__main__':
    pilot()
