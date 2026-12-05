"""OMCS 시험용 해석기 연산(test_oso.VM에 더하는 것): 병종 이름·성별·얼굴·능력치, 무작위, 글자, 초상."""
from port_items import OPC
import random


def reset(vm):
    vm.tnames, vm.tplural, vm.ttype, vm.faces, vm.attr, vm.prof, vm.tskill, vm.txp, vm.auto, vm.points = {}, {}, {}, {}, {}, {}, {}, {}, {}, {}
    vm.rng = getattr(vm, 'rng', random.Random(7))


def need(xp):
    """시험용 레벨 공식(엔진과 다르다): 레벨 = 경험치가 100 x 1.2^n을 넘는 수."""
    lv = 1
    while lv < 62 and xp >= 100 * 1.2 ** lv:
        lv += 1
    return lv


def extra(vm, n, a, v, loc):
    ix = vm.ix
    if n == 'store_random_in_range':
        vm.put(a[0], vm.rng.randrange(v(1), v(2)), loc)
    elif n == 'troop_set_name':
        vm.tnames[ix(v(0))] = vm.strs.get(v(1), '')
    elif n == 'troop_set_plural_name':
        vm.tplural[ix(v(0))] = vm.strs.get(v(1), '')
    elif n == 'str_store_troop_name_plural':
        vm.strs[v(0)] = vm.tplural.get(ix(v(1)), '')
    elif n == 'troop_set_type':
        vm.ttype[ix(v(0))] = v(1)
    elif n == 'troop_get_type':
        vm.put(a[0], vm.ttype.get(ix(v(1)), vm.flags.get(ix(v(1)), 0) & 15), loc)
    elif n == 'str_store_troop_face_keys':
        vm.strs[v(0)] = dict(vm.faces.get(ix(v(1)), dict(src=ix(v(1)))))
    elif n == 'troop_set_face_keys':
        vm.faces[ix(v(0))] = dict(vm.strs[v(1)])
    elif n.startswith('face_keys_set_'):
        k = n[14:] + (str(v(1)) if 'morph' in n else ''); x = v(len(a) - 1); assert 0 <= x < 64; vm.strs[v(0)][k] = x
    elif n == 'troop_set_attribute':
        vm.attr[(ix(v(0)), v(1))] = v(2)
    elif n == 'store_attribute_level':
        vm.put(a[0], vm.attr.get((ix(v(1)), v(2)), 0), loc)
    elif n == 'troop_set_proficiency':
        vm.prof[(ix(v(0)), v(1))] = v(2)
    elif n == 'troop_set_skill':
        vm.tskill[(ix(v(0)), a[1] & 0xFFFFFF)] = v(2)
    elif n in ('troop_set_attribute_points', 'troop_set_skill_points', 'troop_set_proficiency_points'):
        vm.points[(ix(v(0)), n)] = v(1)
    elif n == 'store_troop_health':
        t = ix(v(1)); vm.put(a[0], getattr(vm, 'health', {}).get(t, 0 if t in vm.hurt else 100), loc)
    elif n == 'troop_set_health' and ix(v(0)) in getattr(vm, 'hurt', ()):      # 15% 미만이면 부상
        vm.health[ix(v(0))] = v(1)
        if v(1) >= 15:
            vm.hurt.discard(ix(v(0)))
    elif n == 'troop_set_health' or n == 'troop_set_auto_equip':
        vm.auto[ix(v(0))] = v(1)
    elif n == 'troop_get_xp':
        vm.put(a[0], vm.txp.get(ix(v(1)), 0), loc)
    elif n == 'add_xp_to_troop':
        t = ix(v(1)); vm.txp[t] = vm.txp.get(t, 0) + v(0); vm.level[t] = max(vm.level.get(t, 1), need(vm.txp[t]))
    elif n == 'str_store_trim':
        vm.strs[v(0)] = vm.strs.get(v(1), '').strip()
    elif n == 'str_length':
        vm.put(a[0], len(vm.strs.get(v(1), '')), loc)
    elif n == 'str_compare':
        x, y = vm.strs.get(v(1), ''), vm.strs.get(v(2), ''); vm.put(a[0], (x > y) - (x < y), loc)
    elif n == 'party_attach_to_party':
        vm.parties[ix(v(0))]['att'] = ix(v(1)); vm.pos[ix(v(0))] = vm.pos.get(ix(v(1)), 0)
    elif n == 'party_detach':
        vm.parties[ix(v(0))].pop('att', None)
    elif n == 'party_get_attached_to':
        vm.put(a[0], vm.parties.get(ix(v(1)), {}).get('att', -1), loc)
    elif n == 'party_get_banner_icon':
        vm.put(a[0], vm.parties.get(ix(v(1)), {}).get('banner', 0), loc)
    elif n == 'party_set_banner_icon':
        vm.parties[ix(v(0))]['banner'] = v(1)
    elif n == 'agent_get_party_id':
        vm.put(a[0], getattr(vm, 'agents', {}).get(v(1), -1), loc)
    elif n == 'party_add_leader':
        p, t = ix(v(0)), ix(v(1)); vm.members[p] = {t: 1, **vm.members.get(p, {})}; vm.companions[p] = vm.companions.get(p, 0) + 1
    elif n in ('leave_encounter', 'change_screen_return'):
        vm.jumped.append(n)
    elif n == 'item_get_difficulty':
        vm.put(a[0], getattr(vm, 'diff', {}).get(ix(v(1)), 0), loc)
    elif n == 'str_store_item_name':
        vm.strs[v(0)] = f'item{ix(v(1))}'
    elif n in ('close_item_details', 'overlay_get_position'):
        pass
    elif n == 'show_item_details_with_modifier':
        vm.shown = (ix(v(0)), v(1))
    elif n == 'create_mesh_overlay_with_item_id':
        ov = vm.next_ov; vm.next_ov += 1; vm.put(a[0], ov, loc); vm.overlays[ov] = [n, None, ix(v(1))]; vm.ovflag[ov] = 0
    elif n == 'store_proficiency_level':
        vm.put(a[0], vm.prof.get((ix(v(1)), v(2)), 0), loc)
    elif n == 'set_spawn_radius':
        pass
    elif n == 'party_set_marshall':
        vm.marshall = (ix(v(0)), v(1))
    elif n == 'party_set_flags':
        vm.parties[ix(v(0))]['flag'] = v(2)
    elif n == 'party_collect_attachments_to_party':
        c, d = ix(v(0)), ix(v(1)); vm.members[d] = {}; vm.wounded = {k: x for k, x in vm.wounded.items() if k[0] != d}
        for q in [c] + [k for k, x in vm.parties.items() if x.get('att') == c and x.get('active', True)]:
            for t, m in vm.members.get(q, {}).items():
                vm.members[d][t] = vm.members[d].get(t, 0) + m; w_ = vm.wounded.get((q, t), 0)
                if w_:
                    vm.wounded[(d, t)] = vm.wounded.get((d, t), 0) + w_
        vm.companions[d] = sum(vm.members[d].values())
    elif n == 'str_store_string_reg':
        vm.strs[v(0)] = vm.strs.get(v(1), '')
    elif n == 'create_mesh_overlay_with_tableau_material':
        ov = vm.next_ov; vm.next_ov += 1; vm.put(a[0], ov, loc); vm.overlays[ov] = [n, None, None]; vm.portrait = ix(v(3)); vm.ovflag[ov] = 0
    else:
        return False
    return True


def extra_cond(vm, n, a, v):
    if n == 'game_in_multiplayer_mode':
        return getattr(vm, 'multi', False)
    if n == 'item_has_modifier':
        return bool(getattr(vm, 'mask', {}).get(vm.ix(v(0)), 0) >> v(1) & 1)
    if n == 'str_is_empty':
        return vm.strs.get(v(0), '') == ''
    if n == 'str_contains':
        return vm.strs.get(v(1), '').lower() in vm.strs.get(v(0), '').lower()
    return None


assert 'troop_set_skill' in OPC
