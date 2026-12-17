"""OMCS 작전 그룹과 군사 회의(P31): 그룹 기록, 임무 전달·집결·끝, 회의 제안, 화면. docs/omcs/OMCS_13_GROUPS.md.
임무는 군대마다 개별 명령으로 전달한다. 군대 칸 35 = 그룹이 내린 명령, 36 = 마친 임무 번호, 37 = 받은 임무 번호.
직접 명령은 35를 지우므로 앞서고, 끝나면 다음 1시간 처리에서 그룹 임무로 돌아간다."""
import oso_patch as O
import omcs_core as C
import omcs_army as A
import omcs_order as D
import omcs_ai as AI

ELSE, S1, S2, S3, C0, SH, PSF = C.ELSE, C.S1, C.S2, C.S3, C.C0, C.SH, C.PSF
fget, fset = C.fget, C.fset
G_NAME, G_CMD, G_TGT, G_KEY, G_RALLY, G_STATE, G_DAY, G_RAD, G_T0, G_SER = 1, 3, 4, 5, 6, 7, 8, 9, 10, 11
A_GC, A_DONE, A_GOT = 35, 36, 37
NORM_MAX, GENERAL, CORPS, RALLY_NEAR = 3, 4, 3, 5      # 총사령관이 이끌지 않는 그룹의 최대 군대 수, 총사령관·군단장 계급
GM_N, GM = 2600, 2601                        # store_3: 구성원·고를 군대 목록
GL_N, GL = 2670, 2671                        # store_3: 그룹 목록
CP_N, CP, CPW = 2689, 2690, 4                # store_3: 회의 제안(명령, 목표, 전투력, 제안한 지휘관)
PARAMS = [('gr_skill', 2, 0, 10, '총사령관 능력 1마다 자율 판단 (%)'), ('gr_wait', 48, 1, 240, '집결지에서 기다리는 시간')]
VARS = [f'omcs_c_{k}' for k, *_ in PARAMS] + ['omcs_gr_sel', 'omcs_gp_page', 'omcs_gr_mem', 'omcs_gr_mode', 'omcs_gr_new', 'omcs_gr_back', 'omcs_co_sel', 'omcs_co_grp', 'omcs_co_scan']
GNAMES = ['북부 방어군', '동부 원정군', '서부 방어군', '남부 원정군', '중앙군', '예비군', '선봉군', '기동군', '공성군', '수비군', '추격군', '왕국 원정군']
MISSIONS = [1, 2, 3, 4, 5, 6, 7, 9, 10]
WHY = {1: '군대가 없습니다.', 2: '전투 중인 군대가 있어 지금은 할 수 없습니다.', 3: '지금은 할 수 없습니다.', 8: '독립 왕국의 국왕일 때만 할 수 있습니다.', 9: '봉신이거나 독립 왕국일 때만 할 수 있습니다.', 10: '없는 그룹입니다.', 11: '목표를 고르십시오.', 12: '이미 다른 그룹에 있는 군대입니다.', 13: '총사령관이 이끄는 그룹만 군대를 4개 이상 둘 수 있습니다.',
       14: '작전 그룹은 12개까지 만들 수 있습니다.', 15: '구성원을 고르십시오.', 16: '내린 임무가 없습니다.', 17: '적대하는 곳은 집결지로 쓸 수 없습니다.', 18: '군사 회의는 요새에서만 열 수 있습니다.', 19: '제안을 고르십시오.', 20: '작전 그룹을 먼저 만드십시오.'}


def params():
    return [(*p, len(C.RANKS) + 1) for p in PARAMS]


