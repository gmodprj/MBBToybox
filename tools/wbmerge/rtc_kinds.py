"""전장 지휘의 병종별 고르기와 명령(4단계, docs/rtc/RTC_03_UNITS_PLAN.md 4-4절). rtc_patch.py(빌드 19단계)가 부른다. 따로 돌리지 않는다.

- 부대 카드 왼쪽의 병종 탭을 누르면 그 부대의 병종 목록이 열린다. 목록에서 병종을 고르면(Ctrl: 더하고 빼기) 엔진의 듣는 대형은 모두 풀고 고른 병종만 '병종 묶음'으로 적어 둔다.
- 병종 묶음: (대형, 병종) 하나에 칸 하나(KMAX개까지). 배치·이동·줄 세우기·정지·돌격·대기열·줄 수·간격을 묶음마다 따로 받는다.
  새 대형을 만들지 않는다: 명령을 받은 병사는 병사마다 줄 자리(SLOT_TK = TK0 + 묶음)를 지정 목적지로 붙잡고, 나머지는 하던 일을 그대로 한다.
- 돌격은 엔진의 명령이 대형에만 있어, 그 대형에 돌격을 내고 나머지 병사를 제자리에 붙잡는다(붙잡은 병사는 대형의 돌격 명령에 움직이지 않는다: RTC_03 X2).
- 부대 전체에 명령하면(카드·숫자 키로 고른 명령, 원본 명령) 따로 받은 명령은 풀리고 함께 움직인다(rtc_kd_free. 2026-12-14 사용자 결정). 사격 명령은 부대 전체에 간다.

상태는 플레이어 에이전트와 병사의 슬롯에 둔다(전투마다 0에서 시작, 세이브에 남지 않음).
함수의 R은 rtc_patch 모듈이다(서로 불러오지 않게 넘겨받는다)."""
import rtc_units as UN
import rtc_split as SP

iff, get, put, base, on, ELSE, chain = UN.iff, UN.get, UN.put, UN.base, UN.on, UN.ELSE, SP.chain
ME = SP.ME

KMAX = 16
SLOT_KG = 1229                            # 병사 슬롯: 따로 명령을 받은 묶음+1(0 = 부대와 함께)
TK0 = 10                                  # 병사의 SLOT_TK: 묶음 g면 TK0 + g(1~9는 대형 0~8)
# 플레이어 에이전트 슬롯: 묶음의 대기열(대형의 대기열과 같은 꼴, 번호 9 + g), 묶음, 대형마다 지켜볼 명령, 붙잡은 대형의 이동 명령
KQB = 3500
KB, KW = 4150, 16
K_DIV, K_TRP, K_SEL, K_ORD, K_CX, K_CY, K_CW, K_RW, K_SL, K_N, K_PR, K_W = range(12)      # 대형+1(0 빈 칸), 병종, 골랐음, 명령(O_*), 줄 가운데 x·y(cm)·앞 방향, 줄 수, 간격 단계, 자리 수, 한 줄 인원, 줄 너비
O_NONE, O_LINE, O_CHARGE = range(3)
S_KO = 4410                               # 대형 d: S_KO + 4d = 적음(1), 이동 명령, 명령 위치 x·y. 따로 명령한 뒤 바뀌면 사용자가 부대 전체에 새로 명령한 것이다
S_BO = 4450                               # 대형 d: 붙잡은 줄(rtc_bh)에 기대하는 이동 명령 + 1(0 = 제자리 정지)
FL_KN, FL_KS = 256, 512                   # rtc_fl 비트: 따로 명령을 받은 묶음이 있음, 고른 병종이 있음
Z_K, Z_L, Z_R = 60, 70, 71                # rtc_ui_zone: 카드 k의 << 면 Z_K + k, 목록 바탕이면 Z_L, 목록 줄 i면 Z_R + i
Z_UP, Z_DN = 98, 99                       # rtc_kd_ui에 주는 휠(화면 구역이 아니다)
FAR = 1000                                # 가는 중이던 대형을 붙잡을 때: 목표가 이보다(cm) 멀면 목표 쪽으로 옮긴 자리에 세운다

NAMES = ['rtc_kd_find', 'rtc_kd_tidy', 'rtc_kd_sel', 'rtc_kd_unsel', 'rtc_kd_divs', 'rtc_kd_free', 'rtc_kd_place', 'rtc_kd_stand', 'rtc_kd_charge', 'rtc_kd_form', 'rtc_kd_click', 'rtc_kd_queue',
         'rtc_kd_tick', 'rtc_kd_watch', 'rtc_kd_names', 'rtc_kd_ui', 'rtc_kd_key']
TEXTS = [     # 2026-12-14(끝에만): 병종 목록과 병종별 명령
    ('k_open', '<'), ('k_close', '>'),
    ('k_head', '{reg1} {s1}   {reg2}명  {reg3}종'),
    ('k_men', '{reg5}명'), ('k_meno', '{reg5}명 {s6}'), ('k_wait', '{s6} +{reg4}'),
    ('k_dep', '배치함'),
    ('k_more', '{reg6}-{reg7} / {reg9}  다음   '), ('k_foot', '{s6}{s7}'),
    ('k_sel', '고른 병종:'), ('k_cat', '{s1}  {s5}'), ('k_num', '고른 병종: {reg1}종'),
    ('k_full', '전장 지휘: 따로 다루는 병종이 가득 찼습니다(16종까지). 부대 전체에 명령하면 비워집니다.'),
    ('k_moved', '전장 지휘: 고른 병종만 그 자리로 보냈습니다.'),
    ('k_dir', '전장 지휘: 고른 병종만 그 방향으로 세워 보냈습니다.'),
    ('k_put', '전장 지휘: 고른 병종만 그 자리에 배치했습니다.'),
    ('k_charge', '전장 지휘: 고른 병종만 돌격 (나머지는 제자리)'),
    ('k_stand', '전장 지휘: 고른 병종만 그 자리에 정지'),
    ('k_rows', '전장 지휘: 고른 병종만 {reg1}열 횡대'), ('k_closer', '전장 지휘: 고른 병종만 밀집'), ('k_spread', '전장 지휘: 고른 병종만 산개'),
    ('k_qadd', '전장 지휘: 고른 병종의 대기열에 더했습니다.'),
    ('k_fire', '전장 지휘: 사격 명령은 고른 병종이 속한 부대 전체에 내립니다.'),
    ('k_join_tip', '{reg1}번으로 합칩니다. 해당 부대의 개별 명령과 대기열이 해제됩니다.'),
    ('k_reset_tip', '이번 전투에서 나누거나 합친 부대를 처음 편성으로 되돌립니다.'),
    ('k_first', '{reg6}-{reg7} / {reg9}  처음   '), ('k_over', '{s6}목록 밖 {reg8}명'),
    ('k_active', '{reg3}종*'), ('k_checked', 'V  {s5}'),
    ('k_scope', '이동은 고른 병종만  /  사격은 소속 부대 전체  /  나누기는 한 병종씩  /  * 개별 명령'),
    ('k_all', '{reg1}개 부대 / {reg2}명'),
    ('k_part', '{reg1} {s1} ({reg3}/{reg2})'),
    ('k_part1', '{reg1} {s1} ({reg3}/{reg2}) (수동 사격)'),
    ('k_part2', '{reg1} {s1} ({reg3}/{reg2}) (자동 사격)'),
    ('k_single', '{reg4}번 / {s5} {reg2}명    개별 명령 {reg3}/16'),
    ('k_multi', '{reg4}번 / {reg1}묶음 / {reg2}명    개별 명령 {reg3}/16'),
    ('k_many', '{reg5}개 부대 / {reg1}묶음 / {reg2}명    개별 명령 {reg3}/16'),
    ('u_single', '전장 지휘: 병종 하나나 부대 카드 하나를 고르세요.'),
    ('u_hero', '전장 지휘: 동료는 따로 나눌 수 없습니다.'),
    ('u_ratio_ok', '나누기 / 증원 포함'), ('u_count_ok', '나누기 / 증원 제외'),
]


