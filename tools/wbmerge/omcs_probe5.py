"""OMCS P26 게임 내 판정(17단계 출력에 임시 메뉴, 정식 빌드에 넣지 않음). 사용: py -I -X utf8 omcs_probe5.py <17단계 출력> <새 폴더>
야영 메뉴에 'OMCS 판정'. 세이브 p23(지휘관 4명). 결과는 omcsprobe5.json(통과 수, 실패 비트 = 1 << (번호 - 1))."""
import os
import re
import shutil
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from wbfmt import load_names, read_lines, write_lines, block_tokens  # noqa: E402
from port_items import split_tail, KINDS  # noqa: E402
from pf_settings import txt  # noqa: E402
from pf_hooks import assemble  # noqa: E402
import omcs_core as C  # noqa: E402
import omcs_army as A  # noqa: E402

ELSE, SH, S1, S2, S3, C0 = 'else_try_begin', C.SH, C.S1, C.S2, C.S3, C.C0
cb = lambda i: C.CB + C.CW * i  # noqa: E731
ab = lambda i: C.AB + C.AW * i  # noqa: E731
T = []


def t(setup, conds):
    T.append((setup, conds))


party = lambda i, r: [f'troop_get_slot {r} {S2} {ab(i)}']  # noqa: E731
size = lambda i, r: [*party(i, ':l60'), f'party_get_num_companions {r} :l60', f'val_sub {r} 1']  # noqa: E731
gar = lambda r: [f'party_get_num_companions {r} {SH}']  # noqa: E731
pre = ['assign omcs_budget 5000000', 'assign omcs_remote 0', 'assign oso_lv_warhq 5', 'assign oso_suspended 0']
for i, n in enumerate((50, 100, 180, 300)):      # 1~4 계급별 생성: 인원, 요새 안, 무결성
    t([*pre, f'call_script omcs_draft_new {i} {i}', f'call_script omcs_army_create {i}', 'assign :l41 reg0', *size(i, ':l42'), 'party_get_attached_to :l43 :l60', 'party_stack_get_troop_id :l44 :l60 0', f'store_add :l45 {C0} {i}', 'call_script omcs_validate', 'assign :l46 reg0', 'call_script omcs_at_home :l60'],
      ['eq :l41 1', f'eq :l42 {n}', f'eq :l43 {SH}', 'eq :l44 :l45', 'eq :l46 0', 'eq reg0 1', f'troop_slot_eq {S1} {cb(i)} 2'])
t(['call_script omcs_week_cost', 'assign :l41 reg1', 'assign :l42 reg0', 'assign :l43 reg3', 'call_script omcs_upkeep 3'], ['gt :l41 0', 'gt :l42 0', 'eq :l43 4', 'gt reg0 0'])      # 5 합계
# 6 부상병 교대: 군대와 주둔군 총원 불변
t([*party(0, ':l71'), 'party_stack_get_troop_id :l72 :l71 1', f'party_add_members {SH} :l72 5', 'party_wound_members :l71 :l72 2', *gar(':l73'), *size(0, ':l74'), 'call_script omcs_fill_auto 0 0', *gar(':l75'), *size(0, ':l76'),
   'call_script oso_wounded :l71 :l72', 'assign :l77 reg0', f'call_script oso_wounded {SH} :l72'], ['eq :l73 :l75', 'eq :l74 :l76', 'eq :l77 0', 'ge reg0 2'])
# 7 모집 보충
t([*pre, *party(1, ':l71'), 'party_get_num_companion_stacks :l78 :l71', 'val_sub :l78 1', 'party_stack_get_troop_id :l72 :l71 :l78', 'party_remove_members :l71 :l72 10', *size(1, ':l73'), 'call_script omcs_draft_load 1', f'troop_set_slot {S3} {A.D_SRC} 2', 'call_script omcs_draft_save 1', 'call_script omcs_fill_auto 1 0', *size(1, ':l74')],
  ['eq :l73 90', 'eq :l74 100', '!ge omcs_budget 5000000'])
# 8 편성 변경(줄이기)
t([*gar(':l40'), *size(2, ':l41'), 'call_script omcs_draft_load 2', f'troop_set_slot {S3} {A.D_T} 60', f'call_script omcs_plan 2 1 0', f'troop_get_slot :l47 {S3} {A.SUM_R}', 'call_script omcs_fill 2 1 omcs_budget', 'assign :l42 reg0', 'call_script omcs_draft_save 2', *size(2, ':l43'), *gar(':l44'), 'store_add :l45 :l40 :l41', 'val_add :l45 :l47', 'store_add :l46 :l43 :l44'],
  ['eq :l42 1', 'eq :l43 60', 'eq :l45 :l46'])
