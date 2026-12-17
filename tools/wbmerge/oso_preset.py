"""OSO_23: 기사단 순찰대 10개와 순찰대·군대 프리셋(docs/oso/OSO_23_PRESETS.md, 결정 A132~A138).

이 파일은 OSO(16단계) 쪽: 순찰대 칸 문구, 프리셋 저장소(WSE 사전 osopreset), 목록·구성 화면, 순찰대 적용·모집.
군대(OMCS, 17단계) 쪽 적용은 omcs_preset.py가 oso_ps_ext를 바꿔 잇는다.

슬롯
- 세이브 안 사본: 순찰대 프리셋 trp_oso_store_6, 군대 프리셋 trp_oso_store_7. 자리 i(0~19)는 42 x i: 병종 수, (병종, 인원) 20쌍.
  850 + i = 파일에서 읽을 때 뺀 병종 수(이 빌드에 없거나 이름이 다른 병종).
- 화면·편집: trp_oso_store_8. 0~79 오버레이, 90·91 확인 패널, 100~ 상태, 200~241 편집 중 구성, 250~ 줄별 판정,
  1000~2500 구성 후보(병종), 3000~3500 모집 범위(기사단 기사·원본 계열·귀족 신병), 3601~5100 구성 후보(인원). 400~999는 OMCS 군대 프리셋 결과 칸.
  구간이 서로 겹치면 check_slot_ranges가 빌드를 멈춘다(최종 검수 OSX-C04: 후보 인원 칸 2601~4100이 모집 범위 칸을 덮었다).
- 문자열: 이름 입력은 trp_oso_store_8의 복수 이름, 이름 검색(치트)은 trp_oso_store_9의 복수 이름에 둔다(화면을 다시 열어도 남게).
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from oso_const import *  # noqa: E402,F401,F403
from oso_ui import *  # noqa: E402,F401,F403

PRESETS, PEDIT = 'prsnt_oso_presets', 'prsnt_oso_preset_edit'
PT = {1: STORES[5], 2: STORES[6]}
E = STORES[7]
SRCH_T = STORES[8]
S3 = STORES[2]
ORD_LIST = 101                      # oso_orders.LIST: 기사단 목록(trp_oso_store_3)
NP, NR, PW = 20, 20, 42             # 프리셋 수, 병종 수, 자리 폭
LIM = {1: RS_TOTAL, 2: 800}         # 총 인원 한도
MISS = 850
ROWS = 10
# trp_oso_store_8 상태 슬롯
KIND, MODE, TGT, SEL, PAGE, EIDX, CPAGE, RPAGE, SRCH = 100, 101, 102, 103, 104, 105, 106, 107, 108
COMP = 200
SRC, HAVE, PRICE = 250, 270, 290
CN, CAND, CCNT, CMAX = 1000, 1001, 3601, 1500      # 구성 후보: 수, 병종 1001~2500, 인원 3601~5100(세이브에 남는 값이 아니다. 화면을 열 때마다 다시 만든다)
P_OK, P_NB, P_K, P_L = 3000, 3001, 3010, 3100      # 모집 범위: 쓸 수 있음, 귀족 신병 병종, 기사단 기사 수·목록, 원본 계열 수·목록
P_LMAX = 400
OMCS_ZONE = (400, 1000)             # omcs_preset.py(17단계)가 쓰는 구간
KS, FS, NS, CS = 28, 29, 26, 27     # 문자열 레지스터: 키, 파일 이름, 이름, 비교
MAGIC = 26123
CF_DEL = 30
CODE_COLORS = ((1, GREEN), (0, RED), (3, MUTED))     # 줄 판정 색: 1 주둔군에 충분, 2 모집으로 채움(기본색), 3 주둔군 일부만(모집 불가), 0 구할 수 없음
SCRIPTS = ['oso_ps_prep', 'oso_ps_price', 'oso_ps_check', 'oso_ps_load', 'oso_ps_write', 'oso_ps_name', 'oso_ps_cands', 'oso_ps_add',
           'oso_ps_open', 'oso_ps_edit', 'oso_ps_apply_op', 'oso_ps_opcan', 'oso_ps_opfill', 'oso_ps_ext']

KEYS = [('ps_kfile', '{!}osopreset'), ('ps_kmagic', '{!}magic'), ('ps_kn', '{!}k{reg1}p{reg2}n'), ('ps_kt', '{!}k{reg1}p{reg2}t{reg3}'),
        ('ps_kc', '{!}k{reg1}p{reg2}c{reg3}'), ('ps_ka', '{!}k{reg1}p{reg2}a{reg3}'), ('ps_km', '{!}k{reg1}p{reg2}m')]
# 순찰대 칸(5 x 2, 3절): 짧은 상태
TEXTS_PS = [('op_tile', '{reg1}. {s2} {reg4}/{reg3}'), ('op_tile_rest', '{reg1}. 정비 중'), ('op_tile_small', '{reg1}. 인원 부족'),
            ('op_tile_wait', '{reg1}. 재편성 대기'), ('op_tile_unpaid', '{reg1}. 운영비 대기'), ('op_tile_base', '{reg1}. 편성 전 {reg3}'),
            ('op_tile_empty', '{reg1}. (빈 자리)'), ('op_tile_locked', '{reg1}. 잠김'),
            ('op_ts1', '임무'), ('op_ts2', '보충 복귀'), ('op_ts3', '해산 복귀'), ('op_ts6', '복귀'), ('op_ts7', '후퇴'),
            *KEYS,
            ('f_presets', '기사단 순찰대 프리셋'), ('op_preset', '프리셋'),
            ('ps_t1', '기사단 순찰대 프리셋'), ('ps_t2', '군대 프리셋'), ('ps_et1', '기사단 순찰대 프리셋 구성'), ('ps_et2', '군대 프리셋 구성'),
            ('ps_budget', '군사 예산 {reg1} 디나르'),
            ('ps_pick1', '기사단 순찰대 {reg1}에 적용할 프리셋을 고릅니다.'), ('ps_pick2', '지휘관 군대에 적용할 프리셋을 고릅니다.'),
            ('ps_auto', '프리셋 {reg1}'),
            ('ps_row', '{reg1}. {s1} ({reg2}명)'), ('ps_row_bad', '{reg1}. {s1} (사용 불가)'), ('ps_row_empty', '{reg1}. (빈 자리)'),
            ('ps_page', '{reg1}/{reg2}쪽'), ('ps_prev', '이전'), ('ps_next', '다음'),
            ('ps_sel_none', '왼쪽 목록에서 프리셋을 고르십시오.'), ('ps_sel_empty', '빈 자리입니다. 새로 만들기로 구성합니다.'),
            ('ps_name1', '{!}{s1}'), ('ps_sum', '총 {reg1}명, 병종 {reg2}종'),
            ('ps_ok', '사용 가능'), ('ps_bad', '사용 불가: 모집도 주둔군도 안 되는 병종이 있습니다.'),
            ('ps_miss', '이 빌드에 없는 병종 {reg1}종은 빼고 읽었습니다.'),
            ('ps_cost', '모자란 인원 모집 예상 비용 {reg1} 디나르'),
            ('ps_ent', '{s1} {reg1}명'),
            ('ps_legend', '초록: 주둔군에 충분, 검정: 모집으로 채움, 갈색: 주둔군 일부만, 붉은색: 구할 수 없음'),
            ('ps_new', '새로 만들기'), ('ps_edit', '구성'), ('ps_copy', '복제'), ('ps_del', '삭제'), ('ps_back', '뒤로'), ('ps_apply', '적용'),
            ('ps_cf_del', '{s1} 프리셋을 지웁니다.'), ('ps_cf_del2', '모든 세이브에서 함께 쓰는 파일에서 지워집니다.'),
            ('ps_full', '빈 자리가 없습니다. 프리셋은 20개까지입니다.'), ('ps_need_sel', '먼저 프리셋을 고르십시오.'),
            ('ps_copied', '{reg1}번 자리에 복제했습니다.'), ('ps_deleted', '프리셋을 지웠습니다.'), ('ps_saved', '프리셋을 저장했습니다.'),
            ('ps_unusable', '이 프리셋은 지금 쓸 수 없습니다.'),
            ('ps_name', '이름:'), ('ps_name_note', '비우면 자동 이름'),
            ('ps_cand', '후보: 내 부대와 주둔군의 병종'), ('ps_cand_all', '후보: 모든 병종 (이름 검색)'),
            ('ps_crow', '{s1} (레벨 {reg1}, {reg2}명)'), ('ps_crow_all', '{s1} (레벨 {reg1})'), ('ps_cnone', '후보가 없습니다.'),
            ('ps_comp', '구성 {reg1}/{reg2}종'), ('ps_cname', '{!}{s1}'), ('ps_remove', '빼기'),
            ('ps_total', '총 {reg1}/{reg2}명'), ('ps_e_empty', '병종을 하나 이상 넣으십시오.'), ('ps_e_over', '총 인원이 한도를 넘습니다.'),
            ('ps_e_rows', '병종은 20종까지입니다.'),
            ('ps_save', '저장'), ('ps_cancel', '취소'),
            ('ps_applied', '기사단 순찰대 {reg1}에 프리셋을 적용했습니다. 기본 인원 {reg2}명'),
            ('ps_recruited', '기사단 순찰대 {reg1}: 모자란 인원 {reg2}명을 모집했습니다 ({reg3} 디나르).'),
            ('rp_50', '{reg1}일: 기사단 순찰대 {reg2}에 프리셋 적용, 기본 인원 {reg3}명'),
            ('rp_51', '{reg1}일: 기사단 순찰대 모집 {reg2}명, {reg3} 디나르')]
TEXT_OF.update(TEXTS_PS)
TITLE_ICON['ps_t1'] = 'preset'


def slot_ranges():
    """trp_oso_store_8의 슬롯 구간 [(이름, 시작, 끝(포함하지 않음))]."""
    return [('오버레이', 0, 80), ('확인 패널', CONFIRM_SLOTS[0], CONFIRM_SLOTS[1] + 1), ('상태', KIND, SRCH + 1), ('편집 중 구성', COMP, COMP + PW),
            ('줄 판정', SRC, SRC + NR), ('주둔군 인원', HAVE, HAVE + NR), ('1명 값', PRICE, PRICE + NR), ('OMCS 군대 프리셋', *OMCS_ZONE),
            ('후보 수', CN, CN + 1), ('후보 병종', CAND, CAND + CMAX), ('모집 범위 표시', P_OK, P_NB + 1), ('기사단 기사', P_K, P_L),
            ('원본 계열', P_L, P_L + 1 + P_LMAX), ('후보 인원', CCNT, CCNT + CMAX)]


def check_slot_ranges():
    """trp_oso_store_8의 슬롯 구간이 서로 겹치면 빌드를 멈춘다(tools/pctf/pctf_const.check_slot_ranges와 같은 방식)."""
    r = sorted(slot_ranges(), key=lambda x: x[1])
    for n, a, b in r:
        if not 0 <= a < b:
            raise PortError(f'프리셋 슬롯 구간이 비었거나 뒤집혔다: {n} {a}~{b - 1}')
    for (n1, a1, b1), (n2, a2, b2) in zip(r, r[1:]):
        if a2 < b1:
            raise PortError(f'프리셋 슬롯 구간 겹침(trp_oso_store_8): {n1} {a1}~{b1 - 1} / {n2} {a2}~{b2 - 1}')


def g(dst, slot, t=E):
    return [f'troop_get_slot {dst} {t} {slot}']


def s(slot, val, t=E):
    return [f'troop_set_slot {t} {slot} {val}']


def key(q, a, b, c=None):
    """키 문자열을 s28에(reg1~reg3을 쓴다)."""
    return [f'assign reg1 {a}', f'assign reg2 {b}', *([f'assign reg3 {c}'] if c is not None else []), f'str_store_string {KS} qstr_oso_{q}']


def troop_of(kind, dst):
    return [f'assign {dst} {PT[1]}', 'try_begin', f'eq {kind} 2', f'assign {dst} {PT[2]}', 'end_try']


def src(kind, idx, T, B):
    """자리 idx(0~19)면 그 프리셋, -1이면 편성 중 구성(trp_oso_store_8 200~)."""
    return ['try_begin', f'ge {idx} 0', *troop_of(kind, T), f'store_mul {B} {idx} {PW}', ELSE, f'assign {T} {E}', f'assign {B} {COMP}', 'end_try']


def pair(T, B, j, t, c, tmp):
    """(병종, 인원) j번째를 읽는다."""
    return [f'store_mul {tmp} {j} 2', f'val_add {tmp} {B}', f'val_add {tmp} 1', f'troop_get_slot {t} {T} {tmp}', f'val_add {tmp} 1', f'troop_get_slot {c} {T} {tmp}']


def put_pair(T, B, j, t, c, tmp):
    return [f'store_mul {tmp} {j} 2', f'val_add {tmp} {B}', f'val_add {tmp} 1', f'troop_set_slot {T} {tmp} {t}', f'val_add {tmp} 1', f'troop_set_slot {T} {tmp} {c}']


def scripts(cfg, n_trp):
    """스크립트 본문. cfg는 숫자 자리에 설정 변수가 든 사본, n_trp = 이 빌드의 병종 수."""
    check_slot_ranges()
    B = {}
    rc, od, op = cfg['recruit'], cfg['orders'], cfg['order_patrol']
    mk, ms, pm, nbp = rc['wage_mul_knight'], rc['wage_mul_sergeant'], op['recruit_mul'], od['noble_price']
    fname = ['str_store_string %d qstr_oso_ps_kfile' % FS]
    # 모집 범위 준비: 성채를 쓸 수 있으면 기사단 목록(소속 + 지부 + 개인 기사단)과 그 원본 계열(레벨 10 이상), 귀족 신병 병종
    B['oso_ps_prep'] = [*s(P_OK, 0), *s(P_K, 0), *s(P_L, 0), *s(P_NB, 0), 'call_script oso_validate 0',
                        'try_begin', 'eq reg0 0', *s(P_OK, 1), 'assign :l1 reg1', 'call_script oso_ord_list :l1', 'assign :l2 reg0', *s(P_K, ':l2'), 'assign :l15 0',
                        'try_for_range :l3 0 :l2', f'store_add :l4 :l3 {ORD_LIST}', f'troop_get_slot :l5 {S3} :l4', f'store_add :l4 :l3 {P_K + 1}', f'troop_set_slot {E} :l4 :l5',
                        'call_script oso_lines :l5', f'troop_get_slot :l11 {STORE} {LINE_SLOT}', 'val_mul :l11 2',
                        'try_for_range :l12 0 :l11', f'store_add :l13 :l12 {LINE_SLOT + 1}', f'troop_get_slot :l14 {STORE} :l13', '!troop_is_hero :l14',
                        'store_character_level :l6 :l14', 'ge :l6 10', f'!ge :l15 {P_LMAX}', f'store_add :l4 :l15 {P_L + 1}', f'troop_set_slot {E} :l4 :l14', 'val_add :l15 1', 'end_try',
                        'end_try', *s(P_L, ':l15'), 'call_script oso_nb_troop :l1', *s(P_NB, 'reg0'), 'end_try']
    # <병종> → reg0 1명 모집가(-1 = 모집 불가), reg1 모집 상한(-1 = 없음, 귀족 신병은 남은 인원). oso_ps_prep 뒤에 부른다
    B['oso_ps_price'] = ['store_script_param_1 :l0', 'assign :l8 -1', 'assign :l9 -1',
                         'try_begin', 'gt :l0 0', '!troop_is_hero :l0', 'call_script oso_troop_wage :l0', 'assign :l7 reg0', 'val_max :l7 1',
                         'try_begin', f'troop_slot_eq {E} {P_OK} 1', *g(':l2', P_K),
                         'try_for_range :l3 0 :l2', f'store_add :l4 :l3 {P_K + 1}', f'troop_get_slot :l5 {E} :l4', 'store_sub :l6 :l5 trp_dragon_knight', 'val_add :l6 trp_dragon_drake',
                         'try_begin', 'eq :l0 :l5', f'store_mul :l8 :l7 {mk}', ELSE, 'eq :l0 :l6', 'eq :l8 -1', f'store_mul :l8 :l7 {ms}', 'end_try', 'end_try',
                         'try_begin', 'eq :l8 -1', *g(':l2', P_L), 'try_for_range :l3 0 :l2', f'store_add :l4 :l3 {P_L + 1}', f'troop_get_slot :l5 {E} :l4', 'eq :l5 :l0',
                         f'store_mul :l8 :l7 {pm}', 'end_try', 'end_try',
                         'try_begin', 'eq :l8 -1', f'troop_slot_eq {E} {P_NB} :l0', f'assign :l8 {nbp}', 'assign :l9 oso_nb_pool', 'end_try',
                         'end_try',
                         'try_begin', 'eq :l8 -1', 'eq oso_ch_preset 1', f'store_mul :l8 :l7 {pm}', 'end_try',      # A138 치트: 모든 일반 병종을 모집으로
                         'end_try', 'assign reg0 :l8', 'assign reg1 :l9']
    # <종류> <자리(-1 = 편성 중 구성)> → reg0 1 사용 가능, reg1 총 인원, reg2 모자란 인원 모집 예상 비용, reg3 병종 수.
    # 예상 비용은 실제 모집과 같은 판정(최종 검수 OSX-C07): 순찰대(종류 1)는 치트 '비용 무료'(oso_ps_opfill), 군대(종류 2)는 치트 '비용, 유지비 면제'(omcs_ps_plan)면 0.
    # 줄 판정과 1명 값 칸(PRICE)은 치트와 상관없이 그대로 둔다.
    # 줄 j마다 판정 SRC+j(1 주둔군에 충분, 2 모집으로 채움, 3 주둔군 일부만, 0 구할 수 없음), 주둔군 건강 인원 HAVE+j, 1명 값 PRICE+j. oso_ps_prep 뒤에 부른다
    B['oso_ps_check'] = ['store_script_param :l0 1', 'store_script_param :l1 2', *src(':l0', ':l1', ':l2', ':l3'), 'troop_get_slot :l4 :l2 :l3',
                         'assign :l5 1', 'assign :l6 0', 'assign :l7 0', 'try_begin', 'eq :l4 0', 'assign :l5 0', 'end_try',
                         'try_for_range :l8 0 :l4', *pair(':l2', ':l3', ':l8', ':l10', ':l11', ':l9'), 'val_add :l6 :l11',
                         f'call_script oso_healthy {SH} :l10', 'assign :l12 reg0', f'store_add :l13 :l8 {HAVE}', f'troop_set_slot {E} :l13 :l12',
                         'call_script oso_ps_price :l10', 'assign :l14 reg0', 'assign :l18 reg1', f'store_add :l13 :l8 {PRICE}', f'troop_set_slot {E} :l13 :l14',
                         'store_sub :l16 :l11 :l12', 'assign :l17 0',
                         'try_begin', '!gt :l16 0', 'assign :l17 1',
                         ELSE, 'ge :l14 0', 'assign :l17 2', 'try_begin', 'ge :l18 0', 'val_min :l16 :l18', 'end_try',
                         'try_begin', 'eq :l0 1', 'eq oso_ch_free 1', 'assign :l14 0', ELSE, 'eq :l0 2', 'eq oso_ch_mfree 1', 'assign :l14 0', 'end_try',
                         'val_mul :l16 :l14', 'val_add :l7 :l16',
                         ELSE, 'gt :l12 0', 'assign :l17 3',
                         ELSE, 'assign :l5 0', 'end_try',
                         f'store_add :l13 :l8 {SRC}', f'troop_set_slot {E} :l13 :l17', 'end_try',
                         'assign reg0 :l5', 'assign reg1 :l6', 'assign reg2 :l7', 'assign reg3 :l4']
    # <종류>: 공용 파일을 세이브 안 사본으로 읽는다(이 빌드에 없거나 이름이 다른 병종은 빼고 그 수를 850 + 자리에)
    B['oso_ps_load'] = ['store_script_param_1 :l0', *troop_of(':l0', ':l2'),
                        f'try_for_range :l1 0 {NP}', f'store_mul :l3 :l1 {PW}', 'troop_set_slot :l2 :l3 0', f'store_add :l3 :l1 {MISS}', 'troop_set_slot :l2 :l3 0', 'end_try',
                        *fname, 'dict_create :l4', f'dict_load_file_json :l4 {FS}', 'dict_get_int :l5 :l4 qstr_oso_ps_kmagic 0',
                        'try_begin', f'eq :l5 {MAGIC}',
                        f'try_for_range :l1 0 {NP}', *key('ps_kn', ':l0', ':l1'), f'dict_get_int :l6 :l4 {KS} 0', f'val_clamp :l6 0 {NR + 1}', 'assign :l7 0', 'assign :l8 0',
                        f'store_mul :l3 :l1 {PW}', 'assign :l15 0',
                        'try_for_range :l9 0 :l6', *key('ps_kt', ':l0', ':l1', ':l9'), f'dict_get_int :l10 :l4 {KS} 0', *key('ps_kc', ':l0', ':l1', ':l9'), f'dict_get_int :l11 :l4 {KS} 0',
                        *key('ps_ka', ':l0', ':l1', ':l9'), f'str_clear {CS}', f'dict_get_str {CS} :l4 {KS}',
                        'assign :l12 0', 'try_begin', 'gt :l10 0', f'!ge :l10 {n_trp}', 'gt :l11 0', '!troop_is_hero :l10', f'str_store_troop_name {NS} :l10', f'str_equals {NS} {CS}',
                        'assign :l12 1', 'end_try',
                        'try_begin', 'eq :l12 1', 'eq :l0 1', f'val_min :l11 {LIM[1]}', ELSE, 'eq :l12 1', f'val_min :l11 {LIM[2]}', 'end_try',
                        'try_begin', 'eq :l12 1', *put_pair(':l2', ':l3', ':l7', ':l10', ':l11', ':l13'), 'val_add :l7 1', ELSE, 'val_add :l8 1', 'end_try', 'end_try',
                        'troop_set_slot :l2 :l3 :l7', f'store_add :l13 :l1 {MISS}', 'troop_set_slot :l2 :l13 :l8', 'end_try',
                        'end_try', 'dict_free :l4']
    # <종류> <자리> <이름: 0 그대로, 1 s26으로, 2 지움>: 사본의 그 자리를 공용 파일에 쓴다(다른 자리는 파일 그대로)
    B['oso_ps_write'] = ['store_script_param :l0 1', 'store_script_param :l1 2', 'store_script_param :l13 3', *troop_of(':l0', ':l2'), f'store_mul :l3 :l1 {PW}',
                         *fname, 'dict_create :l4', f'dict_load_file_json :l4 {FS}', 'dict_get_int :l5 :l4 qstr_oso_ps_kmagic 0',
                         'try_begin', f'!eq :l5 {MAGIC}', 'dict_free :l4', 'dict_create :l4', 'end_try',
                         f'dict_set_int :l4 qstr_oso_ps_kmagic {MAGIC}', 'troop_get_slot :l6 :l2 :l3', *key('ps_kn', ':l0', ':l1'), f'dict_set_int :l4 {KS} :l6',
                         'try_for_range :l7 0 :l6', *pair(':l2', ':l3', ':l7', ':l9', ':l10', ':l8'),
                         *key('ps_kt', ':l0', ':l1', ':l7'), f'dict_set_int :l4 {KS} :l9', *key('ps_kc', ':l0', ':l1', ':l7'), f'dict_set_int :l4 {KS} :l10',
                         f'str_store_troop_name {CS} :l9', *key('ps_ka', ':l0', ':l1', ':l7'), f'dict_set_str :l4 {KS} {CS}', 'end_try',
                         'try_begin', 'eq :l13 1', *key('ps_km', ':l0', ':l1'), f'dict_set_str :l4 {KS} {NS}',
                         ELSE, 'eq :l13 2', *key('ps_km', ':l0', ':l1'), f'str_clear {CS}', f'dict_set_str :l4 {KS} {CS}', 'end_try',
                         f'dict_save_json :l4 {FS}', 'dict_free :l4']
    # <종류> <자리> → s1 이름(없으면 자동 이름), reg0 1 = 사용자가 정한 이름
    B['oso_ps_name'] = ['store_script_param :l0 1', 'store_script_param :l1 2', 'str_clear 1', 'assign :l3 0',
                        *fname, 'dict_create :l4', f'dict_load_file_json :l4 {FS}', 'dict_get_int :l5 :l4 qstr_oso_ps_kmagic 0',
                        'try_begin', f'eq :l5 {MAGIC}', *key('ps_km', ':l0', ':l1'), f'dict_get_str 1 :l4 {KS}', 'end_try', 'dict_free :l4',
                        'try_begin', 'str_is_empty 1', 'store_add reg1 :l1 1', 'str_store_string 1 qstr_oso_ps_auto', ELSE, 'assign :l3 1', 'end_try', 'assign reg0 :l3']
    # 구성 후보(trp_oso_store_8 1000~): 내 부대 + 주둔군의 영웅 아닌 병종(레벨 높은 순, 인원 합). 치트면 모든 일반 병종(이름 검색)
    stores = [f'!eq :l1 {t}' for t in STORES]
    add_c = ['store_character_level :l10 :l1', 'assign :l11 :l0', 'assign :l12 1',
             'try_for_range :l13 0 :l0', 'eq :l12 1', 'store_sub :l14 :l0 :l13', 'val_sub :l14 1', f'store_add :l15 :l14 {CAND}', f'troop_get_slot :l16 {E} :l15',
             'store_character_level :l17 :l16',
             'try_begin', '!ge :l17 :l10', 'val_add :l15 1', f'troop_set_slot {E} :l15 :l16', f'store_add :l15 :l14 {CCNT}', f'troop_get_slot :l18 {E} :l15', 'val_add :l15 1',
             f'troop_set_slot {E} :l15 :l18', 'assign :l11 :l14', ELSE, 'assign :l12 0', 'end_try', 'end_try',
             f'store_add :l15 :l11 {CAND}', f'troop_set_slot {E} :l15 :l1', f'store_add :l15 :l11 {CCNT}', f'troop_set_slot {E} :l15 :l6', 'val_add :l0 1']
    B['oso_ps_cands'] = ['assign :l0 0',
                         'try_begin', 'eq oso_ch_preset 1', *g(':l9', SRCH), f'str_store_troop_name_plural {CS} {SRCH_T}',
                         f'try_for_range :l1 1 {n_trp}', f'!ge :l0 {CMAX}', '!troop_is_hero :l1', *stores, 'store_character_level :l2 :l1', 'ge :l2 1',
                         'assign :l3 1', 'try_begin', 'eq :l9 1', f'str_store_troop_name {NS} :l1', f'!str_contains {NS} {CS} 1', 'assign :l3 0', 'end_try', 'eq :l3 1',
                         f'store_add :l4 :l0 {CAND}', f'troop_set_slot {E} :l4 :l1', f'store_add :l4 :l0 {CCNT}', f'troop_set_slot {E} :l4 0', 'val_add :l0 1', 'end_try',
                         ELSE]
    for p in ('p_main_party', SH):
        B['oso_ps_cands'] += [f'party_get_num_companion_stacks :l4 {p}', 'try_for_range :l5 0 :l4', f'party_stack_get_troop_id :l1 {p} :l5', '!troop_is_hero :l1',
                              f'party_stack_get_size :l6 {p} :l5', 'assign :l7 -1',
                              'try_for_range :l8 0 :l0', f'store_add :l9 :l8 {CAND}', f'troop_slot_eq {E} :l9 :l1', 'assign :l7 :l8', 'end_try',
                              'try_begin', 'ge :l7 0', f'store_add :l9 :l7 {CCNT}', f'troop_get_slot :l3 {E} :l9', 'val_add :l3 :l6', f'troop_set_slot {E} :l9 :l3',
                              ELSE, f'!ge :l0 {CMAX}', *add_c, 'end_try', 'end_try']
    B['oso_ps_cands'] += ['end_try', *s(CN, ':l0')]
    # <병종> <인원>: 편성 중 구성에 더한다(있으면 인원만) → reg0 1 더함, 0 병종 수가 가득
    B['oso_ps_add'] = ['store_script_param :l0 1', 'store_script_param :l1 2', *g(':l2', COMP), *g(':l9', KIND), f'assign :l10 {LIM[1]}',
                       'try_begin', 'eq :l9 2', f'assign :l10 {LIM[2]}', 'end_try', 'assign :l3 -1',
                       'try_for_range :l4 0 :l2', *pair(E, COMP, ':l4', ':l5', ':l6', ':l7'), 'eq :l5 :l0', 'assign :l3 :l4', 'end_try',
                       'assign reg0 1',
                       'try_begin', 'ge :l3 0', *pair(E, COMP, ':l3', ':l5', ':l6', ':l7'), 'val_add :l6 :l1', 'val_min :l6 :l10', *put_pair(E, COMP, ':l3', ':l5', ':l6', ':l7'),
                       ELSE, f'!ge :l2 {NR}', 'val_min :l1 :l10', *put_pair(E, COMP, ':l2', ':l0', ':l1', ':l7'), 'val_add :l2 1', *s(COMP, ':l2'),
                       ELSE, 'assign reg0 0', 'end_try']
    # <종류> <쓰임: 0 관리, 1 고르기> <대상: 순찰대 번호 또는 지휘관>: 공용 파일을 읽고 목록 화면을 연다
    B['oso_ps_open'] = ['store_script_param :l0 1', 'store_script_param :l1 2', 'store_script_param :l2 3', *s(KIND, ':l0'), *s(MODE, ':l1'), *s(TGT, ':l2'),
                        *s(SEL, -1), *s(PAGE, 0), 'assign oso_confirm 0', 'call_script oso_ps_load :l0', f'start_presentation {PRESETS}']
    # <종류> <자리>: 구성 화면을 연다(자리의 구성·이름을 편집 사본으로)
    B['oso_ps_edit'] = ['store_script_param :l0 1', 'store_script_param :l1 2', *s(EIDX, ':l1'), *s(CPAGE, 0), *s(RPAGE, 0), *s(SRCH, 0), *troop_of(':l0', ':l2'),
                        f'store_mul :l3 :l1 {PW}', f'try_for_range :l4 0 {PW}', 'store_add :l5 :l3 :l4', 'troop_get_slot :l6 :l2 :l5', f'store_add :l5 :l4 {COMP}', f'troop_set_slot {E} :l5 :l6', 'end_try',
                        'troop_get_slot :l6 :l2 :l3', 'try_begin', 'gt :l6 0', 'call_script oso_ps_name :l0 :l1', 'eq reg0 1', ELSE, 'str_clear 1', 'end_try',
                        f'troop_set_plural_name {E} 1', 'str_clear 1', f'troop_set_plural_name {SRCH_T} 1', 'call_script oso_ps_cands', f'start_presentation {PEDIT}']
    # <순찰대 번호> <자리>: 순찰대 프리셋을 그 순찰대의 기본 인원으로 복사(A136). 요새 옆에 있으면 바로 맞춘다
    rsb = lambda k, dst: [f'store_mul {dst} {k} {RS_W}', f'val_add {dst} {RS_BASE}']  # noqa: E731
    opb = lambda k, dst: [f'store_mul {dst} {k} {OP_W}', f'val_add {dst} {OP_BASE}']  # noqa: E731
    B['oso_ps_apply_op'] = ['store_script_param :l0 1', 'store_script_param :l1 2', f'store_mul :l2 :l1 {PW}', f'troop_get_slot :l3 {PT[1]} :l2',
                            'try_begin', 'gt :l3 0', *rsb(':l0', ':l4'), f'val_min :l3 {RS_MAX}', f'troop_set_slot {OPS} :l4 :l3', 'assign :l5 0',
                            'try_for_range :l6 0 :l3', *pair(PT[1], ':l2', ':l6', ':l7', ':l8', ':l9'), f'store_sub :l10 {RS_TOTAL} :l5', 'val_min :l8 :l10',
                            *put_pair(OPS, ':l4', ':l6', ':l7', ':l8', ':l9'), 'val_add :l5 :l8', 'end_try',
                            *opb(':l0', ':l11'), f'store_add :l12 :l11 {F_SIZE}', f'troop_set_slot {OPS} :l12 :l5', f'store_add :l12 :l11 {F_PRESET}', f'troop_set_slot {OPS} :l12 1',
                            'store_add :l13 :l0 1', f'call_script oso_log {LOG_KINDS["op_preset"]} 0 :l13 :l5',
                            'store_add reg1 :l0 1', 'assign reg2 :l5', f'display_message qstr_oso_ps_applied {NOTE_NEWS}',
                            f'store_add :l12 :l11 {F_PARTY}', f'troop_get_slot :l14 {OPS} :l12',
                            'try_begin', 'gt :l14 0', 'party_is_active :l14', f'store_distance_to_party_from_party :l15 :l14 {SH}', f'!ge :l15 {OP_ARRIVE}', 'call_script oso_op_near :l0', 'end_try',
                            'end_try']
    # 프리셋 순찰대의 모자란 인원 모집(6절). <번호> <파티(0 = 없음)> <실행: 0 세기만, 1 모집> → reg0 인원, reg1 비용.
    # 병종마다 기본 인원 - 파티 인원 - (세기만이면) 주둔군 건강 인원을 모집 가능하면 기사단 자금 한도 안에서. 비용 무료 치트면 0
    fill = lambda do: ['store_script_param :l0 1', 'store_script_param :l1 2', 'assign :l20 0', 'assign :l21 0', *opb(':l0', ':l2'),  # noqa: E731
                       f'store_add :l3 :l2 {F_PRESET}', f'troop_get_slot :l3 {OPS} :l3',
                       'try_begin', 'eq :l3 1', 'call_script oso_ps_prep', 'assign :l22 oso_funds', 'assign :l23 oso_nb_pool', *rsb(':l0', ':l4'), f'troop_get_slot :l5 {OPS} :l4',
                       'try_for_range :l6 0 :l5', *pair(OPS, ':l4', ':l6', ':l7', ':l8', ':l9'),
                       'try_begin', 'gt :l1 0', 'call_script oso_healthy :l1 :l7', 'val_sub :l8 reg0', 'call_script oso_wounded :l1 :l7', 'val_sub :l8 reg0', 'end_try',
                       *([] if do else [f'call_script oso_healthy {SH} :l7', 'val_sub :l8 reg0']),
                       'gt :l8 0', 'call_script oso_ps_price :l7', 'assign :l10 reg0', 'assign :l11 reg1', 'ge :l10 0',
                       'try_begin', 'eq oso_ch_free 1', 'assign :l10 0', 'end_try',
                       'try_begin', f'troop_slot_eq {E} {P_NB} :l7', 'ge :l11 0', 'val_min :l8 :l23', 'end_try',
                       'try_begin', 'gt :l10 0', 'store_div :l12 :l22 :l10', 'val_min :l8 :l12', 'end_try',
                       'gt :l8 0', 'store_mul :l13 :l8 :l10', 'val_sub :l22 :l13', 'val_add :l20 :l8', 'val_add :l21 :l13',
                       'try_begin', f'troop_slot_eq {E} {P_NB} :l7', 'ge :l11 0', 'val_sub :l23 :l8', 'end_try',
                       *(['party_add_members :l1 :l7 :l8'] if do else []), 'end_try',
                       *(['try_begin', 'gt :l20 0', 'assign oso_funds :l22', 'val_add oso_wk_out :l21', 'assign oso_nb_pool :l23',
                          f'call_script oso_log {LOG_KINDS["op_recruit"]} 0 :l20 :l21',
                          'store_add reg1 :l0 1', 'assign reg2 :l20', 'assign reg3 :l21', 'display_message qstr_oso_ps_recruited 4474111', 'end_try'] if do else []),
                       'end_try', 'assign reg0 :l20', 'assign reg1 :l21']
    B['oso_ps_opcan'] = fill(False)
    B['oso_ps_opfill'] = fill(True)
    # 17단계(OMCS)가 바꾼다: <1 군대에 적용(지휘관, 자리) | 2 군대 화면으로 돌아가기 | 3 군사 예산 → reg0>
    B['oso_ps_ext'] = ['store_script_param_1 :l0', 'assign reg0 0', 'try_begin', 'eq :l0 2', f'start_presentation {HQ}', 'end_try']
    return B


def presentations(mesh, text, place):
    """목록 화면과 구성 화면: {이름: (load, run, event)}."""
    keepE = lambda slot: [f'troop_set_slot {E} {slot} reg20']  # noqa: E731
    _, _, tbutton, gbutton, panel, _, ptext = ui_kit(mesh, text, place, keepE)
    ok_s, cancel_s = CONFIRM_SLOTS
    red = [f'overlay_set_color reg20 {RED}']

    def on(slot, acts):
        return [f'troop_get_slot :l2 {E} {slot}', 'try_begin', '!eq :l2 -1', 'eq :l0 :l2', *acts, 'end_try']

    def code_color(j):
        return [f'store_add :l60 {j} {SRC}', f'troop_get_slot :l60 {E} :l60', *[x for c, col in CODE_COLORS for x in ('try_begin', f'eq :l60 {c}', f'overlay_set_color reg20 {col}', 'end_try')]]

    PAGE_Y = 608        # DSN-01: 왼쪽 목록의 쪽 줄(이전·쪽·다음)은 목록 바탕 위 머리줄. 알림 구역(x 20~360, y 85~190) 밖
    HEAD_Y = 642        # 수정 지시서 7 DSN-48: 쪽 줄을 2 올려(앞 606) 버튼 아래 끝(603)과 목록 판 위 끝(598) 사이 5. 그 위 머리 줄(자금·후보·이름, 입력칸은 HEAD_Y - 1)도 같은 만큼 올려(앞 640) 버튼 위 끝(639)과의 사이를 그대로 둔다
    clear = ['presentation_set_duration 999999', 'set_fixed_point_multiplier 1000', *[f'troop_set_slot {E} {k} -1' for k in range(80)], *s(ok_s, -1), *s(cancel_s, -1)]
    # ---- 목록
    me = f'start_presentation {PRESETS}'
    back = ['try_begin', 'eq :l30 2', 'call_script oso_ps_ext 2', ELSE, 'eq :l31 1', f'start_presentation {OPATROL}', ELSE, f'start_presentation {HQ}', 'end_try']
    st = [*g(':l30', KIND), *g(':l31', MODE), *g(':l32', TGT), *g(':l33', SEL), *g(':l34', PAGE), 'val_clamp :l34 0 2']
    # F04 현재 쪽의 ID만 상세와 실행 대상으로 허용한다. 70~74는 이 화면을 그릴 때만 쓴다.
    st += [f'store_mul :l55 :l34 {ROWS}', f'store_add :l56 :l55 {ROWS}',
           'try_begin', '!is_between :l33 :l55 :l56', 'assign :l33 -1', 'end_try']
    drawn = tuple((70 + i, f':l{30 + i}') for i in range(5))
    remember = [op for slot, value in drawn for op in s(slot, value)]
    verify = ['try_begin', *[f'troop_slot_eq {E} {slot} {value}' for slot, value in drawn],
              ELSE, 'assign :l33 -1', *s(SEL, -1), 'end_try']
    name_of = lambda idx: ['str_clear 1', 'try_begin', f'eq :l41 {MAGIC}', *key('ps_km', ':l30', idx), f'dict_get_str 1 :l40 {KS}', 'end_try',  # noqa: E731
                           'try_begin', 'str_is_empty 1', f'store_add reg1 {idx} 1', 'str_store_string 1 qstr_oso_ps_auto', 'end_try']
    ld = [*clear, *st, *s(SEL, ':l33'),
          'try_begin', '!ge :l33 0', 'assign oso_confirm 0', 'end_try',
          *remember, *troop_of(':l30', ':l35'), *frame(mesh, place, 'preset', foot=True),
          'try_begin', 'eq :l30 2', *text('ps_t2', 500, 690, TF_CENTER | TF_OUTLINE), ELSE, *text('ps_t1', 500, 690, TF_CENTER | TF_OUTLINE), 'end_try',
          'try_begin', 'eq :l30 2', 'call_script oso_ps_ext 3', 'assign reg1 reg0', *text('ps_budget', 60, HEAD_Y), ELSE, 'assign reg1 oso_funds', *text('hq_funds', 60, HEAD_Y), 'end_try',
          'try_begin', 'eq :l31 1', 'try_begin', 'eq :l30 2', *text('ps_pick2', 695, 610, TF_CENTER), ELSE, 'store_add reg1 :l32 1', *text('ps_pick1', 695, 610, TF_CENTER), 'end_try',
          *size(900), *color(MUTED), 'end_try',
          'try_begin', 'eq oso_confirm 0',
          *list_well(mesh, place, 's', 560, ROWS, 40), *card(mesh, place, 440, 100, 510, 500),
          'call_script oso_ps_prep', *['str_store_string %d qstr_oso_ps_kfile' % FS], 'dict_create :l40', f'dict_load_file_json :l40 {FS}', 'dict_get_int :l41 :l40 qstr_oso_ps_kmagic 0',
          f'store_mul :l36 :l34 {ROWS}']
    for r in range(ROWS):
        y = 560 - 40 * r
        ld += [f'store_add :l37 :l36 {r}', 'call_script oso_ps_check :l30 :l37', 'assign :l42 reg0', 'assign :l43 reg1', 'assign :l44 reg3', *name_of(':l37'),
               *row_button(mesh, place, 's', y, ['eq :l33 :l37']), *keepE(r), 'store_add reg1 :l37 1', 'assign reg2 :l43',
               'try_begin', 'eq :l44 0', *text('ps_row_empty', ROW_CX['s'], y, TF_CENTER), *color(MUTED),
               ELSE, 'eq :l42 1', *text('ps_row', ROW_CX['s'], y, TF_CENTER), ELSE, *text('ps_row_bad', ROW_CX['s'], y, TF_CENTER), *color(MUTED), 'end_try', *size(800),      # DSN-32: 쓸 수 없는 줄은 빈 자리 줄과 같은 흐린 색(붉은 글자는 고른 것과 위험 버튼에만)
               'try_begin', 'eq :l33 :l37', f'overlay_set_color reg20 {ROW_SEL}', 'end_try']
    ld += ['store_add reg1 :l34 1', 'assign reg2 2', *text('ps_page', 237, PAGE_Y, TF_CENTER), *size(860),
           'try_begin', 'gt :l34 0', *tbutton('ps_prev', 60, PAGE_Y, 20, 96), 'end_try', 'try_begin', 'eq :l34 0', *tbutton('ps_next', 319, PAGE_Y, 21, 96), 'end_try',
           # 고른 프리셋 카드
           'try_begin', 'ge :l33 0', 'call_script oso_ps_check :l30 :l33', 'assign :l42 reg0', 'assign :l43 reg1', 'assign :l45 reg2', 'assign :l44 reg3',
           'try_begin', 'gt :l44 0', *name_of(':l33'), *text('ps_name1', 460, 566),
           'assign reg1 :l43', 'assign reg2 :l44', *text('ps_sum', 460, 536), *size(900),
           'try_begin', 'eq :l42 1', *text('ps_ok', 460, 508), *color(GREEN), ELSE, *text('ps_bad', 460, 508), *red, 'end_try', *size(860),
           'assign reg1 :l45', *text('ps_cost', 460, 480), *size(860), *color(MUTED),
           f'store_add :l46 :l33 {MISS}', 'troop_get_slot reg1 :l35 :l46', 'try_begin', 'gt reg1 0', *text('ps_miss', 460, 452), *size(800), *red, 'end_try',
           f'store_mul :l47 :l33 {PW}']
    for j in range(NR):
        x, y = 460 + 245 * (j // 10), 420 - 28 * (j % 10)
        ld += ['try_begin', f'gt :l44 {j}', *pair(':l35', ':l47', j, ':l48', ':l49', ':l50'), 'str_store_troop_name 1 :l48', 'assign reg1 :l49',
               *text('ps_ent', x, y), *size(800), *code_color(j), 'end_try']
    ld += [*text('ps_legend', 460, 120), *size(800), *color(MUTED),
           ELSE, *text('ps_sel_empty', 695, 360, TF_CENTER), *size(900), *color(MUTED), 'end_try',
           ELSE, *text('ps_sel_none', 695, 360, TF_CENTER), *size(900), *color(MUTED), 'end_try',
           'dict_free :l40',
           # 아래 버튼
           'try_begin', 'eq :l31 1',
           *icon(mesh, place, 'check', 140, 27, 36), *gbutton('ps_apply', 260, 24, 27, 190, 42),
           *icon(mesh, place, 'edit', 380, 27, 36), *gbutton('ps_edit', 500, 24, 22, 190, 42), *gbutton('ps_back', 740, 24, 24, 190, 42),
           ELSE,
           # DSN-14: 아이콘(너비 23.8)은 자기 버튼 왼쪽 7, 앞 버튼과 16. 버튼 사이는 모두 47. 짧은 문구 버튼 셋만 폭 110으로 줄인다
           *icon(mesh, place, 'add', 62, 27, 34), *gbutton('ps_new', 175, 24, 23, 164, 42),
           *icon(mesh, place, 'edit', 273, 27, 34), *gbutton('ps_edit', 359, 24, 22, 110, 42),
           *icon(mesh, place, 'copy', 430, 27, 34), *gbutton('ps_copy', 516, 24, 25, 110, 42),
           *icon(mesh, place, 'remove', 587, 27, 34, RED), *gbutton('ps_del', 673, 24, 26, 110, 42), *color(0x610808),
           # DSN-21d: 본부에서 바로 여는 관리 모드의 복귀 버튼은 목적지 이름(순찰대 프리셋 = 본부로, 군대 프리셋 = 지휘 본부로). 고르기 모드는 뒤로 그대로
           'try_begin', 'eq :l30 2', *gbutton('op_sel', 857, 24, 24, 164, 42), ELSE, *gbutton('to_hq', 857, 24, 24, 164, 42), 'end_try', 'end_try',
           ELSE, 'call_script oso_ps_name :l30 :l33', *panel([*ptext('ps_cf_del'), *ptext('ps_cf_del2', 500, POPUP_TEXT_Y - 40)]), 'end_try']
    run = ['try_begin', 'key_clicked 1', *st, 'try_begin', 'gt oso_confirm 0', 'assign oso_confirm 0', me, ELSE, *back, 'end_try', 'end_try']
    empty_slot = ['assign :l50 -1', f'try_for_range :l51 0 {NP}', 'eq :l50 -1', f'store_mul :l52 :l51 {PW}', 'troop_slot_eq :l35 :l52 0', 'assign :l50 :l51', 'end_try']
    has_sel = ['assign :l53 0', 'try_begin', 'ge :l33 0', f'store_mul :l52 :l33 {PW}', 'troop_get_slot :l54 :l35 :l52', 'gt :l54 0', 'assign :l53 1', 'end_try']
    need = lambda acts: [*has_sel, 'try_begin', 'eq :l53 1', *acts, ELSE, f'display_message qstr_oso_ps_need_sel {NOTE_BAD}', 'end_try']  # noqa: E731
    ev = ['store_trigger_param_1 :l0', *st, *verify, *troop_of(':l30', ':l35'),
          'try_begin', 'eq oso_confirm 0',
          *[x for r in range(ROWS) for x in on(r, [f'store_mul :l3 :l34 {ROWS}', f'val_add :l3 {r}', *s(SEL, ':l3'), me])],
          *on(20, [*s(SEL, -1), *s(PAGE, 0), me]), *on(21, [*s(SEL, -1), *s(PAGE, 1), me]),
          *on(22, ['try_begin', 'ge :l33 0', 'call_script oso_ps_edit :l30 :l33', ELSE, f'display_message qstr_oso_ps_need_sel {NOTE_BAD}', 'end_try']),
          *on(23, [*empty_slot, 'try_begin', 'ge :l50 0', *s(SEL, ':l50'), 'call_script oso_ps_edit :l30 :l50', ELSE, f'display_message qstr_oso_ps_full {NOTE_BAD}', 'end_try']),
          *on(24, back),
          *on(25, need([*empty_slot, 'try_begin', 'ge :l50 0', f'store_mul :l52 :l33 {PW}', f'store_mul :l55 :l50 {PW}',
                        f'try_for_range :l56 0 {PW}', 'store_add :l57 :l52 :l56', 'troop_get_slot :l58 :l35 :l57', 'store_add :l57 :l55 :l56', 'troop_set_slot :l35 :l57 :l58', 'end_try',
                        'call_script oso_ps_name :l30 :l33', f'str_store_string_reg {NS} 1', 'assign :l59 2', 'try_begin', 'eq reg0 1', 'assign :l59 1', 'end_try',
                        'call_script oso_ps_write :l30 :l50 :l59', *s(SEL, ':l50'), f'store_div :l57 :l50 {ROWS}', *s(PAGE, ':l57'),
                        'store_add reg1 :l50 1', f'display_message qstr_oso_ps_copied {NOTE_NEWS}', me,
                        ELSE, f'display_message qstr_oso_ps_full {NOTE_BAD}', 'end_try'])),
          *on(26, need([f'assign oso_confirm {CF_DEL}', me])),
          *on(27, need(['call_script oso_ps_prep', 'call_script oso_ps_check :l30 :l33',
                        'try_begin', 'eq reg0 1',
                        'try_begin', 'eq :l30 2', 'call_script oso_ps_ext 1 :l32 :l33', 'call_script oso_ps_ext 2', ELSE, 'call_script oso_ps_apply_op :l32 :l33', f'start_presentation {OPATROL}', 'end_try',
                        ELSE, f'display_message qstr_oso_ps_unusable {NOTE_BAD}', 'end_try'])),
          ELSE,
          *on(ok_s, ['try_begin', f'eq oso_confirm {CF_DEL}', 'ge :l33 0', f'store_mul :l52 :l33 {PW}', 'troop_set_slot :l35 :l52 0', f'store_add :l52 :l33 {MISS}', 'troop_set_slot :l35 :l52 0',
                     'call_script oso_ps_write :l30 :l33 2', f'display_message qstr_oso_ps_deleted {NOTE_NEWS}', 'end_try', 'assign oso_confirm 0', me]),
          *on(cancel_s, ['assign oso_confirm 0', me]),
          'end_try']
    out = {PRESETS: (ld, run, ev)}

    # ---- 구성
    me2 = f'start_presentation {PEDIT}'
    st2 = [*g(':l30', KIND), *g(':l31', CPAGE), *g(':l32', RPAGE), *g(':l33', CN), *g(':l34', COMP), f'assign :l35 {LIM[1]}', 'try_begin', 'eq :l30 2', f'assign :l35 {LIM[2]}', 'end_try',
           f'store_add :l36 :l33 {ROWS - 1}', f'val_div :l36 {ROWS}', 'val_max :l36 1', 'store_sub :l37 :l36 1', 'val_clamp :l31 0 :l36', 'val_min :l31 :l37',
           f'store_add :l38 :l34 {ROWS - 1}', f'val_div :l38 {ROWS}', 'val_max :l38 1', 'store_sub :l39 :l38 1', 'val_clamp :l32 0 :l38', 'val_min :l32 :l39']
    ld2 = [*clear, *st2, *s(CPAGE, ':l31'), *s(RPAGE, ':l32'), *frame(mesh, place, 'preset', foot=True),
           'try_begin', 'eq :l30 2', *text('ps_et2', 500, 690, TF_CENTER | TF_OUTLINE), ELSE, *text('ps_et1', 500, 690, TF_CENTER | TF_OUTLINE), 'end_try',
           *list_well(mesh, place, 's', 560, ROWS, 40), *card(mesh, place, 456, 136, 494, 438),
           *text('ps_name', 470, HEAD_Y), 'create_simple_text_box_overlay reg20', 'position_set_x 1 250', 'position_set_y 1 1000', 'overlay_set_size reg20 1', *place(530, HEAD_Y - 1), *keepE(0),
           f'str_store_troop_name_plural 1 {E}', 'overlay_set_text reg20 1',
           *text('ps_name_note', 790, HEAD_Y), *size(860), *color(MUTED),
           'try_begin', 'eq oso_ch_preset 1', *text('ps_cand_all', 60, HEAD_Y), *size(860),
           'create_simple_text_box_overlay reg20', 'position_set_x 1 120', 'position_set_y 1 1000', 'overlay_set_size reg20 1', *place(310, HEAD_Y - 1), *keepE(1),
           f'str_store_troop_name_plural 1 {SRCH_T}', 'overlay_set_text reg20 1',
           ELSE, *text('ps_cand', 60, HEAD_Y), *size(860), 'end_try',
           'try_begin', 'eq :l33 0', *text('ps_cnone', ROW_CX['s'], 380, TF_CENTER), *color(WELL_TEXT), 'end_try',
           f'store_mul :l40 :l31 {ROWS}']
    for r in range(ROWS):
        y = 560 - 40 * r
        ld2 += ['try_begin', f'store_add :l41 :l40 {r}', 'gt :l33 :l41', f'store_add :l42 :l41 {CAND}', f'troop_get_slot :l43 {E} :l42', f'store_add :l42 :l41 {CCNT}',
                f'troop_get_slot reg2 {E} :l42', 'str_store_troop_name 1 :l43', 'store_character_level reg1 :l43',
                *row_button(mesh, place, 's', y, ['eq 0 1']), *keepE(2 + r),
                'try_begin', 'eq oso_ch_preset 1', *text('ps_crow_all', ROW_CX['s'], y, TF_CENTER), ELSE, *text('ps_crow', ROW_CX['s'], y, TF_CENTER), 'end_try', *size(800), 'end_try']
    ld2 += ['store_add reg1 :l31 1', 'assign reg2 :l36', *text('ps_page', 237, PAGE_Y, TF_CENTER), *size(860),
            'try_begin', 'gt :l31 0', *tbutton('ps_prev', 60, PAGE_Y, 12, 96), 'end_try', 'try_begin', '!ge :l31 :l37', *tbutton('ps_next', 319, PAGE_Y, 13, 96), 'end_try',
            'call_script oso_ps_prep', 'call_script oso_ps_check :l30 -1', 'assign :l44 reg0', 'assign :l45 reg1', 'assign reg1 :l34', f'assign reg2 {NR}', *text('ps_comp', 470, 604), *size(900),
            f'store_mul :l46 :l32 {ROWS}']      # 숫자 상자 상한은 두 종류의 큰 한도, 이벤트에서 종류 한도로 자름
    for r in range(ROWS):
        y = 536 - 36 * r      # DSN-10: 첫 줄 버튼 위 끝(y + 31 = 567)과 구성 상자 위 경계(574) 사이 7
        ld2 += ['try_begin', f'store_add :l47 :l46 {r}', 'gt :l34 :l47', *pair(E, COMP, ':l47', ':l48', ':l49', ':l50'), 'str_store_troop_name 1 :l48',
                *text('ps_cname', 470, y), *size(800), *code_color(':l47'),
                f'create_number_box_overlay reg20 0 {LIM[2] + 1}', *place(740, y), *keepE(14 + r), 'overlay_set_val reg20 :l49',
                *tbutton('ps_remove', 846, y, 24 + r, 90), 'end_try']
    # 수정 지시서 7 DSN-49: 오른쪽 쪽 줄은 구성 상자(x 456~950)의 가로 가운데 703 기준(앞 640). 이전·다음은 그 좌우 같은 거리(버튼 가운데 581·825). 총 인원 글은 옆의 구성 n/20종과 같은 크기(900)
    ld2 += ['store_add reg1 :l32 1', 'assign reg2 :l38', *text('ps_page', 703, 150, TF_CENTER), *size(860),
            'try_begin', 'gt :l32 0', *tbutton('ps_prev', 533, 150, 34, 96), 'end_try', 'try_begin', '!ge :l32 :l39', *tbutton('ps_next', 777, 150, 35, 96), 'end_try',
            'assign reg1 :l45', 'assign reg2 :l35', *text('ps_total', 640, 604), *size(900),
            'try_begin', 'eq :l34 0', *text('ps_e_empty', 470, 100), *red,
            ELSE, 'gt :l45 :l35', *text('ps_e_over', 470, 100), *red,
            ELSE, 'eq :l44 1', *text('ps_ok', 470, 100), *color(GREEN),
            ELSE, *text('ps_bad', 470, 100), *red, 'end_try', *size(860),
            *icon(mesh, place, 'save', 258, 27, 36), *gbutton('ps_save', 380, 24, 36, 190, 42), *gbutton('ps_cancel', 620, 24, 37, 190, 42)]
    back2 = [f'start_presentation {PRESETS}']
    run2 = ['try_begin', 'key_clicked 1', *back2, 'end_try']
    shift = ['try_for_range :l5 :l3 :l34', 'store_add :l6 :l5 1', *pair(E, COMP, ':l6', ':l7', ':l8', ':l9'), *put_pair(E, COMP, ':l5', ':l7', ':l8', ':l9'), 'end_try',
             'val_sub :l34 1', *s(COMP, ':l34')]      # :l3 줄을 지운다(뒤를 당긴다)
    ev2 = ['store_trigger_param_1 :l0', 'store_trigger_param_2 :l1', *st2,
           *on(0, [f'troop_set_plural_name {E} 0']),
           *on(1, [f'troop_set_plural_name {SRCH_T} 0', 'assign :l3 1', 'try_begin', 'str_is_empty 0', 'assign :l3 0', 'end_try', *s(SRCH, ':l3'), *s(CPAGE, 0),
                   'call_script oso_ps_cands', me2]),
           *[x for r in range(ROWS) for x in on(2 + r, [f'store_mul :l3 :l31 {ROWS}', f'val_add :l3 {r + CAND}', f'troop_get_slot :l4 {E} :l3',
                                                       'call_script oso_ps_add :l4 1', 'try_begin', 'eq reg0 0', f'display_message qstr_oso_ps_e_rows {NOTE_BAD}', 'end_try',
                                                       *g(':l34', COMP), f'store_sub :l5 :l34 1', f'val_div :l5 {ROWS}', *s(RPAGE, ':l5'), me2])],
           *on(12, ['val_sub :l31 1', *s(CPAGE, ':l31'), me2]), *on(13, ['val_add :l31 1', *s(CPAGE, ':l31'), me2]),
           *[x for r in range(ROWS) for x in on(14 + r, [f'store_mul :l3 :l32 {ROWS}', f'val_add :l3 {r}', 'store_add :l4 :l35 1', 'val_clamp :l1 0 :l4',
                                                        'try_begin', 'gt :l1 0', *pair(E, COMP, ':l3', ':l7', ':l8', ':l9'), *put_pair(E, COMP, ':l3', ':l7', ':l1', ':l9'),
                                                        ELSE, *shift, 'end_try', me2])],
           *[x for r in range(ROWS) for x in on(24 + r, [f'store_mul :l3 :l32 {ROWS}', f'val_add :l3 {r}', *shift, me2])],
           *on(34, ['val_sub :l32 1', *s(RPAGE, ':l32'), me2]), *on(35, ['val_add :l32 1', *s(RPAGE, ':l32'), me2]),
           *on(36, ['call_script oso_ps_prep', 'call_script oso_ps_check :l30 -1',
                    'try_begin', 'eq :l34 0', f'display_message qstr_oso_ps_e_empty {NOTE_BAD}',
                    ELSE, 'gt reg1 :l35', f'display_message qstr_oso_ps_e_over {NOTE_BAD}',
                    ELSE, *g(':l3', EIDX), *troop_of(':l30', ':l4'), f'store_mul :l5 :l3 {PW}',
                    f'try_for_range :l6 0 {PW}', f'store_add :l7 :l6 {COMP}', f'troop_get_slot :l8 {E} :l7', 'store_add :l7 :l5 :l6', 'troop_set_slot :l4 :l7 :l8', 'end_try',
                    f'store_add :l7 :l3 {MISS}', 'troop_set_slot :l4 :l7 0',
                    f'str_store_troop_name_plural {NS} {E}', 'assign :l9 1', 'try_begin', f'str_is_empty {NS}', 'assign :l9 2', 'end_try',
                    'call_script oso_ps_write :l30 :l3 :l9', *s(SEL, ':l3'), f'store_div :l7 :l3 {ROWS}', *s(PAGE, ':l7'),
                    f'display_message qstr_oso_ps_saved {NOTE_NEWS}', *back2, 'end_try']),
           *on(37, back2)]
    out[PEDIT] = (ld2, run2, ev2)
    return out
