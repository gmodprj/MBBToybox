"""기사단 전용 지도 아이콘. 기존 메시나 세력 텍스처를 참조하지 않는다."""
from hashlib import sha256
from math import cos, pi, sin
from pathlib import Path
from struct import pack
import subprocess

from brf import wlp
from port_items import PortError
from wbfmt import read_lines, write_lines

PNG = Path(__file__).resolve().parents[2] / 'build/order_banners/png'
RESOURCE = 'order_banners'
LINE = b'load_mod_resource = order_banners'
# fac_dragon_knights .. fac_player_knights 직전. 순서는 세이브의 아이콘 ID다.
ORDERS = {
    'dragon': '용 기사단',
    'lion': '사자 기사단',
    'immortal': '제국 불멸자',
    'windriders': '드샤 윈드라이더',
    'valkyrie': '발키리 자매단',
    'griffon': '그리폰 기사단',
    'falcon': '매 기사단',
    'raven': '까마귀창 기사단',
    'radiant': '광휘의 십자가 기사단',
    'clarion': '클라리온 콜 기사단',
    'dawn': '새벽 기사단',
    'ebony': '흑단 건틀릿 기사단',
    'shadow': '그림자 군단',
    'silvermist': '은빛안개 순찰대',
    'eventide': '황혼 기사단',
    'phoenix': '불사조 기사단',
    'shadowwolves': '그림자 늑대 기사단',
    'scorpion_assassin': '전갈 암살단',
    'kraken': '크라켄 숭배단',
}


# 승인된 원본 키별 지문. 파일명만 맞고 그림이 바뀐 경우도 거부한다.
PNG_HASH = {
    'clarion': 'e931255d80ba33dd6bdd13adb3e43bd51ae79255ca6c508d18525cfaba3afbbe',
    'dawn': '178e5a33d917eb3611fc401fc069abac0763496e61b90d3684e1f9dff0742a82',
    'dragon': '3cf59aac5997e7861504eed4918b63728142621b6a932674791142d597d816d6',
    'ebony': 'a7f3420f7184f93cde5423a4fa7f81cbe01406c48fbe2bdc07fdc44ca110625a',
    'eventide': '73bdcd8fff71bb352a84d9b75b316c1a242fcabd2bd6d05c243f3333c5462034',
    'falcon': '2843626fd74a3568d73db173d1b5e75560f66616aca506a6e342c5c046c4ebd0',
    'griffon': '005ee778ec15eecd0148e7f82e69faea22806e48b2085323368ec757768ebee1',
    'immortal': 'd004dc51df6353d34b36656e60caa493349d25bc411b8ddcc2a93d3acbed01bb',
    'kraken': '216129b0cfe2add421de72f1cc2947fa488244438706245fc115edb03069c08b',
    'lion': 'becfe87f1b896744dcb49516a7dd7d61722e9b7f8f214389f36f3199c8fb732a',
    'phoenix': '4d27e5db601a6249f2502ccf3c0b70bb80881f4b0d7c524875d631c614c9cf0c',
    'radiant': '242ca68ada9c641d2272f1b518e5235054ea67cbd5b0e49f155a502b74dd375a',
    'raven': '214154c899d7c9fb0d7560f05bcad71b4af4acd3db8d23b1fc9ffeba589d0e8f',
    'scorpion_assassin': '34fa80e03a88a30e9b40611a1b93132b24f2dbabfe0fe88b41923c63f28b6d7b',
    'shadow': 'c41ed829bd00f7e869c012e27d319ecf0984a638fcf9c65b056ead0fb603ba4e',
    'shadowwolves': 'bd8dc5d6caf32dd3d5369d0b578e577026ceb56f41437d58d282d1cbea45bf91',
    'silvermist': '9686f9a662202ba0832fe83b0685f0c86cd006d508882eb06a43b637ffe2103f',
    'valkyrie': '8774ea0d3baf748d1b73b3c7874cb72d59142a06f62bef01a3986744ebc71957',
    'windriders': '4dc7d424582c7c45c45eb9a93021c58c5a80941d2b3476d800a759b9c3c37df8',
}


