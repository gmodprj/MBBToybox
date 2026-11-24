"""Warband BRF(ver 1) 최소 파서/작성기: 섹션 구성 확인, texture/material/shader 섹션 읽기·쓰기.
메시 등 기하 섹션은 해석하지 않고 섹션 경계만 찾는다(재질/텍스처 생성 파일에는 쓰지 않음)."""
import struct

SECTIONS = (b'texture', b'shader', b'material', b'mesh', b'skeleton', b'skeleton_anim', b'body', b'end')


def lp(d, p):
    n = struct.unpack_from('<I', d, p)[0]
    return d[p + 4:p + 4 + n].decode('latin-1'), p + 4 + n


def wlp(s):
    b = s.encode('latin-1'); return struct.pack('<I', len(b)) + b


def section_headers(d):
    """파일 안 섹션 헤더 위치(근사: 길이접두 섹션명 + 개수)."""
    out = []
    for name in SECTIONS:
        pat = struct.pack('<I', len(name)) + name
        p = d.find(pat)
        while p >= 0:
            cnt = struct.unpack_from('<I', d, p + 4 + len(name))[0] if name != b'end' else 0
            out.append((p, name.decode(), cnt))
            p = d.find(pat, p + 1)
    return sorted(out)


def read_textures(d, p):
    """texture 섹션: name, flags(u32)"""
    n = struct.unpack_from('<I', d, p)[0]; p += 4; recs = []
    for _ in range(n):
        name, p = lp(d, p); fl = struct.unpack_from('<I', d, p)[0]; p += 4
        recs.append((name, fl))
    return recs, p


def read_materials(d, p):
    """material 섹션: name, flags(u32), shader, diffA, diffB, bump, enviro, spec, 4 x f32"""
    n = struct.unpack_from('<I', d, p)[0]; p += 4; recs = []
    for _ in range(n):
        name, p = lp(d, p); fl = struct.unpack_from('<I', d, p)[0]; p += 4
        strs = []
        for _ in range(6):
            s, p = lp(d, p); strs.append(s)
        fl4 = d[p:p + 16]; p += 16
        recs.append({'name': name, 'flags': fl, 'shader': strs[0], 'tex': strs[1:], 'floats': fl4})
    return recs, p


def find_section(d, name):
    pat = wlp(name); p = d.find(pat)
    return None if p < 0 else p + len(pat)


def write_brf(path, textures, materials):
    out = wlp('rfver ') + struct.pack('<I', 1)
    if textures:
        out += wlp('texture') + struct.pack('<I', len(textures))
        for name, fl in textures:
            out += wlp(name) + struct.pack('<I', fl)
    if materials:
        out += wlp('material') + struct.pack('<I', len(materials))
        for m in materials:
            out += wlp(m['name']) + struct.pack('<I', m['flags']) + wlp(m['shader'])
            for t in m['tex']:
                out += wlp(t)
            out += m['floats']
    out += wlp('end')
    with open(path, 'wb') as f:
        f.write(out)
