"""OMCS 군대(P26): 편성 계산, 군대 생성·보충·편성 변경·해산, 병력 넘기기, 주간 정산. docs/omcs/OMCS_07_ARMIES.md."""
import os
import oso_patch as O
import omcs_core as C
import omcs_cmd as M
from wbfmt import read_lines
from port_items import split_tail, KINDS, PortError

ELSE, S1, S2, S3, SH, C0 = C.ELSE, C.S1, C.S2, C.S3, C.SH, C.C0
addr, fget, fset = C.addr, C.fget, C.fset
CLASSES = ['보병', '중장보병', '기병', '궁병', '석궁병']
NC, NU = len(CLASSES), len(CLASSES) + 2          # 편성 줄: 0 기사, 1 하사관, 2~6 병과
HEAVY, MIN_LEVEL = 21, 10                         # 중장보병 레벨, 편성 후보의 최저 레벨(그 계열에 이 레벨 이상이 있을 때)
CAND_MAX = 9
# 군대 칸(설계 4-3)
A_TARGET_N, A_RATIO, A_ELITE, A_HOME, A_SRC, A_AUTO, A_PRI, A_ROW, A_LEFT = 2, 3, 8, 15, 16, 17, 18, 19, 24
FLAG_UNPAID = 1                                   # A_FLAG: 1 유지비 부족, +2 동결
ST_REINF, ST_RETURN = 9, 11                       # 표시 상태(설계 7-2절)
STATES = ['대기', '추종', '이동', '순찰', '방어', '공격', '공성', '참전', '집결', '보충', '후퇴', '귀환']
# store_3: 교환 화면 460~, 편성 초안 500~, 계산 결과 600~, 후보 700~, 군대 목록 799~
D = 500
D_T, D_R, D_E, D_SRC, D_AUTO, D_PRI, D_ROW, D_WITH, D_RANK, D_ORD, D_CMD = D, D + 1, D + 6, D + 7, D + 8, D + 9, D + 10, D + 11, D + 12, D + 13, D + 14
W, TR, H, G, R, X, PR = 600, 610, 620, 630, 640, 650, 660      # 줄마다: 목표, 병종, 현재, 주둔군에서, 모집, 요새로, 1명 값
SUM_G, SUM_R, SUM_C, SUM_X, SIZE = 670, 671, 672, 673, 674
CAND = 700
XC_OPEN, XC_REQ, XC_MENU = 460, 461, 462
LOY = 5
AL_N, AL_AT = 799, 800
A_FILTERS = ['전체', '작전 중', '대기', '이동 중', '방어', '공격', '보충 필요', '후퇴', '귀환']
VARS = ['omcs_wk_up', 'omcs_lw_up', 'omcs_al_flt', 'omcs_al_page', 'omcs_cp_back']
MENU = 'menu_omcs_army'
ELITE = [(10, 20), (20, 30), (30, 40), (40, 50), (50, 65)]
CAPS = [18, 23, 28, 63, 63]
RATIOS = [(35, 15, 30, 10, 10), (30, 20, 30, 10, 10), (25, 20, 30, 15, 10), (25, 20, 30, 15, 10), (25, 20, 30, 15, 10)]
RANK_FIELDS = [('cap', 1, 63, '일반 병력 최고 레벨'), *[(f'p{k}', 0, 100, f'{n} 비율 기본값 (%)') for k, n in enumerate(CLASSES)]]
COMMON = [('mul_gen', 20, 1, 1000, '일반 병력 모집가 (주급의 배수)'), ('upkeep', 50, 0, 500, '군대 유지비 (주급의 %)'), ('squires', 2, 0, 20, '기사 1명당 하사관 (명)'),
          ('reserve', 0, 0, 10000000, '자동 보충이 남기는 예산 (디나르)'), ('payfirst', 0, 0, 1, '정산 순서 (0 유지비, 1 주급 먼저)'), ('escape', 30, 0, 1000, '포로 탈출 확률 (하루, 1000분율)')]
MG, RD = 4474111, 16732240      # 지도에서도 뜨는 알림. 화면·메뉴에서만 뜨는 알림은 O.NOTE_NEWS·O.NOTE_BAD(V035)


def params():
    """설정(omcs_core.params 뒤에 붙는다): 계급 쪽마다 6개, 여섯째 쪽에 공용 6개."""
    P = []
    for r in range(len(C.RANKS)):
        for k, lo, hi, lab in RANK_FIELDS:
            P.append((f'r{r}_{k}', CAPS[r] if k == 'cap' else RATIOS[r][int(k[1])], lo, hi, lab, r))
    return P + [(k, d, lo, hi, lab, len(C.RANKS)) for k, d, lo, hi, lab in COMMON]


def units(src, N):
    """기사단마다 (기사, 하사관, [병과별 (병종, 레벨) 높은 레벨부터]), 병과를 아는 병종 {병종: 병과}."""
    sb, _ = split_tail(read_lines(os.path.join(src, 'scripts.txt')))
    _, _, srcs, lines, info = O.p3_extract(src, sb, N, dict(KINDS), None)
    T = read_lines(os.path.join(src, 'troops.txt')); at = {x.split()[0]: k for k, x in enumerate(T) if x.startswith('trp_')}
    items = [x.split() for x in read_lines(os.path.join(src, 'item_kinds1.txt')) if x.split()[:1] and x.split()[0].startswith('itm_')]
    ty = [int(t[4 + 2 * int(t[3])]) & 0xFF for t in items]

    def cls(x):
        f = info[x]['flags']; w = {ty[int(v)] for v in T[at[N['trp'][x]] + 1].split()[0::2] if int(v) >= 0}
        if f & 0x400:
            return 2
        if f & 0x4000000 and w & {8, 9}:      # 활·석궁을 반드시 드는 병종
            return 3 if 8 in w else 4
        return 1 if info[x]['lv'] >= HEAVY else 0
    out, known = [], {}
    dr = N['trp'].index('trp_dragon_drake'); kn = N['trp'].index('trp_dragon_knight')
    for i, (k, (a, b)) in enumerate(sorted(srcs.items())):
        if k != kn + i:
            raise PortError('기사단 병종 순서')
        S = {a, b} | {x for e in lines[k] for x in e}; S = {x for x in S if info[x]['lv'] >= MIN_LEVEL} or S
        cs = [sorted([(x, info[x]['lv']) for x in S if cls(x) == c], key=lambda t: (-t[1], t[0])) for c in range(NC)]
        if max(map(len, cs)) > CAND_MAX or not any(cs):
            raise PortError(f'{N["trp"][k]}: 편성 후보 수')
        known.update({x: cls(x) for x in S}); out.append((k, dr + i, cs))
    return out, known


def at(dst, b, i):
    return [f'store_add :l91 {b} {i}', f'troop_get_slot {dst} {S3} :l91']


def put(b, i, v):
    return [f'store_add :l91 {b} {i}', f'troop_set_slot {S3} :l91 {v}']


def sg(dst, k):
    return [f'troop_get_slot {dst} {S3} {k}']


def ss(k, v):
    return [f'troop_set_slot {S3} {k} {v}']


def disp(reg, n, f):
    return [x for i in range(n) for x in ('try_begin', f'eq {reg} {i}', *f(i), 'end_try')]


def log(k, t, n, v):
    return f'call_script oso_log {O.LOG_KINDS[k]} {t} {n} {v}'


def army_of(i, t):
    return addr(t, i, C.AB, C.AW)


def cmd_of(i, t):
    return addr(t, i, C.CB, C.CW)


def scripts(src, N):
    B = {}
    B.update(compose_scripts(*units(src, N)))
    B.update(move_scripts())
    B.update(life_scripts())
    B.update(money_scripts())
    B.update(view_scripts())
    return B


