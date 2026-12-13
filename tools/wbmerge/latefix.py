"""모든 빌드 단계(오버레이·생성기) 뒤의 고정 수정. 완성 모듈 폴더의 txt를 제자리에서 고친다.

사용: py -I -X utf8 latefix.py <모듈 폴더>
각 수정은 적용 전 조건을 확인하고, 이미 적용된 상태면 건너뛴다(여러 번 실행해도 결과 같음).
앞쪽 후처리(postfix.py, 4b단계)에 두지 않는 이유: 8단계 오버레이가 scripts.txt를 통째로 바꾼다.

FIX-3 참수 머리 소품이 WSE2 물리 엔진 크래시를 일으킴 (2026-11-28)
  증상: 큰 야전 7분째 EXCEPTION_ACCESS_VIOLATION. 호출 스택이 WSE2 Bullet 물리의 병렬 충돌 처리
        (btConvexHullShape::localGetSupportingVertex ← btConvexConcaveCollisionAlgorithm) 안
        (rgl_log_27.11.2026_22.01.17_crash.txt).
  원인(추정): 싱글 전투에서 장면 소품을 새로 만드는 코드는 Immersive Pendor의 ip_decap_effects 하나뿐이고,
        참수마다 '움직임 + 동적 물리'(0x50000) 머리 소품 spr_ip_head를 머리 높이에 만들어 물리로 떨어뜨린다.
        지우는 코드가 없어 큰 전투에서 물리 물체가 계속 쌓인다.
  수정: spr_ip_head를 물리 없는 소품으로(플래그 0, 충돌체 없음) 바꾸고, ip_decap_effects는 머리를 공중이 아니라
        지면 높이(+10cm)에 놓는다. 피·소리·메시지·투구 떨어뜨리기는 그대로.

FIX-4 전역 변수 배치 이전 (2026-11-28)
  배경: pandol 기능 변수가 Pendor Tweaks 채움 칸(base)을 넘어, base를 올리면 뒤의 ptw_ 변수 번호가 밀린다.
        세이브는 변수 값을 번호로 저장하므로 기존 세이브에서는 ptw_ 값이 엉뚱한 변수(새 pandol 변수)에 들어간다.
  수정: 기준선(var_baseline.txt, 직전 설치본 변수 목록)과 최종 목록을 이름으로 맞춰, 위치가 바뀐 변수의 값을
        새 위치로 옮기고(번호가 커지는 쪽만 허용, 큰 번호부터) 기준선 범위 안에서 이름이 달라진 자리는 0으로 비운다.
        이 연산을 wse_savegame_loaded 맨 앞에 넣고, 맨 끝 변수 pf_var_layout_v2가 0인 세이브(이전 배치)에서만 한 번 실행한 뒤 1로 둔다.
        ('맨 끝'은 14단계 시점의 변수 목록 끝이다. 표식은 1774번으로 고정되고, 15단계부터 끝 단계까지(변수를 더하는 단계)가 그 뒤에 변수를 붙이므로 최종 목록에서는 끝이 아니다.)
        새 게임은 game_start 끝에서 1로 둔다. 다음에 배치가 또 바뀌면 기준선을 그때의 설치본 목록으로 바꾸고 표식 이름의 판 번호를 올린다.

FIX-5 번역 csv 고침 (2026-12-12, 2차 최종 검수 지시서 7 묶음 A)
  번역 원본은 8단계 오버레이의 languages\\en\\*.csv이고 git에 없다. 13단계가 languages\\ko로 복사한 뒤이므로 두 폴더에 같은 규칙을 쓴다.
  X3 전투 결과의 처치 목록에서 본대 줄의 줄바꿈과 괄호를 아군·적군 줄과 같은 꼴로 맞춘다.
  X5 값이 큰따옴표로 시작하면 엔진이 첫 따옴표를 먹는다. 첫 따옴표 쌍을 작은따옴표로 바꾼다(uimain.csv의 엔진 설정 값은 그대로).
  X7 <TAB>·<F> 같은 키 이름을 엔진이 꾸밈 표시로 먹어 빈칸이 된다. 꺾쇠를 뗀다.
  X9 같은 인물의 이름 실라 유자스를 실라 우자스(원문 Uzas)로 맞춘다.
  Z2 영주의 첫 인사에서 이름과 나라의 자리가 뒤바뀌고 마침표가 둘 나온다. 세 줄이 이어져 한 글이 되므로 함께 고친다(2026-12-13).

FIX-6 strings.txt의 공세 알림 (2026-12-12, 같은 지시서 X1)
  {!} 문자열은 번역 파일을 타지 않아 전황 알림에 영어가 나온다. strings.txt의 값을 한국어로 바꾼다.
"""
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from wbfmt import block_tokens, load_names, parse_block, read_lines, write_lines  # noqa: E402
import port_items as pi  # noqa: E402

