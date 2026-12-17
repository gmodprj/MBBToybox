"""Complete 26단계. 기사단 지도 깃발. 입력 모듈과 다른 출력 폴더만 사용한다."""
from pathlib import Path
import sys
from types import SimpleNamespace

sys.path.insert(0, str(Path(__file__).resolve().parent))
import order_banner_assets as assets
import order_banner_ui as ui
import oso_const as oso
from order_banner_ui import CHOICE, PREVIOUS, DISPLAY, faction
from camp_menu import opt_line, parse_opts
from pf_hooks import assemble, find, sym
from pf_settings import font_ok, txt
from port_items import KINDS, PortError
from wbfmt import block_tokens, load_names, parse_block, read_lines, write_lines

FIRST, END = 'fac_dragon_knights', 'fac_player_knights'
SH = 'p_snake_stronghold'
PAGES = [f'menu_ob_{p}' for p in range(4)]
CAMP = 'menu_camp_mods'
CAMP_FROM = 2  # SET_FROM 0 모드 옵션, 1 요새, 2 야영지 모드 기능
def scripts(base):
    # 주기 갱신과 생성 훅은 호출자의 reg0 등 결과를 보존한다.
    valid = f'is_between :l1 {FIRST} {END}'
    icon = [f'store_sub :l2 :l1 {FIRST}', f'val_add :l2 {base}']
    set_flag = [*icon, 'party_get_banner_icon :l3 :l0', 'try_begin', '!eq :l3 :l2',
                'party_set_banner_icon :l0 :l2', 'end_try']
    clear = [f'troop_set_slot trp_player {CHOICE} 0', f'troop_set_slot trp_player {PREVIOUS} 0']
    allowed = ['assign :l10 0', 'assign :l6 0', 'assign :l4 0', 'try_begin', valid,
               'troop_get_slot :l5 trp_player 162', 'store_relation :l6 fac_player_faction :l1',
               'try_begin', 'ge :l6 80', 'assign :l4 1',
               'end_try', 'try_begin', 'is_between :l5 trp_dragon_knight trp_player_knight',
               'store_faction_of_troop :l7 :l5', 'eq :l7 :l1', 'assign :l10 1', 'assign :l4 1', 'end_try', 'end_try']
    # -1은 현재 선택 재검사, 0은 해제, 나머지는 직접 선택한 기사단.
    player = ['store_script_param_1 :l0', f'troop_get_slot :l8 trp_player {CHOICE}',
              'assign :l1 :l0', 'try_begin', 'eq :l0 -1', 'assign :l1 :l8', 'end_try',
              *allowed, 'try_begin', 'eq :l4 1',
              'try_begin', 'eq :l8 0', 'party_get_banner_icon :l9 p_main_party',
              f'troop_set_slot trp_player {PREVIOUS} :l9', 'end_try',
              f'troop_set_slot trp_player {CHOICE} :l1', 'assign :l0 p_main_party', *set_flag,
              'else_try_begin', 'gt :l0 0', 'display_message qstr_ob_denied',
              'else_try_begin', 'gt :l8 0', f'troop_get_slot :l9 trp_player {PREVIOUS}',
              'party_set_banner_icon p_main_party :l9', *clear, 'end_try']
    # 일반 깃발은 첫 변경 때만 +1로 저장한다. 기존 b2의 전용 기는 이전 기로 저장하지 않는다.
    end = base + len(assets.ORDERS)
    sync = ['store_script_param_1 :l0', 'store_script_param_2 :l1', 'party_get_banner_icon :l3 :l0',
            'try_begin', valid, *icon, '!eq :l2 :l3',
            'try_begin', f'!is_between :l3 {base} {end}', 'store_add :l4 :l3 1',
            'party_set_slot :l0 906 :l4', 'end_try', 'party_set_banner_icon :l0 :l2',
            'else_try_begin', f'!{valid}', f'is_between :l3 {base} {end}',
            'party_get_slot :l4 :l0 906', 'val_sub :l4 1', 'val_max :l4 0',
            'party_set_banner_icon :l0 :l4', 'party_set_slot :l0 906 0', 'end_try']
    # 최종 보고가 끝난 단일 요새. 의뢰 기사와 점유 세력이 갈라진 세이브는 제외한다.
    owner = ['assign :l1 0', 'try_begin', f'party_is_active {SH}',
             'quest_slot_eq qst_order_grandmaster 11 6', f'store_faction_of_party :l2 {SH}',
             f'is_between :l2 {FIRST} {END}', 'faction_slot_eq :l2 72 7',
             'quest_get_slot :l3 qst_order_grandmaster 6',
             'is_between :l3 trp_dragon_knight trp_player_knight',
             'store_faction_of_troop :l4 :l3', 'eq :l2 :l4', 'assign :l1 :l2', 'end_try']
    stronghold = ['try_begin', f'party_is_active {SH}', *owner, f'call_script ob_sync {SH} :l1', 'end_try']
    guard = ['store_script_param_1 :l0', 'try_begin', 'gt :l0 p_parties_end', 'party_is_active :l0']
    own = [*guard, *owner, 'call_script ob_sync :l0 :l1', 'end_try']
    # 지부에서 생성한 왕국 소속 부대만 기원을 기록한다. 새로 생긴 부대의 슬롯은 0이다.
    origin = [*guard, 'store_script_param_2 :l2', 'is_between :l2 trp_dragon_knight trp_player_knight',
              'store_faction_of_party :l3 :l0', 'is_between :l3 fac_player_supporters_faction fac_kingdoms_end',
              'store_faction_of_troop :l1 :l2', valid, 'party_set_slot :l0 907 :l1',
              'party_set_slot :l0 908 :l3', 'call_script ob_sync :l0 :l1', 'end_try']
    owned = ('pt_oso_patrol', 'pt_stronghold_patrol', 'pt_omcs_army')
    skip = ('pt_hero_party', 'pt_kingdom_hero_party', 'pt_merchant_caravan', 'pt_kingdom_caravan_party',
            'pt_militia', 'pt_patrol_party')
    field = [*guard, 'party_get_template_id :l4 :l0',
             *[f'!eq :l4 {p}' for p in owned],  # 본부 부대는 바로 이어지는 OMCS 순회에서 처리
             'store_faction_of_party :l1 :l0', 'party_get_slot :l9 :l0 907',
             'try_begin', 'gt :l9 0', 'try_begin', 'eq :l4 pt_errant_knights',
             'party_slot_eq :l0 908 :l1', 'else_try_begin', 'party_set_slot :l0 907 0',
             'party_set_slot :l0 908 0', 'assign :l9 0', 'end_try', 'end_try',
             'try_begin', *[f'or:eq :l4 {p}' for p in skip[:-1]], f'eq :l4 {skip[-1]}', 'assign :l1 0',
             'else_try_begin', valid, 'assign :l1 :l1',
             'else_try_begin', 'eq :l4 pt_errant_knights',
             'is_between :l1 fac_player_supporters_faction fac_kingdoms_end',
             'try_begin', f'is_between :l9 {FIRST} {END}', 'assign :l1 :l9', 'else_try_begin',
             'party_get_num_companion_stacks :l5 :l0', 'assign :l1 0',
             'try_for_range :l6 0 :l5', 'party_stack_get_troop_id :l7 :l0 :l6',
             'try_begin', 'is_between :l7 trp_dragon_knight trp_player_knight',
             'store_sub :l8 :l7 trp_dragon_knight',
             'else_try_begin', 'is_between :l7 trp_dragon_drake trp_player_sergeant',
             'store_sub :l8 :l7 trp_dragon_drake',
             'else_try_begin', 'assign :l8 -1', 'end_try',
             'ge :l8 0', f'val_add :l8 {FIRST}',
             'try_begin', 'eq :l1 0', 'assign :l1 :l8',
             'else_try_begin', '!eq :l1 :l8', 'assign :l1 -1', 'end_try',
             'end_try', 'end_try', 'else_try_begin', 'assign :l1 0', 'end_try',
             'call_script ob_sync :l0 :l1', 'end_try']
    return {'ob_player': player, 'ob_stronghold': stronghold, 'ob_normal': clear,
            'ob_field': field, 'ob_owned': own,
            'ob_status': ['store_script_param_1 :l1', *allowed, 'assign reg0 :l4',
                          'assign reg1 :l6', 'assign reg2 :l10'],
            'ob_sync': sync, 'ob_origin': origin}


