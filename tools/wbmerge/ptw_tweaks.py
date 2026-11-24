"""Pendor Tweaks 생성기(빌드 11단계, docs/pendor-tweaks-design.md). 10단계 출력 모듈의 txt에 설정 틀을 붙인다.

사용: py -I -X utf8 ptw_tweaks.py <입력 모듈> <출력 폴더> [--select <목록 파일|키,키|none>] [--catalog <tweaks.json>]
                                   [--layout <tweaks_layout.json>] [--update-layout] [--log <로그 json>]

- 고른 설정이 없으면 입력 txt를 그대로 복사한다(항등).
- 변수: 설정마다 ptw_<키>(값)와 ptw_ui_<키>(화면 숫자 상자 번호), 공용 ptw_cfg_version·ptw_ui_open·ptw_ui_done·ptw_ui_reset.
  전역 변수는 세이브에 번호로 저장된다. 그래서
    1) 입력 변수 수가 배치 목록의 base보다 작으면 ptw_pad_<n>으로 base까지 채운다(10단계 pandol 변수가 늘어날 자리, 처음 64칸).
    2) 그 뒤에 배치 목록(vars) 순서대로 넣고, 새 변수는 끝에만 더한다(--update-layout으로 목록 저장).
  입력 변수 수가 base를 넘으면 기존 세이브의 ptw_ 값이 밀리므로 중단한다.
- 값의 뜻: 저장 0은 '설정 안 함'으로 보고 ptw_validate가 기본값으로 바꾼다. 그 뒤 범위(min~max)로 자른다.
  ptw_validate는 game_start(새 게임)와 wse_savegame_loaded(로드마다) 끝에서 부른다.
- 화면 prsnt_ptw_settings: 묶음 제목 + 설정마다 '이름(기본·범위·적용 시점)' + 숫자 상자. 아래에 '기본값으로'·'완료'.
  진입은 모드 옵션 화면(prsnt_mod_options) 아래쪽 버튼. 캠프 메뉴는 바꾸지 않는다.
- 기존 레코드는 game_start·wse_savegame_loaded(끝에 호출 1개)와 prsnt_mod_options(버튼 연산)만 바뀐다.
- 게임 Modules 아래로는 출력하지 않는다.
"""
import argparse
import json
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from wbfmt import read_lines, write_lines, load_names, parse_block, block_tokens, TAG_SHIFT  # noqa: E402
from port_items import OPC, split_tail, PortError  # noqa: E402
from pf_settings import txt, font_ok  # noqa: E402

DEF_CATALOG = os.path.join(HERE, 'tweaks.json')
DEF_SELECT = os.path.join(HERE, 'tweaks_selected.txt')
DEF_LAYOUT = os.path.join(HERE, 'tweaks_layout.json')
PAD = 64
CFG_VERSION = 1
PRSNT, HOOK_PRSNT = 'prsnt_ptw_settings', 'prsnt_mod_options'
HOOK_SCRIPTS = ('game_start', 'wse_savegame_loaded')
NEW_SCRIPTS = ('ptw_validate', 'ptw_reset')
COMMON_VARS = ('ptw_cfg_version', 'ptw_ui_open', 'ptw_ui_done', 'ptw_ui_reset')
TAG = dict(reg=1, var=2, str=3, local=17, mesh=20, prsnt=21, qstr=22, script=13)
TF_CENTER, TF_LEFT, TF_RIGHT, TF_SCROLL = 16, 0, 8, 8192
ROW_H, HEAD_H = 34, 30
BUTTON_X, BUTTON_Y = 800, 24     # 모드 옵션: 'pandol 기능'(200, 24), '완료'(500, 24)


def tg(kind, i):
    return (TAG[kind] << TAG_SHIFT) | i


def op(name, *args):
    if name not in OPC:
        raise PortError(f'연산 이름 없음 {name}')
    return [OPC[name], list(args)]


def ops_line(ops, iv=None):
    s = ' '.join(block_tokens(ops)) + ' '
    return f'{iv}  {s}' if iv is not None else ' ' + s


def load_catalog(p):
    with open(p, encoding='utf-8') as f:
        c = json.load(f)
    S = {s['key']: s for s in c['settings']}
    for s in S.values():
        if not (s['min'] <= s['default'] <= s['max']):
            raise PortError(f'{s["key"]}: 기본값이 범위 밖')
        if s['kind'] == 'pct' and s['min'] <= 0:
            raise PortError(f'{s["key"]}: 배율의 최솟값은 1 이상이어야 한다(저장 0 = 기본값)')
    return S


