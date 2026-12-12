"""쿠알리스 보석 주머니 생성기(qualis_stack.py) 시험(docs/qualis-stack-design.md W3).

실행: py -I -X utf8 tools/wbmerge/test_qualis_stack.py <입력 모듈(체인 출력의 base14 = 14단계 뒤, 보석 주머니 전 상태)>

1. 항등: 바뀌는 txt 외에는 바이트 동일. 원본의 모든 연산 블록을 출력과 짝지어, 달라진 연산이 허용한 치환
   (보석 연산 → cf_qgp_has·qgp_take·qgp_give, 대화의 변수 아이템 → cf_qgp_has_item·qgp_remove_item)과
   정해진 훅(정리·초기화·패배·정보창)뿐인지 확인한다. FIX-4 표식 변수 번호 불변, 새 변수는 base 뒤.
2. validate.py 오류 0.
3. 생성된 스크립트를 작은 해석기(인벤토리 칸 모형)로 실행:
   개수·보유 확인, 주기(주머니 1칸 유지), 빼기(주머니 먼저 → 꺼낸 낱개), 모자라면 무변경, 정리(흡수·꺼낸 몫 제외·
   꺼낸 것을 팔면 kept 감소·주머니 0개면 주머니 없음·여러 개면 1개), 꺼내기(빈 칸만큼), 초기화(한 번만),
   변수 아이템 감싸기, 패배 손실(개당 20%, 약탈 기록), 정보창 문구, 실제 마법 무기 교환 대화, 꺼내기 메뉴 조건,
   꺼내기 화면(개수 상자·꺼내기·취소·빈 칸 없음), 새 스크립트가 reg1·reg2를 바꾸지 않음.
4. 이중 적용·변수 base 초과·배치 순서 불일치·입력 안 출력이면 중단.
"""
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
import qualis_stack as Q  # noqa: E402
import phase0_audit as pa  # noqa: E402
from port_items import PortError, OPC  # noqa: E402
from wbfmt import read_lines, load_names, parse_block, TAG_SHIFT, IDX_MASK, _RESTORE  # noqa: E402

ARGS = [a for a in sys.argv[1:] if not a.startswith('--')]
# 입력: 14단계 뒤(보석 주머니 전) 상태(체인 출력의 base14). 설치본에는 이미 주머니가 들어가 있어 입력으로 쓸 수 없다.
SRC = ARGS[0] if ARGS else None
CHANGED = {'conversation.txt', 'item_kinds1.txt', 'menus.txt', 'presentations.txt', 'quick_strings.txt', 'scripts.txt',
           'simple_triggers.txt', 'variables.txt'}
REV = {v: k for k, v in OPC.items()}
CAP = 40                     # 인벤토리 칸(10번부터). 0~9는 장비 칸
fails = []


def check(ok, msg):
    if not ok:
        fails.append(msg); print('  실패:', msg)


class Fail(Exception):
    pass


ARITH = dict(add=lambda x, y: x + y, sub=lambda x, y: x - y, mul=lambda x, y: x * y, div=lambda x, y: int(x / y),
             mod=lambda x, y: x % y, min=min, max=max)


