"""Pendor 기능 설정 화면(F2. pandol에서 이식한 기능을 켜고 끈다). port_features.py가 이식을 마친 출력 폴더에 붙인다.

- 화면 prsnt_pf_settings: 고른 기능마다 한 줄(이름 + 체크박스). 체크하면 그 기능의 토글 변수를 모두 1로, 풀면 0으로 둔다.
- 토글 변수는 features.json의 toggles(pandol 0/1 체크박스 변수, 이식 이름 pf_<변수>). 비어 있으면 pf_on_<키>를 새로 만든다.
  전역 변수라 세이브에 저장되고, 새 변수의 처음 값은 0이므로 모든 기능은 기본으로 꺼져 있다.
- 진입: 모드 옵션 화면(prsnt_mod_options)의 아래쪽에 'Pendor 기능' 버튼을 더한다. 바꾸는 기존 레코드는 이 화면 하나이고,
  읽기 트리거 끝에 버튼 생성 연산 4개, 이벤트 트리거 앞(매개변수 읽기 뒤)에 버튼 처리 블록 하나를 넣는다.
- 캠프 메뉴는 바꾸지 않는다.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from wbfmt import read_lines, write_lines, load_names, block_tokens, parse_block, _PROTECT, TAG_SHIFT  # noqa: E402
from port_items import OPC, split_tail, PortError  # noqa: E402

PRSNT = 'prsnt_pf_settings'
HOOK_PRSNT = 'prsnt_mod_options'
OPEN_VAR, DONE_VAR = 'pf_ui_open', 'pf_ui_done'
TAG = dict(reg=1, var=2, str=3, local=17, mesh=20, prsnt=21, qstr=22)
ROW_H = 31
TF_CENTER, TF_RIGHT, TF_SCROLL = 16, 8, 8192
BUTTON_X, BUTTON_Y = 200, 24     # 모드 옵션의 '완료' 버튼(500, 24) 왼쪽
# 최종 검수 DSN-27(090): 공통 틀(제목 아래 선, 하단 바, 제목 아이콘), 체크 목록은 x 500 기준 가운데, 스크롤 영역 높이 = 줄 간격의 정수 배
TITLE_POS, TITLE_ICON = (500, 690), 'checklist'
VIEW_ROWS = 14
AREA = (100, 206, 800, ROW_H * VIEW_ROWS)      # 스크롤 영역 왼쪽 아래 x·y, 너비, 높이(434 = 31 x 14). 위 끝 640, 아래 끝 206(알림 구역 y 85~190 위)
CHECK_GAP, CHECK_W = 30, 14                    # 라벨 오른쪽 끝에서 체크 상자까지, 체크 상자 너비(캡처 090 실측)
TEXT_REAL = 0.79                               # 화면에서 잰 글자 폭 / text_w 계산값(캡처 090·091에서 잰 값 0.78~0.80). 묶음을 가운데에 놓는 계산에만 쓴다
RED = 0xAA2200                                 # 위험·되돌리기 버튼 글자(oso_ui.RED)
# 최종 검수 DSN-25(099): 봉신 칭호 설정. PoP 원본 화면 prsnt_set_vassal_title을 공통 틀로 다시 쓴다(restyle_vassal_title)
VASSAL_PRSNT, VASSAL_FEATURE, VASSAL_ICON = 'prsnt_set_vassal_title', 'lord_title', 'lord'
VASSAL_Q = ('qstr_What_shall_be_the_ti', 'qstr_What_shall_be_the_tit', 'qstr_Use_specified_titles', 'qstr_Use_titles_default_f')
VASSAL_Y = dict(m_prompt=540, m_box=490, f_prompt=390, f_box=340)      # 물음 글자(x 500 가운데)와 입력칸(x 400~600)
# 수정 지시서 7 DSN-62: 셋째 버튼 닫기(원본 문구 레코드 qstr_Close)를 맨 오른쪽에 더했다. 세 버튼은 하단 바(x 36~964) 안에 x 500 기준으로 고르게(앞 두 개 x 338·662)
VASSAL_BTN = dict(w=300, h=42, y=24, x=(190, 500, 810))               # 맨 아래 줄: [40, 340], [350, 650], [660, 960]. 폭 300은 가장 긴 글(문화권 기본 칭호 사용)의 좌우 여백 12.6
VASSAL_CLOSE = 'qstr_Close'
VASSAL_REG = 10                                                        # 물음 문구의 조건 치환 {reg10?여성:남성}
# 새 문자열 레코드를 만들지 않으려고(뒤 단계 번호가 밀린다) 원본 문구 4줄의 번역만 바꿔 쓴다: 남성 물음 줄이 두 물음을 맡고, 여성 물음 줄이 제목이 된다
VASSAL_KO = {
    'quick_strings.csv': {
        VASSAL_Q[0]: ('남성 봉신의 호칭을 무엇으로 하시겠습니까?', '{reg10?여성:남성} 봉신의 칭호를 무엇으로 하시겠습니까?'),
        VASSAL_Q[1]: ('여성 봉신의 호칭을 무엇으로 하시겠습니까?', '봉신 칭호 설정'),
        VASSAL_Q[2]: ('지정한 칭호를 사용한다.', '지정한 칭호 사용'),
        VASSAL_Q[3]: ('당신의 왕국 문화권의 기본 칭호를 사용한다.', '문화권 기본 칭호 사용')},
    'game_menus.csv': {'mno_action_change_vassal_title': ('귀족 봉신들의 작위를 설정한다.', '귀족 봉신들의 칭호를 설정한다.')}}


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
    return f['name'].replace('·', ', ')


def text_w(s, size=1000):
    """글자 폭(넉넉한 값): 크기 1000에서 한글 18, 빈칸 8, 나머지 9."""
    return sum(18 if ord(c) > 127 else 8 if c == ' ' else 9 for c in s) * size / 1000


def frame_ops(mesh, icon, reg=20):
    """공통 틀(oso_ui.frame과 같은 값): 제목 아래 선, 하단 바, 왼쪽 위 제목 아이콘. 글자·버튼보다 먼저 만든다.
    아이콘 메시(8단계 ui_icons.py)가 없는 입력에서는 아이콘만 빠진다."""
    import oso_ui as OU
    r, plane = tg('reg', reg), tg('mesh', mesh['mesh_white_plane'])

    def plate(x, y, w, h, ink):
        return [op('create_mesh_overlay', r, plane), op('overlay_set_color', r, ink[0]), op('overlay_set_alpha', r, ink[1]),
                op('position_set_x', 1, w * 50), op('position_set_y', 1, h * 50), op('overlay_set_size', r, 1),
                op('position_set_x', 1, x), op('position_set_y', 1, y), op('overlay_set_position', r, 1)]
    ops = plate(50, 678, 900, 2, OU.INK_LINE) + plate(*OU.FOOT, OU.INK_BAR)
    m = mesh.get(f'mesh_ic_{icon}')
    if m is None and 'mesh_ic_barracks' in mesh:
        raise PortError(f'없는 아이콘: {icon}')
    if m is not None:
        ops += [op('create_mesh_overlay', r, tg('mesh', m)), op('overlay_set_color', r, OU.INK),
                op('position_set_x', 1, 380), op('position_set_y', 1, 380), op('overlay_set_size', r, 1),
                op('position_set_x', 1, 54), op('position_set_y', 1, 682), op('overlay_set_position', r, 1)]
    return ops


def list_x(feats):
    """체크 목록의 라벨 오른쪽 끝(영역 안 x). 가장 긴 라벨 + 체크 상자 묶음의 가운데가 화면 x 500에 오게 한다."""
    w = TEXT_REAL * max(text_w(label(f), 900) for f in feats)
    return round(500 - AREA[0] + (w - CHECK_GAP - CHECK_W) / 2)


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
    texts = [('pf_title', '{!}Pendor 기능 설정'),
             ('pf_note', '{!}모든 기능은 처음에 꺼져 있습니다.'),
             ('pf_open', '{!}Pendor 기능')]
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
    lx = list_x(feats)
    load = [op('presentation_set_duration', 999999), op('set_fixed_point_multiplier', 1000), *frame_ops(mesh, TITLE_ICON),
            op('create_text_overlay', r1, q['pf_title'], TF_CENTER), op('position_set_x', 0, TITLE_POS[0]), op('position_set_y', 0, TITLE_POS[1]),
            op('overlay_set_position', r1, 0),
            op('create_text_overlay', r1, q['pf_note'], TF_CENTER), op('position_set_x', 1, 800), op('position_set_y', 1, 800),
            op('overlay_set_size', r1, 1), op('position_set_x', 0, 500), op('position_set_y', 0, 660), op('overlay_set_position', r1, 0),
            op('str_clear', 0), op('create_text_overlay', r1, 0, TF_SCROLL), op('position_set_x', 1, AREA[0]), op('position_set_y', 1, AREA[1]),
            op('overlay_set_position', r1, 1), op('position_set_x', 1, AREA[2]), op('position_set_y', 1, AREA[3]), op('overlay_set_area_size', r1, 1),
            op('set_container_overlay', r1)]
    y = ROW_H * len(feats) + 10
    for f in feats:
        cb = tg('var', V[f'pf_ui_cb_{f["key"]}']); tv = tg('var', V[toggle_vars(f)[0]])
        load += [op('create_text_overlay', r1, q[f'pf_{f["key"]}'], TF_RIGHT), op('position_set_x', 1, 900), op('position_set_y', 1, 900),
                 op('overlay_set_size', r1, 1), op('position_set_x', 0, lx), op('position_set_y', 0, y), op('overlay_set_position', r1, 0),
                 op('create_check_box_overlay', cb, tg('mesh', mesh['mesh_checkbox_off']), tg('mesh', mesh['mesh_checkbox_on'])),
                 op('position_set_x', 0, lx + CHECK_GAP), op('position_set_y', 0, y + 4), op('overlay_set_position', cb, 0), op('overlay_set_val', cb, tv)]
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


VASSAL_SIG = {0: 'set_fixed_point_multiplier', 1: 'str_clear', 2: 'str_clear', 3: 'create_text_overlay', 7: 'create_text_overlay', 11: 'str_clear',
              12: 'create_simple_text_box_overlay', 16: 'try_begin', 36: 'overlay_set_text', 37: 'str_clear', 38: 'create_simple_text_box_overlay',
              42: 'try_begin', 62: 'overlay_set_text', 63: 'create_button_overlay', 67: 'create_button_overlay', 71: 'presentation_set_duration'}


def restyle_vassal_title(out):
    """봉신 칭호 설정(최종 검수 DSN-25): PoP 원본 화면 prsnt_set_vassal_title의 불러오기 트리거를 공통 틀로 다시 쓴다.
    - 틀(제목 아래 선, 하단 바, 아이콘)과 제목을 더하고, 글자 버튼 2개를 게임 버튼으로 바꿔 맨 아래 줄에 대칭으로 놓는다(둘째는 붉은 글자).
    - 입력칸에 지금 칭호를 넣는 연산은 원본 그대로다. 이벤트 트리거는 입력칸 2개와 버튼 2개를 만든 순서(연속한 겹침 번호)로
      가리므로, 남성 입력칸 -> 여성 입력칸 -> 버튼 1 -> 버튼 2를 원본과 같은 순서로 잇달아 만든다.
    - 수정 지시서 7 DSN-62: 바꾸지 않고 나가는 닫기 버튼(qstr_Close)을 버튼 2 바로 뒤에 만든다(붉은 색 지정 뒤라 둘째 버튼만 붉다).
      이벤트 트리거에는 원본 분기 뒤에 닫기 분기 하나만 더한다: 버튼 2 분기의 머리(else_try, 번호 + 1, 비교)와 화면을 닫는 연산
      (presentation_set_duration 0)만 그대로 쓰고, 칭호·슬롯을 바꾸는 연산은 넣지 않는다. 원본 분기 60개 연산은 그대로다.
    - 레코드 수·순서·이름은 그대로다. 문구는 VASSAL_KO(번역 줄 고침, port_features.fix_ko_terms)가 바꾼다."""
    N = load_names(out)
    mesh = {n: i for i, n in enumerate(n.split()[0] for n in read_lines(os.path.join(out, 'meshes.txt')) if n.startswith('mesh_'))}
    Pl = read_lines(os.path.join(out, 'presentations.txt')); pb, pt = split_tail(Pl)
    h = [i for i, x in enumerate(pb) if x.split()[:1] == [VASSAL_PRSNT]]
    if len(h) != 1 or pb[h[0]].split()[3] != '2':
        raise PortError(f'{VASSAL_PRSNT}: 화면 레코드가 예상과 다르다')
    k = h[0] + 1; t = pb[k].split(); o, end = parse_block(t, 1)
    name = {v: n for n, v in OPC.items()}
    qn = lambda a: N['qstr'][a & ((1 << TAG_SHIFT) - 1)] if a >> TAG_SHIFT == TAG['qstr'] else None      # noqa: E731
    if (float(t[0]) != -60.0 or end != len(t) or len(o) != 72 or any(name.get(o[i][0]) != n for i, n in VASSAL_SIG.items())
            or [qn(o[i][1][1]) for i in (3, 7, 63, 67)] != list(VASSAL_Q) or [x[0] for j, x in enumerate(o[16:36]) if j != 2] != [x[0] for j, x in enumerate(o[42:62]) if j != 2]):      # 칭호 읽기 두 묶음(이름 연산만 다르다)
        raise PortError(f'{VASSAL_PRSNT}: 불러오기 트리거 구조가 예상(PoP 3.9.5 원본)과 다르다')
    if N['qstr'].count(VASSAL_CLOSE) != 1:
        raise PortError(f'{VASSAL_PRSNT}: 닫기 문구 레코드 {VASSAL_CLOSE}가 없다')
    # 이벤트 트리거(원본): 입력칸 2개 분기, 버튼 1 분기(~41), 버튼 2 분기(42 else_try, 43 번호 + 1, 44 비교, 45~58 값 바꾸기, 59 화면 닫기), 60 end_try
    k2 = h[0] + 2; t2 = pb[k2].split(); e, end2 = parse_block(t2, 1)
    if (float(t2[0]) != -62.0 or end2 != len(t2) or len(e) != 61 or [name.get(x[0]) for x in e[42:45]] != ['else_try_begin', 'val_add', 'eq'] or name.get(e[60][0]) != 'end_try'
            or name.get(e[59][0]) != 'presentation_set_duration' or e[59][1] != [0] or e[59] != e[41] or e[43] != e[9] or e[43][1][1:] != [1] or e[44][1] != [e[0][1][0], e[43][1][0]]):
        raise PortError(f'{VASSAL_PRSNT}: 이벤트 트리거 구조가 예상(PoP 3.9.5 원본)과 다르다')
    event = e[:60] + e[42:45] + e[59:60] + e[60:]
    r0, rq = o[3][1][0], tg('reg', VASSAL_REG); q = [o[i][1][1] for i in (3, 7, 63, 67)]
    at = lambda ov, x, y: [op('position_set_x', 1, x), op('position_set_y', 1, y), op('overlay_set_position', ov, 1)]      # noqa: E731
    B = VASSAL_BTN
    button = lambda qs, x: [op('create_game_button_overlay', r0, qs), op('position_set_x', 1, B['w']), op('position_set_y', 1, B['h']),      # noqa: E731
                            op('overlay_set_size', r0, 1), *at(r0, x, B['y'])]
    load = (o[0:3] + frame_ops(mesh, VASSAL_ICON)
            + [op('create_text_overlay', r0, q[1], TF_CENTER), *at(r0, *TITLE_POS)]
            + [op('assign', rq, 0), op('create_text_overlay', r0, q[0], TF_CENTER), *at(r0, 500, VASSAL_Y['m_prompt'])]
            + [op('assign', rq, 1), op('create_text_overlay', r0, q[0], TF_CENTER), *at(r0, 500, VASSAL_Y['f_prompt'])]
            + o[11:13] + at(o[12][1][0], 400, VASSAL_Y['m_box']) + o[16:39] + at(o[38][1][0], 400, VASSAL_Y['f_box']) + o[42:63]
            + button(q[2], B['x'][0]) + button(q[3], B['x'][1]) + [op('overlay_set_color', r0, RED)]
            + button(tg('qstr', N['qstr'].index(VASSAL_CLOSE)), B['x'][2]) + o[71:72])
    pb[k] = f'{t[0]}  ' + ' '.join(block_tokens(load)) + ' '
    pb[k2] = f'{t2[0]}  ' + ' '.join(block_tokens(event)) + ' '
    write_lines(os.path.join(out, 'presentations.txt'), pb + [''] * max(pt, 1))
    return dict(prsnt=VASSAL_PRSNT, ops=(len(o), len(load)), event=(len(e), len(event)), icon=f'mesh_ic_{VASSAL_ICON}' in mesh)
