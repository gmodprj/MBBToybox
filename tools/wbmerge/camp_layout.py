"""Complete 최종 단계. 기존 메뉴 번호, 기능 ID, 조건과 결과를 보존하고 야영지 진입과 복귀만 바꾼다."""
import argparse
from pathlib import Path
from types import SimpleNamespace
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from camp_menu import parse_opts, opt_line
from menu_group import any_of
from pf_hooks import assemble
from pf_settings import txt, font_ok
from port_items import KINDS, PortError
from wbfmt import read_lines, write_lines, load_names, TAG_SHIFT

ROOT, ACT, GEAR, ORDER, STYLE = ('menu_camp'+x for x in ('','_action','_view','_mods','_names'))
ARMY, WORLD, RULE, SERVICE, DEV = ('menu_camp_'+x for x in ('army','world','rules','service','dev'))
BOOK = 'menu_camp_action_read_book'
GROUPS = (ROOT,ACT,GEAR,ORDER,STYLE)
TITLES = {ROOT:'야영지',ARMY:'부대 관리',GEAR:'장비와 물자',ORDER:'기사단',WORLD:'외교와 세력',
          ACT:'야영 활동',STYLE:'이름과 외형',RULE:'설정과 규칙',SERVICE:'복무와 제대',DEV:'개발자 도구'}
PAGES = {BOOK:'읽을 책 선택', 'menu_camp_cheat':'테스트', 'menu_camp_vader':'VADER 테스트',
         'menu_camp_honor':'기사단', 'menu_camp_cool':'특수 병종', 'menu_camp_regular':'일반 병종',
         'menu_camp_minor':'소수 세력', 'menu_camp_hero':'영웅', 'menu_camp_hero2':'영웅 목록',
         'menu_testers_cheat':'테스터 디버그'}


def label(s):
    if not font_ok(s):
        raise PortError('표시할 수 없는 야영지 글자 '+s)
    return txt('{!}'+s)


def read(src):
    lines=read_lines(Path(src)/'menus.txt')
    heads,rows={},{}
    for i,line in enumerate(lines):
        if line.startswith('menu_'):
            t=line.split()
            heads[t[0]]=t[:-1]
            rows[t[0]]=parse_opts(lines[i+1])
            if len(rows[t[0]])!=int(t[-1]):
                raise PortError(t[0]+' 선택지 수 불일치')
    if len(heads)!=int(lines[1]):
        raise PortError('메뉴 수 불일치')
    return lines,heads,rows