OP = dict(position_move_z=722, position_set_z_to_ground_level=791, set_spawn_position=1970, spawn_scene_prop=1974)
SPR_TAG = 15
POS = 4                     # 스크립트가 쓰는 위치 레지스터
HEAD_LIFT = 10              # 지면 위 높이(cm). 충돌체 기준 머리 반높이 약 11cm
OLD_FLAGS = '327680'        # sokf_moveable(0x10000) | sokf_dynamic_physics(0x40000)
OLD_BODY = 'bo_cut_off_head_dynamic'


def fix_head_prop(d, results):
    p = os.path.join(d, 'scene_props.txt')
    L = read_lines(p)
    idx = [i for i, x in enumerate(L) if x.startswith('spr_ip_head ')]
    if len(idx) != 1:
        raise SystemExit(f'FIX-3: spr_ip_head {len(idx)}개')
    t = L[idx[0]].split(' ')
    if t[1] == '0' and t[4] == '0':
        results.append('FIX-3 소품 이미 적용됨')
        return
    if (t[1], t[4]) != (OLD_FLAGS, OLD_BODY):
        raise SystemExit(f'FIX-3: spr_ip_head 예상과 다름 {L[idx[0]]}')
    t[1], t[4] = '0', '0'
    L[idx[0]] = ' '.join(t)
    write_lines(p, L)
    results.append('FIX-3 적용: spr_ip_head 플래그 327680 → 0(물리 없음), 충돌체 → 없음')


def fix_decap_script(d, results):
    spr = load_names(d)['spr'].index('spr_ip_head')
    head = (SPR_TAG << 56) | spr
    p = os.path.join(d, 'scripts.txt')
    L = read_lines(p)
    idx = [i for i, x in enumerate(L) if x == 'ip_decap_effects -1']
    if len(idx) != 1:
        raise SystemExit(f'FIX-3: ip_decap_effects {len(idx)}개')
    k = idx[0] + 1
    tok = L[k].split()
    ops, end = parse_block(tok, 0)
    if end != len(tok):
        raise SystemExit('FIX-3: ip_decap_effects 블록 길이 이상')
    old = [[OP['position_move_z'], [POS, 20]], [OP['set_spawn_position'], [POS]], [OP['spawn_scene_prop'], [head]]]
    new = [[OP['position_set_z_to_ground_level'], [POS]], [OP['position_move_z'], [POS, HEAD_LIFT]],
           [OP['set_spawn_position'], [POS]], [OP['spawn_scene_prop'], [head]]]
    at = [i for i in range(len(ops)) if ops[i:i + len(new)] == new]
    if at:
        results.append('FIX-3 스크립트 이미 적용됨')
        return
    at = [i for i in range(len(ops)) if ops[i:i + len(old)] == old]
    if len(at) != 1:
        raise SystemExit(f'FIX-3: ip_decap_effects에서 머리 생성 구간을 찾지 못함({len(at)}곳)')
    i = at[0]
    ops = ops[:i] + new + ops[i + len(old):]
    lead = L[k][:len(L[k]) - len(L[k].lstrip())]
    L[k] = lead + ' '.join(block_tokens(ops)) + (' ' if L[k].endswith(' ') else '')
    write_lines(p, L)
    results.append('FIX-3 적용: ip_decap_effects 머리를 지면 높이(+10cm)에 생성')


MARKER = 'pf_var_layout_v2'
MARKER_INDEX = 1774        # 설치본과 기존 세이브에서 표식이 놓인 전역 변수 번호(최종 검수 LFX-C02). 다르면 빌드를 멈춘다
# FIX-4를 넣을 때(2026-11-28)의 설치본 전역 변수 이름 목록. 옛 세이브의 값을 옮기는 빌드 입력이라 git 추적에 남긴다(2026-12-11 사용자 결정. 까닭은 README의 latefix.py 행)
BASELINE = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'var_baseline.txt')
VAR_TAG = 2


