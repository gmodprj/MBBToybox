"""ptw_tweaks.py 시험(P0 완료 조건, docs/pendor-tweaks-design.md 10·12절).

1. 고른 설정이 없으면 모든 txt가 바이트 단위로 같다(항등).
2. 적용하면
   - 기존 레코드는 game_start·wse_savegame_loaded(끝에 call_script 1개)와 prsnt_mod_options(버튼 연산)만 바뀐다.
   - 기존 변수·빠른 문자열·스크립트·화면의 순서와 이름이 그대로고, 새 것은 끝에만 있다.
   - validate.py 오류 0.
3. 배치: 입력 변수 뒤에 채움 변수(base까지), 그 뒤 배치 목록 순서. 설정 일부를 빼도 남은 변수 번호가 같다.
   입력 변수가 base를 넘으면 중단한다.
4. ptw_validate를 작은 해석기로 돌려 저장 0 → 기본값, 범위 밖 → 경계, 범위 안 → 그대로를 확인한다. ptw_reset은 기본값.

5. 결과 보정 블록을 해석해 pct(저장 0이면 그대로)·add(하한) 계산을 확인한다.

실행: py -I -X utf8 tools/wbmerge/test_ptw_tweaks.py <11단계 미적용 모듈(체인 출력의 base10b)>
"""
import filecmp
import json
import os
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import ptw_tweaks as pt  # noqa: E402
import port_items as pi  # noqa: E402
import pf_hooks as ph  # noqa: E402
import port_features as pf  # noqa: E402
from wbfmt import read_lines, parse_block  # noqa: E402

ARGS = [a for a in sys.argv[1:] if not a.startswith('--')]
SRC = ARGS[0] if ARGS else None   # 빌드 10b단계까지의 모듈(11단계 전)
fails = []


def check(ok, msg):
    if not ok:
        fails.append(msg); print('  실패:', msg)


def txts(d):
    return sorted(f for f in os.listdir(d) if f.endswith('.txt'))


def prsnt_rows(d):
    P = read_lines(os.path.join(d, 'presentations.txt')); rows = {}
    i = 2
    while i < len(P):
        t = P[i].split()
        if t and t[0].startswith('prsnt_'):
            nt = int(t[3]); rows[t[0]] = [P[i]] + P[i + 1:i + 1 + nt]; i += 1 + nt
        else:
            i += 1
    return rows


def run_ops(ops, V, var_names):
    """try/eq/gt/assign/val_*만 쓰는 연산열을 전역 변수·레지스터 dict V에 돌린다(레지스터는 'regN')."""
    M = (1 << pt.TAG_SHIFT) - 1

    def name_of(a):
        t = a >> pt.TAG_SHIFT if a > 0 else 0
        if t == 2:
            return var_names[a & M]
        if t == 1:
            return f'reg{a & M}'
        if t == 17:
            return f'l{a & M}'
        raise AssertionError(f'변수·레지스터가 아닌 대상 {a}')

    val = lambda a: V[name_of(a)] if a > 0 and (a >> pt.TAG_SHIFT) in (1, 2, 17) else a
    skip = 0
    for opc, args in ops:
        n = pi.op_name(opc)
        if skip:
            if n == 'try_begin':
                skip += 1
            elif n == 'end_try':
                skip -= 1
            continue
        if n in ('try_begin', 'end_try'):
            continue
        if n in ('eq', 'gt'):
            a0, a1 = val(args[0]), val(args[1])
            ok = (a0 == a1) if n == 'eq' else (a0 > a1)
            if opc & 0x80000000:
                ok = not ok
            if not ok:
                skip = 1
        elif n == 'val_min':
            k = name_of(args[0]); V[k] = min(V[k], val(args[1]))
        elif n == 'val_mul':
            V[name_of(args[0])] *= val(args[1])
        elif n == 'val_div':
            k = name_of(args[0]); V[k] = int(V[k] / val(args[1]))
        elif n == 'val_add':
            V[name_of(args[0])] += val(args[1])
        elif n == 'val_max':
            k = name_of(args[0]); V[k] = max(V[k], val(args[1]))
        elif n == 'assign':
            V[name_of(args[0])] = val(args[1])
        elif n == 'val_clamp':
            k = name_of(args[0]); V[k] = max(val(args[1]), min(V[k], val(args[2]) - 1))
        elif n in ('store_div', 'store_mul', 'store_sub'):      # 2026-12-07 식량 소모 훅
            a, b = val(args[1]), val(args[2])
            V[name_of(args[0])] = int(a / b) if n == 'store_div' else a * b if n == 'store_mul' else a - b
        else:
            raise AssertionError(f'해석기 밖 연산 {n}')


def mini(ops, V, var_names, world):
    """작은 해석기(최종 검수 시험용): try·else_try·try_for_range, or: 사슬, 비교, 산술을 돌린다.
    V는 전역 변수 이름·'regN'·'lN' -> 값. 그 밖의 연산은 world(이름, 인수, val, put)가 처리한다(조건이면 True/False, 모르면 AssertionError).
    0으로 나누면 ZeroDivisionError를 낸다."""
    M = (1 << pt.TAG_SHIFT) - 1
    OPEN = ('try_begin', 'try_for_range')
    name = lambda i: pi.op_name(ops[i][0] & 0x3FFFFFFF)

    def key(a):
        t = a >> pt.TAG_SHIFT if a > 0 else 0
        return var_names[a & M] if t == 2 else f'reg{a & M}' if t == 1 else f'l{a & M}' if t == 17 else None

    def val(a):
        k = key(a)
        return V.get(k, 0) if k else (a & M if a > 0 else a)

    def put(a, x):
        V[key(a)] = x

    def span(i):
        d = 0; parts = []; s = i + 1; j = i
        while True:
            n = name(j)
            if n in OPEN:
                d += 1
            elif n == 'end_try':
                d -= 1
                if d == 0:
                    parts.append((s, j)); return parts, j
            elif n == 'else_try_begin' and d == 1:
                parts.append((s, j)); s = j + 1
            j += 1

    def div(x, y):
        if y == 0:
            raise ZeroDivisionError
        return int(x / y)

    def w32(x):
        """게임의 정수는 32비트다: 곱이 범위를 넘으면 돌아간다(수정 지시서 5 PTW-C07 시험)."""
        return (x + (1 << 31)) % (1 << 32) - (1 << 31)

    def step(opc, n, a):
        if n in ('eq', 'gt', 'ge', 'is_between'):
            ok = val(a[0]) == val(a[1]) if n == 'eq' else val(a[0]) > val(a[1]) if n == 'gt' else val(a[0]) >= val(a[1]) if n == 'ge' else val(a[1]) <= val(a[0]) < val(a[2])
        elif n == 'assign':
            put(a[0], val(a[1])); return None
        elif n in ('val_add', 'val_sub', 'val_mul', 'val_div', 'val_min', 'val_max'):
            x, y = val(a[0]), val(a[1])
            put(a[0], w32(x + y if n == 'val_add' else x - y if n == 'val_sub' else x * y if n == 'val_mul' else div(x, y) if n == 'val_div' else min(x, y) if n == 'val_min' else max(x, y))); return None
        elif n == 'val_abs':
            put(a[0], abs(val(a[0]))); return None
        elif n in ('store_add', 'store_sub', 'store_mul', 'store_div'):
            x, y = val(a[1]), val(a[2])
            put(a[0], w32(x + y if n == 'store_add' else x - y if n == 'store_sub' else x * y if n == 'store_mul' else div(x, y))); return None
        elif n == 'val_clamp':
            put(a[0], max(val(a[1]), min(val(a[0]), val(a[2]) - 1))); return None
        else:
            ok = world(n, a, val, put)
            if ok is None:
                return None
        return (not ok) if opc & 0x80000000 else ok

    def run(i, end):
        while i < end:
            opc, a = ops[i]; n = name(i)
            if n == 'try_begin':
                parts, e = span(i)
                for s, t in parts:
                    if run(s, t):
                        break
                i = e + 1; continue
            if n == 'try_for_range':
                parts, e = span(i); (s, t), = parts
                for x in range(val(a[1]), val(a[2])):
                    put(a[0], x); run(s, t)
                i = e + 1; continue
            ok = step(opc, n, a)
            if ok is False and not opc & 0x40000000:
                return False
            if ok is True and opc & 0x40000000:      # 성공한 or: 사슬의 나머지는 건너뛴다
                while ops[i][0] & 0x40000000:
                    i += 1
            i += 1
        return True
    return run(0, len(ops))


