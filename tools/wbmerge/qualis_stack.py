"""쿠알리스 보석 주머니 생성기(빌드 15단계, docs/qualis-stack-design.md). 14단계(latefix) 뒤 모듈의 txt에 보석 주머니를 붙인다.

15단계인 이유: 14단계 FIX-4가 변수 목록 끝에 표식 pf_var_layout_v2를 두고 그 번호로 기존 세이브의 변수 이전 여부를 가린다.
새 변수를 그보다 앞 단계에서 붙이면 표식 번호가 밀려 기존 세이브에서 이전이 다시 돈다.

사용: py -I -X utf8 qualis_stack.py <입력 모듈> <출력 폴더> [--layout <qualis_layout.json>] [--update-layout] [--log <로그 json>]

- 보석 개수는 전역 변수 qgp_pouch로 센다. 플레이어 인벤토리에는 '쿠알리스 보석 주머니'(itm_qualis_pouch, 값 0) 한 칸만 두고,
  정보창(game_get_item_extra_text)에 개수를 보인다. 원본 보석 아이템 itm_qualis는 바꾸지 않는다(낱개 1칸 1개).
- 낱개 보석(전리품·거래·UIS 구매 등)은 정리(qgp_sync) 때 주머니로 들어간다. '꺼내기'로 낱개로 만든 개수(qgp_kept)는 다시 넣지 않는다.
- 원본의 플레이어 대상 보석 연산을 개수 단위 스크립트로 바꾼다:
    [!][or:]player_has_item itm_qualis        → [!][or:]call_script cf_qgp_has 1
    troop_remove_item(s) trp_player itm_qualis → call_script qgp_take <n>
    troop_add_item(s) trp_player itm_qualis    → call_script qgp_give <n>
  대화(conversation.txt)의 변수 아이템 보유 확인·제거(player_has_item <변수>, troop_remove_item trp_player <변수>)는
  보석일 때만 주머니를 쓰는 스크립트로 감싼다(pandol 술집 영웅의 요구 아이템 등). 다른 아이템은 원래 연산과 같다.
  치환 뒤 남은 보석 연산이 허용 목록(플레이어가 아닌 대상·값 계산·변수 대입) 밖이면 멈춘다.
- 패배 손실(loot_player_items): 시작에서 주머니 보석을 1개마다 20%로 잃게 하고(원본 물품 확률과 같음) 이긴 부대의 최근 약탈 기록에
  남긴다. 주머니 아이템은 원본 반복이 건드리지 않게 미리 빼고, 끝에서 정리로 되살린다.
- 정리 호출: 매시간 단순 트리거 #2(Pendor Tweaks와 같은 트리거, 새 단순 트리거 없음) 맨 앞, 거래·전리품 화면을 여는 메뉴 머리 맨 앞,
  game_start·wse_savegame_loaded 끝(qgp_init), 보석을 쓰거나 받을 때.
- 꺼내기: 캠프 → 행동 맨 위와 도시 메뉴에 '쿠알리스 보석 꺼내기 (주머니 n개)' → 화면 prsnt_qgp_take_out(개수 상자, 꺼내기·취소).
- 새 스크립트는 레지스터를 바꾸지 않는다(원본 player_has_item 등은 레지스터를 건드리지 않으므로 대화 문구의 {reg}를 지킨다).
- 새 변수는 배치 고정 파일(qualis_layout.json)의 base 뒤에 둔다(앞 단계 변수가 늘어도 번호 불변, 세이브 호환).
- 게임 Modules 아래로는 출력하지 않는다. 이미 적용된 입력은 거부한다.
"""
import argparse
import json
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from wbfmt import read_lines, write_lines, load_names, parse_block, block_tokens  # noqa: E402
from port_items import split_tail, PortError, KINDS, OPC  # noqa: E402
from pf_settings import txt, font_ok  # noqa: E402
from pf_hooks import assemble  # noqa: E402
import oso_ui as OU  # noqa: E402      공통 틀(제목 아래 선, 하단 바, 제목 아이콘)만 불러 쓴다

GEM, POUCH = 'itm_qualis', 'itm_qualis_pouch'
PRSNT = 'prsnt_qgp_take_out'
DEF_LAYOUT = os.path.join(HERE, 'qualis_layout.json')
BASE_DEFAULT = 1900
VARS = ['qgp_version', 'qgp_pouch', 'qgp_kept', 'qgp_take_n', 'qgp_ov_box', 'qgp_ov_ok', 'qgp_ov_cancel']
LOSS_PCT = 20                     # loot_player_items의 물품(종류 11) 손실 확률과 같음
TICK_TRIGGER = 2                  # 매시간 단순 트리거(ptw_tweaks.TICK_TRIGGER와 같은 것)
CAMP_ACTION, TOWN = 'menu_camp_action', 'menu_town'
TOWN_ANCHOR = 'mno_town_leave'
# 거래·전리품·장비 화면을 여는 메뉴(2026-11-28 실측 56곳 중 메뉴). 화면을 닫으면 그 메뉴로 돌아와 머리가 다시 돈다
SYNC_MENUS = ['menu_town', 'menu_town_trade', 'menu_access_companions_inventory', 'menu_total_victory', 'menu_camp_action',
              'menu_manage_loot_pool', 'menu_village', 'menu_village_take_food', 'menu_village_loot_complete',
              'menu_village_infestation_removed', 'menu_train_peasants_against_bandits_success', 'menu_cattle_herd_kill',
              'menu_camp_autoloot', 'menu_bandit_lair', 'menu_noldor_castle_victory', 'menu_upgrade_screen', 'menu_camp',
              'menu_stronghold']      # 요새(최종 검수 QGP-C03): 요새 상인, 창고 화면에서 돌아오는 메뉴