def flag(bit, t=':l99'):
    """rtc_fl에 이 비트가 서 있으면 통과."""
    return [f'store_and {t} rtc_fl {bit}', f'gt {t} 0']


def drop(bit):
    return [f'val_or rtc_fl {bit}', f'val_sub rtc_fl {bit}']


def rd(out, b, n, t=':l98'):
    """out = 묶음(첫 슬롯 b)의 n번째 값."""
    return [f'store_add {t} {b} {n}', f'agent_get_slot {out} :l9 {t}']


def wr(b, n, v, t=':l98'):
    return [f'store_add {t} {b} {n}', f'agent_set_slot :l9 {t} {v}']


def per_g(g, bit, *body):
    """묶음 0~KMAX-1을 도는 되풀이: g = 묶음, bit = 그 비트. 안에서 조건이 실패하면 다음 묶음으로."""
    return [f'assign {bit} 0', f'try_for_range {g} 0 {KMAX}', 'try_begin', f'eq {bit} 0', f'assign {bit} 1', ELSE, f'val_mul {bit} 2', 'end_try', *body, 'end_try']


def each_g(g, b, *body):
    """쓰는 묶음마다: g = 묶음, b = 첫 슬롯, :l97 = 대형."""
    return [f'try_for_range {g} 0 {KMAX}', *base(b, g, KB, KW), *rd(':l97', b, K_DIV), 'gt :l97 0', 'val_sub :l97 1', *body, 'end_try']


def member(R, a, team, d, trp):
    """a가 대형 d의 병종 trp이면 통과(플레이어·대역·도주 병사 제외). :l2~:l4를 쓴다."""
    return [*R.friend(a, team), f'eq :l3 {d}', f'!eq {a} :l9', f'!eq {a} rtc_dec', f'agent_slot_eq {a} {R.SLOT_ROUT} 0', f'agent_get_troop_id :l4 {a}', f'eq :l4 {trp}']


def picked(out):
    """out = 고른 묶음의 비트 묶음. :l90~:l99를 쓴다."""
    return [f'assign {out} 0', *per_g(':l90', ':l91', *base(':l92', ':l90', KB, KW), *rd(':l93', ':l92', K_DIV), 'gt :l93 0', *rd(':l93', ':l92', K_SEL), 'eq :l93 1', f'val_or {out} :l91')]


def only(mask, trp):
    """묶음 비트 mask가 하나뿐이면 통과, trp = 그 병종."""
    return ['assign :l88 0', *per_g(':l90', ':l91', f'store_and :l92 {mask} :l91', 'gt :l92 0', 'val_add :l88 1', *base(':l92', ':l90', KB, KW), *rd(trp, ':l92', K_TRP)), 'eq :l88 1']


def find(R):
    """reg0 = (인자 1 대형, 2 병종)의 묶음 번호, 없으면 -1. 인자 3은 0 조회, 1 추가, 2 교체다. 교체만 명령 없는 칸을 재사용한다. 새 묶음은 대형의 줄 수·간격을 받는다."""
    return ['store_script_param_1 :l0', 'store_script_param_2 :l1', 'store_script_param :l2 3', 'assign :l10 -1', 'assign :l11 -1',
            *iff(*ME, f'try_for_range :l12 0 {KMAX}', *base(':l13', ':l12', KB, KW), *rd(':l14', ':l13', K_DIV),
                 'try_begin', 'eq :l14 0', *iff('eq :l11 -1', 'assign :l11 :l12'), ELSE, *iff('eq :l2 2', 'eq :l11 -1', *rd(':l18', ':l13', K_ORD), 'eq :l18 0', 'assign :l11 :l12'),
                 'val_sub :l14 1', 'eq :l14 :l0', *rd(':l14', ':l13', K_TRP), 'eq :l14 :l1', 'assign :l10 :l12', 'end_try', 'end_try',
                 'eq :l10 -1', 'gt :l2 0', 'ge :l11 0', 'assign :l10 :l11', *base(':l13', ':l10', KB, KW),
                 f'store_add :l15 :l13 {KW}', 'try_for_range :l14 :l13 :l15', 'agent_set_slot :l9 :l14 0', 'end_try', 'store_add :l15 :l10 9', *R.q_base(':l14', ':l15'), 'agent_set_slot :l9 :l14 0',
                 'store_add :l14 :l0 1', *wr(':l13', K_DIV, ':l14'), *wr(':l13', K_TRP, ':l1'),
                 *chain(':l0', range(9), lambda k: [f'assign :l16 rtc_rw{k}', f'assign :l17 rtc_sl{k}']), *wr(':l13', K_RW, ':l16'), *wr(':l13', K_SL, ':l17')),
            'assign reg0 :l10']


def tidy(R):
    """고르지도 않았고 명령도 없는 묶음을 비우고, 깃발 둘(FL_KN, FL_KS)을 다시 정한다. reg0은 건드리지 않는다."""
    return iff(*ME, *drop(FL_KN), *drop(FL_KS),
               *each_g(':l10', ':l11', *rd(':l12', ':l11', K_SEL), *rd(':l13', ':l11', K_ORD),
                       *iff('eq :l12 1', f'val_or rtc_fl {FL_KS}'), *iff('gt :l13 0', f'val_or rtc_fl {FL_KN}'), 'eq :l12 0', 'eq :l13 0', *wr(':l11', K_DIV, 0)))


def unsel(R):
    """고른 병종을 모두 푼다(받은 명령은 그대로)."""
    return iff(*ME, *each_g(':l10', ':l11', *wr(':l11', K_SEL, 0)), 'call_script rtc_kd_tidy', 'assign rtc_selm -1', *put(UN.S_DIRTY, 1))


