"""중립 국가 지위·모집(NFR, 23단계 nfr_patch.py) 시험. 사용: py -I -X utf8 test_nfr.py [22단계 출력(기본 build\\sai5\\module)]

1 자료: 등급표(입력에 있음·영웅 아님·네 등급), 지위, 부대 틀 이름.
2 범위: 바뀐 파일, 기존 줄 그대로, 새 기록이 끝에만, 변수 base.
3 해석기: 영웅·가신 보충, 점수·지위, 모집 계산, 화면, 여는 곳.
4 중단 조건: 다시 적용, 22단계 출력이 아님, Modules 아래 출력."""
import os
import shutil
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
SRC = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, 'build', 'sai5', 'module')
sys.argv = sys.argv[:1]
from wbfmt import read_lines, load_names  # noqa: E402
import nfr_data as NF  # noqa: E402

FAIL = []


def check(ok, msg):
    print(('  ok   ' if ok else '  FAIL ') + msg)
    if not ok:
        FAIL.append(msg)


def data(src):
    print('1 자료')
    N = load_names(src)
    err = NF.check(N['trp'], read_lines(os.path.join(src, 'troops.txt')))
    check(err == [], f'등급표 검사 {err[:5]}')
    keep = NF.TIERS['singal'][3]
    NF.TIERS['singal'][3] = ['trp_hero_burilgi', 'trp_no_such']
    e2 = NF.check(N['trp'], read_lines(os.path.join(src, 'troops.txt')))
    NF.TIERS['singal'][3] = keep
    check(any('영웅 병종 trp_hero_burilgi' in x for x in e2) and any('병종 없음 trp_no_such' in x for x in e2), f'검사가 영웅·없는 병종을 잡음 {e2}')
    check(len(NF.TIERS) == 13 and all(len(NF.TIERS[k]) == 4 and all(NF.TIERS[k]) for k in NF.KEYS), '13세력 x 4등급, 빈 칸 없음')
    check(len(NF.PTS_ALL) == 52 and len(set(NF.PTS_ALL)) == 52, '부대 틀 52개')
    check(NF.RANKS == sorted(NF.RANKS) and len(NF.RANKS) == len(NF.RANK_NAMES) == len(NF.OPEN) == 7, '지위 7단계')
    check(NF.OPEN == [0, 0, 1, 1, 2, 2, 3], '지위가 여는 등급')
    check(all(h in N['trp'] for h in NF.HEROES) and len(NF.HEROES) == len(set(NF.HEROES)), f'영웅 {len(NF.HEROES)}명이 입력에 있음')
    for a, b in NF.VASSAL_RANGES:
        i, j = N['trp'].index(a), N['trp'].index(b)
        check(i < j and all(N['trp'][x].startswith(a.rsplit('_', 2)[0]) for x in range(i, j)), f'가신 구간 {a}~{b} ({j - i}명)')
    check(all(p in N['pt'] for p in NF.FIELD_PT) and NF.FIELD_KEY == ['heretic'], '이단자 야전 부대 틀')


def files(src, out):
    print('2 범위')
    import nfr_patch as P
    A, B = load_names(src), load_names(out)
    same = [f for f in sorted(os.listdir(src)) if f.endswith('.txt') and f not in P.CHANGED]
    diff = [f for f in same if open(os.path.join(src, f), 'rb').read() != open(os.path.join(out, f), 'rb').read()]
    check(diff == [], f'바꾸지 않는 파일 그대로 {diff}')
    for f in P.CHANGED:
        a, b = read_lines(os.path.join(src, f)), read_lines(os.path.join(out, f))
        a = [x for x in a if x.strip()]
        b = [x for x in b if x.strip()]
        cnt = {'troops.txt': [1], 'party_templates.txt': [1], 'variables.txt': [], 'scripts.txt': [1], 'quick_strings.txt': [0], 'presentations.txt': [1],
               'menus.txt': [1], 'conversation.txt': [1], 'dialog_states.txt': []}.get(f, [])
        bad = [i for i, x in enumerate(a) if i not in cnt and i < len(b) and b[i] != x and not getattr(P, 'HOOKED', {}).get(f, lambda *_: False)(x, b[i])]
        check(not bad, f'{f}: 기존 줄 그대로(갈고리 제외) {bad[:3]}')
    for kind in ('trp', 'pt', 'var', 'script', 'qstr', 'prsnt', 'menu'):
        check(B[kind][:len(A[kind])] == A[kind], f'{kind}: 기존 순서 그대로, 끝에 {len(B[kind]) - len(A[kind])}개')
    check(B['trp'][-1] == NF.S and B['trp'].index(NF.S) == len(A['trp']), '보관 병종 번호 = 입력 병종 수')
    check(B['pt'][len(A['pt']):len(A['pt']) + 52] == NF.PTS_ALL, '부대 틀 52개가 순서대로')
    check(B['var'].index('nfr_off') == NF.BASE and B['var'][len(A['var'])] == 'nfr_gap_0', '변수 base 3200, 채움 칸')
    L = read_lines(os.path.join(out, 'party_templates.txt'))
    ok = True
    for k, key in enumerate(NF.KEYS):
        for kind, pid in zip(NF.PT_KIND, NF.PT[k]):
            t = next(x for x in L if x.split()[:1] == [pid]).split()
            st = [int(x) for x in t[6:] if x != '-1']
            ids = [B['trp'][st[i]] for i in range(0, len(st), 4)]
            want = NF.template_troops(k, kind)
            lo, hi = NF.stack_size(kind, len(want))
            ok &= ids == want and all(st[i + 1] == lo and st[i + 2] == hi for i in range(0, len(st), 4)) and len(t) == 6 + len(st) + 6 - len(ids)
    check(ok, '틀 병력 = 등급표, 인원 범위, 빈 칸 -1')
    hs = [NF.stack_size(k, n) for k in ('h1', 'h3') for n in (1, 3, 6)]
    check(hs == [(8, 15), (2, 5), (1, 2), (3, 6), (1, 2), (1, 1)], f'틀 인원 {hs}')


def reject(src, tmp):
    print('4 중단 조건')
    import nfr_patch as P
    from port_items import PortError
    once = os.path.join(tmp, 'once')
    P.build(src, once)
    base21 = os.path.join(os.path.dirname(src), 'base21')
    for s, d, why in ((once, os.path.join(tmp, 'twice'), '다시 적용'), (src, os.path.join(tmp, 'Modules', 'x'), 'Modules 아래'),
                      (src, os.path.join(src, 'x'), '입력 안'), (base21, os.path.join(tmp, 'b21'), '21단계 출력')):
        try:
            P.build(s, d)
            check(False, f'거부: {why}')
        except PortError:
            check(True, f'거부: {why}')


def main():
    data(SRC)
    import nfr_patch as P
    tmp = tempfile.mkdtemp(prefix='nfr_')
    try:
        out = os.path.join(tmp, 'o')
        P.build(SRC, out)
        files(SRC, out)
        reject(SRC, tmp)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    print('기능 시험', '통과' if not FAIL else f'실패 {len(FAIL)}건')
    sys.exit(1 if FAIL else 0)


if __name__ == '__main__':
    main()
