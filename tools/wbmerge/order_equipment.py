"""Append-only equipment heraldry for Complete after the TX neutral flags patch."""
from pathlib import Path
from struct import pack
from types import SimpleNamespace

from brf import wlp
from order_banner_assets import ORDERS
from order_banner_ui import CHOICE
from pf_hooks import assemble, sym
from port_items import KINDS, PortError
from wbfmt import load_names, parse_block, block_tokens

# Median of the cloth strips outside the charge in the installed ob_*.dds.
COLORS = tuple(0xff000000 | c for c in (
    0x082b53, 0xe5d2b8, 0x440513, 0xdbb168, 0x083521, 0x431c0f, 0xd39b24,
    0x7e92a5, 0x13151a, 0x393d14, 0xefdcc1, 0x80786a, 0x1e0921, 0x0c2b2c,
    0x151119, 0x4f0102, 0x111a25, 0x2e1614, 0x012f2e))
BRF = 'Resource/order_equipment.brf'
FILES = ('module.ini', 'scripts.txt', 'meshes.txt', 'tableau_materials.txt', BRF)
DIRECT = {'tab_heraldic_armor_'+c for c in 'abcd'} | {
    'tab_plate_harness_heraldic', 'tab_platemail_harness_heraldic', 'tab_early_transitional_heraldic'}
START = 'fac_dragon_knights'
END = 'fac_player_knights'
ROUND = {f'tab_round_shield_{i}' for i in range(1, 6)} | {
    f'tab_small_round_shield_{i}' for i in range(1, 4)}


def require(ok, detail):
    if not ok:
        raise PortError('장비 문장 입력 확인 필요 ' + str(detail))


WIDTH = .54


def plane(key, width=WIDTH, center=-.91):
    """Match the XZ axes of banner_a04. Extend the cloth at the rim, never tile the charge."""
    name = 'ob_'+key
    if key == 'dragon':
        width, center = .49, -.955  # keep the high wing clear of the collar and rim
    buf = bytearray(wlp(name+'_gear') + pack('<I', 196608) + wlp(name+'_ui'))
    # UV has v=1 at top. Keep border ornaments off the shield rim.
    h = width / 2
    xs = ((-.81, .05), (-.90*h, .05), (.90*h, .95), (.81, .95))
    zs = ((.32, .925), (center+.85*width, .925), (center-.85*width, .075), (-2.2, .075))
    buf += pack('<I', 16)
    for z, _ in zs:
        for x, _ in xs:
            buf += pack('<3f', x, 0, z)
    buf += pack('<III', 0, 0, 32)
    faces = []
    for side in (-1, 1):
        for j, (_, v) in enumerate(zs):
            for i, (_, u) in enumerate(xs):
                buf += pack('<II6fB2f', j*4+i, 0xffffffff, 0, side, 0, 1, 0, 0, 1, u, v)
                if i and j:
                    k = j*4+i + (16 if side == 1 else 0)
                    for tri in [(k-5, k-4, k-1), (k-4, k, k-1)]:
                        faces.append(tri if side == 1 else tri[::-1])
    return buf + pack('<I', len(faces)) + b''.join(pack('<III', *t) for t in faces)


def selection(first):
    # The caller has already run the native lookup. Neither the original reg0 nor any save slot is written.
    return ['assign :l3 reg0', 'try_begin',
            '!game_in_multiplayer_mode', '!eq g_is_quick_battle 1',
            'ge :l1 0', 'agent_is_active :l1', 'agent_is_human :l1', 'agent_is_alive :l1',
            'agent_get_troop_id :l4 :l1', 'ge :l4 0', '!eq :l4 trp_rtc_decoy',
            'agent_get_party_id :l5 :l1', 'eq :l5 p_main_party',
            'or:eq :l4 trp_player', 'agent_is_ally :l1',
            'or:eq :l4 trp_player', '!troop_slot_ge :l4 13 1',
            'store_cur_mission_template_no :l7',
            '!is_between :l7 mst_arena_melee_fight mst_duel_with_lord',
            '!is_between :l7 mst_training_ground_trainer_talk mst_sneak_caught_fight',
            f'troop_get_slot :l5 trp_player {CHOICE}', f'is_between :l5 {START} {END}',
            'store_relation :l6 fac_player_faction :l5',
            'try_begin', '!ge :l6 80', 'troop_get_slot :l7 trp_player 162',
            'is_between :l7 trp_dragon_knight trp_player_knight',
            'store_faction_of_troop :l8 :l7', 'eq :l8 :l5', 'assign :l6 80', 'end_try',
            'ge :l6 80', f'store_sub :l3 :l5 {START}', f'val_add :l3 {first}',
            'end_try', 'cur_item_set_tableau_material :l0 :l3']


