"""병사 AI 개선(SAI) 생성기(빌드 22단계, docs/sai/). 21단계(야영 행동 메뉴 정리) 뒤 모듈의 txt에 붙인다.

사용: py -I -X utf8 sai_patch.py <입력 모듈> <출력 폴더>

기능 8개(설정 화면에서 끄는 칸, 기본 켬 = 저장값 0):
  ① lock   원거리 병사가 탄이 있고 적이 멀면 근접 무기로 바꾸지 않게(WSE2 agent_ai_set_can_weapon_switch)
  ② tower  공성탑 미는 병사 배정을 새로 씀(자리 8개, 방패 먼저, 탄 떨어진 원거리 병사, 다친 병사 교대)
  ③ morale 들판 전투에서 전장 전체 병력 비율과 지휘관 근처 보너스를 용기에 더함(PoP 패주 끄기 설정을 따름)
  ④ keep   원거리 병사가 근접 무기를 든 적이 다가오면 몇 걸음 물러남
  ⑤ volley AI 팀의 총·쇠뇌 대형이 일제 사격하고 장전 중인 병사가 뒤로 물러남
  ⑥ sarch  공성: AI 공격측 궁병은 수비가 강하면 땅에서 엄호, AI 수비측 궁병은 비운 자리로 돌아감
  ⑦ wall   AI 팀 보병 대형의 창벽(기병이 오면)·방패벽(원거리 적이 많으면)
  ⑧ melee  근접 병사의 막기 보조·방향 바꾸기·발차기(WSE2 agent_kick)
- 목록 끝에만 더한다: 스크립트, 빠른 문자열, 화면 1(prsnt_sai_settings), 변수(base 3100까지 채움 칸 sai_gap_* 뒤).
- 바꾸는 기존 레코드: 전투 템플릿 트리거(끝에 추가, pandol 보병 사격 AI 트리거 조건, pandol AI 무기 교체 트리거의 원거리 병사 건너뛰기,
  공성탑 배정 트리거 조건), 모드 옵션 화면(버튼과 분기).
- 에이전트 슬롯 1300~1311, 팀 슬롯 100~248은 전투 동안만 쓴다(세이브에 남지 않음). 입력에서 이미 쓰이면 멈춘다.
설계와 결정은 docs/sai/SAI_04_IMPL_START.md."""
import argparse
import hashlib
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from wbfmt import read_lines, write_lines, load_names, block_tokens, parse_block  # noqa: E402
from port_items import split_tail, PortError, KINDS  # noqa: E402
from pf_settings import txt, font_ok  # noqa: E402
from pf_hooks import assemble, sym  # noqa: E402
import oso_ui as U  # noqa: E402

BASE = 3100                      # 20단계 외교 변수(3000~)가 이 앞에서 끝나야 한다
FEATS = ['lock', 'tower', 'morale', 'keep', 'volley', 'sarch', 'wall', 'melee']
OFF = {k: f'sai_off_{k}' for k in FEATS}
# 수치 설정: (키, 기본값, 최솟값, 최댓값). 변수에는 기본값과의 차를 둔다(0 = 기본)
NUMS = [('lock', 4, 2, 10), ('keep', 8, 4, 20), ('block', 100, 0, 200)]
NV = {k: f'sai_n_{k}' for k, *_ in NUMS}
VARS = [*OFF.values(), *NV.values(),
        # 전투 시작 때 정하는 실제 값: 근접 전환 거리(cm), 거리 유지 시작 거리(cm), 막기 확률 보정(%), 플레이어 팀(-1 = 없음)
        'sai_lock_cm', 'sai_keep_cm', 'sai_block_pct', 'sai_pteam',
        # 설정 화면 오버레이
        'sai_ui_open', *[f'sai_ui_cb{i}' for i in range(len(FEATS))], *[f'sai_ui_n{i}' for i in range(len(NUMS))], 'sai_ui_done', 'sai_ui_reset',
        'sai_ui_ask']            # 설정 화면 상태: 0 평소, 1 `기본값` 확인 창
SET, MODOPT = 'prsnt_sai_settings', 'prsnt_mod_options'
OPEN_BUTTON = (290, 680)         # 모드 옵션 위 줄 왼쪽, 전장 지휘(140, 680) 옆. 아래 줄 200·500·800은 Pendor 기능·완료·Pendor Tweaks
ELSE = 'else_try_begin'

# 전투 템플릿(전장 지휘와 같은 9곳). 대결·연습·마을 안 싸움·빠른 전투·멀티플레이는 넣지 않는다
TARGETS = ['mst_lead_charge', 'mst_village_attack_bandits', 'mst_village_raid', 'mst_besiege_inner_battle_castle',
           'mst_besiege_inner_battle_town_center', 'mst_castle_attack_walls_defenders_sally', 'mst_castle_attack_walls_belfry',
           'mst_castle_attack_walls_ladder', 'mst_bandit_lair']
MORALE_MST = ['mst_lead_charge']                                        # 패주 판정이 있는 곳
TOWER_MST = 'mst_castle_attack_walls_belfry'
SIEGE_MST = ['mst_castle_attack_walls_belfry', 'mst_castle_attack_walls_ladder']

# 에이전트 슬롯(전투 동안): 무기 잠금(1), 물러나기 끝 시각(ms), 발차기·방향 바꾸기 대기 끝 시각, 공성탑(1 뺌, 2 다친 채 다시 받음), 교대 사격 끝 시각, 공성 궁병 상태(1 엄호, 2 복귀),
# 막기 대기 끝 시각, 창벽 찌르기 준비 중(1), ⑧ 굴림 기록 셋: 막기((공격자 번호 + 1) x 4 + 마지막에 본 공격 동작), 방향 바꾸기(1 = 이번 준비에서 굴림), 발차기(굴린 적 번호 + 1)
SL_LOCK, SL_KEEP, SL_KICK, SL_FEINT, SL_TOWER, SL_ROT, SL_SARCH, SL_BLK, SL_BRACE, SL_SEEN, SL_FSEEN, SL_KSEEN = range(1300, 1312)
AGENT_SLOTS = range(1300, 1312)
# 팀 슬롯(전투 동안, + 대형 번호 0~8): 사격 상태(0 손대지 않음, 1 발사, 2 중지), 사격 다음 시각, 벽 상태(0 없음, 1 창벽, 2 방패벽), 벽 위협 본 시각,
# 창벽 전 이동 명령, 인원, 총·쇠뇌, 장전됨, 창, 방패, 말 탄 사람, 위치 합 x·y(cm), 창벽 전 명령 위치 x·y(cm)
TS = dict(vst=100, vt=110, wst=120, wt=130, wprev=140, cnt=150, gun=160, rdy=170, spr=180, shd=190, mnt=200, sx=210, sy=220, wpx=230, wpy=240)
TEAM_SLOTS = range(100, 249)
# PoP·원본 슬롯
S_ROUT, S_COURAGE, S_BX, S_BY, S_SARCH_ON, S_SARCH_AT, S_SARCH_EP, S_RTC_HOLD = 15, 16, 1, 2, 420, 421, 11, 1210
RANGED = (8, 9, 16, 17)          # 활, 쇠뇌, 권총, 머스킷
GUNS = (9, 16, 17)               # ⑤ 대상: 쇠뇌, 권총, 머스킷(사용자 결정 '총과 쇠뇌')
SHIELD, POLE = 7, 4
COUCH = 0x80000000               # itp_couchable: 종류가 폴암이고 이 속성이 있으면 랜스
O_HOLD, O_CLOSER, O_SPREAD, O_HOLDFIRE, O_FIRE = 0, 7, 8, 12, 13      # mordr_*
KEEP_STEP, KEEP_MS = 400, 2000   # ④ 물러나는 거리(cm)·시간(ms)
KEEP_DZ = 150                    # ④ 높낮이 차가 이만큼(cm) 넘는 적(성벽 위·계단 위아래)은 보지 않는다
ROT_BACK, ROT_MAX = 150, 8000    # ⑤ 장전 중 물러나는 거리(cm)·최대 시간(ms)
VOL_MIN, VOL_READY, VOL_FIRE, VOL_WAIT = 4, 80, 2500, 6000
MORALE_K, MORALE_LEAD, LEAD_R = 8, 60, 2000
WALL_MIN, CAV_IN, CAV_OUT, CAV_BRACE, CAV_HIT, RNG_R, RNG_MIN, MELEE_R, WALL_HOLD = 6, 3000, 4000, 1000, 250, 8000, 3, 1000, 3000
BLK_R, BLK_BASE, BLK_SHIELD, BLK_MAX, BLK_MS, BLK_CD = 250, 50, 15, 85, 400, 600     # ⑧ 확률은 공격 한 번에 한 번 굴리는 값(사용자 결정 U22)
FEINT_P, FEINT_CD, KICK_R, KICK_P, KICK_CD = 30, 3000, 150, 25, 5000
TOWER_SLOTS = [(-600, 0), (-600, -200), (-600, -400), (-600, -600), (600, 0), (600, -200), (600, -400), (600, -600)]
TOWER_HURT, TOWER_C, TOWER_D = 35, 10, 20
SARCH_HIGH, SARCH_R, SARCH_STRONG, SARCH_LEAVE, SARCH_NEAR = 250, 4500, 40, 500, 500
P1, P2, P3, P4, P5 = 51, 52, 53, 54, 55     # 위치 레지스터

# 원본 스크립트 지문(기호 줄 sha1 앞 16자리, fin38 기준). 새 스크립트가 원본의 슬롯·변수 뜻에 기대므로 바뀌면 멈춘다.
# siege_move_archers_to_archer_positions는 19단계(rtc_split.py)가 병과 바꾸는 두 줄만 '나누기가 대형을 정하지 않은 병사'로 감싼 판이다(원본 ec0cfc71044ded11). 여기서 쓰는 슬롯 11·420·421 줄은 원본 그대로다
EXPECT = {'cf_siege_assign_men_to_belfry': '032f98c2985c70ed', 'siege_move_archers_to_archer_positions': 'b40a5ed657e98ca2',
          'decide_run_away_or_not': '2b4dd2a5aba66e7f', 'apply_death_effect_on_courage_scores': '881534a6717ec03d'}
BELFRY_ORIG = 'cf_siege_assign_men_to_belfry'
SHOOTER_COND = ['!eq pf_g_shooter_ai 0']
SHOOTER_CONS = ['call_script pf_shooter_ai']
EXCH_COND = ['!eq pf_g_weapon_exchanged 0']
EXCH_AT = 'item_get_type :l4 :l2'         # 무기 교체: 든 무기의 종류. 이 뒤에 '①이 켜져 있으면 원거리 무기 병사는 건너뜀'을 끼운다
# 두 훅이 걸려야 하는 전투 템플릿(입력에 pf_g_shooter_ai·pf_g_weapon_exchanged가 있을 때). 다르면 멈춘다
SHOOTER_MST = ['mst_lead_charge', 'mst_village_attack_bandits', 'mst_village_raid', 'mst_besiege_inner_battle_town_center',
               'mst_castle_attack_walls_defenders_sally']
