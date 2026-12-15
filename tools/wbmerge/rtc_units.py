"""전장 지휘의 부대 카드(1단계, docs/rtc/RTC_03_UNITS_PLAN.md 4-1절). rtc_patch.py(빌드 19단계)가 부른다. 따로 돌리지 않는다.

- 고르기: 카드·숫자 키·가운데 클릭이 모두 rtc_sel 하나를 쓴다(Ctrl이면 더하거나, 이미 골랐으면 뺀다).
- 세기: rtc_count가 CNT_MS마다 병사를 한 번만 돌며 대형별 인원·평균 위치, 병종별 인원, 도주·대역·임시 병과, 무장을 함께 센다.
  화면 표식(rtc_marks)·대기열 그리기(rtc_q_draw)·카드(rtc_cards)가 같은 결과를 쓴다.
- 하단 명령은 rtc_orders.py에서 그린다. 진형 선택 상태는 여기서 계산한다.
- 카드 글과 병종 목록은 CARD_MS마다, 고른 대형이 바뀌면 바로 다시 쓴다.
- 카드 왼쪽의 병종 탭을 누르면 그 부대의 병종 목록(rtc_tip)이 열리고, 다시 누르면 닫힌다. 고르기와 명령은 rtc_kinds.py(2026-12-14 사용자 결정: 마우스를 올리면 뜨던 설명 칸을 없애고 목록으로 바꿈).

전역 변수 자리가 1칸뿐이라 상태는 플레이어 에이전트의 슬롯에 둔다(대기열과 같은 방식: 전투마다 0에서 시작하고 세이브에 남지 않는다).
켬 상태는 rtc_fl의 비트 FL_CARD(전투 시작 트리거가 설정 파일에서 읽어 둔다).
함수의 R은 rtc_patch 모듈이다(서로 불러오지 않게 넘겨받는다)."""

ELSE = 'else_try_begin'
TF_RIGHT = 8
FL_CARD, FL_RMB = 16, 32                  # rtc_fl 비트: 카드를 보임, 오른쪽 버튼을 카드 위에서 눌렀음(뗄 때까지 시점을 돌리지 않는다)

# 카드 줄(1000 x 750, 왼쪽 아래가 원점): 화면 오른쪽 아래의 좁은 세로 줄. 첫 카드가 위. 자유 카메라 동안 전투 정보(플레이어·말 초상화)를 숨기므로 맨 아래까지 쓴다(rtc_kinds.triggers).
# 2026-12-13 사용자 결정: 화면 아래 가로 줄에 두었더니 전투 알림이 쌓이면 왼쪽 카드 세 장을 덮었다. 2026-12-14 사용자 결정: 폭을 줄여(196, 144, 120) 오른쪽 아래 끝에 붙이고
# 나누기·합치기·편성대로를 카드 위(작은 지도 아래)에, 병종 목록을 여는 병종 탭을 카드 왼쪽에 둔다. 테두리까지 x 998: 화면 끝 이동 구역(997부터)에 글이 들지 않는다
CARD_X, CARD_Y, CARD_DY, CARD_W, CARD_H = 876, 318, 38, 120, 36      # CARD_Y = 첫 카드의 아래. 카드 k는 CARD_DY x k만큼 아래
KB_W = 48                                 # 병종 탭은 나누기 버튼과 왼쪽 끝을 맞춘다
KB_X = CARD_X - 4 - KB_W
CARDS = (KB_X, CARD_Y - CARD_DY * 8, CARD_X + CARD_W, CARD_Y + CARD_H)      # 병종 탭과 카드 사이 틈도 포함한 줄 전체
EDGE = 2                                  # 카드 선택 띠와 버튼 테두리 폭
CARD_INK, EDGE_A, DIM = (0x010304, 0xEA), 0xF8, 0xBDCBC7      # 바탕(색, 불투명도), 테두리 불투명도, 빈 대형의 글자색
SZ, SZ_N, SZ_F, SZ_K = 750, 850, 600, 800             # 카드 글, 인원, 사격 상태, 병종 수 글 크기
NAME_W, NAME_FIRE_W = 82, 46             # 윗줄 오른쪽은 사격 상태가 있는 동안만 비운다
NAME_MIN, NAME_KO, NAME_EN = 400, 17, 9      # 이름 글의 가장 작은 크기, 글자 하나의 너비 어림(크기 1000): 한글, 영문·숫자
FIRE_INK = 0xFFD18B                       # 사격 상태(보통이 아닐 때만 뜬다)
# 글 다섯의 카드 안 자리와 맞춤: 윗줄 번호와 이름·사격, 아랫줄 명령과 인원. 왼쪽 탭에 병종 수
KB_Y = 9                                 # 화살표와 수는 한 줄. 엔진의 좌우 여백을 따로 보정한다
L_POS = ((22, 17), (116, 0), (KB_X + KB_W - 5 - CARD_X, KB_Y), (22, 1), (116, 18))
L_RIGHT = (1, 2, 4)
L_SIZE = (SZ, SZ_N, SZ_K, SZ, SZ_F)
KT_AT = (KB_X - CARD_X - 2, KB_Y)
R_PAD = 16.5                              # 오른쪽 맞춤 글은 준 자리보다 (글 크기 / 1000) x 이만큼 왼쪽에서 끝난다(2026-12-14 게임 측정). 그만큼 더해 둔다
ICON_AT = (4, 7, 22)                      # 병과 그림의 카드 안 자리와 높이(너비는 높이 x 0.7). 글 왼쪽 칸에 따로 둔다
ICONS = ['u_inf', 'u_spear', 'u_bow', 'u_xbow', 'u_cav', 'u_hbow', 'u_hero']      # 보병·창병·궁병·석궁병·기병·기마 궁수·영웅(sheet7.jpg의 앞 일곱 칸)
NICON, NLINE = len(ICONS), len(L_POS)
# 카드 한 장의 오버레이 차례: 선택 띠, 바탕, 병종 탭 바탕, 그림, 글 다섯, 화살표
O_KB, O_IC = 2, 3
O_LINE = O_IC + NICON
O_KT = O_LINE + NLINE
CARD_OV = O_KT + 1

# 병종 목록(병종 탭 왼쪽, 위 끝을 카드에 맞춘다): 제목, 병종 ROWS줄(더 많으면 휠로 넘긴다), 맨 아래 줄(넘긴 자리, 도주·대역·임시)
TIP_W, TIP_DY, TIP_PAD, ROWS, TIP_YMIN = 290, 24, 8, 14, 84      # 너비, 줄 간격, 위아래 여백, 한 번에 보이는 병종 수, 아래 끝 한도('고른 대형' 줄 위)
TIP_X = 824 - 6 - TIP_W                   # 긴 목록은 카드 줄보다 위로 올라가므로 나누기 버튼(x 824부터)도 비킨다
T_HEAD, T_FOOT, T_ROW = 1, 2, 3           # 오버레이: 0 바탕판, 제목, 맨 아래 줄, 이어서 줄마다 바탕·이름·인원과 명령
TIP_OV = T_ROW + 3 * ROWS
TIP_INK = (0x010303, 0xF2)
INFO_SZ, ROW_NAME_W = 700, 172            # 인원·명령 글 크기, 이름에 쓸 수 있는 너비
ROW_SEL = 0x01120F                        # 고른 줄의 바탕색

