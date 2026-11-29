"""OMCS P22 실측용 버리는 빌드(docs/omcs/OMCS_02_SPIKE.md). 설치본 txt(16단계 출력)를 받아 시험용 병종 61개(지휘관 60 + 기록 1)·파티 틀 1·
단순 트리거 1·요새 메뉴 선택지를 더한다. 정식 빌드에 넣지 않고, 시험이 끝나면 설치본을 되돌린다.

사용: py -I -X utf8 omcs_probe.py <입력 txt 폴더> <출력 폴더(새 폴더)> [king]
  king: 병종을 더하지 않고 건국 선택지(S10)만. 왕국 시험 세이브를 만들 때 쓴다
결과: 게임이 WSE 사전 파일 omcsprobe.json에 쓴다(문서 폴더 WSE/<모듈>/). 선택지를 누르거나 세이브를 불러오거나 1시간이 지날 때마다 값이 더해진다.
"""
import os
import shutil
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from wbfmt import load_names, read_lines, write_lines, block_tokens, parse_block  # noqa: E402
from port_items import split_tail, KINDS  # noqa: E402
from pf_settings import txt  # noqa: E402
from pf_hooks import assemble  # noqa: E402

N_CMD = 60
ST = 'trp_omcs_probe'          # 기록 병종. 슬롯 0 진행 중 시험, 1 시간 번호, 2 앞 시각, 10~ 시험별
PT = 'pt_omcs_army'
C0, C1 = 'trp_omcs_cmd_01', ST
SH = 'p_snake_stronghold'
ELSE = 'else_try_begin'
PF = 'fac_player_supporters_faction'
SOLDIER, WEAK = 'trp_dshar_djaha', 'trp_looter'

src, out = sys.argv[1], sys.argv[2]
KING = sys.argv[3:] == ['king']
if os.sep + 'modules' + os.sep in os.path.abspath(out).lower() + os.sep:
    raise SystemExit('출력은 Modules 밖')
os.makedirs(out, exist_ok=False)
for f in os.listdir(src):
    if f.endswith('.txt'):
        shutil.copyfile(os.path.join(src, f), os.path.join(out, f))
N = load_names(src)
assert 'oso_validate' in N['script'] and C0 not in N['trp']
Q = []


def q(s):
    if s not in Q:
        Q.append(s)
    return f'qstr_omcsp_{Q.index(s)}'


def rec(**kv):
    """값들을 json에 더한다. 값은 레지스터·지역 변수·정수."""
    o = ['dict_create :l120', f'dict_load_file_json :l120 {q("omcsprobe")} 2']
    for k, v in kv.items():
        o.append(f'dict_set_int :l120 {q(k)} {v}')
    return o + [f'dict_save_json :l120 {q("omcsprobe")}', 'dict_free :l120']


def msg(s):
    return [f'display_message {q(s)}']


cmd = lambda dst, k: [f'store_add {dst} {C0} {k}']  # noqa: E731


def army(dst, leader, where, n, troop, fac):
    """where 옆에 지휘관이 선두인 부대를 만든다."""
    return [f'spawn_around_party {where} {PT}', f'assign {dst} reg0', f'party_clear {dst}', f'party_set_faction {dst} {fac}', f'troop_set_faction {leader} {fac}',
            f'party_add_leader {dst} {leader}', f'party_add_members {dst} {troop} {n}', f'troop_set_slot {leader} 10 {dst}', f'troop_set_slot {leader} 8 -1', f'str_store_troop_name 1 {leader}',
            f'party_set_name {dst} {q("{s1} 부대")}']


def pick_lord(dst):
    return [f'assign {dst} -1', 'try_for_range :l100 trp_knight_1_1 trp_kingdom_1_pretender', f'eq {dst} -1', 'troop_slot_eq :l100 2 2', '!troop_slot_ge :l100 8 0', 'troop_get_slot :l101 :l100 10',
            'gt :l101 0', 'party_is_active :l101', 'party_get_battle_opponent :l102 :l101', '!ge :l102 0', f'assign {dst} :l101', 'end_try']


def hostile(a, b):
    return [f'store_relation :l103 {a} {b}', 'try_begin', 'ge :l103 0', f'set_relation {a} {b} -40', 'end_try']


# ---- S2 순회 변수·S8 시간(1ms 눈금)
def timed(reps, body, key):
    return ['store_application_time :l110', f'try_for_range :l111 0 {reps}', *body, 'end_try', 'store_application_time :l112', 'val_sub :l112 :l110', *rec(**{key: ':l112'})]