EXCH_MST = ['mst_lead_charge', 'mst_village_attack_bandits', 'mst_village_raid', 'mst_besiege_inner_battle_castle',
            'mst_castle_attack_walls_defenders_sally', 'mst_castle_attack_walls_belfry', 'mst_castle_attack_walls_ladder']

TEXTS = [
    ('title', '병사 AI'),
    ('open', '병사 AI'),
    ('h_feat', '기능 (체크하면 켭니다)'),
    ('f_lock', '원거리 병사 무기 고정'),
    ('f_tower', '공성탑 밀기 개선'),
    ('f_morale', '사기와 패주 개선 (들판 전투)'),
    ('f_keep', '원거리 병사 거리 유지'),
    ('f_volley', 'AI 일제 사격과 교대 사격 (총, 쇠뇌)'),
    ('f_sarch', '공성 궁병 판단'),
    ('f_wall', 'AI 창벽과 방패벽'),
    ('f_melee', '근접 AI 강화 (막기, 발차기)'),
    ('h_num', '수치'),
    ('n_lock', '근접 무기로 바꾸는 거리 (m, 기본 4, 2~10)'),
    ('n_keep', '물러나기 시작하는 거리 (m, 기본 8, 4~20)'),
    ('n_block', '근접 막기 확률 보정 (%, 기본 100, 0~200)'),
    # {reg40?확인 창의 물음:평소 안내}. reg40 = sai_ui_ask
    ('note', '{reg40?모든 설정을 기본값으로 되돌립니다.^켜기 8개와 수치 3개가 처음 값이 됩니다.:일제 사격, 창벽과 방패벽, 공성 궁병은^AI 팀(동맹과 적)에만 씁니다.^물러나기 거리는 근접 전환 거리 + 2 m^아래로는 쓰이지 않습니다.^바꾼 설정은 다음 전투부터 적용됩니다.}'),
    ('reset', '기본값'),
    ('done', '완료'),
]
Q = {k: f'qstr_sai_{k}' for k, _ in TEXTS}
DPL_TEXTS = ['qstr_dpl_r_esc', 'qstr_dpl_ok', 'qstr_dpl_cancel']      # 설정 화면이 빌려 쓰는 20단계 외교의 문구(새 문구를 더하지 않으려고)
POPUP_MESHES = ['mesh_oso_popup', 'mesh_oso_button', 'mesh_oso_button_down']     # 확인 창이 쓰는 판과 긴 버튼(8b단계)
NAMES = ['sai_start', 'sai_near_enemy', 'sai_lock_tick', 'sai_keep_tick', 'sai_volley_tick', 'sai_wall_tick', 'sai_melee_tick',
         'sai_morale_tick', 'cf_sai_belfry', 'sai_sarch_tick']


def iff(*body):
    return ['try_begin', *body, 'end_try']


def one_of(v, vals):
    """v가 vals 가운데 하나(or 묶음)."""
    return [*[f'or:eq {v} {x}' for x in vals[:-1]], f'eq {v} {vals[-1]}']


def none_of(v, vals):
    return [f'!eq {v} {x}' for x in vals]


def wield_type(dst, a, tmp, hand=0):
    """a가 든 무기(hand 0 오른손, 1 왼손)의 종류를 dst에(없으면 0)."""
    return [f'assign {dst} 0', *iff(f'agent_get_wielded_item {tmp} {a} {hand}', f'gt {tmp} 0', f'item_get_type {dst} {tmp}')]


def ranged_item(dst, a, k, it, ty):
    """a의 무기 칸 0~3에서 원거리 무기(RANGED)를 dst에(없으면 -1)."""
    return [f'assign {dst} -1', f'try_for_range {k} 0 4', f'agent_get_item_slot {it} {a} {k}', f'gt {it} 0', f'item_get_type {ty} {it}',
            *one_of(ty, RANGED), f'assign {dst} {it}', 'end_try']


def ranged_ammo(dst, a, wtype, k, it, ty, n, tmp):
    """a의 무기 칸 0~3에서 wtype(원거리 무기 종류)에 맞는 탄 종류(활 8 → 화살 5, 쇠뇌 9 → 쇠뇌살 6, 그 밖 → 총알 18)인 칸의 탄 수를 모두 더해 dst에."""
    return [f'assign {dst} 0', f'assign {n} 18', *iff(f'eq {wtype} 8', f'assign {n} 5'), *iff(f'eq {wtype} 9', f'assign {n} 6'),
            f'try_for_range {k} 0 4', f'agent_get_item_slot {it} {a} {k}', f'gt {it} 0', f'item_get_type {ty} {it}', f'eq {ty} {n}',
            f'agent_get_ammo_for_slot {tmp} {a} {k}', f'val_add {dst} {tmp}', 'end_try']


def ranged_ready(dst, a, k, it, ty, k2, it2, ty2, n, tmp, am):
    """a의 무기 칸 0~3에서 맞는 탄이 남은 원거리 무기를 dst에(없으면 -1). 여럿이면 뒤 칸."""
    return [f'assign {dst} -1', f'try_for_range {k} 0 4', f'agent_get_item_slot {it} {a} {k}', f'gt {it} 0', f'item_get_type {ty} {it}', *one_of(ty, RANGED),
            *ranged_ammo(am, a, ty, k2, it2, ty2, n, tmp), f'gt {am} 0', f'assign {dst} {it}', 'end_try']


def has_shield(dst, a, k, it, ty):
    return [f'assign {dst} 0', f'try_for_range {k} 0 4', f'agent_get_item_slot {it} {a} {k}', f'gt {it} 0', f'item_get_type {ty} {it}',
            f'eq {ty} {SHIELD}', f'assign {dst} 1', 'end_try']


def pteam_update():
    return ['get_player_agent_no :l99', *iff('ge :l99 0', 'agent_get_team sai_pteam :l99')]


# sai_near_enemy가 reg0~reg3에 답을 주므로, 그것을 부르는 주기 스크립트(s_lock·s_keep·s_wall·s_melee·s_sarch)는 이 둘로 감싼다
REG_SAVE = [f'assign :l{92 + k} reg{k}' for k in range(4)]      # 주기 스크립트 첫머리: reg0~reg3을 지역 변수에 담는다
REG_LOAD = [f'assign reg{k} :l{92 + k}' for k in range(4)]      # 끝: 되돌린다


def hidden_body(dst):
    """자유 카메라 중 세지 않을 사람을 dst에: 전장 지휘의 대역(rtc_dec)이 살아 있으면 지면 밑에 숨긴 플레이어 몸(rtc_ag), 아니면 -1."""
    return [f'assign {dst} -1', *iff('ge rtc_dec 0', 'agent_is_alive rtc_dec', 'ge rtc_ag 0', f'assign {dst} rtc_ag')]


def ts_get(dst, team, key, div, tmp=':l98'):
    return [f'store_add {tmp} {div} {TS[key]}', f'team_get_slot {dst} {team} {tmp}']


def ts_set(team, key, div, val, tmp=':l98'):
    return [f'store_add {tmp} {div} {TS[key]}', f'team_set_slot {team} {tmp} {val}']


# ------------------------------------------------------------------ 스크립트
def s_start():
    """전투 시작: 설정을 실제 값으로(근접 전환 거리 cm, 거리 유지 시작 cm = 근접 전환 + 2 m 이상, 막기 보정 %), 플레이어 팀."""
    (lk, lk0, lk1, lk2), (kp, kp0, kp1, kp2), (bk, bk0, bk1, bk2) = NUMS
    return [f'store_add sai_lock_cm {NV[lk]} {lk0}', f'val_clamp sai_lock_cm {lk1} {lk2 + 1}', 'val_mul sai_lock_cm 100',
            f'store_add sai_keep_cm {NV[kp]} {kp0}', f'val_clamp sai_keep_cm {kp1} {kp2 + 1}', 'val_mul sai_keep_cm 100',
            'store_add :l0 sai_lock_cm 200', 'val_max sai_keep_cm :l0',
            f'store_add sai_block_pct {NV[bk]} {bk0}', f'val_clamp sai_block_pct {bk1} {bk2 + 1}',
            'assign sai_pteam -1', *pteam_update()]


def s_near_enemy():
    """가장 가까운 적(엔진 적 캐시): reg0 거리(cm, 없으면 1000000), reg1 그 적(-1), reg2 가장 가까운 말 탄 적의 거리, reg3 그 적."""
    return ['store_script_param_1 :l0', 'assign reg0 1000000', 'assign reg1 -1', 'assign reg2 1000000', 'assign reg3 -1',
            f'agent_get_position {P1} :l0', 'agent_ai_get_num_cached_enemies :l1 :l0',
            'try_for_range :l2 0 :l1', 'agent_ai_get_cached_enemy :l3 :l0 :l2', 'ge :l3 0', 'agent_is_alive :l3', 'agent_is_human :l3',
            f'agent_get_position {P2} :l3', f'get_distance_between_positions :l4 {P1} {P2}',
            *iff('!ge :l4 reg0', 'assign reg0 :l4', 'assign reg1 :l3'),
            *iff('!ge :l4 reg2', 'agent_get_horse :l5 :l3', 'ge :l5 0', 'assign reg2 :l4', 'assign reg3 :l3'),
            'end_try']


def s_lock():
    """① 맞는 탄이 남은 원거리 무기가 있고 대형 무기 명령이 근접·둔기가 아니며 가장 가까운 적이 근접 전환 거리 밖이면 무기 전환을 막는다.
    근접 무기를 들고 있고 적이 그보다 2 m 넘게 멀면 잠금을 잠깐 풀고 원거리 무기를 다시 든다. 조건이 깨지면 푼다.
    말을 타고 랜스를 가진 병사는 잠그지 않는다(원본 AI가 활과 랜스를 스스로 고른다, 사용자 결정 U6)."""
    return [*REG_SAVE, 'try_for_agents :l0', 'agent_is_alive :l0', 'agent_is_human :l0', 'agent_is_non_player :l0',
            *ranged_ready(':l1', ':l0', ':l2', ':l3', ':l4', ':l16', ':l17', ':l18', ':l19', ':l20', ':l21'),
            'assign :l14 0',                                                               # 1 = 말을 타고 무기 칸에 랜스를 가짐
            *iff('ge :l1 0', 'agent_get_horse :l15 :l0', 'ge :l15 0',
                 'try_for_range :l22 0 4', 'agent_get_item_slot :l23 :l0 :l22', 'gt :l23 0', 'item_get_type :l24 :l23', f'eq :l24 {POLE}',
                 f'item_has_property :l23 {COUCH}', 'assign :l14 1', 'end_try'),
            'assign :l5 0',
            *iff('ge :l1 0', 'eq :l14 0', 'agent_get_team :l7 :l0', 'agent_get_division :l8 :l0',
                 'team_get_weapon_usage_order :l9 :l7 :l8', '!eq :l9 1', '!eq :l9 2',
                 'call_script sai_near_enemy :l0', 'gt reg0 sai_lock_cm', 'assign :l5 1', 'assign :l10 reg0'),
            'try_begin', 'eq :l5 1',
            *iff(*wield_type(':l12', ':l0', ':l11'), *none_of(':l12', RANGED), 'store_add :l13 sai_lock_cm 200', 'gt :l10 :l13',
                 'agent_ai_set_can_weapon_switch :l0 1', 'agent_set_wielded_item :l0 :l1'),
            'agent_ai_set_can_weapon_switch :l0 0', f'agent_set_slot :l0 {SL_LOCK} 1',
            ELSE, f'agent_slot_eq :l0 {SL_LOCK} 1', 'agent_ai_set_can_weapon_switch :l0 1', f'agent_set_slot :l0 {SL_LOCK} 0', 'end_try',
            'end_try', *REG_LOAD]