def scripts(tactics, leader):
    B = {}; tc = C.CENTERS; at, put, army_of, cmd_of, disp = A.at, A.put, A.army_of, A.cmd_of, A.disp
    grp = lambda g, d: C.addr(d, g, C.GB, C.GW)  # noqa: E731
    # 구성원 순회: :l20 지휘관, :l21 군대 칸, :l23 파티. 그룹은 :l0
    mem = lambda body: [f'try_for_range :l20 0 {C.N_CMD}', *army_of(':l20', ':l21'), *fget(':l22', S2, ':l21', C.A_GROUP), 'eq :l22 :l0', 'call_script omcs_army_ok :l20', 'eq reg0 1', 'assign :l23 reg1', *body, 'end_try']  # noqa: E731
    say = lambda q, col=A.MG: ['call_script omcs_gr_name :l0', f'display_message qstr_omcs_{q} {col}']  # noqa: E731
    B['omcs_gr_name'] = ['store_script_param_1 :l0', *grp(':l0', ':l1'), *fget(':l2', S3, ':l1', G_NAME), 'str_store_string 1 qstr_omcs_gn_0', *disp(':l2', len(GNAMES), lambda i: [f'str_store_string 1 qstr_omcs_gn_{i}'])]
    # 그룹이 있나 → reg0
    B['omcs_gr_on'] = ['store_script_param_1 :l0', 'assign :l1 0', 'try_begin', f'is_between :l0 0 {C.N_GRP}', *grp(':l0', ':l2'), *fget(':l3', S3, ':l2', C.G_ON), 'eq :l3 1', 'assign :l1 1', 'end_try', 'assign reg0 :l1']
    # <그룹> → reg0 군대 수, reg1 모든 병력, reg2 지도자의 군대 병력, reg3 개별 임무 중인 군대 수
    B['omcs_gr_info'] = ['store_script_param_1 :l0', *grp(':l0', ':l1'), *fget(':l2', S3, ':l1', C.G_LEADER), *[f'assign :l{k} 0' for k in range(3, 7)], *mem(['val_add :l3 1', 'party_get_num_companions :l24 :l23', 'val_sub :l24 1', 'val_add :l4 :l24', 'try_begin', 'eq :l20 :l2', 'assign :l5 :l24', 'end_try', *fget(':l25', S2, ':l21', C.A_CMD), *fget(':l26', S2, ':l21', A_GC), 'gt :l25 0', 'eq :l26 0', 'val_add :l6 1']), 'assign reg0 :l3', 'assign reg1 :l4', 'assign reg2 :l5', 'assign reg3 :l6']
    # <그룹> → s3 임무, s5 목표, s6 집결지, s7 상태
    B['omcs_gr_text'] = ['store_script_param_1 :l0', *grp(':l0', ':l1'), *fget(':l2', S3, ':l1', G_CMD), *fget(':l3', S3, ':l1', G_TGT), *fget(':l4', S3, ':l1', G_RALLY), *fget(':l5', S3, ':l1', G_STATE), 'str_store_string 3 qstr_omcs_gx_rest', 'try_begin', 'gt :l2 0', *disp(':l2', len(D.NAMES_CMD), lambda i: [f'str_store_string 3 qstr_omcs_oc_{i}']), 'end_try', 'str_store_string 5 qstr_omcs_od_none', 'try_begin', f'is_between :l2 {C.CMD_MOVE} {C.CMD_REGROUP + 1}', 'gt :l3 0', 'party_is_active :l3', 'str_store_party_name 5 :l3', 'end_try',
                         'str_store_string 6 qstr_omcs_od_none', 'try_begin', 'gt :l4 0', 'str_store_party_name 6 :l4', 'end_try', 'str_store_string 7 qstr_omcs_gx_s0', 'try_begin', 'gt :l2 0', 'str_store_string 7 qstr_omcs_gx_s2', 'eq :l5 1', 'str_store_string 7 qstr_omcs_gx_s1', 'end_try']
    # <그룹> → reg0 군대 전투력 합
    B['omcs_gr_power'] = ['store_script_param_1 :l0', 'assign :l1 0', *mem(['call_script omcs_ai_power :l20 :l23', 'val_add :l1 reg0']), 'assign reg0 :l1']
    # 지휘관의 그룹을 총사령관이 이끌면 자율 판단의 전투력 배율 % → reg0
    B['omcs_gr_bonus'] = ['store_script_param_1 :l0', 'assign :l1 100', *army_of(':l0', ':l2'), *fget(':l3', S2, ':l2', C.A_GROUP), 'call_script omcs_gr_on :l3', 'try_begin', 'eq reg0 1', *grp(':l3', ':l4'), *fget(':l5', S3, ':l4', C.G_LEADER), f'is_between :l5 0 {C.N_CMD}', *cmd_of(':l5', ':l6'), *fget(':l7', S1, ':l6', C.C_RANK), f'ge :l7 {GENERAL}', 'call_script omcs_army_ok :l5', 'eq reg0 1', f'store_add :l8 {C0} :l5', f'store_skill_level :l9 {tactics} :l8', f'store_skill_level :l10 {leader} :l8', 'val_add :l9 :l10', 'val_mul :l9 omcs_c_gr_skill', 'val_add :l1 :l9', 'end_try', 'assign reg0 :l1']
    # 지도자를 맞춘다 <그룹>: 활동 군대가 아니면 가장 높은 계급, 없으면 그룹을 없앤다
    B['omcs_gr_fix'] = ['store_script_param_1 :l0', *grp(':l0', ':l1'), *fget(':l2', S3, ':l1', C.G_LEADER), 'assign :l3 -1', 'assign :l4 -1', 'assign :l5 0', *mem(['try_begin', 'eq :l20 :l2', 'assign :l5 1', 'end_try', *cmd_of(':l20', ':l24'), *fget(':l25', S1, ':l24', C.C_RANK), 'gt :l25 :l4', 'assign :l4 :l25', 'assign :l3 :l20']),
                        'try_begin', 'eq :l5 0', *fset(S3, ':l1', C.G_LEADER, ':l3'), '!ge :l3 0', *fset(S3, ':l1', C.G_ON, '0'), *fset(S3, ':l1', G_CMD, '0'), f'try_for_range :l20 0 {C.N_CMD}', *army_of(':l20', ':l21'), *fget(':l22', S2, ':l21', C.A_GROUP), 'eq :l22 :l0', *fset(S2, ':l21', C.A_GROUP, '-1'), 'end_try', 'end_try']
    # 그룹에 넣을 수 있나 <그룹> <지휘관> → reg0 사유
    B['omcs_gr_check'] = ['store_script_param :l0 1', 'store_script_param :l1 2', 'assign :l2 0', 'call_script omcs_avail', 'assign :l3 reg0', 'call_script omcs_gr_on :l0', 'assign :l4 reg0', 'assign :l5 0', 'assign :l6 0', 'try_begin', f'is_between :l1 0 {C.N_CMD}', 'call_script omcs_army_ok :l1', 'assign :l5 reg0', *army_of(':l1', ':l7'), *fget(':l6', S2, ':l7', C.A_GROUP), 'end_try', 'assign :l8 0', 'assign :l9 0', 'try_begin', 'eq :l4 1', 'call_script omcs_gr_info :l0', 'assign :l8 reg0', *grp(':l0', ':l10'), *fget(':l11', S3, ':l10', C.G_LEADER), f'is_between :l11 0 {C.N_CMD}', *cmd_of(':l11', ':l12'), *fget(':l9', S1, ':l12', C.C_RANK), 'end_try',
                          'try_begin', '!eq :l3 0', 'assign :l2 3', ELSE, 'eq :l4 0', 'assign :l2 10', ELSE, 'eq :l5 0', 'assign :l2 1', ELSE, 'ge :l6 0', 'assign :l2 12', ELSE, f'ge :l8 {NORM_MAX}', f'!ge :l9 {GENERAL}', 'assign :l2 13', 'end_try', 'assign reg0 :l2']
    B['omcs_gr_add'] = ['store_script_param :l0 1', 'store_script_param :l1 2', 'call_script omcs_gr_check :l0 :l1', 'assign :l2 reg0', 'try_begin', 'eq :l2 0', *army_of(':l1', ':l3'), *fset(S2, ':l3', C.A_GROUP, ':l0'), *fset(S2, ':l3', A_DONE, '0'), *fset(S2, ':l3', A_GOT, '0'), 'call_script omcs_gr_run :l0', 'end_try', 'assign reg0 :l2']
    # 새 그룹 <첫 군대의 지휘관> → reg0 사유, reg1 그룹
    B['omcs_gr_make'] = ['store_script_param_1 :l0', 'assign :l1 -1', f'try_for_range :l2 0 {C.N_GRP}', '!ge :l1 0', *grp(':l2', ':l3'), *fget(':l4', S3, ':l3', C.G_ON), '!eq :l4 1', 'assign :l1 :l2', 'end_try', 'assign :l5 14',
                        'try_begin', 'ge :l1 0', *grp(':l1', ':l3'), *[x for k in range(C.GW) if k != G_SER for x in fset(S3, ':l3', k, '0')], *fset(S3, ':l3', C.G_ON, '1'), *fset(S3, ':l3', C.G_LEADER, '-1'), *fset(S3, ':l3', G_RALLY, '-1'), 'store_current_day :l6', *fset(S3, ':l3', G_DAY, ':l6'),
                        # 쓰지 않는 이름
                        'assign :l7 -1', f'try_for_range :l8 0 {len(GNAMES)}', '!ge :l7 0', 'call_script omcs_gr_used :l8 :l1', 'eq reg0 0', 'assign :l7 :l8', 'end_try', 'val_max :l7 0', *fset(S3, ':l3', G_NAME, ':l7'),
                        'call_script omcs_gr_add :l1 :l0', 'assign :l5 reg0', 'try_begin', 'eq :l5 0', *fset(S3, ':l3', C.G_LEADER, ':l0'), ELSE, *fset(S3, ':l3', C.G_ON, '0'), 'end_try', 'end_try', 'assign reg0 :l5', 'assign reg1 :l1']
    # 이름 번호를 다른 그룹이 쓰나 <이름> <그룹> → reg0
    B['omcs_gr_used'] = ['store_script_param :l0 1', 'store_script_param :l1 2', 'assign :l2 0', f'try_for_range :l3 0 {C.N_GRP}', '!eq :l3 :l1', *grp(':l3', ':l4'), *fget(':l5', S3, ':l4', C.G_ON), 'eq :l5 1', *fget(':l6', S3, ':l4', G_NAME), 'eq :l6 :l0', 'assign :l2 1', 'end_try', 'assign reg0 :l2']
    B['omcs_gr_rename'] = ['store_script_param_1 :l0', *grp(':l0', ':l1'), *fget(':l2', S3, ':l1', G_NAME), 'assign :l3 0', f'try_for_range :l4 1 {len(GNAMES)}', 'eq :l3 0', 'store_add :l5 :l2 :l4', f'val_mod :l5 {len(GNAMES)}', 'call_script omcs_gr_used :l5 :l0', 'eq reg0 0', *fset(S3, ':l1', G_NAME, ':l5'), 'assign :l3 1', 'end_try']
    # 군대가 그룹에서 받은 명령을 거둔다 <지휘관>: 전투 중이면 다음 1시간 처리에서
    B['omcs_gr_free'] = ['store_script_param_1 :l0', *army_of(':l0', ':l1'), *fget(':l2', S2, ':l1', A_GC), 'try_begin', 'eq :l2 1', 'call_script omcs_army_ok :l0', 'eq reg0 1', 'assign :l3 reg1', 'call_script omcs_sg_battle :l3', '!gt reg0 0', 'call_script omcs_order_stop :l0', 'end_try']
    B['omcs_gr_del'] = ['store_script_param_1 :l1', *army_of(':l1', ':l2'), *fget(':l0', S2, ':l2', C.A_GROUP), *fset(S2, ':l2', C.A_GROUP, '-1'), 'call_script omcs_gr_free :l1', 'try_begin', 'call_script omcs_gr_on :l0', 'eq reg0 1', 'call_script omcs_gr_fix :l0', 'end_try']
    B['omcs_gr_lead'] = ['store_script_param :l0 1', 'store_script_param :l1 2', 'assign :l2 15', 'try_begin', f'is_between :l1 0 {C.N_CMD}', 'call_script omcs_army_ok :l1', 'eq reg0 1', *army_of(':l1', ':l3'), *fget(':l4', S2, ':l3', C.A_GROUP), 'eq :l4 :l0', *grp(':l0', ':l5'), *fset(S3, ':l5', C.G_LEADER, ':l1'), 'assign :l2 0', 'end_try', 'assign reg0 :l2']
    # 임무를 거둔다 <그룹>
    B['omcs_gr_stop'] = ['store_script_param_1 :l0', *grp(':l0', ':l1'), *[x for k in (G_CMD, G_TGT, G_KEY, G_STATE, G_RAD) for x in fset(S3, ':l1', k, '0')], *mem(['call_script omcs_gr_free :l20'])]
    B['omcs_gr_off'] = ['store_script_param_1 :l0', 'call_script omcs_gr_stop :l0', *grp(':l0', ':l1'), *fset(S3, ':l1', C.G_ON, '0'), *fset(S3, ':l1', C.G_LEADER, '-1'), f'try_for_range :l20 0 {C.N_CMD}', *army_of(':l20', ':l21'), *fget(':l22', S2, ':l21', C.A_GROUP), 'eq :l22 :l0', *fset(S2, ':l21', C.A_GROUP, '-1'), 'end_try']
    # 임무를 내린다 <그룹> <명령> <목표> <반경> → reg0 사유
    B['omcs_gr_order'] = ['store_script_param :l0 1', 'store_script_param :l1 2', 'store_script_param :l2 3', 'store_script_param :l3 4', 'assign :l4 0', 'call_script omcs_avail', 'assign :l5 reg0', 'call_script omcs_mode', 'assign :l6 reg0', 'assign :l7 reg1', 'call_script omcs_gr_on :l0', 'assign :l8 reg0',
                          # 목표 검사
                          'assign :l9 1', 'assign :l14 0', 'try_begin', f'is_between :l1 {C.CMD_MOVE} {C.CMD_REGROUP}', 'assign :l9 0', 'gt :l2 0', 'party_is_active :l2', 'try_begin', f'eq :l1 {C.CMD_ATTACK}', f'!is_between :l2 {tc[0]} {tc[1]}', 'call_script omcs_party_key :l2', 'assign :l14 reg0', 'store_faction_of_party :l10 :l2', 'store_relation :l11 :l7 :l10', '!ge :l11 0', 'assign :l9 1', ELSE, f'!eq :l1 {C.CMD_ATTACK}', f'is_between :l2 {tc[0]} {tc[1]}', 'assign :l9 1', 'end_try', 'end_try',
                          'try_begin', '!eq :l5 0', 'assign :l4 3', ELSE, 'eq :l8 0', 'assign :l4 10', ELSE, f'eq :l1 {C.CMD_SIEGE}', f'!eq :l6 {C.MODE_KING}', 'assign :l4 8', ELSE, f'eq :l1 {C.CMD_JOIN}', f'gt :l6 {C.MODE_VASSAL}', 'assign :l4 9', ELSE, 'eq :l9 0', 'assign :l4 11',
                          ELSE, *grp(':l0', ':l12'), *[x for k, v in ((G_CMD, ':l1'), (G_TGT, ':l2'), (G_RAD, ':l3'), (G_KEY, ':l14')) for x in fset(S3, ':l12', k, v)], *fget(':l13', S3, ':l12', G_SER), 'val_add :l13 1', *fset(S3, ':l12', G_SER, ':l13'), 'store_current_hours :l15', *fset(S3, ':l12', G_T0, ':l15'),
                          'assign :l16 2', *fget(':l17', S3, ':l12', G_RALLY), 'try_begin', 'gt :l17 0', f'is_between :l1 {C.CMD_MOVE} {C.CMD_REGROUP}', 'assign :l16 1', 'end_try', *fset(S3, ':l12', G_STATE, ':l16'), *fget(':l18', S3, ':l12', C.G_LEADER), f'store_add :l18 {C0} :l18', A.log('cmd_order', ':l18', 0, 0), 'call_script omcs_gr_run :l0', 'end_try', 'assign reg0 :l4']
    # 집결지 <그룹> <거점, -1 없음> → reg0 사유
    B['omcs_gr_rally'] = ['store_script_param :l0 1', 'store_script_param :l1 2', 'assign :l2 0', 'call_script omcs_mode', 'assign :l3 reg1', 'call_script omcs_gr_on :l0', 'try_begin', 'eq reg0 0', 'assign :l2 10', ELSE, 'gt :l1 0', 'assign :l4 0', 'try_begin', f'is_between :l1 {tc[0]} {tc[1]}', 'store_faction_of_party :l5 :l1', 'store_relation :l6 :l3 :l5', 'try_begin', 'eq :l3 :l5', 'assign :l6 1', 'end_try', 'ge :l6 0', 'assign :l4 1', 'end_try', 'eq :l4 0', 'assign :l2 17', ELSE, *grp(':l0', ':l7'), *fset(S3, ':l7', G_RALLY, ':l1'), 'end_try', 'assign reg0 :l2']
    # 임무 진행 <그룹>: 임무를 낼 때, 구성원이 들어올 때, 1시간마다
    mark = lambda k, v: fset(S2, ':l21', k, v)  # noqa: E731
    B['omcs_gr_run'] = [
        'store_script_param_1 :l0', *grp(':l0', ':l1'), *[x for d, k in ((2, C.G_ON), (3, G_CMD), (4, G_TGT), (5, G_RAD), (6, G_RALLY), (7, G_STATE), (8, G_SER), (9, G_T0), (14, G_KEY)) for x in fget(f':l{d}', S3, ':l1', k)], *[f'assign :l{k} 0' for k in (10, 11, 12)],
        'assign :l13 1', 'try_begin', f'eq :l3 {C.CMD_ATTACK}', 'assign :l13 0', 'gt :l4 0', 'party_is_active :l4', 'call_script omcs_party_key :l4', 'eq reg0 :l14', 'assign :l13 1', 'end_try',
        'try_begin', 'eq :l2 1', 'gt :l3 0', 'eq omcs_frozen 0',
        # 공격하던 부대가 사라졌으면 끝
        'try_begin', 'eq :l13 0', *say('gx_lost', A.RD), 'call_script omcs_gr_stop :l0', ELSE, 'assign :l15 :l3', 'assign :l16 :l4', 'try_begin', 'eq :l7 1', f'assign :l15 {C.CMD_MOVE}', 'assign :l16 :l6', 'end_try',
        # :l10 하는 중, :l11 마침, :l12 개별 임무
        *mem([*[x for d, k in ((24, C.A_FLAG), (25, C.A_CMD), (26, A_GC), (27, A_DONE), (28, A_GOT)) for x in fget(f':l{d}', S2, ':l21', k)], 'eq :l24 0',
              'try_begin', 'gt :l25 0', 'eq :l26 0', 'val_add :l12 1',
              ELSE, 'call_script omcs_sg_battle :l23', 'gt reg0 0', 'val_add :l10 1',
              # 집결지에 온 군대는 기다린다
              ELSE, 'eq :l27 :l8', 'val_add :l11 1', 'try_begin', 'eq :l7 1', 'eq :l25 0', f'call_script omcs_order_set :l20 {C.CMD_IDLE} 0 0', 'eq reg0 0', *mark(A_GC, '1'), *mark(A_GOT, ':l8'), 'end_try',
              ELSE, 'gt :l25 0', 'eq :l28 :l8', 'val_add :l10 1',
              ELSE, 'call_script omcs_order_set :l20 :l15 :l16 :l5', 'assign :l29 reg0',
              'try_begin', 'eq :l29 0', *fget(':l30', S2, ':l21', C.A_CMD), 'try_begin', 'eq :l30 0', *mark(A_DONE, ':l8'), 'val_add :l11 1', ELSE, *mark(A_GC, '1'), *mark(A_GOT, ':l8'), 'val_add :l10 1', 'end_try',
              ELSE, 'is_between :l29 7 10', *mark(A_DONE, ':l8'), 'val_add :l11 1', ELSE, 'eq :l29 2', 'val_add :l10 1', 'end_try', 'end_try']),
        'store_current_hours :l31', 'assign :l32 0', 'try_begin', 'eq :l10 0', 'eq :l12 0', 'gt :l11 0', 'assign :l32 1', 'end_try',
        # 집결: 모두 모였거나 기다릴 만큼 기다렸으면 임무로
        'try_begin', 'eq :l7 1', 'try_begin', 'eq :l10 0', 'gt :l11 0', 'assign :l32 1', 'end_try', 'store_add :l33 :l9 omcs_c_gr_wait', 'try_begin', 'ge :l31 :l33', 'assign :l32 1', 'end_try', 'eq :l32 1', *fset(S3, ':l1', G_STATE, '2'), 'val_add :l8 1', *fset(S3, ':l1', G_SER, ':l8'), *say('gx_go'), 'call_script omcs_gr_run :l0',
        ELSE, 'eq :l7 2', 'eq :l32 1', *say('gx_end'), 'call_script omcs_gr_stop :l0', 'end_try', 'end_try', 'end_try']
    # 1시간마다: 그룹 임무가 없어진 군대의 명령을 거두고, 그룹마다 지도자와 임무
    B['omcs_gr_tick'] = [f'try_for_range :l1 0 {C.N_CMD}', *army_of(':l1', ':l2'), *fget(':l3', S2, ':l2', A_GC), 'eq :l3 1', *fget(':l4', S2, ':l2', C.A_GROUP), 'call_script omcs_gr_on :l4', 'assign :l5 reg0', 'try_begin', 'eq :l5 1', *grp(':l4', ':l6'), *fget(':l5', S3, ':l6', G_CMD), 'end_try', '!gt :l5 0', 'call_script omcs_gr_free :l1', 'end_try',
                         f'try_for_range :l1 0 {C.N_GRP}', 'call_script omcs_gr_on :l1', 'eq reg0 1', 'call_script omcs_gr_fix :l1', 'call_script omcs_gr_run :l1', 'end_try']
    # 목록 <0 그룹, 1 구성원(omcs_gr_sel), 2 그룹에 없는 군대> → reg0 수
    B['omcs_gr_list'] = ['store_script_param_1 :l1', 'assign :l2 0', 'try_begin', 'eq :l1 0', f'try_for_range :l3 0 {C.N_GRP}', 'call_script omcs_gr_on :l3', 'eq reg0 1', *put(GL, ':l2', ':l3'), 'val_add :l2 1', 'end_try', f'troop_set_slot {S3} {GL_N} :l2',
                         ELSE, 'assign :l4 omcs_gr_sel', 'try_begin', 'eq :l1 2', 'assign :l4 -1', 'end_try', f'try_for_range :l3 0 {C.N_CMD}', *army_of(':l3', ':l5'), *fget(':l6', S2, ':l5', C.A_GROUP), 'eq :l6 :l4', 'call_script omcs_army_ok :l3', 'eq reg0 1', *put(GM, ':l2', ':l3'), 'val_add :l2 1', 'end_try', f'troop_set_slot {S3} {GM_N} :l2', 'end_try', 'assign reg0 :l2']
    # ---- 군사 회의: 제안(공략, 방어, 공격) → reg0 제안 수, reg1 의견을 낸 지휘관 수
    prop = lambda c, t, v: [*put(CP, ':l1', c), *put(CP + 1, ':l1', t), *put(CP + 2, ':l1', v), f'val_add :l1 {CPW}', 'val_add :l2 1']  # noqa: E731
    B['omcs_council'] = ['call_script omcs_mode', 'assign :l5 reg0', 'assign :l6 reg1', 'assign :l1 0', 'assign :l2 0', 'assign omcs_co_scan 1', 'call_script omcs_ai_scan', 'assign omcs_co_scan 0',
                         'assign :l7 0', f'try_for_range :l20 0 {C.N_CMD}', 'call_script omcs_army_ok :l20', 'eq reg0 1', *army_of(':l20', ':l21'), *fget(':l22', S2, ':l21', C.A_FLAG), 'eq :l22 0', 'assign :l23 reg1', 'call_script omcs_ai_power :l20 :l23', 'val_add :l7 reg0', 'end_try',
                         # 의견: 군단장 이상, 전술이 높은 순서로 세 명(:l40~:l42)
                         'assign :l8 0', *[f'assign :l{40 + k} -1' for k in range(3)], *[x for k in range(3) for x in ('assign :l9 -1', f'try_for_range :l20 0 {C.N_CMD}', *[f'!eq :l20 :l{40 + j}' for j in range(k)], *cmd_of(':l20', ':l10'), *fget(':l11', S1, ':l10', C.C_RANK), f'ge :l11 {CORPS}', *fget(':l12', S1, ':l10', C.C_STATE), f'is_between :l12 {C.CS_WAIT} {C.CS_PRISONER}', f'store_add :l13 {C0} :l20', f'store_skill_level :l14 {tactics} :l13', 'gt :l14 :l9', 'assign :l9 :l14', f'assign :l{40 + k} :l20', 'end_try', 'try_begin', f'ge :l{40 + k} 0', 'val_add :l8 1', 'end_try')],
                         'try_begin', 'gt :l8 0', 'gt :l7 0',
                         # 공략: 독립 왕국. 전투력 비(3배까지) ÷ 거리
                         'assign :l15 0', 'assign :l16 -1', 'assign :l17 0', 'try_begin', f'eq :l5 {C.MODE_KING}', f'try_for_range :l20 {tc[0]} {O.VILLAGE_FROM}', 'store_faction_of_party :l21 :l20', '!eq :l21 :l6', 'store_relation :l22 :l6 :l21', '!ge :l22 0', 'call_script omcs_sg_who :l20 :l6', '!eq reg0 2', 'call_script omcs_sg_def :l20', 'store_mul :l24 reg0 omcs_c_sg_assault', 'val_div :l24 100', 'val_max :l24 1', 'store_mul :l25 :l7 100', 'val_div :l25 :l24', 'ge :l25 100', 'val_min :l25 300', f'store_distance_to_party_from_party :l26 :l20 {SH}', 'val_add :l26 20', 'val_mul :l25 1000', 'val_div :l25 :l26', 'gt :l25 :l15', 'assign :l15 :l25', 'assign :l16 :l20', 'assign :l17 :l24', 'end_try', 'end_try',
                         'try_begin', 'gt :l16 0', *prop(C.CMD_SIEGE, ':l16', ':l17'), 'end_try',
                         # 방어: 우리 거점 곁의 가장 강한 적 → 그 적에 가장 가까운 우리 거점
                         f'troop_get_slot :l18 {S3} {AI.T_N}', 'assign :l15 0', 'assign :l16 -1', 'try_for_range :l20 0 :l18', *at(':l21', AI.T_C, ':l20'), 'assign :l22 0', 'try_begin', 'eq :l21 0', 'assign :l22 1', ELSE, 'eq :l21 2', 'assign :l22 1', ELSE, 'eq :l21 4', 'assign :l22 1', 'end_try', 'eq :l22 1', *at(':l23', AI.T_G, ':l20'), 'gt :l23 :l15', 'assign :l15 :l23', *at(':l16', AI.T_P, ':l20'), 'end_try',
                         'try_begin', 'gt :l16 0', 'assign :l17 -1', 'assign :l24 1000000', f'try_for_range :l20 {tc[0]} {tc[1]}', 'store_faction_of_party :l21 :l20', 'eq :l21 :l6', 'store_distance_to_party_from_party :l22 :l20 :l16', '!ge :l22 :l24', 'assign :l24 :l22', 'assign :l17 :l20', 'end_try', 'gt :l17 0', *prop(C.CMD_DEFEND, ':l17', ':l15'), 'end_try',
                         # 공격: 이길 수 있는 적 부대
                         'assign :l15 0', 'assign :l16 -1', 'assign :l17 0', 'try_for_range :l20 0 :l18', *at(':l21', AI.T_G, ':l20'), 'gt :l21 0', 'store_mul :l22 :l7 100', 'val_div :l22 :l21', 'ge :l22 100', 'val_min :l22 300', *at(':l23', AI.T_P, ':l20'), 'party_is_active :l23', f'store_distance_to_party_from_party :l24 :l23 {SH}', 'val_add :l24 20', 'val_mul :l22 1000', 'val_div :l22 :l24', 'gt :l22 :l15', 'assign :l15 :l22', 'assign :l16 :l23', 'assign :l17 :l21', 'end_try', 'try_begin', 'gt :l16 0', *prop(C.CMD_ATTACK, ':l16', ':l17'), 'end_try', 'end_try',
                         # 제안한 사람
                         'try_for_range :l20 0 :l2', 'store_mod :l21 :l20 :l8', 'assign :l22 :l40', 'try_begin', 'eq :l21 1', 'assign :l22 :l41', ELSE, 'eq :l21 2', 'assign :l22 :l42', 'end_try', f'store_mul :l23 :l20 {CPW}', *put(CP + 3, ':l23', ':l22'), 'end_try', f'troop_set_slot {S3} {CP_N} :l2', 'assign reg0 :l2', 'assign reg1 :l8']
    return B


