"""OMCS 영주 구간 확장(빌드 17단계, docs/omcs/OMCS_03_RANGES.md).

원본 영주는 병종 번호 연속 구간(동료 505 ~ 왕위 요구자 634)으로만 식별된다. 병종 목록 끝의 지휘관(C0 ~ C0+59)을 이 구간의 순회와 판정에 끼운다.
원본에 보이는 것은 임명된 영주(병종 슬롯 2 = 2)뿐이다(P22 D1). 이긴 부대 선두 같은 일부 판정은 지휘관 전부(D2, ACTIVE).

- 순회  try_for_range X a b  ->  try_for_range X a b+60, X >= b이면 X += C0 - b, X >= C0이고 슬롯 2가 2가 아니면 다음 회차.
  순회 변수를 안에서 바꿔도 회차가 그대로라는 실측(P22 S2)에 기대므로 새 지역 변수가 없다.
- 판정  is_between X a b  ->  A or (C and 슬롯 2 = 2). or: 사슬과 부정은 논리곱 표준형으로 펼쳐 새 분기·변수 없이 조건만 늘린다.
- 모든 사용처는 omcs_ranges.json에 (자리, 처리, 사유)로 적혀 있고, 다르면 멈춘다.
"""
import json
import os
import re

from wbfmt import read_lines, write_lines, load_names, parse_block, block_tokens, TAG_SHIFT, IDX_MASK
from port_items import OPC, PortError, op_name

HERE = os.path.dirname(os.path.abspath(__file__))
LIST = os.path.join(HERE, 'omcs_ranges.json')
NEG, OR, TRP = 0x80000000, 0x40000000, 5 << TAG_SHIFT
N_CMD = 60
NPC, KHPB, K1L, KNT, PRET, WIFE, HEND = ('trp_npc_adonja', 'trp_kingdom_heroes_including_player_begin', 'trp_kingdom_1_lord', 'trp_knight_1_1',
                                         'trp_kingdom_1_pretender', 'trp_knight_1_1_wife', 'trp_heroes_end')
BOUNDS = (NPC, KHPB, K1L, KNT, PRET, WIFE, HEND)
EXPECT = {NPC: 505, KHPB: 504, K1L: 525, KNT: 530, PRET: 630, WIFE: 635, HEND: 736}      # 2026-11-30 실측. 다르면 멈춘다
LOOP_PAIRS = {(NPC, WIFE), (NPC, HEND), (KHPB, WIFE), (K1L, WIFE), (KNT, HEND), (NPC, PRET), ('0', WIFE)}
TEST_PAIRS = {(NPC, WIFE), (NPC, HEND), (KHPB, WIFE), (KNT, HEND)}
LORD_ONLY = (KNT, PRET)
# 레코드 단위 제외(정규식, 사유). 위에서부터 맞는 첫 줄
SKIP = [
    (r'scripts\|(game_start|initialize_\w+)$', '새 게임 초기화(지휘관은 omcs_init이 초기화)'),
    (r'scripts\|(indict_lord_for_treason|cf_random_political_event|lord_find_alternative_faction|rebellion_arguments)$', 'A118 망명·반역'),
    (r'simple_triggers\|(38|131|185)$', 'A118 망명·정치 이탈'),
    (r'triggers\|12$', 'A118 망명'),
    (r'scripts\|(courtship_\w+|assign_troop_love_interests|npc_decision_checklist_male_guardian_assess_suitor|npc_decision_checklist_marry_female_pc|start_wedding_cutscene|get_kingdom_lady_social_determinants)$', 'A118 구혼·결혼'),
    (r'menus\|menu_(testers_cheat|camp_horsemen_apocalypse|camp_balance|camp_quests35)', '시험·치트 메뉴'),
    (r'scripts\|get_rumor_to_s61$', '번호 나눗셈으로 인물을 고르는 소문'),
    (r'simple_triggers\|130$', '영주 슬롯 2를 2로 되돌리는 트리거(임명하지 않은 지휘관까지 영주가 됨)'),
]
SKIP_AT = {'simple_triggers|102': {'loops': 1, 'why': 'A118 망명 예정 영주의 바깥 순회'}}      # 앞에서 n개 순회만 제외
ACTIVE = [r'scripts\|game_event_simulate_battle$', r'scripts\|agent_reassign_team$', r'mission_templates\|']   # 지휘관 전부를 보는 판정
LORD_ONLY_OK = [r'presentations\|prsnt_set_vassal_title$', r'scripts\|game_get_troop_note$']
NEARBY = 'scripts|party_calculate_and_set_nearby_friend_enemy_follower_strengths'            # wife + 1까지 돌며 마지막을 플레이어로 쓰는 순회