def select(R):
    """병종 고르기: 인자 1 = 팀, 2 = 대형, 3 = 병종, 4 = Ctrl(1 더하거나 빼기). 엔진의 듣는 대형은 모두 푼다."""
    return ['store_script_param_1 :l0', 'store_script_param_2 :l1', 'store_script_param :l2 3', 'store_script_param :l3 4',
            *iff(*ME, 'store_sub :l7 2 :l3', 'call_script rtc_kd_find :l1 :l2 :l7', 'assign :l4 reg0',
                 'try_begin', '!ge :l4 0', f'display_message {R.Q["k_full"]}',
                 ELSE, *iff('eq :l3 0', *each_g(':l10', ':l11', *wr(':l11', K_SEL, 0))),
                 *base(':l5', ':l4', KB, KW), *rd(':l6', ':l5', K_SEL), 'store_sub :l6 1 :l6', *wr(':l5', K_SEL, ':l6'),
                 'team_set_order_listener :l0 -1', 'call_script rtc_kd_tidy', 'assign rtc_selm -1', *put(UN.S_DIRTY, 1), 'end_try')]


def divs(R):
    """reg0 = 고른 병종이 속한 대형 묶음(비트 k = 대형 k)."""
    return ['assign :l0 0', *iff(*flag(FL_KS), *ME, *each_g(':l10', ':l11', *rd(':l12', ':l11', K_SEL), 'eq :l12 1', *SP.bit(':l13', ':l97', ':l14'), 'val_or :l0 :l13')), 'assign reg0 :l0']


def loose(R, a):
    """병사 a를 따로 받은 명령에서 푼다(줄 자리와 지정 목적지도)."""
    return [f'agent_set_slot {a} {SLOT_KG} 0', *iff(f'agent_get_slot :l96 {a} {R.SLOT_TK}', f'ge :l96 {TK0}', *SP.unline(R, a))]


def free(R):
    """부대 전체에 명령하기 바로 앞: 인자 1 = 대형 묶음. 그 대형 병종들이 따로 받은 명령과 대기열을 푼다. 돌격하는 병종 때문에 붙잡아 둔 나머지도 풀리게 한다(rtc_line_watch가 푼다)."""
    return ['store_script_param_1 :l0',
            *iff(*ME, *R.per_div(':l5', ':l6', 'store_and :l7 :l0 :l6', 'gt :l7 0', *[x for s, w in ((S_BO, 1), (S_KO, 4)) for x in (*base(':l7', ':l5', s, w), 'agent_set_slot :l9 :l7 0')]),
                 *flag(FL_KN), 'assign :l15 0',
                 *each_g(':l10', ':l11', *SP.bit(':l12', ':l97', ':l13'), 'store_and :l12 :l12 :l0', 'gt :l12 0', *rd(':l12', ':l11', K_ORD), 'gt :l12 0', 'assign :l15 1',
                         *wr(':l11', K_ORD, O_NONE), 'store_add :l13 :l10 9', *R.q_base(':l14', ':l13'), 'agent_set_slot :l9 :l14 0', 'store_add :l13 :l10 1',
                         'try_for_agents :l8', f'agent_slot_eq :l8 {SLOT_KG} :l13', *loose(R, ':l8'), 'end_try'),
                 'eq :l15 1', 'call_script rtc_kd_tidy', *put(UN.S_DIRTY, 1))]


def pop_off(R, team, d):
    """대형 d(지역 변수)의 PoP 대형을 끈다: 대형 전체에 자리를 주어 따로 명령한 병사까지 끌고 간다. 고수·정지 중이면 나머지는 서 있던 자리 그대로, 움직이는 명령이면 지정 목적지를 지워 명령을 따르게 한다."""
    return [f'team_get_movement_order :l95 {team} {d}',
            *[x for k, v in enumerate(R.PF_TYPES) for x in iff(f'eq {d} {k}', f'!eq {v} 0', f'assign {v} 0', f'!eq :l95 {R.ORD_HOLD}', f'!eq :l95 {R.ORD_STAND}', f'call_script formation_end {team} {k}')]]


def unwatch(d, t=':l94'):
    """대형 d의 지켜볼 명령을 다시 적게 한다."""
    return [*base(t, d, S_KO, 4), f'agent_set_slot :l9 {t} 0']


def place(R):
    """인자 1 = 팀, 2 = 병종 묶음들(비트), 3 = 앞 방향(도 x 100), 4 = 0 배치 중·1 전투 중·2 대기열에 쌓기, 위치 3 = 가운데 지면. reg0 = 옮긴 수(2면 rtc_q_push 결과 비트).
    rtc_dep_place와 같은 식으로 묶음마다 줄 세운다(번호 순서로 왼쪽부터, 사이 DIV_GAP). 엔진 명령은 내지 않는다: 병사마다 지정 목적지만 준다.
    :l2~:l4는 member가 쓰므로 인자를 두지 않는다."""
    R0, R1 = R.P_R0, R.P_R1
    head = [*base(':l14', ':l10', KB, KW), *rd(':l15', ':l14', K_DIV), 'gt :l15 0', 'val_sub :l15 1', *rd(':l16', ':l14', K_TRP)]
    count = per_g(':l10', ':l11', 'store_and :l12 :l1 :l11', 'gt :l12 0', *head, 'assign :l17 0',
                  'try_for_agents :l8', *member(R, ':l8', ':l0', ':l15', ':l16'), 'val_add :l17 1', 'end_try', *iff('!eq :l7 3', *wr(':l14', K_N, ':l17')), 'gt :l17 0',
                  *rd(':l18', ':l14', K_SL), f'val_mul :l18 {R.SP_STEP}', f'val_add :l18 {R.SP_X}', *rd(':l19', ':l14', K_RW),
                  'try_begin', 'gt :l19 0', 'store_add :l20 :l17 :l19', 'val_sub :l20 1', 'val_div :l20 :l19', ELSE, 'assign :l20 :l17', f'val_min :l20 {R.ROW_N}', 'end_try',
                  'store_sub :l21 :l20 1', 'val_mul :l21 :l18', *iff('!eq :l7 3', *wr(':l14', K_PR, ':l20'), *wr(':l14', K_W, ':l21')),
                  *iff('gt :l31 0', f'val_add :l30 {R.DIV_GAP}'), 'val_add :l30 :l21', 'val_add :l31 1',
                  *iff('eq :l7 3', f'store_add :l22 :l18 {R.SP_Y - R.SP_X}',
                       *R.MK.outline_group(':l17', ':l20', ':l21', ':l22', ':l30')))
    stand = ['try_begin', 'eq :l7 0', 'agent_get_horse :l26 :l8', 'try_begin', 'ge :l26 0', f'agent_set_position :l26 {R1}', ELSE, f'agent_set_position :l8 {R1}', 'end_try',
             f'agent_set_scripted_destination_no_attack :l8 {R1} 1', *R.dep_save(':l8', R1, ':l6'), f'agent_set_slot :l8 {R.SLOT_TK} 0',
             ELSE, 'agent_clear_scripted_mode :l8', f'agent_set_scripted_destination :l8 {R1} 1', *R.keep_slots(':l8', ':l27', R1, ':l26'), 'end_try']
    lay = per_g(':l10', ':l11', 'store_and :l12 :l1 :l11', 'gt :l12 0', *head, *rd(':l17', ':l14', K_N), 'gt :l17 0', *rd(':l20', ':l14', K_PR), *rd(':l21', ':l14', K_W),
                'store_div :l22 :l21 2', 'val_add :l22 :l32', f'copy_position {R1} {R0}', f'position_move_x {R1} :l22', f'position_get_x :l23 {R1}', f'position_get_y :l24 {R1}',
                'try_begin', 'eq :l7 2', 'store_add :l25 :l10 9', f'call_script rtc_q_push :l25 {R.Q_LINE} :l23 :l24 :l6', 'val_or :l33 reg0',
                ELSE, *wr(':l14', K_CX, ':l23'), *wr(':l14', K_CY, ':l24'), *wr(':l14', K_CW, ':l6'), *wr(':l14', K_ORD, O_LINE),
                *iff('eq :l7 1', *pop_off(R, ':l0', ':l15')), *unwatch(':l15'),
                *rd(':l18', ':l14', K_SL), f'val_mul :l18 {R.SP_STEP}', f'store_add :l19 :l18 {R.SP_Y}', f'val_add :l18 {R.SP_X}', f'store_add :l27 :l10 {TK0}', 'store_add :l28 :l10 1', 'assign :l29 0',
                'try_for_agents :l8', *member(R, ':l8', ':l0', ':l15', ':l16'),
                'store_mod :l22 :l29 :l20', 'val_mul :l22 :l18', 'val_add :l22 :l32', 'store_div :l23 :l29 :l20', 'val_mul :l23 :l19', 'val_mul :l23 -1',
                f'copy_position {R1} {R0}', f'position_move_x {R1} :l22', f'position_move_y {R1} :l23', f'position_set_z_to_ground_level {R1}', *stand,
                f'agent_set_slot :l8 {SLOT_KG} :l28', 'val_add :l29 1', f'agent_set_slot :l8 {R.SLOT_TN} :l29', f'agent_set_slot :l8 {R.SLOT_TP} :l20', 'val_add :l33 1', 'end_try', 'end_try',
                'val_add :l32 :l21', f'val_add :l32 {R.DIV_GAP}')
    return ['store_script_param_1 :l0', 'store_script_param_2 :l1', 'store_script_param :l6 3', 'store_script_param :l7 4', 'assign :l33 0',
            *iff(*ME, 'set_fixed_point_multiplier 100', f'init_position {R0}', f'position_copy_origin {R0} 3', f'position_rotate_z_floating {R0} :l6',
                 'assign :l30 0', 'assign :l31 0', *count, *iff('!eq :l7 3', 'store_div :l32 :l30 -2', *lay, *iff('!eq :l7 2', f'val_or rtc_fl {FL_KN}', *put(UN.S_DIRTY, 1)))),
            'assign reg0 :l33']


