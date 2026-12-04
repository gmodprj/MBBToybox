"""Pendor Tweaks 생성기(빌드 11단계, docs/pendor-tweaks-design.md). 10단계 출력 모듈의 txt에 설정 틀을 붙인다.

사용: py -I -X utf8 ptw_tweaks.py <입력 모듈> <출력 폴더> [--select <목록 파일|키,키|none>] [--catalog <tweaks.json>]
                                   [--layout <tweaks_layout.json>] [--update-layout] [--log <로그 json>]

- 고른 설정이 없으면 입력 txt를 그대로 복사한다(항등).
- 변수: 설정마다 ptw_<키>(값)와 ptw_ui_<키>(화면 숫자 상자 번호), 공용 ptw_cfg_version·ptw_ui_open·ptw_ui_done·ptw_ui_reset.
  전역 변수는 세이브에 번호로 저장된다. 그래서
    1) 입력 변수 수가 배치 목록의 base보다 작으면 ptw_pad_<n>으로 base까지 채운다(10단계 pandol 변수가 늘어날 자리, 처음 64칸).
    2) 그 뒤에 배치 목록(vars) 순서대로 넣는다. 이 목록은 2026-11-28부터 늘리지 않는다: 끝에 더하면 14단계 표식 pf_var_layout_v2의 번호가 밀려
       기존 세이브에서 변수 이전이 다시 돌고, 새 변수가 옛 표식 값 1을 읽는다.
    3) 그 뒤에 생긴 새 변수(pad_vars)는 base 바로 앞의 채움 칸을 뒤에서부터 쓴다(k번째 = base-1-k). 세이브에서 늘 0이던 칸이라
       다른 번호가 바뀌지 않고 기본값으로 시작한다. 새 변수는 목록 끝에만 더한다(--update-layout으로 목록 저장).
  입력 변수 수가 base를 넘으면 기존 세이브의 ptw_ 값이 밀리므로 중단한다.
- 값의 뜻: 저장 0은 '설정 안 함'으로 보고 ptw_validate가 기본값으로 바꾼다. 그 뒤 범위(min~max)로 자른다.
  ptw_validate는 game_start(새 게임)와 wse_savegame_loaded(로드마다) 끝에서 부른다.
- 화면 prsnt_ptw_settings: 묶음 제목 + 설정마다 '이름(기본·범위·적용 시점)' + 숫자 상자. 아래에 '기본값으로'·'완료'.
  숫자 상자는 네 자리까지만 보이므로 범위가 -999~9999를 벗어나는 설정은 글자 상자로 만든다(최종 검수 PTW-C01, OSO 수치 입력과 같은 방식).
  진입은 모드 옵션 화면(prsnt_mod_options) 아래쪽 버튼. 캠프 메뉴는 바꾸지 않는다.
- 기존 레코드는 game_start·wse_savegame_loaded(끝에 호출 1개), prsnt_mod_options(버튼 연산),
  훅(result)이 있는 설정의 엔진 콜백(마지막 'set_trigger_result reg0' 앞에 reg0 보정 블록)만 바뀐다.
- 게임 Modules 아래로는 출력하지 않는다.
"""
import argparse
import json
import os
import re
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from wbfmt import read_lines, write_lines, load_names, parse_block, block_tokens, TAG_SHIFT  # noqa: E402
from port_items import OPC, split_tail, PortError  # noqa: E402
from pf_settings import txt, font_ok  # noqa: E402
from port_items import KINDS  # noqa: E402
from pf_hooks import assemble  # noqa: E402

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
BOX_MIN, BOX_MAX = -999, 9999    # 숫자 상자가 잘리지 않고 보여 주는 값(네 자리). 이 밖의 값이 들어갈 수 있는 설정은 글자 상자
TEXT_BOX_W, TEXT_BOX_H = 100, 900     # 글자 상자 너비, 높이 배율(docs/oso/OSO_10_UI_UX.md 2절 '숫자 입력')


def wide(s):
    """숫자 상자에 다 보이지 않는 값이 들어갈 수 있는 설정(최종 검수 PTW-C01)."""
    return s['max'] > BOX_MAX or s['min'] < BOX_MIN


def tg(kind, i):
    return (TAG[kind] << TAG_SHIFT) | i


def op(name, *args):
    if name not in OPC:
        raise PortError(f'연산 이름 없음 {name}')
    return [OPC[name], list(args)]


REG0 = TAG['reg'] << TAG_SHIFT


