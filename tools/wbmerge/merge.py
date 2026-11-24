"""Immersive(I, 우선) + Unified(U) -> 통합 모듈 txt 병합.

사용: py -I -X utf8 merge.py <출력폴더> <U 폴더> <I 폴더> [<B 폴더>]
원본(B)=워크숍 PoP 3.9.5. 모든 레코드를 이름 기반 심볼로 바꿔 3-way 병합 후 통합 번호로 재인코딩한다.
ID 처리: 태그 피연산자 + 연산 시그니처로 판정한 태그 없는 ID 피연산자(sigs.py) + 대화 화자 필드 +
미션 템플릿 출현 아이템 + 아이템 세력 목록. 해석기가 없는 데이터 필드를 U가 바꾸면 중단한다.
"""
import json
import os
import shutil
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from wbfmt import read_lines, write_lines, load_names, parse_block, block_tokens, TAG_NAMES, TAG_SHIFT, IDX_MASK, uniq, header_like
from diff3 import merge3
from sigs import param_kinds, UNTAGGED_KINDS

OUT = sys.argv[1]
DU = sys.argv[2]
DI = sys.argv[3]
BASE = sys.argv[4] if len(sys.argv) > 4 else r"E:\SteamLibrary\steamapps\workshop\content\48700\875202420"
os.makedirs(OUT, exist_ok=True)

LOG = {'conflicts': [], 'dropped_dupe': [], 'notes': [], 'stats': {}}
KIND_TAG = {v: k for k, v in TAG_NAMES.items()}

NB, NI, NU = load_names(BASE), load_names(DI), load_names(DU)
SRC_NAMES = {'B': NB, 'I': NI, 'U': NU}

# 통합에서 제외할 U 쪽 기능(이 이름을 참조하는 U 변경 덩어리는 원본으로 되돌린 뒤 병합)
# - Enhanced '둔기 명령' 개편: Immersive가 같은 명령을 자체 개편 → I 채택, Enhanced 잔재 제거
# - Enhanced 원격 영지개선 대화: 배포본에서 헤더 밖이라 미로드, 진입 줄만 남아 막다른 옵션
EXCLUDE = {('var', 'weapon_order'), ('script', 'switch_weapon'), ('script', 'blunt_weapons_order'),
           ('state', 'villages_up'), ('state', 'villages_up1'), ('state', 'villages_up2')}

# ------------------------------------------------------------ 통합 이름표
NM = {k: list(v) for k, v in NI.items()}
COMMON_NEW = {}
for k in NM:
    b = set(NB[k]); i = set(NI[k])
    newu = [x for x in NU[k] if x not in b]
    COMMON_NEW[k] = {x for x in newu if x in i}
    add = [x for x in newu if x not in i and (k, x) not in EXCLUDE]
    if add and k not in ('var', 'str', 'qstr', 'script', 'menu', 'snd', 'state'):
        raise SystemExit(f'예상 밖 U 신규 {k}: {add[:5]}')
    NM[k].extend(add)
    if add:
        LOG['notes'].append(f'통합 목록 {k}: U 전용 신규 {len(add)}개 끝에 추가 {add[:8]}')
NM_INDEX = {k: {n: j for j, n in enumerate(v)} for k, v in NM.items()}


# ------------------------------------------------------------ 심볼화/인코딩
def sym_arg(src, a):
    if a > 0:
        tag = a >> TAG_SHIFT
        if tag in TAG_NAMES and TAG_NAMES[tag] in NB:
            kind = TAG_NAMES[tag]; i = a & IDX_MASK; lst = SRC_NAMES[src][kind]
            return (kind, lst[i]) if i < len(lst) else ('#end', kind, i - len(lst))
    return a


def enc_arg(s):
    if isinstance(s, tuple):
        if s[0] == '#end':
            return (KIND_TAG[s[1]] << TAG_SHIFT) | (len(NM[s[1]]) + s[2])
        if s[0] == '#u':                      # 태그 없는 ID: 통합 번호(태그 없이)
            return NM_INDEX[s[1]][s[2]]
        kind, name = s
        return (KIND_TAG[kind] << TAG_SHIFT) | NM_INDEX[kind][name]
    return s


def untagged_sym(src, kind, a):
    """태그 없는 정수 a를 kind 목록의 이름으로(범위 밖이면 그대로)."""
    lst = SRC_NAMES[src].get(kind)
    if lst is not None and 0 <= a < len(lst):
        return ('#u', kind, lst[a])
    return a


def sym_ops(src, ops):
    out = []
    for opc, args in ops:
        kinds = param_kinds(opc) or []
        res = []
        for j, a in enumerate(args):
            s = sym_arg(src, a)
            if s == a and a >= 0 and (a >> TAG_SHIFT) == 0 and j < len(kinds) and kinds[j] in UNTAGGED_KINDS:
                s = untagged_sym(src, kinds[j], a)
            res.append(s)
        out.append((opc, tuple(res)))
    return out


def ref_pair(x):
    """심볼 튜플이 가리키는 (종류, 이름) 또는 None."""
    if isinstance(x, tuple):
        if len(x) == 3 and x[0] == '#u':
            return (x[1], x[2])
        if len(x) == 2 and isinstance(x[0], str) and isinstance(x[1], str):
            return x
    return None


