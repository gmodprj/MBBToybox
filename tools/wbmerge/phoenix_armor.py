"""Build the approved Phoenix B pair in a NEW local sandbox from a verified safe backup.
No install step. Python 3.14 and Node.js. See docs/armor_sets/.
"""
import argparse
import csv
import hashlib
import json
from pathlib import Path
import shutil
import struct
import subprocess
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import brf
import brfmesh
from wbfmt import parse_block, block_tokens

ROOT = HERE.parents[1]
BUILD = ROOT / 'build' / 'armor_sets'
BUNDLE = 'mbb_phoenix_b'
HAND, LEG = 'mbb_phoenix_gauntlets', 'mbb_phoenix_greaves'
HAND_BASE = 'pa_pop_gauntlets_02ir'
LEG_BASE = 'aqs_boots4'
PARTS = (
    (725, HAND, HAND_BASE, 'PegasusArmory_POP', 'pa_pop_gauntlets_01_1',
     'pa_pop_gauntlets_01_ir', 'Gauntlets', '건틀릿'),
    (776, LEG, LEG_BASE, 'pop_boots', 'narf_steel_greaves_5',
     'narf_steel_greaves_5', 'Greaves', '그리브'),
)
SUFFIXES = {
    HAND: [side + lod for side in ('L', 'R') for lod in ('', '.lod1', '.lod2', 'x', 'x.lod1')],
    LEG: ['', '.lod1', '.lod2', '.lod3', '.lod4'],
}
POUCH = 2834
COUNT = 2837
LOCAL = 17 << 56
# Name -> opcode, local id, trailing operands. The source digest also locks
# trigger identity, instruction order and the original referencing scripts.
BOUNDS = {
    'pctf_validate': [(32, 18, POUCH)],
    'pctf_eq_fill': [(6, 7, 1, POUCH)],
    'pctf_q_count': [(6, 2, 1, POUCH)],
    'uis_count': [(6, 2, 1, POUCH)],
    'prsnt_pctf_equip': [(6, 11, 1, POUCH)],
    'prsnt_uis_main': [(6, 2, 1, POUCH)],
    'prepare_dummy_and_wardrobe_for_upgrade': [(6, 9, 0, 2835)],
    'oso_ei_head': [(32, 7, 2835)],
    'oso_ei_export': [(3213, 3, 20, 2835)],
    'oso_ei_import': [(32, 10, 2835), (33, 21, 0, 2835)],
}
# Full safe manifest, canonicalised by path and digest (not machine-specific CSV).
BASE_HASH = '843558a9f7dc87e7514b7fe2ddab5aa6401c9bbec5f39c71444a5df2f9162bda'


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def sha(p):
    with p.open('rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()


def inventory(folder):
    rows = {}
    for p in sorted(folder.rglob('*')):
        require(not p.is_symlink() and not p.is_junction(), f'Unexpected link: {p}')
        if p.is_file():
            rows[p.relative_to(folder).as_posix()] = sha(p)
    return rows


def manifest(src):
    with (src.parent / 'module.csv').open(encoding='utf-8-sig') as f:
        rows = {r['file'].replace('\\', '/'): r['hash'].lower() for r in csv.DictReader(f)}
    digest = hashlib.sha256(json.dumps(rows, sort_keys=True).encode()).hexdigest()
    require(len(rows) == 5940 and digest == BASE_HASH, 'Expected 2026-12-18 safe snapshot')
    return rows


def verify_input(src):
    expected = manifest(src)
    require(inventory(src) == expected, 'Input differs from safe snapshot')
    return expected


def patch_blocks(raw, presentation):
    lines = raw.splitlines(keepends=True)
    wanted = {name for name in BOUNDS if name.startswith('prsnt_') == presentation}
    seen = set()
    for i, header in enumerate(lines):
        first = header.split(None, 1)
        if not first or first[0].decode('ascii', 'ignore') not in wanted:
            continue
        name = first[0].decode('ascii')
        require(name not in seen, 'Duplicate ' + name)
        seen.add(name)
        tokens = lines[i+1].decode('ascii').split()
        start = int(presentation)
        require(not presentation or float(tokens[0]) == -60, 'Expected load trigger')
        ops, end = parse_block(tokens, start)
        require(end == len(tokens), 'Trailing operations in ' + name)
        found, new = [], []
        for op, args in ops:
            if not ({POUCH, 2835} & set(args)):
                new.append([op, args])
                continue
            signature = (op, args[0] - LOCAL, *args[1:])
            require(signature in BOUNDS[name], f'{name}: unexpected {signature}')
            found.append(signature)
            if name == 'pctf_validate':
                # OR encoded item == POUCH+1 with encoded item > COUNT.
                new.append([31 | (1 << 30), [args[0], POUCH + 1]])
            new.append([op, [*args[:-1], COUNT]])
            if op == 6 and args[-1] == POUCH:
                # Failed loop-level condition skips just this iteration.
                new.append([31 | (1 << 31), [args[0], POUCH]])
        require(found == BOUNDS[name], 'Unmatched boundary ' + name)
        prefix = tokens[0] + '  ' if presentation else ' '
        lines[i+1] = (prefix + ' '.join(block_tokens(new)) + ' ' + '\r\n').encode()
    require(seen == wanted, f'Missing {wanted - seen}')
    return b''.join(lines)


def definitions(raw, lang):
    head = b'itemsfile version 3\r\n2835\r\n'
    require(raw.startswith(head) and raw.endswith(b'\r\n'), 'Unexpected item header')
    items = [l.split() for l in raw.splitlines() if l.lstrip().startswith(b'itm_')]
    require(len(items) == 2835 and items[-1][0] == b'itm_qualis_pouch', 'Item order changed')
    out = head.replace(b'2835', b'2837') + raw[len(head):]
    for i, key, base, _, _, _, en, ko in PARTS:
        item = items[i]
        hand = key == HAND
        name = 'itm_' + key
        require(name.encode() not in raw + lang, 'Item collision')
        item[0] = name.encode()
        item[1] = item[2] = ('Phoenix_Knight_' + en).encode()
        n = int(item[3])
        require(n == (2 if hand else 1), 'Unexpected mesh count')
        for j in range(4, 4+2*n, 2):
            require(item[j] == (base + ('L' if hand else '')).encode(), 'Unexpected source mesh')
            item[j] = (key + ('L' if hand else '')).encode()
        flags = 4 + 2*n
        item[flags] = str(int(item[flags]) & ~0x10000).encode()
        out += b'\r\n ' + b' '.join(item) + b'\r\n 0\r\n0\r\n'
        for suffix in ('', '_pl'):
            lang += f'{name}{suffix}|불사조 기사 {ko}\n'.encode()
    return out, lang


def assets(src, out):
    textures, materials, meshes = [], [], []
    for _, key, base, source, mat, tex, _, _ in PARTS:
        d = (src / 'Resource' / (source + '.brf')).read_bytes()
        require(d.startswith(brf.wlp('rfver ') + struct.pack('<I', 1)), 'BRF version')
        recs = brf.read_materials(d, brf.find_section(d, 'material'))[0]
        m, = [r for r in recs if r['name'] == mat]
        require(m['tex'][0] == tex, 'Wrong diffuse map')
        m['name'] = m['tex'][0] = key
        materials.append(m)
        flags = dict(brf.read_textures(d, brf.find_section(d, 'texture'))[0])[tex + '.dds']
        textures.append((key + '.dds', flags))
        records = brfmesh.read_meshes(d, brf.find_section(d, 'mesh'))[0]
        for suffix in SUFFIXES[key]:
            r, = [r for r in records if r['name'] == base + suffix]
            require(r['material'] == mat, 'Unexpected LOD material')
            # Only the two length-prefixed names change. Geometry and rigging stay intact.
            pos = r['start'] + len(brf.wlp(r['name']))
            meshes.append(brf.wlp(key + suffix) + d[pos:pos+4] + brf.wlp(key)
                          + d[pos+4+len(brf.wlp(mat)):r['end']])
        original = (src / 'Textures' / (tex + '.dds')).read_bytes()
        output = subprocess.check_output(['node', str(HERE / 'phoenix_material.cjs'),
                                          'hand' if key == HAND else 'leg'], input=original)
        require(output[:128] == original[:128] and len(output) == len(original), 'DDS format')
        (out / 'Textures' / (key + '.dds')).write_bytes(output)
    path = out / 'Resource' / (BUNDLE + '.brf')
    brf.write_brf(path, textures, materials)
    header = path.read_bytes().removesuffix(brf.wlp('end'))
    path.write_bytes(header + brf.wlp('mesh') + struct.pack('<I', len(meshes))
                     + b''.join(meshes) + brf.wlp('end'))


def generate(src, dest):
    # Always stage a delta outside Modules. No output path may already exist.
    src, dest = src.resolve(), dest.absolute()
    require(dest.resolve() == dest and dest.is_relative_to(BUILD) and not dest.exists(),
            'Choose a new directory under build/armor_sets')
    require(not BUILD.is_symlink() and not BUILD.is_junction(), 'Linked build folder')
    original = verify_input(src)
    def get(name):
        return (src / name).read_bytes()
    ko = get('languages/ko/item_kinds.csv')
    require(ko == get('languages/en/item_kinds.csv'), 'Language files diverged')
    items, lang = definitions(get('item_kinds1.txt'), ko)
    data = {'item_kinds1.txt': items, 'languages/en/item_kinds.csv': lang,
            'languages/ko/item_kinds.csv': lang,
            'module.ini': get('module.ini') + f'load_mod_resource = {BUNDLE}\r\n'.encode(),
            'scripts.txt': patch_blocks(get('scripts.txt'), False),
            'presentations.txt': patch_blocks(get('presentations.txt'), True)}
    out = dest / 'module'
    for directory in ['Resource', 'Textures', 'languages/en', 'languages/ko']:
        (out / directory).mkdir(parents=True)
    assets(src, out)
    for name, content in data.items():
        (out / name).write_bytes(content)
    delta = inventory(out)
    require(len(delta) == 9 and (original.keys() & delta.keys()) == data.keys(), 'Unexpected output set')
    with (dest / 'changes.csv').open('w', encoding='utf-8', newline='') as f:
        w = csv.writer(f)
        w.writerow(['file', 'before', 'after'])
        for name, h in sorted(delta.items()):
            w.writerow([name, original.get(name, ''), h])
    return delta


def assemble(src, delta, dest):
    dest = dest.absolute()
    require(dest.resolve() == dest and dest.is_relative_to(BUILD) and not dest.exists(), 'Unsafe target')
    original = verify_input(src)
    changes = inventory(delta)
    with (delta.parent / 'changes.csv').open(encoding='utf-8') as f:
        require(changes == {r['file']: r['after'] for r in csv.DictReader(f)}, 'Delta changed')
    shutil.copytree(src, dest)
    for name in changes:
        shutil.copy2(delta / name, dest / name)
    require(inventory(dest) == original | changes, 'Assembled module mismatch')


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('source', type=Path)
    cli.add_argument('output', type=Path)
    cli.add_argument('--assemble', type=Path)
    args = cli.parse_args()
    print('Generated', len(generate(args.source, args.output)), 'files', flush=True)
    if args.assemble:
        assemble(args.source, args.output / 'module', args.assemble)
        print('Verified', args.assemble)
