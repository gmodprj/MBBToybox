"""전장 지휘의 저장 편성(3단계, docs/rtc/RTC_03_UNITS_PLAN.md 4-3절). rtc_patch.py(빌드 19단계)가 부른다. 따로 돌리지 않는다.

- `부대 편성` 화면(야영 → 행동 → 모드 기능, 전장 지휘 설정 화면): 병종마다 '비율'이나 '인원'으로 보낼 부대를 4개까지, 동료는 부대 하나를 정한다.
  편집은 버퍼(대역 병종의 슬롯)에서 하고 `적용`에서만 병종 슬롯에 적는다. 병종 슬롯은 게임을 저장할 때 세이브에 남는다.
- 전투: 내 부대(p_main_party)의 병사가 나오면 다음 프레임에 병사마다 한 번 배정한다(rtc_fo_deal). 증원도 같은 누계를 이어 쓴다.
  정한 대형은 나누기와 같은 표시(SLOT_UN)로 지키고, 편성대로 버튼은 저장 편성으로 되돌린다(SLOT_FP).
- 규칙이 없는 병종은 건드리지 않는다. 모르는 값·합이 맞지 않는 비율은 규칙 없음으로 다루고 값은 지우지 않는다.

병종 슬롯 다섯(SL~SL+4): 첫째 0 = 규칙 없음, 아니면 10 x 형식 판(1) + 방식(1 비율, 2 인원, 3 동료). 나머지 넷 0 = 빈 줄, 아니면 (부대 번호 + 1) x 10000 + 값.
부대 번호 = 병과 + 9 x 분대 번호(분대가 없는 지금은 속한 병과로 읽는다).
함수의 R은 rtc_patch 모듈이다(서로 불러오지 않게 넘겨받는다)."""
import rtc_split as SP
import rtc_units as UN

iff, get, put, base, ELSE, ME, bit, mine = UN.iff, UN.get, UN.put, UN.base, UN.ELSE, SP.ME, SP.bit, SP.mine

SL = 980                                  # 병종 슬롯 980~984(port_features.SLOT_RESERVED에 올려 둠)
VER, UNIT, UNITS, NR = 10, 10000, 81, 4   # 형식 판 x 10, 부대 번호의 자리, 부대 번호의 수(병과 9 x 분대 0~8), 줄 수
M_PCT, M_NUM, M_HERO = 1, 2, 3

# 병사 슬롯: 배정을 거침(1), 저장 편성이 정한 대형+1(0 = 없음). SLOT_FP는 rtc_split이 편성대로에서 읽는다
SLOT_FD, SLOT_FP = 1227, SP.SLOT_FP
# 플레이어 에이전트 슬롯: 저장 편성으로 정한 병사가 있음, 규칙 표의 줄 수, 예약(보낼 곳으로 잡은 대형의 비트), 처음 배정을 마침
S_FO, S_FN, S_RSV, S_F1 = SP.S_FO, 3112, SP.S_RSV, 3114
FB, FW, FMAX = 5000, 3 + 3 * NR, 120      # 규칙 표: 병종, 방식, 나온 수, (대형, 값, 보낸 수) x 4
FL_NEW, FL_DUE = 64, 128                  # rtc_fl 비트: 병사가 나왔음, 다음 프레임에 배정할 것(병종 선택·명령은 상위 비트)
IP_ON = 990                               # 원본 Immersive 배치: 줄 번호를 받았음(에이전트 슬롯)

# ---- 화면의 상태: 대역 병종의 슬롯(전역 변수 자리가 없다). 머리, 복사한 규칙, 미리 보기, 오버레이 번호, 줄마다 EW칸
F_N, F_SEL, F_PAGE, F_FROM, F_CP = range(1500, 1505)      # 줄 수, 고른 줄, 쪽, 온 곳(0 야영, 1 설정), 복사한 것(0 없음, 1 병종, 2 동료)
F_CLIP, PV, UI, EB, EW, EMAX = 1505, 1520, 1530, 1600, 14, 150
E_TRP, E_CNT, E_CLS, E_HERO, E_CHG, E_MODE, E_ROW = range(7)      # 병종, 인원, 부대 창의 병과, 영웅, 바뀜, 방식, (부대 -1 없음, 값) x 4
ROWS = 9
U_PREV, U_NEXT, U_MODE, U_LT, U_GT, U_NUM, U_COPY, U_PASTE, U_OK, U_CANCEL, U_SUM, U_FOOT, U_PV, U_END = 9, 10, 11, 14, 18, 22, 26, 27, 28, 29, 30, 31, 32, 41

