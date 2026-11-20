"""VC 상점 장비를 Complete 사본 모듈에 이식.

사용: py -I -X utf8 vc_import.py <대상 모듈 폴더>   (대상은 없어야 함: Complete를 복사해서 시작)
1) 아이템 선별(상점 판매 장비, Complete와 이름 비중복, 아이템 트리거 없음, 메시 해석 가능)
2) 메시 brf 복사(VC 고유), 재질/텍스처는 필요한 것만 새 brf(vc_import_mat.brf)로 생성 + 전용 셰이더 대체
3) 수치를 종류별 백분위로 PoP 분포에 맞춤(피해·방어·가격·요구치·내구도), 물리값은 유지
4) itm_items_end 앞에 삽입, 끝 표식 참조 재매핑, module.ini 등록
"""
import bisect
import collections
import json
import os
import re
import shutil
import struct
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from wbfmt import read_lines, write_lines, parse_block, block_tokens, TAG_SHIFT, IDX_MASK
from brf import find_section, read_materials, read_textures, write_brf, lp
from sigs import param_kinds

G = r"E:\SteamLibrary\steamapps\common\MountBlade Warband"
VC = os.path.join(G, "Modules", "Viking Conquest")
SRC = os.path.join(G, "Modules", "Prophesy of Pendor Complete")
DST = sys.argv[1]
TYPES = {1: 'horse', 2: 'one_handed', 3: 'two_handed', 4: 'polearm', 5: 'arrows', 6: 'bolts', 7: 'shield', 8: 'bow',
         9: 'crossbow', 10: 'thrown', 12: 'head', 13: 'body', 14: 'foot', 15: 'hand'}
ITP_MERCH = 0x10000
ITP_UNIQUE = 0x1000
SKIP_BRF = {'materials.brf', 'vc_materials.brf', 'vc_native.brf'}   # 재질은 생성 brf로, vc_native는 Native 재정의
SHADER_FALLBACK = {}   # VC 셰이더 레코드의 대체 셰이더로 채움
log = collections.defaultdict(list)

if os.path.exists(DST):
    raise SystemExit(f'대상 폴더가 이미 있음: {DST}')


# ---------------------------------------------------------------- 아이템 파싱
def parse_items(d):
    L = read_lines(os.path.join(d, 'item_kinds1.txt')); items = []; i = 2
    while i < len(L):
        if L[i].startswith(' itm_'):
            t = L[i].split(); nm = int(t[3]); f = t[4 + 2 * nm:]
            nf = int(L[i + 1].strip()); fac_lines = L[i + 1:i + 2 + (1 if nf else 0)]
            k = i + 1 + len(fac_lines); nt = int(L[k].strip())
            items.append({'tok': t, 'nm': nm, 'meshes': [(t[4 + 2 * j], t[5 + 2 * j]) for j in range(nm)],
                          'f': f, 'flags': int(f[0]), 'ntrig': nt, 'raw': L[i:k + 1 + nt]})
            i = k + 1 + nt
        else:
            i += 1
    return items


FIELD = {'value': 2, 'head': 6, 'body': 7, 'leg': 8, 'diff': 9, 'hp': 10, 'thrust': 15, 'swing': 16}


def fval(it, k):
    v = int(it['f'][FIELD[k]])
    return v & 0xff if k in ('thrust', 'swing') else v


# ---------------------------------------------------------------- 리소스 이름 수집(Complete 로드분)
def loaded_brfs(mod):
    out = []
    for ln in read_lines(os.path.join(mod, 'module.ini')):
        s = ln.split('#', 1)[0].strip()
        if s.startswith('load_mod_resource'):
            out.append(os.path.join(mod, 'Resource', s.split('=', 1)[1].strip() + '.brf'))
        elif s.startswith('load_resource'):
            out.append(os.path.join(G, 'CommonRes', s.split('=', 1)[1].strip() + '.brf'))
    for f in os.listdir(os.path.join(G, 'CommonRes')):      # core_* 는 엔진이 항상 로드
        if f.lower().startswith('core_'):
            out.append(os.path.join(G, 'CommonRes', f))
    return [p for p in out if os.path.exists(p)]


def lp_strings(data):
    for m in re.finditer(rb'([\x01-\x7f])\x00\x00\x00([\x20-\x7e]{1,127})', data):
        if len(m.group(2)) == m.group(1)[0]:
            yield m.group(2).decode('latin-1')


c_brfs = loaded_brfs(SRC)
c_mat, c_tex, c_str = set(), set(), set()
for p in c_brfs:
    d = open(p, 'rb').read()
    q = find_section(d, 'material')
    if q:
        c_mat |= {m['name'].lower() for m in read_materials(d, q)[0]}
    q = find_section(d, 'texture')
    if q:
        c_tex |= {t.lower() for t, _ in read_textures(d, q)[0]}
    c_str |= {s.lower() for s in lp_strings(d)}