op = lambda name, *a: [OPC[name], list(a)]  # noqa: E731


# ------------------------------------------------------------------ 파일의 연산 블록
def spans(f, toks, n_opt=None):
    """한 줄의 블록 구간 [(시작, 끝)]."""
    out = []
    if f == 'scripts':
        _, e = parse_block(toks, 0); out.append((0, e))
    elif f == 'conversation':
        _, i = parse_block(toks, 3); out.append((3, i)); _, j = parse_block(toks, i + 2); out.append((i + 2, j))
    elif f == 'menu_head':
        _, j = parse_block(toks, 4); out.append((4, j))
    elif f == 'menu_opts':
        q = 0
        for _ in range(n_opt):
            s = q + 1; _, q = parse_block(toks, s); out.append((s, q)); q += 1; s = q; _, q = parse_block(toks, s); out.append((s, q)); q += 1
    else:
        p = {'simple_triggers': 1, 'presentations': 1, 'triggers': 3, 'mission_templates': 3}[f]
        while p < len(toks):
            _, e = parse_block(toks, p); out.append((p, e)); p = e
    return out


def lines_of(d):
    """모듈의 연산 줄 (파일, 줄 번호, 이름, 구간 종류, 선택지 수)."""
    rd = lambda f: read_lines(os.path.join(d, f + '.txt'))  # noqa: E731
    L = rd('scripts')
    for k in range(2, len(L) - 1):
        t = L[k].split()
        if len(t) == 2 and t[1] == '-1':
            yield 'scripts', k + 1, t[0], 'scripts', None
    L = rd('conversation')
    for k in range(2, len(L)):
        t = L[k].split()
        if t and t[0].startswith('dlga_'):
            yield 'conversation', k, t[0], 'conversation', None
    L = rd('menus')
    for k, x in enumerate(L):
        if x.startswith('menu_'):
            t = x.split(); _, j = parse_block(t, 4); yield 'menus', k, t[0], 'menu_head', None
            if int(t[j]):
                yield 'menus', k + 1, t[0] + ':opts', 'menu_opts', int(t[j])
    for f in ('simple_triggers', 'triggers'):
        L = rd(f)
        for n in range(int(L[1].strip())):
            yield f, 2 + n, str(n), f, None
    L = rd('mission_templates'); i = 0
    while i < len(L):
        if L[i].startswith('mst_'):
            n = int(L[i + 3].split()[0]); c = i + 3 if n == 0 else i + 3 + n; nt = int(L[c].split()[1]) if n == 0 else int(L[c].strip())
            for j in range(nt):
                yield 'mission_templates', c + 1 + j, f'{L[i].split()[0]}:{j}', 'mission_templates', None
            i = c + nt
        i += 1
    L = rd('presentations'); i = 2
    while i < len(L):
        if L[i].startswith('prsnt_'):
            h = L[i].split(); n = int(h[3])
            for j in range(n):
                yield 'presentations', i + 1 + j, h[0], 'presentations', None
            i += n
        i += 1


