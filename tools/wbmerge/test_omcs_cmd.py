"""OMCS 지휘관(P25) 시험. py -I -X utf8 test_omcs_cmd.py [16단계 출력]

이름표·칭호(19개 x 5), 빈 자리·이름·얼굴·장비·능력치, 모집(실패하면 무변경)·60명·61번째, 이름 바꾸기, 퇴역·장비 반환, 목록(거르기 x 정렬을 따로 쓴 계산과 비교), 예산, 화면(문구·겹침·이동·확인), 변이."""
import itertools
import json
import os
import shutil
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, '..', 'pctf'))
import test_omcs_core as TC  # noqa: E402  (sys.argv를 읽는다)
import test_oso as TO  # noqa: E402
import oso_patch as O  # noqa: E402
import omcs_patch as P  # noqa: E402
import omcs_core as C  # noqa: E402
import omcs_cmd as M  # noqa: E402
import omcs_names as NM  # noqa: E402
import omcs_ui as U  # noqa: E402
import omcs_ui_cmd as K  # noqa: E402
import phase0_audit as pa  # noqa: E402

bad, quiet = [], [False]


def check(c, m):
    if not c:
        bad.append(m)
        if not quiet[0] and len(bad) <= 40:
            print('  실패:', m)


def world(vm, items=None):
    w = TC.W(vm); w.new(); vm.s('omcs_remote', 0); vm.s('oso_lv_warhq', 5); vm.s('omcs_budget', 10 ** 8); vm.s('oso_funds', 5000); vm.s('omcs_rc_rank', 0); vm.s('oso_lv_storage', 3)
    vm.items = ITEMS; vm.inv = {}; vm.level = dict(LEVEL)
    for i in range(60):
        vm.level[w.c0 + i] = 10
    return w


ITEMS, LEVEL = {}, {}


def load_items(d, vm):
    rows = [x.split() for x in TO.read_lines(os.path.join(d, 'item_kinds1.txt')) if x.split()[:1] and x.split()[0].startswith('itm_')]
    for i, t in enumerate(rows):
        n = int(t[3]); ITEMS[i] = (int(t[4 + 2 * n]) & 0xFF, int(t[6 + 2 * n]), int(t[4 + 2 * n]), 1)
    LEVEL.update(vm.level)


def snap(vm, w):
    """모집이 실패했을 때 바뀌면 안 되는 것."""
    return (dict(vm.vars), {k: v for k, v in vm.tslots.items() if k[0] in (w.s1, w.s2)}, dict(vm.fac_of), {k: v for k, v in vm.tslots.items() if w.c0 <= k[0] < w.c0 + 60}, dict(vm.attr))


def hire(vm, w, rank=0):
    vm.s('omcs_rc_rank', rank); vm.run('omcs_rc_open'); vm.s('omcs_rc_rank', rank); vm.run('omcs_rc_prep'); vm.run('omcs_recruit'); return vm.regs[0], vm.g('omcs_sel')


