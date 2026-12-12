"""불사조 군단 12개 독립 트리(일반 6·특수 3·영웅 3, 84병종) 설계서 → PCTF 트리 명세 phoenix12.json (2026-11-27).

사용자 결정(2026-11-27):
- 기존 '불사조 군단'(자리 3)은 두고 새 공용 파일(자리 4)로 만든다.
- 능력치(속성·숙련·스킬)는 설계서의 1.5~2배: 티어 T1 1.5배 → T7 2배. 스킬은 엔진 한계 15, 숙련 999.
- 장비: 설계서 7.1 계열별 장비 등급을 앞서 정한 장비 규칙에 대응한다.
  Standard(+)=기초, Refined=중하위, Superior(+)=중급, Elite(+)=상급, Knightly(+)=최상급, Legendary(+)=특수, Relic=전설.
  '+' 등급은 같은 규칙에서 한 단계 좋은 아이템(장비 사다리 g 한 칸 위).
- 모집 비용: PoP game_get_join_cost 공식((레벨+5)^2+40)/5(말 탄 병종 2배)을 T1 레벨에 적용 x 설계서 T1 유지비 비율
  (일반 1, 특수 4, 영웅 10) x 병과 유지비 가중치(기병은 이미 2배라 가중치 대신 공식의 2배만).
- 진급 경험치: 설계서 표(500~15,000) x 계열 배율(일반 1, 특수 0.8, 영웅 0.6).
개선(2026-12-07, docs/pctf-phoenix12-tree-plan.md, 사용자 결정 D1~D5):
- 장비를 붙인 뒤 fit()이 스킬·숙련·힘을 장비에 맞춘다(P1~P5·P7·P10). 요구 힘이 5 넘게 모자라면 멈춘다.
- 기병 g5~g10 무기1은 게이볼그(D1-나), 기병 g5 살레온 화염창 → 흑건, 파쇄대 T7 패왕의 검 → 흑도 · 암소.
- 13번째 트리 '성전 불사조 총사대'(Pool 84~95, 갈래 2개, 병과 번호 6). 게임에서 만든 6병종을 조정하고 3단계씩 확장.
실행: py -I -X utf8 tools/pctf/trees/build_phoenix12.py
"""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..'))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'wbmerge'))
import tree_audit as TA  # noqa: E402
import tree_cfg as TC  # noqa: E402
SKILL_KO = {'IF': '강철 피부', 'PS': '강타', 'PT': '강투', 'PD': '강궁', 'WM': '무기 숙련', 'SH': '방패',
            'AT': '운동', 'RI': '승마', 'HA': '기마 궁술'}
PROF_KO = ('한손 무기', '양손 무기', '폴암', '활', '석궁', '투척')
FAM = {   # 계열: 모집비 비율, 진급 경험치 배율, 진급 비용(T1~T6에서 다음으로), 기본 유지비(T1~T7), 장비 등급(T1~T7 -> 사다리 g)
    'N': dict(rec=1, xp=1.0, up=(100, 250, 400, 600, 900, 1500), wage=(3, 6, 12, 20, 32, 48, 70), g=(0, 1, 2, 3, 5, 7, 9)),
    'S': dict(rec=4, xp=0.8, up=(250, 500, 800, 1200, 1800, 3000), wage=(12, 20, 35, 55, 80, 120, 180), g=(3, 4, 5, 6, 7, 9, 11)),
    'H': dict(rec=10, xp=0.6, up=(500, 900, 1500, 2500, 4000, 6000), wage=(30, 50, 90, 140, 220, 350, 500), g=(5, 6, 7, 8, 9, 10, 11)),
}
UP_XP = (500, 1200, 2500, 5000, 9000, 15000)
# 장비 사다리 g: 0 Standard, 1 Standard+, 2 Refined, 3 Superior, 4 Superior+, 5 Elite, 6 Elite+, 7 Knightly, 8 Knightly+,
# 9 Legendary, 10 Legendary+, 11 Relic. 규칙 이름(앞서 정한 장비 규칙)
RULE = {0: '기초', 1: '기초', 2: '중하위', 3: '중급', 4: '중급', 5: '상급', 6: '상급', 7: '최상급', 8: '최상급',
        9: '특수', 10: '특수', 11: '전설'}
BEST_FROM = 9      # 특수·전설: 모든 장비 최고 강화


def pick(table, g):
    """g 이하 가장 가까운 칸."""
    return table[max(k for k in table if k <= g)]


# 머리: 계열 모양(inf 닫힌·cav 깃털·rng 개방형). g0~1은 일반 투구
HEAD = {
    'inf': {0: 'itm_mail_coif', 1: 'itm_helmet_with_neckguard', 2: 'itm_phoenix_barbutte_helmet', 3: 'itm_phoenix_helmet_a',
            4: 'itm_phoenix_helmet', 5: 'itm_phoenix_helmet_8', 6: 'itm_phoenix_helmet_7', 8: 'itm_phoenix_helmet_6',
            10: 'itm_Phoenix_GM_helm_bl'},
    'cav': {0: 'itm_norman_helmet', 1: 'itm_helmet_with_neckguard', 2: 'itm_phoenix_barbutte_helmet', 3: 'itm_phoenix_helmet_a',
            4: 'itm_phoenix_helmet', 5: 'itm_phoenix_helmet_5', 6: 'itm_phoenix_helmet_4', 8: 'itm_phoenix_helmet_3',
            10: 'itm_Phoenix_GM_helm_bl'},
    'rng': {0: 'itm_mail_coif', 1: 'itm_kettle_hat', 2: 'itm_phoenix_barbutte_helmet', 3: 'itm_phoenix_helmet_a',
            4: 'itm_phoenix_helmet', 5: 'itm_phoenix_helmet_14', 6: 'itm_phoenix_helmet_13', 8: 'itm_phoenix_helmet_12',
            10: 'itm_Phoenix_GM_helm_bl'},
}
BODY = {
    'inf': {0: 'itm_gambeson', 1: 'itm_mail_shirt', 2: 'itm_phoenix_armor', 4: 'itm_phoenix_plate', 6: 'itm_Phoenix_GM',
            8: 'itm_Phoenix_GM_bl'},
    'cav': {0: 'itm_haubergeon', 1: 'itm_mail_shirt', 2: 'itm_phoenix_armor', 4: 'itm_phoenix_plate_with_cape',
            6: 'itm_Phoenix_GM_cape', 8: 'itm_Phoenix_GM_bl_cape'},
    'rng': {0: 'itm_gambeson', 1: 'itm_leather_armor', 2: 'itm_phoenix_armor', 4: 'itm_phoenix_plate', 6: 'itm_Phoenix_GM',
            8: 'itm_Phoenix_GM_bl'},
}
FEET = {0: 'itm_leather_boots', 1: 'itm_mail_chausses', 2: 'itm_mail_boots', 3: 'itm_melitine_plate_boots', 4: 'itm_shynbaulds',
        5: 'itm_heavy_iron_greaves', 7: 'itm_Elite_chimera_boots', 10: "itm_Conqueredking's_Greaves"}
