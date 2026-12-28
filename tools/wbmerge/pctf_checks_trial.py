'''In-memory WSE2 trial on a disposable module. No WSE file writes.'''
from pathlib import Path
import shutil
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from pctf_checks_release import OUTPUT, TEST, CAND, TABLES, require
from pctf_guard import C, D, L, R, op, tagged, decode


def prepare():
    require(TEST.resolve() == TEST, TEST)
    for key in (*TABLES, 'menus.txt', 'languages/ko/game_menus.csv'):
        dest = TEST/key
        require(dest.resolve() == dest and dest.stat().st_nlink == 1, dest)
        shutil.copyfile((CAND if key in TABLES else OUTPUT)/key, dest)
    lines = C.read_lines(TEST/'scripts.txt')
    scripts = [s.split()[0] for s in lines if s.endswith(' -1') and len(s.split()) == 2]
    sid = {n: tagged('script', i) for i, n in enumerate(scripts)}
    q = {s.split()[0]: tagged('qstr', i) for i, s in enumerate(C.read_lines(TEST/'quick_strings.txt')[1:]) if s}
    screens = [s.split()[0] for s in C.read_lines(TEST/'presentations.txt') if s.startswith('prsnt_')]
    exp = decode(lines[lines.index('pctf_x_export -1') + 1])
    a = exp.index(op('dict_create', L(0)))
    preflight = op('call_script', sid['pctf_x_preflight'], L(0))
    b = exp.index(preflight)
    probe = [op('troop_set_slot', D, C.X_OFF, 1), op('call_script', sid['pctf_initialize']),
             op('call_script', sid['pctf_g_seed']), *exp[a:b], preflight, op('assign', R(40), R(3))]

    def change(kind, index, value):
        return [op('assign', R(1), index), op('str_store_string', C.X_KEY, q['qstr_pctf_xk_'+kind]),
                op('dict_set_int', L(0), C.X_KEY, value)]

    for result, (kind, index, bad) in enumerate([('i', 4702, 271), ('i', 3, 21), ('a', 0, 1000)], 41):
        probe.extend([op('assign', R(1), index), op('str_store_string', C.X_KEY, q['qstr_pctf_xk_'+kind]),
                      op('dict_get_int', L(48), L(0), C.X_KEY, 0), *change(kind, index, bad),
                      preflight, op('assign', R(result), R(3)), *change(kind, index, L(48))])
    probe.extend([op('dict_free', L(0)), op('troop_get_slot', R(44), D, C.S_TREES)])
    require(all(x[0] not in (3217, 3218) for x in probe), 'I/O in fixture')
    menu = C.read_lines(TEST/'menus.txt')
    row = next(i for i, s in enumerate(menu) if s.startswith('menu_start_game_0 '))
    menu[row] = ' '.join([*menu[row].split()[:4], C.block(probe), '4'])
    choices = []
    for name in ('main', 'check', 'settings'):
        screen = tagged('prsnt', screens.index('prsnt_pctf_'+name))
        choices.append('mno_guard_'+name+' 0 {!}'+name+' '+C.block([op('start_presentation', screen)])+' .')
    menu[row+1] = ' '+' '.join(choices)+' mno_go_back 0 Go_back 1 2055 0 . '
    C.write_lines(TEST/'menus.txt', menu)
    path = TEST/'languages/ko/game_menus.csv'
    rows = path.read_bytes().splitlines(keepends=True)
    require(rows[0].startswith(b'\xef\xbb\xbfmenu_start_game_0|'), 'language')
    rows[0] = (b'\xef\xbb\xbfmenu_start_game_0|PCTF guard  /  isolated memory^^Valid {reg40}   Link {reg41}'
               b'   Range {reg42}   Stat {reg43}   Trees {reg44}^^Expected  0  3  2  4\r\n')
    path.write_bytes(b''.join(rows))


if __name__ == '__main__':
    prepare()
