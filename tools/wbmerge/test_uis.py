"""Universal Item Shop 생성기(uis_patch.py) 시험.

실행: py -I -X utf8 tools/wbmerge/test_uis.py <입력 모듈(체인 출력의 base11 = 11단계 뒤)>

1. 항등: 바꾼 4개 txt 외에는 바이트 동일. 기존 줄 불변, 메뉴는 menu_camp_action 옵션 하나만 다르다. s70 미사용.
2. validate.py 오류 0.
3. 생성된 스크립트·화면 트리거를 작은 해석기로 실행:
   - 실제 아이템 전부로 분류 14 x 범위 2 x 검색어 4의 결과 수·쪽 보정이 Python 규칙(py_match)과 같은지
   - uis_price: 아이템 값 x 가격 계수 / 100, 계산 중에만 시세 대상이 p_temp_party, 끝나면 복원
   - uis_buy: 성공(인벤토리 추가·정확한 차감), 소지금 부족, 빈칸 부족
   - 화면 읽기: 칸 수·칸 아이템이 쪽 내용과 같음, 선택 칸 강조, 오른쪽 합계 글자
   - 이벤트: 칸 클릭 → 선택, 수량 → 합계 글자 갱신(다시 그리지 않음), 구매, 분류, 검색 상자·지우기, 쪽 이동, 닫기
   - 마우스 올림 → 게임 아이템 정보창(가격 계수 포함), 떠나면 닫기
   - 강화(접두사): 콤보에 기본 + 그 아이템이 허용하는 접두사만(가격 배율 순), 접두사 가격·이름·정보창·구매(troop_add_item 접두사)
4. 이중 적용 중단, 메뉴 구조가 다르면 중단, 입력 안 출력 중단.
"""
import os
import re
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import uis_patch as U  # noqa: E402
import imods as IM  # noqa: E402
import pf_hooks as ph  # noqa: E402
from port_items import KINDS, PortError  # noqa: E402
from wbfmt import read_lines, write_lines, load_names, parse_block, TAG_SHIFT, IDX_MASK, _RESTORE  # noqa: E402

ARGS = [a for a in sys.argv[1:] if not a.startswith('--')]
SRC = ARGS[0] if ARGS else None
CHANGED = ('menus.txt', 'scripts.txt', 'presentations.txt', 'quick_strings.txt', 'item_kinds1.txt')
FACTOR = 130
fails = []


def check(ok, msg):
    if not ok:
        fails.append(msg); print('  실패:', msg)


class Fail(Exception):
    pass


W32 = lambda x: (x + (1 << 31)) % (1 << 32) - (1 << 31)      # noqa: E731  게임의 정수는 32비트: 곱이 넘으면 돌아간다(수정 지시서 5 UIS-C03 시험)
ARITH = dict(add=lambda x, y: x + y, sub=lambda x, y: x - y, mul=lambda x, y: W32(x * y), div=lambda x, y: int(x / y),
             mod=lambda x, y: x % y, min=min, max=max)


def items_of(d):
    """item_kinds1.txt에서 (유형, 고유 여부, 이름, 값, 접두사 비트) 목록."""
    out = []
    for ln in read_lines(os.path.join(d, 'item_kinds1.txt')):
        t = ln.split()
        if t and t[0].startswith('itm_'):
            n = int(t[3]); f = int(t[4 + 2 * n]); val = int(t[6 + 2 * n]); mask = int(t[7 + 2 * n])
            out.append((f & 0xFF, bool(f & U.ITP_UNIQUE), t[1].replace('_', ' '), val, mask, bool(f & U.ITP_FOOD)))
    return out


class VM:
    """생성된 txt의 연산을 그대로 실행한다(쓰는 연산만). game_get_item_buy_price_factor는 계수 FACTOR를 돌려주는 대역."""
    def __init__(self, d, items):
        self.N = load_names(d); self.items = items
        self.rev = {v: k for k, v in __import__('port_items').OPC.items()}
        L = read_lines(os.path.join(d, 'scripts.txt')); self.scripts = {}
        for k in range(2, len(L) - 1):
            t = L[k].split()
            if len(t) == 2 and t[1] == '-1':
                self.scripts[t[0]] = parse_block(L[k + 1].split(), 0)[0]
        self.T = self.N['trp'].index(U.T); self.P = self.N['trp'].index('trp_player')
        self.GE = self.N['var'].index('g_encountered_party')
        self.vars, self.regs, self.strs, self.slots, self.inv, self.gold = {}, {}, {}, {}, {}, {}
        self.free = 50; self.added = []; self.combo = {}; self.factor_calls = []; self.details = []; self.opened = []; self.closed = False
        self.next_ov = 0; self.overlays = {}; self.texts = {}; self.colors = {}; self.trigger = (0, 0); self.vals = {}
        self.qtext = {}
        self.alphas = {}                                                 # 수정 지시서 7 DSN-58: 겹침별 불투명도(틀의 판을 가리는 데 쓴다)
        self.preg, self.pos, self.sizes, self.kinds = {}, {}, {}, {}     # 배치 시험(DSN-24): 자리 레지스터, 겹침별 자리·크기·만든 연산
        for ln in read_lines(os.path.join(d, 'quick_strings.txt'))[1:]:
            t = ln.split(' ', 1)
            if len(t) == 2:
                self.qtext[len(self.qtext)] = t[1].translate(_RESTORE).encode('latin-1').decode('utf-8').replace('_', ' ').replace('{!}', '')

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

    def trig(self, ops, p1=0, p2=0):
        self.trigger = (p1, p2); self.block(ops, 0, len(ops), {}, [])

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

    def fmt(self, t):
        t = re.sub(r'\{reg(\d+)\?([^:{}]*):([^{}]*)\}', lambda m: m.group(2) if self.regs.get(int(m.group(1)), 0) else m.group(3), t)     # 엔진의 조건 치환 {regN?참:거짓}
        t = re.sub(r'\{reg(\d+)\}', lambda m: str(self.regs.get(int(m.group(1)), 0)), t)
        return re.sub(r'\{s(\d+)\}', lambda m: str(self.strs.get(int(m.group(1)), '')), t)

    def string(self, a):
        tag = a >> TAG_SHIFT if a > 0 else 0
        if tag == 22:
            return self.fmt(self.qtext[a & IDX_MASK])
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
            elif n == 'item_has_modifier':
                cond = bool(self.items[v(0)][4] >> v(1) & 1)
            elif n == 'item_has_property':
                assert v(1) in (U.ITP_UNIQUE, U.ITP_FOOD); cond = self.items[v(0)][1] if v(1) == U.ITP_UNIQUE else self.items[v(0)][5]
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
                self.put(a[0], ARITH[n[4:]](v(0), v(1)), loc)
            elif n in ('store_add', 'store_sub', 'store_mul', 'store_div', 'store_mod'):
                self.put(a[0], ARITH[n[6:]](v(1), v(2)), loc)
            elif n == 'troop_get_slot':
                self.put(a[0], self.slots.get((v(1), v(2)), 0), loc)
            elif n == 'troop_set_slot':
                assert v(0) == self.T and 200 <= v(1) < U.SLOT_END, ('슬롯 범위', v(0), v(1)); self.slots[(v(0), v(1))] = v(2)
            elif n == 'item_get_type':
                self.put(a[0], self.items[v(1)][0], loc)
            elif n == 'store_item_value':
                self.put(a[0], self.items[v(1)][3], loc)
            elif n == 'str_store_item_name':
                self.strs[a[0]] = self.items[v(1)][2]
            elif n == 'str_store_string':
                self.strs[a[0]] = self.string(a[1])
            elif n == 'str_clear':
                self.strs[a[0]] = ''
            elif n == 'troop_add_item':
                self.inv.setdefault(v(0), []).append(v(1)); self.added.append((v(1), v(2) if len(a) > 2 else 0)); self.free -= 1
            elif n == 'troop_add_items':
                self.inv.setdefault(v(0), []).extend([v(1)] * v(2)); self.free -= v(2)
            elif n == 'store_troop_gold':
                self.put(a[0], self.gold.get(v(1), 0), loc)
            elif n == 'troop_remove_gold':
                self.gold[v(0)] = self.gold.get(v(0), 0) - v(1)
            elif n == 'store_free_inventory_capacity':
                assert v(1) == self.P; self.put(a[0], self.free, loc)
            elif n == 'call_script':
                name = self.N['script'][v(0)]
                if name == 'game_get_item_buy_price_factor':
                    self.factor_calls.append(self.vars.get(self.GE)); self.regs[0] = FACTOR
                else:
                    self.run(name, *[v(k) for k in range(1, len(a))])
            elif n == 'start_presentation':
                self.opened.append(self.N['prsnt'][v(0)])
            elif n == 'presentation_set_duration':
                self.closed = v(0) == 0
            elif n == 'show_item_details_with_modifier':
                self.details.append((v(0), v(1), v(3)))
            elif n == 'overlay_add_item':
                self.combo.setdefault(v(0), []).append(self.string(a[1]))
            elif n == 'show_item_details':
                self.details.append((v(0), v(2)))
            elif n == 'close_item_details':
                self.details.append(None)
            elif n.startswith('create_'):
                ov = self.next_ov; self.next_ov += 1; self.put(a[0], ov, loc)
                self.kinds[ov] = (n, a[1] & IDX_MASK if len(a) > 1 and a[1] > 0 else 0, a[2] if len(a) > 2 else 0)
                self.pos.pop(ov, None); self.sizes.pop(ov, None)
                if n == 'create_text_overlay':
                    self.overlays[ov] = ('text', self.string(a[1]))
                elif n == 'create_game_button_overlay':
                    self.overlays[ov] = (n, self.string(a[1]))
                elif n == 'create_image_button_overlay':
                    self.overlays[ov] = ('cell', a[1] & IDX_MASK)
                elif n == 'create_mesh_overlay_with_item_id':
                    self.overlays[ov] = ('icon', v(1))
                else:
                    self.overlays[ov] = (n, None)
            elif n == 'overlay_set_text':
                self.texts[v(0)] = self.strs.get(a[1], '')
            elif n == 'overlay_set_color':
                self.colors[v(0)] = v(1)
            elif n in ('store_trigger_param_1', 'store_trigger_param_2'):
                self.put(a[0], self.trigger[int(n[-1]) - 1], loc)
            elif n == 'overlay_set_val':
                self.vals[v(0)] = v(1)
            elif n in ('position_set_x', 'position_set_y'):
                self.preg.setdefault(a[0], [0, 0])[n[-1] == 'y'] = v(1)
            elif n == 'overlay_set_position':
                self.pos[v(0)] = tuple(self.preg[a[1]])
            elif n == 'overlay_set_size':
                self.sizes[v(0)] = tuple(self.preg[a[1]])
            elif n == 'overlay_set_alpha':
                self.alphas[v(0)] = v(1)
            elif n in ('set_fixed_point_multiplier', 'overlay_get_position'):
                pass
            else:
                raise AssertionError(f'해석기에 없는 연산 {n}')
            i += 1