CNT_MS, CARD_MS, DBL_MS = 100, 250, 300      # 세는 간격, 카드 글 간격, 두 번 클릭(ms)
PITCH_MIN = 2000                          # 두 번 클릭: 카메라가 이보다(앞 100 m에 cm) 덜 숙였으면 이만큼 숙인 것으로 보고 물러날 거리를 정한다

# 플레이어 에이전트 슬롯
S_CNT, S_CARD, S_HOV, S_HOVT, S_CLK, S_CLKT, S_TIP, S_TIPH, S_TIPY = range(1800, 1809)      # 센 시각, 카드를 쓴 시각, 편성 안내 표시·미사용, 누른 카드+1·시각, 병종 목록의 카드+1(0 닫힘)·높이·아래 끝
# 병종 목록: 첫 줄의 차례, 보이는 줄 수, 그려져 있음(1), 바로 다시 쓸 것(1), 줄마다 병종, 줄마다 골랐음(1)
S_LTOP, S_LN, S_LVIS, S_DIRTY, S_LR = range(4460, 4465)
S_LS = S_LR + ROWS
HD, HW = 1810, 10                         # 대형 k의 머리: HD + HW x k
H_N, H_ROUT, H_DEC, H_TMP, H_OVER, H_MEN, H_PICK = range(7)      # 본 병종 수(목록 길이), 도주, 대역, 임시 병과, 목록이 찬 뒤의 병종 인원, 인원, 선택 인원
CLS = 1900                                # 무장별 인원: CLS + NICON x k + 무장
LS, TMAX = 2000, 60                       # 대형 k의 병종 목록: LS + 2 x TMAX x k + 2 x i = 병종, +1 = 인원. 본 병종을 끝에 더하기만 한다
S_END = LS + 2 * TMAX * 9
SLOT_TI, SLOT_CLS = 1216, 1217            # 병사의 슬롯: 병종 목록에서의 자리+1(대형이 바뀌면 병종이 달라 다시 찾는다), 무장+1(처음 셀 때 정한다)

T_HORSE, T_POLE, T_BOW, T_XBOW, T_PISTOL, T_MUSKET = 1, 4, 8, 9, 16, 17      # itp_type_*

NAMES = ['rtc_sel', 'rtc_count', 'rtc_cards', 'rtc_tip', 'rtc_card_click', 'rtc_zone_hit', 'rtc_btns']
TEXTS = [     # 2026-12-13(끝에만): 부대 카드
    ('k_nocard', '{!}nocard'),
    ('on4', '부대 카드'),
    ('c_name', '{reg1} {s1}'),
    ('c_men', '{reg2}'),
    ('c_none', '비어 있음'),
    ('c_kind', '{reg3}종'),
    ('c_fh', '사격중지'),
    ('c_fm', '수동사격'),
    ('c_fa', '자동사격'),
    ('c_wait', '{s3} +{reg4}'),
    ('c_dep', '배치 중'),
    ('o_hold', '고수'), ('o_follow', '따라옴'), ('o_charge', '돌격'), ('o_adv', '전진'), ('o_back', '물러남'), ('o_stand', '정지'), ('o_retreat', '후퇴'), ('o_line', '줄세움'), ('o_none', '명령 없음'),
    ('t_head', '{reg1} {s1}   {reg2}명'),
    ('t_row', '{s5}  {reg5}'),
    ('t_more', '외 {reg6}종  {reg7}'),
    ('t_rout', '{s6}도주 {reg8}명   '), ('t_dec', '{s6}대역 {reg8}명   '), ('t_tmp', '{s6}임시 {reg8}명'),
    # 2026-12-14(끝에만): 이름의 첫 글자가 한글인지 견줄 글, 대형 버튼 옆의 간격
    ('c_ga', '가'), ('g_pos', '간격 +{reg1}'), ('g_neg', '간격 {reg1}'), ('g_mix', '간격 혼합'),
]
ORDERS = ((0, 'o_hold'), (1, 'o_follow'), (2, 'o_charge'), (5, 'o_adv'), (6, 'o_back'), (11, 'o_stand'), (14, 'o_retreat'))      # mordr_* → 글


def iff(*body):
    return ['try_begin', *body, 'end_try']


def get(out, n):
    """out = 플레이어 에이전트(:l9)의 슬롯 n(상수)."""
    return [f'agent_get_slot {out} :l9 {n}']


def put(n, v):
    return [f'agent_set_slot :l9 {n} {v}']


def add1(at, by=1, t=':l98'):
    """플레이어 에이전트의 슬롯 at(변수) += by."""
    return [f'agent_get_slot {t} :l9 {at}', f'val_add {t} {by}', f'agent_set_slot :l9 {at} {t}']


def base(out, k, start, width):
    return [f'store_mul {out} {k} {width}', f'val_add {out} {start}']


def first(R):
    """카드 첫 오버레이 - rtc_aw0: 끌기 화살표, 대기열 깃발·점 바로 뒤에 이어 만든다."""
    return R.ARROW_N + 1 + R.Q_SETS * (1 + R.Q_DOTS)


def on(t):
    return [f'store_and {t} rtc_fl {FL_CARD}', f'gt {t} 0']


def sel(R):
    """대형 고르기: 인자 1 = 팀, 2 = 대형, 3 = 0 이것만, 1 더하기(이미 골랐으면 빼기). 카드·숫자 키·가운데 클릭이 함께 쓴다.
    엔진에는 하나만 빼는 연산이 없다(team_set_order_listener의 셋째 값 0은 '이것만 고르기'다): 고른 묶음을 읽고 모두 푼 뒤 나머지를 다시 더한다."""
    return ['store_script_param_1 :l0', 'store_script_param_2 :l1', 'store_script_param :l2 3',
            'try_begin', 'eq :l2 1', 'class_is_listening_order :l0 :l1', *R.sel_mask(':l0', ':l3'), 'team_set_order_listener :l0 -1',
            *R.per_div(':l4', ':l5', '!eq :l4 :l1', 'store_and :l6 :l3 :l5', 'gt :l6 0', 'team_set_order_listener :l0 :l4 1'),
            ELSE, *iff('!eq :l2 1', 'team_set_order_listener :l0 -1'), 'team_set_order_listener :l0 :l1 1', 'end_try']


def arm_of():
    """:l23 = 병사 :l1의 무장(ICONS 번호). 영웅이면 6. 처음 셀 때 말을 탔고 활·쇠뇌·총이 있으면 5, 말만이면 4, 활이면 2, 쇠뇌·총이면 3, 장병기면 1, 아니면 0."""
    return ['assign :l30 0', 'assign :l31 0', 'assign :l32 0', 'agent_get_horse :l33 :l1',
            'try_for_range :l34 0 4', 'agent_get_item_slot :l35 :l1 :l34', 'ge :l35 0', 'item_get_type :l36 :l35',
            'try_begin', f'eq :l36 {T_BOW}', 'assign :l30 1',
            ELSE, *[f'or:eq :l36 {t}' for t in (T_XBOW, T_PISTOL)], f'eq :l36 {T_MUSKET}', 'assign :l31 1',
            ELSE, f'eq :l36 {T_POLE}', 'assign :l32 1', 'end_try', 'end_try', 'store_add :l37 :l30 :l31',
            'try_begin', 'troop_is_hero :l14', 'assign :l23 6',
            ELSE, 'ge :l33 0', 'assign :l23 4', *iff('gt :l37 0', 'assign :l23 5'),
            ELSE, 'eq :l30 1', 'assign :l23 2', ELSE, 'eq :l31 1', 'assign :l23 3', ELSE, 'assign :l23 :l32', 'end_try']