def here(R, sums=(':l22', ':l23', ':l24')):
    """P_PK = 병사 :l8의 자리, 합에 더한다."""
    n, x, y = sums
    return [f'agent_get_position {R.P_PK} :l8', f'position_get_x :l26 {R.P_PK}', f'val_add {x} :l26', f'position_get_y :l26 {R.P_PK}', f'val_add {y} :l26', f'val_add {n} 1']


def stand(R):
    """인자 1 = 팀, 2 = 병종 묶음들: 병사마다 지금 선 자리에 붙잡는다(전투 중). 대기열은 비운다."""
    return ['store_script_param_1 :l0', 'store_script_param_2 :l1',
            *iff(*ME, 'set_fixed_point_multiplier 100',
                 *per_g(':l10', ':l11', 'store_and :l12 :l1 :l11', 'gt :l12 0', *base(':l14', ':l10', KB, KW), *rd(':l15', ':l14', K_DIV), 'gt :l15 0', 'val_sub :l15 1', *rd(':l16', ':l14', K_TRP),
                        *pop_off(R, ':l0', ':l15'), *unwatch(':l15'), 'store_add :l13 :l10 9', *R.q_base(':l17', ':l13'), 'agent_set_slot :l9 :l17 0',
                        'assign :l22 0', 'assign :l23 0', 'assign :l24 0', f'store_add :l27 :l10 {TK0}', 'store_add :l28 :l10 1',
                        'try_for_agents :l8', *member(R, ':l8', ':l0', ':l15', ':l16'), *here(R),
                        'agent_clear_scripted_mode :l8', f'agent_set_scripted_destination :l8 {R.P_PK} 1', *R.keep_slots(':l8', ':l27', R.P_PK, ':l26'),
                        f'agent_set_slot :l8 {SLOT_KG} :l28', f'agent_set_slot :l8 {R.SLOT_TN} :l22', 'end_try',
                        'gt :l22 0', 'val_div :l23 :l22', 'val_div :l24 :l22', *rd(':l25', ':l14', K_ORD), *iff(f'!eq :l25 {O_LINE}', *wr(':l14', K_CW, 'rtc_yaw')),
                        *wr(':l14', K_CX, ':l23'), *wr(':l14', K_CY, ':l24'), *wr(':l14', K_ORD, O_LINE), *wr(':l14', K_N, ':l22'),
                        'assign :l25 :l22', f'val_min :l25 {R.ROW_N}', *wr(':l14', K_PR, ':l25')),
                 f'val_or rtc_fl {FL_KN}', *put(UN.S_DIRTY, 1))]