print(f'Complete 로드 brf {len(c_brfs)}개: 재질 {len(c_mat)}, 텍스처 레코드 {len(c_tex)}')

# ---------------------------------------------------------------- VC 리소스 색인
vres = os.path.join(VC, 'Resource')
v_mat = {}; v_tex = {}
for f in ('materials.brf', 'vc_materials.brf'):
    d = open(os.path.join(vres, f), 'rb').read()
    for m in read_materials(d, find_section(d, 'material'))[0]:
        v_mat.setdefault(m['name'].lower(), m)
for f in ('textures.brf', 'vc_textures.brf'):
    d = open(os.path.join(vres, f), 'rb').read()
    for t, fl in read_textures(d, find_section(d, 'texture'))[0]:
        v_tex.setdefault(t.lower(), (t, fl))
# VC 셰이더 대체표
SHADER_BRF = open(os.path.join(vres, 'La_Grandmasters_Shaders.brf'), 'rb').read()


def vc_shader_fallback(name):
    """VC 셰이더 레코드(name, flags, requires, technique, n_alt, alt...)에서 첫 대체 셰이더 이름."""
    pat = struct.pack('<I', len(name)) + name.encode('latin-1')
    p = SHADER_BRF.find(pat)
    if p < 0:
        return None
    q = p + len(pat) + 8; _tech, q = lp(SHADER_BRF, q)
    na = struct.unpack_from('<I', SHADER_BRF, q)[0]; q += 4
    return lp(SHADER_BRF, q)[0] if na else None
# 메시 → (brf, 재질)  (대소문자 무시)
mesh_info = {}
for f in sorted(os.listdir(vres)):
    if not f.lower().endswith('.brf') or f in SKIP_BRF:
        continue
    data = open(os.path.join(vres, f), 'rb').read()
    if find_section(data, 'mesh') is None:
        continue
    for m in re.finditer(rb'([\x01-\x7f])\x00\x00\x00([\x20-\x7e]{1,127})', data):
        if len(m.group(2)) != m.group(1)[0]:
            continue
        name = m.group(2).decode('latin-1'); q = m.end() + 4
        try:
            mat, _ = lp(data, q)
        except Exception:
            continue
        if mat.lower() in v_mat or mat.lower() in c_mat:
            mesh_info.setdefault(name.lower(), (f, mat))

# ---------------------------------------------------------------- 아이템 선별
vc_items = parse_items(VC); src_items = parse_items(SRC)
src_names = {it['tok'][0] for it in src_items}
sel = []
for it in vc_items:
    ty = it['flags'] & 0xff
    if ty not in TYPES or not it['flags'] & ITP_MERCH or it['flags'] & ITP_UNIQUE or it['tok'][0] in src_names or it['ntrig']:
        continue
    bad = [m for m, _ in it['meshes'] if m.lower() not in mesh_info and m.lower() not in c_str]
    if bad:
        log['skip_mesh'].append(f"{it['tok'][0]}: {bad}"); continue
    sel.append(it)
print('선별 아이템', len(sel), collections.Counter(TYPES[i['flags'] & 0xff] for i in sel))

# ---------------------------------------------------------------- 필요한 메시 brf / 재질 / 텍스처
need_brf = set(); need_mat = set()
for it in sel:
    for m, _ in it['meshes']:
        if m.lower() in mesh_info:
            f, mat = mesh_info[m.lower()]; need_brf.add(f); need_mat.add(mat.lower())
        else:
            log['mesh_from_complete'].append(m)
mats_out = []; tex_needed = set()
for mn in sorted(need_mat):
    if mn in c_mat:
        log['mat_from_complete'].append(mn); continue
    m = dict(v_mat[mn])
    if m['shader'].lower() not in c_str:          # Complete 에 없는 셰이더 → VC 지정 대체 셰이더
        fb = vc_shader_fallback(m['shader'])
        log['shader_remap'].append(f"{m['name']}: {m['shader']} -> {fb}")
        if fb is None or fb.lower() not in c_str:
            raise SystemExit(f'대체 셰이더 없음/미지원 {m["name"]} {m["shader"]} -> {fb}')
        m['shader'] = fb
    mats_out.append(m)
    for t in m['tex']:
        if t and t.lower() != 'none':
            tex_needed.add(t.lower())