t_a = ['assign :l1 0', 'assign :l2 0', 'try_for_range :l0 0 5', 'val_add :l1 1', 'val_mul :l2 10', 'val_add :l2 :l0', 'val_add :l0 1000', 'end_try', *rec(s2_fwd_n=':l1', s2_fwd_seq=':l2', s2_fwd_after=':l0'),
       'assign :l1 0', 'assign :l2 0', 'try_for_range_backwards :l0 0 5', 'val_add :l1 1', 'val_mul :l2 10', 'val_add :l2 :l0', 'val_sub :l0 1000', 'end_try', *rec(s2_bwd_n=':l1', s2_bwd_seq=':l2'),
       # 순회 변수를 바꾼 뒤 조건 실패로 다음 회차로 넘어가는 경우
       'assign :l1 0', 'assign :l2 0', 'try_for_range :l0 0 5', 'val_mul :l2 10', 'val_add :l2 :l0', 'val_add :l0 1000', 'val_add :l1 1', 'eq :l0 -1', 'end_try', *rec(s2_fail_n=':l1', s2_fail_seq=':l2'),
       # 전역 변수를 순회 변수로
       'assign :l1 0', 'assign :l2 0', 'try_for_range oso_fin_amt 0 5', 'val_add :l1 1', 'val_mul :l2 10', 'val_add :l2 oso_fin_amt', 'val_add oso_fin_amt 1000', 'end_try', *rec(s2_glob_n=':l1', s2_glob_seq=':l2'),
       # 레지스터를 순회 변수로
       'assign :l1 0', 'assign :l2 0', 'try_for_range reg40 0 5', 'val_add :l1 1', 'val_mul :l2 10', 'val_add :l2 reg40', 'val_add reg40 1000', 'end_try', *rec(s2_reg_n=':l1', s2_reg_seq=':l2'),
       # 끝 값을 순회 안에서 바꿈
       'assign :l3 3', 'assign :l1 0', 'try_for_range :l0 0 :l3', 'val_add :l1 1', 'assign :l3 6', 'end_try', *rec(s2_end_n=':l1'),
       *timed(2000, ['try_for_range :l0 trp_npc_adonja trp_knight_1_1_wife', 'troop_slot_eq :l0 2 2', '!troop_slot_ge :l0 8 0', 'eq :l0 -1', 'end_try'], 's8_2000x130_ms'),
       *timed(2000, ['try_for_range :l0 trp_npc_adonja trp_heroes_end', 'troop_slot_eq :l0 2 2', '!troop_slot_ge :l0 8 0', 'eq :l0 -1', 'end_try'], 's8_2000x231_ms'),
       # 변환 방식의 값: 190바퀴 + 번호 옮김 + 빈 지휘관 거르기
       *timed(2000, ['try_for_range :l5 trp_npc_adonja 695', 'assign :l0 :l5', 'assign :l6 1', 'try_begin', 'ge :l5 trp_knight_1_1_wife', 'store_sub :l0 :l5 trp_knight_1_1_wife', f'val_add :l0 {C0}',
                     'troop_get_slot :l7 :l0 300', 'eq :l7 0', 'assign :l6 0', 'end_try', 'eq :l6 1', 'troop_slot_eq :l0 2 2', '!troop_slot_ge :l0 8 0', 'eq :l0 -1', 'end_try'], 's8_2000x190_conv_ms'),
       *timed(1, ['call_script recalculate_ais'], 's8_recalculate_ais_ms'), *timed(20, ['call_script process_kingdom_parties_ai'], 's8_process_parties_x20_ms'),
       *timed(5, ['call_script process_sieges'], 's8_process_sieges_x5_ms'), *timed(1, ['call_script update_all_notes'], 's8_update_all_notes_ms'),
       *msg('OMCS측정 S2·S8 끝')]

# ---- S1·S9 값 넣기(저장 전)와 판정(로드 뒤). 슬롯 200~ = 기대값
ITEM = 'itm_leather_armor' if 'itm_leather_armor' in N['itm'] else None
LEAD = (19 << 56) | [x.split()[0] for x in read_lines(os.path.join(src, 'skills.txt')) if x.startswith('skl_')].index('skl_leadership')
t_b = ['try_for_range :l0 0 %d' % N_CMD, *cmd(':l1', ':l0'), 'store_add reg11 :l0 1', f'str_store_string 1 {q("시험 지휘관 {reg11}")}', 'troop_set_name :l1 1', 'troop_set_plural_name :l1 1',
       'add_xp_to_troop 200000 :l1', 'store_mod :l2 :l0 5', 'val_add :l2 1', 'troop_raise_attribute :l1 0 :l2', f'troop_raise_skill :l1 {LEAD} 1', 'troop_raise_proficiency_linear :l1 0 37',
       'troop_equip_items :l1', 'store_mod :l3 :l0 2', 'troop_set_type :l1 :l3', 'store_character_level :l4 :l1', 'troop_set_slot :l1 201 :l4', 'store_attribute_level :l4 :l1 0', 'troop_set_slot :l1 202 :l4',
       'store_proficiency_level :l4 :l1 0', 'troop_set_slot :l1 203 :l4', f'store_skill_level :l4 {LEAD} :l1', 'troop_set_slot :l1 207 :l4', 'troop_set_slot :l1 205 :l3',
       # 장비 칸 5(갑옷)를 다른 아이템 + 접두사로, 소지품 칸 12에도
       'troop_get_inventory_slot :l5 :l1 5', 'try_begin', 'gt :l5 0', 'val_add :l5 1', 'end_try', 'troop_set_inventory_slot :l1 5 :l5', 'troop_set_inventory_slot_modifier :l1 5 3', 'troop_set_inventory_slot :l1 12 :l5',
       'troop_set_slot :l1 204 :l5', 'str_store_troop_face_keys 2 :l1', 'store_mod :l6 :l0 7', 'val_add :l6 1', 'face_keys_set_hair 2 :l6', 'face_keys_set_age 2 30', 'troop_set_face_keys :l1 2',
       'str_store_troop_face_keys 3 :l1', 'face_keys_get_hair :l7 3', 'troop_set_slot :l1 206 :l7', 'store_add :l8 :l0 777', 'troop_set_slot :l1 200 :l8', 'end_try', *msg('OMCS측정 S1 값 넣음')]