def s_keep():
    """④ 말 없는 원거리 병사(원거리 무기를 들고 탄이 있음)가, 근접 무기를 든 적이 근접 전환 거리와 거리 유지 시작 거리 사이에 오면
    적 반대쪽 KEEP_STEP으로 KEEP_MS 동안 물러난다(공격 허용 지정 목적지). 도주·전장 지휘가 붙잡음·교대 사격·공성 궁병·공성탑·공성 수비 궁병은 건드리지 않는다.
    대형 이동 명령이 제자리 정지(11)·후퇴(14)이면 물러나지 않는다. 적과 높낮이 차가 KEEP_DZ를 넘으면 물러나지 않고,
    물러날 자리는 병사 자신의 높이로 둔다(성 안 바닥·계단에서 땅 높이로 끌려가지 않게). 성벽 공격 전투(SIEGE_MST)에는 붙이지 않는다(agent_triggers)."""
    return [*REG_SAVE, 'store_application_time :l20', 'set_fixed_point_multiplier 100',
            'try_for_agents :l0', 'agent_is_alive :l0', 'agent_is_human :l0', 'agent_is_non_player :l0',
            f'agent_get_slot :l1 :l0 {SL_KEEP}',
            'try_begin', 'gt :l1 0', 'ge :l20 :l1', *iff(f'agent_slot_eq :l0 {S_RTC_HOLD} 0', 'agent_clear_scripted_mode :l0'), f'agent_set_slot :l0 {SL_KEEP} 0',
            ELSE, 'eq :l1 0',
            f'agent_slot_eq :l0 {S_ROUT} 0', f'agent_slot_eq :l0 {S_RTC_HOLD} 0', f'agent_slot_eq :l0 {SL_ROT} 0', f'agent_slot_eq :l0 {SL_SARCH} 0',
            f'agent_slot_eq :l0 {S_BX} 0', f'agent_slot_eq :l0 {S_SARCH_ON} 0', 'agent_get_horse :l2 :l0', 'eq :l2 -1',
            *wield_type(':l4', ':l0', ':l3'), *one_of(':l4', RANGED), *ranged_ammo(':l5', ':l0', ':l4', ':l30', ':l31', ':l32', ':l33', ':l34'), 'gt :l5 0',
            'agent_get_team :l6 :l0', 'agent_get_division :l7 :l0', 'team_get_movement_order :l8 :l6 :l7', '!eq :l8 11', '!eq :l8 14',
            'call_script sai_near_enemy :l0', 'gt reg0 sai_lock_cm', '!ge reg0 sai_keep_cm', 'assign :l9 reg0', 'assign :l10 reg1',
            *wield_type(':l12', ':l10', ':l11'), *none_of(':l12', (*RANGED, 10)),
            f'agent_get_position {P3} :l0', f'agent_get_position {P4} :l10',
            f'position_get_x :l13 {P3}', f'position_get_y :l14 {P3}', f'position_get_x :l15 {P4}', f'position_get_y :l16 {P4}',
            f'position_get_z :l21 {P3}', f'position_get_z :l22 {P4}', 'val_sub :l21 :l22', 'val_abs :l21', f'!ge :l21 {KEEP_DZ}',
            'store_sub :l17 :l13 :l15', 'store_sub :l18 :l14 :l16', f'val_mul :l17 {KEEP_STEP}', 'val_div :l17 :l9', f'val_mul :l18 {KEEP_STEP}', 'val_div :l18 :l9',
            'val_add :l13 :l17', 'val_add :l14 :l18', f'position_set_x {P3} :l13', f'position_set_y {P3} :l14',
            f'agent_set_scripted_destination :l0 {P3} 0', f'store_add :l19 :l20 {KEEP_MS}', f'agent_set_slot :l0 {SL_KEEP} :l19',
            'end_try', 'end_try', *REG_LOAD]


def clear_team_slots(keys):
    return ['try_for_range :l90 0 4', 'try_for_range :l91 0 9', *[x for k in keys for x in ts_set(':l90', k, ':l91', 0)], 'end_try', 'end_try']


def s_volley():
    """⑤ AI 팀(플레이어 팀이 아닌 팀)의 대형마다 인원·총과 쇠뇌·장전된 수를 센다(한 번 훑기). 총·쇠뇌가 VOL_MIN명 이상이고 절반 이상인 대형은
    VOL_READY% 장전되면(또는 중지 VOL_WAIT ms 뒤) 발사 VOL_FIRE ms, 다시 사격 중지. 대형이 조건에서 벗어나면 중지였던 것을 발사로 되돌린다.
    교대 사격: 사격을 다루는 대형(상태 0이 아님)의 말 없는 총·쇠뇌 병사는 장전 중이면 ROT_BACK 뒤로, 장전이 끝나거나 ROT_MAX가 지나면 대형 자리로.
    인자 1 = 교대 이동을 함, 0 = 안 함(성벽 공격: 발사·중지 명령만). 공성 수비 궁병(슬롯 420)은 인자 1에서도 물러나지 않는다."""
    return ['store_script_param_1 :l40', 'store_application_time :l20', *pteam_update(), 'set_fixed_point_multiplier 100',
            *clear_team_slots(['cnt', 'gun', 'rdy']),
            'try_for_agents :l0', 'agent_is_alive :l0', 'agent_is_human :l0', 'agent_get_team :l1 :l0', '!eq :l1 sai_pteam', 'agent_get_division :l2 :l0',
            *ts_get(':l3', ':l1', 'cnt', ':l2'), 'val_add :l3 1', *ts_set(':l1', 'cnt', ':l2', ':l3'),
            'agent_get_attack_action :l6 :l0', *wield_type(':l5', ':l0', ':l4'), 'assign :l11 0',
            *iff(*one_of(':l5', GUNS), 'assign :l11 1', *ts_get(':l3', ':l1', 'gun', ':l2'), 'val_add :l3 1', *ts_set(':l1', 'gun', ':l2', ':l3'),
                 *iff('!eq :l6 5', *ts_get(':l3', ':l1', 'rdy', ':l2'), 'val_add :l3 1', *ts_set(':l1', 'rdy', ':l2', ':l3'))),
            # 교대 사격(물러난 병사는 무기를 바꿨어도 풀어 준다)
            *ts_get(':l7', ':l1', 'vst', ':l2'),
            f'agent_get_slot :l8 :l0 {SL_ROT}',
            'try_begin', 'gt :l8 0', 'try_begin', '!or:eq :l6 5', 'or:ge :l20 :l8', 'eq :l11 0', *iff(f'agent_slot_eq :l0 {S_RTC_HOLD} 0', 'agent_clear_scripted_mode :l0'), f'agent_set_slot :l0 {SL_ROT} 0',
            f'agent_set_slot :l0 {SL_SARCH} 0', 'end_try',
            ELSE, 'eq :l40 1', f'agent_slot_eq :l0 {S_SARCH_ON} 0', '!eq :l7 0', 'eq :l11 1', 'eq :l6 5', 'agent_is_non_player :l0', 'agent_get_horse :l9 :l0', 'eq :l9 -1',
            f'agent_slot_eq :l0 {S_RTC_HOLD} 0', f'agent_slot_eq :l0 {SL_KEEP} 0', f'agent_slot_eq :l0 {SL_SARCH} 0', f'agent_slot_eq :l0 {S_BX} 0', f'agent_slot_eq :l0 {S_ROUT} 0',
            f'agent_get_position {P3} :l0', f'position_move_y {P3} -{ROT_BACK}', f'agent_set_scripted_destination :l0 {P3} 0',
            f'store_add :l8 :l20 {ROT_MAX}', f'agent_set_slot :l0 {SL_ROT} :l8', 'end_try',
            'end_try',
            'set_show_messages 0',
            'try_for_range :l1 0 4', '!eq :l1 sai_pteam', 'try_for_range :l2 0 9',
            *ts_get(':l3', ':l1', 'cnt', ':l2'), *ts_get(':l4', ':l1', 'gun', ':l2'), *ts_get(':l5', ':l1', 'rdy', ':l2'),
            *ts_get(':l6', ':l1', 'vst', ':l2'), *ts_get(':l7', ':l1', 'vt', ':l2'),
            'try_begin', f'ge :l4 {VOL_MIN}', 'store_mul :l8 :l4 2', 'ge :l8 :l3',
            'try_begin', 'eq :l6 1', 'ge :l20 :l7', f'team_give_order :l1 :l2 {O_HOLDFIRE}', *ts_set(':l1', 'vst', ':l2', 2),
            f'store_add :l9 :l20 {VOL_WAIT}', *ts_set(':l1', 'vt', ':l2', ':l9'),
            ELSE, '!eq :l6 1', 'store_mul :l9 :l5 100', f'store_mul :l10 :l4 {VOL_READY}', 'try_begin', 'or:ge :l9 :l10', 'ge :l20 :l7',
            f'team_give_order :l1 :l2 {O_FIRE}', *ts_set(':l1', 'vst', ':l2', 1), f'store_add :l9 :l20 {VOL_FIRE}', *ts_set(':l1', 'vt', ':l2', ':l9'), 'end_try',
            'end_try',
            ELSE, 'gt :l6 0', *iff('eq :l6 2', f'team_give_order :l1 :l2 {O_FIRE}'), *ts_set(':l1', 'vst', ':l2', 0), 'end_try',
            'end_try', 'end_try',
            'set_show_messages 1']