class VM:
    """생성된 txt의 연산을 실행한다(쓰는 연산만). 인벤토리는 병종마다 칸 배열(0~9 장비, 10~ 인벤토리)."""
    def __init__(self, d):
        self.N = load_names(d)
        L = read_lines(os.path.join(d, 'scripts.txt')); self.scripts = {}
        for k in range(2, len(L) - 1):
            t = L[k].split()
            if len(t) == 2 and t[1] == '-1':
                self.scripts[t[0]] = parse_block(L[k + 1].split(), 0)[0]
        self.var = {n: i for i, n in enumerate(self.N['var'])}
        self.itm = {n: i for i, n in enumerate(self.N['itm'])}
        self.P = self.N['trp'].index('trp_player')
        self.vars, self.regs, self.inv, self.pslots = {}, {}, {}, {}
        self.msgs = []; self.rolls = []; self.result = None; self.opened = []; self.closed = False; self.duration = None
        self.next_ov = 0; self.overlays = {}; self.trigger = (0, 0)
        self.preg, self.pos, self.sizes, self.made = {}, {}, {}, {}      # 배치 시험(DSN-26): 자리 레지스터, 겹침별 자리·크기·만든 연산
        self.qtext = {}
        for ln in read_lines(os.path.join(d, 'quick_strings.txt'))[1:]:
            t = ln.split(' ', 1)
            if len(t) == 2:
                self.qtext[len(self.qtext)] = t[1].translate(_RESTORE).encode('latin-1').decode('utf-8').replace('_', ' ')

    # ---- 상태 도우미
    def slots(self, troop):
        return self.inv.setdefault(troop, [None] * (10 + CAP))

    def put_items(self, item, n, troop=None):
        s = self.slots(self.P if troop is None else troop)
        for _ in range(n):
            s[s.index(None, 10)] = item

    def count(self, item, troop=None):
        return self.slots(self.P if troop is None else troop).count(item)

    def free(self, troop=None):
        return self.slots(self.P if troop is None else troop)[10:].count(None)

    def g(self, name):
        return self.vars.get(self.var[name], 0)

    def s(self, name, v):
        self.vars[self.var[name]] = v

    # ---- 실행
    def val(self, a, loc):
        tag = a >> TAG_SHIFT if a > 0 else 0; i = a & IDX_MASK if tag else a
        if tag == 17:
            return loc.get(i, 0)
        if tag == 1:
            return self.regs.get(i, 0)
        if tag == 2:
            return self.vars.get(i, 0)
        return i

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

    def run(self, name, *args):
        self.block(self.scripts[name], 0, len(self.scripts[name]), {}, list(args))

    def ops(self, ops, p1=0, p2=0):
        self.trigger = (p1, p2); self.block(ops, 0, len(ops), {}, [])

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

    def text(self, a):
        t = self.qtext[a & IDX_MASK]
        return re.sub(r'\{reg(\d+)\}', lambda m: str(self.regs.get(int(m.group(1)), 0)), t)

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
            cond = None
            if n in ('eq', 'ge', 'gt'):
                cond = {'eq': v(0) == v(1), 'ge': v(0) >= v(1), 'gt': v(0) > v(1)}[n]
            elif n == 'player_has_item':
                cond = self.count(v(0)) > 0
            elif n == 'key_clicked':
                cond = False
            elif n == 'call_script' and self.N['script'][v(0)].startswith('cf_'):
                try:
                    self.run(self.N['script'][v(0)], *[v(k) for k in range(1, len(a))]); cond = True
                except Fail:
                    cond = False
            if cond is not None:
                if cond == neg:
                    raise Fail
                i += 1; continue
            assert not neg, n
            if n == 'store_script_param_1':
                self.put(a[0], args[0], loc)
            elif n == 'store_script_param_2':
                self.put(a[0], args[1], loc)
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
            elif n == 'store_random_in_range':
                r = self.rolls.pop(0); assert v(1) <= r < v(2); self.put(a[0], r, loc)
            elif n == 'store_item_kind_count':
                self.put(a[0], self.count(v(1), v(2) if len(a) > 2 else self.P), loc)
            elif n == 'store_free_inventory_capacity':
                self.put(a[0], self.free(v(1)), loc)
            elif n == 'troop_add_item':
                s = self.slots(v(0))
                if None in s[10:]:
                    s[s.index(None, 10)] = v(1)
            elif n == 'troop_remove_item':
                s = self.slots(v(0))
                if v(1) in s:
                    s[s.index(v(1))] = None
            elif n == 'troop_add_items':
                for _ in range(v(2)):
                    s = self.slots(v(0))
                    if None in s[10:]:
                        s[s.index(None, 10)] = v(1)
            elif n == 'troop_remove_items':
                for _ in range(v(2)):
                    s = self.slots(v(0))
                    if v(1) in s:
                        s[s.index(v(1))] = None
            elif n == 'party_get_slot':
                self.put(a[0], self.pslots.get((v(1), v(2)), 0), loc)
            elif n == 'party_set_slot':
                self.pslots[(v(0), v(1))] = v(2)
            elif n == 'display_message':
                self.msgs.append(self.text(a[0]))
            elif n == 'set_result_string':
                self.result = self.text(a[0])
            elif n in ('position_set_x', 'position_set_y'):
                self.preg.setdefault(a[0], [0, 0])[n[-1] == 'y'] = v(1)
            elif n == 'overlay_set_position':
                self.pos[v(0)] = tuple(self.preg[a[1]])
            elif n == 'overlay_set_size':
                self.sizes[v(0)] = tuple(self.preg[a[1]])
            elif n in ('set_trigger_result', 'set_fixed_point_multiplier', 'overlay_set_color', 'overlay_set_alpha'):
                pass
            elif n == 'call_script':
                self.run(self.N['script'][v(0)], *[v(k) for k in range(1, len(a))])
            elif n == 'start_presentation':
                self.opened.append(self.N['prsnt'][v(0)])
            elif n == 'presentation_set_duration':
                self.closed = v(0) == 0; self.duration = v(0)
            elif n.startswith('create_'):
                ov = self.next_ov; self.next_ov += 1
                self.made[ov] = (n, a[1] & 0xFFFFFFFF if len(a) > 1 else 0, a[2] if len(a) > 2 else 0)
                self.overlays[ov] = [n, self.text(a[1]) if n in ('create_text_overlay', 'create_game_button_overlay') else
                                     (v(1), v(2)) if n == 'create_number_box_overlay' else None, None]
                self.put(a[0], ov, loc)      # 글자는 겹침 번호를 레지스터에 넣기 전에 푼다(엔진과 같은 순서: reg1에 넣어 둔 개수가 문구에 나온다)
            elif n == 'overlay_set_val':
                self.overlays[v(0)][2] = v(1)
            elif n in ('store_trigger_param_1', 'store_trigger_param_2'):
                self.put(a[0], self.trigger[int(n[-1]) - 1], loc)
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


