"""Universal Item Shop 생성기(빌드 12단계, docs/uis-design.md). 11단계 출력 모듈의 txt에 전체 아이템 상점을 붙인다.

사용: py -I -X utf8 uis_patch.py <입력 모듈> <출력 폴더> [--log <로그 json>]

- 한 화면 상점(prsnt_uis_main): 위쪽 분류·범위·이름 검색, 왼쪽 아이템 칸 격자(7 x 5 = 35개, 칸 안에 아이콘 + 가격),
  칸에 마우스를 올리면 게임 기본 아이템 정보창(show_item_details, 능력치·가격), 칸을 누르면 오른쪽에 선택 아이템
  (큰 아이콘·이름·종류·강화(접두사)·개당 가격·수량·합계·구매 후 소지금·인벤토리 빈칸)과 '구매' 버튼, 아래 쪽 이동과 닫기.
- 강화(접두사): 선택 아이템이 허용하는 접두사(item_has_modifier)와 장비 유형의 강화 단계 전부(imods.STAGES)가 콤보에 나온다. 가격은 접두사 배율(imods.py, 엔진
  Data/item_modifiers.txt)을 곱하고, 큰 아이콘에 마우스를 올리면 show_item_details_with_modifier로 접두사 능력치를 보여 주며,
  구매는 troop_add_item(플레이어, 아이템, 접두사)를 수량만큼 반복한다.
  칸은 이미지 버튼(mesh_inv_slot) + 아이템 아이콘(create_mesh_overlay_with_item_id) + 칸 안 가격. 선택한 칸은 칸 색과 노란 가격.
  (mp_inventory_slot 메시는 싱글 게임에서 보이지 않았다, 2026-11-25 실측)
- 구매: 개당 가격 = 아이템 값 x game_get_item_buy_price_factor / 100(거래 화면과 같은 가격 규칙, 거래 스킬·Pendor Tweaks
  구매 배율 포함). 계산하는 동안만 $g_encountered_party를 p_temp_party로 바꿔 직전 마을의 무역품 시세가 섞이지 않게 한다.
  잔액(uis_balance)·인벤토리 빈칸을 검사한 뒤 uis_pay로 내고, 성공하면 troop_add_item(플레이어, 아이템, 접두사)를 수량만큼 반복한다.
- 진입: 야영 → 행동을 취하기 → 모드 기능을 연다. → '전체 아이템 상점'(여기서는 menu_camp_action의 'mno_action_retire' 앞에 옵션 하나를 넣고 21단계가 모드 기능 메뉴로 옮긴다). 닫으면 모드 기능 메뉴로.
  진입 인자(슬롯 lock·disc, 기본 0 = 위와 같음): 다른 생성기(OSO 마구간·보급창고)가 분류를 말·식량으로 고정하고 할인율을 준다.
  캠프 진입은 두 값을 0으로 되돌린다.
- 새 전역 변수·단순 트리거·메뉴는 만들지 않는다. 화면 상태는 trp_find_item_cheat의 슬롯 200~386에 둔다
  (204·205·335·339는 빈 칸, 끝은 SLOT_END. 전체 표는 docs/uis-design.md 10-5절. pandol 인벤토리 정렬이 슬롯 0~19를 씀, 2026-11-25 실측). 검색어는 문자열 레지스터 s70 + 슬롯 207(검색어 있음).
  이 병종은 번역 이름이 있어 런타임 이름 보관이 안 된다(2026-11-25 게임 내 실측). s70은 세이브에 남지 않는다.
- 새 레코드(목록 끝): 스크립트 8개(uis_init·uis_match·uis_count·uis_price·uis_buy·uis_totals·uis_balance·uis_pay), 화면 prsnt_uis_main, 빠른 문자열 qstr_uis_*.
- 게임 Modules 아래로는 출력하지 않는다.
"""
import argparse
import json
import re
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from wbfmt import read_lines, write_lines, load_names, block_tokens  # noqa: E402
from port_items import split_tail, PortError, KINDS  # noqa: E402
from pf_settings import txt, font_ok  # noqa: E402
from pf_hooks import assemble  # noqa: E402
import imods as IM  # noqa: E402

T = 'trp_find_item_cheat'
TEMP_PARTY = 'p_temp_party'
COLS, ROWS = 7, 5
PER = COLS * ROWS                          # 한 쪽 칸 수
SLOT = dict(cat=200, page=201, total=202, uniq=203, init=206, hasq=207, sel=208, qty=209,
            res=216, res_qty=217, res_total=218, cells=219, imod=228, res_imod=336, lock=229, disc=337)
# 진입 인자(2026-11-28, 기사단 요새 OSO P7 마구간·보급창고): lock 0 = 평소(분류 콤보), 1 = 말만, 2 = 식량만(무역품 중 음식 표식).
# disc = 구매가 할인율(%). 캠프 진입은 둘 다 0으로 되돌린다. 다른 생성기가 슬롯을 채우고 prsnt_uis_main을 연다
LOCK_HORSE, LOCK_FOOD, LOCK_ARMS = 1, 2, 3      # 3(P17 무기고) = 무기·방어구 전부, 분류 콤보는 그대로
ARMS_TYPES = (2, 3, 4, 5, 6, 7, 8, 9, 10, 12, 13, 14, 15, 16, 17, 18)
MUL_LIMIT = 2000000000                     # 합계(단가 x 수량)의 한계(32비트 정수 범위 안. 수정 지시서 5 UIS-C03)
ITP_FOOD = 0x80000
# 값 0이지만 파는 아이템과 그 고정 값(거래 계수 없이, 진입 할인만): 보급 마차 = 원본 작전실 관리인 가격(dlga_pop2_war_room_menu:steward_menu2, 500 디나르).
# 보급 마차는 음식 표식이 있어 보급창고(식량 고정)에도 나온다
SPECIAL_PRICE = {'itm_baggage_train': 500}
# 값 1이어도 파는 아이템: 돌은 원본의 투척 무기다. 나머지 값 1 아이템은 내부·퀘스트 아이템과 목록 끝 표식이라 뺀다(2026-12 2차 U19-다)
KEEP_VALUE1 = ('itm_stones',)
OV = dict(cat=210, uniq=211, box=212, find=213, clear=214, close=215, prev=220, next=221, buy=222, qtybox=223,
          sum=224, after=225, free=226, bigicon=227, imodbox=338)
