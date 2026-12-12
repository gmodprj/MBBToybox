"""OSO_23 군대 프리셋(OMCS, 17단계 쪽). docs/oso/OSO_23_PRESETS.md 7절, 결정 A134~A136.

프리셋 목록·구성 화면과 공용 파일은 16단계(oso_preset.py)에 있다. 여기서는
- 편성 초안에 프리셋 편성 사본을 두고(trp_oso_store_8 400~, 초안처럼 군대마다 저장·읽기),
- omcs_plan·omcs_fill이 프리셋 편성이면 병종 단위로 계산·실행하게 가르고,
- oso_ps_ext(군대에 적용·돌아가기·예산)를 OMCS 것으로 바꾼다.

슬롯
- 군대마다 저장: trp_oso_store_9 41 x 지휘관(0~29), trp_oso_store_10 41 x (지휘관 - 30): 병종 수, (병종, 인원) 20쌍. 병종 수 0 = 자동 편성.
- 초안(trp_oso_store_8): 400 병종 수, 401~440 쌍, 441 편성 화면의 병종 쪽.
- 계산 결과(병종 줄 j): 450 목표, 470 현재, 490 주둔군에서, 510 모집, 530 요새로, 550 1명 값(-1 모집 불가), 570 판정(1 충분, 2 모집, 3 주둔군 일부만, 0 불가), 590 귀족 신병이면 1.
"""
import oso_preset as PS
import omcs_core as C
import omcs_army as A

ELSE, SH = C.ELSE, C.SH
E = PS.E
ST, HALF, W41 = ('trp_oso_store_9', 'trp_oso_store_10'), 30, 1 + 2 * PS.NR
DP, PG = 400, 441
RW, RH, RG, RR, RX, RP, RC, RN = 450, 470, 490, 510, 530, 550, 570, 590
PAGE_ROWS = 7
NAMES = ['omcs_ps_plan', 'omcs_ps_fill', 'omcs_ps_set']
ON = f'troop_slot_ge {E} {DP} 1'          # 지금 초안이 프리셋 편성이다
TEXTS = [('ps_hq', '군대 프리셋'), ('ps_btn', '프리셋'), ('ps_auto', '자동 편성으로'), ('ps_pg', '다음'),
         ('ps_mode', '편성 방식: 프리셋 (병종 {reg1}종)'), ('ps_info', '목표 병력 {reg1}명 (최대 {reg2}명)'),
         ('ps_note', '비율 대신 프리셋의 병종과 인원으로 편성합니다.^모자란 인원은 주둔군에서 먼저 데려오고^나머지는 군사 예산으로 모집합니다.'),
         ('ps_pick', '다른 프리셋 고르기'), ('ps_page', '병종 {reg1}/{reg2}쪽'),
         ('ps_set', '군대 편성에 프리셋을 넣었습니다. 적용을 누르면 병력이 바뀝니다.'),
         ('ps_cut', '프리셋 {reg2}명을 계급 최대 병력 {reg1}명에 맞춰 병종별 비율대로 줄였습니다.')]
A.O.TEXT_OF.update({f'omcs_{k}': v for k, v in TEXTS})


def g(dst, slot):
    return [f'troop_get_slot {dst} {E} {slot}']


def s(slot, val):
    return [f'troop_set_slot {E} {slot} {val}']


def eg(dst, b, j):
    return [f'store_add :l91 {j} {b}', f'troop_get_slot {dst} {E} :l91']


def es(b, j, v):
    return [f'store_add :l91 {j} {b}', f'troop_set_slot {E} :l91 {v}']


def ps_at(cmd, T, B):
    """지휘관 cmd의 저장 자리 → T 병종(창고), B 시작 슬롯."""
    return [f'assign {T} {ST[0]}', f'store_mul {B} {cmd} {W41}', 'try_begin', f'ge {cmd} {HALF}', f'assign {T} {ST[1]}', f'val_sub {B} {HALF * W41}', 'end_try']


def dpair(j, t, c, tmp):
    return PS.pair(E, DP, j, t, c, tmp)


