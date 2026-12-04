"""pandol 기능 훅(F3). port_features.py가 이식한 코드를 Complete의 기존 흐름에 연결한다.

features.json의 hooks 항목 종류:
- simple_trigger: pandol 단순 트리거(src_anchor로 시작하는 것) 하나를 대상 목록 끝에 붙인다.
- mission_trigger: pandol 미션(src_mst)의 트리거(블록 중 하나가 src_anchor로 시작) 하나를 targets 미션마다 끝에 붙인다.
- menu_option: 대상 메뉴(menu)에 옵션(id, text)을 붙인다. 조건은 '토글 변수 != 0'(always면 생략), 결과는 pandol 옵션(src_menu.src_option)의 결과.
  위치는 끝, before_last면 마지막 앞, after면 그 선택지 바로 뒤. ops가 있으면 pandol 옵션 대신 그 기호 연산을 결과로 쓴다.
- splice: 대상 레코드(target, part)에서 anchor 연산열을 찾아 mode(after·replace·end) 위치에 pandol 연산을 넣는다.
  pandol 연산은 src·src_part에서 src_from으로 시작하는 try 블록 blocks개. fresh_locals_from 이상 지역 변수는
  대상의 빈 번호로 바꾸고, 그보다 작은 번호는 대상과 같은 뜻으로 보고 그대로 둔다.
- script_insert: 이식한 pandol 스크립트의 anchor 앞에 기호 연산을 끼운다(optional이면 그 스크립트가 없을 때 건너뜀).
- dialog_guard: 이식한 pandol 대화 줄(dialog)의 조건 맨 앞에 '토글 변수 != 0'을 둔다(설정에서 꺼 두면 그 줄이 나오지 않는다).
- replace_record: pandol 레코드가 대상 레코드에 연산을 '끼워 넣기만' 한 경우(기호 비교로 확인) pandol 레코드로 바꾼다.

연산 기호: '[!][or:]연산이름 인수…'. 인수는 레코드 이름, regN, :lN(지역 변수), 정수.
기존 레코드는 위 지점만 바뀐다. 적용 기록(edits)으로 시험이 원본 복원을 확인한다.
"""
import difflib
import os

from wbfmt import read_lines, write_lines, parse_block, block_tokens, TAG_SHIFT, IDX_MASK
import port_items as pi
import port_features as pf

NEG, OR = 0x80000000, 0x40000000
LOCAL = 17
OPENERS_EXTRA = ()


def opname(opc):
    return pi.op_name(opc)


def is_open(opc):
    n = opname(opc)
    return n.startswith('try_') or n in OPENERS_EXTRA


def sym(op, N, kinds):
    opc, args = op; s = ('!' if opc & NEG else '') + ('or:' if opc & OR else '') + opname(opc); out = [s]
    for a in args:
        t = a >> TAG_SHIFT if a > 0 else 0
        if t in kinds and kinds[t] in N:
            i = a & IDX_MASK; lst = N[kinds[t]]
            out.append(lst[i] if i < len(lst) else f'{kinds[t]}#end{i - len(lst)}')
        elif t == 1:
            out.append(f'reg{a & IDX_MASK}')
        elif t == LOCAL:
            out.append(f':l{a & IDX_MASK}')
        else:
            out.append(str(a))
    return ' '.join(out)


def toggle_var(p, f):
    """기능의 첫 토글 변수 번호(대상 기준). 어느 변수인지는 설정 화면과 같은 규칙(pf_settings.toggle_vars: toggles 우선,
    없으면 pf_on_<키>)으로 정한다. 훅의 조건(menu_option, mission_trigger의 guard, dialog_guard)은 모두 이 함수를 쓴다(PF-C09)."""
    import pf_settings
    v = pf_settings.toggle_vars(f)[0][len(pf.PREFIX):]
    if v not in p.dst_ix['var']:
        p._append_name('var', v)
    return p.dst_ix['var'][v]


