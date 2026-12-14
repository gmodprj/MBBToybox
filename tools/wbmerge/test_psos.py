"""공성전 맵 교체(빌드 25단계) 시험. 사용: py -I -X utf8 tools/wbmerge/test_psos.py <24단계까지 적용한 모듈(체인 출력의 base24)>

입력에는 루트 txt·ini만 있어도 된다. Data/flora_kinds.txt는 게임 모듈 폴더에서 읽는다(체인과 같다).
받은 맵(download/scenes)이 없으면 장면을 쓰는 시험을 할 수 없어 실패한다."""
import copy
import json
import os
import re
import shutil
import struct
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import chain  # noqa: E402
import psos_patch as P  # noqa: E402
import sco  # noqa: E402
from wbfmt import load_names, read_lines  # noqa: E402

CFG, SRC = os.path.join(HERE, 'psos.json'), os.path.join(P.ROOT, 'download', 'scenes')
bad = []


def check(c, m):
    if not c:
        bad.append(m); print('  실패:', m)


def stops(f, word, m):
    try:
        f()
    except P.PsosError as e:
        check(word in str(e), f'{m}: 다른 까닭으로 멈춤 {e}')
    else:
        check(False, f'{m}: 멈추지 않음')


def sco_tests():
    """고치지 않고 다시 쓰면 바이트가 같고, 고친 물체 말고는 원본 그대로다."""
    paths = [os.path.join(SRC, *c['src'].split('/')) for c in json.load(open(CFG, encoding='utf-8'))['scenes'].values()]
    game = [p for p in sco.files(os.path.join(chain.GAME, 'SceneObj')) if re.search(r'scn_(town_\d+_(center|walls)|castle_\d+_exterior)\.sco$', p)]
    check(len(game) == 78, f'설치본 공성 장면 파일 {len(game)}개')      # 도시 18곳 두 장면씩, 성 1~40, 쓰지 않는 성 파일 49·50
    for p in paths + game:
        s = sco.Scene(p)
        check(sco.edit(s) == s.data, f'왕복이 다르다 {os.path.basename(p)}')
        o = next(x for x in s.objects if x.kind == sco.PROP); t = sco.pack(sco.PROP, 'spr_x', (1, 2, 3))
        check(len(t) == 12 + 36 + 12 + 4 + 5 + 8 + 12 and s.data[o.start + 60:o.start + 64] == len(o.name).to_bytes(4, 'little'), '물체 형식')
        b = sco.edit(s, [t]); q = tempfile.NamedTemporaryFile(delete=False, suffix='.sco'); q.write(b); q.close(); n = sco.Scene(q.name); os.unlink(q.name)
        check(len(n.objects) == len(s.objects) + 1 and n.objects[-1].name == 'spr_x' and n.objects[-1].pos == (1, 2, 3) and n.ai == s.ai and n.terrain == s.terrain and len(b) == len(s.data) + len(t), f'더한 장면 {os.path.basename(p)}')


def ai_gap(s, pos):
    """pos의 바로 위나 아래에 있는 AI 길 면까지의 높이 차이(가장 작은 것). 덮는 면이 없으면 None."""
    d, p = s.data, s.objects[-1].end + 4; n, = struct.unpack_from('<I', d, p); V = [struct.unpack_from('<3f', d, p + 4 + 12 * i) for i in range(n)]; p += 4 + 12 * n
    p += 4 + 20 * struct.unpack_from('<I', d, p)[0]; n, = struct.unpack_from('<I', d, p); p += 4; got = []
    for _ in range(n):
        k, = struct.unpack_from('<I', d, p); q = [V[i] for i in struct.unpack_from(f'<{k}I', d, p + 4)]; p += 4 + 8 * k; p += 8 if struct.unpack_from('<I', d, p)[0] else 4
        for a, b, c in ((q[0], q[j], q[j + 1]) for j in range(1, k - 1)):
            m = (b[1] - c[1]) * (a[0] - c[0]) + (c[0] - b[0]) * (a[1] - c[1])
            if abs(m) > 1e-9:
                u = ((b[1] - c[1]) * (pos[0] - c[0]) + (c[0] - b[0]) * (pos[1] - c[1])) / m; v = ((c[1] - a[1]) * (pos[0] - c[0]) + (a[0] - c[0]) * (pos[1] - c[1])) / m
                if min(u, v, 1 - u - v) >= 0:
                    got.append(abs(pos[2] - u * a[2] - v * b[2] - (1 - u - v) * c[2]))
    return min(got, default=None)