def audit(cat, keys, tmp, o1, No, So, Mo, Po):
    """최종 검수(2026-12-04) PTW-C01·C02·C03·C04·C08·C09."""
    import json
    import re
    K = dict(pi.KINDS); sym = lambda ops: [ph.sym(o, No, K) for o in ops]  # noqa: E731
    # PTW-C01: 범위가 네 자리를 넘는 설정은 글자 상자(너비 100, 높이 배율 1000 — 수정 지시서 5 PTW-N01: oso_ui.py num과 같은 값), 나머지는 숫자 상자
    wide = [k for k in keys if cat[k]['max'] > 9999 or cat[k]['min'] < -999]
    ls = sym(parse_block(Po[pt.PRSNT][1].split(), 1)[0])
    ev = parse_block(next(x for x in Po[pt.PRSNT][1:] if float(x.split()[0]) == -62.0).split(), 1)[0]
    check(wide and len(wide) < len(keys), f'글자 상자 대상 {len(wide)}/{len(keys)}')
    for k in keys:
        s = cat[k]
        if k in wide:
            i = ls.index(f'create_simple_text_box_overlay ptw_ui_{k}') if f'create_simple_text_box_overlay ptw_ui_{k}' in ls else -1
            check(i >= 0 and ls[i + 1:i + 4] == ['position_set_x 1 100', 'position_set_y 1 1000', f'overlay_set_size ptw_ui_{k} 1']
                  and not any(x.startswith(f'create_number_box_overlay ptw_ui_{k} ') for x in ls), f'PTW-C01·N01: {k}가 글자 상자(너비 100, 높이 1000)가 아님')
        else:
            check(f'create_number_box_overlay ptw_ui_{k} {s["min"]} {s["max"] + 1}' in ls, f'PTW-C01: {k} 숫자 상자 범위')

    state = dict(ptw_ui_open=8, ptw_ui_reset=90, ptw_ui_done=91)
    calls = []
    def trigger(ops, clicked):
        def world(n, a, val, put):
            if n.startswith('store_trigger_param_'):
                put(a[0], clicked if n.endswith('1') else 0)
            elif n == 'call_script':
                calls.append(No['script'][val(a[0])])
            elif n == 'key_clicked':
                return True
            elif n != 'start_presentation':
                raise AssertionError(n)
        mini(ops, state, No['var'], world)
    esc = parse_block(next(x for x in Po[pt.PRSNT][1:] if float(x.split()[0]) == -61.0).split(), 1)[0]
    trigger(ev, 90)
    check(state['ptw_ui_open'] == -1 and not calls, 'F01 첫 클릭에 변경 없음')
    trigger(ev, 91)
    check(state['ptw_ui_open'] == 0 and not calls, 'F01 취소')
    trigger(ev, 90)
    trigger(esc, 0)
    check(state['ptw_ui_open'] == 0 and not calls, 'F01 Esc')
    trigger(ev, 90)
    trigger(ev, 90)
    check(state['ptw_ui_open'] == 0 and calls == ['ptw_reset'], 'F01 확정에만 초기화 한 번')

    def type_in(k, text, before):
        """상자 k에 글자 text를 넣고 Enter. (저장된 값, 상자에 다시 쓴 글자) — 글자 상자가 아니면 숫자 상자 이벤트로 넣는다."""
        V = {x: 0 for x in No['var']}; V[f'ptw_ui_{k}'] = 77; V[f'ptw_{k}'] = before; shown = []

        def world(n, a, val, put):
            if n == 'store_trigger_param_1':
                put(a[0], 77)
            elif n == 'store_trigger_param_2':
                put(a[0], int(text) if k not in wide and re.fullmatch(r'-?\d+', text) else 0)
            elif n == 'str_is_integer':
                return bool(re.fullmatch(r'-?\d+', text))
            elif n == 'str_to_num':
                put(a[0], int(text))
            elif n == 'overlay_set_text':
                shown.append((val(a[0]), No['str'][a[1] & ((1 << pt.TAG_SHIFT) - 1)], V.get('reg1')))
            elif n not in ('call_script', 'start_presentation'):
                raise AssertionError(f'해석기 밖 연산 {n}')
        mini(ev, V, No['var'], world)
        return V[f'ptw_{k}'], shown
    for k, text, before, want in (('party_size_add', '20000', 5, 20000), ('party_size_add', '-5000', 5, -5000), ('party_size_add', '99999', 5, 20000),
                                  ('party_size_add', '-99999', 5, -5000), ('party_size_add', 'abc', 123, 123), ('party_size_add', '', 123, 123),
                                  ('join_cost_pct', '40000', 100, 40000), ('join_cost_pct', '12345', 100, 12345), ('join_cost_pct', '0', 100, 1)):
        if k not in keys:
            continue
        got, shown = type_in(k, text, before)
        check(got == want and shown == [(77, 'str_reg1', want)], f'PTW-C01: {k}에 "{text}" 입력 -> 저장 {got}(기대 {want}), 상자 글자 {shown}')

    # PTW-C02·C03: 마을 지원병 모집. 메뉴가 보여 주는 인원·비용과 스크립트가 실제로 하는 모집·차감을 같은 조건으로 돌린다
    def recruit(pct, gold, vols, new_system=0, join_cost=10, cap=50):
        res = {}
        for which, ops in (('menu', Mo['menu_recruit_volunteers'][4]),
                           ('script', So['pf_village_recruit_volunteers_recruit_new' if new_system else 'village_recruit_volunteers_recruit'][2])):
            V = {x: 0 for x in No['var']}; V['ptw_join_cost_pct'] = pct; V['pf_g_the_new_system_of_update_volunteer_troops'] = new_system; done = {}

            def world(n, a, val, put):
                if n == 'party_get_slot':
                    put(a[0], {92: 7, 93: vols}[val(a[2])])
                elif n == 'party_get_free_companions_capacity':
                    put(a[0], cap)
                elif n == 'store_troop_gold':
                    put(a[0], gold)
                elif n == 'call_script':
                    V['reg0'] = join_cost      # game_get_join_cost(보정까지 끝난 값)
                elif n == 'party_add_members':
                    done['n'] = val(a[2])
                elif n == 'troop_remove_gold':
                    done['cost'] = val(a[1])
                elif n not in ('party_set_slot', 'str_store_string', 'str_store_troop_name_by_count', 'set_background_mesh'):
                    raise AssertionError(f'해석기 밖 연산 {n}')
            try:
                mini(ops, V, No['var'], world)
            except ZeroDivisionError:
                res[which] = '0으로 나눔'; continue
            res[which] = (V['reg5'], V.get('reg6', 0)) if which == 'menu' else (done.get('n'), done.get('cost'))
        return res
    for pct, gold, vols, want in ((200, 100, 5, (2, 80)), (50, 100, 5, (5, 50)), (133, 100, 5, (3, 78)), (100, 1000, 5, (5, 100)), (0, 1000, 5, (5, 100))):
        r = recruit(pct, gold, vols)
        check(r['menu'] == want and r['script'] == want, f'PTW-C02: {pct}%, 소지금 {gold}, 지원병 {vols}: 메뉴 {r["menu"]}, 실행 {r["script"]}(기대 {want})')
    for pct in (1, 4):
        r = recruit(pct, 100, 5)
        check(r['menu'] == r['script'] == (5, 5), f'PTW-C03: {pct}%(단가 0 -> 1): 메뉴 {r["menu"]}, 실행 {r["script"]}')
    if 'pf_village_recruit_volunteers_recruit_new' in So:
        r = recruit(1, 100, 5, new_system=1, join_cost=0)
        check(r['menu'] == r['script'] == (5, 5), f'PTW-C03: pandol 모병 단가 0: 메뉴 {r["menu"]}, 실행 {r["script"]}')
        r = recruit(100, 100, 5, new_system=1, join_cost=30)
        check(r['menu'] == r['script'] == (3, 90), f'PTW-C03: pandol 모병 단가 30: 메뉴 {r["menu"]}, 실행 {r["script"]}')

    # PTW-C04: 레벨이 오른 시간에 받은 숙련 포인트를 바로 써서 오른 숙련도에는 배율을 곱하지 않는다
    if 'ptw_tick' in So:
        w = dict(xp=1000, level=10, pts=0, prof=[100] * 7, slots={}, raised=[])
        V = {x: 0 for x in No['var']}
        V.update(ptw_player_xp_pct=100, ptw_hero_xp_pct=100, ptw_troop_xp_pct=100, ptw_prof_pct=200)

        def world(n, a, val, put):
            if n == 'party_get_num_companion_stacks':
                put(a[0], 1)
            elif n == 'party_stack_get_troop_id':
                put(a[0], 5)
            elif n == 'troop_is_hero':
                return True
            elif n == 'troop_get_xp':
                put(a[0], w['xp'])
            elif n == 'add_xp_to_troop':
                w['xp'] += val(a[0])
            elif n == 'troop_get_slot':
                put(a[0], w['slots'].get(val(a[2]), 0))
            elif n == 'troop_set_slot':
                w['slots'][val(a[1])] = val(a[2])
            elif n == 'store_character_level':
                put(a[0], w['level'])
            elif n in ('troop_get_attribute_points', 'troop_get_skill_points'):
                put(a[0], 0)
            elif n == 'troop_get_proficiency_points':
                put(a[0], w['pts'])
            elif n in ('troop_set_attribute_points', 'troop_set_skill_points', 'troop_set_proficiency_points'):
                pass
            elif n == 'store_proficiency_level':
                put(a[0], w['prof'][val(a[2])])
            elif n == 'troop_raise_proficiency_linear':
                w['raised'].append((val(a[1]), val(a[2]))); w['prof'][val(a[1])] += val(a[2])
            else:
                raise AssertionError(f'해석기 밖 연산 {n}')
        tick = lambda: (w['raised'].clear(), mini(So['ptw_tick'][2], V, No['var'], world), list(w['raised']))[2]  # noqa: E731
        check(tick() == [], 'PTW-C04: 첫 실행(기준 없음)에서 숙련도를 보정함')
        w['prof'][0] += 3
        check(tick() == [(0, 3)], f'PTW-C04: 전투로 오른 숙련도 3에 200% 보정이 없음 {w["raised"]}')
        w['level'] += 1; w['prof'][1] += 15          # 레벨업으로 받은 15포인트를 같은 시간에 모두 써서 남은 포인트는 그대로 0
        got = tick()
        check(got == [], f'PTW-C04: 레벨업 포인트로 올린 숙련도에 배율이 곱해짐 {got}')
        w['prof'][1] += 2
        check(tick() == [(1, 2)], f'PTW-C04: 다음 시간의 기준이 새로 잡히지 않음 {w["raised"]}')
        w['pts'] = 10; tick(); w['pts'] = 0; w['prof'][2] += 10      # 남겨 둔 포인트를 나중에 씀(기존 판정)
        check(tick() == [], 'PTW-C04: 남겨 둔 포인트를 쓴 시간에 보정함')

    # PTW-C08: 안내 문구
    with open(os.path.join(o1, 'quick_strings.txt'), 'rb') as fh:
        Q = {x.split(' ', 1)[0]: x.split(' ', 1)[1] for x in fh.read().decode('utf-8', 'replace').split('\n') if x.startswith('qstr_ptw_')}
    check('미연결' not in Q['qstr_ptw_note'], 'PTW-C08: 안내에 (미연결) 설명')
    check('위_두_값' not in Q['qstr_ptw_info_3'] and '기술_최대_레벨과_필요_속성은' in Q['qstr_ptw_info_3'], f"PTW-C08: 맨 아래 안내가 무엇을 가리키는지 어긋남 {Q['qstr_ptw_info_3'][:30]}")
    check(not any('음수' in v for v in Q.values()), 'PTW-C08: 음수 입력 안내가 들어감')
    # 2차 지시서 5 W8: 게임 이름(languages/ko/ui.csv의 ui_skills)은 '기술'
    left = {k: v.strip() for k, v in Q.items() if '스킬' in v}
    check(not left, f"W8: 화면 문구에 '스킬'이 남음 {left}")
    check('레벨당_기술_포인트_가감' in Q['qstr_ptw_skill_points_add'] and '기술_최대_레벨' in Q['qstr_ptw_info_0'] and '무기_숙련_기술_레벨' in Q['qstr_ptw_info_0']
          and '기술_1레벨당_필요_속성' in Q['qstr_ptw_info_1'], f"W8: 기술 이름 {Q['qstr_ptw_skill_points_add'].strip()} / {Q['qstr_ptw_info_0'].strip()} / {Q['qstr_ptw_info_1'].strip()}")

    # PTW-C09: 기본값이 0이 아닌 val·add 설정의 범위에 0이 있으면 거부
    with open(pt.DEF_CATALOG, encoding='utf-8') as fh:
        raw = json.load(fh)
    for kind, d, lo, hi, ok in (('add', 5, 0, 10, False), ('val', 30, 0, 60, False), ('add', 5, -3, 10, False), ('val', 30, 1, 60, True), ('add', 0, -5, 10, True)):
        c2 = dict(raw); c2['settings'] = [dict(raw['settings'][0], kind=kind, default=d, min=lo, max=hi)]
        pth = os.path.join(tmp, f'cat_{kind}_{d}_{lo}.json')
        with open(pth, 'w', encoding='utf-8') as fh:
            json.dump(c2, fh, ensure_ascii=False)
        try:
            pt.load_catalog(pth); got = True
        except pi.PortError:
            got = False
        check(got is ok, f'PTW-C09: {kind} 기본 {d} 범위 {lo}~{hi}: {"받음" if got else "거부"}(기대 {"받음" if ok else "거부"})')