def assemble(lines, mod, where):
    """'[!][or:]연산 인수…' 기호 줄을 mod(출발 모듈) 번호의 연산으로 만든다."""
    tags = {v: k for k, v in mod.kinds.items()}
    ops = []
    for ln in lines:
        t = ln.split(); name = t[0]; opc = 0
        if name.startswith('!'):
            opc |= NEG; name = name[1:]
        if name.startswith('or:'):
            opc |= OR; name = name[3:]
        if name not in pi.OPC:
            raise pi.PortError(f'{where}: 연산 이름 없음 {name}')
        opc |= pi.OPC[name]; args = []
        for a in t[1:]:
            if a.startswith(':l'):
                args.append((LOCAL << TAG_SHIFT) | int(a[2:]))
            elif a.startswith('reg') and a[3:].isdigit():
                args.append((1 << TAG_SHIFT) | int(a[3:]))
            elif a.lstrip('-').isdigit():
                args.append(int(a))
            elif a.startswith('@'):
                # 새 전역 변수(pandol에 없는 이름). 출발 이름표 끝에 붙여 변환 때 pf_<이름>으로 추가되게 한다
                v = a[1:]
                if v not in mod.N['var']:
                    mod.N['var'].append(v)
                args.append((2 << TAG_SHIFT) | mod.N['var'].index(v))
            else:
                hits = [k for k in tags if k in mod.N and a in mod.N[k]]
                if len(hits) != 1:
                    raise pi.PortError(f'{where}: 이름 {a}의 종류 {hits}(하나여야 함)')
                args.append((tags[hits[0]] << TAG_SHIFT) | mod.N[hits[0]].index(a))
        ops.append([opc, args])
    return ops


def find(ops, anchor, N, kinds, where):
    S = [sym(o, N, kinds) for o in ops]; k = len(anchor)
    hits = [i for i in range(len(S) - k + 1) if S[i:i + k] == list(anchor)]
    if len(hits) != 1:
        raise pi.PortError(f'{where}: 기준 연산 {anchor[:2]}… 위치 {len(hits)}개(1개여야 함)')
    return hits[0]


def blocks_from(ops, start, n, where):
    """start부터 try 블록 n개의 끝(다음 위치)."""
    i = start
    for _ in range(n):
        if not is_open(ops[i][0]):
            raise pi.PortError(f'{where}: 블록 시작이 try가 아님')
        d = 0
        while True:
            o = ops[i][0]
            if is_open(o):
                d += 1
            elif opname(o) == 'end_try':
                d -= 1
            i += 1
            if d == 0:
                break
            if i >= len(ops):
                raise pi.PortError(f'{where}: try 블록이 닫히지 않음')
    return i


def locals_in(ops):
    return {a & IDX_MASK for _, args in ops for a in args if a > 0 and a >> TAG_SHIFT == LOCAL}


WRAP_LOCAL = 90      # 원본 스크립트를 감싸는 훅(omcs_lord, dfes_sites)이 쓰는 지역 변수의 시작 번호(:l90~:l99)


def wrap_locals(where, ops, lo=WRAP_LOCAL):
    """원본 연산열 ops를 감싸는 훅이 자기 지역 변수(:l<lo> 이상)를 쓰기 전에 부른다(수정 지시서 5 OMCS-C06).
    ops의 가장 큰 지역 변수 번호를 돌려준다(없으면 -1). 그 번호가 lo 이상이면 감싸는 훅의 지역 변수와 겹치므로 중단한다."""
    m = max(locals_in(ops), default=-1)
    if m >= lo:
        raise pi.PortError(f'{where}: 원본의 지역 변수 :l{m}이 감싸는 훅이 쓰는 :l{lo} 이상과 겹친다')
    return m


def relocal(ops, fresh_from, base):
    out = []
    for opc, args in ops:
        na = []
        for a in args:
            if a > 0 and a >> TAG_SHIFT == LOCAL and (a & IDX_MASK) >= fresh_from:
                a = (LOCAL << TAG_SHIFT) | (base + (a & IDX_MASK) - fresh_from)
            na.append(a)
        out.append([opc, na])
    return out


