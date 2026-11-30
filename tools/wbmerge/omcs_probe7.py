"""OMCS P29 게임 내 판정(17단계 출력에 임시 메뉴, 정식 빌드에 넣지 않음). 사용: py -I -X utf8 omcs_probe7.py <17단계 출력> <새 폴더>
야영 메뉴에 'OMCS 판정'. 세이브 p23(지휘관 4명). 결과는 omcsprobe7.json."""
import os
import shutil
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from wbfmt import load_names, read_lines, write_lines, block_tokens  # noqa: E402
from port_items import split_tail, KINDS  # noqa: E402
from pf_settings import txt  # noqa: E402
from pf_hooks import assemble  # noqa: E402
import omcs_core as C  # noqa: E402
import oso_patch as O  # noqa: E402
import omcs_army as A  # noqa: E402
import omcs_ai as AI  # noqa: E402

ELSE, SH, S1, S2, S3, C0 = 'else_try_begin', C.SH, C.S1, C.S2, C.S3, C.C0
ab = lambda i: C.AB + C.AW * i  # noqa: E731
party = lambda i, r: [f'troop_get_slot {r} {S2} {ab(i)}']  # noqa: E731
T = []


def t(setup, conds):
    T.append((setup, conds))


st = lambda i: [*party(i, ':l60'), 'try_begin', '!party_is_active :l60', 'assign :l60 0', 'end_try', *[f'assign :l{k} -1' for k in (61, 62, 63)], 'try_begin', 'gt :l60 0', 'get_party_ai_behavior :l61 :l60', 'get_party_ai_object :l62 :l60', 'party_get_attached_to :l63 :l60', 'end_try', f'troop_get_slot :l64 {S2} {ab(i) + AI.A_GOAL}', f'troop_get_slot :l65 {S2} {ab(i) + C.A_STATE}', f'troop_get_slot :l66 {S2} {ab(i) + AI.A_OBJ}', f'troop_get_slot :l69 {S2} {ab(i) + C.A_CMD}']  # noqa: E731
# 시험용 적은 멈춰 있고 플레이어를 무시한다
foe = lambda n, at, d, slot: [f'set_spawn_radius {d}', f'spawn_around_party {at} pt_looters', 'assign :l10 reg0', f'party_add_members :l10 trp_looter {n}', 'party_set_ai_behavior :l10 0', 'party_set_ai_initiative :l10 0', 'party_ignore_player :l10 200', f'troop_set_slot {S3} {slot} :l10']  # noqa: E731
pre = ['assign omcs_budget 5000000', 'assign omcs_remote 0', 'assign oso_lv_warhq 5', 'assign oso_suspended 0', *[x for i in range(3) for x in (f'call_script omcs_draft_new {i} {i}', f'call_script omcs_army_create {i}')]]
step = lambda i: ['call_script omcs_ai_scan', f'troop_get_slot :l70 {S3} {AI.T_N}', *party(i, ':l71'), f'call_script omcs_ai_step {i} :l71', *st(i)]  # noqa: E731
t([*pre, *st(0), f'troop_get_slot :l67 {S2} {ab(0) + AI.A_STANCE}', f'troop_get_slot :l68 {S2} {ab(0) + AI.A_LOSS}'], ['eq :l67 2', 'eq :l68 1', f'eq :l63 {SH}'])      # 1 생성: 균형형, 손실 보통
t(['call_script omcs_ai_scan', f'troop_get_slot :l75 {S3} {AI.T_N}'], ['ge :l75 0', f'!gt :l75 {AI.T_MAX}'])      # 2 적 표
t([*foe(8, SH, 4, 1100), *step(2)], ['gt :l70 0', f'eq :l64 {AI.G_FIGHT}', 'eq :l61 4', 'eq :l62 :l66', '!ge :l63 0'])      # 3 출전
t([f'troop_get_slot :l72 {S3} 1100', 'assign :l73 -1', 'try_for_range :l74 0 :l70', f'store_add :l76 {AI.T_P} :l74', f'troop_get_slot :l77 {S3} :l76', 'eq :l77 :l72', f'store_add :l76 {AI.T_C} :l74', f'troop_get_slot :l73 {S3} :l76', 'end_try'], ['eq :l73 4'])      # 4 요새 갈래
t(['call_script omcs_order_set 1 3 p_castle_1 5', 'assign :l78 reg0', 'call_script omcs_ai_tick', *st(1)], ['eq :l78 0', 'eq :l61 3', 'eq :l64 0'])      # 5 직접 명령 우선
t(['call_script omcs_order_stop 1', 'call_script omcs_ai_off 2', *st(2)], ['eq :l64 0', 'eq :l61 0'])      # 6 끄기
t([*(x.replace('trp_looter 1500', 'trp_dragon_knight 1500') for x in foe(1500, SH, 2, 1101)), *party(2, ':l71'), 'call_script omcs_ai_power 2 :l71', 'assign :l110 reg0', f'troop_get_slot :l112 {S3} 1101', 'call_script oso_op_power :l112', 'assign :l111 reg0', f'troop_set_slot {S2} {ab(2) + AI.A_STANCE} 2', *step(2), 'assign :l79 :l64', 'assign :l80 :l65', f'troop_get_slot :l81 {S3} 1101', 'store_distance_to_party_from_party :l82 :l60 :l81', 'assign :l83 :l63'], [f'eq :l79 {AI.G_FLEE}', 'eq :l80 10'])      # 7 밖에 있던 군대의 후퇴
t([f'troop_get_slot :l72 {S3} 1101', 'remove_party :l72', f'troop_get_slot :l72 {S3} 1100', 'remove_party :l72', 'call_script omcs_validate', 'assign :l84 reg0'], ['eq :l84 0'])      # 8 무결성
N = load_names(sys.argv[1]); Q = []