# ------------------------------------------------------------------ 분류
class Ranges:
    def __init__(self, names, c0):
        self.ix = {n: i for i, n in enumerate(names['trp'])}; self.c0 = c0
        for b, v in EXPECT.items():
            if self.ix[b] != v:
                raise PortError(f'{b} 번호 {self.ix[b]}(기대 {v}): 영주 구간이 바뀌었다')
        self.val = {TRP | self.ix[b]: b for b in BOUNDS}
        self.rows = []

    def nm(self, a):
        return self.val.get(a, str(a) if a >> TAG_SHIFT == 0 else '?')

    def sig(self, o):
        n = op_name(o[0]); pre = ('!' if o[0] & NEG else '') + ('or:' if o[0] & OR else '')
        show = lambda a: self.val[a] if a in self.val else f':l{a & IDX_MASK}' if a >> TAG_SHIFT == 17 else 'V' if a >> TAG_SHIFT == 2 else str(a)  # noqa: E731
        return ' '.join([pre + n] + [show(a) for a in o[1]])

    def classify(self, where, ops, i, st):
        """(처리, 사유). 처리: loop·loop_var·nearby·test·test_active·end(끝 변수 대입)·skip."""
        o = ops[i]; n = op_name(o[0]); a = o[1]
        rec = where.split('|'); base = f'{rec[0]}|{rec[1]}'
        why = next((w for rx, w in SKIP if re.match(rx, base)), None)
        if n in ('try_for_range', 'try_for_range_backwards'):
            p = (self.nm(a[1]), self.nm(a[2])); st['loops'] = st.get('loops', 0) + 1
            if base == NEARBY:
                return 'nearby', '끝 + 1을 플레이어로 쓰는 순회'
            lim = SKIP_AT.get(base)
            if why is None and lim and st['loops'] <= lim['loops']:
                why = lim['why']
            end = a[2]
            varend = end >> TAG_SHIFT == 17 and p[0] == NPC and self.end_const(ops, i, end) is not None
            if p in LOOP_PAIRS or (p == LORD_ONLY and any(re.match(rx, base) for rx in LORD_ONLY_OK)):
                return ('skip', why) if why else ('loop', '영주 순회')
            if varend:
                return ('skip', why) if why else ('loop_var', '끝을 변수에 담은 영주 순회')
            return 'skip', why or self.pair_reason(p)
        if n == 'is_between':
            p = (self.nm(a[1]), self.nm(a[2]))
            if p in TEST_PAIRS or (p == LORD_ONLY and any(re.match(rx, base) for rx in LORD_ONLY_OK)):
                if why:
                    return 'skip', why
                return ('test_active', '이긴 부대 선두·전투 중 영웅 판정(지휘관 전부)') if any(re.match(rx, base) for rx in ACTIVE) else ('test', '영주 판정')
            return 'skip', why or self.pair_reason(p)
        if n == 'assign' and a[1] >> TAG_SHIFT == 5 and self.nm(a[1]) in (WIFE, HEND) and a[0] >> TAG_SHIFT == 17 and self.is_end_of_loop(ops, i, a[0]):
            return ('skip', why) if why else ('end', '순회 끝 값')
        if n == 'store_add' and base == NEARBY:
            return 'nearby', '끝 + 1을 플레이어로 쓰는 순회의 끝 값'
        why2 = {'store_sub': '번호 차(동료 문자열·업적·지역 배열)', 'val_sub': '번호 차', 'val_add': '번호 더하기', 'store_random_in_range': '무작위 뽑기: 원본 인물만',
                'eq': '특정 인물', 'ge': '이상 비교(지휘관도 참)', 'assign': '값 대입'}.get(n)
        if n.endswith('_slot_ge') or n.endswith('_slot_eq'):
            why2 = '슬롯 값 비교(이상 비교는 지휘관도 참)'
        return 'skip', why or why2 or '특정 인물을 가리킴'

    def pair_reason(self, p):
        a, b = p
        if p == LORD_ONLY:
            return '영주만: 구혼·초기화·포로 영입(건별 제외)'
        if b == K1L or (a == NPC and b in ('V',)):
            return '동료 전용'
        if a == K1L and b == KNT:
            return '국왕 전용'
        if a == PRET:
            return '왕위 요구자 전용'
        if a == WIFE:
            return '귀족 여성 전용'
        return '특정 인물·문자열 구간'

    @staticmethod
    def end_const(ops, i, end):
        """순회 i 바로 앞쪽에서 끝 변수에 경계를 대입한 자리."""
        for j in range(i - 1, -1, -1):
            if ops[j][1][:1] == [end] and not ops[j][0] & (NEG | OR):
                return j if op_name(ops[j][0]) == 'assign' else None
        return None

    def is_end_of_loop(self, ops, i, v):
        for j in range(i + 1, len(ops)):
            n = op_name(ops[j][0])
            if n.startswith('try_for_range') and ops[j][1][2] == v:
                return self.nm(ops[j][1][1]) == NPC and self.end_const(ops, j, v) == i
            if ops[j][1][:1] == [v]:
                return False
        return False

    def uses(self, o):
        n = op_name(o[0])
        return any(a in self.val for a in o[1]) or (n.startswith('try_for_range') and len(o[1]) > 2 and (o[1][1] == TRP | self.ix[NPC]))

    # -------------------------------------------------------------- 변환
    def block(self, where, ops):
        """(새 연산, 바뀌었는가). 사용처를 rows에 적는다."""
        st, mark = {}, {}
        for i, o in enumerate(ops):
            if self.uses(o):
                act, why = self.classify(where, ops, i, st); mark[i] = act; self.rows.append([f'{where}|{i}', self.sig(o), act, why])
        if not any(a != 'skip' for a in mark.values()):
            return ops, False
        cshift = lambda b: self.c0 - b  # noqa: E731
        out, i, stack = [], 0, []
        while i < len(ops):
            o = ops[i]; n = op_name(o[0]); act = mark.get(i, 'skip')
            if act in ('loop', 'loop_var', 'nearby') and n.startswith('try_for_range'):
                x, a, e = o[1]
                if act == 'loop':
                    b = e & IDX_MASK; e2 = TRP | (b + N_CMD)
                elif act == 'loop_var':
                    b = ops[self.end_const(ops, i, e)][1][1] & IDX_MASK; e2 = e
                else:
                    b = self.ix[WIFE] + 1; e2 = e
                out.append([o[0], [x, a, e2]])
                out += [op('try_begin'), op('ge', x, TRP | b), op('val_add', x, cshift(b)), op('end_try'),
                        [OPC['ge'] | NEG | OR, [x, TRP | self.c0]], op('troop_slot_eq', x, 2, 2)]
                fix = act in ('loop', 'nearby') and n == 'try_for_range' and self.read_after(ops, i, x)
                stack.append((x, b - 1) if fix else None)
                i += 1; continue
            if act == 'end':
                out.append([o[0], [o[1][0], TRP | ((o[1][1] & IDX_MASK) + N_CMD)]]); i += 1; continue
            if act == 'nearby' and n == 'store_add':
                out.append([o[0], [o[1][0], o[1][1], o[1][2] + N_CMD]]); i += 1; continue
            # or: 사슬
            j = i
            while ops[j][0] & OR and j + 1 < len(ops):
                j += 1
            if any(mark.get(k) in ('test', 'test_active') for k in range(i, j + 1)):
                out += self.chain([ops[k] for k in range(i, j + 1)], [mark.get(k) for k in range(i, j + 1)])
                i = j + 1; continue
            for k in range(i, j + 1):
                nk = op_name(ops[k][0])
                if k != j and (nk.startswith('try_') or nk in ('end_try', 'else_try_begin')):
                    raise PortError(f'{where}: or: 사슬 안에 블록 연산')
                if nk.startswith('try_'):
                    stack.append(None)
                out.append(ops[k])
                if nk == 'end_try':
                    f = stack.pop()
                    if f:
                        out.append(op('assign', f[0], f[1]))
            i = j + 1
        return out, True

    def read_after(self, ops, i, x):
        """순회가 끝난 뒤 순회 변수를 다시 쓰지 않고 읽는가(원본은 b - 1이 남는다)."""
        d = 0; j = i
        while True:
            n = op_name(ops[j][0])
            if n.startswith('try_'):
                d += 1
            elif n == 'end_try':
                d -= 1
            if d == 0:
                break
            j += 1
        for o in ops[j + 1:]:
            if x in o[1]:
                n = op_name(o[0])
                if o[1][0] == x and x not in o[1][1:] and (n.startswith(('try_for', 'store_', 'assign', 'party_get', 'troop_get', 'faction_get', 'party_stack_get', 'get_', 'quest_get'))):
                    return False
                return True
        # 바깥 순회가 있으면 다음 회차에서 읽을 수 있다
        head = [op_name(o[0]) for o in ops[:i]]
        if any(h.startswith('try_for') for h in head) and any(x in o[1] for o in ops[:i]):
            first = next(o for o in ops if x in o[1])
            n = op_name(first[0])
            return not (first[1][0] == x and x not in first[1][1:] and n.startswith(('try_for', 'store_', 'assign', 'party_get', 'troop_get', 'get_')))
        return False

    def chain(self, terms, marks):
        """or: 사슬(하나짜리 포함)을 논리곱 표준형으로 펼친다. 슬롯 조건은 항상 절의 맨 뒤(병종 번호가 확인된 뒤에만 읽힌다)."""
        M = OR
        clauses = [[]]
        plain = [[t[0] & ~M, t[1]] for t, m in zip(terms, marks) if m not in ('test', 'test_active')]
        for t, m in zip(terms, marks):
            if m not in ('test', 'test_active'):
                continue
            neg = t[0] & NEG; x = t[1][0]; A = [t[0] & ~M, t[1]]
            C = [OPC['is_between'] | neg, [x, TRP | self.c0, TRP | (self.c0 + N_CMD)]]; S = [OPC['troop_slot_eq'] | neg, [x, 2, 2]]
            if m == 'test_active':
                alt = [[A], [C]] if neg else [[A, C]]
            else:
                alt = [[A], [C, S]] if neg else [[A, C], [A, S]]
            clauses = [c + v for c in clauses for v in alt]
        out = []
        for c in clauses:
            c = plain + c
            out += [[t[0] | (M if k < len(c) - 1 else 0), t[1]] for k, t in enumerate(c)]
        return out


