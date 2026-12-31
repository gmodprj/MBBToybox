"""Complete 32세력 병영. 현행 표의 목표 명령만 교체하고 기존 번호를 보존한다."""
from pathlib import Path

import nfr_data as N
import nfr_ui as U
import wbfmt as W
from dfes_dsl import iff, loop, tri
from nfr_logic import cfg, rank_name
from pf_hooks import Module, assemble
import oso_ui as O

S = N.S
LAST_NOTICE = 13              # NFR 공통. 0은 아직 알림 없음, 나머지는 시각 + 1
DELTA, PAID, FREE = 8, 14, 15  # 국가별 16칸 안
OFFER = 1104                  # 800+19*16 다음. 병영, 무료 여부, 행 수, 세력 및 행별 사본
FOCUS, NAME_BTN = 782, 460
TEXT = {
    'stop': '모집 정지',
    'neutral': '국가일 때만 모집',
    'need': '봉신 또는 관계 {reg1} 필요',
    'hours': '지위 {s2} (점수 {reg1}), 관계 {reg2}, {reg3}시간 뒤 한도 초기화',
    'next': '{s5}까지 {reg1}점 남음 ({reg2}점)',
    'relation': '최고 지위 달성 · 관계 {reg1} 이상이면 주간 제한 해제',
    'max': '최고 지위 달성 · 주간 제한 없음 (정원과 비용 적용)',
    'trial': '무료 모집 중 · 일반 모집 실적과 한도 유지',
    'up': '+{reg1}',
    'history': '최근 점수 변동 · {s6} / {s7} / {s8}',
    'total': '이 병영 누적 · 유료 {reg1}명, 무료 {reg2}명',
    'select': '나라 선택 · 기록',
    'selected': '{s1}  ·  {s2}  {reg1}점  ·  관계 {reg2}  ·  {reg3}시간 뒤 한도 갱신',
    'short': '{s1}  ·  {reg3}시간 뒤 한도 갱신',
    'locked': '{s1}  ·  보유 점수 {reg1}점',
    'grades': '병종 개방    일반 0점     상위 60점     최상위 150점     특수 300점',
    'scale': '주간 한도    관계 40부터 1.5배     60부터 2배     수호자와 관계 80부터 제한 없음',
    'guide': '나라 이름을 눌러 병영의 조건과 기록을 확인하세요.^국가의 봉신 또는 관계 {reg1} 이상이면 영주나 도시·성에서 모집합니다.',
    'where': '영주 대화나 거점에서 모집 · Esc 닫기',
    'paused': '국가화 꺼짐 · Esc 닫기',
    'free': '무료 모집 중 · Esc 닫기',
}


def require(ok, why):
    if not ok:
        raise ValueError(why)


def country(k, field):
    # nation32.address와 동일. 기존 13세력 뒤는 화면용이므로 뛰어넘는다.
    return [f'store_mul :l90 {k} {N.FW}', *iff('ge :l90 208', 'val_add :l90 492'),
            f'val_add :l90 {N.FB + field}']


def history():
    # 점수 하한 0을 적용한 실제 증감만 기록한다. 0은 빈 기록이다.
    return iff('!eq :l6 0', *country(':l0', DELTA),
               f'troop_get_slot :l11 {S} :l90', 'val_add :l90 1',
               f'troop_get_slot :l12 {S} :l90', f'troop_set_slot {S} :l90 :l11',
               'val_add :l90 1', f'troop_set_slot {S} :l90 :l12',
               'val_sub :l90 2', f'troop_set_slot {S} :l90 :l6')


