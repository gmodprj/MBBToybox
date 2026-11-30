"""OMCS P32 게임 내 판정(17단계 출력에 임시 메뉴, 정식 빌드에 넣지 않음). 사용: py -I -X utf8 omcs_probe10.py <17단계 출력> <새 폴더>
야영 메뉴에 'OMCS 판정'. 세이브 p23(지휘관 4명). 결과는 omcsprobe10.json."""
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

ELSE, SH, S1, S2, S3, C0 = 'else_try_begin', C.SH, C.S1, C.S2, C.S3, C.C0
ab = lambda i: C.AB + C.AW * i  # noqa: E731
party = lambda i, r: [f'troop_get_slot {r} {S2} {ab(i)}']  # noqa: E731
T = []


def t(setup, conds):
    T.append((setup, conds))


pre = ['assign omcs_budget 5000000', 'assign omcs_remote 0', 'assign oso_lv_warhq 5', 'assign oso_suspended 0', *[x for i in range(3) for x in (f'call_script omcs_draft_new {i} {i}', f'call_script omcs_army_create {i}', f'troop_set_slot {S2} {ab(i) + 20} 0')]]
c0 = lambda i: f'trp_omcs_cmd_{i + 1:02d}'  # noqa: E731
cb = lambda i: C.CB + C.CW * i  # noqa: E731
near = lambda cond, dst: ['assign :l2 -1', 'assign :l3 1000000', 'try_for_range :l4 p_town_1 p_village_1', *cond, f'store_distance_to_party_from_party :l7 :l4 {SH}', '!ge :l7 :l3', 'assign :l3 :l7', 'assign :l2 :l4', 'end_try', f'assign {dst} :l2']  # noqa: E731
OWN = ['store_faction_of_party :l5 :l4', f'eq :l5 {C.PSF}']
FOE = ['store_faction_of_party :l5 :l4', f'store_relation :l6 :l5 {C.PSF}', '!ge :l6 0']
lord = lambda i, r: [f'troop_get_slot {r} {S1} {cb(i) + C.C_LORD}']  # noqa: E731
# 우리 왕국의 도시·성이 없으면 요새에서 가장 가까운 곳을 우리 것으로
t([*pre, *near(OWN, ':l50'), 'try_begin', 'eq :l50 -1', *near([], ':l50'), f'call_script give_center_to_faction :l50 {C.PSF}', 'end_try', 'party_set_slot :l50 7 -1', 'assign g_player_court -1', f'troop_set_slot {S3} 1100 :l50', 'call_script omcs_ld_check 0', 'assign :l60 reg0'], ['eq :l60 0', 'gt :l50 0'])      # 1 임명 가능
t(['call_script omcs_ld_appoint 0', 'assign :l61 reg0', *party(0, ':l62'), 'party_get_slot :l63 :l62 0', f'store_faction_of_troop :l64 {c0(0)}', 'call_script omcs_validate', 'assign :l65 reg0', *lord(0, ':l66')], ['eq :l61 0', 'eq :l63 13', f'eq :l64 {C.PSF}', 'eq :l65 0', 'eq :l66 1', f'troop_slot_eq {c0(0)} 2 2', f'troop_slot_eq {c0(0)} 10 :l62'])      # 2 임명
t([f'troop_get_slot :l50 {S3} 1100', 'call_script omcs_ld_fief 0 :l50', 'assign :l67 reg0', 'call_script omcs_ld_list 0 0', 'assign :l68 reg0', 'call_script omcs_ld_give 0 :l50', 'assign :l69 reg0', 'call_script omcs_ld_fiefs 0', 'assign :l70 reg0'], ['eq :l67 1', 'gt :l68 0', 'eq :l69 0', f'party_slot_eq :l50 7 {c0(0)}', 'eq :l70 1'])      # 3 배정
t([*party(0, ':l62'), 'call_script omcs_order_set 0 3 :l50 15', 'assign :l71 reg0', 'party_get_slot :l72 :l62 4', 'call_script party_set_ai_state :l62 4 :l50', f'call_script process_hero_ai {c0(0)}', 'party_get_slot :l73 :l62 4'], ['eq :l71 0', 'eq :l72 :l73', '!eq :l73 4'])      # 4 명령이 있으면 원본 AI가 움직이지 않음
t(['call_script omcs_order_stop 0', 'party_get_slot :l72 :l62 4', 'call_script party_set_ai_state :l62 4 :l50', 'party_get_slot :l73 :l62 4'], ['eq :l72 -1', 'eq :l73 4'])      # 5 취소하면 원본 AI
t([f'call_script change_troop_faction {c0(0)} fac_kingdom_1', f'store_faction_of_troop :l64 {c0(0)}'], [f'eq :l64 {C.PSF}', f'troop_slot_eq {c0(0)} 2 2'])      # 6 망명 없음
t(['party_get_num_companions :l74 :l62', f'troop_set_slot {c0(0)} 11 30000', f'call_script hire_men_to_kingdom_hero_party {c0(0)}', 'party_get_num_companions :l75 :l62'], ['ge :l75 :l74'])      # 7 병력을 깎지 않음
t(['call_script omcs_ld_take 0 :l50', 'assign :l76 reg0', 'call_script omcs_ld_fiefs 0', 'assign :l77 reg0'], ['eq :l76 0', 'eq :l77 0', 'party_slot_eq :l50 7 trp_player'])      # 8 회수
t(['call_script omcs_ld_appoint 1', 'assign :l78 reg0', *party(1, ':l79'), 'party_clear :l79', 'remove_party :l79', f'troop_set_slot {c0(1)} 10 -1', 'call_script omcs_validate', f'call_script create_kingdom_hero_party {c0(1)} :l50', f'call_script hire_men_to_kingdom_hero_party {c0(1)}', 'party_add_members pout_party trp_dragon_knight 20', 'call_script omcs_validate', *party(1, ':l80'), 'call_script omcs_army_ok 1', 'assign :l81 reg0', 'party_get_template_id :l104 :l80'], ['eq :l78 0', 'eq :l81 1', f'troop_slot_eq {c0(1)} 10 :l80', 'eq :l104 pt_kingdom_hero_party'])      # 9 새 부대 잇기
t(['party_get_num_companions :l82 :l80', 'call_script omcs_ld_dismiss 1', 'assign :l83 reg0', *party(1, ':l85'), 'party_get_num_companions :l86 :l85', 'party_get_template_id :l87 :l85', 'party_stack_get_troop_id :l88 :l85 0', 'assign :l89 0', 'try_for_parties :l1', 'party_get_num_companion_stacks :l2 :l1', 'gt :l2 0', 'party_stack_get_troop_id :l3 :l1 0', f'eq :l3 {c0(1)}', 'val_add :l89 1', 'end_try'], ['eq :l83 0', 'eq :l82 :l86', f'eq :l87 {C.PT}', f'eq :l88 {c0(1)}', 'eq :l89 1', f'troop_slot_eq {c0(1)} 2 0'])      # 10 해임: 부대 하나
t(['assign :l91 players_kingdom', 'assign players_kingdom fac_kingdom_1', 'assign player_has_homage 1', 'call_script omcs_validate', *lord(0, ':l92'), *party(0, ':l93'), 'party_get_template_id :l94 :l93', f'store_faction_of_troop :l97 {c0(0)}', f'store_faction_of_party :l98 {SH}', 'assign players_kingdom :l91', 'assign player_has_homage 0', 'call_script omcs_fac_sync 0 :l93', 'call_script omcs_fac_sync 1 :l85'], ['eq :l92 0', f'eq :l94 {C.PT}', 'eq :l97 :l98'])      # 11 왕국을 잃으면 자동 복귀
t(['call_script omcs_validate', 'assign :l84 reg0', 'call_script omcs_mode', 'assign :l99 reg0'], ['eq :l84 0', 'eq :l99 0'])      # 12 무결성
N = load_names(sys.argv[1]); Q = []