def _script_ops(L, name):
    k = next(i for i, x in enumerate(L) if x.split()[:1] == [name] and len(x.split()) == 2)
    tok = L[k + 1].split(); ops, end = parse_block(tok, 0)
    if end != len(tok):
        raise SystemExit(f'FIX-4: {name} 블록 길이 이상')
    return k + 1, ops


def _var(i):
    return (VAR_TAG << 56) | i


def _has_block(L, m):
    """wse_savegame_loaded가 이전 블록(try_begin, eq 표식 0)으로 시작하는가."""
    return _script_ops(L, 'wse_savegame_loaded')[1][:2] == [[pi.OPC['try_begin'], []], [pi.OPC['eq'], [_var(m), 0]]]


def fix_var_layout(d, results):
    pv = os.path.join(d, 'variables.txt')
    V = read_lines(pv); body, tail = pi.split_tail(V)
    names = [x.strip() for x in body if x.strip()]
    # 표식 번호는 기존 세이브의 값과 같아야 한다(최종 검수 LFX-C02): 앞 단계가 변수를 더 넣어 번호가 밀리면
    # 기존 세이브의 표식(1774번 = 1)이 다른 변수 값으로 읽히고 새 표식 자리는 0이라 이전이 다시 돈다
    at = names.index(MARKER) if MARKER in names else len(names)
    if at != MARKER_INDEX:
        raise SystemExit(f'FIX-4: 표식 {MARKER}의 번호가 {at}이다. 기존 세이브와 같은 {MARKER_INDEX}이어야 한다'
                         '(14단계 앞에서 전역 변수 수가 달라졌다)')
    # 두 파일 중 하나만 바뀐 폴더(앞 실행이 쓰는 도중에 멈춤)를 다시 돌리면 멈춘다(2차 BLD-C10).
    # 14단계 출력에만 돌린다: 15단계부터는 game_start 끝에 다른 호출이 붙어 아래 확인에 걸린다
    ps = os.path.join(d, 'scripts.txt'); L = read_lines(ps)
    if MARKER in names:
        if not _has_block(L, at) or _script_ops(L, 'game_start')[1][-1:] != [[pi.OPC['assign'], [_var(at), 1]]]:
            raise SystemExit('FIX-4: 표식은 있는데 scripts.txt에 이전 블록이 없다(앞 실행이 중간에 멈췄다). 14단계 앞의 txt로 다시 만들 것')
        results.append('FIX-4 이미 적용됨'); return
    base = [x.strip() for x in read_lines(BASELINE) if x.strip()]
    pos = {n: i for i, n in enumerate(names)}
    moves = [(i, pos[n]) for i, n in enumerate(base) if not n.startswith('ptw_pad_') and pos.get(n, i) != i]
    lost = [n for n in base if n not in pos and not n.startswith('ptw_pad_')]
    if lost:
        raise SystemExit(f'FIX-4: 기준선 변수가 최종 목록에 없음 {lost[:5]}')
    if any(j < i for i, j in moves):
        raise SystemExit('FIX-4: 번호가 줄어드는 변수가 있음(이 이전 방식은 늘어나는 쪽만 다룸)')
    # 아래 이전 코드는 값을 먼저 옮기고(moves) 그다음 기준선 범위에서 이름이 바뀐 자리를 비운다(clear).
    # 옮겨 간 자리(이동 목적지)는 비우지 않는다(수정 지시서 5 LFX-C01): 목적지가 기준선 범위 안에 들어도 방금 옮긴 값이 남는다.
    # 2026-12-04 기준 목적지는 모두 범위 밖이라 생성 결과는 전과 같다
    dest = {j for _, j in moves}
    clear = [i for i in range(len(base)) if names[i] != base[i] and i not in dest]
    m = len(names)
    if _has_block(L, MARKER_INDEX):
        raise SystemExit('FIX-4: scripts.txt에 이전 블록이 있는데 표식이 없다(앞 실행이 중간에 멈췄다). 14단계 앞의 txt로 다시 만들 것')
    v = _var
    O = pi.OPC
    mig = [[O['try_begin'], []], [O['eq'], [v(m), 0]]]
    mig += [[O['assign'], [v(j), v(i)]] for i, j in sorted(moves, reverse=True)]
    mig += [[O['assign'], [v(i), 0]] for i in clear]      # 옮긴 뒤에 비운다(목적지는 clear에서 빠져 있다)
    mig += [[O['assign'], [v(m), 1]], [O['end_try'], []]]
    k, ops = _script_ops(L, 'wse_savegame_loaded'); L[k] = ' ' + ' '.join(block_tokens(mig + ops)) + ' '
    k, ops = _script_ops(L, 'game_start'); L[k] = ' ' + ' '.join(block_tokens(ops + [[O['assign'], [v(m), 1]]])) + ' '
    write_lines(ps, L); write_lines(pv, body + [MARKER] + [''] * tail)      # 계산이 모두 끝난 뒤에 쓴다(2차 BLD-C10)
    results.append(f'FIX-4 적용: 변수 {len(moves)}개 이동, {len(clear)}칸 비움, 표식 {MARKER}(#{m})')