NAMES = ['rtc_fo_rule', 'rtc_fo_next', 'rtc_fo_deal', 'rtc_fo_open', 'rtc_fo_sum', 'rtc_fo_preview', 'rtc_fo_show', 'rtc_fo_apply']
SCREEN = 'prsnt_rtc_form'
CAMP_MENU, CAMP_OPT, CAMP_AFTER = 'menu_camp_action', 'mno_rtc_camp', 'mno_omcs_camp'      # 21단계가 '모드 기능' 메뉴로 옮긴다
CAMP_TEXT = '부대 편성 (전장 지휘)'
TEXTS = [     # 2026-12-14(끝에만): 저장 편성
    ('f_open', '부대 편성'), ('c_rsv', '예약'),
    ('f_h1', '병종과 동료'), ('f_h2', '인원'), ('f_h3', '부대 창'), ('f_h4', '규칙'),
    ('f_none', '없음'), ('f_mpct', '비율'), ('f_mnum', '인원'), ('f_mhero', '지정'), ('f_m0', '나누지 않음'),
    ('f_page', '{reg1} / {reg2}'), ('f_prev', '이전'), ('f_next', '다음'),
    ('f_info', '지금 {reg2}명, 부대 창의 병과: {reg1} {s1}'), ('f_name', '{s5}'),
    ('f_to', '보낼 곳 {reg1}'), ('f_hto', '부대'), ('f_asis', '부대 창대로'), ('f_pct', '%'), ('f_men', '명'),
    ('f_copy', '규칙 복사'), ('f_paste', '붙여넣기'), ('f_ok', '적용'), ('f_esc', 'Esc: 적용하지 않고 닫기'), ('f_close', '닫기'),
    ('f_s0', '모두 부대 창의 병과에 섭니다.'), ('f_sh', '이 동료가 설 부대를 고릅니다.'),
    ('f_s100', '합계 100%'), ('f_slow', '합계 {reg1}%: {reg2}%를 더 정하세요.'), ('f_shigh', '합계 {reg1}%: {reg2}%를 줄이세요.'), ('f_szero', '모두 0이면 나누지 않습니다.'),
    ('f_sleft', '나머지 {reg1}명은 부대 창의 병과에 섭니다.'), ('f_sall', '요청 {reg1}명, 보유 한도 {reg2}명 배치'),
    ('f_pv', '부대 카드 미리 보기 (지금 부대가 모두 나올 때)'), ('f_num', '{reg1}'), ('f_dash', '-'),
    ('f_chg', '적용하지 않은 병종 {reg1}개'),
    ('f_n1', '적용은 지금 게임의 값만 바꿉니다. 게임을 저장해야 남습니다.'),
    ('f_n2', '내 부대의 병사와 증원이 전투에 나올 때 배정합니다.'),
    ('f_n3', '규칙이 없는 병종은 부대 창의 병과에 그대로 섭니다.'),
    ('f_noff', '전장 지휘 사용이 꺼져 있어 전투에서 배정하지 않습니다.'),
    ('f_empty', '부대에 병종이나 동료가 없습니다.'),
    ('f_bad', '부대 편성: {s5}의 비율 합이 100%가 아니어서 적용하지 않았습니다.'),
    ('f_done', '부대 편성: 병종 {reg1}개의 규칙을 적용했습니다. 게임을 저장하면 남습니다.'),
    ('f_same', '부대 편성: 바꾼 규칙이 없습니다.'),
    ('f_copied', '부대 편성: {s5}의 규칙을 복사했습니다.'),
    ('f_noclip', '부대 편성: 먼저 다른 병종에서 규칙을 복사하세요.'),
    ('f_kind', '부대 편성: 병종의 규칙은 병종에만, 동료의 부대는 동료에게만 붙여넣을 수 있습니다.'),
]


# ------------------------------------------------------------------ 규칙과 배정
def rule(R):
    """인자 1 = 병종. reg0 = 방식(0 규칙 없음이거나 알 수 없는 값, 1 비율, 2 인원, 3 동료), reg1~reg4 = 보낼 대형 0~8(-1 빈 줄), reg5~reg8 = 값. 슬롯은 읽기만 한다."""
    row = [x for i in range(NR) for x in (
        f'troop_get_slot :l6 :l0 {SL + 1 + i}',
        'try_begin', 'eq :l6 0', ELSE, 'gt :l6 0', f'store_div :l7 :l6 {UNIT}', f'store_mod :l8 :l6 {UNIT}', f'is_between :l7 1 {UNITS + 1}', 'gt :l8 0',
        'val_sub :l7 1', f'store_mod reg{1 + i} :l7 9', f'assign reg{5 + i} :l8', 'val_add :l3 :l8', 'val_add :l4 1', ELSE, 'assign :l5 1', 'end_try')]
    return ['store_script_param_1 :l0', 'assign reg0 0', *[f'assign reg{1 + i} -1' for i in range(NR)], *[f'assign reg{5 + i} 0' for i in range(NR)],
            'assign :l3 0', 'assign :l4 0', 'assign :l5 0', 'assign :l2 0',
            *iff(f'troop_get_slot :l1 :l0 {SL}', f'is_between :l1 {VER + 1} {VER + 4}', f'val_sub :l1 {VER}', *iff('troop_is_hero :l0', 'assign :l2 1'), *row, 'eq :l5 0',
                 'try_begin', f'eq :l1 {M_HERO}', 'eq :l2 1', 'ge reg1 0', f'assign reg0 {M_HERO}',
                 ELSE, f'eq :l1 {M_PCT}', 'eq :l2 0', 'eq :l3 100', f'assign reg0 {M_PCT}',
                 ELSE, f'eq :l1 {M_NUM}', 'eq :l2 0', 'gt :l4 0', f'assign reg0 {M_NUM}', 'end_try')]


def fnext(R):
    """인자 1 = 병종: 이 전투에서 그 병종이 한 명 더 나왔다. reg0 = 보낼 대형(-1이면 부대 창의 병과 그대로).
    비율: 나온 수 x 비율 - 100 x 보낸 수가 가장 큰 곳(같으면 앞줄). 인원: 앞줄부터 정한 수를 채우고 나머지는 그대로. 규칙은 그 병종이 처음 나올 때 표에 옮겨 적는다."""
    at = lambda o, n: [f'store_add :l5 :l2 {n}', f'agent_get_slot {o} :l9 :l5']  # noqa: E731
    cell = lambda i, n: 3 + 3 * i + n  # noqa: E731
    add = ['call_script rtc_fo_rule :l0', 'gt reg0 0', *base(':l2', ':l1', FB, FW), 'agent_set_slot :l9 :l2 :l0',
           *[x for n, v in ((1, 'reg0'), (2, 0), *[(cell(i, n), v) for i in range(NR) for n, v in ((0, f'reg{1 + i}'), (1, f'reg{5 + i}'), (2, 0))])
             for x in (f'store_add :l5 :l2 {n}', f'agent_set_slot :l9 :l5 {v}')], 'val_add :l1 1', *put(S_FN, ':l1')]
    pct = ['assign :l11 -1000000', *[x for i in range(NR) for x in iff(*at(':l12', cell(i, 0)), 'ge :l12 0', *at(':l13', cell(i, 1)), 'val_mul :l13 :l4', *at(':l14', cell(i, 2)), 'val_mul :l14 100',
                                                                         'val_sub :l13 :l14', 'gt :l13 :l11', 'assign :l11 :l13', f'assign :l15 {cell(i, 0)}')]]
    num = [x for i in range(NR) for x in iff('eq :l15 -1', *at(':l12', cell(i, 0)), 'ge :l12 0', *at(':l13', cell(i, 1)), *at(':l14', cell(i, 2)), '!ge :l14 :l13', f'assign :l15 {cell(i, 0)}')]
    return ['store_script_param_1 :l0', 'assign :l20 -1',
            *iff(*ME, *get(':l1', S_FN), 'assign :l2 -1', 'try_for_range :l3 0 :l1', *base(':l4', ':l3', FB, FW), 'agent_slot_eq :l9 :l4 :l0', 'assign :l2 :l4', 'end_try',
                 *iff('eq :l2 -1', f'!ge :l1 {FMAX}', *add), 'gt :l2 0',
                 *at(':l4', 2), 'val_add :l4 1', 'agent_set_slot :l9 :l5 :l4', *at(':l3', 1), 'assign :l15 -1',
                 'try_begin', f'eq :l3 {M_PCT}', *pct, ELSE, f'eq :l3 {M_NUM}', *num, ELSE, f'assign :l15 {cell(0, 0)}', 'end_try',
                 'ge :l15 0', 'val_add :l15 :l2', 'agent_get_slot :l20 :l9 :l15', 'val_add :l15 2', *UN.add1(':l15')),
            'assign reg0 :l20']


