"""생성된 모듈의 연산, 기사단 식별자, 기존 ID, BRF와 DDS를 확인한다."""
from pathlib import Path
from copy import deepcopy
from struct import unpack_from
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import brf
import brfmesh
import omcs_vm
import order_banners as ob
import oso_const as oso
import oso_ckstat as ck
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
    labels = [x.split() for x in read_lines(d/'meshes.txt') if x.startswith('mesh_ob_') and '_badge ' in x]
    assert len(materials) == 38 and len(meshes) == (59 if labels else 40)
    if labels:
        import order_battle
        assert len(labels) == 19
        for row, mesh, key in zip(labels, meshes[40:], ob.assets.ORDERS):
            name = 'ob_'+key+'_badge'
            assert row[:3] == ['mesh_'+name, '0', name] and mesh['name'] == name
            assert data[mesh['start']:mesh['end']] == order_battle.badge(key)
    ob.assets.verify_png(ob.assets.PNG)
    for i, k in enumerate(ob.assets.ORDERS):
        key = 'ob_'+k
        flat = meshes[19+i]
        assert flat['name'] == flat['material'] == materials[19+i]['name'] == key+'_ui'
        assert materials[19+i]['tex'][0] == key
        p = brfmesh.head_at(data,flat['start'])[3]
        assert unpack_from('<3I',data,p) == (0,0,4)
        assert [unpack_from('<2f',data,p+12+41*j+33) for j in range(4)] == [(0,1),(0,0),(1,1),(1,0)]
    for tile in meshes[38:40]:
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


