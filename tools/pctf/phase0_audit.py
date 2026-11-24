"""PCTF Phase 0 Audit: 컴파일 모듈을 읽기 전용으로 분석해 CSV·JSON을 만든다.

사용: py -I -X utf8 tools/pctf/phase0_audit.py <모듈 폴더> <출력 폴더>
출력 폴더는 게임 Modules 아래를 거부한다.
"""
import collections
import csv
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, 'tools', 'wbmerge'))
from wbfmt import IDX_MASK, TAG_SHIFT, load_names, parse_block, read_lines  # noqa: E402

OPCODE_MASK = 0x3FFFFFFF
TAG_TRP, TAG_PARTY, TAG_SCRIPT, TAG_MENU, TAG_PRSNT = 5, 9, 13, 12, 21
HDR = os.path.join(ROOT, 'tools', 'wbmerge', 'third_party', 'wreck', 'header_operations.py')
HDR_TROOPS = os.path.join(ROOT, 'tools', 'wbmerge', 'third_party', 'wreck', 'header_troops.py')

SLOT_KINDS = {0: 'troop', 1: 'party', 2: 'faction', 3: 'scene', 6: 'quest', 7: 'item', 8: 'player'}
SLOT_VERBS = {500: 'set', 520: 'get', 540: 'eq', 560: 'ge'}
WATCH = ('troop_get_upgrade_troop', 'party_upgrade_with_xp', 'party_stack_upgrade',
         'party_stack_get_num_upgradeable', 'party_stack_set_num_upgradeable', 'add_xp_to_troop',
         'party_add_xp_to_stack', 'party_add_xp', 'troop_set_name', 'troop_set_plural_name',
         'troop_set_class', 'troop_raise_attribute', 'troop_raise_skill', 'troop_raise_proficiency',
         'troop_raise_proficiency_linear', 'troop_set_inventory_slot', 'troop_clear_inventory',
         'troop_equip_items', 'change_screen_buy_mercenaries', 'change_screen_exchange_members',
         'change_screen_training', 'reload_troops')
UI_OPS = ('create_text_box_overlay', 'create_simple_text_box_overlay', 'create_number_box_overlay',
          'create_slider_overlay', 'create_combo_button_overlay', 'create_combo_label_overlay',
          'create_listbox_overlay', 'set_container_overlay', 'overlay_set_container_overlay',
          'create_mesh_overlay_with_tableau_material', 'create_image_button_overlay_with_tableau_material',
          'show_troop_details', 'create_game_button_overlay', 'create_check_box_overlay')
KEY_SCRIPT = re.compile(r'upgrade|recruit|mercenar|volunteer|freelancer|knight|order|noble|companion|garrison|troop', re.I)


def load_ops():
    out = {}
    for line in open(HDR, encoding='utf-8', errors='replace'):
        m = re.match(r'^(\w+)\s*=\s*(\d+)\b', line)
        if m:
            out.setdefault(m.group(1), int(m.group(2)))
    return out


def load_wse_codes(module_dir):
    game = os.path.dirname(os.path.dirname(os.path.abspath(module_dir)))
    path = os.path.join(game, 'WSE2 SDK', 'header_operations_addon.py')
    out = {}
    if os.path.exists(path):
        # SDK는 Native 연산도 매개변수를 넓혀 재정의하므로, wreck의 Native 구간에 있는 이름은 제외한다.
        lines = open(HDR, encoding='utf-8', errors='replace').read().splitlines()
        marks = [i for i, x in enumerate(lines) if 'WSE operators' in x]
        native = set()
        for x in lines[:marks[-1] if marks else len(lines)]:
            m = re.match(r'^(\w+)\s*=\s*\d+', x)
            if m:
                native.add(m.group(1))
        for line in open(path, encoding='utf-8', errors='replace'):
            m = re.match(r'^(\w+)\s*=\s*(\d+)\s*#', line)
            if m and m.group(1) not in native:
                out[int(m.group(2))] = m.group(1)
    return out


