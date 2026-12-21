"""Scope donor field effects to lead_charge and append only new records."""
from patch19 import *
from catalog import SOURCE, DIGEST, records, PREFIX
from folio import TAG, font_ok
import zipfile
from collections import Counter
B=BASE/'module'
I=4<<56
PT=8<<56
PS=14<<56
SPD=15<<56
SND=16<<56
AN=25<<56
Q={
203:'여와가 같은 편의 체력을 회복합니다.',
206:'치우가 아군의 공격력을 높입니다.',
210:'명계 천사가 적에게 피해를 줍니다.',
213:'신공표가 적의 전향을 유도합니다.',
216:'비렴이 아군의 이동 속도와 공격력을 높입니다.',
221:'조괄이 아군의 탄약 보충을 시도합니다.',
204:'한발이 적군의 보행과 기승 속도를 낮춥니다.',
208:'공공이 아군의 보행과 기승 속도를 높입니다.',
212:'문태사가 적군의 원거리 공격력을 낮춥니다.',
214:'도영이 적군의 명중률을 낮춥니다.',
215:'황비호가 아군의 체력을 강화합니다.',
218:'백기가 아군의 최대 체력을 높입니다.',
219:'몽염이 아군의 원거리 공격력과 재장전 속도를 높입니다.',
222:'항우가 아군 군마의 체력과 속도를 높입니다.',
220:'형가의 일격이 적을 쓰러뜨렸습니다.',
}
def put(k,v):return op(500,DATA,k,v)
def take(v,k):return op(520,v,DATA,k)
def parts(r):
    a=r.split()
    co,j=parse_block(a,3)
    re,k=parse_block(a,j)
    assert k==len(a)
    return a[:3],co,re
def trigger(time,co,re):
    row=' '.join(map(str,time))+'  '+block(co)+'  '+block(re)
    assert parts(row)[1:]==(co,re)
    return row
def append_table(root,k,new,old):
    path=k+'.txt'
    a=rows(root if (root/path).exists() else B,path)
    assert int(a[1])==old
    a[1]=str(old+len(new))
    (root/path).write_bytes(('\r\n'.join(a+[s for item in new for s in item])+'\r\n').encode())
def effects(z,root):
    a=records(z,'particle_systems.txt')
    start=[i for i,x in enumerate(a) if x.startswith('psys_')]+[len(a)]
    out=[]
    for j in (68,70,71,72):
        group=a[start[j]:start[j+1]]
        assert group[0].split()[2] in ('prt_mesh_dust_1','prt_mesh_snow_dust_1','prt_mesh_fire_1')
        out.append([group[0].replace('psys_','psys_tx_',1),*group[1:]])
    append_table(root,'particle_systems',out,100)
    prop=[x for x in records(z,'scene_props.txt') if x.startswith('spr_')][1074]
    assert prop=='spr_xingtian_jineng_biaojidian 0 0 0 0 0'
    append_table(root,'scene_props',[[prop.replace('spr_','spr_tx_',1),'']],1277)
    a=rows(root,'sounds.txt')
    src=records(z,'sounds.txt')
    n=int(a[1])
    assert len(a)==3+n+int(a[2+n]) and int(a[n+2])==646
    ext=[]
    defs=[]
    for j in [202,204]:
        r=src[int(src[1])+3+j].split()
        r[0]='snd_tx_'+r[0][4:]
        for ix in range(3,len(r),2):
            name,flags=src[2+int(r[ix])].split()
            assert name.startswith('kafei_xingtian_') and Path(name).name==name
            p=root/'Sounds'/('tx_'+name)
            assert not p.exists()
            p.write_bytes(z.read(PREFIX+'Sounds/'+name))
            r[ix]=str(n+len(ext))
            ext.append(' tx_'+name+' '+flags)
        defs.append(' '.join(r))
    a[1]=str(n+len(ext))
    a[n+2]='648'
    a[n+2:n+2]=ext
    replace(root,'sounds.txt',a+defs)

