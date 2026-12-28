"""tree_cfg.py 시험: 예시 명세 컴파일·검사, 장비 정책 위반 검출, 그래프 오류 검출, 추출 → 재컴파일 동일성.

실행: py -I -X utf8 tools/pctf/test_tree_cfg.py <모듈 폴더(체인 출력의 module)>
"""
import contextlib
import copy
import io
import json
import os
import shutil
import sys
import tempfile
from pathlib import Path
from unittest.mock import patch

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import tree_cfg as T  # noqa: E402

REAL = json.load(open(os.path.join(HERE, 'trees', 'pctf_tree.json'), encoding='utf-8'))
SPEC = {'file': {'slot': 3, 'name': 'x'}, 'tier_order': REAL['tier_order'], 'tier_rules': REAL['tier_rules'],
        'trees': [{'name': '예시', 'nodes': [
            {'key': 'recruit', 'name': '예시 신병', 'type': '신병', 'tier': '기초', 'up': ['inf'],
             'equip': {'무기1': 'itm_spear', '머리': 'itm_nasal_helmet', '몸통': 'itm_mail_hauberk', '발': 'itm_hide_boots'}},
            {'key': 'inf', 'name': '예시 보병', 'type': '보병', 'tier': '중하위', 'level': 10, 'up': [],
             'stats': {'힘': 15, '민첩': 12, '한손 무기': 120, '강철 피부': 3, '화기': 150},
             'equip': {'무기1': 'itm_phoenix_sword', '무기2': 'itm_phoenix_heater_shield',
                       '머리': 'itm_phoenix_barbutte_helmet@티어', '몸통': 'itm_phoenix_armor@티어', '발': 'itm_mail_chausses'}}]}]}
if len(sys.argv) < 2:
    raise SystemExit('사용: py -I -X utf8 tools/pctf/test_tree_cfg.py <모듈 폴더(체인 출력의 module)>')
T.MODULE = os.path.abspath(sys.argv[1])          # 작업 폴더를 옮기는 검사가 있어 절대 경로로. 뒤에서 불러오는 생성기(build_orders·build_phoenix12)도 같은 폴더를 읽게
m = T.Module(T.MODULE)
fails = []


def run(spec):
    d, plan = T.compile_spec(spec, m)
    d = {k: (int(v) if isinstance(v, int) else v) for k, v in d.items()}
    w = []
    return T.check_shared(d, m, w) + w, T.check_policy(spec, d, m, plan), d


def expect(label, cond):
    print(('통과 ' if cond else '실패 ') + label)
    if not cond:
        fails.append(label)


# 최종 검수 2차 V035: 완성 모듈의 병종 공방 알림 색. 화면·메뉴에 머무는 알림은 어둡게, 지도에서 뜨는 알림은 색 없이(흰색)
def note_colors():
    import phase0_audit as pa
    from port_items import OPC
    from wbfmt import load_names, TAG_SHIFT, IDX_MASK
    N, say, out = load_names(sys.argv[1]), (OPC['display_message'], OPC['display_log_message']), {}
    for _, w, ops in pa.walk(sys.argv[1]):
        for o, a in ops:
            if o & 0x3FFFFFFF in say and a and a[0] >> TAG_SHIFT == 22 and N['qstr'][a[0] & IDX_MASK].startswith('qstr_pctf_'):
                out.setdefault(w, set()).add(a[1] if len(a) > 1 else None)
    return out


_c = note_colors()
_dark = {f'prsnt_pctf_{x}' for x in 'editor main presets recruit settings stats trees upgrade workshop'.split()} | {
    'pctf_toggle', 'menu_pctf_equip.mno_pctf_eq_default', 'menu_pctf_equip.mno_pctf_eq_cancel', 'menu_pctf_reset_confirm.mno_pctf_reset_ok'}
# 승급 경로가 있는 판은 미리보기에서, 파일 보호판은 검증 센터에서도 안내한다.
_release = T.load_names(T.MODULE)
if 'prsnt_pctf_routes' in _release['prsnt']:
    _dark.add('prsnt_pctf_preview')
if 'qstr_pctf_guard_repair' in _release['qstr']:
    _dark.add('prsnt_pctf_check')
_keep = {'pctf_initialize', 'pctf_sample_edit', 'pctf_inject_error', 'wse_savegame_loaded', 'wse_game_saved'}
expect(f'V035 알림 색: 판정한 자리와 같음 {sorted(set(_c) ^ (_dark | _keep))}', set(_c) == _dark | _keep)
expect('V035 알림 색: 어둡게 ' + str([(w, _c.get(w)) for w in sorted(_dark) if not _c.get(w, {0}) <= {0x1A2F6B, 0x8A1C00, 0x6E3400}]), all(_c.get(w, {0}) <= {0x1A2F6B, 0x8A1C00, 0x6E3400} for w in _dark))
expect('V035 알림 색: 그대로(흰색)', all(_c.get(w) == {None} for w in _keep))

# 최종 검수 2차 PCTF2-C06: Root가 없는 트리도 안내로 끝나고, 컴파일은 입력 명세를 바꾸지 않는다
before = copy.deepcopy(SPEC)
s = copy.deepcopy(SPEC)
s['trees'][0]['nodes'][1]['up'] = ['recruit']
try:
    T.compile_spec(s, m)
    hit = False