def compose_scripts(U, known):
    nr = len(C.RANKS); B = {}
    B['omcs_units'] = ['store_script_param_1 :l0', *disp(':l0', len(U), lambda o: [*ss(TR, U[o][0]), *ss(TR + 1, U[o][1]),
                       *[x for c in range(NC) for x in (*ss(CAND + 12 * c, len(U[o][2][c])), *[y for j, (t, _) in enumerate(U[o][2][c], 1) for y in ss(CAND + 12 * c + j, t)])]])]
    # <병종> → reg0 병과 0~4. 표에 없는 병종(구출한 병력 등)은 말·병과·레벨로
    by = {c: sorted(t for t, v in known.items() if v == c) for c in range(NC)}
    B['omcs_class'] = ['store_script_param_1 :l0', 'assign :l1 -1', *[x for c in by for t in by[c] for x in ('try_begin', f'eq :l0 {t}', f'assign :l1 {c}', 'end_try')],
                       'try_begin', 'eq :l1 -1', 'troop_get_class :l2 :l0', 'store_character_level :l3 :l0', 'assign :l1 0',
                       'try_begin', 'troop_is_mounted :l0', 'assign :l1 2', ELSE, 'eq :l2 1', 'assign :l1 3', ELSE, f'ge :l3 {HEAVY}', 'assign :l1 1', 'end_try', 'end_try', 'assign reg0 :l1']
    # <병종> → reg0 편성 줄(0 기사, 1 하사관, 2~6 병과). 기사·하사관은 지금 초안의 기사단 것
    B['omcs_row'] = ['store_script_param_1 :l0', *sg(':l1', TR), *sg(':l2', TR + 1), 'try_begin', 'eq :l0 :l1', 'assign reg0 0', ELSE, 'eq :l0 :l2', 'assign reg0 1', ELSE, 'call_script omcs_class :l0', 'val_add reg0 2', 'end_try']
    # <계급> → reg1 기본, reg2 최대, reg3 정예 기본, reg4·5 정예 범위, reg6 일반 최고 레벨
    B['omcs_rank_info'] = ['store_script_param_1 :l0', *disp(':l0', nr, lambda r: [f'assign reg1 omcs_c_r{r}_base', f'store_mul reg2 reg1 omcs_c_r{r}_extra', 'val_div reg2 100', 'val_add reg2 reg1', f'assign reg3 omcs_c_r{r}_elite',
                           f'assign reg4 {ELITE[r][0]}', f'assign reg5 {ELITE[r][1]}', 'val_min reg4 reg3', 'val_max reg5 reg3', f'assign reg6 omcs_c_r{r}_cap'])]
    # 초안의 비율: 병과가 없는 줄은 0, 남은 줄에 나눠 합 100
    B['omcs_draft_ratio'] = [*sg(':l0', D_RANK), *sg(':l1', D_ORD), 'call_script omcs_units :l1', 'assign :l2 0',
                             *[x for c in range(NC) for x in (*disp(':l0', nr, lambda r, c=c: [f'assign :l{10 + c} omcs_c_r{r}_p{c}']), 'try_begin', f'troop_slot_eq {S3} {CAND + 12 * c} 0', f'assign :l{10 + c} 0', 'end_try', f'val_add :l2 :l{10 + c}')],
                             'assign :l3 100',
                             *[x for c in range(NC) for x in ('assign :l4 0', 'try_begin', 'gt :l2 0', f'store_mul :l4 :l{10 + c} 100', 'val_div :l4 :l2', 'end_try', *ss(D_R + c, ':l4'), 'val_sub :l3 :l4')],
                             # 나머지는 값이 가장 큰 줄에(모두 0이면 후보가 있는 첫 줄)
                             'assign :l5 -1', 'assign :l6 -1', *[x for c in range(NC) for x in ('try_begin', f'troop_slot_ge {S3} {CAND + 12 * c} 1', f'gt :l{10 + c} :l6', f'assign :l6 :l{10 + c}', f'assign :l5 {c}', 'end_try')],
                             'try_begin', 'ge :l5 0', *at(':l7', D_R, ':l5'), 'val_add :l7 :l3', *put(D_R, ':l5', ':l7'), 'end_try']
    # <지휘관 번호, -1 = 모집 후보> <계급>: 기본 초안
    B['omcs_draft_new'] = ['store_script_param :l0 1', 'store_script_param :l1 2', f'val_clamp :l1 0 {nr}', 'call_script oso_validate 0', 'assign :l2 reg1',
                           'try_begin', 'ge :l0 0', *cmd_of(':l0', ':l3'), *fget(':l2', S1, ':l3', C.C_ORDER), 'end_try', 'call_script omcs_order :l2',
                           *ss(D_ORD, 'reg0'), *ss(D_RANK, ':l1'), *ss(D_CMD, ':l0'), 'call_script omcs_rank_info :l1', *ss(D_T, 'reg1'), *ss(D_E, 'reg3'),
                           *[x for k in (D_SRC, D_AUTO, D_PRI, D_ROW) for x in ss(k, 0)], 'call_script omcs_draft_ratio']
    copy = [(D_T, A_TARGET_N), *[(D_R + c, A_RATIO + c) for c in range(NC)], (D_E, A_ELITE), (D_SRC, A_SRC), (D_AUTO, A_AUTO), (D_PRI, A_PRI), (D_ROW, A_ROW)]
    B['omcs_draft_load'] = ['store_script_param_1 :l0', *cmd_of(':l0', ':l1'), *fget(':l2', S1, ':l1', C.C_RANK), 'call_script omcs_draft_new :l0 :l2', *army_of(':l0', ':l3'), *fget(':l4', S2, ':l3', A_TARGET_N),
                            'try_begin', 'gt :l4 0', *[x for d, a in copy for x in (*fget(':l5', S2, ':l3', a), *ss(d, ':l5'))], 'end_try', 'call_script omcs_draft_clamp']
    B['omcs_draft_save'] = ['store_script_param_1 :l0', 'call_script omcs_draft_clamp', *army_of(':l0', ':l3'), *[x for d, a in copy for x in (*sg(':l5', d), *fset(S2, ':l3', a, ':l5'))]]
    B['omcs_draft_clamp'] = [*sg(':l0', D_RANK), 'call_script omcs_rank_info :l0', 'val_max reg2 1', 'val_add reg2 1', 'val_add reg5 1', *sg(':l1', D_T), 'val_clamp :l1 1 reg2', *ss(D_T, ':l1'), *sg(':l1', D_E), 'val_clamp :l1 reg4 reg5', *ss(D_E, ':l1'),
                             *[x for k, n in ((D_SRC, 3), (D_AUTO, 3), (D_PRI, 4), (D_ROW, NU)) for x in (*sg(':l1', k), f'val_clamp :l1 0 {n}', *ss(k, ':l1'))]]
    # 편성 계산 <목표 병력>: 초안의 기사단·계급·정예·비율로 줄마다 목표 인원(600~)과 병종(610~)
    B['omcs_compose'] = [
        'store_script_param_1 :l0', *sg(':l1', D_ORD), 'call_script omcs_units :l1', *sg(':l2', D_RANK), 'call_script omcs_rank_info :l2', 'assign :l3 reg6',
        *sg(':l4', D_E), 'store_mul :l5 :l0 :l4', 'val_add :l5 99', 'val_div :l5 100', 'val_min :l5 :l0',
        'store_add :l6 omcs_c_squires 1', 'val_max :l6 1', 'store_div :l7 :l5 :l6', 'store_sub :l8 :l5 :l7', *ss(W, ':l7'), *ss(W + 1, ':l8'), 'store_sub :l9 :l0 :l5',
        # 병과의 병종: 허용 레벨 이하에서 가장 높은 것, 없으면 가장 낮은 것
        'assign :l10 0', f'try_for_range :l11 0 {NC}', 'store_mul :l12 :l11 12', *at(':l13', CAND, ':l12'), 'assign :l14 0',
        'try_for_range :l15 0 :l13', 'eq :l14 0', 'store_add :l16 :l12 :l15', 'val_add :l16 1', *at(':l17', CAND, ':l16'), 'store_character_level :l18 :l17', '!gt :l18 :l3', 'assign :l14 :l17', 'end_try',
        'try_begin', 'eq :l14 0', 'gt :l13 0', 'store_add :l16 :l12 :l13', *at(':l14', CAND, ':l16'), 'end_try',
        'store_add :l19 :l11 2', *put(TR, ':l19', ':l14'), *put(W, ':l19', '0'),
        'assign :l20 0', 'try_begin', 'gt :l14 0', *at(':l20', D_R, ':l11'), 'val_max :l20 0', 'end_try', *put(X, ':l19', ':l20'), 'val_add :l10 :l20', 'end_try',
        # 비율이 모두 0이면 병종이 있는 첫 줄에 전부
        'try_begin', 'eq :l10 0', f'try_for_range :l19 2 {NU}', 'eq :l10 0', *at(':l14', TR, ':l19'), 'gt :l14 0', *put(X, ':l19', '1'), 'assign :l10 1', 'end_try', 'end_try',
        'assign :l21 :l9', f'try_for_range :l19 2 {NU}', 'gt :l10 0', *at(':l20', X, ':l19'), 'store_mul :l22 :l9 :l20', 'val_div :l22 :l10', *put(W, ':l19', ':l22'), 'val_sub :l21 :l22', 'end_try',
        # 잔여는 비율이 큰 줄부터 1명씩
        f'try_for_range :l23 0 {NC}', 'gt :l21 0', 'assign :l24 0', 'assign :l25 -1', f'try_for_range :l19 2 {NU}', *at(':l20', X, ':l19'), 'gt :l20 :l24', 'assign :l24 :l20', 'assign :l25 :l19', 'end_try',
        'ge :l25 0', *at(':l22', W, ':l25'), 'val_add :l22 1', *put(W, ':l25', ':l22'), *put(X, ':l25', '0'), 'val_sub :l21 1', 'end_try']
    # <줄> → reg0 1명 모집가(기사·하사관은 모집소와 같은 배수)
    B['omcs_price'] = ['store_script_param_1 :l0', *at(':l1', TR, ':l0'), 'assign :l2 0', 'try_begin', 'gt :l1 0', 'call_script oso_troop_wage :l1', 'assign :l2 reg0',
                       'try_begin', 'eq :l0 0', 'val_mul :l2 oso_c_rc_knight', ELSE, 'eq :l0 1', 'val_mul :l2 oso_c_rc_sergeant', ELSE, 'val_mul :l2 omcs_c_mul_gen', 'end_try', 'val_max :l2 1', 'end_try', 'assign reg0 :l2']
    # <줄> → reg0 주둔군에서 데려올 수 있는 건강한 인원(병과는 허용 레벨 안의 모든 후보)
    B['omcs_avail_row'] = ['store_script_param_1 :l0', 'assign :l1 0', *at(':l2', TR, ':l0'),
                           'try_begin', '!gt :l2 0', ELSE, '!ge :l0 2', f'call_script oso_healthy {SH} :l2', 'assign :l1 reg0',
                           ELSE, *sg(':l3', D_RANK), 'call_script omcs_rank_info :l3', 'assign :l3 reg6', 'store_sub :l4 :l0 2', 'val_mul :l4 12', *at(':l5', CAND, ':l4'),
                           'try_for_range :l6 0 :l5', 'store_add :l7 :l4 :l6', 'val_add :l7 1', *at(':l8', CAND, ':l7'), 'store_character_level :l9 :l8', 'assign :l10 0', 'try_begin', '!gt :l9 :l3', 'assign :l10 1', ELSE, 'eq :l8 :l2', 'assign :l10 1', 'end_try',
                           'eq :l10 1', f'call_script oso_healthy {SH} :l8', 'val_add :l1 reg0', 'end_try', 'end_try', 'assign reg0 :l1']
    # 계획 <지휘관(-1 = 새 군대)> <0 보충, 1 편성 변경> <쓸 예산>. 초안을 쓴다. 보충은 예산 안에서만, 편성 변경은 예산과 관계없이 모두 계산
    B['omcs_plan'] = [
        'store_script_param :l0 1', 'store_script_param :l1 2', 'store_script_param :l2 3', *sg(':l3', D_T), *sg(':l4', D_PRI), *sg(':l5', D_SRC),
        'try_begin', 'eq :l4 3', *sg(':l6', D_RANK), 'call_script omcs_rank_info :l6', 'assign :l3 reg2', 'end_try',
        'call_script omcs_compose :l3', *[x for u in range(NU) for b in (H, G, R, X, PR) for x in ss(b + u, 0)], *[x for k in (SUM_G, SUM_R, SUM_C, SUM_X, SIZE) for x in ss(k, 0)], 'assign :l7 0',
        'try_begin', 'ge :l0 0', 'call_script omcs_army_ok :l0', 'eq reg0 1', 'assign :l8 reg1', 'party_get_num_companion_stacks :l9 :l8',
        'try_for_range :l10 0 :l9', 'party_stack_get_troop_id :l11 :l8 :l10', '!troop_is_hero :l11', 'party_stack_get_size :l12 :l8 :l10', 'call_script omcs_row :l11', 'assign :l13 reg0', *at(':l14', H, ':l13'), 'val_add :l14 :l12', *put(H, ':l13', ':l14'), 'val_add :l7 :l12', 'end_try', 'end_try',
        *ss(SIZE, ':l7'), 'store_sub :l15 :l3 :l7',
        'try_begin', 'eq :l1 1', f'try_for_range :l16 0 {NU}', *at(':l17', H, ':l16'), *at(':l18', W, ':l16'), 'val_sub :l17 :l18', 'gt :l17 0', *put(X, ':l16', ':l17'), 'val_add :l15 :l17', *sg(':l19', SUM_X), 'val_add :l19 :l17', *ss(SUM_X, ':l19'), 'end_try', 'end_try',
        'assign :l20 0', 'assign :l21 0', 'assign :l22 0', 'assign :l23 :l2',
        f'try_for_range :l24 0 {NU}', 'assign :l16 :l24', 'try_begin', 'eq :l4 1', 'val_add :l16 2', f'val_mod :l16 {NU}', 'end_try',
        'assign :l25 1', 'try_begin', 'eq :l1 0', 'eq :l4 2', *sg(':l26', D_ROW), '!eq :l16 :l26', 'assign :l25 0', 'end_try', 'eq :l25 1',
        *at(':l27', TR, ':l16'), 'gt :l27 0', 'call_script omcs_price :l16', 'assign :l33 reg0', *put(PR, ':l16', ':l33'),
        *at(':l28', W, ':l16'), *at(':l29', H, ':l16'), 'val_sub :l28 :l29', 'val_min :l28 :l15', 'gt :l28 0', 'assign :l30 0',
        'try_begin', '!eq :l5 2', 'call_script omcs_avail_row :l16', 'assign :l30 reg0', 'val_min :l30 :l28', 'end_try',
        'store_sub :l31 :l28 :l30', 'try_begin', 'eq :l5 1', 'assign :l31 0', 'end_try', 'try_begin', '!eq oso_suspended 0', 'assign :l31 0', 'end_try',
        # 1명 값이 0(치트 '비용, 유지비 면제')이면 예산으로 줄이지 않는다(최종 검수 OSX-C01 = OMCS-C01: 0으로 나누지 않게)
        'try_begin', 'eq :l1 0', 'gt :l33 0', 'store_div :l32 :l23 :l33', 'val_max :l32 0', 'val_min :l31 :l32', 'end_try',
        *put(G, ':l16', ':l30'), *put(R, ':l16', ':l31'), 'store_mul :l34 :l31 :l33', 'val_sub :l23 :l34', 'val_add :l22 :l34', 'val_add :l20 :l30', 'val_add :l21 :l31', 'val_sub :l15 :l30', 'val_sub :l15 :l31', 'end_try',
        *ss(SUM_G, ':l20'), *ss(SUM_R, ':l21'), *ss(SUM_C, ':l22')]
    return B


