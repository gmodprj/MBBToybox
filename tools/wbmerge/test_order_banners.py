"""생성된 모듈의 연산, 기사단 식별자, 기존 ID, BRF와 DDS를 확인한다."""
from pathlib import Path
from struct import unpack_from
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import brf
import brfmesh
import omcs_vm
import order_banners as ob
from test_oso import VM, ORDERS
from wbfmt import read_lines, load_names, parse_block
from camp_menu import parse_opts
from pf_hooks import sym
from port_items import KINDS


class World(VM):
    def extra(self, n, a, v, loc):
        if n == 'quest_get_slot':
            self.put(a[0], self.qslots.get((self.ix(v(1)), v(2)), 0), loc)
            return True
        return omcs_vm.extra(self, n, a, v, loc)


def resources(d):
    data = (d / 'Resource/order_banners.brf').read_bytes()
    sec = brfmesh.sections(data)
    textures, end = brf.read_textures(data, sec['texture'])
    assert end + len(brf.wlp('material')) == sec['material']
    materials, end = brf.read_materials(data, sec['material'])
    assert end + len(brf.wlp('mesh')) == sec['mesh']
    meshes, end = brfmesh.read_meshes(data, sec['mesh'])
    assert data[end:] == brf.wlp('end')
    icons = [x.split() for x in read_lines(d / 'map_icons.txt')[2:] if x.startswith('ob_')]
    assert len(icons) == len(textures) == 19
    assert len(materials) == 38 and len(meshes) == 40
    ob.assets.verify_png(ob.assets.PNG)
    for i, k in enumerate(ob.assets.ORDERS):
        key = 'ob_'+k
        flat = meshes[19+i]
        assert flat['name'] == flat['material'] == materials[19+i]['name'] == key+'_ui'
        assert materials[19+i]['tex'][0] == key
        p = brfmesh.head_at(data,flat['start'])[3]
        assert unpack_from('<3I',data,p) == (0,0,4)
        assert [unpack_from('<2f',data,p+12+41*j+33) for j in range(4)] == [(0,1),(0,0),(1,1),(1,0)]
    for tile in meshes[-2:]:
        end = brfmesh.head_at(data, tile['start'])[3]
        assert unpack_from('<I', data, end-196)[0] == 16
        for j in range(4):
            xs, ys, _ = zip(*(unpack_from('<3f', data, end-192+48*j+12*i) for i in range(4)))
            assert (max(xs)*1040 <= 36.001 or min(xs)*1040 >= 67.999 or
                    max(ys)*1900 <= 81.001 or min(ys)*1900 >= 183.999)
    assert (d / 'module.ini').read_bytes().splitlines().count(ob.assets.LINE) == 1
    pixels = set()
    for key, tx, mat, m, icon in zip(ob.assets.ORDERS, textures, materials, meshes, icons):
        name = 'ob_' + key
        assert name == icon[0] == icon[2] == m['name'] == m['material'] == mat['name'] == mat['tex'][0]
        assert tx[0] == name + '.dds'
        raw = (d / 'Textures' / tx[0]).read_bytes()
        assert raw[:4] == b'DDS ' and unpack_from('<5I', raw, 12) == (512, 256, 1024, 0, 10)
        assert len(raw) == 128 + sum(max(1, 256 >> i) * (512 >> i) * 4 for i in range(10))
        pixels.add(raw[128:128+524288])
        p = brfmesh.head_at(data, m['start'])[3]
        assert unpack_from('<II', data, p) == (0, 10)
        p += 8
        for time in [0, *range(100, 141, 5)]:
            t, n = unpack_from('<II', data, p)
            assert t == time and n == 43
            p += 8 + 12*n
            nv, = unpack_from('<I', data, p)
            p += 4 + nv*12
        assert unpack_from('<I', data, p)[0] == nv == 86
        p += 4
        vertices = [unpack_from('<II5f', data, p + i*28) for i in range(nv)]
        assert all(i < n and 0 <= u <= 1 and 0 <= v <= 1 for i, _, _, _, _, u, v in vertices)
        assert vertices[0][-1] == 1 and vertices[34][-1] == 0
        p += 28*nv
        nf, = unpack_from('<I', data, p)
        assert max(unpack_from(f'<{nf*3}I', data, p+4)) < nv and p + 4 + 12*nf == m['end']
    assert len(pixels) == 19


