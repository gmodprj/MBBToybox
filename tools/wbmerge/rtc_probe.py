"""전장 지휘 실험판(RTC_PROBE=2). 정식 빌드에는 넣지 않는다. docs/rtc/RTC_03_UNITS_PLAN.md 6절의 X1·X2·X3을 재려고 한 번 설치해 기록한다.

키(전투 중, 자유 카메라 안팎. 모듈이 쓰지 않는 키만 골랐다):
  [  X1 나누기: 고른 대형 하나의 병사를 번갈아 일곱째 병과(번호 6)로 보낸다(병과 + 슬롯 46). 다시 누르면 합친다
  ]  X2 다음 단계: 1 고른 대형의 절반(B)을 그 자리에 붙잡기, 2 B의 조준 막기, 3 B의 싸움 막기, 4 모두 풀기, 다시 누르면 끝
  /  X3 프레임 시간 60초 재기(시작할 때 rtc_count를 COUNT_N번 돌린 시간도 적는다)
  \\  부대 카드 켜고 끄기(F10 화면을 다시 열면 반영)
  '  표시를 남기고 바로 저장
기록은 WSE2가 관리하는 폴더의 rtcprobe.json에(확장자는 WSE2가 붙인다) 줄(문자열)로 쌓는다(앞 전투의 줄 뒤에 이어서). 줄의 뜻은 TEXTS 옆에 적었다."""
import rtc_units as UN

K_SPLIT, K_STAGE, K_FT, K_CARD, K_MARK = 26, 27, 53, 43, 40
TO = 6                                     # X1에서 나눈 병사를 보낼 병과(0~8 안의 고정 번호. 9 이상은 메모리를 깨뜨린다: E2)
SAVE_MS, SNAP_MS, HOLD_MS, FT_MS, BINS, COUNT_N, NB = 10000, 1000, 500, 60000, 101, 50, 8

# 병사 슬롯: 묶음(1 A 남은 쪽, 2 B 보내거나 막은 쪽), 지난 프레임의 병과+1·슬롯 46, 시작 자리
T_GRP, T_DIV, T_46, T_X, T_Y = 1218, 1219, 1220, 1221, 1222
# 플레이어 에이전트 슬롯
(S_DICT, S_N, S_SAVE, S_SNAP, S_MODE, S_K, S_HOLD, S_LOST, S_FT, S_FT0, S_FTL, S_FTN, S_FTX, S_ORD, S_ORDT) = range(4200, 4215)
S_BIN = 4300
ST = 50                                    # 기록 줄의 문자열 레지스터(51 = 키)

