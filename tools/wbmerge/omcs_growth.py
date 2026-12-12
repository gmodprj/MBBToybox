"""OMCS 성장(P33): 충성도, 전투 결과 → 경험·승리, 능력 성장, 승급·강등·자동 승급, 화면. docs/omcs/OMCS_14_GROWTH.md.
전투 결과는 두 곳에서 온다. 자동 전투는 game_event_simulate_battle에 세 번(시작, 피해 뒤, 승패), 플레이어 참가 전투는 encounter_init_variables와 승리·패배 메뉴.
군대 칸 38 = 이번 전투에서 무찌른 적 전투력, 39 = 전투 기록이 열려 있음(한 번만 정산), 41 = 장비 충성도를 준 날 + 1, 42 = 승급 조건을 알린 계급 + 1."""
import oso_patch as O
import omcs_core as C
import omcs_cmd as M
import omcs_army as A

ELSE, S1, S2, S3, C0, SH = C.ELSE, C.S1, C.S2, C.S3, C.C0, C.SH
fget, fset = C.fget, C.fset
C_AUTO, C_ACT, C_UPS, C_SUM = 14, 18, 19, 20          # 지휘관 칸: 자동 승급, 마지막 활동일, 오른 능력 수, 원인별 충성도 누계 20~31
A_DEST, A_OPEN, A_GDAY, A_TOLD = 38, 39, 41, 42
JOIN_SLOT = 901                                       # 파티 칸: 플레이어 전투에 합류한 시각 + 1
CAUSE = ['전투 승리', '공성 성공', '급여 지급', '급여와 유지비 미납', '장비 지원', '영지 배정', '승급', '강등', '군대 해산', '작전 실패', '방치 (30일)', '지휘관 숙소']
WIN, SIEGE, PAY, UNPAID, GEAR, FIEF, UP, DOWN, DISBAND, FAIL, IDLE, HOUSE = range(12)
LOYAL = [('win', 2, 1), ('siege', 5, 1), ('pay', 1, 1), ('unpaid', 5, -1), ('gear', 3, 1), ('fief', 10, 1), ('up', 8, 1), ('down', 15, -1), ('disband', 5, -1), ('fail', 3, -1), ('idle', 1, -1)]
NOLOG = (PAY, UNPAID, IDLE, HOUSE)
CONDS = [('day', '복무 일수', (30, 60, 90, 120), 3000), ('win', '전투 승리', (5, 12, 25, 40), 1000), ('exp', '지휘 경험', (500, 1500, 4000, 9000), 1000000), ('loyal', '충성도', (50, 60, 70, 80), 100), ('siege', '공성 성공', (0, 0, 1, 3), 100)]
NR = len(C.RANKS); PG = NR + 2
PARAMS = [*[(f'lo_{k}', v, 0, 100, f'충성도 {"+" if s > 0 else "-"}: {CAUSE[i]}', PG) for i, (k, v, s) in enumerate(LOYAL)], ('gw_div', 100, 1, 10000, '경험 1에 필요한 적 전투력', PG), ('gw_lose', 25, 0, 100, '패배와 중단의 경험 (%)', PG), ('gw_step', 500, 1, 100000, '능력이 하나 오르는 경험', PG),
          *[(f'rk_{k}{s}', v[s], 0, hi, f'{C.RANKS[s + 1]}: {lab}', PG + 1 + s // 2) for s in range(NR - 1) for k, lab, v, hi in CONDS]]
VARS = [f'omcs_c_{k}' for k, *_ in PARAMS] + ['omcs_bt_on', 'omcs_bt_a', 'omcs_bt_b', 'omcs_pb_open', 'omcs_pb_enemy', 'omcs_rk_page']
NDAYS = 30
HEAL = 10
UP_WHY = {1: '지금은 할 수 없습니다.', 2: '요새에서만 할 수 있습니다.', 3: '대기 중이거나 군대를 이끄는 지휘관만 할 수 있습니다.', 4: '더 높은 계급이 없습니다.', 5: '군사 본부 등급이 모자랍니다.', 6: '유지비 부족으로 시설 효과가 멈췄습니다.', 7: '승급 조건을 채우지 못했습니다.', 8: '군사 예산이 모자랍니다.', 9: '전투나 공성 중에는 할 수 없습니다.',
          10: '더 낮은 계급이 없습니다.', 11: '새 한도를 넘는 병력이 있어 군대를 요새로 불러야 합니다.'}


def params():
    return PARAMS


def scripts(src, sk):
    """sk: 스킬 이름 → 기호 번호."""
    B = {}; army_of, cmd_of, at, put, disp = A.army_of, A.cmd_of, A.at, A.put, A.disp
    # 충성도 <지휘관> <원인>. 0~100으로 자르고 실제로 바뀐 양을 원인별로 더한다
    B['omcs_loyal'] = ['store_script_param :l0 1', 'store_script_param :l1 2', *cmd_of(':l0', ':l2'), *fget(':l3', S1, ':l2', C.C_STATE), 'assign :l4 0', *[x for i, (k, _, s) in enumerate(LOYAL) for x in ('try_begin', f'eq :l1 {i}', f'store_mul :l4 omcs_c_lo_{k} {s}', 'end_try')], 'try_begin', f'eq :l1 {HOUSE}', 'store_mul :l4 oso_lv_quarters oso_c_quarters_loyal', 'end_try',
                       'try_begin', 'gt :l3 0', *fget(':l5', S1, ':l2', M.C_LOYAL), 'store_add :l6 :l5 :l4', 'val_clamp :l6 0 101', *fset(S1, ':l2', M.C_LOYAL, ':l6'), 'store_sub :l7 :l6 :l5', f'store_add :l8 :l2 {C_SUM}', 'val_add :l8 :l1', f'troop_get_slot :l9 {S1} :l8', 'val_add :l9 :l7', f'troop_set_slot {S1} :l8 :l9',
                       '!eq :l7 0', *[f'!eq :l1 {k}' for k in NOLOG], f'store_add :l10 {C0} :l0', A.log('cmd_loyal', ':l10', ':l6', ':l7'), 'end_try']
    B['omcs_gw_act'] = ['store_script_param_1 :l0', *cmd_of(':l0', ':l1'), 'store_current_day :l2', *fset(S1, ':l1', C_ACT, ':l2')]
    # 장비 구입: 한 주에 한 번만 충성도
    B['omcs_gw_gear'] = ['store_script_param_1 :l0', *army_of(':l0', ':l1'), *fget(':l2', S2, ':l1', A_GDAY), 'store_current_day :l3', 'assign :l4 1', 'try_begin', 'gt :l2 0', 'store_sub :l5 :l3 :l2', 'val_add :l5 1', '!ge :l5 7', 'assign :l4 0', 'end_try', 'try_begin', 'eq :l4 1', 'val_add :l3 1', *fset(S2, ':l1', A_GDAY, ':l3'), f'call_script omcs_loyal :l0 {GEAR}', 'end_try']
    # 경험 <지휘관> <양>: 구간마다 지도력·전술·훈련·길찾기·공성 가운데 10 미만인 하나를 +1
    SKS = [s for s, _, _ in M.SKILLS]
    B['omcs_exp'] = ['store_script_param :l0 1', 'store_script_param :l1 2', *cmd_of(':l0', ':l2'), f'store_add :l3 {C0} :l0', *fget(':l4', S1, ':l2', M.C_EXP), 'val_add :l4 :l1', 'val_min :l4 100000000', *fset(S1, ':l2', M.C_EXP, ':l4'), 'store_div :l5 :l4 omcs_c_gw_step', *fget(':l6', S1, ':l2', C_UPS),
                     'try_for_range :l7 0 10', '!ge :l6 :l5', 'val_add :l6 1', 'assign :l8 0', *[x for k, s in enumerate(SKS) for x in (f'store_skill_level :l{20 + k} {sk[s]} :l3', 'try_begin', f'!ge :l{20 + k} 10', 'val_add :l8 1', 'end_try')],
                     'gt :l8 0', 'store_random_in_range :l9 0 :l8', *[x for k, s in enumerate(SKS) for x in ('try_begin', f'!ge :l{20 + k} 10', 'try_begin', 'eq :l9 0', f'val_add :l{20 + k} 1', f'troop_set_skill :l3 {sk[s]} :l{20 + k}', 'str_store_troop_name 1 :l3', f'assign reg1 :l{20 + k}', f'str_store_string 2 qstr_omcs_gw_k{k}', f'display_message qstr_omcs_gw_up {A.MG}', 'end_try', 'val_sub :l9 1', 'end_try')], 'end_try', *fset(S1, ':l2', C_UPS, ':l6')]
    # ---- 전투
    sides = lambda body: [f'try_for_range :l20 0 {C.N_CMD}', *army_of(':l20', ':l21'), *fget(':l22', S2, ':l21', C.A_PARTY), 'gt :l22 0', 'party_is_active :l22', 'party_get_attached_to :l23 :l22', 'assign :l24 0', 'try_begin', 'eq :l22 :l0', 'assign :l24 1', ELSE, 'eq :l22 :l1', 'assign :l24 2', ELSE, 'ge :l23 0', 'try_begin', 'eq :l23 :l0', 'assign :l24 1', ELSE, 'eq :l23 :l1', 'assign :l24 2', 'end_try', 'end_try', 'gt :l24 0', *body, 'end_try']  # noqa: E731
    # 한 차례의 시작 <방어 쪽> <공격 쪽>: 우리 군대가 끼어 있으면 두 편의 전투력
    B['omcs_bt_see'] = ['store_script_param :l0 1', 'store_script_param :l1 2', 'assign omcs_bt_on 0', *sides(['val_add omcs_bt_on 1']), 'try_begin', 'gt omcs_bt_on 0', 'call_script oso_op_power p_collective_ally', 'assign omcs_bt_a reg0', 'call_script oso_op_power p_collective_enemy', 'assign omcs_bt_b reg0',
                        # 플레이어 전투가 끝난 뒤 엔진이 한쪽이 전멸한 채로 한 번 더 부른다(게임 내): 새 전투가 아니다
                        'assign :l2 0', 'try_begin', 'gt omcs_bt_a 0', 'gt omcs_bt_b 0', 'assign :l2 1', 'end_try', 'val_mul omcs_bt_on :l2', 'end_try']
    # 피해를 준 뒤: 줄어든 적 전투력을 우리 군대의 몫만큼
    B['omcs_bt_round'] = ['store_script_param :l0 1', 'store_script_param :l1 2', 'try_begin', 'gt omcs_bt_on 0', 'call_script oso_op_power p_collective_ally', 'assign :l2 reg0', 'call_script oso_op_power p_collective_enemy', 'assign :l3 reg0', 'store_sub :l4 omcs_bt_a :l2', 'store_sub :l5 omcs_bt_b :l3', 'val_max :l4 0', 'val_max :l5 0',
                          *sides(['call_script oso_op_power :l22', 'assign :l25 reg0', 'assign :l26 :l5', 'assign :l27 :l2', 'try_begin', 'eq :l24 2', 'assign :l26 :l4', 'assign :l27 :l3', 'end_try', 'val_max :l27 1', 'val_min :l25 :l27', 'val_mul :l26 :l25', 'val_div :l26 :l27', *fget(':l28', S2, ':l21', A_DEST), 'val_add :l28 :l26', *fset(S2, ':l21', A_DEST, ':l28'), *fset(S2, ':l21', A_OPEN, '1')]), 'end_try', 'assign omcs_bt_on 0']
    # 정산 <지휘관> <1 승리, 0 패배, 2 중단>: 기록이 열려 있을 때 한 번만
    B['omcs_bt_settle'] = ['store_script_param :l0 1', 'store_script_param :l1 2', *army_of(':l0', ':l2'), *cmd_of(':l0', ':l3'), *fget(':l4', S2, ':l2', A_OPEN), *fget(':l5', S2, ':l2', A_DEST), *fget(':l11', S1, ':l3', C.C_STATE), *fset(S2, ':l2', A_OPEN, '0'), *fset(S2, ':l2', A_DEST, '0'),
                           'assign :l12 :l5', 'try_begin', 'eq :l4 1', 'gt :l11 0', 'val_div :l5 omcs_c_gw_div', 'try_begin', '!eq :l1 1', 'val_mul :l5 omcs_c_gw_lose', 'val_div :l5 100', 'end_try', 'store_mul :l6 oso_lv_quarters oso_c_quarters_xpp', 'val_add :l6 100', 'val_mul :l5 :l6', 'val_div :l5 100', 'val_max :l5 0', 'try_begin', 'eq :l1 1', 'gt :l12 0', 'val_max :l5 1', 'end_try', 'call_script omcs_exp :l0 :l5', 'call_script omcs_gw_act :l0', *fget(':l7', S1, ':l3', M.C_WIN),
                           'try_begin', 'eq :l1 1', 'val_add :l7 1', *fset(S1, ':l3', M.C_WIN, ':l7'), f'call_script omcs_loyal :l0 {WIN}', ELSE, 'eq :l1 0', f'call_script omcs_loyal :l0 {FAIL}', 'end_try', 'end_try']
    # 승패 <이긴 쪽> <진 쪽>. 명령 없이 원본 AI로 함락한 영주는 공로도
    B['omcs_bt_end'] = ['store_script_param :l0 1', 'store_script_param :l1 2', 'assign :l2 0', 'try_begin', f'is_between :l1 {C.CENTERS[0]} {O.VILLAGE_FROM}', 'assign :l2 1', 'end_try', *sides(['try_begin', 'eq :l24 1', *fget(':l25', S2, ':l21', A_OPEN), 'call_script omcs_bt_settle :l20 1', 'try_begin', 'eq :l2 1', 'eq :l25 1', *fget(':l26', S2, ':l21', C.A_STATE), '!is_between :l26 6 8', 'call_script omcs_gw_siege :l20', 'end_try', ELSE, 'call_script omcs_bt_settle :l20 0', 'end_try'])]
    B['omcs_gw_siege'] = ['store_script_param_1 :l0', *cmd_of(':l0', ':l1'), *fget(':l2', S1, ':l1', M.C_SIEGE), 'val_add :l2 1', *fset(S1, ':l1', M.C_SIEGE, ':l2'), f'call_script omcs_loyal :l0 {SIEGE}']
    # 1시간마다: 승패 없이 끝난 전투. 군대가 없어졌으면 패배
    B['omcs_bt_tick'] = [f'try_for_range :l0 0 {C.N_CMD}', *army_of(':l0', ':l1'), *fget(':l2', S2, ':l1', A_OPEN), 'eq :l2 1', 'call_script omcs_army_ok :l0', 'assign :l3 reg0', 'assign :l4 reg1', 'try_begin', 'eq :l3 0', 'call_script omcs_bt_settle :l0 0', ELSE, 'call_script omcs_sg_battle :l4', '!gt reg0 0', 'call_script omcs_bt_settle :l0 2', 'end_try', 'end_try']
    # 플레이어 전투의 시작: 적 전투력을 적어 둔다
    B['omcs_pb_start'] = ['assign :l0 reg0', 'assign omcs_pb_open 1', 'call_script oso_op_power p_collective_enemy', 'assign omcs_pb_enemy reg0', 'assign reg0 :l0']
    # 플레이어 전투의 끝 <1 승리, 0 패배>: 합류한 군대(시각이 남은 것), 도운 부대와 그에 붙은 군대
    B['omcs_pb_end'] = ['store_script_param_1 :l0', 'try_begin', 'eq omcs_pb_open 1', 'assign omcs_pb_open 0', 'store_current_hours :l1', 'assign :l2 0', 'try_begin', 'eq :l0 0', 'gt g_enemy_party 0', 'party_is_active g_enemy_party', 'party_collect_attachments_to_party g_enemy_party p_collective_enemy', 'call_script oso_op_power p_collective_enemy', 'assign :l2 reg0', 'end_try', 'store_sub :l3 omcs_pb_enemy :l2', 'val_max :l3 0',
                        'call_script oso_op_power p_main_party', 'assign :l4 reg0', 'assign :l5 0', 'try_begin', 'gt g_ally_party 0', 'party_is_active g_ally_party', 'call_script oso_op_power g_ally_party', 'assign :l5 reg0', 'end_try',
                        # 두 번: 몫의 분모를 먼저 더하고, 나눠 준다
                        'val_add :l4 :l5', 'try_for_range :l6 0 2', f'try_for_range :l20 0 {C.N_CMD}', *army_of(':l20', ':l21'), *fget(':l22', S2, ':l21', C.A_PARTY), 'gt :l22 0', 'party_is_active :l22', f'party_get_slot :l23 :l22 {JOIN_SLOT}', 'assign :l24 0', 'try_begin', 'gt :l23 0', 'store_sub :l25 :l1 :l23', 'is_between :l25 -1 1', 'assign :l24 1', 'end_try',
                        'assign :l27 0', 'try_begin', 'gt g_ally_party 0', 'party_get_attached_to :l26 :l22', 'try_begin', 'eq :l22 g_ally_party', 'assign :l24 1', 'assign :l27 1', ELSE, 'eq :l26 g_ally_party', 'assign :l24 1', 'end_try', 'end_try', 'eq :l24 1', 'call_script oso_op_power :l22', 'assign :l28 reg0',
                        'try_begin', 'eq :l6 0', 'try_begin', 'eq :l27 0', 'val_add :l4 :l28', 'end_try', ELSE, 'val_max :l4 1', 'store_mul :l29 :l3 :l28', 'val_div :l29 :l4', *fget(':l30', S2, ':l21', A_DEST), 'val_add :l30 :l29', *fset(S2, ':l21', A_DEST, ':l30'), *fset(S2, ':l21', A_OPEN, '1'), f'party_set_slot :l22 {JOIN_SLOT} 0', 'call_script omcs_bt_settle :l20 :l0', 'end_try', 'end_try', 'end_try', 'end_try']
    # ---- 승급·강등
    # 조건 <지휘관> <번호> → reg0 지금, reg1 필요(다음 계급이 없으면 0)
    B['omcs_rk_cond'] = ['store_script_param :l0 1', 'store_script_param :l1 2', *cmd_of(':l0', ':l2'), *fget(':l3', S1, ':l2', C.C_RANK), 'assign :l4 0', 'assign :l5 0', 'try_begin', 'eq :l1 0', 'store_current_day :l4', *fget(':l6', S1, ':l2', M.C_DAY), 'val_sub :l4 :l6', *[x for k, c in enumerate((M.C_WIN, M.C_EXP, M.C_LOYAL, M.C_SIEGE), 1) for x in (ELSE, f'eq :l1 {k}', *fget(':l4', S1, ':l2', c))], 'end_try',
                         *[x for s in range(NR - 1) for j, (k, *_r) in enumerate(CONDS) for x in ('try_begin', f'eq :l3 {s}', f'eq :l1 {j}', f'assign :l5 omcs_c_rk_{k}{s}', 'end_try')], 'assign reg0 :l4', 'assign reg1 :l5']
    cost = lambda reg, d: [f'assign {d} 0', *[x for s in range(NR - 1) for x in ('try_begin', f'eq {reg} {s}', f'store_sub {d} omcs_c_r{s + 1}_cost omcs_c_r{s}_cost', f'val_max {d} 0', 'end_try')]]  # noqa: E731
    # 승급 검사 <지휘관> <1 자동> → reg0 사유, reg1 비용, reg2 채운 조건 수
    B['omcs_rk_check'] = ['store_script_param :l0 1', 'store_script_param :l1 2', 'assign :l2 0', *cmd_of(':l0', ':l3'), *fget(':l4', S1, ':l3', C.C_STATE), *fget(':l5', S1, ':l3', C.C_RANK), 'call_script omcs_avail', 'assign :l6 reg0', *cost(':l5', ':l7'), 'assign :l8 0', f'try_for_range :l9 0 {len(CONDS)}', 'call_script omcs_rk_cond :l0 :l9', 'ge reg0 reg1', 'val_add :l8 1', 'end_try',
                          'try_begin', '!eq :l6 0', 'assign :l2 1', ELSE, 'eq :l1 0', '!eq omcs_remote 0', 'assign :l2 2', ELSE, f'!is_between :l4 {C.CS_WAIT} {C.CS_PRISONER}', 'assign :l2 3', ELSE, f'ge :l5 {NR - 1}', 'assign :l2 4', ELSE, 'store_add :l10 :l5 1', '!gt oso_lv_warhq :l10', 'assign :l2 5', ELSE, '!eq oso_suspended 0', 'assign :l2 6', ELSE, f'!ge :l8 {len(CONDS)}', 'assign :l2 7', ELSE, '!ge omcs_budget :l7', 'assign :l2 8', 'end_try', 'assign reg0 :l2', 'assign reg1 :l7', 'assign reg2 :l8']
    # 능력치 <지휘관> <새 계급>: 낮추지 않는다. 지휘 능력은 +1(최대 10), 나머지는 계급의 값 이상
    B['omcs_rk_stats'] = ['store_script_param :l0 1', 'store_script_param :l1 2', f'store_add :l2 {C0} :l0', 'assign :l3 1', *disp(':l1', NR, lambda i: [f'assign :l3 omcs_c_r{i}_level']), 'try_for_range :l4 0 3000', 'store_character_level :l5 :l2', '!ge :l5 :l3', 'troop_get_xp :l6 :l2', 'val_div :l6 50', 'val_max :l6 200', 'add_xp_to_troop :l6 :l2', 'end_try',
                          *[x for a, (b, g) in enumerate(M.ATTR) for x in (f'store_mul :l7 :l1 {g}', f'val_add :l7 {b}', f'store_attribute_level :l8 :l2 {a}', 'val_max :l7 :l8', f'troop_set_attribute :l2 {a} :l7')], *[x for p in range(M.N_PROF) for x in (f'store_mul :l7 :l1 {M.PROF[1]}', f'val_add :l7 {M.PROF[0]}', f'store_proficiency_level :l8 :l2 {p}', 'val_max :l7 :l8', f'troop_set_proficiency :l2 {p} :l7')],
                          *[x for s in SKS for x in (f'store_skill_level :l7 {sk[s]} :l2', 'val_add :l7 1', 'val_min :l7 10', f'troop_set_skill :l2 {sk[s]} :l7')], *[x for s, b, g in M.SKILLS2 for x in (f'store_mul :l7 :l1 {g}', f'val_add :l7 {b}', 'val_min :l7 10', f'store_skill_level :l8 {sk[s]} :l2', 'val_max :l7 :l8', f'troop_set_skill :l2 {sk[s]} :l7')], 'troop_set_attribute_points :l2 0', 'troop_set_skill_points :l2 0', 'troop_set_proficiency_points :l2 0']
    B['omcs_rk_up'] = ['store_script_param :l0 1', 'store_script_param :l1 2', 'call_script omcs_rk_check :l0 :l1', 'assign :l2 reg0', 'assign :l3 reg1', 'try_begin', 'eq :l2 0', *cmd_of(':l0', ':l4'), *army_of(':l0', ':l9'), *fget(':l5', S1, ':l4', C.C_RANK), 'val_add :l5 1', 'val_sub omcs_budget :l3', 'val_add omcs_wk_out :l3', *fset(S1, ':l4', C.C_RANK, ':l5'), *fset(S2, ':l9', A_TOLD, '0'), 'call_script omcs_rk_stats :l0 :l5', f'call_script omcs_loyal :l0 {UP}', f'store_add :l6 {C0} :l0', A.log('cmd_rank', ':l6', 1, ':l3'), 'call_script omcs_names :l0', 'assign reg1 :l3', *O.paid_msg(':l3', 'omcs_gw_rank', A.MG), 'end_try', 'assign reg0 :l2']
    # 강등 검사 <지휘관> → reg0 사유, reg1 새 한도, reg2 넘는 병력
    B['omcs_dn_check'] = ['store_script_param_1 :l0', 'assign :l1 0', *cmd_of(':l0', ':l2'), *fget(':l3', S1, ':l2', C.C_STATE), *fget(':l4', S1, ':l2', C.C_RANK), 'call_script omcs_avail', 'assign :l5 reg0', 'assign :l6 0', 'assign :l7 0', 'assign :l8 1', 'assign :l9 0', 'assign :l11 0',
                          'try_begin', 'gt :l4 0', 'store_sub :l10 :l4 1', 'call_script omcs_rank_info :l10', 'assign :l6 reg2', 'end_try', 'call_script omcs_army_ok :l0', 'assign :l12 reg1', 'try_begin', 'eq reg0 1', 'party_get_num_companions :l7 :l12', 'val_sub :l7 1', 'val_sub :l7 :l6', 'val_max :l7 0', 'call_script omcs_at_home :l12', 'assign :l8 reg0', 'call_script omcs_sg_battle :l12', 'try_begin', 'gt reg0 0', 'assign :l9 1', 'end_try', 'end_try',
                          *army_of(':l0', ':l13'), *fget(':l14', S2, ':l13', C.A_STATE), 'try_begin', 'is_between :l14 6 8', 'assign :l9 1', 'end_try',
                          'try_begin', '!eq :l5 0', 'assign :l1 1', ELSE, '!eq omcs_remote 0', 'assign :l1 2', ELSE, f'!is_between :l3 {C.CS_WAIT} {C.CS_PRISONER}', 'assign :l1 3', ELSE, '!gt :l4 0', 'assign :l1 10', ELSE, 'eq :l9 1', 'assign :l1 9', ELSE, 'gt :l7 0', 'eq :l8 0', 'assign :l1 11', 'end_try', 'assign reg0 :l1', 'assign reg1 :l6', 'assign reg2 :l7']
    # 강등 <지휘관>: 넘는 병력을 먼저 요새로(레벨 낮은 병종부터), 목표 병력과 정예 비율을 새 계급에 맞춘다 → reg0 사유, reg1 돌려보낸 수
    B['omcs_rk_down'] = ['store_script_param_1 :l0', 'call_script omcs_dn_check :l0', 'assign :l1 reg0', 'assign :l2 reg1', 'assign :l3 reg2', 'assign :l4 0', 'try_begin', 'eq :l1 0', 'call_script omcs_army_ok :l0', 'assign :l5 reg0', 'assign :l6 reg1',
                         'try_begin', 'eq :l5 1', 'try_for_range :l7 0 64', 'gt :l3 0', 'assign :l8 -1', 'assign :l9 1000', 'party_get_num_companion_stacks :l10 :l6', 'try_for_range :l11 0 :l10', 'party_stack_get_troop_id :l12 :l6 :l11', '!troop_is_hero :l12', 'store_character_level :l13 :l12', 'gt :l9 :l13', 'assign :l9 :l13', 'assign :l8 :l12', 'end_try', 'ge :l8 0', f'call_script omcs_move :l6 {SH} :l8 :l3', 'val_sub :l3 reg0', 'val_add :l4 reg0', 'end_try', 'end_try',
                         *cmd_of(':l0', ':l14'), *army_of(':l0', ':l15'), *fget(':l16', S1, ':l14', C.C_RANK), 'val_sub :l16 1', *fset(S1, ':l14', C.C_RANK, ':l16'), *fset(S2, ':l15', A_TOLD, '0'), *fget(':l17', S2, ':l15', A.A_TARGET_N), 'val_min :l17 :l2', *fset(S2, ':l15', A.A_TARGET_N, ':l17'), 'call_script omcs_rank_info :l16', 'assign :l18 reg4', 'assign :l19 reg5', 'val_add :l19 1', *fget(':l20', S2, ':l15', A.A_ELITE), 'val_clamp :l20 :l18 :l19', *fset(S2, ':l15', A.A_ELITE, ':l20'),
                         f'call_script omcs_loyal :l0 {DOWN}', f'store_add :l21 {C0} :l0', A.log('cmd_rank', ':l21', 0, ':l4'), 'call_script omcs_names :l0', 'assign reg1 :l4', f'display_message qstr_omcs_gw_down {O.NOTE_BAD}', 'end_try', 'assign reg0 :l1', 'assign reg1 :l4']
    # 부상 회복(P34): 엔진은 부대 밖 영웅의 체력을 되돌리지 않아 군대를 잃은 지휘관이 영영 부상으로 남았다(게임 내 60일). 하루 HEAL%, 부상이 풀리면 알림
    B['omcs_heal'] = [f'try_for_range :l0 0 {C.N_CMD}', *cmd_of(':l0', ':l1'), *fget(':l2', S1, ':l1', C.C_STATE), f'eq :l2 {C.CS_WOUNDED}', f'store_add :l3 {C0} :l0', 'store_troop_health :l4 :l3 0', f'val_add :l4 {HEAL}', 'troop_set_health :l3 :l4', '!troop_is_wounded :l3', 'call_script omcs_names :l0', f'display_message qstr_omcs_gw_heal {A.MG}', 'end_try']
    # 하루에 한 번: 방치, 승급 알림과 자동 승급
    B['omcs_gw_daily'] = ['try_begin', 'call_script omcs_avail', 'eq reg0 0', 'store_current_day :l0', f'try_for_range :l1 0 {C.N_CMD}', *cmd_of(':l1', ':l2'), *army_of(':l1', ':l3'), *fget(':l4', S1, ':l2', C.C_STATE), f'is_between :l4 {C.CS_WAIT} {C.CS_PRISONER}', *fget(':l5', S1, ':l2', C.C_LORD), *fget(':l6', S1, ':l2', C_ACT),
                          'try_begin', 'eq :l6 0', *fset(S1, ':l2', C_ACT, ':l0'), ELSE, '!eq :l5 1', 'store_sub :l7 :l0 :l6', f'ge :l7 {NDAYS}', f'call_script omcs_loyal :l1 {IDLE}', *fset(S1, ':l2', C_ACT, ':l0'), 'end_try',
                          *fget(':l8', S1, ':l2', C_AUTO), 'gt :l8 0', 'call_script omcs_rk_check :l1 1', 'eq reg0 0', 'try_begin', 'eq :l8 2', 'call_script omcs_rk_up :l1 1', ELSE, *fget(':l9', S2, ':l3', A_TOLD), *fget(':l10', S1, ':l2', C.C_RANK), 'val_add :l10 1', '!eq :l9 :l10', *fset(S2, ':l3', A_TOLD, ':l10'), 'call_script omcs_names :l1', f'display_message qstr_omcs_gw_can {A.MG}', 'end_try', 'end_try', 'end_try']
    return B


NAMES = ['omcs_loyal', 'omcs_gw_act', 'omcs_gw_gear', 'omcs_exp', 'omcs_bt_see', 'omcs_bt_round', 'omcs_bt_settle', 'omcs_bt_end', 'omcs_gw_siege', 'omcs_bt_tick', 'omcs_pb_start', 'omcs_pb_end', 'omcs_rk_cond', 'omcs_rk_check', 'omcs_rk_stats', 'omcs_rk_up', 'omcs_dn_check', 'omcs_rk_down', 'omcs_gw_daily', 'omcs_heal']
TEXTS = [('gw_heal', '{s1}: 부상에서 회복했습니다. 군대를 다시 편성할 수 있습니다.'), ('gw_up', '{s1}: {s2} 능력이 {reg1}이 되었습니다.'), ('gw_rank', '{s1}: {s2}(으)로 승급했습니다. (군사 예산 -{reg1} 디나르)'), ('gw_down', '{s1}: {s2}(으)로 강등했습니다. (병력 {reg1}명은 요새로)'), ('gw_can', '{s1} ({s2}): 승급 조건을 채웠습니다.'), *[(f'gw_k{k}', s) for k, s in enumerate(['지도력', '전술', '훈련', '길찾기', '공성'])],
         ('cfg_gw', '성장'), ('cfg_rk1', '승급 조건 (기사대장, 고위기사)'), ('cfg_rk2', '승급 조건 (군단장, 총사령관)')]


# ---- 원본 훅
SIM, INIT = 'game_event_simulate_battle', 'encounter_init_variables'
HOOKS, MENUS = [SIM, INIT], {'menu_total_victory': 1, 'menu_total_defeat': 0}


def sim_hook(ops, sym_of, asm):
    S = [sym_of(o) for o in ops]
    one = lambda x: S.index(x) if S.count(x) == 1 else (_ for _ in ()).throw(O.PortError(f'{SIM}: {x} {S.count(x)}곳'))  # noqa: E731
    a = S.index('party_collect_attachments_to_party :l1 p_collective_enemy'); r = one('assign :l19 reg0'); e = one('call_script get_nonempty_party_in_group :l21') - 2
    if S[a - 1] != 'party_collect_attachments_to_party :l0 p_collective_ally' or S[r - 1] != 'call_script party_count_fit_for_battle p_collective_ally 0' or S[e:e + 2] != ['try_begin', 'ge :l21 0'] or not a < r < e:
        raise O.PortError(f'{SIM} 구조')
    return ops[:a + 1] + asm(['call_script omcs_bt_see :l0 :l1'], SIM) + ops[a + 1:r + 1] + asm(['call_script omcs_bt_round :l0 :l1'], SIM) + ops[r + 1:e] + asm(['try_begin', 'ge :l21 0', 'call_script omcs_bt_end :l21 :l22', 'end_try'], SIM) + ops[e:]


def join_hook(ops, sym_of, asm):
    """전투 참가: 아군으로 합류한 부대에 시각을 적는다(P28 훅을 넣은 뒤의 연산에)."""
    S = [sym_of(o) for o in ops]; i = S.index('party_quick_attach_to_current_battle :l2 0')
    if S.count('party_quick_attach_to_current_battle :l2 0') != 1:
        raise O.PortError('전투 합류 구조')
    return ops[:i + 1] + asm(['store_current_hours :l91', 'val_add :l91 1', f'party_set_slot :l2 {JOIN_SLOT} :l91'], 'join') + ops[i + 1:]


# ---- 화면
RANK, LOYAL_P = 'prsnt_omcs_rank', 'prsnt_omcs_loyal'
NEW_PRSNT = [RANK, LOYAL_P]
UK, UL, CF_UP, CF_DOWN = 1840, 1870, 36, 37
AUTO = ['끔', '승인 후', '자동']
UTEXTS = [('rk_title', '계급 관리'), ('rk_now', '현재 계급: {s2}'), ('rk_next', '다음 계급: {s1}, 승급 비용 {reg1} 디나르'), ('rk_top', '가장 높은 계급입니다.'), *[(f'rk_c{j}', lab + ' {reg1}/{reg2}: {s1}') for j, (_, lab, *_r) in enumerate(CONDS)], ('rk_ok', '충족'), ('rk_no', '부족'), ('rk_hq', '군사 본부 {reg1}등급 필요 (현재 {reg2}등급): {s1}'), ('rk_bud', '군사 예산 {reg1} 디나르: {s1}'),
          ('rk_auto', '자동 승급: {s1}'), *[(f'rk_a{i}', s) for i, s in enumerate(AUTO)], ('rk_anote', '승인 후: 조건을 채우면 알립니다.^자동: 군사 예산에서 바로 승급합니다.'), ('rk_up', '승급'), ('rk_dn', '강등'), ('rk_back', '뒤로'), ('rk_cf1', '{s1}: {s2}(으)로 승급합니다.^군사 예산 {reg1} -> {reg2} 디나르'), ('rk_cf2', '{s1}: {s2}(으)로 강등합니다. 승급 비용은 돌려받지 않습니다.^병력 한도 {reg1}명, 넘는 {reg2}명은 요새로 갑니다.^충성도가 {reg3} 내려갑니다.'), ('rk_fit', '승급할 수 있습니다.'), *[(f'rkw_{k}', v) for k, v in UP_WHY.items()],
          ('ly_title', '충성도 정보'), ('ly_now', '충성도 {reg1} ({s1})'), ('ly_exp', '지휘 경험 {reg1}, 승리 {reg2}회, 공성 {reg3}회, 오른 능력 {reg4}개'), ('ly_act', '마지막 명령이나 전투: {reg1}일 전'), ('ly_head', '모집한 뒤 원인별로 바뀐 충성도'), *[(f'ly_c{i}', s + ': {reg1}') for i, s in enumerate(CAUSE)], ('ly_note', '충성도는 승급 조건에만 쓰이고 명령 수행에는 영향이 없습니다.'), ('ly_back', '뒤로')]
O.TEXT_OF.update({f'omcs_{k}': v for k, v in UTEXTS})


def presentations(mesh, place, text, keep, detail, lst):
    reset, _, tbutton, gbutton, panel, on, ptext = O.ui_kit(mesh, text, place, keep)
    ok_s, cancel_s = O.CONFIRM_SLOTS; i_ = 'omcs_sel'; out = {}; me = f'start_presentation {RANK}'; back = [f'start_presentation {detail}']
    head = ['presentation_set_duration 999999', 'set_fixed_point_multiplier 1000', 'call_script omcs_avail', 'try_begin', '!eq reg0 0', 'presentation_set_duration 0', 'end_try', 'call_script omcs_validate', f'val_clamp {i_} 0 {C.N_CMD}', *C.addr(':l7', i_, C.CB, C.CW), *fget(':l9', S1, ':l7', C.C_STATE), *fget(':l11', S1, ':l7', C.C_RANK), 'try_begin', 'eq :l9 0', f'start_presentation {lst}', 'end_try', f'store_add :l12 {C0} {i_}']
    rname = lambda reg, s: [x for i in range(NR) for x in ('try_begin', f'eq {reg} {i}', f'str_store_string {s} qstr_oso_rank_{i}', 'end_try')]  # noqa: E731
    lack = ['try_begin', 'eq :l25 0', *O.color(O.RED), ELSE, *O.color(O.GREEN), 'end_try']
    yes = lambda cond: ['assign :l25 0', 'str_store_string 1 qstr_oso_omcs_rk_no', 'try_begin', cond, 'assign :l25 1', 'str_store_string 1 qstr_oso_omcs_rk_ok', 'end_try']  # noqa: E731
    st = UK + 4
    why = lambda reg: [x for k in UP_WHY for x in ('try_begin', f'eq {reg} {k}', f'troop_get_slot :l5 {O.STORE} {st}', f'overlay_set_text :l5 qstr_oso_omcs_rkw_{k}', 'end_try')]  # noqa: E731
    ld = [*head, *reset([UK + k for k in range(5)] + [ok_s, cancel_s]), *O.frame(mesh, place, 'promote', foot=True), 'try_begin', 'gt :l9 0', 'eq oso_confirm 0',
          *O.card(mesh, place, 50, 452, 430, 216), *O.rule(mesh, place, 66, 548, 398),
          *O.card(mesh, place, 50, 240, 430, 198), *O.card(mesh, place, 495, 240, 455, 428),
          *O.icon(mesh, place, 'remove', 57, 27, 36, O.RED), *O.icon(mesh, place, 'promote', 372, 27, 36),      # DSN-33: 강등(위험 버튼)의 아이콘은 붉은색
          *text('omcs_rk_title', 500, 690, O.TF_CENTER | O.TF_OUTLINE), f'call_script omcs_names {i_}', *text('omcs_am_cmd', 66, 628), f'call_script omcs_names {i_}', *text('omcs_rk_now', 66, 580), f'call_script omcs_rk_check {i_} 0', 'assign :l13 reg0', 'assign :l14 reg1',
          'try_begin', f'ge :l11 {NR - 1}', *text('omcs_rk_top', 66, 496), ELSE, 'store_add :l15 :l11 1', *rname(':l15', 1), 'assign reg1 :l14', *text('omcs_rk_next', 66, 496)]
    for j in range(len(CONDS)):
        ld += [f'call_script omcs_rk_cond {i_} {j}', 'assign :l16 reg0', 'assign :l17 reg1', *yes('ge :l16 :l17'), 'assign reg1 :l16', 'assign reg2 :l17', *text(f'omcs_rk_c{j}', 515, 616 - 52 * j), *lack]
    ld += ['store_add :l18 :l11 2', *yes('ge oso_lv_warhq :l18'), 'assign reg1 :l18', 'assign reg2 oso_lv_warhq', *text('omcs_rk_hq', 515, 356), *lack, *yes('ge omcs_budget :l14'), 'assign reg1 omcs_budget', *text('omcs_rk_bud', 515, 304), *lack, 'end_try',
           *fget(':l19', S1, ':l7', C_AUTO), 'val_clamp :l19 0 3', *[x for i in range(3) for x in ('try_begin', f'eq :l19 {i}', f'str_store_string 1 qstr_oso_omcs_rk_a{i}', 'end_try')], *text('omcs_rk_auto', 66, 388), *tbutton('omcs_ls_next', 280, 388, UK + 3, 96), *text('omcs_rk_anote', 66, 320), *O.size(850), *O.color(O.MUTED),
           'str_store_string 1 qstr_oso_omcs_rk_fit', *[x for k in UP_WHY for x in ('try_begin', f'eq :l13 {k}', f'str_store_string 1 qstr_oso_omcs_rkw_{k}', 'end_try')], 'create_text_overlay reg20 1 16', *place(500, 200), *O.size(900), *keep(st),
           *gbutton('omcs_rk_dn', 175, 24, UK + 1, 170, 42), *O.color(0xA01818), *gbutton('omcs_rk_up', 500, 24, UK, 190, 42), *gbutton('omcs_rk_back', 845, 24, UK + 2, 170, 42),
           ELSE, 'gt :l9 0', 'try_begin', f'eq oso_confirm {CF_UP}', f'call_script omcs_rk_check {i_} 0', 'assign :l14 reg1', 'str_store_troop_name 1 :l12', 'store_add :l15 :l11 1', *rname(':l15', 2), 'assign reg1 omcs_budget', 'store_sub reg2 omcs_budget :l14', *panel(ptext('omcs_rk_cf1')), ELSE, f'call_script omcs_dn_check {i_}', 'assign :l14 reg1', 'assign :l16 reg2', 'str_store_troop_name 1 :l12', 'store_sub :l15 :l11 1', *rname(':l15', 2), 'assign reg1 :l14', 'assign reg2 :l16', 'assign reg3 omcs_c_lo_down', *panel(ptext('omcs_rk_cf2')), 'end_try', 'end_try']
    ask = lambda scr, c: ['!eq :l2 -1', *scr, 'assign :l6 reg0', 'try_begin', 'eq :l6 0', f'assign oso_confirm {c}', me, ELSE, *why(':l6'), 'end_try']  # noqa: E731
    ev = ['store_trigger_param_1 :l0', 'try_begin', 'eq oso_confirm 0', *on(UK, ask([f'call_script omcs_rk_check {i_} 0'], CF_UP)), *on(UK + 1, ask([f'call_script omcs_dn_check {i_}'], CF_DOWN)), *on(UK + 2, back), *on(UK + 3, ['!eq :l2 -1', *C.addr(':l7', i_, C.CB, C.CW), *fget(':l8', S1, ':l7', C_AUTO), 'val_add :l8 1', 'val_mod :l8 3', *fset(S1, ':l7', C_AUTO, ':l8'), me]),
          ELSE, *on(ok_s, ['try_begin', f'eq oso_confirm {CF_UP}', f'call_script omcs_rk_up {i_} 0', ELSE, f'call_script omcs_rk_down {i_}', 'end_try', 'assign oso_confirm 0', me]), *on(cancel_s, ['assign oso_confirm 0', me]), 'end_try']
    out[RANK] = (ld, ['try_begin', 'key_clicked 1', 'try_begin', 'gt oso_confirm 0', 'assign oso_confirm 0', me, ELSE, *back, 'end_try', 'end_try'], ev)
    lcol = ['try_begin', 'gt reg1 0', *O.color(O.GREEN), ELSE, '!ge reg1 0', *O.color(0xA01818), ELSE, *O.color(O.MUTED), 'end_try']
    pos_c, neg_c = (0, 1, 2, 4, 5, 6, 11), (3, 7, 8, 9, 10)
    ld = [*head, *reset([UL]), *O.frame(mesh, place, 'loyal', foot=True), 'try_begin', 'gt :l9 0',
          *O.card(mesh, place, 50, 558, 435, 110), *O.card(mesh, place, 515, 558, 435, 110),
          *O.card(mesh, place, 50, 188, 435, 312), *O.card(mesh, place, 515, 188, 435, 312),
          *text('omcs_ly_title', 500, 690, O.TF_CENTER | O.TF_OUTLINE), f'call_script omcs_names {i_}', *text('omcs_am_cmd', 66, 626), *fget('reg1', S1, ':l7', M.C_LOYAL), 'assign :l4 0', *[x for k, v in ((1, 30), (2, 50), (3, 75), (4, 90)) for x in ('try_begin', f'ge reg1 {v}', f'assign :l4 {k}', 'end_try')], *[x for i in range(5) for x in ('try_begin', f'eq :l4 {i}', f'str_store_string 1 qstr_oso_omcs_lo_{i}', 'end_try')], *text('omcs_ly_now', 66, 582),
          *fget('reg1', S1, ':l7', M.C_EXP), *fget('reg2', S1, ':l7', M.C_WIN), *fget('reg3', S1, ':l7', M.C_SIEGE), *fget('reg4', S1, ':l7', C_UPS), *text('omcs_ly_exp', 531, 626), *fget(':l5', S1, ':l7', C_ACT), 'store_current_day :l6', 'try_begin', 'eq :l5 0', 'assign :l5 :l6', 'end_try', 'store_sub reg1 :l6 :l5', *text('omcs_ly_act', 531, 582), *text('omcs_ly_head', 500, 514, O.TF_CENTER),
          *text('omcs_am_order', 66, 514), *text('omcs_ot_kind', 934, 514, O.TF_RIGHT),      # DSN-37: 좌우 두 상자의 소제목(증가 요인·감소 요인). 쓰지 않던 문구 레코드 둘을 다시 쓴다
          *[x for row_i, i in enumerate(pos_c) for x in (*fget('reg1', S1, ':l7', C_SUM + i), *text(f'omcs_ly_c{i}', 74, 456 - 40 * row_i), *lcol)],
          *[x for row_i, i in enumerate(neg_c) for x in (*fget('reg1', S1, ':l7', C_SUM + i), *text(f'omcs_ly_c{i}', 539, 456 - 40 * row_i), *lcol)],
          *text('omcs_ly_note', O.NOTE_X, 120), *O.size(850), *O.color(O.MUTED), *gbutton('omcs_ly_back', 500, 24, UL, 170, 42), 'end_try']
    out[LOYAL_P] = (ld, ['try_begin', 'key_clicked 1', *back, 'end_try'], ['store_trigger_param_1 :l0', *on(UL, back)])
    return out
