"""전장 지휘의 부대 카드(1단계, docs/rtc/RTC_03_UNITS_PLAN.md 4-1절). rtc_patch.py(빌드 19단계)가 부른다. 따로 돌리지 않는다.

- 고르기: 카드·숫자 키·가운데 클릭이 모두 rtc_sel 하나를 쓴다(Ctrl이면 더하거나, 이미 골랐으면 뺀다).
- 세기: rtc_count가 CNT_MS마다 병사를 한 번만 돌며 대형별 인원·평균 위치, 병종별 인원, 도주·대역·임시 병과, 무장을 함께 센다.
  화면 표식(rtc_marks)·대기열 그리기(rtc_q_draw)·카드(rtc_cards)가 같은 결과를 쓴다.
- 대형 버튼(1열~5열·밀집·산개)도 카드와 같은 모양으로 여기서 그린다(load_btns, rtc_btns). 화면 아래 가로 줄.
- 카드 글과 설명 칸은 CARD_MS마다, 고른 대형이 바뀌면 바로 다시 쓴다.

전역 변수 자리가 1칸뿐이라 상태는 플레이어 에이전트의 슬롯에 둔다(대기열과 같은 방식: 전투마다 0에서 시작하고 세이브에 남지 않는다).
켬 상태는 rtc_fl의 비트 FL_CARD(전투 시작 트리거가 설정 파일에서 읽어 둔다).
함수의 R은 rtc_patch 모듈이다(서로 불러오지 않게 넘겨받는다)."""

ELSE = 'else_try_begin'
TF_RIGHT = 8
FL_CARD, FL_RMB = 16, 32                  # rtc_fl 비트: 카드를 보임, 오른쪽 버튼을 카드 위에서 눌렀음(뗄 때까지 시점을 돌리지 않는다)

# 카드 줄(1000 x 750, 왼쪽 아래가 원점): 화면 오른쪽 끝의 좁은 세로 줄. 첫 카드가 위. 작은 지도(가장 크면 y 500까지 내려온다) 아래, 초상화(y 148까지) 위.
# 2026-12-13 사용자 결정: 화면 아래 가로 줄에 두었더니 전투 알림이 쌓이면 왼쪽 카드 세 장을 덮었다. 2026-12-14 사용자 결정: 폭을 줄여(196에서 144) 오른쪽 끝에 붙이고 대형 버튼은 아래로
# 테두리까지 x 998: 화면 끝 이동 구역(997부터)에 글이 들지 않는다
CARD_X, CARD_Y, CARD_DY, CARD_W, CARD_H = 852, 454, 38, 144, 36      # CARD_Y = 첫 카드의 아래. 카드 k는 CARD_DY x k만큼 아래
CARDS = (CARD_X, CARD_Y - CARD_DY * 8, CARD_X + CARD_W, CARD_Y + CARD_H)      # 카드 사이 틈도 포함한 줄 전체
EDGE = 2                                  # 고른 카드의 테두리 폭
CARD_INK, EDGE_A, DIM = (0x000000, 0xA8), 0xE0, 0x8C8C8C      # 바탕(색, 불투명도), 테두리 불투명도, 빈 대형의 글자색
SZ, SZ_N, SZ_F, NAME_W = 650, 850, 600, 83      # 카드 글 크기, 인원 글 크기, 사격 상태 글 크기, 이름 칸에 쓸 수 있는 너비
NAME_MIN, NAME_KO, NAME_EN = 400, 17, 9      # 이름 글의 가장 작은 크기, 글자 하나의 너비 어림(크기 1000): 한글, 영문·숫자
FIRE_INK = 0xFFF080                       # 사격 상태(보통이 아닐 때만 뜬다)
# 글 다섯의 카드 안 자리와 맞춤: 윗줄 번호와 이름·인원(오른쪽 맞춤), 아랫줄 병종 수·명령과 대기·사격 상태(오른쪽 맞춤)
L_POS = ((25, 18), (140, 16), (25, 2), (49, 2), (140, 2))
L_RIGHT = (1, 4)
R_PAD = 16.5                              # 오른쪽 맞춤 글은 준 자리보다 (글 크기 / 1000) x 이만큼 왼쪽에서 끝난다(2026-12-14 게임 측정). 그만큼 더해 둔다
ICON_AT = (4, 6, 24)                      # 병과 그림의 카드 안 자리와 높이(너비는 높이 x 0.7). 글 왼쪽 칸에 따로 둔다
ICONS = ['u_inf', 'u_spear', 'u_bow', 'u_xbow', 'u_cav', 'u_hbow', 'u_hero']      # 보병·창병·궁병·석궁병·기병·기마 궁수·영웅(sheet7.jpg의 앞 일곱 칸)
NICON, NLINE = len(ICONS), len(L_POS)
CARD_OV = 2 + NICON + NLINE               # 카드 한 장의 오버레이 수: 테두리, 바탕, 그림, 글