def deal(R):
    """아직 배정하지 않은 내 병사를 규칙대로 배정한다(병사마다 한 번). 원본의 생성 처리(팀·장비·병과)가 끝난 다음 프레임에 부르고, 나누기(rtc_un_new)와 배치(rtc_dep_enter)는 그 앞에 남은 배정을 먼저 부른다.
    처음 부를 때 보낼 곳으로 잡은 대형을 적고(카드의 예약), Immersive 배치 계획으로 이미 줄을 세웠으면 줄 번호를 처음부터 다시 받게 한다."""
    ip = lambda a: [f'agent_slot_eq {a} {IP_ON} 1', f'agent_set_slot {a} {IP_ON} 0', *iff('!eq rtc_dep 2', f'agent_clear_scripted_mode {a}')]  # noqa: E731
    rsv = ['assign :l21 0', 'party_get_num_companion_stacks :l22 p_main_party', 'try_for_range :l23 0 :l22', 'party_stack_get_troop_id :l24 p_main_party :l23', 'call_script rtc_fo_rule :l24', 'gt reg0 0',
           *[x for i in range(NR) for x in iff(f'ge reg{1 + i} 0', *bit(':l25', f'reg{1 + i}', ':l26'), 'val_or :l21 :l25')], 'end_try', *put(S_RSV, ':l21')]
    return iff(*ME, *[x for b in (FL_NEW, FL_DUE) for x in (f'val_or rtc_fl {b}', f'val_sub rtc_fl {b}')], 'agent_get_team :l0 :l9', 'assign :l20 0', f'troop_get_slot :l27 trp_player {R.IP_PLAN}',
               *get(':l28', S_F1), *iff('eq :l28 0', *rsv),
               'try_for_agents :l8', f'agent_slot_eq :l8 {SLOT_FD} 0', *mine(':l8', ':l0', ':l3'), '!eq :l8 rtc_dec', f'agent_set_slot :l8 {SLOT_FD} 1',
               'agent_get_party_id :l4 :l8', 'eq :l4 p_main_party', 'agent_get_troop_id :l6 :l8', 'call_script rtc_fo_next :l6', 'assign :l7 reg0', 'ge :l7 0',
               'call_script rtc_un_put :l8 :l7 2', *put(S_FO, 1), '!eq :l7 :l3', 'val_add :l20 1', *iff('gt :l27 0', *ip(':l8')), 'end_try',
               *iff('eq :l28 0', *put(S_F1, 1), 'gt :l20 0', 'gt :l27 0', *[f'troop_set_slot trp_player {R.IP_SLOTS[1] + k} 0' for k in range(4)],
                    'try_for_agents :l8', 'agent_is_alive :l8', 'agent_is_human :l8', 'agent_get_team :l2 :l8', 'eq :l2 :l0', f'agent_set_slot :l8 {IP_ON} 0', 'end_try'),
               *iff('gt :l20 0', 'assign rtc_mkf -1'))


def pending():
    """남은 배정이 있으면 먼저 한다."""
    return iff(f'store_and :l99 rtc_fl {FL_NEW | FL_DUE}', 'gt :l99 0', 'call_script rtc_fo_deal')


def triggers(R):
    """병사가 나오면 깃발만 세우고(원본 생성 트리거 뒤), 다음 프레임에 배정한다. 전투 시작은 시작 트리거가 깃발을 세운다."""
    return [((R.SPAWN_TRIGGER, '0.000000', '0.000000'), ['eq rtc_on 1'], [f'val_or rtc_fl {FL_NEW}']),
            (('0.000000', '0.000000', '0.000000'), ['eq rtc_on 1', f'store_and :l1 rtc_fl {FL_NEW | FL_DUE}', 'gt :l1 0'],
             ['try_begin', f'store_and :l1 rtc_fl {FL_DUE}', 'gt :l1 0', 'call_script rtc_fo_deal',
              ELSE, f'val_sub rtc_fl {FL_NEW}', f'val_or rtc_fl {FL_DUE}', 'end_try'])]


# ------------------------------------------------------------------ 편집 버퍼
def T(R):
    return R.DECOY_TRP if R.DECOY else R.DECOY_MODEL      # 대역을 뺀 시험용 빌드는 DFES 저장 병종의 뒤쪽 칸(DFES는 앞 1,400칸 안을 쓴다)


def tget(R, out, n):
    return [f'troop_get_slot {out} {T(R)} {n}']


def tput(R, n, v):
    return [f'troop_set_slot {T(R)} {n} {v}']


def eget(R, out, b, n, t=':l90'):
    """out = 편집 줄(첫 칸 b)의 n번째 칸."""
    return [f'store_add {t} {b} {n}', f'troop_get_slot {out} {T(R)} {t}']


def eput(R, b, n, v, t=':l90'):
    return [f'store_add {t} {b} {n}', f'troop_set_slot {T(R)} {t} {v}']