HAND = {0: 'itm_leather_gloves', 2: 'itm_mail_mittens', 3: 'itm_black_steel_gauntlets', 4: 'itm_wisby_gauntlets_black_L',
        5: 'itm_mail_mittens_2', 7: 'itm_wisby_gauntlets_black_L2', 10: "itm_knightking's_Gloves"}
HORSE = {0: 'itm_courser', 1: 'itm_gondor_hunter', 2: 'itm_phoenix_sergeants_horse', 3: 'itm_phoenix_knight_horse',
         4: 'itm_Ravenstern_Armored_Hunter', 5: 'itm_rmored_warhorse_phoenix', 10: 'itm_Cavalas_warhorse'}
# 무기(병과별). g5 이상은 스킬 장비 4칸(원거리는 스킬 장비 3칸 + 탄약 1칸)
WEAPONS = {
    'inf': {0: ['itm_sword_medieval_a', 'itm_tab_shield_kite_b'],
            1: ['itm_vanskerry_sword', 'itm_heater_shield_16', 'itm_war_darts'],
            2: ['itm_empire_broadsword', 'itm_phoenix_heater_shield', 'itm_throwing_spears'],
            3: ['itm_kingslayer', 'itm_phoenix_battle_shield', 'itm_Centurion_Throwing_Spears'],
            4: ['itm_Ravenstern_Longsword', 'itm_Sarleon_shields', 'itm_pilum_immortal_spear'],
            5: ['itm_Fightingpriest_Sword', 'itm_spak_knightsh', 'itm_Sarleon_spear', 'itm_Stinger_Darts'],
            6: ['itm_Net_flame_blade', 'itm_spak_knightsh', 'itm_Sarleon_spear', 'itm_black_keys'],
            7: ['itm_Gladiator_Champion_Longsword', 'itm_Cavalas_shield', 'itm_black_keys', 'itm_knight_heavy_halberd'],
            8: ['itm_GE_tou4_6', 'itm_Cavalas_shield', 'itm_Maryse_Throwing_Knives', 'itm_knight_heavy_halberd'],
            9: ['itm_Codex_Sword', 'itm_eunomia_manifest', 'itm_Saxon_throwing_axes', 'itm_Net_anger_Hercules'],
            10: ['itm_Excalibur', 'itm_eunomia_manifest', 'itm_Saxon_throwing_axes', "itm_Heaven's_Light"],
            11: ['itm_Excalibur', 'itm_eunomia_manifest', 'itm_Gae_Bolg_1', "itm_Heaven's_Light"]},
    'gs': {0: ['itm_bastard_sword_a', 'itm_throwing_daggers'],
           1: ['itm_sword_of_war', 'itm_throwing_daggers'],
           2: ['itm_claymore', 'itm_throwing_spears', 'itm_throwing_daggers'],
           3: ['itm_Tin_Kam_Knight_Claymore', 'itm_pilum_immortal_spear', 'itm_war_darts'],
           4: ['itm_pendor_greatsword', 'itm_long_throw_spear', 'itm_war_darts'],
           5: ['itm_Champion_Sword', 'itm_ancient_rune_double_axe', 'itm_Sarleon_spear', 'itm_Stinger_Darts'],
           6: ['itm_Juggernaut', 'itm_Spiked_Club', 'itm_Sarleon_spear', 'itm_black_keys'],
           7: ['itm_Juggernaut', 'itm_Dire_sickle', 'itm_toumingshou_Strengthen', 'itm_Maryse_Throwing_Knives'],
           8: ['itm_Holy_Codex_sword', 'itm_Dire_sickle', 'itm_toumingshou_Strengthen', 'itm_Maryse_Throwing_Knives'],
           # 패왕의 검(요구 힘 70) 대신 흑도 · 암소(45). 힘을 12 넘게 올려야 해서 장비를 바꾼다(P7)
           9: ['itm_Army_chief_sword', 'itm_Black_Katana_Dark_Night', 'itm_Gae_Bolg_1', 'itm_Dmedia_Throwing_Knives']},
    'sp': {0: ['itm_boar_spear', 'itm_sword_medieval_a', 'itm_tab_shield_kite_b'],
           1: ['itm_melitine_spear2', 'itm_vanskerry_sword', 'itm_heater_shield_16', 'itm_war_darts'],
           2: ['itm_north_spear', 'itm_empire_broadsword', 'itm_rohanshieldA', 'itm_jarid'],
           3: ['itm_yongquanspear', 'itm_kingslayer', 'itm_towershield_steel', 'itm_Centurion_Throwing_Spears'],
           4: ['itm_gondor_tower_spear', 'itm_Ravenstern_Longsword', 'itm_Sarleon_shields', 'itm_pilum_immortal_spear'],
           5: ['itm_Empire_Spear', 'itm_Fightingpriest_Sword', 'itm_spak_knightsh', 'itm_Sarleon_spear'],
           6: ['itm_Empire_Spear', 'itm_Net_flame_blade', 'itm_spak_knightsh', 'itm_black_keys'],
           7: ['itm_knight_heavy_halberd', 'itm_Emirates_machete', 'itm_Cavalas_shield', 'itm_black_keys'],
           9: ['itm_Gae_Bolg', 'itm_Codex_Sword', 'itm_eunomia_manifest', 'itm_Gae_Bolg_1']},
    'cav': {0: ['itm_heavy_lance', 'itm_sword_medieval_a', 'itm_tab_shield_kite_b'],
            1: ['itm_heavy_lance', 'itm_vanskerry_sword', 'itm_heater_shield_16'],
            2: ['itm_long_cavalry_lance', 'itm_empire_broadsword', 'itm_melitine_metal_shield'],
            3: ['itm_Empire_Religious_lance_a', 'itm_kingslayer', 'itm_phoenix_heater_shield'],
            4: ['itm_long_phoenix_knight_lance', 'itm_Ravenstern_Longsword', 'itm_phoenix_battle_shield', 'itm_jarid'],
            # g5~g10 무기1: 말 위에서 못 쓰는 창·핼버드·셉터 대신 게이볼그(D1-나, 2026-12-07)
            5: ['itm_Gae_Bolg', 'itm_Fightingpriest_Sword', 'itm_spak_knightsh', 'itm_black_keys'],
            6: ['itm_Gae_Bolg', 'itm_Net_flame_blade', 'itm_spak_knightsh', 'itm_Stinger_Darts'],
            7: ['itm_Gae_Bolg', 'itm_Net_flame_blade', 'itm_Cavalas_shield', 'itm_toumingshou_Strengthen'],
            8: ['itm_Gae_Bolg', 'itm_GE_tou4_6', 'itm_Cavalas_shield', 'itm_toumingshou_Strengthen'],
            9: ['itm_Gae_Bolg', 'itm_GE_tou4_6', 'itm_eunomia_manifest', 'itm_Saxon_throwing_axes'],
            10: ['itm_Gae_Bolg', 'itm_Zangetsu', 'itm_eunomia_manifest', 'itm_Saxon_throwing_axes'],
            11: ['itm_Gae_Bolg', 'itm_Excalibur', 'itm_eunomia_manifest', 'itm_Gae_Bolg_1']},
    'ar': {0: ['itm_short_bow', 'itm_arrows', 'itm_arrows', 'itm_sword_viking_2_small'],
           1: ['itm_long_bow', 'itm_arrows', 'itm_barbed_arrows', 'itm_vanskerry_sword'],
           2: ['itm_war_bow', 'itm_bodkin_arrows', 'itm_bodkin_arrows', 'itm_empire_broadsword'],
           3: ['itm_veccavia_long_bow', "itm_D'Shar_Arrows", "itm_D'Shar_Arrows", 'itm_kingslayer'],
           4: ['itm_aidagong', 'itm_spak_ar', 'itm_spak_ar', 'itm_Ravenstern_Longsword'],
           5: ['itm_long_bow_2', 'itm_gondor_arrows_2', 'itm_Fightingpriest_Sword', 'itm_Stinger_Darts'],
           6: ['itm_pop_kadan_bow_1', 'itm_gondor_arrows_2', 'itm_Net_flame_blade', 'itm_Stinger_Darts'],
           7: ['itm_duskfall_bow_1', 'itm_spak_ar2', 'itm_Net_flame_blade', 'itm_Maryse_Throwing_Knives'],
           8: ['itm_gondor_bow_Strengthen', 'itm_spak_ar2', 'itm_YDSWD_Strengthen', 'itm_Maryse_Throwing_Knives'],
           9: ['itm_Laria_Treasure', 'itm_spak_ar2', 'itm_Rending_Blossom', 'itm_Dmedia_Throwing_Knives'],
           10: ['itm_Lyra', 'itm_spak_ar2', 'itm_Rending_Blossom', 'itm_Dmedia_Throwing_Knives'],
           11: ['itm_pl_329_1', 'itm_spak_ar2', 'itm_Zangetsu', 'itm_Dmedia_Throwing_Knives']},
    'xb': {0: ['itm_hunting_crossbow', 'itm_bolts', 'itm_sword_viking_2_small', 'itm_tab_shield_kite_b'],
           1: ['itm_light_crossbow', 'itm_bolts', 'itm_vanskerry_sword', 'itm_heater_shield_16'],
           2: ['itm_balanced_crossbow', 'itm_steel_bolts', 'itm_empire_broadsword', 'itm_tab_shield_pavise_d'],
           3: ['itm_heavy_crossbow', 'itm_elite_bolts', 'itm_kingslayer', 'itm_tab_shield_pavise_d'],
           4: ['itm_sniper_crossbow', 'itm_mettenheim_bolts', 'itm_Ravenstern_Longsword', 'itm_towershield_steel'],
           5: ['itm_Marleons_heavy_crossbow', 'itm_Marleons_steel_bolts', 'itm_Fightingpriest_Sword', 'itm_spak_knightsh'],
           6: ['itm_Red_Brotherhood_crossbow', 'itm_ebony_bolts', 'itm_Net_flame_blade', 'itm_spak_knightsh'],
           7: ['itm_ebony_vanhelsingcrossbow', 'itm_ebony_bolts', 'itm_YDSWD_Strengthen', 'itm_Cavalas_shield'],
           9: ['itm_light_crossbow_1', 'itm_Marleons_steel_bolts', 'itm_Balrog', 'itm_eunomia_manifest']},
}
# 계열·병과별 T7 고유 무기(같은 사다리 칸을 쓰는 다른 트리와 겹치지 않게)
T7_WEAPONS = {
    ('S', 'inf'): ['itm_Balrog', 'itm_eunomia_manifest', 'itm_Saxon_throwing_axes', "itm_Heaven's_Light"],
    ('S', 'ar'): ['itm_Lyra', 'itm_spak_ar2', 'itm_Moonlight_Haze', 'itm_Dmedia_Throwing_Knives'],
}
T7_HORSE = {('S', 'cav'): 'itm_ruby_horse_for_armor', ('H', 'cav'): 'itm_sapphire_horse_for_armor'}