def s_wall():
    """⑦ AI 팀 보병 대형(WALL_MIN명 이상, 말 탄 사람 절반 아래)마다 창·방패·말·위치를 센다. 대형 가운데에서 적 기병(CAV_IN 안·CAV_OUT 안),
    근접전(MELEE_R 안의 적), 원거리 적(RNG_R 안) 수를 본다.
    창벽(창이 절반 이상, 기병 CAV_IN 안): 이동 명령과 명령 위치를 기억하고 가운데에 고수 + 밀집. 창병은 기병이 CAV_BRACE 안이면 찌르기 준비, CAV_HIT 안이면 놓는다.
    기병이 CAV_OUT 밖으로 WALL_HOLD ms가 지나면 산개 + 원래 명령 위치와 이동 명령.
    방패벽(방패가 절반 이상, 근접전이 아니고 원거리 적 RNG_MIN명 이상): 밀집, 방패병은 근접 적이 3 m 밖이면 위로 막기. 조건이 WALL_HOLD ms 깨지면 산개.
    방패벽 중에도 창벽 조건을 먼저 본다(기병이 오면 창벽으로 바꾼다)."""
    acc = ['cnt', 'spr', 'shd', 'mnt', 'sx', 'sy']

    def add(key, val):
        return [*ts_get(':l3', ':l1', key, ':l2'), f'val_add :l3 {val}', *ts_set(':l1', key, ':l2', ':l3')]
    enter = ['team_get_movement_order :l27 :l1 :l2', *ts_set(':l1', 'wprev', ':l2', ':l27'),          # 창벽에 들어가기
             f'team_get_order_position {P4} :l1 :l2', f'position_get_x :l31 {P4}', f'position_get_y :l32 {P4}',
             *ts_set(':l1', 'wpx', ':l2', ':l31'), *ts_set(':l1', 'wpy', ':l2', ':l32'),
             f'team_set_order_position :l1 :l2 {P5}', f'team_give_order :l1 :l2 {O_HOLD}', f'team_give_order :l1 :l2 {O_CLOSER}',
             *ts_set(':l1', 'wst', ':l2', 1), *ts_set(':l1', 'wt', ':l2', ':l20')]
    return [*REG_SAVE, 'store_application_time :l20', *pteam_update(), 'set_fixed_point_multiplier 100', *clear_team_slots(acc),
            'try_for_agents :l0', 'agent_is_alive :l0', 'agent_is_human :l0', 'agent_get_team :l1 :l0', '!eq :l1 sai_pteam', 'agent_get_division :l2 :l0',
            *add('cnt', 1), f'agent_get_position {P1} :l0', f'position_get_x :l4 {P1}', f'position_get_y :l5 {P1}', *add('sx', ':l4'), *add('sy', ':l5'),
            *iff('agent_get_horse :l6 :l0', 'ge :l6 0', *add('mnt', 1)),
            *wield_type(':l8', ':l0', ':l7'), *iff(f'eq :l8 {POLE}', *add('spr', 1)),
            *wield_type(':l9', ':l0', ':l7', 1), *iff(f'eq :l9 {SHIELD}', *add('shd', 1)),
            # 지난 판정의 벽 상태로 병사 자세
            *ts_get(':l10', ':l1', 'wst', ':l2'), f'agent_get_slot :l30 :l0 {SL_BRACE}',
            *iff('or:gt :l10 0', 'eq :l30 1', 'agent_is_non_player :l0', 'call_script sai_near_enemy :l0',
                 'try_begin', 'eq :l10 1', f'eq :l8 {POLE}', f'!gt reg2 {CAV_BRACE}', f'agent_slot_eq :l0 {S_ROUT} 0',
                 'try_begin', f'!gt reg2 {CAV_HIT}', 'agent_set_attack_action :l0 0 0', f'agent_set_slot :l0 {SL_BRACE} 0',
                 ELSE, 'agent_set_attack_action :l0 0 1', f'agent_set_slot :l0 {SL_BRACE} 1', 'end_try',
                 ELSE, 'eq :l30 1', 'agent_set_attack_action :l0 -2 0', f'agent_set_slot :l0 {SL_BRACE} 0', 'end_try',
                 *iff('eq :l10 2', f'eq :l9 {SHIELD}', 'gt reg0 300', f'agent_slot_eq :l0 {S_ROUT} 0', 'agent_set_defend_action :l0 3 1100')),
            'end_try',
            'set_show_messages 0',
            'try_for_range :l1 0 4', '!eq :l1 sai_pteam', 'try_for_range :l2 0 9',
            *ts_get(':l3', ':l1', 'cnt', ':l2'), *ts_get(':l4', ':l1', 'mnt', ':l2'), *ts_get(':l10', ':l1', 'wst', ':l2'),
            'try_begin', 'try_begin', f'!ge :l3 {WALL_MIN}', 'assign :l11 0', ELSE, 'store_mul :l11 :l4 2', '!ge :l11 :l3', 'assign :l11 1', ELSE, 'assign :l11 0', 'end_try',
            'try_begin', 'or:eq :l11 1', 'gt :l10 0',
            *ts_get(':l5', ':l1', 'spr', ':l2'), *ts_get(':l6', ':l1', 'shd', ':l2'), *ts_get(':l7', ':l1', 'sx', ':l2'), *ts_get(':l8', ':l1', 'sy', ':l2'),
            'val_max :l3 1', 'val_div :l7 :l3', 'val_div :l8 :l3', 'init_position {}'.format(P5), f'position_set_x {P5} :l7', f'position_set_y {P5} :l8',
            f'position_set_z_to_ground_level {P5}',
            'assign :l12 0', 'assign :l13 0', 'assign :l14 0', 'assign :l15 0',      # 기병 CAV_IN 안, 기병 CAV_OUT 안, 근접전, 원거리 적 수
            'try_for_agents :l16', 'agent_is_alive :l16', 'agent_is_human :l16', 'agent_get_team :l17 :l16', 'teams_are_enemies :l17 :l1',
            f'agent_get_position {P2} :l16', f'get_distance_between_positions :l18 {P5} {P2}',
            *iff(f'!gt :l18 {MELEE_R}', 'assign :l14 1'),
            *iff('agent_get_horse :l19 :l16', 'ge :l19 0', *iff(f'!gt :l18 {CAV_OUT}', 'assign :l13 1'), *iff(f'!gt :l18 {CAV_IN}', 'assign :l12 1')),
            *iff(f'!gt :l18 {RNG_R}', *wield_type(':l21', ':l16', ':l19'), *one_of(':l21', RANGED), 'val_add :l15 1'),
            'end_try',
            'assign :l22 0', 'assign :l23 0',                                          # 창벽 조건, 방패벽 조건
            *iff('eq :l11 1', 'store_mul :l24 :l5 2', 'ge :l24 :l3', 'eq :l12 1', 'assign :l22 1'),
            *iff('eq :l11 1', 'store_mul :l24 :l6 2', 'ge :l24 :l3', 'eq :l14 0', f'ge :l15 {RNG_MIN}', 'assign :l23 1'),
            *ts_get(':l25', ':l1', 'wt', ':l2'), 'store_sub :l26 :l20 :l25',
            'try_begin', 'eq :l10 0',
            'try_begin', 'eq :l22 1', *enter,
            ELSE, 'eq :l23 1', f'team_give_order :l1 :l2 {O_CLOSER}', *ts_set(':l1', 'wst', ':l2', 2), *ts_set(':l1', 'wt', ':l2', ':l20'), 'end_try',
            ELSE, 'eq :l10 1',
            'try_begin', 'eq :l13 1', 'eq :l11 1', *ts_set(':l1', 'wt', ':l2', ':l20'),
            ELSE, f'gt :l26 {WALL_HOLD}', f'team_give_order :l1 :l2 {O_SPREAD}', *ts_get(':l31', ':l1', 'wpx', ':l2'), *ts_get(':l32', ':l1', 'wpy', ':l2'),
            f'init_position {P4}', f'position_set_x {P4} :l31', f'position_set_y {P4} :l32', f'position_set_z_to_ground_level {P4}', f'team_set_order_position :l1 :l2 {P4}',
            *ts_get(':l27', ':l1', 'wprev', ':l2'), 'team_give_order :l1 :l2 :l27',
            *ts_set(':l1', 'wst', ':l2', 0), 'end_try',
            ELSE, 'eq :l10 2',
            'try_begin', 'eq :l22 1', *enter,                                          # 방패벽은 이동 명령을 바꾸지 않으므로 지금 명령이 원래 명령
            ELSE, 'eq :l23 1', *ts_set(':l1', 'wt', ':l2', ':l20'),
            ELSE, f'gt :l26 {WALL_HOLD}', f'team_give_order :l1 :l2 {O_SPREAD}', *ts_set(':l1', 'wst', ':l2', 0), 'end_try',
            'end_try',
            'end_try', 'end_try',
            'end_try', 'end_try',
            'set_show_messages 1', *REG_LOAD]


