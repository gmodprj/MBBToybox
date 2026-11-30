"""OMCS P33 게임 내 판정(17단계 출력에 임시 메뉴, 정식 빌드에 넣지 않음). 사용: py -I -X utf8 omcs_probe12.py <17단계 출력> <새 폴더>
야영 메뉴에 'OMCS 판정'. 세이브 p23(지휘관 4명). 결과는 omcsprobe12.json."""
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
import omcs_growth as GW  # noqa: E402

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
call = lambda n, *x: f'call_script omcs_{n} ' + ' '.join(map(str, x))  # noqa: E731
c_ = lambda i, k, r: [f'troop_get_slot {r} {S1} {cb(i) + k}']  # noqa: E731
cs = lambda i, k, v: [f'troop_set_slot {S1} {cb(i) + k} {v}']  # noqa: E731
c0 = lambda i: f'trp_omcs_cmd_{i + 1:02d}'  # noqa: E731
ready = lambda i, s_: [x for (k, (_, _, v, _)) in zip((None, 11, 10, 8, 12), GW.CONDS) if k for x in cs(i, k, v[s_])] + ['store_current_day :l1', f'val_sub :l1 {GW.CONDS[0][2][s_]}', *cs(i, 13, ':l1')]  # noqa: E731
t([*pre, *cs(0, 8, 60), *[call('loyal', 0, k) for k in (0, 1, 4, 5, 7)], *c_(0, 8, ':l60'), *c_(0, GW.C_SUM + 0, ':l61'), *c_(0, GW.C_SUM + 7, ':l62')], ['eq :l60 65', 'eq :l61 2', 'eq :l62 -15'])      # 1 충성도
t([*cs(0, 10, 0), *cs(0, GW.C_UPS, 0), 'store_skill_level :l63 %d :l64' if 0 else 'assign :l63 0', call('exp', 0, 1000), *c_(0, 10, ':l64'), *c_(0, GW.C_UPS, ':l65')], ['eq :l64 1000', 'eq :l65 2'])      # 2 경험과 능력
t([*ready(0, 0), *c_(0, 2, ':l66'), call('rk_check', 0, 0), 'assign :l67 reg0', 'assign :l68 reg1', 'assign :l69 omcs_budget', call('rk_up', 0, 0), *c_(0, 2, ':l70'), 'store_sub :l71 :l69 omcs_budget'], ['eq :l66 0', 'eq :l67 0', 'eq :l70 1', 'eq :l71 :l68', 'gt :l68 0'])      # 3 승급
t([*cs(0, 11, 0), call('rk_check', 0, 0), 'assign :l72 reg0'], ['eq :l72 7'])      # 4 조건 모자람
t([f'troop_get_slot :l73 {S2} {ab(0)}', 'party_add_members :l73 trp_dragon_knight 300', f'party_get_num_companions :l74 {SH}', call('dn_check', 0), 'assign :l75 reg0', 'assign :l76 reg1', 'assign :l77 reg2', call('rk_down', 0), 'assign :l78 reg1', 'party_get_num_companions :l79 :l73', f'party_get_num_companions :l80 {SH}', 'val_sub :l80 :l74', 'store_add :l81 :l76 1', *c_(0, 2, ':l82')], ['eq :l75 0', 'gt :l77 0', 'eq :l78 :l77', 'eq :l79 :l81', 'eq :l80 :l77', 'eq :l82 0'])      # 5 강등과 병력 반환
t([*ready(1, 1), *cs(1, 2, 1), *cs(1, GW.C_AUTO, 2), call('gw_daily'), *c_(1, 2, ':l83')], ['eq :l83 2'])      # 6 자동 승급
t(['store_current_day :l1', 'val_sub :l1 31', *cs(2, GW.C_ACT, ':l1'), *cs(2, 8, 50), call('gw_daily'), *c_(2, 8, ':l84'), call('gw_daily'), *c_(2, 8, ':l85')], ['eq :l84 49', 'eq :l85 49'])      # 7 방치
t([*cs(0, 10, 0), *cs(0, 11, 0), f'troop_set_slot {S2} {ab(0) + GW.A_OPEN} 1', f'troop_set_slot {S2} {ab(0) + GW.A_DEST} 5000', call('bt_settle', 0, 1), call('bt_settle', 0, 1), *c_(0, 10, ':l86'), *c_(0, 11, ':l87')], ['eq :l86 50', 'eq :l87 1'])      # 8 정산 한 번
t([*cs(1, 8, 50), 'assign oso_lv_quarters 2', *cs(1, 15, 0), call('settle'), *c_(1, 8, ':l88'), 'assign oso_lv_quarters 0'], ['eq :l88 53'])      # 9 주급과 숙소
t([*cs(2, 8, 50), call('disband', 2), *c_(2, 8, ':l89')], ['eq :l89 45'])      # 10 해산
t(['call_script omcs_validate', 'assign :l84 reg0'], ['eq :l84 0'])      # 11 무결성
N = load_names(sys.argv[1]); Q = []