def count(R):
    """세기: 인자 1 = 팀. 매 프레임 부르고, CNT_MS가 지났거나 rtc_mkf가 -1(바로 다시)이면 병사를 한 번 돌아 센다.
    rtc_mkf = 이번 프레임에 셌으면 0, 아니면 1(표식·대기열·카드가 글을 다시 쓸지 여기서 안다). -1이었으면 카드도 바로 다시 쓰게 한다.
    rtc_fn·fx·fy·fz = 대형별 인원과 평균 위치(cm). 도주 중인 병사(PoP 도주 슬롯 포함)는 넣지 않고 따로 센다. 대역은 인원에 넣되 병종에는 넣지 않는다.
    병과 번호가 9 이상이면(엔진의 '주변 병사' 임시 병과) 어느 대형에도 세지 않고, 원래 대형(슬롯 46)의 '임시'로만 센다."""
    clear = [f'assign rtc_{p}{k} 0' for k in range(9) for p in ('fx', 'fy', 'fz', 'fn')]
    clear += ['try_for_range :l4 0 9', *base(':l5', ':l4', HD, HW), *[x for h in (H_ROUT, H_DEC, H_TMP, H_OVER) for x in (f'store_add :l6 :l5 {h}', 'agent_set_slot :l9 :l6 0')],
              'agent_get_slot :l7 :l9 :l5', *base(':l6', ':l4', LS + 1, 2 * TMAX), 'try_for_range :l8 0 :l7', 'agent_set_slot :l9 :l6 0', 'val_add :l6 2', 'end_try', 'end_try',
              f'try_for_range :l4 {CLS} {CLS + NICON * 9}', 'agent_set_slot :l9 :l4 0', 'end_try']
    chain = [x for k in range(9) for x in ([ELSE] if k else []) + [f'eq :l3 {k}', f'val_add rtc_fx{k} :l4', f'val_add rtc_fy{k} :l5', f'val_add rtc_fz{k} :l6', f'val_add rtc_fn{k} 1']]
    # :l14 병종, :l15 이 대형의 목록 첫 슬롯, :l16 병사가 기억하는 자리+1, :l17 찾은 슬롯(-1 없음), :l18 목록 길이, :l13 이 대형의 머리
    kind = ['agent_get_troop_id :l14 :l1', *base(':l15', ':l3', LS, 2 * TMAX), 'assign :l17 -1', 'agent_get_slot :l18 :l9 :l13', f'agent_get_slot :l16 :l1 {SLOT_TI}',
            *iff('gt :l16 0', '!gt :l16 :l18', 'store_mul :l19 :l16 2', 'val_add :l19 :l15', 'val_sub :l19 2', 'agent_get_slot :l20 :l9 :l19', 'eq :l20 :l14', 'assign :l17 :l19'),
            *iff('eq :l17 -1',
                 'try_for_range :l21 0 :l18', 'eq :l17 -1', 'store_mul :l19 :l21 2', 'val_add :l19 :l15', 'agent_get_slot :l20 :l9 :l19', 'eq :l20 :l14', 'assign :l17 :l19',
                 'store_add :l22 :l21 1', f'agent_set_slot :l1 {SLOT_TI} :l22', 'end_try',
                 *iff('eq :l17 -1', f'!ge :l18 {TMAX}', 'store_mul :l17 :l18 2', 'val_add :l17 :l15', 'agent_set_slot :l9 :l17 :l14', 'store_add :l19 :l17 1', 'agent_set_slot :l9 :l19 0',
                      'val_add :l18 1', 'agent_set_slot :l9 :l13 :l18', f'agent_set_slot :l1 {SLOT_TI} :l18')),
            'try_begin', 'ge :l17 0', 'val_add :l17 1', *add1(':l17'), ELSE, f'store_add :l17 :l13 {H_OVER}', *add1(':l17'), 'end_try',
            f'agent_get_slot :l23 :l1 {SLOT_CLS}', *iff('eq :l23 0', *arm_of(), 'val_add :l23 1', f'agent_set_slot :l1 {SLOT_CLS} :l23'),
            *base(':l24', ':l3', CLS - 1, NICON), 'val_add :l24 :l23', *add1(':l24')]
    each = ['agent_is_alive :l1', 'agent_is_human :l1', '!eq :l1 rtc_ag', 'agent_get_team :l2 :l1', 'eq :l2 :l0', 'agent_get_division :l3 :l1', 'assign :l12 -1',
            'try_begin', '!is_between :l3 0 9', f'agent_get_slot :l3 :l1 {R.SLOT_DIV}', 'val_clamp :l3 0 9', f'assign :l12 {H_TMP}',
            ELSE, 'agent_is_routed :l1', f'assign :l12 {H_ROUT}', ELSE, f'!agent_slot_eq :l1 {R.SLOT_ROUT} 0', f'assign :l12 {H_ROUT}', 'end_try',
            *base(':l13', ':l3', HD, HW),
            'try_begin', 'ge :l12 0', 'val_add :l12 :l13', *add1(':l12'),
            ELSE, f'agent_get_position {R.P_PK} :l1', f'position_get_x :l4 {R.P_PK}', f'position_get_y :l5 {R.P_PK}', f'position_get_z :l6 {R.P_PK}',
            'try_begin', *chain, 'end_try',
            'try_begin', 'eq :l1 rtc_dec', f'store_add :l12 :l13 {H_DEC}', *add1(':l12'), ELSE, *kind, 'end_try', 'end_try']
    mean = [x for k in range(9) for x in (*iff(f'gt rtc_fn{k} 0', *[f'val_div rtc_f{c}{k} rtc_fn{k}' for c in 'xyz']), f'agent_set_slot :l9 {HD + HW * k + H_MEN} rtc_fn{k}')]
    return ['store_script_param_1 :l0', 'get_player_agent_no :l9', 'store_application_time :l10',
            *iff('ge :l9 0', *get(':l11', S_CNT), 'store_sub :l11 :l10 :l11', *iff('eq rtc_mkf -1', f'assign :l11 {CNT_MS}', *put(S_CARD, 0)), 'assign rtc_mkf 1',
                 f'ge :l11 {CNT_MS}', 'assign rtc_mkf 0', *put(S_CNT, ':l10'), *clear,
                 'set_fixed_point_multiplier 100', 'try_for_agents :l1', *each, 'end_try', *mean)]


def ov(R, j, t=':l20'):
    """t = 카드 :l30의 j번째 오버레이."""
    return [f'store_mul {t} :l30 {CARD_OV}', f'val_add {t} {first(R) + j}', f'val_add {t} rtc_aw0']


def tip_ov(R, j, t=':l20'):
    """t = 병종 목록의 j번째 오버레이(T_*). j는 상수나 지역 변수."""
    return [f'store_add {t} rtc_aw0 {first(R) + CARD_OV * 9}', f'val_add {t} {j}']


