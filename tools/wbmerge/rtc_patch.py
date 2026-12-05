"""전장 지휘(RTC, RTS식 카메라와 명령) 생성기(빌드 19단계, docs/rtc/). 18단계(DFES) 뒤 모듈의 txt에 붙인다.

사용: py -I -X utf8 rtc_patch.py <입력 모듈> <출력 폴더>

전투 중 F10으로 자유 카메라를 켜고, 카메라를 움직이며 숫자 키로 대형을 고르고, 지면을 왼쪽 클릭해 그 자리로 보낸다.
- 목록 끝에만 더한다: 스크립트, 빠른 문자열, 화면 2(prsnt_rtc_cam·prsnt_rtc_settings), 변수(base 2800), 병종 1(대역 전용 trp_rtc_decoy, RTC_DECOY=0이면 없음).
  메뉴·단순 트리거는 더하지 않는다.
- 전투 템플릿 TARGETS의 트리거 목록 끝에 트리거 5개(시작 때 설정 읽기, F10 켜기, 원본 명령 지도를 닫은 뒤 이어 가기, 끈 뒤 F10을 떼면 다시 켤 수 있게,
  켜 있는 동안 숨긴 몸 지키기). 살아 있을 때 켜면 몸(타던 말 포함)을 투명·무물리로 장면 구석 땅속에 두고 끄면 되돌린다.
- 모드 옵션 화면(prsnt_mod_options)의 불러오기 끝에 '전장 지휘' 버튼, 이벤트 앞에 그 분기.
- 켜기·끄기는 세이브 밖 rtcconfig.json(키 off, 없으면 켜짐)에 둔다. 세이브에 남는 값은 변수뿐이고 전투가 시작할 때 다시 정해진다.
- 클릭 이동은 원본 전투 지도(prsnt_battle)가 지도를 클릭했을 때 쓰는 연산(대형별 고수 명령과 PoP 대형 처리)을 빌드 때 떼어 와 쓴다.
  돌격·정지는 원본 명령 패널 스크립트(team_give_order_from_order_panel)를 부른다.
설계와 결정은 docs/rtc/README.md·RTC_02_IMPLEMENTATION.md."""
import argparse
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from wbfmt import read_lines, write_lines, load_names, block_tokens, parse_block  # noqa: E402
from port_items import split_tail, PortError, KINDS  # noqa: E402
from pf_settings import txt, font_ok  # noqa: E402
from pf_hooks import assemble, sym, blocks_from, opname, is_open, NEG, OR  # noqa: E402
import port_features as pf  # noqa: E402
import oso_ui as U  # noqa: E402

BASE = 2800
# 대역 병사: 켤 때 플레이어 자리에 AI 대역을 만들어 싸우게 한다. 기본으로 넣고, RTC_DECOY=0이면 빼서 몸만 숨긴다.
# 2026-12-05 게임 내 확인: trp_player로 만든 대역이 있으면 숫자 키 대형 고르기가 듣지 않고, 대역을 agent_fade_out으로 지우면
# 전투 결과에 플레이어가 '1 사망'으로 잡히며 사망 카메라가 켜졌다. 부대 안 영웅으로 만들어도 지우면 그 영웅이 '사망'으로 잡혔다
# (일반 병종으로 만든 시험판은 대형 고르기·끄기가 정상). 2026-12-06 사용자 결정: 대역 전용 병종(DECOY_TRP)을 병종 목록 끝에 더하고,
# 켤 때마다 플레이어의 이름·속성·스킬·숙련·병과·장비(0~9칸, 개조 포함)·얼굴·성별을 복사해 만든다. 어느 부대에도 들지 않는다
DECOY = os.environ.get('RTC_DECOY', '1') != '0'
DECOY_TRP = 'trp_rtc_decoy'
DECOY_MODEL = 'trp_dfes_store'            # 빈 영웅 병종 레코드(18단계 끝)를 본떠 이름·세력만 바꾼다
DECOY_FACE_S = 38                         # 얼굴 키를 잠깐 담는 문자열 레지스터(s40~는 키 이름)
# 전투가 끝날 때 원본 사상자 집계(count_mission_casualties_from_agents)는 모든 에이전트를 돌며 살아 있지 않은 아군을 동맹 사상자로,
# 소속이 플레이어 부대가 아닌 아군이 있으면 동맹과 함께 싸운 것으로 센다. agent_fade_out으로 지운 대역도 여기에 걸려
# 결과 화면에 '동맹 사상자: (플레이어 이름) n 사망'이 찍혔다(2026-12-06 게임 내 확인, F10 두 번 → 2 사망). 둘째 순회 첫머리에서 대역 병종을 건너뛴다
CASUALTY = 'count_mission_casualties_from_agents'
CASUALTY_SKIP = ['agent_get_troop_id :l12 :l1', f'!eq :l12 {DECOY_TRP}']
# 전투 결과의 처치 수(PoP pf_print_kill_count_to_s0_new, 원본 print_kill_count_to_s0)는 같은 편 영웅 에이전트마다 한 줄을 적는다. 대역은 영웅 병종이고
# 플레이어 이름을 복사해 'Velkaressia(아군): 2'처럼 따로 찍혔고, 그 처치는 플레이어 누적 기록(병종 슬롯 199·179·401·402)에 들지 않았다(2026-12-06 fin25 게임 확인).
# 사용자 결정: 플레이어 처치로 합친다. 본 순회 앞에서 대역의 처치·기절 수를 :l20·:l21에 모으고, 본 순회에서는 대역을 건너뛰고 플레이어 몫에 더한다
KILLS = ('print_kill_count_to_s0', 'pf_print_kill_count_to_s0_new')
KILL_SUM = ['assign :l20 0', 'assign :l21 0', 'try_for_agents :l22', 'agent_get_troop_id :l23 :l22', f'eq :l23 {DECOY_TRP}',
            'agent_get_kill_count :l24 :l22', 'agent_get_kill_count :l25 :l22 1', 'val_add :l20 :l24', 'val_add :l21 :l25', 'end_try']


def kills_plan(ss):
    """처치 수 스크립트의 기호 줄에서 (순회, 병종 줄, 기절 수 줄의 위치, 병종·처치·기절 변수). 모양이 예상과 다르면 None."""
    loops = [k for k, s in enumerate(ss) if s.split()[0] == 'try_for_agents']
    if len(loops) != 1 or any(f':l{n}' in s.split() for s in ss for n in range(20, 26)):
        return None
    a = ss[loops[0]].split()[1]
    tr = [k for k, s in enumerate(ss) if s.split()[:1] == ['agent_get_troop_id'] and s.split()[2:] == [a]]
    kc = [k for k, s in enumerate(ss) if s.split()[:1] == ['agent_get_kill_count'] and s.split()[2:3] == [a]]
    if len(tr) != 1 or len(kc) != 2 or kc[1] != kc[0] + 1 or ss[kc[0]].split()[3:] != [] or ss[kc[1]].split()[3:] != ['1'] \
            or not loops[0] < tr[0] < kc[0]:
        return None
    return loops[0], tr[0], kc[1], ss[tr[0]].split()[1], ss[kc[0]].split()[1], ss[kc[1]].split()[1]


def kills_ops(ops, plan, asm, w):
    lp, tr, kc, t, k, ko = plan
    return (ops[:lp] + asm(KILL_SUM, w) + ops[lp:tr + 1] + asm([f'!eq {t} {DECOY_TRP}'], w) + ops[tr + 1:kc + 1]
            + asm(['try_begin', f'eq {t} trp_player', f'val_add {k} :l20', f'val_add {ko} :l21', 'end_try'], w) + ops[kc + 1:])
EQUIP_SLOTS = 10                          # 장비 칸 0~9(무기 4, 머리, 몸, 발, 손, 말, 음식)
VARS = ['rtc_on', 'rtc_cam', 'rtc_yaw', 'rtc_pitch', 'rtc_mx', 'rtc_my', 'rtc_t', 'rtc_dc', 'rtc_hint', 'rtc_selm',
        'rtc_ui_open', 'rtc_ui_cb', 'rtc_ui_done', 'rtc_t0',
        # 2026-12-05 뒤에 더함(끝에만): 카메라 위치(cm), 숨긴 몸(에이전트·말, 없으면 -1), 몸의 원래 자리(cm)·방향(도)·체력
        'rtc_px', 'rtc_py', 'rtc_pz', 'rtc_ag', 'rtc_ride', 'rtc_hx', 'rtc_hy', 'rtc_hz', 'rtc_hr', 'rtc_hp',
        # 2026-12-05 뒤에 더함(끝에만): 대역 에이전트(없으면 -1), 대역이 쓰러짐(1), 원본 명령 키 뒤 정지 명령까지 남은 프레임
        'rtc_dec', 'rtc_fell', 'rtc_fix',
        # 2026-12-05 뒤에 더함(끝에만): 대역을 만드는 중(1)
        'rtc_spawn']
CAM, SET, MODOPT, BATTLE = 'prsnt_rtc_cam', 'prsnt_rtc_settings', 'prsnt_mod_options', 'prsnt_battle'
SCREENS = [CAM, SET]
# 전투 템플릿(들판, 마을 습격·방어, 공성 3종과 성 안, 은신처). 대결·연습·마을 안 싸움·멀티플레이는 넣지 않는다
TARGETS = ['mst_lead_charge', 'mst_village_attack_bandits', 'mst_village_raid', 'mst_besiege_inner_battle_castle',
           'mst_besiege_inner_battle_town_center', 'mst_castle_attack_walls_defenders_sally', 'mst_castle_attack_walls_belfry',
           'mst_castle_attack_walls_ladder', 'mst_bandit_lair']