OVC, MSH, ITM = 230, 230 + PER, 230 + 2 * PER     # 칸 버튼·아이콘 오버레이, 칸 아이템(각 PER개)
IMAP = 340                                 # 강화 콤보 순번 → 접두사 번호(최대 43개)
# P16(2026-11-29, OSO G6·G9): funds 1 = 기사단 자금으로도 낼 수 있음, pay 0 소지금·1 기사단 자금, cap = 말 값 상한(접두사 없는 값, 0 = 없음).
# 잔액 조회·지불은 uis_balance·uis_pay를 거친다. 여기서는 소지금만 다루고, OSO(16단계)가 두 스크립트를 기사단 자금까지 다루는 것으로 바꾼다
SLOT.update(funds=383, pay=384, cap=385)
OV['pay'] = 386
assert IMAP + IM.N_IMODS <= 383
SLOT_END = 387
QREG = 70                                  # 검색어 문자열 레지스터(기존 스크립트·화면이 쓰지 않는 번호, 시험에서 확인)
INIT_VERSION = 3
ITP_UNIQUE = 0x1000
QTY_MAX = 100
ELSE = 'else_try_begin'
# 칸 배치(고정 소수 1000 기준 화면 0~1000 x 0~750)
# 칸 치수는 2026-11-25 게임 화면 실측: mesh_inv_slot 크기 1.0 ≈ 95 x 90, 아이템 아이콘 크기 1.0 ≈ 폭 82, 아이콘은 가운데 기준 배치.
# 원본 거래 화면처럼 칸을 촘촘히 붙이고 아이콘·가격을 칸 안에 넣는다.
GRID_X, GRID_Y, DX, DY = 30, 510, 84, 80    # 왼쪽 위 칸의 왼쪽 아래 모서리, 칸 간격(칸 실측 84 x 82). 5행째 아래 끝 = 510 - 320 + 1 = 191: 왼쪽 아래 알림 구역(y 85~190) 위(최종 검수 DSN-24)
CELL_W, CELL_H, FRAME_T = 84, 75, 3          # 선택 테두리(흰 판 mesh_white_plane: 크기 1.0 = 20단위, 원본 통계 화면과 같은 사용법)
FRAME_COLOR, FILL_COLOR, FILL_ALPHA = 0xFFE0B040, 0xFFE0B040, 0x50
CELL_SIZE, ICON_SIZE, ICON_CX, ICON_CY = 850, 680, 40, 44
PRICE_SIZE, PRICE_DY = 600, 3
PRICE_COLOR, SEL_PRICE = 0xFFE8DCC0, 0xFFFFD040
SEL_COLOR, OK_COLOR, ERR_COLOR = 0xFFB01010, 0xFF187818, 0xFFB01010
PANEL_X = 820
# 머리 영역(DSN-24): 제목 y 705, 분류·범위 줄, 검색 줄(라벨 + 입력칸 + 이름 찾기 + 검색 지우기), 격자 위 끝 593
# 수정 지시서 7 DSN-58: 공통 틀(oso_ui.frame과 같은 값)의 제목 아래 선(y 678~680)과 하단 바 띠(y 14~74)를 깔고, 그 사이를 다시 나눈다.
#   분류·범위 줄 y 650 -> 635(콤보 위 끝 672, 선과 6. 아래 끝 638), 검색 줄 y 605 -> 598(버튼 598~634: 콤보와 4, 격자 위 끝 593과 5),
#   하단 버튼(이전·다음·닫기) y 42 -> 24, 쪽 표시 y 52 -> 34. 격자(7 x 5, 아래 끝 191)와 칸·아이콘 크기는 그대로다
RULE, FOOT = (50, 678, 900, 2, 0x5A4630, 0x90), (36, 14, 928, 60, 0x2C2418, 0x70)      # 제목 아래 선, 하단 바 띠: 왼쪽 아래 x·y, 너비, 높이, 색, 불투명도
HEAD_Y, FOOT_Y = 635, 24                                    # 분류·범위 콤보의 y(라벨은 + 5), 하단 버튼의 y(쪽 표시는 + 10)
SEARCH_Y, SEARCH_LABEL_X, SEARCH_BOX_X = 598, 40, 124
FIND_BTN, CLEAR_BTN = (398, 124, 36), (544, 144, 36)        # 버튼 가운데 x, 너비, 높이(PCTF 검색 줄과 같은 크기)
GOLD_Y, INFO_Y, PAY_BTN_Y = 614, 598, 557                   # 오른쪽 패널 맨 위: 소지금 줄, 할인·값 상한·지불 줄, 지불 바꾸기 버튼(DSN-58: 범위 콤보가 15 내려와 626·606·560에서 옮겼다. 사이 틈 6~7)
BIG_ICON_Y, BIG_ICON_SIZE, KIND_Y = 466, 1200, 388          # 큰 아이템 그림(가운데 기준, 크기 1000 = 약 82)과 '종류:' 줄: 그림 아래 끝 417, 글자 위 끝 405(DSN-17)
TITLE_ICON = (54, 682, 38)                                  # 제목 아이콘: 공통 틀의 자리(왼쪽 위, oso_ui.frame과 같다)
TITLE_ICONS = {0: 'finance', LOCK_HORSE: 'stable', LOCK_FOOD: 'supply', LOCK_ARMS: 'armory'}      # 잠금별 아이콘(OSO 시설 버튼과 같은 그림)
ICON_INK = 0x0A0502

CATS = [('전체', None), ('한손 무기', (2,)), ('양손 무기', (3,)), ('폴암', (4,)), ('방패', (7,)), ('활과 화살', (8, 5)),
        ('석궁과 볼트', (9, 6)), ('투척과 총기', (10, 16, 17, 18)), ('머리', (12,)), ('몸통', (13,)), ('손과 발', (15, 14)),
        ('말', (1,)), ('무역품', (11,)), ('책과 기타', 'other')]
LISTED = sorted({t for _, ts in CATS if isinstance(ts, tuple) for t in ts})
# 무기고(LOCK_ARMS)의 분류 콤보에 넣는 분류 번호들(수정 지시서 5 UIS-C02): 무기·방어구 유형이 하나도 없는 분류(말·무역품·책과 기타)는 뺀다.
# 콤보의 순번 k가 뜻하는 분류 번호가 ARMS_CATS[k]다. 슬롯 cat에는 언제나 분류 번호(CATS의 순번)를 적는다
assert set(ARMS_TYPES) <= set(LISTED)
ARMS_CATS = [j for j, (_, ts) in enumerate(CATS) if ts is None or (ts != 'other' and set(ts) & set(ARMS_TYPES))]
SCOPES = ['모든 아이템', '고유 장비만']
TYPE_NAMES = ['기타', '말', '한손 무기', '양손 무기', '폴암', '화살', '볼트', '방패', '활', '석궁', '투척 무기', '무역품',
              '머리 방어구', '몸통 방어구', '다리 방어구', '손 방어구', '권총', '머스킷', '탄환', '동물', '책']
NEW_SCRIPTS = ('uis_init', 'uis_match', 'uis_count', 'uis_price', 'uis_buy', 'uis_totals', 'uis_balance', 'uis_pay')
PRSNT, ENTRY, ANCHOR, CAMP_ACTION = 'prsnt_uis_main', 'mno_action_uis', 'mno_action_retire', 'menu_camp_action'
ENTRY_TEXT = '{!}전체 아이템 상점'
RES_OK, RES_GOLD, RES_SPACE = 1, 2, 3

TEXTS = [('title', '{!}전체 아이템 상점'),
         ('cat_label', '{!}분류'), ('scope_label', '{!}범위'),
         ('search_hint', '{!}이름 검색'),
         ('find', '{!}이름 찾기'), ('clear', '{!}검색 지우기'), ('close', '{!}닫기'),
         ('prev', '{!}이전'), ('next', '{!}다음'), ('buy', '{!}구매'),
         ('page', '{!}{reg4} / {reg5} 쪽, 결과 {reg3}개'),
         ('none', '{!}조건에 맞는 아이템이 없습니다'),
         ('num', '{!}{reg3}'), ('name', '{!}{s1}'),
         ('hint', '{!}아이템 칸을 누르면 여기에서 수량을 정해 살 수 있습니다.^칸에 마우스를 올리면 능력치가 나옵니다.'),
         ('kind', '{!}종류: {s2}'), ('unit', '{!}개당 {reg6} 디나르'), ('qty', '{!}수량'),
         ('sum', '{!}합계 {reg7} 디나르'),
         # after: reg12가 1이면 '구매 후 소지금 n 디나르'(합계 아래 줄), 0이면 '소지금 n 디나르'(패널 맨 위 줄). 새 문구 레코드 없이 한 레코드를 두 곳에 쓴다(DSN-24)
         ('after', '{!}{reg12?구매 후 :}소지금 {reg8} 디나르'), ('free', '{!}소지품 빈칸 {reg9}칸'),
         ('ok', '{!}샀습니다: {s3} {reg10}개, {reg11} 디나르'), ('no_gold', '{!}소지금이 부족합니다'),
         ('no_space', '{!}소지품 빈칸이 부족합니다'), ('prename', '{!}{s4} {s1}'),
         ('ench_hint', '{!}강화(접두사): 큰 아이콘에 마우스를 올리면^접두사 능력치가 나옵니다.'),
         ('lock1', '{!}분류: 말 (고정)'), ('lock2', '{!}분류: 식량 (고정)'),
         ('title1', '{!}말 상점'), ('title2', '{!}식량 상점'),
         ('disc', '{!}결제 {reg3}% 할인'), ('disc_unit', '{!}툴팁은 할인 전, 결제 단가 {reg6}'), ('lock1c', '{!}분류: 말 (고정, 값 {reg3} 이하)'),
         ('pay0', '{!}지불: 소지금'), ('pay1', '{!}지불: 기사단 자금 {reg3} 디나르'), ('paybtn', '{!}지불 바꾸기'),
         ('after1', '{!}구매 후 기사단 자금 {reg8} 디나르'), ('no_funds', '{!}기사단 자금이 부족합니다'),
         ('title3', '{!}무기고'), ('cap3', '{!}값 {reg3} 이하')]
