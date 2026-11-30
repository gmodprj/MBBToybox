"""OMCS P28 게임 내 판정(17단계 출력에 임시 메뉴, 정식 빌드에 넣지 않음). 사용: py -I -X utf8 omcs_probe6.py <17단계 출력> <새 폴더>
야영 메뉴에 'OMCS 판정'. 세이브 p23(지휘관 4명). 결과는 omcsprobe6.json."""
import os
import shutil
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from wbfmt import load_names, read_lines, write_lines, block_tokens  # noqa: E402
from port_items import split_tail, KINDS  # noqa: E402
from pf_settings import txt  # noqa: E402
from pf_hooks import assemble  # noqa: E402
import omcs_core as C  # noqa: E402
import omcs_army as A  # noqa: E402
import omcs_order as D  # noqa: E402

ELSE, SH, S1, S2, S3, C0 = 'else_try_begin', C.SH, C.S1, C.S2, C.S3, C.C0
ab = lambda i: C.AB + C.AW * i  # noqa: E731
party = lambda i, r: [f'troop_get_slot {r} {S2} {ab(i)}']  # noqa: E731
T = []


def t(setup, conds):
    T.append((setup, conds))


st = lambda i: [*party(i, ':l60'), 'get_party_ai_behavior :l61 :l60', 'get_party_ai_object :l62 :l60', 'party_get_attached_to :l63 :l60', f'troop_get_slot :l64 {S2} {ab(i) + C.A_CMD}', f'troop_get_slot :l65 {S2} {ab(i) + C.A_STATE}']  # noqa: E731
pre = ['assign omcs_budget 5000000', 'assign omcs_remote 0', 'assign oso_lv_warhq 5', 'assign oso_suspended 0', *[x for i in range(3) for x in (f'call_script omcs_draft_new {i} {i}', f'call_script omcs_army_create {i}')]]
own = 'p_castle_1'
t([*pre, *st(2)], [f'eq :l63 {SH}'])                                                                                                                        # 1 생성
# 2 우리 성 찾기: 세력이 같은 성(없으면 실패)
t([*party(0, ':l1'), 'store_faction_of_party :l2 :l1', 'assign :l50 -1', 'try_for_range :l3 p_castle_1 p_village_1', 'store_faction_of_party :l4 :l3', 'eq :l4 :l2', 'assign :l50 :l3', 'end_try'], ['gt :l50 0'])
t(['call_script omcs_order_set 0 2 :l50 0', 'assign :l51 reg0', *st(0)], ['eq :l51 0', 'eq :l61 1', 'eq :l62 :l50', '!ge :l63 0', 'eq :l64 2'])                 # 3 이동
t(['call_script omcs_order_set 1 1 0 0', 'assign :l51 reg0', *st(1)], ['eq :l51 0', 'eq :l61 10', '!ge :l63 0', 'eq :l65 1', 'party_slot_eq :l60 4 11'])        # 4 추종
t(['call_script omcs_order_set 2 3 :l50 10', 'assign :l51 reg0', *st(2)], ['eq :l51 0', 'eq :l61 3', 'eq :l62 :l50', 'eq :l65 3'])                              # 5 순찰
t(['call_script omcs_order_set 2 4 :l50 0', 'assign :l51 reg0', *st(2)], ['eq :l51 0', 'eq :l64 4'])                                                           # 6 방어
t([*party(2, ':l1'), 'store_faction_of_party :l2 :l1', 'assign :l54 -1', 'try_for_range :l3 p_town_1 p_castle_1', 'store_faction_of_party :l4 :l3', 'store_relation :l5 :l2 :l4', '!ge :l5 0', 'assign :l54 :l3', 'end_try', 'call_script omcs_order_set 2 4 :l54 0', 'assign :l51 reg0', *st(2), 'store_faction_of_party :l90 :l60', 'store_faction_of_party :l91 :l54', 'store_relation :l92 :l90 :l91', 'assign :l93 :l51', 'assign :l94 :l62'], ['gt :l54 0', '!ge :l92 0', 'eq :l51 7', 'eq :l64 4', 'eq :l62 :l50'])                                       # 7 적 거점 방어 거부(앞 명령 유지)
t(['assign omcs_od_cmd 2', 'assign omcs_od_kind 0', 'call_script omcs_od_list 2', 'assign :l51 reg0', f'troop_get_slot :l52 {S3} {D.OD_KEY}', f'troop_get_slot :l53 {S3} {D.OD_KEY + 59}'], ['eq :l51 60', 'ge :l53 :l52'])      # 8 목록
t(['assign omcs_od_cmd 5', 'call_script omcs_od_list 2', 'assign :l51 reg0', f'troop_get_slot :l52 {S3} {D.OD_AT}', 'call_script omcs_order_set 2 5 :l52 0', 'assign :l53 reg0', *st(2)], ['gt :l51 0', 'eq :l53 0', 'eq :l61 4', 'eq :l62 :l52'])      # 9 공격
t(['call_script omcs_validate', 'assign :l51 reg0', 'call_script omcs_order_set 2 13 0 0', 'assign :l52 reg0', *st(2), 'assign :l70 :l51', 'assign :l71 :l52', 'assign :l72 :l61', 'assign :l73 :l62', 'assign :l74 :l63', 'assign :l75 :l64', f'store_distance_to_party_from_party :l76 :l60 {SH}', 'call_script omcs_refuge :l60', 'assign :l77 reg0', 'store_distance_to_party_from_party :l78 :l60 :l77'], ['eq :l51 0', 'eq :l52 0', 'assign :l79 0', 'try_begin', 'ge :l76 2', 'eq :l72 1', 'eq :l73 :l77', 'eq :l74 -1', 'eq :l75 13', 'assign :l79 1', ELSE, '!ge :l76 2', 'eq :l74 :l77', 'eq :l75 0', 'assign :l79 1', 'end_try', 'eq :l79 1'])      # 10 긴급 후퇴(요새 앞이라 바로 안으로)
t(['call_script omcs_order_stop 1', *st(1)], ['eq :l61 0', 'eq :l64 0', 'party_slot_eq :l60 4 0'])                                                             # 11 취소
t([*party(1, ':l1'), 'assign omcs_od_cmd 8', 'call_script omcs_od_list 2', 'assign :l51 reg0', 'call_script omcs_order_set 2 8 :l1 0', 'assign :l52 reg0', *st(2)], ['ge :l51 2', 'eq :l52 0'])      # 12 합류
N = load_names(sys.argv[1]); Q = []


