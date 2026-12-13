"""latefix.py 시험(최종 검수 LFX-C02, 2026-12-04).

1. 14단계 직전 모듈(12단계 출력 txt)에 돌리면 FIX-3·FIX-4가 적용되고 표식 pf_var_layout_v2가 1774번에 붙는다. 다시 돌려도 결과가 같다.
2. 앞 단계가 변수를 하나 더 넣은 입력(표식이 1775번으로 밀림)에서는 멈춘다. 이미 표식이 붙은 모듈도 번호가 다르면 멈춘다.
3. 이전 코드가 값을 옮긴 목적지를 비우지 않는다(수정 지시서 5 LFX-C01): 기준선을 넓혀 목적지가 범위 안에 든 가짜 입력으로 확인한다.
4. FIX-4가 중간에 멈추면 어느 파일도 바뀌지 않고, 두 파일 중 하나만 바뀐 폴더를 다시 돌리면 까닭을 적고 멈춘다(2차 BLD-C10).
5. FIX-5·FIX-6(2차 최종 검수 지시서 7 묶음 A): 번역 csv의 큰따옴표로 시작하는 값·키 이름·인물 이름·전투 결과 줄과 strings.txt의 공세 알림을 고치고, 고칠 줄 말고는 그대로이며, 다시 돌려도 같고, 자리를 못 찾으면 아무것도 쓰지 않고 멈춘다.

실행: py -I -X utf8 tools/wbmerge/test_latefix.py <12단계 뒤 모듈 폴더(체인 출력의 base12)>
"""
import contextlib
import io
import os
import re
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
    en = os.path.join(SRC, 'languages', 'en')
    for lang in ('en', 'ko'):      # 13단계와 같게: en의 csv를 ko로 복사
        to = os.path.join(dst, 'languages', lang); os.makedirs(to)
        for f in os.listdir(en):
            if f.endswith('.csv'):
                shutil.copyfile(os.path.join(en, f), os.path.join(to, f))
    return dst


def tree(d):
    """폴더 아래 모든 파일의 {상대 경로: 내용}."""
    return {os.path.relpath(os.path.join(r, f), d).replace(os.sep, '/'): open(os.path.join(r, f), 'rb').read() for r, _, fs in os.walk(d) for f in fs}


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


QUOTED = ('troops', 'quick_strings', 'game_menus', 'game_strings', 'dialogs')      # 값이 큰따옴표로 시작하는 줄을 고치는 파일
RESULT_KEY, RESULT = 'qstr_{s0}^{s1}:_{re_player', '{s0}^{s1}(본대): {reg3} ({s2})'
INTRO = {'qstr_I_am_{s4}_the_ruler_': '내 이름은 {s4}. {s6}의 통치자', 'qstr_I_am_{s4}_a_vassal_o': '내 이름은 {s4}. {s6}의 봉신',
         'qstr_{s9}{reg5?_and_the_l': '{s9}{reg5?이자 {s8}의 영주:}이다.'}      # 영주의 첫 인사(Z2)
OFFENSIVE = 'str_s5_begins_offensive'


def rows(data):
    """csv 바이트를 [(키, 값)]으로. 구분은 첫 |, 줄 끝은 LF."""
    return [tuple(x.split('|', 1)) if '|' in x else (x, None) for x in data.decode('utf-8-sig').split('\n')]