LOOT_SCRIPT = 'loot_player_items'
ELSE = 'else_try_begin'
NEG, OR = 0x80000000, 0x40000000
TEXTS = [
    ('tip', '쿠알리스 보석 {reg1}개'),
    ('menu', '쿠알리스 보석 꺼내기 (주머니 {reg1}개)'),
    ('title', '쿠알리스 보석 꺼내기'),
    ('have', '주머니 {reg1}개, 소지품 빈칸 {reg2}칸'),
    ('label', '꺼낼 개수'),
    ('nospace', '소지품에 빈칸이 없습니다.'),
    ('ok', '꺼내기'),
    ('cancel', '취소'),
    ('done', '쿠알리스 보석 {reg1}개를 꺼냈습니다.'),
    ('absorb', '쿠알리스 보석 {reg1}개를 주머니에 넣었습니다.'),
    ('gain', '쿠알리스 보석 {reg1}개를 얻었습니다.'),
    ('lost', '패배로 쿠알리스 보석 {reg1}개를 잃었습니다.'),
]
POUCH_NAME = '쿠알리스 보석 주머니'
# 꺼내기 화면 배치(최종 검수 DSN-26, 공통 틀): 제목은 위쪽 가운데, 제목 아이콘은 틀의 자리(왼쪽 위), 꺼내기·취소는 맨 아래 줄에 x 500 기준 대칭
TITLE_POS, TITLE_ICON = (500, 690), 'storage'
OK_POS, CANCEL_POS = (420, 24), (580, 24)
NEW_SCRIPTS = ['qgp_count', 'cf_qgp_has', 'qgp_take', 'qgp_give', 'qgp_take_out', 'qgp_sync', 'qgp_init',
               'cf_qgp_has_item', 'qgp_remove_item', 'qgp_loot_pouch']


def s(*a):
    return ' '.join(str(x) for x in a)


def keep_reg(ops):
    """reg1·reg2를 지역 변수 :l20·:l21에 두었다가 되돌린다(새 스크립트가 레지스터를 바꾸지 않게)."""
    return ['assign :l20 reg1', 'assign :l21 reg2'] + ops + ['assign reg1 :l20', 'assign reg2 :l21']