def check(d, reference=None):
    resources(d)
    vm = World(d)
    names = vm.N
    if reference:
        for kind, old in load_names(reference).items():
            assert names[kind][:len(old)] == old, kind
        old = read_lines(reference / 'map_icons.txt')
        assert read_lines(d / 'map_icons.txt')[2:len(old)] == old[2:]
    base = int(read_lines(d / 'map_icons.txt')[1]) - 19
    main, hero = names['p'].index('p_main_party'), vm.trp['trp_player']
    sh = names['p'].index(ob.SH)
    q = names['qst'].index('qst_order_grandmaster')
    lines = read_lines(d / 'menus.txt')
    options, heads = {}, {}
    for i, line in enumerate(lines):
        if not line.startswith(('menu_ob_', 'menu_camp_mods ')):
            continue
        t = line.split()
        heads[t[0]], k = parse_block(t, 4)
        opts = parse_opts(lines[i+1])
        assert int(t[k]) == len(opts)
        if t[0] in ob.PAGES:
            assert len(opts) <= 9
        options.update({o[0]: o[3] for o in opts})
    ui = ob.ui
    lines = read_lines(d / 'presentations.txt')
    at, = [j for j,x in enumerate(lines) if x.startswith(ui.SCREEN+' ')]
    load, run, event = [parse_block(lines[at+j].split(),1)[0] for j in (1,2,3)]

    def show():
        vm.overlays.clear()
        vm.ovmesh.clear()
        vm.ops(load)
        assert vm.duration > 0
        assert len([x for x in vm.overlays.values() if x[0]=='create_image_button_overlay']) in (9,10)
        assert not any(x[0]=='create_button_overlay' for x in vm.overlays.values())

    def click(s):
        vm.ops(event,vm.tslots[hero,s])

    def party(p, pt, fac, banner=0):
        vm.parties[p] = dict(pt=names['pt'].index('pt_'+pt), banner=banner, slots={})
        vm.party_fac[p] = fac

    def banner(p):
        return vm.parties[p]['banner']

    for i, (key, (knight, squire, *_)) in enumerate(zip(ob.assets.ORDERS, ORDERS, strict=True)):
        vm.reset()
        fac = names['fac'].index(ob.faction(key))
        assert vm.fac_of[vm.trp[knight]] == fac
        icon = base + i
        party(main, 'none', 1, 139)
        party(sh, 'none', fac)
        party(300, 'errant_knights', 15)
        party(301, 'kingdom_hero_party', 10, 178)
        party(302, 'ren_knights', fac)
        vm.members[300] = vm.members[301] = {vm.trp[squire]: 8, vm.trp[knight]: 5}
        vm.run('omcs_banner_all')
        assert (banner(300), banner(301), banner(302)) == (icon, 178, icon)
        assert banner(sh) == 0 and banner(main) == 139
        vm.members[300] = {vm.trp[squire]: 4}
        vm.parties[300]['banner'] = 0
        vm.run('ob_field', 300)
        assert banner(300) == icon
        vm.parties[300]['active'] = False
        vm.members[300] = {}
        vm.run('ob_field', 300)
        assert banner(300) == icon
        party(300, 'errant_knights', 15, 156)
        vm.run('ob_field', 300)
        assert banner(300) == 156
        for other in ['trp_player_knight', 'trp_looter']:
            vm.members[300] = {vm.trp[other]: 5}
            vm.parties[300]['banner'] = 0
            vm.run('ob_field', 300)
            assert banner(300) == 0
        vm.members[300] = {vm.trp[knight]: 1, vm.trp[ORDERS[(i+1)%19][0]]: 2}
        vm.run('ob_field', 300)
        assert banner(300) == 0
        # Previously a mixed troop kept the last icon, even without proof of origin.
        party(300, 'errant_knights', 15, 157)
        vm.members[300] = {vm.trp[knight]: 1}
        vm.run('ob_field',300)
        assert banner(300) == icon
        other = names['fac'].index(ob.FIRST) + (i+1)%19
        vm.members[300][vm.trp[ORDERS[(i+1)%19][0]]] = 2
        vm.run('ob_field',300)
        assert banner(300) == 157
        vm.run('ob_origin',300,vm.trp[knight])
        vm.run('ob_field',300)
        assert banner(300) == icon
        vm.party_fac[300] = 16
        vm.run('ob_field',300)
        assert banner(300) == 157
        for pt in ('kingdom_hero_party','merchant_caravan','militia','patrol_party'):
            party(300,pt,fac,178)
            vm.run('ob_field',300)
            assert banner(300) == 178
        vm.run('ob_field',0)
        assert banner(main) == 139
        page, row = divmod(ob.DISPLAY.index(key),10)
        vm.ops(options['mno_ob_open'])
        assert vm.opened[-1] == ui.SCREEN
        show()
        if page:
            old_button = vm.tslots[hero, ui.ROW+9]
            click(ui.NEXT)
            new_pick = vm.tslots[hero, ui.PICK]
            vm.ops(event, old_button)
            assert vm.tslots[hero, ui.PICK] == new_pick
            show()
            assert vm.tslots[hero,ui.ROW+9] == -1
        click(ui.ROW+row)
        assert vm.tslots[hero,ui.PICK] == fac and banner(main) == 139
        vm.relation[14,fac] = 100
        for rel in (-1,79,80,81):
            vm.relation[fac] = rel
            show()
            assert list(vm.ovmesh.values()).count('ob_'+key+'_ui') == 2
            assert (vm.tslots[hero,ui.APPLY]>=0) == (rel>=80)
            assert any(o[1]=='우호도 '+str(rel) for o in vm.overlays.values())
            click(ui.APPLY)
            assert banner(main) == (139 if rel<80 else icon)
            if rel>=80:
                show()
                assert vm.tslots[hero,ui.APPLY]==-1
                click(ui.RESET)
                assert banner(main)==139
        show()
        vm.relation[fac] = 79
        click(ui.APPLY)
        assert banner(main) == 139
        vm.relation[fac] = 80
        vm.run('ob_player',fac)
        vm.relation[fac] = 79
        vm.run('ob_player', -1)
        assert banner(main) == 139
        vm.tslots[hero,162] = vm.trp[ORDERS[(i+1)%19][0]]
        vm.run('ob_player', fac)
        assert banner(main) == 139
        vm.tslots[hero,162] = vm.trp[knight]
        show()
        assert vm.tslots[hero,ui.APPLY] >= 0
        vm.tslots[hero,162] = 0
        click(ui.APPLY)
        assert banner(main) == 139
        vm.tslots[hero,162] = vm.trp[knight]
        vm.run('ob_player', fac)
        vm.tslots[hero,162] = 0
        vm.relation[fac] = 80
        vm.run('ob_player', -1)
        assert banner(main) == icon
        vm.run('ob_player', 0)
        assert banner(main) == 139
        vm.tslots[hero,162] = vm.trp[knight]
        vm.relation[fac] = -1
        show()
        click(ui.APPLY)
        assert banner(main) == icon
        vm.run('ob_player',other)
        assert banner(main) == icon
        show()
        click(ui.RESET)
        assert banner(main) == 139
        vm.run('ob_player',fac)
        vm.relation[other] = 80
        vm.run('ob_player', other)
        assert banner(main) == base + (i+1)%19 and vm.tslots[hero,ob.PREVIOUS] == 139
        vm.parties[main]['banner'] = 0
        vm.run('omcs_banner_all')
        assert banner(main) == base + (i+1)%19
        vm.parties[main]['banner'] = 145
        vm.run('ob_normal')
        vm.run('ob_player', -1)
        assert banner(main) == 145
        vm.ops(options['mno_ob_open'])
        show()
        click(ui.BACK)
        assert vm.closed and banner(main)==145
        vm.ops(options['mno_ob_open'])
        show()
        vm.key=1
        vm.ops(run)
        assert vm.closed and banner(main)==145
        vm.parties[main]['banner']=0
        vm.run('ob_player',fac)
        vm.run('ob_player',0)
        assert banner(main)==0
        # b2 세이브에서 선택과 원래 기만 넘어온 경우
        vm.tslots[hero,ob.CHOICE] = fac
        vm.tslots[hero,ob.PREVIOUS] = 139
        vm.run('ob_player', -1)
        assert banner(main) == icon
        vm.run('ob_player', 0)
        assert banner(main) == 139
        vm.qslots[q,6] = vm.trp[knight]
        for stage, rank, active, expected in [*((s,7,True,0) for s in range(6)),
                                              (6,6,True,0), (6,7,False,0), (6,7,True,icon)]:
            vm.qslots[q,11] = stage
            vm.fslots[fac,72] = rank
            vm.parties[sh]['active'] = active
            vm.run('ob_stronghold')
            assert banner(sh) == expected
        vm.party_fac[sh] = 0
        vm.run('ob_stronghold')
        assert banner(sh) == 0
        vm.party_fac[sh] = fac
        for _ in range(2):
            vm.run('ob_stronghold')
            assert banner(sh) == icon
        for p, pt in enumerate(('oso_patrol','stronghold_patrol','omcs_army'), 303):
            party(p, pt, 10)
            vm.run('omcs_banner', p)
            assert banner(p) == icon
        vm.run('ob_player', other)
        vm.run('ob_stronghold')
        assert banner(sh) == icon and banner(main) != icon
        vm.qslots[q,6] = vm.trp[ORDERS[(i+1)%19][0]]
        vm.run('ob_stronghold')
        assert banner(sh)==0
        for p in (303,304,305):
            vm.run('omcs_banner',p)
            assert banner(p)==0
    for name, call in [('omcs_load','omcs_banner_all'), ('omcs_tick','omcs_banner_all'),
                       ('oso_op_form','ob_owned'), ('oso_gq_step','ob_stronghold'),
                       ('spawn_renegade','ob_field'), ('pop3_heartbeat_resolve','ob_field')]:
        assert any(sym(o, names, KINDS).split()[:2] == ['call_script', call] for o in vm.scripts[name])
    print('19개 기사단 리소스, 지도 부대, 메뉴, 자격, 복구, 요새 시험 통과')


if __name__ == '__main__':
    if len(sys.argv) not in (2, 3):
        sys.exit('사용: test_order_banners.py <26단계 모듈> [기존 모듈]')
    check(*map(Path, sys.argv[1:]))