def field(z,root,q):
    mt=records(z,'mission_templates.txt')
    new=[]
    def original(j):return parts(mt[j-1])
    # Slots 200..206 are reserved on the TX control record only. No UI variables.
    entry=[put(200,701),put(201,-1),put(202,-1),put(203,0),put(204,3),put(205,-1)]
    new.append(trigger([-19,0,100000000],[],entry))
    new.append(trigger([-30,0,100000000],[],[put(200,0),*entry[1:]]))
    mapping={T+205:T+3590,SPD+1074:SPD+1277}
    mapping.update({PS+a:PS+100+b for b,a in enumerate((68,70,71,72))})
    mapping.update({SND+a:SND+b for a,b in [(202,646),(204,647),(151,350),(106,106),(121,120),(111,110)]})
    def xt(seq):
        out=[]
        for n,a in seq:
            if n==505 and a[1]==46:out.append(put(205,a[2]));continue
            if n==525 and a[2]==46:out.append(take(a[0],205));continue
            if n==2133 and G+1255<=a[0]<=G+1258:
                out.append(put(201+a[0]-G-1255,a[1]));continue
            if n==1770 and a[0]==G+1256:
                out.extend([op(n,L+22,a[1]),put(202,L+22)]);continue
            if n==2105 and a[0]==G+1258:
                out.extend([take(L+22,204),op(n,L+22,1),put(204,L+22)]);continue
            if any(v in (AN+496,AN+506,AN+516) for v in a):
                # The corresponding PoP ids are poses or reserved. No substitution.
                continue
            b=[]
            for v in a:
                if G+1255<=v<=G+1258:
                    loc=L+20+v-G-1255
                    out.append(take(loc,201+v-G-1255))
                    b.append(loc)
                else:
                    assert v in mapping or v>>56 not in (2,5,14,15,16)
                    b.append(mapping.get(v,v))
            out.append(op(n,*b))
        return out
    for j in range(405,409):
        time,co,re=original(j)
        if j==408:
            co=xt(co)+[take(L+24,201),op(30,L+24,0),op(1702,L+24),op(1718,L+25,L+24),eq(L+25,T+3590)]
        else:co=xt(co)
        new.append(trigger(time,co,xt(re)))
    for j in (419,420):
        time,co,re=original(j)
        assert not co
        if j==419:
            assert re[53]==op(5) and re[54]==eq(L+1,T+203)
            re=re[:7]+re[54:]
        out=[]
        speaker=None
        for n,a in re:
            if n==31 and a[0]==L+1 and a[1]>>56==5:speaker=a[1]-T
            if n==2322 or 22 in [x>>56 for x in a] or 1122<=n<=1126:
                if n==1106 and a[0]!=TAG+516:out.append(op(1106,q(Q[speaker]),a[1]))
                continue
            if n==565 and a[1]==38:
                # 38 is a donor agent slot, never consult the host's slot.
                out.append(op(565,L+12,90,L+14))
                continue
            assert not any(v>>56 in (2,4,22) for v in a)
            out.append(op(n,*[v+3385 if v>>56==5 else v for v in a]))
        new.append(trigger(time,[],out))
    # Preserve the host's damage result unless the explicit immunity matches.
    time,co,re=original(426)
    assert co==[eq(G+1260,701)] and len(re)==920
    def remap(r):
        n,a=r
        return op(n,*[v+3385 if v>>56==5 else v for v in a])
    hit=[op(2071,L),op(2072,L+1),op(30,L,0),op(1712,L),
         # Initial maximum HP for Nuwa, donor 426 operations 10..21.
         op(4),op(1704,L),op(1718,L+14,L),op(33,L+14,3385,4695),op(545,L,90,0),
         op(1720,L+6,L,1),op(1720,L+7,L,0),op(2122,L+8,L+6,100),
         op(4),eq(L+7,0),op(2105,L+7,1),op(3),op(2108,L+8,L+7),op(505,L,90,L+8),op(3),
         op(4),op(NEG|1704,L),op(1715,L+9,L),
         op(32,L+9,-1),op(1718,L+60,L+9),*[remap(r) for r in re[896:898]],op(2075,0),
         op(5),op(1704,L),op(1718,L+14,L),*[remap(r) for r in re[901:903]],
         op(30,L+1,0),op(1704,L+1),op(1726,L+4,L+1,0),op(32,L+4,-1),op(1570,L+21,L+4),
         *re[903:907],op(2075,0),op(3),op(4),op(30,L+1,0),op(1704,L+1),
         op(1718,L+13,L+1),*[remap(r) for r in re[910:914]],op(1106,q(Q[220])),op(3)]
    new.append(trigger(time,[op(540,DATA,200,701)],hit))
    return new
