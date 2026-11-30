"""OMCS P30 게임 내 판정(17단계 출력에 임시 메뉴, 정식 빌드에 넣지 않음). 사용: py -I -X utf8 omcs_probe9.py <17단계 출력> <새 폴더>
야영 메뉴에 'OMCS 판정'. 세이브 p23(지휘관 4명). 결과는 omcsprobe9.json."""
import os
import shutil
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from wbfmt import load_names, read_lines, write_lines, block_tokens, parse_block  # noqa: E402
from port_items import split_tail, KINDS  # noqa: E402
from pf_settings import txt  # noqa: E402
from pf_hooks import assemble  # noqa: E402
import omcs_core as C  # noqa: E402
import oso_patch as O  # noqa: E402
import omcs_army as A  # noqa: E402
import omcs_siege as SG  # noqa: E402

ELSE, SH, S1, S2, S3, C0 = 'else_try_begin', C.SH, C.S1, C.S2, C.S3, C.C0
ab = lambda i: C.AB + C.AW * i  # noqa: E731
party = lambda i, r: [f'troop_get_slot {r} {S2} {ab(i)}']  # noqa: E731
T = []


def t(setup, conds):
    T.append((setup, conds))


pre = ['assign omcs_budget 5000000', 'assign omcs_remote 0', 'assign oso_lv_warhq 5', 'assign oso_suspended 0', *[x for i in range(3) for x in (f'call_script omcs_draft_new {i} {i}', f'call_script omcs_army_create {i}', f'troop_set_slot {S2} {ab(i) + 20} 0')]]
TG = f'troop_get_slot :l50 {S3} 1100'
st = lambda i, c, v, w: [f'troop_get_slot {c} {S2} {ab(i) + C.A_CMD}', f'troop_get_slot {v} {S2} {ab(i) + C.A_STATE}', f'troop_get_slot {w} {S2} {ab(i)}']  # noqa: E731
# 요새에서 가장 가까운 적 도시·성. 주둔군은 시험용으로 정한다
find = lambda slot, skip: ['call_script omcs_mode', 'assign :l1 reg1', 'assign :l2 -1', 'assign :l3 1000000', 'try_for_range :l4 p_town_1 p_village_1', *[f'!troop_slot_eq {S3} {k} :l4' for k in skip], 'party_slot_eq :l4 54 -1', 'store_faction_of_party :l5 :l4', '!eq :l5 :l1', 'store_relation :l6 :l1 :l5', '!ge :l6 0', f'store_distance_to_party_from_party :l7 :l4 {SH}', '!ge :l7 :l3', 'assign :l3 :l7', 'assign :l2 :l4', 'end_try', f'troop_set_slot {S3} {slot} :l2']  # noqa: E731
def garrison(reg, n, troop):
    return [f'party_get_num_companion_stacks :l40 {reg}', 'try_for_range_backwards :l41 0 :l40', f'party_stack_get_troop_id :l42 {reg} :l41', '!troop_is_hero :l42', f'party_stack_get_size :l43 {reg} :l41', f'party_remove_members {reg} :l42 :l43', 'end_try', f'party_add_members {reg} {troop} {n}']


