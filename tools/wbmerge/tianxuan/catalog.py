"""Indexed offline source ledger. No donor programs or executable scripts are loaded."""
import csv
import re
import sys
import zipfile
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from protect import ROOT, WORK, sha, save, read, BASE
from probe import lines

SOURCE = ROOT/'download/Biographies_of_Tianxuan__.zip'
DIGEST = 'e68d9670966c57fed03a271946480ec0c8168e2e5de0449f73b600972c5e34b4'
PREFIX = 'Biographies of Tianxuan/'
TABLES = {'items': ('itm', 1251, 3065), 'troops': ('trp', 1310, 3385),
          'factions': ('fac', 49, 76), 'party_templates': ('pt', 113, 312),
          'skills': ('skl', 42, 0)}
CANDIDATES = (*range(7,20), *range(29,35))


def check(ok, msg):
    if not ok:
        raise ValueError(msg)


def emit(path, rows):
    with path.open('w', encoding='utf-8-sig', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def group(i, endpoints):
    return next(label for end, label in endpoints if i <= end)


def role(i):
    return group(i, [(0,'원본 플레이어'),(23,'훈련·기능'),(24,'가축'),(26,'주민'),(34,'용병'),(35,'표식'),
        (158,'병종'),(159,'사건 인물'),(198,'병종'),(199,'사건 인물'),
        (223,'사건·보스'),(233,'주민'),(253,'장면·훈련'),(263,'몸값 중개'),(280,'주점'),
        (281,'표식'),(297,'동료'),(303,'군주'),(423,'영주'),(429,'왕위 요구자'),(550,'귀족'),
        (551,'표식'),(621,'가신장'),(643,'무관'),(754,'상인·주점'),(886,'현승·촌장'),(887,'표식'),
        (909,'장인'),(933,'내부 보관'),(945,'사건 인물'),(1085,'동적 영웅'),(1086,'표식'),
        (1133,'빠른 전투·내부'),(1145,'빠른 전투'),(1154,'훈련'),(1166,'시작 사건'),
        (1308,'협동 전용'),(1309,'시험')])


def item_policy(i, a):
    stats = a[4+int(a[3])*2:]
    kind, price = int(stats[0]) & 255, int(stats[2])
    reason = ('표식' if i in (0,1233,1250) else '연습·경기' if i<=80 or 128<=i<=141
              else '협동 전용' if i>=1234 else '신체·연출' if 1177<=i<=1191
              else '임무·보급' if 125<=i<=127 or i in (158,159,591) else '시험' if 1192<=i<=1194
              else '연습' if i in (595,596) else '문장 표시 전용' if i in (598,599) else '')
    return dict(kind=kind, price=price, requirement=stats[9], flags=stats[0], role=reason or '품목',
                UIS=reason or ('무가' if price<=1 else '후보'),
                PCTF=reason or ('후보' if 1<=kind<=18 and kind!=11 else '비장비'))


def stacks(a):
    j = 6
    for _ in range(6):
        if a[j]=='-1':
            j += 1
            continue
        t, low, high, flag = map(int, a[j:j+4])
        check(0<=t<1310 and 0<=low<=high, (a[0],t,low,high))
        yield j,t,low,high,flag
        j += 4
    check(j==len(a),a)


def ko_names(k):
    if k=='skills':
        keys = dict(l.split('|',1) for l in lines('languages/ko/skills.csv') if '|' in l)
        return [keys.get(a.split()[0],'예약_기술_'+str(i)).replace(' ','_')
                for i,a in enumerate(lines('skills.txt')[1:]) if a.strip()]
    return (HERE/(k+'.ko')).read_text('utf8').split()


def records(z, filename):
    return z.read(PREFIX+filename).decode('utf-8-sig').splitlines()


class Catalog:
    def __init__(self):
        check(sha(SOURCE)==DIGEST,'ZIP changed')
        with zipfile.ZipFile(SOURCE,metadata_encoding='gb18030') as z:
            raw={k:records(z,('item_kinds1' if k=='items' else k)+'.txt') for k in TABLES}
        self.rows={}
        self.map={}
        self.blocks=[]
        self.bodies=[]
        self.rels=[]
        for k,(prefix,n,offset) in TABLES.items():
            a=raw[k]
            check(int(a[0 if k=='skills' else 1])==n,k)
            if k=='items':
                idx=[j for j,l in enumerate(a) if l.strip().startswith('itm_')]+[len(a)]
                for start,end in zip(idx,idx[1:]):
                    part=[s.strip() for s in a[start+1:end] if s.strip()]
                    num=int(part.pop(0))
                    allow=list(map(int,part.pop(0).split())) if num else []
                    count=int(part.pop(0))
                    check(num==len(allow) and all(0<=f<49 for f in allow) and len(part)==count,start)
                    self.blocks.append((allow,part))
                rows=[a[i].split() for i in idx[:-1]]
            elif k=='troops':
                rows=[l.split() for l in a[2::7]]
                self.bodies=[[s.split() for s in a[j+1:j+6]] for j in range(2,len(a),7)]
            elif k=='factions':
                rows=[s.split()[-4:] for s in a[2:-1:2]]
                self.rels=[s.split() for s in a[3::2]]
                check(len(self.rels)==49 and all(len(r)==49 for r in self.rels),'relations')
            else:
                rows=[l.split() for l in a if l.startswith(prefix+'_')]
            self.rows[k]=rows
            names=ko_names(k)
            check(len(rows)==len(names)==n,(k,len(rows),len(names)))
            keys=Counter()
            self.map[k]=[]
            for i,(r,name) in enumerate(zip(rows,names)):
                check(r[0].startswith(prefix+'_'),r[0])
                check(re.search('[가-힣]',name) and all(32<=ord(c)<127 or
                      ('가'<=c<='힣' and len(c.encode('euc_kr'))==2) for c in name),(i,name))
                keys[r[0]]+=1
                ident=r[0] if k=='skills' else f'{prefix}_tx_{i:04}'
                self.map[k].append(dict(source=i,key=r[0],occurrence=keys[r[0]],target=i+offset,
                                  id=ident,ko=name.replace('_',' '),state='대응 예정' if offset else '기존 공통'))
        self.detail()

    def detail(self):
        party=defaultdict(list)
        members=defaultdict(list)
        for i,(m,r) in enumerate(zip(self.map['party_templates'],self.rows['party_templates'])):
            f=int(r[4])
            check(0<=f<49,f)
            party[f].append(i)
            unit=[]
            for _,t,lo,hi,flag in stacks(r):
                members[t].append((i,f))
                unit.append((t,lo,hi,flag))
            m.update(role='부대 틀',faction=f,units=unit,flags=r[2],menu=r[3],personality=r[5],test='T08')
        pop=defaultdict(list)
        users=defaultdict(list)
        for i,(m,r,b) in enumerate(zip(self.map['troops'],self.rows['troops'],self.bodies)):
            f=int(r[7])
            inv=list(map(int,b[0][::2]))
            up=list(map(int,r[8:]))
            check(0<=f<49 and len(b[0])==128 and all(-1<=a<1251 for a in inv)
                  and len(up)==2 and all(0<=a<1310 for a in up),i)
            for x in sorted(set(inv)-{-1}):
                users[x].append(i)
            pop[f].append(i)
            vals=[(int(b[3][j//8])>>((j%8)*4))&15 for j in range(42)]
            m.update(role=role(i),hero=bool(int(r[4])&16),faction=f,parties=members[i],scene=r[5],
                     items=[v for v in inv if v>=0],upgrade=up,skills=vals,route='미확인',test='T03 T07 T08')
        for i,m in enumerate(self.map['factions']):
            heroes=[x for x in pop[i] if self.map['troops'][x]['hero']]
            m.update(role='중립 심사' if i in CANDIDATES else '사건' if i in (20,48) else
                     '문화' if 21<=i<=26 else '기능 검토',members=pop[i],hero_flags=heroes,
                     templates=party[i],relations=self.rels[i],nation='보류',test='T08 T09 T10 T11')
        for i,(m,r) in enumerate(zip(self.map['items'],self.rows['items'])):
            allow,fx=self.blocks[i]
            check(len(r)==21+2*int(r[3]),r[0])
            m.update(**item_policy(i,r),meshes=r[4:4+2*int(r[3]):2],factions=allow,users=users[i],
                     triggers=[x.split()[0] for x in fx],use='미확인',test='T04 T05 T06 T12 T14')
        target=[a.split() for a in lines('skills.txt') if a.startswith('skl_')]
        for i,(m,r) in enumerate(zip(self.map['skills'],self.rows['skills'])):
            check(r[0]==target[i][0],r[0])
            over=[t['source'] for t in self.map['troops'] if t['skills'][i]>int(target[i][3])]
            m.update(role='공통',flags=r[2],base_flags=target[i][2],maximum=r[3],base_maximum=target[i][3],
                     above_base=over,test='T05 T07')

    def export(self):
        out=WORK/'p1'
        for k,rows in self.map.items():
            emit(out/(k+'.csv'),rows)
            print(k,len(rows),len(set(r['key'] for r in rows)))
        save(out/'ledger.json',{k:sha(out/(k+'.csv')) for k in TABLES})


if __name__=='__main__':
    Catalog().export()