def enc_ops(sops):
    return [[opc, [enc_arg(a) for a in args]] for opc, args in sops]


def blk(sops):
    return ' '.join(block_tokens(enc_ops(sops)))


def state_sym(src, n):
    lst = SRC_NAMES[src]['state']
    return ('state', lst[n]) if 0 <= n < len(lst) else n


def state_enc(s):
    return NM_INDEX['state'][s[1]] if isinstance(s, tuple) else s


# 대화 화자 필드(header_dialogs.py): 하위 12비트 = 병종 번호(0xfff = anyone), party_tpl(0x20000)이면 파티 템플릿 번호,
# 20비트 위(suf_other_bits) = 상대 화자 병종 번호. 나머지 비트는 플래그.
SPK_ANYONE = 0xfff; SPK_PARTY_TPL = 0x20000; SPK_OTHER_SHIFT = 20


def speaker_sym(src, v):
    low = v & 0xfff; other = v >> SPK_OTHER_SHIFT; flags = v & ~0xfff & ((1 << SPK_OTHER_SHIFT) - 1)
    lows = low if low == SPK_ANYONE else untagged_sym(src, 'pt' if v & SPK_PARTY_TPL else 'trp', low)
    others = untagged_sym(src, 'trp', other) if other else 0
    return ('#spk', flags, lows, others)


def speaker_enc(s):
    _, flags, lows, others = s
    low = enc_arg(lows) if isinstance(lows, tuple) else lows
    other = enc_arg(others) if isinstance(others, tuple) else others
    if low > 0xfff:
        raise SystemExit(f'화자 번호가 12비트를 넘음: {low}')
    return flags | low | (other << SPK_OTHER_SHIFT)


def refs_common(obj):
    """심볼 구조 안에 '양쪽 공통 신규' 이름 참조가 있는지."""
    hit = set()
    def walk(x):
        if isinstance(x, tuple):
            r = ref_pair(x)
            if r and r[0] in COMMON_NEW and r[1] in COMMON_NEW[r[0]]:
                hit.add(r)
            elif r is None:
                for y in x:
                    walk(y)
        elif isinstance(x, list):
            for y in x:
                walk(y)
    walk(obj)
    return hit


def refs_excluded(obj):
    hit = set()
    def walk(x):
        if isinstance(x, tuple):
            r = ref_pair(x)
            if r and r in EXCLUDE:
                hit.add(r)
            elif r is None:
                for y in x:
                    walk(y)
        elif isinstance(x, list):
            for y in x:
                walk(y)
    walk(obj)
    return hit


def filter_u(base, u, label):
    """U의 변경 덩어리 중 제외 대상 이름을 참조하는 것은 버리고(원본 유지) 나머지만 적용."""
    from diff3 import hunks
    import difflib
    out = []; pos = 0
    for a0, a1, rep in hunks(base, u):
        out.extend(base[pos:a0])
        if not refs_excluded(rep):
            out.extend(rep)
        else:
            # 덩어리 내부를 요소 단위로: 제외 참조 요소가 낀 교체/삭제는 원본 유지, 깨끗한 삽입은 살림
            bs = base[a0:a1]
            for tag, x0, x1, y0, y1 in difflib.SequenceMatcher(a=bs, b=rep, autojunk=False).get_opcodes():
                if tag == 'equal':
                    out.extend(bs[x0:x1])
                elif tag == 'insert':
                    keep = [e for e in rep[y0:y1] if not refs_excluded(e)]
                    out.extend(keep)
                    if len(keep) != y1 - y0:
                        LOG['dropped_dupe'].append(f'{label}: 제외 기능 요소 {y1 - y0 - len(keep)}개 삽입 취소')
                elif refs_excluded(rep[y0:y1]):
                    # 원본 유지 + 교체 구간 안의 '새' 요소(원본 요소와 머리값이 다른 깨끗한 요소)는 살림
                    heads = {e[0] for e in bs[x0:x1] if isinstance(e, tuple)}
                    fresh = [e for e in rep[y0:y1] if not refs_excluded(e) and isinstance(e, tuple) and e[0] not in heads]
                    out.extend(bs[x0:x1]); out.extend(fresh)
                    LOG['dropped_dupe'].append(f'{label}: 제외 기능 교체 취소 {sorted(refs_excluded(rep[y0:y1]))} (새 요소 {len(fresh)}개 유지)')
                else:
                    out.extend(rep[y0:y1])
        pos = a1
    out.extend(base[pos:])
    return out


_merge3 = merge3


def merge3(base, i_seq, u_seq, conflicts=None, label=''):   # noqa: F811  모든 병합에 U 필터 적용
    return _merge3(base, i_seq, filter_u(base, u_seq, label), conflicts, label)


def scalar3(b, i, u):
    return i if i != b else u


def L(d, f):
    return read_lines(os.path.join(d, f))


def norm(lines):
    return [x.rstrip() for x in lines]


def unchanged_u(f):
    return norm(L(BASE, f)) == norm(L(DU, f))


# ------------------------------------------------------------ 리스트형(이름 목록) 파일
def merge_namelist(f, kind):
    lines = [x for x in L(DI, f) if x.strip()]
    extra = NM[kind][len(NI[kind]):]
    write_lines(os.path.join(OUT, f), lines + extra + [''])
    LOG['stats'][f] = f'I {len(lines)} + U전용 {len(extra)}'


