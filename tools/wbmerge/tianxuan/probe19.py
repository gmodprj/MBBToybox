"""Temporary instrumentation. Only write the disposable runtime after candidate checks."""
from candidate19 import *
from world import S,ON,INTERVAL,camp_menu
from battle19 import trigger,put,take,TAG
def prepare(src):
    mod=RUN/'engine/Modules'/TEST
    assert mod.resolve()==mod and src.resolve()==src and src.is_relative_to(WORK)
    manifest=read(src/'manifest.json')
    files=['menus.txt','mission_templates.txt','quick_strings.txt']
    for k in files:
        assert sha(mod/k)==manifest[k] and (mod/k).stat().st_nlink==1
    m,mt,q=[rows(mod,k) for k in files]
    def msg(s):
        i=int(q[0]);q[0]=str(i+1)
        q.append('qstr_probe19_'+str(i)+' {!}'+s.replace(' ','_'))
        return op(1106,TAG+i,0xff22ffee)
    def menu(n):return next(i+1 for i,x in enumerate(m) if x.startswith('menu_'+n+' '))
    opts=camp_menu.parse_opts(m[menu('camp_world')])
    go=next(r[3] for r in opts if r[0]=='mno_tx_folio')
    inn=next(r[3] for r in camp_menu.parse_opts(m[menu('town')]) if r[0]=='mno_town_tavern')
    assert inn[-3]==op(1,S+1558,G+271,L+2)
    go[:]=[take(L+46,600),op(4),op(NEG|30,L+46,2),op(2105,L+46,1),put(600,L+46),
           setv(G+271,22),put(20,6),*inn,op(5),setv(ON,1),setv(INTERVAL,1),op(1,S+1505),
           put(1,1),put(2,1),put(3,23),put(4,1),op(1,S+1557),take(L+45,101),
           op(32,L+45,0),op(132,L+45),op(1623,L+45,9<<56,2),op(1640,L+45,0),op(1639,L+45,0),op(2052),op(3)]
    m[menu('camp_world')]=' '+' '.join(camp_menu.opt_line(o) for o in opts)+' '
    report=[op(1700,L),op(2067,REG+40,L),setv(REG+41,0),setv(REG+42,-1),
            op(12,L+1),op(1702,L+1),op(1704,L+1),op(1718,L+2,L+1),op(33,L+2,3385,4695),
            op(2105,REG+41,1),eq(L+2,3589),op(1720,REG+42,L+1,1),op(3),take(REG+43,200)]
    battle=[trigger([0,i,100000000],[],[*report,msg(str(i)+'s speed {reg40} active {reg41} boss {reg42} gate {reg43}')]) for i in [3,6,7.2,9,15,30,60,90,120,180,240]]
    battle.extend(trigger([0,i,100000000],[],[op(1700,L),op(1770,L+1,L),op(1790,L+1,9,2)]) for i in [11,35,65])
    assert mt[51]=='18' and mt[582]=='123'
    mt[582]=str(123+len(battle))
    mt[706:706]=battle
    talk=[take(L,40),op(12,L+1),op(1704,L+1),op(1718,L+2,L+1),eq(L+2,L),
          setv(REG+40,L),op(520,REG+42,SEEN,L),op(520,REG+43,SEEN,0),op(1804,REG+44,L+1,5),
          op(1541,REG+45,L,5),msg('NPC {reg40} met {reg42} zero {reg43} body {reg44} troop {reg45}'),op(1920,L),op(3)]
    mt[51]='20'
    mt[70:70]=[trigger([0,1,100000000],[],talk),trigger([0,15,100000000],[],[op(1907,0)])]
    for k,r in zip(files,[m,mt,q]):replace(mod,k,r)
    save(RUN/'probe19.json',{k:sha(mod/k) for k in files})
    print('trial ready')