def scripts():
    B = {}
    # 계획 <지휘관(-1 = 새 군대)> <0 보충, 1 편성 변경> <쓸 예산>. 요약(SUM_*·SIZE·H)은 omcs_plan과 같은 칸에, 병종 줄은 450~
    B['omcs_ps_plan'] = [
        'store_script_param :l0 1', 'store_script_param :l1 2', 'store_script_param :l2 3', *g(':l3', DP), f'val_clamp :l3 0 {PS.NR + 1}',
        *A.sg(':l4', A.D_ORD), 'call_script omcs_units :l4',
        *[x for u in range(A.NU) for b in (A.W, A.H, A.G, A.R, A.X, A.PR) for x in A.ss(b + u, 0)], *[x for k in (A.SUM_G, A.SUM_R, A.SUM_C, A.SUM_X, A.SIZE) for x in A.ss(k, 0)],
        'call_script oso_ps_prep',
        'try_for_range :l5 0 :l3', *[x for b in (RH, RG, RR, RX, RC, RN) for x in es(b, ':l5', 0)], *es(RP, ':l5', -1), *dpair(':l5', ':l6', ':l7', ':l8'), *es(RW, ':l5', ':l7'), 'end_try',
        # 지금 군대: 줄마다 현재 인원, 프리셋에 없는 인원(:l10)
        'assign :l9 0', 'assign :l10 0',
        'try_begin', 'ge :l0 0', 'call_script omcs_army_ok :l0', 'eq reg0 1', 'assign :l11 reg1', 'party_get_num_companion_stacks :l12 :l11',
        'try_for_range :l13 0 :l12', 'party_stack_get_troop_id :l14 :l11 :l13', '!troop_is_hero :l14', 'party_stack_get_size :l15 :l11 :l13', 'val_add :l9 :l15',
        'call_script omcs_row :l14', 'assign :l16 reg0', *A.at(':l17', A.H, ':l16'), 'val_add :l17 :l15', *A.put(A.H, ':l16', ':l17'),
        'assign :l16 -1', 'try_for_range :l17 0 :l3', *dpair(':l17', ':l6', ':l7', ':l8'), 'eq :l6 :l14', 'assign :l16 :l17', 'end_try',
        'try_begin', 'ge :l16 0', *eg(':l18', RH, ':l16'), 'val_add :l18 :l15', *es(RH, ':l16', ':l18'), ELSE, 'val_add :l10 :l15', 'end_try', 'end_try', 'end_try',
        *A.ss(A.SIZE, ':l9'),
        # 편성 변경: 프리셋에 없는 병종 전부와 목표를 넘는 몫이 요새로
        'assign :l19 0', 'try_begin', 'eq :l1 1', 'assign :l19 :l10',
        'try_for_range :l5 0 :l3', *eg(':l18', RH, ':l5'), *eg(':l7', RW, ':l5'), 'val_sub :l18 :l7', 'gt :l18 0', *es(RX, ':l5', ':l18'), 'val_add :l19 :l18', 'end_try', 'end_try',
        *A.ss(A.SUM_X, ':l19'),
        # 남은 자리 = 계급 최대 - (현재 - 요새로)
        *A.sg(':l20', A.D_RANK), 'call_script omcs_rank_info :l20', 'store_sub :l21 reg2 :l9', 'val_add :l21 :l19',
        'assign :l22 0', 'assign :l23 0', 'assign :l24 0', 'assign :l25 :l2', 'assign :l26 oso_nb_pool',
        'try_for_range :l5 0 :l3', *dpair(':l5', ':l6', ':l7', ':l8'), *eg(':l27', RH, ':l5'), 'store_sub :l28 :l7 :l27',
        f'call_script oso_healthy {SH} :l6', 'assign :l29 reg0', 'call_script oso_ps_price :l6', 'assign :l30 reg0', 'assign :l31 reg1',
        'try_begin', 'ge :l30 0', 'eq oso_ch_mfree 1', 'assign :l30 0', 'end_try', *es(RP, ':l5', ':l30'),
        'try_begin', 'ge :l31 0', *es(RN, ':l5', 1), 'end_try',
        'assign :l32 0', 'try_begin', '!gt :l28 0', 'assign :l32 1', ELSE, 'ge :l29 :l28', 'assign :l32 1', ELSE, 'ge :l30 0', 'assign :l32 2', ELSE, 'gt :l29 0', 'assign :l32 3', 'end_try', *es(RC, ':l5', ':l32'),
        'gt :l28 0', 'gt :l21 0',
        'assign :l33 :l29', 'val_min :l33 :l28', 'val_min :l33 :l21', 'val_max :l33 0',
        'store_sub :l34 :l28 :l33', 'store_sub :l35 :l21 :l33', 'val_min :l34 :l35',
        'try_begin', '!ge :l30 0', 'assign :l34 0', 'end_try', 'try_begin', '!eq oso_suspended 0', 'assign :l34 0', 'end_try',
        'try_begin', 'ge :l31 0', 'val_min :l34 :l26', 'end_try',
        'try_begin', 'eq :l1 0', 'gt :l30 0', 'store_div :l36 :l25 :l30', 'val_max :l36 0', 'val_min :l34 :l36', 'end_try', 'val_max :l34 0',
        'store_mul :l37 :l34 :l30', 'val_sub :l25 :l37', 'val_add :l24 :l37', 'val_add :l22 :l33', 'val_add :l23 :l34', 'val_sub :l21 :l33', 'val_sub :l21 :l34',
        'try_begin', 'ge :l31 0', 'val_sub :l26 :l34', 'end_try', *es(RG, ':l5', ':l33'), *es(RR, ':l5', ':l34'), 'end_try',
        *A.ss(A.SUM_G, ':l22'), *A.ss(A.SUM_R, ':l23'), *A.ss(A.SUM_C, ':l24')]
    # 실행 <지휘관> <0 보충, 1 편성 변경> <쓸 예산> → omcs_fill과 같이 reg0 1 성공, reg1 늘어난 인원, reg2 비용, reg3 요새로, reg4 교대
    B['omcs_ps_fill'] = [
        'store_script_param :l0 1', 'store_script_param :l1 2', 'store_script_param :l2 3', *[f'assign :l{k} 0' for k in range(3, 8)], 'val_min :l2 omcs_budget',
        'call_script omcs_army_ok :l0', 'assign :l8 reg0', 'assign :l9 reg1',
        'try_begin', 'eq :l8 1', 'party_get_battle_opponent :l10 :l9', '!gt :l10 0', 'call_script omcs_at_home :l9', 'eq reg0 1',
        'call_script omcs_ps_plan :l0 :l1 :l2', *A.sg(':l11', A.SUM_C), '!gt :l11 :l2', 'assign :l3 1', *g(':l12', DP), f'val_clamp :l12 0 {PS.NR + 1}',
        # 1 프리셋에 없는 병종과 넘는 몫을 요새로(뒤 스택부터)
        'try_begin', 'eq :l1 1', 'party_get_num_companion_stacks :l13 :l9',
        'try_for_range :l14 0 :l13', 'store_sub :l15 :l13 :l14', 'val_sub :l15 1', 'party_stack_get_troop_id :l16 :l9 :l15', '!troop_is_hero :l16', 'party_stack_get_size :l17 :l9 :l15',
        'assign :l18 -1', 'try_for_range :l19 0 :l12', *dpair(':l19', ':l20', ':l21', ':l22'), 'eq :l20 :l16', 'assign :l18 :l19', 'end_try',
        'try_begin', 'ge :l18 0', *eg(':l17', RX, ':l18'), *es(RX, ':l18', 0), 'end_try',
        'gt :l17 0', f'call_script omcs_move :l9 {SH} :l16 :l17', 'val_add :l6 reg0', 'end_try', 'end_try',
        # 2 부상병 교대
        'try_for_range :l19 0 :l12', *dpair(':l19', ':l20', ':l21', ':l22'), 'call_script omcs_swap :l9 :l20', 'val_add :l7 reg0', 'end_try',
        # 3 주둔군에서, 4 모집(군사 예산, 귀족 신병은 주간 인원에서)
        'try_for_range :l19 0 :l12', *dpair(':l19', ':l20', ':l21', ':l22'), *eg(':l23', RG, ':l19'),
        'try_begin', 'gt :l23 0', f'call_script omcs_move_fit {SH} :l9 :l20 :l23', 'val_add :l4 reg0', 'end_try',
        *eg(':l23', RR, ':l19'), 'try_begin', 'gt :l23 0', *eg(':l24', RP, ':l19'), 'val_max :l24 0', 'store_mul :l25 :l23 :l24', 'val_sub omcs_budget :l25', 'val_add omcs_wk_out :l25', 'val_add :l5 :l25',
        'party_add_members :l9 :l20 :l23', 'val_add :l4 :l23', *eg(':l26', RN, ':l19'), 'try_begin', 'eq :l26 1', 'val_sub oso_nb_pool :l23', 'val_max oso_nb_pool 0', 'end_try', 'end_try', 'end_try',
        'end_try', *[f'assign reg{k} :l{3 + k}' for k in range(5)]]
    # <프리셋 자리>: 군대 프리셋을 지금 초안의 프리셋 편성으로 복사. 목표 병력 = 합계.
    # 합계가 계급 최대 병력을 넘으면 병종별 비율대로 줄인다(A139): 인원 x 최대 / 합계(버림), 남는 인원은 버린 나머지가 큰 병종부터
    # (같으면 앞 병종) 1명씩. 병종 수가 최대 이하면 병종마다 최소 1명(넘친 만큼 가장 많은 병종에서 뺀다). RW·RH 칸은 계산용으로 쓰고 비운다.
    B['omcs_ps_set'] = [
        'store_script_param_1 :l0', f'store_mul :l1 :l0 {PS.PW}', f'troop_get_slot :l2 {PS.PT[2]} :l1', f'val_clamp :l2 0 {PS.NR + 1}',
        *A.sg(':l3', A.D_RANK), 'call_script omcs_rank_info :l3', 'assign :l4 reg2', 'val_max :l4 1', 'assign :l5 0', 'assign :l6 0', 'assign :l7 0', 'assign :l8 0',
        'try_for_range :l20 0 :l2', *PS.pair(PS.PT[2], ':l1', ':l20', ':l9', ':l10', ':l11'), 'val_max :l10 0', 'val_add :l5 :l10', 'end_try',
        'try_begin', 'gt :l5 :l4', 'assign :l6 1', 'end_try',
        # 1 병종마다 몫(RW)과 버린 나머지(RH, -1 = 더 받지 않음)
        'try_for_range :l20 0 :l2', *PS.pair(PS.PT[2], ':l1', ':l20', ':l9', ':l10', ':l11'), 'val_max :l10 0',
        'try_begin', 'eq :l6 1', 'store_mul :l12 :l10 :l4', 'store_div :l13 :l12 :l5', 'store_mod :l14 :l12 :l5',
        'try_begin', 'eq :l13 0', 'gt :l10 0', '!gt :l2 :l4', 'assign :l13 1', 'assign :l14 -1', 'end_try',
        'try_begin', 'eq :l10 0', 'assign :l14 -1', 'end_try',
        ELSE, 'assign :l13 :l10', 'assign :l14 -1', 'end_try',
        *es(RW, ':l20', ':l13'), *es(RH, ':l20', ':l14'), 'val_add :l8 :l13', 'end_try',
        # 2 모자라면 나머지가 큰 병종부터 1명씩
        'try_for_range :l21 0 :l2', '!ge :l8 :l4', 'assign :l15 -1', 'assign :l16 -1',
        'try_for_range :l20 0 :l2', *eg(':l17', RH, ':l20'), 'gt :l17 :l16', 'assign :l16 :l17', 'assign :l15 :l20', 'end_try',
        'ge :l15 0', *eg(':l17', RW, ':l15'), 'val_add :l17 1', *es(RW, ':l15', ':l17'), *es(RH, ':l15', -1), 'val_add :l8 1', 'end_try',
        # 3 최소 1명 때문에 넘치면 가장 많은 병종에서 1명씩
        'try_for_range :l21 0 :l2', 'gt :l8 :l4', 'assign :l15 -1', 'assign :l16 1',
        'try_for_range :l20 0 :l2', *eg(':l17', RW, ':l20'), 'gt :l17 :l16', 'assign :l16 :l17', 'assign :l15 :l20', 'end_try',
        'ge :l15 0', *eg(':l17', RW, ':l15'), 'val_sub :l17 1', *es(RW, ':l15', ':l17'), 'val_sub :l8 1', 'end_try',
        # 4 초안에 복사, 계산 칸 비우기
        'assign :l8 0',
        'try_for_range :l20 0 :l2', *PS.pair(PS.PT[2], ':l1', ':l20', ':l9', ':l10', ':l11'), *eg(':l13', RW, ':l20'), *es(RW, ':l20', 0), *es(RH, ':l20', 0),
        'gt :l13 0', *PS.put_pair(E, DP, ':l7', ':l9', ':l13', ':l11'), 'val_add :l7 1', 'val_add :l8 :l13', 'end_try',
        *s(DP, ':l7'), *s(PG, 0), 'try_begin', 'gt :l8 0', *A.ss(A.D_T, ':l8'), 'end_try',
        'try_begin', 'eq :l6 1', 'assign reg1 :l4', 'assign reg2 :l5', f'display_message qstr_omcs_ps_cut {PS.NOTE_BAD}', 'end_try',
        f'display_message qstr_omcs_ps_set {PS.NOTE_NEWS}']
    return B


