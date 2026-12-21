"""Single-player TX_Test_03 only. No writes to any other module or profile."""
import sys
from pathlib import Path
sys.path[:0]=[str(Path(__file__).resolve().parent),str(Path(__file__).resolve().parents[1])]
from protect import WORK,BASE,GAME,TEST,sha,save,read
from candidate19 import fast
from world import L,S,REG,T,P,DATA,SEEN,G,modify,op,setv,block,eq,put,branch
from folio import TAG,size,place
from probe import write

D,BOX,NFR=T+1209,T+3114,T+3384
ROWS=[*range(3146,3190),4267,4293,4294,4295,100,3400,3910,4095,4096,4277]
WD=WORK/'trial19'
def call(i,*args):return op(1,S+i,*args)
def isat(k,v):return op(540,DATA,k,v)
def tally(k):return [op(520,L+25,DATA,k),op(2105,L+25,1),put(k,L+25)]
def capture(k,t,s):return [op(520,L+26,t,s),put(k,L+26)]
def inspect_box():
    a=[op(1541,L+6,BOX,10),put(730,L+6),setv(L+7,0)]
    for index,item in enumerate(ROWS,11):
        a.extend([op(4),op(1541,L+6,BOX,index),eq(L+6,item),
                  op(1542,L+6,BOX,index),eq(L+6,18 if item==3910 else 0)])
        if item==3910:a.append(put(732,L+6))
        if item==3181:a.extend([op(1537,L+6,BOX,index),put(733,L+6),eq(L+6,37)])
        a.extend([op(2105,L+7,1),op(5),put(734,item),op(3)])
    return a+[put(731,L+7)]

def phases():
    # 700 = actual reload count. 701 = callback count since last load.
    # 702 = phase. Explicit saves only after checks inside the test folio.
    a=[op(4),isat(702,0),op(4),isat(700,1),op(5),isat(700,0),isat(701,1),op(3),
       put(702,1),op(500,T,162,T+328),op(2173,L,T+328),op(1620,P+177,L),
       op(502,L,72,7),op(506,(7<<56)+67,11,6),setv(G+2008,2),
       call(942,0),put(720,REG),eq(REG,0),eq(G+2197,0),eq(G+2269,0),
       op(1540,L,BOX),put(721,L),op(30,L,11+len(ROWS)),setv(L+4,0),
       op(6,L+1,10,L),op(1541,L+2,BOX,L+1),op(30,L+2,0),op(2105,L+4,1),op(3),
       eq(L+4,0),call(1036,1,2,0),put(722,REG),op(4),isat(700,0),eq(REG,2)]
    for k,item in enumerate(ROWS,10):
        a.append(op(1543,BOX,k,item))
        if item==3910:a.append(op(1544,BOX,k,18))
        if item==3181:a.append(op(1534,BOX,k,37))
    a.extend([call(1035,1,2),put(723,REG),
              op(5),isat(700,1),eq(REG,0),*capture(724,BOX+1,113),isat(724,54),
              op(1541,L+1,BOX,10),put(725,L+1),op(1<<31|30,L+1,0),
              op(1543,BOX,10,101),op(500,BOX+1,100,1),op(500,BOX+1,101,2),
              put(702,2),op(3),
              op(5),isat(700,1),isat(702,2),eq(G+2197,2),*inspect_box(),
              isat(730,101),isat(731,54),call(1036,1,2,1),put(735,REG),eq(REG,5),
              op(540,D,0,1346585670),op(540,D,1,5),op(540,D,14350,1),op(540,D,14351,0),
              call(853,0),put(726,REG),eq(REG,1),op(500,D,14352,1),
              op(500,D,104,1),op(500,D,106,4096),op(500,D,107,4097),op(500,D,108,4278),
              op(500,NFR,103,3),op(500,SEEN,3589,1),op(500,SEEN,4095,1),
              put(0,1),put(1,8),put(2,3),put(3,11),put(4,7),put(300,1),put(301,1),put(310,1),put(304,15),
              op(1610,P,T+85,2),put(702,3),op(985),
              op(5),isat(700,2),isat(702,3),*inspect_box(),put(702,4),
              op(5),isat(700,2),isat(702,4),op(540,D,14352,1),op(540,D,106,4096),
              op(500,D,14351,1),op(500,D,106,4097),put(702,5),op(985),op(3)])
    return a

