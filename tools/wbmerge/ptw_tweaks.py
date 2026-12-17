"""Pendor Tweaks 생성기(빌드 11단계, docs/pendor-tweaks-design.md). 10단계 출력 모듈의 txt에 설정 틀을 붙인다.

사용: py -I -X utf8 ptw_tweaks.py <입력 모듈> <출력 폴더> [--select <목록 파일|키,키|none>] [--catalog <tweaks.json>]
                                   [--layout <tweaks_layout.json>] [--update-layout] [--log <로그 json>]

- 고른 설정이 없으면 입력 txt를 그대로 복사한다(항등).
- 변수: 설정마다 ptw_<키>(값)와 ptw_ui_<키>(화면 숫자 상자 번호), 공용 ptw_cfg_version·ptw_ui_open·ptw_ui_done·ptw_ui_reset.
  그 밖에(수정 지시서 5, extra_vars) ptw_lim(곱 한계를 담는 임시 변수), ptw_acc_<키>(carry 훅의 나머지 누적), ptw_tick_n(시간 추적 번호).
  전역 변수는 세이브에 번호로 저장된다. 그래서
    1) 입력 변수 수가 배치 목록의 base보다 작으면 ptw_pad_<n>으로 base까지 채운다(10단계 pandol 변수가 늘어날 자리, 처음 64칸).
    2) 그 뒤에 배치 목록(vars) 순서대로 넣는다. 이 목록은 2026-11-28부터 늘리지 않는다: 끝에 더하면 14단계 표식 pf_var_layout_v2의 번호가 밀려
       기존 세이브에서 변수 이전이 다시 돌고, 새 변수가 옛 표식 값 1을 읽는다.
    3) 그 뒤에 생긴 새 변수(pad_vars)는 base 바로 앞의 채움 칸을 뒤에서부터 쓴다(k번째 = base-1-k). 세이브에서 늘 0이던 칸이라
       다른 번호가 바뀌지 않고 기본값으로 시작한다. 새 변수는 목록 끝에만 더한다(--update-layout으로 목록 저장).
  입력 변수 수가 base를 넘으면 기존 세이브의 ptw_ 값이 밀리므로 중단한다.
- 값의 뜻: 저장 0은 '설정 안 함'으로 보고 ptw_validate가 기본값으로 바꾼다. 그 뒤 범위(min~max)로 자른다.
  ptw_validate는 game_start(새 게임)와 wse_savegame_loaded(로드마다) 끝에서 부른다.
- 화면 prsnt_ptw_settings: 묶음 제목 + 설정마다 '이름(기본·범위·적용 시점)' + 숫자 상자. 아래에 '기본값'·'완료'.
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
from pf_settings import txt, font_ok, frame_ops, text_w, TEXT_REAL, RED  # noqa: E402
from port_items import KINDS  # noqa: E402
from pf_hooks import assemble, wrap_locals, WRAP_LOCAL  # noqa: E402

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
ROW_H, HEAD_H = 34, 34           # 줄 간격은 하나로(최종 검수 DSN-27: 스크롤 영역 높이 = 줄 간격의 정수 배. 수정 지시서 7 추가 작업 DSN-60부터는 정수 배 - 14, 아래 AREA)
# 모드 옵션(089)의 버튼: 'Pendor 기능'(200, 24)·'완료'(500, 24)는 크기를 정하지 않은 게임 버튼(138 x 41, y 22~63).
# 'Pendor Tweaks'는 그 폭에서 글자가 줄어들므로(캡처 089) 높이는 같게 두고 폭만 넓힌다: [675, 925] x [22, 63]
# 수정 지시서 7 DSN-59: 폭 216에서는 P와 s가 버튼 안쪽 테두리에 닿아 250으로 넓혔다(글 좌우 여백 13.0 -> 26.3. 완료 버튼 431~569, 화면 오른쪽 끝과 겹치지 않는다)
BUTTON_X, BUTTON_Y, BUTTON_W, BUTTON_H = 800, 22, 250, 41
TITLE_POS, TITLE_ICON = (500, 690), 'settings'
VIEW_ROWS = 13
# 수정 지시서 7 추가 작업 DSN-60: 소제목을 줄보다 6 아래에 놓으면서(HEAD_DY 8 -> -6) 영역의 처음 위치(맨 위 소제목의 위 끝)가 14 내려가므로,
# 위 끝 640은 그대로 두고 높이를 그만큼 줄였다(442 -> 428, 아래 끝 198 -> 212). 처음 위치에서 보이는 줄은 앞과 같고 아래 끝에 걸쳐 잘리는 줄이 없다
AREA = (50, 212, 900, ROW_H * VIEW_ROWS - 14)  # 스크롤 영역 왼쪽 아래 x·y, 너비, 높이(428 = 34 x 13 - 14). 위 끝 640, 아래 끝 212(알림 구역 y 85~190 위)
LABEL_X, BOX_X = 680, 700                      # 영역 안 x: 항목 라벨의 오른쪽 끝, 입력 상자의 왼쪽 끝
HEAD_DY = -6                                   # 소제목은 줄의 y보다 6 아래에: 앞 묶음 마지막 줄과 40, 자기 묶음 첫 줄과 28(앞 8: 앞 줄에 붙어 보였다). AREA의 14 = 8 - HEAD_DY
HEAD_COLOR = 0x600000                          # 소제목 글자: 어두운 적갈색(oso_ui.icon이 붉은 아이콘에 쓰는 값)
BOX_MIN, BOX_MAX = -999, 9999    # 숫자 상자가 잘리지 않고 보여 주는 값(네 자리). 이 밖의 값이 들어갈 수 있는 설정은 글자 상자
TEXT_BOX_W, TEXT_BOX_H = 100, 1000    # 글자 상자 너비, 높이 배율(게임에서 모양을 확인한 OSO 수치 입력 oso_ui.py num과 같은 값. 수정 지시서 5 PTW-N01)
MUL_LIMIT = 2000000000                # 배율을 곱한 값의 한계(32비트 정수 범위 안. 수정 지시서 5 PTW-C07)
XP_ADD_MAX = 30000                    # add_xp_to_troop이 한 번에 더하는 최댓값(games/mount-blade-warband.md). 넘는 만큼은 버려지므로 나눠 넣는다
XP_LOOP = MUL_LIMIT // 100 // XP_ADD_MAX + 1      # 나눠 넣는 횟수의 한계(667). _scale이 보정분을 MUL_LIMIT / 100 이하로 묶는다
MIX_MAX = 40000                       # 대상별 배율 x 출처 배율의 최댓값(%). 설정 하나의 최댓값과 같다. 이보다 크면 _scale이 증가분을 잘라 배율이 뜻을 잃는다


def wide(s):
    """숫자 상자에 다 보이지 않는 값이 들어갈 수 있는 설정(최종 검수 PTW-C01)."""
    return s['max'] > BOX_MAX or s['min'] < BOX_MIN


def tg(kind, i):
    return (TAG[kind] << TAG_SHIFT) | i


NEQ = '!eq'


def op(name, *args):
    neg = name.startswith('!'); name = name[1:] if neg else name
    if name not in OPC:
        raise PortError(f'연산 이름 없음 {name}')
    return [OPC[name] | (0x80000000 if neg else 0), list(args)]


REG0 = TAG['reg'] << TAG_SHIFT


def correction(s, hk, v, target=None, cond=(), lim=None, acc=None):
    """target(기본 reg0)을 설정 값 v로 보정하는 try 블록. pct는 저장 0(WSE2 로드 훅 없이 읽힌 옛 세이브)이면 건드리지 않는다.
    hk의 positive_only면 양수일 때만, cond(조건 연산)가 있으면 그 조건이 맞을 때만 보정한다.
    pct(수정 지시서 5): 배율이 100이면 아무것도 하지 않는다. 곱하기 전에 target을 ±(MUL_LIMIT / 배율)로 잘라 곱이 32비트를 넘지 않게 한다
    (lim = 한계를 담을 변수, PTW-C07). acc(누적 변수)가 있으면 100으로 나눈 나머지를 acc에 쌓아 다음 보정에 넘긴다(PTW-C05):
    누적 += 변화 x 배율, 결과 = 누적 / 100, 누적 -= 결과 x 100."""
    target = REG0 if target is None else target
    body = list(cond)
    if hk.get('positive_only'):
        body.append(op('gt', target, 0))
    if s['kind'] == 'pct':
        body += [op('gt', v, 0), op(NEQ, v, 100)]
        if lim is not None:
            body += [op('store_div', lim, MUL_LIMIT, v), op('val_min', target, lim), op('store_sub', lim, 0, lim), op('val_max', target, lim)]
        body += [op('val_mul', target, v)]
        if acc is not None:
            body += [op('val_add', acc, target), op('assign', target, acc), op('val_div', target, 100), op('val_mul', target, 100),
                     op('val_sub', acc, target), op('val_div', target, 100)]
        else:
            body += [op('val_div', target, 100)]
    elif s['kind'] == 'add':
        body += [op('val_add', target, v)] + ([op('val_max', target, hk['floor'])] if 'floor' in hk else [])
    else:
        raise PortError(f'{s["key"]}: 모르는 종류 {s["kind"]}')
    return [op('try_begin')] + body + [op('end_try')]


# ---- 시간 추적(ptw_tick): 매시간 플레이어 부대의 경험치·숙련도·레벨 변화를 재서 설정 배율·가감만큼 더 준다.
# 병종 슬롯 180~189(상수 사용처 없음, 2026-11-24 slot_usage 확인)에 마지막 값+1을 둔다(0 = 아직 기준 없음).
# 수정 지시서 5(2026-12-04, port_features.slot_usage_text로 fin1의 모든 단계 txt에서 상수 사용처 없음 확인):
# - 영웅 병종의 슬롯 906·907·908 = 레벨당 속성·스킬·무기 포인트의 음수 가감에서 빼지 못한 몫(빚). 0 = 없음(PTW-C10)
# - 병사 병종의 슬롯 181 = 마지막으로 본 추적 번호(ptw_tick_n) + 1. 영웅은 181을 레벨 기준으로 쓴다(PTW-C11)
SLOT_XP, SLOT_LEVEL, SLOT_PROF0, SLOT_PROF_PTS = 180, 181, 182, 189
SLOT_SEEN = SLOT_LEVEL
SLOT_DEBT = dict(attr_points_add=906, skill_points_add=907, weapon_points_add=908)
TICK_KEYS = ('player_xp_pct', 'hero_xp_pct', 'troop_xp_pct', 'prof_pct', 'attr_points_add', 'skill_points_add', 'weapon_points_add')
SRC_KEYS = ('battle_xp_pct', 'train_xp_pct')      # 2026-12-07 출처 배율 둘: 둘 다 고르거나 둘 다 뺀다(고르면 시간 추적이 대상별 배율에 곱한다)
TICK_TRIGGER = 2          # 간격 1시간, 훈련장 위치 한 번 고정하는 트리거(조건이 try 안이라 매시간 끝까지 돈다)
TICK_EXPECT_OPS = ['try_begin', 'eq training_ground_position_changed 0']


def _scale(delta, pct, out, acc=None):
    """out = delta*(pct-100)/100 (pct가 0이거나 100이면 실패해 블록을 건너뛴다).
    곱하기 전에 delta를 ±(MUL_LIMIT / |pct-100|)로 자른다(:l16에 한계, PTW-C07). acc(누적 변수)가 있으면 나머지를 쌓는다(PTW-C05)."""
    ops = [f'gt {pct} 0', f'!eq {pct} 100', f'store_sub {out} {pct} 100',
           f'assign :l16 {out}', 'val_abs :l16', f'store_div :l16 {MUL_LIMIT} :l16', f'val_min {delta} :l16', 'store_sub :l16 0 :l16', f'val_max {delta} :l16',
           f'val_mul {out} {delta}']
    if acc:
        return ops + [f'val_add {acc} {out}', f'assign {out} {acc}', f'val_div {out} 100', f'val_mul {out} 100', f'val_sub {acc} {out}', f'val_div {out} 100']
    return ops + [f'val_div {out} 100']


def _points(get, set_, key):
    """레벨당 포인트 가감(:l5 = 오른 레벨 수). 음수 가감에서 남은 포인트가 모자라 빼지 못한 몫은 빚 슬롯에 더해 둔다(PTW-C10)."""
    return ['try_begin', f'!eq ptw_{key} 0', f'{get} :l8 :l2', f'store_mul :l7 :l5 ptw_{key}', 'val_add :l8 :l7',
            'try_begin', '!ge :l8 0', f'troop_get_slot :l7 :l2 {SLOT_DEBT[key]}', 'val_sub :l7 :l8', f'troop_set_slot :l2 {SLOT_DEBT[key]} :l7', 'end_try',
            'val_max :l8 0', f'{set_} :l2 :l8', 'end_try']


def _repay(get, set_, key):
    """빚이 있고 포인트가 남아 있으면 그만큼 뺀다(매 시간. 빚 슬롯이 0이면 아무것도 하지 않는다)."""
    d = SLOT_DEBT[key]
    return ['try_begin', f'troop_get_slot :l7 :l2 {d}', 'gt :l7 0', f'{get} :l8 :l2', 'gt :l8 0',
            'assign :l16 :l7', 'val_min :l16 :l8', 'val_sub :l8 :l16', f'{set_} :l2 :l8', 'val_sub :l7 :l16', f'troop_set_slot :l2 {d} :l7', 'end_try']


POINTS = (('troop_get_attribute_points', 'troop_set_attribute_points', 'attr_points_add'),
          ('troop_get_skill_points', 'troop_set_skill_points', 'skill_points_add'),
          ('troop_get_proficiency_points', 'troop_set_proficiency_points', 'weapon_points_add'))


def _mix(v):
    """대상별 경험치 배율 v에 출처 배율(:l17)을 곱한다(둘 다 0보다 클 때만, 결과는 1 이상 MIX_MAX 이하). 둘 다 100이면 그대로."""
    return ['try_begin', f'gt {v} 0', 'gt :l17 0', f'val_mul {v} :l17', f'val_div {v} 100', f'val_max {v} 1', f'val_min {v} {MIX_MAX}', 'end_try']


def tick_ops(prof_acc=None, src=False):
    """ptw_tick의 기호 연산. prof_acc = 숙련도 배율의 나머지 누적 변수 이름(prof_pct의 tick 훅에 carry가 있을 때).
    src = 출처 배율(SRC_KEYS)을 골랐는가."""
    mix = _mix if src else (lambda v: [])
    return (
        # 2026-12-07 출처 배율(사용자 결정 '전투·훈련 분리'): 지난 추적 뒤 전투가 있었으면(ptw_battle_flag, 전투 끝 사상자 집계·승리 경험치 분배·도적 소굴 전투 뒤 메뉴에서 1)
        # 이번 증가분은 전투 경험치 %, 아니면 전투 외 경험치 %. :l17 = 출처 배율, :l18 = 병사 배율에 곱한 값. 대상별 배율(:l6)에도 곱한다
        (['assign :l17 ptw_train_xp_pct', 'try_begin', 'eq ptw_battle_flag 1', 'assign :l17 ptw_battle_xp_pct', 'end_try', 'assign ptw_battle_flag 0'] if src else [])
        + ['assign :l18 ptw_troop_xp_pct', *mix(':l18'),
         'val_add ptw_tick_n 1',
         'party_get_num_companion_stacks :l0 p_main_party', 'try_for_range :l1 0 :l0', 'party_stack_get_troop_id :l2 p_main_party :l1',
         'try_begin', 'troop_is_hero :l2',
         # 경험치(영웅): 플레이어와 동료를 따로
         'troop_get_xp :l3 :l2',
         'try_begin', 'eq :l2 trp_player', 'assign :l6 ptw_player_xp_pct', 'else_try_begin', 'assign :l6 ptw_hero_xp_pct', 'end_try', *mix(':l6'),
         f'troop_get_slot :l4 :l2 {SLOT_XP}',
         'try_begin', 'gt :l4 0', 'val_sub :l4 1', 'store_sub :l5 :l3 :l4', 'gt :l5 0']
        + _scale(':l5', ':l6', ':l7')
        # 30,000을 넘는 보정분은 나눠 넣는다(:l19 = 횟수, :l20 = 이번 조각). 30,000 이하와 음수는 한 번에
        + ['try_begin', f'gt :l7 {XP_ADD_MAX}', f'try_for_range :l19 0 {XP_LOOP}', 'gt :l7 0', 'assign :l20 :l7', f'val_min :l20 {XP_ADD_MAX}',
           'add_xp_to_troop :l20 :l2', 'val_sub :l7 :l20', 'end_try', 'else_try_begin', 'add_xp_to_troop :l7 :l2', 'end_try',
           'troop_get_xp :l3 :l2', 'end_try',
           'store_add :l8 :l3 1', f'troop_set_slot :l2 {SLOT_XP} :l8',
           # 레벨당 포인트: 오른 레벨 수 x 가감
           # :l15 = 이번 추적에서 레벨이 오른 것을 감지했는가(아래 숙련도 판정에 쓴다)
           'store_character_level :l10 :l2', f'troop_get_slot :l4 :l2 {SLOT_LEVEL}', 'assign :l15 0',
           'try_begin', 'gt :l4 0', 'val_sub :l4 1', 'store_sub :l5 :l10 :l4', 'gt :l5 0', 'assign :l15 1']
        + [x for g, s_, k in POINTS for x in _points(g, s_, k)]
        + ['end_try', 'store_add :l8 :l10 1', f'troop_set_slot :l2 {SLOT_LEVEL} :l8',
           # 숙련도: 직전 시간에 미사용 숙련 포인트를 썼으면(캐릭터 화면 배분) 이번에는 보정하지 않고 기준만 새로 잡는다.
           # 레벨이 오른 시간도 같다(최종 검수 PTW-C04): 그때 받은 포인트를 바로 쓰면 포인트가 기준 아래로 내려가지 않아 위 판정이 서지 않는다
           'troop_get_proficiency_points :l11 :l2', f'troop_get_slot :l12 :l2 {SLOT_PROF_PTS}', 'assign :l13 1',
           'try_begin', 'gt :l12 0', 'val_sub :l12 1', '!ge :l11 :l12', 'assign :l13 0', 'end_try',
           'try_begin', 'eq :l15 1', 'assign :l13 0', 'end_try',
           'try_for_range :l9 0 7', 'store_proficiency_level :l3 :l2 :l9', f'store_add :l14 :l9 {SLOT_PROF0}', 'troop_get_slot :l4 :l2 :l14',
           'try_begin', 'gt :l4 0', 'eq :l13 1', 'val_sub :l4 1', 'store_sub :l5 :l3 :l4', 'gt :l5 0']
        + _scale(':l5', 'ptw_prof_pct', ':l7', prof_acc)
        + ['troop_raise_proficiency_linear :l2 :l9 :l7', 'store_proficiency_level :l3 :l2 :l9', 'end_try',
           'store_add :l8 :l3 1', 'troop_set_slot :l2 :l14 :l8', 'end_try']
        # 포인트 빚 갚기: 숙련도 판정(위)이 읽은 뒤, 아래 포인트 기준을 적기 전에 한다(빚을 갚은 것이 '포인트를 썼다'로 읽히지 않게)
        + [x for g, s_, k in POINTS for x in _repay(g, s_, k)]
        + ['troop_get_proficiency_points :l11 :l2', 'store_add :l8 :l11 1', f'troop_set_slot :l2 {SLOT_PROF_PTS} :l8',
           # 경험치(일반 병종): 스택 경험치. 기준값은 바로 앞 추적에서 본 병종일 때만 쓴다(PTW-C11): 스택이 부대를 떠났다 돌아오면 그 사이의 차이에는
           # 배율을 곱하지 않고 기준만 새로 잡는다. 슬롯 181이 0이면(이 판 이전의 세이브) 전처럼 기준값을 쓴다
           'else_try_begin', 'party_stack_get_experience :l3 p_main_party :l1', f'troop_get_slot :l4 :l2 {SLOT_XP}',
           'try_begin', 'gt :l4 0', f'or:troop_slot_eq :l2 {SLOT_SEEN} 0', f'troop_slot_eq :l2 {SLOT_SEEN} ptw_tick_n',
           'val_sub :l4 1', 'store_sub :l5 :l3 :l4', 'gt :l5 0']
        + _scale(':l5', ':l18', ':l7')
        + ['party_add_xp_to_stack p_main_party :l1 :l7', 'party_stack_get_experience :l3 p_main_party :l1', 'end_try',
           'store_add :l8 :l3 1', f'troop_set_slot :l2 {SLOT_XP} :l8',
           'store_add :l8 ptw_tick_n 1', f'troop_set_slot :l2 {SLOT_SEEN} :l8',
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


def carries(s):
    """설정 s에 나머지를 쌓는 훅(carry)이 있는가."""
    return any(h.get('carry') for h in s.get('hooks', []))


def extra_vars(keys, catalog):
    """설정 값·화면 변수 밖의 변수(수정 지시서 5): 곱 한계 임시 변수 ptw_lim, carry 훅이 있는 설정마다 나머지 누적 ptw_acc_<키>,
    시간 추적 설정이 있으면 추적 번호 ptw_tick_n. 모두 0에서 시작하고 0이면 고치기 전과 같은 동작이다."""
    if not keys:
        return []
    out = ['ptw_lim'] + [f'ptw_acc_{k}' for k in keys if carries(catalog[k])]
    if any(h['type'] == 'tick' for k in keys for h in catalog[k].get('hooks', [])):
        out.append('ptw_tick_n')
    if 'battle_xp_pct' in keys:
        out.append('ptw_battle_flag')      # 2026-12-07: 지난 추적 뒤 전투가 있었음(1)
    return out


def var_list(keys, catalog=None):
    want = list(COMMON_VARS)
    for k in keys:
        want += [f'ptw_{k}', f'ptw_ui_{k}']
    return want + (extra_vars(keys, catalog) if catalog else [])


def label(s):
    """항목 라벨: 이름 (기본값, 범위, 적용 시점). 괄호는 하나만 쓴다(최종 검수 DSN-27).
    이름 끝에 괄호 글이 있으면 그 안의 글을 같은 괄호의 앞쪽으로 옮기고, '원본 n'의 n이 기본값과 같으면 뺀다(기본값과 같은 말)."""
    name, parts = s['name'], []
    m = re.fullmatch(r'(.*?)\s*\(([^()]*)\)', name)
    if m:
        name = m.group(1); parts = [p.strip() for p in m.group(2).split(',') if p.strip() != f'원본 {s["default"]}']
    parts += [f'기본 {s["default"]}', f'{s["min"]}~{s["max"]}', s['apply']] + ([] if s.get('hooks') else ['미연결'])
    t = f'{name} ({", ".join(parts)})'
    if t.count('(') != 1 or t.count(')') != 1:
        raise PortError(f'{s["key"]}: 라벨에 괄호가 둘 이상이다: {t}')
    return t


def head_x(sets):
    """소제목과 안내 줄의 왼쪽 끝(영역 안 x) = 항목 열의 왼쪽 끝(가장 긴 라벨이 시작하는 곳)."""
    return max(20, round(LABEL_X - TEXT_REAL * max(text_w(label(s), 850) for s in sets)))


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
        pv += [v for v in var_list(keys, catalog) if v not in lay['vars'] and v not in pv]
    if n_in + len(pv) > lay['base']:
        raise PortError(f'입력 변수 {n_in}개와 채움 칸 변수 {len(pv)}개가 배치 base {lay["base"]}를 넘는다. 기존 세이브의 ptw_ 값이 밀린다 — 배치를 새로 정하기 전 확인')
    pads = [f'ptw_pad_{i}' for i in range(lay['base'] - n_in - len(pv))] + pv[::-1]
    order = list(lay['vars']) + [v for v in var_list(keys, catalog) if v not in lay['vars'] and v not in pv]
    L = read_lines(os.path.join(out, 'variables.txt')); body, tail = split_tail(L)
    write_lines(os.path.join(out, 'variables.txt'), body + pads + order + [''] * max(tail, 1))
    V = {n: i for i, n in enumerate(N['var'] + pads + order)}
    var = lambda n: tg('var', V[n])

    # ---- 빠른 문자열
    texts = [('ptw_title', '{!}Pendor Tweaks 설정'),
             ('ptw_note', '{!}기본값은 원본 게임과 같은 동작입니다.'),
             ('ptw_open', '{!}Pendor Tweaks'), ('ptw_reset', '{!}기본값'),
             ('ptw_ask', '{!}Pendor Tweaks 설정을 모두 기본값으로 되돌리시겠습니까?'),
             ('ptw_yes', '{!}초기화 확인'), ('ptw_no', '{!}취소')]
    cats = []
    for s in sets:
        if s['cat'] not in cats:
            cats.append(s['cat'])
    texts += [(f'ptw_cat_{j}', '{!}' + c) for j, c in enumerate(cats)]
    texts += [(f'ptw_{s["key"]}', '{!}' + label(s)) for s in sets]
    info = [f'기술 최대 레벨 {bcfg["skill_max"]} (원본 10, 엔진 저장 한계 15). 무기 숙련도 상한은 무기 숙련 기술 레벨에 따라 60 + 40 x 레벨',
            f'기술 1레벨당 필요 속성 {bcfg["attribute_required_per_skill_level"]} (원본 3). 속성은 엔진 상한 없음',
            '한 번에 투입하는 병사 수는 게임 옵션의 전투 규모에서 바꿉니다 (WSE2에서 9100까지)',      # 수정 지시서 7 DSN-61: 게임의 한국어 옵션 이름(ui_battle_size), 괄호 앞은 띄운다
            '기술 최대 레벨과 필요 속성은 게임을 불러올 때 읽는 값이라 tweaks.json의 build를 고쳐 다시 빌드해야 바뀝니다']
    texts += [('ptw_info_head', '{!}최대값 (빌드 설정)')] + [(f'ptw_info_{j}', '{!}' + t) for j, t in enumerate(info)]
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
            if hk['type'] == 'guard':
                # 감싸는 훅(수정 지시서 5 PTW-C06): 설정 변수를 새 지역 변수에 담아 0으로 했다가 되돌린다. 그 사이의 호출은 보정 없이 돈다
                # (0이면 보정 블록이 건너뛴다). 'after'(표식 연산)가 있으면 그 바로 뒤 연산 하나('expect'와 같아야 함)만, 없으면 스크립트 전체를 감싼다.
                # 새 지역 변수는 원본의 가장 큰 번호 + 1. 뒤 단계의 감싸는 훅(:l90~, 18단계 DFES)과 겹치지 않게 WRAP_LOCAL 아래여야 한다
                line, ops = script_ops(hk['script'], w)
                fresh = wrap_locals(w, ops) + 1
                if fresh >= WRAP_LOCAL:
                    raise PortError(f'{w}: {hk["script"]}의 새 지역 변수 :l{fresh}이 감싸는 훅의 :l{WRAP_LOCAL} 이상과 겹친다')
                a, z = 0, len(ops)
                if 'after' in hk:
                    want = asm([hk['after']], w)[0]; at = [i for i, o in enumerate(ops) if o == want]
                    if len(at) != 1:
                        raise PortError(f'{w}: {hk["script"]}의 표식 연산 "{hk["after"]}" {len(at)}개(1개여야 함)')
                    a = at[0] + 1; z = a + 1
                    if a >= len(ops) or ops[a] != asm([hk['expect']], w)[0]:
                        raise PortError(f'{w}: {hk["script"]}의 표식 연산 뒤가 expect "{hk["expect"]}"와 다르다')
                elif 'expect' in hk:
                    raise PortError(f'{w}: after 없는 감싸는 훅에는 expect를 쓰지 않는다')
                vn = f'ptw_{s["key"]}'
                pre = asm([f'assign :l{fresh} {vn}', f'assign {vn} 0'], w); post = asm([f'assign {vn} :l{fresh}'], w)
                ops[z:z] = post; ops[a:a] = pre; sb[line] = ops_line(ops)
                for at_, n_ in ((z, len(post)), (a, len(pre))):      # 넣은 순서대로 적는다(시험이 역순으로 빼 원본과 견준다)
                    results.append(dict(key=s['key'], target=f'script:{hk["script"]}', script=hk['script'], type='guard', at=at_, n=n_, hook=hno))
                continue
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
                blk = correction(s, hk, var(f'ptw_{s["key"]}'), target, cond, lim=var('ptw_lim'),
                                 acc=var(f'ptw_acc_{s["key"]}') if hk.get('carry') else None)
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
    if prsnt_changed and 'wage_pct' in keys:
        # 주간 예산의 양피지 위 수입·지출 색만 조정한다. 금액 계산과 다른 화면은 유지한다.
        line, interval, draw = prsnt_ops('prsnt_budget_report', -60, '예산 대비')
        palette = {0xFF0000: 0x861A12, 0x00AA00: 0x18522A}
        for opcode, args in draw:
            if opcode == OPC['overlay_set_color'] and args[1] in palette:
                args[1] = palette[args[1]]
        PLs[line] = f'{interval}  ' + ' '.join(block_tokens(draw)) + ' '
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
        src = [k for k in SRC_KEYS if k in keys]
        if src and len(src) != len(SRC_KEYS):
            raise PortError(f'출처 배율 설정은 둘 다 고르거나 둘 다 뺀다. 고른 것: {src}')
        prof = catalog.get('prof_pct', {})
        tick = asm(tick_ops('ptw_acc_prof_pct' if 'prof_pct' in keys and carries(prof) else None, bool(src)), 'ptw_tick'); new_scripts.append('ptw_tick')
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
        tick_hook = dict(trigger=TICK_TRIGGER, keys=tick_keys, slots=f'{SLOT_XP}~{SLOT_PROF_PTS}', debt_slots=dict(SLOT_DEBT))

    # ---- 화면
    mesh = {n: i for i, n in enumerate(x.split()[0] for x in read_lines(os.path.join(out, 'meshes.txt')) if x.startswith('mesh_'))}
    Sx = {n: i for i, n in enumerate(N['str'])}
    P = list(N['prsnt']); pid = len(P)
    r1, l0, l1, l2 = tg('reg', 1), tg('local', 0), tg('local', 1), tg('local', 2)
    if any(wide(s) for s in sets) and 'str_reg1' not in Sx:
        raise PortError('글자 상자에 쓸 str_reg1({reg1})이 입력 모듈에 없다')
    num_text = tg('str', Sx.get('str_reg1', 0))
    hx = head_x(sets)
    ix = max(20, min(hx, int(AREA[2] - 0.82 * max(text_w(t, 800) for t in info))))      # 안내 줄: 소제목과 같은 왼쪽 끝, 영역 너비를 넘으면 그만큼 왼쪽으로
    load = [op('presentation_set_duration', 999999), op('set_fixed_point_multiplier', 1000), *frame_ops(mesh, TITLE_ICON),
            op('create_text_overlay', r1, q['ptw_title'], TF_CENTER), op('position_set_x', 0, TITLE_POS[0]), op('position_set_y', 0, TITLE_POS[1]),
            op('overlay_set_position', r1, 0),
            op('create_text_overlay', r1, q['ptw_note'], TF_CENTER), op('position_set_x', 1, 800), op('position_set_y', 1, 800),
            op('overlay_set_size', r1, 1), op('position_set_x', 0, 500), op('position_set_y', 0, 660), op('overlay_set_position', r1, 0),
            op('str_clear', 0), op('create_text_overlay', r1, 0, TF_SCROLL), op('position_set_x', 1, AREA[0]), op('position_set_y', 1, AREA[1]),
            op('overlay_set_position', r1, 1), op('position_set_x', 1, AREA[2]), op('position_set_y', 1, AREA[3]), op('overlay_set_area_size', r1, 1),
            op('set_container_overlay', r1)]
    y = ROW_H * len(sets) + HEAD_H * (len(cats) + 1) + ROW_H * len(info) + 10
    for j, c in enumerate(cats):      # 묶음마다 소제목 줄 하나(항목 열의 왼쪽 끝에 맞춘다), 그 아래 항목 줄
        y -= HEAD_H
        load += [op('create_text_overlay', r1, q[f'ptw_cat_{j}'], TF_LEFT), op('position_set_x', 0, hx), op('position_set_y', 0, y + HEAD_DY),
                 op('overlay_set_position', r1, 0), op('overlay_set_color', r1, HEAD_COLOR)]
        for s in [s for s in sets if s['cat'] == c]:
            y -= ROW_H
            nb = var(f'ptw_ui_{s["key"]}')
            load += [op('create_text_overlay', r1, q[f'ptw_{s["key"]}'], TF_RIGHT), op('position_set_x', 1, 850), op('position_set_y', 1, 850),
                     op('overlay_set_size', r1, 1), op('position_set_x', 0, LABEL_X), op('position_set_y', 0, y), op('overlay_set_position', r1, 0)]
            if wide(s):      # 글자 상자: 지금 값을 글자로 넣는다(str_reg1 = '{reg1}')
                load += [op('create_simple_text_box_overlay', nb), op('position_set_x', 1, TEXT_BOX_W), op('position_set_y', 1, TEXT_BOX_H),
                         op('overlay_set_size', nb, 1), op('position_set_x', 0, BOX_X), op('position_set_y', 0, y + 1), op('overlay_set_position', nb, 0),
                         op('assign', r1, var(f'ptw_{s["key"]}')), op('overlay_set_text', nb, num_text)]
            else:
                load += [op('create_number_box_overlay', nb, s['min'], s['max'] + 1),
                         op('position_set_x', 0, BOX_X), op('position_set_y', 0, y), op('overlay_set_position', nb, 0),
                         op('overlay_set_val', nb, var(f'ptw_{s["key"]}'))]
    y -= HEAD_H
    load += [op('create_text_overlay', r1, q['ptw_info_head'], TF_LEFT), op('position_set_x', 0, hx), op('position_set_y', 0, y + HEAD_DY),
             op('overlay_set_position', r1, 0), op('overlay_set_color', r1, HEAD_COLOR)]
    for j in range(len(info)):
        y -= ROW_H
        load += [op('create_text_overlay', r1, q[f'ptw_info_{j}'], TF_LEFT), op('position_set_x', 1, 800), op('position_set_y', 1, 800),
                 op('overlay_set_size', r1, 1), op('position_set_x', 0, ix), op('position_set_y', 0, y), op('overlay_set_position', r1, 0)]
    done, rst = var('ptw_ui_done'), var('ptw_ui_reset')
    load += [op('set_container_overlay', -1),
             op('create_game_button_overlay', rst, q['ptw_reset']), op('position_set_x', 1, 250), op('position_set_y', 1, 24),
             op('overlay_set_position', rst, 1), op('overlay_set_color', rst, RED),      # 기본값: 위험 버튼은 붉은 글자(DSN-19)
             op('create_game_button_overlay', done, tg('str', Sx['str_done'])), op('position_set_x', 1, 750), op('position_set_y', 1, 24),
             op('overlay_set_position', done, 1)]
    back = op('start_presentation', tg('prsnt', P.index(HOOK_PRSNT)))
    # 부모 화면은 다시 열릴 때 open 버튼 ID를 새로 만든다. 자식 화면에서만 -1을 확인 상태로 사용한다.
    state = var('ptw_ui_open')
    reload_ui = op('start_presentation', tg('prsnt', pid))
    cancel = [op('assign', state, 0), reload_ui]
    ask = [op('create_text_overlay', r1, q['ptw_ask'], TF_CENTER),
           op('position_set_x', 0, 500), op('position_set_y', 0, 450), op('overlay_set_position', r1, 0)]
    for button, button_key, x in ((rst, 'ptw_yes', 350), (done, 'ptw_no', 650)):
        ask += [op('create_game_button_overlay', button, q[button_key]),
                op('position_set_x', 1, 220), op('position_set_y', 1, 42), op('overlay_set_size', button, 1),
                op('position_set_x', 1, x), op('position_set_y', 1, 305), op('overlay_set_position', button, 1)]
    ask += [op('overlay_set_color', rst, RED)]
    load = load[:2] + [op('try_begin'), op('eq', state, -1), *ask,
                       op('else_try_begin'), *load[2:], op('end_try')]
    esc = [op('try_begin'), op('key_clicked', 1), op('try_begin'), op('eq', state, -1),
           *cancel, op('else_try_begin'), back, op('end_try'), op('end_try')]
    ev = [op('store_trigger_param_1', l0), op('store_trigger_param_2', l1),
          op('try_begin'), op('eq', state, -1),
          op('try_begin'), op('eq', l0, rst), op('call_script', tg('script', sid['ptw_reset'])), *cancel,
          op('else_try_begin'), op('eq', l0, done), *cancel, op('end_try'),
          op('else_try_begin')]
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
    ev += [op('try_begin'), op('eq', l0, rst), op('assign', state, -1), reload_ui,
           op('else_try_begin'), op('eq', l0, done), op('call_script', tg('script', sid['ptw_validate'])), back,
           op('end_try'), op('end_try')]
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
            ops += [op('create_game_button_overlay', openv, q['ptw_open']),
                    op('position_set_x', 1, BUTTON_W), op('position_set_y', 1, BUTTON_H), op('overlay_set_size', openv, 1),
                    op('position_set_x', 1, BUTTON_X), op('position_set_y', 1, BUTTON_Y), op('overlay_set_position', openv, 1)]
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
                # 저장하지 않은 채 성공으로 끝나면 새 변수의 순서가 고정 목록에 남지 않는다: 실패 종료(port_features의 PF-C08과 같은 규칙, 2차 BLD-C02)
                raise SystemExit(f'중단: 결과가 배치 고정 목록({o.layout})과 다름. 새 변수가 끝에 더해진 것이면 이 생성기를 --update-layout으로 한 번 돌려 저장하고 목록을 커밋할 것')
    if o.log:
        with open(o.log, 'w', encoding='utf-8') as f:
            json.dump(log, f, ensure_ascii=False, indent=1)


if __name__ == '__main__':
    main()
