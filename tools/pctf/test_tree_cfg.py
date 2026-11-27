"""tree_cfg.py 시험: 예시 명세 컴파일·검사, 장비 정책 위반 검출, 그래프 오류 검출, 추출 → 재컴파일 동일성.

실행: py -I -X utf8 tools/pctf/test_tree_cfg.py   (설치 모듈을 읽는다)
"""
import copy
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import tree_cfg as T  # noqa: E402

SPEC = json.load(open(os.path.join(HERE, 'trees', 'pctf_tree.json'), encoding='utf-8'))
m = T.Module()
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

ex = T.extract(d, m, 3, 'x')
ex['tier_rules'], ex['tier_order'] = SPEC['tier_rules'], SPEC['tier_order']
d2, _ = T.compile_spec(ex, m)
same = {k: str(v) for k, v in d.items()} == {k: str(v) for k, v in d2.items()}
expect('추출 → 재컴파일 동일', same)

print('실패', len(fails)) if fails else print('모두 통과')
sys.exit(1 if fails else 0)
