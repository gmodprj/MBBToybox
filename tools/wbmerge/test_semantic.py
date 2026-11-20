"""의미 보존 테스트: 병합 결과(M)에서 '한쪽 입력에서만 바뀐' 레코드가 그 입력과 같은 의미(이름 기준)인지.

사용: py -I -X utf8 test_semantic.py <B> <I> <U> <M>
- 스크립트·대화 레코드를 각 모듈 자신의 이름표로 해석해 비교(태그·무태그 ID, 화자, 대화 상태 포함).
- U만 바꾼 레코드는 M == U, I만 바꾼 레코드는 M == I, 아무도 안 바꾼 레코드는 M == B 이어야 한다.
- 제외 규칙(EXCLUDE)·충돌 결정으로 의도적으로 달라진 레코드는 merge_log.json의 기록과 함께 따로 표시한다.
"""
import json
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from symdecode import Decoder

B, I, U, M = (Decoder(p) for p in sys.argv[1:5])
log = json.load(open(os.path.join(sys.argv[4], 'merge_log.json'), encoding='utf-8')) if os.path.exists(os.path.join(sys.argv[4], 'merge_log.json')) else {}
noted = ' '.join(str(x) for x in log.get('conflicts', []) + log.get('dropped_dupe', []))
total_fail = 0
for kind in ('scripts', 'conversation'):
    rb, ri, ru, rm = (getattr(x, kind)() for x in (B, I, U, M))
    stat = {'U만': [0, 0], 'I만': [0, 0], '변경없음': [0, 0]}; fails = []
    for k in rm:
        b, i, u, m = rb.get(k), ri.get(k), ru.get(k), rm[k]
        if b is None:
            continue
        if u != b and i == b:
            grp, exp = 'U만', u
        elif i != b and u == b:
            grp, exp = 'I만', i
        elif i == b and u == b:
            grp, exp = '변경없음', b
        else:
            continue
        ok = m == exp; stat[grp][0] += 1; stat[grp][1] += ok
        if not ok:
            fails.append((grp, k, k.split('#')[0] in noted))
    unexplained = [f for f in fails if not f[2]]
    total_fail += len(unexplained)
    print(f'[{kind}] ' + ', '.join(f'{g} {c}개 중 일치 {o}' for g, (c, o) in stat.items())
          + f' | 불일치 {len(fails)} (로그에 사유 있음 {len(fails) - len(unexplained)}, 사유 없음 {len(unexplained)})')
    for g, k, _ in unexplained[:15]:
        print(f'   사유 없는 불일치: [{g}] {k}')
print('의미 보존 테스트', '통과' if total_fail == 0 else f'실패 ({total_fail})')
sys.exit(0 if total_fail == 0 else 1)