def main():
    if SRC is None:
        raise SystemExit('사용: py -I -X utf8 tools/wbmerge/test_uis.py <체인 출력의 base11>')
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
        for kind, new in (('script', list(U.NEW_SCRIPTS)), ('menu', []), ('prsnt', [U.PRSNT])):
            check(No[kind][:len(Ns[kind])] == Ns[kind] and No[kind][len(Ns[kind]):] == new, f'{kind} 끝에만 추가')
        check(No['qstr'][:len(Ns['qstr'])] == Ns['qstr'] and len(No['qstr']) == len(Ns['qstr']) + len(U.TEXTS), 'qstr 끝에만 추가')
        check(No['var'] == Ns['var'] and No['trp'] == Ns['trp'] and No['itm'] == Ns['itm'], '변수·병종·아이템 불변')
        for f in ('scripts.txt', 'presentations.txt', 'quick_strings.txt'):
            a, b = read_lines(os.path.join(src, f)), read_lines(os.path.join(out, f))
            body = [x for x in a if x.strip()]; hdr = 1 if f == 'quick_strings.txt' else 2
            check([x for x in b if x.strip()][hdr:len(body)] == body[hdr:], f'{f} 기존 줄 불변')
        ma, mb = read_lines(os.path.join(src, 'menus.txt')), read_lines(os.path.join(out, 'menus.txt'))
        diff = [i for i, (x, y) in enumerate(zip(ma, mb)) if x != y]
        ca = [i for i, x in enumerate(ma) if x.split()[:1] == [U.CAMP_ACTION]][0]
        check(len(ma) == len(mb) and diff == [ca, ca + 1], f'메뉴 변경 줄 {diff}({U.CAMP_ACTION} 두 줄이어야 함)')
        check(mb[ca + 1].replace(mb[ca + 1][mb[ca + 1].index(U.ENTRY):mb[ca + 1].index(U.ANCHOR)], '') == ma[ca + 1], '진입 옵션 외 캠프 행동 옵션 불변')
        badq = []
        L = read_lines(os.path.join(src, 'scripts.txt'))
        for k in range(2, len(L) - 1):
            t = L[k].split()
            if len(t) == 2 and t[1] == '-1':
                for opc, args in parse_block(L[k + 1].split(), 0)[0]:
                    nm = ph.opname(opc)
                    if (nm.startswith('str_') or 'overlay' in nm or nm.startswith('dict_') or 'display' in nm) and U.QREG in args:
                        badq.append((t[0], nm))
        check(not badq, f's{U.QREG}를 쓰는 기존 스크립트: {badq[:5]}')
        print('2. validate.py')
        r = subprocess.run([sys.executable, '-I', '-X', 'utf8', os.path.join(HERE, 'validate.py'), out], capture_output=True, text=True, encoding='utf-8')
        check('오류 0건' in r.stdout, 'validate.py 오류: ' + r.stdout[-300:])

        print('2b. 고정 값 아이템의 멈춤')      # 원본이 바뀌어 보급 마차에 값이 생기거나 이름이 없어지면 12단계가 멈춘다(MISC-T04·MISC-C05)
        KIND = 'item_kinds1.txt'; bt_ = Ns['itm'].index('itm_baggage_train')

        def stops(tag, why, edit, run, item='itm_baggage_train'):
            """입력 사본의 item_kinds1.txt에서 item 줄을 edit(토큰 목록)으로 고친 뒤 run(사본 폴더)이 why를 담은 PortError로 멈추는가."""
            d = os.path.join(tmp, f'stop_{tag}'); shutil.copytree(src, d); p = os.path.join(d, KIND); L = read_lines(p)
            k = [i for i, x in enumerate(L) if x.split()[:1] == [item]]
            parts = re.split(r'(\s+)', L[k[0]]); w = [i for i, x in enumerate(parts) if x and not x.isspace()]
            edit(parts, w); L[k[0]] = ''.join(parts); write_lines(p, L)
            try:
                run(d); got = None
            except PortError as e:
                got = str(e)
            check(len(k) == 1 and got is not None and why in got, f'고정 값 아이템 ({tag}): 사유 {got}(기대 "{why}")')

        def put(col, text):
            def edit(parts, w):
                parts[w[col(parts, w)]] = text
            return edit
        value = lambda parts, w: 6 + 2 * int(parts[w[3]])      # noqa: E731
        stops('가', '값이 0이 아니다', put(value, '7'), lambda d: U.special_values(d, {bt_: 500}))
        stops('나', '찾지 못함', lambda parts, w: None, lambda d: U.special_values(d, {len(Ns['itm']) + 5: 500}))
        stops('다', '고정 값 아이템이 입력에 없다', put(lambda parts, w: 0, 'itm_baggage_train_x'), lambda d: U.build(d, d + '_out'))
        stops('돌 이름이 없으면 멈춘다', '값 1 예외 아이템이 입력에 없다', put(lambda parts, w: 0, 'itm_stones_x'), lambda d: U.build(d, d + '_out'), 'itm_stones')      # 2차 U19-다

        print('3. 해석기')
        items = items_of(out); nm = U.no_mesh_items(out); zv = U.zero_value_items(src); BT = No['itm'].index('itm_baggage_train')
        items_src = items_of(src); v1 = {i for i, it in enumerate(items_src) if it[3] == 1 and No['itm'][i] != 'itm_stones'}      # 값 1(돌 제외, 2차 U19-다)
        excl = U.excluded_ranges(No['itm'], nm | (zv - {BT}) | v1)
        check({No['itm'][i] for i in v1} == {'itm_book_old_diary', 'itm_horse_armor', 'itm_horse_for_armor', 'itm_ebony_knight_sword_rusty', 'itm_heater_shield_16_rusty', 'itm_items_end', 'itm_book_noldor_end'},
              f'값 1로 빠지는 아이템 이름: {sorted(No["itm"][i] for i in v1)}')
        check(zv == {i for i, it in enumerate(items_src) if it[3] == 0} and 121 in zv and No['itm'][121] == 'itm_baggage_train', '값 0 아이템(보급 마차 포함)')
        check(sum(b - a for a, b in excl) == len({0} | nm | (zv - {BT}) | v1 | {i for i, n in enumerate(No['itm']) if 'tutorial' in n or 'practice' in n}), '제외 구간')
        print(f'  모델 없는 아이템 {len(nm)}개, 값 0 아이템 {len(zv) - 1}개(보급 마차 제외), 값 1 아이템 {len(v1)}개(돌 제외) 제외. 대상 {len(items) - sum(b - a for a, b in excl)}개')
        ka, kb = read_lines(os.path.join(src, 'item_kinds1.txt')), read_lines(os.path.join(out, 'item_kinds1.txt'))
        kd = [i for i, (x, y) in enumerate(zip(ka, kb)) if x != y]
        check(len(ka) == len(kb) and len(kd) == 1 and kb[kd[0]].split()[0] == 'itm_baggage_train' and items[BT][3] == 500
              and [x for j, x in enumerate(ka[kd[0]].split()) if j != 10] == [x for j, x in enumerate(kb[kd[0]].split()) if j != 10],
              'item_kinds1.txt: 보급 마차 값만 0 → 500(정보창 구매가)')
        vm = VM(out, items); T = vm.T; P = vm.P
        slot = lambda k: vm.slots.get((T, U.SLOT[k]), 0)
        setslot = lambda k, x: vm.slots.__setitem__((T, U.SLOT[k]), x)
        vm.run('uis_init')
        check(slot('hasq') == 0 and slot('qty') == 1 and slot('init') == U.INIT_VERSION, '첫 진입 초기화')
        setslot('hasq', 1); vm.strs[U.QREG] = ''; setslot('cat', 0); vm.run('uis_count')
        check(vm.regs[0] == len(items) - sum(b - a for a, b in excl), f'빈 검색 레지스터는 검색 없음 {vm.regs[0]}')
        want_of = lambda cat, uq, q: [i for i in range(1, len(items)) if U.py_match(i, items[i][0], items[i][2], items[i][1], cat, uq, q, excl)]
        n_cases = 0
        for cat in range(len(U.CATS)):
            for uq in (0, 1):
                for q in ('', 'sword', 'HELM', 'zzzz_none'):
                    setslot('cat', cat); setslot('uniq', uq); vm.strs[U.QREG] = q; setslot('hasq', 1 if q else 0); setslot('page', 999)
                    vm.run('uis_count'); want = want_of(cat, uq, q)
                    check(vm.regs.get(0) == len(want) == slot('total'), f'결과 수 cat{cat} uniq{uq} "{q}": {vm.regs.get(0)} != {len(want)}')
                    check(slot('page') == max(0, (len(want) - 1) // U.PER), f'쪽 보정 cat{cat} uniq{uq} "{q}"')
                    n_cases += 1
        cnt = {c: len(want_of(c, 0, '')) for c in range(len(U.CATS))}
        check(cnt[0] == sum(cnt[c] for c in range(1, len(U.CATS))), f'분류 합계가 전체와 같음 {cnt}')
        ones = []      # 2차 U19-다: 생성된 uis_match가 고르는 값 1 아이템
        setslot('cat', 0); setslot('uniq', 0); vm.strs[U.QREG] = ''; setslot('hasq', 0)
        for i, it in enumerate(items):
            if it[3] == 1:
                vm.regs[0] = 0; vm.run('uis_match', i, 0); ones += [No['itm'][i]] * bool(vm.regs[0])
        check(ones == sorted({No['itm'][i] for c in range(len(U.CATS)) for i in want_of(c, 0, '') if items[i][3] == 1}) == ['itm_stones'], f'값 1 아이템은 돌만 남는다: {ones}')
        print(f'  조합 {n_cases}개, 분류별:', {U.CATS[c][0]: cnt[c] for c in cnt})

        # 가격
        temp = No['p'].index(U.TEMP_PARTY)
        for it in (want_of(1, 0, '')[0], want_of(12, 0, '')[0], 1500):
            vm.vars[vm.GE] = 77; vm.factor_calls = []
            vm.run('uis_price', it, 0)
            check(vm.regs[0] == max(1, items[it][3] * FACTOR // 100) and vm.regs[1] == FACTOR, f'가격 {it}: {vm.regs[0]}')
            for im in (IM.IMOD['lordly'], IM.IMOD['cracked'], IM.IMOD['masterwork'], IM.IMOD['rotten']):
                vm.run('uis_price', it, im)
                check(vm.regs[0] == max(1, items[it][3] * IM.IMODS[im][2] // 100 * FACTOR // 100), f'접두사 가격 {it}/{im}: {vm.regs[0]}')
            check(vm.factor_calls and all(c == temp for c in vm.factor_calls) and vm.vars[vm.GE] == 77, f'가격 계산 중 시세 대상 {vm.factor_calls} / 복원 {vm.vars[vm.GE]}')
        # 구매
        it = want_of(1, 0, '')[3]; unit = max(1, items[it][3] * FACTOR // 100)
        setslot('imod', 0); setslot('sel', it + 1); setslot('qty', 3); vm.gold[P] = unit * 3 + 5; vm.free = 10; vm.inv = {}
        vm.run('uis_buy')
        check(vm.inv.get(P) == [it] * 3 and vm.gold[P] == 5 and slot('res') == U.RES_OK and slot('res_total') == unit * 3, '구매 성공')
        vm.gold[P] = unit * 3 - 1; vm.inv = {}; vm.run('uis_buy')
        check(not vm.inv and vm.gold[P] == unit * 3 - 1 and slot('res') == U.RES_GOLD, '소지금 부족')
        vm.gold[P] = 10 ** 9; vm.free = 2; vm.run('uis_buy')
        check(not vm.inv and slot('res') == U.RES_SPACE, '빈칸 부족')
        setslot('sel', 0); setslot('res', 0); vm.run('uis_buy')
        check(not vm.inv and slot('res') == 0, '선택 없음')

        # 화면
        PL = read_lines(os.path.join(out, 'presentations.txt'))
        k = [i for i, x in enumerate(PL) if x.split()[:1] == [U.PRSNT]][0]
        check(PL[k].split()[3] == '4', '트리거 4개')
        trig = {float(PL[k + j].split()[0]): parse_block(PL[k + j].split(), 1)[0] for j in (1, 2, 3, 4)}
        mesh = {n: i for i, n in enumerate(x.split()[0] for x in read_lines(os.path.join(out, 'meshes.txt')) if x.startswith('mesh_'))}

        FRAME_AT = {(50, 678): 'rule', (36, 14): 'foot'}      # 수정 지시서 7 DSN-58: 공통 틀의 판(제목 아래 선, 하단 바 띠)의 자리

        def white():          # 흰 판 메시로 만든 겹침. 제목 아이콘도 메시 겹침이라 메시 번호로 가른다
            return [o for o in sorted(vm.overlays) if vm.overlays[o][0] == 'create_mesh_overlay' and vm.kinds[o][1] == mesh['mesh_white_plane']]

        def planes_of():      # 선택 강조 판(틀의 판은 뺀다)
            return [o for o in white() if vm.pos.get(o) not in FRAME_AT]

        def frame_of():       # 틀의 판: (이름, 자리, 크기, 색, 불투명도, 겹침 번호)
            return sorted((FRAME_AT[vm.pos[o]], vm.pos[o], vm.sizes.get(o), vm.colors.get(o), vm.alphas.get(o), o) for o in white() if vm.pos.get(o) in FRAME_AT)

        def draw():
            vm.overlays = {}; vm.next_ov = 0; vm.texts = {}; vm.colors = {}; vm.opened = []; vm.kinds = {}; vm.pos = {}; vm.sizes = {}; vm.alphas = {}
            vm.trig(trig[-60.0])
            cells = [o for o in sorted(vm.overlays) if vm.overlays[o][0] == 'cell']
            icons = [vm.overlays[o][1] for o in sorted(vm.overlays) if vm.overlays[o][0] == 'icon']
            return cells, icons

        setslot('cat', 1); setslot('uniq', 0); vm.strs[U.QREG] = ''; setslot('hasq', 0); vm.gold[P] = 100000; vm.free = 20
        want = want_of(1, 0, '')
        last = (len(want) - 1) // U.PER
        for page in (0, last):
            setslot('page', page); setslot('sel', 0)
            cells, icons = draw()
            page_items = want[page * U.PER:(page + 1) * U.PER]
            check(len(cells) == len(page_items) == slot('cells'), f'칸 수 쪽 {page}: {len(cells)} / {len(page_items)}')
            check(icons == page_items, f'칸 아이콘 쪽 {page}')
            check([vm.slots[(T, U.ITM + j)] for j in range(len(page_items))] == page_items, f'칸 아이템 슬롯 쪽 {page}')
            check(all(vm.overlays[c][1] == mesh['mesh_inv_slot'] for c in cells), '칸 모양')
            check(not any(c == U.SEL_PRICE for c in vm.colors.values()) and
                  not planes_of(), '선택 없을 때 강조 없음')
            prices = [o for o in vm.overlays if vm.overlays[o][0] == 'text' and vm.colors.get(o) == U.PRICE_COLOR]
            check(len(prices) == len(page_items), f'칸 안 가격 글자 수 쪽 {page}')
            texts = [t for kind, t in vm.overlays.values() if kind == 'text']
            check(f'{page + 1} / {last + 1} 쪽, 결과 {len(want)}개' in texts, f'쪽 글자 {page}')
            check(any('100000' in t for t in texts), '제목 소지금')
        # 칸 클릭 → 선택
        setslot('page', 0); cells, icons = draw()
        vm.trig(trig[-62.0], vm.slots[(T, U.OVC + 2)], 0)
        check(slot('sel') == want[2] + 1 and slot('qty') == 1 and vm.opened == [U.PRSNT], '칸 클릭 선택')
        cells, icons = draw()
        sel_price = [o for o, c in vm.colors.items() if c == U.SEL_PRICE and vm.overlays[o][0] == 'text']
        planes = planes_of()
        sel_cell = planes if len(planes) == 5 and sum(vm.colors.get(o) == U.FRAME_COLOR for o in planes) >= 4 else planes
        name_red = [o for o, c in vm.colors.items() if c == U.SEL_COLOR and vm.overlays[o][0] == 'text']
        check(len(sel_price) == 1 and len(sel_cell) == 5 and all(cells[2] < o < cells[3] for o in sel_cell) and len(name_red) == 1, f'선택 칸 강조 {len(sel_price)}/{sel_cell}/{len(name_red)}')
        check(icons.count(want[2]) == 2, '오른쪽 큰 아이콘')
        box = vm.slots[(T, U.OV['imodbox'])]
        allowed = [i for i in IM.SHOP_ORDER if IM.shop_allows(items[want[2]][0], items[want[2]][4], i)]
        check(vm.combo.get(box) == ['강화: ' + IM.label(i) for i in allowed], f'강화 콤보 {vm.combo.get(box)}')
        unit = max(1, items[want[2]][3] * FACTOR // 100)
        sum_ov = vm.slots[(T, U.OV['sum'])]
        check(vm.texts.get(sum_ov) == f'합계 {unit} 디나르', f'합계 글자 {vm.texts.get(sum_ov)}')
        # 수량 → 글자만 갱신
        vm.opened = []; vm.gold[P] = unit * 2 - 1
        vm.trig(trig[-62.0], vm.slots[(T, U.OV['qtybox'])], 4)
        after_ov = vm.slots[(T, U.OV['after'])]
        check(slot('qty') == 4 and vm.opened == [] and vm.texts.get(sum_ov) == f'합계 {unit * 4} 디나르', '수량 갱신')
        check(vm.texts.get(after_ov) == f'구매 후 소지금 {unit * 2 - 1 - unit * 4} 디나르' and vm.colors.get(after_ov) == U.ERR_COLOR, '부족 소지금 빨간색')
        vm.trig(trig[-62.0], vm.slots[(T, U.OV['qtybox'])], 0)
        check(slot('qty') == 1, '수량 하한 1')
        # 구매 버튼
        vm.gold[P] = 10 ** 6; vm.free = 20; vm.inv = {}; vm.opened = []
        vm.trig(trig[-62.0], vm.slots[(T, U.OV['buy'])], 0)
        check(vm.inv.get(P) == [want[2]] and vm.gold[P] == 10 ** 6 - unit and vm.opened == [U.PRSNT], '구매 버튼')
        draw()
        check(any(kind == 'text' and t.startswith('샀습니다: ') and f'1개, {unit} 디나르' in t for kind, t in vm.overlays.values()), '구매 결과 글자')
        # 강화 단계: 유형 x 허용 비트 조합마다 한 아이템씩, 콤보가 규칙과 같고 장비는 그 유형의 단계를 모두 가진다(비트 0인 장비 포함)
        combos, zero = {}, 0
        for i in want_of(0, 0, ''):
            combos.setdefault((items[i][0], items[i][4]), i)
        for (ty, mask), i in combos.items():
            setslot('sel', i + 1); setslot('imod', 0); setslot('res', 0); vm.combo = {}; draw()
            got = vm.combo.get(vm.slots[(T, U.OV['imodbox'])])
            exp = [j for j in IM.SHOP_ORDER if IM.shop_allows(ty, mask, j)]
            check(got == ['강화: ' + IM.label(j) for j in exp] and set(IM.STAGES.get(ty, ())) <= set(exp), f'강화 단계 {i}: {got}')
            check([vm.slots[(T, U.IMAP + j)] for j in range(len(exp))] == exp, f'강화 순번 {i}')
            zero += bool(ty in IM.STAGES and not mask & ~1)
            if ty not in IM.STAGES:
                check(len(exp) == 1 + bin(mask & ~1).count('1'), f'장비 아님 {i}')
        check(zero >= 14, f'허용 비트가 없는 장비 표본 {zero}')
        print(f'강화 단계: 유형 x 비트 조합 {len(combos)}개, 비트 없는 장비 유형 {zero}개')
        # 강화: 위엄 있는 투구를 골라 이름·가격·정보창·구매 확인
        helm = next(i for i in want_of(8, 0, '') if items[i][4] >> IM.IMOD['lordly'] & 1)
        setslot('cat', 8); setslot('page', want_of(8, 0, '').index(helm) // U.PER); setslot('sel', helm + 1); setslot('imod', 0); setslot('qty', 2)
        vm.combo = {}; draw(); box = vm.slots[(T, U.OV['imodbox'])]
        allowed = [i for i in IM.SHOP_ORDER if IM.shop_allows(items[helm][0], items[helm][4], i)]
        check(vm.combo[box] == ['강화: ' + IM.label(i) for i in allowed] and IM.IMOD['lordly'] in allowed, '투구 강화 콤보')
        vm.opened = []
        vm.trig(trig[-62.0], box, allowed.index(IM.IMOD['lordly']))
        check(slot('imod') == IM.IMOD['lordly'] and vm.opened == [U.PRSNT], '강화 고르기')
        draw()
        lunit = max(1, items[helm][3] * 1150 // 100 * FACTOR // 100)
        texts = [t for k_, t in vm.overlays.values() if k_ == 'text']
        check(f'위엄 있는 {items[helm][2]}' in texts and f'개당 {lunit} 디나르' in texts, f'강화 이름·가격 {lunit}')
        check(vm.texts.get(vm.slots[(T, U.OV['sum'])]) == f'합계 {lunit * 2} 디나르', '강화 합계')
        vm.details = []
        vm.trig(trig[-63.0], vm.slots[(T, U.OV['bigicon'])], 0); vm.trig(trig[-63.0], vm.slots[(T, U.OV['bigicon'])], 1)
        check(vm.details == [(helm, IM.IMOD['lordly'], FACTOR), None], f'강화 정보창 {vm.details}')
        vm.gold[P] = 10 ** 9; vm.free = 20; vm.added = []
        vm.trig(trig[-62.0], vm.slots[(T, U.OV['buy'])], 0)
        check(vm.added == [(helm, IM.IMOD['lordly'])] * 2 and vm.gold[P] == 10 ** 9 - lunit * 2 and slot('res_imod') == IM.IMOD['lordly'], '강화 구매')
        draw()
        check(any(k_ == 'text' and t.startswith(f'샀습니다: 위엄 있는 {items[helm][2]} 2개') for k_, t in vm.overlays.values()), '강화 구매 결과 글자')
        vm.trig(trig[-62.0], vm.slots[(T, U.OVC)], 0)
        check(slot('imod') == 0, '다른 칸을 고르면 강화 초기화')
        setslot('cat', 1); setslot('page', 0); setslot('sel', want[2] + 1); draw()
        # 마우스 올림
        vm.details = []
        vm.trig(trig[-63.0], vm.slots[(T, U.MSH + 5)], 0)
        vm.trig(trig[-63.0], vm.slots[(T, U.MSH + 5)], 1)
        vm.trig(trig[-63.0], vm.slots[(T, U.OVC + 6)], 0)
        check(vm.details == [(want[5], FACTOR), None, (want[6], FACTOR)], f'아이템 정보창 {vm.details}')
        # 분류·검색·쪽·닫기
        # 2차 R2-WC18: 선택(sel)은 이벤트 바로 앞에 넣고 바로 뒤에 본다. 분류·범위·검색은 비우고 쪽 넘김은 남긴다. 블록은 sel 0으로 끝난다
        k = want[2] + 1
        vm.opened = []; setslot('sel', k)
        vm.trig(trig[-62.0], vm.slots[(T, U.OV['cat'])], 9)
        check(slot('cat') == 9 and slot('page') == 0 and slot('res') == 0 and vm.opened == [U.PRSNT], '분류 이벤트')
        check(slot('sel') == 0, 'R2-WC18: 분류를 바꾸면 선택을 비운다'); setslot('sel', 0)
        draw()
        setslot('sel', k); vm.trig(trig[-62.0], vm.slots[(T, U.OV['next'])], 0); check(slot('page') == 1, '다음 쪽')
        check(slot('sel') == k, 'R2-WC18: 쪽 넘김은 선택을 남긴다(다음)'); setslot('sel', 0)
        draw()
        setslot('sel', k); vm.trig(trig[-62.0], vm.slots[(T, U.OV['prev'])], 0); check(slot('page') == 0, '이전 쪽')
        check(slot('sel') == k, 'R2-WC18: 쪽 넘김은 선택을 남긴다(이전)'); setslot('sel', 0)
        draw()
        check(vm.slots[(T, U.OV['prev'])] == -1, '첫 쪽에는 이전 쪽 버튼 없음')
        setslot('sel', k); vm.trig(trig[-62.0], vm.slots[(T, U.OV['uniq'])], 1)
        check(slot('uniq') == 1 and slot('sel') == 0, 'R2-WC18: 범위를 바꾸면 선택을 비운다'); setslot('sel', 0)
        vm.trig(trig[-62.0], vm.slots[(T, U.OV['uniq'])], 0); draw()      # 범위를 되돌린다(아래 이름 찾기는 범위 0이 전제)
        vm.strs[0] = 'mail'; vm.trig(trig[-62.0], vm.slots[(T, U.OV['box'])], 0)
        check(vm.strs[U.QREG] == 'mail' and slot('hasq') == 1, '검색 상자 입력 보관')
        setslot('sel', k); vm.trig(trig[-62.0], vm.slots[(T, U.OV['find'])], 0); vm.run('uis_count')
        check(slot('total') == len(want_of(9, 0, 'mail')), '이름 찾기')
        check(slot('sel') == 0, 'R2-WC18: 이름 찾기는 선택을 비운다'); setslot('sel', 0)
        draw()
        vm.strs[0] = ''; vm.trig(trig[-62.0], vm.slots[(T, U.OV['box'])], 0)
        check(slot('hasq') == 0, '빈 상자는 검색 없음')
        vm.strs[0] = 'mail'; vm.trig(trig[-62.0], vm.slots[(T, U.OV['box'])], 0)
        setslot('sel', k); vm.trig(trig[-62.0], vm.slots[(T, U.OV['clear'])], 0)
        check(slot('hasq') == 0 and vm.strs[U.QREG] == '', '지우기')
        check(slot('sel') == 0, 'R2-WC18: 검색 지우기는 선택을 비운다'); setslot('sel', 0)
        draw(); vm.closed = False; setslot('res', U.RES_OK)
        vm.trig(trig[-62.0], vm.slots[(T, U.OV['close'])], 0)
        check(vm.closed, '닫기')
        check(slot('res') == 0, 'UIS-C01: 닫은 뒤에도 결과 문구 슬롯이 남음')      # 최종 검수: 구매 뒤 닫고 다시 열면 결과 문구가 없어야 한다
        # 결과 없음
        vm.strs[U.QREG] = 'zzzz_none'; setslot('hasq', 1); cells, icons = draw()
        check(not cells and slot('cells') == 0 and any(t == '조건에 맞는 아이템이 없습니다' for k_, t in vm.overlays.values() if k_ == 'text'), '결과 없음 화면')

        print('3b. 진입 인자(분류 고정·할인, OSO 마구간·보급창고)')
        vm.strs[U.QREG] = ''; setslot('hasq', 0); setslot('uniq', 0)
        horses = want_of(11, 0, ''); food = [i for i in want_of(12, 0, '') if items[i][5]]
        for lock, want in ((U.LOCK_HORSE, horses), (U.LOCK_FOOD, food)):
            for cat in (0, 5):
                setslot('lock', lock); setslot('cat', cat); vm.run('uis_count')
                check(vm.regs[0] == len(want), f'고정 {lock} 분류 {cat}: {vm.regs[0]} != {len(want)}')
        check(len(food) > 0 and all(items[i][0] == 11 for i in food), f'식량 {len(food)}개(무역품 중 음식)')
        check(not any(items[i][3] == 0 and i != BT for c in range(len(U.CATS)) for i in want_of(c, 0, '')), '어느 분류에도 값 0 아이템 없음(보급 마차만 예외)')
        check(not any(items[i][3] == 1 and No['itm'][i] != 'itm_stones' for c in range(len(U.CATS)) for i in want_of(c, 0, '')), '어느 분류에도 값 1 아이템 없음(돌만 예외)')
        check(BT in food, '보급 마차가 보급창고(식량)에 나옴(2026-12-05 회귀)')
        setslot('disc', 0); vm.run('uis_price', BT, 0); check(vm.regs[0] == U.SPECIAL_PRICE['itm_baggage_train'] and vm.regs[1] == 100, f'보급 마차 값 {vm.regs[0]}, 정보창 계수 {vm.regs[1]}')
        setslot('disc', 10); vm.run('uis_price', BT, 0); check(vm.regs[0] == 450, f'보급 마차 할인 10% {vm.regs[0]}'); setslot('disc', 0)
        print(f'  식량 {len(food)}개')
        setslot('lock', U.LOCK_FOOD); setslot('cat', 0); setslot('page', 0); setslot('sel', 0); setslot('res', 0); cells, icons = draw()
        check(icons == food[:U.PER], '식량 고정 화면 칸')
        txts = [t for k_, t in vm.overlays.values() if k_ == 'text']
        check(any(t.startswith('식량 상점') for t in txts) and '분류: 식량 (고정)' in txts and vm.slots[(T, U.OV['cat'])] == -1
              and not vm.combo.get(-1), '고정이면 제목·고정 글자, 분류 콤보 없음')
        setslot('lock', U.LOCK_HORSE); draw(); txts = [t for k_, t in vm.overlays.values() if k_ == 'text']
        check(any(t.startswith('말 상점') for t in txts) and '분류: 말 (고정)' in txts, '말 상점 제목')
        h = horses[0]; vm.run('uis_price', h, 0); p0 = vm.regs[0]
        setslot('disc', 10); vm.run('uis_price', h, 0); check(vm.regs[0] == max(1, p0 * 90 // 100), f'할인 10% {vm.regs[0]} (원래 {p0})')
        draw(); txts = [t for k_, t in vm.overlays.values() if k_ == 'text']; check('결제 10% 할인' in txts, '할인 글자')
        setslot('sel', h + 1); setslot('qty', 2); vm.gold[P] = 10 ** 6; vm.free = 20; vm.inv = {}; vm.run('uis_buy')
        check(vm.gold[P] == 10 ** 6 - 2 * max(1, p0 * 90 // 100) and vm.inv.get(P) == [h, h], '할인가로 구매')
        # P16 지불 선택·말 값 상한
        draw(); check(vm.slots[(T, U.OV['pay'])] == -1, '인자 없으면 지불 버튼 없음')
        setslot('funds', 1); setslot('pay', 0); setslot('res', 0); draw(); tx = [t for k_, t in vm.overlays.values() if k_ == 'text']
        check('지불: 소지금' in tx and vm.slots[(T, U.OV['pay'])] != -1, '지불: 소지금')
        vm.opened = []; vm.trig(trig[-62.0], vm.slots[(T, U.OV['pay'])], 0); check(slot('pay') == 1 and vm.opened == [U.PRSNT], '지불 바꾸기')
        # OSO가 바꿀 두 스크립트를 자금 5천인 것처럼 바꿔 본다
        fund = {'v': 5000}; run0 = vm.run

        def run(name, *a):
            if name == 'uis_balance' and a[0] == 1:
                vm.regs[0] = fund['v']
            elif name == 'uis_pay' and a[0] == 1:
                vm.regs[0] = int(fund['v'] >= a[1]); fund['v'] -= a[1] * vm.regs[0]
            else:
                run0(name, *a)
        vm.run = run; unit = max(1, p0 * 90 // 100); fund['v'] = unit * 2 + 7; vm.gold[P] = 123; vm.inv = {}; vm.free = 20; setslot('qty', 2)
        draw(); tx = [t for k_, t in vm.overlays.values() if k_ == 'text']
        check(f'지불: 기사단 자금 {unit * 2 + 7} 디나르' in tx and '구매 후 기사단 자금 7 디나르' in vm.texts.values(), f'자금 글자 {vm.texts}')
        vm.run('uis_buy'); check(fund['v'] == 7 and vm.gold[P] == 123 and vm.inv[P] == [h, h] and slot('res') == U.RES_OK, '자금으로 구매')
        vm.run('uis_buy'); check(fund['v'] == 7 and len(vm.inv[P]) == 2 and slot('res') == U.RES_GOLD, '자금 부족')
        draw(); tx = [t for k_, t in vm.overlays.values() if k_ == 'text']; check('기사단 자금이 부족합니다' in tx and '소지금이 부족합니다' not in tx, '자금 부족 글자')
        vm.run = run0; setslot('pay', 0); vm.trig(trig[-62.0], vm.slots[(T, U.OV['pay'])], 0); check(slot('pay') == 1, '다시 바꾸기'); vm.trig(trig[-62.0], vm.slots[(T, U.OV['pay'])], 0); check(slot('pay') == 0, '소지금으로')
        vals = sorted({items[i][3] for i in horses}); mid = vals[len(vals) // 2]; setslot('cap', mid); vm.run('uis_count')
        check(vm.regs[0] == sum(items[i][3] <= mid for i in horses) < len(horses), f'말 값 상한 {mid}: {vm.regs[0]}')
        draw(); tx = [t for k_, t in vm.overlays.values() if k_ == 'text']; check(f'분류: 말 (고정, 값 {mid} 이하)' in tx and '분류: 말 (고정)' not in tx, '상한 글자')
        setslot('lock', U.LOCK_FOOD); vm.run('uis_count'); check(vm.regs[0] == len(food), '식량에는 상한 없음'); setslot('lock', U.LOCK_HORSE)
        # P17 무기고: 무기·방어구만, 분류 콤보는 그대로, 값 상한
        arms = lambda cat, cap: [i for i in want_of(cat, 0, '') if items[i][0] in U.ARMS_TYPES and (not cap or items[i][3] <= cap)]
        setslot('lock', U.LOCK_ARMS)
        for cat in range(len(U.CATS)):
            for cap in (0, 2000, 8000):
                setslot('cat', cat); setslot('cap', cap); vm.run('uis_count'); check(vm.regs[0] == len(arms(cat, cap)), f'무기고 분류 {cat} 상한 {cap}: {vm.regs[0]} != {len(arms(cat, cap))}')
        check(0 < len(arms(0, 2000)) < len(arms(0, 8000)) < len(arms(0, 0)) and not arms(11, 0) and not arms(12, 0), '무기고 상한별 수')
        print('  무기고', [len(arms(0, c)) for c in (2000, 8000, 0)])
        setslot('cat', 0); setslot('cap', 2000); setslot('page', 0); vm.combo = {}; draw(); tx = [t for k_, t in vm.overlays.values() if k_ == 'text']
        check(any(t.startswith('무기고') for t in tx) and '값 2000 이하' in tx and vm.slots[(T, U.OV['cat'])] != -1, '무기고 화면')
        setslot('cap', 0); draw(); check(not any('이하' in t for k_, t in vm.overlays.values() if k_ == 'text'), '상한 없으면 글자 없음')
        # 수정 지시서 5 UIS-C02: 무기고의 분류 콤보에는 아이템이 있을 수 없는 분류(말·무역품·책과 기타)가 없다. 고른 순번은 표로 분류 번호가 된다
        cat_ov = lambda: vm.slots[(T, U.OV['cat'])]  # noqa: E731
        setslot('cat', 0); vm.combo = {}; draw(); got = vm.combo.get(cat_ov(), [])
        arms_cats = getattr(U, 'ARMS_CATS', None)
        check(arms_cats == [j for j in range(len(U.CATS)) if arms(j, 0)], f'UIS-C02: 무기고 분류 표 {arms_cats}')
        check(len(got) == 11 and not {'말', '무역품', '책과 기타'} & set(got) and got == [U.CATS[j][0] for j in (arms_cats or [])], f'UIS-C02: 무기고 분류 콤보 {got}')
        for k, j in enumerate(arms_cats or []):
            vm.trig(trig[-62.0], cat_ov(), k); vm.run('uis_count')
            check(slot('cat') == j and vm.regs[0] == len(arms(j, 0)) > 0, f'UIS-C02: 무기고 콤보 {k}번 -> 분류 {slot("cat")}(기대 {j}), 결과 {vm.regs[0]}')
            vm.combo = {}; draw(); check(vm.vals.get(cat_ov()) == k, f'UIS-C02: 무기고 콤보에 보이는 순번 {vm.vals.get(cat_ov())}(기대 {k})')
        # 일반 상점은 그대로: 분류 14개, 고른 순번 = 분류 번호
        setslot('lock', 0); setslot('cat', 0); vm.combo = {}; draw()
        check(vm.combo.get(cat_ov()) == [c[0] for c in U.CATS], f'UIS-C02: 일반 상점 분류 콤보 {vm.combo.get(cat_ov())}')
        for k in (3, 11, 12, 13):
            vm.trig(trig[-62.0], cat_ov(), k); vm.run('uis_count'); check(slot('cat') == k and vm.regs[0] == len(want_of(k, 0, '')), f'UIS-C02: 일반 상점 콤보 {k}번 -> 분류 {slot("cat")}')
            vm.combo = {}; draw(); check(vm.vals.get(cat_ov()) == k, f'UIS-C02: 일반 상점 콤보에 보이는 순번 {vm.vals.get(cat_ov())}')
        # 수정 지시서 5 UIS-C03·C04: 합계가 32비트를 넘는 구매, 지불 실패
        setslot('cat', 1); setslot('page', 0); vm.run('uis_count'); it5 = want_of(1, 0, '')[0]; run0 = vm.run; pay = {'ok': 1, 'calls': []}

        def run5(name, *a):
            if name == 'uis_price':
                vm.regs[0] = pay['unit']; vm.regs[1] = 100
            elif name == 'uis_pay':
                pay['calls'].append(a[1]); vm.regs[0] = pay['ok']
                if pay['ok']:
                    vm.gold[P] -= a[1]
            else:
                run0(name, *a)
        vm.run = run5
        for unit, qty, gold, buys in ((1050000000, 100, 2000000000, False), (1050000000, 2, 2147483647, False), (20000000, 100, 2000000000, True), (20000001, 100, 2100000000, False), (500, 3, 1500, True), (500, 3, 1499, False)):
            pay.update(unit=unit, ok=1, calls=[]); setslot('sel', it5 + 1); setslot('qty', qty); setslot('imod', 0); setslot('res', 0); vm.gold[P] = gold; vm.free = 200; vm.inv = {}
            vm.run('uis_buy')
            if buys:
                check(vm.inv.get(P) == [it5] * qty and pay['calls'] == [unit * qty] and slot('res') == U.RES_OK and slot('res_total') == unit * qty, f'UIS-C03: 단가 {unit} x {qty}, 소지금 {gold}: 사지 못함({slot("res")})')
            else:
                check(not vm.inv and not pay['calls'] and vm.gold[P] == gold and slot('res') == U.RES_GOLD, f'UIS-C03: 단가 {unit} x {qty}, 소지금 {gold}: 결과 {slot("res")}, 지불 {pay["calls"]}, 인벤토리 {len(vm.inv.get(P, []))}')
        pay.update(unit=500, ok=0, calls=[]); setslot('qty', 3); setslot('res', 0); vm.gold[P] = 100000; vm.inv = {}; vm.run('uis_buy')
        check(pay['calls'] == [1500] and not vm.inv and slot('res') == U.RES_GOLD, f'UIS-C04: 지불 실패 뒤 결과 {slot("res")}(기대 {U.RES_GOLD}), 인벤토리 {vm.inv}')
        vm.run = run0; setslot('lock', U.LOCK_ARMS); setslot('sel', 0); setslot('res', 0); setslot('qty', 1)
        setslot('lock', U.LOCK_HORSE); setslot('cat', 11)
        setslot('funds', 1); setslot('pay', 1); setslot('cap', 5)
        # 캠프 진입은 인자를 되돌린다
        ML = read_lines(os.path.join(out, 'menus.txt')); ca = [i for i, x in enumerate(ML) if x.split()[:1] == [U.CAMP_ACTION]][0]
        toks = ML[ca + 1].split(); e = toks.index(U.ENTRY); cond, j = parse_block(toks, e + 1); cons, _ = parse_block(toks, j + 1)
        setslot('page', 3); setslot('sel', 5); vm.opened = []; vm.trig(cons)
        check(slot('funds') == slot('pay') == slot('cap') == 0 and slot('lock') == 0 and slot('disc') == 0 and slot('page') == 0 and slot('sel') == 0 and vm.opened == [U.PRSNT], '캠프 진입: 인자·쪽·선택 초기화')
        setslot('page', 3); setslot('res', U.RES_GOLD); vm.trig(cons); check(slot('page') == 3, '평소 진입은 쪽 유지(기존 동작)')
        check(slot('res') == 0, 'UIS-C01: 평소 캠프 진입에서 결과 문구 슬롯이 남음')
        vm.run('uis_price', h, 0); check(vm.regs[0] == p0, '캠프 진입 뒤 할인 없음')
        setslot('cat', 0); setslot('page', 0); setslot('sel', 0)

        print('3c. 배치와 문구(최종 검수 DSN-24·17·41)')
        # 상자 계산(게임 캡처 실측): 칸 [x, x + 84] x [y + 1, y + 83], 크기 없는 게임 버튼 [x - 69, x + 69] x [y - 2, y + 39],
        # 크기를 정한 버튼 [x - w/2, x + w/2] x [y, y + h], 글자 상자 [x, x + 200] x [y, y + 25], 콤보 [x - 159, x + 159] x [y + 3, y + 37],
        # 글자: 크기 1000에서 한글 18·빈칸 8·나머지 9, 줄 간격 18, 자리 y는 마지막 줄의 아래 끝. 아이템 그림: 가운데 기준, 크기 1000 = 82
        # 글자 폭은 넉넉하게 잡은 값이다(캡처에서 잰 긴 줄은 이 값의 0.78~0.82배). 구역·겹침은 넉넉한 값으로, 화면 밖 판정은 0.82배로 본다
        ZONE = (20, 360, 85, 190)
        gw = lambda t: sum(18 if ord(ch) > 127 else 8 if ch == ' ' else 9 for ch in t)

        tight = {}

        def boxes():
            out_ = []; tight.clear()
            for o in sorted(vm.overlays):
                if o not in vm.pos:
                    continue
                (x, y), sz, (made, arg, flags), txt_ = vm.pos[o], vm.sizes.get(o), vm.kinds[o], vm.overlays[o][1]
                if made == 'create_image_button_overlay':
                    out_.append((o, 'cell', None, (x, x + 84, y + 1, y + 83)))
                elif made == 'create_game_button_overlay':
                    out_.append((o, 'button', txt_, (x - sz[0] / 2, x + sz[0] / 2, y, y + sz[1]) if sz else (x - 69, x + 69, y - 2, y + 39)))
                elif made == 'create_simple_text_box_overlay':
                    out_.append((o, 'box', None, (x, x + 200, y, y + 25)))
                elif made == 'create_combo_label_overlay':
                    out_.append((o, 'combo', None, (x - 159, x + 159, y + 3, y + 37)))
                elif made == 'create_number_box_overlay':
                    out_.append((o, 'num', None, (x, x + 64, y, y + 25)))
                elif made == 'create_mesh_overlay_with_item_id':
                    h = (sz or (1000,))[0] * 0.041
                    if (sz or (0,))[0] >= 1000:
                        out_.append((o, 'image', None, (x - h, x + h, y - h, y + h)))
                elif made == 'create_mesh_overlay' and arg != mesh['mesh_white_plane']:
                    h = sz[0] / 10; out_.append((o, 'icon', None, (x, x + 0.7 * h, y, y + h)))
                elif made == 'create_text_overlay':
                    s_ = (sz or (1000,))[0] / 1000; lines = (txt_ or '').split('^'); w = max(gw(ln) for ln in lines) * s_
                    if x < 620 and s_ < 0.7:
                        continue                                # 칸 안의 가격 글자
                    x0 = x - w / 2 if flags & 16 else x
                    out_.append((o, 'text', txt_, (x0, x0 + w, y + 6 * s_, y + (18 * len(lines) + 1) * s_)))
                    tight[o] = (x - 0.41 * w, x + 0.41 * w) if flags & 16 else (x, x + 0.82 * w)
            return out_

        in_zone = lambda bx: [(k_, t, tuple(round(v_) for v_ in b)) for _, k_, t, b in bx if not (b[0] >= ZONE[1] or b[2] >= ZONE[3] or b[3] <= ZONE[2])]

        def clash(bx):
            it = [x for x in bx if x[1] != 'cell']
            return [(p[1], p[2], q[1], q[2]) for i, p in enumerate(it) for q in it[i + 1:]
                    if not (p[3][0] >= q[3][1] or q[3][0] >= p[3][1] or p[3][2] >= q[3][3] or q[3][2] >= p[3][3])]

        def shop(lock, sel=0, **kw):
            for k_, x in {**dict(lock=lock, cat=0, uniq=0, page=0, sel=sel, res=0, disc=0, funds=0, pay=0, cap=0, imod=0, qty=1, hasq=0), **kw}.items():
                setslot(k_, x)
            vm.strs[U.QREG] = ''; vm.gold[P] = 95724933; vm.free = 44
            cells, icons = draw()
            return cells, boxes()

        first = want_of(0, 0, '')[0]
        for label, lock, sel, kw, title in (('평소', 0, 0, {}, '전체 아이템 상점'), ('고른 상태', 0, first + 1, {}, '전체 아이템 상점'),
                                            ('말 상점', U.LOCK_HORSE, horses[0] + 1, dict(disc=10, funds=1), '말 상점'),
                                            ('식량 상점', U.LOCK_FOOD, food[0] + 1, dict(funds=1, pay=1), '식량 상점'),
                                            ('무기고', U.LOCK_ARMS, 0, dict(cap=2000, funds=1), '무기고')):
            cells, bx = shop(lock, sel, **kw)
            if kw.get('disc'):
                check(any('툴팁은 할인 전, 결제 단가' in x for _, x in vm.overlays.values() if isinstance(x, str)), 'F10 원가와 결제 단가 구분')
            check(not in_zone(bx), f'{label}: 알림 구역 침범 {in_zone(bx)[:4]}')
            check(not clash(bx), f'{label}: 겹침 {clash(bx)[:4]}')
            # 수정 지시서 7 DSN-58: 공통 틀(하단 바 띠 1개, 제목 아래 선 1개)을 글자·버튼보다 먼저 만든다. 하단 버튼(이전·다음·닫기) y 24와 쪽 표시는 띠(x 36~964, y 14~74) 안,
            # 선(y 678~680) 아래의 상자는 위 끝이 672 이하(선과 6 이상), 선 위의 것(제목·제목 아이콘)은 아래 끝이 680 이상, 띠 위의 것은 아래 끝이 74 이상
            fr = frame_of(); first_ = min(vm.overlays)
            check([f[:5] for f in fr] == [('foot', (36, 14), (46400, 3000), 0x2C2418, 0x70), ('rule', (50, 678), (45000, 100), 0x5A4630, 0x90)] and sorted(f[5] for f in fr) == [first_, first_ + 1],
                  f'{label}: DSN-58 틀(하단 바 띠 1개, 제목 아래 선 1개, 맨 먼저 만든다) {fr}')
            is_foot = lambda k_, t: (k_ == 'button' and t in ('이전', '다음', '닫기')) or (k_ == 'text' and ' 쪽, 결과 ' in (t or ''))      # noqa: E731
            foot = [(t, vm.pos[o], tuple(round(v_) for v_ in b)) for o, k_, t, b in bx if is_foot(k_, t)]
            check('닫기' in {t for t, _, _ in foot} and len([t for t, _, _ in foot if ' 쪽, 결과 ' in t]) == 1 and all(p[1] == 24 for t, p, _ in foot if ' 쪽, 결과 ' not in t)
                  and all(36 <= b[0] and b[1] <= 964 and 14 <= b[2] and b[3] <= 74 for _, _, b in foot), f'{label}: DSN-58 하단 버튼은 y 24, 쪽 표시와 함께 띠 안 {foot}')
            cross = [(k_, t, tuple(round(v_) for v_ in b)) for _, k_, t, b in bx if (b[2] < 680 and b[3] > 672) or (b[2] < 74 and b[3] > 14 and not is_foot(k_, t))]
            check(not cross, f'{label}: DSN-58 제목 아래 선(위아래 6)·하단 바 띠에 걸친 상자 {cross[:4]}')
            off = [(k_, t, tuple(round(v_) for v_ in b)) for o, k_, t, b in bx if tight.get(o, b)[0] < 0 or tight.get(o, b)[1] > 1000 or b[2] < 0 or b[3] > 750]
            check(not off, f'{label}: 화면 밖 {off[:4]}')
            tx = [t for _, k_, t, _ in bx if k_ == 'text']
            check(title in tx and not any('소지금' in t and '상점' in t for t in tx), f'{label}: 제목은 상점 이름만 {[t for t in tx if "상점" in t or "무기고" in t]}')
            gold = [b for _, k_, t, b in bx if k_ == 'text' and t == '소지금 95724933 디나르']
            panel = [b for _, k_, t, b in bx if b[0] >= 620 and k_ in ('text', 'button', 'image', 'combo', 'num') and t != '소지금 95724933 디나르' and b[2] < 630]      # 수정 지시서 7 DSN-58: 범위 콤보(아래 끝 638)는 머리 줄이다(앞 653, 기준 640)
            check(len(gold) == 1 and gold[0][0] >= 620 and all(gold[0][2] >= b[3] for b in panel), f'{label}: 소지금은 오른쪽 패널 맨 위 줄 {gold}')
            tb = [b for _, k_, t, b in bx if k_ == 'text' and t == title][0]
            ic = [b for _, k_, _, b in bx if k_ == 'icon']
            check(len(ic) == 1 and ic[0][1] <= tb[0] and ic[0][2] >= 660, f'{label}: 제목 왼쪽 아이콘 {ic}')
            check(U.PER == 35 and len(cells) == slot('cells') and min(vm.pos[c][1] + 1 for c in cells) >= 190, f'{label}: 격자 아래 끝 {min(vm.pos[c][1] + 1 for c in cells)}')
            if not lock:
                check(len(cells) == 35 and len({vm.pos[c][1] for c in cells}) == 5 and len({vm.pos[c][0] for c in cells}) == 7 and min(vm.pos[c][1] + 1 for c in cells) < 190 + 84,
                      f'{label}: 격자 7 x 5 = 35칸, 맨 아래 줄 {min(vm.pos[c][1] + 1 for c in cells)}')
            lbl = [b for _, k_, t, b in bx if k_ == 'text' and t == '이름 검색']
            box_ = [b for _, k_, _, b in bx if k_ == 'box']; fb = [b for _, k_, t, b in bx if k_ == 'button' and t == '이름 찾기']; cb = [b for _, k_, t, b in bx if k_ == 'button' and t == '검색 지우기']
            check(len(lbl) == len(box_) == len(fb) == len(cb) == 1 and lbl[0][1] <= box_[0][0] and box_[0][1] <= fb[0][0] and fb[0][1] <= cb[0][0]
                  and fb[0][2] == cb[0][2] and abs(box_[0][2] - fb[0][2]) <= 6, f'{label}: 검색 줄 = 이름 검색 | 입력칸 | 이름 찾기 | 검색 지우기')
            for t_, b in ((t, b) for _, k_, t, b in bx if k_ == 'button' and t in ('이름 찾기', '검색 지우기')):      # 버튼 글자 여백 각 10 이상
                h_ = b[3] - b[2]; m_ = (0.78 * (b[1] - b[0]) - sum(17 if ord(ch) > 127 else 12 if ch == ' ' else 10 for ch in t_) * h_ / 38) / 2
                check(m_ >= 10, f'{label}: {t_} 여백 {m_:.1f}')
            if sel:
                img = [b for _, k_, _, b in bx if k_ == 'image'][0]; kind = [b for _, k_, t, b in bx if k_ == 'text' and t.startswith('종류: ')][0]
                check(img[2] - kind[3] >= 8, f'{label}: 큰 그림과 종류 줄 사이 {img[2] - kind[3]:.1f}(DSN-17)')
                check('강화(접두사): 큰 아이콘에 마우스를 올리면^접두사 능력치가 나옵니다.' in tx, f'{label}: 강화 안내 문장')
                check(vm.texts.get(vm.slots[(T, U.OV['free'])]) == '소지품 빈칸 44칸', f"{label}: 빈칸 글자 {vm.texts.get(vm.slots[(T, U.OV['free'])])}")
                check(vm.texts.get(vm.slots[(T, U.OV['after'])], '').startswith('구매 후 '), f'{label}: 구매 후 줄')
        setslot('lock', 0); setslot('funds', 0); setslot('pay', 0); setslot('cap', 0); setslot('disc', 0); setslot('sel', 0); setslot('page', 1); draw()
        bt = [t for k_, t in vm.overlays.values() if k_ == 'create_game_button_overlay']
        check('이전' in bt and '다음' in bt and '이전 쪽' not in bt and '다음 쪽' not in bt, f'쪽 넘김 버튼 이름 {bt}')
        by_ = {vm.overlays[o][1]: vm.pos[o] for o in vm.overlays if vm.overlays[o][0] == 'create_game_button_overlay' and vm.overlays[o][1] in ('이전', '다음', '닫기')}
        check(by_ == {'이전': (110, 24), '다음': (550, 24), '닫기': (U.PANEL_X, 24)}, f'DSN-58 하단 버튼 자리(수정 지시서 7. 앞 y 42) {by_}')
        T_ = dict(U.TEXTS)
        check(not [k_ for k_, v_ in U.TEXTS if '인벤토리' in v_ or '빈 칸' in v_] and T_['no_space'] == '{!}소지품 빈칸이 부족합니다' and T_['free'] == '{!}소지품 빈칸 {reg9}칸', '문구에 인벤토리·빈 칸이 없다(DSN-41)')
        check(T_['search_hint'] == '{!}이름 검색' and T_['clear'] == '{!}검색 지우기' and [T_[k_] for k_ in ('title', 'title1', 'title2')] == ['{!}전체 아이템 상점', '{!}말 상점', '{!}식량 상점'], '검색·제목 문구')
        setslot('page', 0)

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
        print('  로그:', {k: log[k] for k in ('items', 'scripts', 'camp_action_options', 'qstr', 'per_page')})
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    print('결과:', '통과' if not fails else f'실패 {len(fails)}건')
    sys.exit(1 if fails else 0)


if __name__ == '__main__':
    main()
