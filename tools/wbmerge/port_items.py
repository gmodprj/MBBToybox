"""출발 모듈의 아이템과 아이템 트리거를 이름 기준으로 대상 모듈 끝에 이식한다.

사용: py -I -X utf8 port_items.py --src <출발> --dst <대상> --list <id 목록 csv|none> --out <출력> [--keep-merchandise]

- 대상의 기존 레코드는 바꾸지 않는다. 새 레코드는 각 목록의 끝에만 추가한다.
- 트리거가 참조하는 파티클·사운드·문자열·변수·스크립트가 대상에 없으면 함께 추가한다.
- 병종·파티·기술 등 대상에 없으면 안 되는 ID는 오류로 중단한다.
- 출력 폴더에는 대상의 txt 전체를 복사한 뒤 바뀐 파일만 덮어쓴다. 게임 Modules 아래로는 출력하지 않는다.
- 미션 트리거는 다루지 않는다.
"""
import argparse
import csv
import json
import os
import re
import shutil
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from wbfmt import read_lines, write_lines, load_names, uniq, parse_block, block_tokens, TAG_NAMES, TAG_SHIFT, IDX_MASK, _PROTECT
from sigs import param_kinds, UNTAGGED_KINDS, SIG, OPCODE_MASK

ITP_MERCHANDISE = 0x10000
KINDS = dict(TAG_NAMES); KINDS[19] = 'skl'
NO_REMAP_TAGS = {0, 1, 17}          # 값, 레지스터, 지역 변수
APPENDABLE = {'psys', 'snd', 'str', 'qstr', 'var', 'script', 'itm'}
NO_TROOP = 0x7FFFFFF0               # 어떤 병종 번호와도 같지 않은 값


def op_name(opc):
    s = SIG.get(opc & OPCODE_MASK)
    return s[0] if s else str(opc & OPCODE_MASK)


OPC = {v[0]: k for k, v in SIG.items()}
NEG = 0x80000000


def aoe_guard(target):
    """범위 피해 직전 조건: 살아 있는 사람이고 플레이어의 아군이 아닌 대상만 맞힌다."""
    return [[OPC['agent_is_alive'], [target]], [OPC['agent_is_human'], [target]], [OPC['agent_is_ally'] | NEG, [target]]]


def guard_aoe(ops):
    """try_for_agents 반복 변수에 피해를 주는 연산 앞에 aoe_guard를 넣는다. (새 연산, 삽입 수)"""
    out = []; loops = []; n = 0
    for opc, args in ops:
        name = op_name(opc)
        if name == 'try_for_agents':
            loops.append(args[0])
        elif name.startswith('try_'):
            loops.append(None)
        elif name == 'end_try' and loops:
            loops.pop()
        if name == 'agent_deliver_damage_to_agent' and len(args) > 1 and args[1] in [x for x in loops if x is not None]:
            out += aoe_guard(args[1]); n += 1
        out.append([opc, args])
    return out, n


def inert_trigger(ops):
    """트리거 최상위의 eq 조건이 NO_TROOP와 비교하면 그 트리거는 실행되지 않는다."""
    depth = 0
    for opc, args in ops:
        n = op_name(opc)
        if n == 'end_try':
            depth -= 1
        elif n.startswith('try_'):
            depth += 1
        elif depth == 0 and n == 'eq' and not opc & 0xC0000000 and NO_TROOP in args:
            return True
    return False


class PortError(Exception):
    pass


def skill_names(d):
    return uniq([x.split()[0] for x in read_lines(os.path.join(d, 'skills.txt')) if x.startswith('skl_')])


def read_any(path):
    """줄바꿈이 CRLF·LF로 섞인 모듈 파일도 읽는다(pandol의 scripts·factions)."""
    with open(path, 'rb') as f:
        return re.split(r'\r?\n', f.read().decode('latin-1').translate(_PROTECT))


def faction_names(d):
    """모듈마다 세력 줄의 앞 숫자 형식이 달라 줄 안의 fac_ 토큰으로 읽는다."""
    L = read_any(os.path.join(d, 'factions.txt')); out = []
    for x in L[2:]:
        t = x.split()
        if t and t[0].startswith('fac_'):
            out.append(t[0])
        elif len(t) > 1 and t[1].startswith('fac_'):
            out.append(t[1])
    if len(out) != int(L[1].strip()):
        raise PortError(f'{d}: 세력 수 {len(out)} / 헤더 {L[1].strip()}')
    return uniq(out)