run = lambda i: [f'troop_get_slot :l51 {S2} {ab(i)}', f'call_script omcs_order_run {i} :l51']  # noqa: E731
near = lambda i, r=':l50': [f'troop_get_slot :l52 {S2} {ab(i)}', 'call_script omcs_release :l52', f'party_relocate_near_party :l52 {r} 1']  # noqa: E731
setc = ['assign omcs_c_sg_need 150', 'assign omcs_c_sg_assault 200', 'assign omcs_c_sg_hours 3']
t([*pre, *setc, *find(1100, []), TG, 'call_script omcs_order_check 0 6', 'assign :l60 reg0'], ['eq :l60 0', 'gt :l50 0'])      # 1 목표와 명령 가능
t(['assign omcs_od_cmd 6', 'call_script omcs_od_list 0', 'assign :l61 reg0', 'assign omcs_od_cmd 7', 'call_script omcs_od_list 0', 'assign :l62 reg0', f'troop_get_slot :l63 {S3} 900'], ['gt :l61 0', 'ge :l62 0'])      # 2 목록
t([TG, *garrison(':l50', 40, 'trp_looter'), 'call_script omcs_sg_def :l50', 'assign :l64 reg0', 'assign :l65 reg1', 'call_script omcs_od_siege 0 :l50', 'assign :l66 reg1', 'assign :l67 reg2'], ['gt :l64 1', 'ge :l65 40', 'gt :l66 0', 'gt :l67 0'])      # 3 전투력
t([TG, 'call_script omcs_order_set 0 6 :l50 0', 'assign :l68 reg0', *st(0, ':l69', ':l70', ':l71'), 'get_party_ai_behavior :l72 :l71'], ['eq :l68 0', 'eq :l69 6', 'eq :l70 2', 'eq :l72 1'])      # 4 접근
t([TG, *near(0), f'troop_get_slot :l51 {S2} {ab(0)}', 'party_add_members :l51 trp_dragon_knight 150', *run(0), *st(0, ':l69', ':l70', ':l71'), 'party_get_slot :l73 :l50 54', 'party_get_slot :l74 :l50 35'], ['eq :l73 :l71', 'eq :l74 5', 'eq :l70 6'])      # 5 포위 시작
t(['call_script omcs_cmd_check 0', 'assign :l75 reg0', 'call_script omcs_sg_check 0', 'assign :l76 reg0'], ['eq :l75 2', 'eq :l76 0'])      # 6 포위 중 검사
t([TG, 'call_script omcs_order_set 1 7 :l50 0', 'assign :l77 reg0', *near(1), *run(1), *st(1, ':l69', ':l70', ':l71')], ['eq :l77 0', 'eq :l69 7', 'eq :l70 7'])      # 7 참여
t([TG, 'call_script omcs_order_stop 0', 'party_get_slot :l73 :l50 54', f'troop_get_slot :l78 {S2} {ab(1)}'], ['eq :l73 :l78'])      # 8 이어받음
t([TG, 'call_script omcs_order_stop 1', 'party_get_slot :l73 :l50 54', 'party_get_slot :l74 :l50 35'], ['eq :l73 -1', 'eq :l74 0'])      # 9 해제
t([TG, 'call_script omcs_order_set 1 7 :l50 0', 'assign :l77 reg0'], ['eq :l77 7'])      # 10 포위가 없으면 참여 거부
t(['assign :l79 players_kingdom', 'assign :l80 player_has_homage', 'assign players_kingdom fac_kingdom_1', 'assign player_has_homage 1', 'call_script omcs_order_check 0 6', 'assign :l81 reg0', 'call_script omcs_order_check 0 7', 'assign :l82 reg0', 'assign player_has_homage 0', 'call_script omcs_order_check 0 7', 'assign :l83 reg0', 'assign players_kingdom :l79', 'assign player_has_homage :l80'], ['eq :l81 8', 'eq :l82 0', 'eq :l83 9'])      # 11 봉신·용병
t(['call_script omcs_validate', 'assign :l84 reg0'], ['eq :l84 0'])      # 12 무결성
N = load_names(sys.argv[1]); Q = []


def q(s):
    if s not in Q:
        Q.append(s)
    return f'qstr_omcsq_{Q.index(s)}'


def rec(**kv):
    return ['dict_create :l120', f'dict_load_file_json :l120 {q("omcsprobe9")} 2', *[f'dict_set_int :l120 {q(k)} {v}' for k, v in kv.items()], f'dict_save_json :l120 {q("omcsprobe9")}', 'dict_free :l120']


say = lambda s: f'display_message {q("OMCS판정 " + s)}'  # noqa: E731
auto = ['assign :l100 0', 'assign :l101 0', *[x for i, (s, c) in enumerate(T) for x in (*s, 'try_begin', *c, 'val_add :l100 1', ELSE, f'val_add :l101 {1 << i}', 'end_try')],
        *rec(passed=':l100', failbits=':l101', total=str(len(T)), target=':l50', nsiege=':l61', njoin=':l62', sdef=':l64', sn=':l65', mine=':l66', need=':l67', val0=':l84'), say('끝')]