def load(R, mesh):
    """자유 카메라 화면 불러오기의 끝: 카드 9장과 병종 목록(닫은 채)을 만든다(카드를 켠 전투에만). 고정 소수 1000. 바로 뒤에 나누기 버튼과 창(rtc_split.load)이 이어진다(번호는 rtc_aw0에서 센다)."""
    white = mesh['mesh_white_plane']
    at = lambda dx, dy: [f'store_add :l23 :l24 {dy}', f'position_set_x 1 {CARD_X + dx}', 'position_set_y 1 :l23', 'overlay_set_position :l26 1']  # noqa: E731
    size = lambda w, h: [f'position_set_x 1 {w}', f'position_set_y 1 {h}', 'overlay_set_size :l26 1']  # noqa: E731
    plate = lambda w, h, c, a: [f'create_mesh_overlay :l26 {white}', f'overlay_set_color :l26 {c}', f'overlay_set_alpha :l26 {a}', *size(w * 50, h * 50)]  # noqa: E731
    text = lambda sz, fl=R.TF_LEFT, c=R.HINT_INK: [f'create_text_overlay :l26 {R.Q["c_none"]} {fl | R.TF_OUTLINE}', *size(sz, sz), f'overlay_set_color :l26 {c}']  # noqa: E731
    icon = [x for m in ICONS for x in (f'create_mesh_overlay :l26 {mesh["mesh_ic_" + m]}', f'overlay_set_color :l26 {R.HINT_INK}', *size(ICON_AT[2] * 10, ICON_AT[2] * 10),
                                       *at(ICON_AT[0], ICON_AT[1]), 'overlay_set_display :l26 0')]
    return iff(*on(':l29'), 'try_for_range :l28 0 9', *base(':l24', ':l28', CARD_Y, -CARD_DY),
               *plate(EDGE, CARD_H, R.SEL_INK, EDGE_A), *at(-EDGE, 0), 'overlay_set_display :l26 0',
               *plate(CARD_W, CARD_H, *CARD_INK), *at(0, 0), *plate(KB_W, CARD_H, *CARD_INK), *at(KB_X - CARD_X, 0), 'overlay_set_display :l26 0', *icon,
               *[x for i, (dx, dy) in enumerate(L_POS) for x in (*text(L_SIZE[i], TF_RIGHT if i in L_RIGHT else R.TF_LEFT, FIRE_INK if i == 4 else R.HINT_INK),
                 *at(dx + (round(R_PAD * L_SIZE[i] / 1000) if i in L_RIGHT else 0), dy), 'overlay_set_display :l26 0')],
               *text(SZ_K), *at(*KT_AT), 'overlay_set_display :l26 0', 'end_try',
               *plate(TIP_W, TIP_DY, *TIP_INK), 'overlay_set_display :l26 0', *text(SZ_N, c=FIRE_INK), 'overlay_set_display :l26 0', *text(SZ), 'overlay_set_display :l26 0',
               f'try_for_range :l28 0 {ROWS}', *plate(TIP_W - 4, TIP_DY - 1, CARD_INK[0], 0xFF), 'overlay_set_display :l26 0', *text(R.MK_SIZE), 'overlay_set_display :l26 0',
               *text(INFO_SZ, TF_RIGHT), 'overlay_set_display :l26 0', 'end_try',
               'get_player_agent_no :l9', *iff('ge :l9 0', *put(S_TIP, 0), *put(S_LVIS, 0), *put(S_LTOP, 0)))


BTN_OV = 3                                # 대형 버튼 하나의 오버레이 수: 테두리(켜졌을 때), 바탕, 글. 마지막 버튼 뒤에 간격의 바탕판과 글
HOVER_INK = 0x141414                      # 마우스를 올린 버튼의 바탕색(화면에서는 이 값보다 훨씬 밝게 보인다: 0x585858은 흰 글이 묻혔다, 2026-12-14 게임 확인)


def form_draw(R):
    """대형 버튼의 모양: 인자 1 = 팀, 2 = 마우스 구역. 매 프레임 부른다.
    1열~5열은 고른 대형이 모두 그 줄 수일 때만 켠다. 밀집·산개는 누를 때마다 한 단계씩 바뀌는 버튼이라 누르고 있는 동안만 켜고, 지금 간격은 가운데에 표시한다.
    고른 대형이 없으면 글을 흐리게 한다. 병종을 골랐으면 그 병종들의 줄 수와 간격을 본다. 마우스를 올리면 바탕이 밝아진다."""
    n, at = len(R.FORM_BTNS), lambda j: ['store_mul :l20 :l7 ' + str(BTN_OV), f'val_add :l20 {j}', 'val_add :l20 rtc_bt0']  # noqa: E731
    look = [x for k in range(9) for x in iff(f'class_is_listening_order :l0 {k}', 'or:eq :l10 0', f'gt rtc_fn{k} 0',      # 빈 대형은 견주지 않는다(인원을 세는 전투에서만)
            'try_begin', 'eq :l5 0', f'assign :l3 rtc_rw{k}', f'assign :l4 rtc_sl{k}', ELSE, *iff(f'!eq :l3 rtc_rw{k}', 'assign :l3 -1'), *iff(f'!eq :l4 rtc_sl{k}', 'assign :l6 1'), 'end_try', 'assign :l5 1')]
    KD = R.KD
    kinds = iff('eq :l5 0', *KD.flag(KD.FL_KS), *R.SP.ME, *KD.each_g(':l11', ':l12', *KD.rd(':l13', ':l12', KD.K_SEL), 'eq :l13 1', *KD.rd(':l14', ':l12', KD.K_RW), *KD.rd(':l15', ':l12', KD.K_SL),
                'try_begin', 'eq :l5 0', 'assign :l3 :l14', 'assign :l4 :l15', ELSE, *iff('!eq :l3 :l14', 'assign :l3 -1'), *iff('!eq :l4 :l15', 'assign :l6 1'), 'end_try', 'assign :l5 1'))
    return ['store_script_param_1 :l0', 'store_script_param_2 :l1', 'assign :l3 0', 'assign :l4 0', 'assign :l5 0', 'assign :l6 0',
            f'store_and :l10 rtc_fl {FL_CARD}', *iff('eq rtc_mark 1', 'assign :l10 1'), *look, *kinds, f'store_sub :l2 :l1 {R.OD.Z_ITEM}',
            'get_player_agent_no :l9', 'assign :l16 0',
            *iff('eq :l6 0', 'eq :l5 1', 'try_begin', f'eq :l4 {R.SL_LO}', 'assign :l16 7', ELSE, f'eq :l4 {R.SL_HI}', 'assign :l16 8', 'end_try'),
            *put(R.OD.S_LIMIT, ':l16'),
            f'try_for_range :l7 0 {n}', 'assign :l8 0',
            'try_begin', '!ge :l7 5', *iff('store_add :l9 :l7 1', 'eq :l9 :l3', 'assign :l8 1'), ELSE, 'eq :l5 1', 'eq :l2 :l7', f'key_is_down {R.K_LMB}', 'assign :l8 1', 'end_try',
            *at(0), 'overlay_set_display :l20 :l8',
            f'assign :l9 {CARD_INK[0]}', *iff('eq :l2 :l7', f'assign :l9 {HOVER_INK}'), *at(1), 'overlay_set_color :l20 :l9',
            f'assign :l9 {R.HINT_INK}', *iff('eq :l5 0', f'assign :l9 {DIM}'), *iff('ge :l7 5', 'store_add :l19 :l7 2', 'eq :l19 :l16', f'assign :l9 {DIM}'), *at(2), 'overlay_set_color :l20 :l9', 'end_try',
            'assign :l8 1', f'store_add :l20 rtc_bt0 {n * BTN_OV}', 'overlay_set_display :l20 :l8',
            'val_add :l20 1', 'overlay_set_display :l20 :l8', 'assign reg1 :l4',
            'try_begin', 'eq :l6 1', f'str_store_string 1 {R.Q["g_mix"]}', 'overlay_set_text :l20 1', ELSE, 'gt :l4 0', f'str_store_string 1 {R.Q["g_pos"]}', 'overlay_set_text :l20 1',
            ELSE, '!ge :l4 0', f'str_store_string 1 {R.Q["g_neg"]}', 'overlay_set_text :l20 1', ELSE, f'str_store_string 1 {R.Q["ord_gap"]}', 'overlay_set_text :l20 1', 'end_try']


