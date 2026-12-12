"""중립 국가 지위·모집(NFR) 자료(docs/nfr/NFR_01_DESIGN.md, README.md 4절 Q1~Q20).

등급표는 NFR_00_RESEARCH.md 6절(사용자 확정 Q17·Q18)을 병종 id로 옮긴 것. 세력 순서 = dfes_data.NATIONS."""
import dfes_data as D
import dpl_data as DD

S = 'trp_nfr_store'
BASE = 3200                     # 변수 base(병사 AI 3100~ 뒤)
N = D.N
KEYS = [n['key'] for n in D.NATIONS]
KEY = {k: i for i, k in enumerate(KEYS)}
TIER_NAMES = ['일반', '상위', '최상위', '특수']

# ---- 등급표: 세력 키 → [일반, 상위, 최상위, 특수]
TIERS = dict(
    singal=[
        ['trp_singalian_spearman', 'trp_singalian_horseman'],
        ['trp_singal_lair_leader'],
        ['trp_singalian_temptress'],
        ['trp_omen_seeker', 'trp_Singalian_Adulterer'],
    ],
    advent=[
        ['trp_caravan_guard', 'trp_sword_sister', 'trp_squire_western', 'trp_rogue_squire', 'trp_sea_raider'],
        ['trp_mercenary_armcrossbow', 'trp_mercenary_swordsman', 'trp_mercenary_cavalry', 'trp_maiden_cavalry', 'trp_adventurer', 'trp_fierd_armored_axeman',
         'trp_vanskerry_warrior', 'trp_maiden_adventurer', 'trp_knight_western', 'trp_knight_northern', 'trp_mercenary_sharp', 'trp_mercenary_sergeants', 'trp_hired_blade'],
        ['trp_rogue_knight', 'trp_maiden_noble', 'trp_fierd_berserker'],
        ['trp_hero_adventurer', 'trp_heroine_adventurer', 'trp_griffonsword_Cavalry'],
    ],
    robber=[
        ['trp_squire_northern', 'trp_squire_foreign'],
        ['trp_knight_northern', 'trp_dshar_ghazi_dervish', 'trp_dshar_deathwind', 'trp_knight_foreign', 'trp_empire_mortal', 'trp_raven_spear_raven', 'trp_shadow_marinus'],
        ['trp_empire_knight', 'trp_raven_spear_knight', 'trp_dshar_windrider'],
        ['trp_empire_immortal', 'trp_shadow_centurion'],
    ],
    rebel=[
        ['trp_manhunter', 'trp_noble_eastern', 'trp_rav_deserter', 'trp_sarleon_deserter', 'trp_empire_deserter', 'trp_fierd_deserter', 'trp_young_eastern', 'trp_squire_eastern'],
        ['trp_knight_eastern', 'trp_slaver_chief', 'trp_militia_ranger'],
        ['trp_mercenary_sergeants', 'trp_hired_blade'],
        ['trp_hero_adventurer'],
    ],
    myst=[
        ['trp_bandit', 'trp_mountain_bandit', 'trp_myst_lair_leader', 'trp_myst_warrior'],
        ['trp_myst_shaman', 'trp_myst_shaman_Blackrock'],
        ['trp_bearclaw_berserker'],
        ['trp_wolfbode_guard', 'trp_bearclaw_berserker_Beartooth', 'trp_myst_shaman_Whitewolf'],
    ],
    snake=[
        ['trp_snake_follower', 'trp_snake_armsman', 'trp_cobra_warrior', 'trp_zombie'],
        ['trp_snake_lair_leader', 'trp_dread_infantry', 'trp_azi_dahaka_cav'],
        ['trp_anaconda_juggernaught', 'trp_anaconda_knight', 'trp_snake_priestess'],
        ['trp_asp_vanguard', 'trp_azi_dahaka_priestess', 'trp_anaconda_tyrant'],
    ],
    jatu=[
        ['trp_jatu_merc'],
        ['trp_jatu_raider', 'trp_jatu_lancer', 'trp_jatu_battlerider'],
        ['trp_jatu_warlord', 'trp_Sha_Halu_escort'],
        ['trp_kjuda_kajahar', 'trp_zulkar_guard', 'trp_hero_adventurer'],
    ],
    mett=[
        ['trp_mett_avonteurer'],
        ['trp_mett_crossbow', 'trp_mett_infantry', 'trp_mett_heavy_crossbow', 'trp_mett_greatsword', 'trp_mett_spieszknecht'],
        ['trp_mett_hauptmann'],
        ['trp_mett_forlorn'],
    ],
    vecc=[
        ['trp_veccavi_kral', 'trp_veccavi_manor_owner', 'trp_veccavi_squire'],
        ['trp_veccavi_krom', 'trp_veccavi_archer', 'trp_veccavi_horse'],
        ['trp_veccavi_knight', 'trp_veccavi_uncut'],
        ['trp_veccavi_queen_guard'],
    ],
    barclay=[
        ['trp_barclay_adventurer'],
        ['trp_barclay_footman', 'trp_barclay_sapper', 'trp_barclay_Skirmishers', 'trp_barclay_sapper_adv', 'trp_rogue_knight'],
        ['trp_barclay_lancer', 'trp_barclay_Royal_Guard'],
        ['trp_barclay_knight'],
    ],
    melitine=[
        ['trp_melitine_nobleman', 'trp_melitine_merc', 'trp_melitine_recruit', 'trp_melitine_shield_skirmisher', 'trp_melitine_horseman', 'trp_melitine_militia'],
        ['trp_melitine_archer', 'trp_melitine_infantry', 'trp_melitine_armed_nobleman', 'trp_melitine_lancer', 'trp_melitine_horse_archer',
         'trp_melitine_foreign_mercenary_cavalry', 'trp_melitine_foreign_mercenary_horse_archer'],
        ['trp_melitine_knight', 'trp_melitine_imperial_guard_archer', 'trp_melitine_cataphract', 'trp_melitine_shock_infantry'],
        ['trp_melitine_shock_infantry2'],
    ],
    inquis=[
        ['trp_monk', 'trp_mercenary_armcrossbow', 'trp_mercenary_cavalry', 'trp_pendorian_cleric'],
        ['trp_mercenary_sharp', 'trp_hired_blade', 'trp_pendorian_warpriest'],
        ['trp_pendorian_battle'],
        ['trp_pendorian_righteous'],
    ],
    heretic=[
        ['trp_heretic_minion', 'trp_seer_initiate', 'trp_fallen', 'trp_heretic_lair_leader', 'trp_fallen_footman'],
        ['trp_fallen_veteran', 'trp_heretic_worshipper', 'trp_seer_favorite', 'trp_heretic_magnus', 'trp_fallen_warrior', 'trp_knight_eastern'],
        ['trp_bloodsworn_witch', 'trp_poss_doomguide', 'trp_heretic_invoker'],
        ['trp_fallen_revenant', 'trp_demonic_magnus', 'trp_doomguide', 'trp_Heretic_Death'],
    ],
)