def merge_strings(f, kind, header_lines):
    li = L(DI, f); lu = L(DU, f)
    body_i = [x for x in li[header_lines:] if x.strip()]
    body_u = [x for x in lu[header_lines:] if x.strip()]
    umap = dict(zip(uniq([x.split(' ', 1)[0] for x in body_u]), body_u))
    imap = dict(zip(uniq([x.split(' ', 1)[0] for x in body_i]), body_i))
    for n in COMMON_NEW[kind]:
        if umap[n].rstrip() != imap[n].rstrip():
            LOG['notes'].append(f'{f}: 공통 신규 {n} 텍스트가 다름 → I 사용')
    extra = [umap[n] for n in NM[kind][len(NI[kind]):]]
    allb = body_i + extra
    head = li[:header_lines]
    head[-1] = head[-1].replace(head[-1].strip(), str(len(allb)))
    write_lines(os.path.join(OUT, f), head + allb + [''])
    LOG['stats'][f] = f'I {len(body_i)} + U전용 {len(extra)}'


# ------------------------------------------------------------ 스크립트
def parse_scripts(d, src):
    Ls = L(d, 'scripts.txt'); out = {}; raw = {}
    for k in range(2, len(Ls) - 1):
        ln = Ls[k]
        if ln.endswith(' -1') and ' ' not in ln[:-3]:
            ops, _ = parse_block(Ls[k + 1].split(), 0)
            out[ln[:-3]] = sym_ops(src, ops); raw[ln[:-3]] = (ln, Ls[k + 1])
    return out, raw


def merge_scripts():
    sb, _ = parse_scripts(BASE, 'B'); si, ri = parse_scripts(DI, 'I'); su, _ = parse_scripts(DU, 'U')
    hi = L(DI, 'scripts.txt')
    lines = [hi[0], header_like(hi[1], len(NM['script']))]
    nchg = 0
    for name in NM['script']:
        if name in si and name in sb and name in su:
            body = merge3(sb[name], si[name], su[name], LOG['conflicts'], f'script {name}')
        elif name in si:
            body = si[name]
            if name in su and su[name] != si[name]:
                LOG['notes'].append(f'script {name}: 양쪽 신규, I 사용')
        else:
            body = su[name]
        if name in si and body == si[name]:
            lines += list(ri[name])
        else:
            nchg += 1
            lines += [f'{name} -1', ' ' + blk(body) + ' ']
    write_lines(os.path.join(OUT, 'scripts.txt'), lines + [''])
    LOG['stats']['scripts.txt'] = f'{len(NM["script"])}개, I 대비 변경 {nchg}'


# ------------------------------------------------------------ 대화
def parse_conv(d, src, limit_to_header=True):
    Lc = L(d, 'conversation.txt')
    n = int(Lc[1].strip())
    body = [x for x in Lc[2:] if x.strip()]
    if limit_to_header:
        body = body[:n]
    recs = {}; order = []; seen = {}
    for ln in body:
        t = ln.split()
        cid = t[0]; seen[cid] = seen.get(cid, 0) + 1
        key = cid if seen[cid] == 1 else f'{cid}#{seen[cid]}'
        cond, i = parse_block(t, 3)
        text = t[i]; dst = int(t[i + 1])
        cons, j = parse_block(t, i + 2)
        voice = t[j] if j < len(t) else ''
        recs[key] = {'id': cid, 'flags': speaker_sym(src, int(t[1])), 'src': state_sym(src, int(t[2])), 'cond': sym_ops(src, cond),
                     'text': text, 'dst': state_sym(src, dst), 'cons': sym_ops(src, cons), 'voice': voice, 'raw': ln}
        order.append(key)
    return recs, order


def conv_line(r):
    return (f"{r['id']} {speaker_enc(r['flags'])} {state_enc(r['src'])}  {blk(r['cond'])} {r['text']}  "
            f"{state_enc(r['dst'])}  {blk(r['cons'])} {r['voice']} ")


def merge_conversation():
    rb, ob = parse_conv(BASE, 'B'); ri, oi = parse_conv(DI, 'I'); ru, ou = parse_conv(DU, 'U')
    # 공통 신규 기능(같은 이름 대화상태)을 다루는 U 신규 줄은 중복 구현이므로 제외
    ou2 = []
    for k in ou:
        r = ru[k]
        if k not in rb and k not in ri and refs_excluded((r['src'], r['dst'], r['cond'], r['cons'])):
            LOG['dropped_dupe'].append(f'conversation {k}: 제외 기능 참조'); continue
        if k not in rb and k not in ri and (refs_common((r['src'], r['dst'])) or refs_common(r['cond']) or refs_common(r['cons'])):
            LOG['dropped_dupe'].append(f'conversation {k}: 공통 기능 {sorted(refs_common((r["src"], r["dst"], r["cond"], r["cons"])))}')
            continue
        ou2.append(k)
    order = merge3(ob, oi, ou2, LOG['conflicts'], 'conversation 순서')
    out = []; nchg = 0
    for k in order:
        if k in rb and k in ri and k in ru:
            b, i, u = rb[k], ri[k], ru[k]
            r = {f: scalar3(b[f], i[f], u[f]) for f in ('id', 'flags', 'src', 'text', 'dst', 'voice')}
            r['cond'] = merge3(b['cond'], i['cond'], u['cond'], LOG['conflicts'], f'conv {k} cond')
            r['cons'] = merge3(b['cons'], i['cons'], u['cons'], LOG['conflicts'], f'conv {k} cons')
            same_i = all(r[f] == i[f] for f in ('id', 'flags', 'src', 'text', 'dst', 'voice', 'cond', 'cons'))
            if same_i:
                out.append(i['raw'])
            else:
                out.append(conv_line(r)); nchg += 1
        elif k in ri:
            out.append(ri[k]['raw'])
        elif k in ru:
            out.append(conv_line(ru[k])); nchg += 1
        # base에만 있고 양쪽 중 하나가 삭제 → 순서 병합에서 이미 빠짐
    Lc = L(DI, 'conversation.txt')
    write_lines(os.path.join(OUT, 'conversation.txt'), [Lc[0], str(len(out))] + out + [''])
    LOG['stats']['conversation.txt'] = f'{len(out)}줄, I 대비 변경/추가 {nchg}'


