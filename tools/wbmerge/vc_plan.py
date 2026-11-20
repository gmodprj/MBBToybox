"""VC 장비 이식 계획: 아이템 선별, 메시→brf→재질→텍스처 의존 추적, Complete 대비 이름 충돌."""
import collections
import json
import os
import re
import struct
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from wbfmt import read_lines

G = r"E:\SteamLibrary\steamapps\common\MountBlade Warband"
VC = os.path.join(G, "Modules", "Viking Conquest")
C = os.path.join(G, "Modules", "Prophesy of Pendor Complete")
OUT = sys.argv[1] if len(sys.argv) > 1 else None
TYPES = {1: 'horse', 2: 'one_handed', 3: 'two_handed', 4: 'polearm', 5: 'arrows', 6: 'bolts', 7: 'shield', 8: 'bow',
         9: 'crossbow', 10: 'thrown', 12: 'head', 13: 'body', 14: 'foot', 15: 'hand'}
ITP_MERCH = 0x00010000   # itp_merchandise (Native itm_sword_medieval_a 0x410002 등으로 확인)
ITP_UNIQUE = 0x00001000


def parse_items(d):
    L = read_lines(os.path.join(d, 'item_kinds1.txt')); items = []; i = 2
    while i < len(L):
        if L[i].startswith(' itm_'):
            t = L[i].split(); nm = int(t[3]); meshes = [(t[4 + 2 * k], int(t[5 + 2 * k])) for k in range(nm)]
            f = t[4 + 2 * nm:]
            rec = {'name': t[0], 'disp': t[1], 'plural': t[2], 'meshes': meshes, 'flags': int(f[0]), 'cap': int(f[1]),
                   'value': int(f[2]), 'modbits': int(f[3]), 'weight': float(f[4]), 'abund': int(f[5]),
                   'head': int(f[6]), 'body': int(f[7]), 'leg': int(f[8]), 'diff': int(f[9]), 'hp': int(f[10]),
                   'speed': int(f[11]), 'mspeed': int(f[12]), 'length': int(f[13]), 'ammo': int(f[14]),
                   'thrust': int(f[15]), 'swing': int(f[16]), 'raw_head': L[i]}
            nf = int(L[i + 1].strip()); fac_lines = L[i + 1:i + 2 + (1 if nf else 0)]
            k = i + 1 + len(fac_lines); nt = int(L[k].strip())
            rec['ntrig'] = nt; rec['raw'] = L[i:k + 1 + nt]
            items.append(rec); i = k + 1 + nt
        else:
            i += 1
    return items


def lp_strings(data):
    """길이접두(u32) 문자열과 위치."""
    for m in re.finditer(rb'([\x01-\x7f])\x00\x00\x00([\x20-\x7e]{1,127})', data):
        if len(m.group(2)) == m.group(1)[0]:
            yield m.start(), m.group(2).decode('latin-1')


def read_lp(data, p):
    n = struct.unpack_from('<I', data, p)[0]
    if n > 200:
        raise ValueError
    return data[p + 4:p + 4 + n].decode('latin-1'), p + 4 + n


def brf_index(d):
    """brf별: 메시이름→재질, 재질이름→(셰이더, 텍스처들), 텍스처 레코드 이름 집합(근사)."""
    idx = {}
    for f in os.listdir(os.path.join(d, 'Resource')):
        if not f.lower().endswith('.brf'):
            continue
        data = open(os.path.join(d, 'Resource', f), 'rb').read()
        sec = {}
        for name in (b'texture', b'shader', b'material', b'mesh', b'skeleton', b'body', b'skeleton_anim'):
            pat = struct.pack('<I', len(name)) + name
            p = data.find(pat)
            if p >= 0:
                sec[name.decode()] = p
        idx[f] = {'data': data, 'sec': sec}
    return idx


def material_of_mesh(data, start, name):
    """메시 레코드: name, flags(u32), material(str)"""
    p = data.find(struct.pack('<I', len(name)) + name.encode('latin-1'), start)
    res = []
    while p >= 0:
        try:
            q = p + 4 + len(name) + 4
            mat, _ = read_lp(data, q)
            if re.fullmatch(r'[\w.\-]+', mat):
                res.append(mat)
        except Exception:
            pass
        p = data.find(struct.pack('<I', len(name)) + name.encode('latin-1'), p + 1)
    return res


def material_def(data, name):
    """재질 레코드: name, flags(u32), shader, diffuseA, diffuseB, bump, enviro, spec"""
    pat = struct.pack('<I', len(name)) + name.encode('latin-1')
    p = data.find(pat)
    while p >= 0:
        try:
            q = p + 4 + len(name) + 4
            vals = []
            for _ in range(6):
                s, q = read_lp(data, q); vals.append(s)
            if all(re.fullmatch(r'[\w.\-]*', v) for v in vals) and vals[0]:
                return {'shader': vals[0], 'tex': [v for v in vals[1:] if v and v.lower() != 'none']}
        except Exception:
            pass
        p = data.find(pat, p + 1)
    return None


