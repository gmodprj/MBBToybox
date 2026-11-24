"""Mount&Blade Warband 컴파일 모듈(txt) 파서/직렬화 도구.

ID 연산자 인코딩: value = (tag << 56) | index
태그: 1 reg, 2 global var, 3 string, 4 item, 5 troop, 6 faction, 7 quest, 8 party_tpl,
      9 party, 10 scene, 11 mission_tpl, 12 menu, 13 script, 14 particle_sys,
      15 scene_prop, 16 sound, 17 local var, 18 map_icon, 19 skill, 20 mesh,
      21 presentation, 22 quick_string, 23 track, 24 tableau, 25 animation
"""
import os
import re

ENC = 'latin-1'
TAG_SHIFT = 56
IDX_MASK = (1 << TAG_SHIFT) - 1
TAG_NAMES = {
    2: 'var', 3: 'str', 4: 'itm', 5: 'trp', 6: 'fac', 7: 'qst', 8: 'pt', 9: 'p', 10: 'scn',
    11: 'mst', 12: 'menu', 13: 'script', 14: 'psys', 15: 'spr', 16: 'snd', 18: 'icon',
    21: 'prsnt', 22: 'qstr', 23: 'track', 24: 'tab',
}


# latin-1로 읽으면 UTF-8 한글의 0x85·0xA0 바이트가 str.split()에서 공백으로 처리된다.
# 읽을 때 사용자 영역 문자로 바꾸고 쓸 때 되돌려 바이트를 그대로 보존한다.
_PROTECT = {0x85: 0xE085, 0xA0: 0xE0A0}
_RESTORE = {v: k for k, v in _PROTECT.items()}


def read_lines(path):
    with open(path, 'rb') as f:
        return f.read().decode(ENC).translate(_PROTECT).split('\r\n')


def write_lines(path, lines):
    with open(path, 'wb') as f:
        f.write('\r\n'.join(lines).translate(_RESTORE).encode(ENC))


# ---------------------------------------------------------------- 이름 목록
def names_from_regex(path, rx, skip=0):
    out = []
    r = re.compile(rx)
    for ln in read_lines(path)[skip:]:
        m = r.match(ln)
        if m:
            out.append(m.group(1))
    return out


def uniq(names):
    """중복 이름을 등장 순번으로 고유화: 두 번째부터 'name#2', 'name#3' ...
    (PoP 원본에도 str 26개·trp 3개·itm/spr/snd 각 1개가 같은 이름으로 두 번 나온다)"""
    seen = {}; out = []
    for n in names:
        seen[n] = seen.get(n, 0) + 1
        out.append(n if seen[n] == 1 else f'{n}#{seen[n]}')
    return out


def header_like(template, value):
    """원문 헤더 줄 형식(앞 공백 등)을 유지한 채 숫자만 바꾼다."""
    return template.replace(template.strip(), str(value)) if template.strip() else str(value)


def load_names(d):
    """ID 종류별 이름 목록(인덱스 순서, 중복 이름은 uniq로 고유화)."""
    return {k: uniq(v) for k, v in _load_names_raw(d).items()}


def _load_names_raw(d):
    p = lambda f: os.path.join(d, f)
    n = {}
    n['var'] = [x for x in read_lines(p('variables.txt')) if x.strip()]
    n['str'] = names_from_regex(p('strings.txt'), r'^(str_\S+)')
    n['qstr'] = names_from_regex(p('quick_strings.txt'), r'^(qstr_\S+)')
    n['itm'] = names_from_regex(p('item_kinds1.txt'), r'^ (itm_\S+)')
    n['trp'] = names_from_regex(p('troops.txt'), r'^(trp_\S+)')
    n['fac'] = names_from_regex(p('factions.txt'), r'^(?:\d+ )?(fac_\S+)')   # 첫 줄 외에는 '0 fac_x' 형식
    n['qst'] = names_from_regex(p('quests.txt'), r'^(qst_\S+)')
    n['pt'] = names_from_regex(p('party_templates.txt'), r'^(pt_\S+)')
    n['p'] = names_from_regex(p('parties.txt'), r'^\s*\d+ \d+ \d+ (p_\S+)')
    n['scn'] = names_from_regex(p('scenes.txt'), r'^(scn_\S+)')
    n['mst'] = names_from_regex(p('mission_templates.txt'), r'^(mst_\S+)')
    n['menu'] = names_from_regex(p('menus.txt'), r'^(menu_\S+)')
    n['script'] = names_from_regex(p('scripts.txt'), r'^(\S+) -1$', skip=2)
    n['psys'] = names_from_regex(p('particle_systems.txt'), r'^(psys_\S+)')
    n['spr'] = names_from_regex(p('scene_props.txt'), r'^(spr_\S+)')
    n['snd'] = names_from_regex(p('sounds.txt'), r'^(snd_\S+)')
    n['prsnt'] = names_from_regex(p('presentations.txt'), r'^(prsnt_\S+)')
    n['tab'] = names_from_regex(p('tableau_materials.txt'), r'^(tab_\S+)')
    n['state'] = [x for x in read_lines(p('dialog_states.txt')) if x.strip()]
    return n


# ---------------------------------------------------------------- 연산 블록
def parse_block(tok, i):
    """tok[i]부터 '개수 (opcode nargs args...)*' 블록을 읽어 (ops, 다음 인덱스) 반환."""
    n = int(tok[i]); i += 1
    ops = []
    for _ in range(n):
        opc = int(tok[i]); na = int(tok[i + 1])
        args = [int(x) for x in tok[i + 2:i + 2 + na]]
        ops.append([opc, args]); i += 2 + na
    return ops, i


def block_tokens(ops):
    out = [str(len(ops))]
    for opc, args in ops:
        out += [str(opc), str(len(args))] + [str(a) for a in args]
    return out


def remap_ops(ops, remap):
    """remap(tag, idx) -> new idx. 태그가 붙은 피연산자만 변환."""
    res = []
    for opc, args in ops:
        na = []
        for a in args:
            if a > 0:
                tag = a >> TAG_SHIFT
                if tag in TAG_NAMES:
                    a = (tag << TAG_SHIFT) | remap(tag, a & IDX_MASK)
            na.append(a)
        res.append([opc, na])
    return res


def ops_refs(ops):
    for opc, args in ops:
        for a in args:
            if a > 0 and (a >> TAG_SHIFT) in TAG_NAMES:
                yield a >> TAG_SHIFT, a & IDX_MASK


class IdMapper:
    """출발 모듈(src)의 ID를 이름 기준으로 대상 모듈(dst) ID로 변환."""

    def __init__(self, src_names, dst_names):
        self.src = src_names; self.dst = dst_names
        self.dst_index = {k: {nm: i for i, nm in enumerate(v)} for k, v in dst_names.items()}
        self.missing = set()

    def idx(self, kind, i):
        nm = self.src[kind][i]
        j = self.dst_index[kind].get(nm)
        if j is None:
            self.missing.add((kind, nm)); return i
        return j

    def tagged(self, tag, i):
        kind = TAG_NAMES[tag]
        if kind not in self.src:
            return i
        if i >= len(self.src[kind]):
            # 범위 끝 표식 등 목록 밖 인덱스: 끝 기준 상대 위치 유지
            return i - len(self.src[kind]) + len(self.dst[kind])
        return self.idx(kind, i)