# 트리: (계열, 병과 키, 모양, 유형(T1~2, T3~), 유지비 가중치, 트리 이름, [(이름, 레벨)], 속성, 스킬 키, 스킬 표, 숙련 표)
TREES = [
    ('N', 'inf', 'inf', ('보병', '중보병'), 1.0, '불사조 보병대',
     [('불사조 보병 신병', 8), ('불사조 보병', 14), ('불사조 근위병', 20), ('불사조 수호병', 26), ('불사조 성전사', 32),
      ('불사조 성기사', 38), ('영원의 불사조 근위대', 44)],
     [(9, 9, 6, 6), (12, 11, 7, 7), (16, 13, 7, 7), (19, 15, 8, 8), (22, 17, 9, 9), (25, 19, 10, 10), (27, 21, 11, 11)],
     ('IF', 'PS', 'AT', 'SH', 'WM'),
     [(2, 2, 2, 1, 1), (3, 3, 3, 2, 2), (4, 3, 3, 3, 2), (5, 4, 4, 5, 3), (6, 5, 5, 5, 4), (7, 6, 6, 6, 5), (9, 8, 7, 7, 7)],
     [(70, 50, 50, 30, 30, 30), (100, 70, 80, 60, 60, 50), (150, 90, 120, 30, 30, 40), (180, 110, 145, 30, 30, 50),
      (210, 130, 165, 30, 30, 60), (240, 150, 185, 30, 30, 70), (270, 170, 210, 40, 40, 80)]),
    ('N', 'gs', 'inf', ('보병', '보병'), 1.1, '불사조 파쇄대',
     [('불사조 파쇄 신병', 8), ('불사조 대검 견습병', 14), ('불사조 파쇄병', 20), ('불사조 약탈자', 26), ('불사조 처형자', 32),
      ('불사조 파괴자', 38), ('불사조 섬멸자', 44)],
     [(10, 9, 6, 6), (13, 11, 7, 7), (17, 13, 7, 7), (20, 15, 8, 8), (23, 17, 9, 9), (26, 19, 10, 10), (29, 21, 11, 11)],
     ('IF', 'PS', 'AT', 'WM'),
     [(2, 2, 2, 1), (3, 3, 3, 2), (4, 5, 3, 3), (5, 6, 4, 4), (6, 7, 5, 5), (8, 8, 6, 6), (9, 9, 7, 7)],
     [(50, 70, 50, 30, 30, 30), (70, 100, 70, 30, 30, 40), (100, 180, 100, 30, 30, 60), (110, 210, 110, 30, 30, 70),
      (120, 240, 120, 30, 30, 80), (130, 270, 130, 30, 30, 90), (140, 300, 140, 30, 30, 100)]),
    ('N', 'sp', 'inf', ('창병', '창병'), 0.9, '불사조 창벽대',
     [('불사조 창병 신병', 8), ('불사조 창병', 14), ('불사조 장창병', 20), ('불사조 방진병', 26), ('불사조 정예 창병', 32),
      ('불사조 창벽 수호자', 38), ('불사조 창벽 군주', 44)],
     [(9, 9, 6, 6), (12, 11, 7, 7), (16, 14, 7, 7), (19, 16, 8, 8), (22, 18, 9, 9), (25, 20, 10, 10), (27, 22, 11, 11)],
     ('IF', 'PS', 'AT', 'SH', 'WM'),
     [(2, 2, 2, 1, 1), (3, 3, 3, 2, 2), (4, 3, 4, 3, 2), (5, 4, 5, 4, 3), (6, 5, 5, 5, 4), (7, 6, 6, 6, 5), (9, 7, 7, 7, 7)],
     [(50, 30, 70, 30, 30, 30), (80, 40, 100, 30, 30, 40), (100, 60, 180, 30, 30, 50), (120, 70, 210, 30, 30, 60),
      (140, 80, 240, 30, 30, 70), (160, 90, 270, 30, 30, 80), (180, 100, 300, 30, 30, 90)]),
    ('N', 'cav', 'cav', ('기병', '중기병'), 1.8, '불사조 기갑기사단',
     [('불사조 기마 신병', 8), ('불사조 기마병', 14), ('불사조 창기병', 20), ('불사조 기병', 26), ('불사조 기사', 32),
      ('불사조 용기병', 38), ('태양의 불사조', 44)],
     [(9, 10, 6, 6), (12, 13, 7, 7), (15, 15, 7, 7), (18, 18, 8, 8), (21, 21, 9, 9), (24, 23, 10, 10), (27, 27, 11, 11)],
     ('IF', 'PS', 'RI', 'HA', 'WM'),
     [(2, 2, 2, 0, 1), (3, 3, 3, 1, 2), (3, 4, 5, 1, 3), (4, 5, 6, 1, 4), (5, 6, 7, 2, 5), (6, 7, 7, 2, 6), (8, 9, 9, 3, 7)],
     [(70, 30, 70, 30, 30, 30), (100, 50, 100, 30, 30, 40), (130, 80, 160, 30, 30, 40), (155, 90, 190, 30, 30, 40),
      (180, 100, 220, 30, 30, 50), (210, 110, 250, 40, 30, 60), (240, 120, 280, 40, 30, 70)]),
    ('N', 'ar', 'rng', ('궁병', '궁병'), 1.0, '불사조 화염궁대',
     [('불사조 궁수 신병', 8), ('불사조 궁수', 14), ('불사조 명사수', 20), ('불사조 장궁병', 26), ('불사조 화염 궁수', 32),
      ('불사조 화염폭풍', 38), ('천상의 불사조', 44)],
     [(9, 10, 6, 6), (12, 13, 7, 7), (15, 16, 8, 7), (18, 19, 9, 8), (21, 22, 10, 9), (24, 25, 11, 10), (27, 27, 12, 11)],
     ('IF', 'PD', 'AT', 'PS', 'WM'),
     [(2, 2, 2, 1, 1), (3, 3, 3, 2, 2), (3, 5, 5, 2, 3), (4, 6, 6, 3, 4), (5, 7, 7, 3, 5), (6, 8, 8, 4, 6), (8, 9, 9, 5, 7)],
     [(50, 30, 30, 70, 30, 30), (70, 30, 40, 100, 30, 30), (90, 50, 50, 180, 30, 40), (110, 60, 60, 210, 30, 40),
      (130, 60, 60, 240, 30, 50), (150, 70, 70, 270, 30, 60), (170, 80, 80, 300, 30, 70)]),
    ('N', 'xb', 'rng', ('석궁병', '석궁병'), 1.1, '불사조 관통대',
     [('불사조 석궁 신병', 8), ('불사조 석궁병', 14), ('불사조 강궁병', 20), ('불사조 정밀 사수', 26), ('불사조 발리스타병', 32),
      ('불사조 관통자', 38), ('불사조 심판자', 44)],
     [(9, 9, 6, 6), (12, 12, 7, 7), (15, 15, 8, 7), (18, 18, 9, 8), (21, 21, 10, 9), (24, 24, 11, 10), (27, 27, 12, 11)],
     ('IF', 'AT', 'PS', 'SH', 'WM'),
     [(2, 2, 1, 1, 1), (3, 3, 2, 2, 2), (3, 4, 3, 2, 3), (4, 5, 4, 3, 4), (5, 6, 5, 3, 5), (6, 7, 6, 4, 6), (8, 9, 7, 5, 7)],
     [(50, 30, 30, 30, 70, 30), (70, 30, 40, 30, 100, 30), (100, 50, 50, 30, 180, 40), (120, 60, 60, 30, 210, 40),
      (140, 70, 70, 30, 240, 50), (160, 80, 80, 30, 270, 60), (180, 90, 90, 30, 300, 70)]),
    ('S', 'inf', 'inf', ('중보병', '중보병'), 1.0, '잿빛 불사조 보병대',
     [('잿빛 수련병', 12), ('잿빛 견습전사', 18), ('잿빛 근위병', 24), ('잿빛 수호자', 30), ('잿빛 성전사', 36),
      ('잿빛 성기사', 42), ('불멸의 잿빛 전사', 48)],
     [(12, 11, 7, 7), (15, 13, 8, 8), (18, 15, 9, 9), (21, 17, 10, 10), (24, 19, 11, 11), (27, 21, 12, 12), (30, 24, 13, 13)],
     ('IF', 'PS', 'AT', 'SH', 'WM'),
     [(3, 3, 2, 2, 2), (4, 4, 3, 3, 3), (5, 5, 4, 4, 4), (6, 6, 5, 5, 5), (7, 7, 6, 6, 6), (8, 8, 7, 7, 7), (10, 10, 8, 8, 8)],
     [(120, 80, 100, 30, 30, 40), (150, 100, 120, 30, 30, 50), (180, 120, 150, 30, 30, 60), (210, 140, 180, 30, 30, 70),
      (240, 160, 210, 30, 30, 80), (270, 180, 240, 30, 30, 90), (300, 200, 270, 40, 40, 100)]),
    ('S', 'cav', 'cav', ('중기병', '중기병'), 1.8, '진홍의 불사조 기병대',
     [('진홍의 기마병', 12), ('진홍의 창기병', 18), ('진홍의 기병', 24), ('진홍의 기사', 30), ('진홍의 용기병', 36),
      ('진홍의 전투기사', 42), ('불멸의 진홍 기사', 48)],
     [(12, 13, 7, 7), (15, 16, 8, 8), (18, 19, 9, 9), (21, 21, 10, 10), (24, 24, 11, 11), (27, 27, 12, 12), (30, 30, 13, 13)],
     ('IF', 'PS', 'RI', 'HA', 'WM'),
     [(3, 3, 3, 0, 2), (4, 4, 4, 1, 3), (5, 5, 6, 1, 4), (6, 6, 7, 2, 5), (7, 7, 8, 2, 6), (8, 8, 9, 3, 7), (10, 10, 10, 4, 8)],
     [(120, 70, 130, 30, 30, 40), (150, 80, 160, 30, 30, 50), (180, 100, 190, 30, 30, 60), (210, 110, 220, 30, 30, 70),
      (240, 120, 250, 40, 30, 80), (270, 130, 280, 40, 30, 90), (300, 150, 300, 50, 30, 100)]),
    ('S', 'ar', 'rng', ('궁병', '궁병'), 1.0, '태양의 불사조 궁대',
     [('태양의 궁수', 12), ('태양의 명사수', 18), ('태양의 장궁병', 24), ('태양의 화염 궁수', 30), ('태양의 화염폭풍', 36),
      ('태양의 광휘 궁수', 42), ('불멸의 태양 궁수', 48)],
     [(12, 13, 8, 7), (15, 16, 9, 8), (18, 19, 10, 9), (21, 22, 11, 10), (24, 25, 12, 11), (27, 28, 13, 12), (30, 30, 14, 13)],
     ('IF', 'PD', 'AT', 'PS', 'WM'),
     [(3, 3, 3, 2, 2), (4, 4, 4, 3, 3), (5, 6, 5, 3, 4), (6, 7, 6, 4, 5), (7, 8, 7, 5, 6), (8, 9, 9, 6, 7), (10, 10, 10, 7, 8)],
     [(80, 40, 40, 120, 30, 40), (100, 50, 50, 150, 30, 50), (120, 60, 60, 210, 30, 60), (140, 70, 70, 240, 30, 70),
      (160, 80, 80, 270, 30, 80), (180, 90, 90, 300, 30, 90), (200, 100, 100, 350, 30, 100)]),
    ('H', 'inf', 'inf', ('중보병', '중보병'), 1.0, '불멸의 불사조 보병대',
     [('불멸의 수련병', 16), ('불멸의 견습전사', 22), ('불멸의 근위병', 28), ('불멸의 수호자', 34), ('불멸의 성전사', 40),
      ('불멸의 성기사', 46), ('승천한 불사조', 52)],
     [(15, 13, 9, 8), (18, 15, 10, 9), (21, 17, 11, 10), (24, 19, 12, 11), (27, 21, 13, 12), (30, 24, 14, 13), (33, 27, 15, 14)],
     ('IF', 'PS', 'AT', 'SH', 'WM'),
     [(4, 4, 3, 3, 3), (5, 5, 4, 4, 4), (7, 7, 5, 5, 5), (8, 8, 6, 6, 6), (9, 9, 7, 7, 7), (10, 10, 8, 8, 8), (11, 11, 9, 9, 9)],
     [(150, 100, 120, 30, 30, 50), (180, 120, 140, 30, 30, 60), (210, 140, 170, 30, 30, 70), (240, 160, 200, 30, 30, 80),
      (270, 180, 230, 30, 30, 90), (300, 200, 260, 40, 40, 100), (350, 220, 300, 50, 50, 120)]),
    ('H', 'cav', 'cav', ('중기병', '중기병'), 1.8, '천상의 불사조 기병대',
     [('천상의 기마병', 16), ('천상의 창기병', 22), ('천상의 기병', 28), ('천상의 기사', 34), ('천상의 용기병', 40),
      ('천상의 전투기사', 46), ('불사조 세라프', 52)],
     [(15, 15, 9, 8), (18, 18, 10, 9), (21, 21, 11, 10), (24, 24, 12, 11), (27, 27, 13, 12), (30, 30, 14, 13), (33, 33, 15, 14)],
     ('IF', 'PS', 'RI', 'HA', 'WM'),
     [(4, 4, 4, 1, 3), (5, 5, 5, 2, 4), (7, 7, 7, 2, 5), (8, 8, 8, 3, 6), (9, 9, 9, 3, 7), (10, 10, 10, 4, 8), (11, 11, 11, 5, 9)],
     [(150, 100, 150, 30, 30, 50), (180, 120, 180, 30, 30, 60), (210, 140, 210, 40, 30, 70), (240, 160, 240, 40, 30, 80),
      (270, 180, 270, 50, 30, 90), (300, 200, 300, 50, 30, 100), (350, 220, 350, 60, 40, 120)]),
    ('H', 'ar', 'rng', ('궁병', '궁병'), 1.0, '영원의 불사조 궁대',
     [('영원의 궁수', 16), ('영원의 명사수', 22), ('영원의 장궁병', 28), ('영원의 화염 궁수', 34), ('영원의 화염폭풍', 40),
      ('영원의 광휘 궁수', 46), ('불사조 예언자', 52)],
     [(15, 15, 10, 8), (18, 18, 11, 9), (21, 21, 12, 10), (24, 24, 13, 11), (27, 27, 14, 12), (30, 30, 15, 13), (33, 33, 16, 14)],
     ('IF', 'PD', 'AT', 'PS', 'WM'),
     [(3, 4, 3, 2, 3), (4, 5, 4, 3, 4), (5, 7, 5, 3, 5), (6, 8, 6, 4, 6), (7, 9, 7, 5, 7), (8, 10, 10, 6, 8), (9, 11, 11, 7, 9)],
     [(100, 50, 50, 150, 30, 50), (120, 60, 60, 180, 30, 60), (140, 70, 70, 240, 30, 70), (160, 80, 80, 270, 30, 80),
      (180, 90, 90, 300, 30, 90), (200, 100, 100, 350, 30, 100), (220, 120, 120, 400, 30, 120)]),
]


