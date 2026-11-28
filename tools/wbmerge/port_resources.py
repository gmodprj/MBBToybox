"""이식 아이템이 쓰는 메시·재질·텍스처만 뽑아 새 BRF로 조립한다.

사용: py -I -X utf8 port_resources.py --src <출발> --dst <대상> --port <port_items 결과> --out <출력>
출력: <출력>/Resource/pandol_port_mat.brf, pandol_port_meshes.brf, <출력>/Textures/*, <출력>/module.ini, resource_log.json

- 대상의 기존 리소스는 바꾸지 않는다. 같은 이름의 재질·텍스처가 내용이 다르면 pp_ 접두어로 새로 만든다.
- 메시 기하 바이트는 그대로 옮기고 재질 이름만 필요할 때 바꾼다.
- 메시·재질·텍스처 하나라도 찾지 못하면 중단한다.
"""
import argparse
import hashlib
import json
import os
import re
import shutil
import struct
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import brf as B
import brfmesh as M
import port_items as PI
from wbfmt import read_lines

MAT_BRF, MESH_BRF = 'pandol_port_mat', 'pandol_port_meshes'
ITP_TYPE_HAND_ARMOR = 0xf
STR = re.compile(rb'([\x01-\x7f])\x00\x00\x00([\x20-\x7e]{1,127})')
# 대상에 없는 셰이더의 대체: Complete에서 같은 텍스처 구성(환경맵+스펙큘러, 범프 없음)으로 쓰는 셰이더
SHADER_FALLBACK = {
    'envmap_shader_instanced': 'specular_shader_Instanced',
    '111_a_no_opt': 'standart_shader_skin_nobump_nospec',      # 리깅된 옷, 디퓨즈만
    'iron_shader_skin': 'iron_shader',                         # 창·방패, 디퓨즈만
    'nospecular_shader_bump': 'nospecular_shader_bump_instanced',
}


def loaded(mod, game=None):
    # game: 게임 폴더(CommonRes). 모듈이 Modules 밖(build 폴더)이면 호출자가 넘긴다
    game = game or os.path.dirname(os.path.dirname(os.path.abspath(mod))); out = []
    for ln in read_lines(os.path.join(mod, 'module.ini')):
        s = ln.split('#', 1)[0].strip()
        if s.startswith('load_mod_resource'):
            out.append(os.path.join(mod, 'Resource', s.split('=', 1)[1].strip() + '.brf'))
        elif s.startswith('load_resource'):
            out.append(os.path.join(game, 'CommonRes', s.split('=', 1)[1].strip() + '.brf'))
    core = [os.path.join(game, 'CommonRes', f) for f in sorted(os.listdir(os.path.join(game, 'CommonRes'))) if f.lower().startswith('core_')]
    seen = set(); res = []
    for p in core + out:
        if os.path.exists(p) and p.lower() not in seen:
            seen.add(p.lower()); res.append(p)
    return game, res


class Index:
    def __init__(self, paths):
        self.mesh, self.mat, self.tex, self.text, self.bad = {}, {}, {}, set(), []
        self.unparsed = set()      # 메시 경계를 못 찾은 BRF의 문자열(이 파일에 있을 수 있는 메시 이름)
        self.case = {}             # 소문자 문자열 -> 파일에 적힌 원래 표기
        for p in paths:
            d = open(p, 'rb').read()
            for m in STR.finditer(d):
                if len(m.group(2)) == m.group(1)[0]:
                    s = m.group(2).decode('latin-1'); self.text.add(s.lower()); self.case.setdefault(s.lower(), s)
            q = B.find_section(d, 'texture')
            if q:
                try:
                    for n, fl in B.read_textures(d, q)[0]:
                        self.tex.setdefault(n.lower(), (n, fl))
                except Exception:
                    self.bad.append((os.path.basename(p), 'texture'))
            q = B.find_section(d, 'material')
            if q:
                try:
                    for m in B.read_materials(d, q)[0]:
                        self.mat.setdefault(m['name'].lower(), m)
                except Exception:
                    self.bad.append((os.path.basename(p), 'material'))
            s = M.sections(d)
            if 'mesh' in s:
                try:
                    for r in M.read_meshes(d, s['mesh'])[0]:
                        self.mesh.setdefault(r['name'].lower(), (p, r))
                except M.BrfError:
                    self.bad.append((os.path.basename(p), 'mesh'))
                    self.unparsed |= {m.group(2).decode('latin-1').lower() for m in STR.finditer(d) if len(m.group(2)) == m.group(1)[0]}