except SystemExit as e:
    hit = 'Root 없음' in str(e)
except KeyError:
    hit = False
expect('Root 없는 트리: 안내로 끝남(컴파일한 적 없는 명세)', hit)

errs, pol, d = run(SPEC)
expect('compile_spec은 입력 명세를 바꾸지 않음', SPEC == before)
expect('예시 명세: 게임 규칙·정책 통과', not errs and not pol)
p = next(int(k[1:]) for k in d if k.startswith('f'))
expect('화기 숙련은 공용 파일 키 f<Pool>', d.get(f'f{p}') == 150 and not any(k == f'a{p * 19 + 19}' for k in d))
ex = T.extract(d, m)
expect('추출에 화기 숙련', any(nd.get('stats', {}).get('화기') == 150 for tr in ex['trees'] for nd in tr['nodes']))

s = copy.deepcopy(SPEC)
s['trees'][0]['nodes'][1]['equip']['머리'] = 'itm_nasal_helmet'
expect('중하위 머리가 불사조가 아니면 검출', any('불사조' in x for x in run(s)[1]))

s = copy.deepcopy(SPEC)
nd = s['trees'][0]['nodes'][1]
nd['tier'] = '특수'
nd['equip']['머리'] = 'itm_phoenix_barbutte_helmet@두꺼운'
p = run(s)[1]
expect('특수: 효과 무기 부족·최고 강화 아님 검출', any('효과' in x for x in p) and any('최고' in x for x in p))

s = copy.deepcopy(SPEC)
s['trees'][0]['nodes'][1]['up'] = ['recruit']
try:
    hit = any('Root에 부모' in x or '순환' in x for x in run(s)[0])
except SystemExit as e:
    hit = 'Root 없음' in str(e)
expect('순환(Root가 없어지는 연결) 거부', hit)

s = copy.deepcopy(SPEC)
s['trees'][0]['root'] = 'recruit'
s['trees'][0]['nodes'].append({'key': 'c', 'up': ['inf']})
s['trees'][0]['nodes'][1]['up'] = ['c']
expect('순환(Root 아래 고리) 검출', any('순환' in x for x in run(s)[0]))

s = copy.deepcopy(SPEC)
s['trees'][0]['nodes'][0]['up'] = []
w = run(s)[0]
expect('Root에서 닿지 않는 병종 검출', any('닿지 않음' in x for x in w))

try:
    s = copy.deepcopy(SPEC)
    s['trees'][0]['nodes'][1]['equip']['몸통'] = 'itm_phoenix_armor@위엄 있는'
    T.compile_spec(s, m)
    expect('허용하지 않는 접두사 거부', False)
except SystemExit as e:
    expect('허용하지 않는 접두사 거부', '허용하지 않음' in str(e))

# 최종 검수 PCTF-C07: 승급 비용·주급·레벨·승급 경험치는 0 이상, 표의 상한 이하만 받는다
for key, lim in (('upgrade_cost', T.C.UW_MAX_COST), ('wage', T.C.UW_MAX_WAGE), ('level', T.C.LV_MAX), ('upgrade_xp', T.C.UXP_MAX)):
    for val, ok in ((-1, False), (lim + 1, False), (0, True), (lim, True)):
        s = copy.deepcopy(SPEC)
        s['trees'][0]['nodes'][1][key] = val
        try:
            T.compile_spec(s, m)
            got = True
        except SystemExit as e:
            got = False if key in str(e) and '범위' in str(e) else None
        expect(f"{key} {val}: {'받음' if ok else '범위 밖 거부'}", got is ok)

# 최종 검수 2차 PCTF2-T01: 목표 레벨 상한 62를 글자로 박는다(63은 엔진이 1979로 만든다). 위 반복은 상수를 따라가 63으로 되돌려도 통과한다
for val, label in ((63, 'level 63: 범위 밖 거부(글자로 박은 상한)'), (62, 'level 62: 받음(글자로 박은 상한)')):
    s = copy.deepcopy(SPEC)
    s['trees'][0]['nodes'][1]['level'] = val
    try:
        T.compile_spec(s, m)
        refused = False
    except SystemExit:
        refused = True
    expect(label, refused == (val == 63))


# 최종 검수 2차 PCTF2-C08·C09: 모르는 키·값과 범위 밖 값은 '명세 오류' 한 줄씩으로 모아 알린다
def spec_error(edit):
    """명세를 고쳐 컴파일했을 때의 안내 글. 다른 예외면 '예외 <이름>', 통과하면 빈 글."""
    s = copy.deepcopy(SPEC)
    edit(s)
    try:
        T.compile_spec(s, m)
    except SystemExit as e:
        return str(e)
    except Exception as e:      # noqa: BLE001  안내 없는 예외는 결함이다
        return '예외 ' + type(e).__name__
    return ''


nd = lambda s: s['trees'][0]['nodes'][1]


def two_errors(s):
    nd(s)['type'] = '용기병'
    nd(s)['stats']['마법'] = 5


