"""전장 지휘(RTC, RTS식 카메라와 명령) 생성기(빌드 19단계, docs/rtc/). 18단계(DFES) 뒤 모듈의 txt에 붙인다.

사용: py -I -X utf8 rtc_patch.py <입력 모듈> <출력 폴더>

전투 중 F10으로 자유 카메라를 켜고, 카메라를 움직이며 숫자 키로 대형을 고르고, 지면을 왼쪽 클릭해 그 자리로 보낸다.
- 목록 끝에만 더한다: 스크립트, 빠른 문자열, 화면 3(prsnt_rtc_cam·prsnt_rtc_settings·prsnt_rtc_form), 변수(base 2800), 병종 1(대역 전용 trp_rtc_decoy, RTC_DECOY=0이면 없음).
  메뉴·단순 트리거는 더하지 않는다. 원본 메뉴는 고치기만 한다(배치 단계: 들판 전투를 여는 두 선택지, Immersive 전투 직전 메뉴·계획 메뉴).
- 전투 템플릿 TARGETS의 트리거 목록 끝에 트리거(TRIGGERS: 시작 때 설정 읽기, F10 켜기, 원본 명령 지도를 닫은 뒤 이어 가기, 끈 뒤 F10을 떼면 다시 켤 수 있게,
  켜 있는 동안 숨긴 몸 지키기, 대역이 쓰러지면 끄기, 원본 명령 키 덮기, 일제 사격). 살아 있을 때 켜면 몸(타던 말 포함)을 숨기고 대역이 싸우며 끄면 되돌린다.
- (2026-12-06) 가운데 클릭으로 가리킨 아군의 대형 고르기, 가운데 끌기 이동, 이동 속도(↑·↓·Home), 화면 표식(대형 이름표·고수 명령 위치), 일제 사격(N·M·쉼표).
- (2026-12-06) 배치 단계: 들판 전투(마을 습격 제외)를 열기 전에 Immersive Pendor 전투 직전 메뉴(menu_ip_prebattle)를 띄워
  그냥 돌격·Immersive 계획 I~III·배치 후 시작(계획 없이·계획 I~III)·계획 고치기를 고른다. 배치는 모든 병사를 제자리에 붙잡고 자유 카메라에서
  고른 대형을 시작 자리 50 m 안에 줄 세워 옮긴 뒤 '전투 시작'(버튼·Enter)으로 푼다. 전투 트리거 2개(Immersive 계획 적용, 배치)를 더한다.
- 모드 옵션 화면(prsnt_mod_options)의 불러오기 끝에 '전장 지휘' 버튼, 이벤트 앞에 그 분기.
- 켜기·끄기와 화면 표식, 부대 카드는 세이브 밖 rtcconfig.json(키 off·nomark·nocard, 없으면 켜짐)에 둔다. 세이브에 남는 값은 변수뿐이고 전투가 시작할 때 다시 정해진다
  (이동 속도는 세이브의 변수로 이어진다).
- 클릭 이동은 원본 전투 지도(prsnt_battle)가 지도를 클릭했을 때 쓰는 연산(대형별 고수 명령과 PoP 대형 처리)을 빌드 때 떼어 와 쓴다.
  돌격·정지는 원본 명령 패널 스크립트(team_give_order_from_order_panel)를 부른다.
- (2026-12-13) 명령 대기열: Shift를 누른 채 이동·줄 세우기·돌격을 내면 대형마다 차례로 쌓고(플레이어 에이전트 슬롯), 도착한 대형부터 다음 명령을 낸다.
- (2026-12-13) 부대 카드(rtc_units.py): 화면 오른쪽에 대형 9개의 카드(인원·병종 수·명령·대기)를 띄우고 눌러서 고른다. Ctrl은 더하고 빼기.
- (2026-12-14) 나누기·합치기·편성대로(rtc_split.py): 고른 대형의 병사를 비율·인원으로 빈 대형에 보내고, 대형들을 하나로 모으고, 처음대로 되돌린다(이번 전투에만). 설계는 RTC_03_UNITS_PLAN.md 4-2절
- (2026-12-14) 병종별 고르기와 명령(rtc_kinds.py): 카드 왼쪽의 << 로 병종 목록을 열고, 고른 병종에만 배치·이동·줄 세우기·돌격·정지·대기열·줄 수를 낸다. 자유 카메라 동안 전투 정보(초상화·체력 막대·탄약)를 숨긴다(show_hud). 설계는 RTC_03_UNITS_PLAN.md 4-4절
- (2026-12-14) 저장 편성(rtc_form.py): 부대 편성 화면(야영 → 행동 → 모드 기능, 설정 화면)에서 병종마다 비율·인원으로 보낼 대형을 정해 두면 전투에 나올 때 배정한다. 병종 슬롯 980~984에 두어 세이브에 남는다. 설계는 RTC_03_UNITS_PLAN.md 4-3절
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
import rtc_units as UN  # noqa: E402
import rtc_orders as OD  # noqa: E402
import rtc_split as SP  # noqa: E402
import rtc_form as FO  # noqa: E402
import rtc_kinds as KD  # noqa: E402
import rtc_probe as PB  # noqa: E402
import rtc_terrain as LAND
import rtc_options as OPT
import rtc_markers as MK
import ui_icons  # noqa: E402

BASE = 2800
# 20단계 외교(dpl_data.BASE)가 변수 3000번부터 세이브 자리로 쓴다. 19단계 변수(BASE + VARS)는 그 앞까지만(2026-12-07: 2996)
VAR_END = 3000
# 대역 병사: 켤 때 플레이어 자리에 AI 대역을 만들어 싸우게 한다. 기본으로 넣고, RTC_DECOY=0이면 빼서 몸만 숨긴다.
# 2026-12-05 게임 내 확인: trp_player로 만든 대역이 있으면 숫자 키 대형 고르기가 듣지 않고, 대역을 agent_fade_out으로 지우면
# 전투 결과에 플레이어가 '1 사망'으로 잡히며 사망 카메라가 켜졌다. 부대 안 영웅으로 만들어도 지우면 그 영웅이 '사망'으로 잡혔다
# (일반 병종으로 만든 시험판은 대형 고르기·끄기가 정상). 2026-12-06 사용자 결정: 대역 전용 병종(DECOY_TRP)을 병종 목록 끝에 더하고,
# 켤 때마다 플레이어의 이름·속성·스킬·숙련·병과·장비(0~9칸, 개조 포함)·얼굴·성별을 복사해 만든다. 어느 부대에도 들지 않는다
DECOY = os.environ.get('RTC_DECOY', '1') != '0'
PROBE = os.environ.get('RTC_PROBE', '0') == '1'   # 진단판(설치 시험 전용): 붙잡은 줄이 풀리는 이유를 화면에 찍는다
UPROBE = os.environ.get('RTC_PROBE', '0') == '2'  # 부대 실험판(rtc_probe.py: X1·X2·X3 기록). 정식 빌드에는 넣지 않는다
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
        'rtc_spawn',
        # 2026-12-06 뒤에 더함(끝에만): 카메라 이동 속도(%), 가운데 버튼 상태(0 뗌, 1 누름, 2 끄는 중)와 누른 자리, 화면 표식 켬(1),
        # 표식 다시 셈 프레임, 일제 사격 시간(ms), 설정 화면 둘째 체크 상자
        'rtc_spd', 'rtc_mdn', 'rtc_mdx', 'rtc_mdy', 'rtc_mark', 'rtc_mkf', 'rtc_vtl', 'rtc_ui_cb2',
        # 대형 0~8마다: 이름표·명령 위치 오버레이, 평균 위치(cm)·인원, 일제 사격 방식(0 없음, 1 수동, 2 자동)·남은 ms·쏘는 중(1)
        *[f'rtc_{p}{k}' for p in ('ol', 'om', 'fx', 'fy', 'fz', 'fn', 'vm', 'vt', 'vf') for k in range(9)],
        # 2026-12-06 배치 단계(끝에만): 전투 직전 메뉴에서 고른 것(0 메뉴를 거치지 않음, 1 돌격·계획, 2 배치), 배치 상태(0 없음, 1 들어갈 때를 기다림,
        # 2 배치 중, 3 끝남), 배치 기준 자리(cm), 계획 고치기에서 돌아갈 곳(1 전투 직전 메뉴), 전투 시작 버튼·안내 오버레이, 이 전투의 Immersive 계획 번호, 프레임 수
        'rtc_dreq', 'rtc_dep', 'rtc_dx', 'rtc_dy', 'rtc_pbk', 'rtc_ui_go', 'rtc_dtx', 'rtc_ipl', 'rtc_ipf',
        # 2026-12-06 배치 거리 설정(끝에만): 이 전투의 배치 거리(cm, 전투 시작 때 설정 파일에서), 설정 화면의 선택한 분류
        'rtc_dr', 'rtc_ui_dr',
        # 2026-12-07 뒤에 더함(끝에만). 대형 0~8마다: 줄 수(0 정하지 않음, 1~5), 간격 단계(밀집 -1 ~ 산개 +3), 배치함(1)과 배치한 가운데(cm)·앞 방향(도 x 100)
        *[f'rtc_{p}{k}' for p in ('rw', 'sl', 'pk', 'cx', 'cy', 'cw') for k in range(9)],
        # 왼쪽 버튼 상태(0 뗌, 1 누름, 2 끄는 중)·누른 화면 자리·누른 지면(cm)·끈 방향(도 x 100)·방향이 정해짐(1), 원본 명령 덮기를 건너뛸 프레임,
        # 화면 버튼이 낸 대형 명령을 순서 트리거가 다시 받지 않게 막는 프레임, 작은 지도를 그림(1), 배치 기본 앞 방향(도 x 100)
        'rtc_ldn', 'rtc_ldx', 'rtc_ldy', 'rtc_lgx', 'rtc_lgy', 'rtc_lgz', 'rtc_lyw', 'rtc_lok', 'rtc_nofix', 'rtc_ofrm', 'rtc_mini', 'rtc_dyw0',
        # 끌기 화살표 점·머리 오버레이, 대형 버튼 오버레이
        # 끌기 화살표 첫 오버레이(점 ARROW_N개, 이어서 머리)와 대형 버튼 첫 오버레이. 화면을 열 때 연달아 만들어 번호가 이어진다(첫 번호 + i).
        # 오버레이마다 변수를 두지 않는 것은 외교(20단계)가 변수 3000번부터 세이브 자리로 쓰고 있어 19단계 변수는 그 앞 빈 칸에만 더할 수 있어서다
        'rtc_aw0', 'rtc_bt0',
        # 2026-12-07 더함(끝에만): 전장 지휘 줄로 붙잡아 둔 대형 묶음(비트 k = 대형 k, 다음 이동 명령까지)
        'rtc_bh',
        # 2026-12-12 더함(끝에만): 깃발 묶음(전투 시작 때 0). 1 = 이 전투에서 정지 덮기 알림을 이미 냄, 2 = 이 전투 템플릿에 PoP 사망 카메라 트리거가 없음,
        # 4 = 덮어야 할 원본 이동 명령이 왔음, 8 = 설정 화면의 기본값 확인 창이 떠 있음(전투 밖에서만 쓴다),
        # 16 = 이 전투에 부대 카드를 보임(전투 시작 때 설정 파일에서), 32 = 오른쪽 버튼을 카드 위에서 눌렀음, 256·512 = 병종 묶음(rtc_kinds.FL_KN·FL_KS). 다루는 꼴은 셋뿐: 세우기 val_or, 지우기 val_or + val_sub, 읽기 store_and
        'rtc_fl',
        # 2026-12-12 더함(끝에만): 설정 화면의 '기본값' 버튼(확인 창에서는 '확인' 버튼)
        'rtc_ui_reset']
CAM, SET, MODOPT, BATTLE = 'prsnt_rtc_cam', 'prsnt_rtc_settings', 'prsnt_mod_options', 'prsnt_battle'
SCREENS = [CAM, SET, FO.SCREEN]
# 전투 템플릿(들판, 마을 습격·방어, 공성 3종과 성 안, 은신처). 대결·연습·마을 안 싸움·멀티플레이는 넣지 않는다
TARGETS = ['mst_lead_charge', 'mst_village_attack_bandits', 'mst_village_raid', 'mst_besiege_inner_battle_castle',
           'mst_besiege_inner_battle_town_center', 'mst_castle_attack_walls_defenders_sally', 'mst_castle_attack_walls_belfry',
           'mst_castle_attack_walls_ladder', 'mst_bandit_lair']
# PoP 사망 카메라의 이동·회전 트리거(조건 eq deathcam_on 1)가 있는 곳. 나머지(성 안 2곳·은신처)에서 쓰러진 뒤 끄면 이어받을 것이 없어 원본 시점으로 돌린다(msts가 확인)
DC_TEMPLATES = ('mst_lead_charge', 'mst_village_attack_bandits', 'mst_village_raid', 'mst_castle_attack_walls_defenders_sally',
                'mst_castle_attack_walls_belfry', 'mst_castle_attack_walls_ladder')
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
K_MMB = 0xE2                              # 가운데 버튼
# 2026-12-06 더한 키. ↑·↓는 원본 전투에서 쓰지 않고(교환 화면만), Home은 PoP 사망 카메라만 쓴다(자유 카메라 중에는 사망 카메라를 멈춤).
# 일제 사격은 원판의 H·J·K 대신 N·M·쉼표: H는 원본 방패 버리기, J·K·L·;·U는 PoP 대형 단축키(횡대·방패벽 등, mst_lead_charge)다
K_UPA, K_DNA, K_HOME, K_N, K_M, K_COMMA = 0xC8, 0xD0, 0xC7, 0x31, 0x32, 0x33
K_ENTER = 0x1C                            # 배치 끝내고 전투 시작(원본 싱글 전투에서 쓰지 않는다)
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
    # 2026-12-06 더함(끝에만, 앞의 게임 키 번호를 바꾸지 않는다)
    ('spdup', '전장 지휘: 이동 속도 올리기', K_UPA, -1), ('spddn', '전장 지휘: 이동 속도 내리기', K_DNA, -1),
    ('spd0', '전장 지휘: 처음 속도', K_HOME, -1),
    ('volley', '전장 지휘: 수동 일제 사격', K_N, -1), ('fire', '전장 지휘: 일제 사격 발사', K_M, -1),
    ('auto', '전장 지휘: 자동 일제 사격', K_COMMA, -1),
    ('go', '전장 지휘: 전투 시작', K_ENTER, -1),
]
GK = {k: GK_BASE + i for i, (k, *_) in enumerate(CUSTOM)}
KREG = {k: 40 + i for i, (k, *_) in enumerate(CUSTOM)}     # 키 이름을 담는 문자열 레지스터 s40~
K_TOGGLE, K_ROTL, K_ROTR, K_UP, K_DOWN, K_FAST, K_CHARGE, K_STAND = K_F10, K_LEFT, K_RIGHT, K_PGUP, K_PGDN, K_LSHIFT, K_V, K_B
CUSTOM_MAX = len(CUSTOM)                  # module_controls_template.ini에 적는 칸 수(쓰는 만큼만. 2026-12-11까지는 20칸이었다 = OLD_SLOTS)
OLD_SLOTS = 20
SPARE_NAME = '전장 지휘: (쓰지 않음)'      # 20번 칸의 이름표. 엔진은 틀이나 저장된 키 파일에 칸이 없어도 조작 설정에 늘 20칸을 그려, 이름이 없으면 끝에 빈 줄이 보인다(2026-12-12 게임 확인. 틀에는 이 칸이 없다)
# 모듈 폴더의 기본 키 파일 이름. WSE2는 module_controls_template.ini를 기본값으로 읽고 module_controls.ini는 읽지 않는다
# (2026-12-05 게임 내 확인: module_controls.ini만 두면 조작 설정에 '키가 지정되지 않음', template 이름으로 두면 기본 키가 나옴)
CONTROLS = 'module_controls_template.ini'
CRLF, LF = chr(13) + chr(10), chr(10)
# 켜 있는 동안 매 프레임 원본 동작을 막는 키(omit_key_once). 숫자 키의 원본 반응은 화면 run에서 막히고(2026-12-05 게임 내 확인: 숫자 1의 원본 '주목'이 사라짐),
# G 무기 버리기·Q 임무 창 같은 몸 동작·창 키와 F1~F8 원본 명령은 화면 run에서 막히지 않았다(2026-12-05 게임 내 확인: F1 두 번에 'Infantry: 여기서 대기!').
# 미션 트리거의 omit_key_once로도 F1~F8은 막히지 않았다(2026-12-05 게임 내 확인). 그래서 켜 있는 동안 원본 명령 키가 눌리면
# 다음 프레임들(ORDER_FIX 중 FIX_AT)에 고른 대형에 '그 자리에 정지'를 다시 내려 덮는다(2026-12-05 사용자 결정: 정지로 덮음).
# 전장 지휘 게임 키에 배정된 키(사용자가 바꾼 키 포함)도 매 프레임 읽어 막는다. Tab·Esc·Backspace는 막지 않는다
FIXED_OMIT = [*K_DIGIT, K_ZERO, *K_FN, K_EQ, K_MINUS, K_LMB, K_RMB, K_WUP, K_WDN, K_MMB]
ORDER_KEYS = [*K_FN, K_EQ, K_MINUS]
ORDER_FIX, FIX_AT = 8, (7, 2)              # 누른 뒤 8프레임을 세며 1·6프레임째에 정지(원본 하위 메뉴의 둘째 키가 늦게 와도 덮게 두 번)
NUM_FROM = 4                              # 고른 대형이 이 수 이상이면 이름 대신 번호(셋째 줄이 오른쪽 아래 체력 막대에 닿지 않게, 2026-12-05 게임 내 확인)
ORD_CHARGE, ORD_STAND = 2, 11            # mordr_charge, mordr_stand_ground
ORD_HOLD, ORD_HOLD_FIRE, ORD_FIRE = 0, 12, 13   # mordr_hold(고수, 명령 위치 표식), mordr_hold_fire, mordr_fire_at_will
# 일제 사격(2026-12-06 사용자 결정 '수동·발사·자동'). 병사의 조준 상태를 읽는 연산이 없어 시간으로 흉내 낸다:
# 수동은 사격 중지, 발사 키에 FIRE_MS 동안 자유 사격 뒤 다시 중지. 자동은 FIRE_MS 자유 사격과 AUTO_HOLD 사격 중지를 되풀이(켜면 바로 쏨)
FIRE_MS, AUTO_HOLD = 2500, 4000
SPD0, SPD_LO, SPD_HI = 100, 25, 400       # 카메라 이동 속도(%), 한 번에 x5/4·x4/5
PAN_K, PAN_BASE = 2, 300                 # 가운데 끌기: 화면 1000 단위당 (높이 + 3 m) x 2만큼 땅을 끌어 옮긴다
DRAG_TH = 6                              # 가운데 버튼을 이만큼(1000 x 750 좌표) 넘게 움직이면 끌기, 아니면 클릭(대형 고르기)
# 고르기: 아군 병사의 가슴(발 위 1 m)을 화면 좌표로 바꿔 마우스와 가로+세로 차가 PICK_PX(1000 x 750 좌표) 안인 것 중 가장 가까운 병사의 대형.
# WSE2 cast_ray_agents는 광선 방향 규약을 확인하지 못해 쓰지 않는다. 카메라 뒤(카메라 기준 앞쪽 거리 1 m 이하)는 보지 않는다
PICK_Z, PICK_PX, FRONT = 100, 30, 100
LABEL_Z, ORDER_Z = 250, 50               # 이름표는 평균 위치 2.5 m 위, 명령 위치 표식은 지면 0.5 m 위
MK_SIZE, SEL_INK = 750, 0x83F4D2          # 표식 글자 크기, 고른 대형 색(원판의 초록 강조 대신)
# 표식을 숨기는 화면 구역: 아래 힌트 줄(y 92 미만), 위 힌트 줄(y 700 넘음), 좌우 끝, 왼쪽 아래 엔진 알림 구역(x 20~360, y 85~190)을 글자 폭만큼 넓힌 곳
MK_X0, MK_X1, MK_Y0, MK_Y1, MK_NX, MK_NY = 10, 990, 76, 660, 420, 200
# 이름표끼리 이만큼(가로) 안이고 세로로 한 줄(22) 안이면 뒤 번호를 한 줄씩 위로 올린다. [번호]가 제 이름표와 (가로, 세로) 이만큼 안이면 [번호]를 숨긴다(글자 크기에서 어림한 값)
MK_NEAR_X, LABEL_DY, ORD_NEAR = 160, 22, (110, 20)
# 글 너비의 반(어림): 화면 요소(버튼·지도·카드)에 걸리는지 볼 때 쓴다. 이름표, [번호], 대기열 깃발, 점·화살표
W_LAB, W_ORD, W_FLAG, W_DOT = 70, 15, 45, 5
# 조작 안내 세 줄은 화면 맨 위, '고른 대형' 줄은 아래 대형 버튼 바로 위(2026-12-14 사용자 결정. 그 전에는 세 줄이 화면 아래, 한 줄이 위였다)
HINT_Y, HINT_SZ, SEL_Y, SEL_SZ = (724, 705, 686), 680, 51, 760      # 안내 세 줄(이동, 고르기와 명령, 가운데 버튼·속도·일제 사격)의 y와 글자 크기, '고른 대형' 줄
# 배치 단계(2026-12-06 사용자 결정: Immersive 전투 계획과 배치 단계 둘 다, 전투 직전 메뉴에서 묻기, 적도 제자리에 붙잡기).
# 원판(Bannerlord 본편)의 배치 단계를 흉내 낸다: 전투가 열리면 모든 병사를 제자리에 붙잡고(공격하지 않는 지정 목적지) 자유 카메라를 켠다.
# 대형을 골라 지면을 클릭하면 그 대형을 그 자리에 줄 세워 옮긴다(시작 자리에서 설정한 배치 거리 안, 기본 DEP_R). 전투 시작(버튼·키)에 붙잡은 것을 푼다. 시간은 멈추지 않는다
DEP_R = 5000                              # 배치할 수 있는 거리 기본값(cm, 배치를 시작할 때 플레이어 자리에서). 설정 화면에서 바꾼다
DEP_M_LO, DEP_M_HI = 10, 1000             # 설정 화면에서 고를 수 있는 배치 거리(m)
DEP_WAIT = 3                              # 전투가 열린 뒤 이 프레임 수를 지나 배치에 들어간다(병사가 다 생긴 뒤)
ROW_N, SP_X, SP_Y = 20, 150, 250          # 배치 줄: 한 줄 인원, 옆 간격, 줄 간격(cm). 앞 = 카메라가 보는 쪽
HOLD_DT = '0.250000'                      # 배치 중 이 간격(초)마다 모든 병사를 지금 자리에 다시 붙잡는다
# (2026-12-06 게임 내 확인: 원본 Immersive 트리거(mst_lead_charge 0.5초마다 6번·병사 생성 때 ip_deploy_apply, 명령 때 ip_deploy_release)와
#  PoP 대형 트리거가 붙잡은 것을 공격하는 지정 목적지로 덮거나 지워, 배치 중 궁병이 쏘고 전투가 시작 전에 끝났다)
DEP_TXT_Y, DEP_SZ, GO_POS = 657, 800, (500, 603)       # 배치 안내 줄(안내 세 줄 아래)과 글자 크기, 전투 시작 버튼
GO_RECT = (440, 606, 559, 641)            # 이 안을 왼쪽 클릭하면 지면 클릭 대신 전투 시작: 보이는 버튼 면(2026-12-11 게임 측정: GO_POS에서 x -60~58, y 3~37. 오른쪽·위 끝은 들지 않아 1을 더한 값)
IP_PLAN, IP_TIERS, IP_SLOTS = 202, 203, (230, 240, 250)   # Immersive 슬롯(trp_player): 고른 계획, 쓸 수 있는 계획 수, 대형 0~3의 풀림·줄 번호·명령 줌
GRC_ALL = 9                               # grc_everyone(팀 전체)
HIT_TRIGGER = '-28.000000'                # ti_on_agent_hit: 배치 중 피해를 0으로(원본 피격 트리거 뒤에 붙어 마지막에 정한다)
# 2026-12-07 대형 줄 수·간격(사용자 결정 '화면 버튼 + 게임 키'). WSE2 모드용 게임 키는 gk_custom_1~20뿐이고(WSE2 SDK header_triggers_addon.py)
# 19개를 이미 써서 7개를 더할 수 없다. 원본 대형 명령(F2 하위 메뉴: 1~5열 횡대·밀집·산개, 조작 설정의 원본 명령 키)이 자유 카메라 안에서도
# 듣게 정지 덮기에서 빼고(ORDER_TRIGGER로 명령 번호를 받는다), 화면 버튼 7개를 더한다. 배치 중이면 그 대형을 그 줄 수·간격으로 다시 세운다
ORDER_TRIGGER = '-71.000000'              # ti_on_order_issued: 인자 1 = 명령 번호(mordr_*)
ORD_CLOSER, ORD_SPREAD, ORD_ROW1 = 7, 8, 22   # mordr_stand_closer, mordr_spread_out, mordr_form_1_row(~26 = 5열)
# 정지로 덮지 않는 원본 명령: 말 타기·내리기, 밀집·산개, 무기·사격 명령(15~21), 줄 수(22~26). 덮는 것은 고수·따라와·돌격·제자리·전진·후퇴(0 1 2 5 6 11 14)
NOFIX_ORDERS = [3, 4, 7, 8, 9, 10, 12, 13, *range(15, 27)]
SL_LO, SL_HI, SP_STEP = -1, 3, 50         # 간격 단계 범위, 단계마다 옆·줄 간격에 더하는 cm
DIV_GAP = 300                             # 여러 대형을 함께 배치하면 대형마다 따로 줄 세워 이만큼(cm) 띄워 옆으로 놓는다
DRAG_MIN = 100                            # 왼쪽 끌기: 누른 지면에서 이만큼(cm) 넘게 끌어야 방향을 정한다(아니면 그냥 클릭)
ARROW_N = 6                               # 끌기 화살표: 누른 곳부터 점 6개 + 끝에 화살표 머리(작은 지도의 플레이어 화살표 메시를 화면 방향으로 돌린다)
ARROW_DOT, ARROW_HEAD = 450, 1400         # 점·머리 크기(작은 지도는 점 200, 플레이어 500)
# 대형 버튼(화면 아래 가로 줄, 부대 카드와 같은 모양. 2026-12-14 사용자 결정. 그 전에는 오른쪽 세로 줄의 게임 버튼): (글, 명령). 그리기와 켜짐은 rtc_units.py
FORM_BTNS = [('b1', ORD_ROW1), ('b2', ORD_ROW1 + 1), ('b3', ORD_ROW1 + 2), ('b4', ORD_ROW1 + 3), ('b5', ORD_ROW1 + 4), ('b_closer', ORD_CLOSER), ('b_spread', ORD_SPREAD)]
BTN_Y, BTN_W, BTN_H, BTN_GAP = 14, 122, 32, 4
BTN_XS = [250 + i * (BTN_W + BTN_GAP) for i in range(4)]
BTN_RECT = (246, 10, 754, 48)
Z_BTN = 20                                # 네 분류, 세부 명령은 OD.Z_ITEM부터
MAP_R, MAP_T = 990, 740                   # PoP 작은 지도의 오른쪽·위 끝(prsnt_mini_map: 판 왼쪽 아래 = (990 - 너비 - 20, 740 - 높이 - 20))
MINI = 'prsnt_mini_map'
MINI_SCRIPTS = ('pf_update_order_panel_map', 'update_order_flags_on_map')
MINI_ON = 'pf_g_mini_map'                 # PoP 작은 지도 옵션(0이면 그리지 않음, 원본 전투 트리거와 같은 조건)
H_MINI_X = 410                            # 작은 지도가 있으면 위 안내(조작 세 줄·배치 안내)의 가운데를 왼쪽으로(지도는 약 770부터)
HINT_PLATE = (0x030607, 0xCC)              # 위 안내 두 줄 뒤의 바탕판(색, 불투명도): 밝은 하늘에 글자가 묻히지 않게(2026-12-11 게임 확인)
PLATE_SEL = (250, 50, 500, 23)             # '고른 대형' 줄 뒤의 바탕판(왼쪽 x, 아래 y, 너비, 높이)
PLATE_W, PLATE_Y, PLATE_H, PLATE_DEP = 690, 681, 61, (652, 27)      # 그 판의 너비(가운데는 글과 같다)·아래 y·높이, 배치 안내 줄 판의 아래 y·높이

# 카메라 수치(고정 소수 100 = cm, 각도는 도 x 100)
PITCH0, RAISE0 = -3500, 1000             # 켤 때 내려다보는 각도, 몸(눈높이) 위로 올리는 높이(RTS Camera와 같은 10 m)
EYE = 170                                # 몸 위치에서 눈높이(cm)
PITCH_LO, PITCH_HI = -8900, 1000         # 고개 숙임·듦 한계
MIN_H, MAX_H = 150, 15000                # 지면 위 높이 범위
SPEED0, SPEED_H, FAST = 800, 3, 3        # 초당 cm = SPEED0 + 높이 x SPEED_H / 2, Shift면 x FAST
WHEEL_BASE, WHEEL_PCT = 200, 24          # 휠 한 칸 = 2 m + 현재 지상고의 24%
ZOOM_MS = 180
# 플레이어 에이전트에만 둔다. 거리 0이면 나머지 값은 읽지 않는다.
Z_DIST, Z_FROM, Z_TIME, Z_DEP, Z_STAMP = range(4680, 4685)
YAW_KEY = 9                              # Q·E: ms마다 도 x 100(초당 90도)
DRAG_YAW, DRAG_PITCH = 18, 12            # 오른쪽 끌기: 화면 1000 단위당 180도, 120도
EDGE = 3                                 # 화면 가장자리 이동 폭(1000 x 750 좌표)
ARM_FRAMES = 3                           # 켠 뒤 이 프레임 수 안에는 F10으로 끄지 않는다(실제 시간이 늘지 않는 경우에도 듣게 프레임으로 센다)
DT0 = 16                                 # 지난 프레임부터 시간이 0으로 읽히면 대신 쓰는 ms
# 숨긴 몸: 대역 아래(대역이 없거나 쓰러졌으면 몸의 원래 자리 아래) 지면 50 m 밑. 2026-12-07 사용자 보고: 장면 구석에 두었더니
# 명령 지도(Backspace)에 몸이 왼쪽 아래 점으로 보이고, 배치가 끝날 때 다시 생각한 적 일부가 그 몸으로 달려갔다. 대역 아래에 두면 점과 적의 목표가 대역과 겹친다
STASH_DEPTH = 5000
RAY_STEP, RAY_N, RAY_MAX, RAY_BISECT = 200, 500, 100000, 8   # 지면 찾기: 2 m씩 1 km까지, 뒤에 반으로 나누기 8번
# 위치 레지스터: 50 원하는 카메라 위치, 51 카메라(회전 포함), 52 마우스, 53 이동 계산, 54 지면, 55·56 장면 경계,
# 57 지면 찾기 결과, 58·59 마우스 광선, 60 지면 비교. 원본 지도 이동 연산은 1·3·60을 쓴다(3 = 목표)
P_WANT, P_CAM, P_MOUSE, P_MOVE, P_GROUND, P_BMIN, P_BMAX, P_HIT, P_R0, P_R1, P_CMP = 50, 51, 52, 53, 54, 55, 56, 57, 58, 59, 61
P_BODY = 62                              # 몸을 옮길 자리
# 고르기·표식: 병사·표식 자리, 카메라 기준 상대 위치(앞 = y), 화면 좌표. 새 레지스터를 쓰지 않고 지면 찾기·이동 계산의 것을 다시 쓴다
# (64부터는 원본 공성탑 스크립트가 쓴다: header_common pos_belfry_begin = 64. 지면 찾기·이동 계산과 같은 스크립트 안에서 함께 쓰지 않는다)
P_PK, P_LOC, P_SCR = P_HIT, P_CMP, P_MOVE
# 대역(spawn_agent)은 소속 부대가 없어(-1) 원본 에이전트 생성 트리거의 부대 조회가 'Invalid Party ID: -1'을 낸다(2026-12-05 게임 내 확인:
# mst_lead_charge 생성 트리거의 agent_reassign_team·party_get_morale). 그런 생성 트리거는 대역을 만드는 동안(rtc_spawn 1) 건너뛰게 조건을 붙인다
SPAWN_TRIGGER = '-25.000000'             # ti_on_agent_spawn
SPAWN_PARTY = ('call_script agent_reassign_team', 'agent_get_party_id ')
# 2026-12-08(사용자 보고: 들판 전투 배치 중 시작을 누르지 않았는데 적이 움직임): PoP 적 AI 전술 트리거(전술 시작 battle_tactic_init,
# 5초마다 battle_tactic_apply, 규율 세력 field_tactics 첫 판·1초마다)가 배치 중에도 돌아 적에게 목적지·명령을 주거나 붙잡음을 지웠고,
# 0.25초마다 다시 붙잡기 전까지 적이 걸어 나갔다. 이 스크립트를 부르는 트리거는 배치 중(첫 프레임의 rtc_dreq 2, rtc_dep 1·2) 돌지 않게 조건을 붙인다.
# 첫 프레임은 원본 트리거가 전장 지휘 시작 트리거(목록 끝)보다 먼저 조건을 보므로 메뉴에서 고른 값(rtc_dreq 2)으로 막는다. 한 번만 도는 것은 배치가 끝난 뒤 돈다
TACTIC_SCRIPTS = ('battle_tactic_init', 'battle_tactic_apply', 'field_tactics')
DEP_GUARD = ['!eq rtc_dreq 2', '!is_between rtc_dep 1 3']
# 가드를 거는 원본 트리거 수(템플릿마다). 원본의 꼴이 달라져 못 찾으면 msts가 멈춘다. 생성 가드는 대역이 있는 빌드에만 건다
SPAWN_GUARD_N = {'mst_lead_charge': 1, 'mst_castle_attack_walls_defenders_sally': 1}
TACTIC_GUARD_N = {'mst_lead_charge': 4, 'mst_castle_attack_walls_defenders_sally': 2}


def tactic_call(s):
    return s.split()[:1] == ['call_script'] and len(s.split()) > 1 and s.split()[1] in TACTIC_SCRIPTS


SLOT_COURAGE = 16                        # mst_lead_charge 생성 트리거가 계산해 두는 에이전트 슬롯(건너뛰므로 플레이어 값을 옮겨 준다)
# 2026-12-07 대역의 대형(사용자 결정 '그 대형의 한 명으로'): PoP가 병사를 나누는 기준(생성 트리거·init_correct_troop_type)과 같게
# 말을 탔으면 기병(2), 무기 칸 0~3에 활·쇠뇌·권총·총이 있으면 궁병(1), 아니면 보병(0). 병종 병과를 먼저 바꿔 만든다
# (원래 대형에 명령이 가면 그 대형으로 돌아가는 엔진 버그). PoP는 에이전트 슬롯 46을 대형으로 보고 1초마다 되돌리므로 같이 둔다
SLOT_DIV = 46
RANGED_TYPES = (8, 9, 16, 17)            # itp_type_bow, crossbow, pistol, musket
# 2026-12-07 전투 중 끌기·배치한 대형 유지(사용자 결정 '다음 명령까지 그대로'). PoP는 1초 트리거(mst_lead_charge)가 5초마다
# 대형 0~2를 저장한 자리에 적 평균 위치 쪽으로 다시 세워(form_infantry 등) 끈 방향·줄이 몇 초 만에 덮였다(규율 없는 세력과의 전투에서는
# 끌기가 PoP 자리를 바꾸지 않아 옛 자리로 돌아갔다). 그래서 끈 대형은 PoP 대형을 끄고(PoP 돌격처럼 대형 종류 0) 병사마다 지정 목적지(공격함)로
# 줄 자리에 세우고, 그 대형의 이동 명령이 고수가 아니게 되거나 명령 위치가 줄 가운데에서 BH_EPS 넘게 옮겨지면(다른 명령) 풀어 준다
PF_TYPES = ['infantry_formation_type', 'archer_formation_type', 'cavalry_formation_type']   # PoP 대형 0·1·2의 대형 종류(0 = 없음)
# 2026-12-07 게임 확인(fin37 진단판): PoP 사수 AI(pf_shooter_ai, 0.3초마다)가 이동 명령이 고수·돌격인 대형의 도보 사수(활·쇠뇌·투척·총)의
# 지정 목적지를 지워(고수면 agent_clear_scripted_mode) 투창 든 보병·궁병만 몇 초 만에 엔진 기본 대형으로 돌아갔다(말 탄 기병은 그대로).
# 그래서 전투 중 붙잡은 대형에는 고수 대신 제자리 정지(ORD_STAND, 사수 AI가 보지 않음)를 주고, 병사마다 줄 자리를 슬롯에 두어
# KEEP_DT마다 다시 준다(사수 AI가 정지로 바뀔 때 한 번 지우는 것과 다른 지우기 대비). 슬롯 번호는 모든 모드가 쓰지 않는 1210~1212
SLOT_TK, SLOT_TX, SLOT_TY = 1210, 1211, 1212   # 붙잡은 대형 번호 + 1(0 = 없음), 줄 자리 x·y(cm)
SLOT_TN, SLOT_TP = 1213, 1214                  # 줄 자리 번호 + 1(0 = 없음), 그 줄의 한 줄 인원: 증원을 마지막 자리 다음부터 세운다(line_join). SLOT_TK가 0이면 읽지 않는다
SLOT_DH = 1215                                 # 대역의 슬롯: 대역이 처음 탄 말의 에이전트 번호 + 1(0 = 없음). 내리거나 떨어진 뒤에도 끌 때 그 말을 지우는 데 쓴다
SLOT_ROUT = 15                                 # PoP 도주 상태(0이 아니면 도주 중: 다시 주지 않는다)
KEEP_DT = '0.500000'
SHOOTER = 'pf_shooter_ai'                      # PoP 도보 사수 AI
BH_EPS = 100
# 2026-12-13 명령 대기열(사용자 결정: Shift를 누른 채 이동·줄 세우기·돌격을 내면 차례로 쌓음, 대형마다 따로 넘어감, 교전 중에도 그대로, 고른 대형의 깃발과 경로).
# 전역 변수 자리가 1칸뿐이라(VAR_END) 플레이어 에이전트의 슬롯에 둔다: 전투마다 새 에이전트라 처음이 0이고 세이브에 남지 않는다.
# 대형 k의 칸은 QB + QW x k부터: 개수(0번 항목 = 지금 하는 명령, 나머지 = 기다리는 명령), 상태(0 아직 내지 않음, 1 냄, 2 명령 위치를 적음),
# 적어 둔 명령 위치 x·y(cm), 이어서 항목마다 종류·x·y(cm)·앞 방향(도 x 100). QDRAW = 지난번 그린 묶음 수. 슬롯 1400~1760은 어느 모드도 쓰지 않는다
QB, QHEAD, QF, QMAX = 1400, 4, 4, 9
QW = QHEAD + QF * QMAX
QDRAW = QB + QW * 9
Q_MOVE, Q_LINE, Q_CHARGE = 1, 2, 3
Q_OK, Q_FULL, Q_LAST = 1, 2, 4            # rtc_q_push가 돌려주는 값(비트)
Q_DT = '0.250000'                         # 이 간격(초)마다 도착을 본다
# 도착: 대형의 평균 위치가 목표에서 이 안(cm). 이동은 Q_NEAR + 인원 x Q_NEAR_N(인원은 Q_NEAR_MAX까지만: 원본·PoP 대형은 명령 위치 뒤로 줄이 깊어진다),
# 줄 세우기는 병사마다 받은 줄 자리의 평균에서 Q_LINE_NEAR
Q_NEAR, Q_NEAR_N, Q_NEAR_MAX, Q_LINE_NEAR = 800, 10, 120, 500
Q_EPS = 300                               # 명령 위치가 적어 둔 자리에서 이만큼(가로+세로 cm) 넘게 옮겨졌으면 사용자의 새 명령
# 표시: 묶음(깃발 글 1 + 그 앞 구간의 점 Q_DOTS) Q_SETS개를 끌기 화살표 바로 뒤에 이어 만든다(첫 번호 = rtc_aw0 + ARROW_N + 1). 세 대형까지 다 그린다
Q_SETS, Q_DOTS, Q_DOT = 3 * QMAX, 4, 300

TF_CENTER, TF_LEFT, TF_OUTLINE = U.TF_CENTER, U.TF_LEFT, U.TF_OUTLINE
HINT_INK = 0xFFFFFF                      # 힌트 글자: 흰색 + 검은 외곽선(밤 장면에서 검은 글자가 묻혔다, 2026-12-05 게임 내 확인)

KEY_LINES = [
    ('k1', '{s40}: 자유 카메라 켜기와 끄기'),
    ('k2', '{s41} {s43} {s42} {s44}: 이동 ({s49}: 빠르게, 마우스를 화면 가장자리에 대도 이동)'),
    ('k3', '{s45} {s46}: 좌우로 돌기,  오른쪽 버튼을 누른 채 끌기: 시점 돌리기'),
    ('k4', '마우스 휠, {s47} {s48}: 높이'),
    ('k5', '1~9 또는 카드: 부대 선택   0: 전체   병종 수: 목록   Ctrl: 추가/제외   카드 두 번: 시점 이동'),
    ('k6', '왼쪽 클릭: 고른 대형이 그 지면으로 가서 고수 (누른 채 끌면 끈 방향이 앞)'),
    ('k7', '{s50}: 돌격,  {s51}: 그 자리에 정지,  {s58}: 배치 중 전투 시작'),
]
KEY_LINES2 = [   # 2026-12-06 더함(문구 목록 끝에)
    ('k8', '가운데 클릭: 가리킨 아군 병사의 대형 고르기 (Ctrl: 더하고 빼기),  가운데 버튼을 누른 채 끌기: 이동'),
    ('k9', '{s52} {s53}: 이동 속도 ({s54}: 처음 속도),  {s55}: 수동 일제 사격,  {s56}: 발사,  {s57}: 자동 일제 사격'),
]
KEY_LINES3 = [   # 2026-12-07 더함(문구 목록 끝에)
    ('k10', '아래 이동, 진형, 사격, 무장을 눌러 명령 열기. 진형은 여러 번 조정할 수 있습니다.'),
]
KEY_LINES4 = [   # 2026-12-13 더함(문구 목록 끝에)
    ('k11', f'Shift를 누른 채 왼쪽 클릭/끌기, {{s50}}: 대기열에 더하기 (대형마다 {QMAX - 1}개까지 차례로, Shift 없이 명령하면 지움)'),
]
TEXTS = [
    ('open', '전장 지휘'),
    ('title', '전장 지휘'),
    ('on', '전장 지휘 사용 (전투 중 {s40})'),
    ('on_note', '전장 지휘 사용을 끄면 전투에 개입하지 않습니다. 공용 설정입니다.'),
    ('keys', '전투 중 조작   (키는 설정 > 조작 설정의 "전장 지휘" 항목에서 바꿉니다)'),
    *KEY_LINES,
    ('warn', '켜면 몸(말 포함)을 숨기고 같은 장비와 능력치의 대역이 싸웁니다. 끄면 대역 자리로 돌아오고, 대역이 쓰러지면 기절합니다.' if DECOY
     else '살아 있을 때 켜면 몸(타던 말 포함)을 전장 구석 땅속에 숨기고, 끄면 원래 자리로 돌아옵니다.'),
    ('done', '완료'),
    ('h1', '{s41} {s43} {s42} {s44} 이동   {s45} {s46} 돌기   휠 높이   {s49} 빠르게   Shift+명령 대기열'),      # 엔진 키 이름이 길어(Left Arrow 등) 첫째 줄을 줄였다(2026-12-05 게임 내 확인: 오른쪽 아래 초상화와 겹침)
    ('h2', '1~9 대형 고르기 (Ctrl 더하고 빼기)   0 전체   왼쪽 클릭/끌기 이동   오른쪽 끌기 시점   {s50} 돌격   {s51} 정지   {s40} 끝내기'),
    ('sel', '고른 대형:'),
    ('cat', '{s1} {s2}'),
    ('sel0', '고른 대형: 없음'),
    ('alive', '{s1}'),      # 쓰지 않는다(문자열 번호를 지키려고 자리만 남김). 2026-12-14 사용자 결정: '고른 대형' 줄에 몸·대역 안내를 붙이지 않는다(설정 화면의 warn에 있다)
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
    # 2026-12-06 더함(끝에만)
    ('k_nomark', '{!}nomark'),
    ('on2', '화면 표식 (대형 이름표와 명령 위치)'),
    *KEY_LINES2,
    ('h3', '가운데 클릭 선택   가운데 끌기 이동   {s52} {s53} 속도 ({s54} 처음)   {s55} 수동 일제 사격   {s56} 발사   {s57} 자동'),
    ('spd', '전장 지휘: 카메라 이동 속도 {reg1}%'),
    ('nopick', '전장 지휘: 가리킨 곳에 아군 병사가 없습니다.'),
    ('mk_lab', '{reg1} {s1} ({reg2})'),
    ('mk_lab1', '{reg1} {s1} ({reg2}) (수동 사격)'),
    ('mk_lab2', '{reg1} {s1} ({reg2}) (자동 사격)'),
    ('mk_ord', '[{reg1}]'),
    ('v_man', '전장 지휘: 고른 대형 수동 일제 사격 (사격 중지, {s56} 키로 발사)'),
    ('v_auto', '전장 지휘: 고른 대형 자동 일제 사격'),
    ('v_off', '전장 지휘: 고른 대형 일제 사격 끔 (자유 사격)'),
    ('v_fire', '전장 지휘: 고른 대형 일제 사격!'),
    ('v_none', '전장 지휘: 고른 대형이 없습니다.'),
    # 2026-12-06 배치 단계(끝에만)
    ('dep_txt', f'배치 중 / 사격 중지    시작 지점에서 {{reg2}} m 안을 클릭해 배치 (끌어서 방향 지정)'),
    ('go', '전투 시작 ({s%d})' % KREG['go']),
    ('dep_on', '전장 지휘: 배치를 시작합니다. 전투를 시작할 때까지 병사들은 제자리에 있습니다.'),
    ('dep_far', '전장 지휘: 시작 자리에서 {reg2} m 안에만 배치할 수 있습니다(클릭한 곳 {reg1} m).'),
    ('k_deprange', '{!}deprange'),
    ('on3', f'배치 거리 (시작 자리에서, m, 기본 {DEP_R // 100}, {DEP_M_LO}~{DEP_M_HI})'),
    ('dep_moved', '전장 지휘: 고른 대형을 그 자리에 배치했습니다.'),
    ('dep_go', '전장 지휘: 전투 시작!'),
    # 2026-12-07(끝에만)
    *KEY_LINES3,
    ('moved_dir', '전장 지휘: 고른 대형을 그 방향으로 세워 보냈습니다.'),
    ('b1', '1열'), ('b2', '2열'), ('b3', '3열'), ('b4', '4열'), ('b5', '5열'), ('b_closer', '밀집'), ('b_spread', '산개'),
    ('f_rows', '전장 지휘: 고른 대형 {reg1}열 횡대'),
    ('f_closer', '전장 지휘: 고른 대형 밀집'),
    ('f_spread', '전장 지휘: 고른 대형 산개'),
    # 2026-12-12(끝에만): 배치 중 둘째 힌트 줄, 배치 중 자유 카메라를 껐을 때
    ('h2d', '1~9 대형 고르기 (Ctrl 더하고 빼기)   0 전체   왼쪽 클릭/끌기 배치   오른쪽 끌기 시점   {s%d} 전투 시작   {s40} 끝내기' % KREG['go']),
    ('dep_off', '전장 지휘: 아직 배치 중입니다. {s%d} 전투 시작   {s40} 배치 화면 열기' % KREG['go']),
    # 2026-12-12(끝에만): 설정 화면 하단 바와 기본값 확인 창
    ('reset', '기본값'),
    ('esc', 'Esc: 완료'),
    ('ask', '전장 지휘 설정을 기본값으로 되돌립니다.^색원 150 m, 지형 끔, 배치 50 m. 저장 편성은 유지됩니다.'),
    ('ok', '확인'),
    ('cancel', '취소'),
    # 2026-12-13(끝에만): 명령 대기열
    *KEY_LINES4,
    ('q_add', '전장 지휘: 고른 대형의 대기열에 더했습니다.'),
    ('q_full', f'전장 지휘: 대기열이 찬 대형이 있습니다({QMAX - 1}개까지).'),
    ('q_last', '전장 지휘: 대기열이 돌격으로 끝나는 대형에는 더하지 않습니다.'),
    ('q_flag', '[{reg1}] {reg2}번째'),
    ('q_flagc', '[{reg1}] {reg2}번째 돌격'),
    # 2026-12-13(끝에만): 부대 카드
    *UN.TEXTS,
    # 2026-12-14(끝에만): 나누기·합치기·편성대로
    *SP.TEXTS,
    # 2026-12-14(끝에만): 저장 편성
    *FO.TEXTS,
    # 2026-12-14(끝에만): 병종 목록과 병종별 명령
    *KD.TEXTS,
    *OD.TEXTS,
    *(PB.TEXTS if UPROBE else []), *OPT.TEXTS,
]
# 전투 직전 메뉴(Immersive Pendor 0.45b menu_ip_prebattle). Immersive 조립본에서도 이 메뉴로 가는 곳이 없어 게임에 나오지 않았다(2026-12-06 확인).
# 들판 전투를 여는 두 선택지의 끝(전투 결과 메뉴로 넘기고 전투 화면 열기)을, 전장 지휘가 켜져 있으면 이 메뉴로 가게 바꾼다
ENCOUNTER = [('menu_simple_encounter', 'mno_encounter_attack', ['!is_between g_encounter_type 1 3']),     # 1·2는 마을 습격(다른 미션)
             ('menu_join_battle', 'mno_join_attack', [])]
LAUNCH = ['jump_to_menu menu_battle_debrief', 'change_screen_mission']
PREBATTLE, PLANMENU = 'menu_ip_prebattle', 'menu_ip_deploy'
PB_OPTS = ['mno_ip_pb_normal', 'mno_ip_pb_l1', 'mno_ip_pb_l2', 'mno_ip_pb_l3']
NEW_OPTS = [('mno_rtc_dep', 0, '병력을 배치한 뒤 전투를 시작한다. (전장 지휘)'),
            *[(f'mno_rtc_dep{k}', k, f'준비한 위치에 세운 뒤 배치하고 시작한다. (계획 {r})') for k, r in ((1, 'I'), (2, 'II'), (3, 'III'))]]
PLAN_OPT = ('mno_rtc_plan', '전투 계획을 고친다.')
PLAN_DONE = 'mno_ip_done'
Q = {k: f'qstr_rtc_{k}' for k, _ in TEXTS}
ELSE = 'else_try_begin'
NAMES = ['rtc_cfg_load', 'rtc_cfg_save', 'rtc_cam_apply', 'rtc_cam_off', 'rtc_ground', 'rtc_sel_sync', 'rtc_move', 'rtc_hint_update',
         'rtc_body_hide', 'rtc_body_keep', 'rtc_body_back', 'rtc_key_names',
         # 2026-12-06 더함(끝에만)
         'rtc_pick', 'rtc_marks', 'rtc_mark_at', 'rtc_volley_keys', 'rtc_volley_tick',
         'rtc_dep_enter', 'rtc_dep_place', 'rtc_dep_end', 'rtc_dep_hold',
         # 2026-12-07 더함(끝에만)
         'rtc_line_watch', 'rtc_click', 'rtc_drag_draw', 'rtc_form_state', 'rtc_dep_redo', 'rtc_form_btn', 'rtc_minimap', 'rtc_ui_zone',
         # 2026-12-12 더함(끝에만)
         'rtc_line_join',
         # 2026-12-13 더함(끝에만): 명령 대기열
         'rtc_q_clear', 'rtc_q_push', 'rtc_q_set', 'rtc_q_add', 'rtc_q_run', 'rtc_q_tick', 'rtc_q_draw',
         # 2026-12-13 더함(끝에만): 부대 카드(rtc_units.py)
         *UN.NAMES,
         # 2026-12-14 더함(끝에만): 나누기·합치기·편성대로(rtc_split.py)
         *SP.NAMES,
         # 2026-12-14 더함(끝에만): 저장 편성(rtc_form.py)
         *FO.NAMES,
         # 2026-12-14 더함(끝에만): 병종별 고르기와 명령(rtc_kinds.py)
         *KD.NAMES, *OD.NAMES, *(PB.NAMES if UPROBE else [])]

MOVE_ORDERS = [o for o, _ in UN.ORDERS]      # 원본 이동 명령(고수·따라와·돌격·전진·물러남·정지·후퇴)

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
    """자유 카메라를 끈다. 쓰러졌으면 PoP 사망 카메라(deathcam_on 1)에 넘기고, 아니면 원래 시점으로.
    넘길 때 PoP 회전식이 되돌리는 고개 각도(deathcam_total_rotx, 도 x 10000)를 지금 각도로 맞춘다(안 맞으면 좌우로 돌릴 때 화면이 기운다).
    사망 카메라 트리거가 없는 템플릿(rtc_fl 비트 2, DC_TEMPLATES 밖)이면 쓰러졌어도 원래 시점으로 돌린다(허공에 멈추지 않게)."""
    return ['assign rtc_cam -1',      # F10을 뗄 때까지 다시 켜지 않는다(같은 프레임에 전투 트리거가 다시 켜는 것을 막음)
            # 병종을 골라 둔 채면 그 병종들의 대형을 고른 것으로 바꾼다(밖에서는 병종 명령이 없고, 아무 대형도 듣지 않으면 원본 명령 키가 먹지 않는다)
            *iff(*KD.flag(KD.FL_KS), 'get_player_agent_no :l20', 'ge :l20 0', 'agent_get_team :l21 :l20', 'call_script rtc_kd_divs', 'assign :l22 reg0', 'call_script rtc_kd_unsel',
                 *per_div(':l23', ':l24', 'store_and :l25 :l22 :l24', 'gt :l25 0', 'team_set_order_listener :l21 :l23 1')),
            'assign rtc_fix 0', 'call_script rtc_body_back',
            'try_begin', 'main_hero_fallen', 'store_and :l19 rtc_fl 2',
            'try_begin', 'gt :l19 0', 'assign deathcam_on rtc_dc', 'mission_cam_set_mode 0', ELSE,
            *iff('eq rtc_dc 0', *want_from_vars(), 'set_fixed_point_multiplier 10000',     # 사망 카메라의 Home 위치(고정 소수 10000)
                 f'position_get_x deathcam_death_pos_x {P_WANT}', f'position_get_y deathcam_death_pos_y {P_WANT}', f'position_get_z deathcam_death_pos_z {P_WANT}'),
            'store_mul deathcam_total_rotx rtc_pitch 100', 'assign deathcam_on 1', 'end_try',
            ELSE, 'assign deathcam_on rtc_dc', 'mission_cam_set_mode 0',
            *iff('eq rtc_dep 2', 'call_script rtc_key_names', f'display_message {Q["dep_off"]}'),       # 배치 중 끄면: 병사는 붙잡힌 채라 시작하는 법과 다시 여는 법
            'end_try', 'set_fixed_point_multiplier 100', 'show_object_details_overlay 1']      # 켤 때 끈 대상 이름 상자를 되돌린다


def body_stash():
    """P_BODY = 숨길 자리: 살아 있는 대역(말을 탔으면 말) 아래, 대역이 없으면 몸의 원래 자리(rtc_hx·hy) 아래, 지면에서 STASH_DEPTH 밑. 고정 소수 100.
    :l8·:l9와 위치 P_BMIN을 쓴다(부르는 쪽의 :l1·:l3은 건드리지 않는다)."""
    return ['set_fixed_point_multiplier 100', f'init_position {P_BODY}', f'position_set_x {P_BODY} rtc_hx', f'position_set_y {P_BODY} rtc_hy',
            *iff('ge rtc_dec 0', 'agent_is_alive rtc_dec', f'agent_get_position {P_BMIN} rtc_dec',
                 f'position_get_x :l8 {P_BMIN}', f'position_set_x {P_BODY} :l8', f'position_get_y :l8 {P_BMIN}', f'position_set_y {P_BODY} :l8'),
            f'position_set_z_to_ground_level {P_BODY}', f'position_get_z :l9 {P_BODY}', f'val_sub :l9 {STASH_DEPTH}', f'position_set_z {P_BODY} :l9']


def decoy_gone():
    """대역(과 그 말)을 숨기고 물리를 끈 뒤 숨길 자리로 옮기고 사라지게 한다(agent_fade_out: 부대 인원을 줄이지 않음. remove_agent는 죽거나 다친 것으로 센다)."""
    def hide(a):
        return ['agent_set_visibility ' + a + ' 0', *iff('agent_is_alive ' + a, 'agent_set_no_dynamics ' + a + ' 1', f'agent_set_position {a} {P_BODY}'), 'agent_fade_out ' + a]
    return [*iff('ge rtc_dec 0', 'agent_get_horse :l3 rtc_dec', f'agent_get_slot :l5 rtc_dec {SLOT_DH}', 'val_sub :l5 1', *body_stash(), *hide('rtc_dec'), *iff('ge :l3 0', *hide(':l3')),
                 *iff('ge :l5 0', '!eq :l5 :l3', 'agent_is_alive :l5', *hide(':l5'))),       # 대역이 내렸거나 떨어진 말(죽은 말의 주검은 그대로)
            'assign rtc_dec -1']


def decoy_copy():
    """대역 전용 병종을 지금의 플레이어로 맞춘다: 원본 copy_complete_troop(이름·속성·스킬·숙련·병과) + 장비 칸·개조 + 얼굴·성별."""
    return ['call_script copy_complete_troop trp_player %s 0' % DECOY_TRP,
            f'try_for_range :l5 0 {EQUIP_SLOTS}', 'troop_get_inventory_slot :l6 trp_player :l5', f'troop_set_inventory_slot {DECOY_TRP} :l5 :l6',
            'troop_get_inventory_slot_modifier :l7 trp_player :l5', f'troop_set_inventory_slot_modifier {DECOY_TRP} :l5 :l7', 'end_try',
            f'str_store_troop_face_keys {DECOY_FACE_S} trp_player', f'troop_set_face_keys {DECOY_TRP} {DECOY_FACE_S}',
            'troop_get_type :l8 trp_player', f'troop_set_type {DECOY_TRP} :l8',
            *decoy_class()]


def decoy_class():
    """:l10 = 대역의 대형(SLOT_DIV 설명): 말을 탔으면(rtc_ride) 2, 무기 칸 0~3에 RANGED_TYPES가 있으면 1, 아니면 0. 대역 병종의 병과도 그렇게 둔다."""
    return ['assign :l10 0',
            'try_for_range :l5 0 4', 'troop_get_inventory_slot :l6 trp_player :l5', 'ge :l6 1', 'item_get_type :l11 :l6',
            *[f'or:eq :l11 {t}' for t in RANGED_TYPES[:-1]], f'eq :l11 {RANGED_TYPES[-1]}', 'assign :l10 1', 'end_try',
            *iff('ge rtc_ride 0', 'assign :l10 2'),
            f'troop_set_class {DECOY_TRP} :l10']


def decoy_spawn():
    """P_BODY(몸 자리)에 플레이어를 복사한 대역 전용 병종을 같은 팀·체력으로 만든다(DECOY일 때만). 대형은 장비로 정한다(decoy_class)."""
    return [*decoy_copy(), f'set_spawn_position {P_BODY}', 'assign rtc_spawn 1', f'spawn_agent {DECOY_TRP}', 'assign rtc_spawn 0', 'assign rtc_dec reg0', 'assign rtc_fell 0',
            f'agent_get_slot :l4 :l0 {SLOT_COURAGE}', f'agent_set_slot rtc_dec {SLOT_COURAGE} :l4',
            'agent_get_team :l2 :l0', 'agent_set_team rtc_dec :l2', 'agent_set_hit_points rtc_dec rtc_hp 1',
            # PoP 생성 트리거가 말이 생길 때 탄 사람을 기병으로 옮기므로(걸어서 켜도) 만든 뒤 다시 정한다
            'agent_set_division rtc_dec :l10', f'agent_set_slot rtc_dec {SLOT_DIV} :l10',
            *iff('eq rtc_ride -1', 'agent_get_horse :l3 rtc_dec', 'ge :l3 0', 'agent_set_horse rtc_dec -1',          # 걸어서 싸우던 중이면 대역도 말 없이
                 'agent_set_visibility :l3 0', 'agent_set_no_dynamics :l3 1', 'agent_fade_out :l3'),
            'agent_get_horse :l3 rtc_dec', 'val_add :l3 1', f'agent_set_slot rtc_dec {SLOT_DH} :l3',                    # 대역이 타고 나온 말을 적어 둔다(decoy_gone)
            *iff('eq rtc_dep 2', f'agent_set_scripted_destination_no_attack rtc_dec {P_BODY} 1')]      # 배치 중이면 대역도 붙잡는다


def body_scripts():
    """살아 있을 때 켜면 몸(타던 말 포함)을 투명하게 하고 물리를 끈 채 숨길 자리로 옮긴다(2026-12-05 사용자 결정: 전장 밖 땅속).
    그 자리에 플레이어를 복사한 대역 전용 병종(DECOY_TRP)으로 같은 팀·체력의 AI 대역을 만든다(2026-12-05 사용자 결정: 대역이 싸움. 싱글에서는
    player_control_agent로 조종을 옮길 수 없다. 2026-12-06 사용자 결정: 대역 전용 병종).
    켜 있는 동안 매 프레임(전투 트리거) 몸을 그 자리에 두고 체력을 대역에 맞춘다. 대역이 쓰러지면 rtc_fell = 1(전투 트리거가 끈다).
    끄면 몸을 대역 자리·방향으로 옮기고(대역이 없으면 원래 자리) 대역을 지운다. 대역이 쓰러졌으면 몸을 기절시킨다. 말을 탔으면 말을 옮긴다(탄 사람이 따라간다)."""
    # 켜면 원본 Immersive 계획의 다시 옮기기(슬롯 202가 1 이상인 동안 0.5초마다·병사 생성 때)를 멈춘다: 그 기준인 플레이어 몸이 숨길 자리로 가고,
    # 대역이 생길 때 대역까지 줄 끝으로 옮겼다(2026-12-06 게임 내 확인)
    hide = ['assign rtc_ag -1', 'assign rtc_ride -1', 'assign rtc_dec -1', 'assign rtc_fell 0', f'troop_set_slot trp_player {IP_PLAN} 0', 'get_player_agent_no :l0',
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
    """셋째 힌트 줄: 고른 대형(또는 고른 병종) 이름. 고른 것·생존이 바뀔 때만 다시 쓴다(rtc_selm). 그때 표식·카드도 이번 프레임에 다시 쓰게 한다(rtc_mkf -1)."""
    mask = ['assign :l2 0', *[x for k in range(9) for x in iff(f'class_is_listening_order :l0 {k}', f'val_add :l2 {1 << k}')],
            *iff('agent_is_alive :l1', 'val_add :l2 512')]
    names = [x for k in range(9) for x in iff(f'class_is_listening_order :l0 {k}', f'str_store_class_name 2 {k}', f'str_store_string 1 {Q["cat"]}')]
    nums = [x for k in range(9) for x in iff(f'class_is_listening_order :l0 {k}', f'assign reg1 {k + 1}', f'str_store_string 1 {Q["num"]}')]
    count = ['assign :l4 0', *[x for k in range(9) for x in iff(f'class_is_listening_order :l0 {k}', 'val_add :l4 1')]]
    return ['store_script_param_1 :l0', 'store_script_param_2 :l1', *mask, *count,
            'try_begin', '!eq :l2 rtc_selm', 'assign rtc_selm :l2', 'assign rtc_mkf -1', f'str_store_string 1 {Q["sel"]}',
            'try_begin', 'ge :l4 9', f'str_store_string 1 {Q["selall"]}', ELSE, f'ge :l4 {NUM_FROM}', *nums, ELSE, *names, 'end_try',
            *iff('eq :l4 0', f'str_store_string 1 {Q["sel0"]}'),
            'overlay_set_text rtc_hint 1', 'store_sub :l5 rtc_hint 2',
            'try_begin', 'eq :l4 0', *KD.flag(KD.FL_KS), f'str_store_string 2 {Q["k_scope"]}', 'overlay_set_text :l5 2', f'overlay_set_color :l5 {UN.FIRE_INK}',
            ELSE, 'call_script rtc_key_names', f'str_store_string 2 {Q["h3"]}', 'overlay_set_text :l5 2', f'overlay_set_color :l5 {HINT_INK}', 'end_try', 'end_try']


def friend(a, team):
    """에이전트 a가 team의 살아 있고 도망치지 않는 사람 병사(숨긴 몸 제외)이고 대형 0~8이면 통과, :l3 = 대형.
    대역은 2026-12-07부터 장비로 정한 대형의 한 명으로 센다(고르기·표식·줄 세우기)."""
    return [f'agent_is_alive {a}', f'agent_is_human {a}', f'!agent_is_routed {a}', f'!eq {a} rtc_ag', f'agent_get_team :l2 {a}', f'eq :l2 {team}',
            f'agent_get_division :l3 {a}', 'is_between :l3 0 9']


def pick():
    """가운데 클릭: 인자 1 = 팀, 2 = 더하고 빼기(1). 마우스에 가장 가까운 아군 병사(화면 좌표, PICK_PX 안)의 대형을 고른다(rtc_sel: 숫자 키·카드와 같다)."""
    return ['store_script_param_1 :l0', 'store_script_param_2 :l1',
            'set_fixed_point_multiplier 1000', f'mouse_get_position {P_SCR}', f'position_get_x :l5 {P_SCR}', f'position_get_y :l6 {P_SCR}',
            'assign :l4 -1', f'assign :l7 {PICK_PX + 1}',
            'try_for_agents :l8', *friend(':l8', ':l0'),
            'set_fixed_point_multiplier 100', f'agent_get_position {P_PK} :l8', f'position_move_z {P_PK} {PICK_Z} 1',
            f'position_transform_position_to_local {P_LOC} {P_CAM} {P_PK}', f'position_get_y :l9 {P_LOC}', f'gt :l9 {FRONT}',
            'set_fixed_point_multiplier 1000', f'position_get_screen_projection {P_SCR} {P_PK}', f'position_get_x :l10 {P_SCR}', f'position_get_y :l11 {P_SCR}',
            'val_sub :l10 :l5', 'val_sub :l11 :l6', 'val_abs :l10', 'val_abs :l11', 'val_add :l10 :l11',
            'gt :l7 :l10', 'assign :l7 :l10', 'assign :l4 :l3', 'end_try',
            'try_begin', 'ge :l4 0', 'call_script rtc_sel :l0 :l4 :l1',
            ELSE, f'display_message {Q["nopick"]}', 'end_try']


def marks():
    """화면 표식: 인자 1 = 팀. rtc_count가 이번 프레임에 셌으면(rtc_mkf 0) 글(번호 이름 인원, 일제 사격 방식)·색(고른 대형 초록)을 다시 정하고,
    매 프레임 이름표(평균 위치 위)와 고수 명령 위치 표식([번호])을 화면 좌표에 둔다. 인원이 0이면 둘 다 숨긴다.
    이름표를 먼저 다 놓는다: 앞 번호 이름표와 겹치면 위로 한 줄씩 올리고(표식 구역 위 끝이나 화면 버튼에 닿으면 숨긴다), 이름표(어느 대형이든)와 겹치는 [번호]는 숨긴다.
    :l40~:l48·:l50~:l58 = 대형별 이름표의 화면 x(보이지 않으면 -1)·y."""
    texts = [x for k in range(9) for x in iff(
        f'gt rtc_fn{k} 0',
        f'str_store_class_name 1 {k}', f'assign reg1 {k + 1}', f'assign reg2 rtc_fn{k}',
        'try_begin', f'eq rtc_vm{k} 1', f'str_store_string 2 {Q["mk_lab1"]}', ELSE, f'eq rtc_vm{k} 2', f'str_store_string 2 {Q["mk_lab2"]}',
        ELSE, f'str_store_string 2 {Q["mk_lab"]}', 'end_try',
        'assign :l8 0', *iff(*KD.flag(KD.FL_KS), 'get_player_agent_no :l8', 'ge :l8 0',
             f'agent_get_slot reg3 :l8 {UN.HD + k * UN.HW + UN.H_PICK}', 'assign :l8 reg3', 'gt reg3 0',
             'try_begin', f'eq rtc_vm{k} 1', f'str_store_string 2 {Q["k_part1"]}', ELSE, f'eq rtc_vm{k} 2', f'str_store_string 2 {Q["k_part2"]}',
             ELSE, f'str_store_string 2 {Q["k_part"]}', 'end_try'),
        f'overlay_set_text rtc_ol{k} 2', f'str_store_string 3 {Q["mk_ord"]}', f'overlay_set_text rtc_om{k} 3',
        'assign :l7 ' + str(HINT_INK), *iff('or:gt :l8 0', f'class_is_listening_order :l0 {k}', f'assign :l7 {SEL_INK}'),
        f'overlay_set_color rtc_ol{k} :l7', f'overlay_set_color rtc_om{k} :l7')]
    def near(k, j):     # 앞 번호 j의 이름표와 겹치면 그 위 한 줄로
        return iff(f'ge :l{40 + j} 0', f'store_sub :l10 :l{40 + k} :l{40 + j}', 'val_abs :l10', f'!ge :l10 {MK_NEAR_X}',
                   f'store_sub :l10 :l{50 + k} :l{50 + j}', 'val_abs :l10', f'!ge :l10 {LABEL_DY}', f'store_add :l{50 + k} :l{50 + j} {LABEL_DY}', 'assign :l8 1')

    def spread(k):      # 한 번 올린 자리가 먼저 견준 이름표와 다시 겹칠 수 있어 견주기를 k번 되풀이한다
        hide = [f'overlay_set_display rtc_ol{k} 0', f'assign :l{40 + k} -1']
        return [f'try_for_range :l9 0 {k}', *[x for j in range(k) for x in near(k, j)], 'end_try',
                *iff('eq :l8 1', 'try_begin', f'ge :l{50 + k} {MK_Y1}', *hide, ELSE, f'call_script rtc_zone_hit :l{40 + k} :l{50 + k} {W_LAB}', '!eq reg0 0', *hide,
                     ELSE, 'set_fixed_point_multiplier 1000', f'position_set_x {P_SCR} :l{40 + k}', f'position_set_y {P_SCR} :l{50 + k}',
                     f'overlay_set_position rtc_ol{k} {P_SCR}', 'end_try')]
    draw = [x for k in range(9) for x in (
        f'assign :l{40 + k} -1',
        'try_begin', *OPT.on('names',':l39'), f'gt rtc_fn{k} 0', 'set_fixed_point_multiplier 100', f'init_position {P_PK}', *[f'position_set_{c} {P_PK} rtc_f{c}{k}' for c in 'xyz'],
        f'position_move_z {P_PK} {LABEL_Z} 1', f'call_script rtc_mark_at rtc_ol{k} {W_LAB}',
        *iff('eq reg0 1', f'assign :l{40 + k} reg1', f'assign :l{50 + k} reg2', 'assign :l8 0', *(spread(k) if k else [])),
        ELSE, f'overlay_set_display rtc_ol{k} 0', 'end_try')]
    draw += [x for k in range(9) for x in iff(f'ge :l{40 + k} 0', *MK.reserve(f':l{40 + k}', f':l{50 + k}', W_LAB, f'rtc_ol{k}'))]
    draw += [x for k in range(9) for x in (
        'try_begin', *OPT.on('targets',':l39'), f'gt rtc_fn{k} 0', f'team_get_movement_order :l1 :l0 {k}', f'store_and :l2 rtc_bh {1 << k}',   # 고수, 또는 붙잡은 줄(제자리 정지)
        f'or:eq :l1 {ORD_HOLD}', 'gt :l2 0', 'set_fixed_point_multiplier 100',
        f'team_get_order_position {P_PK} :l0 {k}', f'position_set_z_to_ground_level {P_PK}', f'position_move_z {P_PK} {ORDER_Z} 1',
        f'call_script rtc_mark_at rtc_om{k} {W_ORD}',
        *iff('eq reg0 1', 'assign :l11 1', *[x for j in range(9) for x in iff(f'ge :l{40 + j} 0', f'store_sub :l10 reg1 :l{40 + j}', 'val_abs :l10', f'!ge :l10 {ORD_NEAR[0]}',
             f'store_sub :l10 reg2 :l{50 + j}', 'val_abs :l10', f'!ge :l10 {ORD_NEAR[1]}', f'overlay_set_display rtc_om{k} 0', 'assign :l11 0')],
             'eq :l11 1', *MK.reserve('reg1', 'reg2', W_ORD, f'rtc_om{k}')),
        ELSE, f'overlay_set_display rtc_om{k} 0', 'end_try')]
    return ['store_script_param_1 :l0','get_player_agent_no :l39', *iff('eq rtc_mkf 0', *texts), *draw]


def mark_at():
    """인자 1 = 오버레이, 2 = 너비의 반. 위치 P_PK가 카메라 앞이고 화면 좌표가 표식 구역(조작 영역 밖, 좌하단 대형 이름은 알림 위로 이동) 안이며 화면 요소에 걸리지 않으면
    (rtc_zone_hit: 버튼·작은 지도·부대 카드) 그 자리에 보이고, 아니면 숨긴다.
    돌려주는 값: reg0 = 보였으면 1, reg1·reg2 = 화면 x·y(1000 x 750, 보였을 때만 뜻이 있다)."""
    return ['store_script_param_1 :l0', 'store_script_param_2 :l5', 'assign :l1 0', 'set_fixed_point_multiplier 100',
            f'position_transform_position_to_local {P_LOC} {P_CAM} {P_PK}', f'position_get_y :l2 {P_LOC}',
            'try_begin', f'gt :l2 {FRONT}', 'set_fixed_point_multiplier 1000', f'position_get_screen_projection {P_SCR} {P_PK}',
            f'position_get_x :l3 {P_SCR}', f'position_get_y :l4 {P_SCR}', f'is_between :l3 {MK_X0} {MK_X1}', f'is_between :l4 {MK_Y0} {MK_Y1}',
            *iff(f'eq :l5 {W_LAB}', f'!ge :l3 {MK_NX+W_LAB}', f'!ge :l4 {MK_NY}',
                 f'assign :l4 {MK_NY+4}', f'position_set_y {P_SCR} :l4'),
            f'or:eq :l5 {W_DOT}', f'or:ge :l3 {MK_NX}', f'ge :l4 {MK_NY}', 'call_script rtc_zone_hit :l3 :l4 :l5', 'eq reg0 0', 'assign :l1 1', 'end_try',
            'try_begin', 'eq :l1 1', f'overlay_set_position :l0 {P_SCR}', 'overlay_set_display :l0 1', ELSE, 'overlay_set_display :l0 0', 'end_try',
            'assign reg0 :l1', 'assign reg1 :l3', 'assign reg2 :l4']


def volley_keys():
    """일제 사격 키(전장 지휘가 켜진 전투에서, 자유 카메라 안팎). 대상은 지금 고른 대형(class_is_listening_order). 병종을 골랐으면 그 병종이 속한 부대 전체(사격 명령은 엔진이 대형에만 낸다. 2026-12-14 사용자 결정).
    수동: 고른 대형 중 수동이 아닌 것이 있으면 모두 수동(사격 중지), 아니면 모두 끔(자유 사격).
    발사: 고른 대형을 FIRE_MS 동안 자유 사격(일제 사격이 꺼져 있던 대형은 수동으로 바꾼다). 자동: 수동과 같은 방식으로 켜고 끄며, 켜면 바로 쏜다."""
    sel = lambda k, *b: iff(f'store_and :l5 :l4 {1 << k}', 'gt :l5 0', *b)  # noqa: E731

    def toggle(gk, mode, msg, first):
        notall = ['assign :l2 0', 'assign :l3 0', *[x for k in range(9) for x in sel(k, 'val_add :l3 1', *iff(f'!eq rtc_vm{k} {mode}', 'assign :l2 1'))]]
        on = [x for k in range(9) for x in sel(k, f'assign rtc_vm{k} {mode}', *first(k))]
        off = [x for k in range(9) for x in sel(k, f'assign rtc_vm{k} 0', f'assign rtc_vf{k} 0', *quiet(f'team_give_order :l1 {k} {ORD_FIRE}'))]
        return iff(f'game_key_clicked {GK[gk]}', *notall,
                   'try_begin', 'eq :l3 0', f'display_message {Q["v_none"]}',
                   ELSE, 'eq :l2 1', *on, 'call_script rtc_key_names', f'display_message {Q[msg]}', ELSE, *off, f'display_message {Q["v_off"]}', 'end_try')
    hold = lambda k: [f'assign rtc_vf{k} 0', f'assign rtc_vt{k} 0', *quiet(f'team_give_order :l1 {k} {ORD_HOLD_FIRE}')]  # noqa: E731
    shoot = lambda k: [f'assign rtc_vf{k} 1', f'assign rtc_vt{k} {FIRE_MS}', *quiet(f'team_give_order :l1 {k} {ORD_FIRE}')]  # noqa: E731
    fire = iff(f'game_key_clicked {GK["fire"]}', 'assign :l3 0',
               *[x for k in range(9) for x in sel(k, 'val_add :l3 1', *iff(f'eq rtc_vm{k} 0', f'assign rtc_vm{k} 1'), *shoot(k))],
               'try_begin', 'eq :l3 0', f'display_message {Q["v_none"]}', ELSE, f'display_message {Q["v_fire"]}', 'end_try')
    # 본문을 try로 감싼다: 플레이어 에이전트가 아직 없으면 건너뛸 뿐 스크립트가 실패하지 않아야 부른 쪽(화면 run·전투 트리거)의 뒤 줄이 돈다
    # 배치 중(rtc_dep 2)에는 듣지 않는다: 붙잡힌 채 사격 중지인 병사가 쏘기 시작했다
    return iff('!eq rtc_dep 2', *[f'or:game_key_clicked {GK[g]}' for g in ('volley', 'fire')], f'game_key_clicked {GK["auto"]}', 'get_player_agent_no :l0', 'ge :l0 0', 'agent_get_team :l1 :l0',
               *sel_mask(':l1', ':l4'), *iff('eq :l4 0', *KD.flag(KD.FL_KS), 'call_script rtc_kd_divs', 'assign :l4 reg0', *iff('gt :l4 0', f'display_message {Q["k_fire"]}')),
               'assign :l9 :l0', *UN.get(':l8', OD.S_FIRE), 'val_or :l8 :l4', 'val_sub :l8 :l4', *UN.put(OD.S_FIRE, ':l8'),
               *toggle('volley', 1, 'v_man', hold), *fire, *toggle('auto', 2, 'v_auto', shoot))


def volley_tick():
    """매 프레임(전투 트리거): 지난 프레임부터 ms만큼 남은 시간을 줄이고, 다 되면 수동은 사격 중지로, 자동은 쏘기·멈추기를 바꾼다."""
    return iff('store_application_time :l0', 'store_sub :l1 :l0 rtc_vtl', 'assign rtc_vtl :l0', 'val_clamp :l1 0 201',
               'get_player_agent_no :l2', 'ge :l2 0', 'agent_get_team :l3 :l2',
               *[x for k in range(9) for x in iff(
                   f'gt rtc_vm{k} 0', f'or:eq rtc_vf{k} 1', f'eq rtc_vm{k} 2', f'val_sub rtc_vt{k} :l1', f'!gt rtc_vt{k} 0',
                   'try_begin', f'eq rtc_vf{k} 1', f'assign rtc_vf{k} 0', f'assign rtc_vt{k} {AUTO_HOLD}', *quiet(f'team_give_order :l3 {k} {ORD_HOLD_FIRE}'),
                   ELSE, f'assign rtc_vf{k} 1', f'assign rtc_vt{k} {FIRE_MS}', *quiet(f'team_give_order :l3 {k} {ORD_FIRE}'), 'end_try')])


def quiet(*ops):
    """엔진 알림을 끈 채 명령을 낸다(전장 지휘 자신의 알림은 밖에서). 안에 조건을 넣지 않는다: 실패하면 알림이 꺼진 채 남는다."""
    return ['set_show_messages 0', *ops, 'set_show_messages 1']


def fire_all(order):
    """모든 팀(0~3) 전체에 사격 명령(알림 없이)."""
    return ['set_show_messages 0', *[f'team_give_order {t} {GRC_ALL} {order}' for t in range(4)], 'set_show_messages 1']


def dep_enter():
    """배치 단계 들어가기: 플레이어 자리를 배치 기준으로 두고, Immersive 계획을 골랐으면 그 자리로 한 번 옮긴 뒤(원본 트리거는 시작 트리거가 멈춰 둠),
    모든 팀에 사격 중지를 주고 살아 있는 사람 병사(양쪽, 플레이어 제외)를 지금 자리에 붙잡고(공격하지 않음) 자유 카메라를 켠다. 플레이어가 없으면 배치를 건너뛴다."""
    return [*FO.pending(), 'get_player_agent_no :l0',      # 저장 편성의 처음 배정이 배치보다 앞이다
            'try_begin', 'ge :l0 0', 'agent_is_alive :l0', 'set_fixed_point_multiplier 100',
            f'agent_get_position {P_PK} :l0', f'position_get_x rtc_dx {P_PK}', f'position_get_y rtc_dy {P_PK}',
            f'position_get_rotation_around_z :l5 {P_PK}', 'store_mul rtc_dyw0 :l5 100',      # 배치 기본 앞 방향 = 플레이어가 보던 쪽
            *iff('gt rtc_ipl 0', f'troop_set_slot trp_player {IP_PLAN} rtc_ipl', 'call_script ip_deploy_apply', f'troop_set_slot trp_player {IP_PLAN} 0'),
            *fire_all(ORD_HOLD_FIRE),
            'call_script rtc_dep_hold',
            'assign rtc_dep 2', f'display_message {Q["dep_on"]}',
            *iff('eq rtc_cam 0', f'!is_presentation_active {BATTLE}', f'start_presentation {CAM}'),
            ELSE, 'assign rtc_dep 3', 'end_try']


def keep_slots(a, tk, pos, t):
    """에이전트 a에 붙잡은 대형 번호 + 1(tk)과 줄 자리(위치 pos의 x·y)를 둔다. t = 쓸 지역 변수. 고정 소수 100."""
    return [f'agent_set_slot {a} {SLOT_TK} {tk}', f'position_get_x {t} {pos}', f'agent_set_slot {a} {SLOT_TX} {t}',
            f'position_get_y {t} {pos}', f'agent_set_slot {a} {SLOT_TY} {t}']


def line_keep():
    """KEEP_DT마다(전투 중 붙잡은 대형이 있을 때): 붙잡은 대형(rtc_bh)에 그대로 있는 살아 있고 도주하지 않는 병사에게 슬롯의 줄 자리를
    지정 목적지(공격함)로 다시 준다(PoP 사수 AI 등이 지운 것 되살리기). 다시 생각하게 하지는 않는다."""
    return ['set_fixed_point_multiplier 100',
            *[x for k in range(9) for x in iff(
                f'store_and :l1 rtc_bh {1 << k}', 'gt :l1 0',
                'try_for_agents :l0', f'agent_slot_eq :l0 {SLOT_TK} {k + 1}', 'agent_is_alive :l0', '!agent_is_routed :l0',
                f'agent_slot_eq :l0 {SLOT_ROUT} 0', 'agent_get_division :l2 :l0', f'eq :l2 {k}',
                f'init_position {P_R1}', f'agent_get_slot :l3 :l0 {SLOT_TX}', f'position_set_x {P_R1} :l3',
                f'agent_get_slot :l3 :l0 {SLOT_TY}', f'position_set_y {P_R1} :l3', f'position_set_z_to_ground_level {P_R1}',
                f'agent_set_scripted_destination :l0 {P_R1} 1', 'end_try')]]


def line_join():
    """KEEP_DT마다(line_keep 뒤): 붙잡은 대형(rtc_bh)에 새로 들어온 병사를 그 줄의 마지막 자리 다음부터 세운다(2026-12-12 사용자 결정 U12).
    이미 서 있는 병사의 자리는 바꾸지 않는다. 마지막 자리 번호(:l10)는 지금 서 있는 병사만으로(줄 지키기와 같은 조건), 한 줄 인원(:l11)은 죽은 병사의 기록까지 본다:
    마지막 자리 병사가 빠지면 그 자리부터, 모두 빠지면 앞자리부터 채운다. 자리 번호를 가진 병사가 없으면 건너뛴다. 플레이어·대역·도주 병사는 부르지 않는다.
    자리 식은 dep_place와 같다(줄 가운데 rtc_cx·cy, 앞 방향 rtc_cw, 간격 단계 rtc_sl)."""
    return iff('set_fixed_point_multiplier 100', 'get_player_agent_no :l9', 'ge :l9 0', 'agent_get_team :l0 :l9',
               *[x for k in range(9) for x in iff(
                   f'store_and :l4 rtc_bh {1 << k}', 'gt :l4 0', 'assign :l10 0', 'assign :l11 0',
                   'try_for_agents :l8', f'agent_slot_eq :l8 {SLOT_TK} {k + 1}', f'agent_get_slot :l5 :l8 {SLOT_TP}', 'val_max :l11 :l5',
                   'agent_is_alive :l8', '!agent_is_routed :l8', f'agent_slot_eq :l8 {SLOT_ROUT} 0', 'agent_get_division :l2 :l8', f'eq :l2 {k}',
                   f'agent_get_slot :l5 :l8 {SLOT_TN}', 'val_max :l10 :l5', 'end_try',
                   'gt :l11 0',
                   f'store_mul :l12 rtc_sl{k} {SP_STEP}', f'val_add :l12 {SP_X}', f'store_mul :l13 rtc_sl{k} {SP_STEP}', f'val_add :l13 {SP_Y}',
                   'store_sub :l14 :l11 1', 'val_mul :l14 :l12', 'val_div :l14 2',
                   'try_for_agents :l8', *friend(':l8', ':l0'), f'eq :l3 {k}', '!eq :l8 :l9', '!eq :l8 rtc_dec', f'agent_slot_eq :l8 {KD.SLOT_KG} 0',
                   f'!agent_slot_eq :l8 {SLOT_TK} {k + 1}', f'agent_slot_eq :l8 {SLOT_ROUT} 0',
                   'store_mod :l5 :l10 :l11', 'val_mul :l5 :l12', 'val_sub :l5 :l14', 'store_div :l6 :l10 :l11', 'val_mul :l6 :l13', 'val_mul :l6 -1',
                   f'init_position {P_R1}', f'position_set_x {P_R1} rtc_cx{k}', f'position_set_y {P_R1} rtc_cy{k}', f'position_rotate_z_floating {P_R1} rtc_cw{k}',
                   f'position_move_x {P_R1} :l5', f'position_move_y {P_R1} :l6', f'position_set_z_to_ground_level {P_R1}',
                   'agent_clear_scripted_mode :l8', f'agent_set_scripted_destination :l8 {P_R1} 1', *keep_slots(':l8', k + 1, P_R1, ':l7'),
                   'val_add :l10 1', f'agent_set_slot :l8 {SLOT_TN} :l10', f'agent_set_slot :l8 {SLOT_TP} :l11', 'end_try')])


def dep_place():
    """인자 1 = 팀, 2 = 대형 묶음(비트 k = 대형 k), 3 = 앞 방향(도 x 100), 4 = 0 배치 중·1 전투 중·2 대기열에 쌓기, 위치 3 = 가운데 지면.
    2이면 병사를 건드리지 않고 대형마다 제 줄 가운데를 rtc_q_push로 쌓는다(reg0 = 그 결과 비트를 모은 것).
    묶음의 대형마다 병사(숨긴 몸·플레이어·따로 명령을 받은 병종 제외, 대역 포함)를 따로 줄 세운다(대형 번호 순서로 왼쪽부터, 사이 DIV_GAP).
    배치 중이면 그 자리로 옮겨 붙잡고(공격하지 않음, 말을 탔으면 말을 옮겨 탄 사람이 따라간다), 전투 중이면 옮기지 않고 그 자리를
    지정 목적지(공격함)로 주어 걸어가게 하고 그 대형을 붙잡음(rtc_bh)으로 표시하며 그 대형의 PoP 대형을 끈다(PF_TYPES 설명).
    한 줄 인원은 그 대형의 줄 수(rtc_rw, 0이면 ROW_N명씩), 옆·줄 간격은 SP_X·SP_Y에 간격 단계(rtc_sl) x SP_STEP을 더한다.
    대형마다 줄 가운데와 앞 방향을 rtc_cx·cy·cw에 두고 rtc_pk = 1(줄 수·간격을 바꾸면 그 자리에서 다시 세운다), 그 가운데·방향에 고수 명령을 낸다.
    reg0 = 옮긴 수. 지역 변수: :l50+k 인원, :l60+k 한 줄 인원, :l70+k 옆 간격, :l80+k 줄 간격, :l90+k 너비(friend가 :l2·:l3을 쓴다)."""
    n, pr, sx, sy, w = (lambda k, b=b: f':l{b + k}' for b in (50, 60, 70, 80, 90))
    first = ['store_script_param_1 :l0', 'store_script_param_2 :l40', 'store_script_param :l41 3', 'store_script_param :l47 4',
             'get_player_agent_no :l9', 'set_fixed_point_multiplier 100',
             f'init_position {P_R0}', f'position_copy_origin {P_R0} 3', f'position_rotate_z_floating {P_R0} :l41', 'assign :l42 0', 'assign :l43 0', 'assign :l1 0']
    count = [x for k in range(9) for x in (
        f'assign {n(k)} 0',
        *iff(f'store_and :l44 :l40 {1 << k}', 'gt :l44 0',
             'try_for_agents :l8', *friend(':l8', ':l0'), f'eq :l3 {k}', '!eq :l8 :l9', 'or:eq :l47 3', f'agent_slot_eq :l8 {KD.SLOT_KG} 0', f'val_add {n(k)} 1', 'end_try',
             f'gt {n(k)} 0',
             f'store_mul {sx(k)} rtc_sl{k} {SP_STEP}', f'val_add {sx(k)} {SP_X}', f'store_mul {sy(k)} rtc_sl{k} {SP_STEP}', f'val_add {sy(k)} {SP_Y}',
             'try_begin', f'gt rtc_rw{k} 0', f'store_add {pr(k)} {n(k)} rtc_rw{k}', f'val_sub {pr(k)} 1', f'val_div {pr(k)} rtc_rw{k}',     # 올림 나누기
             ELSE, f'assign {pr(k)} {n(k)}', f'val_min {pr(k)} {ROW_N}', 'end_try',
             f'store_sub {w(k)} {pr(k)} 1', f'val_mul {w(k)} {sx(k)}',
             *iff('gt :l43 0', f'val_add :l42 {DIV_GAP}'), f'val_add :l42 {w(k)}', 'val_add :l43 1',
             *iff('eq :l47 3', *MK.outline_group(n(k), pr(k), w(k), sy(k), ':l42'))))]
    place = [x for k in range(9) for x in iff(
        f'gt {n(k)} 0', 'assign :l46 0',
        'try_begin', 'eq :l47 2', f'store_div :l5 {w(k)} 2', 'val_add :l5 :l45', f'copy_position {P_R1} {P_R0}', f'position_move_x {P_R1} :l5',
        f'position_get_x :l5 {P_R1}', f'position_get_y :l6 {P_R1}', f'call_script rtc_q_push {k} {Q_LINE} :l5 :l6 :l41', 'val_or :l1 reg0',
        ELSE,
        *iff('eq :l47 1', 'try_for_agents :l8', f'agent_slot_eq :l8 {SLOT_TK} {k + 1}', f'agent_set_slot :l8 {SLOT_TK} 0', 'end_try'),   # 지난 줄 자리 지우기
        'try_for_agents :l8', *friend(':l8', ':l0'), f'eq :l3 {k}', '!eq :l8 :l9', f'agent_slot_eq :l8 {KD.SLOT_KG} 0',
        f'store_mod :l5 :l46 {pr(k)}', f'val_mul :l5 {sx(k)}', 'val_add :l5 :l45', f'store_div :l6 :l46 {pr(k)}', f'val_mul :l6 {sy(k)}', 'val_mul :l6 -1',
        f'copy_position {P_R1} {P_R0}', f'position_move_x {P_R1} :l5', f'position_move_y {P_R1} :l6', f'position_set_z_to_ground_level {P_R1}',
        'try_begin', 'eq :l47 0',
        'agent_get_horse :l7 :l8', 'try_begin', 'ge :l7 0', f'agent_set_position :l7 {P_R1}', ELSE, f'agent_set_position :l8 {P_R1}', 'end_try',
        f'agent_set_scripted_destination_no_attack :l8 {P_R1} 1', *dep_save(':l8', P_R1, ':l41'),
        ELSE, 'agent_clear_scripted_mode :l8', f'agent_set_scripted_destination :l8 {P_R1} 1', *keep_slots(':l8', k + 1, P_R1, ':l10'), 'end_try',
        'store_add :l10 :l46 1', f'agent_set_slot :l8 {SLOT_TN} :l10', f'agent_set_slot :l8 {SLOT_TP} {pr(k)}',      # 자리 번호 + 1, 한 줄 인원(증원을 뒤에 붙일 때)
        'val_add :l46 1', 'val_add :l1 1', 'end_try',
        f'store_div :l5 {w(k)} 2', 'val_add :l5 :l45', f'copy_position {P_R1} {P_R0}', f'position_move_x {P_R1} :l5', f'position_set_z_to_ground_level {P_R1}',
        f'position_get_x rtc_cx{k} {P_R1}', f'position_get_y rtc_cy{k} {P_R1}', f'assign rtc_cw{k} :l41', f'assign rtc_pk{k} 1',
        'try_begin', 'eq :l47 1', f'team_give_order :l0 {k} {ORD_STAND}', ELSE, f'team_give_order :l0 {k} {ORD_HOLD}', 'end_try',
        f'team_set_order_position :l0 {k} {P_R1}',
        *iff('eq :l47 1', f'agent_set_slot :l9 {KD.S_BO + k} 0', f'store_and :l44 rtc_bh {1 << k}', 'eq :l44 0', f'val_add rtc_bh {1 << k}'),
        *(iff('eq :l47 1', f'assign {PF_TYPES[k]} 0') if k < len(PF_TYPES) else []),
        'end_try',
        f'val_add :l45 {w(k)}', f'val_add :l45 {DIV_GAP}')]
    return [*first, *count, *iff('!eq :l47 3', 'store_div :l45 :l42 -2', 'assign rtc_ofrm 3', 'set_show_messages 0', *place, 'set_show_messages 1'), 'assign reg0 :l1']


def sel_mask(team, out):
    """out = 지금 고른 대형 묶음(비트 k = 대형 k)."""
    return [f'assign {out} 0', *[x for k in range(9) for x in iff(f'class_is_listening_order {team} {k}', f'val_add {out} {1 << k}')]]


def line_watch():
    """붙잡아 둔 대형(rtc_bh) 지키기(전투 트리거가 매 프레임): 플레이어 팀의 그 대형 이동 명령이 고수가 아니게 되었거나(돌격·따라와·후퇴 등)
    명령 위치가 줄 가운데(rtc_cx·cy)에서 가로+세로 BH_EPS 넘게 옮겨졌으면(다른 자리 클릭·원본 지도·원본 명령) 표시를 지우고
    그 대형 병사의 지정 목적지를 지워 새 명령을 따르게 한다. 2026-12-07 사용자 결정 '다음 명령까지 그대로'.
    2026-12-07 이 자리(스크립트 번호)는 쓰지 않게 된 rtc_move_dir였다(배치·끌기가 대형마다 줄 가운데에 고수를 낸다).
    2026-12-07 게임 확인 뒤: 붙잡은 대형의 이동 명령은 제자리 정지(ORD_STAND, SLOT_TK 설명)라 그것이 아니게 되면 푼다.
    인자 1 = 1이면(제자리 정지 키·정지 덮기: 같은 명령이라 위 검사로 알 수 없다) 고른 대형 중 붙잡은 것을 바로 푼다.
    풀 때 그 줄 자리 슬롯을 가진 병사(대형을 옮겨 간 병사 포함)의 지정 목적지를 지운다.
    2026-12-14: 한 병종만 돌격시키면 나머지를 붙잡은 채 대형에 돌격을 낸다. 그 대형은 기대하는 명령(KD.S_BO)이 돌격이고 명령 위치는 보지 않는다."""
    return ['store_script_param_1 :l20', 'try_begin', 'get_player_agent_no :l0', 'ge :l0 0', 'agent_get_team :l1 :l0', 'set_fixed_point_multiplier 100',
            *[x for k in range(9) for x in iff(
                f'store_and :l4 rtc_bh {1 << k}', 'gt :l4 0', 'assign :l5 0',
                f'team_get_movement_order :l6 :l1 {k}', 'assign :l9 :l6', f'agent_get_slot :l10 :l0 {KD.S_BO + k}', f'assign :l11 {ORD_STAND}', *iff('gt :l10 0', 'store_sub :l11 :l10 1'),
                'try_begin', 'eq :l20 1', f'class_is_listening_order :l1 {k}', 'assign :l5 1',
                ELSE, 'eq :l20 1',
                ELSE, '!eq :l6 :l11', 'assign :l5 1', ELSE, 'gt :l10 0',
                ELSE, f'team_get_order_position {P_PK} :l1 {k}', f'position_get_x :l6 {P_PK}', f'position_get_y :l7 {P_PK}',
                f'val_sub :l6 rtc_cx{k}', f'val_sub :l7 rtc_cy{k}', 'val_abs :l6', 'val_abs :l7', 'val_add :l6 :l7', f'gt :l6 {BH_EPS}', 'assign :l5 1', 'end_try',
                'eq :l5 1', f'val_sub rtc_bh {1 << k}', f'agent_set_slot :l0 {KD.S_BO + k} 0',
                *([f'str_store_class_name 1 {k}', 'assign reg1 :l9', 'assign reg2 :l6', f'display_message {Q["mk_lab"]}'] if PROBE else []),
                'try_for_agents :l8', f'agent_slot_eq :l8 {SLOT_TK} {k + 1}', f'agent_set_slot :l8 {SLOT_TK} 0', 'agent_is_alive :l8',
                'agent_clear_scripted_mode :l8', 'agent_force_rethink :l8', 'end_try')], 'end_try']


def at_lg(p):
    """위치 p = 왼쪽 버튼을 누른 지면(rtc_lgx·lgy·lgz, 회전 없음). 고정 소수 100."""
    return ['set_fixed_point_multiplier 100', f'init_position {p}', f'position_set_x {p} rtc_lgx', f'position_set_y {p} rtc_lgy', f'position_set_z {p} rtc_lgz']


def click():
    """왼쪽 클릭·끌기를 뗐을 때: 인자 1 = 팀, 2 = 끌었음(1, 방향 rtc_lyw)·그냥 클릭(0). 목표 = 누른 지면.
    배치 중: 시작 자리에서 배치 거리 안이면 고른 대형을 그 자리에 줄 세워 옮긴다(앞 = 끈 방향, 그냥 클릭이면 카메라 방향, 대형마다 줄 가운데에 고수).
    전투 중: 끌었으면 배치처럼 줄 자리를 주어 걸어가게 하고 다음 이동 명령까지 붙잡는다(dep_place 1), 그냥 클릭이면 원본 지도 클릭과 같다
    (붙잡은 대형이면 명령 위치가 옮겨져 rtc_line_watch가 풀어 준다). 고른 대형이 없으면 알림만 낸다.
    2026-12-14: 부대에 명령하면 그 부대의 병종이 따로 받은 명령은 풀린다(rtc_kd_free).
    2026-12-13: 전투 중 Shift를 누르고 있으면 대기열에 쌓기만 한다(rtc_q_add). 아니면 바로 내고 그 대형의 대기열을 이 명령 하나로 바꾼다."""
    return ['store_script_param_1 :l0', 'store_script_param_2 :l1', 'assign :l2 rtc_yaw', *iff('eq :l1 1', 'assign :l2 rtc_lyw'), *sel_mask(':l0', ':l4'),
            'try_begin', 'eq :l4 0', 'try_begin', *KD.flag(KD.FL_KS), 'call_script rtc_kd_click :l0 :l1', ELSE, f'display_message {Q["v_none"]}', 'end_try',        # 병종을 골랐으면 그 병종만, 고른 것이 없으면 알림
            ELSE, 'eq rtc_dep 2', *at_lg(3), f'init_position {P_R0}', f'position_set_x {P_R0} rtc_dx', f'position_set_y {P_R0} rtc_dy', f'position_set_z {P_R0} rtc_lgz',
            f'get_distance_between_positions :l6 {P_R0} 3',
            'try_begin', '!gt :l6 rtc_dr', 'call_script rtc_kd_free :l4', 'call_script rtc_dep_place :l0 :l4 :l2 0', *iff('gt reg0 0', f'display_message {Q["dep_moved"]}'),      # 옮긴 수가 0이면 알리지 않는다
            ELSE, 'store_div reg1 :l6 100', 'store_div reg2 rtc_dr 100', f'display_message {Q["dep_far"]}', 'end_try',
            ELSE, 'call_script rtc_kd_free :l4', *SHIFT, *at_lg(3), f'store_add :l5 :l1 {Q_MOVE}', 'call_script rtc_q_add :l0 :l4 :l5 :l2',      # 1 이동, 2 줄 세우기
            ELSE, 'eq :l1 1', *at_lg(3), 'call_script rtc_dep_place :l0 :l4 :l2 1', *iff('gt reg0 0', f'display_message {Q["moved_dir"]}'),
            'call_script rtc_q_clear :l4',
            *[x for k in range(9) for x in iff(f'store_and :l5 :l4 {1 << k}', 'gt :l5 0', f'store_and :l5 rtc_bh {1 << k}', 'gt :l5 0',
                                                f'call_script rtc_q_set {k} {Q_LINE} rtc_cx{k} rtc_cy{k} rtc_cw{k}')],
            ELSE, *at_lg(3), 'assign rtc_ofrm 3', *quiet('call_script rtc_move :l0 :l4'), f'display_message {Q["moved"]}',
            *[x for k in range(9) for x in iff(f'store_and :l5 :l4 {1 << k}', 'gt :l5 0', f'call_script rtc_q_set {k} {Q_MOVE} rtc_lgx rtc_lgy 0')], 'end_try']


SHIFT = ['get_player_agent_no :l119', *OPT.on('queue',':l119'), f'or:key_is_down {K_LSHIFT}', f'key_is_down {K_RSHIFT}']      # 쌓기: 왼쪽·오른쪽 Shift(빠르게 키를 바꿔도 그대로)


def per_div(k, bit, *body):
    """대형 0~8을 도는 되풀이: k = 대형 번호, bit = 그 비트. 안에서 조건이 실패하면 다음 대형으로."""
    return [f'assign {bit} 0', f'try_for_range {k} 0 9', 'try_begin', f'eq {bit} 0', f'assign {bit} 1', ELSE, f'val_mul {bit} 2', 'end_try', *body, 'end_try']


def q_base(out, k):
    """out = 대형 k의 첫 슬롯(개수). k가 9 이상이면 병종 묶음 k - 9의 대기열(KD.KQB)."""
    return [f'store_mul {out} {k} {QW}', f'val_add {out} {QB}', *iff(f'ge {k} 9', f'val_add {out} {KD.KQB - 9 * QW - QB}')]


def q_slot(out, base, n, i=None, t=':l59'):
    """out = 플레이어 에이전트(:l0)의 슬롯 값. i가 있으면 항목 i의 n번째 값, 없으면 머리의 n번째 값."""
    at = [f'store_add {t} {base} {n}'] if i is None else [f'store_mul {t} {i} {QF}', f'val_add {t} {base}', f'val_add {t} {QHEAD + n}']
    return [*at, f'agent_get_slot {out} :l0 {t}']


def q_put(base, n, v, i=None, t=':l59'):
    at = [f'store_add {t} {base} {n}'] if i is None else [f'store_mul {t} {i} {QF}', f'val_add {t} {base}', f'val_add {t} {QHEAD + n}']
    return [*at, f'agent_set_slot :l0 {t} {v}']


def q_clear():
    """인자 1 = 대형 묶음(비트): 그 대형들의 대기열을 비운다."""
    return ['store_script_param_1 :l30', 'get_player_agent_no :l0',
            *iff('ge :l0 0', *per_div(':l31', ':l32', 'store_and :l33 :l30 :l32', 'gt :l33 0', *q_base(':l34', ':l31'), 'agent_set_slot :l0 :l34 0'))]


def q_push():
    """인자 1 = 대형, 2 = 종류, 3·4 = x·y(cm), 5 = 앞 방향: 그 대형의 대기열 끝에 더한다. reg0 = Q_OK 더함, Q_FULL 가득 참, Q_LAST 끝이 돌격이라 더하지 않음.
    비어 있으면 0번 항목이 되어 다음 rtc_q_tick이 바로 낸다(상태 0). 돌격에는 자리가 없어 앞 항목의 자리를 적는다(깃발 자리)."""
    return ['store_script_param_1 :l30', 'store_script_param_2 :l31', 'store_script_param :l32 3', 'store_script_param :l33 4', 'store_script_param :l34 5',
            'get_player_agent_no :l0', f'assign :l35 {Q_FULL}',
            *iff('ge :l0 0', *q_base(':l36', ':l30'), 'agent_get_slot :l37 :l0 :l36', 'assign :l38 0',
                 *iff('gt :l37 0', 'store_sub :l39 :l37 1', *q_slot(':l38', ':l36', 0, ':l39'),
                      *iff(f'eq :l31 {Q_CHARGE}', *q_slot(':l32', ':l36', 1, ':l39'), *q_slot(':l33', ':l36', 2, ':l39'))),
                 'try_begin', f'eq :l38 {Q_CHARGE}', f'assign :l35 {Q_LAST}',
                 ELSE, f'!ge :l37 {QMAX}', *iff('eq :l37 0', *q_put(':l36', 1, 0)),
                 *[x for n, v in enumerate((':l31', ':l32', ':l33', ':l34')) for x in q_put(':l36', n, v, ':l37')],
                 'val_add :l37 1', 'agent_set_slot :l0 :l36 :l37', f'assign :l35 {Q_OK}', 'end_try'),
            'assign reg0 :l35']


def q_set():
    """인자는 rtc_q_push와 같다. 방금 바로 낸 명령을 그 대형의 하나뿐인 항목으로 적는다(상태 1 = 이미 냄)."""
    return ['store_script_param_1 :l30', 'store_script_param_2 :l31', 'store_script_param :l32 3', 'store_script_param :l33 4', 'store_script_param :l34 5',
            'get_player_agent_no :l0', *iff('ge :l0 0', *q_base(':l36', ':l30'), 'agent_set_slot :l0 :l36 0', 'call_script rtc_q_push :l30 :l31 :l32 :l33 :l34',
                                            *q_put(':l36', 1, 1))]


def q_add():
    """Shift 명령: 인자 1 = 팀, 2 = 대형 묶음, 3 = 종류, 4 = 앞 방향, 위치 3 = 목표 지면(돌격이면 보지 않는다). 대형마다 끝에 더하고, 비어 있던 대형은 바로 시작한다."""
    return ['store_script_param_1 :l40', 'store_script_param_2 :l41', 'store_script_param :l42 3', 'store_script_param :l43 4', 'assign :l44 0',
            'try_begin', f'eq :l42 {Q_LINE}', 'call_script rtc_dep_place :l40 :l41 :l43 2', 'assign :l44 reg0',
            ELSE, 'set_fixed_point_multiplier 100', 'position_get_x :l45 3', 'position_get_y :l46 3',
            *per_div(':l47', ':l48', 'store_and :l49 :l41 :l48', 'gt :l49 0', 'call_script rtc_q_push :l47 :l42 :l45 :l46 0', 'val_or :l44 reg0'), 'end_try',
            'call_script rtc_q_tick',
            *[x for b, q in ((Q_OK, 'q_add'), (Q_FULL, 'q_full'), (Q_LAST, 'q_last')) for x in iff(f'store_and :l49 :l44 {b}', 'gt :l49 0', f'display_message {Q[q]}')]]


def q_run():
    """인자 1 = 대형, 2 = 그 비트: 0번 항목을 낸다(지금 고른 대형과 상관없이 이 대형에만). 돌격이면 내고 대기열을 비운다.
    돌격은 원본 명령 패널 스크립트를 쓰지 않는다: 그 안의 PoP 대형 풀기가 고른 대형(class_is_listening_order)을 본다. 같은 일(formation_end, 종류 0)을 이 대형에만 한다."""
    return ['store_script_param_1 :l30', 'store_script_param_2 :l31', 'get_player_agent_no :l0',
            'try_begin', 'ge :l0 0', 'agent_get_team :l32 :l0', *q_base(':l36', ':l30'), *q_put(':l36', 1, 1),
            *UN.base(':l41', ':l30', KD.S_KO, 4), 'agent_set_slot :l0 :l41 0',      # 대기열이 낸 명령은 따로 명령받은 병종을 풀지 않는다(rtc_kd_tick이 명령을 다시 적는다)
            *[x for n in range(4) for x in q_slot(f':l{37 + n}', ':l36', n, 0)],
            'set_fixed_point_multiplier 100', 'init_position 3', 'position_set_x 3 :l38', 'position_set_y 3 :l39', 'position_set_z_to_ground_level 3', 'assign rtc_ofrm 3',
            'try_begin', f'eq :l37 {Q_MOVE}', *quiet('call_script rtc_move :l32 :l31'),
            ELSE, f'eq :l37 {Q_LINE}', 'call_script rtc_dep_place :l32 :l31 :l40 1',
            ELSE, 'agent_set_slot :l0 :l36 0', *quiet(f'team_give_order :l32 :l30 {ORD_CHARGE}'),
            *[x for k, v in enumerate(PF_TYPES) for x in iff(f'eq :l30 {k}', f'!eq {v} 0', f'call_script formation_end :l32 {k}', f'assign {v} 0')],
            'end_try', 'end_try']


def q_tick():
    """Q_DT마다(배치 중 아님), 그리고 쌓은 직후: 대형마다 0번 항목을 본다. 아직 내지 않았으면 낸다. 냈으면
    - 그 명령이 아직 살아 있는지: 이동은 이동 명령이 고수이고 명령 위치가 그대로(첫 번째로 볼 때 적어 둔다: PoP 대형은 클릭한 곳에서 옆으로 옮겨 둔다),
      줄 세우기는 붙잡은 묶음(rtc_bh)에 남아 있음(rtc_line_watch가 새 명령이면 지운다). 아니면(원본 명령·정지·지도 클릭) 사용자의 새 명령이므로 대기열을 비운다.
    - 도착했는지: 병사의 평균 위치와 목표의 거리. 도착하면 다음 항목을 내고(교전 중이어도), 마지막이었으면 비운다. 병사가 없으면 비운다."""
    near = ['store_sub :l50 :l44 :l46', 'store_sub :l51 :l45 :l47', 'set_fixed_point_multiplier 100', f'init_position {P_R0}', f'init_position {P_R1}',
            f'position_set_x {P_R1} :l50', f'position_set_y {P_R1} :l51', f'get_distance_between_positions :l50 {P_R0} {P_R1}']
    shift = ['val_sub :l37 1', 'agent_set_slot :l0 :l36 :l37',
             f'store_mul :l52 :l37 {QF}', f'store_add :l53 :l36 {QHEAD}', 'val_add :l52 :l53', 'try_for_range :l54 :l53 :l52',
             f'store_add :l55 :l54 {QF}', 'agent_get_slot :l56 :l0 :l55', 'agent_set_slot :l0 :l54 :l56', 'end_try',
             'call_script rtc_q_run :l30 :l31']
    return iff(
        'get_player_agent_no :l0', 'ge :l0 0', 'agent_get_team :l1 :l0', 'set_fixed_point_multiplier 100',
        *per_div(':l30', ':l31', *q_base(':l36', ':l30'), 'agent_get_slot :l37 :l0 :l36', 'gt :l37 0', *q_slot(':l38', ':l36', 1),
                 'try_begin', 'eq :l38 0', 'call_script rtc_q_run :l30 :l31',
                 ELSE, *[x for n, o in enumerate((':l39', ':l40', ':l41')) for x in q_slot(o, ':l36', n, 0)], 'assign :l42 1',
                 # 명령이 살아 있는지
                 'try_begin', f'eq :l39 {Q_LINE}', 'store_and :l43 rtc_bh :l31', 'val_min :l43 1', 'assign :l42 :l43',
                 ELSE, 'team_get_movement_order :l43 :l1 :l30', f'!eq :l43 {ORD_HOLD}', 'assign :l42 0',
                 ELSE, f'team_get_order_position {P_PK} :l1 :l30', f'position_get_x :l44 {P_PK}', f'position_get_y :l45 {P_PK}',
                 'try_begin', 'eq :l38 1', *q_put(':l36', 2, ':l44'), *q_put(':l36', 3, ':l45'), *q_put(':l36', 1, 2),
                 ELSE, *q_slot(':l46', ':l36', 2), *q_slot(':l47', ':l36', 3), 'val_sub :l44 :l46', 'val_sub :l45 :l47', 'val_abs :l44', 'val_abs :l45', 'val_add :l44 :l45',
                 f'gt :l44 {Q_EPS}', 'assign :l42 0', 'end_try', 'end_try',
                 # 평균 위치(:l44·:l45)와 목표(:l46·:l47), 인원 :l43. 플레이어는 세지 않는다
                 'assign :l43 0', 'assign :l44 0', 'assign :l45 0', 'assign :l46 0', 'assign :l47 0', 'store_add :l48 :l30 1',
                 'try_for_agents :l8', *friend(':l8', ':l1'), 'eq :l3 :l30', '!eq :l8 :l0',
                 f'agent_get_position {P_PK} :l8', f'position_get_x :l4 {P_PK}', f'position_get_y :l5 {P_PK}',
                 'try_begin', f'eq :l39 {Q_LINE}', f'agent_slot_eq :l8 {SLOT_TK} :l48', 'val_add :l43 1', 'val_add :l44 :l4', 'val_add :l45 :l5',
                 f'agent_get_slot :l4 :l8 {SLOT_TX}', f'agent_get_slot :l5 :l8 {SLOT_TY}', 'val_add :l46 :l4', 'val_add :l47 :l5',
                 ELSE, f'!eq :l39 {Q_LINE}', f'agent_slot_eq :l8 {KD.SLOT_KG} 0', 'val_add :l43 1', 'val_add :l44 :l4', 'val_add :l45 :l5', 'val_add :l46 :l40', 'val_add :l47 :l41', 'end_try', 'end_try',
                 'try_begin', 'or:eq :l42 0', 'eq :l43 0', 'agent_set_slot :l0 :l36 0',
                 ELSE, *[f'val_div :l{v} :l43' for v in (44, 45, 46, 47)], *near,
                 'try_begin', f'eq :l39 {Q_LINE}', f'assign :l51 {Q_LINE_NEAR}',
                 ELSE, 'assign :l51 :l43', f'val_min :l51 {Q_NEAR_MAX}', f'val_mul :l51 {Q_NEAR_N}', f'val_add :l51 {Q_NEAR}', 'end_try',
                 '!gt :l50 :l51',
                 'try_begin', 'eq :l37 1', 'agent_set_slot :l0 :l36 0', ELSE, *shift, 'end_try', 'end_try',
                 'end_try'))


def q_draw():
    """인자 1 = 팀. 매 프레임(화면 표식을 켰을 때): 고른 대형 중 기다리는 명령이 있는 것마다 지금 평균 위치 → 지금 목표 → 기다리는 자리들을 점으로 잇고,
    기다리는 자리마다 깃발 글('[대형] n번째')을 둔다. 지금 목표는 원래의 명령 위치 표식 [대형]이 가리킨다. 돌격은 앞 자리 아래에 적는다.
    여러 대형의 깃발이 같은 자리에 오므로 대형마다 한 줄(LABEL_DY)씩 위로(돌격은 아래로) 올려 놓는다. 글은 표식과 같이 rtc_count가 센 프레임에 다시 쓴다."""
    first = ARROW_N + 1                   # 깃발 글 Q_SETS개, 이어서 점 Q_SETS x Q_DOTS개
    dot = lambda j, t: [f'store_mul {t} :l40 {Q_DOTS}', f'val_add {t} {first + Q_SETS + j}', f'val_add {t} rtc_aw0']  # noqa: E731
    hide_dots = [x for j in range(Q_DOTS) for x in (*dot(j, ':l58'), 'overlay_set_display :l58 0')]
    at = lambda x, y: ['set_fixed_point_multiplier 100', f'init_position {P_PK}', f'position_set_x {P_PK} {x}', f'position_set_y {P_PK} {y}',  # noqa: E731
                       f'position_set_z_to_ground_level {P_PK}', f'position_move_z {P_PK} {ORDER_Z} 1']
    dots = [x for j in range(Q_DOTS) for x in (
        'store_sub :l56 :l48 :l44', f'val_mul :l56 {j + 1}', f'val_div :l56 {Q_DOTS + 1}', 'val_add :l56 :l44',
        'store_sub :l57 :l49 :l45', f'val_mul :l57 {j + 1}', f'val_div :l57 {Q_DOTS + 1}', 'val_add :l57 :l45',
        *at(':l56', ':l57'), *dot(j, ':l58'), f'call_script rtc_mark_at :l58 {W_DOT}')]
    return ['store_script_param_1 :l1', 'get_player_agent_no :l0', 'try_begin', 'ge :l0 0', 'assign :l40 0', 'assign :l41 0',
            'try_for_range :l30 0 9', 'class_is_listening_order :l1 :l30', *q_base(':l36', ':l30'), 'agent_get_slot :l37 :l0 :l36', 'ge :l37 2',
            'assign :l43 0',
            'try_begin', *[x for k in range(9) for x in ([ELSE] if k else []) + [f'eq :l30 {k}', f'assign :l43 rtc_fn{k}', f'assign :l44 rtc_fx{k}', f'assign :l45 rtc_fy{k}']], 'end_try',
            'gt :l43 0',
            'try_for_range :l46 0 :l37', f'!ge :l40 {Q_SETS}',
            *[x for n, o in enumerate((':l47', ':l48', ':l49')) for x in q_slot(o, ':l36', n, ':l46')],
            'try_begin', f'eq :l47 {Q_CHARGE}', *hide_dots, ELSE, *dots, 'end_try',
            f'store_add :l50 rtc_aw0 {first}', 'val_add :l50 :l40',
            'try_begin', 'eq :l46 0', 'overlay_set_display :l50 0',
            ELSE,
            *iff('eq rtc_mkf 0', 'store_add reg1 :l30 1', 'assign reg2 :l46',
                 'try_begin', f'eq :l47 {Q_CHARGE}', f'str_store_string 1 {Q["q_flagc"]}', ELSE, f'str_store_string 1 {Q["q_flag"]}', 'end_try', 'overlay_set_text :l50 1'),
            *at(':l48', ':l49'), f'call_script rtc_mark_at :l50 {W_FLAG}', 'eq reg0 1',
            'assign :l51 :l41', *iff(f'eq :l47 {Q_CHARGE}', 'val_add :l51 1', 'val_mul :l51 -1'),
            *iff('eq :l51 0', *MK.reserve('reg1', 'reg2', W_FLAG, ':l50')), '!eq :l51 0',
            f'val_mul :l51 {LABEL_DY}', 'val_add :l51 reg2',
            'try_begin', f'is_between :l51 {MK_Y0} {MK_Y1}', f'call_script rtc_zone_hit reg1 :l51 {W_FLAG}', 'eq reg0 0', 'set_fixed_point_multiplier 1000', f'position_set_x {P_SCR} reg1', f'position_set_y {P_SCR} :l51', f'overlay_set_position :l50 {P_SCR}',
            *MK.reserve('reg1', ':l51', W_FLAG, ':l50'), ELSE, 'overlay_set_display :l50 0', 'end_try',
            'end_try',
            'assign :l44 :l48', 'assign :l45 :l49', 'val_add :l40 1', 'end_try', 'val_add :l41 1', 'end_try',
            # 지난번보다 적게 그렸으면 남은 묶음을 숨긴다
            'assign :l42 :l40', f'agent_get_slot :l52 :l0 {QDRAW}', f'agent_set_slot :l0 {QDRAW} :l42',
            'try_for_range :l40 :l42 :l52', f'store_add :l50 rtc_aw0 {first}', 'val_add :l50 :l40', 'overlay_set_display :l50 0', *hide_dots, 'end_try', 'end_try']


def queue_scripts():
    return {'rtc_q_clear': q_clear(), 'rtc_q_push': q_push(), 'rtc_q_set': q_set(), 'rtc_q_add': q_add(), 'rtc_q_run': q_run(), 'rtc_q_tick': q_tick(), 'rtc_q_draw': q_draw()}


def arrow_hide(t):
    """끌기 화살표(점 ARROW_N개와 머리)를 모두 숨긴다. t = 쓸 지역 변수."""
    return [x for i in range(ARROW_N + 1) for x in (f'store_add {t} rtc_aw0 {i}', f'overlay_set_display {t} 0')]


def drag_draw():
    """왼쪽 끌기 중 매 프레임: 마우스 아래 지면까지 DRAG_MIN 넘게 끌었으면 방향(rtc_lyw, 도 x 100)을 정하고(rtc_lok = 1),
    누른 곳부터 그 지면까지 점 ARROW_N개와 끝의 화살표 머리(화면에서 끈 쪽으로 돌림)를 그린다. 아니면 모두 숨긴다."""
    dots = [x for i in range(ARROW_N) for x in (
        f'store_mul :l11 :l3 {i}', f'val_div :l11 {ARROW_N}', 'val_add :l11 rtc_lgx', f'store_mul :l12 :l4 {i}', f'val_div :l12 {ARROW_N}', 'val_add :l12 rtc_lgy',
        'set_fixed_point_multiplier 100', f'init_position {P_PK}', f'position_set_x {P_PK} :l11', f'position_set_y {P_PK} :l12', f'position_set_z_to_ground_level {P_PK}',
        f'position_move_z {P_PK} {ORDER_Z} 1', f'store_add :l18 rtc_aw0 {i}', f'call_script rtc_mark_at :l18 {W_DOT}')]
    return ['call_script rtc_ground', 'assign :l19 rtc_lok', 'assign rtc_lok 0',
            'try_begin', 'eq reg0 1', 'set_fixed_point_multiplier 100', f'position_get_x :l0 {P_HIT}', f'position_get_y :l1 {P_HIT}', f'position_get_z :l2 {P_HIT}',
            'store_sub :l3 :l0 rtc_lgx', 'store_sub :l4 :l1 rtc_lgy',
            *at_lg(P_R0), f'position_set_z {P_R0} :l2', f'get_distance_between_positions :l5 {P_R0} {P_HIT}', f'gt :l5 {DRAG_MIN}',
            'get_player_agent_no :l9', 'ge :l9 0', 'agent_get_team :l20 :l9', *sel_mask(':l20', ':l21'),
            f'agent_set_slot :l9 {MK.OUT_N} 0',
            'assign rtc_lok 1', 'store_mul :l6 :l3 -1', 'store_atan2 rtc_lyw :l6 :l4', *at_lg(3),
            'try_begin', 'gt :l21 0', 'call_script rtc_dep_place :l20 :l21 rtc_lyw 3',
            ELSE, *KD.flag(KD.FL_KS), *KD.picked(':l21'), 'call_script rtc_kd_place :l20 :l21 rtc_lyw 3', 'end_try',
            *iff('eq :l21 0', 'assign rtc_lok -1'), 'end_try',
            *iff('eq rtc_lok 0', '!eq :l19 0', 'assign rtc_lok -1'),
            'try_begin', 'eq rtc_lok 1', *dots,
            'set_fixed_point_multiplier 100', f'init_position {P_PK}', f'position_set_x {P_PK} :l0', f'position_set_y {P_PK} :l1', f'position_set_z {P_PK} :l2',
            f'position_move_z {P_PK} {ORDER_Z} 1', f'store_add :l18 rtc_aw0 {ARROW_N}', f'call_script rtc_mark_at :l18 {W_DOT}',
            *iff('eq reg0 0', 'assign rtc_lok -1', *arrow_hide(':l18')),
            # 화살표 머리 방향: 누른 곳과 끝을 화면에 비춘 두 점의 방향(메시는 위쪽이 앞)
            'set_fixed_point_multiplier 1000', f'position_get_screen_projection {P_SCR} {P_PK}', f'position_get_x :l13 {P_SCR}', f'position_get_y :l14 {P_SCR}',
            *at_lg(P_PK), f'position_move_z {P_PK} {ORDER_Z} 1', 'set_fixed_point_multiplier 1000', f'position_get_screen_projection {P_SCR} {P_PK}',
            f'position_get_x :l15 {P_SCR}', f'position_get_y :l16 {P_SCR}', 'val_sub :l13 :l15', 'val_sub :l14 :l16', 'val_mul :l13 -1',
            'set_fixed_point_multiplier 100', 'store_atan2 :l17 :l13 :l14', 'val_div :l17 100',
            f'init_position {P_GROUND}', f'position_rotate_z {P_GROUND} :l17', f'overlay_set_mesh_rotation :l18 {P_GROUND}',
            ELSE, *arrow_hide(':l18'), 'end_try']


def form_state():
    """인자 1 = 팀, 2 = 원본 명령 번호. 고른 대형마다 줄 수(1~5열 횡대)·간격 단계(밀집 -1, 산개 +1, SL_LO~SL_HI)를 바꾸고,
    배치 중이면 그 대형을, 전투 중이면 붙잡아 둔(rtc_bh) 대형을 그 자리에서 다시 세운다."""
    return ['store_script_param_1 :l0', 'store_script_param_2 :l1', *sel_mask(':l0', ':l2'), *iff('gt :l2 0', 'call_script rtc_kd_free :l2'),
            *[x for k in range(9) for x in iff(
                f'class_is_listening_order :l0 {k}',
                'try_begin', f'is_between :l1 {ORD_ROW1} {ORD_ROW1 + 5}', f'store_sub rtc_rw{k} :l1 {ORD_ROW1 - 1}',
                ELSE, f'eq :l1 {ORD_CLOSER}', f'val_sub rtc_sl{k} 1', f'val_max rtc_sl{k} {SL_LO}',
                ELSE, f'eq :l1 {ORD_SPREAD}', f'val_add rtc_sl{k} 1', f'val_min rtc_sl{k} {SL_HI}', 'end_try')],
            'try_begin', 'eq rtc_dep 2', 'call_script rtc_dep_redo :l0 0', ELSE, 'gt rtc_bh 0', 'call_script rtc_dep_redo :l0 1', 'end_try']


def dep_redo():
    """줄 수·간격이 바뀌었을 때: 인자 1 = 팀, 2 = 0 배치 중(고른 대형), 1 전투 중(고른 대형 중 붙잡아 둔 것만).
    대형마다 배치한 가운데·방향(배치한 적이 없으면 지금 평균 자리·배치 기본 방향)에서 그 대형만 다시 줄 세운다(고수 명령도 dep_place가 낸다)."""
    return ['store_script_param_1 :l0', 'store_script_param_2 :l20', 'get_player_agent_no :l9',
            *[x for k in range(9) for x in iff(
                f'class_is_listening_order :l0 {k}',
                f'store_and :l21 rtc_bh {1 << k}', *iff('eq :l20 0', 'assign :l21 1'), 'gt :l21 0',      # 전투 중이면 붙잡아 둔 대형만
                'set_fixed_point_multiplier 100', 'assign :l10 0',
                'try_begin', f'eq rtc_pk{k} 1', f'assign :l5 rtc_cx{k}', f'assign :l6 rtc_cy{k}', f'assign :l7 rtc_cw{k}', 'assign :l10 1',
                ELSE, 'assign :l5 0', 'assign :l6 0', 'assign :l7 rtc_dyw0',
                'try_for_agents :l8', *friend(':l8', ':l0'), f'eq :l3 {k}', '!eq :l8 :l9', f'agent_get_position {P_PK} :l8',
                f'position_get_x :l11 {P_PK}', f'position_get_y :l12 {P_PK}', 'val_add :l5 :l11', 'val_add :l6 :l12', 'val_add :l10 1', 'end_try',
                'gt :l10 0', 'val_div :l5 :l10', 'val_div :l6 :l10', 'end_try',
                'gt :l10 0',                                     # 배치한 적도 병사도 없으면 건너뛴다
                'set_fixed_point_multiplier 100', 'init_position 3', 'position_set_x 3 :l5', 'position_set_y 3 :l6', 'position_set_z_to_ground_level 3',
                f'call_script rtc_dep_place :l0 {1 << k} :l7 :l20')]]


def form_btn():
    """대형 버튼: 인자 1 = 원본 명령 번호. 고른 대형에 원본 명령을 내리고(원본 명령 패널 스크립트) 줄 수·간격을 바꾼다.
    순서 트리거(ORDER_TRIGGER)가 같은 명령을 다시 받지 않게 rtc_ofrm 프레임 동안 막는다."""
    return ['store_script_param_1 :l2', 'get_player_agent_no :l0',
            'try_begin', 'ge :l0 0', 'agent_get_team :l1 :l0', *sel_mask(':l1', ':l3'),
            'try_begin', 'eq :l3 0', 'try_begin', *KD.flag(KD.FL_KS), 'call_script rtc_kd_form :l1 :l2', ELSE, f'display_message {Q["v_none"]}', 'end_try',
            ELSE, 'call_script rtc_sel_sync :l1', 'assign rtc_ofrm 3',
            'call_script team_give_order_from_order_panel :l0 :l2', 'call_script rtc_form_state :l1 :l2',
            'try_begin', f'is_between :l2 {ORD_ROW1} {ORD_ROW1 + 5}', f'store_sub reg1 :l2 {ORD_ROW1 - 1}', f'display_message {Q["f_rows"]}',
            ELSE, f'eq :l2 {ORD_CLOSER}', f'display_message {Q["f_closer"]}', ELSE, f'display_message {Q["f_spread"]}', 'end_try',
            'end_try', 'end_try']


def minimap(mini_ops):
    """인자 1 = 0 만들기(자유 카메라 화면을 열 때), 1 다시 그리기(매 프레임). 화면은 한 번에 하나만 떠 있어 PoP 작은 지도(prsnt_mini_map)가
    닫히므로, 그 화면의 불러오기에서 지도 부분(병사 점 번호 슬롯 비우기, 크기 계산, 판·명령 깃발 만들기)을 떼어 와 자유 카메라 화면 안에서 그린다.
    원본 병사 점은 그대로 다시 그린다. 명령 깃발만 RTC 9개 부대용으로 교체한다."""
    return ['store_script_param_1 :l30',
            'try_begin', 'eq :l30 0', 'assign rtc_mini 0', f'!eq {MINI_ON} 0', 'assign rtc_mini 1', *mini_ops,
            ELSE, 'eq rtc_mini 1', f'call_script {MINI_SCRIPTS[0]}', 'get_player_agent_no :l31', *OPT.on('flags',':l31'), *MK.flags(sys.modules[__name__]), 'end_try']


def ui_zone():
    """마우스(:인자 1 x, 2 y, 1000 x 750)가 화면 버튼 구역이면 reg0 = 1(배치 중 전투 시작 버튼 면), 2(대형 버튼 사이 틈), 3(작은 지도), 4(부대 카드 사이 틈), 10 + k(카드 k), 20 + i(대형 버튼 i), 30 + i(나누기·합치기·편성대로), 40~(나누기 창, rtc_split.py), 60 + k(카드 k의 <<), 70~(병종 목록, rtc_kinds.py), 아니면 0."""
    x0, y0, x1, y1 = GO_RECT
    bx0, by0, bx1, by1 = BTN_RECT
    return ['store_script_param_1 :l0', 'store_script_param_2 :l1', 'assign reg0 0',
            'try_begin', 'eq rtc_dep 2', f'is_between :l0 {x0} {x1}', f'is_between :l1 {y0} {y1}', 'assign reg0 1',
            ELSE, f'is_between :l0 {bx0} {bx1}', f'is_between :l1 {by0} {by1}', 'assign reg0 2',
            *iff(f'is_between :l1 {BTN_Y} {BTN_Y + BTN_H}', *[x for i, bx in enumerate(BTN_XS) for x in iff(f'is_between :l0 {bx} {bx + BTN_W}', f'assign reg0 {Z_BTN + i}')]),
            ELSE, 'is_between :l0 250 750', 'is_between :l1 48 76', 'assign reg0 4', *OD.zone(),
            ELSE, 'eq rtc_mini 1', f'store_sub :l2 {MAP_R - 20} g_battle_map_width', f'store_sub :l3 {MAP_T - 20} g_battle_map_height',
            'ge :l0 :l2', 'ge :l1 :l3', 'assign reg0 3', *SP.mouse_zone(sys.modules[__name__]), *UN.mouse_zone(sys.modules[__name__]), 'end_try']


# 에이전트별 배치 단계 전용. 1229(병종)와 1300~1311(SAI) 사이.
DEP_ID, DEP_X, DEP_Y, DEP_Z, DEP_YAW, DEP_SET = range(1240, 1246)


def dep_save(a, pos, yaw=None):
    """처음 등록하거나 실제로 배치된 병사만 기록. :l37 사용."""
    origin = [op for axis, slot in zip('xyz', (DEP_X, DEP_Y, DEP_Z))
              for op in (f'position_get_{axis} :l37 {pos}', f'agent_set_slot {a} {slot} :l37')]
    if yaw is None:
        origin += [f'position_get_rotation_around_z :l37 {pos}', 'val_mul :l37 100']
    return [f'agent_get_troop_id :l37 {a}', f'agent_set_slot {a} {DEP_ID} :l37',
            *origin, f'agent_set_slot {a} {DEP_YAW} {yaw or ":l37"}', f'agent_set_slot {a} {DEP_SET} {1 if yaw is not None else -1}']


def dep_restore(a, pos):
    return [f'init_position {pos}', *[op for axis, slot in zip('xyz', (DEP_X, DEP_Y, DEP_Z))
            for op in (f'agent_get_slot :l37 {a} {slot}', f'position_set_{axis} {pos} :l37')],
            f'agent_get_slot :l37 {a} {DEP_YAW}', f'position_rotate_z_floating {pos} :l37']


def dep_end():
    """전투 시작: 붙잡은 병사(양쪽)를 풀고 배치를 끝낸다. 자유 카메라 화면이 떠 있으면 안내·버튼을 숨긴다.
    2026-12-07: 배치 중 줄 세운 플레이어 팀 대형(rtc_pk)은 풀지 않고 그 줄 자리를 공격하는 지정 목적지로 바꿔 다음 이동 명령까지 붙잡는다
    (rtc_bh, 그 대형의 PoP 대형은 끈다. PF_TYPES 설명: 풀면 PoP가 5초 안에 적 쪽으로 다시 세웠다)."""
    pk = [x for k in range(9) for x in iff(f'eq :l6 {k}', f'eq rtc_pk{k} 1', 'assign :l4 1')]
    return ['try_begin', 'eq rtc_dep 2', *iff(*SP.ME, *OD.reset()),
            'get_player_agent_no :l2', 'assign :l3 -1', *iff('ge :l2 0', 'agent_get_team :l3 :l2'),
            'try_for_agents :l1', 'agent_is_alive :l1', 'agent_is_human :l1', 'assign :l4 0',
            *iff('!eq :l1 :l2', '!eq :l1 rtc_ag', 'agent_get_team :l5 :l1', 'eq :l5 :l3', 'agent_get_division :l6 :l1', *pk),
            f'agent_get_slot :l9 :l1 {KD.SLOT_KG}', *iff('gt :l9 0', 'assign :l4 1'),      # 배치 중 따로 세운 병종도 그 자리에 붙잡는다(대형이 배치하지 않은 것이어도)
            'try_begin', 'eq :l4 1', '!agent_is_routed :l1', f'agent_slot_eq :l1 {DEP_SET} 1',
            'agent_get_troop_id :l37 :l1', f'agent_slot_eq :l1 {DEP_ID} :l37',
            'set_fixed_point_multiplier 100', *dep_restore(':l1', P_PK), 'agent_clear_scripted_mode :l1',
            f'agent_set_scripted_destination :l1 {P_PK} 1', 'store_add :l7 :l6 1', *iff('gt :l9 0', f'store_add :l7 :l9 {KD.TK0 - 1}'), *keep_slots(':l1', ':l7', P_PK, ':l8'),
            ELSE, 'agent_clear_scripted_mode :l1', 'agent_force_rethink :l1', 'end_try',
            f'agent_set_slot :l1 {DEP_ID} 0', f'agent_set_slot :l1 {DEP_SET} 0', 'end_try',
            *[x for k in range(9) for x in iff(f'eq rtc_pk{k} 1', f'store_and :l7 rtc_bh {1 << k}', 'eq :l7 0', f'val_add rtc_bh {1 << k}')],
            # 붙잡은 대형은 제자리 정지(PoP 사수 AI가 보지 않음), 명령 위치는 줄 가운데 그대로
            'assign rtc_ofrm 3', 'set_fixed_point_multiplier 100', 'set_show_messages 0',
            *[x for k in range(9) for x in iff(f'eq rtc_pk{k} 1', 'ge :l3 0', f'team_give_order :l3 {k} {ORD_STAND}',
                                                f'init_position {P_R1}', f'position_set_x {P_R1} rtc_cx{k}', f'position_set_y {P_R1} rtc_cy{k}',
                                                f'position_set_z_to_ground_level {P_R1}', f'team_set_order_position :l3 {k} {P_R1}')],
            'set_show_messages 1',
            *[x for k in range(len(PF_TYPES)) for x in iff(f'eq rtc_pk{k} 1', f'assign {PF_TYPES[k]} 0')],
            *iff(*KD.flag(KD.FL_KN), *SP.ME, *KD.each_g(':l10', ':l11', *KD.rd(':l12', ':l11', KD.K_ORD), 'gt :l12 0', *SP.chain(':l97', range(len(PF_TYPES)), lambda k: [f'assign {PF_TYPES[k]} 0']))),
            *fire_all(ORD_FIRE),
            # 일제 사격을 켜 둔 대형은 다시 사격 중지에서 시작(자동은 다음 프레임에 바로 쏜다)
            *iff('get_player_agent_no :l2', 'ge :l2 0', 'agent_get_team :l3 :l2', 'set_show_messages 0',
                 *[x for k in range(9) for x in iff(f'gt rtc_vm{k} 0', f'assign rtc_vf{k} 0', f'assign rtc_vt{k} 0', f'team_give_order :l3 {k} {ORD_HOLD_FIRE}')],
                 'set_show_messages 1'),
            'assign rtc_dep 3', f'display_message {Q["dep_go"]}',
            *iff(f'is_presentation_active {CAM}', 'ge rtc_ui_go 0', 'overlay_set_display rtc_ui_go 0', 'overlay_set_display rtc_dtx 0',
                 'store_sub :l9 rtc_dtx 1', 'overlay_set_display :l9 0',      # 안내 줄의 바탕판
                 'call_script rtc_key_names', 'store_sub :l9 rtc_hint 1', f'str_store_string 2 {Q["h2"]}', 'overlay_set_text :l9 2'),      # 둘째 힌트 줄을 평소 것으로
            'end_try']


def dep_target(a):
    """등록한 목표 우선. 증원·다른 병종으로 재사용된 번호는 첫 자리에서 등록한다."""
    return [f'agent_get_troop_id :l37 {a}', 'try_begin', f'!agent_slot_eq {a} {DEP_SET} 0',
            f'agent_slot_eq {a} {DEP_ID} :l37', *dep_restore(a, P_PK),
            ELSE, f'agent_get_position {P_PK} {a}', *dep_save(a, P_PK), 'end_try']


def dep_hold():
    """배치 중에만 호출. 목적지가 지워져도 최초 등록 또는 마지막 배치 자리를 다시 준다."""
    return ['get_player_agent_no :l0', 'set_fixed_point_multiplier 100',
            'try_for_agents :l1', 'agent_is_human :l1', '!eq :l1 :l0',
            'try_begin', 'agent_is_alive :l1', '!agent_is_routed :l1',
            *dep_target(':l1'),
            f'agent_set_scripted_destination_no_attack :l1 {P_PK} 1',
            ELSE, f'agent_set_slot :l1 {DEP_ID} 0', f'agent_set_slot :l1 {DEP_SET} 0', 'end_try', 'end_try']


def scripts(map_ops, mini_ops):
    return {n: SP.hold_after(b) for n, b in script_bodies(map_ops, mini_ops).items()}       # 명령을 낸 뒤 나눈 병사의 대형을 되돌린다(rtc_split.hold_after)


def script_bodies(map_ops, mini_ops):
    return {
        # reg0 = 1 켜짐(파일이 없거나 off가 0), 0 꺼짐. reg1 = 1 화면 표식 켬(nomark가 0이거나 없음), 0 끔. reg2 = 배치 거리(m, 없으면 기본값), reg3 = 1 부대 카드 보임(nocard가 0이거나 없음), 0 숨김
        'rtc_cfg_load': ['assign reg0 1', 'assign reg1 1', 'dict_create :l0', *iff(f'dict_load_file_json :l0 {Q["cfg"]}'), f'dict_get_int :l1 :l0 {Q["k_off"]} 0',
                         *iff('eq :l1 1', 'assign reg0 0'), f'dict_get_int :l2 :l0 {Q["k_nomark"]} 0', *iff('eq :l2 1', 'assign reg1 0'),
                         f'dict_get_int reg2 :l0 {Q["k_deprange"]} {DEP_R // 100}', f'val_clamp reg2 {DEP_M_LO} {DEP_M_HI + 1}',
                         *OPT.read('deploy','reg4',':l0'), f'dict_get_int :l3 :l0 {Q["k_nocard"]} 0', 'assign reg3 1', *iff('eq :l3 1', 'assign reg3 0'), 'dict_free :l0'],
        # 인자 1 = 켜짐(1)·꺼짐(0), 2 = 화면 표식 켬(1)·끔(0), 3 = 배치 거리(m), 4 = 부대 카드 보임(1)·숨김(0)
        'rtc_cfg_save': ['store_script_param_1 :l0', 'store_script_param_2 :l3', 'store_sub :l1 1 :l0', 'val_clamp :l1 0 2', 'store_sub :l4 1 :l3', 'val_clamp :l4 0 2',
                         'store_script_param :l5 3', f'val_clamp :l5 {DEP_M_LO} {DEP_M_HI + 1}', 'store_script_param :l6 4', 'store_sub :l6 1 :l6', 'val_clamp :l6 0 2',
                         'dict_create :l2', *iff(f'dict_load_file_json :l2 {Q["cfg"]}'), f'dict_set_int :l2 {Q["k_off"]} :l1', f'dict_set_int :l2 {Q["k_nomark"]} :l4', f'dict_set_int :l2 {Q["k_deprange"]} :l5', f'dict_set_int :l2 {Q["k_nocard"]} :l6',
                         f'dict_save_json :l2 {Q["cfg"]}', 'dict_free :l2'],
        'rtc_cam_apply': cam_apply(),
        'rtc_cam_off': cam_off(),
        'rtc_ground': ground(),
        'rtc_sel_sync': ['store_script_param_1 :l0', *sel_sync(':l0')],
        # 인자 1 = 팀, 2 = 대형 묶음(비트 k = 대형 k), 위치 3 = 목표. 원본 전투 지도의 지도 클릭과 같은 연산(대형별 고수 명령 + PoP 대형).
        # 그 연산이 보는 선택 변수(g_formation_group*_selected)를 묶음대로 두었다가 되돌린다(대기열이 고르지 않은 대형에도 명령을 낸다)
        'rtc_move': ['store_script_param_1 :l3', 'store_script_param_2 :l50',
                     *[x for k in range(9) for x in (f'assign :l{60 + k} g_formation_group{k}_selected', f'assign g_formation_group{k}_selected 0',
                                                     *iff(f'store_and :l51 :l50 {1 << k}', 'gt :l51 0', f'assign g_formation_group{k}_selected 1'))],
                     *map_ops, *[f'assign g_formation_group{k}_selected :l{60 + k}' for k in range(9)]],
        # 인자 1 = 팀, 2 = 플레이어 에이전트
        'rtc_hint_update': hint_update(),
        **body_scripts(),
        # s40~ = 전장 지휘 게임 키에 지금 배정된 키 이름(조작 설정에서 바꾼 것)
        'rtc_key_names': [f'game_key_get_mapped_key_name {KREG[k]} {GK[k]}' for k in GK],
        'rtc_pick': pick(),
        'rtc_marks': marks(),
        'rtc_mark_at': mark_at(),
        'rtc_volley_keys': volley_keys(),
        'rtc_volley_tick': volley_tick(),
        'rtc_dep_enter': dep_enter(),
        'rtc_dep_place': dep_place(),
        'rtc_dep_end': dep_end(),
        'rtc_dep_hold': dep_hold(),
        # 2026-12-07 더함(끝에만)
        'rtc_line_watch': line_watch(),
        'rtc_click': click(),
        'rtc_drag_draw': drag_draw(),
        'rtc_form_state': form_state(),
        'rtc_dep_redo': dep_redo(),
        'rtc_form_btn': form_btn(),
        'rtc_minimap': minimap(mini_ops),
        'rtc_ui_zone': ui_zone(),
        # 2026-12-12 더함(끝에만)
        'rtc_line_join': line_join(),
        # 2026-12-13 더함(끝에만)
        **queue_scripts(),
        **UN.scripts(sys.modules[__name__]),
        **SP.scripts(sys.modules[__name__]),
        **FO.scripts(sys.modules[__name__]),
        **KD.scripts(sys.modules[__name__]),
        **OD.scripts(sys.modules[__name__]),
        **(PB.scripts(sys.modules[__name__]) if UPROBE else {}),
    }


def order_seen():
    """원본 명령 키(F1~F8·=·-)가 이번 프레임에 눌렸으면 정지 덮기를 다시 센다(화면 run과 미션 트리거 둘 다에서 본다)."""
    return iff(*[f'or:key_clicked {k}' for k in ORDER_KEYS[:-1]], f'key_clicked {ORDER_KEYS[-1]}', f'assign rtc_fix {ORDER_FIX}')


def order_fix():
    """정지 덮기: 원본 명령 키를 본 프레임은 rtc_fix를 다시 채우고, 아니면 하나씩 줄이며 FIX_AT 프레임에 고른 대형에 '그 자리에 정지'를 내린다.
    덮어야 할 원본 명령이 실제로 왔을 때만(rtc_fl 비트 4, 명령 트리거가 세움) 덮는다: F2 하위 메뉴를 열기만 한 것은 명령이 아니다.
    키도 없고 세지도 않는 프레임에는 그 깃발을 지운다(명령 지도 등에서 남은 것이 다음 키 눌림에 덮기를 일으키지 않게).
    스스로 낸 이동 명령은 앞에 assign rtc_ofrm 3을 두어 명령 트리거가 깃발을 세우지 않게 한다. 알림은 전투마다 한 번(비트 1)."""
    at = FIX_AT
    return [*iff('gt rtc_nofix 0', 'val_sub rtc_nofix 1'),
            'try_begin', *[f'or:key_clicked {k}' for k in ORDER_KEYS[:-1]], f'key_clicked {ORDER_KEYS[-1]}', f'assign rtc_fix {ORDER_FIX}',
            ELSE, 'gt rtc_fix 0', 'val_sub rtc_fix 1',
            'try_begin', *[f'or:eq rtc_fix {a}' for a in at[:-1]], f'eq rtc_fix {at[-1]}', 'eq rtc_nofix 0',      # 2026-12-07: 대형·사격 명령은 덮지 않는다
            'store_and :l9 rtc_fl 4', 'gt :l9 0',
            'get_player_agent_no :l0', 'ge :l0 0', 'agent_get_team :l1 :l0', *sel_mask(':l1', ':l2'), 'call_script rtc_kd_free :l2', 'call_script rtc_sel_sync :l1', 'assign rtc_ofrm 3', f'call_script team_give_order_from_order_panel :l0 {ORD_STAND}', 'call_script rtc_line_watch 1',
            *iff(f'eq rtc_fix {at[0]}', 'store_and :l9 rtc_fl 1', 'eq :l9 0', 'val_or rtc_fl 1', f'display_message {Q["ordfix"]}'), 'end_try',
            ELSE, 'val_or rtc_fl 4', 'val_sub rtc_fl 4', 'end_try']


# ------------------------------------------------------------------ 화면
def wheel_input():
    """휠은 한 프레임의 눌림만 오는 경우가 있다. 클릭과 눌림을 방향별로 한 번만 처리한다.
    :l36 물리 휠(목록 스크롤), :l37 높이 방향, :l9 키보드 연속 이동.
    """
    ops = ['assign :l36 0', 'assign :l37 0']
    for key, sign in ((K_WUP, -1), (K_WDN, 1)):
        ops += iff(f'or:key_clicked {key}', f'key_is_down {key}', f'assign :l36 {key}', f'assign :l37 {sign}')
    for g, direction in (('up', 1), ('down', -1)):
        # WSE2의 보조 입력이 game_key_is_down으로만 보일 때도 실제 키보드 입력과 구분한다.
        ops += iff('or:gt :l36 0', f'or:game_key_clicked {GK[g]}', f'game_key_is_down {GK[g]}',
                   f'game_key_get_key :l38 {GK[g]} 0', f'game_key_get_key :l39 {GK[g]} 1',
                   'assign :l40 0', 'assign :l41 0',
                   *[op for k in (':l38', ':l39') for op in (
                       'try_begin', f'or:eq {k} {K_WUP}', f'eq {k} {K_WDN}', f'assign :l40 {k}',
                       ELSE, f'gt {k} 0', f'key_is_down {k}', 'assign :l41 1', 'end_try')],
                   'try_begin', 'eq :l41 1', f'val_add :l9 {direction}',    # 실제 높이 키는 휠보다 우선
                   ELSE, 'gt :l36 0', 'or:eq :l36 :l38', 'eq :l36 :l39', f'assign :l37 {direction}',
                   ELSE, 'eq :l36 0', 'gt :l40 0', 'eq :l41 0', 'assign :l36 :l40', f'assign :l37 {direction}',
                   ELSE, 'eq :l36 0', f'game_key_is_down {GK[g]}', f'val_add :l9 {direction}', 'end_try')
    return ops


def zoom_reset():
    return iff('get_player_agent_no :l80', 'ge :l80 0', f'agent_set_slot :l80 {Z_DIST} 0')


def zoom_move():
    """휠만 감속한다. :l80 플레이어, :l81 전체 변위, :l82 시작 z, :l83 경과 ms,
    :l84 이번 z, :l85 기존 목표 z, :l86~87 임시, :l89 직전 프레임 시각."""
    # 누적 변위를 cm 단위로 계산한다. 최대 곱은 (15000 - 150) * 300² < 2³¹.
    advance = [
        f'agent_get_slot :l82 :l80 {Z_FROM}', f'agent_get_slot :l83 :l80 {Z_TIME}',
        'store_add :l85 :l82 :l81', 'val_add :l83 :l1', 'val_min :l83 :l76',
        'store_sub :l86 :l76 :l83', 'val_mul :l86 :l86',
        'store_mul :l77 :l76 :l76', 'val_max :l77 1', 'store_sub :l86 :l77 :l86', 'val_mul :l86 :l81', 'val_div :l86 :l77',
        'store_add :l84 :l82 :l86', f'position_set_z {P_MOVE} :l84',
        f'agent_set_slot :l80 {Z_TIME} :l83', *iff('eq :l84 :l85', 'assign :l81 0')]
    # 같은 방향은 직전 목표에서 누적한다. 이미 한계면 진행 중인 구간의 시간을 유지한다.
    retarget = [
        'store_sub :l86 :l85 :l11', f'val_clamp :l86 {MIN_H} {MAX_H+1}',
        f'store_mul :l87 :l86 {WHEEL_PCT}', 'val_div :l87 100', f'val_add :l87 {WHEEL_BASE}',
        f'agent_get_slot :l77 :l80 {OPT.SLOT["wheel"]}', 'val_mul :l87 :l77', 'val_div :l87 100',
        'val_mul :l87 :l37', 'val_add :l86 :l87', f'val_clamp :l86 {MIN_H} {MAX_H+1}',
        'val_add :l86 :l11', '!eq :l86 :l85', 'store_sub :l81 :l86 :l84',
        f'agent_set_slot :l80 {Z_FROM} :l84', f'agent_set_slot :l80 {Z_TIME} 0',
        f'agent_set_slot :l80 {Z_DEP} rtc_dep']
    return [
        'get_player_agent_no :l80', 'assign :l81 0',
        'try_begin', 'ge :l80 0', f'agent_get_slot :l81 :l80 {Z_DIST}',
        'or:gt :l81 0', 'or:gt 0 :l81', '!eq :l37 0',
        'try_begin', '!eq :l9 0', 'assign :l81 0',
        ELSE, f'or:key_clicked {K_LMB}', 'ge rtc_ldn 1', 'assign :l81 0',
        ELSE, 'eq rtc_dep 2', f'game_key_clicked {GK["go"]}', 'assign :l81 0',
        ELSE, '!eq :l37 0', '!eq :l32 0', 'assign :l81 0',
        ELSE,
        f'agent_get_slot :l76 :l80 {OPT.SLOT["ease"]}', 'assign :l84 :l10', 'assign :l85 :l10',
        'try_begin', '!eq :l81 0', f'agent_slot_eq :l80 {Z_DEP} rtc_dep',
        f'agent_slot_eq :l80 {Z_STAMP} :l89', 'store_mul :l86 :l81 :l37', 'ge :l86 0',
        *advance, ELSE, 'assign :l81 0', 'end_try',    # 반전·장면 전환 시 남은 거리 폐기
        *iff('!eq :l37 0', *retarget,
             *iff('eq :l76 0', f'position_set_z {P_MOVE} :l86', 'assign :l84 :l86', 'assign :l81 0')),
        *iff('!eq :l81 0', f'agent_set_slot :l80 {Z_STAMP} rtc_t'),
        'end_try', f'agent_set_slot :l80 {Z_DIST} :l81', 'end_try']


def cam_screen(mesh):
    """prsnt_rtc_cam: 자유 카메라 동안 떠 있는 화면(배경 없음, 입력을 받는다). 힌트 글자, 표식, 작은 지도, 대형 버튼, 끌기 화살표를 그린다."""
    def line(q, y, sz=800, x=500):
        return [f'create_text_overlay reg20 {Q[q]} {TF_CENTER | TF_OUTLINE}', f'position_set_x 1 {x}', f'position_set_y 1 {y}', 'overlay_set_position reg20 1',
                f'position_set_x 1 {sz}', f'position_set_y 1 {sz}', 'overlay_set_size reg20 1', f'overlay_set_color reg20 {HINT_INK}']

    hint = lambda q, i: line(q, HINT_Y[i], HINT_SZ, ':l25')  # noqa: E731

    def place(x, y, ov='reg20'):
        return [f'position_set_x 1 {x}', f'position_set_y 1 {y}', f'overlay_set_position {ov} 1']

    def top_plate(y, h):     # 위 안내 줄 뒤 바탕판(글자보다 먼저 만든다). 글의 가운데(:l25)에 맞춘다
        return ['store_sub :l24 :l25 ' + str(PLATE_W // 2), *U.plate(mesh, place, ':l24', y, PLATE_W, h, HINT_PLATE)]
    load = ['presentation_set_duration 999999', 'set_fixed_point_multiplier 100',
            'try_begin', 'eq rtc_cam 0',          # 처음 켤 때: 지금 시점에서 위로 올리고 내려다본다. 사망 카메라는 멈춘다(2)
            *LAND.init(), 'assign rtc_cam 1', 'show_object_details_overlay 0', 'val_or rtc_fl 4', 'val_sub rtc_fl 4', 'assign rtc_dc deathcam_on', 'assign deathcam_on 2', 'assign rtc_selm -1',
            'get_player_agent_no :l0',
            'try_begin', 'ge :l0 0', 'agent_is_alive :l0', f'agent_get_position {P_WANT} :l0', f'position_move_z {P_WANT} {EYE} 1',     # 살아 있으면 몸에서
            ELSE, f'mission_cam_get_position {P_WANT}', 'end_try',                                                                    # 쓰러졌으면 지금 시점(사망 카메라)에서
            f'position_get_rotation_around_z rtc_yaw {P_WANT}', 'val_mul rtc_yaw 100', f'assign rtc_pitch {PITCH0}',
            f'position_move_z {P_WANT} {RAISE0} 1',
            'call_script rtc_body_hide',
            ELSE, *want_from_vars(), 'end_try',      # 원본 명령 지도를 닫고 이어 갈 때: 들고 다니는 위치 그대로
            'mission_cam_set_mode 1 0 0', 'call_script rtc_cam_apply', *OPT.cache(), *LAND.load(sys.modules[__name__], mesh),
            'set_fixed_point_multiplier 1000', f'mouse_get_position {P_MOUSE}', f'position_get_x rtc_mx {P_MOUSE}', f'position_get_y rtc_my {P_MOUSE}',
            'store_application_time rtc_t', 'assign rtc_t0 0', 'call_script rtc_key_names',
            # 2026-12-07: 작은 지도(위 안내 두 줄의 가로 자리가 이것에 따른다), 왼쪽 버튼 상태
            'call_script rtc_minimap 0', 'set_fixed_point_multiplier 1000', 'assign rtc_ldn 0',
            'assign :l25 500', *iff('eq rtc_mini 1', f'assign :l25 {H_MINI_X}'), *top_plate(PLATE_Y, PLATE_H), *U.plate(mesh, place, *PLATE_SEL, HINT_PLATE),
            # 둘째 줄은 배치 중이면 배치용(h2d). 둘째 줄과 rtc_hint 사이에 다른 오버레이를 만들지 않는다(dep_end가 rtc_hint - 1로 찾는다)
            *hint('h1', 0), *hint('h3', 2), 'try_begin', 'eq rtc_dep 2', *hint('h2d', 1), ELSE, *hint('h2', 1), 'end_try',
            f'create_text_overlay rtc_hint {Q["sel0"]} {TF_CENTER | TF_OUTLINE}', 'position_set_x 1 500', f'position_set_y 1 {SEL_Y}',
            'overlay_set_position rtc_hint 1', f'position_set_x 1 {SEL_SZ}', f'position_set_y 1 {SEL_SZ}', 'overlay_set_size rtc_hint 1', f'overlay_set_color rtc_hint {SEL_INK}',
            *iff('get_player_agent_no :l91', 'ge :l91 0', f'agent_slot_eq :l91 {OPT.SLOT["help"]} 1',
                 *[x for d in (1,2,3,5) for x in (f'store_sub :l92 rtc_hint {d}', 'overlay_set_display :l92 0')]),
            'assign rtc_selm -1',
            # 이동 속도(설정의 기본 속도), 가운데 버튼 상태, 표식 오버레이(숨긴 채 만들고 run에서 둔다)
            *iff('ge :l91 0', f'agent_get_slot rtc_spd :l91 {OPT.SLOT["speed"]}'), 'assign rtc_mdn 0', 'assign rtc_mkf -1',
            *[x for k in range(9) for ov in (f'rtc_ol{k}', f'rtc_om{k}') for x in (
                f'create_text_overlay {ov} {Q["mk_ord"]} {TF_CENTER | TF_OUTLINE}', f'position_set_x 1 {MK_SIZE}', f'position_set_y 1 {MK_SIZE}',
                f'overlay_set_size {ov} 1', f'overlay_set_color {ov} {HINT_INK}', f'overlay_set_display {ov} 0')],
            # 2026-12-06 배치 단계: 배치 중이면 안내 줄(화면 위)과 전투 시작 버튼. 안내 줄의 바탕판과 rtc_dtx 사이에 다른 오버레이를 만들지 않는다(dep_end가 rtc_dtx - 1로 찾아 숨긴다)
            'assign rtc_ui_go -1', 'assign rtc_dtx -1',
            *iff('eq rtc_dep 2', *top_plate(*PLATE_DEP), 'store_div reg2 rtc_dr 100', f'create_text_overlay rtc_dtx {Q["dep_txt"]} {TF_CENTER | TF_OUTLINE}', 'position_set_x 1 :l25', f'position_set_y 1 {DEP_TXT_Y}',
                 'overlay_set_position rtc_dtx 1', f'position_set_x 1 {DEP_SZ}', f'position_set_y 1 {DEP_SZ}', 'overlay_set_size rtc_dtx 1', f'overlay_set_color rtc_dtx {SEL_INK}',
                 f'create_game_button_overlay rtc_ui_go {Q["go"]}', f'position_set_x 1 {GO_POS[0]}', f'position_set_y 1 {GO_POS[1]}', 'overlay_set_position rtc_ui_go 1'),
            # 2026-12-07: 대형 버튼(아래 가로 줄), 끌기 화살표(숨긴 채 만들고 끄는 동안 둔다)
            # (사이에 다른 오버레이를 만들지 않는다: 첫 번호 + i로 찾는다)
            *OD.load(sys.modules[__name__], mesh),
            *[x for i, (m, sz) in enumerate([*[('mesh_white_dot', ARROW_DOT)] * ARROW_N, ('mesh_player_dot', ARROW_HEAD)]) for x in (
                f'create_mesh_overlay :l26 {mesh[m]}', *(['assign rtc_aw0 :l26'] if i == 0 else []), f'position_set_x 1 {sz}', f'position_set_y 1 {sz}', 'overlay_set_size :l26 1',
                f'overlay_set_color :l26 {SEL_INK}', 'overlay_set_display :l26 0')],
            # 2026-12-13: 명령 대기열의 깃발 글과 경로 점(화살표 바로 뒤에 이어 만든다: rtc_aw0 + ARROW_N + 1부터. 숨긴 채 만들고 rtc_q_draw가 둔다)
            f'try_for_range :l28 0 {Q_SETS}', f'create_text_overlay :l26 {Q["mk_ord"]} {TF_CENTER | TF_OUTLINE}', f'position_set_x 1 {MK_SIZE}', f'position_set_y 1 {MK_SIZE}',
            'overlay_set_size :l26 1', f'overlay_set_color :l26 {SEL_INK}', 'overlay_set_display :l26 0', 'end_try',
            f'try_for_range :l28 0 {Q_SETS * Q_DOTS}', f'create_mesh_overlay :l26 {mesh["mesh_white_dot"]}', f'position_set_x 1 {Q_DOT}', f'position_set_y 1 {Q_DOT}',
            'overlay_set_size :l26 1', f'overlay_set_color :l26 {SEL_INK}', 'overlay_set_display :l26 0', 'end_try',
            # 2026-12-13: 부대 카드와 병종 목록(대기열 점 바로 뒤에 이어 만든다)
            *UN.load(sys.modules[__name__], mesh),
            # 2026-12-14: 나누기 버튼과 창(병종 목록 바로 뒤에 이어 만든다)
            *SP.load(sys.modules[__name__], mesh), *MK.reset(), *zoom_reset()]
    either = lambda a, b: ['try_begin', f'or:key_is_down {a}', f'key_is_down {b}']  # noqa: E731
    move = ['assign :l7 0', 'assign :l8 0', 'assign :l9 0',                       # 오른쪽, 앞, 위
            *iff(f'game_key_is_down {GK["fwd"]}', 'val_add :l8 1'), *iff(f'game_key_is_down {GK["back"]}', 'val_sub :l8 1'),
            *iff(f'game_key_is_down {GK["right"]}', 'val_add :l7 1'), *iff(f'game_key_is_down {GK["left"]}', 'val_sub :l7 1'),
            *iff(f'!key_is_down {K_RMB}', '!eq rtc_mdn 2', *OPT.on('edge',':l79'), *iff(f'!gt :l2 {EDGE}', 'val_sub :l7 1'), *iff(f'ge :l2 {1000 - EDGE}', 'val_add :l7 1'),
                 *iff(f'ge :l3 {750 - EDGE}', 'val_add :l8 1'), *iff(f'!gt :l3 {EDGE}', 'val_sub :l8 1')),
            'val_clamp :l7 -1 2', 'val_clamp :l8 -1 2',
            *wheel_input(),
            *want_from_vars(), f'copy_position {P_GROUND} {P_WANT}', f'position_set_z_to_ground_level {P_GROUND}',
            f'position_get_z :l10 {P_WANT}', f'position_get_z :l11 {P_GROUND}', 'store_sub :l12 :l10 :l11', 'val_max :l12 0',
            f'store_mul :l13 :l12 {SPEED_H}', 'val_div :l13 2', f'val_add :l13 {SPEED0}', *iff(f'game_key_is_down {GK["fast"]}', f'val_mul :l13 {FAST}'),
            'val_mul :l13 rtc_spd', 'val_div :l13 100',
            'store_mul :l14 :l13 :l1', 'val_div :l14 1000',                       # 이번 프레임 거리(cm)
            f'init_position {P_MOVE}', f'position_copy_origin {P_MOVE} {P_WANT}', f'position_rotate_z_floating {P_MOVE} rtc_yaw',
            'store_mul :l15 :l7 :l14', f'position_move_x {P_MOVE} :l15', 'store_mul :l15 :l8 :l14', f'position_move_y {P_MOVE} :l15',
            'store_mul :l15 :l9 :l14', f'position_move_z {P_MOVE} :l15',
            # 가운데 끌기: 땅을 잡아 끌듯 마우스와 반대로(화면 1000 단위당 (높이 + PAN_BASE) x PAN_K)
            *iff('eq rtc_mdn 2', *OPT.on('pan',':l79'), f'store_add :l15 :l12 {PAN_BASE}', f'val_mul :l15 {PAN_K}', 'store_mul :l21 :l18 :l15', 'val_div :l21 -1000', f'position_move_x {P_MOVE} :l21',
                 'store_mul :l21 :l19 :l15', 'val_div :l21 -1000', f'position_move_y {P_MOVE} :l21'),
            *zoom_move(), f'position_get_z :l88 {P_MOVE}', 'val_sub :l88 :l10',
            f'copy_position {P_WANT} {P_MOVE}', 'call_script rtc_cam_apply', *MK.zoom_state(sys.modules[__name__]),
            *iff('!eq :l81 0', '!eq rtc_pz :l84', f'agent_set_slot :l80 {Z_DIST} 0')]
    # 부대 카드 위에서 누른 오른쪽 버튼은 뗄 때까지 시점을 돌리지 않는다
    turn = [*iff(f'key_clicked {K_RMB}', 'ge :l32 4', f'val_or rtc_fl {UN.FL_RMB}'), *iff(f'!key_is_down {K_RMB}', f'val_or rtc_fl {UN.FL_RMB}', f'val_sub rtc_fl {UN.FL_RMB}'),
            *iff(f'key_is_down {K_RMB}', f'store_and :l6 rtc_fl {UN.FL_RMB}', 'eq :l6 0', f'val_mul :l4 {DRAG_YAW}', 'val_sub rtc_yaw :l4', f'val_mul :l5 {DRAG_PITCH}', 'val_add rtc_pitch :l5'),
            f'store_mul :l6 :l1 {YAW_KEY}', *iff(f'game_key_is_down {GK["rotl"]}', 'val_add rtc_yaw :l6'), *iff(f'game_key_is_down {GK["rotr"]}', 'val_sub rtc_yaw :l6'),
            *iff('gt rtc_yaw 36000', 'val_sub rtc_yaw 36000'), *iff('!ge rtc_yaw -36000', 'val_add rtc_yaw 36000'),
            f'val_clamp rtc_pitch {PITCH_LO} {PITCH_HI + 1}']
    # 가운데 버튼: 누름(1) → DRAG_TH 넘게 움직이면 끌기(2, 이동) → 뗌(0). 끌지 않고 떼면 :l20 = 1(클릭: 가리킨 병사의 대형 고르기).
    # 부대 카드 위에서 누르면 뗄 때까지 아무것도 하지 않는다(3)
    mid = ['assign :l18 :l4', 'assign :l19 :l5', 'assign :l20 0',
           'try_begin', f'key_is_down {K_MMB}', *iff('eq rtc_mdn 0', 'assign rtc_mdn 1', 'assign rtc_mdx :l2', 'assign rtc_mdy :l3', *iff('ge :l32 4', 'assign rtc_mdn 3')),
           *iff('eq rtc_mdn 1', 'store_sub :l21 :l2 rtc_mdx', 'val_abs :l21', 'store_sub :l22 :l3 rtc_mdy', 'val_abs :l22', 'val_add :l21 :l22', f'gt :l21 {DRAG_TH}',
                'assign rtc_mdn 2'),
           ELSE, *iff('eq rtc_mdn 1', *OPT.on('pick',':l79'), 'assign :l20 1'), 'assign rtc_mdn 0', 'end_try']
    speed = [x for gk, ops in (('spdup', ['val_mul rtc_spd 5', 'val_div rtc_spd 4', f'val_min rtc_spd {SPD_HI}']),
                               ('spddn', ['val_mul rtc_spd 4', 'val_div rtc_spd 5', f'val_max rtc_spd {SPD_LO}']), ('spd0', [f'agent_get_slot rtc_spd :l79 {OPT.SLOT["speed"]}']))
             for x in iff(f'game_key_clicked {GK[gk]}', *ops, 'assign reg1 rtc_spd', f'display_message {Q["spd"]}')]
    pick = [x for k in range(9) for x in iff(f'key_clicked {K_DIGIT[k]}', f'call_script rtc_sel :l17 {k} :l33')]
    pick += iff(f'key_clicked {K_ZERO}', 'team_set_order_listener :l17 9')
    pick += iff('eq :l20 1', 'call_script rtc_pick :l17 :l33')
    pick = ['assign :l33 0', *either(K_LCTRL, K_RCTRL), 'assign :l33 1', 'end_try', *pick]      # Ctrl: 더하고 빼기
    # 왼쪽 버튼(2026-12-07 사용자 결정 '왼쪽 끌기 방향'): 누르면 그 지면을 기억(rtc_lg*)하고, DRAG_TH 넘게 움직이면 끌기(2, 화살표),
    # 떼면 행동(rtc_click: 끌어서 방향이 정해졌으면 그 방향, 아니면 그냥 클릭). 화면 버튼 구역(전투 시작·대형 버튼·작은 지도·부대 카드)을 누르면 지면 클릭이 아니다(전투 시작과 카드는 바로)
    hide_arrow = arrow_hide(':l28')
    lmb = ['try_begin', f'key_clicked {K_LMB}', 'assign rtc_ldn 0',
           *iff('ge :l16 0', 'try_begin', 'is_between :l32 10 20', f'agent_set_slot :l16 {OD.S_CONFIRM} 0', f'agent_set_slot :l16 {OD.S_POINT} 0',
                ELSE, 'is_between :l32 30 33', 'assign :l9 :l16', *OD.reset(),
                ELSE, f'is_between :l32 {KD.Z_K} {OD.Z_ITEM}', f'agent_set_slot :l16 {OD.S_CONFIRM} 0', f'agent_set_slot :l16 {OD.S_POINT} 0', 'end_try'),
           'try_begin', 'eq :l32 1', 'call_script rtc_dep_end',
           ELSE, f'ge :l32 {OD.Z_ITEM}', 'call_script rtc_ord_click :l17 :l32',
           ELSE, f'ge :l32 {KD.Z_K}', 'call_script rtc_kd_ui :l17 :l32 :l33',
           ELSE, f'ge :l32 {SP.Z_U}', 'call_script rtc_un_click :l17 :l32',
           ELSE, f'ge :l32 {Z_BTN}', 'call_script rtc_ord_click :l17 :l32',
           ELSE, 'ge :l32 10', 'store_sub :l34 :l32 10', 'call_script rtc_card_click :l17 :l34 :l33',
           ELSE, 'eq :l32 0', 'ge :l16 0', f'!agent_slot_eq :l16 {OD.S_GROUP} 0', 'assign :l9 :l16', *OD.reset(),
           ELSE, 'eq :l32 0', *iff('ge :l16 0', f'agent_set_slot :l16 {OD.S_POINT} 0'), 'call_script rtc_ground',
           'try_begin', 'eq reg0 1', 'set_fixed_point_multiplier 100', f'position_get_x rtc_lgx {P_HIT}', f'position_get_y rtc_lgy {P_HIT}', f'position_get_z rtc_lgz {P_HIT}',
           'assign rtc_ldn 1', 'assign rtc_ldx :l2', 'assign rtc_ldy :l3', 'assign rtc_lok 0',
           ELSE, f'display_message {Q["noground"]}', 'end_try', 'end_try',
           ELSE, 'ge rtc_ldn 1',
           'try_begin', f'key_is_down {K_LMB}',
           *iff('eq rtc_ldn 1', 'store_sub :l23 :l2 rtc_ldx', 'val_abs :l23', 'store_sub :l24 :l3 rtc_ldy', 'val_abs :l24', 'val_add :l23 :l24', f'gt :l23 {DRAG_TH}', 'assign rtc_ldn 2'),
           *iff('eq rtc_ldn 2', 'try_begin', 'eq :l32 0', *OPT.on('drag'), 'call_script rtc_drag_draw',
                ELSE, 'assign rtc_lok -1', *hide_arrow, 'end_try'),
           ELSE, 'assign :l23 rtc_lok', 'assign rtc_ldn 0', *hide_arrow,
           # 놓은 프레임에는 지면 유효성만 재확인한다. 새 각도를 계산해 예고 없이 덮어쓰지 않는다.
           *iff('eq :l32 0', 'ge :l23 0', 'assign :l24 1',
                *iff('eq :l23 1', 'call_script rtc_ground', 'assign :l24 reg0'),
                'eq :l24 1', 'call_script rtc_click :l17 :l23'), 'end_try',
           'end_try']
    # 병종을 골랐으면 그 병종만(rtc_kd_key: 0 돌격, 1 정지). 고른 것이 없으면 알림만(v_none). 배치 중에는 돌격·정지 키를 듣지 않는다
    chosen = lambda kind, *b: [*sel_mask(':l17', ':l31'), 'try_begin', 'eq :l31 0', 'try_begin', *KD.flag(KD.FL_KS), f'call_script rtc_kd_key :l17 {kind}', ELSE, f'display_message {Q["v_none"]}', 'end_try',  # noqa: E731
                               ELSE, 'call_script rtc_kd_free :l31', *b, 'end_try']
    orders = [*lmb, *[x for key, z in ((K_WUP, KD.Z_UP), (K_WDN, KD.Z_DN)) for x in iff(f'eq :l36 {key}', f'is_between :l32 {KD.Z_L} {OD.Z_ITEM}', f'call_script rtc_kd_ui :l17 {z} 0')],      # 병종 목록 위의 휠
              *iff('eq rtc_dep 2', f'game_key_clicked {GK["go"]}', 'call_script rtc_dep_end'),
              *iff('!eq rtc_dep 2', f'game_key_clicked {GK["charge"]}',
                   *chosen(0, 'try_begin', *SHIFT, f'call_script rtc_q_add :l17 :l31 {Q_CHARGE} 0',
                           ELSE, 'call_script rtc_sel_sync :l17', 'assign rtc_ofrm 3', f'call_script team_give_order_from_order_panel :l16 {ORD_CHARGE}', 'call_script rtc_q_clear :l31',
                           f'display_message {Q["charge"]}', 'end_try')),
              *iff('!eq rtc_dep 2', f'game_key_clicked {GK["stand"]}',
                   *chosen(1, 'call_script rtc_sel_sync :l17', 'assign rtc_ofrm 3', f'call_script team_give_order_from_order_panel :l16 {ORD_STAND}', 'call_script rtc_line_watch 1',
                           'call_script rtc_q_clear :l31', f'display_message {Q["stand"]}'))]
    run = ['show_hud 1',      # 전투 트리거가 같은 프레임 앞쪽에서 0으로 두었다(전투 정보만 숨는다). 여기서 되돌리지 않으면 화면이 통째로 비므로 조건 없이 맨 앞에 둔다(rtc_kinds.triggers)
           'set_fixed_point_multiplier 100',
           'try_begin', '!eq rtc_cam 1', *zoom_reset(), 'presentation_set_duration 0',      # 전투 트리거가 껐으면(대역이 쓰러짐) 닫는다
           ELSE,
           # 켠 직후 ARM_FRAMES 프레임 동안은 F10으로 끄지 않는다: 전투 트리거가 F10으로 화면을 연 그 프레임에 이 매 프레임 트리거도 돌아
           # 같은 F10 눌림을 보고 바로 닫았다(2026-12-05 게임 내 확인)
           'val_add rtc_t0 1',
           'try_begin', f'game_key_clicked {GK["toggle"]}', f'gt rtc_t0 {ARM_FRAMES}',
           *zoom_reset(), 'call_script rtc_cam_off', 'presentation_set_duration 0',
           ELSE,
           'assign :l89 rtc_t', 'store_application_time :l0', 'store_sub :l1 :l0 rtc_t', 'assign rtc_t :l0', 'val_clamp :l1 0 101',     # 지난 프레임부터 ms(실제 시간)
           *iff('!gt :l1 0', f'assign :l1 {DT0}'),
           'set_fixed_point_multiplier 1000', f'mouse_get_position {P_MOUSE}', f'position_get_x :l2 {P_MOUSE}', f'position_get_y :l3 {P_MOUSE}',
           'set_fixed_point_multiplier 100', 'store_sub :l4 :l2 rtc_mx', 'store_sub :l5 :l3 rtc_my', 'assign rtc_mx :l2', 'assign rtc_my :l3',
           'call_script rtc_ui_zone :l2 :l3', 'assign :l32 reg0',      # 마우스가 있는 화면 구역(이 프레임의 버튼·휠·카드가 함께 본다)
           'get_player_agent_no :l79', *mid, *speed, *turn, *move,
           'get_player_agent_no :l16', 'agent_get_team :l17 :l16',
           *pick, *iff('ge :l16 0', *[f'or:key_clicked {k}' for k in K_DIGIT + [K_ZERO]], 'eq :l20 1',
                       f'agent_set_slot :l16 {OD.S_CONFIRM} 0', f'agent_set_slot :l16 {OD.S_POINT} 0'),
           *orders, *iff(*OPT.on('volley'), 'call_script rtc_volley_keys'),
           'call_script rtc_hint_update :l17 :l16',
           f'store_and :l35 rtc_fl {UN.FL_CARD}', *iff('or:eq rtc_mark 1', 'or:eq rtc_mini 1', 'gt :l35 0', 'call_script rtc_count :l17'),      # 지도·표식·카드가 집계 공유
           *iff(*KD.flag(KD.FL_KS), 'call_script rtc_kd_watch :l17', 'eq rtc_mkf 0', *KD.flag(KD.FL_KS),
                'call_script rtc_kd_names', 'overlay_set_text rtc_hint 1'),
           *iff('eq rtc_mkf 0', *[f'class_is_listening_order :l17 {k}' for k in range(9)], 'assign reg1 0', 'assign reg2 0',
                *[x for k in range(9) for x in iff(f'gt rtc_fn{k} 0', 'val_add reg1 1', f'val_add reg2 rtc_fn{k}')],
                f'str_store_string 1 {Q["k_all"]}', 'overlay_set_text rtc_hint 1'),
           *iff('eq rtc_mark 1', 'call_script rtc_marks :l17', *OPT.on('targets'), 'call_script rtc_q_draw :l17'), *iff('gt :l35 0', 'call_script rtc_cards :l17 :l32', 'call_script rtc_un_draw :l17 :l32'), 'call_script rtc_btns :l17 :l32', 'call_script rtc_minimap 1',
           *LAND.draw(sys.modules[__name__]), *MK.outline(sys.modules[__name__], mesh), *MK.dots(sys.modules[__name__], mesh), *order_seen(),
           *[f'omit_key_once {k}' for k in FIXED_OMIT],      # 위에서 키를 읽은 뒤 이번 프레임의 원본 동작을 막는다
           *[x for g in GK.values() for alt in (0, 1) for x in (f'game_key_get_key :l29 {g} {alt}', *iff('gt :l29 0', 'omit_key_once :l29'))],
           'end_try', 'end_try']
    ev = ['store_trigger_param_1 :l0', *iff('eq rtc_dep 2', 'ge rtc_ui_go 0', 'eq :l0 rtc_ui_go', 'call_script rtc_dep_end')]
    return load, run, ev


def settings_screen(mesh):
    """prsnt_rtc_settings: B안 분류와 조작 안내. 다른 자체 모드 설정 화면과 같은 틀(제목·아이콘·하단 바: 왼쪽 기본값, 오른쪽 완료).
    기본값을 누르면 rtc_fl 비트 8을 세우고 화면을 다시 열어 확인 창(원본 예/아니오 팝업 모양)만 그린다. 그때는 본문과 하단 버튼을 만들지 않고
    rtc_ui_reset에 확인 버튼, rtc_ui_done에 취소 버튼의 번호를 담는다."""
    def place(x, y, ov='reg20'):
        return [f'position_set_x 1 {x}', f'position_set_y 1 {y}', f'overlay_set_position {ov} 1']

    def text(q, x, y, flags=TF_LEFT, sz=None, c=None):
        return [f'create_text_overlay reg20 {Q[q]} {flags}', *place(x, y), *(U.size(sz) if sz else []), *(U.color(c) if c is not None else [])]
    plain = ['val_or rtc_fl 8', 'val_sub rtc_fl 8']       # 평소 상태로(확인 깃발을 지운다)
    body = [*OPT.settings(sys.modules[__name__], mesh, place, text),
            # 하단 바: 되돌리는 버튼 왼쪽(붉은 글자), 안내 가운데, 완료 오른쪽
            f'create_game_button_overlay rtc_ui_reset {Q["reset"]}', *place(160, 24, 'rtc_ui_reset'), *U.color(U.RED, 'rtc_ui_reset'),
            *text('esc', 500, 34, TF_CENTER, sz=800, c=U.MUTED),
            f'create_game_button_overlay rtc_ui_done {Q["done"]}', *place(840, 24, 'rtc_ui_done'),
            # 부대 편성: 완료 바로 뒤에 만든다(번호 = rtc_ui_done + 1). 게임을 불러오지 않은 시작 메뉴에는 부대가 없다
            *iff('party_is_active p_main_party', f'create_game_button_overlay :l87 {Q["f_open"]}', *place(330, 24, ':l87'))]
    x, y, w, h = U.POPUP
    bw, bh = U.POPUP_BTN

    def long_button(q, by, var):
        return [*U.image_button(mesh, place, 500 - bw // 2, by, bw, bh), f'assign {var} reg20', *text(q, 500, by + bh // 2 - 13, TF_CENTER, sz=900)]
    ask = [f'overlay_set_alpha {U.FOOT_L} 0', f'create_mesh_overlay reg20 {mesh["mesh_oso_popup"]}',
           f'position_set_x 1 {w * 1000 // 693}', f'position_set_y 1 {h * 1000 // 436}', 'overlay_set_size reg20 1', *place(x, y),
           *text('ask', 500, U.POPUP_TEXT_Y, TF_CENTER, sz=900),
           *long_button('ok', U.POPUP_OK_Y, 'rtc_ui_reset'), *long_button('cancel', U.POPUP_CANCEL_Y, 'rtc_ui_done')]
    load = ['presentation_set_duration 999999', 'set_fixed_point_multiplier 1000', 'call_script rtc_key_names',
            *U.frame(mesh, place, 'command', foot=True), *text('title', 500, 690, TF_CENTER | TF_OUTLINE),
            'store_and :l88 rtc_fl 8', 'try_begin', 'eq :l88 0', *body, ELSE, *ask, 'end_try']
    run = [*iff('key_clicked 1', 'store_and :l0 rtc_fl 8', 'try_begin', 'gt :l0 0', *plain, f'start_presentation {SET}', ELSE, f'start_presentation {MODOPT}', 'end_try')]
    ev = ['store_trigger_param_1 :l0', 'store_trigger_param_2 :l1', 'store_and :l2 rtc_fl 8',
          # 확인 창: 확인·취소 밖의 번호는 다루지 않는다(체크 상자 변수에 지난 화면의 번호가 남아 있다)
          'try_begin', 'gt :l2 0',
          'try_begin', 'eq :l0 rtc_ui_reset', *OPT.reset(sys.modules[__name__]), *plain, f'start_presentation {SET}',
          ELSE, 'eq :l0 rtc_ui_done', *plain, f'start_presentation {SET}', 'end_try',
          ELSE, 'eq :l0 rtc_ui_reset', 'val_or rtc_fl 8', f'start_presentation {SET}',
          ELSE, 'eq :l0 rtc_ui_done', f'start_presentation {MODOPT}',
          ELSE, 'store_sub :l3 :l0 1', 'eq :l3 rtc_ui_done', 'party_is_active p_main_party', 'call_script rtc_fo_open 1', f'start_presentation {FO.SCREEN}', ELSE, *OPT.change(sys.modules[__name__]), 'end_try']
    return load, run, ev


def dep_start():
    """전투 시작 트리거 끝: 전투 직전 메뉴에서 고른 것(rtc_dreq)을 이 전투에 옮기고 지운다. 메뉴를 거치지 않은 전투(공성 등)는 아무것도 하지 않는다.
    Immersive 계획을 골랐으면 플레이어 슬롯 202의 계획 번호를 rtc_ipl에 두고 대형 0~3의 풀림·줄 번호·명령 줌 슬롯을 비운다.
    배치를 골랐으면 rtc_dep = 1, 슬롯 202 = 0(원본 Immersive 트리거가 배치 중에 다시 옮기지 않게. 계획은 배치에 들어갈 때 한 번 적용).
    계획만 고른 전투는 원본 트리거(mst_lead_charge: 0.5초마다 6번·병사 생성 때 ip_deploy_apply, 명령 때 ip_deploy_release)가 처리한다."""
    rel, idx, gave = IP_SLOTS
    return ['assign rtc_ipl 0', 'assign rtc_ipf 0', 'assign rtc_dep 0',
            *iff('ge rtc_dreq 1', f'troop_get_slot rtc_ipl trp_player {IP_PLAN}',
                 *iff('gt rtc_ipl 0', *[f'troop_set_slot trp_player {b + k} 0' for b in (rel, idx, gave) for k in range(4)]),
                 *iff('eq rtc_dreq 2', 'eq rtc_on 1', 'assign rtc_dep 1', f'troop_set_slot trp_player {IP_PLAN} 0')),
            'assign rtc_dreq 0']


# 전투 템플릿에 붙이는 트리거: (머리, 조건, 결과)
TRIGGERS = [
    (('0.000000', '0.000000', '100000000.000000'), [], ['call_script rtc_cfg_load', 'assign rtc_on reg0', 'store_mul rtc_dr reg2 100', 'assign rtc_cam 0', 'assign rtc_ag -1', 'assign rtc_ride -1',
                                                                 'assign rtc_dec -1', 'assign rtc_fell 0', 'assign rtc_fix 0', 'assign rtc_spawn 0',
                                                                 'assign rtc_mark reg1', 'assign rtc_mdn 0', 'store_application_time rtc_vtl',
                                                                 *[f'assign rtc_{p}{k} 0' for k in range(9) for p in ('vm', 'vt', 'vf')],
                                                                 *[f'assign rtc_{p}{k} 0' for k in range(9) for p in ('rw', 'sl', 'pk')],
                                                                 'assign rtc_ldn 0', 'assign rtc_nofix 0', 'assign rtc_ofrm 0', 'assign rtc_mini 0', 'assign rtc_bh 0', 'assign rtc_fl 0', *iff('eq reg3 1', f'val_or rtc_fl {UN.FL_CARD}'),
                                                                 f'val_or rtc_fl {FO.FL_NEW}', *dep_start(), 'show_object_details_overlay 1']),   # 시작 때 한 번. 이름 상자: 켠 채 끝난 지난 전투가 꺼 둔 것을 되돌린다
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
    # 2026-12-06: 일제 사격. 자유 카메라 밖에서는 여기서 키를 읽고(안에서는 화면 run이 읽는다), 매 프레임 사격 시간을 센다
    (('0.000000', '0.000000', '0.000000'), ['eq rtc_on 1'], [*LAND.init(), *iff('!eq rtc_cam 1', 'ge :l95 0', *OPT.on('volley',':l95'), 'call_script rtc_volley_keys'), 'call_script rtc_volley_tick',
                                                              *iff('gt rtc_ofrm 0', 'val_sub rtc_ofrm 1')]),
    # 2026-12-06 배치 단계. 배치 중 HOLD_DT마다 모두 다시 붙잡고, 피해를 0으로
    ((HOLD_DT, '0.000000', '0.000000'), ['eq rtc_dep 2'], ['call_script rtc_dep_hold']),
    ((HIT_TRIGGER, '0.000000', '0.000000'), ['eq rtc_dep 2'], ['set_trigger_result 0']),
    # 배치를 고른 전투: DEP_WAIT 프레임 뒤 배치에 들어가고, 배치 중 자유 카메라 밖에서는 여기서 전투 시작 키를 읽는다(안에서는 화면 run이 읽는다)
    (('0.000000', '0.000000', '0.000000'), ['eq rtc_on 1', 'is_between rtc_dep 1 3'],
     ['try_begin', 'eq rtc_dep 1', 'val_add rtc_ipf 1', *iff(f'ge rtc_ipf {DEP_WAIT}', 'call_script rtc_dep_enter'),
      ELSE, '!eq rtc_cam 1', f'game_key_clicked {GK["go"]}', 'call_script rtc_dep_end', 'end_try']),
    # 2026-12-07: 원본 명령을 냈을 때(인자 1 = 명령 번호). 자유 카메라 중 대형·사격 명령이면 정지 덮기를 건너뛰고,
    # 줄 수·밀집·산개면(대형 버튼이 막 낸 것이 아니면) 고른 대형의 줄 수·간격을 바꾼다(배치 중이면 다시 세운다)
    ((ORDER_TRIGGER, '0.000000', '0.000000'), ['eq rtc_on 1'],
     ['store_trigger_param_1 :l0', 'call_script rtc_un_fix',      # 2026-12-14: 원본 키로 낸 명령도 나눈 병사를 병종의 대형으로 되돌린다
      *iff('or:eq :l0 12', 'or:eq :l0 13', 'eq :l0 17', 'store_trigger_param_2 :l3', *SP.ME, 'eq :l3 :l9',
           'agent_get_team :l2 :l9', *sel_mask(':l2', ':l4'), *OD.fire_state(':l4', ':l0')),
      # 2026-12-14: 플레이어가 원본 이동 명령을 냈으면(같은 명령을 다시 낸 것도) 고른 대형의 병종이 따로 받은 명령을 푼다. 명령이 바뀐 것은 rtc_kd_tick도 본다
      *iff('eq rtc_ofrm 0', '!eq rtc_dep 2', *KD.flag(KD.FL_KN), *[f'or:eq :l0 {o}' for o in MOVE_ORDERS[:-1]], f'eq :l0 {MOVE_ORDERS[-1]}',
           'store_trigger_param_2 :l3', 'get_player_agent_no :l1', 'ge :l1 0', 'eq :l3 :l1', 'agent_get_team :l2 :l1', *sel_mask(':l2', ':l4'), 'call_script rtc_kd_free :l4'),
      # 덮지 않는 명령이면 덮기를 건너뛰고, 그 밖의 원본 이동 명령이면 깃발(rtc_fl 비트 4)을 세운다: order_fix는 이 깃발이 있을 때만 덮는다
      *iff('eq rtc_cam 1', 'try_begin', *[f'or:eq :l0 {o}' for o in NOFIX_ORDERS[:-1]], f'eq :l0 {NOFIX_ORDERS[-1]}', f'assign rtc_nofix {ORDER_FIX + 2}',
           ELSE, 'eq rtc_ofrm 0', 'val_or rtc_fl 4', 'end_try'),
      *iff('eq rtc_ofrm 0', f'or:eq :l0 {ORD_CLOSER}', f'or:eq :l0 {ORD_SPREAD}', f'is_between :l0 {ORD_ROW1} {ORD_ROW1 + 5}',
           'get_player_agent_no :l1', 'ge :l1 0', 'agent_get_team :l2 :l1', 'call_script rtc_form_state :l2 :l0'),
      # 자유 카메라 밖의 원본 '제자리 정지': 붙잡은 대형의 명령도 같은 정지라 rtc_line_watch 0으로는 알 수 없어 여기서 고른 것을 푼다(스스로 낸 정지는 rtc_ofrm으로 빠진다)
      *iff(f'eq :l0 {ORD_STAND}', 'eq rtc_cam 0', 'eq rtc_ofrm 0', 'gt rtc_bh 0', '!eq rtc_dep 2', 'call_script rtc_line_watch 1')]),
    # 2026-12-07: 전투 중 끌기·배치로 붙잡아 둔 대형을 다음 이동 명령이 오면 풀어 준다(자유 카메라 안팎, 전장 지휘를 꺼도)
    (('0.000000', '0.000000', '0.000000'), ['gt rtc_bh 0', '!eq rtc_dep 2'], ['call_script rtc_line_watch 0']),
    # 2026-12-07 게임 확인 뒤: 붙잡은 줄 자리를 KEEP_DT마다 다시 준다(SLOT_TK 설명)
    # 2026-12-12: 이어서 그 대형에 새로 들어온 병사(증원)를 줄 뒤에 세운다
    ((KEEP_DT, '0.000000', '0.000000'), ['gt rtc_bh 0', '!eq rtc_dep 2'], [*line_keep(), 'call_script rtc_line_join']),
    # 2026-12-13: 명령 대기열. 자유 카메라 안팎에서 도착한 대형을 다음 명령으로 넘긴다
    ((Q_DT, '0.000000', '0.000000'), ['eq rtc_on 1', '!eq rtc_dep 2'], ['call_script rtc_q_tick']),
]
if PROBE:   # 진단판: 2초마다 붙잡은 묶음(rtc_bh)과 보병·기병 PoP 대형 종류를 찍는다(99 = 표시)
    TRIGGERS.append((('2.000000', '0.000000', '0.000000'), ['eq rtc_on 1'],
                     ['str_store_class_name 1 0', 'assign reg1 rtc_bh', f'store_mul reg2 {PF_TYPES[0]} 10', f'val_add reg2 {PF_TYPES[2]}',
                      f'display_message {Q["mk_lab"]}']))
TRIGGERS += FO.triggers(sys.modules[__name__])      # 2026-12-14: 저장 편성 배정(지키기보다 앞)
TRIGGERS += SP.triggers(sys.modules[__name__])      # 2026-12-14: 나눈 병사의 대형 지키기와 증원
TRIGGERS += KD.triggers(sys.modules[__name__])      # 2026-12-14: 병종이 따로 받은 명령 지키기, 병종 대기열, 전투 정보 숨기기
if UPROBE:
    TRIGGERS += PB.triggers(sys.modules[__name__])
TRIGGERS = [(h, c, SP.hold_after(s)) for h, c, s in TRIGGERS]
OFF_TRIGGER = 3                          # 이 트리거의 결과 끝에 미션마다 '처치 수 HUD 다시 열기'(원본 블록)를 붙인다


# ------------------------------------------------------------------ 조립
def controls_ini(custom=None, slots=None):
    """WSE2 module_controls.ini: CustomN[0] = 기본 키, [1] = 둘째 키, [i][0]·[i][1] = 보조 키(없음 -1). WSE2 SDK 틀과 같은 순서(이름 정렬).
    custom = 앞의 키 몇 개, slots = 적는 칸 수(이 단계의 이전 판이 설치한 파일을 알아보는 데 쓴다)."""
    keys = {i + 1: (c[2], c[3]) for i, c in enumerate(CUSTOM if custom is None else custom)}
    out = []
    for n in sorted(range(1, (CUSTOM_MAX if slots is None else slots) + 1), key=lambda n: f'Custom{n}'):
        a, b = keys.get(n, (-1, -1))
        out += [f'Custom{n}[0]={a}', f'Custom{n}[0][0]=-1', f'Custom{n}[0][1]=-1', f'Custom{n}[1]={b}', f'Custom{n}[1][0]=-1', f'Custom{n}[1][1]=-1']
    return '\n'.join(out) + '\n'


def ui_lines(spare=True):
    """조작 설정 화면의 이름(엔진 문자열 ui_custom_key_N, N = gk_custom_N). 끝은 쓰지 않는 20번 칸(spare=False면 뺀다: 2026-12-12 설치본의 19줄을 알아보는 데 쓴다)."""
    return [f'ui_custom_key_{i + 1}|{c[1]}' for i, c in enumerate(CUSTOM)] + ([f'ui_custom_key_{OLD_SLOTS}|{SPARE_NAME}'] if spare else [])


# 이 단계의 이전 판이 설치한 키 수(앞부분이 같고 끝에만 더했다): 2026-12-05 12개, 2026-12-06 18개
OLD_KEYS = (12, 18)
# 2026-12-12까지 설치한 19개 이름(옛 설치본의 이름표 줄을 알아보는 데만 쓴다. 그 앞 판의 12·18줄은 이 앞부분과 같다)
OLD_NAMES = ['전장 지휘: 켜기와 끄기', '전장 지휘: 앞으로', '전장 지휘: 뒤로', '전장 지휘: 왼쪽으로', '전장 지휘: 오른쪽으로', '전장 지휘: 왼쪽으로 돌기',
             '전장 지휘: 오른쪽으로 돌기', '전장 지휘: 높이 올리기', '전장 지휘: 높이 내리기', '전장 지휘: 빠르게', '전장 지휘: 돌격', '전장 지휘: 그 자리에 정지',
             '전장 지휘: 이동 속도 올리기', '전장 지휘: 이동 속도 내리기', '전장 지휘: 처음 이동 속도', '전장 지휘: 수동 일제 사격 켜고 끄기', '전장 지휘: 일제 사격 발사',
             '전장 지휘: 자동 일제 사격 켜고 끄기', '전장 지휘: 배치 끝내고 전투 시작']


def old_ui_lines(n):
    return [f'ui_custom_key_{i + 1}|{t}' for i, t in enumerate(OLD_NAMES[:n])]


def ui_src(src, lang):
    """입력 ui.csv에서 이 단계가 끝에 붙인 이름표 줄(설치본에서 온 것)을 떼어 낸 원문과 줄바꿈. 다른 ui_custom_key_ 줄이 있으면 PortError."""
    t = open(os.path.join(src, 'languages', lang, 'ui.csv'), encoding='utf-8', newline='').read()
    nl = CRLF if CRLF in t else LF
    if not t.endswith(nl):
        t += nl
    for lines in (ui_lines(), ui_lines(spare=False), old_ui_lines(len(OLD_NAMES)), *[old_ui_lines(n) for n in OLD_KEYS]):
        tail = ''.join(f'{line}{nl}' for line in lines)
        if t.endswith(tail):
            t = t[:-len(tail)]
            break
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


def mini_map_ops(src, N):
    """PoP 작은 지도(prsnt_mini_map) 불러오기에서 지도 부분을 기호 줄로 떼어 온다: 맨 바깥 try 안, 처치 수 블록(presentation_set_duration로 시작하는 try) 앞까지.
    판(g_battle_map_plane)·병사 점(pf_update_order_panel_map)·명령 깃발을 만들고, 화면을 열거나 닫는 연산이 없어야 한다."""
    L = pf.raw_lines(os.path.join(src, 'presentations.txt'))
    i = [k for k, x in enumerate(L) if x.split()[:1] == [MINI]]
    if len(i) != 1:
        raise PortError(f'{MINI} {len(i)}개')
    i = i[0]
    kinds = dict(KINDS)
    loads = [ln.split() for ln in L[i + 1:i + 1 + int(L[i].split()[3])] if float(ln.split()[0]) == -60.0]
    if len(loads) != 1:
        raise PortError(f'{MINI} 불러오기 트리거 {len(loads)}개')
    ops, _ = parse_block(loads[0], 1)
    S = [sym(o, N, kinds) for o in ops]
    cut = [k for k in range(1, len(S) - 1) if S[k] == 'try_begin' and S[k + 1] == 'presentation_set_duration 999999']
    if S[:1] != ['try_begin'] or len(cut) != 1:
        raise PortError(f'{MINI} 불러오기 구조가 예상과 다르다')
    out = S[1:cut[0]]
    need = ['create_mesh_overlay g_battle_map_plane', *[f'call_script {s_}' for s_ in MINI_SCRIPTS], 'agent_set_slot :l0 10 0']
    miss = [w for w in need if not any(x.startswith(w) for x in out)]
    bad = [x for x in out if x.split()[0].lstrip('!').replace('or:', '') in ('start_presentation', 'presentation_set_duration')]
    if miss or bad:
        raise PortError(f'{MINI} 지도 부분이 예상과 다르다: 없음 {miss}, 화면 연산 {bad[:3]}')
    depth = 0
    for x in out:
        n_ = x.split()[0].lstrip('!').replace('or:', '')
        depth += n_.startswith('try_') and n_ != 'else_try_begin'
        depth -= n_ == 'end_try'
        if depth < 0:
            raise PortError(f'{MINI} 지도 부분의 try 블록이 맞지 않는다')
    if depth:
        raise PortError(f'{MINI} 지도 부분의 try 블록이 맞지 않는다')
    return out


def build(src, out):
    so, oo = os.path.normcase(os.path.abspath(src)), os.path.normcase(os.path.abspath(out))
    if oo == so or oo.startswith(so + os.sep) or os.sep + 'modules' + os.sep in oo + os.sep:
        raise PortError(f'출력 폴더가 입력 안이거나 게임 Modules 아래다: {out}')
    N = load_names(src)
    if 'rtc_cam' in N['var'] or CAM in N['prsnt']:
        raise PortError('이미 전장 지휘가 적용된 입력이다')
    # 체인은 설치본의 module_controls*.ini를 입력에 넣지 않는다(chain.drop_installed). 설치본 폴더를 그대로 입력으로 준 경우에만 여기 걸린다:
    # 이 단계가 전에 설치한 것과 똑같은 내용이면 받아서 다시 만들고, 다르면 멈춘다
    for f in ('module_controls.ini', CONTROLS):
        q = os.path.join(src, f)
        if os.path.exists(q) and not (f == CONTROLS and open(q, 'rb').read() in [c.replace(LF, CRLF).encode('ascii')
                                                                                    for c in (controls_ini(), *[controls_ini(CUSTOM[:n], OLD_SLOTS) for n in (len(CUSTOM), *OLD_KEYS)])]):
            if f == CONTROLS:
                raise PortError(f'입력에 {f}가 있는데 이 단계가 만드는 판(키 {len(CUSTOM)}개, {OLD_SLOTS}칸이던 옛 판의 {"·".join(str(n) for n in (len(CUSTOM), *reversed(OLD_KEYS)))}개)과 다르다. 입력 폴더에서 그 파일을 빼고 다시 돌릴 것')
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
    if BASE + len(VARS) > VAR_END:
        raise PortError(f'전장 지휘 변수가 {BASE + len(VARS)}번까지 간다: 외교 변수 자리({VAR_END}번부터)와 겹친다')
    for v in ('deathcam_on', 'deathcam_death_pos_x', 'deathcam_total_rotx', 'g_option_formations', *[f'g_formation_group{k}_selected' for k in range(9)],
              MINI_ON, 'g_battle_map_width', 'g_battle_map_height', *PF_TYPES, SP.BELFRY):
        if v not in N['var']:
            raise PortError(f'원본 변수 없음: {v}')
    for s in ('team_give_order_from_order_panel', 'formation_end', 'ip_deploy_apply', 'ip_deploy_tiers', *MINI_SCRIPTS):
        if s not in N['script']:
            raise PortError(f'원본 스크립트 없음: {s}')
    for m_ in (PREBATTLE, PLANMENU, FO.CAMP_MENU, 'menu_battle_debrief', 'menu_camp', *[e[0] for e in ENCOUNTER]):
        if m_ not in N['menu']:
            raise PortError(f'원본 메뉴 없음: {m_}')
    bad = [t for k, t in TEXTS + [(c[0], c[1]) for c in CUSTOM] + [('', SPARE_NAME)] + [(o[0], o[2]) for o in NEW_OPTS] + [PLAN_OPT, (FO.CAMP_OPT, FO.CAMP_TEXT)] if not t.startswith('{!}') and not font_ok(t)]
    if bad:
        raise PortError(f'글꼴에 없는 문자: {bad}')
    os.makedirs(out, exist_ok=True)
    for f in os.listdir(src):
        if f.endswith('.txt'):
            shutil.copyfile(os.path.join(src, f), os.path.join(out, f))
    ui_icons.write(src, out, UN.ICONS, 'ic_rtc', ('sheet7.jpg',), 4, 4)      # 부대 카드의 병과 그림: meshes.txt 끝, Resource/ic_rtc.brf, Textures/ic_rtc.dds, module.ini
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
    mesh = {n: k for k, n in enumerate(x.split()[0] for x in read_lines(path('meshes.txt')) if x.startswith('mesh_'))}
    if not MK.ANCHOR + 9 <= Z_DIST <= Z_STAMP < FO.FB:
        raise PortError('전장 줌 슬롯 충돌')
    if UN.S_LS + UN.ROWS > MK.CAP or MK.RECTS + 3 * (18 + Q_SETS) > MK.ANCHOR or MK.ANCHOR + 9 > FO.FB or not (FO.FB + FO.FW * FO.FMAX <= OPT.START <= max(OPT.SLOT.values()) < LAND.INIT < LAND.BASE < LAND.BASE + LAND.SIZE <= MK.POOL):
        raise PortError('전장 표식 슬롯 충돌')
    mini_ops = MK.mini_load(sys.modules[__name__], mini_map_ops(src, N), mesh)

    def qs(L):
        if int(L[0]) != len(N['qstr']):
            raise PortError('quick_strings.txt 개수')
        L[0] = L[0].replace(L[0].strip(), str(len(N['qstr']) + len(TEXTS)))
        return L + [f'{Q[k]} {txt(v)}' for k, v in TEXTS]

    def scr(L):
        if int(L[1]) != len(N['script']):
            raise PortError('scripts.txt 개수')
        bodies = scripts(map_ops, mini_ops)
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
        for n, want in SP.GUARD_SCRIPTS.items():      # 원본이 대형을 바꾸는 줄: 우리가 대형을 정한 병사는 건너뛴다
            h = [k for k, x in enumerate(L) if x.split()[:1] == [n]]
            if len(h) != 1:
                raise PortError(f'{n} {len(h)}개')
            t = L[h[0] + 1].split()
            ops, e = parse_block(t, 0)
            ops, got = SP.guard(ops, [sym(o, N, kinds) for o in ops], asm, SLOT_DIV)
            if e != len(t) or got != want:
                raise PortError(f'{n}: 대형 가드 {got}/{want}')
            L[h[0] + 1] = ' ' + ' '.join(block_tokens(ops)) + ' '
        # 도보 사수 AI: 우리가 줄 자리에 붙잡은 병사는 건너뛴다. 붙잡은 대형은 제자리 정지라 원래 걸리지 않지만, 병종만 따로 세운 병사의 대형은 고수·돌격일 수 있다
        h = [k for k, x in enumerate(L) if x.split()[:1] == [SHOOTER]]
        if len(h) != 1:
            raise PortError(f'{SHOOTER} {len(h)}개')
        t = L[h[0] + 1].split()
        ops, e = parse_block(t, 0)
        ss = [sym(o, N, kinds) for o in ops]
        if e != len(t) or ss[5:8] != ['try_begin', f'agent_slot_eq :l0 {SLOT_ROUT} 0', 'agent_get_horse :l1 :l0'] or ss[1] != 'try_for_agents :l0':
            raise PortError(f'{SHOOTER} 구조가 예상과 다르다')
        L[h[0] + 1] = ' ' + ' '.join(block_tokens(ops[:7] + asm([f'agent_slot_eq :l0 {SLOT_TK} 0'], SHOOTER) + ops[7:])) + ' '
        for n in NAMES:
            L += [f'{n} -1', ' ' + blk(bodies[n], n) + ' ']
        L[1] = L[1].replace(L[1].strip(), str(len(N['script']) + len(NAMES)))
        return L

    def pres(L):
        if int(L[1]) != len(N['prsnt']):
            raise PortError('presentations.txt 개수')
        for x in ('mesh_oso_popup', 'mesh_oso_button', 'mesh_oso_button_down', 'mesh_oso_row_s', 'mesh_oso_row_s_down'):      # 설정 화면의 확인 창, 부대 편성의 목록 줄
            if x not in mesh:
                raise PortError(f'원본 메시 없음: {x}')
        L[1] = L[1].replace(L[1].strip(), str(len(N['prsnt']) + len(SCREENS)))
        for nm, (ld, rn, ev), head in ((CAM, cam_screen(mesh), f'{CAM} 0 0 3'), (SET, settings_screen(mesh), f'{SET} 0 {mesh["mesh_load_window"]} 3'),
                                (FO.SCREEN, FO.screen(sys.modules[__name__], mesh), f'{FO.SCREEN} 0 {mesh["mesh_load_window"]} 3')):
            L = L + ['', head, *[f'{iv}  {blk(SP.hold_after(o), nm)} ' for iv, o in zip(('-60.000000', '-61.000000', '-62.000000'), (ld, rn, ev))]]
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
                ops = ops[:2] + asm(iff('eq :l0 rtc_ui_open', 'assign rtc_ui_dr 0', 'val_or rtc_fl 8', 'val_sub rtc_fl 8', f'start_presentation {SET}'), 'mod options event') + ops[2:]
            else:
                continue
            L[k] = f'{t[0]}  ' + ' '.join(block_tokens(ops)) + ' '
            nh += 1
        if nh != 2:
            raise PortError(f'{MODOPT} 훅 위치 {nh}/2')
        return L

    hud_ix = {N['prsnt'].index(p): p for p in HUD}
    guarded, spawn_guarded, tactic_guarded, split_guarded = {}, {}, {}, {}
    kinds = dict(KINDS)

    def msts(L):
        for m in TARGETS:
            if not any(x.split()[:1] == [m] for x in L):
                raise PortError(f'전투 템플릿 없음: {m}')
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
            kc, wraps, dc = [], [], False
            for k in range(c + 1, c + 1 + nt):
                t = L[k].split()
                cond, e = parse_block(t, 3)
                cons, e2 = parse_block(t, e)
                if e2 != len(t):
                    raise PortError(f'{m}: 트리거 구조가 예상과 다르다')
                if hud_blocks(cond, hud_ix):
                    raise PortError(f'{m}: 조건에서 HUD를 연다')
                dc = dc or ('eq deathcam_on 1' in [sym(o, N, kinds) for o in cond] and any(sym(o, N, kinds).startswith('mission_cam_set_position') for o in cons))
                cons1, ns = SP.guard(cons, [sym(o, N, kinds) for o in cons], asm, SLOT_DIV)
                if ns:
                    split_guarded[m] = split_guarded.get(m, 0) + ns
                cons2, got = hud_guard(cons1, hud_ix, asm)
                if got:
                    wraps += [nm for _, nm in got]
                    kc += [b for b, nm in got if KILLCOUNT in nm]
                cond2 = cond
                if DECOY and t[0] == SPAWN_TRIGGER and any(sym(o, N, kinds).startswith(SPAWN_PARTY) for o in cons):
                    if got:
                        raise PortError(f'{m}: 생성 트리거가 HUD를 연다')
                    cond2 = asm(['!eq rtc_spawn 1'], 'spawn guard') + cond
                    spawn_guarded.setdefault(m, []).append(k - c - 1)
                if any(tactic_call(sym(o, N, kinds)) for o in cond + cons):
                    cond2 = asm(DEP_GUARD, 'dep guard') + cond2
                    tactic_guarded.setdefault(m, []).append(k - c - 1)
                if got or ns or cond2 is not cond:
                    L[k] = ' '.join(t[:3]) + '  ' + ' '.join(block_tokens(cond2)) + '  ' + ' '.join(block_tokens(cons2)) + ' '
            if len(kc) != 1:
                raise PortError(f'{m}: 처치 수 HUD 여는 블록 {len(kc)}개')
            if dc != (m in DC_TEMPLATES):
                raise PortError(f'{m}: PoP 사망 카메라 트리거 유무가 예상과 다르다')
            guarded[m] = wraps
            # 끈 뒤(F10을 뗄 때) 원본 HUD가 하나도 없고 명령 지도도 없으면 처치 수 HUD를 원본 옵션대로 다시 연다(원본 트리거는 한 번만 돈다)
            again = asm(['try_begin', f'!is_presentation_active {BATTLE}', *[f'!is_presentation_active {p}' for p in HUD[:3]]], 'mst cons') + kc[0] + asm(['end_try'], 'mst cons')
            nodc = [] if m in DC_TEMPLATES else asm(['val_or rtc_fl 2'], 'mst cons')      # 시작 트리거 끝: 이 템플릿에는 PoP 사망 카메라가 없다
            new = [' '.join(h) + '  ' + blk(c_, 'mst cond') + '  ' + ' '.join(block_tokens(asm(s_, 'mst cons') + (again if i_ == OFF_TRIGGER else nodc if i_ == 0 else []))) + ' '
                   for i_, (h, c_, s_) in enumerate(TRIGGERS)]
            L[c] = L[c].replace(L[c].strip(), str(nt + len(new)))
            L[c + 1 + nt:c + 1 + nt] = new
        for what, got, want in (('생성 가드', spawn_guarded, SPAWN_GUARD_N if DECOY else {}), ('전술 가드', tactic_guarded, TACTIC_GUARD_N)):
            got = {m: len(v) for m, v in got.items()}
            if got != want:
                raise PortError(f'{what} 수가 다르다: {got}, 예상 {want}')
        if split_guarded != SP.GUARD_N:
            raise PortError(f'대형 가드 수가 다르다: {split_guarded}, 예상 {SP.GUARD_N}')
        return L

    def menus(L):
        """들판 전투를 여는 두 선택지 끝을 전투 직전 메뉴로 돌리고(전장 지휘가 켜져 있을 때), 전투 직전 메뉴에 배치 선택지와 계획 고치기를 더한다."""
        at = {x.split()[0]: k for k, x in enumerate(L) if x.startswith('menu_')}
        S = lambda ops: [sym(o, N, kinds) for o in ops]  # noqa: E731

        def read(m):
            k = at[m]
            t, u = L[k].split(), L[k + 1].split()
            init, e = parse_block(t, 4)
            if e + 1 != len(t):
                raise PortError(f'{m} 메뉴 줄 구조가 예상과 다르다')
            opts, j = [], 0
            for _ in range(int(t[e])):
                cond, j2 = parse_block(u, j + 1)
                cons, j3 = parse_block(u, j2 + 1)
                opts.append([u[j], cond, u[j2], cons, u[j3]])
                j = j3 + 1
            if j != len(u):
                raise PortError(f'{m} 선택지 줄 구조가 예상과 다르다')
            return k, t[:4], init, opts

        def write(k, head, init, opts):
            L[k] = ' '.join(head + block_tokens(init) + [str(len(opts))])
            L[k + 1] = ' ' + '  '.join(' '.join([o[0], *block_tokens(o[1]), o[2], *block_tokens(o[3]), o[4]]) for o in opts) + ' '

        def opt(oid, cond, text, cons):
            return [oid, asm(cond, oid), txt('{!}' + text), asm(cons, oid), '.']

        for m, oid, guard in ENCOUNTER:
            k, head, init, opts = read(m)
            hit = [o for o in opts if o[0] == oid]
            if len(hit) != 1:
                raise PortError(f'{m}.{oid} {len(hit)}개')
            ss = S(hit[0][3])
            if ss[-2:] != LAUNCH or ss[-3] != f'assign g_next_menu {m}' or any(x.split()[0] in ('jump_to_menu', 'change_screen_mission') for x in ss[:-2]):
                raise PortError(f'{m}.{oid} 끝이 예상과 다르다')
            hit[0][3] = hit[0][3][:-2] + asm(['assign rtc_dreq 0', 'call_script rtc_cfg_load',
                                              'try_begin', 'eq reg0 1', *guard, f'jump_to_menu {PREBATTLE}', ELSE, *LAUNCH, 'end_try'], oid)
            write(k, head, init, opts)
        k, head, init, opts = read(PREBATTLE)
        if [o[0] for o in opts] != PB_OPTS:
            raise PortError(f'{PREBATTLE} 선택지가 예상과 다르다: {[o[0] for o in opts]}')
        for n, o in enumerate(opts):
            ss = S(o[3])
            if ss != [f'troop_set_slot trp_player {IP_PLAN} {n}', *LAUNCH] or S(o[1]) != ([f'troop_slot_ge trp_player {IP_TIERS} {n}'] if n else []):
                raise PortError(f'{PREBATTLE}.{o[0]} 구조가 예상과 다르다')
            o[3] = asm(['assign rtc_dreq 1'], o[0]) + o[3]
        for oid, n, text in NEW_OPTS:
            opts.append(opt(oid, ['call_script rtc_cfg_load', 'eq reg0 1', 'eq reg4 1'] +
                            ([f'troop_slot_ge trp_player {IP_TIERS} {n}'] if n else []), text,
                            [f'troop_set_slot trp_player {IP_PLAN} {n}', 'assign rtc_dreq 2', *LAUNCH]))
        opts.append(opt(PLAN_OPT[0], [f'troop_slot_ge trp_player {IP_TIERS} 1'], PLAN_OPT[1], ['assign rtc_pbk 1', f'jump_to_menu {PLANMENU}']))
        write(k, head, init, opts)
        # 계획 고치기를 끝내면(완료) 전투 직전 메뉴에서 왔으면 그리로, 아니면 원본대로 야영 메뉴로
        k, head, init, opts = read(PLANMENU)
        hit = [o for o in opts if o[0] == PLAN_DONE]
        if len(hit) != 1 or S(hit[0][3]) != ['jump_to_menu menu_camp'] or hit[0][1]:
            raise PortError(f'{PLANMENU}.{PLAN_DONE} 구조가 예상과 다르다')
        hit[0][3] = asm(['try_begin', 'eq rtc_pbk 1', 'assign rtc_pbk 0', f'jump_to_menu {PREBATTLE}', ELSE, 'jump_to_menu menu_camp', 'end_try'], PLAN_DONE)
        write(k, head, init, opts)
        # 야영 → 행동: 부대 편성(21단계가 '모드 기능' 메뉴로 옮긴다)
        k, head, init, opts = read(FO.CAMP_MENU)
        ids = [o[0] for o in opts]
        if ids.count(FO.CAMP_AFTER) != 1:
            raise PortError(f'{FO.CAMP_MENU}에 {FO.CAMP_AFTER}가 하나가 아니다')
        opts.insert(ids.index(FO.CAMP_AFTER) + 1, opt(FO.CAMP_OPT, [], FO.CAMP_TEXT, ['call_script rtc_fo_open 0', f'start_presentation {FO.SCREEN}']))
        write(k, head, init, opts)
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
    edit('menus.txt', menus)
    return dict(menus=[e[0] for e in ENCOUNTER] + [PREBATTLE, PLANMENU, FO.CAMP_MENU], vars=len(pads) + len(VARS), scripts=len(NAMES), texts=len(TEXTS), screens=SCREENS, targets=TARGETS, map_ops=len(map_ops), hud=guarded, controls=len(CUSTOM), spawn=spawn_guarded, tactics=tactic_guarded, troops=[DECOY_TRP] if DECOY else [], split=split_guarded)


def main():
    a = argparse.ArgumentParser()
    a.add_argument('src')
    a.add_argument('out')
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
