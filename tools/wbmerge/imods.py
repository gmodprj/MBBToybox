"""아이템 접두사(item modifier) 표. 상점(uis_patch.py)과 PCTF(tools/pctf/core_patch.py)가 함께 쓴다.

출처(2026-11-25):
- 번호·영문 이름·가격 배율·등장 빈도: 게임 본체 Data/item_modifiers.txt(엔진이 읽는 파일, 줄 순서 = imod 번호)
- 한국어 이름: 설치 모듈 languages/en/item_modifiers.csv(pandol 한글화, '%s' 앞부분)
- 능력치 변화: 엔진에 하드코딩되어 파일에 없음. StrategyWiki Mount&Blade Weapons/Armor/Horses 표(조사 문서 참고)
아이템마다 붙을 수 있는 접두사는 item_kinds1.txt의 비트(가격 다음 필드, 비트 번호 = imod 번호)이고 엔진 연산 item_has_modifier로 확인한다.
가격 배율은 정수 연산을 위해 백분율(배율 x 100)로 둔다.
"""

# (영문 id, 한국어 접두사, 가격 배율 x100, 등장 빈도)
IMODS = [
    ('plain', '', 100, 1.0), ('cracked', '금이 간', 50, 1.0), ('rusty', '녹슨', 55, 1.0), ('bent', '굽은', 65, 1.0),
    ('chipped', '이 나간', 72, 1.0), ('battered', '낡은', 75, 1.0), ('poor', '볼품없는', 80, 1.0), ('crude', '조잡한', 83, 1.0),
    ('old', '오래된', 86, 1.0), ('cheap', '싸구려', 90, 1.0), ('fine', '우수한', 190, 0.6), ('well_made', '잘 만들어진', 250, 0.5),
    ('sharp', '예리한', 160, 0.6), ('balanced', '균형 잡힌', 350, 0.5), ('tempered', '단련된', 670, 0.4), ('deadly', '치명적인', 850, 0.3),
    ('exquisite', '정교한', 1450, 0.3), ('masterwork', '걸작', 1750, 0.3), ('heavy', '무거운', 190, 0.7), ('strong', '튼튼한', 490, 0.4),
    ('powerful', '강력한', 320, 0.4), ('tattered', '해진', 50, 1.0), ('ragged', '남루한', 70, 1.0), ('rough', '거친', 60, 1.0),
    ('sturdy', '튼튼한', 170, 0.5), ('thick', '두꺼운', 260, 0.35), ('hardened', '단단한', 390, 0.3), ('reinforced', '강화된', 650, 0.25),
    ('superb', '뛰어난', 250, 0.25), ('lordly', '위엄 있는', 1150, 0.25), ('lame', '절름발이', 40, 1.0), ('swaybacked', '등이 휜', 60, 1.0),
    ('stubborn', '고집 센', 90, 1.0), ('timid', '겁 많은', 180, 1.0), ('meek', '온순한', 180, 1.0), ('spirited', '활기찬', 650, 0.6),
    ('champion', '명마', 1450, 0.2), ('fresh', '신선한', 100, 1.0), ('day_old', '하루가 지난', 100, 1.0),
    ('two_day_old', '이틀이 지난', 90, 1.0), ('smelling', '냄새가 나는', 40, 1.0), ('rotten', '썩은', 5, 1.0),
    ('large_bag', '큰 자루에 든', 190, 0.3),
]
IMOD = {k: i for i, (k, *_) in enumerate(IMODS)}
N_IMODS = len(IMODS)

