"""AAFS P1 and P2 trials. Never patch live data or the normal ui8 build chain."""
import hashlib
import json
from pathlib import Path
import re
import sys

BASE = Path(__file__).resolve().parents[2]
TRIAL = BASE / 'build/aafs/01'
MODULE = TRIAL / 'runtime/Modules/RTC_Surface_B1'
INPUTS = {
    'item_kinds1.txt': 'd91bb0c80dbd6e9fb325ae0ba6ee05e612246487b84736463f2614f56f8fe4f1',
    'scripts.txt': 'd0f5fd618cb6114e7d6846de5f444e1de8cf020a2a033eefd46fc73f9b55687d',
    'mission_templates.txt': '762662436d499c585ddd578ada3782e75669fd1c10d672fb75e7632f752d7e91',
}
LHS = """store_trigger_param store_mission_timer_a_msec store_application_time
agent_get_team agent_get_troop_id agent_get_horse agent_get_division agent_get_slot
agent_get_wielded_item_slot_no agent_get_wielded_item agent_get_item_slot
agent_get_item_slot_modifier agent_get_ammo_for_slot agent_get_attack_action
agent_get_animation agent_ai_get_look_target store_skill_level store_proficiency_level
get_player_agent_no""".split()
CHECK = 'agent_is_active agent_is_alive agent_is_human missile_is_valid'.split()
OTHER = 'agent_get_position missile_get_cur_position'.split()


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


FIXTURE = (['store_current_scene', 'mission_get_time_speed', 'agent_get_defend_action'],
           ['troop_is_hero', 'agent_is_routed', 'agent_is_ally'],
           """agent_set_position agent_set_defend_action agent_set_scripted_destination
agent_set_scripted_destination_no_attack agent_set_speed_limit agent_set_wielded_item
agent_ai_set_can_fight agent_clear_scripted_mode agent_force_rethink agent_equip_item
agent_unequip_item mission_cam_set_mode mission_cam_set_position mission_set_time_speed
make_screenshot get_scene_boundaries position_set_z_to_ground_level spawn_scene_prop
prop_instance_set_position set_spawn_position change_screen_view_character""".split())


def header(sdk, fixture=False, single=False, *, exit_trial=False, target_trial=False):
    if target_trial and not (fixture and single):
        raise ValueError('T07 needs an isolated trial')
    if exit_trial and not (fixture and single):
        raise ValueError('T08 requires an isolated single-shooter trial')
    lhs, check, other = [group + (extra if fixture else [])
                         for group, extra in zip((LHS, CHECK, OTHER), FIXTURE)]
    if single:
        if not fixture:
            raise ValueError('need a controlled trial')
        rays = ['cast_ray', 'cast_ray_agents']
        lhs.extend(rays)
        check.extend(rays + ['position_has_line_of_sight_to_position'])
        lhs.extend(['agent_get_combat_state', 'agent_get_action_dir',
                    'store_agent_hit_points', 'agent_get_ranged_damage_modifier'])
        check.append('agent_is_wounded')
        other.extend('agent_get_bone_position agent_set_look_target_position agent_set_attack_action add_missile agent_set_item_slot_ammo agent_set_animation agent_set_item_slot_modifier'.split())
    if exit_trial:
        other.extend('agent_start_running_away remove_agent agent_deliver_damage_to_agent finish_mission call_script'.split())
    if target_trial:
        other.extend(['spawn_agent', 'agent_set_team'])
    wreck = Path(__file__).parent / 'third_party/wreck/header_operations.py'
    addon = sdk / 'header_operations_addon.py'
    if digest(addon) != '5c714150c9cce8c57122c8817c0e6ebbe530e82299232d2a7cbe8decd4035e04':
        raise ValueError('unexpected SDK')
    definitions = {}
    for src in (wreck, addon):
        for name, num in re.findall(r'(?m)^(\w+)\s*=\s*(\d+)\b', src.read_text('utf8')):
            if name in lhs + check + other:
                if definitions.setdefault(name, num) != num:
                    raise ValueError(name)
    lines = [f'{k} = {definitions[k]}' for k in dict.fromkeys(lhs + check + other)]
    for name, members in [('lhs_operations', lhs), ('can_fail_operations', check)]:
        lines += [name + ' = [', *['    ' + k + ',' for k in members], ']']
    return '\n'.join(lines) + '\n'



def trial_morale_guard(data):
    """P2 only. Spawned test targets have no campaign party."""
    if hashlib.sha256(data).hexdigest() != INPUTS['mission_templates.txt']:
        raise ValueError('T07 requires the unmodified ui8 mission template')
    lines = data.splitlines(keepends=True)
    start, = (i for i, row in enumerate(lines) if row.startswith(b'mst_lead_charge '))
    # Description, blank, four spawn records, count, then trigger 18.
    idx = start + 8 + 18
    row = lines[idx]
    party = b'1224979098644774917'
    morale = b'1224979098644774918'
    lookup = b'1671 2 ' + morale + b' ' + party + b' '
    if row.count(lookup) != 1 or row.count(b' 15 2071 ') != 1:
        raise ValueError('T07 spawn trigger mismatch')
    guarded = b'4 0 30 2 ' + party + b' 0 ' + lookup + b'5 0 2133 2 ' + morale + b' 70 3 0 '
    lines[idx] = row.replace(b' 15 2071 ', b' 20 2071 ').replace(lookup, guarded)
    return b''.join(lines)


def items(path):
    kinds = {5: [], 8: [], 7: []}
    simple = {5: [], 8: []}
    lines = path.read_bytes().splitlines()
    count = 0
    for i, line in enumerate(lines):
        if not line.startswith(b' itm_'):
            continue
        tokens = line.split()
        kind = int(tokens[4 + 2 * int(tokens[3])]) & 255
        if kind in kinds:
            kinds[kind].append(count)
            if kind in simple and int(lines[i + 2 + int(bool(int(lines[i + 1])))]) == 0:
                simple[kind].append(count)
        count += 1
    if count != int(lines[1]) or [len(simple[k]) for k in (5, 8)] != [48, 52]:
        raise ValueError('item layout')
    return kinds, simple


def render(root, sdk):
    if any(digest(root / k) != v for k, v in INPUTS.items()):
        raise ValueError('T01 inputs differ')
    kinds, simple = items(root / 'item_kinds1.txt')
    skill = (root / 'skills.txt').read_bytes().splitlines()
    if not skill[34].startswith(b'skl_power_draw '):
        raise ValueError('skill layout')
    lua = (TRIAL / 'observer.lua').read_text('utf8')
    for symbol, ids in [('ARROWS', simple[5]), ('BOWS', simple[8]), ('SHIELDS', kinds[7])]:
        lua = lua.replace('@' + symbol + '@', ','.join(map(str, ids)))
    return {'msfiles/header_operations.py': header(sdk), 'main.lua': lua}


def install(sdk):
    root = MODULE.resolve()
    if root != MODULE or (root / 'lua').exists() or not (TRIAL / 'T01.log').exists():
        raise ValueError('Need clean isolated T01 module')
    files = render(root, sdk)
    dest = root / 'lua'
    dest.mkdir()
    (dest / 'msfiles').mkdir()
    for k, data in files.items():
        with (dest / k).open('x', encoding='ascii', newline='\n') as fh:
            fh.write(data)
    print(json.dumps({k: digest(dest / k) for k in files}))


def fixture_text(source):
    """Only P1 operations, with no scripted shots or damage changes."""
    allowed = set(LHS + CHECK + OTHER + sum(FIXTURE, []))
    unknown = set(re.findall(r'\bop\.(\w+)', source)) - allowed
    if unknown:
        raise ValueError(f'non-P1 operations: {sorted(unknown)}')
    for code in ('1138,-101', '1138,-52', '1491,-80'):
        if source.count('game.addItemTrigger(' + code + ',') != 1:
            raise ValueError('item subscription: ' + code)
    if source.count('game.addTrigger(F,-28,') != 1:
        raise ValueError('damage subscription')
    if 'game.preg[48],game.preg[49]=p48,p49' not in source:
        raise ValueError('position register restoration')
    return source


def controlled(sdk):
    dest = MODULE / 'lua'
    if dest.resolve() != dest or not (TRIAL / 'T02a.log').is_file():
        raise ValueError('need isolated T02a evidence')
    old = render(MODULE, sdk)
    new = {'msfiles/header_operations.py': header(sdk, True),
           'main.lua': fixture_text((TRIAL / 'fixture.lua').read_text('ascii'))}
    if any((dest / k).read_bytes() != v.encode('ascii') for k, v in old.items()):
        raise ValueError('observer changed')
    if (TRIAL / 'T02a-lua').exists():
        raise ValueError('T02a evidence already exists')
    dest.rename(TRIAL / 'T02a-lua')
    (dest / 'msfiles').mkdir(parents=True)
    for k, v in new.items():
        with (dest / k).open('xb') as f:
            f.write(v.encode('ascii'))
        print(k, digest(dest / k))





# P3 isolated ui8 generation. No live install entry point.
UI8 = {**INPUTS,
       'presentations.txt':'9f74c2f660749460e1386b3df3f8a4e341dd8cc2149857b7d4976a9f424de60f',
       'quick_strings.txt':'3bf9ffb07d42d25b3bdc656c1d793fbb6ae77bb33a067692ea8fcd31e2b99acc'}
# Controller state is on the player agent. Membership and reservations are on each shooter.
(STATE, BASE_OV, DIV, SIZE, SERIAL, PX, PY, PZ, SCENE, DOWN, MX, MY, OK, BLOCK, FRIEND,
 REASON, SENT, CANCEL, UNKNOWN, RANGE, DZ, LAST, FRAME, HIT, HOLD, CLOCK, NORMAL,
 NX, NY, NZ, SKIP, ARMED, CHANGED) = range(18400,18433)
