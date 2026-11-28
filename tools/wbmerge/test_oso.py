"""OSO 생성기(oso_patch.py) 시험 — P1 기반(docs/oso/OSO_PLAN.md P1, OSO_13_IMPLEMENTATION_LOG.md).

실행: py -I -X utf8 tools/wbmerge/test_oso.py [입력 모듈(기본 build\\qst_full2 = 15단계 뒤 = 설치본과 같은 상태)]

1. 항등: 바뀌는 txt(menus·presentations·quick_strings·scripts·troops·variables) 외에는 바이트 동일.
   원본의 모든 연산 블록이 출력에 그대로 있고, 달라진 블록은 정해진 훅(요새 메뉴 머리, game_start·wse_savegame_loaded 끝,
   모드 옵션 화면 불러오기·이벤트)뿐이며 그 훅도 원본 연산을 앞에 그대로 둔다. 요새 메뉴 기존 선택지 15개 불변,
   기존 병종 레코드·변수 번호 불변(FIX-4 표식·보석 주머니 변수 포함), 새 변수는 base 뒤.
2. validate.py 오류 0.
3. 생성된 연산을 작은 해석기로 실행:
   19개 기사단 x oso_validate(사용 가능, 기사·하사관·세력·변환 원본 병종이 원본 표와 같음 — 표는 시험에 따로 적음),
   실패 사유(꺼짐·기사단장 아님·CKO·소속 없음·소규모 기사단·세력 불일치·계급·재건 중), 모드 0은 reg4·reg5를 안 바꾸고
   모드 1은 reg21~23을 되돌림, 요새 메뉴 선택지 조건(본부·주둔군·끄기), 머리 재건 문구, oso_init(한 번만·oso_off 보존),
   병영 한도, 본부 화면(문구·버튼 11개·'준비 중'·뒤로), 설정 화면(체크박스·완료), 모드 옵션 버튼.
4. 이중 적용·Modules 출력·변수 base 초과·배치 순서 불일치·병영 한도 오류·요새 메뉴 선택지 수 변화면 중단.
"""
import copy
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, '..', 'pctf'))
import oso_patch as O  # noqa: E402
import phase0_audit as pa  # noqa: E402
from port_items import PortError, OPC  # noqa: E402
from wbfmt import read_lines, load_names, parse_block, TAG_SHIFT, IDX_MASK, _RESTORE  # noqa: E402

ARGS = [a for a in sys.argv[1:] if not a.startswith('--')]
SRC = ARGS[0] if ARGS else os.path.join(HERE, '..', '..', 'build', 'qst_full2')
CHANGED = {'menus.txt', 'presentations.txt', 'quick_strings.txt', 'scripts.txt', 'troops.txt', 'variables.txt'}
REV = {v: k for k, v in OPC.items()}
# 원본 get_knighthood_order_info 표(2026-11-28 설치본 해석, OSO_00 3-3절). 생성기 출력과 따로 적어 두고 비교한다
ORDERS = [
    ('trp_dragon_knight', 'trp_dragon_drake', 'trp_rav_knight', 'trp_rav_kierguard'),
    ('trp_lion_knight', 'trp_lion_squire', 'trp_sarleon_knight', 'trp_sarleon_manatarms'),
    ('trp_empire_immortal', 'trp_empire_mortal', 'trp_empire_knight', 'trp_empire_legionnaire'),
    ('trp_dshar_windrider', 'trp_dshar_dustrider', 'trp_dshar_noble_cavalry', 'trp_dshar_dune_rider'),
    ('trp_lady_valkyrie', 'trp_lady_einherjar', 'trp_valkyrie', 'trp_fierd_hunter'),
    ('trp_griffon_knight', 'trp_griffon_retainer', 'trp_pendor_knight', 'trp_pendor_mtdmanatarms'),
    ('trp_falcon_knight', 'trp_falcon_talon', 'trp_maiden_adventurer', 'trp_maiden_adventurer'),
    ('trp_raven_spear_knight', 'trp_raven_spear_raven', 'trp_rav_knight', 'trp_mercenary_cavalry'),
    ('trp_radiant_cross_knight', 'trp_radiant_cross_attendant', 'trp_pendor_knight', 'trp_mercenary_sharp'),
    ('trp_clarion_ranger', 'trp_clarion_warden', 'trp_sarleon_knight', 'trp_sarleon_arm_longbowman'),
    ('trp_dawn_knight', 'trp_dawn_wyvern', 'trp_pendor_knight', 'trp_vanskerry_warrior'),
    ('trp_ebony_gauntlet', 'trp_ebony_hammer', 'trp_pendor_foot_knight', 'trp_pendor_manatarms'),
    ('trp_shadow_centurion', 'trp_shadow_marinus', 'trp_empire_knight', 'trp_empire_armored_pikeman'),
    ('trp_silvermist_ranger', 'trp_silvermist_halberdier', 'trp_pendor_gray_archer', 'trp_pendor_heavy_spearman'),
    ('trp_eventide_knight', 'trp_eventide_ghilman', 'trp_pendor_knight', 'trp_singalian_horseman'),
    ('trp_phoenix_knight', 'trp_phoenix_squire', 'trp_empire_knight', 'trp_empire_horseman'),
    ('trp_shadowwolves_knight', 'trp_wolf_squire', 'trp_empire_knight', 'trp_empire_arm_crossbowman'),
    ('trp_scorpion_assassin_knight', 'trp_scorpion_squire', 'trp_dshar_noble_cavalry', 'trp_dshar_ghazi_spearman'),
    ('trp_kraken_knight', 'trp_kraken_squire', 'trp_valkyrie', 'trp_fierd_warrior'),
]
fails = []