def s_melee():
    """⑧ 근접 무기를 든 병사(도주 아님)와 BLK_R 안의 가장 가까운 적.
    막기: 적이 자신에게 공격 준비·내리치는 중이고 자신은 공격 중이 아니면 확률(BLK_BASE + 숙련/5, 방패 +BLK_SHIELD, 최대 BLK_MAX, 보정 % 곱)로 그 방향을 BLK_MS 막는다.
    방향 바꾸기: 자신이 공격 준비 중이고 적이 막고 있으면 FEINT_P%로 다른 방향(FEINT_CD 대기).
    발차기: 둘 다 말이 없고 KICK_R 안, 적이 막고 있거나 방패를 들었고 자신이 공격 중이 아니면 KICK_P%(KICK_CD 대기). 방패 밀치기도 이것으로 한다.
    굴림은 '한 번'에 한 번만(사용자 결정 U7). 막기: 적의 공격 한 번(SL_SEEN에 공격자와 동작을 적고, 공격자가 바뀌거나 내리침 뒤 새로 준비하면 새 공격).
    방향 바꾸기: 자신의 공격 준비 한 번(SL_FSEEN). 발차기: 같은 적에게 발차기 조건이 이어지는 한 번(SL_KSEEN, 자신의 공격 사이 틈마다). 막기를 건 주기에는 굴리지 않는다.
    알려진 한계: 적이 준비를 풀었다가 한 주기(0.3초) 안에 다시 준비해 두 번 모두 동작 1로만 읽히면 같은 공격으로 본다. 적이 BLK_R 경계를 넘나들면 넘어올 때마다 새 공격으로 본다."""
    return [*REG_SAVE, 'store_application_time :l20',
            'try_for_agents :l0', 'agent_is_alive :l0', 'agent_is_human :l0', 'agent_is_non_player :l0',
            'assign :l36 0', 'assign :l35 0',                                              # :l36 = 1이면 ⑧ 대상, :l35 = 1이면 이번 주기에 막기를 걺(SAI-C16)
            *iff(f'agent_slot_eq :l0 {S_ROUT} 0', *wield_type(':l2', ':l0', ':l1'), 'is_between :l2 2 5',
                 'call_script sai_near_enemy :l0', f'!gt reg0 {BLK_R}', 'assign :l3 reg0', 'assign :l4 reg1', 'assign :l36 1'),
            'try_begin', 'eq :l36 0',                                                      # 대상이 아니면 굴림 기록을 지운다
            f'agent_set_slot :l0 {SL_SEEN} 0', f'agent_set_slot :l0 {SL_FSEEN} 0', f'agent_set_slot :l0 {SL_KSEEN} 0',
            ELSE,
            'agent_get_attack_action :l5 :l4', 'agent_get_attack_action :l6 :l0', 'agent_get_defend_action :l7 :l4',
            # 1. 막기: 적의 공격 한 번에 한 번
            'assign :l21 0',                                                               # 1 = 적이 자신을 노리고 준비·내리침 중
            *iff(*one_of(':l5', (1, 2)), 'agent_ai_get_look_target :l8 :l4', 'eq :l8 :l0', 'assign :l21 1'),
            'try_begin', 'eq :l21 0', f'agent_set_slot :l0 {SL_SEEN} 0',
            ELSE,
            f'agent_get_slot :l22 :l0 {SL_SEEN}', 'store_add :l23 :l4 1', 'val_mul :l23 4', 'store_add :l24 :l23 :l5',     # :l24 = 지금 쓸 기록
            'store_div :l25 :l22 4', 'val_mul :l25 4', 'store_sub :l26 :l22 :l25',                                        # :l25 = 기록의 공격자 부분, :l26 = 기록의 동작
            'assign :l27 1',                                                               # 1 = 새 공격
            *iff('eq :l25 :l23', 'assign :l27 0', 'eq :l26 2', 'eq :l5 1', 'assign :l27 1'),
            'try_begin', 'eq :l27 0', f'agent_set_slot :l0 {SL_SEEN} :l24',                 # 같은 공격: 동작만 새로 적는다
            ELSE, '!eq :l6 1', '!eq :l6 2', f'agent_get_slot :l9 :l0 {SL_BLK}', 'ge :l20 :l9',
            f'agent_set_slot :l0 {SL_SEEN} :l24',                                          # 굴리기 전에 기록
            'agent_get_troop_id :l10 :l0', 'store_sub :l11 :l2 2', 'store_proficiency_level :l12 :l10 :l11', 'store_div :l13 :l12 5', f'val_add :l13 {BLK_BASE}',
            *wield_type(':l15', ':l0', ':l14', 1), *iff(f'eq :l15 {SHIELD}', f'val_add :l13 {BLK_SHIELD}'),
            f'val_min :l13 {BLK_MAX}', 'val_mul :l13 sai_block_pct', 'val_div :l13 100',
            'store_random_in_range :l16 0 100', '!ge :l16 :l13', 'agent_get_action_dir :l17 :l4', 'ge :l17 0',
            f'agent_set_defend_action :l0 :l17 {BLK_MS}', f'store_add :l9 :l20 {BLK_CD}', f'agent_set_slot :l0 {SL_BLK} :l9', 'assign :l35 1',
            'end_try',
            'end_try',
            # 2. 방향 바꾸기: 자신의 공격 준비 한 번에 한 번
            'try_begin', '!eq :l6 1', f'agent_set_slot :l0 {SL_FSEEN} 0',
            ELSE, f'agent_slot_eq :l0 {SL_FSEEN} 0', 'ge :l7 1', f'agent_get_slot :l9 :l0 {SL_FEINT}', 'ge :l20 :l9',
            f'agent_set_slot :l0 {SL_FSEEN} 1',
            'store_random_in_range :l16 0 100', f'!ge :l16 {FEINT_P}', 'agent_get_action_dir :l17 :l0', 'ge :l17 0',
            'store_random_in_range :l18 1 4', 'val_add :l17 :l18', 'val_mod :l17 4', 'agent_set_attack_action :l0 :l17 1',
            f'store_add :l9 :l20 {FEINT_CD}', f'agent_set_slot :l0 {SL_FEINT} :l9',
            'end_try',
            # 3. 발차기: 조건이 이어지는 한 번에 한 번
            'assign :l28 0',                                                               # 1 = 발차기 조건이 맞음
            *iff(f'!gt :l3 {KICK_R}', 'agent_get_horse :l18 :l0', 'eq :l18 -1', 'agent_get_horse :l18 :l4', 'eq :l18 -1', '!eq :l6 1', '!eq :l6 2',
                 'assign :l19 0', *iff('ge :l7 1', 'assign :l19 1'), *wield_type(':l15', ':l4', ':l14', 1), *iff(f'eq :l15 {SHIELD}', 'assign :l19 1'), 'eq :l19 1',
                 'assign :l28 1'),
            'store_add :l29 :l4 1',
            'try_begin', 'eq :l28 0', f'agent_set_slot :l0 {SL_KSEEN} 0',
            ELSE, 'eq :l35 0', f'agent_get_slot :l30 :l0 {SL_KSEEN}', '!eq :l30 :l29', f'agent_get_slot :l9 :l0 {SL_KICK}', 'ge :l20 :l9',
            f'agent_set_slot :l0 {SL_KSEEN} :l29',
            'store_random_in_range :l16 0 100', f'!ge :l16 {KICK_P}', 'agent_kick :l0', f'store_add :l9 :l20 {KICK_CD}', f'agent_set_slot :l0 {SL_KICK} :l9',
            'end_try',
            'end_try',
            'end_try', *REG_LOAD]


def s_morale(decoy):
    """③ 들판 전투: 도주하지 않은 사람 수로 아군 쪽 비율(%)을 낸다. 플레이어·대역이 아닌 병사마다 용기(슬롯 16)에 (자기 편 비율 - 50) x MORALE_K,
    자기 팀 지휘관(team_get_leader, 자신이 아님)이 LEAD_R 안이면 + MORALE_LEAD. 용기는 -20000~20000.
    자유 카메라 중에는 지면 밑에 숨긴 플레이어 몸을 세지 않고, 그 몸이 지휘관이면 대역의 위치로 거리를 잰다."""
    return [*hidden_body(':l13'), 'assign :l1 0', 'assign :l2 0',
            'try_for_agents :l0', 'agent_is_alive :l0', 'agent_is_human :l0', '!eq :l0 :l13', f'agent_slot_eq :l0 {S_ROUT} 0',
            'try_begin', 'agent_is_ally :l0', 'val_add :l1 1', ELSE, 'val_add :l2 1', 'end_try', 'end_try',
            'store_add :l3 :l1 :l2', 'gt :l3 0', 'store_mul :l4 :l1 100', 'val_div :l4 :l3', 'store_sub :l5 100 :l4',
            'try_for_agents :l0', 'agent_is_alive :l0', 'agent_is_human :l0', 'agent_is_non_player :l0',
            *([f'agent_get_troop_id :l6 :l0', f'!eq :l6 {decoy}'] if decoy else []),
            'try_begin', 'agent_is_ally :l0', 'assign :l7 :l4', ELSE, 'assign :l7 :l5', 'end_try',
            'store_sub :l8 :l7 50', f'val_mul :l8 {MORALE_K}',
            *iff('agent_get_team :l9 :l0', 'team_get_leader :l10 :l9', 'ge :l10 0', '!eq :l10 :l0', 'agent_is_alive :l10', *iff('eq :l10 :l13', 'assign :l10 rtc_dec'),
                 f'agent_get_position {P1} :l0', f'agent_get_position {P2} :l10', f'get_distance_between_positions :l11 {P1} {P2}',
                 f'!gt :l11 {LEAD_R}', f'val_add :l8 {MORALE_LEAD}'),
            f'agent_get_slot :l12 :l0 {S_COURAGE}', 'val_add :l12 :l8', 'val_clamp :l12 -20000 20001', f'agent_set_slot :l0 {S_COURAGE} :l12',
            'end_try']


def s_belfry():
    """② 원본 cf_siege_assign_men_to_belfry를 새로 쓴 것(같은 변수·슬롯 1·2·같은 끝 처리). 자리 TOWER_SLOTS(8개).
    미는 병사 가운데 체력 TOWER_HURT% 아래는 자리를 비우고(SL_TOWER 1) 다른 병사가 있는 동안 다시 넣지 않는다. 빈 자리는 말 없는 공격측 병사로 채운다:
    방패 든 병사 → 보병·기병 대형(원본 조건) → TOWER_C초 뒤 원거리 무기가 있고 탄이 떨어진 병사 → TOWER_D초 뒤 아무나 → TOWER_D초 뒤 뺐던 다친 병사(SL_TOWER 2, 다시 빼지 않는다)."""
    n = len(TOWER_SLOTS)
    flags = [f':l{20 + i}' for i in range(n)]

    def mark():
        out = ['try_begin']
        for i, (x, y) in enumerate(TOWER_SLOTS):
            out += ([ELSE] if i else []) + [f'eq :l11 {x}', f'eq :l12 {y}', f'assign {flags[i]} 1']
        return out + ['end_try']

    def take():
        out = ['try_begin']
        for i, (x, y) in enumerate(TOWER_SLOTS):
            out += ([ELSE] if i else []) + [f'eq {flags[i]} 0', f'assign :l11 {x}', f'assign :l12 {y}', f'assign {flags[i]} 1']
        return out + ['end_try']

    def fill(cond, pre=(), hurt=False):
        return ['try_begin', *pre, f'!ge belfry_num_slots_positioned {n}',
                'try_for_agents :l10', 'agent_is_alive :l10', 'agent_is_human :l10', 'agent_get_team :l15 :l10', 'or:eq attacker_team :l15', 'eq attacker_team_2 :l15',
                '!eq :l1 :l10', f'agent_slot_eq :l10 {S_BX} 0', f'agent_slot_eq :l10 {SL_TOWER} {int(hurt)}', 'agent_get_horse :l16 :l10', 'eq :l16 -1',
                f'!ge belfry_num_slots_positioned {n}', *cond, 'assign :l11 0', 'assign :l12 0', *take(),
                'val_add belfry_num_slots_positioned 1', f'agent_set_slot :l10 {S_BX} :l11', f'agent_set_slot :l10 {S_BY} :l12',
                *([f'agent_set_slot :l10 {SL_TOWER} 2'] if hurt else []), 'end_try', 'end_try']
    shield = has_shield(':l17', ':l10', ':l18', ':l19', ':l28') + ['eq :l17 1']
    klass = ['agent_get_class :l16 :l10', *iff('!agent_slot_eq :l10 46 -1', '!agent_slot_eq :l10 46 :l16', 'agent_get_slot :l16 :l10 46'), 'or:eq :l16 0', 'eq :l16 2']
    empty = ranged_item(':l17', ':l10', ':l18', ':l19', ':l28') + ['ge :l17 0', 'agent_get_ammo :l29 :l10 0', 'eq :l29 0']
    return ['!eq last_belfry_object_pos 10', 'assign :l0 0',
            'try_begin', '!ge belfry_positioned 3', 'get_player_agent_no :l1', 'store_current_scene :l2', 'scene_get_slot :l3 :l2 10', 'prop_instance_get_position 2 :l3',
            *[f'assign {f} 0' for f in flags], 'assign belfry_num_slots_positioned 0', 'assign belfry_num_men_pushing 0',
            'try_for_agents :l10', 'agent_is_alive :l10', 'agent_is_human :l10', f'agent_get_slot :l11 :l10 {S_BX}', '!eq :l11 0', f'agent_get_slot :l12 :l10 {S_BY}',
            'try_begin', 'store_agent_hit_points :l15 :l10', f'!ge :l15 {TOWER_HURT}', f'!agent_slot_eq :l10 {SL_TOWER} 2',
            f'agent_set_slot :l10 {S_BX} 0', f'agent_set_slot :l10 {S_BY} 0', f'agent_set_slot :l10 {SL_TOWER} 1', 'agent_clear_scripted_mode :l10',
            ELSE, *mark(), 'val_add belfry_num_slots_positioned 1',
            'init_position 1', 'position_move_x 1 :l11', 'position_move_y 1 :l12', 'init_position 3', 'position_move_x 3 :l11', 'position_move_y 3 -1000',
            'position_transform_position_to_parent 4 2 1', 'position_transform_position_to_parent 5 2 3', 'agent_get_position 6 :l10',
            'get_distance_between_positions :l13 6 4', 'get_distance_between_positions :l14 6 5',
            'try_begin', '!or:ge :l13 :l14', '!ge :l14 600', 'agent_set_scripted_destination :l10 4 1', ELSE, 'agent_set_scripted_destination :l10 5 1', 'end_try',
            *iff('!gt :l13 300', 'val_add belfry_num_men_pushing 1'),
            'end_try', 'end_try',
            *fill(shield), *fill(klass),
            *fill(empty, ['store_mission_timer_a :l9', f'gt :l9 {TOWER_C}']),
            *fill([], ['store_mission_timer_a :l9', f'gt :l9 {TOWER_D}']),
            *fill([], ['store_mission_timer_a :l9', f'gt :l9 {TOWER_D}'], hurt=True),
            ELSE, 'assign :l0 1', 'try_for_agents :l10', 'agent_clear_scripted_mode :l10',
            *[f'agent_set_slot :l10 {s} 0' for s in (SL_KEEP, SL_ROT, SL_SARCH)], 'end_try',     # 지정 모드를 지우는 곳에서 병사 AI의 표시도 비운다
            'set_show_messages 0', 'team_give_order attacker_team 9 2', 'set_show_messages 1',
            'end_try', 'eq :l0 1']