(MEMBER, UNIT_ID, PENDING, READY, AMMO, BOW_SLOT, BAG_SLOT, CREATED, COOL, IDENTITY,
 OWN, RESULT, MISSILE_ID, LAUNCHED_AT, REQUEST_SPEED) = range(1260,1275)
RAYS, CURSOR, BEGIN, LAG, RECHECK = range(18450,18455)
ACC, ROSTER = 18455, 18500
(CENTER_X,CENTER_Y,BEST_SCORE,BEST_ID,BEST_RANGE,BEST_DZ,REPRESENTATIVE) = range(18460,18467)
TXT = {
    'button':'지점 곡사', 'pick':'전장에서 목표 지점을 고르세요.',
    'title':'지점 곡사  /  {reg1}번 궁병  {reg2}명',
    'range':'거리 {reg3} m   /   높이 차 {reg4} m',
    'stats':'가능 {reg5}   가림 {reg6}   아군 위험 {reg7}   대기 {reg8}',
    'choose':'부대 카드 하나를 선택하세요.', 'field':'일반 야전에서 전투 시작 후 사용하세요.',
    'manual':'지시 사격과 일제 사격을 먼저 해제하세요.',
    'hold':'사격 중지 상태입니다. 자유 사격을 선택하세요.',
    'mixed':'도보 장궁과 화살로 편성된 부대만 가능합니다.',
    'capacity':'한 부대 300명까지 검사할 수 있습니다.',
    'invalid':'부대가 바뀌었습니다. 다시 선택하세요.',
    'aim':'다른 지면을 지정하세요.', 'return':'뒤로', 'cancel':'취소',
    'again':'다시 지정','fire':'한 차례 발사','done':'닫기',
    'scan':'사격 가능 여부 확인 중', 'hidden':'목표가 보이지 않습니다.', 'wait':'사격 준비 중', 'result':'생성 {reg5}   보류 {reg6}   취소 {reg7}   미확정 {reg8}',
    'mark':'[ 목표 ]', 'total':'지점 곡사  /  {reg2}명 결과', 'empty':'현재 발사 가능한 사수가 없습니다.',
}
E = 'else_try_begin'


def aq(k):
    return 'qstr_aafs_'+k


def cond(*ops):
    return ['try_begin', *ops, 'end_try']


def write(k, value, actor=':l9'):
    return f'agent_set_slot {actor} {k} {value}'


def read(out, k, actor=':l9'):
    return f'agent_get_slot {out} {actor} {k}'


def check(k, v, actor=':l9'):
    return f'agent_slot_eq {actor} {k} {v}'


def bump(k):
    return [read(':l76', k), 'val_add :l76 1', write(k, ':l76')]


def cam():
    return ['get_player_agent_no :l9', 'ge :l9 0', 'agent_is_active :l9']


def field():
    return ['store_cur_mission_template_no :l88','eq :l88 mst_lead_charge',
            'eq rtc_on 1','eq rtc_cam 1','!eq rtc_dreq 2','!is_between rtc_dep 1 3',
            'gt rtc_t0 3','store_and :l88 rtc_fl 16','gt :l88 0',
            'agent_is_alive :l9','agent_get_team :l0 :l9','ge :l0 0']


def members():
    return ['try_for_agents :l3','agent_is_alive :l3','agent_is_human :l3',
            'agent_get_division :l4 :l3','eq :l4 :l1','!eq :l3 :l9','!eq :l3 rtc_ag',
            'agent_get_team :l4 :l3','eq :l4 :l0']


def equipment():
    # Both the preview and the last check query the actual inventory, including duplicate quivers.
    return ['store_script_param_1 :l3','assign reg0 0','assign reg1 -1','assign reg2 -1',
        *cond('agent_is_active :l3','agent_is_alive :l3','agent_is_human :l3',
          '!eq :l3 rtc_ag','!eq :l3 rtc_dec','!agent_is_routed :l3','agent_slot_eq :l3 15 0',
          'agent_get_troop_id :l4 :l3','!troop_is_hero :l4',
          'agent_get_horse :l4 :l3','!ge :l4 0','assign :l7 0','assign :l8 0',
          'try_for_range :l5 0 4','agent_get_item_slot :l6 :l3 :l5','ge :l6 0',
          'agent_get_item_slot_modifier :l4 :l3 :l5',
          'try_begin','eq :l6 1111','eq :l4 0','assign reg1 :l5','val_add :l7 1',
          E,'eq :l6 1138','eq :l4 0','assign reg2 :l5','val_add :l8 1',
          E,'item_get_type :l6 :l6','or:is_between :l6 5 11','is_between :l6 16 19',
          'val_add :l7 2','end_try','end_try','eq :l7 1','eq :l8 1',
          'agent_get_ammo_for_slot reg3 :l3 reg2','gt reg3 0','assign reg0 1')]


def validate_card(R):
    # 1 takes a snapshot, 0 revalidates it, 2 checks membership while preview checks each kit.
    return ['store_script_param_1 :l2','assign :l5 2', *cond(*cam(), *field(),
        'assign :l5 1','store_and :l6 rtc_fl 512','eq :l6 0','agent_slot_eq :l9 3090 0',
        'agent_slot_eq :l9 18002 0', 'assign :l1 -1','assign :l6 0','assign :l7 0',
        *[v for i in range(9) for v in cond(f'class_is_listening_order :l0 {i}',
            'val_add :l6 1',f'assign :l1 {i}',f'assign :l7 {1<<i}',f'assign :l8 rtc_vm{i}',
            f'val_or :l8 rtc_vf{i}',f'val_or :l8 rtc_vt{i}')],
        'eq :l6 1','assign :l5 3',read(':l6',3103),'store_and :l6 :l6 :l7','eq :l6 0',
        'eq :l8 0','assign :l5 4','team_get_hold_fire_order :l6 :l0 :l1','eq :l6 0',
        # Replacing a hold point is a new movement order even if the order ID stays 0.
        'assign :l5 6','team_get_movement_order :l19 :l0 :l1',
        'try_begin','eq :l2 1',write(MOVE_ORDER,':l19'),'end_try',check(MOVE_ORDER,':l19'),
        'assign :l21 1',*cond('eq :l19 0','set_fixed_point_multiplier 100',
          'team_get_order_position 44 :l0 :l1',
          *[step for axis,slot in [('x',ORDER_X),('y',ORDER_Y)] for step in (
            f'position_get_{axis} :l20 44','try_begin','eq :l2 1',write(slot,':l20'),
            E,'!'+check(slot,':l20'),'assign :l21 0','end_try')]),
        'eq :l21 1','try_begin','eq :l2 1',*bump(SERIAL),write(DIV,':l1'),'end_try',
        check(DIV,':l1'),read(':l10',SERIAL),'gt :l10 0','assign :l5 0','assign :l11 0',
        'assign :l15 0','assign :l16 0','set_fixed_point_multiplier 100',
        *members(), 'val_add :l11 1','agent_get_slot :l12 :l3 1230',
        'agent_get_troop_id :l13 :l3','try_begin','eq :l2 1',
        *cond('!gt :l11 300',f'store_add :l14 :l11 {ROSTER-1}',write(':l14',':l3'),
          'agent_get_position 44 :l3','position_get_x :l17 44','val_add :l15 :l17',
          'position_get_y :l17 44','val_add :l16 :l17'),
        write(MEMBER,':l10',':l3'),write(UNIT_ID,':l12',':l3'),write(IDENTITY,':l13',':l3'),
        write(PENDING,0,':l3'),write(RESULT,0,':l3'),
        E,'!or:agent_slot_eq :l3 1260 :l10','!or:agent_slot_eq :l3 1261 :l12',
        '!agent_slot_eq :l3 1269 :l13','assign :l5 6','end_try',
        *cond('!eq :l2 2','call_script aafs_equipment :l3','eq reg0 0','eq :l5 0','assign :l5 5'),
        'end_try',*cond('eq :l2 1',write(SIZE,':l11'),'is_between :l11 1 301',
           'val_div :l15 :l11','val_div :l16 :l11',write(CENTER_X,':l15'),write(CENTER_Y,':l16')),
        *cond('!'+check(SIZE,':l11'),'assign :l5 6'),*cond('eq :l11 0','assign :l5 1'),*cond('gt :l11 300','assign :l5 8')),
        'assign reg0 :l5']