for label, edit, words in (
        ('모르는 type', lambda s: nd(s).update({'type': '용기병'}), ('용기병',)),
        ('모르는 능력치', lambda s: nd(s)['stats'].update({'마법': 5}), ('마법',)),
        ('모르는 장비 칸', lambda s: nd(s)['equip'].update({'망토': 'itm_spear'}), ('망토',)),
        ('숫자가 아닌 wage', lambda s: nd(s).update({'wage': 'abc'}), ('wage', 'abc')),
        ('숫자가 아닌 recruit_cost', lambda s: s.update({'recruit_cost': 'x'}), ('recruit_cost',)),
        ('없는 활성 트리', lambda s: s.update({'active_tree': '없는 트리'}), ('없는 트리',)),
        ('트리 이름 없음', lambda s: s['trees'][0].pop('name'), ('name',)),
        ('트리에 nodes 없음', lambda s: s['trees'][0].pop('nodes'), ('nodes',)),
        ('병종 key 없음', lambda s: nd(s).pop('key'), ('key',)),
        ('둘을 한 번에', two_errors, ('용기병', '마법'))):
    text = spec_error(edit)
    expect(f'명세 오류 안내: {label}', '명세 오류' in text and all(w in text for w in words))

for label, edit, word in (
        ('힘 99999', lambda s: nd(s)['stats'].update({'힘': 99999}), '범위'),
        ('힘 -5', lambda s: nd(s)['stats'].update({'힘': -5}), '범위'),
        ('한손 무기 100000', lambda s: nd(s)['stats'].update({'한손 무기': 100000}), '범위'),
        ('강타 99', lambda s: nd(s)['stats'].update({'강타': 99}), '범위'),
        ('class true', lambda s: nd(s).update({'class': True}), 'class'),
        ('level 62.9', lambda s: nd(s).update({'level': 62.9}), '정수'),
        ('active_tree 99', lambda s: s.update({'active_tree': 99}), 'active_tree'),
        ('active_tree true', lambda s: s.update({'active_tree': True}), 'active_tree'),
        ('recruit_cost 1.5', lambda s: s.update({'recruit_cost': 1.5}), '정수'),
        ('recruit_cost true', lambda s: s.update({'recruit_cost': True}), '정수'),
        ('트리 recruit_cost 1.5', lambda s: s['trees'][0].update({'recruit_cost': 1.5}), '정수'),
        ('트리 recruit_cost true', lambda s: s['trees'][0].update({'recruit_cost': True}), '정수')):
    text = spec_error(edit)
    expect(f'범위 검사: {label}', '명세 오류' in text and word in text)
expect('recruit_cost -1(무료): 받음', spec_error(lambda s: (s.update({'recruit_cost': -1}), s['trees'][0].update({'recruit_cost': -1}))) == '')
expect('recruit_cost -2: 범위 밖 거부', '범위' in spec_error(lambda s: s.update({'recruit_cost': -2})))
chk = dict(run(SPEC)[2])
chk['a0'] = 99999
w = []
T.check_shared(chk, m, w)
expect('공용 파일 검사: 범위 밖 능력치 경고', any('a0' in x for x in w))

# 2026-12-07: 병과는 이름 또는 번호 0~8(게임에서 고른 5번째 이후 부대). 추출하면 번호 그대로
for val, ok in (('궁수', True), (6, True), (8, True), (9, False), (-1, False)):
    s = copy.deepcopy(SPEC)
    s['trees'][0]['nodes'][1]['class'] = val
    try:
        dd, _ = T.compile_spec(s, m)
        got = T.extract(dd, m, 3, 'x')['trees'][0]['nodes'][1].get('class') == val
    except SystemExit as e:
        got = False if 'class' in str(e) else None
    expect(f"class {val}: {'받음·추출 같음' if ok else '거부'}", got is ok)

# 2026-12-07: 장비 요구치 경고(방패를 들었는데 방패 스킬 0)
s = copy.deepcopy(SPEC)
s['trees'][0]['nodes'][1]['stats']['방패'] = 0
expect('방패 스킬 0 요구치 경고', any(' C4 ' in x for x in T.check_requirements(s, m)))
s['trees'][0]['nodes'][1]['stats']['방패'] = 15
expect('방패 스킬을 맞추면 경고 없음', not any(' C4 ' in x for x in T.check_requirements(s, m)))

# 최종 검수 2차 PCTF2-C07: 요구치 경고는 접두사 가산까지 센다(tree_audit와 같은 결과)
dg = json.load(open(os.path.join(HERE, 'trees', 'orders', 'dragon.json'), encoding='utf-8'))
nd = next(n for tr in dg['trees'] for n in tr['nodes'] if n['key'] == 'Ninf7')
nd['stats']['힘'] = 35
c6 = [x for x in T.check_requirements(dg, m) if ' C6 ' in x]
expect(f'요구치 경고가 접두사 가산을 셈(C6 {len(c6)}줄)', len(c6) == 2 and all(x.startswith('Ninf7(') for x in c6))

ex = T.extract(d, m, 3, 'x')
ex['tier_rules'], ex['tier_order'] = SPEC['tier_rules'], SPEC['tier_order']
d2, _ = T.compile_spec(ex, m)
same = {k: str(v) for k, v in d.items()} == {k: str(v) for k, v in d2.items()}
expect('추출 → 재컴파일 동일', same)

