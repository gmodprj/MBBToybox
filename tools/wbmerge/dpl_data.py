"""외교(DPL) 자료(docs/dpl/README.md 4절): 새 영웅, 예비 영주, 조약 값, 규칙, 슬롯 자리."""
import dfes_data as D

S = 'trp_dpl_store'
P0 = 3243                       # 19단계 출력의 병종 수 = 이 단계 첫 병종 번호
BASE = 3000                     # 변수 base
# ---- 새 영웅: 세력 키 → [(이름, 정예 순번)]. 세력마다 영웅 3명이 되게
NEW = dict(singal=['카심', '라시다'], rebel=['하인츠', '레나'], myst=['그롬바크', '실바'], snake=['세트라', '나가린'], jatu=['테무게'],
           mett=['라인하르트', '오토칼'], vecc=['드라가나', '레이나'], barclay=['알폰소', '마르코스'], melitine=['안드로니코', '조에'],
           inquis=['그레고리오', '클레멘스'], heretic=['모르테스'])
HEROES = [(k, i, nm) for n in D.NATIONS for k in [n['key']] for i, nm in enumerate(NEW.get(k, []))]      # (세력 키, 순번, 이름)
HERO_TRP = [f'trp_dpl_h_{k}_{i + 1}' for k, i, _ in HEROES]
HERO_PT = [f'pt_dpl_h_{k}_{i + 1}' for k, i, _ in HEROES]
N_POOL = 120
POOL = [f'trp_dpl_p_{i + 1:03d}' for i in range(N_POOL)]
TROOPS = HERO_TRP + POOL + [S]
P1 = P0 + len(TROOPS) - 1       # 영주 구간 끝(보관 병종 제외)
NP = P1 - P0                    # 140
KILL = 56                       # DFES 세력 칸의 처치 기록 자리(원래 16~17, 이단자의 세 번째 영웅이 FIELD 18과 겹쳐 옮김)
MAX_POOL, POOL_PER = 30, 3      # 국가 영주 상한, 영지당 영주
# 예비 영주 이름 음절(세력 순서 = D.NATIONS). 이름 = 앞[j // 5] + 뒤[j % 5], j = 그 세력에 임명된 순번(0~29)
SYL = dict(
    singal=(['알', '카', '자', '하', '무', '파'], ['리드', '심', '미르', '단', '히르']),
    advent=(['에드', '로', '알', '윌', '가', '헨'], ['릭', '버트', '윈', '몬드', '라드']),
    robber=(['모르', '바르', '칼', '드레', '고', '브라'], ['칸', '독', '로스', '건', '반']),
    rebel=(['한', '오', '디', '군', '베', '프리'], ['스', '토', '터', '트', '렌']),
    myst=(['울', '토르', '스벤', '하', '그림', '비요'], ['가르', '비', '드', '콘', '른']),
    snake=(['셀', '아즈', '네', '이쉬', '사', '레'], ['리스', '라', '피스', '타', '미아']),
    jatu=(['테', '쿠', '바', '토', '자', '오'], ['무르', '빌라이', '투', '그릴', '칸']),
    mett=(['프리', '베른', '루트', '지크', '하인', '에크'], ['츠', '트', '거', '문트', '하르트']),
    vecc=(['밀', '이르', '야', '베스', '드라', '즈'], ['레나', '카', '나', '니카', '라']),
    barclay=(['에스', '로드', '디', '알', '페', '마'], ['테반', '리고', '에고', '론소', '르난']),
    melitine=(['바실', '테오', '니케', '레온', '알렉', '콘스'], ['리오', '도로', '포로', '티오', '시오']),
    inquis=(['안셀', '베네', '코르', '이그', '그레', '클레'], ['무스', '딕토', '넬리오', '나스', '멘스']),
    heretic=(['말', '베스', '조', '네', '카', '모르'], ['라그', '티아', '라스', '카르', '고스']),
)
NAMES = [[a + b for a in SYL[n['key']][0] for b in SYL[n['key']][1]] for n in D.NATIONS]       # 세력마다 30개

