"""OMCS P31 게임 내 판정(17단계 출력에 임시 메뉴, 정식 빌드에 넣지 않음). 사용: py -I -X utf8 omcs_probe11.py <17단계 출력> <새 폴더>
야영 메뉴에 'OMCS 판정'. 세이브 p23(지휘관 4명). 결과는 omcsprobe11.json."""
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
import omcs_group as GR  # noqa: E402

ELSE, SH, S1, S2, S3, C0 = 'else_try_begin', C.SH, C.S1, C.S2, C.S3, C.C0
ab = lambda i: C.AB + C.AW * i  # noqa: E731
party = lambda i, r: [f'troop_get_slot {r} {S2} {ab(i)}']  # noqa: E731
T = []


def garrison_(reg, n, troop):
    return [f'party_get_num_companion_stacks :l40 {reg}', 'try_for_range_backwards :l41 0 :l40', f'party_stack_get_troop_id :l42 {reg} :l41', '!troop_is_hero :l42', f'party_stack_get_size :l43 {reg} :l41', f'party_remove_members {reg} :l42 :l43', 'end_try', f'party_add_members {reg} {troop} {n}']


def t(setup, conds):
    T.append((setup, conds))


pre = ['assign omcs_budget 5000000', 'assign omcs_remote 0', 'assign oso_lv_warhq 5', 'assign oso_suspended 0', *[x for i in range(4) for x in (f'call_script omcs_draft_new {i} {min(i, 2)}', f'call_script omcs_army_create {i}', f'troop_set_slot {S2} {ab(i) + 20} 0')]]
cb = lambda i: C.CB + C.CW * i  # noqa: E731
gb = lambda g, k: C.GB + C.GW * g + k  # noqa: E731
a_ = lambda i, k, r: [f'troop_get_slot {r} {S2} {ab(i) + k}']  # noqa: E731
cmds = lambda r, n=3: [x for i in range(n) for x in a_(i, C.A_CMD, f':l{r + i}')]  # noqa: E731
near = lambda cond, dst: ['assign :l2 -1', 'assign :l3 1000000', 'try_for_range :l4 p_town_1 p_village_1', *cond, f'store_distance_to_party_from_party :l7 :l4 {SH}', '!ge :l7 :l3', 'assign :l3 :l7', 'assign :l2 :l4', 'end_try', f'assign {dst} :l2']  # noqa: E731
OWN = ['store_faction_of_party :l5 :l4', f'eq :l5 {C.PSF}']
FOE = ['store_faction_of_party :l5 :l4', f'store_relation :l6 :l5 {C.PSF}', '!ge :l6 0', 'party_slot_eq :l4 54 -1']
T50 = f'troop_get_slot :l50 {S3} 1100'
call = lambda n, *a: f'call_script omcs_{n} ' + ' '.join(map(str, a))  # noqa: E731
get = lambda r, g, k: f'troop_get_slot {r} {S3} {gb(g, k)}'  # noqa: E731
# 우리 왕국의 도시·성이 없으면 요새에서 가장 가까운 곳을 우리 것으로
t([*pre, *near(OWN, ':l50'), 'try_begin', 'eq :l50 -1', *near([], ':l50'), f'call_script give_center_to_faction :l50 {C.PSF}', 'end_try', f'troop_set_slot {S3} 1100 :l50', 'party_set_slot :l50 7 trp_player', call('gr_make', 0), 'assign :l60 reg0', call('gr_add', 0, 1), 'assign :l61 reg0', call('gr_add', 0, 2), 'assign :l62 reg0', call('gr_add', 0, 3), 'assign :l63 reg0'], ['eq :l60 0', 'eq :l61 0', 'eq :l62 0', 'eq :l63 13'])      # 1 생성과 한도
t([call('gr_info', 0), 'assign :l64 reg0', 'assign :l65 reg1', 'assign :l66 reg2', 'troop_get_slot :l67 %s %d' % (S2, ab(0)), 'party_get_num_companions :l68 :l67', 'val_sub :l68 1'], ['eq :l64 3', 'gt :l65 :l66', 'eq :l66 :l68'])      # 2 병력 합계 구분
t([T50, call('gr_order', 0, 3, ':l50', 10), 'assign :l69 reg0', *cmds(70)], ['eq :l69 0', 'eq :l70 3', 'eq :l71 3', 'eq :l72 3'])      # 3 전달
t([T50, call('order_set', 1, 4, ':l50', 0), *a_(1, C.A_CMD, ':l73'), *a_(1, GR.A_GC, ':l74'), call('gr_tick'), *a_(1, C.A_CMD, ':l75')], ['eq :l73 4', 'eq :l74 0', 'eq :l75 4'])      # 4 개별 임무 우선
t([call('order_stop', 1), call('gr_tick'), *a_(1, C.A_CMD, ':l73'), *a_(1, GR.A_GC, ':l74')], ['eq :l73 3', 'eq :l74 1'])      # 5 복귀
t([call('gr_stop', 0), *cmds(70), get(':l73', 0, GR.G_CMD)], ['eq :l70 0', 'eq :l71 0', 'eq :l72 0', 'eq :l73 0'])      # 6 취소
t([T50, call('gr_rally', 0, ':l50'), 'assign :l76 reg0', call('gr_order', 0, 4, ':l50', 0), *cmds(70), get(':l77', 0, GR.G_STATE), call('gr_stop', 0)], ['eq :l76 0', 'eq :l77 1', 'eq :l70 2', 'eq :l71 2', 'eq :l72 2'])      # 7 집결
t([call('gr_del', 0), get(':l78', 0, C.G_LEADER), call('gr_info', 0), 'assign :l79 reg0'], ['eq :l78 2', 'eq :l79 2'])      # 8 지도자를 빼면 높은 계급
t([call('gr_off', 0), f'troop_set_slot {S1} {cb(3) + C.C_RANK} 4', call('gr_make', 3), 'assign :l80 reg0', *[x for i in range(3) for x in (call('gr_add', 0, i), f'assign :l{81 + i} reg0')], call('gr_info', 0), 'assign :l84 reg0'], ['eq :l80 0', 'eq :l81 0', 'eq :l82 0', 'eq :l83 0', 'eq :l84 4'])      # 9 총사령관
t([call('gr_bonus', 0), 'assign :l85 reg0', call('gr_bonus', 3), 'assign :l86 reg0'], ['gt :l85 100', 'eq :l85 :l86'])      # 10 효과
t([call('council'), 'assign :l87 reg0', 'assign :l88 reg1', f'troop_get_slot :l89 {S3} {GR.CP}', f'troop_get_slot :l90 {S3} {GR.CP + 1}', f'troop_get_slot :l91 {S3} {GR.CP + 3}'], ['gt :l88 0', 'eq :l91 3'])      # 11 회의
t([call('disband', 2), call('gr_tick'), call('gr_info', 0), 'assign :l92 reg0', 'call_script omcs_validate', 'assign :l84 reg0', call('gr_info', 0), 'assign :l93 reg0'], ['eq :l92 3', 'eq :l93 3', 'eq :l84 0'])      # 12 해산과 무결성
N = load_names(sys.argv[1]); Q = []