def check(ok, msg):
    if not ok:
        fails.append(msg); print('  실패:', msg)


class Fail(Exception):
    pass


ARITH = dict(add=lambda x, y: x + y, sub=lambda x, y: x - y, mul=lambda x, y: x * y, div=lambda x, y: int(x / y),
             mod=lambda x, y: x % y, min=min, max=max)


def tagged(kind, i):
    tags = {'trp': 5, 'fac': 6, 'qst': 7, 'pt': 8, 'p': 9, 'script': 13, 'prsnt': 21, 'qstr': 22}
    return (tags[kind] << TAG_SHIFT) | i


class VM:
    """생성된 txt의 연산을 실행한다(시험에 필요한 연산만). 세계 상태는 사전으로 둔다."""
    def __init__(self, d):
        self.N = load_names(d)
        L = read_lines(os.path.join(d, 'scripts.txt')); self.scripts = {}
        for k in range(2, len(L) - 1):
            t = L[k].split()
            if len(t) == 2 and t[1] == '-1':
                self.scripts[t[0]] = parse_block(L[k + 1].split(), 0)[0]
        self.var = {n: i for i, n in enumerate(self.N['var'])}
        self.trp = {n: i for i, n in enumerate(self.N['trp'])}
        self.fac_of = {}
        T = read_lines(os.path.join(d, 'troops.txt'))
        for x in T:
            t = x.split()
            if t[:1] and t[0].startswith('trp_') and t[0] in self.trp:
                self.fac_of[self.trp[t[0]]] = int(t[7])
        self.qtext = {}
        for ln in read_lines(os.path.join(d, 'quick_strings.txt'))[1:]:
            t = ln.split(' ', 1)
            if len(t) == 2:
                self.qtext[len(self.qtext)] = t[1].translate(_RESTORE).encode('latin-1').decode('utf-8').replace('_', ' ')
        self.reset()

    def reset(self):
        self.vars, self.regs, self.strs = {}, {}, {}
        self.tslots, self.fslots, self.qslots, self.party_fac, self.companions, self.templates = {}, {}, {}, {}, {}, {}
        self.day = 0; self.opened = []; self.closed = False; self.duration = None; self.screen = None
        self.next_ov = 0; self.overlays = {}; self.trigger = (0, 0); self.calls = []

    def g(self, name):
        return self.vars.get(self.var[name], 0)

    def s(self, name, v):
        self.vars[self.var[name]] = v

    def val(self, a, loc):
        tag = a >> TAG_SHIFT if a > 0 else 0; i = a & IDX_MASK if tag else a
        if tag == 17:
            return loc.get(i, 0)
        if tag == 1:
            return self.regs.get(i, 0)
        if tag == 2:
            return self.vars.get(i, 0)
        return i                  # 상수는 종류 표시를 뗀 번호(보석 주머니 시험 해석기와 같은 모형)

    def put(self, a, v, loc):
        tag = a >> TAG_SHIFT
        if tag == 17:
            loc[a & IDX_MASK] = v
        elif tag == 1:
            self.regs[a & IDX_MASK] = v
        elif tag == 2:
            self.vars[a & IDX_MASK] = v
        else:
            raise AssertionError(f'쓸 수 없는 대상 {a}')

    def ix(self, x):
        return x & IDX_MASK if x > 0 and x >> TAG_SHIFT else x

    def run(self, name, *args):
        self.calls.append(name)
        self.block(self.scripts[name], 0, len(self.scripts[name]), {}, list(args))

    def ops(self, ops, p1=0, p2=0):
        self.trigger = (p1, p2); self.block(ops, 0, len(ops), {}, [])

    def cond(self, ops):
        try:
            self.ops(ops); return True
        except Fail:
            return False

    def match(self, ops, i):
        depth, elses = 0, []
        for k in range(i + 1, len(ops)):
            n = REV[ops[k][0] & 0x3FFFFFFF]
            if n.startswith('try_'):
                depth += 1
            elif n == 'else_try_begin' and depth == 0:
                elses.append(k)
            elif n == 'end_try':
                if depth == 0:
                    return elses, k
                depth -= 1
        raise AssertionError('end_try 없음')

    def text(self, q):
        t = self.qtext[q & IDX_MASK] if (q >> TAG_SHIFT) == 22 else self.strs.get(q, '')
        t = re.sub(r'\{reg(\d+)\}', lambda m: str(self.regs.get(int(m.group(1)), 0)), t)
        return re.sub(r'\{s(\d+)\}', lambda m: self.strs.get(int(m.group(1)), ''), t)

    def block(self, ops, i, end, loc, args):
        while i < end:
            code, a = ops[i]
            neg = bool(code & 0x80000000); n = REV[code & 0x3FFFFFFF]
            v = lambda k: self.val(a[k], loc)  # noqa: E731
            if n == 'try_begin':
                elses, close = self.match(ops, i)
                b = [i] + elses + [close]
                for s, e in zip(b, b[1:]):
                    try:
                        self.block(ops, s + 1, e, loc, args); break
                    except Fail:
                        pass
                i = close + 1; continue
            if n == 'try_for_range':
                _, close = self.match(ops, i)
                for x in range(v(1), v(2)):
                    self.put(a[0], x, loc)
                    try:
                        self.block(ops, i + 1, close, loc, args)
                    except Fail:
                        pass
                i = close + 1; continue
            c = None
            if n in ('eq', 'ge', 'gt'):
                c = {'eq': v(0) == v(1), 'ge': v(0) >= v(1), 'gt': v(0) > v(1)}[n]
            elif n == 'is_between':
                c = v(1) <= v(0) < v(2)
            elif n == 'quest_slot_eq':
                c = self.qslots.get((self.ix(v(0)), v(1)), 0) == v(2)
            elif n == 'quest_slot_ge':
                c = self.qslots.get((self.ix(v(0)), v(1)), 0) >= v(2)
            elif n == 'faction_slot_eq':
                c = self.fslots.get((self.ix(v(0)), v(1)), 0) == v(2)
            elif n == 'key_clicked':
                c = False
            if c is not None:
                if c == neg:
                    raise Fail
                i += 1; continue
            assert not neg, n
            if n == 'store_script_param_1':
                self.put(a[0], args[0], loc)
            elif n == 'store_script_param':
                self.put(a[0], args[v(1) - 1], loc)
            elif n == 'assign':
                self.put(a[0], v(1), loc)
            elif n in ('val_add', 'val_sub', 'val_mul', 'val_div', 'val_min', 'val_max', 'val_mod'):
                self.put(a[0], ARITH[n[4:]](v(0), v(1)), loc)
            elif n == 'val_clamp':
                self.put(a[0], max(min(v(0), v(2) - 1), v(1)), loc)
            elif n in ('store_add', 'store_sub', 'store_mul', 'store_div', 'store_mod'):
                self.put(a[0], ARITH[n[6:]](v(1), v(2)), loc)
            elif n == 'troop_get_slot':
                self.put(a[0], self.tslots.get((self.ix(v(1)), v(2)), 0), loc)
            elif n == 'troop_set_slot':
                self.tslots[(self.ix(v(0)), v(1))] = v(2)
            elif n == 'faction_get_slot':
                self.put(a[0], self.fslots.get((self.ix(v(1)), v(2)), 0), loc)
            elif n == 'store_faction_of_troop':
                self.put(a[0], self.fac_of.get(self.ix(v(1)), 0), loc)
            elif n == 'store_faction_of_party':
                self.put(a[0], self.party_fac.get(self.ix(v(1)), 0), loc)
            elif n == 'party_get_num_companions':
                self.put(a[0], self.companions.get(self.ix(v(1)), 0), loc)
            elif n == 'store_num_parties_of_template':
                self.put(a[0], self.templates.get(self.ix(v(1)), 0), loc)
            elif n == 'store_current_day':
                self.put(a[0], self.day, loc)
            elif n == 'str_store_string':
                self.strs[v(0)] = self.text(a[1] if (a[1] >> TAG_SHIFT) == 22 else v(1))
            elif n == 'str_store_troop_name':
                self.strs[v(0)] = self.N['trp'][self.ix(v(1))]
            elif n == 'str_store_faction_name':
                self.strs[v(0)] = self.N['fac'][self.ix(v(1))]
            elif n == 'call_script':
                self.run(self.N['script'][self.ix(v(0))], *[v(k) for k in range(1, len(a))])
            elif n == 'start_presentation':
                self.opened.append(self.N['prsnt'][self.ix(v(0))])
            elif n == 'presentation_set_duration':
                self.closed = v(0) == 0; self.duration = v(0)
            elif n == 'change_screen_exchange_members':
                self.screen = ('exchange', v(0))
            elif n.startswith('create_'):
                # 문구는 결과 레지스터에 번호를 넣은 '뒤' 만든다고 본다(더 엄한 쪽): 문구 레지스터와 결과 레지스터가 겹치면 시험이 잡는다
                ov = self.next_ov; self.next_ov += 1; self.put(a[0], ov, loc)
                if n in ('create_text_overlay', 'create_game_button_overlay'):
                    self.overlays[ov] = [n, self.text(a[1]), None]
                else:
                    self.overlays[ov] = [n, None, None]
            elif n == 'overlay_set_val':
                self.overlays[v(0)][2] = v(1)
            elif n == 'overlay_set_text':
                self.overlays[v(0)][1] = self.strs.get(v(1), '')
            elif n in ('store_trigger_param_1', 'store_trigger_param_2'):
                self.put(a[0], self.trigger[int(n[-1]) - 1], loc)
            elif n in ('set_fixed_point_multiplier', 'position_set_x', 'position_set_y', 'overlay_set_position', 'overlay_set_size',
                       'set_background_mesh', 'store_encountered_party', 'check_quest_active'):
                pass
            else:
                raise AssertionError(f'해석기에 없는 연산 {n}')
            i += 1