def q(s):
    if s not in Q:
        Q.append(s)
    return f'qstr_omcsq_{Q.index(s)}'


def rec(**kv):
    return ['dict_create :l120', f'dict_load_file_json :l120 {q("omcsprobe7")} 2', *[f'dict_set_int :l120 {q(k)} {v}' for k, v in kv.items()], f'dict_save_json :l120 {q("omcsprobe7")}', 'dict_free :l120']


say = lambda s: f'display_message {q("OMCS판정 " + s)}'  # noqa: E731
auto = ['assign :l100 0', 'assign :l101 0', *[x for i, (s, c) in enumerate(T) for x in (*s, 'try_begin', *c, 'val_add :l100 1', ELSE, f'val_add :l101 {1 << i}', 'end_try')],
        *rec(passed=':l100', failbits=':l101', total=str(len(T)), table=':l75', cat=':l73', t7goal=':l79', t7state=':l80', t7dist=':l82', t7att=':l83', t7mine=':l110', t7foe=':l111', t8val=':l84'), say('끝')]
weak = [*foe(30, SH, 8, 1100), 'call_script omcs_order_set 1 3 p_castle_1 5', say('약한 적')]
strong = [*party(2, ':l1'), 'set_spawn_radius 3', 'spawn_around_party :l1 pt_looters', 'assign :l0 reg0', 'party_add_members :l0 trp_dragon_knight 1500', 'party_ignore_player :l0 200', 'party_set_ai_behavior :l0 4', 'party_set_ai_object :l0 :l1', f'troop_set_slot {S3} 1101 :l0', say('강한 적')]
aggr = [*[f'troop_set_slot {S2} {ab(i) + AI.A_STANCE} 1' for i in range(60)], say('모두 공격적')]
many = ['assign oso_lv_warhq 5', 'assign oso_lv_storage 3', 'try_for_range :l0 0 56', 'assign omcs_budget 900000000', 'assign omcs_remote 0', 'assign omcs_rc_rank 0', 'call_script omcs_rc_open', f'troop_set_slot {S3} {A.D_WITH} 1', f'troop_set_slot {S3} {A.D_SRC} 2', 'call_script omcs_recruit_all', 'end_try',
        'call_script omcs_summary', f'troop_get_slot :l1 {S3} {C.SUM + 1}', *rec(armies=':l1'), say('많은 군대')]