def q(s):
    if s not in Q:
        Q.append(s)
    return f'qstr_omcsq_{Q.index(s)}'


def rec(**kv):
    return ['dict_create :l120', f'dict_load_file_json :l120 {q("omcsprobe11")} 2', *[f'dict_set_int :l120 {q(k)} {v}' for k, v in kv.items()], f'dict_save_json :l120 {q("omcsprobe11")}', 'dict_free :l120']


say = lambda s: f'display_message {q("OMCS판정 " + s)}'  # noqa: E731
auto = ['assign :l100 0', 'assign :l101 0', *[x for i, (s, c) in enumerate(T) for x in (*s, 'try_begin', *c, 'val_add :l100 1', ELSE, f'val_add :l101 {1 << i}', 'end_try')],
        *rec(passed=':l100', failbits=':l101', total=str(len(T)), target=':l50', n=':l65', own=':l66', bonus=':l85', props=':l87', advisers=':l88', p0=':l89', p0t=':l90', val0=':l84'), say('끝')]
# 3개 군대(0·1·2)를 다시 만들고 제0 그룹을 새로
base = [T50, *[call('gr_off', g) for g in range(3)], *[x for i in range(4) for x in (call('order_stop', i), f'troop_set_slot {S2} {ab(i) + 20} 0')], call('draft_new', 2, 2), call('army_create', 2), f'troop_set_slot {S2} {ab(2) + 20} 0', call('gr_make', 3), call('gr_add', 0, 0), call('gr_add', 0, 1), call('gr_add', 0, 2), 'assign omcs_gr_sel 0']
scat = [x for i, (dx, p) in enumerate(((0, SH), (1, SH), (2, ':l50'))) for x in (f'troop_get_slot :l52 {S2} {ab(i)}', call('release', ':l52'), f'party_relocate_near_party :l52 {p} {4 + 6 * dx}')]
rallyo = [*base, *scat, call('gr_rally', 0, ':l50'), call('gr_order', 0, 4, ':l50', 0), 'assign :l9 reg0', *rec(order=':l9'), say('집결')]
siege = [*near(FOE, ':l8'), f'troop_set_slot {S3} 1101 :l8', 'assign omcs_c_sg_need 150', 'assign omcs_c_sg_assault 200', 'assign omcs_c_sg_hours 3', *garrison_(':l8', 40, 'trp_looter'), *[x for i in (0, 1, 3) for x in (f'troop_get_slot :l52 {S2} {ab(i)}', 'party_add_members :l52 trp_dragon_knight 60', call('release', ':l52'), f'party_relocate_near_party :l52 :l8 {2 + i}')], call('gr_rally', 0, -1), call('gr_order', 0, 6, ':l8', 0), 'assign :l9 reg0', *rec(order=':l9', foe=':l8'), say('공략')]
solo = [T50, call('order_set', 1, 2, ':l50', 0), say('개별')]
lost = [get(':l8', 0, C.G_LEADER), 'store_mul :l9 :l8 %d' % C.AW, f'val_add :l9 {C.AB}', f'troop_get_slot :l10 {S2} :l9', f'store_add :l11 {C.C0} :l8', 'party_clear :l10', 'remove_party :l10', 'troop_set_slot :l11 10 -1', say('지도자 상실')]
stat = ['call_script omcs_validate', 'assign :l22 reg0', 'store_current_hours :l7', f'troop_get_slot :l23 {S3} 1101', 'assign :l24 -9', 'try_begin', 'gt :l23 0', 'store_faction_of_party :l24 :l23', 'end_try', call('gr_info', 0), *rec(h=':l7', val=':l22', foe=':l23', foefac=':l24', members='reg0', men='reg1', lead_men='reg2', solo='reg3'), *[x for nm, k in (('on', 0), ('leader', C.G_LEADER), ('gcmd', GR.G_CMD), ('gtgt', GR.G_TGT), ('rally', GR.G_RALLY), ('state', GR.G_STATE), ('ser', GR.G_SER)) for x in (get(':l30', 0, k), *rec(**{nm: ':l30'}))],
        *[x for i in range(4) for x in (f'troop_get_slot :l10 {S2} {ab(i)}', *[y for nm, k in (('cmd', C.A_CMD), ('st', C.A_STATE), ('tgt', C.A_TARGET), ('gc', GR.A_GC), ('done', GR.A_DONE), ('got', GR.A_GOT), ('grp', C.A_GROUP)) for y in (f'troop_get_slot :l31 {S2} {ab(i) + k}', *rec(**{f'{nm}{i}': ':l31'}))], 'assign :l11 -9', 'assign :l12 -9', 'assign :l13 -9', 'try_begin', 'gt :l10 0', 'party_is_active :l10', 'party_get_num_companions :l11 :l10', f'store_distance_to_party_from_party :l12 :l10 {SH}', 'party_get_battle_opponent :l13 :l10', 'end_try', *rec(**{f'n{i}': ':l11', f'd{i}': ':l12', f'opp{i}': ':l13'}))], say('기록')]
ADD = []
OPTS = [('auto', '1. 자동', auto), ('rally', '2. 집결', rallyo), ('siege', '3. 그룹 공략', siege), ('solo', '4. 개별 임무', solo), ('stat', '5. 기록', stat), ('lost', '6. 지도자 상실', lost)]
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