def identity_tests(src, out):
    print('[1] 항등')
    for f in os.listdir(src):
        if f.endswith('.txt') and f not in CHANGED:
            with open(os.path.join(src, f), 'rb') as a, open(os.path.join(out, f), 'rb') as b:
                check(a.read() == b.read(), f'{f}: 바뀌면 안 되는 파일이 바뀜')
    NS, NO = load_names(src), load_names(out)
    check(NO['itm'][:len(NS['itm'])] == NS['itm'] and NO['itm'][len(NS['itm']):] == [Q.POUCH], '아이템: 끝에 주머니 하나만')
    check(NO['var'][:len(NS['var'])] == NS['var'], '변수: 기존 번호 불변')
    check(NO['var'].index('pf_var_layout_v2') == NS['var'].index('pf_var_layout_v2'), 'FIX-4 표식 번호 불변')
    check(NO['var'].index(Q.VARS[0]) == Q.BASE_DEFAULT and NO['var'][-len(Q.VARS):] == Q.VARS, f'새 변수가 base {Q.BASE_DEFAULT}부터')
    check(NO['script'][:len(NS['script'])] == NS['script'] and NO['script'][len(NS['script']):] == Q.NEW_SCRIPTS, '스크립트: 끝에 새 것만')
    check(NO['prsnt'][:len(NS['prsnt'])] == NS['prsnt'] and NO['prsnt'][len(NS['prsnt']):] == [Q.PRSNT], '화면: 끝에 하나만')
    check(NO['qstr'][:len(NS['qstr'])] == NS['qstr'], '빠른 문자열: 기존 불변')
    gem = (4 << 56) | NS['itm'].index(Q.GEM); player = (5 << 56) | NS['trp'].index('trp_player')
    sid = {n: (13 << 56) | NO['script'].index(n) for n in NO['script'][len(NS['script']):]}
    call = OPC['call_script']; base = lambda c: c & 0x3FFFFFFF  # noqa: E731
    flags = lambda c: c & 0xC0000000  # noqa: E731
    var_tag = lambda x: (x >> 56) in (1, 2, 17)  # noqa: E731

    def allowed(o, n, f):
        oc, oa = o; nc, na = n
        if base(nc) != call or flags(nc) != flags(oc):
            return False
        on = REV[base(oc)]
        if on == 'player_has_item' and oa == [gem]:
            return na == [sid['cf_qgp_has'], 1]
        if on == 'player_has_item' and f == 'conversation' and len(oa) == 1 and var_tag(oa[0]):
            return na == [sid['cf_qgp_has_item'], oa[0]]
        if on == 'troop_remove_item' and oa[:2] == [player, gem]:
            return na == [sid['qgp_take'], 1]
        if on == 'troop_remove_item' and f == 'conversation' and len(oa) == 2 and oa[0] == player and var_tag(oa[1]):
            return na == [sid['qgp_remove_item'], oa[1]]
        if on == 'troop_remove_items' and oa[:2] == [player, gem]:
            return na == [sid['qgp_take'], oa[2]]
        if on == 'troop_add_item' and oa[:2] == [player, gem]:
            return na == [sid['qgp_give'], 1]
        if on == 'troop_add_items' and oa[:2] == [player, gem]:
            return na == [sid['qgp_give'], oa[2]]
        return False

    BS, BO = blocks(src), blocks(out)
    sync = [call, [sid['qgp_sync']]]
    hooks = {('scripts', 'game_get_item_extra_text'): 'pre9', ('scripts', Q.LOOT_SCRIPT): 'loot',
             ('scripts', 'game_start'): 'init', ('scripts', 'wse_savegame_loaded'): 'init',
             ('simple_triggers', f'simple_triggers#{Q.TICK_TRIGGER}'): 'sync'}
    hooks.update({('menus', m): 'sync' for m in Q.SYNC_MENUS})
    # 최종 검수 QGP-C03: 요새 메뉴 머리에도 정리 호출
    check('menu_stronghold' in Q.SYNC_MENUS and BO.get(('menus', 'menu_stronghold', 1), [None])[0] == sync, 'QGP-C03: 요새 메뉴(menu_stronghold) 머리에 보석 정리 호출 없음')
    n_rep = n_hook = 0
    for key, ops in BS.items():
        f, where, occ = key
        new = BO.get(key)
        if new is None:
            check(False, f'{key}: 출력에 블록 없음'); continue
        h = hooks.get((f, where)) if occ == 1 else None
        if h == 'sync':
            check(new[0] == sync, f'{key}: 맨 앞 정리 호출 없음'); new = new[1:]; n_hook += 1
        elif h == 'init':
            check(new[-1] == [call, [sid['qgp_init']]], f'{key}: 끝 초기화 호출 없음'); new = new[:-1]; n_hook += 1
        elif h == 'pre9':
            check(REV[base(new[3][0])] == 'eq' and new[3][1][1] == (4 << 56) | NO['itm'].index(Q.POUCH), f'{key}: 정보창 분기'); new = new[9:]; n_hook += 1
        elif h == 'loot':
            check(new[1][0] == call and new[1][1][0] == sid['qgp_loot_pouch'] and new[-1] == sync, f'{key}: 패배 훅')
            new = new[:1] + new[2:-1]; n_hook += 1
        if len(new) != len(ops):
            check(False, f'{key}: 연산 수 {len(ops)} → {len(new)}'); continue
        for o, n in zip(ops, new):
            if o != n:
                if allowed(o, n, f):
                    n_rep += 1
                else:
                    check(False, f'{key}: 허용 밖 변경 {REV[base(o[0])]} → {REV[base(n[0])]}')
    extra = [k for k in BO if k not in BS]
    want_extra = {('scripts', n) for n in Q.NEW_SCRIPTS} | {('presentations', Q.PRSNT)} | \
                 {('menus', f'{Q.CAMP_ACTION}.mno_qgp_take_out'), ('menus', f'{Q.TOWN}.mno_qgp_take_out_town')}
    check({(f, w) for f, w, _ in extra} == want_extra, f'새 블록 위치: {sorted({(f, w) for f, w, _ in extra} ^ want_extra)}')
    check(n_rep == 245, f'치환 수 {n_rep}(245여야 함: 직접 237 + 대화 변수 아이템 8)')
    check(n_hook == len(Q.SYNC_MENUS) + 1 + 2 + 1 + 1, f'훅 수 {n_hook}')
    print(f'  블록 {len(BS)}개 대조, 치환 {n_rep}, 훅 {n_hook}, 새 블록 {len(extra)}')