def script_table(d):
    """스크립트를 토큰으로 읽어 [(이름, 플래그, 연산)] 순서 목록으로 돌려준다."""
    with open(os.path.join(d, 'scripts.txt'), 'rb') as f:
        t = f.read().decode('latin-1').translate(_PROTECT).split()
    n = int(t[3]); i = 4; rows = []
    for _ in range(n):
        name, flag = t[i], t[i + 1]; ops, i = parse_block(t, i + 2); rows.append((name, flag, ops))
    if i != len(t):
        raise PortError(f'{d}: scripts.txt 끝 불일치')
    return rows


def names_of(d):
    n = load_names(d); n['skl'] = skill_names(d); n['fac'] = faction_names(d)
    n['script'] = uniq([r[0] for r in script_table(d)])
    return n


def split_tail(lines):
    """끝의 빈 줄을 떼어 (본문, 빈 줄 수)로 돌려준다."""
    k = len(lines)
    while k and not lines[k - 1].strip():
        k -= 1
    return lines[:k], len(lines) - k


def item_records(d):
    L = read_lines(os.path.join(d, 'item_kinds1.txt')); recs = []; i = 2
    while i < len(L):
        if not L[i].startswith(' itm_'):
            i += 1; continue
        nf = int(L[i + 1].strip()); fac = L[i + 1:i + 2 + (1 if nf else 0)]
        k = i + 1 + len(fac); nt = int(L[k].strip())
        recs.append(dict(head=L[i], fac=fac, nt=L[k], trig=L[k + 1:k + 1 + nt])); i = k + 1 + nt
    return recs


def parse_item_trigger(line):
    t = line.split(); ops, end = parse_block(t, 1)
    if end != len(t):
        raise PortError(f'아이템 트리거 끝 불일치: {line[:60]}')
    return t[0], ops


def sound_tables(d):
    L = read_lines(os.path.join(d, 'sounds.txt')); ns = int(L[1].strip()); samples = L[2:2 + ns]
    nsnd = int(L[2 + ns].strip()); snds = L[3 + ns:3 + ns + nsnd]
    return L, ns, samples, nsnd, snds


