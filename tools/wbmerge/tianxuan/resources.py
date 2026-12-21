"""Read BRF records and resolve only dependencies of the indexed item meshes."""
from pathlib import Path
import re
import sys
import struct
import zipfile
from collections import defaultdict

HERE = Path(__file__).resolve().parent
sys.path[:0]=[str(HERE),str(HERE.parent)]
import brf
import brfmesh
from catalog import Catalog, SOURCE, PREFIX, records, check
from probe import lines, B
from protect import WORK, RUNTIME, save, read

OUT=WORK/'resources'
PILOT=(981,997,883)


def read_meshes(data,pos):
    try:
        return brfmesh.read_meshes(data,pos)
    except brfmesh.BrfError:
        # These BRFs have dummy divider meshes with empty materials. They
        # still delimit the preceding record and count towards the header.
        n=brfmesh.u32(data,pos)
        end=min(q for q,_,_ in brf.section_headers(data) if q>pos)
        heads=[]
        cursor=pos+4
        while m:=brfmesh.LEN.search(data,cursor,end):
            start=m.start()
            cursor=start+1
            h=brfmesh.head_at(data,start)
            if not h:
                if start+16+data[start]>end:continue
                name,p=brfmesh.lstr(data,start)
                if not re.fullmatch('[a-z]+-{20,}',name) or brfmesh.u32(data,p+4)!=0:
                    continue
                h=(name,brfmesh.u32(data,p),'',p+12+12*brfmesh.u32(data,p+8))
            if h[1]>=0x1000000:continue
            heads.append(dict(name=h[0],material=h[2],flags=h[1],start=start))
            cursor=h[3]
        if len(heads)!=n or not heads or heads[0]['start']!=pos+4:
            raise brfmesh.BrfError(f'{len(heads)}/{n}')
        for row,nxt in zip(heads,heads[1:]+[dict(start=end)]):
            row['end']=nxt['start']
        return heads,end


def sources(ini):
    return list(dict.fromkeys((bool(m[1]),m[2].lower()) for line in ini
                if (m:=re.match(r'^\s*load_(mod_)?resource\s*=\s*([^\s#;]+)',line,re.I))))


def index():
    OUT.mkdir(exist_ok=True)
    res=defaultdict(dict)
    errors=[]
    with zipfile.ZipFile(SOURCE,metadata_encoding='gb18030') as z:
        files={a.filename.lower():a for a in z.infolist()}
        target=set(sources(lines('module.ini')))
        for mod,name in sources(records(z,'module.ini')):
            check(re.fullmatch('[a-z0-9_.-]+',name) and '..' not in name,name)
            if mod:
                key=(PREFIX+'Resource/'+name+'.brf').lower()
                if key not in files:
                    errors.append((name,'file'))
                    continue
                data=z.read(files[key])
                (OUT/(name+'.brf')).write_bytes(data)
            else:
                f=RUNTIME/'CommonRes'/(name+'.brf')
                if not f.exists():
                    errors.append((name,'basefile'))
                    continue
                data=f.read_bytes()
            shared=not mod and (mod,name) in target
            version=brfmesh.u32(data,10) if data.startswith(brf.wlp('rfver ')) else 0
            for section,reader in [('mesh',read_meshes),('material',brf.read_materials),
                                   ('texture',brf.read_textures)]:
                pos=brf.find_section(data,section)
                if pos is None: continue
                try:
                    rows,end=reader(data,pos)
                except (struct.error,brfmesh.BrfError) as e:
                    errors.append((name,section,str(e)))
                    continue
                for row in rows:
                    if section=='texture':
                        row=dict(name=row[0],flags=row[1])
                    if section=='material':
                        row['floats']=row['floats'].hex()
                    key=row['name'].lower().removesuffix('.dds')
                    row.update(file=name,common=not mod,shared=shared,version=version)
                    res[section].setdefault(key,row)
        save(OUT/'index.json',dict(res))
        save(OUT/'issues.json',errors)
        print({s:len(r) for s,r in res.items()},errors)


def analyze(c,ids,repair=False,extras=()):
    res=read(OUT/'index.json')
    with zipfile.ZipFile(SOURCE,metadata_encoding='gb18030') as z:
        files={a.filename.lower():a.filename for a in z.infolist()}
    missing=defaultdict(list)
    meshes,materials,textures,dds={},{},{},{}
    if repair:
        for k in ('mongol_leather_armor.lod3','song_leather_armor.lod3','wuwushen1.lod4'):
            row=res['mesh'][k]
            check(row['material'].lower()=='mongol_lod',k)
            row['material']=res['mesh'][k[:-1]+str(int(k[-1])-1)]['material']
        mat=res['material']['song_horse_a']
        check(mat['tex'][2::2]==['horse_c_normal','horse_c_s'],'horse')
        mat['tex'][2::2]=['song_horse_n','song_horse_s']
    roots=set()
    for k in extras:
        meshes[k]=res['mesh'][k]
        roots.add(k)
    for i in ids:
        for orig in c.map['items'][i]['meshes']:
            key=orig.lower()
            if repair:key=model(i,key)
            roots.add(key)
            if key.endswith('_l'):roots.add(key[:-2]+'_r')
            if key not in res['mesh'] and not any(re.fullmatch(re.escape(key)+r'\.\d+',s) for s in res['mesh']):
                missing['mesh'].append((i,key))
                continue
            if key in res['mesh']:meshes[key]=res['mesh'][key]
    for k,r in res['mesh'].items():
        root=re.split(r'\.(?:lod\d+|\d+)',k)[0]
        if root in roots or root.removesuffix('_f') in roots:
            meshes[k]=r
    for k,r in meshes.items():
        if r['shared']:continue
        mat=r['material'].lower()
        if mat not in res['material']:
            missing['material'].append((k,mat))
            continue
        materials[mat]=res['material'][mat]
    for k,r in materials.items():
        if r['shared']:continue
        for name in r['tex']:
            key=name.lower().removesuffix('.dds')
            if key in ('none','0',''):continue
            if key not in res['texture']:
                if repair and (PREFIX+'Textures/'+key+'.dds').lower() in files:
                    res['texture'][key]=dict(name=key+'.dds',flags=0,shared=False)
                else:
                    missing['texture'].append((k,key))
                    continue
            textures[key]=res['texture'][key]
    for k,r in textures.items():
        if r['shared']: continue
        key=(PREFIX+'Textures/'+k+'.dds').lower()
        if key in files:dds[k]=files[key]
        elif (RUNTIME/'Textures'/(k+'.dds')).exists():dds[k]=None
        elif repair and k=='transparent':dds[k]='@transparent'
        else:missing['dds'].append(k)
    print('dependencies',len(meshes),len(materials),len(textures),len(dds),
          'shaders',sorted(set(r['shader'] for r in materials.values() if not r['shared'])))
    print('unresolved',[(k,len(v),v[:12]) for k,v in missing.items()])
    return meshes,materials,textures,dds,dict(missing)


def model(i,key):
    if i==645:
        check(key=='yanliang_toukui',key)
        return '1yanliang_toukui'
    if 1189<=i<=1191:return 'invalid_item'
    return key


if __name__=='__main__':
    c=Catalog()
    if '--index' in sys.argv:index()
    for group,ids in [('pilot',PILOT),('full',range(1251))]:
        result=analyze(c,ids)
        save(OUT/(group+'.json'),result)
        if group=='pilot':print([(k,v['file']) for k,v in result[0].items()])