def script_bodies():
    loose = f'store_item_kind_count :l1 {GEM} trp_player'
    count = [loose, 'store_add :l0 qgp_pouch :l1', 'assign reg0 :l0']          # 호출자가 reg0을 원할 때만 쓰는 조회
    has = ['store_script_param_1 :l0', loose, 'val_add :l1 qgp_pouch', 'ge :l1 :l0']
    # 빼기 전에 정리를 먼저 불러 아직 흡수되지 않은 낱개를 주머니로 모은다(수정 지시서 5 QGP-C02). 그러면 남은 낱개는 꺼내 둔 몫뿐이라
    # 주머니 -> 꺼내 둔 몫 순으로 줄어든다(전에는 흡수되지 않은 낱개를 빼면서 꺼내 둔 몫을 줄였다)
    take = ['store_script_param_1 :l0', 'call_script qgp_sync', loose, 'store_add :l2 qgp_pouch :l1',
            'try_begin', 'ge :l2 :l0',
            'store_sub :l3 :l0 qgp_pouch', 'val_max :l3 0',            # 주머니로 모자라는 만큼 낱개에서(A31: 주머니 먼저)
            'store_sub :l4 :l0 :l3', 'val_sub qgp_pouch :l4',
            'try_for_range :l5 0 :l3', f'troop_remove_item trp_player {GEM}', 'end_try',
            'val_sub qgp_kept :l3', 'val_max qgp_kept 0',
            'end_try', 'call_script qgp_sync']
    give = ['store_script_param_1 :l0', 'val_add qgp_pouch :l0',
            *keep_reg(['assign reg1 :l0', 'display_message qstr_qgp_gain 4474111']), 'call_script qgp_sync']
    take_out = ['store_script_param_1 :l0', 'val_min :l0 qgp_pouch', 'store_free_inventory_capacity :l1 trp_player',
                'val_min :l0 :l1', 'val_max :l0 0',
                'try_for_range :l2 0 :l0', f'troop_add_item trp_player {GEM} 0', 'end_try',
                'val_sub qgp_pouch :l0', 'val_add qgp_kept :l0',
                *keep_reg(['try_begin', 'gt :l0 0', 'assign reg1 :l0', 'display_message qstr_qgp_done 4474111', 'end_try']),
                'call_script qgp_sync']
    sync = [*keep_reg([
        loose.replace(':l1', ':l0'),
        'try_begin', 'gt :l0 qgp_kept', 'store_sub :l1 :l0 qgp_kept',
        'try_for_range :l2 0 :l1', f'troop_remove_item trp_player {GEM}', 'end_try',
        'val_add qgp_pouch :l1', 'assign reg1 :l1', 'display_message qstr_qgp_absorb 4474111',
        ELSE, '!ge :l0 qgp_kept', 'assign qgp_kept :l0', 'end_try',
        f'store_item_kind_count :l3 {POUCH} trp_player',
        'try_begin', 'gt qgp_pouch 0',
        'try_begin', 'eq :l3 0', f'troop_add_item trp_player {POUCH} 0',
        ELSE, 'gt :l3 1', 'store_sub :l4 :l3 1', 'try_for_range :l5 0 :l4', f'troop_remove_item trp_player {POUCH}', 'end_try',
        'end_try',
        ELSE, 'gt :l3 0', 'try_for_range :l5 0 :l3', f'troop_remove_item trp_player {POUCH}', 'end_try',
        'end_try'])]
    init = ['try_begin', '!ge qgp_version 1', 'assign qgp_pouch 0', 'assign qgp_kept 0', 'assign qgp_version 1', 'end_try',
            'call_script qgp_sync']
    has_item = ['store_script_param_1 :l0', 'assign :l2 0',
                'try_begin', f'eq :l0 {GEM}', loose, 'val_add :l1 qgp_pouch', 'ge :l1 1', 'assign :l2 1',
                ELSE, 'player_has_item :l0', 'assign :l2 1', 'end_try', 'eq :l2 1']
    remove_item = ['store_script_param_1 :l0',
                   'try_begin', f'eq :l0 {GEM}', 'call_script qgp_take 1', ELSE, 'troop_remove_item trp_player :l0', 'end_try']
    loot = ['store_script_param_1 :l0',
            f'store_item_kind_count :l1 {POUCH} trp_player', 'try_for_range :l2 0 :l1', f'troop_remove_item trp_player {POUCH}', 'end_try',
            'assign :l3 0',
            'try_for_range :l2 0 qgp_pouch', 'store_random_in_range :l4 0 100', f'!ge :l4 {LOSS_PCT}', 'val_add :l3 1',
            'try_begin', 'gt :l0 0',                     # 원본 loot_player_items와 같은 기록(파티 슬롯 109 = 다음 자리, 110+ 아이템, 115+ 접두사)
            'party_get_slot :l8 :l0 109', 'store_add :l5 :l8 110', f'party_set_slot :l0 :l5 {GEM}',
            'store_add :l5 :l8 115', 'party_set_slot :l0 :l5 0', 'val_add :l8 1', 'val_mod :l8 5', 'party_set_slot :l0 109 :l8',
            'end_try', 'end_try',
            'val_sub qgp_pouch :l3', 'val_max qgp_pouch 0',
            *keep_reg(['try_begin', 'gt :l3 0', 'assign reg1 :l3', 'display_message qstr_qgp_lost 16732240', 'end_try'])]
    return dict(qgp_count=count, cf_qgp_has=has, qgp_take=take, qgp_give=give, qgp_take_out=take_out, qgp_sync=sync,
                qgp_init=init, cf_qgp_has_item=has_item, qgp_remove_item=remove_item, qgp_loot_pouch=loot)