def cards(R):
    """카드와 병종 목록: 인자 1 = 팀, 2 = 마우스 구역(rtc_ui_zone: KD.Z_K + k = 카드 k의 <<, KD.Z_R + i = 목록의 줄 i). 매 프레임 부른다.
    글은 rtc_count가 센 프레임에, CARD_MS마다 다시 쓴다. 목록은 누른 뒤에도(S_DIRTY) 바로 다시 쓰고, 부대에 사람이 없어지면 닫는다.
    선택은 청록색 띠와 바탕, 목록을 연 표시는 황동색, 개별 명령은 병종 수 옆 별로 구분한다."""
    KD = R.KD
    hide_tip = [f'try_for_range :l21 0 {TIP_OV}', *tip_ov(R, ':l21'), 'overlay_set_display :l20 0', 'end_try']
    show = lambda j, v: [*ov(R, j), f'overlay_set_display :l20 {v}']  # noqa: E731
    line = lambda i: O_LINE + i  # noqa: E731
    q = lambda k: R.Q[k]  # noqa: E731
    vm = [x for k in range(9) for x in ([ELSE] if k else []) + [f'eq :l30 {k}', f'assign :l31 rtc_vm{k}']]
    order = ['try_begin', 'eq rtc_dep 2', f'str_store_string 3 {q("c_dep")}', ELSE, 'store_and :l34 rtc_bh :l33', 'gt :l34 0', f'str_store_string 3 {q("o_line")}',
             *[x for o, t in ORDERS for x in (ELSE, f'eq :l35 {o}', f'str_store_string 3 {q(t)}')], ELSE, f'str_store_string 3 {q("o_none")}', 'end_try']
    full = [# 인원
            'assign reg2 :l32', f'str_store_string 2 {q("c_men")}', *ov(R, line(1)), 'overlay_set_text :l20 2', 'overlay_set_display :l20 1',
            # 병종 수(지금 인원이 있는 것만). 대역만 있으면 그 하나로 센다
            *base(':l36', ':l30', HD, HW), 'agent_get_slot :l37 :l9 :l36', *base(':l38', ':l30', LS + 1, 2 * TMAX), 'assign reg3 0',
            'try_for_range :l39 0 :l37', 'agent_get_slot :l40 :l9 :l38', 'val_add :l38 2', 'gt :l40 0', 'val_add reg3 1', 'end_try', 'val_max reg3 1',
            'store_and :l34 :l50 :l33', 'try_begin', 'gt :l34 0', f'str_store_string 2 {q("k_active")}', ELSE, f'str_store_string 2 {q("c_kind")}', 'end_try',
            *ov(R, line(2)), 'overlay_set_text :l20 2', 'overlay_set_display :l20 1',
            f'assign :l21 {R.HINT_INK}', *iff('store_and :l34 :l50 :l33', 'gt :l34 0', f'assign :l21 {FIRE_INK}'), 'overlay_set_color :l20 :l21',
            # 사격 상태: 보통이면 숨긴다
            *ov(R, line(4)), 'overlay_set_display :l20 1',
            'try_begin', 'eq :l31 1', f'str_store_string 2 {q("c_fm")}', 'overlay_set_text :l20 2', ELSE, 'eq :l31 2', f'str_store_string 2 {q("c_fa")}', 'overlay_set_text :l20 2',
            ELSE, 'eq :l41 2', f'str_store_string 2 {q("ord_direct")}', 'overlay_set_text :l20 2', ELSE, 'eq :l41 1', f'str_store_string 2 {q("c_fh")}', 'overlay_set_text :l20 2', ELSE, 'overlay_set_display :l20 0', 'end_try',
            # 이동 명령과 기다리는 명령 수(대기열의 첫 항목은 지금 하는 명령)
            'team_get_movement_order :l35 :l0 :l30', *order, *base(':l42', ':l30', R.QB, R.QW), 'agent_get_slot reg4 :l9 :l42', 'val_sub reg4 1',
            'try_begin', 'gt reg4 0', f'str_store_string 2 {q("c_wait")}', ELSE, 'str_store_string_reg 2 3', 'end_try',
            *ov(R, line(3)), 'overlay_set_text :l20 2', 'overlay_set_display :l20 1',
            # 가장 많은 무장의 그림
            'assign :l43 -1', 'assign :l44 0', *base(':l45', ':l30', CLS, NICON),
            f'try_for_range :l39 0 {NICON}', 'agent_get_slot :l40 :l9 :l45', 'val_add :l45 1', 'gt :l40 :l44', 'assign :l44 :l40', 'assign :l43 :l39', 'end_try']
    card = ['assign :l31 0', 'try_begin', *vm, 'end_try', *base(':l36', ':l30', HD + H_MEN, HW), 'agent_get_slot :l32 :l9 :l36',
            'assign :l21 0', 'store_and :l34 :l51 :l33',
            *iff('or:gt :l34 0', 'class_is_listening_order :l0 :l30', 'or:gt :l32 0', '!eq :l57 9', 'assign :l21 1'),
            *ov(R, 0), 'overlay_set_display :l20 :l21', *ov(R, 1), f'assign :l22 {CARD_INK[0]}',
            *iff('eq :l21 1', f'assign :l22 {ROW_SEL}'), 'overlay_set_color :l20 :l22',
            f'assign :l22 {R.HINT_INK}', *iff('eq :l32 0', '!eq :l21 1', f'assign :l22 {DIM}'), *ov(R, line(3)), 'overlay_set_color :l20 :l22',      # 빈 카드를 직접 고르면 흰 글로 보인다
            # 번호와 이름: 긴 이름은 이름 칸에 맞게 줄인다(번호와 빈칸 17). 글 너비를 재는 연산이 없어 글자 수로 어림하고, 첫 글자가 '가'보다 앞이면 영문 너비로 센다
            'str_store_class_name 1 :l30', 'store_add reg1 :l30 1', f'str_store_string 2 {q("c_name")}', 'str_length :l46 1',
            f'str_store_string 4 {q("c_ga")}', 'str_compare :l47 1 4', 'try_begin', '!ge :l47 0', f'val_mul :l46 {NAME_EN + 1}', ELSE, f'val_mul :l46 {NAME_KO + 1}', 'end_try',
            'team_get_hold_fire_order :l41 :l0 :l30', *iff(*get(':l49', R.OD.S_FIRE), 'store_and :l49 :l49 :l33', 'gt :l49 0', 'assign :l41 2'), *iff('eq rtc_dep 2', 'assign :l41 0'),  # 배치 공통 사격 중지는 상단에 한 번만
            f'assign :l48 {NAME_W * 1000}',
            *iff('gt :l32 0', 'or:gt :l31 0', 'gt :l41 0', f'assign :l48 {NAME_FIRE_W * 1000}'),
            'val_add :l46 17', 'store_div :l47 :l48 :l46', f'val_clamp :l47 300 {SZ + 1}',
            *ov(R, line(0)), 'position_set_x 1 :l47', f'position_set_y 1 {SZ}', 'overlay_set_size :l20 1', 'overlay_set_text :l20 2', 'overlay_set_color :l20 :l22', 'overlay_set_display :l20 1',
            'assign :l43 -1',
            'try_begin', 'gt :l32 0', *full, ELSE, *ov(R, line(3)), f'str_store_string 2 {q("c_none")}', *iff(*get(':l34', R.SP.S_RSV), 'store_and :l34 :l34 :l33', 'gt :l34 0', f'str_store_string 2 {q("c_rsv")}'), 'overlay_set_text :l20 2', 'overlay_set_display :l20 1', *show(line(1), 0), *show(line(2), 0), *show(line(4), 0), 'end_try',
            f'try_for_range :l39 0 {NICON}', *icon_ov(R), 'assign :l21 0', *iff('eq :l39 :l43', 'assign :l21 1'), 'overlay_set_display :l20 :l21', 'end_try',
            # 빈 부대에는 탭이 없다. 오른쪽 카드의 직접 선택은 유지한다.
            'assign :l58 0', *iff('gt :l32 0', 'assign :l58 1'), *show(O_KB, ':l58'), *show(O_KT, ':l58'),
            *iff('gt :l58 0', f'assign :l21 {R.HINT_INK}', f'str_store_string 2 {q("k_open")}',
                 *iff(*get(':l34', S_TIP), 'val_sub :l34 1', 'eq :l34 :l30', f'str_store_string 2 {q("k_close")}', f'assign :l21 {FIRE_INK}'),
                 'overlay_set_text :l20 2', 'overlay_set_color :l20 :l21')]
    masks = ['assign :l57 0', *[x for k in range(9) for x in iff(f'class_is_listening_order :l0 {k}', 'val_add :l57 1')],
             'assign :l50 0', 'assign :l51 0', *KD.each_g(':l52', ':l53', *R.SP.bit(':l55', ':l97', ':l56'), *iff(*KD.rd(':l54', ':l53', KD.K_ORD), 'gt :l54 0', 'val_or :l50 :l55'),
                                                          *iff(*KD.rd(':l54', ':l53', KD.K_SEL), 'eq :l54 1', 'val_or :l51 :l55'))]
    over_kb = [f'store_sub :l2 :l1 {KD.Z_K}', 'try_for_range :l30 0 9', f'assign :l21 {CARD_INK[0]}', *iff('eq :l2 :l30', f'assign :l21 {HOVER_INK}'), *iff(*get(':l34', S_TIP), 'val_sub :l34 1', 'eq :l34 :l30', f'assign :l21 {0x120B01}'), *ov(R, O_KB), 'overlay_set_color :l20 :l21', 'end_try']
    # 목록: 닫혔으면 숨기고, 열려 있으면 다시 쓸 때인지 보고 줄의 바탕(고른 줄 초록, 마우스를 올린 줄 밝게)을 둔다
    lists = [*get(':l4', S_TIP), *iff('gt :l4 0', 'store_sub :l3 :l4 1', *base(':l6', ':l3', HD + H_MEN, HW), 'agent_get_slot :l6 :l9 :l6', 'eq :l6 0', 'assign :l4 0', *put(S_TIP, 0)), *get(':l7', S_LVIS),
             'try_begin', 'eq :l4 0', *iff('eq :l7 1', *hide_tip, *put(S_LVIS, 0)),
             ELSE, *iff(*get(':l8', S_DIRTY), 'or:eq :l8 1', 'or:eq :l5 1', 'eq :l7 0', *put(S_DIRTY, 0), *put(S_LVIS, 1), 'val_sub :l4 1', 'call_script rtc_tip :l4'),
             f'store_sub :l2 :l1 {KD.Z_R}', *get(':l7', S_LN),
             'try_for_range :l3 0 :l7', f'store_add :l8 :l3 {S_LS}', 'agent_get_slot :l8 :l9 :l8', f'assign :l21 {ROW_SEL}', 'assign :l6 :l8', *iff('eq :l2 :l3', 'eq :l8 0', 'assign :l6 1', f'assign :l21 {HOVER_INK}'),
             'store_mul :l22 :l3 3', f'val_add :l22 {T_ROW}', *tip_ov(R, ':l22'), 'overlay_set_color :l20 :l21', 'overlay_set_display :l20 :l6', 'end_try', 'end_try']
    return ['store_script_param_1 :l0', 'store_script_param_2 :l1', 'get_player_agent_no :l9', 'store_application_time :l10',
            *iff('ge :l9 0',
                 'assign :l5 0',
                 *get(':l6', S_CARD), 'store_sub :l6 :l10 :l6', 'assign :l8 0',
                 *iff('eq rtc_mkf 0', f'ge :l6 {CARD_MS}', 'assign :l8 1'),
                 *iff('or:eq :l8 1', f'agent_slot_eq :l9 {S_DIRTY} 1', *put(S_DIRTY, 0), *put(S_CARD, ':l10'), 'assign :l5 1',
                      'set_fixed_point_multiplier 1000', *masks, *R.per_div(':l30', ':l33', *card)),
                 *over_kb, *lists)]


