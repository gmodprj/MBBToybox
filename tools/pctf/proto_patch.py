"""PCTF 저장 구조 프로토타입 패치.

Complete의 컴파일 txt를 출력 폴더로 복사한 뒤 시험용 병종 4개, 스크립트 2개, 메뉴 1개,
Presentation 1개, 빠른 문자열을 각 목록 끝에 추가한다. 입력 폴더는 바꾸지 않는다.
모든 ID는 이름으로 찾으므로 재빌드 뒤에도 다시 적용할 수 있다.

실행: py -I -X utf8 tools/pctf/proto_patch.py <Complete 폴더> <출력 폴더>
"""
import os
import re
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'wbmerge'))
from wbfmt import _PROTECT, load_names, read_lines, write_lines  # noqa: E402

HEADERS = os.path.join(HERE, '..', 'wbmerge', 'third_party', 'wreck')
FILES = ('troops.txt', 'scripts.txt', 'menus.txt', 'presentations.txt', 'quick_strings.txt')
TAG = dict(reg=1, trp=5, party=9, menu=12, script=13, mesh=20, prsnt=21, qstr=22, tab=24)
GUARANTEE = 0x00100000 | 0x00200000 | 0x00400000 | 0x02000000   # 장화·갑옷·투구·방패
DATA_MARK, POOL_MARK = 12345, 777
SLOT_BOX, SLOT_BUTTON, SLOT_DATA = 0, 1, 7
SLOT_LOADS, SLOT_NAME_SAVED, SLOT_ITEM_COUNT, SLOT_ITEMS = 6, 8, 9, 10   # 데이터 병종 슬롯
SLOT_POOL = 1000
EK_BODY, EK_FOOT = 5, 6     # header_items.py의 착용 칸 번호
# WSE2 SDK header_operations_addon.py
WSE_DICT = dict(dict_create=3200, dict_free=3201, dict_load_file=3202, dict_save=3204,
                dict_get_str=3210, dict_set_str=3212)


def tagged(kind, i):
    return (TAG[kind] << 56) | i


def reg(i):
    return tagged('reg', i)


def txt(s):
    """UTF-8 문자열을 txt 도구의 내부 표현으로 바꾼다. 공백은 밑줄이 된다."""
    return s.replace(' ', '_').encode('utf-8').decode('latin-1').translate(_PROTECT)


def load_opcodes():
    src = open(os.path.join(HEADERS, 'header_operations.py'), encoding='utf-8', errors='replace').read()
    return {m.group(1): int(m.group(2)) for m in re.finditer(r'^(\w+)\s*=\s*(\d+)\b', src, re.M)}


def block(ops):
    out = [str(len(ops))]
    for op in ops:
        out += [str(op[0]), str(len(op) - 1)] + [str(a) for a in op[1:]]
    return ' '.join(out)


def troop_record(tid, name, plural, flags, faction, upg, inv_pairs, attrs, tpl, items):
    inv = []
    for k in range(inv_pairs):
        inv += [str(items[k]) if k < len(items) else '-1', '0']
    return [
        f'{tid} {name} {plural} 0 {flags} 0 0 {faction} {upg[0]} {upg[1]}',
        '  ' + ' '.join(inv) + ' ',
        '  ' + ' '.join(str(a) for a in attrs),
        tpl[3], tpl[4], tpl[5],
    ]


