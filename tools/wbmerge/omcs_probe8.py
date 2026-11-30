"""OMCS P27 게임 내 판정(17단계 출력에 임시 메뉴, 정식 빌드에 넣지 않음). 사용: py -I -X utf8 omcs_probe8.py <17단계 출력> <새 폴더>
야영 메뉴에 'OMCS 판정'. 세이브 p23(지휘관 4명). 결과는 omcsprobe8.json."""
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
import omcs_gear as G  # noqa: E402

ELSE, SH, S1, S2, S3, C0 = 'else_try_begin', C.SH, C.S1, C.S2, C.S3, C.C0
ab = lambda i: C.AB + C.AW * i  # noqa: E731
party = lambda i, r: [f'troop_get_slot {r} {S2} {ab(i)}']  # noqa: E731
T = []


def t(setup, conds):
    T.append((setup, conds))


pre = ['assign omcs_budget 5000000', 'assign omcs_remote 0', 'assign oso_lv_warhq 5', 'assign oso_suspended 0', 'assign oso_lv_storage 3', 'assign omcs_gr_src 0', f'troop_clear_inventory {O.STORE}']
at = lambda k, r=':l60', m=':l61': [f'troop_get_inventory_slot {r} {C0} {k}', f'assign {m} -1', 'try_begin', f'gt {r} 0', f'troop_get_inventory_slot_modifier {m} {C0} {k}', 'end_try']  # noqa: E731
pick = lambda k: [f'troop_get_slot omcs_gr_pick {G.KTRP} {G.LIST + k}']  # noqa: E731
t([*pre, 'call_script omcs_gear_check 0', 'assign :l70 reg0', 'assign :l71 reg1', *at(5)], ['eq :l70 0', 'gt :l71 0', 'gt :l60 0'])      # 1 모집한 장비, 사용 가능
t(['call_script omcs_gear_sel 0 5', 'call_script omcs_gear_list 0', 'assign :l72 reg0', *pick(0), 'store_item_value :l73 omcs_gr_pick'], ['gt :l72 20', 'gt omcs_gr_pick 0', '!gt :l73 :l71'])      # 2 갑옷 후보(값 상한)
t(['call_script omcs_gear_next', 'call_script omcs_gear_price omcs_gr_pick omcs_gr_mod', 'assign :l74 reg0'], ['gt omcs_gr_mod 0', 'gt :l74 :l73'])      # 3 접두사와 값
t(['assign :l75 omcs_gr_pick', 'assign :l76 omcs_gr_mod', 'call_script omcs_gear_free', 'assign :l77 reg0', 'assign :l78 omcs_budget', 'call_script omcs_gear_do 0', 'assign :l79 reg0', *at(5), 'call_script omcs_gear_free', 'assign :l80 reg0', 'val_sub :l77 :l80', 'val_sub :l78 omcs_budget'],
  ['eq :l79 1', 'eq :l60 :l75', 'eq :l61 :l76', 'eq :l77 1', 'eq :l78 :l74'])      # 4 구입: 장비·접두사·창고·예산
t(['call_script omcs_gear_sel 0 3', 'assign omcs_gr_kind 5', 'assign omcs_gr_page 0', 'call_script omcs_gear_list 0', *pick(0), 'assign :l82 omcs_gr_pick', f'call_script omcs_gear_put {C0} 3 :l82 0', f'troop_inventory_slot_get_item_amount :l83 {C0} 3', f'troop_inventory_slot_get_item_max_amount :l84 {C0} 3'], ['gt :l84 1', 'eq :l83 :l84'])      # 5 화살 수량
t(['call_script omcs_gear_off 0', 'assign :l85 reg0', *at(3)], ['eq :l85 0', '!gt :l60 0'])      # 6 벗기기
# 7 플레이어 소지품에서 지급: 접두사가 그대로 오고 소지품에서 빠진다
t(['assign :l86 -1', f'try_for_range :l87 {O.EQUIP_SLOTS} 100', '!ge :l86 0', 'troop_get_inventory_slot :l88 trp_player :l87', '!gt :l88 0', 'assign :l86 :l87', 'end_try', 'call_script omcs_gear_sel 0 4', f'troop_get_inventory_slot :l89 {C0} 4', 'troop_set_inventory_slot trp_player :l86 :l89', 'troop_set_inventory_slot_modifier trp_player :l86 29',
   'assign omcs_gr_src 1', 'assign omcs_gr_pick :l86', 'call_script omcs_gear_do 0', 'assign :l90 reg0', *at(4), 'troop_get_inventory_slot :l91 trp_player :l86', 'assign omcs_gr_src 0'], ['eq :l90 1', 'eq :l60 :l89', 'eq :l61 29', '!gt :l91 0'])
t(['call_script omcs_gear_sel 0 5', 'call_script omcs_gear_tab 10', f'troop_get_slot omcs_gr_pick {G.KTRP} {G.TAB}', 'call_script omcs_gear_try 0', 'assign :l92 reg0'], ['eq :l92 11'])      # 8 값 상한 거부
t(['call_script omcs_gear_auto 0 0', 'assign :l93 reg0', 'assign :l94 reg1', 'assign :l95 reg2', 'assign :l96 omcs_budget', 'call_script omcs_gear_auto 0 1', 'assign :l97 reg0', 'val_sub :l96 omcs_budget', 'call_script omcs_gear_auto 0 0', 'assign :l98 reg0'], ['eq :l97 :l93', 'eq :l96 :l94', 'eq :l98 20'])      # 9 계급 장비
t(['call_script omcs_gear_rate 0', 'assign :l99 reg0', 'assign :l102 reg1'], ['ge :l99 5000', 'ge :l102 1'])      # 10 평가
t(['assign omcs_remote 1', 'call_script omcs_gear_try 0', 'assign :l103 reg0', 'assign omcs_remote 0'], ['eq :l103 1'])      # 11 야영 거부
t(['call_script omcs_validate', 'assign :l104 reg0'], ['eq :l104 0'])      # 12 무결성
N = load_names(sys.argv[1]); Q = []