tex_out = []; tex_files = []
vtex_dir = os.path.join(VC, 'Textures'); vtex_files = {f.lower(): f for f in os.listdir(vtex_dir)}
c_files = {f.lower() for f in os.listdir(os.path.join(SRC, 'Textures'))} | {f.lower() for f in os.listdir(os.path.join(G, 'Textures'))}
for t in sorted(tex_needed):
    key = t if t.endswith('.dds') else t + '.dds'
    if key in c_tex or t in c_tex:
        log['tex_from_complete'].append(t); continue
    if key not in v_tex:
        raise SystemExit(f'VC 텍스처 레코드 없음: {t}')
    tex_out.append(v_tex[key])
    fn = vtex_files.get(key)
    if fn is None:
        raise SystemExit(f'VC 텍스처 파일 없음: {key}')
    if fn.lower() in c_files:
        raise SystemExit(f'텍스처 파일명 충돌: {fn}')
    tex_files.append(fn)
print(f'메시 brf {len(need_brf)}개, 생성 재질 {len(mats_out)}개(Complete 재사용 {len(log["mat_from_complete"])}), 텍스처 {len(tex_out)}개')

# ---------------------------------------------------------------- 수치 재조정(종류별 백분위 매핑)
pop_by = collections.defaultdict(list)
for it in src_items:
    ty = it['flags'] & 0xff
    if ty in TYPES and it['flags'] & ITP_MERCH and not it['flags'] & ITP_UNIQUE:
        pop_by[ty].append(it)
vc_by = collections.defaultdict(list)
for it in sel:
    vc_by[it['flags'] & 0xff].append(it)


def qmap(v, src_vals, dst_vals):
    if v == 0 or not dst_vals:
        return v
    src = sorted(x for x in src_vals if x); dst = sorted(x for x in dst_vals if x)
    if not src or not dst:
        return v
    r = (bisect.bisect_left(src, v) + bisect.bisect_right(src, v)) / 2 / len(src)
    k = min(len(dst) - 1, max(0, int(round(r * (len(dst) - 1)))))
    return dst[k]


changes = collections.Counter()
for ty, lst in vc_by.items():
    for it in lst:
        f = list(it['f'])
        for k, idx in FIELD.items():
            src_vals = [fval(x, k) for x in lst]; dst_vals = [fval(x, k) for x in pop_by[ty]]
            v = fval(it, k); nv = qmap(v, src_vals, dst_vals)
            if nv != v:
                changes[k] += 1
                f[idx] = str((int(it['f'][idx]) & ~0xff) | nv) if k in ('thrust', 'swing') else str(nv)
        it['newf'] = f
print('수치 조정 건수:', dict(changes))

# ---------------------------------------------------------------- 모듈 조립
shutil.copytree(SRC, DST)
for f in sorted(need_brf):
    if os.path.exists(os.path.join(DST, 'Resource', f)):
        raise SystemExit(f'brf 이름 충돌: {f}')
    shutil.copy2(os.path.join(vres, f), os.path.join(DST, 'Resource', f))
write_brf(os.path.join(DST, 'Resource', 'vc_import_mat.brf'), tex_out, mats_out)
for fn in tex_files:
    shutil.copy2(os.path.join(vtex_dir, fn), os.path.join(DST, 'Textures', fn))
# module.ini: 재질 brf 먼저, 그다음 메시 brf (마지막 load_mod_resource 뒤)
ini = read_lines(os.path.join(DST, 'module.ini'))
last = max(k for k, x in enumerate(ini) if x.split('#', 1)[0].strip().startswith('load_mod_resource'))
add = ['load_mod_resource = vc_import_mat'] + [f'load_mod_resource = {f[:-4]}' for f in sorted(need_brf)]
ini[last + 1:last + 1] = add
write_lines(os.path.join(DST, 'module.ini'), ini)

# item_kinds1: items_end 앞에 삽입
L = read_lines(os.path.join(DST, 'item_kinds1.txt'))
end_line = next(k for k, x in enumerate(L) if x.startswith(' itm_items_end '))
old_count = int(L[1].strip()); end_index = old_count - 1
new_lines = []
for it in sel:
    t = it['tok']; head = t[:4 + 2 * it['nm']] + it['newf']
    new_lines += [' ' + ' '.join(head), ' 0', '0', '']        # 세력 제한 없음, 트리거 없음
L[end_line:end_line] = new_lines
L[1] = L[1].replace(L[1].strip(), str(old_count + len(sel)))
write_lines(os.path.join(DST, 'item_kinds1.txt'), L)
print(f'아이템 {old_count} → {old_count + len(sel)}, itm_items_end {end_index} → {end_index + len(sel)}')

# itm_items_end 참조 재매핑(태그 4, 인덱스 >= end_index)
ITEM_TAG = 4; N = len(sel); remap_count = collections.Counter()