def audit5(cat, keys, tmp, No, So, blocks):
    """수정 지시서 5(2026-12-04) PTW-C05(나머지 누적)·C06(관계 목표값 보호)·C07(곱 넘침)·C10(포인트 빚)·C11(병사 경험치 기준)."""
    import re
    from wbfmt import write_lines
    K = dict(pi.KINDS); MK = (1 << pt.TAG_SHIFT) - 1
    LIM = 2000000000

    def strict(n, a, val, put):
        raise AssertionError(f'해석기 밖 연산 {n}')

    def feed(blk, V, x):
        """보정 블록에 값 x를 넣어 돌린 결과(대상 = 블록의 첫 val_mul이 곱하는 변수)."""
        a = next(o for o in blk if pi.op_name(o[0]) == 'val_mul')[1][0]
        t = f'reg{a & MK}' if a >> pt.TAG_SHIFT == 1 else f'l{a & MK}'
        V[t] = x; mini(blk, V, No['var'], strict); return V[t]

    def of(key):
        return [(r, blk) for r, blk in blocks if r['key'] == key and r['type'] != 'guard']

    # ---- PTW-C05: 1 단위 변화의 나머지를 쌓는다(명예·관계·번영도는 보정 블록, 숙련도는 아래 ptw_tick)
    for key in ('honor_pct', 'relation_pct', 'prosperity_pct'):
        if key not in keys:
            continue
        check(of(key), f'PTW-C05: {key} 보정 블록이 없다')
        for r, blk in of(key):
            hk = cat[key]['hooks'][r['hook']]
            for pct, x, want in ((150, 1, 15), (50, 1, 5), (150, -1, -15), (50, -1, -5), (101, 1, 10), (199, 1, 19), (100, 1, 10), (100, -1, -10), (0, 1, 10)):
                if hk.get('positive_only') and x < 0:
                    want = -10
                V = {n: 0 for n in No['var']}; V[f'ptw_{key}'] = pct
                got = sum(feed(blk, V, x) for _ in range(10))
                check(got == want, f'PTW-C05: {r["script"]}({key}) {pct}%에서 {x:+d}을 10번: 합계 {got}(기대 {want})')
                if pct in (0, 100):
                    check(V.get(f'ptw_acc_{key}', 0) == 0, f'PTW-C05: {key} {pct}%에서 누적 변수를 건드림')

    # ---- PTW-Z1: 부대 주급 합계 %가 화면(콜백)과 실제 지출(주간 예산)에 같은 비율로 걸린다
    if 'wage_pct' in keys:
        rb = of('wage_pct')
        check(sorted(r['target'] for r, _ in rb) == ['prsnt:prsnt_budget_report', 'script:game_get_total_wage'], f'PTW-Z1: 부대 주급 훅의 자리 {[r["target"] for r, _ in rb]}')
        for r, blk in rb:
            for pct, want in ((0, 75900), (100, 75900), (10, 7590), (50, 37950), (200, 151800)):
                V = {n: 0 for n in No['var']}; V['ptw_wage_pct'] = pct; got = feed(blk, V, 75900)
                check(got == want, f'PTW-Z1: {r["script"]} {pct}%에서 75900 → {got}(기대 {want})')

    # ---- PTW-C07: 큰 배율의 곱이 32비트를 넘지 않는다
    for key in ('wage_pct', 'prisoner_price_pct', 'honor_pct', 'prosperity_pct'):
        if key not in keys:
            continue
        for r, blk in of(key):
            V = {n: 0 for n in No['var']}; V[f'ptw_{key}'] = 40000; got = feed(blk, V, 100000)
            check(0 < got <= LIM and got == 20000000, f'PTW-C07: {r["script"]}({key}) 40000%에 100000: {got}(기대 20000000)')
            V = {n: 0 for n in No['var']}; V[f'ptw_{key}'] = 100; got = feed(blk, V, 100000000)
            check(got == 100000000, f'PTW-C07: {key} 100%에서 큰 값이 잘림 {got}')
            V = {n: 0 for n in No['var']}; V[f'ptw_{key}'] = 300; got = feed(blk, V, 1234)
            check(got == 3702, f'PTW-C07: {key} 보통 값의 결과가 달라짐 {got}')

    # ---- ptw_tick 해석기
    if 'ptw_tick' not in So:
        return
    GET = dict(troop_get_attribute_points='attr', troop_get_skill_points='skill', troop_get_proficiency_points='wp')
    SET = dict(troop_set_attribute_points='attr', troop_set_skill_points='skill', troop_set_proficiency_points='wp')

    def troop(hero, **kw):
        return dict(dict(hero=hero, xp=1000, level=10, attr=0, skill=0, wp=0, prof=[100] * 7, slots={}, sxp=1000), **kw)

    def tick(V, stacks, T):
        """ptw_tick 한 번. stacks = 지금 부대의 병종 번호들, T[병종] = troop(). 보정 기록 [(종류, 병종·무기, 양)]을 돌려준다."""
        rec = []

        def world(n, a, val, put):
            if n == 'party_get_num_companion_stacks':
                put(a[0], len(stacks))
            elif n == 'party_stack_get_troop_id':
                put(a[0], stacks[val(a[2])])
            elif n == 'troop_is_hero':
                return T[val(a[0])]['hero']
            elif n == 'troop_get_xp':
                put(a[0], T[val(a[1])]['xp'])
            elif n == 'add_xp_to_troop':
                T[val(a[1])]['xp'] += min(val(a[0]), 30000); rec.append(('xp', val(a[1]), val(a[0])))      # 엔진은 한 번에 30,000까지만 더한다(MISC-C01)
            elif n == 'troop_get_slot':
                put(a[0], T[val(a[1])]['slots'].get(val(a[2]), 0))
            elif n == 'troop_set_slot':
                T[val(a[0])]['slots'][val(a[1])] = val(a[2])
            elif n == 'troop_slot_eq':
                return T[val(a[0])]['slots'].get(val(a[1]), 0) == val(a[2])
            elif n == 'store_character_level':
                put(a[0], T[val(a[1])]['level'])
            elif n in GET:
                put(a[0], T[val(a[1])][GET[n]])
            elif n in SET:
                T[val(a[0])][SET[n]] = val(a[1])
            elif n == 'store_proficiency_level':
                put(a[0], T[val(a[1])]['prof'][val(a[2])])
            elif n == 'troop_raise_proficiency_linear':
                T[val(a[0])]['prof'][val(a[1])] += val(a[2]); rec.append(('prof', val(a[1]), val(a[2])))
            elif n == 'party_stack_get_experience':
                put(a[0], T[stacks[val(a[2])]]['sxp'])
            elif n == 'party_add_xp_to_stack':
                t = stacks[val(a[1])]; T[t]['sxp'] += val(a[2]); rec.append(('sxp', t, val(a[2])))
            else:
                raise AssertionError(f'해석기 밖 연산 {n}')
            return None
        mini(So['ptw_tick'][2], V, No['var'], world)
        return rec

    def fresh(**kw):
        V = {x: 0 for x in No['var']}
        V.update(ptw_player_xp_pct=100, ptw_hero_xp_pct=100, ptw_troop_xp_pct=100, ptw_prof_pct=100)
        if 'ptw_battle_flag' in No['var']:
            V.update(ptw_battle_xp_pct=100, ptw_train_xp_pct=100)      # 게임의 기본값(ptw_validate가 0을 100으로 바꾼다)
        V.update(kw)
        return V

    def lair(v8):
        """도적 소굴 칸 8이 v8일 때의 party_slot_eq 대역(mini의 world). 그 밖의 연산은 모른다."""
        def world(n, a, val, put):
            if n == 'party_slot_eq' and val(a[1]) == 8:
                return v8 == val(a[2])
            return strict(n, a, val, put)
        return world

    # PTW-C05(숙련도): 한 시간에 1씩 10번 오르면 150%는 더 준 양의 합이 5, 50%는 -5, 100%는 없음
    for pct, want in ((150, 5), (50, -5), (100, 0)):
        V = fresh(ptw_prof_pct=pct); T = {5: troop(True)}; tick(V, [5], T); extra = 0
        for _ in range(10):
            T[5]['prof'][0] += 1; extra += sum(x[2] for x in tick(V, [5], T) if x[0] == 'prof')
        check(extra == want and T[5]['prof'][0] == 110 + want, f'PTW-C05: 숙련도 {pct}%에서 +1을 10번: 더 준 합 {extra}(기대 {want})')
        if pct == 100:
            check(V.get('ptw_acc_prof_pct', 0) == 0, 'PTW-C05: 숙련도 100%에서 누적 변수를 건드림')

    # PTW-C07(ptw_tick): 40000%에서 경험치 100000이 올라도 더 주는 양이 양수이고 2,000,000,000을 넘지 않는다
    V = fresh(ptw_player_xp_pct=40000); T = {0: troop(True)}; tick(V, [0], T); T[0]['xp'] += 100000; rec = tick(V, [0], T)
    check({r_[0] for r_ in rec} == {'xp'} and 0 < sum(r_[2] for r_ in rec) <= LIM and all(0 < r_[2] <= 30000 for r_ in rec),
          f'PTW-C07: 플레이어 경험치 40000%에 100000: {len(rec)}번, 합 {sum(r_[2] for r_ in rec)}, {rec[:2]}')
    V = fresh(ptw_hero_xp_pct=200, ptw_troop_xp_pct=50); T = {5: troop(True), 7: troop(False)}; tick(V, [5, 7], T); T[5]['xp'] += 100; T[7]['sxp'] += 100
    check(tick(V, [5, 7], T) == [('xp', 5, 100), ('sxp', 7, -50)], 'PTW-C07: 보통 값의 경험치 보정이 달라짐')
    if 'ptw_battle_flag' in No['var']:      # 설정을 건드리지 않은 게임은 100·100으로 돈다: 출처 배율이 없던 때(0·0)와 같아야 한다
        got = []
        for pct, flag in ((0, 0), (100, 0), (100, 1)):
            V = fresh(ptw_hero_xp_pct=200, ptw_troop_xp_pct=50, ptw_battle_xp_pct=pct, ptw_train_xp_pct=pct); T = {5: troop(True), 7: troop(False)}; tick(V, [5, 7], T)
            T[5]['xp'] += 100; T[7]['sxp'] += 100; V['ptw_battle_flag'] = flag; got.append(tick(V, [5, 7], T))
        check(got[0] == got[1] == got[2] == [('xp', 5, 100), ('sxp', 7, -50)], f'MISC-T02: 출처 배율 100·100은 0·0과 같다: {got}')
    # 2026-12-07 출처 배율: 전투 표식이 없으면 전투 외 %, 있으면 전투 %를 대상별 배율에 곱하고 표식을 지운다
    if 'ptw_battle_flag' in No['var']:
        V = fresh(ptw_hero_xp_pct=200, ptw_train_xp_pct=50, ptw_battle_xp_pct=300); T = {5: troop(True), 7: troop(False)}; tick(V, [5, 7], T)
        T[5]['xp'] += 100; T[7]['sxp'] += 100
        check(tick(V, [5, 7], T) == [('sxp', 7, -50)], '출처 배율: 전투 외 50% x 동료 200% = 100%, 병사 50%')
        V['ptw_battle_flag'] = 1; T[5]['xp'] += 100; T[7]['sxp'] += 100
        r_ = tick(V, [5, 7], T); check(r_ == [('xp', 5, 500), ('sxp', 7, 200)] and V['ptw_battle_flag'] == 0, f'출처 배율: 전투 300%: {r_}, 표식 {V["ptw_battle_flag"]}')
        V = fresh(ptw_train_xp_pct=1, ptw_battle_xp_pct=1, ptw_player_xp_pct=50); T = {0: troop(True)}; tick(V, [0], T); T[0]['xp'] += 1000
        r_ = tick(V, [0], T); check(r_ == [('xp', 0, -990)], f'출처 배율: 1% x 50%는 1%로: {r_}')
        # MISC-C01: 30,000을 넘는 영웅 보정분은 나눠 넣는다(한 번에 넣으면 엔진이 넘는 만큼 버린다). 30,000까지와 음수는 한 번에
        V = fresh(ptw_battle_xp_pct=300); T = {0: troop(True), 5: troop(True)}; tick(V, [0, 5], T); T[0]['xp'] += 20000; T[5]['xp'] += 20000; V['ptw_battle_flag'] = 1
        r_ = tick(V, [0, 5], T); check(r_ == [('xp', 0, 30000), ('xp', 0, 10000), ('xp', 5, 30000), ('xp', 5, 10000)] and T[0]['xp'] == T[5]['xp'] == 1000 + 20000 + 40000,
                                       f'MISC-C01: 전투 300%에 증가 20,000: {r_}, 경험치 {T[0]["xp"]}(기대 61000)')
        for pct, up, want in ((300, 15000, 30000), (1, 50000, -49500)):
            V = fresh(ptw_battle_xp_pct=pct); T = {0: troop(True)}; tick(V, [0], T); T[0]['xp'] += up; V['ptw_battle_flag'] = 1
            r_ = tick(V, [0], T); check(r_ == [('xp', 0, want)], f'MISC-C01: 전투 {pct}%에 증가 {up}은 한 번에: {r_}')
        # MISC-C03: 두 배율의 곱은 40000%까지
        V = fresh(ptw_battle_xp_pct=40000, ptw_player_xp_pct=40000); T = {0: troop(True)}; tick(V, [0], T); T[0]['xp'] += 1000; V['ptw_battle_flag'] = 1
        r_ = tick(V, [0], T); check(sum(x[2] for x in r_) == 399000 and len(r_) == 14 and T[0]['xp'] == 1000 + 1000 + 399000,
                                    f'MISC-C03: 40000 x 40000에 증가 1,000: {len(r_)}번, 합 {sum(x[2] for x in r_)}(기대 399000)')
        # MISC-T03: 전투가 끝남(훅이 세운 표식) → 다음 추적이 전투 배율
        bx = {r['target']: blk for r, blk in of('battle_xp_pct')}; LAIR = 'menu:menu_bandit_lair'
        SCR = ('script:count_mission_casualties_from_agents', 'script:party_give_xp_and_gold')
        check(sorted(bx) == [LAIR, *SCR], f'MISC-T03: battle_xp_pct 표식 블록 셋: {sorted(bx)}')
        for t, world, pct, want in [(t, strict, p_, w_) for t in SCR for p_, w_ in ((300, 1), (0, 0))] + [(LAIR, lair(v8), p_, w_) for v8, p_, w_ in ((0, 300, 0), (1, 300, 1), (2, 300, 1), (2, 0, 0))]:
            if t in bx:
                V = fresh(ptw_battle_xp_pct=pct); mini(bx[t], V, No['var'], world)
                check(V['ptw_battle_flag'] == want, f'MISC-T03: {t} 배율 {pct}: 표식 {V["ptw_battle_flag"]}(기대 {want})')
        for v8, want in ((2, [('xp', 5, 500), ('sxp', 7, 200)]), (0, [('sxp', 7, -50)])) if LAIR in bx else ():
            V = fresh(ptw_hero_xp_pct=200, ptw_train_xp_pct=50, ptw_battle_xp_pct=300); T = {5: troop(True), 7: troop(False)}; tick(V, [5, 7], T)
            T[5]['xp'] += 100; T[7]['sxp'] += 100; mini(bx[LAIR], V, No['var'], lair(v8))
            r_ = tick(V, [5, 7], T); check(r_ == want and V['ptw_battle_flag'] == 0, f'MISC-T03: 소굴 칸 8이 {v8}인 뒤의 추적: {r_}(기대 {want}), 표식 {V["ptw_battle_flag"]}')

    # ---- PTW-C10: 레벨당 포인트의 음수 가감에서 빼지 못한 몫을 빚으로 적고 나중에 받은 포인트에서 뺀다
    for name, key in (('attr', 'attr_points_add'), ('skill', 'skill_points_add'), ('wp', 'weapon_points_add')):
        V = fresh(**{f'ptw_{key}': -1}); T = {0: troop(True)}; tick(V, [0], T)
        T[0]['level'] += 1; tick(V, [0], T)                  # 받은 포인트를 이미 다 써서 0
        check(T[0][name] == 0, f'PTW-C10: {name} 포인트가 0에 머물지 않음 {T[0][name]}')
        tick(V, [0], T); check(T[0][name] == 0, f'PTW-C10: {name} 다음 시간에 값이 달라짐')
        T[0]['level'] += 1; T[0][name] = 3; tick(V, [0], T)
        check(T[0][name] == 1, f'PTW-C10: {name} 다음 레벨에서 받은 3에서 2가 빠지지 않음(남은 {T[0][name]}, 기대 1)')
        T[0]['level'] += 1; T[0][name] = 4; tick(V, [0], T)
        check(T[0][name] == 3, f'PTW-C10: {name} 빚을 갚은 뒤에도 더 뺌(남은 {T[0][name]}, 기대 3)')
        # 양수 가감·0에서는 그대로이고 빚 칸을 쓰지 않는다
        for add, want in ((2, 3), (0, 1)):
            V = fresh(**{f'ptw_{key}': add}); T = {0: troop(True)}; tick(V, [0], T); T[0]['level'] += 1; T[0][name] = 1; tick(V, [0], T); tick(V, [0], T)
            check(T[0][name] == want and not any(v for s, v in T[0]['slots'].items() if s >= 900), f'PTW-C10: {name} 가감 {add}: {T[0][name]}(기대 {want}), 슬롯 {T[0]["slots"]}')
    # 빚 3에 포인트 2: 2만 빼고 빚 1이 남는다. 빚을 갚은 시간에도 전투로 오른 숙련도 보정은 그대로다
    V = fresh(ptw_weapon_points_add=-3, ptw_prof_pct=200); T = {0: troop(True)}; tick(V, [0], T); T[0]['level'] += 1; tick(V, [0], T); tick(V, [0], T)
    T[0]['wp'] = 2; T[0]['prof'][0] += 3; rec = tick(V, [0], T)
    check(T[0]['wp'] == 0 and rec == [('prof', 0, 3)], f'PTW-C10: 빚 3에 포인트 2: 남은 {T[0]["wp"]}, 숙련도 보정 {rec}')
    T[0]['wp'] = 5; T[0]['prof'][0] += 2; rec = tick(V, [0], T)
    check(T[0]['wp'] == 4 and rec == [('prof', 0, 2)], f'PTW-C10: 남은 빚 1: 남은 {T[0]["wp"]}, 숙련도 보정 {rec}')

    # ---- PTW-C11: 부대를 떠났다 돌아온 병사 스택은 돌아온 시간에 기준만 새로 잡는다
    V = fresh(ptw_troop_xp_pct=200); T = {7: troop(False), 9: troop(False)}
    check(tick(V, [7, 9], T) == [], 'PTW-C11: 첫 추적에서 보정함')
    T[7]['sxp'] += 100; T[9]['sxp'] += 30
    check(tick(V, [7, 9], T) == [('sxp', 7, 100), ('sxp', 9, 30)], 'PTW-C11: 계속 부대에 있던 스택의 보정이 달라짐')
    tick(V, [9], T); T[7]['sxp'] = 5000                 # 7번 스택이 한 시간 빠졌다가 경험치가 달라져 돌아온다
    T[9]['sxp'] += 10; rec = tick(V, [7, 9], T)
    check(rec == [('sxp', 9, 10)], f'PTW-C11: 돌아온 시간에 보정함 {rec}')
    T[7]['sxp'] += 50; rec = tick(V, [7, 9], T)
    check(rec == [('sxp', 7, 50)], f'PTW-C11: 돌아온 다음 시간의 보정 {rec}')
    # 옛 세이브(추적 번호 0, 슬롯 181 = 0, 기준 슬롯에 값): 고치기 전처럼 첫 추적부터 보정한다
    V = fresh(ptw_troop_xp_pct=200); T = {8: troop(False, sxp=1100, slots={pt.SLOT_XP: 1001})}
    check(tick(V, [8], T) == [('sxp', 8, 100)], 'PTW-C11: 옛 세이브의 기준값을 쓰지 않음')
    # 영웅의 슬롯 181은 레벨 기준 그대로
    V = fresh(); T = {5: troop(True, level=17)}; tick(V, [5], T)
    check(T[5]['slots'].get(pt.SLOT_LEVEL) == 18, 'PTW-C11: 영웅의 슬롯 181이 레벨 기준이 아님')

    # ---- PTW-C06: 관계를 목표값에 맞추는 원본 호출은 관계 배율을 받지 않는다
    if 'relation_pct' not in keys:
        return
    fac = lambda n: No['fac'].index(n)  # noqa: E731
    K1, SUP = fac('fac_kingdom_1'), fac('fac_player_supporters_faction')
    MODEL = ('set_player_relation_with_faction', 'player_leave_faction', 'change_player_relation_with_faction')
    NOOP = ('party_set_slot', 'party_set_banner_icon', 'troop_set_faction', 'str_store_troop_name', 'display_message', 'unlock_achievement', 'party_set_flags',
            'str_store_faction_name_link', 'troop_remove_gold')

    def relation_vm(scripts, V, rel, name, *params):
        """스크립트 name을 인수와 함께 돌린다. rel = {frozenset(세력 둘): 관계}. 부른 다른 스크립트 이름 목록을 돌려준다."""
        calls = []; stack = []

        def call(nm, ps):
            saved = {k: V.pop(k) for k in [k for k in V if re.fullmatch(r'l\d+', k)]}
            stack.append(ps); mini(scripts[nm], V, No['var'], world); stack.pop()
            for k in [k for k in V if re.fullmatch(r'l\d+', k)]:
                del V[k]
            V.update(saved)

        def world(n, a, val, put):
            if n in ('store_script_param_1', 'store_script_param_2'):
                put(a[0], stack[-1][int(n[-1]) - 1])
            elif n == 'store_script_param':
                put(a[0], stack[-1][val(a[1]) - 1])
            elif n == 'call_script':
                nm = No['script'][a[0] & MK]
                if nm in MODEL:
                    call(nm, [val(x) for x in a[1:]])
                else:
                    calls.append(nm)
            elif n == 'store_relation':
                put(a[0], rel.get(frozenset((val(a[1]), val(a[2]))), 0))
            elif n == 'set_relation':
                rel[frozenset((val(a[0]), val(a[1])))] = val(a[2])
            elif n in ('party_slot_eq', 'quest_slot_eq'):
                return False
            elif n in ('party_get_slot', 'faction_get_slot', 'troop_get_slot', 'store_troop_gold'):
                put(a[0], 0)
            elif n not in NOOP:
                raise AssertionError(f'해석기 밖 연산 {n}')
            return None
        call(name, list(params))
        return calls
    scripts = {n: So[n][2] for n in MODEL}
    amod = type('M', (), {})(); amod.kinds = dict(pi.KINDS); amod.N = No
    # 18단계 DFES가 같은 스크립트를 한 번 더 감싼 모양(dfes_sites.py: :l90에 담았다가 되돌린다)
    outer = dict(scripts, set_player_relation_with_faction=ph.assemble(['assign :l90 ptw_relation_pct', 'assign ptw_relation_pct 0'], amod, 't')
                 + [list(o) for o in scripts['set_player_relation_with_faction']] + ph.assemble(['assign ptw_relation_pct :l90'], amod, 't'))
    for pct in (200, 50, 100, 0):
        for label, sc in (('11단계', scripts), ('DFES 훅이 겹친 모양', outer)):
            V = {x: 0 for x in No['var']}; V.update(ptw_relation_pct=pct, players_kingdom=K1); rel = {frozenset((K1, SUP)): 10}
            relation_vm(sc, V, rel, 'player_leave_faction', 0)
            check(rel[frozenset((K1, SUP))] == -40, f'PTW-C06: {label} {pct}%에서 player_leave_faction 뒤 옛 세력 관계 {rel[frozenset((K1, SUP))]}(기대 -40)')
            check(V['ptw_relation_pct'] == pct and V.get('ptw_acc_relation_pct', 0) == 0, f'PTW-C06: {label} {pct}%: 호출 뒤 배율 {V["ptw_relation_pct"]}, 누적 {V.get("ptw_acc_relation_pct")}')
            V = {x: 0 for x in No['var']}; V.update(ptw_relation_pct=pct); rel = {frozenset((K1, SUP)): -7}
            relation_vm(sc, V, rel, 'set_player_relation_with_faction', K1, 25)
            check(rel[frozenset((K1, SUP))] == 25 and V['ptw_relation_pct'] == pct, f'PTW-C06: {label} {pct}%에서 set_player_relation_with_faction 25 -> {rel[frozenset((K1, SUP))]}, 배율 {V["ptw_relation_pct"]}')
    # 보호 밖의 보통 호출은 배율을 그대로 받는다
    V = {x: 0 for x in No['var']}; V.update(ptw_relation_pct=200); rel = {frozenset((K1, SUP)): 0}
    relation_vm(scripts, V, rel, 'change_player_relation_with_faction', K1, 5)
    check(rel[frozenset((K1, SUP))] == 10, f'PTW-C06: 보통 관계 변화 +5가 200%에서 {rel[frozenset((K1, SUP))]}')
    # 감싸는 자리를 못 찾거나(표식 연산·expect), 원본의 지역 변수가 감싸는 훅의 번호와 겹치면 멈춘다
    gi = [i for i, h in enumerate(cat['relation_pct']['hooks']) if h['type'] == 'guard' and 'after' in h]
    check(len(gi) == 1, f'PTW-C06: 표식 연산이 있는 감싸는 훅 {len(gi)}개')
    for ch, why in ((dict(expect='call_script update_all_notes'), 'expect'), (dict(after='store_sub :l7 -41 :l6'), '표식 연산')):
        if not gi:
            break
        c2 = dict(cat); s2 = dict(cat['relation_pct']); s2['hooks'] = list(s2['hooks']); s2['hooks'][gi[0]] = dict(s2['hooks'][gi[0]], **ch); c2['relation_pct'] = s2
        try:
            pt.build(SRC, os.path.join(tmp, 'guard_' + why[:2]), keys, c2); check(False, f'PTW-C06: 어긋난 감싸는 훅 {ch}를 막지 않음')
        except pi.PortError as e:
            check(why in str(e), f'PTW-C06: 어긋난 감싸는 훅 {ch}: 다른 이유로 막힘 {e}')
    d = os.path.join(tmp, 'l90'); shutil.copytree(SRC, d, ignore=lambda dd, fs: [f for f in fs if not f.endswith('.txt') and f != 'module.ini'])
    L = read_lines(os.path.join(d, 'scripts.txt')); i = L.index('set_player_relation_with_faction -1') + 1
    l3, l90 = str((17 << pt.TAG_SHIFT) | 3), str((17 << pt.TAG_SHIFT) | 90); check(l3 in L[i].split(), '시험 준비: :l3이 없다')
    L[i] = ' '.join(l90 if x == l3 else x for x in L[i].split(' ')); write_lines(os.path.join(d, 'scripts.txt'), L)
    try:
        pt.build(d, os.path.join(tmp, 'l90_out'), keys, cat); check(False, 'PTW-C06·OMCS-C06: 원본이 :l90을 쓰는 스크립트를 감싸는 것을 막지 않음')
    except pi.PortError as e:
        check('지역 변수' in str(e), f'PTW-C06·OMCS-C06: 다른 이유로 막힘 {e}')


