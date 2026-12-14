"""공성전 맵 교체(빌드 25단계, docs/psos/). 24단계 뒤 모듈에 배정표 psos.json의 장면을 넣는다.

사용: py -I -X utf8 tools/wbmerge/psos_patch.py <24단계까지 적용한 모듈> <출력 폴더> [--src <받은 맵 폴더>] [--config <배정표>]

장면 자리(번호·이름·순서)는 그대로 두고 내용만 바꾼다. 거점의 장면 번호가 세이브에 남기 때문이다.
- SceneObj/<장면>.sco: 받은 맵을 해시로 확인해 쓴다. 배정표의 edits(물체·진입점 더하고 지우기, 이름 바꾸기, 설원 식물, 땅 칠)만 고치고 나머지는 원본 바이트다.
- scenes.txt: 그 장면의 깃발·지형 코드·바깥 지형만 바꾼다. 경계·수위·출입 목록·상자 병종 목록은 PoP 값 그대로다.
  배정표에 region이 있으면 지형 코드의 땅 종류(4 = 설원, 12 = 설원 숲)도 바꾼다. 숲 여부(8의 자리 비트)는 원래대로 두어야 한다. 언덕이 없는 평평한 코드만 된다(언덕이 있으면 모양이 달라지는지 확인하지 못했다).
- scene_props.txt: Complete에 없는 Native 소품 6종을 끝에 더한다(앞 번호는 그대로). 트리거의 소리·입자 번호는 이름으로 찾아 바꾼다.
- Data/flora_kinds.txt: 없는 식물 3종을 끝에 더한다. 지형 자동 배치 비트는 뺀다(두면 모든 들판 전투에 덤불이 깔린다).
  pine_6은 게임 본체에도 없는 이름이라 pine_4의 모양을 빌린다(고치지 않기로 한 싱갈 맵이 이 이름을 쓴다).
- module.ini: 새 소품의 메시가 든 게임 본체 BRF 두 개를 부르는 줄. 체인 출력의 module.ini는 설치용이 아니므로 이 두 줄은 설치 때 따로 더한다.
소품 6종과 식물 3종은 지금 쓰는 장면에 없어도 모두 넣는다(나중에 장면을 더해도 번호가 바뀌지 않게). 이미 있으면 더하지 않는다.
열리는 상자는 PoP에 이어진 상자 병종이 있는 만큼만 남는다(나머지는 배정표의 plain_chests로 열리지 않는 소품이 된다).
파일의 해시가 다르거나, 바깥 지형이 PoP가 쓰지 않는 이름이거나, 공성 진입점·소품·식물이 모자라거나, 물체가 지형 밖에 있으면 멈춘다.
고치지 않기로 한 장면(keep)은 짐 상자나 겹친 진입점을 손볼 수 없으므로 배정표의 known에 적은 것만 봐준다. 적은 것과 실제가 다르면 멈춘다."""
import argparse
import hashlib
import json
import math
import os
import re
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import sco  # noqa: E402
from wbfmt import read_lines, write_lines, names_from_regex, TAG_SHIFT, IDX_MASK  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(HERE))
GAME = r'E:\SteamLibrary\steamapps\common\MountBlade Warband'
PROPS = ['spr_mine_a', 'spr_prison_cart', 'spr_prison_cart_door_left', 'spr_prison_cart_door_right', 'spr_suspension_bridge_a', 'spr_rock_bridge_a']
FLORA = ['dry_bush', 'dry_leaves', 'pine_6']
FLORA_LIKE = {'pine_6': 'pine_4'}                  # 게임 본체에도 없는 이름 → 모양을 빌릴 식물
FLORA_TREE = 0x400000                              # 나무: 모양마다 한 줄이 더 붙는다(다른 나무 이름 두 개)
FLORA_REGION = 0xFFFF                              # 지형마다 저절로 깔리는 비트(평지·초원·설원·사막과 숲)
BRFS = ['wb_mp_objects_a', 'prisonCart']
SIEGE = {0, 3, 10, 11, 15, *range(40, 47)}         # 공격·수비·출격
BELFRY = {47, *range(50, 56)}
PLAIN = {'spr_chest_a': 'spr_chest_gothic', 'spr_container_chest_b': 'spr_chest_b', 'spr_container_chest_c': 'spr_chest_c',
         'spr_player_chest': 'spr_locked_player_chest', 'spr_container_small_chest': 'spr_sack'}      # 열리는 상자 → 열리지 않는 소품(자루 말고는 모양이 같다)