# ---------------------------------------------------------------- 3. 스크립트
def fresh(out, pouch=0, loose=0, kept=0, filler=0):
    vm = VM(out)
    vm.s('qgp_version', 1); vm.s('qgp_pouch', pouch); vm.s('qgp_kept', kept)
    gem = vm.itm[Q.GEM]
    vm.put_items(vm.itm['itm_bread'], filler)
    vm.put_items(gem, loose)
    if pouch:
        vm.put_items(vm.itm[Q.POUCH], 1)
    vm.regs.update({1: 111, 2: 222})
    return vm, gem, vm.itm[Q.POUCH]


def regs_kept(vm, what):
    check(vm.regs.get(1) == 111 and vm.regs.get(2) == 222, f'{what}: reg1·reg2가 바뀜 {vm.regs.get(1)}, {vm.regs.get(2)}')


def script_tests(out):
    print('[3] 스크립트 실행')
    # 개수·보유 확인
    vm, gem, pouch = fresh(out, pouch=3, loose=2, kept=2)
    for n, ok in ((5, True), (6, False)):
        try:
            vm.run('cf_qgp_has', n); got = True
        except Fail:
            got = False
        check(got == ok, f'cf_qgp_has {n}: {got}')
    vm.run('qgp_count'); check(vm.regs[0] == 5, f'qgp_count {vm.regs[0]}')
    # 주기
    vm, gem, pouch = fresh(out, pouch=0)
    vm.run('qgp_give', 4)
    check(vm.g('qgp_pouch') == 4 and vm.count(pouch) == 1 and vm.count(gem) == 0, f'주기: 주머니 {vm.g("qgp_pouch")}, 주머니 칸 {vm.count(pouch)}')
    check(any('4개를 얻었' in m for m in vm.msgs), f'주기 메시지 {vm.msgs}'); regs_kept(vm, '주기')
    # 빼기: 주머니 먼저, 모자라면 꺼낸 낱개
    vm, gem, pouch = fresh(out, pouch=3, loose=2, kept=2)
    vm.run('qgp_take', 4)
    check((vm.g('qgp_pouch'), vm.count(gem), vm.g('qgp_kept'), vm.count(pouch)) == (0, 1, 1, 0),
          f'빼기 4: 주머니 {vm.g("qgp_pouch")}, 낱개 {vm.count(gem)}, kept {vm.g("qgp_kept")}, 주머니 칸 {vm.count(pouch)}')
    regs_kept(vm, '빼기')
    vm, gem, pouch = fresh(out, pouch=3, loose=2, kept=2)
    vm.run('qgp_take', 2)
    check((vm.g('qgp_pouch'), vm.count(gem), vm.g('qgp_kept')) == (1, 2, 2), '빼기 2: 주머니에서만')
    vm, gem, pouch = fresh(out, pouch=3, loose=2, kept=2)
    vm.run('qgp_take', 6)
    check((vm.g('qgp_pouch'), vm.count(gem), vm.g('qgp_kept')) == (3, 2, 2), '빼기 6(모자람): 무변경')
    # 수정 지시서 5 QGP-C02: 아직 흡수되지 않은 낱개가 있을 때 빼면 그 낱개(주머니로 모은 것)부터 줄고 꺼내 둔 몫은 남는다
    vm, gem, pouch = fresh(out, pouch=0, loose=5, kept=2)
    vm.run('qgp_take', 3)
    check((vm.g('qgp_pouch'), vm.count(gem), vm.g('qgp_kept')) == (0, 2, 2), f'QGP-C02: 주머니 0, 꺼낸 몫 2, 낱개 5에서 3개: 주머니 {vm.g("qgp_pouch")}, 낱개 {vm.count(gem)}, 꺼낸 몫 {vm.g("qgp_kept")}(기대 0, 2, 2)')
    regs_kept(vm, 'QGP-C02 빼기')
    vm, gem, pouch = fresh(out, pouch=0, loose=5, kept=2)
    vm.run('qgp_take', 4)
    check((vm.g('qgp_pouch'), vm.count(gem), vm.g('qgp_kept')) == (0, 1, 1), 'QGP-C02: 4개를 빼면 모은 3개 다음에 꺼내 둔 몫에서 1개')
    vm, gem, pouch = fresh(out, pouch=1, loose=4, kept=1)
    vm.run('qgp_take', 2)
    check((vm.g('qgp_pouch'), vm.count(gem), vm.g('qgp_kept'), vm.count(pouch)) == (2, 1, 1, 1), 'QGP-C02: 주머니 1 + 흡수 3에서 2개')
    vm, gem, pouch = fresh(out, pouch=0, loose=5, kept=2)
    vm.run('qgp_take', 6)
    check(vm.g('qgp_pouch') + vm.count(gem) == 5 and vm.g('qgp_kept') == 2, 'QGP-C02: 모자라면 개수는 그대로(낱개는 주머니로 모일 뿐)')
    # 정리: 흡수, 꺼낸 몫 제외, 꺼낸 것 판매 뒤 kept 감소, 주머니 칸 1개로
    vm, gem, pouch = fresh(out, pouch=1, loose=5, kept=2)
    vm.run('qgp_sync')
    check((vm.g('qgp_pouch'), vm.count(gem), vm.g('qgp_kept'), vm.count(pouch)) == (4, 2, 2, 1), '정리: 3개 흡수, 꺼낸 2개 남김')
    check(any('3개를 주머니에' in m for m in vm.msgs), f'흡수 메시지 {vm.msgs}'); regs_kept(vm, '정리')
    vm, gem, pouch = fresh(out, pouch=1, loose=1, kept=3)
    vm.run('qgp_sync'); check((vm.g('qgp_kept'), vm.g('qgp_pouch')) == (1, 1), '정리: 꺼낸 보석을 팔면 kept 감소')
    vm, gem, pouch = fresh(out, pouch=2)
    vm.put_items(pouch, 2); vm.run('qgp_sync'); check(vm.count(pouch) == 1, f'정리: 주머니 칸 3 → {vm.count(pouch)}')
    vm, gem, pouch = fresh(out, pouch=0)
    vm.put_items(pouch, 1); vm.run('qgp_sync'); check(vm.count(pouch) == 0, '정리: 0개면 주머니 없음')
    vm, gem, pouch = fresh(out, pouch=5)
    vm.slots(vm.P)[vm.slots(vm.P).index(pouch)] = None; vm.run('qgp_sync')
    check(vm.count(pouch) == 1 and vm.g('qgp_pouch') == 5, '정리: 주머니를 팔거나 버려도 다시 생기고 개수 그대로')
    # 꺼내기
    vm, gem, pouch = fresh(out, pouch=10, filler=CAP - 4)       # 빈 칸 3(주머니 1칸 사용)
    vm.run('qgp_take_out', 5)
    check((vm.count(gem), vm.g('qgp_pouch'), vm.g('qgp_kept')) == (3, 7, 3), f'꺼내기 5(빈 칸 3): 낱개 {vm.count(gem)}, 주머니 {vm.g("qgp_pouch")}')
    check(any('3개를 꺼냈' in m for m in vm.msgs), f'꺼내기 메시지 {vm.msgs}'); regs_kept(vm, '꺼내기')
    vm.run('qgp_sync'); check(vm.count(gem) == 3 and vm.g('qgp_pouch') == 7, '꺼낸 보석은 정리 때 다시 넣지 않음')
    vm, gem, pouch = fresh(out, pouch=10, filler=CAP - 1)
    vm.run('qgp_take_out', 5); check(vm.count(gem) == 0 and vm.g('qgp_pouch') == 10, '꺼내기: 빈 칸 없으면 0개')
    # 초기화
    vm, gem, pouch = fresh(out, loose=3); vm.s('qgp_version', 0); vm.s('qgp_pouch', 99)
    vm.run('qgp_init'); check((vm.g('qgp_version'), vm.g('qgp_pouch'), vm.count(gem)) == (1, 3, 0), '초기화: 기존 세이브 낱개 흡수')
    vm.s('qgp_pouch', 7); vm.run('qgp_init'); check(vm.g('qgp_pouch') == 7, '초기화: 두 번째는 값 유지')
    # 변수 아이템 감싸기
    vm, gem, pouch = fresh(out, pouch=1)
    gold = vm.itm['itm_gold']
    for item, ok in ((gem, True), (gold, False)):
        try:
            vm.run('cf_qgp_has_item', item); got = True
        except Fail:
            got = False
        check(got == ok, f'cf_qgp_has_item {vm.N["itm"][item]}: {got}')
    vm.put_items(gold, 1); vm.run('qgp_remove_item', gold); check(vm.count(gold) == 0, '감싸기: 다른 아이템은 원래대로 제거')
    vm.run('qgp_remove_item', gem); check(vm.g('qgp_pouch') == 0, '감싸기: 보석은 주머니에서')
    # 패배 손실
    vm, gem, pouch = fresh(out, pouch=10)
    vm.rolls = [5, 50, 19, 20, 0, 99, 99, 99, 99, 10]               # 20 미만 4개
    vm.pslots[(77, 109)] = 3
    vm.run('qgp_loot_pouch', 77)
    check(vm.g('qgp_pouch') == 6 and vm.count(pouch) == 0, f'패배: 4개 잃음, 주머니 칸은 원본 반복 전에 뺌 ({vm.g("qgp_pouch")})')
    recorded = [vm.pslots.get((77, 110 + k)) for k in range(5)]
    check(recorded.count(gem) == 4 and vm.pslots[(77, 109)] == 2, f'패배: 약탈 기록 {recorded}, 다음 자리 {vm.pslots[(77, 109)]}')
    check(any('4개를 잃었' in m for m in vm.msgs), f'패배 메시지 {vm.msgs}'); regs_kept(vm, '패배')
    vm.run('qgp_sync'); check(vm.count(pouch) == 1, '패배 뒤 정리로 주머니 복원')
    vm, gem, pouch = fresh(out, pouch=3); vm.rolls = [50, 60, 70]; vm.run('qgp_loot_pouch', 0)
    check(vm.g('qgp_pouch') == 3 and not vm.pslots, '패배: 하나도 안 잃음, 상대 없으면 기록 없음')
    # 정보창
    vm, gem, pouch = fresh(out, pouch=14)
    vm.block(vm.scripts['game_get_item_extra_text'], 0, 9, {}, [pouch, 0, 0])
    check(vm.result == '쿠알리스 보석 14개', f'정보창 문구 {vm.result!r}')
    vm.result = None; vm.block(vm.scripts['game_get_item_extra_text'], 0, 9, {}, [gem, 0, 0])
    check(vm.result is None, '정보창: 다른 아이템은 분기 안 탐')