NAMES = ['rtc_pr_log', 'rtc_pr_snap', 'rtc_pr_watch', 'rtc_pr_keys', 'rtc_pr_tick']
TEXTS = [
    ('p_file', '{!}rtcprobe'), ('p_n', '{!}n'), ('p_key', '{!}e{reg50}'),
    # 전투 시작. t = 이 전투 시각(ms)
    ('p_start', '{!}{reg49} START player={reg41} team={reg42} card={reg43}'),
    # 초마다 묶음 g(1 A, 2 B, 0 꼬리표 없는 같은 병과·보낸 병과의 병사): n 인원, div 병과가 정한 것과 다른 수, s46 슬롯 46이 다른 수, sp 지정 목적지 모드, tk 줄 자리 슬롯이 있는 수, ride 말, am 남은 탄약 합, mv 시작 자리에서 옮긴 거리 평균(cm)
    ('p_snap', '{!}{reg49} S g={reg40} n={reg41} div={reg42} s46={reg43} sp={reg44} tk={reg45} ride={reg46} am={reg47} mv={reg48}'),
    # 같은 묶음의 단순 행동(aisb_*) 0~7의 인원
    ('p_beh', '{!}{reg49} H g={reg40} {reg41} {reg42} {reg43} {reg44} {reg45} {reg46} {reg47} {reg48}'),
    # 상태: 실험 방식(1 X1, 11~14 X2 단계), 원래 병과, 카메라, 배치, 쓰러짐, 붙잡은 묶음, 원래·보낸 병과의 이동 명령과 대기열 개수
    ('p_state', '{!}{reg49} T mode={reg40} k={reg41} cam={reg42} dep={reg43} fell={reg44} bh={reg45} mo={reg46},{reg47} q={reg48},{reg52}'),
    # 한 프레임에 병과나 슬롯 46이 바뀐 병사: 수, 병과만 바뀐 수(엔진), 슬롯 46도 바뀐 수(모듈), 마지막 병사의 앞뒤 병과, 그중 말 탄 수·탄약 없는 수, 마지막 명령과 그 뒤 ms
    ('p_chg', '{!}{reg49} C n={reg40} engine={reg41} module={reg42} {reg43}>{reg44} ride={reg45} noammo={reg46} ord={reg47} after={reg48}'),
    # 명령 트리거(명령 처리 안): 명령 번호, 낸 에이전트, 고른 묶음, 그 순간 병과가 정한 것과 다른 꼬리표 병사 수(A, B)
    ('p_ord', '{!}{reg49} O ord={reg40} by={reg41} sel={reg42} bad={reg43},{reg44}'),
    ('p_mode', '{!}{reg49} M mode={reg40} k={reg41} A={reg42} B={reg43} lost={reg44}'),
    ('p_mark', '{!}{reg49} MARK'),
    # 프레임 시간(ms): 카드, 카메라, 프레임 수, 중앙값, 95백분위, 가장 긴 것, 병사 수. B = rtc_count COUNT_N번의 ms
    ('p_ft', '{!}{reg49} F card={reg40} cam={reg41} n={reg42} p50={reg43} p95={reg44} max={reg45} total={reg46}'),
    ('p_bench', '{!}{reg49} B count={reg40} ms={reg41} agents={reg42}'),
    ('p_m1', '실험 X1: 나눔 A {reg42} / B {reg43}'), ('p_m0', '실험: 합치고 끝냄'), ('p_m2', '실험 X2 단계 {reg44}: A {reg42} / B {reg43}'), ('p_mf', '실험 X3: 60초 재기 시작'), ('p_mfd', '실험 X3 끝: 95% {reg44} ms, 프레임 {reg42}'),
    ('p_mc', '실험: 부대 카드 {reg43} (F10을 다시 열면 반영)'), ('p_ms', '실험 기록 저장 {reg50}'), ('p_mn', '실험: 대형을 하나만 고르세요'),
]
iff, get, put, ELSE = UN.iff, UN.get, UN.put, UN.ELSE
ME = ['get_player_agent_no :l9', 'store_application_time :l10']


def say(R, q):
    """지금 레지스터로 기록 한 줄."""
    return [f'str_store_string {ST} {R.Q[q]}', 'call_script rtc_pr_log']


def log(R):
    """:s50을 다음 번호의 키로 사전에 넣는다."""
    return [*ME, *iff('ge :l9 0', *get(':l1', S_DICT), 'gt :l1 0', *get(':l2', S_N), 'val_add :l2 1', *put(S_N, ':l2'), 'store_add reg50 :l2 100000',
                      f'str_store_string {ST + 1} {R.Q["p_key"]}', f'dict_set_str :l1 {ST + 1} {ST}')]


def save(R):
    return [*get(':l1', S_DICT), *iff('gt :l1 0', *get(':l2', S_N), f'dict_set_int :l1 {R.Q["p_n"]} :l2', f'dict_save_json :l1 {R.Q["p_file"]}', *put(S_SAVE, ':l10'))]


def start(R):
    """전투 시작 뒤 플레이어가 생긴 첫 프레임: 앞 기록을 읽어 잇는다."""
    return [*ME, 'ge :l9 0', *get(':l1', S_DICT), 'eq :l1 0', 'dict_create :l1', 'assign :l2 0',
            *iff(f'dict_load_file_json :l1 {R.Q["p_file"]}', f'dict_get_int :l2 :l1 {R.Q["p_n"]} 0'), *put(S_DICT, ':l1'), *put(S_N, ':l2'), *put(S_SAVE, ':l10'),
            'assign reg49 :l10', 'assign reg41 :l9', 'agent_get_team reg42 :l9', f'store_and reg43 rtc_fl {UN.FL_CARD}', *say(R, 'p_start')]


def own(a=':l20'):
    """a = 살아 있는 플레이어 팀 병사(플레이어·대역 빼고)."""
    return [f'agent_is_alive {a}', f'agent_is_human {a}', f'!eq {a} :l9', f'!eq {a} rtc_dec', f'agent_get_team :l21 {a}', 'eq :l21 :l8']