for fname in ('pctf_tree.json', 'phoenix12.json'):
    spec = json.load(open(os.path.join(HERE, 'trees', fname), encoding='utf-8'))
    errs, pol, d = run(spec)
    expect(f"실제 명세 {fname}: 게임 규칙·정책 통과 ({len(pol) + len(errs)}건)", not errs and not pol)
    bad = sorted({ch for tr in spec['trees'] for nd in tr['nodes'] for ch in nd.get('name', '') + tr['name']
                  if ord(ch) > 127 and not (lambda b: len(b) == 2)(ch.encode('euc-kr', 'ignore'))})
    expect(f'{fname} 이름 글자가 게임 글꼴(KS X 1001 한글·ASCII)에 있음 {bad}', not bad)

# 2026-12-10 기사단 군단 18개(자리 10~27): order_armor 규칙, 실제 명세 통과, 생성기 재현, 자리 겹침 없음
s = copy.deepcopy(SPEC)
s['tier_rules'] = {k: ({kk: vv for kk, vv in v.items() if kk != 'phoenix_armor'} | ({'order_armor': True} if v.get('phoenix_armor') else {}))
                   for k, v in SPEC['tier_rules'].items()}
s['order_armor_items'] = ['itm_phoenix_barbutte_helmet', 'itm_phoenix_armor']
expect('order_armor: 목록 안의 장비면 통과', not run(s)[1])
s['order_armor_items'] = ['itm_phoenix_barbutte_helmet']
expect('order_armor: 목록 밖 몸통 검출', any('몸통이 기사단·문화권 장비가 아님' in x for x in run(s)[1]))

sys.path.insert(0, os.path.join(HERE, 'trees'))
import build_orders as BO  # noqa: E402
expect('생성기와 시험이 같은 모듈 폴더를 읽음', os.path.normcase(os.path.abspath(BO.M.dir)) == os.path.normcase(os.path.abspath(m.dir)))
import tree_audit as TA  # noqa: E402
DET = TA.item_detail(m)
NEED = {'말': '승마', '활': '강궁', '방패': '방패', '투척': '강투', '한손': '힘', '양손': '힘', '폴암': '힘', '석궁': '힘',
        '머리': '힘', '몸통': '힘', '발': '힘', '손': '힘'}


def gear_of(nd):
    """칸 -> (종류, 양손잡이, 말 위 불가, 근접 전환 종류, 접두사 포함 요구치). 추출한(게임이 받는) 병종"""
    out = {}
    for slot in TA.SLOTS:
        v = nd['equip'].get(slot)
        if v:
            iid, _, imod = v.partition('@')
            i = m.index[iid]
            fl, diff = DET[i]
            alt = TA.TYPES.get(DET[i + 1][0] & 0xff) if fl & TA.NEXTMELEE and (fl & 0xff) in TA.WEAPON_T else None
            out[slot] = (TA.TYPES.get(fl & 0xff), bool(fl & TA.TWO), bool(fl & TA.NOHORSE), alt, diff + TA.IMOD_REQ.get(imod, 0))
    return out