def menu_ops(I, mod, original):
    """Rebuild only measured RTC order blocks. Keep ui8 split handling and order fixups."""
    from types import FunctionType, SimpleNamespace
    O=I.R.OD
    ctx=dict(vars(O))
    ctx['ROWS']={**O.ROWS, O.FIRE:((12,13,17,27),(18,19,20,21))}
    ctx.update(COUNT=8,GAP=24,HEADER=26,TAB0=28)
    for name in ('rects','zone','layout','click','draw'):
        ctx[name]=FunctionType(getattr(O,name).__code__,ctx)
    R=SimpleNamespace(**{**vars(I.R),'Q':{**I.R.Q,'ord_27':aq('button')}})
    def amended(name, fn):
        data=fn(R)
        if name=='rtc_ord_click':
            for op in ('team_give_order :l0 :l10 :l3','call_script team_give_order_from_order_panel :l9 :l3'):
                I.sub(data,op,[op,'call_script rtc_un_fix'])
        if name=='rtc_btns':
            data=I.kd_ops(name,data)
        return data
    changes={}
    for name,fn in [('rtc_ord_layout','layout'),('rtc_ord_click','click'),('rtc_btns','draw')]:
        if amended(name,getattr(O,fn)) != original(name):
            raise ValueError('Unexpected ui8 commands '+name)
        changes[name]=amended(name,ctx[fn])
    click=changes['rtc_ord_click']
    # The synthetic cell is consumed here, before the engine order dispatch.
    I.sub(click,['try_begin','eq :l4 0'],['try_begin','eq :l2 3','eq :l1 103',
        'call_script aafs_open',E,'eq :l4 0'])
    I.sub(click,['assign :l3 27',f'str_store_string 1 {aq("button")}'],['assign :l3 -1'])
    zone=original('rtc_ui_zone')
    I.sub(zone,O.zone(),ctx['zone']())
    changes['rtc_ui_zone']=zone
    # Keep the RTC tag collision pass after the projected ribbon endpoints.
    marks=original('rtc_marks')
    for k in range(9):
        x,y=f':l{40+k}',f':l{50+k}'
        anchor=[f'assign {x} reg1',f'assign {y} reg2','assign :l8 0']
        # Keep three stacked rows clear of the reticle. During RTC's
        # upward collision pass, skip the protected band on every pass.
        if k:
            end=['end_try','try_begin','eq :l8 1','try_begin',f'ge {y} {I.R.MK_Y1}']
            I.sub(marks,end,[*cond('gt :l37 0',f'store_sub :l36 {y} :l37',
                'is_between :l36 -34 86',f'store_add {y} :l37 95','assign :l8 1'),*end])
        I.sub(marks,anchor,[*anchor,'assign :l37 0',*cond('ge :l39 0',check(ARC_ACTIVE,1,':l39'),
            f'assign :l32 {x}',f'assign :l33 {y}',
            'try_begin',check(DIV,k,':l39'),read(':l34',ARC_PIXELS,':l39'),'gt :l34 0',
            'store_div :l35 :l34 1000','val_mod :l34 1000','val_sub :l35 48',
            'try_begin','ge :l35 196','val_min :l33 :l35',E,
            'try_begin','ge :l34 200','store_sub :l32 :l34 112',E,'store_add :l32 :l34 112','end_try','end_try',
            E,read(':l34',ARC_PIXELS+ARC_STEPS,':l39'),'gt :l34 0',
            'store_div :l35 :l34 1000','val_mod :l34 1000',f'val_sub :l34 {x}','val_abs :l34',
            '!gt :l34 134','assign :l37 :l35',f'store_sub :l36 {y} :l35','is_between :l36 -96 86',
            'try_begin','ge :l35 296','store_sub :l33 :l35 96',E,'store_add :l33 :l35 95','end_try','end_try',
            f'!or:eq :l32 {x}',f'!eq :l33 {y}','is_between :l32 83 918','is_between :l33 90 653',
            f'call_script rtc_zone_hit :l32 :l33 {I.R.W_LAB}','eq reg0 0',
            f'assign {x} :l32',f'assign {y} :l33','set_fixed_point_multiplier 1000',
            f'position_set_x 53 {x}',f'position_set_y 53 {y}',f'overlay_set_position rtc_ol{k} 53')])
    # Starting exactly on the scene boundary can make the engine return
    # a zero-length hit. Clamp the camera itself, never skip part of a ray.
    apply=original('rtc_cam_apply')
    if apply!=I.R.cam_apply():
        raise ValueError('Unexpected ui8 camera bounds')
    I.sub(apply,'val_add :l3 1',['val_add :l3 1',
        *cond(*cam(),check(STATE,1),'val_add :l0 5','val_add :l1 5',
              'val_sub :l2 5','val_sub :l3 5')])
    changes['rtc_cam_apply']=apply
    changes['rtc_marks']=marks
    return changes


# R2. Scan-convert connected translucent quads. Using dots for the fill
# would compound alpha at every joint and hide the ground beneath the path.
ARC_WIP, ARC_DATA = 18470,18478
ARC_USED, ARC_SIGNATURE, ARC_REDRAW, ARC_ACTIVE = 18486,18487,18495,18496
ARC_N = 2460
ARC_STEPS = 32
MOVE_ORDER, ORDER_X, ORDER_Y = range(18435,18438)
ARC_PIXELS = ROSTER + 300  # 33 packed projections on the RTC camera agent


def arc_pool(mesh):
    return [write(ARC_USED,0),write(ARC_ACTIVE,0),f'try_for_range :l27 0 {ARC_N}',
            f'create_mesh_overlay :l26 {mesh}','overlay_set_display :l26 0','end_try']


def arc_trim():
    return [*cam(),'store_script_param_1 :l0',read(':l1',ARC_USED),
        read(':l2',BASE_OV),'val_add :l2 11','try_for_range :l3 :l0 :l1',
        'store_add :l4 :l2 :l3','overlay_set_display :l4 0','end_try',write(ARC_USED,':l0')]


def ribbon_run(x,y,w,h):
    # Within one constant-color chord, merge only rectangles that share
    # an entire edge. Half-open spans retain every pixel's original alpha.
    return ['assign :l69 0','try_begin','eq :l61 1','try_begin',
        f'eq :l62 {x}',f'eq :l64 {w}','store_add :l66 :l63 :l65',
        f'or:eq :l66 {y}','eq :l73 :l63',f'val_min :l63 {y}',f'val_add :l65 {h}','assign :l69 1',
        E,f'eq :l63 {y}',f'eq :l65 {h}','store_add :l66 :l62 :l64',
        f'or:eq :l66 {x}','eq :l72 :l62',f'val_min :l62 {x}',f'val_add :l64 {w}','assign :l69 1',
        'end_try','end_try','try_begin','eq :l69 0',
        'assign :l61 1',f'assign :l62 {x}',f'assign :l63 {y}',f'assign :l64 {w}',f'assign :l65 {h}',
        'store_add :l74 reg11 reg10','val_add reg10 1','end_try',
        'position_set_x 39 :l62','position_set_y 39 :l63','overlay_set_position :l74 39',
        'store_mul :l72 :l64 50','store_mul :l73 :l65 50',
        'position_set_x 39 :l72','position_set_y 39 :l73','overlay_set_size :l74 39']


def ribbon_rect(x,y,width,height,alpha,ink):
    # RTC mesh_white_plane scales by 50 units per screen unit.
    return [f'!ge reg10 {ARC_N}',f'is_between {x} 2 996',f'is_between {y} 87 668',
        f'store_add :l72 {x} {width}',f'store_add :l73 {y} {height}',
        'try_begin',f'!ge {y} 188','ge :l72 381',f'!ge {x} 760',
        E,'ge :l73 515','ge :l72 763',
        E,'ge :l73 630','ge :l72 393',f'!gt {x} 634',E,f'!ge {y} 405','ge :l72 820',
        E,'!gt :l72 994',*ribbon_run(x,y,width,height),
        *cond('eq :l69 0',f'overlay_set_color :l74 {ink}',f'overlay_set_alpha :l74 {alpha}',
              'overlay_set_display :l74 1'),'end_try']


def arc_quad():
    # Horizontal half-open spans. Shared cross sections do not double the alpha.
    out=[f'store_script_param :l{i} {i+1}' for i in range(8)]
    out+=['assign :l8 :l1','assign :l9 :l1']
    for a in (3,5,7):
        out += [f'val_min :l8 :l{a}',f'val_max :l9 :l{a}']
    out+=['assign :l61 0','try_for_range :l10 :l8 :l9','assign :l11 2000','assign :l12 -2000']
    for a in (0,2,4,6):
        b=(a+2)%8
        out+=['try_begin',f'assign :l13 :l{a+1}',f'val_min :l13 :l{b+1}',f'assign :l14 :l{a+1}',f'val_max :l14 :l{b+1}',
            'is_between :l10 :l13 :l14',f'store_sub :l15 :l10 :l{a+1}',
            f'store_sub :l16 :l{b} :l{a}',f'store_sub :l17 :l{b+1} :l{a+1}',
            'val_mul :l15 :l16',f'store_mul :l19 :l17 :l{a}','val_add :l15 :l19','val_div :l15 :l17',
            'val_min :l11 :l15','val_max :l12 :l15','end_try']
    return [*out,'store_sub :l18 :l12 :l11','is_between :l18 1 160',
            *ribbon_rect(':l11',':l10',':l18',1,'reg22','reg12'),'end_try']


def arc_edge():
    return [*[f'store_script_param :l{i} {i+1}' for i in range(4)],
        *cond('is_between reg19 1 1000',*[op for a in (0,2) for op in (
            f'val_sub :l{a} reg20',f'val_mul :l{a} reg19',f'val_div :l{a} 1000',f'val_add :l{a} reg20')]),
        'val_sub :l2 :l0','val_sub :l3 :l1','assign :l4 :l2','val_abs :l4',
        'assign :l5 :l3','val_abs :l5','val_max :l4 :l5','val_add :l4 1',
        'val_div :l4 2','val_max :l4 1','store_div :l5 :l4 2',
        'val_mul :l0 :l4','val_add :l0 :l5','val_mul :l1 :l4','val_add :l1 :l5',
        'assign :l61 0','try_for_range :l6 0 :l4',
        'store_mul :l7 :l2 :l6','val_add :l7 :l0','val_div :l7 :l4','val_sub :l7 1',
        'store_mul :l8 :l3 :l6','val_add :l8 :l1','val_div :l8 :l4','val_sub :l8 1',
        *ribbon_rect(':l7',':l8',2,2,'reg23','reg13'),'end_try']


def ribbon_axis():
    return ['store_sub :l5 :l2 :l0','store_sub :l6 :l3 :l1',
        'store_mul :l7 :l5 :l5','store_mul :l8 :l6 :l6','val_add :l7 :l8',
        'set_fixed_point_multiplier 1','store_sqrt :l7 :l7','set_fixed_point_multiplier 1000',
        'val_max :l7 1']


