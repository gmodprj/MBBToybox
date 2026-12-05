"""pandol 스킨의 머리 모양을 대상 스킨 목록 끝에 더하고, 필요한 메시·재질·텍스처를 새 BRF로 옮긴다(2026-11-28).

사용: py -I -X utf8 port_skin_hair.py <입력 모듈> <출력 폴더> [--src <pandol>] [--skins pretty_woman,...]
출력: <출력>/skins.txt, <출력>/module.ini, <출력>/Resource/pandol_port_mat_hair.brf·pandol_port_meshes_hair.brf, <출력>/Textures/*, skin_hair_log.json

- 기존 머리 번호를 지키려고 대상 목록은 그대로 두고 pandol 목록에서 빠진 것만 pandol 순서대로 끝에 붙인다.
  대상 목록이 pandol 목록의 앞부분과 같으면(2026-11-28 pretty_woman: 20 = pandol 앞 20) 번호가 pandol과 같아진다.
- 메시·재질·텍스처는 port_resources.build(need=...)로 옮긴다(대상에 같은 것이 있으면 재사용, 이름이 겹치고 내용이 다르면 pp_ 접두어).
- 더할 것이 없으면 아무 파일도 쓰지 않는다(항등).
"""
import argparse
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import port_resources as PR  # noqa: E402
from port_items import PortError  # noqa: E402

DEF_SRC = r'E:\SteamLibrary\steamapps\common\MountBlade Warband\Modules\pandol'
SUFFIX = '_hair'


def lines(d):
    with open(os.path.join(d, 'skins.txt'), 'rb') as f:
        b = f.read()
    nl = '\r\n' if b'\r\n' in b else '\n'
    return b.decode('latin-1').split(nl), nl


def hair_at(L, skin):
    """스킨 이름 줄 다음 3줄 뒤가 머리 개수, 그다음 줄이 머리 목록(skins.txt 버전 1)."""
    i = next((k for k, x in enumerate(L) if x.split()[:1] == [skin] and len(x.split()) == 2), None)
    if i is None:
        raise SystemExit(f'스킨 없음: {skin}')
    n = int(L[i + 3].strip()); names = L[i + 4].split()
    if n != len(names):
        raise SystemExit(f'{skin}: 머리 개수 {n} != 목록 {len(names)}')
    return i + 3, names


def drop_resource_line(b, name):
    """module.ini 바이트에서 'load_mod_resource = <name>' 줄 하나를 뺀다. 줄 끝이 \\r\\n이든 \\n이든 찾고, 남는 줄의 줄 끝은 그대로 둔다.
    그 줄이 정확히 하나가 아니면 중단한다(수정 지시서 5 PF-C14: 전에는 \\r\\n일 때만 찾았고 못 찾아도 지나갔다)."""
    L = b.split(b'\n')      # 줄 끝의 \r은 줄에 붙은 채로 둔다
    key = lambda x: [t.strip() for t in x.decode('latin-1').split('#', 1)[0].split('=', 1)]  # noqa: E731
    hits = [k for k, x in enumerate(L) if key(x) == ['load_mod_resource', name]]
    if len(hits) != 1:
        raise PortError(f'module.ini에서 리소스 줄 load_mod_resource = {name}을 {len(hits)}곳 찾음(1곳이어야 함)')
    del L[hits[0]]
    return b'\n'.join(L)


def port(dst, out, src=DEF_SRC, skins=('pretty_woman',)):
    D, nl = lines(dst); S, _ = lines(src)
    plan, need = {}, []
    for sk in skins:
        at, dn = hair_at(D, sk); _, sn = hair_at(S, sk)
        extra = [x for x in sn if x not in dn]
        plan[sk] = dict(at=at, before=len(dn), add=extra, prefix=(dn == sn[:len(dn)]))
        need += extra
    if not need:
        return dict(identity=True, skins=plan)
    os.makedirs(out, exist_ok=True)
    PR.MAT_BRF, PR.MESH_BRF = 'pandol_port_mat' + SUFFIX, 'pandol_port_meshes' + SUFFIX
    res = PR.build(src, dst, None, out, need=set(need))
    if res['materials'] == 0 and res['texture_records'] == 0:
        # 재질·텍스처를 모두 대상 것으로 재사용하면 빈 재질 BRF와 그 module.ini 줄을 뺀다
        os.remove(os.path.join(out, 'Resource', PR.MAT_BRF + '.brf'))
        ini = os.path.join(out, 'module.ini')
        with open(ini, 'rb') as f:
            b = f.read()
        b = drop_resource_line(b, PR.MAT_BRF)
        with open(ini, 'wb') as f:
            f.write(b)
    if os.path.isdir(os.path.join(out, 'Textures')) and not os.listdir(os.path.join(out, 'Textures')):
        os.rmdir(os.path.join(out, 'Textures'))
    for sk, p in plan.items():
        at = p['at']; names = D[at + 1].split() + p['add']
        D[at] = D[at].replace(D[at].strip(), str(len(names)))
        D[at + 1] = ' ' + '  '.join(names) + ' '
    with open(os.path.join(out, 'skins.txt'), 'wb') as f:
        f.write(nl.join(D).encode('latin-1'))
    log = dict(identity=False, skins={k: {kk: v for kk, v in p.items() if kk != 'at'} for k, p in plan.items()},
               resources={k: v for k, v in res.items() if not k.endswith('_names')}, imported=res.get('imported_names'))
    with open(os.path.join(out, 'skin_hair_log.json'), 'w', encoding='utf-8') as f:
        json.dump(log, f, ensure_ascii=False, indent=1)
    return log


def main():
    a = argparse.ArgumentParser()
    a.add_argument('dst'); a.add_argument('out')
    a.add_argument('--src', default=DEF_SRC); a.add_argument('--skins', default='pretty_woman')
    o = a.parse_args()
    out = os.path.abspath(o.out)
    if os.sep + 'modules' + os.sep in out.lower() + os.sep:
        raise SystemExit('출력 폴더는 Modules 밖이어야 한다.')
    if os.path.exists(out):
        raise SystemExit(f'출력 폴더가 이미 있다: {out}')
    log = port(o.dst, out, o.src, [x for x in o.skins.split(',') if x])
    if log['identity']:
        print('스킨 머리: 더할 것 없음'); return
    for k, p in log['skins'].items():
        print(f'  {k}: {p["before"]} + {len(p["add"])} (pandol 앞부분과 같음: {p["prefix"]})')
    print('  리소스', log['resources'])


if __name__ == '__main__':
    main()
