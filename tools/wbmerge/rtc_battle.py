"""Approved battle-review changes on the orders-live edition. Write a delta only."""
import argparse
import hashlib
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import order_battle as flags
import pf_hooks as hooks
from port_items import PortError
from wbfmt import block_tokens, load_names, parse_block

BASE = {
    'scripts.txt': 'bfd7a0ca1c895b122325160c96350e587c88a0ec999f038c1f0765b1ef2a6b2d',
    'presentations.txt': 'bb1dcd82eed7646a80e8c84f65838c0f818ff3865ca5c79a12e3b67fffc8aac1',
    'meshes.txt': 'e6904c3584d253516bf6c65d8b41fe8935743b3071b18aba7975f1d3e7eb47d1',
    flags.RESOURCE: '417aaff6c6eb5d69be06be5f1ba6ec3dc0c50a2ec7f822035d94e7041cc73ef8',
    'tableau_materials.txt': 'ef1a456350d8988b7c97629ac8464090cb9541c9f9c211c825b7fdce83b8a6b5',
    'mission_templates.txt': '762662436d499c585ddd578ada3782e75669fd1c10d672fb75e7632f752d7e91',
    'quick_strings.txt': '63e5a881351f0e208a9f70066cd18dba5899aff1537a9378683b54e854ea3624',
}


def digest(data):
    return hashlib.sha256(data).hexdigest()


def row_of(rows, name):
    found = [i for i, row in enumerate(rows) if row.startswith(name.encode()+b' ')]
    if len(found) != 1:
        raise PortError(f'{name} expected once, found {len(found)}')
    return found[0]


def patch_line(rows, index, mod, transform, trigger=None):
    tokens = rows[index].decode().split()
    if trigger is not None and float(tokens[0]) != trigger:
        raise PortError('Unexpected trigger')
    ops, end = parse_block(tokens, int(trigger is not None))
    if end != len(tokens):
        raise PortError('Trailing operation data')
    def asm(lines):
        return hooks.assemble(lines, mod, transform.__name__)
    out = transform(ops, mod.sym(ops), asm)
    prefix = ' ' if trigger is None else tokens[0]+'  '
    rows[index] = (prefix + ' '.join(block_tokens(out))+' \r\n').encode()


def build(src, dest, stage):
    if stage not in ('flags', 'hud', 'stand', 'all'):
        raise PortError('Unknown battle stage')
    src, dest = src.resolve(), dest.resolve()
    if dest.exists() or src in dest.parents or 'modules' in [s.lower() for s in dest.parts]:
        raise PortError('Use a new, separate working directory')
    original = {f: (src/f).read_bytes() for f in BASE}
    for f, expected in BASE.items():
        if digest(original[f]) != expected:
            raise PortError('Expected orders-live input: '+f)

    names = load_names(str(src))
    mod = hooks.Module(str(src), names)
    delta = {}
    scripts = original['scripts.txt'].splitlines(True)
    if stage in ('flags', 'all'):
        first, delta['meshes.txt'], delta[flags.RESOURCE] = flags.append_badges(
            original['meshes.txt'], original[flags.RESOURCE])

        def label(ops, text, asm):
            return ops[:-1] + asm(flags.label_ops(text, names, first))

        patch_line(scripts, row_of(scripts, flags.HOOK)+1, mod, label)
    if stage in ('hud', 'all'):
        from surface import battle_hud as hud
        for name, transform in [('rtc_dep_end', hud.finish), ('rtc_zone_hit', hud.zone),
                                ('rtc_drag_draw', hud.drag)]:
            patch_line(scripts, row_of(scripts, name)+1, mod, transform)
        screen = original['presentations.txt'].splitlines(True)
        start = row_of(screen, 'prsnt_rtc_cam')
        patch_line(screen, start+1, mod, hud.load, -60)
        patch_line(screen, start+2, mod, hud.run, -61)
        delta['presentations.txt'] = b''.join(screen)
    if stage in ('stand', 'all'):
        import rtc_stand
        for name, transform in rtc_stand.PATCHES.items():
            patch_line(scripts, row_of(scripts, name)+1, mod, transform)
    delta['scripts.txt'] = b''.join(scripts)
    dest.mkdir(parents=True)
    manifest = {}
    for name, data in delta.items():
        path = dest/'module'/name
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open('xb') as stream:
            stream.write(data)
        manifest[name] = dict(before=BASE[name], after=digest(data))
    (dest/'manifest.json').write_text(json.dumps(manifest, indent=2)+'\n', encoding='utf8')
    print(stage, len(delta), 'files:', ', '.join(sorted(delta)))


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('source', type=Path)
    cli.add_argument('output', type=Path)
    cli.add_argument('--stage', choices=['flags', 'hud', 'stand', 'all'], default='all')
    args = cli.parse_args()
    build(args.source, args.output, args.stage)