def read_select(spec, catalog):
    if spec == 'none':
        return []
    if os.path.exists(spec):
        with open(spec, encoding='utf-8') as f:
            keys = [ln.split('#', 1)[0].strip() for ln in f]
    else:
        keys = [k.strip() for k in spec.split(',')]
    keys = [k for k in keys if k]
    bad = [k for k in keys if k not in catalog]
    if bad:
        raise PortError(f'tweaks.json에 없는 키: {bad}')
    return keys


def load_layout(p):
    if p and os.path.exists(p):
        with open(p, encoding='utf-8') as f:
            return json.load(f)
    return None


def var_list(keys):
    want = list(COMMON_VARS)
    for k in keys:
        want += [f'ptw_{k}', f'ptw_ui_{k}']
    return want


def label(s):
    rng = f'{s["min"]}~{s["max"]}'
    t = f'{s["name"]} (기본 {s["default"]}, {rng}, {s["apply"]})'
    return t if s.get('hooks') else t + ' (미연결)'


def copy_txt(src, out):
    os.makedirs(out, exist_ok=True)
    for f in os.listdir(src):
        if f.endswith('.txt'):
            shutil.copyfile(os.path.join(src, f), os.path.join(out, f))


def build(src, out, keys, catalog, layout=None):
    """out에 txt 전체를 쓴다. 로그 dict를 돌려준다(새 배치 목록은 log['layout'])."""
    so, oo = os.path.normcase(os.path.abspath(src)), os.path.normcase(os.path.abspath(out))
    if oo == so or oo.startswith(so + os.sep) or os.sep + 'modules' + os.sep in oo:
        raise PortError(f'출력 폴더가 입력 안이거나 게임 Modules 아래다: {out}')
    copy_txt(src, out)
    if not keys:
        return dict(identity=True, settings=[], layout=layout)
    N = load_names(out)
    if any(v.startswith('ptw_') for v in N['var']) or PRSNT in N['prsnt']:
        raise PortError('이미 Pendor Tweaks가 적용된 입력이다')
    sets = [catalog[k] for k in keys]

    # ---- 변수(배치 고정)
    n_in = len(N['var'])
    lay = layout or dict(base=n_in + PAD, vars=[])
    if n_in > lay['base']:
        raise PortError(f'입력 변수 {n_in}개가 배치 base {lay["base"]}를 넘는다. 기존 세이브의 ptw_ 값이 밀린다 — 배치를 새로 정하기 전 확인')
    pads = [f'ptw_pad_{i}' for i in range(lay['base'] - n_in)]
    order = list(lay['vars']) + [v for v in var_list(keys) if v not in lay['vars']]
    L = read_lines(os.path.join(out, 'variables.txt')); body, tail = split_tail(L)
    write_lines(os.path.join(out, 'variables.txt'), body + pads + order + [''] * max(tail, 1))
    V = {n: i for i, n in enumerate(N['var'] + pads + order)}
    var = lambda n: tg('var', V[n])

    # ---- 빠른 문자열
    texts = [('ptw_title', '{!}Pendor Tweaks 설정'),
             ('ptw_note', '{!}저장 0은 기본값(원본 동작)입니다. (미연결)은 아직 게임 계산에 연결되지 않은 설정입니다.'),
             ('ptw_open', '{!}Pendor Tweaks'), ('ptw_reset', '{!}기본값으로')]
    cats = []
    for s in sets:
        if s['cat'] not in cats:
            cats.append(s['cat'])
    texts += [(f'ptw_cat_{j}', '{!}' + c) for j, c in enumerate(cats)]
    texts += [(f'ptw_{s["key"]}', '{!}' + label(s)) for s in sets]
    bad = [t for _, t in texts if not font_ok(t)]
    if bad:
        raise PortError(f'글꼴에 없는 문자: {bad}')
    Q = read_lines(os.path.join(out, 'quick_strings.txt')); qb, qt = split_tail(Q); qbase = int(qb[0].strip())
    q = {k: tg('qstr', qbase + j) for j, (k, _) in enumerate(texts)}
    qb[0] = qb[0].replace(qb[0].strip(), str(qbase + len(texts)))
    write_lines(os.path.join(out, 'quick_strings.txt'), qb + [f'qstr_{k} {txt(t)}' for k, t in texts] + [''] * max(qt, 1))

    # ---- 스크립트: ptw_validate, ptw_reset, 기존 두 곳 끝에 호출
    SL = read_lines(os.path.join(out, 'scripts.txt')); sb, st = split_tail(SL)
    nsc = int(sb[1].strip()); sid = {n: nsc + j for j, n in enumerate(NEW_SCRIPTS)}
    validate = []
    for s in sets:
        v = var(f'ptw_{s["key"]}')
        if s['default'] != 0:
            validate += [op('try_begin'), op('eq', v, 0), op('assign', v, s['default']), op('end_try')]
        validate += [op('val_clamp', v, s['min'], s['max'] + 1)]
    validate += [op('assign', var('ptw_cfg_version'), CFG_VERSION)]
    reset = [op('assign', var(f'ptw_{s["key"]}'), s['default']) for s in sets]
    hooked = []
    for name in HOOK_SCRIPTS:
        h = [i for i, x in enumerate(sb) if x == f'{name} -1']
        if len(h) != 1:
            raise PortError(f'스크립트 {name} 위치 {len(h)}개(1개여야 함)')
        t = sb[h[0] + 1].split(); ops, end = parse_block(t, 0)
        if end != len(t):
            raise PortError(f'{name}: 연산 줄 구조가 예상과 다르다')
        ops.append(op('call_script', tg('script', sid['ptw_validate'])))
        sb[h[0] + 1] = ops_line(ops); hooked.append(name)
    sb[1] = sb[1].replace(sb[1].strip(), str(nsc + len(NEW_SCRIPTS)))
    sb += ['ptw_validate -1', ops_line(validate), 'ptw_reset -1', ops_line(reset)]
    write_lines(os.path.join(out, 'scripts.txt'), sb + [''] * max(st, 1))

    # ---- 화면
    mesh = {n: i for i, n in enumerate(x.split()[0] for x in read_lines(os.path.join(out, 'meshes.txt')) if x.startswith('mesh_'))}
    Sx = {n: i for i, n in enumerate(N['str'])}
    P = list(N['prsnt']); pid = len(P)
    r1, l0, l1 = tg('reg', 1), tg('local', 0), tg('local', 1)
    load = [op('presentation_set_duration', 999999), op('set_fixed_point_multiplier', 1000),
            op('create_text_overlay', r1, q['ptw_title'], TF_CENTER), op('position_set_x', 0, 500), op('position_set_y', 0, 685),
            op('overlay_set_position', r1, 0),
            op('create_text_overlay', r1, q['ptw_note'], TF_CENTER), op('position_set_x', 1, 800), op('position_set_y', 1, 800),
            op('overlay_set_size', r1, 1), op('position_set_x', 0, 500), op('position_set_y', 0, 660), op('overlay_set_position', r1, 0),
            op('str_clear', 0), op('create_text_overlay', r1, 0, TF_SCROLL), op('position_set_x', 1, 50), op('position_set_y', 1, 100),
            op('overlay_set_position', r1, 1), op('position_set_x', 1, 900), op('position_set_y', 1, 540), op('overlay_set_area_size', r1, 1),
            op('set_container_overlay', r1)]
    y = ROW_H * len(sets) + HEAD_H * len(cats) + 10
    for j, c in enumerate(cats):
        y -= HEAD_H
        load += [op('create_text_overlay', r1, q[f'ptw_cat_{j}'], TF_LEFT), op('position_set_x', 0, 20), op('position_set_y', 0, y),
                 op('overlay_set_position', r1, 0), op('overlay_set_color', r1, 0xFFDD8800)]
        for s in [s for s in sets if s['cat'] == c]:
            y -= ROW_H
            nb = var(f'ptw_ui_{s["key"]}')
            load += [op('create_text_overlay', r1, q[f'ptw_{s["key"]}'], TF_RIGHT), op('position_set_x', 1, 850), op('position_set_y', 1, 850),
                     op('overlay_set_size', r1, 1), op('position_set_x', 0, 680), op('position_set_y', 0, y), op('overlay_set_position', r1, 0),
                     op('create_number_box_overlay', nb, s['min'], s['max'] + 1),
                     op('position_set_x', 0, 700), op('position_set_y', 0, y), op('overlay_set_position', nb, 0),
                     op('overlay_set_val', nb, var(f'ptw_{s["key"]}'))]
    done, rst = var('ptw_ui_done'), var('ptw_ui_reset')
    load += [op('set_container_overlay', -1),
             op('create_game_button_overlay', rst, q['ptw_reset']), op('position_set_x', 1, 250), op('position_set_y', 1, 24),
             op('overlay_set_position', rst, 1),
             op('create_game_button_overlay', done, tg('str', Sx['str_done'])), op('position_set_x', 1, 750), op('position_set_y', 1, 24),
             op('overlay_set_position', done, 1)]
    back = op('start_presentation', tg('prsnt', P.index(HOOK_PRSNT)))
    esc = [op('try_begin'), op('key_clicked', 1), back, op('end_try')]
    ev = [op('store_trigger_param_1', l0), op('store_trigger_param_2', l1)]
    for s in sets:
        ev += [op('try_begin'), op('eq', l0, var(f'ptw_ui_{s["key"]}')), op('assign', var(f'ptw_{s["key"]}'), l1), op('end_try')]
    ev += [op('try_begin'), op('eq', l0, rst), op('call_script', tg('script', sid['ptw_reset'])),
           op('start_presentation', tg('prsnt', pid)), op('end_try')]
    ev += [op('try_begin'), op('eq', l0, done), op('call_script', tg('script', sid['ptw_validate'])), back, op('end_try')]
    Pl = read_lines(os.path.join(out, 'presentations.txt')); pb, pt = split_tail(Pl)
    pb[1] = pb[1].replace(pb[1].strip(), str(pid + 1))
    pb += ['', f'{PRSNT} 0 {mesh["mesh_load_window"]} 3', ops_line(load, '-60.000000'), ops_line(esc, '-61.000000'), ops_line(ev, '-62.000000')]
    pb, _ = split_tail(pb)
    # 모드 옵션 화면에 버튼
    h = [i for i, x in enumerate(pb) if x.split()[:1] == [HOOK_PRSNT]]
    if len(h) != 1:
        raise PortError(f'{HOOK_PRSNT} 위치 {len(h)}개')
    h = h[0]; nt = int(pb[h].split()[3]); nh = 0; openv = var('ptw_ui_open')
    for k in range(h + 1, h + 1 + nt):
        t = pb[k].split(); iv = t[0]; ops, end = parse_block(t, 1)
        if end != len(t):
            raise PortError(f'{HOOK_PRSNT} 트리거 구조가 예상과 다르다')
        if float(iv) == -60.0:
            ops += [op('create_game_button_overlay', openv, q['ptw_open']), op('position_set_x', 1, BUTTON_X),
                    op('position_set_y', 1, BUTTON_Y), op('overlay_set_position', openv, 1)]
        elif float(iv) == -62.0:
            if [o[0] for o in ops[:2]] != [OPC['store_trigger_param_1'], OPC['store_trigger_param_2']] or ops[0][1] != [l0]:
                raise PortError(f'{HOOK_PRSNT} 이벤트 트리거 시작이 예상과 다르다')
            ops = ops[:2] + [op('try_begin'), op('eq', l0, openv), op('start_presentation', tg('prsnt', pid)), op('end_try')] + ops[2:]
        else:
            continue
        pb[k] = f'{iv}  ' + ' '.join(block_tokens(ops)) + ' '; nh += 1
    if nh != 2:
        raise PortError(f'{HOOK_PRSNT} 훅 위치 {nh}/2')
    write_lines(os.path.join(out, 'presentations.txt'), pb + [''] * max(pt, 1))
    new_layout = dict(base=lay['base'], vars=order)
    return dict(identity=False, settings=keys, pads=len(pads), var_base=lay['base'], new_vars=order,
                scripts=list(NEW_SCRIPTS), hooked_scripts=hooked, prsnt=PRSNT, hooked_prsnt=HOOK_PRSNT,
                qstr=[f'qstr_{k}' for k, _ in texts], layout=new_layout)