def fopen(R):
    """화면을 열기 앞: 인자 1 = 온 곳(0 야영 메뉴, 1 설정 화면). 지금 부대의 병종과 동료(플레이어 제외), 저장된 규칙을 버퍼로 옮긴다."""
    return ['store_script_param_1 :l0', *tput(R, F_FROM, ':l0'), *tput(R, F_SEL, 0), *tput(R, F_PAGE, 0), *tput(R, F_CP, 0), 'assign :l1 0',
            'party_get_num_companion_stacks :l2 p_main_party', 'try_for_range :l3 0 :l2', f'!ge :l1 {EMAX}', 'party_stack_get_troop_id :l4 p_main_party :l3', '!eq :l4 trp_player',
            'party_stack_get_size :l5 p_main_party :l3', 'troop_get_class :l6 :l4', 'val_clamp :l6 0 9', 'assign :l7 0', *iff('troop_is_hero :l4', 'assign :l7 1'), *base(':l10', ':l1', EB, EW),
            *[x for n, v in ((E_TRP, ':l4'), (E_CNT, ':l5'), (E_CLS, ':l6'), (E_HERO, ':l7'), (E_CHG, 0)) for x in eput(R, ':l10', n, v)], 'call_script rtc_fo_rule :l4', *eput(R, ':l10', E_MODE, 'reg0'),
            *iff('eq reg0 0', *[x for i in range(NR) for x in (f'assign reg{1 + i} -1', f'assign reg{5 + i} 0')]),
            *[x for i in range(NR) for x in (*eput(R, ':l10', E_ROW + 2 * i, f'reg{1 + i}'), *eput(R, ':l10', E_ROW + 2 * i + 1, f'reg{5 + i}'))], 'val_add :l1 1', 'end_try', *tput(R, F_N, ':l1')]


def fsum(R):
    """인자 1 = 편집 줄의 첫 칸. reg0 = 보낼 곳이 있는 줄의 값 합."""
    return ['store_script_param_1 :l0', 'assign reg0 0', *[x for i in range(NR) for x in iff(*eget(R, ':l1', ':l0', E_ROW + 2 * i), 'ge :l1 0', *eget(R, ':l2', ':l0', E_ROW + 2 * i + 1), 'val_add reg0 :l2')]]


def preview(R):
    """PV~PV+8 = 지금 부대가 모두 나왔을 때 대형마다의 인원(플레이어 제외). 배정(rtc_fo_next)과 같은 셈이다: 비율은 100명마다 꼭 맞으므로 나머지만 한 명씩 나눈다. 합이 100이 아닌 비율은 나누지 않은 것으로 본다."""
    give = lambda d, n: [f'store_add :l91 {d} {PV}', f'troop_get_slot :l92 {T(R)} :l91', f'val_add :l92 {n}', f'troop_set_slot {T(R)} :l91 :l92']  # noqa: E731
    rows = range(NR)
    pct = ['store_div :l20 :l4 100', 'store_mod :l21 :l4 100',
           *[x for i in rows for x in (f'assign :l{30 + i} 0', *iff(f'ge :l{40 + i} 0', f'store_mul :l22 :l20 :l{50 + i}', *give(f':l{40 + i}', ':l22')))],
           'try_for_range :l23 0 :l21', 'store_add :l24 :l23 1', 'assign :l25 -1000000', 'assign :l26 -1',
           *[x for i in rows for x in iff(f'ge :l{40 + i} 0', f'store_mul :l27 :l24 :l{50 + i}', f'store_mul :l28 :l{30 + i} 100', 'val_sub :l27 :l28', 'gt :l27 :l25', 'assign :l25 :l27', f'assign :l26 {i}')],
           *[x for i in rows for x in iff(f'eq :l26 {i}', f'val_add :l{30 + i} 1', *give(f':l{40 + i}', 1))], 'end_try']
    num = ['assign :l20 :l4', *[x for i in rows for x in iff(f'ge :l{40 + i} 0', f'assign :l22 :l{50 + i}', 'val_min :l22 :l20', 'val_sub :l20 :l22', *give(f':l{40 + i}', ':l22'))], *give(':l5', ':l20')]
    return [*[f'troop_set_slot {T(R)} {PV + k} 0' for k in range(9)], *tget(R, ':l0', F_N), 'try_for_range :l1 0 :l0', *base(':l2', ':l1', EB, EW),
            *eget(R, ':l3', ':l2', E_MODE), *eget(R, ':l4', ':l2', E_CNT), *eget(R, ':l5', ':l2', E_CLS),
            *[x for i in rows for x in (*eget(R, f':l{40 + i}', ':l2', E_ROW + 2 * i), *eget(R, f':l{50 + i}', ':l2', E_ROW + 2 * i + 1))], 'call_script rtc_fo_sum :l2',
            'try_begin', f'eq :l3 {M_PCT}', 'eq reg0 100', *pct, ELSE, f'eq :l3 {M_NUM}', *num, ELSE, f'eq :l3 {M_HERO}', 'ge :l40 0', *give(':l40', ':l4'), ELSE, *give(':l5', ':l4'), 'end_try', 'end_try']