# ---- 지위(Q7, Q12): 지위 r(1~7)의 문턱 = RANKS[r - 1], 여는 가장 높은 등급 = OPEN[r - 1]
RANKS = [0, 30, 60, 100, 150, 220, 300]
RANK_NAMES = ['협력자', '동지', '전사', '정예 전사', '지휘관', '장군', '수호자']
OPEN = [0, 0, 1, 1, 2, 2, 3]
WEEK_HOURS = 168
UNLIMITED_REL = 80

# ---- 보관 병종 슬롯
FB, FW = 100, 16                # 세력 k의 칸 = FB + FW * k (13개 x 16 = 100~307)
PTS, SHOWN, WEEK, CNT0 = 0, 1, 2, 3     # 점수, 마지막으로 알린 지위, 이번 주 시작 시각, 등급별 이번 주 모집 수(CNT0~CNT0+3)
HOLD = 7                        # 전투 뒤 아직 알리지 않은 점수 변화의 합. 지도의 한 시간 순환(nfr_tell)이 알리고 비운다
SEL, FROM, BACK, PEND, CSEL, BT_HOUR, BT_PARTY, NROW = 0, 1, 2, 3, 4, 5, 6, 7      # 고른 세력, 연 곳(0 현황, 1 대화, 2 거점 메뉴), 돌아갈 메뉴, 대화 뒤 열기, 치트 세력, 전투 기록(게임 시각 x 2 + 승패, 적 부대), 모집 줄 수
TAB, FRESH = 8, 9               # 모집 화면의 등급 탭, 새로 열림(수량 비움)
QDONE = 10                      # 방금 완료율로 센 퀘스트 번호 + 1(0 = 없음). 이어지는 end_quest가 두 번 세지 않게
RPOP = 11                       # 설정 화면의 확인 창(0 평소, 1 기본값 확인 창)
QMENU = 12                      # 메뉴가 퀘스트를 끝내는 중(1이면 지위 알림을 양피지용 어두운 색으로). nfr_patch가 메뉴의 호출마다 앞에서 1, 뒤에서 0으로 둔다
UI = 400                        # 화면 요소 400~499
ROWT, ROWN, ROWG = 500, 560, 620     # 모집 화면 줄 i의 병종, 수량, 등급(줄 최대 60)
LEFT = 680                      # 모집 계산 중 등급별 남은 수(680~683)
VIS = 700                       # 모집 화면에 보이는 줄 j의 줄 번호(700~713)
ROWC = 720                      # 모집 계산 중 줄 i의 한도·자리로 줄인 수(720~779)
# 칸 구역이 겹치지 않는지(화면을 열 때 UI 구역을 -1로 비우므로 겹치면 점수가 지워진다)
_AREAS = [(0, 13), (FB, FB + FW * N), (UI, UI + 100), (ROWT, ROWT + 60), (ROWN, ROWN + 60), (ROWG, ROWG + 60), (LEFT, LEFT + 4), (VIS, VIS + 14), (ROWC, ROWC + 60)]
assert FW >= max(CNT0 + 4, HOLD + 1) and HOLD >= CNT0 + 4 and all(a[1] <= b[0] for a, b in zip(sorted(_AREAS), sorted(_AREAS)[1:])), _AREAS
VROWS = 14                      # 모집 화면에 한 번에 보이는 줄(두 열 x 7). 한 등급이 이보다 많으면 넘는 줄이 안 보인다