def mult(t):
    return 1.5 + (t - 1) / 12      # T1 1.5배 -> T7 2배


def rnd(x):
    return int(x + 0.5)


def join_cost(level, mounted):
    """PoP game_get_join_cost(설치본 scripts.txt 실측): ((레벨+5)^2 + 40) / 5, 말 탄 병종 2배."""
    c = ((level + 5) ** 2 + 40) // 5
    return c * 2 if mounted else c


def equip(fam, role, shape, t, g, tab=None):
    """tab: 다른 기사단 군단의 표(HEAD·BODY·HORSE·WEAPONS·T7_WEAPONS·T7_HORSE, build_orders.py). 없으면 불사조 표."""
    tab = tab or {}
    head, body, horse = tab.get('HEAD', HEAD), tab.get('BODY', BODY), tab.get('HORSE', HORSE)
    weap, t7w, t7h = tab.get('WEAPONS', WEAPONS), tab.get('T7_WEAPONS', T7_WEAPONS), tab.get('T7_HORSE', T7_HORSE)
    best = g >= BEST_FROM
    b = '@최고' if best else ''
    weapons = t7w.get((fam, role)) if t == 7 and (fam, role) in t7w else pick(weap[role], g)
    e = {f'무기{k + 1}': w + b for k, w in enumerate(weapons)}
    armor = '@최고' if best else ('@티어' if g >= 2 else '')
    e['머리'] = pick(head[shape], g) + armor
    e['몸통'] = pick(body[shape], g) + armor
    e['발'] = pick(FEET, g) + b
    e['손'] = pick(HAND, g) + b
    if role == 'cav':
        e['말'] = (t7h.get((fam, role)) if t == 7 and (fam, role) in t7h else pick(horse, g)) + b
    return e


