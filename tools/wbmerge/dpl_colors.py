"""세력 색(빌드 20단계): 나라가 될 수 있는 세력(왕국 5, DFES 13, 놀도르)의 색을 서로 확실히 갈리게 바꾼다.

옛 색은 붉은·주황 계열(살레온·자투·무법 기사·싱갈·안개산·농민 반란군·메텐하임 변절자)과 초록 계열(파이어즈베인·뱀 교단·놀도르)이 서로 가까웠고(CIEDE2000 최소 8.4),
이단자·레이븐스턴·드'샤르는 어두운 지도 바탕에 묻혔다. 새 색은 서로, 그리고 고정한 흰색(이단심문단)·회색(플레이어 왕국 기본)과
최소 18.5 떨어지고 밝기 L* 54 이상이다(docs/dpl/DPL_02_LOG.md 7절).
- 새 게임: factions.txt의 색. 세이브: 세력 색은 세이브에 들어 있으므로 불러올 때마다(dpl_load 끝) faction_set_color로 맞춘다.
- 플레이어 왕국(플레이어가 고름)·이단심문단(흰색 그대로)·소기사단(무작위 색)은 건드리지 않는다."""

COLORS = [                                  # (세력, 옛 색, 새 색)
    ('fac_kingdom_1', 0xDB0F16, 0xFF2020),          # 살레온 왕국: 빨강
    ('fac_kingdom_2', 0x1A58B6, 0x0090E0),          # 레이븐스턴 왕국: 하늘색(밝게)
    ('fac_kingdom_3', 0x7A5B25, 0xFFD080),          # 드'샤르 공국: 모래색(밝게)
    ('fac_kingdom_4', 0x269900, 0x00B000),          # 파이어즈베인 왕국: 초록
    ('fac_kingdom_5', 0xFFDE00, 0xFFFF10),          # 바쿠스 제국: 노랑
    ('fac_singalians', 0x9E6060, 0xFFA0D0),         # 싱갈 부족: 분홍
    ('fac_adventurers', 0x8790BC, 0xA0B0FF),        # 모험가단: 연보라
    ('fac_robber_knights', 0xC55353, 0x20E0F0),     # 무법 기사: 청록
    ('fac_rebel_peasants', 0xEE7700, 0xFFA080),     # 농민 반란군: 살구
    ('fac_mystmountain', 0xFF7040, 0xFF0070),       # 안개산 부족: 진분홍
    ('fac_snake_cult', 0x3F8000, 0x60FF00),         # 뱀 교단: 연두
    ('fac_jatu', 0xB24629, 0xB09000),               # 자투: 황토
    ('fac_mett_renegades', 0xFF9933, 0xD07010),     # 메텐하임 변절자: 주황
    ('fac_veccavia', 0x00FF99, 0x70FFD0),           # 베카비아 왕국: 민트
    ('fac_barclay', 0xF0E68C, 0xB0C070),            # 바클레이 제국: 올리브
    ('fac_melitine', 0xB856C3, 0x9070D0),           # 멜리틴 제국: 보라
    ('fac_heretics', 0x51187C, 0xFF10E0),           # 이단자들: 자홍(밝게)
    ('fac_noldor_elves', 0x03C03C, 0x10B090),       # 놀도르: 청녹
    ('fac_noldor_castle', 0x03C03C, 0x10B090),
]
FIXED = {'fac_inquisition': 0xFFFFFF, 'fac_player_supporters_faction': 0xAAAAAA}     # 비교에만 쓰는 고정 색


def load_ops():
    return [f'faction_set_color {f} {new}' for f, _, new in COLORS]


def factions(L, error):
    """factions.txt 줄 목록에서 색 칸(세력 id 다음 세 번째)을 바꾼다. 옛 색이 아니면 멈춘다."""
    want = {f: (old, new) for f, old, new in COLORS}
    seen = set()
    for i, x in enumerate(L):
        t = x.split(' ')
        for j, tok in enumerate(t):
            if tok in want:
                old, new = want[tok]
                if int(t[j + 3]) != old:
                    error(f'{tok} 색이 {int(t[j + 3]):06X}(기대 {old:06X})')
                t[j + 3] = str(new)
                seen.add(tok)
                L[i] = ' '.join(t)
    if seen != set(want):
        error(f'factions.txt에 없는 세력 {sorted(set(want) - seen)}')
    return L