def arc_line():
    # reg14..18 retain the end cross section until the next visible chord.
    return [*[f'store_script_param :l{i} {i+1}' for i in range(5)],*ribbon_axis(),'store_script_param :l8 6',
        'try_begin','eq :l4 1','store_mod :l19 :l8 4','eq :l19 0','assign reg14 0',
        E,'is_between :l7 1 260',
        'store_sub :l21 :l8 17','val_mul :l21 :l21','val_min :l21 256',
        'try_begin','gt :l8 17','val_mul :l21 10',E,'val_mul :l21 22','end_try',
        'val_add :l21 128','val_div :l21 256','val_add :l21 5',
        'store_mul :l9 :l6 :l21','val_div :l9 :l7','store_mul :l10 :l5 :l21','val_div :l10 :l7',
        *cond('eq reg14 0','store_sub reg15 :l0 :l9','store_add reg16 :l1 :l10',
            'store_add reg17 :l0 :l9','store_sub reg18 :l1 :l10'),
        'store_sub :l11 :l8 16','val_mul :l11 :l11','val_min :l11 256',
        'try_begin','gt :l8 16','val_mul :l11 10',E,'val_mul :l11 22','end_try',
        'val_add :l11 128','val_div :l11 256','val_add :l11 5',
        *cond(f'eq :l8 {ARC_STEPS}','eq :l4 0',
              'store_mul :l20 :l5 22','val_div :l20 :l7','val_sub :l2 :l20',
              'store_mul :l20 :l6 22','val_div :l20 :l7','val_sub :l3 :l20'),
        'store_mul :l9 :l6 :l11','val_div :l9 :l7','store_mul :l10 :l5 :l11','val_div :l10 :l7',
        'store_sub :l12 :l2 :l9','store_add :l13 :l3 :l10',
        'store_add :l14 :l2 :l9','store_sub :l15 :l3 :l10',
        'call_script aafs_quad reg15 reg16 :l12 :l13 :l14 :l15 reg17 reg18',
        'call_script aafs_edge reg15 reg16 :l12 :l13','call_script aafs_edge reg17 reg18 :l14 :l15',
        'assign reg15 :l12','assign reg16 :l13','assign reg17 :l14','assign reg18 :l15',
        'assign reg14 1',E,'assign reg14 0','end_try']


def arc_tip():
    out=[*[f'store_script_param :l{i} {i+1}' for i in range(5)],*ribbon_axis(),
        'try_begin','gt :l4 0','store_sub :l11 :l2 8','store_add :l12 :l2 8',
        'store_sub :l13 :l3 8','store_add :l14 :l3 8',
        'call_script aafs_edge :l11 :l13 :l12 :l14','call_script aafs_edge :l11 :l14 :l12 :l13',
        E,'eq reg14 1']
    for j,back,side in [(20,27,34),(22,6,0),(24,27,-34)]:
        out += [f'store_mul :l9 :l5 {back}',f'store_mul :l10 :l6 {side}',
                'val_add :l9 :l10','val_div :l9 :l7',f'store_sub :l{j} :l2 :l9',
                f'store_mul :l9 :l6 {back}',f'store_mul :l10 :l5 {side}',
                'val_sub :l9 :l10','val_div :l9 :l7',f'store_sub :l{j+1} :l3 :l9']
    out += ['call_script aafs_quad reg15 reg16 :l20 :l21 :l22 :l23 :l22 :l23',
            'call_script aafs_quad reg15 reg16 :l22 :l23 reg17 reg18 reg17 reg18',
            'call_script aafs_quad reg17 reg18 :l24 :l25 :l22 :l23 :l22 :l23',
            'call_script aafs_edge reg15 reg16 :l20 :l21','call_script aafs_edge :l20 :l21 :l22 :l23',
            'call_script aafs_edge :l22 :l23 :l24 :l25','call_script aafs_edge :l24 :l25 reg17 reg18']
    # The reticle denotes the selected centre, not an area of damage.
    out+=['assign reg20 :l2','assign reg19 990',
          *cond('!ge :l3 420','assign reg19 815'),*cond('ge :l3 500','assign reg19 758'),
          'val_sub reg19 :l2','store_sub :l30 :l2 5','val_min reg19 :l30',
          'val_mul reg19 1000','val_div reg19 42','val_max reg19 380','val_min reg19 1000']
    import math
    for a,b,rx,ry in [(a,a+62,42,12) for a in (14,104,194,284)]+[(0,360,18,5)]:
        n=16 if b==360 else 5
        for i in range(n+1):
            t=math.radians(a+(b-a)*i/n)
            out += [f'store_add :l28 :l2 {round(rx*math.cos(t))}',f'store_add :l29 :l3 {round(ry*math.sin(t))}']
            if i:out+=['call_script aafs_edge :l26 :l27 :l28 :l29']
            out+=['assign :l26 :l28','assign :l27 :l29']
    for x,y,dx,dy in [(-41,0,-24,0),(24,0,41,0),(0,-6,0,-15),(-3,0,3,0),(0,-2,0,2)]:
        out+=[f'store_add :l26 :l2 {x}',f'store_add :l27 :l3 {y}',f'store_add :l28 :l2 {dx}',
              f'store_add :l29 :l3 {dy}','call_script aafs_edge :l26 :l27 :l28 :l29']
    return [*out,'end_try']


def arc_draw():
    # Sample the same fall calculation as aafs_solve. The cache is visual only.
    signature=('rtc_px','rtc_py','rtc_pz','rtc_yaw','rtc_pitch','rtc_fl','rtc_dep')
    return [*cam(),read(':l1',STATE),'try_begin','is_between :l1 2 4',
        'call_script aafs_visible','eq reg0 1',read(':l2',REPRESENTATIVE),
        'ge :l2 0','agent_is_active :l2','agent_is_alive :l2',
        read(':l20',ARC_DATA+3),'ge :l20 3800',read(':l8',ARC_DATA+6),
        'is_between :l8 0 3',read(':l21',ARC_DATA+7),'gt :l21 0',
        'store_mission_timer_a_msec :l3',read(':l4',ARC_REDRAW),read(':l7',ARC_SIGNATURE+7),
        *cond('or:ge :l3 :l7','!'+check(ARC_ACTIVE,1),'assign :l4 1'),
        *[op for j,value in enumerate(signature) for op in
          cond('!'+check(ARC_SIGNATURE+j,value),'assign :l4 1',write(ARC_SIGNATURE+j,value))],
        'try_begin','eq :l4 1',read(':l50',ARC_REDRAW),
        *cond('!'+check(ARC_ACTIVE,1),'assign :l50 1'),write(ARC_ACTIVE,1),write(ARC_REDRAW,0),
        'val_add :l3 1000',write(ARC_SIGNATURE+7,':l3'),'assign reg10 0',
        read('reg11',BASE_OV),'val_add reg11 11','assign reg12 8645119','assign reg13 12777471','assign reg14 0','assign reg19 0',
        'set_fixed_point_multiplier 1000','position_get_screen_projection 38 42',
        'position_get_x :l40 38','position_get_y :l41 38',
        *cond('gt :l8 0','assign reg12 16753227','assign reg13 16765864'),
        *[read(f':l{d}',ARC_DATA+i) for i,d in enumerate((22,23,25,20,24,28))],
        read(':l26',PX),'val_sub :l26 :l22',read(':l27',PY),'val_sub :l27 :l23',
        *curvature(),'mission_cam_get_position 36','init_position 37','init_position 39',
        'assign :l5 0','assign :l33 0',*cond('gt :l8 0','assign :l33 1'),
        f'try_for_range :l6 0 {ARC_STEPS+1}','set_fixed_point_multiplier 100',
        'store_mul :l29 :l21 :l6',f'val_div :l29 {ARC_STEPS}',
        *[v for axis,component,base in [('x',26,22),('y',27,23),('z',24,25)] for v in (
            f'store_mul :l30 :l{component} :l29','val_div :l30 :l20',f'val_add :l30 :l{base}',
            *([*fall(':l29',':l31'),'val_sub :l30 :l31'] if axis=='z' else []),
            f'position_set_{axis} 37 :l30')],
        'position_transform_position_to_local 38 36 37','position_get_y :l32 38',
        'assign :l51 0','try_begin','gt :l32 120','copy_position 35 37','position_move_z 35 12 1',
        'position_has_line_of_sight_to_position 36 35',
        'set_fixed_point_multiplier 1000','position_get_screen_projection 38 37',
        'position_get_x :l11 38','position_get_y :l12 38',
        'is_between :l11 1 999','is_between :l12 80 690',
        'store_sub :l42 :l11 :l40','store_sub :l43 :l12 :l41',
        'val_mul :l42 :l42','val_mul :l43 :l43','val_add :l42 :l43',
        'try_begin','eq :l8 0','is_between :l6 24 32','!ge :l42 1156','assign :l51 -1',
        E,'store_mul :l51 :l12 1000','val_add :l51 :l11','end_try','end_try',
        # 0 breaks the strip, -1 skips a short chord without breaking the tip.
        f'store_add :l52 :l6 {ARC_PIXELS}',
        *cond('!'+check(':l52',':l51'),write(':l52',':l51'),'assign :l50 1'),'end_try',
        'try_begin','eq :l50 1','set_fixed_point_multiplier 1000',
        # When both halves project onto each other, keep the descending path dominant.
        'assign :l58 0',read(':l59',ARC_PIXELS),read(':l60',ARC_PIXELS+ARC_STEPS),
        *cond('gt :l59 0','gt :l60 0','store_mod :l59 :l59 1000','store_mod :l60 :l60 1000',
              'val_sub :l59 :l60','val_abs :l59','!gt :l59 64','assign :l58 1'),
        f'try_for_range :l6 0 {ARC_STEPS+1}',f'store_add :l52 :l6 {ARC_PIXELS}',read(':l51',':l52'),
        'assign reg22 66','assign reg23 175',
        *cond('eq :l58 1','!gt :l6 16','eq :l8 0','assign reg22 30','assign reg23 89'),
        'try_begin','gt :l51 0','store_div :l12 :l51 1000','store_mod :l11 :l51 1000',
        *cond('eq :l5 1','call_script aafs_line :l14 :l15 :l11 :l12 :l33 :l6',
              f'eq :l6 {ARC_STEPS}','call_script aafs_tip :l14 :l15 :l11 :l12 :l8'),
        'assign :l14 :l11','assign :l15 :l12','assign :l5 1',
        E,'eq :l51 0','assign :l5 0','assign reg14 0','end_try','end_try','call_script aafs_trim reg10','end_try',
        'end_try',E,check(ARC_ACTIVE,1),'call_script aafs_trim 0',write(ARC_ACTIVE,0),'end_try',
        'set_fixed_point_multiplier 100']