# PoP 전투 HUD(읽기 전용 화면). 원본 트리거가 이것들을 다시 열면 입력을 받는 자유 카메라 화면이 닫힌다(작은 지도는 매 프레임).
# 2026-12-05 게임 내 확인: F10 뒤 HUD가 돌아오며 자유 카메라가 풀렸다. 켜 있는 동안 원본의 HUD 여는 블록을 건너뛰게 감싼다
HUD = ['prsnt_killcount', 'prsnt_troop_ratio_bar', 'prsnt_killcount_and_troop_ratio_bar', 'prsnt_mini_map']
KILLCOUNT = HUD[0]
PRSNT_TAG = 21                           # 컴파일된 화면 번호 태그(wbfmt KINDS)
OPEN_BUTTON = (140, 680)            # 모드 옵션 왼쪽 위(오른쪽 위 '기사단 요새' 860, 680의 맞은편)

# 키 번호(DirectInput, header_triggers)
K_F10, K_W, K_S, K_A, K_D = 0x44, 0x11, 0x1F, 0x1E, 0x20
K_LSHIFT, K_RSHIFT, K_LCTRL, K_RCTRL = 0x2A, 0x36, 0x1D, 0x9D
K_LMB, K_RMB, K_WUP, K_WDN = 0xE0, 0xE1, 0xEE, 0xEF
K_DIGIT = [0x02 + k for k in range(9)]   # 1~9 → 대형 0~8
K_ZERO = 0x0B                             # 0 → 전체(grc_everyone 9)
K_LEFT, K_RIGHT, K_PGUP, K_PGDN, K_V, K_B = 0xCB, 0xCD, 0xC9, 0xD1, 0x2F, 0x30
K_FN = [0x3B + k for k in range(8)]      # F1~F8(원본 명령)
K_EQ, K_MINUS = 0x0D, 0x0C                # 원본 '나머지!'·'근처의 병사!'
# 전장 지휘 키는 WSE2 모드용 게임 키(gk_custom_1~)에 둔다: 설정 > 조작 설정에 '전장 지휘: …'로 보이고 사용자가 바꿀 수 있다.
# 기본 키는 원본 전투 키 중 해로운 것(Q 임무 창, G 무기 버리기, C·I·P·L 창, H 방패 버리기, R 시점 전환, X 무기 모드)을 피한다.
# WASD·왼쪽 Shift는 원본 이동·확대와 같지만 숨긴 몸은 물리가 꺼져 움직이지 않는다(2026-12-05 사용자 결정: 조작 설정에서 읽기)
GK_BASE = 75                              # gk_custom_1 (WSE2 SDK header_triggers_addon.py)
CUSTOM = [  # (이름, 조작 설정에 보일 이름, 기본 키, 둘째 키)
    ('toggle', '전장 지휘: 켜기와 끄기', K_F10, -1),
    ('fwd', '전장 지휘: 앞으로', K_W, -1), ('back', '전장 지휘: 뒤로', K_S, -1),
    ('left', '전장 지휘: 왼쪽으로', K_A, -1), ('right', '전장 지휘: 오른쪽으로', K_D, -1),
    ('rotl', '전장 지휘: 왼쪽으로 돌기', K_LEFT, -1), ('rotr', '전장 지휘: 오른쪽으로 돌기', K_RIGHT, -1),
    ('up', '전장 지휘: 높이 올리기', K_PGUP, -1), ('down', '전장 지휘: 높이 내리기', K_PGDN, -1),
    ('fast', '전장 지휘: 빠르게', K_LSHIFT, K_RSHIFT),
    ('charge', '전장 지휘: 돌격', K_V, -1), ('stand', '전장 지휘: 그 자리에 정지', K_B, -1),
]
GK = {k: GK_BASE + i for i, (k, *_) in enumerate(CUSTOM)}
KREG = {k: 40 + i for i, (k, *_) in enumerate(CUSTOM)}     # 키 이름을 담는 문자열 레지스터 s40~
K_TOGGLE, K_ROTL, K_ROTR, K_UP, K_DOWN, K_FAST, K_CHARGE, K_STAND = K_F10, K_LEFT, K_RIGHT, K_PGUP, K_PGDN, K_LSHIFT, K_V, K_B
CUSTOM_MAX = 20                           # module_controls_template.ini에 적는 칸 수(WSE2 틀과 같음)
# 모듈 폴더의 기본 키 파일 이름. WSE2는 module_controls_template.ini를 기본값으로 읽고 module_controls.ini는 읽지 않는다
# (2026-12-05 게임 내 확인: module_controls.ini만 두면 조작 설정에 '키가 지정되지 않음', template 이름으로 두면 기본 키가 나옴)
CONTROLS = 'module_controls_template.ini'
CRLF, LF = chr(13) + chr(10), chr(10)
# 켜 있는 동안 매 프레임 원본 동작을 막는 키(omit_key_once). 숫자 키의 원본 반응은 화면 run에서 막히고(2026-12-05 게임 내 확인: 숫자 1의 원본 '주목'이 사라짐),
# G 무기 버리기·Q 임무 창 같은 몸 동작·창 키와 F1~F8 원본 명령은 화면 run에서 막히지 않았다(2026-12-05 게임 내 확인: F1 두 번에 'Infantry: 여기서 대기!').
# 미션 트리거의 omit_key_once로도 F1~F8은 막히지 않았다(2026-12-05 게임 내 확인). 그래서 켜 있는 동안 원본 명령 키가 눌리면
# 다음 프레임들(ORDER_FIX 중 FIX_AT)에 고른 대형에 '그 자리에 정지'를 다시 내려 덮는다(2026-12-05 사용자 결정: 정지로 덮음).
# 전장 지휘 게임 키에 배정된 키(사용자가 바꾼 키 포함)도 매 프레임 읽어 막는다. Tab·Esc·Backspace는 막지 않는다
FIXED_OMIT = [*K_DIGIT, K_ZERO, *K_FN, K_EQ, K_MINUS, K_LMB, K_RMB, K_WUP, K_WDN]
ORDER_KEYS = [*K_FN, K_EQ, K_MINUS]
ORDER_FIX, FIX_AT = 8, (7, 2)              # 누른 뒤 8프레임을 세며 1·6프레임째에 정지(원본 하위 메뉴의 둘째 키가 늦게 와도 덮게 두 번)
NUM_FROM = 4                              # 고른 대형이 이 수 이상이면 이름 대신 번호(셋째 줄이 오른쪽 아래 체력 막대에 닿지 않게, 2026-12-05 게임 내 확인)
ORD_CHARGE, ORD_STAND = 2, 11            # mordr_charge, mordr_stand_ground

# 카메라 수치(고정 소수 100 = cm, 각도는 도 x 100)
PITCH0, RAISE0 = -3500, 1000             # 켤 때 내려다보는 각도, 몸(눈높이) 위로 올리는 높이(RTS Camera와 같은 10 m)
EYE = 170                                # 몸 위치에서 눈높이(cm)
PITCH_LO, PITCH_HI = -8900, 1000         # 고개 숙임·듦 한계
MIN_H, MAX_H = 150, 15000                # 지면 위 높이 범위
SPEED0, SPEED_H, FAST = 800, 3, 3        # 초당 cm = SPEED0 + 높이 x SPEED_H / 2, Shift면 x FAST
YAW_KEY = 9                              # Q·E: ms마다 도 x 100(초당 90도)
DRAG_YAW, DRAG_PITCH = 18, 12            # 오른쪽 끌기: 화면 1000 단위당 180도, 120도
EDGE = 3                                 # 화면 가장자리 이동 폭(1000 x 750 좌표)
ARM_FRAMES = 3                           # 켠 뒤 이 프레임 수 안에는 F10으로 끄지 않는다(실제 시간이 늘지 않는 경우에도 듣게 프레임으로 센다)
DT0 = 16                                 # 지난 프레임부터 시간이 0으로 읽히면 대신 쓰는 ms
STASH_IN, STASH_DEPTH = 200, 5000        # 숨긴 몸: 장면 경계 왼쪽 아래 구석에서 안쪽으로 2 m, 지면 아래 50 m
RAY_STEP, RAY_N, RAY_MAX, RAY_BISECT = 200, 500, 100000, 8   # 지면 찾기: 2 m씩 1 km까지, 뒤에 반으로 나누기 8번
# 위치 레지스터: 50 원하는 카메라 위치, 51 카메라(회전 포함), 52 마우스, 53 이동 계산, 54 지면, 55·56 장면 경계,
# 57 지면 찾기 결과, 58·59 마우스 광선, 60 지면 비교. 원본 지도 이동 연산은 1·3·60을 쓴다(3 = 목표)
P_WANT, P_CAM, P_MOUSE, P_MOVE, P_GROUND, P_BMIN, P_BMAX, P_HIT, P_R0, P_R1, P_CMP = 50, 51, 52, 53, 54, 55, 56, 57, 58, 59, 61
P_BODY = 62                              # 몸을 옮길 자리
# 대역(spawn_agent)은 소속 부대가 없어(-1) 원본 에이전트 생성 트리거의 부대 조회가 'Invalid Party ID: -1'을 낸다(2026-12-05 게임 내 확인:
# mst_lead_charge 생성 트리거의 agent_reassign_team·party_get_morale). 그런 생성 트리거는 대역을 만드는 동안(rtc_spawn 1) 건너뛰게 조건을 붙인다
SPAWN_TRIGGER = '-25.000000'             # ti_on_agent_spawn
SPAWN_PARTY = ('call_script agent_reassign_team', 'agent_get_party_id ')
SLOT_COURAGE = 16                        # mst_lead_charge 생성 트리거가 계산해 두는 에이전트 슬롯(건너뛰므로 플레이어 값을 옮겨 준다)