def details(view='recruit'):
    text = U.kit({})['text']
    wide = view == 'wide'
    coords = {'recruit': [(390, 170), (390, 143), (390, 116)],
              'wide': [(76, 316), (76, 279), (500, 279)],
              'compact': [(388, 140), (388, 115), (388, 90)]}[view]

    def line(key, i=0):
        return text('cam_'+key, *coords[i], 900 if wide else 850 if view == 'compact' else 800)

    # :l63~65는 병영에서 호출한 nfr_can의 사용 조건, 실제 관계, 지위다.
    goals = []
    for r, target in enumerate(N.RANKS[1:], start=1):
        goals += iff(f'eq :l65 {r}', f'assign reg2 {target}',
                     f'str_store_string 5 qstr_nfr_rk{r+1}')
    locked = [] if view == 'recruit' else [
        ['eq :l63 1', *line('stop')], ['eq :l63 2', *line('neutral')],
        ['eq :l63 3', *cfg('rel', 'reg1'), *line('need')]]
    out = tri(['eq nfr_free 1', *line('trial')], *locked,
              ['eq :l63 0', 'eq :l65 7', f'ge :l64 {N.UNLIMITED_REL}', *line('max')],
              ['eq :l63 0', 'eq :l65 7', f'assign reg1 {N.UNLIMITED_REL}', *line('relation')],
              ['eq :l63 0', *goals, *country(':l61', N.PTS),
               f'troop_get_slot :l40 {S} :l90', 'store_sub reg1 reg2 :l40', *line('next')])
    out += country(':l61', DELTA)
    for s in (6, 7, 8):
        out += [f'troop_get_slot reg1 {S} :l90', 'val_add :l90 1',
                *tri(['gt reg1 0', f'str_store_string {s} qstr_nfr_cam_up'],
                     ['eq reg1 0', f'str_store_string {s} qstr_nfr_v_dash'],
                     [f'str_store_string {s} qstr_nfr_num'])]
    return [*out, *line('history', 1), *country(':l61', PAID),
            f'troop_get_slot reg1 {S} :l90', 'val_add :l90 1',
            f'troop_get_slot reg2 {S} :l90', *line('total', 2)]


def records(mesh):
    kit = U.kit(mesh)
    place, text = kit['place'], kit['text']

    def heading(wide):
        def title(q):
            return text('cam_'+q, 76 if wide else 388, 353 if wide else 165,
                        970 if wide else 890, c=0x610808)
        return tri(['eq :l63 0', *title('selected' if wide else 'short')], title('locked'))

    return ['str_store_faction_name 1 :l62', *country(':l61', N.PTS),
            f'troop_get_slot reg1 {S} :l90', 'assign reg2 :l64',
            *country(':l61', N.WEEK), f'troop_get_slot :l40 {S} :l90',
            'store_current_hours :l41', 'store_sub reg3 :l41 :l40', 'store_sub reg3 168 reg3',
            *tri(['eq :l70 26', *O.rule(mesh, place, 50, 392, 900), *heading(True),
                  *details('wide'), *O.rule(mesh, place, 72, 265, 856),
                  *text('cam_grades', 76, 233, 870), *text('cam_scale', 76, 202, 870),
                  *tri(['eq nfr_free 1', *text('st_free', 370, 150, 820)],
                       ['eq dfes_on 0', *text('st_dfes', 370, 150, 820)],
                       [*cfg('rel', 'reg1'), *text('cam_guide', 370, 150, 810)])],
                 [*O.card(mesh, place, 370, 80, 580, 112), *heading(False), *details('compact')])]


def offer(verify):
    """견적을 저장하거나 행별로 비교한다. 총액과 총수가 같은 병종 교체도 잡는다."""
    op = 'troop_slot_eq' if verify else 'troop_set_slot'
    out = [f'{op} {S} {OFFER+i} {x}' for i, x in enumerate((':l61', 'nfr_free', ':l2'))]
    if not verify:
        out += [f'troop_set_slot {S} {OFFER+3} :l62']
    else:
        out += ['assign :l41 1']
    body = []
    for i, base in enumerate((N.ROWT, N.ROWG, N.ROWN, N.ROWC)):
        body += [f'store_add :l42 :l40 {base}', f'troop_get_slot :l43 {S} :l42',
                 f'store_add :l42 :l40 {OFFER+4+i*(N.ROWN-N.ROWT)}']
        if verify:
            body += iff(f'!troop_slot_eq {S} :l42 :l43', 'assign :l41 0')
        else:
            body += [f'troop_set_slot {S} :l42 :l43']
    return [*out, *loop(':l40', 0, ':l2', *body), *(['eq :l41 1'] if verify else [])]