M = TC.Module()
DET = TA.item_detail(M)
NOHORSE = TA.NOHORSE


def TA_DET(iid):
    """아이템 플래그(item_kinds1.txt)."""
    return DET[M.index[iid]][0]


def _stats():
    """아이템 아이디 → (머리 방어, 몸통 방어, 요구치, 값). build_orders.py가 사다리를 고를 때 쓴다."""
    from wbfmt import read_lines
    out = {}
    for ln in read_lines(os.path.join(M.dir, 'item_kinds1.txt')):
        t = ln.split()
        if t and t[0].startswith('itm_'):
            k = 4 + 2 * int(t[3])
            out[t[0]] = (int(t[k + 6]), int(t[k + 7]), int(t[k + 9]), int(t[k + 2]))
    return out


STATS = _stats()
MELEE = ('한손', '양손', '폴암')
RANGED = ('활', '석궁', '투척', '권총', '머스킷')
STR_T = ('한손', '양손', '폴암', '석궁')
STR_SWAP_OK = {'itm_Gae_Bolg'}     # D1-나: 힘을 30까지 올려 쓴다


def ceil(x):
    return int(math.ceil(x - 1e-9))


def gear(eq, tier=None, rules=None):
    """[(칸, id, 종류, 요구치, 근접 전환 종류)]. tier(와 tier_rules)를 주면 게임이 받는 접두사의 요구치 가산까지 더한다."""
    out = []
    for slot, v in eq.items():
        iid, _, imod = v.partition('@')
        i = M.index[iid]
        f, diff = DET[i]
        if tier:
            diff += TA.IMOD_REQ.get(TC.IM.IMODS[TC.parse_imod(M, imod or None, i, tier, rules)][0], 0)
        alt = TA.TYPES.get(DET[i + 1][0] & 0xff) if f & TA.NEXTMELEE and (f & 0xff) in TA.WEAPON_T else None
        out.append((slot, iid, TA.TYPES.get(f & 0xff), diff, alt))
    return out


