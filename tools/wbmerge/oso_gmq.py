"""OSO_21 치트: 기사단 관계(친밀도)와 기사단장 퀘스트 진행 관리(docs/oso/OSO_21_ORDER_QUEST_CHEAT.md, 결정 A130).

진입: 모드 옵션 → 기사단 요새 → 치트 → '기사단 관계와 퀘스트' → prsnt_oso_gmq. 새 전역 변수 없음.
화면 상태는 trp_oso_store_3 슬롯: 오버레이 0~79(다른 화면과 같은 칸, 열 때마다 비움), 고른 기사단 SEL(0~18), 쪽 PAGE, 확인 대기 CONFIRM.

원본 구조(조사 2026-12-03, 설치본 od8 역해석):
  관계      세력 관계(fac_player_faction·fac_player_supporters_faction·fac_player_knights 셋을 같은 값으로, 원본 change_player_relation_with_faction과 같음).
            계급 점수를 얻을 때 배율((관계 + 100)%), 0보다 낮으면 소속 기사단 기사와 대화할 때 제명.
  소속      trp_player 슬롯 162 = 기사 병종(하나뿐, 원본 가입 대화는 슬롯이 0일 때만).
  계급      세력 슬롯 72(1~6, 7 = 기사단장), 계급 점수 슬롯 71(30·60·100·150·220·300 경계).
  퀘스트    qst_order_grandmaster 하나(게임 전체). 슬롯 11 단계, 6 맡긴 기사(병종), 12 시작 거점, 1 요새 근처 거점.
            0 → 1: 소속 기사단 지부가 있는 도시·성의 영주 회관에 들어갈 때(계급 6, 점수 300 이상, 단계 0) 습격 미션 → 퀘스트 시작
            1 → 2: 회관에서 맡긴 기사단 기사와 대화        2 → 3: 술집 여행자(100 디나르), 요새 위치를 시작 거점 가까이로
            3 → 4: 기사와 대화(요새 보이기, 지원병 교환)  4 → 5: 요새 공격 승리(소속 기사단이 요새 주인)
            5 → 6: 기사와 대화(기사단장, 계급 7, 재건 60일, 주둔군)
치트의 '다음 단계'는 대화·전투 없이 그 단계의 원본 결과 연산만 한다(습격 미션의 명성 +-10, 3 → 4의 지원병 교환은 하지 않는다).
되돌리기는 1~4단계만(5단계부터는 요새 주인·주둔군이 바뀌어 다시 하면 요새가 옮겨지고 주둔군이 지워진다).
소속 바꾸기는 퀘스트가 없을 때(단계 0)만: 진행 중에 바꾸면 요새 주인(소속)과 기사단장(맡긴 기사단)이 갈라진다.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from oso_const import *  # noqa: E402,F401,F403
from oso_ui import *  # noqa: E402,F401,F403

PRSNT = 'prsnt_oso_gmq'
S3 = STORES[2]
SEL, PAGE, CONFIRM = 96, 97, 98          # trp_oso_store_3(설정 파일 95, 기사단 목록 100~와 겹치지 않음)
N_ORD = 19                               # 일반 기사단(trp_dragon_knight ~ trp_kraken_knight). 개인 기사단은 계급·퀘스트가 없다
PER_PAGE = 10
REL_STEPS = (-10, -1, 1, 10)
PTS_STEP = 50
Q = GM_QUEST
K0, K_END, D0 = 'trp_dragon_knight', 'trp_player_knight', 'trp_dragon_drake'
CF_STEP, CF_RESET, CF_JOIN, CF_LEAVE, CF_FIN = 1, 2, 3, 4, 5
OPEN_SLOT = 50                           # 치트 화면(trp_oso_store_1 화면 슬롯)의 이 화면 버튼: 치트 40~48, OMCS 예산 49
SCRIPTS = ['oso_gq_rel', 'oso_gq_pts', 'oso_gq_rank', 'oso_gq_join', 'oso_gq_leave', 'oso_gq_step', 'oso_gq_reset', 'oso_gq_rebuild']
STAGES = ['퀘스트 없음', '회관에서 기사와 이야기', '술집 여행자에게 묻기', '기사에게 보고', '뱀 요새 공격', '점령 보고', '기사단장(완료)']
TEXTS_GQ = [('gq_open', '기사단 관계와 퀘스트'), ('gq_title', '기사단 관계와 퀘스트'),
            ('gq_page', '{reg1}/{reg2}쪽'), ('gq_prev', '이전'), ('gq_next', '다음'),
            ('gq_row_name', '{!}{s1}'), ('gq_row_info', '관계 {reg1} / {reg2}급'),
            ('gq_name', '{!}{s1}'), ('gq_member', '소속 기사단'), ('gq_nomember', '소속 아님'),
            ('gq_rel', '관계 {reg1}'), *[(f'gq_rel{i}', f'{d:+d}') for i, d in enumerate(REL_STEPS)],
            ('gq_rank', '계급 {s2} ({reg1})'), ('gq_none', '없음'), ('gq_rank_dn', '-1'), ('gq_rank_up', '+1'),
            ('gq_pts', '계급 점수 {reg1} (다음까지 {reg2})'), ('gq_pts_max', '계급 점수 {reg1}'), ('gq_pts_dn', f'-{PTS_STEP}'), ('gq_pts_up', f'+{PTS_STEP}'),
            ('gq_chap', '지부 거점 {reg1}곳'), ('gq_join', '소속으로 정하기'), ('gq_leave', '소속 해제'),
            ('gq_lock', '퀘스트 진행 중: 소속 변경 불가'), ('gq_rel_note', '관계가 0보다 낮으면 소속 기사단이 제명함'),
            ('gq_q_head', '기사단장 퀘스트(게임 전체에 하나)'),
            ('gq_stage', '{reg1}/6단계: {s3}'), *[(f'gq_st{i}', t) for i, t in enumerate(STAGES)],
            ('gq_giver', '맡긴 기사단: {s4}'), ('gq_giver0', '맡긴 기사단: 없음'),
            ('gq_where', '시작 거점 {s5}, 요새 근처 {s4}'), ('gq_where1', '시작 거점 {s5}'),
            ('gq_rebuild', '요새 재건 {reg1}일 남음'), ('gq_rebuilt', '요새 재건 끝'),
            ('gq_need', '다음 단계는 소속 기사단이 있어야 함'),
            ('gq_step', '다음 단계로'), ('gq_reset', '처음으로'), ('gq_fin', '재건 끝내기'), ('gq_back', '뒤로'),
            ('gq_cf_step', '기사단장 퀘스트를 {reg1}단계로 진행합니다: {s3}'), ('gq_cf_step2', '대화와 전투 없이 그 단계의 결과만 적용합니다'),
            ('gq_cf_reset', '기사단장 퀘스트를 처음(0단계)으로 되돌립니다'), ('gq_cf_reset2', '진행 중인 퀘스트가 취소되고 0단계로 돌아갑니다'),
            ('gq_cf_join', '{s1}을 소속 기사단으로 정합니다'), ('gq_cf_join2', '원본 가입 시험과 관계 변화는 없습니다'),
            ('gq_cf_leave', '소속 기사단에서 나옵니다'), ('gq_cf_leave2', '원본 탈퇴의 명예와 관계 감소는 없습니다'),
            ('gq_m_rel', '{s1} 관계 {reg1} -> {reg2}'), ('gq_m_pts', '{s1} 계급 점수 {reg1} -> {reg2}'), ('gq_m_rank', '{s1} 계급 {reg1} -> {reg2}'),
            ('gq_m_gm', '기사단장의 계급은 바꿀 수 없습니다'),
            ('gq_m_join', '소속 기사단: {s1}'), ('gq_m_leave', '소속 기사단이 없습니다'),
            ('gq_m_busy', '기사단장 퀘스트가 진행 중이거나 끝나 소속을 바꿀 수 없습니다'),
            ('gq_m_step', '기사단장 퀘스트 {reg1}단계: {s3}'), ('gq_m_nomem', '소속 기사단이 없어 진행할 수 없습니다'),
            ('gq_m_reset', '기사단장 퀘스트를 처음으로 되돌렸습니다'), ('gq_m_noreset', '5단계부터는 되돌릴 수 없습니다'),
            ('gq_m_fin', '요새 재건을 끝냈습니다'),
            ('gq_list_head', '기사단 목록'), ('gq_row_name_mem', '* {s1}'), ('gq_mem_legend', '* 표시: 현재 소속 기사단'),
            ('gq_top_mem', '현재 소속: {s0}'), ('gq_top_mem0', '현재 소속: 없음'), ('gq_top_q', '퀘스트 {reg1}/6단계: {s3}'),
            ('gq_rank_gm', '기사단장 계급 고정'), ('gq_lock_done', '기사단장 완료: 소속 변경 불가'),
            ('gq_target_same', '현재 소속(진행 대상): {s0}'), ('gq_target_diff', '진행 대상(소속): {s0} (선택과 다름)'),
            ('gq_target_none', '현재 소속 기사단: 없음'), ('gq_next_st', '다음({reg2}단계): {s3}'),
            ('gq_next_s4_same', '다음(5단계): {s0} 점령'), ('gq_next_s4_diff', '다음(5단계): {s0} 점령 (선택과 다름)'),
            ('gq_all_done', '퀘스트와 요새 재건이 모두 끝났습니다.'),
            ('gq_cf_step_mem', '현재 소속 기사단: {s0}'), ('gq_cf_step_diff', '진행 기사단(현재 소속): {s0} (고른 기사단과 다름)'),
            ('gq_cf_step_nomem', '현재 소속 기사단: 없음'),
            ('gq_cf_reset2_s4', '진행 기록이 지워지고 요새가 다시 숨겨집니다'),
            ('gq_cf_fin', '요새 재건을 즉시 끝냅니다 ({reg1}일 남음)'), ('gq_cf_fin2', '장면이 완공 상태로 바뀌며 되돌릴 수 없습니다'),
            ('gq_list_head_mem', '기사단 목록 (* 소속)')]
TEXT_OF.update({f'oso_{k}': v for k, v in TEXTS_GQ})
TITLE_ICON['gq_title'] = 'grandmaster'
MSG = NOTE_NEWS      # 이 화면의 스크립트만 쓰는 알림이라 양피지 위 색
TF_RIGHT = 8
RANK_PTS = 71                            # 세력 슬롯: 계급 점수


def stage_text(dst, reg):
    """{reg} 단계 문구를 s{dst}에. 빠른 문자열은 번호를 변수로 넘기면 종류 표시가 빠져 일반 문자열로 읽히므로 분기로 고른다."""
    ops = ['try_begin']
    for i in range(len(STAGES)):
        ops += ([ELSE] if i else []) + [f'eq {reg} {i}', f'str_store_string {dst} qstr_oso_gq_st{i}']
    return ops + ['end_try']


def scripts():
    """스크립트 본문(문자열 연산). 결과 reg0: 1 바꿈, 0 못 함(알림을 이미 띄움)."""
    B = {}
    rel = [f'store_relation :l2 :l0 fac_player_supporters_faction']
    B['oso_gq_rel'] = ['store_script_param_1 :l0', 'store_script_param_2 :l1', *rel, 'assign reg1 :l2', 'val_add :l2 :l1', 'val_clamp :l2 -100 101',
                       *[f'set_relation :l0 {f} :l2' for f in ('fac_player_faction', 'fac_player_supporters_faction', 'fac_player_knights')],
                       'assign reg2 :l2', 'str_store_faction_name 1 :l0', f'display_message qstr_oso_gq_m_rel {MSG}', 'assign reg0 1']
    B['oso_gq_pts'] = ['store_script_param_1 :l0', 'store_script_param_2 :l1', f'faction_get_slot :l2 :l0 {RANK_PTS}', 'assign reg1 :l2',
                       'val_add :l2 :l1', 'val_clamp :l2 0 100001', f'faction_set_slot :l0 {RANK_PTS} :l2',
                       'assign reg2 :l2', 'str_store_faction_name 1 :l0', f'display_message qstr_oso_gq_m_pts {MSG}', 'assign reg0 1']
    B['oso_gq_rank'] = ['store_script_param_1 :l0', 'store_script_param_2 :l1', f'faction_get_slot :l2 :l0 {SLOT_RANK}', 'assign reg0 0',
                        'try_begin', 'ge :l2 7', f'display_message qstr_oso_gq_m_gm {MSG}',
                        ELSE, 'assign reg1 :l2', 'val_add :l2 :l1', 'val_clamp :l2 0 7', f'faction_set_slot :l0 {SLOT_RANK} :l2',
                        'assign reg2 :l2', 'str_store_faction_name 1 :l0', f'display_message qstr_oso_gq_m_rank {MSG}', 'assign reg0 1', 'end_try']
    busy = [f'quest_get_slot :l9 {Q} 11', 'assign reg0 0', 'try_begin', '!eq :l9 0', f'display_message qstr_oso_gq_m_busy {MSG}']
    B['oso_gq_join'] = ['store_script_param_1 :l0', *busy,
                        ELSE, f'troop_set_slot trp_player {SLOT_ORDER} :l0', 'store_faction_of_troop :l1 :l0', f'faction_get_slot :l2 :l1 {SLOT_RANK}',
                        'val_max :l2 1', f'faction_set_slot :l1 {SLOT_RANK} :l2', 'str_store_faction_name 1 :l1', f'display_message qstr_oso_gq_m_join {MSG}',
                        'assign reg0 1', 'end_try']
    B['oso_gq_leave'] = [*busy, ELSE, f'troop_set_slot trp_player {SLOT_ORDER} 0', f'display_message qstr_oso_gq_m_leave {MSG}', 'assign reg0 1', 'end_try']
    note = lambda q: [f'str_store_string 3 {q}', f'add_quest_note_from_sreg {Q} 2 3 0', f'display_message str_quest_log_updated {MSG}']  # noqa: E731
    drake = lambda dst, k: [f'store_sub {dst} {k} {K0}', f'val_add {dst} {D0}']  # noqa: E731
    member = ['is_between :l1 trp_dragon_knight trp_player_knight']
    B['oso_gq_step'] = [
        f'quest_get_slot :l0 {Q} 11', f'troop_get_slot :l1 trp_player {SLOT_ORDER}', 'assign reg0 0',
        'try_begin', 'eq :l0 0', *member,
        # 원본 시작 조건(계급 6, 점수 300)을 맞춘다(원본 시험 메뉴 camp_vader_gmquest_1과 같은 값)
        'store_faction_of_troop :l2 :l1', f'faction_get_slot :l3 :l2 {SLOT_RANK}', 'val_max :l3 6', f'faction_set_slot :l2 {SLOT_RANK} :l3',
        f'faction_get_slot :l3 :l2 {RANK_PTS}', 'val_max :l3 300', f'faction_set_slot :l2 {RANK_PTS} :l3',
        'assign :l4 -1', f'try_for_range :l5 {CENTERS[0]} {VILLAGE_FROM}', 'eq :l4 -1', f'party_slot_eq :l5 289 :l1', 'assign :l4 :l5', 'end_try',
        'try_begin', 'eq :l4 -1', f'assign :l4 {CENTERS[0]}', 'end_try',
        f'quest_set_slot {Q} 11 1', f'quest_set_slot {Q} 12 :l4',
        # 습격 미션 뒤 메뉴(grandmaster_ambush_won/lost)의 퀘스트 시작
        'str_store_faction_name 9 :l2', f'setup_quest_text {Q}', 'str_store_string 2 qstr_Speak_to_the_Order_r', f'call_script start_quest {Q} :l1',
        ELSE, 'eq :l0 1', f'quest_set_slot {Q} 11 2', *note('qstr_Question_travelers_i'),
        ELSE, 'eq :l0 2',
        # 술집 여행자 대화: 시작 거점에서 가장 가까운 요새 자리로 요새를 옮기고, 요새에서 가장 가까운 거점을 기록
        # (최종 검수 OSX-C09: 이 분기와 다음 분기는 거점·거리를 :l10·:l11에 둔다. :l0(단계)·:l1(소속)을 덮어쓰면 끝의 '단계가 바뀌었나' 비교가 틀린다)
        f'quest_get_slot :l10 {Q} 12', 'assign :l11 1000000', 'assign :l2 -1', 'store_add :l3 p_stronghold_pos1 6',
        'try_for_range :l4 p_stronghold_pos1 :l3', 'store_distance_to_party_from_party :l5 :l10 :l4', '!ge :l5 :l11', 'assign :l11 :l5', 'assign :l2 :l4', 'end_try',
        'party_get_position 0 :l2', f'party_set_position {SH} 0',
        'assign :l11 1000000', 'assign :l6 -1',
        f'try_for_range :l7 {CENTERS[0]} {CENTERS[1]}', f'store_distance_to_party_from_party :l5 :l7 {SH}', '!ge :l5 :l11', 'assign :l11 :l5', 'assign :l6 :l7', 'end_try',
        f'quest_set_slot {Q} 1 :l6', 'str_store_party_name 8 :l6', f'quest_set_slot {Q} 11 3', *note('qstr_Report_back_to_the_O'),
        ELSE, 'eq :l0 3', f'party_set_flags {SH} 256 0', f'quest_get_slot :l10 {Q} 1', 'str_store_party_name 8 :l10', f'quest_set_slot {Q} 11 4', *note('qstr_Find_and_destroy_the'),
        ELSE, 'eq :l0 4', *member,
        # 요새 공격 승리 메뉴(stronghold_victory)
        *drake(':l7', ':l1'), 'store_faction_of_troop :l2 :l1', 'faction_set_slot :l2 49 :l7', f'party_set_faction {SH} :l2',
        f'party_set_name {SH} qstr_Order_Stronghold', f'party_set_flags {SH} 16384 1', f'party_clear {SH}',
        f'party_add_members {SH} :l1 10', f'party_add_members {SH} :l7 20', f'party_add_prisoners {SH} trp_snake_follower 20',
        f'quest_set_slot {Q} 11 5', *note('qstr_Report_news_of_your_'),
        ELSE, 'eq :l0 5',
        # 기사단장 추대 대화(close_window.67): 맡긴 기사(슬롯 6)의 기사단
        f'quest_get_slot :l8 {Q} 6', 'store_faction_of_troop :l9 :l8',
        f'quest_set_slot {Q} 11 6', f'call_script succeed_quest {Q}', f'call_script end_quest {Q}', 'add_xp_to_troop 5000 trp_player',
        'call_script change_player_relation_with_faction :l9 12', 'call_script change_troop_renown trp_player 100', 'call_script change_player_honor 7',
        f'faction_set_slot :l9 {SLOT_RANK} 7', 'play_sound snd_achievement_screen_fanfare', 'val_or g_achieve_bits_delay_popup 134217728',
        f'assign {REBUILD_VAR} 60', *drake(':l7', ':l8'), f'party_clear {SH}', f'party_add_members {SH} :l8 50', f'party_add_members {SH} :l7 80',
        f'party_add_members {SH} trp_mercenary_armcrossbow 100', f'party_add_members {SH} trp_mercenary_swordsman 100', f'party_add_prisoners {SH} trp_snake_follower 20',
        'end_try',
        # 결과: 단계가 바뀌었으면 알림
        f'quest_get_slot :l1 {Q} 11',
        'try_begin', '!eq :l1 :l0', 'assign reg0 1', 'assign reg1 :l1', *stage_text(3, ':l1'), f'display_message qstr_oso_gq_m_step {MSG}',
        ELSE, '!ge :l0 6', f'display_message qstr_oso_gq_m_nomem {MSG}', 'end_try']
    B['oso_gq_reset'] = [f'quest_get_slot :l0 {Q} 11', 'assign reg0 0',
                         'try_begin', 'is_between :l0 1 5', f'call_script end_quest {Q}', f'quest_set_slot {Q} 11 0',
                         'try_begin', 'eq :l0 4', f'party_set_flags {SH} 256 1', 'end_try',      # 3 -> 4가 요새를 보이게 했으면 다시 숨긴다
                         f'display_message qstr_oso_gq_m_reset {MSG}', 'assign reg0 1',
                         ELSE, 'ge :l0 5', f'display_message qstr_oso_gq_m_noreset {MSG}', 'end_try']
    # 재건: 원본 단순 트리거 #90이 0일에 하는 일
    B['oso_gq_rebuild'] = ['assign reg0 0', 'try_begin', f'quest_slot_eq {Q} 11 6', f'gt {REBUILD_VAR} 0', f'assign {REBUILD_VAR} 0',
                           f'party_set_slot {SH} 10 scn_order_stronghold_exterior', f'party_set_slot {SH} 11 scn_castle_6_interior',
                           f'display_message qstr_Your_Order_Stronghol {MSG}', 'play_sound snd_bellchant', f'display_message qstr_oso_gq_m_fin {MSG}', 'assign reg0 1', 'end_try']
    return B



def presentation(mesh, text, place):
    """화면(load, run, event)."""
    keep3 = lambda slot: [f'troop_set_slot {S3} {slot} reg20']  # noqa: E731
    _, _, tbutton, gbutton, panel, _, ptext = ui_kit(mesh, text, place, keep3)
    ok_s, cancel_s = CONFIRM_SLOTS
    me = f'start_presentation {PRSNT}'
    back = f'start_presentation {CHEAT}'

    def on3(slot, acts):
        return [f'troop_get_slot :l2 {S3} {slot}', 'try_begin', 'eq :l0 :l2', *acts, 'end_try']
    st = lambda k, v: [f'troop_set_slot {S3} {k} {v}']  # noqa: E731
    ld = ['presentation_set_duration 999999', 'set_fixed_point_multiplier 1000', *frame(mesh, place, TITLE_ICON['gq_title'], foot=True),
          *text('gq_title', 500, 690, TF_CENTER | TF_OUTLINE),
          *[f'troop_set_slot {S3} {k} -1' for k in range(80)], f'troop_set_slot {S3} {ok_s} -1', f'troop_set_slot {S3} {cancel_s} -1',
          f'troop_get_slot :l30 {S3} {SEL}', f'val_clamp :l30 0 {N_ORD}', f'troop_get_slot :l31 {S3} {PAGE}', f'val_clamp :l31 0 {(N_ORD - 1) // PER_PAGE + 1}',
          f'troop_get_slot :l32 {S3} {CONFIRM}', f'quest_get_slot :l33 {Q} 11', 'val_clamp :l33 0 7', f'troop_get_slot :l34 trp_player {SLOT_ORDER}',
          f'store_add :l35 {K0} :l30', 'store_faction_of_troop :l36 :l35',
          # 화면 문구의 문자열 레지스터(최종 검수 OSX-C10, OSO_10_UI_UX 2절: s6~s8을 쓰지 않는다):
          # s0 소속 기사단 이름(화면을 그리는 내내 쓴다. 이 화면에는 글자 상자가 없어 s0이 바뀌지 않는다), s1 이름, s2 계급, s3 단계 문구(지금·다음, 쓰기 직전에 채운다),
          # s4 맡긴 기사단 → 요새 근처 거점(차례로, 쓰기 직전에 채운다), s5 시작 거점
          'assign :l25 0', 'try_begin', f'is_between :l34 {K0} {K_END}', 'store_faction_of_troop :l26 :l34', 'str_store_faction_name 0 :l26', 'assign :l25 1', 'end_try',
          'try_begin', 'eq :l32 0',
          # 상단 요약 띠: 현재 소속 기사단과 퀘스트 단계 상시 표시
          'try_begin', 'eq :l25 1', *text('gq_top_mem', 60, 648), *size(920), *color(GREEN),
          ELSE, *text('gq_top_mem0', 60, 648), *size(920), *color(MUTED), 'end_try',
          'assign reg1 :l33', *stage_text(3, ':l33'), *text('gq_top_q', 940, 648, TF_RIGHT), *size(920),
          'try_begin', 'eq :l33 6', *color(GREEN), ELSE, 'gt :l33 0', *color(RED), ELSE, *color(MUTED), 'end_try',
          *rule(mesh, place, 50, 636, 900),
          # 왼쪽: 기사단 목록(쪽 넘김)
          *card(mesh, place, 50, 192, 375, 434),
          *list_well(mesh, place, 's', 540, PER_PAGE, 37),
          *text('gq_list_head_mem', 62, 590), *color(MUTED), *size(880),
          'store_add reg1 :l31 1', f'assign reg2 {(N_ORD - 1) // PER_PAGE + 1}', *text('gq_page', 320, 590, TF_RIGHT), *color(MUTED), *size(880),
          'try_begin', 'gt :l31 0', *tbutton('gq_prev', 330, 590, 1, 80), 'end_try',
          'try_begin', f'!ge :l31 {(N_ORD - 1) // PER_PAGE}', *tbutton('gq_next', 330, 590, 2, 80), 'end_try']
    for i in range(PER_PAGE):
        y = 540 - 37 * i
        ld += [f'store_mul :l37 :l31 {PER_PAGE}', f'val_add :l37 {i}', 'try_begin', f'!ge :l37 {N_ORD}',
               f'store_add :l38 {K0} :l37', 'store_faction_of_troop :l39 :l38', 'str_store_faction_name 1 :l39',
               'store_relation reg1 :l39 fac_player_supporters_faction', f'faction_get_slot reg2 :l39 {SLOT_RANK}',
               *row_button(mesh, place, 's', y, ['eq :l30 :l37']), *keep3(10 + i),
               'try_begin', 'eq :l34 :l38', *text('gq_row_name_mem', 88, y), ELSE, *text('gq_row_name', 88, y), 'end_try', *size(840),
               'try_begin', 'eq :l30 :l37', f'overlay_set_color reg20 {ROW_SEL}', ELSE, 'eq :l34 :l38', f'overlay_set_color reg20 {GREEN}', 'end_try',      # 소속 기사단은 초록
               *text('gq_row_info', 387, y, TF_RIGHT), *size(800),
               'try_begin', 'eq :l30 :l37', f'overlay_set_color reg20 {ROW_SEL}', ELSE, 'eq :l34 :l38', f'overlay_set_color reg20 {GREEN}', 'end_try',
               'end_try']
    # 범례는 알림 구역(x 20~360, y 85~190)을 피해 목록 카드 머리줄(gq_list_head_mem)에 둔다
    # 오른쪽 위: 고른 기사단
    x0, xb = 462, 930           # 글자 왼쪽, 버튼 줄 오른쪽 끝
    bw = 68
    bx = lambda k, n: xb - (n - k) * bw - (n - 1 - k) * 6  # noqa: E731     (n개 버튼 중 k번째의 왼쪽 끝)
    ld += [*card(mesh, place, 442, 374, 508, 252),
           *icon(mesh, place, 'order', x0, 586, 30),
           'str_store_faction_name 1 :l36', *text('gq_name', 490, 590), *size(1050),
           'try_begin', 'eq :l34 :l35', *text('gq_member', xb, 592, TF_RIGHT), *color(GREEN), ELSE, *text('gq_nomember', xb, 592, TF_RIGHT), *color(MUTED), 'end_try', *size(900),
           *rule(mesh, place, x0, 578, 468),
           *icon(mesh, place, 'relation', x0, 536, 28),
           'store_relation reg1 :l36 fac_player_supporters_faction', 'assign :l24 reg1', *text('gq_rel', 488, 540), *size(950),
           'try_begin', '!ge :l24 0', *color(RED), ELSE, 'ge :l24 10', *color(GREEN), 'end_try',
           *[x for k in range(len(REL_STEPS)) for x in tbutton(f'gq_rel{k}', bx(k, 4), 540, 20 + k, bw)],
           f'faction_get_slot reg1 :l36 {SLOT_RANK}', 'store_sub :l29 reg1 1', 'val_clamp :l29 0 7', 'val_add :l29 str_order_rank_1', 'str_store_string 2 :l29',
           'try_begin', 'eq reg1 0', 'str_store_string 2 qstr_oso_gq_none', 'end_try',
           *text('gq_rank', x0, 498), *size(950),
           'try_begin', '!ge reg1 7', *tbutton('gq_rank_dn', bx(2, 4), 498, 24, bw), *tbutton('gq_rank_up', bx(3, 4), 498, 25, bw),
           ELSE, *text('gq_rank_gm', xb, 498, TF_RIGHT), *size(860), *color(MUTED), 'end_try',
           f'faction_get_slot reg1 :l36 {RANK_PTS}', 'assign reg2 -1',
           *[x for b in (300, 220, 150, 100, 60, 30) for x in ('try_begin', f'!ge reg1 {b}', f'store_sub reg2 {b} reg1', 'end_try')],
           'try_begin', 'ge reg2 0', *text('gq_pts', x0, 456), ELSE, *text('gq_pts_max', x0, 456), 'end_try', *size(920),
           *tbutton('gq_pts_dn', bx(2, 4), 456, 26, bw), *tbutton('gq_pts_up', bx(3, 4), 456, 27, bw),
           'assign reg1 0', f'try_for_range :l29 {CENTERS[0]} {VILLAGE_FROM}', 'party_slot_eq :l29 289 :l35', 'val_add reg1 1', 'end_try',
           *text('gq_chap', x0, 416), *size(920),
           'try_begin', 'eq :l33 0',
           'try_begin', 'eq :l34 :l35', *gbutton('gq_leave', 840, 406, 28, 180, 38), *color(RED), ELSE, *gbutton('gq_join', 840, 406, 28, 180, 38), 'end_try',
           ELSE, 'eq :l33 6', *text('gq_lock_done', xb, 416, TF_RIGHT), *size(840), *color(MUTED),
           ELSE, *text('gq_lock', xb, 416, TF_RIGHT), *size(840), *color(MUTED), 'end_try',
           *text('gq_rel_note', x0, 378), *size(840),
           'try_begin', 'eq :l34 :l35', '!ge :l24 0', *color(RED), ELSE, *color(MUTED), 'end_try',
           # 오른쪽 아래: 기사단장 퀘스트
           *card(mesh, place, 442, 96, 508, 266),
           *icon(mesh, place, 'quest', x0, 324, 30),
           *text('gq_q_head', 490, 328), *size(950), *rule(mesh, place, x0, 316, 468),
           'assign reg1 :l33', *stage_text(3, ':l33'), *text('gq_stage', x0, 286), *size(950),
           'try_begin', 'eq :l33 6', *color(GREEN), 'end_try',
           f'quest_get_slot :l29 {Q} 6',
           'try_begin', 'eq :l33 0',
           'try_begin', 'eq :l25 1', 'eq :l34 :l35', *text('gq_target_same', x0, 256), *size(900), *color(GREEN),
           ELSE, 'eq :l25 1', *text('gq_target_diff', x0, 256), *size(840), *color(RED),
           ELSE, *text('gq_target_none', x0, 256), *size(900), *color(RED), 'end_try',
           ELSE,
           'try_begin', f'is_between :l29 {K0} {K_END}', 'store_faction_of_troop :l28 :l29', 'str_store_faction_name 4 :l28', *text('gq_giver', x0, 256),
           ELSE, *text('gq_giver0', x0, 256), 'end_try', *size(900),
           'end_try',
           'try_begin', '!ge :l33 6',
           'try_begin', 'eq :l33 4', 'eq :l25 1', 'eq :l34 :l35', *text('gq_next_s4_same', x0, 226), *size(880), *color(GREEN),
           ELSE, 'eq :l33 4', 'eq :l25 1', *text('gq_next_s4_diff', x0, 226), *size(840), *color(RED),
           ELSE, 'store_add reg2 :l33 1', *stage_text(3, 'reg2'), *text('gq_next_st', x0, 226), *size(880), *color(MUTED), 'end_try',
           ELSE, f'assign reg1 {REBUILD_VAR}', 'try_begin', 'gt reg1 0', *text('gq_rebuild', x0, 226), *size(900),
           ELSE, *text('gq_rebuilt', x0, 226), *size(900), *color(GREEN), 'end_try', 'end_try',
           'try_begin', 'eq :l33 0', *text('gq_giver0', x0, 196), *size(880), *color(MUTED),
           ELSE, f'quest_get_slot :l29 {Q} 12', f'is_between :l29 {CENTERS[0]} {CENTERS[1]}', 'str_store_party_name 5 :l29',
           'try_begin', 'ge :l33 3', f'quest_get_slot :l28 {Q} 1', f'is_between :l28 {CENTERS[0]} {CENTERS[1]}', 'str_store_party_name 4 :l28', *text('gq_where', x0, 196),
           ELSE, *text('gq_where1', x0, 196), 'end_try', *size(880), *color(MUTED), 'end_try',
           *rule(mesh, place, x0, 174, 468),
           # 버튼 줄: 동적 중앙 배치(1버튼/2버튼), 아이콘·경고색
           'assign :l27 0', 'try_begin', 'eq :l25 1', 'assign :l27 1', ELSE, 'is_between :l33 1 4', 'assign :l27 1', ELSE, 'eq :l33 5', 'assign :l27 1', 'end_try',
           'try_begin', 'is_between :l33 1 5',
           'try_begin', 'eq :l27 1',
           *icon(mesh, place, 'quest_step', 476, 117, 34), *gbutton('gq_step', 596, 114, 30, 176, 42),
           *icon(mesh, place, 'reset', 696, 117, 34, RED), *gbutton('gq_reset', 816, 114, 31, 176, 42), *color(RED),
           ELSE,
           *text('gq_need', x0, 126), *size(800), *color(RED),
           *icon(mesh, place, 'reset', 736, 117, 34, RED), *gbutton('gq_reset', 848, 114, 31, 164, 42), *color(RED), 'end_try',
           ELSE, '!ge :l33 6',
           'try_begin', 'eq :l27 0', *text('gq_need', 696, 126, TF_CENTER), *size(880), *color(RED),
           ELSE, *icon(mesh, place, 'quest_step', 569, 117, 34), *gbutton('gq_step', 696, 114, 30, 190, 42), 'end_try',
           ELSE,
           'try_begin', f'gt {REBUILD_VAR} 0', *icon(mesh, place, 'rebuild', 569, 117, 34), *gbutton('gq_fin', 696, 114, 32, 190, 42),
           ELSE, *text('gq_all_done', 696, 126, TF_CENTER), *size(900), *color(GREEN), 'end_try', 'end_try',
           *gbutton('gq_back', 500, 24, 33, 190, 42),
           ELSE,
           # 확인 패널
           *panel(['try_begin', f'eq :l32 {CF_STEP}', 'store_add reg1 :l33 1', *stage_text(3, 'reg1'),
                   *ptext('gq_cf_step', 500, 446), *size(920),
                   'try_begin', 'eq :l25 1', 'eq :l34 :l35', *ptext('gq_cf_step_mem', 500, 404), *size(920), *color(GREEN),
                   ELSE, 'eq :l25 1', *ptext('gq_cf_step_diff', 500, 404), *size(920), *color(RED),
                   ELSE, *ptext('gq_cf_step_nomem', 500, 404), *size(920), *color(MUTED), 'end_try',
                   *ptext('gq_cf_step2', 500, 362), *size(900), *color(MUTED),
                   ELSE, f'eq :l32 {CF_RESET}', *ptext('gq_cf_reset'),
                   'try_begin', 'eq :l33 4', *ptext('gq_cf_reset2_s4', 500, POPUP_TEXT_Y - 40), ELSE, *ptext('gq_cf_reset2', 500, POPUP_TEXT_Y - 40), 'end_try', *color(RED),
                   ELSE, f'eq :l32 {CF_JOIN}', 'str_store_faction_name 1 :l36', *ptext('gq_cf_join'), *ptext('gq_cf_join2', 500, POPUP_TEXT_Y - 40),
                   ELSE, f'eq :l32 {CF_FIN}', f'assign reg1 {REBUILD_VAR}', *ptext('gq_cf_fin'), *ptext('gq_cf_fin2', 500, POPUP_TEXT_Y - 40), *color(RED),
                   ELSE, *ptext('gq_cf_leave'), *ptext('gq_cf_leave2', 500, POPUP_TEXT_Y - 40), *color(RED), 'end_try']),
           'end_try']
    run = ['try_begin', 'key_clicked 1', f'troop_get_slot :l0 {S3} {CONFIRM}',
           'try_begin', 'gt :l0 0', *st(CONFIRM, 0), me, ELSE, back, 'end_try', 'end_try']
    sel = f'troop_get_slot :l30 {S3} {SEL}'
    fac = [sel, f'store_add :l35 {K0} :l30', 'store_faction_of_troop :l36 :l35']
    ev = ['store_trigger_param_1 :l0', 'store_trigger_param_2 :l1', *fac, f'troop_get_slot :l31 {S3} {PAGE}', f'troop_get_slot :l32 {S3} {CONFIRM}',
          *on3(1, ['val_sub :l31 1', 'val_max :l31 0', *st(PAGE, ':l31'), f'store_mul :l3 :l31 {PER_PAGE}', *st(SEL, ':l3'), me]),
          *on3(2, ['val_add :l31 1', *st(PAGE, ':l31'), f'store_mul :l3 :l31 {PER_PAGE}', *st(SEL, ':l3'), me]),
          *[x for i in range(PER_PAGE) for x in on3(10 + i, [f'store_mul :l3 :l31 {PER_PAGE}', f'val_add :l3 {i}', *st(SEL, ':l3'), me])],
          *[x for k, d in enumerate(REL_STEPS) for x in on3(20 + k, [f'call_script oso_gq_rel :l36 {d}', me])],
          *on3(24, ['call_script oso_gq_rank :l36 -1', me]), *on3(25, ['call_script oso_gq_rank :l36 1', me]),
          *on3(26, [f'call_script oso_gq_pts :l36 -{PTS_STEP}', me]), *on3(27, [f'call_script oso_gq_pts :l36 {PTS_STEP}', me]),
          *on3(28, ['try_begin', f'troop_slot_eq trp_player {SLOT_ORDER} :l35', *st(CONFIRM, CF_LEAVE), ELSE, *st(CONFIRM, CF_JOIN), 'end_try', me]),
          *on3(30, [*st(CONFIRM, CF_STEP), me]), *on3(31, [*st(CONFIRM, CF_RESET), me]),
          *on3(32, [*st(CONFIRM, CF_FIN), me]), *on3(33, [back]),
          *on3(ok_s, [*st(CONFIRM, 0),
                      'try_begin', f'eq :l32 {CF_STEP}', 'call_script oso_gq_step',
                      ELSE, f'eq :l32 {CF_RESET}', 'call_script oso_gq_reset',
                      ELSE, f'eq :l32 {CF_JOIN}', 'call_script oso_gq_join :l35',
                      ELSE, f'eq :l32 {CF_FIN}', 'call_script oso_gq_rebuild',
                      ELSE, f'eq :l32 {CF_LEAVE}', 'call_script oso_gq_leave', 'end_try', me]),
          *on3(cancel_s, [*st(CONFIRM, 0), me])]
    return ld, run, ev


def cheat_button(gbutton, mesh=None, place=None):
    """치트 화면의 이 화면 버튼: (불러오기 끝에 더할 연산, 이벤트 끝에 더할 연산). 들어갈 때 확인 대기를 비운다."""
    from oso_cheat import BTN_Y, BTN_X, GQ_W
    ic = icon(mesh, place, 'grandmaster', BTN_X[1] - GQ_W // 2 - 28, BTN_Y + 5, 30) if mesh is not None and place is not None else []
    ld = [*ic, *gbutton('gq_open', BTN_X[1], BTN_Y, OPEN_SLOT, GQ_W, 42)]
    ev = [f'troop_get_slot :l2 {STORE} {UI_SLOT + OPEN_SLOT}', 'try_begin', 'eq :l0 :l2', f'troop_set_slot {S3} {CONFIRM} 0', f'start_presentation {PRSNT}', 'end_try']
    return ld, ev