LANGS = ('en', 'ko')
QUOTED = ('troops.csv', 'quick_strings.csv', 'game_menus.csv', 'game_strings.csv', 'dialogs.csv')      # 값이 큰따옴표로 시작하는 줄을 고치는 파일
RESULT_KEY = 'qstr_{s0}^{s1}:_{re_player'
RESULT_OLD, RESULT_NEW = '{s0}{s1}{reg3}(본대): {s2}(^)', '{s0}^{s1}(본대): {reg3} ({s2})'
INTRO = {      # Z2: {키: (옛 값, 새 값)}. 앞의 두 줄이 셋째 줄의 {s9}가 된다
    'qstr_I_am_{s4}_the_ruler_': ('나는 {s6}, {s4}의 통치자다.', '내 이름은 {s4}. {s6}의 통치자'),
    'qstr_I_am_{s4}_a_vassal_o': ('나는 {s6}, {s4}의 봉신이다.', '내 이름은 {s4}. {s6}의 봉신'),
    'qstr_{s9}{reg5?_and_the_l': ('{s9}{reg5?이자 {s8}의 영주 :}.', '{s9}{reg5?이자 {s8}의 영주:}이다.')}
SYLA_OLD, SYLA_NEW = '실라 유자스', '실라 우자스'
OFFENSIVE = 'str_s5_begins_offensive'
OFFENSIVE_OLD, OFFENSIVE_NEW = '{!}{s5}_begins_offensive', '{!}{s5}의_공세가_시작되었습니다.'


def _unquote(where, v):
    """X5: 큰따옴표로 시작하는 값. 안쪽에 ""가 있고 "로 끝나면 바깥 따옴표를 떼고, 아니면 첫 쌍을 작은따옴표로 바꾼다."""
    if '""' in v and v.endswith('"'):
        return v[1:-1].replace('""', '"')
    j = v.find('"', 1)
    if j < 0:
        raise SystemExit(f'FIX-5: {where}의 첫 큰따옴표에 짝이 없다')
    return "'" + v[1:j] + "'" + v[j + 1:]


def _keyname(where, v):
    """X7: 꺾쇠로 묶은 키 이름."""
    v = v.replace('<TAB> 을 ', 'Tab 키를 ').replace('<TAB> 키', 'Tab 키').replace('<TAB>', 'Tab 키')
    v = re.sub('<([A-Z])>', r'\1', v)
    if re.search('<[A-Za-z]+>', v):
        raise SystemExit(f'FIX-5: {where}에 꺾쇠로 묶은 키 이름이 남는다')
    return v