def tool_stops():
    """장면 도구가 틀린 입력을 조용히 받지 않는다."""
    c = json.load(open(CFG, encoding='utf-8'))['scenes']['scn_castle_39_exterior']; s = sco.Scene(os.path.join(SRC, *c['src'].split('/'))); n = len(s.objects)
    unit = lambda num, body: struct.pack('<5I', 0xFF4AD1A6, 12 + 8 + 1 + 4 + len(body), 1, 1, 1) + struct.pack('<iI', num, 1) + b'x' + struct.pack('<I', 1) + body  # noqa: E731  1칸짜리 지형
    I = lambda *v: struct.pack(f'<{len(v)}I', *v)  # noqa: E731,E741
    for f, m in ((lambda: sco.edit(s, (), {n: None}), '범위 밖 물체를 지움'), (lambda: sco.edit(s, (), {0: b''}), '빈 바이트로 바꿈'),
                 (lambda: sco.ground(unit(-7, I(2)), len(unit(-7, I(2)))), '높이 층이 칸 수를 넘음'), (lambda: sco.ground(unit(2, I(2)), len(unit(2, I(2)))), '칠 층이 칸 수를 넘음'),
                 (lambda: sco.ground(unit(2, I(0, 2) + b'ab'), len(unit(2, I(0, 2) + b'ab'))), '칠 값이 칸 수를 넘음')):
        try:
            f()
        except ValueError:
            continue
        check(False, f'{m}: 멈추지 않음')
    ok = unit(2, I(0, 1) + b'a'); check(sco.ground(ok, len(ok))[2][0][3] == b'a', '1칸짜리 지형')
    spr = 'spr_snowy_destroy_windmill'; gone = {'op': 'remove', 'name': spr, 'count': 1}; e = {'op': 'add_entry', 'entry': 63, 'pos': [1, 1, 1], 'turn': 0}
    stops(lambda: P.apply_edits(s, [gone, {'op': 'rename', 'name': spr, 'to': 'spr_x'}]), '두 번', '같은 소품을 지우고 바꿈')
    stops(lambda: P.apply_edits(s, [e, e]), '이미 있다', '같은 진입점을 두 번 더함')
    flat = '0x' + '0' * 8 + 'b' + '0' * 39
    stops(lambda: P.set_region(flat, 4), '숲 여부', '숲 비트가 바뀌는 땅 종류'); stops(lambda: P.set_region(flat, 16), '모르는 땅', '한 자리를 넘는 땅 종류')
    check(P.set_region(flat, 12) == flat.replace('b', 'c'), '땅 종류 바꾸기')