def fix_ops(ops, where):
    for op in ops:
        kinds = param_kinds(op[0]) or []
        for j, a in enumerate(op[1]):
            if a > 0 and a >> TAG_SHIFT == ITEM_TAG and (a & IDX_MASK) >= end_index:
                op[1][j] = (ITEM_TAG << TAG_SHIFT) | ((a & IDX_MASK) + N); remap_count[where] += 1
            elif 0 <= a and a >> TAG_SHIFT == 0 and j < len(kinds) and kinds[j] == 'itm' and a >= end_index:
                op[1][j] = a + N; remap_count[where + '(무태그)'] += 1     # 태그 없는 itm_items_end 참조
    return ops


def fix_line_blocks(line, start):
    t = line.split(); p = start; out = t[:start]; changed = False
    while p < len(t):
        ops, q = parse_block(t, p); before = [list(x[1]) for x in ops]; fix_ops(ops, '')
        changed |= before != [x[1] for x in ops]; out += block_tokens(ops); p = q
    return (' '.join(out) + ' ') if changed else line


def patch_file(fn, fixer):
    P = read_lines(os.path.join(DST, fn)); n0 = sum(remap_count.values())
    P = fixer(P)
    write_lines(os.path.join(DST, fn), P); log['remap'].append(f'{fn}: {sum(remap_count.values()) - n0}')


def scripts_fix(P):
    for k in range(3, len(P)):
        if P[k].startswith(' ') and P[k - 1].endswith(' -1'):
            P[k] = ' ' + fix_line_blocks(P[k], 0).strip() + ' ' if fix_line_blocks(P[k], 0) != P[k] else P[k]
    return P


def conv_fix(P):
    for k in range(2, len(P)):
        if P[k].startswith('dlga_'):
            t = P[k].split(); c, i = parse_block(t, 3); dst_ = t[i + 1]; cs, j = parse_block(t, i + 2)
            b1 = [list(x[1]) for x in c] + [list(x[1]) for x in cs]
            fix_ops(c, ''); fix_ops(cs, '')
            if b1 != [x[1] for x in c] + [x[1] for x in cs]:
                P[k] = ' '.join(t[:3]) + '  ' + ' '.join(block_tokens(c)) + ' ' + t[i] + '  ' + dst_ + '  ' + ' '.join(block_tokens(cs)) + ' ' + ' '.join(t[j:]) + ' '
    return P


def trig_fix(nfloat):
    def f(P):
        for k in range(len(P)):
            t = P[k].split()
            if len(t) > nfloat and all(re.fullmatch(r'-?\d+\.\d+', x) for x in t[:nfloat]):
                try:
                    P[k] = fix_line_blocks(P[k], nfloat)
                except Exception:
                    pass
        return P
    return f


def menus_fix(P):
    for k in range(2, len(P)):
        if P[k].startswith('menu_'):
            t = P[k].split(); ops, j = parse_block(t, 4); b = [list(x[1]) for x in ops]; fix_ops(ops, '')
            if b != [x[1] for x in ops]:
                P[k] = ' '.join(t[:4] + block_tokens(ops) + t[j:])
            ot = P[k + 1].split(); p = 0; parts = []; ch = False
            while p < len(ot):
                oid = ot[p]; c, p = parse_block(ot, p + 1); txt = ot[p]; p += 1; cs, p = parse_block(ot, p); door = ot[p]; p += 1
                b = [list(x[1]) for x in c + cs]; fix_ops(c, ''); fix_ops(cs, ''); ch |= b != [x[1] for x in c + cs]
                parts.append(f" {oid}  {' '.join(block_tokens(c))}  {txt}  {' '.join(block_tokens(cs))}  {door} ")
            if ch:
                P[k + 1] = ''.join(parts)
    return P


patch_file('scripts.txt', scripts_fix)
patch_file('conversation.txt', conv_fix)
patch_file('menus.txt', menus_fix)
patch_file('mission_templates.txt', trig_fix(3))
patch_file('simple_triggers.txt', trig_fix(1))
patch_file('triggers.txt', trig_fix(3))
patch_file('presentations.txt', trig_fix(1))
print('itm_items_end 참조 재매핑:', log['remap'])

json.dump({'items': [it['tok'][0] for it in sel], 'brf': sorted(need_brf), 'textures': tex_files,
           'log': {k: v for k, v in log.items()}, 'stat_changes': dict(changes)},
          open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'logs', 'vc_import_log.json'), 'w', encoding='utf-8'),
          ensure_ascii=False, indent=1)
print('셰이더 대체:', collections.Counter(x.split(': ')[1] for x in log['shader_remap']))
print('메시 제외로 빠진 아이템:', len(log['skip_mesh']), log['skip_mesh'][:5])