t_c = ['assign :l20 0', 'assign :l21 0', 'assign :l22 0', 'assign :l23 0', 'assign :l24 0', 'assign :l25 0', 'assign :l26 0', 'assign :l27 0', 'assign :l28 0', 'assign :l29 0', 'assign :l30 0',
       'try_for_range :l0 0 %d' % N_CMD, *cmd(':l1', ':l0'), 'store_add :l8 :l0 777',
       'try_begin', 'troop_slot_eq :l1 200 :l8', 'val_add :l20 1', 'end_try',
       'try_begin', 'store_character_level :l4 :l1', 'troop_slot_eq :l1 201 :l4', 'val_add :l21 1', 'end_try',
       'try_begin', 'store_attribute_level :l4 :l1 0', 'troop_slot_eq :l1 202 :l4', 'val_add :l22 1', 'end_try',
       'try_begin', 'store_proficiency_level :l4 :l1 0', 'troop_slot_eq :l1 203 :l4', 'val_add :l23 1', 'end_try',
       'try_begin', f'store_skill_level :l4 {LEAD} :l1', 'troop_slot_eq :l1 207 :l4', 'val_add :l24 1', 'end_try',
       'try_begin', 'troop_get_inventory_slot :l5 :l1 5', 'troop_slot_eq :l1 204 :l5', 'val_add :l25 1', 'end_try',
       'try_begin', 'troop_get_inventory_slot_modifier :l5 :l1 5', 'eq :l5 3', 'val_add :l26 1', 'end_try',
       'try_begin', 'troop_get_inventory_slot :l5 :l1 12', 'troop_slot_eq :l1 204 :l5', 'val_add :l27 1', 'end_try',
       'try_begin', 'troop_get_type :l5 :l1', 'troop_slot_eq :l1 205 :l5', 'val_add :l28 1', 'end_try',
       'try_begin', 'str_store_troop_name 1 :l1', 'store_add reg11 :l0 1', f'str_store_string 2 {q("시험 지휘관 {reg11}")}', 'str_equals 1 2', 'val_add :l29 1', 'end_try',
       'try_begin', 'str_store_troop_face_keys 3 :l1', 'face_keys_get_hair :l7 3', 'troop_slot_eq :l1 206 :l7', 'val_add :l30 1', 'end_try', 'end_try']
K1 = dict(slot=':l20', level=':l21', attr=':l22', prof=':l23', skill=':l24', equip=':l25', imod=':l26', inv=':l27', sex=':l28', name=':l29', hair=':l30')
t_c1 = [*t_c, *rec(**{f's1_same_{k}': v for k, v in K1.items()}), *msg('OMCS측정 S1 판정(같은 실행)')]
on_load = [*t_c, *rec(**{f's1_load_{k}': v for k, v in K1.items()}), 'troop_get_slot :l31 trp_omcs_cmd_60 8000', f'troop_get_slot :l32 {ST} 3', f'store_current_hours :l33',
           'troop_get_inventory_slot :l34 trp_omcs_cmd_60 5', 'store_character_level :l35 trp_omcs_cmd_60', *rec(load_slot8000=':l31', load_mark=':l32', load_hours=':l33', load_armor60=':l34', load_level60=':l35')]

# ---- S7 관계 슬롯 채우기(190명 x 190명 양방향)
t_s7 = ['try_for_range :l0 0 190', 'store_add :l1 trp_npc_adonja :l0', 'try_begin', 'ge :l0 130', 'store_sub :l1 :l0 130', f'val_add :l1 {C0}', 'end_try',
        'try_for_range :l2 130 190', 'store_sub :l3 :l2 130', f'val_add :l3 {C0}', 'store_add :l4 :l0 1', 'troop_set_slot :l1 :l3 :l4', 'troop_set_slot :l3 :l1 :l4', 'end_try', 'end_try', *msg('OMCS측정 S7 관계 슬롯 채움')]


# ---- S3 군대 n개 x 인원
def t_s3(a, b, size):
    return [f'try_for_range :l0 {a} {b}', *cmd(':l1', ':l0'), 'store_mod :l2 :l0 22', 'val_add :l2 p_town_1', *army(':l3', ':l1', ':l2', size, SOLDIER, PF),
            'store_faction_of_party :l4 :l2', 'party_get_position 1 :l2', 'party_set_ai_behavior :l3 2', 'party_set_ai_target_position :l3 1', 'party_set_ai_patrol_radius :l3 6', 'party_set_flags :l3 65536 0', 'end_try',
            f'store_num_parties_of_template reg11 {PT}', 'assign reg12 0', f'try_for_range :l0 0 {N_CMD}', *cmd(':l1', ':l0'), 'troop_get_slot :l3 :l1 10', 'gt :l3 0', 'party_is_active :l3',
            'party_get_num_companions :l5 :l3', 'val_add reg12 :l5', 'end_try', *rec(**{f's3_parties_{b}': 'reg11', f's3_troops_{b}': 'reg12'}), *msg('OMCS측정 S3 군대 {reg11}개, {reg12}명')]


