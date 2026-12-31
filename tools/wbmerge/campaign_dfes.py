"""Complete 32세력의 원정과 국가 전이. 격리 사본의 기존 스크립트만 바꾼다."""
from pathlib import Path

import wbfmt as W
from pf_hooks import Module, assemble, sym


def require(value, reason):
    if not value:
        raise ValueError(reason)


def replace(a, old, new, count=1):
    starts = [i for i in range(len(a)) if a[i:i+len(old)] == old]
    require(len(starts) == count, (old, starts))
    for i in reversed(starts):
        a[i:i+len(old)] = new


def before(a, line, *code):
    replace(a, [line], [*code, line])


def leader(p, t):
    # 슬롯 10은 사라진 부대의 번호를 가리킬 수 있다.
    return [f'party_get_num_companion_stacks :l73 {p}', 'gt :l73 0',
            f'party_stack_get_troop_id :l73 {p} 0', f'eq :l73 {t}']


def own(t, f):
    # 미임명자는 원래 세력(루피오 등)이 달라도 임명할 수 있다.
    return [f'store_faction_of_troop :l72 {t}', f'!or:troop_slot_eq {t} 2 2', f'eq :l72 {f}']


def commander(p, t, page):
    # 32세력의 상태 행 안에서 같은 :l97이 방금 선택됐다. 루피오만 원래 2 소속이다.
    return [f'troop_get_slot :l74 :l97 {page}', f'store_faction_of_party :l75 {p}',
            'try_begin', f'eq {t} trp_hero_rufio', 'eq :l75 fac_outlaws',
            f'party_get_template_id :l76 {p}', 'eq :l76 pt_barclay_rufio',
            'assign :l75 :l74', 'end_try', 'eq :l75 :l74', *own(t, ':l74')]


def flags(f):
    return ['try_begin', 'ge :l0 13', 'try_for_parties :l70',
            'gt :l70 p_spawn_points_end', 'party_is_active :l70',
            'store_faction_of_party :l71 :l70', f'eq :l71 {f}',
            'call_script tx_neutral_flag :l70', 'end_try', 'end_try']


def forget():
    # trp_tx32_ext 원정 한 건. 0에서 -1로 바꾼 관계만 임시값이다.
    return [line for base in (320, 352, 386, 418)
            for line in (f'store_add :l50 :l0 {base}', 'troop_set_slot trp_tx32_ext :l50 0')]


def strong(a):
    # A > floor(D * ratio / 100). 32비트 범위에서 양쪽의 백 단위와 나머지를 비교한다.
    replace(a, ['val_div :l2 100', 'val_div :l3 100', 'val_mul :l2 100',
                'val_mul :l3 dfes_ratio', 'assign :l4 0', 'try_begin', 'gt :l2 :l3'],
            ['store_div :l5 :l3 10000', 'val_mul :l5 dfes_ratio',
             'val_mod :l3 10000', 'val_mul :l3 dfes_ratio', 'val_div :l3 100',
             'store_div :l6 :l3 100', 'val_add :l5 :l6', 'val_mod :l3 100',
             'store_div :l6 :l2 100', 'val_mod :l2 100', 'assign :l4 0',
             'try_begin', 'gt :l6 :l5', 'assign :l4 1', 'else_try_begin',
             'eq :l6 :l5', 'gt :l2 :l3'])


def aim(a):
    replace(a, ['assign :l49 1', 'try_begin', 'ge :l0 13', 'call_script tx32_available :l15',
                'assign :l49 reg0', 'end_try', 'eq :l49 1'], [])
    # 거리·안전·전력 통과 후에만 96개 예약 칸을 읽는다.
    replace(a, ['call_script tx32_available :l15', 'eq reg0 1'], [])
    replace(a, ['assign :l14 :l18'], ['call_script tx32_available :l15',
             'eq reg0 1', 'assign :l14 :l18'], 2)
    before(a, 'call_script dfes_spare :l16', '!party_slot_eq :l15 7 trp_player',
           'store_sub :l49 :l12 fac_player_supporters_faction', 'val_add :l49 2520',
           '!faction_slot_ge :l16 :l49 1')
    # 신규 명령은 정상 지휘관만 통과한다. 슬롯 8이 비어도 플레이어 수감 기록을 확인한다.
    before(a, 'assign :l19 0', 'try_begin', 'ge :l0 13',
           'party_stack_get_troop_id :l50 :l10 0', 'call_script dfes_cell :l50',
           'or:ge reg0 0', 'troop_slot_ge :l50 8 1', 'assign :l10 -1', 'end_try',
           'gt :l10 0')


