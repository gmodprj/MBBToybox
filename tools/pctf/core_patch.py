"""PCTF Phase 1 Core 패치.

Complete 원본 txt를 출력 폴더로 복사한 뒤 각 목록 끝에 다음을 추가한다. 입력 폴더는 바꾸지 않는다.
- 데이터 병종 1개, Pool 병종 270개(트리 8개 x 노드 31개 + 예비 22개), 이름 보관 영웅 270개
- 초기화·검증·복원 스크립트, WSE2 로드 훅, 캠프 행동 메뉴의 진입 옵션과 Core 시험 메뉴
- 공용 파일(WSE2 JSON 사전 `pctfshared.json`): 트리·병종·설정을 세이브 밖에 두어 모든 세이브가 함께 쓴다.
  세이브 로드·새 게임의 첫 초기화 때 불러오고, 게임 저장(`wse_game_saved`)과 PCTF를 닫을 때 쓴다(세이브별로 끌 수 있음).

저장 구조(Phase 0 시험 결과 기준):
- 슬롯 배열은 0번부터 통째로 저장되므로 Pool 병종에는 슬롯을 쓰지 않고 데이터 병종의 표에 모은다.
- 일반 병종의 이름·장비는 세이브에 남지 않으므로, 이름은 보관 영웅에, 장비는 표에 두고 로드 때 재적용한다.

실행: py -I -X utf8 tools/pctf/core_patch.py <PCTF 미적용 모듈 폴더> <출력 폴더>
"""
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, '..', 'wbmerge'))
from proto_patch import block, load_opcodes, tagged, troop_record, txt  # noqa: E402
from wbfmt import load_names, read_lines, write_lines  # noqa: E402
import imods as IM  # noqa: E402

NEG = 0x80000000
LOCAL_TAG = 17
MAGIC, VERSION = 1346585670, 5     # v2: 유형·장비 표시 분리, v3: 장비를 착용 칸 번호로 저장, v4: 트리 Graph, v5: 트리 수 1~20
OLD_R_BASE = 9100                   # v4까지 모집 설정(트리 8개 x 2칸) 위치
POOL_FLAGS = 0x0FF00000            # 장화·갑옷·투구·장갑·말·방패·원거리·폴암 보장(등록 후 변경 불가)
ITP_UNIQUE = 0x1000     # 쓰지 않음: 고유(전리품 미발생) 아이템도 병종 장비 후보에 넣는다(2026-11-24 사용자 지시)
TREES, NODES, RESERVED = 8, 31, 22       # TREES: 처음 Pool 배치에 쓰는 기본 트리 수
MAX_TREES, MIN_TREES, TREE_ROWS = 20, 1, 8   # 사용 트리 수는 S_TREES 슬롯(1~20), 목록은 한 쪽에 8개
WIRED = TREES * NODES
POOL = WIRED + RESERVED
BRANCH_NODES = 15       # 자식이 있는 노드 수(1-2-4-8-16)

S_MAGIC, S_VERSION, S_ENABLED, S_TREES, S_POOL, S_STATE, S_ERRORS, S_LOADS = range(8)
STATE_VALID, STATE_INVALID = 1, 3
TREE_BASE, TREE_STRIDE = 20, 8
T_STATUS, T_ROOT, T_NODES = 0, 1, 2
PROFILE_BASE, PROFILE_STRIDE = 100, 16
F_EDITED, F_TREE, F_NODE, F_TYPE, F_EQUIP_SET, F_EQUIP = 0, 1, 2, 3, 4, 6   # F_EDITED는 이름 편집 표시
EQUIP_SLOTS = 10
TYPE_NAMES = ('신병', '보병', '중보병', '창병', '궁병', '석궁병', '기병', '중기병', '궁기병', '특수병')
UI_TREE, UI_NODE, UI_CLONE = 4420, 4421, 4422   # 값은 UI_CLONE만 Pool 번호 + 1 (0은 없음)
UI_OVERLAY = 4430
OV_TREE, OV_NODE, OV_TYPE, OV_BOX, OV_APPLY, OV_SRC, OV_PASTE, OV_RESET, OV_CLOSE, OV_EQUIP = range(10)
UI_EQ_GROUP, UI_EQ_PAGE, UI_EQ_TOTAL, UI_EQ_PER, UI_EQ_STATE = 4424, 4425, 4426, 4427, 4428
UI_EQ_IMOD = 4429                       # 장비 화면 후보에 붙일 강화(접두사): 0 기본, -1 최고 등급(자동), 그 밖 imod 번호
# 장비 값 = (아이템 번호 + 1) + 접두사 x IMOD_MUL. 기존 값(접두사 없음)은 그대로 읽힌다(세이브·공용 파일·프리셋 호환).
IMOD_MUL = 65536
# 한 화면 장비 편집기(S23 재구성, 2026-11-25): 상태·겹침 슬롯 14400~14592, 검색어 문자열 레지스터 s72
EQX = 14400
X_SLOT, X_WGRP, X_PAGE, X_TOTAL, X_HASQ, X_CELLS = range(EQX, EQX + 6)
XK = EQX + 10
XK_APPLY, XK_CANCEL, XK_DEFAULT, XK_PREV, XK_NEXT, XK_FIND, XK_CLEAR, XK_BOX, XK_ENCH, XK_WGRP, XK_STRIP, XK_SIMOD, XK_BIG = range(13)
X_SOV, X_SMS = EQX + 40, EQX + 50                 # 착용 칸 버튼·아이콘 겹침 ID(9칸)
X_COLS, X_ROWS = 5, 5
X_PER = X_COLS * X_ROWS
X_COV, X_CMS, X_CIT = EQX + 60, EQX + 90, EQX + 120     # 후보 칸 버튼·아이콘·아이템(각 X_PER)
X_IMAP = EQX + 150                              # 칸 강화 콤보 순번 -> 접두사
X_END = X_IMAP + IM.N_IMODS
QX = 72
WEAPON_GROUPS = 7                               # EQ_GROUPS 앞 7개가 무기 분류
# 파티 화면 승급 연결(2026-11-25). 엔진은 승급 대상을 바꾸는 연산이 없으므로 Pool 병종마다 연결 병종 2개
# (trp_pctf_up###_a/b)를 승급 대상으로 고정해 두고, 창이 열릴 때 그 이름을 Graph의 첫째·둘째 자식 이름으로 바꾸며
# 파티 화면에서 승급되어 생긴 연결 병종은 지도 프레임마다 실제 자식 Pool 병종으로 바꾼다(자식 3·4는 전용 승급 화면만).
# 병종별 승급 비용(1명)·주급: Pool마다 2칸, 0은 기본(승급 비용은 레벨 구간, 주급은 게임 계산).
UW_BASE, UW_STRIDE = 15000, 2
UW_COST, UW_WAGE = 0, 1
UW_MAX_COST, UW_MAX_WAGE = 100000, 10000
# 병종 레벨(2026-11-25). 엔진에 레벨 지정·감소 연산이 없어 add_xp_to_troop으로 올리기만 한다(게임 내 실측: 올린 레벨은 세이브에 남음).
# Pool 병종은 빌드 때 레벨 1로 두고, 목표 레벨(0은 지정 없음)을 Pool마다 1칸에 둬 세이브를 불러올 때도 그 레벨까지 올린다.
LV_BASE = UW_BASE + POOL * UW_STRIDE
LV_MAX = 63
# 병종별 승급 경험치(1명이 승급하는 데 필요한 경험치, 0은 게임 기본 = game_get_upgrade_xp의 레벨 공식). Pool마다 1칸.
UXP_BASE = LV_BASE + POOL
UXP_MAX = 1000000
# 병과(파티 화면·전투 분대, 2026-11-27). Pool 병종은 원거리 보장 플래그 때문에 엔진 기본 병과가 모두 궁수였다.
# Pool마다 1칸: 0이면 PCTF 유형을 따르고(TYPE_CLASS), 1~9면 파티 화면에서 직접 고른 병과 + 1.
CLS_BASE = UXP_BASE + POOL
TYPE_CLASS = (0, 0, 0, 0, 1, 1, 2, 2, 3, 0)     # 유형 -> 병과(0 Infantry, 1 Archers, 2 Cavalry, 3 Cav. Archers: PoP 병과 이름)
CLS_MAX = 9
WS_LV_BUF, WS_LV_POOL = 14026, 14027      # 공방 레벨 입력(적용 전), 입력 대상 Pool + 1
# 강화 등급 메뉴(14개 + 돌아가기). 지원하지 않는 아이템은 기본으로 들어간다. 능력치는 imods.STATS(StrategyWiki)
ENCHANTS = (('기본 (접두사 없음)', 0), ('최고 등급 (아이템마다 가장 좋은 접두사)', -1),
            ('위엄 있는 (갑옷 방어 +6)', IM.IMOD['lordly']), ('강화된 (갑옷과 방패 방어 +4)', IM.IMOD['reinforced']),
            ('단단한 (천과 가죽 방어 +3)', IM.IMOD['hardened']), ('두꺼운 (갑옷과 방패 방어 +2)', IM.IMOD['thick']),
            ('뛰어난 (몸통과 다리 갑옷)', IM.IMOD['superb']), ('걸작 (무기 피해 +5, 속도 +1)', IM.IMOD['masterwork']),
            ('단련된 (검 피해 +4)', IM.IMOD['tempered']), ('균형 잡힌 (피해 +3, 속도 +3)', IM.IMOD['balanced']),
            ('튼튼한 활 (피해 +3, 속도 -3)', IM.IMOD['strong']), ('무거운 (무기 피해 +2, 말 방어 +3)', IM.IMOD['heavy']),
            ('명마 (말 속도, 기동, 돌격 +2)', IM.IMOD['champion']), ('큰 자루에 든 (탄약 수 증가)', IM.IMOD['large_bag']))
UI_DIALOG, UI_S10_TREE = 4440, 4441     # S10 확인창 표시와 선택 트리(병종 공방의 선택과 분리)
UI_SCREEN_OV = 4450                     # S01·S10 겹침 ID
S01_TREES, S01_WORKSHOP, S01_VALIDATE, S01_CAMP, S01_UPGRADE, S01_RECRUIT, S01_CHECK, S01_HELP, S01_PRESET, S01_SETTINGS = range(10)
S10_OPEN, S10_RESET, S10_BACK, S10_OK, S10_CANCEL, S10_EDIT = range(TREES, TREES + 6)
S10_RENAME, S10_BOX, S10_CLEAR, S10_CLONE, S10_ACTIVE, S10_PAGE, S10_PREV = range(TREES + 6, TREES + 13)
D_RESET, D_RENAME, D_CLEAR, D_CLONE = 1, 2, 3, 4     # UI_DIALOG 값
UI_SCRATCH = 4500
# v4 Graph. 값은 모두 Pool 번호 + 1(0은 없음), 소유 트리도 트리 번호 + 1.
G_TREE_BASE = 4600                      # 트리별 Root
G_NODE_BASE, G_NODE_STRIDE = 4700, 6    # 노드당 소유 트리, 부모 수, 자식 4개
N_OWNER, N_PARENTS, N_CHILD = 0, 1, 2
G_MAX_CHILDREN = 4
G_WORK = 6400                           # 탐색용 방문 표시 270칸 + 대기열 270칸
# S11 트리 편집기
UI_E_NODE, UI_E_MODE, UI_E_PAGE, UI_E_DIRTY, UI_E_LEAVE = 4442, 4443, 4444, 4445, 4446   # 선택은 Pool 번호 + 1
E_OV, E_VAL, E_KEYS = 6950, 7000, 40    # 겹침 ID와 행이 가리키는 Pool 번호
G_SNAP = 7100                           # 편집 시작 시점의 Root MAX_TREES칸 + 노드 표
E_NORMAL, E_ADD, E_CONNECT, E_DISCONNECT, E_REMOVE, E_LEAVE, E_ROOT = range(7)
E_ROWS, E_PARENTS, E_CHILDREN = 8, 3, 4      # 기본 버튼 크기에서 겹치지 않는 행 수
K_PARENT, K_CHILD = E_ROWS, E_ROWS + E_PARENTS
K_ADD, K_LINK, K_UNLINK, K_REMOVE, K_ROOT, K_TROOP, K_CHECK, K_APPLY, K_BACK, K_PREV, K_NEXT, K_CANCEL, K_OK, K_DISCARD, K_FILTER = range(20, 35)
E_FILTERS = ('전체', '미연결', '말단', '분기점')
# S33 전용 승급. Pool은 안내 병종을 승급 대상으로 두어 엔진이 승급 가능 수를 세게 하고,
# 기본 승급 비용을 막아 파티 화면 버튼을 비활성으로 만든다.
UI_U_TROOP, UI_U_TARGET, UI_U_QTY, UI_U_PAGE = 8790, 8791, 8792, 8793   # 병종 값은 Pool 번호 + 1
U_OV, U_VAL, U_KEYS = 8800, 8850, 19
U_ROWS, U_TARGETS = 8, 4
K_U_TARGET, K_U_MINUS, K_U_PLUS, K_U_MAX, K_U_DO, K_U_BACK, K_U_PREV, K_U_NEXT = 8, 12, 13, 14, 15, 16, 17, 18
UPGRADE_BLOCK_COST = 2000000000
WINDOW_PARTY, PWM_VIEW = 8, 0    # WSE2 header_common_addon: 파티 창, 내 부대 보기 모드
LEAF_SKILLS = 42                  # 복사할 스킬 수(skills.txt 개수, patch에서 확인)
NO_UPGRADE_XP = 1000000000          # 승급 대상 없는 Pool 병종의 승급 경험치(닿을 수 없는 값 → 파티 화면 승급 버튼 없음)
U_OK, U_E_STACK, U_E_EDGE, U_E_QTY = range(4)
# S22 능력치 편집
UI_WS_STATS_OV = 4447                   # 공방의 능력치 버튼 겹침 ID
UI_S_TROOP, UI_S_TAB, UI_S_DIRTY, UI_S_MODE = 8940, 8941, 8942, 8946   # 병종은 Pool 번호 + 1
S_BUF, S_OV, S_KEYS = 8950, 9000, 31   # 키 0~6 -, 7~13 +, 14~23 탭·동작, 24~30 숫자 상자
K_S_NUM = 24
# 상한은 플레이어 수준(2026-11-24 사용자 지시): 속성은 엔진 상한이 없어(정수 저장, 힘 435 동작 실측) 999,
# 숙련은 플레이어가 무기 숙련 15로 포인트를 넣을 수 있는 660을 넘어 사용·훈련으로 오르는 값까지 999, 스킬은 엔진 저장 한계 15.
ATTR_MAX, PROF_MAX, SKILL_MAX = 999, 999, 15
STAT_ROWS = (   # (종류 0 속성/1 숙련/2 스킬, 번호, 이름, 단위, 최소, 최대)
    (0, 0, '힘', 1, 3, ATTR_MAX), (0, 1, '민첩', 1, 3, ATTR_MAX), (0, 2, '지능', 1, 3, ATTR_MAX),
    (0, 3, '카리스마', 1, 3, ATTR_MAX),
    (1, 0, '한손 무기', 10, 0, PROF_MAX), (1, 1, '양손 무기', 10, 0, PROF_MAX), (1, 2, '폴암', 10, 0, PROF_MAX),
    (1, 3, '활', 10, 0, PROF_MAX), (1, 4, '석궁', 10, 0, PROF_MAX), (1, 5, '투척', 10, 0, PROF_MAX),
    (2, 36, '강철 피부', 1, 0, SKILL_MAX), (2, 35, '강타', 1, 0, SKILL_MAX), (2, 34, '강투', 1, 0, SKILL_MAX),
    (2, 33, '강궁', 1, 0, SKILL_MAX), (2, 27, '무기 숙련', 1, 0, SKILL_MAX), (2, 26, '방패', 1, 0, SKILL_MAX),
    (2, 25, '운동', 1, 0, SKILL_MAX), (2, 24, '승마', 1, 0, SKILL_MAX), (2, 23, '기마 궁술', 1, 0, SKILL_MAX),
)
STAT_TABS = (('속성', 0, 4), ('숙련', 4, 10), ('전투 스킬', 10, 17), ('기동 스킬', 17, 19))
K_S_TAB, K_S_APPLY, K_S_REVERT, K_S_BACK, K_S_LEAVE_SAVE, K_S_LEAVE_DISCARD, K_S_STAY = 14, 18, 19, 20, 21, 22, 23
# S30~S32 모집
R_BASE, R_STRIDE, R_DEFAULT_COST = 13800, 2, 50     # 트리별 사용 여부, 1명당 비용 (MAX_TREES분, 다른 구역과 분리)
UI_R_TREE, UI_R_QTY, UI_R_MODE = 8943, 8944, 8945
R_OV = 9050
K_R_TOGGLE, K_R_COST_DOWN, K_R_COST_UP, K_R_QTY_DOWN, K_R_QTY_UP, K_R_DO, K_R_CONFIRM, K_R_CANCEL, K_R_BACK = range(8, 17)
K_R_PAGE, K_R_PREV, K_R_COST_DOWN100, K_R_COST_UP100, K_R_QTY_MAX, R_KEYS = 17, 18, 19, 20, 21, 22
R_OK, R_E_OFF, R_E_ROOT, R_E_QTY, R_E_GOLD = range(5)
# 장비 편집 취소용 보관(사용 표시, Pool 번호 + 1, 장비 표시, 착용 칸 10개)
EQ_SNAP = 9120
EQ_SNAP_LEN = 3 + EQUIP_SLOTS
# 트리 복제용 Pool 대응표
CLONE_MAP = 9140
T_OK, T_E_NOT_EMPTY, T_E_POOL, T_E_SAME = range(4)
# S60 설정, S40 프리셋, S25 미리보기
SET_COST = 9420                         # 기본 모집 비용(0은 R_DEFAULT_COST, -1은 0디나르)
UI_E_FILTER, ACTIVE_TREE = 9421, 9422   # 편집기 목록 필터, 활성 트리(트리 번호 + 1)
UI_T_PAGE = 9423                        # 트리 목록 쪽(화면 공용)
SEARCH_READY = 9424                     # 1이면 이번 로드에서 검색어 보관 병종을 이미 비웠다
# 공용 파일. X_DONE: 이번 로드(새 게임)에서 자동 불러오기를 이미 했다, X_OFF: 1이면 이 세이브는 자동 동기화를 하지 않는다.
X_DONE, X_OFF = 14350, 14351
# 공용 파일 여러 개(2026-11-25 사용자 지시). 파일 자리 0은 예전 단일 파일 이름(pctfshared), 1~ 은 pctfshared<번호>.
# 표시 이름은 목록 파일(pctfindex)의 f<자리>에 둔다. X_FILE: 이 세이브의 자동 동기화 대상 자리(세이브별, 기본 0),
# X_SEL: 설정 화면에서 고른 자리 + 1, X_MAP: 설정 화면 목록 순서 -> 자리.
X_FILES = 10
X_FILE, X_SEL, X_MAP = 14352, 14353, 14354
LEAF_VIEW, LEAF_BUSY = 14364, 14365   # 내 부대 보기 창이 열려 있음(쌍둥이 사용 중), 승급 비용 콜백 안 변환 중
WSE_JSON = dict(dict_create=3200, dict_free=3201, dict_has_key=3207, dict_get_str=3210, dict_get_int=3211,
                dict_set_str=3212, dict_set_int=3213, dict_load_file_json=3217, dict_save_json=3218,
                dict_erase=3221, dict_delete_file_json=3222,
                party_stack_set_num_upgradeable=3906, party_stack_get_experience=3900, party_switch_stacks=3904,
                party_stack_get_num_upgradeable=3901)   # WSE2 SDK header_operations_addon.py
K_SEARCH, K_SEARCH_GO, K_SEARCH_CLEAR = 35, 36, 37   # 편집기 검색창, 찾기, 지우기
WS_POOL, WS_TAB, WS_FTREE, WS_FTYPE, WS_FPROF, WS_PAGE = range(14000, 14006)   # 공방 선택(Pool+1)·탭·필터·쪽
WS_EDIT_POOL, WS_TYPE_BUF, WS_NAME_SET, WS_DIALOG = range(14006, 14010)   # 적용 전 입력(대상 Pool+1, 유형+1, 이름 입력 여부), 확인창
WS_OV = 14010                           # 공방 추가 겹침 ID
WK_FTREE, WK_FTYPE, WK_FPROF, WK_SEARCH, WK_FIND, WK_CLEAR, WK_PREV, WK_NEXT, WK_OK, WK_CANCEL, WK_REVERT = range(11)
WK_UCOST, WK_WAGE = 11, 12          # 승급 비용·주급 숫자 상자(바로 저장)
WK_LV, WK_LV_UP = 13, 14            # 레벨 숫자 상자(입력 보관), 레벨 올리기
WK_UXP = 15                         # 승급 경험치 숫자 상자(바로 저장)
WS_KEYS = 16
WS_MAP, WS_ROWS = 14030, 30             # 걸러진 Pool 번호 목록, 목록 한 쪽 크기
WS_TABS = ('전체', '트리 소속', '미소속')
WS_PROFS = ('전체', '편집함', '기본값')
T_FILTER, T_SHOWN, T_MAP = 14300, 14301, 14302   # 트리 관리 보기, 보이는 트리 수, 보이는 트리 번호
T_OV = 14330                            # 트리 관리 추가 겹침 ID
TK_FILTER, TK_SEARCH, TK_FIND, TK_CLEAR = range(4)
T_KEYS = 4
U_E_UPG, U_E_HEALTHY, U_E_GOLD = 4, 5, 6       # 전용 승급 수량 초과의 원인
T_FILTERS = ('전체', '정상', '문제·빈 트리')
UI_P_SLOT, UI_P_TREE, UI_P_MODE, UI_SET_MODE = 9426, 9427, 9428, 9429
P_OV, P_KEYS = 9430, 19
K_P_PAGE, K_P_PREV = 17, 18
K_P_SLOT, K_P_SAVE, K_P_LOAD, K_P_DELETE, K_P_BACK, K_P_OK, K_P_CANCEL = 8, 11, 12, 13, 14, 15, 16
SET_OV, SET_KEYS = 9450, 18
K_SET_X_TOGGLE, K_SET_X_SAVE, K_SET_X_LOAD = 11, 12, 13     # 자동 동기화 켜기/끄기, 선택 파일에 저장, 선택 파일 불러오기
K_SET_X_DEL, K_SET_X_LIST, K_SET_X_NAME, K_SET_X_NEW = 14, 15, 16, 17   # 선택 파일 삭제, 파일 목록, 새 이름 입력, 새 이름으로 저장
SET_M_RESET, SET_M_LOAD, SET_M_SYNC, SET_M_SAVE, SET_M_DEL = 1, 2, 3, 4, 5   # 설정 화면 확인창
K_SET_TREE_DOWN, K_SET_TREE_UP, K_SET_DOWN100, K_SET_UP100 = 7, 8, 9, 10
K_SET_TOGGLE, K_SET_DOWN, K_SET_UP, K_SET_RESET, K_SET_BACK, K_SET_OK, K_SET_CANCEL = range(7)
V_OV = 14340                            # 미리보기 겹침 ID(설정 버튼 구역과 분리)
UI_WS_PREVIEW_OV = 4448
PRESETS, PRESET_NODES = 3, 40
PN_STRIDE = 4 + 1 + 1 + EQUIP_SLOTS + len(STAT_ROWS)    # 자식 4, 유형, 장비 표시, 착용 칸, 능력치
PN_CHILD, PN_TYPE, PN_EQSET, PN_EQUIP, PN_STATS = 0, 4, 5, 6, 6 + EQUIP_SLOTS
PS_BASE, PS_META = 9500, 3                                  # 사용 여부, 노드 수, Root 번호 + 1
PS_STRIDE = PS_META + PRESET_NODES * PN_STRIDE
P_OK, P_E_EMPTY_SLOT, P_E_NOT_EMPTY, P_E_POOL, P_E_TOO_MANY, P_E_EMPTY_TREE = range(6)
# S50 검증 센터
C_OV, K_C_RECHECK, K_C_BACK, K_C_PAGE, K_C_PREV, C_KEYS = 9080, 8, 9, 10, 11, 12
G_OK, G_E_TREE, G_E_SELF, G_E_DUP, G_E_CYCLE, G_E_FULL, G_E_ROOT, G_E_OWNED, G_E_NO_EDGE, G_E_RANGE = range(10)
EQ_RESERVED = 19                # 착용 칸 10개 + 장비 교체로 돌아오는 아이템 자리 9개
SLOT_NAMES = ('무기 1', '무기 2', '무기 3', '무기 4', '머리', '몸통', '발', '손', '말')
ARMOR_SLOT_TYPE = {4: 12, 5: 13, 6: 14, 7: 15, 8: 1}    # 착용 칸 -> 아이템 유형
WEAPON_TYPES = (2, 3, 4, 5, 6, 7, 8, 9, 10, 16, 17, 18)
EQ_GROUPS = (('한손 무기', (2,)), ('양손 무기', (3,)), ('폴암', (4,)), ('방패', (7,)), ('활과 화살', (8, 5)),
             ('석궁과 볼트', (9, 6)), ('투척과 총기', (10, 16, 17, 18)), ('머리', (12,)), ('몸통', (13,)),
             ('손과 발', (15, 14)), ('말', (1,)))
SAMPLE_SLOTS = (0, 1, 4, 5, 6)
TIER_STATS = ((9, 9, 6, 6, 5), (12, 11, 6, 6, 10), (15, 13, 7, 7, 16), (18, 15, 8, 8, 22), (21, 18, 9, 9, 28))
SAMPLE_ITEMS = ('itm_sword_medieval_a', 'itm_tab_shield_kite_a', 'itm_nasal_helmet',
                'itm_mail_hauberk', 'itm_mail_chausses')
SCRIPTS = ('pctf_reset', 'pctf_validate', 'pctf_restore_troop', 'pctf_initialize', 'pctf_sample_edit',
           'pctf_report', 'pctf_inject_error', 'pctf_toggle', 'wse_savegame_loaded',
           'pctf_default_name', 'pctf_set_name', 'pctf_apply_equipment', 'pctf_reset_troop', 'pctf_clone',
           'pctf_selected', 'pctf_slot_accepts', 'pctf_item_allowed', 'pctf_place_item',
           'pctf_default_equipment', 'pctf_eq_fill', 'pctf_eq_open', 'pctf_eq_collect',
           'pctf_g_seed', 'pctf_g_reach', 'pctf_g_check', 'pctf_g_add', 'pctf_g_remove', 'pctf_g_connect',
           'pctf_g_disconnect', 'pctf_g_set_root', 'pctf_e_snapshot', 'pctf_e_restore', 'pctf_e_open',
           'pctf_e_focus', 'pctf_e_ancestors', 'pctf_u_find', 'pctf_u_cost', 'pctf_u_max', 'pctf_u_do',
           'pctf_s_open', 'pctf_s_apply', 'pctf_r_cost', 'pctf_r_do',
           'pctf_eq_begin', 'pctf_eq_end', 'pctf_eq_cancel', 'pctf_t_clear', 'pctf_t_clone',
           'pctf_p_save', 'pctf_p_load', 'pctf_p_delete', 'pctf_t_count', 'pctf_x_export', 'pctf_x_import',
           'pctf_q_match', 'pctf_q_count', 'pctf_q_pick', 'pctf_q_real',
           'pctf_up_target', 'pctf_up_names', 'pctf_up_convert', 'pctf_lv_apply',
           'pctf_x_fname', 'pctf_x_name', 'pctf_x_reg', 'pctf_x_new', 'pctf_x_delete', 'pctf_x_legacy',
           'pctf_up_hide', 'pctf_leaf_sync', 'pctf_leaf_on', 'pctf_leaf_off', 'pctf_cls_apply')
QSTR = {
    'not_ready': '{!}PCTF 데이터에 오류가 있어 열 수 없습니다. 메인의 검증 센터에서 문제 트리를 고치거나, 진입 메뉴의 "데이터 오류: 전체 초기화"를 쓰세요',
    'status': '{!}PCTF 상태: {s1}, 데이터 버전 {reg0}, 트리 {reg2}개, 병종 자리 {reg3}개, 데이터 오류 {reg4}개',
    'st_on': '{!}사용 중',
    'st_off': '{!}꺼짐',
    'sample': '{!}시험 병종 {s1} / 편집 {reg1} / 몸통 {s2} / 발 {s3}',
    'none': '{!}없음',
    'sample_name': '{!}공방 시험병',
    'sample_done': '{!}시험 병종 편집과 3명 추가 완료',
    'injected': '{!}오류 데이터를 넣었습니다',
    'reset_done': '{!}PCTF 초기화 완료',
    'toggled': '{!}PCTF 사용 상태 {reg0}',
    'dflt_lo': '{!}트리{reg0} 병종 0{reg1}',
    'dflt_hi': '{!}트리{reg0} 병종 {reg1}',
    'dflt_res_lo': '{!}예비 병종 0{reg1}',
    'dflt_res_hi': '{!}예비 병종 {reg1}',
    'ws_title': '{!}병종 공방',
    'ws_info': '{!}{s1} / 유형 {s2} / 레벨 {reg1} / 자리 {reg2}^소속: {s3} / 프로필: {s4}',
    **{f'ws_tab{j}': '{!}보기: ' + n for j, n in enumerate(WS_TABS)},
    **{f'ws_prof{j}': '{!}프로필: ' + n for j, n in enumerate(WS_PROFS)},
    'ws_all_trees': '{!}모든 트리',
    'ws_all_types': '{!}모든 유형',
    'ws_unassigned': '{!}미소속',
    'ws_edited': '{!}편집함',
    'ws_default': '{!}기본값',
    'ws_find': '{!}이름 찾기',
    'ws_clear': '{!}검색 지우기',
    'ws_prev': '{!}이전 30개',
    'ws_next': '{!}다음 30개',
    'ws_count': '{!}{reg1}개 중 {reg2}~{reg3}',
    'ws_none': '{!}조건에 맞는 병종이 없습니다. 필터나 검색을 바꾸세요',
    **{f't_filter{j}': '{!}보기: ' + n for j, n in enumerate(T_FILTERS)},
    't_none': '{!}조건에 맞는 트리가 없습니다',
    'ws_tree': '{!}트리 {reg1}',
    'ws_reserve': '{!}예비 병종',
    'ws_apply': '{!}이름·유형 적용',
    'ws_revert': '{!}입력 되돌리기',
    'ws_dirty': '{!}* 적용하지 않은 변경이 있습니다(이름·유형)',
    'up_none': '{!}(승급 대상 없음)',
    'ws_ucost': '{!}승급 비용(1명)',
    'ws_ucost_hint': '{!}0 = 기본 {reg1}디나르',
    'ws_wage': '{!}주급',
    'ws_wage_hint': '{!}0 = 게임 기본',
    'ws_level': '{!}레벨(지금 {reg1})',
    'ws_search_lbl': '{!}이름 검색',
    'ws_name_lbl': '{!}이름',
    'ws_type_lbl': '{!}유형',
    'ws_lv_up': '{!}레벨 올리기',
    'ws_lv_hint': '{!}지금 {reg1}',
    'ws_uxp': '{!}승급 경험치',
    'ws_uxp_hint': '{!}0 = 게임 기본',
    'ws_lv_low': '{!}레벨은 낮출 수 없습니다(지금 {reg1}). 엔진에 레벨을 내리는 연산이 없습니다',
    'ws_lv_done': '{!}{s1}: 레벨 {reg1}',
    'ws_applied': '{!}이름·유형을 적용했습니다',
    'ws_nothing': '{!}바꾼 내용이 없습니다',
    'ws_discarded': '{!}다른 병종을 골라 적용하지 않은 이름·유형 입력을 버렸습니다',
    'ws_confirm_paste': '{!}{s2}의 이름·유형·장비를 {s1}에 덮어씁니다.^되돌릴 수 없습니다.',
    'ws_confirm_reset': '{!}{s1}의 이름·유형·장비를 기본값으로 되돌립니다.^되돌릴 수 없습니다.',
    'ws_ok': '{!}실행',
    'search_hint': '{!}입력 후 [이름 찾기]',
    'status_line': '{!}{s15}',
    't_prev': '{!}이전 트리 쪽',
    't_next': '{!}다음 트리 쪽',
    't_pages': '{!}{reg1} / {reg2} 쪽',
    'u_err4': '{!}승급 가능 수가 부족합니다(전투 경험이 더 필요합니다)',
    'u_err5': '{!}건강한 인원이 부족합니다(부상병은 승급할 수 없습니다)',
    'u_err6': '{!}소지금이 부족합니다',
    'r_cost_down100': '{!}비용 -100',
    'r_cost_up100': '{!}비용 +100',
    'r_qty_max': '{!}수량 최대',
    'set_down100': '{!}기본 비용 -100',
    'set_up100': '{!}기본 비용 +100',
    'ws_src': '{!}복제 원본 지정',
    'ws_paste': '{!}여기에 붙여넣기',
    'ws_reset': '{!}이 병종 초기화',
    'ws_close': '{!}닫기',
    'ws_src_set': '{!}복제 원본: {s1}',
    'ws_no_src': '{!}복제 원본을 먼저 지정하세요',
    'ws_same': '{!}원본과 같은 병종입니다',
    'ws_empty': '{!}이름이 비어 있습니다',
    'ws_cloned': '{!}복제 완료: {s1}',
    'ws_was_reset': '{!}병종 초기화 완료',
    **{f'type{j}': '{!}' + name for j, name in enumerate(TYPE_NAMES)},
    'ws_equip': '{!}장비 편집',
    'eq_default_done': '{!}기본 장비로 되돌렸습니다',
    **{f'ench{j}': '{!}' + e[0] for j, e in enumerate(ENCHANTS)},
    'x_title': '{!}장비 편집: {s1}', 'x_default': '{!}기본 장비로', 'x_cancel': '{!}취소', 'x_apply': '{!}적용하고 공방으로',
    'x_cand_w': '{!}후보: 무기', 'x_cand': '{!}후보: {s2}', 'x_ench': '{!}강화', 'x_find': '{!}이름 찾기', 'x_clear': '{!}지우기',
    'x_prev': '{!}이전 쪽', 'x_next': '{!}다음 쪽', 'x_page': '{!}{reg4} / {reg5} 쪽, {reg3}개',
    'x_none': '{!}조건에 맞는 아이템이 없습니다', 'x_sel': '{!}선택한 칸: {s3}', 'x_name': '{!}{s1}', 'x_prename': '{!}{s4} {s1}',
    'x_imod_hint': '{!}이 장비의 강화(접두사)를 바꾸면 바로 적용됩니다', 'x_strip': '{!}벗기기',
    'x_empty': '{!}빈 칸입니다.^가운데 후보를 누르면 입힙니다.',
    'x_help': '{!}왼쪽에서 칸을 고르고 가운데 후보를 누르면 바로 입힙니다.^위쪽 강화 등급이 붙습니다(지원하지 않는 아이템은 기본).^칸과 후보에 마우스를 올리면 능력치가 나옵니다.',
    'x_slot_label': '{!}{s5}',
    **{f'x_pre{i}': '{!}' + IM.IMODS[i][1] for i in range(1, IM.N_IMODS)},
    **{f'x_im{i}': '{!}강화: ' + IM.label(i) for i in range(IM.N_IMODS)},
    **{f'ench_s{j}': '{!}' + e[0].split(' (')[0] for j, e in enumerate(ENCHANTS)},
    'eq_cancelled': '{!}장비 편집을 취소했습니다',
    **{f'eq_group{j}': '{!}' + g[0] for j, g in enumerate(EQ_GROUPS)},
    's01_title': '{!}병종 공방 메인',
    's01_summary': '{!}트리 {reg1} / {reg2}개   편집한 병종 {reg3} / {reg4}개',
    's01_valid': '{!}검증 상태: 유효',
    's01_invalid': '{!}검증 상태: 오류 {reg5}개^검증 센터에서 문제 트리를 고치세요. 고칠 수 없으면 진입 메뉴의 "데이터 오류: 전체 초기화"를 쓰세요',
    's01_trees': '{!}트리 관리',
    's01_workshop': '{!}병종 공방',
    's01_validate': '{!}전체 검증',
    's01_camp': '{!}캠프로',
    's01_checked': '{!}검증 완료: 오류 {reg0}개',
    's10_title': '{!}트리 관리',
    **{f's10_row{j}': f'{{!}}트리 {j + 1}' for j in range(TREES)},
    's10_mark': '{!}[선택]',
    's10_detail': '{!}{s5}^시작 병종: {s1}^노드 {reg2}개, 편집 {reg3}개',
    's10_open': '{!}공방에서 열기',
    's10_reset': '{!}트리 병종 초기화',
    's10_back': '{!}뒤로',
    's10_confirm_title': '{!}트리 병종 초기화',
    's10_confirm': '{!}트리 {reg1}의 병종 {reg2}개를 기본값으로 되돌립니다.^이름, 유형, 장비가 바뀌고 되돌릴 수 없습니다.^파티의 병력 수는 바뀌지 않습니다.',
    's10_ok': '{!}초기화',
    's10_cancel': '{!}취소',
    's10_done': '{!}트리 {reg1}의 병종을 초기화했습니다',
    's10_edit': '{!}트리 편집',
    'name5': '{!}{s5}',
    's10_rename': '{!}이름 변경',
    's10_clear': '{!}트리 비우기',
    's10_clone': '{!}다른 트리로 복제',
    's10_rename_prompt': '{!}{s5}의 새 이름을 입력하고 적용을 누르세요',
    's10_rename_ok': '{!}적용',
    's10_renamed': '{!}트리 이름을 바꿨습니다',
    's10_clear_confirm': '{!}{s5}의 노드 {reg2}개를 모두 트리에서 뺍니다.^병종의 이름과 장비는 남고, 이 트리의 모집은 꺼집니다.^되돌릴 수 없습니다.',
    's10_clear_ok': '{!}트리 비우기',
    's10_cleared': '{!}트리를 비웠습니다',
    's10_clone_prompt': '{!}{s5}를 복제할 트리를 왼쪽에서 고르세요.^대상 트리는 비어 있어야 합니다.',
    's10_cloned': '{!}트리를 복제했습니다',
    't_err1': '{!}대상 트리가 비어 있지 않습니다. 먼저 트리 비우기를 하세요',
    't_err2': '{!}트리에 넣지 않은 빈 병종 자리가 부족합니다',
    't_err3': '{!}같은 트리로는 복제할 수 없습니다',
    's01_help': '{!}도움말',
    's01_preset': '{!}프리셋',
    's01_active': '{!}활성 트리: {s5}',
    't_page': '{!}다음 트리 쪽 {reg1}/{reg2}',
    'set_tree_down': '{!}트리 수 -1',
    'set_tree_up': '{!}트리 수 +1',
    'set_tree_limit': '{!}트리 수는 1~20개입니다',
    'set_tree_busy': '{!}마지막 트리가 비어 있어야 줄일 수 있습니다. 트리 관리에서 비우세요',
    'set_tree_done': '{!}트리 수를 {reg1}개로 바꿨습니다',
    'blank': '{!}',
    'e_search_go': '{!}이름 찾기',
    's10_active': '{!}활성 지정',
    's10_active_mark': '{!}활성',
    's10_activated': '{!}활성 트리로 지정했습니다',
    **{f'e_filter{j}': '{!}보기: ' + f for j, f in enumerate(E_FILTERS)},
    's01_settings': '{!}설정',
    'name6': '{!}{s6}',
    'p_title': '{!}프리셋',
    'p_trees': '{!}트리',
    'p_slots': '{!}프리셋 슬롯',
    'p_empty': '{!}빈 슬롯',
    'p_info_used': '{!}슬롯 {reg1}: {s6}^노드 {reg2}개^선택 트리: {s5}',
    'p_info_empty': '{!}슬롯 {reg1}: 비어 있음^선택 트리: {s5}',
    'p_save': '{!}트리를 슬롯에 저장',
    'p_load': '{!}슬롯을 트리로 불러오기',
    'p_delete': '{!}슬롯 삭제',
    'p_overwrite': '{!}덮어쓰기',
    'p_confirm_over': '{!}슬롯 {reg1}의 프리셋을 {s5}의 현재 구성으로 덮어씁니다.^이전 프리셋은 되돌릴 수 없습니다.',
    'p_confirm_delete': '{!}슬롯 {reg1}의 프리셋을 삭제합니다.^트리와 병종은 바뀌지 않습니다.',
    'p_saved': '{!}프리셋을 저장했습니다',
    'p_loaded': '{!}프리셋을 불러왔습니다',
    'p_deleted': '{!}프리셋을 삭제했습니다',
    'p_err1': '{!}빈 슬롯입니다',
    'p_err2': '{!}대상 트리가 비어 있지 않습니다. 먼저 트리 비우기를 하세요',
    'p_err3': '{!}트리에 넣지 않은 빈 병종 자리가 부족합니다',
    'p_err4': '{!}프리셋은 노드 40개까지 저장합니다',
    'p_err5': '{!}빈 트리는 저장할 수 없습니다',
    'set_title': '{!}설정',
    'set_info': '{!}PCTF 사용: {s1}^기본 모집 비용: {reg1}디나르(트리별 비용이 없을 때)^트리 수: {reg2}개(1~20)',
    'set_on': '{!}켜짐',
    'set_off': '{!}꺼짐',
    'set_toggle': '{!}사용 켜기/끄기',
    'set_down': '{!}기본 비용 -10',
    'set_up': '{!}기본 비용 +10',
    'set_reset': '{!}PCTF 전체 초기화',
    'set_confirm': '{!}모든 트리, 병종 프로필, 모집 설정을 처음 상태로 되돌립니다.^프리셋 슬롯과 파티의 병력 수는 바뀌지 않습니다.^되돌릴 수 없습니다.',
    'set_reset_ok': '{!}전체 초기화',
    'ws_preview': '{!}미리보기',
    'v_title': '{!}미리보기: {s1}',
    'v_head': '{!}유형 {s2}, 레벨 {reg1}',
    'v_attr': '{!}힘 {reg1}  민첩 {reg2}  지능 {reg3}  카리스마 {reg4}',
    'v_prof': '{!}한손 {reg1}  양손 {reg2}  폴암 {reg3}  활 {reg4}  석궁 {reg5}  투척 {reg6}',
    'v_skill': '{!}강철 피부 {reg1}  강타 {reg2}  강투 {reg3}  강궁 {reg4}  무기 숙련 {reg5}^방패 {reg6}  운동 {reg7}  승마 {reg8}  기마 궁술 {reg9}',
    'v_item': '{!}{s3}: {s4}',
    **{f'slotname{j}': '{!}' + n for j, n in enumerate(SLOT_NAMES)},
    'h_title': '{!}도움말',
    'h_text': '{!}트리 관리: 트리를 고르고 편집, 이름 변경, 활성 지정, 비우기, 복제를 합니다. 보기와 이름 검색으로 목록을 좁힙니다.^트리 편집기: 노드 추가 후 연결로 승급 대상을 정하고 적용을 누릅니다. 맨 위 병종이 시작 병종(모집되는 병종)입니다.^병종 공방: 탭·트리·유형·프로필 필터와 이름 찾기로 병종을 고르고 이름, 유형, 장비, 능력치를 바꿉니다. 이름·유형은 적용을 눌러야 저장됩니다.^전용 승급: 파티의 PCTF 병종을 연결된 대상으로 승급합니다.^모집: 트리별로 켜고 비용을 정한 뒤 시작 병종을 모집합니다.^검증 센터: 트리 상태를 보고 문제 트리의 편집기로 갑니다.^프리셋: 트리 구성을 슬롯 3개에 저장하고 빈 트리로 불러옵니다.^설정: 사용 켜기·끄기, 기본 모집 비용, 트리 수(1~20)를 바꿉니다.^검색은 글자를 입력한 뒤 이름 찾기를 눌러야 적용됩니다. 병종 자리는 미리 만든 PCTF 병종 270개입니다.^적용한 변경은 게임을 저장해야 세이브에 남습니다. 최근 결과는 화면 왼쪽 위에 한 번 표시됩니다.^파티 화면의 승급 버튼은 PCTF 병종에서 돈이 부족하다고 나오지만 실제로는 막아 둔 것입니다. 전용 승급을 쓰세요.',
    'e_title': '{!}트리 편집기: {s5}',
    'e_title_dirty': '{!}트리 편집기: {s5} * 적용 안 됨',
    'e_root_ok': '{!}시작 병종: {s1}   미연결 {reg2}개',
    'e_root_none': '{!}시작 병종 없음(초안)   미연결 {reg2}개',
    'e_list': '{!}트리 노드',
    'e_list_add': '{!}추가할 병종',
    'e_list_connect': '{!}승급 대상 선택',
    'e_list_disconnect': '{!}끊을 대상 선택',
    'e_page': '{!}{reg1} / {reg2} 쪽',
    'e_prev': '{!}이전',
    'e_next': '{!}다음',
    'e_mark': '{!}>',
    'e_name': '{!}{s1}',
    'e_parents': '{!}부모',
    'e_no_parent': '{!}부모 없음',
    'e_more_parents': '{!}외 {reg1}개',
    'e_selected': '{!}선택 병종',
    'e_targets': '{!}승급 대상',
    'e_no_target': '{!}승급 대상 없음(말단)',
    'e_down': '{!}v',
    'e_nosel': '{!}왼쪽 목록에서 노드를 선택하세요',
    'e_detail': '{!}{s1}^유형 {s2}^레벨 {reg1}^부모 {reg2} / 대상 {reg3}',
    'e_add': '{!}노드 추가',
    'e_link': '{!}연결',
    'e_unlink': '{!}분리',
    'e_remove': '{!}트리에서 제거',
    'e_root': '{!}시작 병종 지정',
    'e_troop': '{!}병종 편집',
    'e_check': '{!}검사',
    'e_apply': '{!}적용',
    'e_back': '{!}뒤로',
    'e_cancel': '{!}취소',
    'e_prompt_add': '{!}왼쪽에서 트리에 넣을 병종을 고르세요',
    'e_prompt_connect': '{!}{s1} -> 승급 대상을 왼쪽에서 고르세요',
    'e_prompt_disconnect': '{!}{s1}에서 끊을 대상을 왼쪽에서 고르세요',
    'e_confirm_remove': '{!}{s1}을(를) 이 트리에서 제거합니다.^연결된 승급 관계도 함께 지워집니다.^병종의 이름과 장비는 유지됩니다.',
    'e_confirm_remove_ok': '{!}노드 제거',
    'e_confirm_root': '{!}{s1}을(를) 시작 병종으로 지정합니다.^기존 시작 병종은 트리에 남습니다.',
    'e_confirm_root_ok': '{!}시작 병종 교체',
    'e_confirm_leave': '{!}적용하지 않은 변경이 있습니다.',
    'e_leave_save': '{!}적용 후 이동',
    'e_leave_discard': '{!}변경 버리기',
    'e_leave_stay': '{!}머무르기',
    'e_need_sel': '{!}먼저 노드를 선택하세요',
    'e_applied': '{!}적용했습니다. 게임을 저장해야 세이브에 남습니다',
    'e_checked': '{!}검사: 손상 {reg0}개, 시작 병종 없음 {reg1}, 미연결 {reg2}개',
    'e_linked': '{!}연결했습니다',
    's01_upgrade': '{!}전용 승급',
    'u_title': '{!}전용 승급',
    'u_list': '{!}파티 병종',
    'u_none': '{!}파티에 PCTF 병종이 없습니다',
    'u_row': '{!}{reg1} / {reg2}',
    'u_nosel': '{!}왼쪽에서 승급할 병종을 고르세요',
    'u_info': '{!}{s1}^인원 {reg1}, 부상 {reg2}^승급 가능 {reg3}^1명당 {reg4}디나르',
    'u_targets': '{!}승급 대상',
    'u_no_target': '{!}승급 대상 없음(말단). 트리 편집기에서 연결하세요',
    'u_mark': '{!}[선택]',
    'u_qty': '{!}수량 {reg1} / 최대 {reg2}',
    'u_total': '{!}합계 {reg1}디나르 / 소지금 {reg2}디나르',
    'u_minus': '{!}- 1',
    'u_plus': '{!}+ 1',
    'u_max': '{!}최대',
    'u_do': '{!}승급',
    'u_done': '{!}{s1} {reg1}명을 {s2}(으)로 승급했습니다',
    'u_need_target': '{!}승급 대상을 먼저 고르세요',
    'u_err1': '{!}파티에 해당 병종이 없습니다',
    'u_err2': '{!}트리에 연결된 승급 대상이 아닙니다',
    'u_err3': '{!}승급 가능 수, 건강한 인원 또는 소지금이 부족합니다',
    's01_recruit': '{!}모집',
    's01_check': '{!}검증 센터',
    'ws_stats': '{!}능력치 편집',
    **{f'stat{j}': f'{{!}}{r[2]} ({r[4]}~{r[5]})' for j, r in enumerate(STAT_ROWS)},
    **{f'stab{j}': '{!}' + t[0] for j, t in enumerate(STAT_TABS)},
    's_title': '{!}능력치 편집: {s1}',
    's_title_dirty': '{!}능력치 편집: {s1} * 적용 안 됨',
    's_minus': '{!}-',
    's_plus': '{!}+',
    's_apply': '{!}적용',
    's_revert': '{!}되돌리기',
    's_back': '{!}공방으로',
    's_applied': '{!}능력치를 적용했습니다. 게임을 저장해야 세이브에 남습니다',
    's_limit': '{!}{reg2}~{reg3} 범위를 벗어날 수 없습니다',
    'r_title': '{!}모집',
    'r_info': '{!}{s5}^시작 병종: {s1}^모집: {s2}^1명당 {reg2}디나르',
    'r_on': '{!}켜짐',
    'r_off': '{!}꺼짐',
    'r_toggle': '{!}켜기/끄기',
    'r_cost': '{!}비용 {reg1}디나르',
    'r_cost_down': '{!}비용 -10',
    'r_cost_up': '{!}비용 +10',
    'r_qty': '{!}수량 {reg1}',
    'r_qty_down': '{!}수량 -1',
    'r_qty_up': '{!}수량 +1',
    'r_total': '{!}합계 {reg1}디나르 / 소지금 {reg2}디나르 / 빈자리 {reg3}',
    'r_do': '{!}모집',
    'r_confirm_text': '{!}{s1} {reg1}명을 모집합니다.^합계 {reg2}디나르를 지불합니다.^파티 인원 {reg3} -> {reg4}',
    'r_confirm': '{!}모집 확정',
    'r_done': '{!}{s1} {reg1}명을 모집했습니다',
    'r_err1': '{!}이 트리의 모집이 꺼져 있습니다',
    'r_err2': '{!}시작 병종이 없는 트리는 모집할 수 없습니다',
    'r_err3': '{!}수량이 1 미만이거나 파티 빈자리가 부족합니다',
    'r_err4': '{!}소지금이 부족합니다',
    'c_title': '{!}검증 센터',
    'c_summary': '{!}데이터 상태: {s1}, 손상 {reg1}개',
    'c_valid': '{!}유효',
    'c_invalid': '{!}오류',
    'c_row': '{!}{s5}: 노드 {reg2}개, 시작 {s1}, 미연결 {reg3}개, 손상 {reg4}개',
    'c_edit': '{!}편집',
    'c_recheck': '{!}다시 검사',
    'e_no_candidates': '{!}고를 수 있는 병종이 없습니다',
    'e_no_children': '{!}끊을 승급 대상이 없습니다(말단)',
    'e_already_root': '{!}이미 이 트리의 시작 병종입니다',
    'e_root_has_parent': '{!}부모가 있는 노드는 시작 병종이 될 수 없습니다. 먼저 분리하세요',
    'e_err1': '{!}같은 트리에 속한 노드가 아닙니다',
    'e_err2': '{!}자기 자신에게 연결할 수 없습니다',
    'e_err3': '{!}이미 연결되어 있습니다',
    'e_err4': '{!}순환이 생겨 연결할 수 없습니다',
    'e_err5': '{!}승급 대상은 노드당 4개까지입니다',
    'e_err6': '{!}시작 병종은 들어오는 연결을 가질 수 없습니다',
    'e_err7': '{!}이미 다른 트리에 속한 병종입니다',
    'e_err8': '{!}해당 연결이 없습니다',
    'e_err9': '{!}잘못된 병종 번호입니다',
    # 공용 파일. 파일 이름·키는 밑줄·공백 없이(빠른 문자열에서 밑줄은 공백이 된다).
    'xk_file': '{!}pctfshared',
    'xk_magic': '{!}magic',
    'xk_version': '{!}version',
    'xk_pool': '{!}pool',
    'xk_i': '{!}i{reg1}',
    'xk_a': '{!}a{reg1}',
    'xk_n': '{!}n{reg1}',
    'xk_t': '{!}t{reg1}',
    'xk_pt': '{!}pt{reg1}',
    'xk_pn': '{!}pn{reg1}',
    'xk_filen': '{!}pctfshared{reg1}',
    'xk_index': '{!}pctfindex',
    'xk_f': '{!}f{reg1}',
    'x_dname0': '{!}기본 공용 파일',
    'x_dname': '{!}공용 파일 {reg2}',
    'x_head': '{!}공용 파일(세이브 밖에 저장, 여러 세이브가 함께 씀)',
    'x_sync_on': '{!}이 세이브의 자동 동기화: 켜짐 - 대상 [{s2}]^불러올 때 이 파일을 적용하고, 저장할 때 이 파일에 기록합니다',
    'x_sync_off': '{!}이 세이브의 자동 동기화: 꺼짐',
    'x_count': '{!}파일 {reg1} / {reg2}개',
    'x_nofiles': '{!}저장된 공용 파일이 없습니다. 아래에 이름을 넣고 저장하세요',
    'x_save': '{!}선택 파일에 저장',
    'x_load': '{!}선택 파일 불러오기',
    'x_sync_btn_on': '{!}자동 동기화 켜기',
    'x_sync_btn_off': '{!}자동 동기화 끄기',
    'x_del': '{!}선택 파일 삭제',
    'x_new_lbl': '{!}새 파일 이름',
    'x_new': '{!}새 이름으로 저장',
    'x_saved': '{!}[{s3}] 파일에 저장했습니다',
    'x_not_saved': '{!}데이터 오류가 있어 공용 파일에 저장하지 않았습니다',
    'x_loaded': '{!}[{s3}] 파일의 트리·병종·설정을 불러왔습니다',
    'x_auto_loaded': '{!}PCTF: 공용 파일의 트리·병종·설정을 적용했습니다',
    'x_nofile': '{!}공용 파일이 없거나 데이터 버전이 맞지 않습니다',
    'x_confirm': '{!}[{s3}] 파일의 트리, 병종 이름·유형·장비·능력치, 모집·프리셋·설정으로^지금 데이터를 덮어씁니다. 되돌릴 수 없습니다.^파티의 병력 수는 바뀌지 않습니다.',
    'x_load_ok': '{!}불러오기',
    'x_sync_confirm': '{!}[{s3}] 파일을 대상으로 자동 동기화 기능을 켜시겠습니까?^켜면 지금 바로 이 파일을 불러와 적용하고,^이후 이 세이브를 불러올 때 적용, 저장할 때 이 파일에 기록합니다.',
    'x_sync_ok': '{!}켜기',
    'x_save_confirm': '{!}[{s3}] 파일을 지금 데이터로 덮어씁니다.^이 파일로 자동 동기화하는 다른 세이브도 다음 로드 때 바뀝니다.',
    'x_save_ok': '{!}저장',
    'x_del_confirm': '{!}[{s3}] 파일을 지웁니다. 되돌릴 수 없습니다.^이 파일로 자동 동기화하던 세이브는 다음 저장 때 같은 자리에 다시 만듭니다.',
    'x_del_ok': '{!}삭제',
    'x_sync_set': '{!}[{s3}] 파일로 자동 동기화를 켜고 그 내용을 적용했습니다',
    'x_sync_set_new': '{!}[{s3}] 파일을 불러오지 못했습니다. 동기화는 켜졌고 다음 저장 때 지금 데이터를 씁니다',
    'x_sync_unset': '{!}이 세이브의 자동 동기화를 껐습니다',
    'x_deleted': '{!}[{s3}] 파일을 지웠습니다',
    'x_deleted_sync': '{!}[{s3}] 파일을 지우고 이 세이브의 자동 동기화를 껐습니다',
    'x_full': '{!}공용 파일은 최대 {reg1}개입니다. 목록에서 파일을 골라 덮어쓰거나 지우세요',
    'x_noname': '{!}새 파일 이름을 넣으세요',
    'x_nosel': '{!}먼저 목록에서 파일을 고르세요',
}


def local(i):
    return (LOCAL_TAG << 56) | i


def reg(i):
    return tagged('reg', i)


def check_slot_ranges():
    """PCTF 데이터 병종 슬롯 구역이 서로 겹치지 않는지 검사한다."""
    ranges = [('meta', 0, 8), ('tree', TREE_BASE, TREE_BASE + TREES * TREE_STRIDE),
              ('profile', PROFILE_BASE, PROFILE_BASE + POOL * PROFILE_STRIDE), ('ui', 4420, 4449),
              ('ui_overlay', UI_SCREEN_OV, UI_SCREEN_OV + 22), ('scratch', UI_SCRATCH, UI_SCRATCH + 10),
              ('g_tree', G_TREE_BASE, G_TREE_BASE + MAX_TREES), ('g_node', G_NODE_BASE, G_NODE_BASE + POOL * G_NODE_STRIDE),
              ('g_work', G_WORK, G_WORK + 2 * POOL), ('e_ov', E_OV, E_OV + E_KEYS), ('e_val', E_VAL, E_VAL + E_KEYS),
              ('g_snap', G_SNAP, G_SNAP + MAX_TREES + POOL * G_NODE_STRIDE), ('u_ui', UI_U_TROOP, UI_U_PAGE + 1),
              ('u_ov', U_OV, U_OV + U_KEYS), ('u_val', U_VAL, U_VAL + U_KEYS), ('s_ui', 8940, 8947),
              ('s_buf', S_BUF, S_BUF + len(STAT_ROWS)), ('s_ov', S_OV, S_OV + S_KEYS), ('r_ov', R_OV, R_OV + R_KEYS),
              ('c_ov', C_OV, C_OV + C_KEYS), ('r_base', R_BASE, R_BASE + MAX_TREES * R_STRIDE),
              ('eq_snap', EQ_SNAP, EQ_SNAP + EQ_SNAP_LEN), ('clone_map', CLONE_MAP, CLONE_MAP + POOL),
              ('settings', SET_COST, UI_SET_MODE + 1), ('p_ov', P_OV, P_OV + P_KEYS), ('set_ov', SET_OV, SET_OV + SET_KEYS),
              ('v_ov', V_OV, V_OV + 1), ('presets', PS_BASE, PS_BASE + PRESETS * PS_STRIDE),
              ('old_r_base', OLD_R_BASE, OLD_R_BASE + TREES * R_STRIDE), ('ws', WS_POOL, WS_DIALOG + 1),
              ('ws_ov', WS_OV, WS_OV + WS_KEYS), ('ws_map', WS_MAP, WS_MAP + POOL),
              ('t_map', T_FILTER, T_MAP + MAX_TREES), ('t_ov', T_OV, T_OV + T_KEYS), ('shared', X_DONE, X_MAP + X_FILES),
              ('equip_editor', EQX, X_END), ('leaf', LEAF_VIEW, LEAF_BUSY + 1), ('up_wage', UW_BASE, UW_BASE + POOL * UW_STRIDE),
              ('level', LV_BASE, LV_BASE + POOL), ('upgrade_xp', UXP_BASE, UXP_BASE + POOL), ('class', CLS_BASE, CLS_BASE + POOL), ('ws_lv', WS_LV_BUF, WS_LV_POOL + 1)]
    ranges.sort(key=lambda r: r[1])
    for (n1, a1, b1), (n2, a2, b2) in zip(ranges, ranges[1:]):
        if a2 < b1:
            raise SystemExit(f'슬롯 구역 겹침: {n1} {a1}~{b1 - 1} / {n2} {a2}~{b2 - 1}')


def build_scripts(o, c):
    """c: data, pool, holders, item_count, sample_items, main_party, q, sid, ek_body, ek_foot"""
    D, q, sid = c['data'], c['q'], c['sid']
    L = local
    neq = NEG | o['eq']
    lt = NEG | o['ge']
    le = NEG | o['gt']

    def op(name, *args):
        return (o[name], *args)

    def param(dest, n):
        return op('store_script_param', dest, n)

    def profile_base(dest, p):
        return [op('store_mul', dest, p, PROFILE_STRIDE), op('val_add', dest, PROFILE_BASE)]

    def get_field(dest, base, field, tmp):
        return [op('store_add', tmp, base, field), op('troop_get_slot', dest, D, tmp)]

    def set_field(base, field, value, tmp):
        return [op('store_add', tmp, base, field), op('troop_set_slot', D, tmp, value)]

    def expected_position(p, tree, node):
        """p번 Pool 병종의 1부터 시작하는 트리·노드 번호. 예비 병종은 호출하지 않는다."""
        return [op('store_div', tree, p, NODES), op('val_add', tree, 1),
                op('store_mod', node, p, NODES), op('val_add', node, 1)]

    reset = [
        op('try_for_range', L(0), 0, POOL),     # 편집된 병종의 이름·장비를 먼저 되돌린다.
        *profile_base(L(1), L(0)),
        *get_field(L(2), L(1), F_EDITED, L(3)),
        *get_field(L(4), L(1), F_EQUIP_SET, L(3)),
        op('val_add', L(2), L(4)),
        op('gt', L(2), 0),
        op('call_script', sid['pctf_reset_troop'], L(0)),
        op('try_end'),
        op('troop_set_slot', D, UI_TREE, 0), op('troop_set_slot', D, UI_NODE, 0),
        *[op('troop_set_slot', D, k, 0) for k in range(WS_POOL, WS_PAGE + 1)], op('troop_set_slot', D, T_FILTER, 0),
        op('troop_set_slot', D, UI_CLONE, 0),
        op('troop_set_slot', D, S_MAGIC, MAGIC), op('troop_set_slot', D, S_VERSION, VERSION),
        op('troop_set_slot', D, S_ENABLED, 1), op('troop_set_slot', D, S_TREES, TREES),
        op('troop_set_slot', D, S_POOL, POOL), op('troop_set_slot', D, S_STATE, 0),
        op('troop_set_slot', D, S_ERRORS, 0),
        op('try_for_range', L(0), 0, TREES),
        op('store_mul', L(1), L(0), TREE_STRIDE), op('val_add', L(1), TREE_BASE),
        op('store_mul', L(2), L(0), NODES), op('val_add', L(2), c['pool']),
        *set_field(L(1), T_STATUS, 1, L(3)), *set_field(L(1), T_ROOT, L(2), L(3)),
        *set_field(L(1), T_NODES, NODES, L(3)),
        op('try_end'),
        op('try_for_range', L(0), 0, POOL),
        *profile_base(L(1), L(0)),
        op('try_for_range', L(2), 0, PROFILE_STRIDE),
        *set_field(L(1), L(2), 0, L(3)),
        op('try_end'),
        op('try_begin'), (lt, L(0), WIRED),
        *expected_position(L(0), L(4), L(5)),
        *set_field(L(1), F_TREE, L(4), L(3)), *set_field(L(1), F_NODE, L(5), L(3)),
        op('try_end'),
        op('try_end'),
    ]

    validate = [
        op('assign', L(0), 0),
        op('troop_get_slot', L(1), D, S_MAGIC),
        op('try_begin'), (neq, L(1), MAGIC), op('val_add', L(0), 1), op('try_end'),
        op('troop_get_slot', L(1), D, S_VERSION),
        op('try_begin'), (neq, L(1), VERSION), op('val_add', L(0), 1), op('try_end'),
        op('try_for_range', L(2), 0, TREES),
        op('store_mul', L(3), L(2), TREE_STRIDE), op('val_add', L(3), TREE_BASE),
        *get_field(L(4), L(3), T_ROOT, L(5)),
        op('store_mul', L(6), L(2), NODES), op('val_add', L(6), c['pool']),
        op('try_begin'), (neq, L(4), L(6)), op('val_add', L(0), 1), op('try_end'),
        *get_field(L(4), L(3), T_NODES, L(5)),
        op('try_begin'), (neq, L(4), NODES), op('val_add', L(0), 1), op('try_end'),
        op('try_end'),
        op('try_for_range', L(2), 0, POOL),
        *profile_base(L(3), L(2)),
        *get_field(L(4), L(3), F_TREE, L(5)),
        *get_field(L(6), L(3), F_NODE, L(5)),
        op('assign', L(7), 0), op('assign', L(8), 0),
        op('try_begin'), (lt, L(2), WIRED), *expected_position(L(2), L(7), L(8)), op('try_end'),
        op('try_begin'), (neq, L(4), L(7)), op('val_add', L(0), 1),
        op('else_try'), (neq, L(6), L(8)), op('val_add', L(0), 1), op('try_end'),
        *get_field(L(15), L(3), F_EDITED, L(5)),
        op('try_begin'), op('gt', L(15), 1), op('val_add', L(0), 1),
        op('else_try'), (lt, L(15), 0), op('val_add', L(0), 1), op('try_end'),
        *get_field(L(20), L(3), F_TYPE, L(5)),
        op('try_begin'), op('ge', L(20), len(TYPE_NAMES)), op('val_add', L(0), 1),
        op('else_try'), (lt, L(20), 0), op('val_add', L(0), 1), op('try_end'),
        *get_field(L(19), L(3), F_EQUIP_SET, L(5)),
        op('try_begin'), op('eq', L(19), 1),
        op('try_for_range', L(16), 0, EQUIP_SLOTS),
        op('store_add', L(17), L(16), F_EQUIP),
        *get_field(L(24), L(3), L(17), L(5)),
        op('store_mod', L(18), L(24), IMOD_MUL), op('store_div', L(25), L(24), IMOD_MUL),     # 아이템+1, 접두사
        op('try_begin'), op('gt', L(18), c['item_count']), op('val_add', L(0), 1),
        op('else_try'), (lt, L(24), 0), op('val_add', L(0), 1),
        op('else_try'), op('ge', L(25), IM.N_IMODS), op('val_add', L(0), 1),
        op('else_try'), op('eq', L(18), 0), op('gt', L(25), 0), op('val_add', L(0), 1),
        op('else_try'), op('gt', L(18), 0),     # 아이템 유형이 착용 칸과 맞는지 검사한다.
        op('store_sub', L(21), L(18), 1),
        op('item_get_type', L(22), L(21)),
        op('call_script', sid['pctf_slot_accepts'], L(16), L(22)),
        op('try_begin'), op('eq', reg(0), 0), op('val_add', L(0), 1), op('try_end'),
        op('try_end'),
        op('try_end'),
        op('else_try'), (neq, L(19), 0), op('val_add', L(0), 1),
        op('try_end'),
        op('try_end'),
        op('try_for_range', L(23), 0, MAX_TREES),
        op('call_script', sid['pctf_g_check'], L(23)), op('val_add', L(0), reg(0)),
        op('try_end'),
        op('troop_set_slot', D, S_ERRORS, L(0)),
        op('assign', L(1), STATE_VALID),
        op('try_begin'), op('gt', L(0), 0), op('assign', L(1), STATE_INVALID), op('try_end'),
        op('troop_set_slot', D, S_STATE, L(1)),
        op('assign', reg(0), L(0)),
    ]

    restore = [
        param(L(0), 1),
        *profile_base(L(1), L(0)),
        *get_field(L(2), L(1), F_EDITED, L(3)),
        op('try_begin'), op('eq', L(2), 1),
        op('store_add', L(4), L(0), c['pool']),
        op('store_add', L(5), L(0), c['holders']),
        op('str_store_troop_name', 1, L(5)), op('troop_set_name', L(4), 1),
        op('str_store_troop_name_plural', 1, L(5)), op('troop_set_plural_name', L(4), 1),
        op('try_end'),
        *get_field(L(6), L(1), F_EQUIP_SET, L(3)),
        op('try_begin'), op('eq', L(6), 1),
        op('call_script', sid['pctf_apply_equipment'], L(0)),
        op('try_end'),
        op('call_script', sid['pctf_lv_apply'], L(0)),
        op('call_script', sid['pctf_cls_apply'], L(0)),
    ]

    apply_equipment = [
        param(L(0), 1),
        *profile_base(L(1), L(0)),
        op('store_add', L(2), L(0), c['pool']),
        *get_field(L(3), L(1), F_EQUIP_SET, L(4)),
        # troop_clear_inventory는 착용 칸(0~9)을 비우지 않고, troop_equip_items는 이미 찬 칸을 더 나은 아이템으로만 바꾼다.
        # 착용 칸을 직접 비우고 저장한 칸에 그대로 넣어야 복사 뒤 낮은 등급으로 바꾼 장비도 반영된다.
        op('troop_clear_inventory', L(2)),
        *[op('troop_set_inventory_slot', L(2), ek, -1) for ek in range(EQUIP_SLOTS)],
        op('try_begin'), op('eq', L(3), 1),
        op('try_for_range', L(5), 0, EQUIP_SLOTS),
        op('store_add', L(6), L(5), F_EQUIP),
        *get_field(L(8), L(1), L(6), L(4)),
        op('store_mod', L(7), L(8), IMOD_MUL), op('store_div', L(9), L(8), IMOD_MUL),
        op('gt', L(7), 0), op('val_sub', L(7), 1),
        op('troop_set_inventory_slot', L(2), L(5), L(7)),
        op('troop_set_inventory_slot_modifier', L(2), L(5), L(9)),
        op('try_end'),
        op('else_try'),
        *[op('troop_add_item', L(2), item, 0) for item in c['starter']],
        op('troop_equip_items', L(2)),
        op('try_end'),
    ]

    default_name = [    # 컴파일된 기본 이름을 s1에 만든다.
        param(L(0), 1),
        op('try_begin'), (lt, L(0), WIRED),
        *expected_position(L(0), reg(0), reg(1)),
        op('try_begin'), (lt, reg(1), 10), op('str_store_string', 1, q['dflt_lo']),
        op('else_try'), op('str_store_string', 1, q['dflt_hi']), op('try_end'),
        op('else_try'),
        op('store_sub', reg(1), L(0), WIRED), op('val_add', reg(1), 1),
        op('try_begin'), (lt, reg(1), 10), op('str_store_string', 1, q['dflt_res_lo']),
        op('else_try'), op('str_store_string', 1, q['dflt_res_hi']), op('try_end'),
        op('try_end'),
    ]

    def write_names(p, troop, holder):
        return [op('store_add', troop, p, c['pool']), op('store_add', holder, p, c['holders']),
                op('troop_set_name', troop, 1), op('troop_set_plural_name', troop, 1),
                op('troop_set_name', holder, 1), op('troop_set_plural_name', holder, 1)]

    set_name = [    # s1의 이름을 병종과 보관 영웅에 쓴다.
        param(L(0), 1),
        *write_names(L(0), L(1), L(2)),
        *profile_base(L(3), L(0)),
        *set_field(L(3), F_EDITED, 1, L(4)),
    ]

    reset_troop = [
        param(L(0), 1),
        *profile_base(L(1), L(0)),
        *set_field(L(1), F_EDITED, 0, L(2)),
        *set_field(L(1), F_TYPE, 0, L(2)),
        *set_field(L(1), F_EQUIP_SET, 0, L(2)),
        op('try_for_range', L(3), 0, EQUIP_SLOTS),
        op('store_add', L(4), L(3), F_EQUIP),
        *set_field(L(1), L(4), 0, L(2)),
        op('try_end'),
        op('call_script', sid['pctf_default_name'], L(0)),
        *write_names(L(0), L(5), L(6)),
        op('call_script', sid['pctf_apply_equipment'], L(0)),
        op('store_mul', L(7), L(0), UW_STRIDE), op('val_add', L(7), UW_BASE),     # 승급 비용·주급도 기본으로
        op('troop_set_slot', D, L(7), 0), op('val_add', L(7), 1), op('troop_set_slot', D, L(7), 0),
        op('store_add', L(7), L(0), LV_BASE), op('troop_set_slot', D, L(7), 0),     # 목표 레벨(이미 오른 레벨은 엔진이 못 내림)
        op('store_add', L(7), L(0), UXP_BASE), op('troop_set_slot', D, L(7), 0),    # 승급 경험치
        op('store_add', L(7), L(0), CLS_BASE), op('troop_set_slot', D, L(7), 0),    # 병과는 유형(신병)을 따른다
        op('call_script', sid['pctf_cls_apply'], L(0)),
    ]

    clone = [
        param(L(0), 1), param(L(1), 2),
        *profile_base(L(2), L(0)),
        *profile_base(L(3), L(1)),
        op('store_add', L(4), L(0), c['pool']),
        op('str_store_troop_name', 1, L(4)),
        op('call_script', sid['pctf_set_name'], L(1)),
        *get_field(L(5), L(2), F_TYPE, L(6)),
        *set_field(L(3), F_TYPE, L(5), L(6)),
        *get_field(L(5), L(2), F_EQUIP_SET, L(6)),
        *set_field(L(3), F_EQUIP_SET, L(5), L(6)),
        op('try_for_range', L(7), 0, EQUIP_SLOTS),
        op('store_add', L(8), L(7), F_EQUIP),
        *get_field(L(5), L(2), L(8), L(6)),
        *set_field(L(3), L(8), L(5), L(6)),
        op('try_end'),
        op('call_script', sid['pctf_apply_equipment'], L(1)),
        op('try_for_range', L(7), 0, UW_STRIDE),       # 승급 비용·주급
        op('store_mul', L(8), L(0), UW_STRIDE), op('val_add', L(8), UW_BASE), op('val_add', L(8), L(7)), op('troop_get_slot', L(5), D, L(8)),
        op('store_mul', L(8), L(1), UW_STRIDE), op('val_add', L(8), UW_BASE), op('val_add', L(8), L(7)), op('troop_set_slot', D, L(8), L(5)),
        op('try_end'),
        op('store_add', L(8), L(0), LV_BASE), op('troop_get_slot', L(5), D, L(8)),     # 목표 레벨: 원본의 지금 레벨까지
        op('store_add', L(9), L(0), c['pool']), op('store_character_level', L(6), L(9)), op('val_max', L(5), L(6)),
        op('store_add', L(8), L(1), LV_BASE), op('troop_set_slot', D, L(8), L(5)),
        op('call_script', sid['pctf_lv_apply'], L(1)),
        op('store_add', L(8), L(0), UXP_BASE), op('troop_get_slot', L(5), D, L(8)),     # 승급 경험치
        op('store_add', L(8), L(1), UXP_BASE), op('troop_set_slot', D, L(8), L(5)),
        op('store_add', L(8), L(0), CLS_BASE), op('troop_get_slot', L(5), D, L(8)),     # 병과
        op('store_add', L(8), L(1), CLS_BASE), op('troop_set_slot', D, L(8), L(5)),
        op('call_script', sid['pctf_cls_apply'], L(1)),
    ]

    selected = [    # 화면에서 선택한 Pool 번호를 reg0에 돌려준다. 공방 목록 선택(WS_POOL)이 우선이다.
        op('troop_get_slot', L(0), D, UI_TREE),
        op('troop_get_slot', L(1), D, UI_NODE),
        op('troop_get_slot', L(2), D, WS_POOL),
        op('try_begin'), op('gt', L(2), 0), op('store_sub', reg(0), L(2), 1),
        op('else_try'), (lt, L(0), TREES),
        op('store_mul', reg(0), L(0), NODES), op('val_add', reg(0), L(1)),
        op('else_try'),
        op('store_add', reg(0), WIRED, L(1)),
        op('try_end'),
    ]

    initialize = [
        op('troop_get_slot', L(0), D, S_MAGIC),
        op('troop_get_slot', L(1), D, S_VERSION),
        op('try_begin'), (neq, L(0), MAGIC), op('call_script', sid['pctf_reset']),
        op('else_try'), op('eq', L(1), 1),      # v1은 편집 표시 하나로 이름과 장비를 함께 나타냈다.
        op('try_for_range', L(2), 0, POOL),
        *profile_base(L(3), L(2)),
        *get_field(L(4), L(3), F_EDITED, L(5)),
        op('eq', L(4), 1),
        *set_field(L(3), F_EQUIP_SET, 1, L(5)),
        op('try_end'),
        op('troop_set_slot', D, S_VERSION, 2),
        op('try_end'),
        op('troop_get_slot', L(1), D, S_VERSION),
        op('try_begin'), op('eq', L(1), 2),     # v2는 장비를 앞 칸부터 저장했다. 착용 칸으로 다시 배치한다.
        op('try_for_range', L(2), 0, POOL),
        *profile_base(L(3), L(2)),
        *get_field(L(4), L(3), F_EQUIP_SET, L(5)),
        op('eq', L(4), 1),
        op('try_for_range', L(6), 0, EQUIP_SLOTS),
        op('store_add', L(7), L(6), F_EQUIP),
        *get_field(L(8), L(3), L(7), L(5)),
        op('store_add', L(9), L(6), UI_SCRATCH),
        op('troop_set_slot', D, L(9), L(8)),
        *set_field(L(3), L(7), 0, L(5)),
        op('try_end'),
        op('try_for_range', L(6), 0, EQUIP_SLOTS),
        op('store_add', L(9), L(6), UI_SCRATCH),
        op('troop_get_slot', L(8), D, L(9)),
        op('gt', L(8), 0), op('val_sub', L(8), 1),
        op('call_script', sid['pctf_place_item'], L(2), L(8)),
        op('try_end'),
        op('try_end'),
        op('troop_set_slot', D, S_VERSION, 3),
        op('try_end'),
        op('troop_get_slot', L(1), D, S_VERSION),
        op('try_begin'), op('eq', L(1), 3),     # v3의 고정 트리를 Graph로 옮긴다.
        op('call_script', sid['pctf_g_seed']),
        op('troop_set_slot', D, S_VERSION, 4),
        op('try_end'),
        op('troop_get_slot', L(1), D, S_VERSION),
        op('try_begin'), op('eq', L(1), 4),     # v4의 모집 설정을 20개용 구역으로 옮기고 늘어난 Root 칸을 비운다.
        op('try_for_range', L(2), 0, TREES * R_STRIDE),
        op('store_add', L(3), OLD_R_BASE, L(2)), op('troop_get_slot', L(4), D, L(3)), op('troop_set_slot', D, L(3), 0),
        op('store_add', L(3), R_BASE, L(2)), op('troop_set_slot', D, L(3), L(4)),
        op('try_end'),
        op('try_for_range', L(2), TREES * R_STRIDE, MAX_TREES * R_STRIDE),
        op('store_add', L(3), R_BASE, L(2)), op('troop_set_slot', D, L(3), 0),
        op('try_end'),
        op('try_for_range', L(2), TREES, MAX_TREES),
        op('store_add', L(3), G_TREE_BASE, L(2)), op('troop_set_slot', D, L(3), 0),
        op('try_end'),
        op('troop_set_slot', D, S_TREES, TREES), op('troop_set_slot', D, UI_T_PAGE, 0),
        op('try_for_range', L(2), 0, TREES),
        op('store_add', L(3), c.get('old_tree_names', 0), L(2)), op('str_store_troop_name', 7, L(3)),
        op('store_add', L(3), c.get('tree_names', 0), L(2)),
        op('troop_set_name', L(3), 7), op('troop_set_plural_name', L(3), 7),
        op('try_end'),
        op('troop_set_slot', D, S_VERSION, VERSION),
        op('try_end'),
        op('troop_get_slot', L(9), D, SEARCH_READY),    # 로드 뒤 처음 한 번만 비운다(장비 편집에서 돌아와도 검색어 유지).
        op('try_begin'), op('eq', L(9), 0), op('troop_set_slot', D, SEARCH_READY, 1),
        op('str_store_string', 6, q['blank']),      # 검색어 보관 영웅의 기본 이름(PCTF_Search)이 검색어로 쓰이지 않게 비운다.
        *[op('troop_set_name', c.get(k, 0), 6) for k in ('search_holder', 'search_trees', 'search_ws', 'status_holder', 'ws_name_buf',
                                                          'x_name_buf')],
        *[op('troop_set_slot', D, k, 0) for k in (WS_EDIT_POOL, WS_TYPE_BUF, WS_NAME_SET, WS_DIALOG)],     # 보관 이름과 함께 공방 입력 상태도 푼다
        op('try_end'),
        op('troop_get_slot', L(9), D, X_DONE),      # 로드(새 게임)마다 처음 한 번 공용 파일을 적용한다.
        op('try_begin'), op('eq', L(9), 0), op('troop_set_slot', D, X_DONE, 1),
        op('troop_get_slot', L(9), D, X_OFF), op('eq', L(9), 0),
        op('troop_get_slot', L(9), D, X_FILE), op('call_script', sid['pctf_x_import'], L(9)), op('eq', reg(0), 1),
        op('display_message', q['x_auto_loaded']),
        op('try_end'),
        op('call_script', sid['pctf_validate']),
    ]

    def in_type(value, types):
        """value가 types 중 하나이면 L(9)를 1로 만든다."""
        out = []
        for t in types:
            out += [op('try_begin'), op('eq', value, t), op('assign', L(9), 1), op('try_end')]
        return out

    slot_accepts = [    # (착용 칸, 아이템 유형) -> reg0 1/0
        param(L(0), 1), param(L(1), 2),
        op('assign', L(9), 0),
        op('try_begin'), (lt, L(0), 4), *in_type(L(1), WEAPON_TYPES), op('try_end'),
    ]
    for ek, t in ARMOR_SLOT_TYPE.items():
        slot_accepts += [op('try_begin'), op('eq', L(0), ek), op('eq', L(1), t), op('assign', L(9), 1), op('try_end')]
    slot_accepts.append(op('assign', reg(0), L(9)))

    item_allowed = [    # (아이템, 유형) -> reg0 1/0. 튜토리얼·연습용 아이템은 목록에서 뺀다(고유 아이템은 넣는다).
        param(L(0), 1), param(L(1), 2),
        op('assign', reg(0), 0),
        op('assign', L(3), 0),
    ]
    for lo, hi in c['excluded']:
        item_allowed += [op('try_begin'), op('ge', L(0), lo), (lt, L(0), hi), op('assign', L(3), 1), op('try_end')]
    item_allowed += [
        op('try_begin'), op('eq', L(3), 0),
        op('item_get_type', L(2), L(0)), op('eq', L(2), L(1)),
        op('assign', reg(0), 1),
        op('try_end'),
    ]

    place_item = [      # (Pool 번호, 아이템): 유형에 맞는 첫 빈 칸에 넣는다.
        param(L(0), 1), param(L(1), 2),
        *profile_base(L(2), L(0)),
        op('item_get_type', L(3), L(1)),
        op('assign', L(4), -1),
        op('try_for_range', L(5), 0, len(SLOT_NAMES)),
        op('eq', L(4), -1),
        op('call_script', sid['pctf_slot_accepts'], L(5), L(3)),
        op('eq', reg(0), 1),
        op('store_add', L(6), L(5), F_EQUIP),
        *get_field(L(7), L(2), L(6), L(8)),
        op('eq', L(7), 0),
        op('assign', L(4), L(6)),
        op('try_end'),
        op('try_begin'), op('ge', L(4), 0),
        op('store_add', L(9), L(1), 1),
        *set_field(L(2), L(4), L(9), L(8)),
        op('try_end'),
    ]

    default_equipment = [
        param(L(0), 1),
        *profile_base(L(1), L(0)),
        *set_field(L(1), F_EQUIP_SET, 0, L(2)),
        op('try_for_range', L(3), 0, EQUIP_SLOTS),
        op('store_add', L(4), L(3), F_EQUIP),
        *set_field(L(1), L(4), 0, L(2)),
        op('try_end'),
        op('call_script', sid['pctf_apply_equipment'], L(0)),
    ]

    T0, H0 = c['pool'], c['holders']
    b0 = PROFILE_BASE
    sample = [
        op('str_store_string', 1, q['sample_name']),
        op('troop_set_name', tagged('trp', T0), 1), op('troop_set_plural_name', tagged('trp', T0), 1),
        op('troop_set_name', tagged('trp', H0), 1), op('troop_set_plural_name', tagged('trp', H0), 1),
        op('troop_clear_inventory', tagged('trp', T0)),
        *[op('troop_set_inventory_slot', tagged('trp', T0), ek, -1) for ek in range(EQUIP_SLOTS)],
    ]
    for ek, item in zip(SAMPLE_SLOTS, c['sample_items']):
        sample += [op('troop_add_item', tagged('trp', T0), item, 0),
                   op('troop_set_slot', D, b0 + F_EQUIP + ek, item + 1)]
    sample += [
        op('troop_equip_items', tagged('trp', T0)),
        op('troop_set_slot', D, b0 + F_EDITED, 1),
        op('troop_set_slot', D, b0 + F_EQUIP_SET, 1),
        op('party_add_members', tagged('party', c['main_party']), tagged('trp', T0), 3),
        op('display_message', q['sample_done']),
    ]

    W, DUMMY = c['wardrobe'], c['dummy']
    in_group = []
    for g, (_, types) in enumerate(EQ_GROUPS):
        for t in types:
            in_group += [op('try_begin'), op('eq', L(0), g), op('eq', L(5), t), op('assign', L(6), 1), op('try_end')]

    ench_auto = []
    for im in IM.AUTO_ORDER:
        ench_auto += [op('try_begin'), op('eq', L(11), 0), op('item_has_modifier', L(7), im), op('assign', L(11), im), op('try_end')]
    eq_fill = [         # 현재 분류·쪽의 아이템을 보관 영웅의 인벤토리에 넣는다(고른 강화 등급을 붙여서).
        op('troop_get_slot', L(10), D, UI_EQ_IMOD),
        op('troop_get_slot', L(0), D, UI_EQ_GROUP),
        op('troop_get_slot', L(1), D, UI_EQ_PAGE),
        op('troop_get_inventory_capacity', L(2), W),
        op('val_sub', L(2), EQ_RESERVED), op('val_max', L(2), 1),
        op('store_mul', L(3), L(1), L(2)),
        op('store_add', L(4), L(3), L(2)),
        op('assign', L(8), 0),
        op('set_show_messages', 0),
        op('troop_clear_inventory', W),
        *[op('troop_set_inventory_slot', W, ek, -1) for ek in range(EQUIP_SLOTS)],
        op('try_for_range', L(7), 1, c['item_count']),
        op('item_get_type', L(5), L(7)),
        op('assign', L(6), 0),
        *in_group,
        op('eq', L(6), 1),
        op('call_script', sid['pctf_item_allowed'], L(7), L(5)),
        op('eq', reg(0), 1),
        op('try_begin'), op('ge', L(8), L(3)), (lt, L(8), L(4)),
        op('assign', L(11), 0),
        op('try_begin'), op('eq', L(10), -1),       # 최고 등급: 허용 접두사 중 가격 배율이 가장 높은 것
        *ench_auto,
        op('else_try'), op('gt', L(10), 0), op('item_has_modifier', L(7), L(10)), op('assign', L(11), L(10)),
        op('try_end'),
        op('troop_add_item', W, L(7), L(11)), op('try_end'),
        op('val_add', L(8), 1),
        op('try_end'),
        op('troop_sort_inventory', W),
        op('set_show_messages', 1),
        op('troop_set_slot', D, UI_EQ_TOTAL, L(8)),
        op('troop_set_slot', D, UI_EQ_PER, L(2)),
    ]

    eq_open = [         # (분류 또는 -1): 대역 병종을 꾸며 게임 기본 장비 화면을 연다.
        param(L(0), 1),
        op('try_begin'), op('ge', L(0), 0),
        op('troop_set_slot', D, UI_EQ_GROUP, L(0)), op('troop_set_slot', D, UI_EQ_PAGE, 0),
        op('try_end'),
        op('call_script', sid['pctf_eq_fill']),
        op('call_script', sid['pctf_selected']), op('assign', L(1), reg(0)),
        *profile_base(L(2), L(1)),
        op('store_add', L(3), L(1), c['pool']),
        op('str_store_troop_name', 1, L(3)),
        # 장비 화면의 플레이어 캐릭터창은 보관 영웅을 표시하므로 양쪽 모두 선택한 병종으로 맞춘다.
        op('troop_set_name', DUMMY, 1), op('troop_set_plural_name', DUMMY, 1),
        op('troop_set_name', W, 1), op('troop_set_plural_name', W, 1),
        op('troop_get_type', L(4), L(3)), op('troop_set_type', DUMMY, L(4)), op('troop_set_type', W, L(4)),
        op('str_store_troop_face_keys', 4, L(3), 0),
        op('troop_set_face_keys', DUMMY, 4, 0), op('troop_set_face_keys', DUMMY, 4, 1),
        op('troop_set_face_keys', W, 4, 0), op('troop_set_face_keys', W, 4, 1),
        op('set_show_messages', 0),
        op('troop_clear_inventory', DUMMY),
        *[op('troop_set_inventory_slot', DUMMY, ek, -1) for ek in range(EQUIP_SLOTS)],
        *get_field(L(5), L(2), F_EQUIP_SET, L(6)),
        op('try_begin'), op('eq', L(5), 1),
        op('try_for_range', L(7), 0, EQUIP_SLOTS),
        op('store_add', L(8), L(7), F_EQUIP),
        *get_field(L(10), L(2), L(8), L(6)),
        op('store_mod', L(9), L(10), IMOD_MUL), op('store_div', L(11), L(10), IMOD_MUL),
        op('gt', L(9), 0), op('val_sub', L(9), 1),
        op('troop_set_inventory_slot', DUMMY, L(7), L(9)),
        op('troop_set_inventory_slot_modifier', DUMMY, L(7), L(11)),
        op('try_end'),
        op('else_try'),
        *[op('troop_add_item', DUMMY, item, 0) for item in c['starter']],
        op('troop_equip_items', DUMMY),
        op('try_end'),
        op('set_show_messages', 1),
        op('troop_set_slot', D, UI_EQ_STATE, 1),
        op('set_player_troop', W),
        op('change_screen_equip_other', DUMMY),
    ]

    eq_collect = [      # 장비 화면에서 돌아오면 플레이어를 복구하고 대역의 장비를 병종에 적용한다.
        op('troop_get_slot', L(0), D, UI_EQ_STATE),
        op('try_begin'), op('eq', L(0), 1),
        op('troop_set_slot', D, UI_EQ_STATE, 0),
        op('set_player_troop', c['player']),
        op('call_script', sid['pctf_selected']), op('assign', L(1), reg(0)),
        *profile_base(L(2), L(1)),
        *set_field(L(2), F_EQUIP_SET, 1, L(3)),
        op('try_for_range', L(4), 0, EQUIP_SLOTS),
        op('store_add', L(5), L(4), F_EQUIP),
        op('assign', L(6), -1),
        op('assign', L(7), 0),
        op('try_begin'), (lt, L(4), len(SLOT_NAMES)),
        op('troop_get_inventory_slot', L(6), DUMMY, L(4)),
        op('try_begin'), op('ge', L(6), 0), op('troop_get_inventory_slot_modifier', L(7), DUMMY, L(4)), op('try_end'),
        op('try_end'),
        op('val_add', L(6), 1), op('val_max', L(6), 0),
        op('try_begin'), op('gt', L(6), 0), op('val_mul', L(7), IMOD_MUL), op('val_add', L(6), L(7)), op('try_end'),
        *set_field(L(2), L(5), L(6), L(3)),
        op('try_end'),
        op('call_script', sid['pctf_apply_equipment'], L(1)),
        op('try_end'),
    ]

    report = [op('call_script', sid['pctf_validate']), op('assign', reg(4), reg(0)),
              op('troop_get_slot', reg(0), D, S_VERSION), op('troop_get_slot', L(0), D, S_ENABLED),
              op('try_begin'), op('eq', L(0), 1), op('str_store_string', 1, q['st_on']),
              op('else_try'), op('str_store_string', 1, q['st_off']), op('try_end'),
              op('troop_get_slot', reg(2), D, S_TREES), op('troop_get_slot', reg(3), D, S_POOL),
              op('display_message', q['status'])]

    inject = [op('troop_set_slot', D, b0 + F_NODE, 99), op('display_message', q['injected'])]
    toggle = [
        op('troop_get_slot', reg(0), D, S_ENABLED),
        op('store_sub', reg(0), 1, reg(0)),
        op('troop_set_slot', D, S_ENABLED, reg(0)),
        op('display_message', q['toggled']),
    ]
    loaded = [
        op('troop_get_slot', L(9), D, UI_EQ_STATE),     # 장비 화면 도중의 상태가 남아 있으면 복구한다.
        op('try_begin'), op('eq', L(9), 1),
        op('troop_set_slot', D, UI_EQ_STATE, 0),
        op('set_player_troop', c['player']),
        op('try_end'),
        op('call_script', sid['pctf_eq_cancel']),
        op('troop_get_slot', L(9), D, UI_E_DIRTY),      # 적용하지 않은 편집은 세이브에 남기지 않는다.
        op('try_begin'), op('eq', L(9), 1),
        op('call_script', sid['pctf_e_restore']), op('troop_set_slot', D, UI_E_DIRTY, 0),
        op('try_end'),
        op('troop_set_slot', D, SEARCH_READY, 0),      # 세이브에는 이름이 남지 않으므로 다시 비우게 한다.
        op('troop_set_slot', D, X_DONE, 0),            # 세이브에 남은 표시와 무관하게 이번 로드에서 공용 파일을 다시 적용한다.
        op('call_script', sid['pctf_initialize']),
        op('assign', L(0), reg(0)),
        op('troop_get_slot', L(1), D, S_LOADS), op('val_add', L(1), 1), op('troop_set_slot', D, S_LOADS, L(1)),
        op('try_begin'), op('gt', L(0), 0),
        op('troop_set_slot', D, S_ENABLED, 0),
        op('display_message', q['not_ready']),
        op('else_try'),
        op('troop_get_slot', L(2), D, S_ENABLED), op('eq', L(2), 1),
        op('try_for_range', L(3), 0, POOL),
        op('call_script', sid['pctf_restore_troop'], L(3)),
        op('try_end'),
        op('try_end'),
        op('call_script', sid['pctf_up_names']),
    ]
    def node(dest, p):
        return [op('store_mul', dest, p, G_NODE_STRIDE), op('val_add', dest, G_NODE_BASE)]

    def out_of_range(flag, value, limit):
        return [op('try_begin'), (lt, value, 0), op('assign', flag, 1),
                op('else_try'), op('ge', value, limit), op('assign', flag, 1), op('try_end')]

    g_seed = [      # 기존 1-2-4-8-16 고정 트리를 Graph로 만든다.
        op('try_for_range', L(0), 0, POOL), *node(L(1), L(0)),
        op('try_for_range', L(2), 0, G_NODE_STRIDE),
        op('store_add', L(3), L(1), L(2)), op('troop_set_slot', D, L(3), 0),
        op('try_end'), op('try_end'),
        op('try_for_range', L(0), 0, MAX_TREES), op('store_add', L(1), G_TREE_BASE, L(0)),
        op('troop_set_slot', D, L(1), 0), op('try_end'),
        op('try_for_range', L(0), 0, TREES),
        op('store_add', L(1), G_TREE_BASE, L(0)), op('store_mul', L(2), L(0), NODES), op('val_add', L(2), 1),
        op('troop_set_slot', D, L(1), L(2)),
        op('try_end'),
        op('try_for_range', L(0), 0, WIRED), *node(L(1), L(0)),
        op('store_div', L(2), L(0), NODES), op('store_mod', L(3), L(0), NODES), op('val_add', L(3), 1),
        op('store_add', L(4), L(2), 1), *set_field(L(1), N_OWNER, L(4), L(5)),
        op('try_begin'), op('gt', L(3), 1), *set_field(L(1), N_PARENTS, 1, L(5)), op('try_end'),
        op('try_begin'), (le, L(3), BRANCH_NODES),
        op('store_mul', L(6), L(2), NODES), op('store_mul', L(7), L(3), 2), op('val_add', L(6), L(7)),
        *set_field(L(1), N_CHILD, L(6), L(5)),
        op('store_add', L(8), L(6), 1), *set_field(L(1), N_CHILD + 1, L(8), L(5)),
        op('try_end'),
        op('try_end'),
    ]

    g_reach = [     # (시작, 대상) -> reg0 1/0. 방문 표시는 G_WORK에 남는다.
        param(L(0), 1), param(L(1), 2),
        op('try_for_range', L(2), 0, POOL),
        op('store_add', L(3), G_WORK, L(2)), op('troop_set_slot', D, L(3), 0),
        op('try_end'),
        op('store_add', L(3), G_WORK, L(0)), op('troop_set_slot', D, L(3), 1),
        op('troop_set_slot', D, G_WORK + POOL, L(0)),
        op('assign', L(4), 1),
        op('try_for_range', L(5), 0, POOL),     # 노드는 한 번만 들어가므로 POOL칸이면 충분하다.
        op('gt', L(4), L(5)),
        op('store_add', L(6), G_WORK + POOL, L(5)), op('troop_get_slot', L(7), D, L(6)),
        *node(L(8), L(7)),
        op('try_for_range', L(9), 0, G_MAX_CHILDREN),
        op('store_add', L(10), L(8), N_CHILD), op('val_add', L(10), L(9)),
        op('troop_get_slot', L(11), D, L(10)),
        op('gt', L(11), 0), (le, L(11), POOL), op('val_sub', L(11), 1),
        op('store_add', L(12), G_WORK, L(11)), op('troop_get_slot', L(13), D, L(12)),
        op('eq', L(13), 0),
        op('troop_set_slot', D, L(12), 1),
        op('store_add', L(14), G_WORK + POOL, L(4)), op('troop_set_slot', D, L(14), L(11)),
        op('val_add', L(4), 1),
        op('try_end'),
        op('try_end'),
        op('store_add', L(3), G_WORK, L(1)), op('troop_get_slot', reg(0), D, L(3)),
    ]

    g_check = [     # (트리) -> reg0 손상 수, reg1 Root 없음 1/0, reg2 Root에서 닿지 않는 노드 수
        param(L(0), 1),
        op('assign', L(1), 0), op('assign', L(2), 0), op('assign', L(12), 0),
        op('store_add', L(4), L(0), 1),
        op('store_add', L(5), G_TREE_BASE, L(0)), op('troop_get_slot', L(6), D, L(5)),
        op('try_begin'), op('eq', L(6), 0), op('assign', L(2), 1),
        op('else_try'), op('gt', L(6), POOL), op('val_add', L(1), 1),
        op('else_try'), (lt, L(6), 0), op('val_add', L(1), 1),
        op('else_try'),
        op('store_sub', L(7), L(6), 1), *node(L(8), L(7)),
        *get_field(L(9), L(8), N_OWNER, L(10)), *get_field(L(11), L(8), N_PARENTS, L(10)),
        op('try_begin'), (neq, L(9), L(4)), op('val_add', L(1), 1),
        op('else_try'), op('gt', L(11), 0), op('val_add', L(1), 1),
        op('else_try'), op('call_script', sid['pctf_g_reach'], L(7), L(7)), op('assign', L(12), 1),
        op('try_end'),
        op('try_end'),
        op('assign', L(3), 0),
        op('try_for_range', L(13), 0, POOL), *node(L(14), L(13)),
        *get_field(L(15), L(14), N_OWNER, L(10)),
        op('eq', L(15), L(4)),
        op('try_begin'), op('eq', L(12), 1),
        op('store_add', L(16), G_WORK, L(13)), op('troop_get_slot', L(17), D, L(16)),
        op('eq', L(17), 0), op('val_add', L(3), 1),
        op('try_end'),
        op('try_for_range', L(18), 0, G_MAX_CHILDREN),
        op('store_add', L(19), L(14), N_CHILD), op('val_add', L(19), L(18)),
        op('troop_get_slot', L(20), D, L(19)),
        op('try_begin'), (lt, L(20), 0), op('val_add', L(1), 1),
        op('else_try'), op('gt', L(20), POOL), op('val_add', L(1), 1),
        op('else_try'), op('gt', L(20), 0),
        op('store_sub', L(21), L(20), 1), *node(L(22), L(21)),
        *get_field(L(23), L(22), N_OWNER, L(10)),
        op('try_begin'), (neq, L(23), L(4)), op('val_add', L(1), 1), op('try_end'),
        op('try_end'),
        op('try_end'),
        op('try_end'),
        op('assign', reg(0), L(1)), op('assign', reg(1), L(2)), op('assign', reg(2), L(3)),
    ]

    g_add = [       # (트리, Pool) -> reg0 오류 코드
        param(L(0), 1), param(L(1), 2), op('assign', L(2), 0),
        op('troop_get_slot', L(15), D, S_TREES), *out_of_range(L(2), L(0), L(15)), *out_of_range(L(2), L(1), POOL),
        op('try_begin'), op('eq', L(2), 1), op('assign', reg(0), G_E_RANGE),
        op('else_try'), *node(L(3), L(1)), *get_field(L(4), L(3), N_OWNER, L(5)),
        op('try_begin'), op('gt', L(4), 0), op('assign', reg(0), G_E_OWNED),
        op('else_try'), op('store_add', L(6), L(0), 1), *set_field(L(3), N_OWNER, L(6), L(5)),
        *set_field(L(3), N_PARENTS, 0, L(5)), op('assign', reg(0), G_OK),
        op('try_end'),
        op('try_end'),
    ]

    g_remove = [    # (Pool) -> reg0. 노드와 연결만 지우고 병종 프로필은 유지한다.
        param(L(0), 1), op('assign', L(1), 0), *out_of_range(L(1), L(0), POOL),
        op('try_begin'), op('eq', L(1), 1), op('assign', reg(0), G_E_RANGE),
        op('else_try'), *node(L(2), L(0)), *get_field(L(3), L(2), N_OWNER, L(4)),
        op('try_begin'), op('eq', L(3), 0), op('assign', reg(0), G_E_TREE),
        op('else_try'),
        op('try_for_range', L(5), 0, G_MAX_CHILDREN),      # 나가는 연결
        op('store_add', L(6), L(2), N_CHILD), op('val_add', L(6), L(5)),
        op('troop_get_slot', L(7), D, L(6)), op('gt', L(7), 0),
        op('troop_set_slot', D, L(6), 0), op('val_sub', L(7), 1), *node(L(8), L(7)),
        *get_field(L(9), L(8), N_PARENTS, L(4)), op('val_sub', L(9), 1), op('val_max', L(9), 0),
        *set_field(L(8), N_PARENTS, L(9), L(4)),
        op('try_end'),
        op('store_add', L(10), L(0), 1),
        op('try_for_range', L(11), 0, POOL), *node(L(12), L(11)),                 # 들어오는 연결
        op('try_for_range', L(13), 0, G_MAX_CHILDREN),
        op('store_add', L(14), L(12), N_CHILD), op('val_add', L(14), L(13)),
        op('troop_get_slot', L(15), D, L(14)), op('eq', L(15), L(10)),
        op('troop_set_slot', D, L(14), 0),
        op('try_end'),
        op('try_end'),
        op('store_sub', L(16), L(3), 1), op('val_add', L(16), G_TREE_BASE),
        op('try_begin'), op('troop_get_slot', L(17), D, L(16)), op('eq', L(17), L(10)),
        op('troop_set_slot', D, L(16), 0), op('try_end'),
        *set_field(L(2), N_OWNER, 0, L(4)), *set_field(L(2), N_PARENTS, 0, L(4)),
        op('assign', reg(0), G_OK),
        op('try_end'),
        op('try_end'),
    ]

    g_connect = [   # (Source, Target) -> reg0 오류 코드
        param(L(0), 1), param(L(1), 2), op('assign', L(20), 0),
        *out_of_range(L(20), L(0), POOL), *out_of_range(L(20), L(1), POOL),
        op('try_begin'), op('eq', L(20), 1), op('assign', reg(0), G_E_RANGE),
        op('else_try'),
        *node(L(2), L(0)), *node(L(3), L(1)),
        *get_field(L(4), L(2), N_OWNER, L(16)), *get_field(L(5), L(3), N_OWNER, L(16)),
        op('store_sub', L(6), L(4), 1), op('val_add', L(6), G_TREE_BASE), op('troop_get_slot', L(8), D, L(6)),
        op('store_add', L(14), L(1), 1),
        op('assign', L(9), 0), op('assign', L(10), -1),
        op('try_for_range', L(11), 0, G_MAX_CHILDREN),
        op('store_add', L(12), L(2), N_CHILD), op('val_add', L(12), L(11)),
        op('troop_get_slot', L(13), D, L(12)),
        op('try_begin'), op('eq', L(13), 0),
        op('try_begin'), op('eq', L(10), -1), op('assign', L(10), L(12)), op('try_end'),
        op('else_try'), op('eq', L(13), L(14)), op('assign', L(9), 1),
        op('try_end'),
        op('try_end'),
        op('call_script', sid['pctf_g_reach'], L(1), L(0)), op('assign', L(15), reg(0)),
        op('try_begin'), op('eq', L(4), 0), op('assign', L(21), G_E_TREE),
        op('else_try'), (neq, L(4), L(5)), op('assign', L(21), G_E_TREE),
        op('else_try'), op('eq', L(0), L(1)), op('assign', L(21), G_E_SELF),
        op('else_try'), op('eq', L(9), 1), op('assign', L(21), G_E_DUP),
        op('else_try'), op('eq', L(8), L(14)), op('assign', L(21), G_E_ROOT),
        op('else_try'), op('eq', L(10), -1), op('assign', L(21), G_E_FULL),
        op('else_try'), op('eq', L(15), 1), op('assign', L(21), G_E_CYCLE),
        op('else_try'),
        op('troop_set_slot', D, L(10), L(14)),
        *get_field(L(17), L(3), N_PARENTS, L(16)), op('val_add', L(17), 1), *set_field(L(3), N_PARENTS, L(17), L(16)),
        op('assign', L(21), G_OK),
        op('try_end'),
        op('assign', reg(0), L(21)),
        op('try_end'),
    ]

    g_disconnect = [    # (Source, Target) -> reg0. 두 노드는 유지한다.
        param(L(0), 1), param(L(1), 2), op('assign', L(2), 0),
        *out_of_range(L(2), L(0), POOL), *out_of_range(L(2), L(1), POOL),
        op('try_begin'), op('eq', L(2), 1), op('assign', reg(0), G_E_RANGE),
        op('else_try'),
        *node(L(3), L(0)), *node(L(4), L(1)), op('store_add', L(5), L(1), 1), op('assign', L(6), G_E_NO_EDGE),
        op('try_for_range', L(7), 0, G_MAX_CHILDREN),
        op('store_add', L(8), L(3), N_CHILD), op('val_add', L(8), L(7)),
        op('troop_get_slot', L(9), D, L(8)), op('eq', L(9), L(5)),
        op('troop_set_slot', D, L(8), 0), op('assign', L(6), G_OK),
        op('try_end'),
        op('try_begin'), op('eq', L(6), G_OK),
        *get_field(L(10), L(4), N_PARENTS, L(11)), op('val_sub', L(10), 1), op('val_max', L(10), 0),
        *set_field(L(4), N_PARENTS, L(10), L(11)),
        op('try_end'),
        op('assign', reg(0), L(6)),
        op('try_end'),
    ]

    g_set_root = [  # (트리, Pool) -> reg0
        param(L(0), 1), param(L(1), 2), op('assign', L(2), 0),
        op('troop_get_slot', L(15), D, S_TREES), *out_of_range(L(2), L(0), L(15)), *out_of_range(L(2), L(1), POOL),
        op('try_begin'), op('eq', L(2), 1), op('assign', reg(0), G_E_RANGE),
        op('else_try'),
        *node(L(3), L(1)), *get_field(L(4), L(3), N_OWNER, L(5)), *get_field(L(6), L(3), N_PARENTS, L(5)),
        op('store_add', L(7), L(0), 1),
        op('try_begin'), (neq, L(4), L(7)), op('assign', reg(0), G_E_TREE),
        op('else_try'), op('gt', L(6), 0), op('assign', reg(0), G_E_ROOT),
        op('else_try'), op('store_add', L(8), G_TREE_BASE, L(0)), op('store_add', L(9), L(1), 1),
        op('troop_set_slot', D, L(8), L(9)), op('assign', reg(0), G_OK),
        op('try_end'),
        op('try_end'),
    ]
    def copy_graph(to_snapshot):
        src_root, dst_root = (G_TREE_BASE, G_SNAP) if to_snapshot else (G_SNAP, G_TREE_BASE)
        src_node, dst_node = (G_NODE_BASE, G_SNAP + MAX_TREES) if to_snapshot else (G_SNAP + MAX_TREES, G_NODE_BASE)
        return [
            op('try_for_range', L(0), 0, MAX_TREES),
            op('store_add', L(1), src_root, L(0)), op('store_add', L(2), dst_root, L(0)),
            op('troop_get_slot', L(3), D, L(1)), op('troop_set_slot', D, L(2), L(3)),
            op('try_end'),
            op('try_for_range', L(0), 0, POOL * G_NODE_STRIDE),
            op('store_add', L(1), src_node, L(0)), op('store_add', L(2), dst_node, L(0)),
            op('troop_get_slot', L(3), D, L(1)), op('troop_set_slot', D, L(2), L(3)),
            op('try_end'),
        ]

    e_snapshot = copy_graph(True)
    e_restore = copy_graph(False)
    e_open = [      # (트리) 편집 시작: 현재 Graph를 보관하고 Root를 선택한다.
        param(L(0), 1),
        op('troop_get_slot', L(3), D, UI_E_DIRTY),      # 적용 없이 닫힌 편집이 기준값이 되지 않게 되돌린다.
        op('try_begin'), op('eq', L(3), 1), op('call_script', sid['pctf_e_restore']), op('try_end'),
        op('call_script', sid['pctf_e_snapshot']),
        op('troop_set_slot', D, UI_S10_TREE, L(0)),
        op('store_add', L(1), G_TREE_BASE, L(0)), op('troop_get_slot', L(2), D, L(1)),
        op('troop_set_slot', D, UI_E_NODE, L(2)),
        op('troop_set_slot', D, UI_E_MODE, E_NORMAL), op('troop_set_slot', D, UI_E_PAGE, 0),
        op('troop_set_slot', D, UI_E_DIRTY, 0), op('troop_set_slot', D, UI_E_LEAVE, 0),
        op('troop_set_slot', D, UI_E_FILTER, 0),
        op('str_store_string', 7, q['blank']), op('troop_set_name', c.get('search_holder', 0), 7),
        op('call_script', sid['pctf_e_focus']),
    ]
    e_focus = [     # 목록 쪽을 선택 노드가 보이는 쪽으로 맞춘다.
        op('troop_get_slot', L(0), D, UI_S10_TREE), op('troop_get_slot', L(1), D, UI_E_NODE),
        op('store_add', L(2), L(0), 1), op('assign', L(3), 0),
        op('try_begin'), op('gt', L(1), 0),
        op('store_sub', L(4), L(1), 1),
        op('try_for_range', L(5), 0, L(4)),
        *node(L(6), L(5)), op('troop_get_slot', L(7), D, L(6)), op('eq', L(7), L(2)),
        op('val_add', L(3), 1),
        op('try_end'),
        op('store_div', L(8), L(3), E_ROWS), op('troop_set_slot', D, UI_E_PAGE, L(8)),
        op('else_try'), op('troop_set_slot', D, UI_E_PAGE, 0),
        op('try_end'),
        op('troop_get_slot', L(9), D, UI_E_FILTER),     # 필터 중에는 순서가 달라지므로 첫 쪽부터 보인다.
        op('try_begin'), op('gt', L(9), 0), op('troop_set_slot', D, UI_E_PAGE, 0), op('try_end'),
    ]
    e_ancestors = [ # (Pool) 자신과 조상을 G_WORK에 1로 표시한다. 이들을 대상으로 연결하면 순환이 된다.
        param(L(0), 1),
        op('try_for_range', L(1), 0, POOL),
        op('store_add', L(2), G_WORK, L(1)), op('troop_set_slot', D, L(2), 0),
        op('try_end'),
        op('store_add', L(2), G_WORK, L(0)), op('troop_set_slot', D, L(2), 1),
        op('assign', L(3), 1),
        op('try_for_range', L(4), 0, POOL),
        op('eq', L(3), 1), op('assign', L(3), 0),
        op('try_for_range', L(5), 0, POOL),
        op('store_add', L(6), G_WORK, L(5)), op('troop_get_slot', L(7), D, L(6)), op('eq', L(7), 0),
        *node(L(8), L(5)),
        op('try_for_range', L(9), 0, G_MAX_CHILDREN),
        op('store_add', L(10), L(8), N_CHILD), op('val_add', L(10), L(9)),
        op('troop_get_slot', L(11), D, L(10)), op('gt', L(11), 0), (le, L(11), POOL),
        op('val_sub', L(11), 1), op('val_add', L(11), G_WORK),
        op('troop_get_slot', L(12), D, L(11)), op('eq', L(12), 1),
        op('troop_set_slot', D, L(6), 1), op('assign', L(3), 1),
        op('try_end'),
        op('try_end'),
        op('try_end'),
    ]
    party = tagged('party', c['main_party'])
    u_find = [      # (Pool) -> reg0 스택 또는 -1, reg1 인원, reg2 부상, reg3 승급 가능
        param(L(0), 1), op('store_add', L(1), L(0), c['pool']),
        op('assign', reg(0), -1), op('assign', reg(1), 0), op('assign', reg(2), 0), op('assign', reg(3), 0),
        op('party_get_num_companion_stacks', L(2), party),
        op('try_for_range', L(3), 0, L(2)),
        op('party_stack_get_troop_id', L(4), party, L(3)), op('eq', L(4), L(1)),
        op('assign', reg(0), L(3)),
        op('party_stack_get_size', reg(1), party, L(3)),
        op('party_stack_get_num_wounded', reg(2), party, L(3)),
        op('party_stack_get_num_upgradeable', reg(3), party, L(3)),
        op('try_end'),
    ]
    u_cost = [      # (Pool) -> reg0 1명당 비용. game_get_upgrade_cost의 원래 구간과 같다.
        param(L(0), 1), op('store_add', L(1), L(0), c['pool']), op('store_character_level', L(2), L(1)),
        op('assign', reg(0), 200), op('assign', L(9), 0),
    ]
    for limit, cost in ((5, 10), (10, 20), (15, 40), (20, 80), (25, 120), (30, 160)):
        u_cost += [op('try_begin'), (le, L(2), limit), (lt, L(9), 1), op('assign', reg(0), cost), op('assign', L(9), 1), op('try_end')]
    u_cost += [     # 병종별로 정한 승급 비용(0은 위의 기본값)
        op('store_mul', L(5), L(0), UW_STRIDE), op('val_add', L(5), UW_BASE + UW_COST), op('troop_get_slot', L(6), D, L(5)),
        op('try_begin'), op('gt', L(6), 0), op('assign', reg(0), L(6)), op('try_end'),
    ]
    u_max = [       # (Pool) -> reg0 지금 승급할 수 있는 최대 인원
        param(L(0), 1), op('assign', L(1), 0),
        op('call_script', sid['pctf_u_find'], L(0)),
        op('try_begin'), op('ge', reg(0), 0),
        op('store_sub', L(1), reg(1), reg(2)),
        op('try_begin'), op('gt', L(1), reg(3)), op('assign', L(1), reg(3)), op('try_end'),
        op('call_script', sid['pctf_u_cost'], L(0)), op('assign', L(2), reg(0)),
        op('store_troop_gold', L(3), c['player']), op('store_div', L(4), L(3), L(2)),
        op('try_begin'), op('gt', L(1), L(4)), op('assign', L(1), L(4)), op('try_end'),
        op('val_max', L(1), 0),
        op('try_end'),
        op('assign', reg(0), L(1)),
    ]
    u_do = [        # (원본, 대상, 수량) -> reg0 오류 코드. 검사를 모두 통과한 뒤에만 변경한다.
        param(L(0), 1), param(L(1), 2), param(L(2), 3),
        op('call_script', sid['pctf_u_find'], L(0)), op('assign', L(3), reg(0)), op('assign', L(4), reg(3)),
        *node(L(5), L(0)), op('store_add', L(6), L(1), 1), op('assign', L(7), 0),
        op('try_for_range', L(8), 0, G_MAX_CHILDREN),
        op('store_add', L(9), L(5), N_CHILD), op('val_add', L(9), L(8)),
        op('troop_get_slot', L(9), D, L(9)), op('eq', L(9), L(6)), op('assign', L(7), 1),
        op('try_end'),
        op('call_script', sid['pctf_u_max'], L(0)), op('assign', L(10), reg(0)),
        op('try_begin'), (lt, L(3), 0), op('assign', L(11), U_E_STACK),
        op('else_try'), op('eq', L(7), 0), op('assign', L(11), U_E_EDGE),
        op('else_try'), (lt, L(2), 1), op('assign', L(11), U_E_QTY),
        op('else_try'), op('gt', L(2), L(10)),
        op('call_script', sid['pctf_u_find'], L(0)), op('store_sub', L(16), reg(1), reg(2)), op('assign', L(17), reg(3)),
        op('call_script', sid['pctf_u_cost'], L(0)), op('store_mul', L(18), reg(0), L(2)),
        op('store_troop_gold', L(19), c['player']),
        op('try_begin'), op('gt', L(2), L(17)), op('assign', L(11), U_E_UPG),
        op('else_try'), op('gt', L(2), L(16)), op('assign', L(11), U_E_HEALTHY),
        op('else_try'), op('gt', L(18), L(19)), op('assign', L(11), U_E_GOLD),
        op('else_try'), op('assign', L(11), U_E_QTY), op('try_end'),
        op('else_try'),
        op('call_script', sid['pctf_u_cost'], L(0)), op('store_mul', L(12), reg(0), L(2)),
        op('troop_remove_gold', c['player'], L(12)),
        op('store_add', L(13), L(0), c['pool']), op('store_add', L(14), L(1), c['pool']),
        op('party_remove_members', party, L(13), L(2)),
        op('party_add_members', party, L(14), L(2)),
        op('call_script', sid['pctf_u_find'], L(0)),
        op('try_begin'), op('ge', reg(0), 0),
        op('store_sub', L(15), L(4), L(2)), op('val_max', L(15), 0),
        op('party_stack_set_num_upgradeable', party, reg(0), L(15)),
        op('try_end'),
        op('assign', L(11), U_OK),
        op('try_end'),
        op('assign', reg(0), L(11)),
    ]
    s_open = [      # (Pool) 편집 버퍼에 병종의 현재 능력치를 읽는다.
        param(L(0), 1), op('store_add', L(1), L(0), c['pool']),
        op('store_add', L(2), L(0), 1), op('troop_set_slot', D, UI_S_TROOP, L(2)),
        op('troop_set_slot', D, UI_S_DIRTY, 0), op('troop_set_slot', D, UI_S_MODE, 0),
    ]
    for g, (kind, idx, _, _, _, _) in enumerate(STAT_ROWS):
        if kind == 2:
            s_open.append(op('store_skill_level', L(3), idx, L(1)))
        else:
            s_open.append(op({0: 'store_attribute_level', 1: 'store_proficiency_level'}[kind], L(3), L(1), idx))
        s_open.append(op('troop_set_slot', D, S_BUF + g, L(3)))
    s_apply = [     # 버퍼를 병종에 쓴다. 대상이 없으면 아무것도 하지 않는다.
        op('troop_get_slot', L(0), D, UI_S_TROOP), op('try_begin'), op('gt', L(0), 0),
        op('val_sub', L(0), 1), op('store_add', L(1), L(0), c['pool']),
    ]
    for g, (kind, idx, _, _, _, _) in enumerate(STAT_ROWS):
        setter = {0: 'troop_set_attribute', 1: 'troop_set_proficiency', 2: 'troop_set_skill'}[kind]
        s_apply += [op('troop_get_slot', L(2), D, S_BUF + g), op(setter, L(1), idx, L(2))]
    s_apply += [op('troop_set_slot', D, UI_S_DIRTY, 0), op('try_end')]
    r_cost = [      # (트리) -> reg0 1명당 비용. 0은 기본값
        param(L(0), 1), op('store_mul', L(1), L(0), R_STRIDE), op('val_add', L(1), R_BASE + 1),
        op('troop_get_slot', reg(0), D, L(1)),
        op('try_begin'), op('eq', reg(0), 0), op('troop_get_slot', reg(0), D, SET_COST),
        op('try_begin'), op('eq', reg(0), 0), op('assign', reg(0), R_DEFAULT_COST), op('try_end'),
        op('try_end'),
        op('try_begin'), (lt, reg(0), 0), op('assign', reg(0), 0), op('try_end'),
    ]
    r_do = [        # (트리, 수량) -> reg0 오류 코드. 모든 검사를 통과한 뒤에만 골드와 병력을 바꾼다.
        param(L(0), 1), param(L(1), 2),
        op('store_mul', L(2), L(0), R_STRIDE), op('val_add', L(2), R_BASE), op('troop_get_slot', L(3), D, L(2)),
        op('store_add', L(4), G_TREE_BASE, L(0)), op('troop_get_slot', L(5), D, L(4)),
        op('call_script', sid['pctf_r_cost'], L(0)), op('store_mul', L(6), reg(0), L(1)),
        op('party_get_free_companions_capacity', L(7), party),
        op('store_troop_gold', L(8), c['player']),
        op('try_begin'), (neq, L(3), 1), op('assign', L(9), R_E_OFF),
        op('else_try'), op('eq', L(5), 0), op('assign', L(9), R_E_ROOT),
        op('else_try'), (lt, L(1), 1), op('assign', L(9), R_E_QTY),
        op('else_try'), op('gt', L(1), L(7)), op('assign', L(9), R_E_QTY),
        op('else_try'), op('gt', L(6), L(8)), op('assign', L(9), R_E_GOLD),
        op('else_try'),
        op('troop_remove_gold', c['player'], L(6)),
        op('store_sub', L(10), L(5), 1), op('val_add', L(10), c['pool']),
        op('party_add_members', party, L(10), L(1)),
        op('assign', L(9), R_OK),
        op('try_end'),
        op('assign', reg(0), L(9)),
    ]
    tree_names = c.get('tree_names', 0)
    eq_begin = [    # (Pool) 장비 편집 시작 시 현재 장비를 보관한다.
        param(L(0), 1), *profile_base(L(1), L(0)),
        op('troop_set_slot', D, EQ_SNAP, 1), op('store_add', L(2), L(0), 1), op('troop_set_slot', D, EQ_SNAP + 1, L(2)),
        *get_field(L(3), L(1), F_EQUIP_SET, L(4)), op('troop_set_slot', D, EQ_SNAP + 2, L(3)),
        op('try_for_range', L(5), 0, EQUIP_SLOTS),
        op('store_add', L(6), L(5), F_EQUIP), *get_field(L(7), L(1), L(6), L(4)),
        op('store_add', L(8), L(5), EQ_SNAP + 3), op('troop_set_slot', D, L(8), L(7)),
        op('try_end'),
    ]
    eq_end = [op('troop_set_slot', D, EQ_SNAP, 0)]
    eq_cancel = [   # 보관한 장비로 되돌린다. 보관본이 없으면 아무것도 하지 않는다(호출한 쪽으로 실패를 전파하지 않는다).
        op('troop_get_slot', L(0), D, EQ_SNAP), op('try_begin'), op('eq', L(0), 1),
        op('troop_get_slot', L(1), D, EQ_SNAP + 1), op('gt', L(1), 0), op('val_sub', L(1), 1),
        *profile_base(L(2), L(1)),
        op('troop_get_slot', L(3), D, EQ_SNAP + 2), *set_field(L(2), F_EQUIP_SET, L(3), L(4)),
        op('try_for_range', L(5), 0, EQUIP_SLOTS),
        op('store_add', L(6), L(5), EQ_SNAP + 3), op('troop_get_slot', L(7), D, L(6)),
        op('store_add', L(8), L(5), F_EQUIP), *set_field(L(2), L(8), L(7), L(4)),
        op('try_end'),
        op('call_script', sid['pctf_apply_equipment'], L(1)),
        op('troop_set_slot', D, EQ_SNAP, 0),
        op('try_end'),
    ]

    def owned_by(p, owner, tmp):
        return [*node(tmp, p), op('troop_get_slot', tmp, D, tmp), op('eq', tmp, owner)]

    t_clear = [     # (트리) 모든 노드를 트리에서 빼고 모집을 끈다. 프로필은 유지한다.
        param(L(0), 1), op('store_add', L(1), L(0), 1),
        op('try_for_range', L(2), 0, POOL), *owned_by(L(2), L(1), L(3)),
        op('call_script', sid['pctf_g_remove'], L(2)),
        op('try_end'),
        op('store_add', L(4), G_TREE_BASE, L(0)), op('troop_set_slot', D, L(4), 0),
        op('store_mul', L(5), L(0), R_STRIDE), op('val_add', L(5), R_BASE), op('troop_set_slot', D, L(5), 0),
    ]
    t_clone = [     # (원본 트리, 대상 트리) -> reg0. 구조, 프로필(이름·유형·장비), 능력치를 복사한다.
        param(L(0), 1), param(L(1), 2), op('store_add', L(2), L(0), 1), op('store_add', L(3), L(1), 1),
        op('assign', L(4), 0), op('assign', L(5), 0), op('assign', L(6), 0),
        op('try_for_range', L(7), 0, POOL), *node(L(8), L(7)), op('troop_get_slot', L(8), D, L(8)),
        op('try_begin'), op('eq', L(8), L(2)), op('val_add', L(4), 1),
        op('else_try'), op('eq', L(8), L(3)), op('val_add', L(5), 1),
        op('else_try'), op('eq', L(8), 0), op('val_add', L(6), 1),
        op('try_end'),
        op('try_end'),
        op('try_begin'), op('eq', L(0), L(1)), op('assign', L(20), T_E_SAME),
        op('else_try'), op('gt', L(5), 0), op('assign', L(20), T_E_NOT_EMPTY),
        op('else_try'), op('gt', L(4), L(6)), op('assign', L(20), T_E_POOL),
        op('else_try'),
        op('try_for_range', L(7), 0, POOL), op('store_add', L(8), CLONE_MAP, L(7)), op('troop_set_slot', D, L(8), 0), op('try_end'),
        op('assign', L(9), 0),
        op('try_for_range', L(7), 0, POOL), *owned_by(L(7), L(2), L(8)),
        op('assign', L(10), -1),
        op('try_for_range', L(11), L(9), POOL), op('eq', L(10), -1),
        *node(L(12), L(11)), op('troop_get_slot', L(12), D, L(12)), op('eq', L(12), 0),
        op('assign', L(10), L(11)),
        op('try_end'),
        op('call_script', sid['pctf_g_add'], L(1), L(10)),
        op('call_script', sid['pctf_clone'], L(7), L(10)),
        op('store_add', L(13), L(7), c['pool']), op('store_add', L(14), L(10), c['pool']),
    ]
    for kind, idx, _, _, _, _ in STAT_ROWS:
        if kind == 2:
            t_clone.append(op('store_skill_level', L(15), idx, L(13)))
        else:
            t_clone.append(op({0: 'store_attribute_level', 1: 'store_proficiency_level'}[kind], L(15), L(13), idx))
        t_clone.append(op({0: 'troop_set_attribute', 1: 'troop_set_proficiency', 2: 'troop_set_skill'}[kind], L(14), idx, L(15)))
    t_clone += [
        op('store_add', L(16), CLONE_MAP, L(7)), op('store_add', L(17), L(10), 1), op('troop_set_slot', D, L(16), L(17)),
        op('store_add', L(9), L(10), 1),
        op('try_end'),
        op('try_for_range', L(7), 0, POOL), *owned_by(L(7), L(2), L(8)),
        op('store_add', L(16), CLONE_MAP, L(7)), op('troop_get_slot', L(17), D, L(16)), op('val_sub', L(17), 1),
        *node(L(12), L(7)),
        op('try_for_range', L(11), 0, G_MAX_CHILDREN),
        op('store_add', L(18), L(12), N_CHILD), op('val_add', L(18), L(11)), op('troop_get_slot', L(18), D, L(18)),
        op('gt', L(18), 0), op('val_sub', L(18), 1),
        op('store_add', L(19), CLONE_MAP, L(18)), op('troop_get_slot', L(19), D, L(19)), op('val_sub', L(19), 1),
        op('call_script', sid['pctf_g_connect'], L(17), L(19)),
        op('try_end'),
        op('try_end'),
        op('store_add', L(16), G_TREE_BASE, L(0)), op('troop_get_slot', L(17), D, L(16)),
        op('try_begin'), op('gt', L(17), 0), op('val_sub', L(17), 1),
        op('store_add', L(16), CLONE_MAP, L(17)), op('troop_get_slot', L(18), D, L(16)), op('val_sub', L(18), 1),
        op('call_script', sid['pctf_g_set_root'], L(1), L(18)),
        op('try_end'),
        op('assign', L(20), T_OK),
        op('try_end'),
        op('assign', reg(0), L(20)),
    ]
    preset_names, preset_titles = c.get('preset_names', 0), c.get('preset_titles', 0)

    def ps_base(dest, k):
        return [op('store_mul', dest, k, PS_STRIDE), op('val_add', dest, PS_BASE)]

    p_save = [      # (트리, 슬롯) -> reg0. 구조, 이름, 유형, 장비, 능력치를 슬롯에 저장한다.
        param(L(0), 1), param(L(1), 2), op('store_add', L(2), L(0), 1),
        op('assign', L(3), 0),
        op('try_for_range', L(4), 0, POOL), *owned_by(L(4), L(2), L(5)), op('val_add', L(3), 1), op('try_end'),
        op('try_begin'), op('eq', L(3), 0), op('assign', L(30), P_E_EMPTY_TREE),
        op('else_try'), op('gt', L(3), PRESET_NODES), op('assign', L(30), P_E_TOO_MANY),
        op('else_try'),
        *ps_base(L(6), L(1)),
        op('try_for_range', L(4), 0, POOL), op('store_add', L(5), CLONE_MAP, L(4)), op('troop_set_slot', D, L(5), 0), op('try_end'),
        op('assign', L(7), 0),
        op('try_for_range', L(4), 0, POOL), *owned_by(L(4), L(2), L(5)),
        op('val_add', L(7), 1), op('store_add', L(5), CLONE_MAP, L(4)), op('troop_set_slot', D, L(5), L(7)),
        op('try_end'),
        op('assign', L(7), 0),
        op('try_for_range', L(4), 0, POOL), *owned_by(L(4), L(2), L(5)),
        op('store_mul', L(8), L(7), PN_STRIDE), op('val_add', L(8), L(6)), op('val_add', L(8), PS_META),
        *node(L(9), L(4)),
        op('try_for_range', L(10), 0, G_MAX_CHILDREN),
        op('store_add', L(11), L(9), N_CHILD), op('val_add', L(11), L(10)), op('troop_get_slot', L(11), D, L(11)),
        op('try_begin'), op('gt', L(11), 0), op('val_sub', L(11), 1), op('val_add', L(11), CLONE_MAP),
        op('troop_get_slot', L(11), D, L(11)), op('try_end'),
        op('store_add', L(12), L(8), PN_CHILD), op('val_add', L(12), L(10)), op('troop_set_slot', D, L(12), L(11)),
        op('try_end'),
        *profile_base(L(13), L(4)),
        *get_field(L(14), L(13), F_TYPE, L(15)), op('store_add', L(12), L(8), PN_TYPE), op('troop_set_slot', D, L(12), L(14)),
        *get_field(L(14), L(13), F_EQUIP_SET, L(15)), op('store_add', L(12), L(8), PN_EQSET), op('troop_set_slot', D, L(12), L(14)),
        op('try_for_range', L(10), 0, EQUIP_SLOTS),
        op('store_add', L(16), L(10), F_EQUIP), *get_field(L(14), L(13), L(16), L(15)),
        op('store_add', L(12), L(8), PN_EQUIP), op('val_add', L(12), L(10)), op('troop_set_slot', D, L(12), L(14)),
        op('try_end'),
        op('store_add', L(17), L(4), c['pool']),
    ]
    for g, (kind, idx, _, _, _, _) in enumerate(STAT_ROWS):
        if kind == 2:
            p_save.append(op('store_skill_level', L(14), idx, L(17)))
        else:
            p_save.append(op({0: 'store_attribute_level', 1: 'store_proficiency_level'}[kind], L(14), L(17), idx))
        p_save += [op('store_add', L(12), L(8), PN_STATS + g), op('troop_set_slot', D, L(12), L(14))]
    p_save += [
        op('str_store_troop_name', 1, L(17)),
        op('store_mul', L(18), L(1), PRESET_NODES), op('val_add', L(18), L(7)), op('val_add', L(18), preset_names),
        op('troop_set_name', L(18), 1),
        op('val_add', L(7), 1),
        op('try_end'),
        op('troop_set_slot', D, L(6), 1), op('store_add', L(12), L(6), 1), op('troop_set_slot', D, L(12), L(3)),
        op('store_add', L(19), G_TREE_BASE, L(0)), op('troop_get_slot', L(19), D, L(19)),
        op('try_begin'), op('gt', L(19), 0), op('val_sub', L(19), 1), op('val_add', L(19), CLONE_MAP),
        op('troop_get_slot', L(19), D, L(19)), op('try_end'),
        op('store_add', L(12), L(6), 2), op('troop_set_slot', D, L(12), L(19)),
        op('store_add', L(20), tree_names, L(0)), op('str_store_troop_name', 1, L(20)),
        op('store_add', L(20), preset_titles, L(1)), op('troop_set_name', L(20), 1),
        op('assign', L(30), P_OK),
        op('try_end'),
        op('assign', reg(0), L(30)),
    ]
    p_load = [      # (슬롯, 트리) -> reg0. 빈 트리에 프리셋을 새 노드로 만든다.
        param(L(0), 1), param(L(1), 2), op('store_add', L(2), L(1), 1),
        *ps_base(L(6), L(0)), op('troop_get_slot', L(3), D, L(6)),
        op('store_add', L(4), L(6), 1), op('troop_get_slot', L(4), D, L(4)),
        op('assign', L(5), 0), op('assign', L(7), 0),
        op('try_for_range', L(8), 0, POOL), *node(L(9), L(8)), op('troop_get_slot', L(9), D, L(9)),
        op('try_begin'), op('eq', L(9), L(2)), op('val_add', L(5), 1),
        op('else_try'), op('eq', L(9), 0), op('val_add', L(7), 1),
        op('try_end'),
        op('try_end'),
        op('try_begin'), (neq, L(3), 1), op('assign', L(30), P_E_EMPTY_SLOT),
        op('else_try'), op('gt', L(5), 0), op('assign', L(30), P_E_NOT_EMPTY),
        op('else_try'), op('gt', L(4), L(7)), op('assign', L(30), P_E_POOL),
        op('else_try'),
        op('assign', L(10), 0),
        op('try_for_range', L(11), 0, L(4)),
        op('assign', L(12), -1),
        op('try_for_range', L(13), L(10), POOL), op('eq', L(12), -1),
        *node(L(14), L(13)), op('troop_get_slot', L(14), D, L(14)), op('eq', L(14), 0), op('assign', L(12), L(13)),
        op('try_end'),
        op('call_script', sid['pctf_g_add'], L(1), L(12)),
        op('store_add', L(15), CLONE_MAP, L(11)), op('store_add', L(16), L(12), 1), op('troop_set_slot', D, L(15), L(16)),
        op('store_add', L(10), L(12), 1),
        op('store_mul', L(17), L(11), PN_STRIDE), op('val_add', L(17), L(6)), op('val_add', L(17), PS_META),
        *profile_base(L(18), L(12)),
        op('store_add', L(19), L(17), PN_TYPE), op('troop_get_slot', L(19), D, L(19)), *set_field(L(18), F_TYPE, L(19), L(20)),
        op('store_add', L(19), L(17), PN_EQSET), op('troop_get_slot', L(19), D, L(19)), *set_field(L(18), F_EQUIP_SET, L(19), L(20)),
        op('try_for_range', L(21), 0, EQUIP_SLOTS),
        op('store_add', L(19), L(17), PN_EQUIP), op('val_add', L(19), L(21)), op('troop_get_slot', L(19), D, L(19)),
        op('store_add', L(22), L(21), F_EQUIP), *set_field(L(18), L(22), L(19), L(20)),
        op('try_end'),
        op('call_script', sid['pctf_apply_equipment'], L(12)),
        op('store_add', L(23), L(12), c['pool']),
    ]
    for g, (kind, idx, _, _, _, _) in enumerate(STAT_ROWS):
        setter = {0: 'troop_set_attribute', 1: 'troop_set_proficiency', 2: 'troop_set_skill'}[kind]
        p_load += [op('store_add', L(19), L(17), PN_STATS + g), op('troop_get_slot', L(19), D, L(19)), op(setter, L(23), idx, L(19))]
    p_load += [
        op('store_mul', L(24), L(0), PRESET_NODES), op('val_add', L(24), L(11)), op('val_add', L(24), preset_names),
        op('str_store_troop_name', 1, L(24)),
        op('call_script', sid['pctf_set_name'], L(12)),
        op('try_end'),
        op('try_for_range', L(11), 0, L(4)),
        op('store_add', L(15), CLONE_MAP, L(11)), op('troop_get_slot', L(16), D, L(15)), op('val_sub', L(16), 1),
        op('store_mul', L(17), L(11), PN_STRIDE), op('val_add', L(17), L(6)), op('val_add', L(17), PS_META),
        op('try_for_range', L(21), 0, G_MAX_CHILDREN),
        op('store_add', L(19), L(17), PN_CHILD), op('val_add', L(19), L(21)), op('troop_get_slot', L(19), D, L(19)),
        op('gt', L(19), 0), op('val_sub', L(19), 1), op('val_add', L(19), CLONE_MAP), op('troop_get_slot', L(19), D, L(19)),
        op('val_sub', L(19), 1),
        op('call_script', sid['pctf_g_connect'], L(16), L(19)),
        op('try_end'),
        op('try_end'),
        op('store_add', L(19), L(6), 2), op('troop_get_slot', L(19), D, L(19)),
        op('try_begin'), op('gt', L(19), 0), op('val_sub', L(19), 1), op('val_add', L(19), CLONE_MAP),
        op('troop_get_slot', L(19), D, L(19)), op('val_sub', L(19), 1),
        op('call_script', sid['pctf_g_set_root'], L(1), L(19)),
        op('try_end'),
        op('assign', L(30), P_OK),
        op('try_end'),
        op('assign', reg(0), L(30)),
    ]
    p_delete = [param(L(0), 1), *ps_base(L(1), L(0)), op('troop_set_slot', D, L(1), 0)]
    t_count = [     # (+1 또는 -1) -> reg0 0 성공, 1 범위 밖, 2 마지막 트리가 비어 있지 않음. reg1 새 트리 수
        param(L(0), 1), op('troop_get_slot', L(1), D, S_TREES), op('store_add', L(2), L(1), L(0)),
        op('assign', reg(1), L(1)),
        op('try_begin'), (lt, L(2), MIN_TREES), op('assign', reg(0), 1),
        op('else_try'), op('gt', L(2), MAX_TREES), op('assign', reg(0), 1),
        op('else_try'), (lt, L(0), 0),
        op('assign', L(3), 0),
        op('try_for_range', L(4), 0, POOL), *owned_by(L(4), L(1), L(5)), op('val_add', L(3), 1), op('try_end'),
        op('try_begin'), op('gt', L(3), 0), op('assign', reg(0), 2),
        op('else_try'),
        op('troop_set_slot', D, S_TREES, L(2)), op('assign', reg(1), L(2)), op('assign', reg(0), 0),
        op('store_sub', L(6), L(1), 1),
        op('store_mul', L(7), L(6), R_STRIDE), op('val_add', L(7), R_BASE), op('troop_set_slot', D, L(7), 0),
        op('val_add', L(7), 1), op('troop_set_slot', D, L(7), 0),      # 트리별 모집 비용
        op('store_add', L(8), G_TREE_BASE, L(6)), op('troop_set_slot', D, L(8), 0),
        op('store_add', reg(1), L(6), 1), op('str_store_string', 7, q['ws_tree']),     # 트리 이름을 기본값으로
        op('store_add', L(8), c.get('tree_names', 0), L(6)), op('troop_set_name', L(8), 7), op('troop_set_plural_name', L(8), 7),
        op('assign', reg(1), L(2)),
        op('troop_get_slot', L(9), D, WS_FTREE),
        op('try_begin'), op('gt', L(9), L(2)), op('troop_set_slot', D, WS_FTREE, 0), op('try_end'),
        *[x for slot in ('UI_S10_TREE', 'UI_R_TREE', 'UI_P_TREE') for x in (
            op('troop_get_slot', L(9), D, {'UI_S10_TREE': UI_S10_TREE, 'UI_R_TREE': UI_R_TREE, 'UI_P_TREE': UI_P_TREE}[slot]),
            op('try_begin'), op('ge', L(9), L(2)),
            op('troop_set_slot', D, {'UI_S10_TREE': UI_S10_TREE, 'UI_R_TREE': UI_R_TREE, 'UI_P_TREE': UI_P_TREE}[slot], 0),
            op('try_end'))],
        op('troop_get_slot', L(9), D, ACTIVE_TREE),
        op('try_begin'), op('gt', L(9), L(2)), op('troop_set_slot', D, ACTIVE_TREE, 0), op('try_end'),
        op('troop_set_slot', D, UI_T_PAGE, 0),
        op('try_end'),
        op('else_try'),
        op('troop_set_slot', D, S_TREES, L(2)), op('assign', reg(1), L(2)), op('assign', reg(0), 0),
        op('try_end'),
    ]
    reset.append(op('call_script', sid['pctf_g_seed']))
    reset += [op('try_for_range', L(0), UW_BASE, CLS_BASE + POOL), op('troop_set_slot', D, L(0), 0), op('try_end')]
    reset.append(op('troop_set_slot', D, UI_E_DIRTY, 0))
    reset += [op('troop_set_slot', D, R_BASE + k, 0) for k in range(MAX_TREES * R_STRIDE)]
    reset += [op('troop_set_slot', D, ACTIVE_TREE, 0), op('troop_set_slot', D, UI_T_PAGE, 0)]
    x_export, x_import, x_files = build_shared(o, c)
    q_scripts = build_equip_scripts(o, c, ench_auto)
    q_scripts.update(build_link_scripts(o, c))
    return dict(q_scripts, **dict(zip(SCRIPTS, (reset, validate, restore, initialize, sample, report, inject, toggle, loaded,
                              default_name, set_name, apply_equipment, reset_troop, clone, selected,
                              slot_accepts, item_allowed, place_item, default_equipment, eq_fill, eq_open, eq_collect,
                              g_seed, g_reach, g_check, g_add, g_remove, g_connect, g_disconnect, g_set_root,
                              e_snapshot, e_restore, e_open, e_focus, e_ancestors, u_find, u_cost, u_max, u_do,
                              s_open, s_apply, r_cost, r_do, eq_begin, eq_end, eq_cancel, t_clear, t_clone,
                              p_save, p_load, p_delete, t_count, x_export, x_import))), **x_files)


# 공용 파일에 두는 데이터 병종 슬롯 구역 [시작, 끝). 화면·임시 구역은 넣지 않는다.
SHARED_RANGES = ((S_ENABLED, S_TREES + 1), (TREE_BASE, TREE_BASE + TREES * TREE_STRIDE),
                 (PROFILE_BASE, PROFILE_BASE + POOL * PROFILE_STRIDE), (G_TREE_BASE, G_TREE_BASE + MAX_TREES),
                 (G_NODE_BASE, G_NODE_BASE + POOL * G_NODE_STRIDE), (R_BASE, R_BASE + MAX_TREES * R_STRIDE),
                 (SET_COST, SET_COST + 1), (ACTIVE_TREE, ACTIVE_TREE + 1), (PS_BASE, PS_BASE + PRESETS * PS_STRIDE),
                 (UW_BASE, UW_BASE + POOL * UW_STRIDE), (LV_BASE, LV_BASE + POOL),
                 (UXP_BASE, UXP_BASE + POOL), (CLS_BASE, CLS_BASE + POOL))
X_KEY, X_VAL = 20, 21       # 키와 이름 문자열 레지스터(화면 문구가 쓰는 s1~s15와 분리)


def build_shared(o, c):
    """공용 파일 내보내기·불러오기. reg0: 1 성공, 0 실패(파일 없음·버전 불일치·데이터 오류).

    정수 키 i<슬롯>(0은 쓰지 않고 불러올 때 0으로 채운다), 능력치 a<Pool*행수+행>, 이름 n<Pool>(보관 영웅),
    t<트리>(트리 이름), pt<슬롯>(프리셋 제목), pn<슬롯*노드수+노드>(프리셋 노드 이름).
    """
    D, q, sid = c['data'], c['q'], c['sid']
    L = local
    neq = NEG | o['eq']
    rows = len(STAT_ROWS)

    def op(name, *args):
        return (o[name], *args)

    def key(label, value):
        return [op('assign', reg(1), value), op('str_store_string', X_KEY, q[label])]

    names = (('xk_n', c['holders'], POOL), ('xk_t', c.get('tree_names', 0), MAX_TREES),
             ('xk_pt', c.get('preset_titles', 0), PRESETS), ('xk_pn', c.get('preset_names', 0), PRESETS * PRESET_NODES))

    X_FN, X_NEW = 22, 23        # 파일 이름, 새 표시 이름 문자열 레지스터

    def index_open(dest):
        return [op('dict_create', dest), op('dict_load_file_json', dest, q['xk_index'])]

    export = [
        op('store_script_param', L(8), 1),
        op('call_script', sid['pctf_x_fname'], L(8)),
        op('assign', L(9), 0),
        op('try_begin'),
        op('troop_get_slot', L(1), D, S_MAGIC), op('eq', L(1), MAGIC),
        op('troop_get_slot', L(1), D, S_VERSION), op('eq', L(1), VERSION),
        op('call_script', sid['pctf_validate']), op('eq', reg(0), 0),
        op('troop_get_slot', L(1), D, UI_E_DIRTY), op('eq', L(1), 0),     # 적용하지 않은 트리 편집은 내보내지 않는다.
        op('dict_create', L(0)),
        op('dict_set_int', L(0), q['xk_magic'], MAGIC), op('dict_set_int', L(0), q['xk_version'], VERSION),
        op('dict_set_int', L(0), q['xk_pool'], POOL),
    ]
    for lo, hi in SHARED_RANGES:
        export += [op('try_for_range', L(1), lo, hi), op('troop_get_slot', L(2), D, L(1)), (neq, L(2), 0),
                   *key('xk_i', L(1)), op('dict_set_int', L(0), X_KEY, L(2)), op('try_end')]
    export += [op('try_for_range', L(1), 0, POOL), op('store_add', L(3), L(1), c['pool']),
               op('store_mul', L(4), L(1), rows)]
    for g, (kind, idx, *_) in enumerate(STAT_ROWS):
        if kind == 2:
            export.append(op('store_skill_level', L(2), idx, L(3)))
        else:
            export.append(op({0: 'store_attribute_level', 1: 'store_proficiency_level'}[kind], L(2), L(3), idx))
        export += [op('store_add', L(5), L(4), g), *key('xk_a', L(5)), op('dict_set_int', L(0), X_KEY, L(2))]
    export.append(op('try_end'))
    for label, first, count in names:
        export += [op('try_for_range', L(1), 0, count), op('store_add', L(3), L(1), first),
                   op('str_store_troop_name', X_VAL, L(3)), *key(label, L(1)),
                   op('dict_set_str', L(0), X_KEY, X_VAL), op('try_end')]
    export += [op('dict_save_json', L(0), X_FN), op('dict_free', L(0)), op('assign', L(9), 1),
               op('call_script', sid['pctf_x_reg'], L(8), 0),     # 목록에 없으면 기본 이름으로 올린다
               op('try_end'), op('assign', reg(0), L(9))]

    imp = [
        op('store_script_param', L(8), 1),
        op('call_script', sid['pctf_x_fname'], L(8)),
        op('assign', L(9), 0),
        op('dict_create', L(0)),
        op('dict_load_file_json', L(0), X_FN),
        op('try_begin'),
        op('dict_get_int', L(1), L(0), q['xk_magic'], 0), op('eq', L(1), MAGIC),
        op('dict_get_int', L(1), L(0), q['xk_version'], 0), op('eq', L(1), VERSION),
        op('dict_get_int', L(1), L(0), q['xk_pool'], 0), op('eq', L(1), POOL),
    ]
    for lo, hi in SHARED_RANGES:
        imp += [op('try_for_range', L(1), lo, hi), *key('xk_i', L(1)),
                op('dict_get_int', L(2), L(0), X_KEY, 0), op('troop_set_slot', D, L(1), L(2)), op('try_end')]
    imp += [op('try_for_range', L(1), 0, POOL), op('store_add', L(3), L(1), c['pool']),
            op('store_mul', L(4), L(1), rows)]
    for g, (kind, idx, *_) in enumerate(STAT_ROWS):
        setter = {0: 'troop_set_attribute', 1: 'troop_set_proficiency', 2: 'troop_set_skill'}[kind]
        imp += [op('store_add', L(5), L(4), g), *key('xk_a', L(5)),
                op('try_begin'), op('dict_has_key', L(0), X_KEY),
                op('dict_get_int', L(2), L(0), X_KEY, 0), op(setter, L(3), idx, L(2)), op('try_end')]
    imp.append(op('try_end'))
    for label, first, count in names:
        imp += [op('try_for_range', L(1), 0, count), *key(label, L(1)),
                op('dict_has_key', L(0), X_KEY), op('dict_get_str', X_VAL, L(0), X_KEY),
                op('store_add', L(3), L(1), first),
                op('troop_set_name', L(3), X_VAL), op('troop_set_plural_name', L(3), X_VAL), op('try_end')]
    imp += [    # 병종 이름·장비를 프로필대로 다시 쓴다(편집하지 않은 병종은 기본 이름).
        op('try_for_range', L(1), 0, POOL),
        op('store_mul', L(2), L(1), PROFILE_STRIDE), op('val_add', L(2), PROFILE_BASE + F_EDITED),
        op('troop_get_slot', L(2), D, L(2)), op('store_add', L(3), L(1), c['pool']),
        op('try_begin'), op('eq', L(2), 1),
        op('store_add', L(4), L(1), c['holders']), op('str_store_troop_name', 1, L(4)),
        op('else_try'),
        op('call_script', sid['pctf_default_name'], L(1)),
        op('try_end'),
        op('troop_set_name', L(3), 1), op('troop_set_plural_name', L(3), 1),
        op('call_script', sid['pctf_apply_equipment'], L(1)),
        op('call_script', sid['pctf_cls_apply'], L(1)),
        op('call_script', sid['pctf_lv_apply'], L(1)),     # 목표 레벨도 바로(2026-11-27: 전에는 다음 로드 때만 올라감)
        op('try_end'),
        *[op('troop_set_slot', D, k, 0) for k in (UI_TREE, UI_NODE, UI_CLONE, T_FILTER, UI_T_PAGE, UI_E_DIRTY,
                                                  UI_S10_TREE, UI_R_TREE, UI_P_TREE, UI_E_NODE, UI_S_TROOP, UI_U_TROOP,
                                                  *range(WS_POOL, WS_DIALOG + 1))],
        op('call_script', sid['pctf_validate']),
        op('assign', L(9), 1),
        op('try_end'),
        op('dict_free', L(0)),
        op('assign', reg(0), L(9)),
    ]

    # 파일 자리 -> 파일 이름(s22). 자리 0은 예전 단일 파일(pctfshared)을 그대로 쓴다.
    fname = [op('store_script_param', L(0), 1),
             op('try_begin'), op('eq', L(0), 0), op('str_store_string', X_FN, q['xk_file']),
             op('else_try'), op('assign', reg(1), L(0)), op('str_store_string', X_FN, q['xk_filen']), op('try_end')]
    # 자리의 표시 이름(s3). reg0: 1 목록에 있음, 0 없음.
    name = [op('store_script_param', L(0), 1), op('assign', L(9), 0), *index_open(L(1)),
            *key('xk_f', L(0)),
            op('try_begin'), op('dict_has_key', L(1), X_KEY), op('dict_get_str', 3, L(1), X_KEY), op('assign', L(9), 1),
            op('else_try'), op('str_store_string', 3, q['blank']), op('try_end'),
            op('dict_free', L(1)), op('assign', reg(0), L(9))]
    # 목록에 자리를 올린다. 둘째 인자 1이면 s23의 이름으로 바꾸고, 0이면 없을 때만 기본 이름을 붙인다.
    register = [op('store_script_param', L(0), 1), op('store_script_param', L(2), 2), *index_open(L(1)),
                *key('xk_f', L(0)),
                op('try_begin'), op('eq', L(2), 1), op('dict_set_str', L(1), X_KEY, X_NEW),
                op('dict_save_json', L(1), q['xk_index']),
                op('else_try'), (NEG | o['dict_has_key'], L(1), X_KEY),
                op('try_begin'), op('eq', L(0), 0), op('str_store_string', X_VAL, q['x_dname0']),
                op('else_try'), op('store_add', reg(2), L(0), 1), op('str_store_string', X_VAL, q['x_dname']), op('try_end'),
                *key('xk_f', L(0)), op('dict_set_str', L(1), X_KEY, X_VAL), op('dict_save_json', L(1), q['xk_index']),
                op('try_end'),
                op('dict_free', L(1))]
    # 새 이름으로 저장. 이름은 x_name_buf에서 읽는다. 같은 이름이 있으면 그 자리에 덮어쓰고, 없으면 빈 자리.
    # reg0: 자리(0 이상), -1 자리 없음, -2 이름 없음, -3 데이터 오류로 저장 안 함.
    new = [op('str_store_troop_name', X_NEW, c.get('x_name_buf', 0)),
           op('assign', L(5), -2),
           op('try_begin'), (NEG | o['str_is_empty'], X_NEW),
           *index_open(L(1)),
           op('assign', L(2), -1), op('assign', L(3), -1),     # 같은 이름 자리, 첫 빈 자리
           op('try_for_range', L(0), 0, X_FILES), *key('xk_f', L(0)),
           op('try_begin'), op('dict_has_key', L(1), X_KEY),
           op('dict_get_str', X_VAL, L(1), X_KEY),
           op('try_begin'), (NEG | o['ge'], L(2), 0), op('str_equals', X_VAL, X_NEW), op('assign', L(2), L(0)), op('try_end'),
           op('else_try'), (NEG | o['ge'], L(3), 0), op('assign', L(3), L(0)),
           op('try_end'),
           op('try_end'),
           op('dict_free', L(1)),
           op('try_begin'), (NEG | o['ge'], L(2), 0), op('assign', L(2), L(3)), op('try_end'),
           op('assign', L(5), -1),
           op('ge', L(2), 0),
           op('call_script', sid['pctf_x_export'], L(2)), op('assign', L(5), -3),
           op('eq', reg(0), 1),
           op('call_script', sid['pctf_x_reg'], L(2), 1), op('assign', L(5), L(2)),
           op('try_end'),
           op('assign', reg(0), L(5))]
    # 파일과 목록 항목을 지운다. 이 세이브의 동기화 대상이면 동기화를 끈다. reg0: 1 동기화를 껐음.
    delete = [op('store_script_param', L(0), 1), op('call_script', sid['pctf_x_fname'], L(0)),
              op('dict_delete_file_json', X_FN),
              *index_open(L(1)), *key('xk_f', L(0)), op('dict_erase', L(1), X_KEY),
              op('dict_save_json', L(1), q['xk_index']), op('dict_free', L(1)),
              op('assign', L(9), 0),
              op('try_begin'), op('troop_get_slot', L(2), D, X_OFF), op('eq', L(2), 0),
              op('troop_get_slot', L(2), D, X_FILE), op('eq', L(2), L(0)),
              op('troop_set_slot', D, X_OFF, 1), op('assign', L(9), 1), op('try_end'),
              op('assign', reg(0), L(9))]
    # 예전 단일 파일(pctfshared)이 목록에 없으면 올린다(목록 파일이 생기기 전에 만든 파일).
    legacy = [*index_open(L(1)), *key('xk_f', 0),
              op('try_begin'), (NEG | o['dict_has_key'], L(1), X_KEY),
              op('dict_create', L(2)), op('dict_load_file_json', L(2), q['xk_file']),
              op('dict_get_int', L(3), L(2), q['xk_magic'], 0), op('dict_free', L(2)),
              op('eq', L(3), MAGIC),
              op('call_script', sid['pctf_x_reg'], 0, 0),
              op('try_end'),
              op('dict_free', L(1))]
    files = dict(pctf_x_fname=fname, pctf_x_name=name, pctf_x_reg=register, pctf_x_new=new,
                 pctf_x_delete=delete, pctf_x_legacy=legacy)
    return export, imp, files


def ws_focus(o, c, pool1, tree1):
    """공방을 열기 전에 선택 병종(Pool+1)과 트리 필터(트리+1)를 정하고 다른 필터·검색을 비운다."""
    D, q = c['data'], c['q']
    op = lambda name, *a: (o[name], *a)
    return [op('troop_set_slot', D, WS_POOL, pool1), op('troop_set_slot', D, WS_FTREE, tree1),
            op('troop_set_slot', D, WS_TAB, 0), op('troop_set_slot', D, WS_FTYPE, 0),
            op('troop_set_slot', D, WS_FPROF, 0), op('troop_set_slot', D, WS_PAGE, 0), op('troop_set_slot', D, WS_DIALOG, 0),
            op('str_store_string', 6, q['blank']), op('troop_set_name', c.get('search_ws', 0), 6)]


def with_status(o, c, load, event):
    """화면 이벤트의 결과 알림을 보관해 다음 그리기에서 왼쪽 위에 한 번 보여 준다(게임 메시지는 그대로 둔다)."""
    holder, q = c.get('status_holder', 0), c['q']
    # 이벤트마다 먼저 비운다. 다시 그리지 않는 분기의 알림이 나중 화면에 뒤늦게 뜨지 않게 한다.
    out = [(o['str_store_string'], 15, q['blank']), (o['troop_set_name'], holder, 15)]
    for x in event:
        out.append(x)
        if x[0] == o['display_message']:
            out += [(o['str_store_string'], 15, x[1]), (o['troop_set_name'], holder, 15)]
    show = [(o['str_store_troop_name'], 15, holder),
            (o['try_begin'],), (NEG | o['str_is_empty'], 15),
            (o['create_text_overlay'], local(70), q['status_line'], 0),
            (o['position_set_x'], 1, 15), (o['position_set_y'], 1, 708), (o['overlay_set_position'], local(70), 1),
            (o['position_set_x'], 1, 800), (o['position_set_y'], 1, 800), (o['overlay_set_size'], local(70), 1),
            (o['str_store_string'], 15, q['blank']), (o['troop_set_name'], holder, 15),
            (o['try_end'],)]
    k = 1 if load and load[0][0] == o['set_fixed_point_multiplier'] else 0
    return load[:k] + show + load[k:], out


def build_workshop(o, c, prsnt):
    """병종 공방 Presentation의 (load, event) 연산을 만든다."""
    D, q, sid = c['data'], c['q'], c['sid']
    L = local
    neg_empty = NEG | o['str_is_empty']
    lt = NEG | o['ge']
    neq = NEG | o['eq']

    def op(name, *args):
        return (o[name], *args)

    def place(ov, x, y):
        return [op('position_set_x', 1, x), op('position_set_y', 1, y), op('overlay_set_position', ov, 1)]

    def keep(key, ov):
        return op('troop_set_slot', D, UI_OVERLAY + key, ov)

    def button(key, label, x, y):
        return [op('create_game_button_overlay', L(9), q[label]), keep(key, L(9)), *place(L(9), x, y)]

    def wbutton(key, label, x, y):
        return [op('create_game_button_overlay', L(9), q[label]), op('troop_set_slot', D, WS_OV + key, L(9)), *place(L(9), x, y)]

    def wcombo(key, x, y):
        return [op('create_combo_label_overlay', L(9)), op('troop_set_slot', D, WS_OV + key, L(9)), *place(L(9), x, y)]

    def size(ov, s):
        return [op('position_set_x', 2, s), op('position_set_y', 2, s), op('overlay_set_size', ov, 2)]

    def label(key, x, y, s=900):
        """왼쪽 맞춤 글자(숫자 상자·입력칸 이름표). 글자 크기를 조금 줄여 줄을 맞춘다."""
        return [op('create_text_overlay', L(9), q[key], 0), *place(L(9), x, y), *size(L(9), s)]

    plane = c.get('mesh_plane', 0)

    def line(x, y, w, h):
        """구역 구분선(mesh_white_plane 크기 1.0 = 20단위, 고정 소수점 1000 기준으로 w·h 단위)."""
        return [op('create_mesh_overlay', L(9), plane), op('overlay_set_color', L(9), 0x5A4630),
                op('overlay_set_alpha', L(9), 0x90), *place(L(9), x, y),
                op('position_set_x', 2, w * 50), op('position_set_y', 2, h * 50), op('overlay_set_size', L(9), 2)]

    NX_LABEL, NX_BOX, NX_HINT = 520, 690, 780   # 오른쪽 숫자 줄: 이름표, 숫자 상자, 안내

    search_ws = c.get('search_ws', 0)
    tree_names = c.get('tree_names', 0)
    load = [
        op('set_fixed_point_multiplier', 1000),
        *[op('troop_set_slot', D, UI_OVERLAY + k, -1) for k in range(10)],
        *[op('troop_set_slot', D, WS_OV + k, -1) for k in range(WS_KEYS)],
        op('troop_set_slot', D, UI_WS_STATS_OV, -1), op('troop_set_slot', D, UI_WS_PREVIEW_OV, -1),
        op('create_text_overlay', L(9), q['ws_title'], 16), *place(L(9), 500, 700),
        op('troop_get_slot', L(45), D, WS_DIALOG),
        op('try_begin'), op('gt', L(45), 0),     # 확인창: 실행·취소만 보인다.
        op('call_script', sid['pctf_selected']), op('store_add', L(46), reg(0), c['pool']), op('str_store_troop_name', 1, L(46)),
        op('troop_get_slot', L(46), D, UI_CLONE), op('val_sub', L(46), 1), op('val_max', L(46), 0),
        op('val_add', L(46), c['pool']), op('str_store_troop_name', 2, L(46)),
        op('try_begin'), op('eq', L(45), 1), op('create_text_overlay', L(9), q['ws_confirm_paste'], 16),
        op('else_try'), op('create_text_overlay', L(9), q['ws_confirm_reset'], 16), op('try_end'),
        *place(L(9), 500, 430),
        *wbutton(WK_OK, 'ws_ok', 340, 280), *wbutton(WK_CANCEL, 'e_cancel', 660, 280),
        op('else_try'),
        op('troop_get_slot', L(1), D, WS_TAB), op('troop_get_slot', L(2), D, WS_FTREE),
        op('troop_get_slot', L(11), D, WS_FTYPE), op('troop_get_slot', L(12), D, WS_FPROF),
        op('troop_get_slot', L(13), D, WS_POOL), op('troop_get_slot', L(19), D, WS_PAGE),
        op('troop_get_slot', L(29), D, S_TREES),
        op('try_begin'), op('gt', L(2), L(29)), op('assign', L(2), 0), op('troop_set_slot', D, WS_FTREE, 0), op('try_end'),
        op('try_begin'), op('eq', L(13), 0),      # 예전 선택(트리 구간·번호)을 목록 선택으로 옮긴다.
        op('call_script', sid['pctf_selected']), op('store_add', L(13), reg(0), 1), op('try_end'),
        op('str_store_troop_name', 9, search_ws), op('assign', L(14), 0),
        op('try_begin'), (neg_empty, 9), op('assign', L(14), 1), op('try_end'),
        # 탭·필터·검색에 맞는 Pool 번호를 WS_MAP에 모은다.
        op('assign', L(6), 0), op('assign', L(15), -1),
        op('try_for_range', L(7), 0, POOL),
        op('assign', L(16), 1),
        op('store_mul', L(17), L(7), G_NODE_STRIDE), op('val_add', L(17), G_NODE_BASE + N_OWNER), op('troop_get_slot', L(18), D, L(17)),
        op('try_begin'), op('eq', L(1), 1), op('eq', L(18), 0), op('assign', L(16), 0), op('try_end'),
        op('try_begin'), op('eq', L(1), 2), op('gt', L(18), 0), op('assign', L(16), 0), op('try_end'),
        op('try_begin'), op('gt', L(2), 0), (neq, L(18), L(2)), op('assign', L(16), 0), op('try_end'),
        op('store_mul', L(20), L(7), PROFILE_STRIDE), op('val_add', L(20), PROFILE_BASE),
        op('try_begin'), op('gt', L(11), 0), op('store_add', L(21), L(20), F_TYPE), op('troop_get_slot', L(21), D, L(21)),
        op('val_add', L(21), 1), (neq, L(21), L(11)), op('assign', L(16), 0), op('try_end'),
        op('try_begin'), op('gt', L(12), 0),
        op('store_add', L(21), L(20), F_EDITED), op('troop_get_slot', L(21), D, L(21)),
        op('store_add', L(22), L(20), F_EQUIP_SET), op('troop_get_slot', L(22), D, L(22)), op('val_add', L(21), L(22)),
        op('try_begin'), op('eq', L(12), 1), op('eq', L(21), 0), op('assign', L(16), 0),
        op('else_try'), op('eq', L(12), 2), op('gt', L(21), 0), op('assign', L(16), 0), op('try_end'),
        op('try_end'),
        op('try_begin'), op('eq', L(14), 1), op('eq', L(16), 1),
        op('store_add', L(23), L(7), c['pool']), op('str_store_troop_name', 8, L(23)),
        (NEG | o['str_contains'], 8, 9, 1), op('assign', L(16), 0), op('try_end'),
        op('try_begin'), op('eq', L(16), 1),
        op('store_add', L(24), WS_MAP, L(6)), op('troop_set_slot', D, L(24), L(7)),
        op('store_add', L(25), L(7), 1), op('try_begin'), op('eq', L(25), L(13)), op('assign', L(15), L(6)), op('try_end'),
        op('val_add', L(6), 1),
        op('try_end'),
        op('try_end'),
        # 선택이 목록에 없으면 현재 쪽의 첫 병종을 고른다.
        op('try_begin'), op('gt', L(6), 0), (lt, L(15), 0),
        op('store_mul', L(15), L(19), WS_ROWS), op('try_begin'), op('ge', L(15), L(6)), op('assign', L(15), 0), op('try_end'),
        op('store_add', L(24), WS_MAP, L(15)), op('troop_get_slot', L(25), D, L(24)), op('val_add', L(25), 1),
        op('troop_set_slot', D, WS_POOL, L(25)),
        op('try_end'),
        op('try_begin'), op('gt', L(6), 0), op('store_div', L(19), L(15), WS_ROWS), op('troop_set_slot', D, WS_PAGE, L(19)), op('try_end'),
        op('call_script', sid['pctf_selected']), op('assign', L(0), reg(0)),
        op('store_add', L(3), L(0), c['pool']),
        op('store_mul', L(4), L(0), PROFILE_STRIDE), op('val_add', L(4), PROFILE_BASE + F_TYPE),
        op('troop_get_slot', L(5), D, L(4)),
        # 적용 전 입력: 다른 병종을 고르면 버린다.
        op('troop_get_slot', L(40), D, WS_EDIT_POOL), op('store_add', L(41), L(0), 1),
        op('try_begin'), op('gt', L(40), 0), (neq, L(40), L(41)),
        op('troop_set_slot', D, WS_EDIT_POOL, 0), op('troop_set_slot', D, WS_TYPE_BUF, 0), op('troop_set_slot', D, WS_NAME_SET, 0),
        op('display_message', q['ws_discarded']), op('assign', L(40), 0),
        op('try_end'),
        op('assign', L(42), L(5)), op('troop_get_slot', L(43), D, WS_TYPE_BUF),
        op('try_begin'), op('gt', L(43), 0), op('store_sub', L(42), L(43), 1), op('try_end'),
        op('troop_get_slot', L(44), D, WS_NAME_SET),
        # 찾기 구역: 필터 2x2, 이름 검색 줄, 목록 줄
        op('create_combo_label_overlay', L(9)), keep(OV_TREE, L(9)), *place(L(9), 270, 650),
        *[op('overlay_add_item', L(9), q[f'ws_tab{j}']) for j in range(len(WS_TABS))],
        op('overlay_set_val', L(9), L(1)),
        *wcombo(WK_FTREE, 730, 650), op('overlay_add_item', L(9), q['ws_all_trees']),
        op('try_for_range', L(7), 0, L(29)),
        op('store_add', L(25), tree_names, L(7)), op('str_store_troop_name', 1, L(25)), op('overlay_add_item', L(9), 1),
        op('try_end'),
        op('overlay_set_val', L(9), L(2)),
        *wcombo(WK_FTYPE, 270, 603), op('overlay_add_item', L(9), q['ws_all_types']),
        *[op('overlay_add_item', L(9), q[f'type{j}']) for j in range(len(TYPE_NAMES))],
        op('overlay_set_val', L(9), L(11)),
        *wcombo(WK_FPROF, 730, 603),
        *[op('overlay_add_item', L(9), q[f'ws_prof{j}']) for j in range(len(WS_PROFS))],
        op('overlay_set_val', L(9), L(12)),
        *label('ws_search_lbl', 40, 552),
        op('create_simple_text_box_overlay', L(9)), op('troop_set_slot', D, WS_OV + WK_SEARCH, L(9)),
        *place(L(9), 150, 540), op('overlay_set_text', L(9), 9),
        *wbutton(WK_FIND, 'ws_find', 450, 545), *wbutton(WK_CLEAR, 'ws_clear', 610, 545),
        # 걸러진 병종 목록(한 쪽 30개)
        op('try_begin'), op('eq', L(6), 0), *[x for x in [op('create_text_overlay', L(9), q['ws_none'], 16)]], *place(L(9), 500, 478),
        op('else_try'),
        op('create_combo_label_overlay', L(9)), keep(OV_NODE, L(9)), *place(L(9), 500, 485),
        op('store_mul', L(26), L(19), WS_ROWS), op('store_add', L(27), L(26), WS_ROWS), op('val_min', L(27), L(6)),
        op('try_for_range', L(7), L(26), L(27)),
        op('store_add', L(24), WS_MAP, L(7)), op('troop_get_slot', L(25), D, L(24)), op('val_add', L(25), c['pool']),
        op('str_store_troop_name', 1, L(25)), op('overlay_add_item', L(9), 1),
        op('try_end'),
        op('store_sub', L(28), L(15), L(26)), op('overlay_set_val', L(9), L(28)),
        op('assign', reg(1), L(6)), op('store_add', reg(2), L(26), 1), op('assign', reg(3), L(27)),
        op('create_text_overlay', L(9), q['ws_count'], 16), *place(L(9), 860, 552), *size(L(9), 900),
        op('try_begin'), op('gt', L(19), 0), *wbutton(WK_PREV, 'ws_prev', 130, 480), op('try_end'),
        op('try_begin'), op('gt', L(6), L(27)), *wbutton(WK_NEXT, 'ws_next', 870, 480), op('try_end'),
        # 선택 병종 상세
        op('str_store_troop_name', 1, L(3)),
        op('store_character_level', reg(1), L(3)),
        op('store_add', reg(2), L(0), 1),
        op('store_mul', L(17), L(0), G_NODE_STRIDE), op('val_add', L(17), G_NODE_BASE + N_OWNER), op('troop_get_slot', L(18), D, L(17)),
        op('try_begin'), op('gt', L(18), 0), op('store_add', L(25), tree_names, L(18)), op('val_sub', L(25), 1),
        op('str_store_troop_name', 3, L(25)),
        op('else_try'), op('str_store_string', 3, q['ws_unassigned']), op('try_end'),
        op('store_mul', L(20), L(0), PROFILE_STRIDE), op('val_add', L(20), PROFILE_BASE),
        op('store_add', L(21), L(20), F_EDITED), op('troop_get_slot', L(21), D, L(21)),
        op('store_add', L(22), L(20), F_EQUIP_SET), op('troop_get_slot', L(22), D, L(22)), op('val_add', L(21), L(22)),
        op('try_begin'), op('gt', L(21), 0), op('str_store_string', 4, q['ws_edited']),
        op('else_try'), op('str_store_string', 4, q['ws_default']), op('try_end'),
    ]
    for j in range(len(TYPE_NAMES)):
        load += [op('try_begin'), op('eq', L(5), j), op('str_store_string', 2, q[f'type{j}']), op('try_end')]
    load += [
        # 구역 구분선: 찾기 | 선택 병종(왼쪽 이름·유형, 오른쪽 숫자 설정) | 동작
        *line(30, 452, 940, 2), *line(30, 133, 940, 2), *line(494, 150, 2, 215),
        op('create_text_overlay', L(9), q['ws_info'], 16), *place(L(9), 500, 398),
        # 왼쪽: 이름·유형(적용을 눌러야 저장)
        *label('ws_name_lbl', 40, 322),
        op('create_simple_text_box_overlay', L(9)), keep(OV_BOX, L(9)), *place(L(9), 110, 310),
        op('try_begin'), op('eq', L(44), 1), op('str_store_troop_name', 7, c.get('ws_name_buf', 0)),
        op('else_try'), op('str_store_troop_name', 7, L(3)), op('try_end'),
        op('overlay_set_text', L(9), 7),
        *label('ws_type_lbl', 40, 267),
        *button(OV_APPLY, 'ws_apply', 160, 205),
        op('try_begin'), op('gt', L(40), 0),
        op('create_text_overlay', L(9), q['ws_dirty'], 16), *place(L(9), 250, 160), *size(L(9), 800),
        *wbutton(WK_REVERT, 'ws_revert', 330, 205),
        op('try_end'),
        op('create_combo_label_overlay', L(9)), keep(OV_TYPE, L(9)), *place(L(9), 275, 260),
    ]
    for j in range(len(TYPE_NAMES)):
        load.append(op('overlay_add_item', L(9), q[f'type{j}']))
    load += [
        op('overlay_set_val', L(9), L(42)),
        # 오른쪽: 승급 비용·주급·승급 경험치(0은 기본, 입력 즉시 저장)와 레벨.
        # 숫자 상자는 값만 저장하고 다시 그리지 않는다(입력 중 끊기지 않게).
        op('store_mul', L(47), L(0), UW_STRIDE), op('val_add', L(47), UW_BASE),
        op('troop_get_slot', L(48), D, L(47)), op('troop_set_slot', D, L(47), 0),
        op('call_script', sid['pctf_u_cost'], L(0)), op('assign', L(49), reg(0)), op('troop_set_slot', D, L(47), L(48)),
        *label('ws_ucost', NX_LABEL, 322),
        op('create_number_box_overlay', L(9), 0, UW_MAX_COST), op('troop_set_slot', D, WS_OV + WK_UCOST, L(9)),
        *place(L(9), NX_BOX, 315), op('overlay_set_val', L(9), L(48)),
        op('assign', reg(1), L(49)), *label('ws_ucost_hint', NX_HINT, 322, 850),
        op('val_add', L(47), 1), op('troop_get_slot', L(48), D, L(47)),
        *label('ws_wage', NX_LABEL, 277),
        op('create_number_box_overlay', L(9), 0, UW_MAX_WAGE), op('troop_set_slot', D, WS_OV + WK_WAGE, L(9)),
        *place(L(9), NX_BOX, 270), op('overlay_set_val', L(9), L(48)),
        *label('ws_wage_hint', NX_HINT, 277, 850),
        op('store_add', L(47), L(0), UXP_BASE), op('troop_get_slot', L(48), D, L(47)),
        *label('ws_uxp', NX_LABEL, 232),
        op('create_number_box_overlay', L(9), 0, UXP_MAX), op('troop_set_slot', D, WS_OV + WK_UXP, L(9)),
        *place(L(9), NX_BOX, 225), op('overlay_set_val', L(9), L(48)),
        *label('ws_uxp_hint', NX_HINT, 232, 850),
        # 레벨: 숫자 상자는 입력만 보관, 올리기 버튼으로 적용(낮추기는 엔진이 못 함)
        op('store_character_level', L(48), L(3)), op('assign', L(49), L(48)),
        op('troop_get_slot', L(47), D, WS_LV_POOL),
        op('try_begin'), op('eq', L(47), L(41)), op('troop_get_slot', L(49), D, WS_LV_BUF), op('try_end'),
        op('assign', reg(1), L(48)), *label('ws_level', NX_LABEL, 187),
        op('create_number_box_overlay', L(9), 1, LV_MAX + 1), op('troop_set_slot', D, WS_OV + WK_LV, L(9)),
        *place(L(9), NX_BOX, 180), op('overlay_set_val', L(9), L(49)),
        *wbutton(WK_LV_UP, 'ws_lv_up', 870, 170),
        # 아래: 병종 동작(편집 화면 3개 | 복제·초기화 3개)
        *button(OV_EQUIP, 'ws_equip', 95, 88),
        op('create_game_button_overlay', L(9), q['ws_stats']), op('troop_set_slot', D, UI_WS_STATS_OV, L(9)),
        *place(L(9), 255, 88),
        op('create_game_button_overlay', L(9), q['ws_preview']), op('troop_set_slot', D, UI_WS_PREVIEW_OV, L(9)),
        *place(L(9), 415, 88),
        *button(OV_SRC, 'ws_src', 585, 88),
        *button(OV_PASTE, 'ws_paste', 745, 88),
        *button(OV_RESET, 'ws_reset', 905, 88),
        op('try_end'),      # 목록이 비면 상세와 병종 동작 버튼을 만들지 않는다.
        *button(OV_CLOSE, 'ws_close', 500, 35),
        op('try_end'),      # 확인창이 아닐 때
        op('presentation_set_duration', 999999),
    ]

    # 캠프 메뉴에서 여는 기존 화면(mod_options, faction_troop_trees, custom_banner)과 같이
    # presentation_set_duration 0 없이 start_presentation만 호출한다.
    refresh = [op('start_presentation', tagged('prsnt', prsnt))]
    event = [
        op('store_trigger_param_1', L(0)), op('store_trigger_param_2', L(1)),
        op('call_script', sid['pctf_selected']), op('assign', L(2), reg(0)),
        op('store_mul', L(3), L(2), PROFILE_STRIDE), op('val_add', L(3), PROFILE_BASE + F_TYPE),
        op('troop_get_slot', L(4), D, UI_CLONE),
        op('store_add', L(5), L(2), 1),
        op('store_add', L(6), L(2), c['pool']),
    ]
    event += [op('troop_get_slot', L(10 + k), D, UI_OVERLAY + k) for k in range(10)]
    event.append(op('troop_get_slot', L(25), D, UI_WS_STATS_OV))
    event.append(op('troop_get_slot', L(26), D, UI_WS_PREVIEW_OV))
    event += [op('troop_get_slot', L(30 + k), D, WS_OV + k) for k in range(WK_UCOST)]
    event += [op('troop_get_slot', L(50), D, WS_OV + WK_UCOST), op('troop_get_slot', L(51), D, WS_OV + WK_WAGE),
              op('troop_get_slot', L(52), D, WS_OV + WK_LV), op('troop_get_slot', L(53), D, WS_OV + WK_LV_UP),
              op('troop_get_slot', L(54), D, WS_OV + WK_UXP)]
    event.append(op('troop_get_slot', L(41), D, WS_DIALOG))
    clear_edit = [op('troop_set_slot', D, WS_EDIT_POOL, 0), op('troop_set_slot', D, WS_TYPE_BUF, 0),
                  op('troop_set_slot', D, WS_NAME_SET, 0)]

    def to_page_first(delta):
        return [op('troop_get_slot', L(7), D, WS_PAGE), op('val_add', L(7), delta), op('val_max', L(7), 0),
                op('troop_set_slot', D, WS_PAGE, L(7)), op('val_mul', L(7), WS_ROWS), op('val_add', L(7), WS_MAP),
                op('troop_get_slot', L(7), D, L(7)), op('val_add', L(7), 1), op('troop_set_slot', D, WS_POOL, L(7)), *refresh]

    def set_filter(slot):
        return [op('troop_set_slot', D, slot, L(1)), op('troop_set_slot', D, WS_PAGE, 0), *refresh]

    event += [
        op('try_begin'), op('gt', L(41), 0),      # 확인창에서는 실행·취소만 받는다.
        op('try_begin'), op('eq', L(0), L(30 + WK_OK)),
        op('troop_set_slot', D, WS_DIALOG, 0),
        op('try_begin'), op('eq', L(41), 1),
        op('store_sub', L(7), L(4), 1), op('call_script', sid['pctf_clone'], L(7), L(2)),
        op('str_store_troop_name', 1, L(6)), op('display_message', q['ws_cloned']),
        op('else_try'),
        op('call_script', sid['pctf_reset_troop'], L(2)), op('display_message', q['ws_was_reset']),
        op('try_end'),
        *clear_edit, *refresh,
        op('else_try'), op('eq', L(0), L(30 + WK_CANCEL)), op('troop_set_slot', D, WS_DIALOG, 0), *refresh,
        op('try_end'),
        op('else_try'), op('eq', L(0), L(10 + OV_TREE)), *set_filter(WS_TAB),
        op('else_try'), op('eq', L(0), L(30 + WK_FTREE)), *set_filter(WS_FTREE),
        op('else_try'), op('eq', L(0), L(30 + WK_FTYPE)), *set_filter(WS_FTYPE),
        op('else_try'), op('eq', L(0), L(30 + WK_FPROF)), *set_filter(WS_FPROF),
        op('else_try'), op('eq', L(0), L(30 + WK_SEARCH)),
        op('str_store_string', 6, 0), op('troop_set_name', c.get('search_ws', 0), 6),
        op('else_try'), op('eq', L(0), L(30 + WK_FIND)), op('troop_set_slot', D, WS_PAGE, 0), *refresh,
        op('else_try'), op('eq', L(0), L(30 + WK_CLEAR)),
        op('str_store_string', 6, q['blank']), op('troop_set_name', c.get('search_ws', 0), 6),
        op('troop_set_slot', D, WS_PAGE, 0), *refresh,
        op('else_try'), op('eq', L(0), L(30 + WK_PREV)), *to_page_first(-1),
        op('else_try'), op('eq', L(0), L(30 + WK_NEXT)), *to_page_first(1),
        op('else_try'), op('eq', L(0), L(10 + OV_NODE)),
        op('troop_get_slot', L(7), D, WS_PAGE), op('val_mul', L(7), WS_ROWS), op('val_add', L(7), L(1)),
        op('val_add', L(7), WS_MAP), op('troop_get_slot', L(7), D, L(7)), op('val_add', L(7), 1),
        op('troop_set_slot', D, WS_POOL, L(7)), *refresh,
        op('else_try'), op('eq', L(0), L(10 + OV_TYPE)),       # 유형은 적용을 눌러야 저장한다.
        op('store_add', L(7), L(1), 1), op('troop_set_slot', D, WS_TYPE_BUF, L(7)), op('troop_set_slot', D, WS_EDIT_POOL, L(5)),
        *refresh,
        op('else_try'), op('eq', L(0), L(10 + OV_BOX)),        # 입력 중인 이름은 보관 영웅에 둬 다시 그려도 남긴다.
        op('str_store_string', 7, 0), op('troop_set_name', c.get('ws_name_buf', 0), 7),
        op('troop_set_slot', D, WS_NAME_SET, 1), op('troop_set_slot', D, WS_EDIT_POOL, L(5)),
        op('else_try'), op('eq', L(0), L(10 + OV_APPLY)),
        op('troop_get_slot', L(8), D, WS_NAME_SET), op('troop_get_slot', L(9), D, WS_TYPE_BUF),
        op('str_store_troop_name', 7, c.get('ws_name_buf', 0)),
        op('try_begin'), op('eq', L(8), 0), op('eq', L(9), 0), op('display_message', q['ws_nothing']),
        op('else_try'), op('eq', L(8), 1), op('str_is_empty', 7), op('display_message', q['ws_empty']),
        op('else_try'),
        op('try_begin'), op('eq', L(8), 1), op('str_store_string', 1, 7), op('call_script', sid['pctf_set_name'], L(2)), op('try_end'),
        op('try_begin'), op('gt', L(9), 0), op('val_sub', L(9), 1), op('troop_set_slot', D, L(3), L(9)),
        op('store_add', L(7), L(2), CLS_BASE), op('troop_set_slot', D, L(7), 0),     # 유형을 정하면 병과도 유형을 따른다
        op('call_script', sid['pctf_cls_apply'], L(2)), op('try_end'),
        *clear_edit, op('display_message', q['ws_applied']), *refresh,
        op('try_end'),
        op('else_try'), op('eq', L(0), L(30 + WK_REVERT)), *clear_edit, *refresh,
        op('else_try'), op('eq', L(0), L(50)),
        op('store_mul', L(7), L(2), UW_STRIDE), op('val_add', L(7), UW_BASE + UW_COST), op('troop_set_slot', D, L(7), L(1)),
        op('else_try'), op('eq', L(0), L(51)),
        op('store_mul', L(7), L(2), UW_STRIDE), op('val_add', L(7), UW_BASE + UW_WAGE), op('troop_set_slot', D, L(7), L(1)),
        op('else_try'), op('eq', L(0), L(54)),      # 승급 경험치(바로 저장, 다시 그리지 않음)
        op('store_add', L(7), L(2), UXP_BASE), op('troop_set_slot', D, L(7), L(1)),
        op('else_try'), op('eq', L(0), L(52)),      # 레벨 입력은 보관만(다시 그리지 않음)
        op('troop_set_slot', D, WS_LV_BUF, L(1)), op('troop_set_slot', D, WS_LV_POOL, L(5)),
        op('else_try'), op('eq', L(0), L(53)),
        op('store_character_level', L(8), L(6)), op('assign', L(9), L(8)),
        op('troop_get_slot', L(7), D, WS_LV_POOL),
        op('try_begin'), op('eq', L(7), L(5)), op('troop_get_slot', L(9), D, WS_LV_BUF), op('try_end'),
        op('troop_set_slot', D, WS_LV_POOL, 0),
        op('try_begin'), op('gt', L(8), L(9)), op('assign', reg(1), L(8)), op('display_message', q['ws_lv_low']),
        op('else_try'),
        op('store_add', L(7), L(2), LV_BASE), op('troop_set_slot', D, L(7), L(9)),
        op('call_script', sid['pctf_lv_apply'], L(2)),
        op('store_character_level', reg(1), L(6)), op('str_store_troop_name', 1, L(6)), op('display_message', q['ws_lv_done']),
        op('try_end'),
        *refresh,
        op('else_try'), op('eq', L(0), L(10 + OV_SRC)),
        op('troop_set_slot', D, UI_CLONE, L(5)),
        op('str_store_troop_name', 1, L(6)), op('display_message', q['ws_src_set']),
        op('else_try'), op('eq', L(0), L(10 + OV_PASTE)),
        op('try_begin'), op('eq', L(4), 0), op('display_message', q['ws_no_src']),
        op('else_try'), op('eq', L(4), L(5)), op('display_message', q['ws_same']),
        op('else_try'), op('troop_set_slot', D, WS_DIALOG, 1), *refresh,
        op('try_end'),
        op('else_try'), op('eq', L(0), L(10 + OV_RESET)), op('troop_set_slot', D, WS_DIALOG, 2), *refresh,
        op('else_try'), op('eq', L(0), L(10 + OV_EQUIP)),
        op('call_script', sid['pctf_eq_begin'], L(2)),
        op('troop_set_slot', D, X_PAGE, 0),
        op('start_presentation', tagged('prsnt', c.get('equip_prsnt', prsnt + 12))),
        op('else_try'), op('eq', L(0), L(26)),
        op('start_presentation', tagged('prsnt', c.get('preview_prsnt', prsnt + 11))),
        op('else_try'), op('eq', L(0), L(25)),
        op('call_script', sid['pctf_s_open'], L(2)), op('troop_set_slot', D, UI_S_TAB, 0),
        op('start_presentation', tagged('prsnt', c.get('stats_prsnt', prsnt + 5))),
        op('else_try'), op('eq', L(0), L(10 + OV_CLOSE)),
        op('start_presentation', tagged('prsnt', c.get('main_prsnt', prsnt + 1))),
        op('try_end'),
    ]
    return load, event


def build_core_screens(o, c, main_id, trees_id, workshop_id, camp_menu, editor_id=3, upgrade_id=4,
                       recruit_id=6, check_id=7, help_id=8, preset_id=9, settings_id=10):
    """S01 메인과 S10 트리 관리(확인창 포함)의 (load, event) 연산을 만든다. 미구현 기능의 버튼은 만들지 않는다."""
    D, q, sid = c['data'], c['q'], c['sid']
    L = local
    neq = NEG | o['eq']

    def op(name, *args):
        return (o[name], *args)

    def place(ov, x, y):
        return [op('position_set_x', 1, x), op('position_set_y', 1, y), op('overlay_set_position', ov, 1)]

    def text(label, x, y):
        return [op('create_text_overlay', L(9), q[label], 16), *place(L(9), x, y)]

    def button(key, label, x, y):
        return [op('create_game_button_overlay', L(9), q[label]),
                op('troop_set_slot', D, UI_SCREEN_OV + key, L(9)), *place(L(9), x, y)]

    def owned(p, owner):
        """p번 Pool 병종이 owner(트리 번호 + 1) 소속이 아니면 실패한다. L(24)를 쓴다."""
        return [op('store_mul', L(24), p, G_NODE_STRIDE), op('val_add', L(24), G_NODE_BASE + N_OWNER),
                op('troop_get_slot', L(24), D, L(24)), op('eq', L(24), owner)]

    def count_nodes(dest, owner):
        return [op('assign', dest, 0), op('try_for_range', L(20), 0, POOL), *owned(L(20), owner),
                op('val_add', dest, 1), op('try_end')]

    def count_edited(dest, start, stop, owner=None):
        """dest에 start~stop-1 Pool 병종 중 이름·유형·장비를 편집한 수를 넣는다. L(20)~L(24)를 쓴다."""
        return [
            op('assign', dest, 0),
            op('try_for_range', L(20), start, stop),
            *(owned(L(20), owner) if owner is not None else []),
            op('store_mul', L(21), L(20), PROFILE_STRIDE), op('val_add', L(21), PROFILE_BASE),
            op('troop_get_slot', L(22), D, L(21)),
            op('store_add', L(23), L(21), F_TYPE), op('troop_get_slot', L(23), D, L(23)), op('val_add', L(22), L(23)),
            op('store_add', L(23), L(21), F_EQUIP_SET), op('troop_get_slot', L(23), D, L(23)), op('val_add', L(22), L(23)),
            op('gt', L(22), 0),
            op('val_add', dest, 1),
            op('try_end'),
        ]

    open_main = op('start_presentation', tagged('prsnt', main_id))
    open_trees = op('start_presentation', tagged('prsnt', trees_id))
    main_load = [
        op('set_fixed_point_multiplier', 1000),
        *text('s01_title', 500, 680),
        op('troop_get_slot', reg(2), D, S_TREES), op('assign', reg(1), reg(2)),
        op('troop_get_slot', reg(4), D, S_POOL),
        *count_edited(reg(3), 0, POOL),
        *text('s01_summary', 500, 540),
        op('troop_get_slot', L(2), D, ACTIVE_TREE),
        op('try_begin'), op('gt', L(2), 0), op('val_sub', L(2), 1), op('val_add', L(2), c.get('tree_names', 0)),
        op('str_store_troop_name', 5, L(2)), *text('s01_active', 500, 605), op('try_end'),
        op('troop_get_slot', L(0), D, S_STATE), op('troop_get_slot', reg(5), D, S_ERRORS),
        op('try_begin'), op('eq', L(0), STATE_VALID), *text('s01_valid', 500, 470),
        op('else_try'), *text('s01_invalid', 500, 470), op('try_end'),
        *button(S01_TREES, 's01_trees', 300, 420), *button(S01_WORKSHOP, 's01_workshop', 700, 420),
        *button(S01_UPGRADE, 's01_upgrade', 300, 350), *button(S01_RECRUIT, 's01_recruit', 700, 350),
        *button(S01_CHECK, 's01_check', 300, 280), *button(S01_VALIDATE, 's01_validate', 700, 280),
        *button(S01_PRESET, 's01_preset', 300, 210), *button(S01_SETTINGS, 's01_settings', 700, 210),
        *button(S01_CAMP, 's01_camp', 300, 140), *button(S01_HELP, 's01_help', 700, 140),
        op('presentation_set_duration', 999999),
    ]
    ready = [op('troop_get_slot', L(1), D, S_STATE), op('eq', L(1), STATE_VALID)]
    main_event = [
        op('store_trigger_param_1', L(0)),
        *[op('troop_get_slot', L(10 + k), D, UI_SCREEN_OV + k) for k in range(10)],
        op('try_begin'), op('eq', L(0), L(10 + S01_TREES)),
        op('try_begin'), *ready, op('troop_set_slot', D, UI_DIALOG, 0), op('troop_set_slot', D, T_FILTER, 0),
        op('str_store_string', 6, q['blank']), op('troop_set_name', c.get('search_trees', 0), 6),
        op('troop_get_slot', L(3), D, ACTIVE_TREE), op('try_begin'), op('gt', L(3), 0), op('val_sub', L(3), 1), op('troop_set_slot', D, UI_S10_TREE, L(3)), op('val_div', L(3), TREE_ROWS), op('troop_set_slot', D, UI_T_PAGE, L(3)), op('try_end'), open_trees,
        op('else_try'), op('display_message', q['not_ready']), op('try_end'),
        op('else_try'), op('eq', L(0), L(10 + S01_WORKSHOP)),
        op('try_begin'), *ready, op('troop_set_slot', D, WS_DIALOG, 0), op('start_presentation', tagged('prsnt', workshop_id)),
        op('else_try'), op('display_message', q['not_ready']), op('try_end'),
        op('else_try'), op('eq', L(0), L(10 + S01_UPGRADE)),
        op('try_begin'), *ready, op('troop_set_slot', D, UI_U_PAGE, 0), op('start_presentation', tagged('prsnt', upgrade_id)),
        op('else_try'), op('display_message', q['not_ready']), op('try_end'),
        op('else_try'), op('eq', L(0), L(10 + S01_RECRUIT)),
        op('try_begin'), *ready, op('troop_set_slot', D, UI_R_MODE, 0), op('troop_get_slot', L(3), D, ACTIVE_TREE), op('try_begin'), op('gt', L(3), 0), op('val_sub', L(3), 1), op('troop_set_slot', D, UI_R_TREE, L(3)), op('val_div', L(3), TREE_ROWS), op('troop_set_slot', D, UI_T_PAGE, L(3)), op('try_end'),  op('start_presentation', tagged('prsnt', recruit_id)),
        op('else_try'), op('display_message', q['not_ready']), op('try_end'),
        op('else_try'), op('eq', L(0), L(10 + S01_HELP)), op('start_presentation', tagged('prsnt', help_id)),
        op('else_try'), op('eq', L(0), L(10 + S01_PRESET)),
        op('try_begin'), *ready, op('troop_set_slot', D, UI_P_MODE, 0), op('troop_get_slot', L(3), D, ACTIVE_TREE), op('try_begin'), op('gt', L(3), 0), op('val_sub', L(3), 1), op('troop_set_slot', D, UI_P_TREE, L(3)), op('val_div', L(3), TREE_ROWS), op('troop_set_slot', D, UI_T_PAGE, L(3)), op('try_end'),  op('start_presentation', tagged('prsnt', preset_id)),
        op('else_try'), op('display_message', q['not_ready']), op('try_end'),
        op('else_try'), op('eq', L(0), L(10 + S01_SETTINGS)),
        op('troop_set_slot', D, UI_SET_MODE, 0), op('call_script', sid['pctf_x_legacy']),
        op('start_presentation', tagged('prsnt', settings_id)),
        op('else_try'), op('eq', L(0), L(10 + S01_CHECK)),
        op('call_script', sid['pctf_validate']), op('start_presentation', tagged('prsnt', check_id)),
        op('else_try'), op('eq', L(0), L(10 + S01_VALIDATE)),
        op('call_script', sid['pctf_validate']), op('display_message', q['s01_checked']), open_main,
        op('else_try'), op('eq', L(0), L(10 + S01_CAMP)), op('call_script', sid['pctf_up_names']),
        op('try_begin'), op('troop_get_slot', L(1), D, X_OFF), op('eq', L(1), 0),
        op('troop_get_slot', L(1), D, X_FILE), op('call_script', sid['pctf_x_export'], L(1)), op('try_end'),
        op('presentation_set_duration', 0), op('jump_to_menu', camp_menu),
        op('try_end'),
    ]

    tree_names = c.get('tree_names', 0)

    def tree_name(reg_no, tree):
        return [op('store_add', L(29), tree_names, tree), op('str_store_troop_name', reg_no, L(29))]


    def tree_page_vars(page, count):
        return [op('troop_get_slot', page, D, UI_T_PAGE), op('troop_get_slot', count, D, S_TREES)]

    def tree_page_button(make_button, page, count, tmp, make_prev=(), make_text=()):
        """트리가 8개를 넘으면 쪽 표시와 이전·다음 트리 쪽 버튼을 만든다(끝 쪽에서는 해당 버튼 없음)."""
        return [op('try_begin'), op('gt', count, TREE_ROWS),
                op('store_add', reg(1), page, 1), op('store_add', reg(2), count, TREE_ROWS - 1), op('val_div', reg(2), TREE_ROWS),
                *make_text,
                op('try_begin'), op('gt', reg(2), reg(1)), *make_button, op('try_end'),
                op('try_begin'), op('gt', page, 0), *make_prev, op('try_end'),
                op('try_end')]

    def tree_page_next(tmp1, tmp2):
        return [op('troop_get_slot', tmp1, D, UI_T_PAGE), op('troop_get_slot', tmp2, D, S_TREES),
                op('val_add', tmp2, TREE_ROWS - 1), op('val_div', tmp2, TREE_ROWS), op('val_add', tmp1, 1),
                op('try_begin'), op('ge', tmp1, tmp2), op('assign', tmp1, 0), op('try_end'),
                op('troop_set_slot', D, UI_T_PAGE, tmp1)]

    def tree_page_prev(tmp1):
        return [op('troop_get_slot', tmp1, D, UI_T_PAGE), op('val_sub', tmp1, 1), op('val_max', tmp1, 0),
                op('troop_set_slot', D, UI_T_PAGE, tmp1)]

    search_trees = c.get('search_trees', 0)

    def filter_trees():
        """트리 관리의 보기·검색에 맞는 트리 번호를 T_MAP에, 개수를 T_SHOWN에 둔다."""
        return [
            op('troop_get_slot', L(37), D, T_FILTER), op('str_store_troop_name', 9, search_trees), op('assign', L(38), 0),
            op('try_begin'), (NEG | o['str_is_empty'], 9), op('assign', L(38), 1), op('try_end'),
            op('troop_get_slot', L(34), D, S_TREES), op('assign', L(39), 0),
            op('try_for_range', L(35), 0, L(34)),
            op('assign', L(36), 1),
            op('try_begin'), op('gt', L(37), 0),
            op('call_script', sid['pctf_g_check'], L(35)), op('store_add', L(41), reg(0), reg(1)), op('val_add', L(41), reg(2)),
            op('try_begin'), op('eq', L(37), 1), op('gt', L(41), 0), op('assign', L(36), 0),
            op('else_try'), op('eq', L(37), 2), op('eq', L(41), 0), op('assign', L(36), 0), op('try_end'),
            op('try_end'),
            op('try_begin'), op('eq', L(38), 1), op('eq', L(36), 1),
            op('store_add', L(41), tree_names, L(35)), op('str_store_troop_name', 8, L(41)),
            (NEG | o['str_contains'], 8, 9, 1), op('assign', L(36), 0), op('try_end'),
            op('try_begin'), op('eq', L(36), 1),
            op('store_add', L(41), T_MAP, L(39)), op('troop_set_slot', D, L(41), L(35)), op('val_add', L(39), 1),
            op('try_end'),
            op('try_end'),
            op('troop_set_slot', D, T_SHOWN, L(39)),
            # 선택한 트리가 걸러진 목록에 없으면 첫 줄로 옮긴다(오른쪽 동작이 보이지 않는 트리를 가리키지 않게).
            op('troop_get_slot', L(42), D, UI_S10_TREE), op('assign', L(43), 0),
            op('try_for_range', L(35), 0, L(39)), op('store_add', L(41), T_MAP, L(35)), op('troop_get_slot', L(41), D, L(41)),
            op('try_begin'), op('eq', L(41), L(42)), op('assign', L(43), 1), op('try_end'), op('try_end'),
            op('try_begin'), op('eq', L(43), 0), op('gt', L(39), 0),
            op('troop_get_slot', L(42), D, T_MAP), op('troop_set_slot', D, UI_S10_TREE, L(42)),
            op('assign', L(1), L(42)), op('store_add', L(6), L(42), 1), op('try_end'),
            op('troop_get_slot', L(33), D, UI_T_PAGE), op('store_mul', L(41), L(33), TREE_ROWS),
            op('try_begin'), op('ge', L(41), L(39)), op('troop_set_slot', D, UI_T_PAGE, 0), op('try_end'),
        ]

    def tree_rows(skip_selected):
        """복제 대상 고르기(skip_selected)는 모든 트리를, 일반 목록은 보기·검색에 맞는 트리만 보인다."""
        out = [*tree_page_vars(L(33), L(34))]
        if not skip_selected:
            out = [*filter_trees(), op('troop_get_slot', L(33), D, UI_T_PAGE), op('troop_get_slot', L(34), D, T_SHOWN)]
        for j in range(TREE_ROWS):
            y = 610 - j * 66
            ti = L(35)
            body = [*tree_name(5, ti), op('create_game_button_overlay', L(9), q['name5']),
                    op('troop_set_slot', D, UI_SCREEN_OV + j, L(9)), *place(L(9), 240, y)]
            row = [op('store_mul', ti, L(33), TREE_ROWS), op('val_add', ti, j), op('try_begin'), op('gt', L(34), ti)]
            if not skip_selected:
                row += [op('val_add', ti, T_MAP), op('troop_get_slot', ti, D, ti)]
            if skip_selected:
                row += [op('try_begin'), (neq, L(1), ti), *body, op('try_end')]
            else:
                row += body + [op('try_begin'), op('eq', L(1), ti), *text('s10_mark', 70, y), op('try_end'),
                               op('troop_get_slot', L(28), D, ACTIVE_TREE), op('store_add', L(36), ti, 1),
                               op('try_begin'), op('eq', L(28), L(36)), *text('s10_active_mark', 370, y), op('try_end')]
            out += row + [op('try_end')]
        out += tree_page_button([*button(S10_PAGE, 't_next', 330, 80)], L(33), L(34), L(36),
                                [*button(S10_PREV, 't_prev', 150, 80)], [*text('t_pages', 240, 35)])
        if not skip_selected:
            out += [op('try_begin'), op('eq', L(34), 0), *text('t_none', 240, 540), op('try_end')]
        return out

    def tree_controls():
        """트리 관리 일반 화면의 보기 버튼, 검색창, 찾기·지우기 버튼."""
        out = [op('troop_get_slot', L(37), D, T_FILTER)]
        for j in range(len(T_FILTERS)):
            out += [op('try_begin'), op('eq', L(37), j), op('create_game_button_overlay', L(9), q[f't_filter{j}']),
                    op('troop_set_slot', D, T_OV + TK_FILTER, L(9)), *place(L(9), 240, 665), op('try_end')]
        out += [op('create_simple_text_box_overlay', L(9)), op('troop_set_slot', D, T_OV + TK_SEARCH, L(9)),
                *place(L(9), 360, 655), op('str_store_troop_name', 9, search_trees), op('overlay_set_text', L(9), 9),
                *text('search_hint', 460, 628)]
        for key, label, x in ((TK_FIND, 'ws_find', 660), (TK_CLEAR, 'ws_clear', 840)):
            out += [op('create_game_button_overlay', L(9), q[label]), op('troop_set_slot', D, T_OV + key, L(9)),
                    *place(L(9), x, 665)]
        return out

    trees_load = [
        op('set_fixed_point_multiplier', 1000),
        *[op('troop_set_slot', D, UI_SCREEN_OV + k, -1) for k in range(TREES + 13)],
        *[op('troop_set_slot', D, T_OV + k, -1) for k in range(T_KEYS)],
        op('troop_get_slot', L(0), D, UI_DIALOG), op('troop_get_slot', L(1), D, UI_S10_TREE),
        op('store_add', reg(1), L(1), 1), op('store_add', L(6), L(1), 1),
        *tree_name(5, L(1)),
        op('try_begin'), op('eq', L(0), D_RESET),     # 확인창: 배경 버튼을 만들지 않아 눌릴 수 없다.
        *count_nodes(reg(2), L(6)),
        *text('s10_confirm_title', 500, 580), *text('s10_confirm', 500, 420),
        *button(S10_OK, 's10_ok', 320, 220), *button(S10_CANCEL, 's10_cancel', 680, 220),
        op('else_try'), op('eq', L(0), D_RENAME),
        *text('s10_rename_prompt', 500, 560),
        op('create_simple_text_box_overlay', L(9)), op('troop_set_slot', D, UI_SCREEN_OV + S10_BOX, L(9)),
        *place(L(9), 330, 420), op('overlay_set_text', L(9), 5),
        *button(S10_OK, 's10_rename_ok', 760, 420), *button(S10_CANCEL, 's10_cancel', 760, 320),
        op('else_try'), op('eq', L(0), D_CLEAR),
        *count_nodes(reg(2), L(6)),
        *text('s10_clear_confirm', 500, 420),
        *button(S10_OK, 's10_clear_ok', 320, 220), *button(S10_CANCEL, 's10_cancel', 680, 220),
        op('else_try'), op('eq', L(0), D_CLONE),
        *text('s10_clone_prompt', 680, 450),
        *tree_rows(True),
        *button(S10_CANCEL, 's10_cancel', 680, 300),
        op('else_try'),
        *text('s10_title', 500, 710),
        *tree_rows(False),
        *tree_controls(),
    ]
    trees_load += [
        op('troop_get_slot', L(44), D, T_SHOWN),
        op('try_begin'), op('gt', L(44), 0),     # 보이는 트리가 없으면 상세와 동작 버튼을 만들지 않는다.
        op('store_add', reg(1), L(1), 1),       # 목록 검사(g_check)가 레지스터를 바꾸므로 다시 둔다.
        op('store_add', L(2), G_TREE_BASE, L(1)), op('troop_get_slot', L(3), D, L(2)),
        op('try_begin'), op('gt', L(3), 0),
        op('store_sub', L(4), L(3), 1), op('val_add', L(4), c['pool']), op('str_store_troop_name', 1, L(4)),
        op('else_try'), op('str_store_string', 1, q['none']),
        op('try_end'),
        *count_nodes(reg(2), L(6)),
        *count_edited(reg(3), 0, POOL, L(6)),
        *tree_name(5, L(1)),
        *text('s10_detail', 700, 545),
        *button(S10_EDIT, 's10_edit', 700, 470), *button(S10_OPEN, 's10_open', 700, 410),
        *button(S10_RENAME, 's10_rename', 700, 350), *button(S10_ACTIVE, 's10_active', 700, 290),
        *button(S10_RESET, 's10_reset', 700, 230), *button(S10_CLEAR, 's10_clear', 700, 170),
        *button(S10_CLONE, 's10_clone', 700, 110), op('try_end'), *button(S10_BACK, 's10_back', 700, 50),
        op('try_end'),
        op('presentation_set_duration', 999999),
    ]
    keys = TREES + 13
    trees_event = [
        op('store_trigger_param_1', L(0)),
        op('troop_get_slot', L(1), D, UI_DIALOG), op('troop_get_slot', L(2), D, UI_S10_TREE),
        *[op('troop_get_slot', L(10 + k), D, UI_SCREEN_OV + k) for k in range(keys)],
        op('try_begin'), op('eq', L(1), D_RENAME),
        op('try_begin'), op('eq', L(0), L(10 + S10_BOX)), op('str_store_string', 7, 0),
        op('else_try'), op('eq', L(0), L(10 + S10_OK)),
        op('try_begin'), (NEG | o['str_is_empty'], 7),
        op('store_add', L(3), tree_names, L(2)), op('troop_set_name', L(3), 7), op('troop_set_plural_name', L(3), 7),
        op('troop_set_slot', D, UI_DIALOG, 0), op('display_message', q['s10_renamed']), open_trees,
        op('else_try'), op('display_message', q['ws_empty']),
        op('try_end'),
        op('else_try'), op('eq', L(0), L(10 + S10_CANCEL)), op('troop_set_slot', D, UI_DIALOG, 0), open_trees,
        op('try_end'),
        op('else_try'), op('eq', L(1), D_CLEAR),
        op('try_begin'), op('eq', L(0), L(10 + S10_OK)),
        op('call_script', sid['pctf_t_clear'], L(2)),
        op('troop_set_slot', D, UI_DIALOG, 0), op('display_message', q['s10_cleared']), open_trees,
        op('else_try'), op('eq', L(0), L(10 + S10_CANCEL)), op('troop_set_slot', D, UI_DIALOG, 0), open_trees,
        op('try_end'),
        op('else_try'), op('eq', L(1), D_CLONE),
        op('assign', L(6), -1),
        op('troop_get_slot', L(40), D, UI_T_PAGE), op('val_mul', L(40), TREE_ROWS),
        *[x for j in range(TREE_ROWS) for x in (op('try_begin'), op('eq', L(0), L(10 + j)), op('store_add', L(6), L(40), j), op('try_end'))],
        op('try_begin'), op('eq', L(0), L(10 + S10_PAGE)), *tree_page_next(L(41), L(42)), open_trees, op('try_end'),
        op('try_begin'), op('eq', L(0), L(10 + S10_PREV)), *tree_page_prev(L(41)), open_trees, op('try_end'),
        op('try_begin'), op('ge', L(6), 0),
        op('call_script', sid['pctf_t_clone'], L(2), L(6)), op('assign', L(7), reg(0)),
        op('try_begin'), op('eq', L(7), T_OK), op('troop_set_slot', D, UI_DIALOG, 0),
        op('troop_set_slot', D, UI_S10_TREE, L(6)), op('display_message', q['s10_cloned']), open_trees,
        op('else_try'), op('eq', L(7), T_E_NOT_EMPTY), op('display_message', q['t_err1']),
        op('else_try'), op('eq', L(7), T_E_POOL), op('display_message', q['t_err2']),
        op('else_try'), op('display_message', q['t_err3']),
        op('try_end'),
        op('else_try'), op('eq', L(0), L(10 + S10_CANCEL)), op('troop_set_slot', D, UI_DIALOG, 0), open_trees,
        op('try_end'),
        op('else_try'), op('eq', L(1), D_RESET),     # 저장된 다른 화면의 겹침 ID와 섞이지 않게 확인창 버튼만 본다.
        op('try_begin'), op('eq', L(0), L(10 + S10_OK)),
        op('store_add', L(3), L(2), 1),
        op('try_for_range', L(5), 0, POOL), *owned(L(5), L(3)),
        op('call_script', sid['pctf_reset_troop'], L(5)),
        op('try_end'),
        op('troop_set_slot', D, UI_DIALOG, 0),
        op('store_add', reg(1), L(2), 1), op('display_message', q['s10_done']), open_trees,
        op('else_try'), op('eq', L(0), L(10 + S10_CANCEL)),
        op('troop_set_slot', D, UI_DIALOG, 0), open_trees,
        op('try_end'),
        op('else_try'),
        op('assign', L(6), -1),
    ]
    trees_event += [op('troop_get_slot', L(40), D, UI_T_PAGE), op('val_mul', L(40), TREE_ROWS)]
    for j in range(TREE_ROWS):
        trees_event += [op('try_begin'), op('eq', L(0), L(10 + j)), op('store_add', L(6), L(40), j),
                        op('val_add', L(6), T_MAP), op('troop_get_slot', L(6), D, L(6)), op('try_end')]
    trees_event += [op('troop_get_slot', L(50 + k), D, T_OV + k) for k in range(T_KEYS)]
    shown_next = [op('troop_get_slot', L(41), D, UI_T_PAGE), op('troop_get_slot', L(42), D, T_SHOWN),
                  op('val_add', L(42), TREE_ROWS - 1), op('val_div', L(42), TREE_ROWS), op('val_add', L(41), 1),
                  op('try_begin'), op('ge', L(41), L(42)), op('assign', L(41), 0), op('try_end'),
                  op('troop_set_slot', D, UI_T_PAGE, L(41))]
    trees_event += [
        op('try_begin'), op('ge', L(6), 0), op('troop_set_slot', D, UI_S10_TREE, L(6)), open_trees,
        op('else_try'), op('eq', L(0), L(10 + S10_PAGE)), *shown_next, open_trees,
        op('else_try'), op('eq', L(0), L(10 + S10_PREV)), *tree_page_prev(L(41)), open_trees,
        op('else_try'), op('eq', L(0), L(50 + TK_FILTER)), op('troop_get_slot', L(3), D, T_FILTER), op('val_add', L(3), 1),
        op('store_mod', L(3), L(3), len(T_FILTERS)), op('troop_set_slot', D, T_FILTER, L(3)), op('troop_set_slot', D, UI_T_PAGE, 0), open_trees,
        op('else_try'), op('eq', L(0), L(50 + TK_SEARCH)), op('str_store_string', 6, 0), op('troop_set_name', search_trees, 6),
        op('else_try'), op('eq', L(0), L(50 + TK_FIND)), op('troop_set_slot', D, UI_T_PAGE, 0), open_trees,
        op('else_try'), op('eq', L(0), L(50 + TK_CLEAR)), op('str_store_string', 6, q['blank']), op('troop_set_name', search_trees, 6),
        op('troop_set_slot', D, UI_T_PAGE, 0), open_trees,
        op('else_try'), op('eq', L(0), L(10 + S10_OPEN)),
        op('troop_set_slot', D, UI_TREE, L(2)), op('troop_set_slot', D, UI_NODE, 0),
        op('store_add', L(3), G_TREE_BASE, L(2)), op('troop_get_slot', L(3), D, L(3)), op('store_add', L(4), L(2), 1),
        *ws_focus(o, c, L(3), L(4)),
        op('start_presentation', tagged('prsnt', workshop_id)),
        op('else_try'), op('eq', L(0), L(10 + S10_EDIT)),
        op('call_script', sid['pctf_e_open'], L(2)), op('start_presentation', tagged('prsnt', editor_id)),
        op('else_try'), op('eq', L(0), L(10 + S10_RESET)),
        op('troop_set_slot', D, UI_DIALOG, D_RESET), open_trees,
        op('else_try'), op('eq', L(0), L(10 + S10_RENAME)),
        op('store_add', L(3), tree_names, L(2)), op('str_store_troop_name', 7, L(3)),
        op('troop_set_slot', D, UI_DIALOG, D_RENAME), open_trees,
        op('else_try'), op('eq', L(0), L(10 + S10_CLEAR)), op('troop_set_slot', D, UI_DIALOG, D_CLEAR), open_trees,
        op('else_try'), op('eq', L(0), L(10 + S10_CLONE)), op('troop_set_slot', D, UI_DIALOG, D_CLONE), open_trees,
        op('else_try'), op('eq', L(0), L(10 + S10_ACTIVE)), op('store_add', L(3), L(2), 1),
        op('troop_set_slot', D, ACTIVE_TREE, L(3)), op('display_message', q['s10_activated']), open_trees,
        op('else_try'), op('eq', L(0), L(10 + S10_BACK)), open_main,
        op('try_end'),
        op('try_end'),
    ]
    return main_load, main_event, trees_load, trees_event


def build_editor(o, c, editor_id, trees_id, workshop_id):
    """S11 트리 편집기의 (load, event) 연산을 만든다. 왼쪽 목록, 가운데 부모·선택·대상, 오른쪽 상세와 동작."""
    D, q, sid = c['data'], c['q'], c['sid']
    L = local
    neq = NEG | o['eq']
    lt = NEG | o['ge']

    def op(name, *args):
        return (o[name], *args)

    def place(ov, x, y):
        return [op('position_set_x', 1, x), op('position_set_y', 1, y), op('overlay_set_position', ov, 1)]

    def text(label, x, y):
        return [op('create_text_overlay', L(16), q[label], 16), *place(L(16), x, y)]

    def action(key, label, x, y):
        """게임 기본 버튼. overlay_set_size는 비율이 아니라 화면 단위라 쓰지 않고 기본 크기를 유지한다."""
        return [op('create_game_button_overlay', L(16), q[label]),
                op('troop_set_slot', D, E_OV + key, L(16)), *place(L(16), x, y)]

    def target(key_value, p_value, x, y):
        """병종 이름 버튼을 만들고 겹침 ID와 Pool 번호를 key 위치에 저장한다."""
        return [
            op('store_add', L(18), p_value, c['pool']), op('str_store_troop_name', 1, L(18)),
            op('create_game_button_overlay', L(16), q['e_name']),
            op('store_add', L(19), E_OV, key_value), op('troop_set_slot', D, L(19), L(16)),
            op('store_add', L(19), E_VAL, key_value), op('troop_set_slot', D, L(19), p_value),
            *place(L(16), x, y),
        ]

    def node(dest, p):
        return [op('store_mul', dest, p, G_NODE_STRIDE), op('val_add', dest, G_NODE_BASE)]

    load = [
        op('set_fixed_point_multiplier', 1000),
        op('try_for_range', L(6), 0, E_KEYS),
        op('store_add', L(7), E_OV, L(6)), op('troop_set_slot', D, L(7), -1),
        op('try_end'),
        op('troop_get_slot', L(0), D, UI_S10_TREE), op('troop_get_slot', L(1), D, UI_E_NODE),
        op('troop_get_slot', L(2), D, UI_E_MODE), op('troop_get_slot', L(3), D, UI_E_PAGE),
        op('troop_get_slot', L(4), D, UI_E_DIRTY), op('store_add', L(5), L(0), 1),
        op('store_sub', L(21), L(1), 1),
        op('assign', reg(1), L(5)),
        op('store_add', L(40), c.get('tree_names', 0), L(0)), op('str_store_troop_name', 5, L(40)),
        op('try_begin'), op('eq', L(4), 1), *text('e_title_dirty', 500, 710),
        op('else_try'), *text('e_title', 500, 710), op('try_end'),
        op('call_script', sid['pctf_g_check'], L(0)),
        op('store_add', L(30), G_TREE_BASE, L(0)), op('troop_get_slot', L(31), D, L(30)),
        op('try_begin'), op('gt', L(31), 0),
        op('store_sub', L(32), L(31), 1), op('val_add', L(32), c['pool']), op('str_store_troop_name', 1, L(32)),
        *text('e_root_ok', 645, 100),
        op('else_try'), *text('e_root_none', 645, 100), op('try_end'),
        op('str_store_troop_name', 9, c.get('search_holder', 0)), op('assign', L(44), 0),
        op('try_begin'), (NEG | o['str_is_empty'], 9), op('assign', L(44), 1), op('try_end'),
        op('try_begin'), op('eq', L(2), E_NORMAL),
        op('create_simple_text_box_overlay', L(16)), op('troop_set_slot', D, E_OV + K_SEARCH, L(16)),
        *place(L(16), 205, 660), op('overlay_set_text', L(16), 9), *text('search_hint', 330, 618),
        *action(K_SEARCH_GO, 'e_search_go', 690, 672), *action(K_SEARCH_CLEAR, 'ws_clear', 870, 672),
        op('try_end'),
        op('try_begin'), (lt, L(2), E_REMOVE),      # 목록 화면
        op('troop_get_slot', L(43), D, UI_E_FILTER),
        op('try_begin'), op('eq', L(2), E_NORMAL), op('try_begin'), op('eq', L(43), 0), *action(K_FILTER, 'e_filter0', 110, 672), op('try_end'), op('try_begin'), op('eq', L(43), 1), *action(K_FILTER, 'e_filter1', 110, 672), op('try_end'), op('try_begin'), op('eq', L(43), 2), *action(K_FILTER, 'e_filter2', 110, 672), op('try_end'), op('try_begin'), op('eq', L(43), 3), *action(K_FILTER, 'e_filter3', 110, 672), op('try_end'), 
        op('else_try'), op('eq', L(2), E_ADD), *text('e_list_add', 110, 665),
        op('else_try'), op('eq', L(2), E_CONNECT), *text('e_list_connect', 110, 665),
        op('else_try'), *text('e_list_disconnect', 110, 665), op('try_end'),
        op('try_begin'), op('eq', L(2), E_CONNECT), op('call_script', sid['pctf_e_ancestors'], L(21)), op('try_end'),
        op('assign', L(6), 0), op('store_mul', L(7), L(3), E_ROWS),
        op('try_for_range', L(8), 0, POOL),
        *node(L(9), L(8)),
        op('troop_get_slot', L(10), D, L(9)),
        op('assign', L(11), 0),
        op('try_begin'), op('eq', L(2), E_NORMAL), op('eq', L(10), L(5)), op('assign', L(11), 1),
        op('assign', L(37), 0),
        op('try_for_range', L(38), 0, G_MAX_CHILDREN),
        op('store_add', L(39), L(9), N_CHILD), op('val_add', L(39), L(38)), op('troop_get_slot', L(39), D, L(39)),
        op('gt', L(39), 0), op('val_add', L(37), 1),
        op('try_end'),
        op('try_begin'), op('eq', L(43), 1), op('gt', L(31), 0),      # 미연결: Root에서 닿지 않음(g_check의 방문 표시)
        op('store_add', L(39), G_WORK, L(8)), op('troop_get_slot', L(39), D, L(39)),
        op('eq', L(39), 1), op('assign', L(11), 0),
        op('else_try'), op('eq', L(43), 2), op('gt', L(37), 0), op('assign', L(11), 0),
        op('else_try'), op('eq', L(43), 3), (lt, L(37), 2), op('assign', L(11), 0),
        op('try_end'),
        op('try_begin'), op('eq', L(44), 1), op('store_add', L(39), L(8), c['pool']), op('str_store_troop_name', 8, L(39)),
        (NEG | o['str_contains'], 8, 9, 1), op('assign', L(11), 0), op('try_end'),
        op('else_try'), op('eq', L(2), E_ADD), op('eq', L(10), 0), op('assign', L(11), 1),
        op('else_try'), op('eq', L(2), E_CONNECT), op('eq', L(10), L(5)),
        op('store_add', L(13), G_WORK, L(8)), op('troop_get_slot', L(13), D, L(13)), op('eq', L(13), 0),
        op('store_add', L(13), L(8), 1), (neq, L(13), L(31)),
        op('assign', L(42), 0),
        op('store_mul', L(14), L(21), G_NODE_STRIDE), op('val_add', L(14), G_NODE_BASE + N_CHILD),
        op('try_for_range', L(15), 0, G_MAX_CHILDREN),
        op('store_add', L(20), L(14), L(15)), op('troop_get_slot', L(20), D, L(20)),
        op('eq', L(20), L(13)), op('assign', L(42), 1),
        op('try_end'),
        op('eq', L(42), 0), op('assign', L(11), 1),
        op('else_try'), op('eq', L(2), E_DISCONNECT),
        op('store_add', L(13), L(8), 1), op('store_mul', L(14), L(21), G_NODE_STRIDE),
        op('val_add', L(14), G_NODE_BASE + N_CHILD),
        op('try_for_range', L(15), 0, G_MAX_CHILDREN),
        op('store_add', L(20), L(14), L(15)), op('troop_get_slot', L(20), D, L(20)),
        op('eq', L(20), L(13)), op('assign', L(11), 1),
        op('try_end'),
        op('try_end'),
        op('eq', L(11), 1),
        op('store_sub', L(12), L(6), L(7)), op('val_add', L(6), 1),
        op('ge', L(12), 0), op('gt', E_ROWS, L(12)),
        op('store_mul', L(17), L(12), 66), op('store_sub', L(17), 610, L(17)),
        *target(L(12), L(8), 110, L(17)),
        op('try_begin'), op('eq', L(8), L(21)), op('eq', L(2), E_NORMAL), *text('e_mark', 12, L(17)), op('try_end'),
        op('try_end'),
        op('try_begin'), op('eq', L(6), 0), (neq, L(2), E_NORMAL), *text('e_no_candidates', 620, 520), op('try_end'),
        op('store_add', reg(2), L(6), E_ROWS - 1), op('val_div', reg(2), E_ROWS), op('val_max', reg(2), 1),
        op('store_add', reg(1), L(3), 1),
        *text('e_page', 185, 100),
        op('try_begin'), op('gt', L(3), 0), *action(K_PREV, 'e_prev', 95, 45), op('try_end'),
        op('store_add', L(33), L(3), 1), op('val_mul', L(33), E_ROWS),
        op('try_begin'), op('gt', L(6), L(33)), *action(K_NEXT, 'e_next', 275, 45), op('try_end'),
        op('try_end'),
    ]

    center = [
        op('try_begin'), (neq, L(2), E_NORMAL),
        op('else_try'), op('eq', L(1), 0), *text('e_nosel', 500, 420),
        op('else_try'),
        *text('e_parents', 500, 635),
        op('assign', L(37), 0),     # 표시할 부모 수를 먼저 세어 가운데 정렬한다.
        op('try_for_range', L(23), 0, POOL),
        *node(L(24), L(23)),
        op('try_for_range', L(25), 0, G_MAX_CHILDREN),
        op('store_add', L(26), L(24), N_CHILD), op('val_add', L(26), L(25)),
        op('troop_get_slot', L(27), D, L(26)), op('eq', L(27), L(1)),
        op('val_add', L(37), 1),
        op('try_end'),
        op('try_end'),
        op('try_begin'), op('gt', L(37), E_PARENTS), op('assign', L(37), E_PARENTS), op('try_end'),
        op('assign', L(22), 0),
        op('try_for_range', L(23), 0, POOL),
        *node(L(24), L(23)),
        op('try_for_range', L(25), 0, G_MAX_CHILDREN),
        op('store_add', L(26), L(24), N_CHILD), op('val_add', L(26), L(25)),
        op('troop_get_slot', L(27), D, L(26)), op('eq', L(27), L(1)),
        op('try_begin'), op('gt', E_PARENTS, L(22)),
        op('store_mul', L(28), L(22), 2), op('val_add', L(28), 1), op('val_sub', L(28), L(37)),
        op('val_mul', L(28), 88), op('val_add', L(28), 500),
        op('store_add', L(29), K_PARENT, L(22)),
        *target(L(29), L(23), L(28), 570),
        op('try_end'),
        op('val_add', L(22), 1),
        op('try_end'),
        op('try_end'),
        op('try_begin'), op('eq', L(22), 0), *text('e_no_parent', 500, 580),
        op('else_try'), op('gt', L(22), E_PARENTS), op('store_sub', reg(1), L(22), E_PARENTS),
        *text('e_more_parents', 500, 535), op('try_end'),
        *text('e_down', 500, 505),
        *text('e_selected', 500, 470),
        op('store_add', L(18), L(21), c['pool']), op('str_store_troop_name', 1, L(18)),
        *text('e_name', 500, 430),
        *text('e_down', 500, 385),
        *text('e_targets', 500, 340),
        *node(L(24), L(21)),
        op('assign', L(37), 0),     # 대상 수를 먼저 세어 2열로 가운데 정렬한다.
        op('try_for_range', L(25), 0, G_MAX_CHILDREN),
        op('store_add', L(26), L(24), N_CHILD), op('val_add', L(26), L(25)),
        op('troop_get_slot', L(27), D, L(26)), op('gt', L(27), 0),
        op('val_add', L(37), 1),
        op('try_end'),
        op('assign', L(29), 0),
        op('try_for_range', L(25), 0, G_MAX_CHILDREN),
        op('store_add', L(26), L(24), N_CHILD), op('val_add', L(26), L(25)),
        op('troop_get_slot', L(27), D, L(26)), op('gt', L(27), 0), op('val_sub', L(27), 1),
        op('store_mod', L(38), L(29), 2), op('store_div', L(39), L(29), 2),
        op('try_begin'), op('eq', L(39), 0), op('assign', L(40), L(37)), op('val_max', L(40), 0),
        op('try_begin'), op('gt', L(40), 2), op('assign', L(40), 2), op('try_end'),
        op('else_try'), op('store_sub', L(40), L(37), 2),
        op('try_end'),
        op('try_begin'), op('eq', L(40), 1), op('assign', L(28), 500),
        op('else_try'), op('store_mul', L(28), L(38), 180), op('val_add', L(28), 410),
        op('try_end'),
        op('store_mul', L(41), L(39), 66), op('store_sub', L(41), 295, L(41)),
        op('store_add', L(34), K_CHILD, L(29)),
        *target(L(34), L(27), L(28), L(41)),
        op('val_add', L(29), 1),
        op('try_end'),
        op('try_begin'), op('eq', L(29), 0), *text('e_no_target', 500, 300), op('try_end'),
        # 오른쪽 상세
        op('assign', reg(3), L(29)), op('assign', reg(2), L(22)),
        op('store_add', L(18), L(21), c['pool']), op('str_store_troop_name', 1, L(18)),
        op('store_character_level', reg(1), L(18)),
        op('store_mul', L(35), L(21), PROFILE_STRIDE), op('val_add', L(35), PROFILE_BASE + F_TYPE),
        op('troop_get_slot', L(36), D, L(35)),
    ]
    for j in range(len(TYPE_NAMES)):
        center += [op('try_begin'), op('eq', L(36), j), op('str_store_string', 2, q[f'type{j}']), op('try_end')]
    center += [*text('e_detail', 890, 545), op('try_end')]
    load += center
    labels = (('e_add', K_ADD), ('e_link', K_LINK), ('e_unlink', K_UNLINK), ('e_remove', K_REMOVE), ('e_root', K_ROOT),
              ('e_troop', K_TROOP), ('e_check', K_CHECK), ('e_apply', K_APPLY), ('e_back', K_BACK))
    load += [op('try_begin'), op('eq', L(2), E_NORMAL)]
    spots = [(890, 470 - j * 66) for j in range(6)] + [(470, 45), (645, 45), (820, 45)]
    for (label, key), (x, y) in zip(labels, spots):
        load += action(key, label, x, y)
    load += [
        op('else_try'), op('eq', L(2), E_ADD), *text('e_prompt_add', 620, 420), *action(K_CANCEL, 'e_cancel', 620, 330),
        op('else_try'), op('eq', L(2), E_CONNECT),
        op('store_add', L(18), L(21), c['pool']), op('str_store_troop_name', 1, L(18)),
        *text('e_prompt_connect', 620, 420), *action(K_CANCEL, 'e_cancel', 620, 330),
        op('else_try'), op('eq', L(2), E_DISCONNECT),
        op('store_add', L(18), L(21), c['pool']), op('str_store_troop_name', 1, L(18)),
        *text('e_prompt_disconnect', 620, 420), *action(K_CANCEL, 'e_cancel', 620, 330),
        op('else_try'), op('eq', L(2), E_REMOVE),
        op('store_add', L(18), L(21), c['pool']), op('str_store_troop_name', 1, L(18)),
        *text('e_confirm_remove', 500, 400),
        *action(K_OK, 'e_confirm_remove_ok', 340, 240), *action(K_CANCEL, 'e_cancel', 660, 240),
        op('else_try'), op('eq', L(2), E_ROOT),
        op('store_add', L(18), L(21), c['pool']), op('str_store_troop_name', 1, L(18)),
        *text('e_confirm_root', 500, 400),
        *action(K_OK, 'e_confirm_root_ok', 340, 240), *action(K_CANCEL, 'e_cancel', 660, 240),
        op('else_try'),
        *text('e_confirm_leave', 500, 420),
        *action(K_OK, 'e_leave_save', 250, 280), *action(K_DISCARD, 'e_leave_discard', 500, 280),
        *action(K_CANCEL, 'e_leave_stay', 750, 280),
        op('try_end'),
        op('presentation_set_duration', 999999),
    ]

    refresh = op('start_presentation', tagged('prsnt', editor_id))

    def set_mode(m):
        return [op('troop_set_slot', D, UI_E_MODE, m), op('troop_set_slot', D, UI_E_PAGE, 0)]

    back_to_list = [op('troop_set_slot', D, UI_E_MODE, E_NORMAL), op('call_script', sid['pctf_e_focus'])]

    # 선택 노드의 대상 수를 L(13)에 넣는다.
    count_children = [
        op('store_sub', L(11), L(2), 1), *node(L(12), L(11)), op('assign', L(13), 0),
        op('try_for_range', L(14), 0, G_MAX_CHILDREN),
        op('store_add', L(15), L(12), N_CHILD), op('val_add', L(15), L(14)),
        op('troop_get_slot', L(15), D, L(15)), op('gt', L(15), 0), op('val_add', L(13), 1),
        op('try_end'),
    ]

    def report(code):
        out = []
        for j in range(1, 10):
            out += [op('try_begin'), op('eq', code, j), op('display_message', q[f'e_err{j}']), op('try_end')]
        return out

    go = [      # 저장된 이동 목적지로 간다.
        op('troop_get_slot', L(7), D, UI_E_LEAVE),
        op('troop_set_slot', D, UI_E_MODE, E_NORMAL),
        op('try_begin'), op('eq', L(7), 1),
        op('store_sub', L(8), L(2), 1),
        op('try_begin'), op('ge', L(8), WIRED), op('troop_set_slot', D, UI_TREE, TREES),
        op('store_sub', L(9), L(8), WIRED), op('troop_set_slot', D, UI_NODE, L(9)),
        op('else_try'), op('store_div', L(9), L(8), NODES), op('troop_set_slot', D, UI_TREE, L(9)),
        op('store_mod', L(9), L(8), NODES), op('troop_set_slot', D, UI_NODE, L(9)),
        op('try_end'),
        op('store_add', L(9), L(4), 1), *ws_focus(o, c, L(2), L(9)),
        op('start_presentation', tagged('prsnt', workshop_id)),
        op('else_try'), op('start_presentation', tagged('prsnt', trees_id)),
        op('try_end'),
    ]

    def leave(dest):
        return [
            op('troop_set_slot', D, UI_E_LEAVE, dest),
            op('try_begin'), op('eq', L(3), 1), op('troop_set_slot', D, UI_E_MODE, E_LEAVE), refresh,
            op('else_try'), *go,
            op('try_end'),
        ]

    def need_sel(body):
        return [op('try_begin'), op('gt', L(2), 0), *body,
                op('else_try'), op('display_message', q['e_need_sel']), op('try_end')]

    event = [
        op('store_trigger_param_1', L(0)),
        op('troop_get_slot', L(1), D, UI_E_MODE), op('troop_get_slot', L(2), D, UI_E_NODE),
        op('troop_get_slot', L(3), D, UI_E_DIRTY), op('troop_get_slot', L(4), D, UI_S10_TREE),
        op('assign', L(5), -1),     # 누른 병종 버튼의 Pool 번호
        op('try_for_range', L(6), 0, K_CHILD + E_CHILDREN),
        op('store_add', L(7), E_OV, L(6)), op('troop_get_slot', L(8), D, L(7)),
        op('eq', L(8), L(0)),
        op('store_add', L(7), E_VAL, L(6)), op('troop_get_slot', L(5), D, L(7)),
        op('try_end'),
    ]
    ov = lambda key: [op('troop_get_slot', L(10), D, E_OV + key), op('eq', L(0), L(10))]
    event += [
        op('try_begin'), op('eq', L(1), E_NORMAL),
        op('try_begin'), op('ge', L(5), 0), op('store_add', L(6), L(5), 1),
        op('troop_set_slot', D, UI_E_NODE, L(6)), refresh,
        op('else_try'), *ov(K_FILTER), op('troop_get_slot', L(6), D, UI_E_FILTER), op('val_add', L(6), 1),
        op('store_mod', L(6), L(6), len(E_FILTERS)), op('troop_set_slot', D, UI_E_FILTER, L(6)),
        op('troop_set_slot', D, UI_E_PAGE, 0), refresh,
        op('else_try'), *ov(K_SEARCH), op('str_store_string', 7, 0), op('troop_set_name', c.get('search_holder', 0), 7),
        op('else_try'), *ov(K_SEARCH_GO), op('troop_set_slot', D, UI_E_PAGE, 0), refresh,
        op('else_try'), *ov(K_SEARCH_CLEAR), op('str_store_string', 7, q['blank']),
        op('troop_set_name', c.get('search_holder', 0), 7), op('troop_set_slot', D, UI_E_PAGE, 0), refresh,
        op('else_try'), *ov(K_ADD), *set_mode(E_ADD), refresh,
        op('else_try'), *ov(K_LINK), *need_sel([*count_children,
                                                 op('try_begin'), op('ge', L(13), G_MAX_CHILDREN),
                                                 op('display_message', q['e_err5']),
                                                 op('else_try'), *set_mode(E_CONNECT), refresh, op('try_end')]),
        op('else_try'), *ov(K_UNLINK), *need_sel([*count_children,
                                                   op('try_begin'), op('eq', L(13), 0),
                                                   op('display_message', q['e_no_children']),
                                                   op('else_try'), *set_mode(E_DISCONNECT), refresh, op('try_end')]),
        op('else_try'), *ov(K_REMOVE), *need_sel([op('troop_set_slot', D, UI_E_MODE, E_REMOVE), refresh]),
        op('else_try'), *ov(K_ROOT), *need_sel([
            op('store_sub', L(11), L(2), 1), *node(L(12), L(11)),
            op('store_add', L(13), L(12), N_PARENTS), op('troop_get_slot', L(13), D, L(13)),
            op('store_add', L(14), G_TREE_BASE, L(4)), op('troop_get_slot', L(14), D, L(14)),
            op('try_begin'), op('eq', L(14), L(2)), op('display_message', q['e_already_root']),
            op('else_try'), op('gt', L(13), 0), op('display_message', q['e_root_has_parent']),
            op('else_try'), op('troop_set_slot', D, UI_E_MODE, E_ROOT), refresh,
            op('try_end')]),
        op('else_try'), *ov(K_TROOP), *need_sel(leave(1)),
        op('else_try'), *ov(K_CHECK), op('call_script', sid['pctf_g_check'], L(4)), op('display_message', q['e_checked']),
        op('else_try'), *ov(K_APPLY),
        op('call_script', sid['pctf_e_snapshot']), op('troop_set_slot', D, UI_E_DIRTY, 0),
        op('display_message', q['e_applied']), refresh,
        op('else_try'), *ov(K_BACK), *leave(0),
        op('else_try'), *ov(K_PREV), op('troop_get_slot', L(6), D, UI_E_PAGE), op('val_sub', L(6), 1),
        op('val_max', L(6), 0), op('troop_set_slot', D, UI_E_PAGE, L(6)), refresh,
        op('else_try'), *ov(K_NEXT), op('troop_get_slot', L(6), D, UI_E_PAGE), op('val_add', L(6), 1),
        op('troop_set_slot', D, UI_E_PAGE, L(6)), refresh,
        op('try_end'),
        op('else_try'), op('eq', L(1), E_ADD),
        op('try_begin'), op('ge', L(5), 0),
        op('call_script', sid['pctf_g_add'], L(4), L(5)), op('assign', L(6), reg(0)),
        op('try_begin'), op('eq', L(6), G_OK), op('store_add', L(7), L(5), 1), op('troop_set_slot', D, UI_E_NODE, L(7)),
        op('troop_set_slot', D, UI_E_DIRTY, 1), *back_to_list, refresh,
        op('else_try'), *report(L(6)), op('try_end'),
        op('else_try'), *ov(K_PREV), op('troop_get_slot', L(6), D, UI_E_PAGE), op('val_sub', L(6), 1),
        op('val_max', L(6), 0), op('troop_set_slot', D, UI_E_PAGE, L(6)), refresh,
        op('else_try'), *ov(K_NEXT), op('troop_get_slot', L(6), D, UI_E_PAGE), op('val_add', L(6), 1),
        op('troop_set_slot', D, UI_E_PAGE, L(6)), refresh,
        op('else_try'), *ov(K_CANCEL), *back_to_list, refresh,
        op('try_end'),
        op('else_try'), op('eq', L(1), E_CONNECT),
        op('try_begin'), op('ge', L(5), 0), op('store_sub', L(9), L(2), 1),
        op('call_script', sid['pctf_g_connect'], L(9), L(5)), op('assign', L(6), reg(0)),
        op('try_begin'), op('eq', L(6), G_OK), op('store_add', L(7), L(5), 1), op('troop_set_slot', D, UI_E_NODE, L(7)),
        op('troop_set_slot', D, UI_E_DIRTY, 1), op('display_message', q['e_linked']), *back_to_list, refresh,
        op('else_try'), *report(L(6)), op('try_end'),
        op('else_try'), *ov(K_PREV), op('troop_get_slot', L(6), D, UI_E_PAGE), op('val_sub', L(6), 1),
        op('val_max', L(6), 0), op('troop_set_slot', D, UI_E_PAGE, L(6)), refresh,
        op('else_try'), *ov(K_NEXT), op('troop_get_slot', L(6), D, UI_E_PAGE), op('val_add', L(6), 1),
        op('troop_set_slot', D, UI_E_PAGE, L(6)), refresh,
        op('else_try'), *ov(K_CANCEL), *back_to_list, refresh,
        op('try_end'),
        op('else_try'), op('eq', L(1), E_DISCONNECT),
        op('try_begin'), op('ge', L(5), 0), op('store_sub', L(9), L(2), 1),
        op('call_script', sid['pctf_g_disconnect'], L(9), L(5)), op('assign', L(6), reg(0)),
        op('try_begin'), op('eq', L(6), G_OK), op('troop_set_slot', D, UI_E_DIRTY, 1), *back_to_list, refresh,
        op('else_try'), *report(L(6)), op('try_end'),
        op('else_try'), *ov(K_CANCEL), *back_to_list, refresh,
        op('try_end'),
        op('else_try'), op('eq', L(1), E_REMOVE),
        op('try_begin'), *ov(K_OK), op('store_sub', L(9), L(2), 1),
        op('call_script', sid['pctf_g_remove'], L(9)), op('assign', L(6), reg(0)),
        op('try_begin'), op('eq', L(6), G_OK), op('troop_set_slot', D, UI_E_NODE, 0), op('troop_set_slot', D, UI_E_DIRTY, 1),
        op('else_try'), *report(L(6)), op('try_end'),
        *back_to_list, refresh,
        op('else_try'), *ov(K_CANCEL), op('troop_set_slot', D, UI_E_MODE, E_NORMAL), refresh,
        op('try_end'),
        op('else_try'), op('eq', L(1), E_ROOT),
        op('try_begin'), *ov(K_OK), op('store_sub', L(9), L(2), 1),
        op('call_script', sid['pctf_g_set_root'], L(4), L(9)), op('assign', L(6), reg(0)),
        op('try_begin'), op('eq', L(6), G_OK), op('troop_set_slot', D, UI_E_DIRTY, 1),
        op('else_try'), *report(L(6)), op('try_end'),
        op('troop_set_slot', D, UI_E_MODE, E_NORMAL), refresh,
        op('else_try'), *ov(K_CANCEL), op('troop_set_slot', D, UI_E_MODE, E_NORMAL), refresh,
        op('try_end'),
        op('else_try'), op('eq', L(1), E_LEAVE),
        op('try_begin'), *ov(K_OK),
        op('call_script', sid['pctf_e_snapshot']), op('troop_set_slot', D, UI_E_DIRTY, 0), *go,
        op('else_try'), *ov(K_DISCARD),
        op('call_script', sid['pctf_e_restore']), op('troop_set_slot', D, UI_E_DIRTY, 0), *go,
        op('else_try'), *ov(K_CANCEL), op('troop_set_slot', D, UI_E_MODE, E_NORMAL), refresh,
        op('try_end'),
        op('try_end'),
    ]
    return load, event


def build_upgrade(o, c, upgrade_id, main_id):
    """S33 전용 승급의 (load, event) 연산을 만든다. 게임 기본 버튼을 기본 크기로 쓴다."""
    D, q, sid = c['data'], c['q'], c['sid']
    party = tagged('party', c['main_party'])
    L = local
    lt = NEG | o['ge']

    def op(name, *args):
        return (o[name], *args)

    def place(ov, x, y):
        return [op('position_set_x', 1, x), op('position_set_y', 1, y), op('overlay_set_position', ov, 1)]

    def text(label, x, y):
        return [op('create_text_overlay', L(16), q[label], 16), *place(L(16), x, y)]

    def action(key, label, x, y):
        return [op('create_game_button_overlay', L(16), q[label]),
                op('troop_set_slot', D, U_OV + key, L(16)), *place(L(16), x, y)]

    def target(key_value, p_value, x, y):
        return [
            op('store_add', L(18), p_value, c['pool']), op('str_store_troop_name', 1, L(18)),
            op('create_game_button_overlay', L(16), q['e_name']),
            op('store_add', L(19), U_OV, key_value), op('troop_set_slot', D, L(19), L(16)),
            op('store_add', L(19), U_VAL, key_value), op('troop_set_slot', D, L(19), p_value),
            *place(L(16), x, y),
        ]

    load = [
        op('set_fixed_point_multiplier', 1000),
        op('try_for_range', L(0), 0, U_KEYS),
        op('store_add', L(1), U_OV, L(0)), op('troop_set_slot', D, L(1), -1),
        op('try_end'),
        op('troop_get_slot', L(1), D, UI_U_TROOP), op('troop_get_slot', L(2), D, UI_U_TARGET),
        op('troop_get_slot', L(3), D, UI_U_QTY), op('troop_get_slot', L(4), D, UI_U_PAGE),
        # 파티에서 사라진 병종의 선택을 해제한다.
        op('try_begin'), op('gt', L(1), 0), op('store_sub', L(5), L(1), 1),
        op('call_script', sid['pctf_u_find'], L(5)),
        op('try_begin'), (lt, reg(0), 0), op('assign', L(1), 0), op('assign', L(2), 0),
        op('troop_set_slot', D, UI_U_TROOP, 0), op('troop_set_slot', D, UI_U_TARGET, 0),
        op('try_end'),
        op('try_end'),
        *text('u_title', 500, 700),
        *text('u_list', 110, 665),
        op('assign', L(6), 0), op('store_mul', L(7), L(4), U_ROWS),
        op('party_get_num_companion_stacks', L(8), party),
        op('try_for_range', L(9), 0, L(8)),
        op('party_stack_get_troop_id', L(10), party, L(9)),
        op('ge', L(10), c['pool']), op('gt', c['pool'] + POOL, L(10)),
        op('store_sub', L(11), L(10), c['pool']),
        op('store_sub', L(12), L(6), L(7)), op('val_add', L(6), 1),
        op('ge', L(12), 0), op('gt', U_ROWS, L(12)),
        op('store_mul', L(17), L(12), 66), op('store_sub', L(17), 610, L(17)),
        *target(L(12), L(11), 110, L(17)),
        op('party_stack_get_num_upgradeable', reg(1), party, L(9)),
        op('party_stack_get_size', reg(2), party, L(9)),
        *text('u_row', 245, L(17)),
        op('store_add', L(13), L(11), 1),
        op('try_begin'), op('eq', L(13), L(1)), *text('e_mark', 12, L(17)), op('try_end'),
        op('try_end'),
        op('try_begin'), op('eq', L(6), 0), *text('u_none', 550, 420), op('try_end'),
        op('store_add', reg(2), L(6), U_ROWS - 1), op('val_div', reg(2), U_ROWS), op('val_max', reg(2), 1),
        op('store_add', reg(1), L(4), 1),
        *text('e_page', 185, 100),
        op('try_begin'), op('gt', L(4), 0), *action(K_U_PREV, 'e_prev', 95, 45), op('try_end'),
        op('store_add', L(14), L(4), 1), op('val_mul', L(14), U_ROWS),
        op('try_begin'), op('gt', L(6), L(14)), *action(K_U_NEXT, 'e_next', 275, 45), op('try_end'),
        op('try_begin'), op('eq', L(1), 0),
        op('try_begin'), op('gt', L(6), 0), *text('u_nosel', 550, 420), op('try_end'),
        op('else_try'),
        op('store_sub', L(5), L(1), 1),
        op('call_script', sid['pctf_u_find'], L(5)),
        op('assign', L(20), reg(1)), op('assign', L(21), reg(2)), op('assign', L(22), reg(3)),
        op('call_script', sid['pctf_u_cost'], L(5)), op('assign', reg(4), reg(0)), op('assign', L(23), reg(0)),
        op('assign', reg(1), L(20)), op('assign', reg(2), L(21)), op('assign', reg(3), L(22)),
        op('store_add', L(18), L(5), c['pool']), op('str_store_troop_name', 1, L(18)),
        *text('u_info', 520, 500),
        *text('u_targets', 520, 435),
        # 대상 버튼. 현재 선택이 대상이 아니면 첫 대상을 고른다.
        op('store_mul', L(24), L(5), G_NODE_STRIDE), op('val_add', L(24), G_NODE_BASE + N_CHILD),
        op('assign', L(25), 0), op('assign', L(26), 0), op('assign', L(27), 0),
        op('try_for_range', L(28), 0, G_MAX_CHILDREN),
        op('store_add', L(29), L(24), L(28)), op('troop_get_slot', L(29), D, L(29)), op('gt', L(29), 0),
        op('val_add', L(25), 1),
        op('try_begin'), op('eq', L(26), 0), op('assign', L(26), L(29)), op('try_end'),
        op('try_begin'), op('eq', L(29), L(2)), op('assign', L(27), 1), op('try_end'),
        op('try_end'),
        op('try_begin'), op('eq', L(27), 0), op('assign', L(2), L(26)), op('troop_set_slot', D, UI_U_TARGET, L(2)), op('try_end'),
        op('assign', L(30), 0),
        op('try_for_range', L(28), 0, G_MAX_CHILDREN),
        op('store_add', L(29), L(24), L(28)), op('troop_get_slot', L(29), D, L(29)), op('gt', L(29), 0),
        op('store_sub', L(31), L(29), 1),
        op('store_mod', L(32), L(30), 2), op('store_div', L(33), L(30), 2),
        op('try_begin'), op('eq', L(33), 0), op('assign', L(34), L(25)),
        op('try_begin'), op('gt', L(34), 2), op('assign', L(34), 2), op('try_end'),
        op('else_try'), op('store_sub', L(34), L(25), 2),
        op('try_end'),
        op('try_begin'), op('eq', L(34), 1), op('assign', L(35), 520),
        op('else_try'), op('store_mul', L(35), L(32), 190), op('val_add', L(35), 425),
        op('try_end'),
        op('store_mul', L(36), L(33), 66), op('store_sub', L(36), 380, L(36)),
        op('store_add', L(37), K_U_TARGET, L(30)),
        *target(L(37), L(31), L(35), L(36)),
        op('try_begin'), op('eq', L(29), L(2)), op('store_add', L(38), L(36), 34), *text('u_mark', L(35), L(38)), op('try_end'),
        op('val_add', L(30), 1),
        op('try_end'),
        op('try_begin'), op('eq', L(25), 0), *text('u_no_target', 520, 380),
        op('else_try'),
        op('call_script', sid['pctf_u_max'], L(5)), op('assign', L(39), reg(0)),
        op('try_begin'), op('gt', L(3), L(39)), op('assign', L(3), L(39)), op('try_end'),
        op('try_begin'), (lt, L(3), 1), op('gt', L(39), 0), op('assign', L(3), 1), op('try_end'),
        op('troop_set_slot', D, UI_U_QTY, L(3)),
        op('assign', reg(1), L(3)), op('assign', reg(2), L(39)),
        *text('u_qty', 520, 225),
        *action(K_U_MINUS, 'u_minus', 335, 205), *action(K_U_PLUS, 'u_plus', 705, 205),
        op('store_mul', reg(1), L(3), L(23)), op('store_troop_gold', reg(2), c['player']),
        *text('u_total', 520, 150),
        *action(K_U_MAX, 'u_max', 890, 400), *action(K_U_DO, 'u_do', 890, 300),
        op('try_end'),
        op('try_end'),
        *action(K_U_BACK, 'e_back', 820, 45),
        op('presentation_set_duration', 999999),
    ]

    refresh = op('start_presentation', tagged('prsnt', upgrade_id))

    def ov(key):
        return [op('troop_get_slot', L(10), D, U_OV + key), op('eq', L(0), L(10))]

    event = [
        op('store_trigger_param_1', L(0)),
        op('troop_get_slot', L(1), D, UI_U_TROOP), op('troop_get_slot', L(2), D, UI_U_TARGET),
        op('troop_get_slot', L(3), D, UI_U_QTY),
        op('assign', L(4), -1), op('assign', L(5), -1),
        op('try_for_range', L(6), 0, K_U_TARGET + U_TARGETS),
        op('store_add', L(7), U_OV, L(6)), op('troop_get_slot', L(8), D, L(7)), op('eq', L(8), L(0)),
        op('assign', L(5), L(6)),
        op('store_add', L(7), U_VAL, L(6)), op('troop_get_slot', L(4), D, L(7)),
        op('try_end'),
        op('store_sub', L(9), L(1), 1),
        op('try_begin'), op('ge', L(5), K_U_TARGET),      # 승급 대상 선택
        op('store_add', L(11), L(4), 1), op('troop_set_slot', D, UI_U_TARGET, L(11)), refresh,
        op('else_try'), op('ge', L(5), 0),               # 파티 병종 선택
        op('store_add', L(11), L(4), 1), op('troop_set_slot', D, UI_U_TROOP, L(11)),
        op('troop_set_slot', D, UI_U_TARGET, 0), op('troop_set_slot', D, UI_U_QTY, 1), refresh,
        op('else_try'), *ov(K_U_MINUS), op('val_sub', L(3), 1), op('val_max', L(3), 1),
        op('troop_set_slot', D, UI_U_QTY, L(3)), refresh,
        op('else_try'), *ov(K_U_PLUS), op('val_add', L(3), 1), op('troop_set_slot', D, UI_U_QTY, L(3)), refresh,
        op('else_try'), *ov(K_U_MAX), op('call_script', sid['pctf_u_max'], L(9)),
        op('troop_set_slot', D, UI_U_QTY, reg(0)), refresh,
        op('else_try'), *ov(K_U_DO),
        op('try_begin'), op('eq', L(2), 0), op('display_message', q['u_need_target']),
        op('else_try'),
        op('store_sub', L(11), L(2), 1),
        op('call_script', sid['pctf_u_do'], L(9), L(11), L(3)), op('assign', L(12), reg(0)),
        op('try_begin'), op('eq', L(12), U_OK),
        op('store_add', L(13), L(9), c['pool']), op('str_store_troop_name', 1, L(13)),
        op('store_add', L(14), L(11), c['pool']), op('str_store_troop_name', 2, L(14)),
        op('assign', reg(1), L(3)), op('display_message', q['u_done']),
        op('troop_set_slot', D, UI_U_QTY, 1), refresh,
        op('else_try'), op('eq', L(12), U_E_STACK), op('display_message', q['u_err1']), refresh,
        op('else_try'), op('eq', L(12), U_E_EDGE), op('display_message', q['u_err2']), refresh,
        op('else_try'), op('eq', L(12), U_E_UPG), op('display_message', q['u_err4']), refresh,
        op('else_try'), op('eq', L(12), U_E_HEALTHY), op('display_message', q['u_err5']), refresh,
        op('else_try'), op('eq', L(12), U_E_GOLD), op('display_message', q['u_err6']), refresh,
        op('else_try'), op('display_message', q['u_err3']), refresh,
        op('try_end'),
        op('try_end'),
        op('else_try'), *ov(K_U_PREV), op('troop_get_slot', L(11), D, UI_U_PAGE), op('val_sub', L(11), 1),
        op('val_max', L(11), 0), op('troop_set_slot', D, UI_U_PAGE, L(11)), refresh,
        op('else_try'), *ov(K_U_NEXT), op('troop_get_slot', L(11), D, UI_U_PAGE), op('val_add', L(11), 1),
        op('troop_set_slot', D, UI_U_PAGE, L(11)), refresh,
        op('else_try'), *ov(K_U_BACK), op('start_presentation', tagged('prsnt', main_id)),
        op('try_end'),
    ]
    return load, event


def build_stats(o, c, stats_id, workshop_id):
    """S22 능력치 편집. 탭별 7행, 각 행에 이름(범위), 숫자 상자, - + 버튼. 버퍼에서 편집하고 적용 때 병종에 쓴다."""
    D, q = c['data'], c['q']
    sid = c['sid']
    L = local

    def op(name, *args):
        return (o[name], *args)

    def place(ov, x, y):
        return [op('position_set_x', 1, x), op('position_set_y', 1, y), op('overlay_set_position', ov, 1)]

    def text(label, x, y):
        return [op('create_text_overlay', L(16), q[label], 16), *place(L(16), x, y)]

    def action(key, label, x, y):
        return [op('create_game_button_overlay', L(16), q[label]),
                op('troop_set_slot', D, S_OV + key, L(16)), *place(L(16), x, y)]

    load = [
        op('set_fixed_point_multiplier', 1000),
        *[op('troop_set_slot', D, S_OV + k, -1) for k in range(S_KEYS)],
        op('troop_get_slot', L(0), D, UI_S_TROOP), op('troop_get_slot', L(1), D, UI_S_TAB),
        op('troop_get_slot', L(2), D, UI_S_DIRTY), op('troop_get_slot', L(3), D, UI_S_MODE),
        op('store_sub', L(4), L(0), 1), op('val_add', L(4), c['pool']), op('str_store_troop_name', 1, L(4)),
        op('try_begin'), op('eq', L(2), 1), *text('s_title_dirty', 500, 705),
        op('else_try'), *text('s_title', 500, 705), op('try_end'),
        op('try_begin'), op('eq', L(3), 1),
        *text('e_confirm_leave', 500, 420),
        *action(K_S_LEAVE_SAVE, 'e_leave_save', 250, 280), *action(K_S_LEAVE_DISCARD, 'e_leave_discard', 500, 280),
        *action(K_S_STAY, 'e_leave_stay', 750, 280),
        op('else_try'),
    ]
    for t, (_, start, stop) in enumerate(STAT_TABS):
        x = 200 + t * 200
        load += action(K_S_TAB + t, f'stab{t}', x, 630)
        load += [op('try_begin'), op('eq', L(1), t), *text('u_mark', x, 665), op('try_end')]
    for t, (_, start, stop) in enumerate(STAT_TABS):
        load += [op('try_begin'), op('eq', L(1), t)]
        for k, g in enumerate(range(start, stop)):
            _, _, _, step, lo, hi = STAT_ROWS[g]
            y = 560 - k * 66
            load += [
                *text(f'stat{g}', 230, y),
                op('create_number_box_overlay', L(16), lo, hi + 1),
                op('troop_set_slot', D, S_OV + K_S_NUM + k, L(16)), *place(L(16), 400, y),
                op('troop_get_slot', L(17), D, S_BUF + g), op('overlay_set_val', L(16), L(17)),
                *action(k, 's_minus', 610, y), *action(7 + k, 's_plus', 790, y),
            ]
        load.append(op('try_end'))
    load += [
        *action(K_S_APPLY, 's_apply', 300, 60), *action(K_S_REVERT, 's_revert', 520, 60),
        *action(K_S_BACK, 's_back', 820, 60),
        op('try_end'),
        op('presentation_set_duration', 999999),
    ]

    refresh = op('start_presentation', tagged('prsnt', stats_id))
    to_workshop = op('start_presentation', tagged('prsnt', workshop_id))

    def ov(key):
        return [op('troop_get_slot', L(10), D, S_OV + key), op('eq', L(0), L(10))]

    event = [
        op('store_trigger_param_1', L(0)), op('store_trigger_param_2', L(6)),
        op('troop_get_slot', L(1), D, UI_S_TAB), op('troop_get_slot', L(2), D, UI_S_DIRTY),
        op('troop_get_slot', L(3), D, UI_S_TROOP), op('store_sub', L(3), L(3), 1),
        op('try_begin'), op('eq', 0, 1),
    ]
    for t, (_, start, stop) in enumerate(STAT_TABS):
        event += [op('else_try'), *ov(K_S_TAB + t), op('troop_set_slot', D, UI_S_TAB, t), refresh]
        for k, g in enumerate(range(start, stop)):
            _, _, _, step, lo, hi = STAT_ROWS[g]
            event += [      # 숫자 상자: 값만 버퍼에 쓴다(다시 그리면 입력 중인 상자가 사라진다)
                op('else_try'), op('eq', L(1), t), *ov(K_S_NUM + k),
                op('val_max', L(6), lo), op('val_min', L(6), hi),
                op('troop_set_slot', D, S_BUF + g, L(6)), op('troop_set_slot', D, UI_S_DIRTY, 1),
            ]
            for key, delta in ((k, -step), (7 + k, step)):
                event += [
                    op('else_try'), op('eq', L(1), t), *ov(key),
                    op('troop_get_slot', L(4), D, S_BUF + g), op('store_add', L(5), L(4), delta),
                    op('try_begin'), op('ge', L(5), lo), op('ge', hi, L(5)),
                    op('troop_set_slot', D, S_BUF + g, L(5)), op('troop_set_slot', D, UI_S_DIRTY, 1), refresh,
                    op('else_try'), op('assign', reg(2), lo), op('assign', reg(3), hi), op('display_message', q['s_limit']),
                    op('try_end'),
                ]
    event += [
        op('else_try'), *ov(K_S_APPLY), op('call_script', sid['pctf_s_apply']),
        op('display_message', q['s_applied']), refresh,
        op('else_try'), *ov(K_S_REVERT), op('call_script', sid['pctf_s_open'], L(3)), refresh,
        op('else_try'), *ov(K_S_BACK),
        op('try_begin'), op('eq', L(2), 1), op('troop_set_slot', D, UI_S_MODE, 1), refresh,
        op('else_try'), to_workshop, op('try_end'),
        op('else_try'), *ov(K_S_LEAVE_SAVE), op('call_script', sid['pctf_s_apply']),
        op('troop_set_slot', D, UI_S_MODE, 0), to_workshop,
        op('else_try'), *ov(K_S_LEAVE_DISCARD), op('troop_set_slot', D, UI_S_DIRTY, 0),
        op('troop_set_slot', D, UI_S_MODE, 0), to_workshop,
        op('else_try'), *ov(K_S_STAY), op('troop_set_slot', D, UI_S_MODE, 0), refresh,
        op('try_end'),
    ]
    return load, event


def build_recruit(o, c, recruit_id, main_id):
    """S30~S32 모집. 트리 선택, 사용 여부와 비용 설정, 수량, 확인창, 실제 모집."""
    D, q, sid = c['data'], c['q'], c['sid']
    party = tagged('party', c['main_party'])
    L = local

    def op(name, *args):
        return (o[name], *args)

    def place(ov, x, y):
        return [op('position_set_x', 1, x), op('position_set_y', 1, y), op('overlay_set_position', ov, 1)]

    def text(label, x, y):
        return [op('create_text_overlay', L(16), q[label], 16), *place(L(16), x, y)]

    def action(key, label, x, y):
        return [op('create_game_button_overlay', L(16), q[label]),
                op('troop_set_slot', D, R_OV + key, L(16)), *place(L(16), x, y)]

    load = [
        op('set_fixed_point_multiplier', 1000),
        *[op('troop_set_slot', D, R_OV + k, -1) for k in range(R_KEYS)],
        op('troop_get_slot', L(0), D, UI_R_TREE), op('troop_get_slot', L(1), D, UI_R_QTY),
        op('troop_get_slot', L(2), D, UI_R_MODE),
        op('val_max', L(1), 1), op('troop_set_slot', D, UI_R_QTY, L(1)),
        op('store_add', L(3), G_TREE_BASE, L(0)), op('troop_get_slot', L(4), D, L(3)),
        op('try_begin'), op('gt', L(4), 0), op('store_sub', L(5), L(4), 1), op('val_add', L(5), c['pool']),
        op('str_store_troop_name', 1, L(5)),
        op('else_try'), op('str_store_string', 1, q['none']), op('try_end'),
        op('call_script', sid['pctf_r_cost'], L(0)), op('assign', L(6), reg(0)),
        op('store_mul', L(7), L(0), R_STRIDE), op('val_add', L(7), R_BASE), op('troop_get_slot', L(8), D, L(7)),
        op('party_get_free_companions_capacity', L(9), party),
        op('store_troop_gold', L(10), c['player']),
        op('store_party_size', L(11), party),
        *text('r_title', 500, 705),
        op('try_begin'), op('eq', L(2), 1),
        op('assign', reg(1), L(1)), op('store_mul', reg(2), L(1), L(6)),
        op('assign', reg(3), L(11)), op('store_add', reg(4), L(11), L(1)),
        *text('r_confirm_text', 500, 400),
        *action(K_R_CONFIRM, 'r_confirm', 340, 240), *action(K_R_CANCEL, 'e_cancel', 660, 240),
        op('else_try'),
    ]

    def tree_page_vars(page, count):
        return [op('troop_get_slot', page, D, UI_T_PAGE), op('troop_get_slot', count, D, S_TREES)]

    def tree_page_button(make_button, page, count, tmp, make_prev=(), make_text=()):
        """트리가 8개를 넘으면 쪽 표시와 이전·다음 트리 쪽 버튼을 만든다(끝 쪽에서는 해당 버튼 없음)."""
        return [op('try_begin'), op('gt', count, TREE_ROWS),
                op('store_add', reg(1), page, 1), op('store_add', reg(2), count, TREE_ROWS - 1), op('val_div', reg(2), TREE_ROWS),
                *make_text,
                op('try_begin'), op('gt', reg(2), reg(1)), *make_button, op('try_end'),
                op('try_begin'), op('gt', page, 0), *make_prev, op('try_end'),
                op('try_end')]

    def tree_page_next(tmp1, tmp2):
        return [op('troop_get_slot', tmp1, D, UI_T_PAGE), op('troop_get_slot', tmp2, D, S_TREES),
                op('val_add', tmp2, TREE_ROWS - 1), op('val_div', tmp2, TREE_ROWS), op('val_add', tmp1, 1),
                op('try_begin'), op('ge', tmp1, tmp2), op('assign', tmp1, 0), op('try_end'),
                op('troop_set_slot', D, UI_T_PAGE, tmp1)]

    def tree_page_prev(tmp1):
        return [op('troop_get_slot', tmp1, D, UI_T_PAGE), op('val_sub', tmp1, 1), op('val_max', tmp1, 0),
                op('troop_set_slot', D, UI_T_PAGE, tmp1)]

    load += tree_page_vars(L(30), L(31))
    for j in range(TREE_ROWS):
        y = 610 - j * 66
        load += [
            op('store_mul', L(32), L(30), TREE_ROWS), op('val_add', L(32), j),
            op('try_begin'), op('gt', L(31), L(32)),
            op('store_add', L(17), c.get('tree_names', 0), L(32)), op('str_store_troop_name', 5, L(17)),
            op('create_game_button_overlay', L(16), q['name5']), op('troop_set_slot', D, R_OV + j, L(16)),
            *place(L(16), 110, y),
            op('try_begin'), op('eq', L(0), L(32)), *text('e_mark', 12, y), op('try_end'),
            op('try_end'),
        ]
    load += tree_page_button([*action(K_R_PAGE, 't_next', 290, 80)], L(30), L(31), L(32),
                             [*action(K_R_PREV, 't_prev', 110, 80)], [*text('t_pages', 200, 35)])
    load += [
        op('store_add', reg(1), L(0), 1), op('assign', reg(2), L(6)),
        op('store_add', L(17), c.get('tree_names', 0), L(0)), op('str_store_troop_name', 5, L(17)),
        op('try_begin'), op('eq', L(8), 1), op('str_store_string', 2, q['r_on']),
        op('else_try'), op('str_store_string', 2, q['r_off']), op('try_end'),
        *text('r_info', 560, 540),
        *action(K_R_TOGGLE, 'r_toggle', 890, 470),
        op('assign', reg(1), L(6)), *text('r_cost', 560, 420),
        *action(K_R_COST_DOWN100, 'r_cost_down100', 290, 360), *action(K_R_COST_DOWN, 'r_cost_down', 465, 360),
        *action(K_R_COST_UP, 'r_cost_up', 640, 360), *action(K_R_COST_UP100, 'r_cost_up100', 815, 360),
        op('assign', reg(1), L(1)), *text('r_qty', 560, 300),
        *action(K_R_QTY_DOWN, 'r_qty_down', 465, 240), *action(K_R_QTY_UP, 'r_qty_up', 640, 240),
        *action(K_R_QTY_MAX, 'r_qty_max', 815, 240),
        op('store_mul', reg(1), L(1), L(6)), op('assign', reg(2), L(10)), op('assign', reg(3), L(9)),
        *text('r_total', 560, 170),
        *action(K_R_DO, 'r_do', 890, 410),
        *action(K_R_BACK, 'e_back', 890, 45),
        op('try_end'),
        op('presentation_set_duration', 999999),
    ]

    refresh = op('start_presentation', tagged('prsnt', recruit_id))

    def ov(key):
        return [op('troop_get_slot', L(10), D, R_OV + key), op('eq', L(0), L(10))]

    def cost_change(delta):
        return [op('store_mul', L(5), L(1), R_STRIDE), op('val_add', L(5), R_BASE + 1),
                op('call_script', sid['pctf_r_cost'], L(1)), op('store_add', L(6), reg(0), delta),
                op('val_max', L(6), 0), op('try_begin'), op('eq', L(6), 0), op('assign', L(6), -1), op('try_end'),
                op('troop_set_slot', D, L(5), L(6)), refresh]

    event = [
        op('store_trigger_param_1', L(0)),
        op('troop_get_slot', L(1), D, UI_R_TREE), op('troop_get_slot', L(2), D, UI_R_QTY),
        op('try_begin'), op('eq', 0, 1),
    ]
    for j in range(TREE_ROWS):
        event += [op('else_try'), *ov(j), op('troop_get_slot', L(5), D, UI_T_PAGE), op('val_mul', L(5), TREE_ROWS), op('val_add', L(5), j),
                  op('troop_set_slot', D, UI_R_TREE, L(5)), op('troop_set_slot', D, UI_R_QTY, 1), refresh]
    event += [op('else_try'), *ov(K_R_PAGE), *tree_page_next(L(5), L(6)), refresh,
              op('else_try'), *ov(K_R_PREV), *tree_page_prev(L(5)), refresh]
    event += [
        op('else_try'), *ov(K_R_TOGGLE),
        op('store_mul', L(5), L(1), R_STRIDE), op('val_add', L(5), R_BASE), op('troop_get_slot', L(6), D, L(5)),
        op('store_add', L(7), G_TREE_BASE, L(1)), op('troop_get_slot', L(7), D, L(7)),
        op('try_begin'), op('eq', L(6), 1), op('troop_set_slot', D, L(5), 0), refresh,
        op('else_try'), op('eq', L(7), 0), op('display_message', q['r_err2']),
        op('else_try'), op('troop_set_slot', D, L(5), 1), refresh,
        op('try_end'),
        op('else_try'), *ov(K_R_COST_DOWN), *cost_change(-10),
        op('else_try'), *ov(K_R_COST_UP), *cost_change(10),
        op('else_try'), *ov(K_R_COST_DOWN100), *cost_change(-100),
        op('else_try'), *ov(K_R_COST_UP100), *cost_change(100),
        op('else_try'), *ov(K_R_QTY_MAX),      # 소지금과 파티 빈자리로 정해지는 최대 수량
        op('call_script', sid['pctf_r_cost'], L(1)), op('assign', L(7), reg(0)),
        op('party_get_free_companions_capacity', L(5), party), op('store_troop_gold', L(6), c['player']),
        op('assign', L(2), L(5)),
        op('try_begin'), op('gt', L(7), 0), op('store_div', L(6), L(6), L(7)),
        op('try_begin'), op('gt', L(2), L(6)), op('assign', L(2), L(6)), op('try_end'), op('try_end'),
        op('val_max', L(2), 1), op('troop_set_slot', D, UI_R_QTY, L(2)), refresh,
        op('else_try'), *ov(K_R_QTY_DOWN), op('val_sub', L(2), 1), op('val_max', L(2), 1),
        op('troop_set_slot', D, UI_R_QTY, L(2)), refresh,
        op('else_try'), *ov(K_R_QTY_UP), op('val_add', L(2), 1), op('troop_set_slot', D, UI_R_QTY, L(2)), refresh,
        op('else_try'), *ov(K_R_DO), op('troop_set_slot', D, UI_R_MODE, 1), refresh,
        op('else_try'), *ov(K_R_CANCEL), op('troop_set_slot', D, UI_R_MODE, 0), refresh,
        op('else_try'), *ov(K_R_CONFIRM),
        op('call_script', sid['pctf_r_do'], L(1), L(2)), op('assign', L(8), reg(0)),
        op('troop_set_slot', D, UI_R_MODE, 0),
        op('try_begin'), op('eq', L(8), R_OK),
        op('store_add', L(9), G_TREE_BASE, L(1)), op('troop_get_slot', L(9), D, L(9)),
        op('val_sub', L(9), 1), op('val_add', L(9), c['pool']), op('str_store_troop_name', 1, L(9)),
        op('assign', reg(1), L(2)), op('display_message', q['r_done']),
    ]
    for code in range(1, 5):
        event += [op('else_try'), op('eq', L(8), code), op('display_message', q[f'r_err{code}'])]
    event += [
        op('try_end'), refresh,
        op('else_try'), *ov(K_R_BACK), op('start_presentation', tagged('prsnt', main_id)),
        op('try_end'),
    ]
    return load, event


def build_check(o, c, check_id, main_id, editor_id):
    """S50 검증 센터. 전체 상태와 트리별 결과, 해당 트리 편집기로 이동."""
    D, q, sid = c['data'], c['q'], c['sid']
    L = local

    def op(name, *args):
        return (o[name], *args)

    def place(ov, x, y):
        return [op('position_set_x', 1, x), op('position_set_y', 1, y), op('overlay_set_position', ov, 1)]

    def text(label, x, y):
        return [op('create_text_overlay', L(16), q[label], 16), *place(L(16), x, y)]

    def action(key, label, x, y):
        return [op('create_game_button_overlay', L(16), q[label]),
                op('troop_set_slot', D, C_OV + key, L(16)), *place(L(16), x, y)]

    load = [
        op('set_fixed_point_multiplier', 1000),
        *[op('troop_set_slot', D, C_OV + k, -1) for k in range(C_KEYS)],
        *text('c_title', 500, 705),
        op('troop_get_slot', L(0), D, S_STATE), op('troop_get_slot', reg(1), D, S_ERRORS),
        op('try_begin'), op('eq', L(0), STATE_VALID), op('str_store_string', 1, q['c_valid']),
        op('else_try'), op('str_store_string', 1, q['c_invalid']), op('try_end'),
        *text('c_summary', 500, 665),
    ]

    def tree_page_vars(page, count):
        return [op('troop_get_slot', page, D, UI_T_PAGE), op('troop_get_slot', count, D, S_TREES)]

    def tree_page_button(make_button, page, count, tmp, make_prev=(), make_text=()):
        """트리가 8개를 넘으면 쪽 표시와 이전·다음 트리 쪽 버튼을 만든다(끝 쪽에서는 해당 버튼 없음)."""
        return [op('try_begin'), op('gt', count, TREE_ROWS),
                op('store_add', reg(1), page, 1), op('store_add', reg(2), count, TREE_ROWS - 1), op('val_div', reg(2), TREE_ROWS),
                *make_text,
                op('try_begin'), op('gt', reg(2), reg(1)), *make_button, op('try_end'),
                op('try_begin'), op('gt', page, 0), *make_prev, op('try_end'),
                op('try_end')]

    def tree_page_next(tmp1, tmp2):
        return [op('troop_get_slot', tmp1, D, UI_T_PAGE), op('troop_get_slot', tmp2, D, S_TREES),
                op('val_add', tmp2, TREE_ROWS - 1), op('val_div', tmp2, TREE_ROWS), op('val_add', tmp1, 1),
                op('try_begin'), op('ge', tmp1, tmp2), op('assign', tmp1, 0), op('try_end'),
                op('troop_set_slot', D, UI_T_PAGE, tmp1)]

    def tree_page_prev(tmp1):
        return [op('troop_get_slot', tmp1, D, UI_T_PAGE), op('val_sub', tmp1, 1), op('val_max', tmp1, 0),
                op('troop_set_slot', D, UI_T_PAGE, tmp1)]

    load += tree_page_vars(L(30), L(31))
    for j in range(TREE_ROWS):
        y = 600 - j * 66
        t = L(32)
        load += [
            op('store_mul', t, L(30), TREE_ROWS), op('val_add', t, j),
            op('try_begin'), op('gt', L(31), t),
            op('call_script', sid['pctf_g_check'], t),
            op('assign', reg(4), reg(0)), op('assign', reg(3), reg(2)),
            op('store_add', L(1), G_TREE_BASE, t), op('troop_get_slot', L(2), D, L(1)),
            op('try_begin'), op('gt', L(2), 0), op('val_sub', L(2), 1), op('val_add', L(2), c['pool']),
            op('str_store_troop_name', 1, L(2)),
            op('else_try'), op('str_store_string', 1, q['none']), op('try_end'),
            op('assign', reg(2), 0),
            op('try_for_range', L(3), 0, POOL),
            op('store_mul', L(4), L(3), G_NODE_STRIDE), op('val_add', L(4), G_NODE_BASE + N_OWNER),
            op('troop_get_slot', L(4), D, L(4)), op('store_add', L(33), t, 1), op('eq', L(4), L(33)), op('val_add', reg(2), 1),
            op('try_end'),
            op('store_add', reg(1), t, 1),
            op('store_add', L(5), c.get('tree_names', 0), t), op('str_store_troop_name', 5, L(5)),
            *text('c_row', 440, y),
            *action(j, 'c_edit', 890, y),
            op('try_end'),
        ]
    load += tree_page_button([*action(K_C_PAGE, 't_next', 290, 45)], L(30), L(31), L(32),
                             [*action(K_C_PREV, 't_prev', 110, 45)], [*text('t_pages', 200, 90)])
    load += [
        *action(K_C_RECHECK, 'c_recheck', 560, 45), *action(K_C_BACK, 'e_back', 890, 45),
        op('presentation_set_duration', 999999),
    ]

    def ov(key):
        return [op('troop_get_slot', L(10), D, C_OV + key), op('eq', L(0), L(10))]

    event = [op('store_trigger_param_1', L(0)), op('try_begin'), op('eq', 0, 1)]
    for j in range(TREE_ROWS):
        event += [op('else_try'), *ov(j), op('troop_get_slot', L(5), D, UI_T_PAGE), op('val_mul', L(5), TREE_ROWS), op('val_add', L(5), j),
                  op('call_script', sid['pctf_e_open'], L(5)), op('start_presentation', tagged('prsnt', editor_id))]
    event += [op('else_try'), *ov(K_C_PAGE), *tree_page_next(L(5), L(6)), op('start_presentation', tagged('prsnt', check_id)),
              op('else_try'), *ov(K_C_PREV), *tree_page_prev(L(5)), op('start_presentation', tagged('prsnt', check_id))]
    event += [
        op('else_try'), *ov(K_C_RECHECK), op('call_script', sid['pctf_validate']),
        op('start_presentation', tagged('prsnt', check_id)),
        op('else_try'), *ov(K_C_BACK), op('start_presentation', tagged('prsnt', main_id)),
        op('try_end'),
    ]
    return load, event


def build_help(o, c, help_id, main_id):
    """S70 도움말. 실제로 구현된 조작만 설명한다."""
    D, q = c['data'], c['q']
    L = local

    def op(name, *args):
        return (o[name], *args)

    def place(ov, x, y):
        return [op('position_set_x', 1, x), op('position_set_y', 1, y), op('overlay_set_position', ov, 1)]

    load = [
        op('set_fixed_point_multiplier', 1000),
        op('create_text_overlay', L(0), q['h_title'], 16), *place(L(0), 500, 700),
        op('create_text_overlay', L(0), q['h_text'], 16), *place(L(0), 500, 330),
        op('create_game_button_overlay', L(0), q['e_back']), op('troop_set_slot', D, UI_SCREEN_OV + 21, L(0)),
        *place(L(0), 820, 60),
        op('presentation_set_duration', 999999),
    ]
    event = [
        op('store_trigger_param_1', L(0)), op('troop_get_slot', L(1), D, UI_SCREEN_OV + 21),
        op('try_begin'), op('eq', L(0), L(1)), op('start_presentation', tagged('prsnt', main_id)), op('try_end'),
    ]
    return load, event


def build_presets(o, c, preset_id, main_id):
    """S40~S42 프리셋. 트리와 슬롯을 고르고 저장·불러오기·삭제한다. 덮어쓰기와 삭제는 확인창을 거친다."""
    D, q, sid = c['data'], c['q'], c['sid']
    L = local
    neq = NEG | o['eq']
    tree_names, preset_titles = c.get('tree_names', 0), c.get('preset_titles', 0)

    def op(name, *args):
        return (o[name], *args)

    def place(ov, x, y):
        return [op('position_set_x', 1, x), op('position_set_y', 1, y), op('overlay_set_position', ov, 1)]

    def text(label, x, y):
        return [op('create_text_overlay', L(16), q[label], 16), *place(L(16), x, y)]

    def action(key, label, x, y):
        return [op('create_game_button_overlay', L(16), q[label]),
                op('troop_set_slot', D, P_OV + key, L(16)), *place(L(16), x, y)]

    def used(dest, k):
        return [op('store_mul', dest, k, PS_STRIDE), op('val_add', dest, PS_BASE), op('troop_get_slot', dest, D, dest)]

    load = [
        op('set_fixed_point_multiplier', 1000),
        *[op('troop_set_slot', D, P_OV + k, -1) for k in range(P_KEYS)],
        op('troop_get_slot', L(0), D, UI_P_TREE), op('troop_get_slot', L(1), D, UI_P_SLOT),
        op('troop_get_slot', L(2), D, UI_P_MODE),
        op('store_add', L(3), tree_names, L(0)), op('str_store_troop_name', 5, L(3)),
        op('store_add', reg(1), L(1), 1),
        *text('p_title', 500, 705),
        op('try_begin'), op('eq', L(2), 1), *text('p_confirm_over', 500, 420),
        *action(K_P_OK, 'p_overwrite', 340, 240), *action(K_P_CANCEL, 'e_cancel', 660, 240),
        op('else_try'), op('eq', L(2), 2), *text('p_confirm_delete', 500, 420),
        *action(K_P_OK, 'p_delete', 340, 240), *action(K_P_CANCEL, 'e_cancel', 660, 240),
        op('else_try'),
        *text('p_trees', 110, 665), *text('p_slots', 360, 665),
    ]

    def tree_page_vars(page, count):
        return [op('troop_get_slot', page, D, UI_T_PAGE), op('troop_get_slot', count, D, S_TREES)]

    def tree_page_button(make_button, page, count, tmp, make_prev=(), make_text=()):
        """트리가 8개를 넘으면 쪽 표시와 이전·다음 트리 쪽 버튼을 만든다(끝 쪽에서는 해당 버튼 없음)."""
        return [op('try_begin'), op('gt', count, TREE_ROWS),
                op('store_add', reg(1), page, 1), op('store_add', reg(2), count, TREE_ROWS - 1), op('val_div', reg(2), TREE_ROWS),
                *make_text,
                op('try_begin'), op('gt', reg(2), reg(1)), *make_button, op('try_end'),
                op('try_begin'), op('gt', page, 0), *make_prev, op('try_end'),
                op('try_end')]

    def tree_page_next(tmp1, tmp2):
        return [op('troop_get_slot', tmp1, D, UI_T_PAGE), op('troop_get_slot', tmp2, D, S_TREES),
                op('val_add', tmp2, TREE_ROWS - 1), op('val_div', tmp2, TREE_ROWS), op('val_add', tmp1, 1),
                op('try_begin'), op('ge', tmp1, tmp2), op('assign', tmp1, 0), op('try_end'),
                op('troop_set_slot', D, UI_T_PAGE, tmp1)]

    def tree_page_prev(tmp1):
        return [op('troop_get_slot', tmp1, D, UI_T_PAGE), op('val_sub', tmp1, 1), op('val_max', tmp1, 0),
                op('troop_set_slot', D, UI_T_PAGE, tmp1)]

    load += tree_page_vars(L(30), L(31))
    for j in range(TREE_ROWS):
        y = 610 - j * 66
        load += [op('store_mul', L(32), L(30), TREE_ROWS), op('val_add', L(32), j),
                 op('try_begin'), op('gt', L(31), L(32)),
                 op('store_add', L(4), tree_names, L(32)), op('str_store_troop_name', 6, L(4)),
                 op('create_game_button_overlay', L(16), q['name6']), op('troop_set_slot', D, P_OV + j, L(16)),
                 *place(L(16), 110, y),
                 op('try_begin'), op('eq', L(0), L(32)), *text('e_mark', 12, y), op('try_end'),
                 op('try_end')]
    for k in range(PRESETS):
        y = 610 - k * 66
        load += [*used(L(5), k),
                 op('try_begin'), op('eq', L(5), 1), op('store_add', L(4), preset_titles, k), op('str_store_troop_name', 6, L(4)),
                 op('else_try'), op('str_store_string', 6, q['p_empty']), op('try_end'),
                 op('create_game_button_overlay', L(16), q['name6']), op('troop_set_slot', D, P_OV + K_P_SLOT + k, L(16)),
                 *place(L(16), 360, y),
                 op('try_begin'), op('eq', L(1), k), *text('e_mark', 262, y), op('try_end')]
    load += [
        *used(L(5), L(1)),
        op('try_begin'), op('eq', L(5), 1),
        op('store_add', L(4), preset_titles, L(1)), op('str_store_troop_name', 6, L(4)),
        op('store_mul', L(6), L(1), PS_STRIDE), op('val_add', L(6), PS_BASE + 1), op('troop_get_slot', reg(2), D, L(6)),
        *text('p_info_used', 760, 560),
        op('else_try'), *text('p_info_empty', 760, 560), op('try_end'),
        *action(K_P_SAVE, 'p_save', 760, 430), *action(K_P_LOAD, 'p_load', 760, 360),
        *action(K_P_DELETE, 'p_delete', 760, 290), *action(K_P_BACK, 'e_back', 890, 45),
        *tree_page_button([*action(K_P_PAGE, 't_next', 290, 80)], L(30), L(31), L(32),
                          [*action(K_P_PREV, 't_prev', 110, 80)], [*text('t_pages', 200, 35)]),
        op('try_end'),
        op('presentation_set_duration', 999999),
    ]

    refresh = op('start_presentation', tagged('prsnt', preset_id))

    def ov(key):
        return [op('troop_get_slot', L(10), D, P_OV + key), op('eq', L(0), L(10))]

    def do_save():
        out = [op('call_script', sid['pctf_p_save'], L(1), L(2)), op('assign', L(7), reg(0)),
               op('troop_set_slot', D, UI_P_MODE, 0),
               op('try_begin'), op('eq', L(7), P_OK), op('display_message', q['p_saved']),
               op('else_try'), op('eq', L(7), P_E_TOO_MANY), op('display_message', q['p_err4']),
               op('else_try'), op('display_message', q['p_err5']), op('try_end'), refresh]
        return out

    event = [
        op('store_trigger_param_1', L(0)),
        op('troop_get_slot', L(1), D, UI_P_TREE), op('troop_get_slot', L(2), D, UI_P_SLOT),
        op('troop_get_slot', L(3), D, UI_P_MODE),
        op('try_begin'), op('eq', L(3), 1),
        op('try_begin'), *ov(K_P_OK), *do_save(),
        op('else_try'), *ov(K_P_CANCEL), op('troop_set_slot', D, UI_P_MODE, 0), refresh, op('try_end'),
        op('else_try'), op('eq', L(3), 2),
        op('try_begin'), *ov(K_P_OK), op('call_script', sid['pctf_p_delete'], L(2)),
        op('troop_set_slot', D, UI_P_MODE, 0), op('display_message', q['p_deleted']), refresh,
        op('else_try'), *ov(K_P_CANCEL), op('troop_set_slot', D, UI_P_MODE, 0), refresh, op('try_end'),
        op('else_try'), op('try_begin'), op('eq', 0, 1),
    ]
    for j in range(TREE_ROWS):
        event += [op('else_try'), *ov(j), op('troop_get_slot', L(5), D, UI_T_PAGE), op('val_mul', L(5), TREE_ROWS), op('val_add', L(5), j),
                  op('troop_set_slot', D, UI_P_TREE, L(5)), refresh]
    event += [op('else_try'), *ov(K_P_PAGE), *tree_page_next(L(5), L(6)), refresh,
              op('else_try'), *ov(K_P_PREV), *tree_page_prev(L(5)), refresh]
    for k in range(PRESETS):
        event += [op('else_try'), *ov(K_P_SLOT + k), op('troop_set_slot', D, UI_P_SLOT, k), refresh]
    event += [
        op('else_try'), *ov(K_P_SAVE), *used(L(5), L(2)),
        op('try_begin'), op('eq', L(5), 1), op('troop_set_slot', D, UI_P_MODE, 1), refresh,
        op('else_try'), *do_save(), op('try_end'),
        op('else_try'), *ov(K_P_LOAD),
        op('call_script', sid['pctf_p_load'], L(2), L(1)), op('assign', L(7), reg(0)),
        op('try_begin'), op('eq', L(7), P_OK), op('display_message', q['p_loaded']), refresh,
        op('else_try'), op('eq', L(7), P_E_EMPTY_SLOT), op('display_message', q['p_err1']),
        op('else_try'), op('eq', L(7), P_E_NOT_EMPTY), op('display_message', q['p_err2']),
        op('else_try'), op('display_message', q['p_err3']), op('try_end'),
        op('else_try'), *ov(K_P_DELETE), *used(L(5), L(2)),
        op('try_begin'), op('eq', L(5), 1), op('troop_set_slot', D, UI_P_MODE, 2), refresh,
        op('else_try'), op('display_message', q['p_err1']), op('try_end'),
        op('else_try'), *ov(K_P_BACK), op('start_presentation', tagged('prsnt', main_id)),
        op('try_end'),
        op('try_end'),
    ]
    return load, event


def build_settings(o, c, settings_id, main_id):
    """S60 설정. 위: 사용·트리 수·기본 모집 비용, 가운데: 공용 파일(목록·저장·불러오기·삭제·새 이름 저장·
    자동 동기화 대상), 아래: 전체 초기화. 되돌릴 수 없는 동작은 확인창을 거친다."""
    D, q, sid = c['data'], c['q'], c['sid']
    L = local
    lt = NEG | o['ge']

    def op(name, *args):
        return (o[name], *args)

    def place(ov, x, y):
        return [op('position_set_x', 1, x), op('position_set_y', 1, y), op('overlay_set_position', ov, 1)]

    def size(ov, s):
        return [op('position_set_x', 2, s), op('position_set_y', 2, s), op('overlay_set_size', ov, 2)]

    def text(label, x, y, s=None, flags=16):
        out = [op('create_text_overlay', L(16), q[label], flags), *place(L(16), x, y)]
        return out + (size(L(16), s) if s else [])

    def action(key, label, x, y):
        return [op('create_game_button_overlay', L(16), q[label]),
                op('troop_set_slot', D, SET_OV + key, L(16)), *place(L(16), x, y)]

    plane = c.get('mesh_plane', 0)

    def line(x, y, w, h):
        return [op('create_mesh_overlay', L(16), plane), op('overlay_set_color', L(16), 0x5A4630),
                op('overlay_set_alpha', L(16), 0x90), *place(L(16), x, y),
                op('position_set_x', 2, w * 50), op('position_set_y', 2, h * 50), op('overlay_set_size', L(16), 2)]

    def effective(dest):
        return [op('troop_get_slot', dest, D, SET_COST),
                op('try_begin'), op('eq', dest, 0), op('assign', dest, R_DEFAULT_COST),
                op('else_try'), op('eq', dest, -1), op('assign', dest, 0), op('try_end')]

    def fkey(slot):
        return [op('assign', reg(1), slot), op('str_store_string', X_KEY, q['xk_f'])]

    confirms = ((SET_M_RESET, 'set_confirm', 'set_reset_ok'), (SET_M_LOAD, 'x_confirm', 'x_load_ok'),
                (SET_M_SYNC, 'x_sync_confirm', 'x_sync_ok'), (SET_M_SAVE, 'x_save_confirm', 'x_save_ok'),
                (SET_M_DEL, 'x_del_confirm', 'x_del_ok'))
    load = [
        op('set_fixed_point_multiplier', 1000),
        *[op('troop_set_slot', D, SET_OV + k, -1) for k in range(SET_KEYS)],
        op('troop_get_slot', L(0), D, UI_SET_MODE),
        *text('set_title', 500, 705),
        op('try_begin'), op('gt', L(0), 0),       # 확인창: 실행·취소만
        op('troop_get_slot', L(1), D, X_SEL), op('val_sub', L(1), 1), op('call_script', sid['pctf_x_name'], L(1)),
        *[x for mode, msg, ok in confirms for x in (
            op('try_begin'), op('eq', L(0), mode), *text(msg, 500, 420), *action(K_SET_OK, ok, 340, 240), op('try_end'))],
        *action(K_SET_CANCEL, 'e_cancel', 660, 240),
        op('else_try'),
        # 기본 설정
        op('troop_get_slot', L(1), D, S_ENABLED),
        op('try_begin'), op('eq', L(1), 1), op('str_store_string', 1, q['set_on']),
        op('else_try'), op('str_store_string', 1, q['set_off']), op('try_end'),
        *effective(reg(1)), op('troop_get_slot', reg(2), D, S_TREES),
        *text('set_info', 500, 600),
        *action(K_SET_TOGGLE, 'set_toggle', 170, 535),
        *action(K_SET_TREE_DOWN, 'set_tree_down', 610, 535), *action(K_SET_TREE_UP, 'set_tree_up', 830, 535),
        *action(K_SET_DOWN100, 'set_down100', 170, 480), *action(K_SET_DOWN, 'set_down', 390, 480),
        *action(K_SET_UP, 'set_up', 610, 480), *action(K_SET_UP100, 'set_up100', 830, 480),
        *line(30, 447, 940, 2),
        # 공용 파일: 목록 파일(pctfindex)에서 자리별 이름을 읽어 목록을 만든다.
        *text('x_head', 500, 415, 950),
        op('dict_create', L(30)), op('dict_load_file_json', L(30), q['xk_index']),
        op('troop_get_slot', L(31), D, X_SEL), op('assign', L(32), 0), op('assign', L(33), -1),
        op('try_for_range', L(34), 0, X_FILES), *fkey(L(34)),
        op('try_begin'), op('dict_has_key', L(30), X_KEY),
        op('store_add', L(35), X_MAP, L(32)), op('troop_set_slot', D, L(35), L(34)),
        op('store_add', L(36), L(34), 1), op('try_begin'), op('eq', L(36), L(31)), op('assign', L(33), L(32)), op('try_end'),
        op('val_add', L(32), 1),
        op('try_end'),
        op('try_end'),
        op('try_begin'), op('gt', L(32), 0), (lt, L(33), 0),     # 고른 파일이 없으면 첫 파일
        op('assign', L(33), 0), op('troop_get_slot', L(36), D, X_MAP), op('val_add', L(36), 1),
        op('troop_set_slot', D, X_SEL, L(36)),
        op('try_end'),
        op('try_begin'), op('eq', L(32), 0), op('troop_set_slot', D, X_SEL, 0), op('try_end'),
        op('troop_get_slot', L(37), D, X_OFF),
        op('try_begin'), op('eq', L(37), 0),
        op('troop_get_slot', L(36), D, X_FILE), *fkey(L(36)),
        op('try_begin'), op('dict_has_key', L(30), X_KEY), op('dict_get_str', 2, L(30), X_KEY),
        op('else_try'), op('eq', L(36), 0), op('str_store_string', 2, q['x_dname0']),
        op('else_try'), op('store_add', reg(2), L(36), 1), op('str_store_string', 2, q['x_dname']),
        op('try_end'),
        *text('x_sync_on', 500, 358, 850),
        op('else_try'), *text('x_sync_off', 500, 370, 850),
        op('try_end'),
        op('try_begin'), op('gt', L(32), 0),
        op('create_combo_label_overlay', L(16)), op('troop_set_slot', D, SET_OV + K_SET_X_LIST, L(16)),
        *place(L(16), 330, 310),
        op('try_for_range', L(34), 0, L(32)),
        op('store_add', L(35), X_MAP, L(34)), op('troop_get_slot', L(35), D, L(35)), *fkey(L(35)),
        op('dict_get_str', X_VAL, L(30), X_KEY), op('overlay_add_item', L(16), X_VAL),
        op('try_end'),
        op('overlay_set_val', L(16), L(33)),
        op('assign', reg(1), L(32)), op('assign', reg(2), X_FILES), *text('x_count', 720, 315, 900),
        *action(K_SET_X_SAVE, 'x_save', 170, 255), *action(K_SET_X_LOAD, 'x_load', 390, 255),
        *action(K_SET_X_DEL, 'x_del', 830, 255),
        op('else_try'), *text('x_nofiles', 500, 315, 900),
        op('try_end'),
        op('try_begin'), op('eq', L(37), 0), *action(K_SET_X_TOGGLE, 'x_sync_btn_off', 610, 255),
        op('else_try'), op('gt', L(32), 0), *action(K_SET_X_TOGGLE, 'x_sync_btn_on', 610, 255),
        op('try_end'),
        op('dict_free', L(30)),
        *text('x_new_lbl', 40, 200, 900, 0),
        op('create_simple_text_box_overlay', L(16)), op('troop_set_slot', D, SET_OV + K_SET_X_NAME, L(16)),
        *place(L(16), 190, 188),
        op('str_store_troop_name', 1, c.get('x_name_buf', 0)), op('overlay_set_text', L(16), 1),
        *action(K_SET_X_NEW, 'x_new', 520, 195),
        *line(30, 150, 940, 2),
        *action(K_SET_RESET, 'set_reset', 170, 45),
        *action(K_SET_BACK, 'e_back', 890, 45),
        op('try_end'),
        op('presentation_set_duration', 999999),
    ]
    refresh = op('start_presentation', tagged('prsnt', settings_id))

    def ov(key):
        return [op('troop_get_slot', L(10), D, SET_OV + key), op('eq', L(0), L(10))]

    def cost(delta):
        return [*effective(L(2)), op('val_add', L(2), delta), op('val_max', L(2), 0),
                op('try_begin'), op('eq', L(2), 0), op('assign', L(2), -1), op('try_end'),
                op('troop_set_slot', D, SET_COST, L(2)), refresh]

    def need_sel(mode):
        return [op('try_begin'), (lt, L(5), 0), op('display_message', q['x_nosel']),
                op('else_try'), op('troop_set_slot', D, UI_SET_MODE, mode), refresh, op('try_end')]

    event = [
        op('store_trigger_param_1', L(0)), op('store_trigger_param_2', L(4)), op('troop_get_slot', L(1), D, UI_SET_MODE),
        op('troop_get_slot', L(5), D, X_SEL), op('val_sub', L(5), 1),       # 고른 파일 자리(-1 없음)
        op('try_begin'), op('gt', L(1), 0),
        op('try_begin'), *ov(K_SET_OK), op('troop_set_slot', D, UI_SET_MODE, 0),
        op('call_script', sid['pctf_x_name'], L(5)),
        op('try_begin'), op('eq', L(1), SET_M_RESET),
        op('call_script', sid['pctf_reset']), op('call_script', sid['pctf_validate']), op('display_message', q['reset_done']),
        op('else_try'), op('eq', L(1), SET_M_LOAD), op('call_script', sid['pctf_x_import'], L(5)),
        op('try_begin'), op('eq', reg(0), 1), op('display_message', q['x_loaded']),
        op('else_try'), op('display_message', q['x_nofile']), op('try_end'),
        op('else_try'), op('eq', L(1), SET_M_SYNC),
        op('troop_set_slot', D, X_FILE, L(5)), op('troop_set_slot', D, X_OFF, 0),
        op('call_script', sid['pctf_x_import'], L(5)),
        op('try_begin'), op('eq', reg(0), 1), op('display_message', q['x_sync_set']),
        op('else_try'), op('display_message', q['x_sync_set_new']), op('try_end'),
        op('else_try'), op('eq', L(1), SET_M_SAVE), op('call_script', sid['pctf_x_export'], L(5)),
        op('try_begin'), op('eq', reg(0), 1), op('display_message', q['x_saved']),
        op('else_try'), op('display_message', q['x_not_saved']), op('try_end'),
        op('else_try'), op('eq', L(1), SET_M_DEL), op('call_script', sid['pctf_x_delete'], L(5)),
        op('try_begin'), op('eq', reg(0), 1), op('display_message', q['x_deleted_sync']),
        op('else_try'), op('display_message', q['x_deleted']), op('try_end'),
        op('troop_set_slot', D, X_SEL, 0),
        op('try_end'),
        refresh,
        op('else_try'), *ov(K_SET_CANCEL), op('troop_set_slot', D, UI_SET_MODE, 0), refresh, op('try_end'),
        op('else_try'), op('try_begin'), *ov(K_SET_TOGGLE), op('call_script', sid['pctf_toggle']), refresh,
        op('else_try'), *ov(K_SET_X_TOGGLE), op('troop_get_slot', L(2), D, X_OFF),
        op('try_begin'), op('eq', L(2), 0), op('troop_set_slot', D, X_OFF, 1), op('display_message', q['x_sync_unset']), refresh,
        op('else_try'), *need_sel(SET_M_SYNC), op('try_end'),
        op('else_try'), *ov(K_SET_X_SAVE), *need_sel(SET_M_SAVE),
        op('else_try'), *ov(K_SET_X_LOAD), *need_sel(SET_M_LOAD),
        op('else_try'), *ov(K_SET_X_DEL), *need_sel(SET_M_DEL),
        op('else_try'), *ov(K_SET_X_LIST),
        op('store_add', L(6), X_MAP, L(4)), op('troop_get_slot', L(6), D, L(6)), op('val_add', L(6), 1),
        op('troop_set_slot', D, X_SEL, L(6)), refresh,
        op('else_try'), *ov(K_SET_X_NAME),     # 입력 중인 이름은 보관만(다시 그리면 입력이 끊긴다)
        op('str_store_string', 1, 0), op('troop_set_name', c.get('x_name_buf', 0), 1),
        op('else_try'), *ov(K_SET_X_NEW), op('call_script', sid['pctf_x_new']), op('assign', L(6), reg(0)),
        op('try_begin'), op('ge', L(6), 0),
        op('store_add', L(7), L(6), 1), op('troop_set_slot', D, X_SEL, L(7)),
        op('call_script', sid['pctf_x_name'], L(6)), op('display_message', q['x_saved']),
        op('str_store_string', 1, q['blank']), op('troop_set_name', c.get('x_name_buf', 0), 1), refresh,
        op('else_try'), op('eq', L(6), -1), op('assign', reg(1), X_FILES), op('display_message', q['x_full']),
        op('else_try'), op('eq', L(6), -2), op('display_message', q['x_noname']),
        op('else_try'), op('display_message', q['x_not_saved']),
        op('try_end'),
        op('else_try'), *ov(K_SET_DOWN), *cost(-10),
        op('else_try'), *ov(K_SET_UP), *cost(10),
        op('else_try'), *ov(K_SET_DOWN100), *cost(-100),
        op('else_try'), *ov(K_SET_UP100), *cost(100),
        op('else_try'), *ov(K_SET_RESET), op('troop_set_slot', D, UI_SET_MODE, SET_M_RESET), refresh,
        *[x for key, delta in ((K_SET_TREE_DOWN, -1), (K_SET_TREE_UP, 1)) for x in (
            op('else_try'), *ov(key), op('call_script', sid['pctf_t_count'], delta), op('assign', L(3), reg(0)),
            op('try_begin'), op('eq', L(3), 0), op('display_message', q['set_tree_done']),
            op('else_try'), op('eq', L(3), 1), op('display_message', q['set_tree_limit']),
            op('else_try'), op('display_message', q['set_tree_busy']), op('try_end'), refresh)],
        op('else_try'), *ov(K_SET_BACK), op('start_presentation', tagged('prsnt', main_id)),
        op('try_end'),
        op('try_end'),
    ]
    return load, event


def build_preview(o, c, preview_id, workshop_id):
    """S25 미리보기. 공방에서 고른 병종의 이름, 유형, 레벨, 능력치, 장비를 읽기 전용으로 보여 준다."""
    D, q, sid = c['data'], c['q'], c['sid']
    L = local

    def op(name, *args):
        return (o[name], *args)

    def place(ov, x, y):
        return [op('position_set_x', 1, x), op('position_set_y', 1, y), op('overlay_set_position', ov, 1)]

    def text(label, x, y):
        return [op('create_text_overlay', L(16), q[label], 16), *place(L(16), x, y)]

    load = [
        op('set_fixed_point_multiplier', 1000),
        op('call_script', sid['pctf_selected']), op('assign', L(0), reg(0)),
        op('store_add', L(1), L(0), c['pool']), op('str_store_troop_name', 1, L(1)),
        op('store_mul', L(2), L(0), PROFILE_STRIDE), op('val_add', L(2), PROFILE_BASE + F_TYPE), op('troop_get_slot', L(3), D, L(2)),
    ]
    for j in range(len(TYPE_NAMES)):
        load += [op('try_begin'), op('eq', L(3), j), op('str_store_string', 2, q[f'type{j}']), op('try_end')]
    load += [op('store_character_level', reg(1), L(1)), *text('v_title', 500, 705), *text('v_head', 500, 660)]
    for j in range(4):
        load.append(op('store_attribute_level', reg(1 + j), L(1), j))
    load += text('v_attr', 500, 610)
    for j in range(6):
        load.append(op('store_proficiency_level', reg(1 + j), L(1), j))
    load += text('v_prof', 500, 565)
    skills = [r[1] for r in STAT_ROWS if r[0] == 2]
    for j, idx in enumerate(skills):
        load.append(op('store_skill_level', reg(1 + j), idx, L(1)))
    load += text('v_skill', 500, 495)
    for ek in range(len(SLOT_NAMES)):
        y = 420 - ek * 36
        load += [op('str_store_string', 3, q[f'slotname{ek}']), op('str_store_string', 4, q['none']),
                 op('troop_get_inventory_slot', L(4), L(1), ek),
                 op('try_begin'), op('ge', L(4), 0), op('str_store_item_name', 4, L(4)), op('try_end'),
                 *text('v_item', 500, y)]
    load += [op('create_game_button_overlay', L(16), q['e_back']), op('troop_set_slot', D, V_OV, L(16)),
             *place(L(16), 890, 45), op('presentation_set_duration', 999999)]
    event = [op('store_trigger_param_1', L(0)), op('troop_get_slot', L(1), D, V_OV),
             op('try_begin'), op('eq', L(0), L(1)), op('start_presentation', tagged('prsnt', workshop_id)), op('try_end')]
    return load, event


def build_link_scripts(o, c):
    """파티 화면 승급 연결.
    pctf_up_target(Pool, 경로 0/1) -> reg0: 그 경로가 가리킬 Pool 번호(경로 1은 둘째 자식, 없으면 첫째), 자식이 없으면 -1
    pctf_up_names: 연결 병종 이름을 대상 병종 이름으로(대상이 없으면 안내 문구). 창이 열릴 때·로드 때 부른다.
    pctf_up_convert(파티): 파티의 연결 병종 스택을 실제 대상 Pool 병종으로 바꾼다(대상이 사라졌으면 원래 병종으로).
    """
    D, q, sid = c['data'], c['q'], c['sid']
    L = local
    lt = NEG | o['ge']
    first = c.get('up_first', 0)
    neq = NEG | o['eq']

    def op(name, *args):
        return (o[name], *args)

    target = [
        op('store_script_param', L(0), 1), op('store_script_param', L(1), 2),
        op('store_mul', L(2), L(0), G_NODE_STRIDE), op('val_add', L(2), G_NODE_BASE + N_CHILD),
        op('assign', reg(0), -1), op('assign', L(3), 0),
        op('try_for_range', L(4), 0, G_MAX_CHILDREN),
        op('store_add', L(5), L(2), L(4)), op('troop_get_slot', L(5), D, L(5)), op('gt', L(5), 0), op('val_sub', L(5), 1),
        op('try_begin'), op('eq', L(3), 0), op('assign', reg(0), L(5)),
        op('else_try'), op('eq', L(3), 1), op('eq', L(1), 1), op('assign', reg(0), L(5)),
        op('try_end'),
        op('val_add', L(3), 1),
        op('try_end'),
    ]
    names = [
        op('try_for_range', L(0), 0, POOL),
        op('try_for_range', L(1), 0, 2),
        op('call_script', sid['pctf_up_target'], L(0), L(1)),
        op('store_mul', L(2), L(0), 2), op('val_add', L(2), L(1)), op('val_add', L(2), first),
        op('try_begin'), op('ge', reg(0), 0), op('store_add', L(3), reg(0), c['pool']),
        op('str_store_troop_name', 1, L(3)), op('str_store_troop_name_plural', 2, L(3)),
        op('else_try'), op('str_store_string', 1, q['up_none']), op('str_store_string', 2, q['up_none']),
        op('try_end'),
        op('troop_set_name', L(2), 1), op('troop_set_plural_name', L(2), 2),
        op('try_end'),
        op('try_end'),
    ]
    convert = [     # 뒤 스택부터 본다(바꾸는 동안 스택 번호가 당겨져도 안전).
        op('store_script_param', L(0), 1),
        op('party_get_num_companion_stacks', L(1), L(0)),
        op('try_for_range', L(10), 0, L(1)),
        op('store_sub', L(2), L(1), L(10)), op('val_sub', L(2), 1),
        op('party_stack_get_troop_id', L(3), L(0), L(2)),
        op('ge', L(3), first), (lt, L(3), first + 2 * POOL),
        op('store_sub', L(4), L(3), first), op('store_div', L(5), L(4), 2), op('store_mod', L(6), L(4), 2),
        op('party_stack_get_size', L(7), L(0), L(2)),
        op('call_script', sid['pctf_up_target'], L(5), L(6)), op('assign', L(8), reg(0)),
        op('try_begin'), (lt, L(8), 0), op('assign', L(8), L(5)), op('try_end'),
        op('party_remove_members', L(0), L(3), L(7)),
        op('store_add', L(9), L(8), c['pool']), op('party_add_members', L(0), L(9), L(7)),
        op('try_end'),
    ]
    lv_apply = [    # (Pool) 목표 레벨까지 경험치를 넣는다. 한 번에 현재 레벨 x 100(레벨 사이 경험치보다 작아 건너뛰지 않음).
        op('store_script_param', L(0), 1), op('store_add', L(1), L(0), c['pool']),
        op('store_add', L(2), L(0), LV_BASE), op('troop_get_slot', L(3), D, L(2)),
        op('try_begin'), op('gt', L(3), 0),
        op('set_show_messages', 0),
        op('try_for_range', L(4), 0, 20000),
        op('store_character_level', L(5), L(1)),
        op('try_begin'), op('ge', L(5), L(3)), op('break_loop'), op('try_end'),
        op('store_mul', L(6), L(5), 100), op('add_xp_to_troop', L(6), L(1)),
        op('try_end'),
        op('set_show_messages', 1),
        op('try_end'),
    ]
    # (파티) 승급 대상이 없는 Pool 병종 스택의 승급 가능 수를 0으로(WSE2). 승급 가능 수는 경험치를 얻을 때 쌓이는 값이라
    # game_get_upgrade_xp를 바꿔도 이미 쌓인 수가 남아 파티 화면에 승급 버튼이 그려진다(2026-11-26 실측).
    hide = [
        op('store_script_param', L(0), 1),
        op('party_get_num_companion_stacks', L(1), L(0)),
        op('try_for_range', L(2), 0, L(1)),
        op('party_stack_get_troop_id', L(3), L(0), L(2)),
        op('ge', L(3), c['pool']), (lt, L(3), c['pool'] + POOL),
        op('store_sub', L(4), L(3), c['pool']),
        op('call_script', sid['pctf_up_target'], L(4), 0),
        (lt, reg(0), 0),
        op('party_stack_set_num_upgradeable', L(0), L(2), 0),
        op('try_end'),
    ]
    # 승급 대상 없는 Pool 병종을 파티 화면에서 승급 버튼 없이 보이게 한다(2026-11-26 사용자 지시).
    # 엔진에 병종의 승급 대상을 바꾸는 연산이 없어, 승급 대상이 비어 있는 쌍둥이 병종(trp_pctf_leaf_###)에 이름·장비·
    # 능력치·병과·레벨을 복사하고 내 부대 보기 창이 열릴 때 스택을 잠시 바꾼다. 지도 프레임마다 원래 병종으로 되돌린다.
    # 스택 위치(party_switch_stacks로 제자리), 부상병, 스택 경험치를 그대로 옮긴다.
    leaf = c.get('leaf_first', 0)
    one = leaf + POOL
    sync = [        # (Pool, 쌍둥이 병종) Pool 병종 -> 쌍둥이
        op('store_script_param', L(0), 1), op('store_add', L(1), L(0), c['pool']), op('store_script_param', L(2), 2),
        op('str_store_troop_name', 1, L(1)), op('str_store_troop_name_plural', 2, L(1)),
        op('troop_set_name', L(2), 1), op('troop_set_plural_name', L(2), 2),
        op('troop_get_class', L(3), L(1)), op('troop_set_class', L(2), L(3)),
        op('try_for_range', L(4), 0, 4), op('store_attribute_level', L(5), L(1), L(4)), op('troop_set_attribute', L(2), L(4), L(5)), op('try_end'),
        op('try_for_range', L(4), 0, 7), op('store_proficiency_level', L(5), L(1), L(4)), op('troop_set_proficiency', L(2), L(4), L(5)), op('try_end'),
        op('try_for_range', L(4), 0, c.get('skills', LEAF_SKILLS)), op('store_skill_level', L(5), L(4), L(1)),
        op('troop_set_skill', L(2), L(4), L(5)), op('try_end'),
        op('troop_get_inventory_capacity', L(6), L(1)),
        op('try_for_range', L(4), 0, L(6)),
        op('troop_get_inventory_slot', L(5), L(1), L(4)), op('troop_set_inventory_slot', L(2), L(4), L(5)),
        op('try_begin'), op('ge', L(5), 0), op('troop_get_inventory_slot_modifier', L(7), L(1), L(4)),
        op('troop_set_inventory_slot_modifier', L(2), L(4), L(7)), op('try_end'),
        op('try_end'),
        op('store_character_level', L(8), L(1)),
        op('set_show_messages', 0),
        op('try_for_range', L(4), 0, 20000),
        op('store_character_level', L(9), L(2)),
        op('try_begin'), op('ge', L(9), L(8)), op('break_loop'), op('try_end'),
        op('store_mul', L(10), L(9), 100), op('add_xp_to_troop', L(10), L(2)),
        op('try_end'),
        op('set_show_messages', 1),
    ]

    def swap(to_twin):
        # (파티) 켜기: 자식 0개 Pool 스택 -> leaf, 1개 -> one. 끄기: 두 쌍둥이 구간 -> Pool.
        # 뒤 스택부터 본다: 바꾼 스택은 제자리로 옮기고, 같은 병종 스택에 합쳐지면(스택 수 감소) 뒤쪽만 당겨지므로 안전하다.
        body = [
            op('store_script_param', L(0), 1),
            op('party_get_num_companion_stacks', L(1), L(0)),
            op('try_for_range_backwards', L(2), 0, L(1)),
            op('party_stack_get_troop_id', L(3), L(0), L(2)),
        ]
        if to_twin:
            body += [op('ge', L(3), c['pool']), (lt, L(3), c['pool'] + POOL), op('store_sub', L(4), L(3), c['pool']),
                     op('call_script', sid['pctf_up_target'], L(4), 0), op('assign', L(12), reg(0)), op('assign', L(13), -1),
                     op('try_begin'), (lt, L(12), 0), op('assign', L(13), leaf),
                     op('else_try'), op('call_script', sid['pctf_up_target'], L(4), 1), op('eq', reg(0), L(12)),
                     op('assign', L(13), one),
                     op('try_end'),
                     op('ge', L(13), 0), op('store_add', L(8), L(4), L(13)),
                     op('call_script', sid['pctf_leaf_sync'], L(4), L(8))]
        else:
            body += [op('ge', L(3), leaf), (lt, L(3), leaf + 2 * POOL), op('store_sub', L(4), L(3), leaf),
                     op('val_mod', L(4), POOL), op('store_add', L(8), L(4), c['pool']),
                     # 파티 화면에서 쌍둥이의 병과를 바꿨으면 원래 병종에 옮기고 직접 고른 병과로 기억한다.
                     op('troop_get_class', L(16), L(3)), op('troop_get_class', L(17), L(8)),
                     op('try_begin'), (neq, L(16), L(17)), op('troop_set_class', L(8), L(16)),
                     op('store_add', L(17), L(4), CLS_BASE), op('store_add', L(18), L(16), 1),
                     op('troop_set_slot', D, L(17), L(18)), op('try_end')]
        body += [
            op('party_stack_get_size', L(5), L(0), L(2)), op('party_stack_get_num_wounded', L(6), L(0), L(2)),
            op('party_stack_get_experience', L(7), L(0), L(2)), op('party_stack_get_num_upgradeable', L(14), L(0), L(2)),
            op('party_get_num_companion_stacks', L(15), L(0)),
            op('party_remove_members', L(0), L(3), L(5)), op('party_add_members', L(0), L(8), L(5)),
            op('try_begin'), op('gt', L(6), 0), op('party_wound_members', L(0), L(8), L(6)), op('try_end'),
            op('party_get_num_companion_stacks', L(9), L(0)),
            op('try_begin'), op('eq', L(9), L(15)),         # 새 스택(맨 뒤)이면 제자리로, 경험치·승급 가능 수 복원
            op('val_sub', L(9), 1),
            op('try_for_range_backwards', L(10), L(2), L(9)), op('store_add', L(11), L(10), 1),
            op('party_switch_stacks', L(0), L(10), L(11)), op('try_end'),
            op('try_begin'), op('gt', L(7), 0), op('set_show_messages', 0),
            op('party_add_xp_to_stack', L(0), L(2), L(7)), op('set_show_messages', 1), op('try_end'),
            # 엔진이 경험치를 더하며 다시 센 승급 가능 수 대신 원래 값을 그대로 둔다(2026-11-26 실측: 다시 세면 0이 됨)
            op('party_stack_set_num_upgradeable', L(0), L(2), L(14)),
            op('try_end'),
            op('try_end'),
        ]
        return body

    def cls_expected(p, out, t1, t2):
        """Pool 번호 p의 병과 -> out: 직접 고른 병과(CLS 칸 - 1), 없으면 PCTF 유형에 따른 병과"""
        body = [op('store_add', t1, p, CLS_BASE), op('troop_get_slot', out, D, t1),
                op('try_begin'), op('gt', out, 0), (NEG | o['gt'], out, CLS_MAX), op('val_sub', out, 1),
                op('else_try'),
                op('store_mul', t1, p, PROFILE_STRIDE), op('val_add', t1, PROFILE_BASE + F_TYPE),
                op('troop_get_slot', t2, D, t1), op('assign', out, 0)]
        for t, k in enumerate(TYPE_CLASS):
            if k:
                body += [op('try_begin'), op('eq', t2, t), op('assign', out, k), op('try_end')]
        return body + [op('try_end')]

    cls_apply = [   # (Pool) 병과를 정한다.
        op('store_script_param', L(0), 1), op('store_add', L(1), L(0), c['pool']),
        *cls_expected(L(0), L(3), L(4), L(5)), op('troop_set_class', L(1), L(3)),
    ]
    # 내 부대 보기 창을 닫은 뒤 한 번: 파티 화면에서 Pool 병종(쌍둥이 아닌 것)의 병과를 바꿨으면 직접 고른 병과로 기억한다.
    cls_record = [
        op('try_begin'), op('troop_get_slot', L(20), D, LEAF_VIEW), op('eq', L(20), 1),
        op('try_for_range', L(21), 0, POOL), op('store_add', L(22), L(21), c['pool']),
        *cls_expected(L(21), L(23), L(24), L(25)), op('troop_get_class', L(26), L(22)),
        (neq, L(26), L(23)), op('store_add', L(24), L(21), CLS_BASE), op('store_add', L(25), L(26), 1),
        op('troop_set_slot', D, L(24), L(25)),
        op('try_end'),
        op('try_end'),
    ]

    return {'pctf_up_target': target, 'pctf_up_names': names, 'pctf_up_convert': convert, 'pctf_lv_apply': lv_apply,
            'pctf_up_hide': hide, 'pctf_leaf_sync': sync,
            'pctf_leaf_on': swap(True), 'pctf_leaf_off': swap(False) + cls_record, 'pctf_cls_apply': cls_apply}


def build_equip_scripts(o, c, ench_auto):
    """한 화면 장비 편집기 스크립트.
    pctf_q_match(아이템, 검색 여부) -> reg0: 선택한 착용 칸(무기 칸은 무기 분류)에 맞고 목록 제외가 아니며 검색어(s9)를 포함
    pctf_q_count -> reg0: 후보 수(X_TOTAL에도), 쪽 범위 보정
    pctf_q_pick(아이템) -> reg0: 강화 등급(UI_EQ_IMOD)에 따른 접두사(지원 안 하면 0)
    pctf_q_real(Pool): 기본 장비 상태(F_EQUIP_SET 0)면 지금 입은 장비를 장비 값으로 옮겨 편집할 수 있게 한다."""
    D, sid = c['data'], c['sid']
    L = local
    lt = NEG | o['ge']

    def op(name, *args):
        return (o[name], *args)

    match = [op('store_script_param', L(0), 1), op('store_script_param', L(5), 2), op('assign', reg(0), 0),
             op('try_begin'),
             op('item_get_type', L(2), L(0)), op('troop_get_slot', L(1), D, X_SLOT), op('assign', L(3), 0),
             op('try_begin'), (lt, L(1), 4), op('troop_get_slot', L(4), D, X_WGRP)]
    for g in range(WEAPON_GROUPS):
        for t in EQ_GROUPS[g][1]:
            match += [op('try_begin'), op('eq', L(4), g), op('eq', L(2), t), op('assign', L(3), 1), op('try_end')]
    match += [op('else_try')]
    for ek, t in ARMOR_SLOT_TYPE.items():
        match += [op('try_begin'), op('eq', L(1), ek), op('eq', L(2), t), op('assign', L(3), 1), op('try_end')]
    match += [op('try_end'), op('eq', L(3), 1),
              op('call_script', c['sid']['pctf_item_allowed'], L(0), L(2)), op('assign', L(6), reg(0)), op('assign', reg(0), 0),
              op('eq', L(6), 1),
              op('try_begin'), op('eq', L(5), 1), op('str_store_item_name', 8, L(0)), (NEG | o['str_contains'], 8, 9, 1),
              op('assign', L(3), 0), op('try_end'),
              op('eq', L(3), 1), op('assign', reg(0), 1),
              op('try_end')]
    load_query = [op('assign', L(9), 0), op('try_begin'), op('troop_slot_eq', D, X_HASQ, 1), (NEG | o['str_is_empty'], QX),
                  op('str_store_string', 9, QX), op('assign', L(9), 1), op('try_end')]
    count = load_query + [
        op('assign', L(0), 0),
        op('try_for_range', L(2), 1, c['item_count']),
        op('call_script', sid['pctf_q_match'], L(2), L(9)),
        op('try_begin'), op('eq', reg(0), 1), op('val_add', L(0), 1), op('try_end'),
        op('try_end'),
        op('troop_set_slot', D, X_TOTAL, L(0)),
        op('store_add', L(1), L(0), X_PER - 1), op('val_div', L(1), X_PER), op('val_sub', L(1), 1), op('val_max', L(1), 0),
        op('troop_get_slot', L(3), D, X_PAGE), op('val_min', L(3), L(1)), op('val_max', L(3), 0), op('troop_set_slot', D, X_PAGE, L(3)),
        op('assign', reg(0), L(0))]
    pick = [op('store_script_param', L(7), 1), op('troop_get_slot', L(10), D, UI_EQ_IMOD), op('assign', L(11), 0),
            op('try_begin'), op('eq', L(10), -1), *ench_auto,
            op('else_try'), op('gt', L(10), 0), op('item_has_modifier', L(7), L(10)), op('assign', L(11), L(10)),
            op('try_end'), op('assign', reg(0), L(11))]
    real = [op('store_script_param', L(0), 1),
            op('store_mul', L(1), L(0), PROFILE_STRIDE), op('val_add', L(1), PROFILE_BASE),
            op('store_add', L(3), L(1), F_EQUIP_SET), op('troop_get_slot', L(2), D, L(3)),
            op('try_begin'), op('eq', L(2), 0),
            op('store_add', L(4), L(0), c['pool']),
            op('try_for_range', L(5), 0, len(SLOT_NAMES)),
            op('troop_get_inventory_slot', L(6), L(4), L(5)), op('assign', L(7), 0),
            op('try_begin'), op('ge', L(6), 0), op('troop_get_inventory_slot_modifier', L(8), L(4), L(5)),
            op('store_add', L(7), L(6), 1), op('val_mul', L(8), IMOD_MUL), op('val_add', L(7), L(8)), op('try_end'),
            op('store_add', L(9), L(5), F_EQUIP), op('val_add', L(9), L(1)), op('troop_set_slot', D, L(9), L(7)),
            op('try_end'),
            op('store_add', L(3), L(1), F_EQUIP_SET), op('troop_set_slot', D, L(3), 1),
            op('try_end')]
    return {'pctf_q_match': match, 'pctf_q_count': count, 'pctf_q_pick': pick, 'pctf_q_real': real}


def build_equip_editor(o, c, eq_id, workshop_id):
    """S23 한 화면 장비 편집기(2026-11-25 재구성). 게임 장비 화면·메뉴 왕복 없이 칸 선택 -> 후보 클릭으로 입힌다.
    왼쪽: 착용 칸 9개(아이콘), 가운데: 칸에 맞는 후보 격자(무기 칸은 분류 콤보)·강화 등급·이름 검색·쪽,
    오른쪽: 선택한 칸의 장비(접두사 이름·큰 아이콘·이 장비 강화 콤보·벗기기). 바꾼 내용은 바로 병종에 적용하고,
    취소는 공방 버튼이 보관한 장비(pctf_eq_begin)로 되돌린다. 반환: (load, run, event, hover)."""
    D, q, sid = c['data'], c['q'], c['sid']
    L = local
    lt = NEG | o['ge']
    cell, plane = c['mesh_slot'], c['mesh_plane']

    def op(name, *args):
        return (o[name], *args)

    def place(ov, x, y):
        return [op('position_set_x', 1, x), op('position_set_y', 1, y), op('overlay_set_position', ov, 1)]

    def size(ov, v):
        return [op('position_set_x', 2, v), op('position_set_y', 2, v), op('overlay_set_size', ov, 2)]

    def text(label, x, y, flags=16, sz=None, color=None):
        out = [op('create_text_overlay', L(19), q[label], flags)]
        if sz:
            out += size(L(19), sz)
        out += place(L(19), x, y)
        if color is not None:
            out.append(op('overlay_set_color', L(19), color))
        return out

    def keep(k, ov):
        return op('troop_set_slot', D, XK + k, ov)

    def button(label, k, x, y):
        return [op('create_game_button_overlay', L(19), q[label]), keep(k, L(19)), *place(L(19), x, y)]

    def plane_at(xv, yv, dx, dy, w, h, color, alpha=None):
        out = [op('create_mesh_overlay', L(19), plane), op('overlay_set_color', L(19), color)]
        if alpha is not None:
            out.append(op('overlay_set_alpha', L(19), alpha))
        out += [op('store_add', L(17), xv, dx), op('store_add', L(18), yv, dy), op('position_set_x', 1, L(17)),
                op('position_set_y', 1, L(18)), op('overlay_set_position', L(19), 1),
                op('position_set_x', 2, w * 50), op('position_set_y', 2, h * 50), op('overlay_set_size', L(19), 2)]
        return out

    def frame(xv, yv):
        gold = 0xFFE0B040
        # 착용 칸(mesh_inv_slot x0.85)은 화면에서 약 84x84 단위
        return (plane_at(xv, yv, 0, 0, 84, 84, gold, 0x50) + plane_at(xv, yv, 0, 0, 84, 3, gold) +
                plane_at(xv, yv, 0, 81, 84, 3, gold) + plane_at(xv, yv, 0, 0, 3, 84, gold) + plane_at(xv, yv, 81, 0, 3, 84, gold))

    def prefix(imod):
        out = [op('try_begin'), op('gt', imod, 0)]
        for i in range(1, IM.N_IMODS):
            out += [op('try_begin'), op('eq', imod, i), op('str_store_string', 4, q[f'x_pre{i}']), op('try_end')]
        return out + [op('str_store_string', 1, q['x_prename']), op('try_end')]

    def slot_name(dst, ek_var):
        out = [op('str_store_string', dst, q['slotname0'])]
        for j in range(1, len(SLOT_NAMES)):
            out += [op('try_begin'), op('eq', ek_var, j), op('str_store_string', dst, q[f'slotname{j}']), op('try_end')]
        return out

    load_query = [op('assign', L(9), 0), op('try_begin'), op('troop_slot_eq', D, X_HASQ, 1), (NEG | o['str_is_empty'], QX),
                  op('str_store_string', 9, QX), op('assign', L(9), 1), op('try_end')]
    # 착용 칸 배치(칸 왼쪽 아래): 2열 x 5행
    # 줄 간격 105: 칸 84 + 이름표(y+86, 높이 약 14) + 여백
    SLOT_POS = [(25, 555), (115, 555), (25, 450), (115, 450), (25, 345), (115, 345), (25, 240), (115, 240), (25, 135)]
    load = [op('set_fixed_point_multiplier', 1000), op('presentation_set_duration', 999999), op('close_item_details'),
            op('call_script', sid['pctf_selected']), op('assign', L(0), reg(0)), op('store_add', L(1), L(0), c['pool']),
            op('str_store_troop_name', 1, L(1)), *text('x_title', 30, 668, flags=0, sz=1050),
            *button('x_default', XK_DEFAULT, 560, 700), *button('x_cancel', XK_CANCEL, 720, 700),
            *button('x_apply', XK_APPLY, 880, 700),
            op('troop_get_slot', L(2), D, X_SLOT)]
    for ek, (x, y) in enumerate(SLOT_POS):
        load += [op('create_image_button_overlay', L(19), cell, cell), *size(L(19), 850), *place(L(19), x, y),
                 op('troop_set_slot', D, X_SOV + ek, L(19)),
                 op('str_store_string', 5, q[f'slotname{ek}']), *text('x_slot_label', x + 42, y + 86, sz=700),
                 op('try_begin'), op('eq', L(2), ek), op('assign', L(15), x), op('assign', L(16), y), *frame(L(15), L(16)), op('try_end'),
                 op('troop_set_slot', D, X_SMS + ek, -1),
                 op('troop_get_inventory_slot', L(3), L(1), ek),
                 op('try_begin'), op('ge', L(3), 0), op('create_mesh_overlay_with_item_id', L(19), L(3)), *size(L(19), 680),
                 *place(L(19), x + 40, y + 42), op('troop_set_slot', D, X_SMS + ek, L(19)), op('try_end')]
    # 가운데 머리: 후보 종류·무기 분류·강화 등급·검색
    load += [op('troop_set_slot', D, XK + XK_WGRP, -1),
             op('try_begin'), (lt, L(2), 4), *text('x_cand_w', 215, 650, flags=0, sz=900),
             op('create_combo_label_overlay', L(19)), keep(XK_WGRP, L(19)), *place(L(19), 560, 647)]
    load += [op('overlay_add_item', L(19), q[f'eq_group{g}']) for g in range(WEAPON_GROUPS)]
    load += [op('troop_get_slot', L(4), D, X_WGRP), op('overlay_set_val', L(19), L(4)),
             op('else_try'), *slot_name(2, L(2)), *text('x_cand', 215, 650, flags=0, sz=900), op('try_end'),
             *text('x_ench', 215, 605, flags=0, sz=900),
             op('create_combo_label_overlay', L(19)), keep(XK_ENCH, L(19)), *place(L(19), 470, 602)]
    load += [op('overlay_add_item', L(19), q[f'ench_s{j}']) for j in range(len(ENCHANTS))]
    load += [op('troop_get_slot', L(4), D, UI_EQ_IMOD), op('assign', L(5), 0)]
    for j, (_, im) in enumerate(ENCHANTS):
        if j:
            load += [op('try_begin'), op('eq', L(4), im), op('assign', L(5), j), op('try_end')]
    load += [op('overlay_set_val', L(19), L(5)),
             op('create_simple_text_box_overlay', L(19)), keep(XK_BOX, L(19)), *place(L(19), 215, 540),
             op('str_clear', 9), *load_query, op('overlay_set_text', L(19), 9),
             *button('x_find', XK_FIND, 500, 545), *button('x_clear', XK_CLEAR, 655, 545)]
    # 후보 격자
    load += [op('call_script', sid['pctf_q_count']), op('assign', L(20), reg(0)),
             op('troop_get_slot', L(21), D, X_PAGE), op('store_add', L(22), L(20), X_PER - 1), op('val_div', L(22), X_PER),
             op('val_max', L(22), 1), op('troop_set_slot', D, X_CELLS, 0),
             op('try_begin'), op('eq', L(20), 0), *text('x_none', 425, 300),
             op('else_try'), *load_query,
             op('store_mul', L(6), L(21), X_PER), op('store_add', L(7), L(6), X_PER),
             op('assign', L(10), 0), op('assign', L(12), 0),
             op('try_for_range', L(11), 1, c['item_count']),
             op('call_script', sid['pctf_q_match'], L(11), L(9)),
             op('try_begin'), op('eq', reg(0), 1),
             op('try_begin'), op('ge', L(10), L(6)), (lt, L(10), L(7)),
             op('store_div', L(13), L(12), X_COLS), op('store_mod', L(14), L(12), X_COLS),
             op('store_mul', L(15), L(14), 84), op('val_add', L(15), 215),
             op('store_mul', L(16), L(13), 80), op('store_sub', L(16), 440, L(16)),
             op('create_image_button_overlay', L(19), cell, cell), *size(L(19), 850),
             op('position_set_x', 1, L(15)), op('position_set_y', 1, L(16)), op('overlay_set_position', L(19), 1),
             op('store_add', L(17), L(12), X_COV), op('troop_set_slot', D, L(17), L(19)),
             op('create_mesh_overlay_with_item_id', L(19), L(11)), *size(L(19), 680),
             op('val_add', L(15), 40), op('val_add', L(16), 40),
             op('position_set_x', 1, L(15)), op('position_set_y', 1, L(16)), op('overlay_set_position', L(19), 1),
             op('store_add', L(17), L(12), X_CMS), op('troop_set_slot', D, L(17), L(19)),
             op('store_add', L(17), L(12), X_CIT), op('troop_set_slot', D, L(17), L(11)),
             op('val_add', L(12), 1),
             op('try_end'),
             op('val_add', L(10), 1),
             op('try_end'),
             op('try_end'),
             op('troop_set_slot', D, X_CELLS, L(12)),
             op('try_end'),
             op('troop_set_slot', D, XK + XK_PREV, -1), op('troop_set_slot', D, XK + XK_NEXT, -1),
             op('try_begin'), op('gt', L(21), 0), *button('x_prev', XK_PREV, 290, 42), op('try_end'),
             op('assign', reg(3), L(20)), op('store_add', reg(4), L(21), 1), op('assign', reg(5), L(22)),
             *text('x_page', 430, 52, sz=850),
             op('try_begin'), op('store_add', L(23), L(21), 1), (lt, L(23), L(22)), *button('x_next', XK_NEXT, 570, 42), op('try_end')]
    # 오른쪽: 선택한 칸
    load += [*slot_name(3, L(2)), *text('x_sel', 815, 655, sz=950),
             op('troop_set_slot', D, XK + XK_BIG, -1), op('troop_set_slot', D, XK + XK_SIMOD, -1), op('troop_set_slot', D, XK + XK_STRIP, -1),
             op('troop_get_inventory_slot', L(30), L(1), L(2)),
             op('try_begin'), op('ge', L(30), 0),
             op('troop_get_inventory_slot_modifier', L(31), L(1), L(2)),
             op('str_store_item_name', 1, L(30)), *prefix(L(31)), *text('x_name', 815, 615, sz=950, color=0xFFB01010),
             op('create_mesh_overlay_with_item_id', L(19), L(30)), *size(L(19), 1200), *place(L(19), 815, 530), keep(XK_BIG, L(19)),
             op('create_combo_label_overlay', L(19)), keep(XK_SIMOD, L(19)), *place(L(19), 815, 445),
             op('assign', L(32), 0), op('assign', L(33), 0)]
    for i in IM.SHOP_ORDER:
        load += [op('try_begin')] + ([] if i == 0 else [op('item_has_modifier', L(30), i)]) + [
            op('overlay_add_item', L(19), q[f'x_im{i}']), op('store_add', L(34), L(32), X_IMAP), op('troop_set_slot', D, L(34), i),
            op('try_begin'), op('eq', L(31), i), op('assign', L(33), L(32)), op('try_end'), op('val_add', L(32), 1), op('try_end')]
    load += [op('overlay_set_val', L(19), L(33)), *text('x_imod_hint', 815, 412, sz=700),
             *button('x_strip', XK_STRIP, 815, 360),
             op('else_try'), *text('x_empty', 815, 540, sz=900),
             op('try_end'),
             *text('x_help', 815, 250, sz=700)]

    reload_ = [op('close_item_details'), op('start_presentation', tagged('prsnt', eq_id))]
    back = [op('close_item_details'), op('start_presentation', tagged('prsnt', workshop_id))]
    apply_ = [op('call_script', sid['pctf_eq_end'])] + back
    run = [op('try_begin'), op('key_clicked', 1), *apply_, op('try_end')]

    def is_key(k):
        return [op('troop_get_slot', L(2), D, XK + k), op('eq', L(0), L(2))]

    def set_field_imod(item_plus1, imod_var):
        """L(3) = 장비 값(item+1 + 접두사 x MUL)을 선택 칸에 쓰고 입힌다. 기본 장비 상태면 먼저 값으로 옮긴다."""
        return [op('call_script', sid['pctf_q_real'], L(5)),
                op('troop_get_slot', L(4), D, X_SLOT), op('store_mul', L(8), L(5), PROFILE_STRIDE),
                op('val_add', L(8), PROFILE_BASE + F_EQUIP), op('val_add', L(8), L(4)),
                op('store_mul', L(3), imod_var, IMOD_MUL), op('val_add', L(3), item_plus1),
                op('troop_set_slot', D, L(8), L(3)),
                op('call_script', sid['pctf_apply_equipment'], L(5))]

    event = [op('store_trigger_param_1', L(0)), op('store_trigger_param_2', L(1)),
             op('call_script', sid['pctf_selected']), op('assign', L(5), reg(0)),
             op('try_begin'), *is_key(XK_APPLY), *apply_,
             op('else_try'), *is_key(XK_CANCEL), op('call_script', sid['pctf_eq_cancel']), *back,
             op('else_try'), *is_key(XK_DEFAULT), op('call_script', sid['pctf_default_equipment'], L(5)), *reload_,
             op('else_try'), *is_key(XK_PREV), op('troop_get_slot', L(3), D, X_PAGE), op('val_sub', L(3), 1), op('val_max', L(3), 0),
             op('troop_set_slot', D, X_PAGE, L(3)), *reload_,
             op('else_try'), *is_key(XK_NEXT), op('troop_get_slot', L(3), D, X_PAGE), op('val_add', L(3), 1),
             op('troop_set_slot', D, X_PAGE, L(3)), *reload_,
             op('else_try'), *is_key(XK_FIND), op('troop_set_slot', D, X_PAGE, 0), *reload_,
             op('else_try'), *is_key(XK_CLEAR), op('str_clear', QX), op('troop_set_slot', D, X_HASQ, 0),
             op('troop_set_slot', D, X_PAGE, 0), *reload_,
             op('else_try'), *is_key(XK_BOX), op('str_store_string', QX, 0), op('troop_set_slot', D, X_HASQ, 1),
             op('try_begin'), op('str_is_empty', 0), op('troop_set_slot', D, X_HASQ, 0), op('try_end'),
             op('else_try'), *is_key(XK_WGRP), op('troop_set_slot', D, X_WGRP, L(1)), op('troop_set_slot', D, X_PAGE, 0), *reload_,
             op('else_try'), *is_key(XK_ENCH)]
    for j, (_, im) in enumerate(ENCHANTS):
        event += [op('try_begin'), op('eq', L(1), j), op('troop_set_slot', D, UI_EQ_IMOD, im), op('try_end')]
    event += [*reload_,
              op('else_try'), *is_key(XK_STRIP), op('assign', L(6), 0), op('assign', L(7), 0), *set_field_imod(L(6), L(7)), *reload_,
              op('else_try'), *is_key(XK_SIMOD),
              op('store_add', L(7), L(1), X_IMAP), op('troop_get_slot', L(7), D, L(7)),     # 고른 접두사
              op('store_add', L(9), L(5), c['pool']), op('troop_get_slot', L(4), D, X_SLOT),
              op('troop_get_inventory_slot', L(6), L(9), L(4)), op('val_add', L(6), 1),
              *set_field_imod(L(6), L(7)), *reload_,
              op('else_try'),
              op('assign', L(10), 0),
              op('try_for_range', L(11), 0, len(SLOT_NAMES)),
              op('store_add', L(12), L(11), X_SOV), op('troop_slot_eq', D, L(12), L(0)),
              op('troop_set_slot', D, X_SLOT, L(11)), op('troop_set_slot', D, X_PAGE, 0), op('assign', L(10), 1),
              op('try_end'),
              op('try_begin'), op('eq', L(10), 1), *reload_,
              op('else_try'),
              op('troop_get_slot', L(13), D, X_CELLS),
              op('try_for_range', L(11), 0, L(13)),
              op('store_add', L(12), L(11), X_COV), op('troop_slot_eq', D, L(12), L(0)),
              op('store_add', L(12), L(11), X_CIT), op('troop_get_slot', L(14), D, L(12)),
              op('assign', L(10), 2),
              op('try_end'),
              op('eq', L(10), 2),
              op('call_script', sid['pctf_q_pick'], L(14)), op('assign', L(7), reg(0)),
              op('store_add', L(6), L(14), 1), *set_field_imod(L(6), L(7)), *reload_,
              op('try_end'),
              op('try_end')]

    hover = [op('store_trigger_param_1', L(0)), op('store_trigger_param_2', L(1)),
             op('try_begin'), op('eq', L(1), 1), op('close_item_details'),
             op('else_try'),
             op('call_script', sid['pctf_selected']), op('store_add', L(5), reg(0), c['pool']),
             op('assign', L(7), -1), op('assign', L(8), 0),
             op('try_begin'), op('troop_get_slot', L(2), D, XK + XK_BIG), op('eq', L(0), L(2)),
             op('troop_get_slot', L(4), D, X_SLOT),
             op('troop_get_inventory_slot', L(7), L(5), L(4)), op('troop_get_inventory_slot_modifier', L(8), L(5), L(4)),
             op('try_end'),
             op('try_for_range', L(11), 0, len(SLOT_NAMES)),
             op('assign', L(12), 0),
             op('store_add', L(13), L(11), X_SOV), op('try_begin'), op('troop_slot_eq', D, L(13), L(0)), op('assign', L(12), 1), op('try_end'),
             op('store_add', L(13), L(11), X_SMS), op('try_begin'), op('troop_slot_eq', D, L(13), L(0)), op('assign', L(12), 1), op('try_end'),
             op('eq', L(12), 1),
             op('troop_get_inventory_slot', L(7), L(5), L(11)), op('troop_get_inventory_slot_modifier', L(8), L(5), L(11)),
             op('try_end'),
             op('troop_get_slot', L(14), D, X_CELLS),
             op('try_for_range', L(11), 0, L(14)),
             op('assign', L(12), 0),
             op('store_add', L(13), L(11), X_COV), op('try_begin'), op('troop_slot_eq', D, L(13), L(0)), op('assign', L(12), 1), op('try_end'),
             op('store_add', L(13), L(11), X_CMS), op('try_begin'), op('troop_slot_eq', D, L(13), L(0)), op('assign', L(12), 1), op('try_end'),
             op('eq', L(12), 1),
             op('store_add', L(13), L(11), X_CIT), op('troop_get_slot', L(7), D, L(13)),
             op('call_script', sid['pctf_q_pick'], L(7)), op('assign', L(8), reg(0)),
             op('try_end'),
             op('try_begin'), op('ge', L(7), 0), op('overlay_get_position', 0, L(0)),
             op('show_item_details_with_modifier', L(7), L(8), 0, 100), op('try_end'),
             op('try_end')]
    return load, run, event, hover


def excluded_ranges(item_names):
    """튜토리얼·연습용 아이템의 연속 구간 [시작, 끝)을 돌려준다."""
    out = []
    for i, name in enumerate(item_names):
        if 'tutorial' in name or 'practice' in name:
            if out and out[-1][1] == i:
                out[-1][1] = i + 1
            else:
                out.append([i, i + 1])
    return [tuple(x) for x in out]


def patch(d):
    names = load_names(d)
    if any('pctf' in n for k in ('trp', 'script', 'menu', 'prsnt', 'qstr') for n in names[k]):
        raise SystemExit('이미 PCTF가 적용된 입력이다. PCTF 미적용 백업에서 다시 실행할 것.')
    if 'wse_savegame_loaded' in names['script']:
        raise SystemExit('wse_savegame_loaded가 이미 있다. 기존 스크립트와 병합이 필요하다.')
    check_slot_ranges()
    o = load_opcodes()
    o.update(WSE_JSON)
    need = ('item_has_modifier troop_get_inventory_slot_modifier troop_set_inventory_slot_modifier '
            'create_image_button_overlay create_mesh_overlay create_mesh_overlay_with_item_id overlay_set_size '
            'overlay_set_color overlay_set_alpha overlay_get_position show_item_details_with_modifier close_item_details '
            'troop_slot_eq str_clear key_clicked '
            'assign eq ge gt try_begin try_end else_try try_for_range call_script store_script_param val_add '
            'val_sub val_mul store_add store_sub store_mul store_div store_mod troop_get_slot troop_set_slot '
            'troop_get_upgrade_troop troop_get_inventory_slot troop_set_name troop_set_plural_name '
            'troop_clear_inventory troop_add_item troop_equip_items party_add_members display_message '
            'jump_to_menu str_store_string str_store_troop_name str_store_troop_name_plural '
            'str_store_item_name str_is_empty store_character_level store_trigger_param_1 store_trigger_param_2 '
            'start_presentation presentation_set_duration set_fixed_point_multiplier position_set_x position_set_y '
            'overlay_set_position overlay_set_text overlay_set_val overlay_add_item create_text_overlay '
            'create_simple_text_box_overlay create_game_button_overlay create_combo_label_overlay create_number_box_overlay '
            'item_get_type item_has_property val_div val_max troop_get_inventory_capacity '
            'troop_set_inventory_slot troop_sort_inventory troop_get_type troop_set_type '
            'str_store_troop_face_keys troop_set_face_keys set_show_messages set_player_troop '
            'change_screen_equip_other party_get_num_companion_stacks party_stack_get_troop_id party_stack_get_size '
            'party_stack_get_num_wounded party_stack_get_num_upgradeable party_stack_set_num_upgradeable '
            'party_remove_members store_troop_gold troop_remove_gold set_trigger_result store_script_param_1 '
            'troop_set_attribute troop_set_proficiency troop_set_skill store_attribute_level store_proficiency_level '
            'store_skill_level party_get_free_companions_capacity store_party_size str_contains val_min').split()
    missing = [n for n in need if n not in o]
    if missing:
        raise SystemExit(f'연산 번호 없음: {missing}')
    itm = {n: i for i, n in enumerate(names['itm'])}

    T = read_lines(os.path.join(d, 'troops.txt'))
    base = int(T[1])
    if base != len(names['trp']) or T[-1] != '':
        raise SystemExit('troops.txt 구조가 예상과 다르다.')
    k = next(i for i, x in enumerate(T) if x.startswith('trp_farmer '))
    tpl = T[k:k + 6]
    pairs = len(tpl[1].split()) // 2
    data, pool, holders = base, base + 1, base + 1 + POOL
    upgrade_hint = holders + POOL + 2
    # 연결 병종은 기존 병종 번호가 밀리지 않게 맨 뒤(공방 입력 보관 다음)에 Pool마다 2개
    up_first = base + 1 + 2 * POOL + 3 + TREES + PRESETS + PRESETS * PRESET_NODES + 5 + MAX_TREES
    starter = [itm['itm_hide_boots'], itm['itm_spear']]
    records = [troop_record('trp_pctf_data_0', 'PCTF_Data', 'PCTF_Data', 16, 0, (0, 0), pairs,
                            (5, 5, 5, 5, 1), tpl, [])]
    for p in range(POOL):
        if p < WIRED:
            tree, node = p // NODES, p % NODES + 1
            depth = len(bin(node)) - 3
            upg = (up_first + 2 * p, up_first + 2 * p + 1)     # 파티 화면 승급 연결(첫째·둘째 자식)
            tid, label = f'trp_pctf_t{tree + 1}_n{node:02d}', txt(f'트리{tree + 1} 병종 {node:02d}')
        else:
            depth, upg = 0, (up_first + 2 * p, up_first + 2 * p + 1)
            tid, label = f'trp_pctf_reserve_{p - WIRED + 1:02d}', txt(f'예비 병종 {p - WIRED + 1:02d}')
        records.append(troop_record(tid, label, label, POOL_FLAGS, 1, upg, pairs, TIER_STATS[depth][:4] + (1,), tpl, starter))
    for p in range(POOL):
        label = f'PCTF_Name_{p:03d}'
        records.append(troop_record(f'trp_pctf_name_{p:03d}', label, label, 16, 0, (0, 0), pairs,
                                    (5, 5, 5, 5, 1), tpl, []))
    # 장비 화면용 영웅 2개. 모든 아이템을 착용할 수 있게 능력치와 스킬을 최대로 둔다.
    wardrobe, dummy = holders + POOL, holders + POOL + 1
    strong = list(tpl)
    strong[4] = ' '.join(['2863311530'] * 5 + ['170'])
    for tid, label in (('trp_pctf_wardrobe', 'PCTF_Items'), ('trp_pctf_dummy', 'PCTF_Dummy')):
        records.append(troop_record(tid, label, label, 16, 0, (0, 0), pairs, (63, 63, 63, 63, 60), strong, []))
    hint_name = txt('PCTF 전용 승급 화면')
    records.append(troop_record('trp_pctf_upgrade_hint', hint_name, hint_name, 0, 1, (0, 0), pairs, TIER_STATS[0], tpl, starter))
    tree_names = holders + POOL + 3
    for t in range(TREES):                      # v4까지의 트리 이름(세이브 위치 유지용, v5에서 새 구역으로 복사)
        label = txt(f'트리 {t + 1}')
        records.append(troop_record(f'trp_pctf_tree_name_{t}', label, label, 16, 0, (0, 0), pairs,
                                    (5, 5, 5, 5, 1), tpl, []))
    for k in range(PRESETS):                    # 프리셋 제목과 노드 이름 보관 영웅
        label = txt(f'프리셋 {k + 1}')
        records.append(troop_record(f'trp_pctf_preset_title_{k}', label, label, 16, 0, (0, 0), pairs,
                                    (5, 5, 5, 5, 1), tpl, []))
    for k in range(PRESETS):
        for i in range(PRESET_NODES):
            label = f'PCTF_Preset_{k}_{i:02d}'
            records.append(troop_record(f'trp_pctf_preset_name_{k}_{i:02d}', label, label, 16, 0, (0, 0), pairs,
                                        (5, 5, 5, 5, 1), tpl, []))
    records.append(troop_record('trp_pctf_search', 'PCTF_Search', 'PCTF_Search', 16, 0, (0, 0), pairs,
                                (5, 5, 5, 5, 1), tpl, []))
    for t in range(MAX_TREES):                  # 트리 이름 20개. 기존 병종 위치가 밀리지 않게 맨 뒤에 둔다.
        label = txt(f'트리 {t + 1}')
        records.append(troop_record(f'trp_pctf_tree_{t}', label, label, 16, 0, (0, 0), pairs,
                                    (5, 5, 5, 5, 1), tpl, []))
    for tid in ('trp_pctf_search_trees', 'trp_pctf_search_ws', 'trp_pctf_status', 'trp_pctf_ws_name'):     # 검색어·최근 결과·공방 입력 보관
        records.append(troop_record(tid, 'PCTF_Search', 'PCTF_Search', 16, 0, (0, 0), pairs, (5, 5, 5, 5, 1), tpl, []))
    if base + len(records) != up_first:
        raise SystemExit('연결 병종 위치 계산이 맞지 않는다.')
    up_label = txt('PCTF 승급')
    for p in range(POOL):
        for k in 'ab':
            records.append(troop_record(f'trp_pctf_up{p:03d}_{k}', up_label, up_label, 0, 1, (0, 0), pairs,
                                        TIER_STATS[0], tpl, starter))
    x_name_buf = base + len(records)
    records.append(troop_record('trp_pctf_x_name', 'PCTF_Search', 'PCTF_Search', 16, 0, (0, 0), pairs,
                                (5, 5, 5, 5, 1), tpl, []))
    # 파티 화면 표시용 쌍둥이 병종(2026-11-26): leaf는 승급 대상 없음(버튼 없음), one은 첫째 연결 병종만(버튼 1개)
    leaf_first = base + len(records)
    for kind in ('leaf', 'one'):
        for p in range(POOL):
            label = txt('PCTF 병종')
            upg = (0, 0) if kind == 'leaf' else (up_first + 2 * p, 0)
            records.append(troop_record(f'trp_pctf_{kind}_{p:03d}', label, label, POOL_FLAGS, 1, upg, pairs,
                                        TIER_STATS[0][:4] + (1,), tpl, starter))
    T = T[:-1]
    for r in records:
        T += [''] + r
    T += ['']
    T[1] = str(base + len(records))

    Q = read_lines(os.path.join(d, 'quick_strings.txt'))
    qbase = int(Q[0])
    if Q[-1] != '':
        raise SystemExit('quick_strings.txt 구조가 예상과 다르다.')
    q = {}
    Q = Q[:-1]
    for j, (key, val) in enumerate(QSTR.items()):
        q[key] = tagged('qstr', qbase + j)
        Q.append(f'qstr_pctf_{key} {txt(val)}')
    Q.append('')
    Q[0] = str(qbase + len(QSTR))

    S = read_lines(os.path.join(d, 'scripts.txt'))
    sbase = int(S[1])
    if sbase != len(names['script']) or S[-1] != '':
        raise SystemExit('scripts.txt 구조가 예상과 다르다.')
    sid = {n: tagged('script', sbase + j) for j, n in enumerate(SCRIPTS)}
    ctx = dict(data=tagged('trp', data), pool=pool, holders=holders, item_count=len(names['itm']), up_first=up_first,
               sample_items=[itm[x] for x in SAMPLE_ITEMS], main_party=names['p'].index('p_main_party'),
               q=q, sid=sid, ek_body=5, ek_foot=6, starter=starter, excluded=excluded_ranges(names['itm']),
               wardrobe=tagged('trp', wardrobe), dummy=tagged('trp', dummy),
               player=tagged('trp', names['trp'].index('trp_player')),
               equip_menu=tagged('menu', len(names['menu']) + 1), old_tree_names=tagged('trp', base + 1 + 2 * POOL + 3),
               preset_titles=tagged('trp', base + 1 + 2 * POOL + 3 + TREES),
               preset_names=tagged('trp', base + 1 + 2 * POOL + 3 + TREES + PRESETS),
               search_holder=tagged('trp', base + 1 + 2 * POOL + 3 + TREES + PRESETS + PRESETS * PRESET_NODES),
               tree_names=tagged('trp', base + 1 + 2 * POOL + 3 + TREES + PRESETS + PRESETS * PRESET_NODES + 1),
               search_trees=tagged('trp', base + 1 + 2 * POOL + 3 + TREES + PRESETS + PRESETS * PRESET_NODES + 1 + MAX_TREES),
               search_ws=tagged('trp', base + 1 + 2 * POOL + 3 + TREES + PRESETS + PRESETS * PRESET_NODES + 2 + MAX_TREES),
               status_holder=tagged('trp', base + 1 + 2 * POOL + 3 + TREES + PRESETS + PRESETS * PRESET_NODES + 3 + MAX_TREES),
               ws_name_buf=tagged('trp', base + 1 + 2 * POOL + 3 + TREES + PRESETS + PRESETS * PRESET_NODES + 4 + MAX_TREES),
               x_name_buf=tagged('trp', x_name_buf), leaf_first=leaf_first, skills=sum(1 for x in read_lines(os.path.join(d, 'skills.txt')) if x.startswith('skl_')))
    built = build_scripts(o, ctx)
    i_cost = next(k for k, x in enumerate(S) if x.startswith('game_get_upgrade_cost '))
    cost = S[i_cost + 1].split()
    tail = [str(o['set_trigger_result']), '1', str(reg(0))]
    if cost[-3:] != tail or cost[1:3] != [str(o['store_script_param_1']), '1'] or cost[3] != str(local(0)):
        raise SystemExit('game_get_upgrade_cost 구조가 예상과 다르다.')
    pool_of = [(o['assign'], local(32), -1), (o['try_begin'],),
               (o['ge'], local(0), pool), (o['gt'], pool + POOL, local(0)), (o['store_sub'], local(32), local(0), pool),
               (o['else_try'],), (o['ge'], local(0), leaf_first), (o['gt'], leaf_first + 2 * POOL, local(0)),
               (o['store_sub'], local(32), local(0), leaf_first), (o['val_mod'], local(32), POOL), (o['try_end'],)]
    # 파티 화면에서 승급하면 엔진이 연결 병종을 만든다. 내 부대 보기 창이 열려 있는 동안 엔진이 이 콜백을 부를 때
    # 바로 실제 병종으로 바꿔 기존 스택에 합친다(창을 닫았다 열지 않아도 됨, 2026-11-26 사용자 지시). 결과값 reg0은 보존.
    instant = [(o['try_begin'],), (o['troop_get_slot'], local(41), ctx['data'], LEAF_VIEW), (o['eq'], local(41), 1),
               (o['troop_get_slot'], local(42), ctx['data'], LEAF_BUSY), (o['eq'], local(42), 0),
               (o['troop_set_slot'], ctx['data'], LEAF_BUSY, 1), (o['assign'], local(40), reg(0)),
               (o['call_script'], sid['pctf_up_convert'], tagged('party', ctx['main_party'])),
               (o['call_script'], sid['pctf_leaf_on'], tagged('party', ctx['main_party'])),
               (o['assign'], reg(0), local(40)), (o['troop_set_slot'], ctx['data'], LEAF_BUSY, 0), (o['try_end'],)]
    guard = [*instant, (o['try_begin'],), *pool_of, (o['ge'], local(32), 0),
             (o['call_script'], sid['pctf_up_target'], local(32), 0),
             (o['try_begin'],), (NEG | o['ge'], reg(0), 0), (o['assign'], reg(0), UPGRADE_BLOCK_COST),
             (o['else_try'],), (o['call_script'], sid['pctf_u_cost'], local(32)), (o['try_end'],),
             (o['try_end'],)]
    guard_tokens = block(guard).split()[1:]
    cost = [str(int(cost[0]) + len(guard))] + cost[1:-3] + guard_tokens + tail
    S[i_cost + 1] = ' ' + ' '.join(cost) + ' '
    # 같은 즉시 변환을 부대 주급 합계 콜백 맨 앞에도 둔다. 마지막 1명을 승급하면 원래 스택이 사라지고 선택이 승급 대상 없는
    # 연결 병종으로 넘어가 승급 비용 콜백이 불리지 않는다(2026-11-26 사용자 재현). 합계는 병력이 바뀔 때마다 다시 계산된다.
    i_tw = next(k for k, x in enumerate(S) if x.startswith('game_get_total_wage '))
    tw = S[i_tw + 1].split()
    head = block([(o['call_script'], tagged('script', names['script'].index('calculate_player_faction_wage')))]).split()[1:]
    if tw[1:1 + len(head)] != head:
        raise SystemExit('game_get_total_wage 구조가 예상과 다르다(첫 연산이 calculate_player_faction_wage 호출이 아님).')
    busy = [(o['troop_set_slot'], ctx['data'], LEAF_BUSY, 1)]
    idle = [(o['troop_set_slot'], ctx['data'], LEAF_BUSY, 0)]
    tw_ops = instant + busy
    n_head = len(head)
    tw = ([str(int(tw[0]) + len(tw_ops) + len(idle))] + block(tw_ops).split()[1:] + tw[1:1 + n_head]
          + block(idle).split()[1:] + tw[1 + n_head:])
    S[i_tw + 1] = ' ' + ' '.join(tw) + ' '
    # 주급: 병종별로 정한 값이 있으면 그 값(게임의 감면·가산 계산 뒤 최종값을 바꾼다)
    i_wage = next(k for k, x in enumerate(S) if x.startswith('game_get_troop_wage '))
    wage = S[i_wage + 1].split()
    if wage[-3:] != tail or wage[1:3] != [str(o['store_script_param_1']), '1'] or wage[3] != str(local(0)):
        raise SystemExit('game_get_troop_wage 구조가 예상과 다르다.')
    wguard = [(o['try_begin'],), *pool_of, (o['ge'], local(32), 0),
              (o['store_mul'], local(30), local(32), UW_STRIDE),
              (o['val_add'], local(30), UW_BASE + UW_WAGE), (o['troop_get_slot'], local(31), ctx['data'], local(30)),
              (o['gt'], local(31), 0), (o['assign'], reg(0), local(31)), (o['try_end'],)]
    up_first = ctx['up_first']
    wpre = [(o['try_begin'],), (o['ge'], local(0), up_first), (o['gt'], up_first + 2 * POOL, local(0)), *instant[1:-1],
            (o['try_end'],)]
    wage = ([str(int(wage[0]) + len(wpre) + len(wguard))] + wage[1:4] + block(wpre).split()[1:] + wage[4:-3]
            + block(wguard).split()[1:] + tail)
    S[i_wage + 1] = ' ' + ' '.join(wage) + ' '
    # 승급 경험치: 병종별로 정한 값이 있으면 그 값(엔진이 승급 가능 수를 셀 때 쓴다)
    i_uxp = next(k for k, x in enumerate(S) if x.startswith('game_get_upgrade_xp '))
    uxp = S[i_uxp + 1].split()
    if uxp[-3:] != tail or uxp[1:3] != [str(o['store_script_param_1']), '1'] or uxp[3] != str(local(0)):
        raise SystemExit('game_get_upgrade_xp 구조가 예상과 다르다.')
    # Pool 병종: 정한 승급 경험치가 있으면 그 값. 승급 대상(Graph 첫째 자식)이 없으면 닿을 수 없는 값을 돌려
    # 승급 가능 수를 0으로 만든다 — 엔진은 승급 가능한 인원이 있을 때만 파티 화면 승급 버튼을 그린다(2026-11-26 사용자 지시).
    xguard = [(o['try_begin'],), *pool_of, (o['ge'], local(32), 0),
              (o['assign'], local(33), reg(0)),
              (o['store_add'], local(30), local(32), UXP_BASE), (o['troop_get_slot'], local(31), ctx['data'], local(30)),
              (o['try_begin'],), (o['gt'], local(31), 0), (o['assign'], local(33), local(31)), (o['try_end'],),
              (o['call_script'], sid['pctf_up_target'], local(32), 0),
              (o['try_begin'],), (NEG | o['ge'], reg(0), 0), (o['assign'], local(33), NO_UPGRADE_XP), (o['try_end'],),
              (o['assign'], reg(0), local(33)), (o['try_end'],)]
    uxp = [str(int(uxp[0]) + len(xguard))] + uxp[1:-3] + block(xguard).split()[1:] + tail
    S[i_uxp + 1] = ' ' + ' '.join(uxp) + ' '
    # 창 열림 콜백(PoP 원본은 인수만 받음): 연결 병종 이름을 갱신하고 남은 연결 병종을 바꾼다.
    i_win = next(k for k, x in enumerate(S) if x.startswith('wse_window_opened '))
    win = S[i_win + 1].split()
    if win[0] != '3' or len(win) != 13:
        raise SystemExit('wse_window_opened가 비어 있지 않다. 기존 내용과 병합이 필요하다.')
    main_party = tagged('party', ctx['main_party'])
    wp = [block([(o['store_script_param'], local(0), 1)]).split()[1:], block([(o['store_script_param'], local(1), 2)]).split()[1:]]
    if win[1:5] != wp[0] or win[5:9] != wp[1]:
        raise SystemExit('wse_window_opened 인수 배치가 예상과 다르다(창 번호 l0, 창 인수1 l1).')
    win_no, win_mode = local(0), local(1)
    # 이 콜백의 트리거 결과는 '창 대신 열 화면 번호'다. 안에서 병력을 바꾸면 엔진이 game_get_upgrade_xp 등을 불러
    # 그 결과가 남을 수 있으므로(실측: 승급 경험치 1 -> 1번 화면인 깃발 선택이 열림) 끝에 -1로 정해 원래 창을 연다.
    win_ops = [(o['call_script'], sid['pctf_up_names']), (o['call_script'], sid['pctf_up_convert'], main_party),
               (o['call_script'], sid['pctf_up_hide'], main_party),
               (o['troop_set_slot'], ctx['data'], LEAF_VIEW, 0), (o['troop_set_slot'], ctx['data'], LEAF_BUSY, 0),
               (o['try_begin'],), (o['eq'], win_no, WINDOW_PARTY), (o['eq'], win_mode, PWM_VIEW),
               (o['call_script'], sid['pctf_leaf_on'], main_party), (o['troop_set_slot'], ctx['data'], LEAF_VIEW, 1),
               (o['try_end'],),
               (o['set_trigger_result'], -1)]
    S[i_win + 1] = ' ' + ' '.join([str(3 + len(win_ops))] + win[1:] + block(win_ops).split()[1:]) + ' '
    # 게임 저장 콜백(PoP 원본은 빈 스크립트): 자동 동기화가 켜져 있으면 공용 파일에 쓴다.
    i_saved = next(k for k, x in enumerate(S) if x.startswith('wse_game_saved '))
    if S[i_saved + 1].split() != ['0']:
        raise SystemExit('wse_game_saved가 비어 있지 않다. 기존 내용과 병합이 필요하다.')
    on_saved = [(o['try_begin'],), (o['troop_get_slot'], local(0), ctx['data'], X_OFF), (o['eq'], local(0), 0),
                (o['troop_get_slot'], local(0), ctx['data'], X_FILE),
                (o['call_script'], sid['pctf_x_export'], local(0)), (o['try_end'],)]
    S[i_saved + 1] = ' ' + block(on_saved) + ' '
    S = S[:-1]
    for name in SCRIPTS:
        S += [f'{name} -1', ' ' + block(built[name]) + ' ']
    S.append('')
    S[1] = str(sbase + len(SCRIPTS))

    P = read_lines(os.path.join(d, 'presentations.txt'))
    pbase = int(P[1])
    if pbase != len(names['prsnt']) or P[-1] != '':
        raise SystemExit('presentations.txt 구조가 예상과 다르다.')
    mesh = next(x for x in P if x.startswith('prsnt_name_party ')).split()[2]
    ctx['stats_prsnt'], ctx['main_prsnt'], ctx['preview_prsnt'] = pbase + 5, pbase + 1, pbase + 11
    ctx['equip_prsnt'] = pbase + 12
    meshes = [x.split()[0] for x in read_lines(os.path.join(d, 'meshes.txt')) if x.startswith('mesh_')]
    ctx['mesh_slot'] = tagged('mesh', meshes.index('mesh_inv_slot'))
    ctx['mesh_plane'] = tagged('mesh', meshes.index('mesh_white_plane'))
    ws_load, ws_event = with_status(o, ctx, *build_workshop(o, ctx, pbase))
    # 플래그 2(수동 종료): 같은 컨트롤 조합의 custom_battle_designer·admin_panel과 동일. 0이면 클릭에 닫혔다.
    P = P[:-1] + [f'prsnt_pctf_workshop 2 {mesh} 2', '-60.000000  ' + block(ws_load) + ' ',
                  '-62.000000  ' + block(ws_event) + ' ', '']
    camp_action = tagged('menu', names['menu'].index('menu_camp_action'))
    main_load, main_event, trees_load, trees_event = build_core_screens(o, ctx, pbase + 1, pbase + 2, pbase, camp_action,
                                                                        pbase + 3, pbase + 4, pbase + 6, pbase + 7,
                                                                        pbase + 8, pbase + 9, pbase + 10)
    help_load, help_event = build_help(o, ctx, pbase + 8, pbase + 1)
    preset_load, preset_event = build_presets(o, ctx, pbase + 9, pbase + 1)
    settings_load, settings_event = build_settings(o, ctx, pbase + 10, pbase + 1)
    preview_load, preview_event = build_preview(o, ctx, pbase + 11, pbase)
    stats_load, stats_event = build_stats(o, ctx, pbase + 5, pbase)
    recruit_load, recruit_event = build_recruit(o, ctx, pbase + 6, pbase + 1)
    check_load, check_event = build_check(o, ctx, pbase + 7, pbase + 1, pbase + 3)
    upgrade_load, upgrade_event = build_upgrade(o, ctx, pbase + 4, pbase + 1)
    editor_load, editor_event = build_editor(o, ctx, pbase + 3, pbase + 2, pbase)
    for pname, load_ops, event_ops in (('prsnt_pctf_main', main_load, main_event),
                                       ('prsnt_pctf_trees', trees_load, trees_event),
                                       ('prsnt_pctf_editor', editor_load, editor_event),
                                       ('prsnt_pctf_upgrade', upgrade_load, upgrade_event),
                                       ('prsnt_pctf_stats', stats_load, stats_event),
                                       ('prsnt_pctf_recruit', recruit_load, recruit_event),
                                       ('prsnt_pctf_check', check_load, check_event),
                                       ('prsnt_pctf_help', help_load, help_event),
                                       ('prsnt_pctf_presets', preset_load, preset_event),
                                       ('prsnt_pctf_settings', settings_load, settings_event),
                                       ('prsnt_pctf_preview', preview_load, preview_event)):
        load_ops, event_ops = with_status(o, ctx, load_ops, event_ops)
        P = P[:-1] + [f'{pname} 2 {mesh} 2', '-60.000000  ' + block(load_ops) + ' ',
                      '-62.000000  ' + block(event_ops) + ' ', '']
    eqx_load, eqx_run, eqx_event, eqx_hover = build_equip_editor(o, ctx, pbase + 12, pbase)
    eqx_load, eqx_event = with_status(o, ctx, eqx_load, eqx_event)
    P = P[:-1] + ['prsnt_pctf_equip 2 ' + mesh + ' 4', '-60.000000  ' + block(eqx_load) + ' ',
                  '-62.000000  ' + block(eqx_event) + ' ', '-61.000000  ' + block(eqx_run) + ' ',
                  '-63.000000  ' + block(eqx_hover) + ' ', '']
    P[1] = f' {pbase + 13}'

    M = read_lines(os.path.join(d, 'menus.txt'))
    mbase = int(M[1])
    if mbase != len(names['menu']) or M[-1] != '':
        raise SystemExit('menus.txt 구조가 예상과 다르다.')
    ca = next(i for i, x in enumerate(M) if x.startswith('menu_camp_action '))
    head = M[ca].split()
    if head[-1] != '11' or ' mno_action_retire ' not in ' ' + M[ca + 1]:
        raise SystemExit('menu_camp_action 구조가 예상과 다르다.')
    menu_new = tagged('menu', mbase)
    M[ca] = M[ca][:M[ca].rfind(head[-1])] + '12'
    enter = f"mno_action_pctf 0 {txt('{!}병종 공방 (PCTF)')} {block([(o['jump_to_menu'], menu_new)])} . "
    pos = M[ca + 1].index('mno_action_retire')
    M[ca + 1] = M[ca + 1][:pos] + enter + ' ' + M[ca + 1][pos:]
    call = lambda n: [(o['call_script'], sid[n])]
    usable = [(o['troop_get_slot'], reg(0), ctx['data'], S_ENABLED), (o['eq'], reg(0), 1),
              (o['troop_get_slot'], reg(0), ctx['data'], S_STATE), (o['eq'], reg(0), STATE_VALID)]
    disabled = [(o['troop_get_slot'], reg(0), ctx['data'], S_ENABLED), (o['eq'], reg(0), 0)]
    broken = [(o['troop_get_slot'], reg(0), ctx['data'], S_ENABLED), (o['eq'], reg(0), 1),
              (o['troop_get_slot'], reg(0), ctx['data'], S_STATE), (NEG | o['eq'], reg(0), STATE_VALID)]
    menu_confirm = tagged('menu', mbase + 2)
    options = [     # 시험용 항목(시험 병종·오류 넣기·바로 초기화)은 게임 메뉴에 두지 않는다.
        ('workshop', '{!}PCTF 열기', [(o['start_presentation'], tagged('prsnt', pbase + 1))], usable),
        ('status', '{!}상태 보기', call('pctf_report'), []),
        ('enable', '{!}PCTF 다시 켜기', call('pctf_toggle'), disabled),
        ('repair', '{!}데이터 오류: 전체 초기화', [(o['jump_to_menu'], menu_confirm)], broken),
        ('back', '{!}돌아가기', [(o['jump_to_menu'], tagged('menu', names['menu'].index('menu_camp_action')))], []),
    ]
    line = ' ' + ' '.join(f'mno_pctf_{a} {block(u)} {txt(b)} {block(c)} . ' for a, b, c, u in options)
    M = M[:-1] + [f"menu_pctf_main 4096 {txt('{!}병종 공방 (PCTF)')} none {block(call('pctf_initialize'))} {len(options)}",
                  line, '']
    L = local
    eq_head = [
        (o['call_script'], sid['pctf_eq_collect']),
        (o['call_script'], sid['pctf_selected']),
        (o['store_add'], L(0), reg(0), pool),
        (o['str_store_troop_name'], 1, L(0)),
        (o['troop_get_slot'], L(1), ctx['data'], UI_EQ_GROUP),
    ]
    for j in range(len(EQ_GROUPS)):
        eq_head += [(o['try_begin'],), (o['eq'], L(1), j), (o['str_store_string'], 2, q[f'eq_group{j}']), (o['try_end'],)]
    eq_head += [
        (o['troop_get_slot'], L(2), ctx['data'], UI_EQ_PAGE),
        (o['troop_get_slot'], L(3), ctx['data'], UI_EQ_TOTAL),
        (o['troop_get_slot'], L(4), ctx['data'], UI_EQ_PER),
        (o['val_max'], L(4), 1),
        (o['store_add'], reg(1), L(2), 1),
        (o['store_add'], reg(2), L(3), L(4)), (o['val_sub'], reg(2), 1), (o['val_div'], reg(2), L(4)), (o['val_max'], reg(2), 1),
        (o['assign'], reg(3), L(3)),
        (o['troop_get_slot'], L(5), ctx['data'], UI_EQ_IMOD), (o['str_store_string'], 3, q['ench_s0']),
    ]
    for j, (_, im) in enumerate(ENCHANTS):
        if j:
            eq_head += [(o['try_begin'],), (o['eq'], L(5), im), (o['str_store_string'], 3, q[f'ench_s{j}']), (o['try_end'],)]
    has_prev = [(o['troop_get_slot'], L(0), ctx['data'], UI_EQ_PAGE), (o['gt'], L(0), 0)]
    has_next = [(o['troop_get_slot'], L(0), ctx['data'], UI_EQ_PAGE), (o['troop_get_slot'], L(1), ctx['data'], UI_EQ_PER),
                (o['troop_get_slot'], L(2), ctx['data'], UI_EQ_TOTAL), (o['val_add'], L(0), 1), (o['val_mul'], L(0), L(1)),
                (o['gt'], L(2), L(0))]
    flip = lambda d: [(o['troop_get_slot'], L(0), ctx['data'], UI_EQ_PAGE), (o['val_add'], L(0), d),
                      (o['troop_set_slot'], ctx['data'], UI_EQ_PAGE, L(0)), (o['call_script'], sid['pctf_eq_open'], -1)]
    eq_options = [(f'group{j}', '{!}' + g[0], [], [(o['call_script'], sid['pctf_eq_open'], j)])
                  for j, g in enumerate(EQ_GROUPS)]
    eq_options += [
        ('prev', '{!}이전 쪽 열기', has_prev, flip(-1)),
        ('next', '{!}다음 쪽 열기', has_next, flip(1)),
        ('enchant', '{!}강화 등급 고르기', [], [(o['jump_to_menu'], tagged('menu', mbase + 3))]),
        ('default', '{!}기본 장비로 되돌리기', [], [(o['call_script'], sid['pctf_selected']),
                                            (o['call_script'], sid['pctf_default_equipment'], reg(0)),
                                            (o['display_message'], q['eq_default_done'])]),
        ('apply', '{!}적용하고 공방으로', [], [(o['call_script'], sid['pctf_eq_end']),
                                          (o['jump_to_menu'], menu_new), (o['start_presentation'], tagged('prsnt', pbase))]),
        ('cancel', '{!}취소하고 공방으로', [], [(o['call_script'], sid['pctf_eq_cancel']), (o['display_message'], q['eq_cancelled']),
                                          (o['jump_to_menu'], menu_new), (o['start_presentation'], tagged('prsnt', pbase))]),
    ]
    eq_line = ' ' + ' '.join(f'mno_pctf_eq_{a} {block(u)} {txt(b)} {block(c)} . ' for a, b, u, c in eq_options)
    eq_title = txt('{!}장비 편집: {s1}^현재 분류 {s2}, {reg1} / {reg2} 쪽, 전체 {reg3}개^강화 등급: {s3}^분류를 고르면 장비 화면이 열립니다')
    M = M[:-1] + [f'menu_pctf_equip 4096 {eq_title} none {block(eq_head)} {len(eq_options)}', eq_line, '']
    confirm_options = [
        ('ok', '{!}모두 초기화', call('pctf_reset') + [(o['display_message'], q['reset_done']), (o['jump_to_menu'], menu_new)]),
        ('cancel', '{!}취소', [(o['jump_to_menu'], menu_new)]),
    ]
    confirm_line = ' ' + ' '.join(f'mno_pctf_reset_{a} {block([])} {txt(b)} {block(c)} . ' for a, b, c in confirm_options)
    confirm_title = txt('{!}PCTF 데이터에 오류가 있습니다.^모든 트리·병종 이름·장비·능력치 편집을 지우고 처음 상태로 되돌립니다.^되돌릴 수 없습니다.')
    M = M[:-1] + [f'menu_pctf_reset_confirm 4096 {confirm_title} none {block([])} {len(confirm_options)}', confirm_line, '']
    equip_menu = tagged('menu', mbase + 1)
    ench_options = [(f'e{j}', '{!}' + e[0], [(o['troop_set_slot'], ctx['data'], UI_EQ_IMOD, e[1]), (o['jump_to_menu'], equip_menu)])
                    for j, e in enumerate(ENCHANTS)]
    ench_options.append(('back', '{!}돌아가기', [(o['jump_to_menu'], equip_menu)]))
    ench_line = ' ' + ' '.join(f'mno_pctf_ench_{a} {block([])} {txt(b)} {block(c)} . ' for a, b, c in ench_options)
    ench_title = txt('{!}강화 등급 고르기: {s3}^고른 등급의 접두사가 장비 화면 후보 아이템에 붙습니다.^'
                     '그 접두사를 지원하지 않는 아이템은 기본으로 들어갑니다(아이템마다 붙을 수 있는 접두사가 다릅니다).')
    ench_head = [(o['troop_get_slot'], L(5), ctx['data'], UI_EQ_IMOD), (o['str_store_string'], 3, q['ench_s0'])]
    for j, (_, im) in enumerate(ENCHANTS):
        if j:
            ench_head += [(o['try_begin'],), (o['eq'], L(5), im), (o['str_store_string'], 3, q[f'ench_s{j}']), (o['try_end'],)]
    M = M[:-1] + [f'menu_pctf_enchant 4096 {ench_title} none {block(ench_head)} {len(ench_options)}', ench_line, '']
    M[1] = str(mbase + 4)

    # 지도 프레임마다(간격 0인 첫 단순 트리거의 맨 앞) 파티 화면에서 승급된 연결 병종을 실제 병종으로 바꾼다.
    # 새 단순 트리거를 만들지 않아 세이브의 트리거 배치가 그대로다.
    TL = read_lines(os.path.join(d, 'simple_triggers.txt'))
    k0 = next(k for k in range(2, len(TL)) if TL[k].split() and float(TL[k].split()[0]) == 0.0)
    tk = TL[k0].split()
    conv_ops = [(o['call_script'], sid['pctf_leaf_off'], tagged('party', ctx['main_party'])),     # 병과 기록이 LEAF_VIEW를 본다
                (o['troop_set_slot'], ctx['data'], LEAF_VIEW, 0),
                (o['call_script'], sid['pctf_up_convert'], tagged('party', ctx['main_party']))]
    conv = block(conv_ops).split()[1:]
    TL[k0] = f'{tk[0]}  ' + ' '.join([str(int(tk[1]) + len(conv_ops))] + conv + tk[2:]) + ' '
    write_lines(os.path.join(d, 'simple_triggers.txt'), TL)
    write_lines(os.path.join(d, 'troops.txt'), T)
    write_lines(os.path.join(d, 'quick_strings.txt'), Q)
    write_lines(os.path.join(d, 'scripts.txt'), S)
    write_lines(os.path.join(d, 'presentations.txt'), P)
    write_lines(os.path.join(d, 'menus.txt'), M)
    print(f'완료: 병종 {base}->{base + len(records)}, 스크립트 {sbase}->{sbase + len(SCRIPTS)}, '
          f'메뉴 {mbase}->{mbase + 4}, Presentation {pbase}->{pbase + 13}, 빠른 문자열 {qbase}->{qbase + len(QSTR)}')


def main():
    if len(sys.argv) != 3:
        raise SystemExit(__doc__)
    src, out = map(os.path.abspath, sys.argv[1:])
    if os.sep + 'modules' + os.sep in out.lower() + os.sep:
        raise SystemExit('출력 폴더는 Modules 밖이어야 한다.')
    if os.path.exists(out):
        raise SystemExit(f'출력 폴더가 이미 있다: {out}')
    os.makedirs(out)
    for f in os.listdir(src):
        if f.endswith('.txt'):
            shutil.copy2(os.path.join(src, f), os.path.join(out, f))
    patch(out)


if __name__ == '__main__':
    main()
