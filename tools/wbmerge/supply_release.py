'''Assemble the six supply and command patches on verified offline tables, never on live files.'''
from pathlib import Path
import shutil
import sys
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import complete_lineage as lineage
from complete_lineage import check, files, read, sha, save, require
from protect import ROOT, GAME, LIVE, inventory
from nation32_base import DOC
from neutral_flags_install import idle
import supply_fort
import supply_ptw
import supply_shop
import supply_army

WORK = ROOT/'build/supply'
BK = ROOT/'backup/supply_2026-12-29'
OUTPUT = WORK/'base'
BASE = '286ef112af2d4b8cfbbe2446178e9128c22f6abf38fa12815a80b9528aab9c6b'


def baseline():
    table = read(BK/'module.json')
    require(lineage.digest(table) == BASE, 'unexpected input')
    check(table, read(lineage.BK/'after.json'))
    return table


CAND = WORK/'candidate'
TEST = WORK/'runtime/Modules/Supply_QA'
TARGET = GAME/'Modules'/LIVE
TABLES = ('quick_strings.txt', 'scripts.txt', 'presentations.txt')


def generate(folder):
    expected = baseline()
    require(folder.resolve() == folder and folder.is_relative_to(WORK) and not folder.exists(), folder)
    folder.mkdir()
    for key, value in expected.items():
        if '/' not in key and key.endswith('.txt'):
            shutil.copyfile(OUTPUT/key, folder/key)
            require(sha(folder/key) == value, key)
    for mod in (supply_ptw, supply_shop, supply_fort, supply_army):
        print(mod.__name__, mod.apply(folder))
    # No change to existing IDs, including shared UI strings used by other patches.
    file = 'quick_strings.txt'
    old = (OUTPUT/file).read_bytes().split(b'\r\n', 1)[1]
    require((folder/file).read_bytes().split(b'\r\n', 1)[1].startswith(old), file)
    delta = {p.name: sha(p) for p in folder.glob('*.txt') if sha(p) != expected[p.name]}
    require(set(delta) == set(TABLES), delta)
    lineage.numbers(lineage.ids(OUTPUT), lineage.ids(folder))
    return delta


def reproduce():
    with TemporaryDirectory(dir=WORK) as temp:
        new = Path(temp)/'candidate'
        patch = generate(new)
        if CAND.exists():
            check(files(CAND), files(new))
        else:
            new.rename(CAND)
        return patch


def protected():
    meta = read(BK/'version.json')
    require(sha(GAME/'mb_warband_wse2_x64.exe') == meta['exe'], 'WSE2 version')
    saved = read(BK/'profile.json')
    actual = inventory(DOC, [LIVE, 'WSE/'+LIVE, *saved])
    check(actual, saved)
    check(saved, read(lineage.BK/'profile.json'))


def install():
    idle()
    require(not (BK/'after.json').exists(), 'already installed')
    before = baseline()
    patch = reproduce()
    require(TEST.resolve() == TEST, TEST)
    check({k: sha(TEST/k) for k in TABLES}, patch)
    log = (WORK/'runtime/rgl_log.txt').read_bytes()
    require(all(x in log for x in (b'--module Supply_QA ', b'Loading module resource order_equipment',
                                    b'Closing log file')) and b'SCRIPT ERROR' not in log.upper(), 'trial log')
    require(b'ERROR:' not in log.upper(), 'trial error')
    check(read(WORK/'passed.json'), patch)
    check(files(BK/'module'), before)
    check(files(BK/'profile'), read(BK/'profile.json'))
    check(files(TARGET), before)
    protected()
    (BK/'trial.log').write_bytes(log)
    save(BK/'patch.json', patch)
    idle()
    written = []
    try:
        for key in TABLES:
            p = TARGET/key
            require(p.resolve() == p and p.stat().st_nlink == 1 and sha(p) == before[key], p)
            written.append(key)
            shutil.copyfile(CAND/key, p)
            require(sha(p) == patch[key], p)
        result = files(TARGET)
        check(result, before | patch)
        protected()
        save(BK/'after.json', result)
    except BaseException:
        for key in reversed(written):
            shutil.copyfile(BK/'module'/key, TARGET/key)
        check(files(TARGET), before)
        raise
    print('Released', len(result), 'protected', len(read(BK/'profile.json')))


if __name__ == '__main__':
    require(__debug__, 'Run without -O')
    if sys.argv[1:] == ['stage']:
        print(reproduce())
    elif sys.argv[1:] == ['install']:
        install()
    elif sys.argv[1:] == ['verify-live']:
        expected = baseline() | reproduce()
        check(files(TARGET), expected)
        check(read(BK/'after.json'), expected)
        protected()
        print('Verified installed module and protected files')
    else:
        raise SystemExit('supply_release.py stage | install | verify-live')
