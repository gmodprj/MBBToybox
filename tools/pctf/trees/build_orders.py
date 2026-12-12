"""기사단 군단 18개(불사조 외 모든 기사단) 트리 명세 생성기 (2026-12-10, docs/pctf-order-legions-plan.md).

불사조 군단 12트리 + 성전 불사조 총사대(build_phoenix12.py, 13트리 96병종)를 틀로, 기사단마다 같은 구조·수치의 13트리를 만든다.
사용자 결정(2026-12-10):
- 불사조 외 기사단 18개 모두. 공용 파일 자리를 1~29로 늘리고 기사단마다 한 파일(자리 10~27).
- 총사대까지 13트리 96병종.
- 장비: 불사조 장비 사다리의 칸마다 그 기사단 장비(이름·아이디에 기사단이 든 것과 기사단 병종이 입는 것) 가운데
  방어력이 가장 가까운 것을, 없으면 같은 문화권 병종의 장비를 쓴다. 방패·기병창·말도 같은 방식.
- 이름: '불사조'를 기사단 이름으로 바꾸고, 특수·영웅 트리 수식어와 대표 병종 이름은 기사단마다 새로 정한다.
수치(레벨·속성·스킬·숙련·비용·주급·경험치)와 무기 사다리(효과 장비)는 불사조 군단과 같고, fit()이 장비에 맞춰 고친다.
실행: py -I -X utf8 tools/pctf/trees/build_orders.py   → tools/pctf/trees/orders/<기사단>.json 18개
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import build_phoenix12 as P  # noqa: E402

M = P.M
OUT = os.path.join(HERE, 'orders')
THICK, REINF, LORD = 25, 27, 29
NEED_IMOD = {'기초': None, '중하위': 0, '중급': THICK, '상급': REINF, '최상급': LORD, '특수': None, '전설': None}

# 기사단: 자리, 아이템 아이디·한국어 이름 정규식, 기사단 병종, 문화권 병종 접두사, 이름 주제
#   stem 줄기, inf7·cav7 일반 보병·기갑 최종, ar 일반 궁병 트리와 T5·T6·T7, s 특수 수식어 3개와 최종 3개, h 영웅 수식어 3개와 최종 3개,
#   gun 총사대 수식어·T8 원소·T12 이름 앞말, ov 개별 이름 고침
ORDERS = [
    dict(slug='dragon', slot=10, name='용 기사단 군단', id_re=r'dragon', ko_re=r'^용 |용 기사|용기사|용 문양', cp=['rav_'],
         troops=['trp_dragon_knight', 'trp_dragon_drake'], stem='용', inf7='고룡 근위대', cav7='화룡 기사',
         ar=('용 화염궁대', '용 화염 궁수', '용 화염폭풍', '용의 숨결'),
         s=('흑린', '홍염의', '뇌운의'), s7=('불멸의 흑린 전사', '불멸의 홍염 기사', '불멸의 뇌운 궁수'),
         h=('고룡의', '천룡의', '태고의'), h7=('승천한 용', '용왕 기사', '용의 예언자'),
         gun=('화룡', '화염', '천벌'), ov={'Ncav6': '용 돌격기병'}),
    dict(slug='lion', slot=11, name='사자 기사단 군단', id_re=r'(?<!snow)lion', ko_re=r'사자 기사|사자문장|맹사자|백사자|네메아', cp=['sarleon_'],
         troops=['trp_lion_knight', 'trp_lion_squire'], stem='사자', inf7='왕의 사자 근위대', cav7='황금 사자 기사',
         ar=('사자 포효궁대', '사자 포효 궁수', '사자 포효폭풍', '사자왕의 사수'),
         s=('은갈기', '황금갈기', '백합의'), s7=('불멸의 은갈기 전사', '불멸의 황금갈기 기사', '불멸의 백합 궁수'),
         h=('왕의', '성왕의', '영광의'), h7=('사자왕의 검', '사자왕 기사', '사자의 예언자'),
         gun=('왕립 사자', '포효', '심판')),
    dict(slug='immortal', slot=12, name='불멸자 군단', id_re=r'immortal', ko_re=r'불멸자', cp=['empire_'],
         troops=['trp_empire_immortal'], stem='불멸자', inf7='황제 불멸 근위대', cav7='불멸 군단장',
         ar=('불멸자 사수대', '불멸자 정예 사수', '불멸자 일제사수', '불멸 군단 사수장'),
         s=('흑철', '자줏빛', '독수리의'), s7=('불사의 흑철 전사', '불사의 자줏빛 기사', '불사의 독수리 궁수'),
         h=('영겁의', '황제의', '군단의'), h7=('불멸 프리무스', '불멸 집정관', '불멸 예언자'),
         gun=('제국 불멸', '화염', '천벌')),
    dict(slug='windrider', slot=13, name='바람기수 군단', id_re=r'windrider', ko_re=r'바람기수', cp=['dshar_'],
         troops=['trp_dshar_windrider'], stem='바람', inf7='사막 바람 근위대', cav7='폭풍 바람기수',
         ar=('바람 화살궁대', '바람 화살 궁수', '바람 모래폭풍', '천공의 바람 사수'),
         s=('모래', '신기루의', '사막의'), s7=('불멸의 모래 전사', '불멸의 신기루 기사', '불멸의 사막 궁수'),
         h=('선지자의', '하늘의', '별의'), h7=('승천한 사막 전사', '천공의 바람기수', '별의 예언자'),
         gun=('사막 바람', '열풍', '천벌')),
    dict(slug='valkyrie', slot=14, name='발키리 군단', id_re=r'valkyrie', ko_re=r'발키리', cp=['fierd_'],
         troops=['trp_lady_valkyrie', 'trp_vanskerry_valkyrie'], stem='발키리', inf7='방패처녀 근위대', cav7='전장의 발키리',
         ar=('발키리 서리궁대', '발키리 서리 궁수', '발키리 눈보라', '극광의 사수'),
         s=('서리', '극광의', '눈보라의'), s7=('불멸의 서리 전사', '불멸의 극광 기사', '불멸의 눈보라 궁수'),
         h=('영웅의', '전쟁신의', '운명의'), h7=('승천한 발키리', '발키리 여왕', '운명의 예언자'),
         gun=('북부 발키리', '서리', '천벌')),
    dict(slug='griffon', slot=15, name='그리폰 기사단 군단', id_re=r'griff|gryph', ko_re=r'그리폰', cp=['pendor_'],
         troops=['trp_griffon_knight', 'trp_griffon_retainer', 'trp_griffon_knight_commander', 'trp_griffon_knight2'], stem='그리폰',
         inf7='그리폰 왕실 근위대', cav7='하늘의 그리폰', ar=('그리폰 깃털궁대', '그리폰 깃털 궁수', '그리폰 돌풍', '창공의 그리폰'),
         s=('은날개', '금발톱', '바람깃'), s7=('불멸의 은날개 전사', '불멸의 금발톱 기사', '불멸의 바람깃 궁수'),
         h=('펜도르의', '천상의', '영원의'), h7=('승천한 그리폰', '그리폰 기사장', '그리폰 예언자'),
         gun=('왕립 그리폰', '돌풍', '천벌')),
    dict(slug='falcon', slot=16, name='매 기사단 군단', id_re=r'falcon', ko_re=r'^매 |매 기사|매 정예|매의 ', cp=['maiden_'],
         troops=['trp_falcon_knight', 'trp_falcon_talon'], stem='매', inf7='매의 발톱 근위대', cav7='하늘매 기사',
         ar=('매 사냥궁대', '매 사냥 궁수', '매 질풍', '매의 눈'),
         s=('은깃', '질풍의', '여명의'), s7=('불멸의 은깃 전사', '불멸의 질풍 기사', '불멸의 여명 궁수'),
         h=('맹세의', '하늘의', '영원의'), h7=('승천한 매', '매 여왕 기사', '매의 예언자'),
         gun=('여명의 매', '질풍', '천벌')),
    dict(slug='ravenspear', slot=17, name='까마귀 창 기사단 군단', id_re=r'raven_?spear|ravenspear', ko_re=r'까마귀 ?창', cp=['rav_'],
         troops=['trp_raven_spear_knight', 'trp_raven_spear_raven'], stem='까마귀', inf7='까마귀 창 근위대', cav7='까마귀 창 기사장',
         ar=('까마귀 흑깃궁대', '까마귀 흑깃 궁수', '까마귀 깃폭풍', '흉조의 사수'),
         s=('칠흑', '핏빛', '밤의'), s7=('불멸의 칠흑 전사', '불멸의 핏빛 기사', '불멸의 밤 궁수'),
         h=('망령의', '저승의', '예언의'), h7=('승천한 까마귀', '까마귀 군주', '까마귀 예언자'),
         gun=('까마귀 창', '흑깃', '흉조')),
    dict(slug='radiant', slot=18, name='광휘의 십자가 군단', id_re=r'radiant', ko_re=r'광휘의 십자가', cp=['pendor_'],
         troops=['trp_radiant_cross_knight', 'trp_radiant_cross_attendant'], stem='광휘', inf7='성십자 근위대', cav7='십자가의 기사장',
         ar=('광휘 성광궁대', '광휘 성광 궁수', '광휘 빛의 폭풍', '천상의 사수'),
         s=('백은', '성배의', '순례의'), s7=('불멸의 백은 전사', '불멸의 성배 기사', '불멸의 순례 궁수'),
         h=('순교자의', '천상의', '영원의'), h7=('승천한 성인', '광휘의 대천사', '십자가의 예언자'),
         gun=('광휘 십자', '성광', '천벌')),
    dict(slug='clarion', slot=19, name='나팔부름 군단', id_re=r'clarion', ko_re=r'나팔부름', cp=['sarleon_'],
         troops=['trp_clarion_ranger', 'trp_clarion_warden'], stem='나팔부름', inf7='나팔부름 수호대', cav7='나팔부름 전령기사',
         ar=('나팔부름 순찰궁대', '나팔부름 순찰 궁수', '나팔부름 숲사냥꾼', '라리아 파수장'),
         s=('푸른숲', '전령의', '숲의'), s7=('불멸의 푸른숲 전사', '불멸의 전령 기사', '불멸의 숲 궁수'),
         h=('맹약의', '천둥의', '고목의'), h7=('승천한 파수꾼', '나팔부름 대장', '숲의 예언자'),
         gun=('나팔부름', '천둥', '천벌')),
    dict(slug='dawn', slot=20, name='새벽 기사단 군단', id_re=r'dawn', ko_re=r'새벽', cp=['pendor_', 'vanskerry_'],
         troops=['trp_dawn_knight', 'trp_dawn_wyvern'], stem='새벽', inf7='여명의 근위대', cav7='새벽 와이번 기사',
         ar=('새벽 서광궁대', '새벽 서광 궁수', '새벽 빛폭풍', '아침별 사수'),
         s=('은빛', '황금날개', '샛별의'), s7=('불멸의 은빛 전사', '불멸의 황금날개 기사', '불멸의 샛별 궁수'),
         h=('태양의', '와이번의', '영원의'), h7=('승천한 새벽', '새벽 와이번 군주', '새벽의 예언자'),
         gun=('여명', '서광', '천벌')),
    dict(slug='ebony', slot=21, name='흑단 건틀릿 군단', id_re=r'ebony_?(knight|gaunt|plate)', ko_re=r'흑단 기사|흑단 건틀릿', cp=['pendor_'],
         troops=['trp_ebony_gauntlet', 'trp_ebony_hammer'], stem='흑단', inf7='흑단 철벽 근위대', cav7='흑단 철기 기사',
         ar=('흑단 철시궁대', '흑단 철시 궁수', '흑단 강철폭풍', '흑단 명궁'),
         s=('강철', '철갑의', '먹빛'), s7=('불멸의 강철 전사', '불멸의 철갑 기사', '불멸의 먹빛 궁수'),
         h=('철혈의', '불굴의', '심연의'), h7=('흑단 망치왕', '흑단 철기왕', '흑단 예언자'),
         gun=('흑단 건틀릿', '강철', '천벌')),
    dict(slug='shadow', slot=22, name='그림자 군단', id_re=r'shadow_?(legion|cent)', ko_re=r'그림자 군단', cp=['empire_'],
         troops=['trp_shadow_centurion', 'trp_shadow_marinus'], stem='그림자', inf7='그림자 친위대', cav7='그림자 군단 기병장',
         ar=('그림자 암흑궁대', '그림자 암흑 궁수', '그림자 어둠폭풍', '밤의 집정관'),
         s=('먹구름', '달빛의', '심야의'), s7=('불멸의 먹구름 전사', '불멸의 달빛 기사', '불멸의 심야 궁수'),
         h=('어둠의', '망각의', '그늘의'), h7=('군단의 마리누스', '그림자 집정관', '그림자 예언자'),
         gun=('그림자 군단', '암흑', '천벌')),
    dict(slug='silvermist', slot=23, name='은빛안개 군단', id_re=r'silvermist', ko_re=r'은빛안개', cp=['pendor_'],
         troops=['trp_silvermist_ranger', 'trp_silvermist_halberdier'], stem='은빛안개', inf7='안개 장막 근위대', cav7='은빛안개 기사장',
         ar=('은빛안개 순찰궁대', '은빛안개 순찰 궁수', '은빛안개 추적자', '안개의 명궁'),
         s=('이슬', '서리꽃', '달안개'), s7=('불멸의 이슬 전사', '불멸의 서리꽃 기사', '불멸의 달안개 궁수'),
         h=('고요의', '은월의', '영원의'), h7=('승천한 순찰자', '은빛안개 대장', '안개의 예언자'),
         gun=('은빛안개', '안개', '천벌')),
    dict(slug='eventide', slot=24, name='황혼 기사단 군단', id_re=r'eventide', ko_re=r'황혼', cp=['pendor_', 'singalian_'],
         troops=['trp_eventide_knight', 'trp_eventide_ghilman'], stem='황혼', inf7='저녁별 근위대', cav7='황혼의 가면 기사',
         ar=('황혼 노을궁대', '황혼 노을 궁수', '황혼 노을폭풍', '저물녘 명궁'),
         s=('땅거미', '석양의', '박명의'), s7=('불멸의 땅거미 전사', '불멸의 석양 기사', '불멸의 박명 궁수'),
         h=('길만의', '밤하늘의', '영원의'), h7=('승천한 길만', '황혼 기사장', '황혼의 예언자'),
         gun=('황혼', '노을', '천벌')),
    dict(slug='wolves', slot=25, name='그림자 늑대 군단', id_re=r'shadow_?wol|shadowwol', ko_re=r'그림자 늑대', cp=['empire_'],
         troops=['trp_shadowwolves_knight', 'trp_wolf_squire'], stem='늑대', inf7='늑대왕 근위대', cav7='그림자 늑대 기사',
         ar=('늑대 사냥궁대', '늑대 사냥 궁수', '늑대 울부짖음', '달밤의 사냥꾼'),
         s=('잿털', '은송곳니', '달빛'), s7=('불멸의 잿털 전사', '불멸의 은송곳니 기사', '불멸의 달빛 궁수'),
         h=('백랑의', '흑랑의', '야행의'), h7=('승천한 늑대', '늑대 군주', '늑대 예언자'),
         gun=('그림자 늑대', '야습', '천벌')),
    dict(slug='scorpion', slot=26, name='전갈 암살자 군단', id_re=r'scorpion', ko_re=r'전갈', cp=['dshar_'],
         troops=['trp_scorpion_assassin_knight', 'trp_scorpion_squire'], stem='전갈', inf7='전갈 독침 근위대', cav7='사막 전갈 기사',
         ar=('전갈 독침궁대', '전갈 독침 궁수', '전갈 독안개', '죽음의 독침'),
         s=('모래', '황사의', '맹독의'), s7=('불멸의 모래 전사', '불멸의 황사 기사', '불멸의 맹독 궁수'),
         h=('암살자의', '사신의', '그림자의'), h7=('승천한 전갈', '전갈 군주', '전갈의 예언자'),
         gun=('사막 전갈', '맹독', '천벌')),
    dict(slug='kraken', slot=27, name='크라켄 군단', id_re=r'kraken', ko_re=r'크라켄', cp=['fierd_'],
         troops=['trp_kraken_knight', 'trp_kraken_squire'], stem='크라켄', inf7='심해 근위대', cav7='폭풍의 리다리',
         ar=('크라켄 해일궁대', '크라켄 해일 궁수', '크라켄 소용돌이', '심연의 사수'),
         s=('파도', '폭풍의', '물보라'), s7=('불멸의 파도 전사', '불멸의 폭풍 기사', '불멸의 물보라 궁수'),
         h=('심해의', '바다신의', '자매의'), h7=('승천한 크라켄', '크라켄 군주', '폭풍의 예언자'),
         gun=('크라켄', '해일', '천벌')),
]

# 불사조 이름 → 틀. {o} 줄기, {s}·{h} 수식어. 트리 순서는 P.TREES와 같다
N_TREE = ['{o} 보병대', '{o} 파쇄대', '{o} 창벽대', '{o} 기갑기사단', None, '{o} 관통대',
          '{s0} {o} 보병대', '{s1} {o} 기병대', '{s2} {o} 궁대', '{h0} {o} 보병대', '{h1} {o} 기병대', '{h2} {o} 궁대']
N_NODE = [
    ['{o} 보병 신병', '{o} 보병', '{o} 근위병', '{o} 수호병', '{o} 성전사', '{o} 성기사', '{inf7}'],
    ['{o} 파쇄 신병', '{o} 대검 견습병', '{o} 파쇄병', '{o} 약탈자', '{o} 처형자', '{o} 파괴자', '{o} 섬멸자'],
    ['{o} 창병 신병', '{o} 창병', '{o} 장창병', '{o} 방진병', '{o} 정예 창병', '{o} 창벽 수호자', '{o} 창벽 군주'],
    ['{o} 기마 신병', '{o} 기마병', '{o} 창기병', '{o} 기병', '{o} 기사', '{o} 용기병', '{cav7}'],
    ['{o} 궁수 신병', '{o} 궁수', '{o} 명사수', '{o} 장궁병', '{ar1}', '{ar2}', '{ar3}'],
    ['{o} 석궁 신병', '{o} 석궁병', '{o} 강궁병', '{o} 정밀 사수', '{o} 발리스타병', '{o} 관통자', '{o} 심판자'],
    ['{s0} 수련병', '{s0} 견습전사', '{s0} 근위병', '{s0} 수호자', '{s0} 성전사', '{s0} 성기사', '{s70}'],
    ['{s1} 기마병', '{s1} 창기병', '{s1} 기병', '{s1} 기사', '{s1} 용기병', '{s1} 전투기사', '{s71}'],
    ['{s2} 궁수', '{s2} 명사수', '{s2} 장궁병', '{s2} 전투 궁수', '{s2} 폭풍 궁수', '{s2} 근위 궁수', '{s72}'],
    ['{h0} 수련병', '{h0} 견습전사', '{h0} 근위병', '{h0} 수호자', '{h0} 성전사', '{h0} 성기사', '{h70}'],
    ['{h1} 기마병', '{h1} 창기병', '{h1} 기병', '{h1} 기사', '{h1} 용기병', '{h1} 전투기사', '{h71}'],
    ['{h2} 궁수', '{h2} 명사수', '{h2} 장궁병', '{h2} 전투 궁수', '{h2} 폭풍 궁수', '{h2} 근위 궁수', '{h72}'],
]
G_NODE = ['{o} 사격훈련병', '{o} 화기신병', '{o} 화승총병', '{o} 정예 화승총병', '{g} 엽병', '{g} 저격병',
          '{g} 돌격엽병', '{g} {ge}엽병', '{g} 엽병대장', '{g} 명포수', '{g} 신탄사수', '{g} {gx} 저격수']
ROLE_KEY = ['inf', 'gs', 'sp', 'cav', 'ar', 'xb']


def fmt(o):
    f = dict(o=o['stem'], inf7=o['inf7'], cav7=o['cav7'], ar1=o['ar'][1], ar2=o['ar'][2], ar3=o['ar'][3],
             g=o['gun'][0], ge=o['gun'][1], gx=o['gun'][2])
    for k in range(3):
        f[f's{k}'], f[f'h{k}'], f[f's7{k}'], f[f'h7{k}'] = o['s'][k], o['h'][k], o['s7'][k], o['h7'][k]
    return f


def names_for(o):
    f = fmt(o)
    trees = []
    for k, (tt, nodes) in enumerate(zip(N_TREE, N_NODE)):
        tname = o['ar'][0] if tt is None else tt.format(**f)
        nn = [n.format(**f) for n in nodes]
        fam = P.TREES[k][0]
        for t in range(7):
            key = f'{fam}{P.TREES[k][1]}{t + 1}'
            nn[t] = o.get('ov', {}).get(key, nn[t])
        trees.append((tname, nn))
    gun = (f"{o['gun'][0]} 총사대", [n.format(**f) for n in G_NODE])
    return trees, gun


# ---------------------------------------------------------------- 장비 후보
I = {n: i for i, n in enumerate(M.items)}
_inv = None
SHORT = []  # 기준보다 15 넘게 약한 칸(종류, 모양, g, 아이템, 값, 기준). 기사단마다 make()가 비운다


def inventories():
    global _inv
    if _inv is None:
        from wbfmt import read_lines
        L = read_lines(os.path.join(M.dir, 'troops.txt'))
        _inv = {}
        for n, ln in enumerate(L):
            if ln.startswith('trp_'):
                nums = [int(x) for x in L[n + 1].split()]
                _inv[ln.split()[0]] = [M.items[nums[j]] for j in range(0, len(nums), 2) if 0 <= nums[j] < len(M.items)]
    return _inv


def stats(iid):
    """(머리 방어, 몸통 방어, 요구치, 값). item_kinds1.txt"""
    return P.STATS[iid]


def pools(o):
    inv = inventories()
    own, cult = set(), set()
    for it in M.items:
        i = I[it]
        if i in M.excluded or M.type[i] not in (1, 4, 7, 12, 13):
            continue
        if re.search(o['id_re'], it, re.I) or re.search(o['ko_re'], M.name(i)):
            own.add(it)
    for tr in o['troops']:
        own |= set(inv.get(tr, []))
    for tr, items in inv.items():
        if any(tr.startswith('trp_' + p) for p in o['cp']):
            cult |= set(items)
    keep = lambda s: {x for x in s if I[x] not in M.excluded and M.type[I[x]] in (1, 4, 7, 12, 13)}  # noqa: E731
    own = keep(own)
    return own, keep(cult) - own


def tiers_of(g0, g1):
    return {P.RULE[g] for g in range(g0, g1)}


def ok_imods(it, g0, g1):
    for t in tiers_of(g0, g1):
        m = NEED_IMOD.get(t)
        if m and not M.allows(I[it], m):
            return False
    return True


def generic_horses():
    """어느 기사단·불사조 이름도 없는 말(기사단·문화권 말이 모자랄 때 벌점 10으로 쓴다)"""
    pat = '|'.join([o['id_re'] for o in ORDERS] + ['phoenix'])
    return {it for it in M.items if M.type[I[it]] == 1 and I[it] not in M.excluded and not re.search(pat, it, re.I)}


def ladder(ref, own, cult, typ, val, shape=None, lo=2, extra=()):
    """불사조 사다리(ref: {g: 아이템})의 g ≥ lo 칸을 기사단(없으면 문화권) 장비로. 칸마다 기준 아이템의 방어력에 가장 가까운 것(내려가지 않게).
    extra: 더 쓸 (후보, 벌점) 묶음. 강화 단계 검사는 머리·몸통만(tree_cfg armor_imod와 같다)."""
    keys = sorted(ref)
    out, prev = {}, -1
    for n, g in enumerate(keys):
        if g < lo:
            out[g] = ref[g]
            continue
        g1 = keys[n + 1] if n + 1 < len(keys) else 12
        target, rdiff = val(ref[g]), stats(ref[g])[2]
        best = None
        # 기준 -15 안에서 먼저 찾고, 그 기사단·문화권 장비가 다 약하면(드'샤르 등) 하한 없이 가장 가까운(강한) 것
        for floor in (target - 15, -1):
            for src, pen in ((own, 0), (cult, 6), *extra):
                for it in sorted(src):
                    if M.type[I[it]] != typ or (typ in (12, 13) and not ok_imods(it, g, g1)) or stats(it)[2] > rdiff + 6:
                        continue
                    v = val(it)
                    if v < prev or v < floor:
                        continue
                    nm = M.name(I[it])
                    bonus = -1 if (shape == 'cav' and '망토' in nm) or (shape == 'rng' and '개방' in nm) else 0
                    score = abs(v - target) + pen + bonus + (3 if it in out.values() else 0)
                    if best is None or score < best[0]:
                        best = (score, it)
            if best:
                break
        if best is None:
            raise SystemExit(f"{typ} 사다리 g{g}: 기사단·문화권 후보 없음(기준 {ref[g]})")
        out[g] = best[1]
        prev = val(best[1])
        if prev < target - 15:
            SHORT.append((typ, shape, g, best[1], prev, target))
    return out


def pick_like(ref, own, cult, typ, val, extra=lambda it: True):
    target, rdiff = val(ref), stats(ref)[2]
    best = None
    for src, pen in ((own, 0), (cult, 6)):
        for it in sorted(src):
            if M.type[I[it]] != typ or stats(it)[2] > rdiff + 2 or not extra(it):
                continue
            score = abs(val(it) - target) + pen
            if best is None or score < best[0]:
                best = (score, it)
    return best[1] if best else None


def tables(o):
    own, cult = pools(o)
    head = lambda it: stats(it)[0]  # noqa: E731
    body = lambda it: stats(it)[1]  # noqa: E731
    tab = {'HEAD': {}, 'BODY': {}}
    for shape in ('inf', 'cav', 'rng'):
        tab['HEAD'][shape] = ladder(P.HEAD[shape], own, cult, 12, head, shape)
        tab['BODY'][shape] = ladder(P.BODY[shape], own, cult, 13, body, shape)
    # 말: 불사조·성역 말(g2~5)만 바꾼다. g0·1 일반 말, g10 카발라 군마와 T7 왕실 명마는 그대로
    hz = dict(P.HORSE)
    lad = ladder({g: hz[g] for g in (2, 3, 4, 5)}, own, cult, 1, body, extra=((generic_horses() - own - cult, 10),))
    hz.update(lad)
    tab['HORSE'] = hz
    # 방패·기병창: 불사조·그리폰 이름이 든 무기만 그 기사단(문화권) 것으로
    swap = {}
    missing, fallback = [], []      # 후보를 못 찾은 방패, 기본 것으로 바꾼 기병창
    for it in ('itm_phoenix_heater_shield', 'itm_phoenix_battle_shield', 'itm_heater_shield_16'):
        rep = pick_like(it, own, cult, 7, body)
        if rep:
            swap[it] = rep
        else:
            missing.append(it)
    nohorse = lambda it: not (P.TA_DET(it) & P.NOHORSE)  # noqa: E731
    lance = pick_like('itm_long_phoenix_knight_lance', own, cult, 4, lambda it: stats(it)[3] / 100, lambda it: nohorse(it) and '기병창' in M.name(I[it]))
    if lance is None:
        fallback.append('itm_long_phoenix_knight_lance')
    swap['itm_long_phoenix_knight_lance'] = lance or 'itm_long_cavalry_lance'
    tab['WEAPONS'] = {role: {g: [swap.get(w, w) for w in ws] for g, ws in t.items()} for role, t in P.WEAPONS.items()}
    used = {w for t in tab['WEAPONS'].values() for ws in t.values() for w in ws}
    lost = [it for it in missing if it in used]
    if lost:                        # 그대로 두면 불사조 방패가 다른 기사단 명세에 남는다
        raise SystemExit(f"{o['slug']}: 방패 후보 없음 {lost}")
    tab['T7_WEAPONS'] = P.T7_WEAPONS
    tab['T7_HORSE'] = P.T7_HORSE
    armor = sorted({it for sh in tab['HEAD'].values() for it in sh.values()} | {it for sh in tab['BODY'].values() for it in sh.values()})
    return tab, own, cult, armor, swap, missing, fallback


def make(o):
    SHORT.clear()
    tab, own, cult, armor, swap, missing, fallback = tables(o)
    tnames, gnames = names_for(o)
    trees = P.build(tab=tab, names=tnames)
    gun = P.build_gunners(tab=tab, names=gnames[1], tree_name=gnames[0])
    seen = {nd['name'] for t in trees for nd in t['nodes']}
    for nd in gun['nodes']:
        assert nd['name'] not in seen, (o['slug'], nd['name'])
        seen.add(nd['name'])
    trees.append(gun)
    # 중하위 이상 머리·몸통은 기사단·문화권 사다리에서 고른 장비여야 한다(불사조 규칙 phoenix_armor 대신)
    own_cult = sorted(i for i in armor if i in own or i in cult)
    rules = {k: ({kk: vv for kk, vv in v.items() if kk != 'phoenix_armor'} | ({'order_armor': True} if v.get('phoenix_armor') else {}))
             for k, v in P.TIER_RULES.items()}
    spec = P.make_spec(trees, o['slot'], o['name'], rules,
                       about=f"{o['name']}(13트리 96병종). tools/pctf/trees/build_orders.py가 불사조 군단(build_phoenix12.py)을 틀로 생성한다(직접 고치지 말 것). 키 설명은 README.md")
    spec['order_armor_items'] = own_cult
    rep = {'own': sum(1 for i in armor if i in own), 'culture': sum(1 for i in armor if i in cult), 'swap': swap,
           'horses': {g: tab['HORSE'][g] for g in (2, 3, 4, 5)}, 'short': list(SHORT),
           'missing': missing, 'fallback': fallback}
    return spec, rep


def main():
    from pf_settings import font_ok
    os.makedirs(OUT, exist_ok=True)
    slots = [o['slot'] for o in ORDERS]
    assert len(set(slots)) == len(slots) and all(10 <= s <= 27 for s in slots)
    for o in ORDERS:
        spec, rep = make(o)
        bad = [nd['name'] for t in spec['trees'] for nd in t['nodes'] if not font_ok(nd['name'])] + \
              [t['name'] for t in spec['trees'] if not font_ok(t['name'])] + ([spec['file']['name']] if not font_ok(spec['file']['name']) else [])
        if bad:
            raise SystemExit(f"{o['slug']}: 글꼴에 없는 글자 {bad}")
        p = os.path.join(OUT, f"{o['slug']}.json")
        with open(p, 'w', encoding='utf-8') as fh:
            json.dump(spec, fh, ensure_ascii=False, indent=1)
            fh.write('\n')
        n = sum(len(t['nodes']) for t in spec['trees'])
        print(f"{o['slot']:>2} {o['name']}: 트리 {len(spec['trees'])} 병종 {n}, 머리·몸통 기사단 {rep['own']}·문화권 {rep['culture']}, 바꾼 무기 {len(rep['swap'])}"
              + (', 기본 기병창으로 바꿈' if rep['fallback'] else ''))
        kind = {1: '말', 12: '머리', 13: '몸통'}
        for typ, shape, g, it, v, target in rep['short']:
            print(f"     모자람: {kind[typ]} {shape or ''} g{g} {it} {v} (기준 {target})")


if __name__ == '__main__':
    main()