PANEL_STATE = ARC_PIXELS + ARC_STEPS + 1
PANEL_FIELDS = (DIV, SIZE, REASON, RANGE, DZ, OK, BLOCK, FRIEND, SKIP)


def panel_init(mesh):
    out=[]
    def add(x,y,w,h,ink,caption=None):
        if caption:
            out.append(f'create_text_overlay :l26 {aq(caption)} 65552')
        else:
            out.extend([f'create_mesh_overlay :l26 {mesh}','overlay_set_alpha :l26 247'])
        out.extend([f'overlay_set_color :l26 {ink}',f'position_set_x 1 {w}',f'position_set_y 1 {h}',
            'overlay_set_size :l26 1',f'position_set_x 1 {x}',f'position_set_y 1 {y}',
            'overlay_set_position :l26 1','overlay_set_display :l26 0'])
    add(390,80,18000,5050,0x010505)
    out.append(write(BASE_OV,':l26'))
    for i in range(3):
        add(395+i*117,84,5650,1440,0x091719)
        add(451+i*117,89,815,815,0xFFE5AD,'cancel')
    for k,y in [('title',160),('range',139),('stats',117)]:
        add(570,y,785,785,0xFFF3D3,k)
    add(500,400,950,950,0xFFE08B,'mark')
    return cond(*cam(),write(STATE,0),write(DOWN,0),write(BASE_OV,-1),write(ARC_ACTIVE,0),write(PANEL_STATE,-1),
        'store_and :l29 rtc_fl 16','gt :l29 0','set_fixed_point_multiplier 1000',
        *out,*arc_pool(mesh))


def target(pos=42):
    return [f'init_position {pos}',*[s for axis,k in zip('xyz',(PX,PY,PZ))
        for s in (read(':l87',k),f'position_set_{axis} {pos} :l87')]]


def ray(origin, end, direction=43):
    # Positions in cm. Z rotation is positive to the left.
    return [f'get_distance_between_positions :l40 {origin} {end}',
        f'copy_position 44 {end}',
        *[op for i,axis in enumerate('xyz',41) for op in (
            f'position_get_{axis} :l{i} {end}',f'position_get_{axis} :l49 {origin}',
            f'val_sub :l{i} :l49')],
        'position_set_z 44 :l49',f'get_distance_between_positions :l44 {origin} 44',
        'val_mul :l41 -1',
        'set_fixed_point_multiplier 1000','store_atan2 :l45 :l41 :l42',
        'store_atan2 :l46 :l43 :l44',f'init_position {direction}',
        f'position_copy_origin {direction} {origin}',f'position_rotate_z_floating {direction} :l45',
        f'position_rotate_x_floating {direction} :l46','set_fixed_point_multiplier 100']


def select_target():
    return [*cam(),'assign reg0 0','set_fixed_point_multiplier 100',
        write(18440,1),'call_script rtc_ground','eq reg0 1','assign reg0 0',write(18440,2),
        'mission_cam_get_position 40','copy_position 41 57',*ray(40,41),
        write(18441,':l40'),write(18442,':l45'),write(18443,':l46'),
        # Query uninterrupted short segments. Never continue past a nearer hit.
        *cond('is_between :l40 1 100001',write(18440,3),'val_add :l40 250',
            'store_add :l50 :l40 799','val_div :l50 800','assign :l51 0',
            'try_for_range :l52 0 :l50','eq :l51 0',
            'assign :l53 :l40','val_min :l53 800','val_add :l53 1',
            'try_begin','cast_ray :l2 42 43 :l53','assign :l51 1',
            write(18444,':l2'),write(18440,4),write(18433,':l52'),
            'get_distance_between_positions :l54 43 42',write(18434,':l54'),
            E,'val_sub :l40 800','position_move_y 43 800 0','end_try','end_try',
            'eq :l51 1','eq :l2 -1',
            'get_distance_between_positions :l8 42 57',write(18445,':l8'),
            '!gt :l8 100',write(18440,5),
            'get_scene_boundaries 40 41',
            *[s for axis,k in zip('xyz',(PX,PY,PZ)) for s in
               (f'position_get_{axis} :l3 42', *([f'position_get_{axis} :l4 40',
               f'position_get_{axis} :l5 41','is_between :l3 :l4 :l5'] if axis!='z' else []),
               write(k,':l3'))],
            'copy_position 45 42','position_move_z 45 100 0',
            *[s for axis,k in zip('xyz',(NX,NY,NZ)) for s in
              (f'position_get_{axis} :l3 45', read(':l4',k-NX+PX),'val_sub :l3 :l4',write(k,':l3'))],
            'store_current_scene :l4',write(SCENE,':l4'),write(STATE,2),write(EXPIRES,0),write(LAST,-1000),
            write(CURSOR,0),write(RANGE,0),write(DZ,0),write(REPRESENTATIVE,-1),write(OK,0),write(SENT,0),write(CANCEL,0),write(UNKNOWN,0),
            write(BLOCK,0),write(FRIEND,0),read(':l4',SIZE),write(SKIP,':l4'),
            'assign reg0 1')]


def visible():
    return [*cam(),'assign reg0 0','set_fixed_point_multiplier 100',*target(),
        'position_move_z 42 12 1','mission_cam_get_position 40',
        'position_transform_position_to_local 41 40 42',
        'position_get_y :l2 41',*cond('gt :l2 100','store_current_scene :l3',check(SCENE,':l3'),
         'position_has_line_of_sight_to_position 40 42',
         'set_fixed_point_multiplier 1000','position_get_screen_projection 41 42',
         'position_get_x :l4 41','position_get_y :l5 41','is_between :l4 20 980',
         'is_between :l5 85 675','try_begin','is_between :l4 375 765','!ge :l5 194',
         E,'call_script rtc_ui_zone :l4 :l5','assign :l8 reg0','assign reg0 0','eq :l8 0',read(':l6',BASE_OV),'val_add :l6 10',
         'try_begin','gt :l4 712','val_sub :l4 88',E,'val_add :l4 88','end_try',
         'position_set_x 41 :l4','overlay_set_position :l6 41','overlay_set_display :l6 1','assign reg0 1','end_try'),
         'set_fixed_point_multiplier 100']


def high_speed():
    # Only for the isolated point order. R in cm, H = dz/R, D = R/100m.
    # Fixed tangent 1.5. Fit of quadratic drag (k=.002) in horizontal space:
    # dp/du=-q, dlog(q)/du=.004 R_metres hypot(1,p), q=g R_metres/vx^2.
    # v^2=(9.81*3.25/2)*R_metres/(1.5-H)*[1+D*C(D,H)].
    return ['store_mul :l24 :l20 3','val_div :l24 2','store_sub :l28 :l24 :l21',
        'store_mul :l50 :l21 10000','val_div :l50 :l20',
        'store_mul :l51 :l20 41','val_div :l51 10000','val_add :l51 259',
        'val_mul :l51 :l20','val_div :l51 10000','val_add :l51 1806',
        'store_mul :l52 :l50 221','store_mul :l53 :l20 30',
        'val_add :l52 :l53','val_div :l52 10000','val_add :l52 149',
        'val_mul :l52 :l50','val_div :l52 10000','val_add :l51 :l52',
        'val_mul :l51 :l20','val_div :l51 10000','val_add :l51 10000',
        'store_sub :l52 15000 :l50','store_mul :l53 :l20 15941',
        'val_div :l53 :l52','val_mul :l53 :l51','val_div :l53 10',
        'is_between :l53 2890000 19360001','store_sqrt reg7 :l53',
        'is_between reg7 17000 44001']


def curvature():
    # Identical coefficients for the UI, safety sweep and live release.
    return ['store_sub :l54 :l24 :l28','val_mul :l54 10000','val_div :l54 :l20',
        'store_mul :l55 :l54 360','val_div :l55 10000','val_add :l55 267',
        'val_mul :l55 :l54','store_mul :l56 :l20 42','val_sub :l55 :l56',
        'val_div :l55 10000','val_add :l55 1802',
        'store_mul :l56 :l20 192','store_mul :l57 :l54 492','val_sub :l56 :l57',
        'val_div :l56 10000','val_sub :l56 660']


def fall(distance, out):
    # Total drop times u^2 * [1 - D*(1-u)*(c0+c1*u+.0457*u^2)].
    return [f'store_mul :l64 {distance} 10000','val_div :l64 :l20',
        'store_mul :l65 :l64 457','val_div :l65 10000','val_add :l65 :l56',
        'val_mul :l65 :l64','val_div :l65 10000','val_add :l65 :l55',
        f'store_sub :l66 :l20 {distance}','val_mul :l65 :l66','val_div :l65 10000',
        'store_sub :l65 10000 :l65',f'store_mul {out} :l64 :l64',
        f'val_div {out} 10000',f'val_mul {out} :l65',f'val_div {out} 10000',
        f'val_mul {out} :l28',f'val_add {out} 5000',f'val_div {out} 10000']


OUTSIDE, SWEEP, EXPIRES = 1276, 18438, 18439


