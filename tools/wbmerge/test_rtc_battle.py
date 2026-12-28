"""Execute the actual four-file delta on top of an orders-live copy, including R01."""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import test_rtc as t
import order_battle as flags
from rtc_patch import SLOT_DIV, SLOT_TK, SLOT_TX, SLOT_TY, ORD_STAND
from wbfmt import load_names


class SurfaceVM(t.VM):
    def __init__(self, m):
        super().__init__(m)
        self.strings = {r.split()[0]:r.split()[1].replace('_', ' ')
                        for r in (Path(m.d)/'quick_strings.txt').read_text('utf8').splitlines()[-4:]}

    def text(self, q):
        return self.strings[q] if q in self.strings else super().text(q)

    def op(self, n, a, loc, params):
        if n == 'agent_is_active':
            return self.val(a[0],loc) in self.body
        if n == 'set_shader_param_float4':
            self.uniform = tuple(self.val(s,loc)/self.mult for s in a[1:])
            return True
        return super().op(n,a,loc,params)


class Battle(SurfaceVM):
    def __init__(self, m):
        super().__init__(m)
        self.files = {}
        self.g['deathcam_on'] = 0
        self.time = 1000
        self.exec(TR[0][1])
        self.live = True

    def val(self, a, loc):
        if a.startswith('fac_') and a in self.N['fac']:
            return self.N['fac'].index(a)
        if a.startswith('trp_') and a in self.N['trp']:
            return self.N['trp'].index(a)
        return super().val(a, loc)

    def op(self, n, a, loc, params):
        val = lambda i: self.val(a[i],loc)
        if n == 'game_in_multiplayer_mode':
            return self.multi
        if n == 'store_relation':
            self.put(a[0],self.rel,loc)
        elif n == 'store_faction_of_troop':
            self.put(a[0],self.member,loc)
        elif n == 'call_script' and a[0]=='agent_troop_get_banner_mesh':
            self.regs[0] = 585
        elif n == 'cur_agent_set_banner_tableau_material':
            self.rendered = (val(0),val(1))
        else:
            return super().op(n,a,loc,params)
        return True


TR = [(a,b) for _,a,b in t.R.TRIGGERS]
KEEP = next(tr for tr in TR if 'call_script rtc_line_join' in tr[1])


def flag_tests(m):
    v = Battle(m)
    v.body[28] = t.Pos()
    ops = m.sym(m.scripts()[flags.HOOK][2])
    rows = (Path(m.d)/'meshes.txt').read_bytes().splitlines()[1:]
    ids = [row.split()[0].decode() for row in rows if row.strip()]
    first = ids.index('mesh_ob_dragon_badge')
    assert ids[first:first+19] == ['mesh_ob_'+key+'_badge' for key in flags.ORDERS]
    def case(idx,expected,rel=80,member=False,party='p_main_party',team=1,
             trp=23,multi=False,quick=False,active=True,human=True,alive=True):
        v.g['g_is_quick_battle'] = int(quick)
        v.rel, v.multi = rel, multi
        v.member = idx if member else 0
        v.tslot[0,162] = v.N['trp'].index('trp_dragon_knight') if member else 0
        v.tslot[0,985],v.tslot[0,986] = idx,156
        v.apty[28],v.teams[28] = party,team
        v.dead = set() if alive else {28}
        v.nonhuman = set() if human else {28}
        v.rendered = None
        before = v.tslot.copy()
        tab = 'tab_game_troop_label_banner'
        v.exec(ops,[tab,28 if active else -1,trp])
        assert v.rendered==(tab,expected), (idx,expected,v.rendered)
        assert v.regs[0]==585 and v.tslot==before

    start = v.N['fac'].index('fac_dragon_knights')
    for i in range(19):
        key = i+start
        case(key,first+i)
        case(key,first+i,79,True)
        case(key,585,79)
    for a in [0,-1,start-1,start+19]:
        case(a,585)
    for kw in [dict(team=2), dict(party=-1),dict(party=534),dict(trp=0),dict(multi=True),
               dict(trp=v.N['trp'].index(t.R.DECOY_TRP)),dict(quick=True),dict(active=False),
               dict(human=False),dict(alive=False)]:
        case(start,585,**kw)
    print('F 19 orders, relation 79/80, member, fallback, protected groups OK')


