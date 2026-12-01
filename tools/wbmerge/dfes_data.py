"""DFES 자료(docs/dfes/DFES_01_DESIGN.md 2절): 세력 13개의 영웅·파티 틀·병종·증원 틀·가신, 설정, 슬롯 자리."""
S = 'trp_dfes_store'
BASE, W = 100, 64                     # 세력 k의 첫 슬롯 = BASE + W x k
N_VAS = 4
# 세력 칸
FAC, NH, H, PT, V, STATE, HIST, FDAY, LDAY, ALIVE, TERR, ROB, KILL, FIELD, TGT, TIME, REL, CALM, HEAL, KIN_AT = 0, 1, 2, 5, 8, 9, 10, 11, 12, 13, 14, 15, 16, 18, 20, 23, 30, 40, 41, 42
NEUTRAL, NATION, CRISIS, DECLINE, EXTINCT = range(5)
FAC_ON = 300                          # 세력 슬롯: 1 = DFES 국가
V61, V19 = 790, 791                   # 거점 슬롯: 원래 61·19 + 1
EMPTY, WAIT_GRANT = 792, 72           # 거점 슬롯: 주인 없이 지난 시간. 플레이어가 봉신인 나라는 이만큼 기다렸다가 AI 영주에게 준다
# 키, 세력, 영웅 [(병종, 파티 틀)], 문화권 병종 5단계, 정예(가신 장비), 가신 이름. field=True는 영웅 병종이 없는 세력(X7)
NATIONS = [
    dict(key='singal', fac='fac_singalians', heroes=[('trp_hero_burilgi', 'pt_burilgi_the_usurper')],
         tiers=['singalian_spearman', 'singalian_spearman', 'singalian_horseman', 'singalian_horseman', 'singalian_temptress'], elite=['Singalian_Adulterer', 'singalian_horseman'],
         names=['하미드', '자라', '무스타크', '살리마']),
    dict(key='advent', fac='fac_adventurers', heroes=[('trp_hero_oswald', 'pt_oswald'), ('trp_hero_meregan', 'pt_griffonsword'), ('trp_hero_kodan', 'pt_ironsword')],
         tiers=['adventurer', 'rogue_squire', 'rogue_squire', 'rogue_knight', 'hero_adventurer'], elite=['hero_adventurer', 'rogue_knight'],
         names=['로데릭', '에이다', '할스텐', '빈센트']),
    dict(key='robber', fac='fac_robber_knights', heroes=[('trp_hero_syla', 'pt_syla_uzas'), ('trp_hero_shalavan', 'pt_shalavan'), ('trp_hero_boris', 'pt_boristheraven')],
         tiers=['rogue_squire', 'squire_foreign', 'squire_northern', 'rogue_knight', 'knight_northern'], elite=['knight_northern', 'rogue_knight'],
         names=['가레온', '모르칸', '타리크', '브란']),
    dict(key='rebel', fac='fac_rebel_peasants', heroes=[('trp_hero_alaric', 'pt_brouhaha')],
         tiers=['manhunter', 'manhunter', 'sarleon_deserter', 'empire_deserter', 'noble_eastern'], elite=['noble_eastern', 'hero_adventurer'],
         names=['오토', '군터', '마르타', '디터']),
    dict(key='myst', fac='fac_mystmountain', heroes=[('trp_hero_wolfbode', 'pt_wolfbode')],
         tiers=['mountain_bandit', 'myst_warrior', 'myst_warrior', 'myst_shaman', 'bearclaw_berserker'], elite=['bearclaw_berserker', 'wolfbode_guard'],
         names=['울가르', '스토라', '크라그', '헤르야']),
    dict(key='snake', fac='fac_snake_cult', heroes=[('trp_hero_maltise', 'pt_dread_legion')],
         tiers=['snake_follower', 'snake_armsman', 'cobra_warrior', 'snake_priestess', 'anaconda_knight'], elite=['anaconda_knight', 'cobra_warrior'],
         names=['셀리스', '아즈라', '네피스', '이쉬타']),
    dict(key='jatu', fac='fac_jatu', heroes=[('trp_hero_kjuda', 'pt_jatu_k_juda'), ('trp_hero_zulkar', 'pt_jatu_zulkar')],
         tiers=['jatu_raider', 'jatu_raider', 'jatu_lancer', 'jatu_battlerider', 'jatu_warlord'], elite=['jatu_warlord', 'jatu_battlerider'],
         names=['토그릴', '아르반', '코르치', '우란']),
    dict(key='mett', fac='fac_mett_renegades', heroes=[('trp_hero_heynrich', 'pt_mett_obrist')],
         tiers=['mett_crossbow', 'mett_infantry', 'mett_heavy_crossbow', 'mett_greatsword', 'mett_forlorn'], elite=['mett_hauptmann', 'mett_forlorn'],
         names=['프리츠', '베른트', '루트거', '지크']),
    dict(key='vecc', fac='fac_veccavia', heroes=[('trp_hero_verante', 'pt_vecc_verante')],
         tiers=['veccavi_kral', 'veccavi_krom', 'veccavi_archer', 'veccavi_horse', 'veccavi_knight'], elite=['veccavi_queen_guard', 'veccavi_knight'],
         names=['밀레나', '이르카', '야나', '베스나']),
    dict(key='barclay', fac='fac_barclay', heroes=[('trp_hero_rufio', 'pt_barclay_rufio')],
         tiers=['barclay_adventurer', 'barclay_footman', 'barclay_sapper', 'barclay_sapper_adv', 'barclay_knight'], elite=['barclay_knight', 'barclay_lancer'],
         names=['에스테반', '로드리고', '이사벨', '디에고']),
    dict(key='melitine', fac='fac_melitine', heroes=[('trp_hero_kaspax', 'pt_melitine_kaspax')],
         tiers=['melitine_infantry', 'melitine_archer', 'melitine_horse_archer', 'melitine_lancer', 'melitine_cataphract'], elite=['melitine_cataphract', 'melitine_lancer'],
         names=['바실리오', '테오도라', '니케포로', '레온티오']),
    dict(key='inquis', fac='fac_inquisition', heroes=[('trp_hero_rasmus', 'pt_inquisitor')],
         tiers=['pendorian_cleric', 'pendorian_cleric', 'pendorian_warpriest', 'pendorian_battle', 'pendorian_righteous'], elite=['pendorian_righteous', 'pendorian_battle'],
         names=['안셀무스', '베네딕타', '코르넬리오', '이그나스']),
    dict(key='heretic', fac='fac_heretics', heroes=[('trp_hero_eyegrim', 'pt_eyegrim'), ('trp_seeress', 'pt_three_seers')], field=True,
         tiers=['heretic_minion', 'heretic_minion', 'heretic_worshipper', 'heretic_magnus', 'heretic_invoker'], elite=['heretic_invoker', 'heretic_magnus'],
         names=['말라그', '베스티아', '조라스', '네카르']),
]
N = len(NATIONS)
VASSALS = [f'trp_dfes_{n["key"]}_{i + 1}' for n in NATIONS for i in range(N_VAS)]
REINF = [f'pt_dfes_{n["key"]}_{x}' for n in NATIONS for x in 'abc']
# 세력끼리의 처음 관계(factions.txt, 조립 때 대조). 재중립화하면 이 값으로 돌아간다. 게임 중 이 관계를 바꾸는 것은 DFES 국가의 외교뿐이다
KIN = [
    [20, -20, -10, 0, -20, -20, -20, -10, -50, -50, -10, -20, 0],
    [-20, 30, -10, 0, -20, -20, -20, -20, 0, -20, -20, 0, -50],
    [-10, -10, 20, 0, -20, -20, -20, -20, -20, -20, -20, 0, -50],
    [0, 0, 0, 50, 0, 0, 0, 0, 0, 0, 0, 0, 0],
    [-20, -20, -20, 0, 20, -20, -20, -20, -20, -20, -20, 0, -20],
    [-20, -20, -20, 0, -20, 20, -20, -20, -20, -20, -20, -20, -50],
    [-20, -20, -20, 0, -20, -20, 80, -20, -20, -20, -20, -20, -50],
    [-10, -20, -20, 0, -20, -20, -20, 50, 0, -20, 0, 0, -20],
    [-50, 0, -20, 0, -20, -20, -20, 0, 20, -20, 0, 0, -50],
    [-50, -20, -20, 0, -20, -20, -20, -20, -20, 10, -20, 0, -50],
    [-10, -20, -20, 0, -20, -20, -20, 0, 0, -20, 10, 0, -50],
    [-20, 0, 0, 0, 0, -20, -20, 0, 0, 0, 0, 50, -100],
    [0, -50, -50, 0, -20, -50, -50, -20, -50, -50, -50, -100, 50],
]
# 설정: 키, 기본, 최소, 최대, 이름
CONF = [('day', 60, 0, 1000, '활동 시작일 (일)'), ('ratio', 120, 50, 500, '필요 전력 (수비의 %)'),
        ('chance', 15, 0, 100, '6시간마다 공격 확률 (%)'), ('garr', 100, 0, 500, '건국 주둔군 (%)')]