def drive(a):
    # 이동과 취소 양쪽 모두 교전 중에는 목표·포위·AI를 유지한다.
    before(a, 'assign :l11 1',
           'try_begin', 'ge :l0 13', 'store_add :l43 :l0 386',
           'troop_slot_eq trp_tx32_ext :l43 :l8', 'store_add :l44 :l0 352',
           '!troop_slot_eq trp_tx32_ext :l44 :l10', 'assign :l10 -1', 'end_try',
           'assign :l51 -1', 'try_begin', 'gt :l10 0',
           'party_is_active :l10', 'party_get_battle_opponent :l51 :l10', 'end_try',
           '!ge :l51 0', 'party_get_battle_opponent :l51 :l8', '!ge :l51 0')
    # 임시 원정을 기존 적대 목표와 혼동하지 않는다. 소속·기한·상대·양방향 휴전 재판정.
    before(a, 'store_sub :l42 :l41 fac_player_supporters_faction',
           'store_add :l43 :l0 386', 'troop_slot_eq trp_tx32_ext :l43 :l8',
           'store_sub :l45 :l13 fac_player_supporters_faction',
           'val_add :l45 2520', 'call_script dfes_spare :l41')
    before(a, 'or:eq :l14 players_kingdom',
           'or:ge :l6 :l12', 'or:eq reg0 1', 'or:party_slot_eq :l8 7 trp_player',
           'or:faction_slot_ge :l41 :l45 1')
    # 임시 목표가 해제됐는데 별개의 기존 적대 목표가 남은 경우에도 즉시 복원한다.
    before(a, 'assign :l32 0', 'store_add :l43 :l0 386',
           'troop_get_slot :l44 trp_tx32_ext :l43')
    replace(a, ['troop_slot_ge :l97 :l34 1'],
            ['troop_slot_ge :l97 :l34 1', 'troop_slot_eq :l97 :l34 :l44'])
    # 부대가 사라진 뒤 남은 자기 포위만 해제한다. 다른 공격자의 포위는 건드리지 않는다.
    before(a, 'store_relation :l39 :l38 :l30',
           'try_begin', 'gt :l36 0', 'is_between :l44 p_town_1 p_village_1',
           'party_slot_eq :l44 54 :l36', 'party_get_battle_opponent :l51 :l44',
           'try_begin', 'ge :l51 0', 'assign :l32 1',
           'else_try_begin', '!party_is_active :l36', 'call_script lift_siege :l44 1',
           'else_try_begin', 'store_faction_of_party :l52 :l36', 'eq :l52 :l38',
           'assign :l32 1', 'end_try', 'end_try', 'eq :l32 0')
    replace(a, ['troop_set_slot trp_tx32_ext :l31 0'], forget())


def found(a):
    # 기존 건국 처리에서 원정 직전 관계(0)를 저장한 후 부가 기록도 정리한다.
    before(a, 'faction_set_note_available :l4 1', 'try_begin', 'ge :l0 13', *forget(), 'end_try')
    before(a, 'call_script dfes_appoint :l22 :l0 :l23', *own(':l22', ':l4'))
    before(a, 'assign :l34 -1', *own(':l26', ':l4'))
    before(a, 'assign :l34 :l35', *leader(':l35', ':l26'))
    name = 'str_store_troop_name_link 3 :l33'
    replace(a, [name], ['try_begin', 'gt :l33 0', name, 'else_try_begin',
                        'str_store_faction_name_link 3 :l4', 'end_try'])
    before(a, 'call_script dpl_found :l0', *flags(':l4'))