def _plan_translations(d):
    """고칠 csv의 ({경로: 새 바이트}, [알림]). 쓰지 않는다. 고칠 자리도 고친 자리도 없으면 멈춘다."""
    writes, notes = {}, []
    for lang in LANGS:
        folder = os.path.join(d, 'languages', lang)
        files = sorted(f for f in os.listdir(folder) if f.endswith('.csv')) if os.path.isdir(folder) else []
        miss = [f for f in QUOTED if f not in files]
        if miss:
            raise SystemExit(f'FIX-5: {folder}에 번역 파일이 없다 {miss}')
        num = dict(X3=0, X5=0, X7=0, X9=0, Z2=0); done = dict(X3=0, X7=0, X9=0, Z2=0)
        for f in files:
            with open(os.path.join(folder, f), 'rb') as h:
                raw = h.read()
            rows = raw.decode('utf-8').split('\n')      # BOM은 첫 줄에 붙은 채로 둔다
            single = quoted = 0
            for i, row in enumerate(rows):
                key, bar, v = row.partition('|')
                if not bar:
                    continue
                where, old = f'{lang}/{f} {key}', v
                if f == 'quick_strings.csv' and key == RESULT_KEY:
                    if v == RESULT_OLD:
                        v = RESULT_NEW; num['X3'] += 1
                    elif v == RESULT_NEW:
                        done['X3'] += 1
                    else:
                        raise SystemExit(f'FIX-5: {where}의 값이 예상과 다르다')
                if f == 'quick_strings.csv' and key in INTRO:
                    if v == INTRO[key][0]:
                        v = INTRO[key][1]; num['Z2'] += 1
                    elif v == INTRO[key][1]:
                        done['Z2'] += 1
                    else:
                        raise SystemExit(f'FIX-5: {where}의 값이 예상과 다르다')
                if f in QUOTED:
                    if v.startswith('"'):
                        v = _unquote(where, v); quoted += 1
                    single += v.startswith("'")
                if f == 'game_strings.csv':
                    done['X7'] += 'Tab 키' in v
                    if re.search('<[A-Za-z]+>', v):
                        v = _keyname(where, v); num['X7'] += 1
                done['X9'] += SYLA_NEW in v
                if SYLA_OLD in v:
                    v = v.replace(SYLA_OLD, SYLA_NEW); num['X9'] += 1
                if v != old:
                    rows[i] = key + bar + v
            if f in QUOTED and not quoted and not single:
                raise SystemExit(f'FIX-5: {lang}/{f}에서 따옴표로 시작하는 값을 찾지 못했다(X5)')
            num['X5'] += quoted
            new = '\n'.join(rows).encode('utf-8')
            if new != raw:
                writes[os.path.join(folder, f)] = new
        lost = [x for x in done if not num[x] and not done[x]] + (['Z2 줄 수'] if num['Z2'] + done['Z2'] != len(INTRO) else [])
        if lost:
            raise SystemExit(f'FIX-5: {lang}에서 고칠 자리도 고친 자리도 찾지 못했다 {lost}')
        notes.append(f'FIX-5 적용: languages\\{lang} ' + ', '.join(f'{k} {n}줄' for k, n in num.items()) if any(num.values())
                     else f'FIX-5 이미 적용됨: languages\\{lang}')
    return writes, notes


def _plan_strings(d):
    """strings.txt의 ({경로: 새 바이트}, [알림]). 쓰지 않는다."""
    p = os.path.join(d, 'strings.txt')
    with open(p, 'rb') as h:
        rows = h.read().split(b'\r\n')
    old, new = (f'{OFFENSIVE} {x}'.encode('utf-8') for x in (OFFENSIVE_OLD, OFFENSIVE_NEW))
    at = [i for i, x in enumerate(rows) if x.startswith(f'{OFFENSIVE} '.encode('utf-8'))]
    if len(at) != 1 or rows[at[0]] not in (old, new):
        raise SystemExit(f'FIX-6: strings.txt에서 {OFFENSIVE}의 예상한 줄을 찾지 못했다({len(at)}줄)')
    if rows[at[0]] == new:
        return {}, ['FIX-6 이미 적용됨']
    rows[at[0]] = new
    return {p: b'\r\n'.join(rows)}, [f'FIX-6 적용: {OFFENSIVE}를 한국어로']


def _write(plan, results):
    for p, data in plan[0].items():
        with open(p, 'wb') as h:
            h.write(data)
    results += plan[1]


def fix_translations(d, results):
    plan = _plan_translations(d)
    _plan_strings(d)            # strings.txt 쪽이 멈출 입력이면 csv도 쓰지 않는다(계산이 모두 끝난 뒤에 쓴다)
    _write(plan, results)


def fix_strings(d, results):
    _write(_plan_strings(d), results)


def main(d):
    results = []
    fix_head_prop(d, results)
    fix_decap_script(d, results)
    fix_var_layout(d, results)
    fix_translations(d, results)
    fix_strings(d, results)
    for r in results:
        print(' ', r)


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    main(sys.argv[1])