def fit(nd, ranged_role):
    """장비에 맞춰 스킬·숙련·힘을 고친다(계획 P1~P5·P7·P10). 올리기만 하고, 해당 장비가 없는 스킬은 0."""
    s = nd['stats']
    g = gear(nd['equip'], nd.get('tier'), TIER_RULES)
    ws = [x for x in g if x[0].startswith('무기')]
    types = {x[2] for x in ws}
    horse = next((x for x in g if x[0] == '말'), None)
    # P10: 든 근접 종류(근접 무기·총의 근접 전환)는 근접 최고 숙련의 70% 이상
    held = {t for x in ws for t in (x[2], x[4]) if t in MELEE}
    top = max(s[TA.PROF_OF[t]] for t in MELEE)
    for t in held:
        s[TA.PROF_OF[t]] = max(s[TA.PROF_OF[t]], ceil(top * 0.7))
    # P1·P2: 투척
    thrown = [x for x in ws if x[2] == '투척']
    if thrown:
        main = max(s.get(TA.PROF_OF[x[2]], 0) for x in ws if x[2] in TA.PROF_OF and x[2] != '투척')
        s['투척'] = min(999, max(s['투척'], ceil(main * (0.5 if ranged_role else 0.6))))
        s['강투'] = min(15, max(max(x[3] for x in thrown), s['강타'] - 1))
    # P3: 방패(기병은 강타의 0.6, 모두 요구치 이상)
    shields = [x for x in ws if x[2] == '방패']
    if shields:
        need = max(1, max(x[3] for x in shields))
        base = TA_rnd(s['강타'] * 0.6) if horse else s['방패']
        s['방패'] = min(15, max(base, s['방패'], need))
    if horse:
        s['운동'] = max(s['운동'], TA_rnd(s['승마'] * 0.5))      # P4
        if not types & set(RANGED):
            s['기마 궁술'] = 0                                  # P5
        s['승마'] = max(s['승마'], horse[3])                      # P7
    for x in ws:                                                   # P7: 활 요구 강궁
        if x[2] == '활':
            s['강궁'] = max(s['강궁'], x[3])
    for sk, t in (('방패', '방패'), ('강궁', '활'), ('강투', '투척')):     # 장비 없는 스킬은 0
        if t not in types:
            s[sk] = 0
    if not horse:
        s['승마'] = s['기마 궁술'] = 0
    need = [(x[3], x[1]) for x in g if (x[0].startswith('무기') and x[2] in STR_T) or x[0] in ('머리', '몸통', '발', '손')]
    for diff, iid in need:                                         # P7: 요구 힘
        if diff > s['힘']:
            if diff - s['힘'] > 5 and iid not in STR_SWAP_OK:
                raise SystemExit(f"{nd['name']}: {iid} 요구 힘 {diff} > 힘 {s['힘']}(5 넘게 모자람, 장비를 바꿀 것)")
            s['힘'] = diff
    for k in ('강투', '방패', '운동', '승마', '기마 궁술', '강궁'):
        assert 0 <= s[k] <= 15, (nd['name'], k, s[k])


