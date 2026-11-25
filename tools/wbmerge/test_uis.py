"""Universal Item Shop 생성기(uis_patch.py) 시험.

실행: py -I -X utf8 tools/wbmerge/test_uis.py [입력 모듈(기본 build\\tweaks_build = 빌드 11단계 출력)]

1. 항등: 바꾼 4개 txt 외에는 바이트 동일. 4개 파일은 끝에 붙인 것과 menu_camp_action 옵션 하나만 다르다.
2. validate.py 오류 0.
3. 생성된 스크립트를 작은 해석기로 실행: 실제 아이템 전부에 대해 분류 14개 x 범위 2개 x 검색어 여러 개의
   결과 수와 쪽 내용이 Python 규칙(py_match)과 같은지, 쪽 범위 보정, 거래 열기·정리(시세 대상 바꿈·복원,
   인벤토리·골드 비우기), 첫 진입 초기화(검색어 비움), 메뉴 제목 레지스터, 화면 미리보기 이름 수.
4. 이중 적용 중단, 메뉴 구조가 다르면 중단.
"""
import os
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import uis_patch as U  # noqa: E402
import pf_hooks as ph  # noqa: E402
from port_items import KINDS, PortError  # noqa: E402
from wbfmt import read_lines, write_lines, load_names, parse_block, TAG_SHIFT, IDX_MASK, _RESTORE  # noqa: E402

ARGS = [a for a in sys.argv[1:] if not a.startswith('--')]
SRC = ARGS[0] if ARGS else os.path.join(HERE, '..', '..', 'build', 'tweaks_build')
CHANGED = ('menus.txt', 'scripts.txt', 'presentations.txt', 'quick_strings.txt')
fails = []


def check(ok, msg):
    if not ok:
        fails.append(msg); print('  실패:', msg)


class Fail(Exception):
    pass


ARITH = dict(add=lambda x, y: x + y, sub=lambda x, y: x - y, mul=lambda x, y: x * y, div=lambda x, y: int(x / y),
             mod=lambda x, y: x % y, min=min, max=max)


def items_of(d):
    """item_kinds1.txt에서 (유형, 고유 여부, 이름) 목록."""
    out = []
    for ln in read_lines(os.path.join(d, 'item_kinds1.txt')):
        t = ln.split()
        if t and t[0].startswith('itm_'):
            n = int(t[3]); f = int(t[4 + 2 * n])
            out.append((f & 0xFF, bool(f & U.ITP_UNIQUE), t[1].replace('_', ' ')))
    return out