# ---- 설정(Q5·Q8·Q3·Q4): (키, 기본, 최소, 최대, 이름표). 변수 nfr_d_<키> = 값 − 기본(0 = 기본, 옛 세이브에서도 기본)
OPTS = [('rel', 20, 0, 100, '점수 조건 관계 (봉신이 아닐 때)'), ('q_ok', 10, 0, 50, '그 나라 영주 퀘스트 성공'), ('q_fail', 5, 0, 50, '그 퀘스트 실패 (감점)'),
        ('win', 10, 0, 50, '그 나라와 전쟁 중인 나라에 이김 (최대)'), ('loss', 2, 0, 50, '그 싸움에서 짐 (감점)'), ('attack', 30, 0, 200, '그 나라와 싸움 (감점)'),
        ('gift', 10, 0, 50, '선물과 기부 1천 디나르마다 1 (한 번 최대)'), ('h1', 50, 0, 100, '영웅 보충: 상위 비율 (%)'), ('h2', 35, 0, 100, '영웅 보충: 최상위 비율 (%)'),
        ('vassal', 10, 0, 100, '가신 보충: 정예 확률 (%)')]
DEF = {k: d for k, d, *_ in OPTS}
# nfr_cheat = 설정 화면의 치트 켜기(1이면 현황 화면에 치트 버튼). 예비 칸 nfr_pad_1 자리를 써서 변수 번호가 그대로다(옛 세이브는 0 = 꺼짐)
VARS = ['nfr_off', 'nfr_free', *[f'nfr_d_{k}' for k, *_ in OPTS], 'nfr_cheat', 'nfr_pad_2', 'nfr_pad_3']

# ---- 부대 틀: 세력마다 상위·최상위·특수(영웅), 가신 정예, 상위 둘째·셋째 묶음(틀은 6칸이라 상위가 6을 넘는 세력은 묶음을 돌려 쓴다)
PT_KIND = ['h1', 'h2', 'h3', 'v', 'h1b', 'h1c']
H1_KINDS = [0, 4, 5]            # 상위 틀 묶음(PT_KIND 번호): 영웅 보충이 상위를 고르면 이 셋 중 하나를 고른다
PT = [[f'pt_nfr_{k}_{x}' for x in PT_KIND] for k in KEYS]
PTS_ALL = [p for row in PT for p in row]