def move_scripts():
    B = {}
    p4 = ['store_script_param :l0 1', 'store_script_param :l1 2', 'store_script_param :l2 3', 'store_script_param :l3 4', 'assign :l9 0']
    # <출발> <도착> <병종> <인원, 부상병부터>: 실제로 빠진 수만 더하고 부상 수를 옮긴다 → reg0 옮긴 수
    B['omcs_move'] = [*p4, 'call_script oso_wounded :l0 :l2', 'assign :l4 reg0', 'call_script oso_healthy :l0 :l2', 'store_add :l5 reg0 :l4', 'val_min :l3 :l5',
                      'try_begin', 'gt :l3 0', '!troop_is_hero :l2', 'assign :l6 :l4', 'val_min :l6 :l3', 'party_remove_members :l0 :l2 :l5', 'assign :l5 reg0', 'val_min :l3 :l5', 'store_sub :l7 :l5 :l3', 'store_sub :l8 :l4 :l6',
                      'try_begin', 'gt :l7 0', 'party_add_members :l0 :l2 :l7', 'try_begin', 'gt :l8 0', 'party_wound_members :l0 :l2 :l8', 'end_try', 'end_try',
                      'try_begin', 'gt :l3 0', 'party_add_members :l1 :l2 :l3', 'try_begin', 'gt :l6 0', 'party_wound_members :l1 :l2 :l6', 'end_try', 'end_try', 'assign :l9 :l3', 'end_try', 'assign reg0 :l9']
    # 건강한 인원만 <출발> <도착> <병종> <인원> → reg0 옮긴 수
    B['omcs_move_fit'] = [*p4, 'call_script oso_healthy :l0 :l2', 'val_min :l3 reg0',
                          'try_begin', 'gt :l3 0', '!troop_is_hero :l2', 'call_script oso_wounded :l0 :l2', 'assign :l4 reg0', 'party_remove_members :l0 :l2 :l3', 'assign :l9 reg0',
                          'call_script oso_wounded :l0 :l2', 'store_sub :l5 :l4 reg0', 'try_begin', 'gt :l5 0', 'party_wound_members :l0 :l2 :l5', 'end_try', 'try_begin', 'gt :l9 0', 'party_add_members :l1 :l2 :l9', 'end_try', 'end_try', 'assign reg0 :l9']
    # 부상병 교대 <군대 파티> <병종>: 주둔군의 건강한 같은 병종과 바꾼다(인원 불변) → reg0 교대 수
    redo = lambda q, n, w: [f'party_remove_members {q} :l1 {n}', f'party_add_members {q} :l1 {n}', 'try_begin', f'gt {w} 0', f'party_wound_members {q} :l1 {w}', 'end_try']  # noqa: E731
    B['omcs_swap'] = ['store_script_param :l0 1', 'store_script_param :l1 2', 'call_script oso_wounded :l0 :l1', 'assign :l2 reg0', 'call_script oso_healthy :l0 :l1', 'store_add :l3 reg0 :l2',
                      f'call_script oso_healthy {SH} :l1', 'assign :l4 reg0', f'call_script oso_wounded {SH} :l1', 'assign :l5 reg0', 'store_add :l6 :l4 :l5', 'assign :l7 :l2', 'val_min :l7 :l4',
                      'try_begin', 'gt :l7 0', '!troop_is_hero :l1', 'val_sub :l2 :l7', 'val_add :l5 :l7', *redo(':l0', ':l3', ':l2'), *redo(SH, ':l6', ':l5'), 'end_try', 'assign reg0 :l7']
    # 군대가 요새 안이나 옆에 있는가 <파티> → reg0
    B['omcs_at_home'] = ['store_script_param_1 :l0', 'assign :l1 0', 'try_begin', 'party_get_attached_to :l2 :l0', f'eq :l2 {SH}', 'assign :l1 1', ELSE, f'store_distance_to_party_from_party :l3 :l0 {SH}', f'!ge :l3 {O.OP_ARRIVE}', 'assign :l1 1', 'end_try', 'assign reg0 :l1']
    cand = lambda: [*sg(':l28', D_RANK), 'call_script omcs_rank_info :l28', 'assign :l28 reg6', 'store_sub :l29 :l12 2', 'val_mul :l29 12', *at(':l30', CAND, ':l29')]  # noqa: E731
    # 실행 <지휘관> <0 보충, 1 편성 변경> <쓸 예산> → reg0 1 성공, reg1 늘어난 인원, reg2 비용, reg3 요새로, reg4 교대
    B['omcs_fill'] = [
        'store_script_param :l0 1', 'store_script_param :l1 2', 'store_script_param :l2 3', *[f'assign :l{k} 0' for k in range(3, 8)], 'val_min :l2 omcs_budget',
        'call_script omcs_army_ok :l0', 'assign :l8 reg0', 'assign :l9 reg1',
        'try_begin', 'eq :l8 1', 'party_get_battle_opponent :l10 :l9', '!gt :l10 0', 'call_script omcs_at_home :l9', 'eq reg0 1',
        'call_script omcs_plan :l0 :l1 :l2', *sg(':l11', SUM_C), '!gt :l11 :l2', 'assign :l3 1',
        # 1 넘는 병력을 요새로(레벨 낮은 병종부터). 보충에서는 X가 0
        f'try_for_range :l12 0 {NU}', *at(':l13', X, ':l12'), 'gt :l13 0',
        'try_for_range :l14 0 32', 'gt :l13 0', 'assign :l15 -1', 'assign :l16 1000', 'party_get_num_companion_stacks :l17 :l9',
        'try_for_range :l18 0 :l17', 'party_stack_get_troop_id :l19 :l9 :l18', '!troop_is_hero :l19', 'call_script omcs_row :l19', 'eq reg0 :l12', 'store_character_level :l20 :l19', 'gt :l16 :l20', 'assign :l16 :l20', 'assign :l15 :l19', 'end_try',
        'ge :l15 0', f'call_script omcs_move :l9 {SH} :l15 :l13', 'val_sub :l13 reg0', 'val_add :l6 reg0', 'end_try', 'end_try',
        # 2 부상병 교대(모집만이면 하지 않음)
        'try_begin', f'!troop_slot_eq {S3} {D_SRC} 2',
        'try_for_range :l18 0 32', 'party_get_num_companion_stacks :l17 :l9', 'assign :l22 -1',
        'try_for_range :l23 0 :l17', 'eq :l22 -1', 'party_stack_get_troop_id :l19 :l9 :l23', '!troop_is_hero :l19', 'party_stack_get_num_wounded :l24 :l9 :l23', 'gt :l24 0', f'call_script oso_healthy {SH} :l19', 'gt reg0 0', 'assign :l22 :l19', 'end_try',
        'ge :l22 0', 'call_script omcs_swap :l9 :l22', 'val_add :l7 reg0', 'end_try', 'end_try',
        # 3 주둔군에서, 4 모집
        f'try_for_range :l12 0 {NU}', *at(':l13', G, ':l12'), *at(':l27', TR, ':l12'),
        'try_begin', 'gt :l13 0', 'try_begin', '!ge :l12 2', f'call_script omcs_move_fit {SH} :l9 :l27 :l13', 'val_add :l4 reg0',
        ELSE, *cand(),
        'try_for_range :l31 0 :l30', 'gt :l13 0', 'store_add :l32 :l29 :l31', 'val_add :l32 1', *at(':l33', CAND, ':l32'), 'store_character_level :l34 :l33', 'assign :l35 0', 'try_begin', '!gt :l34 :l28', 'assign :l35 1', ELSE, 'eq :l33 :l27', 'assign :l35 1', 'end_try',
        'eq :l35 1', f'call_script omcs_move_fit {SH} :l9 :l33 :l13', 'val_sub :l13 reg0', 'val_add :l4 reg0', 'end_try', 'end_try', 'end_try',
        *at(':l13', R, ':l12'), 'try_begin', 'gt :l13 0', *at(':l36', PR, ':l12'), 'store_mul :l37 :l13 :l36', 'val_sub omcs_budget :l37', 'val_add omcs_wk_out :l37', 'val_add :l5 :l37', 'party_add_members :l9 :l27 :l13', 'val_add :l4 :l13', 'end_try', 'end_try',
        'end_try', *[f'assign reg{k} :l{3 + k}' for k in range(5)]]
    return B


