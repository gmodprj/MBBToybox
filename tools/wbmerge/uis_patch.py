"""Universal Item Shop 생성기(빌드 12단계, docs/uis-design.md). 11단계 출력 모듈의 txt에 전체 아이템 상점을 붙인다.

사용: py -I -X utf8 uis_patch.py <입력 모듈> <출력 폴더> [--log <로그 json>]

- 치트 메뉴 'Find an item'과 같은 방식: 병종 trp_find_item_cheat의 인벤토리에 한 쪽(최대 96개)을 채우고
  엔진 거래 화면(change_screen_trade)을 연다. 구매·가격·골드·인벤토리는 엔진과 기존 가격 스크립트가 처리한다.
- 새 전역 변수·단순 트리거는 만들지 않는다. 화면 상태는 trp_find_item_cheat의 슬롯 200~215에 둔다
  (pandol 인벤토리 정렬이 슬롯 0~19를 씀, 2026-11-25 실측). 검색어는 문자열 레지스터 s70에 두고 슬롯 207(검색어 있음)로 표시한다.
  이 병종은 번역 이름이 있어 troop_set_name·복수형 이름으로 보관하면 엔진이 번역 이름을 돌려준다(2026-11-25 게임 내 실측).
  s70은 세이브에 남지 않으므로 게임을 다시 불러오면 검색어는 비워진 것으로 본다.
- 거래하는 동안 $g_encountered_party를 p_temp_party로 바꿔, 직전 마을의 무역품 시세가 적용되거나 오르지 않게 한다.
  거래 화면에서 돌아오면 menu_uis_main의 메뉴 연산(uis_after_trade)이 되돌리고 병종 인벤토리·골드를 비운다.
- 기존 레코드는 menu_camp_action에 옵션 하나(mno_action_uis, 'mno_action_retire' 앞)만 바뀐다.
- 새 레코드(목록 끝): 스크립트 uis_init·uis_match·uis_count·uis_fill·uis_after_trade, 메뉴 menu_uis_main,
  화면 prsnt_uis_main, 빠른 문자열 qstr_uis_*.
- 게임 Modules 아래로는 출력하지 않는다.
"""
import argparse
import json
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from wbfmt import read_lines, write_lines, load_names, parse_block, block_tokens  # noqa: E402
from port_items import split_tail, PortError, KINDS  # noqa: E402
from pf_settings import txt, font_ok  # noqa: E402
from pf_hooks import assemble  # noqa: E402

T = 'trp_find_item_cheat'
TEMP_PARTY = 'p_temp_party'
PER = 96                                   # 치트 메뉴와 같은 한 쪽 크기(거래 상대 인벤토리)
SLOT = dict(cat=200, page=201, total=202, uniq=203, restore=204, saved=205, init=206, hasq=207)
QREG = 70                                  # 검색어 문자열 레지스터(기존 스크립트·화면의 문자열·오버레이 연산이 쓰지 않는 번호, 시험에서 확인)
OV = dict(cat=210, uniq=211, box=212, find=213, clear=214, close=215)
INIT_VERSION = 1
ITP_UNIQUE = 0x1000
COLS, ROW_H = 3, 24
ELSE = 'else_try_begin'

# 분류(PCTF EQ_GROUPS 11개 + 무역품·책과 기타). 'other'는 위 분류에 없는 유형 전부.
CATS = [('전체', None), ('한손 무기', (2,)), ('양손 무기', (3,)), ('폴암', (4,)), ('방패', (7,)), ('활과 화살', (8, 5)),
        ('석궁과 볼트', (9, 6)), ('투척과 총기', (10, 16, 17, 18)), ('머리', (12,)), ('몸통', (13,)), ('손과 발', (15, 14)),
        ('말', (1,)), ('무역품', (11,)), ('책과 기타', 'other')]
LISTED = sorted({t for _, ts in CATS if isinstance(ts, tuple) for t in ts})
SCOPES = ['모든 아이템', '고유 장비만']
NEW_SCRIPTS = ('uis_init', 'uis_match', 'uis_count', 'uis_fill', 'uis_after_trade')
MENU, PRSNT, ENTRY, ANCHOR, CAMP_ACTION = 'menu_uis_main', 'prsnt_uis_main', 'mno_action_uis', 'mno_action_retire', 'menu_camp_action'