def hq_entry(menu,prs):
    """Route only pending OSO imports to the unchanged HQ presentation."""
    from wbfmt import parse_block
    names=[r.split()[0] for r in prs if r.startswith('prsnt_')]
    i=next(i for i,line in enumerate(menu) if ' mno_tx_folio ' in line)
    words=menu[i].split()
    start=words.index('mno_tx_folio')+3
    a,end=parse_block(words,start)
    assert len(a)==8 and a[-1]==op(900,(21<<56)+names.index('prsnt_tx_folio'))
    a[-1:]=[op(4),isat(702,2),eq(G+2197,0),op(900,(21<<56)+names.index('prsnt_oso_hq')),op(5),a[-1],op(3)]
    menu[i]=' '+' '.join(words[:start]+[block(a)]+words[end:])
    assert parse_block(menu[i].split(),start)[0]==a
    return menu

def measure(s,amounts):
    """Second reload. Reuse preview-only diagnostics for real gear and stack counts."""
    j=s.index('tx_prepare -1')+1
    a=modify(s,j)
    assert len(amounts)==len(ROWS) and amounts[35]==37
    b=[op(4),isat(700,2),setv(L+8,0),put(725,0)]
    for i,(k,v) in enumerate(zip(ROWS,amounts),11):
        if v>=0:b.extend([op(4),op(1537,L+9,BOX,i),eq(L+9,v),op(2105,L+8,1),op(5),put(725,k),op(3)])
    b.append(put(720,L+8))
    for k in range(3):b.extend([op(1541,L+9,T+1210,k),put(721+k,L+9)])
    s[j]=' '+block(a+b+capture(724,D,2)+[op(3)])
    return s

def build():
    root=WD/'ready'
    assert not (GAME/'Modules/TX_Test_03').exists() and root.resolve()==root
    orig=read(WD/'original.json')
    assert orig=={**read(BASE/'module.json'),**read(WORK/'r19/final/p5g/manifest.json')}
    files=['scripts.txt','presentations.txt','quick_strings.txt']
    for f in files:
        p=root/f
        assert p.resolve()==p and p.stat().st_nlink==1 and sha(p)==orig[f]
    s,prs,q=[(root/f).read_text('utf8').splitlines() for f in files]
    def idx(name):return s.index(name+' -1')+1
    for i,name in [(804,'pctf_initialize'),(853,'pctf_x_export'),(854,'pctf_x_import'),
                   (942,'oso_validate'),(1035,'oso_ei_export'),(1036,'oso_ei_import')]:
        assert idx(name)==3+2*i
    j=idx('wse_game_saved')
    old=modify(s,j)
    assert len(old)==30 and old.count(call(853,L))==1 and sum(o==1106 for o,a in old)==2
    cb=[*tally(701),put(703,0),put(704,0),put(705,-1)]
    for i,k in enumerate([14351,14352,0,1,14350],706):cb.extend(capture(i,D,k))
    for ins in old:
        if ins[0]==1106:cb.append(put(704,1))
        cb.append(ins)
        if ins==call(853,L):cb.extend([put(703,1),put(705,REG)])
    s[j]=' '+block(cb)
    j=idx('pctf_initialize')
    a=modify(s,j)
    assert a[104]==call(854,L+9)
    a.insert(105,put(711,REG))
    s[j]=' '+block(a)
    j=idx('wse_savegame_loaded')
    s[j]=' '+block([put(711,-1)]+modify(s,j)+[*tally(700),put(701,0)])
    j=idx('tx_prepare')
    s[j]=' '+block(modify(s,j)+phases())
    j=next(i for i,v in enumerate(prs) if v.startswith('prsnt_tx_folio '))+1
    a=modify(prs,j,True)
    # Fetch on presentation load (also when an asynchronous save has completed).
    a.extend([put(736,G+2197),op(1630,L+13,P,T+85),put(737,L+13)])
    groups=[('SAVE',[(DATA,k) for k in range(700,712)]),
            ('OSO',[(DATA,k) for k in [720,721,722,723,724,725,736,730,731,732,733,734,735]]),
            ('TX',[(DATA,k) for k in [1,2,3,4,301,310,304,737]]+[(SEEN,3589),(SEEN,4095),(NFR,103)]),
            ('PCTF',[(D,k) for k in [14350,14351,14352,5,7,106,107,108]]+[(DATA,726)])]
    for n,(name,values) in enumerate(groups):
        a.extend(op(520,REG+33+i,t,k) for i,(t,k) in enumerate(values))
        label=name+' '+' '.join('{reg%d}'%(33+i) for i in range(len(values)))
        key=TAG+int(q[0])
        q[0]=str(int(q[0])+1)
        q.append(f'qstr_tx03_{n} {{!}}'+label.replace(' ','_'))
        a.extend([op(910,REG+20,key,0),*size(740,740),*place(212,712-n*15),op(921,REG+20,0x301f13)])
    prs[j]=prs[j].split()[0]+'  '+block(a)
    expected=orig.copy()
    for f,rows in zip(files,[s,prs,q]):
        write(root/f,rows)
        expected[f]=sha(root/f)
    save(WD/'expected.json',expected)
    assert fast(root)==expected
    print('trial ready',len(expected))