PH = TA.load_trees(os.path.join(HERE, 'trees', 'phoenix12.json'), m)
slots = {json.load(open(os.path.join(HERE, 'trees', f), encoding='utf-8'))['file']['slot'] for f in ('pctf_tree.json', 'phoenix12.json')}
for o in BO.ORDERS:
    fpath = os.path.join(HERE, 'trees', 'orders', f"{o['slug']}.json")
    spec = json.load(open(fpath, encoding='utf-8'))
    gen = json.loads(json.dumps(BO.make(o)[0], ensure_ascii=False))
    expect(f"{o['slug']}: 생성기 출력과 파일이 같음", gen == spec)
    errs, pol, d = run(spec)
    expect(f"{o['slug']}: 게임 규칙·정책 통과 ({len(pol) + len(errs)}건), 13트리 96병종",
           not errs and not pol and len(spec['trees']) == 13 and sum(len(t['nodes']) for t in spec['trees']) == 96)
    names = [nd['name'] for tr in spec['trees'] for nd in tr['nodes']]
    bad = sorted({ch for x in names + [tr['name'] for tr in spec['trees']] + [spec['file']['name']] for ch in x
                  if ord(ch) > 127 and not (lambda b: len(b) == 2)(ch.encode('euc-kr', 'ignore'))})
    expect(f"{o['slug']}: 이름 중복 없음·글꼴에 있음 {bad}", len(set(names)) == len(names) and not bad)
    expect(f"{o['slug']}: 자리 {spec['file']['slot']}가 다른 명세와 겹치지 않고 1~{T.C.X_FILES - 1}",
           spec['file']['slot'] not in slots and 1 <= spec['file']['slot'] < T.C.X_FILES)
    slots.add(spec['file']['slot'])
    # 장비와 능력치 부합(2026-12-10 사용자 지시: 개선 전 불사조처럼 장비에 맞지 않는 능력치·스킬·숙련이 없게).
    # 1) 감사 도구(접두사 요구치·원거리 숙련 포함) C10 말고 지적 0, C10 병종은 불사조와 같은 수
    trees = TA.load_trees(fpath, m)
    codes = [{c for c, _ in TA.audit_node(nd, m, DET)[1]} for tr in trees for nd in tr['nodes']]
    ph_codes = [{c for c, _ in TA.audit_node(nd, m, DET)[1]} for tr in PH for nd in tr['nodes']]
    expect(f"{o['slug']}: 감사 지적 0(C10 의도 {sum('C10' in c for c in codes)} = 불사조 {sum('C10' in c for c in ph_codes)})",
           all(c <= {'C10'} for c in codes) and [('C10' in c) for c in codes] == [('C10' in c) for c in ph_codes])
    # 2) 불사조 원본과 병종마다 대조: 능력치·스킬·숙련·레벨 같음, 칸마다 장비 종류·양손잡이·말 위 불가·근접 전환 같음,
    #    접두사 포함 요구치 <= 그 병종의 해당 능력치(힘·승마·강궁·방패·강투)
    bad = []
    for tr, ptr in zip(trees, PH):
        for nd, pn in zip(tr['nodes'], ptr['nodes']):
            g, pg = gear_of(nd), gear_of(pn)
            # 방패·승마만 새 방패·말 요구치를 따라 바뀔 수 있다(build_phoenix12.fit P3·P7). 요구치 이상, 불사조 값과 요구치 중 큰 값 이하
            diff = {k for k in set(nd['stats']) | set(pn['stats']) if nd['stats'].get(k) != pn['stats'].get(k)}
            if diff - {'방패', '승마'} or nd.get('level') != pn.get('level'):
                bad.append(f"{nd['name']}: 불사조 {pn['name']}와 다른 능력치 {sorted(diff - {'방패', '승마'})} 또는 레벨")
            for sk, ty in (('방패', '방패'), ('승마', '말')):
                if sk in diff:
                    req = max([x[4] for x in g.values() if x[0] == ty], default=0)
                    if not req <= nd['stats'][sk] <= max(pn['stats'].get(sk, 0), req):
                        bad.append(f"{nd['name']}: {sk} {pn['stats'].get(sk)} -> {nd['stats'][sk]}, 새 요구치 {req}")
            if set(g) != set(pg):
                bad.append(f"{nd['name']}: 장비 칸 {sorted(g)} != {sorted(pg)}")
            for slot in g:
                if slot in pg and g[slot][:4] != pg[slot][:4]:
                    bad.append(f"{nd['name']} {slot}: 종류·플래그 {g[slot][:4]} != 불사조 {pg[slot][:4]}")
                need = NEED.get(g[slot][0])
                if need and nd['stats'].get(need, 0) < g[slot][4]:
                    bad.append(f"{nd['name']} {slot}: 요구 {need} {g[slot][4]} > {nd['stats'].get(need, 0)}")
    expect(f"{o['slug']}: 불사조와 병종별 대조(능력치 같음·장비 종류 같음·요구치 충족) {bad[:3]}", not bad)


# 최종 검수 2차 PCTF2-C12: 장비나 이름을 정하지 않은 병종(게임에서 만든 공용 파일)도 감사가 끝까지 돈다
s = copy.deepcopy(SPEC)
for key in ('equip', 'name'):
    del s['trees'][0]['nodes'][1][key]
nd = next(n for n in T.extract(T.compile_spec(s, m)[0], m)['trees'][0]['nodes'] if 'equip' not in n)
try:
    TA.audit_node(nd, m, DET)
    hit = 'name' not in nd
except KeyError:
    hit = False
expect('감사: 장비·이름 없는 병종도 끝까지', hit)

# PCTF2-C13: 생성기가 능력치를 맞출 때 접두사의 요구치 가산(masterwork +4)까지 센다
nd = copy.deepcopy(next(n for tr in BO.P.build() for n in tr['nodes'] if n['key'] == 'Ninf7'))
nd['equip'] = {'무기1': 'itm_Net_anger_Hercules@masterwork'}
base = DET[m.index['itm_Net_anger_Hercules']][1]
nd['stats']['힘'] = base
BO.P.fit(nd, False)
expect(f"생성기 fit: 접두사 가산까지 맞춤(힘 {base} -> {nd['stats']['힘']})", nd['stats']['힘'] == base + TA.IMOD_REQ['masterwork'])

# PCTF2-C14: 화기 숙련 줄이 없으면 게임이 그 세이브의 값을 그대로 둔다 -> 모든 병종에 적는다
lacking = [(f, nd['key']) for f in ['phoenix12.json'] + [f'orders/{o["slug"]}.json' for o in BO.ORDERS]
           for tr in json.load(open(os.path.join(HERE, 'trees', f), encoding='utf-8'))['trees'] for nd in tr['nodes']
           if '화기' not in nd['stats']]
expect(f'미리 만든 군단 19개: 모든 병종에 화기 줄 (없는 병종 {len(lacking)})', not lacking)

# PCTF2-C15: 방패 후보를 못 찾으면 멈추고, 기병창을 기본 것으로 바꾸면 보고에 남긴다
real_pick = BO.pick_like


def pick_without(lost):
    def f(it, *a, **k):
        return None if it == lost else real_pick(it, *a, **k)
    return f


