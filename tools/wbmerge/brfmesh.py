"""BRF(ver 1) mesh 섹션의 레코드 경계를 찾는다. 기하 데이터는 해석하지 않고 원본 바이트를 그대로 옮기기 위한 도구.

메시 기하 형식은 판 번호마다 달라 끝까지 해석하지 않는다. 레코드 머리(이름, 플래그, 재질, 정점 위치 수)를 찾고
정점 위치 배열은 건너뛴다. 찾은 수가 섹션 헤더의 개수와 정확히 같을 때만 성공으로 본다.
"""
import re
import struct

LEN = re.compile(rb'[\x01-\x7f]\x00\x00\x00[\x20-\xff]')
NEXT_SECTIONS = (b'texture', b'shader', b'material', b'mesh', b'skeleton', b'skeleton_anim', b'body', b'end')


class BrfError(Exception):
    pass


def u32(d, p):
    if p + 4 > len(d):
        raise BrfError('끝을 넘음')
    return struct.unpack_from('<I', d, p)[0]


def lstr(d, p, limit=512):
    n = u32(d, p)
    if n > limit or p + 4 + n > len(d):
        raise BrfError(f'문자열 길이 {n}')
    return d[p + 4:p + 4 + n].decode('latin-1'), p + 4 + n


def _text(b):
    # 0xFF는 기하 데이터의 -1 등에서 나오는 값이라 이름으로 보지 않는다(큰 파일에서 머리 오탐 방지)
    return bool(b) and all(c >= 0x20 and c not in (0x7f, 0xff) for c in b)


def head_at(d, p):
    """p가 메시 머리이면 (이름, 플래그, 재질, 정점 위치 배열 끝)을 돌려준다."""
    if p + 4 > len(d):
        return None
    n = struct.unpack_from('<I', d, p)[0]
    if not 1 <= n <= 127 or p + 4 + n + 12 > len(d):
        return None
    name = d[p + 4:p + 4 + n]
    if not _text(name):
        return None
    q = p + 4 + n; flags = struct.unpack_from('<I', d, q)[0]; ml = struct.unpack_from('<I', d, q + 4)[0]
    if not 1 <= ml <= 127 or q + 8 + ml + 4 > len(d):
        return None
    mat = d[q + 8:q + 8 + ml]
    if not _text(mat):
        return None
    r = q + 8 + ml; npos = struct.unpack_from('<I', d, r)[0]; end = r + 4 + npos * 12
    if npos > 5_000_000 or end > len(d):
        return None
    return name.decode('latin-1'), flags, mat.decode('latin-1'), end


def read_meshes(d, p):
    """p = 'mesh' 뒤 개수 위치. [{name, material, flags, start, end}]와 섹션 끝을 돌려준다."""
    n = u32(d, p); p += 4; heads = []; q = p
    while len(heads) < n:
        m = LEN.search(d, q)
        if not m:
            break
        h = head_at(d, m.start())
        if h:
            heads.append((m.start(), h)); q = h[3]
        else:
            q = m.start() + 1
    if len(heads) != n or (heads and heads[0][0] != p):
        raise BrfError(f'메시 머리 {len(heads)} / 헤더 {n}')
    last_end = heads[-1][1][3] if heads else p
    tails = [x for x in (d.find(struct.pack('<I', len(s)) + s, last_end) for s in NEXT_SECTIONS) if x >= 0]
    if not tails:
        raise BrfError('다음 섹션을 찾지 못함')
    end = min(tails)
    r = last_end
    while True:
        m = LEN.search(d, r, end)
        if not m:
            break
        if head_at(d, m.start()):
            raise BrfError(f'헤더 {n}개 뒤에 메시 머리가 더 있음')
        r = m.start() + 1
    out = []
    for k, (st, (name, flags, mat, _)) in enumerate(heads):
        out.append(dict(name=name, material=mat, flags=flags, start=st, end=heads[k + 1][0] if k + 1 < n else end))
    return out, end


def sections(d):
    """파일 안 주요 섹션의 개수 위치."""
    out = {}
    for name in ('texture', 'shader', 'material', 'mesh', 'body', 'skeleton', 'skeleton_anim'):
        pat = struct.pack('<I', len(name)) + name.encode()
        q = d.find(pat)
        if q >= 0:
            out[name] = q + len(pat)
    return out