def text(value):
    if not font_ok(value):
        raise PortError(f'지원하지 않는 글자: {value}')
    return txt(value)


def menus(src, out, asm):
    lines = read_lines(src / 'menus.txt')
    i = next(i for i, x in enumerate(lines) if x.startswith(CAMP + ' '))
    head = lines[i].split()
    opts = parse_opts(lines[i+1])
    if opts[-1][0] != 'mno_camp_mods_back' or int(head[-1]) != len(opts):
        raise PortError('모드 기능 메뉴 구조 변경')

    if any(o[0] in ('mno_ob_open', 'mno_ob_settings') for o in opts):
        raise PortError('야영지 기사단 항목 중복')
    command, = [j for j, o in enumerate(opts) if o[0] == 'mno_omcs_camp']
    settings = [f'troop_set_slot {oso.STORE} {oso.SET_FROM} {CAMP_FROM}',
                f'start_presentation {oso.SETTINGS}']
    opts.insert(command+1, ('mno_ob_settings', [], text(dict(oso.TEXTS)['set_title']), asm(settings), '.'))
    opts.insert(-1, ('mno_ob_open', [], text(ui.TEXT['title']), asm(ui.open_screen()), '.'))
    lines[i] = ' '.join(head[:-1] + [str(len(opts))])
    lines[i+1] = ' ' + ' '.join(map(opt_line, opts))
    # 기존 b2 메뉴 ID를 남기되 구형 즉시 적용 경로는 없앤다.
    lines[1] = str(int(lines[1]) + len(PAGES))
    for page, menu in enumerate(PAGES):
        back = (f'mno_ob_back_{page}', [], text('모드 기능으로 돌아간다.'), asm([f'jump_to_menu {CAMP}']), '.')
        lines[-1:] = [f'{menu} {head[1]} {text(ui.TEXT["title"])} none 0 1', ' '+opt_line(back), '']
    for key in ('eventide', 'dawn', 'ebony'):
        i, = [j for j,x in enumerate(lines) if f'mno_camp_minor_{key} ' in x]
        opts = parse_opts(lines[i])
        ops, = [o[3] for o in opts if o[0] == f'mno_camp_minor_{key}']
        ops.extend(asm(['call_script ob_field :l0']))
        lines[i] = ' ' + ' '.join(map(opt_line, opts))
    write_lines(out / 'menus.txt', lines)