VISIT = {1, 2, 7, 24}                              # 성 방문(23은 쓰는 줄이 없어 보지 않는다)
OUTERS = {'sea_outer_terrain_2': 'pop_terrain_borders'}       # PoP 장면은 쓰지 않지만 Complete가 이미 부르는 파일에 메시가 있는 바깥 지형
SNOW_PINE = re.compile(r'(pine_\d+|tree_\w+|beech|aspen|tall_tree)$')                                  # 설원에서 눈 덮인 소나무로 바꿀 나무
SNOW_DROP = re.compile(r'(grass\w*|wheat|fern|\w+_flower|grape_vineyard\w*|bushes\d+_a|(spiky|common|buddy|seedy|small)_plant|dry_leaves)$')     # 지울 풀·꽃
SNOW_KEEP = re.compile(r'(bush_new_\d|big_bush|thorn_a|basak|dry_bush|small_rock|valleyRock_\w+|rock_snowy2?|snowy_pine(_2)?)$')
STREET = {0, 2, *range(23, 29)}                    # 시가전
REFS = {14: ('particle_systems.txt', r'^(psys_\S+)'), 16: ('sounds.txt', r'^\s?(snd_\S+)')}


class PsosError(Exception):
    pass


def need(ok, msg):
    if not ok:
        raise PsosError(msg)


def terrain_size(code):
    """지형 코드에 든 가로·세로(엔진 단위 m 근사)."""
    h = code[2:]; need(len(h) in (40, 48), f'지형 코드 길이 {len(h)}')
    v = int(h[(len(h) - 32):][:8], 16)
    return v & 0x3ff, (v >> 10) & 0x3ff


def source_row(path, scene):
    """설명 파일에서 (깃발, 지형 코드, 바깥 지형). 장면 이름이 없으면 코드만 든 파일로 보고 나머지는 None."""
    t = open(path, encoding='latin-1').read().split()
    if scene is None:
        c = [x for x in t if re.fullmatch(r'0x[0-9a-fA-F]+', x)]; need(len(c) == 1, f'{path}: 지형 코드 {len(c)}개')
        return None, c[0], None
    at = [i for i, x in enumerate(t) if x == scene]; need(len(at) == 1, f'{path}: {scene} 줄 {len(at)}개')
    r = t[at[0]:]; i = 11
    for _ in range(2):                             # 출입 목록, 상자 병종 목록
        i += 1 + int(r[i])
    return int(r[2]), r[10], r[i]


def patch_scenes(L, rows):
    """scenes.txt 줄에서 장면마다 깃발·지형 코드·바깥 지형만 바꾼다. 레코드는 네 줄(머리, 출입, 상자, 바깥 지형)."""
    L = list(L); at = {x.split(' ', 1)[0]: i for i, x in enumerate(L) if x.startswith('scn_')}
    for scene, (flags, code, outer) in rows.items():
        need(scene in at, f'scenes.txt에 {scene}이 없다'); i = at[scene]; h = L[i].split(' ')
        need(re.fullmatch(r'0x[0-9a-fA-F]+', h[10]) and len(L[i + 3].split()) == 1 and not L[i + 3].startswith('scn_'), f'{scene} 레코드 형식')
        if flags is not None:
            h[2] = str(flags)
        h[10] = code; L[i] = ' '.join(h)
        if outer is not None:
            L[i + 3] = L[i + 3].replace(L[i + 3].strip(), outer)
    return L


def scene_lists(L):
    """({장면: 이어진 상자 병종 수}, 쓰고 있는 바깥 지형 이름)"""
    at = [i for i, x in enumerate(L) if x.startswith('scn_')]
    return {L[i].split(' ', 1)[0]: int(L[i + 2].split()[0]) for i in at}, {L[i + 3].strip() for i in at}


def remap(line, src, dst):
    """소품 트리거 줄의 소리·입자 번호를 이름으로 옮긴다. 다른 종류의 모듈 번호가 있으면 멈춘다."""
    out = []
    for x in line.split(' '):
        v = int(x) if re.fullmatch(r'\d+', x) else 0; tag = v >> TAG_SHIFT
        if tag in REFS:
            f, rx = REFS[tag]; a, b = (names_from_regex(os.path.join(d, f), rx) for d in (src, dst)); n = a[v & IDX_MASK]
            need(n in b, f'{n}이 대상 {f}에 없다'); x = str(tag << TAG_SHIFT | b.index(n))
        else:
            need(tag in (0, 1, 17), f'옮길 줄 모르는 번호 종류 {tag}')
        out.append(x)
    return ' '.join(out)