def q(s):
    if s not in Q:
        Q.append(s)
    return f'qstr_omcsq_{Q.index(s)}'


def rec(**kv):
    return ['dict_create :l120', f'dict_load_file_json :l120 {q("omcsprobe10")} 2', *[f'dict_set_int :l120 {q(k)} {v}' for k, v in kv.items()], f'dict_save_json :l120 {q("omcsprobe10")}', 'dict_free :l120']


say = lambda s: f'display_message {q("OMCS판정 " + s)}'  # noqa: E731
auto = ['assign :l100 0', 'assign :l101 0', *[x for i, (s, c) in enumerate(T) for x in (*s, 'try_begin', *c, 'val_add :l100 1', ELSE, f'val_add :l101 {1 << i}', 'end_try')],
        *rec(passed=':l100', failbits=':l101', total=str(len(T)), target=':l50', chk=':l60', list=':l68', n0=':l74', n1=':l75', ideal=':l82', val0=':l84', mode=':l99', s72=':l72', s73=':l73'), say('끝')]
appoint = [f'troop_get_slot :l50 {S3} 1100', 'party_set_slot :l50 7 -1', *[x for i in range(3) for x in (f'call_script omcs_order_stop {i}', *([f'call_script omcs_ld_appoint {i}'] if i < 2 else []))], 'call_script omcs_ld_give 0 :l50', *[f'troop_set_slot {S3} {k} 0' for k in range(1110, 1160)], *[f'troop_set_slot {c0(i)} 11 3000' for i in range(2)], 'party_add_members :l50 trp_dragon_knight 1500', *[x for i in range(2) for x in (*party(i, ':l51'), 'party_add_members :l51 trp_dragon_knight 60')], say('영주 2명')]
war = ['assign :l9 0', *near(FOE, ':l8'), 'try_begin', 'eq :l8 -1', *near(['store_faction_of_party :l5 :l4', f'!eq :l5 {C.PSF}'], ':l8'), 'store_faction_of_party :l9 :l8', f'call_script diplomacy_start_war_between_kingdoms {C.PSF} :l9 0', 'end_try', f'troop_set_slot {S3} 1101 :l8', *rec(foe=':l8', war=':l9'), say('전쟁')]
cap = [*near(FOE, ':l8'), 'try_begin', 'gt :l8 0', *party(1, ':l9'), 'gt :l9 0', 'party_is_active :l9', f'party_remove_members :l9 {c0(1)} 1', 'party_clear :l9', 'remove_party :l9', f'party_add_prisoners :l8 {c0(1)} 1', f'troop_set_slot {c0(1)} 8 :l8', f'troop_set_slot {c0(1)} 10 -1', 'call_script omcs_validate', say('포로'), 'end_try']
esc = [f'troop_get_slot :l8 {c0(1)} 8', 'try_begin', 'gt :l8 0', f'party_remove_prisoners :l8 {c0(1)} 1', f'troop_set_slot {c0(1)} 8 -1', say('탈출'), 'end_try']
lost = ['assign players_kingdom fac_kingdom_1', 'assign player_has_homage 1', say('왕국 상실')]
fix = ['call_script omcs_validate', 'assign :l22 reg0', 'store_current_hours :l7', 'assign :l23 0', 'assign :l24 0', 'assign :l25 0', 'try_for_parties :l1', 'party_is_active :l1', 'party_slot_eq :l1 0 13', 'val_add :l23 1', 'party_get_slot :l2 :l1 4', 'try_begin', 'gt :l2 0', 'val_add :l24 1', 'end_try', 'party_get_battle_opponent :l3 :l1', 'try_begin', 'gt :l3 0', 'val_add :l25 1', 'end_try', 'end_try']
NM = ('hours', 'fight', 'noparty', 'cap', 'relink', 'far', 'maxn', 'maxg', 'aimask', 'siege', 'jump', 'jfight')
stat = [*fix, 'call_script omcs_mode', 'assign :l27 reg0', f'faction_get_slot :l28 {C.PSF} 21', f'troop_get_slot :l50 {S3} 1100', 'party_get_slot :l51 :l50 7', *rec(h=':l7', val=':l22', lords=':l23', moving=':l24', fighting=':l25', fowner=':l51', budget='omcs_budget', mode=':l27', pst=':l28', homage='player_has_homage', kingdom='players_kingdom'),
        *[x for i in range(2) for x in (*party(i, ':l10'), *[f'assign :l{k} -9' for k in range(11, 20)], *lord(i, ':l11'), f'troop_get_slot :l12 {S1} {cb(i)}', f'troop_get_slot :l13 {c0(i)} 8', f'troop_get_slot :l14 {c0(i)} 11', f'troop_get_slot :l15 {S2} {ab(i) + C.A_CMD}', f'troop_get_slot :l20 {c0(i)} 10', f'troop_get_slot :l21 {c0(i)} 2', f'store_faction_of_troop :l26 {c0(i)}',
                                        'try_begin', 'gt :l10 0', 'party_is_active :l10', 'party_get_slot :l16 :l10 4', 'party_get_slot :l17 :l10 5', 'party_get_num_companions :l18 :l10', 'party_get_template_id :l19 :l10', 'end_try', *rec(**{f'{k}{i}': f':l{v}' for k, v in (('p', 10), ('lord', 11), ('st', 12), ('pris', 13), ('gold', 14), ('cmd', 15), ('ai', 16), ('obj', 17), ('n', 18), ('pt', 19), ('t10', 20), ('t2', 21), ('fac', 26))}),
                                        *[y for k, nm in enumerate(NM) for y in (f'troop_get_slot :l{30 + k} {S3} {1110 + 20 * i + k}',)], *rec(**{f'{nm}{i}': f':l{30 + k}' for k, nm in enumerate(NM)}))], say('기록')]