def dialog_menu_tests(out):
    import pf_hooks as ph
    N = load_names(out); M = ph.Module(out, N)
    d = M.dialogs()['dlga_magic_weapon_a3:close_window'][0]
    vm, gem, pouch = fresh(out, pouch=1)
    vm.put_items(vm.itm['itm_gold'], 1)
    vm.ops(d['cond']); vm.ops(d['cons'])
    check(vm.g('qgp_pouch') == 0 and vm.count(vm.itm['itm_gold']) == 0 and vm.count(vm.itm['itm_strange_rune_axe']) == 1,
          '마법 무기 교환: 주머니 보석 1개·금 소모, 무기 받음')
    vm, gem, pouch = fresh(out, pouch=0); vm.put_items(vm.itm['itm_gold'], 1)
    try:
        vm.ops(d['cond']); passed = True
    except Fail:
        passed = False
    check(not passed, '마법 무기 교환: 보석 0개면 선택지 없음')
    for m, oid in ((Q.CAMP_ACTION, 'mno_qgp_take_out'), (Q.TOWN, 'mno_qgp_take_out_town')):
        o = next(x for x in M.menus()[m][5] if x[0] == oid)
        vm, gem, pouch = fresh(out, pouch=0)
        try:
            vm.ops(o[1]); shown = True
        except Fail:
            shown = False
        check(not shown, f'{oid}: 0개면 숨김')
        vm, gem, pouch = fresh(out, pouch=5); vm.ops(o[1]); vm.ops(o[3])
        check(vm.regs[1] == 5 and vm.opened == [Q.PRSNT], f'{oid}: 개수 표시·화면 열기')