def verify_png(folder):
    if {p.stem for p in folder.glob('*.png')} != set(ORDERS) or PNG_HASH.keys() != ORDERS.keys():
        raise PortError(f'기사단 PNG 19개를 확인하십시오: {folder}')
    for key, expected in PNG_HASH.items():
        if sha256((folder / (key + '.png')).read_bytes()).hexdigest() != expected:
            raise PortError(f'기사단 원본 불일치: {key}')


def plane(name, material, swatch=None):
    # ui_icons와 같은 좌하단 원점. 한 변 100 단위. 선택판은 천 가장자리 안쪽의 단색 부분을 쓴다.
    # WSE2가 재질별로 그리면 배경이 깃발을 덮을 수 있다. 104 x 190 칸의
    # 깃발(36,81)..(68,184)을 비워 그리는 순서에 의존하지 않는다.
    rects = [(0, 0, 1, 1)]
    if swatch is not None:
        left, right, bottom, top = 36/104, 68/104, 81/190, 184/190
        rects = [(0, 0, left, 1), (right, 0, 1, 1),
                 (left, 0, right, bottom), (left, top, right, 1)]
    points = [(x,y) for l,b,r,t in rects for x,y in ((l,t),(l,b),(r,t),(r,b))]
    data = wlp(name) + pack('<I', 196608) + wlp(material) + pack('<I', len(points))
    data += b''.join(pack('<3f', x / 10, y / 10, 0) for x, y in points)
    data += pack('<3I', 0, 0, len(points))
    for i, (x, y) in enumerate(points):
        u, v = (x, y) if swatch is None else (0.35 + 0.3*x, swatch + 0.05*y)
        data += pack('<II6fB2f', i, 0xffffffff, 0, 0, 1, 1, 0, 0, 1, u, v)
    data += pack('<I', 2 * len(rects))
    for j in range(0, len(points), 4):
        data += pack('<6I', j, j+1, j+2, j+3, j+2, j+1)
    return data


