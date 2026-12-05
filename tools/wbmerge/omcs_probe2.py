"""OMCS 게임 내 판정(17단계 출력에 임시 메뉴를 더한다, 정식 빌드에 넣지 않음). 사용: py -I -X utf8 omcs_probe2.py <17단계 출력> <새 폴더>
야영 메뉴에 'OMCS 판정'. 결과는 WSE 사전 파일 omcsprobe2.json. 트리거는 더하지 않고 oso_op_tick(매시간) 끝에 기록을 붙인다."""
import os
import shutil
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from wbfmt import load_names, read_lines, write_lines, block_tokens, parse_block  # noqa: E402
from port_items import split_tail, KINDS  # noqa: E402
from pf_settings import txt  # noqa: E402
from pf_hooks import assemble  # noqa: E402

src, out = sys.argv[1], sys.argv[2]
assert os.sep + 'modules' + os.sep not in os.path.abspath(out).lower() + os.sep
os.makedirs(out)
for f in os.listdir(src):
    if f.endswith('.txt'):
        shutil.copyfile(os.path.join(src, f), os.path.join(out, f))
N = load_names(src); Q = []
ST, C0, ELSE, SOLDIER, PF = 'trp_omcs_tmp_2', 'trp_omcs_cmd_01', 'else_try_begin', 'trp_dshar_djaha', 'fac_player_supporters_faction'


def q(s):
    if s not in Q:
        Q.append(s)
    return f'qstr_omcsq_{Q.index(s)}'


def rec(**kv):
    return ['dict_create :l120', f'dict_load_file_json :l120 {q("omcsprobe2")} 2', *[f'dict_set_int :l120 {q(k)} {v}' for k, v in kv.items()], f'dict_save_json :l120 {q("omcsprobe2")}', 'dict_free :l120']


def recs(pairs):
    """키에 reg11(시간)을 넣어 적는다."""
    return ['dict_create :l120', f'dict_load_file_json :l120 {q("omcsprobe2")} 2', *[x for k, v in pairs for x in (f'str_store_string 1 {q("h{reg11}_" + k)}', f'dict_set_int :l120 1 {v}')], f'dict_save_json :l120 {q("omcsprobe2")}', 'dict_free :l120']


msg = lambda s: [f'display_message {q(s)}']  # noqa: E731
rest = lambda h, sp: ['assign g_last_rest_center -1', 'assign g_last_rest_payment_until -1', f'rest_for_hours_interactive {h} {sp} 0', 'change_screen_return']  # noqa: E731
log0 = [f'troop_set_slot {ST} 0 1', f'troop_set_slot {ST} 1 0', 'store_application_time :l0', f'troop_set_slot {ST} 2 :l0', f'troop_get_slot :l1 {ST} 3', 'val_add :l1 1', f'troop_set_slot {ST} 3 :l1']
# 임명(설계 9-2): 지휘관 5명을 영주 5명 옆에 같은 세력의 영주로
appoint = ['assign :l0 0', 'try_for_range :l100 trp_knight_1_1 trp_kingdom_1_pretender', '!ge :l0 5', 'troop_slot_eq :l100 2 2', '!troop_slot_ge :l100 8 0', 'troop_get_slot :l101 :l100 10', 'gt :l101 0', 'party_is_active :l101',
           'store_sub :l102 :l100 trp_knight_1_1', 'val_mod :l102 19', 'eq :l102 0', 'store_faction_of_party :l2 :l101', f'store_add :l1 {C0} :l0', 'spawn_around_party :l101 pt_omcs_army', 'assign :l5 reg0', 'party_clear :l5',
           'party_set_faction :l5 :l2', 'troop_set_faction :l1 :l2', 'party_add_leader :l5 :l1', f'party_add_members :l5 {SOLDIER} 300', 'troop_set_slot :l1 2 2', 'troop_set_slot :l1 8 -1', 'troop_set_slot :l1 10 :l5', 'troop_set_slot :l1 7 1200',
           'troop_set_slot :l1 11 5000', 'troop_get_slot :l6 :l100 14', 'troop_set_slot :l1 14 :l6', 'troop_set_slot :l1 28 1', 'troop_get_slot :l6 :l100 52', 'troop_set_slot :l1 52 :l6', 'str_store_troop_name 1 :l1', f'party_set_name :l5 {q("{s1} 부대")}',
           'party_set_slot :l5 0 13', 'call_script party_set_ai_state :l5 -1 -1', 'party_set_slot :l5 30 -1', 'store_current_hours :l19', *[f'party_set_slot :l5 {k} :l19' for k in (68, 69, 70, 71)], 'val_add :l0 1', 'end_try',
           f'troop_set_slot {ST} 4 :l0', *rec(appointed=':l0'), *msg('OMCS판정 임명')]