def presentation_tests(out):
    L = read_lines(os.path.join(out, 'presentations.txt'))
    i = next(k for k, x in enumerate(L) if x.split()[:1] == [Q.PRSNT])
    trig = [parse_block(L[i + 1 + k].split(), 1)[0] for k in range(3)]
    vm, gem, pouch = fresh(out, pouch=5, filler=CAP - 3)          # 빈 칸 2
    vm.ops(trig[0])
    # 불러오기에서 지속 시간을 주지 않으면 게임에서 화면이 열리자마자 닫힌다(2026-11-28 W5 게임 내 발견)
    check(vm.duration is not None and vm.duration > 0 and not vm.closed, f'화면 유지: 불러오기 지속 시간 {vm.duration}')
    box = vm.g('qgp_ov_box'); ok = vm.g('qgp_ov_ok')
    check(vm.overlays[box][0] == 'create_number_box_overlay' and vm.overlays[box][1] == (1, 3), f'개수 상자 범위 {vm.overlays[box][1]}')
    check(vm.overlays[box][2] == 1, '개수 상자 처음 값 1')
    vm.ops(trig[2], box, 2); vm.ops(trig[2], ok, 0)
    check(vm.count(gem) == 2 and vm.g('qgp_pouch') == 3 and vm.closed, '화면: 2개 꺼내고 닫힘')
    vm, gem, pouch = fresh(out, pouch=5, filler=CAP - 1)          # 빈 칸 0
    vm.ops(trig[0])
    check(vm.g('qgp_ov_box') == -1 and vm.g('qgp_ov_ok') == -1 and any(o[1] == '소지품에 빈칸이 없습니다.' for o in vm.overlays.values()),
          '화면: 빈칸 없으면 상자·꺼내기 없음')
    vm.ops(trig[2], vm.g('qgp_ov_cancel'), 0); check(vm.closed and vm.g('qgp_pouch') == 5, '화면: 취소')
    layout_tests(out, trig)