# ---------------------------------------------------------------- 원본 연산 치환
class Rewriter:
    def __init__(self, N, sid):
        self.gem = (4 << 56) | list(N['itm']).index(GEM)
        self.player = (5 << 56) | list(N['trp']).index('trp_player')
        self.sid = sid
        self.op = {n: OPC[n] for n in ('player_has_item', 'troop_remove_item', 'troop_remove_items', 'troop_add_item',
                                       'troop_add_items', 'call_script')}
        self.count = {}

    def _call(self, flags, name, *args):
        return [self.op['call_script'] | flags, [(13 << 56) | self.sid[name], *args]]

    def total(self):
        return sum(self.count.values())

    def ops(self, ops, wrap_vars):
        out = []
        for opc, args in ops:
            base, flags = opc & 0x3FFFFFFF, opc & (NEG | OR)
            new = None
            if base == self.op['player_has_item'] and len(args) == 1:
                if args[0] == self.gem:
                    new = self._call(flags, 'cf_qgp_has', 1)
                elif wrap_vars and (args[0] >> 56) in (1, 2, 17):
                    new = self._call(flags, 'cf_qgp_has_item', args[0])
            elif base == self.op['troop_remove_item'] and len(args) in (2, 3) and args[0] == self.player:
                if args[1] == self.gem:
                    new = self._call(flags, 'qgp_take', 1)
                elif wrap_vars and len(args) == 2 and (args[1] >> 56) in (1, 2, 17):
                    new = self._call(flags, 'qgp_remove_item', args[1])
            elif base == self.op['troop_remove_items'] and len(args) == 3 and args[0] == self.player and args[1] == self.gem:
                new = self._call(flags, 'qgp_take', args[2])
            elif base == self.op['troop_add_item'] and len(args) in (2, 3) and args[0] == self.player and args[1] == self.gem:
                new = self._call(flags, 'qgp_give', 1)
            elif base == self.op['troop_add_items'] and len(args) == 3 and args[0] == self.player and args[1] == self.gem:
                new = self._call(flags, 'qgp_give', args[2])
            if new is None:
                out.append([opc, args])
            else:
                key = (new[1][0] & 0xFFFFFF)
                self.count[key] = self.count.get(key, 0) + 1
                out.append(new)
        return out


def rewrite_files(out, rw):
    """scripts·menus·conversation·simple_triggers·triggers의 연산 블록을 치환한다(블록 구조대로 읽고 다시 쓴다)."""
    p = lambda f: os.path.join(out, f)  # noqa: E731
    blk = lambda ops: block_tokens(ops)  # noqa: E731
    # scripts: 이름 줄 + 연산 줄
    S = read_lines(p('scripts.txt'))
    for k in range(2, len(S) - 1):
        if S[k].strip() and not S[k].startswith(' ') and len(S[k].split()) == 2 and S[k + 1].startswith(' '):
            t = S[k + 1].split(); ops, end = parse_block(t, 0)
            if end != len(t):
                raise PortError(f'scripts {S[k].split()[0]}: 연산 줄 구조가 예상과 다르다')
            b = rw.total(); new = rw.ops(ops, False)
            if rw.total() != b:
                S[k + 1] = ' ' + ' '.join(blk(new)) + ' '
    write_lines(p('scripts.txt'), S)
    # conversation: id flags state <조건> text next <결과> 나머지
    C = read_lines(p('conversation.txt'))
    for k in range(2, len(C)):
        t = C[k].split()
        if len(t) < 4 or not t[0].startswith('dlga_'):
            continue
        cond, i = parse_block(t, 3); cons, j = parse_block(t, i + 2)
        b = rw.total(); c2 = rw.ops(cond, True); s2 = rw.ops(cons, True)
        if rw.total() == b:
            continue
        C[k] = ' '.join(t[:3] + blk(c2) + t[i:i + 2] + blk(s2) + t[j:]) + ' '
    write_lines(p('conversation.txt'), C)
    # menus: 메뉴 줄(머리 블록 + 옵션 수) + 옵션 줄
    M = read_lines(p('menus.txt'))
    for k, x in enumerate(M):
        if not x.startswith('menu_'):
            continue
        t = x.split(); head, j = parse_block(t, 4)
        b = rw.total(); h2 = rw.ops(head, False)
        if rw.total() != b:
            M[k] = ' '.join(t[:4] + blk(h2) + t[j:])
        ot = M[k + 1].split(); q = 0; outt = []; b = rw.total()
        for _ in range(int(t[j])):
            oid = ot[q]; c, q2 = parse_block(ot, q + 1); text = ot[q2]; cs, q3 = parse_block(ot, q2 + 1); door = ot[q3]
            outt += [oid] + blk(rw.ops(c, False)) + [text] + blk(rw.ops(cs, False)) + [door]
            q = q3 + 1
        if q != len(ot):
            raise PortError(f'{t[0]}: 옵션 줄 구조가 예상과 다르다')
        if rw.total() != b:
            M[k + 1] = ' ' + ' '.join(outt) + ' '
    write_lines(p('menus.txt'), M)
    # simple_triggers: 간격 1개 뒤의 블록. triggers.txt는 여러 줄 구조라 치환하지 않고(2026-11-28 보석 연산 0곳) 마지막 검사에서만 본다
    T = read_lines(p('simple_triggers.txt')); n = int(T[1].strip())
    for k in range(2, 2 + n):
        t = T[k].split(); q = 1; outt = t[:1]; b = rw.total()
        while q < len(t):
            ops, q = parse_block(t, q); outt += blk(rw.ops(ops, False))
        if rw.total() != b:
            T[k] = f'{outt[0]}  ' + ' '.join(outt[1:]) + ' '
    write_lines(p('simple_triggers.txt'), T)