def icon_ov(R):
    """:l20 = 카드 :l30의 그림 :l39."""
    return [*ov(R, O_IC), 'val_add :l20 :l39']


def tip(R):
    """병종 목록을 다시 쓴다: 인자 1 = 대형. 처음 본 차례대로(인원이 바뀌어도 줄이 섞이지 않게) 사람이 있는 병종을 ROWS줄까지. 줄마다 이름과 '인원, 따로 받은 명령과 대기 수'.
    고른 병종은 청록 바탕과 V 표시. 맨 아래 줄은 넘긴 자리(ROWS보다 많을 때)와 도주·대역·임시(있을 때만)."""
    KD, q = R.KD, lambda k: R.Q[k]
    extra = [x for h, t in ((H_ROUT, 't_rout'), (H_DEC, 't_dec'), (H_TMP, 't_tmp')) for x in iff(
        f'store_add :l52 :l36 {h}', 'agent_get_slot reg8 :l9 :l52', 'gt reg8 0', f'str_store_string 6 {q(t)}', 'assign :l53 1')]
    scan = lambda *body: ['assign :l45 0', 'try_for_range :l39 0 :l37', 'store_mul :l41 :l39 2', 'val_add :l41 :l38', 'store_add :l43 :l41 1', 'agent_get_slot :l42 :l9 :l43', 'gt :l42 0', *body, 'end_try']  # noqa: E731
    pos = lambda x, y: [f'position_set_x 1 {x}', f'position_set_y 1 {y}', 'overlay_set_position :l20 1', 'overlay_set_display :l20 1']  # noqa: E731
    row = ['store_sub :l46 :l45 :l48', 'val_add :l45 1', f'is_between :l46 0 {ROWS}', 'agent_get_slot :l40 :l9 :l41',
           f'store_add :l43 :l46 {S_LR}', 'agent_set_slot :l9 :l43 :l40',
           'assign :l60 0', 'assign :l61 0', 'assign reg4 0', 'call_script rtc_kd_find :l30 :l40 0',
           *iff('ge reg0 0', *base(':l62', 'reg0', KD.KB, KD.KW), *KD.rd(':l60', ':l62', KD.K_SEL), *KD.rd(':l61', ':l62', KD.K_ORD), 'store_add :l63 reg0 9', *R.q_base(':l64', ':l63'), 'agent_get_slot reg4 :l9 :l64', 'val_sub reg4 1'),
           f'store_add :l43 :l46 {S_LS}', 'agent_set_slot :l9 :l43 :l60', f'assign :l65 {R.HINT_INK}',
           'store_sub :l66 :l67 2', 'val_sub :l66 :l46', f'val_mul :l66 {TIP_DY}', 'val_add :l66 :l68', 'store_mul :l69 :l46 3', f'val_add :l69 {T_ROW}',      # 이 줄의 y, 첫 오버레이
           *tip_ov(R, ':l69'), *pos(TIP_X + 2, ':l66'), 'overlay_set_display :l20 :l60',
           'val_add :l69 1', 'val_add :l66 3', *tip_ov(R, ':l69'), 'str_store_troop_name 5 :l40', *iff('eq :l60 1', f'str_store_string 5 {q("k_checked")}'), *R.SP.fit(5, ':l20', ROW_NAME_W, 1, R.MK_SIZE, (':l70', ':l71')), 'overlay_set_text :l20 5', 'overlay_set_color :l20 :l65', *pos(TIP_X + 10, ':l66'),
           'val_add :l69 1', *tip_ov(R, ':l69'), 'assign reg5 :l42',
           'try_begin', 'gt :l61 0', f'str_store_string 6 {q("o_line")}', *iff('eq rtc_dep 2', f'str_store_string 6 {q("k_dep")}'), *iff(f'eq :l61 {KD.O_CHARGE}', f'str_store_string 6 {q("o_charge")}'),
           *iff('gt reg4 0', f'str_store_string 6 {q("k_wait")}'), f'str_store_string 2 {q("k_meno")}', ELSE, f'str_store_string 2 {q("k_men")}', 'end_try',
           'overlay_set_text :l20 2', 'overlay_set_color :l20 :l65', *pos(TIP_X + TIP_W - 8 + round(R_PAD * INFO_SZ / 1000), ':l66')]
    return ['store_script_param_1 :l30', 'get_player_agent_no :l9', 'set_fixed_point_multiplier 1000', f'str_store_string 4 {q("c_ga")}',
            *base(':l36', ':l30', HD, HW), 'agent_get_slot :l37 :l9 :l36', f'store_add :l38 :l36 {H_MEN}', 'agent_get_slot reg2 :l9 :l38', *base(':l38', ':l30', LS, 2 * TMAX),
            # 병종 수 :l47, 첫 줄 :l48, 보이는 줄 :l49
            *scan('val_add :l45 1'), 'assign :l47 :l45', *get(':l48', S_LTOP), *iff('ge :l48 :l47', 'assign :l48 0'), f'store_sub :l49 :l47 {ROWS}', 'val_min :l48 :l49', 'val_max :l48 0', *put(S_LTOP, ':l48'),
            'assign :l49 :l47', f'val_min :l49 {ROWS}', *put(S_LN, ':l49'),
            # 맨 아래 줄
            'assign :l53 0', 'str_clear 6', *extra, f'store_add :l52 :l36 {H_OVER}', 'agent_get_slot reg8 :l9 :l52',
            *iff('gt reg8 0', f'str_store_string 6 {q("k_over")}', 'assign :l53 1'), 'str_store_string_reg 7 6', 'str_clear 6',
            *iff(f'gt :l47 {ROWS}', 'store_add reg6 :l48 1', f'store_add reg7 :l48 {ROWS}', 'assign reg9 :l47',
                 'try_begin', 'eq reg7 reg9', f'str_store_string 6 {q("k_first")}', ELSE, f'str_store_string 6 {q("k_more")}', 'end_try', 'assign :l53 1'), f'str_store_string 3 {q("k_foot")}',
            # 바탕판: 줄 수 :l67, 높이 :l54, 아래 끝 :l55, 첫 줄(맨 아래)의 y :l68
            'store_add :l67 :l49 1', 'val_add :l67 :l53', f'store_mul :l54 :l67 {TIP_DY}', f'val_add :l54 {TIP_PAD}', *put(S_TIPH, ':l54'),
            *base(':l55', ':l30', CARD_Y + CARD_H, -CARD_DY), 'val_sub :l55 :l54', f'val_max :l55 {TIP_YMIN}', *iff(f'!agent_slot_eq :l9 {R.OD.S_GROUP} 0', f'val_max :l55 {R.OD.TIP_FLOOR}'), *put(S_TIPY, ':l55'), f'store_add :l68 :l55 {TIP_PAD // 2}',
            *tip_ov(R, 0), f'position_set_x 1 {TIP_W * 50}', 'store_mul :l56 :l54 50', 'position_set_y 1 :l56', 'overlay_set_size :l20 1', *pos(TIP_X, ':l55'),
            # 제목
            'str_store_class_name 1 :l30', 'store_add reg1 :l30 1', 'assign reg3 :l47', f'str_store_string 2 {q("k_head")}',
            'store_sub :l66 :l67 1', f'val_mul :l66 {TIP_DY}', 'val_add :l66 :l68', 'val_add :l66 2', *tip_ov(R, T_HEAD), *R.SP.fit(1, ':l20', TIP_W - 20, 140, SZ_N, (':l70', ':l71')), 'overlay_set_text :l20 2', *pos(TIP_X + 10, ':l66'),
            *tip_ov(R, T_FOOT), 'overlay_set_display :l20 0', *iff('eq :l53 1', *R.SP.fit(3, ':l20', TIP_W - 20, 0, SZ, (':l70', ':l71')), 'overlay_set_text :l20 3', 'store_add :l66 :l68 4', *pos(TIP_X + 10, ':l66')),
            *scan(*row),
            f'try_for_range :l39 :l49 {ROWS}', f'store_add :l43 :l39 {S_LR}', 'agent_set_slot :l9 :l43 0', f'store_add :l43 :l39 {S_LS}', 'agent_set_slot :l9 :l43 0', 'store_mul :l69 :l39 3', f'val_add :l69 {T_ROW}',
            'try_for_range :l43 0 3', 'store_add :l21 :l69 :l43', *tip_ov(R, ':l21'), 'overlay_set_display :l20 0', 'end_try', 'end_try']