def charge(R):
    """인자 1 = 팀, 2 = 병종 묶음들: 그 병종만 돌격한다. 대형에 돌격을 내고, 따로 명령받지 않은 나머지는 지금 자리에(가던 중이면 가던 곳에) 붙잡는다.
    대형이 이미 통째로 돌격 중이면 따로 받은 명령만 푼다. 대형의 대기열은 비운다."""
    hold = [  # 나머지를 붙잡는다(이미 붙잡은 줄이면 그대로)
        *chain(':l15', range(9), lambda k: [f'store_and :l36 rtc_bh {1 << k}']),
        *iff('eq :l36 0', 'assign :l22 0', 'assign :l23 0', 'assign :l24 0', 'assign :l37 0', 'assign :l38 0',
             'try_for_agents :l8', *R.friend(':l8', ':l0'), 'eq :l3 :l15', '!eq :l8 :l9', f'agent_slot_eq :l8 {SLOT_KG} 0', *here(R), 'end_try',
             'gt :l22 0', 'val_div :l23 :l22', 'val_div :l24 :l22',
             *iff(f'eq :l35 {R.ORD_HOLD}', f'team_get_order_position {R.P_PK} :l0 :l15', f'position_get_x :l37 {R.P_PK}', f'position_get_y :l38 {R.P_PK}', 'val_sub :l37 :l23', 'val_sub :l38 :l24',
                  'assign :l39 :l37', 'val_abs :l39', 'assign :l40 :l38', 'val_abs :l40', 'val_add :l39 :l40', f'!gt :l39 {FAR}', 'assign :l37 0', 'assign :l38 0'),
             'assign :l41 0', 'assign :l42 :l22', f'val_min :l42 {R.ROW_N}', 'store_add :l43 :l15 1',
             'try_for_agents :l8', *R.friend(':l8', ':l0'), 'eq :l3 :l15', '!eq :l8 :l9', f'agent_slot_eq :l8 {SLOT_KG} 0', f'agent_slot_eq :l8 {R.SLOT_ROUT} 0',
             f'agent_get_position {R.P_PK} :l8', f'position_get_x :l26 {R.P_PK}', 'val_add :l26 :l37', f'init_position {R.P_R1}', f'position_set_x {R.P_R1} :l26', f'position_get_y :l26 {R.P_PK}', 'val_add :l26 :l38',
             f'position_set_y {R.P_R1} :l26', f'position_set_z_to_ground_level {R.P_R1}',
             'agent_clear_scripted_mode :l8', f'agent_set_scripted_destination :l8 {R.P_R1} 1', *R.keep_slots(':l8', ':l43', R.P_R1, ':l26'),
             'val_add :l41 1', f'agent_set_slot :l8 {R.SLOT_TN} :l41', f'agent_set_slot :l8 {R.SLOT_TP} :l42', 'end_try',
             'val_add :l23 :l37', 'val_add :l24 :l38',
             *chain(':l15', range(9), lambda k: [f'assign rtc_cx{k} :l23', f'assign rtc_cy{k} :l24', *iff(f'!eq rtc_pk{k} 1', f'assign rtc_cw{k} rtc_yaw'), f'assign rtc_pk{k} 1', f'val_add rtc_bh {1 << k}'])),
        *base(':l44', ':l15', S_BO, 1), f'agent_set_slot :l9 :l44 {R.ORD_CHARGE + 1}',
        'assign rtc_ofrm 3', *R.quiet(f'team_give_order :l0 :l15 {R.ORD_CHARGE}')]
    return ['store_script_param_1 :l0', 'store_script_param_2 :l1',
            *iff(*ME, 'set_fixed_point_multiplier 100',
                 *per_g(':l10', ':l11', 'store_and :l12 :l1 :l11', 'gt :l12 0', *base(':l14', ':l10', KB, KW), *rd(':l15', ':l14', K_DIV), 'gt :l15 0', 'val_sub :l15 1', *rd(':l16', ':l14', K_TRP),
                        'store_add :l13 :l10 9', *R.q_base(':l17', ':l13'), 'agent_set_slot :l9 :l17 0',
                        'team_get_movement_order :l35 :l0 :l15', *base(':l44', ':l15', S_BO, 1), 'agent_get_slot :l45 :l9 :l44',
                        'assign :l46 0', *iff(f'eq :l35 {R.ORD_CHARGE}', 'eq :l45 0', 'assign :l46 1'),      # 대형이 통째로 돌격 중
                        'store_add :l28 :l10 1', *iff('eq :l46 1', 'assign :l28 0'),
                        'try_for_agents :l8', *member(R, ':l8', ':l0', ':l15', ':l16'), f'agent_set_slot :l8 {SLOT_KG} :l28',
                        *[f'agent_set_slot :l8 {s} 0' for s in (R.SLOT_TK, R.SLOT_TN, R.SLOT_TP)], 'agent_clear_scripted_mode :l8', 'agent_force_rethink :l8', 'end_try',
                        'try_begin', 'eq :l46 1', *wr(':l14', K_ORD, O_NONE), ELSE, *wr(':l14', K_ORD, O_CHARGE),
                        *pop_off(R, ':l0', ':l15'), *unwatch(':l15'), *SP.bit(':l47', ':l15', ':l48'), 'call_script rtc_q_clear :l47',
                        '!eq :l45 ' + str(R.ORD_CHARGE + 1), *hold, 'end_try'),
                 'call_script rtc_kd_tidy', *put(UN.S_DIRTY, 1))]


def form(R):
    """대형 버튼·원본 대형 명령: 인자 1 = 팀, 2 = 원본 명령 번호. 고른 병종마다 줄 수·간격을 바꾸고, 그 병종만 다시 줄 세운다
    (줄 서 있으면 그 가운데·방향, 아니면 지금 평균 자리에서 배치 중이면 배치 기본 방향·전투 중이면 카메라 방향)."""
    return ['store_script_param_1 :l0', 'store_script_param_2 :l1', *iff(*ME, *picked(':l40'), 'set_fixed_point_multiplier 100', 'assign :l41 1', 'assign :l42 rtc_yaw',
            *iff('eq rtc_dep 2', 'assign :l41 0', 'assign :l42 rtc_dyw0'),
            *per_g(':l43', ':l44', 'store_and :l12 :l40 :l44', 'gt :l12 0', *base(':l14', ':l43', KB, KW), *rd(':l15', ':l14', K_DIV), 'val_sub :l15 1', *rd(':l16', ':l14', K_TRP),
                   *rd(':l17', ':l14', K_RW), *rd(':l18', ':l14', K_SL),
                   'try_begin', f'is_between :l1 {R.ORD_ROW1} {R.ORD_ROW1 + 5}', f'store_sub :l17 :l1 {R.ORD_ROW1 - 1}', ELSE, f'eq :l1 {R.ORD_CLOSER}', 'val_sub :l18 1', f'val_max :l18 {R.SL_LO}',
                   ELSE, f'eq :l1 {R.ORD_SPREAD}', 'val_add :l18 1', f'val_min :l18 {R.SL_HI}', 'end_try', *wr(':l14', K_RW, ':l17'), *wr(':l14', K_SL, ':l18'),
                   'assign :l22 0', *rd(':l19', ':l14', K_ORD),
                   'try_begin', f'eq :l19 {O_LINE}', *rd(':l23', ':l14', K_CX), *rd(':l24', ':l14', K_CY), *rd(':l42', ':l14', K_CW), 'assign :l22 1',
                   ELSE, 'assign :l23 0', 'assign :l24 0', 'try_for_agents :l8', *member(R, ':l8', ':l0', ':l15', ':l16'), *here(R), 'end_try', 'gt :l22 0', 'val_div :l23 :l22', 'val_div :l24 :l22', 'end_try',
                   'gt :l22 0', 'init_position 3', 'position_set_x 3 :l23', 'position_set_y 3 :l24', 'position_set_z_to_ground_level 3', 'call_script rtc_kd_place :l0 :l44 :l42 :l41',
                   'set_fixed_point_multiplier 100', 'assign :l42 rtc_yaw', *iff('eq rtc_dep 2', 'assign :l42 rtc_dyw0')),
            'try_begin', f'is_between :l1 {R.ORD_ROW1} {R.ORD_ROW1 + 5}', f'store_sub reg1 :l1 {R.ORD_ROW1 - 1}', f'display_message {R.Q["k_rows"]}',
            ELSE, f'eq :l1 {R.ORD_CLOSER}', f'display_message {R.Q["k_closer"]}', ELSE, f'display_message {R.Q["k_spread"]}', 'end_try')]


def queued(R, res, t):
    """방금 쌓은 결과(rtc_q_push의 비트를 모은 것)를 알리고 기다릴 것이 없으면 바로 시작한다."""
    return ['call_script rtc_kd_queue', *[x for b, q in ((R.Q_OK, 'k_qadd'), (R.Q_FULL, 'q_full'), (R.Q_LAST, 'q_last')) for x in iff(f'store_and {t} {res} {b}', f'gt {t} 0', f'display_message {R.Q[q]}')]]