# ---------------------------------------------------------------- 1. 항등
def blocks(d):
    out, seen = {}, {}
    for f, where, ops in pa.walk(d):
        k = (f, where); seen[k] = seen.get(k, 0) + 1
        out[(f, where, seen[k])] = ops
    return out


HOOKS = {('menus', 'menu_stronghold', 1), ('scripts', 'game_start', 1), ('scripts', 'wse_savegame_loaded', 1),
         ('presentations', 'prsnt_mod_options', 1), ('presentations', 'prsnt_mod_options', 3)}


def identity_tests(src, out):
    print('[1] 항등')
    for f in sorted(os.listdir(src)):
        if f.endswith('.txt') and f not in CHANGED:
            with open(os.path.join(src, f), 'rb') as a, open(os.path.join(out, f), 'rb') as b:
                check(a.read() == b.read(), f'{f}가 바뀌었다')
    A, B = blocks(src), blocks(out)
    missing = [k for k in A if k not in B]
    check(not missing, f'출력에 없는 원본 블록 {missing[:3]}')
    changed = [k for k in A if k in B and A[k] != B[k]]
    check(set(changed) == HOOKS, f'바뀐 원본 블록이 훅과 다르다: {sorted(set(changed) ^ HOOKS)[:6]}')
    for k in changed:
        if k == ('presentations', 'prsnt_mod_options', 3):     # 이벤트: 매개변수 2개 뒤에 분기 4개, 나머지는 원본 그대로
            check(B[k][:2] == A[k][:2] and B[k][6:] == A[k][2:] and len(B[k]) == len(A[k]) + 4, f'{k}: 원본 연산이 그대로 있지 않다')
        else:
            check(B[k][:len(A[k])] == A[k], f'{k}: 원본 연산이 앞에 그대로 있지 않다')
    new = sorted({(f, w) for f, w, _ in B if (f, w, 1) not in A})
    expect = {('scripts', n) for n in O.NEW_SCRIPTS} | {('presentations', p) for p in O.NEW_PRSNT} | \
             {('menus', 'menu_stronghold.mno_oso_hq'), ('menus', 'menu_stronghold.mno_oso_garrison')}
    check(set(new) == expect, f'새 블록이 예상과 다르다: {sorted(set(new) ^ expect)}')
    NA, NB = load_names(src), load_names(out)
    check(NB['var'][:len(NA['var'])] == NA['var'], '기존 변수 번호가 바뀌었다')
    check('pf_var_layout_v2' in NA['var'] and NB['var'].index('pf_var_layout_v2') == NA['var'].index('pf_var_layout_v2'),
          'FIX-4 표식 번호가 바뀌었다')
    check(NB['var'].index('oso_version') == O.BASE_DEFAULT, f'oso_version 번호 {NB["var"].index("oso_version")} != base')
    check(NB['trp'][:len(NA['trp'])] == NA['trp'] and NB['trp'][len(NA['trp']):] == O.STORES, '병종 목록이 끝에만 3개 늘지 않았다')
    TA, TB = read_lines(os.path.join(src, 'troops.txt')), read_lines(os.path.join(out, 'troops.txt'))
    check(TB[2:len(TA) - 1] == TA[2:len(TA) - 1], '기존 병종 레코드가 바뀌었다')
    MA = read_lines(os.path.join(src, 'menus.txt')); MB = read_lines(os.path.join(out, 'menus.txt'))
    i = next(k for k, x in enumerate(MA) if x.startswith('menu_stronghold ')); j = next(k for k, x in enumerate(MB) if x.startswith('menu_stronghold '))
    check(int(MB[j].split()[-1]) == int(MA[i].split()[-1]) + 2, '요새 메뉴 선택지 수가 2개 늘지 않았다')
    ids = lambda ln: [t for t in ln.split() if t.startswith('mno_')]  # noqa: E731
    a, b = ids(MA[i + 1]), ids(MB[j + 1])
    check([x for x in b if not x.startswith('mno_oso_')] == a, '기존 선택지 순서가 바뀌었다')
    check(b[b.index('mno_town_leave') - 2:b.index('mno_town_leave')] == ['mno_oso_hq', 'mno_oso_garrison'], '새 선택지가 떠나기 바로 앞이 아니다')
    return NA, NB


