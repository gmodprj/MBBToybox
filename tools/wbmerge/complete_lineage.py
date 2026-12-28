'''Verify the exact offline Complete release and reproduce from the last ui8 backup.'''
import csv
from hashlib import sha256
import json
from pathlib import Path
import shutil
import sys
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE / 'tianxuan')]
import latefix
from wbfmt import load_names, read_lines
from protect import ROOT, read, sha, check, save
from neutral_flags_install import files

BACK = ROOT/'backup'
WORK = ROOT/'build/complete_checks'
BK = BACK/'complete_checks_2026-12-29'
UI8 = BACK/'tianxuan_p6_2026-12-22'
NATION = BACK/'tianxuan_32_install_2026-12-23'
FLAGS = BACK/'tx_flags_2026-12-28'
GEAR = BACK/'order_ux_2026-12-28'
OUTPUT = WORK/'module'
# Anchors cover all module paths and digests. Each points at the next backup's
# input or the original installation's output, never at a moving build folder.
STEPS = (
    ('B4', BACK/'rtc_surface_safe_2026-12-18/module.csv', 'ea66bc5ce83938731f2f0abf7eea93913064bba41b6e4367f1d02b67bd77568c'),
    ('safe', BACK/'armor_live_2026-12-18/module.csv', '843558a9f7dc87e7514b7fe2ddab5aa6401c9bbec5f39c71444a5df2f9162bda'),
    ('b3', BACK/'orders_fit_2026-12-18/mod.json', 'afe44bdb7009c0d337356cc07ae855578dff1a89640f920cdb0572bb8df5d2d7'),
    ('orders', BACK/'rtc_battle_live_2026-12-19/module.json', 'eec5acb44461a112b0a48eb85c1099942f1cf9e39c6375082aaef9a0c7990e81'),
    ('battle-a3', BACK/'rtc_intra_live_2026-12-19/module.json', '6a9bdaf3e9e1d0c5f98504fd9969c04340ae9ce5dbd427bc4926d82bbdbc6765'),
    ('ui8', UI8/'module.json', '749864de1e9aed98cb4dbafad1e0bfcc5b234c0ac6fe716bbac2e3d58d050cb9'),
    ('P6', UI8/'installed.json', '7a43ae7375f3705a066918be0cf249c39770642a90ae8463cc34a05202b4ec4f'),
    ('32', NATION/'expected-run1.json', 'ca5486f254fa2e059fe729fe034a1efef047087e8650bf7c19c364c0f1416ebd'),
    ('DPL', NATION/'after.json', '77469866dbcbebe4ec92ea696b0e5a7700d40a1c340a209b1ab585b4d3c309f0'),
    ('flags', FLAGS/'after.json', '1cfd4bf1bc577f6342ad0d544e46845ed66112cb89bf437b3969cf1bbc1643af'),
    ('order-ux', GEAR/'after.json', '03bf000f01d3bdf4c86f0309c4adb7d2e5073c94781c5fd02ed92a7747880bf9'),
)


def require(ok, msg):
    if not ok:
        raise ValueError(msg)


def digest(table):
    return sha256(json.dumps(table, sort_keys=True).encode()).hexdigest()


def manifest(path):
    if path.suffix == '.json':
        return read(path)
    with path.open(encoding='utf-8-sig', newline='') as stream:
        return {r['file'].replace('\\', '/'): r['hash'].lower() for r in csv.DictReader(stream)}


def changed(a, b):
    require(a.keys() <= b.keys(), 'missing paths')
    return {k: v for k, v in b.items() if a.get(k) != v}