def correction(s, hk, v, target=None, cond=()):
    """target(기본 reg0)을 설정 값 v로 보정하는 try 블록. pct는 저장 0(WSE2 로드 훅 없이 읽힌 옛 세이브)이면 건드리지 않는다.
    hk의 positive_only면 양수일 때만, cond(조건 연산)가 있으면 그 조건이 맞을 때만 보정한다."""
    target = REG0 if target is None else target
    body = list(cond)
    if hk.get('positive_only'):
        body.append(op('gt', target, 0))
    if s['kind'] == 'pct':
        body += [op('gt', v, 0), op('val_mul', target, v), op('val_div', target, 100)]
    elif s['kind'] == 'add':
        body += [op('val_add', target, v)] + ([op('val_max', target, hk['floor'])] if 'floor' in hk else [])
    else:
        raise PortError(f'{s["key"]}: 모르는 종류 {s["kind"]}')
    return [op('try_begin')] + body + [op('end_try')]


# ---- 시간 추적(ptw_tick): 매시간 플레이어 부대의 경험치·숙련도·레벨 변화를 재서 설정 배율·가감만큼 더 준다.
# 병종 슬롯 180~189(상수 사용처 없음, 2026-11-24 slot_usage 확인)에 마지막 값+1을 둔다(0 = 아직 기준 없음).
SLOT_XP, SLOT_LEVEL, SLOT_PROF0, SLOT_PROF_PTS = 180, 181, 182, 189
TICK_KEYS = ('player_xp_pct', 'hero_xp_pct', 'troop_xp_pct', 'prof_pct', 'attr_points_add', 'skill_points_add', 'weapon_points_add')
TICK_TRIGGER = 2          # 간격 1시간, 훈련장 위치 한 번 고정하는 트리거(조건이 try 안이라 매시간 끝까지 돈다)
TICK_EXPECT_OPS = ['try_begin', 'eq training_ground_position_changed 0']


def _scale(delta, pct, out):
    """out = delta*(pct-100)/100 (pct가 0이거나 100이면 실패해 블록을 건너뛴다)"""
    return [f'gt {pct} 0', f'!eq {pct} 100', f'store_sub {out} {pct} 100', f'val_mul {out} {delta}', f'val_div {out} 100']


def _points(get, set_, key):
    return ['try_begin', f'!eq ptw_{key} 0', f'{get} :l8 :l2', f'store_mul :l7 :l5 ptw_{key}', 'val_add :l8 :l7', 'val_max :l8 0',
            f'{set_} :l2 :l8', 'end_try']