def life_scripts():
    B = {}; at_sh = f'call_script omcs_enter :l4 {SH}'
    # 생성 검사. 초안으로 → reg0 0 가능, 1 사용 불가·요새 아님, 2 정지, 3 대기 중이 아님, 4 군대 있음, 5 병력 없음, 6 예산. reg1 병력 비용
    B['omcs_army_check'] = ['store_script_param_1 :l0', *cmd_of(':l0', ':l1'), f'store_add :l2 {C0} :l0', *fget(':l3', S1, ':l1', C.C_STATE), *fget(':l4', S1, ':l1', C.C_LORD), 'assign :l5 0', 'call_script omcs_avail', 'assign :l6 reg0',
                            'call_script omcs_army_ok :l0', 'assign :l7 reg0', 'call_script omcs_plan -1 1 0', *sg(':l8', SUM_C), *sg(':l9', SUM_G), *sg(':l10', SUM_R), 'val_add :l9 :l10',
                            'try_begin', '!eq :l6 0', 'assign :l5 1', ELSE, '!eq omcs_remote 0', 'assign :l5 1', ELSE, '!eq oso_suspended 0', 'assign :l5 2', ELSE, 'eq :l7 1', 'assign :l5 4',
                            ELSE, f'!eq :l3 {C.CS_WAIT}', 'assign :l5 3', ELSE, 'eq :l4 1', 'assign :l5 3', ELSE, 'troop_slot_ge :l2 8 0', 'assign :l5 3', ELSE, '!gt :l9 0', 'assign :l5 5', ELSE, '!ge omcs_budget :l8', 'assign :l5 6', 'end_try',
                            'assign reg0 :l5', 'assign reg1 :l8']
    B['omcs_army_name'] = ['store_script_param_1 :l0', 'call_script omcs_army_ok :l0', 'try_begin', 'eq reg0 1', 'assign :l2 reg1', f'store_add :l3 {C0} :l0', 'str_store_troop_name 1 :l3', 'str_store_string 1 qstr_omcs_army_fmt', 'party_set_name :l2 1', 'end_try']
    # 거점 안으로 <파티> <거점>: 멈추고 붙인다(N5: 밖에 서 있으면 공격받는다)
    B['omcs_enter'] = ['store_script_param :l0 1', 'store_script_param :l1 2', 'party_set_ai_behavior :l0 0', 'party_set_ai_initiative :l0 0', 'party_get_attached_to :l2 :l0', 'try_begin', '!eq :l2 :l1', 'try_begin', 'ge :l2 0', 'party_detach :l0', 'end_try',
                       'party_attach_to_party :l0 :l1', 'end_try']
    B['omcs_army_create'] = [
        'store_script_param_1 :l0', 'assign :l9 0', 'call_script omcs_army_check :l0', 'try_begin', 'eq reg0 0', f'store_add :l1 {C0} :l0', *cmd_of(':l0', ':l2'), *army_of(':l0', ':l3'),
        f'spawn_around_party {SH} {C.PT}', 'assign :l4 reg0', 'party_clear :l4', 'call_script omcs_mode', 'assign :l5 reg1', 'party_set_faction :l4 :l5', 'party_set_slot :l4 0 0', f'party_set_slot :l4 {O.LORD_SLOT} -1',
        'store_current_hours :l6', f'party_set_slot :l4 {C.BORN_SLOT} :l6', 'party_add_leader :l4 :l1', 'troop_set_slot :l1 10 :l4', *fset(S2, ':l3', C.A_PARTY, ':l4'), *fset(S2, ':l3', C.A_BORN, ':l6'), *fset(S2, ':l3', C.A_FLAG, '0'), *fset(S2, ':l3', C.A_GROUP, '-1'), *fset(S2, ':l3', A_HOME, SH),
        *fset(S1, ':l2', C.C_STATE, str(C.CS_ARMY)), *fset(S1, ':l2', M.C_FAC, ':l5'), 'call_script omcs_order_clear :l0', 'call_script omcs_draft_save :l0', 'call_script omcs_army_name :l0', 'call_script omcs_banner :l4', at_sh,
        'call_script omcs_fill :l0 1 omcs_budget', 'assign :l7 reg1', 'assign :l8 reg2', *fset(S2, ':l3', A_LEFT, ':l7'), *fset(S2, ':l3', 20, 'omcs_c_ai_new'), *fset(S2, ':l3', 22, '1'), log('army_new', ':l1', ':l7', ':l8'),
        'str_store_troop_name 1 :l1', 'assign reg1 :l7', 'assign reg2 :l8', *O.paid_msg(':l8', 'omcs_ar_new', O.NOTE_NEWS), 'assign :l9 1', 'end_try', 'assign reg0 :l9']
    # 모집과 함께 편성할 때의 검사 → reg0 0 가능, 1~6 모집 사유, 7 병력 없음, 8 합계 예산. reg1 합계
    B['omcs_rc_army'] = ['call_script omcs_rc_check', 'assign :l0 reg0', 'assign :l1 reg1', 'try_begin', f'troop_slot_eq {S3} {D_WITH} 1', 'call_script omcs_plan -1 1 0', *sg(':l2', SUM_C), 'val_add :l1 :l2', 'eq :l0 0', *sg(':l3', SUM_G), *sg(':l4', SUM_R), 'val_add :l3 :l4',
                         'try_begin', '!gt :l3 0', 'assign :l0 7', ELSE, '!ge omcs_budget :l1', 'assign :l0 8', 'end_try', 'end_try', 'assign reg0 :l0', 'assign reg1 :l1']
    B['omcs_recruit_all'] = ['assign :l0 0', 'call_script omcs_rc_army', 'try_begin', 'eq reg0 0', 'call_script omcs_recruit', 'eq reg0 1', 'assign :l0 1', *ss(D_CMD, 'omcs_sel'),
                             'try_begin', f'troop_slot_eq {S3} {D_WITH} 1', 'call_script omcs_army_create omcs_sel', ELSE, 'call_script omcs_draft_save omcs_sel', 'end_try', 'end_try', 'assign reg0 :l0']
    # 명령할 수 있나 <지휘관> → reg0 0 가능, 1 군대 없음, 2 전투·공성 중, 3 사용 불가, 4 영주
    B['omcs_cmd_check'] = ['store_script_param_1 :l0', 'assign :l1 0', 'call_script omcs_avail', 'assign :l2 reg0', *cmd_of(':l0', ':l5'), *fget(':l6', S1, ':l5', C.C_LORD), 'call_script omcs_army_ok :l0', 'assign :l3 reg1',
                           'try_begin', 'eq reg0 0', 'assign :l1 1', ELSE, '!eq :l2 0', 'assign :l1 3', ELSE, 'eq :l6 1', 'assign :l1 4', ELSE, 'call_script omcs_sg_battle :l3', 'gt reg0 0', 'assign :l1 2', ELSE, *army_of(':l0', ':l7'), *fget(':l8', S2, ':l7', C.A_STATE), 'is_between :l8 6 8', 'assign :l1 2', 'end_try', 'assign reg0 :l1']
    # 요새로 부르는 명령 <지휘관> <귀환·보충·해산>
    B['omcs_cmd_home'] = ['store_script_param :l0 1', 'store_script_param :l1 2', 'call_script omcs_cmd_check :l0', 'assign :l2 reg0', 'try_begin', 'eq :l2 0', *army_of(':l0', ':l3'), *fset(S2, ':l3', 35, '0'), 'call_script omcs_order_clear :l0', *fset(S2, ':l3', C.A_CMD, ':l1'),
                          f'assign :l4 {ST_RETURN}', 'try_begin', f'eq :l1 {C.CMD_REINF}', f'assign :l4 {ST_REINF}', 'end_try', *fset(S2, ':l3', C.A_STATE, ':l4'), f'store_add :l5 {C0} :l0', log('cmd_order', ':l5', 0, 0), *fget(':l6', S2, ':l3', C.A_PARTY), 'call_script omcs_army_tick :l0 :l6', 'end_try', 'assign reg0 :l2']
    # 해산 실행 <지휘관>(요새에 있을 때): 병력은 주둔군, 지휘관은 대기 → reg0 옮긴 인원
    B['omcs_disband'] = ['store_script_param_1 :l0', 'assign :l1 0', 'call_script omcs_army_ok :l0', 'try_begin', 'eq reg0 1', 'assign :l2 reg1', 'party_get_num_companions :l1 :l2', 'val_sub :l1 1', f'store_add :l3 {C0} :l0', *army_of(':l0', ':l4'), *cmd_of(':l0', ':l5'), 'call_script omcs_loyal :l0 8',
                         'call_script omcs_party_home :l2', *[x for k, v in ((C.A_PARTY, 0), (C.A_BORN, 0), (C.A_FLAG, 0), (C.A_GROUP, -1)) for x in fset(S2, ':l4', k, v)], 'call_script omcs_order_clear :l0', 'troop_set_slot :l3 10 -1', *fset(S1, ':l5', C.C_STATE, str(C.CS_WAIT)),
                         log('cmd_disband', ':l3', ':l1', 0), 'str_store_troop_name 1 :l3', 'assign reg1 :l1', f'display_message qstr_omcs_ar_gone {MG}', 'end_try', 'assign reg0 :l1']
    # 1시간마다 <지휘관> <파티>(동결 아님, 영주 아님, 전투 아님)
    B['omcs_army_tick'] = [
        'store_script_param :l0 1', 'store_script_param :l1 2', *army_of(':l0', ':l2'), *fget(':l3', S2, ':l2', C.A_FLAG), *fget(':l4', S2, ':l2', C.A_CMD), 'call_script omcs_at_home :l1', 'assign :l5 reg0', f'store_add :l6 {C0} :l0',
        # 요새에 있을 때의 인원이 손실을 재는 기준. :l9 자율 작전이 싸우러 나가 있으면 요새 옆이라도 부르지 않는다
        'try_begin', 'eq :l5 1', 'party_get_num_companions :l10 :l1', 'val_sub :l10 1', *fset(S2, ':l2', A_LEFT, ':l10'), 'end_try', *fget(':l9', S2, ':l2', 28),
        'assign :l8 0', 'try_begin', f'eq :l4 {C.CMD_RETURN}', 'assign :l8 1', ELSE, f'eq :l4 {C.CMD_REINF}', 'assign :l8 1', 'end_try',
        'try_begin', f'eq :l4 {C.CMD_DISBAND}', 'try_begin', 'eq :l5 1', 'call_script omcs_disband :l0', ELSE, 'call_script omcs_go_home :l1', 'end_try',
        ELSE, f'eq :l3 {FLAG_UNPAID}', 'call_script omcs_go_home :l1',
        ELSE, 'eq :l8 1', 'call_script omcs_go_home :l1', 'try_begin', 'eq :l5 1', 'call_script omcs_order_clear :l0', 'str_store_troop_name 1 :l6', f'display_message qstr_omcs_ar_home {MG}',
        'try_begin', f'eq :l4 {C.CMD_REINF}', 'call_script omcs_fill_auto :l0 0', 'end_try', 'end_try',
        ELSE, 'eq :l4 0', 'eq :l5 1', '!eq :l9 1', 'call_script omcs_go_home :l1', *fget(':l7', S2, ':l2', A_AUTO), 'eq :l7 2', 'call_script omcs_fill_auto :l0 omcs_c_reserve',
        ELSE, 'gt :l4 0', 'call_script omcs_ai_guard :l0 :l1', 'eq reg0 0', 'call_script omcs_order_run :l0 :l1', 'end_try']
    # 설정대로 보충 <지휘관> <남길 예산> → reg0 늘어난 인원, reg1 비용
    B['omcs_fill_auto'] = ['store_script_param :l0 1', 'store_script_param :l1 2', 'call_script omcs_draft_load :l0', 'store_sub :l2 omcs_budget :l1', 'val_max :l2 0', 'call_script omcs_fill :l0 0 :l2', 'assign :l3 reg1', 'assign :l4 reg2',
                           'try_begin', 'gt :l3 0', f'store_add :l5 {C0} :l0', log('army_fill', ':l5', ':l3', ':l4'), 'str_store_troop_name 1 :l5', 'assign reg1 :l3', 'assign reg2 :l4', *O.paid_msg(':l4', 'omcs_ar_fill', MG), 'end_try', 'assign reg0 :l3', 'assign reg1 :l4']
    # 포로 탈출(D3): 하루마다. 잡은 부대가 없어졌으면 바로 풀린다
    B['omcs_escape'] = [f'try_for_range :l0 0 {C.N_CMD}', *cmd_of(':l0', ':l1'), *fget(':l2', S1, ':l1', C.C_STATE), f'eq :l2 {C.CS_PRISONER}', *fget(':l3', S1, ':l1', C.C_LORD), '!eq :l3 1', f'store_add :l4 {C0} :l0', 'troop_get_slot :l5 :l4 8', 'ge :l5 0', 'assign :l6 0',
                        'store_random_in_range :l7 0 1000', 'try_begin', 'party_is_active :l5', 'try_begin', '!ge :l7 omcs_c_escape', 'assign :l6 1', 'party_remove_prisoners :l5 :l4 1', 'end_try', ELSE, 'assign :l6 1', 'end_try', 'eq :l6 1',
                        'troop_set_slot :l4 8 -1', *fset(S1, ':l1', C.C_STATE, str(C.CS_WAIT)), log('cmd_escape', ':l4', 0, 0), 'str_store_troop_name 1 :l4', f'display_message qstr_omcs_ar_free {MG}', 'end_try']
    # 병력 넘기기(엔진 교환 화면). 메뉴 머리가 요청을 보고 연다
    B['omcs_xc_open'] = ['try_begin', f'troop_slot_ge {S3} {XC_REQ} 1', *sg(':l0', XC_REQ), *ss(XC_REQ, 0), 'val_sub :l0 1', 'call_script omcs_cmd_check :l0', 'eq reg0 0', 'call_script omcs_army_ok :l0', 'eq reg0 1', 'assign :l1 reg1', 'store_add :l2 :l0 1', *ss(XC_OPEN, ':l2'),
                         f'troop_set_slot {O.EXCHANGE_FLAG[0]} {O.EXCHANGE_FLAG[1]} 0', 'change_screen_exchange_members 0 :l1', 'end_try']
    # 닫힌 뒤: 지휘관은 군대로, 다른 영웅은 플레이어로, 최대 병력을 넘는 몫은 레벨 낮은 병종부터 플레이어로 → reg0 닫은 군대의 번호 + 1(없으면 0)
    B['omcs_xc_close'] = [*sg(':l0', XC_OPEN), 'try_begin', 'gt :l0 0', *ss(XC_OPEN, 0), 'store_sub :l1 :l0 1', *army_of(':l1', ':l2'), *fget(':l3', S2, ':l2', C.A_PARTY), f'store_add :l4 {C0} :l1', 'gt :l3 0', 'party_is_active :l3', 'party_get_template_id :l5 :l3', f'eq :l5 {C.PT}',
                          'try_begin', 'party_count_members_of_type :l6 p_main_party :l4', 'gt :l6 0', 'party_remove_members p_main_party :l4 1', 'party_add_leader :l3 :l4', 'end_try',
                          'party_get_num_companion_stacks :l7 :l3', 'try_for_range :l8 0 :l7', 'store_sub :l9 :l7 :l8', 'val_sub :l9 1', 'party_stack_get_troop_id :l10 :l3 :l9', 'troop_is_hero :l10', '!eq :l10 :l4', 'party_remove_members :l3 :l10 1', 'party_add_members p_main_party :l10 1', 'end_try',
                          *cmd_of(':l1', ':l11'), *fget(':l12', S1, ':l11', C.C_RANK), 'call_script omcs_rank_info :l12', 'assign :l13 reg2', 'party_get_num_companions :l14 :l3', 'val_sub :l14 1', 'val_sub :l14 :l13', 'assign :l20 0',
                          'try_for_range :l15 0 32', 'gt :l14 0', 'assign :l16 -1', 'assign :l17 1000', 'party_get_num_companion_stacks :l7 :l3', 'try_for_range :l8 0 :l7', 'party_stack_get_troop_id :l18 :l3 :l8', '!troop_is_hero :l18', 'store_character_level :l19 :l18', 'gt :l17 :l19', 'assign :l17 :l19', 'assign :l16 :l18', 'end_try',
                          'ge :l16 0', 'call_script omcs_move :l3 p_main_party :l16 :l14', 'val_sub :l14 reg0', 'val_add :l20 reg0', 'end_try',
                          'try_begin', 'gt :l20 0', 'assign reg1 :l20', f'display_message qstr_omcs_xc_over {O.NOTE_BAD}', 'end_try', 'end_try', 'assign reg0 :l0']
    # 요새 메뉴 머리 끝: 교환 화면에서 돌아왔으면 군대 화면으로, 요청이 있으면 연다
    B['omcs_sh_head'] = ['call_script omcs_xc_close', 'assign :l0 reg0', 'call_script omcs_avail', 'try_begin', 'gt :l0 0', 'eq reg0 0', 'store_sub omcs_sel :l0 1', 'assign omcs_remote 0', 'assign oso_confirm 0', 'start_presentation prsnt_omcs_army',
                         ELSE, 'eq :l0 0', 'call_script omcs_xc_open', 'end_try']
    # 만남 메뉴 머리: 만난 군대의 지휘관 → omcs_sel, s1 이름, s2 칭호, reg1·reg2 병력
    B['omcs_meet'] = ['call_script omcs_xc_close', 'call_script omcs_xc_open', 'assign :l0 -1', 'try_begin', 'gt g_encountered_party 0', 'party_is_active g_encountered_party', 'party_get_num_companion_stacks :l1 g_encountered_party', 'gt :l1 0', 'party_stack_get_troop_id :l2 g_encountered_party 0',
                      f'is_between :l2 {C0} {S1}', f'store_sub :l0 :l2 {C0}', 'end_try', 'call_script omcs_validate',
                      'try_begin', 'ge :l0 0', 'call_script omcs_army_ok :l0', 'eq reg0 1', 'assign :l3 reg1', 'eq :l3 g_encountered_party', 'assign omcs_sel :l0', 'call_script omcs_names :l0', *army_of(':l0', ':l4'), *fget(':l5', S2, ':l4', A_TARGET_N), 'party_get_num_companions :l6 :l3', 'val_sub :l6 1', 'assign reg1 :l6', 'assign reg2 :l5',
                      ELSE, 'leave_encounter', 'change_screen_return', 'end_try']
    return B