def q(s):
    if s not in Q:
        Q.append(s)
    return f'qstr_omcsq_{Q.index(s)}'


def rec(**kv):
    return ['dict_create :l120', f'dict_load_file_json :l120 {q("omcsprobe8")} 2', *[f'dict_set_int :l120 {q(k)} {v}' for k, v in kv.items()], f'dict_save_json :l120 {q("omcsprobe8")}', 'dict_free :l120']


say = lambda s: f'display_message {q("OMCS판정 " + s)}'  # noqa: E731
auto = ['assign :l100 0', 'assign :l101 0', *[x for i, (s, c) in enumerate(T) for x in (*s, 'try_begin', *c, 'val_add :l100 1', ELSE, f'val_add :l101 {1 << i}', 'end_try')],
        *rec(passed=':l100', failbits=':l101', total=str(len(T)), cap=':l71', n5=':l72', v5=':l73', p5=':l74', mod5=':l76', ammo=':l83', give=':l90', capwhy=':l92', autowhy=':l93', autocost=':l94', autocells=':l95', rate=':l99', tier=':l102'), say('끝')]
stat = [*[x for i in range(4) for x in (f'store_add :l1 {C0} {i}', *[y for k in range(9) for y in (f'troop_get_inventory_slot :l2 :l1 {k}', 'assign :l3 -1', 'try_begin', 'gt :l2 0', f'troop_get_inventory_slot_modifier :l3 :l1 {k}', 'end_try', *rec(**{f'c{i}s{k}': ':l2', f'c{i}m{k}': ':l3'}))])],
        'assign :l4 omcs_budget', 'call_script omcs_gear_free', 'assign :l5 reg0', 'call_script omcs_validate', 'assign :l6 reg0', 'call_script oso_storage_pages', 'assign :l7 reg0', *[x for n in range(3) for x in (f'store_add :l8 {O.STORE} {n}', f'store_free_inventory_capacity :l9 :l8', 'troop_get_inventory_capacity :l10 :l8', 'assign :l11 0', 'try_for_range :l12 10 :l10', 'troop_get_inventory_slot :l13 :l8 :l12', 'gt :l13 0', 'val_add :l11 1', 'end_try', *rec(**{f'f{n}': ':l9', f'cap{n}': ':l10', f'used{n}': ':l11'}))], *rec(budget=':l4', free=':l5', val=':l6', pages=':l7', stlv='oso_lv_storage'), say('기록')]
# 플레이어와 지휘관 한 명만 남기고 약한 적과 싸운다(저장하지 않는다)
solo = ['party_get_num_companion_stacks :l0 p_main_party', 'try_for_range_backwards :l1 1 :l0', 'party_stack_get_troop_id :l2 p_main_party :l1', 'party_stack_get_size :l3 p_main_party :l1', 'party_remove_members p_main_party :l2 :l3', 'end_try', f'party_add_members p_main_party {C0} 1',
        'set_spawn_radius 1', 'spawn_around_party p_main_party pt_looters', 'assign :l4 reg0', 'party_clear :l4', 'party_add_members :l4 trp_looter 4', 'party_set_ai_behavior :l4 4', 'party_set_ai_object :l4 p_main_party', say('전투 준비')]
equip = [f'change_screen_equip_other {C0}']
show = lambda i, k: ['assign omcs_remote 0', 'assign omcs_budget 5000000', f'assign omcs_sel {i}', 'assign oso_confirm 0', 'assign omcs_gr_src 0', f'call_script omcs_gear_sel {i} {k}', 'start_presentation prsnt_omcs_gear']  # noqa: E731
ADD = ['try_begin', 'store_script_param :l150 1', 'store_script_param :l151 2', f'eq :l151 {C0}', 'ge :l150 0', *[x for k in range(8) for x in (f'agent_get_item_slot :l152 :l150 {k}', *rec(**{f'ag{k}': ':l152'}))], 'agent_get_horse :l154 :l150', 'assign :l155 -1', 'try_begin', 'ge :l154 0', 'agent_get_item_id :l155 :l154', 'end_try', *rec(aghorse=':l155'), 'end_try']
OPTS = [('auto', '1. 자동', auto), ('stat', '2. 기록', stat), ('solo', '3. 지휘관과 둘이 전투', solo), ('equip', '4. 지휘관 소지품 창', equip), ('open', '5. 장비 화면 첫째', show(0, 0)), ('top', '6. 장비 화면 넷째', show(3, 5))]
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


def scripts(L):      # 병사가 나타날 때 부르는 문장 스크립트 앞에: 첫째 지휘관의 장비 칸(0~7)과 말
    i = next(k for k, x in enumerate(L) if x.split() == ['agent_troop_get_banner_mesh', '-1']) + 1; ops, _ = parse_block(L[i].split(), 0)
    L[i] = ' ' + ' '.join(block_tokens(assemble(ADD, amod, 'banner') + ops)) + ' '; return L


edit('scripts.txt', scripts); edit('menus.txt', menus); edit('quick_strings.txt', strings)
print('자동 판정', len(T), '선택지', len(OPTS))