def card_click(R):
    """카드 왼쪽 클릭: 인자 1 = 팀, 2 = 대형, 3 = Ctrl(1). 고르고, 같은 카드를 DBL_MS 안에 다시 누르면(Ctrl 없이) 카메라를 그 대형이 화면 가운데에 오는 자리로 옮긴다.
    높이(대형이 선 자리부터)와 방향은 그대로다. 빈 대형이면 움직이지 않는다."""
    P0, P1 = R.P_R0, R.P_R1
    pos = [x for k in range(9) for x in ([ELSE] if k else []) + [f'eq :l1 {k}', f'assign :l10 rtc_fn{k}', f'assign :l11 rtc_fx{k}', f'assign :l12 rtc_fy{k}', f'assign :l13 rtc_fz{k}']]
    d = [x for i, c in enumerate('xyz') for x in (f'position_get_{c} :l{14 + i} {P1}', f'position_get_{c} :l17 {P0}', f'val_sub :l{14 + i} :l17')]
    go = ['assign :l10 0', 'try_begin', *pos, 'end_try', 'gt :l10 0',
          *R.want_from_vars(), f'position_set_z_to_ground_level {R.P_WANT}', f'position_get_z :l18 {R.P_WANT}', 'store_sub :l19 rtc_pz :l18', 'val_max :l19 0',      # 지금 높이
          f'copy_position {P0} {R.P_CAM}', f'copy_position {P1} {R.P_CAM}', f'position_move_y {P1} 10000', *d, f'val_min :l16 {-PITCH_MIN}',      # 카메라 앞 100 m(cm)
          *[x for a, b, v in ((14, 11, 'px'), (15, 12, 'py')) for x in (f'val_mul :l{a} :l19', f'val_div :l{a} :l16', f'store_add rtc_{v} :l{b} :l{a}')],
          'store_add rtc_pz :l13 :l19', *R.want_from_vars(), 'call_script rtc_cam_apply']
    return ['store_script_param_1 :l0', 'store_script_param_2 :l1', 'store_script_param :l2 3', 'call_script rtc_sel :l0 :l1 :l2',
            'get_player_agent_no :l9', 'store_application_time :l3', 'store_add :l4 :l1 1',
            *iff('ge :l9 0', *get(':l5', S_CLK), *get(':l6', S_CLKT), 'store_sub :l6 :l3 :l6', *put(S_CLKT, ':l3'),
                 'try_begin', 'eq :l2 1', *put(S_CLK, 0),
                 ELSE, 'eq :l5 :l4', f'!gt :l6 {DBL_MS}', *put(S_CLK, 0), *iff(*go),
                 ELSE, *put(S_CLK, ':l4'), 'end_try')]


