"""Post-link the verified Complete P6/32 + DPL copy. No writes to the game or saves."""
from io import BytesIO
from pathlib import Path
from struct import pack
from types import SimpleNamespace
import sys
from zipfile import ZipFile

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from PIL import Image
from catalog import SOURCE, PREFIX, DIGEST, check
from protect import ROOT, sha, read, save
from brf import wlp
from order_banner_assets import mesh
from dfes_dsl import iff, tri
from pf_hooks import sym, assemble
from port_items import KINDS
from wbfmt import load_names, parse_block, block_tokens

WORK = ROOT / 'build/tx_flags'
BACKUP = ROOT / 'backup/tx_flags_2026-12-28'
BASE = BACKUP / 'module'
OUT = WORK / 'module'
FIRST = 329
LINE = b'load_mod_resource = tx_neutral_flags'
RESOURCE = 'Resource/tx_neutral_flags.brf'
# Original faction IDs 7..19. Columns and rows are zero-based, not Warband mesh IDs.
ART = {7: ('a', 5, 0), 8: ('a', 4, 1), 9: ('a', 2, 0), 10: ('b', 6, 1),
       11: ('d', 3, 1), 12: ('a', 3, 1), 13: ('b', 5, 0), 14: ('a', 3, 0),
       15: ('c', 4, 0), 16: ('d', 5, 1), 17: ('zhao',), 18: ('chu',), 19: ('a', 1, 1)}
FACTIONS = (*range(7, 20), *range(29, 35))
NAMES = [f'tx_flag_{f:02d}' for f in FACTIONS]
PATCH = ['scripts.txt', 'module.ini', 'map_icons.txt']
NEW = [RESOURCE, *[f'Textures/{n}.dds' for n in NAMES]]