class Porter:
    def __init__(self, src, dst, ids, keep_merch=False, unlock=False):
        self.src, self.dst, self.keep_merch, self.unlock = src, dst, keep_merch, unlock
        self.unlocked = {}
        self.SN, self.DN = names_of(src), names_of(dst)
        self.dst_ix = {k: {n: i for i, n in enumerate(v)} for k, v in self.DN.items()}
        self.added = {k: [] for k in APPENDABLE}; self.errors = []; self.raw = {}
        self.gated = {}; self.range_warn = []; self.trigger_state = {}
        self.src_items = item_records(src)
        unknown = [x for x in ids if x not in self.SN['itm']]
        dup = [x for x in ids if x in self.dst_ix['itm']]
        if unknown or dup:
            raise PortError(f'목록 오류: 출발 모듈에 없음 {unknown[:5]}, 대상에 이미 있음 {dup[:5]}')
        self.want, self.auto_added = self._expand_ranges(ids)
        for x in self.want:      # 아이템 번호를 먼저 배정해 서로 참조할 수 있게 한다
            self._append_name('itm', x)
        self.lines = {}          # 추가할 레코드 줄

    def _expand_ranges(self, ids):
        """아이템 범위 연산의 구간을 함께 옮기고 출발 모듈 순서를 유지해 구간이 연속되게 한다."""
        ix = {n: k for k, n in enumerate(self.SN['itm'])}; want = set(ids); st = list(ids)
        while st:
            r = self.src_items[ix[st.pop()]]
            for x in r['trig']:
                for opc, args in parse_item_trigger(x)[1]:
                    if op_name(opc) not in ('is_between', 'try_for_range', 'try_for_range_backwards', 'store_random_in_range') or len(args) < 3:
                        continue
                    a, b = args[1], args[2]
                    if a > 0 and b > 0 and a >> TAG_SHIFT == 4 and b >> TAG_SHIFT == 4:
                        for n in self.SN['itm'][a & IDX_MASK:(b & IDX_MASK) + 1]:
                            if n not in want and n not in self.dst_ix['itm']:
                                want.add(n); st.append(n)
        return sorted(want, key=ix.get), sorted(want - set(ids), key=ix.get)

    # ---------------------------------------------------------- 이름 추가
    def _append_name(self, kind, name):
        j = len(self.DN[kind]); self.DN[kind].append(name); self.dst_ix[kind][name] = j; self.added[kind].append(name)
        return j

    def _src_raw(self, kind):
        if kind in self.raw:
            return self.raw[kind]
        p = lambda f: os.path.join(self.src, f)
        if kind in ('str', 'qstr'):
            prefix = kind + '_'; f = 'strings.txt' if kind == 'str' else 'quick_strings.txt'
            r = [x for x in read_lines(p(f)) if x.startswith(prefix)]
        elif kind == 'psys':
            L, _ = split_tail(read_lines(p('particle_systems.txt')))
            st = [i for i, x in enumerate(L) if x.startswith('psys_')] + [len(L)]
            r = [L[a:b] for a, b in zip(st, st[1:])]
        elif kind == 'script':
            r = {n: (f'{a} {b}', ops) for n, (a, b, ops) in zip(self.SN['script'], script_table(self.src))}
        elif kind == 'snd':
            _, _, samples, _, snds = sound_tables(self.src); r = (samples, snds)
        else:
            r = None
        self.raw[kind] = r
        return r

    def resolve(self, kind, i, where):
        names = self.SN.get(kind)
        if names is None:
            self.errors.append(f'{where}: 처리할 수 없는 ID 종류 {kind}'); return i
        if not 0 <= i < len(names):
            self.errors.append(f'{where}: {kind} 번호 {i} 범위 밖'); return i
        n = names[i]; j = self.dst_ix[kind].get(n)
        if j is not None:
            return j
        if kind not in APPENDABLE or kind == 'itm':
            self.errors.append(f'{where}: 대상에 없는 {kind} {n}'); return i
        j = self._append_name(kind, n)
        if kind == 'script':
            head, ops = self._src_raw('script')[n]
            self.lines.setdefault('script', []).append((j, head, self.remap(ops, f'script {n}')))
        elif kind == 'var':
            pass
        else:
            self._src_raw(kind)
        return j

    # ---------------------------------------------------------- 연산 변환
    def _missing_troop(self, a):
        return a > 0 and a >> TAG_SHIFT == 5 and (a & IDX_MASK) < len(self.SN['trp']) and self.SN['trp'][a & IDX_MASK] not in self.dst_ix['trp']

    def _check_range(self, opc, args, where):
        """ID 범위 연산의 양 끝 사이에 든 이름이 두 모듈에서 같은지 확인한다."""
        name = op_name(opc); span = {'is_between': (1, 2), 'try_for_range': (1, 2), 'try_for_range_backwards': (1, 2), 'store_random_in_range': (1, 2)}.get(name)
        if not span or len(args) <= span[1]:
            return
        a, b = args[span[0]], args[span[1]]; ta, tb = (a >> TAG_SHIFT if a > 0 else 0), (b >> TAG_SHIFT if b > 0 else 0)
        if ta != tb or ta not in KINDS or KINDS[ta] not in self.SN:
            return
        k = KINDS[ta]; S, D = self.SN[k], self.DN[k]; x, y = a & IDX_MASK, b & IDX_MASK
        if not (x < len(S) and y <= len(S)) or (y < len(S) and S[y] not in self.dst_ix[k]) or S[x] not in self.dst_ix[k]:
            self.range_warn.append((where, name, k, 'endpoint')); return
        p = set(S[x:y]); q = set(D[self.dst_ix[k][S[x]]:(self.dst_ix[k][S[y]] if y < len(S) else len(D))])
        if p != q:
            self.range_warn.append((where, name, k, S[x], S[y] if y < len(S) else 'end', len(p), len(q)))

    def remap(self, ops, where):
        out = []
        for opc, args in ops:
            kinds = param_kinds(opc) or []; na = []
            self._check_range(opc, args, where)
            for p, a in enumerate(args):
                tag = a >> TAG_SHIFT if a > 0 else 0
                if op_name(opc) in ('eq', 'neq') and self._missing_troop(a):
                    # 대상에 없는 병종과의 비교는 어떤 병종과도 같지 않은 값으로 바꾼다(해당 NPC 전용 분기가 꺼진다)
                    self.gated.setdefault(where, set()).add(self.SN['trp'][a & IDX_MASK])
                    a = (5 << TAG_SHIFT) | self.dst_ix['trp']['trp_player'] if self.unlock else NO_TROOP
                elif tag in NO_REMAP_TAGS:
                    if tag == 0 and a >= 0 and p < len(kinds) and kinds[p] in UNTAGGED_KINDS and kinds[p] in self.SN and a < len(self.SN[kinds[p]]):
                        a = self.resolve(kinds[p], a, where)
                elif tag in KINDS:
                    a = (tag << TAG_SHIFT) | self.resolve(KINDS[tag], a & IDX_MASK, where)
                else:
                    self.errors.append(f'{where}: 처리할 수 없는 태그 {tag}')
                na.append(a)
            out.append([opc, na])
        return out

    # ---------------------------------------------------------- 레코드 구성
    def item_lines(self, name):
        r = self.src_items[self.SN['itm'].index(name)]; t = r['head'].split(); nm = int(t[3]); fi = 4 + 2 * nm
        if not self.keep_merch:
            t[fi] = str(int(t[fi]) & ~ITP_MERCHANDISE)
        fac = [' 0']
        if len(r['fac']) > 1:
            ids = []
            for x in r['fac'][1].split():
                n = self.SN['fac'][int(x)]; j = self.dst_ix['fac'].get(n)
                if j is None:
                    self.errors.append(f'{name}: 대상에 없는 세력 {n}')
                else:
                    ids.append(j)
            fac = [f' {len(ids)}'] + ([' ' + ' '.join(map(str, ids))] if ids else [])
        trig = []; active = inert = 0; seen_unlocked = set()
        for x in r['trig']:
            ev, ops = parse_item_trigger(x); new = self.remap(ops, name)
            if self.unlock and any(op_name(o) in ('eq', 'neq') and any(self._missing_troop(v) for v in a) for o, a in ops):
                # 여러 NPC용으로 복제된 같은 스킬은 플레이어에게 한 번만 발동하게 한다
                key = (ev, json.dumps(new)); u = self.unlocked.setdefault(name, dict(triggers=0, duplicates=0))
                if key in seen_unlocked:
                    u['duplicates'] += 1; continue
                seen_unlocked.add(key); u['triggers'] += 1
                new, g = guard_aoe(new); u['aoe_guards'] = u.get('aoe_guards', 0) + g
            if float(ev) != -50.0:
                if inert_trigger(new):
                    inert += 1
                else:
                    active += 1
            trig.append(f'{ev}  ' + ' '.join(block_tokens(new)) + ' ')
        self.trigger_state[name] = dict(active=active, inert=inert)
        return [' ' + ' '.join(t)] + fac + [str(len(trig))] + trig + ['']

    def run(self, out):
        recs = [self.item_lines(n) for n in self.want]
        if self.errors:
            raise PortError('\n'.join(sorted(set(self.errors))[:40]))
        os.makedirs(out, exist_ok=True)
        for f in os.listdir(self.dst):
            if f.endswith('.txt'):
                shutil.copyfile(os.path.join(self.dst, f), os.path.join(out, f))
        if self.want:
            self._write_items(out, recs); self._write_named(out, 'var')
            self._write_named(out, 'str'); self._write_named(out, 'qstr')
            self._write_psys(out); self._write_sounds(out); self._write_scripts(out)
        return {k: list(v) for k, v in self.added.items()}

    def _write_items(self, out, recs):
        L = read_lines(os.path.join(self.dst, 'item_kinds1.txt')); body, tail = split_tail(L)
        body[1] = body[1].replace(body[1].strip(), str(len(self.DN['itm'])))
        body.append('')
        for r in recs:
            body += r
        body, _ = split_tail(body)
        write_lines(os.path.join(out, 'item_kinds1.txt'), body + [''] * max(tail, 1))

    def _write_named(self, out, kind):
        if not self.added[kind]:
            return
        if kind == 'var':
            L = read_lines(os.path.join(self.dst, 'variables.txt')); body, tail = split_tail(L)
            write_lines(os.path.join(out, 'variables.txt'), body + self.added['var'] + [''] * tail)
            return
        f = 'strings.txt' if kind == 'str' else 'quick_strings.txt'; hdr = 1 if kind == 'str' else 0
        L = read_lines(os.path.join(self.dst, f)); body, tail = split_tail(L)
        body[hdr] = body[hdr].replace(body[hdr].strip(), str(len(self.DN[kind])))
        rx = self._src_raw(kind); ix = {n: k for k, n in enumerate(self.SN[kind])}
        write_lines(os.path.join(out, f), body + [rx[ix[n]] for n in self.added[kind]] + [''] * tail)

    def _write_psys(self, out):
        if not self.added['psys']:
            return
        L = read_lines(os.path.join(self.dst, 'particle_systems.txt')); body, tail = split_tail(L)
        body[1] = body[1].replace(body[1].strip(), str(len(self.DN['psys'])))
        rx = self._src_raw('psys'); ix = {n: k for k, n in enumerate(self.SN['psys'])}
        for n in self.added['psys']:
            body += rx[ix[n]]
        write_lines(os.path.join(out, 'particle_systems.txt'), body + [''] * tail)

    def _write_sounds(self, out):
        if not self.added['snd']:
            return
        L, ns, samples, nsnd, snds = sound_tables(self.dst); ssam, ssnd = self._src_raw('snd')
        sname = lambda x: x.split()[0]
        have = {sname(x): k for k, x in enumerate(samples)}; samples = list(samples); snds = list(snds)
        ix = {n: k for k, n in enumerate(self.SN['snd'])}
        for n in self.added['snd']:
            t = ssnd[ix[n]].split(); new = t[:3]
            for k in range(int(t[2])):
                raw = ssam[int(t[3 + 2 * k])]; f = sname(raw)
                if f not in have:
                    have[f] = len(samples); samples.append(raw)
                new += [str(have[f]), t[4 + 2 * k]]
            snds.append(' '.join(new) + ' ')
        rest = L[3 + ns + nsnd:]
        write_lines(os.path.join(out, 'sounds.txt'), [L[0], L[1].replace(L[1].strip(), str(len(samples)))] + samples
                    + [L[2 + ns].replace(L[2 + ns].strip(), str(len(snds)))] + snds + rest)

    def _write_scripts(self, out):
        new = sorted(self.lines.get('script', []), key=lambda x: x[0])
        if not new:
            return
        L = read_lines(os.path.join(self.dst, 'scripts.txt')); body, tail = split_tail(L)
        body[1] = body[1].replace(body[1].strip(), str(len(self.DN['script'])))
        for _, head, ops in new:
            body += [head, ' ' + ' '.join(block_tokens(ops)) + ' ']
        write_lines(os.path.join(out, 'scripts.txt'), body + [''] * tail)