def apply(R):
    """적용: 바꾼 줄만 병종 슬롯에 적는다. 비율의 합이 100이 아닌 줄이 있으면 아무것도 적지 않고 그 줄을 고른다. reg0 = 1 적었음, 0 막힘이나 바꾼 것 없음.
    값이 0인 줄은 버리고 앞으로 당긴다. 모두 0이면 나누지 않음."""
    Q = R.Q
    each = ['try_for_range :l1 0 :l0', *base(':l2', ':l1', EB, EW), *eget(R, ':l3', ':l2', E_CHG), 'eq :l3 1', *eget(R, ':l4', ':l2', E_MODE), *eget(R, ':l5', ':l2', E_TRP)]
    pack = ['assign :l6 0', *[x for i in range(NR) for x in (f'assign :l{20 + i} -1', f'assign :l{30 + i} 0')],
            *[x for i in range(NR) for x in iff(*eget(R, ':l7', ':l2', E_ROW + 2 * i), *eget(R, ':l8', ':l2', E_ROW + 2 * i + 1), 'ge :l7 0', 'gt :l8 0',
                                               *SP.chain(':l6', range(i + 1), lambda k: [f'assign :l{20 + k} :l7', f'assign :l{30 + k} :l8']), 'val_add :l6 1')],
            *iff(f'or:eq :l4 0', 'eq :l6 0', 'assign :l4 0', *[x for i in range(NR) for x in (f'assign :l{20 + i} -1', f'assign :l{30 + i} 0')]), *eput(R, ':l2', E_MODE, ':l4')]
    write = [x for i in range(NR) for x in (*eput(R, ':l2', E_ROW + 2 * i, f':l{20 + i}'), *eput(R, ':l2', E_ROW + 2 * i + 1, f':l{30 + i}'),
                                            f'store_add :l9 :l{20 + i} 1', f'val_mul :l9 {UNIT}', f'val_add :l9 :l{30 + i}', f'troop_set_slot :l5 {SL + 1 + i} :l9')]
    return [*tget(R, ':l0', F_N), 'assign :l10 -1', 'assign :l11 0', *each, 'val_add :l11 1', f'eq :l4 {M_PCT}', 'call_script rtc_fo_sum :l2', '!eq reg0 0', '!eq reg0 100', *iff('eq :l10 -1', 'assign :l10 :l1'), 'end_try',
            'assign :l12 0',
            'try_begin', 'ge :l10 0', *tput(R, F_SEL, ':l10'), f'store_div :l13 :l10 {ROWS}', *tput(R, F_PAGE, ':l13'), *base(':l2', ':l10', EB, EW), *eget(R, ':l5', ':l2', E_TRP),
            'str_store_troop_name 5 :l5', f'display_message {Q["f_bad"]} {R.U.NOTE_BAD}',
            ELSE, 'eq :l11 0', f'display_message {Q["f_same"]} {R.U.NOTE_BAD}',
            ELSE, *each, *pack, *write, *iff('gt :l4 0', f'val_add :l4 {VER}'), f'troop_set_slot :l5 {SL} :l4', *eput(R, ':l2', E_CHG, 0), 'end_try',
            'assign reg1 :l11', f'display_message {Q["f_done"]} {R.U.NOTE_ME}', 'assign :l12 1', 'end_try', 'assign reg0 :l12']


def show(R):
    """화면의 합계 줄, 미리 보기 인원, '적용하지 않은 병종'을 다시 쓴다(값 상자를 고칠 때 화면을 새로 열지 않는다: 새로 열면 입력하던 상자가 닫힌다)."""
    Q, U = R.Q, R.U
    say = lambda q, c: [f'str_store_string 2 {Q[q]}', f'assign :l8 {c}']  # noqa: E731
    ui = lambda n: [f'troop_get_slot :l9 {T(R)} {n}', 'gt :l9 -1']  # noqa: E731
    total = ['try_begin', 'eq :l5 1', *say('f_sh', U.MUTED), ELSE, 'eq :l3 0', *say('f_s0', U.MUTED),
             ELSE, f'eq :l3 {M_PCT}', 'try_begin', 'eq :l6 100', *say('f_s100', U.GREEN), ELSE, 'eq :l6 0', *say('f_szero', U.MUTED),
             ELSE, '!ge :l6 100', 'assign reg1 :l6', 'store_sub reg2 100 :l6', *say('f_slow', U.RED), ELSE, 'assign reg1 :l6', 'store_sub reg2 :l6 100', *say('f_shigh', U.RED), 'end_try',
             ELSE, '!ge :l6 :l4', 'store_sub reg1 :l4 :l6', *say('f_sleft', U.MUTED), ELSE, 'assign reg1 :l6', 'assign reg2 :l4', *say('f_sall', U.MUTED), 'end_try']
    return ['call_script rtc_fo_preview', *tget(R, ':l0', F_N), *tget(R, ':l1', F_SEL),
            *iff(*ui(UI + U_SUM), *base(':l2', ':l1', EB, EW), *eget(R, ':l3', ':l2', E_MODE), *eget(R, ':l4', ':l2', E_CNT), *eget(R, ':l5', ':l2', E_HERO), 'call_script rtc_fo_sum :l2', 'assign :l6 reg0',
                 *total, 'overlay_set_text :l9 2', 'overlay_set_color :l9 :l8'),
            'try_for_range :l10 0 9', f'store_add :l11 :l10 {PV}', f'troop_get_slot reg1 {T(R)} :l11', f'store_add :l11 :l10 {UI + U_PV}', *ui(':l11'),
            'try_begin', 'gt reg1 0', *say('f_num', U.INK), ELSE, *say('f_dash', U.MUTED), 'end_try', 'overlay_set_text :l9 2', 'overlay_set_color :l9 :l8', 'end_try',
            'assign reg1 0', 'try_for_range :l10 0 :l0', *base(':l2', ':l10', EB, EW), *eget(R, ':l3', ':l2', E_CHG), 'eq :l3 1', 'val_add reg1 1', 'end_try',
            *iff(*ui(UI + U_CANCEL), 'try_begin', 'gt reg1 0', f'str_store_string 2 {Q["cancel"]}', ELSE, f'str_store_string 2 {Q["f_close"]}', 'end_try', 'overlay_set_text :l9 2'),      # 버릴 것이 있을 때만 '취소'
            *iff(*ui(UI + U_FOOT), 'assign :l8 0', *iff('gt reg1 0', f'str_store_string 2 {Q["f_chg"]}', 'overlay_set_text :l9 2', 'assign :l8 1'), 'overlay_set_display :l9 :l8')]