TEXTS = [('title', '{!}전체 아이템 상점   소지금 {reg2}'),
         ('cat_label', '{!}분류'), ('scope_label', '{!}범위'),
         ('search_hint', '{!}이름 검색: 글자를 넣고 이름 찾기를 누르세요'),
         ('find', '{!}이름 찾기'), ('clear', '{!}지우기'), ('close', '{!}닫기'),
         ('result', '{!}결과 {reg3}개, {reg4} / {reg5} 쪽 (한 쪽 최대 96개). 닫은 뒤 메뉴에서 거래 화면을 여세요'),
         ('none', '{!}조건에 맞는 아이템이 없습니다'),
         ('name', '{!}{s1}'), ('no_query', '{!}없음')]
TEXTS += [(f'cat{j}', '{!}' + c[0]) for j, c in enumerate(CATS)]
TEXTS += [(f'scope{j}', '{!}' + s) for j, s in enumerate(SCOPES)]
MENU_TEXT = ('{!}전체 아이템 상점^분류: {s1}, {s3}^검색어: {s2}^결과 {reg1}개, {reg2} / {reg3} 쪽^소지금 {reg4}'
             '^거래 화면에서 산 물건은 기존 상점과 같은 가격으로 바로 인벤토리에 들어갑니다.')
OPTIONS = [('trade', '{!}거래 화면 열기 (이 쪽)'), ('filter', '{!}분류와 검색 바꾸기'),
           ('prev', '{!}이전 쪽'), ('next', '{!}다음 쪽'), ('back', '{!}돌아가기')]
ENTRY_TEXT = '{!}전체 아이템 상점'


def excluded_ranges(item_names):
    """목록에서 뺄 아이템 구간 [시작, 끝): 0번(itm_no_item)과 튜토리얼·연습용(PCTF와 같은 기준)."""
    out = []
    for i, name in enumerate(item_names):
        if i == 0 or 'tutorial' in name or 'practice' in name:
            if out and out[-1][1] == i:
                out[-1][1] = i + 1
            else:
                out.append([i, i + 1])
    return [tuple(x) for x in out]


def py_match(i, itype, name, unique, cat, uniq_only, query, excl):
    """uis_match와 같은 규칙(시험용). name은 화면 이름, query는 검색어(대소문자 무시 부분 일치)."""
    if any(a <= i < b for a, b in excl):
        return False
    ts = CATS[cat][1]
    if ts == 'other':
        if itype in LISTED:
            return False
    elif ts is not None and itype not in ts:
        return False
    if uniq_only and not unique:
        return False
    return not query or query.lower() in name.lower()


def s(*a):
    return ' '.join(str(x) for x in a)


def match_ops(excl):
    """uis_match(item, 검색 여부) → reg0 = 1/0. 검색어는 s9에 미리 둔다."""
    ops = ['store_script_param_1 :l0', 'store_script_param_2 :l5', 'assign reg0 0', 'try_begin']
    ops += [s('!is_between', ':l0', a, b) for a, b in excl]
    ops += [s('troop_get_slot', ':l1', T, SLOT['cat']), 'item_get_type :l2 :l0', 'assign :l3 0',
            'try_begin', 'eq :l1 0', 'assign :l3 1']
    for j, (_, ts) in enumerate(CATS):
        if ts is None:
            continue
        if ts == 'other':       # 일단 맞음으로 두고, 다른 분류에 있는 유형이면 되돌린다
            ops += [ELSE, f'eq :l1 {j}', 'assign :l3 1']
            for t in LISTED:
                ops += ['try_begin', f'eq :l2 {t}', 'assign :l3 0', 'end_try']
            continue
        for t in ts:
            ops += [ELSE, f'eq :l1 {j}', f'eq :l2 {t}', 'assign :l3 1']
    ops += ['end_try', 'eq :l3 1',
            'try_begin', s('troop_slot_eq', T, SLOT['uniq'], 1), s('!item_has_property', ':l0', ITP_UNIQUE), 'assign :l3 0', 'end_try',
            'eq :l3 1',
            'try_begin', 'eq :l5 1', 'str_store_item_name 8 :l0', '!str_contains 8 9 1', 'assign :l3 0', 'end_try',
            'eq :l3 1', 'assign reg0 1', 'end_try']
    return ops


