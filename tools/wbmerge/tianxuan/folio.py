"""B. Read-only faction browser inside the existing ui8 camp/world menu."""
import sys
from pathlib import Path
from collections import defaultdict
import textwrap

sys.path.insert(0,str(Path(__file__).resolve().parent))
from shop import Catalog, patch, overlay, check, lines, write, WORK, ph, LOCAL, NEG
import camp_menu
from pf_settings import font_ok

REG=1<<56
STORE=(5<<56)+3385+917  # donor temporary array A, only transient view data
PAGE,GROUP,TAB,SEL,TOTAL,LAST,QUERY=range(7)
PREV,NEXT,BACK,RESET,GO=range(10,15)
INSET=0x5c381e
INK=0x301f13
RED=0x842e20
TAG=22<<56
L=LOCAL
S=13<<56
M=20<<56
TITLES=('전체','세력','인물','병종','장비')
TYPES=('표식','말','한손 무기','양손 무기','장병기','화살','쇠뇌살','방패','활','쇠뇌','투척 무기',
       '교역품','머리','몸통','발','손','권총','장총','탄약','동물','책')
REQ={1:'승마술',7:'방패',8:'궁술',10:'투척술'}


def op(n,*a):return [n,list(a)]
def make(k,n):return op(500,STORE,k,n)
def get(n,k):return op(520,n,STORE,k)
def eq(x,y):return op(31,x,y)
def setv(x,y):return op(2133,x,y)
def block(a):return ' '.join(ph.block_tokens(a))
def place(x,y,o=REG+20):return [op(729,1,x),op(730,1,y),op(926,o,1)]
def size(x,y):return [op(729,2,x),op(730,2,y),op(925,REG+20,2)]
def plate(x,y,w,h,ink,alpha):
    return [op(911,REG+20,M+247),op(921,REG+20,ink),op(922,REG+20,alpha),*size(w*50,h*50),*place(x,y)]


def records(c):
    f,t,a=(c.map[k] for k in ('factions','troops','items'))
    def names(data,keys):
        return ', '.join(dict.fromkeys(data[x]['ko'] for x in keys)) or '없음'
    def member(r):
        return {r['faction'],*(v for _,v in r['parties'])}
    for r in f:
        i=r['source']
        txt=[r['role'],f"소속 인물과 병종 {len(r['members'])}명",f"원본 부대 틀 {len(r['templates'])}개",
             '국가화 보류','심사 경로   외교와 세력']
        yield 1,r,{i},txt
    for r in t:
        i=r['source']
        category=2 if r['hero'] or r['role'] in ('주민','사건 인물','장면·훈련','주점','동료') else 3
        people=sorted(member(r))
        gear=names(a,r['items'])
        learned=[c.map['skills'][j]['ko']+' '+str(n) for j,n in enumerate(r['skills']) if n]
        txt=[r['role'],'소속   '+f[r['faction']]['ko']]
        if len(people)>1:txt+=['부대 포함   '+names(f,people)]
        txt+=['장비   '+gear,'승급   '+names(t,[v for v in r['upgrade'] if v]),
              '기술   '+(', '.join(learned) or '없음'),'지도와 대화 미확인']
        yield category,r,set(people),txt
    for r in a:
        used=set(r['factions'])
        for j in r['users']:used.update(member(t[j]))
        txt=[TYPES[r['kind']]+'   /   기본가 '+str(r['price'])]
        if int(r['requirement']) and r['kind'] not in (0,11,20):
            txt.append('요구   '+REQ.get(r['kind'],'힘')+' '+str(r['requirement']))
        txt+=['전체 아이템 상점   '+r['UIS'],'병종 공방   '+r['PCTF']]
        if r['triggers']:txt+=['추가 발사 보류' if r['source'] in (973,981,982,984,985) else '효과 연결 / 실전 미확인']
        txt+=['관련 세력   '+names(f,sorted(used)),'착용자   '+names(t,r['users'])]
        yield 4,r,used,txt