def key(R):
    """돌격·정지 키(고른 병종이 있을 때): 인자 1 = 팀, 2 = 0 돌격, 1 정지. Shift를 누른 돌격은 대기열에 쌓는다."""
    return ['store_script_param_1 :l0', 'store_script_param_2 :l1', *iff(*ME, *picked(':l4'), 'gt :l4 0',
            'try_begin', 'eq :l1 1', 'call_script rtc_kd_stand :l0 :l4', f'display_message {R.Q["k_stand"]}',
            ELSE, *R.SHIFT, 'assign :l7 0', *per_g(':l10', ':l11', 'store_and :l12 :l4 :l11', 'gt :l12 0', 'store_add :l13 :l10 9', f'call_script rtc_q_push :l13 {R.Q_CHARGE} 0 0 0', 'val_or :l7 reg0'),
            *queued(R, ':l7', ':l8'),
            ELSE, 'call_script rtc_kd_charge :l0 :l4', f'display_message {R.Q["k_charge"]}', 'end_try')]


def click(R):
    """지면 클릭·끌기(rtc_click이 고른 병종이 있을 때 부른다): 인자 1 = 팀, 2 = 끌었음(1). 그냥 클릭이면 카메라가 보는 쪽이 앞이다."""
    push = ['call_script rtc_kd_place :l0 :l4 :l2 2', 'assign :l7 reg0', *queued(R, ':l7', ':l8')]
    return ['store_script_param_1 :l0', 'store_script_param_2 :l1', *iff(*ME, 'assign :l2 rtc_yaw', *iff('eq :l1 1', 'assign :l2 rtc_lyw'), *picked(':l4'),
            'gt :l4 0', *R.at_lg(3),
            'try_begin', 'eq rtc_dep 2', f'init_position {R.P_R0}', f'position_set_x {R.P_R0} rtc_dx', f'position_set_y {R.P_R0} rtc_dy', f'position_set_z {R.P_R0} rtc_lgz',
            f'get_distance_between_positions :l6 {R.P_R0} 3',
            'try_begin', '!gt :l6 rtc_dr', 'call_script rtc_kd_place :l0 :l4 :l2 0', *iff('gt reg0 0', f'display_message {R.Q["k_put"]}'),
            ELSE, 'store_div reg1 :l6 100', 'store_div reg2 rtc_dr 100', f'display_message {R.Q["dep_far"]}', 'end_try',
            ELSE, *R.SHIFT, *push,
            ELSE, 'call_script rtc_kd_place :l0 :l4 :l2 1', 'assign :l7 reg0',
            *per_g(':l10', ':l11', 'store_and :l12 :l4 :l11', 'gt :l12 0', *base(':l14', ':l10', KB, KW), *rd(':l15', ':l14', K_ORD), f'eq :l15 {O_LINE}',
                   *rd(':l16', ':l14', K_CX), *rd(':l17', ':l14', K_CY), 'store_add :l18 :l10 9', f'call_script rtc_q_set :l18 {R.Q_LINE} :l16 :l17 :l2'),
            'gt :l7 0', 'try_begin', 'eq :l1 1', f'display_message {R.Q["k_dir"]}', ELSE, f'display_message {R.Q["k_moved"]}', 'end_try', 'end_try')]


def queue(R):
    """Q_DT마다(배치 중 아님), 그리고 쌓은 직후: 병종 묶음마다 대기열의 0번 항목을 본다. 아직 내지 않았으면 내고, 도착했으면(병사의 평균 자리와 받은 줄 자리의 평균이 Q_LINE_NEAR 안) 다음으로 넘긴다."""
    QF, QH = R.QF, R.QHEAD
    run = ['store_add :l20 :l14 1', 'agent_set_slot :l9 :l20 1', *[x for n in range(4) for x in (f'store_add :l20 :l14 {QH + n}', f'agent_get_slot :l{21 + n} :l9 :l20')],
           'try_begin', f'eq :l21 {R.Q_CHARGE}', 'agent_set_slot :l9 :l14 0', 'call_script rtc_kd_charge :l0 :l11',
           ELSE, 'set_fixed_point_multiplier 100', 'init_position 3', 'position_set_x 3 :l22', 'position_set_y 3 :l23', 'position_set_z_to_ground_level 3', 'call_script rtc_kd_place :l0 :l11 :l24 1', 'end_try',
           'set_fixed_point_multiplier 100']
    shift = ['val_sub :l15 1', 'agent_set_slot :l9 :l14 :l15', f'store_mul :l25 :l15 {QF}', f'store_add :l26 :l14 {QH}', 'val_add :l25 :l26', 'try_for_range :l27 :l26 :l25',
             f'store_add :l28 :l27 {QF}', 'agent_get_slot :l29 :l9 :l28', 'agent_set_slot :l9 :l27 :l29', 'end_try', *run]
    return iff(*ME, 'agent_get_team :l0 :l9', 'set_fixed_point_multiplier 100',
               *per_g(':l10', ':l11', 'store_add :l13 :l10 9', *R.q_base(':l14', ':l13'), 'agent_get_slot :l15 :l9 :l14', 'gt :l15 0', *base(':l16', ':l10', KB, KW),
                      'store_add :l20 :l14 1', 'agent_get_slot :l17 :l9 :l20', *rd(':l18', ':l16', K_ORD),
                      'try_begin', *rd(':l19', ':l16', K_DIV), 'eq :l19 0', 'agent_set_slot :l9 :l14 0',
                      ELSE, 'eq :l17 0', *run,
                      ELSE, f'!eq :l18 {O_LINE}', 'agent_set_slot :l9 :l14 0',
                      ELSE, *[f'assign :l{n} 0' for n in range(30, 35)], f'store_add :l35 :l10 {TK0}',
                      'try_for_agents :l8', f'agent_slot_eq :l8 {R.SLOT_TK} :l35', 'agent_is_alive :l8', '!agent_is_routed :l8', f'agent_slot_eq :l8 {R.SLOT_ROUT} 0',
                      *here(R, (':l30', ':l31', ':l32')), f'agent_get_slot :l26 :l8 {R.SLOT_TX}', 'val_add :l33 :l26', f'agent_get_slot :l26 :l8 {R.SLOT_TY}', 'val_add :l34 :l26', 'end_try',
                      'try_begin', 'eq :l30 0', 'agent_set_slot :l9 :l14 0',
                      ELSE, 'val_sub :l33 :l31', 'val_sub :l34 :l32', 'val_div :l33 :l30', 'val_div :l34 :l30', f'init_position {R.P_R0}', f'init_position {R.P_R1}',
                      f'position_set_x {R.P_R1} :l33', f'position_set_y {R.P_R1} :l34', f'get_distance_between_positions :l36 {R.P_R0} {R.P_R1}', f'!gt :l36 {R.Q_LINE_NEAR}',
                      'try_begin', 'eq :l15 1', 'agent_set_slot :l9 :l14 0', ELSE, *shift, 'end_try', 'end_try', 'end_try'))