try:
    BO.pick_like = pick_without('itm_phoenix_heater_shield')
    try:
        BO.make(BO.ORDERS[0])
        msg = ''
    except SystemExit as e:
        msg = str(e)
    except Exception as e:      # noqa: BLE001
        msg = '예외 ' + type(e).__name__
    expect('기사단 생성기: 쓰이는 방패의 후보가 없으면 멈춤', '방패 후보 없음' in msg and 'itm_phoenix_heater_shield' in msg)
    BO.pick_like = pick_without('itm_long_phoenix_knight_lance')
    spec0, rep0 = BO.make(BO.ORDERS[0])
    expect('기사단 생성기: 기병창을 기본 것으로 바꾸면 보고에 남음',
           rep0.get('fallback') == ['itm_long_phoenix_knight_lance'] and rep0['swap']['itm_long_phoenix_knight_lance'] == 'itm_long_cavalry_lance')
finally:
    BO.pick_like = real_pick
reps = {o['slug']: BO.make(o)[1] for o in BO.ORDERS}
expect('기사단 18개: 못 찾은 방패 없음', all(r.get('missing') == [] for r in reps.values()))
expect('기사단 18개: 기본 기병창으로 바뀐 곳은 valkyrie·kraken',
       {s for s, r in reps.items() if r.get('fallback')} == {'valkyrie', 'kraken'})

# PCTF2-T06: 불사조 명세도 생성기 출력과 같고, 감사 지적은 의도한 C10뿐이며, 총사대의 값이 상수와 같다
ph_file = json.load(open(os.path.join(HERE, 'trees', 'phoenix12.json'), encoding='utf-8'))
expect('불사조: 생성기 출력과 파일이 같음', json.loads(json.dumps(BO.P.spec(), ensure_ascii=False)) == ph_file)
codes = [{c for c, _ in TA.audit_node(nd, m, DET)[1]}
         for tr in T.extract(T.compile_spec(ph_file, m)[0], m)['trees'] for nd in tr['nodes']]
expect(f'불사조: 감사 지적은 C10뿐 ({sum(1 for c in codes if c)}병종)', all(c <= {'C10'} for c in codes) and sum(1 for c in codes if c) == 26)
gun = ph_file['trees'][-1]
expect('불사조 총사대: 모집비 1113·병과 6·레벨별 비용표',
       gun['recruit_cost'] == 1113 and len(gun['nodes']) == 12
       and all(nd['class'] == 6 and (nd.get('wage'), nd.get('upgrade_cost'), nd.get('upgrade_xp')) == tuple(BO.P.GUN_COST[nd['level']])
               for nd in gun['nodes']))

# V086: 능력치 이름은 게임 번역의 '매력', 명세의 옛 키 '카리스마'도 받는다
both = []
for key in ('카리스마', '매력'):
    s = copy.deepcopy(SPEC)
    st = s['trees'][0]['nodes'][0].setdefault('stats', {})
    st.pop('카리스마', None)
    st[key] = 10
    try:
        both.append(T.compile_spec(s, m)[0])
    except (KeyError, SystemExit):
        both.append(None)
expect("능력치 키 '매력'과 '카리스마'가 같은 값", both[0] is not None and both[0] == both[1])
got = T.extract(both[0], m)['trees'][0]['nodes'][0]['stats']
expect("추출한 병종의 키는 '매력'", got.get('매력') == 10 and '카리스마' not in got)


# tree_cfg.main: 임시 폴더에서만 쓴다(저장소의 build/pctf_tree와 사용자의 WSE 폴더는 건드리지 않는다). 최종 검수 2차 PCTF2-T05
def cli(*args):
    """main을 불러 (종료 코드, 출력)을 준다. 0 정상, 글로 끝나면 1(글은 출력 뒤에 붙임), 그 밖의 예외는 -1."""
    buf = io.StringIO()
    try:
        with contextlib.redirect_stdout(buf):
            T.main(['tree_cfg.py', *[str(a) for a in args]], m)
        return 0, buf.getvalue()
    except SystemExit as e:
        if e.code is None or isinstance(e.code, int):
            return e.code or 0, buf.getvalue()
        return 1, buf.getvalue() + str(e.code)
    except Exception as e:      # 안내 없는 예외는 결함이다
        return -1, buf.getvalue() + repr(e)


