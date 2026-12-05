"""DFES 구간 확장(빌드 18단계, docs/dfes/DFES_01_DESIGN.md 3절).

왕국은 세력 14·15 ~ 20 구간, 영주는 OMCS가 넓힌 병종 구간으로만 식별된다. 여기에 DFES 국가(세력 25~43, 세력 슬롯 300 = 1)와
그 영주(가신 V0~, 중립 영웅 300~318, 병종 슬롯 2 = 2)를 끼운다. 모든 사용처는 dfes_ranges.json과 대조한다.
"""
import json
import os
import re

from wbfmt import read_lines, write_lines, parse_block, block_tokens, TAG_SHIFT, IDX_MASK
from port_items import OPC, PortError, op_name
import omcs_ranges as RG

HERE = os.path.dirname(os.path.abspath(__file__))
LIST = os.path.join(HERE, 'dfes_ranges.json')
NEG, OR = RG.NEG, RG.OR
TRP, FAC = 5 << TAG_SHIFT, 6 << TAG_SHIFT
PSF, K1, KEND, F0, F1, SLOT = 14, 15, 20, 25, 44, 300      # 세력 번호: 플레이어 왕국, 왕국 1, 왕국 끝, DFES 구간
H0, H1 = 300, 319                                            # 중립 영웅
C0, N_CMD, V0, N_V = 3124, 60, 3189, 52
GAP, N_ALL = V0 - (C0 + N_CMD), N_V + (H1 - H0)              # 순회 추가분: 가신 52 + 영웅 19
op = lambda name, *a: [OPC[name], list(a)]  # noqa: E731
# 건드리지 않는 레코드(정규식, 사유)
SKIP = [
    (r'scripts\|(game_start|game_quick_start|initialize_faction_troop_types\w*)$', '새 게임 초기화'),
    (r'scripts\|(spawn_quick_battle_army|game_receive_network_message|multiplayer_\w+|get_page_no_of_troop_tree\w*)$', '멀티·사용자 전투·병종 트리'),
    (r'scripts\|(activate_player_faction|agent_troop_get_banner_mesh|get_next_active_kingdom)$', '원본 다섯 왕국의 깃발·플레이어 왕국 수립'),
    (r'scripts\|(update_tavern_travellers|get_dynamic_quest)$', '퀘스트·여행자 무작위 선택'),
    (r'scripts\|(lord_find_alternative_faction|indict_lord_for_treason|cf_random_political_event|get_kingdom_lady_social_determinants|start_wedding_cutscene)$', 'A118 망명·구혼(D6)'),
    (r'simple_triggers\|(9|52|105|127|129|131|185)$', '원본 왕국 전용 사기·초대·기사단·망명'),
    (r'triggers\|12$', 'A118 망명'),
    (r'menus\|menu_(camp_cheat|camp_balance|bandit_lair|morale_report|faction_relations_report|victory_progress_report|faction_orders)\b', '치트·고정 문구 메뉴(D5)'),
    (r'presentations\|prsnt_(game_|multiplayer_|retirement|faction_troop_trees|relations_with_factions|faction_relations_report)', '고정 자리 화면(D5)'),
    (r'conversation\|dlga_(pretender|lord_husband_auto_recruit|lord_request_mission_ask|minstrel_courtship|companion_embassy)', '왕위 요구자·구혼·퀘스트'),
    (r'mission_templates\|', '산적 소굴'),
]


def fv(a):
    return a & IDX_MASK if a > 0 and a >> TAG_SHIFT == 6 else None


def fac_loop(o, why):
    n = op_name(o[0])
    return not why and n in ('try_for_range', 'try_for_range_backwards') and fv(o[1][1]) in (PSF, K1) and fv(o[1][2]) == KEND


def fac_test(o, why):
    return not why and op_name(o[0]) == 'is_between' and fv(o[1][1]) in (PSF, K1) and fv(o[1][2]) == KEND


def clauses(ops, i):
    j = i
    while ops[j][0] & OR and j + 1 < len(ops):
        j += 1
    return j


def cnf(terms, hit, alt):
    """or: 사슬을 논리곱 표준형으로. alt(조건) → 그 조건을 대신하는 절 목록(절 = or로 묶인 조건)."""
    out = [[]]
    for t in terms:
        new = alt(t) if hit(t) else [[[t[0] & ~OR, t[1]]]]
        out = [c + v for c in out for v in new]
    return [[t[0] | (OR if k < len(c) - 1 else 0), t[1]] for c in out for k, t in enumerate(c)]


def fac_alt(t):
    x, neg = t[1][0], t[0] & NEG
    A = [t[0] & ~OR, t[1]]
    R = [OPC['is_between'] | neg, [x, FAC | F0, FAC | F1]]
    S = [OPC['faction_slot_eq'] | neg, [x, SLOT, 1]]
    # 부정: not A and (not R or not S). 긍정: (A or R) and (A or S)
    return [[A], [R, S]] if neg else [[A, R], [A, S]]


