"""PCTF 생성기: 상수·문구·설정. 조립과 실행은 core_patch.py(모두 거기서 다시 내보낸다)."""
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
X_COLS, X_ROWS = 5, 4               # 후보 격자 5열 x 4행(최종 검수 DSN-23: 5행째가 왼쪽 아래 알림 구역에 들어가 있었다)
X_PER = X_COLS * X_ROWS             # 쪽당 후보 수: 화면(쪽 수·채우기)과 pctf_q_count 뒤의 쪽 맞춤이 이 값 하나를 쓴다
# 장비 편집 화면 배치(1000 x 750, 왼쪽 아래가 0,0). 왼쪽 아래 알림 구역은 x 20~360, y 85~190
EQ_SLOT_SIZE, EQ_SLOT_W = 700, 69   # 착용 칸: mesh_inv_slot 배율 700 = 약 69 x 69
EQ_SLOT_X, EQ_SLOT_Y0, EQ_SLOT_PITCH = (28, 108), 568, 94      # 2열, 맨 윗줄 아래 끝, 줄 간격(5행째 아래 끝 192)
EQ_RULE_L, EQ_RULE_R = 188, 664     # 세로 구분선(너비 2)
EQ_COL_X, EQ_RIGHT_X = 200, 815     # 가운데 열 왼쪽 끝, 오른쪽 열 가운데
EQ_GRID = (224, 446, 83, 84)        # 후보 격자: 첫 칸 왼쪽 아래 x·y, 가로·세로 간격(칸은 배율 780 = 약 77). 4행째 아래 끝 194
EQ_BOX = (282, 98)                  # 검색 입력칸 왼쪽 끝, 너비
EQ_SIMOD_SIZE = 820
EQ_SIMOD_X = EQ_RIGHT_X - 317 * EQ_SIMOD_SIZE // 2000 + 159    # 콤보 선택기: 자리 x에서 왼쪽 159, 오른쪽 317 x 배율 - 159(게임 캡처 실측). 오른쪽 열 가운데에 맞춘다
LIST_BTN_W = 254                    # 병종 이름 버튼 폭(편집기·승급의 목록과 승급 대상). 가장 긴 기본 이름 '영원의 불사조 근위대'에 좌우 여백 10 이상(DSN-36)
STAT_ROW_Y0, STAT_ROW_PITCH = 542, 57       # 능력치 줄: 첫 줄 아래 끝, 줄 간격(7번째 줄 200)
CHECK_ROW_Y0, CHECK_ROW_PITCH = 566, 52     # 검증 센터 줄: 첫 줄 아래 끝, 줄 간격(8번째 줄 202, 띠 아래 끝 196)
HELP_TEXT_Y = 425                   # 도움말 본문(12줄, 줄 간격 18): 마지막 줄 아래 끝. 첫 줄 위 끝 = 425 + 12 x 18 + 1 = 642
# 설정의 공용 파일 버튼 2 x 2(DSN-12)와 새 파일 이름 줄(DSN-09: x 370 이상에서 시작)
XF_W, XF_ICON, XF_BTN, XF_ROW = 240, (196, 536), (344, 684), (242, 198)     # 버튼 폭, 열별 아이콘 x·버튼 가운데 x, 행별 버튼 아래 y
XF_NEW_X = 372
EQ_BTN = dict(x_default=(150, 24, 156, 38), x_prev=(316, 24, 96, 38), x_next=(564, 24, 96, 38), x_apply=(719, 24, 126, 38), x_cancel=(889, 24, 126, 38),
              x_find=(448, 540, 124, 36), x_clear=(586, 540, 144, 36))      # 버튼: 가운데 x, 아래 y, 너비, 높이. 수정 지시서 8 DSN-67: x_apply 가운데 x 727 -> 719(버튼 x 656~782)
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
# 목표 레벨 상한은 62다: 63은 엔진이 1979로 만든다(2026-12-11 게임 실측).
LV_MAX = 62
# 엔진 경험치 표: 레벨 L이 되는 누적 경험치(mb_warband_wse2_x64.exe 안의 int 표, 2026-12-08 읽음. 63은 20.5억이라 다음이 넘친다).
# 63은 엔진이 1979로 만든다(2026-12-11 게임 실측) -> 표도 62까지만 둔다.
XP_AT_LEVEL = dict(enumerate((
    0, 600, 1360, 2296, 3426, 4768, 6345, 8179, 10297, 13010, 16161, 19806, 24007, 28832, 34362, 40682, 47892, 56103, 65441,
    77233, 90809, 106425, 124371, 144981, 168636, 195769, 226879, 262533, 303381, 350164, 412091, 484440, 568947, 667638,
    782877, 917424, 1074494, 1257843, 1471851, 1721626, 2070551, 2489361, 2992033, 3595340, 4319408, 5188389, 6231267,
    7482821, 8984785, 11236531, 14051314, 17569892, 21968215, 27466219, 34338823, 42929679, 53668349, 67091786, 83871183,
    160204600, 320304600, 644046000), start=1))
