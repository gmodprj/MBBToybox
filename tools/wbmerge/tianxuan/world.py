"""P3/4. Isolated neutral patrols and transient visitors. No kingdom registration."""
from pathlib import Path
import sys
from collections import defaultdict
sys.path.insert(0,str(Path(__file__).resolve().parent))
from folio import (Folio, Catalog, op, check, setv, block, eq, place, plate, L, S,
                   REG, INSET, RED, NEG, WORK, lines, write, overlay, camp_menu, ph)
from catalog import emit, CANDIDATES
from probe import B
import sco
from pf_settings import font_ok

G=2<<56
T=5<<56
P=9<<56
PT=8<<56
DATA=T+3385+918
SEEN=T+3385+919
INIT,DAYS,COUNT,HOURS,CURSOR=range(5)
# DATA 10..11 controls, 20..37 local visitor rotations, 100..148 active party ids.
# The two numbers used for visitor verification are cleared on each tavern entry.
VISITOR,TOWN=40,41
DFES=T+3241
ON,INTERVAL=G+2701,G+2708


def put(k,v):return op(500,DATA,k,v)
def read(v,k):return op(520,v,DATA,k)
def branch(x,*a):return [op(4),x,*a,op(3)]


def routes(c):
    groups=defaultdict(list)
    for i in [*range(59,78),*range(34,55),56,57,58]:
        r=c.map['party_templates'][i]
        heroes=[t for t,lo,hi,_ in r['units'] if c.map['troops'][t]['hero']]
        check(all(202<=h<=223 for h in heroes),i)
        groups[r['faction']].append((i,heroes,[]))
    for j in range(6):
        groups[29+j].append((80,[298+j],list(range(81+3*j,84+3*j))))
    check(set(groups)==set(CANDIDATES),groups.keys())
    rows=[]
    for n in range(max(map(len,groups.values()))):
        for j,f in enumerate(CANDIDATES):
            if n>=len(groups[f]):continue
            i,heroes,reinforce=groups[f][n]
            rows.append(dict(index=len(rows),faction=f,ko=c.map['factions'][f]['ko'],template=i,
                 party_id=312+i,heroes=heroes,reinforce=reinforce,town=22+j%18,test='T08 T09 T13'))
    check(len(rows)==49 and sorted(t for r in rows for t in r['heroes'])==[*range(202,224),*range(298,304)],'leaders')
    return rows


def visitors(c):
    pools=defaultdict(list)
    for r in c.map['troops']:
        if int(r['scene'])==0:continue
        i=r['source']
        j=next((i-start for start in [622,688,710] if start<=i<start+22),i)
        pools[j%18].append(i)
    check(sum(map(len,pools.values()))==76 and len(pools)==18,'visitors')
    for j in range(18):
        scene=sco.Scene(B/f'SceneObj/scn_town_{j+1}_tavern.sco')
        check(set(range(17,25))<=set(scene.entries()),j)
    return pools


def modify(a,j,prs=False):
    words=a[j].split()
    body,end=ph.parse_block(words,int(prs))
    check(end==len(words),j)
    return body


def settings(app):
    # Keep the existing confirmation, its key and its irreversible-action warning.
    key='qstr_dfes_pop_reset '
    matches=[i for i,v in enumerate(app.qs) if v.startswith(key)]
    check(len(matches)==1,'reset prompt key')
    idx=matches[0]
    old,sep,warning=app.qs[idx].partition('^')
    check(old==key+'설정_11개와_세력_13개의_하루_보충을_모두_기본값으로_되돌립니다.' and sep and warning,'reset prompt')
    prompt='설정_13개(천현열전_2개_포함)와_13세력의_하루_보충을_초기화합니다.'
    check(font_ok(prompt),'reset font')
    app.qs[idx]=key+prompt+sep+warning
    init=app.script('config',branch(op(540,DATA,INIT,0),put(INIT,1),put(DAYS,INTERVAL),put(COUNT,1)))
    j=next(i for i,l in enumerate(app.prs) if l.startswith('prsnt_dfes_settings '))
    ld=modify(app.prs,j+1,True)
    ev=modify(app.prs,j+3,True)
    check(ld[-2:]==[op(500,DFES,55,REG+20),op(3)] and ev[-1]==op(3),'dfes controls')
    ld=ld[:-1]+[op(1,init),*plate(50,90,440,108,INSET,22),
        *app.text('천현열전 중립 부대',68,171,895),*app.text('0이면 중지',375,171,780,RED)]
    for n,(title,key,hi,y) in enumerate([('출현 주기 (일)',DAYS,100,139),('한 번에 출현할 부대 수',COUNT,19,104)]):
        ld.extend([*app.text(title,68,y,820),op(942,REG+20,0,hi+1),*place(382,y-6),
                   put(10+n,REG+20),read(L+5,key),op(927,REG+20,L+5)])
        ev[-1:-1]=[op(5),op(540,DFES,86,0),op(540,DATA,10+n,L),op(2111,L+1,0),
                   op(2110,L+1,hi),read(L+3,key),op(NEG|31,L+1,L+3),put(key,L+1),put(HOURS,0)]
    ld.append(op(3))
    for k,body in [(1,ld),(3,ev)]:
        app.prs[j+k]=app.prs[j+k].split()[0]+'  '+block(body)
    j=2+2*1315
    check(app.scripts[j]=='dfes_reset -1','reset')
    app.scripts[j+1]=' '+block(modify(app.scripts,j+1)+[put(DAYS,7),put(COUNT,1),put(HOURS,0)])+' '
    return init