def open_ended(ops, OP):
    """병종 번호 비교 중 상한 또는 하한이 없는 것을 찾는다. (위치 인덱스, 변수, 방향, 기준 병종)"""
    NEG = 0x80000000
    cmp_ops = {OP['ge'], OP['gt']}
    bounds = []
    for k, (opc, args) in enumerate(ops):
        if (opc & OPCODE_MASK) not in cmp_ops or len(args) != 2:
            continue
        a, b = args
        neg = bool(opc & NEG)
        if b >> TAG_SHIFT == TAG_TRP and a >> TAG_SHIFT != TAG_TRP:
            bounds.append((k, a, 'upper' if neg else 'lower', b & IDX_MASK))
        elif a >> TAG_SHIFT == TAG_TRP and b >> TAG_SHIFT != TAG_TRP:
            bounds.append((k, b, 'lower' if neg else 'upper', a & IDX_MASK))
    out = []
    for k, var, side, trp in bounds:
        if side == 'lower' and not any(v == var and s == 'upper' and abs(j - k) <= 4 for j, v, s, _ in bounds):
            out.append((k, var, side, trp))
    return out


def load_flags():
    out = {}
    for line in open(HDR_TROOPS, encoding='utf-8', errors='replace'):
        m = re.match(r'^(tf_\w+)\s*=\s*(0x[0-9a-fA-F]+)', line)
        if m:
            out[m.group(1)] = int(m.group(2), 16)
    return out


def text(s):
    try:
        return s.translate({0xE085: 0x85, 0xE0A0: 0xA0}).encode('latin-1').decode('utf-8')
    except UnicodeError:
        return s


def trigger_blocks(line, nfloat):
    t = line.split()
    p, out = nfloat, []
    while p < len(t):
        ops, p = parse_block(t, p)
        out.append(ops)
    return out


def walk(d):
    """(파일, 위치, 연산 목록)을 모듈의 모든 연산 블록에 대해 낸다."""
    p = lambda f: os.path.join(d, f)
    S = read_lines(p('scripts.txt'))
    body = [x for x in S[2:] if x.strip()]
    for k in range(0, len(body), 2):
        yield 'scripts', body[k].split()[0], parse_block(body[k + 1].split(), 0)[0]
    C = read_lines(p('conversation.txt'))
    for ln in [x for x in C[2:] if x.strip()]:
        t = ln.split()
        cond, i = parse_block(t, 3)
        cons, _ = parse_block(t, i + 2)
        yield 'conversation', t[0], cond
        yield 'conversation', t[0], cons
    M = read_lines(p('menus.txt'))
    for k, x in enumerate(M):
        if not x.startswith('menu_'):
            continue
        t = x.split()
        ops, j = parse_block(t, 4)
        yield 'menus', t[0], ops
        ot = M[k + 1].split()
        q = 0
        for _ in range(int(t[j])):
            oid = ot[q]
            c, q = parse_block(ot, q + 1)
            q += 1
            cs, q = parse_block(ot, q)
            q += 1
            yield 'menus', f'{t[0]}.{oid}', c
            yield 'menus', f'{t[0]}.{oid}', cs
    for f, nf in (('simple_triggers.txt', 1), ('triggers.txt', 3)):
        T = read_lines(p(f))
        for n, x in enumerate(T[2:2 + int(T[1].strip())]):
            for b in trigger_blocks(x, nf):
                yield f[:-4], f'{f[:-4]}#{n}', b
    MT = read_lines(p('mission_templates.txt'))
    i = 0
    while i < len(MT):
        if MT[i].startswith('mst_'):
            n = int(MT[i + 3].split()[0])
            c = i + 3 if n == 0 else i + 3 + n
            nt = int(MT[c].split()[1]) if n == 0 else int(MT[c].strip())
            for x in MT[c + 1:c + 1 + nt]:
                for b in trigger_blocks(x, 3):
                    yield 'mission_templates', MT[i].split()[0], b
            i = c + 1 + nt
        else:
            i += 1
    P = read_lines(p('presentations.txt'))
    i = 2
    while i < len(P):
        if P[i].startswith('prsnt_'):
            h = P[i].split()
            n = int(h[3])
            for x in P[i + 1:i + 1 + n]:
                for b in trigger_blocks(x, 1):
                    yield 'presentations', h[0], b
            i += 1 + n
        else:
            i += 1
    I = read_lines(p('item_kinds1.txt'))
    i = 2
    while i < len(I):
        if I[i].startswith(' itm_'):
            nf = int(I[i + 1].strip())
            k = i + 2 + (1 if nf else 0)
            nt = int(I[k].strip())
            for x in I[k + 1:k + 1 + nt]:
                for b in trigger_blocks(x, 1):
                    yield 'item_kinds1', I[i].split()[0], b
            i = k + 1 + nt
        else:
            i += 1
    SP = read_lines(p('scene_props.txt'))
    i = 2
    while i < len(SP):
        if SP[i].startswith('spr_'):
            h = SP[i].split()
            nt = int(h[-1])
            for x in SP[i + 1:i + 1 + nt]:
                for b in trigger_blocks(x, 1):
                    yield 'scene_props', h[0], b
            i += 1 + nt
        else:
            i += 1
    TM = read_lines(p('tableau_materials.txt'))
    for x in TM[1:]:
        if x.startswith('tab_'):
            t = x.split()
            yield 'tableau_materials', t[0], parse_block(t, 9)[0]