def patch(d):
    names = load_names(d)
    if any('pctf' in n for k in ('trp', 'script', 'menu', 'prsnt', 'qstr') for n in names[k]):
        raise SystemExit('이미 PCTF가 적용된 입력이다. 백업 원본에서 다시 실행할 것.')
    if 'wse_savegame_loaded' in names['script']:
        raise SystemExit('wse_savegame_loaded가 이미 있다. 기존 스크립트와 병합이 필요하다.')
    o = load_opcodes()
    o.update(WSE_DICT)
    need = ('troop_equip_items val_add store_add gt call_script try_begin try_end else_try try_for_range eq ge assign display_message jump_to_menu '
            'party_add_members party_get_num_companion_stacks party_stack_get_troop_id party_add_xp_to_stack '
            'troop_set_name troop_set_plural_name troop_set_attribute troop_set_skill troop_set_proficiency '
            'troop_clear_inventory troop_add_item troop_set_slot troop_get_slot troop_get_inventory_slot '
            'store_attribute_level str_store_troop_name str_store_item_name str_store_string '
            'start_presentation presentation_set_duration set_fixed_point_multiplier position_set_x position_set_y '
            'overlay_set_position overlay_set_text create_text_overlay create_simple_text_box_overlay '
            'create_game_button_overlay store_trigger_param_1').split()
    missing = [n for n in need if n not in o]
    if missing:
        raise SystemExit(f'연산 번호 없음: {missing}')

    itm = {n: i for i, n in enumerate(names['itm'])}
    trp = {n: i for i, n in enumerate(names['trp'])}
    skills = [ln.split()[0] for ln in read_lines(os.path.join(d, 'skills.txt'))[1:] if ln.strip()]
    power_strike = skills.index('skl_power_strike')
    main_party = names['p'].index('p_main_party')

    # 병종
    T = read_lines(os.path.join(d, 'troops.txt'))
    base = int(T[1])
    if base != len(names['trp']) or T[-1] != '':
        raise SystemExit('troops.txt 구조가 예상과 다르다.')
    k = T.index(next(x for x in T if x.startswith('trp_farmer ')))
    tpl = T[k:k + 6]
    pairs = len(tpl[1].split()) // 2
    data, t1, t2a, t2b = base, base + 1, base + 2, base + 3
    gear = lambda *a: [itm[x] for x in a]
    records = [
        troop_record('trp_pctf_data_0', 'PCTF_Data', 'PCTF_Data', 16, 0, (0, 0), pairs, (5, 5, 5, 5, 1), tpl, []),
        troop_record('trp_pctf_proto_t1', 'PCTF_Recruit', 'PCTF_Recruits', GUARANTEE, 1, (t2a, t2b), pairs,
                     (9, 9, 6, 6, 5), tpl, gear('itm_hide_boots', 'itm_spear')),
        troop_record('trp_pctf_proto_t2a', 'PCTF_Footman', 'PCTF_Footmen', GUARANTEE, 1, (0, 0), pairs,
                     (14, 12, 6, 6, 12), tpl, gear('itm_leather_boots', 'itm_haubergeon', 'itm_sword_medieval_a')),
        troop_record('trp_pctf_proto_t2b', 'PCTF_Spearman', 'PCTF_Spearmen', GUARANTEE, 1, (0, 0), pairs,
                     (12, 14, 6, 6, 12), tpl, gear('itm_leather_boots', 'itm_haubergeon', 'itm_spear')),
    ]
    T = T[:-1]
    for r in records:
        T += [''] + r
    T += ['']
    T[1] = str(base + len(records))

    # 빠른 문자열
    Q = read_lines(os.path.join(d, 'quick_strings.txt'))
    qbase = int(Q[0])
    if Q[-1] != '':
        raise SystemExit('quick_strings.txt 구조가 예상과 다르다.')
    q_text = {
        'name': '{!}편집된 신병',
        'applied': '{!}PCTF 편집 적용 완료',
        'added': '{!}PCTF 시험 병종 5명 추가, 승급 XP 지급',
        'report': '{!}PCTF {s1} / STR {reg1} / 데이터 {reg2} / 병종 슬롯 {reg3} / 첫 물품 {s2} / 로드 훅 {reg4}',
        'none': '{!}없음',
        'title': '{!}시험 병종 이름 입력',
        'done': '{!}확인',
        'names': '{!}이름 저장 A 영웅 {s3} / B 사전 {s4}',
        'reloaded': '{!}PCTF 로드 재적용 실행',
        'dictfile': 'pctfproto',     # 밑줄·공백 없는 파일 이름과 키
        'dictkey': 'name1',
        'equip': '{!}착용 칸 몸통 {s5} / 발 {s6}',
    }
    qid = {}
    Q = Q[:-1]
    for j, (key, val) in enumerate(q_text.items()):
        qid[key] = tagged('qstr', qbase + j)
        Q.append(f'qstr_pctf_{key} {txt(val)}')
    Q.append('')
    Q[0] = str(qbase + len(q_text))

    T1, DATA = tagged('trp', t1), tagged('trp', data)

    # 스크립트
    S = read_lines(os.path.join(d, 'scripts.txt'))
    sbase = int(S[1])
    if sbase != len(names['script']) or S[-1] != '':
        raise SystemExit('scripts.txt 구조가 예상과 다르다.')
    s_apply, s_report = tagged('script', sbase), tagged('script', sbase + 1)
    s_store = tagged('script', sbase + 2)
    edit_items = gear('itm_mail_chausses', 'itm_mail_hauberk', 'itm_nasal_helmet',
                      'itm_sword_medieval_a', 'itm_tab_shield_kite_a')
    load_dict_name = [   # 사전 파일의 이름을 s4로 읽는다.
        (o['dict_create'], reg(0)),
        (o['dict_load_file'], reg(0), qid['dictfile']),
        (o['dict_get_str'], 4, reg(0), qid['dictkey']),
        (o['dict_free'], reg(0)),
    ]
    store_ops = [   # s1의 이름을 시험 병종과 두 저장 후보에 넣는다.
        (o['troop_set_name'], T1, 1), (o['troop_set_plural_name'], T1, 1),
        (o['troop_set_name'], DATA, 1),
        (o['dict_create'], reg(0)),
        (o['dict_set_str'], reg(0), qid['dictkey'], 1),
        (o['dict_save'], reg(0), qid['dictfile']),
        (o['dict_free'], reg(0)),
        (o['troop_set_slot'], DATA, SLOT_NAME_SAVED, 1),
    ]
    loaded_ops = [
        (o['troop_get_slot'], reg(0), DATA, SLOT_LOADS),
        (o['val_add'], reg(0), 1),
        (o['troop_set_slot'], DATA, SLOT_LOADS, reg(0)),
        (o['troop_get_slot'], reg(1), DATA, SLOT_ITEM_COUNT),
        (o['try_begin'],),
        (o['gt'], reg(1), 0),
        (o['troop_clear_inventory'], T1),
        (o['try_for_range'], reg(2), 0, reg(1)),
        (o['store_add'], reg(3), reg(2), SLOT_ITEMS),
        (o['troop_get_slot'], reg(4), DATA, reg(3)),
        (o['troop_add_item'], T1, reg(4), 0),
        (o['try_end'],),
        (o['troop_equip_items'], T1),
        (o['try_end'],),
        (o['troop_get_slot'], reg(1), DATA, SLOT_NAME_SAVED),
        (o['try_begin'],),
        (o['eq'], reg(1), 1),
    ] + load_dict_name + [
        (o['troop_set_name'], T1, 4), (o['troop_set_plural_name'], T1, 4),
        (o['try_end'],),
        (o['display_message'], qid['reloaded']),
    ]
    apply_ops = [
        (o['str_store_string'], 1, qid['name']),
        (o['call_script'], s_store),
        (o['troop_set_attribute'], T1, 0, 24),
        (o['troop_set_skill'], T1, power_strike, 5),
        (o['troop_set_proficiency'], T1, 0, 180),
        (o['troop_clear_inventory'], T1),
    ] + [(o['troop_add_item'], T1, i, 0) for i in edit_items] + [(o['troop_equip_items'], T1)] + [
        (o['troop_set_slot'], DATA, SLOT_ITEMS + j, i) for j, i in enumerate(edit_items)
    ] + [
        (o['troop_set_slot'], DATA, SLOT_ITEM_COUNT, len(edit_items)),
        (o['troop_set_slot'], DATA, SLOT_DATA, DATA_MARK),
        (o['troop_set_slot'], T1, SLOT_POOL, POOL_MARK),
        (o['display_message'], qid['applied']),
    ]
    report_ops = [
        (o['str_store_troop_name'], 1, T1),
        (o['store_attribute_level'], reg(1), T1, 0),
        (o['troop_get_slot'], reg(2), DATA, SLOT_DATA),
        (o['troop_get_slot'], reg(3), T1, SLOT_POOL),
        (o['troop_get_inventory_slot'], reg(5), T1, 10),
        (o['try_begin'],),
        (o['ge'], reg(5), 0),
        (o['str_store_item_name'], 2, reg(5)),
        (o['else_try'],),
        (o['str_store_string'], 2, qid['none']),
        (o['try_end'],),
        (o['troop_get_slot'], reg(4), DATA, SLOT_LOADS),
        (o['display_message'], qid['report']),
        (o['str_store_troop_name'], 3, DATA),
        (o['str_store_string'], 4, qid['none']),
        (o['troop_get_slot'], reg(1), DATA, SLOT_NAME_SAVED),
        (o['try_begin'],),
        (o['eq'], reg(1), 1),
    ] + load_dict_name + [
        (o['try_end'],),
        (o['display_message'], qid['names']),
    ]
    for s_reg, ek_slot in ((5, EK_BODY), (6, EK_FOOT)):   # 실제 착용 칸을 표시한다.
        report_ops += [
            (o['str_store_string'], s_reg, qid['none']),
            (o['troop_get_inventory_slot'], reg(5), T1, ek_slot),
            (o['try_begin'],),
            (o['ge'], reg(5), 0),
            (o['str_store_item_name'], s_reg, reg(5)),
            (o['try_end'],),
        ]
    report_ops.append((o['display_message'], qid['equip']))
    S = S[:-1] + ['pctf_proto_apply -1', ' ' + block(apply_ops) + ' ',
                  'pctf_proto_report -1', ' ' + block(report_ops) + ' ',
                  'pctf_proto_store_name -1', ' ' + block(store_ops) + ' ',
                  'wse_savegame_loaded -1', ' ' + block(loaded_ops) + ' ', '']
    S[1] = str(sbase + 4)

    # Presentation
    P = read_lines(os.path.join(d, 'presentations.txt'))
    pbase = int(P[1])
    if pbase != len(names['prsnt']) or P[-1] != '':
        raise SystemExit('presentations.txt 구조가 예상과 다르다.')
    mesh = next(x for x in P if x.startswith('prsnt_name_party ')).split()[2]
    place = lambda ov, x, y: [(o['position_set_x'], 1, x), (o['position_set_y'], 1, y),
                              (o['overlay_set_position'], ov, 1)]
    load = [(o['set_fixed_point_multiplier'], 1000),
            (o['create_text_overlay'], reg(2), qid['title'], 16)] + place(reg(2), 500, 500) + [
        (o['create_simple_text_box_overlay'], reg(0)),
        (o['troop_set_slot'], DATA, SLOT_BOX, reg(0)),
    ] + place(reg(0), 400, 400) + [
        (o['str_store_troop_name'], 7, T1),
        (o['overlay_set_text'], reg(0), 7),
        (o['create_game_button_overlay'], reg(1), qid['done']),
        (o['troop_set_slot'], DATA, SLOT_BUTTON, reg(1)),
    ] + place(reg(1), 500, 300) + [(o['presentation_set_duration'], 999999)]
    event = [
        (o['store_trigger_param_1'], reg(0)),
        (o['troop_get_slot'], reg(1), DATA, SLOT_BOX),
        (o['troop_get_slot'], reg(2), DATA, SLOT_BUTTON),
        (o['try_begin'],),
        (o['eq'], reg(0), reg(1)),
        (o['str_store_string'], 7, 0),
        (o['else_try'],),
        (o['eq'], reg(0), reg(2)),
        (o['str_store_string'], 1, 7),
        (o['call_script'], s_store),
        (o['presentation_set_duration'], 0),
        (o['try_end'],),
    ]
    P_id = tagged('prsnt', pbase)
    P = P[:-1] + [f'prsnt_pctf_proto_name 0 {mesh} 2',
                  '-60.000000  ' + block(load) + ' ',
                  '-62.000000  ' + block(event) + ' ', '']
    P[1] = f' {pbase + 1}'

    # 메뉴
    M = read_lines(os.path.join(d, 'menus.txt'))
    mbase = int(M[1])
    if mbase != len(names['menu']) or M[-1] != '':
        raise SystemExit('menus.txt 구조가 예상과 다르다.')
    menu_new = tagged('menu', mbase)
    ca = next(i for i, x in enumerate(M) if x.startswith('menu_camp_action '))
    head = M[ca].split()
    if head[-1] != '11' or ' mno_action_retire ' not in ' ' + M[ca + 1]:
        raise SystemExit('menu_camp_action 구조가 예상과 다르다.')
    M[ca] = M[ca][:M[ca].rfind(head[-1])] + '12'
    enter = f"mno_action_pctf_proto 0 {txt('{!}PCTF 저장 시험')} {block([(o['jump_to_menu'], menu_new)])} . "
    pos = M[ca + 1].index('mno_action_retire')
    M[ca + 1] = M[ca + 1][:pos] + enter + ' ' + M[ca + 1][pos:]

    add_ops = [
        (o['party_add_members'], tagged('party', main_party), T1, 5),
        (o['party_get_num_companion_stacks'], reg(0), tagged('party', main_party)),
        (o['try_for_range'], reg(1), 0, reg(0)),
        (o['party_stack_get_troop_id'], reg(2), tagged('party', main_party), reg(1)),
        (o['eq'], reg(2), T1),
        (o['party_add_xp_to_stack'], tagged('party', main_party), reg(1), 20000),
        (o['try_end'],),
        (o['display_message'], qid['added']),
    ]
    options = [
        ('add', '{!}1. 시험 병종 추가와 승급 XP', add_ops),
        ('apply', '{!}2. 이름 능력치 장비 편집 적용', [(o['call_script'], s_apply)]),
        ('report', '{!}3. 현재 값 표시', [(o['call_script'], s_report)]),
        ('name', '{!}4. 한글 이름 입력', [(o['start_presentation'], P_id)]),
        ('back', '{!}돌아가기', [(o['jump_to_menu'], tagged('menu', names['menu'].index('menu_camp_action')))]),
    ]
    line = ' ' + ' '.join(f'mno_pctf_{a} 0 {txt(b)} {block(c)} . ' for a, b, c in options)
    M = M[:-1] + [f"menu_pctf_proto 4096 {txt('{!}PCTF 저장 구조 시험')} none 0 {len(options)}", line, '']
    M[1] = str(mbase + 1)

    write_lines(os.path.join(d, 'troops.txt'), T)
    write_lines(os.path.join(d, 'quick_strings.txt'), Q)
    write_lines(os.path.join(d, 'scripts.txt'), S)
    write_lines(os.path.join(d, 'presentations.txt'), P)
    write_lines(os.path.join(d, 'menus.txt'), M)
    print(f'완료: 병종 {base}->{base + 4}, 스크립트 {sbase}->{sbase + 4}, 메뉴 {mbase}->{mbase + 1}, '
          f'Presentation {pbase}->{pbase + 1}, 빠른 문자열 {qbase}->{qbase + len(q_text)}')


def main():
    if len(sys.argv) != 3:
        raise SystemExit(__doc__)
    src, out = map(os.path.abspath, sys.argv[1:])
    if os.sep + 'modules' + os.sep in out.lower() + os.sep:
        raise SystemExit('출력 폴더는 Modules 밖이어야 한다.')
    if os.path.exists(out):
        raise SystemExit(f'출력 폴더가 이미 있다: {out}')
    os.makedirs(out)
    for f in os.listdir(src):
        if f.endswith('.txt'):
            shutil.copy2(os.path.join(src, f), os.path.join(out, f))
    patch(out)


if __name__ == '__main__':
    main()
