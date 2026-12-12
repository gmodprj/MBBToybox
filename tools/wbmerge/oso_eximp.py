"""OSO 생성기: 기사단 성채 내보내기·가져오기(docs/oso/OSO_18_EXPORT_IMPORT.md, 결정 D1~D5 = 권장안).

파일: WSE2 JSON 사전 osoexport1~3(모든 세이브 공용). 갈래 4개(비트 1 건물, 2 창고, 4 주둔군, 8 자금)를 골라 내보내고 가져온다.
가져오기는 성채를 쓸 수 있을 때(oso_validate 0)만, 갈래마다 한 게임에 한 번(oso_ei_done). 건물은 높은 쪽, 나머지는 더한다.
미리보기는 가져오기와 같은 스크립트를 '적용 안 함'으로 돌린 결과다(건물 등급은 잠시 바꿨다가 되돌린다).
기사단이 다르면 기사단 병종(기사·하사관)을 새 기사단의 기사·하사관으로(D1), PCTF 병종은 이름·트리 이름·깊이·유형 서명으로 찾고 없으면 환급(D5).
상태는 trp_oso_store_2의 슬롯(화면 0~59, 상태 100~, 결과 110~, 파일 머리 130~, 등급 보관 170~, PCTF 깊이 200~469)."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from oso_const import *  # noqa: E402,F401,F403
from oso_ui import *  # noqa: E402,F401,F403

S2 = STORES[1]
EI_FILES = 3
EI_FILE, EI_MASK, EI_MSG = 100, 101, 102
EI_R = 110
R = dict(err=0, bld=1, cancel=2, items=3, iover=4, same=5, mapped=6, refund=7, rgold=8, gover=9, funds=10, budget=11, fover=12, allow=13, has=14, bad=15, knight=16, ckoreq=17)      # ckoreq 1 = 개인 기사단 지부가 건설 조건(명예·보석) 미달이라 그대로(OSO2-T06, 사용자 결정 U9)
EI_H, H_STRIDE = 130, 10
H = dict(state=0, day=1, knight=2, items=3, men=4, f1=5, f2=6, mask=7)
EI_LV = 170
EI_DEPTH = 200
MAGIC, EVER = 26121, 1
CATS_EI = [('bld', '시설(등급)'), ('sto', '창고 물품'), ('gar', '주둔군'), ('fund', '자금')]
KEY_S, VAL_S, CMP_S, FN_S, TMP_S, TMP2_S = 20, 21, 23, 22, 24, 25      # 문자열 레지스터: 키, 값(병종 이름), 값(트리 이름), 파일 이름, 비교용 2개
SCRIPTS = ['oso_ei_ext', 'oso_ei_head', 'oso_ei_omap', 'oso_ei_depth', 'oso_ei_pmatch', 'oso_ei_export', 'oso_ei_import']

KEYS = [('xk_file', '{!}osoexport{reg1}'), ('xk_magic', '{!}magic'), ('xk_ver', '{!}ver'), ('xk_nitm', '{!}nitm'), ('xk_ntrp', '{!}ntrp'),
        ('xk_day', '{!}day'), ('xk_knight', '{!}knight'), ('xk_mask', '{!}mask'), ('xk_items', '{!}items'), ('xk_stacks', '{!}stacks'),
        ('xk_men', '{!}men'), ('xk_f1', '{!}funds'), ('xk_f2', '{!}budget'),
        ('xk_b', '{!}b{reg1}'), ('xk_it', '{!}i{reg1}'), ('xk_im', '{!}m{reg1}'), ('xk_ia', '{!}a{reg1}'),
        ('xk_gt', '{!}gt{reg1}'), ('xk_gc', '{!}gc{reg1}'), ('xk_gw', '{!}gw{reg1}'), ('xk_gx', '{!}gx{reg1}'),
        ('xk_gp', '{!}gp{reg1}'), ('xk_gn', '{!}gn{reg1}'), ('xk_ga', '{!}ga{reg1}'), ('xk_gd', '{!}gd{reg1}'), ('xk_gy', '{!}gy{reg1}'), ('xk_gv', '{!}gv{reg1}')]
TEXTS_EI = KEYS + [
    ('f_eximp', dict(FEATURES)['eximp']),      # 본부 기능 버튼(문구 번호가 밀리지 않게 여기서 목록 끝에)
    ('ei_title', '내보내기/가져오기'),
    ('ei_once', '가져오기는 갈래마다 한 게임에 한 번입니다.'),
    ('ei_files', '파일'),
    ('ei_f_none', '파일 {reg1}: (빈 자리)'),
    ('ei_f_ok', '파일 {reg1}: {reg2}일, {s1}, 아이템 {reg3}개, 병력 {reg4}명, 자금 {reg5}'),
    ('ei_f_bad', '파일 {reg1}: 읽을 수 없는 파일'),
    ('ei_f_new', '파일 {reg1}: 더 새 빌드에서 만든 파일'),
    ('ei_cats', '갈래'),
    *[(f'ei_c_{k}', v) for k, v in CATS_EI],
    ('ei_pv_done', '회색 갈래는 이 게임에서 이미 가져왔습니다.'),
    ('ei_all', '전체'),
    ('ei_pv_head', '{reg1}번 파일을 가져오면'),
    ('ei_pv_bld', '시설: {reg1}개의 등급이 오릅니다.'),
    ('ei_pv_cancel', '시설: 진행 중인 공사는 취소되고 일부만 환불됩니다.'),
    ('ei_pv_items', '창고: 물품 {reg1}개를 넣습니다. 자리가 없어 버리는 물품 {reg2}개'),
    ('ei_pv_gar', '주둔군: 그대로 {reg1}명, 바꿔 넣음 {reg2}명, 한도 초과로 버림 {reg3}명'),
    ('ei_pv_refund', '맞는 병종이 없는 병종 공방 병종 {reg1}명은 {reg2} 디나르로 환급합니다.'),
    ('ei_pv_order', '다른 기사단({s1})의 기록입니다. 기사단 병종은 같은 단계로 바꿉니다.'),
    ('ei_pv_fund', '자금: 기사단 자금 +{reg1}, 군사 예산 +{reg2} 디나르'),
    ('ei_pv_fover', '자금 상한을 넘는 {reg1} 디나르는 버립니다.'),
    ('ei_pv_bad', '이 빌드에 없는 항목 {reg1}개는 건너뜁니다.'),
    ('ei_e1', '지금은 기사단 요새를 쓸 수 없습니다.'),
    ('ei_e2', '{reg1}번 파일이 비어 있습니다. 먼저 내보내기를 하십시오.'),
    ('ei_e3', '{reg1}번 파일을 읽을 수 없습니다(형식이 다름).'),
    ('ei_e4', '{reg1}번 파일은 이 빌드보다 새 빌드에서 만들어 가져올 수 없습니다.'),
    ('ei_e5', '가져올 갈래가 없습니다(고르지 않음, 파일에 없음, 이미 가져옴).'),
    ('ei_out', '내보내기'), ('ei_in', '가져오기'),
    ('ei_conf_out', '파일 {reg1}에 고른 갈래를 내보냅니다.'),
    ('ei_conf_out2', '이 파일에 있던 내용은 지워집니다.'),
    ('ei_conf_in', '파일 {reg1}에서 고른 갈래를 가져옵니다.'),
    ('ei_conf_in2', '가져온 갈래는 이 게임에서 다시 가져올 수 없습니다.'),
    ('ei_m_help', '파일을 고르고 갈래를 정한 뒤 내보내기나 가져오기를 누르십시오.'),
    ('ei_m_out', '파일 {reg1}에 내보냈습니다.'),
    ('ei_m_none', '고른 갈래가 없습니다.'),
    ('ei_m_in', '파일 {reg1}에서 가져왔습니다.'),
    ('ei_m_fail', '가져오지 못했습니다. 미리보기의 사유를 보십시오.'),
    ('rp_45', '{reg1}일: 요새 기록을 파일 {reg2}에 내보냄'),
    ('rp_46', '{reg1}일: 파일 {reg2}에서 요새 기록을 가져옴, 자금 {reg3} 디나르'),
    ('ei_rep', '가져오기 횟수 제한 없음(매번 더함)'),      # A151
    ('ei_conf_in3', '가져오기 횟수 제한 없음 설정이라 다시 가져올 수 있습니다.'),
    ('ei_pv_noroom', '창고: 빈 칸이 없어 물품 {reg2}개를 못 넣습니다(창고 갈래는 다시 가져올 수 있음).'),      # 창고 결함(A151)
    ('set_ei_rep', '가져오기 횟수 제한 없음'),
]


def bit(dest, src, k):
    return [f'store_div {dest} {src} {1 << k}', f'val_mod {dest} 2']


def key(q, idx):
    """키 문자열을 s20에(reg1을 쓴다: 값에 reg1을 쓰지 않는다)."""
    return [f'assign reg1 {idx}', f'str_store_string {KEY_S} qstr_oso_{q}']


def dset(d, q, val, idx=0):
    return [*key(q, idx), f'dict_set_int {d} {KEY_S} {val}']


def dget(dest, d, q, idx=0, dflt=0):
    return [*key(q, idx), f'dict_get_int {dest} {d} {KEY_S} {dflt}']


def rget(dest, k):
    return [f'troop_get_slot {dest} {S2} {EI_R + R[k]}']


def radd(k, v, tmp=':l99'):
    return [*rget(tmp, k), f'val_add {tmp} {v}', f'troop_set_slot {S2} {EI_R + R[k]} {tmp}']


def rset(k, v):
    return [f'troop_set_slot {S2} {EI_R + R[k]} {v}']


def fname(idx):
    return [f'assign reg1 {idx}', f'str_store_string {FN_S} qstr_oso_xk_file']


def pctf_info(N):
    """PCTF(9단계)가 입력에 있으면 번호·상수, 없으면 None."""
    T = N['trp']
    if 'trp_pctf_data_0' not in T:
        return None
    sys.path.insert(0, os.path.join(HERE, '..', 'pctf'))
    import pctf_const as PC
    need = ['trp_pctf_t1_n01', 'trp_pctf_tree_0', 'trp_pctf_up000_a', 'trp_pctf_leaf_000', 'trp_pctf_one_000']
    if any(n not in T for n in need) or any(s not in N['script'] for s in ('pctf_up_target', 'pctf_r_cost')):
        raise PortError('PCTF 병종·스크립트 배치가 예상과 다르다')
    P = PC.POOL
    if (T.index('trp_pctf_up000_a') + 2 * P - 1 != T.index(f'trp_pctf_up{P - 1:03d}_b') or T.index('trp_pctf_one_000') != T.index('trp_pctf_leaf_000') + P
            or T.index(f'trp_pctf_tree_{PC.MAX_TREES - 1}') != T.index('trp_pctf_tree_0') + PC.MAX_TREES - 1):
        raise PortError('PCTF 병종 배열이 예상과 다르다')
    return dict(D='trp_pctf_data_0', pool0='trp_pctf_t1_n01', tree0='trp_pctf_tree_0', up0='trp_pctf_up000_a', leaf0='trp_pctf_leaf_000',
                n=P, max_trees=PC.MAX_TREES, g_tree=PC.G_TREE_BASE, g_node=PC.G_NODE_BASE, g_stride=PC.G_NODE_STRIDE, n_owner=PC.N_OWNER,
                n_child=PC.N_CHILD, g_kids=PC.G_MAX_CHILDREN, prof=PC.PROFILE_BASE, prof_stride=PC.PROFILE_STRIDE, f_type=PC.F_TYPE, s_enabled=PC.S_ENABLED)


def ei_scripts(n_itm, n_trp, fac_max, pc):
    """스크립트 본문. n_itm·n_trp = 빌드 지문(16단계 출력의 아이템·병종 수), fac_max = 시설별 최고 등급, pc = pctf_info."""
    B = {}
    idx = {f: i + 1 for i, f in enumerate(FACILITIES)}
    # 17단계(OMCS)가 바꾼다: <1 내보낼 군사 예산 | 2 가져올 예산 중 군사 예산에 넣을 몫 | 3 군사 예산에 넣기> <값> → reg0
    B['oso_ei_ext'] = ['assign reg0 0']
    # 파일 머리 <칸> → 슬롯 EI_H: 상태(0 없음, 1 정상, 2 읽을 수 없음, 3 더 새 빌드), 날짜, 기사, 아이템 수, 병력, 자금, 예산, 갈래
    hd = ['store_script_param_1 :l0', f'store_mul :l1 :l0 {H_STRIDE}', f'val_add :l1 {EI_H - H_STRIDE}',
          f'try_for_range :l2 0 {H_STRIDE}', 'store_add :l3 :l1 :l2', f'troop_set_slot {S2} :l3 0', 'end_try',
          *fname(':l0'), 'dict_create :l4', f'dict_load_file_json :l4 {FN_S}',
          'dict_get_int :l5 :l4 qstr_oso_xk_magic 0',
          'try_begin', f'eq :l5 {MAGIC}',
          'dict_get_int :l6 :l4 qstr_oso_xk_ver 0', 'dict_get_int :l7 :l4 qstr_oso_xk_nitm 0', 'dict_get_int :l8 :l4 qstr_oso_xk_ntrp 0', 'assign :l9 1',
          'try_begin', f'!eq :l6 {EVER}', 'assign :l9 2', ELSE, f'gt :l7 {n_itm}', 'assign :l9 3', ELSE, f'gt :l8 {n_trp}', 'assign :l9 3', 'end_try',
          f'troop_set_slot {S2} :l1 :l9',
          *[x for k, q in (('day', 'day'), ('knight', 'knight'), ('items', 'items'), ('men', 'men'), ('f1', 'f1'), ('f2', 'f2'), ('mask', 'mask'))
            for x in (f'dict_get_int :l10 :l4 qstr_oso_xk_{q} 0', f'store_add :l3 :l1 {H[k]}', f'troop_set_slot {S2} :l3 :l10')],
          ELSE, 'dict_get_size :l6 :l4', 'gt :l6 0', f'troop_set_slot {S2} :l1 2', 'end_try',
          'dict_free :l4']
    B['oso_ei_head'] = hd
    # 기사단 병종 대응 <병종> <원래 기사> <지금 기사> → reg0(D1). 기사단 고유 병종은 기사·하사관 둘뿐이라 짝으로 바꾸고, 왕국 병종 등 나머지는 그대로
    B['oso_ei_omap'] = ['store_script_param :l0 1', 'store_script_param :l1 2', 'store_script_param :l2 3', 'assign reg0 :l0',
                        'try_begin', '!eq :l1 :l2', 'is_between :l1 trp_dragon_knight trp_player_knight', 'is_between :l2 trp_dragon_knight trp_player_knight',
                        'store_sub :l7 :l1 trp_dragon_knight', 'val_add :l7 trp_dragon_drake', 'store_sub :l8 :l2 trp_dragon_knight', 'val_add :l8 trp_dragon_drake',
                        'try_begin', 'eq :l0 :l1', 'assign reg0 :l2', ELSE, 'eq :l0 :l7', 'assign reg0 :l8', 'end_try', 'end_try']
    # PCTF: 트리 깊이(슬롯 EI_DEPTH + Pool 번호, 트리 밖 -1)와 서명 찾기. PCTF가 없는 빌드는 빈 스크립트
    if pc:
        D, P = pc['D'], pc['n']
        own = lambda dest, p: [f'store_mul {dest} {p} {pc["g_stride"]}', f'val_add {dest} {pc["g_node"] + pc["n_owner"]}', f'troop_get_slot {dest} {D} {dest}']  # noqa: E731
        dep = lambda dest, p, tmp: [f'store_add {tmp} {p} {EI_DEPTH}', f'troop_get_slot {dest} {S2} {tmp}']  # noqa: E731
        typ = lambda dest, p: [f'store_mul {dest} {p} {pc["prof_stride"]}', f'val_add {dest} {pc["prof"] + pc["f_type"]}', f'troop_get_slot {dest} {D} {dest}']  # noqa: E731
        B['oso_ei_depth'] = [
            f'try_for_range :l0 0 {P}', f'store_add :l1 :l0 {EI_DEPTH}', f'troop_set_slot {S2} :l1 -1', 'end_try',
            f'try_for_range :l0 0 {pc["max_trees"]}', f'store_add :l1 :l0 {pc["g_tree"]}', f'troop_get_slot :l2 {D} :l1', 'gt :l2 0', 'val_sub :l2 1', f'val_add :l2 {EI_DEPTH}', f'troop_set_slot {S2} :l2 0', 'end_try',
            'assign :l3 1',
            f'try_for_range :l4 0 {P + 1}', 'eq :l3 1', 'assign :l3 0',
            f'try_for_range :l0 0 {P}', *dep(':l2', ':l0', ':l1'), 'ge :l2 0', 'store_add :l5 :l2 1',
            f'store_mul :l6 :l0 {pc["g_stride"]}', f'val_add :l6 {pc["g_node"] + pc["n_child"]}',
            f'try_for_range :l7 0 {pc["g_kids"]}', 'store_add :l8 :l6 :l7', f'troop_get_slot :l8 {D} :l8', 'gt :l8 0', 'val_sub :l8 1', f'val_add :l8 {EI_DEPTH}',
            f'troop_get_slot :l9 {S2} :l8',
            'try_begin', 'eq :l9 -1', f'troop_set_slot {S2} :l8 :l5', 'assign :l3 1', ELSE, 'gt :l9 :l5', f'troop_set_slot {S2} :l8 :l5', 'assign :l3 1', 'end_try',
            'end_try', 'end_try', 'end_try']
        # <파일의 Pool 번호> <깊이> <유형>, s21 병종 이름, s23 트리 이름 → reg0 Pool 번호(-1 없음), reg1 1 그대로·2 대응
        tname = lambda dest_s, owner, tmp: [f'store_add {tmp} {owner} {pc["tree0"]}', f'val_sub {tmp} 1', f'str_store_troop_name {dest_s} {tmp}']  # noqa: E731
        same = lambda p: [*own(':l4', p), 'gt :l4 0', *tname(TMP_S, ':l4', ':l5'), f'str_equals {TMP_S} {CMP_S}']  # noqa: E731
        name_eq = lambda p: [f'store_add :l6 {p} {pc["pool0"]}', f'str_store_troop_name {TMP2_S} :l6', f'str_equals {TMP2_S} {VAL_S}']  # noqa: E731
        B['oso_ei_pmatch'] = [
            'store_script_param :l0 1', 'store_script_param :l1 2', 'store_script_param :l2 3', 'assign :l9 0', 'assign :l8 -1',
            'try_begin', f'troop_slot_eq {D} {pc["s_enabled"]} 1',
            'try_begin', f'is_between :l0 0 {P}', *same(':l0'), *name_eq(':l0'), 'assign :l8 :l0', 'assign :l9 1', 'end_try',
            f'try_for_range :l7 0 {P}', 'eq :l9 0', *same(':l7'), *name_eq(':l7'), 'assign :l8 :l7', 'assign :l9 2', 'end_try',
            f'try_for_range :l7 0 {P}', 'eq :l9 0', *same(':l7'), *dep(':l10', ':l7', ':l11'), 'eq :l10 :l1', *typ(':l12', ':l7'), 'eq :l12 :l2', 'assign :l8 :l7', 'assign :l9 2', 'end_try',
            'end_try', 'assign reg0 :l8', 'assign reg1 :l9']
    else:
        B['oso_ei_depth'] = ['assign reg0 0']
        B['oso_ei_pmatch'] = ['assign reg0 -1', 'assign reg1 0']

    # ---- 내보내기 <칸> <갈래> → reg0 0 성공, 1 쓸 수 없음, 2 고른 갈래 없음
    ex = ['store_script_param :l0 1', 'store_script_param :l1 2', 'val_clamp :l1 0 16', 'assign :l4 0',
          'call_script oso_validate 0', 'assign :l7 reg1',
          'try_begin', '!eq reg0 0', 'assign :l4 1', ELSE, 'eq :l1 0', 'assign :l4 2', 'end_try',
          'try_begin', 'eq :l4 0', 'dict_create :l3', 'store_current_day :l10',
          *dset(':l3', 'xk_magic', MAGIC), *dset(':l3', 'xk_ver', EVER), *dset(':l3', 'xk_nitm', n_itm), *dset(':l3', 'xk_ntrp', n_trp),
          *dset(':l3', 'xk_day', ':l10'), *dset(':l3', 'xk_knight', ':l7'), *dset(':l3', 'xk_mask', ':l1'),
          'assign :l11 0', 'assign :l12 0', 'assign :l13 0',      # 아이템 수, 칸 수, 인원
          *bit(':l14', ':l1', 0), 'try_begin', 'eq :l14 1', *[x for f in FACILITIES for x in dset(':l3', 'xk_b', f'oso_lv_{f}', idx[f])], 'end_try',
          *bit(':l14', ':l1', 1), 'try_begin', 'eq :l14 1', f'store_add :l15 {STORE} {len(STORES)}',
          f'try_for_range :l16 {STORE} :l15', 'troop_get_inventory_capacity :l17 :l16', f'try_for_range :l18 {EQUIP_SLOTS} :l17',
          'troop_get_inventory_slot :l19 :l16 :l18', 'ge :l19 0', 'troop_get_inventory_slot_modifier :l20 :l16 :l18', 'assign :l21 -1',
          'troop_inventory_slot_get_item_max_amount :l22 :l16 :l18', 'try_begin', 'gt :l22 1', 'troop_inventory_slot_get_item_amount :l21 :l16 :l18', 'end_try',
          *dset(':l3', 'xk_it', ':l19', ':l11'), *dset(':l3', 'xk_im', ':l20', ':l11'), *dset(':l3', 'xk_ia', ':l21', ':l11'), 'val_add :l11 1',
          'end_try', 'end_try', 'end_try',
          *bit(':l14', ':l1', 2), 'try_begin', 'eq :l14 1', 'call_script oso_ei_depth', f'party_get_num_companion_stacks :l15 {SH}',
          'try_for_range :l16 0 :l15', f'party_stack_get_troop_id :l17 {SH} :l16', '!troop_is_hero :l17',
          f'party_stack_get_size :l18 {SH} :l16', f'party_stack_get_num_wounded :l19 {SH} :l16', f'party_stack_get_experience :l20 {SH} :l16']
    if pc:
        P = pc['n']
        ex += [  # 연결·쌍둥이 병종은 원래 Pool 병종으로(pctf_up_convert와 같은 대응)
            f'store_add :l21 {pc["up0"]} {2 * P}', 'try_begin', f'is_between :l17 {pc["up0"]} :l21',
            f'store_sub :l21 :l17 {pc["up0"]}', 'store_div :l22 :l21 2', 'store_mod :l23 :l21 2', 'call_script pctf_up_target :l22 :l23',
            'try_begin', 'ge reg0 0', 'assign :l22 reg0', 'end_try', f'store_add :l17 :l22 {pc["pool0"]}', 'end_try',
            f'store_add :l21 {pc["leaf0"]} {2 * P}', 'try_begin', f'is_between :l17 {pc["leaf0"]} :l21', f'store_sub :l22 :l17 {pc["leaf0"]}', f'val_mod :l22 {P}', f'store_add :l17 :l22 {pc["pool0"]}', 'end_try']
    ex += [*dset(':l3', 'xk_gt', ':l17', ':l12'), *dset(':l3', 'xk_gc', ':l18', ':l12'), *dset(':l3', 'xk_gw', ':l19', ':l12'), *dset(':l3', 'xk_gx', ':l20', ':l12')]
    if pc:
        P, D = pc['n'], pc['D']
        ex += [f'store_add :l21 {pc["pool0"]} {P}',
               'try_begin', f'is_between :l17 {pc["pool0"]} :l21', f'store_sub :l22 :l17 {pc["pool0"]}',
               *dset(':l3', 'xk_gp', 1, ':l12'), f'str_store_troop_name {VAL_S} :l17', *key('xk_gn', ':l12'), f'dict_set_str :l3 {KEY_S} {VAL_S}',
               f'store_mul :l23 :l22 {pc["g_stride"]}', f'val_add :l23 {pc["g_node"] + pc["n_owner"]}', f'troop_get_slot :l23 {D} :l23', 'assign :l24 0', f'str_clear {VAL_S}',
               'try_begin', 'gt :l23 0', 'val_sub :l23 1', f'store_add :l25 :l23 {pc["tree0"]}', f'str_store_troop_name {VAL_S} :l25', 'call_script pctf_r_cost :l23', 'assign :l24 reg0', 'end_try',
               *key('xk_ga', ':l12'), f'dict_set_str :l3 {KEY_S} {VAL_S}', *dset(':l3', 'xk_gv', ':l24', ':l12'),
               f'store_add :l25 :l22 {EI_DEPTH}', f'troop_get_slot :l26 {S2} :l25', *dset(':l3', 'xk_gd', ':l26', ':l12'),
               f'store_mul :l27 :l22 {pc["prof_stride"]}', f'val_add :l27 {pc["prof"] + pc["f_type"]}', f'troop_get_slot :l27 {D} :l27', *dset(':l3', 'xk_gy', ':l27', ':l12'),
               'end_try']
    ex += ['val_add :l12 1', 'val_add :l13 :l18', 'end_try', 'end_try',
           *bit(':l14', ':l1', 3), 'try_begin', 'eq :l14 1', *dset(':l3', 'xk_f1', 'oso_funds'), 'call_script oso_ei_ext 1 0', 'assign :l28 reg0', *dset(':l3', 'xk_f2', ':l28'), 'end_try',
           *dset(':l3', 'xk_items', ':l11'), *dset(':l3', 'xk_stacks', ':l12'), *dset(':l3', 'xk_men', ':l13'),
           *fname(':l0'), f'dict_save_json :l3 {FN_S}', 'dict_free :l3',
           f'call_script oso_log {LOG_KINDS["ei_out"]} 0 :l0 0', 'call_script oso_ei_head :l0',
           'end_try', 'assign reg0 :l4']
    B['oso_ei_export'] = ex

    # ---- 가져오기 <칸> <갈래> <1 적용 | 0 미리보기> → 결과 슬롯, reg0 = 사유(0 성공, 1 쓸 수 없음, 2 파일 없음, 3 형식, 4 더 새 빌드, 5 갈래 없음)
    im = ['store_script_param :l0 1', 'store_script_param :l1 2', 'store_script_param :l2 3', 'val_clamp :l1 0 16',
          f'try_for_range :l10 0 20', f'store_add :l11 :l10 {EI_R}', f'troop_set_slot {S2} :l11 0', 'end_try',
          'assign :l4 0', 'assign :l5 0', 'call_script oso_validate 0', 'assign :l7 reg1', 'try_begin', '!eq reg0 0', 'assign :l4 1', 'end_try',
          *fname(':l0'), 'dict_create :l3', f'dict_load_file_json :l3 {FN_S}',
          'try_begin', 'eq :l4 0', 'dict_get_int :l10 :l3 qstr_oso_xk_magic 0',
          'try_begin', f'!eq :l10 {MAGIC}', 'assign :l4 2', 'dict_get_size :l11 :l3', 'try_begin', 'gt :l11 0', 'assign :l4 3', 'end_try',
          ELSE, 'dict_get_int :l10 :l3 qstr_oso_xk_ver 0', f'!eq :l10 {EVER}', 'assign :l4 3',
          ELSE, 'dict_get_int :l10 :l3 qstr_oso_xk_nitm 0', f'gt :l10 {n_itm}', 'assign :l4 4',
          ELSE, 'dict_get_int :l10 :l3 qstr_oso_xk_ntrp 0', f'gt :l10 {n_trp}', 'assign :l4 4', 'end_try', 'end_try',
          'try_begin', 'eq :l4 0', 'dict_get_int :l12 :l3 qstr_oso_xk_mask 0', 'dict_get_int :l6 :l3 qstr_oso_xk_knight 0', *rset('has', ':l12'), *rset('knight', ':l6'),
          *[x for k in range(4) for x in (*bit(':l13', ':l1', k), *bit(':l14', ':l12', k), *bit(':l15', 'oso_ei_done', k), 'try_begin', 'eq oso_c_ei_repeat 1', 'assign :l15 0', 'end_try',
                                          'try_begin', 'eq :l13 1', 'eq :l14 1', 'eq :l15 0', f'val_add :l5 {1 << k}', 'end_try')],
          'try_begin', 'eq :l5 0', 'assign :l4 5', 'end_try', 'end_try',
          *rset('allow', ':l5'),
          'try_begin', 'eq :l4 0',
          *[f'troop_set_slot {S2} {EI_LV + i} oso_lv_{f}' for i, f in enumerate(FACILITIES)],
          # 건물: 높은 쪽(D2). 진행 중인 공사의 목표 등급 이상이 되면 공사 취소(적용 때만, 원래 취소 규칙의 일부 환불)
          *bit(':l13', ':l5', 0), 'try_begin', 'eq :l13 1']
    for f in FACILITIES:
        up = [f'assign oso_lv_{f} :l14', *radd('bld', 1),
              'try_begin', f'eq oso_build_fac {idx[f]}', 'ge :l14 oso_build_lv', *rset('cancel', 1), 'try_begin', 'eq :l2 1', 'call_script oso_build_cancel', 'end_try', 'end_try']
        if f == 'cko':      # 새로 생기는 지부는 건설 화면과 같은 조건(oso_fac_info reg4)을 본다. 보석은 쓰지 않는다(다른 시설의 건설비도 받지 않는다)
            up = ['assign :l8 1', 'try_begin', f'eq oso_lv_{f} 0', f'call_script oso_fac_info {idx[f]}', 'assign :l8 reg4', 'end_try',
                  'try_begin', 'eq :l8 1', *up, ELSE, *rset('ckoreq', 1), 'end_try']
        im += [*dget(':l14', ':l3', 'xk_b', idx[f]), f'val_clamp :l14 0 {fac_max[f] + 1}',
               'try_begin', f'gt :l14 oso_lv_{f}', *up, 'end_try']
    im += ['end_try',
           # 창고: 지금 창고 쪽의 빈 칸에 차례로(D2 더하기). 한 번 못 찾으면 더 찾지 않는다
           *bit(':l13', ':l5', 1), 'try_begin', 'eq :l13 1', 'call_script oso_storage_pages', f'store_add :l16 {STORE} reg0',
           f'assign :l17 {STORE}', f'assign :l18 {EQUIP_SLOTS}', 'assign :l30 0', *dget(':l19', ':l3', 'xk_items'),
           'try_for_range :l20 0 :l19', *dget(':l21', ':l3', 'xk_it', ':l20', -1), *dget(':l22', ':l3', 'xk_im', ':l20'), *dget(':l23', ':l3', 'xk_ia', ':l20', -1),
           'try_begin', f'is_between :l21 0 {n_itm}', 'assign :l24 0',
           'try_begin', 'eq :l30 0',
           'try_for_range :l25 :l17 :l16', 'eq :l24 0', 'troop_get_inventory_capacity :l26 :l25', f'assign :l27 {EQUIP_SLOTS}', 'try_begin', 'eq :l25 :l17', 'assign :l27 :l18', 'end_try',
           'try_for_range :l28 :l27 :l26', 'eq :l24 0', 'troop_get_inventory_slot :l29 :l25 :l28', '!ge :l29 0',
           'assign :l24 1', 'assign :l17 :l25', 'store_add :l18 :l28 1',
           'try_begin', 'eq :l2 1', 'troop_set_inventory_slot :l25 :l28 :l21', 'troop_set_inventory_slot_modifier :l25 :l28 :l22',
           'try_begin', 'ge :l23 0', 'troop_inventory_slot_set_item_amount :l25 :l28 :l23', 'end_try', 'end_try',
           'end_try', 'end_try', 'end_try',
           'try_begin', 'eq :l24 1', *radd('items', 1), ELSE, 'assign :l30 1', *radd('iover', 1), 'end_try',
           ELSE, *radd('bad', 1), 'end_try', 'end_try', 'end_try',
           # 주둔군: 병영 한도까지 더한다(D2). PCTF 병종은 서명으로(D5), 그 밖은 기사단 병종 대응(D1)
           *bit(':l13', ':l5', 2), 'try_begin', 'eq :l13 1', 'call_script oso_ei_depth',
           'call_script oso_barracks_limit', 'assign :l31 reg0', f'party_get_num_companions :l32 {SH}', 'store_sub :l33 :l31 :l32', 'val_max :l33 0',
           *dget(':l19', ':l3', 'xk_stacks'),
           'try_for_range :l20 0 :l19', *dget(':l21', ':l3', 'xk_gt', ':l20'), *dget(':l22', ':l3', 'xk_gc', ':l20'), 'gt :l22 0',
           *dget(':l23', ':l3', 'xk_gw', ':l20'), *dget(':l24', ':l3', 'xk_gx', ':l20'), *dget(':l36', ':l3', 'xk_gp', ':l20'),
           'assign :l34 :l21', 'assign :l35 1',
           # 병종 번호가 이 빌드의 범위 밖이면 없는 병종으로 센다(최종 검수 OSX-C08: 아이템과 같은 검사, 손으로 고친 파일)
           'try_begin', f'!is_between :l21 1 {n_trp}', 'assign :l34 0',
           ELSE, 'eq :l36 1',
           *key('xk_gn', ':l20'), f'str_clear {VAL_S}', f'dict_get_str {VAL_S} :l3 {KEY_S}', *key('xk_ga', ':l20'), f'str_clear {CMP_S}', f'dict_get_str {CMP_S} :l3 {KEY_S}',
           *dget(':l37', ':l3', 'xk_gd', ':l20', -1), *dget(':l38', ':l3', 'xk_gy', ':l20', -1),
           f'store_sub :l39 :l21 {pc["pool0"] if pc else 0}', 'call_script oso_ei_pmatch :l39 :l37 :l38', 'assign :l35 3',
           'try_begin', 'ge reg0 0', f'store_add :l34 reg0 {pc["pool0"] if pc else 0}', 'assign :l35 reg1', 'end_try',
           ELSE, 'call_script oso_ei_omap :l21 :l6 :l7', 'assign :l34 reg0', 'try_begin', '!eq :l34 :l21', 'assign :l35 2', 'end_try',
           'end_try',
           'try_begin', 'eq :l35 3', *dget(':l40', ':l3', 'xk_gv', ':l20'), 'val_max :l40 0', 'store_mul :l41 :l40 :l22', *radd('refund', ':l22'), *radd('rgold', ':l41'),
           ELSE, '!gt :l34 0', *radd('bad', 1),
           ELSE, 'troop_is_hero :l34', *radd('bad', 1),
           ELSE, 'assign :l42 :l22', 'val_min :l42 :l33', 'val_max :l42 0', 'store_sub :l43 :l22 :l42', *radd('gover', ':l43'),
           'try_begin', 'gt :l42 0', 'val_sub :l33 :l42',
           'try_begin', 'eq :l35 2', *radd('mapped', ':l42'), ELSE, *radd('same', ':l42'), 'end_try',
           'try_begin', 'eq :l2 1', f'party_add_members {SH} :l34 :l42',
           'assign :l44 :l23', 'val_min :l44 :l42', 'try_begin', 'gt :l44 0', f'party_wound_members {SH} :l34 :l44', 'end_try',
           'store_mul :l45 :l24 :l42', 'val_div :l45 :l22',
           'try_begin', 'gt :l45 0', f'party_get_num_companion_stacks :l46 {SH}', 'assign :l49 0',
           'try_for_range :l47 0 :l46', 'eq :l49 0', f'party_stack_get_troop_id :l48 {SH} :l47', 'eq :l48 :l34', f'party_add_xp_to_stack {SH} :l47 :l45', 'assign :l49 1', 'end_try', 'end_try',
           'end_try', 'end_try', 'end_try',
           'end_try', 'end_try',
           # 자금: 기사단 자금에 (자금 + 군사 예산에 못 넣는 몫 + 환급), 군사 예산은 OMCS가 켜져 있으면 그쪽에. 상한을 넘는 것은 버린다
           'assign :l50 0', 'assign :l51 0', *bit(':l13', ':l5', 3),
           'try_begin', 'eq :l13 1', *dget(':l52', ':l3', 'xk_f1'), *dget(':l53', ':l3', 'xk_f2'), 'val_max :l52 0', 'val_max :l53 0',
           'call_script oso_ei_ext 2 :l53', 'assign :l51 reg0', 'store_sub :l54 :l53 :l51', 'store_add :l50 :l52 :l54', 'end_try',
           *rget(':l55', 'rgold'), 'store_add :l56 :l50 :l55', f'store_sub :l57 {FUNDS_CAP} oso_funds', 'val_max :l57 0', 'assign :l58 :l56', 'val_min :l58 :l57',
           'store_sub :l59 :l56 :l58', *rset('fover', ':l59'), 'assign :l60 :l50', 'val_min :l60 :l58', *rset('funds', ':l60'), *rset('budget', ':l51'),
           'try_begin', 'eq :l2 1', 'val_add oso_funds :l58', 'call_script oso_ei_ext 3 :l51', 'assign :l62 :l5', *bit(':l13', ':l5', 1), *rget(':l63', 'items'),
           'try_begin', 'eq :l13 1', 'eq :l63 0', 'val_sub :l62 2', 'end_try',
           *[x for k in range(4) for x in (*bit(':l13', ':l62', k), *bit(':l64', 'oso_ei_done', k), 'try_begin', 'eq :l13 1', 'eq :l64 0', f'val_add oso_ei_done {1 << k}', 'end_try')],
           'store_add :l61 :l58 :l51', f'call_script oso_log {LOG_KINDS["ei_in"]} 0 :l0 :l61',
           ELSE, *[f'troop_get_slot oso_lv_{f} {S2} {EI_LV + i}' for i, f in enumerate(FACILITIES)], 'end_try',
           'end_try', 'dict_free :l3', *rset('err', ':l4'), 'assign reg0 :l4']
    B['oso_ei_import'] = im
    return B


def ei_presentation(mesh, text, place):
    """내보내기·가져오기 화면. 오버레이 번호는 trp_oso_store_2 슬롯 0~59(본부 화면 등과 겹치지 않게 다른 병종)."""
    keep2 = lambda slot: [f'troop_set_slot {S2} {slot} reg20']  # noqa: E731
    _, head, tbutton, gbutton, panel, _, ptext = ui_kit(mesh, text, place, keep2)
    row, _, _ = ui_ext(mesh, text, place, keep2)
    ok_s, cancel_s = CONFIRM_SLOTS
    me = f'start_presentation {EIMP}'

    def on2(slot, acts):
        return [f'troop_get_slot :l2 {S2} {slot}', 'try_begin', 'eq :l0 :l2', *acts, 'end_try']
    hslot = lambda n, k: EI_H + H_STRIDE * (n - 1) + H[k]  # noqa: E731
    rowy = lambda n: 548 - 42 * (n - 1)  # noqa: E731
    cx = [96, 300, 470, 640]
    ld = [*head('ei_title'), *[f'troop_set_slot {S2} {k} -1' for k in range(60)],
          f'troop_get_slot :l30 {S2} {EI_FILE}', f'val_clamp :l30 1 {EI_FILES + 1}', f'troop_set_slot {S2} {EI_FILE} :l30',
          f'troop_get_slot :l31 {S2} {EI_MASK}', 'val_clamp :l31 0 16', f'troop_set_slot {S2} {EI_MASK} :l31',
          *[f'call_script oso_ei_head {n}' for n in range(1, EI_FILES + 1)],
          'call_script oso_ei_import :l30 :l31 0', 'assign :l32 reg0',
          'try_begin', 'eq oso_c_ei_repeat 1', *text('ei_rep', 560, 640), ELSE, *text('ei_once', 560, 640), 'end_try', *color(MUTED),
          'try_begin', 'eq oso_confirm 0',
          *rule(mesh, place, 50, 626, 900),
          *card(mesh, place, 40, 450, 920, 172), *list_well(mesh, place, 'l', 548, EI_FILES), *card(mesh, place, 50, 372, 900, 72), *card(mesh, place, 50, 118, 900, 246),
          *text('ei_files', 70, 592)]
    for n in range(1, EI_FILES + 1):
        y = rowy(n); sel = [f'eq :l30 {n}']
        ld += [f'troop_get_slot :l33 {S2} {hslot(n, "state")}', f'assign reg1 {n}',
               'try_begin', 'eq :l33 1', f'troop_get_slot reg2 {S2} {hslot(n, "day")}', f'troop_get_slot :l34 {S2} {hslot(n, "knight")}',
               'str_clear 1', 'try_begin', 'gt :l34 0', 'store_faction_of_troop :l35 :l34', 'str_store_faction_name 1 :l35', 'end_try',
               f'troop_get_slot reg3 {S2} {hslot(n, "items")}', f'troop_get_slot reg4 {S2} {hslot(n, "men")}',
               f'troop_get_slot reg5 {S2} {hslot(n, "f1")}', f'troop_get_slot :l36 {S2} {hslot(n, "f2")}', 'val_add reg5 :l36', f'assign reg1 {n}',
               *row('ei_f_ok', 'l', y, n - 1, sel),      # DSN-31(추가 작업 C): 빈 줄과 같은 글자 크기(가장 긴 경우도 줄 안에 든다. 시험이 폭을 본다)
               ELSE, 'eq :l33 2', *row('ei_f_bad', 'l', y, n - 1, sel), ELSE, 'eq :l33 3', *row('ei_f_new', 'l', y, n - 1, sel),
               ELSE, *row('ei_f_none', 'l', y, n - 1, sel), 'try_begin', f'!eq :l30 {n}', *color(MUTED), 'end_try', 'end_try']      # 수정 지시서 7 DSN-46: 빈 파일 줄은 흐린 색(고른 줄은 고른 색 그대로)
    ld += [*text('ei_cats', 70, 400)]
    for k, (c, _) in enumerate(CATS_EI):
        ld += [f'create_check_box_overlay reg20 {mesh["mesh_checkbox_off"]} {mesh["mesh_checkbox_on"]}', *place(cx[k] + 40, 404), *keep2(10 + k),
               *bit(':l37', ':l31', k), 'overlay_set_val reg20 :l37', *bit(':l38', 'oso_ei_done', k), 'try_begin', 'eq oso_c_ei_repeat 1', 'assign :l38 0', 'end_try',
               *text(f'ei_c_{c}', cx[k] + 74, 400), 'try_begin', 'eq :l38 1', *color(MUTED), 'end_try']
    ld += [*tbutton('ei_all', 826, 400, 14, 92)]
    # 미리보기(가져오기 계획). 줄은 위에서부터 차례로(:l40 = 다음 줄 y, 간격 24로 10줄까지 카드 안에 수용)
    nl = lambda q, cond=(): ['try_begin', *cond, *text(q, 70, ':l40'), *size(880), 'val_sub :l40 24', 'end_try']  # noqa: E731
    rg = lambda reg, k: f'troop_get_slot {reg} {S2} {EI_R + R[k]}'  # noqa: E731
    ld += ['assign :l40 338', 'assign reg1 :l30',
           'try_begin', 'eq :l32 0', *nl('ei_pv_head'),
           'try_begin', 'gt oso_ei_done 0', 'eq oso_c_ei_repeat 0', *text('ei_pv_done', 930, 338, TF_RIGHT), *size(860), *color(MUTED), 'end_try',
           rg(':l41', 'knight'), 'try_begin', 'gt :l41 0', '!eq :l41 :l22', 'store_faction_of_troop :l42 :l41', 'str_store_faction_name 1 :l42', *nl('ei_pv_order'), 'end_try',
           rg(':l43', 'allow'),
           *bit(':l44', ':l43', 0), 'try_begin', 'eq :l44 1', rg('reg1', 'bld'), rg(':l45', 'ckoreq'), 'try_begin', 'eq :l45 1', *nl('ei_pv_bld_cko'), ELSE, *nl('ei_pv_bld'), 'end_try', rg(':l45', 'cancel'), *nl('ei_pv_cancel', ['eq :l45 1']), 'end_try',
           *bit(':l44', ':l43', 1), 'try_begin', 'eq :l44 1', rg('reg1', 'items'), rg('reg2', 'iover'), 'try_begin', 'eq reg1 0', 'gt reg2 0', *nl('ei_pv_noroom'), ELSE, *nl('ei_pv_items'), 'end_try', 'end_try',
           *bit(':l44', ':l43', 2), 'try_begin', 'eq :l44 1', rg('reg1', 'same'), rg('reg2', 'mapped'), rg('reg3', 'gover'), *nl('ei_pv_gar'),
           rg('reg1', 'refund'), rg('reg2', 'rgold'), *nl('ei_pv_refund', ['gt reg1 0']), 'end_try',
           *bit(':l44', ':l43', 3), 'try_begin', 'eq :l44 1', rg('reg1', 'funds'), rg('reg2', 'budget'), *nl('ei_pv_fund'), 'end_try',
           rg('reg1', 'fover'), *nl('ei_pv_fover', ['gt reg1 0']), rg('reg1', 'bad'), *nl('ei_pv_bad', ['gt reg1 0']),
           *[x for e in range(1, 6) for x in (ELSE, f'eq :l32 {e}', 'assign reg1 :l30', *nl(f'ei_e{e}'), *color(RED), *(nl('ei_pv_done', ['gt oso_ei_done 0', 'eq oso_c_ei_repeat 0']) if e == 5 else []))],
           'end_try',
           # 상태 줄(DSN-06: 파일 머리줄 가운데, 알림 구역 위)과 아래 버튼
           f'troop_get_slot :l46 {S2} {EI_MSG}', 'assign reg1 :l30',
           'try_begin', 'eq :l46 10', *text('ei_m_out', 500, 592, TF_CENTER), ELSE, 'eq :l46 11', *text('ei_e1', 500, 592, TF_CENTER), *color(RED), ELSE, 'eq :l46 12', *text('ei_m_none', 500, 592, TF_CENTER), *color(RED),
           ELSE, 'eq :l46 20', *text('ei_m_in', 500, 592, TF_CENTER), ELSE, 'eq :l46 30', *text('ei_m_in_cko', 500, 592, TF_CENTER), ELSE, 'gt :l46 20', *text('ei_m_fail', 500, 592, TF_CENTER), *color(RED),
           ELSE, *text('ei_m_help', 500, 592, TF_CENTER), *color(MUTED), 'end_try',
           *icon(mesh, place, 'save', 132, 27, 36), *gbutton('ei_out', 260, 24, 20, 190, 42),
           *icon(mesh, place, 'load', 372, 27, 36), *gbutton('ei_in', 500, 24, 21, 190, 42), 'try_begin', '!eq :l32 0', *color(MUTED), 'end_try',
           *gbutton('to_hq', 740, 24, 22, 190, 42),
           ELSE, 'eq oso_confirm 1', *panel(['assign reg1 :l30', *ptext('ei_conf_out'), *ptext('ei_conf_out2', 500, 390), *color(RED)]),
           ELSE, 'eq oso_confirm 2', *panel(['assign reg1 :l30', *ptext('ei_conf_in'), 'try_begin', 'eq oso_c_ei_repeat 1', *ptext('ei_conf_in3', 500, 390), ELSE, *ptext('ei_conf_in2', 500, 390), *color(RED), 'end_try']),
           'end_try']
    rn = ['try_begin', 'key_clicked 1', 'try_begin', 'gt oso_confirm 0', 'assign oso_confirm 0', me, ELSE, f'start_presentation {HQ}', 'end_try', 'end_try']
    msg = lambda m: [f'troop_set_slot {S2} {EI_MSG} {m}']  # noqa: E731
    ev = ['store_trigger_param_1 :l0', 'store_trigger_param_2 :l1', f'troop_get_slot :l30 {S2} {EI_FILE}', f'troop_get_slot :l31 {S2} {EI_MASK}',
          'try_begin', 'eq oso_confirm 0',
          *[x for n in range(1, EI_FILES + 1) for x in on2(n - 1, [f'troop_set_slot {S2} {EI_FILE} {n}', *msg(0), me])],
          *[x for k in range(4) for x in on2(10 + k, [*bit(':l3', ':l31', k),
                                                     'try_begin', 'eq :l1 1', 'eq :l3 0', f'val_add :l31 {1 << k}', ELSE, 'eq :l1 0', 'eq :l3 1', f'val_sub :l31 {1 << k}', 'end_try',
                                                     f'troop_set_slot {S2} {EI_MASK} :l31', *msg(0), me])],
          *on2(14, ['try_begin', 'eq :l31 15', f'troop_set_slot {S2} {EI_MASK} 0', ELSE, f'troop_set_slot {S2} {EI_MASK} 15', 'end_try', *msg(0), me]),
          *on2(20, ['try_begin', 'eq :l31 0', *msg(12), ELSE, 'assign oso_confirm 1', *msg(0), 'end_try', me]),
          *on2(21, [f'troop_get_slot :l3 {S2} {EI_R + R["err"]}', 'try_begin', 'eq :l3 0', 'assign oso_confirm 2', *msg(0), ELSE, 'store_add :l4 :l3 20', f'troop_set_slot {S2} {EI_MSG} :l4', 'end_try', me]),
          *on2(22, [f'start_presentation {HQ}']),
          ELSE,
          *on2(ok_s, ['try_begin', 'eq oso_confirm 1', 'call_script oso_ei_export :l30 :l31', 'store_add :l4 reg0 10', f'troop_set_slot {S2} {EI_MSG} :l4',
                      ELSE, 'call_script oso_ei_import :l30 :l31 1', 'store_add :l4 reg0 20',
                      'try_begin', 'eq :l4 20', f'troop_slot_eq {S2} {EI_R + R["ckoreq"]} 1', 'assign :l4 30', 'end_try',      # 다시 열면 미리보기가 결과 칸을 지우므로 상태 값에 남긴다
                      f'troop_set_slot {S2} {EI_MSG} :l4', 'end_try',
                      'assign oso_confirm 0', me]),
          *on2(cancel_s, ['assign oso_confirm 0', me]),
          'end_try']
    return ld, rn, ev
