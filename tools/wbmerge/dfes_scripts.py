"""DFES 스크립트 모음(docs/dfes/DFES_01_DESIGN.md 4절): 역할별 모듈을 합치고 순서를 정한다."""
from dfes_dsl import *  # noqa: F401,F403
import dfes_state
import dfes_raid
import dfes_hooks
import dfes_power
import dfes_view


def scripts(banner0):
    out = {}
    for part in (dfes_state.scripts(banner0), dfes_raid.scripts(), dfes_hooks.scripts(), dfes_power.scripts(), dfes_view.scripts()):
        dup = set(out) & set(part)
        if dup:
            raise ValueError(f'두 모듈에 있는 스크립트: {dup}')
        out.update(part)
    return out


NAMES = ['dfes_load', 'dfes_alive', 'dfes_terr', 'dfes_of_hero', 'dfes_of_party', 'dfes_hero_party', 'dfes_appoint', 'dfes_dismiss', 'dfes_king', 'dfes_found', 'dfes_fall', 'dfes_extinct', 'dfes_sweep', 'dfes_keep', 'dfes_step',
         'dfes_villages', 'dfes_strong', 'dfes_aim', 'dfes_drive', 'dfes_tick', 'dfes_capture', 'dfes_spawn_ok', 'dfes_dead', 'dfes_reset', 'dfes_notice', 'dfes_marshal', 'dfes_appear_one',
         'dfes_of_fac', 'dfes_safe', 'dfes_spare', 'dfes_army', 'dfes_odds', 'dfes_order', 'dfes_assault', 'dfes_nopeace', 'dfes_declare', 'dfes_mend', 'dfes_heal_all', 'dfes_size_of', 'dfes_keep_men',
         'dfes_cell', 'dfes_census', 'dfes_fate', 'dfes_wars', 'dfes_goal']
TEXTS = [('n_found', '{s3}이(가) {s2}을(를) 점령하고 {s1}의 건국을 선포했습니다!'), ('n_appear', '{s2}의 {s1}이(가) 모습을 드러냈습니다.'), ('n_fall', '{s1}은(는) 영토를 모두 잃고 다시 중립 세력이 되었습니다.'), ('n_crisis', '{s1}은(는) 영웅을 모두 잃어 국가 위기에 빠졌습니다.'),
         ('n_decline', '{s1}은(는) 영웅을 모두 잃고 쇠퇴합니다.'), ('n_extinct', '{s1}은(는) 멸망했습니다.'), ('n_siege', '{s1}이(가) {s2}을(를) 포위합니다!')]