def TA_rnd(x):
    return int(x + 0.5)


# 성전 불사조 총사대(사용자가 게임에서 만든 13번째 트리, 2026-12-07 조정·확장). 계획 5절
# (Pool, 키, 이름, 유형, 레벨, 사다리 g, 승급 대상, 속성, 화기, 든 근접 숙련, 나머지 근접, (강철 피부, 강타, 운동, 무기 숙련), 무기)
GUNNERS = [
    (84, 'G84', '불사조 사격훈련병', '신병', 30, 3, ['G85'], (30, 32, 12, 10), 300, 180, 120, (5, 4, 5, 4),
     ['itm_arquebus_1', 'itm_knight_war_axe', 'itm_bullets_1', 'itm_bullets_1']),
    (85, 'G85', '불사조 화기신병', '궁병', 35, 4, ['G86'], (34, 36, 13, 11), 340, 200, 140, (6, 5, 6, 5),
     ['itm_matchlock', 'itm_Ravenstern_Longsword', 'itm_bullets_1', 'itm_bullets_1']),
    (86, 'G86', '불사조 화승총병', '궁병', 40, 5, ['G87'], (38, 41, 14, 12), 380, 230, 150, (7, 6, 7, 6),
     ['itm_arquebus_5', 'itm_hipparchus', 'itm_Fightingpriest_Sword', 'itm_bullets_1']),
    (87, 'G87', '불사조 정예 화승총병', '궁병', 45, 6, ['G88', 'G89'], (42, 46, 15, 13), 430, 260, 170, (8, 7, 8, 7),
     ['itm_arquebus_6', 'itm_hipparchus', 'itm_Net_flame_blade', 'itm_bullets_1']),
    (88, 'G88', '성전 불사조 엽병', '궁병', 50, 8, ['G90'], (48, 52, 16, 14), 480, 290, 190, (9, 9, 10, 8),
     ['itm_arquebus_3', 'itm_hipparchus', 'itm_YDSWD_Strengthen', 'itm_bullets_1']),
    (89, 'G89', '성전 불사조 저격병', '궁병', 50, 8, ['G93'], (48, 52, 16, 14), 480, 290, 190, (10, 8, 9, 8),
     ['itm_claudius', 'itm_eratosthenes', 'itm_Moonlight_Haze', 'itm_bullets_1']),
    (90, 'G90', '성전 불사조 돌격엽병', '궁병', 54, 9, ['G91'], (52, 56, 17, 15), 540, 320, 220, (10, 10, 11, 9),
     ['itm_arquebus_3', 'itm_hipparchus', 'itm_Rending_Blossom', 'itm_bullets_1']),
    (91, 'G91', '성전 불사조 화염엽병', '궁병', 58, 10, ['G92'], (56, 60, 18, 16), 600, 360, 240, (12, 12, 13, 11),
     ['itm_arquebus_3', 'itm_hipparchus', 'itm_Zangetsu', 'itm_bullets_1']),
    (92, 'G92', '성전 불사조 엽병대장', '궁병', 62, 11, [], (60, 64, 20, 18), 680, 410, 270, (14, 14, 15, 13),
     ['itm_hipparchus', 'itm_eratosthenes', 'itm_Excalibur', 'itm_bullets_1']),
    (93, 'G93', '성전 불사조 명포수', '궁병', 54, 9, ['G94'], (52, 56, 17, 15), 540, 320, 220, (10, 9, 10, 9),
     ['itm_claudius', 'itm_eratosthenes', 'itm_YDSWD_Strengthen', 'itm_bullets_1']),
    (94, 'G94', '성전 불사조 신탄사수', '궁병', 58, 10, ['G95'], (56, 60, 18, 16), 600, 360, 240, (12, 11, 12, 11),
     ['itm_claudius', 'itm_eratosthenes', 'itm_Moonlight_Haze', 'itm_bullets_1']),
    (95, 'G95', '성전 불사조 천벌 저격수', '궁병', 62, 11, [], (60, 64, 20, 18), 680, 410, 270, (14, 13, 14, 13),
     ['itm_claudius', 'itm_eratosthenes', 'itm_Excalibur', 'itm_bullets_1']),
]
GUN_COST = {30: (55, 1200, 4000), 35: (75, 1500, 5000), 40: (100, 1800, 6000), 45: (130, 2500, 7200),
            50: (180, 4000, 9000), 54: (250, 6000, 12000), 58: (340, 8000, 15000), 62: (450, None, None)}   # 주급, 승급 비용, 경험치
GUN_RECRUIT = 1113      # ((30+5)^2+40)//5 = 253 x 특수 비율 4 x 석궁 가중치 1.1 (D4)
GUN_CLASS = 6           # 사용자가 정한 병과 번호(7번째 부대)