TEXTS += [(f'im{i}', '{!}강화: ' + IM.label(i)) for i in range(IM.N_IMODS)]
TEXTS += [(f'pre{i}', '{!}' + IM.IMODS[i][1]) for i in range(1, IM.N_IMODS)]
TEXTS += [(f'cat{j}', '{!}' + c[0]) for j, c in enumerate(CATS)]
TEXTS += [(f'scope{j}', '{!}' + s) for j, s in enumerate(SCOPES)]
TEXTS += [(f'type{j}', '{!}' + s) for j, s in enumerate(TYPE_NAMES)]


def no_mesh_items(d):
    """첫 메시가 'null'인 아이템 번호(토너먼트 갑옷 등 모델 없는 내부 아이템, 2026-11-25 게임 화면에서 빈 칸으로 보임)."""
    out, i = set(), 0
    for ln in read_lines(os.path.join(d, 'item_kinds1.txt')):
        t = ln.split()
        if t and t[0].startswith('itm_'):
            if t[4] == 'null':
                out.add(i)
            i += 1
    return out


def zero_value_items(d):
    """값이 0인 아이템 번호. 보급 마차(itm_baggage_train)·성배·퀘스트 책·선술집 소품 등 특수 아이템이라 상점 목록에서 뺀다
    (2026-11-28, 가격 최소 1이라 1 디나르로 팔리던 문제)."""
    out, i = set(), 0
    for ln in read_lines(os.path.join(d, 'item_kinds1.txt')):
        t = ln.split()
        if t and t[0].startswith('itm_'):
            if int(t[6 + 2 * int(t[3])]) == 0:
                out.add(i)
            i += 1
    return out


def one_value_items(d):
    """값이 1인 아이템 번호. 내부·퀘스트 아이템과 목록 끝 표식이라 상점 목록에서 뺀다(돌 = KEEP_VALUE1만 남김)."""
    out, i = set(), 0
    for ln in read_lines(os.path.join(d, 'item_kinds1.txt')):
        t = ln.split()
        if t and t[0].startswith('itm_'):
            if int(t[6 + 2 * int(t[3])]) == 1:
                out.add(i)
            i += 1
    return out


def special_values(d, special):
    """고정 값 아이템(SPECIAL_PRICE, 원래 값 0)의 item_kinds1.txt 값을 고정 값으로 바꾼다. 줄의 다른 부분과 공백은 그대로 둔다."""
    p = os.path.join(d, 'item_kinds1.txt'); L = read_lines(p); i = 0; done = set()
    for n, ln in enumerate(L):
        t = ln.split()
        if t and t[0].startswith('itm_'):
            if i in special:
                parts = re.split(r'(\s+)', ln); w = [k for k, x in enumerate(parts) if x and not x.isspace()]
                k = w[6 + 2 * int(t[3])]
                if parts[k] != '0':
                    raise PortError(f'{t[0]} 값이 0이 아니다: {parts[k]}')
                parts[k] = str(special[i]); L[n] = ''.join(parts); done.add(i)
            i += 1
    if done != set(special):
        raise PortError(f'고정 값 아이템을 찾지 못함: {sorted(set(special) - done)}')
    write_lines(p, L)


def excluded_ranges(item_names, no_mesh=()):
    """목록에서 뺄 아이템 구간 [시작, 끝): 0번(itm_no_item), 튜토리얼·연습용(PCTF와 같은 기준), no_mesh로 받은 번호(모델 없는 아이템·값 0 아이템·값 1 아이템(돌 제외))."""
    out = []
    for i, name in enumerate(item_names):
        if i == 0 or 'tutorial' in name or 'practice' in name or i in no_mesh:
            if out and out[-1][1] == i:
                out[-1][1] = i + 1
            else:
                out.append([i, i + 1])
    return [tuple(x) for x in out]


def py_match(i, itype, name, unique, cat, uniq_only, query, excl):
    """uis_match와 같은 규칙(시험용). name은 화면 이름, query는 검색어(대소문자 무시 부분 일치)."""
    if any(a <= i < b for a, b in excl):
        return False
    ts = CATS[cat][1]
    if ts == 'other':
        if itype in LISTED:
            return False
    elif ts is not None and itype not in ts:
        return False
    if uniq_only and not unique:
        return False
    return not query or query.lower() in name.lower()


def s(*a):
    return ' '.join(str(x) for x in a)


def prefix(imod_local):
    """s1(아이템 이름) 앞에 imod 접두사를 붙인다(s4 사용). 기본(0)이면 그대로."""
    out = ['try_begin', f'gt {imod_local} 0']
    for i in range(1, IM.N_IMODS):
        out += ['try_begin', f'eq {imod_local} {i}', f'str_store_string 4 qstr_uis_pre{i}', 'end_try']
    return out + ['str_store_string 1 qstr_uis_prename', 'end_try']


def stage_ops(i, item, itype, tmp):
    """접두사 i를 강화 콤보에 넣을 조건(IM.shop_allows와 같은 규칙). 맞지 않으면 블록을 빠져나간다."""
    if i == 0:
        return []
    types = [t for t in sorted(IM.STAGES) if i in IM.STAGES[t]]
    if not types:
        return [f'item_has_modifier {item} {i}']
    return [f'assign {tmp} 0', 'try_begin', f'item_has_modifier {item} {i}', f'assign {tmp} 1', 'end_try',
            *[x for t in types for x in ('try_begin', f'eq {itype} {t}', f'assign {tmp} 1', 'end_try')], f'eq {tmp} 1']


def slot_get(dst, k):
    return s('troop_get_slot', dst, T, SLOT[k])


def slot_set(k, v):
    return s('troop_set_slot', T, SLOT[k], v)


