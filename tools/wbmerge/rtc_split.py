"""전장 지휘의 나누기·합치기·편성대로(2단계, docs/rtc/RTC_03_UNITS_PLAN.md 4-2절). rtc_patch.py(빌드 19단계)가 부른다. 따로 돌리지 않는다.

- 나누기: 고른 대형 하나에서 전체나 병종 하나를 비율·인원으로 골라 빈 대형으로 보낸다(화면 아래의 작은 창). 병종 목록에서 병종 하나를 골라 두었으면 그 병종으로 연다. 카메라에서 볼 때 오른쪽 병사부터 정확히 그 수만큼.
- 합치기: 고른 대형들(사람이 있는 것)을 번호가 가장 앞선 대형으로 모은다. 편성대로: 이번 전투에서 바꾼 병사를 모두 처음 대형으로 되돌리고 그 가운데 번호가 가장 앞선 대형을 고른다.
- 이번 전투에만 남는다. 비율로 나눈 것과 합친 것은 차례대로 적어 두었다가(규칙) 뒤에 온 증원도 같은 차례를 거치게 한다. 인원으로 나눈 것은 증원에 적용하지 않는다.
- 부대를 정한 병사(SLOT_UN)는 원본이 말 타기·탄약 소진·수비 궁병 자리로 대형을 옮기지 못하게 막는다(guard: 원본 트리거·스크립트의 대형 바꾸는 줄만 감싼다).

상태는 플레이어 에이전트와 병사의 슬롯에 둔다(전투마다 0에서 시작, 세이브에 남지 않음). 화면은 부대 카드를 켠 전투에만 있다.
함수의 R은 rtc_patch 모듈이다(서로 불러오지 않게 넘겨받는다)."""
import rtc_units as UN

iff, get, put, base, on, over, ELSE = UN.iff, UN.get, UN.put, UN.base, UN.on, UN.over, UN.ELSE

# 병사 슬롯: 정한 대형+1(0 = 우리가 정하지 않음), 처음 대형+1(처음 정할 때 적음), 증원 처리를 거쳤음(1), 나눌 때의 자리 값(0 = 대상 아님)
SLOT_UN, SLOT_U0, SLOT_SEEN, SLOT_UK = 1223, 1224, 1225, 1226
SLOT_FP = 1228                            # 저장 편성(rtc_form.py)이 정한 대형+1(0 = 없음)
SLOT_BELFRY = 1                           # 원본: 공성탑을 미는 자리(0이 아니고 belfry_positioned가 3이 되기 전이면 미는 중)
BELFRY = 'belfry_positioned'
# 플레이어 에이전트 슬롯: 창(나눌 대형+1, 0 닫힘), 병종(0 전체), 방식(0 비율, 1 인원), 비율, 인원, 보낼 대형+1(0 없음), 이번 전투에 나누거나 합친 적 있음, 창이 보임, 글을 다시 쓸 것
S_W, S_WHO, S_MODE, S_PCT, S_NUM, S_DST, S_ANY, S_VIS, S_DIRTY = range(3090, 3099)
# 규칙(나눈 차례): 개수, 첫 칸, 규칙 하나의 칸 수, 최대 수. 칸 = 어느 대형, 보낼 대형, 병종(0 전체), 비율, 지나간 수, 보낸 수, 영웅·대역도(합치기 1)
S_NR, RB, RW, RMAX = 3110, 3120, 7, 40
S_FO, S_RSV = 3111, 3113                  # 저장 편성으로 대형을 정한 병사가 있음(1), 저장 편성이 보낼 곳으로 잡은 대형(비트)
KEY0, KEYM, HALF = 1000000, 900000, 21    # 자리 값 = 카메라 기준 오른쪽(cm, ±KEYM) + KEY0, 반으로 나누는 횟수(2 x KEY0까지)

# 버튼 셋(오른쪽, 작은 지도 아래·부대 카드 위. 2026-12-14 사용자 결정: 왼쪽 아래에서 옮김)과 창(아래 가운데, '고른 대형' 줄 위)
BTNS = ('b_div', 'b_join', 'b_orig')
BTN_X, BTN_Y, BTN_W, BTN_H, BTN_SZ = (824, 883, 942), 362, 54, 30, 750      # 오른쪽 끝은 카드와 같은 996. 글 크기는 '편성대로'가 들어가는 값
BTN_AREA = (BTN_X[0] - 2, BTN_Y - 2, BTN_X[-1] + BTN_W + 2, BTN_Y + BTN_H + 2)
Z_U, Z_W, Z_C = 30, 40, 41                # rtc_ui_zone: 버튼 i면 Z_U + i, 창 바탕이면 Z_W, 창의 단추 j면 Z_C + j
WX, WY, WW, WH = 390, 84, 360, 176      # 왼쪽 전투 기록(x 약 360까지)을 비켜 '고른 대형' 줄의 오른쪽 끝(750)에 맞춘다
ROWS = (112, 78, 44)                      # 누구를·얼마나·어디로 줄의 단추 아래 y(창 안)
CH = 28                                   # 단추 높이
CTL = [  # (글, x, y, 너비) 창 안 자리
    ('u_lt', 80, ROWS[0], 28), ('u_gt', 322, ROWS[0], 28),
    ('u_mpct', 80, ROWS[1], 52), ('u_m10', 136, ROWS[1], 38), ('u_m1', 177, ROWS[1], 32), ('u_p1', 277, ROWS[1], 32), ('u_p10', 312, ROWS[1], 38),
    ('u_lt', 80, ROWS[2], 28), ('u_gt', 322, ROWS[2], 28),
    ('b_div', 80, 8, 132), ('cancel', 218, 8, 132)]
