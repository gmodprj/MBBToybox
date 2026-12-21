"""Capture and verify ui8. Writes only to this run's new backup and sandbox."""
import hashlib
import json
import shutil
import sys
from pathlib import Path as P

ROOT = P(__file__).resolve().parents[3]
BASE = ROOT / 'backup/tianxuan_01_2026-12-21'
WORK = ROOT / 'build/tianxuan/01'
GAME = P(r'E:\SteamLibrary\steamapps\common\MountBlade Warband')
LIVE = 'Prophesy of Pendor Complete'
TEST = 'RTC_Surface_B1'
RUNTIME = WORK / 'runtime'
MOD = RUNTIME / 'Modules' / TEST
OLD = ROOT / 'backup/aafs_01_2026-12-19'


def sha(f):
    with f.open('rb') as inp:
        return hashlib.file_digest(inp, 'sha256').hexdigest()


def save(f, value):
    f.write_text(json.dumps(value, ensure_ascii=False, indent=2), encoding='utf8')


def read(f):
    return json.loads(f.read_text(encoding='utf8'))


def inventory(root, names=('.',)):
    files = {}
    for name in names:
        t = root / name
        for f in sorted(t.rglob('*')) if t.is_dir() else [t]:
            if f.is_junction() or f.is_symlink() or not f.resolve().is_relative_to(root.resolve()):
                raise ValueError(f)
            if f.is_file():
                if f.stat().st_nlink != 1:
                    raise ValueError(f)
                files[f.relative_to(root).as_posix()] = sha(f)
    return files


def check(actual, expected):
    changes = [k for k in actual.keys() | expected.keys() if actual.get(k) != expected.get(k)]
    if changes:
        raise ValueError((len(changes),changes[:12]))


def main(documents, capture):
    profile = documents / 'Mount&Blade Warband WSE2'
    live = GAME / 'Modules' / LIVE
    spec = [LIVE, 'WSE/'+LIVE, TEST, 'WSE/'+TEST, 'controls.ini', 'rgl_config.ini', 'dxvk_check.txt']
    if capture:
        if WORK.exists() or BASE.exists() or shutil.disk_usage(ROOT).free < 50*1024**3:
            raise RuntimeError('Check run id and disk space')
        BASE.mkdir()
        WORK.mkdir(parents=True)
    for key, folder, paths in [('profile', profile, spec), ('module', live, ('.',)), ('logs', GAME, ('rgl_log.txt',))]:
        data = inventory(folder, paths)
        if key == 'module':
            check(data, read(OLD/'module.json'))
        if key == 'profile':
            if data[LIVE+'/Savegames/sg04.sav'] != data[TEST+'/Savegames/sg04.sav']:
                raise ValueError('p23 mismatch')
        if capture:
            save(BASE/(key+'.json'),data)
            for rel in data:
                dest = BASE/key/rel
                dest.parent.mkdir(exist_ok=True,parents=True)
                shutil.copy2(folder/rel,dest)
        check(inventory(BASE/key),data)
        check(data,read(BASE/(key+'.json')))
        print(key,len(data),'verified',flush=True)
    meta=read(OLD/'version.json')
    if sha(GAME/'mb_warband_wse2_x64.exe') != meta['exe']:
        raise ValueError('WSE2 changed')
    if not capture:
        return
    meta.update(date='2026-12-21',patch='Tianxuan 1.0 P1, ui8 baseline')
    save(BASE/'version.json',meta)
    RUNTIME.mkdir()
    for f in GAME.iterdir():
        if f.is_file() and (f.suffix.lower() in ('.ini','.dll','.fxo','.fx','.h','.pp','.txt','.bmp','.ico','.xml','.cfg','.dat') or f.name=='mb_warband_wse2_x64.exe') and not f.name.endswith('log.txt'):
            shutil.copy2(f,RUNTIME/f.name)
    for folder in ['CommonRes','Data','languages','music','Skins','Sounds','Textures','WSE2']:
        shutil.copytree(GAME/folder, RUNTIME/folder)
    for folder in ['Logs','Dumps']:
        (RUNTIME/folder).mkdir()
    shutil.copytree(BASE/'module',MOD)
    check(inventory(MOD),read(BASE/'module.json'))
    shutil.copy2(BASE/'profile/rgl_config.ini',WORK/'trial.ini')
    print('runtime verified',flush=True)


if __name__=='__main__':
    main(P(sys.argv[1]),sys.argv[2:] == ['--capture'])