# 설명 칸(카드 왼쪽, 위 끝을 카드에 맞춘다): 제목, 병종 TIP_TOP줄, '외 n종', 도주·대역·임시
TIP_W, TIP_DY, TIP_PAD, TIP_TOP, TIP_YMIN = 280, 18, 8, 5, 150      # 너비, 줄 간격, 위아래 여백, 병종 줄 수, 아래 끝 한도(초상화 위)
TIP_X = CARD_X - 8 - TIP_W
TIP_LINES = TIP_TOP + 3
TIP_H = TIP_LINES * TIP_DY + TIP_PAD
TIP_INK = (0x000000, 0xC8)

CNT_MS, CARD_MS, HOVER_MS, DBL_MS = 100, 250, 300, 300      # 세는 간격, 카드 글 간격, 설명 칸이 뜰 때까지, 두 번 클릭(ms)
PITCH_MIN = 2000                          # 두 번 클릭: 카메라가 이보다(앞 100 m에 cm) 덜 숙였으면 이만큼 숙인 것으로 보고 물러날 거리를 정한다

# 플레이어 에이전트 슬롯
S_CNT, S_CARD, S_HOV, S_HOVT, S_CLK, S_CLKT, S_TIP, S_TIPH, S_TIPY = range(1800, 1809)      # 센 시각, 카드를 쓴 시각, 올린 카드+1·시각, 누른 카드+1·시각, 설명 칸의 카드+1(0 숨김)·높이·아래 끝
HD, HW = 1810, 10                         # 대형 k의 머리: HD + HW x k
H_N, H_ROUT, H_DEC, H_TMP, H_OVER, H_MEN = range(6)      # 본 병종 수(목록 길이), 도주, 대역, 임시 병과, 목록이 찬 뒤의 병종 인원, 인원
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
    """t = 설명 칸의 j번째 오버레이(0 바탕판, 1~ 글). j는 상수나 지역 변수."""
    return [f'store_add {t} rtc_aw0 {first(R) + CARD_OV * 9}', f'val_add {t} {j}']