def apply(dst):
    dst = Path(dst).resolve()
    require('modules' not in (x.lower() for x in dst.parts), 'work copy only')
    q, p, s = [dst/(n+'.txt') for n in ('quick_strings', 'presentations', 'scripts')]
    for path in (q, p, s):
        require(path.resolve() == path and path.stat().st_nlink == 1, path)
    m = Module(dst, W.load_names(dst))
    require(m.N['pt'][539] == 'pt_nfr_tx13_h1' and m.N['pt'][652] == 'pt_nfr_tx31_h1c', '32 factions')
    qs = W.read_lines(q)
    require(qs.pop() == '' and int(qs[0]) == len(qs)-1 == len(m.N['qstr']), 'strings')
    require(not any(x.startswith('qstr_nfr_cam_') for x in m.N['qstr']), 'already applied')
    for k, v in TEXT.items():
        name = 'qstr_nfr_cam_'+k
        m.N['qstr'].append(name)
        qs.append(name+' '+v.replace(' ', '_').encode('utf8').decode('latin1'))
    qs[0] = W.header_like(qs[0], len(qs)-1)
    qs.append('')

    def replace(ops, old, new, times=1):
        target = assemble(old, m, 'nfr')
        hits = [i for i in range(len(ops)) if ops[i:i+len(target)] == target]
        require(len(hits) == times, (old[:2], hits))
        for i in reversed(hits):
            ops[i:i+len(target)] = assemble(new, m, 'nfr')

    def after(ops, old, new):
        replace(ops, old, old + new)

    def patch(rows, i, start, fn):
        tokens = rows[i].split()
        ops, end = W.parse_block(tokens, start)
        require(end == len(tokens), rows[i][:60])
        fn(ops)
        rows[i] = ' '.join(tokens[:start]+W.block_tokens(ops))

    def guard(ops):
        # 부대 이전 및 포로가 된 직후의 남은 영주 부대에 정예 틀을 주지 않는다.
        after(ops, ['store_faction_of_troop :l3 :l1'],
              ['party_is_active :l0', 'store_faction_of_party :l6 :l0', 'eq :l6 :l3',
               '!troop_slot_ge :l1 8 1'])
        # 주인공 부대 번호 0과 빈 슬롯은 구별할 수 없으므로 실명단을 확인한다.
        after(ops, ['call_script nfr_kind :l1', 'assign :l5 reg0'],
              ['gt :l5 0', 'party_count_members_of_type :l6 :l0 :l1', 'gt :l6 0',
               'call_script dfes_cell :l1', '!ge reg0 0'])

    def field(ops):
        after(ops, ['party_is_active :l1'],
              ['store_faction_of_party :l6 :l1', 'eq :l6 fac_heretics'])

    def notices(ops):
        # 과거 13세력의 개별 즉시 팝업만 제거한다. 대기열 형식은 기존 그대로다.
        old = []
        for k in range(13):
            old += iff(f'eq :l0 {k}', f'str_store_string {103+k} qstr_nfr_rank_new',
                       f'dialog_box qstr_nfr_box{k} qstr_nfr_title')
        enqueue = 'call_script tx32_enqueue :l7 :l8 :l5'
        replace(ops, old[:-1]+['else_try_begin', 'ge :l0 13', enqueue, 'end_try'], [enqueue])

    def points(ops):
        notices(ops)
        after(ops, ['store_sub :l6 :l5 :l4'], history())

    def cheat(ops):
        after(ops, [f'troop_get_slot :l3 {S} :l90'], ['assign :l4 :l3'])
        after(ops, ['val_max :l3 0'], ['store_sub :l6 :l3 :l4', *history()])

    def tell(ops):
        notices(ops)
        replace(ops, iff('eq nfr_off 0', f'troop_slot_eq {S} 107 0', 'call_script tx32_next_notice'), [])
        restore = [f'assign reg{i} :l8{i}' for i in range(3)]
        deliver = iff('eq nfr_off 0', 'store_current_hours :l13', 'val_add :l13 1',
                      f'!troop_slot_eq {S} {LAST_NOTICE} :l13',
                      'troop_get_slot :l14 trp_tx32_ext 800', 'troop_get_slot :l15 trp_tx32_ext 801',
                      'gt :l15 :l14', f'troop_set_slot {S} {LAST_NOTICE} :l13', 'call_script tx32_next_notice')
        replace(ops, restore, deliver+restore)

    def buy(ops):
        after(ops, ['gt :l21 0'], [*country(':l0', PAID), 'val_add :l90 nfr_free',
                                   f'troop_get_slot :l23 {S} :l90', 'val_add :l23 :l21',
                                   f'troop_set_slot {S} :l90 :l23'])

    def status(ops):
        def label(k):
            return [f'create_text_overlay reg20 qstr_nfr_cam_{k} 0']
        replace(ops, ['create_text_overlay reg20 qstr_nfr_v_dash 0'],
                tri(['eq :l2 1', *label('stop')], ['eq :l2 2', *label('neutral')],
                    [*cfg('rel', 'reg1'), *label('need')]))
        mesh = {'mesh_white_plane': [x.split()[0] for x in W.read_lines(dst/'meshes.txt')
                                    if x.startswith('mesh_')].index('mesh_white_plane')}
        kit = U.kit(mesh)
        text = kit['text']
        replace(ops, ['create_text_overlay reg20 qstr_nfr_h_name 0'], label('select'))
        after(ops, [f'troop_get_slot :l70 {S} 780'],
              [f'troop_get_slot :l71 {S} {FOCUS}', 'store_add :l72 :l70 13', 'val_min :l72 32',
               *iff('!is_between :l71 :l70 :l72', 'assign :l71 :l70', f'troop_set_slot {S} {FOCUS} :l71')])
        replace(ops, text('v_s1', 70, ':l4', 800),
                ['store_sub :l73 :l4 4', f'store_add :l74 :l75 {NAME_BTN-N.UI}',
                 *kit['btn']('v_s1', 150, ':l73', ':l74', 180, 26),
                 *iff('eq :l0 :l71', *O.color(0x610808))])
        # 선택행의 판정과 표에서 쓴 지위명을 공유한다. 비활성 국가는 지난 이름을 읽지 않는다.
        after(ops, ['assign :l5 reg2'],
              iff('eq :l0 :l71', 'assign :l61 :l0', 'assign :l62 :l1', 'assign :l63 :l2',
                  'assign :l64 :l3', 'assign :l65 :l5'))
        old = tri(['eq nfr_free 1', *text('st_free', 370, 160, 800, c=O.MUTED)],
                  ['eq dfes_on 0', *text('st_dfes', 370, 150, 800, c=O.MUTED)],
                  [*cfg('rel', 'reg1'), *text('st_note', 370, 150, 800, c=O.MUTED)])
        replace(ops, old, rank_name(':l65', 2)+records(mesh))
        replace(ops, text('esc', 500, 34, 800, O.TF_CENTER, O.MUTED),
                tri(['eq nfr_free 1', *text('cam_free', 560, 34, 820, O.TF_CENTER)],
                    ['eq dfes_on 0', *text('cam_paused', 560, 34, 820, O.TF_CENTER)],
                    [*text('cam_where', 560, 34, 820, O.TF_CENTER)]))

    def choose(ops):
        anchor = ['troop_get_slot :l2 trp_nfr_store 420']
        replace(ops, anchor,
                ['assign :l71 -1',
                 *loop(':l72', 0, 13, f'store_add :l73 :l72 {NAME_BTN}',
                       'ge :l0 0', f'troop_slot_eq {S} :l73 :l0',
                       'store_add :l71 :l70 :l72'),
                 'is_between :l71 0 32', f'troop_set_slot {S} {FOCUS} :l71',
                 'start_presentation prsnt_nfr', 'else_try_begin', *anchor])

    def save(ops):
        # :l62는 다른 트리거에서는 보존되지 않는다. 세력 번호는 초기화 때 저장한다.
        after(ops, [f'troop_set_slot {S} 440 :l4', f'troop_set_slot {S} 441 :l5'], offer(False))

    def load(ops):
        # s1에는 직전 병종명이 남을 수 있다. 팝업 머리에도 원래 병영 이름을 채운다.
        after(ops, [f'troop_slot_eq {S} {N.FRESH} 2'],
              [f'troop_get_slot :l62 {S} {OFFER+3}', 'str_store_faction_name 1 :l62'])
        replace(ops, ['val_add :l3 23', 'store_div reg3 :l3 24', 'create_text_overlay reg20 qstr_nfr_rc_h1 0'],
                ['assign reg3 :l3', 'create_text_overlay reg20 qstr_nfr_cam_hours 0'])
        anchor = ['set_fixed_point_multiplier 1000', 'assign :l0 :l61']
        replace(ops, anchor, details()+anchor)
        save(ops)

    def typing(ops):
        after(ops, [f'troop_get_slot :l61 {S} {N.SEL}'], [f'troop_get_slot :l62 {S} {OFFER+3}'])
        save(ops)

    def check(ops):
        valid = [f'troop_slot_eq {S} 440 :l4', f'troop_slot_eq {S} 441 :l5']
        replace(ops, valid, valid+offer(True), 2)

    scr = W.read_lines(s)
    scripts = dict(nfr_add=points, nfr_tell=tell, nfr_cheat_pts=cheat, nfr_pick=guard,
                   nfr_field=field, nfr_buy=buy)
    for name, fn in scripts.items():
        patch(scr, scr.index(name+' -1')+1, 0, fn)
    pre = W.read_lines(p)
    for name, trig, fn in [(U.STATUS, 60, status), (U.STATUS, 62, choose), (U.RECRUIT, 60, load),
                           (U.RECRUIT, 61, typing), (U.RECRUIT, 62, check)]:
        i, = [j for j, row in enumerate(pre) if row.startswith(name+' ')]
        j, = [j for j in range(i+1, i+4) if pre[j].startswith(f'-{trig}.')]
        patch(pre, j, 1, fn)
    for path, rows in [(q, qs), (p, pre), (s, scr)]:
        W.write_lines(path, rows)
    return {'screens': 2, 'scripts': len(scripts), 'strings': len(TEXT)}