def camp_checks(vm, lines, options, load, run, event):
    """K03~09. 최종 모듈의 메뉴·표시·버튼 연산을 직접 실행한다."""
    ui, names = ob.ui, vm.N
    hero = vm.trp['trp_player']
    main = names['p'].index('p_main_party')
    town = names['p'].index('p_town_1')
    q = names['qst'].index(oso.GM_QUEST)
    dawn = names['fac'].index(ob.faction('dawn'))
    knight = vm.trp['trp_dawn_knight']
    other = names['fac'].index(ob.faction('ebony'))
    support = names['fac'].index('fac_player_supporters_faction')
    temp = {*range(ui.ROW, ui.APPLY + 1), ui.BACK, ui.RESET, ui.PICK, ui.SHOWN}

    def snap():
        slots = {k: v for k, v in vm.tslots.items() if k[0] != hero or k[1] not in temp}
        return deepcopy((slots, vm.fslots, vm.qslots, vm.vars, vm.relation, vm.parties, vm.files))

    def draw(block=load):
        vm.next_ov = 0
        vm.overlays.clear()
        vm.ovmesh.clear()
        vm.ops(block)
        return [v[1].replace('{!}', '') for v in vm.overlays.values() if v[1]]

    def press(slot):
        n = vm.tslots[hero, slot]
        assert n >= 0, slot
        vm.ops(event, n)

    def screen(name):
        at, = [j for j, x in enumerate(lines) if x.startswith(name+' ')]
        return [parse_block(lines[at+j].split(), 1)[0] for j in (1, 2, 3)]

    # 편집 코드를 숨겨 두거나, 화면 진입 시 깃발을 자동 해제하지 않는다.
    for block in (options['mno_ob_open'], load, run, event):
        for op in block:
            words = sym(op, names, KINDS).split()
            if words[0] == 'call_script':
                assert words[1] in ('ob_status', 'ob_player')
                if words[1] == 'ob_player':
                    assert block is event and words[2] in ('0', ':l11')
            if words[0] == 'start_presentation':
                assert words[1] == ui.SCREEN
    for cheat in (0, 1):
        vm.reset()
        vm.s('oso_cheat', cheat)
        vm.parties[main] = dict(slots={}, banner=155)
        vm.tslots[hero, ui.CHOICE] = other
        vm.tslots[hero, ui.PREVIOUS] = 42
        vm.relation[other] = -10
        for member, picked in ((0, other), (vm.trp['trp_player_knight'], other), (knight, dawn)):
            vm.tslots[hero, oso.SLOT_ORDER] = member
            before = snap()
            vm.ops(options['mno_ob_open'])
            assert vm.tslots[hero, ui.PICK] == picked
            tx = draw()
            assert ('현재 소속: 없음' in tx) == (member != knight)
            assert snap() == before
        vm.qslots[q, 6] = knight
        vm.qslots[q, 12], vm.qslots[q, 1] = town, town+1
        vm.relation[dawn, support] = -1
        vm.relation[dawn] = 31
        for rank in range(8):
            vm.fslots[dawn, 72] = rank
            tx = draw()
            assert any(t.startswith('계급 ') and t.endswith(f'({rank})') for t in tx)
            assert '관계 -1' in tx and '깃발 우호도 31' in tx and ui.TEXT['caution'] in tx
            assert '소속 기사단' in tx and '깃발 적용' in tx
        for score in (0, 29, 30, 59, 60, 99, 100, 149, 150, 219, 220, 299, 300, 1060):
            vm.fslots[dawn, 71] = score
            nxt = next((x for x in (30, 60, 100, 150, 220, 300) if x > score), None)
            assert f'계급 점수 {score}' + (f' (다음까지 {nxt-score})' if nxt else '') in draw()
        for count in (0, 1, 3):
            for j in range(count):
                vm.parties[town+j] = dict(slots={289: knight})
            assert f'지부 거점 {count}곳' in draw()
        for stage, label in enumerate(ui.gq.STAGES):
            vm.qslots[q, 11] = stage
            vm.s(oso.REBUILD_VAR, 18)
            before = snap()
            tx = draw()
            assert f'{stage}/6단계: {label}' in tx
            assert ('맡긴 기사단: fac_dawn_knights' in tx) == (stage > 0)
            assert ('시작 거점  p_town_1' in tx) == (stage > 0)
            assert ('요새 근처  p_town_2' in tx) == (stage >= 3)
            if stage < 6:
                assert f'다음({stage+1}단계): {ui.gq.STAGES[stage+1]}' in tx
            else:
                assert '요새 재건 18일 남음' in tx
            assert snap() == before
        vm.s(oso.REBUILD_VAR, 0)
        before = snap()
        press(ui.ROW+1)
        tx = draw()
        assert '맡긴 기사단: fac_dawn_knights' in tx and '요새 재건 끝' in tx
        assert 'fac_ebony_knights' in tx and '소속 아님' in tx
        assert not set(tx).intersection(('+10', '-10', '+1', '-1', '+50', '-50', '다음 단계로',
                                         '처음으로', '재건 끝내기', '소속으로 정하기', '소속 해제'))
        assert vm.tslots[hero, ui.ROW+9] == -1
        press(ui.PREV)
        vm.ops(event, vm.tslots[hero, ui.RESET])  # 이전 화면의 적용 가능 버튼
        draw()
        press(ui.NEXT)
        draw()
        press(ui.BACK)
        assert vm.closed and snap() == before
        vm.ops(options['mno_ob_open'])
        draw()
        vm.key = 1
        vm.ops(run)
        assert vm.closed and snap() == before
        vm.key = None
        for slot in (6, 12, 1):
            vm.qslots[q, slot] = 99999
        tx = draw()
        assert '맡긴 기사단: 없음' in tx and not any('요새 근처' in t or '시작 거점' in t for t in tx)
        assert not set(vm.calls).intersection(ui.gq.SCRIPTS)

    # 설정의 세 입구에서 완료와 Esc, 하위 설정 및 치트 화면 복귀를 각각 확인한다.
    settings = screen(oso.SETTINGS)
    mod = screen(oso.HOOK_PRSNT)
    # 16단계 뒤 RTC와 SAI도 메뉴 끝에 버튼을 붙인다.
    load_at = ob.find(mod[0], ['create_game_button_overlay oso_ui_open qstr_oso_open'], names, KINDS, 'mod load')
    click_at = ob.find(mod[2], ['try_begin', 'eq :l0 oso_ui_open'], names, KINDS, 'mod event')
    store = vm.trp[oso.STORE]
    vm.reset()
    for origin in (1, 2, 0, 2, 1):
        for esc in (False, True):
            vm.s('oso_off', int(esc))
            vm.s('oso_cheat', int(esc))
            if origin == 0:
                vm.next_ov = 50
                vm.ops(mod[0][load_at:load_at+4])
                vm.ops(mod[2][:2] + mod[2][click_at:click_at+5], 50)
            else:
                vm.ops(options['mno_oso_settings' if origin == 1 else 'mno_ob_settings'])
            assert vm.opened[-1] == oso.SETTINGS and vm.tslots[store, oso.SET_FROM] == origin
            tx = draw(settings[0])
            assert ('치트' in tx) == esc
            vm.ops(settings[2], vm.tslots[store, 33 if esc else 32])
            child = oso.CHEAT if esc else oso.CONFIG
            assert vm.opened[-1] == child
            vm.key = 1
            vm.ops(screen(child)[1])
            vm.key = None
            assert vm.opened[-1] == oso.SETTINGS
            draw(settings[0])
            vm.jumped.clear()
            vm.opened.clear()
            if esc:
                vm.key = 1
                vm.ops(settings[1])
                vm.key = None
            else:
                vm.ops(settings[2], vm.tslots[store, 31])
            if origin:
                assert vm.closed and vm.jumped == [oso.MENU if origin == 1 else ob.CAMP] and not vm.opened
            else:
                assert vm.opened == [oso.HOOK_PRSNT] and not vm.jumped
    # 장비 화면 뒤의 복귀 분기 자체를 최종 모듈에서 검사한다.
    vm.ops(options['mno_ob_settings'])
    script = vm.scripts['oso_ck_back']
    at = ob.find(script, ['try_begin', f'troop_slot_eq {oso.STORE} {oso.SET_FROM} 1'], names, KINDS, 'ck_back')
    vm.ops(script[at:at+8])
    assert vm.jumped[-1] == ck.CAMP_MENU and vm.tslots[store, oso.RET_SLOT] == ck.RET_CKSTAT_CAMP
    assert vm.tslots[store, oso.SET_FROM] == ob.CAMP_FROM
    print('현황 읽기 전용, 퀘스트 0~6, 계급 0~7, 지부 및 설정 3경로 통과')