def history():
    states, owners, summary = {}, {}, {}
    prev = {}
    for name, path, expected in STEPS:
        now = manifest(path)
        require(digest(now) == expected, f'wrong {name} manifest')
        delta = changed(prev, now)
        summary[name] = dict(files=len(now), added=len(now)-len(prev),
                             replaced=len(delta)-(len(now)-len(prev)), sha256=expected)
        owners.update(dict.fromkeys(delta, name))
        states[name] = prev = now

    # Only a subset of C1 is recorded. Never label the whole baseline as B4 output.
    terrain = BACK/'rtc_terrain_b1_2026-12-17'
    c1 = manifest(terrain/'module.csv')
    rows = read(terrain/'install-b4/manifest.json')['files']
    b4 = {r['file'].replace('\\', '/'): r['sha256'].lower() for r in rows}
    check({r['file'].replace('\\', '/'): r['gameSha256'].lower() for r in rows},
          {k: c1[k] for k in b4})
    check(c1 | b4, {k: states['B4'][k] for k in c1})
    for k, v in owners.items():
        if v == 'B4' and k not in b4:
            owners[k] = 'pre-B4'
    for name, path in [('ui8', BACK/'tianxuan_01_2026-12-21/module.json'),
                       ('P6', NATION/'before.json'), ('32', NATION/'installed-run1.json'),
                       ('DPL', FLAGS/'before.json'), ('flags', GEAR/'before.json'),
                       ('order-ux', BK/'module.json')]:
        check(states[name], read(path))
    for src, dst, folder, file in [('ui8', 'P6', UI8, 'candidate.json'),
                                   ('DPL', 'flags', FLAGS, 'patch.json'),
                                   ('flags', 'order-ux', GEAR, 'patch.json')]:
        check(states[src] | read(folder/file), states[dst])
    require(set(changed(states['32'], states['DPL'])) == {'presentations.txt'}, 'DPL')
    sources = read(UI8/'sources.json')
    require(sources.keys() == read(UI8/'candidate.json').keys(), 'P6 sources')
    for k in owners:
        if owners[k] == 'P6':
            owners[k] += '/' + sources[k].split('/')[0]
    return states, owners, summary


def ids(root):
    names = load_names(root)
    rows = (root/'map_icons.txt').read_bytes().splitlines()
    icons = [x.split()[0] for x in rows[2:] if len(x.split()) == 9]
    require(len(icons) == int(rows[1]), 'icon table format')
    return {k: names[k] for k in ('var', 'trp', 'menu', 'prsnt', 'script')} | {'icons': icons}


def numbers(before, after):
    for name, seq in before.items():
        require(after[name][:len(seq)] == seq, 'renumbered '+name)
    return {name: len(seq) for name, seq in after.items()}


def migration(names, load, start):
    # Interpret the actual FIX-4 prefix twice, including a sentinel in every
    # destination before the reload. Compare with baseline names, not generated code.
    marker = 1774
    key = (2 << 56) + marker
    require(names.index('pf_var_layout_v2') == marker, 'FIX-4 marker')
    require(load[:2] == [[4, []], [31, [key, 0]]], 'FIX-4 guard')
    last = load.index([3, []])
    require(load[last-1] == [2133, [key, 1]] and start.count([2133, [key, 1]]) == 1,
            'FIX-4 initialization')
    original = [s.strip() for s in read_lines(latefix.BASELINE) if s.strip()]
    slots = {(2 << 56)+i: 10000+i for i in range(len(names))}
    slots[key] = 0

    def run():
        if slots[load[1][1][0]] == load[1][1][1]:
            for opcode, (to, src) in load[2:last]:
                require(opcode == 2133 and to in slots and (src in slots or src in (1, 0)), 'FIX-4 opcode')
                slots[to] = slots.get(src, src)

    expected = slots.copy()
    destinations = set()
    for i, name in enumerate(original):
        if not name.startswith('ptw_pad_'):
            j = names.index(name)
            destinations.add(j)
            expected[(2 << 56)+j] = 10000+i
    for i, name in enumerate(original):
        if names[i] != name and i not in destinations:
            expected[(2 << 56)+i] = 0
    expected[key] = 1
    run()
    check(slots, expected)
    for var in slots.keys() - {key}:
        slots[var] += 37
    saved = slots.copy()
    run()
    check(slots, saved)


def fixes(root):
    lines = read_lines(root/'scripts.txt')
    def block(name):
        return latefix._script_ops(lines, name)[1]

    props = [s.split() for s in read_lines(root/'scene_props.txt') if s.startswith('spr_ip_head ')]
    require(len(props) == 1 and props[0][1] == props[0][4] == '0', 'FIX-3 physics')
    names = load_names(root)
    head = (15 << 56) + names['spr'].index('spr_ip_head')
    body = block('ip_decap_effects')
    spawn = [1974, [head]]
    require(body.count(spawn) == 1, 'FIX-3 spawn')
    i = body.index(spawn)
    require(body[i-3:i] == [[791, [4]], [722, [4, 10]], [1970, [4]]], 'FIX-3 height')
    migration(names['var'], block('wse_savegame_loaded'), block('game_start'))
    require(not latefix._plan_translations(root)[0], 'FIX-5 translation')
    require(not latefix._plan_strings(root)[0], 'FIX-6 alert')