t_log = [f'troop_set_slot {ST} 1 0', f'troop_set_slot {ST} 0 3', f'store_application_time :l0', f'troop_set_slot {ST} 2 :l0', f'troop_get_slot :l1 {ST} 4', 'val_add :l1 1', f'troop_set_slot {ST} 4 :l1']
rest = lambda h, sp: ['assign g_last_rest_center -1', 'assign g_last_rest_payment_until -1',  # noqa: E731
                      f'rest_for_hours_interactive {h} {sp} 0', 'change_screen_return']

# ---- S4 패배·포로·탈출
t_s4 = [*pick_lord(':l0'), 'store_faction_of_party :l1 :l0', *hostile(PF, ':l1'), f'party_add_members :l0 {SOLDIER} 600', *[f'assign :l{k} 0' for k in range(10, 30)],
        'try_for_range :l2 0 20', *cmd(':l3', ':l2'), 'store_mod :l4 :l2 2', 'val_mul :l4 2', 'troop_set_slot :l3 2 :l4', *army(':l5', ':l3', ':l0', 10, WEAK, PF),
        'assign :l6 0', 'try_for_range :l7 0 60', 'eq :l6 0', 'party_is_active :l5', 'call_script game_event_simulate_battle :l0 :l5', 'try_begin', '!party_is_active :l5', 'assign :l6 1', ELSE,
        'party_get_num_companions :l8 :l5', 'eq :l8 0', 'assign :l6 2', 'end_try', 'end_try',
        'troop_get_slot :l8 :l3 8', 'troop_get_slot :l9 :l3 10', 'party_count_prisoners_of_type :l40 :l0 :l3',
        'try_begin', 'eq :l4 0', 'val_add :l10 1', 'try_begin', 'eq :l6 1', 'val_add :l11 1', 'end_try', 'try_begin', 'eq :l8 :l0', 'val_add :l12 1', 'end_try', 'try_begin', 'eq :l9 -1', 'val_add :l13 1', 'end_try', 'val_add :l14 :l40',
        ELSE, 'val_add :l15 1', 'try_begin', 'eq :l6 1', 'val_add :l16 1', 'end_try', 'try_begin', 'eq :l8 :l0', 'val_add :l17 1', 'end_try', 'try_begin', 'eq :l9 -1', 'val_add :l18 1', 'end_try', 'val_add :l19 :l40', 'end_try', 'end_try',
        *rec(s4_n0=':l10', s4_gone0=':l11', s4_cap0=':l12', s4_slot10m1_0=':l13', s4_pris0=':l14', s4_n2=':l15', s4_gone2=':l16', s4_cap2=':l17', s4_slot10m1_2=':l18', s4_pris2=':l19'),
        # 탈출 처리: 확률 1001/1000
        'call_script randomly_make_prisoner_heroes_escape_from_party :l0 1001', 'assign :l10 0', 'assign :l11 0', 'try_for_range :l2 0 20', *cmd(':l3', ':l2'), 'party_count_prisoners_of_type :l40 :l0 :l3',
        'try_begin', 'troop_slot_eq :l3 2 0', 'val_add :l10 :l40', ELSE, 'val_add :l11 :l40', 'end_try', 'end_try', *rec(s4_still0=':l10', s4_still2=':l11'),
        # 반대: OMCS 군대가 영주를 이길 때 영주가 포로가 되는가
        'assign :l12 0', 'assign :l13 0', 'assign :l14 0', 'try_for_range :l2 30 40', *cmd(':l3', ':l2'), 'troop_set_slot :l3 2 2', 'assign :l0 -1',
        'try_for_range :l100 trp_knight_1_1 trp_kingdom_1_pretender', 'eq :l0 -1', 'troop_slot_eq :l100 2 2', '!troop_slot_ge :l100 8 0', 'troop_get_slot :l101 :l100 10', 'gt :l101 0', 'party_is_active :l101',
        'party_get_attached_to :l104 :l101', '!ge :l104 0', 'party_get_battle_opponent :l102 :l101', '!ge :l102 0', 'assign :l0 :l101', 'assign :l41 :l100', 'end_try', 'gt :l0 0',
        'store_faction_of_party :l1 :l0', *hostile(PF, ':l1'), *army(':l5', ':l3', ':l0', 900, SOLDIER, PF), 'val_add :l12 1',
        'try_for_range :l7 0 80', 'party_is_active :l0', 'party_is_active :l5', 'call_script game_event_simulate_battle :l5 :l0', 'end_try',
        'try_begin', '!party_is_active :l0', 'val_add :l13 1', 'end_try', 'try_begin', 'troop_slot_ge :l41 8 0', 'val_add :l14 1', 'end_try', 'end_try', *rec(s4_win_n=':l12', s4_win_gone=':l13', s4_win_cap=':l14'),
        *msg('OMCS측정 S4 끝')]

