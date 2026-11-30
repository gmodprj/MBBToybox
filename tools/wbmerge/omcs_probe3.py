"""OMCS P24 게임 내 판정(17단계 출력에 임시 메뉴, 정식 빌드에 넣지 않음). 사용: py -I -X utf8 omcs_probe3.py <17단계 출력> <새 폴더>
야영 메뉴에 'OMCS 판정'. 결과는 omcsprobe3.json(통과 수, 실패 비트 = 1 << (번호 - 1))."""
import os
import shutil
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from wbfmt import load_names, read_lines, write_lines, block_tokens  # noqa: E402
from port_items import split_tail, KINDS  # noqa: E402
from pf_settings import txt  # noqa: E402
from pf_hooks import assemble  # noqa: E402
import omcs_core as C  # noqa: E402

ELSE, SH, SOL, I = 'else_try_begin', C.SH, 'trp_mercenary_swordsman', 10
CMD = C.C0
cb, ab, gb = C.CB + C.CW * I, C.AB + C.AW * I, C.GB + C.GW * 3
T = []


def t(setup, conds):
    T.append((setup, conds))


c_set = lambda k, v: f'troop_set_slot {C.S1} {cb + k} {v}'  # noqa: E731
a_set = lambda k, v: f'troop_set_slot {C.S2} {ab + k} {v}'  # noqa: E731
c_eq = lambda k, v: f'troop_slot_eq {C.S1} {cb + k} {v}'  # noqa: E731
a_eq = lambda k, v: f'troop_slot_eq {C.S2} {ab + k} {v}'  # noqa: E731
val = ['call_script omcs_validate', 'assign :l40 reg0']
hero = [f'store_add :l41 {CMD} {I}']
spawn = [*hero, 'store_current_hours :l43', f'spawn_around_party {SH} {C.PT}', 'assign :l42 reg0', 'party_clear :l42', 'party_set_faction :l42 fac_player_supporters_faction', 'party_add_leader :l42 :l41', f'party_add_members :l42 {SOL} 80',
         f'party_wound_members :l42 {SOL} 7', f'party_set_slot :l42 {C.BORN_SLOT} :l43']
link = [c_set(C.C_STATE, C.CS_ARMY), a_set(C.A_PARTY, ':l42'), a_set(C.A_BORN, ':l43'), 'troop_set_slot :l41 10 :l42', 'troop_set_slot :l41 8 -1']
count = lambda r: [f'party_get_num_companions {r} {SH}']  # noqa: E731
# 1 시설: 건설 → 취소(환불) → 다시 건설 → 완공
t(['assign oso_lv_warhq 0', 'assign oso_funds 1000000', 'assign oso_build_fac 0', 'call_script oso_fac_info 11', 'assign :l44 reg2', 'call_script oso_build_start 11', 'assign :l45 reg0', 'assign :l46 oso_funds', 'call_script oso_build_cancel'],
  ['eq :l45 1', 'eq :l44 20000', 'eq :l46 980000', 'eq oso_funds 990000', 'eq oso_lv_warhq 0', 'eq oso_build_fac 0'])