def add_props(L, native_dir, mod):
    """(줄, 더한 이름). 머리의 개수를 고치고 목록 끝에 붙인다."""
    have = {m[1] for x in L if (m := re.match(r'\s*(spr_\S+) ', x))}; N = read_lines(os.path.join(native_dir, 'scene_props.txt')); new = []; body = []
    for p in PROPS:
        if p in have:
            continue
        at = [i for i, x in enumerate(N) if x.startswith(p + ' ')]; need(len(at) == 1, f'Native에 {p} {len(at)}개')
        j = at[0] + 1
        while j < len(N) and not N[j].startswith('spr_'):
            j += 1
        body += [N[at[0]]] + [remap(x, native_dir, mod) for x in N[at[0] + 1:j]]; new.append(p)
    if not new:
        return list(L), new
    L = list(L); L[1] = L[1].replace(L[1].strip(), str(int(L[1]) + len(new)))
    while L and not L[-1].strip():
        L.pop()
    while body and not body[-1].strip():
        body.pop()
    return L + ['', ''] + body + ['', '', ''], new


def add_flora(L, native):
    have = {x.split(' ')[0] for x in L if re.match(r'\S+ \d+ \d+ *$', x)}; N = read_lines(native); new = []; body = []
    for f in FLORA:
        if f in have:
            continue
        R = L if f in FLORA_LIKE else N; i = next(i for i, x in enumerate(R) if x.startswith(FLORA_LIKE.get(f, f) + ' ')); _, flags, n = R[i].split(); k = int(n) * (2 if int(flags) & FLORA_TREE else 1)
        body += [f'{f} {int(flags) & ~FLORA_REGION} {n}'] + R[i + 1:i + 1 + k]; new.append(f)
    if not new:
        return list(L), new
    L = list(L); L[0] = L[0].replace(L[0].strip(), str(int(L[0]) + len(new)))
    tail = []
    while L and not L[-1].strip():
        tail.append(L.pop())
    return L + body + tail, new


def add_resources(L):
    have = {x.split('#')[0].split('=')[1].strip() for x in L if re.match(r'\s*load_resource\s*=', x)}; new = [f'load_resource = {b}' for b in BRFS if b not in have]
    last = max(i for i, x in enumerate(L) if re.match(r'\s*load_resource\s*=', x))
    return L[:last + 1] + new + L[last + 1:], new


def set_region(code, region):
    """지형 코드의 땅 종류 칸(48자리 코드의 아홉째)을 바꾼다. 계곡·언덕·거칠기가 모두 0인 코드만."""
    h = code[2:]; need(len(h) == 48, f'지형 코드 길이 {len(h)}'); need(int(h[8:16], 16) & 0x1fffff == 0, '언덕이 있는 지형 코드라 땅 종류를 바꾸지 않는다')
    need(region in (2, 3, 4, 5, 10, 11, 12, 13), f'모르는 땅 종류 {region}'); need((region ^ int(h[8], 16)) & 8 == 0, f'땅 종류 {h[8]} → {region:x}: 숲 여부가 바뀐다')
    return code[:10] + f'{region:x}' + code[11:]


def renamed(s, o, to, var1=None):
    m = to.encode('latin-1'); b = s.data[o.start:o.end]; k = 12 + 36 + 12      # 머리 12 + 회전 36 + 위치 12 뒤가 이름
    r = b[k + 4 + len(o.name):]
    return b[:k] + len(m).to_bytes(4, 'little') + m + (r if var1 is None else struct.pack('<i', var1) + r[4:])


def snow_flora(s, rep):
    """나무를 눈 덮인 소나무로, 바위를 눈 덮인 바위로 바꾸고 풀·꽃을 지운다. 관목과 작은 돌은 둔다."""
    for i, o in enumerate(s.objects):
        if o.kind != sco.FLORA:
            continue
        if SNOW_PINE.match(o.name):
            rep[i] = renamed(s, o, 'snowy_pine_2' if i % 3 else 'snowy_pine', 0)      # 메시가 하나씩이라 변형 번호는 0
        elif o.name == 'rock':
            rep[i] = renamed(s, o, 'rock_snowy2', o.var1 % 4)
        elif SNOW_DROP.match(o.name):
            rep[i] = None
        else:
            need(SNOW_KEEP.match(o.name), f'설원에서 어떻게 할지 정하지 않은 식물 {o.name}')