# ---------------------------------------------------------------- 남은 보석 연산 검사
def remaining_gem_ops(out, N):
    """치환 뒤 보석을 직접 쓰는 연산 중 허용 목록 밖의 것을 돌려준다."""
    sys.path.insert(0, os.path.join(HERE, '..', 'pctf'))
    import phase0_audit as pa
    import pf_hooks as ph
    kinds = dict(KINDS); kinds[20] = 'mesh'
    gem = (4 << 56) | list(N['itm']).index(GEM)
    allowed = {('scripts', 'party_calculate_loot', 'troop_add_item'), ('scripts', 'get_item_value_with_imod', 'eq'),
               ('scripts', 'pf_tavern_hero_party_set_slot', 'troop_set_slot'),
               ('menus', 'menu_camp_noldor.mno_test_noldor_prize', 'assign'), ('menus', 'menu_town_tournament_won', 'assign')}
    bad, seen = [], {}
    for f, where, ops in pa.walk(out):
        if where in NEW_SCRIPTS:
            continue
        for opc, args in ops:
            if gem in args:
                name = ph.sym((opc, args), N, kinds).split()[0].lstrip('!').replace('or:', '')
                key = (f, where, name)
                seen[key] = seen.get(key, 0) + 1
                if key not in allowed:
                    bad.append(ph.sym((opc, args), N, kinds) + f'  @{f}:{where}')
    return bad, seen


def load_layout(path):
    if os.path.exists(path):
        with open(path, encoding='utf-8') as f:
            return json.load(f)
    return None