class VM:
    """생성된 txt의 연산을 그대로 실행한다(쓰는 연산만)."""
    def __init__(self, d, items):
        self.N = load_names(d); self.items = items
        self.rev = {v: k for k, v in __import__('port_items').OPC.items()}
        L = read_lines(os.path.join(d, 'scripts.txt')); self.scripts = {}
        for k in range(2, len(L) - 1):
            t = L[k].split()
            if len(t) == 2 and t[1] == '-1':
                self.scripts[t[0]] = parse_block(L[k + 1].split(), 0)[0]
        self.T = self.N['trp'].index(U.T); self.vars = {}; self.regs = {}; self.strs = {}
        self.slots = {}; self.names = {}; self.inv = {}; self.gold = {}; self.screen = None; self.menu = None; self.opened = []
        self.next_ov = 0; self.overlays = []; self.trigger = (0, 0); self.closed = False
        self.qtext = {}
        for ln in read_lines(os.path.join(d, 'quick_strings.txt'))[1:]:
            t = ln.split(' ', 1)
            if len(t) == 2:
                self.qtext[len(self.qtext)] = t[1].translate(_RESTORE).encode('latin-1').decode('utf-8').replace('_', ' ').replace('{!}', '')

    def name(self, a):
        tag = a >> TAG_SHIFT if a > 0 else 0
        return KINDS.get(tag), a & IDX_MASK if tag else a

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

    def opn(self, code):
        return self.rev[code & 0x3FFFFFFF]

    def match(self, ops, i):
        depth, elses = 0, []
        for k in range(i + 1, len(ops)):
            n = self.opn(ops[k][0])
            if n.startswith('try_'):
                depth += 1
            elif n == 'else_try_begin' and depth == 0:
                elses.append(k)
            elif n == 'end_try':
                if depth == 0:
                    return elses, k
                depth -= 1
        raise AssertionError('end_try 없음')

    def string(self, a):
        kind, i = self.name(a)
        if kind == 'qstr':
            return self.qtext[i]
        return self.strs.get(a, '')

    def block(self, ops, i, end, loc, args):
        while i < end:
            code, a = ops[i]
            neg = bool(code & 0x80000000); n = self.opn(code)
            v = lambda k: self.val(a[k], loc)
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
            elif n == 'is_between':
                cond = v(1) <= v(0) < v(2)
            elif n == 'troop_slot_eq':
                cond = self.slots.get((v(0), v(1)), 0) == v(2)
            elif n == 'item_has_property':
                assert v(1) == U.ITP_UNIQUE; cond = self.items[v(0)][1]
            elif n == 'str_contains':
                assert a[2] == 1; cond = self.strs.get(a[1], '').lower() in self.strs.get(a[0], '').lower()
            elif n == 'str_is_empty':
                cond = not self.strs.get(a[0], '')
            elif n == 'key_clicked':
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
            elif n == 'assign':
                self.put(a[0], v(1), loc)
            elif n in ('val_add', 'val_sub', 'val_mul', 'val_div', 'val_min', 'val_max'):
                x, y = v(0), v(1)
                self.put(a[0], ARITH[n[4:]](x, y), loc)
            elif n in ('store_add', 'store_sub', 'store_mul', 'store_div', 'store_mod'):
                x, y = v(1), v(2)
                self.put(a[0], ARITH[n[6:]](x, y), loc)
            elif n == 'troop_get_slot':
                self.put(a[0], self.slots.get((v(1), v(2)), 0), loc)
            elif n == 'troop_set_slot':
                assert v(0) == self.T and 200 <= v(1) < 220, ('슬롯 범위', v(0), v(1)); self.slots[(v(0), v(1))] = v(2)
            elif n == 'item_get_type':
                self.put(a[0], self.items[v(1)][0], loc)
            elif n == 'str_store_item_name':
                self.strs[a[0]] = self.items[v(1)][2]
            elif n == 'str_store_string':
                self.strs[a[0]] = self.string(a[1])
            elif n == 'str_clear':
                self.strs[a[0]] = ''
            elif n == 'str_store_troop_name_plural':
                self.strs[a[0]] = self.names.get((v(1), 'pl'), 'find_item_cheat')
            elif n == 'troop_set_plural_name':
                self.names[(v(0), 'pl')] = self.strs.get(a[1], '')
            elif n == 'troop_set_name':
                self.names[v(0)] = self.strs.get(a[1], '')
            elif n == 'troop_clear_inventory':
                self.inv[v(0)] = []
            elif n == 'troop_add_items':
                self.inv.setdefault(v(0), []).extend([v(1)] * v(2))
            elif n == 'store_troop_gold':
                self.put(a[0], self.gold.get(v(1), 0), loc)
            elif n == 'troop_remove_gold':
                self.gold[v(0)] = self.gold.get(v(0), 0) - v(1)
            elif n == 'change_screen_trade':
                self.screen = ('trade', v(0))
            elif n == 'call_script':
                self.run(self.N['script'][v(0)], *[v(k) for k in range(1, len(a))])
            elif n == 'jump_to_menu':
                self.menu = self.N['menu'][v(0)]
            elif n == 'start_presentation':
                self.opened.append(self.N['prsnt'][v(0)])
            elif n == 'presentation_set_duration':
                self.closed = v(0) == 0
            elif n.startswith('create_'):
                self.put(a[0], self.next_ov, loc); self.overlays.append((n, self.string(a[1]) if len(a) > 1 and n == 'create_text_overlay' else None))
                self.next_ov += 1
            elif n in ('store_trigger_param_1', 'store_trigger_param_2'):
                self.put(a[0], self.trigger[int(n[-1]) - 1], loc)
            elif n in ('set_fixed_point_multiplier', 'position_set_x', 'position_set_y', 'overlay_set_position', 'overlay_set_size',
                       'overlay_add_item', 'overlay_set_val', 'overlay_set_text', 'overlay_set_area_size', 'set_container_overlay'):
                pass
            else:
                raise AssertionError(f'해석기에 없는 연산 {n}')
            i += 1