def want(out, grp=':l22', k=':l7'):
    """out = 그 묶음의 병사가 있어야 할 병과: X1의 B만 TO, 나머지는 원래 병과."""
    return [f'assign {out} {k}', *iff(f'eq {grp} 2', 'eq :l6 1', f'assign {out} {TO}')]


def snap(R):
    """초마다: 묶음 셋(0 꼬리표 없음, 1 A, 2 B)의 상태와 부대 상태."""
    zero = [f'assign :l{i} 0' for i in range(30, 38 + NB)]
    one = ['try_for_agents :l20', *own(), f'agent_get_slot :l22 :l20 {T_GRP}', 'eq :l22 :l5', 'agent_get_division :l23 :l20',
           *iff('eq :l22 0', '!eq :l23 :l7', f'!eq :l23 {TO}', 'assign :l22 -1'), 'ge :l22 0',
           'val_add :l30 1', *want(':l24'), *iff('gt :l22 0', '!eq :l23 :l24', 'val_add :l31 1'), f'agent_get_slot :l25 :l20 {R.SLOT_DIV}', *iff('gt :l22 0', '!eq :l25 :l24', 'val_add :l32 1'),
           *iff('agent_is_in_special_mode :l20', 'val_add :l33 1'), *iff(f'!agent_slot_eq :l20 {R.SLOT_TK} 0', 'val_add :l34 1'),
           'agent_get_horse :l25 :l20', *iff('ge :l25 0', 'val_add :l35 1'), 'agent_get_ammo :l25 :l20', 'val_add :l36 :l25',
           f'agent_get_position {R.P_PK} :l20', f'position_get_x :l25 {R.P_PK}', f'position_get_y :l26 {R.P_PK}', f'agent_get_slot :l27 :l20 {T_X}', 'val_sub :l25 :l27',
           f'agent_get_slot :l27 :l20 {T_Y}', 'val_sub :l26 :l27', 'val_abs :l25', 'val_abs :l26', 'val_add :l37 :l25', 'val_add :l37 :l26',
           'agent_get_simple_behavior :l25 :l20', 'try_begin', *[x for i in range(NB) for x in ([ELSE] if i else []) + [f'eq :l25 {i}', f'val_add :l{38 + i} 1']], 'end_try', 'end_try']
    return [*ME, 'agent_get_team :l8 :l9', *get(':l6', S_MODE), *get(':l7', S_K), 'set_fixed_point_multiplier 100',
            'try_for_range :l5 0 3', *zero, *one, *iff('gt :l30 0', 'val_div :l37 :l30'), 'assign reg49 :l10', 'assign reg40 :l5', *[f'assign reg{41 + i} :l{30 + i}' for i in range(8)], *say(R, 'p_snap'),
            *[f'assign reg{41 + i} :l{38 + i}' for i in range(NB)], *say(R, 'p_beh'), 'end_try',
            'assign reg40 :l6', 'assign reg41 :l7', 'assign reg42 rtc_cam', 'assign reg43 rtc_dep', 'assign reg44 0', *iff('main_hero_fallen', 'assign reg44 1'), 'assign reg45 rtc_bh',
            'team_get_movement_order reg46 :l8 :l7', f'team_get_movement_order reg47 :l8 {TO}', *UN.base(':l1', ':l7', R.QB, R.QW), 'agent_get_slot reg48 :l9 :l1', f'agent_get_slot reg52 :l9 {R.QB + R.QW * TO}',
            *say(R, 'p_state')]