TF_CENTER, TF_LEFT, TF_OUTLINE = U.TF_CENTER, U.TF_LEFT, U.TF_OUTLINE
HINT_INK = 0xFFFFFF                      # 힌트 글자: 흰색 + 검은 외곽선(밤 장면에서 검은 글자가 묻혔다, 2026-12-05 게임 내 확인)

KEY_LINES = [
    ('k1', '{s40}: 자유 카메라 켜기와 끄기'),
    ('k2', '{s41} {s43} {s42} {s44}: 이동 ({s49}: 빠르게, 마우스를 화면 가장자리에 대도 이동)'),
    ('k3', '{s45} {s46}: 좌우로 돌기,  오른쪽 버튼을 누른 채 끌기: 시점 돌리기'),
    ('k4', '마우스 휠, {s47} {s48}: 높이'),
    ('k5', '숫자 1~9: 대형 고르기 (Ctrl을 누르면 더하기),  0: 전체'),
    ('k6', '왼쪽 클릭: 고른 대형이 그 지면으로 가서 고수'),
    ('k7', '{s50}: 돌격,  {s51}: 그 자리에 정지'),
]
TEXTS = [
    ('open', '전장 지휘'),
    ('title', '전장 지휘'),
    ('on', '전장 지휘 사용 (전투 중 {s40})'),
    ('on_note', '끄면 전투에 아무것도 더하지 않습니다. 이 설정은 모든 세이브에 함께 적용됩니다.'),
    ('keys', '전투 중 조작   (키는 설정 > 조작 설정의 "전장 지휘" 항목에서 바꿉니다)'),
    *KEY_LINES,
    ('warn', '켜면 몸(말 포함)을 숨기고 같은 장비와 능력치의 대역이 싸웁니다. 끄면 대역 자리로 돌아오고, 대역이 쓰러지면 기절합니다.' if DECOY
     else '살아 있을 때 켜면 몸(타던 말 포함)을 전장 구석 땅속에 숨기고, 끄면 원래 자리로 돌아옵니다.'),
    ('done', '완료'),
    ('h1', '{s41} {s43} {s42} {s44} 이동   {s45} {s46} 회전   휠 {s47} {s48} 높이   {s49} 빠르게'),      # 엔진 키 이름이 길어(Left Arrow 등) 첫째 줄을 줄였다(2026-12-05 게임 내 확인: 오른쪽 아래 초상화와 겹침)
    ('h2', '1~9 대형 고르기 (Ctrl 더하기)   0 전체   왼쪽 클릭 이동   오른쪽 끌기 시점   {s50} 돌격   {s51} 정지   {s40} 끝내기'),
    ('sel', '고른 대형:'),
    ('cat', '{s1} {s2}'),
    ('sel0', '고른 대형: 없음'),
    ('alive', '{s1}      (몸은 숨기고 대역이 싸웁니다)' if DECOY else '{s1}      (몸은 숨겨 두었습니다)'),
    ('moved', '전장 지휘: 고른 대형을 그 자리로 보냈습니다.'),
    ('noground', '전장 지휘: 지면을 찾지 못했습니다.'),
    ('charge', '전장 지휘: 고른 대형 돌격'),
    ('stand', '전장 지휘: 고른 대형 그 자리에 정지'),
    ('cfg', '{!}rtcconfig'),
    ('k_off', '{!}off'),
    ('selall', '고른 대형: 전체'),
    ('num', '{s1} {reg1}'),
    ('fell', '전장 지휘: 대역이 쓰러져 전장 지휘를 끕니다.'),
    ('ordfix', '전장 지휘: 원본 명령 키 대신 고른 대형을 그 자리에 세웠습니다.'),
]
Q = {k: f'qstr_rtc_{k}' for k, _ in TEXTS}
ELSE = 'else_try_begin'
NAMES = ['rtc_cfg_load', 'rtc_cfg_save', 'rtc_cam_apply', 'rtc_cam_off', 'rtc_ground', 'rtc_sel_sync', 'rtc_move', 'rtc_hint_update',
         'rtc_body_hide', 'rtc_body_keep', 'rtc_body_back', 'rtc_key_names']

# 원본 전투 지도의 지도 클릭 처리: 대형 0~8의 고수·위치 블록 9개 + PoP 대형 블록 1개
MAP_ANCHOR = ['try_begin', 'eq g_formation_group0_selected 1', 'team_give_order :l3 0 0', 'team_set_order_position :l3 0 3']
MAP_TAIL = ['try_begin', 'eq g_option_formations 1']
MAP_BLOCKS = 10


def iff(*body):
    return ['try_begin', *body, 'end_try']


# ------------------------------------------------------------------ 스크립트
def want_from_vars():
    """P_WANT = 들고 다니는 카메라 위치(rtc_px·py·pz, cm). 엔진의 카메라 위치를 다시 읽지 않는다(2026-12-05 게임에서 카메라가 몸에 묶여 보임)."""
    return ['set_fixed_point_multiplier 100', f'init_position {P_WANT}', f'position_set_x {P_WANT} rtc_px', f'position_set_y {P_WANT} rtc_py', f'position_set_z {P_WANT} rtc_pz']


def cam_apply():
    """P_WANT를 장면 경계·지면 높이 범위로 자르고 rtc_px·py·pz에 둔 뒤, rtc_yaw·rtc_pitch로 돌려 카메라에 둔다."""
    return ['set_fixed_point_multiplier 100',
            f'get_scene_boundaries {P_BMIN} {P_BMAX}', f'position_get_x :l0 {P_BMIN}', f'position_get_y :l1 {P_BMIN}',
            f'position_get_x :l2 {P_BMAX}', f'position_get_y :l3 {P_BMAX}', 'val_add :l2 1', 'val_add :l3 1',
            f'position_get_x :l4 {P_WANT}', f'position_get_y :l5 {P_WANT}', 'val_clamp :l4 :l0 :l2', 'val_clamp :l5 :l1 :l3',
            f'position_set_x {P_WANT} :l4', f'position_set_y {P_WANT} :l5',
            f'copy_position {P_GROUND} {P_WANT}', f'position_set_z_to_ground_level {P_GROUND}', f'position_get_z :l6 {P_GROUND}',
            f'position_get_z :l7 {P_WANT}', f'store_add :l8 :l6 {MIN_H}', f'store_add :l9 :l6 {MAX_H + 1}', 'val_clamp :l7 :l8 :l9',
            f'position_set_z {P_WANT} :l7', f'position_get_x rtc_px {P_WANT}', f'position_get_y rtc_py {P_WANT}', 'assign rtc_pz :l7',
            f'init_position {P_CAM}', f'position_copy_origin {P_CAM} {P_WANT}', f'position_rotate_z_floating {P_CAM} rtc_yaw',
            f'position_rotate_x_floating {P_CAM} rtc_pitch', f'mission_cam_set_position {P_CAM}']


def cam_off():
    """자유 카메라를 끈다. 쓰러졌으면 PoP 사망 카메라(deathcam_on 1)에 넘기고, 아니면 원래 시점으로."""
    return ['assign rtc_cam -1',      # F10을 뗄 때까지 다시 켜지 않는다(같은 프레임에 전투 트리거가 다시 켜는 것을 막음)
            'assign rtc_fix 0', 'call_script rtc_body_back',
            'try_begin', 'main_hero_fallen',
            *iff('eq rtc_dc 0', *want_from_vars(), 'set_fixed_point_multiplier 10000',     # 사망 카메라의 Home 위치(고정 소수 10000)
                 f'position_get_x deathcam_death_pos_x {P_WANT}', f'position_get_y deathcam_death_pos_y {P_WANT}', f'position_get_z deathcam_death_pos_z {P_WANT}'),
            'assign deathcam_on 1',
            ELSE, 'assign deathcam_on rtc_dc', 'mission_cam_set_mode 0', 'end_try']


def body_stash():
    """P_BODY = 숨길 자리: 장면 경계 왼쪽 아래 구석에서 안쪽으로 STASH_IN, 지면 아래 STASH_DEPTH. 고정 소수 100."""
    return ['set_fixed_point_multiplier 100', f'get_scene_boundaries {P_BMIN} {P_BMAX}', f'init_position {P_BODY}', f'position_copy_origin {P_BODY} {P_BMIN}',
            f'position_move_x {P_BODY} {STASH_IN} 1', f'position_move_y {P_BODY} {STASH_IN} 1', f'position_set_z_to_ground_level {P_BODY}',
            f'position_get_z :l9 {P_BODY}', f'val_sub :l9 {STASH_DEPTH}', f'position_set_z {P_BODY} :l9']


def decoy_gone():
    """대역(과 그 말)을 숨기고 물리를 끈 뒤 숨길 자리로 옮기고 사라지게 한다(agent_fade_out: 부대 인원을 줄이지 않음. remove_agent는 죽거나 다친 것으로 센다)."""
    def hide(a):
        return ['agent_set_visibility ' + a + ' 0', *iff('agent_is_alive ' + a, 'agent_set_no_dynamics ' + a + ' 1', f'agent_set_position {a} {P_BODY}'), 'agent_fade_out ' + a]
    return [*iff('ge rtc_dec 0', 'agent_get_horse :l3 rtc_dec', *body_stash(), *hide('rtc_dec'), *iff('ge :l3 0', *hide(':l3'))), 'assign rtc_dec -1']