def money_scripts():
    nr = len(C.RANKS); B = {}
    # 유지비 <지휘관> → reg0 한 주(영주·군대 없음 0)
    B['omcs_upkeep'] = ['store_script_param_1 :l0', 'assign :l1 0', *cmd_of(':l0', ':l2'), *fget(':l3', S1, ':l2', C.C_LORD), 'call_script omcs_army_ok :l0', 'try_begin', 'eq reg0 1', '!eq :l3 1', 'assign :l4 reg1', 'party_get_num_companion_stacks :l5 :l4',
                        'try_for_range :l6 0 :l5', 'party_stack_get_troop_id :l7 :l4 :l6', '!troop_is_hero :l7', 'party_stack_get_size :l8 :l4 :l6', 'call_script oso_troop_wage :l7', 'val_mul reg0 :l8', 'val_add :l1 reg0', 'end_try', 'val_mul :l1 omcs_c_upkeep', 'val_div :l1 100', 'end_try', 'assign reg0 :l1']
    # 편성 계산 결과(600~)대로의 한 주 유지비 → reg0
    B['omcs_plan_upkeep'] = ['assign :l0 0', f'try_for_range :l1 0 {NU}', *at(':l2', TR, ':l1'), 'gt :l2 0', *at(':l3', W, ':l1'), 'gt :l3 0', 'call_script oso_troop_wage :l2', 'val_mul reg0 :l3', 'val_add :l0 reg0', 'end_try', 'val_mul :l0 omcs_c_upkeep', 'val_div :l0 100', 'assign reg0 :l0']
    # → reg0 주급 합, reg1 유지비 합, reg2 지휘관 수, reg3 군대 수(영주 제외)
    B['omcs_week_cost'] = [*[f'assign :l{k} 0' for k in range(4)], f'try_for_range :l4 0 {C.N_CMD}', *cmd_of(':l4', ':l5'), *fget(':l6', S1, ':l5', C.C_STATE), 'gt :l6 0', *fget(':l7', S1, ':l5', C.C_LORD), '!eq :l7 1', 'val_add :l2 1', 'call_script omcs_wage :l4', 'val_add :l0 reg0',
                           'call_script omcs_army_ok :l4', 'eq reg0 1', 'val_add :l3 1', 'call_script omcs_upkeep :l4', 'val_add :l1 reg0', 'end_try', *[f'assign reg{k} :l{k}' for k in range(4)]]
    # 주간 정산(OSO 정산 바로 뒤): 높은 계급부터 유지비·주급. 유지비를 못 낸 군대는 요새로 돌아와 대기(A106), 주급을 못 내면 미납 주 수와 충성도만
    B['omcs_settle'] = [
        'try_begin', 'eq omcs_off 0', 'call_script omcs_validate', 'assign :l0 0', 'assign :l1 0', 'assign :l2 0', 'assign :l22 0',
        'try_for_range :l3 0 2', 'assign :l21 :l3', 'try_begin', '!eq omcs_c_payfirst 0', 'store_sub :l21 1 :l3', 'end_try',
        f'try_for_range :l23 0 {nr}', f'store_sub :l24 {nr - 1} :l23', f'try_for_range :l4 0 {C.N_CMD}', *cmd_of(':l4', ':l5'), *fget(':l6', S1, ':l5', C.C_STATE), 'gt :l6 0', *fget(':l7', S1, ':l5', C.C_RANK), 'eq :l7 :l24', *fget(':l8', S1, ':l5', C.C_LORD), '!eq :l8 1',
        'call_script omcs_army_ok :l4', 'assign :l26 reg0', 'assign :l9 reg1',
        'try_begin', 'eq :l21 0', 'eq :l26 1', 'call_script omcs_upkeep :l4', 'assign :l10 reg0', *army_of(':l4', ':l11'), *fget(':l12', S2, ':l11', C.A_FLAG), 'store_mod :l13 :l12 2',
        'try_begin', 'ge omcs_budget :l10', 'val_sub omcs_budget :l10', 'val_add omcs_wk_up :l10', 'val_add :l0 :l10', 'try_begin', 'eq :l13 1', 'val_sub :l12 1', *fset(S2, ':l11', C.A_FLAG, ':l12'), 'end_try',
        ELSE, 'val_add :l22 1', 'try_begin', 'eq :l13 0', 'val_add :l12 1', *fset(S2, ':l11', C.A_FLAG, ':l12'), f'store_add :l14 {C0} :l4', log('army_unpaid', ':l14', 0, ':l10'), 'end_try',
        # 미납으로 거두는 명령은 그룹 임무를 마친 것으로 적지 않는다(최종 검수 OMCS-C02, OMCS_06_NEXT K9): 거두기 전에 칸 35(그룹이 내린 명령)를 0으로.
        # 그래야 다음 정산에 낸 뒤 omcs_gr_run이 같은 임무를 다시 준다
        *fget(':l25', S2, ':l11', C.A_CMD), 'try_begin', f'!eq :l25 {C.CMD_DISBAND}', *fset(S2, ':l11', 35, '0'), 'call_script omcs_order_clear :l4', 'end_try', 'call_script omcs_loyal :l4 3', 'party_get_battle_opponent :l15 :l9', 'try_begin', '!gt :l15 0', 'call_script omcs_go_home :l9', 'end_try', 'end_try',
        ELSE, 'eq :l21 1', 'call_script omcs_wage :l4', 'assign :l10 reg0',
        'try_begin', 'ge omcs_budget :l10', 'val_sub omcs_budget :l10', 'val_add omcs_wk_pay :l10', 'val_add :l1 :l10', *fset(S1, ':l5', M.C_UNPAID, '0'), 'call_script omcs_loyal :l4 2', 'call_script omcs_loyal :l4 11',
        ELSE, 'val_add :l2 1', *fget(':l16', S1, ':l5', M.C_UNPAID), 'val_add :l16 1', *fset(S1, ':l5', M.C_UNPAID, ':l16'), 'call_script omcs_loyal :l4 3', 'end_try', 'end_try', 'end_try', 'end_try', 'end_try',
        'store_add :l17 :l0 :l1', 'try_begin', 'gt :l17 0', log('cmd_settle', 0, 0, ':l17'), 'assign reg1 :l0', 'assign reg2 :l1', f'display_message qstr_omcs_st_paid {MG}', 'end_try',
        'try_begin', 'gt :l22 0', 'assign reg1 :l22', f'display_message qstr_omcs_st_up {RD}', 'end_try', 'try_begin', 'gt :l2 0', 'assign reg1 :l2', f'display_message qstr_omcs_st_wage {RD}', 'end_try', 'end_try',
        *[x for k in ('in', 'out', 'pay', 'up') for x in (f'assign omcs_lw_{k} omcs_wk_{k}', f'assign omcs_wk_{k} 0')]]
    return B