def fresh_sources(states):
    # The ui8 directory is the immutable input captured before P6. Source
    # names in the P6 manifest refer to different builders, not one overlay.
    check(files(UI8/'module'), states['ui8'])
    root = ROOT/'build/tianxuan/01/r19'
    inputs = {k: UI8/'module'/k for k in states['ui8']}
    for k, rel in read(UI8/'sources.json').items():
        path = root/rel
        require(path.resolve() == path and path.is_relative_to(root)
                and '..' not in path.parts and path.stat().st_nlink == 1, k)
        require(sha(path) == states['P6'][k], 'P6 input '+k)
        inputs[k] = path
    return inputs


def replay(states, inputs):
    import nation32_build as nation
    import neutral_flags
    import order_ux_release

    with TemporaryDirectory(dir=nation.W) as tmp:
        tree = Path(tmp)/'tables'
        tree.mkdir()
        current = states['P6'].copy()
        for k, src in inputs.items():
            if '/' not in k and (k.endswith('.txt') or k == 'module.ini'):
                shutil.copyfile(src, tree/k)
                require(sha(tree/k) == current[k], 'P6 table '+k)
        generated = {}

        def patch(label, products):
            hashes = {key: sha256(blob).hexdigest() for key, blob in products.items()}
            check(hashes, changed(current, states[label]))
            for k, blob in products.items():
                if '/' not in k:
                    (tree/k).write_bytes(blob)
            generated.update(products)
            current.update(hashes)

        dest = Path(tmp)/'nation'
        nation.build(False, src=tree, output=dest)
        # The corrected generator now emits the DPL output directly. Its
        # superseded 32-only presentation must not replace that output.
        patch('DPL', {p.name: p.read_bytes() for p in dest.iterdir()})
        patch('flags', neutral_flags.build(tree))
        patch('order-ux', order_ux_release.generate(tree, Path(tmp)))
        check(current, states['order-ux'])
        return generated


def write_details(states, owners, summary):
    save(WORK/'stages.json', summary)
    with (WORK/'lineage.csv').open('w', newline='', encoding='utf-8-sig') as f:
        writer = csv.writer(f)
        writer.writerow(['file', 'last_stage', 'sha256'])
        for k, v in sorted(states['order-ux'].items()):
            writer.writerow([k, owners[k], v])


def verify(rebuild=False):
    if not __debug__:
        raise RuntimeError('Run without -O')
    WORK.mkdir(exist_ok=True)
    require(WORK.resolve() == WORK, WORK)
    states, owners, summary = history()
    expected = states['order-ux']
    check(files(BK/'module'), expected)
    fixes(BK/'module')
    print('FIX-3, FIX-4 double load, FIX-5 and FIX-6 OK')
    base = ids(UI8/'module')
    counts = numbers(base, ids(BK/'module'))
    print('Stable prefixes', counts)
    if rebuild:
        inputs = fresh_sources(states)
        print('Input paths verified', len(inputs))
        one = replay(states, inputs)
        two = replay(states, inputs)
        require(one == two, 'non-deterministic output')
        print('Rebuilt twice, identical', len(two))
        if not OUTPUT.exists():
            # Publish only after a complete inventory check.
            with TemporaryDirectory(dir=WORK) as tmp:
                stage = Path(tmp)/'module'
                stage.mkdir()
                for key in expected:
                    dst = stage/key
                    dst.parent.mkdir(exist_ok=True, parents=True)
                    if key in two:
                        dst.write_bytes(two[key])
                    else:
                        shutil.copyfile(inputs[key], dst)
                check(files(stage), expected)
                stage.rename(OUTPUT)
    check(files(OUTPUT), expected)
    write_details(states, owners, summary)
    print('Complete verified', len(expected), digest(expected))


if __name__ == '__main__':
    if sys.argv[1:] not in (['verify'], ['rebuild']):
        raise SystemExit('complete_lineage.py rebuild | verify')
    verify(sys.argv[1] == 'rebuild')