def main():
    src = os.path.abspath(SRC)
    print('입력:', src)
    tmp = tempfile.mkdtemp(prefix='uis_test_')
    try:
        out = os.path.join(tmp, 'out'); log = U.build(src, out)
        Ns, No = load_names(src), load_names(out)
        print('1. 항등·변경 범위')
        for f in os.listdir(src):
            if f.endswith('.txt') and f not in CHANGED:
                with open(os.path.join(src, f), 'rb') as a, open(os.path.join(out, f), 'rb') as b:
                    check(a.read() == b.read(), f'{f}가 바뀜')
        for kind, new in (('script', list(U.NEW_SCRIPTS)), ('menu', [U.MENU]), ('prsnt', [U.PRSNT])):
            check(No[kind][:len(Ns[kind])] == Ns[kind] and No[kind][len(Ns[kind]):] == new, f'{kind} 끝에만 추가')
        check(No['qstr'][:len(Ns['qstr'])] == Ns['qstr'] and len(No['qstr']) == len(Ns['qstr']) + len(U.TEXTS), 'qstr 끝에만 추가')
        check(No['var'] == Ns['var'] and No['trp'] == Ns['trp'] and No['itm'] == Ns['itm'], '변수·병종·아이템 불변')
        for f in ('scripts.txt', 'presentations.txt', 'quick_strings.txt'):
            a, b = read_lines(os.path.join(src, f)), read_lines(os.path.join(out, f))
            body = [x for x in a if x.strip()]; hdr = 1 if f == 'quick_strings.txt' else 2
            check([x for x in b if x.strip()][hdr:len(body)] == body[hdr:], f'{f} 기존 줄 불변')
        ma, mb = read_lines(os.path.join(src, 'menus.txt')), read_lines(os.path.join(out, 'menus.txt'))
        diff = [i for i, (x, y) in enumerate(zip(ma, mb)) if x != y and x.strip()]
        ca = [i for i, x in enumerate(ma) if x.split()[:1] == [U.CAMP_ACTION]][0]
        check(diff == [1, ca, ca + 1], f'메뉴 변경 줄 {diff}(헤더·{U.CAMP_ACTION} 두 줄이어야 함)')
        check(mb[ca + 1].replace(mb[ca + 1][mb[ca + 1].index(U.ENTRY):mb[ca + 1].index(U.ANCHOR)], '') == ma[ca + 1], '진입 옵션 외 캠프 행동 옵션 불변')
        bad60 = []
        L = read_lines(os.path.join(src, 'scripts.txt'))
        for k in range(2, len(L) - 1):
            t = L[k].split()
            if len(t) == 2 and t[1] == '-1':
                for opc, args in parse_block(L[k + 1].split(), 0)[0]:
                    nm = ph.opname(opc)
                    if (nm.startswith('str_') or 'overlay' in nm or nm.startswith('dict_') or 'display' in nm) and U.QREG in args:
                        bad60.append((t[0], nm))
        check(not bad60, f's{U.QREG}를 쓰는 기존 스크립트: {bad60[:5]}')
        print('2. validate.py')
        r = subprocess.run([sys.executable, '-I', '-X', 'utf8', os.path.join(HERE, 'validate.py'), out], capture_output=True, text=True, encoding='utf-8')
        check('오류 0건' in r.stdout, 'validate.py 오류: ' + r.stdout[-300:])

        print('3. 해석기')
        items = items_of(out); excl = U.excluded_ranges(No['itm'])
        check(sum(b - a for a, b in excl) == 1 + sum(1 for n in No['itm'] if 'tutorial' in n or 'practice' in n), '제외 구간')
        vm = VM(out, items); T = vm.T; slot = lambda k: vm.slots.get((T, U.SLOT[k]), 0)
        vm.run('uis_init')
        check(slot('hasq') == 0 and slot('init') == U.INIT_VERSION, '첫 진입 초기화(검색어 없음)')
        # 다시 불러온 세이브: 표시는 남았는데 s60이 비면 검색 없음으로 본다
        vm.slots[(T, U.SLOT['hasq'])] = 1; vm.strs[U.QREG] = ''; vm.slots[(T, U.SLOT['cat'])] = 0; vm.run('uis_count')
        check(vm.regs[0] == len(items) - sum(b - a for a, b in excl), f'빈 검색 레지스터는 검색 없음 {vm.regs[0]}')
        queries = ['', 'sword', 'HELM', 'zzzz_none']
        n_cases = 0
        for cat in range(len(U.CATS)):
            for uq in (0, 1):
                for q in queries:
                    vm.slots[(T, U.SLOT['cat'])] = cat; vm.slots[(T, U.SLOT['uniq'])] = uq; vm.strs[U.QREG] = q; vm.slots[(T, U.SLOT['hasq'])] = 1 if q else 0
                    vm.slots[(T, U.SLOT['page'])] = 999
                    vm.run('uis_count')
                    want = [i for i in range(1, len(items)) if U.py_match(i, items[i][0], items[i][2], items[i][1], cat, uq, q, excl)]
                    check(vm.regs.get(0) == len(want) == slot('total'), f'결과 수 cat{cat} uniq{uq} "{q}": {vm.regs.get(0)} != {len(want)}')
                    last = max(0, (len(want) - 1) // U.PER)
                    check(slot('page') == last, f'쪽 보정 cat{cat} uniq{uq} "{q}"')
                    n_cases += 1
                    if q in ('', 'sword') and uq == 0:
                        for p in sorted({0, last}):
                            vm.slots[(T, U.SLOT['page'])] = p; vm.vars.clear(); vm.inv.clear(); vm.gold[T] = 500
                            ge = No['var'].index('g_encountered_party'); vm.vars[ge] = 77
                            vm.run('uis_fill')
                            check(vm.inv.get(T) == want[p * U.PER:(p + 1) * U.PER], f'쪽 내용 cat{cat} "{q}" p{p}')
                            check(vm.screen == ('trade', T) and vm.gold[T] == 0, '거래 화면·병종 골드 0')
                            check(vm.vars[ge] == No['p'].index(U.TEMP_PARTY) and slot('saved') == 77 and slot('restore') == 1, '시세 대상 바꿈')
                            vm.gold[T] = 1234; vm.inv[T].append(5)
                            vm.run('uis_after_trade')
                            check(vm.vars[ge] == 77 and slot('restore') == 0 and vm.inv[T] == [] and vm.gold[T] == 0, '거래 뒤 정리')
                            vm.vars[ge] = 88; vm.run('uis_after_trade')
                            check(vm.vars[ge] == 88, '복원 표시 없으면 그대로')
        print(f'  조합 {n_cases}개, 전체 결과 수(전체 분류) {len([i for i in range(1, len(items)) if not any(a <= i < b for a, b in excl)])}')
        cnt = {}
        for cat in range(len(U.CATS)):
            cnt[cat] = len([i for i in range(1, len(items)) if U.py_match(i, items[i][0], items[i][2], items[i][1], cat, 0, '', excl)])
        check(cnt[0] == sum(cnt[c] for c in range(1, len(U.CATS))), f'분류 합계가 전체와 같음 {cnt}')
        print('  분류별:', {U.CATS[c][0]: cnt[c] for c in cnt})

        # 메뉴 제목 레지스터와 화면 미리보기
        ML = read_lines(os.path.join(out, 'menus.txt'))
        mline = [x for x in ML if x.split()[:1] == [U.MENU]][0].split(); mops, _ = parse_block(mline, 4)
        vm.slots[(T, U.SLOT['cat'])] = 1; vm.slots[(T, U.SLOT['uniq'])] = 0; vm.strs[U.QREG] = ''; vm.slots[(T, U.SLOT['hasq'])] = 0; vm.slots[(T, U.SLOT['page'])] = 1
        vm.gold[vm.N['trp'].index('trp_player')] = 4321
        vm.block(mops, 0, len(mops), {}, [])
        check((vm.regs[1], vm.regs[2], vm.regs[3], vm.regs[4]) == (cnt[1], 2, (cnt[1] + 95) // 96, 4321), f'메뉴 레지스터 {vm.regs}')
        check(vm.strs.get(1) == '한손 무기' and vm.strs.get(2) == '없음' and vm.strs.get(3) == '모든 아이템', f'메뉴 문자열 {vm.strs.get(1)}/{vm.strs.get(2)}/{vm.strs.get(3)}')
        PL = read_lines(os.path.join(out, 'presentations.txt'))
        k = [i for i, x in enumerate(PL) if x.split()[:1] == [U.PRSNT]][0]
        trig = {float(PL[k + j].split()[0]): parse_block(PL[k + j].split(), 1)[0] for j in (1, 2, 3)}
        for page in (0, (cnt[1] - 1) // 96):
            vm.slots[(T, U.SLOT['page'])] = page; vm.overlays = []; vm.next_ov = 0
            vm.block(trig[-60.0], 0, len(trig[-60.0]), {}, [])
            names = [x for x in vm.overlays if x[0] == 'create_text_overlay' and x[1] == '{s1}']
            check(len(names) == min(96, cnt[1] - page * 96), f'미리보기 이름 수 쪽 {page}: {len(names)}')
        # 이벤트: 분류 콤보 → 쪽 0·다시 열기, 닫기 → 메뉴
        vm.opened = []; vm.trigger = (vm.slots[(T, U.OV['cat'])], 9)
        vm.block(trig[-62.0], 0, len(trig[-62.0]), {}, [])
        check(slot('cat') == 9 and slot('page') == 0 and vm.opened == [U.PRSNT], '분류 이벤트')
        vm.trigger = (vm.slots[(T, U.OV['close'])], 0); vm.menu = None
        vm.block(trig[-62.0], 0, len(trig[-62.0]), {}, [])
        check(vm.closed and vm.menu == U.MENU, '닫기 이벤트')
        vm.strs[0] = 'mail'; vm.trigger = (vm.slots[(T, U.OV['box'])], 0)
        vm.block(trig[-62.0], 0, len(trig[-62.0]), {}, [])
        check(vm.strs[U.QREG] == 'mail' and slot('hasq') == 1, '검색 상자 입력 보관')
        vm.strs[0] = ''; vm.block(trig[-62.0], 0, len(trig[-62.0]), {}, [])
        check(slot('hasq') == 0, '빈 상자는 검색 없음')
        vm.strs[0] = 'mail'; vm.block(trig[-62.0], 0, len(trig[-62.0]), {}, [])
        vm.trigger = (vm.slots[(T, U.OV['clear'])], 0); vm.block(trig[-62.0], 0, len(trig[-62.0]), {}, [])
        check(slot('hasq') == 0 and vm.strs[U.QREG] == '', '지우기')

        print('4. 중단 조건')
        try:
            U.build(out, os.path.join(tmp, 'twice')); check(False, '이중 적용이 멈추지 않음')
        except PortError:
            pass
        bad = os.path.join(tmp, 'bad'); shutil.copytree(src, bad, ignore=lambda d, fs: [f for f in fs if not f.endswith('.txt')])
        L = read_lines(os.path.join(bad, 'menus.txt')); L = [x.replace(U.ANCHOR, 'mno_action_xx') for x in L]
        write_lines(os.path.join(bad, 'menus.txt'), L)
        try:
            U.build(bad, os.path.join(tmp, 'bad_out')); check(False, '메뉴 구조가 달라도 멈추지 않음')
        except PortError:
            pass
        try:
            U.build(src, os.path.join(src, 'x')); check(False, '입력 안 출력이 멈추지 않음')
        except PortError:
            pass
        print('  로그:', {k: log[k] for k in ('items', 'scripts', 'camp_action_options', 'qstr')})
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    print('결과:', '통과' if not fails else f'실패 {len(fails)}건')
    sys.exit(1 if fails else 0)


if __name__ == '__main__':
    main()