state = ['dict_create :l120', f'dict_load_file_json :l120 {q("omcsprobe2")} 2', *[x for k in range(5) for x in (
    f'store_add :l1 {C0} {k}', 'troop_get_slot :l2 :l1 10', 'assign :l3 -9', 'assign :l4 -9', 'assign :l5 0', 'try_begin', 'gt :l2 0', 'party_is_active :l2', 'party_get_slot :l3 :l2 4', 'party_get_slot :l4 :l2 5', 'party_get_num_companions :l5 :l2', 'end_try',
    'troop_get_slot :l6 :l1 8', 'val_mul :l3 10000', 'val_add :l3 :l4', f'str_store_string 1 {q("h{reg11}_c%d_st" % k)}', 'dict_set_int :l120 1 :l3', f'str_store_string 1 {q("h{reg11}_c%d_n" % k)}', 'dict_set_int :l120 1 :l5',
    f'str_store_string 1 {q("h{reg11}_c%d_cap" % k)}', 'dict_set_int :l120 1 :l6')], f'dict_save_json :l120 {q("omcsprobe2")}', 'dict_free :l120']
# 자동 판정: 임명 전후 원본 계산에 지휘관이 정확히 한 번 들어오는가, 임명하지 않은 지휘관이 새지 않는가
T = []


def t(setup, conds):
    T.append((setup, conds))


strength = lambda dst, p: [f'call_script party_calculate_and_set_nearby_friend_enemy_follower_strengths {p}', f'party_get_slot {dst} {p} 56', f'party_get_slot :l49 {p} 57', f'val_add {dst} :l49']  # noqa: E731
mk = ['troop_get_slot :l30 trp_knight_1_1 10', 'store_faction_of_party :l31 :l30', f'store_add :l32 {C0} 50', 'spawn_around_party :l30 pt_omcs_army', 'assign :l33 reg0', 'party_clear :l33', 'party_set_faction :l33 :l31', 'troop_set_faction :l32 :l31',
      'party_add_leader :l33 :l32', f'party_add_members :l33 {SOLDIER} 400', 'troop_set_slot :l32 10 :l33', 'troop_set_slot :l32 8 -1', 'party_relocate_near_party :l33 :l30 1', 'troop_set_slot :l32 11 5000', 'troop_set_slot :l32 7 1200', 'call_script party_calculate_strength :l33 0', 'party_set_slot :l33 55 reg0']