def convert(src, out, c0, update=False):
    """src의 연산 블록을 변환해 out에 쓴다(바뀐 파일만). 사용처 목록을 omcs_ranges.json과 비교한다."""
    R = Ranges(load_names(src), c0); cache = {}; changed = {}
    for f, k, name, kind, n_opt in lines_of(src):
        if f not in cache:
            cache[f] = read_lines(os.path.join(src, f + '.txt'))
        ln = cache[f][k]; t = ln.split(); sp = spans(kind, t, n_opt)
        if sum(e - s for s, e in sp) == 0:
            continue
        seen = 0; parts = []; last = 0; hit = False
        for bi, (s, e) in enumerate(sp):
            ops, _ = parse_block(t, s); new, ch = R.block(f'{f}|{name}|{k}.{bi}', ops)
            parts += t[last:s] + (block_tokens(new) if ch else t[s:e]); last = e; hit |= ch; seen += 1
        if hit:
            parts += t[last:]
            lead = ln[:len(ln) - len(ln.lstrip(' '))]; tail = ' ' if ln.endswith(' ') else ''
            cache[f][k] = lead + ' '.join(parts) + tail; changed.setdefault(f, []).append(name)
    # 줄 번호는 앞 단계가 바뀌면 움직이므로 목록에는 (파일|레코드|같은 레코드 안 순번)으로 적는다
    cnt, rows = {}, []
    for w, sig, act, why in R.rows:
        f, rec, _, _ = w.split('|'); key = f'{f}|{rec}'; cnt[key] = cnt.get(key, 0) + 1; rows.append([f'{key}|{cnt[key]}', sig, act, why])
    if update:
        with open(LIST, 'w', encoding='utf-8', newline='\n') as fo:
            fo.write('[\n' + ',\n'.join(json.dumps(r, ensure_ascii=False) for r in rows) + '\n]\n')
    with open(LIST, encoding='utf-8') as fi:
        want = json.load(fi)
    if want != rows:
        bad = [(a, b) for a, b in zip(want, rows) if a != b][:3]
        raise PortError(f'구간 사용처가 목록(omcs_ranges.json)과 다르다: {len(want)} / {len(rows)}건 {bad}. 앞 단계가 바뀌었으면 검토 뒤 --update-ranges')
    for f in changed:
        write_lines(os.path.join(out, f + '.txt'), cache[f])
    return rows, changed
