"""One local release, after the TX_Flags engine run. No trial menus, saves or settings."""
import os
import shutil
import subprocess
import sys
from neutral_flags import (WORK, BASE, BACKUP, OUT, NEW, PATCH, check, build, sha, read, save)
from protect import GAME, LIVE, inventory, check as compare
from nation32_base import DOC

TARGET = GAME/'Modules'/LIVE


def idle():
    listing = subprocess.check_output(['tasklist.exe', '/FO', 'CSV', '/NH'])
    check(b'mb_warband' not in listing.lower(), 'Close Warband first')


def files(root):
    check(root.resolve() == root, root)
    out = {}
    for folder, dirs, names in os.walk(root):
        parent = type(root)(folder)
        for name in dirs+names:
            p = parent/name
            check(not p.is_symlink() and not p.is_junction(), p)
        for name in names:
            p = parent/name
            check(p.stat().st_nlink == 1, p)
            out[p.relative_to(root).as_posix()] = sha(p)
    return out


def release():
    check(sys.argv[1:] == ['install'] and not (BACKUP/'after.json').exists(), 'one new install only')
    idle()
    check(sha(GAME/'mb_warband_wse2_x64.exe') == read(BACKUP/'version.json')['exe'], 'WSE2 changed')
    log = (WORK/'runtime/rgl_log.txt').read_bytes()
    check(b'Loading module resource tx_neutral_flags' in log and b'Closing log file' in log
          and b'SCRIPT ERROR' not in log.upper(), 'check trial')
    before = read(BACKUP/'before.json')
    profile = read(BACKUP/'profile.json')
    patch = read(WORK/'patch.json')
    check(set(patch) == set(PATCH+NEW) and set(before) & set(patch) == set(PATCH), 'allowlist')
    expected = before | patch
    for key, data in build().items():
        check((OUT/key).read_bytes() == data, key)
    compare(files(BASE), before)
    compare(files(OUT), expected)
    compare(files(TARGET), before)
    compare(inventory(DOC, profile), profile)
    compare(files(BACKUP/'profile'), profile)
    save(BACKUP/'patch.json', patch)
    save(BACKUP/'expected.json', expected)
    idle()
    written = []
    try:
        for key in [*NEW, 'module.ini', 'map_icons.txt', 'scripts.txt']:
            dest = TARGET/key
            check(dest.resolve() == dest and (not dest.exists() if key in NEW else
                  dest.stat().st_nlink == 1 and sha(dest) == before[key]), key)
            if key in NEW:
                with dest.open('xb') as stream:
                    written.append(key)
                    stream.write((OUT/key).read_bytes())
            else:
                written.append(key)
                shutil.copyfile(OUT/key, dest)
            check(sha(dest) == patch[key], key)
        actual = files(TARGET)
        compare(actual, expected)
        compare(inventory(DOC, profile), profile)
        save(BACKUP/'after.json', actual)
    except BaseException:
        for key in reversed(written):
            if key in NEW:
                dst = BACKUP/'interrupted'/key
                dst.parent.mkdir(exist_ok=True, parents=True)
                (TARGET/key).rename(dst)
            else:
                shutil.copyfile(BASE/key, TARGET/key)
        compare(files(TARGET), before)
        raise
    print('Complete', len(actual), 'protected', len(profile), 'changed', len(PATCH), 'added', len(NEW))


if __name__ == '__main__':
    release()