C_MODE, C_AMT, C_DST, C_OK = 2, 3, 7, 9
STEP = (-10, -1, 1, 10)
LABELS = (('u_who', ROWS[0]), ('u_amt', ROWS[1]), ('u_to', ROWS[2]))
VALUES = ((WW // 2, 148), (215, ROWS[0] + 5), (243, ROWS[1] + 6), (215, ROWS[2] + 5))      # 제목, 병종, 수, 보낼 대형(가운데 맞춤)
VAL_W, VSZ, ASZ = 206, 750, 640            # 병종·대형 이름 칸의 너비, 글 크기, 수의 글 크기
CTL_INK, CTL_HOVER = (0x0A0A0A, 0xC0), 0x1E1E1E      # 창 단추의 바탕(색, 불투명도), 마우스를 올린 색
# 오버레이 차례: 버튼 셋(테두리·바탕·글), 창 테두리·바탕, 단추(바탕·글)씩, 이름표 셋, 값 넷
O_WIN = 3 * len(BTNS)
O_CTL = O_WIN + 2
O_LAB = O_CTL + 2 * len(CTL)
O_VAL = O_LAB + len(LABELS)
O_END = O_VAL + len(VALUES)

NAMES = ['rtc_un_put', 'rtc_un_clear', 'rtc_un_settle', 'rtc_un_rule', 'rtc_un_new', 'rtc_un_elig', 'rtc_un_split', 'rtc_un_merge', 'rtc_un_reset', 'rtc_un_click', 'rtc_un_draw', 'rtc_un_fix']
TEXTS = [     # 2026-12-14(끝에만): 나누기
    ('b_div', '나누기'), ('b_join', '합치기'), ('b_orig', '편성대로'),
    ('u_title', '나누기:  {reg1} {s1}'), ('u_who', '누구를'), ('u_amt', '얼마나'), ('u_to', '어디로'),
    ('u_all', '전체 ({reg2}명)'), ('u_trp', '{s5} ({reg2}명)'), ('u_pct', '{reg3}% ({reg4}명)'), ('u_num', '{reg4}명'), ('u_mpct', '비율'), ('u_mnum', '인원'), ('u_nodst', '빈 대형 없음'),
    ('u_lt', '<'), ('u_gt', '>'), ('u_m10', '-10'), ('u_m1', '-1'), ('u_p1', '+1'), ('u_p10', '+10'),
    ('u_one', '전장 지휘: 나눌 대형을 하나만 고르세요.'),
    ('u_full', '전장 지휘: 빈 대형이 없어 나눌 수 없습니다. 먼저 대형을 합치세요.'),
    ('u_none', '전장 지휘: 옮길 병사가 없어 나누지 않았습니다.'),
    ('u_split', '전장 지휘: {reg1}명을 {reg2} {s1} 대형으로 나눴습니다.'),
    ('u_two', '전장 지휘: 합칠 대형을 둘 이상 고르세요.'),
    ('u_join', '전장 지휘: {reg1}명을 {reg2} {s1} 대형으로 합쳤습니다.'),
    ('u_noch', '전장 지휘: 이번 전투에서 나누거나 합친 병사가 없습니다.'),
    ('u_orig', '전장 지휘: 나누고 합친 병사를 처음 대형으로 되돌렸습니다.'),
    ('u_rules', '전장 지휘: 나눈 기록이 가득 차 이번 것은 증원에 적용하지 않습니다.'),
]
ME = ['get_player_agent_no :l9', 'ge :l9 0']


def chain(var, rng, f):
    """var의 값이 k인 갈래만 f(k)를 돈다."""
    return ['try_begin', *[x for i, k in enumerate(rng) for x in ([ELSE] if i else []) + [f'eq {var} {k}', *f(k)]], 'end_try']


def bit(out, k, t):
    """out = 1 << k(지역 변수). t = 쓸 지역 변수."""
    return [f'assign {out} 1', f'try_for_range {t} 0 {k}', f'val_mul {out} 2', 'end_try']


def mine(a, team, d):
    """a가 team의 살아 있는 사람 병사(플레이어 :l9·숨긴 몸 제외, 도주 중이어도)이고 대형 0~8이면 통과, d = 대형."""
    return [f'agent_is_alive {a}', f'agent_is_human {a}', f'!eq {a} :l9', f'!eq {a} rtc_ag', f'agent_get_team :l2 {a}', f'eq :l2 {team}', f'agent_get_division {d} {a}', f'is_between {d} 0 9']


def not_pushing(a):
    """a가 공성탑을 미는 중이 아니면 통과."""
    return [f'or:agent_slot_eq {a} {SLOT_BELFRY} 0', f'ge {BELFRY} 3']


def unline(R, a):
    """병사 a의 줄 자리를 지운다. 전투 중이면 지정 목적지도 지운다. 배치 중에는 dep_hold가 붙잡고 있는 것을 건드리지 않고(지우면 싸움이 시작된다),
    도주 중이거나 공성탑을 미는 병사의 목적지도 그대로 둔다(원본이 준 것)."""
    return [*[f'agent_set_slot {a} {s} 0' for s in (R.SLOT_TK, R.SLOT_TN, R.SLOT_TP)],
            *iff('!eq rtc_dep 2', f'agent_slot_eq {a} {R.SLOT_ROUT} 0', *not_pushing(a), f'agent_clear_scripted_mode {a}', f'agent_force_rethink {a}')]


def keeping():
    """정한 대형을 지킬 전투면 통과: 나누거나 합친 적이 있거나 저장 편성으로 정한 병사가 있음(:l9 = 플레이어 에이전트)."""
    return [*get(':l1', S_ANY), *get(':l2', S_FO), 'or:eq :l1 1', 'eq :l2 1']


def un_put(R):
    """병사의 대형을 정한다: 인자 1 = 병사, 2 = 대형, 3 = 1 정하기, 2 저장 편성으로 정하기, 0 처음대로(저장 편성이 정한 병사면 그 대형을 계속 지키고, 아니면 표시를 지움).
    대형과 원본의 유지 슬롯(SLOT_DIV)을 늘 함께 바꾼다. 전장 지휘가 병사의 대형을 정하는 곳은 여기 하나뿐이고 0~8이 아니면 아무것도 하지 않는다(9 이상은 엔진의 메모리를 깨뜨린다: RTC_03 E2)."""
    return ['store_script_param_1 :l0', 'store_script_param_2 :l1', 'store_script_param :l2 3',
            *iff('is_between :l1 0 9',
                 'try_begin', 'eq :l2 1',
                 *iff(f'agent_slot_eq :l0 {SLOT_U0} 0', 'agent_get_division :l4 :l0', 'is_between :l4 0 9', 'val_add :l4 1', f'agent_set_slot :l0 {SLOT_U0} :l4'),
                 'store_add :l3 :l1 1', f'agent_set_slot :l0 {SLOT_UN} :l3',
                 ELSE, 'eq :l2 2', 'store_add :l3 :l1 1', f'agent_set_slot :l0 {SLOT_UN} :l3', f'agent_set_slot :l0 {SLOT_FP} :l3',
                 ELSE, f'agent_get_slot :l3 :l0 {SLOT_FP}', f'agent_set_slot :l0 {SLOT_UN} :l3', f'agent_set_slot :l0 {SLOT_U0} 0', 'end_try',
                 'agent_set_division :l0 :l1', f'agent_set_slot :l0 {R.SLOT_DIV} :l1',
                 *iff(f'!agent_slot_eq :l0 {R.SLOT_TK} 0', *unline(R, ':l0')),
                 *iff('eq rtc_dep 2', 'set_fixed_point_multiplier 100', *R.dep_target(':l0'), f'agent_set_scripted_destination_no_attack :l0 {R.P_PK} 1'))]


def un_clear(R):
    """인자 1 = 팀, 2 = 대형 묶음(비트): 다시 짜기 전에 그 대형들에 남은 것을 지운다. 대기열, 붙잡음(rtc_bh), 배치 표시(rtc_pk), 병종이 따로 받은 명령, 병사의 줄 자리와 지정 목적지.
    앞 방향(rtc_cw)은 배치한 적이 있으면 그대로, 없으면 배치 기본 방향으로 둔다(배치 중 다시 붙잡을 때 쓴다)."""
    return ['store_script_param_1 :l0', 'store_script_param_2 :l1',
            *iff(*ME, 'call_script rtc_q_clear :l1',
                 *[x for k in range(9) for x in iff(f'store_and :l4 :l1 {1 << k}', 'gt :l4 0', *iff(f'store_and :l4 rtc_bh {1 << k}', 'gt :l4 0', f'val_sub rtc_bh {1 << k}'),
                                                     *iff(f'!eq rtc_pk{k} 1', f'assign rtc_cw{k} rtc_dyw0'), f'assign rtc_pk{k} 0')],
                 'call_script rtc_kd_free :l1',
                 *R.per_div(':l5', ':l6', 'store_and :l4 :l1 :l6', 'gt :l4 0', 'store_add :l7 :l5 1',
                            'try_for_agents :l8', 'agent_is_alive :l8', 'agent_is_human :l8', '!eq :l8 :l9', '!eq :l8 rtc_ag', 'agent_get_team :l2 :l8', 'eq :l2 :l0',
                            'agent_get_division :l3 :l8', 'or:eq :l3 :l5', f'agent_slot_eq :l8 {R.SLOT_TK} :l7', *unline(R, ':l8'), 'end_try'))]


def un_settle(R):
    """인자 1 = 팀, 2 = 대형 묶음(비트): 다시 짠 뒤. 전투 중이면 PoP 대형을 풀고 그 자리에 정지한다.
    배치 중이면 지금 선 자리를 새 배치 자리로 적는다: 평균 자리에 고수 명령, rtc_pk 1(전투가 시작되면 dep_end가 지금 선 자리로 줄을 붙잡는다),
    증원이 뒤에 설 수 있게 자리 번호와 한 줄 인원(줄 수가 정해졌으면 그것)을 다시 매긴다."""
    avg = ['assign :l10 0', 'assign :l11 0', 'assign :l12 0', 'try_for_agents :l8', *R.friend(':l8', ':l0'), 'eq :l3 :l5', '!eq :l8 :l9',
           'try_begin', 'eq rtc_dep 2', *R.dep_target(':l8'), f'agent_set_slot :l8 {R.DEP_SET} 1',
           ELSE, f'agent_get_position {R.P_PK} :l8', 'end_try', f'position_get_x :l4 {R.P_PK}', 'val_add :l11 :l4', f'position_get_y :l4 {R.P_PK}', 'val_add :l12 :l4', 'val_add :l10 1', 'end_try',
           'gt :l10 0', 'val_div :l11 :l10', 'val_div :l12 :l10']
    dep = [*chain(':l5', range(9), lambda k: [f'assign rtc_pk{k} 1', f'assign rtc_cx{k} :l11', f'assign rtc_cy{k} :l12', f'assign :l13 rtc_rw{k}']),
           f'init_position {R.P_R1}', f'position_set_x {R.P_R1} :l11', f'position_set_y {R.P_R1} :l12', f'position_set_z_to_ground_level {R.P_R1}',
           *R.quiet(f'team_give_order :l0 :l5 {R.ORD_HOLD}', f'team_set_order_position :l0 :l5 {R.P_R1}'),
           'try_begin', 'gt :l13 0', 'store_add :l14 :l10 :l13', 'val_sub :l14 1', 'val_div :l14 :l13', ELSE, 'assign :l14 :l10', f'val_min :l14 {R.ROW_N}', 'end_try',
           'assign :l15 0', 'try_for_agents :l8', *R.friend(':l8', ':l0'), 'eq :l3 :l5', '!eq :l8 :l9', 'val_add :l15 1',
           f'agent_set_slot :l8 {R.SLOT_TN} :l15', f'agent_set_slot :l8 {R.SLOT_TP} :l14', 'end_try']
    war = [*[x for k, v in enumerate(R.PF_TYPES) for x in iff(f'eq :l5 {k}', f'!eq {v} 0', f'call_script formation_end :l0 {k}', f'assign {v} 0')], *R.quiet(f'team_give_order :l0 :l5 {R.ORD_STAND}')]
    return ['store_script_param_1 :l0', 'store_script_param_2 :l1',
            *iff(*ME, 'set_fixed_point_multiplier 100', 'assign rtc_ofrm 3',
                 *R.per_div(':l5', ':l6', 'store_and :l4 :l1 :l6', 'gt :l4 0', *avg, 'try_begin', 'eq rtc_dep 2', *dep, ELSE, *war, 'end_try'))]


def un_fix(R):
    """나누거나 합친 적이 있거나 저장 편성으로 배정한 전투만: 정한 대형(SLOT_UN)과 다른 병사를 바로 되돌린다. 명령을 낸 바로 뒤에 부른다(hold_after).
    엔진은 플레이어 팀에 명령을 낼 때마다 '지금 듣지 않는(고르지 않은) 대형에 있고, 병종의 대형은 듣고 있는' 병사를 병종의 대형으로 되돌린다
    (mbAgent::callLeaderlessClassAgentsBack. RTC_03 E5). 1번에서 나눈 뒤 1번을 골라 명령하면 나눈 병사가 모두 1번으로 돌아간다."""
    return iff(*ME, *keeping(), 'agent_get_team :l0 :l9', 'try_for_agents :l8', *mine(':l8', ':l0', ':l3'),
               f'agent_get_slot :l5 :l8 {SLOT_UN}', 'gt :l5 0', 'val_sub :l5 1', '!eq :l5 :l3', 'is_between :l5 0 9', 'agent_set_division :l8 :l5', f'agent_set_slot :l8 {R.SLOT_DIV} :l5', 'end_try')


def hold_after(L):
    """연산 줄 L에서 명령을 내는 줄(이어진 것은 묶어서) 바로 뒤에 rtc_un_fix를 부른다. 이 단계가 명령을 내는 스크립트·화면·트리거에 모두 쓴다."""
    order = lambda s: s.startswith('team_give_order ') or s.startswith('call_script team_give_order_from_order_panel ')  # noqa: E731
    return [x for i, s in enumerate(L) for x in ((s, 'call_script rtc_un_fix') if order(s) and not (i + 1 < len(L) and order(L[i + 1])) else (s,))]


def un_rule(R):
    """나눈 차례를 적는다: 인자 = 어느 대형, 보낼 대형, 병종(0 전체), 비율, 지나간 수, 보낸 수, 영웅·대역도(1). 가득 찼으면 알리고 적지 않는다(이번 것은 그대로 됨)."""
    return ['store_script_param_1 :l0', 'store_script_param_2 :l1', *[f'store_script_param :l{n} {n + 1}' for n in range(2, RW)],
            *iff(*ME, *get(':l10', S_NR), 'try_begin', f'!ge :l10 {RMAX}', *base(':l11', ':l10', RB, RW),
                 *[x for n in range(RW) for x in (f'agent_set_slot :l9 :l11 :l{n}', 'val_add :l11 1')], 'val_add :l10 1', *put(S_NR, ':l10'),
                 ELSE, f'display_message {R.Q["u_rules"]}', 'end_try')]


def un_new(R):
    """KEEP_DT마다(keeping인 전투만), 그리고 나누기·합치기 바로 앞: 아직 저장 편성을 거치지 않은 병사가 있으면 먼저 배정하고(rtc_fo_deal), 내 병사를 한 번 돌아
    - 정한 대형에서 벗어난 병사를 되돌리고(원본의 유지 트리거가 없는 템플릿에서도),
    - 아직 거치지 않은 병사(증원, F10으로 새로 나온 대역)에게 나눈 차례를 앞에서부터 적용한다. 비율은 지금까지 지나간 수로 맞춘다(몇 번에 나뉘어 와도 같다).
      합치기는 영웅과 대역도 따르고, 나누기는 따르지 않는다. 옮긴 병사는 새 대형의 지금 명령을 따른다(붙잡은 줄이면 rtc_line_join이 줄 뒤에 세운다)."""
    rd = lambda n, o: [f'store_add :l15 :l14 {n}', f'agent_get_slot {o} :l9 :l15']  # noqa: E731
    walk = ['try_for_range :l13 0 :l10', *base(':l14', ':l13', RB, RW), *rd(0, ':l16'), 'eq :l16 :l12',
            *rd(2, ':l16'), 'or:eq :l16 0', 'eq :l16 :l6', *rd(6, ':l16'), 'or:eq :l16 1', 'eq :l7 0',
            *rd(4, ':l17'), 'val_add :l17 1', 'agent_set_slot :l9 :l15 :l17', *rd(3, ':l16'), 'val_mul :l17 :l16', 'val_add :l17 50', 'val_div :l17 100',
            *rd(5, ':l18'), 'gt :l17 :l18', 'val_add :l18 1', 'agent_set_slot :l9 :l15 :l18', *rd(1, ':l12'), 'end_try']
    return [*R.FO.pending(), *iff(*ME, 'agent_get_team :l0 :l9', *get(':l10', S_NR),
                 'try_for_agents :l8', *mine(':l8', ':l0', ':l3'),
                 *iff(f'agent_get_slot :l5 :l8 {SLOT_UN}', 'gt :l5 0', 'val_sub :l5 1', '!eq :l5 :l3', 'is_between :l5 0 9', 'agent_set_division :l8 :l5', f'agent_set_slot :l8 {R.SLOT_DIV} :l5'),
                 *iff(f'agent_slot_eq :l8 {SLOT_SEEN} 0', f'agent_set_slot :l8 {SLOT_SEEN} 1', 'gt :l10 0', 'agent_get_troop_id :l6 :l8',
                      'assign :l7 0', *iff('or:eq :l8 rtc_dec', 'troop_is_hero :l6', 'assign :l7 1'), 'assign :l12 :l3', *walk,
                      '!eq :l12 :l3', 'call_script rtc_un_put :l8 :l12 1'), 'end_try')]


def can_go(R, a, who):
    """대형 검사를 지난 병사 a를 나눌 수 있는가(:l4 = 병종): 대역·영웅·도주 중·공성탑을 미는 중이 아니고, who가 0이거나 그 병종."""
    return [f'!eq {a} rtc_dec', f'agent_slot_eq {a} {R.SLOT_ROUT} 0', f'agent_get_troop_id :l4 {a}', '!troop_is_hero :l4', f'or:eq {who} 0', f'eq {who} :l4', *not_pushing(a)]


def un_elig(R):
    """reg0 = 지금 나눌 수 있는 병사 수. 인자 1 = 팀, 2 = 대형, 3 = 병종(0 전체)."""
    return ['store_script_param_1 :l0', 'store_script_param_2 :l1', 'store_script_param :l22 3', 'assign :l26 0',
            *iff(*ME, 'try_for_agents :l8', *R.friend(':l8', ':l0'), 'eq :l3 :l1', '!eq :l8 :l9', *can_go(R, ':l8', ':l22'), 'val_add :l26 1', 'end_try'), 'assign reg0 :l26']


def part(out, n, pct):
    """out = n명의 pct%(반올림)."""
    return [f'store_mul {out} {n} {pct}', f'val_add {out} 50', f'val_div {out} 100']


def un_split(R):
    """나누기: 인자 1 = 팀, 2 = 대형, 3 = 병종(0 전체), 4 = 방식(0 비율, 1 인원), 5 = 비율이나 인원, 6 = 보낼 대형(비어 있어야 한다). reg0 = 보낸 수.
    카메라 기준 오른쪽 병사부터 정확히 그 수만큼(같은 자리면 에이전트 번호 순서). 병사마다 자리 값을 슬롯에 적고, 그 값을 넘는 병사가 그 수 이하인 가장 작은 경계를 반씩 좁혀 찾는다.
    보낼 사람이 없거나 보낼 대형에 사람이 있으면 아무것도 바꾸지 않는다. 새 대형은 앞 대형의 줄 수·간격·앞 방향·사격 상태를 그대로 받는다."""
    look = ('rw', 'sl', 'cw', 'vm', 'vt', 'vf')
    copy = [*chain(':l1', range(9), lambda k: [f'assign :l{50 + i} rtc_{v}{k}' for i, v in enumerate(look)]),
            *chain(':l25', range(9), lambda k: [f'assign rtc_{v}{k} :l{50 + i}' for i, v in enumerate(look)]),
            *iff('!eq rtc_dep 2', 'assign rtc_ofrm 3', 'team_get_hold_fire_order :l56 :l0 :l1', f'assign :l57 {R.ORD_FIRE}', *iff('eq :l56 1', f'assign :l57 {R.ORD_HOLD_FIRE}'),
                 *R.quiet('team_give_order :l0 :l25 :l57'))]
    body = ['is_between :l1 0 9', 'is_between :l25 0 9', '!eq :l1 :l25', *ME, 'call_script rtc_un_new',
            *bit(':l29', ':l25', ':l30'), *get(':l31', S_RSV), 'store_and :l31 :l31 :l29', 'eq :l31 0',
            'set_fixed_point_multiplier 100', 'assign :l26 0', 'assign :l27 0',
            'try_for_agents :l8', f'agent_set_slot :l8 {SLOT_UK} 0', *R.friend(':l8', ':l0'), '!eq :l8 :l9',
            'try_begin', 'eq :l3 :l25', 'val_add :l27 1',
            ELSE, 'eq :l3 :l1', *can_go(R, ':l8', ':l22'),
            f'agent_get_position {R.P_PK} :l8', f'position_transform_position_to_local {R.P_LOC} {R.P_CAM} {R.P_PK}', f'position_get_x :l5 {R.P_LOC}',
            f'val_clamp :l5 {-KEYM} {KEYM + 1}', f'val_add :l5 {KEY0}', f'agent_set_slot :l8 {SLOT_UK} :l5', 'val_add :l26 1', 'end_try', 'end_try',
            'eq :l27 0',
            'try_begin', 'eq :l23 1', 'assign :l39 :l24', ELSE, *part(':l39', ':l26', ':l24'), 'end_try', 'val_min :l39 :l26', 'gt :l39 0', 'assign :l40 :l39',
            # 경계 :l29: 자리 값이 이보다 큰 병사가 :l40명 이하인 가장 작은 값
            'assign :l28 0', f'assign :l29 {2 * KEY0}',
            f'try_for_range :l30 0 {HALF}', 'store_add :l31 :l28 :l29', 'val_div :l31 2', 'assign :l32 0',
            'try_for_agents :l8', f'agent_get_slot :l33 :l8 {SLOT_UK}', 'gt :l33 :l31', 'val_add :l32 1', 'end_try',
            'try_begin', 'gt :l32 :l40', 'assign :l28 :l31', ELSE, 'assign :l29 :l31', 'end_try', 'end_try',
            'assign :l34 :l40', 'try_for_agents :l8', f'agent_get_slot :l33 :l8 {SLOT_UK}', 'gt :l33 :l29', 'val_sub :l34 1', 'end_try',      # 경계에 걸린 병사 가운데 더 보낼 수
            *bit(':l35', ':l1', ':l37'), *bit(':l36', ':l25', ':l37'), 'val_add :l35 :l36', *put(S_ANY, 1),      # 먼저 켠다: 아래의 명령 뒤에 rtc_un_fix가 일한다
            'call_script rtc_un_clear :l0 :l35', *copy,
            'try_for_agents :l8', f'agent_get_slot :l33 :l8 {SLOT_UK}', 'gt :l33 0', 'assign :l41 0',
            'try_begin', 'gt :l33 :l29', 'assign :l41 1', ELSE, 'eq :l33 :l29', 'gt :l34 0', 'val_sub :l34 1', 'assign :l41 1', 'end_try',
            'eq :l41 1', 'call_script rtc_un_put :l8 :l25 1', 'end_try',
            *iff('eq :l23 0', 'call_script rtc_un_rule :l1 :l25 :l22 :l24 :l26 :l40 0'),
            'call_script rtc_un_settle :l0 :l35', 'call_script rtc_sel :l0 :l25 0', 'assign rtc_mkf -1']
    return ['store_script_param_1 :l0', 'store_script_param_2 :l1', *[f'store_script_param :l{19 + n} {n}' for n in range(3, 7)], 'assign :l40 0', *iff(*body), 'assign reg0 :l40']


def un_merge(R):
    """합치기: 인자 1 = 팀, 2 = 고른 대형 묶음. 사람이 있는 것들을 번호가 가장 앞선 대형으로 모은다(영웅·대역·도주 중인 병사도). 증원도 따라오게 차례를 적는다."""
    return ['store_script_param_1 :l0', 'store_script_param_2 :l1', 'assign rtc_mkf -1', 'call_script rtc_count :l0',
            'assign :l20 0', 'assign :l21 -1', 'assign :l22 0',
            *[x for k in range(9) for x in iff(f'store_and :l4 :l1 {1 << k}', 'gt :l4 0', f'gt rtc_fn{k} 0', 'val_add :l20 1', f'val_add :l22 {1 << k}', *iff('eq :l21 -1', f'assign :l21 {k}'))],
            'try_begin', '!ge :l20 2', f'display_message {R.Q["u_two"]}',
            ELSE, *ME, 'call_script rtc_un_new', *put(S_ANY, 1), 'call_script rtc_un_clear :l0 :l22', 'assign :l23 0',
            'try_for_agents :l8', *mine(':l8', ':l0', ':l3'), '!eq :l3 :l21', *bit(':l5', ':l3', ':l6'), 'store_and :l4 :l22 :l5', 'gt :l4 0',
            'call_script rtc_un_put :l8 :l21 1', 'val_add :l23 1', 'end_try',
            *R.per_div(':l5', ':l6', 'store_and :l4 :l22 :l6', 'gt :l4 0', '!eq :l5 :l21', 'call_script rtc_un_rule :l5 :l21 0 100 0 0 1'),
            'call_script rtc_un_settle :l0 :l22', 'call_script rtc_sel :l0 :l21 0', 'assign rtc_mkf -1',
            'str_store_class_name 1 :l21', 'assign reg1 :l23', 'store_add reg2 :l21 1', f'display_message {R.Q["u_join"]}', 'end_try']


def un_reset(R):
    """편성대로: 인자 1 = 팀. 이번 전투에서 옮긴 병사를 처음 대형(저장 편성이 있으면 그 대형)으로 되돌리고 나눈 차례를 지운다. 대형이 바뀌는 병사가 없으면 알리기만 한다."""
    orig = [*mine(':l8', ':l0', ':l3'), f'agent_get_slot :l7 :l8 {SLOT_U0}', 'gt :l7 0', 'val_sub :l7 1']
    return ['store_script_param_1 :l0',
            *iff(*ME, 'call_script rtc_un_new', 'assign :l22 0', 'assign :l23 9',
                 'try_for_agents :l8', *orig, '!eq :l7 :l3', *bit(':l5', ':l3', ':l6'), 'val_or :l22 :l5', *bit(':l5', ':l7', ':l6'), 'val_or :l22 :l5', 'val_min :l23 :l7', 'end_try',
                 *iff('gt :l22 0', 'call_script rtc_un_clear :l0 :l22'),
                 'try_for_agents :l8', *orig, 'call_script rtc_un_put :l8 :l7 0', 'end_try',
                 *put(S_NR, 0), *put(S_ANY, 0),
                 'try_begin', 'gt :l22 0', 'call_script rtc_un_settle :l0 :l22', 'call_script rtc_sel :l0 :l23 0', 'assign rtc_mkf -1', f'display_message {R.Q["u_orig"]}', ELSE, f'display_message {R.Q["u_noch"]}', 'end_try')]


# ------------------------------------------------------------------ 화면
def men(out, d, t):
    """out = 대형 d의 인원(rtc_count가 플레이어 에이전트 슬롯에 적어 둔 것)."""
    return [*base(t, d, UN.HD + UN.H_MEN, UN.HW), f'agent_get_slot {out} :l9 {t}']


def picked(team, cnt, src):
    """cnt = 고른 대형 가운데 사람이 있는 것의 수, src = 그 가운데 마지막 번호. 대형 대신 병종을 골랐으면 그 병종들의 대형을 센다(:l18 = 1)."""
    each = lambda cond: [x for k in range(9) for x in iff(*cond(k), f'gt rtc_fn{k} 0', f'val_add {cnt} 1', f'assign {src} {k}')]  # noqa: E731
    return [f'assign {cnt} 0', f'assign {src} -1', 'assign :l18 0', *each(lambda k: [f'class_is_listening_order {team} {k}']),
            *iff(f'eq {cnt} 0', 'call_script rtc_kd_divs', 'gt reg0 0', 'assign :l18 1', 'assign :l17 reg0', *each(lambda k: [f'store_and :l19 :l17 {1 << k}', 'gt :l19 0']))]


def next_empty(out, step, src):
    """out(대형, -1 없음)에서 step(1·-1) 쪽으로 돌아가며 다음 빈 대형(src와 저장 편성이 잡아 둔 것은 빼고). 없으면 -1."""
    return ['assign :l45 -1', f'assign :l46 {out}', *iff('!ge :l46 0', 'assign :l46 8'),
            'try_for_range :l47 0 9', f'val_add :l46 {step}', *iff('ge :l46 9', 'assign :l46 0'), *iff('!ge :l46 0', 'assign :l46 8'),
            'eq :l45 -1', f'!eq :l46 {src}', *men(':l48', ':l46', ':l49'), 'eq :l48 0', *bit(':l49', ':l46', ':l50'), *get(':l48', S_RSV), 'store_and :l48 :l48 :l49', 'eq :l48 0', 'assign :l45 :l46', 'end_try', f'assign {out} :l45']


def split_scope(R):
    """picked 직후. :l80은 전체 0, 일반 병종 번호, 다중 -1, 동료 -2. 표시와 입력의 공통 판정."""
    kd = R.KD
    return ['assign :l80 0', *iff('eq :l18 1', 'assign :l80 -1', *kd.picked(':l81'), *kd.only(':l81', ':l82'),
                                  'assign :l80 :l82', *iff('troop_is_hero :l82', 'assign :l80 -2'))]


def un_click(R):
    """나누기 버튼과 창의 단추를 눌렀을 때: 인자 1 = 팀, 2 = 화면 구역."""
    q = lambda k: R.Q[k]  # noqa: E731
    opening = [*picked(':l0', ':l20', ':l21'), *split_scope(R), 'try_begin',
               'eq :l80 -2', f'display_message {q("u_hero")}', ELSE, 'eq :l80 -1', f'display_message {q("u_single")}',
               ELSE, '!eq :l20 1', f'display_message {q("u_one")}',
               ELSE, 'assign :l22 -1', *next_empty(':l22', 1, ':l21'), 'try_begin', 'eq :l22 -1', f'display_message {q("u_full")}',
               ELSE, 'val_add :l21 1', 'val_add :l22 1', *put(S_W, ':l21'), *put(S_WHO, ':l80'), *put(S_MODE, 0), *put(S_PCT, 50), *put(S_NUM, 0), *put(S_DST, ':l22'), *put(UN.S_TIP, 0),      # 병종 목록과 창은 한 번에 하나만
               'end_try', 'end_try']
    # 병종 고르기: 전체(-1) → 그 대형에 사람이 있는 일반 병종들 → 전체
    who = ['store_mul :l23 :l3 2', 'val_sub :l23 1', *base(':l24', ':l21', UN.LS, 2 * UN.TMAX), *base(':l25', ':l21', UN.HD, UN.HW), 'agent_get_slot :l26 :l9 :l25', 'assign :l27 -1',
           'try_for_range :l28 0 :l26', 'store_mul :l29 :l28 2', 'val_add :l29 :l24', 'agent_get_slot :l30 :l9 :l29', 'eq :l30 :l22', 'gt :l22 0', 'assign :l27 :l28', 'end_try',
           'assign :l31 -1', 'store_add :l32 :l26 2', 'try_for_range :l28 0 :l32', 'eq :l31 -1', 'val_add :l27 :l23',
           *iff('!ge :l27 -1', 'store_sub :l27 :l26 1'), *iff('ge :l27 :l26', 'assign :l27 -1'),
           'try_begin', 'eq :l27 -1', 'assign :l31 0', ELSE, 'store_mul :l29 :l27 2', 'val_add :l29 :l24', 'agent_get_slot :l30 :l9 :l29', 'val_add :l29 1', 'agent_get_slot :l33 :l9 :l29', 'gt :l33 0',
           '!troop_is_hero :l30', 'assign :l31 :l30', 'end_try', 'end_try', 'val_max :l31 0', *put(S_WHO, ':l31')]
    count = ['call_script rtc_un_elig :l0 :l21 :l22', 'assign :l34 reg0']
    mode = ['try_begin', 'eq :l35 0', *count, *get(':l36', S_PCT), *part(':l37', ':l34', ':l36'), 'val_max :l37 1', *put(S_NUM, ':l37'), *put(S_MODE, 1), ELSE, *put(S_MODE, 0), 'end_try']
    amount = [*chain(':l3', range(C_AMT, C_AMT + 4), lambda j: [f'assign :l38 {STEP[j - C_AMT]}']),
              'try_begin', 'eq :l35 0', *get(':l36', S_PCT), 'val_add :l36 :l38', 'val_clamp :l36 1 101', *put(S_PCT, ':l36'),
              ELSE, *count, *get(':l37', S_NUM), 'val_min :l37 :l34', 'val_add :l37 :l38', 'val_min :l37 :l34', 'val_max :l37 1', *put(S_NUM, ':l37'), 'end_try']
    dst = [f'store_sub :l23 :l3 {C_DST}', 'val_mul :l23 2', 'val_sub :l23 1', *get(':l22', S_DST), 'val_sub :l22 1', *next_empty(':l22', ':l23', ':l21'), 'val_add :l22 1', *put(S_DST, ':l22')]
    go = [*get(':l39', S_DST), 'val_sub :l39 1', 'try_begin', 'eq :l35 0', *get(':l36', S_PCT), ELSE, *get(':l36', S_NUM), 'end_try',
          'try_begin', '!ge :l39 0', f'display_message {q("u_full")}',
          ELSE, 'call_script rtc_un_split :l0 :l21 :l22 :l35 :l36 :l39', 'assign reg1 reg0',
          'try_begin', 'gt reg1 0', *put(S_W, 0), 'str_store_class_name 1 :l39', 'store_add reg2 :l39 1', f'display_message {q("u_split")}', ELSE, *put(S_W, 0), f'display_message {q("u_none")}', 'end_try', 'end_try']
    ctl = [f'store_sub :l3 :l1 {Z_C}', f'is_between :l3 0 {len(CTL)}', *get(':l21', S_W), 'gt :l21 0', 'val_sub :l21 1', *get(':l22', S_WHO), *get(':l35', S_MODE),
           'try_begin', '!gt :l3 1', *who, ELSE, f'eq :l3 {C_MODE}', *mode, ELSE, f'is_between :l3 {C_AMT} {C_AMT + 4}', *amount, ELSE, f'is_between :l3 {C_DST} {C_DST + 2}', *dst,
           ELSE, f'eq :l3 {C_OK}', *go, ELSE, *put(S_W, 0), 'end_try']
    return ['store_script_param_1 :l0', 'store_script_param_2 :l1',
            *iff(*ME, *put(S_DIRTY, 1), *iff('eq rtc_mkf -1', 'call_script rtc_count :l0'),
                 'try_begin', f'eq :l1 {Z_U}', *get(':l21', S_W), 'try_begin', 'gt :l21 0', *put(S_W, 0), ELSE, *opening, 'end_try',
                 ELSE, f'eq :l1 {Z_U + 1}', *put(S_W, 0), *R.sel_mask(':l0', ':l4'), 'call_script rtc_un_merge :l0 :l4',
                 ELSE, f'eq :l1 {Z_U + 2}', *put(S_W, 0), 'call_script rtc_un_reset :l0',
                 ELSE, *ctl, 'end_try')]


def ov(R, j, t=':l40'):
    """t = 나누기 화면의 j번째 오버레이(상수나 지역 변수). 병종 목록 바로 뒤에 이어 만든다."""
    return [f'store_add {t} rtc_aw0 {UN.first(R) + UN.CARD_OV * 9 + UN.TIP_OV}', f'val_add {t} {j}']


def load(R, mesh):
    """자유 카메라 화면 불러오기의 끝(부대 카드 뒤): 버튼 셋과 창을 만든다. 창은 닫은 채. 카드를 켠 전투에만. 고정 소수 1000."""
    white = mesh['mesh_white_plane']
    at = lambda x, y: [f'position_set_x 1 {x}', f'position_set_y 1 {y}', 'overlay_set_position :l26 1']  # noqa: E731
    size = lambda w, h: [f'position_set_x 1 {w}', f'position_set_y 1 {h}', 'overlay_set_size :l26 1']  # noqa: E731
    plate = lambda x, y, w, h, c, a: [f'create_mesh_overlay :l26 {white}', f'overlay_set_color :l26 {c}', f'overlay_set_alpha :l26 {a}', *size(w * 50, h * 50), *at(x, y)]  # noqa: E731
    text = lambda q, x, y, sz, fl=R.TF_CENTER, c=R.HINT_INK: [f'create_text_overlay :l26 {R.Q[q]} {fl | R.TF_OUTLINE}', *size(sz, sz), f'overlay_set_color :l26 {c}', *at(x, y)]  # noqa: E731
    E, hide = UN.EDGE, ['overlay_set_display :l26 0']
    out = [x for q, bx in zip(BTNS, BTN_X) for x in (
        *plate(bx - E, BTN_Y - E, BTN_W + 2 * E, BTN_H + 2 * E, R.SEL_INK, UN.EDGE_A), *hide, *plate(bx, BTN_Y, BTN_W, BTN_H, *UN.CARD_INK),
        *text(q, bx + BTN_W // 2, BTN_Y + 6, BTN_SZ))]
    out += [*plate(WX - E, WY - E, WW + 2 * E, WH + 2 * E, R.SEL_INK, UN.EDGE_A), *hide, *plate(WX, WY, WW, WH, 0x000000, 0xE0), *hide]
    out += [x for q, cx, cy, w in CTL for x in (*plate(WX + cx, WY + cy, w, CH, *CTL_INK), *hide, *text(q, WX + cx + w // 2, WY + cy + 5, VSZ), *hide)]
    out += [x for q, y in LABELS for x in (*text(q, WX + 14, WY + y + 5, VSZ, R.TF_LEFT), *hide)]
    out += [x for i, (cx, cy) in enumerate(VALUES) for x in (*text('u_title', WX + cx, WY + cy, (UN.SZ_N, VSZ, ASZ, VSZ)[i], c=R.SEL_INK if i == 0 else R.HINT_INK), *hide)]
    return iff(*on(':l29'), *out, 'get_player_agent_no :l9', *iff('ge :l9 0', *put(S_W, 0), *put(S_VIS, 0)))


def fit(reg, ovr, room, extra, top=VSZ, t=(':l46', ':l47')):
    """글이 길면 칸(너비 room)에 맞게 줄인다(카드의 이름과 같은 어림). s레지스터 reg의 글, 오버레이 ovr, extra = 그 글 밖에 더 드는 너비(크기 1000), top = 가장 큰 크기, t = 쓸 지역 변수 둘. s4 = '가'여야 한다."""
    n, z = t
    return [f'str_length {n} {reg}', f'str_compare {z} {reg} 4', 'try_begin', f'!ge {z} 0', f'val_mul {n} {UN.NAME_EN}', ELSE, f'val_mul {n} {UN.NAME_KO}', 'end_try',
            f'val_add {n} {extra}', f'store_div {z} {room * 1000} {n}', f'val_clamp {z} {UN.NAME_MIN} {top + 1}', f'position_set_x 1 {z}', f'position_set_y 1 {z}', f'overlay_set_size {ovr} 1']


def un_draw(R):
    """매 프레임(부대 카드를 켠 화면): 인자 1 = 팀, 2 = 화면 구역. 버튼 셋의 모양과 창.
    나눌 수 있으면(사람이 있는 대형을 하나만 골랐고 빈 대형이 있음)·합칠 수 있으면(둘 이상)·되돌릴 것이 있으면 흰 글, 아니면 흐린 글.
    창이 열린 동안 다른 대형 하나를 고르면 그 대형으로 바꾸고, 하나가 아니게 되면 닫는다. 글은 병사를 센 프레임과 단추를 누른 뒤에 다시 쓴다."""
    q = lambda k: R.Q[k]  # noqa: E731
    # 위쪽 셋째 안내 줄만 교체한다. 하단의 실제 선택 인원은 계속 보인다.
    preview = ['assign :l37 0', 'try_begin',
               f'eq :l1 {Z_U}', 'eq :l80 -2', f'str_store_string 6 {q("u_hero")}', 'assign :l37 1',
               ELSE, f'eq :l1 {Z_U}', 'eq :l80 -1', f'str_store_string 6 {q("u_single")}', 'assign :l37 1',
               ELSE, f'eq :l1 {Z_U + 1}', 'ge :l20 2', 'eq :l18 0',
               *[x for k in reversed(range(9)) for x in iff(f'class_is_listening_order :l0 {k}', f'gt rtc_fn{k} 0', f'assign reg1 {k + 1}')],
               f'str_store_string 6 {q("k_join_tip")}', 'assign :l37 1',
               ELSE, f'eq :l1 {Z_U + 2}', 'eq :l24 1', f'str_store_string 6 {q("k_reset_tip")}', 'assign :l37 1', 'end_try',
               'store_sub :l38 rtc_hint 2', 'try_begin', 'eq :l37 1', 'overlay_set_text :l38 6', f'overlay_set_color :l38 {UN.FIRE_INK}',
               ELSE, f'agent_slot_eq :l9 {UN.S_HOV} 1', 'try_begin', *R.KD.flag(R.KD.FL_KS), f'str_store_string 6 {q("k_scope")}',
               ELSE, 'call_script rtc_key_names', f'str_store_string 6 {q("h3")}', f'overlay_set_color :l38 {R.HINT_INK}', 'end_try',
               'overlay_set_text :l38 6', 'end_try', *put(UN.S_HOV, ':l37')]
    can = (('eq :l20 1', 'ge :l22 1', 'ge :l80 0'), ('ge :l20 2', 'eq :l18 0'), ('eq :l24 1',))
    btn = [x for i in range(len(BTNS)) for x in (
        f'assign :l5 {UN.CARD_INK[0]}', *iff(f'eq :l1 {Z_U + i}', f'assign :l5 {UN.HOVER_INK}'), *ov(R, 3 * i + 1), 'overlay_set_color :l40 :l5',
        f'assign :l5 {UN.DIM}', *iff(*can[i], f'assign :l5 {R.HINT_INK}'), *ov(R, 3 * i + 2), 'overlay_set_color :l40 :l5')]
    btn += ['assign :l5 0', *iff('gt :l23 0', 'assign :l5 1'), *ov(R, 0), 'overlay_set_display :l40 :l5']
    show = lambda v: [f'try_for_range :l41 {O_WIN} {O_END}', *ov(R, ':l41'), f'overlay_set_display :l40 {v}', 'end_try']  # noqa: E731
    hover = [f'try_for_range :l41 0 {len(CTL)}', f'assign :l5 {CTL_INK[0]}', f'store_add :l42 :l41 {Z_C}', *iff('eq :l42 :l1', f'assign :l5 {CTL_HOVER}'),
             'store_mul :l42 :l41 2', f'val_add :l42 {O_CTL}', *ov(R, ':l42'), 'overlay_set_color :l40 :l5', 'end_try']
    write = ['set_fixed_point_multiplier 1000', f'str_store_string 4 {q("c_ga")}',
             'store_sub :l25 :l23 1', 'str_store_class_name 1 :l25', 'assign reg1 :l23', f'str_store_string 2 {q("u_title")}', *ov(R, O_VAL), 'overlay_set_text :l40 2',
             # 대상이 사라져도 다른 병종으로 자동 확대하지 않는다.
             *get(':l26', S_WHO), 'call_script rtc_un_elig :l0 :l25 :l26', 'assign :l27 reg0',
             *iff('eq :l27 0', 'gt :l26 0', *put(S_W, 0), *put(S_VIS, 0), *show(0), *ov(R, 0), 'overlay_set_display :l40 0', f'display_message {q("u_none")}'),
             'assign reg2 :l27',
             *ov(R, O_VAL + 1),
             'try_begin', 'eq :l26 0', f'str_store_string 2 {q("u_all")}', f'position_set_x 1 {VSZ}', f'position_set_y 1 {VSZ}', 'overlay_set_size :l40 1',
             ELSE, 'str_store_troop_name 5 :l26', f'str_store_string 2 {q("u_trp")}', *fit(5, ':l40', VAL_W, 70), 'end_try', 'overlay_set_text :l40 2',
             *get(':l28', S_MODE),
             'try_begin', 'eq :l28 0', *get('reg3', S_PCT), *part('reg4', ':l27', 'reg3'), f'str_store_string 2 {q("u_pct")}', f'str_store_string 3 {q("u_mpct")}',
             ELSE, *get('reg4', S_NUM), 'val_min reg4 :l27', f'str_store_string 2 {q("u_num")}', f'str_store_string 3 {q("u_mnum")}', 'end_try',
             *ov(R, O_CTL + 2 * C_OK + 1), 'try_begin', 'eq :l28 0', *get(':l38', S_NR), f'!ge :l38 {RMAX}', f'str_store_string 6 {q("u_ratio_ok")}', ELSE, f'str_store_string 6 {q("u_count_ok")}', 'end_try', 'overlay_set_text :l40 6',
             *ov(R, O_VAL + 2), 'overlay_set_text :l40 2', *ov(R, O_CTL + 2 * C_MODE + 1), 'overlay_set_text :l40 3',
             # 보낼 대형. 그사이 사람이 생겼거나 나눌 대형과 같아졌으면 다음 빈 대형으로
             *get(':l29', S_DST), 'val_sub :l29 1', 'assign :l30 0', *iff('ge :l29 0', '!eq :l29 :l25', *men(':l31', ':l29', ':l32'), 'eq :l31 0', 'assign :l30 1'),
             *iff('eq :l30 0', *next_empty(':l29', 1, ':l25'), 'store_add :l31 :l29 1', *put(S_DST, ':l31')), *ov(R, O_VAL + 3),
             'try_begin', 'ge :l29 0', 'str_store_class_name 1 :l29', 'store_add reg1 :l29 1', f'str_store_string 2 {q("c_name")}', *fit(1, ':l40', VAL_W, 17),
             ELSE, f'str_store_string 2 {q("u_nodst")}', f'position_set_x 1 {VSZ}', f'position_set_y 1 {VSZ}', 'overlay_set_size :l40 1', 'end_try', 'overlay_set_text :l40 2']
    return ['store_script_param_1 :l0', 'store_script_param_2 :l1',
            *iff(*ME, *picked(':l0', ':l20', ':l21'), *split_scope(R), 'assign :l22 0', *get(':l35', S_RSV), *[x for k in range(9) for x in iff(f'eq rtc_fn{k} 0', f'store_and :l36 :l35 {1 << k}', 'eq :l36 0', 'val_add :l22 1')], *get(':l23', S_W), *get(':l24', S_ANY),
                 *iff('gt :l23 0', 'store_sub :l25 :l23 1', 'try_begin', '!eq :l20 1', 'assign :l23 0', *put(S_W, 0),
                      ELSE, '!eq :l21 :l25', 'store_add :l23 :l21 1', *put(S_W, ':l23'), *put(S_WHO, 0), *put(S_DIRTY, 1), 'end_try'),
                 *btn, *preview, *get(':l33', S_VIS),
                 'try_begin', 'eq :l23 0', *iff('eq :l33 1', *show(0), *put(S_VIS, 0)),
                 ELSE, *iff('eq :l33 0', *show(1), *put(S_VIS, 1), *put(S_DIRTY, 1)), *hover, *get(':l34', S_DIRTY),
                 'or:eq :l34 1', 'eq rtc_mkf 0', *put(S_DIRTY, 0), *write, 'end_try')]


def mouse_zone(R):
    """rtc_ui_zone의 갈래: 창(열려 있을 때)과 나누기 버튼 셋. 버튼 사이 틈은 2(지면으로 새지 않게)."""
    x0, y0, x1, y1 = BTN_AREA
    return [ELSE, *on(':l4'), f'is_between :l0 {WX - 2} {WX + WW + 3}', f'is_between :l1 {WY - 2} {WY + WH + 3}', 'get_player_agent_no :l9', 'ge :l9 0', *get(':l4', S_W), 'gt :l4 0', f'assign reg0 {Z_W}',
            *[x for j, (_, cx, cy, w) in enumerate(CTL) for x in iff(f'is_between :l0 {WX + cx} {WX + cx + w + 1}', f'is_between :l1 {WY + cy} {WY + cy + CH + 1}', f'assign reg0 {Z_C + j}')],
            ELSE, *on(':l4'), f'is_between :l0 {x0} {x1 + 1}', f'is_between :l1 {y0} {y1 + 1}', 'assign reg0 2',
            *[x for i, bx in enumerate(BTN_X) for x in iff(f'is_between :l0 {bx} {bx + BTN_W + 1}', f'is_between :l1 {BTN_Y} {BTN_Y + BTN_H + 1}', f'assign reg0 {Z_U + i}')]]


def mark_zone():
    """rtc_zone_hit의 갈래: 창이 열려 있으면 그 자리의 화면 표식을 숨긴다."""
    return [ELSE, *on(':l6'), *over((WX, WY, WX + WW, WY + WH)), 'get_player_agent_no :l9', 'ge :l9 0', *get(':l6', S_W), 'gt :l6 0']


def scripts(R):
    return {'rtc_un_put': un_put(R), 'rtc_un_clear': un_clear(R), 'rtc_un_settle': un_settle(R), 'rtc_un_rule': un_rule(R), 'rtc_un_new': un_new(R), 'rtc_un_elig': un_elig(R),
            'rtc_un_split': un_split(R), 'rtc_un_merge': un_merge(R), 'rtc_un_reset': un_reset(R), 'rtc_un_click': un_click(R), 'rtc_un_draw': un_draw(R), 'rtc_un_fix': un_fix(R)}


def triggers(R):
    """나누거나 합친 적이 있거나 저장 편성으로 배정한 전투만: 정한 대형 지키기와 증원(배치 중에도)."""
    return [((R.KEEP_DT, '0.000000', '0.000000'), ['eq rtc_on 1'], iff(*ME, *keeping(), 'call_script rtc_un_new'))]


# ------------------------------------------------------------------ 원본이 대형을 바꾸는 줄 막기
# 템플릿마다 감싸는 자리 수: 말 타기(-55), 생성(-25: 원거리 무기, 말), 탄약 소진(-58), 화살 받아 가기(V). 1초마다 슬롯 46대로 되돌리는 원본 트리거는 그대로 둔다(같은 일)
GUARD_N = {'mst_lead_charge': 4, 'mst_village_attack_bandits': 3, 'mst_village_raid': 1, 'mst_castle_attack_walls_defenders_sally': 1, 'mst_castle_attack_walls_belfry': 2, 'mst_castle_attack_walls_ladder': 2}
GUARD_SCRIPTS = {'siege_move_archers_to_archer_positions': 2}      # 공성 수비: 자리에 닿은 병사를 8·9번 대형으로


def guard(ops, ss, asm, div=46):
    """연산 ops(기호 ss)의 'agent_set_division A X'(과 바로 뒤의 'agent_set_slot A 46 X')를 '우리가 정하지 않은 병사만'으로 감싼다. (새 ops, 감싼 수).
    X를 바로 앞에서 슬롯 46에서 읽은 것(원본의 되돌리기)은 그대로 둔다."""
    out, n, i = [], 0, 0
    while i < len(ops):
        s = ss[i].split()
        if s[0] != 'agent_set_division' or any(p == f'agent_get_slot {s[2]} {s[1]} {div}' for p in ss[max(0, i - 6):i]):
            out.append(ops[i])
            i += 1
            continue
        j = i + (2 if i + 1 < len(ops) and ss[i + 1] == f'agent_set_slot {s[1]} {div} {s[2]}' else 1)
        out += asm(['try_begin', f'agent_slot_eq {s[1]} {SLOT_UN} 0'], 'split guard') + ops[i:j] + asm(['end_try'], 'split guard')
        n, i = n + 1, j
    return out, n