def view_scripts():
    B = {}
    flt = [(1, ['eq :l10 1']), (2, ['eq :l10 0']), (3, ['is_between :l4 1 4']), (4, ['eq :l4 4']), (5, ['is_between :l4 5 8']), (6, ['!ge :l6 :l5']), (7, ['eq :l4 10']), (8, ['eq :l4 11'])]
    # 군대 목록: 거르기 → store_3 800~(지휘관 번호순). reg0 수. :l10 = 작전 중으로 볼 군대(명령을 하는 중이거나 영주의 군대)
    B['omcs_army_list'] = ['assign :l0 0', f'try_for_range :l1 0 {C.N_CMD}', 'call_script omcs_army_ok :l1', 'eq reg0 1', 'assign :l2 reg1', *army_of(':l1', ':l3'), *fget(':l4', S2, ':l3', C.A_STATE), *fget(':l5', S2, ':l3', A_TARGET_N), 'party_get_num_companions :l6 :l2', 'val_sub :l6 1',
                           *cmd_of(':l1', ':l11'), *fget(':l9', S1, ':l11', C.C_LORD), 'assign :l10 0', 'try_begin', 'gt :l4 0', 'assign :l10 1', ELSE, 'eq :l9 1', 'assign :l10 1', 'end_try', 'assign :l7 0',
                           'try_begin', 'eq omcs_al_flt 0', 'assign :l7 1', *[x for k, c in flt for x in (ELSE, f'eq omcs_al_flt {k}', *c, 'assign :l7 1')], 'end_try',
                           'eq :l7 1', f'store_add :l8 {AL_AT} :l0', f'troop_set_slot {S3} :l8 :l1', 'val_add :l0 1', 'end_try', f'troop_set_slot {S3} {AL_N} :l0', 'assign reg0 :l0']
    # 승인 대기 수(자동 보충 = 승인 후, 요새에 있고 병력이 모자람) → reg0
    B['omcs_pending'] = ['assign :l0 0', f'try_for_range :l1 0 {C.N_CMD}', 'call_script omcs_army_ok :l1', 'eq reg0 1', 'assign :l2 reg1', *army_of(':l1', ':l3'), *fget(':l4', S2, ':l3', A_AUTO), 'eq :l4 1', *fget(':l5', S2, ':l3', A_TARGET_N), 'party_get_num_companions :l6 :l2', 'val_sub :l6 1', '!ge :l6 :l5',
                         'call_script omcs_at_home :l2', 'eq reg0 1', 'val_add :l0 1', 'end_try', 'assign reg0 :l0']
    # <지휘관> → s3 상태(동결·유지비 부족이 먼저), s5 위치
    B['omcs_army_state'] = ['store_script_param_1 :l0', *army_of(':l0', ':l1'), *fget(':l2', S2, ':l1', C.A_STATE), 'str_store_string 3 qstr_omcs_as_0', *disp(':l2', len(STATES), lambda i: [f'str_store_string 3 qstr_omcs_as_{i}']), 'try_begin', 'eq :l2 0', *cmd_of(':l0', ':l98'), *fget(':l99', S1, ':l98', C.C_LORD), 'eq :l99 1', 'str_store_string 3 qstr_omcs_as_free', 'end_try', *fget(':l3', S2, ':l1', C.A_CMD), 'try_begin', f'eq :l3 {C.CMD_DISBAND}', 'str_store_string 3 qstr_omcs_as_dis', 'end_try',
                            *fget(':l3', S2, ':l1', C.A_FLAG), 'try_begin', f'ge :l3 {C.FLAG_FROZEN}', 'str_store_string 3 qstr_omcs_as_frz', ELSE, 'eq :l3 1', 'str_store_string 3 qstr_omcs_as_unp', 'end_try',
                            'str_store_string 5 qstr_omcs_at_map', 'call_script omcs_army_ok :l0', 'try_begin', 'eq reg0 1', 'assign :l4 reg1', 'party_get_battle_opponent :l5 :l4', 'party_get_attached_to :l6 :l4', 'try_begin', 'gt :l5 0', 'str_store_string 5 qstr_omcs_at_fight', ELSE, 'ge :l6 0', 'str_store_party_name 5 :l6',
                            ELSE, f'store_distance_to_party_from_party :l7 :l4 {SH}', f'assign :l8 {SH}', f'try_for_range :l9 {C.CENTERS[0]} {C.CENTERS[1]}', 'store_distance_to_party_from_party :l10 :l4 :l9', '!ge :l10 :l7', 'assign :l7 :l10', 'assign :l8 :l9', 'end_try',
                            'str_store_party_name 5 :l8', 'str_store_string 5 qstr_omcs_at_near', 'end_try', 'end_try']
    return B