def screen(ops, N):
    """불러오기 트리거를 따라가 만든 겹침 목록을 돌려준다: [dict(op, args(기호), x, y, size, area, color, inside(스크롤 영역 안인지))]."""
    K = dict(pi.KINDS); K[20] = 'mesh'
    pos, out, by, inside = {}, [], {}, False
    for o in ops:
        s = ph.sym(o, N, K).split(); n, a = s[0], s[1:]
        if n.startswith('create_'):
            by[a[0]] = dict(op=n, args=a[1:], x=None, y=None, size=None, area=None, color=None, inside=inside); out.append(by[a[0]])
        elif n in ('position_set_x', 'position_set_y'):
            pos.setdefault(a[0], [0, 0])[n[-1] == 'y'] = int(a[1]) if a[1].lstrip('-').isdigit() else None      # 변수로 정한 자리(원본 화면)는 모른다
        elif n == 'overlay_set_position':
            by[a[0]]['x'], by[a[0]]['y'] = pos[a[1]]
        elif n == 'overlay_set_size':
            by[a[0]]['size'] = tuple(pos[a[1]])
        elif n == 'overlay_set_area_size':
            by[a[0]]['area'] = tuple(pos[a[1]])
        elif n == 'overlay_set_color':
            by[a[0]]['color'] = int(a[1])
        elif n == 'set_container_overlay':
            inside = a[0] != '-1'
    return out


