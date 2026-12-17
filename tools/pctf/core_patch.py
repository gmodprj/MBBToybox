"""PCTF Phase 1 Core 패치.

Complete 원본 txt를 출력 폴더로 복사한 뒤 각 목록 끝에 다음을 추가한다. 입력 폴더는 바꾸지 않는다.
- 데이터 병종 1개, Pool 병종 270개(트리 8개 x 노드 31개 + 예비 22개), 이름 보관 영웅 270개
- 초기화·검증·복원 스크립트, WSE2 로드 훅, 캠프 행동 메뉴의 진입 옵션과 Core 시험 메뉴
- 공용 파일(WSE2 JSON 사전 `pctfshared.json`): 트리·병종·설정을 세이브 밖에 두어 모든 세이브가 함께 쓴다.
  세이브 로드·새 게임의 첫 초기화 때 불러오고, 게임 저장(`wse_game_saved`)과 PCTF를 닫을 때 쓴다(세이브별로 끌 수 있음).

저장 구조(Phase 0 시험 결과 기준):
- 슬롯 배열은 0번부터 통째로 저장되므로 Pool 병종에는 슬롯을 쓰지 않고 데이터 병종의 표에 모은다.
- 일반 병종의 이름·장비는 세이브에 남지 않으므로, 이름은 보관 영웅에, 장비는 표에 두고 로드 때 재적용한다.

실행: py -I -X utf8 tools/pctf/core_patch.py <PCTF 미적용 모듈 폴더> <출력 폴더>
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pctf_const import *  # noqa: E402,F401,F403
from wbfmt import parse_block  # noqa: E402
from pctf_ui import *  # noqa: E402,F401,F403
from pctf_scripts import *  # noqa: E402,F401,F403
from pctf_screens import *  # noqa: E402,F401,F403


def excluded_ranges(item_names):
    """튜토리얼·연습용 아이템의 연속 구간 [시작, 끝)을 돌려준다."""
    out = []
    for i, name in enumerate(item_names):
        if 'tutorial' in name or 'practice' in name:
            if out and out[-1][1] == i:
                out[-1][1] = i + 1
            else:
                out.append([i, i + 1])
    return [tuple(x) for x in out]


def window_ops(o, data, sid, main_party, win_no, win_mode):
    """창 열림 콜백(wse_window_opened)에 넣는 연산.

    이 콜백의 트리거 결과는 '창 대신 열 화면 번호'다. 안에서 병력을 바꾸면 엔진이 game_get_upgrade_xp 등을 불러
    그 결과가 남을 수 있으므로(실측: 승급 경험치 1 -> 1번 화면인 깃발 선택이 열림) 끝에 -1로 정해 원래 창을 연다."""
    return [(o['call_script'], sid['pctf_up_names']), (o['call_script'], sid['pctf_up_convert'], main_party),
            (o['call_script'], sid['pctf_up_hide'], main_party),
            (o['call_script'], sid['pctf_leaf_off'], main_party),     # 부대 창에서 다른 창으로 바로 넘어가면 지도 프레임이 없다: 쌍둥이와 병과를 먼저 되돌린다
            (o['troop_set_slot'], data, LEAF_VIEW, 0), (o['troop_set_slot'], data, LEAF_BUSY, 0),
            (o['try_begin'],), (o['eq'], win_no, WINDOW_PARTY), (o['eq'], win_mode, PWM_VIEW),
            (o['call_script'], sid['pctf_leaf_on'], main_party), (o['troop_set_slot'], data, LEAF_VIEW, LEAF_ON_VIEW),
            *[x for m in PWM_EXCHANGE for x in (
                (o['else_try'],), (o['eq'], win_no, WINDOW_PARTY), (o['eq'], win_mode, m),
                (o['call_script'], sid['pctf_leaf_on'], main_party),
                (o['troop_set_slot'], data, LEAF_VIEW, LEAF_ON_EXCHANGE))],
            (o['try_end'],),
            (o['set_trigger_result'], -1)]


def saved_ops(o, data, sid, q):
    """게임 저장 콜백(wse_game_saved)에 넣는 연산: 자동 동기화가 켜져 있으면 공용 파일에 쓴다. 쓰지 못했을 때만 알린다."""
    return [(o['try_begin'],), (o['troop_get_slot'], local(0), data, X_OFF), (o['eq'], local(0), 0),
            (o['troop_get_slot'], local(0), data, X_FILE),
            (o['call_script'], sid['pctf_x_export'], local(0)),
            (o['eq'], tagged('reg', 0), 0), (o['display_message'], q['e_list']), (o['try_end'],)]


def patch_party_tree(lines, names, o, ctx):
    """기존 닫기 버튼과 오른쪽 상세는 공통으로 남기고 계통도 본문만 분기한다."""
    index = next(i for i, line in enumerate(lines) if line.startswith('prsnt_faction_troop_trees ')) + 1
    tokens = lines[index].split()
    ops, end = parse_block(tokens, 1)
    seq = [(code, *args) for code, args in ops]

    def var(key):
        return (2 << 56) | names['var'].index(key)

    selected, combo, count = map(var, ('g_selected_troop', 'g_presentation_obj_1', 'g_cur_slot_no'))
    start = seq.index((o['create_combo_button_overlay'], combo))
    close = seq.index((o['create_game_button_overlay'], var('g_presentation_obj_2'),
                       tagged('qstr', names['qstr'].index('qstr_Close'))))
    after = seq.index((o['overlay_set_position'], var('g_presentation_obj_2'), 1), close) + 1
    detail = seq.index((o['set_container_overlay'], -1), after) + 1
    if not (float(tokens[0]) == -60 and end == len(tokens) and start < close < after < detail
            and seq[detail:detail + 2] == [(o['try_begin'],), (o['gt'], selected, 0)]
            and (o['assign'], count, 0) in seq[after:detail]):
        raise SystemExit('공방 계통도 분기 위치가 예상과 다릅니다.')
    body = party_tree(o, ctx, selected, combo, count, seq[start:detail], seq[close:after])
    lines[index] = tokens[0] + '  ' + block(seq[:start] + body + seq[detail:]) + ' '


def patch(d):
    names = load_names(d)
    if any('pctf' in n for k in ('trp', 'script', 'menu', 'prsnt', 'qstr') for n in names[k]):
        raise SystemExit('이미 PCTF가 적용된 입력이다. PCTF 미적용 백업에서 다시 실행할 것.')
    if 'wse_savegame_loaded' in names['script']:
        raise SystemExit('wse_savegame_loaded가 이미 있다. 기존 스크립트와 병합이 필요하다.')
    check_slot_ranges()
    o = load_opcodes()
    o.update(WSE_JSON)
    need = ('item_has_modifier troop_get_inventory_slot_modifier troop_set_inventory_slot_modifier '
            'create_image_button_overlay create_mesh_overlay create_mesh_overlay_with_item_id overlay_set_size '
            'overlay_set_color overlay_set_alpha overlay_get_position show_item_details_with_modifier close_item_details '
            'troop_slot_eq str_clear key_clicked str_is_integer str_to_num '
            'assign eq ge gt try_begin try_end else_try try_for_range call_script store_script_param val_add '
            'val_sub val_mul store_add store_sub store_mul store_div store_mod troop_get_slot troop_set_slot '
            'troop_get_upgrade_troop troop_get_inventory_slot troop_set_name troop_set_plural_name '
            'troop_clear_inventory troop_add_item troop_equip_items party_add_members display_message '
            'jump_to_menu str_store_string str_store_troop_name str_store_troop_name_plural '
            'str_store_item_name str_is_empty store_character_level store_trigger_param_1 store_trigger_param_2 '
            'start_presentation presentation_set_duration set_fixed_point_multiplier position_set_x position_set_y '
            'overlay_set_position overlay_set_text overlay_set_val overlay_add_item create_text_overlay '
            'create_simple_text_box_overlay create_game_button_overlay create_combo_label_overlay create_number_box_overlay '
            'item_get_type item_has_property val_div val_max troop_get_inventory_capacity '
            'troop_set_inventory_slot troop_sort_inventory troop_get_type troop_set_type '
            'str_store_troop_face_keys troop_set_face_keys set_show_messages set_player_troop '
            'change_screen_equip_other party_get_num_companion_stacks party_stack_get_troop_id party_stack_get_size '
            'party_stack_get_num_wounded party_stack_get_num_upgradeable party_stack_set_num_upgradeable '
            'party_remove_members store_troop_gold troop_remove_gold set_trigger_result store_script_param_1 '
            'troop_set_attribute troop_set_proficiency troop_set_skill store_attribute_level store_proficiency_level '
            'store_skill_level party_get_free_companions_capacity store_party_size party_get_num_companions str_contains val_min').split()
    missing = [n for n in need if n not in o]
    if missing:
        raise SystemExit(f'연산 번호 없음: {missing}')
    itm = {n: i for i, n in enumerate(names['itm'])}

    T = read_lines(os.path.join(d, 'troops.txt'))
    base = int(T[1])
    if base != len(names['trp']) or T[-1] != '':
        raise SystemExit('troops.txt 구조가 예상과 다르다.')
    k = next(i for i, x in enumerate(T) if x.startswith('trp_farmer '))
    tpl = T[k:k + 6]
    pairs = len(tpl[1].split()) // 2
    data, pool, holders = base, base + 1, base + 1 + POOL
    upgrade_hint = holders + POOL + 2
    # 연결 병종은 기존 병종 번호가 밀리지 않게 맨 뒤(공방 입력 보관 다음)에 Pool마다 2개
    up_first = base + 1 + 2 * POOL + 3 + TREES + PRESETS + PRESETS * PRESET_NODES + 5 + MAX_TREES
    starter = [itm['itm_hide_boots'], itm['itm_spear']]
    records = [troop_record('trp_pctf_data_0', 'PCTF_Data', 'PCTF_Data', 16, 0, (0, 0), pairs,
                            (5, 5, 5, 5, 1), tpl, [])]
    for p in range(POOL):
        if p < WIRED:
            tree, node = p // NODES, p % NODES + 1
            depth = len(bin(node)) - 3
            upg = (up_first + 2 * p, up_first + 2 * p + 1)     # 파티 화면 승급 연결(첫째·둘째 자식)
            tid, label = f'trp_pctf_t{tree + 1}_n{node:02d}', txt(f'트리{tree + 1} 병종 {node:02d}')
        else:
            depth, upg = 0, (up_first + 2 * p, up_first + 2 * p + 1)
            tid, label = f'trp_pctf_reserve_{p - WIRED + 1:02d}', txt(f'예비 병종 {p - WIRED + 1:02d}')
        records.append(troop_record(tid, label, label, POOL_FLAGS, 1, upg, pairs, TIER_STATS[depth][:4] + (1,), tpl, starter))
    for p in range(POOL):
        label = f'PCTF_Name_{p:03d}'
        records.append(troop_record(f'trp_pctf_name_{p:03d}', label, label, 16, 0, (0, 0), pairs,
                                    (5, 5, 5, 5, 1), tpl, []))
    # 장비 화면용 영웅 2개. 모든 아이템을 착용할 수 있게 능력치와 스킬을 최대로 둔다.
    wardrobe, dummy = holders + POOL, holders + POOL + 1
    strong = list(tpl)
    strong[4] = ' '.join(['2863311530'] * 5 + ['170'])
    for tid, label in (('trp_pctf_wardrobe', 'PCTF_Items'), ('trp_pctf_dummy', 'PCTF_Dummy')):
        records.append(troop_record(tid, label, label, 16, 0, (0, 0), pairs, (63, 63, 63, 63, 60), strong, []))
    hint_name = txt('병종 공방 전용 승급 화면')
    records.append(troop_record('trp_pctf_upgrade_hint', hint_name, hint_name, 0, 1, (0, 0), pairs, TIER_STATS[0], tpl, starter))
    tree_names = holders + POOL + 3
    for t in range(TREES):                      # v4까지의 트리 이름(세이브 위치 유지용, v5에서 새 구역으로 복사)
        label = txt(f'트리 {t + 1}')
        records.append(troop_record(f'trp_pctf_tree_name_{t}', label, label, 16, 0, (0, 0), pairs,
                                    (5, 5, 5, 5, 1), tpl, []))
    for k in range(PRESETS):                    # 프리셋 제목과 노드 이름 보관 영웅
        label = txt(f'프리셋 {k + 1}')
        records.append(troop_record(f'trp_pctf_preset_title_{k}', label, label, 16, 0, (0, 0), pairs,
                                    (5, 5, 5, 5, 1), tpl, []))
    for k in range(PRESETS):
        for i in range(PRESET_NODES):
            label = f'PCTF_Preset_{k}_{i:02d}'
            records.append(troop_record(f'trp_pctf_preset_name_{k}_{i:02d}', label, label, 16, 0, (0, 0), pairs,
                                        (5, 5, 5, 5, 1), tpl, []))
    records.append(troop_record('trp_pctf_search', 'PCTF_Search', 'PCTF_Search', 16, 0, (0, 0), pairs,
                                (5, 5, 5, 5, 1), tpl, []))
    for t in range(MAX_TREES):                  # 트리 이름 20개. 기존 병종 위치가 밀리지 않게 맨 뒤에 둔다.
        label = txt(f'트리 {t + 1}')
        records.append(troop_record(f'trp_pctf_tree_{t}', label, label, 16, 0, (0, 0), pairs,
                                    (5, 5, 5, 5, 1), tpl, []))
    for tid in ('trp_pctf_search_trees', 'trp_pctf_search_ws', 'trp_pctf_status', 'trp_pctf_ws_name'):     # 검색어·최근 결과·공방 입력 보관
        records.append(troop_record(tid, 'PCTF_Search', 'PCTF_Search', 16, 0, (0, 0), pairs, (5, 5, 5, 5, 1), tpl, []))
    if base + len(records) != up_first:
        raise SystemExit('연결 병종 위치 계산이 맞지 않는다.')
    up_label = txt('병종 공방 승급')
    for p in range(POOL):
        for k in 'ab':
            records.append(troop_record(f'trp_pctf_up{p:03d}_{k}', up_label, up_label, 0, 1, (0, 0), pairs,
                                        TIER_STATS[0], tpl, starter))
    x_name_buf = base + len(records)
    records.append(troop_record('trp_pctf_x_name', 'PCTF_Search', 'PCTF_Search', 16, 0, (0, 0), pairs,
                                (5, 5, 5, 5, 1), tpl, []))
    # 파티 화면 표시용 쌍둥이 병종(2026-11-26): leaf는 승급 대상 없음(버튼 없음), one은 첫째 연결 병종만(버튼 1개)
    leaf_first = base + len(records)
    for kind in ('leaf', 'one'):
        for p in range(POOL):
            label = txt('병종 공방 병종')
            upg = (0, 0) if kind == 'leaf' else (up_first + 2 * p, 0)
            records.append(troop_record(f'trp_pctf_{kind}_{p:03d}', label, label, POOL_FLAGS, 1, upg, pairs,
                                        TIER_STATS[0][:4] + (1,), tpl, starter))
    T = T[:-1]
    for r in records:
        T += [''] + r
    T += ['']
    T[1] = str(base + len(records))

    Q = read_lines(os.path.join(d, 'quick_strings.txt'))
    qbase = int(Q[0])
    if Q[-1] != '':
        raise SystemExit('quick_strings.txt 구조가 예상과 다르다.')
    q = {}
    Q = Q[:-1]
    for j, (key, val) in enumerate(QSTR.items()):
        q[key] = tagged('qstr', qbase + j)
        Q.append(f'qstr_pctf_{key} {txt(val)}')
    Q.append('')
    Q[0] = str(qbase + len(QSTR))

    S = read_lines(os.path.join(d, 'scripts.txt'))
    sbase = int(S[1])
    if sbase != len(names['script']) or S[-1] != '':
        raise SystemExit('scripts.txt 구조가 예상과 다르다.')
    sid = {n: tagged('script', sbase + j) for j, n in enumerate(SCRIPTS)}
    ctx = dict(data=tagged('trp', data), pool=pool, holders=holders, item_count=len(names['itm']), up_first=up_first,
               sample_items=[itm[x] for x in SAMPLE_ITEMS], main_party=names['p'].index('p_main_party'),
               q=q, sid=sid, ek_body=5, ek_foot=6, starter=starter, excluded=excluded_ranges(names['itm']),
               wardrobe=tagged('trp', wardrobe), dummy=tagged('trp', dummy),
               player=tagged('trp', names['trp'].index('trp_player')),
               equip_menu=tagged('menu', len(names['menu']) + 1), old_tree_names=tagged('trp', base + 1 + 2 * POOL + 3),
               preset_titles=tagged('trp', base + 1 + 2 * POOL + 3 + TREES),
               preset_names=tagged('trp', base + 1 + 2 * POOL + 3 + TREES + PRESETS),
               search_holder=tagged('trp', base + 1 + 2 * POOL + 3 + TREES + PRESETS + PRESETS * PRESET_NODES),
               tree_names=tagged('trp', base + 1 + 2 * POOL + 3 + TREES + PRESETS + PRESETS * PRESET_NODES + 1),
               search_trees=tagged('trp', base + 1 + 2 * POOL + 3 + TREES + PRESETS + PRESETS * PRESET_NODES + 1 + MAX_TREES),
               search_ws=tagged('trp', base + 1 + 2 * POOL + 3 + TREES + PRESETS + PRESETS * PRESET_NODES + 2 + MAX_TREES),
               status_holder=tagged('trp', base + 1 + 2 * POOL + 3 + TREES + PRESETS + PRESETS * PRESET_NODES + 3 + MAX_TREES),
               ws_name_buf=tagged('trp', base + 1 + 2 * POOL + 3 + TREES + PRESETS + PRESETS * PRESET_NODES + 4 + MAX_TREES),
               x_name_buf=tagged('trp', x_name_buf), leaf_first=leaf_first, skills=sum(1 for x in read_lines(os.path.join(d, 'skills.txt')) if x.startswith('skl_')))
    built = build_scripts(o, ctx)
    i_cost = next(k for k, x in enumerate(S) if x.startswith('game_get_upgrade_cost '))
    cost = S[i_cost + 1].split()
    tail = [str(o['set_trigger_result']), '1', str(reg(0))]
    if cost[-3:] != tail or cost[1:3] != [str(o['store_script_param_1']), '1'] or cost[3] != str(local(0)):
        raise SystemExit('game_get_upgrade_cost 구조가 예상과 다르다.')
    pool_of = [(o['assign'], local(32), -1), (o['try_begin'],),
               (o['ge'], local(0), pool), (o['gt'], pool + POOL, local(0)), (o['store_sub'], local(32), local(0), pool),
               (o['else_try'],), (o['ge'], local(0), leaf_first), (o['gt'], leaf_first + 2 * POOL, local(0)),
               (o['store_sub'], local(32), local(0), leaf_first), (o['val_mod'], local(32), POOL), (o['try_end'],)]
    # 파티 화면에서 승급하면 엔진이 연결 병종을 만든다. 내 부대 보기 창이 열려 있는 동안 엔진이 이 콜백을 부를 때
    # 바로 실제 병종으로 바꿔 기존 스택에 합친다(창을 닫았다 열지 않아도 됨, 2026-11-26 사용자 지시). 결과값 reg0은 보존.
    instant = [(o['try_begin'],), (o['troop_get_slot'], local(41), ctx['data'], LEAF_VIEW), (o['ge'], local(41), LEAF_ON_VIEW),
               (o['troop_get_slot'], local(42), ctx['data'], LEAF_BUSY), (o['eq'], local(42), 0),
               (o['troop_set_slot'], ctx['data'], LEAF_BUSY, 1), (o['assign'], local(40), reg(0)),
               (o['call_script'], sid['pctf_up_convert'], tagged('party', ctx['main_party'])),
               (o['call_script'], sid['pctf_leaf_on'], tagged('party', ctx['main_party'])),
               (o['assign'], reg(0), local(40)), (o['troop_set_slot'], ctx['data'], LEAF_BUSY, 0), (o['try_end'],)]
    guard = [*instant, (o['try_begin'],), *pool_of, (o['ge'], local(32), 0),
             (o['call_script'], sid['pctf_up_target'], local(32), 0),
             (o['try_begin'],), (NEG | o['ge'], reg(0), 0), (o['assign'], reg(0), UPGRADE_BLOCK_COST),
             (o['else_try'],), (o['call_script'], sid['pctf_u_cost'], local(32)), (o['try_end'],),
             (o['try_end'],)]
    guard_tokens = block(guard).split()[1:]
    cost = [str(int(cost[0]) + len(guard))] + cost[1:-3] + guard_tokens + tail
    S[i_cost + 1] = ' ' + ' '.join(cost) + ' '
    # 같은 즉시 변환을 부대 주급 합계 콜백 맨 앞에도 둔다. 마지막 1명을 승급하면 원래 스택이 사라지고 선택이 승급 대상 없는
    # 연결 병종으로 넘어가 승급 비용 콜백이 불리지 않는다(2026-11-26 사용자 재현). 합계는 병력이 바뀔 때마다 다시 계산된다.
    i_tw = next(k for k, x in enumerate(S) if x.startswith('game_get_total_wage '))
    tw = S[i_tw + 1].split()
    head = block([(o['call_script'], tagged('script', names['script'].index('calculate_player_faction_wage')))]).split()[1:]
    if tw[1:1 + len(head)] != head:
        raise SystemExit('game_get_total_wage 구조가 예상과 다르다(첫 연산이 calculate_player_faction_wage 호출이 아님).')
    busy = [(o['troop_set_slot'], ctx['data'], LEAF_BUSY, 1)]
    idle = [(o['troop_set_slot'], ctx['data'], LEAF_BUSY, 0)]
    tw_ops = instant + busy
    n_head = len(head)
    tw = ([str(int(tw[0]) + len(tw_ops) + len(idle))] + block(tw_ops).split()[1:] + tw[1:1 + n_head]
          + block(idle).split()[1:] + tw[1 + n_head:])
    S[i_tw + 1] = ' ' + ' '.join(tw) + ' '
    # 주급: 병종별로 정한 값이 있으면 그 값(게임의 감면·가산 계산 뒤 최종값을 바꾼다)
    i_wage = next(k for k, x in enumerate(S) if x.startswith('game_get_troop_wage '))
    wage = S[i_wage + 1].split()
    if wage[-3:] != tail or wage[1:3] != [str(o['store_script_param_1']), '1'] or wage[3] != str(local(0)):
        raise SystemExit('game_get_troop_wage 구조가 예상과 다르다.')
    wguard = [(o['try_begin'],), *pool_of, (o['ge'], local(32), 0),
              (o['store_mul'], local(30), local(32), UW_STRIDE),
              (o['val_add'], local(30), UW_BASE + UW_WAGE), (o['troop_get_slot'], local(31), ctx['data'], local(30)),
              (o['gt'], local(31), 0), (o['assign'], reg(0), local(31)), (o['try_end'],)]
    up_first = ctx['up_first']
    wpre = [(o['try_begin'],), (o['ge'], local(0), up_first), (o['gt'], up_first + 2 * POOL, local(0)), *instant[1:-1],
            (o['try_end'],)]
    wage = ([str(int(wage[0]) + len(wpre) + len(wguard))] + wage[1:4] + block(wpre).split()[1:] + wage[4:-3]
            + block(wguard).split()[1:] + tail)
    S[i_wage + 1] = ' ' + ' '.join(wage) + ' '
    # 승급 경험치: 병종별로 정한 값이 있으면 그 값(엔진이 승급 가능 수를 셀 때 쓴다)
    i_uxp = next(k for k, x in enumerate(S) if x.startswith('game_get_upgrade_xp '))
    uxp = S[i_uxp + 1].split()
    if uxp[-3:] != tail or uxp[1:3] != [str(o['store_script_param_1']), '1'] or uxp[3] != str(local(0)):
        raise SystemExit('game_get_upgrade_xp 구조가 예상과 다르다.')
    # Pool 병종: 정한 승급 경험치가 있으면 그 값. 승급 대상(Graph 첫째 자식)이 없으면 닿을 수 없는 값을 돌려
    # 승급 가능 수를 0으로 만든다 — 엔진은 승급 가능한 인원이 있을 때만 파티 화면 승급 버튼을 그린다(2026-11-26 사용자 지시).
    xguard = [(o['try_begin'],), *pool_of, (o['ge'], local(32), 0),
              (o['assign'], local(33), reg(0)),
              (o['store_add'], local(30), local(32), UXP_BASE), (o['troop_get_slot'], local(31), ctx['data'], local(30)),
              (o['try_begin'],), (o['gt'], local(31), 0), (o['assign'], local(33), local(31)), (o['try_end'],),
              (o['call_script'], sid['pctf_up_target'], local(32), 0),
              (o['try_begin'],), (NEG | o['ge'], reg(0), 0), (o['assign'], local(33), NO_UPGRADE_XP), (o['try_end'],),
              (o['assign'], reg(0), local(33)), (o['try_end'],)]
    uxp = [str(int(uxp[0]) + len(xguard))] + uxp[1:-3] + block(xguard).split()[1:] + tail
    S[i_uxp + 1] = ' ' + ' '.join(uxp) + ' '
    # 창 열림 콜백(PoP 원본은 인수만 받음): 연결 병종 이름을 갱신하고 남은 연결 병종을 바꾼다.
    i_win = next(k for k, x in enumerate(S) if x.startswith('wse_window_opened '))
    win = S[i_win + 1].split()
    if win[0] != '3' or len(win) != 13:
        raise SystemExit('wse_window_opened가 비어 있지 않다. 기존 내용과 병합이 필요하다.')
    main_party = tagged('party', ctx['main_party'])
    wp = [block([(o['store_script_param'], local(0), 1)]).split()[1:], block([(o['store_script_param'], local(1), 2)]).split()[1:]]
    if win[1:5] != wp[0] or win[5:9] != wp[1]:
        raise SystemExit('wse_window_opened 인수 배치가 예상과 다르다(창 번호 l0, 창 인수1 l1).')
    win_no, win_mode = local(0), local(1)
    win_ops = window_ops(o, ctx['data'], sid, main_party, win_no, win_mode)
    S[i_win + 1] = ' ' + ' '.join([str(3 + len(win_ops))] + win[1:] + block(win_ops).split()[1:]) + ' '
    # 게임 저장 콜백(PoP 원본은 빈 스크립트): 자동 동기화가 켜져 있으면 공용 파일에 쓴다.
    i_saved = next(k for k, x in enumerate(S) if x.startswith('wse_game_saved '))
    if S[i_saved + 1].split() != ['0']:
        raise SystemExit('wse_game_saved가 비어 있지 않다. 기존 내용과 병합이 필요하다.')
    on_saved = saved_ops(o, ctx['data'], sid, q)
    S[i_saved + 1] = ' ' + block(on_saved) + ' '
    S = S[:-1]
    for name in SCRIPTS:
        S += [f'{name} -1', ' ' + block(built[name]) + ' ']
    S.append('')
    S[1] = str(sbase + len(SCRIPTS))

    P = read_lines(os.path.join(d, 'presentations.txt'))
    pbase = int(P[1])
    if pbase != len(names['prsnt']) or P[-1] != '':
        raise SystemExit('presentations.txt 구조가 예상과 다르다.')
    patch_party_tree(P, names, o, ctx)
    mesh = next(x for x in P if x.startswith('prsnt_name_party ')).split()[2]
    ctx['stats_prsnt'], ctx['main_prsnt'], ctx['preview_prsnt'] = pbase + 5, pbase + 1, pbase + 11
    ctx['equip_prsnt'] = pbase + 12
    meshes = [x.split()[0] for x in read_lines(os.path.join(d, 'meshes.txt')) if x.startswith('mesh_')]
    ctx['mesh_slot'] = tagged('mesh', meshes.index('mesh_inv_slot'))
    ctx['mesh_plane'] = tagged('mesh', meshes.index('mesh_white_plane'))
    ctx['icons'] = {m[8:]: tagged('mesh', i) for i, m in enumerate(meshes) if m.startswith('mesh_ic_')}      # 화면 아이콘(wbmerge/ui_icons.py)
    ws_load, ws_event = with_status(o, ctx, *build_workshop(o, ctx, pbase))
    # 플래그 2(수동 종료): 같은 컨트롤 조합의 custom_battle_designer·admin_panel과 동일. 0이면 클릭에 닫혔다.
    P = P[:-1] + [f'prsnt_pctf_workshop 2 {mesh} 3', '-60.000000  ' + block(ws_load) + ' ',
                  '-62.000000  ' + block(ws_event) + ' ', '-61.000000  ' + block(esc_run(o, ctx, ws_event, ESC_SLOTS['workshop'])) + ' ', '']
    back_menu = tagged('menu', len(names['menu']))       # 메인 화면의 '뒤로': 화면을 연 menu_pctf_main(아래에서 이 번호에 붙인다)
    main_load, main_event, trees_load, trees_event = build_core_screens(o, ctx, pbase + 1, pbase + 2, pbase, back_menu,
                                                                        pbase + 3, pbase + 4, pbase + 6, pbase + 7,
                                                                        pbase + 8, pbase + 9, pbase + 10)
    help_load, help_event = build_help(o, ctx, pbase + 8, pbase + 1)
    preset_load, preset_event = build_presets(o, ctx, pbase + 9, pbase + 1)
    settings_load, settings_event = build_settings(o, ctx, pbase + 10, pbase + 1)
    preview_load, preview_event = build_preview(o, ctx, pbase + 11, pbase)
    stats_load, stats_event = build_stats(o, ctx, pbase + 5, pbase)
    recruit_load, recruit_event = build_recruit(o, ctx, pbase + 6, pbase + 1)
    check_load, check_event = build_check(o, ctx, pbase + 7, pbase + 1, pbase + 3)
    upgrade_load, upgrade_event = build_upgrade(o, ctx, pbase + 4, pbase + 1)
    editor_load, editor_event = build_editor(o, ctx, pbase + 3, pbase + 2, pbase, pbase + 7)
    for pname, load_ops, event_ops in (('prsnt_pctf_main', main_load, main_event),
                                       ('prsnt_pctf_trees', trees_load, trees_event),
                                       ('prsnt_pctf_editor', editor_load, editor_event),
                                       ('prsnt_pctf_upgrade', upgrade_load, upgrade_event),
                                       ('prsnt_pctf_stats', stats_load, stats_event),
                                       ('prsnt_pctf_recruit', recruit_load, recruit_event),
                                       ('prsnt_pctf_check', check_load, check_event),
                                       ('prsnt_pctf_help', help_load, help_event),
                                       ('prsnt_pctf_presets', preset_load, preset_event),
                                       ('prsnt_pctf_settings', settings_load, settings_event),
                                       ('prsnt_pctf_preview', preview_load, preview_event)):
        load_ops, event_ops = with_status(o, ctx, load_ops, event_ops)
        P = P[:-1] + [f'{pname} 2 {mesh} 3', '-60.000000  ' + block(load_ops) + ' ',
                      '-62.000000  ' + block(event_ops) + ' ', '-61.000000  ' + block(esc_run(o, ctx, event_ops, ESC_SLOTS[pname[11:]])) + ' ', '']
    eqx_load, eqx_run, eqx_event, eqx_hover = build_equip_editor(o, ctx, pbase + 12, pbase)
    eqx_load, eqx_event = with_status(o, ctx, eqx_load, eqx_event)
    P = P[:-1] + ['prsnt_pctf_equip 2 ' + mesh + ' 4', '-60.000000  ' + block(eqx_load) + ' ',
                  '-62.000000  ' + block(eqx_event) + ' ', '-61.000000  ' + block(eqx_run) + ' ',
                  '-63.000000  ' + block(eqx_hover) + ' ', '']
    P[1] = f' {pbase + 13}'

    M = read_lines(os.path.join(d, 'menus.txt'))
    mbase = int(M[1])
    if mbase != len(names['menu']) or M[-1] != '':
        raise SystemExit('menus.txt 구조가 예상과 다르다.')
    ca = next(i for i, x in enumerate(M) if x.startswith('menu_camp_action '))
    head = M[ca].split()
    if head[-1] != '11' or ' mno_action_retire ' not in ' ' + M[ca + 1]:
        raise SystemExit('menu_camp_action 구조가 예상과 다르다.')
    menu_new = tagged('menu', mbase)
    M[ca] = M[ca][:M[ca].rfind(head[-1])] + '12'
    enter = f"mno_action_pctf 0 {txt('{!}병종 공방 (PCTF)')} {block([(o['jump_to_menu'], menu_new)])} . "
    pos = M[ca + 1].index('mno_action_retire')
    M[ca + 1] = M[ca + 1][:pos] + enter + ' ' + M[ca + 1][pos:]
    call = lambda n: [(o['call_script'], sid[n])]
    usable = [(o['troop_get_slot'], reg(0), ctx['data'], S_ENABLED), (o['eq'], reg(0), 1),
              (o['troop_get_slot'], reg(0), ctx['data'], S_STATE), (o['eq'], reg(0), STATE_VALID)]
    disabled = [(o['troop_get_slot'], reg(0), ctx['data'], S_ENABLED), (o['eq'], reg(0), 0)]
    broken = [(o['troop_get_slot'], reg(0), ctx['data'], S_ENABLED), (o['eq'], reg(0), 1),
              (o['troop_get_slot'], reg(0), ctx['data'], S_STATE), (NEG | o['eq'], reg(0), STATE_VALID)]
    menu_confirm = tagged('menu', mbase + 2)
    options = [     # 시험용 항목(시험 병종·오류 넣기·바로 초기화)은 게임 메뉴에 두지 않는다.
        ('workshop', '{!}병종 공방 열기', [(o['start_presentation'], tagged('prsnt', pbase + 1))], usable),
        ('status', '{!}상태 다시 검사', call('pctf_validate') + [(o['jump_to_menu'], menu_new)], []),
        ('enable', '{!}병종 공방 다시 켜기', call('pctf_toggle'), disabled),
        ('repair', '{!}데이터 오류: 전체 초기화', [(o['jump_to_menu'], menu_confirm)], broken),
        ('back', '{!}돌아가기', [(o['jump_to_menu'], tagged('menu', names['menu'].index('menu_camp_action')))], []),
    ]
    line = ' ' + ' '.join(f'mno_pctf_{a} {block(u)} {txt(b)} {block(c)} . ' for a, b, c, u in options)
    main_title = txt('{!}병종 공방 (PCTF)^^{s116}')
    main_head = call('pctf_initialize') + call('pctf_report')
    M = M[:-1] + [f"menu_pctf_main 4096 {main_title} none {block(main_head)} {len(options)}",
                  line, '']
    L = local
    eq_head = [
        (o['call_script'], sid['pctf_eq_collect']),
        (o['call_script'], sid['pctf_selected']),
        (o['store_add'], L(0), reg(0), pool),
        (o['str_store_troop_name'], 1, L(0)),
        (o['troop_get_slot'], L(1), ctx['data'], UI_EQ_GROUP),
    ]
    for j in range(len(EQ_GROUPS)):
        eq_head += [(o['try_begin'],), (o['eq'], L(1), j), (o['str_store_string'], 2, q[f'eq_group{j}']), (o['try_end'],)]
    eq_head += [
        (o['troop_get_slot'], L(2), ctx['data'], UI_EQ_PAGE),
        (o['troop_get_slot'], L(3), ctx['data'], UI_EQ_TOTAL),
        (o['troop_get_slot'], L(4), ctx['data'], UI_EQ_PER),
        (o['val_max'], L(4), 1),
        (o['store_add'], reg(1), L(2), 1),
        (o['store_add'], reg(2), L(3), L(4)), (o['val_sub'], reg(2), 1), (o['val_div'], reg(2), L(4)), (o['val_max'], reg(2), 1),
        (o['assign'], reg(3), L(3)),
        (o['troop_get_slot'], L(5), ctx['data'], UI_EQ_IMOD), (o['str_store_string'], 3, q['ench_s0']),
    ]
    for j, (_, im) in enumerate(ENCHANTS):
        if j:
            eq_head += [(o['try_begin'],), (o['eq'], L(5), im), (o['str_store_string'], 3, q[f'ench_s{j}']), (o['try_end'],)]
    has_prev = [(o['troop_get_slot'], L(0), ctx['data'], UI_EQ_PAGE), (o['gt'], L(0), 0)]
    has_next = [(o['troop_get_slot'], L(0), ctx['data'], UI_EQ_PAGE), (o['troop_get_slot'], L(1), ctx['data'], UI_EQ_PER),
                (o['troop_get_slot'], L(2), ctx['data'], UI_EQ_TOTAL), (o['val_add'], L(0), 1), (o['val_mul'], L(0), L(1)),
                (o['gt'], L(2), L(0))]
    flip = lambda d: [(o['troop_get_slot'], L(0), ctx['data'], UI_EQ_PAGE), (o['val_add'], L(0), d),
                      (o['troop_set_slot'], ctx['data'], UI_EQ_PAGE, L(0)), (o['call_script'], sid['pctf_eq_open'], -1)]
    eq_options = [(f'group{j}', '{!}' + g[0], [], [(o['call_script'], sid['pctf_eq_open'], j)])
                  for j, g in enumerate(EQ_GROUPS)]
    eq_options += [
        ('prev', '{!}이전 쪽 열기', has_prev, flip(-1)),
        ('next', '{!}다음 쪽 열기', has_next, flip(1)),
        ('enchant', '{!}강화 등급 고르기', [], [(o['jump_to_menu'], tagged('menu', mbase + 3))]),
        ('default', '{!}기본 장비로 되돌리기', [], [(o['call_script'], sid['pctf_selected']),
                                            (o['call_script'], sid['pctf_default_equipment'], reg(0)),
                                            (o['display_message'], q['eq_default_done'], NOTE_NEWS)]),
        ('apply', '{!}적용하고 병종 편집으로', [], [(o['call_script'], sid['pctf_eq_end']),
                                          (o['jump_to_menu'], menu_new), (o['start_presentation'], tagged('prsnt', pbase))]),
        ('cancel', '{!}취소하고 병종 편집으로', [], [(o['call_script'], sid['pctf_eq_cancel']), (o['display_message'], q['eq_cancelled'], NOTE_NEWS),
                                          (o['jump_to_menu'], menu_new), (o['start_presentation'], tagged('prsnt', pbase))]),
    ]
    eq_line = ' ' + ' '.join(f'mno_pctf_eq_{a} {block(u)} {txt(b)} {block(c)} . ' for a, b, u, c in eq_options)
    eq_title = txt('{!}장비 편집: {s1}^현재 분류 {s2}, {reg1} / {reg2} 쪽, 전체 {reg3}개^강화 등급: {s3}^분류를 고르면 장비 화면이 열립니다')
    M = M[:-1] + [f'menu_pctf_equip 4096 {eq_title} none {block(eq_head)} {len(eq_options)}', eq_line, '']
    confirm_options = [
        ('ok', '{!}모두 초기화', call('pctf_reset') + [(o['display_message'], q['reset_done'], NOTE_NEWS), (o['jump_to_menu'], menu_new)]),
        ('cancel', '{!}취소', [(o['jump_to_menu'], menu_new)]),
    ]
    confirm_line = ' ' + ' '.join(f'mno_pctf_reset_{a} {block([])} {txt(b)} {block(c)} . ' for a, b, c in confirm_options)
    confirm_title = txt('{!}병종 공방 데이터에 오류가 있습니다.^모든 트리와 병종 이름, 장비 편집을 지우고 처음 상태로 되돌립니다.^되돌릴 수 없습니다.')
    M = M[:-1] + [f'menu_pctf_reset_confirm 4096 {confirm_title} none {block([])} {len(confirm_options)}', confirm_line, '']
    equip_menu = tagged('menu', mbase + 1)
    ench_options = [(f'e{j}', '{!}' + e[0], [(o['troop_set_slot'], ctx['data'], UI_EQ_IMOD, e[1]), (o['jump_to_menu'], equip_menu)])
                    for j, e in enumerate(ENCHANTS)]
    ench_options.append(('back', '{!}돌아가기', [(o['jump_to_menu'], equip_menu)]))
    ench_line = ' ' + ' '.join(f'mno_pctf_ench_{a} {block([])} {txt(b)} {block(c)} . ' for a, b, c in ench_options)
    ench_title = txt('{!}강화 등급 고르기: {s3}^고른 등급의 접두사가 장비 화면 후보 아이템에 붙습니다.^'
                     '그 접두사를 지원하지 않는 아이템은 기본으로 들어갑니다(아이템마다 붙을 수 있는 접두사가 다릅니다).')
    ench_head = [(o['troop_get_slot'], L(5), ctx['data'], UI_EQ_IMOD), (o['str_store_string'], 3, q['ench_s0'])]
    for j, (_, im) in enumerate(ENCHANTS):
        if j:
            ench_head += [(o['try_begin'],), (o['eq'], L(5), im), (o['str_store_string'], 3, q[f'ench_s{j}']), (o['try_end'],)]
    M = M[:-1] + [f'menu_pctf_enchant 4096 {ench_title} none {block(ench_head)} {len(ench_options)}', ench_line, '']
    M[1] = str(mbase + 4)

    # 지도 프레임마다(간격 0인 첫 단순 트리거의 맨 앞) 파티 화면에서 승급된 연결 병종을 실제 병종으로 바꾼다.
    # 새 단순 트리거를 만들지 않아 세이브의 트리거 배치가 그대로다.
    TL = read_lines(os.path.join(d, 'simple_triggers.txt'))
    k0 = next(k for k in range(2, len(TL)) if TL[k].split() and float(TL[k].split()[0]) == 0.0)
    tk = TL[k0].split()
    conv_ops = [(o['call_script'], sid['pctf_leaf_off'], tagged('party', ctx['main_party'])),     # 병과 기록이 LEAF_VIEW를 본다
                (o['troop_set_slot'], ctx['data'], LEAF_VIEW, 0),
                (o['call_script'], sid['pctf_up_convert'], tagged('party', ctx['main_party']))]
    conv = block(conv_ops).split()[1:]
    TL[k0] = f'{tk[0]}  ' + ' '.join([str(int(tk[1]) + len(conv_ops))] + conv + tk[2:]) + ' '
    write_lines(os.path.join(d, 'simple_triggers.txt'), TL)
    write_lines(os.path.join(d, 'troops.txt'), T)
    write_lines(os.path.join(d, 'quick_strings.txt'), Q)
    write_lines(os.path.join(d, 'scripts.txt'), S)
    write_lines(os.path.join(d, 'presentations.txt'), P)
    write_lines(os.path.join(d, 'menus.txt'), M)
    print(f'완료: 병종 {base}->{base + len(records)}, 스크립트 {sbase}->{sbase + len(SCRIPTS)}, '
          f'메뉴 {mbase}->{mbase + 4}, Presentation {pbase}->{pbase + 13}, 빠른 문자열 {qbase}->{qbase + len(QSTR)}')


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