class Folio:
    def __init__(self,c):
        self.c=c
        self.scripts=patch(c)
        self.prs=patch(c,True)
        self.qs=lines('quick_strings.txt')
        self.menus=lines('menus.txt')
        self.names={}
        self.script_ids={}
        self.pid=(21<<56)+int(self.prs[1])
        self.records=list(records(c))
        self.groups=defaultdict(list)
        for i,(_,_,aff,_) in enumerate(self.records):
            self.groups[0].append(i)
            for f in sorted(aff):self.groups[1+f].append(i)
        check(len(self.records)==2610,'B count')
        self.qbase=int(self.qs[0])
        self.sbase=int(self.scripts[1])
        check(self.qbase+1==len(self.qs) and self.sbase*2+2==len(self.scripts),'tails')

    def q(self,s):
        s=s.replace('·','/')
        if s not in self.names:
            check(font_ok(s) and len(s.encode('utf8'))<900,s)
            n=len(self.names)
            self.names[s]=TAG+self.qbase+n
            self.qs.append('qstr_tx_'+str(n)+' {!}'+s.replace(' ','_'))
        return self.names[s]

    def script(self,k,body):
        check(k not in self.script_ids,k)
        no=S+self.sbase+len(self.script_ids)
        self.script_ids[k]=no
        self.scripts.extend(['tx_'+k+' -1',' '+block(body)+' '])
        return no

    def text(self,s,x,y,sz=800,ink=INK,center=0):
        return [op(910,REG+20,self.q(s),center),*size(sz,sz),*place(x,y),op(921,REG+20,ink)]

    def button(self,s,x,y,w,slot,h=36):
        return [op(940,REG+20,self.q(s)),*size(w,h),*place(x,y),make(slot,REG+20)]

    def listbutton(self,s,x,y,slot,sz):
        return [op(912,REG+20,self.q(s),0),*size(sz,sz),*place(x,y),op(921,REG+20,INK),make(slot,REG+20)]

    def scroll(self,x,y,w,h):
        return [op(2319,0),op(910,REG+20,0,8192),*place(x,y),op(729,2,w),op(730,2,h),
                op(929,REG+20,2),op(945,REG+20)]

    def index(self):
        # Group contents are regenerated from the ledger. Slots 200..2809
        # hold row indexes. The rest of the screen uses slots below 150.
        body=[get(L,GROUP),op(4)]
        for f in range(50):
            if f:body+=[op(5)]
            ids=self.groups[f]
            body.extend([eq(L,f),make(TOTAL,len(ids))])
            if f==0:
                body.extend([op(6,L+1,0,len(ids)),op(2120,L+2,L+1,200),make(L+2,L+1),op(3)])
            else:
                for start in range(0,len(ids),300):
                    no=self.script('group_%s_%s'%(f,start),
                         [make(200+j,x) for j,x in enumerate(ids[start:start+300],start)])
                    body.append(op(1,no))
        body.append(op(3))
        self.script('index',body)
        # Freeze classification only. Names are queried from the game.
        load=[]
        for start in range(0,len(self.records),300):
            group=self.records[start:start+300]
            no=self.script('tabs_'+str(start),[make(3000+j,k) for j,(k,*_) in enumerate(group,start)])
            load.append(op(1,no))
        self.script('prepare',load)
        self.script('name',[op(21,L),op(4),op(NEG|30,L,49),op(2120,L+1,L,76),op(2335,8,L+1),
                     op(5),op(NEG|30,L,1359),op(2120,L+1,L,3336),op(2322,8,L+1),
                     op(5),op(2120,L+1,L,1706),op(2325,8,L+1),op(3)])

    def details(self):
        dispatch=[op(21,L),op(4)]
        for start in range(0,len(self.records),60):
            body=[op(21,L),op(4)]
            for j,(kind,r,_,txt) in enumerate(self.records[start:start+60],start):
                if j!=start:body.append(op(5))
                body.append(eq(L,j))
                content=['원본 %d   /   등록 %d'%(r['source'],r['target']),*txt]
                wraps=[part for s in content for part in textwrap.wrap(s,width=22,break_on_hyphens=False)]
                body+=self.scroll(607,132,337,327)
                y=max(300,len(wraps)*26)
                for line in wraps:
                    body+=self.text(line,4,y,800)
                    y-=26
                body.append(op(945,-1))
            body.append(op(3))
            no=self.script('sheet_'+str(start),body)
            if start:dispatch.append(op(5))
            dispatch.extend([op(NEG|30,L,start+60),op(1,no,L)])
        dispatch.append(op(3))
        self.script('detail',dispatch)

    def show(self):
        a=[op(902,999999),op(2124,1000),get(L,TAB),get(L+1,GROUP),get(L+2,PAGE),
           get(L+3,SEL),get(L+4,TOTAL),*plate(40,675,920,2,INSET,180),
           *self.text('천현열전 도감',47,690,1150,INK),*self.text('야영지 / 외교와 세력',945,696,760,INSET,8),
           *plate(40,114,191,470,INSET,30),*plate(240,114,345,470,INSET,16),
           *plate(594,114,364,470,INSET,28),*plate(40,93,920,2,INSET,160)]
        for j,t in enumerate(TITLES):
            x=82+j*93
            a+=[*self.button(t,x,611,88,20+j),op(4),eq(L,j),*plate(x-33,603,66,3,RED,240),op(3)]
        a+=[*self.text('이름',512,620,800),op(919,REG+20),make(QUERY,REG+20),*place(562,613),
            op(920,REG+20,57),*self.button('검색',814,611,78,GO),*self.button('초기화',912,611,94,RESET),
            *self.scroll(43,124,182,448)]
        order=[0,8,9,*range(10,21),*range(30,36)]
        order+=[i for i in range(50) if i not in order]
        for j,f in enumerate(order):
            y=39*(49-j)+10
            text='전체 세력' if not f else self.c.map['factions'][f-1]['ko']
            if f==49:text+=' (사건)'
            a+=[op(4),eq(L+1,f),*plate(1,y-4,151,33,RED,60),op(3),
                *self.listbutton(text,9,y,60+f,825)]
        a+=[op(945,-1),op(2122,L+5,L+2,5),setv(L+6,0),setv(L+7,0),setv(L+8,-1)]
        for j in range(5):a+=[make(30+j,-1),make(40+j,-1)]
        a+=[op(6,L+9,0,L+4),op(2120,L+10,L+9,200),get(L+11,L+10),
            op(2120,L+12,L+11,3000),get(L+13,L+12),op(31|(1<<30),L,0),eq(L,L+13),
            op(1,self.script_ids['name'],L+11),op(2318|(1<<30),57),op(4201,8,57,1),
            op(2121,L+14,L+6,L+5),op(2105,L+6,1),op(33,L+14,0,5),
            op(2120,L+15,L+14,40),make(L+15,L+11),op(4),eq(L+14,L+3),setv(L+8,L+11),op(3),
            op(2122,L+16,L+14,91),op(2121,L+17,528,L+16),op(2120,L+18,L+14,30),
            op(4),eq(L+14,L+3),op(2121,L+19,L+17,28),*plate(246,L+19,331,74,RED,42),op(3),
            *self.listbutton('{s8}',259,L+17,L+18,830),op(2106,L+17,23),op(4)]
        for j in range(1,5):
            if j>1:a.append(op(5))
            a+=[eq(L+13,j),*self.text(TITLES[j],259,L+17,620,INSET)]
        a+=[op(3),op(3),op(2120,L+20,L+6,4),op(2108,L+20,5),op(2111,L+20,1),make(LAST,L+20),
            op(4),eq(L+8,-1),*self.text('검색 결과가 없습니다.',263,482,760),op(5),
            op(1,self.script_ids['name'],L+8),*self.text('{s8}',609,520,790,RED),
            *plate(608,491,322,1,INSET,190),op(1,self.script_ids['detail'],L+8),op(3),
            setv(REG+1,L+6),op(2120,REG+2,L+2,1),setv(REG+3,L+20),
            *self.text('총 {reg1}건',55,47,850),*self.button('이전',320,36,110,PREV,40),
            *self.text('{reg2} / {reg3}',460,47,820,INK,16),*self.button('다음',602,36,110,NEXT,40),
            *self.button('뒤로',879,36,135,BACK,40)]
        return a

    def click(self):
        a=[op(2071,L),get(L+1,PAGE),get(L+2,LAST),op(4)]
        refresh=op(900,self.pid)
        reset=[make(PAGE,0),make(SEL,0)]
        for slot,body in [(BACK,[op(902,0)]),(PREV,[op(32,L+1,0),op(2106,L+1,1),make(PAGE,L+1),make(SEL,0),refresh]),
                      (NEXT,[op(2105,L+1,1),op(NEG|30,L+1,L+2),make(PAGE,L+1),make(SEL,0),refresh]),
                      (RESET,[op(2319,57),make(TAB,0),make(GROUP,0),op(1,self.script_ids['index']),*reset,refresh]),
                      (GO,[get(L+3,QUERY),op(4229,57,L+3),*reset,refresh]),
                      (QUERY,[op(4229,57,L),*reset,refresh])]:
            if slot!=BACK:a.append(op(5))
            a.extend([op(540,STORE,slot,L),*body])
        for j in range(5):
            a.extend([op(5),op(540,STORE,20+j,L),make(TAB,j),*reset,refresh,
                      op(5),op(540,STORE,30+j,L),make(SEL,j),refresh])
        a.extend([op(5),op(6,L+3,0,50),op(2120,L+4,L+3,60),op(540,STORE,L+4,L),
                  make(GROUP,L+3),op(1,self.script_ids['index']),*reset,refresh,op(3),op(3)])
        return a

    def build(self,out):
        self.index()
        self.details()
        self.prs.extend(['prsnt_tx_folio 0 243 3','-60.000000  '+block(self.show()),
            '-61.000000  '+block([op(4),op(71,1),op(902,0),op(3)]),'-62.000000  '+block(self.click())])
        self.prs[1]=str(int(self.prs[1])+1)
        self.qs[0]=str(self.qbase+len(self.names))
        self.scripts[1]=str(self.sbase+len(self.script_ids))
        j=next(i for i,l in enumerate(self.menus) if l.startswith('menu_camp_world '))
        opts=camp_menu.parse_opts(self.menus[j+1])
        check(len(opts)==5 and opts[-1][0]=='mno_world_back','world menu')
        opts.insert(-1,('mno_tx_folio',[],'{!}천현열전_도감',[op(2319,57),make(PAGE,0),make(SEL,0),
                         make(GROUP,8),make(TAB,0),op(1,self.script_ids['prepare']),
                         op(1,self.script_ids['index']),op(900,self.pid)],'.'))
        self.menus[j]=self.menus[j].rstrip().rsplit(' ',1)[0]+' 6'
        self.menus[j+1]=' '+' '.join(camp_menu.opt_line(o) for o in opts)+' '
        out.mkdir(exist_ok=True)
        for k,a in [('menus',self.menus),('scripts',self.scripts),('quick_strings',self.qs),('presentations',self.prs)]:
            write(out/(k+'.txt'),a)
        print('scripts',len(self.script_ids),'strings',len(self.names),'records',len(self.records))


if __name__=='__main__':
    out=WORK/'p4'
    Folio(Catalog()).build(out)
    if '--apply' in sys.argv:overlay(out,WORK/'p3')