# ------------------------------------------------------------------ 레코드 접근
class Module:
    """한 모듈의 스크립트·메뉴·단순 트리거·미션 트리거 연산을 기호와 함께 읽는다."""

    def __init__(self, d, names):
        self.d = d; self.N = names; self.kinds = dict(pi.KINDS); self.kinds[20] = 'mesh'
        self._scripts = None; self._menus = None

    def scripts(self):
        if self._scripts is None:
            self._scripts = {n: r for n, r in zip(self.N['script'], pi.script_table(self.d))}
        return self._scripts

    def menus(self):
        if self._menus is None:
            self._menus = {r[0]: r for r in pf.menu_table(self.d)}
        return self._menus

    def simple(self):
        L = pf.raw_lines(os.path.join(self.d, 'simple_triggers.txt')); out = []
        for ln in L[2:2 + int(L[1].strip())]:
            t = ln.split(); ops, _ = parse_block(t, 1); out.append((t[0], ops))
        return out

    def triggers(self):
        """triggers.txt: [(머리 [검사 주기, 지연, 재무장], 조건, 결과)]. 한 트리거가 여러 줄에 걸칠 수 있어 토큰으로 읽는다."""
        if getattr(self, '_triggers', None) is None:
            T = ' '.join(pf.raw_lines(os.path.join(self.d, 'triggers.txt'))).split()
            n = int(T[3]); p = 4; out = []
            for _ in range(n):
                h = T[p:p + 3]; p += 3; c, p = parse_block(T, p); s, p = parse_block(T, p); out.append((h, c, s))
            self._triggers = out
        return self._triggers

    def mission_triggers(self, mst):
        L = pf.raw_lines(os.path.join(self.d, 'mission_templates.txt')); i = next(k for k, x in enumerate(L) if x.split()[:1] == [mst])
        n = int(L[i + 3].split()[0]); c = i + 3 if n == 0 else i + 3 + n
        nt = int(L[c].split()[1]) if n == 0 else int(L[c].strip())
        out = []
        for ln in L[c + 1:c + 1 + nt]:
            t = ln.split(); p = 3; bl = []
            while p < len(t):
                o, p = parse_block(t, p); bl.append(o)
            out.append((t[:3], bl))
        return out

    def part(self, target, part):
        kind, name = target.split(':', 1)
        if kind == 'script':
            return self.scripts()[name][2]
        if kind == 'menu':
            r = self.menus()[name]
            if part == 'head':
                return r[4]
            _, oid, which = part.split(':')
            o = next(x for x in r[5] if x[0] == oid)
            return o[1] if which == 'cond' else o[3]
        if kind == 'simple':
            return self.simple()[int(name)][1]
        if kind == 'dlg':
            d = self.dialog(name)
            return d['cond'] if part == 'cond' else d['cons']
        raise pi.PortError(f'처리할 수 없는 대상 {target}')

    def dialogs(self):
        """대화 줄: {id: [dict(line, toks, cond, text_at, cons, rest_at)]} (같은 id가 여럿일 수 있음)"""
        if getattr(self, '_dialogs', None) is None:
            L = pf.raw_lines(os.path.join(self.d, 'conversation.txt')); out = {}
            for k in range(2, len(L)):
                t = L[k].split()
                if len(t) < 4 or not t[0].startswith('dlga_'):
                    continue
                c, i = parse_block(t, 3); cs, j = parse_block(t, i + 2)
                out.setdefault(t[0], []).append(dict(line=k, toks=t, cond=c, text_at=i, cons=cs, rest_at=j))
            self._dialogs = out
        return self._dialogs

    def dialog(self, name):
        hits = self.dialogs().get(name, [])
        if len(hits) != 1:
            raise pi.PortError(f'대화 {name} {len(hits)}줄(1줄이어야 함)')
        return hits[0]

    def sym(self, ops):
        return [sym(o, self.N, self.kinds) for o in ops]


def simple_index(mod, anchor, where):
    hits = [i for i, (_, ops) in enumerate(mod.simple()) if mod.sym(ops[:len(anchor)]) == list(anchor)]
    if len(hits) != 1:
        raise pi.PortError(f'{where}: 단순 트리거 {anchor[:2]} {len(hits)}개(1개여야 함)')
    return hits[0]