def main():
    a = argparse.ArgumentParser()
    a.add_argument('src'); a.add_argument('out')
    a.add_argument('--catalog', default=DEF_CATALOG); a.add_argument('--select', default=DEF_SELECT)
    a.add_argument('--layout', default=DEF_LAYOUT); a.add_argument('--log')
    a.add_argument('--update-layout', action='store_true', help='새 변수를 배치 고정 목록 끝에 더해 저장한다')
    o = a.parse_args()
    catalog = load_catalog(o.catalog); keys = read_select(o.select, catalog)
    lay = load_layout(o.layout)
    try:
        log = build(o.src, o.out, keys, catalog, lay)
    except PortError as e:
        print('중단:', e); sys.exit(1)
    if log['identity']:
        print('  고른 설정 없음: 항등 복사')
    else:
        print(f'  설정 {len(keys)}개, 채움 변수 {log["pads"]}개(base {log["var_base"]}), 변수 {len(log["new_vars"])}개, '
              f'스크립트 {len(log["scripts"])}개, 훅 {log["hooked_scripts"]} + {log["hooked_prsnt"]}')
        if log['layout'] != lay:
            grown = lay is None or (log['layout']['base'] == lay['base'] and log['layout']['vars'][:len(lay['vars'])] == lay['vars'])
            if o.update_layout and grown:
                with open(o.layout, 'w', encoding='utf-8') as f:
                    json.dump(log['layout'], f, ensure_ascii=False, indent=1); f.write('\n')
                print('  배치 고정 목록 갱신:', o.layout)
            else:
                print('  주의: 배치 고정 목록과 다름(--update-layout으로 저장). 세이브 호환을 위해 목록을 커밋할 것')
    if o.log:
        with open(o.log, 'w', encoding='utf-8') as f:
            json.dump(log, f, ensure_ascii=False, indent=1)


if __name__ == '__main__':
    main()