def troops(d, names, flags):
    L = read_lines(os.path.join(d, 'troops.txt'))
    rows = []
    for k, x in enumerate(L):
        if not x.startswith('trp_'):
            continue
        t = x.split()
        fl = int(t[4])
        attrs = L[k + 2].split()
        rows.append({'index': len(rows), 'id': names['trp'][len(rows)], 'name': text(t[1]), 'flags': fl,
                     'hero': int(bool(fl & flags['tf_hero'])), 'inactive': int(bool(fl & flags['tf_inactive'])),
                     'mounted': int(bool(fl & flags['tf_mounted'])),
                     'guarantee': ' '.join(n[13:] for n, v in flags.items() if n.startswith('tf_guarantee_') and n != 'tf_guarantee_all' and fl & v == v),
                     'faction': int(t[7]), 'upg1': int(t[8]), 'upg2': int(t[9]), 'level': int(attrs[4]),
                     'str': int(attrs[0]), 'agi': int(attrs[1]), 'int': int(attrs[2]), 'cha': int(attrs[3])})
    return rows


def write_csv(path, rows, fields):
    with open(path, 'w', newline='', encoding='utf-8-sig') as f:
        w = csv.DictWriter(f, fieldnames=fields, extrasaction='ignore')
        w.writeheader()
        w.writerows(rows)


def menu_options(d, menu):
    M = read_lines(os.path.join(d, 'menus.txt'))
    for k, x in enumerate(M):
        if x.startswith(menu + ' '):
            t = x.split()
            _, j = parse_block(t, 4)
            ot = M[k + 1].split()
            q, out = 0, []
            for _ in range(int(t[j])):
                oid = ot[q]
                c, q = parse_block(ot, q + 1)
                label = text(ot[q])
                q += 1
                cs, q = parse_block(ot, q)
                q += 1
                out.append({'menu': menu, 'option': oid, 'label': label, 'cond_ops': len(c), 'cons_ops': len(cs)})
            return out
    return []