# ------------------------------------------------------------------ 화면
LX, LW, RX, RW_ = 50, 400, 466, 484       # 왼쪽 목록 카드, 오른쪽 카드의 x와 너비
CY, CH, EY, EH, PY, PH = 196, 470, 330, 336, 196, 124      # 목록 카드, 편집 카드, 미리 보기 카드의 아래 y와 높이
BX, BW, TOP, PITCH = LX + 6, LW - 12, 596, 42      # 목록 줄: 왼쪽 끝, 너비, 첫 줄 글자 y, 간격
NAME_X, CNT_X, CLS_X, MODE_X = BX + 30, 290, 298, 389      # 줄 그림의 양 끝 장식(왼쪽 x 82까지, 오른쪽 x 418부터) 사이
ROW_Y, ROW_DY = 522, 38                   # 보낼 곳 첫 줄의 글자 y, 간격
MODES = (('f_m0', 0), ('f_mpct', M_PCT), ('f_mnum', M_NUM))


def fit(reg, ovr, room, cap, extra=0):
    """s레지스터 reg의 글이 칸(너비 room)에 들게 크기를 줄인다(가장 커야 cap). s4 = '가'여야 한다(rtc_split.fit과 같은 어림)."""
    return [f'str_length :l46 {reg}', f'str_compare :l47 {reg} 4', 'try_begin', '!ge :l47 0', f'val_mul :l46 {UN.NAME_EN}', ELSE, f'val_mul :l46 {UN.NAME_KO}', 'end_try', f'val_add :l46 {extra}', 'val_max :l46 1',
            f'store_div :l47 {room * 1000} :l46', f'val_clamp :l47 {UN.NAME_MIN} {cap + 1}', 'position_set_x 1 :l47', 'position_set_y 1 :l47', f'overlay_set_size {ovr} 1']