def build(src, out):
    so, oo = os.path.normcase(os.path.abspath(src)), os.path.normcase(os.path.abspath(out))
    if oo == so or oo.startswith(so + os.sep) or os.sep + 'modules' + os.sep in oo:
        raise PortError(f'출력 폴더가 입력 안이거나 게임 Modules 아래다: {out}')
    os.makedirs(out, exist_ok=True)
    for f in os.listdir(src):
        if f.endswith('.txt'):
            shutil.copyfile(os.path.join(src, f), os.path.join(out, f))
    N = load_names(out)
    if MENU in N['menu'] or PRSNT in N['prsnt'] or 'uis_match' in N['script']:
        raise PortError('이미 UIS가 적용된 입력이다')
    for kind, name in (('trp', T), ('p', TEMP_PARTY), ('menu', CAMP_ACTION), ('var', 'g_encountered_party'), ('trp', 'trp_player')):
        if name not in N[kind]:
            raise PortError(f'입력에 {name}이 없다')
    n_items = len(N['itm']); excl = excluded_ranges(N['itm'])
    bad = [t for _, t in TEXTS + OPTIONS + [('', MENU_TEXT), ('', ENTRY_TEXT)] if not font_ok(t)]
    if bad:
        raise PortError(f'글꼴에 없는 문자: {bad}')

    # ---- 새 이름을 이름표 끝에 붙여 기호 조립에 쓴다
    Q = read_lines(os.path.join(out, 'quick_strings.txt')); qb, qt = split_tail(Q); qbase = int(qb[0].strip())
    if qbase != len(N['qstr']):
        raise PortError('quick_strings.txt 개수가 이름표와 다르다')
    amod = type('M', (), {})(); amod.kinds = dict(KINDS); amod.N = {k: list(v) for k, v in N.items()}
    amod.N['qstr'] += [f'qstr_uis_{k}' for k, _ in TEXTS]
    amod.N['script'] += list(NEW_SCRIPTS)
    amod.N['menu'] += [MENU]
    amod.N['prsnt'] += [PRSNT]
    asm = lambda lines, where: assemble(lines, amod, where)

    # ---- 빠른 문자열
    qb[0] = qb[0].replace(qb[0].strip(), str(qbase + len(TEXTS)))
    write_lines(os.path.join(out, 'quick_strings.txt'), qb + [f'qstr_uis_{k} {txt(t)}' for k, t in TEXTS] + [''] * max(qt, 1))

    # ---- 스크립트
    load_query = ['assign :l9 0', 'try_begin', s('troop_slot_eq', T, SLOT['hasq'], 1), f'!str_is_empty {QREG}', f'str_store_string 9 {QREG}',
                  'assign :l9 1', 'end_try']
    init = ['try_begin', s('!troop_slot_eq', T, SLOT['init'], INIT_VERSION),
            s('troop_set_slot', T, SLOT['cat'], 0), s('troop_set_slot', T, SLOT['page'], 0), s('troop_set_slot', T, SLOT['uniq'], 0),
            s('troop_set_slot', T, SLOT['hasq'], 0), f'str_clear {QREG}',
            s('troop_set_slot', T, SLOT['init'], INIT_VERSION), 'end_try']
    count = load_query + ['assign :l0 0', f'try_for_range :l2 1 {n_items}', 'call_script uis_match :l2 :l9',
                          'try_begin', 'eq reg0 1', 'val_add :l0 1', 'end_try', 'end_try',
                          s('troop_set_slot', T, SLOT['total'], ':l0'),
                          # 쪽 범위를 결과에 맞춘다: 0 <= page <= (total-1)/96
                          f'store_add :l1 :l0 {PER - 1}', f'val_div :l1 {PER}', 'val_sub :l1 1', 'val_max :l1 0',
                          s('troop_get_slot', ':l3', T, SLOT['page']), 'val_min :l3 :l1', 'val_max :l3 0',
                          s('troop_set_slot', T, SLOT['page'], ':l3'), 'assign reg0 :l0']
    page_range = [s('troop_get_slot', ':l5', T, SLOT['page']), f'store_mul :l6 :l5 {PER}', f'store_add :l7 :l6 {PER}']
    fill = load_query + [s('troop_clear_inventory', T), s('store_troop_gold', ':l8', T), s('troop_remove_gold', T, ':l8'),
                         ] + page_range + [
        'assign :l0 0', f'try_for_range :l2 1 {n_items}', 'call_script uis_match :l2 :l9',
        'try_begin', 'eq reg0 1',
        'try_begin', 'ge :l0 :l6', '!ge :l0 :l7', s('troop_add_items', T, ':l2', 1), 'end_try',
        'val_add :l0 1', 'end_try', 'end_try',
        s('troop_set_slot', T, SLOT['saved'], 'g_encountered_party'), s('troop_set_slot', T, SLOT['restore'], 1),
        s('assign', 'g_encountered_party', TEMP_PARTY),
        s('change_screen_trade', T)]
    after = ['try_begin', s('troop_slot_eq', T, SLOT['restore'], 1),
             s('troop_get_slot', 'g_encountered_party', T, SLOT['saved']), s('troop_set_slot', T, SLOT['restore'], 0),
             s('troop_clear_inventory', T), s('store_troop_gold', ':l0', T), s('troop_remove_gold', T, ':l0'), 'end_try']
    bodies = dict(uis_init=init, uis_match=match_ops(excl), uis_count=count, uis_fill=fill, uis_after_trade=after)
    SL = read_lines(os.path.join(out, 'scripts.txt')); sb, st = split_tail(SL)
    nsc = int(sb[1].strip())
    if nsc != len(N['script']):
        raise PortError('scripts.txt 개수가 이름표와 다르다')
    for n in NEW_SCRIPTS:
        sb += [f'{n} -1', ' ' + ' '.join(block_tokens(asm(bodies[n], n))) + ' ']
    sb[1] = sb[1].replace(sb[1].strip(), str(nsc + len(NEW_SCRIPTS)))
    write_lines(os.path.join(out, 'scripts.txt'), sb + [''] * max(st, 1))

    # ---- 메뉴: menu_uis_main + 캠프 행동 메뉴 진입
    blk = lambda lines, w: ' '.join(block_tokens(asm(lines, w)))
    ML = read_lines(os.path.join(out, 'menus.txt')); mb, mt = split_tail(ML)
    if int(mb[1].strip()) != len(N['menu']):
        raise PortError('menus.txt 개수가 이름표와 다르다')
    head = [s('troop_get_slot', ':l0', T, SLOT['cat'])]
    for j in range(len(CATS)):
        head += ['try_begin', f'eq :l0 {j}', f'str_store_string 1 qstr_uis_cat{j}', 'end_try']
    head += ['str_store_string 3 qstr_uis_scope0', 'try_begin', s('troop_slot_eq', T, SLOT['uniq'], 1),
             'str_store_string 3 qstr_uis_scope1', 'end_try',
             'str_store_string 2 qstr_uis_no_query', 'try_begin', s('troop_slot_eq', T, SLOT['hasq'], 1), f'!str_is_empty {QREG}',
             f'str_store_string 2 {QREG}', 'end_try']
    menu_ops = (['call_script uis_after_trade', 'call_script uis_init', 'call_script uis_count', 'assign reg1 reg0',
                 s('troop_get_slot', ':l1', T, SLOT['page']), 'store_add reg2 :l1 1',
                 f'store_add reg3 reg1 {PER - 1}', f'val_div reg3 {PER}', 'val_max reg3 1',
                 'store_troop_gold reg4 trp_player'] + head)
    has_total = [s('troop_get_slot', ':l0', T, SLOT['total']), 'gt :l0 0']
    has_prev = [s('troop_get_slot', ':l0', T, SLOT['page']), 'gt :l0 0']
    has_next = [s('troop_get_slot', ':l0', T, SLOT['page']), 'val_add :l0 1', f'val_mul :l0 {PER}',
                s('troop_get_slot', ':l1', T, SLOT['total']), 'gt :l1 :l0']
    flip = lambda d: [s('troop_get_slot', ':l0', T, SLOT['page']), f'val_add :l0 {d}', s('troop_set_slot', T, SLOT['page'], ':l0'),
                      f'jump_to_menu {MENU}']
    opt = dict(trade=(has_total, ['call_script uis_fill']), filter=([], [f'start_presentation {PRSNT}']),
               prev=(has_prev, flip(-1)), next=(has_next, flip(1)), back=([], [f'jump_to_menu {CAMP_ACTION}']))
    line = ' ' + ' '.join(f'mno_uis_{k} {blk(opt[k][0], k)} {txt(t)} {blk(opt[k][1], k)} . ' for k, t in OPTIONS)
    mb += [f'{MENU} 4096 {txt(MENU_TEXT)} none {blk(menu_ops, MENU)} {len(OPTIONS)}', line]
    mb[1] = mb[1].replace(mb[1].strip(), str(len(N['menu']) + 1))
    ca = [i for i, x in enumerate(mb) if x.split()[:1] == [CAMP_ACTION]]
    if len(ca) != 1:
        raise PortError(f'{CAMP_ACTION} 위치 {len(ca)}개')
    ca = ca[0]; h = mb[ca].split(); n_opt = int(h[-1])
    if f' {ANCHOR} ' not in ' ' + mb[ca + 1] or f' {ENTRY} ' in ' ' + mb[ca + 1]:
        raise PortError(f'{CAMP_ACTION} 옵션 구조가 예상과 다르다({ANCHOR} 없음 또는 {ENTRY} 있음)')
    mb[ca] = mb[ca][:mb[ca].rfind(h[-1])] + str(n_opt + 1)
    enter = f"{ENTRY} 0 {txt(ENTRY_TEXT)} {blk([f'jump_to_menu {MENU}'], ENTRY)} . "
    pos = mb[ca + 1].index(ANCHOR)
    mb[ca + 1] = mb[ca + 1][:pos] + enter + ' ' + mb[ca + 1][pos:]
    write_lines(os.path.join(out, 'menus.txt'), mb + [''] * max(mt, 1))

    # ---- 화면
    mesh = {n: i for i, n in enumerate(x.split()[0] for x in read_lines(os.path.join(out, 'meshes.txt')) if x.startswith('mesh_'))}
    place = lambda ov, x, y: [f'position_set_x 1 {x}', f'position_set_y 1 {y}', f'overlay_set_position {ov} 1']
    size = lambda ov, v: [f'position_set_x 2 {v}', f'position_set_y 2 {v}', f'overlay_set_size {ov} 2']
    keep = lambda k: s('troop_set_slot', T, OV[k], 'reg1')
    load = ['presentation_set_duration 999999', 'set_fixed_point_multiplier 1000', 'call_script uis_init',
            'call_script uis_count', 'assign reg3 reg0', s('troop_get_slot', ':l1', T, SLOT['page']), 'store_add reg4 :l1 1',
            f'store_add reg5 reg3 {PER - 1}', f'val_div reg5 {PER}', 'val_max reg5 1', 'store_troop_gold reg2 trp_player',
            'create_text_overlay reg1 qstr_uis_title 16', *place('reg1', 500, 690),
            'create_text_overlay reg1 qstr_uis_cat_label 0', *place('reg1', 60, 625),
            'create_combo_label_overlay reg1', keep('cat'), *place('reg1', 330, 620)]
    load += [f'overlay_add_item reg1 qstr_uis_cat{j}' for j in range(len(CATS))]
    load += [s('troop_get_slot', ':l2', T, SLOT['cat']), 'overlay_set_val reg1 :l2',
             'create_text_overlay reg1 qstr_uis_scope_label 0', *place('reg1', 560, 625),
             'create_combo_label_overlay reg1', keep('uniq'), *place('reg1', 800, 620)]
    load += [f'overlay_add_item reg1 qstr_uis_scope{j}' for j in range(len(SCOPES))]
    load += [s('troop_get_slot', ':l2', T, SLOT['uniq']), 'overlay_set_val reg1 :l2',
             'create_simple_text_box_overlay reg1', keep('box'), *place('reg1', 60, 545),
             'str_clear 9', *load_query, 'overlay_set_text reg1 9',
             'create_text_overlay reg1 qstr_uis_search_hint 0', *size('reg1', 800), *place('reg1', 60, 590),
             'create_game_button_overlay reg1 qstr_uis_find', keep('find'), *place('reg1', 450, 550),
             'create_game_button_overlay reg1 qstr_uis_clear', keep('clear'), *place('reg1', 650, 550),
             'create_text_overlay reg1 qstr_uis_result 16', *size('reg1', 900), *place('reg1', 500, 490)]
    # 현재 쪽 이름 미리보기(최대 96개, 3열 스크롤)
    load += ['try_begin', 'eq reg3 0', 'create_text_overlay reg1 qstr_uis_none 16', *place('reg1', 500, 300),
             ELSE,
             'str_clear 0', 'create_text_overlay reg1 0 8192', *place('reg1', 40, 100),
             'position_set_x 1 920', 'position_set_y 1 360', 'overlay_set_area_size reg1 1', 'set_container_overlay reg1',
             *load_query, *page_range,
             # 이 쪽의 줄 수 = ceil(min(96, total - start) / 3)
             'store_sub :l10 reg3 :l6', f'val_min :l10 {PER}', f'store_add :l11 :l10 {COLS - 1}', f'val_div :l11 {COLS}',
             'assign :l0 0', 'assign :l12 0', f'try_for_range :l2 1 {n_items}', 'call_script uis_match :l2 :l9',
             'try_begin', 'eq reg0 1',
             'try_begin', 'ge :l0 :l6', '!ge :l0 :l7',
             f'store_div :l13 :l12 {COLS}', f'store_mod :l14 :l12 {COLS}',
             'store_sub :l15 :l11 :l13', 'val_sub :l15 1', f'val_mul :l15 {ROW_H}',
             'store_mul :l16 :l14 300', 'val_add :l16 10',
             'str_store_item_name 1 :l2', 'create_text_overlay reg1 qstr_uis_name 0', *size('reg1', 800),
             'position_set_x 1 :l16', 'position_set_y 1 :l15', 'overlay_set_position reg1 1',
             'val_add :l12 1', 'end_try',
             'val_add :l0 1', 'end_try', 'end_try',
             'set_container_overlay -1', 'end_try',
             'create_game_button_overlay reg1 qstr_uis_close', keep('close'), *place('reg1', 500, 30)]
    close = ['presentation_set_duration 0', f'jump_to_menu {MENU}']
    run = ['try_begin', 'key_clicked 1'] + close + ['end_try']
    reload_ = ['call_script uis_count', f'start_presentation {PRSNT}']
    ov = lambda k: s('troop_get_slot', ':l2', T, OV[k])
    ev = ['store_trigger_param_1 :l0', 'store_trigger_param_2 :l1',
          'try_begin', ov('cat'), 'eq :l0 :l2', s('troop_set_slot', T, SLOT['cat'], ':l1'), s('troop_set_slot', T, SLOT['page'], 0), *reload_,
          ELSE, ov('uniq'), 'eq :l0 :l2', s('troop_set_slot', T, SLOT['uniq'], ':l1'), s('troop_set_slot', T, SLOT['page'], 0), *reload_,
          ELSE, ov('box'), 'eq :l0 :l2', f'str_store_string {QREG} 0', s('troop_set_slot', T, SLOT['hasq'], 1),
          'try_begin', 'str_is_empty 0', s('troop_set_slot', T, SLOT['hasq'], 0), 'end_try',
          ELSE, ov('find'), 'eq :l0 :l2', s('troop_set_slot', T, SLOT['page'], 0), *reload_,
          ELSE, ov('clear'), 'eq :l0 :l2', f'str_clear {QREG}', s('troop_set_slot', T, SLOT['hasq'], 0),
          s('troop_set_slot', T, SLOT['page'], 0), *reload_,
          ELSE, ov('close'), 'eq :l0 :l2', *close,
          'end_try']
    Pl = read_lines(os.path.join(out, 'presentations.txt')); pb, pt = split_tail(Pl)
    pid = len(N['prsnt'])
    if int(pb[1].strip()) != pid:
        raise PortError('presentations.txt 개수가 이름표와 다르다')
    pb[1] = pb[1].replace(pb[1].strip(), str(pid + 1))
    line_of = lambda iv, lines, w: f'{iv}  ' + ' '.join(block_tokens(asm(lines, w))) + ' '
    pb += ['', f'{PRSNT} 0 {mesh["mesh_load_window"]} 3', line_of('-60.000000', load, 'load'),
           line_of('-61.000000', run, 'run'), line_of('-62.000000', ev, 'event')]
    write_lines(os.path.join(out, 'presentations.txt'), pb + [''] * max(pt, 1))
    return dict(items=n_items, excluded=excl, scripts=list(NEW_SCRIPTS), menu=MENU, prsnt=PRSNT, entry=f'{CAMP_ACTION}.{ENTRY}',
                camp_action_options=n_opt + 1, qstr=len(TEXTS), slots=SLOT, overlay_slots=OV)


def main():
    a = argparse.ArgumentParser()
    a.add_argument('src'); a.add_argument('out'); a.add_argument('--log')
    o = a.parse_args()
    try:
        log = build(o.src, o.out)
    except PortError as e:
        print('중단:', e); sys.exit(1)
    print(f'  UIS: 아이템 {log["items"]}개(제외 구간 {log["excluded"]}), 스크립트 {len(log["scripts"])}개, 메뉴 {log["menu"]}, '
          f'화면 {log["prsnt"]}, 진입 {log["entry"]}(옵션 {log["camp_action_options"]}개), 빠른 문자열 {log["qstr"]}개')
    if o.log:
        with open(o.log, 'w', encoding='utf-8') as f:
            json.dump(log, f, ensure_ascii=False, indent=1)


if __name__ == '__main__':
    main()
