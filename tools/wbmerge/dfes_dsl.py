"""DFES 스크립트 조각: 세력 칸 읽기·쓰기, 조건·순회, 판정. 기호 줄(pf_hooks.assemble)로 쓴다.

예약 지역 변수: :l90(칸 주소), :l95(포로), :l80(성격), :l70~:l72(전쟁 판정)."""
from dfes_data import *  # noqa: F401,F403
import dfes_data as D

ELSE = 'else_try_begin'
P0, P1, V0_, V1_ = 'p_town_1', 'p_village_1', 'p_village_1', 'p_salt_mine'
PSF, PF = 'fac_player_supporters_faction', 'fac_player_faction'
HERO_PT, CARAVAN = 'pt_kingdom_hero_party', 'pt_kingdom_caravan_party'


def base(k, b):
    """b = 세력 k의 첫 슬롯."""
    return [f'store_mul {b} {k} {W}', f'val_add {b} {D.BASE}']


def get(x, b, f):
    return [f'store_add :l90 {b} {f}', f'troop_get_slot {x} {S} :l90']


def put(b, f, v):
    return [f'store_add :l90 {b} {f}', f'troop_set_slot {S} :l90 {v}']


def arr(x, b, f, i):
    """x = 칸 f + i."""
    return [f'store_add :l90 {b} {f}', f'val_add :l90 {i}', f'troop_get_slot {x} {S} :l90']


def arrput(b, f, i, v):
    return [f'store_add :l90 {b} {f}', f'val_add :l90 {i}', f'troop_set_slot {S} :l90 {v}']


def tri(*branches):
    out = ['try_begin', *branches[0]]
    for b in branches[1:]:
        out += [ELSE, *b]
    return out + ['end_try']


def iff(*lines):
    return ['try_begin', *lines, 'end_try']


def loop(x, a, b, *body):
    return [f'try_for_range {x} {a} {b}', *body, 'end_try']


def alive_party(p):
    return [f'gt {p} 0', f'party_is_active {p}']


def any_party(p):
    """alive_party와 달리 플레이어 부대(번호 0)도 친다: 포위군처럼 '누구든 있는가'를 볼 때."""
    return [f'ge {p} 0', f'party_is_active {p}']


def players_cell(p, r):
    """r = 1: p가 플레이어의 성·도시 감옥."""
    return [f'assign {r} 0', *iff(f'is_between {p} {P0} {P1}', f'party_slot_eq {p} 7 trp_player', f'assign {r} 1')]


def news(key, color=D.COLOR_NEWS):
    return f'display_log_message qstr_dfes_{key} {color}'


def release(t):
    """포로에서 푼다(플레이어에게 잡힌 영웅은 그대로). slot 8 = -1."""
    return [f'troop_get_slot :l95 {t} 8', *iff(*alive_party(':l95'), f'party_remove_prisoners :l95 {t} 1'), f'troop_set_slot {t} 8 -1']


LORDS = ((VASSALS[0], S), ('trp_hero_burilgi', 'trp_omen_seeker'))     # 가신, 중립 영웅


def bold(t):
    """성격을 공격적인 1~3으로(신중한 원수는 수비의 3.2배를 요구한다)."""
    return iff(f'troop_get_slot :l80 {t} 52', '!is_between :l80 1 4', 'store_random_in_range :l80 1 4', f'troop_set_slot {t} 52 :l80')


def realm(x, r):
    """r = 1: 왕국이거나 DFES 국가."""
    return [f'assign {r} 0', *iff(f'is_between {x} {PSF} fac_kingdoms_end', f'assign {r} 1'), *iff(f'is_between {x} fac_rebel_peasants fac_dragon_knights', f'faction_slot_eq {x} {FAC_ON} 1', f'assign {r} 1')]


def at_war(f, r):
    """r = 1: 전쟁 중인 나라가 있다."""
    return [f'assign {r} 0', *loop(':l70', PSF, 'fac_dragon_knights', *realm(':l70', ':l71'), 'eq :l71 1', 'faction_slot_eq :l70 21 0', f'store_relation :l72 {f} :l70', '!ge :l72 0', f'assign {r} 1')]