def s_sarch():
    """⑥ 공성(AI 팀만). 수비 인원 x 100 ≥ 공격 인원 x SARCH_STRONG이면 수비가 강하다(자유 카메라 중 숨긴 플레이어 몸은 세지 않는다).
    공격측: 말 없는 병사가 원거리 무기를 들고 탄이 있으며, 가장 가까운 적이 SARCH_R 안이고 SARCH_HIGH 넘게 높으며 수비가 강하면 그 자리에서 쏜다(SL_SARCH 1).
    조건이 깨지면 푼다. 수비측: 자리에 갔던 궁병(슬롯 420·421 = 1)이 탄이 있고 SARCH_NEAR 안에 적이 없는데 진입점(슬롯 11)에서 SARCH_LEAVE 넘게 떨어지면
    진입점으로 돌아간다(SL_SARCH 2). 3 m 안에 오거나 적이 붙거나 탄이 떨어지면 푼다.
    공성탑 미는 자리를 받은 병사와 도주 중인 병사는 뺀다."""
    return [*REG_SAVE, *pteam_update(), 'set_fixed_point_multiplier 100',
            *hidden_body(':l24'), 'assign :l1 0', 'assign :l2 0',
            'try_for_agents :l3', 'agent_is_alive :l3', 'agent_is_human :l3', '!eq :l3 :l24', 'try_begin', 'agent_is_defender :l3', 'val_add :l1 1', ELSE, 'val_add :l2 1', 'end_try', 'end_try',
            f'store_mul :l4 :l2 {SARCH_STRONG}', 'store_mul :l5 :l1 100', 'assign :l6 0', *iff('ge :l5 :l4', 'assign :l6 1'),
            'try_for_agents :l3', 'agent_is_alive :l3', 'agent_is_human :l3', 'agent_is_non_player :l3', 'agent_get_team :l7 :l3', '!eq :l7 sai_pteam',
            'try_begin', 'agent_is_defender :l3',
            'assign :l14 0',
            *iff(f'agent_slot_eq :l3 {S_ROUT} 0', f'agent_slot_eq :l3 {S_SARCH_ON} 1', f'agent_slot_eq :l3 {S_SARCH_AT} 1', f'agent_get_slot :l8 :l3 {S_SARCH_EP}', 'gt :l8 0',
                 *ranged_ready(':l25', ':l3', ':l26', ':l27', ':l28', ':l29', ':l30', ':l31', ':l32', ':l33', ':l34'), 'ge :l25 0',
                 'call_script sai_near_enemy :l3', f'gt reg0 {SARCH_NEAR}',
                 f'entry_point_get_position {P3} :l8', f'agent_get_position {P4} :l3', f'get_distance_between_positions :l10 {P3} {P4}',
                 'try_begin', f'agent_slot_eq :l3 {SL_SARCH} 2', 'gt :l10 300', 'assign :l14 2', ELSE, f'gt :l10 {SARCH_LEAVE}', 'assign :l14 1', 'end_try'),
            'try_begin', 'eq :l14 1', f'agent_set_scripted_destination :l3 {P3} 0', f'agent_set_slot :l3 {SL_SARCH} 2',
            ELSE, 'eq :l14 0', f'agent_slot_eq :l3 {SL_SARCH} 2', 'agent_clear_scripted_mode :l3', f'agent_set_slot :l3 {SL_SARCH} 0', 'end_try',
            ELSE,
            'assign :l14 0',
            *iff('eq :l6 1', f'agent_slot_eq :l3 {S_BX} 0', f'agent_slot_eq :l3 {S_ROUT} 0', 'agent_get_horse :l12 :l3', 'eq :l12 -1', *wield_type(':l22', ':l3', ':l23'), *one_of(':l22', RANGED),
                 *ranged_ammo(':l9', ':l3', ':l22', ':l26', ':l27', ':l28', ':l30', ':l31'), 'gt :l9 0', 'call_script sai_near_enemy :l3', f'!gt reg0 {SARCH_R}', 'ge reg1 0',
                 f'agent_get_position {P3} :l3', f'agent_get_position {P4} reg1', f'position_get_z :l18 {P3}', f'position_get_z :l19 {P4}',
                 'store_sub :l21 :l19 :l18', f'gt :l21 {SARCH_HIGH}', 'assign :l14 1'),
            'try_begin', 'eq :l14 1', f'agent_slot_eq :l3 {SL_SARCH} 0', f'agent_set_scripted_destination :l3 {P3} 0', f'agent_set_slot :l3 {SL_SARCH} 1',
            ELSE, 'eq :l14 0', f'agent_slot_eq :l3 {SL_SARCH} 1',
            *iff(f'agent_slot_eq :l3 {S_BX} 0', 'agent_clear_scripted_mode :l3'), f'agent_set_slot :l3 {SL_SARCH} 0', 'end_try',     # 미는 자리 목적지(②)는 지우지 않는다
            'end_try',
            'end_try', *REG_LOAD]


def scripts(decoy):
    return dict(sai_start=s_start(), sai_near_enemy=s_near_enemy(), sai_lock_tick=s_lock(), sai_keep_tick=s_keep(), sai_volley_tick=s_volley(),
                sai_wall_tick=s_wall(), sai_melee_tick=s_melee(), sai_morale_tick=s_morale(decoy), cf_sai_belfry=s_belfry(), sai_sarch_tick=s_sarch())


# ------------------------------------------------------------------ 전투 트리거: (머리, 조건, 결과)
# 주기 스크립트 뒤 배율은 100, 메시지 표시는 켬. 읽는 연산이 없어 되돌리지 않는다
READY = ['gt sai_lock_cm 0', '!is_between rtc_dep 1 3']     # 첫 전투의 시작 트리거가 값을 정한 뒤, 전장 지휘 배치 대기·배치 중이 아닐 때
AGENT_TRIGGERS = [
    (('0.000000', '0.000000', '100000000.000000'), [], ['call_script sai_start']),
    (('0.500000', '0.000000', '0.000000'), [f'eq {OFF["lock"]} 0', *READY], ['call_script sai_lock_tick']),
    (('0.500000', '0.000000', '0.000000'), [f'eq {OFF["keep"]} 0', *READY], ['call_script sai_keep_tick']),
    (('0.500000', '0.000000', '0.000000'), [f'eq {OFF["volley"]} 0', *READY], ['call_script sai_volley_tick 1']),
    (('1.000000', '0.000000', '0.000000'), [f'eq {OFF["wall"]} 0', *READY], ['call_script sai_wall_tick']),
    (('0.300000', '0.000000', '0.000000'), [f'eq {OFF["melee"]} 0', *READY], ['call_script sai_melee_tick']),
]
MORALE_TRIGGER = (('3.000000', '0.000000', '0.000000'), [f'eq {OFF["morale"]} 0', 'eq g_option_routing 0', *READY], ['call_script sai_morale_tick'])
KEEP_TRIGGER = AGENT_TRIGGERS[2]
VOLLEY_TRIGGER = AGENT_TRIGGERS[3]
VOLLEY_SIEGE = (VOLLEY_TRIGGER[0], VOLLEY_TRIGGER[1], ['call_script sai_volley_tick 0'])     # 성벽 공격: 발사·중지 명령만, 교대 이동 없음


def agent_triggers(m):
    """그 전투에 붙이는 에이전트 트리거. 성벽 공격(사다리·공성탑)에는 ④를 뺀다: 사다리 밑·위의 궁병이 성벽 위 적을 피해 물러나면 사다리가 막힌다.
    ⑤는 교대 이동 없이(인자 0) 붙인다: 수비 병사가 성벽 위 자리를 떠나고 공격측 병사가 사다리 앞을 막는다."""
    if m not in TARGETS:
        return []
    if m in SIEGE_MST:
        return [VOLLEY_SIEGE if t is VOLLEY_TRIGGER else t for t in AGENT_TRIGGERS if t is not KEEP_TRIGGER]
    return list(AGENT_TRIGGERS)