tmp = tempfile.mkdtemp(prefix='pctf_cli_')
keep_dirs, keep_cwd = (T.OUT_DIR, T.WSE_DIR), os.getcwd()
try:
    case_no = [0]

    def fresh(index=None):
        """경우마다 새 준비 폴더(OUT_DIR)와 새 WSE 폴더. index를 주면 그 목록 파일을 미리 둔다."""
        case_no[0] += 1
        T.OUT_DIR = os.path.join(tmp, f'out{case_no[0]}')
        T.WSE_DIR = os.path.join(tmp, f'wse{case_no[0]}')
        os.makedirs(T.WSE_DIR)
        if index is not None:
            json.dump(index, open(os.path.join(T.WSE_DIR, 'pctfindex.json'), 'w', encoding='utf-8'), ensure_ascii=False)
        return T.OUT_DIR, T.WSE_DIR

    def spec_file(name, slot=3, edit=None):
        s = copy.deepcopy(SPEC)
        s['file'] = {'slot': slot, 'name': name}
        if edit:
            edit(s)
        p = os.path.join(tmp, f'{name}_{slot}.json')
        json.dump(s, open(p, 'w', encoding='utf-8'), ensure_ascii=False)
        return p

    # (지킴이) 자리 0·30 거부, 겹침, 목록 합치기, 추출 -> 재컴파일
    for slot in (0, 30):
        out, wse = fresh()
        code, text = cli('install', spec_file('x', slot))
        expect(f'install 자리 {slot}: 거부', code == 1 and '설치 자리' in text and not os.path.exists(out))
    out, wse = fresh()
    code, text = cli('install', spec_file('x', 3), spec_file('y', 3))
    expect('install 같은 자리 둘: 겹친다', code == 1 and '겹친다' in text)
    out, wse = fresh({'f5': '기존'})
    code, text = cli('install', spec_file('x', 3))
    both = [json.load(open(os.path.join(p, 'pctfindex.json'), encoding='utf-8')) for p in (wse, os.path.join(out, 'install'))]
    expect('install 목록 합치기(WSE와 준비 폴더)', code == 0 and both == [{'f3': 'x', 'f5': '기존'}] * 2)
    made, back = os.path.join(out, 'pctfshared3.json'), os.path.join(tmp, 'back.json')
    code, text = cli('extract', made, back)
    ex2 = json.load(open(back, encoding='utf-8'))
    ex2['tier_rules'], ex2['tier_order'] = SPEC['tier_rules'], SPEC['tier_order']
    d3, _ = T.compile_spec(ex2, m)
    expect('extract -> 재컴파일 = 쓴 파일', code == 0 and {k: str(v) for k, v in d3.items()} == {k: str(v) for k, v in T.load_shared(made).items()})

    # PCTF2-C17: 폴더 없는 출력 이름은 지금 폴더에 쓴다
    out, wse = fresh()
    os.chdir(tmp)
    code, text = cli('compile', spec_file('x', 3), 'c17.json')
    os.chdir(keep_cwd)
    expect('compile 폴더 없는 출력 이름', code == 0 and os.path.exists(os.path.join(tmp, 'c17.json')))

    # PCTF2-C10: 검사를 통과한 명세만 파일이 된다. compile의 자리는 0~29
    def bad_edit(s):
        s['trees'][0]['nodes'][1]['equip']['머리'] = 'itm_nasal_helmet'

    out, wse = fresh()
    code, text = cli('compile', spec_file('bad', 7, edit=bad_edit))
    expect('compile 정책 위반: 파일을 남기지 않음', code == 1 and not os.path.exists(os.path.join(out, 'pctfshared7.json')))
    for slot in (30, -1):
        out, wse = fresh()
        code, text = cli('compile', spec_file('x', slot))
        expect(f'compile 자리 {slot}: 거부', code == 1 and not os.path.exists(out))
    out, wse = fresh()
    code, text = cli('compile', spec_file('x', 0))
    expect('compile 자리 0: 받음', code == 0 and os.path.exists(os.path.join(out, 'pctfshared.json')))
    out, wse = fresh()
    code, text = cli('compile', spec_file('x', 3))
    dd, _ = T.compile_spec(json.load(open(spec_file('x', 3), encoding='utf-8')), m)
    expect('compile 쓴 파일 = 검사한 값', {k: str(v) for k, v in T.load_shared(os.path.join(out, 'pctfshared3.json')).items()}
           == {k: str(v) for k, v in dd.items()})

    # PCTF2-C16: check는 게임 규칙·장비 정책 오류가 있으면 종료 코드 1
    out, wse = fresh()
    cli('compile', spec_file('x', 3))
    good = os.path.join(out, 'pctfshared3.json')
    dd = {k: v for k, v in T.load_shared(good).items() if k != 'magic'}
    T.write_shared(dd, os.path.join(tmp, 'nomagic.json'))
    expect('check 게임 규칙 오류: 코드 1', cli('check', os.path.join(tmp, 'nomagic.json'))[0] == 1)
    bp = spec_file('bad', 7, edit=bad_edit)
    T.write_shared(T.compile_spec(json.load(open(bp, encoding='utf-8')), m)[0], os.path.join(tmp, 'badpol.json'))
    expect('check 장비 정책 오류: 코드 1', cli('check', os.path.join(tmp, 'badpol.json'), bp)[0] == 1)
    expect('check 멀쩡한 파일: 코드 0', cli('check', good, spec_file('x', 3))[0] == 0)

    # PCTF2-C11: WSE 폴더·목록 파일이 없거나 남의 자리를 덮을 때 알린다. --wse <폴더>
    out, wse = fresh()
    shutil.rmtree(wse)
    code, text = cli('install', spec_file('x', 3))
    expect('install WSE 폴더 없음: 쓰지 않고 멈춤', code == 1 and 'WSE 폴더가 없다' in text and not os.path.exists(wse)
           and not os.path.exists(os.path.join(out, 'install')))
    out, wse = fresh()
    code, text = cli('install', spec_file('x', 3))
    expect('install 목록 없음: 알리고 새로 만듦', code == 0 and '목록 파일이 없어 새로 만든다' in text
           and os.path.exists(os.path.join(wse, 'pctfindex.json')))
    out, wse = fresh({'f3': '옛 이름'})
    code, text = cli('install', spec_file('x', 3))
    expect('install 목록 이름 바뀜: 알림', code == 0 and "'옛 이름' -> 'x'" in text)
    out, wse = fresh({'f5': '기존'})
    open(os.path.join(wse, 'pctfshared3.json'), 'w').write('{}')
    code, text = cli('install', spec_file('x', 3))
    expect('install 목록에 없는 파일: 알림', code == 0 and '목록에 없는 파일이 있다(덮어씀)' in text)
    out, wse = fresh()
    other = os.path.join(tmp, 'wse_arg')
    os.makedirs(other)
    code1, _ = cli('install', '--wse', other, spec_file('x', 3))
    code2, _ = cli('install', spec_file('y', 5), '--wse', other)
    expect('install --wse: 준 폴더에 씀(앞뒤 어디에 두든)', code1 == 0 and code2 == 0
           and os.path.exists(os.path.join(other, 'pctfshared3.json')) and os.path.exists(os.path.join(other, 'pctfshared5.json'))
           and not os.path.exists(os.path.join(wse, 'pctfshared3.json')))

    # PCTF2-C18: 이름이 겹치는 폴더는 교체 전에 검출한다.
    out, wse = fresh()
    os.makedirs(os.path.join(wse, 'pctfshared4.json'))
    code, text = cli('install', spec_file('x', 3), spec_file('y', 4))
    stage = os.path.join(out, 'install')
    expect('install 대상 폴더 충돌: 쓰기 전 거절', code == 1 and 'WSE 폴더 쓰기 실패' in text
           and sorted(os.listdir(stage)) == ['pctfindex.json', 'pctfshared3.json', 'pctfshared4.json']
           and not os.path.exists(os.path.join(wse, 'pctfshared3.json'))
           and not os.path.exists(os.path.join(wse, 'pctfindex.json')))

    for blocked in ('pctfshared3.json', 'pctfshared4.json', 'pctfindex.json', None):
        out, wse = fresh({'f3': '옛 이름', 'f5': '유지'})
        root = Path(wse)
        (root / 'pctfshared3.json').write_bytes(b'{"version":"5"}\r\n')
        (root / 'pctfshared5.json').write_bytes(b'{}')
        original = {p.name: p.read_bytes() for p in root.iterdir()}
        replace = os.replace
        writes = []

        def simulate(src, dst):
            writes.append(dst.name)
            if dst.name == blocked:
                raise PermissionError('교체 실패 주입')
            replace(src, dst)

        with patch.object(T.os, 'replace', simulate):
            code, text = cli('install', spec_file('x', 3), spec_file('y', 4))
        actual = {p.name: p.read_bytes() for p in root.iterdir()}
        saved, = Path(out).glob('before-*')
        expect(f'install 백업 {blocked}', all((saved / k).read_bytes() == original[k] for k in
               ('pctfindex.json', 'pctfshared3.json'))
               and json.loads((saved / 'new-files.json').read_bytes()) == ['pctfshared4.json'])
        if blocked:
            expect(f'install 중단 후 원복 {blocked}', code == 1 and '복구 완료' in text
                   and blocked in writes and actual == original)
        else:
            expect('install 마지막에 목록 반영', code == 0 and writes == [
                   'pctfshared3.json', 'pctfshared4.json', 'pctfindex.json']
                   and json.loads(actual['pctfindex.json']) == {'f3': 'x', 'f4': 'y', 'f5': '유지'}
                   and actual['pctfshared5.json'] == original['pctfshared5.json'])

    # PCTF2-X01: 준비 폴더에는 이번에 준비한 파일만 있다
    out, wse = fresh()
    st = os.path.join(out, 'install')
    os.makedirs(st)
    open(os.path.join(st, 'pctfshared4.json'), 'w').write('{}')
    code, text = cli('install', spec_file('x', 10))
    expect('install 준비 폴더에는 이번 파일만', code == 0 and set(os.listdir(st)) == {'pctfshared10.json', 'pctfindex.json'}
           and '지운 준비 파일: pctfshared4.json' in text and '준비한 파일: pctfshared10.json, pctfindex.json' in text)

    # PCTF2-D04: 셸이 풀지 않은 별표는 도구가 푼다
    gl = os.path.join(tmp, 'glob')
    os.makedirs(gl)
    shutil.copy(spec_file('x', 3), os.path.join(gl, 'a.json'))
    shutil.copy(spec_file('y', 5), os.path.join(gl, 'b.json'))
    out, wse = fresh()
    code, text = cli('install', os.path.join(gl, '*.json'))
    stage = os.path.join(out, 'install')
    expect('install 별표: 명세 둘을 넣음', code == 0 and os.path.isdir(stage)
           and {'pctfshared3.json', 'pctfshared5.json'} <= set(os.listdir(stage)))
    out, wse = fresh()
    code, text = cli('install', os.path.join(gl, '*.none'))
    expect('install 별표: 맞는 파일 없음', code == 1 and '맞는 파일 없음' in text)
finally:
    T.OUT_DIR, T.WSE_DIR = keep_dirs
    os.chdir(keep_cwd)
    shutil.rmtree(tmp, ignore_errors=True)

print('실패', len(fails)) if fails else print('모두 통과')
sys.exit(1 if fails else 0)