NAMES = ['omcs_units', 'omcs_class', 'omcs_row', 'omcs_rank_info', 'omcs_draft_ratio', 'omcs_draft_new', 'omcs_draft_load', 'omcs_draft_save', 'omcs_draft_clamp', 'omcs_compose', 'omcs_price', 'omcs_avail_row', 'omcs_plan', 'omcs_move', 'omcs_move_fit', 'omcs_swap', 'omcs_at_home', 'omcs_fill',
         'omcs_army_check', 'omcs_army_name', 'omcs_enter', 'omcs_army_create', 'omcs_rc_army', 'omcs_recruit_all', 'omcs_cmd_check', 'omcs_cmd_home', 'omcs_disband', 'omcs_army_tick', 'omcs_fill_auto', 'omcs_escape', 'omcs_xc_open', 'omcs_xc_close', 'omcs_sh_head', 'omcs_meet',
         'omcs_upkeep', 'omcs_plan_upkeep', 'omcs_week_cost', 'omcs_settle', 'omcs_army_list', 'omcs_pending', 'omcs_army_state']
TEXTS = [('army_fmt', '{s1} 부대'), ('ar_new', '{s1}: 군대를 편성했습니다. (병력 {reg1}명, 군사 예산 -{reg2} 디나르)'), ('ar_gone', '{s1}: 군대를 해산했습니다. (병력 {reg1}명은 요새 주둔군으로)'), ('ar_home', '{s1}: 요새에 돌아왔습니다.'),
         ('ar_fill', '{s1}: 병력 {reg1}명을 보충했습니다. (군사 예산 -{reg2} 디나르)'), ('ar_free', '{s1}: 포로에서 풀려났습니다.'), ('st_paid', '군사 정산: 유지비 {reg1}, 주급 {reg2} 디나르를 군사 예산에서 냈습니다.'),
         ('st_up', '군사 예산 부족: 유지비를 내지 못한 군대 {reg1}개가 요새로 돌아와 기다립니다.'), ('st_wage', '군사 예산 부족: 지휘관 {reg1}명의 주급을 내지 못했습니다.'), ('xc_over', '최대 병력을 넘는 {reg1}명이 부대로 돌아왔습니다.'),
         *[(f'as_{i}', s) for i, s in enumerate(STATES)], ('as_free', '스스로 활동'), ('as_frz', '동결'), ('as_unp', '유지비 부족'), ('as_dis', '해산 귀환'), ('at_map', '지도'), ('at_fight', '전투 중'), ('at_near', '{s5} 근처'),
         *[(f'cls_{i}', s) for i, s in enumerate(CLASSES)],
         ('mt_title', '{s1}({s2})의 군대를 만났습니다.^^병력 {reg1}/{reg2}명'), ('mt_xc', '병력을 주고받는다.'), ('mt_info', '군대를 살펴본다.'), ('mt_follow', '나를 따라오게 한다.'), ('mt_order', '명령을 내린다.'), ('mt_leave', '떠난다.'), ('mt_talk', '대화한다.')]


