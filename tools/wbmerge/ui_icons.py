"""PCTF·OSO·OMCS 화면 아이콘(2026-12-01, A124). 그림(icons/sheet*.jpg, 한 장에 4x4, Antigravity CLI로 새로 그린 것)을 아틀라스로 만든다.
묶음 둘: ic_ui 64개(sheet1~4.jpg, 8x8 아틀라스), ic_od 12개(sheet6.jpg, 4x4 아틀라스). sheet5.jpg는 DFES(dfes_patch.py)가 ic_dfes로, sheet7.jpg는 전장 지휘(rtc_patch.py)가 ic_rtc로 쓴다.

사용: py -I -X utf8 ui_icons.py <모듈 폴더> <출력 폴더>
출력: meshes.txt(끝에 mesh_ic_* 76개 = 64 + 12, 이미 있으면 그대로), Resource/ic_ui.brf·ic_od.brf, Textures/ic_ui.dds·ic_od.dds,
      module.ini(load_mod_resource 두 줄: ic_ui, ic_od).
메시 한 장 = 높이 100, 너비 70 단위(16:9에서 정사각으로 보임)를 크기 1000으로. 왼쪽 아래가 기준점. 먹갈색 한 색이고 overlay_set_color로 바꾼다."""
import os
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from brf import wlp  # noqa: E402
from wbfmt import read_lines, write_lines  # noqa: E402
from port_items import split_tail  # noqa: E402

NAMES = ['barracks', 'training', 'school', 'storage', 'stable', 'supply', 'admin', 'infirmary', 'command', 'armory', 'warhq', 'quarters', 'finance', 'report', 'patrol', 'force',
         'cmd', 'army', 'order', 'group', 'lord', 'budget', 'tree', 'workshop', 'promote', 'recruit', 'check', 'settings', 'preset', 'help', 'equip', 'siege',
         'follow', 'move', 'compass', 'defend', 'attack', 'ladder', 'join', 'home', 'idle', 'reinforce', 'retreat', 'auto', 'cancel', 'add', 'remove', 'leader',
         'rally', 'edit', 'rename', 'active', 'copy', 'reset', 'clear', 'link', 'unlink', 'root', 'stats', 'preview', 'checklist', 'save', 'load', 'loyal']
NAMES_OD = ['cko', 'improve', 'gender', 'noble', 'switch_order', 'cheat',
            'grandmaster', 'quest', 'quest_step', 'relation', 'rebuild', 'export_castle']      # OSO_20·OSO_21. 12개 모두 sheet6.jpg에서 나온다
CELL, COLS, ROWS = 128, 8, 8
W, H = 70, 100
TEX, MAT, INK = 'ic_ui', 'ic_ui', (42, 26, 14)