vc_items = parse_items(VC)
c_items = {r['name'] for r in parse_items(C)}
sel = [r for r in vc_items if (r['flags'] & 0xff) in TYPES and r['flags'] & ITP_MERCH and r['name'] not in c_items
       and r['ntrig'] == 0 and not r['flags'] & ITP_UNIQUE]
skipped_trig = [r['name'] for r in vc_items if (r['flags'] & 0xff) in TYPES and r['flags'] & ITP_MERCH and r['name'] not in c_items and r['ntrig']]
print('VC 아이템', len(vc_items), '| 선별(상점 장비, 비중복, 트리거 없음)', len(sel), '| 트리거 있어 제외', len(skipped_trig), skipped_trig[:8])
print('  종류별:', collections.Counter(TYPES[r['flags'] & 0xff] for r in sel))

vidx = brf_index(VC)
mesh_names = sorted({m for r in sel for m, _ in r['meshes']})
mesh_brf = {}; mesh_mat = {}
for m in mesh_names:
    for f, x in vidx.items():
        if 'mesh' in x['sec'] and struct.pack('<I', len(m)) + m.encode('latin-1') in x['data'][x['sec']['mesh']:]:
            mats = material_of_mesh(x['data'], x['sec']['mesh'], m)
            if mats:
                mesh_brf.setdefault(m, f); mesh_mat.setdefault(m, set()).update(mats)
missing_mesh = [m for m in mesh_names if m not in mesh_brf]
print('메시', len(mesh_names), '| brf에서 찾음', len(mesh_brf), '| 못 찾음', len(missing_mesh), missing_mesh[:10])
mats = sorted({mm for v in mesh_mat.values() for mm in v})
mat_def = {}; mat_brf = {}
for mm in mats:
    for f, x in vidx.items():
        if 'material' in x['sec']:
            d_ = material_def(x['data'][x['sec']['material']:], mm)
            if d_:
                mat_def[mm] = d_; mat_brf[mm] = f; break
print('재질', len(mats), '| 정의 찾음', len(mat_def), '| 못 찾음', [m for m in mats if m not in mat_def][:10])
print('  재질이 쓰는 셰이더:', collections.Counter(v['shader'] for v in mat_def.values()).most_common(12))
texs = sorted({t for v in mat_def.values() for t in v['tex']})
vtex = {f.lower(): f for f in os.listdir(os.path.join(VC, 'Textures'))}
ctex = {f.lower() for f in os.listdir(os.path.join(C, 'Textures'))} | {f.lower() for f in os.listdir(os.path.join(G, 'Textures'))}
tex_files = {}
for t in texs:
    k = t.lower() if t.lower().endswith('.dds') else t.lower() + '.dds'
    if k in vtex:
        tex_files[t] = vtex[k]
print('텍스처', len(texs), '| VC 폴더에 파일 있음', len(tex_files), '| 없음(공용/기본일 수 있음)', len(texs) - len(tex_files))
coll_tex = [v for v in tex_files.values() if v.lower() in ctex]
print('  Complete/기본 텍스처와 파일명 충돌', len(coll_tex), coll_tex[:10])
need_brf = sorted(set(mesh_brf.values()) | set(mat_brf.values()))
sz = sum(os.path.getsize(os.path.join(VC, 'Resource', f)) for f in need_brf) / 1048576
tsz = sum(os.path.getsize(os.path.join(VC, 'Textures', f)) for f in set(tex_files.values())) / 1048576
print(f'필요 brf {len(need_brf)}개 ({sz:.0f} MB): {need_brf}')
print(f'필요 텍스처 {len(set(tex_files.values()))}개 ({tsz:.0f} MB)')
# Complete 로드 리소스와 메시/재질 이름 충돌(근사: 길이접두 문자열 존재)
cstr = set()
loaded = []
for ln in read_lines(os.path.join(C, 'module.ini')):
    s = ln.split('#', 1)[0].strip()
    if s.startswith('load_mod_resource'):
        loaded.append(os.path.join(C, 'Resource', s.split('=', 1)[1].strip() + '.brf'))
    elif s.startswith('load_resource'):
        loaded.append(os.path.join(G, 'CommonRes', s.split('=', 1)[1].strip() + '.brf'))
for p in loaded:
    if os.path.exists(p):
        cstr |= {s for _, s in lp_strings(open(p, 'rb').read())}
print('Complete 로드 리소스와 이름 겹침: 메시', len([m for m in mesh_brf if m in cstr]), '| 재질', len([m for m in mat_def if m in cstr]))
if OUT:
    json.dump({'items': [r['name'] for r in sel], 'mesh_brf': mesh_brf, 'mat_brf': mat_brf, 'need_brf': need_brf,
               'tex_files': tex_files, 'mesh_collide': [m for m in mesh_brf if m in cstr], 'mat_collide': [m for m in mat_def if m in cstr]},
              open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