# ------------------------------------------------------------------ 훅 수집
def collect(p, keys, catalog):
    """p(FeaturePorter)로 pandol 연산을 변환해 적용할 편집 목록을 만든다."""
    src, dst = Module(p.src, p.SN), Module(p.dst, {k: list(v) for k, v in p.DN.items()})
    edits = []
    for key in keys:
        for h in catalog[key].get('hooks', []):
            w = f'{key}/{h["type"]}'
            t = h['type']
            if t == 'simple_trigger':
                if 'ops' in h:          # 기호로 쓴 새 단순 트리거
                    iv, ops = h['interval'], assemble(h['ops'], src, w)
                else:
                    i = h['src_index'] if 'src_index' in h else simple_index(src, h['src_anchor'], w)
                    if 'src_anchor' in h and src.sym(src.simple()[i][1][:len(h['src_anchor'])]) != list(h['src_anchor']):
                        raise pi.PortError(f'{w}: 단순 트리거 {i}의 시작이 기준과 다름')
                    iv, ops = src.simple()[i]
                n = sum(1 for e in edits if e['kind'] == 'simple_append' and e['key'] == key)
                edits.append(dict(kind='simple_append', key=key, slot=f'{key}#{n}', interval=iv, ops=p.remap(ops, w)))
            elif t == 'trigger':
                # triggers.txt(검사 주기·지연·재무장이 있는 지도 트리거)를 대상 목록 끝에 붙인다
                if 'cons' in h:          # 기호로 쓴 새 트리거
                    head = [f'{float(x):.6f}' for x in h['head']]
                    cond, cons = assemble(h.get('cond', []), src, w), assemble(h['cons'], src, w)
                else:
                    i = h['src_index']; head, cond, cons = src.triggers()[i]
                    if src.sym((cond + cons)[:len(h['src_anchor'])]) != list(h['src_anchor']):
                        raise pi.PortError(f'{w}: 트리거 {i}의 시작이 기준과 다름')
                n = sum(1 for e in edits if e['kind'] == 'trigger_append' and e['key'] == key)
                edits.append(dict(kind='trigger_append', key=key, slot=f'{key}#{n}', head=list(head), cond=p.remap(cond, w), cons=p.remap(cons, w)))
            elif t == 'mission_trigger':
                trig = [x for x in src.mission_triggers(h['src_mst']) if any(src.sym(b[:len(h['src_anchor'])]) == list(h['src_anchor']) for b in x[1])]
                if len(trig) != 1:
                    raise pi.PortError(f'{w}: 미션 트리거 {len(trig)}개')
                head, bl = trig[0]
                drop = set(h.get('drop', []))
                if drop:
                    found = {s for b in bl for s in src.sym(b)} & drop
                    if found != drop:
                        raise pi.PortError(f'{w}: 뺄 연산을 찾지 못함 {sorted(drop - found)}')
                    bl = [[o for o, s in zip(b, src.sym(b)) if s not in drop] for b in bl]
                new = [p.remap(b, w) for b in bl]
                if h.get('guard'):
                    # 토글이 꺼져 있으면 트리거 전체가 돌지 않게 조건 블록 앞에 '토글 != 0'을 둔다
                    new[0] = [[pi.OPC['eq'] | NEG, [(2 << TAG_SHIFT) | toggle_var(p, catalog[key]), 0]]] + new[0]
                for m in h['targets']:
                    if m not in p.dst_ix['mst']:
                        raise pi.PortError(f'{w}: 대상 미션 없음 {m}')
                    edits.append(dict(kind='mst_append', key=key, mst=m, head=head, blocks=new))
            elif t == 'add_script':
                # 엔진이 이름으로 부르는 콜백(game_*)을 원래 이름 그대로 추가한다
                name = h['script']
                if name in p.dst_ix['script']:
                    raise pi.PortError(f'{w}: 대상에 이미 있는 스크립트 {name}')
                p.keep_names.add(name)
                if 'ops' in h:      # 기호로 다시 쓴 판
                    j = p._append_name('script', name)
                    p.lines.setdefault('script', []).append((j, f'{name} -1', p.remap(assemble(h['ops'], src, w), w)))
                else:
                    p.resolve('script', p.SN['script'].index(name), w)
                edits.append(dict(kind='add_script', key=key, script=name))
            elif t == 'script_drop':
                # 이식한 스크립트에서 대상 흐름을 깨는 연산을 뺀다(원본 기호로 찾는다)
                name = h['script']; sops = src.scripts()[name][2]; drop = set(h['drop'])
                keep = [s not in drop for s in src.sym(sops)]
                if sum(1 for k in keep if not k) == 0:
                    raise pi.PortError(f'{w}: 뺄 연산을 찾지 못함 {sorted(drop)}')
                lines = p.lines.get('script', [])
                k = next((i for i, x in enumerate(lines) if p.DN['script'][x[0]] == name), None)
                if k is None:
                    raise pi.PortError(f'{w}: 이식된 스크립트가 아님 {name}')
                j, head, ops = lines[k]
                # 원본 연산 하나가 여러 연산이 된 레코드(범위 -> 이름 목록, range_lists)는 바뀐 뒤의 자리로 옮겨 뺀다
                pos = [p.out_pos(f'script {name}', i) for i in range(len(sops) + 1)]
                if pos[-1] != len(ops):
                    raise pi.PortError(f'{w}: 이식된 {name}의 연산 수 {len(ops)}가 원본에서 계산한 {pos[-1]}과 다름')
                gone = {x for i, ok in enumerate(keep) if not ok for x in range(pos[i], pos[i + 1])}
                lines[k] = (j, head, [o for i, o in enumerate(ops) if i not in gone])
                edits.append(dict(kind='script_drop', key=key, script=name, dropped=len(keep) - sum(keep)))
            elif t == 'script_insert':
                # 이식한 pandol 스크립트(원래 이름 기준)의 anchor 연산 앞에 기호 연산을 끼운다. optional이면 그 스크립트가 이번 이식에 없을 때 건너뛴다
                name = h['script']; lines = p.lines.get('script', [])
                k = next((i for i, x in enumerate(lines) if p.DN['script'][x[0]] == name), None)
                if k is None:
                    if h.get('optional'):
                        continue
                    raise pi.PortError(f'{w}: 이식된 스크립트가 아님 {name}')
                at = p.out_pos(f'script {name}', find(src.scripts()[name][2], h['anchor'], src.N, src.kinds, w))
                j, head, ops = lines[k]
                lines[k] = (j, head, ops[:at] + p.remap(assemble(h['ops'], src, w), w) + ops[at:])
                edits.append(dict(kind='script_insert', key=key, script=name, at=at, n=len(h['ops'])))
            elif t == 'dialog_guard':
                # 이식한 대화 줄의 조건 맨 앞에 '토글 != 0'(최종 검수 PF-C03). 토글 변수는 그 기능의 메뉴 선택지가 쓰는 것과 같다
                ks = [k for k, n in enumerate(p.added['dlg']) if n == h['dialog']]
                if len(ks) != 1:
                    raise pi.PortError(f'{w}: 이식된 대화 {h["dialog"]} {len(ks)}줄(1줄이어야 함)')
                tk = p.dlg_lines[ks[0]].split(); cond, i = parse_block(tk, 3)
                guard = [pi.OPC['eq'] | NEG, [(2 << TAG_SHIFT) | toggle_var(p, catalog[key]), 0]]
                p.dlg_lines[ks[0]] = ' '.join(tk[:3] + block_tokens([guard] + cond) + tk[i:]) + ' '
                edits.append(dict(kind='dialog_guard', key=key, dialog=h['dialog']))
            elif t == 'menu_option':
                if 'ops' in h:          # 기호로 쓴 새 결과(pandol에 진입점이 없는 기능)
                    cond, cons = [], p.remap(assemble(h['ops'], src, w), w)
                else:
                    r = src.menus()[h['src_menu']]; o = next(x for x in r[5] if x[0] == h['src_option'])
                    cond, cons = p.remap(o[1], w), p.remap(o[3], w)
                if not h.get('always'):          # always: 토글 없이 늘 보이는 선택지(시작 옵션 등)
                    cond = [[pi.OPC['eq'] | NEG, [(2 << TAG_SHIFT) | toggle_var(p, catalog[key]), 0]]] + cond      # 설정 화면이 바꾸는 변수(PF-C09)
                if h.get('after') and not any(x[0] == h['after'] for x in dst.menus()[h['menu']][5]):
                    raise pi.PortError(f'{w}: 대상 메뉴에 기준 선택지 없음 {h["after"]}')
                edits.append(dict(kind='menu_option', key=key, menu=h['menu'], id=h['id'], text='{!}' + h['text'], cond=cond, cons=cons,
                                  before_last=h.get('before_last', False), after=h.get('after')))
            elif t == 'splice':
                sref = h.get('src', '')
                if sref == 'simple:':
                    sref = f'simple:{simple_index(src, h["src_simple"], w)}'
                if 'ops' in h:
                    # 기호로 직접 쓴 연산(pandol 이름 기준)을 조립해 변환한다
                    block = p.remap(assemble(h['ops'], src, w), w)
                elif h.get('src_all'):
                    block = p.remap(src.part(sref, h.get('src_part', 'head')), w)
                else:
                    sops = src.part(sref, h.get('src_part', 'head'))
                    a = find(sops, h['src_from'], src.N, src.kinds, w + ' 원본'); b = blocks_from(sops, a, h.get('blocks', 1), w)
                    block = p.remap(sops[a:b], w)
                tgt, part = h['target'], h.get('part', 'head')
                if tgt.startswith('simple:'):
                    tgt = f'simple:{simple_index(dst, h["target_simple"], w)}'
                tops = dst.part(tgt, part)
                if 'fresh_locals_from' in h:
                    kept = {x for x in locals_in(block) if x < h['fresh_locals_from']}
                    missing = kept - locals_in(tops)
                    if missing:
                        raise pi.PortError(f'{w}: 대상에 없는 지역 변수 {sorted(missing)}')
                    block = relocal(block, h['fresh_locals_from'], max(locals_in(tops) | {-1}) + 1)
                if h['mode'] == 'end':
                    at, cut = len(tops), 0
                elif h['mode'] == 'all':
                    # 부분 전체 교체: 대상이 expect(기호)와 같을 때만(원본이 바뀌었으면 중단). expect는 꼭 적는다(PF-C10)
                    if 'expect' not in h:
                        raise pi.PortError(f'{w}: mode all인 splice 훅에 expect가 없음({tgt} {part})')
                    if dst.sym(tops) != list(h['expect']):
                        raise pi.PortError(f'{w}: 대상 {tgt} {part}가 기대와 다름')
                    at, cut = 0, len(tops)
                else:
                    at = find(tops, h['anchor'], dst.N, dst.kinds, w + ' 대상'); cut = len(h['anchor']) if h['mode'] == 'replace' else 0
                    if h['mode'] == 'after':
                        at += len(h['anchor'])
                    elif h['mode'] not in ('before', 'replace', 'all'):
                        raise pi.PortError(f'{w}: 알 수 없는 mode {h["mode"]}')
                edits.append(dict(kind='splice', key=key, target=tgt, part=part, at=at, cut=cut, ops=block))
            elif t == 'replace_record':
                sops = src.part(h['src'], 'head'); tops = dst.part(h['target'], 'head')
                sm = difflib.SequenceMatcher(None, dst.sym(tops), src.sym(sops), autojunk=False)
                bad = [x for x in sm.get_opcodes() if x[0] not in ('equal', 'insert')]
                if bad:
                    raise pi.PortError(f'{w}: pandol 레코드가 끼워 넣기 외의 차이를 가짐 {bad[:3]}')
                ins = [(i1, j1, j2) for tag, i1, i2, j1, j2 in sm.get_opcodes() if tag == 'insert']
                new = p.remap(sops, w)
                # 끼워 넣기를 뒤에서부터 splice 편집으로 기록한다(시험이 되돌릴 수 있게)
                for i1, j1, j2 in sorted(ins, reverse=True):
                    edits.append(dict(kind='splice', key=key, target=h['target'], part='head', at=i1, cut=0, ops=new[j1:j2]))
            else:
                raise pi.PortError(f'{w}: 알 수 없는 훅 종류')
    return edits