t(['call_script omcs_avail', 'assign :l47 reg0', 'call_script oso_build_start 11', 'store_current_hours oso_build_done', 'call_script oso_build_check', 'call_script omcs_avail'], ['eq :l47 3', 'eq oso_lv_warhq 1', 'eq reg0 0'])
t(['call_script oso_build_start 12', 'assign :l45 reg0', 'store_current_hours oso_build_done', 'call_script oso_build_check', 'call_script oso_upkeep'], ['eq :l45 1', 'eq oso_lv_quarters 1', 'ge reg0 1200'])
t(['call_script omcs_mode'], ['eq reg0 0'])                                                                                            # 4 omcsk = 독립 왕국
t(val, ['eq :l40 0', 'eq omcs_version 2', a_eq(C.A_GROUP, -1)])                                                                         # 5 지휘관 0명
t([*spawn, *link, *val, 'call_script omcs_summary'], ['eq :l40 0', f'troop_slot_eq {C.S3} {C.SUM} 1', f'troop_slot_eq {C.S3} {C.SUM + 1} 1', f'troop_slot_eq {C.S3} {C.SUM + 2} 81'])   # 6 정상
t([f'party_set_slot :l42 {C.BORN_SLOT} 5', *val], ['ge :l40 2', a_eq(C.A_PARTY, ':l42'), c_eq(C.C_STATE, C.CS_ARMY), 'troop_slot_eq :l41 10 :l42'])        # 7 생성 시각 → 다시 잇기
t([a_set(C.A_CMD, C.CMD_PATROL), a_set(C.A_TARGET, 5), *val], ['eq :l40 1', a_eq(C.A_CMD, 0)])                                        # 8 명령 목표
t([a_set(C.A_CMD, C.CMD_PATROL), a_set(C.A_TARGET, 'p_town_1'), *val], ['eq :l40 0', a_eq(C.A_CMD, C.CMD_PATROL)])                        # 9 정상 명령
t([a_set(C.A_GROUP, 3), f'troop_set_slot {C.S3} {gb} 1', f'troop_set_slot {C.S3} {gb + C.G_LEADER} 22', *val], ['eq :l40 1', f'troop_slot_eq {C.S3} {gb + C.G_LEADER} {I}'])              # 10 그룹 지도자
t(['troop_set_slot :l41 2 2', *val], ['eq :l40 1', 'troop_slot_eq :l41 2 0'])                                                              # 11 영주 표시
t(['assign :l48 -1', f'try_for_range :l49 {C.CENTERS[0]} {C.CENTERS[1]}', 'party_slot_eq :l49 7 trp_player', 'assign :l48 :l49', 'end_try', 'party_set_slot :l48 7 :l41', *val], ['ge :l48 0', 'eq :l40 1', 'party_slot_eq :l48 7 trp_player'])       # 12 영지
t(['assign omcs_off 1', 'call_script omcs_tick', 'get_party_ai_behavior :l50 :l42', 'get_party_ai_object :l51 :l42', f'store_distance_to_party_from_party :l52 :l42 {SH}', 'party_relocate_near_party :l42 p_town_1 1', 'call_script omcs_tick',
   'get_party_ai_behavior :l53 :l42', 'get_party_ai_object :l54 :l42', 'call_script omcs_avail'], ['eq omcs_frozen 1', a_eq(C.A_FLAG, 2), 'eq :l53 1', f'eq :l54 {SH}', 'eq reg0 1'])              # 13 동결
t(['assign omcs_off 0', 'call_script omcs_tick', 'get_party_ai_behavior :l53 :l42'], ['eq omcs_frozen 0', a_eq(C.A_FLAG, 0), 'eq :l53 0'])             # 14 해제
t([*count(':l55'), 'remove_party :l42', *val], ['ge :l40 1', c_eq(C.C_STATE, C.CS_WAIT), a_eq(C.A_PARTY, 0), 'troop_slot_eq :l41 10 -1', f'troop_slot_eq {C.S3} {gb} 0'])                      # 15 파티 없어짐, 그룹 해산
t([c_set(C.C_STATE, 0), *spawn, *count(':l55'), f'call_script oso_wounded {SH} {SOL}', 'assign :l56 reg0', *val, *count(':l57'), 'val_sub :l57 :l55', f'call_script oso_wounded {SH} {SOL}', 'val_sub reg0 :l56', 'assign :l58 reg0'],
  ['eq :l40 1', 'eq :l57 80', 'eq :l58 7', '!party_is_active :l42'])                                                                      # 16 빈 자리의 부대 → 주둔군(부상 보존)
t([*spawn, *link, c_set(C.C_LORD, 1), 'troop_set_slot :l41 2 2', 'troop_set_faction :l41 fac_player_supporters_faction', 'party_set_slot :l42 0 13', *val, 'assign omcs_budget 300', 'assign :l59 oso_funds', *count(':l55'), 'call_script omcs_cleanup', 'assign :l60 reg0', *count(':l57'),
   'val_sub :l57 :l55', 'val_sub :l59 oso_funds'], ['eq :l40 0', 'eq :l60 0', 'eq :l57 80', 'eq :l59 -300', 'eq omcs_off 1', c_eq(C.C_STATE, 0), c_eq(C.C_LORD, 0), 'troop_slot_eq :l41 2 0', '!party_is_active :l42', a_eq(C.A_GROUP, -1)])             # 17 정리
t(['assign omcs_off 0', *val, 'call_script omcs_avail'], ['eq :l40 0', 'eq reg0 0'])
N = load_names(sys.argv[1]); Q = []


def q(s):
    if s not in Q:
        Q.append(s)
    return f'qstr_omcsq_{Q.index(s)}'