def color(ops, first, shared=False):
    mesh, index, out = (':l1', ':l5', ':l6') if shared else (':l0', ':l1', ':l2')
    trigger = f'troop_get_slot {out} trp_banner_background_color_array {index}'
    require(ops.count(trigger) == 1, trigger)
    i = ops.index(trigger)
    require(ops[i-1].startswith(f'store_sub {index} {mesh} ') and
            ops[i+1] == f'cur_tableau_set_background_color {out}', 'color location')
    branch = ['try_begin', f'is_between {mesh} {first} {first+len(COLORS)}', 'try_begin']
    for j, rgb in enumerate(COLORS):
        if j:
            branch.append('else_try_begin')
        branch.extend([f'eq {mesh} {first+j}', f'assign {out} {rgb}'])
    return ops[:i-1] + branch + ['end_try', 'else_try_begin', *ops[i-1:i+1], 'end_try'] + ops[i+1:]


def build(src, width=WIDTH):
    names = load_names(src)
    m = SimpleNamespace(N=names, kinds=KINDS)
    f = names['fac']
    require(f[f.index(START):f.index(END)] == ['fac_'+k+'_knights' for k in ORDERS], 'order sequence')
    require('tx_neutral_flag' in names['script'], 'missing neutral flags')
    data = {p: (src/p).read_bytes() for p in FILES[:-1]}
    anchor = b'load_mod_resource = tx_neutral_flags\r\n'
    require(data['module.ini'].count(anchor) == 1 and b'order_equipment' not in data['module.ini'], 'ini')
    data['module.ini'] = data['module.ini'].replace(anchor, anchor+b'load_mod_resource = order_equipment\r\n')
    rows = data['meshes.txt'].splitlines(keepends=True)
    first = int(rows[0])
    require(first == len(rows)-1 and not any(x.startswith(b'mesh_ob_') and b'_gear ' in x for x in rows), 'mesh')
    rows[0] = f'{first+len(ORDERS)}\r\n'.encode()
    for key in ORDERS:
        name = f'ob_{key}_gear'
        rows.append(f'mesh_{name} 0 {name} 0 0 0 -90 0 0 1 1 1\r\n'.encode())
    data['meshes.txt'] = b''.join(rows)
    data[BRF] = (wlp('rfver ') + pack('<I', 1) + wlp('mesh') + pack('<I', len(ORDERS))
                 + b''.join(plane(key, width) for key in ORDERS) + wlp('end'))

    def replace(line, start, key):
        t = line.decode().split()
        block, end = parse_block(t, start)
        require(end == len(t), key)
        ops = [sym(op, names, KINDS) for op in block]
        if key == 'shield_item_set_banner':
            require(ops == ['store_script_param :l0 1', 'store_script_param :l1 2', 'store_script_param :l2 3',
                            'call_script agent_troop_get_banner_mesh :l1 :l2',
                            'cur_item_set_tableau_material :l0 reg0'], key)
            ops = ops[:4] + selection(first)
        elif key in ROUND:
            # Align the charge with the boss. The next init_position resets the mask.
            require(ops[4].startswith('position_set_y 1 ') and
                    ops[5].startswith('cur_tableau_add_mesh :l0 1 ') and
                    ops[6] == 'init_position 1', key)
            y = int(ops[4].split()[-1])
            ops[5:5] = ['try_begin', f'is_between :l0 {first} {first+len(ORDERS)}',
                        f'position_set_y 1 {y-12}', 'end_try']
        else:
            ops = color(ops, first, key == 'setup_heraldry')
        return (' '.join(t[:start])+' '+' '.join(block_tokens(assemble(ops, m, key)))+' \r\n').encode()

    scripts = data['scripts.txt'].splitlines(keepends=True)
    for key in ('shield_item_set_banner', 'setup_heraldry'):
        i = 3+2*names['script'].index(key)
        require(scripts[i-1].split()[0].decode() == key, key)
        scripts[i] = replace(scripts[i], 0, key)
    data['scripts.txt'] = b''.join(scripts)
    tables = data['tableau_materials.txt'].splitlines(keepends=True)
    for key in DIRECT | ROUND:
        i, = [j for j, line in enumerate(tables) if line.startswith(key.encode()+b' ')]
        tables[i] = replace(tables[i], 9, key)
    data['tableau_materials.txt'] = b''.join(tables)
    return data


def apply(dst):
    dst = Path(dst).resolve()
    require('modules' not in [p.lower() for p in dst.parts] and not (dst/BRF).exists(), dst)
    data = build(dst)
    for key in FILES[:-1]:
        require((dst/key).resolve() == dst/key and (dst/key).stat().st_nlink == 1, key)
    require((dst/BRF).resolve() == dst/BRF, BRF)
    for name, payload in data.items():
        (dst/name).write_bytes(payload)