# ------------------------------------------------------------ 메뉴
def parse_menus(d, src):
    Lm = L(d, 'menus.txt'); recs = {}; i = 2
    while i < len(Lm):
        ln = Lm[i]
        if ln.startswith('menu_'):
            t = ln.split()
            ops, j = parse_block(t, 4)
            nopt = int(t[j])
            ot = Lm[i + 1].split() if i + 1 < len(Lm) else []
            opts = {}; oorder = []; p = 0
            for _ in range(nopt):
                oid = ot[p]; c, p2 = parse_block(ot, p + 1)
                text = ot[p2]; cs, p3 = parse_block(ot, p2 + 1); door = ot[p3]; p = p3 + 1
                opts[oid] = {'cond': sym_ops(src, c), 'text': text, 'cons': sym_ops(src, cs), 'door': door}
                oorder.append(oid)
            recs[t[0]] = {'flags': t[1], 'text': t[2], 'mesh': t[3], 'ops': sym_ops(src, ops), 'opts': opts,
                          'order': oorder, 'raw': (ln, Lm[i + 1])}
            i += 2
        else:
            i += 1
    return recs


def menu_lines(name, r):
    head = f"{name} {r['flags']} {r['text']} {r['mesh']} {blk(r['ops'])} {len(r['order'])}"
    parts = []
    for oid in r['order']:
        o = r['opts'][oid]
        parts.append(f" {oid}  {blk(o['cond'])}  {o['text']}  {blk(o['cons'])}  {o['door']} ")
    return [head, ''.join(parts)]


def merge_menus():
    mb, mi, mu = parse_menus(BASE, 'B'), parse_menus(DI, 'I'), parse_menus(DU, 'U')
    hm = L(DI, 'menus.txt')
    out = [hm[0], header_like(hm[1], len(NM['menu']))]; nchg = 0
    for name in NM['menu']:
        if name in mb and name in mi and name in mu:
            b, i, u = mb[name], mi[name], mu[name]
            r = {f: scalar3(b[f], i[f], u[f]) for f in ('flags', 'text', 'mesh')}
            r['ops'] = merge3(b['ops'], i['ops'], u['ops'], LOG['conflicts'], f'menu {name} ops')
            r['order'] = merge3(b['order'], i['order'], u['order'], LOG['conflicts'], f'menu {name} 옵션순서')
            r['opts'] = {}
            for oid in r['order']:
                if oid in b['opts'] and oid in i['opts'] and oid in u['opts']:
                    ob_, oi_, ou_ = b['opts'][oid], i['opts'][oid], u['opts'][oid]
                    r['opts'][oid] = {'text': scalar3(ob_['text'], oi_['text'], ou_['text']),
                                      'door': scalar3(ob_['door'], oi_['door'], ou_['door']),
                                      'cond': merge3(ob_['cond'], oi_['cond'], ou_['cond'], LOG['conflicts'], f'menu {name}.{oid} cond'),
                                      'cons': merge3(ob_['cons'], oi_['cons'], ou_['cons'], LOG['conflicts'], f'menu {name}.{oid} cons')}
                else:
                    r['opts'][oid] = i['opts'].get(oid) or u['opts'][oid]
            same = all(r[f] == i[f] for f in ('flags', 'text', 'mesh', 'ops', 'order')) and all(r['opts'][o] == i['opts'].get(o) for o in r['order'])
            if same:
                out += list(i['raw'])
            else:
                out += menu_lines(name, r); nchg += 1
        elif name in mi:
            out += list(mi[name]['raw'])
        else:
            out += menu_lines(name, mu[name]); nchg += 1
    write_lines(os.path.join(OUT, 'menus.txt'), out + [''])
    LOG['stats']['menus.txt'] = f'{len(NM["menu"])}개, I 대비 변경/추가 {nchg}'


# ------------------------------------------------------------ 트리거 공통
def parse_trigger(line, src, nfloat):
    t = line.split()
    fl = tuple(t[:nfloat]); p = nfloat; blocks = []
    while p < len(t):
        ops, p = parse_block(t, p); blocks.append(tuple(sym_ops(src, ops)))
    return (fl, tuple(blocks))


def trigger_line(tr):
    fl, blocks = tr
    return ' '.join(fl) + '  ' + '  '.join(blk(list(b)) for b in blocks) + ' '