def rewards(z,q):
    src=records(z,'triggers.txt')
    init=[setv(L+1,0)]
    results=[]
    def grant(a):
        assert a[0]==T and a[1]>>56==4 and a[2] in (0,17)
        return op(1530,T,a[1]+3065,a[2])
    # 300 is the migration flag, 301 distinct victories, 302 completion.
    # 310..328 store the last fully processed victory for each template.
    for j in range(19):
        time,cond,ops=parts(src[50+j])
        idx=310+j
        pt=PT+371+j
        assert cond[0]==op(2302,REG+20,pt-312)
        init.extend([op(2302,L,pt),put(idx,L),op(4),op(32,L,0),op(2105,L+1,1),op(3)])
        first=[grant(a) for n,a in ops if n==1530 and a[1]>>56==4]
        assert len(first) in (1,2,3)
        # Reserve capacity before any roll, retry a blocked event without consuming it.
        pre=[op(540,DATA,300,1),op(2302,L,pt),take(L+1,idx),op(32,L,L+1)]
        tail=next(k for k,(n,a) in enumerate(ops) if n==2135 and a[-1]==19)
        count=ops[tail+1][1][-1]
        assert count in [L+9,L+10] and ops[tail-1]==op(4)
        body=[take(L+18,idx),take(L+1,idx),take(L+2,301),op(2167,L+3,T),op(4),eq(L+1,0),op(30,L+3,len(first)),*first,
              op(2105,L+2,1),put(301,L+2),put(idx,1),op(1106,q('천현열전 첫 격파 보상을 받았습니다.')),
              op(5),op(32,L+1,0),setv(L+4,1),op(4),op(30,L+2,19),setv(L+4,2),op(3),
              op(30,L+3,L+4),op(2105,L+1,1),setv(count,L+1)]
        for n,a in ops[tail-1:-1]:
            assert n&0x3fffffff in (4,5,3,31,32,33,30,2135,2136,1530),n
            body.append(op(n,*[x+3065 if x>>56==4 else L+2 if x==G+1211 else x for x in a]))
        body.extend([put(idx,L+1),op(3)])
        # Grant progress once per processed event. Do not touch host troop slots 162/163.
        gain,=[a[1] for n,a in ops if n==2105 and a[0]==G+1210]
        at=next(k for k,(n,a) in enumerate(ops) if n==520 and a[-1]==163)
        assert ops[at-3:at]==[op(2272,L+1),op(2108,L+1,15),op(2105,L+1,20)]
        assert ops[at+1:at+4]==[op(NEG|30,L+8,L+1),op(NEG|32,L+8,65),op(2105,L+8,2)]
        body.extend([op(4),take(L+19,idx),op(32,L+19,L+18),take(L+20,304),op(2105,L+20,gain),
                     put(304,L+20),*ops[at-3:at],take(L+8,303),*ops[at+1:at+4],put(303,L+8),
                     op(1106,q('천현열전 신력이 2 올랐습니다.')),op(3)])
        results.append(trigger(time,pre,body))
    init.extend([put(301,L+1),op(4),eq(L+1,19),put(302,1),op(3),put(300,1)])
    t,co,re=parts(src[69])
    final=[grant(a) for n,a in re if n==1530]
    assert len(final)==11
    results.append(trigger(t,[op(540,DATA,301,19),op(540,DATA,302,0),op(2167,L,T),op(30,L,11)],
                           [*final,put(302,1),op(1106,q('천현열전 군단 열아홉 곳을 모두 격파해 보상을 받았습니다.'))]))
    return [trigger([0,0,100000000],[op(540,DATA,300,0)],init),*results]