APPEAR = ('appear', 7, 0, 100, '영웅 출현 간격 (일, 0 = 원본)')
POWER = [('push', 120, 0, 500, '국가 공격 전력 (%, 0 = 원본)'), ('size', 150, 50, 500, '국가 부대 크기 (%)'), ('peace', 60, 0, 1000, '건국 뒤 강화 금지 (일)'),
         ('war', 15, 0, 1000, '전쟁 없으면 선전포고 (일)'), ('grace', 20, 0, 1000, '건국 유예 (일)'), ('heal', 1, 0, 20, '모든 세력 보충 (0 = 원본)')]
FULL_TOWN, FULL_CASTLE, ESCAPE = 450, 300, 15     # 하루 보충으로 채우는 주둔군, 사로잡힌 영주가 하루에 탈출할 확률(%)
SPARE = 3                             # 거점이 이만큼 남은 왕국에는 국가 공격·선전포고를 하지 않는다
MAXC = 10                             # 거점이 이만큼이면 국가 공격·선전포고를 원본에 맡긴다
OPTS = CONF + [APPEAR] + POWER        # 화면·기본값에 쓰는 설정 전부
# 출현 자리(원본 생성 스크립트와 같은 곳): 틀 → (거점, 이어진 개수). 원본이 무작위 도시에 내는 틀은 도시 18곳
SPOTS = dict(pt_burilgi_the_usurper=('p_ringer_1_spawn_point', 1), pt_oswald=('p_looter_spawn_point', 1), pt_griffonsword=('p_village_50', 1), pt_ironsword=('p_castle_32', 1), pt_syla_uzas=('p_town_3', 1),
             pt_shalavan=('p_castle_30', 1), pt_boristheraven=('p_town_8', 1), pt_brouhaha=('p_alpha_spawn_point', 1), pt_wolfbode=('p_mystmountain_spawn_point', 3), pt_dread_legion=('p_snake_cult1_spawn_point', 2),
             pt_jatu_k_juda=('p_jatu_nomads_spawn_point', 2), pt_jatu_zulkar=('p_jatu_nomads_spawn_point', 2), pt_mett_obrist=('p_town_1', 18), pt_vecc_verante=('p_town_1', 18), pt_barclay_rufio=('p_town_1', 18),
             pt_melitine_kaspax=('p_town_1', 18), pt_inquisitor=('p_inquisition1_spawn_point', 4), pt_eyegrim=('p_heretic_spawn_point', 4), pt_three_seers=('p_village_74', 1))