def hooks(src, out, mod, asm, bodies):
    def after(ops, anchor, extra):
        i = find(ops, [anchor], mod.N, KINDS, '기사단 깃발') + 1
        ops[i:i] = asm(extra)

    lines = read_lines(src / 'scripts.txt')
    for name, anchor, call in [
        ('omcs_banner_all', 'party_is_active :l0', 'ob_field :l0'),
        ('oso_op_form', 'party_set_faction :l3 reg0', 'ob_owned :l3'),
        ('spawn_errant_knights', 'party_set_faction :l14 :l3', 'ob_field :l14'),
        ('spawn_renegade', 'party_set_faction :l2 fac_ebony_knights', 'ob_field :l2'),
        ('oso_gq_step', 'faction_set_slot :l9 72 7', 'ob_stronghold'),
        ('omcs_banner', None, None),
        ('pop3_heartbeat_resolve', None, None),
    ]:
        i = next(i for i, x in enumerate(lines) if x.split() == [name, '-1']) + 1
        ops, _ = parse_block(lines[i].split(), 0)
        if name == 'omcs_banner':
            if 'party_get_banner_icon :l1 p_main_party' not in [sym(o, mod.N, KINDS) for o in ops]:
                raise PortError('OMCS 깃발 구조 변경')
            ops = asm(['store_script_param_1 :l0', 'call_script ob_owned :l0'])
        elif name == 'pop3_heartbeat_resolve':
            hits = [j for j, o in enumerate(ops) if sym(o, mod.N, KINDS) == 'party_set_faction :l40 fac_dawn_knights']
            if len(hits) != 2:
                raise PortError('새벽 기사단 생성 위치 변경')
            for j in reversed(hits):
                ops[j+1:j+1] = asm(['call_script ob_field :l40'])
        else:
            after(ops, anchor, ['call_script ' + call])
            if name == 'omcs_banner_all':
                ops[:0] = asm(['call_script ob_player -1', 'call_script ob_stronghold'])
            if name == 'spawn_errant_knights':
                j = find(ops, ['party_set_flags :l14 65536 0', 'party_set_faction :l14 :l1'], mod.N, KINDS, name)
                ops[j+2:j+2] = asm(['call_script ob_origin :l14 :l2', 'call_script ob_field :l14'])
        lines[i] = ' ' + ' '.join(block_tokens(ops)) + ' '
    lines[1] = str(int(lines[1]) + len(bodies))
    for name, body in bodies.items():
        lines[-1:] = [name + ' -1', ' ' + ' '.join(block_tokens(asm(body))) + ' ', '']
    write_lines(out / 'scripts.txt', lines)

    # 왕국 소속 지부 전투단도 생성 즉시 표시한다.
    lines = read_lines(src / 'simple_triggers.txt')
    i, = [i for i, x in enumerate(lines) if ' ' + str((8 << 56) + mod.N['pt'].index('pt_errant_knights')) + ' ' in x
          and x.startswith('9.000000 ')]
    t = lines[i].split()
    ops, _ = parse_block(t, 1)
    after(ops, 'party_add_members :l8 :l4 :l20', ['call_script ob_origin :l8 :l3', 'call_script ob_field :l8'])
    lines[i] = ' '.join(t[:1] + block_tokens(ops))
    write_lines(out / 'simple_triggers.txt', lines)

    lines = read_lines(src / 'triggers.txt')
    for pt in ('pt_forest_Griffon', 'pt_forest_Griffon2'):
        marker = asm([f'spawn_around_party p_castle_20 {pt}'])[0]
        count = 0
        for i, line in enumerate(lines[2:], 2):
            if not line.strip():
                continue
            t = line.split()
            _, j = parse_block(t, 3)
            ops, end = parse_block(t, j)
            if not any(a == marker[0] and list(b) == list(marker[1]) for a,b in ops):
                continue
            after(ops, f'party_template_set_slot {pt} 101 reg0', ['call_script ob_field reg0'])
            lines[i] = ' '.join(t[:j] + block_tokens(ops) + t[end:])
            count += 1
        if count != 1:
            raise PortError(f'{pt} 생성 위치 변경')
    write_lines(out / 'triggers.txt', lines)

    lines = read_lines(src / 'conversation.txt')
    for key, anchor, call in [
        ('dlga_tavern_order_rivalry_accept:close_window', 'party_set_faction :l1 :l0', 'ob_field :l1'),
        ('dlga_order_rivalry_talk_accept:close_window', 'party_set_faction :l1 :l0', 'ob_field :l1'),
        ('dlga_start:close_window.67', 'faction_set_slot g_talk_troop_faction 72 7', 'ob_stronghold'),
        ('dlga_order_constable_patrols:order_constable_patrols_done', 'party_set_faction :l1 :l2', 'ob_owned :l1'),
    ]:
        i, = [i for i, x in enumerate(lines) if x.startswith(key + ' ')]
        t = lines[i].split()
        _, k = parse_block(t, 3)
        ops, end = parse_block(t, k+2)
        after(ops, anchor, ['call_script ' + call])
        lines[i] = ' '.join(t[:k+2] + block_tokens(ops) + t[end:])
    write_lines(out / 'conversation.txt', lines)

    lines = read_lines(src / 'presentations.txt')
    # 16단계에는 아직 없는 menu_camp_mods로 돌아가는 분기를 완료와 Esc 양쪽에 붙인다.
    at, = [i for i, x in enumerate(lines) if x.startswith(oso.SETTINGS + ' ')]
    anchor = ['try_begin', f'troop_slot_eq {oso.STORE} {oso.SET_FROM} 1',
              f'jump_to_menu {oso.MENU}', 'presentation_set_duration 0',
              'else_try_begin', f'start_presentation {oso.HOOK_PRSNT}', 'end_try']
    for offset, trigger in ((2, '-61'), (3, '-62')):
        i = at + offset
        t = lines[i].split()
        ops, end = parse_block(t, 1)
        if t[0].split('.')[0] != trigger or end != len(t):
            raise PortError('요새 설정 복귀 트리거 변경')
        j = find(ops, anchor, mod.N, KINDS, oso.SETTINGS) + 4
        ops[j:j] = asm(['else_try_begin', f'troop_slot_eq {oso.STORE} {oso.SET_FROM} {CAMP_FROM}',
                        f'jump_to_menu {CAMP}', 'presentation_set_duration 0'])
        lines[i] = ' '.join(t[:1] + block_tokens(ops)) + ' '
    for key, value in [('prsnt_banner_selection', ':l4'), ('prsnt_custom_banner', ':l5')]:
        i = next(i for i, x in enumerate(lines) if x.startswith(key + ' ')) + 2
        t = lines[i].split()
        ops, _ = parse_block(t, 1)
        after(ops, 'party_set_banner_icon p_main_party ' + value, ['call_script ob_normal'])
        lines[i] = ' '.join(t[:1] + block_tokens(ops))
    lines[1] = str(int(lines[1])+1)
    lines += ['', f'{ui.SCREEN} 0 {mod.mesh["mesh_load_window"]} 3']
    for trigger, block in zip((-60,-61,-62), mod.screen, strict=True):
        lines.append(f'{trigger}.000000  ' + ' '.join(block_tokens(asm(block))) + ' ')
    write_lines(out / 'presentations.txt', lines+[''])


