"""화면 아이콘 검사(A124): 모든 PCTF·OSO·OMCS 화면에 제목 아이콘이 있고, 화면마다 정한 수 이상의 기능 아이콘이 있고,
쓰지 않는 그림과 없는 그림이 없는지 본다. 사용: py -I -X utf8 test_ui_icons.py <18단계까지 끝난 모듈(체인 출력의 module)>"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from wbfmt import read_lines, parse_block  # noqa: E402
from port_items import OPC  # noqa: E402
import ui_icons  # noqa: E402

M = sys.argv[1] if len(sys.argv) > 1 else None      # 18단계까지 끝난 모듈(체인 출력의 module)
if M is None:
    raise SystemExit('사용: py -I -X utf8 tools/wbmerge/test_ui_icons.py <체인 출력의 module>')
# 화면 → 제목 말고 있어야 하는 기능 아이콘(빠지면 실패)
NEED = {
    'prsnt_pctf_main': 'tree workshop promote recruit check checklist preset settings help', 'prsnt_pctf_trees': 'edit workshop rename active copy reset clear',
    # 수정 지시서 7 DSN-55: 068 병종 편집 버튼의 아이콘이 edit -> workshop으로 바뀌어 prsnt_pctf_editor의 기대값도 맞췄다(추가 작업 Task 7-B)
    'prsnt_pctf_editor': 'add link unlink root workshop remove check save', 'prsnt_pctf_workshop': 'equip stats preview save reset promote copy load', 'prsnt_pctf_upgrade': 'promote', 'prsnt_pctf_recruit': 'recruit active', 'prsnt_pctf_check': 'edit check', 'prsnt_pctf_stats': 'save reset',
    'prsnt_pctf_presets': 'save load cancel', 'prsnt_pctf_settings': 'save load link cancel active clear', 'prsnt_pctf_equip': 'remove reset cancel save',
    'prsnt_oso_config': 'reset clear', 'prsnt_omcs_config': 'reset clear', 'prsnt_oso_hq': 'force workshop finance storage patrol cmd recruit promote army training report stable supply armory command', 'prsnt_oso_settings': 'check stats cmd cheat', 'prsnt_oso_orders': 'improve gender equip', 'prsnt_oso_cheat': '', 'prsnt_oso_sets': 'save load remove',
    'prsnt_oso_facility': 'barracks training school storage stable supply admin infirmary command armory warhq quarters workshop cancel', 'prsnt_oso_recruit': 'recruit switch_order',
    'prsnt_oso_promote': 'promote checklist', 'prsnt_oso_garrison': 'force remove', 'prsnt_oso_finance': 'save load', 'prsnt_oso_storage': 'storage checklist',
    'prsnt_oso_stock': 'armory equip stable supply storage', 'prsnt_oso_patrol': 'home remove', 'prsnt_oso_orderpatrol': 'force compass attack defend follow move add home remove',
    'prsnt_omcs_hq': 'cmd army order group lord budget', 'prsnt_omcs_settings': 'settings clear', 'prsnt_omcs_detail': 'promote equip army order lord loyal remove',
    'prsnt_omcs_recruit': 'recruit rename reset', 'prsnt_omcs_budget': 'save load army', 'prsnt_omcs_armies': 'cmd', 'prsnt_omcs_army': 'force reinforce join order group home remove',
    'prsnt_omcs_compose': 'active reset budget', 'prsnt_omcs_orders': 'follow move compass defend attack siege ladder join home idle reinforce retreat auto cancel',
    'prsnt_omcs_target': 'order', 'prsnt_omcs_ai': 'attack command infirmary reinforce retreat', 'prsnt_omcs_gear': 'remove equip budget', 'prsnt_omcs_lord': 'lord remove warhq',
    'prsnt_omcs_groups': 'add command', 'prsnt_omcs_group': 'add remove leader order rally cancel clear rename', 'prsnt_omcs_council': 'order', 'prsnt_omcs_rank': 'promote remove',
}
ALL = ui_icons.NAMES + ui_icons.NAMES_OD
mesh = [x.split()[0] for x in read_lines(os.path.join(M, 'meshes.txt')) if x.startswith('mesh_')]
BRANCH_TITLE = {'prsnt_oso_pick', 'prsnt_omcs_target'}      # OSO_22: 용도·명령에 따라 제목 아이콘
L = read_lines(os.path.join(M, 'presentations.txt')); bad, used, n = [], set(), 0
OP = lambda o: o[0] & 0x3FFFFFFF  # noqa: E731
for k, x in enumerate(L):
    if not x.startswith(('prsnt_pctf_', 'prsnt_oso_', 'prsnt_omcs_')):
        continue
    n += 1; ops, _ = parse_block(L[k + 1].split(), 1); cur, at, icons = None, {}, []
    for o in ops:
        if OP(o) == OPC['create_mesh_overlay']:
            m = mesh[o[1][1] & 0xFFFFFF]; cur = m[8:] if m.startswith('mesh_ic_') else None
        elif OP(o) in (OPC['position_set_x'], OPC['position_set_y']) and o[1][0] == 1:
            at[OP(o)] = o[1][1]
        elif OP(o) == OPC['overlay_set_position'] and cur:
            icons.append((cur, at.get(OPC['position_set_x']), at.get(OPC['position_set_y']))); cur = None
    name = x.split()[0]; title = [i for i in icons if i[2] == 682]; have = [i[0] for i in icons if i[2] != 682]; used |= {i[0] for i in icons}
    if len(title) != 1 and not (name in BRANCH_TITLE and title):      # 상태별로 제목 아이콘 하나를 고르는 화면(분기마다 하나, 실행 때 하나)
        bad.append(f'{name}: 제목 아이콘 {len(title)}개')
    miss = [w for w in NEED.get(name, '').split() if w not in have]
    if miss:
        bad.append(f'{name}: 빠진 아이콘 {miss}')
    if any(i[0] not in ALL for i in icons):
        bad.append(f'{name}: 없는 아이콘')
if n != 60:   # OSO_24 prsnt_oso_ckstat 59 -> 60. OSO_23 prsnt_oso_presets·prsnt_oso_preset_edit 57 -> 59. OSO_22 prsnt_oso_pick 56 -> 57. 2026-12-02 OSO_18 prsnt_oso_eximp 51 -> 52, OSO_19 prsnt_oso_orders 52 -> 53, OSO_20 prsnt_oso_cheat·prsnt_oso_sets 53 -> 55, OSO_21 prsnt_oso_gmq 55 -> 56
    bad.append(f'화면 수 {n} != 60')
print('\n'.join('  실패: ' + b for b in bad)); print(f'화면 {n}개, 쓴 그림 {len(used)}/{len(ALL)}, 안 쓴 것 {sorted(set(ALL) - used)}')
if set(ALL) - used:
    bad.append(f'안 쓴 그림 {sorted(set(ALL) - used)}')
print('결과:', '통과' if not bad else f'실패 {len(bad)}건'); sys.exit(1 if bad else 0)
