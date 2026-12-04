"""latefix.py 시험(최종 검수 LFX-C02, 2026-12-04).

1. 14단계 직전 모듈(12단계 출력 txt)에 돌리면 FIX-3·FIX-4가 적용되고 표식 pf_var_layout_v2가 1774번에 붙는다. 다시 돌려도 결과가 같다.
2. 앞 단계가 변수를 하나 더 넣은 입력(표식이 1775번으로 밀림)에서는 멈춘다. 이미 표식이 붙은 모듈도 번호가 다르면 멈춘다.

실행: py -I -X utf8 tools/wbmerge/test_latefix.py [<12단계 출력 폴더>] (기본 build/ps3/12_uis)
"""
import contextlib
import io
import os
import shutil
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import latefix as LF  # noqa: E402
import port_items as pi  # noqa: E402
from wbfmt import read_lines, write_lines  # noqa: E402

ARGS = [a for a in sys.argv[1:] if not a.startswith('--')]
SRC = ARGS[0] if ARGS else os.path.join(HERE, '..', '..', 'build', 'ps3', '12_uis')
if not os.path.exists(os.path.join(SRC, 'variables.txt')):
    raise SystemExit(f'입력 없음: {SRC}')
fails = []


def check(ok, msg):
    if not ok:
        fails.append(msg); print('  실패:', msg)


def copy(dst):
    os.makedirs(dst)
    for f in os.listdir(SRC):
        if f.endswith('.txt'):
            shutil.copyfile(os.path.join(SRC, f), os.path.join(dst, f))
    return dst


def run(d):
    """latefix를 돌려 (멈춘 까닭 또는 None, 출력)을 돌려준다."""
    buf = io.StringIO()
    try:
        with contextlib.redirect_stdout(buf):
            LF.main(d)
    except SystemExit as e:
        return str(e), buf.getvalue()
    return None, buf.getvalue()


def names(d):
    return [x.strip() for x in read_lines(os.path.join(d, 'variables.txt')) if x.strip()]


def add_var(d, name, at=None):
    L = read_lines(os.path.join(d, 'variables.txt')); body, tail = pi.split_tail(L)
    body.insert(len(body) if at is None else at, name)
    write_lines(os.path.join(d, 'variables.txt'), body + [''] * tail)


def main():
    tmp = tempfile.mkdtemp(prefix='lfx_test_')
    try:
        print('1. 정상 입력')
        a = copy(os.path.join(tmp, 'a')); err, out = run(a); N = names(a)
        check(err is None and 'FIX-4 적용' in out, f'정상 입력에서 멈춤 {err}')
        check(getattr(LF, 'MARKER_INDEX', None) == 1774 and LF.MARKER in N and N.index(LF.MARKER) == 1774 == len(N) - 1, f'표식 번호 {N.index(LF.MARKER) if LF.MARKER in N else None}')
        before = {f: open(os.path.join(a, f), 'rb').read() for f in os.listdir(a)}
        err, out = run(a)
        check(err is None and 'FIX-4 이미 적용됨' in out and all(open(os.path.join(a, f), 'rb').read() == v for f, v in before.items()), '두 번째 실행이 결과를 바꿈')

        print('2. 표식 번호가 밀리는 입력')
        for label, at in (('끝에 변수 하나', None), ('앞쪽에 변수 하나', 5)):
            b = copy(os.path.join(tmp, 'b' + label[0])); add_var(b, 'lfx_test_extra', at); v0 = open(os.path.join(b, 'variables.txt'), 'rb').read()
            s0 = open(os.path.join(b, 'scripts.txt'), 'rb').read()
            err, out = run(b)
            check(err is not None and '1774' in err and LF.MARKER in err, f'{label}: 멈추지 않음({err})')
            check(open(os.path.join(b, 'variables.txt'), 'rb').read() == v0 and LF.MARKER not in names(b), f'{label}: 멈췄는데 표식을 붙임')
            check(b'wse_savegame_loaded' in s0 and open(os.path.join(b, 'scripts.txt'), 'rb').read().count(b'\n') == s0.count(b'\n'), f'{label}: scripts.txt 줄 수가 바뀜')
        # 이미 표식이 붙은 모듈인데 번호가 다른 경우(표식 앞에 변수가 끼어든 설치본)
        c = copy(os.path.join(tmp, 'c')); run(c); add_var(c, 'lfx_test_extra', 5)
        err, out = run(c)
        check(err is not None and '1774' in err, f'표식이 밀린 적용본에서 멈추지 않음({err})')
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    print('결과:', '통과' if not fails else f'실패 {len(fails)}건')
    sys.exit(1 if fails else 0)


if __name__ == '__main__':
    main()