# 9 해산
t([*gar(':l40'), *size(3, ':l41'), *party(3, ':l47'), f'call_script omcs_cmd_home 3 {C.CMD_DISBAND}', *gar(':l42'), 'store_add :l43 :l40 :l41', 'assign :l48 1', 'try_begin', 'party_is_active :l47', 'assign :l48 0', 'end_try', 'call_script omcs_validate'], ['eq :l42 :l43', 'eq :l48 1', f'troop_slot_eq {S1} {cb(3)} 1', 'eq reg0 0'])
# 10 정산
t(['assign omcs_budget 0', 'call_script omcs_settle', f'troop_get_slot :l41 {S2} {ab(0) + C.A_FLAG}', 'assign omcs_budget 5000000', 'call_script omcs_settle', f'troop_get_slot :l42 {S2} {ab(0) + C.A_FLAG}'], ['eq :l41 1', 'eq :l42 0', '!ge omcs_budget 5000000', 'gt omcs_lw_up 0'])
# 11 이름
t(['str_store_string 0 {Q시험}', 'call_script omcs_rename 1', *party(1, ':l41'), 'str_store_party_name 1 :l41', 'str_store_string 2 {Q시험 부대}', 'assign :l42 0', 'try_begin', 'str_equals 1 2', 'assign :l42 1', 'end_try'], ['eq :l42 1'])
# 12 포로 탈출
t([f'store_add :l40 {C0} 3', 'party_force_add_prisoners p_town_1 :l40 1', 'troop_set_slot :l40 8 p_town_1', 'call_script omcs_validate', f'troop_get_slot :l41 {S1} {cb(3)}', 'assign :l49 omcs_c_escape', 'assign omcs_c_escape 1000', 'call_script omcs_escape', 'assign omcs_c_escape :l49', 'party_count_prisoners_of_type :l42 p_town_1 :l40', 'call_script omcs_validate'],
  ['eq :l41 3', 'eq :l42 0', f'troop_slot_eq {S1} {cb(3)} 1', 'troop_slot_eq :l40 8 -1'])
N = load_names(sys.argv[1]); Q = []


def q(s):
    if s not in Q:
        Q.append(s)
    return f'qstr_omcsq_{Q.index(s)}'


def rec(**kv):
    return ['dict_create :l120', f'dict_load_file_json :l120 {q("omcsprobe5")} 2', *[f'dict_set_int :l120 {q(k)} {v}' for k, v in kv.items()], f'dict_save_json :l120 {q("omcsprobe5")}', 'dict_free :l120']


auto = ['assign :l100 0', 'assign :l101 0', *[x for i, (s, c) in enumerate(T) for x in (*s, 'try_begin', *c, 'val_add :l100 1', ELSE, f'val_add :l101 {1 << i}', 'end_try')], *rec(passed=':l100', failbits=':l101', total=str(len(T))), f'display_message {q("OMCS판정 끝")}']
auto = [re.sub(r'\{Q(.*?)\}', lambda m: q(m.group(1)), x) for x in auto]
foe = [f'spawn_around_party {SH} pt_looters', 'assign :l0 reg0', 'party_add_members :l0 trp_dragon_knight 2000', 'party_ignore_player :l0 200', 'party_set_ai_behavior :l0 4', *party(0, ':l1'), 'party_set_ai_object :l0 :l1', f'party_relocate_near_party :l0 {SH} 2', f'troop_set_slot {S3} 990 :l0', f'display_message {q("OMCS판정 적")}']
meet = [*party(1, ':l1'), 'party_detach :l1', 'party_relocate_near_party :l1 p_main_party 1', 'party_set_ai_behavior :l1 0', f'display_message {q("OMCS판정 만남")}']
far = [*party(2, ':l1'), 'party_detach :l1', 'party_relocate_near_party :l1 p_town_1 2', f'call_script omcs_cmd_home 2 {C.CMD_RETURN}', f'display_message {q("OMCS판정 귀환")}']
fr = [x for i in range(3) for x in (*size(i, f':l{10 + i}'), f'party_get_attached_to :l{20 + i} :l60', f'store_distance_to_party_from_party :l{30 + i} :l60 {SH}')]
stat = [*fr, 'call_script omcs_validate', 'assign :l40 reg0', 'assign :l41 -1', f'troop_get_slot :l0 {S3} 990', 'try_begin', 'gt :l0 0', 'party_is_active :l0', f'store_distance_to_party_from_party :l41 :l0 {SH}', 'end_try',
        *rec(**{f'{k}{i}': f':l{b + i}' for k, b in (('size', 10), ('att', 20), ('dist', 30)) for i in range(3)}, val=':l40', foe_dist=':l41', budget='omcs_budget'), f'display_message {q("OMCS판정 기록")}']
kill = [f'troop_get_slot :l0 {S3} 990', 'try_begin', 'gt :l0 0', 'party_is_active :l0', 'remove_party :l0', 'end_try', f'display_message {q("OMCS판정 치움")}']
money = ['assign oso_funds 5000000', 'assign omcs_budget 1000000', f'display_message {q("OMCS판정 자금")}']
OPTS = [('auto', '1. 자동', auto), ('foe', '2. 요새 앞의 적', foe), ('meet', '3. 군대를 옆으로', meet), ('far', '4. 먼 군대 귀환', far), ('stat', '5. 상태 기록', stat), ('kill', '6. 적 치우기', kill), ('money', '7. 자금', money), ('home', '8. 요새로 순간 이동', [f'party_relocate_near_party p_main_party {SH} 1'])]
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