def _opseq(tr):
    seq = []
    for b in tr[1]:
        seq += [opc for opc, _ in b] + [-1]
    return seq


def _sim(a, b):
    import difflib
    return difflib.SequenceMatcher(a=_opseq(a), b=_opseq(b), autojunk=False).ratio()


def _match_to_base(tb, ts):
    """side 각 요소가 대응하는 base 인덱스(정확 일치 우선, 그다음 유사도 0.6 이상 짝) 또는 None."""
    used = set(); m = [None] * len(ts)
    for k, x in enumerate(ts):          # 정확 일치(순서대로)
        for j, y in enumerate(tb):
            if j not in used and x == y:
                m[k] = j; used.add(j); break
    for k, x in enumerate(ts):          # 수정본: 남은 base 중 가장 비슷한 것
        if m[k] is None:
            best = (0.6, None)
            for j, y in enumerate(tb):
                if j not in used and len(x[0]) == len(y[0]):
                    r = _sim(x, y)
                    if r > best[0]:
                        best = (r, j)
            if best[1] is not None:
                m[k] = best[1]; used.add(best[1])
    return m


def _merge_trigger(b, i, u, label):
    fl = scalar3(b[0], i[0], u[0])
    nb = max(len(b[1]), len(i[1]), len(u[1]))
    pad = lambda t: list(t[1]) + [()] * (nb - len(t[1]))
    blocks = tuple(tuple(merge3(list(x), list(y), list(z), LOG['conflicts'], label)) for x, y, z in zip(pad(b), pad(i), pad(u)))
    return (fl, blocks[:max(len(i[1]), len(u[1]))])


def merge_trigger_lists(tb, ti, tu, label):
    """트리거 목록 병합(트리거 단위 3-way).
    - base 트리거를 양쪽 버전과 짝지은 뒤, 양쪽이 수정했으면 연산 단위로 합침(위치 이동에도 중복 안 생김)
    - U 신규 트리거는 U 순서상 앞 요소 뒤에 삽입. 단, I 신규와 유사(0.85+)하거나 공통 기능을 I가 이미 쓰면 제외
    - I 순서/구성을 기준으로 출력"""
    tu = filter_u(tb, tu, label)
    mi = _match_to_base(tb, ti); mu = _match_to_base(tb, tu)
    u_of_base = {j: tu[k] for k, j in enumerate(mu) if j is not None}
    i_new = [ti[k] for k, j in enumerate(mi) if j is None]
    i_common = set()
    for tr in ti:
        i_common |= refs_common(tr)
    res = []; pos_of_base = {}
    for k, x in enumerate(ti):
        j = mi[k]
        if j is None:
            res.append(x); continue
        b = tb[j]
        if j not in u_of_base:                  # U가 삭제
            if x == b:
                LOG['notes'].append(f'{label}: U가 삭제한 원본 트리거 제거'); continue
            res.append(x)
        else:
            u = u_of_base[j]
            if u == b:
                res.append(x)
            elif x == b:
                res.append(u)
            else:
                res.append(_merge_trigger(b, x, u, f'{label} 트리거#{j}'))
        pos_of_base[j] = len(res) - 1
    # U 신규 트리거 삽입
    inserts = []
    anchor = -1
    for k, x in enumerate(tu):
        j = mu[k]
        if j is not None:
            anchor = pos_of_base.get(j, anchor); continue
        if x in res:
            continue
        rc = refs_common(x)
        if rc and rc & i_common:
            LOG['dropped_dupe'].append(f'{label}: U 신규 트리거가 I와 같은 공통 기능 참조 {sorted(rc)[:3]}'); continue
        sims = [(_sim(x, y), y) for y in i_new]
        if sims and max(s for s, _ in sims) >= 0.85:
            LOG['dropped_dupe'].append(f'{label}: U 신규 트리거가 I 신규와 유사({max(s for s, _ in sims):.2f}) → I 기능 사용'); continue
        inserts.append((anchor, x))
    for off, (a, x) in enumerate(inserts):
        res.insert(a + 1 + off, x)
    return res


# ------------------------------------------------------------ 미션 템플릿
# 출현 항목: entry_no spawn_flags alter_flags ai_flags num_troops num_overrides <아이템 번호 × num_overrides>
# (첫 줄 맨 앞에는 항목 수가 붙음). 아이템 번호는 태그 없는 정수 → 이름으로 심볼화
def entry_sym(src, line, first):
    t = line.split()
    if first:
        t = t[1:]
    no = int(t[5])
    return tuple(t[:6]) + tuple(untagged_sym(src, 'itm', int(x)) for x in t[6:6 + no]) + tuple(t[6 + no:])


def entry_line(e, count=None):
    head = ' '.join(e[:6]); items = [str(enc_arg(x)) if isinstance(x, tuple) else str(x) for x in e[6:]]
    s = (f'{count} ' if count is not None else '') + head + ('  ' + ' '.join(items) if items else '') + ' '
    return s