def decoy_copy():
    """대역 전용 병종을 지금의 플레이어로 맞춘다: 원본 copy_complete_troop(이름·속성·스킬·숙련·병과) + 장비 칸·개조 + 얼굴·성별."""
    return ['call_script copy_complete_troop trp_player %s 0' % DECOY_TRP,
            f'try_for_range :l5 0 {EQUIP_SLOTS}', 'troop_get_inventory_slot :l6 trp_player :l5', f'troop_set_inventory_slot {DECOY_TRP} :l5 :l6',
            'troop_get_inventory_slot_modifier :l7 trp_player :l5', f'troop_set_inventory_slot_modifier {DECOY_TRP} :l5 :l7', 'end_try',
            f'str_store_troop_face_keys {DECOY_FACE_S} trp_player', f'troop_set_face_keys {DECOY_TRP} {DECOY_FACE_S}',
            'troop_get_type :l8 trp_player', f'troop_set_type {DECOY_TRP} :l8']


def decoy_spawn():
    """P_BODY(몸 자리)에 플레이어를 복사한 대역 전용 병종을 같은 팀·체력으로 만든다(DECOY일 때만)."""
    return [*decoy_copy(), f'set_spawn_position {P_BODY}', 'assign rtc_spawn 1', f'spawn_agent {DECOY_TRP}', 'assign rtc_spawn 0', 'assign rtc_dec reg0', 'assign rtc_fell 0',
            f'agent_get_slot :l4 :l0 {SLOT_COURAGE}', f'agent_set_slot rtc_dec {SLOT_COURAGE} :l4',
            'agent_get_team :l2 :l0', 'agent_set_team rtc_dec :l2', 'agent_set_hit_points rtc_dec rtc_hp 1',
            *iff('eq rtc_ride -1', 'agent_get_horse :l3 rtc_dec', 'ge :l3 0', 'agent_set_horse rtc_dec -1',          # 걸어서 싸우던 중이면 대역도 말 없이
                 'agent_set_visibility :l3 0', 'agent_set_no_dynamics :l3 1', 'agent_fade_out :l3')]


def body_scripts():
    """살아 있을 때 켜면 몸(타던 말 포함)을 투명하게 하고 물리를 끈 채 숨길 자리로 옮긴다(2026-12-05 사용자 결정: 전장 밖 땅속).
    그 자리에 플레이어를 복사한 대역 전용 병종(DECOY_TRP)으로 같은 팀·체력의 AI 대역을 만든다(2026-12-05 사용자 결정: 대역이 싸움. 싱글에서는
    player_control_agent로 조종을 옮길 수 없다. 2026-12-06 사용자 결정: 대역 전용 병종).
    켜 있는 동안 매 프레임(전투 트리거) 몸을 그 자리에 두고 체력을 대역에 맞춘다. 대역이 쓰러지면 rtc_fell = 1(전투 트리거가 끈다).
    끄면 몸을 대역 자리·방향으로 옮기고(대역이 없으면 원래 자리) 대역을 지운다. 대역이 쓰러졌으면 몸을 기절시킨다. 말을 탔으면 말을 옮긴다(탄 사람이 따라간다)."""
    hide = ['assign rtc_ag -1', 'assign rtc_ride -1', 'assign rtc_dec -1', 'assign rtc_fell 0', 'get_player_agent_no :l0',
            'try_begin', 'ge :l0 0', 'agent_is_alive :l0', 'set_fixed_point_multiplier 100',
            'assign rtc_ag :l0', 'agent_get_horse rtc_ride :l0', f'agent_get_position {P_BODY} :l0',
            f'position_get_x rtc_hx {P_BODY}', f'position_get_y rtc_hy {P_BODY}', f'position_get_z rtc_hz {P_BODY}', f'position_get_rotation_around_z rtc_hr {P_BODY}',
            'store_agent_hit_points rtc_hp :l0 1',
            *(decoy_spawn() if DECOY else []),
            'agent_set_no_dynamics :l0 1', 'agent_set_visibility :l0 0',
            *iff('ge rtc_ride 0', 'agent_set_no_dynamics rtc_ride 1', 'agent_set_visibility rtc_ride 0'),
            'call_script rtc_body_keep', 'end_try']
    keep = ['try_begin', 'ge rtc_dec 0',
            'try_begin', 'agent_is_alive rtc_dec', 'store_agent_hit_points rtc_hp rtc_dec 1', ELSE, 'assign rtc_fell 1', 'end_try',
            'end_try',
            'try_begin', 'ge rtc_ag 0', 'agent_is_alive rtc_ag', *body_stash(),
            'assign :l1 rtc_ag', *iff('ge rtc_ride 0', 'agent_is_alive rtc_ride', 'assign :l1 rtc_ride'),
            f'agent_set_position :l1 {P_BODY}', 'agent_set_hit_points rtc_ag rtc_hp 1', 'end_try']
    back = ['try_begin', 'ge rtc_ag 0', 'set_fixed_point_multiplier 100', f'init_position {P_BODY}',
            f'position_set_x {P_BODY} rtc_hx', f'position_set_y {P_BODY} rtc_hy', f'position_set_z {P_BODY} rtc_hz', f'position_rotate_z {P_BODY} rtc_hr',
            *iff('ge rtc_dec 0', f'agent_get_position {P_BODY} rtc_dec', 'agent_get_horse :l3 rtc_dec',                   # 대역 자리(말을 탔으면 말 자리)
                 *iff('ge :l3 0', f'agent_get_position {P_BODY} :l3'),
                 *iff('agent_is_alive rtc_dec', 'store_agent_hit_points rtc_hp rtc_dec 1')),
            'try_begin', 'agent_is_alive rtc_ag', 'assign :l1 rtc_ag', *iff('ge rtc_ride 0', 'agent_is_alive rtc_ride', 'assign :l1 rtc_ride'),
            f'agent_set_position :l1 {P_BODY}', 'agent_set_no_dynamics rtc_ag 0', 'agent_set_visibility rtc_ag 1', 'agent_set_hit_points rtc_ag rtc_hp 1', 'end_try',
            *iff('ge rtc_ride 0', 'agent_is_alive rtc_ride', 'agent_set_no_dynamics rtc_ride 0', 'agent_set_visibility rtc_ride 1'),
            *decoy_gone(),
            *iff('eq rtc_fell 1', 'agent_is_alive rtc_ag', 'agent_deliver_damage_to_agent rtc_ag rtc_ag 1000'),      # 대역이 쓰러졌으면 몸을 기절시킨다
            'end_try', 'assign rtc_ag -1', 'assign rtc_ride -1', 'assign rtc_fell 0']
    return {'rtc_body_hide': hide, 'rtc_body_keep': keep, 'rtc_body_back': back}


def point_at(t):
    """광선 위 거리 t(cm)의 점을 P_HIT에 두고 :l14 = 점의 높이, :l13 = 그 아래 지면 높이."""
    return [f'store_mul :l12 :l3 {t}', 'val_div :l12 1000', 'val_add :l12 :l0', f'position_set_x {P_HIT} :l12',
            f'store_mul :l12 :l4 {t}', 'val_div :l12 1000', 'val_add :l12 :l1', f'position_set_y {P_HIT} :l12',
            f'store_mul :l12 :l5 {t}', 'val_div :l12 1000', 'val_add :l12 :l2', f'position_set_z {P_HIT} :l12',
            f'copy_position {P_CMP} {P_HIT}', f'position_set_z_to_ground_level {P_CMP}', f'position_get_z :l13 {P_CMP}', f'position_get_z :l14 {P_HIT}']


def ground():
    """마우스가 가리키는 지면(지형) 위치를 P_HIT에 둔다. reg0 = 1 찾음, 0 못 찾음(하늘·1 km 밖).
    광선을 2 m씩 따라가다 처음 지면 아래로 들어간 곳을 찾고, 그 앞 2 m를 반으로 8번 나눈다. 성벽 같은 장면 물체는 보지 않는다."""
    return ['set_fixed_point_multiplier 100', 'assign reg0 0', f'mouse_get_world_projection {P_R0} {P_R1}',
            f'position_get_x :l0 {P_R0}', f'position_get_y :l1 {P_R0}', f'position_get_z :l2 {P_R0}',
            f'position_get_x :l3 {P_R1}', f'position_get_y :l4 {P_R1}', f'position_get_z :l5 {P_R1}',
            'val_sub :l3 :l0', 'val_sub :l4 :l1', 'val_sub :l5 :l2', f'get_distance_between_positions :l6 {P_R0} {P_R1}',
            'try_begin', 'gt :l6 1000',
            'store_div :l7 :l6 1000', 'val_div :l3 :l7', 'val_div :l4 :l7', 'val_div :l5 :l7',       # 방향 x 1000(길이 1000 안팎)
            f'val_min :l6 {RAY_MAX}', 'assign :l9 -1',
            f'try_for_range :l10 1 {RAY_N + 1}', 'eq :l9 -1', f'store_mul :l11 :l10 {RAY_STEP}', '!gt :l11 :l6', *point_at(':l11'),
            '!gt :l14 :l13', 'assign :l9 :l11', 'end_try',
            'ge :l9 0', f'store_sub :l15 :l9 {RAY_STEP}', 'assign :l16 :l9',
            f'try_for_range :l17 0 {RAY_BISECT}', 'store_add :l11 :l15 :l16', 'val_div :l11 2', *point_at(':l11'),
            'try_begin', '!gt :l14 :l13', 'assign :l16 :l11', ELSE, 'assign :l15 :l11', 'end_try', 'end_try',
            *point_at(':l16'), f'position_set_z {P_HIT} :l13', 'assign reg0 1', 'end_try']


def sel_sync(team):
    """원본 전투 지도의 선택 변수(g_formation_group0~8_selected)를 엔진의 명령 대상(class_is_listening_order)에 맞춘다."""
    return [x for k in range(9) for x in (f'assign g_formation_group{k}_selected 0', *iff(f'class_is_listening_order {team} {k}', f'assign g_formation_group{k}_selected 1'))]