def match_ops(excl):
    """uis_match(item, 검색 여부) → reg0 = 1/0. 검색어는 s9에 미리 둔다."""
    ops = ['store_script_param_1 :l0', 'store_script_param_2 :l5', 'assign reg0 0', 'try_begin']
    ops += [s('!is_between', ':l0', a, b) for a, b in excl]
    ops += [slot_get(':l1', 'cat'), 'item_get_type :l2 :l0', 'assign :l3 0', slot_get(':l4', 'lock'),
            'try_begin', f'eq :l4 {LOCK_HORSE}', 'eq :l2 1', 'assign :l3 1',
            'try_begin', slot_get(':l6', 'cap'), 'gt :l6 0', 'store_item_value :l7 :l0', 'gt :l7 :l6', 'assign :l3 0', 'end_try',
            # 식량: 무역품 중 음식 표식(값 0 아이템은 빌드 때 빠진다. 고정 값 아이템(보급 마차)은 남는다)
            ELSE, f'eq :l4 {LOCK_FOOD}', 'eq :l2 11', f'item_has_property :l0 {ITP_FOOD}', 'assign :l3 1',
            ELSE, f'!is_between :l4 1 {LOCK_ARMS}',
            'try_begin', 'eq :l1 0', 'assign :l3 1']
    for j, (_, ts) in enumerate(CATS):
        if ts is None:
            continue
        if ts == 'other':       # 일단 맞음으로 두고, 다른 분류에 있는 유형이면 되돌린다
            ops += [ELSE, f'eq :l1 {j}', 'assign :l3 1']
            for t in LISTED:
                ops += ['try_begin', f'eq :l2 {t}', 'assign :l3 0', 'end_try']
            continue
        for t in ts:
            ops += [ELSE, f'eq :l1 {j}', f'eq :l2 {t}', 'assign :l3 1']
    ops += ['end_try', 'end_try', 'eq :l3 1',
            'try_begin', f'eq :l4 {LOCK_ARMS}', 'assign :l8 0', *[x for t in ARMS_TYPES for x in ('try_begin', f'eq :l2 {t}', 'assign :l8 1', 'end_try')],
            slot_get(':l6', 'cap'), 'try_begin', 'gt :l6 0', 'store_item_value :l7 :l0', 'gt :l7 :l6', 'assign :l8 0', 'end_try',
            'eq :l8 0', 'assign :l3 0', 'end_try', 'eq :l3 1',
            'try_begin', s('troop_slot_eq', T, SLOT['uniq'], 1), s('!item_has_property', ':l0', ITP_UNIQUE), 'assign :l3 0', 'end_try',
            'eq :l3 1',
            'try_begin', 'eq :l5 1', 'str_store_item_name 8 :l0', '!str_contains 8 9 1', 'assign :l3 0', 'end_try',
            'eq :l3 1', 'assign reg0 1', 'end_try']
    return ops