def tex_key(t):
    t = t.lower()
    return t if t.endswith('.dds') else t + '.dds'


def sha(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return h.digest()


def same_material(a, b):
    return a['flags'] == b['flags'] and a['shader'].lower() == b['shader'].lower() and a['floats'] == b['floats'] \
        and [x.lower() for x in a['tex']] == [x.lower() for x in b['tex']]


def rename_material(raw, new):
    """메시 레코드 원본에서 재질 이름만 바꾼다."""
    n = struct.unpack_from('<I', raw, 0)[0]; q = 4 + n + 4; ml = struct.unpack_from('<I', raw, q)[0]
    return raw[:q] + B.wlp(new) + raw[q + 4 + ml:]


def need_meshes(src, port):
    log = json.load(open(os.path.join(port, 'port_log.json'), encoding='utf-8'))
    N = PI.names_of(port); recs = dict(zip(N['itm'], PI.item_records(port))); need = set()
    for it in log['added']['itm']:
        t = recs[it]['head'].split()
        names = {t[4 + 2 * k].lower() for k in range(int(t[3])) if t[4 + 2 * k].lower() != 'none'}
        need |= names
        if int(t[4 + 2 * int(t[3])]) & 0xff == ITP_TYPE_HAND_ARMOR:      # 장갑은 _L만 적혀 있고 엔진이 _R을 찾는다
            need |= {n[:-2] + '_r' for n in names if n.endswith('_l')}
    L, _ = PI.split_tail(read_lines(os.path.join(port, 'particle_systems.txt')))
    added = set(log['added']['psys'])
    for x in L:
        if x.startswith('psys_') and x.split()[0] in added:
            need.add(x.split()[2].lower())
    return need


def build(src, dst, port, out, need=None):
    """need가 주어지면(메시 이름 소문자 집합, 예: 스킨 머리 모양) 아이템 이식 결과 대신 그 메시를 옮긴다(2026-11-28)."""
    game, src_paths = loaded(src)
    _, dst_paths = loaded(dst, game if not os.path.isdir(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(dst))), 'CommonRes')) else None)
    C, P = Index(dst_paths), Index(src_paths)
    need = need_meshes(src, port) if need is None else {n.lower() for n in need}
    base = lambda n: re.sub(r'\.(lod)?\d+$', '', n)
    variants = {n for n in P.mesh if base(n) in need}
    want = need | variants
    # 파티클 메시는 경계를 못 읽는 파티클 BRF에 들어 있을 수 있어 이름이 있으면 대상의 것을 쓴다
    have = {n for n in want if n in C.mesh or (n in C.unparsed and (n not in P.mesh or n.startswith('prtcl_')))}
    missing = sorted(n for n in want - have if n not in P.mesh)
    if missing:
        raise SystemExit(f'찾지 못한 메시 {len(missing)}: {missing[:20]}')
    imp = sorted(want - have)
    ctex_dir, gtex_dir, ptex_dir = (os.path.join(x, 'Textures') for x in (dst, game, src))
    files = {d: {f.lower(): f for f in os.listdir(d)} for d in (ctex_dir, gtex_dir, ptex_dir)}
    mats, tex_records, tex_files = {}, {}, {}; mat_map = {}; problems = []; reused_mat = reused_tex = renamed_tex = 0; shader_remap = []

    dropped_tex = []

    def tex_available(t):
        k = tex_key(t)
        return k in C.tex or any(k in files[d] for d in (ctex_dir, gtex_dir, ptex_dir))

    def texture(t):
        nonlocal reused_tex, renamed_tex
        k = tex_key(t)
        if k in tex_files or k in tex_records:
            return tex_records[k][0]
        sp = None
        for d in (ptex_dir, gtex_dir):
            if k in files[d]:
                sp = os.path.join(d, files[d][k]); break
        cp = None
        for d in (ctex_dir, gtex_dir):
            if k in files[d]:
                cp = os.path.join(d, files[d][k]); break
        if sp is None:
            if cp is not None or k in C.tex:
                reused_tex += 1; tex_records[k] = (t, None); return t
            problems.append(f'텍스처 파일 없음: {t}'); tex_records[k] = (t, None); return t
        if cp is not None and (cp == sp or sha(cp) == sha(sp)):
            reused_tex += 1
            if k in C.tex:
                tex_records[k] = (t, None)
            else:
                rec = P.tex.get(k) or (files[ptex_dir].get(k, k), 0); tex_records[k] = (t, rec)
            return t
        if cp is not None or k in C.tex:
            # 엔진은 소문자 .dds 레코드만 확장자 없는 재질 참조와 맞춘다
            low = os.path.splitext(os.path.basename(sp))[0] + '.dds'
            new = 'pp_' + low
            if new.lower() in files[ctex_dir]:        # 앞선 이식에서 이미 분리한 텍스처
                if sha(os.path.join(ctex_dir, files[ctex_dir][new.lower()])) == sha(sp):
                    reused_tex += 1; stem = new[:-4] if not t.lower().endswith('.dds') else new
                    tex_records[k] = (stem, None); return stem
                new = 'pp2_' + low
            renamed_tex += 1
            tex_files[k] = (sp, new); stem = new[:-4] if not t.lower().endswith('.dds') else new
            tex_records[k] = (stem, (new, (P.tex.get(k) or (new, 0))[1])); return stem
        fn = os.path.basename(sp); tex_files[k] = (sp, fn)
        tex_records[k] = (t, P.tex.get(k) or (fn, 0)); return t

    def material(n):
        nonlocal reused_mat
        k = n.lower()
        if k in mat_map:
            return mat_map[k]
        src_m = P.mat.get(k)
        if src_m is None:
            if k in C.mat or k in C.text:
                reused_mat += 1; mat_map[k] = n; return n
            problems.append(f'재질 없음: {n}'); mat_map[k] = n; return n
        if k in C.mat and same_material(src_m, C.mat[k]):
            reused_mat += 1; mat_map[k] = C.mat[k]['name']; return mat_map[k]
        if k in C.mat and 'pp_' + k in C.mat:         # 앞선 이식에서 이미 분리한 재질
            reused_mat += 1; mat_map[k] = C.mat['pp_' + k]['name']; return mat_map[k]
        new = dict(src_m); new['name'] = 'pp_' + src_m['name'] if k in C.mat else src_m['name']
        if src_m['shader'].lower() not in C.text:
            fb = SHADER_FALLBACK.get(src_m['shader'].lower())
            if fb and fb.lower() in C.text:
                fb = C.case[fb.lower()]; new['shader'] = fb; shader_remap.append((src_m['name'], src_m['shader'], fb))
            else:
                problems.append(f'셰이더 없음: {src_m["shader"]} ({n})')
        tx = []
        for slot, x in enumerate(src_m['tex']):
            if not x or x.lower() == 'none':
                tx.append(x)
            elif slot > 0 and not tex_available(x):      # 출발 모듈에도 없는 보조 맵(노멀·스펙큘러)은 비운다
                dropped_tex.append((src_m['name'], x)); tx.append('none')
            else:
                tx.append(texture(x))
        new['tex'] = tx
        mats[new['name'].lower()] = new; mat_map[k] = new['name']
        return new['name']

    raws = []; cache = {}
    for n in imp:
        p, r = P.mesh[n]
        d = cache.setdefault(p, open(p, 'rb').read()); raw = d[r['start']:r['end']]
        nm = material(r['material'])
        if nm != r['material']:
            raw = rename_material(raw, nm)
        raws.append(raw)
    if problems:
        raise SystemExit(f'리소스 문제 {len(set(problems))}건:\n' + '\n'.join(sorted(set(problems))[:30]))
    rd, td = os.path.join(out, 'Resource'), os.path.join(out, 'Textures')
    os.makedirs(rd, exist_ok=True); os.makedirs(td, exist_ok=True)
    recs = sorted({v[1][0].lower(): v[1] for v in tex_records.values() if v[1]}.values(), key=lambda x: x[0].lower())
    recs = [x for x in recs if x[0].lower() not in C.tex]
    B.write_brf(os.path.join(rd, MAT_BRF + '.brf'), recs, sorted(mats.values(), key=lambda x: x['name'].lower()))
    with open(os.path.join(rd, MESH_BRF + '.brf'), 'wb') as f:
        f.write(B.wlp('rfver ') + struct.pack('<I', 1) + B.wlp('mesh') + struct.pack('<I', len(raws)))
        for r in raws:
            f.write(r)
        f.write(B.wlp('end'))
    for sp, fn in tex_files.values():
        if fn.lower() in files[ctex_dir]:
            raise SystemExit(f'텍스처 이름 충돌: {fn}')
        shutil.copyfile(sp, os.path.join(td, fn))
    ini = read_lines(os.path.join(dst, 'module.ini'))
    last = max(k for k, x in enumerate(ini) if x.split('#', 1)[0].strip().startswith('load_mod_resource'))
    add = [f'load_mod_resource = {MAT_BRF}', f'load_mod_resource = {MESH_BRF}']
    if any(a in ini for a in add):
        raise SystemExit('module.ini에 이미 이식 리소스가 있음')
    with open(os.path.join(out, 'module.ini'), 'wb') as f:
        f.write('\r\n'.join(ini[:last + 1] + add + ini[last + 1:]).translate({0xE085: 0x85, 0xE0A0: 0xA0}).encode('latin-1'))
    size = sum(os.path.getsize(os.path.join(td, x)) for x in os.listdir(td))
    log = dict(shader_remap=shader_remap, dropped_textures=dropped_tex, need=len(need), variants=len(variants - need), have=len(have), imported=len(imp), materials=len(mats), reused_materials=reused_mat,
               texture_records=len(recs), texture_files=len(tex_files), renamed_textures=renamed_tex, reused_textures=reused_tex,
               textures_mb=round(size / 1048576, 1), mesh_brf_mb=round(os.path.getsize(os.path.join(rd, MESH_BRF + '.brf')) / 1048576, 1),
               mat_brf_kb=round(os.path.getsize(os.path.join(rd, MAT_BRF + '.brf')) / 1024, 1), unparsed_src=P.bad, unparsed_dst=C.bad,
               imported_names=imp, material_names=sorted(m['name'] for m in mats.values()), texture_names=sorted(v[1] for v in tex_files.values()))
    json.dump(log, open(os.path.join(out, 'resource_log.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
    return log


def main():
    a = argparse.ArgumentParser()
    for x in ('--src', '--dst', '--port', '--out'):
        a.add_argument(x, required=True)
    a.add_argument('--suffix', default='', help='추가 이식 때 새 BRF 이름 뒤에 붙일 값')
    o = a.parse_args()
    global MAT_BRF, MESH_BRF
    MAT_BRF += o.suffix; MESH_BRF += o.suffix
    if os.sep + 'Modules' + os.sep in os.path.abspath(o.out) + os.sep:
        raise SystemExit('게임 Modules 아래로는 출력하지 않는다')
    r = build(o.src, o.dst, o.port, o.out)
    print({k: v for k, v in r.items() if not k.endswith('_names')})


if __name__ == '__main__':
    main()