def hint_update():
    """셋째 힌트 줄: 고른 대형 이름. 고른 것·생존이 바뀔 때만 다시 쓴다(rtc_selm)."""
    mask = ['assign :l2 0', *[x for k in range(9) for x in iff(f'class_is_listening_order :l0 {k}', f'val_add :l2 {1 << k}')],
            *iff('agent_is_alive :l1', 'val_add :l2 512')]
    names = [x for k in range(9) for x in iff(f'class_is_listening_order :l0 {k}', f'str_store_class_name 2 {k}', f'str_store_string 1 {Q["cat"]}')]
    nums = [x for k in range(9) for x in iff(f'class_is_listening_order :l0 {k}', f'assign reg1 {k + 1}', f'str_store_string 1 {Q["num"]}')]
    count = ['assign :l4 0', *[x for k in range(9) for x in iff(f'class_is_listening_order :l0 {k}', 'val_add :l4 1')]]
    return ['store_script_param_1 :l0', 'store_script_param_2 :l1', *mask, *count,
            'try_begin', '!eq :l2 rtc_selm', 'assign rtc_selm :l2', f'str_store_string 1 {Q["sel"]}',
            'try_begin', 'ge :l4 9', f'str_store_string 1 {Q["selall"]}', ELSE, f'ge :l4 {NUM_FROM}', *nums, ELSE, *names, 'end_try',
            *iff('eq :l4 0', f'str_store_string 1 {Q["sel0"]}'), *iff('agent_is_alive :l1', f'str_store_string 1 {Q["alive"]}'),
            'overlay_set_text rtc_hint 1', 'end_try']


def scripts(map_ops):
    return {
        # reg0 = 1 켜짐(파일이 없거나 off가 0), 0 꺼짐
        'rtc_cfg_load': ['assign reg0 1', 'dict_create :l0', *iff(f'dict_load_file_json :l0 {Q["cfg"]}'), f'dict_get_int :l1 :l0 {Q["k_off"]} 0',
                         *iff('eq :l1 1', 'assign reg0 0'), 'dict_free :l0'],
        # 인자 1 = 켜짐(1)·꺼짐(0)
        'rtc_cfg_save': ['store_script_param_1 :l0', 'store_sub :l1 1 :l0', 'val_clamp :l1 0 2', 'dict_create :l2', f'dict_set_int :l2 {Q["k_off"]} :l1',
                         f'dict_save_json :l2 {Q["cfg"]}', 'dict_free :l2'],
        'rtc_cam_apply': cam_apply(),
        'rtc_cam_off': cam_off(),
        'rtc_ground': ground(),
        'rtc_sel_sync': ['store_script_param_1 :l0', *sel_sync(':l0')],
        # 인자 1 = 팀, 위치 3 = 목표. 원본 전투 지도의 지도 클릭과 같은 연산(대형별 고수 명령 + PoP 대형)
        'rtc_move': ['store_script_param_1 :l3', 'call_script rtc_sel_sync :l3', *map_ops],
        # 인자 1 = 팀, 2 = 플레이어 에이전트
        'rtc_hint_update': hint_update(),
        **body_scripts(),
        # s40~ = 전장 지휘 게임 키에 지금 배정된 키 이름(조작 설정에서 바꾼 것)
        'rtc_key_names': [f'game_key_get_mapped_key_name {KREG[k]} {GK[k]}' for k in GK],
    }


def order_seen():
    """원본 명령 키(F1~F8·=·-)가 이번 프레임에 눌렸으면 정지 덮기를 다시 센다(화면 run과 미션 트리거 둘 다에서 본다)."""
    return iff(*[f'or:key_clicked {k}' for k in ORDER_KEYS[:-1]], f'key_clicked {ORDER_KEYS[-1]}', f'assign rtc_fix {ORDER_FIX}')


def order_fix():
    """정지 덮기: 원본 명령 키를 본 프레임은 rtc_fix를 다시 채우고, 아니면 하나씩 줄이며 FIX_AT 프레임에 고른 대형에 '그 자리에 정지'를 내린다."""
    at = FIX_AT
    return ['try_begin', *[f'or:key_clicked {k}' for k in ORDER_KEYS[:-1]], f'key_clicked {ORDER_KEYS[-1]}', f'assign rtc_fix {ORDER_FIX}',
            ELSE, 'gt rtc_fix 0', 'val_sub rtc_fix 1',
            'try_begin', *[f'or:eq rtc_fix {a}' for a in at[:-1]], f'eq rtc_fix {at[-1]}',
            'get_player_agent_no :l0', 'agent_get_team :l1 :l0', 'call_script rtc_sel_sync :l1', f'call_script team_give_order_from_order_panel :l0 {ORD_STAND}',
            *iff(f'eq rtc_fix {at[0]}', f'display_message {Q["ordfix"]}'), 'end_try',
            'end_try']


# ------------------------------------------------------------------ 화면
def cam_screen():
    """prsnt_rtc_cam: 자유 카메라 동안 떠 있는 화면(배경 없음, 입력을 받는다). 글자 세 줄만 그린다."""
    def line(q, y, sz=800):
        return [f'create_text_overlay reg20 {Q[q]} {TF_CENTER | TF_OUTLINE}', 'position_set_x 1 500', f'position_set_y 1 {y}', 'overlay_set_position reg20 1',
                f'position_set_x 1 {sz}', f'position_set_y 1 {sz}', 'overlay_set_size reg20 1', f'overlay_set_color reg20 {HINT_INK}']
    load = ['presentation_set_duration 999999', 'set_fixed_point_multiplier 100',
            'try_begin', 'eq rtc_cam 0',          # 처음 켤 때: 지금 시점에서 위로 올리고 내려다본다. 사망 카메라는 멈춘다(2)
            'assign rtc_cam 1', 'assign rtc_dc deathcam_on', 'assign deathcam_on 2', 'assign rtc_selm -1',
            'get_player_agent_no :l0',
            'try_begin', 'ge :l0 0', 'agent_is_alive :l0', f'agent_get_position {P_WANT} :l0', f'position_move_z {P_WANT} {EYE} 1',     # 살아 있으면 몸에서
            ELSE, f'mission_cam_get_position {P_WANT}', 'end_try',                                                                    # 쓰러졌으면 지금 시점(사망 카메라)에서
            f'position_get_rotation_around_z rtc_yaw {P_WANT}', 'val_mul rtc_yaw 100', f'assign rtc_pitch {PITCH0}',
            f'position_move_z {P_WANT} {RAISE0} 1',
            'call_script rtc_body_hide',
            ELSE, *want_from_vars(), 'end_try',      # 원본 명령 지도를 닫고 이어 갈 때: 들고 다니는 위치 그대로
            'mission_cam_set_mode 1 0 0', 'call_script rtc_cam_apply',
            'set_fixed_point_multiplier 1000', f'mouse_get_position {P_MOUSE}', f'position_get_x rtc_mx {P_MOUSE}', f'position_get_y rtc_my {P_MOUSE}',
            'store_application_time rtc_t', 'assign rtc_t0 0', 'call_script rtc_key_names',
            *line('h1', 64), *line('h2', 42), f'create_text_overlay rtc_hint {Q["sel0"]} {TF_CENTER | TF_OUTLINE}', 'position_set_x 1 500', 'position_set_y 1 20',
            'overlay_set_position rtc_hint 1', 'position_set_x 1 800', 'position_set_y 1 800', 'overlay_set_size rtc_hint 1', f'overlay_set_color rtc_hint {HINT_INK}',
            'assign rtc_selm -1']
    either = lambda a, b: ['try_begin', f'or:key_is_down {a}', f'key_is_down {b}']  # noqa: E731
    move = ['assign :l7 0', 'assign :l8 0', 'assign :l9 0',                       # 오른쪽, 앞, 위
            *iff(f'game_key_is_down {GK["fwd"]}', 'val_add :l8 1'), *iff(f'game_key_is_down {GK["back"]}', 'val_sub :l8 1'),
            *iff(f'game_key_is_down {GK["right"]}', 'val_add :l7 1'), *iff(f'game_key_is_down {GK["left"]}', 'val_sub :l7 1'),
            *iff(f'!key_is_down {K_RMB}', *iff(f'!gt :l2 {EDGE}', 'val_sub :l7 1'), *iff(f'ge :l2 {1000 - EDGE}', 'val_add :l7 1'),
                 *iff(f'ge :l3 {750 - EDGE}', 'val_add :l8 1'), *iff(f'!gt :l3 {EDGE}', 'val_sub :l8 1')),
            'val_clamp :l7 -1 2', 'val_clamp :l8 -1 2',
            *iff(f'game_key_is_down {GK["up"]}', 'val_add :l9 1'), *iff(f'game_key_is_down {GK["down"]}', 'val_sub :l9 1'),
            *want_from_vars(), f'copy_position {P_GROUND} {P_WANT}', f'position_set_z_to_ground_level {P_GROUND}',
            f'position_get_z :l10 {P_WANT}', f'position_get_z :l11 {P_GROUND}', 'store_sub :l12 :l10 :l11', 'val_max :l12 0',
            f'store_mul :l13 :l12 {SPEED_H}', 'val_div :l13 2', f'val_add :l13 {SPEED0}', *iff(f'game_key_is_down {GK["fast"]}', f'val_mul :l13 {FAST}'),
            'store_mul :l14 :l13 :l1', 'val_div :l14 1000',                       # 이번 프레임 거리(cm)
            f'init_position {P_MOVE}', f'position_copy_origin {P_MOVE} {P_WANT}', f'position_rotate_z_floating {P_MOVE} rtc_yaw',
            'store_mul :l15 :l7 :l14', f'position_move_x {P_MOVE} :l15', 'store_mul :l15 :l8 :l14', f'position_move_y {P_MOVE} :l15',
            'store_mul :l15 :l9 :l14', f'position_move_z {P_MOVE} :l15',
            *iff(f'key_clicked {K_WUP}', 'store_mul :l15 :l12 15', 'val_div :l15 100', 'val_add :l15 100', 'val_mul :l15 -1', f'position_move_z {P_MOVE} :l15'),
            *iff(f'key_clicked {K_WDN}', 'store_mul :l15 :l12 15', 'val_div :l15 100', 'val_add :l15 100', f'position_move_z {P_MOVE} :l15'),
            f'copy_position {P_WANT} {P_MOVE}', 'call_script rtc_cam_apply']
    turn = [*iff(f'key_is_down {K_RMB}', f'val_mul :l4 {DRAG_YAW}', 'val_sub rtc_yaw :l4', f'val_mul :l5 {DRAG_PITCH}', 'val_add rtc_pitch :l5'),
            f'store_mul :l6 :l1 {YAW_KEY}', *iff(f'game_key_is_down {GK["rotl"]}', 'val_add rtc_yaw :l6'), *iff(f'game_key_is_down {GK["rotr"]}', 'val_sub rtc_yaw :l6'),
            *iff('gt rtc_yaw 36000', 'val_sub rtc_yaw 36000'), *iff('!ge rtc_yaw -36000', 'val_add rtc_yaw 36000'),
            f'val_clamp rtc_pitch {PITCH_LO} {PITCH_HI + 1}']
    pick = [x for k in range(9) for x in iff(f'key_clicked {K_DIGIT[k]}', *either(K_LCTRL, K_RCTRL), f'team_set_order_listener :l17 {k} 1',
                                             ELSE, 'team_set_order_listener :l17 -1', f'team_set_order_listener :l17 {k} 1', 'end_try')]
    pick += iff(f'key_clicked {K_ZERO}', 'team_set_order_listener :l17 9')
    orders = [*iff(f'key_clicked {K_LMB}', 'call_script rtc_ground',
                   'try_begin', 'eq reg0 1', f'copy_position 3 {P_HIT}', 'call_script rtc_move :l17', f'display_message {Q["moved"]}',
                   ELSE, f'display_message {Q["noground"]}', 'end_try'),
              *iff(f'game_key_clicked {GK["charge"]}', 'call_script rtc_sel_sync :l17', f'call_script team_give_order_from_order_panel :l16 {ORD_CHARGE}', f'display_message {Q["charge"]}'),
              *iff(f'game_key_clicked {GK["stand"]}', 'call_script rtc_sel_sync :l17', f'call_script team_give_order_from_order_panel :l16 {ORD_STAND}', f'display_message {Q["stand"]}')]
    run = ['set_fixed_point_multiplier 100',
           'try_begin', '!eq rtc_cam 1', 'presentation_set_duration 0',      # 전투 트리거가 껐으면(대역이 쓰러짐) 닫는다
           ELSE,
           # 켠 직후 ARM_FRAMES 프레임 동안은 F10으로 끄지 않는다: 전투 트리거가 F10으로 화면을 연 그 프레임에 이 매 프레임 트리거도 돌아
           # 같은 F10 눌림을 보고 바로 닫았다(2026-12-05 게임 내 확인)
           'val_add rtc_t0 1',
           'try_begin', f'game_key_clicked {GK["toggle"]}', f'gt rtc_t0 {ARM_FRAMES}',
           'call_script rtc_cam_off', 'presentation_set_duration 0',
           ELSE,
           'store_application_time :l0', 'store_sub :l1 :l0 rtc_t', 'assign rtc_t :l0', 'val_clamp :l1 0 101',     # 지난 프레임부터 ms(실제 시간)
           *iff('!gt :l1 0', f'assign :l1 {DT0}'),
           'set_fixed_point_multiplier 1000', f'mouse_get_position {P_MOUSE}', f'position_get_x :l2 {P_MOUSE}', f'position_get_y :l3 {P_MOUSE}',
           'set_fixed_point_multiplier 100', 'store_sub :l4 :l2 rtc_mx', 'store_sub :l5 :l3 rtc_my', 'assign rtc_mx :l2', 'assign rtc_my :l3',
           *turn, *move,
           'get_player_agent_no :l16', 'agent_get_team :l17 :l16',
           *pick, *orders,
           'call_script rtc_hint_update :l17 :l16',
           *order_seen(),
           *[f'omit_key_once {k}' for k in FIXED_OMIT],      # 위에서 키를 읽은 뒤 이번 프레임의 원본 동작을 막는다
           *[x for g in GK.values() for alt in (0, 1) for x in (f'game_key_get_key :l29 {g} {alt}', *iff('gt :l29 0', 'omit_key_once :l29'))],
           'end_try', 'end_try']
    return load, run, ['store_trigger_param_1 :l0']