def damage(z):
    """Use only the single-player armor branches. Never replace PoP hit logic."""
    _,cond,r=parts(records(z,'mission_templates.txt')[425])
    src=[cond[0],*r]
    assert len(src)==921 and src[185]==eq(L+3,9) and src[607]==eq(L+3,8)
    # Append inside the existing result chain. Locals 0..6 are read-only
    # except for 3, which contains the damage already returned by PoP.
    def remap(value):
        if value>>56==17:
            return {0:L+1,1:L+2,2:L+3,3:L+4}.get(value-L,value+8)
        if value>>56==5:return value+3385
        return value
    # Scoped to TX participants. Ordinary PoP hits, setup and non-weapons
    # fall through without affecting the previous damage or consuming RNG.
    seq=[op(4),op(540,DATA,200,701),op(NEG|31,G+2918,2),op(32,L+3,0),
         op(30,L+1,0),op(30,L+2,0),op(1712,L+1),op(1712,L+2),
         op(1704,L+1),op(1704,L+2),op(NEG|31,L+1,L+2),
         op(1718,L+22,L+1),op(1718,L+21,L+2),
         op((1<<30)|33,L+22,3385,4695),op(33,L+21,3385,4695),
         op(1770,L+25,L+1),op(1770,L+26,L+2),op(1788,L+25,L+26),
         op(32,L,-1),op(1570,L+29,L),op(1700,L+20),
         op(4),eq(L+22,T),take(L+24,303),op(32,L+24,0),
         op(2121,L+27,100,L+24),op(2107,L+3,L+27),op(2108,L+3,100),op(3),
         op(4),eq(L+4,9),op(1710,20,L+1),op(1710,21,L+2)]
    for n,a in src[186:354]+src[606:642+1]:
        if n in (1106,1969):continue
        assert all(v>>56 in (0,-1,5,17) for v in a)
        seq.append(op(n,*map(remap,a)))
    seq.append(op(3))
    assert sum((n==4)-(n==3) for n,a in seq)==0
    return seq

def insert_damage(z,a):
    original=a[656]
    time,co,re=parts(original.decode())
    assert len(re)==24 and re[8][1][0]==(13<<56)+799 and re[9]==setv(L+3,REG)
    addition=damage(z)
    base=original.index(b'24 2075 1 -1')
    where=original.index(('2133 2 '+str(REG)+' '+str(L)).encode(),base)
    raw=(' '.join(block(addition).split()[1:])+' ').encode()
    a[656]=original[:base]+str(24+len(addition)).encode()+original[base+2:where]+raw+original[where:]
    assert parts(a[656].decode())==(time,co,re[:10]+addition+re[10:])
    assert a[656].replace(raw,b'',1).replace(str(24+len(addition)).encode()+b' 2075 1 -1',b'24 2075 1 -1',1)==original
    return original

def install(root):
    assert sha(SOURCE)==DIGEST
    qs=rows(root,'quick_strings.txt')
    ids={}
    def q(s):
        if s not in ids:
            num=int(qs[0])
            line='qstr_tx19_'+str(num)+' {!}'+s.replace(' ','_')
            assert font_ok(line),line
            ids[s]=TAG+num
            qs.append(line)
            qs[0]=str(num+1)
        return ids[s]
    with zipfile.ZipFile(SOURCE,metadata_encoding='gb18030') as z:
        effects(z,root)
        changes={'mission_templates.txt':(581,114,field(z,root,q)),
                 'triggers.txt':(1,45,rewards(z,q))}
    for k,(i,num,add) in changes.items():
        p=root/k
        assert not p.exists()
        original=(B/k).read_bytes().splitlines(keepends=True)
        assert int(original[i])==num
        a=original.copy()
        a[i]=str(num+len(add)).encode()+b'\r\n'
        a[i+1+num:i+1+num]=[x.encode()+b'\r\n' for x in add]
        if k=='mission_templates.txt':
            with zipfile.ZipFile(SOURCE,metadata_encoding='gb18030') as donor:
                original_hit=insert_damage(donor,a)
            # Scene agent only. Keep the visitor's persistent inventory intact.
            assert int(a[51])==17
            guard=[op(2071,L),op(1704,L),op(1707,L),op(1718,L+1,L),eq(L+1,T+4095),
                   op(540,DATA,40,L+1),op(540,DATA,41,G+271),op(1804,L+2,L,5),op(NEG|30,L+2,0)]
            for num_item in (3764,3765):
                guard.extend([op(4 if num_item==3764 else 5),op(2165,L+3,I+num_item,L+1),
                              op(32,L+3,0),op(1779,L,I+num_item)])
            guard.append(op(3))
            a[51]=b'18\r\n'
            a.insert(69,(trigger([-25,0,0],[],guard)+'\r\n').encode())
        p.write_bytes(b''.join(a))
        check=p.read_bytes().splitlines(keepends=True)
        if k=='mission_templates.txt':
            del check[69]
            check[656]=original_hit
            check[51]=original[51]
        del check[i+1+num:i+1+num+len(add)]
        check[i]=original[i]
        assert check==original
    replace(root,'quick_strings.txt',qs)
    return {k:len(v[2]) for k,v in changes.items()}