setup = lambda n, tr, pct: [*setc, f'assign omcs_c_sg_assault {pct}', TG, *garrison(':l50', n, tr), 'call_script omcs_order_stop 0', 'call_script omcs_order_stop 1', 'call_script omcs_order_set 0 6 :l50 0', 'call_script omcs_order_set 1 6 :l50 0', *near(0), *near(1)]  # noqa: E731
win = [*setup(40, 'trp_looter', 200), say('공략(약한 수비)')]
lose = [*find(1100, [1100]), *setup(1500, 'trp_dragon_knight', 1), 'assign omcs_c_sg_need 1', *run(0), *run(1), say('공략(강한 수비)')]
peace = [TG, 'store_faction_of_party :l5 :l50', 'call_script omcs_mode', 'call_script diplomacy_start_peace_between_kingdoms reg1 :l5 0', say('평화')]
selfs = [TG, *garrison(':l50', 20, 'trp_looter'), *setc, 'assign omcs_c_ai_leash 300', 'call_script omcs_order_stop 0', 'call_script omcs_order_stop 1', 'call_script omcs_order_stop 2', f'troop_set_slot {S2} {ab(0) + 20} 1', f'troop_set_slot {S2} {ab(1) + 20} 2', *near(0), 'call_script omcs_sg_scan', f'troop_get_slot :l51 {S2} {ab(0)}', 'call_script omcs_ai_power 0 :l51', 'call_script omcs_sg_auto 0 :l51 reg0', 'assign :l53 reg0', *rec(selfauto=':l53'), say('자율 공성')]
stat = [TG, 'party_get_slot :l1 :l50 54', 'party_get_slot :l2 :l50 35', 'store_faction_of_party :l3 :l50', 'party_get_num_companions :l4 :l50', 'party_get_slot :l5 :l50 7', 'party_get_slot :l6 :l50 64', 'store_current_hours :l7', 'call_script omcs_sg_def :l50', 'assign :l8 reg0', 'assign :l9 reg1', *rec(target=':l50', s54=':l1', s35=':l2', fac=':l3', garr=':l4', owner=':l5', s64=':l6', hour=':l7', sdef=':l8', sn=':l9'),
        *[x for i in range(3) for x in (f'troop_get_slot :l10 {S2} {ab(i)}', *[f'assign :l{k} -9' for k in range(11, 20)], f'troop_get_slot :l11 {S2} {ab(i) + C.A_CMD}', f'troop_get_slot :l12 {S2} {ab(i) + C.A_STATE}', f'troop_get_slot :l13 {S2} {ab(i) + C.A_TARGET}', f'troop_get_slot :l14 {S2} {ab(i) + 33}', f'troop_get_slot :l20 {S1} {C.CB + C.CW * i + 12}',
                                        'try_begin', 'gt :l10 0', 'party_is_active :l10', 'get_party_ai_behavior :l15 :l10', 'store_distance_to_party_from_party :l16 :l10 :l50', 'party_get_num_companions :l17 :l10', 'party_get_battle_opponent :l18 :l10', 'party_get_slot :l19 :l10 8', 'end_try',
                                        *rec(**{f'{k}{i}': f':l{v}' for k, v in (('p', 10), ('cmd', 11), ('state', 12), ('tgt', 13), ('self', 14), ('beh', 15), ('dist', 16), ('n', 17), ('opp', 18), ('asl', 19), ('won', 20))}))], f'troop_get_slot :l21 {S3} {SG.CT_N}', 'call_script omcs_validate', 'assign :l22 reg0', f'troop_get_slot :l23 {S3} 1110', f'troop_get_slot :l24 {S3} 1111', f'troop_get_slot :l25 {S3} 1112', *rec(table=':l21', val=':l22', tickopp=':l23', tickhour=':l24', tickown=':l25'), say('기록')]
ADD = [f'troop_get_slot :l150 {S2} {ab(0)}', 'assign :l151 -9', 'store_current_hours :l152', 'try_begin', 'gt :l150 0', 'party_is_active :l150', 'party_get_battle_opponent :l151 :l150', 'end_try', 'try_begin', 'gt :l151 0', f'troop_set_slot {S3} 1110 :l151', f'troop_get_slot :l153 {S3} 1100', 'store_faction_of_party :l154 :l153', 'store_faction_of_party :l155 :l150', 'eq :l154 :l155', f'troop_get_slot :l156 {S3} 1112', 'val_add :l156 1', f'troop_set_slot {S3} 1112 :l156', 'end_try', f'troop_set_slot {S3} 1111 :l152']
OPTS = [('auto', '1. 자동', auto), ('win', '2. 공략 약한 수비', win), ('lose', '3. 공략 강한 수비', lose), ('stat', '4. 기록', stat), ('peace', '5. 평화', peace), ('self', '6. 자율 공성', selfs)]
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


def scripts(L):      # omcs_tick 앞에
    i = next(k for k, x in enumerate(L) if x.split() == ['omcs_tick', '-1']) + 1; ops, _ = parse_block(L[i].split(), 0)
    L[i] = ' ' + ' '.join(block_tokens(assemble(ADD, amod, 'tick') + ops)) + ' '; return L


def strings(L):
    L[0] = L[0].replace(L[0].strip(), str(int(L[0]) + len(Q))); return L + [f'qstr_omcsq_{i} {txt(s)}' for i, s in enumerate(Q)]


edit('scripts.txt', scripts); edit('menus.txt', menus); edit('quick_strings.txt', strings)
print('자동 판정', len(T), '선택지', len(OPTS))