def parse_mt(d, src):
    Lm = L(d, 'mission_templates.txt'); secs = {}; order = []
    i = 0
    while i < len(Lm):
        if Lm[i].startswith('mst_'):
            name = Lm[i].split()[0]
            n = int(Lm[i + 3].split()[0])
            if n == 0:   # 엔트리 0개: '0 <트리거 수>' 한 줄
                entries = []; c = i + 3; nt = int(Lm[c].split()[1])
            else:
                entries = [entry_sym(src, x, k == 0) for k, x in enumerate(Lm[i + 3:i + 3 + n])]
                c = i + 3 + n; nt = int(Lm[c].strip())
            raw_tr = Lm[c + 1:c + 1 + nt]
            trs = [parse_trigger(x, src, 3) for x in raw_tr]
            secs[name] = {'head': Lm[i].rstrip(), 'desc': Lm[i + 1].rstrip(), 'entries': entries, 'tr': trs,
                          'raw_tr': dict(zip(trs, raw_tr)), 'raw': Lm[i:c + 1 + nt]}
            order.append(name); i = c + 1 + nt
        else:
            i += 1
    return secs, order


def merge_mt():
    sb, _ = parse_mt(BASE, 'B'); si, oi = parse_mt(DI, 'I'); su, _ = parse_mt(DU, 'U')
    out = ['missionsfile version 1', f' {len(oi)}']; nchg = 0
    Li = L(DI, 'mission_templates.txt')
    out = Li[:2]
    for name in oi:
        i = si[name]
        if name in sb and name in su and (su[name]['tr'] != sb[name]['tr'] or su[name]['entries'] != sb[name]['entries'] or su[name]['head'] != sb[name]['head']):
            b, u = sb[name], su[name]
            head = scalar3(b['head'], i['head'], u['head']); desc = scalar3(b['desc'], i['desc'], u['desc'])
            ent = merge3(b['entries'], i['entries'], u['entries'], LOG['conflicts'], f'mst {name} entries')
            trs = merge_trigger_lists(b['tr'], i['tr'], u['tr'], f'mst {name} triggers')
            if ent == i['entries']:          # 엔트리 변경 없음 → I 원문
                n_i = len(i['entries'])
                ent_lines = i['raw'][3:3 + n_i]
            else:
                ent_lines = [entry_line(e, len(ent) if k == 0 else None) for k, e in enumerate(ent)]
            cnt = [f'0 {len(trs)}'] if not ent else ent_lines + [str(len(trs))]
            lines = [head, desc, ''] + cnt + [i['raw_tr'].get(t, trigger_line(t)) for t in trs]
            if lines != [x.rstrip() if k < 3 else x for k, x in enumerate(i['raw'])]:
                nchg += 1
            out += lines
        else:
            out += i['raw']
        out += ['', '']
    write_lines(os.path.join(OUT, 'mission_templates.txt'), out + [''])
    LOG['stats']['mission_templates.txt'] = f'{len(oi)}개 섹션, 병합 변경 {nchg}'


# ------------------------------------------------------------ 단순/일반 트리거 파일
def merge_trigger_file(f, nfloat):
    if unchanged_u(f):
        shutil.copy(os.path.join(DI, f), os.path.join(OUT, f)); LOG['stats'][f] = 'U 변경 없음 → I'; return
    def load(d, src):
        Lt = L(d, f); n = int(Lt[1].strip()); raw = Lt[2:2 + n]
        trs = [parse_trigger(x, src, nfloat) for x in raw]
        return trs, dict(zip(trs, raw)), Lt[:2]
    tb, _, _ = load(BASE, 'B'); ti, ri, head = load(DI, 'I'); tu, _, _ = load(DU, 'U')
    trs = merge_trigger_lists(tb, ti, tu, f)
    head = list(head); head[1] = head[1].replace(head[1].strip(), str(len(trs)))
    write_lines(os.path.join(OUT, f), head + [ri.get(t, trigger_line(t)) for t in trs] + [''])
    LOG['stats'][f] = f'I {len(ti)} → 통합 {len(trs)}'


# ------------------------------------------------------------ 프레젠테이션
def merge_presentations():
    if unchanged_u('presentations.txt'):
        shutil.copy(os.path.join(DI, 'presentations.txt'), os.path.join(OUT, 'presentations.txt')); return
    def load(d, src):
        Lp = L(d, 'presentations.txt'); recs = {}; order = []; i = 2
        while i < len(Lp):
            if Lp[i].startswith('prsnt_'):
                t = Lp[i].split(); n = int(t[3]); raw = Lp[i + 1:i + 1 + n]
                trs = [parse_trigger(x, src, 1) for x in raw]
                recs[t[0]] = {'head': Lp[i], 'tr': trs, 'raw_tr': dict(zip(trs, raw)), 'raw': Lp[i:i + 1 + n]}
                order.append(t[0]); i += 1 + n
            else:
                i += 1
        return recs, order, Lp[:2]
    pb, _, _ = load(BASE, 'B'); pi, oi, head = load(DI, 'I'); pu, _, _ = load(DU, 'U')
    out = list(head); nchg = 0
    for name in oi:
        i = pi[name]
        if name in pb and name in pu and pu[name]['tr'] != pb[name]['tr']:
            trs = merge3(pb[name]['tr'], i['tr'], pu[name]['tr'], LOG['conflicts'], f'prsnt {name}')
            t = i['head'].split(); t[3] = str(len(trs))
            out += [' '.join(t)] + [i['raw_tr'].get(x, trigger_line(x)) for x in trs]
            nchg += trs != i['tr']
        else:
            out += i['raw']
    write_lines(os.path.join(OUT, 'presentations.txt'), out + [''])
    LOG['stats']['presentations.txt'] = f'병합 변경 {nchg}'