def layout_tests(out, trig):
    """최종 검수 DSN-26·41: 꺼내기 화면의 공통 틀(제목 위쪽 가운데 + 왼쪽 아이콘, 꺼내기·취소는 맨 아래 줄 대칭), 알림 구역, 문구."""
    ZONE = (20, 360, 85, 190)      # 왼쪽 아래 알림 구역 x 20~360, y 85~190
    gw = lambda t: sum(18 if ord(ch) > 127 else 8 if ch == ' ' else 9 for ch in t)      # 글자 폭(크기 1000, 넉넉한 값)
    mesh = {n: i for i, n in enumerate(x.split()[0] for x in read_lines(os.path.join(out, 'meshes.txt')) if x.startswith('mesh_'))}
    for label, filler in (('빈칸 있음', CAP - 3), ('빈칸 없음', CAP - 1)):
        vm, gem, pouch = fresh(out, pouch=5, filler=filler)
        vm.ops(trig[0])
        bx = {}
        for o, (made, arg, flags) in vm.made.items():
            if o not in vm.pos:
                continue
            (x, y), sz, t = vm.pos[o], vm.sizes.get(o), vm.overlays[o][1]
            if made == 'create_game_button_overlay':      # 크기를 정하지 않은 게임 버튼: 가운데 x, [x - 69, x + 69] x [y - 2, y + 39](캡처 064 실측)
                bx[o] = ('button', t, (x - 69, x + 69, y - 2, y + 39))
            elif made == 'create_text_overlay':
                w = gw(t); bx[o] = ('text', t, (x - w / 2, x + w / 2, y + 6, y + 19))      # 가운데 정렬(플래그 16)
                check(flags == 16, f'{label}: 글자 정렬 {t}')
            elif made == 'create_number_box_overlay':
                bx[o] = ('num', None, (x, x + 64, y, y + 25))
            elif made == 'create_mesh_overlay' and arg == mesh['mesh_white_plane']:
                bx[o] = ('plate', None, (x, x + sz[0] / 50, y, y + sz[1] / 50))
            elif made == 'create_mesh_overlay':
                bx[o] = ('icon', arg, (x, x + 0.07 * sz[0], y, y + sz[1] / 10))
        of = lambda kind, t=None: [b for k, tt, b in bx.values() if k == kind and (t is None or tt == t)]
        title = of('text', '쿠알리스 보석 꺼내기'); icon = of('icon'); cancel = of('button', '취소'); ok = of('button', '꺼내기'); plates = of('plate')
        check(len(title) == 1 and (title[0][0] + title[0][1]) / 2 == 500 and 680 <= title[0][2] <= 700, f'{label}: 제목은 위쪽 가운데 {title}')
        check(len(icon) == 1 and icon[0][1] <= title[0][0] and icon[0][2] >= 678 and [k for k, tt, b in bx.values() if k == 'icon'] == ['icon']
              and [tt for k, tt, b in bx.values() if k == 'icon'] == [mesh['mesh_ic_' + Q.TITLE_ICON]], f'{label}: 제목 왼쪽 아이콘 {icon}')
        check(sorted(plates) == [(36, 964, 14, 74), (50, 950, 678, 680)], f'{label}: 틀(제목 아래 선, 하단 바) {plates}')
        check(len(cancel) == 1 and cancel[0][3] <= 74 and cancel[0][2] >= 14 and (cancel[0][0] + cancel[0][1]) / 2 > 500, f'{label}: 취소는 맨 아래 줄 오른쪽 {cancel}')
        if filler == CAP - 3:
            check(len(ok) == 1 and ok[0][2:] == cancel[0][2:] and abs((ok[0][0] + cancel[0][1]) / 2 - 500) < 1e-6 and ok[0][1] < cancel[0][0],
                  f'{label}: 꺼내기(왼쪽)·취소(오른쪽)는 x 500 기준 대칭 {ok} {cancel}')
            num = of('num'); lab = of('text', '꺼낼 개수')
            check(len(num) == len(lab) == 1 and 300 <= num[0][2] <= 500 and 300 <= lab[0][2] <= 500, f'{label}: 개수 상자와 라벨은 가운데 높이 {num} {lab}')
            check(of('text', '주머니 5개, 소지품 빈칸 2칸') and 400 <= of('text', '주머니 5개, 소지품 빈칸 2칸')[0][2] <= 600, f'{label}: 안내 줄 {[t for k, t, b in bx.values() if k == "text"]}')
        else:
            check(not ok and of('text', '소지품에 빈칸이 없습니다.') and of('text', '주머니 5개, 소지품 빈칸 0칸'), f'{label}: 빈칸 없음 문구 {[t for k, t, b in bx.values() if k == "text"]}')
        hit = [(k, t, tuple(round(v) for v in b)) for k, t, b in bx.values() if k != 'plate' and not (b[0] >= ZONE[1] or b[2] >= ZONE[3] or b[3] <= ZONE[2])]
        check(not hit, f'{label}: 알림 구역 침범 {hit}')
        it = [x for x in bx.values() if x[0] != 'plate']
        clash = [(p[1], q[1]) for i, p in enumerate(it) for q in it[i + 1:] if not (p[2][0] >= q[2][1] or q[2][0] >= p[2][1] or p[2][2] >= q[2][3] or q[2][2] >= p[2][3])]
        check(not clash, f'{label}: 겹침 {clash}')
    check(not [t for _, t in Q.TEXTS if '인벤토리' in t or '빈 칸' in t], f"문구에 인벤토리·빈 칸이 없다(DSN-41) {[t for _, t in Q.TEXTS if '인벤토리' in t or '빈 칸' in t]}")