# ---------------------------------------------------------------- 3. 해석기
def world(vm, knight, rank=7, slot11=6, days=0, off=0, fac=None):
    vm.reset()
    T = vm.trp
    vm.tslots[(T['trp_player'], O.SLOT_ORDER)] = knight
    kf = vm.fac_of.get(knight & IDX_MASK if knight else 0, 0)
    vm.party_fac[vm.N['p'].index(O.SH)] = kf if fac is None else fac
    vm.fslots[(kf, O.SLOT_RANK)] = rank
    vm.qslots[(vm.N['qst'].index(O.GM_QUEST), 11)] = slot11
    vm.s(O.REBUILD_VAR, days); vm.s('oso_off', off)
    return kf


def vm_tests(out):
    print('[3] 해석기')
    vm = VM(out); T = vm.trp; trp = lambda n: T[n]  # noqa: E731
    # 3-1. 19개 기사단
    for kn, sg, src_k, src_s in ORDERS:
        kf = world(vm, trp(kn))
        vm.regs.update({21: 111, 22: 222, 23: 333})
        vm.run('oso_validate', 1)
        r = vm.regs
        check(r[0] == 0, f'{kn}: 사유 {r[0]}')
        check((r[1], r[2], r[3]) == (trp(kn), trp(sg), kf), f'{kn}: 기사·하사관·세력 {r[1]},{r[2]},{r[3]}')
        check((r[4], r[5]) == (trp(src_k), trp(src_s)), f'{kn}: 변환 원본 {vm.N["trp"][r[4] & IDX_MASK]},{vm.N["trp"][r[5] & IDX_MASK]}')
        check((r[21], r[22], r[23]) == (111, 222, 333), f'{kn}: reg21~23을 되돌리지 않았다')
        vm.regs[4] = vm.regs[5] = 77; vm.run('oso_validate', 0)
        check(vm.regs[0] == 0 and vm.regs[4] == 0 and vm.regs[5] == 0 and 'get_knighthood_order_info' not in vm.calls[-1:],
              f'{kn}: 모드 0 결과')
    check(len({o[2] for o in ORDERS}) < 19, '시험 표 확인(같은 기사 원본을 쓰는 기사단이 있음)')
    # 3-2. 실패 사유
    dk = trp('trp_dragon_knight')
    cases = [('꺼짐', dict(knight=dk, off=1), 1), ('기사단장 아님(점령만)', dict(knight=dk, slot11=5), 2),
             ('CKO', dict(knight=trp('trp_player_knight')), 3), ('소속 없음', dict(knight=0), 3),
             ('소규모 기사단', dict(knight=trp('trp_custom_knight_1')), 3), ('세력 불일치', dict(knight=dk, fac=1), 4),
             ('계급 6', dict(knight=dk, rank=6), 5), ('재건 중', dict(knight=dk, days=30), 6),
             ('꺼짐이 재건보다 먼저', dict(knight=dk, days=30, off=1), 1)]
    for name, kw, want in cases:
        world(vm, **kw); vm.run('oso_validate', 1)
        check(vm.regs[0] == want, f'{name}: 사유 {vm.regs[0]} != {want}')
        if want == 6:
            check(vm.regs[1] == dk and vm.regs[4] == trp('trp_rav_knight'), '재건 중에도 병종 정보는 준다')
        elif want:
            check(vm.regs[1] == 0 and vm.regs[4] == 0, f'{name}: 실패인데 병종 정보가 있다')
    # 3-3. 요새 메뉴
    M = {w: ops for f, w, ops in pa.walk(out) if f == 'menus' and w.startswith('menu_stronghold')}
    hq_c = next(ops for f, w, ops in pa.walk(out) if w == 'menu_stronghold.mno_oso_hq')
    gs = [ops for f, w, ops in pa.walk(out) if w == 'menu_stronghold.mno_oso_garrison']
    g_c, g_s = gs[0], gs[1]
    head = M['menu_stronghold']
    sh = vm.N['p'].index(O.SH)
    for name, kw, hq_vis, g_vis in [('사용 가능', dict(knight=dk), True, True), ('재건 중', dict(knight=dk, days=12), False, True),
                                    ('꺼짐', dict(knight=dk, off=1), False, False), ('CKO', dict(knight=trp('trp_player_knight')), False, False),
                                    ('점령만', dict(knight=dk, slot11=5), False, False)]:
        world(vm, **kw); vm.companions[sh] = 330
        check(vm.cond(hq_c) == hq_vis, f'메뉴 {name}: 본부 선택지 표시 {not hq_vis}')
        world(vm, **kw); vm.companions[sh] = 330
        vis = vm.cond(g_c)
        check(vis == g_vis, f'메뉴 {name}: 주둔군 선택지 표시 {vis}')
        if vis:
            vm.s('oso_version', 1); vm.s('oso_lv_barracks', 1)
            vm.cond(g_c); check((vm.regs[1], vm.regs[2]) == (330, 400), f'메뉴 {name}: 주둔군 문구 {vm.regs[1]}/{vm.regs[2]}')
            check('(330/400)' in vm.text(tagged('qstr', vm.N['qstr'].index('qstr_oso_opt_garrison'))), '주둔군 선택지 문구')
        world(vm, **kw); vm.strs[4] = '원래 설명'; vm.s(O.REBUILD_VAR, kw.get('days', 0))
        vm.ops(head)
        if name == '재건 중':
            check(vm.strs[4].startswith('원래 설명') is False and '12일' in vm.strs[4], f'재건 문구: {vm.strs[4][:60]}')
        else:
            check('남았습니다' not in vm.strs.get(4, ''), f'메뉴 {name}: 재건 문구가 붙었다')
    vm.ops(g_s)
    check(vm.screen == ('exchange', 1) and vm.tslots.get((T[O.EXCHANGE_FLAG[0]], O.EXCHANGE_FLAG[1])) == O.EXCHANGE_FLAG[2],
          '주둔군 관리 결과(교환 화면·확장 표식)')
    # 3-4. 초기화·병영 한도
    vm.reset(); vm.day = 123; vm.s('oso_off', 1); vm.run('oso_init')
    check([vm.g(f'oso_lv_{f}') for f in O.FACILITIES] == [1, 0, 0, 0, 0, 0, 0] and vm.g('oso_version') == 1 and vm.g('oso_last_day') == 123,
          '초기화 기본값')
    check(vm.g('oso_off') == 1, '초기화가 oso_off를 바꿨다')
    vm.s('oso_funds', 5000); vm.s('oso_lv_barracks', 3); vm.day = 200; vm.run('oso_init')
    check(vm.g('oso_funds') == 5000 and vm.g('oso_lv_barracks') == 3 and vm.g('oso_last_day') == 123, '초기화가 두 번 돌았다')
    for lv, want in [(0, 400), (1, 400), (2, 600), (3, 800), (4, 1000), (5, 1500), (9, 1500)]:
        vm.s('oso_lv_barracks', lv); vm.run('oso_garrison_limit')
        check(vm.regs[0] == want, f'병영 {lv}등급 한도 {vm.regs[0]} != {want}')
    # 3-5. 본부 화면
    P = {}
    for f, w, ops in pa.walk(out):
        if f == 'presentations' and w in (O.HQ, O.SETTINGS, O.HOOK_PRSNT):
            P.setdefault(w, []).append(ops)
    kf = world(vm, trp('trp_lion_knight')); vm.s('oso_version', 1); vm.s('oso_lv_barracks', 2); vm.s('oso_funds', 12345)
    vm.companions[sh] = 410; vm.templates[vm.N['pt'].index('pt_stronghold_patrol')] = 2
    vm.ops(P[O.HQ][0])
    texts = [o[1] for o in vm.overlays.values() if o[0] == 'create_text_overlay']
    buttons = [o[1] for o in vm.overlays.values() if o[0] == 'create_game_button_overlay']
    check(vm.duration == 999999, '본부 화면 지속 시간')
    want = [f'{vm.N["fac"][kf]} 기사단장', '기사단 자금 12345 데나르', '주둔군 410/600명', '기사 trp_lion_knight, 하사관 trp_lion_squire',
            '변환 원본: 기사 <- trp_sarleon_knight, 하사관 <- trp_sarleon_manatarms', '순찰대 2/3개', '시설 상태: 정상']
    for w in want:
        check(w in texts, f'본부 문구 없음: {w}')
    check(buttons == [v for _, v in O.FEATURES] + ['요새 메뉴로'], f'본부 버튼 {buttons}')
    ov = lambda slot: vm.tslots[(T[O.STORE], O.UI_SLOT + slot)]  # noqa: E731
    vm.ops(P[O.HQ][2], ov(4))
    check(vm.overlays[ov(20)][1] == '시설: 준비 중인 기능입니다(다음 단계에서 열림).', f'준비 중 문구 {vm.overlays[ov(20)][1]}')
    check(not vm.closed, '기능 버튼이 화면을 닫았다')
    vm.ops(P[O.HQ][2], ov(10)); check(vm.overlays[ov(20)][1].startswith('보고서:'), '마지막 버튼 문구')
    vm.ops(P[O.HQ][2], ov(21)); check(vm.closed, '요새 메뉴로 버튼이 닫지 않았다')
    vm.s('oso_suspended', 1); vm.overlays.clear(); vm.ops(P[O.HQ][0])
    check('시설 상태: 유지비 부족으로 효과 정지' in [o[1] for o in vm.overlays.values()], '정지 상태 문구')
    # 3-6. 설정 화면
    for off in (0, 1):
        vm.reset(); vm.s('oso_off', off); vm.ops(P[O.SETTINGS][0])
        check(vm.overlays[ov(30)][2] == 1 - off, f'체크박스 값(oso_off {off})')
    vm.ops(P[O.SETTINGS][2], ov(30), 0); check(vm.g('oso_off') == 1, '체크 해제 -> 꺼짐')
    vm.ops(P[O.SETTINGS][2], ov(30), 1); check(vm.g('oso_off') == 0, '체크 -> 켬')
    vm.ops(P[O.SETTINGS][2], ov(31)); check(vm.opened[-1:] == [O.HOOK_PRSNT], '완료 -> 모드 옵션')
    # 3-7. 모드 옵션 버튼
    load, ev = P[O.HOOK_PRSNT][0], P[O.HOOK_PRSNT][2]
    vm.reset(); vm.next_ov = 50; vm.ops(load[-4:])
    check(vm.g('oso_ui_open') == 50 and vm.overlays[50][1] == '기사단 요새', '모드 옵션 버튼')
    vm.ops(ev[:6], 50); check(vm.opened == [O.SETTINGS], '모드 옵션 버튼 -> 설정 화면')


