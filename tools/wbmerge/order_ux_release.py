"""Reproduce the post-TX update in staging, then release only the reviewed files."""
import shutil
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE/'tianxuan')]
from protect import ROOT, GAME, LIVE, inventory, check, sha, read, save
from nation32_base import DOC
from neutral_flags_install import files, idle
from order_equipment import BRF, FILES, build, require
import order_ux_pctf
import order_ux_screens

TARGET = GAME/'Modules'/LIVE
BK = ROOT/'backup/order_ux_2026-12-28'
BASE = BK/'module'
WORK = ROOT/'build/order_ux'
OUT = WORK/'module'
UI = ('quick_strings.txt', 'presentations.txt')
PATCH = (*FILES[:-1], *UI)


def generate(src=BASE, scratch=WORK):
    """Rebuild against the backup each time. No trial assets or UI hooks as input."""
    product = build(src)
    with TemporaryDirectory(dir=scratch) as tmp:
        stage = Path(tmp)
        for key in UI + ('troops.txt',):
            shutil.copyfile(src/key, stage/key)
        for key in ('meshes.txt', 'scripts.txt'):
            (stage/key).write_bytes(product[key])
        order_ux_pctf.apply(stage)
        order_ux_screens.apply(stage)
        product.update({key: (stage/key).read_bytes() for key in UI})
    return product


def reproduce():
    require(not OUT.exists(), 'staging module exists')
    check(files(BASE), read(BK/'before.json'))
    product = generate()
    shutil.copytree(BASE, OUT)
    for key, data in product.items():
        (OUT/key).write_bytes(data)


def verify(dst):
    if not __debug__:
        raise RuntimeError('Run without -O')
    from test_order_equipment import verify as equipment
    from test_order_ux_pctf import check as routes
    from nation32_verify import verify_registry, verify_dpl
    from wbfmt import load_names
    product = generate()
    for key, data in product.items():
        require((dst/key).read_bytes() == data, key)
    before = read(BK/'before.json')
    patch = {k: sha(dst/k) for k in product}
    require(set(patch) == {*PATCH, BRF} and set(before) & set(patch) == set(PATCH)
            and all(before[k] != patch[k] for k in PATCH), 'changed file set')
    check(files(BASE), before)
    check(files(dst), before | patch)
    equipment(BASE, dst)
    routes(dst)
    ids = load_names(dst)
    verify_registry(dst, ids)
    verify_dpl(dst, ids)
    print('Rebuilt, 32 factions, diplomacy and module inventory verified', len(before | patch))
    return before, patch


def release():
    idle()
    require(not (BK/'after.json').exists(), 'already installed')
    require(sha(GAME/'mb_warband_wse2_x64.exe') == read(BK/'version.json')['exe'], 'WSE2 changed')
    before, patch = verify(OUT)
    runtime = WORK/'runtime'
    log = (runtime/'rgl_log.txt').read_bytes()
    require(all(t in log for t in (b'--module Order_UX ', b'Loading module resource tx_neutral_flags',
            b'Loading module resource order_equipment', b'Starting map random_scene_desert_small',
            b'Closing log file')) and b'SCRIPT ERROR' not in log.upper(), 'verify isolated trial')
    check({k: sha(runtime/'Modules/Order_UX'/k) for k in patch}, patch)
    profile = read(BK/'profile.json')
    check(files(TARGET), before)
    check(files(BK/'profile'), profile)
    check(inventory(DOC, profile), profile)
    expected = before | patch
    save(BK/'patch.json', patch)
    save(BK/'expected.json', expected)
    (BK/'isolated.log').write_bytes(log)
    idle()
    written = []
    try:
        for key in (BRF, *PATCH):
            dst = TARGET/key
            require(dst.resolve() == dst, dst)
            if key == BRF:
                with dst.open('xb') as stream:
                    written.append(key)
                    stream.write((OUT/key).read_bytes())
            else:
                require(dst.stat().st_nlink == 1 and sha(dst) == before[key], key)
                written.append(key)
                shutil.copyfile(OUT/key, dst)
            require(sha(dst) == patch[key], key)
        actual = files(TARGET)
        check(actual, expected)
        check(inventory(DOC, profile), profile)
        save(BK/'after.json', actual)
    except BaseException:
        for key in reversed(written):
            if key == BRF:
                out = BK/'interrupted'/key
                out.parent.mkdir(exist_ok=True, parents=True)
                (TARGET/key).rename(out)
            else:
                shutil.copyfile(BASE/key, TARGET/key)
        check(files(TARGET), before)
        raise
    print('Complete', len(actual), 'protected', len(profile), 'changed', len(PATCH), 'added', 1)


if __name__ == '__main__':
    if sys.argv[1:] == ['install']:
        release()
    elif sys.argv[1:] == ['reproduce']:
        reproduce()
        verify(OUT)
    elif sys.argv[1:] == ['verify']:
        verify(OUT)
    elif sys.argv[1:] == ['verify-live']:
        verify(TARGET)
        check(files(TARGET), read(BK/'after.json'))
        check(inventory(DOC, read(BK/'profile.json')), read(BK/'profile.json'))
    else:
        raise SystemExit('order_ux_release.py reproduce | verify | install | verify-live')
