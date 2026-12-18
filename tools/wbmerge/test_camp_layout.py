"""26단계 기능과 최종 야영지 대조. 게임 파일을 바꾸지 않는다."""
from collections import Counter
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import camp_layout as C


def check(before,after):
    _,h0,a=C.read(before)
    _,h,b=C.read(after)
    assert list(a)==list(b)[:len(a)]
    assert len(b)>len(a)
    old=[m for m in a if m.startswith('menu_camp')]
    print('입력',len(old),sum(len(a[m]) for m in old))
    def to(o):
        return [list(b)[p[0]-(12<<56)] for op,p in o[3] if op==2060 and p and p[0]>>56==12]
    def lookup(m,k):
        r,=[o for o in b[m] if o[0]=='mno_'+k]
        return r
    def ids(m):
        return [o[0][4:] for o in b[m]]
    def check_action(m,o,now):
        assert o[:2]==now[:2] and o[4]==now[4],(m,o[0])
        assert len(o[3])==len(now[3])
        for (op,p),(op2,p2) in zip(o[3],now[3]):
            assert op==op2 and len(p)==len(p2)
            for r,s in zip(p,p2):
                if r==s: continue
                assert op in (2060,2133) and r>>56==s>>56==12,(m,o[0],op,r,s)
                assert list(b)[r-(12<<56)] in (C.ROOT,C.ORDER)
                assert list(b)[s-(12<<56)] in (C.ACT,C.GEAR,C.ARMY,C.RULE,C.DEV)
    assert ids(C.ROOT)==['army_open','camp_view_open','camp_mods_open','world_open','camp_action','rules_open',
                         'camp_wait_here','dev_open','resume_travelling']
    assert ids(C.ORDER)==['ob_open','omcs_camp','ob_settings','camp_mods_back']
    assert ids(C.ARMY)==['camp_action_1','rtc_camp','action_pctf','pf_sort_party','camp_recruit_prisoners','army_back']
    assert ids(C.GEAR)==['camp_manage_inventory','camp_access_companions_inventory','pf_sort_inventory',
                        'action_uis','qgp_take_out','camp_view_back']
    root_nav={C.ROOT:('camp_action',), C.ACT:('camp_names_open','camp_mods_open','camp_action_4a'),
              C.GEAR:('camp_view_back',), C.ORDER:('camp_view_open','camp_mods_back'), C.STYLE:('camp_names_back',)}
    dests=(C.ROOT,C.ACT,C.GEAR,C.ORDER,C.STYLE,C.ARMY,C.WORLD,C.DEV,C.RULE,C.SERVICE)
    count=0
    for m in C.GROUPS:
        for o in a[m]:
            if o[0][4:] in root_nav[m]:continue
            now,=[r for n in dests for r in b[n] if r[0]==o[0]]
            check_action(m,o,now)
            count+=1
    for m in a:
        if m in C.GROUPS:continue
        if m in C.PAGES and m+'_rest' in b:
            part=b[m+'_rest']
            assert to(b[m][-2])==[m+'_rest'] and to(part[len(a[m])-8])==[m]
            rows=b[m][:-2]+part[:len(a[m])-8]+[b[m][-1]]
            assert len(rows)==len(a[m])
        else:
            rows=b[m]
        assert len(rows)==len(a[m])
        if a[m]==rows:continue
        for o,n in zip(a[m],rows):
            check_action(m,o,n)
    for m in b:
        if m.startswith('menu_camp') or m in C.PAGES or m in dests or m not in a:
            assert 0<len(b[m])<=9,(m,len(b[m]))
    for m in dests[1:]:
        parent=C.ACT if m in (C.STYLE,C.SERVICE) else C.ROOT
        assert to(b[m][-1])==[parent],m
        choices=[o for o in b[parent] if m in to(o)]
        assert len(choices)==1
        if m in (C.SERVICE,C.DEV):assert choices[0][1]
    for m,n in [('menu_pctf_main',C.ARMY),('menu_access_companions_inventory',C.GEAR),
                ('menu_retirement_verify',C.ACT),(C.BOOK,C.ACT),('menu_camp_no_prisoners',C.ARMY),
                ('menu_camp_vader2',C.DEV)]:
        assert to(b[m][-1])==[n]
    assert lookup(C.GEAR,'qgp_take_out')[2]==next(o[2] for o in a[C.GEAR] if o[0]=='mno_qgp_take_out')
    assert Counter(k for m in old for k,*_ in a[m])['mno_camp_action_4a']==2
    # 조건 블록은 실제 조립 결과로 실행한다. 엔진의 소유물·동료 수만 대역을 둔다.
    from test_rtc import H, VM
    mod=H.Module(str(after),C.load_names(after))
    class Guards(VM):
        def op(self,n,args,loc,params):
            if n=='player_has_item':return args[0] in self.books
            if n=='item_slot_eq':return args[0] not in self.done_books
            if n=='str_store_item_name':return
            if n=='call_script' and args[0] in ('get_count_of_companions','omcs_avail'):
                self.regs[0]=self.answer
                return
            return super().op(n,args,loc,params)
    v=Guards(mod)
    def allowed(o):
        ops=mod.sym(o[1])
        return v.block(ops,0,len(ops),{},[])
    for x in (0,1):
        v.g.update(cheat_mode=x,freelancer_state=x,ip_tournament_vanilla=x,ip_decap_off=x,qgp_pouch=x*37)
        v.answer=x
        assert allowed(lookup(C.ROOT,'dev_open'))==bool(x)
        assert allowed(lookup(C.ACT,'service_open'))==bool(x)
        assert all(allowed(o)==bool(x) for o in b[C.SERVICE][:-1]+b[C.DEV][1:-1])
        assert [allowed(o) for o in b[C.RULE][1:5]]==[not x,bool(x)]*2
        assert [allowed(o) for o in b[C.GEAR][:2]]==[bool(x)]*2
        assert allowed(lookup(C.GEAR,'qgp_take_out'))==bool(x)
        if x:assert v.regs[1]==37
        assert allowed(lookup(C.ORDER,'omcs_camp'))==bool(1-x)
    book_rows=b[C.BOOK][:-2]+b[C.BOOK+'_rest'][:-2]
    books=[mod.sym(o[1])[0].split()[1] for o in book_rows]
    assert len(set(books))==len(books)==11
    for v.books in [set(),set(books)]+[{item} for item in books]:
        for v.done_books in (set(),set(books[7:])):
            visible=v.books-v.done_books
            assert allowed(b[C.BOOK][-2])==bool(visible.intersection(books[7:]))
            assert [allowed(o) for o in book_rows]==[item in visible for item in books]
    print('T12 복무·개발자·토너먼트·참수·동료·보석·군사 지휘, 책 26조합 통과')
    for locale in ('ko','en'):
        table=after/'languages'/locale/'game_menus.csv'
        if table.exists():
            keys={x.split('|',1)[0] for x in table.read_text('utf-8-sig').splitlines()}
            assert not keys.intersection({'mno_camp_action','mno_camp_options','mno_camp_action_4a',
                                          'mno_camp_wait_here','mno_camp_recruit_prisoners','menu_camp_action'})
    print('기능 행',count,'원본 메뉴',len(a),'최종',len(b),'야영지 최대',max(len(b[m]) for m in dests),'통과')


if __name__=='__main__':
    if len(sys.argv)!=3:
        sys.exit('사용: test_camp_layout.py <26단계 모듈> <최종 모듈>')
    check(*map(Path,sys.argv[1:]))