TICK_OPS = (
    ['party_get_num_companion_stacks :l0 p_main_party', 'try_for_range :l1 0 :l0', 'party_stack_get_troop_id :l2 p_main_party :l1',
     'try_begin', 'troop_is_hero :l2',
     # 경험치(영웅): 플레이어와 동료를 따로
     'troop_get_xp :l3 :l2',
     'try_begin', 'eq :l2 trp_player', 'assign :l6 ptw_player_xp_pct', 'else_try_begin', 'assign :l6 ptw_hero_xp_pct', 'end_try',
     f'troop_get_slot :l4 :l2 {SLOT_XP}',
     'try_begin', 'gt :l4 0', 'val_sub :l4 1', 'store_sub :l5 :l3 :l4', 'gt :l5 0']
    + _scale(':l5', ':l6', ':l7')
    + ['add_xp_to_troop :l7 :l2', 'troop_get_xp :l3 :l2', 'end_try',
       'store_add :l8 :l3 1', f'troop_set_slot :l2 {SLOT_XP} :l8',
       # 레벨당 포인트: 오른 레벨 수 x 가감
       # :l15 = 이번 추적에서 레벨이 오른 것을 감지했는가(아래 숙련도 판정에 쓴다)
       'store_character_level :l10 :l2', f'troop_get_slot :l4 :l2 {SLOT_LEVEL}', 'assign :l15 0',
       'try_begin', 'gt :l4 0', 'val_sub :l4 1', 'store_sub :l5 :l10 :l4', 'gt :l5 0', 'assign :l15 1']
    + _points('troop_get_attribute_points', 'troop_set_attribute_points', 'attr_points_add')
    + _points('troop_get_skill_points', 'troop_set_skill_points', 'skill_points_add')
    + _points('troop_get_proficiency_points', 'troop_set_proficiency_points', 'weapon_points_add')
    + ['end_try', 'store_add :l8 :l10 1', f'troop_set_slot :l2 {SLOT_LEVEL} :l8',
       # 숙련도: 직전 시간에 미사용 숙련 포인트를 썼으면(캐릭터 화면 배분) 이번에는 보정하지 않고 기준만 새로 잡는다.
       # 레벨이 오른 시간도 같다(최종 검수 PTW-C04): 그때 받은 포인트를 바로 쓰면 포인트가 기준 아래로 내려가지 않아 위 판정이 서지 않는다
       'troop_get_proficiency_points :l11 :l2', f'troop_get_slot :l12 :l2 {SLOT_PROF_PTS}', 'assign :l13 1',
       'try_begin', 'gt :l12 0', 'val_sub :l12 1', '!ge :l11 :l12', 'assign :l13 0', 'end_try',
       'try_begin', 'eq :l15 1', 'assign :l13 0', 'end_try',
       'try_for_range :l9 0 7', 'store_proficiency_level :l3 :l2 :l9', f'store_add :l14 :l9 {SLOT_PROF0}', 'troop_get_slot :l4 :l2 :l14',
       'try_begin', 'gt :l4 0', 'eq :l13 1', 'val_sub :l4 1', 'store_sub :l5 :l3 :l4', 'gt :l5 0']
    + _scale(':l5', 'ptw_prof_pct', ':l7')
    + ['troop_raise_proficiency_linear :l2 :l9 :l7', 'store_proficiency_level :l3 :l2 :l9', 'end_try',
       'store_add :l8 :l3 1', 'troop_set_slot :l2 :l14 :l8', 'end_try',
       'troop_get_proficiency_points :l11 :l2', 'store_add :l8 :l11 1', f'troop_set_slot :l2 {SLOT_PROF_PTS} :l8',
       # 경험치(일반 병종): 스택 경험치
       'else_try_begin', 'party_stack_get_experience :l3 p_main_party :l1', f'troop_get_slot :l4 :l2 {SLOT_XP}',
       'try_begin', 'gt :l4 0', 'val_sub :l4 1', 'store_sub :l5 :l3 :l4', 'gt :l5 0']
    + _scale(':l5', 'ptw_troop_xp_pct', ':l7')
    + ['party_add_xp_to_stack p_main_party :l1 :l7', 'party_stack_get_experience :l3 p_main_party :l1', 'end_try',
       'store_add :l8 :l3 1', f'troop_set_slot :l2 {SLOT_XP} :l8',
       'end_try', 'end_try']
)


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
        if s['default'] != 0 and s['min'] <= 0 <= s['max']:      # val·add도 같다(최종 검수 PTW-C09): 0을 저장하면 ptw_validate가 기본값으로 바꾼다
            raise PortError(f'{s["key"]}: 기본값이 0이 아닌 설정의 범위에 0이 들어 있다(저장 0 = 기본값이라 0을 고를 수 없다)')
    return S


SKILL_MAX_LIMIT = 15      # troops.txt가 스킬을 4비트씩 묶어 저장(정수 하나에 8개) — 엔진 저장 한계
BUILD_DEFAULT = dict(skill_max=10, attribute_required_per_skill_level=3)
# 전투 규모 상한(module.ini battle_size_max)은 두지 않는다: WSE2 옵션 화면은 이 값과 무관하게 9100까지 허용(2026-11-26 실측)


def load_build(p):
    """tweaks.json의 build(로드 때 읽히는 값: skills.txt 최대 레벨, module.ini 스킬당 필요 속성). 없으면 원본 값."""
    with open(p, encoding='utf-8') as f:
        b = dict(BUILD_DEFAULT, **json.load(f).get('build', {}))
    if not 1 <= b['skill_max'] <= SKILL_MAX_LIMIT:
        raise PortError(f'build.skill_max {b["skill_max"]}: 1~{SKILL_MAX_LIMIT}(엔진 저장 한계)')
    if not 1 <= b['attribute_required_per_skill_level'] <= 20:
        raise PortError('build.attribute_required_per_skill_level: 1~20')
    return b