def src_ok(o):
    """DFES 이전 단계가 만든 자기 구간 스크립트는 지휘관만 봐야 한다."""
    return o.split('|')[1].startswith(('omcs_', 'oso_'))


class Conv:
    def __init__(self):
        self.rows = []

    def note(self, where, act, o, why=''):
        def show(a):
            t = a >> TAG_SHIFT if a > 0 else 0
            return 'l' if t == 17 else f'{t}:{a & IDX_MASK}' if t else str(a)
        self.rows.append([where, act, ' '.join([op_name(o[0])] + [show(a) for a in o[1]]), why])

    # ------------------------------------------------ 영주(OMCS가 만든 모양)
    @staticmethod
    def head(ops, i):
        """순회 머리 [try_for_range, try_begin, ge X b, val_add X k, end_try, or:!ge X C0, 슬롯 2]이면 b."""
        if i + 6 >= len(ops) or op_name(ops[i][0]) not in ('try_for_range', 'try_for_range_backwards'):
            return None
        x = ops[i][1][0]
        n = [op_name(ops[i + k][0]) for k in range(1, 7)]
        if n != ['try_begin', 'ge', 'val_add', 'end_try', 'ge', 'troop_slot_eq'] or ops[i + 5] != [OPC['ge'] | NEG | OR, [x, TRP | C0]] or ops[i + 6][1] != [x, 2, 2]:
            return None
        b = ops[i + 2][1][1] & IDX_MASK
        return b if ops[i + 2][1][0] == x and ops[i + 3][1] == [x, C0 - b] else None

    def troops(self, where, ops):
        out, i, ch, bump = [], 0, False, {}
        for k, o in enumerate(ops):      # 끝을 변수에 담은 순회: 그 대입을 늘린다
            if self.head(ops, k) is not None and o[1][2] >> TAG_SHIFT == 17:
                j = next((q for q in range(k - 1, -1, -1) if ops[q][1][:1] == [o[1][2]] and op_name(ops[q][0]) in ('assign', 'store_add')), None)
                if j is None:
                    raise PortError(f'{where}: 순회 끝 대입을 찾지 못함')
                bump[j] = 2 if op_name(ops[j][0]) == 'store_add' else 1
        lords = lambda t: op_name(t[0]) == 'is_between' and t[1][1] >> TAG_SHIFT == 5 and t[1][1] & IDX_MASK in (504, 505, 525, 530)  # noqa: E731
        while i < len(ops):
            o = ops[i]
            b = self.head(ops, i)
            if b is not None:
                x, a, e = o[1]
                zero = a >> TAG_SHIFT != 5      # 0부터 도는 순회는 영웅을 이미 지난다
                out += [[o[0], [x, a, e if e >> TAG_SHIFT == 17 else e + (N_V if zero else N_ALL)]], ops[i + 1], ops[i + 2], ops[i + 3],
                        op('try_begin'), op('ge', x, TRP | (C0 + N_CMD)), op('val_add', x, GAP),
                        op('try_begin'), op('ge', x, TRP | (V0 + N_V)), op('val_sub', x, V0 + N_V - H0), op('end_try'), op('end_try'),
                        ops[i + 4], ops[i + 5], ops[i + 6]]
                if not zero:
                    out += [[OPC['ge'] | OR, [x, TRP | H1]], op('troop_slot_eq', x, 2, 2)]
                elif e >> TAG_SHIFT == 17:
                    raise PortError(f'{where}: 0부터 도는 순회의 끝이 변수')
                self.note(where, 'lord_loop', o)
                i += 7
                ch = True
                continue
            if i in bump:
                a = list(o[1])
                a[bump[i]] += N_ALL
                out.append([o[0], a])
                i += 1
                continue
            j = clauses(ops, i)
            cl = ops[i:j + 1]
            c = [t for t in cl if op_name(t[0]) == 'is_between' and t[1][1:] == [TRP | C0, TRP | (C0 + N_CMD)]]
            if c and not src_ok(where):
                t = c[0]
                x, neg = t[1][0], t[0] & NEG
                V = [OPC['is_between'] | neg, [x, TRP | V0, TRP | (V0 + N_V)]]
                H = [OPC['is_between'] | neg, [x, TRP | H0, TRP | H1]]
                is_s = lambda q: op_name(q[0]) == 'troop_slot_eq' and q[1] == [x, 2, 2]  # noqa: E731
                nx = ops[j + 1:clauses(ops, j + 1) + 1] if j + 1 < len(ops) else []
                if not neg and any(lords(q) and q[1][0] == x for q in cl):
                    act = any(is_s(q) and not q[0] & NEG for q in nx)
                    out += [[q[0] | OR, q[1]] for q in [V] + ([H] if act else [])] + cl
                    self.note(where, 'lord_test' if act else 'lord_test_active', t)
                    i, ch = j + 1, True
                    continue
                s_here = any(is_s(q) for q in cl)
                prev = out[-1] if out else None
                if neg and (s_here or (prev and lords(prev) and prev[0] & NEG and prev[1][0] == x)):
                    out += cl
                    for Z in [V] + ([H] if s_here else []):
                        out += [[q[0], Z[1]] if q is t else q for q in cl]
                    self.note(where, 'lord_not' if s_here else 'lord_not_active', t)
                    i, ch = j + 1, True
                    continue
                self.note(where, 'skip', t, 'OMCS 지휘관만 가리킴')
            out += cl
            i = j + 1
        return out, ch

    # ------------------------------------------------ 세력
    def factions(self, where, ops):
        base = '|'.join(where.split('|')[:2])
        why = next((w for rx, w in SKIP if re.match(rx, base)), None)
        for o in ops:
            if any(fv(a) == KEND for a in o[1]) and not fac_loop(o, why) and not fac_test(o, why):
                self.note(where, 'skip', o, why or '값·끝 표식')
        out, i, ch, stack = [], 0, False, []
        while i < len(ops):
            o = ops[i]
            n = op_name(o[0])
            if fac_loop(o, why):
                x, a, _ = o[1]
                fix = n == 'try_for_range' and RG.Ranges.read_after(None, ops, i, x)
                out += [[o[0], [x, a, FAC | (KEND + F1 - F0)]], op('try_begin'), op('ge', x, FAC | KEND), op('val_add', x, F0 - KEND), op('end_try'),
                        [OPC['ge'] | NEG | OR, [x, FAC | F0]], op('faction_slot_eq', x, SLOT, 1)]
                stack.append(x if fix else None)
                self.note(where, 'fac_loop', o)
                i, ch = i + 1, True
                continue
            j = clauses(ops, i)
            cl = ops[i:j + 1]
            if any(fac_test(t, why) for t in cl):
                for t in cl:
                    if fac_test(t, why):
                        self.note(where, 'fac_test', t)
                out += cnf(cl, lambda t: fac_test(t, why), fac_alt)
                ch = True
            else:
                out += cl
            for t in cl:
                m = op_name(t[0])
                if m.startswith('try_'):
                    stack.append(None)
                elif m == 'end_try':
                    f = stack.pop()
                    if f:
                        out.append(op('assign', f, FAC | (KEND - 1)))
            # 배열 자리: (store_add X Y 기준, val_sub X 14) 또는 (store_sub X Y 14, val_add X 기준)
            o = cl[-1]
            n = op_name(o[0])
            if len(cl) == 1 and n in ('val_sub', 'val_add'):
                x, b = o[1][0], None
                prev = next((q for q in reversed(ops[max(0, i - 4):i]) if q[1][:1] == [x]), None)
                m = op_name(prev[0]) if prev else ''
                if n == 'val_sub' and o[1][1] == FAC | PSF and m == 'store_add' and prev[1][2] in (120, 130, 140):
                    b = prev[1][2]
                if n == 'val_add' and o[1][1] in (120, 130, 140, 350) and m == 'store_sub' and prev[1][2] == FAC | PSF:
                    b = o[1][1]
                if b:
                    out += [op('try_begin'), op('ge', x, b + F0 - PSF), op('val_add', x, 1000 if b == 350 else b * 20), op('end_try')]
                    self.note(where, 'array', o)
                    ch = True
            i = j + 1
        return out, ch

    def block(self, where, ops):
        a, c1 = self.troops(where, ops)
        b, c2 = self.factions(where, a)
        return (b if c1 or c2 else ops), c1 or c2


