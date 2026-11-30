"""OMCS P25 게임 내 판정(17단계 출력에 임시 메뉴, 정식 빌드에 넣지 않음). 사용: py -I -X utf8 omcs_probe3.py <17단계 출력> <새 폴더>
야영 메뉴에 'OMCS 판정'. 결과는 omcsprobe4.json(통과 수, 실패 비트 = 1 << (번호 - 1))."""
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
S1, C0 = C.S1, C.C0
CK = [12, 1, 20, 1]


def t(setup, conds):
    T.append((setup, conds))


import omcs_cmd as M  # noqa: E402
SK = M.skill_ids(sys.argv[1], [x for x, _, _ in M.SKILLS])
LV = [28, 33, 38, 43, 48]
COST = [25000, 60000, 120000, 250000, 500000]
for r in range(5):
    # 계급마다 모집: 예산, 기록, 레벨, 능력치, 스킬, 장비 칸, 이름
    t(['assign omcs_budget 1000000', 'assign oso_lv_warhq 5', 'assign oso_lv_storage 3', 'assign omcs_remote 0', f'assign omcs_rc_rank {r}', 'call_script omcs_rc_open', f'assign omcs_rc_rank {r}', 'call_script omcs_rc_prep', 'assign :l40 omcs_rc_slot', 'call_script omcs_recruit', 'assign :l41 reg0',
       f'store_add :l42 {C0} :l40', 'store_character_level :l43 :l42', 'store_attribute_level :l44 :l42 0', 'store_attribute_level :l45 :l42 3', 'store_proficiency_level :l46 :l42 2', f'store_skill_level :l47 {SK["skl_leadership"]} :l42',
       'troop_get_inventory_slot :l48 :l42 4', 'troop_get_inventory_slot :l49 :l42 5', 'troop_get_inventory_slot :l50 :l42 6', 'troop_get_inventory_slot :l51 :l42 0', 'assign :l52 0', 'try_begin', 'gt :l49 0', 'store_item_value :l52 :l49', 'end_try', 'str_store_troop_name 1 :l42', 'str_length :l53 1'],
      ['eq :l41 1', f'eq :l40 {r}', f'eq omcs_budget {1000000 - COST[r]}', f'eq :l43 {LV[r]}', f'eq :l44 {18 + 2 * r}', f'eq :l45 {14 + 3 * r}', f'eq :l46 {250 + 45 * r}', f'is_between :l47 {3 + r} {6 + r}', 'gt :l48 0', 'gt :l49 0', 'gt :l50 0', 'gt :l51 0', 'gt :l53 3'])
t(['call_script omcs_validate', 'assign :l40 reg0', 'call_script omcs_rc_find 0'], ['eq :l40 0', 'eq reg1 55'])                                        # 6 무결성, 빈 자리
t(['assign omcs_ls_rank 0', 'assign omcs_ls_state 0', 'assign omcs_ls_q 0', 'assign omcs_ls_sort 0', 'call_script omcs_list', 'assign :l41 reg0', f'troop_get_slot :l42 {C.S3} {M.LS_AT}', f'troop_get_slot :l43 {C.S3} {M.LS_AT + 4}'], ['eq :l41 5', 'eq :l42 4', 'eq :l43 0'])   # 7 계급순
t(['assign omcs_ls_sort 1', 'call_script omcs_list', 'assign :l44 1', 'try_for_range :l45 0 4', f'store_add :l46 {M.LS_AT} :l45', f'troop_get_slot :l47 {C.S3} :l46', 'val_add :l46 1', f'troop_get_slot :l48 {C.S3} :l46', f'val_add :l47 {C0}', f'val_add :l48 {C0}', 'str_store_troop_name 1 :l47', 'str_store_troop_name 2 :l48',
   'str_compare :l49 1 2', 'gt :l49 0', 'assign :l44 0', 'end_try', 'assign omcs_ls_sort 0'], ['eq :l44 1'])                                                                     # 8 이름순
t([f'str_store_troop_name 1 {C0}', f'troop_set_plural_name {M.QTRP} 1', 'assign omcs_ls_q 1', 'call_script omcs_list', 'assign :l41 reg0', f'troop_get_slot :l42 {C.S3} {M.LS_AT}', 'assign omcs_ls_q 0'], ['eq :l41 1', 'eq :l42 0'])            # 9 이름 검색
t([f'str_store_string 0 {{Q한글 이름}}', 'call_script omcs_rename 0', 'assign :l41 reg0', f'str_store_troop_name 1 {C0}', f'str_store_string 2 {{Q한글 이름}}', 'assign :l42 0', 'try_begin', 'str_equals 1 2', 'assign :l42 1', 'end_try', 'str_length :l43 1', 'str_clear 0', 'call_script omcs_rename 0', 'assign :l44 reg0'],
  ['eq :l41 1', 'eq :l42 1', 'eq :l44 0'])                                                                                                                                 # 10 이름 바꾸기
t(['assign :l60 0', 'try_for_range :l61 0 55', 'assign omcs_budget 1000000', 'assign omcs_rc_rank 0', 'call_script omcs_rc_open', 'call_script omcs_recruit', 'val_add :l60 reg0', 'end_try', 'call_script omcs_rc_open', 'call_script omcs_rc_check', 'assign :l62 reg0', 'assign :l63 omcs_budget', 'call_script omcs_recruit', 'assign :l64 reg0', 'call_script omcs_validate'],
  ['eq :l60 55', 'eq :l62 4', 'eq :l64 0', 'eq omcs_budget :l63', 'eq reg0 0'])                                                                                             # 11 60명, 61번째
