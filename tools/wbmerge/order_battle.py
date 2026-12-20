"""26단계의 전투 머리표. 기존 지도·UI 재질과 메시 번호는 그대로 둔다."""
from struct import pack

import brfmesh
from brf import wlp
from order_banner_assets import ORDERS
from order_banner_ui import CHOICE, faction
from port_items import PortError

RESOURCE = 'Resource/order_banners.brf'
HOOK = 'troop_agent_set_banner'
LOOKUP = 'call_script agent_troop_get_banner_mesh :l1 :l2'
SET = 'cur_agent_set_banner_tableau_material :l0 reg0'


def badge(key):
    """머리표 카메라에 맞춘 양면 평면. 기본 문장과 같은 XZ 축·회전, 기존 DDS 중앙을 표본으로 쓴다."""
    label = 'ob_' + key
    # tableau는 y=1.36, 크기 1.32다. UI용 0..0.1 평면은 원의 중심을 벗어난다.
    center = -1.36 / 1.32
    points = [(-1, 1), (-1, -1), (1, 1), (1, -1)]
    data = bytearray(wlp(label + '_badge') + pack('<I', 196608) + wlp(label + '_ui'))
    data += pack('<I', 4)
    for x, z in points:
        data += pack('<3f', .40*x, 0, center + .40*z)
    data += pack('<3I', 0, 0, 8)
    for side in (-1, 1):
        for i, (x, z) in enumerate(points):
            data += pack('<II6fB2f', i, 0xffffffff, 0, side, 0, -1, 0, 0, 1,
                         .5 - .5*x, .56 + .26*z)
    data += pack('<I12I', 4, 0, 1, 2, 3, 2, 1, 4, 6, 5, 7, 5, 6)
    return data


def append_badges(meshes, data):
    rows = meshes.splitlines(keepends=True)
    first = int(rows[0])
    sec = brfmesh.sections(data)
    records, end = brfmesh.read_meshes(data, sec['mesh'])
    if (first != len(rows)-1 or len(records) != 40 or data[end:] != wlp('end')
            or any(b'_badge ' in row for row in rows)):
        raise PortError('기사단 머리표 입력 형식 변경 또는 중복 적용')
    tail = bytearray()
    for i, key in enumerate(ORDERS):
        name = 'ob_' + key
        flat = records[19+i]
        if flat['name'] != name+'_ui' or flat['material'] != flat['name']:
            raise PortError('기사단 평면 순서 불일치: '+key)
        tail += badge(key)
        rows.append((f'mesh_{name}_badge 0 {name}_badge 0.000000 0.000000 0.000000 '
                     '-90.000000 0.000000 0.000000 1.000000 1.000000 1.000000\r\n').encode())
    rows[0] = f'{first+len(ORDERS)}\r\n'.encode()
    start = sec['mesh']
    resource = data[:start] + pack('<I', len(records)+len(ORDERS)) + data[start+4:end] + tail + data[end:]
    return first, b''.join(rows), resource


def label_ops(original, names, first):
    """호출자의 reg0은 원래 문장 그대로다. 이 호출의 표식 인자만 지역 변수에서 교체한다."""
    if original != ['store_script_param :l0 1', 'store_script_param :l1 2',
                    'store_script_param :l2 3', LOOKUP, SET]:
        raise PortError('머리표 생성 경로 변경')
    lo, hi = 'fac_dragon_knights', 'fac_player_knights'
    fac = names['fac']
    if fac[fac.index(lo):fac.index(hi)] != list(map(faction, ORDERS)):
        raise PortError('기사단 세력 목록 변경')
    return [
        'assign :l3 reg0', 'try_begin',
        'eq :l0 tab_game_troop_label_banner', '!game_in_multiplayer_mode', '!eq g_is_quick_battle 1',
        'ge :l1 0', 'agent_is_active :l1', 'agent_is_human :l1', 'agent_is_alive :l1',
        '!eq :l2 trp_player', '!eq :l2 trp_rtc_decoy',
        'agent_get_party_id :l4 :l1', 'eq :l4 p_main_party', 'agent_is_ally :l1',
        f'troop_get_slot :l5 trp_player {CHOICE}', f'is_between :l5 {lo} {hi}',
        'store_relation :l6 fac_player_faction :l5',
        'try_begin', '!ge :l6 80',
        'troop_get_slot :l7 trp_player 162', 'is_between :l7 trp_dragon_knight trp_player_knight',
        'store_faction_of_troop :l8 :l7', 'eq :l8 :l5', 'assign :l6 80', 'end_try',
        'ge :l6 80', f'store_sub :l3 :l5 {lo}', f'val_add :l3 {first}', 'end_try',
        'cur_agent_set_banner_tableau_material :l0 :l3',
    ]