def build(src, out, layout=None):
    so, oo = os.path.normcase(os.path.abspath(src)), os.path.normcase(os.path.abspath(out))
    if oo == so or oo.startswith(so + os.sep) or os.sep + 'modules' + os.sep in oo:
        raise PortError(f'출력 폴더가 입력 안이거나 게임 Modules 아래다: {out}')
    os.makedirs(out, exist_ok=True)
    for f in os.listdir(src):
        if f.endswith('.txt'):
            shutil.copyfile(os.path.join(src, f), os.path.join(out, f))
    N = load_names(out)
    if POUCH in N['itm'] or 'qgp_sync' in N['script'] or any(v.startswith('qgp_') for v in N['var']):
        raise PortError('이미 보석 주머니가 적용된 입력이다')
    for kind, name in (('itm', GEM), ('trp', 'trp_player'), ('script', 'game_get_item_extra_text'), ('script', LOOT_SCRIPT),
                       ('script', 'game_start'), ('script', 'wse_savegame_loaded'), ('menu', CAMP_ACTION), ('menu', TOWN)):
        if name not in N[kind]:
            raise PortError(f'입력에 {name}이 없다')
    bad = [t for _, t in TEXTS if not font_ok(t)] + ([POUCH_NAME] if not font_ok(POUCH_NAME) else [])
    if bad:
        raise PortError(f'글꼴에 없는 문자: {bad}')
    missing_menus = [m for m in SYNC_MENUS if m not in N['menu']]
    if missing_menus:
        raise PortError(f'정리 호출 메뉴가 입력에 없다: {missing_menus}')

    # ---- 변수(배치 고정)
    n_in = len(N['var'])
    lay = layout or dict(base=BASE_DEFAULT, vars=[])
    if n_in > lay['base']:
        raise PortError(f'입력 변수 {n_in}개가 배치 base {lay["base"]}를 넘는다 — 앞 단계 변수가 늘었다. 배치를 새로 정하기 전 확인')
    if lay['vars'] != VARS[:len(lay['vars'])]:
        raise PortError('배치 파일의 변수 순서가 생성기와 다르다(세이브 호환)')
    order = list(lay['vars']) + [v for v in VARS if v not in lay['vars']]
    pads = [f'qgp_pad_{i}' for i in range(lay['base'] - n_in)]
    VL = read_lines(os.path.join(out, 'variables.txt')); vb, vt = split_tail(VL)
    write_lines(os.path.join(out, 'variables.txt'), vb + pads + order + [''] * max(vt, 1))

    # ---- 아이템(목록 끝): 보석 줄을 본떠 이름·값만 바꿈
    IL = read_lines(os.path.join(out, 'item_kinds1.txt')); ib, it = split_tail(IL)
    if int(ib[1].strip()) != len(N['itm']):
        raise PortError('item_kinds1.txt 개수가 이름표와 다르다')
    g = [i for i, x in enumerate(ib) if x.split()[:1] == [GEM]]
    if len(g) != 1 or ib[g[0] + 1].strip() != '0' or ib[g[0] + 2].strip() != '0':
        raise PortError(f'{GEM} 줄 구조가 예상과 다르다(세력·트리거 0개여야 함)')
    t = ib[g[0]].split()
    if t[8] != '30000':
        raise PortError(f'{GEM} 값 위치가 예상과 다르다: {t[:10]}')
    t[0] = POUCH; t[1] = t[2] = 'Qualis_Pouch'; t[8] = '0'
    ib[1] = ib[1].replace(ib[1].strip(), str(len(N['itm']) + 1))
    ib += ['', ' ' + ' '.join(t), ' 0', '0']
    write_lines(os.path.join(out, 'item_kinds1.txt'), ib + [''] * max(it, 1))

    # ---- 조립기
    amod = type('M', (), {})(); amod.kinds = dict(KINDS); amod.N = {k: list(v) for k, v in N.items()}
    amod.N['var'] = list(N['var']) + pads + order
    amod.N['itm'] = list(N['itm']) + [POUCH]
    amod.N['qstr'] = list(N['qstr']) + [f'qstr_qgp_{k}' for k, _ in TEXTS]
    amod.N['script'] = list(N['script']) + NEW_SCRIPTS
    amod.N['prsnt'] = list(N['prsnt']) + [PRSNT]
    asm = lambda lines, where: assemble(lines, amod, where)  # noqa: E731
    line = lambda lines, where: ' ' + ' '.join(block_tokens(asm(lines, where))) + ' '  # noqa: E731
    sid = {n: len(N['script']) + i for i, n in enumerate(NEW_SCRIPTS)}

    # ---- 빠른 문자열
    QL = read_lines(os.path.join(out, 'quick_strings.txt')); qb, qt = split_tail(QL)
    if int(qb[0].strip()) != len(N['qstr']):
        raise PortError('quick_strings.txt 개수가 이름표와 다르다')
    qb[0] = qb[0].replace(qb[0].strip(), str(len(N['qstr']) + len(TEXTS)))
    write_lines(os.path.join(out, 'quick_strings.txt'), qb + [f'qstr_qgp_{k} {txt(v)}' for k, v in TEXTS] + [''] * max(qt, 1))

    # ---- 원본 연산 치환(새 스크립트를 붙이기 전에: 새 스크립트 안의 보석 연산은 그대로 둔다)
    rw = Rewriter(N, sid)
    rewrite_files(out, rw)
    replaced = {NEW_SCRIPTS[k - len(N['script'])]: v for k, v in rw.count.items()}

    # ---- 스크립트: 새 스크립트, 정보창 분기, 패배 손실, game_start·wse_savegame_loaded 끝 qgp_init
    SL = read_lines(os.path.join(out, 'scripts.txt')); sb, st = split_tail(SL)
    if int(sb[1].strip()) != len(N['script']):
        raise PortError('scripts.txt 개수가 이름표와 다르다')

    def script_at(name):
        h = [i for i, x in enumerate(sb) if x.split()[:1] == [name] and len(x.split()) == 2]
        if len(h) != 1:
            raise PortError(f'스크립트 {name} 위치 {len(h)}개(1개여야 함)')
        tt = sb[h[0] + 1].split(); ops, end = parse_block(tt, 0)
        if end != len(tt):
            raise PortError(f'{name}: 연산 줄 구조가 예상과 다르다')
        return h[0] + 1, ops

    k, ops = script_at('game_get_item_extra_text')
    pre = asm(['store_script_param :l0 1', 'store_script_param :l1 2',
               'try_begin', f'eq :l0 {POUCH}', 'eq :l1 0', 'assign reg1 qgp_pouch', 'set_result_string qstr_qgp_tip',
               'set_trigger_result 4474111', 'end_try'], 'game_get_item_extra_text')
    sb[k] = ' ' + ' '.join(block_tokens(pre + ops)) + ' '
    k, ops = script_at(LOOT_SCRIPT)
    first = asm(['store_script_param :l0 1'], LOOT_SCRIPT)[0]
    if ops[0] != first:
        raise PortError(f'{LOOT_SCRIPT} 첫 연산이 예상(store_script_param :l0 1)과 다르다')
    sb[k] = ' ' + ' '.join(block_tokens(ops[:1] + asm(['call_script qgp_loot_pouch :l0'], LOOT_SCRIPT) + ops[1:]
                                         + asm(['call_script qgp_sync'], LOOT_SCRIPT))) + ' '
    for name in ('game_start', 'wse_savegame_loaded'):
        k, ops = script_at(name)
        sb[k] = ' ' + ' '.join(block_tokens(ops + asm(['call_script qgp_init'], name))) + ' '
    bodies = script_bodies()
    for n in NEW_SCRIPTS:
        sb += [f'{n} -1', line(bodies[n], n)]
    sb[1] = sb[1].replace(sb[1].strip(), str(len(N['script']) + len(NEW_SCRIPTS)))
    write_lines(os.path.join(out, 'scripts.txt'), sb + [''] * max(st, 1))

    # ---- 매시간 단순 트리거 맨 앞에 정리
    TL = read_lines(os.path.join(out, 'simple_triggers.txt')); tb, tt_ = split_tail(TL)
    k = 2 + TICK_TRIGGER; t = tb[k].split(); iv = t[0]; ops, end = parse_block(t, 1)
    if end != len(t) or float(iv) != 1.0:
        raise PortError(f'단순 트리거 #{TICK_TRIGGER} 구조·간격이 예상과 다르다({iv})')
    tb[k] = f'{iv}  ' + ' '.join(block_tokens(asm(['call_script qgp_sync'], 'tick') + ops)) + ' '
    write_lines(os.path.join(out, 'simple_triggers.txt'), tb + [''] * max(tt_, 1))

    # ---- 메뉴: 정리 호출(머리 맨 앞), 꺼내기 선택지(캠프 행동 맨 위, 도시 메뉴 떠나기 앞)
    ML = read_lines(os.path.join(out, 'menus.txt')); mb, mt = split_tail(ML)
    idx = {x.split()[0]: i for i, x in enumerate(mb) if x.startswith('menu_')}
    for m in SYNC_MENUS:
        i = idx[m]; t = mb[i].split(); head, j = parse_block(t, 4)
        mb[i] = ' '.join(t[:4] + block_tokens(asm(['call_script qgp_sync'], m) + head) + t[j:])
    cond = ' '.join(block_tokens(asm(['gt qgp_pouch 0', 'assign reg1 qgp_pouch'], 'take_out cond')))
    cons = ' '.join(block_tokens(asm([f'start_presentation {PRSNT}'], 'take_out cons')))
    opt = lambda oid: f'{oid} {cond} {txt(TEXTS[1][1])} {cons} . '  # noqa: E731
    for m, oid, anchor in ((CAMP_ACTION, 'mno_qgp_take_out', None), (TOWN, 'mno_qgp_take_out_town', TOWN_ANCHOR)):
        i = idx[m]; h = mb[i].split(); n_opt = int(h[-1])
        if f' {oid} ' in ' ' + mb[i + 1]:
            raise PortError(f'{m}에 {oid}가 이미 있다')
        mb[i] = mb[i][:mb[i].rfind(h[-1])] + str(n_opt + 1)
        if anchor is None:
            mb[i + 1] = ' ' + opt(oid) + mb[i + 1].lstrip()
        else:
            if f' {anchor} ' not in ' ' + mb[i + 1]:
                raise PortError(f'{m}에 {anchor}가 없다')
            pos = mb[i + 1].index(anchor)
            mb[i + 1] = mb[i + 1][:pos] + opt(oid) + mb[i + 1][pos:]
    write_lines(os.path.join(out, 'menus.txt'), mb + [''] * max(mt, 1))

    # ---- 꺼내기 화면
    mesh = {n: i for i, n in enumerate(x.split()[0] for x in read_lines(os.path.join(out, 'meshes.txt')) if x.startswith('mesh_'))}
    if 'mesh_load_window' not in mesh:
        raise PortError('입력에 mesh_load_window가 없다')
    place = lambda x, y: [f'position_set_x 1 {x}', f'position_set_y 1 {y}', 'overlay_set_position reg1 1']  # noqa: E731
    text = lambda q, x, y: [f'create_text_overlay reg1 qstr_qgp_{q} 16', *place(x, y)]  # noqa: E731
    place20 = lambda x, y: [f'position_set_x 1 {x}', f'position_set_y 1 {y}', 'overlay_set_position reg20 1']  # noqa: E731
    mesh_t = {n: (20 << 56) | i for n, i in mesh.items()}      # oso_ui 도구는 꼬리표가 붙은 메시 값을 그대로 쓴다. 아이콘 메시가 없는 입력에서는 아이콘만 빠진다
    # 화면 유지: 불러오기에서 지속 시간을 주지 않으면 열리자마자 닫힌다(2026-11-28 W5 게임 내 발견, UIS·Pendor Tweaks와 같은 방식)
    load = ['presentation_set_duration 999999', 'set_fixed_point_multiplier 1000', 'assign qgp_ov_box -1', 'assign qgp_ov_ok -1',
            *OU.frame(mesh_t, place20, TITLE_ICON), *text('title', *TITLE_POS),
            'store_free_inventory_capacity :l1 trp_player', 'assign reg1 qgp_pouch', 'assign reg2 :l1', *text('have', 500, 500),
            'store_add :l2 qgp_pouch 0', 'val_min :l2 :l1',
            'try_begin', 'gt :l2 0',
            *text('label', 420, 430), 'store_add :l3 :l2 1', 'create_number_box_overlay reg1 1 :l3', *place(560, 425),
            'assign qgp_ov_box reg1', 'val_clamp qgp_take_n 1 :l3', 'overlay_set_val reg1 qgp_take_n',
            'create_game_button_overlay reg1 qstr_qgp_ok', *place(*OK_POS), 'assign qgp_ov_ok reg1',
            ELSE, *text('nospace', 500, 430), 'end_try',
            'create_game_button_overlay reg1 qstr_qgp_cancel', *place(*CANCEL_POS), 'assign qgp_ov_cancel reg1']
    run = ['try_begin', 'key_clicked 1', 'presentation_set_duration 0', 'end_try']
    ev = ['store_trigger_param_1 :l0', 'store_trigger_param_2 :l1',
          'try_begin', 'eq :l0 qgp_ov_box', 'assign qgp_take_n :l1',
          ELSE, 'eq :l0 qgp_ov_ok', 'val_max qgp_take_n 1', 'call_script qgp_take_out qgp_take_n', 'presentation_set_duration 0',
          ELSE, 'eq :l0 qgp_ov_cancel', 'presentation_set_duration 0', 'end_try']
    PL = read_lines(os.path.join(out, 'presentations.txt')); pb, pt = split_tail(PL)
    if int(pb[1].strip()) != len(N['prsnt']):
        raise PortError('presentations.txt 개수가 이름표와 다르다')
    pb[1] = pb[1].replace(pb[1].strip(), str(len(N['prsnt']) + 1))
    trig = lambda iv, lines, w: f'{iv}  ' + ' '.join(block_tokens(asm(lines, w))) + ' '  # noqa: E731
    pb += ['', f'{PRSNT} 0 {mesh["mesh_load_window"]} 3', trig('-60.000000', load, 'load'),
           trig('-61.000000', run, 'run'), trig('-62.000000', ev, 'event')]
    write_lines(os.path.join(out, 'presentations.txt'), pb + [''] * max(pt, 1))

    # ---- 번역(아이템 이름): 입력 모듈 languages\<en·ko>\item_kinds.csv 끝에 추가(15단계는 13단계 en→ko 복사 뒤라 둘 다)
    langs = []
    for lang in ('en', 'ko'):
        csv_src = os.path.join(src, 'languages', lang, 'item_kinds.csv')
        if not os.path.exists(csv_src):
            continue
        with open(csv_src, 'rb') as f:
            raw = f.read()
        nl = '\r\n' if b'\r\n' in raw else '\n'
        rows = raw.decode('utf-8-sig').splitlines()
        if any(r.startswith(POUCH + '|') for r in rows):
            raise PortError(f'{lang} item_kinds.csv에 주머니 이름이 이미 있다')
        rows += [f'{POUCH}|{POUCH_NAME}', f'{POUCH}_pl|{POUCH_NAME}']
        os.makedirs(os.path.join(out, 'languages', lang), exist_ok=True)
        bom = '﻿' if raw.startswith(b'\xef\xbb\xbf') else ''
        with open(os.path.join(out, 'languages', lang, 'item_kinds.csv'), 'wb') as f:
            f.write((bom + nl.join(rows) + nl).encode('utf-8'))
        langs.append(lang)

    # ---- 검사: 허용 목록 밖의 보석 연산이 남았으면 멈춘다
    N2 = load_names(out)
    bad, seen = remaining_gem_ops(out, N2)
    if bad:
        raise PortError('치환되지 않은 보석 연산:\n  ' + '\n  '.join(bad))
    return dict(items=len(N['itm']) + 1, vars=dict(base=lay['base'], order=order, pads=len(pads)), scripts=NEW_SCRIPTS,
                replaced=replaced, remaining={f'{a}:{b}:{c}': v for (a, b, c), v in seen.items()},
                sync_menus=SYNC_MENUS, langs=langs, layout=dict(base=lay['base'], vars=order))