def bounds_preview():
    # A short-lived broad phase for previews only. Launch checks ignore OUTSIDE.
    return [*cam(),'set_fixed_point_multiplier 100',*bump(SWEEP),read(':l2',SWEEP),
        'store_mission_timer_a_msec :l3','val_add :l3 300',write(EXPIRES,':l3'),
        read(':l4',PX),read(':l5',PY),'assign :l6 :l4','assign :l7 :l5',read(':l8',SIZE),
        'try_for_range :l10 0 :l8',f'store_add :l11 :l10 {ROSTER}',read(':l12',':l11'),
        'agent_is_active :l12','agent_get_position 44 :l12',
        'position_get_x :l13 44','position_get_y :l14 44',
        'val_min :l4 :l13','val_min :l5 :l14','val_max :l6 :l13','val_max :l7 :l14','end_try',
        'val_sub :l4 1200','val_sub :l5 1200','val_add :l6 1201','val_add :l7 1201',
        'try_for_agents :l12','agent_is_alive :l12','agent_get_position 44 :l12',
        'position_get_x :l13 44','position_get_y :l14 44',
        '!or:is_between :l13 :l4 :l6','!is_between :l14 :l5 :l7',
        'agent_get_speed 45 :l12','position_get_length :l15 45','eq :l15 0',
        write(OUTSIDE,':l2',':l12'),'end_try']


def solve():
    # reg0: 0 clear, 1 obstructed, 2 allied risk, 3 not ready. 48 remains launch transform.
    return ['store_script_param_1 :l3','store_script_param_2 :l2',*cam(),
        'assign reg0 3','assign reg1 -1','assign reg3 0','set_fixed_point_multiplier 100',write(1275,1,':l3'),
        *cond('agent_is_active :l3','agent_is_alive :l3','!agent_is_routed :l3',
          'agent_get_attack_action :l6 :l3','eq :l6 0',write(1275,2,':l3'),
          'agent_get_defend_action :l6 :l3','!gt :l6 0',
          'agent_get_animation :l6 :l3 1',*cond('eq :l2 1','val_sub :l6 179'),'eq :l6 -1',
          'agent_get_wielded_item :l6 :l3 0','eq :l6 1111',write(1275,3,':l3'),
          'agent_get_speed 40 :l3','position_get_length :l6 40','!gt :l6 15',
          'store_mission_timer_a_msec :l6',read(':l5',COOL,':l3'),'ge :l6 :l5',
          write(1275,4,':l3'),'agent_get_position 40 :l3','agent_get_troop_id :l7 :l3',
          'store_skill_level :l8 33 :l7','eq :l8 13','store_proficiency_level :l8 :l7 3','eq :l8 440','agent_get_ranged_damage_modifier :l8 :l3','eq :l8 100',
          *target(),'try_begin','eq :l2 1','agent_get_bone_position 40 :l3 14 1',
          E,'position_move_z 40 147 1','end_try',*ray(40,42,48),
          write(1275,5,':l3'),'assign reg0 1','is_between :l44 3800 12201','is_between :l43 -1800 1801',
          write(1275,6,':l3'),'assign :l20 :l44','assign :l21 :l43','assign :l22 :l45',
          'store_div reg1 :l20 100','store_div reg2 :l21 100',
          *high_speed(),*curvature(),'set_fixed_point_multiplier 1000',
          'store_atan2 :l25 :l24 :l20','init_position 48','position_copy_origin 48 40',
          'position_rotate_z_floating 48 :l22','position_rotate_x_floating 48 :l25',
          'init_position 47','position_copy_origin 47 40','position_rotate_z_floating 47 :l22',
          'set_fixed_point_multiplier 100','agent_get_team :l10 :l3','assign :l11 0',
          'assign reg3 :l20','assign reg4 :l24','assign reg5 :l28','assign reg6 :l20',
          'copy_position 46 47','store_div :l38 :l20 2','position_move_y 46 :l38 0',
          'val_add :l38 15000',*cond('eq :l2 1','assign :l38 100000'),
          'assign :l70 -1',*cond('eq :l2 2','store_mission_timer_a_msec :l71',
              read(':l72',EXPIRES),'gt :l72 :l71',read(':l70',SWEEP)),
          'try_for_agents :l12 46 :l38 1','eq :l11 0',
          'or:eq :l70 -1','!'+check(OUTSIDE,':l70',':l12'),'agent_is_alive :l12','!eq :l12 :l3',
          '!eq :l12 rtc_ag','agent_get_position 41 :l12','position_transform_position_to_local 44 47 41',
          'position_get_y :l14 44','ge :l14 -955', # farther behind than melee and the safety corridor
          'position_get_x :l13 44','val_abs :l13',
          'try_begin','agent_is_human :l12','agent_get_team :l16 :l12','teams_are_enemies :l10 :l16',
          'get_distance_between_positions :l17 40 41','!gt :l17 950','assign :l11 3',
          E,'!or:agent_is_human :l12','agent_is_ally :l12','store_add :l16 :l20 400',
          'agent_get_speed 45 :l12','position_get_length :l17 45',
          'store_mul :l58 :l17 9','val_add :l16 :l58','is_between :l14 -125 :l16',
          'or:gt :l17 0','!gt :l13 180',
          'store_sub :l59 :l20 :l14','val_abs :l59','store_add :l60 :l58 400',
          *cond('!gt :l59 :l60','!gt :l13 :l60','gt :l17 0','assign :l11 2','assign reg6 :l20'),
          'eq :l11 0',
          'store_mul :l18 :l17 :l14','val_div :l18 650','val_max :l18 0',
          'val_add :l18 180','!gt :l13 :l18','store_sub :l16 :l20 :l14',
          'try_begin','!gt :l16 350','assign :l11 2',E,
          'store_mul :l19 :l24 :l14','val_div :l19 :l20',*fall(':l14',':l29'),
          'position_get_z :l15 44','val_sub :l19 :l29','val_sub :l19 :l15','is_between :l19 -65 351','assign :l11 2',
          'end_try',*cond('eq :l11 2','assign reg6 :l14','val_min reg6 :l20'),
          'end_try','end_try','assign reg0 :l11','eq :l11 0',
          write(1275,7,':l3'),'copy_position 41 47','assign :l38 0','assign :l39 0','store_add :l30 :l20 99','val_div :l30 100','val_add :l30 1',
          'try_for_range :l31 1 :l30','eq :l11 0','store_mul :l32 :l31 100','val_min :l32 :l20',
          'store_mul :l33 :l24 :l32','val_div :l33 :l20',*fall(':l32',':l34'),'val_sub :l33 :l34',
          'copy_position 45 47','position_move_y 45 :l32 0','position_move_z 45 :l33 1',
          'store_sub :l40 :l32 :l38','store_sub :l41 :l33 :l39','assign :l38 :l32','assign :l39 :l33',
          'copy_position 46 47','position_copy_origin 46 41',
          'set_fixed_point_multiplier 1000','store_atan2 :l42 :l41 :l40',
          'position_rotate_x_floating 46 :l42','set_fixed_point_multiplier 100',
          'get_distance_between_positions :l40 41 45','val_add :l40 1',*bump(RAYS),
          'try_begin','cast_ray :l36 49 46 :l40',
          'get_distance_between_positions :l37 49 42','!or:eq :l36 -1','gt :l37 125','assign :l11 1','assign reg6 :l32',
          'end_try','copy_position 41 45','end_try',write(1275,8,':l3'),'assign reg0 :l11')]


def preview():
    # Publish only completed snapshots. Never use cached clearance for a launch.
    return [*cam(),'store_mission_timer_a_msec :l10',read(':l2',LAST),
        'store_sub :l11 :l10 :l2','try_begin','ge :l11 600',read(':l2',CURSOR),read(':l4',SIZE),
        'is_between :l4 1 301',
        *cond('eq :l2 0',write(BEGIN,':l10'),write(BEST_SCORE,2000000000),
              write(BEST_ID,-1),write(BEST_RANGE,0),write(BEST_DZ,0),*[write(ACC+i,0) for i in range(4)]),
        'store_add :l5 :l2 1','val_min :l5 :l4',
        'try_for_range :l6 :l2 :l5',
        f'store_add :l7 :l6 {ROSTER}',read(':l3',':l7'),
        'try_begin','agent_is_active :l3','agent_is_alive :l3',
        'call_script aafs_equipment :l3','eq reg0 1','call_script aafs_solve :l3 2','assign :l8 reg0',
        *cond('ge reg1 0','agent_get_position 44 :l3',
          'position_get_x :l14 44','position_get_y :l15 44',
          read(':l16',CENTER_X),'val_sub :l14 :l16',read(':l16',CENTER_Y),'val_sub :l15 :l16',
          'val_div :l14 10','val_div :l15 10','val_mul :l14 :l14','val_mul :l15 :l15',
          'val_add :l14 :l15',*cond('!eq :l8 0','val_add :l14 1000000000'),
          read(':l16',BEST_SCORE),read(':l17',BEST_ID),
          'or:gt :l16 :l14','eq :l16 :l14','or:gt :l16 :l14','gt :l17 :l3',
          write(BEST_SCORE,':l14'),write(BEST_ID,':l3'),write(BEST_RANGE,'reg1'),write(BEST_DZ,'reg2'),
          *[op for j,axis in enumerate('xyz') for op in
            (f'position_get_{axis} :l18 40',write(ARC_WIP+j,':l18'))],
          *[write(ARC_WIP+3+j,r) for j,r in enumerate(('reg3','reg4','reg5',':l8','reg6'))]),
        E,'assign :l8 3','end_try',
        f'val_add :l8 {ACC}',*bump(':l8'),*bump(CURSOR),'end_try',
        check(CURSOR,':l4'),write(CURSOR,0),write(LAST,':l10'),
        read(':l6',BEGIN),'val_sub :l10 :l6',write(LAG,':l10'),
        *[op for i in range(8) for op in (read(':l6',ARC_WIP+i),
            *cond('!'+check(ARC_DATA+i,':l6'),write(ARC_REDRAW,1)),write(ARC_DATA+i,':l6'))],
        read(':l6',BEST_ID),*cond('!'+check(REPRESENTATIVE,':l6'),write(ARC_REDRAW,1)),
        *[op for a,b in ((BEST_ID,REPRESENTATIVE),(BEST_RANGE,RANGE),(BEST_DZ,DZ))
          for op in (read(':l6',a),write(b,':l6'))],
        *[op for i,k in enumerate((OK,BLOCK,FRIEND,SKIP))
          for op in (read(':l6',ACC+i),write(k,':l6'))],'end_try']