# ------------------------------------------------------------ 아이템
def merge_items():
    def load(d, src):
        Li = L(d, 'item_kinds1.txt'); recs = {}; i = 2; seen = {}
        while i < len(Li):
            if Li[i].startswith(' itm_'):
                raw_name = Li[i].split()[0]; seen[raw_name] = seen.get(raw_name, 0) + 1
                name = raw_name if seen[raw_name] == 1 else f'{raw_name}#{seen[raw_name]}'   # wbfmt.uniq 와 같은 규칙
                nf = int(Li[i + 1].strip())   # 세력 수, 0보다 크면 다음 줄에 세력 목록
                fac_lines = Li[i + 1:i + 2 + (1 if nf else 0)]
                k = i + 1 + len(fac_lines); nt = int(Li[k].strip())
                trs = [parse_trigger(x, src, 1) for x in Li[k + 1:k + 1 + nt]]
                facs = tuple(untagged_sym(src, 'fac', int(x)) for x in fac_lines[1].split()) if nf else ()
                recs[name] = {'head': Li[i].split(), 'fac': facs, 'tr': trs, 'raw': Li[i:k + 1 + nt]}
                i = k + 1 + nt
            else:
                i += 1
        return recs, Li[:2]
    ib, _ = load(BASE, 'B'); ii, head = load(DI, 'I'); iu, _ = load(DU, 'U')
    out = list(head); nchg = 0
    for name in NM['itm']:
        i = ii[name]
        b = ib.get(name); u = iu.get(name)
        if u is None or (b is not None and u['head'] == b['head'] and u['fac'] == b['fac'] and u['tr'] == b['tr']) or (b is None and u['head'] == i['head']):
            out += i['raw'] + ['']; continue
        if b is None:   # 양쪽 신규(Al-Aziz) 인데 U가 다름 → I
            out += i['raw'] + ['']; LOG['notes'].append(f'item {name}: 공통 신규 내용 다름 → I'); continue
        if len(b['head']) == len(i['head']) == len(u['head']):
            h = [scalar3(x, y, z) for x, y, z in zip(b['head'], i['head'], u['head'])]
            both = [k for k, (x, y, z) in enumerate(zip(b['head'], i['head'], u['head'])) if y != x and z != x and y != z]
            if both:
                LOG['conflicts'].append((f'item {name} 필드', both, None, [b['head'][k] for k in both], [i['head'][k] for k in both], [u['head'][k] for k in both]))
        else:
            h = i['head']; LOG['notes'].append(f'item {name}: 헤더 길이 다름 → I')
        fac = scalar3(b['fac'], i['fac'], u['fac'])
        trs = merge3(b['tr'], i['tr'], u['tr'], LOG['conflicts'], f'item {name} triggers')
        if h == i['head'] and fac == i['fac'] and trs == i['tr']:
            out += i['raw'] + ['']; continue
        nchg += 1
        fac_lines = [f' {len(fac)}'] + ([' ' + ' '.join(str(enc_arg(x) if isinstance(x, tuple) else x) for x in fac)] if fac else [])
        out += [' ' + ' '.join(h)] + fac_lines + [str(len(trs))] + [trigger_line(t) for t in trs] + ['']
    write_lines(os.path.join(OUT, 'item_kinds1.txt'), out)
    LOG['stats']['item_kinds1.txt'] = f'{len(NM["itm"])}개, U 변경 반영 {nchg}'


# ------------------------------------------------------------ 위치/토큰형 파일 (pt, factions, parties)
# 병종·파티 템플릿·파티 번호가 태그 없이 들어 있는 파일. U가 정수 필드를 바꾸면 스키마 없이는 안전하지 않으므로 중단
POSITIONAL_GUARD = {'party_templates.txt', 'parties.txt', 'factions.txt'}


def merge_positional(f):
    if unchanged_u(f) or norm(L(DU, f)) == norm(L(DI, f)):
        shutil.copy(os.path.join(DI, f), os.path.join(OUT, f)); LOG['stats'][f] = 'U 변경 없음(또는 I와 동일) → I'; return
    lb, li, lu = L(BASE, f), L(DI, f), L(DU, f)
    nb_ = [x for x in lb]; out = []; nchg = 0
    # 줄 정렬: base 와 U 줄 수가 같아야(끝 빈 줄 제외) 토큰 단위 병합 가능
    strip = lambda X: X[:len(X) - next((k for k, x in enumerate(reversed(X)) if x.strip()), 0)]
    sb, si, su = strip(lb), strip(li), strip(lu)
    if len(sb) != len(su):
        raise SystemExit(f'{f}: base/U 줄 수 다름 {len(sb)} {len(su)}')
    # I 에 추가된 꼬리 줄은 그대로(추가 레코드)
    for k in range(len(si)):
        x = si[k]
        if k < len(sb) and sb[k].split() != su[k].split():
            tb, ti, tu = sb[k].split(), x.split(), su[k].split()
            # ID 필드 해석기가 없는 파일: U가 바꾼 토큰이 실수(좌표·관계값)가 아니면 중단
            if f in POSITIONAL_GUARD:
                bad = [j for j, (p, r) in enumerate(zip(tb, tu)) if p != r and '.' not in p + r]
                if bad or len(tb) != len(tu):
                    raise SystemExit(f'{f} 줄{k}: U가 정수 필드를 바꿈(ID일 수 있음, 스키마 필요) 위치 {bad[:6]}')
            if len(tb) == len(ti) == len(tu):
                tm = [scalar3(p, q, r) for p, q, r in zip(tb, ti, tu)]
                cf = [j for j, (p, q, r) in enumerate(zip(tb, ti, tu)) if q != p and r != p and q != r]
                if cf:
                    LOG['conflicts'].append((f'{f} 줄{k}', cf, None, None, [ti[j] for j in cf], [tu[j] for j in cf]))
                lead = x[:len(x) - len(x.lstrip())]
                out.append(lead + ' '.join(tm) + (' ' if x.endswith(' ') else '')); nchg += tm != ti
            elif ti == tb:
                out.append(su[k]); nchg += 1
            else:
                out.append(x); LOG['conflicts'].append((f'{f} 줄{k} 길이다름', None, None, None, None, None))
        else:
            out.append(x)
    write_lines(os.path.join(OUT, f), out + [''])
    LOG['stats'][f] = f'토큰 병합 변경 줄 {nchg}'