def mesh(name):
    # x가 앞면 법선, -y가 자유단, z가 높이. BRF에서 v=1이 위다.
    cols, rows = 4, 6
    vertices, faces = [], []
    for side in (1, -1):
        start = len(vertices)
        for r in range(rows + 1):
            for c in range(cols + 1):
                i = r * (cols + 1) + c
                u = c / cols
                vertices.append((i, (side, 0, 0), 1-u if side == 1 else u, 1-r/rows))
                if c and r:
                    a = start + i - cols - 2
                    b = a + cols + 1
                    for tri in [(a, a+1, b), (b, a+1, b+1)]:
                        faces.append(tri if side == 1 else tri[::-1])
    pole = (cols + 1) * (rows + 1)
    for k, normal in enumerate(((1, 0, 0), (0, 1, 0), (-1, 0, 0), (0, -1, 0))):
        j = len(vertices)
        for offset in (0, 1, 4, 5):
            vertices.append((pole + (k + offset) % 4 + (offset // 4)*4, normal, 0.028, 0.8))
        faces.extend([(j, j+1, j+2), (j+2, j+1, j+3)])

    def positions(phase):
        for r in range(rows + 1):
            for c in range(cols + 1):
                u, v = c / cols, r / rows
                wave = phase - u * 4.8 - v * 0.8
                yield (u * 0.095 * sin(wave), -0.65*u, 3.46 - 1.6*v - u*(0.045 + 0.026*cos(wave)))
        for z in (-0.36, 3.48):
            for x, y in ((1, -1), (1, 1), (-1, 1), (-1, -1)):
                yield (0.017*x, 0.017*y, z)

    def vectors(values):
        return pack('<I', len(values)) + b''.join(pack('<3f', *p) for p in values)

    data = bytearray(wlp(name) + pack('<I', 0x20000) + wlp(name))
    data += vectors(list(positions(0)))
    data += pack('<II', 0, 10)
    normals = vectors([n for _, n, _, _ in vertices])
    for time in [0, *range(100, 141, 5)]:
        phase = 0 if not time else 2*pi*(time-100)/40
        data += pack('<I', time) + vectors(list(positions(phase))) + normals
    data += pack('<I', len(vertices))
    for i, n, u, v in vertices:
        data += pack('<II5f', i, 0xffffffff, *n, u, v)
    data += pack('<I', len(faces))
    for tri in faces:
        data += pack('<III', *tri)
    return data


def build(src, out):
    verify_png(PNG)
    icons = read_lines(src / 'map_icons.txt')
    first = int(icons[1])
    if first != sum(bool(x.strip()) and x.split()[0][0].isalpha() for x in icons[2:]):
        raise PortError('지도 아이콘 개수 불일치')
    names = ['ob_' + key for key in ORDERS]
    if any(x.startswith('ob_') for x in icons):
        raise PortError('중복 기사단 아이콘')
    icons[1] = str(first + len(names))
    for name in names:
        icons.extend([f'{name} 0 {name} 0.300000 0 0 0 0 0', '', ''])
    write_lines(out / 'map_icons.txt', icons + [''])

    textures = out / 'Textures'
    textures.mkdir()
    subprocess.run(['pwsh', '-NoProfile', '-File', Path(__file__).with_name('order_textures.ps1'),
                    '-Source', PNG, '-OutputDir', textures], check=True)
    section = lambda key, count=len(names): wlp(key) + pack('<I', count)
    data = bytearray(wlp('rfver ') + pack('<I', 1) + section('texture'))
    for name in names:
        if (textures / (name + '.dds')).stat().st_size != 699180:
            raise PortError(f'DDS 크기: {name}')
        data += wlp(name + '.dds') + pack('<I', 765952)
    data += section('material', 2 * len(names))
    for name in names:
        data += wlp(name) + pack('<I', 0x1000100) + wlp('tex_mul_color_alpha')
        data += wlp(name) + wlp('none')*4 + bytes(16)
    for name in names:
        data += wlp(name + '_ui') + pack('<I', 0x2001101) + wlp('simple_shader')
        data += wlp(name) + wlp('none') * 4 + pack('<4f', 1, 0, 0, 0)
    flat = {n + '_ui': plane(n + '_ui', n + '_ui') for n in names}
    flat['ob_tile'] = plane('ob_tile', 'ob_windriders_ui', 0.12)
    flat['ob_tile_down'] = plane('ob_tile_down', 'ob_lion_ui', 0.12)
    data += section('mesh', len(names) + len(flat))
    for name in names:
        data += mesh(name)
    data += b''.join(flat.values())
    records = read_lines(src / 'meshes.txt')
    id_map = {x.split()[0]: i for i, x in enumerate(records[1:]) if x.strip()}
    if int(records[0]) != len(records)-2 or any('mesh_'+k in id_map for k in flat):
        raise PortError('화면 메시 수 또는 중복 확인')
    for key in flat:
        id_map['mesh_'+key] = len(records)-2
        records.insert(-1, f'mesh_{key} 0 {key} 0.000000 0.000000 0.000000 0.000000 0.000000 0.000000 1.000000 1.000000 1.000000')
    records[0] = str(len(records)-2)
    write_lines(out / 'meshes.txt', records)
    (out / 'Resource').mkdir()
    (out / 'Resource' / (RESOURCE + '.brf')).write_bytes(data + wlp('end'))

    ini = (src / 'module.ini').read_bytes()
    if LINE not in ini.splitlines():
        ini = ini.rstrip(b'\r\n') + b'\r\n' + LINE + b'\r\n'
    (out / 'module.ini').write_bytes(ini)
    return first, id_map