# ---- S6 비영주 공성: 성 하나를 골라 포위 → 3시간째 강습
t_s6 = [*cmd(':l1', 45), 'troop_set_slot :l1 2 0', 'assign :l0 -1', 'try_for_range :l2 p_castle_1 p_village_1', 'eq :l0 -1', 'party_slot_eq :l2 54 -1', 'store_faction_of_party :l3 :l2', f'!eq :l3 {PF}', '!eq :l3 players_kingdom',
        'assign :l0 :l2', 'end_try', 'store_faction_of_party :l3 :l0', *hostile(PF, ':l3'), *army(':l5', ':l1', ':l0', 900, SOLDIER, PF),
        # 수비대를 60명만 남긴다(강습 결과를 빨리 보려고)
        'party_get_num_companion_stacks :l6 :l0', 'try_for_range_backwards :l7 0 :l6', 'party_stack_get_troop_id :l8 :l0 :l7', '!troop_is_hero :l8', 'party_stack_get_size :l9 :l0 :l7', 'party_remove_members :l0 :l8 :l9', 'end_try',
        f'party_add_members :l0 {SOLDIER} 60', 'party_relocate_near_party :l5 :l0 1', 'party_get_position 1 :l0', 'map_get_random_position_around_position 2 1 1', 'party_set_ai_behavior :l5 6', 'party_set_ai_target_position :l5 2',
        'party_set_flags :l5 65536 0', 'party_set_slot :l5 0 99', 'party_set_slot :l5 4 1', 'party_set_slot :l5 5 :l0', 'party_set_slot :l0 54 :l5', 'store_current_hours :l10', 'party_set_slot :l0 64 :l10', 'call_script village_set_state :l0 5',
        f'troop_set_slot {ST} 10 :l5', f'troop_set_slot {ST} 11 :l0', f'troop_set_slot {ST} 1 0', f'troop_set_slot {ST} 0 6', *rec(s6_army=':l5', s6_center=':l0', s6_fac0=':l3'), *msg('OMCS측정 S6 포위 시작')]
hour6 = [f'troop_get_slot :l5 {ST} 10', f'troop_get_slot :l0 {ST} 11', 'assign :l8 0', 'assign :l9 -1', 'assign :l10 -1', 'party_get_slot :l6 :l0 54', 'store_faction_of_party :l7 :l0', 'party_get_num_companions :l11 :l0',
         'party_get_slot :l12 :l0 7', 'party_get_slot :l13 :l0 28', 'try_begin', 'party_is_active :l5', 'party_get_num_companions :l8 :l5', 'store_distance_to_party_from_party :l9 :l5 :l0', 'party_get_battle_opponent :l10 :l5', 'end_try',
         'dict_create :l120', f'dict_load_file_json :l120 {q("omcsprobe")} 2', 'assign reg11 :l1',
         *[x for k, v in (('slot54', ':l6'), ('fac', ':l7'), ('army', ':l8'), ('dist', ':l9'), ('opp', ':l10'), ('garr', ':l11'), ('owner', ':l12'), ('slot28', ':l13')) for x in (f'str_store_string 1 {q("s6_h{reg11}_" + k)}', f'dict_set_int :l120 1 {v}')],
         f'dict_save_json :l120 {q("omcsprobe")}', 'dict_free :l120',
         # 3시간째 강습: begin_assault_on_center가 영주에게 하는 일을 그대로
         'try_begin', 'eq :l1 3', 'party_is_active :l5', 'party_set_ai_behavior :l5 4', 'party_set_ai_object :l5 :l0', 'party_set_flags :l5 65536 1', 'party_set_slot :l5 8 1', 'end_try']

# ---- S11 기존 부대를 영주 부대로(임명 절차 9-2)
t_s11 = [*cmd(':l1', 50), *pick_lord(':l0'), 'store_faction_of_party :l2 :l0', *army(':l5', ':l1', ':l0', 300, SOLDIER, ':l2'), 'party_set_slot :l5 0 99', 'party_set_ai_behavior :l5 0',
         # 여기까지 OMCS 군대. 임명:
         'troop_set_slot :l1 2 2', 'troop_set_slot :l1 8 -1', 'troop_set_slot :l1 10 :l5', 'troop_set_slot :l1 7 1200', 'troop_set_slot :l1 11 5000', 'troop_get_slot :l6 trp_knight_1_1 14', 'troop_set_slot :l1 14 :l6',
         'troop_set_slot :l1 28 1', 'troop_set_slot :l1 52 3', 'troop_set_slot :l1 13 spr_banner_a', 'party_set_slot :l5 0 13', 'call_script party_set_ai_state :l5 -1 -1', 'party_set_slot :l5 30 -1',
         'store_application_time :l7', 'call_script calculate_troop_ai :l1', 'store_application_time :l8', 'val_sub :l8 :l7', 'party_get_slot :l9 :l5 4', 'party_get_slot :l10 :l5 5', 'get_party_ai_behavior :l11 :l5',
         f'troop_set_slot {ST} 10 :l5', f'troop_set_slot {ST} 11 :l1', f'troop_set_slot {ST} 1 0', f'troop_set_slot {ST} 0 11', *rec(s11_ms=':l8', s11_state0=':l9', s11_obj0=':l10', s11_beh0=':l11', s11_fac=':l2'), *msg('OMCS측정 S11 임명')]