def tick(R):
    """KEEP_DT마다(배치 중 아님, 따로 명령받은 병종이 있을 때):
    - 그 대형의 이동 명령이 따로 명령한 뒤와 달라졌으면(원본 명령·명령 지도) 부대 전체에 새로 명령한 것이므로 푼다.
    - 묶음의 병사에게 줄 자리를 다시 준다(PoP 사수 AI 등이 지운 것 되살리기). 대형이 바뀐 병사는 푼다.
    - 새로 온 같은 병종(증원)을 줄 뒤에 세운다(돌격이면 함께 돌격). 병사가 없는 묶음은 지운다."""
    watch = R.per_div(':l5', ':l6', 'store_and :l7 :l20 :l6', 'gt :l7 0', *base(':l14', ':l5', S_KO, 4), 'agent_get_slot :l15 :l9 :l14', 'team_get_movement_order :l16 :l0 :l5',
                      f'team_get_order_position {R.P_PK} :l0 :l5', f'position_get_x :l17 {R.P_PK}', f'position_get_y :l18 {R.P_PK}',
                      'try_begin', 'eq :l15 0', *[x for n, v in enumerate((1, ':l16', ':l17', ':l18')) for x in wr(':l14', n, v)],
                      ELSE, *rd(':l19', ':l14', 1), 'assign :l21 0',
                      'try_begin', '!eq :l19 :l16', 'assign :l21 1',
                      ELSE, f'eq :l16 {R.ORD_HOLD}', *rd(':l22', ':l14', 2), *rd(':l23', ':l14', 3), 'val_sub :l22 :l17', 'val_sub :l23 :l18', 'val_abs :l22', 'val_abs :l23', 'val_add :l22 :l23',
                      f'gt :l22 {R.Q_EPS}', 'assign :l21 1', 'end_try',
                      'eq :l21 1', 'call_script rtc_kd_free :l6', 'end_try')
    keep = ['try_for_agents :l8', f'agent_get_slot :l24 :l8 {SLOT_KG}', 'gt :l24 0', 'agent_is_alive :l8', 'val_sub :l24 1', *base(':l11', ':l24', KB, KW), *rd(':l12', ':l11', K_DIV), 'val_sub :l12 1',
            'agent_get_division :l3 :l8', *rd(':l13', ':l11', K_ORD),
            'try_begin', '!or:eq :l3 :l12', 'eq :l13 0', *loose(R, ':l8'),
            ELSE, '!agent_is_routed :l8', f'agent_slot_eq :l8 {R.SLOT_ROUT} 0', *rd(':l25', ':l11', K_W), 'val_add :l25 1', *wr(':l11', K_W, ':l25'), f'eq :l13 {O_LINE}',
            f'agent_get_slot :l26 :l8 {R.SLOT_TN}', *rd(':l27', ':l11', K_N), 'val_max :l27 :l26', *wr(':l11', K_N, ':l27'),
            f'init_position {R.P_R1}', f'agent_get_slot :l26 :l8 {R.SLOT_TX}', f'position_set_x {R.P_R1} :l26', f'agent_get_slot :l26 :l8 {R.SLOT_TY}', f'position_set_y {R.P_R1} :l26',
            f'position_set_z_to_ground_level {R.P_R1}', f'agent_set_scripted_destination :l8 {R.P_R1} 1', 'end_try', 'end_try']
    join = ['try_for_agents :l8', f'agent_slot_eq :l8 {SLOT_KG} 0', *R.friend(':l8', ':l0'), '!eq :l8 :l9', '!eq :l8 rtc_dec', f'agent_slot_eq :l8 {R.SLOT_ROUT} 0', 'agent_get_troop_id :l4 :l8', 'assign :l28 -1',
            *each_g(':l10', ':l11', 'eq :l28 -1', 'eq :l97 :l3', *rd(':l12', ':l11', K_TRP), 'eq :l12 :l4', *rd(':l12', ':l11', K_ORD), 'gt :l12 0', 'assign :l28 :l10'),
            'ge :l28 0', *base(':l11', ':l28', KB, KW), *rd(':l13', ':l11', K_ORD), *rd(':l25', ':l11', K_W), 'val_add :l25 1', *wr(':l11', K_W, ':l25'),
            'store_add :l29 :l28 1', f'agent_set_slot :l8 {SLOT_KG} :l29', 'agent_clear_scripted_mode :l8', f'agent_set_slot :l8 {R.SLOT_TK} 0',
            f'eq :l13 {O_LINE}', *rd(':l30', ':l11', K_N), *rd(':l31', ':l11', K_PR), 'val_max :l31 1', *rd(':l32', ':l11', K_SL), f'val_mul :l32 {R.SP_STEP}', f'store_add :l33 :l32 {R.SP_Y}', f'val_add :l32 {R.SP_X}',
            'store_sub :l34 :l31 1', 'val_mul :l34 :l32', 'val_div :l34 2', 'store_mod :l35 :l30 :l31', 'val_mul :l35 :l32', 'val_sub :l35 :l34', 'store_div :l36 :l30 :l31', 'val_mul :l36 :l33', 'val_mul :l36 -1',
            *[x for n, o in ((K_CX, ':l37'), (K_CY, ':l38'), (K_CW, ':l39')) for x in rd(o, ':l11', n)],
            f'init_position {R.P_R1}', f'position_set_x {R.P_R1} :l37', f'position_set_y {R.P_R1} :l38', f'position_rotate_z_floating {R.P_R1} :l39', f'position_move_x {R.P_R1} :l35', f'position_move_y {R.P_R1} :l36',
            f'position_set_z_to_ground_level {R.P_R1}', f'agent_set_scripted_destination :l8 {R.P_R1} 1', f'store_add :l40 :l28 {TK0}', *R.keep_slots(':l8', ':l40', R.P_R1, ':l41'),
            'val_add :l30 1', *wr(':l11', K_N, ':l30'), f'agent_set_slot :l8 {R.SLOT_TN} :l30', f'agent_set_slot :l8 {R.SLOT_TP} :l31', 'end_try']
    return iff(*flag(FL_KN), *ME, 'agent_get_team :l0 :l9', 'set_fixed_point_multiplier 100', 'assign :l20 0',
               *each_g(':l10', ':l11', *rd(':l12', ':l11', K_ORD), 'gt :l12 0', *SP.bit(':l13', ':l97', ':l14'), 'val_or :l20 :l13'), *watch, *flag(FL_KN),
               *each_g(':l10', ':l11', *wr(':l11', K_N, 0), *wr(':l11', K_W, 0)), *keep, *join,      # K_W: 줄 세울 때만 쓰는 칸을 여기서는 병사 수로 쓴다
               *each_g(':l10', ':l11', *rd(':l12', ':l11', K_W), 'eq :l12 0', *wr(':l11', K_ORD, O_NONE)), 'call_script rtc_kd_tidy')