def menu_lines(blk, txt):
    """만남 메뉴(목록 끝)."""
    q = dict(TEXTS); hd = blk(['call_script omcs_meet'], MENU)
    opt = lambda n, c, s: f'mno_omcs_mt_{n} {blk(c, n) if c else 0} {txt(q["mt_" + n])} {blk(s, n)} . '  # noqa: E731
    o = [opt('xc', ['call_script omcs_cmd_check omcs_sel', 'eq reg0 0'], ['store_add :l0 omcs_sel 1', f'troop_set_slot {S3} {XC_REQ} :l0', f'jump_to_menu {MENU}']),
         opt('info', ['call_script omcs_avail', 'eq reg0 0'], ['assign omcs_remote 1', 'assign oso_confirm 0', 'assign omcs_cp_back 1', 'start_presentation prsnt_omcs_army']),
         opt('follow', ['call_script omcs_order_check omcs_sel 1', 'eq reg0 0'], ['call_script omcs_order_set omcs_sel 1 0 0', f'store_add :l0 {C0} omcs_sel', 'str_store_troop_name 1 :l0', 'str_store_string 3 qstr_omcs_oc_1', f'display_message qstr_omcs_od_set {MG}', 'leave_encounter', 'change_screen_return']),
         opt('order', ['call_script omcs_avail', 'eq reg0 0'], ['assign omcs_remote 1', 'assign oso_confirm 0', 'assign omcs_cp_back 1', 'start_presentation prsnt_omcs_orders']),
         opt('talk', [f'store_add :l0 {C0} omcs_sel', 'troop_slot_eq :l0 2 2'], ['call_script setup_party_meeting g_encountered_party']),
         opt('leave', [], ['leave_encounter', 'change_screen_return'])]
    return [f'{MENU} 0 {txt(q["mt_title"])} none {hd} {len(o)}', ' ' + ''.join(o)]