def error_tests(src, out, tmp):
    print('[4] 중단 조건')
    for what, fn in (
            ('이중 적용', lambda: Q.build(out, os.path.join(tmp, 'e1'))),
            ('변수 base 초과', lambda: Q.build(src, os.path.join(tmp, 'e2'), dict(base=100, vars=[]))),
            ('배치 순서 불일치', lambda: Q.build(src, os.path.join(tmp, 'e3'), dict(base=Q.BASE_DEFAULT, vars=['qgp_pouch']))),
            ('입력 안 출력', lambda: Q.build(src, os.path.join(src, 'x')))):
        try:
            fn(); check(False, f'{what}: 중단 안 됨')
        except PortError:
            pass


def layout_file_tests(src, tmp):
    """2차 BLD-C02: 결과 배치가 배치 파일과 다르면 --update-layout 없이는 실패로 끝난다(체인이 모르고 지나가지 않게). 추적 파일은 읽기만 하고 사본으로 본다."""
    print('[5] 배치 파일과 다른 결과(2차 BLD-C02)')
    with open(Q.DEF_LAYOUT, encoding='utf-8') as f:
        real = json.load(f)
    short = dict(real, vars=real['vars'][:-1]); bp = os.path.join(tmp, 'bld2_layout.json')
    with open(bp, 'w', encoding='utf-8') as f:
        json.dump(short, f, ensure_ascii=False)

    def run(name, layout, *extra):
        r = subprocess.run([sys.executable, '-I', '-X', 'utf8', Q.__file__, src, os.path.join(tmp, name), '--layout', layout, *extra], capture_output=True, text=True, encoding='utf-8')
        with open(bp, encoding='utf-8') as f:
            return r.returncode, r.stdout + r.stderr, json.load(f)
    code, out, _ = run('bld2_a', Q.DEF_LAYOUT)
    check(code == 0 and '다름' not in out, f'BLD-C02 (가): 지금 배치로 실패하거나 다르다고 나온다 {code} {out[-200:]}')
    code, out, now = run('bld2_b', bp)
    check(code != 0 and '중단: 결과가 배치 고정 목록' in out and now == short, f'BLD-C02 (나): 끝 변수가 빠진 배치로도 성공 종료하거나 배치 파일을 바꿈 {code} {out[-200:]}')
    code, out, now = run('bld2_c', bp, '--update-layout')
    check(code == 0 and now == real, f'BLD-C02 (다): --update-layout으로 추적 파일과 같은 목록이 되지 않는다 {code} {out[-200:]}')


def main():
    if SRC is None:
        raise SystemExit('사용: py -I -X utf8 tools/wbmerge/test_qualis_stack.py <체인 출력의 base14>')
    tmp = tempfile.mkdtemp(prefix='qgp_test_')
    try:
        out = os.path.join(tmp, 'out')
        log = Q.build(SRC, out, None)
        print(f'생성: 치환 {log["replaced"]}, 번역 {log["langs"]}')
        identity_tests(SRC, out)
        print('[2] validate.py')
        r = subprocess.run([sys.executable, '-I', '-X', 'utf8', os.path.join(HERE, 'validate.py'), out], capture_output=True, text=True, encoding='utf-8')
        check('오류 0건' in r.stdout, f'validate: {r.stdout[-300:]}{r.stderr[-300:]}')
        script_tests(out)
        dialog_menu_tests(out)
        presentation_tests(out)
        error_tests(SRC, out, tmp)
        layout_file_tests(SRC, tmp)
        again = os.path.join(tmp, 'again'); Q.build(SRC, again, None)
        same = all(open(os.path.join(out, f), 'rb').read() == open(os.path.join(again, f), 'rb').read() for f in CHANGED)
        check(same, '같은 입력 재실행 결과가 다름')
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    print('결과:', '통과' if not fails else f'실패 {len(fails)}건')
    sys.exit(1 if fails else 0)


if __name__ == '__main__':
    main()
