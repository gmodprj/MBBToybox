"""latefix.py 시험(최종 검수 LFX-C02, 2026-12-04).

1. 14단계 직전 모듈(12단계 출력 txt)에 돌리면 FIX-3·FIX-4가 적용되고 표식 pf_var_layout_v2가 1774번에 붙는다. 다시 돌려도 결과가 같다.
2. 앞 단계가 변수를 하나 더 넣은 입력(표식이 1775번으로 밀림)에서는 멈춘다. 이미 표식이 붙은 모듈도 번호가 다르면 멈춘다.
3. 이전 코드가 값을 옮긴 목적지를 비우지 않는다(수정 지시서 5 LFX-C01): 기준선을 넓혀 목적지가 범위 안에 든 가짜 입력으로 확인한다.
4. FIX-4가 중간에 멈추면 어느 파일도 바뀌지 않고, 두 파일 중 하나만 바뀐 폴더를 다시 돌리면 까닭을 적고 멈춘다(2차 BLD-C10).

실행: py -I -X utf8 tools/wbmerge/test_latefix.py <12단계 뒤 모듈 폴더(체인 출력의 base12)>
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
from wbfmt import parse_block, read_lines, write_lines  # noqa: E402

ARGS = [a for a in sys.argv[1:] if not a.startswith('--')]
SRC = ARGS[0] if ARGS else None
if SRC is None:
    raise SystemExit('사용: py -I -X utf8 tools/wbmerge/test_latefix.py <체인 출력의 base12>')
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


def mig_of(d):
    """wse_savegame_loaded 맨 앞 이전 블록(try_begin, eq 표식 0, …, assign 표식 1, end_try)의 (이동 [(목적지, 출발)], 비운 번호 목록)."""
    L = read_lines(os.path.join(d, 'scripts.txt')); k = next(i for i, x in enumerate(L) if x.split() == ['wse_savegame_loaded', '-1']) + 1
    ops, _ = parse_block(L[k].split(), 0); M = (1 << 56) - 1
    isvar = lambda a: a > 0 and a >> 56 == LF.VAR_TAG  # noqa: E731
    end = next(i for i, o in enumerate(ops) if pi.op_name(o[0]) == 'end_try')
    if pi.op_name(ops[0][0]) != 'try_begin' or pi.op_name(ops[1][0]) != 'eq' or ops[1][1][1] != 0:
        raise SystemExit('이전 블록의 시작이 예상과 다르다')
    blk = ops[2:end - 1]
    return [(o[1][0] & M, o[1][1] & M) for o in blk if isvar(o[1][1])], [o[1][0] & M for o in blk if o[1][1] == 0]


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

        print('3. 이동 목적지를 비우지 않는다(LFX-C01)')
        base = [x.strip() for x in read_lines(LF.BASELINE) if x.strip()]; nb = len(base)
        mv, cl = mig_of(a); dest = {j for j, _ in mv}
        check(mv and cl and not dest & set(cl), '지금 입력: 이동 목적지를 비움')
        check(all(j >= nb for j in dest), f'지금 입력: 목적지가 기준선 범위 안에 든다(겹침 0건이 아님) {sorted(j for j in dest if j < nb)[:5]}')
        # 기준선을 가장 먼 목적지까지 넓힌다(채움 이름이라 이동·누락 검사에는 걸리지 않고, 그 자리는 모두 '이름이 바뀐 자리'가 된다)
        top = max(dest) + 1; fake = os.path.join(tmp, 'baseline_wide.txt')
        write_lines(fake, base + [f'ptw_pad_lfx_{i}' for i in range(nb, top)] + [''])
        real_baseline = LF.BASELINE; LF.BASELINE = fake
        try:
            e = copy(os.path.join(tmp, 'e')); err, out = run(e)
        finally:
            LF.BASELINE = real_baseline
        check(err is None and 'FIX-4 적용' in out, f'넓힌 기준선에서 멈춤 {err}')
        if err is None:
            mv2, cl2 = mig_of(e)
            check(mv2 == mv, '넓힌 기준선에서 이동 목록이 달라짐')
            check(not dest & set(cl2), f'넓힌 기준선: 옮긴 목적지를 비운다 {sorted(dest & set(cl2))[:5]}')
            check(set(cl2) == set(cl) | (set(range(nb, top)) - dest), '넓힌 기준선: 목적지 밖의 바뀐 자리는 그대로 비워야 한다')

        print('4. 중간에 멈춘 FIX-4(2차 BLD-C10)')
        vt, st = (lambda d: os.path.join(d, 'variables.txt')), (lambda d: os.path.join(d, 'scripts.txt'))
        raw = lambda p: open(p, 'rb').read()  # noqa: E731
        # (가) 계산이 멈추면 두 파일이 그대로다. FIX-3도 scripts.txt를 고치므로 FIX-3까지 끝낸 상태를 기준으로 본다
        f = copy(os.path.join(tmp, 'f')); LF.fix_head_prop(f, []); LF.fix_decap_script(f, []); v0, s0 = raw(vt(f)), raw(st(f))
        orig = LF._script_ops

        def broken(L, name):      # 마지막 계산(game_start)에서 멈춘다: 그 앞에 쓴 파일이 있으면 드러난다
            if name == 'game_start':
                raise SystemExit('시험: 계산 중 멈춤')
            return orig(L, name)
        LF._script_ops = broken
        try:
            err, out = run(f)
        finally:
            LF._script_ops = orig
        check(err is not None and raw(vt(f)) == v0 and raw(st(f)) == s0, f'(가) 계산이 멈췄는데 파일이 바뀜: variables {raw(vt(f)) != v0}, scripts {raw(st(f)) != s0} ({err})')
        # (나) 표식만 있고 이전 블록이 없는 폴더
        g = copy(os.path.join(tmp, 'g')); s0 = raw(st(g)); run(g); open(st(g), 'wb').write(s0); err, out = run(g)
        check(err is not None and '표식은 있는데' in err, f'(나) 표식만 있는 폴더에서 멈추지 않음({err}) {out.strip()[-60:]}')
        # (다) 이전 블록만 있고 표식이 없는 폴더
        h = copy(os.path.join(tmp, 'h')); v0 = raw(vt(h)); run(h); open(vt(h), 'wb').write(v0); s1 = raw(st(h)); err, out = run(h)
        check(err is not None and '이전 블록이 있는데' in err and raw(st(h)) == s1, f'(다) 블록만 있는 폴더에서 멈추지 않거나 scripts.txt를 또 고침({err})')
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    print('결과:', '통과' if not fails else f'실패 {len(fails)}건')
    sys.exit(1 if fails else 0)


if __name__ == '__main__':
    main()