def watch(R):
    """매 프레임(실험 중에만): 꼬리표 병사의 병과·슬롯 46이 지난 프레임과 달라졌으면 한 줄로 적는다."""
    return [*ME, 'agent_get_team :l8 :l9', *[f'assign :l{i} 0' for i in range(30, 37)],
            'try_for_agents :l20', *own(), f'agent_get_slot :l22 :l20 {T_GRP}', 'gt :l22 0', 'agent_get_division :l23 :l20', 'val_add :l23 1', f'agent_get_slot :l24 :l20 {R.SLOT_DIV}',
            f'agent_get_slot :l25 :l20 {T_DIV}', f'agent_get_slot :l26 :l20 {T_46}', '!or:eq :l23 :l25', '!eq :l24 :l26',
            'val_add :l30 1', 'try_begin', 'eq :l24 :l26', 'val_add :l31 1', ELSE, 'val_add :l32 1', 'end_try', 'store_sub :l33 :l25 1', 'store_sub :l34 :l23 1',
            'agent_get_horse :l27 :l20', *iff('ge :l27 0', 'val_add :l35 1'), 'agent_get_ammo :l27 :l20', *iff('eq :l27 0', 'val_add :l36 1'),
            f'agent_set_slot :l20 {T_DIV} :l23', f'agent_set_slot :l20 {T_46} :l24', 'end_try',
            *iff('gt :l30 0', 'assign reg49 :l10', *[f'assign reg{40 + i} :l{30 + i}' for i in range(7)], *get('reg47', S_ORD), *get(':l1', S_ORDT), 'store_sub reg48 :l10 :l1', *say(R, 'p_chg'))]


def keys(R):
    """키 처리."""
    pick = ['assign :l7 -1', 'assign :l1 0', *R.per_div(':l2', ':l3', 'class_is_listening_order :l8 :l2', 'val_add :l1 1', 'assign :l7 :l2')]
    tag = ['assign :l42 0', 'assign :l43 0', 'assign :l1 0', 'set_fixed_point_multiplier 100', 'try_for_agents :l20', *own(), f'agent_set_slot :l20 {T_GRP} 0', 'agent_get_division :l23 :l20', 'eq :l23 :l7',
           'store_sub :l1 1 :l1', 'store_sub :l22 2 :l1', 'try_begin', 'eq :l22 1', 'val_add :l42 1', ELSE, 'val_add :l43 1', 'end_try', f'agent_set_slot :l20 {T_GRP} :l22',
           f'agent_get_position {R.P_PK} :l20', f'position_get_x :l25 {R.P_PK}', f'position_get_y :l26 {R.P_PK}', f'agent_set_slot :l20 {T_X} :l25', f'agent_set_slot :l20 {T_Y} :l26',
           *want(':l24'), 'is_between :l24 0 9', *iff('eq :l6 1', 'eq :l22 2', 'agent_set_division :l20 :l24', f'agent_set_slot :l20 {R.SLOT_DIV} :l24'),
           'agent_get_division :l23 :l20', 'val_add :l23 1', f'agent_set_slot :l20 {T_DIV} :l23', f'agent_get_slot :l23 :l20 {R.SLOT_DIV}', f'agent_set_slot :l20 {T_46} :l23', 'end_try']
    each = lambda *b: ['try_for_agents :l20', *own(), f'agent_get_slot :l22 :l20 {T_GRP}', 'gt :l22 0', *b, 'end_try']  # noqa: E731
    merge = each(*iff('eq :l6 1', 'eq :l22 2', 'is_between :l7 0 9', 'agent_set_division :l20 :l7', f'agent_set_slot :l20 {R.SLOT_DIV} :l7'), f'agent_set_slot :l20 {T_GRP} 0')
    note = ['assign reg49 :l10', 'assign reg40 :l6', 'assign reg41 :l7', 'assign reg42 :l42', 'assign reg43 :l43', *get('reg44', S_LOST), *say(R, 'p_mode')]
    free = ['agent_ai_set_can_aim :l20 1', 'agent_ai_set_can_fight :l20 1', *iff(f'agent_slot_eq :l20 {R.SLOT_TK} 99', f'agent_set_slot :l20 {R.SLOT_TK} 0', 'agent_clear_scripted_mode :l20', 'agent_force_rethink :l20')]
    b = lambda n, *x: [*([ELSE] if n != 11 else []), f'eq :l6 {n}', *x]  # noqa: E731
    return [*ME, 'agent_get_team :l8 :l9', *get(':l6', S_MODE), *get(':l7', S_K), 'assign :l42 0', 'assign :l43 0',
            *iff(f'key_clicked {K_SPLIT}',
                 'try_begin', 'eq :l6 1', *merge, 'assign :l6 0', *put(S_MODE, 0), *note, f'display_message {R.Q["p_m0"]}',
                 ELSE, 'eq :l6 0', *pick, 'try_begin', 'eq :l1 1', f'!eq :l7 {TO}', 'assign :l6 1', *tag, *put(S_MODE, 1), *put(S_K, ':l7'), *put(S_LOST, 0), *note, f'display_message {R.Q["p_m1"]}',
                 ELSE, f'display_message {R.Q["p_mn"]}', 'end_try', 'end_try'),
            *iff(f'key_clicked {K_STAGE}', '!eq :l6 1',
                 'try_begin', 'eq :l6 0', *pick, 'try_begin', 'eq :l1 1', 'assign :l6 11', *tag, *put(S_K, ':l7'), *put(S_LOST, 0), ELSE, f'display_message {R.Q["p_mn"]}', 'end_try',
                 ELSE, 'val_add :l6 1', 'end_try',
                 'ge :l6 11', *put(S_MODE, ':l6'), 'assign :l42 0', 'assign :l43 0',
                 *each('try_begin', 'eq :l22 1', 'val_add :l42 1', ELSE, 'val_add :l43 1', 'end_try', 'eq :l22 2', 'try_begin',
                       *b(11, f'agent_get_position {R.P_PK} :l20', f'agent_set_slot :l20 {R.SLOT_TK} 99', f'agent_set_scripted_destination :l20 {R.P_PK} 1'),
                       *b(12, *free, 'agent_ai_set_can_aim :l20 0'), *b(13, 'agent_ai_set_can_aim :l20 1', 'agent_ai_set_can_fight :l20 0'), ELSE, *free, 'end_try'),
                 *iff('ge :l6 15', *merge, *put(S_MODE, 0), 'assign :l6 0'), *note, 'store_sub reg44 :l6 10',
                 'try_begin', 'eq :l6 0', f'display_message {R.Q["p_m0"]}', ELSE, f'display_message {R.Q["p_m2"]}', 'end_try'),
            *iff(f'key_clicked {K_FT}', *get(':l1', S_FT), 'eq :l1 0', *put(S_FT, 1), *put(S_FT0, ':l10'), *put(S_FTL, ':l10'), *put(S_FTN, 0), *put(S_FTX, 0),
                 f'try_for_range :l2 {S_BIN} {S_BIN + BINS}', 'agent_set_slot :l9 :l2 0', 'end_try',
                 'store_application_time :l3', f'try_for_range :l2 0 {COUNT_N}', 'assign rtc_mkf -1', 'call_script rtc_count :l8', 'end_try', 'store_application_time :l4',
                 'assign reg49 :l10', f'assign reg40 {COUNT_N}', 'store_sub reg41 :l4 :l3', 'assign reg42 0', 'try_for_agents :l20', 'val_add reg42 1', 'end_try', *say(R, 'p_bench'), *put(S_FTL, 0), f'display_message {R.Q["p_mf"]}'),
            *iff(f'key_clicked {K_CARD}', f'store_and :l1 rtc_fl {UN.FL_CARD}', 'try_begin', 'gt :l1 0', f'val_sub rtc_fl {UN.FL_CARD}', 'assign reg43 0', ELSE, f'val_or rtc_fl {UN.FL_CARD}', 'assign reg43 1', 'end_try',
                 *iff('eq rtc_cam 1', 'call_script rtc_cam_off'), f'display_message {R.Q["p_mc"]}'),
            *iff(f'key_clicked {K_MARK}', 'assign reg49 :l10', *say(R, 'p_mark'), *save(R), f'display_message {R.Q["p_ms"]}')]