def patrols(app,rows,init):
    available=app.script('free_leader',[op(21,L),setv(REG,1),op(11,L+1),eq(REG,1),
        op(1630,L+2,L+1,L),op(1632,L+3,L+1,L),op(2105,L+2,L+3),op(32,L+2,0),setv(REG,0),op(3)])
    calls=[op(21,L),setv(REG,0),op(4)]
    for row in rows:
        i,f,pt=row['index'],row['faction'],row['party_id']
        anchor=P+row['town']
        body=[read(L,100+i),setv(REG,0),op(4),op(32,L,0),op(132,L),op(1609,L+1,L),
              eq(L+1,PT+pt),op(2204,L+2,L),eq(L+2,76+f),op(5)]
        if pt!=392:body.extend([op(2310,L+3,PT+pt),eq(L+3,0)])
        for h in row['heroes']:
            body.extend([op(1,available,T+3385+h),eq(REG,1)])
        body.extend([op(1625,40,anchor),op(1628,41,40,5),op(1103,5),op(1100,anchor,PT+pt),
                     setv(L+4,REG),op(32,L+4,0),op(132,L+4),op(1626,L+4,41)])
        if pt==392:
            h=row['heroes'][0]
            body.extend([op(1620,L+4,76+f),op(1610,L+4,T+3385+h,1)])
            for k in row['reinforce']:body.append(op(1675,L+4,PT+312+k))
            body.extend([op(2322,8,T+3385+h),op(1669,L+4,app.q('{s8}의 부대'))])
        body.extend([op(1640,L+4,2),op(1642,L+4,40),put(100+i,L+4),op(3),
                     setv(REG,0),*branch(op(32,L+4,0),setv(REG,1))])
        # A skipped branch must not succeed based on a register set by a nested call.
        body.insert(1,setv(L+4,0))
        sid=app.script('patrol_'+str(i),body)
        if i:calls.append(op(5))
        calls.extend([eq(L,i),op(1,sid)])
    dispatch=app.script('spawn',calls+[op(3)])
    cycle=app.script('cycle',[op(1,init),setv(REG,0),op(4),eq(ON,1),op(32,INTERVAL,0),
        read(L,DAYS),op(32,L,0),read(L+1,COUNT),op(32,L+1,0),read(L+2,HOURS),op(2105,L+2,1),
        put(HOURS,L+2),op(2107,L,24),op(30,L+2,L),put(HOURS,0),read(L+3,CURSOR),
        setv(L+4,0),op(6,L+5,0,len(rows)),op(NEG|30,L+4,L+1),op(1,dispatch,L+3),
        op(2105,L+4,REG),op(2105,L+3,1),op(2109,L+3,len(rows)),op(3),put(CURSOR,L+3),setv(REG,L+4),op(3)])
    j=2+1311*2
    tick=modify(app.scripts,j+1)
    check(app.scripts[j]=='dfes_tick -1' and tick.count(op(1,S+1318))==1 and tick[1]==op(30,G+2700,1),'tick')
    # Preserve the original return register, including when the feature is off.
    tick.extend([setv(L+40,REG),*branch(op(30,G+2700,1),op(1,cycle)),setv(REG,L+40)])
    app.scripts[j+1]=' '+block(tick)+' '