def atlas(sheets=('sheet1.jpg', 'sheet2.jpg', 'sheet3.jpg', 'sheet4.jpg'), cols=COLS, rows=ROWS):
    """RGBA 아틀라스: 어두운 곳이 불투명, 색은 먹갈색 하나(흰색을 넣으면 overlay_set_color가 먹으므로 흰색으로 두고 화면에서 칠한다)."""
    from PIL import Image
    out = Image.new('RGBA', (CELL * cols, CELL * rows), (255, 255, 255, 0))
    for s, fn in enumerate(sheets):
        im = Image.open(os.path.join(HERE, 'icons', fn)).convert('L'); w, h = im.size
        for k in range(16):
            a = im.crop((w * (k % 4) // 4, h * (k // 4) // 4, w * (k % 4 + 1) // 4, h * (k // 4 + 1) // 4)).point(lambda v: 255 - v).point(lambda v: 0 if v < 24 else v)
            box = a.getbbox(); a = a.crop(box); r = (CELL - 12) / max(a.size); a = a.resize((max(1, round(a.width * r)), max(1, round(a.height * r))), Image.LANCZOS)
            n = k + 16 * s; cell = Image.new('L', (CELL, CELL), 0); cell.paste(a, ((CELL - a.width) // 2, (CELL - a.height) // 2))
            out.paste(Image.merge('RGBA', [Image.new('L', (CELL, CELL), 255)] * 3 + [cell]), (CELL * (n % cols), CELL * (n // cols)))
    return out


def dds(im):
    """A8R8G8B8 비압축 + 밉맵."""
    from PIL import Image
    lv, b = [], im
    while True:
        r, g, bl, al = b.split(); lv.append(Image.merge('RGBA', (bl, g, r, al)).tobytes())
        if b.size == (1, 1):
            break
        a = al.resize((max(1, b.width // 2), max(1, b.height // 2)), Image.BOX); b = Image.merge('RGBA', [Image.new('L', a.size, 255)] * 3 + [a])
    hd = struct.pack('<4s7I44x', b'DDS ', 124, 0x2100F, im.height, im.width, im.width * 4, 0, len(lv)) + struct.pack('<8I', 32, 0x41, 0, 32, 0xFF0000, 0xFF00, 0xFF, 0xFF000000) + struct.pack('<5I', 0x401008, 0, 0, 0, 0)
    assert len(hd) == 128
    return hd + b''.join(lv)


def mesh(n, name, mat=MAT, cols=COLS, rows=ROWS):
    x, y = n % cols, n // cols; u0, u1, v1, v0 = x / cols, (x + 1) / cols, y / rows, (y + 1) / rows      # v는 아래가 큰 쪽
    pos = [(0, H / 1000, 0), (0, 0, 0), (W / 1000, H / 1000, 0), (W / 1000, 0, 0)]; uv = [(u0, 1 - v1), (u0, 1 - v0), (u1, 1 - v1), (u1, 1 - v0)]
    norm = b'\xff\xff\xff\xff' + struct.pack('<3f', 0, 0, 1) + struct.pack('<3f', 1, 0, 0) + b'\x01'
    o = wlp(name) + struct.pack('<I', 196608) + wlp(mat) + struct.pack('<I', 4) + b''.join(struct.pack('<3f', *p) for p in pos)
    o += struct.pack('<3I', 0, 0, 4) + b''.join(struct.pack('<I', i) + norm + struct.pack('<2f', *uv[i]) for i in range(4))
    return o + struct.pack('<I', 2) + struct.pack('<6I', 0, 1, 2, 3, 2, 1)


def brf(names=NAMES, tex=TEX, cols=COLS, rows=ROWS):
    b = wlp('rfver ') + struct.pack('<I', 1) + wlp('texture') + struct.pack('<I', 1) + wlp(tex + '.dds') + struct.pack('<I', 0)
    b += wlp('material') + struct.pack('<I', 1) + wlp(tex) + struct.pack('<I', 0x2001101) + wlp('simple_shader') + wlp(tex) + wlp('none') * 4 + struct.pack('<4f', 1, 0, 0, 0)
    return b + wlp('mesh') + struct.pack('<I', len(names)) + b''.join(mesh(i, f'ic_{n}', tex, cols, rows) for i, n in enumerate(names)) + wlp('end')


def add_meshes(L, names=NAMES):
    """meshes.txt 줄 목록에 아이콘을 끝에 더한다."""
    b, t = split_tail(L)
    if any(x.startswith(f'mesh_ic_{names[0]} ') for x in b):
        return L
    b += [f'mesh_ic_{n} 0 ic_{n} 0.000000 0.000000 0.000000 0.000000 0.000000 0.000000 1.000000 1.000000 1.000000' for n in names]; b[0] = str(len(b) - 1)
    return b + [''] * max(t, 1)


def write(mod, out, names=NAMES, tex=TEX, sheets=('sheet1.jpg', 'sheet2.jpg', 'sheet3.jpg', 'sheet4.jpg'), cols=COLS, rows=ROWS):
    for s in ('Resource', 'Textures'):
        os.makedirs(os.path.join(out, s), exist_ok=True)
    write_lines(os.path.join(out, 'meshes.txt'), add_meshes(read_lines(os.path.join(mod, 'meshes.txt')), names))
    with open(os.path.join(out, 'Resource', tex + '.brf'), 'wb') as f:
        f.write(brf(names, tex, cols, rows))
    with open(os.path.join(out, 'Textures', tex + '.dds'), 'wb') as f:
        f.write(dds(atlas(sheets, cols, rows)))
    with open(os.path.join(mod, 'module.ini'), 'rb') as f:
        L = f.read().split(b'\r\n')
    line = b'load_mod_resource = ' + tex.encode()
    if line not in L:
        L.insert(max(i for i, x in enumerate(L) if x.split(b'#')[0].strip().startswith(b'load_mod_resource')) + 1, line)
    with open(os.path.join(out, 'module.ini'), 'wb') as f:
        f.write(b'\r\n'.join(L))


def main(mod, out):
    write(mod, out)
    write(out, out, NAMES_OD, 'ic_od', ('sheet6.jpg',), 4, 4)      # 둘째 묶음: 앞 묶음을 쓴 출력에 더한다
    print(f'  화면 아이콘 {len(NAMES)}개 -> Resource/ic_ui.brf, Textures/ic_ui.dds, {len(NAMES_OD)}개 -> ic_od')


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