def convert(src, out, update=False):
    """src의 연산 블록을 바꿔 out에 쓴다. 사용처를 dfes_ranges.json과 비교한다."""
    C, cache, changed = Conv(), {}, {}
    for f, k, name, kind, n_opt in RG.lines_of(src):
        if f not in cache:
            cache[f] = read_lines(os.path.join(src, f + '.txt'))
        ln = cache[f][k]
        t = ln.split()
        parts, last, hit = [], 0, False
        for bi, (s, e) in enumerate(RG.spans(kind, t, n_opt)):
            ops, _ = parse_block(t, s)
            new, ch = C.block(f'{f}|{name}|{bi}', ops)
            parts += t[last:s] + (block_tokens(new) if ch else t[s:e])
            last = e
            hit |= ch
        if hit:
            parts += t[last:]
            lead = ln[:len(ln) - len(ln.lstrip(' '))]
            cache[f][k] = lead + ' '.join(parts) + (' ' if ln.endswith(' ') else '')
            changed.setdefault(f, []).append(name)
    if update:
        with open(LIST, 'w', encoding='utf-8', newline='\n') as fo:
            fo.write('[\n' + ',\n'.join(json.dumps(r, ensure_ascii=False) for r in C.rows) + '\n]\n')
    with open(LIST, encoding='utf-8') as fi:
        want = json.load(fi)
    if want != C.rows:
        raise PortError(f'사용처가 목록(dfes_ranges.json)과 다르다: {len(want)} / {len(C.rows)}건 {[(a, b) for a, b in zip(want, C.rows) if a != b][:2]}')
    for f in changed:
        write_lines(os.path.join(out, f + '.txt'), cache[f])
    return C.rows, changed
