"""R05/R07 test-only Hanbal field encounter. Never force a result or save."""
from pathlib import Path
import sys
sys.path[:0]=[str(Path(__file__).resolve().parent),str(Path(__file__).resolve().parents[1])]
from finish19 import *
from world import G,P,ON,INTERVAL,camp_menu
from battle19 import parts,trigger,I
root=WORK/'r19/field'
directory=root/'engine/Modules'/TEST
def main():
    assert not sys.flags.optimize and directory.resolve()==directory
    files=['menus.txt','mission_templates.txt','quick_strings.txt']
    manifest=load(src/'manifest.json')
    for f in files:
        p=directory/f
        assert p.resolve()==p and p.stat().st_nlink==1 and sha(p)==manifest[f]==sha(src/f)
    m,mt,q=[(src/f).read_text('utf8').splitlines() for f in files]
    def msg(s):
        i=int(q[0]);q[0]=str(i+1)
        q.append('qstr_field19_'+str(i)+' {!}'+s.replace(' ','_'))
        return op(1106,TAG+i,0xff22ffee)
    j=next(i+1 for i,l in enumerate(m) if l.startswith('menu_camp_world '))
    opts=camp_menu.parse_opts(m[j])
    go=next(r[3] for r in opts if r[0]=='mno_tx_folio')
    go[:]=[op(4),test(990,0),put(990,1),setv(ON,1),setv(INTERVAL,1),call(1505),
           put(1,1),put(2,1),put(3,23),put(4,1),call(1557),read(L+45,101),
           op(32,L+45,0),op(132,L+45),op(1623,L+45,P,2),op(1640,L+45,0),op(1639,L+45,0),
           *[op(1543,T,k,it) for k,it in [(0,3982),(1,4002),(4,3720),(5,3869),(6,3902)]],
           op(2052),op(5),*go,op(3)]
    m[j]=' '+' '.join(camp_menu.opt_line(o) for o in opts)+' '
    # Observe the arguments actually sent by PoP and the donor, without replacing either.
    for i,loc,val,k in [(662,L,L+7,981),(704,L+3,70,982)]:
        ti,co,a=parts(mt[i])
        pos=a.index(op(1734,loc,val))+1
        a[pos:pos]=[op(4),op(1700,L+63),eq(loc,L+63),put(k,val),op(2370,L+62),put(k+2,L+62),op(3)]
        mt[i]=trigger(ti,co,a)
    _,_,tab=parts(mt[605])
    assert tab[2]==eq(G+448,1) and tab[12]==op(1907,0) and tab[17]==op(5)
    trial=[trigger([0,1.5,100000000],[],[op(1700,L),op(1747,L,I+3982)]),
           trigger([0,8,100000000],[],[op(1700,L),op(1747,L,I+4002)]),
           trigger([0,13,100000000],[],[op(1700,L),op(1774,L,I+3720)]),
           trigger([0,19,100000000],[],[op(1700,L),op(1779,L,I+3720)])]
    for sec in (3,6,7.2,9,12,15,21,30,60,120,180,240,300):
        a=[op(1700,L),op(30,L,0),op(1712,L),op(2067,REG+40,L),op(1726,REG+41,L,0),
           *[op(1804,REG+42+k,L,k+4) for k in range(3)],op(1714,REG+45,L),
           *[read(REG+46+k,981+k) for k in range(4)],setv(REG+50,-1),setv(REG+51,0),
           op(12,L+1),op(1702,L+1),op(1704,L+1),op(1718,L+2,L+1),op(33,L+2,3385,4695),
           inc(REG+51),eq(L+2,3589),op(1720,REG+50,L+1,1),op(3),
           msg(str(sec)+'s Walk {reg40} Hand {reg41} Armor {reg42} {reg43} {reg44} Mount {reg45}'),
           msg('PoP {reg46} at {reg48} TX {reg47} at {reg49} HP {reg50} live {reg51}')]
        trial.append(trigger([0,sec,100000000],[],a))
    trial.extend(trigger([0,i,100000000],[],[op(1700,L),op(1770,L+1,L),op(1790,L+1,9,2)]) for i in [11,35,65])
    # Only the game's own victory handler can arm the ordinary Tab exit branch.
    trial.append(trigger([1,3,100000000],[eq(G+448,1)],tab[:17]+[op(3)]))
    assert mt[582]=='123'
    mt[582]=str(123+len(trial))
    mt[706:706]=trial
    for f,r in zip(files,[m,mt,q]):write(directory/f,r)
    save(root/'probe.json',{f:sha(directory/f) for f in files})
    print('ready',mt[582])
if __name__=='__main__':main()
