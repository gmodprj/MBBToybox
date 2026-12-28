"""Disposable equipment review harness for a copied runtime only. No player saves."""
from pathlib import Path
from types import SimpleNamespace
from struct import pack
import shutil
from order_equipment import FILES, BRF, plane, require, assemble, load_names, KINDS
from wbfmt import read_lines, write_lines, block_tokens

ROOT = Path(__file__).resolve().parents[2]
WORK = ROOT/'build/order_ux'
TEST = WORK/'runtime/Modules/Order_UX'
CANDIDATE = WORK/'module'


def prepare(compare=False):
    require(TEST.resolve() == TEST and TEST.is_dir(), TEST)
    for key in [*FILES, 'menus.txt', 'languages/ko/game_menus.csv', 'mission_templates.txt',
                'presentations.txt', 'quick_strings.txt']:
        p = TEST/key
        require(p.resolve() == p and (not p.exists() or p.stat().st_nlink == 1), p)
        shutil.copyfile(CANDIDATE/key, p)
    n = load_names(TEST)
    m = SimpleNamespace(N=n, kinds=KINDS)
    def ops(seq):
        return ' '.join(block_tokens(assemble(seq, m, 'test')))

    # Reserve only the dragon plane in this copy for same-camera size comparison.
    old = plane('dragon')
    alt = plane('phoenix', .80, -.77)
    alt = alt.replace(pack('<I', 15)+b'ob_phoenix_gear', pack('<I', 14)+b'ob_dragon_gear')
    require(b'ob_dragon_gear' in alt, 'test variant')
    a = (TEST/BRF).read_bytes()
    require(a.count(old) == 1, 'dragon geometry')
    if compare:
        (TEST/BRF).write_bytes(a.replace(old,alt))
    menus = read_lines(TEST/'menus.txt')
    i = next(j for j,x in enumerate(menus) if x.startswith('menu_start_game_0 '))
    options = []
    def option(key, lines):
        options.append('mno_ou_'+key+' 0 {!}'+key+' '+ops(lines)+' .')
    for tag,order,shield,body in [('Original', '0', 1420,545), ('Round_A','fac_phoenix_knights',1420,545),
                                  ('Round_B' if compare else 'Dragon','fac_dragon_knights',1420,545),
                                  ('Kite_A','fac_phoenix_knights',1469,409),
                                  ('Kraken_TX','fac_kraken_knights',3577,3356)]:
        option(tag,['troop_raise_attribute trp_player 0 30','troop_raise_skill trp_player 26 10',
                    *[f'troop_set_inventory_slot trp_player {j} -1' for j in range(10)],
                    'troop_set_inventory_slot trp_player 0 itm_sword_medieval_a',
                    f'troop_set_inventory_slot trp_player 1 {n["itm"][shield]}',
                    f'troop_set_inventory_slot trp_player 5 {n["itm"][body]}',
                    'troop_set_slot trp_player 13 spr_banner_a',
                    'troop_set_slot trp_player 162 trp_phoenix_knight',
                    'set_relation fac_player_faction fac_dragon_knights 85',
                    'set_relation fac_player_faction fac_kraken_knights 85',
                    f'troop_set_slot trp_player 985 {order}',
                    'set_jump_mission mst_camp_review_soldiers', 'scene_set_day_time 12',
                    'jump_to_scene scn_random_scene_desert_small',
                    'assign g_encountered_party -1', 'change_screen_mission'])
    option('PCTF',['call_script pctf_initialize','call_script pctf_g_seed','call_script pctf_e_open 0',
                   'troop_set_slot trp_pctf_data_0 4442 2', 'start_presentation prsnt_pctf_editor'])
    from order_banner_ui import open_screen
    option('Orders',open_screen())
    options.append('mno_go_back 0 Go_back 1 2055 0 .')
    menus[i] = menus[i].rsplit(None,1)[0]+' '+str(len(options))
    menus[i+1] = ' '+' '.join(options)+' '
    write_lines(TEST/'menus.txt',menus)
    lang = TEST/'languages/ko/game_menus.csv'
    rows = lang.read_bytes().splitlines(keepends=True)
    require(rows[0].startswith(b'\xef\xbb\xbfmenu_start_game_0|'), 'locale')
    rows[0]=b'\xef\xbb\xbfmenu_start_game_0|Order equipment  /  disposable scene^^Round A and B  /  Kite A  /  TX Kraken\r\n'
    lang.write_bytes(b''.join(rows))
    mt=read_lines(TEST/'mission_templates.txt')
    i=next(j for j,x in enumerate(mt) if x.startswith('mst_camp_review_soldiers '))+4
    # Show front/side/rear without requiring camera input.
    extra = ['0.200000 0.000000 0.000000  0  '+ops([
        'get_player_agent_no :l0','ge :l0 0','agent_is_active :l0','set_fixed_point_multiplier 100',
        'agent_get_position 55 :l0','position_move_z 55 123',
        'store_mission_timer_a :l1',
        'try_begin','!ge :l1 6','position_rotate_z 55 150',
        'else_try_begin','position_rotate_z 55 330','end_try',
        'position_move_y 55 -140','mission_cam_set_mode 1','mission_cam_set_position 55',
        'ge :l1 13','jump_to_menu menu_start_game_0','finish_mission'])+' ']
    mt[i+1+int(mt[i]):i+1+int(mt[i])]=extra
    mt[i]=str(int(mt[i])+len(extra))
    write_lines(TEST/'mission_templates.txt',mt)


if __name__=='__main__':
    prepare()