def script_tests(out):
    vm = TC.VM(out); load_items(out, vm); w = world(vm); T = vm.trp; kn0 = T['trp_dragon_knight']
    # ---- 이름표: 19개 기사단 x 5계급 칭호, 이름 번호
    for o in range(19):
        for r in range(5):
            w.c(0, C.C_STATE, 1); w.c(0, C.C_ORDER, kn0 + o); w.c(0, C.C_RANK, r); vm.run('omcs_names', 0); check(vm.strs[2] == f'{NM.ORDERS[o][0]} {O.CMD_RANKS[r]}', f'칭호 {o} {r}: {vm.strs[2]}')
    check(len({n for n, _, _ in NM.ORDERS}) == 19, '기사단 짧은 이름 중복')
    for i, n in NM.NAMES:
        vm.run('omcs_given', i); check(vm.strs[5] == n, f'이름 {i}')
    for st, k, t in [(1, 0, '군대 없음'), (3, 0, '포로'), (4, 0, '부상'), (5, 0, '퇴역 처리 중'), (2, 0, '대기'), (2, 4, '작전 중')]:
        w.c(0, 0, st); w.a(0, C.A_STATE, k); vm.run('omcs_names', 0); check(vm.strs[4] == t, f'상태 {st}: {vm.strs[4]}')
    w.c(0, C.C_LORD, 1); vm.run('omcs_names', 0); check(vm.strs[4] == '작전 중 (영주)', '영주 상태')
    # ---- 빈 자리: 시작 레벨 이하인 자리를 먼저, 포로·군대가 붙은 병종은 제외
    w = world(vm); vm.level[w.c0] = 40; vm.run('omcs_rc_find', 0); check((vm.regs[0], vm.regs[1]) == (1, 60), f'빈 자리 {vm.regs[0]}'); vm.run('omcs_rc_find', 4); check(vm.regs[0] == 0, '레벨이 맞는 자리')
    for i in range(60):
        vm.level[w.c0 + i] = 60
    vm.run('omcs_rc_find', 0); check(vm.regs[0] == 0, '모두 높으면 첫 자리'); vm.tslots[(w.c0, 8)] = 5; vm.tslots[(w.c0 + 1, 10)] = 7; w.c(2, 0, 1); vm.run('omcs_rc_find', 0); check((vm.regs[0], vm.regs[1]) == (3, 57), '제외할 자리')
    # ---- 기사단마다: 모집 화면 열기 → 이름·성별·얼굴·장비
    for o in range(19):
        for rank in (0, 2, 4):
            w = world(vm); vm.tslots[(T['trp_player'], O.SLOT_ORDER)] = kn0 + o; kf = vm.fac_of[kn0 + o] = LEVELFAC[o]; vm.party_fac[w.sh] = kf; vm.fslots[(kf, O.SLOT_RANK)] = 7
            ok, i = hire(vm, w, rank); c = w.c0 + i; short, cul, lords = NM.ORDERS[o]
            check(ok == 1 and w.c(i, 0) == 1 and w.c(i, C.C_ORDER) == kn0 + o and w.c(i, C.C_RANK) == rank and w.c(i, M.C_LOYAL) == 60 and w.c(i, M.C_DAY) == 10, f'{short} {rank}: 모집 {ok}')
            sex = vm.flags[kn0 + o] & 15; check(w.c(i, M.C_SEX) == sex == vm.ttype[c], f'{short}: 성별 {w.c(i, M.C_SEX)}')
            nm = vm.tnames[c].split(' ')[-1]; ci = NM.CULTURES.index(cul); check(vm.tnames[c].startswith(short + ' ') and nm in (NM.FEMALE if sex else NM.MALE)[cul] and dict(NM.NAMES)[w.c(i, M.C_NAME)] == nm and w.c(i, M.C_NAME) // 100 == ci, f'{short}: 이름 {vm.tnames[c]}')
            f = vm.faces[c]; base = T['trp_kingdom_1_lady_1'] if sex else T['trp_knight_1_1']; check(base + 20 * (lords - 1) <= f['src'] < base + 20 * lords and 1 <= f['hair'] <= 63 and len([k for k in f if 'morph' in k]) == 8 and ('beard' in f) == (not sex), f'{short}: 얼굴 {f}')
            check(vm.fac_of[c] == kf and all(vm.tslots[(c, k)] == v for k, v in ((2, 0), (8, -1), (10, -1))), f'{short}: 세력·슬롯')
            eq = {k[1]: x[0] for k, x in vm.inv.items() if k[0] == c}; cap = [3000, 8000, 15000, 30000, 0][rank]; kit = KITS[o]
            check(not [k for k in eq if k >= 9], f'{short}: 소지품 칸에 장비'); ty = {k: ITEMS[x][0] for k, x in eq.items()}
            check(ty.get(4) == 12 and ty.get(5) == 13 and ty.get(6) == 14 and all(ty[k] in (2, 3, 4, 5, 6, 7, 8, 9, 10) for k in ty if k < 4) and any(ty[k] in (2, 3, 4) for k in ty if k < 4), f'{short} {rank}: 칸 {ty}')
            check((8 in eq) == any(ITEMS[x][0] == 1 for x in kit) and (8 not in eq or ty[8] == 1), f'{short}: 말')
            ws = [ty[k] for k in ty if k < 4]; check((8 in ws) == (5 in ws) and (9 in ws) == (6 in ws) and (7 not in ws or 2 in ws), f'{short}: 무기 짝 {ws}')
            for k, x in eq.items():
                same = [y for y in kit if ITEMS[y][0] == ITEMS[x][0]]; inside = [y for y in same if not cap or ITEMS[y][1] <= cap]
                want = max(ITEMS[y][1] for y in inside) if inside else min(ITEMS[y][1] for y in same); check(ITEMS[x][1] == want, f'{short} {rank}: 값 {ITEMS[x][1]} != {want}')
            check(vm.level[c] == [28, 33, 38, 43, 48][rank], f'레벨 {vm.level[c]}'); check(all(vm.attr[(c, a)] == b + g * rank for a, (b, g) in enumerate(M.ATTR)) and all(vm.prof[(c, p)] == 250 + 45 * rank for p in range(M.N_PROF)) and M.N_PROF == 7, '능력치')
            sk = [v for (t, s), v in vm.tskill.items() if t == c]; check(len(sk) == len(M.SKILLS) + len(M.SKILLS2) and all(1 <= v <= 10 for v in sk) and len([1 for (t, _), v in vm.points.items() if t == c and v == 0]) == 3, f'스킬 {sk}')
    # ---- 모집 비용·기록·세력
    w = world(vm); vm.s('players_kingdom', 19); vm.s('player_has_homage', 1); b = vm.g('omcs_budget'); ok, i = hire(vm, w, 3); check(ok == 1 and b - vm.g('omcs_budget') == 250000 == vm.g('omcs_wk_out') == w.c(i, M.C_COST) and w.c(i, M.C_FAC) == 19, '비용')
    check(vm.g('omcs_rc_slot') == -1 and any('지휘관으로 모집했습니다. (군사 예산 -250000' in m for m in vm.msgs), f'알림 {vm.msgs[-1:]}'); check(w.val() == 0 and w.c(i, 0) == 1, '모집 뒤 무결성 0')
    vm.s('oso_ch_mfree', 1); w = world(vm); vm.s('oso_ch_mfree', 1); vm.msgs = []; ok, i = hire(vm, w, 0); m_ = [m for m in vm.msgs if '모집했습니다' in m]; vm.s('oso_ch_mfree', 0)
    check(ok == 1 and len(m_) == 1 and m_[0].endswith('지휘관으로 모집했습니다.'), f'R2-C11 비용 면제 모집 알림 {m_}')
    # ---- 실패하면 무변경
    for nm, kw, why, rank in [('꺼짐', {'omcs_off': 1}, 1, 0), ('재건', {O.REBUILD_VAR: 3}, 1, 0), ('야영', {'omcs_remote': 1}, 6, 0), ('정지', {'oso_suspended': 1}, 2, 0), ('본부 등급', {'oso_lv_warhq': 2}, 3, 2), ('예산', {'omcs_budget': 24999}, 5, 0)]:
        w = world(vm); vm.s('omcs_rc_rank', rank); vm.run('omcs_rc_open'); vm.s('omcs_rc_rank', rank); vm.run('omcs_rc_prep'); [vm.s(k, v) for k, v in kw.items()]; vm.run('omcs_rc_check'); check(vm.regs[0] == why, f'사유 {nm}: {vm.regs[0]}')
        a = snap(vm, w); vm.run('omcs_recruit'); check(vm.regs[0] == 0 and snap(vm, w) == a, f'{nm}: 실패했는데 바뀜')
    w = world(vm); vm.run('omcs_rc_open'); w.c(0, 0, 1); a = snap(vm, w); vm.run('omcs_recruit'); check(vm.regs[0] == 0 and snap(vm, w) == a, '그 사이 찬 자리')
    w = world(vm); vm.s('omcs_rc_rank', 4); vm.s('oso_lv_warhq', 2); vm.run('omcs_rc_open'); check(vm.g('omcs_rc_rank') == 1, '열 때 계급을 본부 등급까지로')
    # ---- 60명과 61번째, 이름 중복 없음(문화 하나에 40명까지)
    w = world(vm)
    for n in range(60):
        ok, i = hire(vm, w, n % 5); check(ok == 1, f'{n + 1}번째 모집')
    check(len({w.c(i, M.C_NAME) for i in range(60)}) >= 38 and all(w.c(i, 0) == 1 for i in range(60)), '60명'); a = snap(vm, w); vm.s('omcs_rc_rank', 0); vm.run('omcs_rc_open'); vm.run('omcs_rc_check'); check(vm.regs[0] == 4 and vm.g('omcs_rc_slot') == -1, f'61번째 사유 {vm.regs[0]}')
    a = snap(vm, w); vm.run('omcs_recruit'); check(vm.regs[0] == 0 and snap(vm, w) == a, '61번째 무변경'); check(w.val() == 0, '60명 무결성')
    w = world(vm); seen = set()
    for n in range(30):
        ok, i = hire(vm, w, 0); seen.add(w.c(i, M.C_NAME))
    check(len(seen) >= 29, f'이름 중복 {len(seen)}')
    # 수정 지시서 5 OMCS-C03: 한 기사단(문화 하나: 남자 이름 40 + 여자 이름 16)에서 56명까지는 이름이 모두 다르다. 40번 뽑아 못 찾으면 이름표를 차례로 훑는다
    w = world(vm); got = []
    for n in range(60):
        ok, i = hire(vm, w, n % 5); got.append(w.c(i, M.C_NAME))
    check(len(set(got[:56])) == 56, f'OMCS-C03: 지휘관 56명의 이름이 모두 달라야 한다(다른 이름 {len(set(got[:56]))}개)')
    check(len({x // 100 for x in got}) == 1 and set(got[:56]) == {x for x, _ in NM.NAMES if x // 100 == got[0] // 100}, 'OMCS-C03: 그 문화의 이름표(두 성별)를 다 쓴다')
    check(len(set(got)) == 56 and all(x >= 0 for x in got), f'OMCS-C03: 이름표를 다 쓴 뒤(57번째부터)에만 겹치는 이름 {len(set(got))}')
    # 처음 뽑기가 성공하면 결과와 난수 소비가 그대로: 이름 하나에 난수 한 번(여성은 두 번)
    import random as _r
    w = world(vm); vm.run('omcs_rc_open'); i = vm.g('omcs_rc_slot'); r = _r.Random(); r.setstate(vm.rng.getstate()); sex = vm.g('omcs_rc_sex'); x = r.randrange(0, 40)
    if sex == 1:
        x = r.randrange(60, 76)
    vm.run('omcs_rc_roll', 1); check(vm.g('omcs_rc_name') % 100 == x and vm.rng.getstate() == r.getstate(), f'OMCS-C03: 처음 뽑기가 성공할 때의 이름·난수 소비가 달라짐 {vm.g("omcs_rc_name")} {x}')
    # ---- 다시 뽑기는 빈 자리만
    w = world(vm); vm.run('omcs_rc_open'); i = vm.g('omcs_rc_slot'); c = w.c0 + i; f0, n0 = vm.faces[c], vm.tnames[c]; vm.run('omcs_rc_roll', 1); check(vm.faces[c] == f0, '이름만'); n1 = vm.tnames[c]; vm.run('omcs_rc_roll', 2); check(vm.tnames[c] == n1 and vm.faces[c] != f0, '얼굴만')
    w.c(i, 0, 1); x = (vm.faces[c], vm.tnames[c]); vm.run('omcs_rc_roll', 3); check((vm.faces[c], vm.tnames[c]) == x, '활동 지휘관은 다시 뽑지 않음')
    w = world(vm); vm.run('omcs_rc_open'); i = vm.g('omcs_rc_slot'); vm.inv[(w.c0 + i, 12)] = [5, 0, 1]; vm.run('omcs_rc_equip', i, 0); check((w.c0 + i, 12) not in vm.inv, '남은 소지품을 비움')
    # ---- 이름 바꾸기
    w = world(vm); ok, i = hire(vm, w); c = w.c0 + i
    for s, good in [('새 이름', 1), ('  앞뒤 빈칸 ', 1), ('', 0), ('   ', 0), ('가' * (M.NAME_MAX + 1), 0)]:
        b4 = vm.tnames[c]; vm.strs[0] = s; vm.run('omcs_rename', i); check(vm.regs[0] == good and vm.tnames[c] == (s.strip() if good else b4), f'이름 바꾸기 {s[:8]!r}')
    check(w.c(i, M.C_NAME) == -1, '직접 쓴 이름 표시')
    # ---- 퇴역
    for nm, fn, why in [('가능', lambda: None, 0), ('야영', lambda: vm.s('omcs_remote', 1), 1), ('꺼짐', lambda: vm.s('omcs_off', 1), 1), ('포로', lambda: vm.tslots.update({(c, 8): 4}), 2), ('군대', lambda: w.army(i), 3), ('영주', lambda: w.c(i, C.C_LORD, 1), 4), ('빈 자리', lambda: w.c(i, 0, 0), 5)]:
        w = world(vm); ok, i = hire(vm, w); c = w.c0 + i; fn(); vm.run('omcs_retire_check', i); check(vm.regs[0] == why, f'퇴역 사유 {nm}: {vm.regs[0]}')
        a, b4 = snap(vm, w), dict(vm.inv); vm.run('omcs_retire', i); check(vm.regs[0] == (why == 0), f'퇴역 {nm}'); check(why == 0 or (snap(vm, w) == a and vm.inv == b4), f'퇴역 실패 {nm}: 무변경')
        if why == 0:
            st = [k[0] for k in vm.inv]; check(all(T[O.STORES[0]] <= t <= T[O.STORES[2]] for t in st) and sorted(x[0] for x in vm.inv.values()) == sorted(x[0] for x in b4.values()), '장비를 창고로')
            check(all(w.c(i, k) == 0 for k in range(32)) and w.a(i, C.A_GROUP) == -1 and all(vm.tslots[(c, k)] == v for k, v in ((2, 0), (8, -1), (10, -1))), '퇴역 기록'); check(w.val() == 0, '퇴역 뒤 무결성')
            ok, j = hire(vm, w); check(ok == 1 and j == i, '자리 다시 쓰기')
    w = world(vm); vm.s('oso_lv_storage', 0); ok, i = hire(vm, w); n = len(vm.inv); vm.run('omcs_retire_check', i); check((vm.regs[0], vm.regs[1], vm.regs[2]) == (0, n, n), '창고 없음: 모두 사라짐'); vm.run('omcs_retire', i); check(vm.inv == {}, '창고 없음')
    w = world(vm); vm.s('oso_lv_storage', 1); ok, i = hire(vm, w); st = T[O.STORES[0]]
    for k in range(10, 10 + 93):
        vm.inv[(st, k)] = [5, 0, 1]
    n = len([1 for k in vm.inv if k[0] == w.c0 + i]); vm.run('omcs_retire_check', i); check(vm.regs[2] == n - 3, f'모자란 자리 {vm.regs[2]}'); vm.run('omcs_retire', i); check(len([1 for k in vm.inv if k[0] == st]) == 96, '자리만큼만')
    w = world(vm); ok, i = hire(vm, w); vm.run('omcs_cleanup'); check(w.c(i, 0) == 0 and all(k[0] != w.c0 + i for k in vm.inv) and vm.inv, '정리도 장비를 창고로')
    # ---- 주급
    for lv, pct in ((0, 100), (1, 90), (3, 70)):
        vm.s('oso_lv_quarters', lv)
        for r, x in enumerate((500, 1000, 1800, 3000, 5000)):
            vm.run('omcs_rank_wage', r); check(vm.regs[0] == x * pct // 100, f'주급 {lv} {r}')
    # ---- 목록: 거르기 x 정렬 전 조합
    w = world(vm); rnd = vm.rng; L = []
    for i in range(25):
        st = [1, 1, 2, 2, 3, 4][i % 6]; w.c(i, 0, st); w.c(i, C.C_ORDER, kn0); w.c(i, C.C_RANK, i % 5); w.c(i, M.C_LOYAL, (i * 37) % 101); w.c(i, M.C_EXP, (i * 53) % 400); vm.tnames[w.c0 + i] = f'용 {NM.MALE["west"][(i * 7) % 40]}'; size = act = 0
        if st == 2:
            pid = w.army(i, n=10 + (i * 13) % 50); act = [0, 3][i % 2 == 0]; w.a(i, C.A_STATE, act); size = vm.companions[pid]
        if st == 3:
            vm.tslots[(w.c0 + i, 8)] = 4
        lord = int(i % 7 == 0); w.c(i, C.C_LORD, lord); L.append(dict(i=i, st=st, r=i % 5, loy=(i * 37) % 101, exp=(i * 53) % 400, nm=vm.tnames[w.c0 + i], size=size, act=act, lord=lord))
    keys = [lambda x: -x['r'], lambda x: x['nm'], lambda x: -x['loy'], lambda x: -x['size'], lambda x: -x['exp'], lambda x: -x['lord'], lambda x: x['st']]
    flt = [lambda x: True, lambda x: x['st'] in (1, 2), lambda x: not x['lord'] and (x['st'] == 1 or (x['st'] == 2 and not x['act'])), lambda x: x['act'] > 0 or (x['lord'] and x['st'] == 2), lambda x: x['st'] == 3, lambda x: x['st'] == 4, lambda x: x['lord']]
    for rk, st, so, q in itertools.product(range(0, 6), range(7), range(7), ('', '마', '없는 이름')):
        if q and (rk or so):
            continue
        vm.s('omcs_ls_rank', rk); vm.s('omcs_ls_state', st); vm.s('omcs_ls_sort', so); vm.s('omcs_ls_q', int(bool(q))); vm.tplural[T[M.QTRP]] = q; vm.run('omcs_list')
        want = [x['i'] for x in sorted([x for x in L if (not rk or x['r'] == rk - 1) and flt[st](x) and q in x['nm']], key=keys[so])]; got = [vm.tslots[(w.s3, M.LS_AT + k)] for k in range(vm.regs[0])]
        check(got == want, f'목록 {rk} {st} {so} {q!r}: {got} != {want}')
    check(all(vm.tslots.get((w.s3, k), 0) in (0, -1) for k in range(100, 292)), '목록이 그룹 기록을 건드림')
    # R2-C17: 영주(군대 있음, 군대 상태 0)는 대기가 아니라 작전 중
    w = world(vm); [vm.s(f'omcs_ls_{k}', 0) for k in ('rank', 'sort', 'q')]; w.army(0); w.c(0, C.C_LORD, 1); w.c(1, C.C_STATE, C.CS_WAIT); got = {}
    for st in (2, 3):
        vm.s('omcs_ls_state', st); vm.run('omcs_list'); got[st] = [vm.tslots[(w.s3, M.LS_AT + k)] for k in range(vm.regs[0])]
    check(got == {2: [1], 3: [0]}, f'R2-C17 지휘관 목록의 영주 {got}'); vm.s('omcs_ls_state', 0)
    # ---- 예산
    for mode, amt, fu, bu, mv in [(1, 1000, 5000, 0, 1000), (1, -1, 5000, 10, 5000), (1, 10000, 5000, 0, 5000), (1, 1000, 0, 0, 0), (1, 10 ** 6, 10 ** 9, O.FUNDS_CAP - 7, 7), (2, 1000, 10, 4000, 1000), (2, -1, 0, 4000, 4000), (2, 1000, O.FUNDS_CAP - 5, 4000, 5), (2, 1000, 0, 0, 0)]:
        w = world(vm); vm.s('oso_funds', fu); vm.s('omcs_budget', bu); vm.s('omcs_amt', amt); vm.run('omcs_bg_move', mode); d = mv if mode == 1 else -mv
        check((vm.regs[0], vm.g('oso_funds'), vm.g('omcs_budget')) == (mv, fu - d, bu + d), f'예산 {mode} {amt}: {vm.regs[0]}')
    for kw in ({'omcs_remote': 1}, {'omcs_off': 1}):
        w = world(vm); [vm.s(k, v) for k, v in kw.items()]; vm.s('omcs_amt', 100); f0 = vm.g('oso_funds'); vm.run('omcs_bg_move', 1); check(vm.regs[0] == 0 and vm.g('oso_funds') == f0, f'예산 {kw}')


def page_roundtrip(vm, label, size, rows, name, base, nav, source, page, load, click, ov):
    """M02 필터 없는 화면에서 실제 이전·다음 단추와 행별 원본 ID를 왕복 대조한다."""
    end = max(0, (size - 1) // rows)
    vm.s(page, 0)
    pages = {}
    for i in [*range(end + 1), *range(end - 1, -1, -1)]:
        load(name)
        assert vm.g(page) == i, (label, size, i, vm.g(page))
        assert (ov(nav) >= 0) == (i > 0) and (ov(nav + 1) >= 0) == (i < end), (label, i, '이전·다음')
        expected = min(rows, size - i * rows)
        ids = []
        for r in range(rows):
            assert (ov(base + r) >= 0) == (r < expected), (label, i, r)
            if r < expected:
                ids.append(vm.tslots[(vm.trp[C.S3], source + i * rows + r)])
        if i in pages:
            assert ids == pages[i], (label, i, ids, pages[i])
            if i:
                click(name, nav)
        else:
            pages[i] = ids
            if end:
                click(name, nav + int(i < end))
    assert sorted(v for part in pages.values() for v in part) == list(range(size)), (label, size, pages)
    print('M02', label, size, '명, 왕복 ID 일치')


def ui_tests(out):
    vm = TC.VM(out); load_items(out, vm); S = {}; T = vm.trp
    for f, name, ops in pa.walk(out):
        if f == 'presentations' and name in U.NEW_PRSNT:
            S.setdefault(name, []).append(ops)
    ov = lambda k: vm.tslots[(T[O.STORE], k)]  # noqa: E731

    def load(n):
        vm.overlays.clear(); vm.ovpos.clear(); vm.ovsize.clear(); vm.ovflag.clear(); vm.ovrow.clear(); vm.next_ov = 0; vm.opened = []; vm.closed = False; vm.portrait = None; vm.ops(S[n][0]); x = TO.overlaps(vm); check(not x, f'{n} 겹침 {x[:4]}')
        for b in TO.boxes(vm):
            check('다시 ' in str(b[0]) or b[1] >= 0 and b[2] <= 1000 and b[3] >= 0 and b[4] <= 750 or '군사 예산은 지휘관' in str(b[0]), f'{n} 화면 밖 {b}')
        return [o[1] for o in vm.overlays.values() if o[1]]
    click = lambda n, k, p2=0: vm.ops(S[n][2], ov(k), p2)  # noqa: E731

    def typed(n, k, s):
        vm.strs[0] = s; vm.trigger = (ov(k), 0); vm.block(S[n][2], 0, len(S[n][2]), {}, [])
    # ---- 모집 화면
    w = world(vm); vm.s('omcs_budget', 60000); vm.run('omcs_rc_open'); R = K.UR
    for r in range(5):
        load(K.RECRUIT); click(K.RECRUIT, R + r); check(vm.g('omcs_rc_rank') == r and vm.opened == [K.RECRUIT], f'계급 줄 {r}'); t = load(K.RECRUIT); check('모집할 수 있습니다.' in t if r < 2 else '군사 예산이 모자랍니다 (군사 예산에서 배정).' in t, f'모집 상태 {r}')
        check(f'기본 병력 {[50, 100, 180, 300, 500][r]}명, 증원 한도 {[50, 100, 180, 300, 500][r]}명' in t and f'군사 본부 {r + 1}등급 필요' in t and '빈 자리 60/60' in t and vm.portrait == w.c0 + vm.g('omcs_rc_slot'), f'모집 문구 {r}')
        check((ov(R + 9) != -1) == (r < 2), '모집 버튼')
    vm.s('omcs_rc_rank', 1); load(K.RECRUIT); bx = TO.boxes(vm); nb = [b for b in bx if b[0].startswith('글자 상자')]; sb = [b for b in bx if b[0] == '바꾸기' and b[3] > 500]
    check(len(nb) == 1 and len(sb) == 1 and sb[0][2] == nb[0][2] == 806, f'DSN-35 성별 바꾸기 버튼의 오른쪽 끝 = 이름 입력칸의 오른쪽 끝 {sb} {nb}')
    # 수정 지시서 3 DSN-35(추가 작업 D): 계급 목록의 바탕은 아래 설명 상자와 같은 좌우 끝(50~484). 줄 5개(메시 폭 355 고정)와 그 글자는 바탕 가운데
    mb = TO.mesh_boxes(vm); well = [b for b in mb if b[0].startswith('목록 바탕')]; dc = [b for b in mb if b[0].startswith('판 (50, 182, ') and b[4] - b[3] > 100]; rws = [b for b in bx if b[0] == TO.IMG and b[2] - b[1] == 355]
    check(len(well) == 1 and len(dc) == 1 and (dc[0][1], dc[0][2]) == (50, 484) and abs(well[0][1] - dc[0][1]) <= 2 and abs(well[0][2] - dc[0][2]) <= 2, f'DSN-35 계급 목록 바탕의 좌우 끝 = 설명 상자의 좌우 끝 {well} {dc}')
    check(len(rws) == 5 and len({(b[1], b[2]) for b in rws}) == 1 and well and abs((rws[0][1] - well[0][1]) - (well[0][2] - rws[0][2])) <= 2, f'DSN-35 계급 줄은 바탕 가운데 {rws[:1]} {well}')
    lab = [(t_[1] + t_[2]) / 2 for r_ in rws for t_ in bx if t_[0] != TO.IMG and TO.label_in(r_, t_)]
    check(len(lab) == 5 and rws and all(abs(c_ - (rws[0][1] + rws[0][2]) / 2) <= 1 for c_ in lab), f'DSN-35 계급 줄의 글자는 줄 가운데 {lab}')
    check(min(b[1] for b in mb if b[0].startswith('판 (500, 152, ')) - well[0][2] == 16, f'DSN-35 오른쪽 패널과의 간격은 설명 상자와 같다 {well}')
    i = vm.g('omcs_rc_slot'); typed(K.RECRUIT, R + 5, '새 이름'); check(vm.tnames[w.c0 + i] == '새 이름' and vm.g('omcs_rc_name') == -1, '이름 상자'); typed(K.RECRUIT, R + 5, ''); check(vm.tnames[w.c0 + i] == '새 이름' and vm.overlays[ov(R + 11)][1] == '쓸 수 없는 이름입니다.' and vm.overlays[ov(R + 5)][1] == '새 이름', '빈 이름 거부')
    s0 = vm.g('omcs_rc_sex'); click(K.RECRUIT, R + 6); check(vm.g('omcs_rc_sex') == 1 - s0 and vm.ttype[w.c0 + i] == 1 - s0 and vm.opened == [K.RECRUIT], '성별 바꾸기')
    load(K.RECRUIT); typed(K.RECRUIT, R + 5, '가나'); click(K.RECRUIT, R + 8); check(vm.tnames[w.c0 + i] == '가나', '얼굴만 다시'); load(K.RECRUIT); check(vm.tnames[w.c0 + i] == '가나', '화면을 다시 열어도 이름 유지')
    click(K.RECRUIT, R + 9); check(vm.g('oso_confirm') == K.CF_RECRUIT, '모집 확인'); t = load(K.RECRUIT); check(any('군사 예산 60000 -> 0 디나르' in x for x in t) and '모집' not in t, f'확인 문구 {t}'); vm.key = 1; vm.ops(S[K.RECRUIT][1]); vm.key = None; check(vm.g('oso_confirm') == 0 and w.c(i, 0) == 0, 'Esc = 취소')
    vm.s('oso_confirm', K.CF_RECRUIT); load(K.RECRUIT); click(K.RECRUIT, O.CONFIRM_SLOTS[1]); check(vm.g('oso_confirm') == 0 and w.c(i, 0) == 0 and vm.g('omcs_budget') == 60000, '취소')
    vm.s('oso_confirm', K.CF_RECRUIT); load(K.RECRUIT); click(K.RECRUIT, O.CONFIRM_SLOTS[0]); check(vm.opened == [K.DETAIL] and w.c(i, 0) == 1 and w.c(i, M.C_NAME) == -1 and vm.tnames[w.c0 + i] == '가나' and vm.g('omcs_sel') == i, '모집 실행')
    vm.run('omcs_rc_open'); load(K.RECRUIT); vm.s('oso_confirm', K.CF_RECRUIT); load(K.RECRUIT); vm.s('omcs_budget', 0); click(K.RECRUIT, O.CONFIRM_SLOTS[0]); check(vm.opened[-1:] == [K.RECRUIT] and vm.msgs[-1] == '모집하지 못했습니다. 다시 확인하십시오.', '확인 사이에 바뀜')
    load(K.RECRUIT); click(K.RECRUIT, R + 10); check(vm.opened == [K.LIST], '목록으로')
    for kw, why in (({'oso_suspended': 1}, 2), ({'oso_lv_warhq': 1, 'omcs_rc_rank': 3}, 3)):
        w = world(vm); vm.run('omcs_rc_open'); [vm.s(k, v) for k, v in kw.items()]; check(K.RC_WHY[why] in load(K.RECRUIT), f'사유 표시 {why}')
    w = world(vm); [w.c(i, 0, 1) for i in range(60)]; vm.run('omcs_rc_open'); t = load(K.RECRUIT); check(K.RC_WHY[4] in t and '빈 자리 0/60' in t and vm.portrait is None and ov(R + 5) == -1, '빈 자리 없음 화면')
    # ---- 목록
    L = K.UL; w = world(vm); t = load(K.LIST); check('조건에 맞는 지휘관이 없습니다.' in t and '지휘관 0명 (1/1쪽)' in t, '빈 목록')
    for count in (0, M.LIST_ROWS, M.LIST_ROWS + 1, C.N_CMD):
        w = world(vm)
        for i in range(count):
            hire(vm, w, i % 5)
        page_roundtrip(vm, '지휘관', count, M.LIST_ROWS, K.LIST, L, L + 15, M.LS_AT, 'omcs_ls_page', load, click, ov)
    w = world(vm)
    for n in range(23):
        hire(vm, w, n % 5)
    vm.s('omcs_ls_sort', 0); t = load(K.LIST); check('지휘관 23명 (1/3쪽)' in t and len([x for x in t if '충성도 60' in x]) == 10 and ov(L + 15) == -1 and ov(L + 16) != -1, f'목록 1쪽 {t[:6]}')
    check(any('불사조 총사령관' in x and '군대 없음' in x for x in t), '목록 줄'); click(K.LIST, L + 16); check(vm.g('omcs_ls_page') == 1 and vm.opened == [K.LIST], '다음 쪽'); load(K.LIST); click(K.LIST, L + 16); t = load(K.LIST); check('지휘관 23명 (3/3쪽)' in t and ov(L + 16) == -1 and ov(L + 3) == -1 and ov(L + 2) != -1, '마지막 쪽')
    want = vm.tslots[(w.s3, M.LS_AT + 21)]; click(K.LIST, L + 1); check(vm.opened == [K.DETAIL] and vm.g('omcs_sel') == want, '줄 → 상세')
    for k, v, n in ((2, 'omcs_ls_rank', 6), (3, 'omcs_ls_state', 7), (4, 'omcs_ls_sort', 7)):
        for x in range(n):
            vm.s('omcs_ls_page', 2); load(K.LIST); b = vm.g(v); click(K.LIST, L + 10 + k); check(vm.g(v) == (b + 1) % n and vm.g('omcs_ls_page') == 0, f'{v} 바꾸기')
    load(K.LIST); typed(K.LIST, L + 10, vm.tnames[w.c0].split(' ')[1]); check(vm.g('omcs_ls_q') == 1, '검색'); t = load(K.LIST); check(any('지휘관 1명' in x or '지휘관 2명' in x for x in t), f'검색 결과 {t[:4]}'); click(K.LIST, L + 11); check(vm.g('omcs_ls_q') == 0, '검색 지우기'); load(K.LIST); typed(K.LIST, L + 10, ''); check(vm.g('omcs_ls_q') == 0, '빈 검색어')
    load(K.LIST); click(K.LIST, L + 17); check(vm.opened == [K.RECRUIT] and vm.g('omcs_rc_slot') == 23, '모집으로'); load(K.LIST); click(K.LIST, L + 18); check(vm.opened == [U.HQ], '본부로'); vm.s('omcs_remote', 1); load(K.LIST); check(ov(L + 17) == -1, '야영에서는 모집 없음'); vm.key = 1; vm.opened = []; vm.ops(S[K.LIST][1]); vm.key = None; check(vm.opened == [U.HQ], '목록 Esc')
    # ---- 상세
    D = K.UD; w = world(vm)
    for n in range(3):
        hire(vm, w, n)
    vm.s('omcs_ls_sort', 0); vm.s('omcs_sel', 1); w.c(1, M.C_LOYAL, 76); w.c(1, M.C_EXP, 12); vm.day = 14; t = load(K.DETAIL)
    for s in ('계급: 불사조 기사대장', '상태: 군대 없음', '충성도: 76 (충성)', '레벨 33, 복무 4일', '근력 20, 민첩 17, 지력 13, 매력 17', '한손 무기 295, 양손 무기 295, 장병기 295, 활 295', '쇠뇌 295, 투척 무기 295, 화기 295', '지휘 경험 12, 승리 0회, 공성 0회', '주급 1000 디나르, 모집 비용 60000 디나르', '지휘 군대: 없음', '2/3'):
        check(s in t, f'상세 문구 {s}')
    # 수정 지시서 3 DSN-39: 상세의 버튼 이름(지휘관 장비, 영주 신분)이 있고 글자가 줄지 않는다(여백 10 이상)
    gb = {b[0]: b for b in TO.game_buttons(vm)}
    check('지휘관 장비' in gb and '영주 신분' in gb and '장비 관리' not in gb and '영주 관리' not in gb and all(TO.btn_slack(n_, gb[n_][2] - gb[n_][1], gb[n_][4] - gb[n_][3]) >= 10 for n_ in ('지휘관 장비', '영주 신분') if n_ in gb),
          f'DSN-39 상세 버튼 이름과 여백 {sorted(gb)}')
    # 수정 지시서 7 DSN-51: 행동 버튼 2행 3열. 2·3열의 아이콘은 앞 열 버튼보다 자기 버튼에 가깝다: (앞 버튼 끝~아이콘) >= 1.5 x (아이콘~자기 버튼).
    # 게임 캡처에서 잰 틈(자기 버튼 약 16, 앞 버튼 약 9)은 상자로 잰 틈(7.2, 2)보다 8.8·7 크므로, 그만큼 더한 값으로도 1.5배가 되게 한다.
    # 가장 왼쪽 아이콘은 x 362 이상(알림 구역 밖), 버튼은 x 950 안, 버튼 글 여백 10 이상, 겹침·구역 침범 없음
    ib = sorted((b for b in TO.mesh_boxes(vm) if b[0].startswith('아이콘') and 120 < b[3] < 200 and b[1] >= 300), key=lambda b: (-b[3], b[1]))
    bb = sorted((gb[v_] for _, v_ in K.DETAIL_BTN[:6] if v_ in gb), key=lambda b: (-b[3], b[1])); g51 = []
    for k_, (i_, b_) in enumerate(zip(ib, bb)):
        own_ = b_[1] - i_[2]; prev_ = i_[1] - bb[k_ - 1][2] if k_ % 3 else None
        g51.append((b_[0], round(own_, 1), None if prev_ is None else round(prev_, 1), own_ > 0 and (prev_ is None or (prev_ >= 1.5 * own_ and prev_ + 7 >= 1.5 * (own_ + 8.8)))))
    check(len(ib) == len(bb) == 6 and all(x[3] for x in g51) and min(b[1] for b in ib) >= 362 and max(b[2] for b in bb) <= 950 and all(TO.btn_slack(b[0], b[2] - b[1], b[4] - b[3]) >= 10 for b in bb)
          and not TO.zone_hits(vm) and not TO.overlaps(vm), f'DSN-51 상세 행동 버튼의 아이콘 틈(버튼, 자기 버튼과의 틈, 앞 버튼과의 틈, 통과) {g51}, 아이콘 {[(b[1], b[3]) for b in ib]}, 구역 {TO.zone_hits(vm)[:2]}, 겹침 {TO.overlaps(vm)[:2]}')
    check(vm.portrait == w.c0 + 1, '초상'); click(K.DETAIL, D + 9); check(vm.g('omcs_sel') == 2, '이전'); vm.opened = []; load(K.DETAIL); check(ov(D + 9) == -1, '첫 지휘관'); click(K.DETAIL, D + 10); check(vm.g('omcs_sel') == 1, '다음')
    for lo, s in ((0, '이탈 위험'), (30, '불안정'), (50, '보통'), (75, '충성'), (90, '절대 충성')):
        w.c(1, M.C_LOYAL, lo); check(f'충성도: {lo} ({s})' in load(K.DETAIL), f'충성 {lo}')
    for k, (b, name) in enumerate(K.DETAIL_BTN):
        load(K.DETAIL); click(K.DETAIL, D + k)
        if b == 'list':
            check(vm.opened == [K.LIST], '목록으로')
        elif b == 'retire':
            check(vm.g('oso_confirm') == K.CF_RETIRE, '퇴역 확인'); vm.s('oso_confirm', 0)
        elif b == 'order':
            check(vm.overlays[ov(D + 11)][1] == '군대가 없습니다.', '군사 명령')
        elif b == 'equip':
            check(vm.opened == ['prsnt_omcs_gear'], '지휘관 장비')
        elif b == 'lord':
            check(vm.opened == ['prsnt_omcs_lord'] and vm.g('omcs_ld_back') == 1, '영주 관리')
        elif b in ('rank', 'loyal'):
            check(vm.opened == [f'prsnt_omcs_{b}'], f'상세 {b}')
        elif b == 'army':
            check(vm.opened == ['prsnt_omcs_compose'], '군대 상세 → 편성')
        else:
            check(vm.overlays[ov(D + 11)][1] == f'{name}: 아직 열리지 않은 화면입니다.', f'상세 {name}')
    load(K.DETAIL); typed(K.DETAIL, D + 8, '바꾼 이름'); check(vm.tnames[w.c0 + 1] == '바꾼 이름', '상세 이름'); typed(K.DETAIL, D + 8, ' '); check(vm.overlays[ov(D + 11)][1] == '쓸 수 없는 이름입니다.' and vm.overlays[ov(D + 8)][1] == '바꾼 이름', '상세 빈 이름')
    p = w.army(1); vm.tslots[(w.c0 + 1, 10)] = p; t = load(K.DETAIL); check('지휘 군대: 병력 65명' in t and '상태: 대기' in t, '상세 군대'); click(K.DETAIL, D + 6); check(vm.g('oso_confirm') == 0 and vm.overlays[ov(D + 11)][1] == K.RT_WHY[3], '퇴역 사유'); vm.parties[p]['active'] = False; vm.tslots[(w.c0 + 1, 8)] = w.t1; t = load(K.DETAIL); check('상태: 포로' in t and '포로로 잡힌 곳: p_town_1' in t, f'포로 {t}'); vm.tslots[(w.c0 + 1, 8)] = -1
    vm.s('oso_confirm', K.CF_RETIRE); t = load(K.DETAIL); n = len([1 for k in vm.inv if k[0] == w.c0 + 1]); check(any(f'장비 {n}개는 창고로 가고, 자리가 없는 0개' in x for x in t), '퇴역 문구'); click(K.DETAIL, O.CONFIRM_SLOTS[1]); check(w.c(1, 0) == 1, '퇴역 취소'); vm.s('oso_confirm', K.CF_RETIRE); load(K.DETAIL); click(K.DETAIL, O.CONFIRM_SLOTS[0]); check(w.c(1, 0) == 0 and vm.opened[-1:] == [K.LIST], '퇴역 실행')
    load(K.DETAIL); check(K.LIST in vm.opened, '없는 지휘관이면 목록으로'); vm.s('omcs_sel', 0); vm.s('omcs_remote', 1); t = load(K.DETAIL); check(ov(D + 8) == -1 and vm.tnames[w.c0] in t, '야영: 이름은 글자로'); load(K.DETAIL); click(K.DETAIL, D + 6); check(vm.overlays[ov(D + 11)][1] == K.RT_WHY[1], '야영에서 퇴역')
    # ---- 예산
    B = K.UB; w = world(vm); hire(vm, w, 0); hire(vm, w, 1); vm.s('omcs_budget', 2000); vm.s('oso_funds', 50000); t = load(K.BUDGET); check('군사 예산 2000 디나르' in t and '예상 주급 합계 1500 디나르 (지휘관 2명, 숙소 할인 포함)' in t, f'예산 {t}')
    for k, (c, a) in enumerate([(K.CF_IN, x) for x in (*O.AMOUNTS, -1)] + [(K.CF_OUT, x) for x in (*O.AMOUNTS, -1)]):
        vm.s('oso_confirm', 0); load(K.BUDGET); click(K.BUDGET, B + k); check((vm.g('oso_confirm'), vm.g('omcs_amt')) == (c, a), f'예산 버튼 {k}')
    vm.s('omcs_amt', 1000); vm.s('oso_confirm', K.CF_IN); t = load(K.BUDGET); check(any('기사단 자금 50000 -> 49000' in x for x in t), f'배정 확인 {t}'); click(K.BUDGET, O.CONFIRM_SLOTS[0]); check((vm.g('omcs_budget'), vm.g('oso_funds')) == (3000, 49000), '배정'); vm.s('omcs_amt', -1); vm.s('oso_confirm', K.CF_OUT); load(K.BUDGET); click(K.BUDGET, O.CONFIRM_SLOTS[0]); check((vm.g('omcs_budget'), vm.g('oso_funds')) == (0, 52000), '회수')
    load(K.BUDGET)
    click(K.BUDGET, B + 9)
    check(vm.g('oso_confirm') == 0 and vm.g('omcs_budget') == 0 and vm.g('oso_funds') == 52000,
          'F08 잔액 0이면 회수 확인 없이 잔액 유지')
    # R2-C14: 받는 쪽이 상한이면 까닭을 말한다. 낼 돈이 없으면 그대로
    for bu, fu, cf, want in ((O.FUNDS_CAP, 1000, K.CF_IN, '군사 예산이 상한'), (O.FUNDS_CAP, 0, K.CF_IN, '옮길 금액이 없습니다.'), (1000, O.FUNDS_CAP, K.CF_OUT, '기사단 자금이 상한'), (0, O.FUNDS_CAP, K.CF_OUT, '옮길 금액이 없습니다.')):
        vm.s('omcs_budget', bu); vm.s('oso_funds', fu); vm.s('omcs_amt', 1000); vm.s('oso_confirm', cf); t = load(K.BUDGET); check(sum(1 for x in t if '상한(' in x or '옮길 금액이' in x) == 1 and any(x.startswith(want) for x in t), f'R2-C14 예산 {bu} 자금 {fu}: {t[-4:]}')
    vm.s('omcs_budget', 0); vm.s('oso_funds', 52000); vm.s('omcs_amt', -1)
    vm.s('oso_confirm', K.CF_OUT); check('옮길 금액이 없습니다.' in load(K.BUDGET), '0원'); click(K.BUDGET, O.CONFIRM_SLOTS[1]); load(K.BUDGET); click(K.BUDGET, B + 10); check(vm.opened[-1:] == [U.HQ], '예산 → 본부')


KITS, LEVELFAC = [], []


def main():
    if TC.SRC is None:
        raise SystemExit('사용: py -I -X utf8 tools/wbmerge/test_omcs_cmd.py <체인 출력의 base16>')
    tmp = tempfile.mkdtemp(prefix='omcs_cmd_'); out = os.path.join(tmp, 'out'); lay = json.load(open(P.DEF_LAYOUT, encoding='utf-8')); P.build(TC.SRC, out, lay)
    vm = TO.VM(out); KITS.extend(M.kit_tables(TC.SRC, TO.load_names(TC.SRC))[0]); LEVELFAC.extend(vm.fac_of[vm.trp['trp_dragon_knight'] + i] for i in range(19))
    print('[1] 스크립트'); script_tests(out)
    print('[2] 화면'); ui_tests(out)
    print('[3] 변이'); quiet[0] = True; n0 = len(bad); B = M.scripts(TC.SRC, TO.load_names(TC.SRC)); keep = dict(P.BODIES)
    muts = [('omcs_recruit', 'val_sub omcs_budget :l0', 'assign :l99 0'), ('omcs_rc_check', '!ge omcs_budget :l1', 'eq 0 1'), ('omcs_rc_check', '!gt oso_lv_warhq omcs_rc_rank', 'eq 0 1'), ('omcs_rc_check', '!eq oso_suspended 0', 'eq 0 1'), ('omcs_rc_check', 'eq :l5 0', 'eq 0 1'),
            ('omcs_rc_find', '!troop_slot_ge :l6 8 0', 'eq 0 0'), ('omcs_rc_find', 'ge :l1 :l9', 'eq 0 0'), ('omcs_rc_roll', 'eq :l3 0', 'eq 0 0'), ('omcs_rc_roll', 'assign :l9 1', 'assign :l99 0'), ('omcs_kit', 'gt :l11 :l12', 'eq 0 1'), ('omcs_kit', 'assign :l14 0', 'assign :l99 0'),
            ('omcs_rc_equip', 'troop_clear_inventory :l1', 'assign :l99 0'), ('omcs_rename', '!str_is_empty 1', 'eq 0 0'), ('omcs_retire_check', 'troop_slot_ge :l1 8 0', 'eq 0 1'), ('omcs_retire_check', 'eq :l5 1', 'eq 0 1'), ('omcs_retire_check', 'eq :l7 1', 'eq 0 1'), ('omcs_items_back', 'eq :l29 0', 'eq 0 0'),
            ('omcs_items_back', 'gt :l23 0', 'eq 0 0'), ('omcs_list', 'ge :l10 :l4', 'gt :l10 :l4'), ('omcs_list', '!str_contains 8 7 1', 'eq 0 1'), ('omcs_list', '!ge :l8 0', 'ge :l8 0'), ('omcs_bg_plan', 'val_min :l1 :l4', 'assign :l99 0'), ('omcs_bg_move', 'eq omcs_remote 0', 'eq 0 0'), ('omcs_rank_wage', 'val_max :l3 0', 'assign :l3 100')]
    for k, a, b in muts:
        assert a in B[k], (k, a)
        P.BODIES[k] = [b if x == a else x for x in B[k]]; d = os.path.join(tmp, 'm%d' % len(os.listdir(tmp))); TC.fast(out, d, k); P.BODIES.clear(); P.BODIES.update(keep); caught = False
        try:
            script_tests(d); caught = len(bad) > n0
        except (AssertionError, KeyError, IndexError, StopIteration, ValueError):
            caught = True
        del bad[n0:]; shutil.rmtree(d, ignore_errors=True)
        if not caught:
            print('  변이를 잡지 못함:', k, a); bad.append(f'변이 {k} {a}'); n0 += 1
    TO.zone_sweep(check, 'test_omcs_cmd', danger=('퇴역',)); shutil.rmtree(tmp, ignore_errors=True); print('결과:', '통과' if not bad else f'실패 {len(bad)}건'); sys.exit(bool(bad))


if __name__ == '__main__':
    main()