NAMES = ['omcs_gr_name', 'omcs_gr_on', 'omcs_gr_info', 'omcs_gr_text', 'omcs_gr_power', 'omcs_gr_bonus', 'omcs_gr_fix', 'omcs_gr_check', 'omcs_gr_add', 'omcs_gr_make', 'omcs_gr_used', 'omcs_gr_rename', 'omcs_gr_free', 'omcs_gr_del', 'omcs_gr_lead', 'omcs_gr_stop', 'omcs_gr_off', 'omcs_gr_order', 'omcs_gr_rally', 'omcs_gr_run', 'omcs_gr_tick', 'omcs_gr_list', 'omcs_council']
TEXTS = [('gx_lost', '{s1}: 공격하던 적이 사라져 임무를 마칩니다.'), ('gx_go', '{s1}: 집결을 마치고 임무를 시작합니다.'), ('gx_end', '{s1}: 임무를 마쳤습니다.'), ('gx_rest', '임무 없음'), ('gx_s0', '대기'), ('gx_s1', '집결 중'), ('gx_s2', '임무 중'), ('gx_mine', '{s3} (그룹 임무)'), ('gx_own', '{s3} (개별 임무)'), *[(f'gn_{i}', s) for i, s in enumerate(GNAMES)]]


# ---- 화면
GROUPS, GROUP, GPICK, GORDER, COUNCIL = 'prsnt_omcs_groups', 'prsnt_omcs_group', 'prsnt_omcs_gpick', 'prsnt_omcs_gorder', 'prsnt_omcs_council'
NEW_PRSNT = [GROUPS, GROUP, GPICK, GORDER, COUNCIL]
TARGET = 'prsnt_omcs_target'
UG, UD, UP, UE, UC = 1700, 1730, 1770, 1800, 1830
ROWS, MROWS, PROWS = 10, 6, 11
CF_OFF = 35
BTN = [('add', '군대 추가'), ('del', '군대 제외'), ('lead', '지도자로'), ('order', '그룹 명령'), ('rally', '집결지'), ('stop', '임무 취소'), ('off', '그룹 해산'), ('back', '뒤로')]
OBTN = [*MISSIONS, 0]
OLABEL = {0: '뒤로', **{k: D.NAMES_CMD[k] for k in MISSIONS}, 1: '플레이어 추종', 2: '장소 이동', 10: '대기'}
UTEXTS = [('gl_title', '작전 관리'), ('gl_n', '작전 그룹 {reg1}/{reg2}개 ({reg3}/{reg4}쪽)'), ('gl_row', '{s1} (지도자 {s2}), 군대 {reg1}개, 병력 {reg2}, {s3}'), ('gl_none', '작전 그룹이 없습니다.'), ('gl_hint', '그룹을 누르면 구성원과 임무를 다룹니다.'), ('gl_new', '그룹 생성'), ('gl_co', '군사 회의'), ('gl_back', '지휘 본부로'),
          ('gd_title', '작전 그룹: {s1}'), ('gd_lead', '지도자: {s1} ({s2})'), ('gd_size', '군대 {reg1}개, 그룹 병력 {reg2}명'), ('gd_own', '지도자의 군대 {reg1}명, 총사령관 효과 +{reg2}%'), ('gd_mis', '{s3}, 목표: {s5}'), ('gd_state', '상태: {s7}, 집결지: {s6}'), ('gd_row', '{s1} ({s2}), 병력 {reg1}, {s3}'), ('gd_name', '이름 바꾸기'), ('gd_hint', '군대를 고르면 제외하거나 지도자로 정할 수 있습니다.'), ('gd_norally', '집결지를 없앴습니다.'),
          ('gd_cf', '{s1}을(를) 해산합니다.^군대 {reg1}개는 그룹 임무를 거두고 각자 움직입니다.'), ('gd_set', '{s1}: {s3} 임무를 내렸습니다.'), ('gd_rset', '{s1}: 집결지를 정했습니다.'), ('gd_stopped', '{s1}: 임무를 거두었습니다.'),
          ('gp_title', '그룹에 넣을 군대'), ('gp_n', '그룹이 없는 군대 {reg1}개 ({reg2}/{reg3}쪽)'), ('gp_row', '{s1} ({s2}), 병력 {reg1}, {s3}'), ('gp_none', '넣을 수 있는 군대가 없습니다.'), ('gp_hint', '군대를 누르면 그룹에 들어갑니다. 첫 군대의 지휘관이 지도자가 됩니다.'), ('gp_back', '뒤로'),
          ('ge_title', '그룹 명령: {s1}'), ('ge_hint', '각 군대에 명령을 전달합니다. 직접 명령이 있는 군대는 그 일이 끝나면 따릅니다.'), ('ge_rally', '집결지가 있으면 모두 모인 뒤 움직입니다.'), *[(f'ge_{n}', OLABEL[n]) for n in OBTN],
          ('co_title', '군사 회의'), ('co_sum', '군대 {reg1}개, 총 병력 {reg2}명, 대기 중 {reg3}개'), ('co_grp', '작전 그룹 {reg1}개, 그룹에 없는 군대 {reg2}개'), ('co_op', '의견을 낸 군단장 이상 {reg1}명'), ('co_none', '군단장 이상의 지휘관이 없어 의견이 없습니다.'), ('co_no', '지금 제안할 목표가 없습니다.'), ('co_6', '{s1}: {s2} 공략 (강습에 필요한 전투력 {reg1})'), ('co_4', '{s1}: {s2} 방어 (적 전투력 {reg1})'), ('co_5', '{s1}: {s2} 공격 (적 전투력 {reg1})'), ('co_to', '명령할 그룹: {s1} (전투력 {reg1})'), ('co_nogrp', '명령할 그룹: 없음'), ('co_go', '명령'), ('co_back', '뒤로'), ('co_hint', '제안을 고르고 명령할 그룹을 정합니다.'),
          ('rally_t', '집결지 고르기'), *[(f'gb_{k}', v) for k, v in BTN], *[(f'gxw_{k}', v) for k, v in WHY.items()]]