def build(src, out):
    src, out = Path(src).resolve(), Path(out).resolve()
    if src == out or src in out.parents or 'modules' in [part.lower() for part in out.parts]:
        raise PortError('별도 작업 폴더가 필요합니다.')
    names = load_names(src)
    if names['fac'][names['fac'].index(FIRST):names['fac'].index(END)] != list(map(faction, assets.ORDERS)):
        raise PortError('기사단 세력 순서 변경')
    for begin, end in [('trp_dragon_knight', 'trp_player_knight'), ('trp_dragon_drake', 'trp_player_sergeant')]:
        if names['trp'].index(end) - names['trp'].index(begin) != len(assets.ORDERS):
            raise PortError('기사단 병종 범위 변경')
    if PAGES[0] in names['menu'] or 'ob_player' in names['script'] or set(DISPLAY) != set(assets.ORDERS):
        raise PortError('중복 적용 또는 기사단 목록 오류')
    out.mkdir(parents=True)
    first, mesh = assets.build(src, out)
    screen = ui.presentation(mesh)
    names['prsnt'].append(ui.SCREEN)
    bodies = scripts(first)
    strings = {'default': '일반 깃발', 'denied': '이 기사단에 가입하거나 우호도를 80 이상으로 올리십시오.', **assets.ORDERS, **ui.TEXT}
    quick = read_lines(src / 'quick_strings.txt')
    quick[0] = str(int(quick[0]) + len(strings))
    for key, label in strings.items():
        name = 'qstr_ob_' + key
        names['qstr'].append(name)
        quick.insert(-1, name + ' ' + text(label))
    write_lines(out / 'quick_strings.txt', quick)
    names['script'].extend(bodies)
    names['menu'].extend(PAGES)
    mod = SimpleNamespace(N=names, kinds=KINDS, mesh=mesh, screen=screen)
    def asm(lines):
        return assemble(lines, mod, 'order_banners')
    hooks(src, out, mod, asm, bodies)
    menus(src, out, asm)
    print(f'기사단 깃발 {len(assets.ORDERS)}개, 지도 아이콘 시작 {first}')


if __name__ == '__main__':
    build(*sys.argv[1:])
