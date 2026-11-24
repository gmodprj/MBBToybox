"""pandol 기능 설정 화면(F2). port_features.py가 이식을 마친 출력 폴더에 붙인다.

- 화면 prsnt_pf_settings: 고른 기능마다 한 줄(이름 + 체크박스). 체크하면 그 기능의 토글 변수를 모두 1로, 풀면 0으로 둔다.
- 토글 변수는 features.json의 toggles(pandol 0/1 체크박스 변수, 이식 이름 pf_<변수>). 비어 있으면 pf_on_<키>를 새로 만든다.
  전역 변수라 세이브에 저장되고, 새 변수의 처음 값은 0이므로 모든 기능은 기본으로 꺼져 있다.
- 진입: 모드 옵션 화면(prsnt_mod_options)의 아래쪽에 'pandol 기능' 버튼을 더한다. 바꾸는 기존 레코드는 이 화면 하나이고,
  읽기 트리거 끝에 버튼 생성 연산 4개, 이벤트 트리거 앞(매개변수 읽기 뒤)에 버튼 처리 블록 하나를 넣는다.
- 캠프 메뉴는 바꾸지 않는다.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from wbfmt import read_lines, write_lines, load_names, block_tokens, _PROTECT, TAG_SHIFT  # noqa: E402
from port_items import OPC, split_tail, PortError  # noqa: E402

PRSNT = 'prsnt_pf_settings'
HOOK_PRSNT = 'prsnt_mod_options'
OPEN_VAR, DONE_VAR = 'pf_ui_open', 'pf_ui_done'
TAG = dict(reg=1, var=2, str=3, local=17, mesh=20, prsnt=21, qstr=22)
ROW_H = 31
TF_CENTER, TF_RIGHT, TF_SCROLL = 16, 8, 8192
BUTTON_X, BUTTON_Y = 200, 24     # 모드 옵션의 '완료' 버튼(500, 24) 왼쪽


def tg(kind, i):
    return (TAG[kind] << TAG_SHIFT) | i


def op(name, *args):
    return [OPC[name], list(args)]


def txt(s):
    return s.replace(' ', '_').encode('utf-8').decode('latin-1').translate(_PROTECT)


def font_ok(s):
    """pandol 글꼴: 한글 완성형 2,350자와 ASCII만."""
    for ch in s:
        if ord(ch) < 128:
            continue
        if not ('가' <= ch <= '힣'):
            return False
        try:
            ch.encode('euc-kr')
        except UnicodeEncodeError:
            return False
    return True


def label(f):
    s = f['name'].replace('·', ', ')
    return s if f.get('hooks') else s + ' (미연결)'


def toggle_vars(f):
    return [f'pf_{v}' for v in f.get('toggles', [])] or [f'pf_on_{f["key"]}']


def var_names(keys, catalog):
    """설정 화면이 쓰는 변수(배치 고정 목록에 미리 넣는다)."""
    feats = [catalog[k] for k in keys]
    want = [OPEN_VAR, DONE_VAR] + [f'pf_ui_cb_{f["key"]}' for f in feats]
    for f in feats:
        want += [v for v in toggle_vars(f) if v not in want]
    return want


def add(out, keys, catalog):
    """out의 txt에 설정 화면을 붙인다. 로그 dict를 돌려준다."""
    feats = [catalog[k] for k in keys]
    N = load_names(out)
    # 변수
    want = [OPEN_VAR, DONE_VAR] + [f'pf_ui_cb_{f["key"]}' for f in feats]
    for f in feats:
        want += [v for v in toggle_vars(f) if v not in want]
    have = set(N['var'])
    new_vars = [v for v in want if v not in have]
    for f in feats:
        for v in toggle_vars(f):
            if v.startswith('pf_g') and v not in have:
                raise PortError(f'{f["key"]}: 토글 변수 {v}가 이식되지 않았다(seeds 확인)')
    L = read_lines(os.path.join(out, 'variables.txt')); body, tail = split_tail(L)
    write_lines(os.path.join(out, 'variables.txt'), body + new_vars + [''] * tail)
    V = {n: i for i, n in enumerate(N['var'] + new_vars)}
    # 빠른 문자열
    texts = [('pf_title', '{!}pandol 기능 설정'),
             ('pf_note', '{!}모든 기능은 처음에 꺼져 있습니다. (미연결)은 아직 게임에 연결되지 않은 기능입니다.'),
             ('pf_open', '{!}pandol 기능')]
    texts += [(f'pf_{f["key"]}', '{!}' + label(f)) for f in feats]
    bad = [t for _, t in texts if not font_ok(t)]
    if bad:
        raise PortError(f'글꼴에 없는 문자: {bad}')
    Q = read_lines(os.path.join(out, 'quick_strings.txt')); qb, qt = split_tail(Q); qbase = int(qb[0].strip())
    if any(f'qstr_{k}' in N['qstr'] for k, _ in texts):
        raise PortError('이미 pf_ 빠른 문자열이 있는 입력이다')
    q = {k: tg('qstr', qbase + j) for j, (k, _) in enumerate(texts)}
    qb[0] = qb[0].replace(qb[0].strip(), str(qbase + len(texts)))
    write_lines(os.path.join(out, 'quick_strings.txt'), qb + [f'qstr_{k} {txt(t)}' for k, t in texts] + [''] * max(qt, 1))
    # 화면
    mesh = {n: i for i, n in enumerate(n.split()[0] for n in read_lines(os.path.join(out, 'meshes.txt')) if n.startswith('mesh_'))}
    S = {n: i for i, n in enumerate(N['str'])}
    P = [x for x in N['prsnt']]
    pid = len(P)
    r1, l0, l1 = tg('reg', 1), tg('local', 0), tg('local', 1)
    load = [op('presentation_set_duration', 999999), op('set_fixed_point_multiplier', 1000),
            op('create_text_overlay', r1, q['pf_title'], TF_CENTER), op('position_set_x', 0, 500), op('position_set_y', 0, 685),
            op('overlay_set_position', r1, 0),
            op('create_text_overlay', r1, q['pf_note'], TF_CENTER), op('position_set_x', 1, 800), op('position_set_y', 1, 800),
            op('overlay_set_size', r1, 1), op('position_set_x', 0, 500), op('position_set_y', 0, 660), op('overlay_set_position', r1, 0),
            op('str_clear', 0), op('create_text_overlay', r1, 0, TF_SCROLL), op('position_set_x', 1, 100), op('position_set_y', 1, 100),
            op('overlay_set_position', r1, 1), op('position_set_x', 1, 800), op('position_set_y', 1, 540), op('overlay_set_area_size', r1, 1),
            op('set_container_overlay', r1)]
    y = ROW_H * len(feats) + 10
    for f in feats:
        cb = tg('var', V[f'pf_ui_cb_{f["key"]}']); tv = tg('var', V[toggle_vars(f)[0]])
        load += [op('create_text_overlay', r1, q[f'pf_{f["key"]}'], TF_RIGHT), op('position_set_x', 1, 900), op('position_set_y', 1, 900),
                 op('overlay_set_size', r1, 1), op('position_set_x', 0, 500), op('position_set_y', 0, y), op('overlay_set_position', r1, 0),
                 op('create_check_box_overlay', cb, tg('mesh', mesh['mesh_checkbox_off']), tg('mesh', mesh['mesh_checkbox_on'])),
                 op('position_set_x', 0, 530), op('position_set_y', 0, y + 4), op('overlay_set_position', cb, 0), op('overlay_set_val', cb, tv)]
        y -= ROW_H
    done = tg('var', V[DONE_VAR])
    load += [op('set_container_overlay', -1), op('create_game_button_overlay', done, tg('str', S['str_done'])),
             op('position_set_x', 1, 500), op('position_set_y', 1, 24), op('overlay_set_position', done, 1)]
    back = op('start_presentation', tg('prsnt', P.index(HOOK_PRSNT)))
    esc = [op('try_begin'), op('key_clicked', 1), back, op('end_try')]
    ev = [op('store_trigger_param_1', l0), op('store_trigger_param_2', l1)]
    for f in feats:
        ev += [op('try_begin'), op('eq', l0, tg('var', V[f'pf_ui_cb_{f["key"]}']))]
        ev += [op('assign', tg('var', V[v]), l1) for v in toggle_vars(f)]
        ev += [op('end_try')]
    ev += [op('try_begin'), op('eq', l0, done), back, op('end_try')]
    Pl = read_lines(os.path.join(out, 'presentations.txt')); pb, pt = split_tail(Pl)
    pb[1] = pb[1].replace(pb[1].strip(), str(pid + 1))
    line = lambda iv, o: f'{iv}  ' + ' '.join(block_tokens(o)) + ' '
    pb += ['', f'{PRSNT} 0 {mesh["mesh_load_window"]} 3', line('-60.000000', load), line('-61.000000', esc), line('-62.000000', ev)]
    pb, _ = split_tail(pb)
    # 모드 옵션 화면에 버튼
    h = next(i for i, x in enumerate(pb) if x.split()[:1] == [HOOK_PRSNT])
    nt = int(pb[h].split()[3]); hooked = 0
    openv = tg('var', V[OPEN_VAR])
    for k in range(h + 1, h + 1 + nt):
        t = pb[k].split(); iv = t[0]; ops = []; i = 1
        n = int(t[i]); i += 1
        for _ in range(n):
            opc, na = int(t[i]), int(t[i + 1]); ops.append([opc, [int(a) for a in t[i + 2:i + 2 + na]]]); i += 2 + na
        if i != len(t):
            raise PortError(f'{HOOK_PRSNT} 트리거 구조가 예상과 다르다')
        if float(iv) == -60.0:
            ops += [op('create_game_button_overlay', openv, q['pf_open']), op('position_set_x', 1, BUTTON_X),
                    op('position_set_y', 1, BUTTON_Y), op('overlay_set_position', openv, 1)]
            hooked += 1
        elif float(iv) == -62.0:
            if [o[0] for o in ops[:2]] != [OPC['store_trigger_param_1'], OPC['store_trigger_param_2']] or ops[0][1] != [l0]:
                raise PortError(f'{HOOK_PRSNT} 이벤트 트리거 시작이 예상과 다르다')
            ops = ops[:2] + [op('try_begin'), op('eq', l0, openv), op('start_presentation', tg('prsnt', pid)), op('end_try')] + ops[2:]
            hooked += 1
        else:
            continue
        pb[k] = line(iv, ops)
    if hooked != 2:
        raise PortError(f'{HOOK_PRSNT} 훅 위치 {hooked}/2')
    write_lines(os.path.join(out, 'presentations.txt'), pb + [''] * max(pt, 1))
    return dict(settings=dict(prsnt=PRSNT, rows=[dict(key=f['key'], label=label(f), vars=toggle_vars(f)) for f in feats],
                              new_vars=new_vars, qstr=[f'qstr_{k}' for k, _ in texts], hooked=HOOK_PRSNT))