O.TEXT_OF.update({f'omcs_{k}': v for k, v in UTEXTS})


def presentations(mesh, place, text, keep, hq, armies, army):
    reset, _, tbutton, gbutton, panel, on, ptext = O.ui_kit(mesh, text, place, keep)
    row, _, _ = O.ui_ext(mesh, text, place, keep)
    ok_s, cancel_s = O.CONFIRM_SLOTS; out = {}; me = {k: f'start_presentation {k}' for k in NEW_PRSNT}
    head = ['presentation_set_duration 999999', 'set_fixed_point_multiplier 1000', 'call_script omcs_avail', 'try_begin', '!eq reg0 0', 'presentation_set_duration 0', 'end_try', 'call_script omcs_validate']
    why = lambda reg, st: [x for k in WHY for x in ('try_begin', f'eq {reg} {k}', f'troop_get_slot :l5 {O.STORE} {st}', f'overlay_set_text :l5 qstr_oso_omcs_gxw_{k}', 'end_try')]  # noqa: E731
    bad = lambda k, st: [f'troop_get_slot :l5 {O.STORE} {st}', f'overlay_set_text :l5 qstr_oso_omcs_gxw_{k}']  # noqa: E731
    pages = lambda n, k: [f'store_add :l1 {n} {k - 1}', f'val_div :l1 {k}', 'val_max :l1 1', 'val_clamp omcs_gp_page 0 :l1', f'store_mul :l3 omcs_gp_page {k}']  # noqa: E731
    nav = lambda y, u: ['try_begin', 'gt omcs_gp_page 0', *tbutton('gs_prev', 365, y, u, 92), 'end_try', 'store_sub :l8 :l1 1', 'try_begin', '!ge omcs_gp_page :l8', *tbutton('gs_next', 543, y, u + 1, 92), 'end_try']  # noqa: E731
    turn = lambda u, k: [*on(u, ['!eq :l2 -1', 'val_sub omcs_gp_page 1', me[k]]), *on(u + 1, ['!eq :l2 -1', 'val_add omcs_gp_page 1', me[k]])]  # noqa: E731
    esc = lambda act: ['try_begin', 'key_clicked 1', *act, 'end_try']  # noqa: E731
    lead = lambda d: [*C.addr(':l14', 'omcs_gr_sel', C.GB, C.GW), *fget(d, S3, ':l14', C.G_LEADER)]  # noqa: E731
    # ---- 그룹 목록
    go_hq = [f'start_presentation {hq}']
    ld = [*head, *reset([UG + k for k in range(ROWS + 6)]), 'call_script omcs_gr_list 0', 'assign :l0 reg0', *pages(':l0', ROWS),
          *O.frame(mesh, place, 'group', foot=True), *O.card(mesh, place, 50, 616, 900, 54), *O.list_well(mesh, place, 'l', 572, ROWS, 41),
          *O.icon(mesh, place, 'add', 97, 27, 36), *O.icon(mesh, place, 'command', 377, 27, 36),
          *text('omcs_gl_title', 500, 690, O.TF_CENTER | O.TF_OUTLINE), 'assign reg1 :l0', f'assign reg2 {C.N_GRP}', 'store_add reg3 omcs_gp_page 1', 'assign reg4 :l1', *text('omcs_gl_n', 670, 632), 'try_begin', 'eq :l0 0', *text('omcs_gl_none', 500, 390, O.TF_CENTER), *O.color(O.WELL_TEXT), 'end_try']
    for r in range(ROWS):
        ld += ['try_begin', f'store_add :l4 :l3 {r}', '!ge :l4 :l0', *A.at(':l5', GL, ':l4'), 'call_script omcs_gr_info :l5', 'assign :l6 reg0', 'assign :l7 reg1', 'call_script omcs_gr_text :l5', 'call_script omcs_gr_name :l5', *C.addr(':l9', ':l5', C.GB, C.GW), *fget(':l10', S3, ':l9', C.G_LEADER), 'val_clamp :l10 0 %d' % C.N_CMD, f'store_add :l11 {C0} :l10', 'str_store_troop_name 2 :l11', 'assign reg1 :l6', 'assign reg2 :l7', *row('omcs_gl_row', 'l', 572 - 41 * r, UG + r, [':l5' and 'eq 0 1']), 'end_try']
    # DSN-37: 그룹이 없으면 하단 안내를 '그룹 생성을 눌러 ...'(omcs_ui의 soon 레코드를 다시 씀)로 바꿔 보인다
    ld += [*nav(136, UG + ROWS), 'try_begin', 'eq :l0 0', *text('omcs_soon', O.NOTE_X, 92), ELSE, *text('omcs_gl_hint', O.NOTE_X, 92), 'end_try', *O.size(850), *O.color(O.MUTED), *keep(UG + ROWS + 5), *gbutton('omcs_gl_new', 220, 24, UG + ROWS + 2, 180, 42), *gbutton('omcs_gl_co', 500, 24, UG + ROWS + 3, 180, 42), *gbutton('omcs_gl_back', 780, 24, UG + ROWS + 4, 185, 42)]
    ev = ['store_trigger_param_1 :l0', *[x for r in range(ROWS) for x in on(UG + r, ['!eq :l2 -1', f'store_mul :l3 omcs_gp_page {ROWS}', f'val_add :l3 {r}', *A.at('omcs_gr_sel', GL, ':l3'), 'assign omcs_gp_page 0', 'assign omcs_gr_mem -1', 'assign omcs_gr_back 0', 'assign oso_confirm 0', me[GROUP]])], *turn(UG + ROWS, GROUPS),
          *on(UG + ROWS + 2, ['!eq :l2 -1', f'troop_get_slot :l6 {S3} {GL_N}', 'try_begin', f'ge :l6 {C.N_GRP}', *bad(14, UG + ROWS + 5), ELSE, 'assign omcs_gr_new 1', 'assign omcs_gp_page 0', me[GPICK], 'end_try']), *on(UG + ROWS + 3, ['!eq :l2 -1', 'try_begin', '!eq omcs_remote 0', *bad(18, UG + ROWS + 5), ELSE, 'assign omcs_co_sel -1', 'assign omcs_co_grp 0', me[COUNCIL], 'end_try']), *on(UG + ROWS + 4, go_hq)]
    out[GROUPS] = (ld, esc(go_hq), ev)
    # ---- 그룹 상세
    leave = ['assign omcs_gp_page 0', 'try_begin', 'eq omcs_gr_back 1', f'start_presentation {army}', ELSE, me[GROUPS], 'end_try']
    gone = ['call_script omcs_gr_on omcs_gr_sel', 'assign :l30 reg0', 'try_begin', 'eq :l30 0', 'assign omcs_gp_page 0', me[GROUPS], 'end_try']
    st = UD + MROWS + 11
    gd_icons = ('add', 'remove', 'leader', 'order', 'rally', 'cancel')
    ld = [*head, *reset([UD + k for k in range(MROWS + 12)] + [ok_s, cancel_s]), *gone, *O.frame(mesh, place, 'group', foot=True), 'try_begin', 'eq :l30 1', 'eq oso_confirm 0',
          *O.card(mesh, place, 50, 584, 900, 88), *O.list_well(mesh, place, 'l', 540, MROWS, 40),
          *[x for k, ic in enumerate(gd_icons) for x in O.icon(mesh, place, ic, 90 + 300 * (k % 3), 249 - 55 * (k // 3), 34, *([O.RED] if ic == 'cancel' else []))],      # DSN-33: 임무 취소·그룹 해산(위험 버튼)의 아이콘은 붉은색
          *O.icon(mesh, place, 'clear', 57, 27, 36, O.RED),
          'call_script omcs_gr_name omcs_gr_sel', *text('omcs_gd_title', 500, 690, O.TF_CENTER | O.TF_OUTLINE), *lead(':l10'), 'call_script omcs_names :l10', *text('omcs_gd_lead', 66, 644), 'call_script omcs_gr_info omcs_gr_sel', 'assign :l11 reg2', 'assign reg2 reg1', 'assign reg1 reg0', *text('omcs_gd_size', 520, 616),
          'call_script omcs_gr_bonus :l10', 'store_sub reg2 reg0 100', 'assign reg1 :l11', *text('omcs_gd_own', 520, 588), 'call_script omcs_gr_text omcs_gr_sel', *text('omcs_gd_mis', 66, 616), *text('omcs_gd_state', 66, 588), *O.icon(mesh, place, 'rename', 772, 638, 32), *tbutton('omcs_gd_name', 800, 639, UD + MROWS + 2, 136), 'call_script omcs_gr_list 1', 'assign :l0 reg0', *pages(':l0', MROWS)]
    mrow = lambda q, y, u, sel: ['call_script omcs_names :l5', 'call_script omcs_order_name :l5', 'str_store_string_reg 6 3', 'call_script omcs_army_state :l5', 'str_store_string_reg 3 6', 'call_script omcs_army_ok :l5', 'party_get_num_companions reg1 reg1', 'val_sub reg1 1', *row(q, 'l', y, u, [sel])]  # noqa: E731
    for r in range(MROWS):
        ld += ['try_begin', f'store_add :l4 :l3 {r}', '!ge :l4 :l0', *A.at(':l5', GM, ':l4'), *mrow('omcs_gd_row', 540 - 40 * r, UD + r, 'eq :l5 omcs_gr_mem'), 'end_try']
    ld += [*nav(294, UD + MROWS), *text('omcs_gd_hint', O.NOTE_X, 130), *O.size(850), *O.color(O.MUTED), *keep(st),
           *[x for k, (b, _) in enumerate(BTN[:6]) for x in (*gbutton(f'omcs_gb_{b}', 216 + 300 * (k % 3), 247 - 55 * (k // 3), UD + MROWS + 3 + k, 188, 38), *(O.color(0x610808) if b == 'stop' else []))],
           *gbutton('omcs_gb_off', 180, 24, UD + MROWS + 9, 180, 42), *O.color(0x610808),
           *gbutton('omcs_gb_back', 845, 24, UD + MROWS + 10, 170, 42),
           ELSE, 'eq :l30 1', 'call_script omcs_gr_info omcs_gr_sel', 'assign :l6 reg0', 'call_script omcs_gr_name omcs_gr_sel', 'assign reg1 :l6', *panel(ptext('omcs_gd_cf')), 'end_try']
    need = ['assign :l6 15', 'try_begin', f'is_between omcs_gr_mem 0 {C.N_CMD}', *C.addr(':l7', 'omcs_gr_mem', C.AB, C.AW), *fget(':l8', S2, ':l7', C.A_GROUP), 'eq :l8 omcs_gr_sel', 'assign :l6 0', 'end_try']
    name1 = 'call_script omcs_gr_name omcs_gr_sel'
    act = {'add': ['call_script omcs_gr_info omcs_gr_sel', 'assign :l9 reg0', *lead(':l10'), 'val_clamp :l10 0 %d' % C.N_CMD, *C.addr(':l11', ':l10', C.CB, C.CW), *fget(':l12', S1, ':l11', C.C_RANK), 'try_begin', f'ge :l9 {NORM_MAX}', f'!ge :l12 {GENERAL}', *bad(13, st), ELSE, 'assign omcs_gr_new 0', 'assign omcs_gp_page 0', me[GPICK], 'end_try'],
           'del': [*need, 'try_begin', 'eq :l6 0', 'call_script omcs_gr_del omcs_gr_mem', 'assign omcs_gr_mem -1', me[GROUP], ELSE, *why(':l6', st), 'end_try'],
           'lead': [*need, 'try_begin', 'eq :l6 0', 'call_script omcs_gr_lead omcs_gr_sel omcs_gr_mem', me[GROUP], ELSE, *why(':l6', st), 'end_try'],
           'order': [me[GORDER]],
           'rally': [*C.addr(':l7', 'omcs_gr_sel', C.GB, C.GW), *fget(':l8', S3, ':l7', G_RALLY), 'try_begin', 'gt :l8 0', 'call_script omcs_gr_rally omcs_gr_sel -1', f'display_message qstr_oso_omcs_gd_norally {O.NOTE_NEWS}', me[GROUP], ELSE, *lead('omcs_sel'), f'assign omcs_od_cmd {C.CMD_MOVE}', 'assign omcs_od_page 0', 'assign omcs_od_sel -1', 'assign omcs_od_kind 0', f'troop_set_slot {S3} {D.OD_OWN} 0', 'assign omcs_gr_mode 2', f'start_presentation {TARGET}', 'end_try'],
           'stop': [*C.addr(':l7', 'omcs_gr_sel', C.GB, C.GW), *fget(':l8', S3, ':l7', G_CMD), 'try_begin', 'gt :l8 0', 'call_script omcs_gr_stop omcs_gr_sel', name1, f'display_message qstr_oso_omcs_gd_stopped {O.NOTE_NEWS}', me[GROUP], ELSE, *bad(16, st), 'end_try'],
           'off': [f'assign oso_confirm {CF_OFF}', me[GROUP]], 'back': leave}
    ev = ['store_trigger_param_1 :l0', 'try_begin', 'eq oso_confirm 0', *[x for r in range(MROWS) for x in on(UD + r, ['!eq :l2 -1', f'store_mul :l3 omcs_gp_page {MROWS}', f'val_add :l3 {r}', *A.at('omcs_gr_mem', GM, ':l3'), me[GROUP]])], *turn(UD + MROWS, GROUP), *on(UD + MROWS + 2, ['!eq :l2 -1', 'call_script omcs_gr_rename omcs_gr_sel', me[GROUP]]), *[x for k, (b, _) in enumerate(BTN) for x in on(UD + MROWS + 3 + k, ['!eq :l2 -1', *act[b]])],
          ELSE, *on(ok_s, ['assign oso_confirm 0', 'call_script omcs_gr_off omcs_gr_sel', 'assign omcs_gp_page 0', me[GROUPS]]), *on(cancel_s, ['assign oso_confirm 0', me[GROUP]]), 'end_try']
    out[GROUP] = (ld, esc(['try_begin', 'gt oso_confirm 0', 'assign oso_confirm 0', me[GROUP], ELSE, *leave, 'end_try']), ev)
    # ---- 군대 고르기
    back = ['assign omcs_gp_page 0', 'try_begin', 'eq omcs_gr_new 1', me[GROUPS], ELSE, me[GROUP], 'end_try']; st = UP + PROWS + 3
    ld = [*head, *reset([UP + k for k in range(PROWS + 4)]), 'call_script omcs_gr_list 2', 'assign :l0 reg0', *pages(':l0', PROWS),
          *O.frame(mesh, place, 'add', foot=True), *O.card(mesh, place, 50, 632, 900, 38), *O.list_well(mesh, place, 'l', 584, PROWS, 38),
          *text('omcs_gp_title', 500, 690, O.TF_CENTER | O.TF_OUTLINE), 'assign reg1 :l0', 'store_add reg2 omcs_gp_page 1', 'assign reg3 :l1', *text('omcs_gp_n', 934, 638, O.TF_RIGHT), 'try_begin', 'eq :l0 0', *text('omcs_gp_none', 500, 390, O.TF_CENTER), *O.color(O.WELL_TEXT), 'end_try']
    for r in range(PROWS):
        ld += ['try_begin', f'store_add :l4 :l3 {r}', '!ge :l4 :l0', *A.at(':l5', GM, ':l4'), *mrow('omcs_gp_row', 584 - 38 * r, UP + r, 'eq 0 1'), 'end_try']
    ld += [*nav(130, UP + PROWS), *text('omcs_gp_hint', O.NOTE_X, 88), *O.size(850), *O.color(O.MUTED), *keep(st), *gbutton('omcs_gp_back', 500, 24, UP + PROWS + 2, 170, 42)]
    ev = ['store_trigger_param_1 :l0', *[x for r in range(PROWS) for x in on(UP + r, ['!eq :l2 -1', f'store_mul :l3 omcs_gp_page {PROWS}', f'val_add :l3 {r}', *A.at(':l4', GM, ':l3'), 'try_begin', 'eq omcs_gr_new 1', 'call_script omcs_gr_make :l4', 'assign :l6 reg0', 'assign :l7 reg1', 'try_begin', 'eq :l6 0', 'assign omcs_gr_sel :l7', 'assign omcs_gr_back 0', 'end_try', ELSE, 'call_script omcs_gr_add omcs_gr_sel :l4', 'assign :l6 reg0', 'end_try',
                                                                                                'try_begin', 'eq :l6 0', 'assign omcs_gp_page 0', 'assign omcs_gr_mem -1', 'assign oso_confirm 0', me[GROUP], ELSE, *why(':l6', st), 'end_try'])], *turn(UP + PROWS, GPICK), *on(UP + PROWS + 2, back)]
    out[GPICK] = (ld, esc(back), ev)
    # ---- 그룹 명령
    st = UE + len(OBTN); say = lambda n: [name1, f'str_store_string 3 qstr_omcs_oc_{n}', f'display_message qstr_oso_omcs_gd_set {O.NOTE_NEWS}', me[GROUP]]  # noqa: E731
    ge_icons = {1: 'follow', 2: 'move', 3: 'compass', 4: 'defend', 5: 'attack', 6: 'siege', 7: 'ladder', 9: 'home', 10: 'idle'}
    ld = [*head, *reset([UE + k for k in range(len(OBTN) + 1)]), *gone, *O.frame(mesh, place, 'order', foot=True), 'try_begin', 'eq :l30 1',
          *O.card(mesh, place, 50, 566, 900, 102), *O.card(mesh, place, 50, 294, 900, 256),
          *[x for k, n in enumerate(OBTN[:-1]) for x in O.icon(mesh, place, ge_icons[n], 87 + 300 * (k % 3), 484 - 76 * (k // 3), 36)],
          name1, *text('omcs_ge_title', 500, 690, O.TF_CENTER | O.TF_OUTLINE), 'call_script omcs_gr_text omcs_gr_sel', *text('omcs_gd_mis', 66, 628), *text('omcs_gd_state', 66, 586),
          *[x for k, n in enumerate(OBTN[:-1]) for x in gbutton(f'omcs_ge_{n}', 216 + 300 * (k % 3), 480 - 76 * (k // 3), UE + k, 192, 44)],
          *text('omcs_ge_rally', 500, 250, O.TF_CENTER), *O.size(880), *O.color(O.MUTED), *text('omcs_ge_hint', 500, 204, O.TF_CENTER), *O.size(850), *O.color(O.MUTED), *keep(st),
          *gbutton('omcs_ge_0', 500, 24, UE + len(OBTN) - 1, 170, 42), 'end_try']
    ev = ['store_trigger_param_1 :l0']
    for k, n in enumerate(OBTN):
        if n == 0:
            a = [me[GROUP]]
        elif n in range(2, 8):
            a = ['call_script omcs_mode', 'assign :l7 reg0', 'assign :l6 0', *(['try_begin', f'!eq :l7 {C.MODE_KING}', 'assign :l6 8', 'end_try'] if n == 6 else ['try_begin', f'gt :l7 {C.MODE_VASSAL}', 'assign :l6 9', 'end_try'] if n == 7 else []), 'try_begin', '!eq :l6 0', *why(':l6', st), ELSE, *lead('omcs_sel'), f'assign omcs_od_cmd {n}', 'assign omcs_od_page 0', 'assign omcs_od_sel -1', 'assign omcs_od_kind 0', f'troop_set_slot {S3} {D.OD_OWN} 0', 'assign omcs_gr_mode 1', f'start_presentation {TARGET}', 'end_try']
        else:
            a = [f'call_script omcs_gr_order omcs_gr_sel {n} 0 0', 'assign :l6 reg0', 'try_begin', 'eq :l6 0', *say(n), ELSE, *why(':l6', st), 'end_try']
        ev += on(UE + k, ['!eq :l2 -1', *a])
    out[GORDER] = (ld, esc([me[GROUP]]), ev)
    # ---- 군사 회의
    st = UC + 7; go = ['assign omcs_gp_page 0', me[GROUPS]]
    ld = [*head, *reset([UC + k for k in range(8)]),
          *O.frame(mesh, place, 'command', foot=True), *O.card(mesh, place, 50, 548, 900, 120), *O.list_well(mesh, place, 'l', 484, 3, 50), *O.card(mesh, place, 50, 244, 900, 86),
          *text('omcs_co_title', 500, 690, O.TF_CENTER | O.TF_OUTLINE), 'call_script omcs_summary', f'troop_get_slot reg1 {S3} {C.SUM + 1}', f'troop_get_slot reg2 {S3} {C.SUM + 2}', f'troop_get_slot reg3 {S3} {C.SUM + 5}', *text('omcs_co_sum', 66, 632), 'call_script omcs_gr_list 2', 'assign :l0 reg0', 'call_script omcs_gr_list 0', 'assign :l1 reg0', 'assign reg1 :l1', 'assign reg2 :l0', *text('omcs_co_grp', 66, 596), 'call_script omcs_council', 'assign :l2 reg0', 'assign :l3 reg1', 'assign reg1 :l3', *text('omcs_co_op', 66, 560),
          'try_begin', 'eq :l3 0', *text('omcs_co_none', 500, 448, O.TF_CENTER), *O.color(O.WELL_TEXT), ELSE, 'eq :l2 0', *text('omcs_co_no', 500, 448, O.TF_CENTER), *O.color(O.WELL_TEXT), 'end_try']
    for r in range(3):
        ld += ['try_begin', f'gt :l2 {r}', f'troop_get_slot :l4 {S3} {CP + CPW * r}', f'troop_get_slot :l5 {S3} {CP + CPW * r + 1}', f'troop_get_slot :l6 {S3} {CP + CPW * r + 2}', f'troop_get_slot :l7 {S3} {CP + CPW * r + 3}', f'store_add :l8 {C0} :l7', *[x for c in (C.CMD_SIEGE, C.CMD_DEFEND, C.CMD_ATTACK) for x in ('try_begin', f'eq :l4 {c}', 'str_store_troop_name 1 :l8', 'str_store_party_name 2 :l5', 'assign reg1 :l6', *row(f'omcs_co_{c}', 'l', 484 - 50 * r, UC + r, [f'eq omcs_co_sel {r}']), 'end_try')], 'end_try']
    ld += ['try_begin', 'gt :l1 0', 'val_clamp omcs_co_grp 0 :l1', *A.at(':l9', GL, 'omcs_co_grp'), 'call_script omcs_gr_power :l9', 'assign :l10 reg0', 'call_script omcs_gr_name :l9', 'assign reg1 :l10', *text('omcs_co_to', 66, 276), *tbutton('omcs_ls_next', 842, 276, UC + 3, 96), ELSE, *text('omcs_co_nogrp', 66, 276), 'end_try',
           'try_begin', 'gt :l2 0', 'gt :l1 0', *O.icon(mesh, place, 'order', 222, 27, 36),
           *text('omcs_co_hint', 500, 204, O.TF_CENTER), *O.size(880), *O.color(O.MUTED), *keep(st), *gbutton('omcs_co_go', 340, 24, UC + 4, 170, 42), *gbutton('omcs_co_back', 660, 24, UC + 5, 170, 42),
           ELSE, 'assign omcs_co_sel -1', *gbutton('omcs_co_back', 500, 24, UC + 5, 170, 42), 'end_try']
    ev = ['store_trigger_param_1 :l0', *[x for r in range(3) for x in on(UC + r, ['!eq :l2 -1', f'assign omcs_co_sel {r}', me[COUNCIL]])], *on(UC + 3, ['!eq :l2 -1', f'troop_get_slot :l6 {S3} {GL_N}', 'val_max :l6 1', 'val_add omcs_co_grp 1', 'val_mod omcs_co_grp :l6', me[COUNCIL]]),
          *on(UC + 4, ['!eq :l2 -1', f'troop_get_slot :l7 {S3} {GL_N}', f'troop_get_slot :l8 {S3} {CP_N}', 'try_begin', 'eq :l7 0', *bad(20, st), ELSE, '!is_between omcs_co_sel 0 :l8', *bad(19, st), ELSE, f'store_mul :l9 omcs_co_sel {CPW}', *A.at(':l10', CP, ':l9'), *A.at(':l11', CP + 1, ':l9'), *A.at(':l12', GL, 'omcs_co_grp'), 'call_script omcs_gr_order :l12 :l10 :l11 0', 'assign :l6 reg0',
                       'try_begin', 'eq :l6 0', 'assign omcs_gr_sel :l12', 'assign omcs_gr_mem -1', 'assign omcs_gp_page 0', 'assign omcs_gr_back 0', 'assign oso_confirm 0', name1, *A.disp(':l10', len(D.NAMES_CMD), lambda n: [f'str_store_string 3 qstr_omcs_oc_{n}']), f'display_message qstr_oso_omcs_gd_set {O.NOTE_NEWS}', me[GROUP], ELSE, *why(':l6', st), 'end_try', 'end_try']), *on(UC + 5, go)]
    out[COUNCIL] = (ld, esc(go), ev)
    return out
