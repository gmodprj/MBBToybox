"""Check serialized neutral flags, baseline IDs and the 32-faction registry."""
from neutral_flags import (BASE, OUT, WORK, FIRST, NAMES, LINE, FACTIONS, PATCH, NEW,
                           KINDS, RESOURCE, build, load_names, sym, read, sha, check)
import brf
import brfmesh
from test_order_banners import World
from nation32_verify import verify_registry, verify_dpl


def verify(dst):
    if not __debug__:
        raise RuntimeError('Run without -O')
    first = read(WORK/'patch.json')
    check(set(first) == set(PATCH+NEW), 'patch allowlist')
    for key, data in build().items():
        assert (dst/key).read_bytes() == data and sha(dst/key) == first[key], key
    ids = load_names(dst)
    for key, old in load_names(BASE).items():
        assert ids[key] == (old+['tx_neutral_flag'] if key == 'script' else old), key
    verify_registry(dst, ids)
    verify_dpl(dst, ids)
    assert (dst/'module.ini').read_bytes().splitlines().count(LINE) == 1
    rows = [x.split()[0] for x in (dst/'map_icons.txt').read_text().splitlines()[2:]
            if x.strip() and x.split()[0][0].isalpha()]
    assert len(rows) == FIRST+19 and rows[FIRST:] == NAMES
    raw = (dst/RESOURCE).read_bytes()
    sec = brfmesh.sections(raw)
    tex, _ = brf.read_textures(raw, sec['texture'])
    mat, _ = brf.read_materials(raw, sec['material'])
    meshes, end = brfmesh.read_meshes(raw, sec['mesh'])
    assert raw[end:] == brf.wlp('end')
    for n, t, m, shape in zip(NAMES, tex, mat, meshes, strict=True):
        assert n == m['name'] == m['tex'][0] == shape['name'] == shape['material']
        assert t[0] == n+'.dds' and (dst/'Textures'/t[0]).stat().st_size == 699180
    assert len({first[k] for k in NEW if k.endswith('.dds')}) == 19
    vm = World(dst)
    old = World(BASE)
    state = vm.trp['trp_tx32_state']
    party = 3000
    seen = set()
    hooks = {f'tx_patrol_{i}': ':l4' for i in range(49)}
    hooks.update(tx32_spawn=':l8', omcs_banner_all=':l0')
    for name, original in old.scripts.items():
        ops = vm.scripts[name].copy()
        if name in hooks:
            labels = [sym(op, ids, KINDS) for op in ops]
            call = 'call_script tx_neutral_flag '+hooks[name]
            assert labels.count(call) == 1
            ops.pop(labels.index(call))
            if name.startswith('tx_patrol_'):
                f = int(next(x for x in labels if x.startswith('eq :l2 ')).split()[-1])
                template = next(x.split()[-1] for x in labels if x.startswith('spawn_around_party '))
                seen.add((f, template))
        assert ops == original, name
    assert len(seen) == 49
    for i, f in enumerate(FACTIONS):
        seen.update((76+f, f'pt_tx{13+i}_chief{j}') for j in range(3))
    assert len(seen) == 106
    def test(pt, fac, current, expected, active=True, p=party):
        vm.parties[p] = dict(pt=ids['pt'].index(pt), banner=current, active=active, slots={})
        vm.party_fac[p] = fac
        vm.regs[0] = 999
        vm.run('tx_neutral_flag', p)
        assert vm.parties[p]['banner'] == expected and vm.regs[0] == 999, (pt, fac, current, expected)
    for fac, pt in sorted(seen):
        i = FACTIONS.index(fac-76)
        icon = FIRST+i
        test(pt, fac, 0, icon)
        test(pt, fac, icon, icon)
        test(pt, fac, 145, 145)
        test(pt, fac, 0, 0, False)
        test(pt, fac, 0, 0, p=0)
        test(pt, 1, icon, 0)
        test(pt, 1, 0, 0)
        for status in (1, 2, 3, 4):
            vm.tslots[state, 109+64*(13+i)] = status
            test(pt, fac, icon, 0)
            test(pt, fac, 0, 0)
            test(pt, fac, 145, 145)
        vm.tslots[state, 109+64*(13+i)] = 0
        test(pt, fac, 0, icon)
    for key in ('pt_hero_party', 'pt_oso_patrol', 'pt_omcs_army', 'pt_tx_0055', 'pt_tx_0078',
                'pt_tx_0079', 'pt_dfes_tx13_a', 'pt_nfr_tx13_h1'):
        test(key, 83, 0, 0)
    test('pt_tx_0080', 110, FIRST+13, FIRST+18)
    test('pt_tx_0034', 84, FIRST, 0)
    vm.run('tx_neutral_flag', 8000)
    print('19 distinct textures, 51 insertion points, 49 patrols + 57 seats, 4 state changes, exclusions OK')


if __name__ == '__main__':
    verify(OUT)