def artwork(z):
    def table(file):
        return z.read(PREFIX + file).decode('utf8').splitlines()

    scripts = table('scripts.txt')
    ops, _ = parse_block(scripts[scripts.index('game_start -1')+1].split(), 0)
    meshes = table('meshes.txt')[1:]
    fixed = {a[0] - (6 << 56): meshes[a[2] - (20 << 56)].split()[0][-1]
             for code, a in ops if code == 502 and a[1] == 15 and a[2] >> 56 == 20
             and 0 <= a[0] - (6 << 56) < 49}
    check(fixed == dict(zip(range(29, 35), 'fbcade')), fixed)
    sheets = {}
    for f in FACTIONS:
        if f in fixed:
            cell = ord(fixed[f]) - ord('a')
            spec = ('kingdoms', cell % 4, cell // 4)
        else:
            spec = ART[f]
        key = spec[0]
        if key not in sheets:
            path = ('zhanqi_' if len(spec) == 1 else 'banners_') + key + '.dds'
            sheets[key] = Image.open(BytesIO(z.read(PREFIX + 'Textures/' + path))).convert('RGB')
        sheet = sheets[key]
        if f == 10:
            box = (1050, 455, 1203, 844)
        elif len(spec) == 1:
            # Printed front of the original spear flag. Exclude the grey UV padding.
            box = (76, 5, 212, 185)
        else:
            _, col, row = spec
            w, h = ((227.5, 512) if key == 'kingdoms' else
                    (174, 430) if key in ('b', 'c') else (140, 341))
            box = (round(w*col)+5, round(h*row)+6, round(w*(col+1))-5, round(h*(row+1))-6)
        check(box[2] <= sheet.width and box[3] <= sheet.height, (f, box))
        yield sheet.crop(box)


def dds(image):
    # Same BGRA8 format as order_textures.ps1, including a complete 1x1 mip tail.
    header = [0] * 32
    header[:8] = [0x20534444, 124, 0x2100f, 512, 256, 1024, 0, 10]
    header[19:28] = [32, 0x41, 0, 32, 0xff0000, 0xff00, 0xff, 0xff000000, 0x401008]
    data = bytearray(pack('<32I', *header))
    for level in range(10):
        size = (max(1, 256 >> level), 512 >> level)
        data += image.resize(size, Image.Resampling.LANCZOS).convert('RGBA').tobytes('raw', 'BGRA')
    return bytes(data)


def resource():
    def section(name):
        return wlp(name) + pack('<I', len(NAMES))

    data = bytearray(wlp('rfver ') + pack('<I', 1) + section('texture'))
    for n in NAMES:
        data += wlp(n + '.dds') + pack('<I', 765952)
    data += section('material')
    for n in NAMES:
        data += wlp(n) + pack('<I', 0x1000100) + wlp('tex_mul_color_alpha')
        data += wlp(n) + wlp('none') * 4 + bytes(16)
    return data + section('mesh') + b''.join(mesh(n) for n in NAMES) + wlp('end')


def routes(src):
    pts = [x.split() for x in (src/'party_templates.txt').read_bytes().splitlines()
           if x.startswith(b'pt_')]
    check(len(pts) == 653, 'nation32 templates')
    result = {}
    for i, f in enumerate(FACTIONS):
        k = 13+i
        keys = [f'pt_tx{k}_chief{seat}' for seat in range(3)]
        if f >= 29:
            keys.append('pt_tx_0080')  # faction assigned after shared template spawns
        else:
            keys.extend(f'pt_tx_{j:04d}' for j in range(34, 78)
                        if j != 55 and int(pts[312+j][4]) == f+76)
        result[f] = keys
    check(sum(map(len, result.values())) == 106, '49 routes + 57 seats')
    return result


def sync(src):
    # Only the neutral state (0) owns these icons. Never overwrite a lord's banner.
    branches = []
    for i, (f, keys) in enumerate(routes(src).items()):
        tests = [f'or:eq :l1 {pt}' for pt in keys[:-1]] + [f'eq :l1 {keys[-1]}']
        branches.append([f'eq :l2 {76+f}', f'troop_slot_eq trp_tx32_state {109+64*(13+i)} 0',
                         *tests, f'assign :l4 {FIRST+i}'])
    return ['store_script_param_1 :l0', *iff(
        'gt :l0 p_parties_end', 'party_is_active :l0', 'party_get_template_id :l1 :l0',
        'or:is_between :l1 346 390', 'or:eq :l1 pt_tx_0080', 'is_between :l1 425 539',
        'party_get_banner_icon :l3 :l0', '!or:gt :l3 0', f'is_between :l3 {FIRST} {FIRST+19}',
        'store_faction_of_party :l2 :l0', 'assign :l4 0', *tri(*branches),
        '!eq :l3 :l4', 'or:gt :l4 0', f'ge :l3 {FIRST}', 'party_set_banner_icon :l0 :l4')]


def scripts(src):
    m = SimpleNamespace(N=load_names(src), kinds=KINDS)
    names = m.N['script']
    lines = (src/'scripts.txt').read_bytes().splitlines()
    check(len(names) == int(lines[1]) == 1684 and len(lines) == 2+2*len(names), 'script layout')
    names.append('tx_neutral_flag')
    call = 'call_script tx_neutral_flag '

    def hook(name, anchor, arg):
        pos = 3 + 2*names.index(name)
        tokens = lines[pos].decode().split()
        body, end = parse_block(tokens, 0)
        labels = [sym(op, m.N, KINDS) for op in body]
        check(end == len(tokens) and labels.count(anchor) == 1, (name, anchor))
        at = labels.index(anchor)+1
        body[at:at] = assemble([call+arg], m, name)
        lines[pos] = (' '+' '.join(block_tokens(body))+' ').encode()

    for i in range(49):
        hook(f'tx_patrol_{i}', f'troop_set_slot trp_tx_0918 {100+i} :l4', ':l4')
    hook('tx32_spawn', 'party_set_name :l8 qstr_tx32_band', ':l8')
    hook('omcs_banner_all', 'call_script ob_field :l0', ':l0')
    lines[1] = str(len(names)).encode()
    lines += [b'tx_neutral_flag -1', (' '+' '.join(block_tokens(assemble(sync(src), m, names[-1])))+' ').encode()]
    return b'\r\n'.join(lines)+b'\r\n'


def build(src=BASE):
    check(sha(SOURCE) == DIGEST, 'donor archive')
    check(sha(src/'scripts.txt') == '8463d48acb2723a75aa8471bd2aa7626eb39eaf705048a5e7e6bb771b1cd71c6',
          'P6/32 with final DPL correction required')
    ini = (src/'module.ini').read_bytes()
    anchor = b'load_mod_resource = order_banners\r\n'
    check(ini.count(anchor) == 1 and LINE not in ini, 'ini')
    icons = (src/'map_icons.txt').read_bytes()
    check(icons.splitlines()[1] == str(FIRST).encode() and b'tx_flag_' not in icons, 'icon prefix')
    icons = icons.replace(b'\r\n329\r\n', b'\r\n348\r\n', 1)
    icons += ''.join(f'{n} 0 {n} 0.300000 0 0 0 0 0\r\n\r\n\r\n' for n in NAMES).encode()
    files = {'module.ini': ini.replace(anchor, anchor+LINE+b'\r\n'), 'map_icons.txt': icons,
             'scripts.txt': scripts(src), RESOURCE: resource()}
    with ZipFile(SOURCE) as z:
        for name, img in zip(NAMES, artwork(z), strict=True):
            files[f'Textures/{name}.dds'] = dds(img)
    return files


if __name__ == '__main__':
    files = build()
    before = read(BACKUP/'before.json')
    check(OUT.resolve() == OUT and BASE.resolve() == BASE, 'unexpected path')
    for key in files:
        dest = OUT/key
        check(dest.resolve() == dest and (not dest.exists() if key in NEW else
              dest.stat().st_nlink == 1 and sha(dest) == before[key]), key)
    for key, data in files.items():
        (OUT/key).write_bytes(data)
    save(WORK/'patch.json', {key: sha(OUT/key) for key in files})
    print('Candidate', len(files), 'files, 19 flags')
