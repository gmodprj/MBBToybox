"""Validate the current release against the exact pre-install manifest and interactive trial."""
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import re
import subprocess
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import campaign_release as R
from campaign_release import W, CAND, BASE, WORK, BK, QA, require, sha, check, save
from nation32_verify import verify_registry, verify_dpl


def scope():
    scripts = {'dfes_'+f.__name__ for f in R.campaign_dfes.PATCHES}
    scripts |= {k for k in R.campaign_dpl.CHANGES if k.startswith('dpl_')}
    scripts |= set('nfr_pick nfr_field nfr_add nfr_buy nfr_cheat_pts nfr_tell'.split())
    presentations = Counter(dict(ptw_settings=3,oso_sets=3,nfr_recruit=3,uis_main=2,dpl=2,
            nfr=2,pctf_routes=2,pctf_main=1,pctf_editor=1,pctf_check=1,pctf_presets=1,
            pctf_settings=1,pf_settings=1,dpl_lords=1,tx_folio=1))
    for key,wanted in [('scripts',Counter(scripts)),('menus',Counter(['menu_dpl_offer'])),
                       ('presentations',presentations)]:
        before, after = [W.read_lines(d/(key+'.txt')) for d in (BASE,CAND)]
        changes = Counter()
        for i,(old,new) in enumerate(zip(before,after,strict=True)):
            if old.startswith('prsnt_'):
                name = old.split()[0][6:]
            if old==new:
                continue
            if key=='presentations':
                require(old.startswith('-') and old.split()[0]==new.split()[0],(key,i))
            else:
                require(before[i-1].endswith(' -1') if key=='scripts' else old.lstrip().startswith('mno_'),(key,i))
                name = before[i-1].split()[0]
            changes[name]+=1
        require(changes==wanted,(key,changes-wanted,wanted-changes))
    old,new = [(d/'quick_strings.txt').read_bytes().split(b'\r\n',1)[1] for d in (BASE,CAND)]
    require(new.startswith(old),'old string modified')
    delta = new[len(old):].decode('utf8')
    chars = set(map(int,re.findall(r'code="(\d+)"',(QA/'Data/font_data.xml').read_text('utf8'))))
    missing = {ch for ch in delta if ord(ch)>127 and ord(ch) not in chars}
    require(len(delta.splitlines())==31 and not missing,('glyphs',missing))
    names = W.load_names(CAND)
    verify_registry(CAND,names)
    verify_dpl(CAND,names)
    print('Scope OK',len(scripts),len(presentations),sum(presentations.values()),flush=True)


def warnings(path):
    return Counter(s[11:].replace(QA.name,R.LIVE) for s in path.read_text('utf8',errors='replace').splitlines()
                   if 'WARNING:' in s or 'Unable to map' in s)


def run(test, directory=CAND):
    subprocess.run([sys.executable,'-I','-B','-X','utf8',str(HERE/(test+'.py')),str(directory)],check=True)


def verify():
    require(__debug__,'assertions required')
    delta = R.reproduce()
    R.protected()
    scope()
    log = R.trial()
    old,new = warnings(BK/'logs/rgl_log.txt'),warnings(R.LOG)
    require(new==old,('warnings',new-old,old-new))
    total = suites(CAND)
    check(delta,R.reproduce())
    require(R.trial()==log,'trial changed')
    R.protected()
    save(WORK/'passed.json',delta|{'log':log})
    print('PASS',total,'suites',sum(new.values()),'baseline warnings',delta)


def suites(directory):
    tests = ['validate','test_campaign_dfes','test_campaign_dpl','test_campaign_nfr','test_campaign_tx',
             'test_campaign_ime','test_order_ux_pctf','test_campaign_routes','test_campaign_ptw',
             'test_campaign_fort','test_supply_ptw','test_supply_army','test_supply_fort',
             'test_pctf_transfer','test_campaign_readability']
    with ThreadPoolExecutor(max_workers=3) as pool:
        list(pool.map(lambda test: run(test, directory), tests))
    return len(tests)


if __name__=='__main__':
    verify()