def watch(R):
    """매 프레임(고른 병종이 있을 때): 인자 1 = 팀. 대형을 골랐거나(숫자 키·카드·가운데 클릭) 그 병종의 병사가 다 없어졌으면 고르기를 푼다."""
    return ['store_script_param_1 :l0', *iff(*ME, *R.sel_mask(':l0', ':l1'),
            'try_begin', 'gt :l1 0', 'call_script rtc_kd_unsel',
            ELSE, 'eq rtc_mkf 0', 'assign :l2 0',
            *[f'agent_set_slot :l9 {UN.HD + k * UN.HW + UN.H_PICK} 0' for k in range(9)],
            *each_g(':l10', ':l11', *rd(':l12', ':l11', K_SEL), 'eq :l12 1', *rd(':l13', ':l11', K_TRP), 'assign :l14 0', *base(':l15', ':l97', UN.HD, UN.HW), 'agent_get_slot :l16 :l9 :l15',
                    *base(':l17', ':l97', UN.LS, 2 * UN.TMAX), 'try_for_range :l18 0 :l16', 'agent_get_slot :l19 :l9 :l17', 'val_add :l17 1', 'agent_get_slot :l20 :l9 :l17', 'val_add :l17 1',
                    'eq :l19 :l13', 'assign :l14 :l20', 'end_try',
                    f'val_add :l15 {UN.H_PICK}', 'agent_get_slot :l21 :l9 :l15', 'val_add :l21 :l14', 'agent_set_slot :l9 :l15 :l21',
                    'eq :l14 0', *wr(':l11', K_SEL, 0), 'assign :l2 1'),
            'eq :l2 1', 'call_script rtc_kd_tidy', 'assign rtc_selm -1', *put(UN.S_DIRTY, 1), 'end_try')]


def names(R):
    """watch가 모은 선택 인원과 명령 중인 칸까지 포함한 사용량을 적는다."""
    q = lambda k: R.Q[k]  # noqa: E731
    return iff(*ME, 'assign reg1 0', 'assign reg2 0', 'assign reg3 0', 'assign reg5 0',
               *each_g(':l10', ':l11', 'val_add reg3 1', *rd(':l12', ':l11', K_SEL), 'eq :l12 1', 'val_add reg1 1',
                       *rd(':l13', ':l11', K_TRP), 'store_add reg4 :l97 1'),
               'try_for_range :l14 0 9', *base(':l15', ':l14', UN.HD + UN.H_PICK, UN.HW),
               'agent_get_slot :l16 :l9 :l15', 'gt :l16 0', 'val_add reg2 :l16', 'val_add reg5 1', 'end_try',
               'try_begin', 'eq reg1 1', 'str_store_troop_name 5 :l13', f'str_store_string 1 {q("k_single")}',
               ELSE, 'gt reg5 1', f'str_store_string 1 {q("k_many")}', ELSE, f'str_store_string 1 {q("k_multi")}', 'end_try')


def ui(R):
    """목록의 조작: 인자 1 = 팀, 2 = 화면 구역(Z_K + k 병종 탭, Z_R + i 목록 줄, Z_UP·Z_DN 휠), 3 = Ctrl. 나누기 창과 목록은 한 번에 하나만 열린다."""
    return ['store_script_param_1 :l0', 'store_script_param_2 :l1', 'store_script_param :l2 3',
            *iff(*ME, *put(UN.S_DIRTY, 1), *get(':l3', UN.S_TIP), *get(':l6', UN.S_LTOP),
                 'try_begin', f'is_between :l1 {Z_K} {Z_K + 9}', f'store_sub :l4 :l1 {Z_K - 1}', *put(UN.S_LTOP, 0),
                 'try_begin', 'eq :l3 :l4', *put(UN.S_TIP, 0),
                 ELSE, 'store_sub :l5 :l4 1', *base(':l7', ':l5', UN.HD + UN.H_MEN, UN.HW), 'agent_get_slot :l7 :l9 :l7', 'gt :l7 0', *put(UN.S_TIP, ':l4'), *put(SP.S_W, 0), 'end_try',
                 ELSE, f'eq :l1 {Z_UP}', 'val_sub :l6 3', 'val_max :l6 0', *put(UN.S_LTOP, ':l6'), ELSE, f'eq :l1 {Z_DN}', 'val_add :l6 3', *put(UN.S_LTOP, ':l6'),      # 아래 끝은 목록을 그릴 때 자른다
                 ELSE, f'eq :l1 {Z_R + UN.ROWS}', f'val_add :l6 {UN.ROWS}', *put(UN.S_LTOP, ':l6'),      # 맨 아래 줄 클릭: 다음 쪽, 끝이면 처음으로(목록을 그릴 때 정한다)
                 ELSE, f'is_between :l1 {Z_R} {Z_R + UN.ROWS}', 'gt :l3 0', f'store_sub :l4 :l1 {Z_R - UN.S_LR}', 'agent_get_slot :l5 :l9 :l4', 'gt :l5 0', 'val_sub :l3 1', 'call_script rtc_kd_sel :l0 :l3 :l5 :l2', 'end_try')]


def scripts(R):
    return {'rtc_kd_find': find(R), 'rtc_kd_tidy': tidy(R), 'rtc_kd_sel': select(R), 'rtc_kd_unsel': unsel(R), 'rtc_kd_divs': divs(R), 'rtc_kd_free': free(R), 'rtc_kd_place': place(R), 'rtc_kd_stand': stand(R),
            'rtc_kd_charge': charge(R), 'rtc_kd_form': form(R), 'rtc_kd_click': click(R), 'rtc_kd_queue': queue(R), 'rtc_kd_tick': tick(R), 'rtc_kd_watch': watch(R), 'rtc_kd_names': names(R), 'rtc_kd_ui': ui(R), 'rtc_kd_key': key(R)}


def triggers(R):
    return [((R.KEEP_DT, '0.000000', '0.000000'), ['eq rtc_on 1', '!eq rtc_dep 2'], ['call_script rtc_kd_tick']),
            ((R.Q_DT, '0.000000', '0.000000'), ['eq rtc_on 1', '!eq rtc_dep 2'], iff(*flag(FL_KN), 'call_script rtc_kd_queue')),
            # 전투 정보(플레이어·말 초상화, 막대, 탄약)를 자유 카메라 동안 숨긴다. 엔진은 한 프레임에 전투 트리거 → 전투 정보 보이기·숨기기(show_hud를 봄) → 화면(prsnt)의 트리거 → 그리기 순서로 돈다.
            # show_hud가 0인 채 그리면 화면이 통째로 비므로 여기서 0으로 두고 같은 프레임의 자유 카메라 화면 run이 맨 앞에서 1로 되돌린다(그 run이 한 번은 돈 뒤부터: rtc_t0)
            (('0.000000', '0.000000', '0.000000'), ['eq rtc_on 1'], ['try_begin', 'eq rtc_cam 1', 'gt rtc_t0 1', f'is_presentation_active {R.CAM}', 'show_hud 0', ELSE, 'show_hud 1', 'end_try'])]