hour11 = [f'troop_get_slot :l5 {ST} 10', f'troop_get_slot :l2 {ST} 11', 'assign :l6 -9', 'assign :l7 -9', 'assign :l8 0', 'assign :l9 -9', 'try_begin', 'party_is_active :l5',
          # 구간을 넓히기 전이므로 원본이 하는 매시간·7시간 처리를 대신 부른다
          'call_script process_hero_ai :l2', 'store_mod :l10 :l1 7', 'try_begin', 'eq :l10 0', 'call_script calculate_troop_ai :l2', 'end_try',
          'party_get_slot :l6 :l5 4', 'party_get_slot :l7 :l5 5', 'party_get_num_companions :l8 :l5', 'get_party_ai_behavior :l9 :l5', 'end_try', 'troop_get_slot :l11 :l2 10', 'troop_get_slot :l12 :l2 8',
          'dict_create :l120', f'dict_load_file_json :l120 {q("omcsprobe")} 2', 'assign reg11 :l1',
          *[x for k, v in (('state', ':l6'), ('obj', ':l7'), ('n', ':l8'), ('beh', ':l9'), ('slot10', ':l11'), ('slot8', ':l12')) for x in (f'str_store_string 1 {q("s11_h{reg11}_" + k)}', f'dict_set_int :l120 1 {v}')],
          f'dict_save_json :l120 {q("omcsprobe")}', 'dict_free :l120']

# S11 대조: 지휘관 10명을 원본 영주 10명 옆에 같은 세력으로 임명하고, 상태·목표가 바뀐 횟수와 이동 거리를 나란히 센다
t_s11b = ['assign :l0 0', 'try_for_range :l100 trp_knight_1_1 trp_kingdom_1_pretender', '!ge :l0 10', 'troop_slot_eq :l100 2 2', '!troop_slot_ge :l100 8 0', 'troop_get_slot :l101 :l100 10', 'gt :l101 0', 'party_is_active :l101',
          'store_sub :l102 :l100 trp_knight_1_1', 'val_mod :l102 9', 'eq :l102 0', 'store_faction_of_party :l2 :l101', *cmd(':l1', 48), 'val_add :l1 :l0', *army(':l5', ':l1', ':l101', 300, SOLDIER, ':l2'),
          'troop_set_slot :l1 2 2', 'troop_set_slot :l1 7 1200', 'troop_set_slot :l1 11 5000', 'troop_get_slot :l6 :l100 14', 'troop_set_slot :l1 14 :l6', 'troop_set_slot :l1 28 1', 'troop_get_slot :l6 :l100 52', 'troop_set_slot :l1 52 :l6',
          'party_set_slot :l5 0 13', 'call_script party_set_ai_state :l5 -1 -1', 'party_set_slot :l5 30 -1', 'store_current_hours :l19', *[f'party_set_slot :l5 {k} :l19' for k in (68, 69, 70, 71)], 'call_script calculate_troop_ai :l1',
          'store_mul :l7 :l0 10', 'val_add :l7 100', f'troop_set_slot {ST} :l7 :l1', 'val_add :l7 1', f'troop_set_slot {ST} :l7 :l100', 'val_add :l0 1', 'end_try', f'troop_set_slot {ST} 12 :l0', f'troop_set_slot {ST} 1 0', f'troop_set_slot {ST} 0 12',
          *rec(s11b_n=':l0'), *msg('OMCS측정 S11 대조 시작')]
hour11b = [f'troop_get_slot :l0 {ST} 12', 'assign :l20 0', 'assign :l21 0', 'assign :l22 0', 'assign :l23 0', 'assign :l24 0', 'assign :l25 0', 'try_for_range :l3 0 :l0', 'store_mul :l7 :l3 10', 'val_add :l7 100',
           'try_for_range :l8 0 2', 'store_add :l9 :l7 :l8', f'troop_get_slot :l10 {ST} :l9', 'try_begin', 'eq :l8 0', 'call_script process_hero_ai :l10', 'store_mod :l11 :l1 7', 'try_begin', 'eq :l11 0', 'call_script calculate_troop_ai :l10', 'end_try', 'end_try',
           'troop_get_slot :l12 :l10 10', 'store_add :l13 :l7 2', 'val_add :l13 :l8', 'assign :l14 -9', 'try_begin', 'gt :l12 0', 'party_is_active :l12', 'party_get_slot :l14 :l12 4', 'val_mul :l14 10000', 'party_get_slot :l15 :l12 5', 'val_add :l14 :l15',
           'try_begin', 'eq :l8 0', 'val_add :l20 1', ELSE, 'val_add :l21 1', 'end_try', 'end_try',
           f'troop_get_slot :l16 {ST} :l13', 'try_begin', 'ge :l14 -8', 'troop_set_slot ' + ST + ' :l13 :l14', '!eq :l14 :l16', 'gt :l1 1', 'store_add :l17 :l8 14', f'troop_get_slot :l18 {ST} :l17', 'val_add :l18 1', f'troop_set_slot {ST} :l17 :l18', 'end_try', 'end_try', 'end_try',
           f'troop_get_slot :l22 {ST} 14', f'troop_get_slot :l23 {ST} 15', 'dict_create :l120', f'dict_load_file_json :l120 {q("omcsprobe")} 2', 'assign reg11 :l1',
           *[x for k, v in (('cmd_alive', ':l20'), ('lord_alive', ':l21'), ('cmd_changes', ':l22'), ('lord_changes', ':l23')) for x in (f'str_store_string 1 {q("s11b_h{reg11}_" + k)}', f'dict_set_int :l120 1 {v}')],
           *[x for k in range(10) for j, w in enumerate(('c', 'l')) for x in (f'troop_get_slot :l18 {ST} {102 + 10 * k + j}', f'str_store_string 1 {q("s11b_h{reg11}_" + w + str(k))}', 'dict_set_int :l120 1 :l18')],
           f'dict_save_json :l120 {q("omcsprobe")}', 'dict_free :l120']

