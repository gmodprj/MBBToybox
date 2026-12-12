"""tree_cfg.py 시험: 예시 명세 컴파일·검사, 장비 정책 위반 검출, 그래프 오류 검출, 추출 → 재컴파일 동일성.

실행: py -I -X utf8 tools/pctf/test_tree_cfg.py <모듈 폴더(체인 출력의 module)>
"""
import copy
import json
import os
import sys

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
m = T.Module(sys.argv[1])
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


errs, pol, d = run(SPEC)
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

print('실패', len(fails)) if fails else print('모두 통과')
sys.exit(1 if fails else 0)