def translations(tmp, a):
    print('5. 번역과 문자열(FIX-5·FIX-6)')
    src = tree(copy(os.path.join(tmp, 't0'))); got = tree(a)
    csvs = sorted(f for f in src if f.endswith('.csv')); key = lambda n, lang='en': f'languages/{lang}/{n}.csv'  # noqa: E731
    val = lambda n, k: dict(rows(got[key(n)])).get(k)  # noqa: E731
    # 고칠 줄: 시험이 입력에서 따로 센다(생성기의 규칙을 가져다 쓰지 않는다)
    want = {}
    for n in sorted({os.path.basename(f)[:-4] for f in csvs}):
        want[n] = {i for i, (k, v) in enumerate(rows(src[key(n)])) if v is not None and n != 'uimain' and (
            n in QUOTED and v.startswith('"') or n == 'game_strings' and re.search('<[A-Za-z]+>', v) or '유자스' in v or n == 'quick_strings' and (k == RESULT_KEY or k in INTRO))}
    num = {n: sum(1 for _, v in rows(src[key(n)]) if v and v.startswith('"')) for n in QUOTED}
    print('   입력의 큰따옴표 줄', num, '합', sum(num.values()), '/ 고칠 줄', {n: len(w) for n, w in want.items() if w})
    check(all(num.values()), f'입력에 큰따옴표로 시작하는 줄이 없는 파일이 있다 {num}')
    for lang in ('en', 'ko'):
        for n in QUOTED:
            left = [k for k, v in rows(got[key(n, lang)]) if v and v.startswith('"')]
            check(not left, f'{lang}/{n}.csv: 큰따옴표로 시작하는 값 {len(left)}줄 {left[:2]}')
        tags = [k for k, v in rows(got[key('game_strings', lang)]) if v and re.search('<[A-Za-z]+>', v)]
        check(not tags, f'{lang}/game_strings.csv: 꾸밈 표시로 먹히는 키 이름 {len(tags)}줄 {tags[:2]}')
        yu = [f for f in csvs if f.startswith(f'languages/{lang}/') and '유자스' in got[f].decode('utf-8')]
        check(not yu, f'{lang}: 유자스가 남은 파일 {yu}')
        check(dict(rows(got[key('quick_strings', lang)])).get(RESULT_KEY) == RESULT, f'{lang}: 전투 결과 줄이 예상과 다르다')
        q = dict(rows(got[key('quick_strings', lang)]))
        check({k: q.get(k) for k in INTRO} == INTRO, f'{lang}: 영주의 첫 인사 {[q.get(k) for k in INTRO]}')
    # 값의 모양: 따옴표 안의 따옴표를 쓴 한 줄만 큰따옴표를 남기고, 나머지는 첫 쌍이 작은따옴표다
    for n in QUOTED:
        bad = []
        for i in sorted(want[n]):
            k, old = rows(src[key(n)])[i]; new = rows(got[key(n)])[i][1]
            if not old.startswith('"'):
                continue
            if k == 'str_bookseller_3_rumor_9':
                check(new == old[1:-1].replace('""', '"') and '""' not in new, f'{k}: 안쪽 따옴표를 풀지 않았다')
            else:
                j = old.index('"', 1); bad += [k] if new != "'" + old[1:j] + "'" + old[j + 1:] else []
        check(not bad, f'{n}.csv: 첫 따옴표 쌍이 작은따옴표가 아닌 줄 {len(bad)}개 {[k[:40] for k in bad[:2]]}')
    check(val('troops', 'trp_hero_wolfbode') == "'울프보드' 살해자 울프보드", f"울프보드 이름 {val('troops', 'trp_hero_wolfbode')}")
    check(val('troops', 'trp_hero_syla') == '실라 우자스', f"실라 이름 {val('troops', 'trp_hero_syla')}")
    won = [(k, v) for k, v in rows(got[key('game_strings')]) if k.startswith('str_msg_battle_won')]
    check(len(won) == 10 and all('Tab 키를 누르면' in v for _, v in won), f'승리 알림의 키 이름 {[k for k, v in won if "Tab 키를 누르면" not in v]}')
    check('Tab 키를 눌러' in val('game_strings', 'str_tutorial_failed'), '튜토리얼 실패 글의 키 이름')
    intro = val('game_strings', 'str_tutorial_training_ground_intro_message')
    check(all(x in intro for x in ('W, A, S, D 키로', ' F 키를', ' F 키는', ' Tab 키를')) and '키 키' not in intro, '훈련장 안내의 키 이름')
    # 고칠 줄 말고는 그대로
    check(sorted(got) == sorted(src), '파일이 늘거나 줄었다')
    for f in csvs:
        n = os.path.basename(f)[:-4]; A, B = rows(src[f]), rows(got[f])
        check(src[f].startswith(b'\xef\xbb\xbf') == got[f].startswith(b'\xef\xbb\xbf') and src[f].count(b'\r') == got[f].count(b'\r') and len(A) == len(B), f'{f}: BOM·줄 끝·줄 수가 바뀜')
        check([k for k, _ in A] == [k for k, _ in B], f'{f}: 키가 바뀜')
        diff = {i for i, (x, y) in enumerate(zip(A, B)) if x != y}
        check(diff == want[n], f'{f}: 바뀐 줄이 고칠 줄과 다르다(더 바뀜 {sorted(diff - want[n])[:5]}, 안 바뀜 {len(want[n] - diff)}줄)')
    for n in {os.path.basename(f) for f in csvs}:
        check(got[f'languages/en/{n}'] == got[f'languages/ko/{n}'], f'{n}: en과 ko가 다르다')
    for lang in ('en', 'ko'):
        check(got[key('uimain', lang)] == src[key('uimain', lang)], f'{lang}/uimain.csv가 바뀜')
    A, B = (x['strings.txt'].decode('utf-8').split('\r\n') for x in (src, got))
    diff = [i for i, (x, y) in enumerate(zip(A, B)) if x != y]
    check(len(A) == len(B) and [B[i] for i in diff] == [OFFENSIVE + ' {!}{s5}의_공세가_시작되었습니다.'], f'strings.txt에서 바뀐 줄 {[B[i][:60] for i in diff]}')
    # 다시 돌리기: 이미 적용됨
    err, out = run(a)
    check(err is None and tree(a) == got and 'FIX-5 이미 적용됨' in out and 'FIX-6 이미 적용됨' in out, f'두 번째 실행이 번역을 바꾸거나 알리지 않는다({err})')
    # 자리를 못 찾으면 csv도 strings.txt도 쓰지 않는다
    def cut(d, rel, start):
        p = os.path.join(d, *rel.split('/')); data = open(p, 'rb').read(); L = data.split(b'\n')
        keep = [x for x in L if not x.startswith(start.encode())]; check(len(keep) == len(L) - 1, f'시험 준비: {rel}에서 {start} 줄을 하나만 지우지 못했다')
        open(p, 'wb').write(b'\n'.join(keep))
    for label, rel, start in (('전투 결과 줄이 없음(en)', key('quick_strings'), RESULT_KEY + '|'), ('전투 결과 줄이 없음(ko)', key('quick_strings', 'ko'), RESULT_KEY + '|'),
                              ('영주 첫 인사 줄이 없음(en)', key('quick_strings'), 'qstr_I_am_{s4}_a_vassal_o|'), ('공세 알림 줄이 없음', 'strings.txt', OFFENSIVE + ' ')):
        d = copy(os.path.join(tmp, 'x' + str(len(label)) + rel.split('/')[-2 if '/' in rel else 0][:2])); cut(d, rel, start); b0 = tree(d); err, out = run(d); b1 = tree(d)
        moved = [f for f in b0 if (f.endswith('.csv') or f == 'strings.txt') and b0[f] != b1[f]]
        check(err is not None and 'FIX-' in err and not moved, f'{label}: 멈추지 않거나 파일을 바꿨다({err}) {moved[:3]}')


def main():
    tmp = tempfile.mkdtemp(prefix='lfx_test_')
    try:
        print('1. 정상 입력')
        a = copy(os.path.join(tmp, 'a')); err, out = run(a); N = names(a)
        check(err is None and 'FIX-4 적용' in out, f'정상 입력에서 멈춤 {err}')
        check(getattr(LF, 'MARKER_INDEX', None) == 1774 and LF.MARKER in N and N.index(LF.MARKER) == 1774 == len(N) - 1, f'표식 번호 {N.index(LF.MARKER) if LF.MARKER in N else None}')
        before = tree(a)
        err, out = run(a)
        check(err is None and 'FIX-4 이미 적용됨' in out and tree(a) == before, '두 번째 실행이 결과를 바꿈')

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

        translations(tmp, a)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    print('결과:', '통과' if not fails else f'실패 {len(fails)}건')
    sys.exit(1 if fails else 0)


if __name__ == '__main__':
    main()