def main():
    a = argparse.ArgumentParser()
    a.add_argument('src'); a.add_argument('out')
    a.add_argument('--layout', default=DEF_LAYOUT); a.add_argument('--update-layout', action='store_true'); a.add_argument('--log')
    o = a.parse_args()
    lay = load_layout(o.layout)
    try:
        log = build(o.src, o.out, lay)
    except PortError as e:
        print('중단:', e); sys.exit(1)
    print(f'  보석 주머니: 아이템 {log["items"]}개, 변수 base {log["vars"]["base"]}(채움 {log["vars"]["pads"]}) + {len(log["vars"]["order"])}개, '
          f'스크립트 {len(log["scripts"])}개, 치환 {log["replaced"]}, 남은 보석 연산(허용) {sum(log["remaining"].values())}곳')
    if log['layout'] != lay:
        grown = lay is None or (log['layout']['base'] == lay['base'] and log['layout']['vars'][:len(lay['vars'])] == lay['vars'])
        if o.update_layout and grown:
            with open(o.layout, 'w', encoding='utf-8') as f:
                json.dump(log['layout'], f, ensure_ascii=False, indent=1); f.write('\n')
            print('  배치 고정 목록 갱신:', o.layout)
        else:
            # 저장하지 않은 채 성공으로 끝나면 새 변수의 순서가 고정 목록에 남지 않는다: 실패 종료(port_features의 PF-C08과 같은 규칙, 2차 BLD-C02)
            raise SystemExit(f'중단: 결과가 배치 고정 목록({o.layout})과 다름. 새 변수가 끝에 더해진 것이면 이 생성기를 --update-layout으로 한 번 돌려 저장하고 목록을 커밋할 것')
    if o.log:
        with open(o.log, 'w', encoding='utf-8') as f:
            json.dump(log, f, ensure_ascii=False, indent=1)


if __name__ == '__main__':
    main()
