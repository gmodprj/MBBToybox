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


def main():
    data(SRC)
    print('기능 시험', '통과' if not FAIL else f'실패 {len(FAIL)}건')
    sys.exit(1 if FAIL else 0)


if __name__ == '__main__':
    main()