t(['assign :l29 1', *mk, 'troop_set_slot :l32 2 0', *strength(':l34', ':l30'), 'troop_set_slot :l32 2 2', *strength(':l35', ':l30'), 'store_sub reg14 :l35 :l34'], ['gt :l33 0', 'gt :l35 :l34'])                  # 1 임명하면 주변 아군 전력에 더해짐
t(['troop_set_slot :l32 2 0', *strength(':l36', ':l30')], ['eq :l36 :l34'])                                                                                                                                  # 2 해임하면 원래대로(새지 않음)
t(['troop_set_slot :l32 154 777', 'troop_set_slot :l32 2 2', 'troop_set_slot :l32 154 trp_knight_1_1', 'call_script change_troop_faction trp_knight_1_2 :l31', 'assign :l37 1'], ['eq :l37 1'])               # 3 세력 정리 스크립트가 오류 없이
t(['party_set_slot :l33 0 13', 'call_script party_set_ai_state :l33 -1 -1', 'call_script calculate_troop_ai :l32', 'party_get_slot :l38 :l33 4', 'call_script process_kingdom_parties_ai', 'party_is_active :l33'], ['ge :l38 -1'])  # 4 원본 AI
t(['call_script update_troop_notes :l32', 'call_script update_faction_notes :l31', 'call_script update_all_notes', 'assign :l39 1'], ['eq :l39 1'])                                                          # 5 기록 갱신
t(['call_script troop_change_relation_with_troop :l32 trp_knight_1_1 12', 'call_script troop_get_relation_with_troop :l32 trp_knight_1_1', 'assign :l40 reg0', 'call_script troop_get_relation_with_troop trp_knight_1_1 :l32'], ['ge :l40 10', 'eq reg0 :l40'])  # 6 관계
t(['call_script recalculate_ais', 'call_script decide_faction_ai :l31', 'call_script init_ai_calculation', 'assign :l41 1'], ['eq :l41 1'])                                                                  # 7 세력 AI
t(['troop_get_slot :l42 trp_knight_2_1 10', 'gt :l42 0', 'party_is_active :l42', 'store_faction_of_party :l43 :l42', 'set_relation :l31 :l43 -40', f'party_add_members :l33 {SOLDIER} 1500', 'assign :l44 0',
   'try_for_range :l45 0 60', 'troop_get_slot :l46 trp_knight_2_1 8', '!ge :l46 0', 'val_add :l44 1', 'party_is_active :l42', 'call_script game_event_simulate_battle :l33 :l42', 'end_try', 'troop_get_slot :l47 trp_knight_2_1 10'], ['eq :l47 -1'])   # 8 지휘관 군대가 영주를 이김
t(['assign :l48 0', 'try_for_range :l45 60 0', 'end_try', 'troop_get_slot reg15 trp_knight_2_1 8', 'assign :l48 1'], ['eq :l48 1'])
auto = ['assign reg11 0', 'assign reg12 0', 'assign reg13 0', *[x for i, (s, c) in enumerate(T) for x in (*s, 'try_begin', *c, 'val_add reg11 1', ELSE, f'val_add reg13 {1 << i}', 'end_try', 'val_add reg12 1')],
        'assign :l60 reg11', 'assign :l61 reg12', 'assign :l62 reg13', *rec(auto_pass=':l60', auto_n=':l61', auto_fail_bits=':l62', auto_dstrength='reg14', auto_lord_captor='reg15'), *msg('OMCS판정 자동')]
# 이긴 지휘관이 영주를 잡는 비율(임명하지 않은 지휘관)
cap = ['assign :l50 0', 'assign :l51 0', 'try_for_range :l52 0 12', f'store_add :l53 {C0} 20', 'val_add :l53 :l52', 'troop_set_slot :l53 2 0', 'assign :l54 -1', 'try_for_range :l55 trp_knight_1_1 trp_kingdom_1_pretender', 'eq :l54 -1', 'troop_slot_eq :l55 2 2',
       '!troop_slot_ge :l55 8 0', 'troop_get_slot :l56 :l55 10', 'gt :l56 0', 'party_is_active :l56', 'party_get_attached_to :l57 :l56', '!ge :l57 0', 'assign :l54 :l55', 'assign :l58 :l56', 'end_try', 'gt :l54 0', 'store_faction_of_party :l59 :l58',
       f'set_relation {PF} :l59 -40', 'spawn_around_party :l58 pt_omcs_army', 'assign :l60 reg0', 'party_clear :l60', f'party_set_faction :l60 {PF}', f'troop_set_faction :l53 {PF}', 'party_add_leader :l60 :l53', f'party_add_members :l60 {SOLDIER} 1500',
       'val_add :l50 1', 'assign :l62 0', 'try_for_range :l61 0 80', 'eq :l62 0', 'call_script game_event_simulate_battle :l60 :l58', 'troop_get_slot :l63 :l54 10', 'try_begin', 'eq :l63 -1', 'assign :l62 1', 'end_try', 'end_try',
       'try_begin', 'troop_slot_eq :l54 8 :l60', 'val_add :l51 1', 'end_try', 'end_try', *rec(cap_n=':l50', cap_got=':l51'), *msg('OMCS판정 포로')]