def check(d, reference=None):
    resources(d)
    vm = World(d)
    names = vm.N
    if reference:
        for kind, old in load_names(reference).items():
            assert names[kind][:len(old)] == old, kind
        old = (reference / 'map_icons.txt').read_bytes().split(b'\r\n', 2)[2]
        assert (d / 'map_icons.txt').read_bytes().split(b'\r\n', 2)[2].startswith(old)
    # Later patches can append icons. Order flags remain one contiguous block.
    lines = read_lines(d / 'map_icons.txt')
    icons = [x.split()[0] for x in lines[2:] if x.strip() and x.split()[0][0].isalpha()]
    assert len(icons) == int(lines[1])
    base = icons.index('ob_dragon')
    assert icons[base:base+19] == ['ob_'+key for key in ob.assets.ORDERS]
    main, hero = names['p'].index('p_main_party'), vm.trp['trp_player']
    sh = names['p'].index(ob.SH)
    q = names['qst'].index('qst_order_grandmaster')
    lines = read_lines(d / 'menus.txt')
    options, heads = {}, {}
    for i, line in enumerate(lines):
        if not line.startswith(('menu_ob_', 'menu_camp_mods ', 'menu_stronghold ')):
            continue
        t = line.split()
        heads[t[0]], k = parse_block(t, 4)
        opts = parse_opts(lines[i+1])
        assert int(t[k]) == len(opts)
        if t[0] in ob.PAGES:
            assert len(opts) <= 9
        if t[0] == ob.CAMP:
            keys = [o[0] for o in opts]
            assert keys.count('mno_ob_settings') == keys.count('mno_ob_open') == 1
            assert keys[keys.index('mno_omcs_camp')+1] == 'mno_ob_settings'
            if 'menu_camp_army' in names['menu']:
                assert keys == ['mno_ob_open','mno_omcs_camp','mno_ob_settings','mno_camp_mods_back']
            else:
                assert keys[-2:] == ['mno_ob_open', 'mno_camp_mods_back']
            assert not any(o[1] for o in opts if o[0] in ('mno_ob_open', 'mno_ob_settings'))
        options.update({o[0]: o[3] for o in opts})
    ui = ob.ui
    lines = read_lines(d / 'presentations.txt')
    at, = [j for j,x in enumerate(lines) if x.startswith(ui.SCREEN+' ')]
    load, run, event = [parse_block(lines[at+j].split(),1)[0] for j in (1,2,3)]
    camp_checks(vm, lines, options, load, run, event)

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
            assert [m for m in vm.ovmesh.values() if m and m.startswith('ob_')] == ['ob_'+key+'_ui']
            assert (vm.tslots[hero,ui.APPLY]>=0) == (rel>=80)
            assert any(o[1]=='깃발 우호도 '+str(rel) for o in vm.overlays.values())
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