def validate_input():
    # Keep expensive membership checks off the same tick as preview solves.
    # A click and every preparation frame still revalidate the complete roster.
    return ['store_script_param_1 :l3',*cam(),'assign reg0 0',write(CHANGED,0),
        'store_mission_timer_a_msec :l11',read(':l10',RECHECK),
        'try_begin','or:key_clicked 224','eq :l3 3',
        'val_add :l11 300',write(RECHECK,':l11'),'call_script aafs_validate 0',
        E,'ge :l11 :l10','val_add :l11 300',write(RECHECK,':l11'),
        'assign :l12 0',*cond('eq :l3 2','assign :l12 2',write(CHANGED,1)),
        'call_script aafs_validate :l12','end_try']


def prepare():
    return ['store_script_param_1 :l2',*cam(),'agent_get_team :l0 :l9',read(':l1',DIV),
        'store_mission_timer_a_msec :l10',write(LAST,':l10'),
        *[write(k,0) for k in (OK,BLOCK,FRIEND,SKIP)],*members(),
        'call_script aafs_solve :l3 0','assign :l4 reg0',write(RESULT,':l4',':l3'),
        'try_begin','eq :l4 0',*bump(OK),*cond('eq :l2 1',
           'call_script aafs_equipment :l3','eq reg0 1',write(BOW_SLOT,'reg1',':l3'),
           write(BAG_SLOT,'reg2',':l3'),write(AMMO,'reg3',':l3'),write(PENDING,1,':l3'),
           write(READY,':l10',':l3'),'copy_position 42 48','position_move_y 42 1600 0','agent_set_look_target_position :l3 42',
           'agent_set_animation :l3 178 1'),
        E,'eq :l4 1',*bump(BLOCK),E,'eq :l4 2',*bump(FRIEND),E,*bump(SKIP),'end_try',
        'end_try',*cond('eq :l2 1',f'agent_slot_ge :l9 {OK} 1',write(STATE,3),write(CLOCK,':l10'))]


def drop_draw():
    # Never replace a native attack or a later animation on either channel.
    return [write(PENDING,0,':l3'),*cond('agent_is_active :l3','agent_is_alive :l3',
        'agent_get_animation :l77 :l3 1','eq :l77 178','agent_get_attack_action :l77 :l3',
        'eq :l77 0','agent_get_defend_action :l77 :l3','!gt :l77 0',
        'agent_set_animation :l3 175 1'),*bump(CANCEL)]


def release():
    # Last check and a single synchronous operation. No control lock survives the call.
    return ['store_script_param_1 :l3',*cam(),write(PENDING,0,':l3'),
        'try_begin','call_script aafs_equipment :l3','eq reg0 1',check(BOW_SLOT,'reg1',':l3'),
        check(BAG_SLOT,'reg2',':l3'),check(AMMO,'reg3',':l3'),
        'agent_get_wielded_item_slot_no :l4 :l3 0','eq :l4 reg1',
        'assign :l5 reg2','assign :l6 reg3','call_script aafs_solve :l3 1',write(RESULT,'reg0',':l3'),'eq reg0 0',
        'assign :l8 reg7',write(REQUEST_SPEED,':l8',':l3'),write(CREATED,0,':l3'),write(OWN,1,':l3'),
        'store_mission_timer_a_msec :l7','val_add :l7 2800',write(COOL,':l7',':l3'),
        'agent_set_animation :l3 179 1',
        'set_fixed_point_multiplier 1000','add_missile :l3 48 :l8 itm_long_bow 0 itm_arrows 0',
        write(OWN,0,':l3'),'set_fixed_point_multiplier 100',
        'try_begin',check(CREATED,1,':l3'),'agent_get_ammo_for_slot :l4 :l3 :l5','eq :l4 :l6',
        'agent_get_item_slot :l4 :l3 :l5','eq :l4 1138','val_sub :l6 1',
        'agent_set_item_slot_ammo :l3 :l5 :l6','agent_get_ammo_for_slot :l4 :l3 :l5',
        'eq :l4 :l6',*bump(SENT),E,*bump(UNKNOWN),'end_try',E,*drop_draw(),'end_try']


def callback():
    return ['store_trigger_param_1 :l0',*cond('ge :l0 0','agent_is_active :l0',
        'store_mission_timer_a_msec :l7','val_add :l7 2800',write(COOL,':l7',':l0'),
        check(OWN,1,':l0'),'store_trigger_param :l1 2','eq :l1 1111',
        'store_trigger_param :l1 3','eq :l1 0','store_trigger_param :l1 4','eq :l1 1138',
        'store_trigger_param :l1 5','eq :l1 0','store_trigger_param :l1 6','ge :l1 0',
        write(MISSILE_ID,':l1',':l0'),'store_mission_timer_a_msec :l7',write(LAUNCHED_AT,':l7',':l0'),read(':l1',CREATED,':l0'),'val_add :l1 1',write(CREATED,':l1',':l0'))]


def settle():
    return [*cam(),read(':l1',DIV),'agent_get_team :l0 :l9','store_mission_timer_a_msec :l10',
       # Spread the release over at most 16 eligible frames at full strength.
       # Keep the original three-per-frame limit for small divisions.
       read(':l13',SIZE),'val_add :l13 15','val_div :l13 16','val_max :l13 3','val_min :l13 19',
       'assign :l11 0','assign :l12 0',*members(),check(PENDING,1,':l3'),
       'val_add :l11 1',read(':l4',READY,':l3'),'store_sub :l4 :l10 :l4',
       'try_begin','agent_get_attack_action :l5 :l3','!eq :l5 0',*drop_draw(),
       E,'gt :l4 2400',*drop_draw(),
       E,'ge :l4 1320','!ge :l12 :l13','val_add :l12 1','call_script aafs_release :l3',
       'end_try','end_try',*cond('eq :l11 0',write(STATE,4))]


def overlay(index):
    return [read(':l60',BASE_OV),f'val_add :l60 {index}']


def label(index,key):
    return [*overlay(index),f'str_store_string 7 {aq(key)}','overlay_set_text :l60 7']


def show():
    return [*cam(),'try_begin',f'agent_slot_ge :l9 {BASE_OV} 0',read(':l1',STATE),
        'set_fixed_point_multiplier 1000',
        # Overlay 10 is world-projected. Clear and reproject even if the
        # counters have not changed or the camera has left the target.
        *overlay(10),'overlay_set_display :l60 0',
        'try_begin','eq :l1 2',check(PANEL_STATE,2),
        *[op for j,slot in enumerate(PANEL_FIELDS,1) for op in
          (read(':l4',slot),check(PANEL_STATE+j,':l4'))],
        E,write(PANEL_STATE,':l1'),*cond('eq :l1 2',*[op
          for j,slot in enumerate(PANEL_FIELDS,1) for op in
          (read(':l4',slot),write(PANEL_STATE+j,':l4'))]),
        'try_for_range :l2 0 10',*overlay(':l2'),'assign :l3 0',
        *cond('gt :l1 0','!ge :l2 10','assign :l3 1',
           *cond('is_between :l2 3 5','!eq :l1 2','assign :l3 0'),
           *cond('is_between :l2 5 7','ge :l1 4','assign :l3 0'),
           *cond('eq :l2 9','!eq :l1 2','assign :l3 0')),
        'overlay_set_display :l60 :l3','end_try',
        *cond('gt :l1 0',read('reg1',DIV),'val_add reg1 1',read('reg2',SIZE),*label(7,'title'),
            *label(2,'cancel'),*label(4,'again'),*label(6,'fire'),*overlay(5),'overlay_set_color :l60 1315860',
            'try_begin','eq :l1 1',*label(8,'pick'),*cond(check(REASON,7),*label(8,'aim')),
            E,'eq :l1 2',read('reg3',RANGE),read('reg4',DZ),'try_begin','gt reg3 0',*label(8,'range'),E,check(REASON,7),*label(8,'hidden'),E,*label(8,'scan'),'end_try',
            read('reg5',OK),read('reg6',BLOCK),read('reg7',FRIEND),read('reg8',SKIP),
            *label(9,'stats'),*cond('gt reg5 0',*overlay(5),'overlay_set_color :l60 1994563'),
            E,'eq :l1 3',*label(8,'wait'),*label(6,'wait'),
            E,'eq :l1 4',*label(7,'total'),*label(2,'done'),read('reg5',SENT),
            read('reg6',BLOCK),read('reg7',FRIEND),'val_add reg6 reg7',read('reg7',SKIP),
            'val_add reg6 reg7',read('reg7',CANCEL),read('reg8',UNKNOWN),*label(8,'result'),
            E,'eq :l1 5',*label(2,'return'),read(':l2',REASON),*label(7,'button'),
            *[v for i,k in enumerate(('choose','field','manual','hold','mixed','invalid','aim','capacity'),1)
              for v in cond(f'eq :l2 {i}', *label(8,k))],'end_try'),
        'end_try','call_script aafs_arc','end_try',
        'set_fixed_point_multiplier 100']


def cancel():
    return [*cam(),*cond(check(STATE,3),'try_for_agents :l3',check(PENDING,1,':l3'),
          *drop_draw(),'end_try'),
        write(DOWN,0),write(STATE,0),'assign rtc_ldn 0']


