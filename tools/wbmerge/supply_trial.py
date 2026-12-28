"""Supply_QA 새 게임 메뉴 전용. 실사용 모듈에는 복사하지 않는다."""
from pathlib import Path
import shutil
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from supply_release import CAND, TEST, BK, TABLES, WORK, protected, require, DOC
import wbfmt as W
from pf_hooks import Module, assemble
import oso_preset as ps
import oso_sets as se
from supply_army_probe import probe


def seed():
    # 고유한 새 모듈에서만 제공한다. 파일이 이미 있는 두 번째 실행에는 메뉴가 없다.
    ops = ['dict_create :l50', 'dict_load_file_json :l50 qstr_oso_ps_kfile',
           'try_begin', '!dict_has_key :l50 qstr_oso_ps_kmagic']
    for kind, i, troop, qty in [(1, 0, 'trp_tx_0007', 7), (1, 1, 'trp_dragon_knight', 9),
                               (2, 1, 'trp_dragon_knight', 11)]:
        t = ps.PT[kind]
        ops += [f'troop_set_slot {t} {ps.PW*i} 1', f'troop_set_slot {t} {ps.PW*i+1} {troop}',
                f'troop_set_slot {t} {ps.PW*i+2} {qty}', f'str_store_troop_name {ps.NS} {troop}',
                f'call_script oso_ps_write {kind} {i} 1']
    return [*ops, 'end_try', 'dict_free :l50', 'call_script oso_ps_open 1 0 0']


def prepare():
    protected()
    require(TEST == TEST.resolve() == WORK/'runtime/Modules/Supply_QA', 'isolated only')
    for file in (*TABLES, 'menus.txt', 'languages/ko/game_menus.csv'):
        path = TEST/file
        require(path.resolve() == path and path.stat().st_nlink == 1, path)
        shutil.copyfile((CAND if file in TABLES else BK/'module')/file, path)
    m = Module(TEST, W.load_names(TEST))

    def block(code):
        return ' '.join(W.block_tokens(assemble(code, m, 'supply trial')))

    choices = {}
    if not (DOC/'WSE/Supply_QA/osopreset.json').exists() and not list((WORK/'storage').rglob('osopreset.json')):
        choices['Seed_O06'] = seed()
    choices['Patrol'] = ['call_script oso_ps_open 1 0 0']
    choices['Army'] = ['call_script oso_ps_open 2 0 0']
    choices['Settings'] = [f'troop_set_slot {se.S3} {se.SEL_SLOT} -1', 'assign oso_confirm 0',
                           'start_presentation prsnt_oso_sets']
    choices['Council'] = ['start_presentation prsnt_omcs_council']
    choices['Shop'] = ['call_script uis_init',
                       *[f'troop_set_slot trp_find_item_cheat {i} 0'
                         for i in [200, 201, 203, 207, 208, 216, 228, 229, 337, 383, 384, 385]],
                       'str_clear 70', 'start_presentation prsnt_uis_main']
    choices['Gems'] = ['call_script qgp_give 5', 'start_presentation prsnt_qgp_take_out']
    choices['Tweaks'] = ['start_presentation prsnt_ptw_settings']
    choices['Pendor'] = ['start_presentation prsnt_pf_settings']
    menu = W.read_lines(TEST/'menus.txt')
    row, = [i for i, s in enumerate(menu) if s.startswith('menu_start_game_0 ')]
    menu[row] = ' '.join([*menu[row].split()[:4], block(probe()), str(len(choices)+1)])
    options = [f'mno_supply_{k} 0 {{!}}{k} '+block(v)+' .' for k,v in choices.items()]
    menu[row+1] = ' '+' '.join(options)+' mno_go_back 0 Go_back 1 2055 0 . '
    W.write_lines(TEST/'menus.txt', menu)
    path = TEST/'languages/ko/game_menus.csv'
    rows = path.read_bytes().splitlines(keepends=True)
    require(rows[0].startswith(b'\xef\xbb\xbfmenu_start_game_0|'), 'language')
    rows[0] = (b'\xef\xbb\xbfmenu_start_game_0|Supply QA / F09^^Proposals {reg60} to {reg61} / Order {reg62} goal {reg63}'
               b' / Result {reg64}^Group {reg65} goal {reg66} / Expected {reg67} / Army {reg68} goal {reg69}'
               b'^70  {reg70} / {reg71} / {reg72} / {reg73} / {reg74}'
               b'^75  {reg75} / {reg76} / {reg77} / {reg78} / {reg79}'
               b'^80  {reg80} / {reg81} / {reg82} / {reg83} / {reg84}'
               b'^85  {reg85} / {reg86} / {reg87}\r\n')
    path.write_bytes(b''.join(rows))
    print(list(choices))


if __name__ == '__main__':
    prepare()