def q(s):
    if s not in Q:
        Q.append(s)
    return f'qstr_omcsq_{Q.index(s)}'


def rec(**kv):
    return ['dict_create :l120', f'dict_load_file_json :l120 {q("omcsprobe6")} 2', *[f'dict_set_int :l120 {q(k)} {v}' for k, v in kv.items()], f'dict_save_json :l120 {q("omcsprobe6")}', 'dict_free :l120']


say = lambda s: f'display_message {q("OMCS판정 " + s)}'  # noqa: E731
auto = ['assign :l100 0', 'assign :l101 0', *[x for i, (s, c) in enumerate(T) for x in (*s, 'try_begin', *c, 'val_add :l100 1', ELSE, f'val_add :l101 {1 << i}', 'end_try')], *rec(passed=':l100', failbits=':l101', total=str(len(T)), castle=':l50', t7_ret=':l93', t7_obj=':l94', t7_fac=':l90', t7_tfac=':l91', t7_rel=':l92', t10_val=':l70', t10_ret=':l71', t10_beh=':l72', t10_obj=':l73', t10_att=':l74', t10_cmd=':l75', t10_dsh=':l76', t10_ref=':l77', t10_dref=':l78'), say('끝')]
follow = ['call_script omcs_order_set 1 1 0 0', *rec(follow='reg0'), say('추종')]
foe = ['set_spawn_radius 1', 'spawn_around_party p_main_party pt_looters', 'assign :l0 reg0', f'troop_set_slot {S3} 1100 :l0', 'party_add_members :l0 trp_looter 40', 'party_set_ai_behavior :l0 4', 'party_set_ai_object :l0 p_main_party', 'party_set_ai_initiative :l0 0', say('적')]
hunt = ['set_spawn_radius 4', f'spawn_around_party {SH} pt_looters', 'assign :l0 reg0', f'troop_set_slot {S3} 1101 :l0', 'party_add_members :l0 trp_looter 20', 'party_set_ai_behavior :l0 0', 'party_set_ai_initiative :l0 0', 'call_script omcs_order_set 2 5 :l0 0', *rec(hunt='reg0'), say('사냥')]
move = [*party(0, ':l1'), 'store_faction_of_party :l2 :l1', 'assign :l5 -1', 'try_for_range :l3 p_castle_1 p_village_1', 'store_faction_of_party :l4 :l3', 'eq :l4 :l2', 'assign :l5 :l3', 'end_try', 'call_script omcs_order_set 0 2 :l5 0', *rec(move='reg0'), say('이동')]
stat = [*[x for i in range(3) for x in (*st(i), 'assign :l70 -1', 'try_begin', 'gt :l60 0', 'party_is_active :l60', f'store_distance_to_party_from_party :l70 :l60 {SH}', 'party_get_num_companions :l71 :l60', 'store_distance_to_party_from_party :l72 :l60 p_main_party', 'end_try',
                                        *rec(**{f'{k}{i}': f':l{v}' for k, v in (('beh', 61), ('obj', 62), ('att', 63), ('cmd', 64), ('state', 65), ('sh', 70), ('n', 71), ('pl', 72))}))],
        f'troop_get_slot :l0 {S3} 1101', 'assign :l1 0', 'try_begin', 'gt :l0 0', 'party_is_active :l0', 'assign :l1 1', 'end_try', 'call_script omcs_validate', *rec(prey=':l1', val='reg0'), say('기록')]
kill = [f'troop_get_slot :l0 {S3} 1100', 'try_begin', 'gt :l0 0', 'party_is_active :l0', 'remove_party :l0', 'end_try', say('치움')]
OPTS = [('auto', '1. 자동', auto), ('follow', '2. 추종', follow), ('foe', '3. 나를 쫓는 적', foe), ('hunt', '4. 사냥', hunt), ('move', '5. 성으로 이동', move), ('stat', '6. 상태 기록', stat), ('kill', '7. 적 치우기', kill)]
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
    o = lambda a, b, c: f'mno_omcsq_{a} 0 {txt("{!}OMCS판정 " + b)} {blk(c, a)} . '  # noqa: E731
    L += [f'menu_omcsq {h[1]} {txt("{!}OMCS 판정")} {h[3]} 0 {len(OPTS) + 1}', ' ' + ''.join(o(*x) for x in OPTS) + o('out', '지도로', ['change_screen_map'])]
    L[i] = L[i][:L[i].rfind(h[-1])] + str(int(h[-1]) + 1); L[i + 1] = ' ' + o('go', '메뉴', ['jump_to_menu menu_omcsq']) + L[i + 1].lstrip(); return L


def strings(L):
    L[0] = L[0].replace(L[0].strip(), str(int(L[0]) + len(Q))); return L + [f'qstr_omcsq_{i} {txt(s)}' for i, s in enumerate(Q)]


edit('menus.txt', menus); edit('quick_strings.txt', strings)
print('자동 판정', len(T), '선택지', len(OPTS))