SARCH_TRIGGER = (('2.000000', '0.000000', '0.000000'), [f'eq {OFF["sarch"]} 0', *READY], ['call_script sai_sarch_tick'])
# 공성탑 배정 트리거의 조건: 켜져 있으면 새 배정, 꺼져 있으면 원본. 고른 쪽이 성공해야 트리거가 끝난다(원본과 같은 한 번 트리거)
BELFRY_COND = ['assign :l90 0', 'try_begin', f'eq {OFF["tower"]} 0', 'assign :l90 1', 'call_script cf_sai_belfry', 'assign :l90 2', 'end_try',
               'try_begin', 'eq :l90 0', f'call_script {BELFRY_ORIG}', 'assign :l90 2', 'end_try', 'eq :l90 2']
SHOOTER_GUARD = [f'eq {OFF["lock"]} 1', f'eq {OFF["keep"]} 1', f'eq {OFF["volley"]} 1']


def exch_skip(loc):
    """무기 교체 순회에서 든 무기 종류(:l4) 뒤: ①이 켜져 있고 원거리 무기면 이 병사는 건너뛴다."""
    return [f'assign {loc} 1', *iff(f'eq {OFF["lock"]} 0', *one_of(':l4', RANGED), f'assign {loc} 0'), f'eq {loc} 1']


# ------------------------------------------------------------------ 설정 화면
X_L, X_R, X_NUM = 96, 520, 760
ROWS_F = [590, 558, 526, 494]       # 기능 체크 상자 줄(왼쪽 4, 오른쪽 4)
ROWS_N = [392, 360, 328]


