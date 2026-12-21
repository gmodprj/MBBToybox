"""P5 T02/08/09/15/16. Check regenerated files and interpret only the new input handlers."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from world import DFES, DATA, DAYS, COUNT, HOURS, L, NEG, modify, put, op, check
from protect import WORK, inventory, read
from probe import lines
from catalog import emit
from pf_settings import font_ok


def compare():
    old=read(WORK/'p5a/manifest.json')
    new=read(WORK/'p5c/manifest.json')
    check(old.keys()==new.keys() and len(old)==1306,'candidate paths')
    changed=[k for k in old if old[k]!=new[k]]
    check(changed==['quick_strings.txt'],changed)
    for version in ('p5c','p5d'):
        actual=inventory(WORK/version)
        actual.pop('manifest.json')
        check(actual==new==read(WORK/version/'manifest.json'),version)
    key='qstr_dfes_pop_reset '
    a,b=[(WORK/v/changed[0]).read_text('utf8').splitlines() for v in ('p5a','p5c')]
    check(len(a)==len(b)==1+int(b[0]),'quick strings count')
    diff=[(x,y) for x,y in zip(a,b) if x!=y]
    check(len(diff)==1,'unexpected text edits')
    x,y=diff[0]
    check(x.startswith(key) and y.startswith(key) and y.count('^')==1
          and x.split('^')[1]==y.split('^')[1] and font_ok(y),'warning')
    check('13개(천현열전_2개_포함)' in y and '13세력' in y,y)
    print(len(new),'files',len(b)-1,'quick strings, only change:',y)


def apply(fragment,slots,control,value):
    env={L:control,L+1:value}
    for n,args in fragment:
        v=[env.get(x,x) for x in args]
        if n==540:
            if slots.get(tuple(v[:2]),0)!=v[2]:return
        elif n==2111:env[args[0]]=max(v)
        elif n==2110:env[args[0]]=min(v)
        elif n==520:env[args[0]]=slots.get(tuple(v[1:]),0)
        elif n==NEG|31:
            if v[0]==v[1]:return
        elif n==500:slots[tuple(v[:2])]=v[2]
        else:raise ValueError(n)


def events(version='p5c',source=None):
    candidate=source if source is not None else WORK/version
    def section(rows):
        j=next(j for j,r in enumerate(rows) if r.startswith('prsnt_dfes_settings '))
        return modify(rows,j+3,True)
    file='presentations.txt'
    base=section(lines(file))
    ev=section((candidate/file).read_text('utf8').splitlines())
    check(ev[:len(base)-1]==base[:-1] and ev[-1]==base[-1]==op(3),'existing events')
    extra=ev[len(base)-1:-1]
    starts=[j for j,x in enumerate(extra) if x==op(5)]
    check(len(starts)==2 and starts[0]==0,'handlers')
    parts=[extra[:starts[1]],extra[starts[1]:]]
    tests=[]
    for idx,(key,hi) in enumerate(((DAYS,100),(COUNT,19))):
        for raw in (-1,0,1,7,19,100,101):
            for modal in (0,1,2):
                for current in (1,7):
                    slots={(DATA,10):101,(DATA,11):102,(DATA,DAYS):current,
                           (DATA,COUNT):current,(DATA,HOURS):9,(DFES,86):modal}
                    expected=slots.copy()
                    value=min(hi,max(0,raw))
                    if not modal and value!=current:
                        expected[DATA,key]=value
                        expected[DATA,HOURS]=0
                    for part in parts:
                        apply(part[1:],slots,101+idx,raw)
                    check(slots==expected,(key,raw,modal,current,slots))
                    tests.append(dict(key=key,raw=raw,modal=modal,current=current,
                                      actual=slots[DATA,key],hours=slots[DATA,HOURS]))
    def reset(rows):return modify(rows,rows.index('dfes_reset -1')+1)
    scripts=(candidate/'scripts.txt').read_text('utf8').splitlines()
    check(reset(scripts)==reset(lines('scripts.txt'))+[put(DAYS,7),put(COUNT,1),put(HOURS,0)],'reset')
    emit(WORK/'rules-test.csv',tests)
    print('input cases',len(tests),'existing events unchanged, reset suffix 7/1/0')


if __name__=='__main__':
    compare()
    events()