cnt = ['assign :l70 0', 'try_for_range :l71 trp_oso_store_1 trp_oso_store_4', 'troop_get_inventory_capacity :l72 :l71', 'try_for_range :l73 10 :l72', 'troop_get_inventory_slot :l74 :l71 :l73', 'gt :l74 0', 'val_add :l70 1', 'end_try', 'end_try']
t([*cnt, 'assign :l75 :l70', 'call_script omcs_retire_check 4', 'assign :l76 reg0', 'assign :l77 reg1', 'call_script omcs_retire 4', 'assign :l78 reg0', *cnt, 'store_sub :l79 :l70 :l75', f'troop_get_inventory_slot :l80 trp_omcs_cmd_05 5'], ['eq :l76 0', 'ge :l77 4', 'eq :l78 1', 'eq :l79 :l77', 'lt :l80 1', f'troop_slot_eq {S1} {C.CB + 4 * C.CW} 0'])   # 12 퇴역
t(['try_for_range :l61 5 60', 'call_script omcs_retire :l61', 'end_try', 'call_script omcs_validate', 'assign :l40 reg0', 'call_script omcs_summary'], ['eq :l40 0', f'troop_slot_eq {C.S3} {C.SUM} 4'])                                       # 13 4명만 남김
t(['assign omcs_budget 500', 'assign oso_funds 700', 'assign omcs_amt -1', 'call_script omcs_bg_move 1'], ['eq omcs_budget 1200', 'eq oso_funds 0'])                              # 14 예산
t(['party_relocate_near_party p_main_party p_main_party 0', 'assign oso_funds 5000000', 'assign omcs_budget 1000000'], ['eq omcs_budget 1000000'])
# 저장·로드 지문: 이름 길이, 성별, 머리, 나이, 레벨, 힘, 통솔, 몸 장비, 머리 장비
FP = ['str_store_troop_name 1 :l2', 'str_length :l10 1', 'troop_get_type :l11 :l2', 'str_store_troop_face_keys 3 :l2', 'face_keys_get_hair :l12 3', 'face_keys_get_age :l13 3', 'store_character_level :l14 :l2', 'store_attribute_level :l15 :l2 0',
      f'store_skill_level :l16 {SK["skl_leadership"]} :l2', 'troop_get_inventory_slot :l17 :l2 5', 'troop_get_inventory_slot :l18 :l2 4']
ST = 'trp_omcs_tmp_2'
put_fp = ['try_for_range :l0 0 4', f'store_add :l2 {C0} :l0', *FP, *[x for k in range(9) for x in (f'store_mul :l3 :l0 10', f'val_add :l3 {500 + k}', f'troop_set_slot {ST} :l3 :l{10 + k}')], 'end_try']
cmp_fp = ['assign :l20 0', 'try_for_range :l0 0 4', f'store_add :l2 {C0} :l0', *FP, *[x for k in range(9) for x in ('store_mul :l3 :l0 10', f'val_add :l3 {500 + k}', 'try_begin', f'troop_slot_eq {ST} :l3 :l{10 + k}', 'val_add :l20 1', 'end_try')], 'end_try']
N = load_names(sys.argv[1]); Q = []


def q(s):
    if s not in Q:
        Q.append(s)
    return f'qstr_omcsq_{Q.index(s)}'


def rec(**kv):
    return ['dict_create :l120', f'dict_load_file_json :l120 {q("omcsprobe4")} 2', *[f'dict_set_int :l120 {q(k)} {v}' for k, v in kv.items()], f'dict_save_json :l120 {q("omcsprobe4")}', 'dict_free :l120']


auto = ['assign :l100 0', 'assign :l101 0', *[x for i, (s, c) in enumerate(T) for x in (*s, 'try_begin', *c, 'val_add :l100 1', ELSE, f'val_add :l101 {1 << i}', 'end_try')], *put_fp, *rec(passed=':l100', failbits=':l101', total=str(len(T)), strlen_kor=':l43', lv0='0'), f'display_message {q("OMCS판정 끝")}']
import re  # noqa: E402
auto = [re.sub(r'\{Q(.*?)\}', lambda m: q(m.group(1)), x) for x in auto]
auto = [x.replace('lt :l80 1', '!ge :l80 1') for x in auto]
chk = [*cmp_fp, *rec(same_of_36=':l20'), f'display_message {q("OMCS판정 지문")}']
pris = [f'troop_set_slot {C0} 8 p_town_1', 'call_script omcs_validate', f'display_message {q("OMCS판정 포로")}']
hurt = [f'troop_set_slot {C0} 8 -1', f'troop_set_health {C0} 5', 'call_script omcs_validate', f'troop_get_slot :l1 {C.S1} {C.CB}', *rec(hurt_state=':l1')]
mk = ['assign oso_lv_warhq 5', 'assign oso_lv_quarters 1', 'assign oso_lv_storage 3', 'assign oso_funds 5000000', 'assign omcs_budget 300000']
OPTS = [('auto', 'OMCS판정 1. 자동', auto), ('fp', 'OMCS판정 2. 지문 비교', chk), ('pris', 'OMCS판정 3. 첫 지휘관 포로', pris), ('hurt', 'OMCS판정 4. 첫 지휘관 부상', hurt), ('mk', 'OMCS판정 5. 시설, 자금', mk)]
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