def q(s):
    if s not in Q:
        Q.append(s)
    return f'qstr_omcsq_{Q.index(s)}'


def rec(**kv):
    return ['dict_create :l120', f'dict_load_file_json :l120 {q("omcsprobe12")} 2', *[f'dict_set_int :l120 {q(k)} {v}' for k, v in kv.items()], f'dict_save_json :l120 {q("omcsprobe12")}', 'dict_free :l120']


say = lambda s: f'display_message {q("OMCS판정 " + s)}'  # noqa: E731
auto = ['assign :l100 0', 'assign :l101 0', *[x for i, (s, c) in enumerate(T) for x in (*s, 'try_begin', *c, 'val_add :l100 1', ELSE, f'val_add :l101 {1 << i}', 'end_try')],
        *rec(passed=':l100', failbits=':l101', total=str(len(T)), loyal=':l60', cost=':l68', cap=':l76', over=':l77', home=':l80', wk=':l88', val0=':l84'), say('끝')]
FOES = ['store_faction_of_party :l5 :l4', f'store_relation :l6 :l5 {C.PSF}', '!ge :l6 0']
# 군대 0 옆에 약탈자, 군대 1 옆에 강한 적
wipe = [f'troop_set_slot {S1} {cb(i) + k} 0' for i in range(3) for k in (10, 11, 12, GW.C_UPS)]
spawn = lambda i, troop, n, slot: [f'troop_get_slot :l52 {S2} {ab(i)}', call('order_stop', i), call('release', ':l52'), f'party_relocate_near_party :l52 {SH} 4', 'set_spawn_radius 1', 'spawn_around_party :l52 pt_looters', 'assign :l53 reg0', 'party_clear :l53', f'party_add_members :l53 {troop} {n}', 'party_set_faction :l53 fac_outlaws', 'party_set_ai_behavior :l53 4', 'party_set_ai_object :l53 :l52', f'troop_set_slot {S3} {slot} :l53', call('order_set', i, 5, ':l53', 0)]  # noqa: E731
win = [*wipe, *spawn(0, 'trp_looter', 60, 1100), say('이길 전투')]
lose = [*wipe, *spawn(3, 'trp_mercenary_swordsman', 260, 1101), f'troop_get_slot :l52 {S2} {ab(3)}', 'party_relocate_near_party :l52 p_main_party 2', 'party_relocate_near_party :l53 :l52 0', say('도울 전투')]
mine = [*wipe, 'assign omcs_remote 1', f'troop_get_slot :l52 {S2} {ab(3)}', call('order_stop', 3), call('release', ':l52'), 'party_relocate_near_party :l52 p_main_party 1', call('order_set', 3, 1, 0, 0), 'set_spawn_radius 1', 'spawn_around_party p_main_party pt_looters', 'assign :l53 reg0', 'party_clear :l53', 'party_add_members :l53 trp_looter 80', 'party_set_faction :l53 fac_outlaws', 'party_set_ai_behavior :l53 4', 'party_set_ai_object :l53 p_main_party', *wipe, say('함께 싸울 전투')]
stat = ['call_script omcs_validate', 'assign :l22 reg0', 'store_current_hours :l7', *rec(h=':l7', val=':l22', on='omcs_bt_on', pbo='omcs_pb_open', pbe='omcs_pb_enemy'), *[x for i in range(4) for x in (*[y for nm, k in (('st', 0), ('rank', 2), ('loyal', 8), ('exp', 10), ('win', 11), ('siege', 12), ('act', GW.C_ACT), ('ups', GW.C_UPS), ('sw', GW.C_SUM), ('sf', GW.C_SUM + 9)) for y in (*c_(i, k, ':l31'), *rec(**{f'{nm}{i}': ':l31'}))], f'troop_get_slot :l10 {S2} {ab(i)}', f'troop_get_slot :l11 {S2} {ab(i) + GW.A_OPEN}', f'troop_get_slot :l12 {S2} {ab(i) + GW.A_DEST}', 'assign :l13 -9', 'assign :l14 -9', 'assign :l15 -9', 'assign :l16 -9', 'try_begin', 'gt :l10 0', 'party_is_active :l10', 'party_get_num_companions :l13 :l10', 'party_get_battle_opponent :l14 :l10', 'party_get_attached_to :l15 :l10', f'party_get_slot :l16 :l10 {GW.JOIN_SLOT}', 'end_try', *rec(**{f'open{i}': ':l11', f'dest{i}': ':l12', f'n{i}': ':l13', f'opp{i}': ':l14', f'att{i}': ':l15', f'join{i}': ':l16'}))], say('기록')]
prep = [*[x for i in range(3) for x in ready(i, 0)], *[x for i in range(3) for x in cs(i, 2, 0)], 'assign omcs_budget 5000000', say('승급 준비')]
ADD = []
# 정산마다 기록(store_3 1200~): 지휘관 x 10 + 결과, 무찌른 전투력, 시각, 플레이어 전투가 열려 있나. 열린 기록만
LOGB = ['store_script_param :l100 1', 'store_script_param :l101 2', f'store_mul :l102 :l100 {C.AW}', f'val_add :l102 {C.AB + GW.A_OPEN}', f'troop_get_slot :l103 {S2} :l102', 'val_sub :l102 1', f'troop_get_slot :l104 {S2} :l102', 'try_begin', 'eq :l103 1', f'troop_get_slot :l105 {S3} 3200', 'store_mul :l106 :l105 4', 'val_add :l106 3201', 'store_mul :l107 :l100 10', 'val_add :l107 :l101', f'troop_set_slot {S3} :l106 :l107', 'val_add :l106 1', f'troop_set_slot {S3} :l106 :l104', 'val_add :l106 1', 'store_current_hours :l108', f'troop_set_slot {S3} :l106 :l108', 'val_add :l106 1', f'troop_set_slot {S3} :l106 omcs_pb_enemy', 'val_add :l105 1', 'val_min :l105 12', f'troop_set_slot {S3} 3200 :l105', 'end_try']
stat += [f'troop_get_slot :l10 {S3} 3200', *rec(log_n=':l10'), *[x for k in range(8) for x in (*[f'troop_get_slot :l{11 + j} {S3} {3201 + 4 * k + j}' for j in range(4)], *rec(**{f'log{k}{q}': f':l{11 + j}' for j, q in enumerate(('who', 'dest', 'hour', 'pbe'))}))]]
wipe += [f'troop_set_slot {S3} 3200 0']
OPTS = [('auto', '1. 자동', auto), ('win', '2. 이길 전투', win), ('lose', '3. 질 전투', lose), ('mine', '4. 함께 싸울 전투', mine), ('stat', '5. 기록', stat), ('prep', '6. 승급 준비', prep)]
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
    L[i] = ' ' + ' '.join(block_tokens(assemble(ADD, amod, 'tick') + ops)) + ' '
    i = next(k for k, x in enumerate(L) if x.split() == ['omcs_bt_settle', '-1']) + 1; ops, _ = parse_block(L[i].split(), 0); L[i] = ' ' + ' '.join(block_tokens(assemble(LOGB, amod, 'settle') + ops)) + ' '; return L


def strings(L):
    L[0] = L[0].replace(L[0].strip(), str(int(L[0]) + len(Q))); return L + [f'qstr_omcsq_{i} {txt(s)}' for i, s in enumerate(Q)]


edit('scripts.txt', scripts); edit('menus.txt', menus); edit('quick_strings.txt', strings)
print('자동 판정', len(T), '선택지', len(OPTS))
