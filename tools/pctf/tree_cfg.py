"""PCTF 병종 트리 설정파일 도구(2026-11-27).

사람이 읽고 고치는 트리 명세(JSON, tools/pctf/trees/*.json)를 PCTF 공용 파일(pctfshared<자리>.json)로 바꾸고,
게임에 넣기 전에 게임 안 검증(pctf_validate·pctf_g_check)과 같은 규칙, 그리고 명세의 장비 정책(티어 규칙)을 검사한다.
공용 파일 형식·슬롯 배치는 core_patch.py의 상수를 그대로 가져다 쓴다(생성기와 어긋나지 않게).

사용(py -I -X utf8 tools/pctf/tree_cfg.py ...):
  catalog [--out <md>]            불사조 머리·몸통, 효과(스킬) 장비, 접두사 허용 목록
  compile <명세.json> [<출력.json>] 명세 → 공용 파일(기본 출력 build/pctf_tree/pctfshared<자리>.json) + 검사
  check <공용 파일.json> [<명세.json>] 공용 파일 검사(명세를 주면 장비 정책도)
  dump <공용 파일.json>            공용 파일을 트리·병종 표로 풀어 쓴다
  install <명세.json> [...]        compile 후 WSE 폴더에 pctfshared<자리>.json과 목록(pctfindex.json) 이름을 쓴다(명세 여러 개면 한꺼번에)
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, '..', 'wbmerge'))
import core_patch as C  # noqa: E402
import imods as IM  # noqa: E402
from proto_patch import load_opcodes  # noqa: E402
from wbfmt import load_names, read_lines  # noqa: E402

ROOT = os.path.normpath(os.path.join(HERE, '..', '..'))
MODULE = r'E:\SteamLibrary\steamapps\common\MountBlade Warband\Modules\Prophesy of Pendor Complete'
WSE_DIR = os.path.expandvars(r'%USERPROFILE%\OneDrive\문서\Mount&Blade Warband WSE2\WSE\Prophesy of Pendor Complete')
OUT_DIR = os.path.join(ROOT, 'build', 'pctf_tree')

SLOT_KEYS = {'무기1': 0, '무기2': 1, '무기3': 2, '무기4': 3, '머리': 4, '몸통': 5, '발': 6, '손': 7, '말': 8}
TYPE_OF = {n: i for i, n in enumerate(C.TYPE_NAMES)}
CLASS_OF = {'보병': 0, 'Infantry': 0, '궁수': 1, 'Archers': 1, '기병': 2, 'Cavalry': 2, '궁기병': 3, 'Cav. Archers': 3}
STAT_OF = {r[2]: g for g, r in enumerate(C.STAT_ALL)}   # 19 이상은 덧붙인 숙련(공용 파일 키 f<Pool>)
WEAPON_TYPES, ARMOR_SLOT_TYPE = set(C.WEAPON_TYPES), C.ARMOR_SLOT_TYPE
RANGED_TYPES = {8, 9, 16, 17}   # 활·석궁·권총·총(탄약이 필요한 무기)
IMOD_NAMES = {k: i for i, (k, *_) in enumerate(IM.IMODS)}
IMOD_NAMES.update({ko: i for i, (_, ko, *_) in enumerate(IM.IMODS) if ko and ko != '튼튼한'})   # '튼튼한'은 sturdy·strong 둘


# ---------------------------------------------------------------- 모듈 정보
class Module:
    def __init__(self, d=MODULE):
        self.dir = d
        names = load_names(d)
        self.items = names['itm']
        trp = names['trp']
        if 'trp_pctf_data_0' not in trp:
            raise SystemExit('PCTF가 적용된 모듈이 아니다: ' + d)
        self.pool_base = trp.index('trp_pctf_t1_n01')
        if self.pool_base != trp.index('trp_pctf_data_0') + 1:
            raise SystemExit('Pool 병종 위치가 예상과 다르다.')
        self._read_items()
        self._read_pool_stats()
        self._read_effects()
        ex = C.excluded_ranges(self.items)
        self.excluded = {i for a, b in ex for i in range(a, b)}

    def _read_items(self):
        self.type, self.mask, self.price, self.flags = [], [], [], []
        for ln in read_lines(os.path.join(self.dir, 'item_kinds1.txt')):
            t = ln.split()
            if t and t[0].startswith('itm_'):
                k = 4 + 2 * int(t[3])
                self.flags.append(int(t[k]))
                self.type.append(int(t[k]) & 0xff)
                self.price.append(int(t[k + 2]))
                self.mask.append(int(t[k + 3]))
        assert len(self.type) == len(self.items)
        self.ko = {}
        p = os.path.join(self.dir, 'languages', 'en', 'item_kinds.csv')
        for ln in open(p, encoding='utf-8-sig', errors='replace'):
            if '|' in ln:
                k, v = ln.rstrip('\r\n').split('|', 1)
                if not k.endswith('_pl'):
                    self.ko[k] = v
        self.index = {n: i for i, n in enumerate(self.items)}

    def _read_pool_stats(self):
        """troops.txt의 Pool 병종 기본 능력치(STAT_ROWS 순서)."""
        T = read_lines(os.path.join(self.dir, 'troops.txt'))
        self.pool_stats = []
        k = next(i for i, x in enumerate(T) if x.startswith('trp_pctf_t1_n01 '))
        for p in range(C.POOL):
            rec = T[k + 7 * p: k + 7 * p + 6]
            assert rec[0].split()[0] == (f'trp_pctf_t{p // C.NODES + 1}_n{p % C.NODES + 1:02d}' if p < C.WIRED
                                         else f'trp_pctf_reserve_{p - C.WIRED + 1:02d}'), rec[0]
            attrs = [int(x) for x in rec[2].split()]
            profs = [int(x) for x in rec[3].split()]
            words = [int(x) for x in rec[4].split()]
            row = []
            for kind, idx, *_ in C.STAT_ALL:
                if kind == 0:
                    row.append(attrs[idx])
                elif kind == 1:
                    row.append(profs[idx])
                else:
                    row.append((words[idx // 8] >> (4 * (idx % 8))) & 15)
            self.pool_stats.append(row)

    def _read_effects(self):
        """아이템 설명에 '[효과]' 줄이 붙는 아이템(game_get_item_extra_text) = 스킬이 붙은 특수장비."""
        o = load_opcodes()
        eq, srs = o['eq'], o['set_result_string']
        q = {}
        for ln in open(os.path.join(self.dir, 'languages', 'en', 'quick_strings.csv'), encoding='utf-8-sig', errors='replace'):
            if '|' in ln:
                k, v = ln.rstrip('\r\n').split('|', 1)
                q[k] = v
        qn = load_names(self.dir)['qstr']
        tok = open(os.path.join(self.dir, 'scripts.txt'), encoding='latin-1').read().split()
        i = tok.index('game_get_item_extra_text') + 2
        n = int(tok[i]); i += 1
        self.effect, self.effect_lines = set(), {}
        cur = None
        for _ in range(n):
            op, na = int(tok[i]), int(tok[i + 1])
            a = [int(x) for x in tok[i + 2:i + 2 + na]]
            i += 2 + na
            if op & 0xFFFFFFF == eq and len(a) == 2 and a[0] == C.local(0) and a[1] >> 56 == 4:
                cur = a[1] & ((1 << 56) - 1)
            elif op & 0xFFFFFFF == srs and a and a[0] >> 56 == 22 and cur is not None:
                s = q.get(qn[a[0] & ((1 << 56) - 1)], '')
                if s.startswith('[효과]'):
                    self.effect.add(cur)
                    self.effect_lines.setdefault(cur, []).append(s)

    # 아이템 도우미
    def name(self, i):
        return self.ko.get(self.items[i], self.items[i])

    def is_phoenix(self, i):
        return '불사조' in self.name(i) or 'phoenix' in self.items[i].lower()

    def allows(self, i, m):
        return m == 0 or bool(self.mask[i] >> m & 1)

    def best_imod(self, i):
        for m in IM.AUTO_ORDER:
            if self.allows(i, m):
                return m
        return 0

    def slot_ok(self, slot, i):
        t = self.type[i]
        return t in WEAPON_TYPES if slot < 4 else ARMOR_SLOT_TYPE.get(slot) == t


# ---------------------------------------------------------------- 명세 → 공용 파일
def parse_imod(m, spec_imod, item, tier, rules):
    if spec_imod in (None, '', 0, '기본', 'plain'):
        return 0
    if spec_imod in ('최고', 'best', '최고 등급'):
        return m.best_imod(item)
    if spec_imod in ('티어', 'tier'):
        lad = rules.get(tier, {}).get('armor_imod') if m.type[item] in (12, 13, 14, 15) else None
        lad = lad or rules.get(tier, {}).get('imod')
        if lad is None:
            raise SystemExit(f'티어 {tier}에 강화 단계(imod)가 정해져 있지 않다.')
        return parse_imod(m, lad, item, tier, rules)
    if spec_imod not in IMOD_NAMES:
        raise SystemExit(f'모르는 접두사: {spec_imod}')
    return IMOD_NAMES[spec_imod]


def compile_spec(spec, m):
    errs = []
    rules = spec.get('tier_rules', {})
    trees = spec['trees']
    if not C.MIN_TREES <= len(trees) <= C.MAX_TREES:
        raise SystemExit(f'트리 수는 {C.MIN_TREES}~{C.MAX_TREES}')
    slots = {}
    # 메타·옛 고정 트리 구역(생성기 pctf_reset과 같게)
    slots[C.S_ENABLED] = 1
    slots[C.S_TREES] = len(trees)
    for t in range(C.TREES):
        b = C.TREE_BASE + t * C.TREE_STRIDE
        slots[b + C.T_STATUS] = 1
        slots[b + C.T_ROOT] = m.pool_base + t * C.NODES
        slots[b + C.T_NODES] = C.NODES
    for p in range(C.WIRED):
        b = C.PROFILE_BASE + p * C.PROFILE_STRIDE
        slots[b + C.F_TREE] = p // C.NODES + 1
        slots[b + C.F_NODE] = p % C.NODES + 1
    slots[C.SET_COST] = int(spec.get('recruit_cost', 0))
    names = {}
    stats = {}      # Pool -> {행: 값}. 명세에 없는 행은 쓰지 않는다(게임이 그 세이브의 현재 값을 유지, 스킬 기본값은 엔진이 정함)
    used, plan = set(), []
    nxt = 0
    for t, tr in enumerate(trees):
        keys = {}
        for nd in tr['nodes']:
            if nd['key'] in keys:
                errs.append(f"트리 {tr['name']}: 키 중복 {nd['key']}")
            p = nd.get('pool')
            if p is None:
                while nxt in used:
                    nxt += 1
                p = nxt
            if p in used or not 0 <= p < C.POOL:
                raise SystemExit(f"Pool 번호 {p} 중복·범위 밖({nd['key']})")
            used.add(p)
            keys[nd['key']] = p
            plan.append((t, nd, p))
        roots = [nd['key'] for nd in tr['nodes'] if not any(nd['key'] in x.get('up', []) for x in tr['nodes'])]
        root = tr.get('root') or (roots[0] if roots else None)
        if root not in keys:
            errs.append(f"트리 {tr['name']}: Root 없음")
            continue
        slots[C.G_TREE_BASE + t] = keys[root] + 1
        tr['_keys'] = keys
        slots[C.R_BASE + t * C.R_STRIDE] = 1 if tr.get('recruit', True) else 0
        slots[C.R_BASE + t * C.R_STRIDE + 1] = int(tr.get('recruit_cost', 0))
    if spec.get('active_tree') is not None:
        a = spec['active_tree']
        a = a if isinstance(a, int) else next(i + 1 for i, x in enumerate(trees) if x['name'] == a)
        slots[C.ACTIVE_TREE] = a
    parents = {}
    for t, nd, p in plan:
        keys = trees[t]['_keys']
        g = C.G_NODE_BASE + p * C.G_NODE_STRIDE
        slots[g + C.N_OWNER] = t + 1
        ups = nd.get('up', [])
        if len(ups) > C.G_MAX_CHILDREN:
            errs.append(f"{nd['key']}: 승급 대상 {len(ups)}개(최대 {C.G_MAX_CHILDREN})")
        for j, u in enumerate(ups[:C.G_MAX_CHILDREN]):
            if u not in keys:
                errs.append(f"{nd['key']}: 승급 대상 {u}가 같은 트리에 없음")
                continue
            slots[g + C.N_CHILD + j] = keys[u] + 1
            parents[keys[u]] = parents.get(keys[u], 0) + 1
        pb = C.PROFILE_BASE + p * C.PROFILE_STRIDE
        if nd.get('name'):
            slots[pb + C.F_EDITED] = 1
            names[p] = nd['name']
        slots[pb + C.F_TYPE] = TYPE_OF[nd.get('type', '신병')]
        eq = nd.get('equip')
        if eq:
            slots[pb + C.F_EQUIP_SET] = 1
            for sk, v in eq.items():
                s = SLOT_KEYS[sk.replace(' ', '')]
                it, im = (v, None) if isinstance(v, str) else (v['item'], v.get('imod'))
                if '@' in it:
                    it, im = it.split('@', 1)
                if it not in m.index:
                    errs.append(f"{nd['key']}: 아이템 없음 {it}")
                    continue
                i = m.index[it]
                im = parse_imod(m, im, i, nd.get('tier'), rules)
                if not m.slot_ok(s, i):
                    errs.append(f"{nd['key']}: {sk} 칸에 맞지 않는 {it}")
                if not m.allows(i, im):
                    errs.append(f"{nd['key']}: {it}는 접두사 {IM.IMODS[im][0]}를 허용하지 않음")
                slots[pb + C.F_EQUIP + s] = (i + 1) + im * C.IMOD_MUL
        for k, v in nd.get('stats', {}).items():
            stats.setdefault(p, {})[STAT_OF[k]] = int(v)
        for key, base, lim in (('upgrade_cost', C.UW_BASE + p * C.UW_STRIDE + C.UW_COST, C.UW_MAX_COST),
                               ('wage', C.UW_BASE + p * C.UW_STRIDE + C.UW_WAGE, C.UW_MAX_WAGE),
                               ('level', C.LV_BASE + p, C.LV_MAX), ('upgrade_xp', C.UXP_BASE + p, C.UXP_MAX)):
            if nd.get(key) is not None:
                if not 0 <= int(nd[key]) <= lim:
                    errs.append(f"{nd['key']}: {key} {nd[key]}는 범위(0~{lim}) 밖")
                    continue
                slots[base] = int(nd[key])
        if nd.get('class') is not None:
            c = nd['class']
            c = CLASS_OF[c] if c in CLASS_OF else c     # 이름(보병·궁수·기병·궁기병) 또는 병과 번호 0~8(게임에서 고른 5번째 이후 부대)
            if not isinstance(c, int) or not 0 <= c <= 8:
                errs.append(f"{nd['key']}: class {nd['class']}는 병과 이름이나 0~8이어야 함")
            else:
                slots[C.CLS_BASE + p] = c + 1
    for p, n in parents.items():
        slots[C.G_NODE_BASE + p * C.G_NODE_STRIDE + C.N_PARENTS] = n
    if errs:
        raise SystemExit('명세 오류:\n  ' + '\n  '.join(errs))
    d = {'magic': C.MAGIC, 'version': C.VERSION, 'pool': C.POOL}
    for k, v in slots.items():
        if v != 0:
            d[f'i{k}'] = v
    rows = len(C.STAT_ROWS)
    for p, row in stats.items():
        for g, v in row.items():
            d[f'a{p * rows + g}' if g < rows else f'f{p}'] = v
    for p in range(C.POOL):
        d[f'n{p}'] = names.get(p, f'PCTF Name {p:03d}')
    for t in range(C.MAX_TREES):
        d[f't{t}'] = trees[t]['name'] if t < len(trees) else f'트리 {t + 1}'
    for k in range(C.PRESETS):
        d[f'pt{k}'] = f'프리셋 {k + 1}'
        for i in range(C.PRESET_NODES):
            d[f'pn{k * C.PRESET_NODES + i}'] = f'PCTF Preset {k} {i:02d}'
    return d, plan


# ---------------------------------------------------------------- 공용 파일 검사(게임 안 pctf_validate·g_check와 같은 규칙)
def load_shared(path):
    raw = json.load(open(path, encoding='utf-8'))
    return {k: (v if not re.fullmatch(r'-?\d+', str(v)) or k[0] in 'ntp' else int(v)) for k, v in raw.items()}


def ival(d, k):
    return int(d.get(f'i{k}', 0))


def check_shared(d, m, warns=None):
    """게임이 손상으로 세는 것은 errs, 게임이 손상으로 세지 않는 것(닿지 않는 노드·Root 없음)은 warns."""
    errs = []
    warns = [] if warns is None else warns
    for k, want in (('magic', C.MAGIC), ('version', C.VERSION), ('pool', C.POOL)):
        if int(d.get(k, 0)) != want:
            errs.append(f'{k} {d.get(k)} != {want}')
    ntrees = ival(d, C.S_TREES)
    if not C.MIN_TREES <= ntrees <= C.MAX_TREES:
        errs.append(f'트리 수 {ntrees}')
    for t in range(C.TREES):
        b = C.TREE_BASE + t * C.TREE_STRIDE
        if ival(d, b + C.T_ROOT) != m.pool_base + t * C.NODES or ival(d, b + C.T_NODES) != C.NODES:
            errs.append(f'옛 트리 구역 {t}')
    for p in range(C.POOL):
        pb = C.PROFILE_BASE + p * C.PROFILE_STRIDE
        et, en = (p // C.NODES + 1, p % C.NODES + 1) if p < C.WIRED else (0, 0)
        if (ival(d, pb + C.F_TREE), ival(d, pb + C.F_NODE)) != (et, en):
            errs.append(f'Pool {p}: 고정 위치')
        if ival(d, pb + C.F_EDITED) not in (0, 1):
            errs.append(f'Pool {p}: 편집 표시')
        if not 0 <= ival(d, pb + C.F_TYPE) < len(C.TYPE_NAMES):
            errs.append(f'Pool {p}: 유형')
        es = ival(d, pb + C.F_EQUIP_SET)
        if es == 1:
            for s in range(C.EQUIP_SLOTS):
                v = ival(d, pb + C.F_EQUIP + s)
                it, im = v % C.IMOD_MUL, v // C.IMOD_MUL
                if v < 0 or it > len(m.items) or im >= IM.N_IMODS or (it == 0 and im > 0):
                    errs.append(f'Pool {p}: 장비 값 {s}')
                elif it > 0 and not m.slot_ok(s, it - 1):
                    errs.append(f'Pool {p}: {s}번 칸에 맞지 않는 {m.items[it - 1]}')
        elif es != 0:
            errs.append(f'Pool {p}: 장비 표시')
    for t in range(C.MAX_TREES):
        for e in g_check(d, t):
            (warns if e.startswith('경고:') else errs).append(f'트리 {t + 1}: {e}')
    return errs


def node_of(d, p):
    g = C.G_NODE_BASE + p * C.G_NODE_STRIDE
    return ival(d, g + C.N_OWNER), ival(d, g + C.N_PARENTS), [ival(d, g + C.N_CHILD + j) for j in range(C.G_MAX_CHILDREN)]


def reach(d, start):
    seen, q = {start}, [start]
    while q:
        for c in node_of(d, q.pop())[2]:
            if 0 < c <= C.POOL and c - 1 not in seen:
                seen.add(c - 1)
                q.append(c - 1)
    return seen


def g_check(d, t):
    """pctf_g_check: 손상(Root 소유·부모, 자식 범위·소유) + Root에서 닿지 않는 노드. 순환은 연결 때 막으므로 따로 본다."""
    errs = []
    root = ival(d, C.G_TREE_BASE + t)
    owned = [p for p in range(C.POOL) if node_of(d, p)[0] == t + 1]
    if root == 0:
        if owned and t < ival(d, C.S_TREES):
            errs.append('경고: Root 없음')
        return errs
    if not 0 < root <= C.POOL:
        return ['Root 범위']
    r = root - 1
    own, par, _ = node_of(d, r)
    if own != t + 1:
        errs.append('Root 소유 트리')
    if par > 0:
        errs.append('Root에 부모')
    seen = reach(d, r)
    for p in owned:
        if p not in seen:
            errs.append(f'경고: Pool {p}: Root에서 닿지 않음')
        kids = [c for c in node_of(d, p)[2] if c]
        if len(set(kids)) != len(kids):
            errs.append(f'Pool {p}: 같은 자식 중복')
        for c in kids:
            if not 0 < c <= C.POOL or node_of(d, c - 1)[0] != t + 1:
                errs.append(f'Pool {p}: 자식 {c - 1} 소유·범위')
            elif p in reach(d, c - 1):
                errs.append(f'Pool {p}: 순환')
    cnt = {}
    for p in owned:
        for c in node_of(d, p)[2]:
            if c:
                cnt[c - 1] = cnt.get(c - 1, 0) + 1
    for p in owned:
        if node_of(d, p)[1] != cnt.get(p, 0):
            errs.append(f'Pool {p}: 부모 수 {node_of(d, p)[1]} != {cnt.get(p, 0)}')
    return errs


# ---------------------------------------------------------------- 장비 정책(명세의 tier_rules)
def check_requirements(spec, m):
    """병종이 든 장비의 요구치(힘·승마·강궁·방패·강투)와 말 위 사용 불가 무기를 경고로 돌려준다(tree_audit C1~C6, 2026-12-07)."""
    import tree_audit as TA     # tree_audit가 이 모듈을 읽으므로 여기서 읽는다
    det = TA.item_detail(m)
    out = []
    for tr in spec['trees']:
        for nd in tr['nodes']:
            if nd.get('equip') and nd.get('stats'):
                _, iss = TA.audit_node(nd, m, det)
                out += [f"{nd['key']}({nd.get('name', '')}): {c} {msg}" for c, msg in iss
                        if c in ('C1', 'C2', 'C3', 'C4', 'C5', 'C6')]
    return out


def check_policy(spec, d, m, plan):
    """tier_rules 키(티어 이름별):
    phoenix_armor  true면 머리·몸통이 '불사조' 장비여야 한다
    order_armor  true면 머리·몸통이 명세의 order_armor_items(기사단·문화권 장비 아이디 목록) 안에 있어야 한다(기사단 군단, build_orders.py)
    armor_imod / imod  강화 단계(접두사 이름, '최고' 가능). 머리·몸통(armor_imod) 또는 모든 장비(imod)의 기대값
    effect_weapons  무기 칸 중 효과(스킬) 장비여야 하는 최소 개수(4면 네 칸 모두)
    effect_weapons_ranged  탄약이 필요한 무기를 든 병종의 최소 개수(효과 탄약이 없어 탄약 칸을 뺀다)
    all_best  true면 모든 장비가 그 아이템이 허용하는 최고 접두사
    """
    rules = spec.get('tier_rules', {})
    out = [f"{nd['key']}: tier_order에 없는 티어 {nd.get('tier')}" for _, nd, _ in plan
           if spec.get('tier_order') and nd.get('tier') and nd['tier'] not in spec['tier_order']]
    for t, nd, p in plan:
        tier = nd.get('tier')
        r = rules.get(tier)
        if tier and r is None:
            out.append(f"{nd['key']}: 규칙 없는 티어 {tier}")
            continue
        if not r:
            continue
        pb = C.PROFILE_BASE + p * C.PROFILE_STRIDE
        eqs = {s: ival(d, pb + C.F_EQUIP + s) for s in range(C.EQUIP_SLOTS)} if ival(d, pb + C.F_EQUIP_SET) else {}
        items = {s: (v % C.IMOD_MUL - 1, v // C.IMOD_MUL) for s, v in eqs.items() if v % C.IMOD_MUL}
        tag = f"{nd['key']}({nd.get('name', '')}, {tier})"
        if r.get('phoenix_armor'):
            for s in (4, 5):
                if s not in items or not m.is_phoenix(items[s][0]):
                    out.append(f'{tag}: {"머리" if s == 4 else "몸통"}이 불사조 장비가 아님')
        if r.get('order_armor'):
            allowed = set(spec.get('order_armor_items', []))
            for s in (4, 5):
                if s not in items or m.items[items[s][0]] not in allowed:
                    out.append(f'{tag}: {"머리" if s == 4 else "몸통"}이 기사단·문화권 장비가 아님')
        lad = r.get('armor_imod')
        if lad:
            for s in (4, 5):
                if s in items:
                    want = parse_imod(m, lad, items[s][0], tier, rules)
                    if items[s][1] != want:
                        out.append(f'{tag}: {"머리" if s == 4 else "몸통"} 강화 {IM.IMODS[items[s][1]][0]} != {IM.IMODS[want][0]}')
        n = r.get('effect_weapons', 0)
        if n and any(m.type[items[s][0]] in RANGED_TYPES for s in range(4) if s in items):
            n = r.get('effect_weapons_ranged', n)     # 효과 화살·볼트·탄환이 없어 원거리 병종은 탄약 칸 하나를 뺀다
        if n:
            got = sum(1 for s in range(4) if s in items and items[s][0] in m.effect)
            if got < n:
                out.append(f'{tag}: 효과(스킬) 무기 {got}개 < {n}')
        if r.get('all_best'):
            for s, (i, im) in items.items():
                if im != m.best_imod(i):
                    out.append(f'{tag}: {s}번 {m.items[i]} 강화 {IM.IMODS[im][0]} != 최고 {IM.IMODS[m.best_imod(i)][0]}')
    return out


def extract(d, m, slot=0, fname='추출'):
    """공용 파일 → 명세(트리에 든 병종만, Pool 번호 고정). 장비는 'id@접두사' 꼴."""
    rows = len(C.STAT_ROWS)
    spec = {'file': {'slot': slot, 'name': fname}, 'recruit_cost': ival(d, C.SET_COST),
            'active_tree': ival(d, C.ACTIVE_TREE) or None, 'trees': []}
    rev_cls = {0: '보병', 1: '궁수', 2: '기병', 3: '궁기병'}
    for t in range(ival(d, C.S_TREES)):
        tr = {'name': d.get(f't{t}'), 'recruit': bool(ival(d, C.R_BASE + t * C.R_STRIDE)),
              'recruit_cost': ival(d, C.R_BASE + t * C.R_STRIDE + 1), 'nodes': []}
        root = ival(d, C.G_TREE_BASE + t)
        owned = [p for p in range(C.POOL) if node_of(d, p)[0] == t + 1]
        if root:
            tr['root'] = f'p{root - 1}'
        for p in owned:
            pb = C.PROFILE_BASE + p * C.PROFILE_STRIDE
            nd = {'key': f'p{p}', 'pool': p}
            if ival(d, pb + C.F_EDITED):
                nd['name'] = d.get(f'n{p}')
            nd['type'] = C.TYPE_NAMES[ival(d, pb + C.F_TYPE)]
            nd['up'] = [f'p{c - 1}' for c in node_of(d, p)[2] if c]
            if ival(d, pb + C.F_EQUIP_SET):
                eq = {}
                for sk, s in SLOT_KEYS.items():
                    v = ival(d, pb + C.F_EQUIP + s)
                    if v % C.IMOD_MUL:
                        i, im = v % C.IMOD_MUL - 1, v // C.IMOD_MUL
                        eq[sk] = m.items[i] + (f'@{IM.IMODS[im][0]}' if im else '')
                nd['equip'] = eq
            nd['stats'] = {C.STAT_ROWS[g][2]: int(d[f'a{p * rows + g}']) for g in range(rows) if f'a{p * rows + g}' in d}
            if f'f{p}' in d:
                nd['stats'][C.STAT_EXTRA[0][2]] = int(d[f'f{p}'])
            for key, slot_no in (('upgrade_cost', C.UW_BASE + p * C.UW_STRIDE), ('wage', C.UW_BASE + p * C.UW_STRIDE + 1),
                                 ('level', C.LV_BASE + p), ('upgrade_xp', C.UXP_BASE + p)):
                if ival(d, slot_no):
                    nd[key] = ival(d, slot_no)
            if ival(d, C.CLS_BASE + p):
                nd['class'] = rev_cls.get(ival(d, C.CLS_BASE + p) - 1, ival(d, C.CLS_BASE + p) - 1)
            tr['nodes'].append(nd)
        spec['trees'].append(tr)
    return spec


# ---------------------------------------------------------------- 출력
def dump(d, m):
    rows = len(C.STAT_ROWS)
    lines = [f"트리 {ival(d, C.S_TREES)}개, 기본 모집 비용 {ival(d, C.SET_COST)}, 활성 트리 {ival(d, C.ACTIVE_TREE)}"]
    for t in range(ival(d, C.S_TREES)):
        root = ival(d, C.G_TREE_BASE + t)
        lines.append(f"\n## {d.get(f't{t}')} (모집 {'켬' if ival(d, C.R_BASE + t * C.R_STRIDE) else '끔'}, "
                     f"비용 {ival(d, C.R_BASE + t * C.R_STRIDE + 1)})")
        if not root:
            continue
        order, seen = [(root - 1, 0)], set()
        while order:
            p, depth = order.pop(0)
            if p in seen:
                continue
            seen.add(p)
            pb = C.PROFILE_BASE + p * C.PROFILE_STRIDE
            nm = d.get(f'n{p}') if ival(d, pb + C.F_EDITED) else '(기본 이름)'
            kids = [c - 1 for c in node_of(d, p)[2] if c]
            eq = []
            if ival(d, pb + C.F_EQUIP_SET):
                for s in range(C.EQUIP_SLOTS):
                    v = ival(d, pb + C.F_EQUIP + s)
                    if v % C.IMOD_MUL:
                        i, im = v % C.IMOD_MUL - 1, v // C.IMOD_MUL
                        pre = IM.IMODS[im][1] + ' ' if im else ''
                        eff = '*' if i in m.effect else ''
                        eq.append(f'{pre}{m.name(i)}{eff}')
            st = ' '.join(str(d.get(f'a{p * rows + g}', '-')) for g in range(rows)) + f" 화기 {d.get(f'f{p}', '-')}"
            lines.append(f"{'  ' * depth}- [{p}] {nm} / {C.TYPE_NAMES[ival(d, pb + C.F_TYPE)]} / 레벨 {ival(d, C.LV_BASE + p)} "
                         f"/ 승급 → {kids or '없음'}\n{'  ' * depth}    장비: {', '.join(eq) or '기본'}\n{'  ' * depth}    능력치: {st}")
            order = [(c, depth + 1) for c in kids] + order
    return '\n'.join(lines)


def write_shared(d, path):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    body = ',\r\n'.join(f'\t{json.dumps(k, ensure_ascii=False)} : {json.dumps(str(v), ensure_ascii=False)}' for k, v in sorted(d.items()))
    with open(path, 'w', encoding='utf-8', newline='') as f:
        f.write('{\r\n' + body + '\r\n}\r\n')


def catalog(m):
    L = ['# PCTF 장비 후보 (설치 모듈 기준)', '', '`*` 표시 = 아이템 설명에 [효과] 줄이 있는 스킬 장비', '']
    def row(i):
        allowed = [IM.IMODS[k][1] for k in IM.AUTO_ORDER if m.allows(i, k)]
        return f'| `{m.items[i]}` | {m.name(i)} | {m.price[i]} | {allowed[0] if allowed else "-"} | {", ".join(allowed)} |'
    head = ['| id | 이름 | 가격 | 최고 접두사 | 허용 접두사(좋은 순) |', '| --- | --- | --- | --- | --- |']
    for title, sel in (('불사조 머리', lambda i: m.type[i] == 12 and m.is_phoenix(i)),
                       ('불사조 몸통', lambda i: m.type[i] == 13 and m.is_phoenix(i)),
                       ('불사조 그 밖', lambda i: m.type[i] not in (12, 13) and m.is_phoenix(i)),
                       ('효과(스킬) 무기', lambda i: i in m.effect and m.type[i] in WEAPON_TYPES),
                       ('효과(스킬) 방어구·말', lambda i: i in m.effect and m.type[i] not in WEAPON_TYPES)):
        ids = sorted((i for i in range(len(m.items)) if i not in m.excluded and sel(i)), key=lambda i: (m.type[i], m.price[i]))
        L += [f'## {title} ({len(ids)}개)', ''] + head + [row(i) for i in ids] + ['']
    return '\n'.join(L)


def main(argv):
    if len(argv) < 2:
        raise SystemExit(__doc__)
    cmd, args = argv[1], argv[2:]
    m = Module()
    if cmd == 'catalog':
        text = catalog(m)
        if '--out' in args:
            p = args[args.index('--out') + 1]
            open(p, 'w', encoding='utf-8').write(text + '\n')
            print('작성:', p)
        else:
            print(text)
        return
    if cmd in ('compile', 'install'):
        # compile <명세> [출력], install <명세> [명세 ...](여러 개면 목록 파일에 한꺼번에 넣는다, 2026-12-10 기사단 군단 18개)
        specs = args[:1] if cmd == 'compile' else args
        built = []
        for sp in specs:
            spec = json.load(open(sp, encoding='utf-8'))
            d, plan = compile_spec(spec, m)
            slot = int(spec['file']['slot'])
            if cmd == 'install' and not 1 <= slot < C.X_FILES:
                raise SystemExit(f'{sp}: 설치 자리는 1~{C.X_FILES - 1}(자리 0은 기본 공용 파일)')
            if slot in [b[0] for b in built]:
                raise SystemExit(f'{sp}: 자리 {slot}이 겹친다')
            fname = 'pctfshared.json' if slot == 0 else f'pctfshared{slot}.json'
            out = args[1] if len(args) > 1 and cmd == 'compile' else os.path.join(OUT_DIR, fname)
            write_shared(d, out)
            warns = []
            errs = check_shared(load_shared(out), m, warns) + warns     # 만든 파일은 경고도 허용하지 않는다
            pol = check_policy(spec, load_shared(out), m, plan)
            print(f'작성: {out} (키 {len(d)}개, 병종 {len(plan)}개)')
            print('검사(게임 규칙):', '통과' if not errs else '\n  ' + '\n  '.join(errs))
            print('검사(장비 정책):', '통과' if not pol else '\n  ' + '\n  '.join(pol))
            req = check_requirements(spec, m)
            if req:
                print('경고(장비 요구치, 게임은 그대로 받음):\n  ' + '\n  '.join(req))
            if errs or pol:
                raise SystemExit(1)
            built.append((slot, fname, d, spec['file']['name']))
        if cmd == 'install':
            ix_path = os.path.join(WSE_DIR, 'pctfindex.json')
            ix = json.load(open(ix_path, encoding='utf-8')) if os.path.exists(ix_path) else {}
            for slot, fname, d, name in built:
                ix[f'f{slot}'] = name
            stage = os.path.join(OUT_DIR, 'install')
            for slot, fname, d, name in built:
                write_shared(d, os.path.join(stage, fname))
            write_shared(ix, os.path.join(stage, 'pctfindex.json'))     # 기존 목록 + 이 자리들
            try:
                for slot, fname, d, name in built:
                    write_shared(d, os.path.join(WSE_DIR, fname))
                write_shared(ix, ix_path)
                print('설치:', WSE_DIR, '/ 목록 이름:', ', '.join(b[3] for b in built))
            except OSError as e:     # 문서 폴더 쓰기가 막힌 환경(2026-11-27 실측): 준비한 파일을 사용자가 복사
                print('WSE 폴더 쓰기 실패:', e)
                print('준비한 파일:', stage, f'(공용 파일 {len(built)}개와 pctfindex.json을 WSE 폴더에 복사)')
        return
    if cmd == 'check':
        d = load_shared(args[0])
        warns = []
        errs = check_shared(d, m, warns)
        print('검사(게임 규칙):', '통과' if not errs else '\n  ' + '\n  '.join(errs))
        if warns:
            print('경고(게임은 손상으로 세지 않음):\n  ' + '\n  '.join(warns))
        if len(args) > 1:
            spec = json.load(open(args[1], encoding='utf-8'))
            _, plan = compile_spec(spec, m)
            pol = check_policy(spec, d, m, plan)
            print('검사(장비 정책):', '통과' if not pol else '\n  ' + '\n  '.join(pol))
        return
    if cmd == 'dump':
        print(dump(load_shared(args[0]), m))
        return
    if cmd == 'extract':
        spec = extract(load_shared(args[0]), m)
        text = json.dumps(spec, ensure_ascii=False, indent=1)
        if len(args) > 1:
            open(args[1], 'w', encoding='utf-8').write(text + '\n')
            print('작성:', args[1])
        else:
            print(text)
        return
    raise SystemExit(__doc__)


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    main(sys.argv)