VARS = ['dfes_ver', 'dfes_on'] + [f'dfes_{k}' for k, *_ in CONF] + ['dfes_cnt', 'dfes_mute'] + ['dfes_appear'] + [f'dfes_{k}' for k, *_ in POWER] + [f'dfes_pad_v{i}' for i in range(7, 8)]      # dfes_appear는 예비 칸을 쓴다(세이브 번호 유지)
# 영웅 파티 틀의 평균 인원(점령군을 줄이지 않는 기준)
MEN = dict(pt_burilgi_the_usurper=600, pt_oswald=220, pt_griffonsword=280, pt_ironsword=200, pt_syla_uzas=430, pt_shalavan=380, pt_boristheraven=430, pt_brouhaha=700, pt_wolfbode=810, pt_dread_legion=900, pt_jatu_k_juda=460, pt_jatu_zulkar=390, pt_mett_obrist=590, pt_vecc_verante=410, pt_barclay_rufio=510, pt_melitine_kaspax=510, pt_inquisitor=830)
COLOR_NEWS, COLOR_BAD = 0x66CCFF, 0xFF6655


def troop(n):
    return 'trp_' + n


def reinf_stacks(n):
    """증원 틀 a(기본)·b(중간)·c(정예): [(병종, 최소, 최대)]."""
    t = [troop(x) for x in n['tiers']]
    return dict(a=[(t[0], 6, 10), (t[1], 6, 10), (t[2], 3, 6)], b=[(t[1], 4, 8), (t[2], 5, 9), (t[3], 3, 5)], c=[(t[2], 3, 6), (t[3], 3, 6), (t[4], 2, 5)])