def build(src,out):
    src,out=Path(src).resolve(),Path(out).resolve()
    if src==out or src in out.parents or any(p.lower()=='modules' for p in out.parts):
        raise PortError('별도 작업 폴더가 필요합니다.')
    lines,heads,rows=read(src)
    N=load_names(src)
    if list(heads)!=N['menu'] or ARMY in rows or not all(m in rows for m in GROUPS):
        raise PortError('야영지 입력 또는 순서가 변경되었거나 이미 적용됐습니다.')
    mod=SimpleNamespace(N=N,kinds=dict(KINDS))
    def asm(ops,where='야영지'):
        return assemble(ops,mod,where)
    for m in (ARMY,WORLD,RULE,SERVICE,DEV):
        N['menu'].append(m)
        heads[m]=[m,*heads[ACT][1:]]
    def address(m):
        return (12<<TAG_SHIFT)+N['menu'].index(m)
    def replace(o,old,new):
        k,c,t,r,d=o
        return k,c,t,[(op,[address(new) if a==address(old) else a for a in args]) for op,args in r],d
    def link(k,dest,title=None,guard=None,extra=None):
        return ('mno_'+k,guard or [],label(title or TITLES[dest]),
                (extra or [])+asm(['jump_to_menu '+dest]),'.')
    def back(dest,oid):
        return link(oid,dest,TITLES[dest]+' 돌아가기')
    def condition(options):
        if not options:
            raise PortError('빈 분류')
        if any(not o[1] for o in options):
            return []
        return any_of([(o[0],o[1]) for o in options],asm,'야영지 조건')
    originals={o[0][4:]:o for m in GROUPS for o in rows[m]}
    if len(originals)!=sum(len(rows[m]) for m in GROUPS):
        raise PortError('기본 분류 안의 선택지 ID 충돌')
    def take(k,title=None,redirect=None):
        o=originals.pop(k)
        if redirect:
            o=replace(o,ROOT,redirect)
        return (*o[:2],label(title) if title else o[2],*o[3:])
    def optional(*specs):
        return [take(*s) for s in specs if s[0] in originals]
    def branch(k,dest,extra=None):
        if len(rows[dest])<2:
            return []
        return [link(k,dest,guard=condition(rows[dest][:-1]),extra=extra)]
    # 직접 실행 항목은 기존 동작을 그대로 사용한다. 정렬 상태 문자열 초기화도 진입 시 보존한다.
    clear=originals['camp_view_open'][3][:-1]
    for k in ('camp_action','camp_names_open','camp_mods_open','camp_view_open','camp_action_4a',
              'camp_names_back','camp_mods_back','camp_view_back'):
        originals.pop(k)
    rows[ARMY]=[take('camp_action_1','부대 사열'),
                *optional(('rtc_camp','부대 편성'),('action_pctf','병종 공방'),('pf_sort_party','부대 정렬 (높은 레벨순)')),
                take('camp_recruit_prisoners','포로 모집'),back(ROOT,'army_back')]
    rows[GEAR]=[take('camp_manage_inventory','부대 소지품',GEAR),take('camp_access_companions_inventory','동료 소지품'),
                *optional(('pf_sort_inventory','소지품 정렬'),('action_uis','전체 아이템 상점'),('qgp_take_out',)),
                back(ROOT,'camp_view_back')]
    rows[ORDER]=[*optional(('ob_open','기사단 현황과 깃발'),('omcs_camp','기사단 군사 지휘'),('ob_settings','기사단 요새 설정')),
                 back(ROOT,'camp_mods_back')]
    rows[WORLD]=[*optional(('pf_faction_relations','세력 관계 (기본 6개국)'),('dpl_camp','외교 (조약, 선물, 영주 전령)'),
                           ('dfes_camp','중립 세력 국가화'),('nfr_camp','중립 국가 지위와 모집')),back(ROOT,'world_back')]
    rows[STYLE]=[take('action_rename_party','부대 이름'),take('action_rename_kingdom','왕국 이름'),
                 take('action_change_vassal_title','봉신 칭호'),take('action_rename_order','기사단 이름'),
                 take('action_rename_old_ruins','옛 폐허 야영지 이름'),take('action_modify_banner','본대 깃발'),
                 take('camp_civilian_outfit','민간 복장'),back(ACT,'camp_names_back')]
    rows[SERVICE]=[take('freelancer_discharge','명예 제대 요청'),take('freelancer_desert','탈영'),back(ACT,'service_back')]
    rows[ACT]=[take('action_read_book','책 읽기'),link('camp_names_open',STYLE),*branch('service_open',SERVICE),
               take('action_retire','모험 은퇴'),back(ROOT,'camp_action_4a')]
    rows[RULE]=[take('camp_options','펜도르 설정'),
                take('ip_tourney_owngear','토너먼트 장비 (내 장비에서 표준 장비로)',RULE),
                take('ip_tourney_vanilla','토너먼트 장비 (표준 장비에서 내 장비로)',RULE),
                take('ip_decap_on','참수 연출 (현재 켬, 누르면 끔)',RULE),
                take('ip_decap_off','참수 연출 (현재 끔, 누르면 켬)',RULE),back(ROOT,'rules_back')]
    rows[DEV]=[take('camp_cheat_infoline'),take('camp_cheat','테스트 메뉴'),take('test_vader','VADER 테스트'),
               take('test_vader2','VADER 병종 테스트'),take('testers_cheat','테스터 디버그'),take('fix_pop','게임 복구'),
               back(ROOT,'dev_back')]
    rows[ROOT]=[link('army_open',ARMY),*branch('camp_view_open',GEAR,clear),*branch('camp_mods_open',ORDER),
                *branch('world_open',WORLD),link('camp_action',ACT),link('rules_open',RULE),
                take('camp_wait_here','잠시 기다리기'),link('dev_open',DEV,guard=condition(rows[DEV][1:-1])),
                take('resume_travelling','여행 계속')]
    if originals:
        raise PortError('분류되지 않은 야영지 기능 '+str(list(originals)))
    for m,title in TITLES.items():
        heads[m][2]=label(title+('^{s94}' if m==GEAR else ''))
    def reparent(m,old,new):
        if m not in rows:
            return
        new_rows=[]
        for o in rows[m]:
            q=replace(o,old,new)
            if q!=o and ('back' in o[0] or o[0]=='mno_camp_action_4a'):
                q=(*q[:2],label(TITLES[new]+' 돌아가기'),*q[3:])
            new_rows.append(q)
        rows[m]=new_rows
    reparent('menu_pctf_main',ORDER,ARMY)
    reparent('menu_access_companions_inventory',ROOT,GEAR)
    for m in ('menu_camp_recruit_prisoners','menu_camp_no_prisoners'):
        reparent(m,ROOT,ARMY)
    for m in (BOOK,BOOK+'_start','menu_retirement_verify'):
        reparent(m,ROOT,ACT)
    for m in ('menu_fix_pop_list','menu_testers_cheat','menu_camp_cheat','menu_camp_vader','menu_camp_vader2'):
        reparent(m,ROOT,DEV)
    # 긴 목록은 원본 순서를 지킨 채 분리한다. 다음 쪽이 비면 진입 줄을 보이지 않는다.
    for m,title in PAGES.items():
        if m not in rows or len(rows[m])<=9:
            continue
        source=rows[m]
        if len(source)>16:
            raise PortError('두 쪽 초과 '+m)
        more=m+'_rest'
        if more in heads:
            raise PortError(more)
        N['menu'].append(more)
        heads[more]=[more,*heads[m][1:]]
        heads[more][2]=label(title+' (계속)')
        second=source[7:-1]
        rows[more]=second+[link(m[5:]+'_prev',m,'이전 목록'),source[-1]]
        # 16행은 둘째 쪽의 8개와 이전 버튼만 둔다. 최상위 복귀는 원래 첫 쪽에 있다.
        if len(rows[more])>9:
            rows[more].pop()
        rows[m]=source[:7]+[link(m[5:]+'_rest',more,'다음 목록',condition(second)),source[-1]]
    if list(heads)!=N['menu']:
        raise PortError('메뉴 번호 변경')
    body=lines[:2]
    body[1]=str(len(heads))
    for m,h in heads.items():
        if (m.startswith('menu_camp') or m in PAGES) and len(rows[m])>9:
            raise PortError('야영지 9줄 초과 '+m)
        body.extend([' '.join(h+[str(len(rows[m]))]),' '+' '.join(map(opt_line,rows[m]))+' '])
    out.mkdir(parents=True,exist_ok=True)
    write_lines(out/'menus.txt',body+[''])
    # WSE2는 메뉴에 {!}가 있어도 같은 ID의 기존 번역을 먼저 사용한다.
    # 모든 사용처가 자체 한글인 키만 제거한다. 공용 ID도 행마다 다른 본문을 직접 표시한다.
    uses={}
    for m,options in rows.items():
        for key,_,title,_,_ in options:
            uses.setdefault(key,[]).append(title)
    owned=set(TITLES)
    owned.update(k for k,values in uses.items() if all(t.startswith('{!}') for t in values)
                 and any(k==r[0] for m in TITLES for r in rows[m]))
    for locale in ('ko','en'):
        rel=Path('languages')/locale/'game_menus.csv'
        if not (src/rel).is_file():
            continue
        raw=(src/rel).read_bytes()
        bom=b'\xef\xbb\xbf' if raw.startswith(b'\xef\xbb\xbf') else b''
        keep=[ln for ln in raw[len(bom):].splitlines(True) if ln.split(b'|',1)[0].decode('utf8') not in owned]
        result=bom+b''.join(keep)
        if result!=raw:
            (out/rel).parent.mkdir(parents=True,exist_ok=True)
            (out/rel).write_bytes(result)
    return len(heads)


def steps(base):
    """기존 26단계 체인을 유지한 채 야영지 최종 정렬을 포함한 검증 빌드를 만든다."""
    return [*base, ('27_camp_layout','wbmerge/camp_layout.py')]


if __name__=='__main__' and sys.argv[1:2]==['--chain']:
    import chain
    sys.argv.pop(1)
    chain.STEPS = steps(chain.STEPS)
    chain.main()
elif __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('src')
    ap.add_argument('out')
    args=ap.parse_args()
    print('야영지 B안 정렬, 전체 메뉴',build(args.src,args.out))