# ---------------------------------------------------------------- 4. 오류 경우
def error_tests(src, cfg):
    print('[4] 오류 경우')
    tmp = tempfile.mkdtemp(prefix='oso_err_')
    try:
        def refuses(name, fn):
            try:
                fn(); check(False, f'{name}: 중단하지 않았다')
            except PortError:
                pass
        out1 = os.path.join(tmp, 'o1'); O.build(src, out1, cfg)
        refuses('이중 적용', lambda: O.build(out1, os.path.join(tmp, 'o2'), cfg))
        refuses('Modules 출력', lambda: O.build(src, os.path.join(tmp, 'Modules', 'x'), cfg))
        refuses('입력 안 출력', lambda: O.build(src, os.path.join(src, 'oso_out'), cfg))
        refuses('base 초과', lambda: O.build(src, os.path.join(tmp, 'o3'), cfg, dict(base=100, vars=[])))
        refuses('배치 순서', lambda: O.build(src, os.path.join(tmp, 'o4'), cfg, dict(base=O.BASE_DEFAULT, vars=['oso_off'])))
        bad = copy.deepcopy(cfg); bad['facilities']['barracks']['limit']['3'] = 100
        refuses('병영 한도 감소', lambda: O.build(src, os.path.join(tmp, 'o5'), bad))
        # 요새 메뉴 선택지 수가 달라진 입력
        alt = os.path.join(tmp, 'alt'); os.makedirs(alt)
        for f in os.listdir(src):
            if f.endswith('.txt'):
                shutil.copyfile(os.path.join(src, f), os.path.join(alt, f))
        ML = read_lines(os.path.join(alt, 'menus.txt'))
        k = next(i for i, x in enumerate(ML) if x.startswith('menu_stronghold '))
        n = ML[k].split()[-1]; ML[k] = ML[k][:ML[k].rfind(n)] + str(int(n) - 1)
        opts = ML[k + 1].split(); cut = opts.index('mno_join_tournament_order')
        _, q = parse_block(opts, cut + 1); _, q = parse_block(opts, q + 1)
        ML[k + 1] = ' ' + ' '.join(opts[:cut] + opts[q + 1:]) + ' '
        from wbfmt import write_lines
        write_lines(os.path.join(alt, 'menus.txt'), ML)
        refuses('요새 메뉴 선택지 수 변화', lambda: O.build(alt, os.path.join(tmp, 'o6'), cfg))
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def main():
    src = os.path.abspath(SRC)
    with open(O.DEF_CONFIG, encoding='utf-8') as f:
        cfg = json.load(f)
    tmp = tempfile.mkdtemp(prefix='oso_test_')
    try:
        out = os.path.join(tmp, 'out')
        log = O.build(src, out, cfg)
        print(f'  생성: 변수 base {log["vars"]["base"]} + {len(log["vars"]["order"])}, 병종 {log["troops"]}')
        identity_tests(src, out)
        print('[2] validate.py')
        r = subprocess.run([sys.executable, '-I', '-X', 'utf8', os.path.join(HERE, 'validate.py'), out], capture_output=True, text=True,
                           encoding='utf-8')
        check('오류 0건' in r.stdout, 'validate.py 오류: ' + r.stdout[-400:])
        vm_tests(out)
        error_tests(src, cfg)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    print('결과:', '통과' if not fails else f'실패 {len(fails)}건')
    sys.exit(1 if fails else 0)


if __name__ == '__main__':
    main()