def load(R, mesh):
    """자유 카메라 화면 불러오기의 끝: 카드 9장과 설명 칸을 만든다(카드를 켠 전투에만). 고정 소수 1000. 바로 뒤에 나누기 버튼과 창(rtc_split.load)이 이어진다(번호는 rtc_aw0에서 센다)."""
    white = mesh['mesh_white_plane']
    at = lambda dx, dy: [f'store_add :l23 :l24 {dy}', f'position_set_x 1 {CARD_X + dx}', 'position_set_y 1 :l23', 'overlay_set_position :l26 1']  # noqa: E731
    size = lambda w, h: [f'position_set_x 1 {w}', f'position_set_y 1 {h}', 'overlay_set_size :l26 1']  # noqa: E731
    plate = lambda w, h, c, a: [f'create_mesh_overlay :l26 {white}', f'overlay_set_color :l26 {c}', f'overlay_set_alpha :l26 {a}', *size(w * 50, h * 50)]  # noqa: E731
    text = lambda sz, fl=R.TF_LEFT, c=R.HINT_INK: [f'create_text_overlay :l26 {R.Q["c_none"]} {fl | R.TF_OUTLINE}', *size(sz, sz), f'overlay_set_color :l26 {c}']  # noqa: E731
    icon = [x for m in ICONS for x in (f'create_mesh_overlay :l26 {mesh["mesh_ic_" + m]}', f'overlay_set_color :l26 {R.HINT_INK}', *size(ICON_AT[2] * 10, ICON_AT[2] * 10),
                                       *at(ICON_AT[0], ICON_AT[1]), 'overlay_set_display :l26 0')]
    return iff(*on(':l29'), 'try_for_range :l28 0 9', *base(':l24', ':l28', CARD_Y, -CARD_DY),
               *plate(CARD_W + 2 * EDGE, CARD_H + 2 * EDGE, R.SEL_INK, EDGE_A), *at(-EDGE, -EDGE), 'overlay_set_display :l26 0',
               *plate(CARD_W, CARD_H, *CARD_INK), *at(0, 0), *icon,
               *[x for i, (dx, dy) in enumerate(L_POS) for x in (*text({1: SZ_N, 4: SZ_F}.get(i, SZ), TF_RIGHT if i in L_RIGHT else R.TF_LEFT, FIRE_INK if i == 4 else R.HINT_INK),
                 *at(dx + (round(R_PAD * (SZ_N if i == 1 else SZ_F) / 1000) if i in L_RIGHT else 0), dy), 'overlay_set_display :l26 0')], 'end_try',
               *plate(TIP_W, TIP_H, *TIP_INK), 'overlay_set_display :l26 0',
               f'try_for_range :l28 0 {TIP_LINES}', *text(R.MK_SIZE), 'overlay_set_display :l26 0', 'end_try')


BTN_OV = 3                                # 대형 버튼 하나의 오버레이 수: 테두리(켜졌을 때), 바탕, 글. 마지막 버튼 뒤에 간격의 바탕판과 글
HOVER_INK = 0x141414                      # 마우스를 올린 버튼의 바탕색(화면에서는 이 값보다 훨씬 밝게 보인다: 0x585858은 흰 글이 묻혔다, 2026-12-14 게임 확인)
GAP_X, GAP_W = 6, 58                      # 간격 칸: 마지막 버튼 오른쪽에서 띄운 거리, 너비(초상화 x 834 앞까지)


def load_btns(R, mesh):
    """대형 버튼 7개를 부대 카드와 같은 모양으로 만든다(첫 번호 rtc_bt0). 누르기는 rtc_ui_zone이 준 번호로 왼쪽 버튼 처리에서 한다."""
    white, n = mesh['mesh_white_plane'], R.BTN_W // 2
    put = lambda x, y: [f'position_set_x 1 {x}', f'position_set_y 1 {y}', 'overlay_set_position :l26 1']  # noqa: E731
    size = lambda w, h: [f'position_set_x 1 {w}', f'position_set_y 1 {h}', 'overlay_set_size :l26 1']  # noqa: E731
    plate = lambda x, y, w, h, c, a: [f'create_mesh_overlay :l26 {white}', f'overlay_set_color :l26 {c}', f'overlay_set_alpha :l26 {a}', *size(w * 50, h * 50), *put(x, y)]  # noqa: E731
    out = []
    for i, (q, _) in enumerate(R.FORM_BTNS):
        x = R.BTN_XS[i]
        out += [*plate(x - EDGE, R.BTN_Y - EDGE, R.BTN_W + 2 * EDGE, R.BTN_H + 2 * EDGE, R.SEL_INK, EDGE_A), *(['assign rtc_bt0 :l26'] if i == 0 else []), 'overlay_set_display :l26 0',
                *plate(x, R.BTN_Y, R.BTN_W, R.BTN_H, *CARD_INK),
                f'create_text_overlay :l26 {R.Q[q]} {R.TF_CENTER | R.TF_OUTLINE}', *size(SZ_N, SZ_N), f'overlay_set_color :l26 {R.HINT_INK}', *put(x + n, R.BTN_Y + 5)]
    gx = R.BTN_XS[-1] + R.BTN_W + GAP_X
    return [*out, *plate(gx, R.BTN_Y, GAP_W, R.BTN_H, *CARD_INK), 'overlay_set_display :l26 0', f'create_text_overlay :l26 {R.Q["g_mix"]} {R.TF_LEFT | R.TF_OUTLINE}', *size(SZ, SZ), f'overlay_set_color :l26 {FIRE_INK}',
            *put(gx + 2, R.BTN_Y + 7), 'overlay_set_display :l26 0']