def build(src, out):
    so, oo = os.path.normcase(os.path.abspath(src)), os.path.normcase(os.path.abspath(out))
    if oo == so or oo.startswith(so + os.sep) or os.sep + 'modules' + os.sep in oo:
        raise PortError(f'출력 폴더가 입력 안이거나 게임 Modules 아래다: {out}')
    os.makedirs(out, exist_ok=True)
    for f in os.listdir(src):
        if f.endswith('.txt'):
            shutil.copyfile(os.path.join(src, f), os.path.join(out, f))
    N = load_names(out)
    if PRSNT in N['prsnt'] or 'uis_match' in N['script'] or 'menu_uis_main' in N['menu']:
        raise PortError('이미 UIS가 적용된 입력이다')
    for kind, name in (('trp', T), ('p', TEMP_PARTY), ('menu', CAMP_ACTION), ('var', 'g_encountered_party'), ('trp', 'trp_player'),
                       ('script', 'game_get_item_buy_price_factor')):
        if name not in N[kind]:
            raise PortError(f'입력에 {name}이 없다')
    # 보급 마차는 값 0이어도 판다(2026-12-05 사용자 보고: 보급창고에서 사라짐. 11-28 값 0 제외의 회귀). 값은 원본 작전실 관리인 가격(SPECIAL_PRICE)
    miss = [k for k in SPECIAL_PRICE if k not in N['itm']]
    if miss:
        raise PortError(f'고정 값 아이템이 입력에 없다: {miss}')
    special = {N['itm'].index(k): v for k, v in SPECIAL_PRICE.items()}
    miss = [k for k in KEEP_VALUE1 if k not in N['itm']]
    if miss:
        raise PortError(f'값 1 예외 아이템이 입력에 없다: {miss}')
    keep = {N['itm'].index(k) for k in KEEP_VALUE1}
    n_items = len(N['itm']); excl = excluded_ranges(N['itm'], no_mesh_items(out) | (zero_value_items(out) - set(special)) | (one_value_items(out) - keep))
    # 게임 정보창(show_item_details)의 구매가는 엔진이 '아이템 값 x 계수'로 계산해 값 0이면 0으로 보인다(2026-12-05 게임 내 확인).
    # 고정 값 아이템은 item_kinds1.txt의 값을 그 값으로 쓰고 정보창 계수를 100으로 둔다. 상인 판매 표식이 없고 판매 계수는 100 미만이라 되팔기 이득은 없다
    special_values(out, special)
    bad = [t for _, t in TEXTS + [('', ENTRY_TEXT)] if not font_ok(t)]
    if bad:
        raise PortError(f'글꼴에 없는 문자: {bad}')
    mesh = {n: i for i, n in enumerate(x.split()[0] for x in read_lines(os.path.join(out, 'meshes.txt')) if x.startswith('mesh_'))}
    for m in ('mesh_inv_slot', 'mesh_load_window', 'mesh_white_plane'):
        if m not in mesh:
            raise PortError(f'입력에 {m}이 없다')
    MESH_TAG = 20 << 56

    Q = read_lines(os.path.join(out, 'quick_strings.txt')); qb, qt = split_tail(Q); qbase = int(qb[0].strip())
    if qbase != len(N['qstr']):
        raise PortError('quick_strings.txt 개수가 이름표와 다르다')
    amod = type('M', (), {})(); amod.kinds = dict(KINDS); amod.N = {k: list(v) for k, v in N.items()}
    amod.N['qstr'] += [f'qstr_uis_{k}' for k, _ in TEXTS]
    amod.N['script'] += list(NEW_SCRIPTS)
    amod.N['prsnt'] += [PRSNT]
    asm = lambda lines, where: assemble(lines, amod, where)

    # ---- 빠른 문자열
    qb[0] = qb[0].replace(qb[0].strip(), str(qbase + len(TEXTS)))
    write_lines(os.path.join(out, 'quick_strings.txt'), qb + [f'qstr_uis_{k} {txt(t)}' for k, t in TEXTS] + [''] * max(qt, 1))

    # ---- 스크립트
    load_query = ['assign :l9 0', 'try_begin', s('troop_slot_eq', T, SLOT['hasq'], 1), f'!str_is_empty {QREG}', f'str_store_string 9 {QREG}',
                  'assign :l9 1', 'end_try']
    init = ['try_begin', s('!troop_slot_eq', T, SLOT['init'], INIT_VERSION)]
    init += [slot_set(k, 0) for k in ('cat', 'page', 'uniq', 'hasq', 'sel', 'res', 'imod', 'res_imod')] + [slot_set('qty', 1)]
    init += [f'str_clear {QREG}', slot_set('init', INIT_VERSION), 'end_try']
    count = load_query + ['assign :l0 0', f'try_for_range :l2 1 {n_items}', 'call_script uis_match :l2 :l9',
                          'try_begin', 'eq reg0 1', 'val_add :l0 1', 'end_try', 'end_try',
                          slot_set('total', ':l0'),
                          # 쪽 범위를 결과에 맞춘다: 0 <= page <= (total-1)/PER
                          f'store_add :l1 :l0 {PER - 1}', f'val_div :l1 {PER}', 'val_sub :l1 1', 'val_max :l1 0',
                          slot_get(':l3', 'page'), 'val_min :l3 :l1', 'val_max :l3 0', slot_set('page', ':l3'), 'assign reg0 :l0']
    # uis_price(item, imod) → reg0 개당 가격 = 값 x 접두사 배율 x 가격 계수, reg1 가격 계수(%)
    price = ['store_script_param_1 :l0', 'store_script_param_2 :l5', 'assign :l4 100']
    for i, (_, _, pct, _) in enumerate(IM.IMODS):
        if pct != 100:
            price += ['try_begin', f'eq :l5 {i}', f'assign :l4 {pct}', 'end_try']
    price += ['assign :l1 g_encountered_party', s('assign', 'g_encountered_party', TEMP_PARTY),
              'call_script game_get_item_buy_price_factor :l0', 'assign :l2 reg0', 'assign g_encountered_party :l1',
              'store_item_value :l3 :l0', 'val_mul :l3 :l4', 'val_div :l3 100', 'val_mul :l3 :l2', 'val_div :l3 100',
              *[x for i, v in special.items() for x in ('try_begin', f'eq :l0 {i}', f'assign :l3 {v}', 'assign :l2 100', 'end_try')],     # 고정 값(거래 계수 없음, 정보창 계수 100)
              'val_max :l3 1', slot_get(':l6', 'disc'), 'try_begin', 'gt :l6 0', 'store_sub :l6 100 :l6', 'val_max :l6 0',
              'val_mul :l3 :l6', 'val_div :l3 100', 'val_max :l3 1', 'end_try', 'assign reg0 :l3', 'assign reg1 :l2']
    # 합계 = 단가 x 수량이 32비트를 넘지 않게, 곱하기 전에 단가가 MUL_LIMIT / 수량보다 크면 부족으로 끝낸다. 합계가 0 이하여도 부족(수정 지시서 5 UIS-C03).
    # 지불(uis_pay)이 실패하면(reg0 = 0) 맨 끝 가지에서 결과를 부족으로 적는다(UIS-C04)
    buy = [slot_get(':l0', 'sel'), 'try_begin', 'gt :l0 0', 'val_sub :l0 1',
           slot_get(':l1', 'qty'), 'val_max :l1 1', slot_get(':l5', 'imod'), 'call_script uis_price :l0 :l5', 'assign :l8 reg0',
           f'store_div :l9 {MUL_LIMIT} :l1', 'assign :l2 0', 'try_begin', '!gt :l8 :l9', 'store_mul :l2 :l8 :l1', 'end_try',
           slot_get(':l7', 'pay'), 'call_script uis_balance :l7', 'assign :l3 reg0', 'store_free_inventory_capacity :l4 trp_player',
           'try_begin', '!gt :l2 0', slot_set('res', RES_GOLD),
           ELSE, '!ge :l3 :l2', slot_set('res', RES_GOLD),
           ELSE, '!ge :l4 :l1', slot_set('res', RES_SPACE),
           ELSE, 'call_script uis_pay :l7 :l2', 'eq reg0 1', 'try_for_range :l6 0 :l1', 'troop_add_item trp_player :l0 :l5', 'end_try',
           slot_set('res', RES_OK), slot_set('res_qty', ':l1'), slot_set('res_total', ':l2'), slot_set('res_imod', ':l5'),
           ELSE, slot_set('res', RES_GOLD),
           'end_try', 'end_try']
    # uis_totals: 선택 아이템의 합계·구매 후 소지금·인벤토리 빈칸 글자를 수량에 맞춰 바꾼다(화면을 다시 그리지 않음)
    red = ERR_COLOR
    totals = [slot_get(':l0', 'sel'), 'try_begin', 'gt :l0 0', 'val_sub :l0 1', slot_get(':l1', 'qty'), 'val_max :l1 1',
              slot_get(':l7', 'imod'), 'call_script uis_price :l0 :l7', 'store_mul :l2 reg0 :l1',
              slot_get(':l8', 'pay'), 'call_script uis_balance :l8', 'assign :l3 reg0', 'store_sub :l4 :l3 :l2',
              'store_free_inventory_capacity :l5 trp_player',
              'assign reg7 :l2', 'str_store_string 1 qstr_uis_sum', s('troop_get_slot', ':l6', T, OV['sum']), 'overlay_set_text :l6 1',
              'assign reg8 :l4', 'assign reg12 1', 'str_store_string 1 qstr_uis_after', 'try_begin', 'eq :l8 1', 'str_store_string 1 qstr_uis_after1', 'end_try', s('troop_get_slot', ':l6', T, OV['after']), 'overlay_set_text :l6 1',
              'try_begin', 'ge :l4 0', 'overlay_set_color :l6 0', ELSE, f'overlay_set_color :l6 {red}', 'end_try',
              'assign reg9 :l5', 'str_store_string 1 qstr_uis_free', s('troop_get_slot', ':l6', T, OV['free']), 'overlay_set_text :l6 1',
              'try_begin', 'ge :l5 :l1', 'overlay_set_color :l6 0', ELSE, f'overlay_set_color :l6 {red}', 'end_try',
              'end_try']
    bodies = dict(uis_init=init, uis_match=match_ops(excl), uis_count=count, uis_price=price, uis_buy=buy, uis_totals=totals,
                  uis_balance=['store_script_param_1 :l0', 'store_troop_gold reg0 trp_player'],
                  uis_pay=['store_script_param_2 :l1', 'troop_remove_gold trp_player :l1', 'assign reg0 1'])
    SL = read_lines(os.path.join(out, 'scripts.txt')); sb, st = split_tail(SL)
    nsc = int(sb[1].strip())
    if nsc != len(N['script']):
        raise PortError('scripts.txt 개수가 이름표와 다르다')
    for n in NEW_SCRIPTS:
        sb += [f'{n} -1', ' ' + ' '.join(block_tokens(asm(bodies[n], n))) + ' ']
    sb[1] = sb[1].replace(sb[1].strip(), str(nsc + len(NEW_SCRIPTS)))
    write_lines(os.path.join(out, 'scripts.txt'), sb + [''] * max(st, 1))

    # ---- 캠프 행동 메뉴 진입(바로 화면)
    blk = lambda lines, w: ' '.join(block_tokens(asm(lines, w)))
    ML = read_lines(os.path.join(out, 'menus.txt')); mb, mt = split_tail(ML)
    ca = [i for i, x in enumerate(mb) if x.split()[:1] == [CAMP_ACTION]]
    if len(ca) != 1:
        raise PortError(f'{CAMP_ACTION} 위치 {len(ca)}개')
    ca = ca[0]; h = mb[ca].split(); n_opt = int(h[-1])
    if f' {ANCHOR} ' not in ' ' + mb[ca + 1] or f' {ENTRY} ' in ' ' + mb[ca + 1]:
        raise PortError(f'{CAMP_ACTION} 옵션 구조가 예상과 다르다({ANCHOR} 없음 또는 {ENTRY} 있음)')
    mb[ca] = mb[ca][:mb[ca].rfind(h[-1])] + str(n_opt + 1)
    # 결과 문구 슬롯은 잠금과 상관없이 지운다(최종 검수 UIS-C01): 평소 진입에서 지난 구매의 문구가 남지 않게
    camp_reset = ['try_begin', s('!troop_slot_eq', T, SLOT['lock'], 0), slot_set('page', 0), slot_set('sel', 0), 'end_try',
                  slot_set('res', 0), slot_set('lock', 0), slot_set('disc', 0), slot_set('funds', 0), slot_set('pay', 0), slot_set('cap', 0)]
    enter = f"{ENTRY} 0 {txt(ENTRY_TEXT)} {blk(camp_reset + [f'start_presentation {PRSNT}'], ENTRY)} . "
    pos = mb[ca + 1].index(ANCHOR)
    mb[ca + 1] = mb[ca + 1][:pos] + enter + ' ' + mb[ca + 1][pos:]
    write_lines(os.path.join(out, 'menus.txt'), mb + [''] * max(mt, 1))

    # ---- 화면
    place = lambda ov, x, y: [f'position_set_x 1 {x}', f'position_set_y 1 {y}', f'overlay_set_position {ov} 1']
    size = lambda ov, v: [f'position_set_x 2 {v}', f'position_set_y 2 {v}', f'overlay_set_size {ov} 2']
    keep = lambda k: s('troop_set_slot', T, OV[k], 'reg1')
    text = lambda q, x, y, flags=16, sz=None, color=None: (
        [f'create_text_overlay reg1 qstr_uis_{q} {flags}'] + (size('reg1', sz) if sz else []) + place('reg1', x, y)
        + ([f'overlay_set_color reg1 {color}'] if color is not None else []))
    button = lambda q, k, x, y: [f'create_game_button_overlay reg1 qstr_uis_{q}', keep(k), *place('reg1', x, y)]
    sbutton = lambda q, k, x, y, w, h: [f'create_game_button_overlay reg1 qstr_uis_{q}', keep(k), f'position_set_x 2 {w}', f'position_set_y 2 {h}', 'overlay_set_size reg1 2', *place('reg1', x, y)]      # 크기를 정한 버튼: [x - w/2, x + w/2] x [y, y + h]
    def icon(name, x, y, h):      # 화면 아이콘(ui_icons.py, 8단계가 넣은 mesh_ic_*). 없는 빌드에서는 그리지 않는다
        m = mesh.get(f'mesh_ic_{name}')
        return [] if m is None else [f'create_mesh_overlay reg1 {MESH_TAG | m}', f'overlay_set_color reg1 {ICON_INK}', *size('reg1', h * 10), *place('reg1', x, y)]
    cell_mesh, plane = MESH_TAG | mesh['mesh_inv_slot'], MESH_TAG | mesh['mesh_white_plane']
    def plate(x, y, w, h, color, alpha):      # 공통 틀의 판(흰 판: 크기 1.0 = 20단위). 글자·버튼보다 먼저 만든다(DSN-58)
        return [f'create_mesh_overlay reg1 {plane}', f'overlay_set_color reg1 {color}', f'overlay_set_alpha reg1 {alpha}',
                f'position_set_x 2 {w * 50}', f'position_set_y 2 {h * 50}', 'overlay_set_size reg1 2', *place('reg1', x, y)]
    # 선택 칸: 옅은 금색 바탕 + 금색 테두리 4줄(칸 왼쪽 아래 :l16, :l17 기준)
    def plane_at(dx, dy, w, h, color, alpha=None):
        return [f'create_mesh_overlay reg1 {plane}', f'overlay_set_color reg1 {color}'] + \
            ([f'overlay_set_alpha reg1 {alpha}'] if alpha is not None else []) + \
            [f'store_add :l23 :l16 {dx}', f'store_add :l24 :l17 {dy}', 'position_set_x 1 :l23', 'position_set_y 1 :l24',
             'overlay_set_position reg1 1', f'position_set_x 2 {w * 50}', f'position_set_y 2 {h * 50}', 'overlay_set_size reg1 2']
    highlight = (plane_at(0, 0, CELL_W, CELL_H, FILL_COLOR, FILL_ALPHA) +
                 plane_at(0, 0, CELL_W, FRAME_T, FRAME_COLOR) + plane_at(0, CELL_H - FRAME_T, CELL_W, FRAME_T, FRAME_COLOR) +
                 plane_at(0, 0, FRAME_T, CELL_H, FRAME_COLOR) + plane_at(CELL_W - FRAME_T, 0, FRAME_T, CELL_H, FRAME_COLOR))
    load = ['presentation_set_duration 999999', 'set_fixed_point_multiplier 1000', 'close_item_details',
            'call_script uis_init', 'call_script uis_count', 'assign :l40 reg0',
            slot_get(':l1', 'page'), 'store_add :l41 :l1 1', f'store_add :l42 :l40 {PER - 1}', f'val_div :l42 {PER}', 'val_max :l42 1',
            'store_troop_gold :l43 trp_player', slot_get(':l44', 'lock'),
            *plate(*RULE), *plate(*FOOT),      # 수정 지시서 7 DSN-58: 제목 아래 선, 하단 바 띠
            # 제목은 상점 이름만, 왼쪽 위에 아이콘. 소지금은 오른쪽 패널 맨 위 줄(DSN-24)
            'try_begin', f'eq :l44 {LOCK_HORSE}', *icon(TITLE_ICONS[LOCK_HORSE], *TITLE_ICON), *text('title1', 500, 705, sz=1100),
            ELSE, f'eq :l44 {LOCK_FOOD}', *icon(TITLE_ICONS[LOCK_FOOD], *TITLE_ICON), *text('title2', 500, 705, sz=1100),
            ELSE, f'eq :l44 {LOCK_ARMS}', *icon(TITLE_ICONS[LOCK_ARMS], *TITLE_ICON), *text('title3', 500, 705, sz=1100),
            slot_get(':l46', 'cap'), 'try_begin', 'gt :l46 0', 'assign reg3 :l46', *text('cap3', 650, INFO_Y, flags=0, sz=800), 'end_try',
            ELSE, *icon(TITLE_ICONS[0], *TITLE_ICON), *text('title', 500, 705, sz=1100), 'end_try',
            'assign reg8 :l43', 'assign reg12 0', *text('after', PANEL_X, GOLD_Y, sz=900),
            slot_get(':l45', 'disc'), 'try_begin', 'gt :l45 0', 'assign reg3 :l45', *text('disc', 650, INFO_Y, flags=0, sz=800, color=OK_COLOR), 'end_try',
            # 지불(진입 인자 funds = 1일 때만)
            s('troop_set_slot', T, OV['pay'], -1), slot_get(':l47', 'funds'),
            'try_begin', 'eq :l47 1', slot_get(':l48', 'pay'), 'call_script uis_balance :l48', 'assign reg3 reg0',
            'try_begin', 'eq :l48 1', *text('pay1', 770, INFO_Y, flags=0, sz=800), ELSE, *text('pay0', 770, INFO_Y, flags=0, sz=800), 'end_try',
            *button('paybtn', 'pay', PANEL_X, PAY_BTN_Y), 'end_try',
            # 분류(진입 인자로 고정이면 글자만)·범위
            'try_begin', f'eq :l44 {LOCK_HORSE}',
            slot_get(':l46', 'cap'), 'try_begin', 'gt :l46 0', 'assign reg3 :l46', *text('lock1c', 40, HEAD_Y + 5, flags=0), ELSE, *text('lock1', 40, HEAD_Y + 5, flags=0), 'end_try', s('troop_set_slot', T, OV['cat'], -1),
            ELSE, f'eq :l44 {LOCK_FOOD}', *text('lock2', 40, HEAD_Y + 5, flags=0), s('troop_set_slot', T, OV['cat'], -1),
            # 무기고: 무기·방어구가 있을 수 있는 분류만(ARMS_CATS). 슬롯의 분류 번호를 콤보 순번으로 바꿔 보여 준다(표에 없으면 0번 = 전체)
            ELSE, f'eq :l44 {LOCK_ARMS}',
            *text('cat_label', 40, HEAD_Y + 5, flags=0), 'create_combo_label_overlay reg1', keep('cat'), *place('reg1', 300, HEAD_Y),
            *[f'overlay_add_item reg1 qstr_uis_cat{j}' for j in ARMS_CATS],
            slot_get(':l2', 'cat'), 'assign :l50 0', *[x for k, j in enumerate(ARMS_CATS) for x in ('try_begin', f'eq :l2 {j}', f'assign :l50 {k}', 'end_try')],
            'overlay_set_val reg1 :l50',
            ELSE,
            *text('cat_label', 40, HEAD_Y + 5, flags=0), 'create_combo_label_overlay reg1', keep('cat'), *place('reg1', 300, HEAD_Y)]
    load += [f'overlay_add_item reg1 qstr_uis_cat{j}' for j in range(len(CATS))]
    load += [slot_get(':l2', 'cat'), 'overlay_set_val reg1 :l2', 'end_try',
             *text('scope_label', 560, HEAD_Y + 5, flags=0), 'create_combo_label_overlay reg1', keep('uniq'), *place('reg1', 800, HEAD_Y)]
    load += [f'overlay_add_item reg1 qstr_uis_scope{j}' for j in range(len(SCOPES))]
    load += [slot_get(':l2', 'uniq'), 'overlay_set_val reg1 :l2',
             # 검색
             # 검색 줄: 이름 검색 라벨 + 입력칸 + 이름 찾기 + 검색 지우기
             *text('search_hint', SEARCH_LABEL_X, SEARCH_Y + 9, flags=0, sz=900),
             'create_simple_text_box_overlay reg1', keep('box'), *place('reg1', SEARCH_BOX_X, SEARCH_Y + 4),
             'str_clear 9', *load_query, 'overlay_set_text reg1 9',
             *sbutton('find', 'find', FIND_BTN[0], SEARCH_Y, *FIND_BTN[1:]), *sbutton('clear', 'clear', CLEAR_BTN[0], SEARCH_Y, *CLEAR_BTN[1:])]
    # 아이템 칸 격자
    load += ['try_begin', 'eq :l40 0', *text('none', 330, 342),
             ELSE, *load_query,
             slot_get(':l5', 'page'), f'store_mul :l6 :l5 {PER}', f'store_add :l7 :l6 {PER}',
             slot_get(':l15', 'sel'),
             'assign :l0 0', 'assign :l12 0', f'try_for_range :l2 1 {n_items}', 'call_script uis_match :l2 :l9',
             'try_begin', 'eq reg0 1',
             'try_begin', 'ge :l0 :l6', '!ge :l0 :l7',
             f'store_div :l13 :l12 {COLS}', f'store_mod :l14 :l12 {COLS}',
             f'store_mul :l16 :l14 {DX}', f'val_add :l16 {GRID_X}', f'store_mul :l17 :l13 {DY}', f'store_sub :l17 {GRID_Y} :l17',
             'store_add :l18 :l2 1',
             f'create_image_button_overlay reg1 {cell_mesh} {cell_mesh}',
             *size('reg1', CELL_SIZE), 'position_set_x 1 :l16', 'position_set_y 1 :l17', 'overlay_set_position reg1 1',
             f'store_add :l19 :l12 {OVC}', s('troop_set_slot', T, ':l19', 'reg1'),
             'try_begin', 'eq :l18 :l15', *highlight, 'end_try',
             # 아이콘: 칸 안 가운데(가격 줄만큼 조금 위)
             'create_mesh_overlay_with_item_id reg1 :l2', *size('reg1', ICON_SIZE),
             f'store_add :l20 :l16 {ICON_CX}', f'store_add :l21 :l17 {ICON_CY}',
             'position_set_x 1 :l20', 'position_set_y 1 :l21', 'overlay_set_position reg1 1',
             f'store_add :l19 :l12 {MSH}', s('troop_set_slot', T, ':l19', 'reg1'),
             f'store_add :l19 :l12 {ITM}', s('troop_set_slot', T, ':l19', ':l2'),
             # 가격: 칸 안 아래쪽, 밝은 글씨(선택 칸은 노란색)
             'call_script uis_price :l2 0', 'assign reg3 reg0',
             'create_text_overlay reg1 qstr_uis_num 16', *size('reg1', PRICE_SIZE),
             'try_begin', 'eq :l18 :l15', f'overlay_set_color reg1 {SEL_PRICE}', ELSE, f'overlay_set_color reg1 {PRICE_COLOR}', 'end_try',
             f'store_add :l21 :l17 {PRICE_DY}', 'position_set_x 1 :l20', 'position_set_y 1 :l21', 'overlay_set_position reg1 1',
             'val_add :l12 1', 'end_try',
             'val_add :l0 1', 'end_try', 'end_try',
             'end_try', slot_set('cells', ':l12'),
             # 쪽 이동
             'try_begin', 'gt :l41 1', *button('prev', 'prev', 110, FOOT_Y), ELSE, s('troop_set_slot', T, OV['prev'], -1), 'end_try',
             'assign reg3 :l40', 'assign reg4 :l41', 'assign reg5 :l42', *text('page', 330, FOOT_Y + 10, sz=850),
             'try_begin', '!ge :l41 :l42', *button('next', 'next', 550, FOOT_Y), ELSE, s('troop_set_slot', T, OV['next'], -1), 'end_try']
    # 오른쪽: 선택 아이템
    load += [slot_get(':l30', 'sel'), *[s('troop_set_slot', T, OV[k], -1) for k in ('buy', 'qtybox', 'bigicon', 'imodbox')],
             'try_begin', 'gt :l30 0', 'val_sub :l30 1',
             slot_get(':l39', 'imod'), 'str_store_item_name 1 :l30', *prefix(':l39'),
             *text('name', PANEL_X, 530, sz=1000, color=SEL_COLOR),
             'create_mesh_overlay_with_item_id reg1 :l30', *size('reg1', BIG_ICON_SIZE), *place('reg1', PANEL_X, BIG_ICON_Y), keep('bigicon'),
             'call_script uis_price :l30 :l39', 'assign :l35 reg0', 'item_get_type :l31 :l30', 'str_store_string 2 qstr_uis_type0']
    for j in range(1, len(TYPE_NAMES)):
        load += ['try_begin', f'eq :l31 {j}', f'str_store_string 2 qstr_uis_type{j}', 'end_try']
    load += [slot_get(':l32', 'qty'), 'val_max :l32 1', 'assign reg6 :l35',
             *text('kind', PANEL_X, KIND_Y, sz=900),
             # 강화 콤보: 기본 + 이 아이템이 허용하는 접두사(item_has_modifier) + 장비 유형의 강화 단계 전부(IM.STAGES), 가격 배율 낮은 것부터
             'create_combo_label_overlay reg1', keep('imodbox'), *place('reg1', PANEL_X, 350), 'assign :l36 0', 'assign :l38 0',
             *[x for i in IM.SHOP_ORDER for x in (
                 ['try_begin'] + stage_ops(i, ':l30', ':l31', ':l49') +
                 [f'overlay_add_item reg1 qstr_uis_im{i}', f'store_add :l37 :l36 {IMAP}', s('troop_set_slot', T, ':l37', i),
                  'try_begin', f'eq :l39 {i}', 'assign :l38 :l36', 'end_try', 'val_add :l36 1', 'end_try'])],
             'overlay_set_val reg1 :l38', *text('ench_hint', PANEL_X, 318, sz=700),
             'try_begin', 'gt :l45 0', *text('disc_unit', PANEL_X, 296, sz=800),
             ELSE, *text('unit', PANEL_X, 296, sz=900), 'end_try',
             *text('qty', PANEL_X - 60, 264, sz=900), f'create_number_box_overlay reg1 1 {QTY_MAX + 1}', keep('qtybox'),
             *place('reg1', PANEL_X + 10, 259), 'overlay_set_val reg1 :l32',
             *text('num', PANEL_X, 230, sz=900), keep('sum'), *text('num', PANEL_X, 208, sz=900), keep('after'),
             *text('num', PANEL_X, 186, sz=900), keep('free'), 'call_script uis_totals',
             *button('buy', 'buy', PANEL_X, 140),
             ELSE, *text('hint', PANEL_X, 450, sz=850), 'end_try',
             # 최근 결과
             slot_get(':l33', 'res'),
             'try_begin', f'eq :l33 {RES_OK}', slot_get(':l34', 'sel'), 'val_sub :l34 1', 'str_store_item_name 1 :l34',
             slot_get(':l39', 'res_imod'), *prefix(':l39'), 'str_store_string 3 1',
             slot_get('reg10', 'res_qty'), slot_get('reg11', 'res_total'), *text('ok', PANEL_X, 100, sz=800, color=OK_COLOR),
             ELSE, f'eq :l33 {RES_GOLD}', s('troop_slot_eq', T, SLOT['pay'], 1), *text('no_funds', PANEL_X, 100, sz=850, color=ERR_COLOR),
             ELSE, f'eq :l33 {RES_GOLD}', *text('no_gold', PANEL_X, 100, sz=850, color=ERR_COLOR),
             ELSE, f'eq :l33 {RES_SPACE}', *text('no_space', PANEL_X, 100, sz=850, color=ERR_COLOR), 'end_try',
             *button('close', 'close', PANEL_X, FOOT_Y)]
    close = [slot_set('res', 0), 'close_item_details', 'presentation_set_duration 0']      # 닫을 때 결과 문구를 지운다(최종 검수 UIS-C01)
    reload_ = ['close_item_details', f'start_presentation {PRSNT}']
    run = ['try_begin', 'key_clicked 1'] + close + ['end_try']
    ov = lambda k: s('troop_get_slot', ':l2', T, OV[k])
    ev = ['store_trigger_param_1 :l0', 'store_trigger_param_2 :l1',
          # 분류 콤보: 무기고에서는 고른 순번을 표(ARMS_CATS)로 분류 번호로 바꾼다. 다른 상점은 순번 = 분류 번호
          'try_begin', ov('cat'), 'eq :l0 :l2', 'assign :l3 :l1',
          'try_begin', s('troop_slot_eq', T, SLOT['lock'], LOCK_ARMS),
          *[x for k, j in enumerate(ARMS_CATS) for x in ('try_begin', f'eq :l1 {k}', f'assign :l3 {j}', 'end_try')], 'end_try',
          # 분류·범위·검색을 바꾸면 고른 것(sel)도 비운다(2차 R2-WC18). 쪽 넘김은 그대로 둔다
          slot_set('cat', ':l3'), slot_set('page', 0), slot_set('sel', 0), slot_set('res', 0), *reload_,
          ELSE, ov('uniq'), 'eq :l0 :l2', slot_set('uniq', ':l1'), slot_set('page', 0), slot_set('sel', 0), slot_set('res', 0), *reload_,
          ELSE, ov('box'), 'eq :l0 :l2', f'str_store_string {QREG} 0', slot_set('hasq', 1),
          'try_begin', 'str_is_empty 0', slot_set('hasq', 0), 'end_try',
          ELSE, ov('find'), 'eq :l0 :l2', slot_set('page', 0), slot_set('sel', 0), slot_set('res', 0), *reload_,
          ELSE, ov('clear'), 'eq :l0 :l2', f'str_clear {QREG}', slot_set('hasq', 0), slot_set('page', 0), slot_set('sel', 0), slot_set('res', 0), *reload_,
          ELSE, ov('prev'), 'eq :l0 :l2', slot_get(':l3', 'page'), 'val_sub :l3 1', 'val_max :l3 0', slot_set('page', ':l3'), *reload_,
          ELSE, ov('next'), 'eq :l0 :l2', slot_get(':l3', 'page'), 'val_add :l3 1', slot_set('page', ':l3'), *reload_,
          ELSE, ov('qtybox'), 'eq :l0 :l2', 'assign :l3 :l1', 'val_max :l3 1', f'val_min :l3 {QTY_MAX}',
          slot_set('qty', ':l3'), 'call_script uis_totals',
          ELSE, ov('buy'), 'eq :l0 :l2', 'call_script uis_buy', *reload_,
          ELSE, ov('imodbox'), 'eq :l0 :l2', f'store_add :l3 :l1 {IMAP}', s('troop_get_slot', ':l3', T, ':l3'),
          slot_set('imod', ':l3'), slot_set('res', 0), *reload_,
          ELSE, ov('pay'), 'eq :l0 :l2', slot_get(':l3', 'pay'), 'store_sub :l3 1 :l3', slot_set('pay', ':l3'), slot_set('res', 0), *reload_,
          ELSE, ov('close'), 'eq :l0 :l2', *close,
          ELSE, slot_get(':l4', 'cells'), 'try_for_range :l5 0 :l4', f'store_add :l6 :l5 {OVC}', s('troop_slot_eq', T, ':l6', ':l0'),
          f'store_add :l6 :l5 {ITM}', s('troop_get_slot', ':l7', T, ':l6'), 'val_add :l7 1',
          slot_set('sel', ':l7'), slot_set('qty', 1), slot_set('imod', 0), slot_set('res', 0), *reload_, 'end_try',
          'end_try']
    # 마우스 올림: 게임 기본 아이템 정보창
    hover = ['store_trigger_param_1 :l0', 'store_trigger_param_2 :l1',
             'try_begin', s('troop_get_slot', ':l2', T, OV['bigicon']), 'eq :l0 :l2',
             'try_begin', 'eq :l1 0', slot_get(':l7', 'sel'), 'val_sub :l7 1', slot_get(':l3', 'imod'),
             'overlay_get_position 0 :l0', 'call_script uis_price :l7 :l3', 'show_item_details_with_modifier :l7 :l3 0 reg1',
             ELSE, 'close_item_details', 'end_try', 'end_try',
             slot_get(':l4', 'cells'),
             'try_for_range :l5 0 :l4', 'assign :l8 0',
             f'store_add :l6 :l5 {OVC}', 'try_begin', s('troop_slot_eq', T, ':l6', ':l0'), 'assign :l8 1', 'end_try',
             f'store_add :l6 :l5 {MSH}', 'try_begin', s('troop_slot_eq', T, ':l6', ':l0'), 'assign :l8 1', 'end_try',
             'eq :l8 1',
             'try_begin', 'eq :l1 0', f'store_add :l6 :l5 {ITM}', s('troop_get_slot', ':l7', T, ':l6'),
             f'store_add :l6 :l5 {MSH}', s('troop_get_slot', ':l9', T, ':l6'), 'overlay_get_position 0 :l9',
             'call_script uis_price :l7 0', 'show_item_details :l7 0 reg1',
             ELSE, 'close_item_details', 'end_try', 'end_try']
    Pl = read_lines(os.path.join(out, 'presentations.txt')); pb, pt = split_tail(Pl)
    pid = len(N['prsnt'])
    if int(pb[1].strip()) != pid:
        raise PortError('presentations.txt 개수가 이름표와 다르다')
    pb[1] = pb[1].replace(pb[1].strip(), str(pid + 1))
    line_of = lambda iv, lines, w: f'{iv}  ' + ' '.join(block_tokens(asm(lines, w))) + ' '
    pb += ['', f'{PRSNT} 0 {mesh["mesh_load_window"]} 4', line_of('-60.000000', load, 'load'),
           line_of('-61.000000', run, 'run'), line_of('-62.000000', ev, 'event'), line_of('-63.000000', hover, 'hover')]
    write_lines(os.path.join(out, 'presentations.txt'), pb + [''] * max(pt, 1))
    return dict(items=n_items, excluded=excl, scripts=list(NEW_SCRIPTS), prsnt=PRSNT, entry=f'{CAMP_ACTION}.{ENTRY}',
                camp_action_options=n_opt + 1, qstr=len(TEXTS), slots=dict(SLOT, ov=OV, cells=[OVC, SLOT_END]), per_page=PER)


def main():
    a = argparse.ArgumentParser()
    a.add_argument('src'); a.add_argument('out'); a.add_argument('--log')
    o = a.parse_args()
    try:
        log = build(o.src, o.out)
    except PortError as e:
        print('중단:', e); sys.exit(1)
    print(f'  UIS: 아이템 {log["items"]}개(제외 구간 {log["excluded"]}), 스크립트 {len(log["scripts"])}개, '
          f'화면 {log["prsnt"]}(한 쪽 {log["per_page"]}칸), 진입 {log["entry"]}(옵션 {log["camp_action_options"]}개), 빠른 문자열 {log["qstr"]}개')
    if o.log:
        with open(o.log, 'w', encoding='utf-8') as f:
            json.dump(log, f, ensure_ascii=False, indent=1)


if __name__ == '__main__':
    main()