def apply_build(src, out, b):
    """skills.txt 각 스킬(예약 스킬 제외)의 최대 레벨, module.ini의 attribute_required_per_skill_level을 b 값으로 쓴다."""
    log = {}
    L = read_lines(os.path.join(out, 'skills.txt')); n = 0
    for i, x in enumerate(L):
        t = x.split(' ')
        if t and t[0].startswith('skl_') and not t[0].startswith('skl_reserved') and len(t) >= 5:
            if t[3] != str(b['skill_max']):
                t[3] = str(b['skill_max']); L[i] = ' '.join(t); n += 1
    write_lines(os.path.join(out, 'skills.txt'), L); log['skills_changed'] = n
    ini = os.path.join(src, 'module.ini')
    if os.path.exists(ini):
        with open(ini, 'rb') as f:
            raw = f.read().decode('utf-8', 'surrogateescape')
        for key in ('attribute_required_per_skill_level',):
            raw, k = re.subn(rf'(?m)^({key}\s*=\s*)\d+', lambda m: m.group(1) + str(b[key]), raw)
            if k != 1:
                raise PortError(f'module.ini의 {key} 줄 {k}개(1개여야 함)')
        new = raw
        with open(os.path.join(out, 'module.ini'), 'wb') as f:
            f.write(new.encode('utf-8', 'surrogateescape'))
        log['module_ini'] = 'written'
    else:
        log['module_ini'] = 'skip(입력에 없음)'
    return log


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