def btns(R):
    """대형 버튼의 모양: 인자 1 = 팀, 2 = 마우스 구역. 매 프레임 부른다.
    1열~5열은 고른 대형이 모두 그 줄 수일 때만 켠다. 밀집·산개는 누를 때마다 한 단계씩 바뀌는 버튼이라 누르고 있는 동안만 켜고, 지금 간격은 옆에 글로 적는다(0이면 숨김).
    고른 대형이 없으면 글을 흐리게 한다. 마우스를 올리면 바탕이 밝아진다."""
    n, at = len(R.FORM_BTNS), lambda j: ['store_mul :l20 :l7 ' + str(BTN_OV), f'val_add :l20 {j}', 'val_add :l20 rtc_bt0']  # noqa: E731
    look = [x for k in range(9) for x in iff(f'class_is_listening_order :l0 {k}', 'or:eq :l10 0', f'gt rtc_fn{k} 0',      # 빈 대형은 견주지 않는다(인원을 세는 전투에서만)
            'try_begin', 'eq :l5 0', f'assign :l3 rtc_rw{k}', f'assign :l4 rtc_sl{k}', ELSE, *iff(f'!eq :l3 rtc_rw{k}', 'assign :l3 -1'), *iff(f'!eq :l4 rtc_sl{k}', 'assign :l6 1'), 'end_try', 'assign :l5 1')]
    return ['store_script_param_1 :l0', 'store_script_param_2 :l1', 'assign :l3 0', 'assign :l4 0', 'assign :l5 0', 'assign :l6 0',
            f'store_and :l10 rtc_fl {FL_CARD}', *iff('eq rtc_mark 1', 'assign :l10 1'), *look, f'store_sub :l2 :l1 {R.Z_BTN}',
            f'try_for_range :l7 0 {n}', 'assign :l8 0',
            'try_begin', '!ge :l7 5', *iff('store_add :l9 :l7 1', 'eq :l9 :l3', 'assign :l8 1'), ELSE, 'eq :l5 1', 'eq :l2 :l7', f'key_is_down {R.K_LMB}', 'assign :l8 1', 'end_try',
            *at(0), 'overlay_set_display :l20 :l8',
            f'assign :l9 {CARD_INK[0]}', *iff('eq :l2 :l7', f'assign :l9 {HOVER_INK}'), *at(1), 'overlay_set_color :l20 :l9',
            f'assign :l9 {R.HINT_INK}', *iff('eq :l5 0', f'assign :l9 {DIM}'), *at(2), 'overlay_set_color :l20 :l9', 'end_try',
            'assign :l8 0', *iff('or:eq :l6 1', '!eq :l4 0', 'assign :l8 1'), f'store_add :l20 rtc_bt0 {n * BTN_OV}', 'overlay_set_display :l20 :l8',
            'val_add :l20 1', 'overlay_set_display :l20 :l8', 'assign reg1 :l4',
            'try_begin', 'eq :l6 1', f'str_store_string 1 {R.Q["g_mix"]}', 'overlay_set_text :l20 1', ELSE, 'gt :l4 0', f'str_store_string 1 {R.Q["g_pos"]}', 'overlay_set_text :l20 1',
            ELSE, '!ge :l4 0', f'str_store_string 1 {R.Q["g_neg"]}', 'overlay_set_text :l20 1', 'end_try']