def hud_tests(m):
    _,cam = t.prsnt_ops(m,m.d,t.R.CAM)
    run = cam[-61.]
    gate=run.index('or:gt 354 :l60')
    for dep,cutoff in [(2,544),(3,573)]:
        v=Battle(m)
        v.g['rtc_dep']=dep
        for y in [cutoff-1,cutoff]:
            v.exec(['assign :l60 500',f'assign :l61 {y}','assign reg0 0','try_begin']+
                   run[gate-5:gate+3]+['assign reg0 1','end_try'])
            assert bool(v.regs[0])==(y<cutoff)
    for start in ['click','enter','direct']:
        for legend in [0,1]:
            v = Battle(m)
            v.files={t.R.Q['cfg']:{'legend':legend, 'lines':1, 'tint':1}}
            v.g.update(rtc_dep=0 if start=='direct' else 2,rtc_cam=1)
            v.prsnt={t.R.CAM}
            def pos(slot,idx=0):
                return v.ovl[v.aslot[v.player,slot]+idx]['pos']
            def verify(dy):
                for i,x in enumerate([398,514]):
                    assert pos(6853+i)==(x,606+dy)
                    assert pos(6853+i,1)==(x+55,613+dy)
                if legend:
                    assert pos(6835)==(394,588+dy) and pos(6835,1)==(394,569+dy)
                    for j in range(40):
                        assert pos(6835,j+2)==(498+round(j*5.5),564+dy)
            v.exec(cam[-60.])
            if start!='direct':
                verify(0)
                go=v.g['rtc_ui_go']
                if start=='click':
                    v.g['rtc_ldn']=1
                    v.tp=[go]
                    v.exec(cam[-62.])
                    assert not v.g['rtc_ldn']
                else:
                    v.clicked={v.gkey(93)}
                    t.frames(v,run,2)
                assert v.g['rtc_dep']==3 and not v.ovl[go]['display'] and not v.ovl[go+1]['display']
            verify(29)
            for _ in range(10):
                v.g['rtc_cam']=1
                v.exec(cam[-60.])
                verify(29)
            v.g.update(rtc_pitch=-7000,rtc_pz=10000,rtc_mark=1,rtc_ag=v.player)
            v.listen={1}
            v.ray=((0.,0.,30.),(0.,0.,-1.))
            t.frames(v,run,6)
            for i in (1,0,1,0):
                v.tp=[v.aslot[v.player,6853+i]]
                v.exec(cam[-62.])
                t.frames(v,run,1)
                mode=v.aslot[v.player,6816]+2*v.aslot[v.player,6817]
                assert v.uniform[0]==mode
                if legend:
                    assert all(v.ovl[v.aslot[v.player,6835]+j]['display']==bool(mode & (2 if j else 1)) for j in range(42))
                v.run_script('rtc_zone_hit',456,615,3)
                assert v.regs[0]==int(legend and mode!=0),(start,legend,mode,v.regs[0])
            for x in (396,398,453,507,509,512,514,569,623,625):
                for y in (633,635,649,669,671):
                    v.mouse=(x,y)
                    v.down={224,42}
                    v.clicked={224}
                    t.frames(v,run,1)
                    assert not v.g['rtc_ldn'],(x,y)
                    v.mouse=(428,355)
                    t.frames(v,run,1)
                    v.down=set()
                    t.frames(v,run,1)
            for x,y in [(454,621),(569,621),(690,625),(511,650),(512,672),(453,632)]:
                v.mouse=(x,y)
                v.down=v.clicked={224}
                t.frames(v,run,1)
                assert v.g['rtc_ldn']==1,(x,y)
                v.g['rtc_ldn']=0
                v.down=set()
            for y,hit in [(650,1),(540,0)]:
                v.run_script('rtc_zone_hit',456,y,3)
                assert v.regs[0]==hit,(y,legend,v.regs[0])
    print('H deployment/start/direct, 42 legend elements, input and markers OK')