def hook(B, compose, hq):
    """A.scripts 결과를 바꾼다: 초안에 프리셋 편성, 계획·실행 분기, oso_ps_ext."""
    B.update(scripts())
    B['omcs_draft_new'] = B['omcs_draft_new'] + [*s(DP, 0), *s(PG, 0)]
    copy = lambda frm, to: [f'try_for_range :l62 0 {W41}', 'store_add :l63 :l61 :l62', 'store_add :l64 :l62 ' + str(DP), *frm, *to, 'end_try']  # noqa: E731
    B['omcs_draft_load'] = B['omcs_draft_load'] + ['try_begin', 'ge :l0 0', *ps_at(':l0', ':l60', ':l61'),
                                                   *copy(['troop_get_slot :l65 :l60 :l63'], [f'troop_set_slot {E} :l64 :l65']), 'end_try']
    B['omcs_draft_save'] = B['omcs_draft_save'] + ['try_begin', 'ge :l0 0', *ps_at(':l0', ':l60', ':l61'),
                                                   *copy([f'troop_get_slot :l65 {E} :l64'], ['troop_set_slot :l60 :l63 :l65']), 'end_try']
    p3 = ['store_script_param :l0 1', 'store_script_param :l1 2', 'store_script_param :l2 3']
    for n, k in (('omcs_plan', 'omcs_ps_plan'), ('omcs_fill', 'omcs_ps_fill')):
        B[n] = ['try_begin', ON, *p3, f'call_script {k} :l0 :l1 :l2', ELSE, *B[n], 'end_try']
    B['omcs_plan_upkeep'] = ['try_begin', ON, 'assign :l0 0', *g(':l4', DP), 'try_for_range :l1 0 :l4', *dpair(':l1', ':l2', ':l3', ':l5'), 'call_script oso_troop_wage :l2', 'val_mul reg0 :l3', 'val_add :l0 reg0', 'end_try',
                             'val_mul :l0 omcs_c_upkeep', 'val_div :l0 100', 'assign reg0 :l0', ELSE, *B['omcs_plan_upkeep'], 'end_try']
    B['oso_ps_ext'] = ['store_script_param_1 :l0', 'assign reg0 0',
                       'try_begin', 'eq :l0 1', 'store_script_param :l2 3', 'call_script omcs_ps_set :l2',
                       ELSE, 'eq :l0 2', 'try_begin', f'troop_slot_eq {E} {PS.MODE} 1', f'start_presentation {compose}', ELSE, f'start_presentation {hq}', 'end_try',
                       ELSE, 'eq :l0 3', 'assign reg0 omcs_budget', 'end_try']
    return B