# 위키 표의 능력치 변화(조사 문서용 짧은 설명). 비어 있으면 위키에 값이 없음.
STATS = {
    'cracked': '무기 피해 -5 / 방어 -4', 'rusty': '무기 피해 -3 / 방어 -3', 'bent': '피해 -3, 속도 -3', 'chipped': '피해 -1',
    'battered': '방어 -2', 'crude': '방어 -1', 'tattered': '방어 -3', 'ragged': '방어 -2',
    'heavy': '무기 피해 +2, 속도 -2 / 말 방어 +3, 돌격 +4, 체력 +10', 'balanced': '피해 +3, 속도 +3',
    'strong': '활 피해 +3, 속도 -3, 요구 +2', 'tempered': '검 피해 +4', 'masterwork': '피해 +5, 속도 +1, 요구 +4',
    'large_bag': '수량 증가(투척 +1, 볼트 +3, 화살 +4)', 'sturdy': '방어 +1', 'thick': '방어 +2', 'hardened': '방어 +3',
    'reinforced': '방어 +4', 'lordly': '방어 +6', 'lame': '말 속도 -5, 기동 -5', 'swaybacked': '말 속도 -2, 기동 -2',
    'stubborn': '말 체력 +5, 요구 +1', 'spirited': '말 속도·기동·돌격 +1', 'champion': '말 속도·기동·돌격 +2, 요구 +2',
}

# '최고 등급(자동)': 아이템이 허용하는 접두사 중 가격 배율이 가장 높은 것(좋은 쪽 접두사만)
AUTO_ORDER = [IMOD[k] for k in sorted(
    ('fine', 'well_made', 'sharp', 'balanced', 'tempered', 'deadly', 'exquisite', 'masterwork', 'heavy', 'strong', 'powerful',
     'sturdy', 'thick', 'hardened', 'reinforced', 'superb', 'lordly', 'spirited', 'champion', 'large_bag'),
    key=lambda k: -IMODS[IMOD[k]][2])]

# 상점 강화 콤보의 순서: 가격 배율이 낮은 것부터(기본은 배율 1.0 자리)
SHOP_ORDER = sorted(range(N_IMODS), key=lambda i: (IMODS[i][2], i))

# 상점 강화 단계(2026-11-29): 장비 유형(item_get_type) → 그 유형에 쓰이는 좋은 쪽 접두사 전부. 아이템 정의의 허용 비트가 비었거나 일부만 있어도
# 상점에서는 이 단계를 모두 고를 수 있다(비트에 있는 다른 접두사는 그대로 더 보인다). 설치 모듈에서 같은 유형 장비에 실제로 붙는 것만 넣었고,
# 변형에 딸린 소수 예외(투척 겸용 한손의 large_bag 8개, 왕관·망토의 fine 10개)는 그 아이템에만 남긴다.
_MELEE = ('fine', 'heavy', 'balanced', 'tempered', 'exquisite', 'masterwork')
_ARMOR = ('sturdy', 'thick', 'superb', 'hardened', 'reinforced', 'lordly')
_AMMO, _GUN = ('large_bag',), ('fine', 'masterwork')
STAGES = {t: tuple(IMOD[k] for k in ks) for t, ks in {
    1: ('heavy', 'spirited', 'champion'), 2: _MELEE, 3: _MELEE, 4: _MELEE, 5: _AMMO, 6: _AMMO, 7: ('thick', 'reinforced'),
    8: ('fine', 'strong', 'masterwork'), 9: ('fine', 'balanced', 'masterwork'), 10: ('heavy', 'balanced', 'large_bag'),
    12: _ARMOR, 13: _ARMOR, 14: _ARMOR, 15: _ARMOR, 16: _GUN, 17: _GUN, 18: _AMMO}.items()}


def shop_allows(itype, mask, i):
    """상점 강화 콤보에 접두사 i가 나오는지(uis_patch.py가 만드는 연산과 같은 규칙)."""
    return i == 0 or bool(mask >> i & 1) or i in STAGES.get(itype, ())


def label(i):
    """'위엄 있는 (가격 x11.5)' 꼴. 기본은 '기본 (접두사 없음)'."""
    k, ko, pct, _ = IMODS[i]
    if i == 0:
        return '기본 (접두사 없음)'
    mul = f'{pct // 100}.{pct % 100:02d}'.rstrip('0').rstrip('.')
    return f'{ko} (가격 x{mul})'


def masks_of(item_kinds_path):
    """item_kinds1.txt → 아이템 번호 순 접두사 비트 목록."""
    out = []
    with open(item_kinds_path, encoding='utf-8', errors='replace') as f:
        for ln in f:
            t = ln.split()
            if t and t[0].startswith('itm_'):
                n = int(t[3])
                out.append(int(t[4 + 2 * n + 3]))
    return out