def tick(R):
    """매 프레임: 처음이면 기록을 열고, 키, 병과 지켜보기, 초마다 적기, X2에서 붙잡은 병사가 풀렸는지, 프레임 시간, 저장."""
    ms = lambda slot, n: [*get(':l1', slot), 'store_sub :l1 :l10 :l1', f'ge :l1 {n}', *put(slot, ':l10')]  # noqa: E731
    lost = [*ms(S_HOLD, HOLD_MS), 'agent_get_team :l8 :l9', 'set_fixed_point_multiplier 100', 'try_for_agents :l20', *own(), f'agent_slot_eq :l20 {T_GRP} 2', f'agent_slot_eq :l20 {R.SLOT_TK} 99', '!agent_is_in_special_mode :l20',
            *get(':l2', S_LOST), 'val_add :l2 1', *put(S_LOST, ':l2'), f'init_position {R.P_PK}', f'agent_get_position {R.P_PK} :l20', f'agent_get_slot :l2 :l20 {T_X}', f'position_set_x {R.P_PK} :l2', f'agent_get_slot :l2 :l20 {T_Y}', f'position_set_y {R.P_PK} :l2',
            f'position_set_z_to_ground_level {R.P_PK}', f'agent_set_scripted_destination :l20 {R.P_PK} 1', 'end_try']
    # 분위수: 앞에서부터 더해 절반·95%를 넘는 첫 칸
    done = [*put(S_FT, 0), *get('reg42', S_FTN), *get('reg45', S_FTX), 'store_mul :l3 reg42 50', 'val_div :l3 100', 'store_mul :l4 reg42 95', 'val_div :l4 100', 'assign reg43 -1', 'assign reg44 -1', 'assign :l5 0',
            f'try_for_range :l6 0 {BINS}', f'store_add :l7 :l6 {S_BIN}', 'agent_get_slot :l7 :l9 :l7', 'val_add :l5 :l7', *iff('eq reg43 -1', 'gt :l5 :l3', 'assign reg43 :l6'), *iff('eq reg44 -1', 'gt :l5 :l4', 'assign reg44 :l6'), 'end_try',
            f'store_and reg40 rtc_fl {UN.FL_CARD}', 'assign reg41 rtc_cam', 'assign reg46 :l2', 'assign reg49 :l10', *say(R, 'p_ft'), f'display_message {R.Q["p_mfd"]}', *save(R)]
    ft = [*get(':l1', S_FT), 'eq :l1 1', *get(':l1', S_FTL), *put(S_FTL, ':l10'), 'try_begin', 'eq :l1 0', *put(S_FT0, ':l10'),
          ELSE, 'store_sub :l3 :l10 :l1', *get(':l4', S_FTX), 'val_max :l4 :l3', *put(S_FTX, ':l4'), f'val_min :l3 {BINS - 1}', f'val_add :l3 {S_BIN}', *UN.add1(':l3'), *get(':l4', S_FTN), 'val_add :l4 1', *put(S_FTN, ':l4'),
          *get(':l2', S_FT0), 'store_sub :l2 :l10 :l2', f'ge :l2 {FT_MS}', *done, 'end_try']
    return [*iff(*start(R)), *ME, *iff('ge :l9 0', 'call_script rtc_pr_keys', *get(':l6', S_MODE),
                                        *iff('gt :l6 0', 'call_script rtc_pr_watch', *iff(*ms(S_SNAP, SNAP_MS), 'call_script rtc_pr_snap'), *iff('eq :l6 11', *lost)),
                                        *iff(*ft), *iff(*get(':l1', S_FT), 'eq :l1 0', *get(':l1', S_SAVE), 'store_sub :l1 :l10 :l1', f'ge :l1 {SAVE_MS}', 'gt :l6 0', *save(R)))]