def design(cat, keys, o1, No, Po):
    """최종 검수 DSN-27(091 Pendor Tweaks 설정, 089의 Pendor Tweaks 버튼)·DSN-19(기본값 붉은 글자)."""
    import pf_settings as ps
    N = dict(No); N['mesh'] = pf.mesh_names(o1)
    with open(os.path.join(o1, 'quick_strings.txt'), 'rb') as fh:
        Q = {x.split(' ', 1)[0]: x.split(' ', 1)[1].strip().replace('_', ' ').replace('{!}', '') for x in fh.read().decode('utf-8', 'replace').split('\n') if x.startswith('qstr_ptw_')}
    sets = [cat[k] for k in keys]
    sc = screen(parse_block(Po[pt.PRSNT][1].split(), 1)[0], N)
    # (바) 스크롤 영역: 높이 = 줄 간격 x 보이는 줄 수 - 소제목이 내려간 만큼, 아래 끝은 알림 구역(y 85~190) 위
    area = [o for o in sc if o['area']]
    check(len(area) == 1 and (area[0]['x'], area[0]['y']) + area[0]['area'] == pt.AREA, f'스크롤 영역 {[(o["x"], o["y"], o["area"]) for o in area]}')
    ax, ay, aw, ah = pt.AREA
    # 수정 지시서 7 추가 작업 DSN-60: 소제목을 줄보다 6 아래에 놓으면(HEAD_DY -6, 앞 8) 영역의 처음 위치(맨 위 소제목의 위 끝)가 14 내려간다.
    # 위 끝 640은 그대로 두고 높이를 그만큼 줄여(442 -> 428) 처음 위치에서 보이는 줄을 앞과 같게 한다. 앞의 검사는 '높이 = 줄 간격 x 정수'였다
    check(pt.HEAD_DY == -6 and ah == pt.ROW_H * pt.VIEW_ROWS - (8 - pt.HEAD_DY) == 428 and ay + ah == 640 and pt.HEAD_H == pt.ROW_H,
          f'DSN-60 영역 높이 {ah} = 줄 간격 {pt.ROW_H} x {pt.VIEW_ROWS}줄 - 소제목이 내려간 만큼 {8 - pt.HEAD_DY}, 위 끝 {ay + ah}(640), HEAD_DY {pt.HEAD_DY}')
    check(ay >= 190 and ay + ah <= 650 and ax >= 0 and ax + aw <= 1000, f'영역 아래 끝 {ay}(190 이상), 위 끝 {ay + ah}')
    inner = [o for o in sc if o['inside']]
    heads = [o for o in inner if o['op'] == 'create_text_overlay' and o['color'] is not None]
    labels = [o for o in inner if o['op'] == 'create_text_overlay' and o['args'][1] == '8']
    infos = [o for o in inner if o['op'] == 'create_text_overlay' and o['args'][0].startswith('qstr_ptw_info_') and o['color'] is None]
    boxes = [o for o in inner if o['op'] in ('create_number_box_overlay', 'create_simple_text_box_overlay')]
    lines = sorted({o['y'] for o in labels + infos} | {o['y'] - pt.HEAD_DY for o in heads}, reverse=True)
    check(len(lines) == len(sets) + len(heads) + len(infos) and {a - b for a, b in zip(lines, lines[1:])} == {pt.ROW_H}, f'모든 줄이 한 간격({pt.ROW_H})으로 놓인다 {sorted({a - b for a, b in zip(lines, lines[1:])})}')
    # 처음 위치: 맨 위 줄은 소제목. 영역 위 끝 = 맨 위 요소의 위 끝(글자 높이 20 x 크기). 그 아래로 줄 간격마다 한 줄이라, 영역 아래 끝에 걸치는 줄이 없다
    top = max(o['y'] + 20 for o in heads); cut = []
    for o in inner:
        lo, hi = (o['y'] + 5, o['y'] + 17) if o['op'] == 'create_text_overlay' else (o['y'], o['y'] + 26)      # 글자의 획 범위, 입력 상자 높이
        if top - hi < ah < top - lo:
            cut.append((o['op'], o['args'][:1], o['y']))
    check(not cut, f'처음 위치에서 영역 아래 끝에 걸쳐 잘리는 요소 {cut[:4]}')
    # DSN-60: 맨 위 요소는 소제목이고(잘리지 않는다), 소제목은 앞 줄과 40·자기 묶음 첫 줄과 28. 소제목 글자(획 y + 5 ~ y + 17)는 아래 첫 줄의 라벨·입력 상자(높이 26), 위 줄과 겹치지 않는다
    span = lambda o: (o['y'] + 5, o['y'] + 17) if o['op'] == 'create_text_overlay' else (o['y'], o['y'] + 26)      # noqa: E731
    rows_y = sorted({o['y'] for o in labels + infos}); g60 = []
    for o in heads:
        up = [y_ for y_ in rows_y if y_ > o['y']]; dn = [y_ for y_ in rows_y if y_ < o['y']]
        near = [x for x in inner if x is not o and any(abs(x['y'] - r_) <= 1 for r_ in ([min(up)] if up else []) + ([max(dn)] if dn else []))]      # 글자 상자는 줄보다 1 위
        lap = [x['args'][:1] for x in near if span(x)[0] < span(o)[1] and span(o)[0] < span(x)[1]]
        g60.append((Q[o['args'][0]], min(up) - o['y'] if up else None, o['y'] - max(dn) if dn else None, lap))
    check(pt.HEAD_DY < 0 and max(span(o)[1] for o in inner) <= top and max(heads, key=lambda o: o['y'])['y'] + 20 == top and all(g[2] == 28 and g[1] in (None, 40) and not g[3] for g in g60)
          and sum(g[1] is None for g in g60) == 1, f'DSN-60 소제목 간격(이름, 앞 줄과, 첫 줄과, 겹친 요소) {[g for g in g60 if g[2] != 28 or g[1] not in (None, 40) or g[3]][:3]} {g60[:2]}')
    # (마) 소제목: 묶음 바로 위 줄, 항목 열의 왼쪽 끝, 어두운 적갈색
    cats = []
    for s in sets:
        if s['cat'] not in cats:
            cats.append(s['cat'])
    hx = round(pt.LABEL_X - ps.TEXT_REAL * max(ps.text_w(pt.label(s), 850) for s in sets))
    check([Q[o['args'][0]] for o in heads] == cats + ['최대값 (빌드 설정)'] and all(o['x'] == hx == pt.head_x(sets) and o['color'] == pt.HEAD_COLOR == 0x600000 for o in heads),
          f'소제목 자리·색 {[(Q[o["args"][0]], o["x"], hex(o["color"])) for o in heads][:3]} 기대 x {hx}')
    first = {c: next(o['y'] for o, s in zip(labels, [s for c2 in cats for s in sets if s['cat'] == c2]) if s['cat'] == c) for c in cats}      # 화면은 묶음 순서로 그린다
    check(all(o['y'] - pt.HEAD_DY - pt.ROW_H == first[Q[o['args'][0]]] for o in heads[:-1]), '소제목은 그 묶음 첫 항목의 바로 윗줄')
    check(all(o['x'] == pt.LABEL_X and o['size'] == (850, 850) for o in labels) and all(o['x'] == pt.BOX_X for o in boxes) and len(boxes) == len(labels) == len(sets), '항목 라벨·입력 상자 열')
    left = min((pt.LABEL_X - ps.TEXT_REAL * ps.text_w(pt.label(s), 850), s['key']) for s in sets)      # 라벨은 오른쪽 끝이 LABEL_X에 맞는 글이라 이름이 길면 왼쪽으로 나간다
    check(left[0] >= 20, f'항목 라벨 왼쪽 끝이 영역 안: 가장 긴 라벨 {left[1]}의 왼쪽 끝 {left[0]:.1f}(20 이상이어야 한다)')
    check(all(o['x'] >= 20 and o['x'] + 0.82 * ps.text_w(Q[o['args'][0]], 800) <= aw for o in infos) and all(o['x'] + 0.82 * ps.text_w(Q[o['args'][0]], 1000) <= aw for o in heads),
          f'안내 줄이 영역 너비 안 {[(o["x"], round(0.82 * ps.text_w(Q[o["args"][0]], 800))) for o in infos]}')
    # (사)(아) 문구
    # 수정 지시서 7 DSN-61: 아래 안내 문단에 Battle Size가 없고(게임의 한국어 옵션 이름은 전투 규모), 여는 괄호 앞은 모두 띄운다
    para = [Q['qstr_ptw_info_head']] + [Q[f'qstr_ptw_info_{j}'] for j in range(4)]
    glued = [t for t in para if any(ch == '(' and i_ and t[i_ - 1] != ' ' for i_, ch in enumerate(t))]
    check(not [t for t in para if 'Battle Size' in t] and not glued and para[0] == '최대값 (빌드 설정)' and para[3] == '한 번에 투입하는 병사 수는 게임 옵션의 전투 규모에서 바꿉니다 (WSE2에서 9100까지)'
          and 'tweaks.json의 build' in para[4], f'DSN-61 안내 문단 {para[0]} / {para[3]} / 괄호 앞을 붙인 줄 {glued}')
    check(Q['qstr_ptw_note'] == '기본값은 원본 게임과 같은 동작입니다.' and not [k for k, v in Q.items() if '저장 0' in v], f"안내 문구 {Q['qstr_ptw_note']}")
    lab = {k: Q[f'qstr_ptw_{k}'] for k in keys}
    bad = [v for k, v in lab.items() if v.count('(') != 1 or v.count(')') != 1 or f'원본 {cat[k]["default"]}' in v.replace(f'기본 {cat[k]["default"]}', '')]
    check(not bad, f'라벨의 괄호는 하나, 기본값과 같은 (원본 n)은 없다 {bad[:3]}')
    check(lab.get('party_base') == '기본 부대 규모 (기본 15, 1~1500, 다음 계산)', f"라벨 꼴 {lab.get('party_base')}")
    check(lab.get('food_limit_pct') == '영지 식량 저장 한도 % (원본 도시 10000, 마을 350, 기본 100, 1~40000, 다음 계산)', f"기본값과 다른 원본 값은 한 괄호 안에 {lab.get('food_limit_pct')}")
    check('1 미만은 쌓아서 반영' in lab.get('prosperity_pct', ''), f"번영도 설정의 괄호 글은 남는다 {lab.get('prosperity_pct')}")
    check(all(pt.label(dict(cat[k], hooks=[])).endswith(', 미연결)') and pt.label(dict(cat[k], hooks=[])).count('(') == 1 for k in keys[:3]), '연결되지 않은 설정의 표시도 같은 괄호 안')
    # (라) 제목과 틀, (자) 기본값 붉은 글자
    outer = [o for o in sc if not o['inside']]
    title = [o for o in outer if o['args'][:1] == ['qstr_ptw_title']]; icon = [o for o in outer if o['op'] == 'create_mesh_overlay' and o['args'][0].startswith('mesh_ic_')]
    plates = sorted((o['x'], o['y'], o['size'][0] // 50, o['size'][1] // 50) for o in outer if o['op'] == 'create_mesh_overlay' and o['args'][0] == 'mesh_white_plane')
    check(len(title) == 1 and (title[0]['x'], title[0]['y']) == (500, 690) and title[0]['args'][1] == '16', f'제목 위쪽 가운데 {[(o["x"], o["y"]) for o in title]}')
    if 'mesh_ic_barracks' in N['mesh']:
        tw = ps.text_w(Q['qstr_ptw_title'])
        check([(o['args'][0], o['x'], o['y'], o['size']) for o in icon] == [('mesh_ic_settings', 54, 682, (380, 380))] and 54 + 27 <= 500 - tw / 2, f'제목 왼쪽 아이콘 {[(o["args"][0], o["x"], o["y"]) for o in icon]}')
    else:
        check(not icon, '아이콘 메시가 없는 입력에서는 아이콘을 그리지 않는다')
    check(plates == [(36, 14, 928, 60), (50, 678, 900, 2)], f'틀(하단 바, 제목 아래 선) {plates}')
    rst = [o for o in outer if o['args'][:1] == ['qstr_ptw_reset']]; done = [o for o in outer if o['args'][:1] == ['str_done']]
    check(len(rst) == 1 and rst[0]['color'] == 0xAA2200 and done and done[0]['color'] is None, f'기본값 버튼의 글자색 {[o["color"] for o in rst]}')
    check(Q['qstr_ptw_reset'] == '기본값', f'기본값 버튼의 이름: {Q["qstr_ptw_reset"]}')      # 2차 V097: 한 쪽짜리 다른 설정 화면과 같은 이름
    # 알림 구역(x 20~360, y 85~190): 영역은 위, 하단 버튼(크기 없는 게임 버튼 138 x 41, [y - 2, y + 39])은 아래
    check(all(o['y'] + 39 <= 85 for o in rst + done) and ay >= 190, '알림 구역 침범 없음')
    # (차) 089: Pendor Tweaks 버튼은 글자가 줄지 않는 폭, Pendor 기능·완료와 같은 높이, 서로 겹치지 않는다
    hook = next(x for x in Po[pt.HOOK_PRSNT][1:] if float(x.split()[0]) == -60.0)
    hs = {o['args'][0]: o for o in screen(parse_block(hook.split(), 1)[0], N) if o['op'] == 'create_game_button_overlay'}
    b = hs['qstr_ptw_open']; bw, bh = b['size'] or (0, 0)
    need = sum(17 if ord(c) > 127 else 12 if c == ' ' else 10 for c in Q['qstr_ptw_open']) * bh / 38      # 버튼 글자 폭(높이 38에서 한글 17, 빈칸 12, 나머지 10)
    # 수정 지시서 7 DSN-59: 폭 250 이상, 글 좌우 여백 12 이상(앞 폭 216, 여백 기준 10)
    check(bh == 41 and bw >= 250 and (0.78 * bw - need) / 2 >= 12, f'Pendor Tweaks 버튼 {bw} x {bh}: 글자 여백 {(0.78 * bw - need) / 2:.1f}(DSN-59: 폭 250 이상, 여백 12 이상)')
    spans = {'ptw': (b['x'] - bw / 2, b['x'] + bw / 2, b['y'], b['y'] + bh)}
    for k, o in hs.items():
        if k != 'qstr_ptw_open' and o['size'] is None and o['y'] is not None and o['y'] < 100:
            spans[k] = (o['x'] - 69, o['x'] + 69, o['y'] - 2, o['y'] + 39)      # 크기를 정하지 않은 게임 버튼(캡처 089 실측)
    others = [v for k, v in spans.items() if k != 'ptw']
    check(len(others) >= 1 and all(v[2:] == spans['ptw'][2:] for v in others), f'같은 줄 버튼과 높이·세로 자리가 같다(글자 크기는 버튼 높이를 따른다) {spans}')
    check(spans['ptw'][1] <= 960 and all(v[1] <= spans['ptw'][0] or v[0] >= spans['ptw'][1] for v in others), f'버튼이 서로 겹치지 않는다 {spans}')
    if 'qstr_pf_open' in hs:
        check(hs['qstr_pf_open']['size'] is None and (hs['qstr_pf_open']['x'], hs['qstr_pf_open']['y']) == (200, 24), 'Pendor 기능 버튼은 그대로(크기 없음: 캡처 089에서 글자가 줄지 않았다)')


def layout_tests(src, tmp):
    """2차 BLD-C02: 결과 배치가 배치 파일과 다르면 --update-layout 없이는 실패로 끝난다(체인이 모르고 지나가지 않게). 추적 파일은 읽기만 하고 사본으로 본다.
    빼는 것은 vars가 아니라 pad_vars의 끝이다: vars에서 빼면 생성기가 빠진 변수를 pad_vars 끝에 넣어 (다)의 사본이 추적 파일과 달라진다."""
    print('11. 배치 파일과 다른 결과(2차 BLD-C02)')
    with open(pt.DEF_LAYOUT, encoding='utf-8') as f:
        real = json.load(f)
    short = dict(real, pad_vars=real['pad_vars'][:-1]); bp = os.path.join(tmp, 'bld2_layout.json')
    with open(bp, 'w', encoding='utf-8') as f:
        json.dump(short, f, ensure_ascii=False)

    def run(name, layout, *extra):
        r = subprocess.run([sys.executable, '-I', '-X', 'utf8', pt.__file__, src, os.path.join(tmp, name), '--layout', layout, *extra], capture_output=True, text=True, encoding='utf-8')
        with open(bp, encoding='utf-8') as f:
            return r.returncode, r.stdout + r.stderr, json.load(f)
    code, out, _ = run('bld2_a', pt.DEF_LAYOUT)
    check(code == 0 and '다름' not in out, f'BLD-C02 (가): 지금 배치로 실패하거나 다르다고 나온다 {code} {out[-200:]}')
    code, out, now = run('bld2_b', bp)
    check(code != 0 and '중단: 결과가 배치 고정 목록' in out and now == short, f'BLD-C02 (나): 끝 변수가 빠진 배치로도 성공 종료하거나 배치 파일을 바꿈 {code} {out[-200:]}')
    code, out, now = run('bld2_c', bp, '--update-layout')
    check(code == 0 and now == real, f'BLD-C02 (다): --update-layout으로 추적 파일과 같은 목록이 되지 않는다 {code} {out[-200:]}')


def main():
    if SRC is None:
        raise SystemExit('사용: py -I -X utf8 tools/wbmerge/test_ptw_tweaks.py <체인 출력의 base10b>')
    cat = pt.load_catalog(pt.DEF_CATALOG); keys = pt.read_select(pt.DEF_SELECT, cat)
    check(keys, '빌드 선택 목록이 비어 있다')
    old = [k for k, t in cat.items() if any(x in t['name'] for x in ('통솔', '카리스마'))]
    check(not old, f'설정 이름이 게임 화면의 이름(지도력, 매력)과 다르다: {old}')
    tmp = tempfile.mkdtemp(prefix='ptw_test_')
    try:
        # 1. 항등
        print('1. 항등')
        o0 = os.path.join(tmp, 'none'); log = pt.build(SRC, o0, [], cat)
        check(log['identity'], '항등 로그가 아님')
        diff = [f for f in txts(SRC) if not filecmp.cmp(os.path.join(SRC, f), os.path.join(o0, f), shallow=False)]
        check(not diff, f'항등 출력이 다름: {diff}')

        # 2. 적용
        print('2. 적용')
        o1 = os.path.join(tmp, 'all'); log = pt.build(SRC, o1, keys, cat, None, pt.load_build(pt.DEF_CATALOG))
        changed = [f for f in txts(SRC) if not filecmp.cmp(os.path.join(SRC, f), os.path.join(o1, f), shallow=False)]
        tick = any(hk['type'] == 'tick' for k in keys for hk in cat[k].get('hooks', []))
        has_simple = any('simple' in hk for k in keys for hk in cat[k].get('hooks', []))
        has_menu = any('menu' in hk for k in keys for hk in cat[k].get('hooks', []))
        want_files = {'variables.txt', 'quick_strings.txt', 'scripts.txt', 'presentations.txt'} | ({'simple_triggers.txt'} if tick or has_simple else set()) \
            | ({'menus.txt'} if has_menu else set())
        bc = pt.load_build(pt.DEF_CATALOG)
        if bc['skill_max'] != 10:
            want_files |= {'skills.txt'}
        for ln in read_lines(os.path.join(o1, 'skills.txt')):
            t = ln.split(' ')
            if t and t[0].startswith('skl_') and len(t) >= 5:
                check(t[3] == (str(bc['skill_max']) if not t[0].startswith('skl_reserved') else '10'), f'{t[0]} 최대 레벨 {t[3]}')
        check(set(changed) == want_files, f'바뀐 파일 {changed}')
        Ns, No = pi.names_of(SRC), pi.names_of(o1)
        for k in ('var', 'qstr', 'script', 'prsnt', 'str', 'mst', 'menu', 'trp'):
            check(No[k][:len(Ns[k])] == Ns[k], f'{k} 기존 이름·순서가 바뀜')
        check(No['script'][len(Ns['script']):] == log['scripts'] and log['scripts'][:2] == ['ptw_validate', 'ptw_reset'], '새 스크립트')
        check(No['prsnt'][-1] == pt.PRSNT and len(No['prsnt']) == len(Ns['prsnt']) + 1, '새 화면')
        Ss = {r[0]: r for r in pi.script_table(SRC)}; So = {r[0]: r for r in pi.script_table(o1)}
        hooked_scripts = {r['script'] for r in log['results'] if r['target'].startswith('script:')}
        Ms = {m[0]: m for m in pf.menu_table(SRC)}; Mo = {m[0]: m for m in pf.menu_table(o1)}
        hooked_menus = {r['script'] for r in log['results'] if r['target'].startswith('menu:')}
        check(all(Ms[n] == Mo[n] for n in Ms if n not in hooked_menus) and len(Ms) == len(Mo), '훅 외 메뉴가 바뀜')
        for n in hooked_menus:
            check(Ms[n][5] == Mo[n][5] and Ms[n][:4] == Mo[n][:4], f'{n}: 메뉴 옵션·머리가 바뀜')
        other = [n for n in Ss if n not in pt.HOOK_SCRIPTS and n not in hooked_scripts and Ss[n] != So[n]]
        check(not other, f'훅 외 스크립트가 바뀜: {other[:5]}')
        K = dict(pi.KINDS)
        # 보정 블록을 넣은 역순으로 빼면 원본이 나와야 한다. 블록은 try로 감싸고 그 설정 변수를 쓴다
        cur = {f'script:{n}': [list(o) for o in So[n][2]] for n in hooked_scripts}
        cur.update({f'menu:{n}': [list(o) for o in Mo[n][4]] for n in hooked_menus}); blocks = []
        # Presentation 대상 훅(트리거 -60): 원본·출력의 그 트리거 연산
        Ps, Po = prsnt_rows(SRC), prsnt_rows(o1)
        hooked_prsnt = {r['script'] for r in log['results'] if r['target'].startswith('prsnt:')}

        def load_ops(rows):
            line = next(x for x in rows[1:] if float(x.split()[0]) == -60.0)
            return [list(o) for o in parse_block(line.split(), 1)[0]]
        cur.update({f'prsnt:{n}': load_ops(Po[n]) for n in hooked_prsnt})
        simples = lambda d: [(x.split()[0], [list(o) for o in parse_block(x.split(), 1)[0]]) for x in read_lines(os.path.join(d, 'simple_triggers.txt'))[2:] if x.strip()]  # noqa: E731
        St0, St1 = simples(SRC), simples(o1)
        hooked_simple = {int(r['target'][7:]) for r in log['results'] if r['target'].startswith('simple:')}
        check([x[0] for x in St0] == [x[0] for x in St1], '단순 트리거 간격·수가 바뀜')
        cur.update({f'simple:{k}': St1[k][1] for k in hooked_simple})
        after_bx = {}      # 전투 표식 블록(MISC-T03): 대상 -> 블록 바로 뒤의 기준 연산
        for r in reversed(log['results']):
            if r['key'] == 'battle_xp_pct' and r['type'] != 'guard':
                after_bx[r['target']] = ph.sym(cur[r['target']][r['at'] + r['n']], No, K)
            ops = cur[r['target']]; blk = ops[r['at']:r['at'] + r['n']]; cur[r['target']] = ops[:r['at']] + ops[r['at'] + r['n']:]
            sb_ = [ph.sym(o, No, K) for o in blk]
            if r['type'] == 'guard':     # 감싸는 훅(수정 지시서 5 PTW-C06): 설정 변수를 지역 변수에 담아 0으로 / 되돌리기
                v_ = f'ptw_{r["key"]}'
                check((len(sb_) == 2 and sb_[0].startswith('assign :l') and sb_[0].endswith(' ' + v_) and sb_[1] == f'assign {v_} 0')
                      or (len(sb_) == 1 and sb_[0].startswith(f'assign {v_} :l')), f'{r["script"]} 감싸는 훅 모양 {sb_}')
            else:
                check(sb_[0] == 'try_begin' and sb_[-1] == 'end_try' and any(f'ptw_{r["key"]}' in x for x in sb_), f'{r["script"]} 보정 블록 모양({r["key"]})')
            blocks.append((r, blk))
        if 'battle_xp_pct' in keys:
            check(after_bx == {'script:count_mission_casualties_from_agents': 'party_clear p_player_casualties',
                               'script:party_give_xp_and_gold': 'call_script calculate_main_party_shares',
                               'menu:menu_bandit_lair': 'party_stack_get_troop_id :l2 g_encountered_party 0'}, f'MISC-T03: 표식 블록의 기준 연산: {after_bx}')
        for n in hooked_scripts:
            a = [list(o) for o in Ss[n][2]]
            if n in pt.HOOK_SCRIPTS:
                a = a + [list(So[n][2][-1])]
            check(cur[f'script:{n}'] == a, f'{n}: 보정 블록을 빼도 원본과 다르다')
        for n in hooked_menus:
            check(cur[f'menu:{n}'] == [list(o) for o in Ms[n][4]], f'{n}: 메뉴 보정 블록을 빼도 원본과 다르다')
        for n in hooked_prsnt:
            original = load_ops(Ps[n])
            if n == 'prsnt_budget_report' and 'wage_pct' in keys:
                palette = {0xFF0000: 0x861A12, 0x00AA00: 0x18522A}
                inks = [args for code, args in original if code == pt.OPC['overlay_set_color'] and args[1] in palette]
                check(len(inks) == 11, 'T01 지출 여섯 곳과 수입 다섯 곳')
                for args in inks:
                    args[1] = palette[args[1]]
            check(cur[f'prsnt:{n}'] == original, f'{n}: 화면 보정과 지정 색 외 차이')
            check([x for x in Ps[n] if not x.startswith('-60')] == [x for x in Po[n] if not x.startswith('-60')], f'{n}: 다른 트리거가 바뀜')
        for k in hooked_simple:
            check(k != pt.TICK_TRIGGER and cur[f'simple:{k}'] == St0[k][1], f'단순 트리거 #{k}: 보정 블록을 빼도 원본과 다르다')
        if tick:
            check(log['tick'] and 'ptw_tick' in log['scripts'], '시간 추적 스크립트')
            T0 = pf.tokens(os.path.join(SRC, 'simple_triggers.txt')); T1 = pf.tokens(os.path.join(o1, 'simple_triggers.txt'))
            check(int(T0[3]) == int(T1[3]), '단순 트리거 수가 바뀜')
            i0 = i1 = 4
            for k in range(int(T0[3])):
                a, i0 = parse_block(T0, i0 + 1); b, i1 = parse_block(T1, i1 + 1)
                if k == pt.TICK_TRIGGER:
                    check(b[1:] == a and ph.sym(b[0], No, K) == 'call_script ptw_tick', '시간 추적 호출 위치')
                elif k not in hooked_simple:
                    check(a == b, f'단순 트리거 #{k}가 바뀜')
            tk = [ph.sym(o, No, K) for o in So['ptw_tick'][2]]
            for v in pt.TICK_KEYS:
                check(any(f'ptw_{v}' in x for x in tk), f'ptw_tick이 ptw_{v}를 쓰지 않음')
            d = 0
            for x in tk:
                d += x.startswith(('try_begin', 'try_for_range')) - (x == 'end_try')
            check(d == 0, f'ptw_tick try 짝이 맞지 않음({d})')
        for n in pt.HOOK_SCRIPTS:
            check(ph.sym(So[n][2][-1], No, K) == 'call_script ptw_validate', f'{n} 훅 모양')
        other = [n for n in Ps if n != pt.HOOK_PRSNT and n not in hooked_prsnt and Ps[n] != Po[n]]
        check(not other, f'훅 외 화면이 바뀜: {other}')
        # 모드 옵션: 연산이 더해지기만 했는지
        for a, b in zip(Ps[pt.HOOK_PRSNT][1:], Po[pt.HOOK_PRSNT][1:]):
            ta, tb = a.split(), b.split(); oa, _ = parse_block(ta, 1); ob, _ = parse_block(tb, 1)
            sa = [ph.sym(o, Ns, K) for o in oa]; sb = [ph.sym(o, No, K) for o in ob]
            extra = len(sb) - len(sa)
            if float(ta[0]) == -60.0:
                check(sb[:len(sa)] == sa and extra == 7 and sb[len(sa)] == 'create_game_button_overlay ptw_ui_open qstr_ptw_open', '모드 옵션 로드 훅')      # 버튼 + 크기 3 + 자리 3(DSN-27)
            elif float(ta[0]) == -62.0:
                check(sb[:2] == sa[:2] and sb[6:] == sa[2:] and sb[2:6] == ['try_begin', 'eq :l0 ptw_ui_open', 'start_presentation prsnt_ptw_settings', 'end_try'], '모드 옵션 이벤트 훅')
            else:
                check(extra == 0 and sa == sb, '모드 옵션 다른 트리거가 바뀜')
        r = subprocess.run([sys.executable, '-I', '-X', 'utf8', os.path.join(HERE, 'validate.py'), o1], capture_output=True, text=True, encoding='utf-8')
        check('오류 0건' in r.stdout, 'validate.py 오류: ' + r.stdout[-300:])
        # 화면 구성
        load = Po[pt.PRSNT][1].split(); lops, _ = parse_block(load, 1); ls = [ph.sym(o, No, K) for o in lops]
        check(sum(s.startswith(('create_number_box_overlay', 'create_simple_text_box_overlay')) for s in ls) == len(keys), '입력 상자 수')      # 종류·범위는 8절(PTW-C01)

        # 3. 배치
        print('3. 배치')
        n_in = len(Ns['var']); lay = log['layout']
        check(lay['base'] == n_in + pt.PAD and No['var'][n_in:lay['base']] == [f'ptw_pad_{i}' for i in range(pt.PAD)], '채움 변수')
        check(No['var'][lay['base']:] == lay['vars'], '배치 순서')
        o2 = os.path.join(tmp, 'part'); part = keys[1:]
        pt.build(SRC, o2, part, cat, lay); N2 = pi.names_of(o2)
        check(N2['var'] == No['var'], '설정 일부를 빼면 변수 번호가 달라짐')
        o3 = os.path.join(tmp, 'grow'); shutil.copytree(SRC, o3, ignore=lambda d, fs: [f for f in fs if not f.endswith('.txt')])
        L = read_lines(os.path.join(o3, 'variables.txt')); body = [x for x in L if x.strip()]
        from wbfmt import write_lines
        write_lines(os.path.join(o3, 'variables.txt'), body + ['pf_new_a', 'pf_new_b', ''])
        o4 = os.path.join(tmp, 'grow_out'); pt.build(o3, o4, keys, cat, lay); N4 = pi.names_of(o4)
        check(N4['var'][lay['base']:] == lay['vars'] and N4['var'][n_in:n_in + 2] == ['pf_new_a', 'pf_new_b'], 'pandol 변수 증가를 채움이 흡수하지 못함')
        small = dict(base=n_in - 1, vars=[])
        try:
            pt.build(SRC, os.path.join(tmp, 'bad'), keys, cat, small); check(False, 'base 초과를 막지 않음')
        except pi.PortError:
            pass
        try:
            pt.build(o1, os.path.join(tmp, 'twice'), keys, cat, lay); check(False, '이미 적용된 입력을 막지 않음')
        except pi.PortError:
            pass
        for half in pt.SRC_KEYS:      # 2026-12-07 출처 배율: 둘 중 하나만 고르면 멈춘다
            try:
                pt.build(SRC, os.path.join(tmp, 'half_' + half), [k for k in keys if k != half], cat, lay); check(False, f'출처 배율 {half}만 빼도 막지 않음')
            except pi.PortError as e:
                check('출처 배율' in str(e), f'출처 배율 {half}만 뺌: 다른 이유로 막힘 {e}')

        # 3b. 채움 칸 변수(pad_vars): 실제 배치 파일로. 기존 변수 번호가 하나도 바뀌지 않는다
        print('3b. 채움 칸 변수')
        real = pt.load_layout(pt.DEF_LAYOUT); old_keys = [k for k in keys if f'ptw_{k}' in real['vars']]; new_keys = [k for k in keys if k not in old_keys]
        old_lay = dict(base=real['base'], vars=real['vars'])
        # 채움 칸은 두 번 늘었다: 2026-11-29(건설 시간 4설정 + 설정 밖 변수 6 = 14칸), 2026-12-07(출처 배율 2·식량 소모 1 + 식량 누적·전투 표식 = 8칸).
        # 앞 14칸을 이미 저장된 배치로 주고 빌드하면 뒤 8칸이 그 뒤에 붙어야 한다
        hist = real['pad_vars'][:14]; keys2 = ['battle_xp_pct', 'train_xp_pct', 'food_use_pct']
        d0, d1 = os.path.join(tmp, 'p0'), os.path.join(tmp, 'p1'); pt.build(SRC, d0, old_keys, cat, old_lay); log1 = pt.build(SRC, d1, keys, cat, dict(old_lay, pad_vars=hist)); V0, V1 = pi.names_of(d0)['var'], pi.names_of(d1)['var']
        pv = log1['layout'].get('pad_vars', []); extra = ['ptw_lim', 'ptw_acc_prof_pct', 'ptw_acc_honor_pct', 'ptw_acc_relation_pct', 'ptw_acc_prosperity_pct', 'ptw_tick_n']      # 수정 지시서 5: 곱 한계, 나머지 누적, 추적 번호
        check(hist == [x for k in new_keys if k not in keys2 for x in (f'ptw_{k}', f'ptw_ui_{k}')] + extra, f'2026-11-29 채움 칸 {hist}')
        check(pv == hist + [x for k in keys2 for x in (f'ptw_{k}', f'ptw_ui_{k}')] + ['ptw_acc_food_use_pct', 'ptw_battle_flag'] and len(pv) == 22, f'채움 칸 변수 {pv}')
        check(log1['layout']['vars'] == real['vars'] and len(V0) == len(V1), '배치 vars가 늘어남')
        check([V1.index(x) for x in pv] == [real['base'] - 1 - j for j in range(len(pv))], '채움 칸 자리')
        # 설정 밖 변수(extra)는 옛 설정만 골라도 채움 칸에 들어가므로(d0) 자리 비교에서 뺀다: 그 밖에는 새 설정이 차지한 채움 칸만 달라야 한다
        moved = [x for x in V0 if x not in extra and (x not in V1 or V0.index(x) != V1.index(x))]; check(sorted(moved) == sorted(f'ptw_pad_{real["base"] - n_in - 1 - j}' for j in range(len(extra), len(pv))), f'채움 밖 변수가 밀림 {moved[:5]}')
        check(real.get('pad_vars', pv) == pv, '저장된 배치 파일의 pad_vars')
        d2 = os.path.join(tmp, 'p2'); pt.build(o3, d2, keys, cat, dict(old_lay, pad_vars=pv)); V2 = pi.names_of(d2)['var']; check([V2.index(x) for x in pv + real['vars']] == [V1.index(x) for x in pv + real['vars']], '입력 변수가 늘어도 번호 그대로')
        d3 = os.path.join(tmp, 'p3'); pt.build(SRC, d3, old_keys, cat, dict(old_lay, pad_vars=pv)); check(pi.names_of(d3)['var'] == V1, '새 설정을 빼도 번호 그대로')
        d4 = os.path.join(tmp, 'p4'); shutil.copytree(o3, d4); write_lines(os.path.join(d4, 'variables.txt'), body + [f'pf_x{j}' for j in range(real['base'] - n_in - len(pv))] + [''])
        pt.build(d4, os.path.join(tmp, 'p4o'), keys, cat, dict(old_lay, pad_vars=pv))          # 딱 맞으면 통과
        write_lines(os.path.join(d4, 'variables.txt'), body + [f'pf_x{j}' for j in range(real['base'] - n_in - len(pv) + 1)] + [''])
        try:
            pt.build(d4, os.path.join(tmp, 'p4b'), keys, cat, dict(old_lay, pad_vars=pv)); check(False, '채움 칸과 겹치는 입력을 막지 않음')
        except pi.PortError:
            pass
        # 단순 트리거 훅의 거부: 간격이 다름, 식별 연산 없음·여럿, result 훅, custom 없음
        for ch, why in ((dict(interval=12), '간격'), (dict(simple='val_sub order_stronghold_upgrade_days 7'), '단순 트리거 0개'), (dict(simple='try_begin', interval=float(next(x for x, o in St0 if any(pi.op_name(y[0]) == 'try_begin' for y in o)))), '여야 함'),
                        (dict(type='result'), 'before·after만'), (dict(custom=None), 'custom이 필요'), (dict(op='try_begin'), '기준 연산')):
            c2 = dict(cat); s2 = dict(cat['stronghold_rebuild_days']); s2['hooks'] = [dict(s2['hooks'][0], **ch)]; c2['stronghold_rebuild_days'] = s2
            try:
                pt.build(SRC, os.path.join(tmp, 'bad_simple_' + '_'.join(ch)+str(len(str(ch)))), ['stronghold_rebuild_days'], c2); check(False, f'단순 트리거 훅 {ch}를 막지 않음')
            except pi.PortError as e:
                check(why in str(e) and ('단순 트리거' in str(e) or why == '기준 연산'), f'단순 트리거 훅 {ch}: 다른 이유로 막힘 {e}')
        # 4. 검증 스크립트 해석
        print('4. ptw_validate / ptw_reset')
        V = {n: 0 for n in No['var']}
        run_ops(So['ptw_validate'][2], V, No['var'])
        for k in keys:
            check(V[f'ptw_{k}'] == cat[k]['default'], f'{k}: 저장 0 → 기본값 실패({V[f"ptw_{k}"]})')
        check(V['ptw_cfg_version'] == pt.CFG_VERSION, '설정 버전 기록')
        for k in keys:
            s = cat[k]
            for given, want in ((s['min'] - 7, s['min']), (s['max'] + 7, s['max']), (s['max'], s['max']), (s['min'], s['min'])):
                if given == 0:
                    continue
                V[f'ptw_{k}'] = given; run_ops(So['ptw_validate'][2], V, No['var'])
                check(V[f'ptw_{k}'] == want, f'{k}: {given} → {V[f"ptw_{k}"]}(기대 {want})')
        for k in keys:
            V[f'ptw_{k}'] = cat[k]['max']
        run_ops(So['ptw_reset'][2], V, No['var'])
        check(all(V[f'ptw_{k}'] == cat[k]['default'] for k in keys), 'ptw_reset')

        # 5. 결과 보정 해석: 콜백 결과(reg0) 120에 보정 블록을 돌린다
        print('5. 보정 블록 해석')
        simulated = 0
        MK = (1 << pt.TAG_SHIFT) - 1

        def strict(n, a, val, put):
            raise AssertionError(f'해석기 밖 연산 {n}')
        for r, blk in blocks:
            s = cat[r['key']]; v = f'ptw_{r["key"]}'
            hk = s['hooks'][r['hook']] if 'hook' in r else next(h for h in s['hooks'] if (h.get('script') or h.get('menu') or h.get('prsnt') or r['target']) == r['script'])
            if hk.get('custom') or s['kind'] == 'val' or r['type'] == 'guard':
                continue                      # 직접 쓴 블록·감싸는 훅은 모양 검사만(위 2)
            names = [pi.op_name(o[0]) for o in blk]
            if any(n not in ('try_begin', 'end_try', 'eq', 'gt', 'val_mul', 'val_div', 'val_add', 'val_sub', 'val_max', 'val_min', 'store_div', 'store_sub', 'assign') for n in names) \
                    or any(o[0] & 0x40000000 or (o[0] & 0x80000000 and pi.op_name(o[0]) != 'eq') for o in blk):
                continue                      # or:·슬롯 조건이 있는 블록은 모양 검사만(위 2)
            body = [o for o in blk if pi.op_name(o[0]) in ('val_mul', 'val_add')]
            target = body[0][1][0]
            tname = f'reg{target & MK}' if target >> pt.TAG_SHIFT == 1 else f'l{target & MK}'
            cond = [o for o in blk[1:] if pi.op_name(o[0]) == 'eq' and not o[0] & 0x80000000 and o[1][0] >> pt.TAG_SHIFT == 17]      # when의 eq :lN 값 → 통과하도록 맞춘다
            for start in (120, -120):
                cases = [(0, start)]
                if s['kind'] == 'pct':
                    cases += [(100, start), (50, start // 2 if start > 0 else -60), (200, start * 2), (1, int(start / 100))]
                else:
                    fl = hk.get('floor')
                    lim = (lambda x: x) if fl is None else (lambda x: max(fl, x))
                    cases = [(0, lim(start)), (10, lim(start + 10)), (-200, lim(start - 200))]
                for given, want in cases:
                    V = {x: 0 for x in No['var']}; V[v] = given; V[tname] = start
                    for c in cond:
                        V[f'l{c[1][0] & MK}'] = c[1][1] & MK if c[1][1] > 0 else c[1][1]
                    if hk.get('positive_only') and start < 0:
                        want = start
                    mini(blk, V, No['var'], strict)
                    check(V[tname] == want, f'{r["script"]}({r["key"]}): {v}={given}, 값 {start} → {V[tname]}(기대 {want})')
            simulated += 1
        check(simulated >= 10, f'해석한 보정 블록이 적다({simulated})')

        # 6. 직접 쓴 보정 블록(2026-11-26 영지·몸값·식량): (설정 값, 대상, 시작 값, 기대 값)
        print('6. 직접 쓴 보정 블록 해석')
        custom_cases = {
            'garrison_wage_pct': [(0, 'l60', 1000, 1000), (50, 'l60', 1000, 1000), (100, 'l60', 1000, 2000), (10, 'l60', 1000, 200)],
            'fief_penalty_max': [(0, 'l56', 120, 120), (65, 'l56', 120, 65), (30, 'l56', 120, 30), (30, 'l56', 12, 12)],
            'fief_limit_add': [(0, 'l1', 10, 10), (5, 'l1', 10, 15)],
            'ransom_pct': [(0, 'reg0', 3000, 3000), (200, 'reg0', 3000, 6000), (50, 'reg0', 3000, 1500)],
            'food_limit_pct': [(0, 'reg0', 350, 350), (200, 'reg0', 350, 700)],
        }
        seen = set()
        for r, blk in blocks:
            if r['key'] not in custom_cases:
                continue
            seen.add(r['key'])
            for given, tname, start, want in custom_cases[r['key']]:
                V = {x: 0 for x in No['var']}; V[f'ptw_{r["key"]}'] = given; V[tname] = start
                run_ops(blk, V, No['var'])
                check(V[tname] == want, f'{r["key"]}: 값 {given}, {tname} {start} → {V[tname]}(기대 {want})')
        check(seen == {k for k in custom_cases if k in keys}, f'직접 쓴 블록 누락: {set(custom_cases) - seen}')
        # 7. 영지 건설·요새 재건(2026-11-29): 메뉴 머리의 일수 계산부터, 단순 트리거의 하루 처리까지 원본 연산째로 돌린다
        print('7. 영지 건설 시간·요새 재건')
        MK = (1 << pt.TAG_SHIFT) - 1; gep = No['var'].index('g_encountered_party'); days_v = 'order_stronghold_upgrade_days'

        def sim(ops, V, slot0, quest=6):
            """run_ops에 없는 파티·퀘스트 조건과 그 밖의 효과 연산을 처리한다. 조건이 실패하면 그 try의 끝까지 건너뛴다."""
            skip = 0; calls = []
            for opc, args in ops:
                n = pi.op_name(opc & 0x3FFFFFFF); neg = bool(opc & 0x80000000)
                if skip:
                    skip += (n in ('try_begin', 'try_for_range', 'try_for_parties')) - (n == 'end_try'); continue
                if n == 'party_slot_eq':
                    assert args[0] & MK == gep and args[1] == 0
                    if (slot0 == args[2]) == neg:
                        skip = 1
                elif n == 'quest_slot_eq':
                    if (quest == args[2]) == neg:
                        skip = 1
                elif n == 'val_sub':
                    nm = No['var'][args[0] & MK]; V[nm] -= args[1]
                elif n in ('try_begin', 'end_try'):
                    continue
                elif n in ('eq', 'gt'):
                    g = lambda a: V[No['var'][a & MK]] if a >> pt.TAG_SHIFT == 2 else V.get(f'l{a & MK}', 0) if a >> pt.TAG_SHIFT == 17 else a  # noqa: E731
                    ok = g(args[0]) == g(args[1]) if n == 'eq' else g(args[0]) > g(args[1])
                    if ok == neg:
                        skip = 1
                elif n in ('assign', 'val_mul', 'val_add', 'val_div', 'val_max'):
                    run_ops([[opc, args]], V, No['var'])
                else:
                    calls.append(n)
            return calls
        m = [list(o) for o in Mo['menu_center_improve'][4]]; sy = [ph.sym(o, No, K) for o in m]; a_ = sy.index('val_div :l5 80') + 1; z_ = sy.index('assign reg6 :l5') + 1
        check(sy.count('assign reg6 :l5') == 1, '건설 메뉴 기준 연산')
        names3 = {3: 'town', 2: 'castle', 4: 'village', 0: 'castle'}
        for slot0, kind in names3.items():
            for days in (1, 2, 30, 59):
                for pct in (0, 1, 50, 99, 100, 101, 200, 40000):
                    V = {x: 0 for x in No['var']}; V.update({f'ptw_build_time_{k}_pct': 777 for k in ('town', 'castle', 'village')}); V[f'ptw_build_time_{kind}_pct'] = pct; V['l5'] = days; V['l0'] = 10000; V['reg5'] = V['reg6'] = -1
                    sim(m[a_:z_], V, slot0); want = days if pct in (0, 100) else max(1, -(-days * pct // 100))
                    check((V['reg6'], V['reg5']) == (want, 10000), f'건설 {kind} 슬롯 {slot0} {days}일 {pct}%: {V["reg6"]}(기대 {want}), 비용 {V["reg5"]}')
        k = next(k for k in hooked_simple if any(ph.sym(o, No, K) == 'val_sub order_stronghold_upgrade_days 1' for o in St1[k][1])); q0 = St1[k][1]; e_ = next(i for i, o in enumerate(q0) if ph.sym(o, No, K) == 'val_sub order_stronghold_upgrade_days 1')
        depth, end_ = 1, e_
        while depth:
            end_ += 1; n = pi.op_name(q0[end_][0]); depth += (n == 'try_begin') - (n == 'end_try')
        for left, conf, want, done in ((60, 1, 0, True), (60, 60, 59, False), (10, 30, 9, False), (30, 10, 9, False), (60, 0, 59, False), (1, 60, 0, True), (2, 1, 0, True), (0, 1, 0, False), (60, 2, 1, False)):
            V = {x: 0 for x in No['var']}; V[days_v] = left; V['ptw_stronghold_rebuild_days'] = conf; c_ = sim(q0[:end_ + 1], V, 0)
            check(V[days_v] == want and ('party_set_slot' in c_) == done, f'재건 남은 {left} 설정 {conf}: {V[days_v]} {c_}')
        V = {x: 0 for x in No['var']}; V[days_v] = 60; V['ptw_stronghold_rebuild_days'] = 1; sim(q0[:end_ + 1], V, 0, quest=5); check(V[days_v] == 60, '추대 전에는 그대로')
        # 7b. 식량 소모(2026-12-07): 소모 횟수 :l1에 배율을 곱하고 100으로 나눈 나머지를 쌓는다
        print('7b. 식량 소모')
        fk = [k for k in hooked_simple if any(ph.sym(o, No, K) == 'call_script consume_food :l12' for o in St1[k][1])]
        check(len(fk) == 1, f'식량 소모 트리거 {fk}')
        f1 = St1[fk[0]][1]; fs = [ph.sym(o, No, K) for o in f1]; f0 = [ph.sym(o, No, K) for o in St0[fk[0]][1]]
        a_ = fs.index('assign :l7 :l1'); s_ = max(i for i in range(a_) if fs[i] == 'try_begin')
        check(fs[:s_] + fs[a_:] == f0, '식량 소모 트리거: 넣은 블록 밖이 원본과 다름')
        for pct, per, weeks, want in ((100, 7, 3, 21), (50, 7, 4, 14), (50, 1, 4, 2), (1, 30, 10, 3), (250, 3, 2, 15), (1000, 4, 1, 40), (0, 7, 2, 14)):
            V = {x: 0 for x in No['var']}; V['ptw_food_use_pct'] = pct; got = 0
            for _ in range(weeks):
                V['l1'] = per; run_ops(f1[s_:a_], V, No['var']); got += V['l1']
            check(got == want, f'식량 소모 {pct}% x 주당 {per} x {weeks}주: {got}(기대 {want})')
        # 8. 최종 검수 결함
        print('8. 최종 검수 결함(PTW-C01~C09)')
        audit(cat, keys, tmp, o1, No, So, Mo, Po)
        # 9. 수정 지시서 5
        print('9. 수정 지시서 5(PTW-C05·C06·C07·C10·C11)')
        audit5(cat, keys, tmp, No, So, blocks)
        # 10. 디자인 검수
        print('10. 화면 배치와 문구(최종 검수 DSN-27·19)')
        design(cat, keys, o1, No, Po)
        layout_tests(SRC, tmp)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    print('결과:', '통과' if not fails else f'실패 {len(fails)}건')
    sys.exit(1 if fails else 0)


if __name__ == '__main__':
    main()
