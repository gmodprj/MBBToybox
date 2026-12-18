"""Run the final controls, boundary and mission cleanup checks on a local package."""
from pathlib import Path
import csv
import hashlib
import re
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import rtc_surface
import test_rtc as t

if not __debug__:
    raise RuntimeError("Run without -O")


def sha(data):
    return hashlib.sha256(data).hexdigest()


def check(path):
    return sha(path.read_bytes())


from collections import Counter

base, c = map(Path, sys.argv[1:])
assert check(c/'manifest.csv') == rtc_surface.MANIFEST
R = t.R
manifest={r['file']:r['hash'] for r in csv.DictReader((c/'manifest.csv').open(encoding='utf-8-sig'))}
assert manifest=={f.relative_to(c).as_posix():check(f) for f in c.rglob('*') if f.is_file() and f.name!="manifest.csv"}
print("archived 8 verified")
# load_names on baseline + verified sole qstr appended in the candidate.
names=t.load_names(str(base))
assert (c/'quick_strings.txt').read_bytes().splitlines()[1:-5]==(base/'quick_strings.txt').read_bytes().splitlines()[1:]
assert (c/'quick_strings.txt').read_bytes().splitlines()[-5]==b'qstr_rtc_probe rtcGroundProbe'
names['qstr'].extend(row.split()[0].decode() for row in (c/'quick_strings.txt').read_bytes().splitlines()[-5:])
original=t.VM.text
lookup={r.split()[0]:r.split()[1].replace('_',' ') for r in (c/'quick_strings.txt').read_text(encoding='utf8').splitlines()[-4:]}
t.VM.text=lambda v,q:lookup[q] if q in lookup else original(v,q)
m=t.H.Module(str(base),names)
_,cam=t.prsnt_ops(m,str(c),R.CAM)
run=cam[-61.]
trig=[(a,b) for _,a,b in R.TRIGGERS]
zero='set_shader_param_float4 qstr_rtc_probe 0 0 0 0'
lock=[zero,'try_begin','get_player_agent_no :l99','ge :l99 0','agent_is_active :l99','agent_slot_eq :l99 6830 1','agent_set_slot :l99 6830 2','end_try']
assert cam[-60.].count(zero)==1 and run.count(zero)==3

a,b=[(folder/'mission_templates.txt').read_bytes().splitlines() for folder in [base,c]]
assert len(a)==len(b)
stats=Counter()
for i,(before,after) in enumerate(zip(a,b)):
 if before.startswith(b'mst_'):ms=before.split()[0].decode()
 if before==after:continue
 assert ms in R.TARGETS
 old,new=[r.decode().split() for r in [before,after]]
 cond,k=t.parse_block(old,3)
 assert new[:k]==old[:k]
 ops,n=t.parse_block(old,k);changes,end=t.parse_block(new,k)
 assert end==len(new) and n==len(old)
 sy=m.sym(ops);sy2=m.sym(changes)
 j=0
 for op,label in zip(ops,sy):
  if op[0]==1907:
   assert sy2[j:j+len(lock)]==lock
   stats['exit']+=1;j+=len(lock)
  elif label=='call_script rtc_cam_off' or label=='call_script rtc_cfg_load':
   assert sy2[j]==zero
   stats[label]+=1;j+=1
  assert op==changes[j],(ms,i,j)
  j+=1
 assert j==len(changes)
 stats['changed_rows']+=1
assert sorted(stats.values())==[9,9,37,42],stats
print('All prior instructions retained, added guards:',stats)
op=t.VM.op
def op2402(self,n,a,loc,params):
 if n=='agent_is_active':return self.val(a[0],loc) in self.body
 if n=='set_shader_param_float4':
  self.uniform=tuple(self.val(x,loc)/self.mult for x in a[1:])
  return True
 return op(self,n,a,loc,params)
t.VM.op=op2402
def new(h=10000,ground=12.37,**opts):
 v=t.fresh(m,trig)
 import rtc_options as O
 v.files={R.Q['cfg']:{O.key(k):val for k,val in opts.items()}}
 v.ground=lambda x,y:ground
 v.exec(cam[-60.0]);assert v.uniform==(0,0,0,0)
 def prepare():
  v.g.update(rtc_pitch=-7000,rtc_yaw=0,rtc_px=0,rtc_py=0,rtc_pz=h+round(ground*100),rtc_mark=1,rtc_dep=3,rtc_ag=v.player)
  v.body[20]=t.Pos();v.body[20].o=[0.,h/300.,ground]
  v.div[20]=1;v.teams[20]=1;v.mouse=(500,375)
  t.frames(v,run,6)
 v.prepare=prepare;prepare()
 return v


def switch(v,i):
 v.tp=[v.aslot[v.player,6853+i]]
 v.exec(cam[-62.])
 t.frames(v,run,1)
def checkstate(v,mode,step=10,opacity=.3):
 assert v.uniform==((mode,12.37,step,opacity) if mode else (0,0,0,0)),(mode,v.uniform)
 ov=v.aslot[v.player,6835]
 for j in range(42):
  assert v.ovl[ov+j]['display']==bool(mode&(2 if j else 1)),(mode,j)