def verify(doc):
    """Recheck the archived evidence and the dedicated test profile, read only."""
    from protect import inventory
    wd=WD
    prof=doc/'TX_Test_03'
    wse=doc/'WSE/TX_Test_03'
    back=BASE/'trial19'
    assert doc.is_dir() and prof.is_dir() and wse.is_dir()
    assert not (GAME/'Modules/TX_Test_03').exists()
    m=read(wd/'measured.json')
    before=read(wd/'original.json')
    assert set(m)==set(before) and len(m)==7304
    assert {k for k,v in m.items() if v!=before[k]}=={'menus.txt','scripts.txt','quick_strings.txt','presentations.txt'}
    for k in ('menus.txt','scripts.txt'):
        assert sha(wd/('prior-'+k))==read(wd/'expected.json')[k]
        assert sha(wd/k)==m[k]
    assert read(wd/'initial/wse.json')==read(wd/'last/wse.json')=={'osoexport1.json':sha(wse/'osoexport1.json')}
    assert read(wd/'failed/wse.json')=={}
    assert set(read(wd/'failed/profile.json'))=={'module_config.ini'}
    assert set(read(wd/'reload1/wse.json'))=={'osoexport1.json','pctfindex.json','pctfshared.json','pctfshared1.json'}
    assert set(read(wse/'pctfindex.json'))=={'f0','f1'}
    assert sum(int(read(wse/'osoexport1.json')['a'+str(i)])>=0 for i in range(54))==21
    obj=read(wse/'osoexport1.json')
    assert [int(obj['i'+str(i)]) for i in range(54)]==ROWS
    assert int(obj['a35'])==37
    assert [int(obj['m'+str(i)]) for i in range(54)]==[18 if item==3910 else 0 for item in ROWS]
    assert sha(wse/'osoexport1.json')==read(WORK/'trial18/initial/wse.json')['osoexport1.json']
    print('OSO 54 matched')

    p='Savegames/sg00.sav'
    bak='Savegames/last_savegame_backup.sav'
    def infos(n):return read(wd/n/'profile.json')
    assert read(wd/'reload1/wse.json')==read(wd/'reload2/wse.json')==inventory(wse)
    assert infos('initial')==infos('last') and infos('initial')[p]==infos('reload1')[bak]
    assert infos('reload1')[p]==infos('reload2')[bak] and infos('reload2')==inventory(prof)
    assert len({infos(n)[p] for n in ('initial','reload1','reload2')})==3
    a,b=(read(wse/('pctfshared'+k+'.json')) for k in ('','1'))
    assert {k for k in set(a)|set(b) if a.get(k)!=b.get(k)}=={'i104','i106','i107','i108'}
    assert [int(b['i'+str(i)]) for i in [104,106,107,108]]==[1,4096,4097,4278]
    for n in ['failed','initial','last','reload1','reload2']:
     lines=(wd/n/'rgl_log.txt').read_text('utf8','replace')
     assert sha(wd/n/'rgl_config.ini')==sha(back/'rgl_config.ini')
     assert lines.count('Savegame checksum control succeeded!')==lines.count('Savegame succeded!')==int(n in ('initial','reload1','reload2'))
     assert lines.count('Loading game...')==int(n in ('last','reload1','reload2'))
     print(n,'OK')
    print('OK linked saves and workshop')
    assert fast(wd/'TX_Test_03')==m
    print('archived module checked')

if __name__=='__main__':
    if len(sys.argv)==3 and sys.argv[1]=='verify':
        verify(Path(sys.argv[2]))
    elif len(sys.argv)==1:
        build()
    else:
        raise SystemExit('verify <WSE2 document directory>')