def cards(R):
    """카드와 설명 칸: 인자 1 = 팀, 2 = 마우스 구역(rtc_ui_zone: 10 + k = 카드 k). 매 프레임 부른다.
    마우스가 같은 카드에 HOVER_MS 머물면 설명 칸을 띄우고 떠나면 바로 숨긴다. 글은 rtc_count가 센 프레임에, CARD_MS마다 다시 쓴다."""
    hide_tip = [f'try_for_range :l21 0 {TIP_LINES + 1}', *tip_ov(R, ':l21'), 'overlay_set_display :l20 0', 'end_try']
    show = lambda j, v: [*ov(R, j), f'overlay_set_display :l20 {v}']  # noqa: E731
    line = lambda i: 2 + NICON + i  # noqa: E731
    q = lambda k: R.Q[k]  # noqa: E731
    vm = [x for k in range(9) for x in ([ELSE] if k else []) + [f'eq :l30 {k}', f'assign :l31 rtc_vm{k}']]
    order = ['try_begin', 'eq rtc_dep 2', f'str_store_string 3 {q("c_dep")}', ELSE, 'store_and :l34 rtc_bh :l33', 'gt :l34 0', f'str_store_string 3 {q("o_line")}',
             *[x for o, t in ORDERS for x in (ELSE, f'eq :l35 {o}', f'str_store_string 3 {q(t)}')], ELSE, f'str_store_string 3 {q("o_none")}', 'end_try']
    full = [# 인원
            'assign reg2 :l32', f'str_store_string 2 {q("c_men")}', *ov(R, line(1)), 'overlay_set_text :l20 2', 'overlay_set_display :l20 1',
            # 병종 수(지금 인원이 있는 것만). 대역만 있으면 그 하나로 센다
            *base(':l36', ':l30', HD, HW), 'agent_get_slot :l37 :l9 :l36', *base(':l38', ':l30', LS + 1, 2 * TMAX), 'assign reg3 0',
            'try_for_range :l39 0 :l37', 'agent_get_slot :l40 :l9 :l38', 'val_add :l38 2', 'gt :l40 0', 'val_add reg3 1', 'end_try', 'val_max reg3 1',
            f'str_store_string 2 {q("c_kind")}', *ov(R, line(2)), 'overlay_set_text :l20 2', 'overlay_set_display :l20 1',
            # 사격 상태: 보통이면 숨긴다
            'team_get_hold_fire_order :l41 :l0 :l30', *ov(R, line(4)), 'overlay_set_display :l20 1',
            'try_begin', 'eq :l31 1', f'str_store_string 2 {q("c_fm")}', 'overlay_set_text :l20 2', ELSE, 'eq :l31 2', f'str_store_string 2 {q("c_fa")}', 'overlay_set_text :l20 2',
            ELSE, 'eq :l41 1', f'str_store_string 2 {q("c_fh")}', 'overlay_set_text :l20 2', ELSE, 'overlay_set_display :l20 0', 'end_try',
            # 이동 명령과 기다리는 명령 수(대기열의 첫 항목은 지금 하는 명령)
            'team_get_movement_order :l35 :l0 :l30', *order, *base(':l42', ':l30', R.QB, R.QW), 'agent_get_slot reg4 :l9 :l42', 'val_sub reg4 1',
            'try_begin', 'gt reg4 0', f'str_store_string 2 {q("c_wait")}', ELSE, 'str_store_string_reg 2 3', 'end_try',
            *ov(R, line(3)), 'overlay_set_text :l20 2', 'overlay_set_display :l20 1',
            # 가장 많은 무장의 그림
            'assign :l43 -1', 'assign :l44 0', *base(':l45', ':l30', CLS, NICON),
            f'try_for_range :l39 0 {NICON}', 'agent_get_slot :l40 :l9 :l45', 'val_add :l45 1', 'gt :l40 :l44', 'assign :l44 :l40', 'assign :l43 :l39', 'end_try']
    card = ['assign :l21 0', *iff('class_is_listening_order :l0 :l30', 'assign :l21 1'), *ov(R, 0), 'overlay_set_display :l20 :l21',
            'assign :l31 0', 'try_begin', *vm, 'end_try', *base(':l36', ':l30', HD + H_MEN, HW), 'agent_get_slot :l32 :l9 :l36',
            f'assign :l22 {R.HINT_INK}', *iff('eq :l32 0', '!eq :l21 1', f'assign :l22 {DIM}'), *ov(R, line(2)), 'overlay_set_color :l20 :l22',      # 고른 카드는 비어 있어도 흰 글(초록 바탕에서 초록·회색 글은 읽히지 않았다)
            # 번호와 이름: 긴 이름은 이름 칸에 맞게 줄인다(번호와 빈칸 17). 글 너비를 재는 연산이 없어 글자 수로 어림하고, 첫 글자가 '가'보다 앞이면 영문 너비로 센다
            'str_store_class_name 1 :l30', 'store_add reg1 :l30 1', f'str_store_string 2 {q("c_name")}', 'str_length :l46 1',
            f'str_store_string 4 {q("c_ga")}', 'str_compare :l47 1 4', 'try_begin', '!ge :l47 0', f'val_mul :l46 {NAME_EN}', ELSE, f'val_mul :l46 {NAME_KO}', 'end_try',
            'val_add :l46 17', f'store_div :l47 {NAME_W * 1000} :l46', f'val_clamp :l47 {NAME_MIN} {SZ + 1}',
            *ov(R, line(0)), 'position_set_x 1 :l47', 'position_set_y 1 :l47', 'overlay_set_size :l20 1', 'overlay_set_text :l20 2', 'overlay_set_color :l20 :l22', 'overlay_set_display :l20 1',
            'assign :l43 -1',
            'try_begin', 'gt :l32 0', *full, ELSE, *ov(R, line(2)), f'str_store_string 2 {q("c_none")}', *iff(*get(':l34', R.SP.S_RSV), 'store_and :l34 :l34 :l33', 'gt :l34 0', f'str_store_string 2 {q("c_rsv")}'), 'overlay_set_text :l20 2', 'overlay_set_display :l20 1', *show(line(1), 0), *show(line(3), 0), *show(line(4), 0), 'end_try',
            f'try_for_range :l39 0 {NICON}', *icon_ov(R), 'assign :l21 0', *iff('eq :l39 :l43', 'assign :l21 1'), 'overlay_set_display :l20 :l21', 'end_try']
    return ['store_script_param_1 :l0', 'store_script_param_2 :l1', 'get_player_agent_no :l9', 'store_application_time :l10',
            *iff('ge :l9 0',
                 'assign :l2 0', *iff('is_between :l1 10 19', 'store_sub :l2 :l1 9'), *get(':l3', S_HOV), 'assign :l5 0',
                 'try_begin', '!eq :l2 :l3', *put(S_HOV, ':l2'), *put(S_HOVT, ':l10'), *get(':l4', S_TIP), *iff('gt :l4 0', *put(S_TIP, 0), *hide_tip),
                 ELSE, 'gt :l2 0', *get(':l4', S_HOVT), 'store_sub :l4 :l10 :l4', f'ge :l4 {HOVER_MS}', *get(':l4', S_TIP), '!eq :l4 :l2', *put(S_TIP, ':l2'), 'assign :l5 1', 'end_try',
                 *iff('eq rtc_mkf 0', *get(':l6', S_CARD), 'store_sub :l6 :l10 :l6', f'ge :l6 {CARD_MS}', *put(S_CARD, ':l10'), 'assign :l5 1',
                      'set_fixed_point_multiplier 1000', *R.per_div(':l30', ':l33', *card)),
                 *iff('eq :l5 1', *get(':l4', S_TIP), 'gt :l4 0', 'val_sub :l4 1', 'call_script rtc_tip :l4'))]