stat = [*[x for i in range(3) for x in (*st(i), 'assign :l80 -1', 'assign :l81 -1', 'try_begin', 'gt :l60 0', 'party_is_active :l60', f'store_distance_to_party_from_party :l80 :l60 {SH}', 'party_get_num_companions :l81 :l60', 'end_try',
                                        *rec(**{f'{k}{i}': f':l{v}' for k, v in (('beh', 61), ('obj', 62), ('att', 63), ('goal', 64), ('state', 65), ('aim', 66), ('cmd', 69), ('sh', 80), ('n', 81))}))],
        'assign :l82 0', 'assign :l83 0', f'try_for_range :l84 0 {C.N_CMD}', *A.army_of(':l84', ':l85'), *C.fget(':l86', S2, ':l85', AI.A_GOAL), 'try_begin', 'eq :l86 1', 'val_add :l82 1', ELSE, 'gt :l86 1', 'val_add :l83 1', 'end_try', 'end_try',
        *[x for i in range(3) for x in (f'troop_get_slot :l130 {S2} {ab(i) + AI.A_OBJ}', *[f'assign :l{k} -9' for k in range(131, 138)], 'try_begin', 'gt :l130 0', 'party_is_active :l130', 'party_get_template_id :l131 :l130', 'store_faction_of_party :l132 :l130', 'call_script omcs_mode', 'assign :l133 reg1', 'store_relation :l134 :l133 :l132', 'call_script omcs_party_key :l130', 'assign :l135 reg0', f'troop_get_slot :l136 {S2} {ab(i) + AI.A_GKEY}', 'party_stack_get_troop_id :l137 :l130 0', 'end_try',
                                        *rec(**{f'x{i}_{k}': f':l{v}' for k, v in (('obj', 130), ('pt', 131), ('fac', 132), ('mine', 133), ('rel', 134), ('key', 135), ('gkey', 136), ('trp', 137))}))],
        'assign :l140 0', *[x for k in range(3) for x in (f'troop_get_slot :l14{k + 1} {O.STORE} {O.OP_BASE + O.OP_W * k + O.F_PARTY}', 'assign :l145 -9', 'try_begin', f'gt :l14{k + 1} 0', f'party_is_active :l14{k + 1}', f'store_faction_of_party :l145 :l14{k + 1}', 'end_try', *rec(**{f'pat{k}': f':l14{k + 1}', f'pat{k}_fac': ':l145'}))],
        f'troop_get_slot :l0 {S3} 1100', 'assign :l1 0', 'try_begin', 'gt :l0 0', 'party_is_active :l0', 'assign :l1 1', 'end_try', f'troop_get_slot :l88 {S3} {AI.T_N}', 'store_current_hours :l89', 'call_script omcs_validate', 'assign :l87 reg0', 'call_script omcs_summary', f'troop_get_slot :l90 {S3} {C.SUM + 1}',
        *rec(prey=':l1', val=':l87', fight=':l82', back=':l83', table=':l88', hour=':l89', armies=':l90'), say('기록')]
kill = [*[x for k in (1100, 1101) for x in (f'troop_get_slot :l0 {S3} {k}', 'try_begin', 'gt :l0 0', 'party_is_active :l0', 'remove_party :l0', 'end_try')], say('치움')]
OPTS = [('auto', '1. 자동', auto), ('weak', '2. 요새 근처 약한 적', weak), ('strong', '3. 셋째 군대에 강한 적', strong), ('aggr', '4. 모두 공격적', aggr), ('many', '5. 군대 60개', many), ('stat', '6. 상태 기록', stat), ('kill', '7. 적 치우기', kill)]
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