def soldier(v,a,d):
    v.body[a]=t.Pos()
    v.body[a].o=[float(a%40)*1.5,float(a//40)*2.5,0.]
    v.div[a]=v.cls[a]=d
    v.atrp[a]=50+a%25
    v.teams[a]=1
    v.aslot[a,SLOT_DIV]=d


def stand_tests(m):
    v=Battle(m)
    v.g.update(rtc_dep=3,rtc_cam=1,rtc_ag=v.player,rtc_on=1)
    v.listen={0,1,2}
    ids=list(range(20,654))
    for a in ids:
        soldier(v,a,0 if a<242 else 1 if a<427 else 2)
    for d in range(3):
        v.morder[1,d]=ORD_STAND
    original={a:tuple(v.body[a].o) for a in ids}
    def verify():
        for a in ids:
            assert v.aslot.get((a,SLOT_TK))==v.div[a]+1, a
            assert v.scripted[a]==(original[a],'attack',1)
            assert tuple(v.aslot[a,s] for s in [SLOT_TX,SLOT_TY])==tuple(round(100*k) for k in original[a][:2])
            assert v.aslot[a,SLOT_DIV]==v.div[a]
            assert v.morder[1,v.div[a]]==ORD_STAND
    v.run_script('rtc_line_watch',1)
    verify()
    for _ in range(3):
        v.run_script('rtc_un_merge',1,7)
        assert {v.div[a] for a in ids}=={0}
        verify()
        v.run_script('rtc_un_split',1,0,0,0,50,1)
        assert sum(v.div[a]==1 for a in ids)==317
        verify()
        v.run_script('rtc_line_watch',0)
        for a in ids[::6]:
            v.body[a].o[1]+=10
            v.scripted.pop(a)
        assert t.fire(v,KEEP)
        verify()
        for a in ids:
            v.body[a].o=list(original[a])
    soldier(v,800,1)
    soldier(v,801,1)
    v.routed.add(801)
    v.dead.add(20)
    v.scripted.pop(20)
    assert t.fire(v,KEEP)
    assert 800 in v.scripted and 801 not in v.scripted and 20 not in v.scripted
    v.morder[1,1]=t.R.ORD_CHARGE
    v.run_script('rtc_line_watch',0)
    assert 800 not in v.scripted and all(a not in v.scripted for a in ids if v.div[a]==1)
    assert all(a in v.scripted for a in ids if v.div[a]==0 and a!=20)
    v.listen={0}
    v.g.update(rtc_lgx=3800,rtc_lgy=7200,rtc_lgz=0)
    v.run_script('rtc_click',1,0)
    v.run_script('rtc_line_watch',0)
    assert not any(a in v.scripted for a in ids if v.div[a]==0)
    v.run_script('rtc_click',1,1)
    v.run_script('rtc_line_watch',0)
    assert all(a in v.scripted for a in ids if v.div[a]==0 and a!=20)
    print('R stop -> merge 634 -> split 317+317 x3, displacement, death, rout, reinforce, charge OK')


def line_tests(m):
    v=Battle(m)
    cases=0
    for n in (1,2,3,45,155,345,346,347):
        for decoy in (False,True):
            ids=list(range(20,20+n+int(decoy)))
            for rows in range(1,6):
                for sep in range(-1,4):
                    for yaw in range(0,360,45):
                        expected=t.layout([ids],0,0,yaw,[rows],[sep])
                        assert len({tuple(x) for x in expected.values()})==len(ids)
                        cases+=1
                        if (rows,sep,yaw) not in [(3,0,0),(2,0,45),(5,3,90),(1,-1,315)]:
                            continue
                        v.reset()
                        v.g.update(rtc_ag=v.player,rtc_dep=2,rtc_rw1=rows,rtc_sl1=sep,rtc_on=1,rtc_dec=ids[-1] if decoy else -1)
                        v.ground=lambda x,y: .14*x-.05*y
                        for a in ids:
                            soldier(v,a,1)
                        v.run_script('rtc_dep_place',1,2,yaw*100,0)
                        assert len(v.scripted)==len(ids)
                        assert max(math.dist(expected[a],v.scripted[a][0][:2]) for a in ids)<.03
                        for a in ids[::5]:
                            v.scripted.pop(a)
                            v.body[a].o[0]+=6.
                        v.run_script('rtc_dep_hold')
                        v.run_script('rtc_dep_end')
                        assert max(math.dist(expected[a],v.scripted[a][0][:2]) for a in ids)<.03
    print('L',cases,'geometry cases, 64 compiled deployments and handovers OK')


def regression_tests(m):
    _,cam=t.prsnt_ops(m,m.d,t.R.CAM)
    args=(m,cam,cam[-61.],TR)
    base=t.VM
    previous=len(t.FAIL)
    try:
        t.VM=SurfaceVM
        t.queue_tests(*args,stand=True)
        t.card_tests(*args,surface=True)
        t.kind_tests(*args,surface=True,stand=True)
        t.split_tests(*args,stand=True)
    finally:
        t.VM=base
    assert len(t.FAIL)==previous,t.FAIL[previous:]
    print('Q final queue, cards, kinds and reorganization OK')


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Do not use -O')
    if len(sys.argv) not in (2,3) or (len(sys.argv)==3 and (not sys.argv[2] or set(sys.argv[2])-set('FHRLQ'))):
        sys.exit('사용: test_rtc_battle.py <통합 후보 모듈> [FHRLQ]')
    src=sys.argv[1]
    m=t.H.Module(src,load_names(src))
    for part,fn in [('F',flag_tests),('H',hud_tests),('R',stand_tests),('L',line_tests),('Q',regression_tests)]:
        if part in (sys.argv[2] if len(sys.argv)>2 else 'FHRLQ'):
            fn(m)