class Once(dict):
    """같은 물체를 두 번 고치면 앞의 것이 조용히 사라지므로 멈춘다."""
    def __setitem__(self, i, v):
        need(i not in self, f'물체 {i}번을 두 번 고친다'); super().__setitem__(i, v)


def apply_edits(s, edits):
    add, rep, paints, came = [], Once(), [], set()
    for e in edits:
        if e['op'] == 'add':
            at = [o for o in s.objects if o.kind == sco.ENTRY and o.var1 == e['entry']]; need(at, f'진입점 {e["entry"]}이 없다')
            add.append(sco.pack(sco.PROP, e['name'], [a + b for a, b in zip(at[0].pos, e['offset'])]))
        elif e['op'] == 'add_entry':
            need(e['entry'] not in s.entries() and e['entry'] not in came, f'진입점 {e["entry"]}이 이미 있다'); came.add(e['entry']); a = math.radians(e['turn']); c, d = math.cos(a), math.sin(a)
            b = sco.pack(sco.ENTRY, '', e['pos'], var1=e['entry']); add.append(b[:12] + struct.pack('<9f', c, d, 0, -d, c, 0, 0, 0, 1) + b[48:])
        elif e['op'] == 'plain_chests':
            hit = [i for i, o in enumerate(s.objects) if o.kind == sco.PROP and o.name in PLAIN]
            need(len(hit) == e['count'], f'열리는 상자 {len(hit)}개(배정표 {e["count"]}개)')
            for i in hit:
                rep[i] = renamed(s, s.objects[i], PLAIN[s.objects[i].name])
        elif e['op'] == 'rename':
            hit = [i for i, o in enumerate(s.objects) if o.kind == sco.PROP and o.name == e['name'] and ('pos' not in e or math.dist(o.pos, e['pos']) < 0.1)]
            need(len(hit) == 1, f'{e["name"]} {len(hit)}개(하나여야 한다)'); rep[hit[0]] = renamed(s, s.objects[hit[0]], e['to'])
        elif e['op'] == 'remove':
            hit = [i for i, o in enumerate(s.objects) if o.kind == sco.PROP and o.name == e['name']]
            need(len(hit) == e['count'], f'지울 {e["name"]} {len(hit)}개(배정표 {e["count"]}개)')
            for i in hit:
                rep[i] = None
        elif e['op'] == 'remove_entry':
            at = [i for i, o in enumerate(s.objects) if o.kind == sco.ENTRY and o.var1 == e['entry']]; hit = [i for i in at if math.dist(s.objects[i].pos, e['pos']) < 0.1]
            need(len(at) == 2 and len(hit) == 1, f'겹친 진입점 {e["entry"]} {len(at)}개, 지울 자리 {len(hit)}개'); rep[hit[0]] = None
        elif e['op'] == 'snow_flora':
            snow_flora(s, rep)
        elif e['op'] == 'paint':
            paints.append(e)
        else:
            raise PsosError(f'모르는 고치기 {e["op"]}')
    data = sco.edit(s, add, rep); size = s.terrain
    for e in paints:
        new = sco.paint(data, size, e['from'], e['to'], e.get('fill', False)); size += len(new) - len(data); data = new
    return data


def check_scene(scene, s, siege, size, props, flora, chests, known=None):
    known = known or {}; twice = set(known.get('twice', ()))
    e = set(s.entries())
    if siege:
        want = SIEGE | (BELFRY if siege == 'belfry' else set()) | (VISIT if '_castle_' in scene else set())
    else:
        want = STREET | VISIT
    need(not want - e, f'{scene}: 없는 진입점 {sorted(want - e)}')
    need(twice <= want, f'{scene}: 쓰지 않는 번호를 twice에 적었다 {sorted(twice - want)}'); need(not (bad := {k for k in want if s.entries()[k] != (2 if k in twice else 1)}), f'{scene}: 겹친 진입점 {sorted(bad)}')
    need(not (bad := set(s.names()) - props), f'{scene}: 없는 소품 {sorted(bad)}')
    need(not (bad := set(s.names(sco.FLORA)) - flora), f'{scene}: 없는 식물 {sorted(bad)}')
    n = s.names(); opens = sum(n[x] for x in PLAIN); need(opens <= chests, f'{scene}: 열리는 상자 {opens}개, 이어진 병종 {chests}개')
    if siege and '_town_' in scene:
        need(n['spr_inventory'] == (0 if known.get('no_baggage') else 1), f'{scene}: 짐 상자 {n["spr_inventory"]}개')
    need(s.ai[2] > 0, f'{scene}: AI 메시가 없다')
    out = [o.var1 for o in s.objects if o.kind == sco.ENTRY and not (0 <= o.pos[0] <= size[0] and 0 <= o.pos[1] <= size[1])]
    need(not out, f'{scene}: 지형 {size} 밖의 진입점 {sorted(set(out))}')