def pending_preview():
    return [write(EXPIRES,0),write(OK,0),write(BLOCK,0),write(FRIEND,0),read(':l78',SIZE),write(SKIP,':l78'),
            write(RANGE,0),write(DZ,0),write(CURSOR,0),write(REPRESENTATIVE,-1),write(LAST,-1000)]


def input_ops():
    return [*[f'store_script_param :l{i} {i+1}' for i in range(3)],*cam(),read(':l3',STATE),
      'store_application_time :l4',read(':l5',FRAME),write(FRAME,':l4'),'val_sub :l4 :l5',
      *cond('gt :l4 200',write(DOWN,0)),
      'try_begin','or:key_clicked 1','or:key_clicked 225','or:key_clicked 226',
      *[f'or:game_key_clicked {k}' for k in (85,86,90,91)],'game_key_clicked 92',
      'call_script aafs_cancel','agent_set_slot :l9 3099 3',
      E,'is_between :l3 1 4','call_script aafs_validate_input :l3','gt reg0 0',
      'assign :l6 reg0','call_script aafs_cancel',write(REASON,':l6'),write(STATE,5),
      E,'key_clicked 224',write(DOWN,0),write(18446,':l0'),write(18447,':l1'),write(18448,':l2'),*bump(18449),
      'try_begin','is_between :l1 84 113','is_between :l0 395 508',
      'call_script aafs_cancel',*cond('!eq :l3 4','agent_set_slot :l9 3099 3'),
      E,'eq :l3 2','is_between :l1 84 113','is_between :l0 512 625',write(STATE,1),*pending_preview(),write(REASON,0),
      E,'eq :l3 2','is_between :l1 84 113','is_between :l0 629 742',
      'call_script aafs_visible','eq reg0 1',f'agent_slot_ge :l9 {OK} 1',
      'call_script aafs_prepare 1',
      E,'eq :l3 1','eq :l2 0','!key_is_down 42','!key_is_down 54',
      'try_begin','is_between :l0 390 750','is_between :l1 80 181',E,write(DOWN,1),write(MX,':l0'),write(MY,':l1'),'end_try','end_try',
      E,check(DOWN,1),read(':l6',MX),read(':l7',MY),'val_sub :l6 :l0','val_sub :l7 :l1',
      'val_abs :l6','val_abs :l7','val_add :l6 :l7',
      'try_begin','or:gt :l6 6','!or:eq :l2 0','or:key_is_down 42','key_is_down 54',write(DOWN,0),
      E,'!key_is_down 224',write(DOWN,0),write(REASON,7),'call_script aafs_target',*cond('eq reg0 1',write(REASON,0)),'end_try',
      E,'eq :l3 2','try_begin','call_script aafs_visible','eq reg0 1',
      write(REASON,0),*cond(check(CHANGED,0),
        'store_mission_timer_a_msec :l25',read(':l26',LAST),'val_sub :l25 :l26','ge :l25 600',
        'try_begin','store_mission_timer_a_msec :l25',read(':l26',EXPIRES),
        'ge :l25 :l26','call_script aafs_bounds',E,'call_script aafs_preview','end_try'),E,write(REASON,7),*pending_preview(),'end_try',
      E,'eq :l3 3','try_begin','call_script aafs_visible','eq reg0 1','call_script aafs_settle',
      E,'call_script aafs_cancel','end_try','end_try','set_fixed_point_multiplier 100']


def aafs_scripts(R):
    return dict(aafs_equipment=equipment(),aafs_validate=validate_card(R),aafs_cancel=cancel(),
        aafs_target=select_target(), aafs_visible=visible(),aafs_bounds=bounds_preview(),aafs_solve=solve(),
        aafs_prepare=prepare(),aafs_preview=preview(),aafs_validate_input=validate_input(),aafs_release=release(),aafs_created=callback(),
        aafs_arc=arc_draw(),aafs_quad=arc_quad(),aafs_edge=arc_edge(),aafs_line=arc_line(),aafs_tip=arc_tip(),aafs_trim=arc_trim(),
        aafs_show=show(),aafs_settle=settle(),aafs_input=input_ops(),
        aafs_open=[*cam(),'try_begin','store_and :l6 rtc_fl 16','gt :l6 0','assign rtc_ldn 0','call_script aafs_validate 1',write(REASON,'reg0'),
         'try_begin','eq reg0 0',write(STATE,1),E,write(STATE,5),'end_try',
         *pending_preview(),write(ARC_REDRAW,1),write(RECHECK,0),write(DOWN,0),write(3099,0),write(3101,0),write(3102,0),write(4463,1),'end_try'])


def build_field(src, dest, enabled=True):
    """Build isolated deltas only, never deploy into Modules."""
    import rtc_intra as I
    from pf_settings import font_ok
    src,dest=src.resolve(),dest.resolve()
    if not __debug__ or dest.exists() or not dest.is_relative_to((TRIAL.parent/'03').resolve()) or src in dest.parents:
        raise ValueError('New isolated output under build/aafs/03 required')
    for file, expected in UI8.items():
        if digest(src/file)!=expected:
            raise ValueError('Unexpected ui8 input '+file)
    names=I.load_names(str(src))
    mod=I.H.Module(str(src),names)
    table=mod.scripts()
    def orig(k):
        return mod.sym(table[k][2])
    outputs={}
    edits=[]
    if enabled:
        updates=menu_ops(I,mod,orig)
        new=aafs_scripts(I.R)
        updates['rtc_cam_off']=['call_script aafs_cancel',*orig('rtc_cam_off')]
        for k in ('rtc_kd_click','rtc_card_click','rtc_volley_keys','rtc_un_split'):
            if k=='rtc_volley_keys':
                continue
            updates[k]=['call_script aafs_cancel',*orig(k)]
        for key in new:
            if key in names['script']:
                raise ValueError(key)
            names['script'].append(key)
        def rows(f):
            return (src/f).read_bytes().splitlines(True)
        qrows=rows('quick_strings.txt')
        for k,v in TXT.items():
            if not font_ok(v) or aq(k) in names['qstr']:
                raise ValueError(k+': '+v)
            names['qstr'].append(aq(k))
            qrows.append((aq(k)+' {!}'+v.replace(' ','_')+'\r\n').encode('utf8'))
        qrows[0]=f'{len(names["qstr"])}\r\n'.encode()
        outputs['quick_strings.txt']=qrows
        def encode(lines,name):
            op=I.H.assemble(lines,mod,name)
            out=mod.sym(op)
            if out!=lines:
                raise ValueError(name,next((a,b) for a,b in zip(lines,out) if a!=b))
            depth=0
            for s in lines:
                if s.startswith('try_'): depth+=1
                elif s=='end_try': depth-=1
                elif s==E and depth==0:raise ValueError(name+' loose else')
                if depth<0:raise ValueError(name+' loose end')
            if depth:raise ValueError(name+' open block')
            return (' '+' '.join(I.block_tokens(op))+' \r\n').encode()
        scr=rows('scripts.txt')
        for n,seq in updates.items():
            scr[I.row_of(scr,n)+1]=encode(seq,n)
            edits.append(n)
        for n,seq in new.items():
            scr.extend([(n+' -1\r\n').encode(),encode(seq,n)])
        scr[1]=f'{len(names["script"])}\r\n'.encode()
        outputs['scripts.txt']=scr
        pres=rows('presentations.txt')
        white=[s.split()[0] for s in rows('meshes.txt') if s.startswith(b'mesh_')].index(b'mesh_white_plane')
        for event in (-60,-61):
            j=I.row_of(pres,I.R.CAM)+1+(-60-event)
            tokens=pres[j].decode().split()
            op,end=I.parse_block(tokens,1)
            assert float(tokens[0])==event and end==len(tokens)
            ops=mod.sym(op)
            if event==-60:
                I.sub(ops,'try_for_range :l21 0 7',['try_for_range :l21 0 8'])
                ops.extend(panel_init(white))
            else:
                assert ops[612:615]==['try_begin','key_clicked 224','assign rtc_ldn 0']
                assert ops[751:755]==['call_script rtc_click :l17 :l23','end_try','end_try','end_try']
                ops[612:755]=['try_begin','ge :l16 0',f'agent_slot_ge :l16 {STATE} 1',
                    'call_script aafs_input :l2 :l3 :l32',E,*ops[612:755],'end_try']
                ops.insert(-2,'call_script aafs_show')
            pres[j]=tokens[0].encode()+b' '+encode(ops,'camera')
        outputs['presentations.txt']=pres
        items=rows('item_kinds1.txt')
        i=I.row_of(items,' itm_arrows')
        assert items[i+1].strip()==items[i+2].strip()==b'0' and not items[i+3].strip()
        items[i+2]=b'1\r\n-101.000000 '+encode(['call_script aafs_created'],'arrow')
        outputs['item_kinds1.txt']=items
    manifest={}
    folder=dest/'module'
    folder.mkdir(parents=True)
    for name,records in outputs.items():
        data=b''.join(records)
        (folder/name).write_bytes(data)
        manifest[name]={'before':UI8[name],'after':hashlib.sha256(data).hexdigest()}
    (dest/'manifest.json').write_text(json.dumps(manifest,indent=2),'utf8')
    print('P3',list(manifest),edits)
    return manifest


if __name__ == '__main__':
    if sys.argv[1:2] == ['field'] and len(sys.argv) in (4,5):
        if len(sys.argv)==5 and sys.argv[4]!='off':
            sys.exit('Expected off or no switch')
        build_field(Path(sys.argv[2]),Path(sys.argv[3]),len(sys.argv)==4)
    else:
        {'observe': install, 'fixture': controlled}[sys.argv[2] if len(sys.argv)>2 else 'observe'](Path(sys.argv[1]))