def rec(**kv):
    return ['dict_create :l120', f'dict_load_file_json :l120 {q("omcsprobe3")} 2', *[f'dict_set_int :l120 {q(k)} {v}' for k, v in kv.items()], f'dict_save_json :l120 {q("omcsprobe3")}', 'dict_free :l120']


auto = ['assign :l100 0', 'assign :l101 0', *[x for i, (s, c) in enumerate(T) for x in (*s, 'try_begin', *c, 'val_add :l100 1', ELSE, f'val_add :l101 {1 << i}', 'end_try')], *rec(passed=':l100', failbits=':l101', total=str(len(T))), f'display_message {q("OMCS판정 끝")}']
army = [*spawn, *link, f'party_add_members :l42 {SOL} 1500', f'party_relocate_near_party :l42 {C.CENTERS[0]} 2', *rec(army=':l42')]
rest = ['assign g_last_rest_center -1', 'assign g_last_rest_payment_until -1', 'rest_for_hours_interactive 48 20 0', 'change_screen_return']
state = [f'troop_get_slot :l1 {C.S2} {ab}', f'troop_get_slot :l2 {C.S1} {cb}', 'assign :l3 -1', 'try_begin', 'gt :l1 0', 'party_is_active :l1', 'get_party_ai_behavior :l3 :l1', 'end_try', f'store_distance_to_party_from_party :l7 :l1 {SH}', 'party_get_num_companions :l8 :l1', 'store_current_hours :l4', f'troop_get_slot :l6 {C.S2} {ab + C.A_FLAG}', *rec(s_party=':l1', s_state=':l2', s_beh=':l3', s_hours=':l4', s_frozen='omcs_frozen', s_flag=':l6', s_version='omcs_version', s_dist=':l7', s_size=':l8')]
OPTS = [('auto', 'OMCS판정 1. 자동', auto), ('army', 'OMCS판정 2. 지휘관 하나와 군대', army), ('off', 'OMCS판정 3. 끄기', ['assign omcs_off 1']), ('on', 'OMCS판정 4. 켜기', ['assign omcs_off 0']), ('rest', 'OMCS판정 5. 2일 쉬기', rest), ('state', 'OMCS판정 6. 상태 기록', state),
        ('lv', 'OMCS판정 7. 시설 5등급, 자금', ['assign oso_lv_warhq 5', 'assign oso_lv_quarters 3', 'assign oso_funds 12345678'])]
src, out = sys.argv[1], sys.argv[2]
assert os.sep + 'modules' + os.sep not in os.path.abspath(out).lower() + os.sep
os.makedirs(out)
for f in os.listdir(src):
    if f.endswith('.txt'):
        shutil.copyfile(os.path.join(src, f), os.path.join(out, f))
amod = type('M', (), {})(); amod.kinds = dict(KINDS); amod.N = {k: list(v) for k, v in N.items()}; amod.N['menu'] += ['menu_omcsq']; amod.N['qstr'] += [f'qstr_omcsq_{i}' for i in range(len(Q))]
blk = lambda L, w: ' '.join(block_tokens(assemble(L, amod, w)))  # noqa: E731


def edit(f, fn):
    L, n = split_tail(read_lines(os.path.join(out, f))); write_lines(os.path.join(out, f), fn(L) + [''] * max(n, 1))


def menus(L):
    L[1] = L[1].replace(L[1].strip(), str(int(L[1]) + 1)); i = next(k for k, x in enumerate(L) if x.startswith('menu_camp ')); h = L[i].split()
    o = lambda a, b, c: f'mno_omcsq_{a} 0 {txt("{!}" + b)} {blk(c, a)} . '  # noqa: E731
    L += [f'menu_omcsq {h[1]} {txt("{!}OMCS 판정")} {h[3]} 0 {len(OPTS) + 1}', ' ' + ''.join(o(*x) for x in OPTS) + o('out', '지도로', ['change_screen_map'])]
    L[i] = L[i][:L[i].rfind(h[-1])] + str(int(h[-1]) + 1); L[i + 1] = ' ' + o('go', 'OMCS 판정', ['jump_to_menu menu_omcsq']) + L[i + 1].lstrip(); return L


def strings(L):
    L[0] = L[0].replace(L[0].strip(), str(int(L[0]) + len(Q))); return L + [f'qstr_omcsq_{i} {txt(s)}' for i, s in enumerate(Q)]


edit('menus.txt', menus); edit('quick_strings.txt', strings)
print('자동 판정', len(T), '선택지', len(OPTS))