def fall(a):
    before(a, 'call_script dfes_dismiss :l13 0', *own(':l13', ':l4'))
    before(a, 'call_script dfes_dismiss :l12 1', *own(':l12', ':l4'))
    before(a, 'call_script dpl_release :l0', 'try_begin', 'eq :l1 0', *flags(':l4'), 'end_try')


def step(a):
    before(a, 'party_stack_get_troop_id :l13 :l12 0',
           *own(':l11', ':l5'), 'party_get_num_companion_stacks :l73 :l12', 'gt :l73 0')
    before(a, 'display_log_message qstr_dfes_n_decline 16737877', *flags(':l5'))


def dismiss(a):
    before(a, 'troop_set_slot :l0 2 0', 'call_script dfes_cell :l0', 'try_begin',
           'ge reg0 0', 'troop_set_slot :l0 8 reg0', 'end_try')
    before(a, 'party_remove_prisoners :l95 :l0 1',
           'party_count_prisoners_of_type :l73 :l95 :l0', 'gt :l73 0')
    before(a, 'party_get_battle_opponent :l5 :l4', *leader(':l4', ':l0'))
    replace(a, ['end_try', 'troop_set_note_available :l0 0'],
            ['else_try_begin', 'troop_set_slot :l0 10 -1', 'end_try', 'troop_set_note_available :l0 0'])


def king(a):
    for t in (':l1', ':l8', ':l7'):
        before(a, 'assign :l6 '+t, 'store_faction_of_troop :l72 '+t, 'eq :l72 :l3')
    replace(a, ['faction_set_slot :l3 15 :l10', 'end_try'],
            ['faction_set_slot :l3 15 :l10', 'else_try_begin', 'faction_set_slot :l3 11 -1', 'end_try'])


def marshal(a):
    for t, count in ((':l6', 3), (':l9', 1), (':l12', 2)):
        guard = [f'troop_get_slot :l20 {t} 10', 'gt :l20 0', 'party_is_active :l20']
        replace(a, guard, [*guard, *leader(':l20', t),
                'store_faction_of_party :l72 :l20', 'eq :l72 :l4'], count)


def hero_party(a):
    before(a, 'assign :l5 :l6', *commander(':l6', ':l3', ':l2'))
    start = a.index('party_stack_get_troop_id :l12 :l9 0') + 1
    stop = a.index('assign :l5 :l9')
    require(a[start:stop].count('eq :l12 :l3') == 2, 'TX32 hero fallback')
    a[start:stop] = ['eq :l12 :l3', *commander(':l9', ':l3', ':l2')]


def of_party(a):
    start = a.index('troop_get_slot :l9 :l97 :l90') + 1
    stop = a.index('assign :l1 :l5')
    require('or:eq :l9 :l3' in a[start:stop] and 'eq :l10 :l2' in a[start:stop], 'TX32 founder')
    a[start:stop] = ['eq :l9 :l3', *commander(':l0', ':l9', ':l6')]


def extinct(a):
    before(a, 'call_script dfes_sweep :l0', *flags(':l4'))


PATCHES = (aim, strong, drive, found, fall, step, dismiss, king, marshal, hero_party, of_party, extinct)


def apply(dst):
    dst = Path(dst).resolve()
    path = dst/'scripts.txt'
    require('modules' not in (x.lower() for x in dst.parts), 'work copy only')
    require(path == path.resolve() and path.stat().st_nlink == 1, path)
    m = Module(dst, W.load_names(dst))
    lines = W.read_lines(path)
    for patch in PATCHES:
        name = 'dfes_'+patch.__name__
        index = lines.index(name+' -1')+1
        tokens = lines[index].split()
        ops, end = W.parse_block(tokens, 0)
        a = [sym(op, m.N, m.kinds) for op in ops]
        require(end == len(tokens) and assemble(a, m, name) == ops, name)
        patch(a)
        lines[index] = ' '.join(W.block_tokens(assemble(a, m, name)))
    W.write_lines(path, lines)
    return {'scripts': len(PATCHES)}