def over(rect, xl=':l3', xr=':l4', y0=':l1', y1=':l5'):
    """[xl, xr] x [y0, y1]이 rect와 겹치면 통과."""
    a, b, c, d = rect
    return [f'ge {xr} {a}', f'!ge {xl} {c}', f'ge {y1} {b}', f'!ge {y0} {d}']


def zone_hit(R):
    """화면에 뜬 글·점(인자 1 x, 2 y, 3 = 너비의 반)이 화면 요소(배치 중 전투 시작 버튼과 안내 줄, 대형 버튼, 작은 지도, 카드 줄, 나누기 버튼, 병종 목록, 나누기 창)에 걸리면 reg0 = 1, 아니면 0.
    reg0 말고는 쓰지 않는다. 글(반 너비가 10보다 크다)은 한 줄 높이까지 본다."""
    return ['store_script_param_1 :l0', 'store_script_param_2 :l1', 'store_script_param :l2 3', 'store_sub :l3 :l0 :l2', 'store_add :l4 :l0 :l2', 'assign :l5 :l1',
            *iff('gt :l2 10', 'val_add :l5 18'), 'assign reg0 1',
            'try_begin', 'eq rtc_dep 2', *over(R.GO_RECT), ELSE, 'eq rtc_dep 2', f'ge :l5 {R.PLATE_DEP[0]}', ELSE, *over(R.BTN_RECT),
            ELSE, *over(R.OD.PANEL), *R.SP.ME, f'!agent_slot_eq :l9 {R.OD.S_GROUP} 0',
            ELSE, 'eq rtc_mini 1', f'store_sub :l6 {R.MAP_R - 20} g_battle_map_width', f'store_sub :l7 {R.MAP_T - 20} g_battle_map_height', 'ge :l4 :l6', 'ge :l5 :l7',
            ELSE, *on(':l6'), *over(CARDS), ELSE, *on(':l6'), *over(R.SP.BTN_AREA),
            ELSE, *on(':l6'), f'ge :l4 {TIP_X}', f'!ge :l3 {TIP_X + TIP_W}', 'get_player_agent_no :l9', 'ge :l9 0', *get(':l6', S_TIP), 'gt :l6 0',
            *get(':l7', S_TIPY), *get(':l10', S_TIPH), 'val_add :l10 :l7', 'ge :l5 :l7', '!ge :l1 :l10', *R.SP.mark_zone(),
            ELSE, 'assign reg0 0', 'end_try']


def mouse_zone(R):
    """rtc_ui_zone의 갈래: 열린 병종 목록이면 KD.Z_L(줄 i 위면 KD.Z_R + i, 병종 줄이 꽉 찼을 때 맨 아래 줄은 KD.Z_R + ROWS), 카드 k 위면 10 + k, 그 병종 탭 위면 KD.Z_K + k, 사이 틈이면 4(뒤쪽 지면으로 새지 않게)."""
    x0, y0, x1, y1 = CARDS
    KD = R.KD
    return [ELSE, *on(':l4'), f'is_between :l0 {TIP_X} {TIP_X + TIP_W + 1}', 'get_player_agent_no :l9', 'ge :l9 0', *get(':l4', S_TIP), 'gt :l4 0', *get(':l4', S_TIPY), 'ge :l1 :l4',
            *get(':l5', S_TIPH), 'val_add :l5 :l4', '!ge :l1 :l5', f'assign reg0 {KD.Z_L}',
            *iff(f'val_sub :l5 {TIP_PAD // 2 + 1}', 'store_sub :l6 :l5 :l1', f'val_div :l6 {TIP_DY}', 'val_sub :l6 1', 'ge :l6 0', *get(':l7', S_LN), '!gt :l6 :l7', f'store_add reg0 :l6 {KD.Z_R}'),
            ELSE, *on(':l4'), f'is_between :l1 {y0} {y1}', f'is_between :l0 {x0} {x1}', f'store_sub :l5 {y1 - 1} :l1', f'store_div :l6 :l5 {CARD_DY}', f'store_mul :l7 :l6 {CARD_DY}', 'val_sub :l5 :l7',
            'assign reg0 4', *iff(f'!ge :l5 {CARD_H}', 'try_begin', f'ge :l0 {CARD_X}', 'store_add reg0 :l6 10', ELSE, f'!ge :l0 {KB_X + KB_W}', 'get_player_agent_no :l8', 'ge :l8 0',
            *base(':l7', ':l6', HD + H_MEN, HW), '!agent_slot_eq :l8 :l7 0', f'store_add reg0 :l6 {KD.Z_K}', 'end_try')]


def scripts(R):
    return {'rtc_sel': sel(R), 'rtc_count': count(R), 'rtc_cards': cards(R), 'rtc_tip': tip(R), 'rtc_card_click': card_click(R), 'rtc_zone_hit': zone_hit(R), 'rtc_btns': R.OD.draw(R)}