# ------------------------------------------------------------------ 적용
def _ops_line(ops):
    return ' '.join(block_tokens(ops))


PLACEHOLDER_INTERVAL = '1000000.000000'


def apply(out, edits, simple_layout=None, trigger_layout=None):
    """out 폴더의 txt에 편집을 적용한다. 같은 레코드의 splice는 뒤 위치부터 적용한다.
    simple_layout·trigger_layout: 추가 단순 트리거·트리거의 고정 순서(슬롯 이름). 고르지 않은 슬롯은 빈 트리거로 자리를 지킨다.
    편집이 하나도 없어도 배치가 있으면 자리표는 붙인다(PF-C06: 기능을 빼도 뒤 단계가 붙이는 트리거의 번호가 그대로다)."""
    if not edits and not simple_layout and not trigger_layout:
        return []
    names = pi.names_of(out); mod = Module(out, names)
    groups = {}
    for e in edits:
        if e['kind'] == 'splice':
            groups.setdefault((e['target'], e['part']), []).append(e)
    new_parts = {}
    for (tgt, part), es in groups.items():
        ops = [list(o) for o in mod.part(tgt, part)]
        for e in sorted(es, key=lambda x: x['at'], reverse=True):
            ops[e['at']:e['at'] + e['cut']] = e['ops']
        new_parts[(tgt, part)] = ops
    # 스크립트
    S = read_lines(os.path.join(out, 'scripts.txt')); changed = False
    for (tgt, part), ops in new_parts.items():
        if tgt.startswith('script:'):
            name = tgt.split(':', 1)[1]; k = next(i for i, x in enumerate(S) if x.split()[:1] == [name] and len(x.split()) == 2)
            S[k + 1] = ' ' + _ops_line(ops) + ' '; changed = True
    if changed:
        write_lines(os.path.join(out, 'scripts.txt'), S)
    # 메뉴(조건·결과 편집, 옵션 추가)
    M = read_lines(os.path.join(out, 'menus.txt')); changed = False
    menu_edits = {}
    for (tgt, part), ops in new_parts.items():
        if tgt.startswith('menu:'):
            menu_edits.setdefault(tgt.split(':', 1)[1], {})[part] = ops
    for e in edits:
        if e['kind'] == 'menu_option':
            menu_edits.setdefault(e['menu'], {}).setdefault('_add', []).append(e)
    for name, ch in menu_edits.items():
        k = next(i for i, x in enumerate(M) if x.split()[:1] == [name])
        r = mod.menus()[name]; _, flags, text, mesh, cond, opts = r
        if 'head' in ch:
            cond = ch['head']
        opts = [list(o) for o in opts]
        for o in opts:
            for which, pos in (('cond', 1), ('cons', 3)):
                if f'option:{o[0]}:{which}' in ch:
                    o[pos] = ch[f'option:{o[0]}:{which}']
        for e in ch.get('_add', []):
            at = len(opts) - 1 if e.get('before_last') and opts else len(opts)
            if e.get('after'):
                at = next(i for i, o in enumerate(opts) if o[0] == e['after']) + 1
            opts.insert(at, [e['id'], e['cond'], _txt(e['text']), e['cons'], '.'])
        M[k] = f'{name} {flags} {text} {mesh} {_ops_line(cond)} {len(opts)}'
        M[k + 1] = ' ' + ' '.join(f'{a} {_ops_line(b)} {c} {_ops_line(d)} {e} ' for a, b, c, d, e in opts)
        changed = True
    if changed:
        write_lines(os.path.join(out, 'menus.txt'), M)
    # 대화
    dl = {tgt[4:]: {} for (tgt, part) in new_parts if tgt.startswith('dlg:')}
    for (tgt, part), ops in new_parts.items():
        if tgt.startswith('dlg:'):
            dl[tgt[4:]][part] = ops
    if dl:
        Cv = read_lines(os.path.join(out, 'conversation.txt'))
        for name, ch in dl.items():
            d = mod.dialog(name); t = d['toks']
            cond = ch.get('cond', d['cond']); cons = ch.get('cons', d['cons'])
            Cv[d['line']] = ' '.join(t[:3] + block_tokens(cond) + t[d['text_at']:d['text_at'] + 2] + block_tokens(cons) + t[d['rest_at']:]) + ' '
        write_lines(os.path.join(out, 'conversation.txt'), Cv)
    # 단순 트리거
    T = read_lines(os.path.join(out, 'simple_triggers.txt')); changed = False
    for (tgt, part), ops in new_parts.items():
        if tgt.startswith('simple:'):
            i = int(tgt.split(':')[1]); iv = T[2 + i].split()[0]
            T[2 + i] = f'{iv}  ' + _ops_line(ops) + ' '; changed = True
    add = [e for e in edits if e['kind'] == 'simple_append']
    if add or simple_layout:      # 트리거(아래)와 같은 조건, 같은 순서 규칙(PF-C06)
        by = {e['slot']: e for e in add}
        order = list(simple_layout or []) + [e['slot'] for e in add if e['slot'] not in (simple_layout or [])]
        add = [by.get(sl, dict(kind='simple_append', key='', slot=sl, interval=PLACEHOLDER_INTERVAL, ops=[])) for sl in order]
    if add:
        body, tail = pi.split_tail(T); n = int(body[1].strip())
        body[1] = body[1].replace(body[1].strip(), str(n + len(add)))
        body += [f'{float(e["interval"]):.6f}  ' + _ops_line(e['ops']) + ' ' for e in add]      # 다른 줄과 같은 소수 6자리(최종 검수 PF-C12)
        T = body + [''] * max(tail, 1); changed = True
    if changed:
        write_lines(os.path.join(out, 'simple_triggers.txt'), T)
    # 지도 트리거(triggers.txt): 고정 순서로 끝에 붙이고, 고르지 않은 자리는 빈 트리거로 지킨다
    add = [e for e in edits if e['kind'] == 'trigger_append']
    if add or trigger_layout:
        by = {e['slot']: e for e in add}
        order = list(trigger_layout or []) + [e['slot'] for e in add if e['slot'] not in (trigger_layout or [])]
        add = [by.get(sl, dict(kind='trigger_append', key='', slot=sl, head=[PLACEHOLDER_INTERVAL, '0.000000', '0.000000'], cond=[], cons=[])) for sl in order]
    if add:
        T = read_lines(os.path.join(out, 'triggers.txt')); body, tail = pi.split_tail(T); n = int(body[1].strip())
        body[1] = body[1].replace(body[1].strip(), str(n + len(add)))
        body += [' '.join(e['head']) + '  ' + _ops_line(e['cond']) + '  ' + _ops_line(e['cons']) + ' ' for e in add]
        write_lines(os.path.join(out, 'triggers.txt'), body + [''] * max(tail, 1))
    # 미션 트리거
    add = [e for e in edits if e['kind'] == 'mst_append']
    if add:
        L = read_lines(os.path.join(out, 'mission_templates.txt'))
        for m in sorted({e['mst'] for e in add}, key=lambda m: -next(k for k, x in enumerate(L) if x.split()[:1] == [m])):
            i = next(k for k, x in enumerate(L) if x.split()[:1] == [m])
            n = int(L[i + 3].split()[0])
            if n == 0:
                raise pi.PortError(f'{m}: 출현 항목 0개 미션은 처리하지 않음')
            c = i + 3 + n; nt = int(L[c].strip())
            new = [' '.join(e['head']) + '  ' + ' '.join(_ops_line(b) for b in e['blocks']) + ' ' for e in add if e['mst'] == m]
            L[c] = L[c].replace(L[c].strip(), str(nt + len(new)))
            L[c + 1 + nt:c + 1 + nt] = new
        write_lines(os.path.join(out, 'mission_templates.txt'), L)
    return [{k: v for k, v in e.items() if k not in ('ops', 'cond', 'cons', 'blocks')} | {'n_ops': len(e.get('ops', []))} for e in edits]


def _txt(s):
    return s.replace(' ', '_').encode('utf-8').decode('latin-1').translate(pi._PROTECT)
