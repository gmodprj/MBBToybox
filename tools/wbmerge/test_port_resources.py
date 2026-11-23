"""port_resources.py 결과 검증.

사용: py -I -X utf8 test_port_resources.py <출발> <대상> <port_items 결과> <port_resources 결과>
- 필요한 메시가 대상 또는 새 BRF에 모두 있다.
- 새 메시의 재질, 새 재질의 텍스처 레코드와 파일이 모두 있다.
- 새 레코드·파일이 대상의 이름을 덮어쓰지 않는다.
- 메시 바이트가 원본과 같다(재질 이름 변경 제외).
- module.ini는 두 줄만 추가됐다.
"""
import json
import os
import re
import struct
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import brf as B
import brfmesh as M
import port_resources as R

SRC, DST, PORT, OUT = sys.argv[1:5]
if len(sys.argv) > 5:       # 추가 이식의 BRF 접미사
    R.MAT_BRF += sys.argv[5]; R.MESH_BRF += sys.argv[5]
fails = []


def check(name, ok, detail=''):
    print(f'{"통과" if ok else "실패"}  {name} {detail}')
    if not ok:
        fails.append(name)


game, dp = R.loaded(DST); _, sp = R.loaded(SRC); C, P = R.Index(dp), R.Index(sp)
matp, meshp = os.path.join(OUT, 'Resource', R.MAT_BRF + '.brf'), os.path.join(OUT, 'Resource', R.MESH_BRF + '.brf')
md, xd = open(matp, 'rb').read(), open(meshp, 'rb').read()
tex = B.read_textures(md, B.find_section(md, 'texture'))[0] if B.find_section(md, 'texture') else []
mats = B.read_materials(md, B.find_section(md, 'material'))[0] if B.find_section(md, 'material') else []
meshes = M.read_meshes(xd, M.sections(xd)['mesh'])[0]
check('새 BRF 파싱', xd.endswith(B.wlp('end')) and meshes[-1]['end'] == len(xd) - len(B.wlp('end')), f'메시 {len(meshes)} 재질 {len(mats)} 텍스처 {len(tex)}')
need = R.need_meshes(SRC, PORT); new = {x['name'].lower() for x in meshes}
miss = sorted(n for n in need if n not in new and n not in C.mesh and n not in C.unparsed)
check('필요 메시 누락 0', not miss, f'{len(need)}개 {miss[:5]}')
check('새 메시가 대상 이름과 겹치지 않음', not (new & set(C.mesh)), str(sorted(new & set(C.mesh))[:3]))
nm = {x['name'].lower(): x for x in mats}
check('새 재질이 대상 이름과 겹치지 않음', not (set(nm) & set(C.mat)), str(sorted(set(nm) & set(C.mat))[:3]))
bad = sorted({x['material'] for x in meshes if x['material'].lower() not in nm and x['material'].lower() not in C.mat and x['material'].lower() not in C.text})
check('메시 재질 누락 0', not bad, str(bad[:5]))
badsh = sorted({x['shader'] for x in mats if x['shader'].lower() not in C.text})
check('재질 셰이더 누락 0', not badsh, str(badsh[:5]))
tnames = {t.lower() for t, _ in tex}
check('새 텍스처 레코드가 대상과 겹치지 않음', not (tnames & set(C.tex)), str(sorted(tnames & set(C.tex))[:3]))
tdir = os.path.join(OUT, 'Textures'); outf = {f.lower() for f in os.listdir(tdir)}
cf = {f.lower() for f in os.listdir(os.path.join(DST, 'Textures'))}; gf = {f.lower() for f in os.listdir(os.path.join(game, 'Textures'))}
check('새 텍스처 파일이 대상 파일을 덮어쓰지 않음', not (outf & cf), str(sorted(outf & cf)[:3]))
mt = []
for x in mats:
    for t in x['tex']:
        if t and t.lower() != 'none':
            k = R.tex_key(t)
            if k not in tnames and k not in C.tex and t.lower() not in C.tex:
                mt.append(('record', t))
            if k not in outf and k not in cf and k not in gf:
                mt.append(('file', t))
check('재질 텍스처 레코드·파일 누락 0', not mt, f'{mt[:5]}')
check('텍스처 레코드마다 파일 있음', all(n in outf or n in cf or n in gf for n in tnames), '')
diff = 0; cache = {}
for x in meshes:
    p, r = P.mesh[x['name'].lower()]
    d = cache.setdefault(p, open(p, 'rb').read()); raw = d[r['start']:r['end']]; got = xd[x['start']:x['end']]
    if x['material'] != r['material']:
        raw = R.rename_material(raw, x['material'])
    diff += raw != got
check('메시 바이트 원본과 동일', diff == 0, f'{len(meshes)}개, 다름 {diff}')
a = open(os.path.join(DST, 'module.ini'), 'rb').read().split(b'\r\n'); b = open(os.path.join(OUT, 'module.ini'), 'rb').read().split(b'\r\n')
added = [x for x in b if x not in a]
check('module.ini 두 줄만 추가', len(b) == len(a) + 2 and [x for x in b if x in a or True and x not in added] == a and len(added) == 2, str(added))
print('리소스 테스트', '통과' if not fails else f'실패 {len(fails)}: {fails}')
sys.exit(1 if fails else 0)