def main(d, out):
    d, out = os.path.abspath(d), os.path.abspath(out)
    if os.sep + 'modules' + os.sep in (out.lower() + os.sep):
        sys.exit('출력 폴더가 게임 Modules 아래입니다.')
    os.makedirs(out, exist_ok=True)
    N = load_names(d)
    OP = load_ops()
    OPN = {v: k for k, v in reversed(list(OP.items()))}
    wse = load_wse_codes(d)
    flags = load_flags()
    T = troops(d, N, flags)
    parents = collections.defaultdict(list)
    for r in T:
        for u in {r['upg1'], r['upg2']} - {0}:
            parents[u].append(r['id'])
    for r in T:
        r['parents'] = len(parents.get(r['index'], []))
    write_csv(os.path.join(out, 'troops.csv'), T, list(T[0]))

    slots = collections.defaultdict(collections.Counter)
    dyn = collections.Counter()
    watch = collections.defaultdict(collections.Counter)
    ui = collections.defaultdict(collections.Counter)
    calls = collections.defaultdict(collections.Counter)
    wse_used = collections.Counter()
    ranges = collections.Counter()
    literal_hi = collections.Counter()
    add_main = collections.Counter()
    blocks = collections.Counter()
    nops = 0
    main_party = (TAG_PARTY << TAG_SHIFT) | N['p'].index('p_main_party')
    watch_ids = {OP[k]: k for k in WATCH if k in OP}
    ui_ids = {OP[k]: k for k in UI_OPS if k in OP}
    rnd = OP['store_random_in_range']
    open_rows = []
    for f, where, ops in walk(d):
        blocks[f] += 1
        for k, var, side, trp in open_ended(ops, OP):
            near = ' ; '.join(OPN.get(o & OPCODE_MASK, str(o)) for o, _ in ops[max(0, k - 2):k + 3])
            open_rows.append({'file': f, 'location': where, 'op_index': k, 'var': var, 'side': side,
                              'troop': N['trp'][trp] if trp < len(N['trp']) else trp, 'nearby_ops': near})
        for opc, args in ops:
            nops += 1
            c = opc & OPCODE_MASK
            if c in wse:
                wse_used[wse[c]] += 1
            if c in watch_ids:
                watch[watch_ids[c]][f'{f}:{where}'] += 1
            if c in ui_ids and f == 'presentations':
                ui[where][ui_ids[c]] += 1
            if c == 1 and args:
                calls[args[0] & IDX_MASK][f'{f}:{where}'] += 1
            if c == OP['party_add_members'] and args and args[0] == main_party:
                add_main[f'{f}:{where}'] += 1
            if 500 <= c < 580:
                base, kind = c - c % 20, c % 20
                if base in SLOT_VERBS and kind in SLOT_KINDS:
                    ix = 2 if base == 520 else 1
                    if len(args) > ix:
                        v = args[ix]
                        if v >= 0 and v >> TAG_SHIFT == 0:
                            slots[(SLOT_KINDS[kind], v)][SLOT_VERBS[base]] += 1
                        else:
                            dyn[SLOT_KINDS[kind]] += 1
            if c in (6, 7, rnd) and len(args) >= 3:
                lo, hi = args[1], args[2]
                if lo >> TAG_SHIFT == TAG_TRP and hi >> TAG_SHIFT == TAG_TRP:
                    ranges[(lo & IDX_MASK, hi & IDX_MASK)] += 1
                elif hi >> TAG_SHIFT == TAG_TRP:
                    ranges[(-1, hi & IDX_MASK)] += 1
                elif hi >> TAG_SHIFT == 0 and 1000 <= hi <= len(T) + 300:
                    literal_hi[hi] += 1

    slot_rows = [{'kind': k, 'slot': s, **{v: cnt.get(v, 0) for v in ('set', 'get', 'eq', 'ge')}}
                 for (k, s), cnt in sorted(slots.items())]
    write_csv(os.path.join(out, 'slots.csv'), slot_rows, ['kind', 'slot', 'set', 'get', 'eq', 'ge'])
    slot_summary = {}
    for k in SLOT_KINDS.values():
        vals = sorted(s for (kk, s) in slots if kk == k)
        slot_summary[k] = {'distinct': len(vals), 'max': vals[-1] if vals else None, 'dynamic_refs': dyn[k]}

    name = lambda i: N['trp'][i] if 0 <= i < len(N['trp']) else f'<end:{i}>'
    range_rows = [{'lo': name(lo) if lo >= 0 else '(non-troop)', 'hi': name(hi), 'hi_index': hi, 'uses': n}
                  for (lo, hi), n in sorted(ranges.items(), key=lambda kv: -kv[0][1])]
    write_csv(os.path.join(out, 'troop_ranges.csv'), range_rows, ['lo', 'hi', 'hi_index', 'uses'])

    write_csv(os.path.join(out, 'open_ended_troop_compares.csv'), open_rows,
              ['file', 'location', 'op_index', 'var', 'side', 'troop', 'nearby_ops'])

    script_idx = {n: i for i, n in enumerate(N['script'])}
    key_rows = []
    for n, i in script_idx.items():
        if KEY_SCRIPT.search(n):
            key_rows.append({'script': n, 'callers': sum(calls[i].values())})
    write_csv(os.path.join(out, 'key_scripts.csv'), key_rows, ['script', 'callers'])

    watch_rows = [{'op': k, 'location': w, 'uses': n} for k, c in watch.items() for w, n in c.most_common()]
    write_csv(os.path.join(out, 'op_sites.csv'), watch_rows, ['op', 'location', 'uses'])
    write_csv(os.path.join(out, 'main_party_add_sites.csv'),
              [{'location': w, 'uses': n} for w, n in add_main.most_common()], ['location', 'uses'])

    menu_rows = []
    for m in ('menu_camp', 'menu_camp_action', 'menu_reports', 'menu_reports_more'):
        menu_rows += menu_options(d, m)
    write_csv(os.path.join(out, 'camp_menu_options.csv'), menu_rows, ['menu', 'option', 'label', 'cond_ops', 'cons_ops'])

    prs_rows = [{'presentation': p, **ui[p]} for p in N['prsnt'] if ui.get(p)]
    write_csv(os.path.join(out, 'presentation_ui.csv'), prs_rows, ['presentation', *UI_OPS])

    hooks = {}
    for h in ('game_get_upgrade_xp', 'game_get_upgrade_cost', 'game_troop_upgrades_button_clicked',
              'game_get_troop_wage', 'game_get_join_cost'):
        if h in script_idx:
            hooks[h] = {'index': script_idx[h], 'callers': [k for k, _ in calls[script_idx[h]].most_common(8)]}

    collisions = {k: [x for x in v if 'pctf' in x.lower()] for k, v in N.items()}
    collisions = {k: v for k, v in collisions.items() if v}
    regular = [r for r in T if not r['hero']]
    summary = {
        'module': os.path.basename(d),
        'counts': {k: len(v) for k, v in N.items()},
        'ops_walked': nops, 'blocks': dict(blocks),
        'troops': {'total': len(T), 'hero': len(T) - len(regular), 'regular': len(regular),
                   'with_upgrade': sum(1 for r in T if r['upg1'] or r['upg2']),
                   'two_targets': sum(1 for r in T if r['upg1'] and r['upg2']),
                   'multi_parent': sum(1 for v in parents.values() if len(v) > 1),
                   'max_parents': max(map(len, parents.values())),
                   'last': [r['id'] for r in T[-5:]]},
        'slots': slot_summary,
        'troop_ranges': {'distinct': len(ranges), 'max_hi': max((h for _, h in ranges), default=None),
                         'reaching_end': [r for r in range_rows if r['hi_index'] >= len(T)],
                         'top': range_rows[:8], 'literal_hi_1000plus': dict(literal_hi)},
        'watch_ops': {k: sum(c.values()) for k, c in watch.items()},
        'main_party_add_sites': len(add_main),
        'open_ended_troop_compares': len(open_rows),
        'wse2_ops_used': dict(wse_used), 'hooks': hooks,
        'pctf_name_collisions': collisions,
        'presentations_with_ui': len(prs_rows),
    }
    with open(os.path.join(out, 'summary.json'), 'w', encoding='utf-8') as f:
        json.dump(summary, f, ensure_ascii=False, indent=1)
    print(json.dumps(summary, ensure_ascii=False, indent=1))


if __name__ == '__main__':
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    main(sys.argv[1], sys.argv[2])
