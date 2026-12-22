"""P6-only isolated baseline and protection guard."""
from pathlib import Path
import sys,shutil,os
from protect import ROOT,GAME,LIVE,WORK,MOD,inventory,sha,save,read,check
B=ROOT/'backup/tianxuan_dfes32_01'
W=WORK/'nation32'
BASE=B/'module'
P6=GAME/'Modules'/LIVE
DOC=Path.home()/'OneDrive/문서/Mount&Blade Warband WSE2'
EXPECTED=read(ROOT/'backup/tianxuan_p6_2026-12-22/installed.json')
def snapshot():
    return inventory(DOC,[n for n in [LIVE,'WSE/'+LIVE,'controls.ini','rgl_config.ini','dxvk_check.txt','RTC_Surface_B1','WSE/RTC_Surface_B1'] if (DOC/n).exists()])
def guard():
    check(snapshot(),read(B/'profile.json'))
    check(inventory(P6),EXPECTED)
if __name__=='__main__':
    if sys.argv[1:] == ['capture']:
        assert (DOC/'rgl_config.ini').exists() and not B.exists() and not W.exists()
        prof=snapshot()
        B.mkdir()
        W.mkdir()
        for name in prof:
            f=B/'profile'/name
            f.parent.mkdir(parents=True,exist_ok=True)
            shutil.copy2(DOC/name,f)
        check(inventory(B/'profile'),prof)
        save(B/'profile.json',prof)
        check(inventory(P6),EXPECTED)
        shutil.copytree(P6,BASE)
        check(inventory(BASE),EXPECTED)
        shutil.copytree(BASE,W/'candidate')
        check(inventory(W/'candidate'),EXPECTED)
        print('P6 verified',len(EXPECTED),len(prof))
    else:guard()
