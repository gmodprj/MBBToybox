"""불사조 군단(Phoenix Legion) 설계서 → PCTF 트리 명세 pctf_tree.json (2026-11-27).

설계서 수치(능력치·스킬·숙련도·레벨·비용·주급)를 옮기고, 사용자 지시를 적용한다.
- 능력치(속성·숙련도·스킬)는 설계서의 1.5~2배: 1티어 1.5배에서 7티어·영웅 2배까지 티어별로 올린다. 스킬은 엔진 한계 15, 숙련도는 999.
- 6갈래 분기는 견습 3종(검: 중장 보병·양손 전사 / 창: 창병·중장 기병 / 사수: 궁병·석궁병)으로 나눈다(PCTF 자식 최대 4, 파티 화면 버튼 2).
- 티어 대응: 1~2 기초, 3 중하위, 4 중급, 5 상급, 6 최상급, 7 전설, 영웅 특수.
- 장비 규칙: 3티어부터 머리·몸통 불사조 장비(강화 단계로 구분), 5티어부터 무기 4칸 스킬 장비(원거리는 3칸 + 탄약), 7티어·영웅은 모든 장비 최고 강화.
- 이름은 한국어(창병 5티어 Lancer는 '창벽병'으로 기병 4티어 '창기병'과 구분).
실행: py -I -X utf8 tools/pctf/trees/build_phoenix.py
"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
SKILL_KO = {'IF': '강철 피부', 'PS': '강타', 'PT': '강투', 'PD': '강궁', 'WM': '무기 숙련', 'SH': '방패',
            'AT': '운동', 'RI': '승마', 'HA': '기마 궁술'}
PROF_KO = ('한손 무기', '양손 무기', '폴암', '활', '석궁', '투척')
ALL_SKILLS = ('IF', 'PS', 'PT', 'PD', 'WM', 'SH', 'AT', 'RI', 'HA')
LEVEL = {1: 8, 2: 14, 3: 20, 4: 26, 5: 32, 6: 38, 7: 44, 'H': 50}
TIER = {1: '기초', 2: '기초', 3: '중하위', 4: '중급', 5: '상급', 6: '최상급', 7: '전설', 'H': '특수'}
UP_COST = {1: 100, 2: 250, 3: 400, 4: 600, 5: 900, 6: 1500}     # 이 병종에서 다음 티어로 1명 승급(6→7의 Emblem은 미지원)
WAGE = {1: 3, 2: 6, 3: 12, 4: 20, 5: 32, 6: 48, 7: 70}


def mult(t):
    return 2.0 if t == 'H' else 1.5 + (t - 1) / 12


def rnd(x):
    return int(x + 0.5)


def node(key, name, typ, t, attrs, skills, profs, equip, up=(), weight=1.0):
    f = mult(t)
    st = {k: rnd(v * f) for k, v in zip(('힘', '민첩', '지능', '카리스마'), attrs)}
    st.update({ko: min(999, rnd(v * f)) for ko, v in zip(PROF_KO, profs)})
    st.update({SKILL_KO[s]: min(15, rnd(skills.get(s, 0) * f)) for s in ALL_SKILLS})
    nd = {'key': key, 'name': name, 'type': typ, 'tier': TIER[t], 'level': LEVEL[t], 'up': list(up), 'stats': st,
          'wage': 1200 if t == 'H' else rnd(WAGE[t] * weight), 'equip': equip}
    if t in UP_COST and up:
        nd['upgrade_cost'] = UP_COST[t]
    return nd


B = '@최고'     # 7티어·영웅: 모든 장비 최고 강화
# 머리·몸통 강화 단계(티어 규칙 armor_imod)는 '@티어'로 붙인다.
HEAD = {   # 계열별 투구 줄(보병 계열 닫힌 샬레르, 기병 깃털 장식, 원거리 개방형)
    'inf': {3: 'itm_phoenix_barbutte_helmet', 4: 'itm_phoenix_helmet_a', 5: 'itm_phoenix_helmet_8', 6: 'itm_phoenix_helmet_7', 7: 'itm_phoenix_helmet_6'},
    'cav': {3: 'itm_phoenix_barbutte_helmet', 4: 'itm_phoenix_helmet_a', 5: 'itm_phoenix_helmet_5', 6: 'itm_phoenix_helmet_4', 7: 'itm_phoenix_helmet_3'},
    'rng': {3: 'itm_phoenix_barbutte_helmet', 4: 'itm_phoenix_helmet_a', 5: 'itm_phoenix_helmet_14', 6: 'itm_phoenix_helmet_13', 7: 'itm_phoenix_helmet_12'},
}
BODY = {3: 'itm_phoenix_armor', 4: 'itm_phoenix_armor', 5: 'itm_phoenix_plate', 6: 'itm_Phoenix_GM', 7: 'itm_Phoenix_GM_bl'}
BODY_CAV = {3: 'itm_phoenix_armor', 4: 'itm_phoenix_armor', 5: 'itm_phoenix_plate_with_cape', 6: 'itm_Phoenix_GM_cape', 7: 'itm_Phoenix_GM_bl_cape'}
FEET = {3: 'itm_mail_boots', 4: 'itm_melitine_plate_boots', 5: 'itm_heavy_iron_greaves', 6: 'itm_Elite_chimera_boots', 7: 'itm_Elite_chimera_boots'}
HAND = {3: 'itm_mail_mittens', 4: 'itm_black_steel_gauntlets', 5: 'itm_mail_mittens_2', 6: 'itm_wisby_gauntlets_black_L2', 7: 'itm_wisby_gauntlets_black_L2'}
HORSE = {3: 'itm_phoenix_sergeants_horse', 4: 'itm_phoenix_knight_horse', 5: 'itm_rmored_warhorse_phoenix',
         6: 'itm_rmored_warhorse_phoenix@활기찬', 7: 'itm_rmored_warhorse_phoenix'}


def kit(t, weapons, line='inf', horse=False):
    b = B if t == 7 else ''
    e = {f'무기{k + 1}': w + (b if '@' not in w else '') for k, w in enumerate(weapons)}
    e['머리'] = HEAD[line][t] + ('@최고' if t == 7 else '@티어')
    e['몸통'] = (BODY_CAV if horse else BODY)[t] + ('@최고' if t == 7 else '@티어')
    e['발'] = FEET[t] + b
    e['손'] = HAND[t] + b
    if horse:
        e['말'] = HORSE[t] + b
    return e


# 계열: (키 접두, 견습, 유형, 유지비 가중치, 투구 줄, 말, [(티어, 이름, (STR AGI INT CHA), 스킬, 숙련, 무기)])
LINES = [
    ('hi', 'rs', '중보병', 1.0, 'inf', False, [
        (3, '불사조 근위병', (16, 13, 7, 7), dict(IF=4, PS=3, AT=3, SH=3, WM=2), (150, 90, 120, 30, 30, 40),
         ['itm_empire_broadsword', 'itm_phoenix_heater_shield', 'itm_throwing_spears']),
        (4, '불사조 파수병', (19, 15, 8, 8), dict(IF=5, PS=4, AT=4, SH=5, WM=3), (180, 110, 145, 30, 30, 50),
         ['itm_kingslayer', 'itm_phoenix_battle_shield', 'itm_Centurion_Throwing_Spears']),
        (5, '불사조 성전사', (22, 17, 9, 9), dict(IF=6, PS=5, AT=5, SH=5, WM=4), (210, 130, 165, 30, 30, 60),
         ['itm_Fightingpriest_Sword', 'itm_spak_knightsh', 'itm_Sarleon_spear', 'itm_Stinger_Darts']),
        (6, '불사조 성기사', (25, 19, 10, 10), dict(IF=7, PS=6, AT=6, SH=6, WM=5), (240, 150, 185, 30, 30, 70),
         ['itm_Gladiator_Champion_Longsword', 'itm_Cavalas_shield', 'itm_black_keys', 'itm_knight_heavy_halberd']),
        (7, '영원의 불사조', (27, 21, 11, 11), dict(IF=9, PS=8, AT=7, SH=7, WM=6), (270, 170, 210, 40, 40, 80),
         ['itm_Excalibur', 'itm_eunomia_manifest', 'itm_Saxon_throwing_axes', "itm_Heaven's_Light"]),
    ]),
    ('gs', 'rs', '보병', 1.1, 'inf', False, [
        (3, '불사조 처단자', (17, 13, 7, 7), dict(IF=4, PS=5, AT=3, WM=3), (100, 180, 100, 30, 30, 60),
         ['itm_sword_of_war', 'itm_throwing_spears', 'itm_throwing_daggers']),
        (4, '불사조 파쇄자', (20, 15, 8, 8), dict(IF=5, PS=6, AT=4, WM=4), (110, 210, 110, 30, 30, 70),
         ['itm_Tin_Kam_Knight_Claymore', 'itm_pilum_immortal_spear', 'itm_war_darts']),
        (5, '불사조 집행자', (23, 17, 9, 9), dict(IF=6, PS=7, AT=5, WM=5), (120, 240, 120, 30, 30, 80),
         ['itm_Champion_Sword', 'itm_ancient_rune_double_axe', 'itm_Sarleon_spear', 'itm_Stinger_Darts']),
        (6, '불사조 철갑거인', (26, 19, 10, 10), dict(IF=8, PS=8, AT=6, WM=6), (130, 270, 130, 30, 30, 90),
         ['itm_Juggernaut', 'itm_Dire_sickle', 'itm_toumingshou_Strengthen', 'itm_Maryse_Throwing_Knives']),
        (7, '불사조 섬멸자', (29, 21, 11, 11), dict(IF=9, PS=9, AT=7, WM=7), (140, 300, 140, 30, 30, 100),
         ['itm_Army_chief_sword', 'itm_Cavalas_sword', 'itm_Gae_Bolg_1', 'itm_Dmedia_Throwing_Knives']),
    ]),
    ('sp', 'rp', '창병', 0.9, 'inf', False, [
        (3, '불사조 장창병', (16, 14, 7, 7), dict(IF=4, PS=3, AT=4, SH=3, WM=2), (100, 60, 180, 30, 30, 50),
         ['itm_north_spear', 'itm_empire_broadsword', 'itm_rohanshieldA', 'itm_jarid']),
        (4, '불사조 방진병', (19, 16, 8, 8), dict(IF=5, PS=4, AT=5, SH=4, WM=3), (120, 70, 210, 30, 30, 60),
         ['itm_yongquanspear', 'itm_kingslayer', 'itm_towershield_steel', 'itm_Centurion_Throwing_Spears']),
        (5, '불사조 창벽병', (22, 18, 9, 9), dict(IF=6, PS=5, AT=5, SH=5, WM=4), (140, 80, 240, 30, 30, 70),
         ['itm_Empire_Spear', 'itm_Fightingpriest_Sword', 'itm_spak_knightsh', 'itm_Sarleon_spear']),
        (6, '불사조 수호자', (25, 20, 10, 10), dict(IF=7, PS=6, AT=6, SH=6, WM=5), (160, 90, 270, 30, 30, 80),
         ['itm_knight_heavy_halberd', 'itm_Emirates_machete', 'itm_Cavalas_shield', 'itm_black_keys']),
        (7, '불사조 군주', (27, 22, 11, 11), dict(IF=9, PS=7, AT=7, SH=7, WM=6), (180, 100, 300, 30, 30, 90),
         ['itm_Gae_Bolg', 'itm_Codex_Sword', 'itm_eunomia_manifest', 'itm_Gae_Bolg_1']),
    ]),
    ('hc', 'rp', '중기병', 1.8, 'cav', True, [
        (3, '불사조 기수', (15, 15, 7, 7), dict(IF=3, PS=4, RI=5, HA=1, WM=3), (130, 80, 160, 30, 30, 40),
         ['itm_long_cavalry_lance', 'itm_empire_broadsword', 'itm_melitine_metal_shield']),
        (4, '불사조 창기병', (18, 18, 8, 8), dict(IF=4, PS=5, RI=6, HA=1, WM=4), (155, 90, 190, 30, 30, 40),
         ['itm_Empire_Religious_lance_a', 'itm_kingslayer', 'itm_phoenix_heater_shield']),
        (5, '불사조 기사', (21, 21, 9, 9), dict(IF=5, PS=6, RI=7, HA=2, WM=5), (180, 100, 220, 30, 30, 50),
         ['itm_Empire_Spear', 'itm_Fightingpriest_Sword', 'itm_spak_knightsh', 'itm_Sarleon_spear']),
        (6, '불사조 용기병', (24, 23, 10, 10), dict(IF=6, PS=7, RI=7, HA=2, WM=6), (210, 110, 250, 40, 30, 60),
         ['itm_knight_heavy_halberd', 'itm_Net_flame_blade', 'itm_Cavalas_shield', 'itm_toumingshou_Strengthen']),
        (7, '태양의 불사조', (26, 26, 11, 11), dict(IF=8, PS=8, RI=8, HA=3, WM=7), (240, 120, 280, 40, 30, 70),
         ["itm_Heaven's_Light", 'itm_GE_tou4_6', 'itm_eunomia_manifest', 'itm_Saxon_throwing_axes']),
    ]),
    ('ar', 'rr', '궁병', 1.0, 'rng', False, [
        (3, '불사조 궁수', (15, 16, 8, 7), dict(IF=3, PD=5, AT=5, PS=2, WM=3), (90, 50, 50, 180, 30, 40),
         ['itm_war_bow', 'itm_bodkin_arrows', 'itm_bodkin_arrows', 'itm_empire_broadsword']),
        (4, '불사조 명사수', (18, 19, 9, 8), dict(IF=4, PD=6, AT=6, PS=3, WM=4), (110, 60, 60, 210, 30, 40),
         ['itm_veccavia_long_bow', "itm_D'Shar_Arrows", "itm_D'Shar_Arrows", 'itm_kingslayer']),
        (5, '불사조 장궁병', (21, 22, 10, 9), dict(IF=5, PD=7, AT=7, PS=3, WM=5), (130, 60, 60, 240, 30, 50),
         ['itm_long_bow_2', 'itm_gondor_arrows_2', 'itm_Fightingpriest_Sword', 'itm_Stinger_Darts']),
        (6, '불사조 화염폭풍', (24, 25, 11, 10), dict(IF=7, PD=8, AT=8, PS=4, WM=6), (150, 70, 70, 270, 30, 60),
         ['itm_duskfall_bow_1', 'itm_spak_ar2', 'itm_Net_flame_blade', 'itm_Maryse_Throwing_Knives']),
        (7, '천상의 불사조', (27, 27, 12, 11), dict(IF=9, PD=9, AT=9, PS=5, WM=7), (170, 80, 80, 300, 30, 70),
         ['itm_Laria_Treasure', 'itm_spak_ar2', 'itm_Rending_Blossom', 'itm_Dmedia_Throwing_Knives']),
    ]),
    ('xb', 'rr', '석궁병', 1.1, 'rng', False, [
        (3, '불사조 석궁병', (15, 15, 8, 7), dict(IF=3, AT=4, PS=3, SH=2, WM=3), (100, 50, 50, 30, 180, 40),
         ['itm_balanced_crossbow', 'itm_steel_bolts', 'itm_empire_broadsword', 'itm_tab_shield_pavise_d']),
        (4, '불사조 노궁병', (18, 18, 9, 8), dict(IF=4, AT=5, PS=4, SH=3, WM=4), (120, 60, 60, 30, 210, 40),
         ['itm_heavy_crossbow', 'itm_elite_bolts', 'itm_kingslayer', 'itm_tab_shield_pavise_d']),
        (5, '불사조 발리스타', (21, 21, 10, 9), dict(IF=5, AT=6, PS=5, SH=3, WM=5), (140, 70, 70, 30, 240, 50),
         ['itm_Marleons_heavy_crossbow', 'itm_Marleons_steel_bolts', 'itm_Fightingpriest_Sword', 'itm_spak_knightsh']),
        (6, '불사조 관통자', (24, 24, 11, 10), dict(IF=7, AT=7, PS=6, SH=4, WM=6), (160, 80, 80, 30, 270, 60),
         ['itm_ebony_vanhelsingcrossbow', 'itm_ebony_bolts', 'itm_YDSWD_Strengthen', 'itm_Cavalas_shield']),
        (7, '불사조 심판자', (27, 27, 12, 11), dict(IF=9, AT=9, PS=7, SH=5, WM=7), (180, 90, 90, 30, 300, 70),
         ['itm_light_crossbow_1', 'itm_Marleons_steel_bolts', 'itm_Balrog', 'itm_eunomia_manifest']),
    ]),
]

nodes = [
    node('init', '불사조 수련병', '신병', 1, (9, 9, 6, 6), dict(IF=2, PS=2, AT=2, WM=1), (70, 50, 50, 30, 30, 30),
         {'무기1': 'itm_sword_medieval_a', '무기2': 'itm_tab_shield_kite_b', '머리': 'itm_mail_coif',
          '몸통': 'itm_gambeson', '발': 'itm_leather_boots'}, up=('rs', 'rp', 'rr')),
]
REC = dict(IF=3, PS=3, AT=3, WM=2, SH=2)
REC_ST = ((12, 12, 7, 7), REC, (100, 70, 80, 60, 60, 50))
REC_ARMOR = {'머리': 'itm_helmet_with_neckguard', '몸통': 'itm_mail_shirt', '발': 'itm_mail_chausses', '손': 'itm_leather_gloves'}
nodes += [
    node('rs', '불사조 견습전사 (검)', '보병', 2, *REC_ST,
         {'무기1': 'itm_vanskerry_sword', '무기2': 'itm_heater_shield_16', '무기3': 'itm_war_darts', **REC_ARMOR}, up=('hi3', 'gs3')),
    node('rp', '불사조 견습전사 (창)', '창병', 2, *REC_ST,
         {'무기1': 'itm_boar_spear', '무기2': 'itm_vanskerry_sword', '무기3': 'itm_heater_shield_16', **REC_ARMOR}, up=('sp3', 'hc3')),
    node('rr', '불사조 견습사수', '궁병', 2, *REC_ST,
         {'무기1': 'itm_long_bow', '무기2': 'itm_arrows', '무기3': 'itm_arrows', '무기4': 'itm_vanskerry_sword',
          '머리': 'itm_kettle_hat', '몸통': 'itm_leather_armor', '발': 'itm_mail_chausses', '손': 'itm_leather_gloves'},
         up=('ar3', 'xb3')),
]
for pre, _, typ, w, line, horse, tiers in LINES:
    for t, name, attrs, sk, pr, weapons in tiers:
        ttyp = '기병' if (horse and t == 3) else typ
        nodes.append(node(f'{pre}{t}', name, ttyp, t, attrs, sk, pr, kit(t, weapons, line, horse),
                          up=(f'{pre}{t + 1}',) if t < 7 else (), weight=w))

hero = node('asc', '승천한 불사조', '특수병', 'H', (30, 30, 15, 15),
            dict(IF=10, PS=10, AT=10, SH=10, RI=10, HA=10, WM=10, PD=10), (350, 350, 350, 350, 350, 300),
            {'무기1': 'itm_Cavalas_sword', '무기2': 'itm_Zangetsu', '무기3': 'itm_eunomia_manifest',
             '무기4': 'itm_Saxon_throwing_axes', '머리': 'itm_Phoenix_GM_helm_bl@최고', '몸통': 'itm_Phoenix_GM_bl_cape@최고',
             '발': "itm_Conqueredking's_Greaves", '손': "itm_knightking's_Gloves", '말': 'itm_Cavalas_warhorse'})
for k, v in list(hero['equip'].items()):
    if '@' not in v:
        hero['equip'][k] = v + '@최고'

spec = {
    'about': '불사조 군단(Phoenix Legion) 트리. tools/pctf/trees/build_phoenix.py가 설계서에서 생성한다(직접 고치지 말고 생성기를 고칠 것). 키 설명은 README.md',
    'file': {'slot': 3, 'name': '불사조 군단'},
    'recruit_cost': 0,
    'active_tree': 1,
    'tier_order': ['기초', '중하위', '중급', '상급', '최상급', '전설', '특수'],
    'tier_rules': {
        '기초': {},
        '중하위': {'phoenix_armor': True, 'armor_imod': '기본'},
        '중급': {'phoenix_armor': True, 'armor_imod': '두꺼운'},
        '상급': {'phoenix_armor': True, 'armor_imod': '강화된', 'effect_weapons': 4, 'effect_weapons_ranged': 3},
        '최상급': {'phoenix_armor': True, 'armor_imod': '위엄 있는', 'effect_weapons': 4, 'effect_weapons_ranged': 3},
        '전설': {'phoenix_armor': True, 'armor_imod': '최고', 'effect_weapons': 4, 'effect_weapons_ranged': 3, 'all_best': True},
        '특수': {'phoenix_armor': True, 'armor_imod': '최고', 'effect_weapons': 4, 'effect_weapons_ranged': 3, 'all_best': True},
    },
    'trees': [
        {'name': '불사조 군단', 'recruit': True, 'recruit_cost': 150, 'root': 'init', 'nodes': nodes},
        {'name': '불사조 영웅', 'recruit': True, 'recruit_cost': 20000, 'root': 'asc', 'nodes': [hero]},
    ],
}
out = os.path.join(HERE, 'pctf_tree.json')
with open(out, 'w', encoding='utf-8') as f:
    json.dump(spec, f, ensure_ascii=False, indent=1)
    f.write('\n')
print('작성:', out, '병종', len(nodes) + 1)