def settings_screen(mesh):
    """prsnt_rtc_settings: 켜기 체크와 조작 안내. 다른 자체 모드 설정 화면과 같은 틀(제목·아이콘·하단 바·완료)."""
    def place(x, y, ov='reg20'):
        return [f'position_set_x 1 {x}', f'position_set_y 1 {y}', f'overlay_set_position {ov} 1']

    def text(q, x, y, flags=TF_LEFT, sz=None, c=None):
        return [f'create_text_overlay reg20 {Q[q]} {flags}', *place(x, y), *(U.size(sz) if sz else []), *(U.color(c) if c is not None else [])]
    load = ['presentation_set_duration 999999', 'set_fixed_point_multiplier 1000', 'call_script rtc_key_names',
            *U.frame(mesh, place, 'command'), *text('title', 500, 690, TF_CENTER | TF_OUTLINE),
            *U.card(mesh, place, 50, 546, 900, 112), *U.card(mesh, place, 50, 200, 900, 334),
            f'create_check_box_overlay rtc_ui_cb {mesh["mesh_checkbox_off"]} {mesh["mesh_checkbox_on"]}', *place(90, 612, 'rtc_ui_cb'),
            'call_script rtc_cfg_load', 'overlay_set_val rtc_ui_cb reg0',
            *text('on', 126, 608), *text('on_note', 90, 566, sz=850, c=U.MUTED),
            *U.icon(mesh, place, 'command', 74, 490, 30), *text('keys', 112, 494),
            *U.rule(mesh, place, 70, 482, 860),
            *[x for i, (q, _) in enumerate(KEY_LINES) for x in text(q, 90, 446 - 34 * i, sz=900)],
            *text('warn', 90, 446 - 34 * len(KEY_LINES), sz=900, c=U.RED),
            f'create_game_button_overlay rtc_ui_done {Q["done"]}', *place(500, 24, 'rtc_ui_done')]
    run = [*iff('key_clicked 1', f'start_presentation {MODOPT}')]
    ev = ['store_trigger_param_1 :l0', 'store_trigger_param_2 :l1',
          'try_begin', 'eq :l0 rtc_ui_cb', 'call_script rtc_cfg_save :l1', ELSE, 'eq :l0 rtc_ui_done', f'start_presentation {MODOPT}', 'end_try']
    return load, run, ev


# 전투 템플릿에 붙이는 트리거: (머리, 조건, 결과)
TRIGGERS = [
    (('0.000000', '0.000000', '100000000.000000'), [], ['call_script rtc_cfg_load', 'assign rtc_on reg0', 'assign rtc_cam 0', 'assign rtc_ag -1', 'assign rtc_ride -1',
                                                                 'assign rtc_dec -1', 'assign rtc_fell 0', 'assign rtc_fix 0', 'assign rtc_spawn 0']),   # 시작 때 한 번
    (('0.000000', '0.000000', '0.000000'), ['eq rtc_on 1', 'eq rtc_cam 0', f'game_key_clicked {GK["toggle"]}', f'!is_presentation_active {BATTLE}'], [f'start_presentation {CAM}']),
    # 원본 명령 지도(Backspace) 같은 다른 화면이 자유 카메라 화면을 닫았으면, 그 화면이 닫힌 뒤 이어 간다
    (('0.000000', '0.000000', '0.000000'), ['eq rtc_cam 1', f'!is_presentation_active {CAM}', f'!is_presentation_active {BATTLE}'], [f'start_presentation {CAM}']),
    (('0.000000', '0.000000', '0.000000'), ['eq rtc_cam -1', f'!game_key_is_down {GK["toggle"]}'], ['assign rtc_cam 0']),      # 끈 뒤 F10을 떼면 다시 켤 수 있다
    # 켜 있는 동안 숨긴 몸을 매 프레임 그 자리에 둔다(원본 명령 지도가 자유 카메라 화면을 닫은 동안에도)
    (('0.000000', '0.000000', '0.000000'), ['eq rtc_cam 1', 'ge rtc_ag 0'], ['call_script rtc_body_keep']),
    # 대역이 쓰러지면 전장 지휘를 끈다(몸은 대역 자리에서 기절)
    (('0.000000', '0.000000', '0.000000'), ['eq rtc_cam 1', 'eq rtc_fell 1'], [f'display_message {Q["fell"]}', 'call_script rtc_cam_off']),
    # 켜 있는 동안 원본 명령 키(F1~F8·=·-)가 눌리면 뒤 프레임에 고른 대형을 그 자리에 세운다(막을 수 없어 덮는다)
    (('0.000000', '0.000000', '0.000000'), ['eq rtc_cam 1'], order_fix()),
]
OFF_TRIGGER = 3                          # 이 트리거의 결과 끝에 미션마다 '처치 수 HUD 다시 열기'(원본 블록)를 붙인다


