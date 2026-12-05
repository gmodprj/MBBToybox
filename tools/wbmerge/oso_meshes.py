"""OSO 목록 줄 버튼 메시(빌드 16단계, A122). 파티 화면 부대 목록의 줄(pop_ui.brf의 party_member_button)을 본떠
양 끝 장식은 비율 그대로, 가운데만 늘인 줄을 너비별로 만든다(통째로 늘이면 장식이 찌그러진다).

사용: py -I -X utf8 oso_meshes.py <모듈 폴더> <출력 폴더>
출력: <출력>/Resource/oso_ui.brf, <출력>/module.ini(load_mod_resource = oso_ui 한 줄 추가, 이미 있으면 그대로).
재질·텍스처는 게임 것을 이름으로 쓴다(복사하지 않음)."""
import os
import struct
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import brfmesh  # noqa: E402
from brf import wlp  # noqa: E402

ROW_WIDTHS = {'s': 355, 'l': 900, 'c': 172}      # 시설(왼쪽 열), 나머지 목록, 순찰대 칸(OSO_23, 5칸 x 172 + 간격 10 = 900)
ROW_H = 34
SRC, SRC_DOWN = 'party_member_button', 'party_member_button_pressed'
BODY_H = 0.058                         # 원본 줄 몸통 높이(게임 내 실측 2026-11-30)
BODY_L, BODY_R = -0.060, 0.530         # 원본 줄 몸통의 왼쪽·오른쪽 끝(만든 줄에서는 0과 너비)
CUT_L, CUT_R = 0.020, 0.450            # 이 사이만 늘인다(장식 밖)


def decode(d, name):
    m = next(x for x in brfmesh.read_meshes(d, brfmesh.sections(d)['mesh'])[0] if x['name'] == name)
    b = d[m['start']:m['end']]; end = brfmesh.head_at(d, m['start'])[3] - m['start']
    u = lambda p: struct.unpack_from('<I', b, p)[0]  # noqa: E731
    pos = [struct.unpack_from('<3f', b, end - 48 + 12 * i) for i in range(4)]
    if u(end - 52) != 4 or u(end) or u(end + 4) or u(end + 8) != 4:
        raise SystemExit(f'{name}: 네 점 판이 아니다')
    p = end + 12; vs = []
    for _ in range(4):
        vs.append((u(p), b[p + 4:p + 33], struct.unpack_from('<2f', b, p + 33))); p += 41
    nf = u(p); faces = [struct.unpack_from('<3I', b, p + 4 + 12 * i) for i in range(nf)]; p += 4 + 12 * nf
    if nf != 2 or p != len(b) or sorted(v[0] for v in vs) != [0, 1, 2, 3]:
        raise SystemExit(f'{name}: 형식이 예상과 다르다 {nf} {p} {len(b)}')
    return dict(material=m['material'], flags=m['flags'], pos=pos, verts=vs, faces=faces)


def make(src, name, w):
    """원본 네 점 판을 가로 3조각(4열 x 2행)으로. 텍스처 좌표는 원본 안에서 선형 보간."""
    xs, ys = [p[0] for p in src['pos']], [p[1] for p in src['pos']]
    x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
    uv = {(src['pos'][v[0]][0] == x1, src['pos'][v[0]][1] == y1): v for v in src['verts']}
    k = ROW_H / 1000 / BODY_H; W = w / 1000
    cols = [(x0, (x0 - BODY_L) * k), (CUT_L, (CUT_L - BODY_L) * k), (CUT_R, W - (BODY_R - CUT_R) * k), (x1, W + (x1 - BODY_R) * k)]
    pos, verts = [], []
    for sx, dx in cols:
        t = (sx - x0) / (x1 - x0)
        for top in (False, True):
            a, b = uv[(False, top)], uv[(True, top)]
            mix = lambda i: tuple(p + (q - p) * t for p, q in zip(a[i], b[i]))  # noqa: E731
            verts.append((len(pos), a[1], mix(2))); pos.append((dx, (y1 if top else y0) * k, 0.0))
    # 원본과 같은 감는 방향
    f = src['faces'][0]; p = [src['pos'][src['verts'][i][0]] for i in f]
    ccw = (p[1][0] - p[0][0]) * (p[2][1] - p[0][1]) - (p[1][1] - p[0][1]) * (p[2][0] - p[0][0]) > 0
    faces = []
    for c in range(3):
        bl, tl, br, tr = 2 * c, 2 * c + 1, 2 * c + 2, 2 * c + 3
        faces += [(bl, br, tr), (bl, tr, tl)] if ccw else [(bl, tr, br), (bl, tl, tr)]
    o = wlp(name) + struct.pack('<I', src['flags']) + wlp(src['material']) + struct.pack('<I', len(pos)) + b''.join(struct.pack('<3f', *q) for q in pos)
    o += struct.pack('<3I', 0, 0, len(verts)) + b''.join(struct.pack('<I', i) + m + struct.pack('<2f', *a) for i, m, a in verts)
    return o + struct.pack('<I', len(faces)) + b''.join(struct.pack('<3I', *f) for f in faces)


def main(mod, out):
    with open(os.path.join(mod, 'Resource', 'pop_ui.brf'), 'rb') as f:
        d = f.read()
    recs = [make(decode(d, s), f'oso_row_{k}{suf}', w) for k, w in ROW_WIDTHS.items() for s, suf in ((SRC, ''), (SRC_DOWN, '_down'))]
    b = wlp('rfver ') + struct.pack('<I', 1) + wlp('mesh') + struct.pack('<I', len(recs)) + b''.join(recs) + wlp('end')
    got = brfmesh.read_meshes(b, brfmesh.sections(b)['mesh'])[0]
    if len(got) != len(recs):
        raise SystemExit('만든 BRF를 다시 읽지 못했다')
    os.makedirs(os.path.join(out, 'Resource'), exist_ok=True)
    with open(os.path.join(out, 'Resource', 'oso_ui.brf'), 'wb') as f:
        f.write(b)
    with open(os.path.join(mod, 'module.ini'), 'rb') as f:
        L = f.read().split(b'\r\n')
    line = b'load_mod_resource = oso_ui'
    if line not in L:
        last = max(i for i, x in enumerate(L) if x.split(b'#')[0].strip().startswith(b'load_mod_resource'))
        L.insert(last + 1, line)
    with open(os.path.join(out, 'module.ini'), 'wb') as f:
        f.write(b'\r\n'.join(L))
    print(f'  OSO 줄 버튼 메시 {len(recs)}개 -> Resource/oso_ui.brf')


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