# ---- S10 건국
t_s10 = ['assign :l0 players_kingdom', 'assign :l1 player_has_homage', 'assign :l2 freelancer_state', f'faction_get_slot :l3 {PF} 21', f'faction_get_slot :l4 {PF} 11', f'faction_get_slot :l13 {PF} 8',
         *rec(s10_before_kingdom=':l0', s10_before_homage=':l1', s10_before_freelancer=':l2', s10_before_state=':l3', s10_before_leader=':l4', s10_before_marshal=':l13'),
         'call_script activate_player_faction trp_player', 'assign :l5 -1', 'try_for_range :l6 p_castle_1 p_village_1', 'eq :l5 -1', 'party_slot_eq :l6 54 -1', 'store_faction_of_party :l7 :l6', f'!eq :l7 {PF}', 'assign :l5 :l6', 'end_try',
         'store_faction_of_party :l7 :l5', *hostile(PF, ':l7'), f'call_script give_center_to_faction :l5 {PF}', 'call_script give_center_to_lord :l5 trp_player 0', f'party_add_members :l5 {SOLDIER} 200',
         'store_faction_of_party :l8 :l5', 'party_get_slot :l9 :l5 7', 'assign :l0 players_kingdom', 'assign :l1 player_has_homage', f'faction_get_slot :l3 {PF} 21', f'faction_get_slot :l4 {PF} 11', 'call_script oso_validate 0', 'assign :l10 reg0',
         f'store_faction_of_party :l11 {SH}', f'store_relation :l12 {PF} :l11',
         *rec(s10_kingdom=':l0', s10_homage=':l1', s10_state=':l3', s10_leader=':l4', s10_center=':l5', s10_center_fac=':l8', s10_center_owner=':l9', s10_oso=':l10', s10_sh_fac=':l11', s10_sh_rel=':l12'), *msg('OMCS측정 S10 건국')]

OPTS = [('a', 'OMCS측정 1. S2·S8', t_a), ('b', 'OMCS측정 2. S1 값 넣기', t_b), ('c', 'OMCS측정 3. S1 판정', t_c1), ('s7', 'OMCS측정 4. S7 관계 슬롯', t_s7), ('log', 'OMCS측정 5. 24시간 쉬며 시간 재기', t_log + rest(12, 5)),
        ('d10', 'OMCS측정 6. S3 군대 10개 x 500', t_s3(0, 10, 500) + t_log + rest(12, 5)), ('d30', 'OMCS측정 7. S3 30개까지', t_s3(10, 30, 500) + t_log + rest(12, 5)), ('d60', 'OMCS측정 8. S3 60개까지 x 1000', t_s3(30, 60, 1000) + t_log + rest(12, 5)),
        ('s4', 'OMCS측정 9. S4', t_s4), ('s6', 'OMCS측정 10. S6 포위 + 48시간', t_s6 + rest(48, 20)), ('s11', 'OMCS측정 11. S11 임명 + 48시간', t_s11b + rest(72, 20)), ('s10', 'OMCS측정 12. S10 건국', t_s10)]
if KING:
    OPTS = [('s10', 'OMCS측정 12. S10 건국', t_s10)]
hourly = [f'troop_get_slot :l0 {ST} 0', 'gt :l0 0', f'troop_get_slot :l1 {ST} 1', 'val_add :l1 1', f'troop_set_slot {ST} 1 :l1',
          'try_begin', 'eq :l0 3', '!ge :l1 25', 'store_application_time :l2', f'troop_get_slot :l3 {ST} 2', 'store_sub :l4 :l2 :l3', f'troop_set_slot {ST} 2 :l2', f'troop_get_slot reg12 {ST} 4', 'assign reg11 :l1',
          'dict_create :l120', f'dict_load_file_json :l120 {q("omcsprobe")} 2', f'str_store_string 1 {q("s3_run{reg12}_h{reg11}")}', 'dict_set_int :l120 1 :l4', f'troop_get_slot :l5 {ST} 5', f'troop_set_slot {ST} 5 0', f'str_store_string 1 {q("s3_run{reg12}_f{reg11}")}', 'dict_set_int :l120 1 :l5', f'dict_save_json :l120 {q("omcsprobe")}', 'dict_free :l120',
          ELSE, 'eq :l0 6', *hour6, ELSE, 'eq :l0 11', *hour11, ELSE, 'eq :l0 12', *hour11b, 'end_try']