# 매시간 기록: 전투·부대 없음·포로·새 부대·거리·인원·재산·원본 AI 상태(비트)·공성
def inc(k, i):
    return [f'troop_get_slot :l159 {S3} {1110 + 20 * i + k}', 'val_add :l159 1', f'troop_set_slot {S3} {1110 + 20 * i + k} :l159']


def mx(k, i, r):
    return [f'troop_get_slot :l159 {S3} {1110 + 20 * i + k}', f'val_max :l159 {r}', f'troop_set_slot {S3} {1110 + 20 * i + k} :l159']


ADD = [x for i in range(2) for x in (*lord(i, ':l150'), 'try_begin', 'eq :l150 1', *inc(0, i), f'troop_get_slot :l151 {c0(i)} 8', 'try_begin', 'gt :l151 0', *inc(3, i), 'end_try', *party(i, ':l152'), f'troop_get_slot :l153 {S3} {1110 + 20 * i + 15}', 'try_begin', '!eq :l152 :l153', *inc(4, i), f'troop_set_slot {S3} {1110 + 20 * i + 15} :l152', 'end_try', f'troop_get_slot :l154 {c0(i)} 11', *mx(7, i, ':l154'),
        'try_begin', 'gt :l152 0', 'party_is_active :l152', 'party_get_battle_opponent :l155 :l152', 'try_begin', 'gt :l155 0', *inc(1, i), 'end_try', f'store_distance_to_party_from_party :l156 :l152 {SH}', *mx(5, i, ':l156'), 'party_get_num_companions :l157 :l152', *mx(6, i, ':l157'), f'troop_get_slot :l162 {S3} {1110 + 20 * i + 16}', f'troop_set_slot {S3} {1110 + 20 * i + 16} :l157', f'store_sub :l163 :l157 :l162', f'troop_get_slot :l164 {S3} {1110 + 20 * i + 10}', 'try_begin', 'gt :l163 :l164', 'gt :l162 0', f'troop_set_slot {S3} {1110 + 20 * i + 10} :l163', f'troop_get_slot :l165 {S3} {1110 + 20 * i + 17}', f'troop_set_slot {S3} {1110 + 20 * i + 11} :l165', 'end_try', 'try_begin', 'gt :l155 0', 'assign :l166 1', ELSE, 'assign :l166 0', 'end_try', f'troop_set_slot {S3} {1110 + 20 * i + 17} :l166', 'party_get_slot :l158 :l152 4', 'try_begin', 'eq :l158 1', *inc(9, i), 'end_try', 'try_begin', 'is_between :l158 0 20', 'assign :l160 1', 'try_for_range :l161 0 :l158', 'val_mul :l160 2', 'end_try', f'troop_get_slot :l159 {S3} {1110 + 20 * i + 8}', 'val_or :l159 :l160', f'troop_set_slot {S3} {1110 + 20 * i + 8} :l159', 'end_try', ELSE, *inc(2, i), 'end_try', 'end_try')]
OPTS = [('auto', '1. 자동', auto), ('ap', '2. 영주 2명', [*appoint, *war]), ('cap', '3. 포로', cap), ('esc', '4. 탈출', esc), ('stat', '5. 기록', stat), ('lost', '6. 왕국 상실', lost)]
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