def settings_screen(mesh):
    def place(x, y, ov='reg20'):
        return [f'position_set_x 1 {x}', f'position_set_y 1 {y}', f'overlay_set_position {ov} 1']

    def text(q, x, y, flags=U.TF_LEFT, sz=None, c=None):
        return [f'create_text_overlay reg20 {Q[q]} {flags}', *place(x, y), *(U.size(sz) if sz else []), *(U.color(c) if c is not None else [])]
    load = ['presentation_set_duration 999999', 'set_fixed_point_multiplier 1000',
            *U.frame(mesh, place, 'force', foot=True), *text('title', 500, 690, U.TF_CENTER | U.TF_OUTLINE),
            'assign reg40 sai_ui_ask',          # 안내 글(note)의 조건 치환이 읽는 값
            'try_begin', 'eq sai_ui_ask 0',     # 평소 화면. 아래 ELSE부터는 `기본값`의 확인 창
            *U.card(mesh, place, 50, 474, 900, 186), *U.icon(mesh, place, 'force', 74, 626, 26), *text('h_feat', 108, 630, sz=900),
            *U.card(mesh, place, 50, 306, 900, 152), *U.icon(mesh, place, 'settings', 74, 424, 26), *text('h_num', 108, 428, sz=900)]
    for i, k in enumerate(FEATS):
        x, y = (X_L, ROWS_F[i]) if i < 4 else (X_R, ROWS_F[i - 4])
        load += [f'create_check_box_overlay sai_ui_cb{i} {mesh["mesh_checkbox_off"]} {mesh["mesh_checkbox_on"]}', *place(x - 30, y + 4, f'sai_ui_cb{i}'),
                 f'store_sub :l0 1 {OFF[k]}', f'overlay_set_val sai_ui_cb{i} :l0', *text(f'f_{k}', x, y)]
    for i, (k, d, lo, hi) in enumerate(NUMS):
        y = ROWS_N[i]
        load += [*text(f'n_{k}', X_L - 30, y), f'create_number_box_overlay sai_ui_n{i} {lo} {hi + 1}', *place(X_NUM, y - 4, f'sai_ui_n{i}'),
                 f'store_add :l0 {NV[k]} {d}', f'val_clamp :l0 {lo} {hi + 1}', f'overlay_set_val sai_ui_n{i} :l0']
    load += [*text('note', 66, 206, sz=850, c=U.MUTED),
             f'create_game_button_overlay sai_ui_reset {Q["reset"]}', *place(160, 24, 'sai_ui_reset'), *U.color(U.RED, 'sai_ui_reset'),
             f'create_text_overlay reg20 qstr_dpl_r_esc {U.TF_CENTER}', *place(500, 34), *U.size(800), *U.color(U.MUTED),      # 외교(20단계)의 'Esc: 완료'
             f'create_game_button_overlay sai_ui_done {Q["done"]}', *place(840, 24, 'sai_ui_done')]
    # 확인 창(외교 화면의 popup과 같은 배치): 하단 바 띠를 숨기고 본문은 만들지 않는다. 확인 버튼 번호는 sai_ui_reset, 취소는 sai_ui_done에 둔다
    px, py, pw, ph = U.POPUP
    bw, bh = U.POPUP_BTN
    load += [ELSE, f'overlay_set_alpha {U.FOOT_L} 0',
             f'create_mesh_overlay reg20 {mesh["mesh_oso_popup"]}', f'position_set_x 1 {pw * 1000 // 693}', f'position_set_y 1 {ph * 1000 // 436}',
             'overlay_set_size reg20 1', *place(px, py), *text('note', 500, U.POPUP_TEXT_Y, U.TF_CENTER, sz=900),
             *U.image_button(mesh, place, 500 - bw // 2, U.POPUP_OK_Y, bw, bh), 'assign sai_ui_reset reg20',
             f'create_text_overlay reg20 qstr_dpl_ok {U.TF_CENTER}', *place(500, U.POPUP_OK_Y + bh // 2 - 13), *U.size(900),
             *U.image_button(mesh, place, 500 - bw // 2, U.POPUP_CANCEL_Y, bw, bh), 'assign sai_ui_done reg20',
             f'create_text_overlay reg20 qstr_dpl_cancel {U.TF_CENTER}', *place(500, U.POPUP_CANCEL_Y + bh // 2 - 13), *U.size(900),
             'end_try']
    run = [*iff('key_clicked 1', 'try_begin', 'eq sai_ui_ask 1', 'assign sai_ui_ask 0', f'start_presentation {SET}',
                # 마지막에 친 칸은 다른 곳을 눌러야 이벤트가 오므로 나가기 전에 숫자 상자 셋을 직접 읽어 저장한다
                ELSE, *[x for i, (k, d, lo, hi) in enumerate(NUMS)
                        for x in (f'overlay_get_val :l1 sai_ui_n{i}', f'val_clamp :l1 {lo} {hi + 1}', f'store_sub {NV[k]} :l1 {d}')],
                f'start_presentation {MODOPT}', 'end_try')]
    # 확인 상태를 맨 앞에서 잡는다(앞 화면의 체크 상자·숫자 상자 번호가 변수에 남아 있다)
    ev = ['store_trigger_param_1 :l0', 'store_trigger_param_2 :l1', 'try_begin', 'eq sai_ui_ask 1',
          'try_begin', 'eq :l0 sai_ui_reset', *[f'assign {v} 0' for v in [*OFF.values(), *NV.values()]], 'assign sai_ui_ask 0', f'start_presentation {SET}',
          ELSE, 'eq :l0 sai_ui_done', 'assign sai_ui_ask 0', f'start_presentation {SET}', 'end_try']
    for i, k in enumerate(FEATS):
        ev += [ELSE, f'eq :l0 sai_ui_cb{i}', f'store_sub {OFF[k]} 1 :l1']
    for i, (k, d, lo, hi) in enumerate(NUMS):
        ev += [ELSE, f'eq :l0 sai_ui_n{i}', f'store_sub {NV[k]} :l1 {d}']
    ev += [ELSE, 'eq :l0 sai_ui_reset', 'assign sai_ui_ask 1', f'start_presentation {SET}',
           ELSE, 'eq :l0 sai_ui_done', f'start_presentation {MODOPT}', 'end_try']
    return load, run, ev


# ------------------------------------------------------------------ 조립
def fingerprint(ss):
    return hashlib.sha1('\n'.join(ss).encode()).hexdigest()[:16]


def build(src, out):
    so, oo = os.path.normcase(os.path.abspath(src)), os.path.normcase(os.path.abspath(out))
    if oo == so or oo.startswith(so + os.sep) or os.sep + 'modules' + os.sep in oo + os.sep:
        raise PortError(f'출력 폴더가 입력 안이거나 게임 Modules 아래다: {out}')
    N = load_names(src)
    if OFF['lock'] in N['var'] or SET in N['prsnt']:
        raise PortError('이미 병사 AI가 적용된 입력이다')
    if 'menu_camp_mods' not in N['menu'] or 'rtc_dep' not in N['var'] or 'dpl_on' not in N['var']:
        raise PortError('21단계(야영 행동 메뉴 정리) 출력이 아니다')
    for v in ('rtc_ag', 'rtc_dec'):
        if v not in N['var']:
            raise PortError(f'전장 지휘 변수 없음: {v}')
    for q in DPL_TEXTS:
        if q not in N['qstr']:
            raise PortError(f'외교 문구 없음: {q}')
    have = {x.split()[0] for x in read_lines(os.path.join(src, 'meshes.txt')) if x.startswith('mesh_')}
    for x in POPUP_MESHES:
        if x not in have:
            raise PortError(f'확인 창 메시 없음: {x}')
    if len(N['var']) > BASE:
        raise PortError(f'변수 {len(N["var"])}개가 base {BASE}를 넘는다(외교 변수가 늘었으면 BASE를 옮길 것)')
    for v in ('g_option_routing', 'attacker_team', 'attacker_team_2', 'belfry_positioned', 'belfry_num_slots_positioned', 'belfry_num_men_pushing', 'last_belfry_object_pos'):
        if v not in N['var']:
            raise PortError(f'원본 변수 없음: {v}')
    for m in TARGETS:
        if m not in N['mst']:
            raise PortError(f'원본 전투 템플릿 없음: {m}')
    bad = [t for _, t in TEXTS if not font_ok(t)]
    if bad:
        raise PortError(f'글꼴에 없는 문자: {bad}')
    kinds = dict(KINDS)
    decoy = 'trp_rtc_decoy' if 'trp_rtc_decoy' in N['trp'] else None

    # 원본 스크립트 지문과 슬롯 충돌(스크립트, 전투 템플릿, 화면, 메뉴, 단순 트리거, 지도 트리거, 대화)
    from pf_hooks import Module
    mod0 = Module(src, N)
    S0 = mod0.scripts()
    for n, fp in EXPECT.items():
        if n not in S0:
            raise PortError(f'원본 스크립트 없음: {n}')
        got = fingerprint(mod0.sym(S0[n][2]))
        if got != fp:
            raise PortError(f'원본 스크립트 {n}이 바뀌었다(지문 {got}, 기대 {fp}): 새 스크립트가 기대는 슬롯·변수 뜻을 다시 확인할 것')
    SLOT_OPS = {'agent_get_slot': (2, 'agent'), 'agent_set_slot': (1, 'agent'), 'agent_slot_eq': (1, 'agent'), 'agent_slot_ge': (1, 'agent'),
                'team_get_slot': (2, 'team'), 'team_set_slot': (1, 'team'), 'team_slot_eq': (1, 'team'), 'team_slot_ge': (1, 'team')}

    def clash(ss, where):
        for s in ss:
            t = s.split(); nm = t[0].lstrip('!').replace('or:', '')
            if nm in SLOT_OPS:
                k, kind = SLOT_OPS[nm]
                if len(t) > k + 1 and t[k + 1].lstrip('-').isdigit() and int(t[k + 1]) in (AGENT_SLOTS if kind == 'agent' else TEAM_SLOTS):
                    raise PortError(f'{where}: {kind} 슬롯 {t[k + 1]}을 이미 쓴다')
    for n, r in S0.items():
        clash(mod0.sym(r[2]), f'script {n}')
    for m in N['mst']:
        try:
            trs = mod0.mission_triggers(m)
        except (StopIteration, IndexError, ValueError) as e:
            raise PortError(f'{m}: 전투 트리거를 읽지 못해 슬롯 검사를 할 수 없다({type(e).__name__})')
        for h, bl in trs:
            for b in bl:
                clash(mod0.sym(b), m)
    from port_features import presentation_table, raw_lines

    def more_blocks():
        """스크립트·전투 템플릿 밖의 연산 블록을 (자리 이름, 연산)으로 낸다(CA-05)."""
        for name, _, _, trig in presentation_table(src):
            for iv, ops in trig:
                yield f'presentation {name} ({iv})', ops
        for name, r in mod0.menus().items():
            yield f'menu {name}', r[4]
            for oid, c, _, cs, _ in r[5]:
                yield f'menu {name} {oid}', c
                yield f'menu {name} {oid}', cs
        for i, (iv, ops) in enumerate(mod0.simple()):
            yield f'simple_trigger {i}', ops
        for i, (h, c, s) in enumerate(mod0.triggers()):
            yield f'trigger {i}', c
            yield f'trigger {i}', s
        dl = mod0.dialogs(); nd = int(raw_lines(os.path.join(src, 'conversation.txt'))[1].strip())
        if sum(len(x) for x in dl.values()) != nd:      # dialogs()는 dlga_로 시작하지 않는 줄을 말없이 건너뛴다
            raise PortError(f'conversation.txt: 읽은 대화 줄 {sum(len(x) for x in dl.values())}개가 머리의 {nd}개와 달라 슬롯 검사를 할 수 없다')
        for name, hits in dl.items():
            for x in hits:
                yield f'dialog {name} (줄 {x["line"] + 1})', x['cond']
                yield f'dialog {name} (줄 {x["line"] + 1})', x['cons']
    for where, ops in more_blocks():
        clash(mod0.sym(ops), where)

    os.makedirs(out, exist_ok=True)
    for f in os.listdir(src):
        if f.endswith('.txt'):
            shutil.copyfile(os.path.join(src, f), os.path.join(out, f))
    path = lambda f: os.path.join(out, f)  # noqa: E731

    def edit(f, fn):
        L, n = split_tail(read_lines(path(f)))
        L = fn(L)
        write_lines(path(f), L + [''] * max(n, 1))

    pads = [f'sai_gap_{i}' for i in range(BASE - len(N['var']))]
    edit('variables.txt', lambda L: L + pads + VARS)
    amod = type('M', (), {})()
    amod.kinds = kinds
    amod.N = {k: list(v) for k, v in N.items()}
    amod.N['var'] += pads + VARS
    amod.N['script'] += NAMES
    amod.N['qstr'] += list(Q.values())
    amod.N['prsnt'] += [SET]
    asm = lambda L_, w: assemble(L_, amod, w)  # noqa: E731
    blk = lambda L_, w: ' '.join(block_tokens(asm(L_, w)))  # noqa: E731
    log = dict(vars=len(pads) + len(VARS), scripts=len(NAMES), texts=len(TEXTS), added={}, shooter=[], exchange=[], belfry=[])

    def qs(L):
        if int(L[0]) != len(N['qstr']):
            raise PortError('quick_strings.txt 개수')
        L[0] = L[0].replace(L[0].strip(), str(len(N['qstr']) + len(TEXTS)))
        return L + [f'{Q[k]} {txt(v)}' for k, v in TEXTS]

    def scr(L):
        if int(L[1]) != len(N['script']):
            raise PortError('scripts.txt 개수')
        bodies = scripts(decoy)
        if list(bodies) != NAMES:
            raise PortError('스크립트 목록')
        for n in NAMES:
            L += [f'{n} -1', ' ' + blk(bodies[n], n) + ' ']
        L[1] = L[1].replace(L[1].strip(), str(len(N['script']) + len(NAMES)))
        return L

    def pres(L):
        if int(L[1]) != len(N['prsnt']):
            raise PortError('presentations.txt 개수')
        mesh = {n: k for k, n in enumerate(x.split()[0] for x in read_lines(path('meshes.txt')) if x.startswith('mesh_'))}
        L[1] = L[1].replace(L[1].strip(), str(len(N['prsnt']) + 1))
        ld, rn, ev = settings_screen(mesh)
        L = L + ['', f'{SET} 0 {mesh["mesh_load_window"]} 3', *[f'{iv}  {blk(o, SET)} ' for iv, o in zip(('-60.000000', '-61.000000', '-62.000000'), (ld, rn, ev))]]
        h = [k for k, x in enumerate(L) if x.split()[:1] == [MODOPT]]
        if len(h) != 1:
            raise PortError(f'{MODOPT} {len(h)}개')
        h = h[0]
        nh = 0
        for k in range(h + 1, h + 1 + int(L[h].split()[3])):
            t = L[k].split()
            ops, end = parse_block(t, 1)
            if end != len(t):
                raise PortError(f'{MODOPT} 트리거 구조가 예상과 다르다')
            if float(t[0]) == -60.0:
                ops += asm([f'create_game_button_overlay sai_ui_open {Q["open"]}', f'position_set_x 1 {OPEN_BUTTON[0]}', f'position_set_y 1 {OPEN_BUTTON[1]}',
                            'overlay_set_position sai_ui_open 1'], 'mod options load')
            elif float(t[0]) == -62.0:
                first = asm(['store_trigger_param_1 :l0', 'store_trigger_param_2 :l1'], 'mod options event')
                if ops[:2] != first:
                    raise PortError(f'{MODOPT} 이벤트 트리거 시작이 예상과 다르다')
                ops = ops[:2] + asm(iff('eq :l0 sai_ui_open', 'assign sai_ui_ask 0', f'start_presentation {SET}'), 'mod options event') + ops[2:]
            else:
                continue
            L[k] = f'{t[0]}  ' + ' '.join(block_tokens(ops)) + ' '
            nh += 1
        if nh != 2:
            raise PortError(f'{MODOPT} 훅 위치 {nh}/2')
        return L

    S = lambda ops: [sym(o, N, kinds) for o in ops]  # noqa: E731

    def msts(L):
        at = {x.split()[0]: k for k, x in enumerate(L) if x.startswith('mst_')}
        for m in sorted(N['mst'], key=lambda m: -at.get(m, -1)):
            if m not in at:
                continue
            i = at[m]
            n = int(L[i + 3].split()[0])
            if n == 0:
                continue
            c = i + 3 + n
            nt = int(L[c].strip())
            for k in range(c + 1, c + 1 + nt):
                t = L[k].split()
                cond, e = parse_block(t, 3)
                cons, e2 = parse_block(t, e)
                if e2 != len(t):
                    raise PortError(f'{m}: 트리거 구조가 예상과 다르다')
                sc, ss = S(cond), S(cons)
                new_cond, new_cons = cond, cons
                if sc == SHOOTER_COND and ss == SHOOTER_CONS:
                    new_cond = cond + asm(SHOOTER_GUARD, 'shooter guard')
                    log['shooter'].append(m)
                elif sc == EXCH_COND:
                    hit = [j for j, s in enumerate(ss) if s == EXCH_AT]
                    if len(hit) != 1:
                        raise PortError(f'{m}: 무기 교체 트리거에 {EXCH_AT} {len(hit)}개')
                    used = [int(a[2:]) for s in sc + ss for a in s.split()[1:] if a.startswith(':l')]
                    loc = f':l{max(used) + 1}'
                    new_cons = cons[:hit[0] + 1] + asm(exch_skip(loc), 'exchange skip') + cons[hit[0] + 1:]
                    log['exchange'].append(m)
                elif m == TOWER_MST and sc == [f'call_script {BELFRY_ORIG}'] and not ss:
                    new_cond = asm(BELFRY_COND, 'belfry cond')
                    log['belfry'].append(m)
                if new_cond is not cond or new_cons is not cons:
                    L[k] = ' '.join(t[:3]) + '  ' + ' '.join(block_tokens(new_cond)) + '  ' + ' '.join(block_tokens(new_cons)) + ' '
            add = []
            add += agent_triggers(m)
            if m in MORALE_MST:
                add.append(MORALE_TRIGGER)
            if m in SIEGE_MST:
                add.append(SARCH_TRIGGER)
            if add:
                new = [' '.join(h) + '  ' + blk(c_, 'mst cond') + '  ' + blk(s_, 'mst cons') + ' ' for h, c_, s_ in add]
                L[c] = L[c].replace(L[c].strip(), str(nt + len(new)))
                L[c + 1 + nt:c + 1 + nt] = new
                log['added'][m] = len(new)
        for var, key, want, what in (('pf_g_shooter_ai', 'shooter', SHOOTER_MST, '사격 AI 조건을'), ('pf_g_weapon_exchanged', 'exchange', EXCH_MST, '무기 교체 끼움을')):
            if sorted(log[key]) != (sorted(want) if var in N['var'] else []):
                raise PortError(f'pandol {what} 건 곳이 다르다: {log[key]}')
        if log['belfry'] != [TOWER_MST]:
            raise PortError(f'공성탑 배정 트리거를 찾지 못했다: {log["belfry"]}')
        return L

    edit('quick_strings.txt', qs)
    edit('scripts.txt', scr)
    edit('presentations.txt', pres)
    edit('mission_templates.txt', msts)
    return log


def main():
    a = argparse.ArgumentParser()
    a.add_argument('src')
    a.add_argument('out')
    o = a.parse_args()
    try:
        r = build(o.src, o.out)
    except PortError as e:
        print('중단:', e)
        sys.exit(1)
    print(f'  병사 AI: 전투 템플릿 {len(r["added"])}곳에 트리거 추가, 스크립트 {r["scripts"]}, 문구 {r["texts"]}, 변수 {r["vars"]}(base {BASE}), '
          f'pandol 사격 AI 조건 {len(r["shooter"])}곳, 무기 교체 {len(r["exchange"])}곳, 공성탑 {len(r["belfry"])}곳')


if __name__ == '__main__':
    main()