def screen(R, mesh):
    Q, U, C = R.Q, R.U, R.TF_CENTER

    def place(x, y, ov='reg20'):
        return [f'position_set_x 1 {x}', f'position_set_y 1 {y}', f'overlay_set_position {ov} 1']

    def text(q, x, y, sz=800, fl=R.TF_LEFT, c=None):
        return [f'create_text_overlay reg20 {Q[q]} {fl}', *place(x, y), *U.size(sz), *(U.color(c) if c is not None else [])]
    keep = lambda n: tput(R, UI + n, 'reg20')  # noqa: E731

    def btn(q, cx, by, n, w, h=34, red=False):
        return [f'create_game_button_overlay reg20 {Q[q]}', f'position_set_x 1 {w}', f'position_set_y 1 {h}', 'overlay_set_size reg20 1', *place(cx, by), *keep(n), *(U.color(U.RED) if red else [])]
    division = lambda d: [f'str_store_class_name 1 {d}', f'store_add reg1 {d} 1']  # noqa: E731
    sel = [*tget(R, ':l1', F_SEL), *base(':l2', ':l1', EB, EW)]
    # ---- 왼쪽 목록
    nrow, down = mesh['mesh_oso_row_s'], mesh['mesh_oso_row_s_down']
    ink = iff('eq :l10 :l1', *U.color(U.ROW_SEL))
    rows = [f'try_for_range :l11 0 {ROWS}', f'store_mul :l10 :l3 {ROWS}', 'val_add :l10 :l11', '!ge :l10 :l0', *base(':l12', ':l10', EB, EW), f'store_mul :l13 :l11 {PITCH}', f'store_sub :l13 {TOP} :l13', f'store_add :l14 :l13 {U.ROW_DY}',
            'try_begin', 'eq :l10 :l1', f'create_image_button_overlay reg20 {down} {down}', ELSE, f'create_image_button_overlay reg20 {nrow} {down}', 'end_try',
            f'position_set_x 1 {BW * 1000 // U.ROW_WIDTHS["s"]}', 'position_set_y 1 1000', 'overlay_set_size reg20 1', *place(BX, ':l14'), f'store_add :l15 :l11 {UI}', f'troop_set_slot {T(R)} :l15 reg20',
            *eget(R, ':l16', ':l12', E_TRP), 'str_store_troop_name 5 :l16', *text('f_name', NAME_X, ':l13'), *fit(5, 'reg20', CNT_X - 45 - NAME_X, 800), *ink,
            *eget(R, 'reg1', ':l12', E_CNT), *text('f_num', CNT_X, ':l13', fl=UN.TF_RIGHT), *ink,
            *eget(R, ':l17', ':l12', E_CLS), *division(':l17'), *text('c_name', CLS_X, ':l13', 750), *fit(1, 'reg20', MODE_X - CLS_X - 6, 750, 17), *ink,
            *eget(R, ':l18', ':l12', E_MODE), *SP.chain(':l18', (M_PCT, M_NUM, M_HERO), lambda m: [*text({M_PCT: 'f_mpct', M_NUM: 'f_mnum', M_HERO: 'f_mhero'}[m], MODE_X, ':l13', 750), *ink]), 'end_try']
    pages = ['store_add :l4 :l0 ' + str(ROWS - 1), f'val_div :l4 {ROWS}', *iff('gt :l4 1', *btn('f_prev', LX + 70, CY + 6, U_PREV, 92, 32), *btn('f_next', LX + LW - 70, CY + 6, U_NEXT, 92, 32),
                                                                             'store_add reg1 :l3 1', 'assign reg2 :l4', *text('f_page', LX + LW // 2, CY + 12, fl=C))]
    # ---- 오른쪽 편집
    line = lambda j: ROW_Y - ROW_DY * j  # noqa: E731
    dest = lambda j, empty: [*btn('f_prev', 580, line(j) - 5, U_LT + j, 60, 30), *btn('f_next', 770, line(j) - 5, U_GT + j, 60, 30), *eget(R, ':l20', ':l2', E_ROW + 2 * j),  # noqa: E731
                             'try_begin', 'ge :l20 0', *division(':l20'), *text('c_name', 675, line(j), 850, C), *fit(1, 'reg20', 112, 850, 17), ELSE, *text(empty, 675, line(j), 850, C, U.MUTED), 'end_try']
    to = [x for j in range(NR) for x in (f'assign reg1 {j + 1}', *text('f_to', RX + 16, line(j), 850), *dest(j, 'f_none'),
                                         *iff('ge :l20 0', *eget(R, ':l21', ':l2', E_ROW + 2 * j + 1), 'try_begin', f'eq :l19 {M_PCT}', 'create_number_box_overlay reg20 0 101', ELSE, 'create_number_box_overlay reg20 0 10000', 'end_try',
                                              *place(808, line(j) - 6), *keep(U_NUM + j), 'overlay_set_val reg20 :l21',
                                              'try_begin', f'eq :l19 {M_PCT}', *text('f_pct', 880, line(j), 850), ELSE, *text('f_men', 880, line(j), 850), 'end_try'))]
    edit = [*eget(R, ':l16', ':l2', E_TRP), 'str_store_troop_name 5 :l16', *text('f_name', RX + 16, 634, 950), *fit(5, 'reg20', RW_ - 32, 950),
            *eget(R, 'reg2', ':l2', E_CNT), *eget(R, ':l17', ':l2', E_CLS), *division(':l17'), *text('f_info', RX + 16, 608, 800, c=U.MUTED), *eget(R, ':l19', ':l2', E_MODE), *eget(R, ':l22', ':l2', E_HERO),
            'try_begin', 'eq :l22 1', *text('f_hto', RX + 16, line(0), 850), *dest(0, 'f_asis'),
            ELSE, *[x for i, (q, m) in enumerate(MODES) for x in (*btn(q, RX + 90 + 152 * i, 560, U_MODE + i, 146), *iff(f'eq :l19 {m}', *U.color(U.RED)))], *iff('gt :l19 0', *to), 'end_try',
            *text('f_s0', RX + 16, EY + 40, 800), *keep(U_SUM), *btn('f_copy', 780, EY + 6, U_COPY, 100, 30), *btn('f_paste', 884, EY + 6, U_PASTE, 100, 30)]
    cards = [*text('f_pv', RX + 16, PY + PH - 28, 800, c=U.MUTED),
             *[x for k in range(9) for x in (f'assign :l23 {k}', *division(':l23'), *text('c_name', RX + 16 + 156 * (k % 3), PY + 70 - 26 * (k // 3), 800), *fit(1, 'reg20', 88, 800, 17),
                                             *text('f_num', RX + 148 + 156 * (k % 3), PY + 70 - 26 * (k // 3), 800, UN.TF_RIGHT), *keep(U_PV + k))]]
    load = ['presentation_set_duration 999999', 'set_fixed_point_multiplier 1000', f'try_for_range :l0 {UI} {UI + U_END}', f'troop_set_slot {T(R)} :l0 -1', 'end_try', f'str_store_string 4 {Q["c_ga"]}',
            *U.frame(mesh, place, 'army', foot=True), *text('f_open', 500, 690, 1000, C | R.TF_OUTLINE),
            *U.card(mesh, place, LX, CY, LW, CH), *U.card(mesh, place, RX, EY, RW_, EH), *U.card(mesh, place, RX, PY, RW_, PH),
            *U.list_well(mesh, place, None, TOP, ROWS, PITCH, x=BX, w=BW, dy=U.ROW_DY, pad=(2, 2, 4, 4)),
            *text('f_h1', NAME_X, 636, c=U.MUTED), *text('f_h2', CNT_X, 636, fl=UN.TF_RIGHT, c=U.MUTED), *text('f_h3', CLS_X, 636, c=U.MUTED), *text('f_h4', MODE_X, 636, c=U.MUTED),
            *tget(R, ':l0', F_N), *tget(R, ':l3', F_PAGE), *sel, *rows, *pages,
            'try_begin', 'gt :l0 0', *edit, ELSE, *text('f_empty', RX + RW_ // 2, 520, 850, C, U.MUTED), 'end_try', *cards,
            *text('f_n1', U.NOTE_X, 160, 800, c=U.MUTED), *text('f_n2', U.NOTE_X, 136, 800, c=U.MUTED), 'call_script rtc_cfg_load',
            'try_begin', 'eq reg0 1', *text('f_n3', U.NOTE_X, 112, 800, c=U.MUTED), ELSE, *text('f_noff', U.NOTE_X, 112, 800, c=U.RED), 'end_try',
            *text('f_chg', 60, 34, 800, c=U.RED), *keep(U_FOOT), *text('f_esc', 470, 34, 800, C, U.MUTED), *btn('f_ok', 680, 22, U_OK, 160, 42), *btn('cancel', 860, 22, U_CANCEL, 160, 42),
            'call_script rtc_fo_show']
    back = ['try_begin', f'troop_slot_eq {T(R)} {F_FROM} 1', f'start_presentation {R.SET}', ELSE, 'presentation_set_duration 0', 'end_try']
    again = [f'start_presentation {SCREEN}']
    mark = eput(R, ':l2', E_CHG, 1)

    # ---- 이벤트. :l0 = 누른 오버레이, :l1 = 값, :l3 = 그 자리 번호, :l2 = 고른 줄의 첫 칸, :l4 = 방식, :l5 = 영웅, :l6 = 줄 수
    def blank(first):
        return [x for i in range(first, NR) for x in (*eput(R, ':l2', E_ROW + 2 * i, -1), *eput(R, ':l2', E_ROW + 2 * i + 1, 0))]
    # 방식을 바꾸면 줄을 새로 시작한다: 비율은 부대 창의 병과 100%, 인원은 다음 병과에 절반
    mode = [f'store_sub :l7 :l3 {U_MODE}', *SP.chain(':l7', range(len(MODES)), lambda i: [f'assign :l7 {MODES[i][1]}']), 'eq :l5 0', '!eq :l7 :l4', *mark, *eput(R, ':l2', E_MODE, ':l7'), *eget(R, ':l8', ':l2', E_CLS),
            'try_begin', 'eq :l7 0', *blank(0), ELSE, f'eq :l7 {M_PCT}', *eput(R, ':l2', E_ROW, ':l8'), *eput(R, ':l2', E_ROW + 1, 100), *blank(1),
            ELSE, 'val_add :l8 1', *iff('ge :l8 9', 'assign :l8 0'), *eget(R, ':l9', ':l2', E_CNT), 'val_div :l9 2', 'val_clamp :l9 1 10000', *eput(R, ':l2', E_ROW, ':l8'), *eput(R, ':l2', E_ROW + 1, ':l9'), *blank(1), 'end_try', *again]
    # 보낼 곳: 없음 → 1번 → … → 9번 → 없음. 다른 줄이 고른 곳은 건너뛴다
    step = ['assign :l7 -1', f'store_sub :l8 :l3 {U_LT}', *iff(f'ge :l3 {U_GT}', 'assign :l7 1', f'store_sub :l8 :l3 {U_GT}'), f'store_mul :l9 :l8 2', f'val_add :l9 {E_ROW}', *eget(R, ':l10', ':l2', ':l9'), 'assign :l13 -2',
            'try_for_range :l11 0 10', 'eq :l13 -2', 'val_add :l10 :l7', *iff('ge :l10 9', 'assign :l10 -1'), *iff('!ge :l10 -1', 'assign :l10 8'), 'assign :l12 0',
            *iff('ge :l10 0', 'eq :l5 0', *[x for i in range(NR) for x in iff(f'!eq :l8 {i}', *eget(R, ':l14', ':l2', E_ROW + 2 * i), 'eq :l14 :l10', 'assign :l12 1')]), 'eq :l12 0', 'assign :l13 :l10', 'end_try',
            'ge :l13 -1', *mark, *eput(R, ':l2', ':l9', ':l13'), 'store_add :l15 :l9 1', *eget(R, ':l16', ':l2', ':l15'),
            'try_begin', 'eq :l5 1', 'assign :l16 0', 'assign :l17 0', *iff('ge :l13 0', 'assign :l16 1', f'assign :l17 {M_HERO}'), *eput(R, ':l2', E_MODE, ':l17'),
            ELSE, 'eq :l13 -1', 'assign :l16 0', ELSE, 'eq :l16 0', 'try_begin', f'eq :l4 {M_PCT}', 'call_script rtc_fo_sum :l2', 'store_sub :l16 100 reg0', 'val_max :l16 0', ELSE, 'assign :l16 1', 'end_try', 'end_try',
            *eput(R, ':l2', ':l15', ':l16'), *again]
    value = [f'store_sub :l8 :l3 {U_NUM}', 'val_mul :l8 2', f'val_add :l8 {E_ROW + 1}', 'assign :l9 10000', *iff(f'eq :l4 {M_PCT}', 'assign :l9 101'), 'val_clamp :l1 0 :l9', *mark, *eput(R, ':l2', ':l8', ':l1'), 'call_script rtc_fo_show']
    span = E_ROW + 2 * NR - E_MODE        # 복사하는 칸: 방식과 네 줄
    copy = [*[x for n in range(span) for x in (*eget(R, ':l8', ':l2', E_MODE + n), *tput(R, F_CLIP + n, ':l8'))], 'store_add :l8 :l5 1', *tput(R, F_CP, ':l8'), *eget(R, ':l9', ':l2', E_TRP), 'str_store_troop_name 5 :l9',
            f'display_message {Q["f_copied"]} {U.NOTE_ME}']
    paste = [*tget(R, ':l7', F_CP), 'store_add :l8 :l5 1', 'try_begin', 'eq :l7 0', f'display_message {Q["f_noclip"]} {U.NOTE_BAD}', ELSE, '!eq :l7 :l8', f'display_message {Q["f_kind"]} {U.NOTE_BAD}',
             ELSE, *[x for n in range(span) for x in (*tget(R, ':l8', F_CLIP + n), *eput(R, ':l2', E_MODE + n, ':l8'))], *mark, *again, 'end_try']
    page = [*tget(R, ':l7', F_PAGE), 'assign :l10 :l7', 'store_add :l8 :l6 ' + str(ROWS - 1), f'val_div :l8 {ROWS}', 'try_begin', f'eq :l3 {U_PREV}', 'val_sub :l7 1', ELSE, 'val_add :l7 1', 'end_try', 'val_clamp :l7 0 :l8',
            *iff('!eq :l7 :l10', *tput(R, F_PAGE, ':l7'), f'val_mul :l7 {ROWS}', *tput(R, F_SEL, ':l7')), *again]
    pick = [*tget(R, ':l7', F_PAGE), f'val_mul :l7 {ROWS}', 'val_add :l7 :l3', '!ge :l7 :l6', *tput(R, F_SEL, ':l7'), *again]
    need = [*tget(R, ':l7', F_SEL), *base(':l2', ':l7', EB, EW), *eget(R, ':l4', ':l2', E_MODE), *eget(R, ':l5', ':l2', E_HERO), *tget(R, ':l6', F_N)]
    ev = ['store_trigger_param_1 :l0', 'store_trigger_param_2 :l1', 'assign :l3 -1',
          f'try_for_range :l7 0 {U_SUM}', f'store_add :l8 :l7 {UI}', f'troop_get_slot :l9 {T(R)} :l8', '!eq :l9 -1', 'eq :l9 :l0', 'assign :l3 :l7', 'end_try', *need,
          'try_begin', f'eq :l3 {U_CANCEL}', *back,
          ELSE, f'eq :l3 {U_OK}', 'call_script rtc_fo_apply', *again,
          ELSE, f'is_between :l3 {U_PREV} {U_NEXT + 1}', *page,
          ELSE, 'gt :l6 0', 'ge :l3 0',      # 줄이 하나도 없으면 고칠 것이 없다
          'try_begin', f'!ge :l3 {ROWS}', *pick,
          ELSE, f'is_between :l3 {U_MODE} {U_LT}', *mode,
          ELSE, f'is_between :l3 {U_LT} {U_NUM}', *step,
          ELSE, f'is_between :l3 {U_NUM} {U_COPY}', *value,
          ELSE, f'eq :l3 {U_COPY}', *copy,
          ELSE, f'eq :l3 {U_PASTE}', *paste, 'end_try', 'end_try']
    return load, iff('key_clicked 1', *back), ev


def scripts(R):
    return {'rtc_fo_rule': rule(R), 'rtc_fo_next': fnext(R), 'rtc_fo_deal': deal(R), 'rtc_fo_open': fopen(R), 'rtc_fo_sum': fsum(R), 'rtc_fo_preview': preview(R), 'rtc_fo_show': show(R), 'rtc_fo_apply': apply(R)}