# ---- 조립
amod = type('M', (), {})(); amod.kinds = dict(KINDS); amod.N = {k: list(v) for k, v in N.items()}
cmds = [f'trp_omcs_cmd_{i:02d}' for i in range(1, N_CMD + 1)]
amod.N['trp'] = list(N['trp']) + cmds + [ST]; amod.N['pt'] = list(N['pt']) + [PT]; amod.N['menu'] = list(N['menu']) + ['menu_omcsp1', 'menu_omcsp2']
alltext = [x for _, _, b in OPTS for x in b] + hourly + on_load
amod.N['qstr'] = list(N['qstr']) + [f'qstr_omcsp_{i}' for i in range(len(Q))]
ops = lambda L, w: assemble(L, amod, w)  # noqa: E731
blk = lambda L, w: ' '.join(block_tokens(ops(L, w)))  # noqa: E731


def edit(f, fn):
    L, t = split_tail(read_lines(os.path.join(out, f))); L = fn(L); write_lines(os.path.join(out, f), L + [''] * max(t, 1))


def troops(L):
    def find(n):
        return next(i for i, x in enumerate(L) if x.split()[:1] == [n])
    k, s = find('trp_knight_1_1'), find('trp_temp_troop'); n = int(L[1])
    for i, c in enumerate(cmds):
        h = L[k].split(); h[0] = c; h[1] = h[2] = f'OMCS_Commander_{i + 1:02d}'; L += ['', ' '.join(h)] + L[k + 1:k + 6]
    h = L[s].split(); h[0] = ST; h[1] = h[2] = 'OMCS_Probe'; L += ['', ' '.join(h)] + L[s + 1:s + 6]
    L[1] = L[1].replace(L[1].strip(), str(n + N_CMD + 1)); return L


def pts(L):
    h = next(x for x in L if x.startswith('pt_oso_patrol ')).split(); h[0] = PT; h[1] = 'OMCS_Army'; L.append(' '.join(h) + ' ')
    L[1] = L[1].replace(L[1].strip(), str(len(N['pt']) + 1)); return L


def strings(L):
    L[0] = L[0].replace(L[0].strip(), str(int(L[0]) + len(Q))); return L + [f'qstr_omcsp_{i} {txt(s)}' for i, s in enumerate(Q)]


def scripts(L):
    i = next(k for k, x in enumerate(L) if x.split() == ['wse_savegame_loaded', '-1']); o, _ = parse_block(L[i + 1].split(), 0)
    L[i + 1] = ' ' + ' '.join(block_tokens(o + ops(on_load, 'load'))) + ' '
    i = next(k for k, x in enumerate(L) if x.split() == ['wse_game_saved', '-1']); o, _ = parse_block(L[i + 1].split(), 0)
    L[i + 1] = ' ' + ' '.join(block_tokens(o + ops(SAVED, 'saved'))) + ' '
    return L


SAVED = ['store_script_param :l0 1', 'store_application_time :l1', *rec(saved_slot=':l0', saved_at_ms=':l1')]
amod.N['qstr'] = list(N['qstr']) + [f'qstr_omcsp_{i}' for i in range(len(Q))]


def simple(L):
    L[1] = L[1].replace(L[1].strip(), str(int(L[1]) + 2)); L.append('0.000000  ' + blk([f'troop_get_slot :l0 {ST} 5', 'val_add :l0 1', f'troop_set_slot {ST} 5 :l0'], 'frame') + ' '); L.append('1.000000  ' + blk(hourly, 'hourly') + ' '); return L


def menus(L):
    n = int(L[1]); L[1] = L[1].replace(L[1].strip(), str(n + 2))
    i = next(k for k, x in enumerate(L) if x.startswith('menu_camp ')); h = L[i].split()
    opt = lambda a, b, c: f'mno_omcsp_{a} 0 {txt("{!}" + b)} {blk(c, a)} . '  # noqa: E731
    for m, part in enumerate((OPTS[:6], OPTS[6:]), 1):
        L.append(f'menu_omcsp{m} {h[1]} {txt("{!}OMCS 측정")} {h[3]} 0 {len(part) + 2}')
        L.append(' ' + ''.join(opt(*o) for o in part) + opt(f'sw{m}', '다른 쪽', [f'jump_to_menu menu_omcsp{3 - m}']) + opt(f'out{m}', '지도로', ['change_screen_map']))
    L[i] = L[i][:L[i].rfind(h[-1])] + str(int(h[-1]) + 1)
    L[i + 1] = ' ' + opt('go', 'OMCS 측정', ['jump_to_menu menu_omcsp1']) + L[i + 1].lstrip()
    return L


if KING:
    edit('menus.txt', menus); edit('quick_strings.txt', strings)
else:
    edit('troops.txt', troops); edit('party_templates.txt', pts); edit('scripts.txt', scripts); edit('simple_triggers.txt', simple); edit('menus.txt', menus); edit('quick_strings.txt', strings)
print(f'지휘관 {len(cmds)}명 {len(N["trp"])}~, 문구 {len(Q)}, 선택지 {len(OPTS)}')