def build(mod, out, srcroot, config, game=GAME):
    cfg = json.load(open(config, encoding='utf-8'))['scenes']; native = os.path.join(game, 'Modules', 'Native')
    props_l, np = add_props(read_lines(os.path.join(mod, 'scene_props.txt')), native, mod)
    flora_l, nf = add_flora(read_lines(os.path.join(mod, 'Data', 'flora_kinds.txt')), os.path.join(game, 'Data', 'flora_kinds.txt'))
    ini_l, nb = add_resources(read_lines(os.path.join(mod, 'module.ini')))
    for b in BRFS:
        need(os.path.exists(os.path.join(game, 'CommonRes', b + '.brf')), f'{b}.brf가 게임 본체에 없다')
    props = {m[1] for x in props_l if (m := re.match(r'\s*(spr_\S+) ', x))}; flora = {x.split(' ')[0] for x in flora_l if re.match(r'\S+ \d+ \d+ *$', x)}
    scenes_l = read_lines(os.path.join(mod, 'scenes.txt')); chests, outers = scene_lists(scenes_l); rows, files = {}, {}
    loads = {x.split('#')[0].split('=')[1].strip() for x in ini_l if re.match(r'\s*load_mod_resource\s*=', x)}; outers |= {k for k, f in OUTERS.items() if f in loads}
    for scene, c in cfg.items():
        p = os.path.join(srcroot, *c['src'].split('/')); need(os.path.exists(p), f'받은 맵이 없다: {p}')
        raw = open(p, 'rb').read(); need(hashlib.sha256(raw).hexdigest() == c['sha256'], f'{p}: 해시가 배정표와 다르다')
        need(not (c.get('keep') and c.get('edits')), f'{scene}: 고치지 않기로 한 장면이다(권한 조건)'); need(c.get('keep') or 'known' not in c, f'{scene}: known은 고치지 않는 장면에만 적는다')
        rows[scene] = source_row(os.path.join(srcroot, *c['row']['file'].split('/')), c['row'].get('scene'))
        if 'outer' in c:
            rows[scene] = (*rows[scene][:2], c['outer'])                # null이면 PoP의 바깥 지형을 둔다
        if 'region' in c:
            rows[scene] = (rows[scene][0], set_region(rows[scene][1], c['region']), rows[scene][2])
        need(rows[scene][2] is None or rows[scene][2] in outers, f'{scene}: PoP가 쓰지 않는 바깥 지형 {rows[scene][2]}')
        files[scene] = apply_edits(sco.Scene(p), c['edits']) if c.get('edits') else raw
    scenes_l = patch_scenes(scenes_l, rows)
    os.makedirs(os.path.join(out, 'SceneObj')); os.makedirs(os.path.join(out, 'Data'))
    for scene, b in files.items():
        p = os.path.join(out, 'SceneObj', scene + '.sco')
        with open(p, 'wb') as f:
            f.write(b)
        check_scene(scene, sco.Scene(p), cfg[scene].get('siege'), terrain_size(rows[scene][1]), props, flora, chests[scene], cfg[scene].get('known'))
    write_lines(os.path.join(out, 'scenes.txt'), scenes_l); write_lines(os.path.join(out, 'scene_props.txt'), props_l)
    write_lines(os.path.join(out, 'Data', 'flora_kinds.txt'), flora_l); write_lines(os.path.join(out, 'module.ini'), ini_l)
    return dict(scenes=sorted(files), props=np, flora=nf, resources=nb)


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('module'); ap.add_argument('out')
    ap.add_argument('--src', default=os.path.join(ROOT, 'download', 'scenes')); ap.add_argument('--config', default=os.path.join(HERE, 'psos.json')); a = ap.parse_args()
    if os.sep + 'modules' + os.sep in os.path.abspath(a.out).lower() + os.sep:
        raise SystemExit('출력은 Modules 밖')
    try:
        r = build(a.module, a.out, a.src, a.config)
    except PsosError as e:
        raise SystemExit(f'중단: {e}')
    print(f'장면 {len(r["scenes"])}개, 더한 소품 {len(r["props"])} 식물 {len(r["flora"])} 리소스 줄 {len(r["resources"])}')


if __name__ == '__main__':
    main()
