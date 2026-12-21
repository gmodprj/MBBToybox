"""Temporary p5e mission probes for 1.8. Workspace only, no campaign saves."""
import sys,shutil
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from trial18 import source
from protect import MOD,WORK,sha,save,read as manifest
from world import L,S,G,T,REG,ON,INTERVAL,DATA,op,put,read,eq,block,setv,camp_menu
from folio import TAG
from probe import write

files=['menus.txt','mission_templates.txt','quick_strings.txt']
def check(m):
    for k in files:
        p=MOD/k
        assert p.resolve()==p and p.stat().st_nlink==1 and sha(p)==m[k],k
def edit(folder,mode):
    check(source)
    folder.mkdir()
    for k in files:shutil.copy2(MOD/k,folder/k)
    a,m,q=[(folder/k).read_text('utf-8-sig').splitlines() for k in files]
    def message(s):
        key=int(q[0])
        q.append('qstr_txprobe_'+str(key)+' {!}'+s.replace(' ','_'))
        q[0]=str(key+1)
        return op(1106,TAG+key,0xff00ffcc)
    def menu(name):return next(j for j,v in enumerate(a) if v.startswith('menu_'+name+' '))+1
    j=menu('camp_world')
    opts=camp_menu.parse_opts(a[j])
    action=next(o[3] for o in opts if o[0]=='mno_tx_folio')
    visit=next(o[3] for o in camp_menu.parse_opts(a[menu('town')]) if o[0]=='mno_town_tavern')
    assert visit[-3:]==[op(1,S+1558,G+271,L+2),op(2048),op(3)]
    patrol=[setv(ON,1),setv(INTERVAL,1),op(1,S+1505),put(1,1),put(2,1),put(3,23),put(4,1),
        op(1,S+1557),read(L+45,101),read(REG+42,4),setv(REG+41,L+45),setv(REG+40,REG),
        message('spawn {reg40} party {reg41} next {reg42}'),
        op(4),op(32,L+45,0),op(132,L+45),op(1652,REG+43,L+45,0),op(1541,REG+44,REG+43,5),
        message('leader {reg43} armor {reg44}'),op(1623,L+45,9<<56,2),op(1640,L+45,0),
        op(1639,L+45,0),op(3),op(2052)]
    inn=[setv(G+271,22),put(20,6),*visit]
    if mode=='both':
        action[:]=[read(L+46,600),op(4),op(1<<31|30,L+46,2),op(2105,L+46,1),
                   put(600,L+46),*inn,op(5),*patrol,op(3)]
    else:action[:]=inn if mode=='talk' else patrol
    a[j]=' '+' '.join(camp_menu.opt_line(o) for o in opts)+' '
    def trigger(seconds,ops):
        return '0.000000 %d.000000 100000000.000000  0  '%seconds+block(ops)
    assert m[51]=='17' and m[581]=='114'
    if mode!='talk':
        test=[op(1700,L),op(1770,L+1,L),op(2067,REG+40,L),setv(REG+41,0),setv(REG+42,-1),
          setv(REG+43,0),setv(REG+44,-1),op(12,L+2),op(1702,L+2),op(1704,L+2),
          op(1770,L+3,L+2),op(1788,L+3,L+1),op(1718,L+4,L+2),op(33,L+4,3385,4695),
          op(2105,REG+41,1),eq(L+4,3589),setv(REG+42,L+4),op(1720,REG+43,L+2,1),
          op(1726,REG+44,L+2,0),op(3)]
        times=[3,9,15,30,60,90,120]
        extra=[]
        if mode=='charge':
            times.extend([150,180,240,300])
            extra=[trigger(i,[op(1700,L),op(1770,L+1,L),op(1790,L+1,9,2)]) for i in [11,35,65]]
        extra.extend(trigger(i,[*test,message(str(i)+'s speed {reg40} enemy {reg41} boss {reg42} hp {reg43} item {reg44}')]) for i in times)
        m[582:582]=extra
        m[581]=str(114+len(extra))
    if mode in ('both','talk'):
        talk=[read(L,40),op(12,L+1),op(1704,L+1),op(1718,L+2,L+1),eq(L+2,L),
            setv(REG+40,L),read(REG+41,20),op(520,REG+42,DATA+1,L),op(520,REG+43,DATA+1,0),
            op(1804,REG+44,L+1,5),op(1541,REG+45,L,5),
            message('NPC {reg40} next {reg41} seen {reg42} zero {reg43} body {reg44} slot {reg45}'),op(1920,L),op(3)]
        m[52:52]=[trigger(1,talk),trigger(15,[op(1907,0)])]
        m[51]='19'
    for k,r in zip(files,[a,m,q]):write(folder/('probe-'+k),r)
    modified={k:sha(folder/('probe-'+k)) for k in files}
    save(folder/'modified.json',modified)
    for k in files:shutil.copyfile(folder/('probe-'+k),MOD/k)
    check(modified)
def undo(folder):
    check(manifest(folder/'modified.json'))
    for k in files:assert sha(folder/k)==source[k]
    for k in files:shutil.copyfile(folder/k,MOD/k)
    check(source)
if __name__=='__main__':
    name,cmd=sys.argv[1:]
    assert name.isalnum() and cmd in ['talk','battle','both','charge','undo']
    folder=WORK/('scene18-'+name)
    if cmd=='undo':undo(folder)
    else:edit(folder,cmd)
    print(name,cmd,'verified')