# Execute the actual compiled visibility guard at both edges and in the legend.
gate=run.index('or:gt 354 :l60')
for x,y,visible in [(480,585,False),(354,544,False),(780,604,False),(515,543,True),(353,560,True),(781,566,True)]:
 v=t.fresh(m,trig)
 v.exec(['assign :l60 '+str(x),'assign :l61 '+str(y),'assign reg0 0','try_begin']+run[gate:gate+3]+['assign reg0 1','end_try'])
 assert bool(v.regs[0])==visible,(x,y)
print('legend overlap filter OK')
for start in range(4):
 v=new(lines=start&1,tint=start>>1)
 mode=start
 checkstate(v,mode)
 for i in (0,1,0,1):
  v.mouse=(453+i*116,626);v.down={224,42};v.clicked={224}
  t.frames(v,run,1)
  assert v.g['rtc_ldn']==0
  v.mouse=(400,350);t.frames(v,run,1);v.down=set();t.frames(v,run,1)
  assert v.g['rtc_ldn']==0
  switch(v,i);mode^=1<<i;checkstate(v,mode)
 print(start,'4 combinations + drag ok')
def flip(v,expected):
 for i in range(10):
  assert v.uniform==expected,(i,v.uniform,expected)
  v.clicked={R.K_F10};t.frames(v,run,1)
  assert v.uniform==(0,0,0,0) and v.duration==0
  assert t.fire(v,trig[3])
  v.clicked={R.K_F10}
  assert t.fire(v,trig[1]);v.clicked=set()
  v.exec(cam[-60.]); v.prepare()
 assert v.uniform==expected
 v.g['rtc_fell']=1;assert t.fire(v,trig[5]);t.frames(v,run,1)
 assert v.uniform==(0,0,0,0) and v.duration==0
 print("10 close/reentry, death exit OK",expected)


v=new()
switch(v,0);switch(v,1)
flip(v,(3,12.37,10,.3))
for level in (10,80,100,140,150):
 for delta in (-1,0,1):
  v=new(level*100+delta,land_m=level,lines=1,tint=1,step=5,opacity=50)
  checkstate(v,3 if delta>=0 else 0,5,.5)
  v.exec(lock);t.frames(v,run,65)
  checkstate(v,0)
print("15 thresholds and delayed exits OK")
v=new(step=20,opacity=10,tint=1)
checkstate(v,2,20,.1)
v=t.fresh(m,trig)
v.g.update(rtc_dep=2)
v.exec(cam[-60.])
go=v.g['rtc_ui_go']
assert go>=0 and v.ovl[go]['kind']=='create_image_button_overlay' and v.ovl[go+1]['kind']=='create_text_overlay'
assert v.ovl[go]['pos']==(630,606)
for btn in [go,v.aslot[v.player,6853],v.aslot[v.player,6854]]:
 assert v.ovl[btn]['pos'][1]==606 and v.ovl[btn]['overlay_set_size'][1]==1750 and v.ovl[btn+1]['pos'][1]==613
assert v.ovl[v.aslot[v.player,6853]]['pos']==(398,606)
assert v.ovl[v.aslot[v.player,6854]]['pos']==(514,606)
assert v.ovl[v.aslot[v.player,6835]]['pos'][0]==394
for x in [398,440,500,507,514,558,600,623]:
 q=new();q.g['rtc_dep']=2;q.mouse=(x,621);q.down={224};q.clicked={224}
 t.frames(q,run,1)
 assert q.g['rtc_dep']==2 and not q.g['rtc_ldn'],x
print('deployment: old GO area protected, labels and alerts separated')
v.prsnt={R.CAM};v.tp=[go];v.exec(cam[-62.])
t.frames(v,run,1)
assert v.g['rtc_dep']!=2 and not v.ovl[go]['display'] and not v.ovl[go+1]['display']
print('GO click and hide OK')
v=t.fresh(m,trig);v.g.update(rtc_dep=2);v.prsnt={R.CAM};v.exec(cam[-60.])
go=v.g['rtc_ui_go'];v.clicked={v.gkey(93)};t.frames(v,run,2)
assert v.g['rtc_dep']==3 and not v.ovl[go]['display'] and not v.ovl[go+1]['display']
print('GO Enter and hide OK')
v=new()
v.g.update(rtc_dep=3,rtc_cam=1,rtc_mini=1,g_battle_map_width=200,g_battle_map_height=170)
v.live=True
v.listen={1}
v.calls=[];v.orders=[]
v.aslot[v.player,R.QB+R.QW]=1
for x,y in [(398,606),(453,622),(507,640),(514,606),(569,622),(623,640),(915,625)]:
 v.mouse=(x,y)
 v.ray=((55.,40.,30.),(0.,0.,-1.))
 v.clicked={R.K_LMB};v.down={R.K_LMB,R.K_LSHIFT};t.frames(v,run,1)
 v.mouse=(440,333);t.frames(v,run,1);v.down=set();t.frames(v,run,1)
 assert not v.g['rtc_ldn'] and not v.orders and not any('rtc_click' in str(q) for q in v.calls)
 assert v.aslot[v.player,R.QB+R.QW]==1
print('shield: both buttons + minimap, Shift queue OK')
t.queue_tests(m,cam,run,trig)
assert not t.FAIL,t.FAIL
print('PASS')