# ------------------------------------------------------------------ 조립
def controls_ini():
    """WSE2 module_controls.ini: CustomN[0] = 기본 키, [1] = 둘째 키, [i][0]·[i][1] = 보조 키(없음 -1). WSE2 SDK 틀과 같은 순서(이름 정렬)."""
    keys = {i + 1: (c[2], c[3]) for i, c in enumerate(CUSTOM)}
    out = []
    for n in sorted(range(1, CUSTOM_MAX + 1), key=lambda n: f'Custom{n}'):
        a, b = keys.get(n, (-1, -1))
        out += [f'Custom{n}[0]={a}', f'Custom{n}[0][0]=-1', f'Custom{n}[0][1]=-1', f'Custom{n}[1]={b}', f'Custom{n}[1][0]=-1', f'Custom{n}[1][1]=-1']
    return '\n'.join(out) + '\n'


def ui_lines():
    """조작 설정 화면의 이름(엔진 문자열 ui_custom_key_N, N = gk_custom_N)."""
    return [f'ui_custom_key_{i + 1}|{c[1]}' for i, c in enumerate(CUSTOM)]


def ui_src(src, lang):
    """입력 ui.csv에서 이 단계가 끝에 붙인 이름표 줄(설치본에서 온 것)을 떼어 낸 원문과 줄바꿈. 다른 ui_custom_key_ 줄이 있으면 PortError."""
    t = open(os.path.join(src, 'languages', lang, 'ui.csv'), encoding='utf-8', newline='').read()
    nl = CRLF if CRLF in t else LF
    if not t.endswith(nl):
        t += nl
    tail = ''.join(f'{line}{nl}' for line in ui_lines())
    if t.endswith(tail):
        t = t[:-len(tail)]
    if 'ui_custom_key_' in t:
        raise PortError(f'languages/{lang}/ui.csv에 ui_custom_key_가 이미 있다')
    return t, nl


def hud_blocks(ops, hud_ix):
    """맨 위 깊이의 try 블록 가운데 HUD 화면을 여는 것: [(시작, try_end 위치, 여는 화면 이름들)]. 맨 위에서 바로 열면 PortError."""
    out, d, s, hit = [], 0, None, set()
    for k, (opc, args) in enumerate(ops):
        n = opname(opc & ~(NEG | OR))
        if n == 'end_try':
            d -= 1
            if d == 0:
                if hit:
                    out.append((s, k, sorted(hit)))
                s, hit = None, set()
        elif is_open(opc & ~(NEG | OR)):
            if d == 0:
                s = k
            d += 1
        elif n == 'start_presentation' and args and (args[0] & 0xFFFFFFFFFFFFFF) in hud_ix and args[0] >> 56 == PRSNT_TAG:
            if d == 0:
                raise PortError('HUD 화면을 try 블록 밖에서 연다')
            hit.add(hud_ix[args[0] & 0xFFFFFFFFFFFFFF])
    return out


def hud_guard(ops, hud_ix, asm):
    """HUD를 여는 맨 위 try 블록마다 '자유 카메라가 켜져 있지 않을 때만'으로 감싼다. (새 ops, 감싼 블록 목록[(원래 블록 ops, 화면 이름들)])"""
    found = hud_blocks(ops, hud_ix)
    head, tail = asm(['try_begin', '!eq rtc_cam 1'], 'hud guard'), asm(['end_try'], 'hud guard')
    new = list(ops)
    for s, e, _ in reversed(found):
        new[s:e + 1] = head + new[s:e + 1] + tail
    return new, [(ops[s:e + 1], nm) for s, e, nm in found]


def map_click_ops(src, N):
    """원본 전투 지도 이벤트 트리거에서 지도 클릭 처리(블록 10개)를 기호 줄로 떼어 온다. 못 찾거나 여러 곳이면 멈춘다."""
    L = pf.raw_lines(os.path.join(src, 'presentations.txt'))
    i = [k for k, x in enumerate(L) if x.split()[:1] == [BATTLE]]
    if len(i) != 1:
        raise PortError(f'{BATTLE} {len(i)}개')
    i = i[0]
    kinds = dict(KINDS)
    for ln in L[i + 1:i + 1 + int(L[i].split()[3])]:
        t = ln.split()
        if float(t[0]) != -62.0:
            continue
        ops, _ = parse_block(t, 1)
        S = [sym(o, N, kinds) for o in ops]
        hits = [k for k in range(len(S)) if S[k:k + len(MAP_ANCHOR)] == MAP_ANCHOR]
        if len(hits) != 1:
            raise PortError(f'{BATTLE} 지도 클릭 처리 {len(hits)}곳')
        a = hits[0]
        b = blocks_from(ops, a, MAP_BLOCKS - 1, BATTLE)
        if S[b:b + len(MAP_TAIL)] != MAP_TAIL:
            raise PortError(f'{BATTLE} 지도 클릭 처리 끝(PoP 대형 블록)이 예상과 다르다')
        e = blocks_from(ops, b, 1, BATTLE)
        out = S[a:e]
        bad = [s for s in out if s.split()[0].lstrip('!').replace('or:', '') in ('start_presentation', 'presentation_set_duration')
               or any(w.startswith('g_battle_map') for w in s.split())]
        if bad:
            raise PortError(f'떼어 온 지도 연산이 지도 화면에 기댄다: {bad[:3]}')
        return out
    raise PortError(f'{BATTLE} 이벤트 트리거 없음')


