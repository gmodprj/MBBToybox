"""Approved 2A codex. Only generate new overlays for an offline p5k copy."""
import csv
from pathlib import Path
import sys
sys.path[:0] = [str(Path(__file__).resolve().parent),str(Path(__file__).resolve().parents[1])]
from folio import (Catalog, Folio, records, lines, write, op, eq, setv, get, make, block, size,
                   place, plate, L, REG, NEG, TAG, M, S, INK, RED, INSET, TITLES, PAGE, GROUP,
                   TAB, SEL, TOTAL, LAST, QUERY, PREV, NEXT, BACK, RESET, GO, font_ok)
from patch19 import RUN, WORK, BASE, rows, modify, sha, save, read
from world import branch
from shot import NIGHT
from equipment import DEFER

SRC=RUN/'p5k'
FILES=('scripts.txt','presentations.txt','quick_strings.txt')
FIRST,END,PICK=15,16,17
ROW=40
MAP=70
PRIORITY=[0,8,9,*range(10,21),*range(30,36)]
# WSE2 displays combo entries from last to first.
OPTIONS=list(reversed(PRIORITY+[i for i in range(50) if i not in PRIORITY]))
COUNT=12
WHITE=0xfff1d6
JADE=0x193f36
ICONS=('checklist','crown','lord','army','equip')
O=REG+20


