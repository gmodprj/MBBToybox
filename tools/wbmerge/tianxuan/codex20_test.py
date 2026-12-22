"""Interpret the 2A click trigger and verify the two generated outputs. No profile or game writes."""
from pathlib import Path
import sys
sys.path[:0]=[str(Path(__file__).resolve().parent),str(Path(__file__).resolve().parents[1])]
from codex20 import *
from folio import STORE
assert not sys.flags.optimize
ime=sys.argv[1:]==['--ime21']
dest=RUN/('ime21/a' if ime else 'ui20c')
other=RUN/('ime21/b' if ime else 'ui20d')
assert sorted(OPTIONS)==list(range(50))
assert list(reversed(OPTIONS))[:len(PRIORITY)]==PRIORITY
def diff(k):
    assert sha(dest/k)==sha(other/k)==read(dest/'manifest.json')[k]==read(other/'manifest.json')[k]
    old,new=rows(SRC,k),rows(dest,k)
    if k=='quick_strings.txt':
        assert old[1:]==new[1:len(old)] and len(new)==int(new[0])+1
        assert not any('qstr_trial_20' in v for v in new)
        return
    assert len(old)==len(new)
    changed=[i for i,(x,y) in enumerate(zip(old,new)) if x!=y]
    if k=='scripts.txt':
        assert changed==[i+1 for i,x in enumerate(old) if x.startswith('tx_sheet_')]
    else:
        j=old.index('prsnt_tx_folio 0 243 3')
        expected=[j+1,j+3]
        if ime:expected.append(old.index('prsnt_uis_main 0 243 4')+3)
        assert changed==sorted(expected)
for k in FILES:diff(k)
p=rows(dest,'presentations.txt')
a=modify(p,p.index('prsnt_tx_folio 0 243 3')+3,True)
load_ops=modify(p,p.index('prsnt_tx_folio 0 243 3')+1,True)
assert [(a[1],a[2]) for n,a in load_ops if n==500 and MAP<=a[1]<MAP+50]==list(enumerate(OPTIONS,MAP))
def event(button,page,total=218,pick=-1):
 st={k:100+k for k in [FIRST,PREV,NEXT,END,RESET,GO,QUERY,BACK,PICK,*range(20,25),*range(ROW,ROW+12)]}
 st.update({MAP+n:i for n,i in enumerate(OPTIONS)})
 st.update({PAGE:page,LAST:total,GROUP:8,TAB:0,SEL:3})
 env={}
 effects=[]
 active=True
 for n,args in a:
  v=[env.get(x,x) for x in args]
  if n==4:continue
  if n in (5,3):
   if active:break
   active=True
   continue
  if not active:continue
  if n==2071:env[args[0]]=button+100
  elif n==2072:env[args[0]]=pick
  elif n==520:
   assert args[1]==STORE
   env[args[0]]=st[v[2]]
  elif n==500:
   assert v[0]==STORE and v[1] in [PAGE,SEL,GROUP,TAB]
   st[v[1]]=v[2]
  elif n==31:active=v[0]==v[1]
  elif n==30:active=v[0]>=v[1]
  elif n==NEG|30:active=v[0]<v[1]
  elif n==32:active=v[0]>v[1]
  elif n==33:active=v[1]<=v[0]<v[2]
  elif n==2105:env[args[0]]+=v[1]
  elif n==2106:env[args[0]]-=v[1]
  elif n in [1,900,902,2319,4217,4229]:effects.append((n,*v))
  else:raise ValueError(n)
 return st,effects
for i in range(218):
 for key,expected in [(PREV,max(i-1,0)),(NEXT,min(i+1,217)),(FIRST,0),(END,217)]:
  got,fx=event(key,i)
  assert got[PAGE]==expected
  if expected!=i:assert got[SEL]==0 and fx[0][0]==900
 for j in range(min(12,2610-i*12)):
  got,fx=event(ROW+j,i)
  assert got[SEL]==j and got[PAGE]==i and fx[0][0]==900
for i in range(50):
 got,fx=event(PICK,28,pick=OPTIONS.index(i))
 assert got[PAGE]==got[SEL]==0 and got[GROUP]==i and [r[0] for r in fx]==[1,900]
for i in range(5):
 got,fx=event(20+i,112)
 assert got[PAGE]==got[SEL]==0 and got[TAB]==i
for k in [GO,QUERY,RESET]:
 got,fx=event(k,50)
 if ime and k==QUERY:
  assert (got[PAGE],got[SEL],fx)==(50,3,[])
  continue
 if ime and k==GO:
  assert fx[:2]==[(4229,1,QUERY+100),(4217,57,1)] and len(fx)==3
 assert got[PAGE]==got[SEL]==0 and fx[-1][0]==900
assert event(BACK,0)[1]==[(902,0)]
print('2610 rows, 872 page transitions, 50 factions, 5 tabs, search and exit OK')