def tavern(app,pools):
    body=[op(21,L),op(22,L+1),put(VISITOR,0),put(TOWN,0),op(4),op(33,L,22,40),
          op(33,L+1,17,25),op(2106,L,22),op(2120,L+2,L,20),read(L+3,L+2),op(4)]
    for j in range(18):
        if j:body.append(op(5))
        pool=pools[j]
        body.extend([eq(L,j),op(4)])
        for n,i in enumerate(pool):
            if n:body.append(op(5))
            body.extend([eq(L+3,n),setv(L+4,3385+i)])
        body.extend([op(3),op(2105,L+3,1),op(2109,L+3,len(pool))])
    body.extend([op(3),op(1263,L+1,L+4),put(VISITOR,L+4),put(TOWN,G+271),put(L+2,L+3),op(3)])
    visit=app.script('visitor',body)
    j=next(i for i,l in enumerate(app.menus) if l.startswith('menu_town '))
    opts=camp_menu.parse_opts(app.menus[j+1])
    choices=next(o[3] for o in opts if o[0]=='mno_town_tavern')
    check(choices[-2:]==[op(2048),op(3)] and choices.count(setv(L+2,17))==1,'visitor cursor')
    # The random crowd uses entries 32..45. Named visitors consume the 17..24 range first.
    choices.insert(-2,op(1,visit,G+271,L+2))
    app.menus[j+1]=' '+' '.join(camp_menu.opt_line(o) for o in opts)+' '


def conversations(out):
    states=lines('dialog_states.txt')
    dialogs=lines('conversation.txt')
    check(len(states)==2386 and states[0]=='start' and states[6]=='close_window','states')
    states.extend(['tx_visit','tx_patrol','tx_answer'])
    added=[]
    def line(start,end,cond,s,result=(),player=False):
        prefix='dlga_'+states[start]+':'+states[end]
        key=prefix
        n=0
        while any(r.startswith(key+' ') for r in added):
            n+=1
            key=prefix+'.'+str(n)
        added.append(f'{key} {69631 if player else 4095} {start} {block(cond)} {{!}}{s.replace(" ","_")} {end} {block(result)} NO_VOICEOVER')
    who=[op(2200,L),op(33,L,3385,4695)]
    town=[eq(G+198,14),*who,op(540,DATA,TOWN,G+271),op(540,DATA,VISITOR,L)]
    patrol=[eq(G+198,2),*who,op(132,G+408),op(1609,L+1,G+408),op(33,L+1,346,393),
            op(2204,L+2,G+408),op(33,L+2,83,111),op(1652,L+3,G+408,0),eq(L,L+3),op(2335,10,L+2)]
    for context,cond,first,again in [
        (2386,town,'처음 뵙겠습니다. 저는 {s8}입니다. 이곳에는 잠시 들렀습니다.','또 뵙는군요. 저 {s8}도 아직 이곳에 있습니다.'),
        (2387,patrol,'우리는 {s10} 소속이오. 나는 {s8}이오. 무슨 일이시오?','다시 만났군요. {s10}의 {s8}이오.')]:
        for n,s in enumerate((first,again)):
            line(0,context,[*cond,op(540,SEEN,L,n),op(2322,8,L)],s,[op(500,SEEN,L,1)])
    line(2386,6,[],'반갑습니다. 편히 쉬십시오.',player=True)
    line(2387,6,[],'그냥 지나가겠소. 무운을 비오.',[setv(G+63,1)],True)
    line(2387,2388,[],'길을 비켜라. 싸움을 피할 생각은 없다.',player=True)
    line(2388,6,[],'그렇다면 전장에서 만나자.',[setv(G+63,0)])
    check(int(dialogs[1])==len(dialogs)-2,'dialog count')
    dialogs[1]=str(int(dialogs[1])+len(added))
    dialogs[2:2]=added
    write(out/'dialog_states.txt',states)
    write(out/'conversation.txt',dialogs)


def build(out,cls=Folio,complete=False):
    app=cls(Catalog())
    if complete:
        import books,shot
        books.install(app,out)
        shot.install(app,out)
    rows=routes(app.c)
    pools=visitors(app.c)
    patrols(app,rows,settings(app))
    tavern(app,pools)
    emit(WORK/'patrols.csv',rows)
    emit(WORK/'taverns.csv',[dict(town=22+j,visit=n+1,source=i,target=3385+i,
        old_scene=app.c.map['troops'][i]['scene'],ko=app.c.map['troops'][i]['ko'],test='T03 T07')
        for j in range(18) for n,i in enumerate(pools[j])])
    for kind,r,_,txt in app.records:
        if kind==1:
            txt[-1]='지도 집단 / 규칙 설정' if r['source'] in CANDIDATES else '독립 국가 미등록'
        elif kind in (2,3):
            route=next((j for j,pool in pools.items() if r['source'] in pool),None)
            if route is not None:txt[-1]='주점 순환 방문 / 도시 '+str(route+1)
            elif any(r['source'] in row['heroes'] for row in rows):txt[-1]='중립 지도 부대 / 규칙 설정'
            elif any(i==row['template'] or i in row['reinforce'] for i,_ in r['parties'] for row in rows):
                txt[-1]='중립 부대 병력 / 규칙 설정'
    app.build(out)
    conversations(out)


if __name__=='__main__':
    build(WORK/'p4c')