def build_gunners(tab=None, names=None, tree_name='성전 불사조 총사대'):
    """names: 병종 이름 12개(GUNNERS 순서, 다른 기사단 군단). tab은 equip()와 같다."""
    nodes = []
    for n, (pool, key, name, typ, level, g, up, attrs, fire, melee, rest, sk, weapons) in enumerate(GUNNERS):
        name = names[n] if names else name
        st = dict(zip(('힘', '민첩', '지능', '카리스마'), attrs))
        held = {t for w in weapons for _, _, t0, _, alt in gear({'무기1': w}) for t in (t0, alt) if t in MELEE}
        for t in MELEE:
            st[TA.PROF_OF[t]] = melee if t in held else rest
        st.update({'활': 50, '석궁': 50, '투척': 50, '화기': fire})
        st.update({SKILL_KO[s]: 0 for s in SKILL_KO})
        st.update(dict(zip(('강철 피부', '강타', '운동', '무기 숙련'), sk)))
        b = '@최고' if g >= BEST_FROM else ''
        e = {f'무기{k + 1}': w + b for k, w in enumerate(weapons)}
        full = equip('S', 'inf', 'rng', 0, g, tab)
        e.update({k: v for k, v in full.items() if not k.startswith('무기')})
        wage, cost, xp = GUN_COST[level]
        nd = {'key': key, 'pool': pool, 'name': name, 'type': typ, 'tier': RULE[g], 'grade': g, 'level': level,
              'up': up, 'stats': st, 'wage': wage, 'equip': e, 'class': GUN_CLASS}
        if up:
            nd['upgrade_cost'], nd['upgrade_xp'] = cost, xp
        fit(nd, True)
        nodes.append(nd)
    return {'name': tree_name, 'recruit': True, 'recruit_cost': GUN_RECRUIT, 'root': 'G84', 'nodes': nodes}


def build(tab=None, names=None, gunners=False):
    """names: 트리마다 (트리 이름, 병종 이름 7개)(TREES 순서, 다른 기사단 군단). gunners면 총사대를 끝에 더한다."""
    trees, seen = [], set()
    for n, (fam, role, shape, types, weight, tname, tnames, attrs, skeys, skills, profs) in enumerate(TREES):
        if names:
            tname = names[n][0]
        F = FAM[fam]
        nodes = []
        for k in range(7):
            t = k + 1
            name, level = tnames[k]
            name = names[n][1][k] if names else name
            assert name not in seen, name
            seen.add(name)
            f = mult(t)
            st = {a: rnd(v * f) for a, v in zip(('힘', '민첩', '지능', '카리스마'), attrs[k])}
            st.update({p: min(999, rnd(v * f)) for p, v in zip(PROF_KO, profs[k])})
            st['화기'] = 0      # 적지 않으면 게임이 그 세이브의 값(전에 화기 병종으로 쓰던 자리)을 그대로 둔다
            st.update({SKILL_KO[s]: 0 for s in SKILL_KO})
            st.update({SKILL_KO[s]: min(15, rnd(v * f)) for s, v in zip(skeys, skills[k])})
            g = F['g'][k]
            nd = {'key': f'{fam}{role}{t}', 'name': name, 'type': types[0] if t <= 2 else types[1], 'tier': RULE[g],
                  'grade': g, 'level': level, 'up': [f'{fam}{role}{t + 1}'] if t < 7 else [], 'stats': st,
                  'wage': rnd(F['wage'][k] * weight), 'equip': equip(fam, role, shape, t, g, tab)}
            if t < 7:
                nd['upgrade_cost'] = F['up'][k]
                nd['upgrade_xp'] = rnd(UP_XP[k] * F['xp'])
            fit(nd, role in ('ar', 'xb'))
            nodes.append(nd)
        mounted = role == 'cav'
        cost = join_cost(tnames[0][1], mounted) * F['rec'] * (1 if mounted else weight)
        trees.append({'name': tname, 'recruit': True, 'recruit_cost': rnd(cost), 'root': nodes[0]['key'], 'nodes': nodes})
    if gunners:
        gun = build_gunners()
        for nd in gun['nodes']:
            assert nd['name'] not in seen, nd['name']
            seen.add(nd['name'])
        trees.append(gun)
    return trees


TIER_RULES = {
    '기초': {},
    '중하위': {'phoenix_armor': True, 'armor_imod': '기본'},
    '중급': {'phoenix_armor': True, 'armor_imod': '두꺼운'},
    '상급': {'phoenix_armor': True, 'armor_imod': '강화된', 'effect_weapons': 4, 'effect_weapons_ranged': 3},
    '최상급': {'phoenix_armor': True, 'armor_imod': '위엄 있는', 'effect_weapons': 4, 'effect_weapons_ranged': 3},
    '특수': {'phoenix_armor': True, 'armor_imod': '최고', 'effect_weapons': 4, 'effect_weapons_ranged': 3, 'all_best': True},
    '전설': {'phoenix_armor': True, 'armor_imod': '최고', 'effect_weapons': 4, 'effect_weapons_ranged': 3, 'all_best': True},
}


def make_spec(trees, slot, name, rules, about):
    return {'about': about, 'file': {'slot': slot, 'name': name}, 'recruit_cost': 0, 'active_tree': 1,
            'tier_order': ['기초', '중하위', '중급', '상급', '최상급', '특수', '전설'], 'tier_rules': rules, 'trees': trees}


def spec():
    """phoenix12.json의 명세(시험이 파일과 견준다)."""
    return make_spec(build(gunners=True), 4, '불사조 군단 12트리', TIER_RULES,
                     '불사조 군단 12트리(일반 6·특수 3·영웅 3, 84병종) + 성전 불사조 총사대(12병종, Pool 84~95). tools/pctf/trees/build_phoenix12.py가 설계서에서 생성한다(직접 고치지 말고 생성기를 고칠 것). 키 설명은 README.md')


def main():
    sp = spec()
    out = os.path.join(HERE, 'phoenix12.json')
    with open(out, 'w', encoding='utf-8') as fh:
        json.dump(sp, fh, ensure_ascii=False, indent=1)
        fh.write('\n')
    print('작성:', out, '트리', len(sp['trees']), '병종', sum(len(t['nodes']) for t in sp['trees']))
    for t in sp['trees']:
        print(f"  {t['name']}: 모집 {t['recruit_cost']}")


if __name__ == '__main__':
    main()
