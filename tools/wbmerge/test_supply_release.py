"""회귀 시험과 격리판 재시작을 모두 확인한 입력에만 배포용 지문 생성."""
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import re
import subprocess
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import supply_release as R
from supply_release import BK, WORK, TEST, CAND, OUTPUT, require, check, sha, read
import wbfmt as W


def scope():
    allowed = {
        'scripts': set('''game_get_total_wage pf_lance_broke pf_auto_sell_all pf_auto_sell
            uis_price uis_buy uis_totals qgp_take qgp_give qgp_take_out
            oso_ei_head oso_ei_export oso_ei_import oso_set_new oso_ps_load oso_ps_cands
            omcs_move omcs_move_fit omcs_fill omcs_disband omcs_army_tick omcs_gr_order omcs_gr_run
            omcs_council omcs_ps_fill'''.split()),
        'presentations': {'prsnt_'+x for x in '''budget_report pf_settings ptw_settings uis_main
            qgp_take_out oso_sets oso_presets oso_preset_edit omcs_army omcs_council'''.split()},
    }
    for key, names in allowed.items():
        before, after = [W.read_lines(d/(key+'.txt')) for d in (OUTPUT, CAND)]
        changed = set()
        screen = None
        for i, (a, b) in enumerate(zip(before, after, strict=True)):
            if a.startswith('prsnt_'):
                screen = a.split()[0]
            if a == b:
                continue
            if key == 'scripts':
                require(before[i-1].endswith(' -1'), 'script header')
                changed.add(before[i-1].split()[0])
            else:
                require(a.startswith('-') and a.split()[0] == b.split()[0], 'screen header')
                changed.add(screen)
        require(changed == names, (key, changed ^ names))
    old = (OUTPUT/'quick_strings.txt').read_bytes().split(b'\r\n', 1)[1]
    strings = (CAND/'quick_strings.txt').read_bytes().split(b'\r\n', 1)[1]
    require(strings.startswith(old), 'existing strings')
    new = strings[len(old):].decode('utf8')
    chars = set(map(int, re.findall(r'code="(\d+)"', (TEST/'Data/font_data.xml').read_text('utf8'))))
    missing = {ch for ch in new if ord(ch) > 127 and ord(ch) not in chars}
    require(not missing and len(new.splitlines()) == 155, ('font / strings', missing))


def trial():
    def warnings(path):
        return Counter(s[11:].replace('Supply_QA', R.LIVE) for s in path.read_text(errors='replace').splitlines()
                       if 'WARNING:' in s or 'Unable to map' in s)

    expected = warnings(BK/'logs/rgl_log.txt')
    for path in (BK/'O06.log', WORK/'runtime/rgl_log.txt'):
        log = path.read_bytes()
        require(all(s in log for s in (b'--module Supply_QA ', b'Closing log file', b'Launching game...'))
                and not any(s in log.upper() for s in (b'SCRIPT ERROR', b'ERROR:', b'EXCEPTION_ACCESS')),
                'trial log')
        require(warnings(path) == expected, 'changed warnings')
    a, b = [read(BK/f'O06-{x}.json') for x in ('before', 'after')]
    require((a['k1p0t0'], a['k1p0c0'], a['k1p1n'], a['k1p1c0'], a['k2p1c0'])
            == ('3392', '7', '1', '9', '11'), 'trial sample')
    require(b == a | {'k1p1n':'0', 'k1p1m':''}, 'trial deletion')
    require(read(R.DOC/'WSE/Supply_QA/osopreset.json') == b, 'reread')
    print('Trial and deletion OK, warnings unchanged', sum(expected.values()), flush=True)


def run(test):
    args = [sys.executable, '-I', '-B', '-X', 'utf8', str(HERE/(test+'.py')), str(CAND)]
    subprocess.run(args, check=True)


def verify():
    require(__debug__, 'assertions required')
    patch = R.reproduce()
    R.protected()
    check({k: sha(TEST/k) for k in R.TABLES}, patch)
    scope()
    trial()
    with ThreadPoolExecutor(max_workers=3) as pool:
        list(pool.map(run, ['validate', 'test_supply_shop', 'test_supply_ptw', 'test_supply_fort',
                            'test_supply_army', 'test_pctf_transfer']))
    check({k: sha(CAND/k) for k in R.TABLES}, patch)
    R.save(WORK/'passed.json', patch)
    print('PASS supply release', patch)


if __name__ == '__main__':
    verify()