def order(R):
    """명령 트리거(명령 처리 안): 그 순간 꼬리표 병사의 병과가 맞는지."""
    return [*ME, 'store_trigger_param_1 :l1', 'store_trigger_param_2 :l2', *iff('ge :l9 0', *put(S_ORD, ':l1'), *put(S_ORDT, ':l10'), 'agent_get_team :l8 :l9', *get(':l6', S_MODE), *get(':l7', S_K), 'gt :l6 0',
            'assign :l40 0', 'assign :l41 0', 'try_for_agents :l20', *own(), f'agent_get_slot :l22 :l20 {T_GRP}', 'gt :l22 0', 'agent_get_division :l23 :l20', *want(':l24'), '!eq :l23 :l24',
            'try_begin', 'eq :l22 1', 'val_add :l40 1', ELSE, 'val_add :l41 1', 'end_try', 'end_try', *R.sel_mask(':l8', ':l3'),
            'assign reg49 :l10', 'assign reg40 :l1', 'assign reg41 :l2', 'assign reg42 :l3', 'assign reg43 :l40', 'assign reg44 :l41', *say(R, 'p_ord'))]


def scripts(R):
    return {'rtc_pr_log': log(R), 'rtc_pr_snap': snap(R), 'rtc_pr_watch': watch(R), 'rtc_pr_keys': keys(R), 'rtc_pr_tick': tick(R)}


def triggers(R):
    z = ('0.000000', '0.000000', '0.000000')
    return [(z, [], ['call_script rtc_pr_tick']), ((R.ORDER_TRIGGER, '0.000000', '0.000000'), [], order(R))]
