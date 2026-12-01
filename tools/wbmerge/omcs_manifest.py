"""OMCS 결과물 목록(명세 8의 20.5). 16단계 출력과 17단계 출력을 견줘 docs/omcs/OMCS_16_MANIFEST.md를 쓴다.
사용: py -I -X utf8 omcs_manifest.py <16단계 출력> <17단계 출력> [출력 md]
새 스크립트·변수·병종·파티 틀·메뉴·화면·문구, 바뀐 원본 블록, 바뀐 파일을 실제 txt에서 뽑는다."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, '..', 'pctf'))
import test_oso as TO  # noqa: E402
import omcs_core as C  # noqa: E402
import omcs_cmd as M  # noqa: E402
import omcs_army as A  # noqa: E402
import omcs_order as D  # noqa: E402
import omcs_ai as AI  # noqa: E402
import omcs_gear as G  # noqa: E402
import omcs_siege as S  # noqa: E402
import omcs_lord as L  # noqa: E402
import omcs_group as GR  # noqa: E402
import omcs_growth as GW  # noqa: E402
import omcs_ui as U  # noqa: E402
from wbfmt import load_names  # noqa: E402

src, out = sys.argv[1:3]
dst = sys.argv[3] if len(sys.argv) > 3 else os.path.join(HERE, '..', '..', 'docs', 'omcs', 'OMCS_16_MANIFEST.md')
Na, Nb = load_names(src), load_names(out)
old, new = TO.blocks(src), TO.blocks(out)
KIND = {'script': '스크립트', 'var': '전역 변수', 'trp': '병종', 'pt': '파티 틀', 'menu': '메뉴', 'prsnt': '화면', 'qstr': '빠른 문자열'}
added = {k: Nb[k][len(Na[k]):] for k in KIND}
for k in KIND:
    assert Nb[k][:len(Na[k])] == Na[k], k
R = ['# OMCS 16 — 결과물 목록', '', '이 문서는 `tools/wbmerge/omcs_manifest.py`가 16단계·17단계 출력을 견줘 만든다. 손으로 고치지 않는다.', '']
files = [f for f in sorted(os.listdir(out)) if f.endswith('.txt') and os.path.exists(os.path.join(src, f)) and open(os.path.join(src, f), 'rb').read() != open(os.path.join(out, f), 'rb').read()]
R += ['## 1. 바뀐 파일', '', '게임 모듈: ' + ', '.join(f'`{f}`' for f in files), '']
R += ['## 2. 새로 더한 것', '', '| 종류 | 수 | 번호 |', '| --- | ---: | --- |']
for k, t in KIND.items():
    pads = sum('_pad_' in x for x in added[k]) if k == 'var' else 0
    R.append(f'| {t} | {len(added[k]) - pads} | {len(Na[k]) + pads}~{len(Nb[k]) - 1} |')
parts = [('기반', [n for n in added['script'] if n not in {x for m in (M, A, D, AI, G, S, L, GR, GW) for x in m.NAMES}]), ('지휘관', M.NAMES), ('군대', A.NAMES), ('명령', D.NAMES), ('자율 작전', AI.NAMES), ('장비', G.NAMES), ('공성', S.NAMES), ('영주', L.NAMES), ('작전 그룹', GR.NAMES), ('성장', GW.NAMES)]
R += ['', '## 3. 새 스크립트', '', '| 묶음 | 스크립트 |', '| --- | --- |'] + [f'| {t} | ' + ', '.join(f'`{n}`' for n in ns if n in added['script']) + ' |' for t, ns in parts]
v = [x for x in added['var'] if '_pad_' not in x]
R += ['', '## 4. 새 전역 변수', '', '수치 설정(`omcs_c_*`): ' + str(sum(x.startswith('omcs_c_') for x in v)) + '개. 나머지:', '', ', '.join(f'`{x}`' for x in v if not x.startswith('omcs_c_')), '']
R += ['## 5. 새 병종과 기록 칸', '', f'병종: `{added["trp"][0]}`~`{added["trp"][-1]}` {len(added["trp"])}개(지휘관 {C.N_CMD}, 나머지는 기록·임시 병종).', '', '| 기록 | 위치 |', '| --- | --- |', f'| 지휘관 | `{C.S1}` {C.CB} + {C.CW} x 번호 |', f'| 군대 | `{C.S2}` {C.AB} + {C.AW} x 번호 |', f'| 작전 그룹 | `{C.S3}` {C.GB} + {C.GW} x 번호(0~{C.N_GRP - 1}) |', f'| 군대 파티 | 파티 칸 {C.BORN_SLOT}(만든 시각), {GW.JOIN_SLOT}(플레이어 전투에 합류한 시각) |', '']
R += ['## 6. 화면과 메뉴', '', '화면: ' + ', '.join(f'`{x}`' for x in added['prsnt']), '', '메뉴: ' + ', '.join(f'`{x}`' for x in added['menu']), '']
ch = sorted(k for k in old if old[k] != new.get(k))
R += ['## 7. 바뀐 원본 블록', '', f'{len(ch)}개. 대부분은 영주 구간을 지휘관까지 넓힌 것이다(`omcs_ranges.json`, `OMCS_03_RANGES.md`).', '']
for f in sorted({k[0] for k in ch}):
    ns = sorted({str(k[1]) for k in ch if k[0] == f})
    R += [f'- `{f}.txt` {len(ns)}개: ' + ', '.join(f'`{x}`' for x in ns), '']
gone = [k for k in old if k not in new]
assert not gone, gone[:3]
R += ['없어진 블록: 0.', '', '## 8. 소스', '', ', '.join(f'`tools/wbmerge/{f}`' for f in sorted(os.listdir(HERE)) if f.startswith(('omcs', 'test_omcs')) and f.endswith(('.py', '.json'))), '']
open(dst, 'w', encoding='utf-8', newline='\n').write('\n'.join(R))
print(len(R), '줄', {t: len(added[k]) for k, t in KIND.items()}, '바뀐 블록', len(ch))