def read_list(p):
    if p == 'none':
        return []
    with open(p, encoding='utf-8-sig', newline='') as f:
        return [r['item_id'] for r in csv.DictReader(f)]


def main():
    a = argparse.ArgumentParser()
    a.add_argument('--src', required=True); a.add_argument('--dst', required=True); a.add_argument('--list', required=True)
    a.add_argument('--out', required=True); a.add_argument('--keep-merchandise', action='store_true')
    a.add_argument('--unlock-npc-skills', action='store_true', help='대상에 없는 NPC 전용 조건을 플레이어 조건으로 바꾼다')
    o = a.parse_args()
    if os.sep + 'Modules' + os.sep in os.path.abspath(o.out) + os.sep:
        raise SystemExit('게임 Modules 아래로는 출력하지 않는다')
    p = Porter(o.src, o.dst, read_list(o.list), o.keep_merchandise, o.unlock_npc_skills)
    try:
        added = p.run(o.out)
    except PortError as e:
        raise SystemExit(f'이식 중단:\n{e}')
    print('범위 때문에 자동 추가한 아이템', p.auto_added)
    log = dict(added=added, auto_added=p.auto_added, unlock=p.unlock, unlocked=p.unlocked, npc_gated={k: sorted(v) for k, v in p.gated.items()}, trigger_state=p.trigger_state, range_warnings=p.range_warn)
    json.dump(log, open(os.path.join(o.out, 'port_log.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
    st = p.trigger_state
    print({k: len(v) for k, v in added.items()})
    print('NPC 전용 분기가 있는 아이템', len(p.gated), '전투 트리거가 전부 꺼진 아이템', sum(1 for v in st.values() if v['inert'] and not v['active']),
          '일부만 꺼진 아이템', sum(1 for v in st.values() if v['inert'] and v['active']), '범위 경고', len(p.range_warn))
    for w in sorted({str(x[1:]) for x in p.range_warn})[:12]:
        print('  범위', w)


if __name__ == '__main__':
    main()
