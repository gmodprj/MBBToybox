"""T05. Native reading paths, passive reference books and item descriptions."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from folio import L,S,REG,op,check,block,eq,setv,lines,write,camp_menu,ph
from catalog import emit,WORK

I=4<<56
G=2<<56
REWARDS=(15,7,1,None,0,27,8,11,17,10)
INT=(9,8,7,10,11,9,12,10,10,10)
# Original item-specific text takes precedence over shared family text.
NOTES={
 931:'신왕이 후예의 재주를 알아보고 물려준 대검이다.',
 997:'후예가 일족을 위해 만든 가볍고 빠른 화살이다.',
 1003:'은빛 광물로 만든 연노다. 전용 쇠뇌살과 짝을 이룬다.',
 917:'여와가 푸른 철로 만든 창이다. 휘두르면 용처럼 보인다.',
 887:'여와가 만든 푸른 철 방패다. 여희씨의 창과 한 쌍이다.',
 987:'여와가 만든 활로 여희씨 정예들이 쓴다.',
 785:'소락의 군대를 위해 만든 가볍고 단단한 갑옷이다.',
 944:'좋은 철로 벼려 황금빛이 감도는 귀족의 검이다.',
 954:'형천이 부하들을 위해 검은 철로 만든 전투 도끼다.',
 884:'형천의 군대가 쓰는 튼튼한 대방패다.',
 810:'가죽을 여러 겹 덧댄 무거운 절교의 갑옷이다.',
 1007:'소락이 즐겨 쓰는 극이다. 세상에 두 자루뿐이라고 한다.',
 938:'형가가 진왕을 노릴 때 지도에 감추었던 단검이다.',
 779:'나라를 지키는 중갑 병사의 갑옷이다.',
 648:'은이 섞인 돌로 만든 견고한 장비다.',
 672:'어둠을 상징하는 대제사장의 관이다.',
 883:'형천이 도끼와 함께 휘둘렀다는 방패다.',
 980:'조나라 무령왕이 말 위에서 쓰던 활이다.',
 981:'후예가 태양을 쏘아 떨어뜨렸다는 전설의 활이다.',
 982:'후예 일족의 정예 궁수가 쓰는 활이다.',
 985:'커피의 정예 호위병이 쓰는 활이다.',
 989:'용의 머리처럼 생긴 뿔 장식이 달려 있다.',
 984:'다른 시대에서 온 커피가 지니고 다니는 활이다.',
 1000:'형천이 던졌다는 무거운 투창이다.'}
for ids,txt in [
    ([758,759,760],'공공과의 싸움을 전하는 갑옷이다.'),
    ([655,804,837],'명계의 힘을 품었다고 전해진다.'),
    (range(683,691),'신계의 기운을 담은 투구다.'),
    (range(722,739),'인간 세상의 중갑이다.'),
    ([*range(780,793),*range(806,818)],'신계의 힘이 깃든 갑옷이다.'),
    (range(850,858),'바람과 파도를 넘어 천 리를 간다는 명마다.'),
    ([*range(864,867),*range(874,877)],'부족의 상징을 새긴 방패다.'),
    ([*range(877,881),*range(884,888)],'신계의 힘이 담긴 방패다.'),
    ([*range(904,910),914,917],'신계의 전사들이 쓰는 창이다.'),
    ([*range(924,933),*range(937,950),964],'신계의 힘이 깃든 검이다.'),
    ([*range(951,954),963],'세상에 드문 보도다.'),
    (range(954,961),'장사만이 휘두를 수 있다는 무거운 둔기다.'),
    ([970,965],'시위를 당기려면 큰 힘이 필요한 중쇠뇌다.')]:
    for i in ids:NOTES.setdefault(i,txt)


def load(app,i,k):
    a=app.scripts
    check(a[2+i*2]==k+' -1',k)
    w=a[3+i*2].split()
    body,end=ph.parse_block(w,0)
    check(end==len(w),k)
    return body


def titles(app):
    return [(app.c.map['skills'][i]['ko'] if i is not None else '지능')+' +1' for i in REWARDS]


def install(app,out):
    out.mkdir(exist_ok=True)
    skill=load(app,135,'game_get_skill_modifier_for_troop')
    # Prefer an original ui8 bonus when both reference books are owned.
    check(skill[18]==op(3) and skill[5]==op(1,S+454,L,I+84),'reference books')
    branches=[]
    for n in range(7,10):
        branches.extend([op(5),eq(L+1,REWARDS[n]),op(1,S+454,L,I+3146+n),op(32,REG,0),op(2105,L+2,1)])
    skill[18:18]=branches
    app.scripts[273]=' '+block(skill)+' '
    init=load(app,50,'initialize_item_info')
    req=[op(507,I+3146+n,4,value) for n,value in enumerate(INT)]
    app.scripts[103]=' '+block(init+req)+' '
    a=app.menus
    j=next(i for i,l in enumerate(a) if l.startswith('menu_camp_action_read_book '))
    opts=camp_menu.parse_opts(a[j+1])
    check(len(opts)==9,'read book')
    for n in range(7):
        key,cond,label,action,hint=opts[n]
        new=I+3146+n
        check(cond==[op(150,I+77+n),op(547,I+77+n,3,0),op(2325,1,I+77+n)] and
              action[0]==setv(G+42,I+77+n),key)
        # Both editions share a selectable row. The second becomes available
        # when the first is read or absent. Recheck ownership on selection.
        choose=[setv(L,0),op(4),*cond[:2],setv(L,I+77+n),op(5),op(150,new),op(547,new,3,0),
                setv(L,new),op(3),op(32,L,0)]
        opts[n]=(key,[*choose,op(2325,1,L)],label,[*choose,op(507,new,4,INT[n]),setv(G+42,L),*action[1:]],hint)
    a[j+1]=' '+' '.join(camp_menu.opt_line(o) for o in opts)+' '
    tr=lines('simple_triggers.txt')
    words=tr[89].split()
    read,end=ph.parse_block(words,1)
    check(end==len(words) and words[0]=='1.000000','reading')
    for n in range(7):
        hit=read.index(eq(G+289,I+77+n))
        check(read[hit+1]==(op(1520,5<<56,2,1) if n==3 else op(1521,5<<56,REWARDS[n],1)),n)
        read.insert(hit,op((1<<30)|31,G+289,I+3146+n))
    tr[89]=words[0]+'  '+block(read)+' '
    write(out/'simple_triggers.txt',tr)
    extra=load(app,131,'game_get_item_extra_text')
    check(extra[9:12]==[op(23,L,1),op(23,L+1,2),op(23,L+2,3)],'item details')
    descriptions=dict(NOTES)
    for n,name in enumerate(titles(app)):
        descriptions[81+n]=('완독 시 '+name+' / 지능 '+str(INT[n])+' 필요' if n<7 else '소지 시 '+name)
    info=[op(4),op(33,L,I+3065,I+4316),op(4)]
    for j,(i,desc) in enumerate(sorted(descriptions.items())):
        if j:info.append(op(5))
        info.extend([eq(L,I+3065+i),eq(L+1,0),op(60,app.q(desc)),op(2075,16772829)])
    info.extend([op(5),op(33,L,I+3146,I+3153),eq(L+1,1),op(527,REG+1,L,2),op(2108,REG+1,10),
                 op(60,app.q('독서 진행률 {reg1}%')),op(2075,16772829),op(3),op(3)])
    app.scripts[265]=' '+block(extra+info)+' '
    for kind,r,_,text in app.records:
        if kind==4 and r['source'] in descriptions:
            text.insert(1,descriptions[r['source']])
            if 81<=r['source']<=87:text.insert(2,'야영 활동 / 책 읽기')
    emit(WORK/'notes.csv',[dict(source=i,target=3065+i,ko=app.c.map['items'][i]['ko'],
                                description=desc,test='T04 T05') for i,desc in sorted(descriptions.items())])
