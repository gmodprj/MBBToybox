"""전장 지휘(RTC, RTS식 카메라와 명령) 생성기(빌드 19단계, docs/rtc/). 18단계(DFES) 뒤 모듈의 txt에 붙인다.

사용: py -I -X utf8 rtc_patch.py <입력 모듈> <출력 폴더>

전투 중 F10으로 자유 카메라를 켜고, 카메라를 움직이며 숫자 키로 대형을 고르고, 지면을 왼쪽 클릭해 그 자리로 보낸다.
- 목록 끝에만 더한다: 스크립트, 빠른 문자열, 화면 2(prsnt_rtc_cam·prsnt_rtc_settings), 변수(base 2800). 병종·메뉴·단순 트리거는 더하지 않는다.
- 전투 템플릿 TARGETS의 트리거 목록 끝에 트리거 4개(시작 때 설정 읽기, F10 켜기, 원본 명령 지도를 닫은 뒤 이어 가기, 끈 뒤 F10을 떼면 다시 켤 수 있게).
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
from pf_hooks import assemble, sym, blocks_from  # noqa: E402
import port_features as pf  # noqa: E402
import oso_ui as U  # noqa: E402

BASE = 2800
VARS = ['rtc_on', 'rtc_cam', 'rtc_yaw', 'rtc_pitch', 'rtc_mx', 'rtc_my', 'rtc_t', 'rtc_dc', 'rtc_hint', 'rtc_selm',
        'rtc_ui_open', 'rtc_ui_cb', 'rtc_ui_done', 'rtc_t0']
CAM, SET, MODOPT, BATTLE = 'prsnt_rtc_cam', 'prsnt_rtc_settings', 'prsnt_mod_options', 'prsnt_battle'
SCREENS = [CAM, SET]
# 전투 템플릿(들판, 마을 습격·방어, 공성 3종과 성 안, 은신처). 대결·연습·마을 안 싸움·멀티플레이는 넣지 않는다
TARGETS = ['mst_lead_charge', 'mst_village_attack_bandits', 'mst_village_raid', 'mst_besiege_inner_battle_castle',
           'mst_besiege_inner_battle_town_center', 'mst_castle_attack_walls_defenders_sally', 'mst_castle_attack_walls_belfry',
           'mst_castle_attack_walls_ladder', 'mst_bandit_lair']
OPEN_BUTTON = (140, 680)            # 모드 옵션 왼쪽 위(오른쪽 위 '기사단 요새' 860, 680의 맞은편)

# 키 번호(DirectInput, header_triggers)
K_F10, K_W, K_S, K_A, K_D, K_Q, K_E, K_R, K_F, K_G, K_X = 0x44, 0x11, 0x1F, 0x1E, 0x20, 0x10, 0x12, 0x13, 0x21, 0x22, 0x2D
K_LSHIFT, K_RSHIFT, K_LCTRL, K_RCTRL = 0x2A, 0x36, 0x1D, 0x9D
K_LMB, K_RMB, K_WUP, K_WDN = 0xE0, 0xE1, 0xEE, 0xEF
K_DIGIT = [0x02 + k for k in range(9)]   # 1~9 → 대형 0~8
K_ZERO = 0x0B                             # 0 → 전체(grc_everyone 9)
ORD_CHARGE, ORD_STAND = 2, 11            # mordr_charge, mordr_stand_ground

# 카메라 수치(고정 소수 100 = cm, 각도는 도 x 100)
PITCH0, RAISE0 = -3500, 800              # 켤 때 내려다보는 각도, 올리는 높이
PITCH_LO, PITCH_HI = -8900, 1000         # 고개 숙임·듦 한계
MIN_H, MAX_H = 150, 15000                # 지면 위 높이 범위
SPEED0, SPEED_H, FAST = 800, 3, 3        # 초당 cm = SPEED0 + 높이 x SPEED_H / 2, Shift면 x FAST
YAW_KEY = 9                              # Q·E: ms마다 도 x 100(초당 90도)
DRAG_YAW, DRAG_PITCH = 18, 12            # 오른쪽 끌기: 화면 1000 단위당 180도, 120도
EDGE = 3                                 # 화면 가장자리 이동 폭(1000 x 750 좌표)
ARM_MS = 300                             # 켠 뒤 이 시간(실제 ms) 안에는 F10으로 끄지 않는다
RAY_STEP, RAY_N, RAY_MAX, RAY_BISECT = 200, 500, 100000, 8   # 지면 찾기: 2 m씩 1 km까지, 뒤에 반으로 나누기 8번
# 위치 레지스터: 50 원하는 카메라 위치, 51 카메라(회전 포함), 52 마우스, 53 이동 계산, 54 지면, 55·56 장면 경계,
# 57 지면 찾기 결과, 58·59 마우스 광선, 60 지면 비교. 원본 지도 이동 연산은 1·3·60을 쓴다(3 = 목표)
P_WANT, P_CAM, P_MOUSE, P_MOVE, P_GROUND, P_BMIN, P_BMAX, P_HIT, P_R0, P_R1, P_CMP = 50, 51, 52, 53, 54, 55, 56, 57, 58, 59, 61

TF_CENTER, TF_LEFT, TF_OUTLINE = U.TF_CENTER, U.TF_LEFT, U.TF_OUTLINE

KEY_LINES = [
    ('k1', 'F10: 자유 카메라 켜기와 끄기'),
    ('k2', 'W A S D: 이동 (Shift를 누르면 빠르게, 마우스를 화면 가장자리에 대도 이동)'),
    ('k3', 'Q E: 좌우로 돌기,  오른쪽 버튼을 누른 채 끌기: 시점 돌리기'),
    ('k4', '마우스 휠, R F: 높이'),
    ('k5', '숫자 1~9: 대형 고르기 (Ctrl을 누르면 더하기),  0: 전체'),
    ('k6', '왼쪽 클릭: 고른 대형이 그 지면으로 가서 고수'),
    ('k7', 'G: 돌격,  X: 그 자리에 정지'),
]
TEXTS = [
    ('open', '전장 지휘'),
    ('title', '전장 지휘'),
    ('on', '전장 지휘 사용 (전투 중 F10)'),
    ('on_note', '끄면 전투에 아무것도 더하지 않습니다. 이 설정은 모든 세이브에 함께 적용됩니다.'),
    ('keys', '전투 중 조작'),
    *KEY_LINES,
    ('warn', '살아 있을 때 켜면 몸은 그 자리에 서 있습니다. 안전한 곳에서 쓰십시오.'),
    ('done', '완료'),
    ('h1', '전장 지휘   WASD 이동   Q E 회전   휠 R F 높이   오른쪽 끌기 시점   Shift 빠르게'),
    ('h2', '1~9 대형 고르기 (Ctrl 더하기)   0 전체   왼쪽 클릭 이동   G 돌격   X 정지   F10 끝내기'),
    ('sel', '고른 대형:'),
    ('cat', '{s1} {s2}'),
    ('sel0', '고른 대형: 없음'),
    ('alive', '{s1}      (몸은 그 자리에 서 있습니다)'),
    ('moved', '전장 지휘: 고른 대형을 그 자리로 보냈습니다.'),
    ('noground', '전장 지휘: 지면을 찾지 못했습니다.'),
    ('charge', '전장 지휘: 고른 대형 돌격'),
    ('stand', '전장 지휘: 고른 대형 그 자리에 정지'),
    ('cfg', '{!}rtcconfig'),
    ('k_off', '{!}off'),
]
Q = {k: f'qstr_rtc_{k}' for k, _ in TEXTS}
ELSE = 'else_try_begin'
NAMES = ['rtc_cfg_load', 'rtc_cfg_save', 'rtc_cam_apply', 'rtc_cam_off', 'rtc_ground', 'rtc_sel_sync', 'rtc_move', 'rtc_hint_update']

# 원본 전투 지도의 지도 클릭 처리: 대형 0~8의 고수·위치 블록 9개 + PoP 대형 블록 1개
MAP_ANCHOR = ['try_begin', 'eq g_formation_group0_selected 1', 'team_give_order :l3 0 0', 'team_set_order_position :l3 0 3']
MAP_TAIL = ['try_begin', 'eq g_option_formations 1']
MAP_BLOCKS = 10


def iff(*body):
    return ['try_begin', *body, 'end_try']


# ------------------------------------------------------------------ 스크립트
def cam_apply():
    """P_WANT를 장면 경계·지면 높이 범위로 자르고, rtc_yaw·rtc_pitch로 돌려 카메라에 둔다."""
    return ['set_fixed_point_multiplier 100',
            f'get_scene_boundaries {P_BMIN} {P_BMAX}', f'position_get_x :l0 {P_BMIN}', f'position_get_y :l1 {P_BMIN}',
            f'position_get_x :l2 {P_BMAX}', f'position_get_y :l3 {P_BMAX}', 'val_add :l2 1', 'val_add :l3 1',
            f'position_get_x :l4 {P_WANT}', f'position_get_y :l5 {P_WANT}', 'val_clamp :l4 :l0 :l2', 'val_clamp :l5 :l1 :l3',
            f'position_set_x {P_WANT} :l4', f'position_set_y {P_WANT} :l5',
            f'copy_position {P_GROUND} {P_WANT}', f'position_set_z_to_ground_level {P_GROUND}', f'position_get_z :l6 {P_GROUND}',
            f'position_get_z :l7 {P_WANT}', f'store_add :l8 :l6 {MIN_H}', f'store_add :l9 :l6 {MAX_H + 1}', 'val_clamp :l7 :l8 :l9',
            f'position_set_z {P_WANT} :l7',
            f'init_position {P_CAM}', f'position_copy_origin {P_CAM} {P_WANT}', f'position_rotate_z_floating {P_CAM} rtc_yaw',
            f'position_rotate_x_floating {P_CAM} rtc_pitch', f'mission_cam_set_position {P_CAM}']


def cam_off():
    """자유 카메라를 끈다. 쓰러졌으면 PoP 사망 카메라(deathcam_on 1)에 넘기고, 아니면 원래 시점으로."""
    return ['assign rtc_cam -1',      # F10을 뗄 때까지 다시 켜지 않는다(같은 프레임에 전투 트리거가 다시 켜는 것을 막음)
            'try_begin', 'main_hero_fallen',
            *iff('eq rtc_dc 0', 'set_fixed_point_multiplier 10000', f'mission_cam_get_position {P_WANT}',     # 사망 카메라의 Home 위치(고정 소수 10000)
                 f'position_get_x deathcam_death_pos_x {P_WANT}', f'position_get_y deathcam_death_pos_y {P_WANT}', f'position_get_z deathcam_death_pos_z {P_WANT}'),
            'assign deathcam_on 1',
            ELSE, 'assign deathcam_on rtc_dc', 'mission_cam_set_mode 0', 'end_try']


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
    names = [x for k in range(9) for x in iff(f'class_is_listening_order :l0 {k}', f'str_store_class_name 2 {k}', f'str_store_string 1 {Q["cat"]}', 'val_add :l3 1')]
    return ['store_script_param_1 :l0', 'store_script_param_2 :l1', *mask,
            'try_begin', '!eq :l2 rtc_selm', 'assign rtc_selm :l2', f'str_store_string 1 {Q["sel"]}', 'assign :l3 0', *names,
            *iff('eq :l3 0', f'str_store_string 1 {Q["sel0"]}'), *iff('agent_is_alive :l1', f'str_store_string 1 {Q["alive"]}'),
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
    }


# ------------------------------------------------------------------ 화면
def cam_screen():
    """prsnt_rtc_cam: 자유 카메라 동안 떠 있는 화면(배경 없음, 입력을 받는다). 글자 세 줄만 그린다."""
    def line(q, y, sz=800):
        return [f'create_text_overlay reg20 {Q[q]} {TF_CENTER | TF_OUTLINE}', 'position_set_x 1 500', f'position_set_y 1 {y}', 'overlay_set_position reg20 1',
                f'position_set_x 1 {sz}', f'position_set_y 1 {sz}', 'overlay_set_size reg20 1']
    load = ['presentation_set_duration 999999', 'set_fixed_point_multiplier 100',
            'try_begin', 'eq rtc_cam 0',          # 처음 켤 때: 지금 시점에서 위로 올리고 내려다본다. 사망 카메라는 멈춘다(2)
            'assign rtc_cam 1', 'assign rtc_dc deathcam_on', 'assign deathcam_on 2', 'assign rtc_selm -1',
            f'mission_cam_get_position {P_WANT}', f'position_get_rotation_around_z rtc_yaw {P_WANT}', 'val_mul rtc_yaw 100', f'assign rtc_pitch {PITCH0}',
            f'position_move_z {P_WANT} {RAISE0} 1', 'mission_cam_set_mode 1 0 0',
            ELSE, f'mission_cam_get_position {P_WANT}', 'end_try',      # 원본 명령 지도를 닫고 이어 갈 때
            'call_script rtc_cam_apply',
            'set_fixed_point_multiplier 1000', f'mouse_get_position {P_MOUSE}', f'position_get_x rtc_mx {P_MOUSE}', f'position_get_y rtc_my {P_MOUSE}',
            'store_application_time rtc_t', 'assign rtc_t0 rtc_t',
            *line('h1', 64), *line('h2', 42), f'create_text_overlay rtc_hint {Q["sel0"]} {TF_CENTER | TF_OUTLINE}', 'position_set_x 1 500', 'position_set_y 1 20',
            'overlay_set_position rtc_hint 1', 'position_set_x 1 800', 'position_set_y 1 800', 'overlay_set_size rtc_hint 1', 'assign rtc_selm -1']
    either = lambda a, b: ['try_begin', f'or:key_is_down {a}', f'key_is_down {b}']  # noqa: E731
    move = ['assign :l7 0', 'assign :l8 0', 'assign :l9 0',                       # 오른쪽, 앞, 위
            *iff(f'key_is_down {K_W}', 'val_add :l8 1'), *iff(f'key_is_down {K_S}', 'val_sub :l8 1'),
            *iff(f'key_is_down {K_D}', 'val_add :l7 1'), *iff(f'key_is_down {K_A}', 'val_sub :l7 1'),
            *iff(f'!key_is_down {K_RMB}', *iff(f'!gt :l2 {EDGE}', 'val_sub :l7 1'), *iff(f'ge :l2 {1000 - EDGE}', 'val_add :l7 1'),
                 *iff(f'ge :l3 {750 - EDGE}', 'val_add :l8 1'), *iff(f'!gt :l3 {EDGE}', 'val_sub :l8 1')),
            'val_clamp :l7 -1 2', 'val_clamp :l8 -1 2',
            *iff(f'key_is_down {K_R}', 'val_add :l9 1'), *iff(f'key_is_down {K_F}', 'val_sub :l9 1'),
            f'mission_cam_get_position {P_WANT}', f'copy_position {P_GROUND} {P_WANT}', f'position_set_z_to_ground_level {P_GROUND}',
            f'position_get_z :l10 {P_WANT}', f'position_get_z :l11 {P_GROUND}', 'store_sub :l12 :l10 :l11', 'val_max :l12 0',
            f'store_mul :l13 :l12 {SPEED_H}', 'val_div :l13 2', f'val_add :l13 {SPEED0}', *either(K_LSHIFT, K_RSHIFT), f'val_mul :l13 {FAST}', 'end_try',
            'store_mul :l14 :l13 :l1', 'val_div :l14 1000',                       # 이번 프레임 거리(cm)
            f'init_position {P_MOVE}', f'position_copy_origin {P_MOVE} {P_WANT}', f'position_rotate_z_floating {P_MOVE} rtc_yaw',
            'store_mul :l15 :l7 :l14', f'position_move_x {P_MOVE} :l15', 'store_mul :l15 :l8 :l14', f'position_move_y {P_MOVE} :l15',
            'store_mul :l15 :l9 :l14', f'position_move_z {P_MOVE} :l15',
            *iff(f'key_clicked {K_WUP}', 'store_mul :l15 :l12 15', 'val_div :l15 100', 'val_add :l15 100', 'val_mul :l15 -1', f'position_move_z {P_MOVE} :l15'),
            *iff(f'key_clicked {K_WDN}', 'store_mul :l15 :l12 15', 'val_div :l15 100', 'val_add :l15 100', f'position_move_z {P_MOVE} :l15'),
            f'copy_position {P_WANT} {P_MOVE}', 'call_script rtc_cam_apply']
    turn = [*iff(f'key_is_down {K_RMB}', f'val_mul :l4 {DRAG_YAW}', 'val_sub rtc_yaw :l4', f'val_mul :l5 {DRAG_PITCH}', 'val_add rtc_pitch :l5'),
            f'store_mul :l6 :l1 {YAW_KEY}', *iff(f'key_is_down {K_Q}', 'val_add rtc_yaw :l6'), *iff(f'key_is_down {K_E}', 'val_sub rtc_yaw :l6'),
            *iff('gt rtc_yaw 36000', 'val_sub rtc_yaw 36000'), *iff('!ge rtc_yaw -36000', 'val_add rtc_yaw 36000'),
            f'val_clamp rtc_pitch {PITCH_LO} {PITCH_HI + 1}']
    pick = [x for k in range(9) for x in iff(f'key_clicked {K_DIGIT[k]}', *either(K_LCTRL, K_RCTRL), f'team_set_order_listener :l17 {k} 1',
                                             ELSE, 'team_set_order_listener :l17 -1', f'team_set_order_listener :l17 {k} 1', 'end_try')]
    pick += iff(f'key_clicked {K_ZERO}', 'team_set_order_listener :l17 9')
    orders = [*iff(f'key_clicked {K_LMB}', 'call_script rtc_ground',
                   'try_begin', 'eq reg0 1', f'copy_position 3 {P_HIT}', 'call_script rtc_move :l17', f'display_message {Q["moved"]}',
                   ELSE, f'display_message {Q["noground"]}', 'end_try'),
              *iff(f'key_clicked {K_G}', 'call_script rtc_sel_sync :l17', f'call_script team_give_order_from_order_panel :l16 {ORD_CHARGE}', f'display_message {Q["charge"]}'),
              *iff(f'key_clicked {K_X}', 'call_script rtc_sel_sync :l17', f'call_script team_give_order_from_order_panel :l16 {ORD_STAND}', f'display_message {Q["stand"]}')]
    run = ['set_fixed_point_multiplier 100',
           # 켠 직후 ARM_MS 동안은 F10으로 끄지 않는다: 전투 트리거가 F10으로 화면을 연 그 프레임에 이 매 프레임 트리거도 돌아
           # 같은 F10 눌림을 보고 바로 닫았다(2026-12-05 게임 내 확인)
           'try_begin', f'key_clicked {K_F10}', 'store_application_time :l0', 'store_sub :l1 :l0 rtc_t0', f'ge :l1 {ARM_MS}',
           'call_script rtc_cam_off', 'presentation_set_duration 0',
           ELSE,
           'store_application_time :l0', 'store_sub :l1 :l0 rtc_t', 'assign rtc_t :l0', 'val_clamp :l1 0 101',     # 지난 프레임부터 ms(실제 시간)
           'set_fixed_point_multiplier 1000', f'mouse_get_position {P_MOUSE}', f'position_get_x :l2 {P_MOUSE}', f'position_get_y :l3 {P_MOUSE}',
           'set_fixed_point_multiplier 100', 'store_sub :l4 :l2 rtc_mx', 'store_sub :l5 :l3 rtc_my', 'assign rtc_mx :l2', 'assign rtc_my :l3',
           *turn, *move,
           'get_player_agent_no :l16', 'agent_get_team :l17 :l16',
           *pick, *orders,
           'call_script rtc_hint_update :l17 :l16',
           'end_try']
    return load, run, ['store_trigger_param_1 :l0']


def settings_screen(mesh):
    """prsnt_rtc_settings: 켜기 체크와 조작 안내. 다른 자체 모드 설정 화면과 같은 틀(제목·아이콘·하단 바·완료)."""
    def place(x, y, ov='reg20'):
        return [f'position_set_x 1 {x}', f'position_set_y 1 {y}', f'overlay_set_position {ov} 1']

    def text(q, x, y, flags=TF_LEFT, sz=None, c=None):
        return [f'create_text_overlay reg20 {Q[q]} {flags}', *place(x, y), *(U.size(sz) if sz else []), *(U.color(c) if c is not None else [])]
    load = ['presentation_set_duration 999999', 'set_fixed_point_multiplier 1000',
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
    (('0.000000', '0.000000', '100000000.000000'), [], ['call_script rtc_cfg_load', 'assign rtc_on reg0', 'assign rtc_cam 0']),   # 시작 때 한 번
    (('0.000000', '0.000000', '0.000000'), ['eq rtc_on 1', 'eq rtc_cam 0', f'key_clicked {K_F10}', f'!is_presentation_active {BATTLE}'], [f'start_presentation {CAM}']),
    # 원본 명령 지도(Backspace) 같은 다른 화면이 자유 카메라 화면을 닫았으면, 그 화면이 닫힌 뒤 이어 간다
    (('0.000000', '0.000000', '0.000000'), ['eq rtc_cam 1', f'!is_presentation_active {CAM}', f'!is_presentation_active {BATTLE}'], [f'start_presentation {CAM}']),
    (('0.000000', '0.000000', '0.000000'), ['eq rtc_cam -1', f'!key_is_down {K_F10}'], ['assign rtc_cam 0']),      # 끈 뒤 F10을 떼면 다시 켤 수 있다
]


# ------------------------------------------------------------------ 조립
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
    if 'trp_dfes_store' not in N['trp']:
        raise PortError('18단계(DFES) 출력이 아니다')
    if len(N['var']) > BASE:
        raise PortError(f'변수 {len(N["var"])}개가 base {BASE}를 넘는다')
    for v in ('deathcam_on', 'deathcam_death_pos_x', 'g_option_formations', *[f'g_formation_group{k}_selected' for k in range(9)]):
        if v not in N['var']:
            raise PortError(f'원본 변수 없음: {v}')
    for s in ('team_give_order_from_order_panel',):
        if s not in N['script']:
            raise PortError(f'원본 스크립트 없음: {s}')
    bad = [t for k, t in TEXTS if not t.startswith('{!}') and not font_ok(t)]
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

    def msts(L):
        new = [' '.join(h) + '  ' + blk(c, 'mst cond') + '  ' + blk(s, 'mst cons') + ' ' for h, c, s in TRIGGERS]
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
            L[c] = L[c].replace(L[c].strip(), str(nt + len(new)))
            L[c + 1 + nt:c + 1 + nt] = new
        return L

    edit('quick_strings.txt', qs)
    edit('scripts.txt', scr)
    edit('presentations.txt', pres)
    edit('mission_templates.txt', msts)
    return dict(vars=len(pads) + len(VARS), scripts=len(NAMES), texts=len(TEXTS), screens=SCREENS, targets=TARGETS, map_ops=len(map_ops))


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
          f'변수 {r["vars"]}(base {BASE}), 지도 이동 연산 {r["map_ops"]}줄')


if __name__ == '__main__':
    main()