def main():
    if len(sys.argv) != 2:
        print(__doc__); return 2
    base = sys.argv[1]; tmp = tempfile.mkdtemp(prefix='psos_test_')
    try:
        mod = os.path.join(tmp, 'm'); shutil.copytree(base, mod, ignore=shutil.ignore_patterns('Data', 'SceneObj', 'Resource', 'Textures')); os.makedirs(os.path.join(mod, 'Data'))
        fl = os.path.join(mod, 'Data', 'flora_kinds.txt'); shutil.copyfile(os.path.join(chain.GAME, 'Data', 'flora_kinds.txt'), fl)
        # 설치본에 이미 25단계가 들어 있으면 시험용으로 뗀다
        L = read_lines(fl); cut = [i for i, x in enumerate(L) if x.split(' ')[0] in P.FLORA]
        if cut:
            L = L[:cut[0]]; L[0] = L[0].replace(L[0].strip(), str(int(L[0]) - len(cut))); P.write_lines(fl, L)
        ini = os.path.join(mod, 'module.ini'); P.write_lines(ini, [x for x in read_lines(ini) if x.split('=')[-1].strip() not in P.BRFS])
        print('[1] 장면 파일 왕복'); sco_tests(); tool_stops()
        print('[2] 생성'); out = os.path.join(tmp, 'o'); r = P.build(mod, out, SRC, CFG); cfg = json.load(open(CFG, encoding='utf-8'))['scenes']
        check((len(r['props']), len(r['flora']), len(r['resources'])) == (6, 3, 2), f'더한 수 {r}')
        check(sorted(chain.scope(out)) == ['module.ini', 'scene_props.txt', 'scenes.txt'], f'쓴 txt {sorted(chain.scope(out))}')
        check(sorted(os.listdir(os.path.join(out, 'SceneObj'))) == sorted(x + '.sco' for x in cfg), '쓴 장면')
        print('[3] scenes.txt는 세 칸만 바뀐다')
        a, b = read_lines(os.path.join(mod, 'scenes.txt')), read_lines(os.path.join(out, 'scenes.txt')); check(len(a) == len(b), '줄 수')
        head = {x.split(' ')[0]: i for i, x in enumerate(a) if x.startswith('scn_')}; may = {i for s in cfg for i in (head[s], head[s] + 3)}
        check({i for i in range(len(a)) if a[i] != b[i]} <= may, '다른 줄이 바뀜')
        for s in cfg:
            x, y = a[head[s]].split(' '), b[head[s]].split(' '); check({k for k in range(len(x)) if x[k] != y[k]} <= {2, 10} and len(x) == len(y), f'{s} 머리 칸')
            check(a[head[s] + 1:head[s] + 3] == b[head[s] + 1:head[s] + 3], f'{s} 출입·상자 목록')
        check([b[head[f'scn_town_{n}_center'] + 2].split() for n in (2, 13)] == [['1', '1055'], ['1', '1053']], '보물 상자의 병종')
        check(len(cfg) == 75 and all(f'scn_castle_{i}_exterior' in cfg for i in range(1, 41)), f'배정표 장면 {len(cfg)}개')      # 도시 18곳 두 장면씩(도시 5는 성벽만), 성 40곳 모두
        check({f'scn_town_{i}_{k}' for i in range(1, 19) for k in ('center', 'walls')} - set(cfg) == {'scn_town_5_center'}, '바꾸지 않은 도시 장면')      # Jelkala 거리는 AI 길이 끊겨 쓰지 않는다
        shop = {s: {9, 10, 11, 12} - set(sco.Scene(os.path.join(out, 'SceneObj', s + '.sco')).entries()) for s in cfg if '_center' in s}; check(not any(shop.values()), f'상인 자리가 없는 거리 {shop}')
        check({s for s, c in cfg.items() if c.get('keep')} == {'scn_castle_6_exterior', 'scn_castle_15_exterior', 'scn_town_5_walls', 'scn_town_14_walls', *(f'scn_town_{i}_{k}' for i in (3, 15) for k in ('center', 'walls'))}, '고치지 않는 장면')
        check(all(b[head[s] + 3] == a[head[s] + 3] for s in (f'scn_castle_{i}_exterior' for i in (3, 6, 7, 20, 27, 32, 35, 36))), 'PoP 바깥 지형을 둘 성')
        region = {s: [x.split(' ')[10] for x in (b[head[s]], '- ' * 10 + P.source_row(os.path.join(SRC, *c['row']['file'].split('/')), c['row'].get('scene'))[1])] for s, c in cfg.items()}
        check({s: y[10] + x[10] for s, (x, y) in region.items() if x != y} == {'scn_castle_18_exterior': '34', 'scn_castle_19_exterior': 'bc'}, '땅 종류를 바꾼 성')
        check(all(x[:10] + x[11:] == y[:10] + y[11:] for x, y in region.values() if x != y), '땅 종류 말고 다른 칸이 바뀜')
        print('[4] 소품·식물은 끝에만 붙는다')
        full = os.path.join(tmp, 'f'); shutil.copytree(mod, full); chain.overlay_files(out, full); n0, n1 = load_names(mod), load_names(full)
        check(n1['spr'][:len(n0['spr'])] == n0['spr'] and n1['spr'][len(n0['spr']):] == P.PROPS, '소품 번호'); p = read_lines(os.path.join(out, 'scene_props.txt')); check(int(p[1]) == len(n1['spr']), '소품 개수 머리')
        check(all(n0[k] == n1[k] for k in n0 if k != 'spr'), '다른 목록이 바뀜')
        f0, f1 = read_lines(fl), read_lines(os.path.join(out, 'Data', 'flora_kinds.txt')); rec = [x.split() for x in f1 if re.match(r'\S+ \d+ \d+ *$', x)]
        check(f1[1:len(f0)] == f0[1:] and int(f1[0]) == int(f0[0]) + 3 == len(rec), '식물 목록')
        check(all(int(x[1]) & P.FLORA_REGION == 0 for x in rec if x[0] in P.FLORA), '식물이 지형에 저절로 깔린다')
        at = {x.split(' ')[0]: i for i, x in enumerate(f1) if re.match(r'\S+ \d+ \d+ *$', x)}; check(f1[at['pine_6'] + 1:at['pine_6'] + 3] == f1[at['pine_4'] + 1:at['pine_4'] + 3], 'pine_6의 모양')
        h = [*at.values(), len(f1)]; check(all(len([x for x in f1[i + 1:j] if x.strip()]) == int(f1[i].split()[2]) * (2 if int(f1[i].split()[1]) & P.FLORA_TREE else 1) for i, j in zip(h, h[1:])), '식물마다 줄 수(나무는 모양마다 두 줄)')
        refs = {(v >> 56, v & ((1 << 56) - 1)) for x in p[p.index(next(y for y in p if y.startswith('spr_prison_cart_door_left'))):] for w in x.split() if w.isdigit() and (v := int(w)) >> 56 in P.REFS}
        check({(n1['snd'] if t == 16 else n1['psys'])[i] for t, i in refs} == {'snd_dummy_hit', 'snd_dummy_destroyed', 'psys_dummy_smoke', 'psys_dummy_straw'}, f'문 트리거의 소리·입자 {refs}')
        print('[5] 장면의 고친 물체'); S = lambda s: sco.Scene(os.path.join(out, 'SceneObj', s + '.sco'))  # noqa: E731
        for s in (x for x in cfg if re.match(r'scn_town_\d+_walls', x)):
            w = S(s); inv = [o for o in w.objects if o.name == 'spr_inventory']; e = next(o for o in w.objects if o.kind == sco.ENTRY and o.var1 == 0)
            check(not inv if cfg[s].get('keep') else len(inv) == 1 and P.math.dist(inv[0].pos, e.pos) < 2, f'{s} 짐 상자 {inv}')
        c = S('scn_town_2_center').names(); check(c['spr_container_chest_b'] == 1 and c['spr_locked_player_chest'] == 10, '발롱브레 보물 상자')
        check({(s, k) for s in cfg for k in P.PLAIN if S(s).names()[k]} == {('scn_town_2_center', 'spr_container_chest_b'), ('scn_town_13_center', 'spr_container_chest_b')}, '이어진 병종이 없는 상자가 남음')
        for s, (at, f) in {'scn_town_10_center': ((308.2, 88.5, 9.6), (0.989, 0.148)), 'scn_town_18_walls': ((230.5, 313.0, 4.9), (0, -1))}.items():      # 자리와 앞방향(성벽은 성 밖)
            w = S(s); e = [o for o in w.objects if o.kind == sco.ENTRY and o.var1 == 3]; rot = P.struct.unpack_from('<9f', w.data, e[0].start + 12)
            check(len(e) == 1 and P.math.dist(e[0].pos, at) < 0.01 and P.math.dist(rot, (f[1], -f[0], 0, f[0], f[1], 0, 0, 0, 1)) < 0.01, f'{s} 진입점 3 {e} {rot}')
        for s, c in cfg.items():
            raw = open(os.path.join(SRC, *c['src'].split('/')), 'rb').read()
            check((S(s).data == raw) == (not c.get('edits')), f'{s}: 고침 여부가 배정표와 다르다')
            o, w, ed = sco.Scene(os.path.join(SRC, *c['src'].split('/'))), S(s), c.get('edits', []); ops = [e['op'] for e in ed]
            snow, gone = 'snow_flora' in ops, {e['name'] for e in ed if e['op'] == 'remove'}; spot = [(e['entry'], e['pos']) for e in ed if e['op'] == 'remove_entry']
            lost = lambda x: x.name in gone or x.kind == sco.ENTRY and any(x.var1 == k and P.math.dist(x.pos, q) < 0.1 for k, q in spot) or snow and x.kind == sco.FLORA and bool(P.SNOW_DROP.match(x.name))  # noqa: E731
            stay = [x for x in o.objects if not lost(x)]; n = len(stay); more = ops.count('add') + ops.count('add_entry'); plant = lambda x: snow and x.kind == sco.FLORA and not P.SNOW_KEEP.match(x.name)  # noqa: E731
            check(len(o.objects) - n == sum(e['count'] for e in ed if e['op'] == 'remove') + len(spot) + (sum(bool(P.SNOW_DROP.match(x.name)) for x in o.objects if x.kind == sco.FLORA) if snow else 0), f'{s}: 지운 물체 수')
            cut = lambda z, x, k=20: z.data[x.start:x.start + 60] + z.data[x.end - k:x.end]  # noqa: E731  이름(과 바꾼 식물의 변형 번호) 말고 전부
            diff = [x.name for x, y in zip(stay, w.objects) if not plant(x) and o.data[x.start:x.end] != w.data[y.start:y.end]]
            check(len(w.objects) == n + more and all(cut(o, x, 16 if plant(x) else 20) == cut(w, y, 16 if plant(x) else 20) for x, y in zip(stay, w.objects)), f'{s}: 이름 말고 다른 것이 바뀜')
            check(len(diff) == sum(e.get('count', 1) for e in ed if e['op'] in ('rename', 'plain_chests')), f'{s}: 고친 물체 수 {diff}')
            for x, y in zip([e for e in ed if e['op'] == 'add_entry'], [y for y in w.objects[n:] if y.kind == sco.ENTRY]):
                a = P.math.radians(x['turn']); c0, s0 = P.math.cos(a), P.math.sin(a); rot = struct.unpack_from('<9f', w.data, y.start + 12); gap = ai_gap(w, y.pos)
                check(y.var1 == x['entry'] and P.math.dist(y.pos, x['pos']) < 0.01 and P.math.dist(rot, (c0, s0, 0, -s0, c0, 0, 0, 0, 1)) < 0.01, f'{s}: 더한 진입점 {x["entry"]}')
                check('_castle_' not in s or gap is not None and gap < 0.2, f'{s}: 더한 진입점 {x["entry"]}과 AI 길 면의 차이 {gap}')
            e0, e1 = o.objects[-1].end, w.objects[-1].end; ai = 4 + o.ai_bytes
            check(o.data[e0:e0 + ai] == w.data[e1:e1 + ai], f'{s}: AI 메시가 바뀜')
            if 'paint' not in ops:
                check(o.data[e0 + ai:] == w.data[e1 + ai:], f'{s}: 지형이 바뀜')
            else:
                e = next(x for x in ed if x['op'] == 'paint'); g0, g1 = sco.ground(o.data, o.terrain), sco.ground(w.data, w.terrain); mine = {*e['from'], e['to']}
                check(g0[:2] == g1[:2] and [x[:2] for x in g0[2]] == [x[:2] for x in g1[2]] and all(x[2] == y[2] for x, y in zip(g0[2], g1[2]) if x[1] not in mine), f'{s}: 높이나 다른 칠이 바뀜')
                p0, p1 = ({x[1]: x[3] for x in g[2] if x[3] is not None} for g in (g0, g1)); sums = [min(255, sum(v)) for v in zip(*(p0[k] for k in mine))]
                check(not any(any(p1[k]) for k in e['from']) and all(x >= y for x, y in zip(p1[e['to']], sums)), f'{s}: 옮긴 칠')
                rest = [0] * len(sums) if not (other := [v for k, v in p0.items() if k not in mine]) else list(map(max, zip(*other)))
                check(list(p1[e['to']]) == ([max(x, 255 - y) for x, y in zip(sums, rest)] if e.get('fill') else sums), f'{s}: 칠한 세기')
        for s, want in {'scn_castle_18_exterior': 250, 'scn_castle_19_exterior': 199, 'scn_castle_29_exterior': 272}.items():
            f = S(s).names(sco.FLORA); check(f['snowy_pine'] + f['snowy_pine_2'] == want and all(P.SNOW_KEEP.match(k) for k in f), f'{s}: 설원 식물 {dict(f)}')
        for s in (f'scn_castle_{i}_exterior' for i in (12, 25, 37)):
            e = [o for o in S(s).objects if o.kind == sco.ENTRY and o.var1 == 0]; one = next(o for o in S(s).objects if o.kind == sco.ENTRY and o.var1 == 1); ten = next(o for o in S(s).objects if o.kind == sco.ENTRY and o.var1 == 10)
            check(len(e) == 1 and P.math.dist(e[0].pos, one.pos) < P.math.dist(e[0].pos, ten.pos), f'{s}: 공격측 시작 자리가 성 밖이 아님')
        print('[6] 두 번 적용'); again = os.path.join(tmp, 'a'); shutil.copytree(full, again, dirs_exist_ok=True); shutil.copytree(os.path.join(out, 'Data'), os.path.join(again, 'Data'), dirs_exist_ok=True)
        o2 = os.path.join(tmp, 'o2'); r2 = P.build(again, o2, SRC, CFG); check(not (r2['props'] or r2['flora'] or r2['resources']), f'두 번째에도 더함 {r2}')
        check(chain.compare_dirs(out, o2)[0] == [], '두 번 적용한 결과가 다르다')
        print('[7] 멈춤 조건'); full_cfg = json.load(open(CFG, encoding='utf-8'))

        def variant(change):
            d = copy.deepcopy(full_cfg); change(d['scenes']); p = os.path.join(tmp, 'v.json'); json.dump(d, open(p, 'w', encoding='utf-8')); v = os.path.join(tmp, 'v')
            shutil.rmtree(v, ignore_errors=True); return lambda: P.build(mod, v, SRC, p)
        stops(variant(lambda c: c['scn_castle_31_exterior'].update(sha256='0')), '해시', '다른 파일')
        stops(variant(lambda c: c['scn_castle_31_exterior'].update(siege='belfry')), '진입점', '공성탑 진입점이 없는 맵')
        stops(variant(lambda c: c['scn_castle_15_exterior'].update(edits=c['scn_town_2_walls']['edits'])), '고치지 않기로', '고치면 안 되는 맵')
        stops(variant(lambda c: c['scn_castle_31_exterior']['row'].update(scene='scn_x')), '줄 0개', '설명 파일에 없는 장면')
        stops(variant(lambda c: c['scn_castle_15_exterior'].update(row=c['scn_castle_31_exterior']['row'] | {'file': 'mbmc/29. Arch3r - Muidestein/muidestein_scene.txt', 'scene': 'scn_muidestein_quickbattle_entry'})), '밖의 진입점', '다른 성의 지형 코드')
        stops(variant(lambda c: c['scn_town_18_walls'].update(outer='outer_terrain_desert_b')), '바깥 지형', '불러오지 않는 바깥 지형')
        stops(variant(lambda c: c['scn_town_1_walls']['edits'].pop(0)), '열리는 상자', '상자를 정리하지 않은 장면')
        stops(variant(lambda c: c['scn_town_18_walls']['edits'].pop()), '진입점 [3]', '출격 자리가 없는 장면')
        stops(variant(lambda c: c['scn_town_4_walls']['edits'].pop()), '짐 상자', '짐 상자가 없는 성벽')
        stops(variant(lambda c: c['scn_castle_39_exterior']['edits'].pop()), '없는 소품', '없는 소품을 지우지 않은 장면')
        stops(variant(lambda c: c['scn_castle_39_exterior']['edits'][0].update(count=1)), '지울', '지울 수가 다른 장면')
        stops(variant(lambda c: c['scn_castle_12_exterior']['edits'][0].update(pos=[0, 0, 0])), '겹친 진입점', '지울 진입점 자리가 틀린 장면')
        stops(variant(lambda c: c['scn_castle_29_exterior'].update(region=4)), '언덕이 있는', '언덕이 있는 지형의 땅 종류')
        stops(variant(lambda c: c['scn_castle_5_exterior'].pop('edits')), '겹친 진입점', '수비 자리가 겹친 장면')
        stops(variant(lambda c: c['scn_castle_11_exterior'].pop('edits')), '진입점 [0]', '공격측 시작 자리가 없는 장면')
        stops(variant(lambda c: c['scn_town_3_walls']['known'].pop('twice')), '겹친 진입점 [43]', '적지 않은 겹친 진입점')
        stops(variant(lambda c: c['scn_town_3_walls']['known'].update(twice=[43, 44])), '겹친 진입점 [44]', '겹치지 않은 진입점을 적음')
        s = sco.Scene(os.path.join(SRC, *full_cfg['scenes']['scn_town_3_walls']['src'].split('/'))); p3 = os.path.join(tmp, 'three.sco')
        with open(p3, 'wb') as f:
            f.write(sco.edit(s, [sco.pack(sco.ENTRY, '', (230, 180, 28), var1=43)]))
        look = lambda q, tw: P.check_scene('scn_town_3_walls', sco.Scene(q), 'ladder', (455, 462), set(s.names()), set(s.names(sco.FLORA)), 0, {'no_baggage': True, 'twice': tw})  # noqa: E731
        stops(lambda: look(p3, [43]), '겹친 진입점 [43]', '세 번 겹친 진입점'); stops(lambda: look(s.path, [43, 60]), '쓰지 않는 번호', '공성에 쓰지 않는 번호')
        stops(variant(lambda c: c['scn_town_15_walls'].pop('known')), '짐 상자', '짐 상자가 없다고 적지 않은 장면')
        stops(variant(lambda c: c['scn_town_4_walls'].update(known={'no_baggage': True})), '고치지 않는 장면에만', '고치는 장면의 known')
        stops(lambda: P.remap(f'{4 << 56}', mod, mod), '번호 종류', '아이템 번호가 든 트리거')
        print('[8] validate'); chain.py('wbmerge/validate.py', full)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    print('결과:', '통과' if not bad else f'실패 {len(bad)}건'); return bool(bad)


if __name__ == '__main__':
    sys.exit(main())
