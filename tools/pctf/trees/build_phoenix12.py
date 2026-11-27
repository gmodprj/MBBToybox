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
실행: py -I -X utf8 tools/pctf/trees/build_phoenix12.py
"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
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
           9: ['itm_Army_chief_sword', 'itm_Cavalas_sword', 'itm_Gae_Bolg_1', 'itm_Dmedia_Throwing_Knives']},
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
            5: ['itm_Empire_Spear', 'itm_Fightingpriest_Sword', 'itm_spak_knightsh', 'itm_Sarleon_spear'],
            6: ['itm_Empire_Spear', 'itm_Net_flame_blade', 'itm_spak_knightsh', 'itm_Stinger_Darts'],
            7: ['itm_knight_heavy_halberd', 'itm_Net_flame_blade', 'itm_Cavalas_shield', 'itm_toumingshou_Strengthen'],
            8: ['itm_knight_heavy_halberd', 'itm_GE_tou4_6', 'itm_Cavalas_shield', 'itm_toumingshou_Strengthen'],
            9: ["itm_Heaven's_Light", 'itm_GE_tou4_6', 'itm_eunomia_manifest', 'itm_Saxon_throwing_axes'],
            10: ["itm_Heaven's_Light", 'itm_Zangetsu', 'itm_eunomia_manifest', 'itm_Saxon_throwing_axes'],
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


def equip(fam, role, shape, t, g):
    best = g >= BEST_FROM
    b = '@최고' if best else ''
    weapons = T7_WEAPONS.get((fam, role)) if t == 7 and (fam, role) in T7_WEAPONS else pick(WEAPONS[role], g)
    e = {f'무기{k + 1}': w + b for k, w in enumerate(weapons)}
    armor = '@최고' if best else ('@티어' if g >= 2 else '')
    e['머리'] = pick(HEAD[shape], g) + armor
    e['몸통'] = pick(BODY[shape], g) + armor
    e['발'] = pick(FEET, g) + b
    e['손'] = pick(HAND, g) + b
    if role == 'cav':
        e['말'] = (T7_HORSE.get((fam, role)) if t == 7 and (fam, role) in T7_HORSE else pick(HORSE, g)) + b
    return e


def build():
    trees, seen = [], set()
    for fam, role, shape, types, weight, tname, names, attrs, skeys, skills, profs in TREES:
        F = FAM[fam]
        nodes = []
        for k in range(7):
            t = k + 1
            name, level = names[k]
            assert name not in seen, name
            seen.add(name)
            f = mult(t)
            st = {a: rnd(v * f) for a, v in zip(('힘', '민첩', '지능', '카리스마'), attrs[k])}
            st.update({p: min(999, rnd(v * f)) for p, v in zip(PROF_KO, profs[k])})
            st.update({SKILL_KO[s]: 0 for s in SKILL_KO})
            st.update({SKILL_KO[s]: min(15, rnd(v * f)) for s, v in zip(skeys, skills[k])})
            g = F['g'][k]
            nd = {'key': f'{fam}{role}{t}', 'name': name, 'type': types[0] if t <= 2 else types[1], 'tier': RULE[g],
                  'grade': g, 'level': level, 'up': [f'{fam}{role}{t + 1}'] if t < 7 else [], 'stats': st,
                  'wage': rnd(F['wage'][k] * weight), 'equip': equip(fam, role, shape, t, g)}
            if t < 7:
                nd['upgrade_cost'] = F['up'][k]
                nd['upgrade_xp'] = rnd(UP_XP[k] * F['xp'])
            nodes.append(nd)
        mounted = role == 'cav'
        cost = join_cost(names[0][1], mounted) * F['rec'] * (1 if mounted else weight)
        trees.append({'name': tname, 'recruit': True, 'recruit_cost': rnd(cost), 'root': nodes[0]['key'], 'nodes': nodes})
    return trees


spec = {
    'about': '불사조 군단 12트리(일반 6·특수 3·영웅 3, 84병종). tools/pctf/trees/build_phoenix12.py가 설계서에서 생성한다(직접 고치지 말고 생성기를 고칠 것). 키 설명은 README.md',
    'file': {'slot': 4, 'name': '불사조 군단 12트리'},
    'recruit_cost': 0,
    'active_tree': 1,
    'tier_order': ['기초', '중하위', '중급', '상급', '최상급', '특수', '전설'],
    'tier_rules': {
        '기초': {},
        '중하위': {'phoenix_armor': True, 'armor_imod': '기본'},
        '중급': {'phoenix_armor': True, 'armor_imod': '두꺼운'},
        '상급': {'phoenix_armor': True, 'armor_imod': '강화된', 'effect_weapons': 4, 'effect_weapons_ranged': 3},
        '최상급': {'phoenix_armor': True, 'armor_imod': '위엄 있는', 'effect_weapons': 4, 'effect_weapons_ranged': 3},
        '특수': {'phoenix_armor': True, 'armor_imod': '최고', 'effect_weapons': 4, 'effect_weapons_ranged': 3, 'all_best': True},
        '전설': {'phoenix_armor': True, 'armor_imod': '최고', 'effect_weapons': 4, 'effect_weapons_ranged': 3, 'all_best': True},
    },
    'trees': build(),
}
out = os.path.join(HERE, 'phoenix12.json')
with open(out, 'w', encoding='utf-8') as fh:
    json.dump(spec, fh, ensure_ascii=False, indent=1)
    fh.write('\n')
print('작성:', out, '트리', len(spec['trees']), '병종', sum(len(t['nodes']) for t in spec['trees']))
for t in spec['trees']:
    print(f"  {t['name']}: 모집 {t['recruit_cost']}")
