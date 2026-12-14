"""공성전 맵 교체(빌드 25단계) 시험. 사용: py -I -X utf8 tools/wbmerge/test_psos.py <24단계까지 적용한 모듈(체인 출력의 base24)>

입력에는 루트 txt·ini만 있어도 된다. Data/flora_kinds.txt는 게임 모듈 폴더에서 읽는다(체인과 같다).
받은 맵(download/scenes)이 없으면 장면을 쓰는 시험을 할 수 없어 실패한다."""
import copy
import json
import os
import re
import shutil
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
        print('[1] 장면 파일 왕복'); sco_tests()
        print('[2] 생성'); out = os.path.join(tmp, 'o'); r = P.build(mod, out, SRC, CFG); cfg = json.load(open(CFG, encoding='utf-8'))['scenes']
        check((len(r['props']), len(r['flora']), len(r['resources'])) == (6, 2, 2), f'더한 수 {r}')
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
        check(len(cfg) == 45, f'배정표 장면 {len(cfg)}개')      # 도시 14곳 두 장면씩, 성 17곳
        check(all(b[head[s] + 3] == a[head[s] + 3] for s in ('scn_castle_6_exterior', 'scn_castle_7_exterior', 'scn_castle_32_exterior', 'scn_castle_35_exterior', 'scn_castle_36_exterior')), 'PoP 바깥 지형을 둘 성')
        print('[4] 소품·식물은 끝에만 붙는다')
        full = os.path.join(tmp, 'f'); shutil.copytree(mod, full); chain.overlay_files(out, full); n0, n1 = load_names(mod), load_names(full)
        check(n1['spr'][:len(n0['spr'])] == n0['spr'] and n1['spr'][len(n0['spr']):] == P.PROPS, '소품 번호'); p = read_lines(os.path.join(out, 'scene_props.txt')); check(int(p[1]) == len(n1['spr']), '소품 개수 머리')
        check(all(n0[k] == n1[k] for k in n0 if k != 'spr'), '다른 목록이 바뀜')
        f0, f1 = read_lines(fl), read_lines(os.path.join(out, 'Data', 'flora_kinds.txt')); rec = [x.split() for x in f1 if re.match(r'\S+ \d+ \d+ *$', x)]
        check(f1[1:len(f0)] == f0[1:] and int(f1[0]) == int(f0[0]) + 2 == len(rec), '식물 목록')
        check(all(int(x[1]) & P.FLORA_REGION == 0 for x in rec if x[0] in P.FLORA), '식물이 지형에 저절로 깔린다')
        refs = {(v >> 56, v & ((1 << 56) - 1)) for x in p[p.index(next(y for y in p if y.startswith('spr_prison_cart_door_left'))):] for w in x.split() if w.isdigit() and (v := int(w)) >> 56 in P.REFS}
        check({(n1['snd'] if t == 16 else n1['psys'])[i] for t, i in refs} == {'snd_dummy_hit', 'snd_dummy_destroyed', 'psys_dummy_smoke', 'psys_dummy_straw'}, f'문 트리거의 소리·입자 {refs}')
        print('[5] 장면의 고친 물체'); S = lambda s: sco.Scene(os.path.join(out, 'SceneObj', s + '.sco'))  # noqa: E731
        for s in (x for x in cfg if re.match(r'scn_town_\d+_walls', x)):
            w = S(s); inv = [o for o in w.objects if o.name == 'spr_inventory']; e = next(o for o in w.objects if o.kind == sco.ENTRY and o.var1 == 0)
            check(len(inv) == 1 and P.math.dist(inv[0].pos, e.pos) < 2, f'{s} 짐 상자 {inv}')
        c = S('scn_town_2_center').names(); check(c['spr_container_chest_b'] == 1 and c['spr_locked_player_chest'] == 10, '발롱브레 보물 상자')
        check({(s, k) for s in cfg for k in P.PLAIN if S(s).names()[k]} == {('scn_town_2_center', 'spr_container_chest_b'), ('scn_town_13_center', 'spr_container_chest_b')}, '이어진 병종이 없는 상자가 남음')
        for s, (at, f) in {'scn_town_10_center': ((308.2, 88.5, 9.6), (0.989, 0.148)), 'scn_town_18_walls': ((230.5, 313.0, 4.9), (0, -1))}.items():      # 자리와 앞방향(성벽은 성 밖)
            w = S(s); e = [o for o in w.objects if o.kind == sco.ENTRY and o.var1 == 3]; rot = P.struct.unpack_from('<9f', w.data, e[0].start + 12)
            check(len(e) == 1 and P.math.dist(e[0].pos, at) < 0.01 and P.math.dist(rot, (f[1], -f[0], 0, f[0], f[1], 0, 0, 0, 1)) < 0.01, f'{s} 진입점 3 {e} {rot}')
        for s, c in cfg.items():
            raw = open(os.path.join(SRC, *c['src'].split('/')), 'rb').read()
            check((S(s).data == raw) == (not c.get('edits')), f'{s}: 고침 여부가 배정표와 다르다')
            o, w = sco.Scene(os.path.join(SRC, *c['src'].split('/'))), S(s); n = len(o.objects); cut = lambda z, x: z.data[x.start:x.start + 60] + z.data[x.end - 20:x.end]  # noqa: E731  이름 말고 전부
            diff = [x.name for x, y in zip(o.objects, w.objects) if o.data[x.start:x.end] != w.data[y.start:y.end]]; ops = [e['op'] for e in c.get('edits', [])]
            check(all(cut(o, x) == cut(w, y) for x, y in zip(o.objects, w.objects)) and o.data[o.objects[-1].end:] == w.data[w.objects[n - 1].end:][sum(y.end - y.start for y in w.objects[n:]):], f'{s}: 이름 말고 다른 것이 바뀜')
            check(len(diff) == sum(e.get('count', 1) for e in c.get('edits', []) if e['op'] in ('rename', 'plain_chests')) and len(w.objects) == n + ops.count('add') + ops.count('add_entry'), f'{s}: 고친 물체 수 {diff}')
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
        stops(lambda: P.remap(f'{4 << 56}', mod, mod), '번호 종류', '아이템 번호가 든 트리거')
        print('[8] validate'); chain.py('wbmerge/validate.py', full)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    print('결과:', '통과' if not bad else f'실패 {len(bad)}건'); return bool(bad)


if __name__ == '__main__':
    sys.exit(main())