info = ['assign :l0 omcs_version', 'troop_get_slot :l1 trp_omcs_cmd_01 8', 'troop_get_slot :l2 trp_omcs_cmd_60 154', 'troop_get_slot :l3 trp_omcs_cmd_60 2', 'store_current_hours :l4', *rec(version=':l0', cmd1_slot8=':l1', cmd60_slot154=':l2', cmd60_slot2=':l3', hours=':l4'), *msg('OMCS판정 초기화')]
OPTS = [('info', 'OMCS판정 1. 초기화 값', info), ('rest', 'OMCS판정 2. 30일 쉬며 시간 재기', log0 + rest(720, 20)), ('app', 'OMCS판정 3. 지휘관 5명 임명', appoint), ('auto', 'OMCS판정 4. 자동 판정', auto), ('cap', 'OMCS판정 5. 포로', cap),
        ('notes', 'OMCS판정 6. 인물 기록 갱신', ['call_script update_all_notes', *msg('OMCS판정 기록')])]
tick = [f'troop_get_slot :l110 {ST} 0', 'try_begin', 'gt :l110 0', f'troop_get_slot :l111 {ST} 1', 'val_add :l111 1', f'troop_set_slot {ST} 1 :l111', 'store_mod :l112 :l111 24', 'eq :l112 0', 'store_application_time :l113', f'troop_get_slot :l114 {ST} 2',
        'store_sub :l115 :l113 :l114', f'troop_set_slot {ST} 2 :l113', 'assign :l116 reg11', 'assign :l117 reg12', f'troop_get_slot :l118 {ST} 3', 'val_mul :l118 10000', 'store_add reg11 :l118 :l111', 'store_num_parties_of_template reg12 pt_kingdom_hero_party', *recs([('day_ms', ':l115'), ('lord_parties', 'reg12')]),
        *[x.replace(':l120', ':l120') for x in state], 'assign reg11 :l116', 'assign reg12 :l117', 'end_try']

amod = type('M', (), {})(); amod.kinds = dict(KINDS); amod.N = {k: list(v) for k, v in N.items()}; amod.N['menu'] += ['menu_omcsq']
amod.N['qstr'] += [f'qstr_omcsq_{i}' for i in range(len(Q))]
blk = lambda L, w: ' '.join(block_tokens(assemble(L, amod, w)))  # noqa: E731


def edit(f, fn):
    L, n = split_tail(read_lines(os.path.join(out, f))); write_lines(os.path.join(out, f), fn(L) + [''] * max(n, 1))


def menus(L):
    L[1] = L[1].replace(L[1].strip(), str(int(L[1]) + 1)); i = next(k for k, x in enumerate(L) if x.startswith('menu_camp ')); h = L[i].split()
    o = lambda a, b, c: f'mno_omcsq_{a} 0 {txt("{!}" + b)} {blk(c, a)} . '  # noqa: E731
    L += [f'menu_omcsq {h[1]} {txt("{!}OMCS 판정")} {h[3]} 0 {len(OPTS) + 1}', ' ' + ''.join(o(*x) for x in OPTS) + o('out', '지도로', ['change_screen_map'])]
    L[i] = L[i][:L[i].rfind(h[-1])] + str(int(h[-1]) + 1); L[i + 1] = ' ' + o('go', 'OMCS 판정', ['jump_to_menu menu_omcsq']) + L[i + 1].lstrip(); return L


def scripts(L):
    i = next(k for k, x in enumerate(L) if x.split() == ['oso_op_tick', '-1']); ops, _ = parse_block(L[i + 1].split(), 0)
    L[i + 1] = ' ' + ' '.join(block_tokens(assemble(tick, amod, 'tick') + ops)) + ' '; return L


def strings(L):
    L[0] = L[0].replace(L[0].strip(), str(int(L[0]) + len(Q))); return L + [f'qstr_omcsq_{i} {txt(s)}' for i, s in enumerate(Q)]


edit('menus.txt', menus); edit('scripts.txt', scripts); edit('quick_strings.txt', strings)
print('선택지', len(OPTS), '문구', len(Q), '자동 판정', len(T))