# 엔진은 add_xp_to_troop 한 번에 경험치를 최대 30000만 넣는다(2026-12-08 실측: 반복 수가 이 상한의 모의 실행과 정확히 같음).
# 세이브를 불러온 직후 Pool 병종은 레벨만 남고 경험치가 0이라, 0에서 레벨 62(6.44억)까지 2만 1천여 번, 63(20.5억)까지 6만 8천여 번이 든다.
XP_ADD_MAX = 30000
LV_LOOP_MAX = 80000
# 레벨 적용에서 레벨 L일 때 한 번에 넣는 경험치 = min(30000, max(L x 100, 누적 / 8)). 표에서 누적은 L -> L+1 간격의 6.5배를 넘지
# 않고 간격은 줄지 않으므로 이 양은 다음 간격보다 작다 -> 경험치가 레벨보다 낮아도 한 번에 두 레벨을 건너뛰지 않는다.
XP_STEP = {lv: min(XP_ADD_MAX, max(lv * 100, xp // 8)) for lv, xp in XP_AT_LEVEL.items()}
assert all(XP_STEP[lv] <= XP_AT_LEVEL[lv + 1] - XP_AT_LEVEL[lv] for lv in range(1, 62))
# 병종별 승급 경험치(1명이 승급하는 데 필요한 경험치, 0은 게임 기본 = game_get_upgrade_xp의 레벨 공식). Pool마다 1칸.
UXP_BASE = LV_BASE + POOL
UXP_MAX = 1000000
# 병과(파티 화면·전투 분대, 2026-11-27). Pool 병종은 원거리 보장 플래그 때문에 엔진 기본 병과가 모두 궁수였다.
# Pool마다 1칸: 0이면 PCTF 유형을 따르고(TYPE_CLASS), 1~9면 파티 화면에서 직접 고른 병과 + 1.
E_FROM = UXP_BASE + 2 * POOL             # 편집기를 연 곳: 0 트리 관리, 1 검증 센터(화면 상태, 공용 파일에 넣지 않음)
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
# 교환 계열 모드(pwm_exchange_members 1, pwm_exchange_leader 6, pwm_give_members 7). 이 창에서도 쌍둥이로 버튼 수를 맞춘다
# (2026-12-05 사용자 지시, FIX_NOTE_9). 전투 결과(4)는 지도 프레임 없이 다음 장면으로 이어져 2026-11-26부터 뺀다.
PWM_EXCHANGE = (1, 6, 7)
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
    (0, 3, '매력', 1, 3, ATTR_MAX),
    (1, 0, '한손 무기', 10, 0, PROF_MAX), (1, 1, '양손 무기', 10, 0, PROF_MAX), (1, 2, '폴암', 10, 0, PROF_MAX),
    (1, 3, '활', 10, 0, PROF_MAX), (1, 4, '석궁', 10, 0, PROF_MAX), (1, 5, '투척', 10, 0, PROF_MAX),
    (2, 36, '강철 피부', 1, 0, SKILL_MAX), (2, 35, '강타', 1, 0, SKILL_MAX), (2, 34, '강투', 1, 0, SKILL_MAX),
    (2, 33, '강궁', 1, 0, SKILL_MAX), (2, 27, '무기 숙련', 1, 0, SKILL_MAX), (2, 26, '방패', 1, 0, SKILL_MAX),
    (2, 25, '운동', 1, 0, SKILL_MAX), (2, 24, '승마', 1, 0, SKILL_MAX), (2, 23, '기마 궁술', 1, 0, SKILL_MAX),
)
# 화기 숙련(번호 6, 2026-12-02 사용자 지적으로 추가). STAT_ROWS의 길이는 프리셋 간격(PN_STRIDE)과 공용 파일 키(a<Pool x 19 + 줄>)를
# 정하므로 늘리지 않고 뒤에 덧붙인다. 프리셋 값은 PSF_BASE, 공용 파일은 키 f<Pool>
STAT_EXTRA = ((1, 6, '화기', 10, 0, PROF_MAX),)
STAT_ALL = STAT_ROWS + STAT_EXTRA
STAT_SHOWN = {'힘': '근력', '지능': '지력', '폴암': '장병기', '석궁': '쇠뇌', '투척': '투척 무기',
              '강철 피부': '강인함', '강타': '타격술', '강투': '투척술', '강궁': '궁술', '운동': '육상', '승마': '승마술'}     # 화면에 보이는 이름(게임 번역). 명세의 키는 STAT_ROWS의 이름 그대로
STAT_TABS = (('속성', (0, 1, 2, 3)), ('숙련', (4, 5, 6, 7, 8, 9, 19)), ('전투 기술', tuple(range(10, 17))), ('기동 기술', (17, 18)))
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
# X_SEL: 설정 화면에서 고른 자리 + 1, X_MAP: 설정 화면 목록 순서 -> 자리(화면을 열 때마다 다시 채운다).
# 2026-12-10 기사단 군단 18개(자리 10~27)를 위해 10 -> 30. X_MAP은 14354~14363에서 빈 구역으로 옮겼다(예전 칸은 비워 둠).
X_FILES = 30
X_FILE, X_SEL = 14352, 14353
X_MAP = 16360
X_PENDING = X_MAP + X_FILES  # 같은 이름 확인용 임시 대상. X_SEL은 확정 전까지 유지한다.
LEAF_VIEW, LEAF_BUSY = 14364, 14365   # 쌍둥이 사용 중인 부대 창(0 없음, 1 내 부대 보기, 2 교환), 승급 비용 콜백 안 변환 중
LEAF_ON_VIEW, LEAF_ON_EXCHANGE = 1, 2  # LEAF_VIEW 값. 2이면 되돌릴 때 모든 부대를 훑는다(상대 부대로 넘어간 쌍둥이)
WSE_JSON = dict(dict_create=3200, dict_free=3201, dict_has_key=3207, dict_get_str=3210, dict_get_int=3211,
                dict_set_str=3212, dict_set_int=3213, dict_load_file_json=3217, dict_save_json=3218,
                dict_erase=3221, dict_delete_file_json=3222,
                party_stack_set_num_upgradeable=3906, party_stack_get_experience=3900, party_switch_stacks=3904,
                party_stack_get_num_upgradeable=3901)   # WSE2 SDK header_operations_addon.py
K_SEARCH, K_SEARCH_GO, K_SEARCH_CLEAR = 35, 36, 37   # 편집기 검색창, 찾기, 지우기
WS_POOL, WS_TAB, WS_FTREE, WS_FTYPE, WS_FPROF, WS_PAGE = range(14000, 14006)   # 공방 선택(Pool+1)·탭·필터·쪽
WS_EDIT_POOL, WS_TYPE_BUF, WS_NAME_SET, WS_DIALOG = range(14006, 14010)   # 적용 전 입력(대상 Pool+1, 유형+1, 이름 입력 여부), 확인창
WS_OV = 14010                           # 공방 추가 겹침 ID
WS_LEAVE = 3  # WS_DIALOG 1 붙여넣기, 2 초기화, 3 미적용 이름·유형 이탈
WK_FTREE, WK_FTYPE, WK_FPROF, WK_SEARCH, WK_FIND, WK_CLEAR, WK_PREV, WK_NEXT, WK_OK, WK_CANCEL, WK_REVERT = range(11)
WK_UCOST, WK_WAGE = 11, 12          # 승급 비용·주급 글자 상자(바로 저장)
WK_LV, WK_LV_UP = 13, 14            # 레벨 숫자 상자(입력 보관), 레벨 올리기
WK_UXP = 15                         # 승급 경험치 글자 상자(바로 저장)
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
SET_M_RESET, SET_M_LOAD, SET_M_SYNC, SET_M_SAVE, SET_M_DEL, SET_M_NEW = 1, 2, 3, 4, 5, 6   # 설정 화면 확인창(NEW: 새 이름이 목록의 이름과 같음)
K_SET_TREE_DOWN, K_SET_TREE_UP, K_SET_DOWN100, K_SET_UP100 = 7, 8, 9, 10
K_SET_TOGGLE, K_SET_DOWN, K_SET_UP, K_SET_RESET, K_SET_BACK, K_SET_OK, K_SET_CANCEL = range(7)
NOTE_NEWS, NOTE_BAD, NOTE_ME = 0x1A2F6B, 0x8A1C00, 0x6E3400      # 양피지 화면·메뉴 위 알림 글자색(wbmerge/oso_ui.py와 같은 값, 최종 검수 2차 V035)
V_OV = 14340                            # 미리보기 겹침 ID(설정 버튼 구역과 분리)
UI_STATUS_OV = 14341                    # 왼쪽 위 상태 줄 글자의 겹침 번호(with_status가 그릴 때마다 다시 적는다)
UI_WS_PREVIEW_OV = 4448
PRESETS, PRESET_NODES = 3, 40
PN_STRIDE = 4 + 1 + 1 + EQUIP_SLOTS + len(STAT_ROWS)    # 자식 4, 유형, 장비 표시, 착용 칸, 능력치
PN_CHILD, PN_TYPE, PN_EQSET, PN_EQUIP, PN_STATS = 0, 4, 5, 6, 6 + EQUIP_SLOTS
PS_BASE, PS_META = 9500, 3                                  # 사용 여부, 노드 수, Root 번호 + 1
PS_STRIDE = PS_META + PRESET_NODES * PN_STRIDE
PSF_BASE = 14600                                            # 프리셋 노드의 화기 숙련(슬롯 x PRESET_NODES + 노드)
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
    'not_ready': '{!}병종 공방 데이터에 오류가 있어 열 수 없습니다. 메인의 검증 센터에서 문제 트리를 고치거나, 진입 메뉴의 "데이터 오류: 전체 초기화"를 쓰십시오',
    'status': '{!}병종 공방 상태: {s1}, 데이터 버전 {reg0}, 트리 {reg2}개, 병종 자리 {reg3}개, 데이터 오류 {reg4}개',
    'st_on': '{!}사용 중',
    'st_off': '{!}끔',
    'sample': '{!}시험 병종 {s1} / 편집 {reg1} / 몸통 {s2} / 발 {s3}',
    'none': '{!}없음',
    'sample_name': '{!}공방 시험병',
    'sample_done': '{!}시험 병종 편집과 3명 추가 완료',
    'injected': '{!}오류 데이터를 넣었습니다',
    'reset_done': '{!}병종 공방 초기화 완료',
    'toggled': '{!}병종 공방 사용 상태 {reg0}',
    'dflt_lo': '{!}트리{reg0} 병종 0{reg1}',
    'dflt_hi': '{!}트리{reg0} 병종 {reg1}',
    'dflt_res_lo': '{!}예비 병종 0{reg1}',
    'dflt_res_hi': '{!}예비 병종 {reg1}',
    'ws_title': '{!}병종 편집',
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
    'ws_count': '{!}{reg1}개 중 {reg2}번째',
    'ws_none': '{!}조건에 맞는 병종이 없습니다. 필터나 검색을 바꾸십시오',
    **{f't_filter{j}': '{!}보기: ' + n.replace('·', '/') for j, n in enumerate(T_FILTERS)},
    't_none': '{!}조건에 맞는 트리가 없습니다',
    'ws_tree': '{!}트리 {reg1}',
    'ws_reserve': '{!}완료',     # 옛 이름 그대로 다시 씀(번호 유지): 설정 화면의 복귀 버튼
    'ws_apply': '{!}이름/유형 적용',
    'ws_revert': '{!}입력 되돌리기',
    'ws_dirty': '{!}* 이름/유형 미적용. 다른 병종 선택 시 취소됩니다',
    'up_none': '{!}(승급 대상 없음)',
    'ws_ucost': '{!}승급 비용(1명)',
    'ws_ucost_hint': '{!}처음 값 {reg2} / 0 = 기본 {reg1}',
    'ws_wage': '{!}주급',
    'ws_wage_hint': '{!}처음 값 {reg1} / 0 = 게임 기본',
    'ws_level': '{!}레벨(지금 {reg1})',
    'ws_search_lbl': '{!}이름 검색',
    'ws_name_lbl': '{!}이름',
    'ws_type_lbl': '{!}유형',
    'ws_lv_up': '{!}레벨 올리기',
    'ws_lv_hint': '{!}{reg1}',     # 옛 이름 그대로 다시 씀(번호 유지): 글자 상자에 써넣는 숫자
    'ws_uxp': '{!}승급 경험치',
    'ws_uxp_hint': '{!}처음 값 {reg1} / 0 = 게임 기본',
    'ws_lv_low': '{!}레벨은 낮출 수 없습니다(지금 {reg1}). 엔진에 레벨을 내리는 연산이 없습니다',
    'ws_lv_done': '{!}{s1}: 레벨 {reg1}',
    'ws_applied': '{!}이름/유형을 적용했습니다',
    'ws_nothing': '{!}바꾼 내용이 없습니다',
    'ws_discarded': '{!}다른 병종을 골라 적용하지 않은 이름/유형 입력을 버렸습니다',
    'ws_confirm_paste': '{!}{s2}의 이름, 유형, 장비, 능력치, 비용, 레벨, 병과를 {s1}에 덮어씁니다.^되돌릴 수 없습니다.',
    'ws_confirm_reset': '{!}{s1}의 이름, 유형, 장비, 승급 비용, 주급, 목표 레벨, 승급 경험치,^직접 고른 병과를 기본값으로 되돌립니다.^되돌릴 수 없습니다.',
    'ws_ok': '{!}실행',
    'search_hint': '{!}이름 검색',
    'status_line': '{!}{s15}',
    't_prev': '{!}이전',
    't_next': '{!}다음',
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
    'ws_close': '{!}뒤로',
    'ws_src_set': '{!}복제 원본: {s1}',
    'ws_no_src': '{!}복제 원본을 먼저 지정하십시오',
    'ws_same': '{!}원본과 같은 병종입니다',
    'ws_empty': '{!}이름이 비어 있습니다',
    'ws_cloned': '{!}복제 완료: {s1}',
    'ws_was_reset': '{!}병종 초기화 완료',
    **{f'type{j}': '{!}' + name for j, name in enumerate(TYPE_NAMES)},
    'ws_equip': '{!}장비 편집',
    'eq_default_done': '{!}기본 장비로 되돌렸습니다',
    **{f'ench{j}': '{!}' + e[0] for j, e in enumerate(ENCHANTS)},
    'x_title': '{!}장비 편집: {s1}', 'x_default': '{!}기본 장비로', 'x_cancel': '{!}취소', 'x_apply': '{!}적용',
    'x_cand_w': '{!}후보: 무기', 'x_cand': '{!}후보: {s2}', 'x_ench': '{!}강화', 'x_find': '{!}이름 찾기', 'x_clear': '{!}검색 지우기',
    'x_prev': '{!}이전', 'x_next': '{!}다음', 'x_page': '{!}{reg4} / {reg5} 쪽, {reg3}개',
    'x_none': '{!}조건에 맞는 아이템이 없습니다', 'x_sel': '{!}선택한 칸: {s3}', 'x_name': '{!}{s1}', 'x_prename': '{!}{s4} {s1}',
    'x_imod_hint': '{!}강화(접두사)를 바꾸면 바로 적용됩니다', 'x_strip': '{!}벗기기',
    'x_empty': '{!}빈칸입니다.^가운데 후보를 누르면 입힙니다.',
    'x_help': '{!}왼쪽에서 칸을 고르고^가운데 후보를 누르면 바로 입힙니다.^위쪽 강화 등급이 붙습니다(미지원은 기본).^칸과 후보에 마우스를 올리면 능력치가 나옵니다.',
    'x_slot_label': '{!}{s5}',
    **{f'x_pre{i}': '{!}' + IM.IMODS[i][1] for i in range(1, IM.N_IMODS)},
    **{f'x_im{i}': '{!}강화: ' + IM.label(i) for i in range(IM.N_IMODS)},
    **{f'ench_s{j}': '{!}' + e[0].split(' (')[0] for j, e in enumerate(ENCHANTS)},
    'eq_cancelled': '{!}장비 편집을 취소했습니다',
    **{f'eq_group{j}': '{!}' + g[0] for j, g in enumerate(EQ_GROUPS)},
    's01_title': '{!}병종 공방 메인',
    's01_summary': '{!}트리 {reg1} / {reg2}개   편집한 병종 {reg3} / {reg4}개',
    's01_valid': '{!}검증 상태: 유효',
    's01_invalid': '{!}검증 상태: 오류 {reg5}개^검증 센터에서 문제 트리를 고치십시오. 고칠 수 없으면 진입 메뉴의 "데이터 오류: 전체 초기화"를 쓰십시오.',
    's01_trees': '{!}트리 관리',
    's01_workshop': '{!}병종 편집',
    's01_validate': '{!}전체 검증',
    's01_camp': '{!}뒤로',
    's01_checked': '{!}검증 완료: 오류 {reg0}개',
    's10_title': '{!}트리 관리',
    **{f's10_row{j}': f'{{!}}트리 {j + 1}' for j in range(TREES)},
    's10_mark': '{!}>',
    's10_detail': '{!}{s5}^시작 병종: {s1}^노드 {reg2}개, 편집 {reg3}개',
    's10_open': '{!}병종 편집',
    's10_reset': '{!}트리 병종 초기화',
    's10_back': '{!}뒤로',
    's10_confirm_title': '{!}트리 병종 초기화',
    's10_confirm': '{!}트리 {reg1}의 병종 {reg2}개를 기본값으로 되돌립니다.^이름, 유형, 장비가 바뀌고 되돌릴 수 없습니다.^부대의 병력 수는 바뀌지 않습니다.',
    's10_ok': '{!}초기화',
    's10_cancel': '{!}취소',
    's10_done': '{!}트리 {reg1}의 병종을 초기화했습니다',
    's10_edit': '{!}트리 편집',
    'name5': '{!}{s5}',
    's10_rename': '{!}이름 변경',
    's10_clear': '{!}트리 비우기',
    's10_clone': '{!}다른 트리로 복제',
    's10_rename_prompt': '{!}{s5}의 새 이름을 입력하고 적용을 누르십시오',
    's10_rename_ok': '{!}적용',
    's10_renamed': '{!}트리 이름을 바꿨습니다',
    's10_clear_confirm': '{!}{s5}의 노드 {reg2}개를 모두 트리에서 뺍니다.^병종의 이름과 장비는 남고, 이 트리의 모집은 꺼집니다.^되돌릴 수 없습니다.',
    's10_clear_ok': '{!}트리 비우기',
    's10_cleared': '{!}트리를 비웠습니다',
    's10_clone_prompt': '{!}{s5}를 복제할 트리를 왼쪽에서 고르십시오.^대상 트리는 비어 있어야 합니다.',
    's10_cloned': '{!}트리를 복제했습니다',
    't_err1': '{!}대상 트리가 비어 있지 않습니다. 먼저 트리 비우기를 하십시오',
    't_err2': '{!}트리에 넣지 않은 빈 병종 자리가 부족합니다',
    't_err3': '{!}같은 트리로는 복제할 수 없습니다',
    's01_help': '{!}도움말',
    's01_preset': '{!}프리셋',
    's01_active': '{!}활성 트리: {s5}',
    't_page': '{!}슬롯 {reg1}: {s6}',     # 프리셋 슬롯 버튼(찬 슬롯)의 문구. 어디서도 안 쓰던 레코드(옛 '다음 트리 쪽')의 내용만 바꿔 쓴다: 레코드 이름·번호는 그대로(DSN-36 다)
    'set_tree_down': '{!}트리 수 -1',
    'set_tree_up': '{!}트리 수 +1',
    'set_tree_limit': '{!}트리 수는 1~20개입니다',
    'set_tree_busy': '{!}마지막 트리가 비어 있어야 줄일 수 있습니다. 트리 관리에서 비우십시오',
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
    'p_empty': '{!}슬롯 {reg1}: 빈 슬롯',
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
    'p_err2': '{!}대상 트리가 비어 있지 않습니다. 먼저 트리 비우기를 하십시오',
    'p_err3': '{!}트리에 넣지 않은 빈 병종 자리가 부족합니다',
    'p_err4': '{!}프리셋은 노드 40개까지 저장합니다',
    'p_err5': '{!}빈 트리는 저장할 수 없습니다',
    'set_title': '{!}병종 공방 설정',
    'set_info': '{!}병종 공방 사용: {s1}^기본 모집 비용: {reg1} 디나르(트리별 비용이 없을 때)^트리 수: {reg2}개(1~20)',
    'set_on': '{!}켬',
    'set_off': '{!}끔',
    'set_toggle': '{!}사용 켜기/끄기',
    'set_down': '{!}기본 비용 -10',
    'set_up': '{!}기본 비용 +10',
    'set_reset': '{!}병종 공방 전체 초기화',
    'set_confirm': '{!}모든 트리, 병종 프로필, 모집 설정을 처음 상태로 되돌립니다.^프리셋 슬롯과 부대의 병력 수는 바뀌지 않습니다.^되돌릴 수 없습니다.',
    'set_reset_ok': '{!}전체 초기화',
    'ws_preview': '{!}미리보기',
    'v_title': '{!}미리보기: {s1}',
    'v_head': '{!}유형 {s2}, 레벨 {reg1}',
    'v_attr': '{!}근력 {reg1}  민첩 {reg2}  지력 {reg3}  매력 {reg4}',
    'v_prof': '{!}한손 무기 {reg1}  양손 무기 {reg2}  장병기 {reg3}^활 {reg4}  쇠뇌 {reg5}  투척 무기 {reg6}  화기 {reg7}',
    'v_skill': '{!}강인함 {reg1}  타격술 {reg2}  투척술 {reg3}^궁술 {reg4}  무기 숙련 {reg5}  방패 {reg6}^육상 {reg7}  승마술 {reg8}  기마 궁술 {reg9}',
    'v_item': '{!}{s3}: {s4}',
    **{f'slotname{j}': '{!}' + n for j, n in enumerate(SLOT_NAMES)},
    'h_title': '{!}병종 공방 도움말',
    'h_text': '{!}트리 관리: 트리를 고르고 편집, 이름 변경, 활성 지정, 비우기, 복제를 합니다.^트리 편집기: 공방 병종의 계통은 여기서 확인합니다. 노드를 연결한 뒤 적용합니다. 맨 위가 시작 병종입니다.^병종 편집: 필터와 검색으로 병종을 골라 이름, 유형, 비용, 주급, 경험치, 레벨, 장비, 능력치를 바꿉니다.^전용 승급: 부대 화면에서 첫째, 둘째 대상으로 바로 승급하며, 셋째, 넷째 대상은 여기서 승급합니다.^모집: 트리별로 모집을 켜고 비용을 정한 뒤 시작 병종을 모집합니다.^검증 센터: 트리 상태를 확인하고 문제 트리의 편집기로 이동합니다.^프리셋: 트리 구성을 슬롯 3개에 저장하고 빈 트리로 불러옵니다.^설정: 사용 켜기/끄기, 기본 모집 비용, 트리 수(1~20), 공용 파일과 자동 동기화를 관리합니다.^^검색은 글자 입력 후 이름 찾기를 눌러야 적용됩니다. 병종 자리는 미리 만든 병종 270개입니다.^적용한 변경은 게임을 저장해야 세이브에 남으며, 공용 파일 자동 동기화를 켜면 파일에도 저장됩니다.^최근 실행 결과는 화면 왼쪽 위에 한 번 표시됩니다.',
    'e_title': '{!}트리 편집기: {s5}',
    'e_title_dirty': '{!}트리 편집기: {s5} * 적용 안 됨',
    'e_root_ok': '{!}시작 병종: {s1}   미연결 {reg2}개',
    'e_root_none': '{!}시작 병종 없음(초안)   미연결 {reg2}개',
    'e_list': '{!}병종 공방: 데이터 오류가 있어 공용 파일에 저장하지 않았습니다',     # 옛 이름 그대로 다시 씀(번호 유지): 게임 저장 때 자동 동기화가 쓰지 못한 알림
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
    'e_nosel': '{!}왼쪽 목록에서 노드를 선택하십시오',
    'e_detail': '{!}{s1}^유형 {s2}^레벨 {reg1}^부모 {reg2} / 대상 {reg3}',
    'e_add': '{!}노드 추가',
    'e_link': '{!}연결',
    'e_unlink': '{!}분리',
    'e_remove': '{!}트리에서 제거',
    'e_root': '{!}시작 병종 지정',
    'e_troop': '{!}병종 편집',
    'e_check': '{!}검증',
    'e_apply': '{!}적용',
    'e_back': '{!}뒤로',
    'e_cancel': '{!}취소',
    'e_prompt_add': '{!}왼쪽에서 트리에 넣을 병종을 고르십시오',
    'e_prompt_connect': '{!}{s1} -> 승급 대상을 왼쪽에서 고르십시오',
    'e_prompt_disconnect': '{!}{s1}에서 끊을 대상을 왼쪽에서 고르십시오',
    'e_confirm_remove': '{!}{s1}을(를) 이 트리에서 제거합니다.^연결된 승급 관계도 함께 지워집니다.^병종의 이름과 장비는 유지됩니다.',
    'e_confirm_remove_ok': '{!}노드 제거',
    'e_confirm_root': '{!}{s1}을(를) 시작 병종으로 지정합니다.^기존 시작 병종은 트리에 남습니다.',
    'e_confirm_root_ok': '{!}시작 병종 교체',
    'e_confirm_leave': '{!}적용하지 않은 변경이 있습니다.',
    'e_leave_save': '{!}적용 후 이동',
    'e_leave_discard': '{!}변경 버리기',
    'e_leave_stay': '{!}머무르기',
    'e_need_sel': '{!}먼저 노드를 선택하십시오',
    'e_applied': '{!}적용했습니다. 게임을 저장해야 세이브에 남습니다',
    'e_checked': '{!}검증: 손상 {reg0}개, 시작 병종 없음 {reg1}, 미연결 {reg2}개',
    'e_linked': '{!}연결했습니다',
    's01_upgrade': '{!}전용 승급',
    'u_title': '{!}전용 승급',
    'u_list': '{!}부대 병종 (승급 가능 / 인원)',
    'u_none': '{!}부대에 병종 공방 병종이 없습니다',
    'u_row': '{!}{reg1} / {reg2}',
    'u_nosel': '{!}왼쪽에서 승급할 병종을 고르십시오',
    'u_info': '{!}{s1}^인원 {reg1}, 부상 {reg2}^승급 가능 {reg3}^1명당 {reg4} 디나르',
    'u_targets': '{!}승급 대상',
    'u_no_target': '{!}승급 대상 없음(말단). 트리 편집기에서 연결하십시오',
    'u_mark': '{!}[선택]',
    'u_qty': '{!}수량 {reg1} / 최대 {reg2}',
    'u_total': '{!}합계 {reg1} 디나르 / 소지금 {reg2} 디나르',
    'u_minus': '{!}-1',
    'u_plus': '{!}+1',
    'u_max': '{!}최대',
    'u_do': '{!}승급',
    'u_done': '{!}{s1} {reg1}명을 {s2}(으)로 승급했습니다',
    'u_need_target': '{!}승급 대상을 먼저 고르십시오',
    'u_err1': '{!}부대에 해당 병종이 없습니다',
    'u_err2': '{!}트리에 연결된 승급 대상이 아닙니다',
    'u_err3': '{!}승급 가능 수, 건강한 인원 또는 소지금이 부족합니다',
    's01_recruit': '{!}모집',
    's01_check': '{!}검증 센터',
    'ws_stats': '{!}능력치 편집',
    **{f'stat{j}': f'{{!}}{STAT_SHOWN.get(r[2], r[2])} ({r[4]}~{r[5]})' for j, r in enumerate(STAT_ALL)},
    **{f'stab{j}': '{!}' + t[0] for j, t in enumerate(STAT_TABS)},
    's_title': '{!}능력치 편집: {s1}',
    's_title_dirty': '{!}능력치 편집: {s1} * 적용 안 됨',
    's_minus': '{!}-',
    's_plus': '{!}+',
    's_apply': '{!}적용',
    's_revert': '{!}되돌리기',
    's_back': '{!}뒤로',
    's_applied': '{!}능력치를 적용했습니다. 게임을 저장해야 세이브에 남습니다',
    's_limit': '{!}{reg2}~{reg3} 범위를 벗어날 수 없습니다',
    'r_title': '{!}모집',
    'r_info': '{!}{s5}^시작 병종: {s1}^모집: {s2}^1명당 {reg2} 디나르',
    'r_on': '{!}켬',
    'r_off': '{!}끔',
    'r_toggle': '{!}켜기/끄기',
    'r_cost': '{!}비용 {reg1} 디나르',
    'r_cost_down': '{!}비용 -10',
    'r_cost_up': '{!}비용 +10',
    'r_qty': '{!}수량 {reg1}',
    'r_qty_down': '{!}수량 -1',
    'r_qty_up': '{!}수량 +1',
    'r_total': '{!}합계 {reg1} 디나르 / 소지금 {reg2} 디나르 / 빈자리 {reg3}',
    'r_do': '{!}모집',
    'r_confirm_text': '{!}{s1} {reg1}명을 모집합니다.^합계 {reg2} 디나르를 지불합니다.^부대 인원 {reg3} -> {reg4}',
    'r_confirm': '{!}모집 확정',
    'r_done': '{!}{s1} {reg1}명을 모집했습니다',
    'r_err1': '{!}이 트리의 모집이 꺼져 있습니다',
    'r_err2': '{!}시작 병종이 없는 트리는 모집할 수 없습니다',
    'r_err3': '{!}수량이 1 미만이거나 부대 빈자리가 부족합니다',
    'r_err4': '{!}소지금이 부족합니다',
    'c_title': '{!}검증 센터',
    'c_summary': '{!}전체 {s1}, 손상 {reg1}개    이 쪽 미연결 {reg2}개',
    'c_valid': '{!}유효',
    'c_invalid': '{!}오류',
    'c_row': '{!}{s5}: 노드 {reg2}개, 시작 {s1}, 미연결 {reg3}개, 손상 {reg4}개',
    'c_edit': '{!}편집',
    'c_recheck': '{!}다시 검증',
    'e_no_candidates': '{!}고를 수 있는 병종이 없습니다',
    'e_no_children': '{!}끊을 승급 대상이 없습니다(말단)',
    'e_already_root': '{!}이미 이 트리의 시작 병종입니다',
    'e_root_has_parent': '{!}부모가 있는 노드는 시작 병종이 될 수 없습니다. 먼저 분리하십시오',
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
    'xk_f': '{!}f{reg1}',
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
    'x_sync_on': '{!}이 세이브의 자동 동기화: 켬 - 대상 [{s2}]^불러올 때 이 파일을 적용하고, 저장할 때 이 파일에 기록합니다',
    'x_sync_off': '{!}이 세이브의 자동 동기화: 끔',
    'x_count': '{!}파일 {reg1} / {reg2}개',
    'x_nofiles': '{!}저장된 공용 파일이 없습니다. 아래에 이름을 넣고 저장하십시오',
    'x_save': '{!}선택 파일에 저장',
    'x_load': '{!}선택 파일 불러오기',
    'x_sync_btn_on': '{!}자동 동기화 켜기',
    'x_sync_btn_off': '{!}자동 동기화 끄기',
    'x_del': '{!}선택 파일 삭제',
    'x_new_lbl': '{!}새 파일 이름',
    'x_new': '{!}새 이름으로 저장',
    'x_saved': '{!}[{s3}] 파일에 저장했습니다',
    'x_not_saved': '{!}데이터 오류가 있어 공용 파일에 저장하지 않았습니다',
    'x_loaded': '{!}[{s3}] 파일의 트리, 병종, 설정을 불러왔습니다',
    'x_auto_loaded': '{!}병종 공방: 공용 파일의 트리, 병종, 설정을 적용했습니다',
    'x_nofile': '{!}공용 파일이 없거나 데이터 버전이 맞지 않습니다',
    'x_confirm': '{!}[{s3}] 파일의 트리, 병종 이름/유형/장비/능력치, 모집/프리셋/설정으로^지금 데이터를 덮어씁니다. 되돌릴 수 없습니다.^부대의 병력 수는 바뀌지 않습니다.',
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
    'x_full': '{!}공용 파일은 최대 {reg1}개입니다. 목록에서 파일을 골라 덮어쓰거나 지우십시오',
    'x_noname': '{!}새 파일 이름을 넣으십시오',
    'x_nosel': '{!}먼저 목록에서 파일을 고르십시오',
    'party_tree_path': '{!}공방 병종은 국가 계통도에 포함되지 않습니다.^전체 계통은 야영에서 병종 공방을 열고 트리 관리와 트리 편집을 차례로 누르십시오.',
    'ws_leave': '{!}이름 또는 유형을 아직 적용하지 않았습니다.^변경을 버리고 병종 공방 메인으로 돌아갈까요?',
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
              ('s_buf', S_BUF, S_BUF + len(STAT_ALL)), ('s_ov', S_OV, S_OV + S_KEYS), ('r_ov', R_OV, R_OV + R_KEYS),
              ('c_ov', C_OV, C_OV + C_KEYS), ('r_base', R_BASE, R_BASE + MAX_TREES * R_STRIDE),
              ('eq_snap', EQ_SNAP, EQ_SNAP + EQ_SNAP_LEN), ('clone_map', CLONE_MAP, CLONE_MAP + POOL),
              ('settings', SET_COST, UI_SET_MODE + 1), ('p_ov', P_OV, P_OV + P_KEYS), ('set_ov', SET_OV, SET_OV + SET_KEYS),
              ('v_ov', V_OV, V_OV + 1), ('status_ov', UI_STATUS_OV, UI_STATUS_OV + 1), ('presets', PS_BASE, PS_BASE + PRESETS * PS_STRIDE), ('presets_firearm', PSF_BASE, PSF_BASE + PRESETS * PRESET_NODES),
              ('old_r_base', OLD_R_BASE, OLD_R_BASE + TREES * R_STRIDE), ('ws', WS_POOL, WS_DIALOG + 1),
              ('ws_ov', WS_OV, WS_OV + WS_KEYS), ('ws_map', WS_MAP, WS_MAP + POOL),
              ('t_map', T_FILTER, T_MAP + MAX_TREES), ('t_ov', T_OV, T_OV + T_KEYS), ('shared', X_DONE, X_SEL + 1), ('x_map', X_MAP, X_PENDING + 1),
              ('equip_editor', EQX, X_END), ('leaf', LEAF_VIEW, LEAF_BUSY + 1), ('up_wage', UW_BASE, UW_BASE + POOL * UW_STRIDE),
              ('level', LV_BASE, LV_BASE + POOL), ('upgrade_xp', UXP_BASE, UXP_BASE + POOL), ('class', CLS_BASE, CLS_BASE + POOL), ('e_from', E_FROM, E_FROM + 1), ('ws_lv', WS_LV_BUF, WS_LV_POOL + 1)]
    ranges.sort(key=lambda r: r[1])
    for (n1, a1, b1), (n2, a2, b2) in zip(ranges, ranges[1:]):
        if a2 < b1:
            raise SystemExit(f'슬롯 구역 겹침: {n1} {a1}~{b1 - 1} / {n2} {a2}~{b2 - 1}')


# 공용 파일에 두는 데이터 병종 슬롯 구역 [시작, 끝). 화면·임시 구역은 넣지 않는다.
SHARED_RANGES = ((S_ENABLED, S_TREES + 1), (TREE_BASE, TREE_BASE + TREES * TREE_STRIDE),
                 (PROFILE_BASE, PROFILE_BASE + POOL * PROFILE_STRIDE), (G_TREE_BASE, G_TREE_BASE + MAX_TREES),
                 (G_NODE_BASE, G_NODE_BASE + POOL * G_NODE_STRIDE), (R_BASE, R_BASE + MAX_TREES * R_STRIDE),
                 (SET_COST, SET_COST + 1), (ACTIVE_TREE, ACTIVE_TREE + 1), (PS_BASE, PS_BASE + PRESETS * PS_STRIDE),
                 (UW_BASE, UW_BASE + POOL * UW_STRIDE), (LV_BASE, LV_BASE + POOL),
                 (UXP_BASE, UXP_BASE + POOL), (CLS_BASE, CLS_BASE + POOL), (PSF_BASE, PSF_BASE + PRESETS * PRESET_NODES))
X_KEY, X_VAL = 20, 21       # 키와 이름 문자열 레지스터(화면 문구가 쓰는 s1~s15와 분리)

def ops_of(o):
    """연산 이름 → 번호 표로 연산 한 줄을 만드는 도우미(모든 화면·스크립트가 같이 쓴다)."""
    def op(name, *args):
        return (o[name], *args)
    return op


def ui_ops(o):
    """화면 도우미: (연산 한 줄, 겹침 자리 놓기)."""
    op = ops_of(o)

    def place(ov, x, y):
        return [op('position_set_x', 1, x), op('position_set_y', 1, y), op('overlay_set_position', ov, 1)]
    return op, place

# Esc가 누르는 버튼(앞의 것부터): 취소·남기 → 뒤로
ESC_SLOTS = dict(workshop=(WS_OV + WK_CANCEL, UI_OVERLAY + OV_CLOSE), main=(UI_SCREEN_OV + S01_CAMP,), trees=(UI_SCREEN_OV + S10_CANCEL, UI_SCREEN_OV + S10_BACK),
                 editor=(E_OV + K_CANCEL, E_OV + K_BACK), upgrade=(U_OV + K_U_BACK,), stats=(S_OV + K_S_STAY, S_OV + K_S_BACK), recruit=(R_OV + K_R_CANCEL, R_OV + K_R_BACK),
                 check=(C_OV + K_C_BACK,), help=(UI_SCREEN_OV + 21,), presets=(P_OV + K_P_CANCEL, P_OV + K_P_BACK), settings=(SET_OV + K_SET_CANCEL, SET_OV + K_SET_BACK), preview=(V_OV,))
