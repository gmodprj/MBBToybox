"""Disposable no-save start check. Never copy trial files back to the candidate."""
import shutil
from neutral_flags import (WORK, OUT, ROOT, FACTIONS, FIRST, KINDS, SimpleNamespace,
                           assemble, iff, block_tokens, load_names, parse_block, sym, check)
from wbfmt import read_lines, write_lines

RUNTIME = WORK/'runtime'
TRIAL = RUNTIME/'Modules/TX_Flags'


def localize():
    # WSE2 prefers the existing translated menu body even with a {!} prefix.
    csv = TRIAL/'languages/ko/game_menus.csv'
    check(csv.resolve() == csv and csv.stat().st_nlink == 1, 'trial translation')
    rows = csv.read_bytes().splitlines(keepends=True)
    check(rows[0].startswith(b'\xef\xbb\xbfmenu_start_game_0|'), 'menu key')
    rows[0] = (b'\xef\xbb\xbfmenu_start_game_0|TX FLAGS^^Patrol flags    {reg40} / 49^^'
               b'Commander flags    {reg41} / 57^^Recovered    {reg42} / 49\r\n')
    csv.write_bytes(b''.join(rows))


def map_action(menus, m):
    # Use the existing Continue option only in the throwaway copy.
    i = next(i for i, x in enumerate(menus) if x.startswith('menu_start_game_0 '))+1
    check(menus[i].startswith(' mno_continue 0 Continue... '), 'trial menu')
    action = ['set_fixed_point_multiplier 100', 'party_get_position 40 p_main_party']
    for j in range(19):
        x, y = ((j % 5)-2)*180, (j//5-2)*180
        action += iff(f'troop_get_slot :l1 trp_tx_0918 {100+j}', 'gt :l1 0', 'party_is_active :l1',
                      'party_set_flags :l1 16384 1', 'party_set_ai_behavior :l1 0',
                      'copy_position 41 40', f'position_move_x 41 {x} 1',
                      f'position_move_y 41 {y+90} 1', 'party_set_position :l1 41')
    action += ['set_camera_follow_party p_main_party 1', 'change_screen_map']
    menus[i] = (' mno_continue 0 Continue... '+' '.join(block_tokens(assemble(action, m, 'trial map')))
                +' . mno_go_back 0 Go_back 1 2055 0 . ')


def prepare():
    check(not TRIAL.exists() and TRIAL.resolve() == TRIAL, 'new sandbox required')
    m = SimpleNamespace(N=load_names(OUT), kinds=KINDS)
    scripts = read_lines(OUT/'scripts.txt')
    menus = read_lines(OUT/'menus.txt')
    pos = next(i for i, x in enumerate(menus) if x.startswith('menu_start_game_0 '))
    tokens = menus[pos].split()
    ops, end = parse_block(tokens, 4)
    check(end == len(tokens)-1, 'menu')
    label = '{!}TX_FLAGS^^Patrol_flags___{reg40}_/_49^^Commander_flags___{reg41}_/_57^^Recovered___{reg42}_/_49'
    tokens[2] = label
    body = ['assign dfes_on 1', 'assign :l40 0', 'assign :l41 0', 'assign :l42 0']
    recover = ['call_script omcs_banner_all']
    for i in range(49):
        name = f'tx_patrol_{i}'
        lines = [sym(op, m.N, KINDS) for op in parse_block(
            scripts[3+2*m.N['script'].index(name)].split(), 0)[0]]
        f = int(next(x for x in lines if x.startswith('eq :l2 ')).split()[-1])-76
        icon = FIRST+FACTIONS.index(f)
        probe = [f'troop_get_slot :l1 trp_tx_0918 {100+i}', 'gt :l1 0', 'party_is_active :l1',
                 'party_get_banner_icon :l2 :l1', f'eq :l2 {icon}']
        body += [f'call_script {name}', *iff('eq reg0 1', *probe, 'val_add :l40 1', 'party_set_banner_icon :l1 0')]
        recover += iff(*probe, 'val_add :l42 1')
    body += recover
    for i in range(19):
        for j in range(3):
            body += [f'spawn_around_party p_town_1 pt_tx{13+i}_chief{j}', 'assign :l1 reg0',
                     *iff('gt :l1 0', 'party_is_active :l1', 'call_script tx_neutral_flag :l1',
                          'party_get_banner_icon :l2 :l1', f'eq :l2 {FIRST+i}', 'val_add :l41 1')]
    body += [f'assign reg{i} :l{i}' for i in (40, 41, 42)]
    m.N['script'].append('tx_flag_probe')
    scripts[1] = str(len(m.N['script']))
    scripts[-1:] = ['tx_flag_probe -1', ' '+' '.join(block_tokens(assemble(body, m, 'probe')))+' ', '']
    ops += assemble(['call_script tx_flag_probe'], m, 'probe')
    menus[pos] = ' '.join(tokens[:4]+block_tokens(ops)+tokens[-1:])
    map_action(menus, m)
    shutil.copytree(OUT, TRIAL)
    write_lines(TRIAL/'menus.txt', menus)
    write_lines(TRIAL/'scripts.txt', scripts)
    localize()
    cfg = (ROOT/'build/tianxuan/01/nation32/test.ini').read_bytes()
    for key in (b'bBackupOnExit', b'bMusic', b'bSound'):
        cfg = cfg.replace(key+b'=true', key+b'=false')
    (WORK/'test.ini').write_bytes(cfg)
    print('Prepared', TRIAL.name, len(body))


if __name__ == '__main__':
    prepare()
