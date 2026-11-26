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

실행: py -I -X utf8 tools/wbmerge/test_ptw_tweaks.py [<11단계 미적용 모듈>] (기본: build/features_build — 전체 빌드를 한 번 돌리면 생긴다)
"""
import filecmp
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
SRC = ARGS[0] if ARGS else os.path.join(HERE, '..', '..', 'build', 'features_build')   # 빌드 10단계 출력(11단계 전)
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
        else:
            raise AssertionError(f'해석기 밖 연산 {n}')


def main():
    cat = pt.load_catalog(pt.DEF_CATALOG); keys = pt.read_select(pt.DEF_SELECT, cat)
    check(keys, '빌드 선택 목록이 비어 있다')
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
        has_menu = any('menu' in hk for k in keys for hk in cat[k].get('hooks', []))
        want_files = {'variables.txt', 'quick_strings.txt', 'scripts.txt', 'presentations.txt'} | ({'simple_triggers.txt'} if tick else set()) \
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
        for r in reversed(log['results']):
            ops = cur[r['target']]; blk = ops[r['at']:r['at'] + r['n']]; cur[r['target']] = ops[:r['at']] + ops[r['at'] + r['n']:]
            sb_ = [ph.sym(o, No, K) for o in blk]
            check(sb_[0] == 'try_begin' and sb_[-1] == 'end_try' and any(f'ptw_{r["key"]}' in x for x in sb_), f'{r["script"]} 보정 블록 모양({r["key"]})')
            blocks.append((r, blk))
        for n in hooked_scripts:
            a = [list(o) for o in Ss[n][2]]
            if n in pt.HOOK_SCRIPTS:
                a = a + [list(So[n][2][-1])]
            check(cur[f'script:{n}'] == a, f'{n}: 보정 블록을 빼도 원본과 다르다')
        for n in hooked_menus:
            check(cur[f'menu:{n}'] == [list(o) for o in Ms[n][4]], f'{n}: 메뉴 보정 블록을 빼도 원본과 다르다')
        for n in hooked_prsnt:
            check(cur[f'prsnt:{n}'] == load_ops(Ps[n]), f'{n}: 화면 보정 블록을 빼도 원본과 다르다')
            check([x for x in Ps[n] if not x.startswith('-60')] == [x for x in Po[n] if not x.startswith('-60')], f'{n}: 다른 트리거가 바뀜')
        if tick:
            check(log['tick'] and 'ptw_tick' in log['scripts'], '시간 추적 스크립트')
            T0 = pf.tokens(os.path.join(SRC, 'simple_triggers.txt')); T1 = pf.tokens(os.path.join(o1, 'simple_triggers.txt'))
            check(int(T0[3]) == int(T1[3]), '단순 트리거 수가 바뀜')
            i0 = i1 = 4
            for k in range(int(T0[3])):
                a, i0 = parse_block(T0, i0 + 1); b, i1 = parse_block(T1, i1 + 1)
                if k == pt.TICK_TRIGGER:
                    check(b[1:] == a and ph.sym(b[0], No, K) == 'call_script ptw_tick', '시간 추적 호출 위치')
                else:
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
                check(sb[:len(sa)] == sa and extra == 4 and sb[len(sa)] == 'create_game_button_overlay ptw_ui_open qstr_ptw_open', '모드 옵션 로드 훅')
            elif float(ta[0]) == -62.0:
                check(sb[:2] == sa[:2] and sb[6:] == sa[2:] and sb[2:6] == ['try_begin', 'eq :l0 ptw_ui_open', 'start_presentation prsnt_ptw_settings', 'end_try'], '모드 옵션 이벤트 훅')
            else:
                check(extra == 0 and sa == sb, '모드 옵션 다른 트리거가 바뀜')
        r = subprocess.run([sys.executable, '-I', '-X', 'utf8', os.path.join(HERE, 'validate.py'), o1], capture_output=True, text=True, encoding='utf-8')
        check('오류 0건' in r.stdout, 'validate.py 오류: ' + r.stdout[-300:])
        # 화면 구성
        load = Po[pt.PRSNT][1].split(); lops, _ = parse_block(load, 1); ls = [ph.sym(o, No, K) for o in lops]
        check(sum(s.startswith('create_number_box_overlay') for s in ls) == len(keys), '숫자 상자 수')
        for k in keys:
            s = cat[k]
            check(f'create_number_box_overlay ptw_ui_{k} {s["min"]} {s["max"] + 1}' in ls, f'{k} 숫자 상자 범위')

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
        for r, blk in blocks:
            s = cat[r['key']]; v = f'ptw_{r["key"]}'
            hk = next(h for h in s['hooks'] if (h.get('script') or h.get('menu') or h.get('prsnt')) == r['script'])
            if hk.get('custom') or s['kind'] == 'val':
                continue                      # 직접 쓴 블록은 모양 검사만(위 2)
            names = [pi.op_name(o[0]) for o in blk]
            if any(n not in ('try_begin', 'end_try', 'eq', 'gt', 'val_mul', 'val_div', 'val_add', 'val_max') for n in names) \
                    or any(o[0] & 0xC0000000 for o in blk):
                continue                      # or:·슬롯 조건이 있는 블록은 모양 검사만(위 2)
            body = [o for o in blk if pi.op_name(o[0]) in ('val_mul', 'val_add')]
            target = body[0][1][0]
            tname = f'reg{target & MK}' if target >> pt.TAG_SHIFT == 1 else f'l{target & MK}'
            cond = [o for o in blk[1:] if pi.op_name(o[0]) == 'eq']      # when의 eq :lN 값 → 통과하도록 맞춘다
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
                        V[f'l{c[1][0] & MK}'] = c[1][1]
                    if hk.get('positive_only') and start < 0:
                        want = start
                    run_ops(blk, V, No['var'])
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
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    print('결과:', '통과' if not fails else f'실패 {len(fails)}건')
    sys.exit(1 if fails else 0)


if __name__ == '__main__':
    main()