# ---- 조약 값(휴전 칸): 1~20 불가침, 21~40 무역, 41~60 방위, 61~80 동맹
TRUCE, TRADE, DEFENSE, ALLY = 20, 40, 60, 80
BONUS = {ALLY: (15, 40), DEFENSE: (10, 30), TRADE: (5, 20), TRUCE: (3, 10)}      # 관계 +a, 최대 b

# ---- 보관 병종 슬롯
# 0~9 사절(대상 세력, 조약 종류, 도착 시각, 공물(+주기 -받기), 요구 영지, 양도 영지)
ENV_FAC, ENV_KIND, ENV_DUE, ENV_GOLD, ENV_WANT, ENV_GIVE = 0, 1, 2, 3, 4, 5
OFFER_FAC, OFFER_KIND = 10, 11          # AI가 플레이어 나라에 낸 제안(질문 메뉴)
OFFER_DAY = 12                          # 그 제안을 낸 날(3일 지나도 남아 있으면 dpl_daily가 지운다). 옛 세이브는 0
OFFER_STEP = 13                         # 제안 메뉴의 단계: 0 받을지 묻기, 1 맺을지 확인하기
SEL, POP, TERMS_FAC, TERMS_GOLD, TERMS_WANT, TERMS_GIVE, TERMS_FROM = 20, 21, 22, 23, 24, 25, 26       # 화면 상태
PAGE, LPAGE, RPOP = 33, 34, 35           # 외교 화면 나라 목록의 쪽, 전령 화면 영주 목록의 쪽(0부터), 규칙 화면의 확인 창
TRIED_FAC, TRIED_DAY = 36, 37           # 상대의 강화 제안에 낸 조건이 거절된 세력과 날(그날 그 제안에서는 조건 줄을 숨긴다). 옛 세이브는 0
NAME_AT = 100                           # 예비 영주 j의 (세력 k * 100 + 이름 순번 + 1), 0 = 예비
POOL_DAY = 250                          # 세력 k의 다음 보충일(250 + k)
COUNT_AT = 270                          # 세력 k에 임명된 누계(이름 순번)
HERO_KILL = 290                         # 새 영웅 i의 처치 기준(store_num_parties_destroyed_by_player)
UI = 400                                # 화면 요소 번호 400~
GIFT_AT = 10000                         # 병종 t의 다음 선물 가능일(10000 + t), 거점 p는 20000 + p
# 영주 전령 명령(영주 파티의 파티 슬롯 903 명령, 904 대상 거점, 905 끝 시각). 900·901은 OMCS(만든 시각·전투 합류 시각), 902는 OSO(지부 공사 보석 수)가 쓴다
ORDER_SLOT = 903
ORD_NONE, ORD_FOLLOW, ORD_HOME, ORD_PATROL = 0, 1, 2, 3

VARS = ['dpl_ver', 'dpl_on', 'dpl_p1', 'dpl_p2', 'dpl_p3', 'dpl_p4', 'dpl_pool', 'dpl_pool_days', 'dpl_cnt', 'dpl_pad_1', 'dpl_pad_2', 'dpl_pad_3']
OPTS = [('on', 1, '조약 AI (나라끼리 조약을 맺고 올림)'), ('p1', 1, '싱갈 부족과 드\'샤르 공국 영구 동맹'), ('p2', 1, '성전: 이단심문단, 모험가단 대 이단자, 뱀 교단'),
        ('p3', 1, '이교: 이단자, 뱀 교단은 모두와 싸우고 강화하지 않음'), ('p4', 1, '원정대: 바클레이, 멜리틴은 중립 세력을 먼저 침'),
        ('pool', 1, '건국한 나라에 예비 영주 보충')]
POOL_DAYS = (3, 1, 30)                  # 기본, 최소, 최대

KEY = {n['key']: k for k, n in enumerate(D.NATIONS)}
CRUSADERS = [KEY['inquis'], KEY['advent']]
CULTS = [KEY['heretic'], KEY['snake']]
EXPED = [KEY['barclay'], KEY['melitine']]
SINGAL, DSHAR = KEY['singal'], 'fac_kingdom_3'