# ------------------------------------------------------------ 사운드
def merge_sounds():
    def load(d):
        Ls = L(d, 'sounds.txt'); ns = int(Ls[1].strip()); samples = [x for x in Ls[2:2 + ns]]
        nsnd = int(Ls[2 + ns].strip()); snds = [x for x in Ls[3 + ns:3 + ns + nsnd]]
        return Ls[0], samples, snds
    h, si, di = load(DI); _, su, du = load(DU)
    sname = lambda x: x.split()[0]
    have = {sname(x): k for k, x in enumerate(si)}
    samples = list(si)
    for x in su:
        if sname(x) not in have:
            have[sname(x)] = len(samples); samples.append(x)
    usamp = [sname(x) for x in su]
    snds = list(di); inames = {x.split()[0] for x in di}
    for x in du:
        n = x.split()[0]
        if n in inames:
            continue
        t = x.split(); cnt = int(t[2]); new = t[:3]
        for k in range(cnt):
            new += [str(have[usamp[int(t[3 + 2 * k])]]), t[4 + 2 * k]]
        snds.append(' '.join(new) + ' ')
    assert uniq([x.split()[0] for x in snds]) == NM['snd'], '사운드 순서 불일치'
    Ls = L(DI, 'sounds.txt'); ns_i = int(Ls[1].strip())
    write_lines(os.path.join(OUT, 'sounds.txt'), [h, header_like(Ls[1], len(samples))] + samples
                + [header_like(Ls[2 + ns_i], len(snds))] + snds + [''])
    LOG['stats']['sounds.txt'] = f'샘플 {len(samples)}, 사운드 {len(snds)}'


# ------------------------------------------------------------ 실행
merge_namelist('variables.txt', 'var')
merge_namelist('dialog_states.txt', 'state')
merge_strings('strings.txt', 'str', 2)
merge_strings('quick_strings.txt', 'qstr', 1)
merge_scripts()
merge_conversation()
merge_menus()
merge_mt()
merge_trigger_file('simple_triggers.txt', 1)
merge_trigger_file('triggers.txt', 3)
merge_presentations()
merge_items()
for f in ('party_templates.txt', 'factions.txt', 'parties.txt'):
    merge_positional(f)
merge_sounds()
# U만 바꾼 파일: U 채택 / 나머지 txt: I 채택
for f in sorted(os.listdir(DI)):
    if f.endswith('.txt') and not os.path.exists(os.path.join(OUT, f)):
        src = DU if (os.path.exists(os.path.join(DU, f)) and norm(L(DI, f)) == norm(L(BASE, f)) and not unchanged_u(f)) else DI
        shutil.copy(os.path.join(src, f), os.path.join(OUT, f))
        if src == DU:
            LOG['notes'].append(f'{f}: U만 변경 → U 채택')
        elif os.path.exists(os.path.join(DU, f)) and not unchanged_u(f):
            import difflib
            bl, ul, il = norm(L(BASE, f)), norm(L(DU, f)), set(norm(L(DI, f)))
            u_added = [x for t, a0, a1, b0, b1 in difflib.SequenceMatcher(a=bl, b=ul, autojunk=False).get_opcodes()
                       if t in ('replace', 'insert') for x in ul[b0:b1]]
            lost = [x for x in u_added if x not in il]      # I에도 같은 줄이 있으면 잃는 것 아님
            LOG['notes'].append(f'{f}: 양쪽 변경, 파일 단위 병합기 없음 → I 채택 (U 변경 줄 {len(u_added)}개 중 I에 없는 {len(lost)}개 버림)')
            LOG.setdefault('dropped_u_lines', {})[f] = lost

with open(os.path.join(OUT, 'merge_log.json'), 'w', encoding='utf-8') as fp:
    json.dump(LOG, fp, ensure_ascii=False, indent=1, default=str)
print('stats:'); [print(f'  {k}: {v}') for k, v in LOG['stats'].items()]
print(f"conflicts(I 채택): {len(LOG['conflicts'])}, dropped_dupe: {len(LOG['dropped_dupe'])}")
for n in LOG['notes']:
    print('  note:', n)