def build(src, out):
    so, oo = os.path.normcase(os.path.abspath(src)), os.path.normcase(os.path.abspath(out))
    if oo == so or oo.startswith(so + os.sep) or os.sep + 'modules' + os.sep in oo + os.sep:
        raise PortError(f'출력 폴더가 입력 안이거나 게임 Modules 아래다: {out}')
    N = load_names(src)
    if 'rtc_cam' in N['var'] or CAM in N['prsnt']:
        raise PortError('이미 전장 지휘가 적용된 입력이다')
    # 빌드 체인은 설치본의 ini·languages를 입력에 덮으므로, 이 단계가 전에 설치한 것과 똑같은 내용이면 받아서 다시 만든다. 다르면 멈춘다
    for f in ('module_controls.ini', CONTROLS):
        q = os.path.join(src, f)
        if os.path.exists(q) and not (f == CONTROLS and open(q, 'rb').read() == controls_ini().replace(LF, CRLF).encode('ascii')):
            raise PortError(f'입력에 {f}가 이미 있다(모드용 게임 키를 다른 데서 쓴다)')
    ui_base = {lang: ui_src(src, lang) for lang in ('en', 'ko')}
    if 'trp_dfes_store' not in N['trp']:
        raise PortError('18단계(DFES) 출력이 아니다')
    if DECOY_TRP in N['trp'] or N['trp'][-1] != DECOY_MODEL:
        raise PortError(f'병종 목록 끝이 {DECOY_MODEL}가 아니거나 {DECOY_TRP}가 이미 있다')
    for s_ in ('copy_complete_troop',):
        if DECOY and s_ not in N['script']:
            raise PortError(f'원본 스크립트 없음: {s_}')
    if len(N['var']) > BASE:
        raise PortError(f'변수 {len(N["var"])}개가 base {BASE}를 넘는다')
    for v in ('deathcam_on', 'deathcam_death_pos_x', 'g_option_formations', *[f'g_formation_group{k}_selected' for k in range(9)]):
        if v not in N['var']:
            raise PortError(f'원본 변수 없음: {v}')
    for s in ('team_give_order_from_order_panel',):
        if s not in N['script']:
            raise PortError(f'원본 스크립트 없음: {s}')
    bad = [t for k, t in TEXTS + [(c[0], c[1]) for c in CUSTOM] if not t.startswith('{!}') and not font_ok(t)]
    if bad:
        raise PortError(f'글꼴에 없는 문자: {bad}')
    os.makedirs(out, exist_ok=True)
    for f in os.listdir(src):
        if f.endswith('.txt'):
            shutil.copyfile(os.path.join(src, f), os.path.join(out, f))
    path = lambda f: os.path.join(out, f)  # noqa: E731

    def edit(f, fn):
        L, n = split_tail(read_lines(path(f)))
        L = fn(L)
        write_lines(path(f), L + [''] * max(n, 1))

    pads = [f'rtc_gap_{i}' for i in range(BASE - len(N['var']))]
    edit('variables.txt', lambda L: L + pads + VARS)
    amod = type('M', (), {})()
    amod.kinds = dict(KINDS)
    amod.N = {k: list(v) for k, v in N.items()}
    amod.N['var'] += pads + VARS
    amod.N['script'] += NAMES
    amod.N['qstr'] += list(Q.values())
    amod.N['prsnt'] += SCREENS
    if DECOY:
        amod.N['trp'] += [DECOY_TRP]
    asm = lambda L_, w: assemble(L_, amod, w)  # noqa: E731
    blk = lambda L_, w: ' '.join(block_tokens(asm(L_, w)))  # noqa: E731
    map_ops = map_click_ops(src, N)

    def qs(L):
        if int(L[0]) != len(N['qstr']):
            raise PortError('quick_strings.txt 개수')
        L[0] = L[0].replace(L[0].strip(), str(len(N['qstr']) + len(TEXTS)))
        return L + [f'{Q[k]} {txt(v)}' for k, v in TEXTS]

    def scr(L):
        if int(L[1]) != len(N['script']):
            raise PortError('scripts.txt 개수')
        bodies = scripts(map_ops)
        if list(bodies) != NAMES:
            raise PortError('스크립트 목록')
        if DECOY:
            h = [k for k, x in enumerate(L) if x.split()[:1] == [CASUALTY]]
            if len(h) != 1:
                raise PortError(f'{CASUALTY} {len(h)}개')
            t = L[h[0] + 1].split()
            ops, e = parse_block(t, 0)
            ss = [sym(o, N, kinds) for o in ops]
            loops = [k for k, s in enumerate(ss) if s == 'try_for_agents :l1']
            if e != len(t) or len(loops) != 2 or ss[loops[1] + 1:loops[1] + 3] != ['agent_is_human :l1', 'agent_get_party_id :l2 :l1'] \
                    or any(':l12' in s.split() for s in ss):
                raise PortError(f'{CASUALTY} 구조가 예상과 다르다')
            k = loops[1] + 1
            L[h[0] + 1] = ' ' + ' '.join(block_tokens(ops[:k] + asm(CASUALTY_SKIP, CASUALTY) + ops[k:])) + ' '
            for n in KILLS:
                h = [k for k, x in enumerate(L) if x.split()[:1] == [n]]
                if len(h) != 1:
                    raise PortError(f'{n} {len(h)}개')
                t = L[h[0] + 1].split()
                ops, e = parse_block(t, 0)
                plan = kills_plan([sym(o, N, kinds) for o in ops])
                if e != len(t) or plan is None:
                    raise PortError(f'{n} 구조가 예상과 다르다')
                L[h[0] + 1] = ' ' + ' '.join(block_tokens(kills_ops(ops, plan, asm, n))) + ' '
        for n in NAMES:
            L += [f'{n} -1', ' ' + blk(bodies[n], n) + ' ']
        L[1] = L[1].replace(L[1].strip(), str(len(N['script']) + len(NAMES)))
        return L

    def pres(L):
        if int(L[1]) != len(N['prsnt']):
            raise PortError('presentations.txt 개수')
        mesh = {n: k for k, n in enumerate(x.split()[0] for x in read_lines(path('meshes.txt')) if x.startswith('mesh_'))}
        L[1] = L[1].replace(L[1].strip(), str(len(N['prsnt']) + len(SCREENS)))
        for nm, (ld, rn, ev), head in ((CAM, cam_screen(), f'{CAM} 0 0 3'), (SET, settings_screen(mesh), f'{SET} 0 {mesh["mesh_load_window"]} 3')):
            L = L + ['', head, *[f'{iv}  {blk(o, nm)} ' for iv, o in zip(('-60.000000', '-61.000000', '-62.000000'), (ld, rn, ev))]]
        # 모드 옵션 화면: 불러오기 끝에 버튼, 이벤트 앞에 분기
        h = [k for k, x in enumerate(L) if x.split()[:1] == [MODOPT]]
        if len(h) != 1:
            raise PortError(f'{MODOPT} {len(h)}개')
        h = h[0]
        nh = 0
        for k in range(h + 1, h + 1 + int(L[h].split()[3])):
            t = L[k].split()
            ops, end = parse_block(t, 1)
            if end != len(t):
                raise PortError(f'{MODOPT} 트리거 구조가 예상과 다르다')
            if float(t[0]) == -60.0:
                ops += asm([f'create_game_button_overlay rtc_ui_open {Q["open"]}', f'position_set_x 1 {OPEN_BUTTON[0]}', f'position_set_y 1 {OPEN_BUTTON[1]}',
                            'overlay_set_position rtc_ui_open 1'], 'mod options load')
            elif float(t[0]) == -62.0:
                first = asm(['store_trigger_param_1 :l0', 'store_trigger_param_2 :l1'], 'mod options event')
                if ops[:2] != first:
                    raise PortError(f'{MODOPT} 이벤트 트리거 시작이 예상과 다르다')
                ops = ops[:2] + asm(iff('eq :l0 rtc_ui_open', f'start_presentation {SET}'), 'mod options event') + ops[2:]
            else:
                continue
            L[k] = f'{t[0]}  ' + ' '.join(block_tokens(ops)) + ' '
            nh += 1
        if nh != 2:
            raise PortError(f'{MODOPT} 훅 위치 {nh}/2')
        return L

    hud_ix = {N['prsnt'].index(p): p for p in HUD}
    guarded, spawn_guarded = {}, {}
    kinds = dict(KINDS)

    def msts(L):
        for m in sorted(TARGETS, key=lambda m: -next(k for k, x in enumerate(L) if x.split()[:1] == [m])):
            hit = [k for k, x in enumerate(L) if x.split()[:1] == [m]]
            if len(hit) != 1:
                raise PortError(f'{m} {len(hit)}개')
            i = hit[0]
            n = int(L[i + 3].split()[0])
            if n == 0:
                raise PortError(f'{m}: 출현 항목 0개 미션은 처리하지 않음')
            c = i + 3 + n
            nt = int(L[c].strip())
            kc, wraps = [], []
            for k in range(c + 1, c + 1 + nt):
                t = L[k].split()
                cond, e = parse_block(t, 3)
                cons, e2 = parse_block(t, e)
                if e2 != len(t):
                    raise PortError(f'{m}: 트리거 구조가 예상과 다르다')
                if hud_blocks(cond, hud_ix):
                    raise PortError(f'{m}: 조건에서 HUD를 연다')
                cons2, got = hud_guard(cons, hud_ix, asm)
                if got:
                    wraps += [nm for _, nm in got]
                    kc += [b for b, nm in got if KILLCOUNT in nm]
                cond2 = cond
                if DECOY and t[0] == SPAWN_TRIGGER and any(sym(o, N, kinds).startswith(SPAWN_PARTY) for o in cons):
                    if got:
                        raise PortError(f'{m}: 생성 트리거가 HUD를 연다')
                    cond2 = asm(['!eq rtc_spawn 1'], 'spawn guard') + cond
                    spawn_guarded.setdefault(m, []).append(k - c - 1)
                if got or cond2 is not cond:
                    L[k] = ' '.join(t[:3]) + '  ' + ' '.join(block_tokens(cond2)) + '  ' + ' '.join(block_tokens(cons2)) + ' '
            if len(kc) != 1:
                raise PortError(f'{m}: 처치 수 HUD 여는 블록 {len(kc)}개')
            guarded[m] = wraps
            # 끈 뒤(F10을 뗄 때) 원본 HUD가 하나도 없고 명령 지도도 없으면 처치 수 HUD를 원본 옵션대로 다시 연다(원본 트리거는 한 번만 돈다)
            again = asm(['try_begin', f'!is_presentation_active {BATTLE}', *[f'!is_presentation_active {p}' for p in HUD[:3]]], 'mst cons') + kc[0] + asm(['end_try'], 'mst cons')
            new = [' '.join(h) + '  ' + blk(c_, 'mst cond') + '  ' + ' '.join(block_tokens(asm(s_, 'mst cons') + (again if i_ == OFF_TRIGGER else []))) + ' '
                   for i_, (h, c_, s_) in enumerate(TRIGGERS)]
            L[c] = L[c].replace(L[c].strip(), str(nt + len(new)))
            L[c + 1 + nt:c + 1 + nt] = new
        return L

    with open(path(CONTROLS), 'w', encoding='ascii', newline='\r\n') as fo:
        fo.write(controls_ini())
    for lang in ('en', 'ko'):
        d = os.path.join(out, 'languages', lang)
        os.makedirs(d, exist_ok=True)
        t, nl = ui_base[lang]
        open(os.path.join(d, 'ui.csv'), 'w', encoding='utf-8', newline='').write(t + ''.join(f'{line}{nl}' for line in ui_lines()))
    def trp(L):
        """대역 전용 병종(목록 끝). 빈 영웅 레코드(DECOY_MODEL)를 본떠 이름과 세력(플레이어와 같게)만 바꾼다."""
        if int(L[1]) != len(N['trp']):
            raise PortError('troops.txt 개수')
        at = {x.split()[0]: i for i, x in enumerate(L) if x.startswith('trp_')}
        s, pl = at[DECOY_MODEL], at['trp_player']
        if L[s].split()[8:10] != ['0', '0'] or not int(L[s].split()[4]) & 0x10 or L[s + 1].split()[0::2].count('-1') != len(L[s + 1].split()[0::2]):
            raise PortError(f'{DECOY_MODEL}이 빈 영웅 병종이 아니다')
        h = L[s].split()
        h[0], h[1], h[2], h[7] = DECOY_TRP, 'Decoy', 'Decoys', L[pl].split()[7]
        L[1] = L[1].replace(L[1].strip(), str(len(N['trp']) + 1))
        return L + ['', ' '.join(h), *L[s + 1:s + 6]]
    if DECOY:
        edit('troops.txt', trp)
    edit('quick_strings.txt', qs)
    edit('scripts.txt', scr)
    edit('presentations.txt', pres)
    edit('mission_templates.txt', msts)
    return dict(vars=len(pads) + len(VARS), scripts=len(NAMES), texts=len(TEXTS), screens=SCREENS, targets=TARGETS, map_ops=len(map_ops), hud=guarded, controls=len(CUSTOM), spawn=spawn_guarded, troops=[DECOY_TRP] if DECOY else [])


def main():
    a = argparse.ArgumentParser()
    a.add_argument('src')
    a.add_argument('out')
    a.add_argument('--update-layout', action='store_true', help='(build_complete.ps1 호환, 하는 일 없음)')
    o = a.parse_args()
    try:
        r = build(o.src, o.out)
    except PortError as e:
        print('중단:', e)
        sys.exit(1)
    print(f'  전장 지휘: 전투 {len(r["targets"])}곳에 트리거 {len(TRIGGERS)}개, 스크립트 {r["scripts"]}, 화면 {len(r["screens"])}, 문구 {r["texts"]}, '
          f'변수 {r["vars"]}(base {BASE}), 지도 이동 연산 {r["map_ops"]}줄, 병종 {len(r["troops"])}' + (f'({", ".join(r["troops"])})' if r['troops'] else ''))


if __name__ == '__main__':
    main()
