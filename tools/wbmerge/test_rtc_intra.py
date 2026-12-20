"""Run the emitted a3 squad operations in the existing Warband VM."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import rtc_intra as I
from rtc_intra import K, R, U, S
import test_rtc_battle as B
t=B.t


class VM(B.Battle):
    def __init__(self,m):
        super().__init__(m)
        self.g.update(rtc_ag=self.player,rtc_on=1,rtc_cam=1,rtc_dec=-1,rtc_mkf=-1)
        self.strings.update({I.q(k):v for k,v in I.TEXT.items()})
        self.strings.update({k:v for k,v in
            (row.split(' ',1) for row in (Path(m.d)/'quick_strings.txt').read_text('utf8').splitlines()
             if row.startswith(('qstr_rtc_area','qstr_ri_')))})
        self.strings={k:v.replace('_',' ') for k,v in self.strings.items()}

    def op(self,n,a,loc,params):
        if n in ('dict_set_int','dict_get_int'):
            j=1 if n=='dict_set_int' else 2
            if a[j].startswith('qstr_ri_'):
                a=list(a)
                a[j]=self.text(a[j]).replace('{!}','')
        return super().op(n,a,loc,params)

    def slot(self,n):
        return self.aslot.get((self.player,n),0)

    def call(self,n,*p):
        self.run_script(n,*p)
        return self.regs[0]

    def refresh(self):
        self.g['rtc_mkf']=-1
        self.call('rtc_count',1)

    def rows(self,d=0):
        num=self.call('rtc_ri_rows',d)
        return {self.slot(I.BASE+i*I.STEP+I.ROW):self.slot(I.BASE+i*I.STEP+I.ROW+1) for i in range(num)}

    def men(self,n,d=0,trp=50,start=20,team=1):
        for i in range(start,start+n):
            B.soldier(self,i,d)
            self.teams[i]=team
            self.atrp[i]=trp
            self.body[i].o[0]=float(i-start)
        self.refresh()
        return self

    def pick(self,d,key,ctrl=0):
        self.call('rtc_kd_sel',1,d,key,ctrl)
        self.refresh()

    def split(self,key,n,d=0,to=0,m=25):
        self.pick(d,key)
        return self.call('rtc_ri_split',1,d,key,n,to,m)


def checks(mod):
    v=VM(mod).men(200)
    assert v.rows()=={50:200},v.rows()
    assert v.split(50,100)==100
    print('split',v.rows(),v.slot(I.LIMIT))
    assert v.rows()=={10050:100,20050:100}
    assert v.call('rtc_ri_selected')==1 and v.regs[2]==20050 and v.regs[3]==100, v.regs
    assert v.split(20050,50)==50
    assert v.rows()=={10050:100,20050:50,30050:50},v.rows()
    assert v.split(20050,25,to=1)==25
    assert v.split(10050,50,to=1)==50
    assert v.rows(1)=={40050:25,50050:50},v.rows(1)
    assert v.split(50050,25,d=1,to=2)==25
    for g in (10050,30050):assert v.split(g,25)==25
    assert [sum(v.rows(d).values()) for d in range(3)]==[125,50,25]
    assert all(v.aslot[a,R.SLOT_DIV]==v.div[a] for a in range(20,220))
    print('M05',v.rows(),v.rows(1),v.rows(2))
    v.pick(0,10050)
    v.pick(0,20050,1)
    v.call('rtc_ri_merge',1)
    assert v.rows()[10050]==50,v.rows()
    print('T09 merged',v.rows())


def camera(mod):
    _,cam=t.prsnt_ops(mod,mod.d,R.CAM)
    v=VM(mod)
    v.body={v.player:t.Pos()}
    v.g.update(rtc_dep=2,rtc_dx=0,rtc_dy=0,rtc_dr=50000,rtc_dyw0=0)
    v.exec(cam[-60.])
    if v.g['rtc_dec']>=0:
        a=v.g['rtc_dec']
        v.div[a]=8
        v.atrp[a]=R.DECOY_TRP
    v.men(20)
    v.morder={(1,k):R.ORD_STAND for k in range(9)}
    v.listen={1}
    v.mouse=(500,375)
    v.ray=((10.,20.,30.),(0.,0.,-1.))
    run=cam[-61.]
    def frame(n=3):
        t.frames(v,run,n)
    def click(x,y,ctrl=False):
        v.mouse=(x,y)
        v.down={R.K_LMB}|({29} if ctrl else set())
        v.clicked={R.K_LMB}
        frame(1)
        v.down=set()
        v.mouse=(500,375)
        frame()
    frame(12)
    click(U.KB_X+16,U.CARD_Y+10)
    def row(i,ctrl=False):
        pos=v.ovl[t.first_card(v)+U.CARD_OV*9+U.T_ROW+3*i]['pos']
        click(U.TIP_X+60,pos[1]+10,ctrl)
    row(0)
    click(844,375)
    assert v.slot(I.EDIT)==1,(v.msgs[-3:],v.slot(I.EDIT))
    assert v.ovl[v.slot(18012)+25]['text']=='1번 남음 10명 / 1번 새 조 10명'
    click(650,100)
    assert sorted(v.rows().values())==[10,10], (v.rows(),v.msgs[-3:])
    assert v.slot(U.S_TIP)==1
    frame(12)
    row(0,True)
    click(900,375)
    assert v.slot(I.EDIT)==2,(v.slot(I.EDIT),v.msgs[-3:],v.call('rtc_ri_selected'))
    click(650,100)
    assert v.rows()=={50:20},v.rows()
    row(0)
    click(844,375)
    click(430,100)
    assert v.slot(I.EDIT)==0 and v.rows()=={50:20}
    click(844,375)
    v.clicked={1}
    frame(1)
    assert v.slot(I.EDIT)==0 and v.rows()=={50:20}
    print('camera split, merge, cancel and Esc OK')

def config(mod):
    v=VM(mod)
    cfg=R.Q['cfg']
    v.files={cfg:{'untouched':90}}
    v.party=[(0,1),(50,200),(51,80)]
    v.heroes={0}
    v.ingame=True
    _,sc=t.prsnt_ops(mod,mod.d,R.SET)
    def load():
        v.ovl={};v.nov=0
        v.exec(sc[-60.])
    def event(ov,val=0):
        v.tp=(ov,val)
        v.exec(sc[-62.])
    def head():
        return v.tslot[v.N['trp'].index(R.DECOY_TRP),1505]
    def enter():
        v.g.update(rtc_ui_dr=4,rtc_fl=0)
        load()
        event(head())
        assert v.g['rtc_ui_dr']==6
        load()
    assert v.call('rtc_ri_floor')==1
    enter()
    event(head()+6,15)
    event(head()+3)
    event(head()+5)
    assert v.call('rtc_ri_floor')==25 and v.files[cfg]=={'untouched':90,'squadmin':25},v.files
    before=v.files[cfg].copy()
    enter()
    event(head()+6,1);event(head()+4)
    assert v.files[cfg]==before
    enter()
    event(head()+6,5)
    v.clicked={1};v.exec(sc[-61.]);v.clicked=set()
    assert v.files[cfg]==before and v.g['rtc_ui_dr']==4
    for val in [-1,0,9999,10000]:
        assert v.call('rtc_ri_save',val)==int(val==9999)
    assert v.call('rtc_ri_floor')==9999
    v.read_failure=True
    before=v.files[cfg].copy()
    assert v.call('rtc_ri_save',20)==0 and v.files[cfg]==before
    v.read_failure=False
    v.write_failure=True
    assert v.call('rtc_ri_save',20)==0 and v.files[cfg]==before
    v.write_failure=False
    assert v.call('rtc_ri_save',25)==1
    v.g.update(rtc_ui_dr=4,rtc_fl=8)
    load()
    event(v.g['rtc_ui_reset'])
    assert v.call('rtc_ri_floor')==1 and v.files[cfg]['untouched']==90,v.files
    assert v.files[cfg]['squadmin']==1
    for trp,d in [(50,0),(51,8)]:
        for n in (49,50):
            v=VM(mod)
            v.body={v.player:t.Pos()}
            v.exec(t.prsnt_ops(mod,mod.d,R.CAM)[1][-60.])
            v.men(n,d,trp)
            v.files={cfg:before.copy()}
            assert v.call('rtc_ri_save',25)==1
            v.pick(d,trp)
            v.call('rtc_un_click',1,30)
            assert v.slot(I.FLOOR)==25
            v.call('rtc_un_click',1,50)
            assert sorted(v.rows(d).values())==([25,25] if n==50 else [49]),v.rows(d)
    print('M01 M02 one global minimum, 2 troops / divisions 1 and 9 OK')


def scale(mod,size):
    v=VM(mod).men(size)
    for i in range(size-1):
        assert v.split(50 if not i else 10050,1,m=1)==1,i
        if i in (13,15,16,39,59,size-2):
            print('M07',i+2,'rows',flush=True)
    assert len(v.rows())==size and sum(v.rows().values())==size
    for k in range(size):
        v.call('rtc_kd_sel',1,0,50+(k+1)*I.UNIT,0)
        v.g.update(rtc_lgx=100*k,rtc_lgy=20000,rtc_lgz=0,rtc_lyw=0,rtc_dep=3)
        v.call('rtc_kd_click',1,1)
    assert len({v.aslot[i,K.SLOT_KG] for i in range(20,20+size)})==size
    assert sorted(v.aslot[i,R.SLOT_TX] for i in range(20,20+size))==list(range(0,100*size,100))
    if size>16:
        v.call('rtc_kd_ui',1,K.Z_UP,0)
        v.call('rtc_ri_rows',0)
        before=v.slot(U.S_LTOP)
        v.call('rtc_kd_ui',1,K.Z_DN,0)
        assert v.slot(U.S_LTOP)==before+3
        v.down={R.K_LSHIFT}
        for k in range(17):
            v.call('rtc_kd_sel',1,0,50+(k+1)*I.UNIT,0)
            v.g['rtc_lgy']=50000
            v.call('rtc_kd_click',1,1)
        assert all(v.slot(I.BASE+k*I.STEP+16)==2 for k in range(17))
    print('T11 M07',size,'separate targets OK')


def boundary(mod):
    for n,k,m,ok in [(2,1,1,1),(201,101,1,1),(1,1,1,0),(24,12,25,0),(25,12,25,0),
                     (49,25,25,0),(50,25,25,1),(51,26,25,1),(61,24,25,0),
                     (61,25,25,1),(61,36,25,1),(61,37,25,0)]:
        v=VM(mod).men(n)
        assert v.split(50,k,m=m)==ok*k,(n,k)
        if ok:assert sorted(v.rows().values())==sorted([k,n-k])
    print('T04 M03 boundaries OK')


def orders(mod):
    v=VM(mod).men(50)
    v.morder={(1,k):R.ORD_STAND for k in range(9)}
    v.g.update(rtc_dep=3,rtc_lgx=2000,rtc_lgy=3500,rtc_lgz=0,rtc_lyw=0)
    assert v.split(50,25)==25
    def members(key):
        return {i for i in v.body if v.aslot.get((i,I.ID))==key}
    a,b=members(10050),members(20050)
    assert len(a)==len(b)==25 and a.isdisjoint(b)
    def targets(ids):
        return {i:(v.aslot[i,R.SLOT_TX],v.aslot[i,R.SLOT_TY]) for i in ids}
    before=targets(a)
    v.call('rtc_kd_click',1,1)
    assert before==targets(a)
    assert sorted(y for x,y in targets(b).values())==[3250]*5+[3500]*20, targets(b)
    v.call('rtc_kd_tick')
    v.call('rtc_kd_key',1,1)
    assert before==targets(a)
    v.call('rtc_kd_key',1,0)
    assert before==targets(a)
    v.call('rtc_kd_free',1)
    assert members(10050)==a and members(20050)==b
    v.dead.add(min(b));v.refresh()
    assert v.rows()=={10050:25,20050:24},v.rows()
    v.men(2,start=100)
    assert v.rows()=={10050:27,20050:24},v.rows()
    v.call('rtc_un_reset',1);v.refresh()
    assert v.rows()=={50:51},v.rows()
    print('T07 T08 T10 M06 orders, casualty, reinforcements, reset OK')

def deployment(mod):
    v=VM(mod).men(200)
    v.g.update(rtc_dep=2,rtc_dr=50000,rtc_dyw0=0,rtc_lgz=0,rtc_lyw=0,rtc_lgy=1000,
               rtc_dx=0,rtc_dy=0,rtc_lgx=3000)
    v.pick(0,50)
    v.call('rtc_kd_click',1,1)
    first={i:tuple(v.body[i].o) for i in range(20,220)}
    assert v.split(50,100)==100
    v.call('rtc_dep_hold')
    assert all(tuple(v.body[i].o)==first[i] for i in first)
    def target(k):
        sx,sy=(R.DEP_X,R.DEP_Y) if v.g['rtc_dep']==2 else (R.SLOT_TX,R.SLOT_TY)
        return {i:(v.aslot[i,sx],v.aslot[i,sy]) for i in first if v.aslot[i,I.ID]==k}
    a=target(10050)
    v.g.update(rtc_lgx=6000,rtc_lyw=9000)
    v.call('rtc_kd_click',1,1)
    v.call('rtc_kd_form',1,R.ORD_ROW1+2)
    b=target(20050)
    assert a==target(10050) and len(b)==len(a)==100 and set(a).isdisjoint(b)
    v.pick(0,10050)
    v.g.update(rtc_lgx=-6000,rtc_lyw=0)
    v.call('rtc_kd_click',1,1)
    a=target(10050)
    assert b==target(20050) and max(x for x,y in a.values())<0<min(x for x,y in b.values()),(b==target(20050),min(a.values()),max(a.values()),min(b.values()),max(b.values()),v.msgs[-3:])
    v.g['rtc_lgx']=60000
    v.call('rtc_kd_click',1,1)
    assert a==target(10050)
    v.call('rtc_dep_end')
    assert a==target(10050) and b==target(20050)
    v.call('rtc_kd_tick')
    assert a==target(10050) and b==target(20050)
    print('T03 T06 100+100 deployment, range, direction, handover OK')


def scenarios(mod):
    v=VM(mod)
    v.body={v.player:t.Pos()}
    v.exec(t.prsnt_ops(mod,mod.d,R.CAM)[1][-60.])
    v.men(10)
    v.men(2,0,51,50)
    v.men(1,0,52,60)
    v.heroes={52}
    v.routed.add(20)
    v.aslot[21,S.SLOT_BELFRY]=1
    v.g[S.BELFRY]=1
    v.g['rtc_dec']=22
    v.men(1,0,50,70,2)
    for d in range(1,9):v.men(1,d,50,80+d)
    v.pick(0,50)
    press=lambda z:v.call('rtc_un_click',1,z)
    press(30)
    assert v.slot(I.EDIT)==1 and v.slot(I.SNAP)==7,v.slot(I.SNAP)
    press(49)
    assert v.rows()[50]==8 and v.slot(I.EDIT)==0, v.rows()
    press(30);v.dead.add(29);press(50)
    assert v.slot(I.EDIT)==0 and not v.slot(S.S_ANY)
    press(30);press(50)
    assert v.rows()[10050]==3 and v.rows()[20050]==3,v.rows()
    assert not any(v.aslot.get((i,I.ID),0)>=I.UNIT for i in (20,21,22,29,50,60,70))
    v.pick(0,10050);v.pick(0,20050,1)
    press(30)
    assert v.slot(I.EDIT)==0
    press(31);press(49)
    assert len(v.rows())==4,v.rows()
    v.pick(0,10050)
    press(30);press(43);press(50)
    assert sorted(v.rows(1).values())==[1,2],v.rows(1)
    v.call('rtc_un_fix')
    v.call('rtc_un_reset',1)
    v.refresh()
    assert len(v.rows(1))==1
    print('T02 T04 T05 T09 T13 exclusions, full cards, stale count and cancel OK')


def queue(mod):
    v=VM(mod).men(10)
    v.morder={(1,k):R.ORD_STAND for k in range(9)}
    v.g.update(rtc_dep=3,rtc_lgx=20000,rtc_lgy=3500,rtc_lgz=0,rtc_lyw=0)
    assert v.split(50,5,m=1)==5
    v.call('rtc_kd_click',1,1)
    v.down={R.K_LSHIFT}
    for i in range(9):
        v.g['rtc_lgx']+=1500
        v.call('rtc_kd_click',1,1)
    assert v.slot(I.BASE+I.STEP+16)==9,v.slot(I.BASE+I.STEP+16)
    assert v.slot(I.BASE+16)==0
    v.down=set()
    v.pick(0,10050)
    v.call('rtc_kd_click',1,1)
    assert v.slot(I.BASE+I.STEP+16)==9
    v.pick(0,20050)
    v.call('rtc_kd_key',1,1)
    assert v.slot(I.BASE+I.STEP+16)==0 and v.slot(I.BASE+16)==1
    print('T07 independent shift queues and stop OK')

def legacy(mod):
    _,cam=t.prsnt_ops(mod,mod.d,R.CAM)
    class Legacy(B.SurfaceVM):
        def __init__(self,m):
            super().__init__(m)
            self.strings.update({k:v.replace('_',' ') for k,v in
                (row.split(' ',1) for row in (Path(m.d)/'quick_strings.txt').read_text('utf8').splitlines()
                 if row.startswith(('qstr_rtc_area','qstr_ri_')))})
    old=t.VM
    t.VM=Legacy
    try:
        for fn,opts in [(t.split_tests,{'stand':True}),(t.card_tests,{'surface':True}),(t.queue_tests,{'stand':True})]:
            fn(mod,cam,cam[-61.],B.TR,**opts)
        assert not t.FAIL,t.FAIL[:8]
    finally:
        t.VM=old


def mixed(mod):
    v=VM(mod).men(20)
    assert v.split(50,10,m=1)==10 and v.slot(S.S_ANY)==1
    v.call('rtc_un_reset',1)
    v.refresh()
    assert v.rows()=={50:20} and not v.slot(S.S_ANY),v.rows()
    assert not any(v.aslot.get((i,I.ID)) for i in range(20,40))
    v=VM(mod).men(100,8).men(4,0,51,130)
    for d in range(8):
        assert v.split(50 if d==0 else 10050,10,8,d,m=5)==10,d
    assert [sum(v.rows(d).values()) for d in range(9)]==[14]+[10]*7+[20]
    assert v.split(20050,5,m=5)==5
    assert v.split(51,2,m=1)==2
    v.pick(0,20050)
    v.pick(0,10051,1)
    assert v.call('rtc_ri_selected')==-1
    before=v.rows()
    v.call('rtc_ri_merge',1)
    assert v.rows()==before
    v.pick(0,100050)
    v.pick(0,20050,1)
    v.call('rtc_ri_merge',1)
    assert v.rows()[50]==10 and sum(v.rows().values())==14,v.rows()
    assert v.split(50,5,m=5)==5
    v.call('rtc_un_reset',1)
    v.refresh()
    assert v.rows(8)=={50:100} and v.rows(0)=={51:4}
    assert not any(v.rows(d) for d in range(1,8))
    assert not v.slot(S.S_ANY)
    print('M08 T13 local reset, nine divisions, mixed selection, merge, re-split and reset OK')


def halve(mod):
    v=VM(mod)
    v.body={v.player:t.Pos()}
    v.exec(t.prsnt_ops(mod,mod.d,R.CAM)[1][-60.])
    v.men(200)
    rounds=0
    while True:
        todo=[(key,n) for key,n in v.rows().items() if n>1]
        if not todo:break
        for key,n in todo:
            k=(n+1)//2
            assert v.split(key,k,m=1)==k,(key,k)
        rounds+=1
        assert sum(v.rows().values())==200
        print('halving',rounds,len(v.rows()),flush=True)
    assert len(v.rows())==200 and v.slot(S.S_NR)==0
    v.call('rtc_tip',0)
    assert v.slot(U.S_LTOP)==186 and v.slot(U.S_LN)==14
    def visible():
        return [v.slot(U.S_LR+i) for i in range(14)]
    keys=list(v.rows())
    assert visible()==keys[-14:],visible()
    v.call('rtc_kd_ui',1,K.Z_UP,0)
    v.call('rtc_tip',0)
    assert visible()==keys[-17:-3]
    v.call('rtc_kd_ui',1,K.Z_R+13,0)
    assert v.call('rtc_ri_selected')==1 and v.regs[2]==keys[-4]
    print('M07 T12 half to 200, last 14, wheel and last visible selection OK')


def full(mod):
    v=VM(mod).men(200)
    for d in range(1,9):v.men(1,d,55,d+300)
    assert v.split(50,100)==100
    for key in (10050,20050):
        assert v.split(key,50)==50
    for key in list(v.rows()):
        assert v.split(key,25)==25
    assert list(v.rows().values())==[25]*8
    for i,key in enumerate(v.rows()):v.pick(0,key,int(i!=0))
    v.call('rtc_ri_merge',1)
    assert v.rows()=={50:200},v.rows()
    assert all(v.rows(i)=={55:1} for i in range(1,9))
    print('M04 all cards in use, eight squads and merge OK')

if __name__=='__main__':
    assert __debug__
    if len(sys.argv)<2:sys.exit('사용: test_rtc_intra.py <격리 후보 모듈>')
    for arg in sys.argv[2:]:
        if arg not in 'ui core cfg bound orders deploy scenes queue legacy full scale mixed halve'.split() and not arg.isdecimal():
            sys.exit('unknown test: '+arg)
    src=sys.argv[1]
    mod=t.H.Module(src,B.load_names(src))
    if len(sys.argv)==2 or 'ui' in sys.argv:camera(mod)
    if len(sys.argv)==2 or 'core' in sys.argv:checks(mod)
    for tag,fn in [('cfg',config),('bound',boundary),('orders',orders),('deploy',deployment),('scenes',scenarios),('queue',queue)]:
        if len(sys.argv)==2 or tag in sys.argv:fn(mod)
    if 'legacy' in sys.argv:legacy(mod)
    if 'mixed' in sys.argv or len(sys.argv)==2:mixed(mod)
    if 'halve' in sys.argv:halve(mod)
    if 'full' in sys.argv or len(sys.argv)==2:full(mod)
    if 'scale' in sys.argv:scale(mod,int(sys.argv[-1]))