def build(src, out, keys, catalog, layout=None, build_cfg=None):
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
    bcfg = build_cfg or dict(BUILD_DEFAULT)
    build_log = apply_build(src, out, bcfg)

    # ---- 변수(배치 고정)
    n_in = len(N['var'])
    lay = layout or dict(base=n_in + PAD, vars=[])
    pv = list(lay.get('pad_vars', []))
    if layout:                             # 배치가 있으면 새 변수는 채움 칸에(vars는 늘리지 않는다)
        pv += [v for v in var_list(keys) if v not in lay['vars'] and v not in pv]
    if n_in + len(pv) > lay['base']:
        raise PortError(f'입력 변수 {n_in}개와 채움 칸 변수 {len(pv)}개가 배치 base {lay["base"]}를 넘는다. 기존 세이브의 ptw_ 값이 밀린다 — 배치를 새로 정하기 전 확인')
    pads = [f'ptw_pad_{i}' for i in range(lay['base'] - n_in - len(pv))] + pv[::-1]
    order = list(lay['vars']) + [v for v in var_list(keys) if v not in lay['vars'] and v not in pv]
    L = read_lines(os.path.join(out, 'variables.txt')); body, tail = split_tail(L)
    write_lines(os.path.join(out, 'variables.txt'), body + pads + order + [''] * max(tail, 1))
    V = {n: i for i, n in enumerate(N['var'] + pads + order)}
    var = lambda n: tg('var', V[n])

    # ---- 빠른 문자열
    texts = [('ptw_title', '{!}Pendor Tweaks 설정'),
             ('ptw_note', '{!}저장 0은 기본값(원본 동작)입니다.'),
             ('ptw_open', '{!}Pendor Tweaks'), ('ptw_reset', '{!}기본값으로')]
    cats = []
    for s in sets:
        if s['cat'] not in cats:
            cats.append(s['cat'])
    texts += [(f'ptw_cat_{j}', '{!}' + c) for j, c in enumerate(cats)]
    texts += [(f'ptw_{s["key"]}', '{!}' + label(s)) for s in sets]
    info = [f'스킬 최대 레벨 {bcfg["skill_max"]} (원본 10, 엔진 저장 한계 15). 무기 숙련도 상한은 무기 숙련 스킬 레벨에 따라 60 + 40 x 레벨',
            f'스킬 1레벨당 필요 속성 {bcfg["attribute_required_per_skill_level"]} (원본 3). 속성은 엔진 상한 없음',
            '전투 규모(한 번에 투입하는 병사 수)는 게임 옵션의 Battle Size에서 바꿉니다(WSE2에서 9100까지)',
            '스킬 최대 레벨과 필요 속성은 게임을 불러올 때 읽는 값이라 tweaks.json의 build를 고쳐 다시 빌드해야 바뀝니다']
    texts += [('ptw_info_head', '{!}최대값(빌드 설정)')] + [(f'ptw_info_{j}', '{!}' + t) for j, t in enumerate(info)]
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
    # 기호 연산 조립기(대상 이름표 + 새 변수)
    amod = type('M', (), {})(); amod.kinds = dict(KINDS); amod.N = dict(N); amod.N['var'] = N['var'] + pads + order
    asm = lambda lines, where: assemble(lines, amod, where)

    def script_ops(name, where):
        h = [i for i, x in enumerate(sb) if x == f'{name} -1']
        if len(h) != 1:
            raise PortError(f'{where}: 스크립트 {name} 위치 {len(h)}개(1개여야 함)')
        t = sb[h[0] + 1].split(); ops, end = parse_block(t, 0)
        if end != len(t):
            raise PortError(f'{name}: 연산 줄 구조가 예상과 다르다')
        return h[0] + 1, ops

    # 메뉴(자기 조건 블록) 편집: 메뉴 하나가 한 줄
    ML = read_lines(os.path.join(out, 'menus.txt')); menus_changed = False

    def menu_ops(name, w):
        h = [i for i, x in enumerate(ML) if x.split()[:1] == [name]]
        if len(h) != 1:
            raise PortError(f'{w}: 메뉴 {name} 위치 {len(h)}개(1개여야 함)')
        t = ML[h[0]].split(); ops, end = parse_block(t, 4)
        return h[0], t, end, ops

    # Presentation 트리거 편집(예: 주간 예산 보고서). 'prsnt' 이름과 'trigger'(기본 -60 = 화면을 그릴 때)
    PLs = read_lines(os.path.join(out, 'presentations.txt')); prsnt_changed = False

    def prsnt_ops(name, trig, w):
        h = [i for i, x in enumerate(PLs) if x.split()[:1] == [name]]
        if len(h) != 1:
            raise PortError(f'{w}: Presentation {name} 위치 {len(h)}개(1개여야 함)')
        nt = int(PLs[h[0]].split()[3])
        k = [j for j in range(h[0] + 1, h[0] + 1 + nt) if float(PLs[j].split()[0]) == float(trig)]
        if len(k) != 1:
            raise PortError(f'{w}: {name}의 트리거 {trig} {len(k)}개(1개여야 함)')
        t = PLs[k[0]].split(); ops, end = parse_block(t, 1)
        if end != len(t):
            raise PortError(f'{w}: {name} 트리거 구조가 예상과 다르다')
        return k[0], t[0], ops

    # 단순 트리거 편집: 번호가 아니라 식별 연산('simple')을 가진 트리거가 하나뿐인지로 찾고 간격('interval')을 확인한다
    STL = read_lines(os.path.join(out, 'simple_triggers.txt')); simple_changed = False

    def simple_ops(hk, w):
        ident = asm([hk['simple']], w)[0]; found = []
        for k in range(2, 2 + int(STL[1].strip())):
            t = STL[k].split(); ops, end = parse_block(t, 1)
            if end != len(t):
                raise PortError(f'{w}: 단순 트리거 #{k - 2} 구조가 예상과 다르다')
            if ident in ops:
                found.append((k, t[0], ops))
        if len(found) != 1:
            raise PortError(f'{w}: "{hk["simple"]}"을 가진 단순 트리거 {len(found)}개(1개여야 함)')
        k, iv, ops = found[0]
        if float(iv) != float(hk['interval']):
            raise PortError(f'{w}: 단순 트리거 #{k - 2}의 간격 {iv}이 {hk["interval"]}과 다르다')
        return k, iv, ops

    # 설정별 훅: result(콜백 결과 reg0) / param(인수를 읽은 직후 그 지역 변수) / before·after(지정 연산 직전·직후 그 인수)
    # 대상은 script, menu(메뉴 자기 조건 블록), prsnt(Presentation 트리거) 또는 simple(단순 트리거)
    results = []
    tick_keys = []
    for s in sets:
        for hno, hk in enumerate(s.get('hooks', [])):
            w = f'{s["key"]}:{hk["type"]}'
            if hk['type'] == 'tick':
                tick_keys.append(s['key']); continue
            if 'menu' in hk:
                tgt = f'menu:{hk["menu"]}'; mline, mt, mend, ops = menu_ops(hk['menu'], w)
            elif 'prsnt' in hk:
                tgt = f'prsnt:{hk["prsnt"]}'; pline, piv, ops = prsnt_ops(hk['prsnt'], hk.get('trigger', -60), w)
            elif 'simple' in hk:
                sline, siv, ops = simple_ops(hk, w); tgt = f'simple:{sline - 2}'
            else:
                tgt = f'script:{hk["script"]}'; line, ops = script_ops(hk['script'], w)
            if hk['type'] in ('result', 'param') and ('menu' in hk or 'prsnt' in hk or 'simple' in hk):
                raise PortError(f'{w}: 메뉴·Presentation·단순 트리거에는 before·after만 쓴다')
            if 'simple' in hk and not hk.get('custom'):
                raise PortError(f'{w}: 단순 트리거 훅에는 custom이 필요하다')
            if hk['type'] == 'after':
                want = asm([hk['op']], w)[0]
                at = [i for i, o in enumerate(ops) if o == want]
                if len(at) != 1:
                    raise PortError(f'{w}: 기준 연산 "{hk["op"]}" {len(at)}개(1개여야 함)')
                target = ops[at[0]][1][hk['arg']] if 'arg' in hk else None; at = at[0] + 1
                if target is not None and target >> TAG_SHIFT not in (TAG['local'], TAG['var']):
                    raise PortError(f'{w}: 보정 대상이 지역·전역 변수가 아니다')
            elif hk['type'] == 'result':
                at = [i for i, o in enumerate(ops) if o == op('set_trigger_result', REG0)]
                if at != [len(ops) - 1]:
                    raise PortError(f'{w}: set_trigger_result reg0가 마지막 하나가 아니다({at}/{len(ops)})')
                at, target = at[0], REG0
            elif hk['type'] == 'param':
                n = hk['param']; at = []
                for i, (opc, args) in enumerate(ops):
                    if (opc == OPC.get(f'store_script_param_{n}') or (opc == OPC['store_script_param'] and args[1:] == [n])) \
                            and args[0] >> TAG_SHIFT == TAG['local']:
                        at.append(i)
                if len(at) != 1:
                    raise PortError(f'{w}: 인수 {n}을 읽는 연산 {len(at)}개(1개여야 함)')
                target = ops[at[0]][1][0]; at = at[0] + 1
            elif hk['type'] == 'before':
                want = asm([hk['op']], w)[0]
                at = [i for i, o in enumerate(ops) if o == want]
                if len(at) != 1:
                    raise PortError(f'{w}: 기준 연산 "{hk["op"]}" {len(at)}개(1개여야 함)')
                at = at[0]; target = ops[at][1][hk['arg']] if 'arg' in hk else None
                if target is not None and target >> TAG_SHIFT not in (TAG['local'], TAG['var']):
                    raise PortError(f'{w}: 보정 대상이 지역·전역 변수가 아니다')
            else:
                raise PortError(f'{w}: 모르는 훅 종류')
            cond = asm(hk['when'], w) if hk.get('when') else []
            if hk.get('custom'):
                # 직접 쓴 보정 연산($V = 이 설정 변수). 원래 상수를 설정 값으로 바꾸는 데 쓴다
                blk = [op('try_begin')] + cond + asm([x.replace('$V', f'ptw_{s["key"]}') for x in hk['custom']], w) + [op('end_try')]
            else:
                if target is None:
                    raise PortError(f'{w}: arg 또는 custom이 필요하다')
                blk = correction(s, hk, var(f'ptw_{s["key"]}'), target, cond)
            ops[at:at] = blk
            if 'menu' in hk:
                ML[mline] = ' '.join(mt[:4] + block_tokens(ops) + mt[mend:]) + ' '; menus_changed = True
            elif 'prsnt' in hk:
                PLs[pline] = f'{piv}  ' + ' '.join(block_tokens(ops)) + ' '; prsnt_changed = True
            elif 'simple' in hk:
                STL[sline] = f'{siv}  ' + ' '.join(block_tokens(ops)) + ' '; simple_changed = True
            else:
                sb[line] = ops_line(ops)
            results.append(dict(key=s['key'], target=tgt, script=hk.get('script') or hk.get('menu') or hk.get('prsnt') or tgt,
                                type=hk['type'], at=at, n=len(blk), hook=hno))
    if menus_changed:
        write_lines(os.path.join(out, 'menus.txt'), ML)
    if prsnt_changed:
        write_lines(os.path.join(out, 'presentations.txt'), PLs)
    if simple_changed:                       # 시간 추적(아래)이 같은 파일을 다시 읽으므로 먼저 쓴다
        write_lines(os.path.join(out, 'simple_triggers.txt'), STL)
    new_scripts = list(NEW_SCRIPTS)
    tick = None
    if tick_keys:
        miss = [k for k in TICK_KEYS if k not in keys]
        if miss:
            raise PortError(f'시간 추적 설정은 함께 골라야 한다. 빠진 키: {miss}')
        tick = asm(TICK_OPS, 'ptw_tick'); new_scripts.append('ptw_tick')
    sb[1] = sb[1].replace(sb[1].strip(), str(nsc + len(new_scripts)))
    sb += ['ptw_validate -1', ops_line(validate), 'ptw_reset -1', ops_line(reset)]
    if tick:
        sb += ['ptw_tick -1', ops_line(tick)]
    write_lines(os.path.join(out, 'scripts.txt'), sb + [''] * max(st, 1))
    # 시간 추적: 매시간 단순 트리거 하나의 맨 앞에서 ptw_tick을 부른다(새 단순 트리거를 만들지 않아 세이브 배치 불변)
    tick_hook = None
    if tick:
        TL = read_lines(os.path.join(out, 'simple_triggers.txt')); tb, tt = split_tail(TL)
        k = 2 + TICK_TRIGGER; t = tb[k].split(); iv = t[0]; ops, end = parse_block(t, 1)
        if end != len(t) or float(iv) != 1.0:
            raise PortError(f'단순 트리거 #{TICK_TRIGGER} 구조·간격이 예상과 다르다({iv})')
        if ops[:len(TICK_EXPECT_OPS)] != asm(TICK_EXPECT_OPS, 'tick 기준'):
            raise PortError(f'단순 트리거 #{TICK_TRIGGER}의 시작 연산이 예상과 다르다')
        ops[0:0] = [op('call_script', tg('script', nsc + new_scripts.index('ptw_tick')))]
        tb[k] = f'{iv}  ' + ' '.join(block_tokens(ops)) + ' '
        write_lines(os.path.join(out, 'simple_triggers.txt'), tb + [''] * max(tt, 1))
        tick_hook = dict(trigger=TICK_TRIGGER, keys=tick_keys, slots=f'{SLOT_XP}~{SLOT_PROF_PTS}')

    # ---- 화면
    mesh = {n: i for i, n in enumerate(x.split()[0] for x in read_lines(os.path.join(out, 'meshes.txt')) if x.startswith('mesh_'))}
    Sx = {n: i for i, n in enumerate(N['str'])}
    P = list(N['prsnt']); pid = len(P)
    r1, l0, l1, l2 = tg('reg', 1), tg('local', 0), tg('local', 1), tg('local', 2)
    if any(wide(s) for s in sets) and 'str_reg1' not in Sx:
        raise PortError('글자 상자에 쓸 str_reg1({reg1})이 입력 모듈에 없다')
    num_text = tg('str', Sx.get('str_reg1', 0))
    load = [op('presentation_set_duration', 999999), op('set_fixed_point_multiplier', 1000),
            op('create_text_overlay', r1, q['ptw_title'], TF_CENTER), op('position_set_x', 0, 500), op('position_set_y', 0, 685),
            op('overlay_set_position', r1, 0),
            op('create_text_overlay', r1, q['ptw_note'], TF_CENTER), op('position_set_x', 1, 800), op('position_set_y', 1, 800),
            op('overlay_set_size', r1, 1), op('position_set_x', 0, 500), op('position_set_y', 0, 660), op('overlay_set_position', r1, 0),
            op('str_clear', 0), op('create_text_overlay', r1, 0, TF_SCROLL), op('position_set_x', 1, 50), op('position_set_y', 1, 100),
            op('overlay_set_position', r1, 1), op('position_set_x', 1, 900), op('position_set_y', 1, 540), op('overlay_set_area_size', r1, 1),
            op('set_container_overlay', r1)]
    y = ROW_H * len(sets) + HEAD_H * (len(cats) + 1) + ROW_H * len(info) + 10
    for j, c in enumerate(cats):
        y -= HEAD_H
        load += [op('create_text_overlay', r1, q[f'ptw_cat_{j}'], TF_LEFT), op('position_set_x', 0, 20), op('position_set_y', 0, y),
                 op('overlay_set_position', r1, 0), op('overlay_set_color', r1, 0xFFDD8800)]
        for s in [s for s in sets if s['cat'] == c]:
            y -= ROW_H
            nb = var(f'ptw_ui_{s["key"]}')
            load += [op('create_text_overlay', r1, q[f'ptw_{s["key"]}'], TF_RIGHT), op('position_set_x', 1, 850), op('position_set_y', 1, 850),
                     op('overlay_set_size', r1, 1), op('position_set_x', 0, 680), op('position_set_y', 0, y), op('overlay_set_position', r1, 0)]
            if wide(s):      # 글자 상자: 지금 값을 글자로 넣는다(str_reg1 = '{reg1}')
                load += [op('create_simple_text_box_overlay', nb), op('position_set_x', 1, TEXT_BOX_W), op('position_set_y', 1, TEXT_BOX_H),
                         op('overlay_set_size', nb, 1), op('position_set_x', 0, 700), op('position_set_y', 0, y + 1), op('overlay_set_position', nb, 0),
                         op('assign', r1, var(f'ptw_{s["key"]}')), op('overlay_set_text', nb, num_text)]
            else:
                load += [op('create_number_box_overlay', nb, s['min'], s['max'] + 1),
                         op('position_set_x', 0, 700), op('position_set_y', 0, y), op('overlay_set_position', nb, 0),
                         op('overlay_set_val', nb, var(f'ptw_{s["key"]}'))]
    y -= HEAD_H
    load += [op('create_text_overlay', r1, q['ptw_info_head'], TF_LEFT), op('position_set_x', 0, 20), op('position_set_y', 0, y),
             op('overlay_set_position', r1, 0), op('overlay_set_color', r1, 0xFFDD8800)]
    for j in range(len(info)):
        y -= ROW_H
        load += [op('create_text_overlay', r1, q[f'ptw_info_{j}'], TF_LEFT), op('position_set_x', 1, 800), op('position_set_y', 1, 800),
                 op('overlay_set_size', r1, 1), op('position_set_x', 0, 40), op('position_set_y', 0, y), op('overlay_set_position', r1, 0)]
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
        v, nb = var(f'ptw_{s["key"]}'), var(f'ptw_ui_{s["key"]}')
        if wide(s):
            # 글자 상자 이벤트는 Enter나 바깥을 누를 때 오고 글자는 s0. 정수가 아니면 이전 값을 두고, 범위로 자른 뒤 상자 글자를 다시 쓴다
            ev += [op('try_begin'), op('eq', l0, nb), op('assign', l2, v),
                   op('try_begin'), op('str_is_integer', 0), op('str_to_num', l2, 0, 0), op('end_try'),
                   op('val_clamp', l2, s['min'], s['max'] + 1), op('assign', v, l2),
                   op('assign', r1, v), op('overlay_set_text', nb, num_text), op('end_try')]
        else:
            ev += [op('try_begin'), op('eq', l0, nb), op('assign', v, l1), op('end_try')]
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
    new_layout = dict(base=lay['base'], vars=order, **({'pad_vars': pv} if pv else {}))
    return dict(identity=False, settings=keys, pads=len(pads), var_base=lay['base'], new_vars=order,
                scripts=new_scripts, hooked_scripts=hooked, results=results, tick=tick_hook, prsnt=PRSNT, hooked_prsnt=HOOK_PRSNT,
                qstr=[f'qstr_{k}' for k, _ in texts], layout=new_layout, build=dict(bcfg, **build_log))