# ---- 영웅·가신(대상 판정)
HEROES = [h for n in D.NATIONS if not n.get('field') for h, _ in n['heroes']] + list(DD.HERO_TRP)
# 세력마다 [(영웅 병종, 부대 틀)]: 원본 영웅 다음에 20단계의 새 영웅(dfes_hero_party의 영웅 번호 차례)
HEROES_OF = [list(n['heroes']) + [(t, p) for (k, _, _), t, p in zip(DD.HEROES, DD.HERO_TRP, DD.HERO_PT) if k == n['key']] for n in D.NATIONS]
VASSAL_RANGES = [(D.VASSALS[0], D.S), (DD.POOL[0], DD.S)]      # [처음, 끝) 병종 이름
# 야전 세력(이단자)의 영웅 부대 틀: 원본 둘 + 20단계가 더한 새 영웅
FIELD_PT = [p for n in D.NATIONS if n.get('field') for _, p in n['heroes']] + [p for (k, _, _), p in zip(DD.HEROES, DD.HERO_PT) if D.NATIONS[DD.KEY[k]].get('field')]
FIELD_KEY = [n['key'] for n in D.NATIONS if n.get('field')]


def template_troops(k, kind):
    """부대 틀의 병력 목록(최대 6).

    상위 h1·h1b·h1c: 상위가 6종 이하면 셋 다 상위 전부, 6종을 넘으면 세 묶음으로 엇갈려 나눈 것(서로 겹치지 않는다). 셋을 합치면 상위 전부.
    가신 정예 v: 최상위 앞 3 + 남은 칸만큼 상위 앞에서부터(최상위가 늘 들어간다)."""
    t = TIERS[KEYS[k]]
    if kind in ('h1', 'h1b', 'h1c'):
        n = 1 if len(t[1]) <= 6 else 3
        return t[1][('h1', 'h1b', 'h1c').index(kind) % n::n]
    if kind == 'v':
        top = t[2][:3]
        return top + t[1][:6 - len(top)]
    return {'h2': t[2], 'h3': t[3]}[kind][:6]


def template_min(lines, pid):
    """party_templates.txt 줄들에서 틀 pid의 최소 인원(병력 줄마다 min의 합)."""
    t = next(x for x in lines if x.split()[:1] == [pid]).split()
    st = [int(x) for x in t[6:] if x != '-1']
    return sum(st[i + 1] for i in range(0, len(st), 4))


def stack_size(kind, n):
    """병종마다의 (최소, 최대): 합이 영웅 상위·최상위·가신은 8~15, 특수는 3~6. 나머지는 앞 병종부터 하나씩. 병종마다 1 이상(그래서 4종인 특수 틀은 최소 합 4)."""
    lo, hi = (3, 6) if kind == 'h3' else (8, 15)
    return [(max(1, lo // n + (i < lo % n)), hi // n + (i < hi % n)) for i in range(n)]


def check(trp_names, lines):
    """등급표 병종이 입력에 있고 영웅이 아니며 세력마다 네 등급이 비지 않았는지. 오류 문장 목록."""
    hero = {}
    for x in lines:
        if x.startswith('trp_'):
            t = x.split()
            hero[t[0]] = int(t[4]) & 0x10      # 머리 줄: id 이름 복수 이미지 플래그 …
    err = []
    if sorted(TIERS) != sorted(KEYS):
        err.append(f'세력 키 {set(TIERS) ^ set(KEYS)}')
    for k in KEYS:
        for i, tier in enumerate(TIERS.get(k, [])):
            if not tier:
                err.append(f'{k} {TIER_NAMES[i]} 빔')
            for t in tier:
                if t not in trp_names:
                    err.append(f'{k} 병종 없음 {t}')
                elif hero.get(t):
                    err.append(f'{k} 영웅 병종 {t}')
            if len(set(tier)) != len(tier):
                err.append(f'{k} {TIER_NAMES[i]} 중복')
        if len(TIERS.get(k, [])) != 4:
            err.append(f'{k} 등급 수')
        if sum(len(x) for x in TIERS.get(k, [])) > ROWN - ROWT:
            err.append(f'{k} 줄 수 초과')
        if any(len(x) > VROWS for x in TIERS.get(k, [])):
            err.append(f'{k} 한 등급 줄 수가 화면 {VROWS}줄 초과')
        if len(TIERS.get(k, [])) == 4 and len(TIERS[k][1]) > 18:
            err.append(f'{k} 상위가 18개 초과(틀 묶음 3개로 다 담지 못함)')
    return err
