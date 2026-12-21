"""1.9. Bind the two glove lookup names and normalize proven rounding residuals."""
import struct, hashlib, zipfile
from collections import defaultdict
from protect import GAME, RUNTIME, BASE, sha, save
from catalog import SOURCE, records
from brfmesh import u32, head_at, lstr
def uint(x):return struct.pack('<I',x)
def lp(s):return uint(len(s))+s.encode('ascii')

def skeleton(key,expected):
    file='horse_skeleton' if key=='horse' else 'skeletons'
    root=RUNTIME/'CommonRes'/(file+'.brf')
    assert sha(root)==sha(GAME/'CommonRes'/root.name)
    with zipfile.ZipFile(SOURCE,metadata_encoding='gb18030') as z:
        for ini in [records(z,'module.ini'),(BASE/'module/module.ini').read_text('utf8').splitlines()]:
            assert 'load_resource='+file in [s.replace(' ','').strip() for s in ini]
    d=root.read_bytes()
    tag=lp('skel_'+key)
    i=d.index(tag)+len(tag)
    assert u32(d,i)==expected
    i+=4
    out=[]
    for n in range(expected):
        parent=struct.unpack_from('<i',d,i)[0]
        name,i=lstr(d,i+4)
        assert -1<=parent<n and name
        out.append([name,parent,hashlib.sha256(d[i:i+52]).hexdigest()])
        i+=52
    return out

def weights(d,name,bones,bad,count):
    p=d.index(lp(name))
    assert d.count(lp(name))==1
    start=head_at(d,p)[3]
    i=start+4
    w=defaultdict(list)
    groups=[]
    for _ in range(u32(d,start)):
        b,n=struct.unpack_from('<II',d,i)
        i+=8
        groups.append((b,n))
        for j in range(n):
            v,t=struct.unpack_from('<If',d,i)
            w[v].append((b,t,i+4))
            i+=8
    assert groups[-1]==(bad,count) and all(b<len(bones) for b,n in groups[:-1])
    # Both INIs use the very same shared skeleton. No joint exists at the
    # final index. A ~1e-6 quantization remainder completes a unit sum.
    report=[]
    data=bytearray(d)
    for v,links in w.items():
        if links[-1][0]!=bad:continue
        eps=links[-1][1]
        total=sum(t for _,t,_ in links[:-1])
        assert len(links)>=3 and 0<eps<1.1e-6 and abs(total+eps-1)<2e-7
        for b,t,q in links[:-1]:
            assert t>0 and b<len(bones)
            struct.pack_into('<f',data,q,t/total)
        assert abs(sum(struct.unpack_from('<f',data,q)[0] for _,_,q in links[:-1])-1)<1e-7
        report.append([v,eps,[bones[b][0] for b,_,_ in links[:-1]]])
    assert len(report)==count
    data[start:start+4]=uint(len(groups)-1)
    # No skeleton or geometry edits. Serialize only actual influences.
    return bytes(data[:i-8*(count+1)]+data[i:]),report

def fix(root):
    a=root/'Resource/tx_meshes_0.brf'
    b=root/'Resource/tx_meshes_1.brf'
    g=a.read_bytes()
    assert g[:8]==lp('mesh') and g.endswith(lp('end'))
    name='tx_invisiblegloves'
    pos=g.index(lp(name))
    assert head_at(g,pos)[2]=='tx_transparent'
    from brfmesh import read_meshes
    meshes,end=read_meshes(g,8)
    rec=next(r for r in meshes if r['name']==name)
    tail=g[pos+len(lp(name)):rec['end']]
    extra=b''.join(lp(name[:-1]+x)+tail for x in 'lr')
    g=g[:8]+uint(len(meshes)+2)+g[12:end]+extra+g[end:]
    assert len(read_meshes(g,8)[0])==len(meshes)+2
    body=skeleton('human',20)
    horse=skeleton('horse',28)
    d,r=weights(b.read_bytes(),'tx_diwangjia',body,20,17)
    d,s=weights(d,'tx_song_horse.1',horse,31,2)
    assert len(read_meshes(d,22)[0])==u32(d,22)
    a.write_bytes(g)
    b.write_bytes(d)
    return dict(human=body,horse=horse,body_weights=r,horse_weights=s)