class Codex(Folio):
    def __init__(self):
        self.c=Catalog()
        self.records=list(records(self.c))
        self.scripts,self.prs,self.qs=[rows(SRC,k) for k in FILES]
        self.names={}
        self.pid=(21<<56)+sum(1 for r in self.prs[:self.prs.index('prsnt_tx_folio 0 243 3')] if r.startswith('prsnt_'))
        self.script_ids={n[3:].split()[0]:S+i for i,n in enumerate(self.scripts[2::2]) if n.startswith('tx_')}
        self.mesh={v.split()[0]:M+i for i,v in enumerate(lines('meshes.txt')[1:])}
        assert self.mesh['mesh_white_plane']==M+247
        assert len(self.records)==2610 and self.pid==(21<<56)+int(self.prs[1])-1
        self.visible=0

    def q(self,s):
        s=s.replace('·','/')
        if s not in self.names:
            assert font_ok(s) and len(s.encode())<900,s
            i=len(self.qs)-1
            self.names[s]=TAG+i
            self.qs.append(f'qstr_txc_{i} {{!}}'+s.replace(' ','_'))
        return self.names[s]

    def icon(self,name,x,y,h=29,color=0x0a0502):
        return [op(911,O,self.mesh['mesh_ic_'+name]),op(921,O,color),*size(h*10,h*10),*place(x,y)]

    def sheet(self,index,old):
        # Keep the released route and the exact book/shot notes of the installed candidate.
        kind,r,_,source=self.records[index]
        tags=[self.qs[args[1]-TAG+1].split('{!}',1)[1].replace('_',' ')
              for n,args in old if n==910 and args[1]>=TAG]
        assert tags[0]==f"원본 {r['source']}   /   등록 {r['target']}"
        data=source[:]
        if kind!=4:
            data[-1]=tags[-1]
        else:
            if r['source'] in DEFER:
                data[data.index('추가 발사 보류')]='병사 추가 발사 / '+('야간 30%' if r['source'] in NIGHT else '한 발')
            if r['source'] in self.notes:data.insert(1,self.notes[r['source']])
            if 81<=r['source']<=87:data.insert(2,'야영 활동 / 책 읽기')
        compact=lambda a:''.join(''.join(a).replace('·','/').split())
        assert compact(tags[1:])==compact(data),(index,tags,data)
        cells=[]
        def cell(text,x=2,scale=855,color=INK,align=0):
            cells.append((text,x,cursor,scale,color,align))
        def pair(label,value):
            nonlocal cursor
            cell(label,2,820,INSET)
            for line in wrap(value,23):
                cell(line,142)
                cursor+=28
        def title(label):
            nonlocal cursor
            cursor+=5
            cell(label,2,935,RED)
            cursor+=30
        def columns(value,skills=False):
            nonlocal cursor
            col=0
            for name in value.split(', '):
                cols=1 if len(name)<=10 else 2 if len(name)<=20 else 3
                if col+cols>3:
                    cursor+=27
                    col=0
                x=2+col*166
                if skills:
                    skill,level=name.rsplit(' ',1)
                    cell(skill,x)
                    cell(level,x+148,880,RED,8)
                else:
                    cell(name,x)
                col+=cols
            cursor+=27
        cursor=0
        if kind==1:
            for label,t in zip(['구분','소속','부대','국가화','출현'],data):pair(label,t)
        elif kind in (2,3):
            fields=dict(x.split('   ',1) for x in data[1:-1])
            if kind==2:pair('역할',data[0])
            pair('출현',data[-1])
            pair('승급',fields['승급'])
            if '부대 포함' in fields:pair('부대 포함',fields['부대 포함'])
            title('장비')
            columns(fields['장비'])
            title('기술')
            columns(fields['기술'],fields['기술']!='없음')
        else:
            pair('기본가',data[0].split('기본가 ')[1])
            if not any(x.startswith('요구   ') for x in data):pair('요구 조건','없음')
            for s in data[1:]:
                if '   ' not in s:
                    pair('설명' if s==self.notes.get(r['source']) else '효과와 사용',s)
                    continue
                k,v=s.split('   ',1)
                if k in ('관련 세력','착용자'):
                    title(k)
                    columns(v)
                else:pair({'요구':'요구 조건','전체 아이템 상점':'전체 상점'}.get(k,k),v)
        info=data[0] if kind==1 else data[1].split('   ')[1] if kind!=4 else data[0].split('   ')[0]
        a=[*self.icon(ICONS[kind],431,553,32),*self.text('{s8}',465,557,1050,JADE),
           *self.text(TITLES[kind]+' / '+info,465,529,845,INSET),
           *self.text(tags[0],941,97,800,INSET,8)]
        if kind==4 and (r['UIS']=='후보' or r['PCTF']=='후보'):
            a.extend([op(944,O,(4<<56)+r['target']),*size(760,760),*place(904,554)])
            self.visible+=1
        a+=self.scroll(430,127,517,385)
        for key,x,dy,sz,color,align in cells:
            a.extend(self.text(key,x,max(356,cursor-25)-dy,sz,color,align))
        return a+[op(945,-1)]

    def details(self):
        with (WORK/'notes.csv').open(encoding='utf-8-sig') as f:
            self.notes={int(r['source']):r['description'] for r in csv.DictReader(f)}
        for start in range(0,len(self.records),60):
            pos=3+2*(self.script_ids['sheet_'+str(start)]-S)
            old=modify(self.scripts,pos)
            a=old[:2]
            boundaries=[j for j,(n,args) in enumerate(old) if n==31 and args[0]==L]+[len(old)]
            assert len(boundaries)==min(60,2610-start)+1
            for i,(lo,hi) in enumerate(zip(boundaries,boundaries[1:]),start):
                assert old[lo]==eq(L,i)
                if i>start:a.append(op(5))
                a+=[eq(L,i),*self.sheet(i,old[lo:hi])]
            a.append(op(3))
            assert len(a)<32000
            self.scripts[pos]=' '+block(a)
            assert modify(self.scripts,pos)==a
        assert self.visible==1110

    def show(self):
        # Slot 40..51 holds row buttons. 200..2809 and 3000..5609 are the unchanged index and category map.
        a=[op(902,999999),op(2124,1000),get(L,TAB),get(L+1,GROUP),get(L+2,PAGE),
           get(L+3,SEL),get(L+4,TOTAL),*plate(50,678,900,2,INSET,160),
           *plate(36,14,928,60,0x2c2418,112),*self.icon('checklist',54,682,38),
           *self.text('천현열전 도감',95,690,1150,INK),*self.text('야영지 / 외교와 세력',945,693,875,INSET,8),
           *plate(36,87,367,473,0x18120c,216),*plate(36,560,367,39,JADE,234),
           *plate(415,87,549,512,INSET,22),*plate(415,597,549,2,JADE,180),
           *plate(429,518,517,2,INSET,135),*plate(429,123,517,1,INSET,135),
           op(2122,L+5,L+2,COUNT),setv(L+6,0),setv(L+8,-1)]
        for i in range(COUNT):a.append(make(ROW+i,-1))
        for i in range(5):a.append(setv(L+30+i,0))
        a.extend([op(6,L+9,0,L+4),op(2120,L+10,L+9,200),get(L+11,L+10),
            op(2120,L+12,L+11,3000),get(L+13,L+12),op(1,self.script_ids['name'],L+11),
            op(2318|(1<<30),57),op(4201,8,57,1),op(2105,L+30,1)])
        for i in range(1,5):a.extend(branch(eq(L+13,i),op(2105,L+30+i,1)))
        a.extend([op(31|(1<<30),L,0),eq(L,L+13),op(2121,L+14,L+6,L+5),op(2105,L+6,1),
            op(33,L+14,0,COUNT),op(2122,L+15,L+14,39),op(2121,L+16,522,L+15),
            op(2120,L+17,L+14,ROW)])
        up,down=[self.mesh['mesh_oso_row_s'+s] for s in ('','_down')]
        a.extend([op(4),eq(L+14,L+3),setv(L+8,L+11),op(913,O,down,down),setv(L+18,WHITE),
            op(5),op(913,O,up,down),setv(L+18,INK),op(3),*size(1000,1000),*place(42,L+16),
            make(L+17,O),op(2105,L+16,6),*self.text('{s8}',75,L+16,855,L+18),op(4)])
        for i in range(1,5):
            if i>1:a.append(op(5))
            a.extend([eq(L+13,i),*self.text(TITLES[i],364,L+16,800,L+18,8)])
        a.extend([op(3),op(3),op(2120,L+20,L+6,COUNT-1),op(2108,L+20,COUNT),op(2111,L+20,1),
            make(LAST,L+20),op(4),eq(L+8,-1),*self.text('검색 결과가 없습니다.',65,468,900,WHITE),
            *self.text('세력이나 분류를 바꾸거나 이름을 다시 입력하세요.',439,492,855),
            op(5),op(1,self.script_ids['name'],L+8),op(1,self.script_ids['detail'],L+8),op(3),
            setv(REG+1,L+6),op(2120,REG+2,L+2,1),setv(REG+3,L+20),
            *branch(eq(L+6,0),setv(REG+2,0),setv(REG+3,0)),
            *self.text('검색 결과',57,569,910,WHITE),*self.text('{reg1}건',381,569,880,WHITE,8),
            *self.text('총 {reg1}건',59,33,900),*self.text('{reg2} / {reg3}',485,33,880,INK,16),
            *self.button('뒤로',880,24,130,BACK,40)])
        for label,x,slot in [('처음',275,FIRST),('이전',369,PREV),('다음',601,NEXT),('끝',695,END)]:
            a.extend(self.button(label,x,26,90,slot,37))
            a.extend(branch(eq(REG+2,1) if slot in (FIRST,PREV) else eq(REG+2,REG+3),
                            op(921,O,0x888888)))
        for i,t in enumerate(TITLES):
            x=78+83*i
            a.extend([setv(REG+4,L+30+i),*self.button(t,x,636,81,20+i,35),
                *self.text('{reg4}',x,610,810,INK,16),
                *branch(eq(L,i),*plate(x-35,605,70,3,RED,255))])
        a.extend([*self.text('세력',470,649,805,INSET),*self.text('이름 검색',666,649,805,INSET),
            op(919,O),make(QUERY,O),*place(666,612),*size(139,1150),op(920,O,57),
            *self.button('검색',844,610,72,GO,36),*self.button('초기화',924,610,82,RESET,36),
            op(916,O),make(PICK,O),*size(780,850),*place(560,612)])
        for j,f in enumerate(OPTIONS):
            name=self.c.map['factions'][f-1]['ko'] if f else '전체 세력'
            if f==49:name+=' (사건)'
            a.extend([op(931,O,self.q(name)),make(MAP+j,f),*branch(eq(L+1,f),setv(L+21,j))])
        a.append(op(927,O,L+21))
        return a

    def click(self):
        a=[op(2071,L),op(2072,L+4),get(L+1,PAGE),get(L+2,LAST),op(4)]
        refresh=op(900,self.pid)
        def goto(page):
            return [make(PAGE,page),make(SEL,0),refresh]
        for slot,body in [(BACK,[op(902,0)]),(PREV,[op(32,L+1,0),op(2106,L+1,1),*goto(L+1)]),
            (NEXT,[op(2105,L+1,1),op(NEG|30,L+1,L+2),*goto(L+1)]),
            (FIRST,goto(0)),(END,[op(2106,L+2,1),*goto(L+2)]),
            (RESET,[op(2319,57),make(TAB,0),make(GROUP,0),op(1,self.script_ids['index']),*goto(0)]),
            (GO,[get(L+3,QUERY),op(4229,57,L+3),*goto(0)]),(QUERY,[op(4229,57,L),*goto(0)]),
            (PICK,[op(33,L+4,0,50),op(2105,L+4,MAP),get(L+6,L+4),make(GROUP,L+6),
                   op(1,self.script_ids['index']),*goto(0)])]:
            if slot!=BACK:a.append(op(5))
            a.extend([get(L+5,slot),eq(L+5,L),*body])
        for i in range(5):a.extend([op(5),get(L+5,20+i),eq(L+5,L),make(TAB,i),*goto(0)])
        for i in range(COUNT):a.extend([op(5),get(L+5,ROW+i),eq(L+5,L),op(30,L,0),make(SEL,i),refresh])
        return a+[op(3)]

    def build(self,out):
        assert out.parent==RUN and out.resolve()==out and not out.exists() and not sys.flags.optimize
        for k in FILES:assert sha(SRC/k)==read(SRC/'manifest.json')[k]
        self.details()
        j=self.prs.index('prsnt_tx_folio 0 243 3')
        for i,body in [(j+1,self.show()),(j+3,self.click())]:
            self.prs[i]=self.prs[i].split()[0]+'  '+block(body)
            assert modify(self.prs,i,True)==body
        self.qs[0]=str(len(self.qs)-1)
        out.mkdir()
        for f,data in zip(FILES,[self.scripts,self.prs,self.qs]):
            write(out/f,data)
        save(out/'manifest.json',{k:sha(out/k) for k in FILES})
        print('2A',out.name,len(self.records),len(self.names),self.visible)


def wrap(s,width):
    line=''
    for w in s.split():
        if line and len(line)+1+len(w)>width:
            yield line
            line=''
        line=(line+' '+w).strip()
    yield line or '없음'


if __name__=='__main__':
    Codex().build(RUN/sys.argv[1])