def icon_ov(R):
    """:l20 = 카드 :l30의 그림 :l39."""
    return [*ov(R, 2), 'val_add :l20 :l39']


def tip(R):
    """설명 칸을 다시 쓴다: 인자 1 = 대형. 인원이 많은 병종부터 TIP_TOP줄(같으면 먼저 본 병종부터), 나머지는 '외 n종', 도주·대역·임시는 있을 때만."""
    q = lambda k: R.Q[k]  # noqa: E731
    emit = lambda s: ['store_add :l21 :l40 1', *tip_ov(R, ':l21'), f'overlay_set_text :l20 {s}', 'val_add :l40 1']  # noqa: E731
    extra = [x for h, t in ((H_ROUT, 't_rout'), (H_DEC, 't_dec'), (H_TMP, 't_tmp')) for x in iff(
        f'store_add :l52 :l36 {h}', 'agent_get_slot reg8 :l9 :l52', 'gt reg8 0', f'str_store_string 6 {q(t)}', 'assign :l53 1')]
    return ['store_script_param_1 :l30', 'get_player_agent_no :l9', 'set_fixed_point_multiplier 1000', 'assign :l40 0',
            *base(':l36', ':l30', HD, HW), 'agent_get_slot :l37 :l9 :l36', f'store_add :l38 :l36 {H_MEN}', 'agent_get_slot reg2 :l9 :l38',
            'str_store_class_name 1 :l30', 'store_add reg1 :l30 1', f'str_store_string 2 {q("t_head")}', *emit(2),
            # 병종 수 :l45, 인원 :l46
            'assign :l45 0', 'assign :l46 0', *base(':l38', ':l30', LS, 2 * TMAX),
            'try_for_range :l39 0 :l37', 'store_mul :l41 :l39 2', 'val_add :l41 :l38', 'val_add :l41 1', 'agent_get_slot :l42 :l9 :l41', 'gt :l42 0', 'val_add :l45 1', 'val_add :l46 :l42', 'end_try',
            f'store_add :l41 :l36 {H_OVER}', 'agent_get_slot :l42 :l9 :l41', 'val_add :l46 :l42',
            # 앞서 적은 것(:l47 인원, :l48 자리) 다음으로 많은 것을 하나씩
            'assign :l47 1000000', 'assign :l48 -1',
            f'try_for_range :l49 0 {TIP_TOP}', 'assign :l50 0', 'assign :l51 -1',
            'try_for_range :l39 0 :l37', 'store_mul :l41 :l39 2', 'val_add :l41 :l38', 'val_add :l41 1', 'agent_get_slot :l42 :l9 :l41', 'gt :l42 :l50',
            'assign :l43 0', 'try_begin', '!ge :l42 :l47', 'assign :l43 1', ELSE, 'eq :l42 :l47', 'gt :l39 :l48', 'assign :l43 1', 'end_try', 'eq :l43 1',
            'assign :l50 :l42', 'assign :l51 :l39', 'end_try',
            'gt :l50 0', 'assign :l47 :l50', 'assign :l48 :l51', 'store_mul :l41 :l51 2', 'val_add :l41 :l38', 'agent_get_slot :l42 :l9 :l41',
            'str_store_troop_name 5 :l42', 'assign reg5 :l50', f'str_store_string 2 {q("t_row")}', *emit(2), 'val_sub :l45 1', 'val_sub :l46 :l50', 'end_try',
            *iff('gt :l46 0', 'val_max :l45 1', 'assign reg6 :l45', 'assign reg7 :l46', f'str_store_string 2 {q("t_more")}', *emit(2)),
            'assign :l53 0', 'str_clear 6', *extra, *iff('eq :l53 1', *emit(6)),
            # 줄 수에 맞춰 판과 글을 놓는다(첫 줄이 위)
            f'store_mul :l54 :l40 {TIP_DY}', f'val_add :l54 {TIP_PAD}', *put(S_TIPH, ':l54'), *base(':l55', ':l30', CARD_Y + CARD_H, -CARD_DY), 'val_sub :l55 :l54', f'val_max :l55 {TIP_YMIN}', *iff(*get(':l52', R.SP.S_W), 'gt :l52 0', f'val_max :l55 {R.SP.WY + R.SP.WH + 4}'), *put(S_TIPY, ':l55'),      # 나누기 창이 열려 있으면 그 위로
            *tip_ov(R, 0), f'position_set_x 1 {TIP_W * 50}', 'store_mul :l56 :l54 50', 'position_set_y 1 :l56', 'overlay_set_size :l20 1',
            f'position_set_x 1 {TIP_X}', 'position_set_y 1 :l55', 'overlay_set_position :l20 1', 'overlay_set_display :l20 1',
            f'val_add :l55 {TIP_PAD // 2}', f'position_set_x 1 {TIP_X + 8}',
            f'try_for_range :l39 0 {TIP_LINES}', 'store_add :l21 :l39 1', *tip_ov(R, ':l21'),
            'try_begin', '!ge :l39 :l40', 'store_sub :l57 :l40 :l21', f'val_mul :l57 {TIP_DY}', 'val_add :l57 :l55', 'position_set_y 1 :l57',
            'overlay_set_position :l20 1', 'overlay_set_display :l20 1', ELSE, 'overlay_set_display :l20 0', 'end_try', 'end_try']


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
    """화면에 뜬 글·점(인자 1 x, 2 y, 3 = 너비의 반)이 화면 요소(배치 중 전투 시작 버튼과 안내 줄, 대형 버튼, 작은 지도, 카드 줄, 설명 칸, 나누기 창)에 걸리면 reg0 = 1, 아니면 0.
    reg0 말고는 쓰지 않는다. 글(반 너비가 10보다 크다)은 한 줄 높이까지 본다."""
    return ['store_script_param_1 :l0', 'store_script_param_2 :l1', 'store_script_param :l2 3', 'store_sub :l3 :l0 :l2', 'store_add :l4 :l0 :l2', 'assign :l5 :l1',
            *iff('gt :l2 10', 'val_add :l5 18'), 'assign reg0 1',
            'try_begin', 'eq rtc_dep 2', *over(R.GO_RECT), ELSE, 'eq rtc_dep 2', f'ge :l5 {R.PLATE_DEP[0]}', ELSE, *over(R.BTN_RECT),
            ELSE, 'eq rtc_mini 1', f'store_sub :l6 {R.MAP_R - 20} g_battle_map_width', f'store_sub :l7 {R.MAP_T - 20} g_battle_map_height', 'ge :l4 :l6', 'ge :l5 :l7',
            ELSE, *on(':l6'), *over(CARDS),
            ELSE, *on(':l6'), f'ge :l4 {TIP_X}', f'!ge :l3 {TIP_X + TIP_W}', 'get_player_agent_no :l9', 'ge :l9 0', *get(':l6', S_TIP), 'gt :l6 0',
            *get(':l7', S_TIPY), *get(':l10', S_TIPH), 'val_add :l10 :l7', 'ge :l5 :l7', '!ge :l1 :l10', *R.SP.mark_zone(),
            ELSE, 'assign reg0 0', 'end_try']


def mouse_zone():
    """rtc_ui_zone의 갈래: 카드 k 위면 10 + k, 카드 사이 틈이면 4(뒤쪽 지면으로 새지 않게)."""
    x0, y0, x1, y1 = CARDS
    return [ELSE, *on(':l4'), f'is_between :l1 {y0} {y1}', f'is_between :l0 {x0} {x1}', f'store_sub :l5 {y1 - 1} :l1', f'store_div :l6 :l5 {CARD_DY}', f'store_mul :l7 :l6 {CARD_DY}', 'val_sub :l5 :l7',
            'assign reg0 4', *iff(f'!ge :l5 {CARD_H}', 'store_add reg0 :l6 10')]


def scripts(R):
    return {'rtc_sel': sel(R), 'rtc_count': count(R), 'rtc_cards': cards(R), 'rtc_tip': tip(R), 'rtc_card_click': card_click(R), 'rtc_zone_hit': zone_hit(R), 'rtc_btns': btns(R)}