def main():
    a = argparse.ArgumentParser()
    a.add_argument('src'); a.add_argument('out')
    a.add_argument('--catalog', default=DEF_CATALOG); a.add_argument('--select', default=DEF_SELECT)
    a.add_argument('--layout', default=DEF_LAYOUT); a.add_argument('--log')
    a.add_argument('--update-layout', action='store_true', help='새 변수를 배치 고정 목록 끝에 더해 저장한다')
    o = a.parse_args()
    catalog = load_catalog(o.catalog); keys = read_select(o.select, catalog); bcfg = load_build(o.catalog)
    lay = load_layout(o.layout)
    try:
        log = build(o.src, o.out, keys, catalog, lay, bcfg)
    except PortError as e:
        print('중단:', e); sys.exit(1)
    if log['identity']:
        print('  고른 설정 없음: 항등 복사')
    else:
        print(f'  설정 {len(keys)}개, 채움 변수 {log["pads"]}개(base {log["var_base"]}), 변수 {len(log["new_vars"])}개, '
              f'스크립트 {len(log["scripts"])}개, 훅 {log["hooked_scripts"]} + {log["hooked_prsnt"]}, 결과 보정 {[r["script"] for r in log["results"]]}')
        if log['layout'] != lay:
            grown = lay is None or (log['layout']['base'] == lay['base'] and log['layout']['vars'] == lay['vars']
                                    and log['layout'].get('pad_vars', [])[:len(lay.get('pad_vars', []))] == lay.get('pad_vars', []))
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
