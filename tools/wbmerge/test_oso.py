"""OSO 생성기(oso_patch.py) 시험 — P1 기반(docs/oso/OSO_PLAN.md P1, OSO_13_IMPLEMENTATION_LOG.md).

실행: py -I -X utf8 tools/wbmerge/test_oso.py <15단계 출력(체인 출력의 base15)>

1. 항등: 바뀌는 txt(menus·presentations·quick_strings·scripts·troops·variables) 외에는 바이트 동일.
   원본의 모든 연산 블록이 출력에 그대로 있고, 달라진 블록은 정해진 훅(요새 메뉴 머리, game_start·wse_savegame_loaded 끝,
   모드 옵션 화면 불러오기·이벤트)뿐이며 그 훅도 원본 연산을 앞에 그대로 둔다. 요새 메뉴 기존 선택지 15개 불변,
   기존 병종 레코드·변수 번호 불변(FIX-4 표식·보석 주머니 변수 포함), 새 변수는 base 뒤.
2. validate.py 오류 0.
3. 생성된 연산을 작은 해석기로 실행:
   19개 기사단 x oso_validate(사용 가능, 기사·하사관·세력·변환 원본 병종이 원본 표와 같음 — 표는 시험에 따로 적음),
   실패 사유(꺼짐·기사단장 아님·CKO·소속 없음·소규모 기사단·세력 불일치·계급·재건 중), 모드 0은 reg4·reg5를 안 바꾸고
   모드 1은 reg21~23을 되돌림, 요새 메뉴 선택지 조건(본부·주둔군·끄기), 머리 재건 문구, oso_init(한 번만·oso_off 보존),
   병영 한도, 본부 화면(문구·버튼 11개·'준비 중'·뒤로), 설정 화면(체크박스·완료), 모드 옵션 버튼.
4. 이중 적용·Modules 출력·변수 base 초과·배치 순서 불일치·병영 한도 오류·요새 메뉴 선택지 수 변화면 중단.
"""
import copy
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, '..', 'pctf'))
import oso_patch as O  # noqa: E402
import oso_orders as OD  # noqa: E402
import phase0_audit as pa  # noqa: E402
from port_items import PortError, OPC  # noqa: E402
from wbfmt import read_lines, load_names, parse_block, TAG_SHIFT, IDX_MASK, _RESTORE  # noqa: E402

ARGS = [a for a in sys.argv[1:] if not a.startswith('--')]
SRC = ARGS[0] if ARGS else None   # P7부터: UIS 진입 인자가 든 1~15단계 출력(체인 출력의 base15)
CHANGED = {'menus.txt', 'presentations.txt', 'quick_strings.txt', 'scripts.txt', 'troops.txt', 'variables.txt', 'simple_triggers.txt', 'party_templates.txt', 'conversation.txt', 'meshes.txt',
           'factions.txt'}     # 개인 기사단 세력 이름(oso_orders.order_names, 2026-12-05)
REV = {v: k for k, v in OPC.items()}
# 원본 get_knighthood_order_info 표(2026-11-28 설치본 해석, OSO_00 3-3절). 생성기 출력과 따로 적어 두고 비교한다
ORDERS = [
    ('trp_dragon_knight', 'trp_dragon_drake', 'trp_rav_knight', 'trp_rav_kierguard'),
    ('trp_lion_knight', 'trp_lion_squire', 'trp_sarleon_knight', 'trp_sarleon_manatarms'),
    ('trp_empire_immortal', 'trp_empire_mortal', 'trp_empire_knight', 'trp_empire_legionnaire'),
    ('trp_dshar_windrider', 'trp_dshar_dustrider', 'trp_dshar_noble_cavalry', 'trp_dshar_dune_rider'),
    ('trp_lady_valkyrie', 'trp_lady_einherjar', 'trp_valkyrie', 'trp_fierd_hunter'),
    ('trp_griffon_knight', 'trp_griffon_retainer', 'trp_pendor_knight', 'trp_pendor_mtdmanatarms'),
    ('trp_falcon_knight', 'trp_falcon_talon', 'trp_maiden_adventurer', 'trp_maiden_adventurer'),
    ('trp_raven_spear_knight', 'trp_raven_spear_raven', 'trp_rav_knight', 'trp_mercenary_cavalry'),
    ('trp_radiant_cross_knight', 'trp_radiant_cross_attendant', 'trp_pendor_knight', 'trp_mercenary_sharp'),
    ('trp_clarion_ranger', 'trp_clarion_warden', 'trp_sarleon_knight', 'trp_sarleon_arm_longbowman'),
    ('trp_dawn_knight', 'trp_dawn_wyvern', 'trp_pendor_knight', 'trp_vanskerry_warrior'),
    ('trp_ebony_gauntlet', 'trp_ebony_hammer', 'trp_pendor_foot_knight', 'trp_pendor_manatarms'),
    ('trp_shadow_centurion', 'trp_shadow_marinus', 'trp_empire_knight', 'trp_empire_armored_pikeman'),
    ('trp_silvermist_ranger', 'trp_silvermist_halberdier', 'trp_pendor_gray_archer', 'trp_pendor_heavy_spearman'),
    ('trp_eventide_knight', 'trp_eventide_ghilman', 'trp_pendor_knight', 'trp_singalian_horseman'),
    ('trp_phoenix_knight', 'trp_phoenix_squire', 'trp_empire_knight', 'trp_empire_horseman'),
    ('trp_shadowwolves_knight', 'trp_wolf_squire', 'trp_empire_knight', 'trp_empire_arm_crossbowman'),
    ('trp_scorpion_assassin_knight', 'trp_scorpion_squire', 'trp_dshar_noble_cavalry', 'trp_dshar_ghazi_spearman'),
    ('trp_kraken_knight', 'trp_kraken_squire', 'trp_valkyrie', 'trp_fierd_warrior'),
]
fails = []


def check(ok, msg):
    if not ok:
        fails.append(msg); print('  실패:', msg)


class Fail(Exception):
    pass


ARITH = dict(add=lambda x, y: x + y, sub=lambda x, y: x - y, mul=lambda x, y: x * y, div=lambda x, y: int(x / y),
             mod=lambda x, y: x % y, min=min, max=max)


def hq_cat(vm, n):
    """본부에서 기능 n번이 든 대분류를 고른 상태로."""
    key = O.FEATURES[n][0]
    vm.tslots[(vm.trp[O.STORE], O.HQ_CAT_SLOT)] = next(c for c, (_, _, ks) in enumerate(O.CATS) if key in ks)


def tagged(kind, i):
    tags = {'trp': 5, 'fac': 6, 'qst': 7, 'pt': 8, 'p': 9, 'script': 13, 'prsnt': 21, 'qstr': 22}
    return (tags[kind] << TAG_SHIFT) | i


class VM:
    """생성된 txt의 연산을 실행한다(시험에 필요한 연산만). 세계 상태는 사전으로 둔다."""
    def __init__(self, d):
        self.N = load_names(d)
        L = read_lines(os.path.join(d, 'scripts.txt')); self.scripts = {}
        for k in range(2, len(L) - 1):
            t = L[k].split()
            if len(t) == 2 and t[1] == '-1':
                self.scripts[t[0]] = parse_block(L[k + 1].split(), 0)[0]
        self.var = {n: i for i, n in enumerate(self.N['var'])}
        self.trp = {n: i for i, n in enumerate(self.N['trp'])}
        self.fac_of, self.level, self.flags = {}, {}, {}
        T = read_lines(os.path.join(d, 'troops.txt'))
        for k, x in enumerate(T):
            t = x.split()
            if t[:1] and t[0].startswith('trp_') and t[0] in self.trp and len(t) >= 10:
                i = self.trp[t[0]]
                self.fac_of[i] = int(t[7]); self.flags[i] = int(t[4]); self.level[i] = int(T[k + 2].split()[-1])
        self.qtext = {}
        for ln in read_lines(os.path.join(d, 'quick_strings.txt'))[1:]:
            t = ln.split(' ', 1)
            if len(t) == 2:
                self.qtext[len(self.qtext)] = t[1].translate(_RESTORE).encode('latin-1').decode('utf-8').replace('_', ' ')
        self.files = {}; self.meshn = [x.split()[0][5:] for x in read_lines(os.path.join(d, 'meshes.txt')) if x.startswith('mesh_')]
        self.reset()

    def reset(self):
        self.vars, self.regs, self.strs = {}, {}, {}; self.fnames = {}
        self.tslots, self.fslots, self.qslots, self.party_fac, self.companions, self.templates = {}, {}, {}, {}, {}, {}
        self.day = 0; self.opened = []; self.closed = False; self.duration = None; self.screen = None; self.fpm = 1000
        self.next_ov = 0; self.overlays = {}; self.ovpos = {}; self.ovsize = {}; self.ovrow = {}; self.ovmesh = {}; self.ovflag = {}; self.ovcol = {}; self.ovalpha = {}; self.posreg = {}; self.trigger = (0, 0); self.calls = []; self.inv = {}; self.items = getattr(self, 'items', {})
        self.reuse = False; self.gold = 0; self.skill = {}; self.members = {}; self.free = {}; self.msgs = []; self.msgcol = []; self.result = None
        self.files = getattr(self, 'files', {}); self.dicts = {}; self.key = None; self.seq = []      # 누른 키, 알림과 화면을 연 차례(P19)
        self.mainp = 0; self.hours = 0; self.dist = []; self.xp = []; self.xp_members = []; self.cls = {}; self.inv_free = {}; self.parties = {}; self.removed = []; self.pos = {}; self.jumped = []; self.wounded = {}; self.gems = 0; self.relation = {}; self.wounded_first = True; self.stackxp = {}   # 엔진이 부상자부터 지운다고 보는 엄한 모형
        self.shslots = {}      # 세계(parties)에 넣지 않은 요새 파티의 슬롯(최종 검수 OSX-C12: 지부 공사에 쓴 보석 수)
        self.add_cap = {}      # 부대 → party_add_members가 한 번에 받는 최대 수(없으면 제한 없음. 병종 묶음이 찬 부대)
        self.defaults()

    def defaults(self):
        if 'oso_cfg_default' in getattr(self, 'scripts', {}):
            self.run('oso_cfg_default'); self.calls = []

    def g(self, name):
        return self.vars.get(self.var[name], 0)

    def s(self, name, v):
        self.vars[self.var[name]] = v

    def val(self, a, loc):
        tag = a >> TAG_SHIFT if a > 0 else 0; i = a & IDX_MASK if tag else a
        if tag == 17:
            return loc.get(i, 0)
        if tag == 1:
            return self.regs.get(i, 0)
        if tag == 2:
            return self.vars.get(i, 0)
        return i                  # 상수는 종류 표시를 뗀 번호(보석 주머니 시험 해석기와 같은 모형)

    def put(self, a, v, loc):
        tag = a >> TAG_SHIFT
        if tag == 17:
            loc[a & IDX_MASK] = v
        elif tag == 1:
            self.regs[a & IDX_MASK] = v
        elif tag == 2:
            self.vars[a & IDX_MASK] = v
        else:
            raise AssertionError(f'쓸 수 없는 대상 {a}')

    def extra(self, n, a, v, loc):        # 다른 시험(test_omcs_cmd)이 연산을 더하는 자리
        return False

    def extra_cond(self, n, a, v):
        return None

    def ix(self, x):
        return x & IDX_MASK if x > 0 and x >> TAG_SHIFT else x

    def run(self, name, *args):
        self.calls.append(name)
        self.block(self.scripts[name], 0, len(self.scripts[name]), {}, list(args))

    def ops(self, ops, p1=0, p2=0):
        if self.overlays.get(p1, [''])[0] == 'create_simple_text_box_overlay':      # 글자 상자 이벤트는 글자를 s0으로 준다(게임 내 실측)
            self.strs[0] = str(p2)
        self.trigger = (p1, p2); self.block(ops, 0, len(ops), {}, [])
        if len(ops) > 20 and REV.get(ops[0][0] & 0x3FFFFFFF) == 'presentation_set_duration':      # 화면 불러오기: 알림 구역 침범을 모아 둔다(zone_sweep)
            zone_note(self); danger_note(self)

    def cond(self, ops):
        try:
            self.ops(ops); return True
        except Fail:
            return False

    def match(self, ops, i):
        depth, elses = 0, []
        for k in range(i + 1, len(ops)):
            n = REV[ops[k][0] & 0x3FFFFFFF]
            if n.startswith('try_'):
                depth += 1
            elif n == 'else_try_begin' and depth == 0:
                elses.append(k)
            elif n == 'end_try':
                if depth == 0:
                    return elses, k
                depth -= 1
        raise AssertionError('end_try 없음')

    def qname(self, q):
        if q > 0 and (q >> TAG_SHIFT) == 0:        # 문자열 레지스터(실행 중 만든 키·파일 이름, OSO_18). 엔진은 번역 안 함 표시를 문자열에 넣지 않는다
            return self.strs.get(q, '').replace('{!}', '')
        assert (q >> TAG_SHIFT) == 22, '사전 키·파일 이름은 빠른 문자열이나 문자열 레지스터'
        return self.qtext[q & IDX_MASK].replace('{!}', '')

    def text(self, q):
        t = self.qtext[q & IDX_MASK] if (q >> TAG_SHIFT) == 22 else self.strs.get(q, '')
        t = re.sub(r'\{reg(\d+)\}', lambda m: str(self.regs.get(int(m.group(1)), 0)), t)
        return re.sub(r'\{s(\d+)\}', lambda m: self.strs.get(int(m.group(1)), ''), t)

    def block(self, ops, i, end, loc, args):
        pend = None                    # or: 사슬(마지막 조건만 or: 없음)
        while i < end:
            code, a = ops[i]
            neg = bool(code & 0x80000000); n = REV[code & 0x3FFFFFFF]
            v = lambda k: self.val(a[k], loc)  # noqa: E731
            if n == 'try_begin':
                elses, close = self.match(ops, i)
                b = [i] + elses + [close]
                for s, e in zip(b, b[1:]):
                    try:
                        self.block(ops, s + 1, e, loc, args); break
                    except Fail:
                        pass
                i = close + 1; continue
            if n == 'try_for_parties':
                _, close = self.match(ops, i)
                for x in sorted(self.parties):
                    self.put(a[0], x, loc)
                    try:
                        self.block(ops, i + 1, close, loc, args)
                    except Fail:
                        pass
                i = close + 1; continue
            if n == 'try_for_range':
                _, close = self.match(ops, i)
                for x in range(v(1), v(2)):
                    self.put(a[0], x, loc)
                    try:
                        self.block(ops, i + 1, close, loc, args)
                    except Fail:
                        pass
                i = close + 1; continue
            c = None
            if n in ('eq', 'ge', 'gt'):
                c = {'eq': v(0) == v(1), 'ge': v(0) >= v(1), 'gt': v(0) > v(1)}[n]
            elif n == 'str_is_integer':
                c = self.strs.get(v(0), '').lstrip('-').isdigit()
            elif n == 'is_between':
                c = v(1) <= v(0) < v(2)
            elif n == 'quest_slot_eq':
                c = self.qslots.get((self.ix(v(0)), v(1)), 0) == v(2)
            elif n == 'quest_slot_ge':
                c = self.qslots.get((self.ix(v(0)), v(1)), 0) >= v(2)
            elif n == 'troop_slot_eq':
                c = self.tslots.get((self.ix(v(0)), v(1)), 0) == v(2)
            elif n == 'faction_slot_eq':
                c = self.fslots.get((self.ix(v(0)), v(1)), 0) == v(2)
            elif n == 'party_slot_eq':
                c = self.parties.get(self.ix(v(0)), {}).get('slots', {}).get(v(1), 0) == v(2)
            elif n == 'party_is_in_any_town':
                c = bool(self.parties.get(self.ix(v(0)), {}).get('intown'))
            elif n == 'party_slot_ge':
                c = self.parties[self.ix(v(0))]['slots'].get(v(1), 0) >= v(2)
            elif n == 'key_clicked':
                c = v(0) == self.key
            elif n == 'troop_is_mounted':
                c = bool(self.flags.get(self.ix(v(0)), 0) & 0x400)
            elif n == 'item_has_property':
                c = bool(self.items[self.ix(v(0))][2] & v(1))
            elif n == 'troop_is_wounded':
                c = self.ix(v(0)) in getattr(self, 'hurt', ())
            elif n == 'troop_slot_ge':
                c = self.tslots.get((self.ix(v(0)), v(1)), 0) >= v(2)
            elif n == 'troop_is_hero':
                c = bool(self.flags.get(self.ix(v(0)), 0) & 16)
            elif n == 'dict_has_key':
                c = self.qname(a[1]) in self.dicts[v(0)]
            elif n == 'str_equals':
                c = self.strs.get(v(0), '') == self.strs.get(v(1), '')
            else:
                c = self.extra_cond(n, a, v)
            if c is not None:
                ok = c != neg
                if code & 0x40000000:
                    pend = bool(pend) or ok; i += 1; continue
                if pend is not None:
                    ok = ok or pend; pend = None
                if not ok:
                    raise Fail
                i += 1; continue
            assert not neg, n
            if n == 'store_script_param_1':
                self.put(a[0], args[0], loc)
            elif n == 'store_script_param':
                self.put(a[0], args[v(1) - 1], loc)
            elif n == 'assign':
                self.put(a[0], v(1), loc)
            elif n in ('val_add', 'val_sub', 'val_mul', 'val_div', 'val_min', 'val_max', 'val_mod'):
                self.put(a[0], ARITH[n[4:]](v(0), v(1)), loc)
            elif n == 'val_clamp':
                self.put(a[0], max(min(v(0), v(2) - 1), v(1)), loc)
            elif n in ('store_add', 'store_sub', 'store_mul', 'store_div', 'store_mod'):
                self.put(a[0], ARITH[n[6:]](v(1), v(2)), loc)
            elif n == 'troop_get_slot':
                self.put(a[0], self.tslots.get((self.ix(v(1)), v(2)), 0), loc)
            elif n == 'troop_set_slot':
                self.tslots[(self.ix(v(0)), v(1))] = v(2)
            elif n == 'faction_get_slot':
                self.put(a[0], self.fslots.get((self.ix(v(1)), v(2)), 0), loc)
            elif n == 'faction_set_slot':
                self.fslots[(self.ix(v(0)), v(1))] = v(2)
            elif n == 'store_faction_of_troop':
                self.put(a[0], self.fac_of.get(self.ix(v(1)), 0), loc)
            elif n == 'troop_set_faction':
                self.fac_of[self.ix(v(0))] = self.ix(v(1))
            elif n == 'party_get_battle_opponent':
                self.put(a[0], self.parties.get(self.ix(v(1)), {}).get('battle', -1), loc)
            elif n == 'store_faction_of_party':
                self.put(a[0], self.party_fac.get(self.ix(v(1)), 0), loc)
            elif n == 'party_get_num_companions':
                self.put(a[0], self.companions.get(self.ix(v(1)), 0), loc)
            elif n == 'store_num_parties_of_template':
                self.put(a[0], self.templates.get(self.ix(v(1)), 0), loc)
            elif n == 'store_current_day':
                self.put(a[0], self.day, loc)
            elif n == 'store_current_hours':
                self.put(a[0], self.hours, loc)
            elif n == 'party_upgrade_with_xp':
                self.xp.append((self.ix(v(0)), v(1), v(2))); self.xp_members.append(dict(self.members.get(self.ix(v(0)), {})))
            elif n == 'party_is_active':
                c = None
                ok = self.ix(v(0)) in self.parties and self.parties[self.ix(v(0))].get('active', True)
                if ok == neg:
                    raise Fail
                i += 1; continue
            elif n == 'party_get_template_id':
                self.put(a[0], self.parties[self.ix(v(1))]['pt'], loc)
            elif n == 'party_get_slot':
                p_ = self.ix(v(1))
                self.put(a[0], (self.shslots if p_ not in self.parties and p_ == self.N['p'].index(O.SH) else self.parties.get(p_, {}).get('slots', {})).get(v(2), 0), loc)
            elif n == 'party_set_slot':
                p_ = self.ix(v(0))
                if p_ not in self.parties and p_ == self.N['p'].index(O.SH):      # 요새는 지도에 늘 있는 파티다. 세계에 넣지 않은 시험에서도 슬롯을 쓴다
                    self.shslots[v(1)] = v(2)
                else:
                    self.parties[p_]['slots'][v(1)] = v(2)
            elif n == 'party_set_ai_initiative':
                self.parties[self.ix(v(0))]['ini'] = v(1)
            elif n == 'party_set_ai_behavior':
                self.parties[self.ix(v(0))]['beh'] = v(1)
            elif n == 'party_set_ai_object':
                self.parties[self.ix(v(0))]['obj'] = self.ix(v(1))
            elif n == 'get_party_ai_behavior':
                self.put(a[0], self.parties[self.ix(v(1))].get('beh', 0), loc)
            elif n == 'store_distance_to_party_from_party':
                x, y = self.ix(v(1)), self.ix(v(2)); self.dist.append((x, y))
                self.put(a[0], abs(self.pos[x] - self.pos[y]) if x in self.pos and y in self.pos else self.parties.get(x, {}).get('dist', 99), loc)
            elif n == 'spawn_around_party':
                old = [x for x in self.parties if x > 1000 and not self.parties[x].get('active', True)]      # 없어진 번호를 다시 쓰는 엔진 모형(reuse)
                pid = min(old) if self.reuse and old else max([*self.parties, 1000]) + 1
                self.parties[pid] = dict(pt=self.ix(v(1)), slots={}, pris={}); self.members[pid] = {}; self.companions[pid] = 0
                self.pos[pid] = self.pos.get(self.ix(v(0)), 0); self.regs[0] = pid
            elif n == 'party_set_faction':
                self.party_fac[self.ix(v(0))] = self.ix(v(1))
            elif n == 'party_set_name':
                self.parties.setdefault(self.ix(v(0)), dict(pt=-1, slots={}, pris={}))['name'] = self.strs.get(v(1), '')
            elif n == 'set_main_party':
                self.mainp = self.ix(v(0))
            elif n == 'party_set_ai_patrol_radius':
                self.parties[self.ix(v(0))]['rad'] = v(1)
            elif n == 'party_get_num_prisoner_stacks':
                self.put(a[0], len(self.parties.get(self.ix(v(1)), {}).get('pris', {})), loc)
            elif n == 'party_prisoner_stack_get_troop_id':
                self.put(a[0], list(self.parties[self.ix(v(1))]['pris'])[v(2)], loc)
            elif n == 'party_prisoner_stack_get_size':
                self.put(a[0], list(self.parties[self.ix(v(1))]['pris'].values())[v(2)], loc)
            elif n == 'party_get_num_prisoners':
                self.put(a[0], sum(self.parties[self.ix(v(1))]['pris'].values()), loc)
            elif n == 'party_remove_prisoners':
                pr = self.parties[self.ix(v(0))]['pris']; t = self.ix(v(1)); pr[t] -= v(2)
                if pr[t] <= 0:
                    del pr[t]
            elif n == 'party_add_prisoners':
                pr = self.parties.setdefault(self.ix(v(0)), dict(pt=-1, slots={}, pris={}))['pris']; t = self.ix(v(1)); pr[t] = pr.get(t, 0) + v(2)
            elif n == 'str_store_party_name':
                pid = self.ix(v(1)); self.strs[v(0)] = self.N['p'][pid] if pid < len(self.N['p']) else f'party{pid}'
            elif n == 'remove_party':
                self.parties[self.ix(v(0))]['active'] = False; self.removed.append(self.ix(v(0)))
            elif n == 'dict_create':
                h = len(self.dicts) + 1; self.dicts[h] = {}; self.put(a[0], h, loc)
            elif n == 'dict_load_file_json':
                self.dicts[v(0)] = dict(self.files.get(self.qname(a[1]), {}))
            elif n == 'dict_get_int':
                self.put(a[0], self.dicts[v(1)].get(self.qname(a[2]), v(3)), loc)
            elif n == 'dict_set_int':
                self.dicts[v(0)][self.qname(a[1])] = v(2)
            elif n == 'dict_save_json':
                self.files[self.qname(a[1])] = dict(self.dicts[v(0)]); self.saves = getattr(self, 'saves', 0) + 1
            elif n == 'dict_get_size':
                self.put(a[0], len(self.dicts[v(1)]), loc)
            elif n == 'dict_set_str':
                self.dicts[v(0)][self.qname(a[1])] = self.strs.get(v(2), '')
            elif n == 'dict_get_str':
                d_ = self.dicts[v(1)]; k_ = self.qname(a[2])
                if k_ in d_:
                    self.strs[v(0)] = str(d_[k_])
            elif n == 'party_stack_get_experience':
                pt = self.ix(v(1)); self.put(a[0], self.stackxp.get((pt, list(self.members.get(pt, {}))[v(2)]), 0), loc)
            elif n == 'party_add_xp_to_stack':
                pt = self.ix(v(0)); t_ = list(self.members.get(pt, {}))[v(1)]; self.stackxp[(pt, t_)] = self.stackxp.get((pt, t_), 0) + v(2)
            elif n == 'dict_free':
                del self.dicts[v(0)]
            elif n == 'party_clear':
                pt = self.ix(v(0)); self.members[pt] = {}; self.companions[pt] = 0
                for k in [k for k in self.wounded if k[0] == pt]:
                    del self.wounded[k]
            elif n == 'item_get_type':
                self.put(a[0], self.items[self.ix(v(1))][0], loc)
            elif n == 'store_item_value':
                self.put(a[0], self.items[self.ix(v(1))][1], loc)
            elif n in ('troop_get_inventory_slot', 'troop_get_inventory_slot_modifier', 'troop_inventory_slot_get_item_amount', 'troop_inventory_slot_get_item_max_amount'):
                it = self.inv.get((self.ix(v(1)), v(2))); k_ = {'slot': 0, 'modifier': 1, 'amount': 2}[n.split('_')[-1]]
                self.put(a[0], (-1 if k_ == 0 else 0) if it is None else self.items[it[0]][3] if 'max' in n else it[k_], loc)
            elif n == 'troop_set_inventory_slot':
                k_ = (self.ix(v(0)), v(1)); self.inv.pop(k_, None)
                if v(2) >= 0:
                    self.inv[k_] = [self.ix(v(2)), 0, self.items[self.ix(v(2))][3]]
            elif n == 'troop_set_inventory_slot_modifier':
                self.inv[(self.ix(v(0)), v(1))][1] = v(2)
            elif n == 'troop_inventory_slot_set_item_amount':
                self.inv[(self.ix(v(0)), v(1))][2] = v(2)
            elif n == 'troop_get_class':
                t = self.ix(v(1)); self.put(a[0], self.cls.get(t, 2 if self.flags.get(t, 0) & 0x400 else 0), loc)
            elif n == 'change_screen_loot':
                self.screen = ('loot', self.ix(v(0)))
            elif n == 'store_free_inventory_capacity':
                self.put(a[0], self.inv_free[self.ix(v(1))] if self.ix(v(1)) in self.inv_free else 96 - sum(k_[0] == self.ix(v(1)) and k_[1] >= 10 for k_ in self.inv) if self.inv else 0, loc)
            elif n == 'troop_get_inventory_capacity':
                self.put(a[0], 96 + O.EQUIP_SLOTS, loc)
            elif n == 'troop_add_item':
                t = self.ix(v(0)); k_ = next(j for j in range(O.EQUIP_SLOTS, O.EQUIP_SLOTS + 96) if (t, j) not in self.inv); self.inv[(t, k_)] = [self.ix(v(1)), v(2), self.items[self.ix(v(1))][3]]
            elif n == 'troop_clear_inventory':
                t = self.ix(v(0)); self.inv = {k_: x for k_, x in self.inv.items() if k_[0] != t or k_[1] < O.EQUIP_SLOTS}
            elif n == 'store_item_kind_count':
                self.put(a[0], sum(k_[0] == self.ix(v(2)) and x[0] == self.ix(v(1)) for k_, x in self.inv.items()), loc)
            elif n == 'party_relocate_near_party':
                self.pos[self.ix(v(0))] = self.pos[self.ix(v(1))] + v(2)
            elif n == 'get_party_ai_object':
                self.put(a[0], self.parties[self.ix(v(1))].get('obj', -1), loc)
            elif n == 'party_get_position':
                self.posreg[(v(0), 'p')] = self.pos[self.ix(v(1))]
            elif n == 'party_set_position':
                self.pos[self.ix(v(0))] = self.posreg[(v(1), 'p')]
            elif n == 'str_clear':
                self.strs[a[0]] = ''
            elif n == 'party_heal_members':
                k = (self.ix(v(0)), self.ix(v(1))); self.wounded[k] = max(0, self.wounded.get(k, 0) - v(2))
            elif n == 'store_script_param_2':
                self.put(a[0], args[1], loc)
            elif n == 'store_character_level':
                self.put(a[0], self.level.get(self.ix(v(1)), 0), loc)
            elif n == 'store_skill_level':
                self.put(a[0], getattr(self, "skill_of", {}).get((self.ix(v(2)), v(1)), self.skill.get(v(1), 0)), loc)
            elif n == 'store_troop_gold':      # 플레이어 말고 다른 병종(OSO_19 장비 화면의 trp_wardrobe)은 따로 센다
                self.put(a[0], self.gold if self.ix(v(1)) == self.trp['trp_player'] else getattr(self, 'tgold', {}).get(self.ix(v(1)), 0), loc)
            elif n == 'troop_remove_gold':
                assert self.ix(v(0)) == self.trp['trp_player'] and 0 < v(1) <= self.gold; self.gold -= v(1)
            elif n == 'troop_add_gold' and self.ix(v(0)) != self.trp['trp_player']:
                self.tgold = getattr(self, 'tgold', {}); self.tgold[self.ix(v(0))] = self.tgold.get(self.ix(v(0)), 0) + v(1)
            elif n == 'troop_add_gold':
                assert self.ix(v(0)) == self.trp['trp_player'] and v(1) > 0; self.gold += v(1)
            elif n == 'party_get_free_companions_capacity':
                self.put(a[0], self.free.get(self.ix(v(1)), 0), loc)
            elif n == 'party_add_members':
                pt = self.ix(v(0)); m = self.members.setdefault(pt, {}); k = min(v(2), self.add_cap.get(pt, v(2))); m[self.ix(v(1))] = m.get(self.ix(v(1)), 0) + k
                self.companions[pt] = self.companions.get(pt, 0) + k; self.free[pt] = self.free.get(pt, 0) - k; self.regs[0] = k      # 엔진처럼 실제로 더한 수
            elif n == 'party_remove_members':
                pt, tr = self.ix(v(0)), self.ix(v(1)); m = self.members.setdefault(pt, {}); k = min(v(2), m.get(tr, 0))
                w = self.wounded.get((pt, tr), 0); dw = min(w, k) if self.wounded_first else max(0, k - (m.get(tr, 0) - w))
                self.wounded[(pt, tr)] = w - dw; m[tr] = m.get(tr, 0) - k
                if m[tr] == 0:
                    del m[tr]
                self.companions[pt] = self.companions.get(pt, 0) - k; self.free[pt] = self.free.get(pt, 0) + k; self.regs[0] = k
            elif n == 'party_wound_members':
                pt, tr = self.ix(v(0)), self.ix(v(1)); w = self.wounded.get((pt, tr), 0)
                self.wounded[(pt, tr)] = min(self.members.get(pt, {}).get(tr, 0), w + v(2))
            elif n == 'party_get_num_companion_stacks':
                self.put(a[0], len(self.members.get(self.ix(v(1)), {})), loc)
            elif n == 'party_stack_get_troop_id':
                self.put(a[0], list(self.members.get(self.ix(v(1)), {}))[v(2) if len(a) > 2 else 0], loc)      # 원본 cf_reinforce_party는 묶음 번호를 생략(0)한다
            elif n == 'party_stack_get_size':
                self.put(a[0], list(self.members.get(self.ix(v(1)), {}).values())[v(2)], loc)
            elif n == 'party_stack_get_num_wounded':
                pt = self.ix(v(1)); self.put(a[0], self.wounded.get((pt, list(self.members.get(pt, {}))[v(2)]), 0), loc)
            elif n == 'party_count_members_of_type':
                self.put(a[0], self.members.get(self.ix(v(1)), {}).get(self.ix(v(2)), 0), loc)
            elif n == 'store_relation':
                self.put(a[0], self.relation.get((self.ix(v(1)), self.ix(v(2))), self.relation.get(self.ix(v(2)), 0)), loc)
            elif n == 'set_relation':      # 엔진처럼 양쪽 방향 모두
                x, y = self.ix(v(0)), self.ix(v(1)); self.relation[(x, y)] = v(2); self.relation[(y, x)] = v(2)
            elif n == 'display_message':
                self.msgcol[len(self.msgs):] = [a[1] if len(a) > 1 else None]; self.msgs.append(self.text(a[0])); self.seq.append(('msg', self.msgs[-1]))
            elif n == 'set_trigger_result':
                self.result = v(0)
            elif n == 'str_store_string':
                self.strs[v(0)] = self.text(a[1] if (a[1] >> TAG_SHIFT) == 22 else v(1))
            elif n == 'str_store_troop_name':
                self.strs[v(0)] = getattr(self, 'tnames', {}).get(self.ix(v(1)), self.N['trp'][self.ix(v(1))])
            elif n == 'str_store_faction_name':
                self.strs[v(0)] = self.N['fac'][self.ix(v(1))]
            elif n == 'call_script':
                nm = self.N['script'][self.ix(v(0))]
                if nm == 'qgp_count':                  # 보석 주머니(15단계)는 개수 모형으로
                    self.regs[0] = self.gems
                elif nm == 'qgp_take':
                    assert 0 < v(1) <= self.gems; self.gems -= v(1)
                elif nm == 'qgp_give':                 # 주머니에 바로 넣는다(인벤토리 빈칸과 무관)
                    assert v(1) > 0; self.gems += v(1)
                elif nm != 'initialize_exchange_screen_extensions':
                    self.run(nm, *[v(k) for k in range(1, len(a))])
            elif n == 'start_presentation':
                self.opened.append(self.N['prsnt'][self.ix(v(0))]); self.seq.append(('open', self.opened[-1]))
            elif n == 'presentation_set_duration':
                self.closed = v(0) == 0; self.duration = v(0)
            elif n == 'jump_to_menu':
                self.jumped.append(self.N['menu'][self.ix(v(0))])
            elif n == 'change_screen_exchange_members':
                self.screen = ('exchange', *[self.ix(v(x)) for x in range(len(a))])
            elif n.startswith('create_'):
                # 문구는 결과 레지스터에 번호를 넣은 '뒤' 만든다고 본다(더 엄한 쪽): 문구 레지스터와 결과 레지스터가 겹치면 시험이 잡는다
                ov = self.next_ov; self.next_ov += 1; self.put(a[0], ov, loc)
                self.ovpos.pop(ov, None); self.ovsize.pop(ov, None); self.ovcol.pop(ov, None); self.ovalpha.pop(ov, None); self.ovflag[ov] = v(2) if n == 'create_text_overlay' else 0
                self.ovmesh[ov] = self.meshn[v(1) & IDX_MASK] if n == 'create_mesh_overlay' else None      # 판·아이콘 메시 이름(알림 구역 검사)
                if n == 'create_image_button_overlay':
                    self.ovrow[ov] = {'oso_row_s': 's', 'oso_row_l': 'l', 'oso_row_c': 'c'}.get(self.meshn[v(1) & IDX_MASK].removesuffix('_down'))
                if n in ('create_text_overlay', 'create_game_button_overlay', 'create_button_overlay'):
                    self.overlays[ov] = [n, self.text(a[1]), None]
                else:
                    self.overlays[ov] = [n, None, None]
                    if n.endswith('_tableau_material'):
                        self.portrait = self.ix(v(3))
            elif n == 'str_to_num':
                self.put(a[0], int(self.strs.get(v(1), '')), loc)
            elif n == 'overlay_set_val':
                self.overlays[v(0)][2] = v(1)
            elif n == 'overlay_set_text':
                self.overlays[v(0)][1] = self.text(a[1]) if a[1] >> TAG_SHIFT == 22 else self.strs.get(v(1), '')
            elif n in ('store_trigger_param_1', 'store_trigger_param_2'):
                self.put(a[0], self.trigger[int(n[-1]) - 1], loc)
            elif n in ('position_set_x', 'position_set_y'):
                self.posreg[(v(0), n[-1])] = v(1)
            elif n == 'overlay_set_position':
                self.ovpos[v(0)] = (self.posreg[(v(1), 'x')] * 1000 // self.fpm, self.posreg[(v(1), 'y')] * 1000 // self.fpm)  # 고정 소수점 배율 반영
            elif n == 'overlay_set_color':
                self.ovcol[v(0)] = v(1)
            elif n == 'overlay_set_size':
                self.ovsize[v(0)] = (self.posreg[(v(1), 'x')] * 1000 // self.fpm, self.posreg[(v(1), 'y')] * 1000 // self.fpm)
            elif n == 'set_fixed_point_multiplier':
                self.fpm = v(0)
            elif n == 'faction_set_name':      # 개인 기사단 기본 이름(2026-12-05)
                self.fnames[self.ix(v(0))] = self.text(a[1]) if a[1] >> TAG_SHIFT == 22 else self.strs.get(v(1), '')
            elif n == 'overlay_set_alpha':      # 판의 불투명도(DSN-29: 확인 패널이 뜨면 하단 바 띠를 0으로 숨긴다)
                self.ovalpha[v(0)] = v(1)
            elif n in ('set_background_mesh', 'store_encountered_party', 'check_quest_active'):
                pass
            elif self.extra(n, a, v, loc):
                pass
            else:
                raise AssertionError(f'해석기에 없는 연산 {n}')
            i += 1


# ---------------------------------------------------------------- 1. 항등
def blocks(d):
    out, seen = {}, {}
    for f, where, ops in pa.walk(d):
        k = (f, where); seen[k] = seen.get(k, 0) + 1
        out[(f, where, seen[k])] = ops
    return out


HOOKS = {('scripts', 'uis_balance', 1), ('scripts', 'uis_pay', 1), ('menus', 'menu_stronghold', 1), ('scripts', 'game_start', 1), ('scripts', 'wse_savegame_loaded', 1),
         ('presentations', 'prsnt_mod_options', 1), ('presentations', 'prsnt_mod_options', 3), ('menus', 'menu_upgrade_screen', 1),      # OSO_19 장비 화면 복귀
         ('scripts', 'prepare_dummy_and_wardrobe_for_upgrade', 1),      # 장비 개선 상점의 사용 가능 판정 거르기 뺌(2026-12-05)
         ('menus', 'menu_camp', 1)}      # OSO_24 치트 장비 고르기를 요새 밖에서 닫으면 야영 메뉴가 화면을 다시 엶(2026-12-10)


def note_colors(d, pre):
    """생성 결과의 알림(display_message·display_log_message) 색: {스크립트·화면·메뉴 선택지 이름: [(문구, 색. 없으면 None)]}. pre(하나 또는 여럿)로 시작하는 모드의 것만."""
    N = load_names(d); out = {}; pre = (pre,) if isinstance(pre, str) else tuple(pre)
    for _, w, ops in pa.walk(d):
        for o_, a in ops:
            if not a or REV.get(o_ & 0x3FFFFFFF) not in ('display_message', 'display_log_message'):
                continue
            q = N['qstr'][a[0] & IDX_MASK] if a[0] >> TAG_SHIFT == 22 else str(a[0])
            if w.replace('prsnt_', '').replace('menu_', '').startswith(pre) or q.startswith(tuple('qstr_' + x for x in pre)):
                out.setdefault(w, []).append((q, a[1] if len(a) > 1 else None))
    return out


def note_check(check_, d, pre, dark, keep):
    """V035: 양피지 화면·메뉴 위 알림(dark의 이름)은 어두운 색만, 나머지(keep = {이름: 색들})는 예전 색 그대로. 어느 쪽에도 없는 자리는 실패(새 알림은 판정해서 더한다)."""
    C_ = note_colors(d, pre); dark = set(dark)
    check_(set(C_) == dark | set(keep) and not dark & set(keep), f'알림 색: 판정한 자리와 같음. 판정 없음 {sorted(set(C_) - dark - set(keep))}, 없는 이름 {sorted((dark | set(keep)) - set(C_))}')
    light = [(w, q, c) for w in sorted(dark) for q, c in C_.get(w, []) if c not in (O.NOTE_NEWS, O.NOTE_BAD, O.NOTE_ME)]
    check_(not light, f'알림 색: 어둡게 {light[:4]} 외 {max(0, len(light) - 4)}건')
    moved = [(w, sorted({str(c) for _, c in C_.get(w, [])})) for w, want in keep.items() if {c for _, c in C_.get(w, [])} != set(want)]
    check_(not moved, f'알림 색: 그대로 {moved[:4]}')


NB, NR = 4474111, 16732240      # 기사단 요새·군사 지휘의 밝은 파랑·빨강(지도·대화에서도 뜨는 알림)
NOTE_DARK = [*(f'prsnt_oso_{x}' for x in 'ckstat orderpatrol orders preset_edit presets sets'.split()),
             *(f'oso_{x}' for x in ('build_cancel build_start ch_gift ck_buy ck_remove cks_apply convert_do deposit dismiss fin_plan gq_join gq_leave gq_pts gq_rank gq_rebuild gq_rel gq_reset gq_step '
                                    'imp_do line_do op_xset patrol_return pm_plan ps_apply_op recruit_do sort_garrison squire_do stock_put stock_sell withdraw ck_open ck_back op_close enforce_limit').split())]
NOTE_KEEP = {'oso_cks_equip': [None],      # 어두운 원본 장비 창 위(R2-C09)
             'oso_build_check': [NB], 'oso_op_clear': [NB], 'oso_op_form': [NB, NR], 'oso_op_home': [NB, NR], 'oso_op_lose': [NR], 'oso_patrol_disband': [NB], 'oso_ps_opfill': [NB],      # 화면과 지도 둘 다
             'oso_auto_promote': [NB], 'oso_auto_recruit': [NB], 'oso_nb_week': [NB], 'oso_op_tick': [NB, NR], 'oso_settle': [NB, NR], 'oso_train': [NR]}      # 지도


def note_tests(out):
    print('[2-2] 알림 색(V035)')
    note_check(check, out, ('oso_', 'omcs_'), NOTE_DARK, NOTE_KEEP)
    C_ = note_colors(out, ('oso_', 'omcs_'))
    bad_ = [(w, q, c) for w in NOTE_DARK for q, c in C_.get(w, []) if (c == O.NOTE_BAD) != (q[5:] in NOTE_REFUSE)]
    check(not bad_, f'알림 색: 거절·모자람만 짙은 빨강 {bad_[:5]}')


# 예전에 빨강이던 문구(거절·모자람·경고)
NOTE_REFUSE = {f'oso_{x}' for x in ('rc_fail fn_cap fn_cf_zero pm_cf_zero gs_over stk_cap stk_full stk_none op_zero op_cut op_xnone od_imp_fail od_ck_fail od_ck_why_busy od_nm_bad ps_need_sel ps_full ps_unusable '
                                    'ps_e_rows ps_e_empty ps_e_over fs_none fs_bad fs_noname fs_full cks_sw_block').split()}


def n_simple(d):
    return int(read_lines(os.path.join(d, 'simple_triggers.txt'))[1].strip())


def identity_tests(src, out):
    print('[1] 항등')
    for f in sorted(os.listdir(src)):
        if f.endswith('.txt') and f not in CHANGED:
            with open(os.path.join(src, f), 'rb') as a, open(os.path.join(out, f), 'rb') as b:
                check(a.read() == b.read(), f'{f}가 바뀌었다')
    ma, mb = (read_lines(os.path.join(d, 'meshes.txt')) for d in (src, out))      # A121: 목록 끝에 3개만, 기존 번호 그대로
    na = int(ma[0]); check(int(mb[0]) == na + len(O.MESHES) and mb[1:na + 1] == ma[1:na + 1] and [x.split()[0] for x in mb[na + 1:na + 1 + len(O.MESHES)]] == [m for m, _ in O.MESHES], 'meshes.txt: 끝에 3개만')
    A, B = blocks(src), blocks(out)
    missing = [k for k in A if k not in B]
    check(not missing, f'출력에 없는 원본 블록 {missing[:3]}')
    changed = [k for k in A if k in B and A[k] != B[k]]
    check(set(changed) == HOOKS, f'바뀐 원본 블록이 훅과 다르다: {sorted(set(changed) ^ HOOKS)[:6]}')
    for k in changed:
        if k[1] in ('uis_balance', 'uis_pay'):      # P16: 통째로 바꿈
            continue
        if k == ('menus', 'menu_upgrade_screen', 1):         # OSO_19: 복귀 구간을 try(oso_ck_eq >= 1, OSO_24 치트 2 포함) 분기로 감쌈. 넣은 5개를 빼면 원본 그대로
            names = [REV[c & 0x3FFFFFFF] for c, _ in B[k]]
            p_ = next(j for j in range(len(B[k]) - 3) if names[j:j + 4] == ['try_begin', 'ge', 'call_script', 'else_try_begin'] and B[k][j + 1][1][0] >> TAG_SHIFT == 2 and B[k][j + 1][1][1] == 1)
            q_ = p_ + 4 + 4
            check(names[q_] == 'end_try' and B[k][:p_] + B[k][p_ + 4:q_] + B[k][q_ + 1:] == A[k], f'{k}: 원본 연산이 그대로 있지 않다')
        elif k == ('scripts', 'prepare_dummy_and_wardrobe_for_upgrade', 1):
            # 사용 가능 판정 2개(troop_can_use_item 호출, eq reg0 1)가 빠지고, 해금 표시(!item_slot_eq 65 0) 하나가 연습 아이템 구간 빼기(!is_between)들로,
            # 아이템 범위 끝이 전체 아이템 수로 바뀐 것 말고는 원본 그대로(2026-12-05)
            NS, NI = load_names(src)['script'], load_names(src)['itm']
            nm = lambda o: REV[o[0] & 0x3FFFFFFF]  # noqa: E731
            a2 = [o for j, o in enumerate(A[k]) if not (nm(o) == 'call_script' and NS[o[1][0] & 0xFFFFFFFF] == 'troop_can_use_item')
                  and not (j > 0 and nm(A[k][j - 1]) == 'call_script' and NS[A[k][j - 1][1][0] & 0xFFFFFFFF] == 'troop_can_use_item')]
            s65 = [j for j, o in enumerate(a2) if nm(o) == 'item_slot_eq' and o[0] & 0x80000000 and o[1][1:] == [65, 0]]
            ib = [j for j, o in enumerate(B[k]) if nm(o) == 'is_between' and o[0] & 0x80000000]
            ok = len(a2) == len(A[k]) - 2 and len(s65) == 1 and ib and ib == list(range(ib[0], ib[0] + len(ib))) and ib[0] == s65[0]
            if ok:
                b2 = B[k][:ib[0]] + [a2[s65[0]]] + B[k][ib[-1] + 1:]
                lp = [j for j, o in enumerate(a2) if nm(o) == 'try_for_range' and o[1][2] & 0xFFFFFFFFFFFFFF == NI.index('itm_strange_rune_dagger')]      # 아이템 상수는 종류 표시(4 << 56)가 붙는다
                ok = len(lp) == 1 and b2[lp[0]][1][2] == len(NI) and b2[:lp[0]] + b2[lp[0] + 1:] == a2[:lp[0]] + a2[lp[0] + 1:]
            check(ok, f'{k}: 사용 가능 판정·해금 표시·범위 끝만 바뀌어야 한다')
        elif k == ('presentations', 'prsnt_mod_options', 3):     # 이벤트: 매개변수 2개 뒤에 분기 5개(돌아갈 곳 표시 포함), 나머지는 원본 그대로
            check(B[k][:2] == A[k][:2] and B[k][7:] == A[k][2:] and len(B[k]) == len(A[k]) + 5, f'{k}: 원본 연산이 그대로 있지 않다')
        else:
            lead = 1 if k[1] == 'menu_stronghold' else 0          # 요새 메뉴 머리 맨 앞: oso_op_close(P12). 야영 메뉴는 끝에만 붙임
            check(B[k][lead:lead + len(A[k])] == A[k], f'{k}: 원본 연산이 앞에 그대로 있지 않다')
    new = sorted({(f, w) for f, w, _ in B if (f, w, 1) not in A})
    expect = {('scripts', n) for n in O.NEW_SCRIPTS} | {('presentations', p) for p in O.NEW_PRSNT} | \
             {('conversation', O.DLG_ID)} | {('menus', 'menu_stronghold.mno_oso_hq'), ('menus', 'menu_stronghold.mno_oso_garrison'), ('menus', 'menu_stronghold.mno_oso_settings')} | \
             {('simple_triggers', f'simple_triggers#{n_simple(src) + k}') for k in (0, 1)}
    check(set(new) == expect, f'새 블록이 예상과 다르다: {sorted(set(new) ^ expect)}')
    CA, CB = (read_lines(os.path.join(x, 'conversation.txt')) for x in (src, out)); CA = [x for x in CA if x.strip()]; CB = [x for x in CB if x.strip()]
    check(CB[2:len(CA)] == CA[2:] and len(CB) == len(CA) + 1 and CB[-1].split()[0] == O.DLG_ID and int(CB[1]) == len(CB) - 2, '대화 줄은 끝에 하나만')
    sib, new_ = next(x.split() for x in CA if x.split()[:1] == [O.DLG_FROM]), CB[-1].split()
    check(new_[1:3] == sib[1:3] == ['66731', '1840'] and new_[-1] == 'NO_VOICEOVER', f'대화 화자·상태 {new_[:3]}')
    NA, NB = load_names(src), load_names(out)
    check(NB['var'][:len(NA['var'])] == NA['var'], '기존 변수 번호가 바뀌었다')
    check('pf_var_layout_v2' in NA['var'] and NB['var'].index('pf_var_layout_v2') == NA['var'].index('pf_var_layout_v2'),
          'FIX-4 표식 번호가 바뀌었다')
    check(NB['var'].index('oso_version') == O.BASE_DEFAULT, f'oso_version 번호 {NB["var"].index("oso_version")} != base')
    check(NB['trp'][:len(NA['trp'])] == NA['trp'] and NB['trp'][len(NA['trp']):] == O.STORES, '병종 목록이 끝에만 보관 병종이 늘지 않았다')
    TA, TB = read_lines(os.path.join(src, 'troops.txt')), read_lines(os.path.join(out, 'troops.txt'))
    names_only = lambda L: [' '.join(x.split(' ')[:1] + x.split(' ')[3:]) if x.split(' ')[0] in OD.NAME_CSV['troops.csv'][0::2] else x for x in L]  # noqa: E731
    check(names_only(TB[2:len(TA) - 1]) == names_only(TA[2:len(TA) - 1]), '기존 병종 레코드가 바뀌었다(개인 기사단 이름 칸 밖)')
    FA, FB = (open(os.path.join(x, 'factions.txt'), 'rb').read().split() for x in (src, out))     # 바이트로(latin-1 글자 0xA0은 str.split의 공백)
    fk = FA.index(OD.ORDER_FAC.encode()) + 1
    check(len(FA) == len(FB) and [x for j, x in enumerate(FA) if j != fk] == [x for j, x in enumerate(FB) if j != fk], 'factions.txt: 개인 기사단 이름 밖이 바뀌었다')
    MA = read_lines(os.path.join(src, 'menus.txt')); MB = read_lines(os.path.join(out, 'menus.txt'))
    PA, PB = read_lines(os.path.join(src, 'party_templates.txt')), read_lines(os.path.join(out, 'party_templates.txt'))
    check(NB['pt'] == NA['pt'] + [O.OP_PT] and PB[2:2 + len(NA['pt'])] == PA[2:2 + len(NA['pt'])], '파티 틀이 끝에 하나만 늘지 않았다')
    i = next(k for k, x in enumerate(MA) if x.startswith('menu_stronghold ')); j = next(k for k, x in enumerate(MB) if x.startswith('menu_stronghold '))
    check(int(MB[j].split()[-1]) == int(MA[i].split()[-1]) + 3, '요새 메뉴 선택지 수가 3개 늘지 않았다')
    ids = lambda ln: [t for t in ln.split() if t.startswith('mno_')]  # noqa: E731
    a, b = ids(MA[i + 1]), ids(MB[j + 1])
    check([x for x in b if not x.startswith('mno_oso_')] == a, '기존 선택지 순서가 바뀌었다')
    check(b[b.index('mno_town_leave') - 3:b.index('mno_town_leave')] == ['mno_oso_hq', 'mno_oso_garrison', 'mno_oso_settings'], '새 선택지가 떠나기 바로 앞이 아니다')
    return NA, NB


# ---------------------------------------------------------------- 3. 해석기
def world(vm, knight, rank=7, slot11=6, days=0, off=0, fac=None):
    vm.reset()
    T = vm.trp
    vm.tslots[(T['trp_player'], O.SLOT_ORDER)] = knight
    kf = vm.fac_of.get(knight & IDX_MASK if knight else 0, 0)
    vm.party_fac[vm.N['p'].index(O.SH)] = kf if fac is None else fac
    vm.fslots[(kf, O.SLOT_RANK)] = rank
    vm.qslots[(vm.N['qst'].index(O.GM_QUEST), 11)] = slot11
    vm.s(O.REBUILD_VAR, days); vm.s('oso_off', off)
    return kf


def vm_tests(out):
    print('[3] 해석기')
    vm = VM(out); T = vm.trp; trp = lambda n: T[n]  # noqa: E731
    # 3-1. 19개 기사단
    for kn, sg, src_k, src_s in ORDERS:
        kf = world(vm, trp(kn))
        vm.regs.update({21: 111, 22: 222, 23: 333})
        vm.run('oso_validate', 1)
        r = vm.regs
        check(r[0] == 0, f'{kn}: 사유 {r[0]}')
        check((r[1], r[2], r[3]) == (trp(kn), trp(sg), kf), f'{kn}: 기사·하사관·세력 {r[1]},{r[2]},{r[3]}')
        nb_ = trp(O.OD.NOBLE_OF_ORDER[kn])     # A150: 변환 원본은 그 기사단의 귀족 한 종
        check((r[4], r[5]) == (nb_, nb_), f'{kn}: 변환 원본 {vm.N["trp"][r[4] & IDX_MASK]},{vm.N["trp"][r[5] & IDX_MASK]}')
        check((r[21], r[22], r[23]) == (111, 222, 333), f'{kn}: reg21~23을 되돌리지 않았다')
        vm.regs[4] = vm.regs[5] = 77; vm.run('oso_validate', 0)
        check(vm.regs[0] == 0 and vm.regs[4] == 0 and vm.regs[5] == 0 and 'get_knighthood_order_info' not in vm.calls[-1:],
              f'{kn}: 모드 0 결과')
    check(len({o[2] for o in ORDERS}) < 19, '시험 표 확인(같은 기사 원본을 쓰는 기사단이 있음)')
    # 3-2. 실패 사유
    dk = trp('trp_dragon_knight')
    cases = [('꺼짐', dict(knight=dk, off=1), 1), ('기사단장 아님(점령만)', dict(knight=dk, slot11=5), 2),
             ('CKO', dict(knight=trp('trp_player_knight')), 3), ('소속 없음', dict(knight=0), 3),
             ('소규모 기사단', dict(knight=trp('trp_custom_knight_1')), 3), ('세력 불일치', dict(knight=dk, fac=1), 4),
             ('계급 6', dict(knight=dk, rank=6), 5), ('재건 중', dict(knight=dk, days=30), 6),
             ('꺼짐이 재건보다 먼저', dict(knight=dk, days=30, off=1), 1)]
    for name, kw, want in cases:
        world(vm, **kw); vm.run('oso_validate', 1)
        check(vm.regs[0] == want, f'{name}: 사유 {vm.regs[0]} != {want}')
        if want == 6:
            check(vm.regs[1] == dk and vm.regs[4] == trp('trp_rav_nobleman'), '재건 중에도 병종 정보는 준다')
        elif want:
            check(vm.regs[1] == 0 and vm.regs[4] == 0, f'{name}: 실패인데 병종 정보가 있다')
    # 3-3. 요새 메뉴
    M = {w: ops for f, w, ops in pa.walk(out) if f == 'menus' and w.startswith('menu_stronghold')}
    hq_c = next(ops for f, w, ops in pa.walk(out) if w == 'menu_stronghold.mno_oso_hq')
    gs = [ops for f, w, ops in pa.walk(out) if w == 'menu_stronghold.mno_oso_garrison']
    g_c, g_s = gs[0], gs[1]
    head = M['menu_stronghold']
    sh = vm.N['p'].index(O.SH)
    for name, kw, hq_vis, g_vis in [('사용 가능', dict(knight=dk), True, True), ('재건 중', dict(knight=dk, days=12), False, True),
                                    ('꺼짐', dict(knight=dk, off=1), False, False), ('CKO', dict(knight=trp('trp_player_knight')), False, False),
                                    ('점령만', dict(knight=dk, slot11=5), False, False)]:
        world(vm, **kw); vm.companions[sh] = 330
        check(vm.cond(hq_c) == hq_vis, f'메뉴 {name}: 본부 선택지 표시 {not hq_vis}')
        world(vm, **kw); vm.companions[sh] = 330
        vis = vm.cond(g_c)
        check(vis == g_vis, f'메뉴 {name}: 주둔군 선택지 표시 {vis}')
        if vis:
            vm.s('oso_version', 1); vm.s('oso_lv_barracks', 1)
            vm.cond(g_c); check((vm.regs[1], vm.regs[2]) == (330, 400), f'메뉴 {name}: 주둔군 문구 {vm.regs[1]}/{vm.regs[2]}')
            check('(330/400)' in vm.text(tagged('qstr', vm.N['qstr'].index('qstr_oso_opt_garrison'))), '주둔군 선택지 문구')
        world(vm, **kw); vm.strs[4] = '원래 설명'; vm.s(O.REBUILD_VAR, kw.get('days', 0))
        vm.ops(head)
        if name == '재건 중':
            check(vm.strs[4].startswith('원래 설명') is False and '12일' in vm.strs[4], f'재건 문구: {vm.strs[4][:60]}')
        else:
            check('남았습니다' not in vm.strs.get(4, ''), f'메뉴 {name}: 재건 문구가 붙었다')
    vm.ops(g_s)
    check(vm.screen == ('exchange', 1) and vm.tslots.get((T[O.EXCHANGE_FLAG[0]], O.EXCHANGE_FLAG[1])) == O.EXCHANGE_FLAG[2],
          '주둔군 관리 결과(교환 화면·확장 표식)')
    # 3-4. 초기화·병영 한도
    vm.reset(); vm.day = 123; vm.s('oso_off', 1); vm.run('oso_init')
    check([vm.g(f'oso_lv_{f}') for f in O.FACILITIES] == [1] + [0] * (len(O.FACILITIES) - 1) and vm.g('oso_version') == O.VERSION and vm.g('oso_last_day') == 123,
          '초기화 기본값')
    check(vm.g('oso_off') == 1, '초기화가 oso_off를 바꿨다')
    vm.s('oso_funds', 5000); vm.s('oso_lv_barracks', 3); vm.day = 200; vm.run('oso_init')
    check(vm.g('oso_funds') == 5000 and vm.g('oso_lv_barracks') == 3 and vm.g('oso_last_day') == 123, '초기화가 두 번 돌았다')
    for lv, want in [(0, 400), (1, 400), (2, 600), (3, 800), (4, 1000), (5, 1500), (9, 1500)]:
        vm.s('oso_lv_barracks', lv); vm.run('oso_garrison_limit')
        check(vm.regs[0] == want, f'병영 {lv}등급 한도 {vm.regs[0]} != {want}')
    # 3-5. 본부 화면
    P = {}
    for f, w, ops in pa.walk(out):
        if f == 'presentations' and w in (O.HQ, O.SETTINGS, O.HOOK_PRSNT):
            P.setdefault(w, []).append(ops)
    kf = world(vm, trp('trp_lion_knight')); vm.s('oso_version', 1); vm.s('oso_lv_barracks', 2); vm.s('oso_funds', 12345)
    vm.companions[sh] = 410; vm.templates[vm.N['pt'].index('pt_stronghold_patrol')] = 2
    vm.ops(P[O.HQ][0])
    texts = [o[1] for o in vm.overlays.values() if o[0] == 'create_text_overlay']
    buttons = [o[1] for o in vm.overlays.values() if o[0] == 'create_game_button_overlay']
    check(vm.duration == 999999, '본부 화면 지속 시간')
    want = [f'{vm.N["fac"][kf]} 기사단장', '기사단 자금 12345 디나르', '주둔군 410/600명', '기사: trp_lion_knight / 하사관: trp_lion_squire',
            '변환 원본(승급소): 기사, 하사관 <- trp_sarleon_nobleman', '관리인 순찰대: 2/3개', '시설 상태: 정상']
    for w in want:
        check(w in texts, f'본부 문구 없음: {w}')
    ov = lambda slot: vm.tslots[(T[O.STORE], O.UI_SLOT + slot)]  # noqa: E731
    # 대분류(A79): 분류 5개 + 고른 분류의 기능만. 적어 둔 표와 비교
    table = [('병력', ['모집소', '승급소', '주둔군', '훈련', '기사단 관리']), ('시설', ['시설']), ('재정', ['재정', '보고서', '내보내기/가져오기']), ('군수', ['창고', '마구간', '보급창고', '무기고']), ('순찰', ['관리인 순찰대', '기사단 순찰대', '기사단 순찰대 프리셋'])]
    for c, (nm, items) in enumerate(table):
        vm.opened = []; vm.ops(P[O.HQ][2], ov(22 + c))
        if len(items) == 1:
            check(vm.opened == [O.FACILITY], '시설 분류는 시설 화면을 바로 연다'); continue
        check(vm.opened == [O.HQ] and vm.tslots[(T[O.STORE], O.HQ_CAT_SLOT)] == c, f'분류 {nm} 고르기')
        vm.overlays.clear(); vm.next_ov = 100; vm.ops(P[O.HQ][0]); bt = [o[1] for o in vm.overlays.values() if o[0] == 'create_game_button_overlay']
        check(sorted(bt) == sorted([n_ for n_, _ in table] + items + ['요새 메뉴로', '군사 지휘']) and f'분류: {nm}' in [o[1] for o in vm.overlays.values()], f'분류 {nm} 버튼 {bt}')
        shown = [k for k, (_, v) in enumerate(O.FEATURES) if v in items]
        check([k for k in range(len(O.FEATURES)) if ov(k) != -1] == shown and [vm.overlays[ov(k)][1] for k in shown] == [O.FEATURES[k][1] for k in shown], f'분류 {nm} 슬롯')
    vm.opened = []; st_ = ov(20); vm.ops(P[O.HQ][2], ov(O.WAR_UI)); check(vm.opened == [] and not vm.closed and vm.overlays[st_][1] == '이 빌드에는 군사 지휘 본부가 없습니다.', '군사 지휘(17단계 없음)')      # P24
    vm.ovpos.clear(); vm.ovsize.clear(); vm.overlays.clear(); vm.ops(P[O.HQ][0]); check(not overlaps(vm), f'본부 겹침 {overlaps(vm)}')
    vm.tslots[(T[O.STORE], O.HQ_CAT_SLOT)] = 99; vm.overlays.clear(); vm.ops(P[O.HQ][0]); check('분류: 순찰' in [o[1] for o in vm.overlays.values()], '분류 번호 자름')
    hq_cat(vm, 10); vm.overlays.clear(); vm.next_ov = 0; vm.ops(P[O.HQ][0]); vm.opened = []
    vm.tslots[(T[O.STORE], O.REP_PAGE)] = 1; vm.ops(P[O.HQ][2], ov(10)); check(vm.tslots[(T[O.STORE], O.REP_PAGE)] == 0, '보고서는 첫 쪽부터')
    check(vm.opened[-1:] == [O.REPORT], f'보고서 버튼 {vm.opened}')
    check(not vm.closed, '기능 버튼이 화면을 닫았다')
    vm.ops(P[O.HQ][2], ov(21)); check(vm.closed, '요새 메뉴로 버튼이 닫지 않았다')
    vm.s('oso_suspended', 1); vm.overlays.clear(); vm.ops(P[O.HQ][0])
    check('시설 상태: 유지비 부족으로 효과 정지' in [o[1] for o in vm.overlays.values()], '정지 상태 문구')
    # 3-6. 설정 화면
    for off in (0, 1):
        vm.reset(); vm.s('oso_off', off); vm.ops(P[O.SETTINGS][0])
        check(vm.overlays[ov(30)][2] == 1 - off, f'체크박스 값(oso_off {off})')
    vm.ops(P[O.SETTINGS][2], ov(30), 0); check(vm.g('oso_off') == 1, '체크 해제 -> 꺼짐')
    vm.ops(P[O.SETTINGS][2], ov(30), 1); check(vm.g('oso_off') == 0, '체크 -> 켬')
    vm.ops(P[O.SETTINGS][2], ov(31)); check(vm.opened[-1:] == [O.HOOK_PRSNT], '완료 -> 모드 옵션')
    for rp in (0, 1):      # A151 가져오기 횟수 제한 없음 체크박스(osoconfig.json에 저장)
        vm.reset(); vm.s('oso_c_ei_repeat', rp); vm.ops(P[O.SETTINGS][0]); check(vm.overlays[ov(35)][2] == rp and vm.overlays[ov(35) + 1][1] == '가져오기 횟수 제한 없음', f'가져오기 횟수 체크박스 {rp}')
    vm.calls = []; vm.ops(P[O.SETTINGS][2], ov(35), 1); check(vm.g('oso_c_ei_repeat') == 1 and 'oso_cfg_save' in vm.calls and vm.g('oso_off') == 0, f'체크 -> 제한 없음, 공용 파일 저장 {vm.calls}')
    vm.ops(P[O.SETTINGS][2], ov(35), 0); check(vm.g('oso_c_ei_repeat') == 0, '체크 해제 -> 한 번')
    vm.reset(); vm.overlays.clear(); vm.ovpos.clear(); vm.ovflag.clear(); vm.ops(P[O.SETTINGS][0]); x_ = [o[1] for o in vm.overlays.values()]      # A94
    check(x_.count('나가 있는 기사단 순찰대는 그대로 남고, 다시 켤 때까지 복귀와 보충, 정산을 하지 않습니다.') == 1 and not overlaps(vm) and text_width(x_[-1]) < 1000, f'A94 안내 {x_} {overlaps(vm)}')
    check(all(text_width(t) * 0.8 < 740 * 1.4 for t in x_ if t), 'A94 안내 폭')
    # 3-7. 모드 옵션 버튼
    load, ev = P[O.HOOK_PRSNT][0], P[O.HOOK_PRSNT][2]
    vm.reset(); vm.next_ov = 50; vm.ops(load[-4:])
    check(vm.g('oso_ui_open') == 50 and vm.overlays[50][1] == '기사단 요새', '모드 옵션 버튼')
    vm.ops(ev[:7], 50); check(vm.opened == [O.SETTINGS], '모드 옵션 버튼 -> 설정 화면')
    # 3-8. 요새 메뉴의 설정 줄(U14): 돌아갈 곳 표시 SET_FROM(0 야영 쪽, 1 요새 메뉴)
    sf = (T[O.STORE], O.SET_FROM); so = [ops for f, w, ops in pa.walk(out) if w == 'menu_stronghold.mno_oso_settings']
    check(O.SET_FROM == 287 and len(so) == 2, f'요새 메뉴 설정 줄 블록 {len(so)}')

    def click(w, text):
        vm.overlays.clear(); vm.next_ov = 0; vm.ops(P[w][0]); hit = [k for k, o in vm.overlays.items() if o[1] == text]
        check(len(hit) == 1, f'{w}: {text} 버튼 {hit}'); vm.opened = []; vm.jumped = []; vm.closed = False; vm.ops(P[w][2], hit[0])
    P[O.CONFIG] = [ops for f, w, ops in pa.walk(out) if f == 'presentations' and w == O.CONFIG]
    world(vm, dk); vm.ops(so[1]); check(vm.opened[-1:] == [O.SETTINGS] and vm.tslots.get(sf) == 1, f'설정 줄 -> 설정 화면, 표시 1 {vm.opened}')
    click(O.SETTINGS, '완료'); check(vm.jumped == [O.MENU] and vm.closed and vm.opened == [], f'요새 메뉴에서 열었으면 요새 메뉴로 {vm.jumped} {vm.opened}')
    vm.keys = set(); click(O.SETTINGS, '수치 설정'); check(vm.opened[-1:] == [O.CONFIG], '설정 -> 수치 설정')
    click(O.CONFIG, '완료'); check(vm.opened[-1:] == [O.SETTINGS], '수치 설정 -> 설정')
    click(O.SETTINGS, '완료'); check(vm.jumped == [O.MENU] and vm.closed, '하위 화면을 다녀와도 요새 메뉴로')
    vm.next_ov = 50; vm.ops(load[-4:]); vm.ops(ev[:7], 50); check(vm.tslots.get(sf) == 0, '모드 옵션 버튼은 표시 0')
    click(O.SETTINGS, '완료'); check(vm.opened[-1:] == [O.HOOK_PRSNT] and vm.jumped == [], f'야영 쪽에서 열었으면 모드 설정 화면으로 {vm.opened}')
    # 판정 모드 2(기능을 껐어도 자격만 본다)와 줄 조건
    ok_, pk_ = dict(knight=dk), trp('trp_player_knight')
    for name, kw, want in [('자격 있음', ok_, 0), ('재건 중', dict(knight=dk, days=30), 6), ('점령만', dict(knight=dk, slot11=5), 2), ('CKO', dict(knight=pk_), 3), ('세력 불일치', dict(knight=dk, fac=1), 4), ('계급 6', dict(knight=dk, rank=6), 5)]:
        for off in (0, 1):
            world(vm, **kw, off=off); vm.run('oso_validate', 2); check(vm.regs[0] == want, f'모드 2 {name}(끔 {off}): 사유 {vm.regs[0]} != {want}')
            for m_ in (0, 1):
                world(vm, **kw, off=off); vm.run('oso_validate', m_); check(vm.regs[0] == (1 if off else want), f'모드 {m_} {name}(끔 {off}): 사유 {vm.regs[0]}')
            world(vm, **kw, off=off); vis = vm.cond(so[0]); check(vis == (want in (0, 6)), f'설정 줄 {name}(끔 {off}): {vis}')
    world(vm, dk, off=1); check(not vm.cond(hq_c), '끈 세이브: 본부 줄은 숨김')


# ---------------------------------------------------------------- 3-P2. 모집·재정
def vm_p2_tests(out, cfg):
    print('[3-P2] 해석기: 주급·모집·입출금·화면')
    vm = VM(out); T = vm.trp; trp = lambda n: T[n]  # noqa: E731
    P = {}
    for f, w, ops in pa.walk(out):
        if f == 'presentations' and w in (O.HQ, O.RECRUIT, O.FINANCE):
            P.setdefault(w, []).append(ops)
    sh, mp = vm.N['p'].index(O.SH), vm.N['p'].index('p_main_party')
    ov = lambda slot: vm.tslots[(T[O.STORE], O.UI_SLOT + slot)]  # noqa: E731
    mk, ms = cfg['recruit']['wage_mul_knight'], cfg['recruit']['wage_mul_sergeant']
    # 1. 주급: OSO 스크립트(원본 공식 구간)와 원본 game_get_troop_wage가 같은 값
    order = [o[k] for o in ORDERS for k in (0, 1)]
    others = ['trp_watchman', 'trp_rav_knight', 'trp_pendor_knight', 'trp_mercenary_swordsman', 'trp_npc_elris', 'trp_player']
    table = {}
    for name in order + [x for x in others if x in T]:
        for lead in (0, 4, 10):
            for s172 in (0, 2, 3):
                vm.reset(); vm.skill[1] = lead; vm.tslots[(trp(name), 172)] = s172
                vm.run('oso_troop_wage', trp(name)); mine = vm.regs[0]
                vm.reset(); vm.skill[1] = lead; vm.tslots[(trp(name), 172)] = s172
                vm.run(O.WAGE_SRC, trp(name), mp); orig = vm.result
                check(mine == orig, f'주급 {name} 통솔 {lead} 슬롯172 {s172}: OSO {mine} != 원본 {orig}')
                if lead == 0 and s172 == 0:
                    table[name] = mine
    print('  주급(통솔 0):', {k[4:]: v for k, v in table.items() if k in order})
    # 2. 모집 계산·실행
    dk, dd = trp('trp_dragon_knight'), trp('trp_dragon_drake')
    w_k, w_s = table['trp_dragon_knight'], table['trp_dragon_drake']

    def setup(funds=10 ** 6, free=50, garrison=330, lv=1):
        world(vm, dk); vm.s('oso_version', 1); vm.s('oso_lv_barracks', lv); vm.s('oso_funds', funds)
        vm.free[mp] = free; vm.companions[sh] = garrison; vm.members = {}
    setup(); vm.s('oso_rc_qty', 5); vm.run('oso_recruit_do')
    check(vm.members.get(mp) == {dk: 5} and vm.g('oso_funds') == 10 ** 6 - 5 * w_k * mk and vm.g('oso_wk_out') == 5 * w_k * mk,
          f'기사 5명 부대 모집: {vm.members} 자금 {vm.g("oso_funds")}')
    check(vm.tslots.get((T[O.STORE], O.LOG_SLOT)) == 1 and vm.tslots.get((T[O.STORE], O.LOG_SLOT + 2)) == O.LOG_KINDS['recruit'], '모집 기록')
    setup(); vm.s('oso_rc_troop', 1); vm.s('oso_rc_qty', 3); vm.run('oso_recruit_do')
    check(vm.members.get(mp) == {dd: 3} and vm.g('oso_funds') == 10 ** 6 - 3 * w_s * ms, f'하사관 3명: {vm.members}')
    price = w_k * mk
    setup(funds=price * 4 + 1); vm.s('oso_rc_qty', 5); vm.run('oso_recruit_do')
    check(vm.members == {} and vm.g('oso_funds') == price * 4 + 1 and vm.regs[0] == 0, '자금 부족 시 무변경')
    setup(funds=price * 4 + 1); vm.run('oso_recruit_calc'); check((vm.regs[14], vm.regs[15]) == (4, 1), f'최대(자금) {vm.regs[14]},{vm.regs[15]}')
    setup(free=2); vm.s('oso_rc_qty', 3); vm.run('oso_recruit_do'); check(vm.members == {}, '부대 자리 부족 시 무변경')
    setup(free=2); vm.run('oso_recruit_calc'); check((vm.regs[14], vm.regs[15]) == (2, 2), '최대(부대)')
    setup(garrison=398); vm.s('oso_rc_dest', 1); vm.run('oso_recruit_calc'); check((vm.regs[13], vm.regs[14], vm.regs[15]) == (2, 2, 3), '최대(주둔 한도)')
    vm.s('oso_rc_qty', 2); vm.run('oso_recruit_do'); check(vm.members.get(sh) == {dk: 2} and vm.companions[sh] == 400, '주둔군 2명 모집')
    setup(garrison=450); vm.s('oso_rc_dest', 1); vm.run('oso_recruit_calc'); check(vm.regs[13] == 0 and vm.regs[14] == 0, '한도 초과 주둔군이면 0')
    setup(); vm.s('oso_rc_qty', 0); vm.run('oso_recruit_do'); check(vm.members == {}, '수량 0 무변경')
    for kn, sg, _, _ in ORDERS:                # 다른 기사단 병종이 섞이지 않음
        world(vm, trp(kn)); vm.s('oso_funds', 10 ** 7); vm.free[mp] = 50; vm.members = {}
        for t_, want in ((0, kn), (1, sg)):
            vm.members = {}; vm.s('oso_rc_troop', t_); vm.s('oso_rc_qty', 1); vm.run('oso_recruit_do')
            check(vm.members.get(mp) == {trp(want): 1}, f'{kn} 모집 병종 {vm.members}')
    # 3. 입출금
    vm.reset(); vm.gold = 5000; vm.run('oso_deposit', 1000)
    check((vm.gold, vm.g('oso_funds'), vm.g('oso_wk_in')) == (4000, 1000, 1000), '입금 1000')
    vm.run('oso_deposit', 10 ** 6); check((vm.gold, vm.g('oso_funds')) == (0, 5000), '입금은 소지금까지')
    vm.gold = 300; vm.run('oso_deposit', -1); check((vm.gold, vm.g('oso_funds')) == (0, 5300), '전액 입금')
    vm.run('oso_deposit', 100); check(vm.g('oso_funds') == 5300 and vm.regs[0] == 0, '소지금 0이면 무변경')
    vm.gold = 10 ** 9; vm.s('oso_funds', O.FUNDS_CAP - 50); vm.run('oso_deposit', 1000)
    check(vm.g('oso_funds') == O.FUNDS_CAP and vm.gold == 10 ** 9 - 50, '자금 상한')
    vm.reset(); vm.s('oso_funds', 7000); vm.run('oso_withdraw', 2000)
    check((vm.gold, vm.g('oso_funds'), vm.g('oso_wk_wd')) == (2000, 5000, 2000), '인출 2000')
    vm.run('oso_withdraw', 10 ** 6); check((vm.gold, vm.g('oso_funds')) == (7000, 0), '인출은 자금까지')
    vm.run('oso_withdraw', -1); check(vm.gold == 7000 and vm.regs[0] == 0, '자금 0이면 무변경')
    log_n = vm.tslots.get((T[O.STORE], O.LOG_SLOT)); check(log_n == 2, f'입출금 기록 {log_n}')
    # 4. 유지비·기록 고리
    vm.reset(); fac = cfg['facilities']
    lv = dict(barracks=3, training=2, school=1, storage=1, stable=2, supply=1, admin=2, infirmary=3)
    for f, x in lv.items():
        vm.s(f'oso_lv_{f}', x)
    want = sum(lv[f] * fac[f]['upkeep_per_level'] for f in lv) * (100 - lv['admin'] * fac['admin']['upkeep_cut_pct']) // 100
    vm.run('oso_upkeep'); check(vm.regs[0] == want, f'유지비 {vm.regs[0]} != {want}')
    vm.reset()
    for k in range(cfg['log_size'] + 2):
        vm.day = k; vm.run('oso_log', 2, 0, 0, k)
    base = O.LOG_SLOT + 1
    check(vm.tslots[(T[O.STORE], base)] == cfg['log_size'] and vm.tslots[(T[O.STORE], base + 5)] == cfg['log_size'] + 1,
          '기록 고리(30건 뒤 처음 자리부터 덮어씀)')
    check(max(k[1] for k in vm.tslots if k[0] == T[O.STORE]) == O.LOG_SLOT + cfg['log_size'] * 5, '기록 슬롯 범위')
    # 5. 본부 → 모집소·재정
    world(vm, dk); vm.s('oso_version', 1); vm.s('oso_lv_barracks', 1)
    vm.ops(P[O.HQ][0]); vm.s('oso_confirm', 1); vm.s('oso_rc_qty', 9)
    vm.ops(P[O.HQ][2], ov(0)); check(vm.opened[-1:] == [O.RECRUIT] and vm.g('oso_confirm') == 0 and vm.g('oso_rc_qty') == 1, '본부 모집소 버튼')
    hq_cat(vm, 5); vm.ops(P[O.HQ][0]); vm.ops(P[O.HQ][2], ov(5)); check(vm.opened[-1:] == [O.FINANCE], '본부 재정 버튼')
    # 6. 모집소 화면
    def load(screen):
        vm.overlays.clear(); vm.next_ov = 0; vm.ops(P[screen][0])
        return [o[1] for o in vm.overlays.values() if o[1]]
    setup(funds=price * 7); txts = load(O.RECRUIT)
    check(f'주급 {w_k} 디나르, 1명 모집가 {price} 디나르 (주급 x {mk})' in txts, f'모집소 주급 문구 {txts[:8]}')
    check('변환 경로: trp_rav_nobleman -> trp_dragon_knight (승급소)' in txts, '변환 경로 문구')
    check('모집 가능 최대 7명 (제한: 기사단 자금)' in txts and vm.g('oso_rc_qty') == 1, '최대 문구·수량 1')
    vm.ops(P[O.RECRUIT][2], ov(50)); load(O.RECRUIT); check(vm.g('oso_rc_qty') == 7, '최대 버튼 -> 7')
    vm.ops(P[O.RECRUIT][2], ov(46)); load(O.RECRUIT); check(vm.g('oso_rc_qty') == 5, '5 버튼')
    vm.ops(P[O.RECRUIT][2], ov(44), 3); load(O.RECRUIT); check(vm.g('oso_rc_qty') == 3, '숫자 상자 3')
    vm.ops(P[O.RECRUIT][2], ov(51)); check(vm.g('oso_confirm') == 1, '모집 버튼 -> 확인 패널')
    txts = load(O.RECRUIT)
    check(f'trp_dragon_knight 3명을 부대에 모집합니다.^기사단 자금 {price * 7} -> {price * 4} 디나르' in txts, f'확인 문구 {txts[-3:]}')
    kinds = [o[0] for o in vm.overlays.values()]
    check('create_button_overlay' not in kinds and 'create_number_box_overlay' not in kinds and kinds.count('create_game_button_overlay') == 0 and kinds.count('create_image_button_overlay') == 2,
          f'패널이 떠 있으면 본문 버튼을 만들지 않음 {kinds}')
    vm.ops(P[O.RECRUIT][2], ov(41)); check(vm.g('oso_rc_troop') == 0, '패널이 떠 있으면 다른 버튼 무시')
    vm.ops(P[O.RECRUIT][2], ov(O.CONFIRM_SLOTS[1])); check(vm.g('oso_confirm') == 0 and vm.members == {}, '취소 -> 무변경')
    vm.s('oso_confirm', 1); load(O.RECRUIT); vm.ops(P[O.RECRUIT][2], ov(O.CONFIRM_SLOTS[0]))
    check(vm.members.get(mp) == {dk: 3} and vm.g('oso_funds') == price * 4 and vm.g('oso_confirm') == 0, '확인 -> 3명 모집')
    setup(funds=0); txts = load(O.RECRUIT)
    check('지금은 모집할 수 없습니다.' in txts and vm.g('oso_rc_qty') == 0 and ov(51) == -1, '자금 0: 모집 버튼 없음')
    vm.ops(P[O.RECRUIT][2], ov(52)); check(vm.opened[-1:] == [O.HQ], '본부로')
    world(vm, dk, off=1); load(O.RECRUIT); check(vm.closed, '사용 불가면 화면을 닫음')
    # 7. 재정 화면
    vm.reset(); world(vm, dk); vm.s('oso_version', 1); vm.gold = 25000; vm.s('oso_funds', 3000); vm.s('oso_wk_in', 11)
    txts = load(O.FINANCE)
    check('소지금 25000 디나르' in txts and '기사단 자금 3000 디나르' in txts and '이번 주: 입금 11, 인출 0, 지출 0 디나르' in txts, f'재정 문구 {txts[:6]}')
    check([o[1] for o in vm.overlays.values() if o[0] == 'create_game_button_overlay'][:10] == ['1,000', '10,000', '100,000', '1,000,000', '전액'] * 2,
          '금액 버튼')
    vm.ops(P[O.FINANCE][2], ov(71)); check((vm.g('oso_confirm'), vm.g('oso_fin_amt')) == (2, 10000), '입금 1만 -> 패널')
    txts = load(O.FINANCE); check('기사단 자금에 10000 디나르를 입금합니다.^소지금 25000 -> 15000 디나르' in txts, f'입금 확인 문구 {txts[-3:]}')
    check('create_game_button_overlay' not in [o[0] for o in vm.overlays.values()], '재정 패널: 금액 버튼을 만들지 않음')
    vm.ops(P[O.FINANCE][2], ov(O.CONFIRM_SLOTS[0])); check((vm.gold, vm.g('oso_funds'), vm.g('oso_confirm')) == (15000, 13000, 0), '입금 확인')
    vm.ops(P[O.FINANCE][2], ov(79)); load(O.FINANCE)
    check('기사단 자금에서 13000 디나르를 인출합니다.^기사단 자금 13000 -> 0 디나르' in [o[1] for o in vm.overlays.values()], '전액 인출 문구')
    vm.ops(P[O.FINANCE][2], ov(O.CONFIRM_SLOTS[0])); check((vm.gold, vm.g('oso_funds')) == (28000, 0), '전액 인출')
    load(O.FINANCE); vm.ops(P[O.FINANCE][2], ov(78)); check(vm.g('oso_confirm') == 0 and vm.msgs[-1:] == ['옮길 금액이 없습니다.'], '자금 0 인출은 알림만')
    load(O.FINANCE); vm.ops(P[O.FINANCE][2], ov(70)); load(O.FINANCE); vm.ops(P[O.FINANCE][2], ov(O.CONFIRM_SLOTS[1])); check(vm.g('oso_confirm') == 0 and vm.gold == 28000, '취소')
    vm.ops(P[O.FINANCE][2], ov(80)); check(vm.opened[-1:] == [O.HQ], '재정 -> 본부로')


# ---------------------------------------------------------------- 3-P3. 승급
# 원본 작전실 대화의 변환 명성 공식(2026-11-28 설치본 해석, OSO_00 3-3절)을 생성기와 따로 적어 비교한다
MUL_K = {130: ['lady_valkyrie', 'falcon_knight', 'shadow_centurion', 'phoenix_knight', 'kraken_knight'],
         120: ['lion_knight', 'ebony_gauntlet', 'silvermist_ranger', 'scorpion_assassin_knight'],
         110: ['empire_immortal', 'dshar_windrider', 'griffon_knight', 'dawn_knight']}
MUL_S = {150: ['eventide_knight'], 140: ['griffon_knight', 'radiant_cross_knight', 'phoenix_knight'],
         130: ['lion_knight', 'ebony_gauntlet', 'kraken_knight'], 120: ['lady_valkyrie', 'raven_spear_knight', 'dawn_knight'],
         110: ['falcon_knight']}


def tdiv(x, y):
    return int(x / y)


def war_cost(kn, honor, rel, school):
    name = kn[4:]
    k, s_ = 450 - honor, 280 - honor
    for m, ks in MUL_K.items():
        if name in ks:
            k = tdiv(k * m, 100)
    for m, ks in MUL_S.items():
        if name in ks:
            s_ = tdiv(s_ * m, 100)
    f = tdiv(200 - rel, 2); k = tdiv(k * f, 100); s_ = tdiv(s_ * f, 100)
    k = min(max(tdiv(k, 10), 10), 45); s_ = min(max(tdiv(s_, 6), 4), 35)     # val_clamp 10 46 → 10~45, 4 36 → 4~35
    pct = max(0, 100 - 10 * school)
    return max(1, tdiv(k * pct, 100)), max(1, tdiv(s_ * pct, 100))


def band(lv):
    for top, c in ((6, 10), (11, 20), (16, 40), (21, 80), (26, 120), (31, 160)):
        if lv < top:
            return c
    return 200


def vm_p3_tests(out, cfg):
    print('[3-P3] 해석기: 변환·원본 계열 승급·승급소 화면')
    vm = VM(out); T = vm.trp; trp = lambda n: T[n]  # noqa: E731
    P = {}
    for f, w, ops in pa.walk(out):
        if f == 'presentations' and w in (O.HQ, O.PROMOTE):
            P.setdefault(w, []).append(ops)
    sh, mp = vm.N['p'].index(O.SH), vm.N['p'].index('p_main_party')
    ov = lambda slot: vm.tslots[(T[O.STORE], slot)]  # noqa: E731
    pm = lambda k: O.PM_UI + k  # noqa: E731
    cv = cfg['convert']
    hon = vm.var['player_honor']
    # 1. 변환 명성: 19개 기사단 x 명예 x 관계 x 학교 등급
    for kn, _, _, _ in ORDERS:
        kf = vm.fac_of[trp(kn)]
        for honor in (0, 100, 300, 500):
            for rel in (-60, 0, 40, 100):
                for school in (0, 1, 3):
                    vm.reset(); vm.vars[hon] = honor; vm.relation[kf] = rel; vm.s('oso_lv_school', school)
                    vm.run('oso_convert_cost', trp(kn))
                    want = war_cost(kn, honor, rel, school)
                    check((vm.regs[2], vm.regs[3]) == want, f'변환 명성 {kn} 명예 {honor} 관계 {rel} 학교 {school}: {(vm.regs[2], vm.regs[3])} != {want}')
    # 2. 원본 계열 표: troops.txt에서 따로 계산한 단계와 같음
    info = {}
    TL = read_lines(os.path.join(out, 'troops.txt'))
    for k, x in enumerate(TL):
        t = x.split()
        if t[:1] and t[0] in T and len(t) >= 10:
            info[T[t[0]]] = (int(t[4]), int(t[7]), int(t[8]), int(t[9]), int(TL[k + 2].split()[-1]))
    for kn, _, sk, ss in ORDERS:
        S_ = set()
        for st in {trp(sk), trp(ss)}:
            todo = [st]; S_.add(st)
            while todo:
                x = todo.pop()
                for i, d in info.items():
                    if x in (d[2], d[3]) and i not in S_ and d[1] == info[st][1] and not d[0] & 16:
                        S_.add(i); todo.append(i)
        want = {(f_, t_) for f_ in S_ for t_ in info[f_][2:4] if t_ and t_ in S_}
        vm.reset(); vm.run('oso_lines', trp(kn)); n = vm.tslots[(T[O.STORE], O.LINE_SLOT)]
        got = [(vm.tslots[(T[O.STORE], O.LINE_SLOT + 1 + 2 * j)], vm.tslots[(T[O.STORE], O.LINE_SLOT + 2 + 2 * j)]) for j in range(n)]
        check(set(got) == want and len(got) == len(want), f'{kn} 원본 계열 단계 {len(got)} != {len(want)}')
        lv = [info[f_][4] for f_, _ in got]
        check(lv == sorted(lv, reverse=True), f'{kn} 단계 순서(아래 병종 레벨 내림차순)')
        for f_, _ in got:
            vm.run('oso_upgrade_cost', f_); check(vm.regs[0] == band(info[f_][4]), f'승급 비용 {vm.N["trp"][f_]}')
    # 3. 변환 실행(Dragon: 기사·하사관 원본 모두 레이븐스턴 귀족, A150)
    dk, dd, nb = trp('trp_dragon_knight'), trp('trp_dragon_drake'), trp('trp_rav_nobleman')
    pslot = lambda k: vm.tslots.get((T['trp_player'], k), 0)  # noqa: E731

    def setup(renown=1000, used=100, gems=1, honor=100, school=0, garrison=False):
        world(vm, dk); vm.s('oso_version', 1); vm.vars[hon] = honor; vm.s('oso_lv_school', school); vm.gems = gems
        vm.tslots[(T['trp_player'], 7)] = renown; vm.tslots[(T['trp_player'], 156)] = used
        pt = sh if garrison else mp
        vm.members = {pt: {nb: 30}}; vm.wounded = {(pt, nb): 5}; vm.s('oso_pm_party', 1 if garrison else 0)
        return pt
    ck, cs = war_cost('trp_dragon_knight', 100, 0, 0)
    pt = setup(); vm.s('oso_pm_row', 0); vm.s('oso_pm_qty', 12); vm.s('oso_pm_mode', 0); vm.run('oso_convert_plan')
    check([vm.regs[k] for k in (30, 31, 32, 33, 34, 35, 36, 37, 39, 40)] == [nb, dk, 25, ck, 5, 1, 5, 7, 0, 12],
          f'변환 계획(보석 우선) {[vm.regs[k] for k in range(30, 44)]}')
    vm.run('oso_convert_do')
    check(vm.members[pt] == {nb: 18, dk: 12} and vm.wounded[(pt, nb)] == 5 and vm.gems == 0 and pslot(156) == 100 + 7 * ck,
          f'변환 실행: {vm.members[pt]} 부상 {vm.wounded.get((pt, nb))} 보석 {vm.gems} 156={pslot(156)}')
    logs = vm.tslots[(T[O.STORE], O.LOG_SLOT)]; check(logs == 2, f'변환 기록 2건(명성·보석) {logs}')
    pt = setup(renown=100 + ck * 2 + 3, gems=0); vm.s('oso_pm_qty', 7); vm.s('oso_pm_mode', 0); vm.run('oso_convert_do')
    check(vm.members[pt].get(dk) == 2 and pslot(156) == 100 + 2 * ck, f'명성 부족: 2명만 {vm.members[pt]}')
    pt = setup(gems=5); vm.s('oso_pm_qty', 10); vm.s('oso_pm_mode', 1); vm.run('oso_convert_do')
    check(vm.gems == 5 and vm.members[pt].get(dk) == 10, '명성만: 보석 안 씀')
    pt = setup(gems=3, school=2); vm.s('oso_pm_row', 1); vm.s('oso_pm_qty', 30); vm.s('oso_pm_mode', 0); vm.run('oso_convert_plan')
    unit = cv['gem_sergeant'] + 2 * cv['school_gem_sergeant']
    check((vm.regs[32], vm.regs[34], vm.regs[35], vm.regs[36]) == (25, unit, 1, unit), f'하사관·학교 2: {[vm.regs[k] for k in range(30, 44)]}')
    check(vm.regs[33] == war_cost('trp_dragon_knight', 100, 0, 2)[1], '학교 2 명성 할인')
    vm.run('oso_convert_do'); check(vm.members[pt].get(dd) == 25 and vm.wounded[(pt, nb)] == 5, f'하사관 25명, 부상 5 유지 {vm.members[pt]}')
    pt = setup(garrison=True); vm.s('oso_pm_row', 0); vm.s('oso_pm_qty', 3); vm.run('oso_convert_do')
    check(vm.members[sh].get(dk) == 3 and mp not in vm.members, '주둔군 변환')
    pt = setup(renown=50, used=100, gems=0); vm.s('oso_pm_qty', 5); vm.run('oso_convert_do')
    check(dk not in vm.members[pt] and pslot(156) == 100, '명성 음수(사용 누적이 더 큼): 무변경')
    vm.wounded_first = False
    pt = setup(); vm.s('oso_pm_qty', 4); vm.run('oso_convert_do'); check(vm.wounded[(pt, nb)] == 5 and vm.members[pt][nb] == 26, '엔진이 건강부터 지울 때')
    vm.wounded_first = True
    # 4. 원본 계열 승급
    rec, mil, tra = trp('trp_rav_recruit'), trp('trp_rav_militia'), trp('trp_rav_trained_militia')

    def lsetup(funds=1000, members=None, wounded=None, garrison=False):
        world(vm, dk); vm.s('oso_version', 1); vm.s('oso_funds', funds); pt_ = sh if garrison else mp
        vm.members = {pt_: dict(members or {rec: 20})}; vm.wounded = {(pt_, k): w for k, w in ({rec: 3} if wounded is None else wounded).items()}
        vm.s('oso_pm_party', 1 if garrison else 0); vm.run('oso_lines', dk)
        n = vm.tslots[(T[O.STORE], O.LINE_SLOT)]
        idx = {vm.tslots[(T[O.STORE], O.LINE_SLOT + 1 + 2 * j)]: j for j in range(n)}
        return pt_, idx
    pt, idx = lsetup(); c_rec = band(info[rec][4])
    vm.run('oso_line_plan', idx[rec]); check((vm.regs[30], vm.regs[31], vm.regs[32], vm.regs[33], vm.regs[34]) == (rec, mil, 17, c_rec, 17), '단계 계획')
    vm.run('oso_line_do', idx[rec], 50)
    check(vm.members[pt] == {rec: 3, mil: 17} and vm.wounded[(pt, rec)] == 3 and vm.g('oso_funds') == 1000 - 17 * c_rec and vm.g('oso_wk_out') == 17 * c_rec,
          f'단계 승급 {vm.members[pt]} 자금 {vm.g("oso_funds")}')
    pt, idx = lsetup(funds=c_rec * 4 + 1); vm.run('oso_line_do', idx[rec], 10); check(vm.members[pt].get(mil) == 4, '자금 한도 4명')
    pt, idx = lsetup(funds=0); vm.run('oso_line_do', idx[rec], 5); check(vm.members[pt] == {rec: 20}, '자금 0 무변경')
    pt, idx = lsetup(funds=10 ** 6, members={rec: 10, mil: 6}, wounded={})
    vm.run('oso_line_all', 0); c_mil = band(info[mil][4])
    check((vm.regs[0], vm.regs[1]) == (16, 10 * c_rec + 6 * c_mil), f'일괄 계획 {vm.regs[0]},{vm.regs[1]}')
    vm.run('oso_line_all', 1)
    check(vm.members[pt] == {mil: 10, tra: 6} and vm.g('oso_funds') == 10 ** 6 - 10 * c_rec - 6 * c_mil, f'일괄 실행(두 단계 오르지 않음) {vm.members[pt]}')
    pt, idx = lsetup(funds=c_mil * 6 + c_rec * 2, members={rec: 10, mil: 6}, wounded={}); vm.run('oso_line_all', 1)
    check(vm.members[pt] == {rec: 8, mil: 2, tra: 6}, f'일괄 자금 한도(높은 단계 먼저) {vm.members[pt]}')
    pt, idx = lsetup(garrison=True); vm.run('oso_line_do', idx[rec], 5); check(vm.members[sh].get(mil) == 5, '주둔군 승급')
    # 5. 승급소 화면
    def load():
        vm.overlays.clear(); vm.next_ov = 0; vm.ops(P[O.PROMOTE][0])
        return [o[1] for o in vm.overlays.values() if o[1]]
    world(vm, dk); vm.s('oso_version', 1); vm.ops(P[O.HQ][0]); vm.ops(P[O.HQ][2], vm.tslots[(T[O.STORE], O.UI_SLOT + 1)])
    check(vm.opened[-1:] == [O.PROMOTE], '본부 승급소 버튼')
    pt = setup(gems=2); vm.s('oso_pm_tab', 0); vm.s('oso_pm_row', 0); vm.s('oso_pm_qty', 1); vm.s('oso_confirm', 0)
    txts = load()
    check(f'trp_rav_nobleman -> trp_dragon_knight: 건강 25명, 1명 명성 {ck}, 보석 1개 = 5명' in txts and
          f'trp_rav_nobleman -> trp_dragon_drake: 건강 25명, 1명 명성 {cs}, 보석 1개 = 10명' in txts, f'변환 줄 {txts[:10]}')
    check('가용 명성 900' in txts and '쿠알리스 보석 2개' in txts, '머리 명성·보석')
    vm.ops(P[O.PROMOTE][2], ov(pm(14))); load(); check(vm.g('oso_pm_qty') == 25, '최대 -> 건강 25')
    vm.ops(P[O.PROMOTE][2], ov(pm(15))); check(vm.g('oso_confirm') == 4, '실행 -> 변환 패널')
    txts = load()
    check(f'trp_rav_nobleman 25명을 trp_dragon_knight(으)로 변환합니다.^보석 2개, 명성 {15 * ck} 사용, 미실행 0명' in txts, f'변환 패널 {txts[-2:]}')
    check('create_game_button_overlay' not in [o[0] for o in vm.overlays.values()], '패널: 본문 버튼 없음')
    vm.ops(P[O.PROMOTE][2], ov(O.CONFIRM_SLOTS[0])); check(vm.members[pt].get(dk) == 25 and vm.gems == 0 and vm.g('oso_confirm') == 0, '패널 확인 -> 변환')
    vm.ops(P[O.PROMOTE][2], ov(pm(1))); check(vm.g('oso_pm_tab') == 1, '원본 계열 탭')
    pt, idx = lsetup(funds=5000, members={rec: 20, mil: 4}, wounded={rec: 3}); vm.s('oso_pm_tab', 1); vm.s('oso_pm_row', idx[rec]); vm.s('oso_pm_qty', 1)
    txts = load()
    rows = [t for t in txts if ' -> ' in t and '디나르' in t and '건강' in t]
    check(len(rows) == 7 and f'trp_rav_recruit -> trp_rav_militia: 건강 17명, 1명 {c_rec} 디나르' in rows, f'단계 줄 {rows}')
    vm.ops(P[O.PROMOTE][2], ov(pm(20 + idx[mil]))); check(vm.g('oso_pm_row') == idx[mil], '단계 줄 선택')
    vm.s('oso_pm_row', idx[rec]); vm.s('oso_pm_qty', 5); load(); vm.ops(P[O.PROMOTE][2], ov(pm(15))); check(vm.g('oso_confirm') == 5, '실행 -> 승급 패널')
    txts = load(); check(f'trp_rav_recruit 5명을 trp_rav_militia(으)로 승급합니다.^비용 {5 * c_rec} 디나르 (기사단 자금 5000 -> {5000 - 5 * c_rec})' in txts,
                         f'승급 패널 {txts[-2:]}')
    vm.ops(P[O.PROMOTE][2], ov(O.CONFIRM_SLOTS[0])); check(vm.members[pt].get(mil) == 9, '패널 확인 -> 승급')
    load(); vm.ops(P[O.PROMOTE][2], ov(pm(16))); check(vm.g('oso_confirm') == 6, '가능한 모두 -> 패널')
    vm.run('oso_line_all', 0); want_all = f'가능한 모든 원본 계열 승급: {vm.regs[0]}명, 비용 {vm.regs[1]} 디나르'
    txts = load(); check(want_all in txts, f'일괄 패널 문구 {want_all} / {txts[-2:]}')
    vm.ops(P[O.PROMOTE][2], ov(O.CONFIRM_SLOTS[1])); check(vm.g('oso_confirm') == 0 and vm.members[pt].get(rec) == 15, '일괄 취소 무변경')
    load(); vm.ops(P[O.PROMOTE][2], ov(pm(17))); check(vm.opened[-1:] == [O.HQ], '승급소 -> 본부로')
    world(vm, dk, off=1); load(); check(vm.closed, '사용 불가면 닫음')


# ---------------------------------------------------------------- 3-P4. 주둔군
def vm_p4_tests(out, cfg):
    print('[3-P4] 해석기: 주둔군 임금·한도 초과 반환·정렬·화면')
    vm = VM(out); T = vm.trp; trp = lambda n: T[n]  # noqa: E731
    P = {}
    for f, w, ops in pa.walk(out):
        if f == 'presentations' and w in (O.HQ, O.GARRISON, O.RECRUIT):
            P.setdefault(w, []).append(ops)
    head = next(ops for f, w, ops in pa.walk(out) if f == 'menus' and w == 'menu_stronghold')
    sh, mp = vm.N['p'].index(O.SH), vm.N['p'].index('p_main_party')
    ov = lambda slot: vm.tslots[(T[O.STORE], slot)]  # noqa: E731
    gs = lambda k: O.GS_UI + k  # noqa: E731
    pk, ps = trp('trp_phoenix_knight'), trp('trp_phoenix_squire')
    xb, sw, rec = trp('trp_mercenary_armcrossbow'), trp('trp_mercenary_swordsman'), trp('trp_rav_recruit')
    hero = next(i for i in sorted(vm.level) if vm.flags.get(i, 0) & 16 and vm.level[i] <= 1 and i > 5)

    def setup(garrison=None, wounded=None, free=1000, lv=1):
        world(vm, pk); vm.s('oso_version', 1); vm.s('oso_lv_barracks', lv)
        g = dict(garrison or {pk: 50, ps: 80, xb: 100, sw: 100})
        vm.members = {sh: g, mp: {}}; vm.companions = {sh: sum(g.values()), mp: 0}; vm.free = {mp: free}
        vm.wounded = {(sh, k): w for k, w in (wounded or {}).items()}

    def wage_sum(g):
        tot = 0
        for t, n in g.items():
            vm.run('oso_troop_wage', t); tot += vm.regs[0] * n
        return tot * 3 // 4 + 500
    # 1. 임금: 추대 직후 구성이면 무료
    setup(); want = wage_sum(vm.members[sh]); setup(); vm.run('oso_garrison_wage')
    check((vm.regs[0], vm.regs[1], vm.regs[2]) == (0, 0, want), f'초기 구성 무료 {vm.regs[0]},{vm.regs[1]},{vm.regs[2]} != 0,0,{want}')
    g2 = {pk: 51, ps: 80, xb: 100, sw: 100}; setup(g2); want = wage_sum(g2); setup(g2); vm.run('oso_garrison_wage')
    check((vm.regs[0], vm.regs[1]) == (want, 1), '한 명 달라지면 유료')
    g3 = {pk: 50, ps: 80, xb: 100, sw: 99, rec: 1}; setup(g3); vm.run('oso_garrison_wage'); check(vm.regs[1] == 1, '총원 330이어도 구성이 다르면 유료')
    # 2. 한도 초과 반환
    setup({pk: 50, ps: 80, xb: 100, sw: 100, rec: 120, hero: 1}, {rec: 10})
    vm.run('oso_enforce_limit')
    check(vm.members[sh].get(rec) == 69 and vm.members[mp] == {rec: 51} and hero in vm.members[sh], f'레벨 낮은 병종부터 51명(영웅 제외) {vm.members}')
    check(vm.wounded.get((sh, rec), 0) + vm.wounded.get((mp, rec), 0) == 10, '부상 수 합계 보존')
    check(vm.companions[sh] == 400 and any('51명을 부대로' in m for m in vm.msgs), '한도 400, 안내')
    check(vm.tslots[(T[O.STORE], O.LOG_SLOT)] >= 1 and vm.tslots[(T[O.STORE], O.LOG_SLOT + 2)] == O.LOG_KINDS['garrison_return'], '반환 기록')
    setup({pk: 50, ps: 80, xb: 100, sw: 100, rec: 120}, free=20); vm.run('oso_enforce_limit')
    check(vm.members[mp] == {rec: 20} and vm.companions[sh] == 430 and any('초과 30명' in m for m in vm.msgs), f'부대 자리 20명만 + 경고 {vm.members[mp]}')
    setup({pk: 50, ps: 80, xb: 100, sw: 100, rec: 30, trp('trp_rav_militia'): 120}); vm.run('oso_enforce_limit')
    lv_rec, lv_mil = vm.level[rec], vm.level[trp('trp_rav_militia')]
    check(lv_rec < lv_mil and vm.members[mp] == {rec: 30, trp('trp_rav_militia'): 50}, f'여러 스택: 낮은 레벨부터 {vm.members[mp]}')
    setup({pk: 50, ps: 80, xb: 100, sw: 100, rec: 120}); vm.s('oso_off', 1); vm.run('oso_enforce_limit')
    check(vm.members[mp] == {}, '꺼져 있으면 반환 안 함')
    setup({pk: 50, ps: 80, xb: 100, sw: 100, rec: 120}, lv=2); vm.run('oso_enforce_limit'); check(vm.members[mp] == {}, '병영 2등급(600)이면 반환 없음')
    setup({pk: 50, ps: 80, xb: 100, sw: 100, rec: 120}); vm.ops(head); check(vm.members[mp] == {rec: 50}, '요새 메뉴 머리에서 반환')
    world(vm, pk, days=10); vm.s('oso_version', 1); vm.s('oso_lv_barracks', 1)
    vm.members = {sh: {pk: 50, ps: 80, xb: 100, sw: 100, rec: 120}, mp: {}}; vm.companions = {sh: 450}; vm.free = {mp: 1000}; vm.wounded = {}
    vm.run('oso_enforce_limit'); check(vm.members[mp] == {rec: 50}, '재건 중에도 반환(주둔군 관리 허용과 같음)')
    # 3. 정렬
    setup({xb: 100, hero: 1, rec: 5, pk: 50, ps: 80}, {pk: 3, rec: 2}); vm.run('oso_sort_garrison', 0)
    order = list(vm.members[sh]); lv = [vm.level[t] for t in order[1:]]
    check(order[0] == hero and lv == sorted(lv, reverse=True) and vm.wounded[(sh, pk)] == 3 and vm.wounded[(sh, rec)] == 2,
          f'정렬(영웅 앞, 레벨 내림차순, 부상 보존) {[vm.N["trp"][t] for t in order]}')
    check(sum(vm.members[sh].values()) == 236, '정렬 뒤 인원 불변')
    g = {xb: 100, hero: 1, rec: 5, pk: 50, ps: 80}; setup(g, {pk: 3}); vm.run('oso_sort_garrison', 1)
    check(list(vm.members[sh]) == [hero, xb, ps, pk, rec] and vm.members[sh] == g and vm.wounded[(sh, pk)] == 3, f'인원순 {list(vm.members[sh])}')
    setup({rec: 9, xb: 9, pk: 9, ps: 9}); vm.run('oso_sort_garrison', 1)
    check([vm.level[t] for t in vm.members[sh]] == sorted((vm.level[t] for t in (rec, xb, pk, ps)), reverse=True), '인원이 같으면 레벨 높은 순')
    setup(g, {pk: 3}); vm.cls = {xb: 1, rec: 0, pk: 2, ps: 2}; vm.run('oso_sort_garrison', 2)
    check(list(vm.members[sh]) == [hero, pk, ps, rec, xb] and vm.wounded[(sh, pk)] == 3, f'병과순(기병·보병·궁병) {list(vm.members[sh])}')
    # 3-2. 해산(A67): 부상병부터, 환급 없음
    for n_, left, wl in ((3, 47, 5), (10, 40, 0), (-1, 0, 0), (999, 0, 0), (0, 50, 8)):
        for first in (True, False):
            setup({pk: 50, ps: 80}, {pk: 8, ps: 2}); vm.wounded_first = first; vm.s('oso_funds', 77); vm.run('oso_dismiss', pk, n_)
            check(vm.members[sh].get(pk, 0) == left and vm.wounded.get((sh, pk), 0) == wl and vm.members[sh][ps] == 80 and vm.wounded[(sh, ps)] == 2
                  and vm.g('oso_funds') == 77 and vm.regs[0] == 50 - left, f'해산 {n_} {vm.members[sh]} {vm.wounded}')
    setup({hero: 1, pk: 5}); vm.run('oso_dismiss', hero, 1); check(vm.members[sh] == {hero: 1, pk: 5}, '영웅은 해산하지 않음')
    setup({pk: 5}); vm.run('oso_dismiss', 0, 1); vm.run('oso_dismiss', rec, 5); check(vm.members[sh] == {pk: 5} and not vm.msgs, '없는 병종이면 아무것도 안 함')
    # P19 R23 (E-3) 레벨이 같으면 앞 스택부터, (E-5) 부상 1명이 따라감, (D-5) 해산 뒤 남는 부상 1명
    lows = sorted(t for t in vm.level if 5 < t and not vm.flags.get(t, 0) & 16 and vm.level[t] == vm.level[rec] and t != rec)[:2]; check(len(lows) == 2, 'R23 레벨이 같은 병종')
    for order_ in ((rec, *lows), (*reversed(lows), rec)):
        setup({pk: 100, ps: 280, **{t: 30 for t in order_}}); vm.run('oso_enforce_limit')
        check(vm.members[mp] == {order_[0]: 30, order_[1]: 30, order_[2]: 10} and list(vm.members[mp]) == list(order_), f'R23 레벨 동률은 앞 스택 먼저 {vm.members[mp]}')
    for w_ in (1, 2):
        setup({pk: 50, ps: 80, xb: 100, sw: 100, rec: 120}, {rec: w_}); vm.run('oso_enforce_limit')
        check(vm.wounded.get((mp, rec), 0) == w_ and vm.wounded.get((sh, rec), 0) == 0 and vm.members[mp] == {rec: 50}, f'R23 부상 {w_}명이 따라가는 반환 {vm.wounded}')
    for w_, n_, left in ((1, 0, 1), (2, 1, 1), (8, 7, 1), (3, 1, 2), (1, 1, 0)):
        for first in (True, False):
            setup({pk: 50, ps: 80}, {pk: w_}); vm.wounded_first = first; vm.run('oso_dismiss', pk, n_); check(vm.wounded.get((sh, pk), 0) == left and vm.members[sh][pk] == 50 - n_, f'R23 해산 뒤 남는 부상 {w_} - {n_}: {vm.wounded}')
    # 4. 화면
    def load():
        vm.overlays.clear(); vm.next_ov = 0; vm.ops(P[O.GARRISON][0])
        return [o[1] for o in vm.overlays.values() if o[1]]
    world(vm, pk); vm.s('oso_version', 1); vm.ops(P[O.HQ][0]); vm.ops(P[O.HQ][2], vm.tslots[(T[O.STORE], O.UI_SLOT + 2)])
    check(vm.opened[-1:] == [O.GARRISON], '본부 주둔군 버튼')
    setup(); w0 = wage_sum(vm.members[sh]); setup(); txts = load()
    check('주둔군 330/400명' in txts and f'주간 임금: 무료 (추대 직후 구성 그대로). 바꾸면 다음 주부터 약 {w0} 디나르' in txts, f'머리·무료 안내 {txts[:4]}')
    vm.run('oso_troop_wage', pk); wk = vm.regs[0]
    check(f'trp_phoenix_knight: 50명 (부상 0), 레벨 {vm.level[pk]}, 주급 {wk}' in txts and '1/1쪽' in txts, '병종 줄·쪽')
    many = {t: 3 for t in range(T['trp_rav_recruit'], T['trp_rav_recruit'] + 12)}; setup(many); txts = load()
    rows = [t for t in txts if '명 (부상' in t]; check(len(rows) == O.GS_ROWS and '1/2쪽' in txts and ov(gs(5)) != -1 and ov(gs(4)) == -1, f'쪽 넘김 {len(rows)}')
    vm.ops(P[O.GARRISON][2], ov(gs(5))); txts = load(); check(len([t for t in txts if '명 (부상' in t]) == 12 - O.GS_ROWS and '2/2쪽' in txts, '다음 쪽')
    check('예상 주간 임금' in ' '.join(txts), '구성이 달라 유료 안내')
    vm.ops(P[O.GARRISON][2], ov(gs(1))); txts = load()
    exp = min(O.GS_ROWS, len([t for t in many if 1 <= vm.level[t] <= 20]))
    check(vm.g('oso_gs_filter') == 1 and vm.g('oso_gs_page') == 0 and len([t for t in txts if '명 (부상' in t]) == exp, f'레벨 필터 1~20 ({exp})')
    vm.ops(P[O.GARRISON][2], ov(gs(3))); txts = load()
    check(len([t for t in txts if '명 (부상' in t]) == len([t for t in many if vm.level[t] >= 31]), '레벨 31 이상 필터')
    setup({xb: 100, rec: 5, pk: 50}); vm.s('oso_gs_filter', 0); load(); vm.ops(P[O.GARRISON][2], ov(gs(6)))
    check([vm.level[t] for t in vm.members[sh]] == sorted([vm.level[t] for t in vm.members[sh]], reverse=True), '정렬 버튼')
    E = P[O.GARRISON][2]; ss = lambda k: vm.tslots.get((T[O.STORE], k), 0)  # noqa: E731
    load(); vm.ops(E, ov(gs(25))); check(list(vm.members[sh]) == [xb, pk, rec], '인원순 버튼')
    vm.cls = {xb: 1, rec: 0, pk: 2}; load(); vm.ops(E, ov(gs(9))); check(list(vm.members[sh]) == [pk, rec, xb], '병과순 버튼')
    txts = load(); check('병종 줄을 누르면 해산할 병종으로 고릅니다.' in txts and ov(gs(24)) == -1, '고르기 전 안내')
    vm.ops(E, ov(gs(12))); txts = load(); check(ss(O.GS_SEL) == xb and 'trp_mercenary_armcrossbow' in ' '.join(x for x in txts if x.startswith('해산:')) and ov(gs(24)) != -1, f'줄 고르기 {txts}')
    vm.ops(E, ov(gs(21))); load(); vm.ops(E, ov(gs(24))); check(vm.g('oso_confirm') == 11, '해산 → 확인 패널')
    txts = load(); check('trp_mercenary_armcrossbow 5명을 해산합니다 (부상병부터).^되돌릴 수 없고 돌려받는 돈도 없습니다.' in txts and ov(gs(24)) == -1, f'패널 {txts}')
    vm.ops(E, vm.tslots[(T[O.STORE], O.CONFIRM_SLOTS[1])]); check(vm.g('oso_confirm') == 0 and vm.members[sh][xb] == 100, '취소')
    load(); vm.ops(E, ov(gs(24))); load(); vm.ops(E, vm.tslots[(T[O.STORE], O.CONFIRM_SLOTS[0])]); check(vm.members[sh][xb] == 95 and vm.g('oso_confirm') == 0, '확인 → 5명 해산')
    load(); vm.ops(E, ov(gs(23))); load(); vm.ops(E, ov(gs(24))); load(); vm.ops(E, vm.tslots[(T[O.STORE], O.CONFIRM_SLOTS[0])])
    check(xb not in vm.members[sh] and '병종 줄을 누르면 해산할 병종으로 고릅니다.' in load(), '전부 해산하면 선택이 풀림')
    setup({hero: 1, pk: 5}); load(); vm.ops(E, ov(gs(10))); txts = load(); check(ss(O.GS_SEL) == hero and ov(gs(24)) == -1 and '병종 줄을 누르면 해산할 병종으로 고릅니다.' not in txts, '영웅을 고르면 해산 버튼 없음')
    many2 = {t: 3 for t in range(T['trp_rav_recruit'], T['trp_rav_recruit'] + 12)}; setup(many2); vm.s('oso_gs_page', 1); load(); vm.ops(E, ov(gs(11)))
    check(ss(O.GS_SEL) == list(many2)[O.GS_ROWS + 1], '둘째 쪽 줄 고르기')
    setup({xb: 100, rec: 5, pk: 50}); vm.s('oso_gs_page', 0)
    load(); vm.ops(P[O.GARRISON][2], ov(gs(7)))
    check(vm.closed and vm.jumped == [O.MENU] and vm.tslots.get((T[O.STORE], O.EXCHANGE_REQ_SLOT)) == 1 and vm.screen is None, '교환 화면 버튼: 요청 + 메뉴로')
    vm.ops(head)
    check(vm.screen == ('exchange', 1) and vm.tslots[(T[O.STORE], O.EXCHANGE_REQ_SLOT)] == 0 and
          vm.tslots.get((T[O.EXCHANGE_FLAG[0]], O.EXCHANGE_FLAG[1])) == O.EXCHANGE_FLAG[2], '메뉴 머리가 교환 화면을 엶(한 번만)')
    vm.screen = None; vm.ops(head); check(vm.screen is None, '요청 없으면 머리는 교환 화면을 열지 않음')
    load(); vm.ops(P[O.GARRISON][2], ov(gs(8))); check(vm.opened[-1:] == [O.HQ], '주둔군 -> 본부로')
    # 5. 모집 확인 패널의 임금 안내(주둔군·무료일 때만)
    setup(); vm.s('oso_funds', 10 ** 6); vm.s('oso_rc_dest', 1); vm.s('oso_rc_qty', 2); vm.s('oso_confirm', 1)
    vm.overlays.clear(); vm.ops(P[O.RECRUIT][0]); txts = [o[1] for o in vm.overlays.values() if o[1]]
    check(any(t.startswith('지금은 주둔군 임금이 무료지만') for t in txts), '모집 패널: 무료 안내')
    vm.s('oso_rc_dest', 0); vm.overlays.clear(); vm.ops(P[O.RECRUIT][0]); txts = [o[1] for o in vm.overlays.values() if o[1]]
    check(not any(t.startswith('지금은 주둔군 임금이') for t in txts), '모집 패널: 부대면 안내 없음')


# ---------------------------------------------------------------- 3-P5. 시설
def vm_p5_tests(out, cfg):
    print('[3-P5] 해석기: 시설 정보·건설·취소·완공·매일 처리·시설 화면')
    vm = VM(out); T = vm.trp; trp = lambda n: T[n]  # noqa: E731
    P = {}
    for f, w, ops in pa.walk(out):
        if f == 'presentations' and w in (O.HQ, O.FACILITY):
            P.setdefault(w, []).append(ops)
    daily_trig = [ops for f, w, ops in pa.walk(out) if f == 'simple_triggers'][-2]
    sh = vm.N['p'].index(O.SH)
    ov = lambda slot: vm.tslots[(T[O.STORE], slot)]  # noqa: E731
    fs = lambda k: O.FC_UI + k  # noqa: E731
    fac = cfg['facilities']; idx = {f: i + 1 for i, f in enumerate(O.FACILITIES)}
    pk = trp('trp_phoenix_knight')

    def setup(funds=10 ** 6, day=10, hours=240, **lv):
        world(vm, pk); vm.s('oso_version', 1); vm.s('oso_funds', funds); vm.day = day; vm.hours = hours; vm.s('oso_last_day', day)
        for f in O.FACILITIES:
            vm.s(f'oso_lv_{f}', fac[f]['start'])
        for f, x in lv.items():
            vm.s(f'oso_lv_{f}', x)
    # 1. 정보
    for f in O.FACILITIES:
        d = fac[f]
        for cur in range(d['start'], d['max'] + 1):
            setup(**{f: cur}); vm.run('oso_fac_info', idx[f]); r = vm.regs
            nxt = str(cur + 1)
            want = (cur, d['max'], d['cost'].get(nxt, 0), d['days'].get(nxt, 0), d['upkeep_per_level'])
            check((r[0], r[1], r[2], r[3], r[7]) == want, f'{f} {cur}등급 정보 {(r[0], r[1], r[2], r[3], r[7])} != {want}')
    setup(training=1); vm.run('oso_fac_info', idx['school']); check((vm.regs[4], vm.regs[5], vm.regs[6]) == (0, idx['training'], 2), '학교 선행 미충족')
    setup(training=2); vm.run('oso_fac_info', idx['school']); check(vm.regs[4] == 1, '학교 선행 충족')
    # 2. 건설·취소·완공
    setup(); vm.run('oso_build_start', idx['barracks'])
    c2, d2 = fac['barracks']['cost']['2'], fac['barracks']['days']['2']
    check(vm.regs[0] == 1 and (vm.g('oso_build_fac'), vm.g('oso_build_lv'), vm.g('oso_build_paid'), vm.g('oso_build_done')) == (idx['barracks'], 2, c2, 240 + 24 * d2)
          and vm.g('oso_funds') == 10 ** 6 - c2 and vm.g('oso_wk_out') == c2, '병영 2등급 건설 시작')
    vm.run('oso_build_start', idx['training']); check(vm.regs[0] == 0 and vm.g('oso_build_fac') == idx['barracks'], '공사 중 다른 건설 거부')
    vm.hours = 240 + 24 * d2 - 1; vm.run('oso_build_check'); check(vm.g('oso_lv_barracks') == 1 and vm.g('oso_build_fac') > 0, '완공 전')
    vm.hours = 240 + 24 * d2 + 500; vm.run('oso_build_check'); vm.run('oso_build_check')
    check(vm.g('oso_lv_barracks') == 2 and vm.g('oso_build_fac') == 0 and any('병영 2등급 공사가 끝났습니다' in m for m in vm.msgs), '완공(한 번만)')
    vm.run('oso_garrison_limit'); check(vm.regs[0] == fac['barracks']['limit']['2'], '완공 뒤 한도')
    setup(); vm.run('oso_build_start', idx['training']); paid = vm.g('oso_build_paid'); vm.run('oso_build_cancel')
    check(vm.g('oso_funds') == 10 ** 6 - paid + paid * cfg['cancel_refund_pct'] // 100 and vm.g('oso_build_fac') == 0 and vm.g('oso_lv_training') == 0,
          '취소 50% 환불')
    setup(funds=10); vm.run('oso_build_start', idx['training']); check(vm.regs[0] == 0 and vm.g('oso_funds') == 10, '자금 부족 거부')
    setup(training=1); vm.run('oso_build_start', idx['school']); check(vm.regs[0] == 0, '선행 미충족 거부')
    setup(admin=3); vm.run('oso_build_start', idx['admin']); check(vm.regs[0] == 0, '최대 등급 거부')
    setup(); vm.s('oso_off', 1); vm.run('oso_build_start', idx['training']); check(vm.regs[0] == 0, '꺼짐 거부')
    # P19 R5: 최대 등급은 등급으로 판정. 건설비 0이면 무료로 지어진다
    setup(); vm.s('oso_c_training_cost1', 0); vm.run('oso_build_start', idx['training'])
    check(vm.regs[0] == 1 and vm.g('oso_funds') == 10 ** 6 and vm.g('oso_wk_out') == 0 and (vm.g('oso_build_fac'), vm.g('oso_build_lv'), vm.g('oso_build_paid')) == (idx['training'], 1, 0)
          and vm.g('oso_build_done') == 240 + 24 * fac['training']['days']['1'], '건설비 0이면 무료로 시작')
    vm.run('oso_build_cancel'); check(vm.regs[0] == 1 and vm.g('oso_funds') == 10 ** 6 and vm.g('oso_build_fac') == 0, '무료 공사 취소는 환불 0')
    for f in O.FACILITIES:
        for lv_, ok_ in ((fac[f]['max'] - 1, 1), (fac[f]['max'], 0), (fac[f]['max'] + 1, 0)):
            setup(**{'training': 5, 'storage': 3, f: lv_}); vm.s(f'oso_c_{f}_cost{fac[f]["max"]}', 0); vm.s('player_honor', 100); vm.gems = 5; vm.run('oso_build_start', idx[f])
            check(vm.regs[0] == ok_ and vm.g('oso_build_fac') == (idx[f] if ok_ else 0), f'건설비 0에서 최대 판정 {f} {lv_}')
    for bad_ in (0, len(O.FACILITIES) + 1):
        setup(); vm.run('oso_build_start', bad_); check(vm.regs[0] == 0 and vm.g('oso_build_fac') == 0, '없는 시설 거부')
    # P19 R6: 취소 환불은 자금 상한에서 자른다(알림·기록도 실제로 받은 값)
    for funds_, got in ((O.FUNDS_CAP, 0), (O.FUNDS_CAP - 100, 100), (O.FUNDS_CAP - 7500, 7500), (O.FUNDS_CAP - 8000, 7500), (O.FUNDS_CAP + 50, 0)):
        setup(); vm.run('oso_build_start', idx['training']); vm.s('oso_funds', funds_); vm.msgs = []; vm.run('oso_build_cancel')
        k_ = (vm.tslots[(T[O.STORE], O.LOG_SLOT)] - 1) % cfg['log_size'] * 5 + O.LOG_SLOT + 1
        check(vm.regs[0] == 1 and vm.g('oso_funds') == funds_ + got and vm.g('oso_build_fac') == 0 and vm.msgs == [f'공사를 취소하고 {got} 디나르를 돌려받았습니다.']
              and vm.tslots[(T[O.STORE], k_ + 4)] == got, f'취소 환불 상한 {funds_} {vm.g("oso_funds")} {vm.msgs}')
    logs = [vm.tslots.get((T[O.STORE], O.LOG_SLOT + 2 + 5 * j)) for j in range(3)]
    # P19 R23 (B-1) 공사가 없으면 취소는 아무것도 하지 않음, (B-3) 취소 기록(종류 10)의 시설·등급·환불액
    setup(); n_ = vm.tslots.get((T[O.STORE], O.LOG_SLOT), 0); vm.regs[0] = 77; vm.run('oso_build_cancel')
    check(vm.regs[0] == 0 and not vm.msgs and vm.tslots.get((T[O.STORE], O.LOG_SLOT), 0) == n_ and vm.g('oso_funds') == 10 ** 6, f'R23 공사 없이 취소 {vm.regs[0]} {vm.msgs}')
    setup(); vm.run('oso_build_start', idx['training']); paid = vm.g('oso_build_paid'); vm.run('oso_build_cancel'); k_ = (vm.tslots[(T[O.STORE], O.LOG_SLOT)] - 1) % cfg['log_size'] * 5 + O.LOG_SLOT + 1
    check(paid > 1 and [vm.tslots[(T[O.STORE], k_ + j)] for j in range(5)] == [10, 10, idx['training'], 1, paid * cfg['cancel_refund_pct'] // 100], 'R23 취소 기록')
    # A98: 환불은 이번 주 입금에. 상한으로 줄면 실제로 받은 만큼만, 지출은 그대로
    for funds_, got in ((10 ** 6, 7500), (O.FUNDS_CAP - 100, 100), (O.FUNDS_CAP, 0)):
        setup(); vm.run('oso_build_start', idx['training']); vm.s('oso_wk_in', 30); vm.s('oso_wk_out', 40); vm.s('oso_funds', funds_); vm.run('oso_build_cancel')
        check((vm.g('oso_wk_in'), vm.g('oso_wk_out'), vm.g('oso_wk_wd'), vm.g('oso_funds')) == (30 + got, 40, 0, funds_ + got), f'A98 환불 장부 {funds_}: {vm.g("oso_wk_in")}')
    setup(); vm.s('oso_wk_in', 30); vm.run('oso_build_cancel'); check(vm.g('oso_wk_in') == 30, 'A98 공사가 없으면 장부 그대로')
    # A96: 본부·시설 화면을 열 때도 완공 확인. 쓸 수 없으면 하지 않고, 한 번만
    for w_ in (O.HQ, O.FACILITY):
        for dh, kw, want in ((0, {}, 1), (5, {}, 1), (-1, {}, 0), (5, dict(oso_off=1), 0), (5, {O.REBUILD_VAR: 3}, 0)):
            setup(); vm.run('oso_build_start', idx['training']); vm.hours = vm.g('oso_build_done') + dh; [vm.s(a_, b_) for a_, b_ in kw.items()]; vm.s('oso_confirm', 0); n_ = vm.tslots[(T[O.STORE], O.LOG_SLOT)]; vm.msgs = []
            vm.overlays.clear(); vm.ops(P[w_][0]); x_ = [o[1] for o in vm.overlays.values() if o[1]]
            check((vm.g('oso_lv_training'), vm.g('oso_build_fac') == 0, len(vm.msgs), vm.tslots[(T[O.STORE], O.LOG_SLOT)] - n_) == (want, want == 1, want, want), f'A96 {w_} {dh} {kw}: {vm.g("oso_lv_training")} {vm.msgs}')
            check(any('완공까지' in t for t in x_) == (want == 0), f'A96 {w_} {dh} {kw} 화면 {x_[:8]}')
            if want:
                vm.msgs = []; vm.overlays.clear(); vm.ops(P[w_][0]); vm.ops(daily_trig); check(vm.g('oso_lv_training') == 1 and not vm.msgs, f'A96 {w_} 한 번만')
    setup(); vm.run('oso_build_start', idx['training']); vm.hours = vm.g('oso_build_done'); vm.s('oso_fc_sel', idx['training']); vm.s('oso_confirm', 0); vm.overlays.clear(); vm.ops(P[O.FACILITY][0]); check(ov(fs(11)) == -1 and ov(fs(10)) != -1, 'A96 완공 뒤 취소 버튼 없음')
    # 3. 매일 처리
    setup(training=2, infirmary=2, day=10)
    vm.members = {sh: {pk: 50, trp('trp_rav_recruit'): 10}}; vm.wounded = {(sh, pk): 10, (sh, trp('trp_rav_recruit')): 1}
    vm.day = 13; vm.ops(daily_trig)
    xp = fac['training']['xp_per_level'] * 2
    check(vm.xp == [(sh, xp, 0)] * 3 and vm.g('oso_last_day') == 13, f'훈련 3일치 {vm.xp}')
    h = fac['infirmary']['heal_pct_per_level'] * 2
    w = 10
    for _ in range(3):
        w -= max(1, w * h // 100)
    check(vm.wounded[(sh, pk)] == w and vm.wounded[(sh, trp('trp_rav_recruit'))] == 0, f'의무실 회복 {vm.wounded} (기대 {w})')
    vm.xp = []; vm.ops(daily_trig); check(vm.xp == [], '같은 날 두 번 처리하지 않음')
    setup(training=1, day=10); vm.day = 100; vm.ops(daily_trig); check(len(vm.xp) == O.DAILY_CATCHUP, '따라잡기 최대 일수')
    setup(training=1, day=10); vm.s('oso_off', 1); vm.day = 12; vm.ops(daily_trig)
    check(vm.xp == [] and vm.g('oso_last_day') == 12, '꺼져 있으면 처리 없이 날짜만')
    setup(day=10); vm.run('oso_build_start', idx['storage']); vm.hours += 24 * 30; vm.day = 11; vm.ops(daily_trig)
    check(vm.g('oso_lv_storage') == 1 and vm.g('oso_build_fac') == 0, '매일 처리에서 완공')
    world(vm, pk, days=5); vm.s('oso_version', 1); vm.s('oso_lv_training', 1); vm.s('oso_last_day', 1); vm.day = 3; vm.ops(daily_trig)
    check(vm.xp == [] and vm.g('oso_last_day') == 3, '재건 중에는 처리 없음')
    # 4. 효과 문구
    for f, lv, want in [('barracks', 2, '주둔 한도 600명'), ('training', 3, '매일 주둔군 훈련 경험치 900'), ('school', 2, '변환 명성 -20%, 보석당 기사 +2, 하사관 +4'),
                        ('admin', 1, '시설 유지비 -10%'), ('infirmary', 3, '매일 주둔군 부상자 30% 추가 회복'), ('training', 0, '효과 없음')]:
        vm.reset(); vm.run('oso_fac_effect', idx[f], lv); check(vm.strs.get(4, '').startswith(want), f'효과 문구 {f} {lv}: {vm.strs.get(4)}')
    # 5. 화면
    def load():
        vm.overlays.clear(); vm.next_ov = 0; vm.ops(P[O.FACILITY][0])
        return [o[1] for o in vm.overlays.values() if o[1]]
    setup(); vm.ops(P[O.HQ][0]); vm.ops(P[O.HQ][2], vm.tslots[(T[O.STORE], O.UI_SLOT + 23)]); check(vm.opened[-1:] == [O.FACILITY], '본부 시설 버튼')
    setup(); vm.s('oso_fc_sel', idx['training']); vm.s('oso_confirm', 0); txts = load()
    rows = [t for t in txts if re.search(r'등급 \(', t) and '/' in t]
    check(len(rows) == 13 and '개인 기사단 지부: 0/1등급 (미건설)' in rows and '무기고: 0/3등급 (미건설)' in rows and '군사 본부: 0/5등급 (미건설)' in rows and '지휘관 숙소: 0/3등급 (미건설)' in rows and '병영: 1/5등급 (기본)' in rows and '훈련장: 0/5등급 (미건설)' in rows, f'시설 줄 {rows}')
    check('훈련장 - 0등급 미건설' in txts and '현재: 효과 없음' in txts and any(t.startswith('다음: 매일 주둔군 훈련 경험치 300') for t in txts)
          and '다음 등급 비용 15000 디나르, 기간 7일' in txts and '주간 유지비 +400 디나르' in txts and '진행 중인 공사 없음 (한 번에 하나만 건설)' in txts, f'상세 {txts}')
    check(ov(fs(10)) != -1 and ov(fs(11)) == -1, '건설 버튼만')
    vm.ops(P[O.FACILITY][2], ov(fs(10))); check(vm.g('oso_confirm') == 7, '건설 -> 패널')
    txts = load(); check('훈련장 1등급을 짓습니다.^비용 15000 디나르(기사단 자금에서), 기간 7일' in txts, f'건설 패널 {txts[-2:]}')
    vm.ops(P[O.FACILITY][2], ov(O.CONFIRM_SLOTS[0])); check(vm.g('oso_build_fac') == idx['training'] and vm.g('oso_confirm') == 0, '패널 확인 -> 건설')
    txts = load(); check('건설 중: 훈련장 1등급, 완공까지 168시간' in txts and '공사가 진행 중이라 지금은 건설할 수 없습니다.' in txts and ov(fs(11)) != -1, f'공사 중 표시 {txts[:3]}')
    vm.ops(P[O.FACILITY][2], ov(fs(11))); txts = load()
    check('훈련장 1등급 공사를 취소합니다.^7500 디나르를 돌려받습니다.' in txts, '취소 패널')
    vm.ops(P[O.FACILITY][2], ov(O.CONFIRM_SLOTS[0])); check(vm.g('oso_build_fac') == 0 and vm.g('oso_funds') == 10 ** 6 - 7500, '취소 확인')
    vm.s('oso_fc_sel', idx['school']); txts = load()
    check('선행 조건: 훈련장 2등급 이상 (미충족)' in txts and '선행 조건을 먼저 갖추십시오.' in txts and ov(fs(10)) == -1, '선행 미충족 표시')
    vm.s('oso_fc_sel', idx['admin']); vm.s('oso_lv_admin', 3); txts = load(); check('최대 등급이라 더 지을 수 없습니다.' in txts and '다음: 최대 등급입니다.' in txts, '최대 표시')
    vm.s('oso_fc_sel', idx['barracks']); vm.s('oso_funds', 5); txts = load(); check('기사단 자금이 모자랍니다.' in txts, '자금 부족 표시')
    setup(); vm.s('oso_fc_sel', idx['training']); vm.s('oso_confirm', 0); vm.s('oso_c_training_cost1', 0); txts = load()      # P19 R5
    check('다음 등급 비용 0 디나르, 기간 7일' in txts and '주간 유지비 +400 디나르' in txts and any(t.startswith('다음: 매일 주둔군 훈련 경험치 300') for t in txts)
          and not any(t.startswith('최대 등급이라') or t == '다음: 최대 등급입니다.' for t in txts) and ov(fs(10)) != -1, f'건설비 0 화면 {txts}')
    vm.ops(P[O.FACILITY][2], ov(fs(10))); load(); vm.ops(P[O.FACILITY][2], ov(O.CONFIRM_SLOTS[0])); check(vm.g('oso_build_fac') == idx['training'] and vm.g('oso_funds') == 10 ** 6, '건설비 0 패널 확인 -> 건설')
    for lv_ in (5, 6):
        setup(training=lv_); vm.s('oso_fc_sel', idx['training']); vm.s('oso_confirm', 0); vm.s('oso_c_training_cost5', 0); txts = load()
        check('최대 등급이라 더 지을 수 없습니다.' in txts and '다음: 최대 등급입니다.' in txts and not any('다음 등급 비용' in t for t in txts) and ov(fs(10)) == -1, f'최대 등급 화면 {lv_}')
    setup(); vm.s('oso_fc_sel', idx['barracks']); vm.s('oso_funds', 5); vm.s('oso_confirm', 0); load()
    vm.ops(P[O.FACILITY][2], ov(fs(idx['stable']))); check(vm.g('oso_fc_sel') == idx['stable'], '줄 선택')
    load(); vm.ops(P[O.FACILITY][2], ov(fs(13))); check(vm.g('oso_fc_sel') == idx['armory'], '10번째 줄 선택')
    vm.s('oso_funds', 10 ** 6); txts = load(); check('무기고 - 0등급 미건설' in txts and '다음: 무기와 방어구 상점 (값 2000 이하)' in txts and ov(fs(10)) not in (-1, ov(fs(13))), f'무기고 상세 {txts}'); load(); vm.ops(P[O.FACILITY][2], ov(fs(12))); check(vm.opened[-1:] == [O.HQ], '시설 -> 본부로')
    setup(); vm.run('oso_build_start', idx['training']); vm.overlays.clear(); vm.ops(P[O.HQ][0])
    check('건설: 훈련장 1등급, 완공까지 168시간' in [o[1] for o in vm.overlays.values()], '본부 건설 줄')


# ---------------------------------------------------------------- 3-P6. 주간 정산
def vm_p6_tests(out, cfg):
    print('[3-P6] 해석기: 주간 정산·효과 정지·장부 넘김·정지 중 한도·화면')
    vm = VM(out); T = vm.trp; trp = lambda n: T[n]  # noqa: E731
    P = {}
    for f, w, ops in pa.walk(out):
        if f == 'presentations' and w in (O.HQ, O.FINANCE, O.FACILITY):
            P.setdefault(w, []).append(ops)
    daily_trig = [ops for f, w, ops in pa.walk(out) if f == 'simple_triggers'][-2]
    head = next(ops for f, w, ops in pa.walk(out) if f == 'menus' and w == 'menu_stronghold')
    g_s = [ops for f, w, ops in pa.walk(out) if w == 'menu_stronghold.mno_oso_garrison'][1]
    sh, mp = vm.N['p'].index(O.SH), vm.N['p'].index('p_main_party')
    fac = cfg['facilities']; lim = O.check_config(cfg)
    pk, rec = trp('trp_phoenix_knight'), trp('trp_rav_recruit')
    logkind = lambda j: vm.tslots.get((T[O.STORE], O.LOG_SLOT + 2 + 5 * j))  # noqa: E731
    logamt = lambda j: vm.tslots.get((T[O.STORE], O.LOG_SLOT + 5 + 5 * j))  # noqa: E731

    def setup(funds=10 ** 6, day=13, **lv):
        world(vm, pk); vm.s('oso_version', 1); vm.s('oso_funds', funds); vm.day = day; vm.hours = 24 * day; vm.s('oso_last_day', day)
        for f in O.FACILITIES:
            vm.s(f'oso_lv_{f}', fac[f]['start'])
        for f, x in lv.items():
            vm.s(f'oso_lv_{f}', x)
        vm.members = {sh: {pk: 50}, mp: {}}; vm.companions = {sh: 50, mp: 0}; vm.free = {mp: 1000}; vm.wounded = {}

    def upkeep():
        vm.run('oso_upkeep'); return vm.regs[0]
    # 1. 7의 배수 날에 한 번
    setup(training=2, admin=1); u = upkeep()
    check(u == (500 + 800) * 90 // 100, f'유지비 식(병영 1, 훈련장 2, 행정청 1) {u}')
    vm.s('oso_wk_in', 100); vm.s('oso_wk_wd', 20); vm.s('oso_wk_out', 30)
    vm.day = 14; vm.ops(daily_trig)
    check(vm.g('oso_funds') == 10 ** 6 - u and vm.g('oso_suspended') == 0, f'정산 차감 {vm.g("oso_funds")}')
    check((vm.g('oso_lw_in'), vm.g('oso_lw_wd'), vm.g('oso_lw_out')) == (100, 20, 30 + u) and
          (vm.g('oso_wk_in'), vm.g('oso_wk_wd'), vm.g('oso_wk_out')) == (0, 0, 0), '장부 넘김(유지비는 닫는 주의 지출)')
    check(logkind(0) == O.LOG_KINDS['settle'] and logamt(0) == u and any(f'시설 유지비 {u} 디나르를' in m for m in vm.msgs), '정산 기록·안내')
    vm.ops(daily_trig); check(vm.g('oso_funds') == 10 ** 6 - u, '같은 날 두 번 정산하지 않음')
    vm.day = 20; vm.ops(daily_trig); check(vm.g('oso_funds') == 10 ** 6 - u, '경계 아닌 날은 정산 없음')
    # 2. 여러 주 건너뛰기: 경계 수만큼, 장부는 마지막 주
    setup(day=14); u = upkeep(); vm.day = 35; vm.ops(daily_trig)
    check(vm.g('oso_funds') == 10 ** 6 - 3 * u and vm.g('oso_lw_out') == u and vm.tslots[(T[O.STORE], O.LOG_SLOT)] == 3, '3주 건너뛰면 정산 3번')
    setup(day=10); vm.day = 200; vm.ops(daily_trig)
    want = len([d for d in range(200 - O.DAILY_CATCHUP + 1, 201) if d % 7 == 0])
    check(vm.g('oso_funds') == 10 ** 6 - want * upkeep(), f'따라잡기 30일 안의 경계만({want}번)')
    setup(day=13); vm.s('oso_off', 1); vm.day = 14; vm.ops(daily_trig)
    check(vm.g('oso_funds') == 10 ** 6 and vm.g('oso_last_day') == 14, '꺼져 있으면 정산 없이 날짜만')
    world(vm, pk, days=5); vm.s('oso_version', 1); vm.s('oso_funds', 10 ** 6); vm.s('oso_lv_barracks', 1); vm.s('oso_last_day', 13); vm.day = 14
    vm.ops(daily_trig); check(vm.g('oso_funds') == 10 ** 6, '재건 중 정산 없음')
    # 3. 자금 부족: 차감 없이 정지, 그날부터 효과 0
    setup(funds=100, day=13, training=2, infirmary=2)
    vm.members = {sh: {pk: 50}}; vm.wounded = {(sh, pk): 10}
    vm.day = 16; vm.ops(daily_trig)
    check(vm.g('oso_funds') == 100 and vm.g('oso_suspended') == 1 and logkind(0) == O.LOG_KINDS['suspend'] and logamt(0) == upkeep(),
          '부족: 차감 없음·정지·기록')
    check(any('모자라 다음 정산까지 시설 효과가 멈춥니다' in m for m in vm.msgs), '정지 경고')
    check(vm.xp == [] and vm.wounded[(sh, pk)] == 10, f'정지 중 훈련·의무실 없음(정산한 날 포함) {vm.xp}')
    check(vm.g('oso_lw_out') == 0 and vm.g('oso_wk_out') == 0, '부족해도 장부는 넘김')
    # 정지 중 효과: 학교 0, 쓰는 한도 1등급, 행정청 할인은 그대로(A40)
    setup(barracks=3, admin=2, school=2); u0 = upkeep(); vm.s('oso_suspended', 1)
    check(upkeep() == u0, '정지 중에도 행정청 할인')
    vm.run('oso_garrison_limit'); g = vm.regs[0]; vm.run('oso_barracks_limit')
    check((g, vm.regs[0]) == (lim[0], lim[2]), f'정지 중 쓰는 한도 {g}, 실제 {vm.regs[0]}')
    vm.run('oso_convert_cost', pk); c_s = (vm.regs[2], vm.regs[3]); vm.s('oso_lv_school', 0); vm.s('oso_suspended', 0)
    vm.run('oso_convert_cost', pk); check(c_s == (vm.regs[2], vm.regs[3]), '정지 중 변환 명성 = 학교 0')
    vm.s('oso_lv_school', 2); vm.run('oso_convert_cost', pk); check(c_s != (vm.regs[2], vm.regs[3]), '정상이면 학교 할인(시험 확인)')
    vm.s('oso_suspended', 1); vm.s('oso_pm_row', 1); vm.s('oso_pm_qty', 1)
    vm.members = {mp: {}}; vm.run('oso_convert_plan'); check(vm.regs[34] == cfg['convert']['gem_sergeant'], f'정지 중 보석당 인원 = 학교 0 {vm.regs[34]}')
    vm.s('oso_suspended', 0); vm.run('oso_convert_plan')
    check(vm.regs[34] == cfg['convert']['gem_sergeant'] + 2 * cfg['convert']['school_gem_sergeant'], '정상이면 학교 반영')
    vm.s('oso_pm_row', 0); vm.run('oso_convert_plan')
    check(vm.regs[34] == cfg['convert']['gem_knight'] + 2 * cfg['convert']['school_gem_knight'], '기사 줄 학교 반영')
    # 모집: 정지 중 400 넘은 주둔군이면 주둔군 모집 0
    setup(barracks=3); vm.members = {sh: {pk: 500}, mp: {}}; vm.companions = {sh: 500, mp: 0}; vm.s('oso_suspended', 1)
    vm.s('oso_rc_dest', 1); vm.run('oso_recruit_calc'); check(vm.regs[13] == 0 and vm.regs[14] == 0, '정지 중 주둔군 모집 막힘')
    vm.s('oso_suspended', 0); vm.run('oso_recruit_calc'); check(vm.regs[13] == lim[2] - 500, '정상이면 실제 한도까지')
    # 4. 해제: 입금만으로는 아니고, 다음 정산에서 내면
    setup(funds=0, day=13); vm.day = 14; vm.ops(daily_trig); check(vm.g('oso_suspended') == 1, '정지')
    vm.gold = 10 ** 5; vm.run('oso_deposit', 10 ** 5); vm.day = 15; vm.ops(daily_trig); check(vm.g('oso_suspended') == 1, '입금만으로 해제 안 됨')
    u = upkeep(); vm.msgs = []; vm.day = 21; vm.ops(daily_trig)
    check(vm.g('oso_suspended') == 0 and vm.g('oso_funds') == 10 ** 5 - u and '시설 효과가 다시 켜졌습니다.' in vm.msgs, '다음 정산에서 해제')
    vm.msgs = []; vm.day = 28; vm.ops(daily_trig); check('시설 효과가 다시 켜졌습니다.' not in vm.msgs, '정상 정산엔 해제 안내 없음')

    # 5. 정지 중 한도 초과 반환(A39)
    def gsetup(n, pre=None, susp=1):
        setup(barracks=3); vm.members = {sh: {pk: 50, rec: n - 50}, mp: {}}; vm.companions = {sh: n, mp: 0}; vm.s('oso_suspended', susp)
        if pre is not None:
            vm.tslots[(T[O.STORE], O.PRE_EXCHANGE_SLOT)] = pre + 1
    gsetup(700); vm.run('oso_enforce_limit'); check(vm.members[mp] == {}, '정지만으로는 돌려보내지 않음(교환 화면 기록 없음)')
    gsetup(750, pre=700); vm.run('oso_enforce_limit')
    check(vm.members[mp] == {rec: 50} and vm.companions[sh] == 700 and any('정지 중이라 주둔군을 700명보다' in m for m in vm.msgs),
          f'교환 화면으로 늘어난 몫만 반환 {vm.members[mp]}')
    check(vm.tslots[(T[O.STORE], O.PRE_EXCHANGE_SLOT)] == 0, '반환 뒤 기록 비움')
    gsetup(450, pre=300); vm.run('oso_enforce_limit'); check(vm.members[mp] == {rec: 50}, '연 때 400보다 적었으면 400까지')
    gsetup(390, pre=300); vm.run('oso_enforce_limit'); check(vm.members[mp] == {}, '400 안이면 반환 없음')
    gsetup(850, pre=840); vm.run('oso_enforce_limit'); check(vm.members[mp] == {rec: 50}, '실제 등급 한도(800)를 넘지 않음')
    gsetup(750, pre=700, susp=0); vm.run('oso_enforce_limit'); check(vm.members[mp] == {}, '정상이면 실제 한도 800')
    # 교환 화면을 여는 두 곳이 인원을 기록
    gsetup(620); vm.ops(g_s); check(vm.tslots[(T[O.STORE], O.PRE_EXCHANGE_SLOT)] == 621 and vm.screen == ('exchange', 1), '선택지: 연 때 인원 기록')
    gsetup(620); vm.tslots[(T[O.STORE], O.EXCHANGE_REQ_SLOT)] = 1; vm.ops(head)
    check(vm.tslots[(T[O.STORE], O.PRE_EXCHANGE_SLOT)] == 621 and vm.screen == ('exchange', 1), '주둔군 화면 요청: 연 때 인원 기록')

    # 6. 화면
    def load(name):
        vm.overlays.clear(); vm.next_ov = 0; vm.ops(P[name][0])
        return [o[1] for o in vm.overlays.values() if o[1]]
    setup(day=16); u = upkeep(); txts = load(O.FINANCE)
    check(f'예상 주간 시설 유지비 {u} 디나르 (7일마다 정산, 다음 정산까지 5일)' in txts and '시설 상태: 정상' in txts, f'재정 화면 {txts}')
    vm.day = 21; txts = load(O.FINANCE); check(any('다음 정산까지 7일' in t for t in txts), '정산 날엔 7일')
    vm.s('oso_suspended', 1); txts = load(O.FINANCE); check('시설 상태: 유지비 부족으로 효과 정지 (다음 정산에서 내면 해제)' in txts, '재정 화면 정지')
    txts = load(O.FACILITY); check('유지비 부족: 시설 효과 정지 중' in txts, '시설 화면 정지 표시')
    txts = load(O.HQ); check('시설 상태: 유지비 부족으로 효과 정지' in txts, '본부 정지 표시')
    vm.s('oso_suspended', 0); txts = load(O.FACILITY); check('유지비 부족: 시설 효과 정지 중' not in txts, '정상이면 시설 화면 표시 없음')


# ---------------------------------------------------------------- 3-P7. 훈련·자동 승급·창고·상점
def vm_p7_tests(out, cfg):
    print('[3-P7] 해석기: 훈련 대상·자동 승급·창고·마구간·보급창고·화면')
    vm = VM(out); T = vm.trp; trp = lambda n: T[n]  # noqa: E731
    P = {}
    for f, w, ops in pa.walk(out):
        if f == 'presentations' and w in (O.HQ, O.TRAINING, O.STORAGE):
            P.setdefault(w, []).append(ops)
    daily_trig = [ops for f, w, ops in pa.walk(out) if f == 'simple_triggers'][-2]
    head = next(ops for f, w, ops in pa.walk(out) if f == 'menus' and w == 'menu_stronghold')
    sh, mp, tp = vm.N['p'].index(O.SH), vm.N['p'].index('p_main_party'), vm.N['p'].index(O.TEMP_PARTY)
    fac = cfg['facilities']; ap = cfg['auto_promote']; xpl = fac['training']['xp_per_level']
    ov = lambda slot: vm.tslots[(T[O.STORE], slot)]  # noqa: E731
    dk = trp('trp_dragon_knight')
    import uis_patch as U
    UT = T[U.T]

    def setup(funds=10 ** 6, day=10, **lv):
        world(vm, dk); vm.s('oso_version', 2); vm.s('oso_funds', funds); vm.day = day; vm.hours = 24 * day; vm.s('oso_last_day', day)
        for f in O.FACILITIES:
            vm.s(f'oso_lv_{f}', fac[f]['start'])
        for f, x in lv.items():
            vm.s(f'oso_lv_{f}', x)
        vm.s('oso_ap_day', ap['per_day']); vm.s('oso_ap_cap', ap['cost_cap'])
        vm.members = {sh: {}, mp: {}, tp: {}}; vm.companions = {sh: 0, mp: 0, tp: 0}; vm.free = {mp: 1000}; vm.wounded = {}
    # 1. 초기화 2: 새 세이브·P1~P6 세이브
    vm.reset(); vm.run('oso_init')
    check((vm.g('oso_version'), vm.g('oso_ap_on'), vm.g('oso_ap_day'), vm.g('oso_ap_cap'), vm.g('oso_lv_barracks')) == (O.VERSION, ap['default_on'], ap['per_day'], ap['cost_cap'], 1),
          '새 세이브 초기화 2')
    vm.reset(); vm.s('oso_version', 1); vm.s('oso_funds', 777); vm.s('oso_lv_barracks', 3); vm.run('oso_init')
    check((vm.g('oso_version'), vm.g('oso_ap_day'), vm.g('oso_funds'), vm.g('oso_lv_barracks')) == (O.VERSION, ap['per_day'], 777, 3), '버전 1 세이브는 자동 승급 기본값만')
    ar = cfg['auto_recruit']; arv = lambda: tuple(vm.g(f'oso_ar_{k}') for k in ('on', 'target', 'day', 'min'))  # noqa: E731
    vm.reset(); vm.s('oso_version', 2); vm.s('oso_ap_day', 3); vm.run('oso_init')
    check(arv() == (0, ar['target'], ar['per_day'], ar['min_funds']) and vm.g('oso_ap_day') == 3 and vm.g('oso_version') == O.VERSION, '버전 2(P14) 세이브는 자동 보충 기본값만, 꺼짐')
    vm.s('oso_ar_day', 4); vm.s('oso_ar_on', 1); vm.run('oso_init'); check(arv() == (1, ar['target'], 4, ar['min_funds']), '버전 3이면 자동 보충 값 그대로')
    vm.s('oso_ap_day', 3); vm.run('oso_init'); check(vm.g('oso_ap_day') == 3, '버전 2면 그대로')
    # 2. 훈련 대상(A42)
    inf, cav, arc = trp('trp_rav_recruit'), trp('trp_rav_knight'), trp('trp_mercenary_armcrossbow')
    cls = {inf: 0, cav: 2, arc: 1}
    hero = next(i for i in sorted(vm.level) if vm.flags.get(i, 0) & 16 and i > 5)
    for target, keep_ in ((0, {inf, cav, arc, hero}), (1, {inf, hero}), (2, {cav, hero}), (3, {arc, hero})):
        setup(training=2); vm.cls = dict(cls); g = {inf: 20, cav: 10, arc: 15, hero: 1}
        vm.members[sh] = dict(g); vm.companions[sh] = 46; vm.wounded = {(sh, inf): 4, (sh, cav): 2}
        vm.s('oso_train_target', target); vm.run('oso_train')
        check(vm.xp == [(sh, 2 * xpl, 0)] and set(vm.xp_members[0]) == keep_, f'훈련 대상 {target}: 훈련 때 주둔군 {set(vm.xp_members[0])}')
        check(vm.members[sh] == g and vm.wounded.get((sh, inf), 0) == 4 and vm.wounded.get((sh, cav), 0) == 2 and not vm.members.get(tp),
              f'훈련 대상 {target}: 뒤에 원래대로(부상 수 포함) {vm.members[sh]}')
    setup(training=1); vm.cls = dict(cls); vm.members[sh] = {cav: 5}; vm.s('oso_train_target', 2)
    vm.day = 12; vm.ops(daily_trig); check(len(vm.xp) == 2 and vm.xp[0][1] == xpl, '매일 처리가 훈련 대상을 씀(2일)')
    # P19 R23 (TR-4) 대상이 아닌 병종의 부상 1명도 뺐다 넣은 뒤 그대로
    for first in (True, False):
        setup(training=2); vm.wounded_first = first; vm.cls = dict(cls); g = {inf: 20, cav: 1, arc: 15}; vm.members[sh] = dict(g); vm.wounded = {(sh, inf): 1, (sh, cav): 1, (sh, arc): 1}; vm.s('oso_train_target', 1); vm.run('oso_train')
        check(set(vm.xp_members[0]) == {inf} and vm.members[sh] == g and [vm.wounded.get((sh, t), 0) for t in (inf, cav, arc)] == [1, 1, 1], f'R23 훈련에서 빠진 병종의 부상 1명 {vm.wounded}')
    # 2-2. 최소 레벨(A69)과 훈련비(A68)
    lo, hi = sorted((inf, arc), key=lambda t: vm.level[t]); assert vm.level[lo] < vm.level[hi]
    for target, minlv, want in ((0, vm.level[hi], {hi, cav, hero} if vm.level[cav] >= vm.level[hi] else {hi, hero}), (3, vm.level[arc] + 1, {hero}), (3, vm.level[arc], {arc, hero}), (0, 0, {inf, cav, arc, hero})):
        setup(training=2); vm.cls = dict(cls); g = {inf: 20, cav: 10, arc: 15, hero: 1}; vm.members[sh] = dict(g); vm.wounded = {(sh, inf): 4, (sh, cav): 2}
        vm.s('oso_train_target', target); vm.s('oso_train_minlv', minlv); vm.run('oso_train')
        check(set(vm.xp_members[0]) == want and vm.members[sh] == g and vm.wounded[(sh, inf)] == 4 and not vm.members.get(tp), f'최소 레벨 {target},{minlv}: {set(vm.xp_members[0])} != {want}')
    setup(training=2, funds=100); vm.cls = dict(cls); vm.members[sh] = {inf: 250, cav: 10, hero: 1}; vm.wounded = {(sh, inf): 9}; vm.s('oso_train_target', 1); vm.s('oso_c_training_fee', 20)
    vm.run('oso_train_cost'); check((vm.regs[0], vm.regs[1]) == (49, 241), f'훈련비 241명 x 20/100 올림 = 49 ({vm.regs[0]}, {vm.regs[1]})')
    vm.run('oso_train'); check(len(vm.xp) == 1 and vm.g('oso_funds') == 51 and vm.g('oso_wk_out') == 49, '훈련비 차감·장부'); vm.run('oso_train')
    vm.run('oso_train'); check(len(vm.xp) == 2 and vm.g('oso_funds') == 2 and any('훈련비 49 디나르가 모자라' in m for m in vm.msgs), '모자라면 차감도 훈련도 없음')
    vm.ops(P[O.TRAINING][0]); check('오늘 훈련 대상 241명, 훈련비 49 디나르 (기사단 자금)' in [o[1] for o in vm.overlays.values()], '훈련 화면 훈련비')
    vm.ops(P[O.TRAINING][2], ov(O.TR_UI + 10), 99); check(vm.g('oso_train_minlv') == 63, '최소 레벨 숫자 상자(자름)'); check('오늘 훈련 대상 0명, 훈련비 0 디나르 (기사단 자금)' in [o[1] for o in vm.overlays.values()], '최소 레벨을 바꾸면 훈련비 줄 갱신')
    setup(training=2, funds=0); vm.members[sh] = {inf: 250}; vm.run('oso_train'); check(len(vm.xp) == 1 and vm.g('oso_funds') == 0, '기본 0이면 무료')
    # 3. 자동 승급(A45): 원본 계열 단계 표에서 낮은 레벨부터, 하루 한 단계
    vm.run('oso_lines', dk); n = vm.tslots[(T[O.STORE], O.LINE_SLOT)]
    edges = [(vm.tslots[(T[O.STORE], O.LINE_SLOT + 1 + 2 * j)], vm.tslots[(T[O.STORE], O.LINE_SLOT + 2 + 2 * j)]) for j in range(n)]
    lowf, lowt = edges[-1]; midf = next(f_ for f_, t_ in edges if f_ == lowt) if any(f_ == lowt for f_, _ in edges) else None
    def cost(t):
        vm.run('oso_upgrade_cost', t); return vm.regs[0]
    def asetup(g, wounded=None, **kw):
        setup(school=3, **kw); vm.s('oso_ap_on', 1); vm.members[sh] = dict(g); vm.companions[sh] = sum(g.values())
        vm.wounded = {(sh, k): w for k, w in (wounded or {}).items()}
    c_low = cost(lowf)
    asetup({lowf: 30}, {lowf: 5}); vm.run('oso_auto_promote')
    want = min(ap['per_day'], 25, ap['cost_cap'] // c_low)
    check(vm.members[sh].get(lowt, 0) == want and vm.g('oso_funds') == 10 ** 6 - want * c_low and vm.g('oso_wk_out') == want * c_low,
          f'자동 승급 하루 한도·비용 상한 {vm.members[sh]} (기대 {want})')
    check(vm.wounded.get((sh, lowf), 0) == 5 and any('자동 승급: 주둔군' in m for m in vm.msgs), '부상자 제외·안내')
    if midf:
        c_mid = cost(midf)
        asetup({lowf: 3, midf: 2}); vm.s('oso_ap_cap', 10 ** 6); vm.run('oso_auto_promote')
        mt = next(t_ for f_, t_ in edges if f_ == midf)
        check(vm.members[sh].get(midf) == 3 and vm.members[sh].get(mt) == 2 and lowf not in vm.members[sh], f'하루 한 단계(두 단계 안 오름) {vm.members[sh]}')
        asetup({lowf: 10, midf: 10}); vm.s('oso_ap_cap', 10 ** 6); vm.s('oso_ap_day', 12); vm.run('oso_auto_promote')
        check(vm.members[sh].get(lowt, 0) - 0 >= 10 and vm.members[sh].get(midf) == 10 + 10 - 2, f'낮은 레벨부터(한도 12: 아래 10, 위 2) {vm.members[sh]}')
        asetup({lowf: 10}); vm.s('oso_ap_excl', lowf); vm.run('oso_auto_promote'); check(vm.members[sh] == {lowf: 10}, '제외 병종')
        asetup({lowf: 10}); vm.s('oso_ap_maxlv', vm.level[lowt] - 1); vm.run('oso_auto_promote'); check(vm.members[sh] == {lowf: 10}, '최대 레벨 넘는 결과 제외')
        asetup({lowf: 10}); vm.s('oso_ap_maxlv', vm.level[lowt]); vm.run('oso_auto_promote'); check(vm.members[sh].get(lowt) == 10, '최대 레벨 이하면 승급')
    # 분기(한 아래 병종에 위 병종 둘): 2026-11-28 19개 기사단 원본 계열에는 없어 표를 직접 넣고 확인(oso_lines를 잠시 비움)
    saved = vm.scripts['oso_lines']; vm.scripts['oso_lines'] = []
    b1, b2 = trp('trp_rav_militia'), trp('trp_rav_footman')
    asetup({lowf: 7}); vm.s('oso_ap_cap', 10 ** 6)
    for j, (f_, t_) in enumerate([(lowf, b1), (lowf, b2)]):
        vm.tslots[(T[O.STORE], O.LINE_SLOT + 1 + 2 * j)] = f_; vm.tslots[(T[O.STORE], O.LINE_SLOT + 2 + 2 * j)] = t_
    vm.tslots[(T[O.STORE], O.LINE_SLOT)] = 2; vm.run('oso_auto_promote'); vm.scripts['oso_lines'] = saved
    check(vm.members[sh].get(b1, 0) + vm.members[sh].get(b2, 0) == 7 and lowf not in vm.members[sh], f'분기 병종은 합쳐 7명만 {vm.members[sh]}')
    for name, kw in (('꺼짐', dict(on=0)), ('학교 2', dict(school=2)), ('정지', dict(susp=1)), ('자금 0', dict(funds=0))):
        asetup({lowf: 10}, funds=kw.get('funds', 10 ** 6)); vm.s('oso_ap_on', kw.get('on', 1)); vm.s('oso_suspended', kw.get('susp', 0))
        if 'school' in kw:
            vm.s('oso_lv_school', kw['school'])
        vm.run('oso_auto_promote'); check(vm.members[sh] == {lowf: 10}, f'자동 승급 없음: {name}')
    asetup({lowf: 10}); vm.s('oso_ap_cap', 10 ** 6); vm.day = 11; vm.ops(daily_trig)
    check(vm.members[sh].get(lowt) == 10, '매일 처리에서 자동 승급(하루 한 단계)')
    vm.day = 12; vm.ops(daily_trig); check(lowt not in vm.members[sh] or midf is None, '다음 날 다음 단계')
    # 4. 상점 열기
    idx = {f: i + 1 for i, f in enumerate(O.FACILITIES)}
    for f, lock in (('stable', U.LOCK_HORSE), ('supply', U.LOCK_FOOD)):
        setup(); vm.run('oso_open_shop', idx[f]); check(vm.regs[0] == 1 and not vm.opened, f'{f} 0등급: 안 열림')
        setup(**{f: 1}); vm.s('oso_suspended', 1); vm.run('oso_open_shop', idx[f]); check(vm.regs[0] == 2 and not vm.opened, f'{f} 정지: 닫힘')
        setup(**{f: 1}); vm.tslots[(UT, U.SLOT['page'])] = 4; vm.run('oso_open_shop', idx[f])
        check(vm.regs[0] == 0 and vm.opened == [U.PRSNT] and vm.tslots[(UT, U.SLOT['lock'])] == lock and vm.tslots[(UT, U.SLOT['disc'])] == 0
              and vm.tslots[(UT, U.SLOT['page'])] == 0, f'{f} 1등급: 고정 {lock}, 할인 0')
        setup(**{f: 2}); vm.run('oso_open_shop', idx[f]); check(vm.tslots[(UT, U.SLOT['disc'])] == fac[f]['discount_pct_l2'], f'{f} 2등급 할인')
    # 5. 본부 버튼
    def hq(key):
        vm.overlays.clear(); vm.next_ov = 0; vm.opened = []; hq_cat(vm, [k for k, _ in O.FEATURES].index(key)); vm.ops(P[O.HQ][0])
        vm.ops(P[O.HQ][2], vm.tslots[(T[O.STORE], O.UI_SLOT + [k for k, _ in O.FEATURES].index(key))])
        return vm.overlays[vm.tslots[(T[O.STORE], O.UI_SLOT + 20)]][1]
    setup(); st = hq('stable'); check(st == '마구간: 1등급 이상이어야 열립니다 (시설에서 건설).' and not vm.opened, f'본부 마구간 0등급 {st}')
    setup(supply=1); vm.s('oso_suspended', 1); st = hq('supply'); check(st == '보급창고: 유지비 부족으로 닫혀 있습니다.', f'본부 보급 정지 {st}')
    setup(stable=2); hq('stable'); check(vm.opened == [U.PRSNT], '본부 마구간 → 상점')
    setup(); hq('training'); check(vm.opened == [O.TRAINING], '본부 훈련 → 훈련 화면')
    setup(); hq('storage'); check(vm.opened == [O.STORAGE], '본부 창고 → 창고 화면')
    # 6. 훈련 화면
    def load(name):
        vm.overlays.clear(); vm.next_ov = 0; vm.opened = []; vm.ops(P[name][0])
        return [o[1] for o in vm.overlays.values() if o[1]]
    trs = lambda k: O.TR_UI + k  # noqa: E731
    setup(); txts = load(O.TRAINING)
    check('훈련장이 없습니다 (시설에서 건설).' in txts and '자동 승급: 기사단 학교 3등급에서 열림 (현재 0등급)' in txts and ov(trs(4)) == -1, f'훈련 화면(없음) {txts}')
    setup(training=3, school=3); vm.s('oso_suspended', 1); txts = load(O.TRAINING)
    check(f'훈련장 3등급: 매일 대상 병종에 훈련 경험치 {3 * xpl} (승급까지)' in txts and '유지비 부족으로 훈련과 자동 승급이 멈춰 있습니다.' in txts
          and '끔 (누르면 켬)' in txts and '제외 병종: 없음' in txts, f'훈련 화면(학교 3) {txts}')
    vm.ops(P[O.TRAINING][2], ov(trs(2))); check(vm.g('oso_train_target') == 2 and vm.opened[-1:] == [O.TRAINING], '훈련 대상 기병')
    load(O.TRAINING); vm.ops(P[O.TRAINING][2], ov(trs(4))); check(vm.g('oso_ap_on') == 1, '자동 승급 켬')
    load(O.TRAINING); vm.ops(P[O.TRAINING][2], ov(trs(5)), 7); check(vm.g('oso_ap_day') == 7, '하루 최대 인원 입력')
    vm.ops(P[O.TRAINING][2], ov(trs(6)), 1234); check(vm.g('oso_ap_cap') == 1234, '비용 상한 입력')
    vm.ops(P[O.TRAINING][2], ov(trs(7)), 30); check(vm.g('oso_ap_maxlv') == 30, '최대 레벨 입력')
    froms = []
    for f_, _ in edges:
        if f_ not in froms:
            froms.append(f_)
    seen = []
    for _ in range(len(froms) + 1):
        load(O.TRAINING); vm.ops(P[O.TRAINING][2], ov(trs(8))); seen.append(vm.g('oso_ap_excl'))
    check(seen == froms + [0], f'제외 병종 차례로 바꾸기 {seen} != {froms + [0]}')
    load(O.TRAINING); vm.ops(P[O.TRAINING][2], ov(trs(9))); check(vm.opened[-1:] == [O.HQ], '훈련 → 본부로')
    # 7. 창고 화면·열기
    sts = lambda k: O.ST_UI + k  # noqa: E731
    setup(); txts = load(O.STORAGE); check('창고가 없습니다 (시설에서 건설).' in txts and ov(sts(1)) == -1, '창고 0등급')
    setup(storage=2); vm.s('oso_suspended', 1); vm.inv_free = {T[O.STORES[0]]: 90, T[O.STORES[1]]: 96}; txts = load(O.STORAGE)
    check('창고 1쪽: 빈칸 90 / 96' in txts and '창고 2쪽: 빈칸 96 / 96' in txts and ov(sts(3)) == -1 and ov(sts(2)) != -1, f'창고 2등급(정지 중에도) {txts}')
    vm.ops(P[O.STORAGE][2], ov(sts(2)))
    check(vm.closed and vm.jumped[-1:] == [O.MENU] and vm.tslots[(T[O.STORE], O.LOOT_REQ_SLOT)] == 2, '열기: 요청 + 메뉴로')
    vm.screen = None; vm.ops(head)
    check(vm.screen == ('loot', T[O.STORES[1]]) and vm.tslots[(T[O.STORE], O.LOOT_REQ_SLOT)] == 0, '메뉴 머리가 창고 2쪽 전리품 화면')
    vm.screen = None; vm.ops(head); check(vm.screen is None, '요청 없으면 안 엶')
    load(O.STORAGE); vm.ops(P[O.STORAGE][2], ov(sts(15))); check(vm.opened[-1:] == [O.HQ], '창고 → 본부로')


# ---------------------------------------------------------------- 3-P8. 순찰대
def vm_p8_tests(out, cfg):
    print('[3-P8] 해석기: 순찰대 목록·귀환·해산·도착·화면')
    vm = VM(out); T = vm.trp; trp = lambda n: T[n]  # noqa: E731
    P = {}
    for f, w, ops in pa.walk(out):
        if f == 'presentations' and w in (O.HQ, O.PATROL):
            P.setdefault(w, []).append(ops)
    daily_trig = [ops for f, w, ops in pa.walk(out) if f == 'simple_triggers'][-2]
    sh = vm.N['p'].index(O.SH); town = vm.N['p'].index('p_town_1')
    ptid = vm.N['pt'].index(O.PATROL_PT); other = vm.N['pt'].index('pt_militia') if 'pt_militia' in vm.N['pt'] else ptid + 1
    ov = lambda slot: vm.tslots[(T[O.STORE], slot)]  # noqa: E731
    pts = lambda k: O.PT_UI + k  # noqa: E731
    pk, rec, bandit = trp('trp_phoenix_knight'), trp('trp_rav_recruit'), trp('trp_looter') if 'trp_looter' in T else trp('trp_rav_militia')
    base = len(vm.N['p'])

    def setup(patrols=((20, {bandit: 5}, 3, 5),), extra_other=True):
        world(vm, pk); vm.s('oso_version', 2); vm.day = 10; vm.s('oso_last_day', 10)
        vm.parties = {sh: dict(pt=-1, slots={}, pris={}), town: dict(pt=-1, slots={}, pris={})}
        if extra_other:
            vm.parties[base + 50] = dict(pt=other, slots={O.PATROL_TARGET_SLOT: town}, pris={}, beh=3)
        ids = []
        for k, (men, pris, beh, dist) in enumerate(patrols):
            pid = base + k
            vm.parties[pid] = dict(pt=ptid, slots={O.PATROL_TARGET_SLOT: town}, pris=dict(pris), beh=beh, obj=town, dist=dist)
            vm.companions[pid] = men; ids.append(pid)
        return ids
    # 1. 목록: 순찰대 틀만, 최대 3개
    ids = setup([(10, {}, 3, 9), (12, {}, 3, 9), (14, {}, 3, 9), (16, {}, 3, 9)]); vm.run('oso_patrol_list')
    check(vm.regs[0] == cfg['patrol_max'] and [vm.tslots[(T[O.STORE], O.PATROL_LIST_SLOT + k)] for k in range(3)] == ids[:3], '목록: 순찰대만, 최대 3개')
    ids = setup(); vm.parties[ids[0]]['active'] = False; vm.run('oso_patrol_list'); check(vm.regs[0] == 0, '없어진 순찰대 제외')
    # 2. 귀환: 원본 트리거에서 빠지고 요새로
    ids = setup(); vm.run('oso_patrol_return', ids[0]); pa_ = vm.parties[ids[0]]
    check(pa_['slots'][O.PATROL_TARGET_SLOT] == 0 and pa_['beh'] == O.AI_TRAVEL_TO_PARTY and pa_['obj'] == sh and any('요새로 귀환합니다' in m for m in vm.msgs)
          and vm.tslots[(T[O.STORE], O.LOG_SLOT + 2)] == O.LOG_KINDS['patrol_return'], '귀환 명령')
    vm.msgs = []; vm.run('oso_patrol_return', ids[0]); check(not vm.msgs, '이미 귀환 중이면 무변경')
    # 3. 해산: 포로는 요새로, 병력 제거
    ids = setup([(20, {bandit: 5, rec: 2}, 3, 30)]); vm.parties[sh]['pris'] = {bandit: 1}; vm.run('oso_patrol_disband', ids[0])
    check(vm.parties[sh]['pris'] == {bandit: 6, rec: 2} and vm.removed == [ids[0]] and not vm.parties[ids[0]]['pris']
          and any('포로 7명을 요새로' in m for m in vm.msgs), f'해산 {vm.parties[sh]["pris"]}')
    check(vm.tslots[(T[O.STORE], O.LOG_SLOT + 2)] == O.LOG_KINDS['patrol_disband'] and vm.tslots[(T[O.STORE], O.LOG_SLOT + 4)] == 20
          and vm.tslots[(T[O.STORE], O.LOG_SLOT + 5)] == 7, '해산 기록(병력 20, 포로 7)')
    # 4. 도착 확인: 귀환 중이고 요새 가까이면 해산, 아니면 그대로
    ids = setup([(10, {bandit: 3}, 1, 1), (10, {}, 1, 1), (10, {}, 1, 40)])
    vm.parties[ids[0]]['slots'][O.PATROL_TARGET_SLOT] = 0; vm.parties[ids[2]]['slots'][O.PATROL_TARGET_SLOT] = 0
    vm.run('oso_patrol_check')
    check(vm.removed == [ids[0]] and vm.parties[sh]['pris'] == {bandit: 3}, f'도착: 귀환 중·가까움만 해산 {vm.removed}')
    ids = setup([(10, {}, 1, 1)]); vm.parties[ids[0]]['slots'][O.PATROL_TARGET_SLOT] = 0; vm.day = 11; vm.ops(daily_trig)
    check(vm.removed == [ids[0]], '매일 처리에서 도착 확인')
    ids = setup([(10, {}, 1, 1)]); vm.parties[ids[0]]['slots'][O.PATROL_TARGET_SLOT] = 0; vm.s('oso_off', 1); vm.day = 11; vm.ops(daily_trig)
    check(vm.removed == [], '꺼져 있으면 도착 처리 없음')
    # 5. 화면
    def load():
        vm.overlays.clear(); vm.next_ov = 0; vm.opened = []; vm.ops(P[O.PATROL][0])
        return [o[1] for o in vm.overlays.values() if o[1]]
    setup(patrols=()); hq_cat(vm, 9); vm.ops(P[O.HQ][0]); vm.ops(P[O.HQ][2], vm.tslots[(T[O.STORE], O.UI_SLOT + 9)]); check(vm.opened[-1:] == [O.PATROL], '본부 순찰대 버튼')
    setup(patrols=()); txts = load(); check('순찰 중인 관리인 순찰대가 없습니다.' in txts and '관리인 순찰대 0/3개 (새 순찰대는 요새 관리인과 대화해 만듭니다)' in txts, f'순찰대 없음 {txts}')
    ids = setup([(20, {bandit: 5}, 3, 9), (15, {}, 1, 9)]); vm.parties[ids[1]]['slots'][O.PATROL_TARGET_SLOT] = 0; txts = load()
    nm0, nm1, tn = f'party{ids[0]}' if ids[0] >= base else '', f'party{ids[1]}', vm.N['p'][town]
    check(f'party{ids[0]}: 병력 20명, 포로 5명' in txts and f'{tn} 주변 순찰 중' in txts and f'{nm1}: 병력 15명, 포로 0명' in txts and '요새로 귀환 중 (도착하면 해산)' in txts      # 2줄 카드(OSO_21)
          and '관리인 순찰대 2/3개 (새 순찰대는 요새 관리인과 대화해 만듭니다)' in txts, f'순찰대 줄 {txts}')
    check(ov(pts(1)) != -1 and ov(pts(2)) == -1 and ov(pts(4)) != -1 and ov(pts(5)) != -1, '귀환 버튼은 귀환 중이 아닐 때만')
    check(vm.ovcol.get(ov(pts(1))) == DANGER and vm.ovcol.get(ov(pts(4))) == DANGER, f'DSN-33 귀환·해산 버튼은 위험 버튼 색(붉은 글자) {vm.ovcol.get(ov(pts(1)))} {vm.ovcol.get(ov(pts(4)))}')
    # 수정 지시서 7 DSN-44: 귀환 버튼 왼쪽 아이콘도 해산 아이콘과 같은 붉은색
    ic44 = {n_: sorted({c_ for m_, _x, _y, c_ in icons(vm) if m_ == n_}, key=str) for n_ in ('home', 'remove')}
    check(ic44 == {'home': [ICON_RED], 'remove': [ICON_RED]}, f'DSN-44 귀환·해산 아이콘 색 {ic44}')
    vm.parties[ids[0]]['beh'] = 1; txts = load(); check(f'{tn}에 포로 인계하러 이동 중' in txts, '포로 인계 이동 상태')
    vm.ops(P[O.PATROL][2], ov(pts(1))); check(vm.g('oso_confirm') == 16 and vm.parties[ids[0]]['slots'][O.PATROL_TARGET_SLOT] != 0, '귀환 → 확인 패널(OSO_21)')
    load(); vm.ops(P[O.PATROL][2], ov(O.CONFIRM_SLOTS[0])); check(vm.parties[ids[0]]['slots'][O.PATROL_TARGET_SLOT] == 0 and vm.g('oso_confirm') == 0 and vm.opened[-1:] == [O.PATROL], '귀환 확인')
    load(); vm.ops(P[O.PATROL][2], ov(pts(4))); check(vm.g('oso_confirm') == 9 and vm.tslots[(T[O.STORE], O.PATROL_SEL_SLOT)] == ids[0] and not vm.removed, '해산 → 확인 패널')
    txts = load(); check(f'party{ids[0]}: 해산합니다.^병력 20명은 사라지고 포로 5명은 요새로 넘어갑니다.' in txts and ov(pts(4)) == -1, f'해산 패널 {txts}')
    vm.ops(P[O.PATROL][2], ov(O.CONFIRM_SLOTS[1])); check(vm.g('oso_confirm') == 0 and not vm.removed, '패널 취소')
    load(); vm.ops(P[O.PATROL][2], ov(pts(4))); load(); vm.ops(P[O.PATROL][2], ov(O.CONFIRM_SLOTS[0]))
    check(vm.removed == [ids[0]] and vm.parties[sh]['pris'].get(bandit) == 5 and vm.g('oso_confirm') == 0, '패널 확인 → 해산')
    load(); vm.ops(P[O.PATROL][2], ov(pts(10))); check(vm.opened[-1:] == [O.HQ], '순찰대 → 본부로')


# ---------------------------------------------------------------- 3-P10. 수치 설정
def vm_p10_tests(out, cfg):
    print('[3-P10] 해석기: 수치 설정(변수·공용 파일·설정 화면·효과 반영), 창고 10쪽')
    vm = VM(out); T = vm.trp; trp = lambda n: T[n]  # noqa: E731
    P_, rc = O.make_params(cfg)
    keys = [k for k, *_ in P_]
    P = {}
    for f, w, ops in pa.walk(out):
        if f == 'presentations' and w in (O.SETTINGS, O.CONFIG, O.STORAGE):
            P.setdefault(w, []).append(ops)
    head = next(ops for f, w, ops in pa.walk(out) if f == 'menus' and w == 'menu_stronghold')
    ov = lambda slot: vm.tslots[(T[O.STORE], slot)]  # noqa: E731
    cs = lambda k: O.CFG_UI + k  # noqa: E731
    sh = vm.N['p'].index(O.SH)
    # 1. 설정 사본: 구조 값 말고는 숫자가 남지 않음, 키가 겹치지 않음, 기본값 = oso.json
    structural = {'version', 'start', 'max', 'log_size', 'patrol_max'}
    left = []

    def walk(o, path):
        if isinstance(o, dict):
            for k, v in o.items():
                if not k.startswith('_'):
                    walk(v, path + [k])
        elif isinstance(o, int) and path[-1] not in structural:
            left.append('.'.join(path))
    walk(rc, [])
    check(not left, f'설정 사본에 숫자가 남음: {left}')
    check(len(keys) == len(set(keys)) and len(keys) >= 80, f'설정 키 {len(keys)}개 중복 없음')
    vm.reset(); check(all(vm.g(f'oso_c_{k}') == d for k, d, *_ in P_), '기본값 = oso.json')
    # 2. 공용 파일 읽기: 없음 → 기본값, 있는 키는 범위로 자름, 없는 키는 기본값
    vm.reset(); vm.files = {}; [vm.s(f'oso_c_{k}', -5) for k in keys]; vm.run('oso_cfg_load')
    check(all(vm.g(f'oso_c_{k}') == d for k, d, *_ in P_), '파일 없으면 기본값')
    # 엔진이 빠른 문자열의 _를 공백으로 바꿔 파일 키에는 공백
    vm.files = {'osoconfig': {'barracks limit2': 700, 'training xp': 10 ** 9, 'refund': -3}}; vm.reset(); vm.run('oso_cfg_load')
    hi_xp = next(hi for k, d, lo, hi, *_ in P_ if k == 'training_xp')
    check((vm.g('oso_c_barracks_limit2'), vm.g('oso_c_training_xp'), vm.g('oso_c_refund'), vm.g('oso_c_gem_knight')) == (700, hi_xp, 0, cfg['convert']['gem_knight']),
          f'파일 값·범위 자름·없는 키 기본값 {(vm.g("oso_c_barracks_limit2"), vm.g("oso_c_training_xp"), vm.g("oso_c_refund"), vm.g("oso_c_gem_knight"), hi_xp)}')
    vm.files = {}; vm.reset(); vm.s('oso_c_rc_knight', 55); vm.run('oso_cfg_save')
    check(set(vm.files['osoconfig']) == {k.replace('_', ' ') for k in keys} and vm.files['osoconfig']['rc knight'] == 55, '파일에 전부 저장')
    # 최종 검수 OSO-C03: 병영 한도는 등급에 따라 줄지 않게 맞춘다(파일을 읽은 직후, 바꾼 값을 저장할 때). 기본값에서는 아무것도 바뀌지 않는다
    bmax = cfg['facilities']['barracks']['max']; lim_d = [cfg['facilities']['barracks']['limit'][str(lv)] for lv in range(1, bmax + 1)]
    lims = lambda: [vm.g(f'oso_c_barracks_limit{lv}') for lv in range(1, bmax + 1)]  # noqa: E731
    up = lambda xs: [max(xs[:i + 1]) for i in range(len(xs))]  # noqa: E731     (앞 등급보다 작으면 앞 등급 값으로)
    big = lim_d[1] + 300; vm.files = {'osoconfig': {'barracks limit1': big}}; vm.reset(); vm.run('oso_cfg_load')
    check(big > lim_d[1] and lims() == up([big] + lim_d[1:]) != [big] + lim_d[1:], f'OSO-C03: 파일의 1등급 한도가 2등급보다 크면 2등급 이후가 따라 올라가야 한다 {lims()}')
    vm.files = {}; vm.reset(); vm.run('oso_cfg_load'); check(lims() == lim_d, f'OSO-C03: 기본값은 읽어도 그대로 {lims()}')
    vm.run('oso_cfg_save'); check(lims() == lim_d and all(vm.files['osoconfig'][k.replace('_', ' ')] == d for k, d, *_ in P_), 'OSO-C03: 기본값은 저장해도 그대로')
    vm.s('oso_c_barracks_limit2', lim_d[-1] + 500); vm.run('oso_cfg_save')
    check(lims() == up([lim_d[0], lim_d[-1] + 500] + lim_d[2:]) and vm.files['osoconfig'][f'barracks limit{bmax}'] == lim_d[-1] + 500, f'OSO-C03: 저장할 때 뒤 등급을 맞춰 파일에도 {lims()}')
    # 3. 게임 시작·세이브 로드: 설정 읽기 → 초기화 순서
    L = read_lines(os.path.join(out, 'scripts.txt'))
    for name in ('game_start', 'wse_savegame_loaded'):
        k = next(i for i, x in enumerate(L) if x.split() == [name, '-1'])
        ops = parse_block(L[k + 1].split(), 0)[0]; calls = [vm.N['script'][vm.ix(a[0])] for c, a in ops if REV[c & 0x3FFFFFFF] == 'call_script']
        check(calls[-4:] == ['oso_cfg_load', 'oso_init', 'oso_op_restore', 'oso_ck_bonus'], f'{name} 끝: {calls[-4:]}')      # OSO_24 개인 기사단 강화 소급은 설정을 읽은 뒤
    # 4. 효과가 변수를 따름
    pk = trp('trp_phoenix_knight')
    world(vm, pk); vm.s('oso_version', 2); vm.s('oso_lv_barracks', 2); vm.s('oso_c_barracks_limit2', 777); vm.run('oso_garrison_limit')
    check(vm.regs[0] == 777, '주둔 한도 설정값')
    world(vm, pk); vm.s('oso_lv_training', 3); vm.s('oso_c_training_xp', 11); vm.members = {sh: {pk: 3}}; vm.run('oso_train')
    check(vm.xp == [(sh, 33, 0)], f'훈련 경험치 설정값 {vm.xp}')
    world(vm, pk); vm.s('oso_lv_barracks', 1); vm.s('oso_c_barracks_upkeep', 7); vm.s('oso_lv_admin', 0); vm.run('oso_upkeep')
    check(vm.regs[0] == 7, f'유지비 설정값 {vm.regs[0]}')
    world(vm, pk); vm.s('oso_c_training_cost1', 123); vm.s('oso_c_training_days1', 2); vm.run('oso_fac_info', 2)
    check((vm.regs[2], vm.regs[3]) == (123, 2), '건설비·기간 설정값')
    world(vm, pk); vm.s('oso_lv_supply', 2); vm.s('oso_c_supply_disc', 25); vm.run('oso_open_shop', 6)
    import uis_patch as U
    check(vm.tslots[(T[U.T], U.SLOT['disc'])] == 25, '보급창고 할인 설정값')
    world(vm, pk); vm.s('oso_c_school_req', 0); vm.s('oso_lv_training', 0); vm.run('oso_fac_info', 3); check(vm.regs[4] == 1, '학교 선행 조건 설정값 0')
    # 5. 창고 10쪽
    world(vm, pk); vm.s('oso_version', 2); vm.s('oso_lv_storage', 3); vm.s('oso_c_storage_pages3', 10)
    vm.overlays.clear(); vm.next_ov = 0; vm.ops(P[O.STORAGE][0]); txts = [o[1] for o in vm.overlays.values() if o[1]]
    check('창고 3등급: 10쪽 사용 가능' in txts and len([t for t in txts if t.startswith('창고 ') and '쪽: 빈칸' in t]) == 10, f'창고 10쪽 {txts[:4]}')
    vm.ops(P[O.STORAGE][2], ov(O.ST_UI + 10)); vm.screen = None; vm.ops(head)
    check(vm.screen == ('loot', T[O.STORES[9]]), '창고 10쪽 열기')
    check(len(O.STORES) == 10 and all(t in T for t in O.STORES), '보관 병종 10개')
    # 6. 설정 화면
    def load():
        vm.overlays.clear(); vm.next_ov = 0; vm.opened = []; vm.ops(P[O.CONFIG][0])
        return [o[1] for o in vm.overlays.values() if o[1]]
    vm.reset(); vm.files = {}; vm.ops(P[O.SETTINGS][0]); vm.ops(P[O.SETTINGS][2], ov(O.UI_SLOT + 32))
    check(vm.opened[-1:] == [O.CONFIG] and vm.tslots[(T[O.STORE], O.CFG_PAGE_SLOT)] == 0, '설정 → 수치 설정 화면')
    pages = sorted({pg for *_, pg in P_ if pg >= 0})
    txts = load(); n0 = len([x for x in P_ if x[5] == 0])
    check(n0 == 14 and '자동 보충 기본 남겨 둘 자금' in txts and '일반 (모집, 변환, 환불, 자동 승급) (1/19쪽)' in txts and '기사 모집가 (주급 x 배수)' in txts and
          f'현재 40 (기본 {cfg["recruit"]["wage_mul_knight"]}, 1~1000)' in txts and ov(cs(n0 - 1)) != -1 and ov(cs(n0)) == -1 and ov(cs(20)) == -1,
          f'1쪽 {txts[:6]}')
    check(len(pages) == 19, f'쪽 수 {len(pages)}')      # OSO_24 개인 기사단 강화 4쪽
    vm.ops(P[O.CONFIG][2], ov(cs(0)), 50); check(vm.g('oso_c_rc_knight') == 50 and vm.files['osoconfig']['rc knight'] == 50, '숫자 상자 → 값·파일')
    vm.ops(P[O.CONFIG][2], ov(cs(0)), 5000); check(vm.g('oso_c_rc_knight') == 1000 and vm.overlays[vm.tslots[(T[O.STORE], O.CFG_RANGE)]][1] == '현재 1000 (기본 40, 1~1000)', '범위 밖은 최대로, 현재 값 글자 갱신')
    vm.ops(P[O.CONFIG][2], ov(cs(21))); check(vm.tslots[(T[O.STORE], O.CFG_PAGE_SLOT)] == 1, '다음 쪽')
    txts = load(); check('병영 (2/19쪽)' in txts and '3등급 주둔 한도 (명)' in txts and ov(cs(20)) != -1, f'병영 쪽 {txts[:3]}')
    rows1 = [x for x in P_ if x[5] == 1]; j = [x[0] for x in rows1].index('barracks_limit3')
    vm.ops(P[O.CONFIG][2], ov(cs(j)), 1234); check(vm.g('oso_c_barracks_limit3') == 1234, '병영 한도 입력')
    # 최종 검수 OSO-C03: 1등급 한도를 2등급보다 크게 넣으면 2등급 이후가 따라 올라가고, 화면의 그 줄들(글자 상자, 현재 값)도 바뀐다
    load(); vm.ops(P[O.CONFIG][2], ov(cs(22))); load(); vm.ops(P[O.CONFIG][2], ov(O.CONFIRM_SLOTS[0])); load(); check(lims() == lim_d, 'OSO-C03: 화면 시험 전 기본값')
    k1 = [x[0] for x in rows1]; big = lim_d[2] + 50; vm.ops(P[O.CONFIG][2], ov(cs(k1.index('barracks_limit1'))), big); want = up([big] + lim_d[1:])
    check(lims() == want != [big] + lim_d[1:] and [vm.files['osoconfig'][f'barracks limit{lv}'] for lv in range(1, bmax + 1)] == want, f'OSO-C03: 화면에서 1등급 한도를 올리면 뒤 등급이 따라 올라가야 한다 {lims()}')
    for lv in range(1, bmax + 1):
        jj = k1.index(f'barracks_limit{lv}')
        check(vm.overlays[ov(cs(jj))][1] == str(want[lv - 1]) and vm.overlays[vm.tslots[(T[O.STORE], O.CFG_RANGE + jj)]][1] == f'현재 {want[lv - 1]} (기본 {lim_d[lv - 1]}, 1~10000)',
              f'OSO-C03: {lv}등급 줄의 글자가 값과 다름 {vm.overlays[ov(cs(jj))][1]} / {vm.overlays[vm.tslots[(T[O.STORE], O.CFG_RANGE + jj)]][1]}')
    load(); check(lims() == want, 'OSO-C03: 다시 열어도 값 그대로')
    load(); vm.ops(P[O.CONFIG][2], ov(cs(22))); load(); vm.ops(P[O.CONFIG][2], ov(O.CONFIRM_SLOTS[0])); check(vm.g('oso_c_barracks_limit3') == cfg['facilities']['barracks']['limit']['3'] and vm.g('oso_c_rc_knight') == 1000,
                                                   '이 쪽 기본값(다른 쪽 값은 그대로)')
    load(); vm.ops(P[O.CONFIG][2], ov(cs(23))); load(); vm.ops(P[O.CONFIG][2], ov(O.CONFIRM_SLOTS[0])); check(vm.g('oso_c_rc_knight') == cfg['recruit']['wage_mul_knight'] and vm.files['osoconfig']['rc knight'] == cfg['recruit']['wage_mul_knight'],
                                                   '모두 기본값 + 저장')
    for _ in range(len(pages)):
        load(); vm.ops(P[O.CONFIG][2], ov(cs(21)) if ov(cs(21)) != -1 else -99)
    check(vm.tslots[(T[O.STORE], O.CFG_PAGE_SLOT)] == len(pages) - 1, '마지막 쪽에서 멈춤')
    txts = load(); check(ov(cs(21)) == -1, '마지막 쪽에는 다음 쪽 없음')
    vm.ops(P[O.CONFIG][2], ov(cs(20))); check(vm.tslots[(T[O.STORE], O.CFG_PAGE_SLOT)] == len(pages) - 2, '이전 쪽')
    for pg, k, to in ((5, 25, 0), (2, 25, 0), (16, 26, len(pages) - 1), (3, 26, 8)):      # U19-나: 5쪽씩 건너뛰고 끝에서 멈춘다
        vm.tslots[(T[O.STORE], O.CFG_PAGE_SLOT)] = pg; load(); b = ov(cs(k)); vm.ops(P[O.CONFIG][2], b) if b != -1 else None
        check(vm.tslots[(T[O.STORE], O.CFG_PAGE_SLOT)] == to, f'U19-나 {pg + 1}쪽에서 {"이전" if k == 25 else "다음"} 5: {vm.tslots[(T[O.STORE], O.CFG_PAGE_SLOT)] + 1}쪽')
    load(); check([vm.overlays[ov(cs(k))][1] if ov(cs(k)) != -1 else None for k in (25, 20, 21, 26)] == ['이전 5', '이전', '다음', '다음 5'], 'U19-나 쪽 넘기기 버튼 넷')
    for pg, want in ((0, [False, True]), (len(pages) - 1, [True, False])):
        vm.tslots[(T[O.STORE], O.CFG_PAGE_SLOT)] = pg; load(); check([ov(cs(k)) != -1 for k in (25, 26)] == want, f'U19-나 {pg + 1}쪽의 건너뛰기 버튼')
    load(); vm.ops(P[O.CONFIG][2], ov(cs(24))); check(vm.opened[-1:] == [O.SETTINGS], '완료 → 요새 설정')
    for pg in pages:
        vm.tslots[(T[O.STORE], O.CFG_PAGE_SLOT)] = pg; txts = load()
        check(len([t for t in txts if t.startswith('현재 ') and '(기본 ' in t]) == len([x for x in P_ if x[5] == pg]), f'{pg}쪽 줄 수')
        check(not overlaps(vm), f'OSO2-T04 수치 설정 {pg + 1}쪽 겹침 {overlaps(vm)[:3]}'); hint = any(t.startswith('강화 단계마다 더합니다') for t in txts)
        check(hint == (pg >= len(pages) - 4) and not (hint and any('10당 1)' in t for t in txts)), f'U19-나 {pg + 1}쪽 강화 설명 줄 {hint}')
        # 최종 검수 수정 지시서 3 DSN-28: 줄 간격 32(위아래 입력칸 사이 4 이상), 14줄 모두 알림 구역 위. 기본값 두 버튼은 하단 바의 완료 양옆, 안내문은 구역 오른쪽
        h = zone_hits(vm); ys = sorted({vm.ovpos[k][1] for k, o in vm.overlays.items() if o[1] and o[1].startswith('현재 ') and '(기본 ' in o[1]}, reverse=True)
        inp = sorted((b for b in boxes(vm) if b[0].startswith(('숫자 상자', '글자 상자'))), key=lambda b: -b[3]); sym, fb = foot_sym(vm); gap = [round(p[3] - q[4]) for p, q in zip(inp, inp[1:])]
        check(not h and ys[0] == 608 and all(a - b == 32 for a, b in zip(ys, ys[1:])) and ys[-1] >= 192, f'DSN-28 수치 설정 {pg}쪽: 줄 자리 {ys}, 구역 침범 {h[:2]}')
        check(len(inp) == len(ys) and all(g_ >= 4 for g_ in gap), f'DSN-28 수치 설정 {pg}쪽: 입력칸 세로 간격 {gap}')
        # 수정 지시서 7 DSN-50: 닫는 버튼(완료)이 맨 오른쪽. 순서는 이 쪽 기본값(260), 모두 기본값(500), 완료(740)이고 붉은 아이콘은 자기 버튼 왼쪽
        ic50 = sorted((x_, n_) for n_, x_, y_, _c in icons(vm) if y_ == 27)
        check(sym and [(b[0], (b[1] + b[2]) / 2) for b in fb] == [('이 쪽 기본값', 260), ('모두 기본값', 500), ('완료', 740)] and ic50 == [(138, 'reset'), (378, 'clear')],
              f'DSN-28·DSN-50 수치 설정 {pg}쪽: 하단 바 {fb}, 아이콘 {ic50}')


# ---------------------------------------------------------------- 3-P11. 지휘부·기사단 순찰대
def vm_p11_tests(out, cfg):
    print('[3-P11] 해석기: 기사단 순찰대 인원 선택·편성·임무·복귀·보충·재편성 대기·해산·운영비·화면')
    vm = VM(out); T, N = vm.trp, vm.N
    P = {}
    for f, w, ops in pa.walk(out):
        if f == 'presentations' and w in (O.HQ, O.OPATROL, O.FINANCE):
            P.setdefault(w, []).append(ops)
    TR = [ops for f, w, ops in pa.walk(out) if f == 'simple_triggers']; daily, tick = TR[-2], TR[-1]
    sh, t1, v1 = (N['p'].index(x) for x in (O.SH, 'p_town_1', 'p_village_1'))
    fc = lambda n: N['fac'].index(n)  # noqa: E731
    pk, ps, xb, rec, loot = (T[x] for x in ('trp_phoenix_knight', 'trp_phoenix_squire', 'trp_mercenary_armcrossbow', 'trp_rav_recruit', 'trp_looter'))
    K1, K2 = fc('fac_kingdom_1'), fc('fac_kingdom_2')
    op, ptid = cfg['order_patrol'], N['pt'].index(O.OP_PT)
    rs = lambda k, f_: vm.tslots.get((T[O.OPS], O.OP_BASE + O.OP_W * k + f_), 0)  # noqa: E731

    def put(k, **kw):
        for n_, v_ in kw.items():
            vm.tslots[(T[O.OPS], O.OP_BASE + O.OP_W * k + getattr(O, 'F_' + n_))] = v_

    def setup(lv=3, g=None, w=None, funds=10 ** 6, kingdom=K1):
        world(vm, pk); vm.s('oso_version', 2); vm.s('oso_funds', funds); vm.s('oso_lv_command', lv); vm.s('oso_lv_barracks', 1)
        vm.s('oso_c_op_cav', 100); vm.s('oso_c_op_arc', 100)
        vm.s('oso_c_op_rest', 0); vm.s('players_kingdom', kingdom); vm.day = 10; vm.s('oso_last_day', 10)
        g = dict(g or {pk: 50, ps: 80, xb: 30, rec: 20})
        vm.members = {sh: g}; vm.companions = {sh: sum(g.values())}; vm.wounded = {(sh, k): x for k, x in (w or {}).items()}
        # 주인 없는 거점의 영주 칸은 -1(0은 trp_player)
        vm.parties = {sh: dict(pt=-1, slots={}, pris={}), **{c: dict(pt=-1, slots={O.LORD_SLOT: -1}, pris={}) for c in (t1, v1)}}
        vm.pos = {**{i: 100000 + i for i in range(t1, N['p'].index('p_salt_mine'))}, sh: 100, t1: 105, v1: 112}
        vm.relation = {K2: -40, fc('fac_outlaws'): -10}
        vm.s('oso_confirm', 0)

    ro = lambda k: O.RS_BASE + O.RS_W * k  # noqa: E731

    def roster(k=0):
        n_ = vm.tslots.get((T[O.OPS], ro(k)), 0)
        return {vm.tslots[(T[O.OPS], ro(k) + 1 + 2 * i)]: vm.tslots[(T[O.OPS], ro(k) + 2 + 2 * i)] for i in range(n_)}

    def set_roster(k, r):
        vm.tslots[(T[O.OPS], ro(k))] = len(r)
        for i, (t, c) in enumerate(r.items()):
            vm.tslots[(T[O.OPS], ro(k) + 1 + 2 * i)] = t; vm.tslots[(T[O.OPS], ro(k) + 2 + 2 * i)] = c
        put(k, SIZE=sum(r.values()))

    def form(k=0, r=None, **kw):
        vm.run('oso_op_defaults', k); set_roster(k, r or {pk: 10, ps: 10}); put(k, **kw); vm.run('oso_op_form', k); return rs(k, O.F_PARTY)

    def total():                       # 요새 + 우리 순찰대의 병력·부상 합계
        ours = [sh] + [q for q, d in vm.parties.items() if d['pt'] == ptid and d.get('active', True)]
        m, wd = {}, {}
        for q in ours:
            for t, n_ in vm.members.get(q, {}).items():
                m[t] = m.get(t, 0) + n_; wd[t] = wd.get(t, 0) + vm.wounded.get((q, t), 0)
        return m, {k: x for k, x in wd.items() if x}

    def enemy(pid, f_, x, **kw):
        vm.parties[pid] = dict(pt=0, slots=kw.pop('slots', {}), pris={}, **kw); vm.party_fac[pid] = f_; vm.pos[pid] = x
    # 1. 편성(기본 인원 그대로)
    setup(w={pk: 5, ps: 3}); before = total(); q = form(r={pk: 9, ps: 21, xb: 5})
    check(q and vm.members[q] == {pk: 9, ps: 21, xb: 5} and not any(vm.wounded.get((q, t), 0) for t in vm.members[q]), f'편성 {vm.members.get(q)}')
    check(total() == before and vm.wounded[(sh, pk)] == 5 and vm.wounded[(sh, ps)] == 3, f'차출 합계·부상 보존 {total()}')
    d = vm.parties[q]
    check((vm.party_fac[q], d['beh'], d['obj'], d['rad'], rs(0, O.F_STATE)) == (K1, 3, t1, op['radius'], O.ST_ACTIVE), f'세력·순찰 {d}')
    vm.run('oso_op_form', 0); check(vm.regs[0] == 0 and len([x for x in vm.parties.values() if x['pt'] == ptid]) == 1, '이미 있으면 편성 안 됨')
    vm.wounded_first = False; setup(w={pk: 5}); vm.wounded_first = False; b = total(); form()
    check(total() == b and vm.wounded[(sh, pk)] == 5, '엔진이 건강부터 지울 때도 보존')
    setup(kingdom=0); q = form(); check(vm.party_fac[q] == fc('fac_player_supporters_faction'), '왕국이 없으면 플레이어 세력')
    setup(g={pk: 12, ps: 4, rec: 50}, w={pk: 2}); q = form(r={pk: 10, ps: 10})
    check(vm.members[q] == {pk: 10, ps: 4}, f'모자란 병종은 있는 만큼, 다른 병종으로 대신하지 않음 {vm.members[q]}')
    setup(g={pk: 9, rec: 50}); check(form(r={pk: 20}) == 0 and not vm.removed, '복귀 기준(50%)만큼 없으면 편성 안 됨')
    setup(g={pk: 10, rec: 50}); check(form(r={pk: 20}) != 0, '복귀 기준만큼 있으면 편성')
    setup(); vm.run('oso_op_defaults', 0); vm.run('oso_op_form', 0); check(rs(0, O.F_PARTY) == 0, '기본 인원이 없으면 편성 안 됨')
    setup(g={pk: 5}, w={pk: 5})
    check(form() == 0 and not [x for x in vm.parties.values() if x['pt'] == ptid and x.get('active', True)], '건강 병력 없으면 파티도 안 남음')
    for nm, lv, k, kw in (('지휘부 0', 0, 0, {}), ('등급 1에서 네 번째', 1, 3, {}), ('등급 2에서 일곱 번째', 2, 6, {}), ('정지', 3, 0, dict(oso_suspended=1)), ('꺼짐', 3, 0, dict(oso_off=1))):
        setup(lv=lv); [vm.s(a_, b_) for a_, b_ in kw.items()]; check(form(k) == 0, f'편성 거부: {nm}')
    setup(); check(all(form(k) for k in range(3)), '3등급이면 3개(앞 세 자리)')
    setup(lv=2); check(all(form(k) for k in range(6)), '2등급이면 6개(A132)')

    # 2. 임무 목표
    def target(mission, **kw):
        put(0, MISSION=mission, **kw); vm.run('oso_op_find', 0); return vm.regs[0]
    setup(); q = form(RADIUS=10)
    enemy(901, K2, 108); enemy(902, K2, 103); enemy(903, K2, 200); enemy(904, K1, 101); enemy(905, K2, 101, intown=True); enemy(906, fc('fac_outlaws'), 102)
    check(target(1, FAC=K2) == 902, f'세력 추적: 반경 안 가장 가까운 적(도시 안·아군·먼 적 제외) {vm.regs[0]}')
    vm.relation[K2] = 5; check(target(1) == 0, '평화면 추적 안 함'); vm.relation[K2] = -40
    check(target(3) == 906, f'약탈군: 도적 {vm.regs[0]}')
    del vm.parties[906]; check(target(3) == 0, '일반 왕국 부대는 약탈군이 아님')
    vm.parties[902]['slots'] = {0: 13, 4: 5, 5: v1}; check(target(3) == 902, '약탈군: 마을을 약탈하는 영주')
    vm.parties[902]['slots'][5] = t1; check(target(3) == 0, '대상이 마을이 아니면 아님')
    check(target(2) == 0, '영지 방어: 아군 영지가 없으면 목표 없음')
    vm.party_fac[t1] = K1; check(target(2) == 902, '영지 방어: 플레이어 왕국 영지 근처')
    vm.party_fac[t1] = K2; vm.parties[t1] = dict(pt=-1, slots={O.LORD_SLOT: T['trp_player']}, pris={})
    check(target(2) == 902, '영지 방어: 플레이어 영지')
    vm.s('oso_c_op_defend', 1); check(target(2) == 0, '영지 방어 거리 설정값')
    # 3. 3시간 판단
    setup(); q = form(); put(0, MISSION=1, FAC=K2); enemy(902, K2, 103); vm.ops(tick)
    check((vm.parties[q]['beh'], vm.parties[q]['obj'], rs(0, O.F_TARGET)) == (O.AI_ATTACK, 902, 902), '목표 공격')
    vm.parties[902]['active'] = False; vm.ops(tick); check((vm.parties[q]['beh'], vm.parties[q]['obj']) == (3, t1), '목표가 사라지면 순찰')
    setup(); q = form(); vm.pos[q] = 130; vm.wounded[(q, pk)] = 10; vm.ops(tick); check(rs(0, O.F_STATE) == O.ST_ACTIVE, '건강 50%면 계속')
    vm.wounded[(q, ps)] = 1; vm.ops(tick)
    check(rs(0, O.F_STATE) == O.ST_REFILL and (vm.parties[q]['beh'], vm.parties[q]['obj']) == (1, sh), '50% 아래면 복귀')
    vm.parties[q]['pris'] = {loot: 4}; b = total(); vm.ops(tick); check(rs(0, O.F_STATE) == O.ST_REFILL, '도착 전')
    vm.pos[q] = 101; vm.ops(tick)
    check(rs(0, O.F_STATE) == O.ST_ACTIVE and vm.members[q] == {pk: 10, ps: 10} and total() == b and vm.wounded[(sh, pk)] == 10
          and vm.parties[sh]['pris'] == {loot: 4} and not any(vm.wounded.get((q, t), 0) for t in (pk, ps)), f'도착: 포로 인계·부상병 주둔군·보충 {vm.members[q]} {total()}')
    vm.pos[q] = 130; vm.parties[q]['pris'] = {loot: op['prisoner_return']}; vm.ops(tick); check(rs(0, O.F_STATE) == O.ST_REFILL, '포로가 차면 복귀')
    # 3-2. 요새 옆을 지날 때(A63): 넘는 병력 반납, 부상병 교대, 모자란 병종 보충. 부상·인원 합계 보존, 포로는 세지 않음
    for first in (True, False):
        setup(w={pk: 3}); q = form(r={pk: 10, ps: 10}); vm.wounded_first = first; vm.pos[q] = 101
        vm.members[q] = {pk: 8, ps: 10, rec: 4}; vm.companions[q] = 22; vm.wounded[(q, pk)] = 4; vm.wounded[(q, rec)] = 3
        vm.parties[q]['pris'] = {pk: 5}; b = total(); vm.ops(tick)
        check(vm.members[q] == {pk: 10, ps: 10} and not any(vm.wounded.get((q, t), 0) for t in (pk, ps)) and total() == b and vm.wounded[(sh, pk)] == 7
              and vm.wounded[(sh, rec)] == 3 and rs(0, O.F_STATE) == O.ST_ACTIVE, f'요새 옆 맞춤({first}) {vm.members[q]} {total()} {b}')
    setup(g={pk: 12, ps: 10}); q = form(r={pk: 10, ps: 10}); vm.pos[q] = 101; vm.wounded[(q, pk)] = 6; vm.ops(tick)
    check(vm.wounded[(q, pk)] == 4 and vm.members[q] == {pk: 10, ps: 10} and vm.wounded[(sh, pk)] == 2, '건강 병력이 모자라면 있는 만큼 교대')
    setup(); q = form(); vm.pos[q] = 130; vm.members[q][pk] = 8; vm.companions[q] = 18; vm.ops(tick)
    check(vm.members[q][pk] == 8 and rs(0, O.F_STATE) == O.ST_ACTIVE, '멀리서는 보충하지 않음')
    vm.members[sh][pk] = 1; vm.pos[q] = 101; vm.ops(tick); check(vm.members[q][pk] == 9, '주둔군이 모자라면 있는 만큼')
    vm.members[sh][pk] = 5; vm.ops(tick); check(vm.members[q][pk] == 10, '생기면 다음에 이어서 보충')
    setup(g={ps: 60}); q = form(r={ps: 10}); vm.pos[q] = 101; vm.members[q] = {ps: 14}; vm.companions[q] = 14; vm.wounded[(q, ps)] = 6
    vm.members[sh][ps] = 46; b = total(); vm.ops(tick)
    check(vm.members[q] == {ps: 10} and total() == b and not vm.wounded.get((q, ps)), f'일부 반납 때 부상 합계 {total()} {b}')
    setup(g={ps: 10}); q = form(r={ps: 10}); vm.pos[q] = 101; vm.wounded[(q, ps)] = 4; vm.members[sh] = {ps: 3}; vm.companions[sh] = 3; vm.wounded[(sh, ps)] = 0; b = total(); vm.ops(tick)
    check(vm.members[q] == {ps: 10} and vm.wounded[(q, ps)] == 1 and total() == b, f'부상병이 남아도 기본 인원을 넘겨 채우지 않음 {vm.members[q]}')
    setup(g={ps: 20}); q = form(r={ps: 10}); vm.wounded[(q, ps)] = 4; vm.run('oso_op_pick', 0, q); check(vm.members[q] == {ps: 10}, '보충은 부상병도 인원으로 셈')
    # 3-3. 전멸·병력 부족 → 재편성 대기 → 자동 출동(A63·A64)
    setup(); q = form(); r0 = roster(); vm.parties[q]['active'] = False; vm.members[sh] = {pk: 3, ps: 4}; vm.ops(tick)
    check(rs(0, O.F_PARTY) == 0 and rs(0, O.F_STATE) == O.ST_WAIT and roster() == r0 and any('전멸' in m for m in vm.msgs), '전멸해도 기본 인원 유지')
    vm.ops(tick); check(rs(0, O.F_PARTY) == 0, '7/20명이면 대기'); vm.members[sh][pk] = 6
    vm.s('oso_suspended', 1); vm.ops(tick); check(rs(0, O.F_PARTY) == 0, '효과 정지 중에는 출동 안 함'); vm.s('oso_suspended', 0)
    vm.s('oso_lv_command', 0); vm.ops(tick); check(rs(0, O.F_PARTY) == 0, '지휘부 등급이 모자라면 출동 안 함'); vm.s('oso_lv_command', 3)
    vm.s(O.REBUILD_VAR, 5); vm.msgs = []; vm.ops(tick); check(rs(0, O.F_PARTY) == 0 and not vm.msgs, '재건 중에는 출동 안 함(알림도 없음)'); vm.s(O.REBUILD_VAR, 0)
    vm.ops(tick); q = rs(0, O.F_PARTY); check(q and vm.members[q] == {pk: 6, ps: 4} and rs(0, O.F_STATE) == O.ST_ACTIVE, '10/20명이면 자동 출동')
    setup(); q = form(); put(0, STATE=O.ST_REFILL); vm.members[sh] = {}; vm.companions[sh] = 0; vm.members[q] = {pk: 4}; vm.companions[q] = 4; vm.pos[q] = 100
    b = total(); vm.ops(tick); check(rs(0, O.F_PARTY) == 0 and rs(0, O.F_STATE) == O.ST_WAIT and total() == b and roster() == {pk: 10, ps: 10}, '복귀했는데 모자라면 대기')
    # 3-5. 정비 기간(A71): 3일, 편성 7일 안에 또 전멸하면 6일, 12일(최대), 7일 넘게 버텼으면 다시 3일
    H = lambda d: vm.hours + 24 * d  # noqa: E731
    setup(g={pk: 500, ps: 500}); vm.s('oso_c_op_rest', 3); vm.hours = 1000; q = form()
    for live, rest in ((2, 3), (1, 6), (0, 12), (7, 12), (8, 3), (1, 6)):
        vm.hours += 24 * live; vm.parties[rs(0, O.F_PARTY)]['active'] = False; vm.ops(tick)
        check(rs(0, O.F_REST) == H(rest) and rs(0, O.F_STATE) == O.ST_WAIT, f'정비 {live}일 뒤 전멸 → {rest}일 {rs(0, O.F_REST) - vm.hours}')
        vm.hours += 24 * rest - 1; vm.ops(tick); check(rs(0, O.F_PARTY) == 0, '정비 중에는 출동 안 함')
        vm.hours += 1; vm.ops(tick); check(rs(0, O.F_PARTY) and rs(0, O.F_STATE) == O.ST_ACTIVE and rs(0, O.F_FORMED) == vm.hours, '정비가 끝나면 출동')
    vm.parties[rs(0, O.F_PARTY)]['active'] = False; vm.ops(tick); vm.run('oso_op_form', 0); check(rs(0, O.F_PARTY) and rs(0, O.F_REST) == 0, '편성을 누르면 기다리지 않음')
    vm.parties[rs(0, O.F_PARTY)]['active'] = False; vm.ops(tick); vm.run('oso_op_clear', 0); check(rs(0, O.F_REST) == rs(0, O.F_STREAK) == 0, '완전 해산하면 정비·연속 수도 지움')
    # 3-6. 최소 인원(A73)
    setup(); check(form(r={pk: 9}) == 0, '9명이면 편성 안 됨'); vm.s('oso_c_op_min', 9); vm.run('oso_op_form', 0); check(rs(0, O.F_PARTY), '설정값')
    setup(); vm.run('oso_op_defaults', 0); set_roster(0, {pk: 9}); put(0, STATE=O.ST_WAIT); vm.msgs = []; vm.ops(tick); check(rs(0, O.F_PARTY) == 0 and not vm.msgs, '9명이면 자동 출동도 안 함(알림도 없음)')
    setup(); q = form(); set_roster(0, {pk: 5}); vm.pos[q] = 100; put(0, STATE=O.ST_REFILL); vm.ops(tick); check(rs(0, O.F_STATE) == O.ST_ACTIVE and vm.members[q] == {pk: 5}, '이미 나간 순찰대는 그대로 보충')
    # 3-7. 강한 적(A72): 전투력 = 건강 인원 x 레벨
    setup(); q = form(r={pk: 10}); vm.wounded[(q, pk)] = 4; vm.run('oso_op_power', q); check(vm.regs[0] == 6 * vm.level[pk], '전투력은 건강 인원만')
    vm.wounded[(q, pk)] = 0; vm.run('oso_op_rpower', 0); L_ = 10 * vm.level[pk]; check(vm.regs[0] == L_, '기본 인원 전투력')
    def foe(pid, x, n_, t=pk, f_=K2, **kw):
        enemy(pid, f_, x, **kw); vm.members[pid] = {t: n_}; vm.companions[pid] = n_
    vm.pos[q] = 130; put(0, MISSION=1, FAC=K2, RADIUS=50); foe(902, 139, 16); foe(903, 145, 15); vm.run('oso_op_find', 0); check(vm.regs[0] == 903, f'150%를 넘는 가까운 적은 빼고 다음 목표 {vm.regs[0]}')
    vm.s('oso_c_op_avoid', 0); vm.run('oso_op_find', 0); check(vm.regs[0] == 902, '0이면 피하지 않음'); vm.s('oso_c_op_avoid', 150)
    vm.ops(tick); check(rs(0, O.F_STATE) == O.ST_ACTIVE and vm.parties[q]['obj'] == 903, '거리 9의 강한 적은 아직 위협 아님')
    vm.pos[902] = 138; vm.ops(tick); check(rs(0, O.F_STATE) == O.ST_RETREAT and (vm.parties[q]['beh'], vm.parties[q]['obj']) == (1, sh), '거리 8의 강한 적이면 후퇴')
    vm.ops(tick); check(rs(0, O.F_STATE) == O.ST_RETREAT, '가까우면 계속 후퇴'); vm.pos[902] = 200; vm.ops(tick); check(rs(0, O.F_STATE) == O.ST_ACTIVE, '멀어지면 임무 재개')
    vm.pos[902] = 103; vm.pos[q] = 101; vm.members[q] = {pk: 9}; vm.companions[q] = 9; vm.members[sh] = {pk: 0, ps: 80}; vm.ops(tick)
    check(rs(0, O.F_STATE) == O.ST_RETREAT, '요새 옆에서도 후퇴'); vm.members[sh] = {ps: 80}; vm.parties[q]['pris'] = {loot: 3}; b = total(); vm.ops(tick)
    check(rs(0, O.F_PARTY) == 0 and rs(0, O.F_STATE) == O.ST_WAIT and total() == b and vm.parties[sh]['pris'].get(loot) == 3 and any('강한 적을 피해' in m for m in vm.msgs), '요새에 닿으면 대피')
    k_ = (vm.tslots[(T[O.STORE], O.LOG_SLOT)] - 1) % cfg['log_size'] * 5 + O.LOG_SLOT + 1
    check((vm.tslots[(T[O.STORE], k_ + 1)], vm.tslots[(T[O.STORE], k_ + 3)]) == (25, 9), '대피 기록(9명)')
    vm.ops(tick); check(rs(0, O.F_PARTY) == 0, '요새 옆에 강한 적이 있으면 출동 안 함'); vm.pos[902] = 300; vm.ops(tick); check(rs(0, O.F_PARTY) and rs(0, O.F_STATE) == O.ST_ACTIVE, '물러가면 다시 출동')
    for nm, kw in (('아군', dict(f_=K1)), ('도시 안', dict(intown=True))):
        setup(); q = form(r={pk: 10}); vm.pos[q] = 130; foe(902, 131, 500, **kw); vm.ops(tick); check(rs(0, O.F_STATE) == O.ST_ACTIVE, f'{nm}은 위협 아님')
    setup(); q = form(r={pk: 10}); vm.pos[q] = 130; foe(902, 131, 500); vm.s('oso_c_op_avoid', 0); vm.ops(tick); check(rs(0, O.F_STATE) == O.ST_ACTIVE, '0이면 후퇴하지 않음')
    # 3-8. 군세 합산(A74): 거리 3 안의 같은 편
    K3 = fc('fac_kingdom_3')
    def army(x2=132, f2=K2, rel=None, n2=9, **kw):
        setup(); q_ = form(r={pk: 10}); vm.pos[q_] = 130; put(0, MISSION=1, FAC=K2, RADIUS=50); vm.relation[K3] = -20
        if rel is not None:
            vm.relation[(K2, f2)] = rel
        foe(902, 134, 9); foe(903, x2 + 4, n2, f_=f2, **kw); vm.ops(tick); return rs(0, O.F_STATE)
    check(army() == O.ST_RETREAT, '9명 + 9명(거리 2, 같은 세력)은 합쳐 150%를 넘음')
    vm.run('oso_op_group', 902); check(vm.regs[0] == 18 * vm.level[pk], f'무리 전투력 {vm.regs[0]}'); vm.run('oso_op_find', 0); check(vm.regs[0] == 0, '무리는 목표에서도 제외')
    check(army(x2=133) == O.ST_RETREAT, '거리 3이면 합산'); check(army(x2=134) == O.ST_ACTIVE and vm.parties[rs(0, O.F_PARTY)]['obj'] == 902, '거리 4면 따로')
    check(army(f2=K3, rel=5) == O.ST_RETREAT, '서로 적대하지 않는 다른 세력도 합산'); check(army(f2=K3, rel=-5) == O.ST_ACTIVE, '서로 적대하면 합치지 않음')
    check(army(f2=K1) == O.ST_ACTIVE, '아군은 합치지 않음'); check(army(intown=True) == O.ST_ACTIVE, '거점 안 부대는 합치지 않음')
    check(army(n2=6) == O.ST_ACTIVE, '합쳐도 150%면 맞섬'); vm.wounded[(902, pk)] = 5; vm.run('oso_op_group', 902); check(vm.regs[0] == 10 * vm.level[pk], '무리도 건강 인원만')
    army(); vm.parties[903]['active'] = False; vm.run('oso_op_group', 902); check(vm.regs[0] == 9 * vm.level[pk], '없어진 부대는 빼고')
    # 3-9. 복귀 중 대피(A75)
    c1_, c2_ = t1 + 1, N['p'].index('p_castle_1')

    def ret_(st=O.ST_REFILL, fx=131, fac_=K1, **kw):
        setup(); q_ = form(r={pk: 10}); put(0, STATE=st, **kw); vm.pos[q_] = 130; vm.msgs = []
        vm.parties[c2_] = dict(pt=-1, slots={O.LORD_SLOT: -1, O.BESIEGED_SLOT: -1}, pris={}); vm.party_fac[c2_] = fac_; vm.pos[c2_] = 126
        vm.parties[c1_] = dict(pt=-1, slots={O.LORD_SLOT: -1, O.BESIEGED_SLOT: -1}, pris={}); vm.party_fac[c1_] = fac_; vm.pos[c1_] = 122
        foe(902, fx, 50); return q_
    go_ = lambda q_: (rs(0, O.F_SAFE), vm.parties[q_]['beh'], vm.parties[q_]['obj'])  # noqa: E731
    for st in (O.ST_REFILL, O.ST_DISBAND, O.ST_RECALL):
        q = ret_(st); vm.ops(tick); check(go_(q) == (c2_, 1, c2_) and rs(0, O.F_STATE) == st and [m for m in vm.msgs if '대피' in m] == ['기사단 순찰대 1: 강한 적을 피해 p_castle_1(으)로 대피합니다.'], f'복귀(상태 {st}) 중 가까운 성으로 {go_(q)} {vm.msgs}')
        k_ = (vm.tslots[(T[O.STORE], O.LOG_SLOT)] - 1) % cfg['log_size'] * 5 + O.LOG_SLOT + 1
        check((vm.tslots[(T[O.STORE], k_ + 1)], vm.tslots[(T[O.STORE], k_ + 3)]) == (26, 10), '대피 기록'); vm.msgs = []; n_ = vm.tslots[(T[O.STORE], O.LOG_SLOT)]
        vm.pos[q] = 126; vm.pos[902] = 127; vm.ops(tick); check(go_(q) == (c2_, 1, c2_) and not vm.msgs and vm.tslots[(T[O.STORE], O.LOG_SLOT)] == n_, '거점에서 기다림(알림 반복 없음)')
        vm.pos[902] = 160; vm.ops(tick); check(go_(q) == (0, 1, sh) and rs(0, O.F_STATE) == st, '물러가면 다시 복귀')
    q = ret_(); vm.parties[c2_]['slots'][O.BESIEGED_SLOT] = 77; vm.ops(tick); check(go_(q)[0] == c1_, '포위된 거점 제외')
    q = ret_(); vm.party_fac[c2_] = K2; vm.ops(tick); check(go_(q)[0] == c1_, '적 거점 제외')
    q = ret_(fac_=K3); vm.ops(tick); check(go_(q) == (0, 1, sh), '관계 0인 세력 거점은 우호가 아님'); vm.relation[K3] = 1; vm.ops(tick); check(go_(q)[0] == c2_, '관계 1이면 우호')
    q = ret_(fac_=K3); vm.parties[c1_]['slots'][O.LORD_SLOT] = T['trp_player']; vm.ops(tick); check(go_(q)[0] == c1_, '플레이어 영지')
    q = ret_(fx=126); vm.ops(tick); check(go_(q) == (0, 1, sh), f'적이 먼저(같은 거리 포함) 닿는 거점은 고르지 않음 {go_(q)}')
    q = ret_(fx=122); vm.ops(tick); check(go_(q)[0] == 0, '적과 같은 거리면 고르지 않음'); q = ret_(); vm.pos[c1_] = 128; vm.ops(tick); check(go_(q)[0] == c1_, '앞 번호가 더 가까우면 그쪽')
    q = ret_(); vm.pos[q] = 110; vm.pos[902] = 103; vm.ops(tick); check(go_(q) == (0, 1, sh), '요새보다 먼 거점은 고르지 않음')
    q = ret_(); vm.pos[q] = 101; vm.pos[902] = 104; vm.ops(tick); check(rs(0, O.F_STATE) == O.ST_ACTIVE, '요새에 닿으면 도착 처리가 먼저')
    q = ret_(); vm.ops(tick); vm.party_fac[c2_] = K2; vm.ops(tick); check(go_(q)[0] == c1_, '대피한 거점이 적이 되면 다시 고름')
    q = ret_(); vm.ops(tick); vm.pos[c1_] = 129; vm.ops(tick); check(go_(q)[0] == c2_, '정한 거점은 바꾸지 않음')
    q = ret_(fx=137); vm.ops(tick); check(go_(q)[0] == c2_, '거리 7'); q = ret_(fx=139); vm.ops(tick); check(go_(q)[0] == 0, '거리 9')
    vm.s('oso_c_op_threat', 9); vm.ops(tick); check(go_(q)[0] == c2_, '위협 거리 설정값(A76)'); q = ret_(); vm.s('oso_c_op_threat', 0); vm.ops(tick); check(go_(q)[0] == 0, '위협 거리 0')
    q = ret_(); vm.s('oso_c_op_avoid', 0); vm.ops(tick); check(go_(q)[0] == 0, '피하지 않음 설정')
    q = ret_(O.ST_ACTIVE, SAFE=c2_); vm.ops(tick); check(rs(0, O.F_STATE) == O.ST_RETREAT and vm.parties[q]['obj'] == sh, '임무 중 후퇴는 그대로 요새로')
    # P18(A91) 대피할 거점으로 갈 때만 엔진의 자동 회피를 끈다(켜져 있으면 거점 앞에서 달아나 들어가지 못함)
    ini = lambda q_: vm.parties[q_].get('ini')  # noqa: E731
    for st in (O.ST_REFILL, O.ST_DISBAND, O.ST_RECALL):
        q = ret_(st); vm.run('oso_op_set_ai', 0); check(ini(q) == 100, '복귀 중 자동 판단 그대로'); vm.ops(tick); check(rs(0, O.F_SAFE) == c2_ and ini(q) == 0, f'대피 중 자동 판단 0 {ini(q)}'); vm.pos[902] = 900; vm.ops(tick); check(rs(0, O.F_SAFE) == 0 and ini(q) == 100, '적이 물러가면 되돌림')
    q = ret_(O.ST_ACTIVE, SAFE=c2_); vm.ops(tick); check(rs(0, O.F_STATE) == O.ST_RETREAT and ini(q) == 100, '후퇴는 자동 판단 그대로'); q = ret_(); vm.ops(tick); vm.pos[q] = 100; vm.ops(tick); check(rs(0, O.F_STATE) == O.ST_ACTIVE and ini(q) == 100, '임무 재개면 되돌림')
    # P19 R1: 임무 중 후퇴(상태 7)는 대피 거점을 쓰지 않는다
    lg = lambda: vm.tslots.get((T[O.STORE], O.LOG_SLOT), 0)  # noqa: E731
    q = ret_(O.ST_ACTIVE); n_ = lg(); vm.ops(tick); vm.ops(tick)
    check(rs(0, O.F_STATE) == O.ST_RETREAT and go_(q) == (0, 1, sh) and ini(q) == 100 and not vm.msgs and lg() == n_, f'후퇴가 이어져도 대피 거점·알림·기록 없음 {go_(q)} {vm.msgs}')
    q = ret_(O.ST_ACTIVE, SAFE=c2_); vm.ops(tick); check(rs(0, O.F_STATE) == O.ST_RETREAT and rs(0, O.F_SAFE) == 0, '후퇴로 들어갈 때 대피 거점 지움')
    put(0, SAFE=c2_); vm.ops(tick); check(rs(0, O.F_STATE) == O.ST_RETREAT and rs(0, O.F_SAFE) == c2_ and vm.parties[q]['obj'] == sh and not vm.msgs, '후퇴 중 위협이 남으면 아무것도 바꾸지 않음')
    vm.pos[902] = 900; vm.ops(tick); check(rs(0, O.F_STATE) == O.ST_ACTIVE and rs(0, O.F_SAFE) == 0 and ini(q) == 100, '임무를 재개할 때 대피 거점 지움')
    for st in (O.ST_NONE, O.ST_WAIT, O.ST_UNPAID):
        q = ret_(st); n_ = lg(); vm.ops(tick); check(rs(0, O.F_SAFE) == 0 and not vm.msgs and lg() == n_, f'대피는 상태 2·3·6만({st})')
    # P19 R2: 요새 옆 맞추기로 순찰대가 비면 그 순찰대의 판단을 끝낸다(파티 0 = 플레이어 부대로 재지 않음)
    for x_ in (130, 100):
        q = ret_(O.ST_ACTIVE); vm.members[sh] = {}; vm.companions[sh] = 0; set_roster(0, {ps: 10}); vm.pos[q] = 101; vm.pos[0] = x_; vm.members[0] = {pk: 1}; vm.companions[0] = 1
        b = total(); n_ = lg(); vm.dist = []; vm.calls = []; vm.ops(tick)
        check((rs(0, O.F_STATE), rs(0, O.F_PARTY), rs(0, O.F_SAFE)) == (O.ST_WAIT, 0, 0) and vm.removed == [q] and vm.members[sh] == {pk: 10} and total() == b and not vm.msgs and lg() == n_, f'맞추다 비면 대기만 {rs(0, O.F_STATE)} {vm.msgs}')
        check(not any(0 in d_ for d_ in vm.dist) and not {'oso_op_home', 'oso_op_power', 'oso_op_set_ai'} & set(vm.calls), '비운 뒤 플레이어 부대로 판단하지 않음')
    # P19 R3: 새 파티가 다른 순찰대 기록의 (없어진) 번호를 받으면 그 기록은 전멸
    for st, want in ((O.ST_ACTIVE, O.ST_WAIT), (O.ST_REFILL, O.ST_WAIT), (O.ST_RETREAT, O.ST_WAIT), (O.ST_RECALL, O.ST_UNPAID), (O.ST_DISBAND, O.ST_NONE)):
        for a_, d_, by_ in ((0, 2, 'tick'), (1, 2, 'tick'), (2, 0, 'form')):
            setup(); vm.s('oso_c_op_rest', 3); vm.hours = 1000
            for k in (a_, d_):
                vm.run('oso_op_defaults', k); set_roster(k, {pk: 10})
            put(a_, STATE=O.ST_WAIT, REST=0); put(d_, STATE=st, PARTY=max([*vm.parties, 1000]) + 1, FORMED=990, SAFE=t1, STREAK=1); b = total(); n_ = lg(); vm.msgs = []
            vm.ops(tick) if by_ == 'tick' else vm.run('oso_op_form', a_)
            q = rs(a_, O.F_PARTY); dis = st == O.ST_DISBAND
            check(q and rs(a_, O.F_STATE) == O.ST_ACTIVE and vm.members[q] == {pk: 10} and (vm.parties[q]['beh'], vm.parties[q]['obj']) == (3, t1) and rs(a_, O.F_REST) == rs(a_, O.F_STREAK) == 0, f'새로 편성한 쪽은 임무 중 {st} {a_}')
            check((rs(d_, O.F_PARTY), rs(d_, O.F_STATE), rs(d_, O.F_SAFE)) == (0, want, 0) and (rs(d_, O.F_STREAK), rs(d_, O.F_REST)) == ((0, 0) if dis else (2, 1000 + 24 * 6)) and roster(d_) == ({} if dis else {pk: 10}),
                  f'번호가 겹친 쪽은 전멸 처리 {st} {a_} {[rs(d_, f_) for f_ in range(14)]}')
            kinds = [vm.tslots[(T[O.STORE], O.LOG_SLOT + 2 + 5 * j)] for j in range(n_, lg())]
            check(kinds == [19] + [18] * dis + [16] and total() == b and not vm.removed, f'전멸·편성 기록, 병력 합계 보존 {kinds}')
            check(vm.msgs == [f'기사단 순찰대 {d_ + 1}: 전멸했습니다. 기본 인원은 남습니다.'] + [f'기사단 순찰대 {d_ + 1}: 해산했습니다. 병력과 포로는 요새로 돌아왔습니다.'] * dis
                  + [f'기사단 순찰대 {a_ + 1}: 10명으로 편성했습니다.'], f'알림 {vm.msgs}')
    setup(); q = form(1); form(0); check((rs(1, O.F_PARTY), rs(1, O.F_STATE)) == (q, O.ST_ACTIVE) and rs(2, O.F_STATE) == rs(2, O.F_STREAK) == 0, '번호가 다르면 그대로')
    q = ret_(); vm.ops(tick); vm.pos[q] = 100; vm.ops(tick); check(rs(0, O.F_SAFE) == 0 and rs(0, O.F_STATE) == O.ST_ACTIVE, '도착하면 대피 거점 지움')
    q = ret_(); vm.ops(tick); vm.parties[q]['active'] = False; vm.ops(tick); check(rs(0, O.F_SAFE) == 0 and rs(0, O.F_STATE) == O.ST_WAIT, '전멸하면 대피 거점 지움')
    put(0, SAFE=c2_); vm.run('oso_op_form', 0); check(rs(0, O.F_PARTY) and rs(0, O.F_SAFE) == 0, '편성하면 대피 거점 지움'); put(0, SAFE=c2_); vm.run('oso_op_clear', 0); check(rs(0, O.F_SAFE) == 0, '해산하면 대피 거점 지움')
    q = ret_(O.ST_DISBAND); vm.ops(tick); b = total(); vm.pos[q] = 100; vm.ops(tick); check(vm.removed == [q] and total() == b and rs(0, O.F_SAFE) == 0, '대피 뒤 해산')
    # 3-10. 병과 가중치(A83)
    setup(); q = form(r={pk: 10}); vm.s('oso_c_op_cav', 130); vm.s('oso_c_op_arc', 110); vm.members[q] = {pk: 10, ps: 7, xb: 3}; vm.cls = {pk: 2, ps: 0, xb: 1}; vm.wounded[(q, xb)] = 1
    vm.run('oso_op_power', q); check(vm.regs[0] == 10 * vm.level[pk] * 130 // 100 + 7 * vm.level[ps] + 2 * vm.level[xb] * 110 // 100, f'가중 전투력 {vm.regs[0]}')
    set_roster(0, {pk: 10, xb: 3}); vm.run('oso_op_rpower', 0); check(vm.regs[0] == 10 * vm.level[pk] * 130 // 100 + 3 * vm.level[xb] * 110 // 100, '기본 인원 가중')
    foe(902, 131, 4, t=xb); vm.run('oso_op_group', 902); check(vm.regs[0] == 4 * vm.level[xb] * 110 // 100, '무리도 가중')
    # 3-11. 구출 병력과 주둔 한도(A84): 1등급 400명
    lim1 = cfg['facilities']['barracks']['limit']['1']
    def full(n_, st=O.ST_REFILL, w=0):
        setup(g={pk: 60, ps: 340 - 0}); q_ = form(r={pk: 20}); vm.members[sh] = {pk: n_, ps: 300}; vm.companions[sh] = n_ + 300
        vm.members[q_] = {pk: 20, rec: 30}; vm.companions[q_] = 50; vm.wounded[(q_, rec)] = w; put(0, STATE=st); vm.pos[q_] = 100; vm.parties[q_]['pris'] = {loot: 2}; return q_
    q = full(90, w=12); b = total(); vm.run('oso_op_home', 0)
    check(vm.members[q] == {pk: 20, rec: 20} and vm.companions[sh] == lim1 and vm.members[sh][rec] == 10 and vm.wounded[(sh, rec)] == 10 and vm.wounded[(q, rec)] == 2 and total() == b
          and not vm.members.get(N['p'].index(O.TEMP_PARTY)) and vm.parties[sh]['pris'] == {loot: 2} and rs(0, O.F_STATE) == O.ST_ACTIVE, f'보충 복귀: 남은 자리 10명만 {vm.members[q]} {vm.members[sh]} {total()} {b}')
    q = full(100); b = total(); vm.run('oso_op_home', 0); check(vm.members[q] == {pk: 20, rec: 30} and vm.companions[sh] == lim1 and total() == b, '자리 없으면 전부 데리고 있음')
    q = full(10); b = total(); vm.run('oso_op_home', 0); check(vm.members[q] == {pk: 20} and vm.members[sh][rec] == 30 and total() == b, '자리가 있으면 전부 넘김')
    q = full(90); vm.members[q] = {pk: 35}; vm.companions[q] = 35; b = total(); vm.run('oso_op_home', 0); check(vm.members[q] == {pk: 25} and vm.companions[sh] == lim1 and total() == b, f'기본 인원을 넘는 같은 병종도 {vm.members[q]}')
    for st in (O.ST_DISBAND, O.ST_RETREAT, O.ST_RECALL):
        q = full(95, st); b = total(); vm.run('oso_op_home', 0); check(vm.removed == [q] and total() == b and vm.members[sh][rec] == 30, f'파티가 없어지는 복귀({st})는 전부 요새로')
    q = full(95); vm.members[q] = {rec: 30}; vm.companions[q] = 30; vm.members[sh] = {ps: 395}; vm.companions[sh] = 395; b = total(); vm.run('oso_op_home', 0)
    check(vm.removed == [q] and vm.members[sh][rec] == 30 and total() == b and rs(0, O.F_STATE) == O.ST_WAIT and not vm.members.get(N['p'].index(O.TEMP_PARTY)), '재편성 대기가 되면 전부 요새로')
    q = full(96, O.ST_ACTIVE, w=6); b = total(); vm.run('oso_op_near', 0); check(vm.members[q] == {pk: 20, rec: 26} and vm.wounded[(q, rec)] == 2 and vm.wounded[(sh, rec)] == 4 and vm.companions[sh] == lim1 and total() == b, f'요새 옆 반납도 남은 자리만 {vm.members[q]}')
    vm.members[sh][ps] = 200; vm.companions[sh] -= 100; b = total(); vm.run('oso_op_near', 0); check(vm.members[q] == {pk: 20} and total() == b, '자리가 나면 넘김')
    q = full(96, O.ST_ACTIVE); vm.s('oso_suspended', 1); vm.s('oso_lv_barracks', 2); vm.run('oso_op_near', 0); check(vm.members[q] == {pk: 20}, '요새 옆 반납 한도도 실제 병영 등급')
    q = full(130, O.ST_ACTIVE); b = total(); vm.run('oso_op_near', 0); check(vm.members[q] == {pk: 20, rec: 30} and total() == b, '이미 한도를 넘었으면 넘기지 않음')
    q = full(96); vm.s('oso_suspended', 1); vm.s('oso_lv_barracks', 2); b = total(); vm.run('oso_op_home', 0); check(vm.removed == [q] and rs(0, O.F_STATE) == O.ST_WAIT and vm.members[sh][rec] == 30 and total() == b, '정지 중 보충 복귀는 전부 요새로(A93)')
    # 3-4. P11 세이브의 순찰대: 지금 병력이 기본 인원
    setup(); q = form(); vm.tslots[(T[O.OPS], ro(0))] = 0; put(0, SIZE=99); vm.members[q] = {pk: 7, ps: 2}; vm.pos[q] = 130; vm.ops(tick)
    check(roster() == {pk: 7, ps: 2} and rs(0, O.F_SIZE) == 9 and rs(0, O.F_STATE) == O.ST_ACTIVE, f'P11 순찰대 이관 {roster()}')
    setup(); q = form(); vm.parties[q]['pt'] = 0; put(0, STATE=O.ST_DISBAND); vm.pos[q] = 100; m0 = dict(vm.members[q]); vm.ops(tick)
    check(rs(0, O.F_PARTY) == 0 and vm.members[q] == m0 and not vm.removed, '같은 번호의 다른 파티는 건드리지 않음')
    setup(); q = form(); put(0, STATE=O.ST_REFILL); vm.pos[q] = 100; vm.s('oso_off', 1); vm.ops(tick); check(rs(0, O.F_STATE) == O.ST_REFILL, '꺼져 있으면 처리 안 함')
    # 4. 운영비
    setup(); q = form(); vm.pos[q] = 130; w_ = 0
    for t in (pk, ps):
        vm.run('oso_troop_wage', t); w_ += 10 * vm.regs[0]
    vm.run('oso_op_cost'); check(vm.regs[0] == w_ * op['upkeep_pct'] // 100, f'운영비 {vm.regs[0]}')
    vm.run('oso_op_rcost', 0); check(vm.regs[0] == w_ * op['upkeep_pct'] // 100, '기본 인원 운영비')
    vm.run('oso_upkeep'); u = vm.regs[0]; vm.day = 14; vm.ops(daily)
    check(vm.g('oso_funds') == 10 ** 6 - u - w_ and vm.g('oso_lw_out') == u + w_ and rs(0, O.F_STATE) == O.ST_ACTIVE, '정산에서 운영비 차감')
    setup(funds=u); q = form(); r0 = roster(); b = total(); q2 = form(1); put(1, STATE=O.ST_DISBAND); vm.pos[q] = vm.pos[q2] = 130; vm.day = 14; vm.ops(daily)
    check(vm.g('oso_funds') == 0 and vm.g('oso_suspended') == 0 and rs(0, O.F_STATE) == O.ST_RECALL and vm.parties[q]['obj'] == sh, '운영비 부족: 차감 없이 복귀')
    check(rs(1, O.F_STATE) == O.ST_DISBAND, '해산 중인 순찰대는 그대로 해산')
    vm.pos[q] = vm.pos[q2] = 100; vm.ops(tick)
    check(rs(0, O.F_PARTY) == 0 and rs(0, O.F_STATE) == O.ST_UNPAID and roster() == r0 and roster(1) == {} and total() == b, '도착하면 운영비 대기, 병력 합계·구성 보존')
    vm.ops(tick); check(rs(0, O.F_PARTY) == 0, '운영비 대기 중에는 출동 안 함')
    vm.run('oso_op_form', 0); check(vm.regs[0] == 0, '운영비 대기 중에는 손으로도 편성 안 됨')
    vm.s('oso_funds', u + w_ - 1); vm.day = 21; vm.ops(daily); check(rs(0, O.F_STATE) == O.ST_UNPAID, '모자라면 계속 대기')
    vm.s('oso_funds', u + w_); vm.day = 28; vm.ops(daily); check(rs(0, O.F_STATE) == O.ST_WAIT and vm.g('oso_funds') == w_, '낼 수 있으면 재편성 대기(미리 차감하지 않음)')
    vm.ops(tick); check(rs(0, O.F_STATE) == O.ST_ACTIVE and rs(0, O.F_PARTY), '그 뒤 자동 출동')
    setup(); [set_roster(k, {pk: 10, ps: 10}) or put(k, STATE=O.ST_UNPAID, RET=50, RADIUS=10) for k in (0, 1)]; vm.s('oso_funds', u + w_); vm.day = 14; vm.ops(daily)
    check((rs(0, O.F_STATE), rs(1, O.F_STATE)) == (O.ST_WAIT, O.ST_UNPAID), '낼 수 있는 만큼만 풀림')
    setup(); q = form(); put(0, STATE=O.ST_RECALL); vm.pos[q] = 130; vm.day = 14; vm.ops(daily); check(rs(0, O.F_STATE) == O.ST_REFILL, '오는 길에 다음 정산을 내면 보충 복귀')
    setup(); q = form(); put(0, STATE=O.ST_RECALL); vm.parties[q]['active'] = False; vm.ops(tick); check(rs(0, O.F_STATE) == O.ST_UNPAID, '부르던 중 전멸은 운영비 대기')
    # 최종 검수 OSO-C02: 운영비 비율이 0이라 낼 것이 없어도 부르던 순찰대는 정산에서 바로 보충 복귀로 풀린다
    setup(); q = form(); put(0, STATE=O.ST_RECALL); vm.pos[q] = 130; vm.s('oso_c_op_upkeep', 0); vm.run('oso_op_cost'); c0_ = vm.regs[0]; f0_ = vm.g('oso_funds'); vm.run('oso_upkeep'); u0_ = vm.regs[0]
    vm.day = 14; vm.ops(daily)
    check(c0_ == 0 and rs(0, O.F_STATE) == O.ST_REFILL and vm.g('oso_funds') == f0_ - u0_, f'OSO-C02: 운영비 0이면 부르던 순찰대가 풀리지 않음(운영비 {c0_}, 상태 {rs(0, O.F_STATE)})')
    # 4-2. 인원 선택(교환 화면): 사본만, 실제 병력·주 부대 보존
    head = next(ops for f, w, ops in pa.walk(out) if f == 'menus' and w == 'menu_stronghold')
    R, L = (N['p'].index(x) for x in (O.RS_RIGHT, O.RS_LEFT)); sn = lambda: ({k: dict(x) for k, x in vm.members.items() if k not in (R, L)}, total())  # noqa: E731

    def open_(k=0):
        vm.tslots[(T[O.STORE], O.RS_REQ)] = k + 1; vm.screen = None; vm.ops(head)
    setup(w={pk: 5}); form(1); vm.pos[rs(1, O.F_PARTY)] = 130; b = sn(); open_()
    check(vm.screen == ('exchange', 1, L) and vm.mainp == R and vm.members.get(R) == {} and vm.members[L] == {pk: 35, ps: 70, xb: 30, rec: 20} and sn() == b, f'열기 {vm.screen} {vm.members.get(L)}')
    check(vm.parties[L]['name'] == '요새 주둔군', '왼쪽 이름')
    vm.members[R] = {xb: 6, pk: 4}; vm.companions[R] = 10; vm.ops(head)
    check(vm.mainp == 0 and roster() == {xb: 6, pk: 4} and rs(0, O.F_SIZE) == 10 and sn() == b and vm.members[R] == {} and vm.opened[-1:] == [O.OPATROL], '닫으면 기본 인원, 주 부대 복귀')
    vm.opened = []; vm.ops(head); check(vm.opened == [] and vm.mainp == 0, '다음 진입에는 아무것도 하지 않음')
    open_(); check(vm.members[R] == {xb: 6, pk: 4} and vm.members[L] == {pk: 31, ps: 70, xb: 24, rec: 20}, f'다시 열기: 왼쪽은 기본 인원을 뺀 나머지 {vm.members[L]}')
    vm.members[R] = {}; vm.companions[R] = 0; vm.ops(head); check(roster() == {xb: 6, pk: 4} and vm.mainp == 0, '0명이면 바꾸지 않음')
    open_(1); check(vm.members[R] == {pk: 10, ps: 10} and vm.members[L][pk] == 35, '나가 있는 순찰대의 왼쪽은 주둔군 전부'); vm.ops(head)
    open_(); vm.members[R] = {t: 30 for t in range(100, 125)}; vm.companions[R] = 750; vm.ops(head)
    check(len(roster()) == 17 and rs(0, O.F_SIZE) == 500, f'500명까지 {len(roster())}')
    open_(); vm.members[R] = {t: 2 for t in range(100, 125)}; vm.companions[R] = 50; vm.ops(head); check(len(roster()) == 20 and rs(0, O.F_SIZE) == 40, '20개 병종까지')
    setup(); q = form(r={pk: 10}); vm.pos[q] = 130; open_(); vm.members[R] = {ps: 12}; vm.companions[R] = 12; b = total(); vm.ops(head)
    check(vm.members[q] == {pk: 10} and roster() == {ps: 12}, '멀리 있으면 다음 복귀 때'); vm.pos[q] = 101; vm.ops(tick); check(vm.members[q] == {ps: 12} and total() == b, '돌아와 맞춤')
    setup(); q = form(r={pk: 10}); open_(); vm.members[R] = {ps: 12}; vm.companions[R] = 12; vm.ops(head); check(vm.members[q] == {ps: 12}, '요새 옆이면 바로')
    setup(); open_(); vm.mainp = R; vm.run('oso_op_restore'); check(vm.mainp == 0 and vm.regs[0] == 1 and vm.tslots[(T[O.STORE], O.RS_OPEN)] == 0, '세이브 로드 안전장치')
    # 5. 화면
    ov = lambda k: vm.tslots[(T[O.STORE], O.OP_UI + k)]  # noqa: E731

    def load(n_=O.OPATROL):
        vm.overlays.clear(); vm.next_ov = 0; vm.opened = []; vm.ops(P[n_][0])
        return [o[1] for o in vm.overlays.values() if o[1]]

    def click(k, v_=0):
        load(); vm.ops(P[O.OPATROL][2], ov(k), v_)

    def panel(k):
        load(); vm.ops(P[O.OPATROL][2], vm.tslots[(T[O.STORE], O.CONFIRM_SLOTS[k])])
    setup(lv=2); hq_cat(vm, 11); load(O.HQ); vm.ops(P[O.HQ][2], vm.tslots[(T[O.STORE], O.UI_SLOT + 11)]); check(vm.opened[-1:] == [O.OPATROL], '본부 버튼')
    tx = load()
    check(f'지휘부 2등급: 기사단 순찰대 최대 6개 (주둔군에서 편성, 주간 운영비 = 병력 주급 x {op["upkeep_pct"]}%)' in tx and '순찰대 1: (빈 자리)' in tx
          and '6. (빈 자리)' in tx and '7. 잠김' in tx and '10. 잠김' in tx and '11. 잠김' not in tx and '기준 거점: p_town_1' in tx and ov(14) == -1, f'화면 {tx}')
    check('기본 인원이 없습니다. 인원 선택을 누르십시오.' in tx and ov(13) == -1 and ov(15) == -1, '기본 인원 없음')
    click(5, 60); click(6, 12); check([rs(0, f_) for f_ in (O.F_RET, O.F_RADIUS)] == [60, 12], '숫자 상자')
    click(3); check(vm.tslots[(T[O.STORE], O.RS_REQ)] == 1 and vm.jumped[-1:] == ['menu_stronghold'] and vm.closed, '인원 선택 버튼')
    set_roster(0, {pk: 10, ps: 15}); tx = load(); check('기본 인원 25명, 2개 병종' in tx and '순찰대 1: 편성 전 (기본 25명)' in tx and 'trp_phoenix_knight 0/10' in tx and ov(13) != -1 and ov(15) != -1, f'기본 인원 표시 {tx}')
    put(0, STATE=O.ST_WAIT); tx = load(); check('순찰대 1: 재편성 대기 (기본 25명, 현재 25명 가능, 15명부터 출동)' in tx, f'대기 줄 {tx}')
    put(0, STATE=O.ST_UNPAID); tx = load(); check('순찰대 1: 운영비 부족으로 대기 (기본 25명, 다음 정산에서 확인)' in tx and ov(13) == -1 and ov(15) != -1, '운영비 대기 줄')
    put(0, STATE=O.ST_WAIT, REST=vm.hours + 50); tx = load(); check('순찰대 1: 전멸 뒤 정비 중 (기본 25명, 50시간 뒤 출동, 편성을 누르면 바로)' in tx and ov(13) != -1, f'정비 줄 {tx}'); put(0, REST=0)
    set_roster(0, {pk: 9}); put(0, STATE=0); tx = load(); check('순찰대 1: 기본 인원 9명 (최소 10명이라야 출동)' in tx and ov(13) == -1, f'최소 인원 줄 {tx}'); set_roster(0, {pk: 10, ps: 15})
    put(0, STATE=0); click(15); panel(0); check(roster() == {} and rs(0, O.F_SIZE) == 0, '파티가 없으면 해산은 구성만 지움')
    set_roster(0, {t: 2 for t in range(100, 108)}); check('외 2개 병종' in load(), '여섯 개 넘는 병종'); set_roster(0, {pk: 10, ps: 15})
    a0 = rs(0, O.F_ANCHOR); click(11); check(rs(0, O.F_ANCHOR) == a0 and vm.opened[-1:] == ['prsnt_oso_pick'], '기준 거점은 고르기 화면(OSO_22)'); click(8); check(rs(0, O.F_MISSION) == 1, '임무 고르기')
    seen = []
    for _ in range(3):
        click(12); seen.append(rs(0, O.F_FAC))
    check(seen == [fc('fac_outlaws'), K2, fc('fac_outlaws')], f'적대 세력 차례로 {seen}')
    click(13); q = rs(0, O.F_PARTY); check(q and sum(vm.members[q].values()) == 25, '편성 버튼'); tx = load()
    check('순찰대 1: 임무 중 (세력 추적), 병력 25/25명 (건강 25), 포로 0명' in tx and ov(13) == -1 and ov(14) != -1 and ov(15) != -1, f'편성 뒤 {tx}')
    put(0, STATE=O.ST_REFILL, SAFE=N['p'].index('p_castle_1')); tx = load(); check(any('순찰대 1: p_castle_1 대피(강한 적) (세력 추적)' in x for x in tx), f'대피 줄 {tx}'); put(0, STATE=O.ST_ACTIVE, SAFE=0)
    click(6, 20); check(vm.parties[q]['rad'] == 20, '반경은 바로 적용'); click(14); check(rs(0, O.F_STATE) == O.ST_REFILL, '복귀 버튼')
    vm.pos[q] = 150; click(15); check(vm.g('oso_confirm') == 10, '해산 확인 패널')
    panel(1); check(vm.g('oso_confirm') == 0 and rs(0, O.F_STATE) == O.ST_REFILL, '취소')
    click(15); panel(0); check(rs(0, O.F_STATE) == O.ST_DISBAND and not vm.removed, '먼 곳 해산은 돌아온 뒤')
    setup(); q = form(); b = total(); click(15); panel(0); check(vm.removed == [q] and total() == b and roster() == {} and rs(0, O.F_SIZE) == 0, '요새 옆이면 바로 완전 해산')
    # P19 R4: 파티가 살아 있는 우리 순찰대가 아니면 거리 계산 없이 바로 완전 해체. 화면의 파티 확인도 틀까지
    for kind in ('전멸', '다른 부대가 쓰는 번호'):
        setup(); q = form(); vm.pos[q] = 150; vm.parties[q].update(dict(active=False) if kind == '전멸' else dict(pt=0)); m0 = dict(vm.members[q])
        tx = load(); check('순찰대 1: 편성 전 (기본 20명)' in tx and 'trp_phoenix_knight 0/10' in tx and not any('임무 중' in x for x in tx), f'{kind}: 줄·병종 표시 {tx}')
        click(15); vm.msgs = []; vm.dist = []; panel(0)
        check((rs(0, O.F_STATE), rs(0, O.F_PARTY), rs(0, O.F_SIZE)) == (0, 0, 0) and roster() == {} and vm.msgs == ['기사단 순찰대 1: 해산했습니다. 병력과 포로는 요새로 돌아왔습니다.']
              and (q, sh) not in vm.dist and vm.members[q] == m0 and not vm.removed and vm.g('oso_confirm') == 0, f'{kind}: 해산 확인 {rs(0, O.F_STATE)} {vm.msgs}')
        vm.msgs = []; vm.ops(tick); check(not vm.msgs, f'{kind}: 다음 판단에 알림 없음')
    vm.s('oso_lv_command', 2); click(O.OP_TILE + 8); check(vm.tslots[(T[O.STORE], O.OP_SEL_SLOT)] == 8, '칸 고르기(9번)'); tx = load(); check('순찰대 9: 지휘부 등급이 더 필요합니다' in tx, f'잠긴 칸 상태 {tx}'); vm.s('oso_lv_command', 3)
    click(O.OP_TILE + 1); check(vm.tslots[(T[O.STORE], O.OP_SEL_SLOT)] == 1, '칸 고르기'); click(16); check(vm.opened[-1:] == [O.HQ], '본부로')
    setup(g={pk: 50, ps: 80, xb: 100, T['trp_mercenary_swordsman']: 100})
    check(any(x.startswith('지금은 주둔군 임금이 무료입니다. 편성하면') for x in load()), '임금 무료가 끝난다는 안내')
    setup(); q = form(); check(f'예상 주간 기사단 순찰대 운영비 {w_} 디나르' in load(O.FINANCE), '재정 화면 운영비')
    # ---------------- P19 R23: 놓쳤던 변이(괄호 = OSO_17 8절 표의 번호)
    last = lambda: [vm.tslots.get((T[O.STORE], (lg() - 1) % cfg['log_size'] * 5 + O.LOG_SLOT + 1 + j), 0) for j in range(5)]  # noqa: E731
    hero = next(i for i in sorted(vm.level) if vm.flags.get(i, 0) & 16 and vm.level[i] <= 1 and i > 5)
    for fx in (131, 127):      # (T7-2·T7-4) 임무 재개: 목표를 지우고 바로 순찰 행동·대상
        q = ret_(O.ST_ACTIVE, MISSION=1, FAC=K2, RADIUS=50, fx=fx); vm.ops(tick); foe(903, 145, 5); put(0, TARGET=903); vm.pos[902] = 900; d = vm.parties[q]
        check((rs(0, O.F_STATE), d['beh'], d['obj']) == (O.ST_RETREAT, 1, sh), 'R23 후퇴 준비'); vm.msgs = []; n_ = lg(); vm.ops(tick)
        check((rs(0, O.F_STATE), rs(0, O.F_TARGET), d['beh'], d['obj'], d['rad'], ini(q)) == (O.ST_ACTIVE, 0, 3, t1, 50, 100) and not vm.msgs and lg() == n_, f'R23 임무 재개 {rs(0, O.F_TARGET)} {d}')
        vm.ops(tick); check((rs(0, O.F_TARGET), d['beh'], d['obj']) == (903, O.AI_ATTACK, 903), 'R23 다음 판단에 새 목표')
    setup(); q = form(); vm.pos[q] = 130; put(0, STATE=O.ST_DISBAND); vm.parties[q]['active'] = False; vm.msgs = []; n_ = lg(); vm.ops(tick)      # (W-12)
    check((rs(0, O.F_STATE), rs(0, O.F_SIZE), rs(0, O.F_PARTY), rs(0, O.F_REST), rs(0, O.F_STREAK)) == (0, 0, 0, 0, 0) and roster() == {} and lg() == n_ + 2 and last()[1] == 18
          and ['전멸' in m or '해산했습니다' in m for m in vm.msgs] == [True, True], f'R23 해산 복귀 중 전멸은 완전 해체 {rs(0, O.F_STATE)} {vm.msgs}')
    for st in (O.ST_REFILL, O.ST_DISBAND, O.ST_RECALL, O.ST_RETREAT):      # (A-1) 거리 2는 도착이 아님, 1은 도착
        for x_, arr in ((102, False), (98, False), (101, True)):
            setup(); q = form(); put(0, STATE=st); vm.pos[q] = x_; foe(902, 106, 500); vm.ops(tick)
            check((rs(0, O.F_STATE) != st) == arr, f'R23 도착 거리 {st} {x_}: 상태 {rs(0, O.F_STATE)}')
    for n_, st in ((10, O.ST_ACTIVE), (9, O.ST_WAIT)):      # (A-3) 채울 수 있는 인원 = 필요 인원(20명의 50%)
        setup(g={pk: n_}); vm.run('oso_op_defaults', 0); set_roster(0, {pk: 20}); q = 1001
        vm.parties[q] = dict(pt=ptid, slots={}, pris={}); vm.members[q] = {}; vm.companions[q] = 0; vm.pos[q] = 100; put(0, PARTY=q, STATE=O.ST_REFILL); b = total(); vm.ops(tick)
        check(rs(0, O.F_STATE) == st and total() == b and (vm.members[q] == {pk: 10} if n_ == 10 else vm.removed == [q]), f'R23 보충 재출동 경계 {n_}: 상태 {rs(0, O.F_STATE)}')
    for n_ in (101, 130, 400):      # (A-5) 한도를 넘은 주둔군으로 보충 복귀: 남은 한도는 0으로 본다
        q = full(n_, w=12); b = total(); c_ = vm.companions[sh]; vm.run('oso_op_home', 0)
        check(vm.members[q] == {pk: 20, rec: 30} and vm.wounded[(q, rec)] == 12 and vm.companions[sh] == c_ and total() == b, f'R23 한도를 넘은 주둔군 {vm.members[q]} {total()} {b}')
    for first in (True, False):      # (A-7) 넘는 인원 3, 부상 5: 넘는 몫에 부상 3, 나머지 2는 순찰대 몫
        for w_, fits in ((5, True), (5, False), (3, True), (2, True)):
            q = full(90); vm.wounded_first = first; vm.members[q] = {pk: 23}; vm.companions[q] = 23; vm.wounded[(q, pk)] = w_
            if not fits:
                vm.members[sh] = {pk: 100, ps: 300}; vm.companions[sh] = 400
            b = total(); vm.run('oso_op_home', 0)
            check(vm.members[q] == ({pk: 20} if fits else {pk: 23}) and total() == b and vm.wounded.get((q, pk), 0) == (0 if fits else 3) and not vm.members.get(N['p'].index(O.TEMP_PARTY)),
                  f'R23 넘는 인원의 부상 {first} {w_} {fits}: {vm.members[q]} {total()} {b}')
    setup(); q = form(); check(vm.parties[q]['slots'] == {0: 0, O.LORD_SLOT: -1, O.PATROL_TARGET_SLOT: 0}, f'R23 (F-6) 새 파티 슬롯 {vm.parties[q]["slots"]}')
    for x_ in (100, 101, 99):      # (N-4) 요새 옆에서 0명이 되면 파티 제거·상태 4
        setup(g={pk: 10}); q = form(r={pk: 10}); set_roster(0, {ps: 10}); vm.pos[q] = x_; vm.parties[q]['pris'] = {loot: 1}; b = total(); vm.run('oso_op_near', 0)
        check((rs(0, O.F_PARTY), rs(0, O.F_STATE)) == (0, O.ST_WAIT) and vm.removed == [q] and total() == b and vm.parties[sh]['pris'] == {loot: 1} and roster() == {ps: 10}, f'R23 맞추다 0명 {x_}: 상태 {rs(0, O.F_STATE)}')
    for x_, fill_ in ((102, False), (98, False), (101, True), (99, True)):      # (N-5) 거리 2에서는 보충 안 함
        setup(); q = form(); vm.pos[q] = x_; vm.members[q][pk] = 8; vm.companions[q] = 18; vm.ops(tick); check(vm.members[q][pk] == (10 if fill_ else 8), f'R23 요새 옆 거리 {x_}: {vm.members[q]}')
    for first in (True, False):      # (X-3·X-4·X-6) 전부 옮기기: 영웅은 남고, 포로는 1명 스택까지 옮기고 남기지 않음
        setup(); vm.wounded_first = first; q = 1001; vm.parties[q] = dict(pt=ptid, slots={}, pris={loot: 1, rec: 7, xb: 1}); vm.members[q] = {pk: 3, hero: 1, rec: 2}; vm.companions[q] = 6; vm.wounded[(q, rec)] = 1
        b = total(); vm.run('oso_xfer_all', q, sh)
        check(vm.members[q] == {hero: 1} and hero not in vm.members[sh] and total() == b and vm.wounded[(sh, rec)] == 1 and vm.parties[q]['pris'] == {} and vm.parties[sh]['pris'] == {loot: 1, rec: 7, xb: 1},
              f'R23 전부 옮기기 {vm.members[q]} {vm.parties[q]["pris"]} {vm.parties[sh]["pris"]}')
    for st in (O.ST_REFILL, O.ST_RETREAT, O.ST_DISBAND, O.ST_RECALL):
        setup(); q = form(); put(0, STATE=st); vm.pos[q] = 100; vm.parties[q]['pris'] = {loot: 1, rec: 3}; foe(902, 104, 500); vm.ops(tick)
        check(vm.parties[q]['pris'] == {} and vm.parties[sh]['pris'] == {loot: 1, rec: 3}, f'R23 도착({st}) 뒤 포로 복제 없음')
    q = full(40); vm.members[q][hero] = 1; vm.companions[q] += 1; b = total(); vm.run('oso_op_home', 0); check(vm.members[q] == {hero: 1, pk: 20} and total() == b, f'R23 보충 복귀에 낀 영웅은 남음 {vm.members[q]}')
    for d_, paid in ((0, True), (1, True), (-1, False)):      # (S-3) 자금 = 유지비 + 운영비면 납부
        setup(); vm.run('oso_upkeep'); u = vm.regs[0]; q = form(); vm.pos[q] = 130; vm.run('oso_op_cost'); c_ = vm.regs[0]; vm.s('oso_funds', u + c_ + d_); vm.day = 14; vm.ops(daily)
        check(c_ > 0 and vm.g('oso_funds') == (d_ if paid else c_ + d_) and rs(0, O.F_STATE) == (O.ST_ACTIVE if paid else O.ST_RECALL) and last()[1] == (20 if paid else 21) and last()[4] == c_,
              f'R23 운영비 경계 {d_}: {vm.g("oso_funds")} {rs(0, O.F_STATE)}')
    for what in (dict(active=False), dict(pt=0)):      # (S-8) 죽었거나 다른 틀의 파티는 운영비에 넣지 않음
        setup(); q = form(); vm.run('oso_op_cost'); check(vm.regs[0] > 0, 'R23 운영비 준비'); vm.parties[q].update(what); vm.run('oso_op_cost'); check(vm.regs[0] == 0, f'R23 운영비 {what}: {vm.regs[0]}')
        form(1, r={ps: 10}); vm.run('oso_troop_wage', ps); w1 = vm.regs[0] * 10 * op['upkeep_pct'] // 100; vm.run('oso_op_cost'); check(vm.regs[0] == w1, f'R23 살아 있는 쪽만 {vm.regs[0]} {w1}')
    for st, want, left in ((O.ST_REFILL, O.ST_WAIT, None), (O.ST_DISBAND, O.ST_NONE, None), (O.ST_RECALL, O.ST_UNPAID, None), (O.ST_RETREAT, O.ST_WAIT, None)):      # (O-1) 재건 중 복귀 도착: 병력·포로 인계
        setup(); q = form(); put(0, STATE=st); vm.s(O.REBUILD_VAR, 5); vm.pos[q] = 100; vm.parties[q]['pris'] = {loot: 4}; vm.wounded[(q, pk)] = 3; foe(902, 104, 500); b = total(); vm.ops(tick)
        check(total() == b and vm.parties[sh]['pris'] == {loot: 4} and vm.parties[q]['pris'] == {} and vm.wounded[(sh, pk)] == 3 and rs(0, O.F_STATE) == want
              and (vm.members[q] == left if left else vm.removed == [q]), f'R23 재건 중 도착 {st}: 상태 {rs(0, O.F_STATE)} {vm.parties[sh]["pris"]}')

    # ---------------- P19 R24: 순찰대 상태 x 사건의 빈칸. 지금 동작을 고정한다
    def snap(k=0):
        return [rs(k, f_) for f_ in range(O.OP_W)], roster(k), total(), copy.deepcopy(vm.parties.get(rs(k, O.F_PARTY), {})), vm.g('oso_funds')

    def at_(st, x_=130, **kw):
        """순찰대 1을 상태 st로(파티가 없는 상태면 없이). 준비 뒤 알림을 비운다."""
        setup(**kw); vm.s('oso_c_op_rest', 3); vm.hours = 1000
        if st in (O.ST_WAIT, O.ST_UNPAID):
            vm.run('oso_op_defaults', 0); set_roster(0, {pk: 10, ps: 10}); put(0, STATE=st); q_ = 0
        else:
            q_ = form(); put(0, STATE=st); vm.pos[q_] = x_; vm.parties[q_]['pris'] = {loot: 2}; vm.run('oso_op_set_ai', 0)
        vm.msgs = []; return q_
    # 파티 소멸 x 7
    q = at_(O.ST_RETREAT); r0 = roster(); vm.parties[q]['active'] = False; n_ = lg(); vm.ops(tick)
    check((rs(0, O.F_STATE), rs(0, O.F_PARTY), rs(0, O.F_REST), rs(0, O.F_STREAK), rs(0, O.F_SAFE)) == (O.ST_WAIT, 0, 1000 + 72, 1, 0) and roster() == r0 and lg() == n_ + 1 and last()[1] == 19
          and vm.msgs == ['기사단 순찰대 1: 전멸했습니다. 기본 인원은 남습니다.'], f'R24 파티 소멸 x 7: {rs(0, O.F_STATE)} {vm.msgs}')
    # 정산(미납) x 2·7: 운영비 복귀로
    for st in (O.ST_REFILL, O.ST_RETREAT):
        q = at_(st); vm.run('oso_upkeep'); vm.s('oso_funds', vm.regs[0]); b = total(); vm.day = 14; vm.ops(daily)
        check((rs(0, O.F_STATE), rs(0, O.F_PARTY), vm.g('oso_funds'), vm.g('oso_suspended')) == (O.ST_RECALL, q, 0, 0) and (vm.parties[q]['beh'], vm.parties[q]['obj'], ini(q)) == (1, sh, 100) and total() == b
              and any('운영비' in m and '모자라' in m for m in vm.msgs), f'R24 정산(미납) x {st}: {rs(0, O.F_STATE)}')
        vm.pos[q] = 100; vm.ops(tick); check((rs(0, O.F_STATE), rs(0, O.F_PARTY)) == (O.ST_UNPAID, 0) and total() == b and vm.parties[sh]['pris'] == {loot: 2}, f'R24 정산(미납) x {st} 도착')
    # A92: 미납 정산 때 재편성 대기(4)도 운영비 대기(5)로. 다음 정산에서 낼 수 있으면 다시 재편성 대기
    at_(O.ST_WAIT); r0 = roster(); vm.pos[form(1)] = 130; vm.run('oso_upkeep'); u = vm.regs[0]; vm.run('oso_op_rcost', 0); r1 = vm.regs[0]; vm.run('oso_op_cost'); c_ = vm.regs[0]; vm.s('oso_funds', u + c_ - 1); b = total(); vm.day = 14; vm.ops(daily)
    check((rs(0, O.F_STATE), rs(0, O.F_PARTY), rs(1, O.F_STATE)) == (O.ST_UNPAID, 0, O.ST_RECALL) and roster() == r0 and total() == b, f'A92 정산(미납) x 4 {rs(0, O.F_STATE)}')
    vm.s('oso_funds', 10 ** 6); vm.ops(tick); check(rs(0, O.F_STATE) == O.ST_UNPAID, 'A92 입금만으로는 나가지 않음')
    vm.ops(daily); check(rs(0, O.F_STATE) == O.ST_UNPAID, 'A92 같은 날 다시 정산하지 않음')
    vm.s('oso_funds', u + c_ + r1 - 1); vm.day = 21; vm.ops(daily); check((rs(0, O.F_STATE), rs(1, O.F_STATE)) == (O.ST_UNPAID, O.ST_REFILL), f'A92 한 주 운영비가 1 모자라면 그대로 {rs(0, O.F_STATE)}')
    vm.run('oso_op_cost'); vm.s('oso_funds', u + vm.regs[0] + r1); vm.day = 28; vm.ops(daily); check(rs(0, O.F_STATE) == O.ST_WAIT, 'A92 다음 정산에서 풀림'); vm.ops(tick); check(rs(0, O.F_STATE) == O.ST_ACTIVE, 'A92 풀린 뒤 출동')
    at_(O.ST_WAIT); vm.s('oso_funds', 10 ** 6); vm.pos[form(1)] = 130; vm.day = 14; vm.ops(daily); check((rs(0, O.F_STATE), rs(1, O.F_STATE)) == (O.ST_WAIT, O.ST_ACTIVE), 'A92 납부하면 재편성 대기 그대로')
    at_(O.ST_WAIT); vm.pos[form(1)] = 130; vm.run('oso_upkeep'); u = vm.regs[0]; vm.run('oso_op_cost'); vm.s('oso_funds', u + vm.regs[0]); vm.day = 14; vm.ops(daily); check((rs(0, O.F_STATE), rs(1, O.F_STATE), vm.g('oso_funds')) == (O.ST_WAIT, O.ST_ACTIVE, 0), 'A92 딱 맞게 내고 0이 남아도 재편성 대기 그대로')
    at_(O.ST_WAIT); vm.s('oso_funds', 0); vm.day = 14; vm.ops(daily); check(rs(0, O.F_STATE) == O.ST_WAIT and not any('운영비' in m for m in vm.msgs), 'A92 나가 있는 순찰대가 없으면 미납도 없음')
    at_(O.ST_WAIT); put(2, PARTY=0, STATE=O.ST_NONE); vm.pos[form(1)] = 130; vm.s('oso_funds', 0); vm.day = 14; vm.ops(daily); check(rs(2, O.F_STATE) == O.ST_NONE, 'A92 없는 순찰대는 그대로')
    for st in (O.ST_DISBAND, O.ST_NONE):      # 파티 없는 해산·없음은 건드리지 않음
        at_(O.ST_WAIT); put(0, STATE=st); vm.pos[form(1)] = 130; vm.s('oso_funds', 0); vm.day = 14; vm.ops(daily); check(rs(0, O.F_STATE) == st, f'A92 상태 {st}는 그대로 {rs(0, O.F_STATE)}')
    # 정산(납부) x 2·3·7: 그대로
    for st in (O.ST_REFILL, O.ST_DISBAND, O.ST_RETREAT):
        q = at_(st); vm.run('oso_upkeep'); u = vm.regs[0]; vm.run('oso_op_cost'); c_ = vm.regs[0]; b = snap(); vm.day = 14; vm.ops(daily); a = snap()
        check(a[:4] == b[:4] and vm.g('oso_funds') == 10 ** 6 - u - c_ and (vm.parties[q]['beh'], vm.parties[q]['obj']) == (1, sh), f'R24 정산(납부) x {st}: {a[0]} {b[0]}')
    # 기능 끔 x 4: 출동하지 않음
    at_(O.ST_WAIT); vm.s('oso_off', 1); b = snap(); vm.ops(tick); check(snap() == b and not vm.msgs, 'R24 기능 끔 x 4'); vm.s('oso_off', 0); vm.ops(tick); check(rs(0, O.F_STATE) == O.ST_ACTIVE, 'R24 다시 켜면 출동')
    # A93: 재건·정지·지휘부 등급 부족 x 2 도착: 전부 인계하고 재편성 대기. 조건이 풀리면 출동
    held = '기사단 순찰대 1: 효과 정지나 재건, 지휘부 등급 때문에 재편성을 기다립니다. 병력은 주둔군에 있습니다.'
    for kw in ({O.REBUILD_VAR: 5}, dict(oso_suspended=1), dict(oso_lv_command=0)):
        q = at_(O.ST_REFILL, 100); [vm.s(a_, b_) for a_, b_ in kw.items()]; vm.wounded[(q, ps)] = 4; vm.members[q][xb] = 3; vm.companions[q] += 3; b = total(); r0 = roster(); n_ = lg(); vm.ops(tick)
        check((rs(0, O.F_STATE), rs(0, O.F_PARTY)) == (O.ST_WAIT, 0) and vm.removed == [q] and vm.wounded[(sh, ps)] == 4 and vm.parties[sh]['pris'] == {loot: 2} and total() == b and roster() == r0
              and vm.msgs == [held] and lg() == n_ + 1 and last()[1] == 23 and not vm.members.get(N['p'].index(O.TEMP_PARTY)), f'A93 {kw} x 2 도착 {rs(0, O.F_STATE)} {vm.msgs}')
        vm.msgs = []; vm.ops(tick); check(rs(0, O.F_STATE) == O.ST_WAIT and not vm.msgs, f'A93 {kw} 다음 판단에도 대기')
        vm.s(O.REBUILD_VAR, 0); vm.s('oso_suspended', 0); vm.s('oso_lv_command', 3); vm.wounded.clear(); vm.ops(tick); check(rs(0, O.F_STATE) == O.ST_ACTIVE, f'A93 {kw} 풀리면 출동 {rs(0, O.F_STATE)}')
    for lv_, k_, st in ((1, 2, O.ST_ACTIVE), (1, 3, O.ST_WAIT), (2, 5, O.ST_ACTIVE), (2, 6, O.ST_WAIT), (3, 9, O.ST_ACTIVE)):      # 허용 수 경계
        setup(); q = form(k_); put(k_, STATE=O.ST_REFILL); vm.pos[q] = 100; vm.s('oso_lv_command', lv_); b = total(); vm.ops(tick); check(rs(k_, O.F_STATE) == st and total() == b, f'A93 지휘부 {lv_}등급 순찰대 {k_ + 1}: {rs(k_, O.F_STATE)}')
    q = at_(O.ST_REFILL, 100); vm.members[sh] = {}; vm.companions[sh] = 0; vm.members[q] = {pk: 1}; vm.companions[q] = 1; vm.ops(tick); check(rs(0, O.F_STATE) == O.ST_WAIT and len(vm.msgs) == 1 and '채울 병력이 모자라' in vm.msgs[0], f'A93 병력 부족 문구는 그대로 {vm.msgs}')
    q = at_(O.ST_RECALL, 100); vm.s('oso_suspended', 1); vm.ops(tick); check(rs(0, O.F_STATE) == O.ST_UNPAID and len(vm.msgs) == 1 and '운영비' in vm.msgs[0], f'A93 운영비 복귀 문구는 그대로 {vm.msgs}')
    for kw in (dict(oso_suspended=1), {O.REBUILD_VAR: 5}):      # 요새 옆 보충(임무 중)은 그대로
        q = at_(O.ST_ACTIVE, 101); [vm.s(a_, b_) for a_, b_ in kw.items()]; vm.members[q][pk] = 8; vm.companions[q] = 18; vm.ops(tick); check(rs(0, O.F_STATE) == O.ST_ACTIVE and vm.members[q][pk] == 10, f'A93 임무 중 {kw}')
    # 강한 적 접근 x 5: 변화 없음
    for x_ in (100, 101, 108):
        at_(O.ST_UNPAID); foe(902, x_, 500); b = snap(); n_ = lg(); vm.ops(tick); vm.ops(tick); check(snap() == b and lg() == n_ and not vm.msgs and not vm.removed, f'R24 강한 적 접근 x 5: 거리 {x_ - 100}')
    # 해산 버튼 x 4·5·7: 파티 없으면 구성 삭제, 있으면 해산 복귀(요새 옆이면 바로 해산)
    for st in (O.ST_WAIT, O.ST_UNPAID):
        at_(st); b = total(); click(15); check(vm.g('oso_confirm') == 10 and rs(0, O.F_STATE) == st, f'R24 해산 버튼 x {st}: 패널'); panel(0)
        check((rs(0, O.F_STATE), rs(0, O.F_SIZE), rs(0, O.F_PARTY), vm.g('oso_confirm')) == (0, 0, 0, 0) and roster() == {} and total() == b and not vm.removed and last()[1] == 18, f'R24 해산 버튼 x {st}')
    q = at_(O.ST_RETREAT, 150); r0 = roster(); click(15); panel(0)
    check((rs(0, O.F_STATE), rs(0, O.F_PARTY)) == (O.ST_DISBAND, q) and roster() == r0 and (vm.parties[q]['beh'], vm.parties[q]['obj'], ini(q)) == (1, sh, 100) and not vm.removed, 'R24 해산 버튼 x 7: 해산 복귀')
    q = at_(O.ST_RETREAT, 101); b = total(); click(15); panel(0)
    check((rs(0, O.F_STATE), rs(0, O.F_PARTY)) == (0, 0) and roster() == {} and vm.removed == [q] and total() == b and vm.parties[sh]['pris'] == {loot: 2}, 'R24 해산 버튼 x 7: 요새 옆이면 바로')
    # 편성 버튼 x 7: 거부(화면에 버튼이 없고, 스크립트도 거부)
    q = at_(O.ST_RETREAT); b = snap(); load(); check(ov(13) == -1 and ov(14) == -1 and ov(15) != -1, 'R24 편성 버튼 x 7: 버튼 없음'); vm.msgs = []; vm.run('oso_op_form', 0)
    check(vm.regs[0] == 0 and snap() == b and len(vm.msgs) == 1 and vm.msgs[0].startswith('편성할 수 없습니다') and len([x for x in vm.parties.values() if x['pt'] == ptid]) == 1, f'R24 편성 버튼 x 7: 거부 {vm.msgs}')
    # 인원 선택 저장 x 2·4·7: 기본 인원만 바뀐다. 복귀·후퇴 중에는 요새 옆에서 저장해도 바로 맞추지 않는다(A97)
    for st in (O.ST_REFILL, O.ST_WAIT, O.ST_RETREAT):
        for x_ in (130, 101):
            at_(st, x_); b = snap(); open_(); vm.members[R] = {xb: 12}; vm.companions[R] = 12; vm.ops(head); a = snap()
            want = list(b[0]); want[O.F_SIZE] = 12
            check(a == (want, {xb: 12}, *b[2:]) and vm.mainp == 0 and vm.opened[-1:] == [O.OPATROL] and last()[1] == 22, f'R24 인원 선택 저장 x {st} 거리 {x_ - 100}: {a[0]} {want}')

    # ---------------- P19 R25: 여러 시간에 걸쳐 적이 다가오는 시험
    HOME = (O.ST_REFILL, O.ST_DISBAND, O.ST_RECALL)
    # 한 판단의 상태 변화 -> (기록 종류, 알림 조각). 여기 없는 변화는 결함. 대피 거점이 새로 정해진 판단은 (26, 대피)
    MOVES = {(1, 1): None, (1, 2): (17, '요새로 돌아옵니다'), (1, 4): None, (1, 7): None, (7, 7): None, (7, 1): None, (7, 4): (25, '강한 적을 피해 요새로'), (2, 2): None, (2, 1): (0, '포로 인계'), (2, 4): (23, '재편성을 기다립니다'),
             (3, 3): None, (3, 0): (18, '해산했습니다'), (6, 6): None, (6, 5): (23, '운영비를 낼 수 있을 때까지'), (4, 4): None, (4, 1): (16, '편성했습니다'), (5, 5): None, (0, 0): None}

    def prisoners():
        return sum(sum(d_['pris'].values()) for q_, d_ in vm.parties.items() if q_ == sh or d_['pt'] == ptid and d_.get('active', True))

    def march(foe_, hours, ve, vq, gone, what):
        """hours시간 동안 적 foe_는 순찰대 쪽으로 ve씩(gone시간 뒤에는 멀리 떠남), 순찰대는 목적지 쪽으로 vq씩 움직이고 시간마다 판단과 불변식을 본다 → 시간마다 (상태, 대피 거점)"""
        step = lambda a_, b_, v_: b_ if abs(a_ - b_) <= v_ else a_ + (v_ if b_ > a_ else -v_)  # noqa: E731
        seen = []
        for h in range(hours):
            vm.hours += 1; q_ = rs(0, O.F_PARTY); d_ = vm.parties.get(q_) if q_ else None
            if h >= gone:
                vm.pos[foe_] = 900
            elif d_:
                vm.pos[foe_] = step(vm.pos[foe_], vm.pos[q_], ve)
            if d_:
                vm.pos[q_] = step(vm.pos[q_], vm.pos[d_['obj']], vq)
            s0, safe0, n0, b, p0 = rs(0, O.F_STATE), rs(0, O.F_SAFE), lg(), total(), prisoners(); vm.msgs = []; vm.ops(tick)
            st, safe, q_ = rs(0, O.F_STATE), rs(0, O.F_SAFE), rs(0, O.F_PARTY); d_ = vm.parties.get(q_, {}); w_ = f'R25 {what}, {h + 1}시간, 상태 {s0} -> {st}'
            check(total() == b and prisoners() == p0, f'{w_}: 병력·포로 합계 {total()} {b} {prisoners()} {p0}')
            check((s0, st) in MOVES, f'{w_}: 없는 변화'); check(safe == 0 or st in HOME, f'{w_}: 대피 거점 {safe}')
            kinds = [vm.tslots[(T[O.STORE], j % cfg['log_size'] * 5 + O.LOG_SLOT + 2)] for j in range(n0, lg())]
            k_, m_ = (26, '대피합니다') if safe and safe != safe0 and st in HOME else MOVES.get((s0, st)) or (0, '')
            check(kinds == ([k_] if k_ else []) and (len(vm.msgs) == 1 and m_ in vm.msgs[0] if m_ else not vm.msgs), f'{w_}: 기록 {kinds} 알림 {vm.msgs}')
            check((q_ > 0) == (st not in (O.ST_NONE, O.ST_WAIT, O.ST_UNPAID)) and (not q_ or d_.get('active', True) and d_['pt'] == ptid), f'{w_}: 파티 {q_}')
            if q_:
                tg = rs(0, O.F_TARGET); act = (d_['beh'], d_['obj'], ini(q_))
                want = {O.ST_ACTIVE: (O.AI_ATTACK, tg, 100) if tg else (3, t1, 100), O.ST_RETREAT: (1, sh, 100)}.get(st, (1, safe, 0) if safe else (1, sh, 100))
                check(act == want, f'{w_}: 행동·목적지 {act} != {want}')
            seen.append((st, safe))
        return seen
    for st in (O.ST_ACTIVE, O.ST_REFILL, O.ST_DISBAND, O.ST_RECALL):
        for fac_ in (K1, K2):
            for fx, ve, vq, gone in ((150, 6, 1, 99), (139, 4, 3, 99), (142, 5, 2, 99), (145, 2, 4, 99), (145, 4, 1, 6)):
                what = f'처음 상태 {st}, 거점 {"우호" if fac_ == K1 else "적"}, 적 {fx - 130} 밖에서 {ve}씩, 순찰대 {vq}씩'
                q = ret_(st, fx=fx, fac_=fac_); vm.wounded[(q, pk)] = 2; vm.parties[q]['pris'] = {loot: 3}; vm.run('oso_op_set_ai', 0); seen = march(902, 12, ve, vq, gone, what)
                # 시험이 빈 껍데기가 아닌지: 빠른 적에게는 후퇴가 이어지고, 우호 거점이 있으면 대피한다
                if ve > vq and st == O.ST_ACTIVE:
                    check(sum(x == y == (O.ST_RETREAT, 0) for x, y in zip(seen, seen[1:])) >= 1, f'R25 {what}: 임무 중 후퇴가 이어짐 {seen}')
                elif ve > vq:
                    check(any(x[1] for x in seen) == (fac_ == K1) and (gone > 12 or seen[-1][1] == 0), f'R25 {what}: 대피 {seen}')


# ---------------------------------------------------------------- 3-P15. 하사관 승급·자동 보충
def vm_p15_tests(out, cfg):
    print('[3-P15] 해석기: 하사관 -> 기사 승급, 자동 보충, 화면')
    vm = VM(out); T = vm.trp; P = {}
    for f, w, ops in pa.walk(out):
        if f == 'presentations' and w in (O.RECRUIT, O.PROMOTE):
            P.setdefault(w, []).append(ops)
    daily = [ops for f, w, ops in pa.walk(out) if f == 'simple_triggers'][-2]
    sh, mp, fac, rcf = vm.N['p'].index(O.SH), vm.N['p'].index('p_main_party'), cfg['facilities'], cfg['recruit']
    pk, ps, rec = T['trp_phoenix_knight'], T['trp_phoenix_squire'], T['trp_rav_recruit']
    ov = lambda slot: vm.tslots[(T[O.STORE], slot)]  # noqa: E731

    def setup(funds=10 ** 6, g=None, w=0, party=0):
        world(vm, pk); vm.s('oso_version', 3); vm.s('oso_funds', funds); vm.day = 10; vm.s('oso_last_day', 10); vm.msgs = []
        for f in O.FACILITIES:
            vm.s(f'oso_lv_{f}', fac[f]['start'])
        q = sh if party else mp; g = dict(g if g is not None else {ps: 20, pk: 3}); vm.members = {sh: {}, mp: {}}; vm.companions = {sh: 0, mp: 0}
        vm.members[q] = g; vm.companions[q] = sum(g.values()); vm.wounded = {(q, ps): w}; vm.s('oso_pm_party', party); vm.s('oso_confirm', 0)
        vm.s('players_kingdom', 0); vm.parties = {sh: dict(pt=-1, slots={}, pris={})}; return q

    def wage(t):
        vm.run('oso_troop_wage', t); return vm.regs[0]
    logk = lambda: [vm.tslots.get((T[O.STORE], (vm.tslots.get((T[O.STORE], O.LOG_SLOT), 0) - 1) * 5 + O.LOG_SLOT + 1 + j), 0) for j in range(5)]  # noqa: E731
    load = lambda n: (vm.overlays.clear(), setattr(vm, 'next_ov', 0), setattr(vm, 'opened', []), vm.ops(P[n][0]), [o[1] for o in vm.overlays.values() if o[1]])[-1]  # noqa: E731
    # 1. 하사관 → 기사: 차액, 건강만, 부상·합계 보존, 자금·장부·기록
    setup(); c = wage(pk) * rcf['wage_mul_knight'] - wage(ps) * rcf['wage_mul_sergeant']; assert c > 1
    for party in (0, 1):
        q = setup(w=4, party=party); vm.run('oso_squire_plan'); check([vm.regs[k] for k in range(30, 35)] == [ps, pk, 16, c, 16], f'계획 {[vm.regs[k] for k in range(30, 35)]}')
        vm.run('oso_squire_do', 5); check(vm.members[q] == {ps: 15, pk: 8} and vm.wounded[(q, ps)] == 4 and vm.g('oso_funds') == 10 ** 6 - 5 * c and vm.g('oso_wk_out') == 5 * c
                                          and logk() == [10, O.LOG_KINDS['line'], pk, 5, 5 * c] and vm.members[mp if party else sh] == {}, f'승급 {vm.members} {logk()}')
        vm.run('oso_squire_do', 999); check(vm.members[q] == {ps: 4, pk: 19} and vm.wounded[(q, ps)] == 4, '건강 인원까지만')
        vm.run('oso_squire_do', 1); check(vm.members[q] == {ps: 4, pk: 19}, '부상병은 승급하지 않음')
    for funds, n in ((c * 3 - 1, 2), (c * 3, 3), (c - 1, 0)):
        q = setup(funds); vm.run('oso_squire_do', 10); check(vm.members[q].get(pk) == 3 + n and vm.g('oso_funds') == funds - n * c, f'자금 {funds}: {n}명')
    q = setup(); vm.run('oso_squire_do', 0); vm.run('oso_squire_do', -3); check(vm.members[q] == {ps: 20, pk: 3} and vm.g('oso_funds') == 10 ** 6, '0명 이하는 무변경')
    q = setup(); vm.s('oso_off', 1); vm.run('oso_squire_do', 3); check(vm.members[q] == {ps: 20, pk: 3}, '꺼져 있으면 거부')
    q = setup(); vm.s(O.REBUILD_VAR, 3); vm.run('oso_squire_do', 3); check(vm.members[q] == {ps: 20, pk: 3}, '재건 중에는 거부')
    setup(); vm.s('oso_c_rc_knight', 50); w1, w2 = wage(pk), wage(ps); vm.run('oso_squire_plan'); check(vm.regs[33] == w1 * 50 - w2 * rcf['wage_mul_sergeant'], '배수 설정을 따름')
    setup(); vm.s('oso_c_rc_knight', 1); vm.s('oso_c_rc_sergeant', 1000); vm.run('oso_squire_plan'); check(vm.regs[33] == 1, '차액이 0 이하면 1 디나르')
    # 2. 승급소 화면
    pm = lambda k: O.PM_UI + k  # noqa: E731
    q = setup(); vm.s('oso_pm_tab', 0); vm.s('oso_pm_row', 0); tx = load(O.PROMOTE); check(f'trp_phoenix_squire -> trp_phoenix_knight: 건강 20명, 1명 {c} 디나르' in tx and ov(pm(6)) != -1, f'하사관 줄 {tx}')
    vm.ops(P[O.PROMOTE][2], ov(pm(28))); check(vm.g('oso_pm_row') == 2 and vm.opened[-1:] == [O.PROMOTE], '줄 고르기')
    tx = load(O.PROMOTE); check(ov(pm(6)) == -1 and ov(pm(15)) != -1, '지불 방식 없음'); vm.ops(P[O.PROMOTE][2], ov(pm(10))); tx = load(O.PROMOTE)
    check(vm.g('oso_pm_qty') == 5 and f'합계 {5 * c} 디나르, 이 단계 최대 20명' in tx, f'수량 {tx}'); vm.ops(P[O.PROMOTE][2], ov(pm(15))); check(vm.g('oso_confirm') == 12, '실행 -> 확인 패널')
    tx = load(O.PROMOTE); check(f'trp_phoenix_squire 5명을 trp_phoenix_knight(으)로 승급합니다.^비용 {5 * c} 디나르 (기사단 자금 1000000 -> {10 ** 6 - 5 * c})' in tx, f'패널 {tx}')
    vm.ops(P[O.PROMOTE][2], ov(O.CONFIRM_SLOTS[1])); check(vm.members[q] == {ps: 20, pk: 3} and vm.g('oso_confirm') == 0, '취소'); vm.s('oso_confirm', 12); load(O.PROMOTE)
    vm.ops(P[O.PROMOTE][2], ov(O.CONFIRM_SLOTS[0])); check(vm.members[q] == {ps: 15, pk: 8} and vm.g('oso_confirm') == 0, '확인 -> 승급')
    vm.s('oso_funds', 0); tx = load(O.PROMOTE); check(any('승급할 수 있는 하사관이 없습니다' in x for x in tx) and ov(pm(15)) == -1, '자금 0')
    setup(g={ps: 5}); vm.s('oso_pm_tab', 1); vm.s('oso_pm_row', 2); vm.s('oso_pm_qty', 1); load(O.PROMOTE); check(ov(pm(28)) == -1, '원본 계열 탭에는 없음')
    vm.s('oso_confirm', 5); load(O.PROMOTE); vm.ops(P[O.PROMOTE][2], ov(O.CONFIRM_SLOTS[0])); check(vm.members[mp] == {ps: 5}, '원본 계열 탭 실행과 섞이지 않음')
    # 3. 자동 보충
    setup(); cs = wage(ps) * rcf['wage_mul_sergeant']

    def ar(on=1, target=400, day=10, mn=10000, **kw):
        setup(party=1, **kw)
        for k, x in (('on', on), ('target', target), ('day', day), ('min', mn)):
            vm.s(f'oso_ar_{k}', x)
        return vm.members[sh]
    m = ar(); vm.run('oso_auto_recruit'); check(m[ps] == 30 and vm.companions[sh] == 33 and vm.g('oso_funds') == 10 ** 6 - 10 * cs and vm.g('oso_wk_out') == 10 * cs
                                                and logk() == [10, O.LOG_KINDS['auto_recruit'], ps, 10, 10 * cs] and vm.msgs == [f'자동 보충: 주둔군에 trp_phoenix_squire 10명, 비용 {10 * cs} 디나르'], f'하루 10명 {m} {logk()} {vm.msgs}')
    for nm, kw, n in (('목표까지', dict(target=26), 3), ('목표 도달', dict(target=23), 0), ('목표보다 많음', dict(target=5), 0), ('하루 0', dict(day=0), 0), ('꺼짐', dict(on=0), 0),
                      ('남겨 둘 자금', dict(funds=10000 + 4 * cs), 4), ('한 명 값 모자람', dict(funds=10000 + cs - 1), 0), ('남겨 둘 자금 아래', dict(funds=500), 0),
                      ('주둔 한도', dict(target=9999, day=999, g={rec: 398}, funds=10 ** 8), 2)):
        m = ar(**kw); f0 = vm.g('oso_funds'); a = m.get(ps, 0); vm.run('oso_auto_recruit'); check(m.get(ps, 0) - a == n and vm.g('oso_funds') == f0 - n * cs and bool(vm.msgs) == (n > 0), f'자동 보충 {nm}: {m.get(ps, 0) - a} != {n}')
    for nm, v_, x in (('정지', 'oso_suspended', 1), ('기능 꺼짐', 'oso_off', 1), ('재건', O.REBUILD_VAR, 3)):
        m = ar(); vm.s(v_, x); vm.run('oso_auto_recruit'); check(m[ps] == 20, f'자동 보충 없음: {nm}')
    m = ar(); vm.day = 12; vm.ops(daily); check(m[ps] == 40, f'매일 처리에서 하루씩(2일) {m}')
    m = ar(); vm.s('oso_c_rc_sergeant', 1); vm.run('oso_auto_recruit'); check(10 ** 6 - vm.g('oso_funds') == 10 * wage(ps), '모집 배수 설정')
    # 순찰대 보충이 먼저: 재편성 대기 순찰대가 먼저 하사관을 데려간 뒤 빈 만큼 모집
    m = ar(target=25, day=50); vm.s('oso_lv_command', 1); vm.pos = {**{i: 100000 for i in range(vm.N['p'].index('p_town_1'), vm.N['p'].index('p_salt_mine'))}, sh: 100}
    vm.s('oso_c_op_rest', 0); vm.run('oso_op_defaults', 0)
    for k, x in ((O.RS_BASE, 1), (O.RS_BASE + 1, ps), (O.RS_BASE + 2, 10), (O.OP_BASE + O.F_SIZE, 10), (O.OP_BASE + O.F_STATE, O.ST_WAIT)):
        vm.tslots[(T[O.OPS], k)] = x
    q0 = vm.tslots.get((T[O.OPS], O.OP_BASE), 0)
    vm.run('oso_auto_recruit'); q0 = vm.tslots.get((T[O.OPS], O.OP_BASE), 0); check(vm.companions[sh] == 25 and m[ps] == 22 and q0 and vm.members[q0] == {ps: 10}, f'순찰대가 먼저 {m}')
    # 4. 모집소 화면
    ar(on=0, g={pk: 50, ps: 80, T['trp_mercenary_armcrossbow']: 100, T['trp_mercenary_swordsman']: 100}); tx = load(O.RECRUIT)
    check('끔 (누르면 켬)' in tx and '주둔군 330명, 목표 400명, 하루 10명, 남겨 둘 자금 10000 디나르' in tx and '지금은 주둔군 임금이 무료입니다. 보충하면 매주 임금이 붙습니다.' in tx, f'모집소 {tx}')
    vm.ops(P[O.RECRUIT][2], ov(53)); check(vm.g('oso_ar_on') == 1 and vm.opened[-1:] == [O.RECRUIT], '켜기'); tx = load(O.RECRUIT); check('켬 (누르면 끔)' in tx, '켜짐 표시')
    for slot, k, x, want in ((54, 'target', 450, 450), (54, 'target', 0, 1), (54, 'target', 10 ** 6, 10000), (55, 'day', 7, 7), (55, 'day', 5000, 1000), (56, 'min', 123456, 123456), (56, 'min', -1, 0)):
        vm.ops(P[O.RECRUIT][2], ov(slot), x); check(vm.g(f'oso_ar_{k}') == want, f'입력 {k} {x}')
    check(vm.overlays[ov(57)][1] == '주둔군 330명, 목표 10000명, 하루 1000명, 남겨 둘 자금 0 디나르', '입력하면 현재 값 줄 갱신')
    ar(); check(not any('임금이 무료' in x for x in load(O.RECRUIT)), '유료면 안내 없음'); vm.s('oso_confirm', 1); vm.s('oso_rc_qty', 1); load(O.RECRUIT); check(all(ov(k) == -1 for k in range(53, 58)), '패널이 뜨면 본문 없음')


# ---------------------------------------------------------------- 3-P16. 상점 지불·말 상한·대화·훈련 담당자
def vm_p16_tests(out, cfg):
    print('[3-P16] 해석기: 상점 지불, 말 값 상한, 관리인 대화, 훈련 담당자')
    import uis_patch as U
    vm = VM(out); T, N = vm.trp, vm.N; P = {}
    for f, w, ops in pa.walk(out):
        if f == 'presentations' and w in (O.TRAINING, O.FACILITY):
            P.setdefault(w, []).append(ops)
    head = next(ops for f, w, ops in pa.walk(out) if f == 'menus' and w == 'menu_stronghold')
    sh, mp, fac = N['p'].index(O.SH), N['p'].index('p_main_party'), cfg['facilities']
    pk, pl = T['trp_phoenix_knight'], T['trp_player']; ov = lambda k: vm.tslots[(T[O.STORE], k)]  # noqa: E731
    us = lambda k: vm.tslots.get((T[U.T], U.SLOT[k]), 0)  # noqa: E731
    load = lambda n: (vm.overlays.clear(), setattr(vm, 'next_ov', 0), setattr(vm, 'opened', []), vm.ops(P[n][0]), [o[1] for o in vm.overlays.values() if o[1]])[-1]  # noqa: E731

    def setup(**lv):
        world(vm, pk); vm.s('oso_version', 3); vm.s('oso_funds', 1000); vm.gold = 500; vm.day = 10; vm.msgs = []
        for f in O.FACILITIES:
            vm.s(f'oso_lv_{f}', lv.get(f, fac[f]['start']))
        vm.members = {sh: {pk: 10}, mp: {}}; vm.companions = {sh: 10, mp: 0}; vm.parties = {sh: dict(pt=-1, slots={}, pris={})}
    # 1. 지불(A80)
    setup(); vm.run('uis_balance', 0); check(vm.regs[0] == 500, '잔액: 소지금'); vm.run('uis_balance', 1); check(vm.regs[0] == 1000, '잔액: 기사단 자금')
    vm.tslots[(T[U.T], U.SLOT['lock'])] = 2; vm.run('uis_pay', 1, 300)
    check(vm.regs[0] == 1 and vm.g('oso_funds') == 700 and vm.g('oso_wk_out') == 300 and vm.gold == 500 and [vm.tslots[(T[O.STORE], O.LOG_SLOT + 1 + j)] for j in range(5)] == [10, 28, 0, 2, 300], '자금 지불·장부·기록')
    vm.run('uis_pay', 1, 701); check(vm.regs[0] == 0 and vm.g('oso_funds') == 700 and vm.gold == 500 and vm.g('oso_wk_out') == 300, '자금이 모자라면 무변경')
    vm.run('uis_pay', 1, 700); check(vm.regs[0] == 1 and vm.g('oso_funds') == 0, '딱 맞는 자금')
    vm.run('uis_pay', 0, 200); check(vm.regs[0] == 1 and vm.gold == 300 and vm.g('oso_funds') == 0, '소지금 지불')
    # 2. 상점 열기 인자(A80·A81)
    for k, lv, cap in (('stable', 1, 3000), ('stable', 2, 0), ('supply', 1, 0), ('supply', 2, 0)):
        setup(**{k: lv}); vm.tslots[(T[U.T], U.SLOT['pay'])] = 1; vm.tslots[(T[U.T], U.SLOT['cap'])] = 77; vm.run('oso_open_shop', O.FACILITIES.index(k) + 1)
        check((us('funds'), us('pay'), us('cap')) == (1, 0, cap) and vm.opened == [U.PRSNT], f'{k} {lv}등급 인자 {us("funds"), us("pay"), us("cap")}')
    setup(stable=1); vm.s('oso_c_stable_cap', 1234); vm.run('oso_open_shop', 5); check(us('cap') == 1234, '말 상한 설정값')
    for lv, c, want in ((1, 3000, '말 상점 1단계 (값 3000 이하의 말)'), (1, 0, '말 상점 1단계 (값 제한 없음)'), (2, 3000, '말 상점 2단계 (값 제한 없음, 10% 할인)')):
        setup(); vm.s('oso_c_stable_cap', c); vm.run('oso_fac_effect', 5, lv); check(vm.strs[4] == want, f'효과 문구 {vm.strs[4]}')
    # 3. 관리인 대화(A82)
    t = next(x.split() for x in read_lines(os.path.join(out, 'conversation.txt')) if x.split()[:1] == [O.DLG_ID])
    cond, j = parse_block(t, 3); cons, e = parse_block(t, j + 2); check(t[j].translate(_RESTORE).encode('latin-1').decode('utf-8').replace('_', ' ').replace('{!}', '') == '기사단 본부를 열어 주게.' and t[j + 1] == '6', f'대화 글·다음 상태 {t[j + 1]}')
    setup(); check(vm.cond(cond), '사용 가능하면 보임'); vm.s('oso_off', 1); check(not vm.cond(cond), '꺼져 있으면 없음'); setup(); vm.s(O.REBUILD_VAR, 3); check(not vm.cond(cond), '재건 중에는 없음')
    setup(); check([REV[c & 0x3FFFFFFF] for c, _ in cons] == ['troop_set_slot', 'jump_to_menu', 'finish_mission'], '대화 결과 연산'); vm.ops(cons[:2])
    check(ov(O.HQ_REQ) == 1 and vm.jumped == ['menu_stronghold'], '요청 + 요새 메뉴'); vm.opened = []; vm.ops(head); check(vm.opened == [O.HQ] and ov(O.HQ_REQ) == 0, '메뉴 머리가 본부를 엶')
    vm.opened = []; vm.ops(head); check(vm.opened == [], '한 번만')
    # 4. 훈련 담당자(A85)
    heroes = [i for i in sorted(vm.level) if vm.flags.get(i, 0) & 16 and i > 5 and i != pl][:4]; h1, h2, h3, h4 = heroes
    sk = [x.split()[0] for x in read_lines(os.path.join(out, 'skills.txt')) if x.startswith('skl_')].index('skl_trainer'); xp = fac['training']['xp_per_level']

    def setup4():
        setup(training=2); vm.members[mp] = {pl: 1, h1: 1, pk: 30, h2: 1, h3: 1}
        for h in (h1, h3, h4, pl):
            vm.tslots[(h, 2)] = 5
        vm.skill = {sk: 6, (19 << TAG_SHIFT) | sk: 6}
    setup4(); vm.run('oso_trainer'); check((vm.regs[0], vm.regs[2]) == (0, 0), '담당자 없음'); vm.run('oso_train'); check(vm.xp == [(sh, 2 * xp, 0)], '담당자 없으면 그대로')
    setup4(); vm.s('oso_tr_npc', h1); vm.run('oso_trainer'); check([vm.regs[k] for k in (0, 1, 2)] == [30, 6, 1], f'담당자 {[vm.regs[k] for k in (0, 1, 2)]}'); vm.run('oso_train'); check(vm.xp == [(sh, 2 * xp * 130 // 100, 0)], f'경험치 +30% {vm.xp}')
    vm.s('oso_c_training_npc', 10); vm.run('oso_trainer'); check(vm.regs[0] == 60, '설정값')
    setup4(); vm.s('oso_tr_npc', h4); vm.run('oso_trainer'); check([vm.regs[k] for k in (0, 1, 2)] == [0, 0, 0], '부대에 없으면 0'); vm.run('oso_train'); check(vm.xp == [(sh, 2 * xp, 0)], '부대에 없으면 그대로')
    setup4(); tx = load(O.TRAINING); check('훈련 담당자: 없음 (부대의 동료를 정하면 훈련 경험치가 늘어남)' in tx, f'화면 없음 {tx}'); seen = []
    for _ in range(4):
        load(O.TRAINING); vm.ops(P[O.TRAINING][2], ov(O.TR_UI + 12)); seen.append(vm.g('oso_tr_npc')); check(vm.opened[-1:] == [O.TRAINING], '다시 그림')
    check(seen == [h1, h3, 0, h1], f'동료만 차례로, 끝은 없음 {seen}')
    tx = load(O.TRAINING); check(f'훈련 담당자: {N["trp"][h1]} (훈련 기술 6, 경험치 +30%)' in tx, f'화면 담당자 {tx}')
    qs = oso_strings(out); check(qs.get('cl_training_npc') == '담당자 훈련 기술 1당 경험치 +%', f'W8 수치 설정 이름 {qs.get("cl_training_npc")}')
    check(not [k for k, t in qs.items() if '스킬' in t], f'W8 게임 이름은 기술: {[k for k, t in qs.items() if "스킬" in t]}')
    vm.members[mp] = {pl: 1, h3: 1}; tx = load(O.TRAINING); check(f'훈련 담당자: {N["trp"][h1]} (부대에 없어 효과 없음)' in tx, '화면: 부대에 없음')
    vm.ops(P[O.TRAINING][2], ov(O.TR_UI + 12)); check(vm.g('oso_tr_npc') == h3, '떠난 담당자 다음은 처음부터')


# ---------------------------------------------------------------- 3-P17. 무기고·재고·원정
def vm_p17_tests(out, cfg):
    print('[3-P17] 해석기: 무기고 상점, 창고 재고(집계·넣기·팔기·화면), 원정')
    import uis_patch as U, imods as IM
    vm = VM(out); T, N = vm.trp, vm.N; P = {}
    for f, w, ops in pa.walk(out):
        if f == 'presentations' and w in (O.STORAGE, O.STOCK, O.OPATROL, O.HQ):
            P.setdefault(w, []).append(ops)
    tick = [ops for f, w, ops in pa.walk(out) if f == 'simple_triggers'][-1]
    sh, t1, pl, ST = N['p'].index(O.SH), N['p'].index('p_town_1'), T['trp_player'], T[O.STORE]
    pk, fac = T['trp_phoenix_knight'], cfg['facilities']; ov = lambda k: vm.tslots[(ST, k)]  # noqa: E731
    load = lambda n: (vm.overlays.clear(), setattr(vm, 'next_ov', 0), setattr(vm, 'opened', []), vm.ops(P[n][0]), [o[1] for o in vm.overlays.values() if o[1]])[-1]  # noqa: E731
    us = lambda k: vm.tslots.get((T[U.T], U.SLOT[k]), 0)  # noqa: E731

    def base(**lv):
        world(vm, pk); vm.s('oso_version', 3); vm.s('oso_funds', 1000); vm.day = 10; vm.msgs = []; vm.s('oso_confirm', 0)
        for f in O.FACILITIES:
            vm.s(f'oso_lv_{f}', lv.get(f, fac[f]['start']))
        vm.members = {sh: {pk: 50}}; vm.companions = {sh: 50}; vm.parties = {sh: dict(pt=-1, slots={}, pris={})}
    # 1. 무기고(A86)
    for lv, cap in ((1, 2000), (2, 8000), (3, 0)):
        base(armory=lv); vm.tslots[(T[U.T], U.SLOT['cat'])] = 11; vm.run('oso_open_shop', 10); check((vm.regs[0], us('lock'), us('cap'), us('disc'), us('funds'), us('pay'), us('cat')) == (0, 3, cap, 0, 1, 0, 0) and vm.opened == [U.PRSNT], f'무기고 {lv}등급 {us("lock"), us("cap")}')
        vm.run('oso_fac_effect', 10, lv); check(vm.strs[4] == (f'무기와 방어구 상점 (값 {cap} 이하)' if cap else '무기와 방어구 상점 (값 제한 없음)'), f'효과 {vm.strs[4]}')
    base(); vm.run('oso_open_shop', 10); check(vm.regs[0] == 1 and vm.strs[0] == '무기고', '0등급은 안 열림'); base(armory=2); vm.s('oso_suspended', 1); vm.run('oso_open_shop', 10); check(vm.regs[0] == 2, '정지 중에는 닫힘')
    base(armory=1); vm.s('oso_c_armory_cap1', 777); vm.run('oso_open_shop', 10); check(us('cap') == 777, '상한 설정값'); base(stable=1); vm.tslots[(T[U.T], U.SLOT['cat'])] = 4; vm.run('oso_open_shop', 5); check(us('cat') == 4, '다른 상점은 분류를 바꾸지 않음')
    base(armory=1); hq_cat(vm, 12); load(O.HQ); vm.ops(P[O.HQ][2], ov(12)); check(vm.opened == [U.PRSNT], '본부 무기고 버튼')
    base(armory=3); vm.run('oso_upkeep'); u3 = vm.regs[0]; base(); vm.run('oso_upkeep'); check(u3 - vm.regs[0] == 1200, '무기고 유지비'); vm.run('oso_fac_info', 10); check([vm.regs[k] for k in range(4)] == [0, 3, 20000, 7], '무기고 건설비')
    # 2. 재고(A87). 아이템 (유형, 값, 속성, 최대 양). 번호는 실제 보석·주머니만 맞춘다
    gem, pouch = N['itm'].index('itm_qualis'), N['itm'].index('itm_qualis_pouch'); UQ, FD = U.ITP_UNIQUE, U.ITP_FOOD
    typ = {100 + t: t for t in range(1, 21)}; vm.items = {i: (t, 1000, 0, 0) for i, t in typ.items()}
    vm.items.update({130: (11, 100, FD, 50), 131: (2, 5000, UQ, 0), 132: (2, 0, 0, 0), 133: (5, 200, 0, 30), gem: (11, 10000, 0, 0), pouch: (11, 10, 0, 0)})
    want = {**{t: 0 for t in (2, 3, 4, 5, 6, 8, 9, 10, 16, 17, 18)}, **{t: 1 for t in (7, 12, 13, 14, 15)}, 1: 2, 11: 4, 19: 4, 20: 4}
    for i, t in typ.items():
        vm.run('oso_stock_class', i); check([vm.regs[k] for k in range(3)] == [want[t], 1, 1], f'분류 유형 {t} {vm.regs[0]}')
    for i, w in ((130, [3, 1, 1]), (131, [0, 1, 0]), (132, [0, 0, 0]), (gem, [4, 0, 0]), (pouch, [4, 0, 0])):
        vm.run('oso_stock_class', i); check([vm.regs[k] for k in range(3)] == w, f'분류 {i} {[vm.regs[k] for k in range(3)]}')
    lord = IM.IMOD['lordly']; pl_ = IM.IMODS[lord][2]

    def stock(pages=2, **kw):
        base(storage=pages, **kw); vm.inv = {}; vm.inv_free = {}; S1, S2, S3 = (T[x] for x in O.STORES[:3])
        vm.inv.update({(S1, 10): [102, 0, 0], (S1, 12): [102, lord, 0], (S1, 15): [131, 0, 0], (S2, 105): [112, 0, 0], (S1, 20): [130, 0, 25], (S1, 21): [133, 0, 30], (S2, 30): [101, 0, 0],
                       (S1, 22): [132, 0, 0], (S1, 23): [gem, 0, 0], (S3, 10): [102, 0, 0], (S1, 3): [102, 0, 0]}); return S1, S2, S3
    S1, S2, S3 = stock(); vm.run('oso_stock_count'); cnt = [[vm.tslots[(ST, O.STOCK_N + 3 * c + k)] for k in range(3)] for c in range(5)]
    lp = 1000 * pl_ // 100 * 20 // 100
    check(cnt == [[5, 3, 200 + lp + 40], [1, 1, 200], [1, 1, 200], [1, 1, 10], [1, 0, 0]], f'집계(장비 칸·쓰지 않는 쪽 제외, 남은 양) {cnt}')
    vm.s('oso_c_storage_sell', 50); vm.run('oso_stock_count'); check(vm.tslots[(ST, O.STOCK_N + 5)] == 500, '판매가 설정값')
    stock(); before = dict(vm.inv); vm.run('oso_stock_sell', 0); gain = 240 + lp
    check((vm.regs[0], vm.regs[1]) == (3, gain) and vm.g('oso_funds') == 1000 + gain and vm.g('oso_wk_in') == gain and set(before) - set(vm.inv) == {(S1, 10), (S1, 12), (S1, 21)}
          and [vm.tslots[(ST, O.LOG_SLOT + 1 + j)] for j in range(5)] == [10, 29, 0, 3, gain] and vm.msgs == [f'창고의 무기 3개를 팔아 기사단 자금 {gain} 디나르를 얻었습니다.'], f'무기 팔기 {vm.regs[0], vm.regs[1]} {vm.msgs}')
    vm.msgs = []; vm.run('oso_stock_sell', 0); check(vm.regs[0] == 0 and not vm.msgs and vm.g('oso_funds') == 1000 + gain, '팔 것이 없으면 무변경')
    stock(); vm.run('oso_stock_sell', 4); check(vm.regs[0] == 0 and (S1, 23) in vm.inv, '보석은 팔지 않음'); stock(); vm.s('oso_off', 1); vm.run('oso_stock_sell', 0); check(vm.regs[0] == 0, '꺼져 있으면 거부')
    # P19 R6: 자금 상한을 넘게 되면 팔지 않고 알린다(방어구 판매가 200)
    for funds_, ok_ in ((O.FUNDS_CAP - 200, True), (O.FUNDS_CAP - 199, False), (O.FUNDS_CAP, False), (O.FUNDS_CAP + 50, False)):
        stock(); vm.s('oso_funds', funds_); before = dict(vm.inv); n_ = vm.tslots.get((ST, O.LOG_SLOT), 0); vm.msgs = []; vm.run('oso_stock_sell', 1)
        check((vm.regs[0], vm.regs[1], vm.g('oso_funds'), vm.g('oso_wk_in')) == ((1, 200, O.FUNDS_CAP, 200) if ok_ else (0, 0, funds_, 0)) and set(before) - set(vm.inv) == ({(S2, 105)} if ok_ else set())
              and vm.tslots.get((ST, O.LOG_SLOT), 0) == n_ + ok_ and vm.msgs == (['창고의 방어구 1개를 팔아 기사단 자금 200 디나르를 얻었습니다.'] if ok_ else ['기사단 자금이 상한(10억 디나르)을 넘게 되어 팔지 않았습니다.']),
              f'판매 자금 상한 {funds_} {vm.g("oso_funds")} {vm.msgs}')
    stock(); vm.s('oso_funds', O.FUNDS_CAP); vm.msgs = []; vm.run('oso_stock_sell', 4); check(not vm.msgs, '팔 것이 없으면 상한에서도 무변경')
    stock(pages=3); vm.run('oso_stock_sell', 0); check(vm.regs[0] == 4, '3쪽이면 셋째 쪽도')
    S1, S2, S3 = stock(); vm.inv = {(pl, 2): [102, 0, 0], (pl, 10): [102, lord, 0], (pl, 11): [131, 5, 0], (pl, 12): [133, 0, 12], (pl, 13): [112, 0, 0], (pl, 14): [130, 0, 7], (pl, 15): [132, 0, 0], (pl, 16): [gem, 0, 0]}
    vm.run('oso_stock_put', 0); check((vm.regs[0], vm.regs[1]) == (3, 0) and vm.inv == {(pl, 2): [102, 0, 0], (S1, 10): [102, lord, 0], (S1, 11): [131, 5, 0], (S1, 12): [133, 0, 12], (pl, 13): [112, 0, 0], (pl, 14): [130, 0, 7], (pl, 15): [132, 0, 0], (pl, 16): [gem, 0, 0]}
                                                  and vm.msgs == ['소지품의 무기 3개를 창고에 넣었습니다.'], f'무기 넣기(장비 칸·값 0·다른 분류 제외, 접두사·남은 양 그대로) {vm.inv} {vm.msgs}')
    vm.run('oso_stock_put', 3); check(vm.inv[(S1, 13)] == [130, 0, 7] and (pl, 14) not in vm.inv, '식량 남은 양'); vm.run('oso_stock_put', 4); check((pl, 16) in vm.inv, '보석은 넣지 않음')
    S1, S2, S3 = stock(); vm.inv = {(q, k): [112, 0, 0] for q in (S1, S2) for k in range(10, 106)}; del vm.inv[(S2, 70)]; vm.inv.update({(pl, 10): [102, 0, 0], (pl, 11): [102, 0, 0]}); vm.msgs = []
    vm.run('oso_stock_put', 0); check((vm.regs[0], vm.regs[1]) == (1, 1) and vm.inv[(S2, 70)] == [102, 0, 0] and (pl, 11) in vm.inv and vm.msgs[-1] == '창고에 빈칸이 없어 1개는 남았습니다.' and not any(k[0] == S3 for k in vm.inv), f'가득 차면 남김 {vm.msgs}')
    stock(); vm.s('oso_off', 1); vm.inv[(pl, 10)] = [102, 0, 0]; vm.run('oso_stock_put', 0); check((pl, 10) in vm.inv, '꺼져 있으면 넣지 않음')
    # 화면
    sk = lambda k: O.STOCK_UI + k  # noqa: E731
    stock(); load(O.STORAGE); vm.ops(P[O.STORAGE][2], ov(O.ST_UI + 14)); check(vm.opened[-1:] == [O.STOCK], '창고 → 재고'); base(); load(O.STORAGE); check(ov(O.ST_UI + 14) == -1, '창고가 없으면 재고 없음')
    stock(); tx = load(O.STOCK); check(f'무기: 5개 (팔 수 있는 것 3개, {gain} 디나르)' in tx and '기타: 1개 (팔 수 있는 것 0개, 0 디나르)' in tx and ov(sk(9)) == -1 and ov(sk(5)) != -1 and any('값의 20%' in x for x in tx), f'재고 화면 {tx}')
    vm.ops(P[O.STOCK][2], ov(sk(6))); check(vm.g('oso_confirm') == 13 and (S2, 105) in vm.inv, '팔기 → 패널'); tx = load(O.STOCK); check('창고의 방어구 1개를 200 디나르에 팝니다.^되돌릴 수 없습니다.' in tx and ov(sk(0)) == -1, f'패널 {tx}')
    vm.ops(P[O.STOCK][2], ov(O.CONFIRM_SLOTS[1])); check((S2, 105) in vm.inv and vm.g('oso_confirm') == 0, '취소'); load(O.STOCK); vm.ops(P[O.STOCK][2], ov(sk(6))); load(O.STOCK); vm.ops(P[O.STOCK][2], ov(O.CONFIRM_SLOTS[0]))
    check((S2, 105) not in vm.inv and vm.g('oso_funds') == 1200 and vm.g('oso_confirm') == 0, '확인 → 판매'); vm.inv[(pl, 10)] = [101, 0, 0]; load(O.STOCK); vm.ops(P[O.STOCK][2], ov(sk(2))); check((pl, 10) not in vm.inv, '넣기 버튼')
    load(O.STOCK); vm.ops(P[O.STOCK][2], ov(sk(10))); check(vm.opened[-1:] == [O.STORAGE], '창고로'); load(O.STOCK); vm.ops(P[O.STOCK][2], ov(sk(11))); check(vm.opened[-1:] == [O.HQ], '본부로')
    # 3. 원정(A88)
    fc = lambda n: N['fac'].index(n)  # noqa: E731
    K1, K2, K3 = (fc(f'fac_kingdom_{k}') for k in (1, 2, 3)); C = N['p'].index('p_castle_1'); ptid = N['pt'].index(O.OP_PT); v1 = N['p'].index('p_village_1')
    rs = lambda f_: vm.tslots.get((T[O.OPS], O.OP_BASE + f_), 0)  # noqa: E731

    def put(**kw):
        for n_, v_ in kw.items():
            vm.tslots[(T[O.OPS], O.OP_BASE + getattr(O, 'F_' + n_))] = v_

    def exp(form=True):
        base(command=3); vm.s('oso_funds', 10 ** 6); vm.s('oso_c_op_rest', 0); vm.s('players_kingdom', K1); vm.hours = 1000; vm.inv = {}; vm.wounded = {}
        vm.pos = {**{i: 100000 + i for i in range(t1, N['p'].index('p_salt_mine'))}, sh: 100, t1: 110, C: 140, C + 1: 120, v1: 105, t1 + 1: 160}
        vm.parties = {sh: dict(pt=-1, slots={}, pris={}), **{c: dict(pt=-1, slots={O.LORD_SLOT: -1, O.BESIEGED_SLOT: -1}, pris={}) for c in (t1, t1 + 1, C, C + 1, v1)}}
        vm.party_fac.update({t1: K1, C: K2, C + 1: K3, v1: K2, t1 + 1: K2}); vm.relation = {K2: -40, K3: 5}
        vm.run('oso_op_defaults', 0); vm.tslots.update({(T[O.OPS], O.RS_BASE): 1, (T[O.OPS], O.RS_BASE + 1): pk, (T[O.OPS], O.RS_BASE + 2): 20}); put(SIZE=20, RADIUS=10)
        if form:
            vm.run('oso_op_form', 0)
        return rs(O.F_PARTY)

    def foe(pid, f_, x, n_=5):
        vm.parties[pid] = dict(pt=0, slots={}, pris={}); vm.party_fac[pid] = f_; vm.pos[pid] = x; vm.members[pid] = {pk: n_}; vm.companions[pid] = n_
    q = exp(False); vm.run('oso_op_xset', 0, 0); check(vm.regs[0] == 1 and (rs(O.F_XC), rs(O.F_MISSION), rs(O.F_XDAYS), rs(O.F_XEND)) == (C, 4, 7, 0), f'첫 목표는 가장 가까운 적 도시·성(아군·중립·마을 제외) {rs(O.F_XC)}')
    vm.run('oso_op_xset', 0, 0); check(rs(O.F_XC) == C, '적이면 그대로'); vm.run('oso_op_xset', 0, 1); check(rs(O.F_XC) == t1 + 1, '다음 목표'); vm.run('oso_op_xset', 0, 1); check(rs(O.F_XC) == C, '끝 다음은 처음')
    vm.pos[t1 + 1] = 140; seen = []
    for _ in range(4):
        vm.run('oso_op_xset', 0, 1); seen.append(rs(O.F_XC))
    check(sorted(seen[:2]) == sorted([C, t1 + 1]) and seen[:2] == seen[2:], f'거리가 같아도 차례로 {seen}')
    exp(False); put(XC=C + 1); vm.run('oso_op_xset', 0, 0); check(rs(O.F_XC) == C, '적이 아닌 목표는 다시 고름(요새에서 더 먼 것부터)'); exp(False); vm.relation[K2] = 0; vm.run('oso_op_xset', 0, 0); check(vm.regs[0] == 0 and rs(O.F_MISSION) == 0 and any('보낼 적대 세력' in m for m in vm.msgs), '적 거점이 없으면 무변경')
    exp(False); vm.s('oso_c_op_xdays', 12); vm.run('oso_op_xset', 0, 0); check(rs(O.F_XDAYS) == 12, '기본 기간 설정값')
    exp(False); vm.run('oso_op_xset', 0, 0); vm.hours = 1500; vm.run('oso_op_form', 0); q = rs(O.F_PARTY); check(q and rs(O.F_XEND) == 1500 + 168 and (vm.parties[q]['beh'], vm.parties[q]['obj']) == (3, C), f'출동할 때부터 기간, 목표 주변 순찰 {rs(O.F_XEND)}')
    vm.parties[q]['active'] = False; vm.hours = 1600; vm.ops(tick); vm.ops(tick); check(rs(O.F_PARTY) and rs(O.F_XEND) == 1668, '전멸 뒤 다시 출동해도 처음 끝 시각')
    q = exp(); vm.run('oso_op_xset', 0, 0); check(rs(O.F_XEND) == 1000 + 168, '나가 있으면 지금부터')
    vm.pos[q] = 135; foe(901, K2, 145); foe(902, K2, 151); foe(903, K3, 139); foe(904, fc('fac_outlaws'), 141); vm.relation[fc('fac_outlaws')] = -10; vm.relation[K3] = -5
    vm.run('oso_op_find', 0); check(vm.regs[0] == 901, f'목표 주변(반경 10)의 그 세력 부대만 {vm.regs[0]}'); vm.ops(tick); check((vm.parties[q]['beh'], vm.parties[q]['obj']) == (O.AI_ATTACK, 901), '공격')
    vm.parties[901]['active'] = False; vm.ops(tick); check((vm.parties[q]['beh'], vm.parties[q]['obj'], vm.parties[q]['rad']) == (3, C, 10), '없으면 목표 주변 순찰'); anch = rs(O.F_ANCHOR)
    vm.hours = 1167; vm.ops(tick); check(rs(O.F_MISSION) == 4, '끝 시각 전'); vm.hours = 1168; vm.msgs = []; vm.ops(tick)
    check((rs(O.F_MISSION), rs(O.F_STATE), rs(O.F_XEND)) == (0, O.ST_REFILL, 0) and (vm.parties[q]['beh'], vm.parties[q]['obj']) == (1, sh) and vm.msgs == ['기사단 순찰대 1: 원정을 마치고 요새로 돌아옵니다.'], f'기간이 끝나면 복귀 {vm.msgs}')
    k_ = (vm.tslots[(ST, O.LOG_SLOT)] - 1) % cfg['log_size'] * 5 + O.LOG_SLOT + 1; check((vm.tslots[(ST, k_ + 1)], vm.tslots[(ST, k_ + 3)]) == (30, 20), '원정 종료 기록')
    vm.pos[q] = 100; vm.ops(tick); check(rs(O.F_STATE) == O.ST_ACTIVE and (vm.parties[q]['beh'], vm.parties[q]['obj']) == (3, anch), '돌아오면 기준 거점 순찰')
    q = exp(); vm.run('oso_op_xset', 0, 0); vm.pos[q] = 135; vm.party_fac[C] = K1; vm.ops(tick); check(rs(O.F_MISSION) == 0 and rs(O.F_STATE) == O.ST_REFILL, '목표를 점령하면 끝'); q = exp(); vm.run('oso_op_xset', 0, 0); vm.pos[q] = 135; vm.relation[K2] = 0; vm.ops(tick); check(rs(O.F_MISSION) == 0, '평화면 끝')
    q = exp(); vm.run('oso_op_xset', 0, 0); vm.pos[q] = 135; vm.parties[q]['pris'] = {pk: 99}; vm.ops(tick); check(rs(O.F_MISSION) == 4 and rs(O.F_STATE) == O.ST_REFILL, '포로가 차면 보충하러 왔다가'); vm.pos[q] = 100; vm.ops(tick); check(rs(O.F_STATE) == O.ST_ACTIVE and vm.parties[q]['obj'] == C, '원정으로 돌아감')
    q = exp(); vm.run('oso_op_xset', 0, 0); vm.run('oso_op_clear', 0); check(rs(O.F_XEND) == 0, '해산하면 끝 시각 지움')
    # P18(A90) 요새에서 기다리는 동안(재편성 대기·운영비 대기) 기간이 지나거나 목표가 적이 아니게 되면 나가지 않고 순찰 임무로
    for st_ in (O.ST_WAIT, O.ST_UNPAID):
        exp(False); vm.run('oso_op_xset', 0, 0); put(STATE=st_, XEND=1100, REST=5000); vm.hours = 1099; vm.msgs = []; vm.ops(tick); check((rs(O.F_MISSION), rs(O.F_XEND)) == (4, 1100) and not vm.msgs, '대기 중 끝 시각 전')
        vm.hours = 1100; vm.ops(tick); check((rs(O.F_MISSION), rs(O.F_XEND), rs(O.F_STATE), rs(O.F_PARTY)) == (0, 0, st_, 0) and vm.msgs == ['기사단 순찰대 1: 원정이 끝나 순찰 임무로 바꿨습니다.'], f'대기 중 원정 끝 {vm.msgs}')
        k_ = (vm.tslots[(ST, O.LOG_SLOT)] - 1) % cfg['log_size'] * 5 + O.LOG_SLOT + 1; check(vm.tslots[(ST, k_ + 1)] == 30, '대기 중 원정 종료 기록'); vm.ops(tick); check(len(vm.msgs) == 1, '한 번만')
    exp(False); vm.run('oso_op_xset', 0, 0); put(STATE=O.ST_WAIT, XEND=1100, REST=0); vm.hours = 1100; vm.ops(tick); q = rs(O.F_PARTY); check(q and rs(O.F_MISSION) == 0 and (vm.parties[q]['beh'], vm.parties[q]['obj']) == (3, rs(O.F_ANCHOR)), '끝난 원정으로 헛출동하지 않고 순찰로 출동')
    exp(False); vm.run('oso_op_xset', 0, 0); put(STATE=O.ST_WAIT, XEND=1100, REST=5000); vm.relation[K2] = 0; vm.ops(tick); check(rs(O.F_MISSION) == 0, '대기 중 평화면 끝')
    exp(False); vm.run('oso_op_xset', 0, 0); put(STATE=O.ST_WAIT, REST=5000); vm.hours = 9000; put(REST=9999); vm.ops(tick); check((rs(O.F_MISSION), rs(O.F_XEND)) == (4, 0), '아직 떠나지 않은 원정은 그대로')
    exp(False); vm.run('oso_op_xset', 0, 0); put(STATE=O.ST_WAIT, XEND=1100, REST=5000, MISSION=1); vm.hours = 1200; vm.ops(tick); check((rs(O.F_MISSION), rs(O.F_XEND)) == (1, 1100), '원정이 아니면 그대로')
    ok = lambda k: ov(O.OP_UI + k)  # noqa: E731

    def click(k, v_=0):
        load(O.OPATROL); vm.ops(P[O.OPATROL][2], ok(k), v_)
    q = exp(); tx = load(O.OPATROL); check('원정' in tx and ok(18) == -1 and ok(11) != -1, '원정 버튼'); click(17); tx = load(O.OPATROL)
    check(rs(O.F_MISSION) == 4 and '원정 목표: p_castle_1 (남은 기간 7일)' in tx and ok(11) == -1 and ok(18) != -1 and ok(19) != -1 and vm.parties[q]['obj'] == C and any('(원정)' in x for x in tx), f'원정 화면 {tx}')
    click(18); check(vm.opened[-1:] == ['prsnt_oso_pick'], '원정 목표는 고르기 화면(OSO_22)'); vm.tslots[(vm.trp['trp_oso_store_4'], 204)] = t1 + 1; vm.run('oso_pick_apply', 0)
    check(rs(O.F_XC) == t1 + 1 and vm.parties[q]['obj'] == t1 + 1, '목표 고르기 적용'); click(19, 3); check(rs(O.F_XDAYS) == 3 and rs(O.F_XEND) == 1072 and rs(O.F_XC) == t1 + 1, '기간 바꾸기'); vm.hours = 1001; check('원정 목표: p_town_2 (남은 기간 3일)' in load(O.OPATROL), '남은 기간 올림')
    click(7); check((rs(O.F_MISSION), rs(O.F_XEND)) == (0, 0) and vm.parties[q]['obj'] == rs(O.F_ANCHOR), '다른 임무로 바꾸면 원정 취소')
    exp(False); click(17); check('원정 목표: p_castle_1 (남은 기간 7일)' in load(O.OPATROL) and rs(O.F_XEND) == 0, '편성 전')


# ---------------------------------------------------------------- 3-P9. 보고서
# ---------------------------------------------------------------- 3-P19. 화면 문구·배치(묶음 나, R9~R17)
def text_width(t):
    """글자 폭 어림: 모듈 글꼴의 진행 폭(한글 25, 빈칸 10, 숫자 11, 그 밖은 크게 14) x 0.8(게임에서 한 줄에 들어간 문구로 잡은 배율의 위쪽)."""
    t = re.sub(r'trp_\w+', '가' * 9, t)      # 해석기는 병종 이름 대신 id를 쓴다: 한글 이름 9자로 본다
    return 0.8 * sum(25 if ord(c) > 127 else 10 if c == ' ' else 11 if c.isdigit() else 14 for c in t)


IMG = '(긴 버튼)'


def label_in(p, q):
    """긴 버튼 안에 든 글자(줄 이름·팝업 버튼 이름)는 겹침이 아니다. 버튼 밖으로 나가면 겹침으로 본다."""
    if (p[0] == IMG) == (q[0] == IMG):
        return False
    b, t = (p, q) if p[0] == IMG else (q, p)
    return b[1] <= t[1] and t[2] <= b[2] and b[3] <= (t[3] + t[4]) / 2 <= b[4]


def boxes(vm):
    """화면에 놓인 글자·버튼·숫자 상자의 자리 [(이름, x0, x1, y0, y1)]. 여러 줄 글자는 아래로 이어진다고 본다."""
    out = []
    for k, (kind, t, _) in vm.overlays.items():
        if k not in vm.ovpos:
            continue
        x, y = vm.ovpos[k]
        if kind == 'create_number_box_overlay':
            out.append((f'숫자 상자 ({x}, {y})', x, x + 80, y + 5, y + 29)); continue
        sz = vm.ovsize.get(k)
        if kind == 'create_simple_text_box_overlay':
            out.append((f'글자 상자 ({x}, {y})', x, x + sz[0], y, y + 24)); continue
        if kind == 'create_image_button_overlay':      # 몸통 = 크기 x 0.7·0.075, 기준점보다 2 아래
            w_ = O.ROW_WIDTHS.get(vm.ovrow.get(k))
            out.append((IMG, x, x + w_, y, y + O.ROW_H) if w_ else (IMG, x, x + sz[0] * 0.7, y - 2, y - 2 + sz[1] * 0.075)); continue
        if kind == 'create_game_button_overlay' and sz:
            out.append((t, x - sz[0] / 2, x + sz[0] / 2, y, y + sz[1])); continue
        if not t:
            continue
        ls = t.split('^'); w = max(map(text_width, ls))
        if kind == 'create_text_overlay' and sz:          # 글자 크기(OSO_21): 1000이 기본
            w = w * sz[0] / 1000
        if kind == 'create_game_button_overlay':
            out.append((t, x - 85, x + 85, y, y + 30))
        elif vm.ovflag[k] & O.TF_CENTER:
            out.append((t, x - w / 2, x + w / 2, y - 24 * (len(ls) - 1), y + 24))
        elif vm.ovflag[k] & 8:          # 오른쪽 정렬(OSO_21)
            out.append((t, x - w, x, y - 24 * (len(ls) - 1), y + 24))
        else:
            out.append((t, x, x + w, y - 24 * (len(ls) - 1), y + 24))
    return out


ZONE = (20, 360, 85, 190)      # 왼쪽 아래 엔진 알림 구역 x 20~360, y 85~190(1000 x 750, 왼쪽 아래가 0, 0). 최종 검수 수정 지시서 3
ZONE_LOG = {}                  # {화면 제목: {(이름, x0, x1, y0, y1)}}: 시험이 불러온 모든 화면 상태에서 구역과 겹친 상자


def mesh_boxes(vm):
    """판(카드·목록 바탕·선)과 아이콘 메시의 자리 [(이름, x0, x1, y0, y1)]. 흰 판은 크기 1000 = 20, 아이콘은 크기 = 높이 x 10, 너비 = 높이 x 0.7.
    확인 패널의 판(oso_popup), 초상·아이템 그림은 넣지 않는다."""
    out = []
    for k, (kind, _, _) in vm.overlays.items():
        m = vm.ovmesh.get(k) if kind == 'create_mesh_overlay' else None
        if not m or k not in vm.ovpos or k not in vm.ovsize:
            continue
        (x, y), (sx, sy) = vm.ovpos[k], vm.ovsize[k]
        if m == 'white_plane':
            well = vm.ovcol.get(k) in (O.INK_WELL[0], 0xB99B75)
            out.append((f'{"목록 바탕" if well else "판"} ({x}, {y}, {sx // 50} x {sy // 50})', x, x + sx / 50, y, y + sy / 50))
        elif m.startswith('ic_'):
            out.append((f'아이콘 {m[3:]} ({x}, {y})', x, x + sy * 0.07, y, y + sy / 10))
    return out


def zone_hits(vm):
    """알림 구역과 겹치는 글자·버튼·입력칸·목록 줄·목록 바탕(list_well)·아이콘 [(이름, x0, x1, y0, y1)].
    침범이 아니려면 x0 >= 360 또는 y0 >= 190 또는 y1 <= 85. 옅은 카드 판과 구분선('판 ...')은 보지 않는다(DSN-03: 상세 상자는 구역에 걸쳐도 되고 그 안의 글자를 옮긴다)."""
    return [b for b in boxes(vm) + mesh_boxes(vm) if not b[0].startswith('판 ') and not (b[1] >= ZONE[1] or b[3] >= ZONE[3] or b[4] <= ZONE[2] or b[2] <= ZONE[0])]


def popup_up(vm):
    return any(vm.ovmesh.get(k) == 'oso_popup' for k, o in vm.overlays.items() if o[0] == 'create_mesh_overlay')


def zone_note(vm):
    """불러온 화면(확인 패널이 아닌 평소 상태)의 구역 침범을 ZONE_LOG에 적는다. 화면 이름은 제목(외곽선 글자)."""
    if popup_up(vm):
        return
    title = next((o[1] for k, o in vm.overlays.items() if o[0] == 'create_text_overlay' and vm.ovflag.get(k, 0) & O.TF_OUTLINE), '(제목 없음)')
    for b in zone_hits(vm):
        ZONE_LOG.setdefault(title, set()).add((b[0], *[round(x) for x in b[1:]]))


# 구역 검사에서 빼는 화면(제목): 까닭을 적는다
ZONE_SKIP = {}      # 예외 없음(DSN-02 시설 화면은 Task 3-A에서 목록을 오른쪽 열로 옮겨 풀었다)


def zone_sweep(check_, what, danger=()):
    """이 시험이 불러온 모든 화면 상태(확인 패널이 아닌 평소 상태)에서 알림 구역 침범이 없어야 한다. 화면은 VM.ops 끝의 zone_note가 모은다."""
    for title, hits in sorted(ZONE_LOG.items()):
        if any(title.endswith(k) for k in ZONE_SKIP):
            continue
        check_(False, f'{what}: 알림 구역 침범 [{title}] {sorted(hits)[:4]} (모두 {len(hits)}개)')
    # 수정 지시서 3 DSN-33: 위험 버튼 왼쪽에 아이콘이 붙어 있으면 붉은색이다. danger에 든 버튼은 이 시험에서 붉은 글자 + 붉은 아이콘 하나로 보여야 한다
    for t in sorted(DANGER_LOG):
        for _, ic in sorted(DANGER_LOG[t], key=str):
            check_(all(c == ICON_RED for _, c in ic), f'{what}: 위험 버튼 [{t}]의 왼쪽 아이콘이 붉은색이 아니다 {ic}')
    for t in danger:
        got = DANGER_LOG.get(t, set())
        expected = 0x610808 if t in ('비율 초기화', '그룹 해산', '임무 취소') else DANGER
        check_(any(c == expected and len(ic) == 1 and ic[0][1] == ICON_RED for c, ic in got), f'{what}: 위험 버튼 [{t}]의 글자색과 왼쪽 아이콘 {sorted(got, key=str)}')


def overlaps(vm):
    b = boxes(vm)
    return [(p[0], q[0]) for i, p in enumerate(b) for q in b[i + 1:] if p[1] < q[2] and q[1] < p[2] and p[3] < q[4] and q[3] < p[4] and not label_in(p, q)]


def btn_slack(t, w, h=42):
    """게임 버튼(폭 w, 높이 h) 안에서 문구 한쪽에 남는 여백. 게임 캡처에서 잰 모형(tools/pctf/test_core.py의 btn_margin과 같다): 안쪽 폭 0.78 x w,
    글자 폭은 높이 38에서 한글 17·빈칸 12·그 밖 10(높이에 비례). 10 이상이면 글자가 줄지 않고 테두리에 닿지 않는다."""
    return (0.78 * w - sum(17 if ord(c) > 127 else 12 if c == ' ' else 10 for c in t) * h / 38) / 2


def game_buttons(vm, y=None):
    """크기를 정한 게임 버튼의 상자 [(문구, x0, x1, y0, y1)], 왼쪽부터. y를 주면 아래 끝이 그 값인 것만(하단 바의 버튼 줄은 24)."""
    out = [(o[1], vm.ovpos[k][0] - vm.ovsize[k][0] / 2, vm.ovpos[k][0] + vm.ovsize[k][0] / 2, vm.ovpos[k][1], vm.ovpos[k][1] + vm.ovsize[k][1])
           for k, o in vm.overlays.items() if o[0] == 'create_game_button_overlay' and k in vm.ovpos and k in vm.ovsize]
    return sorted((b for b in out if y is None or b[3] == y), key=lambda b: b[1])


def foot_sym(vm):
    """하단 바(y 24)의 버튼 상자가 x 500 기준으로 대칭인가: (대칭 여부, [(문구, x0, x1)]). 수정 지시서 3 DSN-13."""
    b = game_buttons(vm, 24)
    return bool(b) and all(abs(p[1] + q[2] - 1000) <= 1 for p, q in zip(b, reversed(b))), [(x[0], x[1], x[2]) for x in b]


def right_end(vm, sub):
    """문구에 sub가 든 글자의 오른쪽 끝 x 목록. 오른쪽 정렬(TF_RIGHT)이 아니면 None을 넣는다. 수정 지시서 3 DSN-35(목록 머리의 건수 표시)."""
    return [vm.ovpos[k][0] if vm.ovflag.get(k, 0) & O.TF_RIGHT else None for k, o in vm.overlays.items() if o[0] == 'create_text_overlay' and o[1] and sub in o[1] and k in vm.ovpos]


def foot_band(vm):
    """하단 바 띠(frame이 그리는 FOOT 판)의 불투명도. 띠가 없으면 None. 수정 지시서 3 DSN-29."""
    x, y, w, h = O.FOOT
    for k, o in vm.overlays.items():
        if o[0] == 'create_mesh_overlay' and vm.ovmesh.get(k) == 'white_plane' and vm.ovpos.get(k) == (x, y) and vm.ovsize.get(k) == (w * 50, h * 50):
            return vm.ovalpha.get(k)
    return None


def icons(vm):
    """아이콘 메시 [(이름, x, y, 색)]. 붉은 아이콘의 실제 색은 ICON_RED(oso_ui.icon이 RED를 어둡게 바꾼 값). 수정 지시서 3 DSN-19·33·34."""
    return [(vm.ovmesh[k][3:], *vm.ovpos[k], vm.ovcol.get(k)) for k, o in vm.overlays.items() if o[0] == 'create_mesh_overlay' and (vm.ovmesh.get(k) or '').startswith('ic_') and k in vm.ovpos]


def title_icon(vm):
    """화면 제목 왼쪽 아이콘의 이름 목록(oso_ui.frame이 (54, 682)에 그린다). 수정 지시서 3 DSN-34."""
    return [n for n, x, y, _ in icons(vm) if (x, y) == (54, 682)]


def title_text(vm):
    """화면 제목 글자(가운데 위 (500, 690)에 놓인 글자). 수정 지시서 3 DSN-38."""
    return [o[1] for k, o in vm.overlays.items() if o[0] == 'create_text_overlay' and vm.ovpos.get(k) == (500, 690)]


def slot_ink(ops):
    # The lighter well uses dark text in both in-game rendering orders.
    if any(op == 921 and a[1] == 0xB99B75 for op, a in ops):
        return 0x2C1C10
    return 0xDEEBEE if any(op == 921 and a[1] == 0xFFDC82 for op, a in ops) else O.MUTED


def selected_ink(ops):
    if any(op == 921 and a[1] == 0xB99B75 for op, a in ops):
        return 0x610D04
    return 0xFFDC82 if any(op == 921 and a[1] == 0xDEEBEE for op, a in ops) else O.ROW_SEL


def text_color(vm, t):
    """문구가 t인 글자·버튼의 색 목록(색을 정하지 않았으면 None)."""
    return [vm.ovcol.get(k) for k, o in vm.overlays.items() if o[1] == t]


DANGER, ICON_RED = 0xA01818, 0x600000      # 위험 버튼의 글자색, 붉은 아이콘의 실제 색
DANGER_BTN = ('퇴역', '강등', '벗기기', '비율 초기화', '해산', '임무 취소', '그룹 해산', '영주 해임', '영지 회수', '군사 지휘 정리',      # 수정 지시서 3 DSN-33이 든 OMCS 위험 버튼
              '명령 취소', '긴급 후퇴')      # 표에 없지만 같은 붉은 글자 버튼(군사 명령 화면)
DANGER_LOG = {}                # {문구: {(글자색, ((아이콘, 색), ...))}}: 시험이 불러온 화면에서 본 위험 버튼과 그 왼쪽 아이콘


def danger_note(vm):
    """불러온 화면의 위험 버튼(DANGER_BTN)마다 글자색과 왼쪽에 붙은 아이콘(버튼 왼쪽 끝에서 60 안, 같은 줄)을 DANGER_LOG에 적는다."""
    ic = icons(vm)
    for k, o in vm.overlays.items():
        if o[0] == 'create_game_button_overlay' and o[1] in DANGER_BTN and k in vm.ovpos and k in vm.ovsize:
            x0, y0 = vm.ovpos[k][0] - vm.ovsize[k][0] / 2, vm.ovpos[k][1]
            DANGER_LOG.setdefault(o[1], set()).add((vm.ovcol.get(k), tuple(sorted((n, c) for n, x, y, c in ic if 0 <= x0 - x <= 60 and abs(y - y0) <= 12))))


def oso_strings(out, pre='qstr_oso_'):
    q = {}
    for ln in read_lines(os.path.join(out, 'quick_strings.txt'))[1:]:
        t = ln.split(' ', 1)
        if len(t) == 2 and t[0].startswith(pre):
            q[t[0][len(pre):]] = t[1].translate(_RESTORE).encode('latin-1').decode('utf-8').replace('_', ' ')
    return q


def vm_p19_tests(src, out, cfg):
    print('[3-P19] 해석기: 화면 문구·배치(R9~R17)')
    vm = VM(out); T, N = vm.trp, vm.N
    P = {}
    for f, w, ops in pa.walk(out):
        if f == 'presentations' and w.startswith('prsnt_oso'):
            P.setdefault(w, []).append(ops)
    sh, mp = N['p'].index(O.SH), N['p'].index('p_main_party')
    fac = cfg['facilities']; idx = {f: i + 1 for i, f in enumerate(O.FACILITIES)}
    pk, ps = T['trp_phoenix_knight'], T['trp_phoenix_squire']
    xb, sw = T['trp_mercenary_armcrossbow'], T['trp_mercenary_swordsman']
    RED = 0xAA2200
    ov = lambda slot: vm.tslots[(T[O.STORE], slot)]  # noqa: E731

    def setup(**lv):
        world(vm, pk); vm.s('oso_version', O.VERSION); vm.s('oso_funds', 10 ** 6); vm.day = 10; vm.hours = 240; vm.s('oso_last_day', 10)
        for f in O.FACILITIES:
            vm.s(f'oso_lv_{f}', lv.get(f, fac[f]['start']))
        g = {pk: 50, ps: 80, xb: 100, sw: 100}          # 임금 무료 구성(A36)
        vm.members = {sh: g, mp: {}}; vm.companions = {sh: sum(g.values()), mp: 0}; vm.free = {mp: 100}
        t1 = N['p'].index('p_town_1'); vm.parties = {sh: dict(pt=-1, slots={}, pris={}), t1: dict(pt=-1, slots={O.LORD_SLOT: -1}, pris={})}
        vm.pos = {**{i: 100000 + i for i in range(t1, N['p'].index('p_salt_mine'))}, sh: 100, t1: 105}

    def load(n):
        vm.overlays.clear(); vm.next_ov = 0; vm.ops(P[n][0])
        return [o[1] for o in vm.overlays.values() if o[1]]

    def at(t):
        return [vm.ovpos[k] for k, o in vm.overlays.items() if o[1] == t]

    def col(t):
        return [vm.ovcol.get(k) for k, o in vm.overlays.items() if o[1] == t]

    def snap(*skip):
        return {k: list(o) for k, o in vm.overlays.items() if k not in skip}

    def clean(what):
        bad = overlaps(vm); check(not bad, f'{what}: 글자·버튼이 겹침 {bad[:3]}')
        off = [b for b in boxes(vm) if b[1] < 0 or b[2] > 1000]
        check(not off, f'{what}: 화면 밖 {off[:2]}')

    # R9 기사단 순찰대 화면, 유지비 정지
    Q47 = oso_strings(out)
    note = '유지비 부족: 새로 편성하거나 자동 출동하지 않습니다'
    put = lambda k, f_, x: vm.tslots.__setitem__((T[O.OPS], O.OP_BASE + O.OP_W * k + f_), x)  # noqa: E731
    # 수정 지시서 7 DSN-46: 칸의 짧은 글 (빈 자리)·잠김은 고르지 않은 상태에서 흐린 색(MUTED). 편성된 칸은 기본색, 고른 칸은 고른 색
    bad46 = []; tile_col = lambda j: [vm.ovcol.get(k_) for k_, o_ in vm.overlays.items() if o_[0] == 'create_text_overlay' and vm.ovpos.get(k_) == (50 + 182 * (j % 5) + 86, 574 - 42 * (j // 5))]  # noqa: E731
    for lv, per, susp in [(a, b, c) for a in range(4) for b in (1, 2) for c in (0, 1)]:      # OSO_23(A132): 등급별 3·6·10, 옛 '등급당 수'(per)는 쓰지 않음
        setup(command=lv); vm.s('oso_c_command_per', per); vm.s('oso_suspended', susp); tx = load(O.OPATROL); n_ = (0, 3, 6, 10)[lv]
        rows = [f'{k + 1}. ' + ('(빈 자리)' if k < n_ else '잠김') for k in range(O.OP_MAX)]
        check(f'지휘부 {lv}등급: 기사단 순찰대 최대 {n_}개 (주둔군에서 편성, 주간 운영비 = 병력 주급 x {cfg["order_patrol"]["upkeep_pct"]}%)' in tx
              and all(r_ in tx for r_ in rows), f'R9 {lv}등급 x {per} 정지 {susp}: {tx[:7]}')
        check((note in tx) == bool(susp), f'R9 정지 안내 {lv} {susp}'); clean(f'R9 기사단 순찰대 {lv}등급 정지 {susp}')
        if susp and note in tx:
            check(col(note) == [RED] and at(note)[0] == (460, 640), f'R9 붉은 글씨 {col(note)}')
        check([at(r_)[0] for r_ in rows] == [(50 + 182 * (k % 5) + 86, 574 - 42 * (k // 5)) for k in range(O.OP_MAX)], f'R9 칸 자리 {lv}')
        # 편성 조건은 그대로: 정지가 아니고 허용 수 안일 때만 편성 버튼
        vm.run('oso_op_allowed'); check(vm.regs[0] == (0 if susp else n_), f'R9 허용 수 {vm.regs[0]}')
        for k in range(3):
            vm.run('oso_op_defaults', k); put(k, O.F_SIZE, 20)
            for j, x in enumerate((1, pk, 20)):
                vm.tslots[(T[O.OPS], O.RS_BASE + O.RS_W * k + j)] = x
            vm.tslots[(T[O.STORE], O.OP_SEL_SLOT)] = k; load(O.OPATROL)
            check((ov(O.OP_UI + 13) != -1) == (not susp and k < n_), f'R9 편성 버튼 {lv} x {per} 정지 {susp} 순찰대 {k}')
            tc = [tile_col(j) for j in range(O.OP_MAX)]      # 칸 0~k는 기본 인원이 있다(편성된 칸), k가 고른 칸, 그 뒤는 (빈 자리)나 잠김
            if tc != [[selected_ink(P[O.OPATROL][0])] if j == k else [None] if j < k else [slot_ink(P[O.OPATROL][0])] for j in range(O.OP_MAX)]:
                bad46.append((lv, per, susp, k, tc))
    check(not bad46, f'DSN-46 순찰대 칸의 (빈 자리)·잠김 글 색: 어긋난 상태 {len(bad46)}개 {bad46[:1]}')
    # 수정 지시서 7 DSN-47: 임무 버튼 줄(지역 방어·약탈군 추적·원정 등)의 아래 끝과 그 아래 고르기 버튼의 위 끝 사이 6 이상. 겹침·구역 침범 없음, 임무 아이콘은 자기 버튼 줄과 함께(버튼 아래 끝 + 3)
    bad47 = []; mn_ = [Q47[f'op_m{i}'] for i in range(5)]
    for m in range(5):
        setup(command=3); vm.s('oso_confirm', 0); vm.run('oso_op_defaults', 0); put(0, O.F_SIZE, 20); put(0, O.F_MISSION, m); vm.tslots[(T[O.STORE], O.OP_SEL_SLOT)] = 0; load(O.OPATROL)
        gb = game_buttons(vm); ms = [b for b in gb if b[0] in mn_]; pb = [b for b in gb if b[0] == Q47['op_pick']]; mi = sorted((b for b in mesh_boxes(vm) if b[0].startswith('아이콘') and 300 < b[3] < 340), key=lambda b: b[1])
        gap = min(b[3] for b in ms) - max(b[4] for b in pb) if len(ms) == 5 and len(pb) == 1 else None
        hit = [(i_[0], b[0]) for i_ in mi for b in boxes(vm) if not (i_[2] <= b[1] or b[2] <= i_[1] or i_[4] <= b[3] or b[4] <= i_[3])]
        if gap is None or gap < 6 or overlaps(vm) or zone_hits(vm) or hit or len(mi) != 5 or {round(i_[3] - b[3]) for b, i_ in zip(ms, mi)} != {3}:
            bad47.append((m, gap, overlaps(vm)[:2], zone_hits(vm)[:2], hit[:2], [(b[0], b[3], b[4]) for b in ms + pb]))
    check(not bad47, f'DSN-47 임무 버튼과 고르기 버튼 사이 6 이상: 어긋난 임무 {len(bad47)}개 {bad47[:1]}')
    # 수정 지시서 7 추가 작업 DSN-64: 임무 1(약탈군 추적)의 추적 세력 줄(글과 다음 버튼). 고르기 버튼의 아래 끝과 다음 버튼의 위 끝 사이 6, 그 줄과 아래 요소 사이 5 이상
    setup(command=3); vm.s('oso_confirm', 0); vm.run('oso_op_defaults', 0); put(0, O.F_SIZE, 20); put(0, O.F_MISSION, 1); vm.tslots[(T[O.STORE], O.OP_SEL_SLOT)] = 0; load(O.OPATROL)
    gb = game_buttons(vm); pb = [b for b in gb if b[0] == Q47['op_pick']]; nb = [b for b in gb if b[0] == Q47['op_next']]; bx64 = boxes(vm)
    row64 = [b for b in bx64 if nb and b[3] < nb[0][4] and b[4] > nb[0][3]]
    under = [round(e[3] - b[4], 1) for e in row64 for b in bx64 if b not in row64 and b[3] < e[3] and b[4] > e[3] - 60 and b[1] < e[2] and e[1] < b[2]]
    check(len(pb) == len(nb) == 1 and len(row64) == 2 and pb[0][3] - nb[0][4] == 6 and under and min(under) >= 5 and not overlaps(vm) and not zone_hits(vm),
          f'DSN-64 추적 세력 줄: 고르기와 다음 사이 {pb[0][3] - nb[0][4] if pb and nb else None}(6), 줄 {[(b[0], b[3], b[4]) for b in row64]}, 아래 요소와의 틈 {sorted(under)[:3]}')
    # 수정 지시서 8 DSN-66: y 242의 가로 구분선(높이 2)은 임무마다 정확히 하나. 임무 1(세력 추적)에서는 추적 세력 줄의 다음 버튼이 선을 가리지 않게
    # 선의 오른쪽 끝이 그 버튼의 왼쪽 끝보다 8 이상 앞, 임무 0·2·3·4에서는 x 70~930 그대로. 겹침·구역 침범 없음
    bad66 = []
    for m in range(5):
        setup(command=3); vm.s('oso_confirm', 0); vm.run('oso_op_defaults', 0); put(0, O.F_SIZE, 20); put(0, O.F_MISSION, m); vm.tslots[(T[O.STORE], O.OP_SEL_SLOT)] = 0; load(O.OPATROL)
        ln = [b for b in mesh_boxes(vm) if b[0].startswith('판 ') and b[3] == 242 and b[4] - b[3] == 2]
        nb = [b for b in game_buttons(vm) if b[0] == Q47['op_next']]
        ok = len(ln) == 1 and (len(nb) == 1 and ln[0][2] <= nb[0][1] - 8 if m == 1 else (ln[0][1], ln[0][2]) == (70, 930))
        if not ok or overlaps(vm) or zone_hits(vm):
            bad66.append((m, [(b[1], b[2]) for b in ln], [(b[0], b[1], b[2]) for b in nb], overlaps(vm)[:2], zone_hits(vm)[:2]))
    check(not bad66, f'DSN-66 추적 세력 줄의 구분선: 어긋난 임무 {len(bad66)}개 {bad66[:1]}')
    setup(command=3); vm.s('oso_suspended', 1); vm.s('oso_confirm', 10); tx = load(O.OPATROL)
    check(note not in tx and '순찰대 1: 완전히 해산합니다.^병력과 포로는 요새로 돌아오고 기본 인원은 지워집니다.' in tx, f'해산 패널 {tx}'); clean('해산 패널')

    # R10 훈련 화면
    sus = '유지비 부족으로 훈련과 자동 승급이 멈춰 있습니다.'
    for lv, sc, susp in [(a, b, c) for a in (0, 1, 5) for b in (0, 3) for c in (0, 1)]:
        setup(training=lv, school=sc); vm.s('oso_suspended', susp); tx = load(O.TRAINING); w_ = f'R10 훈련장 {lv} 학교 {sc} 정지 {susp}'; on = lv > 0 and not susp
        check(any(t.startswith('오늘 훈련 대상') for t in tx) == on and (ov(O.TR_UI + 11) != -1) == on, f'{w_}: 훈련 대상 줄 {tx}')
        check((sus in tx) == bool(susp), f'{w_}: 정지 문구'); clean(w_)
        if susp:
            (x, y), = at(sus)
            lv_y = at('훈련장이 없습니다 (시설에서 건설).' if lv == 0 else f'훈련장 {lv}등급: 매일 대상 병종에 훈련 경험치 {lv * fac["training"]["xp_per_level"]} (승급까지)')[0][1]
            check(x >= 440 and y - lv_y >= 30 and col(sus) == [RED], f'{w_}: 자리 {x, y} {lv_y}')
        n0 = snap()
        try:
            vm.ops(P[O.TRAINING][2], ov(O.TR_UI + 10), 12); same = snap() == n0
        except KeyError:
            same = False
        check(vm.g('oso_train_minlv') == 12 and (on or same), f'{w_}: 최소 레벨 입력(줄이 없으면 글자를 건드리지 않음)')

    # R11 재정 확인 패널
    for c_, amt, susp in [(a, b, c) for a, b in ((2, 1000), (3, 1000), (2, -1), (3, 0)) for c in (0, 1)]:
        setup(); vm.gold = 25000; vm.s('oso_confirm', c_); vm.s('oso_fin_amt', amt); vm.s('oso_suspended', susp); tx = load(O.FINANCE)
        check(len(tx) == 6 and tx[:3] == ['재정', '기사단 자금 1000000 디나르', '소지금 25000 디나르'] and tx[4:] == ['확인', '취소'], f'R11 패널: 머리 줄과 패널만 {tx}'); clean('R11 패널')
        vm.s('oso_confirm', 0); tx = load(O.FINANCE)
        check(all(any(t.startswith(x) for t in tx) for x in ('이번 주:', '지난주:', '예상 주간 시설 유지비', '시설 상태:', '예상 주간 기사단 순찰대 운영비')), f'R11 패널이 없으면 본문 {tx}')

    # R12 모집 확인 패널의 임금 안내
    for funds in (10 ** 6, 10 ** 9):
        setup(); vm.s('oso_rc_dest', 1); vm.s('oso_rc_qty', 1); vm.s('oso_funds', funds); vm.s('oso_confirm', 1); tx = load(O.RECRUIT)
        wn = [t for t in tx if t.startswith('지금은 주둔군 임금이 무료')]
        check(len(wn) == 1 and len(wn[0].split('^')) == 2 and max(map(len, wn[0].split('^'))) <= 31 and any('에 모집합니다.^' in t for t in tx), f'R12 안내 두 줄 {wn} {tx}')
        vm.run('oso_garrison_wage'); check(vm.regs[1] == 0 and wn and f'약 {vm.regs[2]} 디나르' in wn[0], f'R12 금액 {wn}')
        clean('R12 모집 패널'); b = [x for x in boxes(vm) if x[0] in wn]
        check(all(200 <= x[1] and x[2] <= 800 and O.POPUP_OK_Y + O.POPUP_BTN[1] <= x[3] and x[4] <= 550 for x in b), f'R12 패널 안, 버튼 위 {b}')
    setup(); vm.s('oso_rc_qty', 1); vm.s('oso_confirm', 1); check(not any(t.startswith('지금은 주둔군 임금') for t in load(O.RECRUIT)), 'R12 부대로 모집하면 안내 없음')

    # R13 하루 비용 상한의 현재 값
    setup(training=1, school=3); vm.s('oso_ap_cap', 5000); tx = load(O.TRAINING); cap = ov(O.TR_UI + 13)
    check(cap in vm.overlays and vm.overlays[cap][1] == '현재 5000 디나르' and vm.ovpos[cap] == (560, 264), f'R13 현재 값 {cap} {tx}'); clean('R13')
    others = snap(cap)
    for x, want in ((12000, 12000), (0, 0), (5 * 10 ** 6, 10 ** 6)):
        vm.opened = []; vm.ops(P[O.TRAINING][2], ov(O.TR_UI + 6), x)
        check(vm.g('oso_ap_cap') == want and vm.overlays.get(cap, [0, 0])[1] == f'현재 {want} 디나르' and not vm.opened, f'R13 입력 {x}: {vm.overlays.get(cap)}')
        check({k_: x_ for k_, x_ in snap(cap).items() if k_ != ov(O.TR_UI + 6)} == {k_: x_ for k_, x_ in others.items() if k_ != ov(O.TR_UI + 6)}, f'R13 다른 글자는 그대로 {x}')
    check('현재 1000000 디나르' in load(O.TRAINING), 'R13 다시 그려도 같은 값'); clean('R13 최대 값')
    setup(school=2); load(O.TRAINING); check(ov(O.TR_UI + 13) == -1, 'R13 학교 3등급 전에는 없음')
    users = {w for f, w, ops in pa.walk(out) for code, a in ops
             if REV.get(code & 0x3FFFFFFF) in ('troop_set_slot', 'troop_get_slot', 'troop_slot_eq', 'troop_slot_ge') and O.TR_UI + 13 in a[1:] and T[O.STORE] in [x & IDX_MASK for x in a]}
    check(users == {O.TRAINING}, f'R13 슬롯 {O.TR_UI + 13}은 훈련 화면만 쓴다 {users}')

    # R14 설정값을 따라가는 문구(현재·다음 등급, 취소 패널·알림)
    for d_ in (25, 0, 90):
        for lv in range(1, fac['supply']['max'] + 1):
            setup(supply=lv); vm.s('oso_c_supply_disc', d_); vm.s('oso_fc_sel', idx['supply']); vm.s('oso_confirm', 0); tx = load(O.FACILITY); clean('R14 시설')
            check(f'현재: 식량 상점 {lv}단계 (2단계 {d_}% 할인)' in tx and (lv == fac['supply']['max'] or f'다음: 식량 상점 {lv + 1}단계 (2단계 {d_}% 할인)' in tx), f'R14 할인 {d_} {lv}등급 {tx}')
    setup(); vm.s('oso_c_supply_disc', 25); vm.s('oso_fc_sel', idx['supply']); check('다음: 식량 상점 1단계 (2단계 25% 할인)' in load(O.FACILITY), 'R14 미건설의 다음 등급')
    for pct in (80, 0, 100, 50):
        setup(); vm.s('oso_c_refund', pct); vm.s('oso_build_fac', idx['training']); vm.s('oso_build_lv', 1); vm.s('oso_build_paid', 15000); vm.s('oso_build_done', 400); vm.s('oso_confirm', 8)
        tx = load(O.FACILITY); check(f'훈련장 1등급 공사를 취소합니다.^{150 * pct} 디나르를 돌려받습니다.' in tx, f'R14 환불 {pct} {tx}'); clean('R14 취소 패널')
        vm.msgs = []; vm.run('oso_build_cancel'); check(vm.msgs == [f'공사를 취소하고 {150 * pct} 디나르를 돌려받았습니다.'], f'R14 환불 알림 {vm.msgs}')

    # R15 이름: 본부·관리인 순찰대 화면
    bare = lambda tx: [t for t in tx if '순찰대' in re.sub('(관리인|기사단|새) 순찰대', '', t)]  # noqa: E731
    # A120·A121 모든 화면: 글자만 있는 버튼 금지, 다섯 자리 이상은 글자 상자, 겹침·화면 밖·팝업 밖 글자 없음
    for w, trs in P.items():
        for code, a in trs[0]:
            n_ = REV.get(code & 0x3FFFFFFF)
            check(n_ != 'create_button_overlay', f'A120 {w}: 글자만 있는 버튼')
            check(n_ != 'create_number_box_overlay' or (a[2] >> TAG_SHIFT == 0 and a[2] <= 10000), f'A120 {w}: 다섯 자리 숫자 상자')
    hi = {f: fac[f]['max'] for f in O.FACILITIES}

    popped = set()

    def popup(what):
        x_, y_, w_, h_ = O.POPUP
        if popup_up(vm):        # 모집소는 자금이 0이면 수량이 0이라 확인 패널이 뜨지 않는다(그 상태는 게임에서 나오지 않는다)
            popped.add(what); check(foot_band(vm) == 0, f'DSN-29 {what}: 확인 패널이 떠 있는데 하단 바 띠가 보인다(불투명도 {foot_band(vm)})')
        for b in boxes(vm):
            check(b[0] in ('모집소',) or not (b[3] < y_ + h_ and b[4] > y_) or (b[1] >= x_ + 8 and b[2] <= x_ + w_ - 8), f'A121 {what}: 팝업 밖으로 나간 글자 {b}')
    for lv in ({}, hi):
        for fl in (0, 10 ** 9):
            setup(**lv); vm.s('oso_funds', fl); vm.members[mp] = {ps: 300, xb: 40}; vm.companions[mp] = 340
            for n in (O.RECRUIT, O.FINANCE, O.PROMOTE, O.GARRISON, O.FACILITY, O.TRAINING, O.STORAGE, O.STOCK, O.OPATROL, O.REPORT, O.HQ):
                vm.s('oso_confirm', 0); vm.s('oso_rc_qty', 999999); vm.s('oso_pm_qty', 999999); vm.items = getattr(vm, 'items', {})
                for tab in ((0, 1) if n == O.PROMOTE else (0,)):
                    for row_ in ((0, 1, 2) if n == O.PROMOTE else (0,)):
                        for dest in ((0, 1) if n in (O.PROMOTE, O.RECRUIT) else (0,)):
                            vm.s('oso_pm_tab', tab); vm.s('oso_pm_row', row_); vm.s('oso_pm_party', dest); vm.s('oso_rc_dest', dest)
                            load(n); clean(f'A120 {n} {fl} 탭 {tab} 줄 {row_} 대상 {dest}')
            for n, cs in ((O.RECRUIT, (1,)), (O.FINANCE, (2, 3)), (O.PROMOTE, (4, 5, 6, 12)), (O.FACILITY, (7, 8)), (O.CONFIG, (14, 15))):
                for c_ in cs:
                    vm.s('oso_fin_amt', -1); vm.s('oso_pm_tab', int(c_ == 5)); vm.s('oso_pm_row', 2 if c_ == 12 else 0); vm.s('oso_pm_qty', 5); vm.s('oso_rc_qty', 5); vm.s('oso_confirm', c_)
                    load(n); clean(f'A121 {n} 팝업 {c_}'); popup(f'{n} {c_}')
                vm.s('oso_confirm', 0)
            for pg in range(O.CFG_ROWS):
                vm.tslots[(T[O.STORE], O.CFG_PAGE_SLOT)] = pg; load(O.CONFIG); clean(f'A120 수치 설정 {pg}쪽')
    check(len(popped) == 11, f'DSN-29 확인 패널을 띄워 본 화면·종류 {sorted(popped)}')
    # 글자 상자: 숫자가 아니면 그대로, 범위 밖이면 자름, 상자 글자도 고침
    setup(); vm.s('oso_ar_min', 10000); load(O.RECRUIT)
    for x_, want in ((1234567, 1234567), ('abc', 1234567), ('', 1234567), (99999999, 10000000), (-5, 0)):
        vm.ops(P[O.RECRUIT][2], ov(56), x_); check(vm.g('oso_ar_min') == want and vm.overlays[ov(56)][1] == str(want), f'A120 글자 상자 {x_}: {vm.g("oso_ar_min")} {vm.overlays[ov(56)][1]}')
    setup(); vm.s('oso_rc_qty', 1); load(O.RECRUIT); vm.opened = []; vm.ops(P[O.RECRUIT][2], ov(44), 7)
    check(vm.g('oso_rc_qty') == 7 and vm.opened == [] and vm.overlays[ov(44)][1] == '7' and vm.overlays[ov(58)][1].startswith('합계 '), 'A120 모집 수량: 화면을 다시 열지 않음')
    setup(); hq_cat(vm, 9); tx = load(O.HQ); clean('R15 본부')
    check('관리인 순찰대: 0/3개' in tx and {'관리인 순찰대', '기사단 순찰대'} <= set(tx) and not bare(tx), f'R15 본부 {tx}')
    for n_ in (0, 3):
        setup(); t1 = N['p'].index('p_town_1')
        for k in range(n_):
            vm.parties[len(N['p']) + k] = dict(pt=N['pt'].index(O.PATROL_PT), slots={O.PATROL_TARGET_SLOT: t1}, pris={}, beh=3); vm.pos[len(N['p']) + k] = 5000; vm.companions[len(N['p']) + k] = 10
        tx = load(O.PATROL); clean('R15 순찰대 화면')
        check(tx[0] == '관리인 순찰대' and f'관리인 순찰대 {n_}/3개 (새 순찰대는 요새 관리인과 대화해 만듭니다)' in tx and not any('기사단 순찰대' in t for t in tx) and not bare(tx)
              and ('순찰 중인 관리인 순찰대가 없습니다.' in tx) == (n_ == 0), f'R15 순찰대 화면 {tx}')

    # R16·R17 문구 전수
    Q = oso_strings(out); check(len(Q) > 400 and list(Q)[:len(O.TEXTS)] == [k for k, _ in O.TEXTS], f'문구 목록 {len(Q)}')
    josa = re.compile(r'\{reg\d+\}(을\(를\)|를\(을\)|이\(가\)|가\(이\)|은\(는\)|는\(은\)|\(으\)로|\(을\)|\(이\)|\(은\)|(을|를|이|가|은|는|로|으로)(?![가-힣]))')
    num = [k for k, t in Q.items() if josa.search(t)]; check(not num, f'R16 숫자 뒤 조사 {num}')
    num = [k for k, t in Q.items() if k.startswith(('op_', 'pt_')) and k != 'op_pname' and re.search(r'순찰대 \{reg\d\}(?!:|/| 설정)', t)]; check(not num, f'R16 순찰대 번호 뒤는 쌍점 {num}')
    num = [k for k, t in Q.items() if k.startswith('pt_') and re.search(r'을\(를\)|이\(가\)', t)]; check(not num, f'R16 관리인 순찰대 문구 {num}')
    check({k for k, t in Q.items() if '(으)로' in t} == {'pm_cf_conv', 'pm_cf_line', 'op_refuge', 'od_ck_busy'}, 'R16 이름 뒤 조사는 그대로')
    num = [k for k, t in Q.items() if '데나르' in t]; check(not num and '디나르' in Q['stk_cap'], f'R17 데나르 {num[:5]}')
    dn = '데나르'.encode()
    for f in sorted(os.listdir(out)):
        if f.endswith('.txt'):
            with open(os.path.join(src, f), 'rb') as a, open(os.path.join(out, f), 'rb') as b:
                check(a.read().count(dn) == b.read().count(dn), f'R17 {f}: 데나르가 늘었다')
    num = [p_[0] for p_ in O.make_params(cfg)[0] if '데나르' in p_[4]]; check(not num, f'R17 설정 이름 {num[:5]}')
    check(not [k for k, t in Q.items() if '·' in t], '가운뎃점')
    # 편성 거부 조건마다 같은 문구가 뜨고, 문구에 그 조건이 있다
    for why, mark in (('off', '요새 사용 불가'), ('susp', '유지비 정지'), ('lv', '지휘부 등급'), ('out', '이미 출동'), ('unpaid', '운영비 대기'), ('min', '최소 인원'),
                      ('avail', '주둔군 건강 병력'), ('ok', '')):
        setup(command=0 if why == 'lv' else 1); vm.run('oso_op_defaults', 0); n_ = 5 if why == 'min' else 400 if why == 'avail' else 20
        for j, x in enumerate((1, pk, n_)):
            vm.tslots[(T[O.OPS], O.RS_BASE + j)] = x
        put(0, O.F_SIZE, n_); vm.s('oso_off', int(why == 'off')); vm.s('oso_suspended', int(why == 'susp')); put(0, O.F_STATE, O.ST_UNPAID if why == 'unpaid' else 0)
        if why == 'out':
            vm.parties[5000] = dict(pt=N['pt'].index(O.OP_PT), slots={}, pris={}); put(0, O.F_PARTY, 5000)
        vm.msgs = []; vm.run('oso_op_form', 0)
        check(vm.msgs == (['기사단 순찰대 1: 20명으로 편성했습니다.'] if why == 'ok' else [Q['op_form_fail']]) and mark in Q['op_form_fail'], f'R16 편성 거부 {why}: {vm.msgs}')
    # 알림 문구(레지스터 값까지). 바로 앞에서 편성한 순찰대 1
    vm.msgs = []; load(O.OPATROL); vm.ops(P[O.OPATROL][2], ov(O.OP_UI + 14)); check(vm.msgs == ['기사단 순찰대 1: 요새로 돌아옵니다.'], f'복귀 알림 {vm.msgs}')
    vm.msgs = []; vm.run('oso_op_clear', 0); check(vm.msgs == ['기사단 순찰대 1: 해산했습니다. 병력과 포로는 요새로 돌아왔습니다.'], f'해산 알림 {vm.msgs}')
    pid = len(N['p']) + 7
    for scr, want in (('oso_patrol_return', f'party{pid}: 요새로 귀환합니다. 도착하면 해산합니다.'), ('oso_patrol_disband', f'party{pid}: 해산했습니다. 포로 0명을 요새로 넘겼습니다.')):
        setup(); vm.parties[pid] = dict(pt=N['pt'].index(O.PATROL_PT), slots={O.PATROL_TARGET_SLOT: 1}, pris={}, beh=3); vm.pos[pid] = 5000; vm.companions[pid] = 10; vm.msgs = []
        vm.run(scr, pid); check(vm.msgs == [want], f'R16 {scr}: {vm.msgs}')

    # ---- 최종 검수 수정 지시서 3, 1절: 알림 구역(x 20~360, y 85~190)에 글자·버튼·목록 바탕·아이콘이 걸치지 않는다
    def zone(what):
        h = zone_hits(vm); check(not h, f'{what}: 알림 구역 침범 {h[:3]}'); clean(what)
    # DSN-03 기사단 순찰대: 병종 20개(최대). 앞 6개는 x 370 이상 두 열, 나머지는 '외 n개 병종'
    setup(command=1); vm.run('oso_op_defaults', 0); vm.tslots[(T[O.OPS], O.RS_BASE)] = O.RS_MAX
    for i in range(O.RS_MAX):
        vm.tslots[(T[O.OPS], O.RS_BASE + 1 + 2 * i)] = pk + i; vm.tslots[(T[O.OPS], O.RS_BASE + 2 + 2 * i)] = 2
    tx = load(O.OPATROL); zone('DSN-03 병종 20개'); ent = [b for b in boxes(vm) if re.search(r' 0/2$', b[0])]; more = f'외 {O.RS_MAX - 6}개 병종'
    check(len(ent) == 6 and all(b[1] >= 370 and b[2] <= 950 for b in ent) and more in tx and at(more) == [(370, 90)], f'DSN-03 병종 줄 {ent}')
    # DSN-04 모집소: 자동 보충 요약 줄(가장 긴 값)과 임금 안내
    for dest in (0, 1):
        setup(**hi); vm.s('oso_rc_dest', dest); vm.s('oso_ar_min', 10000000); tx = load(O.RECRUIT); zone(f'DSN-04 모집소 대상 {dest}')
        check([at(t) for t in tx if t.startswith('주둔군 ') and '남겨 둘 자금 10000000 디나르' in t] == [[(370, 154)]], f'DSN-04 요약 줄 자리 {tx}')
    # DSN-05 주둔군(안내, 고른 병종 줄과 수량 버튼), 창고(쪽 줄 바로 아래 안내), 관리인 순찰대 3개
    setup(**hi); tx = load(O.GARRISON); zone('DSN-05 주둔군'); check(at(Q['gs_hint']) == [(370, 166)], f'DSN-05 주둔군 안내 자리 {at(Q["gs_hint"])}')
    vm.tslots[(T[O.STORE], O.GS_SEL)] = pk; tx = load(O.GARRISON); zone('DSN-05 주둔군 병종 고름')
    check(Q['gs_hint'] not in tx and [vm.ovpos[k] for k, o_ in vm.overlays.items() if o_[1] and o_[1].startswith('해산: ')] == [(370, 166)] and at('해산') == [(834 + 110 // 2, 126 + 13 - O.TB_H // 2)], f'DSN-05 고른 병종 줄 {at("해산")} {tx}')
    vm.tslots[(T[O.STORE], O.GS_SEL)] = 0
    for lv, pages in ((1, 1), (2, 2), (3, 3), (3, 4), (3, 5), (3, 10)):
        setup(storage=lv); vm.s(f'oso_c_storage_pages{lv}', pages); load(O.STORAGE); zone(f'DSN-05 창고 {pages}쪽'); n_ = min(pages, 5)
        check(at(Q['sto_note']) == [(70, 528 - 62 * n_)], f'DSN-05 창고 안내는 왼쪽 열 마지막 줄 바로 아래 {pages}쪽: {at(Q["sto_note"])}')
    setup(); t1 = N['p'].index('p_town_1')
    for k in range(3):
        vm.parties[len(N['p']) + k] = dict(pt=N['pt'].index(O.PATROL_PT), slots={O.PATROL_TARGET_SLOT: t1}, pris={}, beh=3); vm.pos[len(N['p']) + k] = 5000; vm.companions[len(N['p']) + k] = 10
    load(O.PATROL); zone('DSN-05 관리인 순찰대 3개'); check(at(Q['pt_note']) == [(70, 258)], f'DSN-05 관리인 순찰대 안내 자리 {at(Q["pt_note"])}')
    # DSN-06 본부: 대분류마다, 그리고 상태 줄(슬롯 20)에 뜰 수 있는 가장 긴 문구로
    for c in range(len(O.CATS)):
        setup(**hi); vm.tslots[(T[O.STORE], O.HQ_CAT_SLOT)] = c; load(O.HQ); zone(f'DSN-06 본부 대분류 {c}')
    seen = set()
    for n_, (key, _) in enumerate(O.FEATURES):
        if key in O.SHOP_LOCK:
            setup(); hq_cat(vm, n_); load(O.HQ); vm.ops(P[O.HQ][2], ov(n_)); seen.add(vm.overlays[ov(20)][1]); zone(f'DSN-06 본부 잠긴 기능 {key}')
    check(len(seen) == len(O.SHOP_LOCK) and all('1등급 이상이어야' in t for t in seen), f'DSN-06 잠긴 기능 안내 {seen}')
    long_ = max((nm for _, nm in O.FEATURES), key=text_width); setup(); load(O.HQ); o_ = vm.overlays[ov(20)]
    for q in ('shop_need', 'shop_closed', 'shop_no_uis', 'hq_soon', 'hq_status'):
        vm.overlays[ov(20)] = type(o_)((o_[0], Q[q].replace('{s0}', long_), *o_[2:])); zone(f'DSN-06 본부 상태 줄 {q}')
    vm.overlays[ov(20)] = o_

    # ---- 최종 검수 수정 지시서 3, 2절: 배치와 겹침
    named = lambda t_: [b for b in boxes(vm) if b[0] == t_]  # noqa: E731
    icon_boxes = lambda nm: [b for b in mesh_boxes(vm) if b[0].startswith(f'아이콘 {nm} ')]  # noqa: E731
    apart = lambda p, q: p[2] <= q[1] or q[2] <= p[1] or p[4] <= q[3] or q[4] <= p[3]  # noqa: E731
    # DSN-11 기사단 순찰대: 프리셋 버튼의 오른쪽 끝을 옆의 병력 아이콘이 덮지 않는다. 인원 선택 버튼과 8 이상 떨어지고 폭은 tb_width 이상
    setup(command=1); vm.run('oso_op_defaults', 0); load(O.OPATROL); pb, rb, ic = named(Q['op_preset']), named(Q['op_roster']), icon_boxes('force')
    check(len(pb) == 1 and len(rb) == 1 and ic and all(apart(pb[0], i_) for i_ in ic) and min(i_[1] for i_ in ic) - pb[0][2] >= 8 and rb[0][1] - pb[0][2] >= 8
          and pb[0][2] - pb[0][1] >= O.tb_width('op_preset'), f'DSN-11 프리셋 버튼 {pb} 인원 선택 {rb} 아이콘 {ic}')
    # DSN-12 본부 기능 버튼: 같은 줄의 버튼은 폭이 같고, 문구 양옆 여백이 10 이상(글자가 줄지 않는다), 이웃과 겹치지 않고 상자(x 50~950) 안
    for c, (ck, _, ks) in enumerate(O.CATS):
        setup(**hi); vm.tslots[(T[O.STORE], O.HQ_CAT_SLOT)] = c; load(O.HQ); fb = game_buttons(vm, 226); sl_ = [(b[0], b[2] - b[1], round(btn_slack(b[0], b[2] - b[1], 44), 1)) for b in fb]
        check(len(fb) == len(ks) and len({b[2] - b[1] for b in fb}) == 1 and all(p[2] <= q[1] for p, q in zip(fb, fb[1:])) and fb[0][1] >= 50 and fb[-1][2] <= 950, f'DSN-12 본부 기능 버튼 줄 {ck}: {sl_}')
        check(all(s_ >= (10 if ck in ('money', 'scout') else 9) for *_, s_ in sl_), f'DSN-12 본부 기능 버튼 문구 여백 {ck}: {sl_}')
    # DSN-29 평소 화면의 하단 바 띠는 보인다(확인 패널 상태는 위 popup이 본다)
    setup(**hi); vm.s('oso_confirm', 0); load(O.HQ); check(foot_band(vm) == O.INK_BAR[1], f'DSN-29 평소 하단 바 띠 {foot_band(vm)}')
    # DSN-29 보정: 띠 번호를 FOOT_L에 두는 연산은 foot=True(OSO·OMCS 화면)일 때만 들어간다. 같은 틀을 쓰는 DFES·보석 꺼내기 화면(foot 없이 부른다)의 생성 결과는 그대로다
    fr = lambda **kw: O.frame({'mesh_white_plane': 1}, lambda x, y: [], 'x', **kw)  # noqa: E731
    check(fr() == [x for x in fr(foot=True) if O.FOOT_L not in x] and sum(O.FOOT_L in x for x in fr(foot=True)) == 1 and not any(O.FOOT_L in x for x in fr()),
          f'DSN-29 틀의 띠 번호 저장은 foot=True일 때만 {fr(foot=True)}')
    # DSN-31 승급소: 변환·승급 버튼 줄(아래 끝 582)과 그 아래 설명 줄 사이. 글자 상자 모형으로 10 이상(게임에서는 2~3 덜 떨어져 보인다. 고치기 전 8)
    for dest in (0, 1):
        setup(**hi); vm.s('oso_pm_party', dest); vm.s('oso_pm_tab', 0); vm.s('oso_pm_row', 0); vm.s('oso_confirm', 0); load(O.PROMOTE)
        wb = [b for b in boxes(vm) if ' - 대상: ' in b[0]]; tabs = [b for b in game_buttons(vm) if b[3] == 582]; well = [b for b in mesh_boxes(vm) if b[0].startswith('목록 바탕')]
        check(len(wb) == 1 and len(tabs) >= 2 and min(t_[3] for t_ in tabs) - wb[0][4] >= 10 and well and wb[0][3] >= max(b[4] for b in well), f'DSN-31 승급소 설명 줄 {wb} 버튼 {tabs} 대상 {dest}')

    # DSN-02 시설(Task 3-A): 목록 13줄은 오른쪽 열(줄 589~944, 바탕 583~950), 상세는 왼쪽 열(판 50~565, 바탕과 18 떨어짐). 상세의 글자·아이콘·버튼은 그리는 모든 상태에서
    # 알림 구역 밖(y 192 이상)이고 판 안(위 끝 586, 좌우 70~557)이며 서로 겹치지 않는다. 구역 검사 예외(ZONE_SKIP)는 없다
    check(not ZONE_SKIP, f'DSN-02 구역 검사 예외 없음 {ZONE_SKIP}')
    rb_ = lambda **kw: O.row_button({'mesh_oso_row_s': 1, 'mesh_oso_row_s_down': 2}, lambda x, y: [f'place {x} {y}'], 's', 100, [], **kw)  # noqa: E731
    check(rb_() == rb_(x=O.ROW_X['s']) and f'place 589 {100 + O.ROW_DY}' in rb_(x=589) and rb_(x=589) != rb_(), f'DSN-02 줄 왼쪽 끝 인자: 주지 않으면 ROW_X 그대로 {rb_(x=589)[-1:]}')
    fseen = set(); ci = idx['cko']; seen43 = {}

    def fac_state(what):
        tx = [o[1] for o in vm.overlays.values() if o[1]]; h = zone_hits(vm); check(not h, f'DSN-02 {what}: 알림 구역 침범 {h[:3]}'); clean(f'DSN-02 {what}')
        mb = mesh_boxes(vm); rows_ = sorted((b for b in boxes(vm) if b[0] == IMG), key=lambda b: -b[3]); well = [b for b in mb if b[0].startswith('목록 바탕')]; cd = [b for b in mb if b[0].startswith('판 (50, 94, ') and b[4] - b[3] > 100]
        check([b[1:] for b in rows_] == [(589, 589 + 355, 548 + O.ROW_DY - 37 * i_, 548 + O.ROW_DY - 37 * i_ + O.ROW_H) for i_ in range(13)], f'DSN-02 {what}: 줄 13개의 자리 {rows_[:2]}')
        check(len(well) == 1 and len(cd) == 1 and (well[0][1], well[0][2]) == (583, 950) and cd[0][1] == 50 and well[0][1] - cd[0][2] == 18 and cd[0][4] == 586, f'DSN-02 {what}: 목록 바탕 {well} 상세 판 {cd}')
        ic = [m for m in mb if m[0].startswith('아이콘') and 85 < m[4] and m[3] < 592]; det = [b for b in boxes(vm) + ic if b[1] < 583 and 85 < b[4] and b[3] < 592]
        out_ = [b for b in det if not (70 <= b[1] and b[2] <= 557 and 192 <= b[3] and b[4] <= 586)]; check(len(det) >= 3 and not out_, f'DSN-02 {what}: 상세 판 밖이거나 y 192 아래 {out_[:3]}')
        hit = [(i_[0], b[0]) for i_ in ic for b in boxes(vm) if not apart(i_, b)]; check(not hit, f'DSN-02 {what}: 아이콘과 겹침 {hit[:3]}')
        gb = {b[0]: b for b in game_buttons(vm) if b[3] != 24}; check(all(b[3] >= 197 and b[2] - b[1] == 184 for b in gb.values()) and set(gb) <= {'건설', '공사 취소'}, f'DSN-02 {what}: 버튼 {gb}')
        for t_, ic_ in (('건설', 'workshop'), ('공사 취소', 'cancel')):      # 수정 지시서 7 DSN-43: 버튼 자리와 그 왼쪽 아이콘(자리, 색)을 모은다
            if t_ in gb:
                seen43.setdefault(t_, set()).add((gb[t_][1], gb[t_][2], gb[t_][3], tuple(sorted((x_, y_, c_ if t_ != '건설' else None) for n_, x_, y_, c_ in icons(vm) if n_ == ic_ and 85 < y_ < 592))))
        fseen.update(k for k in ('fc_why_max', 'fc_why_busy', 'fc_why_cko_both', 'fc_why_cko_honor', 'fc_why_cko_gems', 'fc_why_req', 'fc_why_funds', 'fc_next_max', 'fc_susp', 'fc_idle') if Q[k] in tx)
        fseen.update(k for k, on_ in (('build', '건설' in gb), ('cancel', '공사 취소' in gb), ('build+cancel', '건설' in gb and '공사 취소' in gb), ('max+cancel', '공사 취소' in gb and Q['fc_why_max'] in tx), ('building', any(t.startswith('건설 중: ') for t in tx)),
                                      ('next', any(t.startswith('다음 등급 비용 ') for t in tx)), ('req_ok', any(t.startswith('선행 조건: ') and t.endswith('(충족)') for t in tx)),
                                      ('req_no', any(t.startswith('선행 조건: ') and t.endswith('(미충족)') for t in tx)), ('cko_req', any(t.startswith('선행 조건: 명예 ') for t in tx))) if on_)
    for i_, f_ in enumerate(O.FACILITIES, 1):
        for lv_ in range(fac[f_]['max'] + 1):
            for base in ({}, hi):
                for mode in ('보통', '자금 0', '이 시설 공사 중', '다른 공사 중 + 유지비 정지'):
                    setup(**{**base, f_: lv_}); vm.s('oso_confirm', 0); vm.s('oso_fc_sel', i_); vm.s('player_honor', 10 ** 5); vm.gems = 99; vm.s('oso_funds', 0 if mode == '자금 0' else 10 ** 8)
                    if '공사 중' in mode:
                        bf = i_ if mode.startswith('이') else 1 + i_ % 13; vm.s('oso_build_fac', bf); vm.s('oso_build_lv', 1); vm.s('oso_build_paid', 15000); vm.s('oso_build_done', vm.hours + 100)
                    vm.s('oso_suspended', int('정지' in mode)); load(O.FACILITY); fac_state(f'{f_} {lv_}등급 {"최고 등급 바탕" if base else "처음 등급 바탕"} {mode}')
    for h_, g_ in ((0, 0), (0, 99), (10 ** 5, 0), (10 ** 5, 99)):
        for susp in (0, 1):
            setup(**{**hi, 'cko': 0}); vm.s('oso_confirm', 0); vm.s('oso_fc_sel', ci); vm.s('player_honor', h_); vm.gems = g_; vm.s('oso_funds', 10 ** 8); vm.s('oso_suspended', susp); load(O.FACILITY)
            fac_state(f'개인 기사단 지부 명예 {h_} 보석 {g_} 정지 {susp}')
    want_ = {'fc_why_max', 'fc_why_busy', 'fc_why_cko_both', 'fc_why_cko_honor', 'fc_why_cko_gems', 'fc_why_req', 'fc_why_funds', 'fc_next_max', 'fc_susp', 'fc_idle', 'build', 'cancel', 'max+cancel', 'building', 'next',
             'req_ok', 'req_no', 'cko_req'}
    check(fseen == want_, f'DSN-02 상세의 모든 상태를 그려 봤다: 빠진 것 {sorted(want_ - fseen)}')
    # 수정 지시서 7 DSN-43: (가) 공사 중 사유 문구는 자신·다른 시설 모두에 맞는 글. (나) 공사 취소는 건설과 같은 자리(아이콘 x 74, 버튼 x 108~292, y 197). 두 버튼이 함께 그려지는 상태는 없다. (다) 공사 취소 아이콘은 붉은색
    b43, c43 = sorted(seen43.get('건설', ())), sorted(seen43.get('공사 취소', ()))
    check(Q['fc_why_busy'] == '공사가 진행 중이라 지금은 건설할 수 없습니다.', f'DSN-43 공사 중 사유 문구 {Q["fc_why_busy"]}')
    check(len(b43) == 1 and len(c43) == 1 and b43[0][:3] == c43[0][:3] == (108, 292, 197) and [x[:2] for x in b43[0][3]] == [x[:2] for x in c43[0][3]] == [(74, 201)], f'DSN-43 공사 취소 = 건설 자리: 건설 {b43} 공사 취소 {c43}')
    check(len(c43) == 1 and [x[2] for x in c43[0][3]] == [ICON_RED], f'DSN-43 공사 취소 아이콘은 붉은색 {c43}')
    check('build+cancel' not in fseen, 'DSN-43 건설과 공사 취소가 함께 그려지는 상태는 없다')
    vm.s('player_honor', 0); vm.gems = 0

    # ---- 최종 검수 수정 지시서 3, 3절: 표시 규칙
    fname = dict(O.FEATURES)
    # DSN-19 수치 설정: 이 쪽 기본값도 모두 기본값과 같은 위험 버튼 색(왼쪽 아이콘도 붉은색)
    setup(**hi); vm.s('oso_confirm', 0); vm.tslots[(T[O.STORE], O.CFG_PAGE_SLOT)] = 0; load(O.CONFIG)
    check(col('이 쪽 기본값') == [DANGER] and col('모두 기본값') == [DANGER] and sorted((n_, c_) for n_, _, _, c_ in icons(vm) if n_ in ('reset', 'clear')) == [('clear', ICON_RED), ('reset', ICON_RED)],
          f"DSN-19 기본값 버튼 색 {col('이 쪽 기본값')} {col('모두 기본값')} {icons(vm)}")
    # DSN-32 본부: 시설이 없어 잠긴 상점 버튼은 흐린 글자(지으면 보통 색). 같은 줄의 다른 기능 버튼은 그대로
    for n_, (key, nm) in enumerate(O.FEATURES):
        if key in O.SHOP_LOCK:
            oth = [k2 for _, _, ks in O.CATS if key in ks for k2 in ks if k2 not in O.SHOP_LOCK]
            for lv_ in (0, 1):
                setup(**{**hi, key: lv_}); hq_cat(vm, n_); load(O.HQ)
                check(col(nm) == [O.MUTED if lv_ == 0 else None] and all(col(fname[k2]) == [None] for k2 in oth), f'DSN-32 본부 {key} 버튼({lv_}등급) 글자색 {col(nm)}')
    check(not [k for k, v in Q.items() if '비어 있음' in v], f"DSN-32 빈 항목 표기는 (빈 자리): {[k for k, v in Q.items() if '비어 있음' in v]}")
    # DSN-34 제목 아이콘 = 그 화면으로 들어가는 버튼의 아이콘(본부의 기능 버튼, 창고의 재고 버튼, 설정의 수치 설정 버튼)
    pairs, titles = {}, {}
    for n_, (key, nm) in enumerate(O.FEATURES):
        if key in O.OPENS and O.OPENS[key] in P and key != 'presets':      # 프리셋 화면의 제목 아이콘은 test_oso_preset.py가 본다(이 해석기에 없는 연산을 쓴다)
            setup(**hi); vm.s('oso_confirm', 0); hq_cat(vm, n_); load(O.HQ); b_ = [b for b in game_buttons(vm, 226) if b[0] == nm]
            ic_ = [i_[0] for i_ in icons(vm) if b_ and i_[2] == 278 and i_[1] == (b_[0][1] + b_[0][2]) / 2 - 17]
            load(O.OPENS[key]); pairs[nm] = (ic_, title_icon(vm)); titles[nm] = title_text(vm)
    setup(**hi); vm.s('oso_confirm', 0); load(O.STORAGE); ic_ = [i_[0] for i_ in icons(vm) if (i_[1], i_[2]) == (209, 27)]; load(O.STOCK); pairs['창고 재고'] = (ic_, title_icon(vm))
    load(O.SETTINGS); ic_ = [i_[0] for i_ in icons(vm) if (i_[1], i_[2]) == (357, 395)]; vm.tslots[(T[O.STORE], O.CFG_PAGE_SLOT)] = 0; load(O.CONFIG); pairs['수치 설정'] = (ic_, title_icon(vm))
    check(len(pairs) == len(O.OPENS) + 1 and all(len(a_) == 1 and a_ == b_ for a_, b_ in pairs.values()), f'DSN-34 진입 버튼 아이콘과 제목 아이콘 {pairs}')
    # ---- 수정 지시서 3의 4절: 문구
    bad = lambda *ws: sorted(k for k, v in Q.items() if any(w in v for w in ws))  # noqa: E731
    feat = dict(O.FEATURES)
    check(len(titles) == len(O.OPENS) - 1 and all(v == [k] for k, v in titles.items()), f'DSN-38 본부 기능 버튼 이름 = 도착 화면 제목 {titles}')
    check(feat['supply'] == O.FAC_NAMES['supply'] == '보급창고' and Q['od_title'] == feat['orders'] == '기사단 관리' and Q['gq_title'] == Q['gq_open'] == '기사단 관계와 퀘스트' and Q['ei_title'] == feat['eximp'],
          f"DSN-38 진입 버튼 이름과 제목 {feat['supply']} / {Q['od_title']} / {Q['gq_title']} / {Q['ei_title']}")
    check(not bad('세요'), f'DSN-22b OSO 문구의 -세요 {bad("세요")}')
    check(not bad('이전 쪽', '다음 쪽') and (Q['cfg_prev'], Q['cfg_next']) == ('이전', '다음'), f'DSN-21e 쪽 넘김 버튼 이름 {bad("이전 쪽", "다음 쪽")}')
    check(not bad('성채', '건물'), f'DSN-21f 요새·시설 용어 {bad("성채", "건물")}')
    check(not bad('돌아가기') and Q['gq_back'] == '뒤로' and Q['op_sel'] == '지휘 본부로' and Q['to_hq'] == '본부로', f"DSN-21d 복귀 버튼 이름 {Q['gq_back']} / {Q['op_sel']}")
    check('이상이어야 열립니다' in Q['shop_need'], f"DSN-22a {Q['shop_need']}")
    check(Q['ps_name'] == '이름:', f"DSN-22c {Q['ps_name']}")
    check(not bad('PCTF 병종') and '병종 공방 병종' in Q['ei_pv_refund'] and 70 + text_width(Q['ei_pv_refund'].replace('{reg1}', '9999').replace('{reg2}', '9999999')) * 0.88 <= 930,
          f"DSN-40a 환급 안내 {Q['ei_pv_refund']}")
    check(not bad('인벤토리', '파티', '캠프'), f'DSN-41 OSO 문구의 용어 {bad("인벤토리", "파티", "캠프")}')
    # 수정 지시서 3 추가 작업 E(DSN-21f): 가져오기 미리보기 줄은 갈래 이름 바로 뒤에 같은 낱말을 다시 쓰지 않는다('시설: 시설 n개' → '시설: n개')
    dup = sorted(k for k, v in Q.items() if k.startswith('ei_pv_') and re.match(r'(\S+): \1 ', v))
    check(not dup and Q['ei_pv_bld'] == '시설: {reg1}개의 등급이 오릅니다.', f"DSN-21f 미리보기 줄의 낱말 겹침 {dup} / {Q['ei_pv_bld']}")
    # 수정 지시서 3 추가 작업 F(DSN-39 나): 값 앞의 표시 라벨은 '현재'. 문장 속 부사 '지금은 ...'은 그대로 둔다
    now_ = sorted(k for k, v in Q.items() if re.search(r'(?<![가-힣])지금 (\{reg\d\}|설정)', v))      # '소지금 {reg1}'은 다른 낱말
    check(not now_ and '현재 {reg4}명 가능' in Q['op_row_wait'] and '^현재 설정(수치 설정, 치트)이' in Q['fs_cf_load'] and '파일에 현재 설정을 덮어씁니다.' in Q['fs_cf_save'] and Q['rc_none'].startswith('지금은 '),
          f"DSN-39 표시 라벨 '현재' {now_} / {Q['op_row_wait']} / {Q['fs_cf_load']} / {Q['fs_cf_save']}")


# ---------------------------------------------------------------- 3-P19. UX 흐름(묶음 다, R18~R22)
def vm_p19c_tests(out, cfg):
    print('[3-P19] 해석기: UX 흐름(R18~R22)')
    vm = VM(out); T, N = vm.trp, vm.N
    blk = list(pa.walk(out)); P = {}
    for f, w, ops in blk:
        if f == 'presentations' and w.startswith('prsnt_oso'):
            P.setdefault(w, []).append(ops)
    head = next(ops for f, w, ops in blk if f == 'menus' and w == 'menu_stronghold')
    g_s = [ops for f, w, ops in blk if w == 'menu_stronghold.mno_oso_garrison'][1]
    ST, pl = T[O.STORE], T['trp_player']; sh, mp = N['p'].index(O.SH), N['p'].index('p_main_party')
    pk, ps, xb = T['trp_phoenix_knight'], T['trp_phoenix_squire'], T['trp_mercenary_armcrossbow']
    ov = lambda k: vm.tslots.get((ST, k), 0)  # noqa: E731
    put = lambda k, x: vm.tslots.__setitem__((ST, k), x)  # noqa: E731
    ok_s, no_s = O.CONFIRM_SLOTS

    def load(n):
        vm.overlays.clear(); vm.next_ov = 0; vm.ops(P[n][0])
        return [o[1] for o in vm.overlays.values() if o[1]]

    def press(n, slot):
        """화면을 새로 그리고 그 슬롯의 버튼을 누른다. 버튼이 없으면 아무 일도 없는 번호."""
        load(n); o = ov(slot); vm.msgs = []; vm.opened = []; vm.ops(P[n][2], o if o != -1 else -99)
        return o != -1

    def esc(n):
        vm.opened = []; vm.key = 1; vm.ops(P[n][1]); vm.key = None

    # ---- R18 수치 설정의 기본값 버튼
    P_, _rc = O.make_params(cfg); keys = [k for k, *_ in P_]; cs = lambda k: O.CFG_UI + k  # noqa: E731
    pages = sorted({x[5] for x in P_ if x[5] >= 0})
    texts = {22: '이 쪽의 값을 기본값으로 되돌립니다.', 23: f'{len(pages)}쪽 모든 값을 기본값으로 되돌립니다.'}
    vals = lambda: {k: vm.g(f'oso_c_{k}') for k in keys}  # noqa: E731
    nbox = lambda: sum(o[0] in ('create_number_box_overlay', 'create_simple_text_box_overlay') for o in vm.overlays.values())  # noqa: E731
    nrow = lambda pg: len([x for x in P_ if x[5] == pg])  # noqa: E731
    OLD = {'osoconfig': {'x': 1}}

    def dirty(pg):
        vm.reset(); vm.saves = 0
        for k, d, lo, hi, *_r in P_:
            vm.s(f'oso_c_{k}', lo if d != lo else hi)
        vm.files = copy.deepcopy(OLD); put(O.CFG_PAGE_SLOT, pg)
        return vals()
    for pg in pages:
        for btn, cf in ((22, 14), (23, 15)):
            b = dirty(pg); w_ = f'R18 {pg}쪽 {btn}'
            check(press(O.CONFIG, cs(btn)) and (vm.g('oso_confirm'), vals(), vm.files, vm.saves, vm.opened) == (cf, b, OLD, 0, [O.CONFIG]), f'{w_}: 누르면 패널만')
            tx = load(O.CONFIG); check(texts[btn] in [t.split('^')[0] for t in tx] and tx[-2:] == ['확인', '취소'] and len(tx) == 4 and nbox() == 0, f'{w_}: 패널 {tx[:5]} {nbox()}')
            check(not overlaps(vm) and all(200 <= x[1] and x[2] <= 800 for x in boxes(vm) if '되돌립니다' in x[0]), f'{w_}: 패널 배치')
            check(all(ov(cs(k)) == -1 for k in range(25)), f'{w_}: 패널이 뜨면 본문 번호 없음')
            for k in range(25):            # 지난 오버레이 번호가 남아 있다고 보아도 이벤트가 살아 있지 않다
                put(cs(k), 700 + k); vm.opened = []; vm.ops(P[O.CONFIG][2], 700 + k, 7)
                check((vals(), vm.saves, vm.opened, ov(O.CFG_PAGE_SLOT), vm.g('oso_confirm')) == (b, 0, [], pg, cf), f'{w_}: 패널 중 {k}번 이벤트 무시')
            press(O.CONFIG, no_s); check((vals(), vm.saves, vm.files, vm.g('oso_confirm'), vm.opened) == (b, 0, OLD, 0, [O.CONFIG]), f'{w_}: 취소')
            press(O.CONFIG, cs(btn)); load(O.CONFIG); esc(O.CONFIG); check((vals(), vm.saves, vm.g('oso_confirm'), vm.opened) == (b, 0, 0, [O.CONFIG]), f'{w_}: Esc는 패널만')
            load(O.CONFIG); check(nbox() == nrow(pg) and ov(ok_s) == ov(no_s) == -1, f'{w_}: 닫으면 본문'); esc(O.CONFIG); check(vm.opened == [O.SETTINGS], f'{w_}: 다시 Esc면 설정으로')
            press(O.CONFIG, cs(btn)); press(O.CONFIG, ok_s)
            want = {k: d if btn == 23 or p_ == pg else b[k] for k, d, _l, _h, _t, p_ in P_}
            check((vals(), vm.files['osoconfig'], vm.saves, vm.g('oso_confirm'), vm.opened, ov(O.CFG_PAGE_SLOT)) == (want, {k.replace('_', ' '): x for k, x in want.items()}, 1, 0, [O.CONFIG], pg), f'{w_}: 확인')
    vm.reset(); vm.s('oso_confirm', 11); load(O.SETTINGS); vm.ops(P[O.SETTINGS][2], ov(32)); check(vm.g('oso_confirm') == 0 and vm.opened[-1:] == [O.CONFIG], 'R18 들어갈 때 남은 확인 번호를 지움')
    load(O.CONFIG); check(nbox() == nrow(0), 'R18 들어가면 본문')
    cv = (2 << TAG_SHIFT) | vm.var['oso_confirm']
    users = {w for f, w, ops in blk for code, a in ops if REV.get(code & 0x3FFFFFFF) in ('eq', 'assign') and a[0] == cv and a[1] in (14, 15)}
    check(users == {O.CONFIG}, f'R18 확인 번호 14·15는 수치 설정만 {users}')

    # ---- R19 엔진 화면을 닫으면 원래 화면으로
    RS = O.RET_SLOT

    def setup(g=None, storage=2, days=0, off=0, lv=1, susp=0, slot11=6):
        world(vm, pk, days=days, off=off, slot11=slot11); vm.s('oso_version', O.VERSION); vm.s('oso_lv_barracks', lv); vm.s('oso_lv_storage', storage); vm.s('oso_suspended', susp)
        g = dict(g or {pk: 50, ps: 80}); vm.members = {sh: g, mp: {}}; vm.companions = {sh: sum(g.values()), mp: 0}; vm.free = {mp: 1000}; vm.inv_free = {T[x]: 96 for x in O.STORES}
        vm.parties = {sh: dict(pt=-1, slots={}, pris={})}

    def menu():
        vm.opened = []; vm.screen = None; vm.msgs = []; vm.seq = []; vm.ops(head)

    for k in (1, 2):
        setup(); press(O.STORAGE, O.ST_UI + k); check(vm.closed and vm.jumped[-1:] == [O.MENU] and vm.opened == [], f'R19 창고 {k}쪽 요청')
        menu(); check((vm.screen, vm.opened, ov(RS)) == (('loot', T[O.STORES[k - 1]]), [], 2), f'R19 창고 {k}쪽: 여는 차례에는 전리품 화면만 {vm.opened} {ov(RS)}')
        vm.s('oso_confirm', 9); menu(); check((vm.opened, vm.screen, ov(RS), vm.g('oso_confirm')) == ([O.STORAGE], None, 0, 0), f'R19 닫으면 창고 {vm.opened}')
        menu(); check((vm.opened, vm.screen) == ([], None), 'R19 한 번만')
    setup(susp=1); press(O.STORAGE, O.ST_UI + 1); menu(); menu(); check(vm.opened == [O.STORAGE], 'R19 정지 중에도 창고로(A44)')
    setup(storage=3); vm.s('oso_c_storage_pages3', 10)
    for k in range(1, 11):                # 이어서 다른 쪽
        press(O.STORAGE, O.ST_UI + k); menu(); check((vm.screen, vm.opened) == (('loot', T[O.STORES[k - 1]]), []), f'R19 {k}쪽'); menu(); check((vm.screen, vm.opened) == (None, [O.STORAGE]), f'R19 {k}쪽을 닫음')
    menu(); check(vm.opened == [], 'R19 끝')
    setup(); press(O.GARRISON, O.GS_UI + 7); menu(); check((vm.screen, vm.opened, ov(RS)) == (('exchange', 1), [], 1), f'R19 교환: 여는 차례 {vm.opened}')
    vm.s('oso_confirm', 11); menu(); check((vm.opened, vm.screen, ov(RS), vm.g('oso_confirm')) == ([O.GARRISON], None, 0, 0), f'R19 교환을 닫으면 주둔군 {vm.opened}')
    menu(); check((vm.opened, vm.screen) == ([], None), 'R19 교환 한 번만')
    # 상점(UIS 화면)을 닫으면 본부(2026-11-29 게임 내: 닫을 때 요새 메뉴 머리가 한 번 다시 돈다)
    shops = (('stable', 7), ('supply', 8), ('armory', 12))
    for key, b_ in shops:
        for lv_ in range(1, cfg['facilities'][key]['max'] + 1):
            setup(); vm.s(f'oso_lv_{key}', lv_); put(O.HQ_CAT_SLOT, 3); press(O.HQ, O.UI_SLOT + b_); check((vm.opened, ov(RS), vm.jumped) == ([O.UIS.PRSNT], 3, []), f'R19 상점 {key} {lv_}등급 {vm.opened} {ov(RS)}')
            vm.s('oso_confirm', 9); menu(); check((vm.opened, vm.screen, ov(RS), vm.g('oso_confirm'), ov(O.HQ_CAT_SLOT)) == ([O.HQ], None, 0, 0, 3), f'R19 상점 {key}을 닫으면 본부 {vm.opened}')
            menu(); check((vm.opened, vm.screen) == ([], None), f'R19 상점 {key} 한 번만')
        for kw_, want in ((dict(), 0), (dict(susp=1), 1)):          # 0등급, 정지 중: 열리지 않으면 표시도 없다
            setup(**kw_); vm.s(f'oso_lv_{key}', want); put(O.HQ_CAT_SLOT, 3); press(O.HQ, O.UI_SLOT + b_); check((vm.opened, ov(RS)) == ([], 0), f'R19 열리지 않은 상점 {key} {vm.opened} {ov(RS)}'); menu(); check(vm.opened == [], f'R19 열리지 않은 상점 {key} 뒤')
    setup({pk: 50, xb: 400}); put(RS, 3); menu(); check([x[0] for x in vm.seq] == ['msg', 'open'] and vm.opened == [O.HQ], f'R19 상점 뒤에도 한도 반환이 먼저 {vm.seq}')
    # 반환(A7·A39)이 먼저
    setup({pk: 50, xb: 300}); press(O.GARRISON, O.GS_UI + 7); menu(); vm.members[sh][xb] += 77; vm.companions[sh] += 77; menu()
    check(vm.companions[sh] == 400 and vm.members[mp] == {xb: 27} and [x[0] for x in vm.seq] == ['msg', 'open'] and '27명을 부대로' in vm.seq[0][1] and vm.opened == [O.GARRISON], f'R19 한도 반환 뒤 주둔군 {vm.seq}')
    setup({pk: 50, xb: 400}, lv=2, susp=1); press(O.GARRISON, O.GS_UI + 7); menu(); check(ov(O.PRE_EXCHANGE_SLOT) == 451, 'R19 정지 중 연 때 인원'); vm.members[sh][xb] += 30; vm.companions[sh] += 30; menu()
    check(vm.companions[sh] == 450 and vm.members[mp] == {xb: 30} and vm.seq[-1:] == [('open', O.GARRISON)] and '30명을 부대로' in vm.seq[0][1] and ov(O.PRE_EXCHANGE_SLOT) == 0, f'R19 정지 중 반환 뒤 {vm.seq}')
    setup({pk: 50, xb: 400}); vm.free = {mp: 0}; put(RS, 1); menu(); check([x[0] for x in vm.seq] == ['msg', 'open'] and '초과 50명' in vm.seq[0][1], f'R19 자리 부족 안내 뒤 {vm.seq}')
    # 요새 메뉴 선택지로 연 교환 화면은 메뉴로
    for left in (0, 1, 2, 3):
        setup(); put(RS, left); vm.ops(g_s); check(vm.screen == ('exchange', 1) and ov(O.PRE_EXCHANGE_SLOT) == 131, 'R19 선택지'); menu(); check((vm.opened, vm.screen) == ([], None), f'R19 선택지로 열면 메뉴로 (남은 표시 {left}) {vm.opened}')
    # 쓸 수 없으면 되돌아가지 않고 표시를 지운다
    for kw in (dict(days=5), dict(off=1), dict(slot11=5)):
        for r_ in (1, 2, 3):
            setup(**kw); put(RS, r_); menu(); check((vm.opened, ov(RS)) == ([], 0), f'R19 사용 불가 {kw} {r_}: {vm.opened}')
            setup(**kw); vm.s('oso_confirm', 3); put(RS, r_); menu(); vm.s(O.REBUILD_VAR, 0); vm.s('oso_off', 0); vm.qslots[(N['qst'].index(O.GM_QUEST), 11)] = 6; menu(); check(vm.opened == [], 'R19 다시 쓸 수 있게 되어도 안 엶')
    for r_ in (-1, 0, 6, 99):
        setup(); put(RS, r_); menu(); check((vm.opened, ov(RS)) == ([], 0), f'R19 없는 화면 번호 {r_}')
    setup(); put(RS, O.CKS.RET_CKSTAT); menu(); check((vm.opened, ov(RS)) == ([O.CKS.PRSNT], 0), f'OSO_24 치트 장비 화면 뒤 능력치 수정 화면 {vm.opened}')
    setup(); vm.s('oso_confirm', 21); put(RS, O.OD.RET_ORDERS); menu(); check((vm.opened, ov(RS), vm.g('oso_confirm')) == ([O.ORDERS], 0, 21), f'OSO_19 장비 화면 뒤 기사단 화면(패널 유지) {vm.opened}')
    # 다른 요청이 있으면 그 요청만
    for r_ in (1, 2, 3):
        setup(); put(RS, r_); put(O.HQ_REQ, 1); menu(); check((vm.opened, ov(RS)) == ([O.HQ], 0), f'R19 관리인 대화 요청이 먼저 {vm.opened}'); menu(); check(vm.opened == [], 'R19 대화 요청 뒤 남지 않음')
        for q_ in range(1, O.OP_MAX + 1):
            setup(); put(RS, r_); put(O.RS_REQ, q_); menu(); check(vm.opened == [] and vm.screen is not None and vm.mainp == N['p'].index(O.RS_RIGHT) and ov(RS) == 0, f'R19 인원 선택 요청이 먼저 {vm.opened}')
            menu(); check(vm.opened == [O.OPATROL] and vm.mainp == mp, f'R19 인원 선택 뒤에는 순찰대 화면만 {vm.opened}'); menu(); check(vm.opened == [], 'R19 인원 선택 뒤 남지 않음')
            # 인원 선택이 닫힌 차례에 표시가 남아 있어도 순찰대 화면만
            setup(); put(O.RS_REQ, q_); menu(); put(RS, r_); menu(); check((vm.opened, ov(RS)) == ([O.OPATROL], 0), f'R19 인원 선택이 닫힌 차례 {vm.opened}')
        setup(); put(RS, r_); put(O.EXCHANGE_REQ_SLOT, 1); menu(); check((vm.opened, vm.screen, ov(RS)) == ([], ('exchange', 1), 1), f'R19 교환 요청이 먼저 {vm.opened}'); menu(); check(vm.opened == [O.GARRISON], 'R19 교환 요청 뒤')
        for k in (1, 10):
            setup(); put(RS, r_); put(O.LOOT_REQ_SLOT, k); menu(); check((vm.opened, vm.screen, ov(RS)) == ([], ('loot', T[O.STORES[k - 1]]), 2), f'R19 창고 요청이 먼저 {vm.opened}'); menu(); check(vm.opened == [O.STORAGE], 'R19 창고 요청 뒤')
    setup(); put(O.HQ_REQ, 1); menu(); check((vm.opened, ov(RS)) == ([O.HQ], 0), 'R19 대화 요청만'); menu(); check(vm.opened == [], 'R19 대화 요청 한 번만')
    # 로드·새 게임 때 지운다(초기화 훅: oso_cfg_load부터 끝까지)
    L = read_lines(os.path.join(out, 'scripts.txt'))
    for name in ('game_start', 'wse_savegame_loaded'):
        i = next(j for j, x in enumerate(L) if x.split() == [name, '-1']); ops = parse_block(L[i + 1].split(), 0)[0]
        ops = ops[next(j for j, (c, a) in enumerate(ops) if REV[c & 0x3FFFFFFF] == 'call_script' and N['script'][vm.ix(a[0])] == 'oso_cfg_load'):]
        for r_ in (1, 2, 3):
            setup(); put(RS, r_); vm.ops(ops); check(ov(RS) == 0, f'R19 {name}: 남은 표시를 지움'); menu(); check(vm.opened == [], f'R19 {name} 뒤 안 엶')
        setup(); put(O.RS_OPEN, 1); vm.ops(ops); check(vm.mainp == mp and ov(O.RS_OPEN) == 0, 'R19 로드 때 주 부대 되돌리기는 그대로')
    users = {w for f, w, ops_ in blk for code, a in ops_ if REV.get(code & 0x3FFFFFFF) in ('troop_set_slot', 'troop_get_slot', 'troop_slot_eq', 'troop_slot_ge') and RS in a[1:] and ST in [x & IDX_MASK for x in a if x > 0 and x >> TAG_SHIFT == 5]}
    check(users == {'menu_stronghold', 'menu_stronghold.mno_oso_garrison', 'game_start', 'wse_savegame_loaded', 'oso_op_close', 'oso_open_shop', 'oso_ck_back', 'menu_camp'}, f'R19 슬롯 {RS} 사용처 {users}')
    check(O.HQ_REQ < RS < O.AP_PLAN_SLOT, f'R19 슬롯 {RS}')

    Q = list(oso_strings(out)); tl = len(O.EI.TEXTS_EI) + len(O.OD.TEXTS_OD) + len([k for k in Q if re.fullmatch(r'ck_c\d+', k)]) + len(O.CH.TEXTS_CH) + len(O.SE.TEXTS_SETS) + len(O.GQ.TEXTS_GQ) + len(O.PK.TEXTS_PK) + len(O.PS.TEXTS_PS) + len(O.CH.TEXTS_CH23) + len(O.SE.TEXTS_SETS23) + len(O.CKS.TEXTS_CK) + len(O.TEXTS_F2)      # OSO_18~OSO_24, 2차 최종 검수 문구는 그 뒤
    check((Q[0], Q[391], len(O.TEXTS)) == ('opt_hq', 'qty_50', 392) and Q[-31 - tl:-23 - tl] == ['op_susp', 'ap_cap_now', 'cfg_cf_page', 'cfg_cf_all', 'stk_none', 'op_held', 'set_note2', 'num'], 'P19 새 문구는 목록 끝에만(문구 번호 고정)')
    n_ = len(O.OD.SCRIPTS) + 1 + len(O.SE.SCRIPTS) + len(O.GQ.SCRIPTS) + len(O.PK.SCRIPTS) + len(O.PS.SCRIPTS) + len(O.CKS.SCRIPTS)      # OSO_20 oso_ch_gift, 설정 파일, OSO_21·OSO_22·OSO_23이 맨 끝
    check(O.NEW_SCRIPTS[-11 - n_:-7 - n_] == ['oso_op_lose', 'oso_fin_plan', 'oso_pm_plan', 'oso_open_omcs'] and O.NEW_SCRIPTS[-7 - n_:-n_] == ['oso_ei_ext', 'oso_ei_head', 'oso_ei_omap', 'oso_ei_depth', 'oso_ei_pmatch', 'oso_ei_export', 'oso_ei_import']
          and O.NEW_SCRIPTS[-n_:] == O.OD.SCRIPTS + ['oso_ch_gift'] + O.SE.SCRIPTS + O.GQ.SCRIPTS + O.PK.SCRIPTS + O.PS.SCRIPTS + O.CKS.SCRIPTS, 'P19 새 스크립트는 목록 끝에만(OSO_18 7개, OSO_19, OSO_20은 그 뒤)')

    # ---- R20 재고 넣기: 옮길 것이 없으면 알림
    items = {c: 101 + c for c in range(5)}; vm.items = {101: (2, 100, 0, 0), 102: (7, 100, 0, 0), 103: (1, 100, 0, 0), 104: (11, 100, O.UIS.ITP_FOOD, 5), 105: (14 + 100, 100, 0, 0), 106: (2, 0, 0, 0)}
    none = lambda c: f'소지품에 창고로 옮길 물건이 없습니다. (분류: {O.STOCK_NAMES[c]})'  # noqa: E731

    def stock(inv, **kw):
        setup(**kw); vm.inv_free = {}; vm.inv = inv
    for c in range(5):
        stock({(pl, 10): [items[(c + 1) % 5], 0, 0], (pl, 11): [106, 0, 0]}); b = copy.deepcopy(vm.inv); vm.run('oso_stock_put', c)
        check((vm.msgs, vm.regs[0], vm.regs[1], vm.inv) == ([none(c)], 0, 0, b), f'R20 {c}: 다른 분류뿐 {vm.msgs}')
        stock({}); press(O.STOCK, O.STOCK_UI + c); check((vm.msgs, vm.opened, vm.g('oso_confirm')) == ([none(c)], [O.STOCK], 0), f'R20 {c}: 화면 버튼 {vm.msgs}')
        stock({(pl, 10): [items[c], 0, 0]}); vm.run('oso_stock_put', c); check(vm.msgs == [f'소지품의 {O.STOCK_NAMES[c]} 1개를 창고에 넣었습니다.'], f'R20 {c}: 옮기면 옮긴 안내만 {vm.msgs}')
        full = {(ST, j): [102, 0, 0] for j in range(10, 106)}
        stock({**full, (pl, 10): [items[c], 0, 0]}, storage=1); vm.run('oso_stock_put', c); check(vm.msgs == ['창고에 빈칸이 없어 1개는 남았습니다.'], f'R20 {c}: 빈칸 문제 {vm.msgs}')
        stock(dict(full), storage=1); vm.run('oso_stock_put', c); check(vm.msgs == [none(c)], f'R20 {c}: 창고가 가득 차도 옮길 것이 없으면 같은 안내')
        stock({}, off=1); vm.run('oso_stock_put', c); check(vm.msgs == [], f'R20 {c}: 쓸 수 없으면 안내 없음')
    vm.items = {}; vm.inv = {}

    # ---- R21 0건이면 패널 없이 알림
    Z, M_ = '실행할 것이 없습니다.', '옮길 금액이 없습니다.'; CAP = O.FUNDS_CAP; MC = '기사단 자금이 상한(10억 디나르)이라 더할 수 없습니다.'
    for k in range(10):
        dep = k < 5; amt = [*O.AMOUNTS, None][k % 5]
        for gold, funds in ((0, 0), (25000, 0), (0, 25000), (500, 500), (25000, CAP), (25000, CAP + 5), (25000, CAP - 1), (1, 1), (5, -3)):
            setup(); vm.gold = gold; vm.s('oso_funds', funds); src_ = gold if dep else funds
            n_ = src_ if amt is None else min(amt, src_); n_ = max(0, min(n_, CAP - funds) if dep else n_)
            press(O.FINANCE, 70 + k); w_ = f'R21 재정 {k} 소지금 {gold} 자금 {funds}'
            check((vm.g('oso_confirm'), vm.msgs, vm.gold, vm.g('oso_funds')) == ((2 if dep else 3) if n_ else 0, [] if n_ else [MC if dep and funds >= CAP and gold > 0 else M_], gold, funds), f'{w_}: {vm.g("oso_confirm")} {vm.msgs}')
            tx = load(O.FINANCE); check(('확인' in tx) == bool(n_) and any(t.startswith('이번 주:') for t in tx) == (not n_) and M_ not in tx, f'{w_}: 화면 {tx[-3:]}')
            if n_:
                check(any(t.startswith(f'기사단 자금에 {n_} 디나르를 입금' if dep else f'기사단 자금에서 {n_} 디나르를 인출') for t in tx), f'{w_}: 패널 {tx[-3:]}')
                press(O.FINANCE, ok_s); check((vm.gold, vm.g('oso_funds')) == ((gold - n_, funds + n_) if dep else (gold + n_, funds - n_)), f'{w_}: 확인')
    pm = lambda k: O.PM_UI + k  # noqa: E731
    setup(); vm.run('oso_validate', 1); k_src, s_src = vm.regs[4] & IDX_MASK, vm.regs[5] & IDX_MASK

    def prom(tab=0, row=0, party=0, mode=0, qty=1, renown=0, gems=0, funds=10 ** 6, m=None):
        setup(); q = sh if party else mp; vm.members[q] = dict(m or {}); vm.companions[q] = sum((m or {}).values()); vm.tslots[(pl, 7)] = renown; vm.gems = gems; vm.s('oso_funds', funds)
        for n_, x in (('tab', tab), ('row', row), ('party', party), ('mode', mode), ('qty', qty)):
            vm.s(f'oso_pm_{n_}', x)
        return q

    def panel_or(slot, cf, w_, after=None):
        load(O.PROMOTE); o_ = ov(slot); check(o_ != -1, f'{w_}: 버튼'); vm.msgs = []; vm.opened = []
        for k_, x in (after or {}).items():       # 그린 뒤 바뀐 값
            vm.s(k_, x)
        vm.ops(P[O.PROMOTE][2], o_); check((vm.g('oso_confirm'), vm.msgs, vm.opened) == ((cf, []) if cf else (0, [Z])) + ([O.PROMOTE],), f'{w_}: {vm.g("oso_confirm")} {vm.msgs} {vm.opened}')
        tx = load(O.PROMOTE); check(('확인' in tx) == bool(cf) and Z not in tx, f'{w_}: 화면 {tx[-3:]}')
    for party in (0, 1):
        for row, src_ in ((0, k_src), (1, s_src)):
            # 방식 0 보석 우선(보석 단위 미만은 명성), 1 명성만
            for mode, gems, renown, qty, cf in ((0, 0, 0, 5, 0), (1, 9, 0, 5, 0), (0, 9, 0, 1, 0), (0, 1, 0, 50, 4), (1, 0, 10 ** 5, 1, 4), (0, 0, 10 ** 5, 1, 4)):
                prom(0, row, party, mode, qty, renown, gems, m={src_: 60}); panel_or(pm(15), cf, f'R21 변환 {party} 줄 {row} 방식 {mode} 보석 {gems} 명성 {renown} 수량 {qty}')
        prom(0, 2, party, m={ps: 5}); panel_or(pm(15), 12, f'R21 하사관 {party}')
        for af in (dict(oso_funds=0), dict(oso_pm_qty=0)):
            prom(0, 2, party, m={ps: 5}); panel_or(pm(15), 0, f'R21 하사관 0명 {af}', af)
        vm.run('oso_lines', pk); n_ln = ov(O.LINE_SLOT); lo = [ov(O.LINE_SLOT + 1 + 2 * j) & IDX_MASK for j in range(n_ln)]
        for j in (0, 1, 2, n_ln - 1):              # 단계 번호 2가 하사관 줄과 섞이지 않게
            prom(1, j, party, m={lo[j]: 5}); panel_or(pm(15), 5, f'R21 원본 계열 {j}')
            for af in (dict(oso_funds=0), dict(oso_pm_qty=0)):
                prom(1, j, party, m={lo[j]: 5}); panel_or(pm(15), 0, f'R21 원본 계열 0명 {j} {af}', af)
        prom(1, 0, party); panel_or(pm(16), 0, 'R21 가능한 모두: 병력 없음'); prom(1, 0, party, funds=0, m={lo[0]: 9}); panel_or(pm(16), 0, 'R21 가능한 모두: 자금 없음')
        prom(1, 0, party, m={lo[0]: 1}); panel_or(pm(16), 6, 'R21 가능한 모두: 1명')
        prom(1, 0, party, m={lo[1]: 3}); panel_or(pm(16), 6, 'R21 가능한 모두: 고른 단계가 아니어도 있으면 패널')
        q = prom(1, 0, party, m={lo[0]: 3}); vm.wounded = {(q, lo[0]): 3}; panel_or(pm(16), 0, 'R21 가능한 모두: 부상병뿐'); check(vm.members[q] == {lo[0]: 3}, 'R21 병력 그대로')

    # ---- R22 주둔군 해산 선택
    gs = lambda k: O.GS_UI + k  # noqa: E731
    sel = lambda: (ov(O.GS_SEL), ov(O.GS_UNIT))  # noqa: E731
    HINT = '병종 줄을 누르면 해산할 병종으로 고릅니다.'; rows = lambda tx: [x for x in tx if x.startswith('해산:')]  # noqa: E731

    def pick():
        setup({xb: 100, pk: 50, ps: 20}); vm.s('oso_gs_filter', 0); vm.s('oso_gs_page', 0); press(O.GARRISON, gs(10)); press(O.GARRISON, gs(21)); check(sel() == (xb, 5), f'R22 고름 {sel()}')
    pick(); press(O.GARRISON, gs(8)); check(vm.opened == [O.HQ], 'R22 본부로'); hq_cat(vm, 2); press(O.HQ, O.UI_SLOT + 2)
    check((vm.opened, sel()) == ([O.GARRISON], (0, 0)), f'R22 본부에서 들어가면 선택 없음 {sel()}'); tx = load(O.GARRISON); check(HINT in tx and ov(gs(24)) == -1, f'R22 화면 {tx[-6:]}')
    pick(); esc(O.GARRISON); check(vm.opened == [O.HQ], 'R22 Esc'); press(O.HQ, O.UI_SLOT + 2); check(sel() == (0, 0), 'R22 Esc로 나갔다 와도')
    for k, u in ((0, 5), (6, 5), (25, 5), (9, 5), (22, 10), (23, -1)):
        pick(); press(O.GARRISON, gs(k)); tx = load(O.GARRISON); check(sel() == (xb, u) and rows(tx) == ['해산: trp_mercenary_armcrossbow (100명)'], f'R22 필터·정렬·단위 뒤 유지 {k} {sel()}')
    many = {t: 3 for t in range(T['trp_rav_recruit'], T['trp_rav_recruit'] + 12)}; setup(many); vm.s('oso_gs_filter', 0); vm.s('oso_gs_page', 0); press(O.GARRISON, gs(11)); press(O.GARRISON, gs(5)); load(O.GARRISON); check(sel()[0] == list(many)[1] and vm.g('oso_gs_page') == 1, 'R22 쪽 넘김 뒤 유지')
    pick(); press(O.GARRISON, gs(1)); tx = load(O.GARRISON); check(sel() == (xb, 5) and len(rows(tx)) == 1, 'R22 필터로 안 보여도 유지')
    pick(); press(O.GARRISON, gs(24)); press(O.GARRISON, no_s); check(sel() == (xb, 5), 'R22 해산 취소 뒤 유지')
    pick(); hq_cat(vm, 0)
    for k in (0, 1, 3):
        press(O.HQ, O.UI_SLOT + k); check(len(vm.opened) == 1 and sel() == (xb, 5), f'R22 다른 기능 버튼 {k}는 건드리지 않음')
    # 교환 화면에서 돌아오면(R19) 유지, 사라진 병종이면 선택 없음
    pick(); press(O.GARRISON, gs(7)); menu(); check(sel() == (xb, 5), 'R22 교환 화면을 여는 차례'); vm.members[sh][xb] = 40; vm.companions[sh] -= 60; menu(); tx = load(O.GARRISON)
    check((vm.opened, sel(), rows(tx)) == ([O.GARRISON], (xb, 5), ['해산: trp_mercenary_armcrossbow (40명)']), f'R22 교환 뒤 유지 {sel()}')
    pick(); press(O.GARRISON, gs(7)); menu(); del vm.members[sh][xb]; vm.companions[sh] -= 100; menu(); tx = load(O.GARRISON)
    check(vm.opened == [O.GARRISON] and sel()[0] == 0 and HINT in tx and ov(gs(24)) == -1, f'R22 사라진 병종이면 선택 없음 {sel()}')
    vm.members[sh][xb] = 5; vm.companions[sh] += 5; tx = load(O.GARRISON); check(HINT in tx and sel()[0] == 0, 'R22 다시 생겨도 선택 없음')
    # 반환(A7)으로 돌아온 부대 병력 때문에 사라진 경우는 반환 뒤 인원으로 본다
    pick(); vm.wounded = {(sh, xb): 100}; tx = load(O.GARRISON); check(sel() == (xb, 5) and rows(tx) == ['해산: trp_mercenary_armcrossbow (100명)'], 'R22 부상병만 남아도 선택 유지')
    setup({xb: 10, pk: 50}); vm.s('oso_gs_filter', 0); press(O.GARRISON, gs(10)); press(O.GARRISON, gs(7)); menu(); vm.members[sh][ps] = 400; vm.companions[sh] += 400; menu(); tx = load(O.GARRISON)
    check((xb in vm.members[sh]) == bool(sel()[0]) == bool(rows(tx)), f'R22 반환 뒤 인원 기준 {sel()} {vm.members[sh]}')

    # ---- 수정 지시서 3 DSN-20(추가 작업 B): 마지막으로 누른 정렬 기준의 버튼만 붉은 글자(필터 버튼의 고른 표시와 같은 색). 자기 화면을 다시 그릴 때는 남고, 다른 곳에서 열면 지워진다
    import port_features as PF
    QS = oso_strings(out); sn = [QS[f'gs_sort{m}'] for m in range(3)]; SK = (6, 25, 9); SS = O.GS_SORT_SLOT; G3 = {xb: 100, pk: 50, ps: 20}
    marks = lambda: [text_color(vm, t) for t in sn]  # noqa: E731
    want = lambda m: [[0xAA2200] if i == m else [None] for i in range(3)]  # noqa: E731

    def sorted_by(m, g=G3):
        setup(g); vm.s('oso_gs_filter', 0); vm.s('oso_gs_page', 0); vm.s('oso_confirm', 0); put(SS, 0); put(O.GS_SEL, 0); put(O.GS_UNIT, 0); press(O.GARRISON, gs(SK[m]))
    check(SS == 909 and SS in PF.SLOT_RESERVED['trp'], f'DSN-20 정렬 표시 슬롯 {SS}은 10단계 재배정이 고르지 않는 번호 {sorted(PF.SLOT_RESERVED["trp"])[-5:]}')
    users = {w for f, w, ops in blk for code, a in ops if REV.get(code & 0x3FFFFFFF) in ('troop_set_slot', 'troop_get_slot', 'troop_slot_eq', 'troop_slot_ge') and SS in a[1:] and ST in [x & IDX_MASK for x in a]}
    check(users == {O.GARRISON, O.HQ, 'menu_stronghold', 'menu_stronghold.mno_oso_garrison'}, f'DSN-20 슬롯 {SS}을 쓰는 곳 {sorted(users)}')
    setup(G3); vm.s('oso_gs_filter', 0); vm.s('oso_confirm', 0); vm.tslots.pop((ST, SS), None); load(O.GARRISON); check(marks() == want(-1), f'DSN-20 옛 세이브(슬롯 0): 표시 없음 {marks()}')
    for m in range(3):
        sorted_by(m); check((ov(SS), vm.opened, vm.msgs) == (m + 1, [O.GARRISON], [QS[f'gs_sorted{m}']]), f'DSN-20 정렬 {m}: 슬롯 {ov(SS)} 알림 {vm.msgs}')
        load(O.GARRISON); check(marks() == want(m), f'DSN-20 정렬 {m}: 그 버튼만 붉은 글자 {marks()}')
    # 자기 화면 다시 그리기(필터, 줄 고르기, 단위, 해산 취소, 해산, 쪽 넘김)에는 남는다
    sorted_by(2); n0 = vm.companions[sh]
    for what, ks in (('필터', (gs(1),)), ('필터 전체', (gs(0),)), ('줄 고르기', (gs(10),)), ('단위', (gs(21),)), ('해산 취소', (gs(24), no_s)), ('해산', (gs(24), ok_s))):
        hit = [press(O.GARRISON, k) for k in ks]; load(O.GARRISON); check(all(hit) and ov(SS) == 3 and marks() == want(2), f'DSN-20 {what} 뒤에도 표시가 남는다 {hit} {ov(SS)} {marks()}')
    check(vm.companions[sh] == n0 - 5, f'DSN-20 해산이 실제로 됐다 {n0} -> {vm.companions[sh]}')
    sorted_by(1, {t: 3 for t in range(T['trp_rav_recruit'], T['trp_rav_recruit'] + 12)}); hit = press(O.GARRISON, gs(5)); load(O.GARRISON)
    check(hit and vm.g('oso_gs_page') == 1 and ov(SS) == 2 and marks() == want(1), f'DSN-20 쪽 넘김 뒤에도 표시가 남는다 {vm.g("oso_gs_page")} {marks()}')
    # 다른 곳에서 열면 지워진다: 본부의 주둔군 버튼(본부로 버튼이나 Esc로 나간 뒤), 교환 화면에서 돌아올 때, 요새 메뉴의 주둔군 관리(교환 화면을 바로 연다)
    sorted_by(0); press(O.GARRISON, gs(8)); check(vm.opened == [O.HQ] and ov(SS) == 1, f'DSN-20 본부로 나가는 차례에는 그대로 {ov(SS)}'); hq_cat(vm, 2); press(O.HQ, O.UI_SLOT + 2)
    check(vm.opened == [O.GARRISON] and ov(SS) == 0, f'DSN-20 본부의 주둔군 버튼으로 열면 지운다 {vm.opened} {ov(SS)}'); load(O.GARRISON); check(marks() == want(-1), f'DSN-20 본부에서 다시 열면 셋 다 보통 색 {marks()}')
    sorted_by(1); esc(O.GARRISON); check(vm.opened == [O.HQ], 'DSN-20 Esc'); hq_cat(vm, 2); press(O.HQ, O.UI_SLOT + 2); load(O.GARRISON); check(ov(SS) == 0 and marks() == want(-1), f'DSN-20 Esc로 나갔다 와도 지운다 {ov(SS)}')
    sorted_by(2); press(O.GARRISON, gs(7)); menu(); check(vm.screen == ('exchange', 1) and vm.opened == [], 'DSN-20 교환 화면을 여는 차례'); menu(); check(vm.opened == [O.GARRISON] and ov(SS) == 0, f'DSN-20 교환 화면에서 돌아오면 지운다 {vm.opened} {ov(SS)}')
    load(O.GARRISON); check(marks() == want(-1), f'DSN-20 교환 뒤 셋 다 보통 색 {marks()}')
    sorted_by(1); vm.screen = None; vm.ops(g_s); check(vm.screen == ('exchange', 1) and ov(SS) == 0, f'DSN-20 요새 메뉴의 주둔군 관리도 지운다 {vm.screen} {ov(SS)}')
    # ---- 수정 지시서 7 DSN-45: 정렬 표시가 남은 채 해산을 확정하면 그 기준으로 다시 정렬해 순서와 표시를 맞춘다(표시를 지우지 않고 다시 정렬하는 쪽). 정렬 표시가 없으면 다시 정렬하지 않는다
    G45 = {xb: 100, pk: 80, ps: 48}; bad45 = []; s45 = [QS[f'gs_sorted{i}'] for i in range(3)]

    def dismiss1(m):
        """기준 m(없으면 -1)으로 정렬한 뒤 첫 줄 병종 1명을 해산 확정 → 해산 뒤 스택 순서, 확정 차례의 알림."""
        if m >= 0:
            sorted_by(m, G45)
        else:
            setup(G45); vm.s('oso_gs_filter', 0); vm.s('oso_gs_page', 0); vm.s('oso_confirm', 0); put(SS, 0); put(O.GS_SEL, 0); put(O.GS_UNIT, 0)
        hit = [press(O.GARRISON, k) for k in (gs(10), gs(20), gs(24), ok_s)]; assert all(hit), hit
        return list(vm.members[sh].items()), list(vm.msgs)
    for m in range(3):
        got, ms_ = dismiss1(m); load(O.GARRISON); mk = (ov(SS), marks()); vm.run('oso_sort_garrison', m); exp_ = list(vm.members[sh].items())
        if not (sum(n_ for _, n_ in got) == sum(G45.values()) - 1 and mk == (m + 1, want(m)) and got == exp_ and s45[m] in ms_):
            bad45.append((m, got, exp_, mk, ms_))
    check(not bad45, f'DSN-45 정렬한 뒤 해산을 확정하면 그 기준으로 다시 정렬한다: 어긋난 기준 {len(bad45)}개 {bad45[:1]}')
    got, ms_ = dismiss1(1); check([n_ for _, n_ in got] == [99, 80, 48], f'DSN-45 인원순 정렬 뒤 1명 해산: 인원 내림차순 {[n_ for _, n_ in got]}')
    got, ms_ = dismiss1(-1); check(ov(SS) == 0 and got == [(pk, 80), (ps, 48), (xb, 99)] and not [x for x in ms_ if x in s45], f'DSN-45 정렬 표시가 없으면 다시 정렬하지 않는다 {got} {ms_}')


# ---------------------------------------------------------------- 3-P19. 게임 내 시험 도구(묶음 라, R26)
def probe_build(out, keys, tmp):
    """시험 도구(oso_probe.py)를 돌려 시험용 모듈 폴더를 만든다 → (폴더, 메뉴 블록, 시험 선택지 이름)."""
    pb, d = os.path.join(tmp, 'pb_' + keys.replace(',', '_')), os.path.join(tmp, 'mod_' + keys.replace(',', '_'))
    r = subprocess.run([sys.executable, '-I', '-X', 'utf8', os.path.join(HERE, 'oso_probe.py'), out, pb, keys], capture_output=True, text=True, encoding='utf-8')
    check(r.returncode == 0, f'시험 도구 생성 {keys}: {r.stderr[-300:]}')
    check(sorted(os.listdir(pb)) == ['menus.txt', 'quick_strings.txt'], f'시험 도구가 쓴 파일 {os.listdir(pb)}')
    shutil.copytree(out, d); [shutil.copy(os.path.join(pb, f), d) for f in os.listdir(pb)]
    L = read_lines(os.path.join(d, 'menus.txt')); i = next(k for k, x in enumerate(L) if x.startswith('menu_stronghold '))
    return d, {w: ops for f, w, ops in pa.walk(d) if f == 'menus'}, [x for x in L[i + 1].split() if x.startswith('mno_oso5_')]


def probe_world(vm, reuse=False, kn='trp_phoenix_knight'):
    """게임 내 시험 세이브와 비슷한 상태: 순찰대 1이 나가 있고 주둔군·포로·창고·자금이 있다. 위치는 한 줄(요새 100)."""
    N, T = vm.N, vm.trp; P = N['p'].index; sh, mp, t1, end = P(O.SH), P('p_main_party'), P('p_town_1'), P('p_salt_mine'); kf = world(vm, T[kn])
    ps, rec, xb = T['trp_phoenix_squire'], T['trp_rav_recruit'], T['trp_mercenary_armcrossbow']
    hero = next(i for i in sorted(vm.level) if vm.flags.get(i, 0) & 16 and vm.level[i] <= 1 and i > 5)
    vm.reuse = reuse; vm.s('oso_version', O.VERSION); vm.s('oso_funds', 54321); vm.s('oso_lv_barracks', 2); vm.s('oso_lv_storage', 1); vm.s('oso_lv_command', 1); vm.day = 10; vm.hours = 240; vm.s('oso_last_day', 10); vm.gold = 777
    vm.cls = {xb: 1, T['trp_mercenary_swordsman']: 0}; vm.members = {sh: {T[kn]: 50, ps: 80, hero: 1, rec: 30, xb: 20}, mp: {T[kn]: 20, xb: 60}}; vm.wounded = {(sh, ps): 6, (sh, rec): 1}
    vm.parties = {sh: dict(pt=-1, slots={}, pris={rec: 4, xb: 1}), mp: dict(pt=-1, slots={}, pris={}), **{c: dict(pt=-1, slots={O.LORD_SLOT: -1, O.BESIEGED_SLOT: -1}, pris={}) for c in range(t1, end)}}
    vm.pos = {**{c: 2000 + c for c in range(t1, end)}, sh: 100, mp: 101, t1: 160, t1 + 1: 125}; vm.party_fac.update({c: N['fac'].index('fac_kingdom_2') for c in range(t1, end)}); vm.party_fac[sh] = kf
    K1 = N['fac'].index('fac_kingdom_1'); vm.s('players_kingdom', K1); vm.relation = {N['fac'].index(k): v for k, v in (('fac_outlaws', -10), ('fac_kingdom_2', -20), ('fac_kingdom_1', 100))}; vm.free = {mp: 100}
    vm.items = {N['itm'].index('itm_sword_medieval_a'): (2, 500, 0, 0), N['itm'].index('itm_bread'): (11, 100, O.UIS.ITP_FOOD, 50), N['itm'].index('itm_sumpter_horse'): (1, 400, 0, 0)}
    S1, pl = T[O.STORE], T['trp_player']; sw, br, hr = vm.items
    vm.inv = {(S1, 10): [sw, 3, 0], (S1, 40): [br, 0, 17], (pl, 2): [sw, 0, 0], (pl, 12): [sw, 0, 0], (pl, 13): [br, 0, 9]}
    vm.companions = {k: sum(m.values()) for k, m in vm.members.items()}; q = 1005
    for d_ in (dict(pt=N['pt'].index(O.OP_PT), slots={}, pris={rec: 2}),):
        vm.parties[q] = d_; vm.members[q] = {T[kn]: 15}; vm.companions[q] = 15; vm.pos[q] = 130
    for k, x in enumerate((q, 15, 0, 1, t1 + 1, 12, 0, 50, 1, 0)):
        vm.tslots[(T[O.OPS], O.OP_BASE + k)] = x
    vm.tslots.update({(T[O.OPS], O.RS_BASE): 1, (T[O.OPS], O.RS_BASE + 1): T[kn], (T[O.OPS], O.RS_BASE + 2): 15}); vm.run('oso_log', 1, 0, 5, 100); vm.calls = []; vm.msgs = []
    return sh, mp, S1, q


def probe_result(vm):
    m = re.match(r'\{!\}OSO측정 P9 판정: 통과 (\d+) / (\d+), 실패 비트 (\d+) \(값 (-?\d+), (-?\d+)\)', vm.msgs[-1] if vm.msgs else '')
    return tuple(int(x) for x in m.groups()) if m else None


def vm_probe_tests(out, cfg):
    print('[3-P19] 해석기: 게임 내 시험 도구(R26)')
    tmp = tempfile.mkdtemp(prefix='oso_probe_')
    try:
        d, M, opts = probe_build(out, 't19,retch,head', tmp); vm = VM(d)
        check(opts == ['mno_oso5_retch', 'mno_oso5_t19'], f'선택지 {opts}')
        # t19: 엔진이 파티 번호를 바로 다시 쓰는 경우와 아닌 경우 모두 전부 통과하고, 시작 상태로 되돌린다
        for reuse in (True, False):
            for lv in (0, 3):
                for out_fac in (-10, -50):
                    sh, mp, S1, q = probe_world(vm, reuse); vm.s('oso_lv_storage', lv); vm.s(O.REBUILD_VAR, 3 * lv); vm.relation[vm.N['fac'].index('fac_outlaws')] = out_fac; own = {x: copy.deepcopy(vm.parties[x]) for x in vm.parties}
                    keep = lambda: ({k: sorted(m.items(), key=lambda x: not vm.flags.get(x[0], 0) & 16) for k, m in vm.members.items() if k in (sh, mp, q) and m}, {k: x for k, x in vm.wounded.items() if x and k[0] in (sh, mp, q)}, {x: vm.companions[x] for x in (sh, mp, q)},  # noqa: E731
                                    {k: list(x) for k, x in vm.inv.items()}, {k: x for k, x in vm.tslots.items() if x and not (k[0] == S1 and k[1] < 100)}, {n: vm.g(n) for n in vm.N['var'] if n.startswith('oso_') and n != 'oso_ui_open'},
                                    vm.gold, {x: vm.pos[x] for x in (sh, mp, q)}, vm.mainp, vm.g(O.REBUILD_VAR), dict(vm.party_fac), {x: dict(vm.parties[x]['pris']) for x in own})
                    b = keep(); fac0 = dict(vm.party_fac); vm.ops(M['menu_stronghold.mno_oso5_t19']); r = probe_result(vm); a = keep()
                    vm.party_fac = {k: x for k, x in vm.party_fac.items() if k in fac0}; a = keep()
                    w_ = f't19 번호 재사용 {reuse}, 창고 {lv}등급, 도적 관계 {out_fac}'
                    check(r is not None and r[:3] == (14, 14, 0) and r[3] == reuse, f'{w_}: {vm.msgs[-1]}')
                    diff = [j for j, (x, y) in enumerate(zip(a, b)) if x != y]; check(not diff, f'{w_}: 되돌리지 않은 것 {diff} {[(a[j], b[j]) for j in diff][:1]}')
                    left = [x for x in vm.parties if x not in own and vm.parties[x].get('active', True) and x >= 1000]; check(not left, f'{w_}: 남은 시험 파티 {left}')
                    tmpp = [vm.N['p'].index(x) for x in ('p_temp_killed', 'p_temp_party', O.RS_RIGHT, O.RS_LEFT)]; check(not any(vm.members.get(x) or vm.parties.get(x, {}).get('pris') for x in tmpp), f'{w_}: 임시 파티에 남음')
                    check(vm.opened == [O.OPATROL], f'{w_}: 열린 화면 {vm.opened}')
        # 되돌릴 것이 없는 새 세이브(순찰대·창고 물건·포로 없음)에서도
        sh, mp, S1, q = probe_world(vm, True); vm.inv = {}; del vm.parties[q]; vm.parties[sh]['pris'] = {}; vm.tslots = {k: x for k, x in vm.tslots.items() if not (k[0] == S1 and 500 <= k[1] < 850)}; vm.ops(M['menu_stronghold.mno_oso5_t19'])
        check((probe_result(vm) or ())[:4] == (14, 14, 0, 1), f't19 빈 세이브: {vm.msgs[-1]}')
        # t20: 같은 틀. 전부 통과하고 되돌린다
        d20, M20, o20 = probe_build(out, 't20,b20', tmp); check(o20 == ['mno_oso5_t20', 'mno_oso5_b20'], f'선택지 {o20}'); v19, vm = vm, VM(d20)
        for reuse in (True, False):
            sh, mp, S1, q = probe_world(vm, reuse); keep = lambda: ({k: sorted(m.items()) for k, m in vm.members.items() if k in (sh, mp, q) and m}, dict(vm.parties[sh]['pris']), {k: x for k, x in vm.tslots.items() if x and not (k[0] == S1 and k[1] < 100)},  # noqa: E731
                                                                    {n: vm.g(n) for n in vm.N['var'] if n.startswith('oso_') and n != 'oso_ui_open'}, vm.gold, vm.mainp, vm.g(O.REBUILD_VAR), {k: list(x) for k, x in vm.inv.items()})
            own = set(vm.parties); b = keep(); vm.ops(M20['menu_stronghold.mno_oso5_t20']); r = probe_result(vm); a = keep()
            check(r is not None and r[:3] == (10, 10, 0), f't20 {reuse}: {vm.msgs[-1]}'); diff = [j for j, (x, y) in enumerate(zip(a, b)) if x != y]; check(not diff, f't20 되돌리지 않은 것 {diff} {[(a[j], b[j]) for j in diff][:1]}')
            left = [x for x in vm.parties if x not in own and vm.parties[x].get('active', True) and x >= 1000]; check(not left, f't20 남은 시험 파티 {left}')
        vm = v19
        # retch: 판단 한 번 뒤 상태 7, 대피 거점 없음, 적이 순찰대를 쫓음
        sh, mp, S1, q = probe_world(vm); vm.ops(M['menu_stronghold.mno_oso5_retch']); PS = vm.trp[O.OPS]; q, e = vm.tslots[(PS, 0)], vm.tslots[(S1, 98)]
        check((vm.tslots[(PS, 8)], vm.tslots.get((PS, 13), 0)) == (O.ST_RETREAT, 0) and (vm.parties[e]['beh'], vm.parties[e].get('obj')) == (O.AI_ATTACK, q) and (vm.parties[q]['beh'], vm.parties[q]['obj']) == (1, sh)
              and not any('대피합니다' in m for m in vm.msgs) and vm.calls.count('oso_op_tick') == 1 and re.fullmatch(r'\{!\}OSO측정 순찰대1 대피 거점 0 , 거점 안 0, 거점 거리 -1, 적 거리 \d+, 상태 7', vm.msgs[-1]), f'retch {vm.msgs[-1]}')
        # head: 머리를 돌 때마다 1씩, 머리의 다른 연산·레지스터는 그대로. 정식 생성본에는 없음
        sh, mp, S1, q = probe_world(vm); vm.msgs = []; vm.regs[11] = 4321
        for k in range(3):
            vm.ops(M['menu_stronghold'])
        check([m for m in vm.msgs if '메뉴 머리' in m] == ['{!}OSO측정 메뉴 머리 실행 %d회' % k for k in (1, 2, 3)] and vm.msgs[0].startswith('{!}OSO측정 메뉴 머리') and vm.regs[11] == 4321, f'head {vm.msgs[:3]}')
        H0 = next(ops for f, w, ops in pa.walk(out) if w == 'menu_stronghold'); H1 = M['menu_stronghold']
        check(len(H1) == len(H0) + 7 and [REV[x[0] & 0x3FFFFFFF] for x in H1[:3]] == ['troop_get_slot', 'val_add', 'troop_set_slot'], 'head 연산 위치')
        check(not any(960 in x[1] and vm.trp[O.STORE] in [y & IDX_MASK for y in x[1] if y > 0 and y >> TAG_SHIFT == 5] for f, w, ops in pa.walk(out) for x in ops), '슬롯 960은 정식 생성본이 쓰지 않음')
        check(not any('메뉴 머리 실행' in x for x in VM(out).qtext.values()) and vm.N['var'] == VM(out).N['var'], '정식 생성본에는 없음, 새 변수 없음')
        d0, M0, o0 = probe_build(out, 'retch', tmp); check(o0 == ['mno_oso5_retch'] and len(M0['menu_stronghold']) == len(H0), 'head를 고르지 않으면 머리 그대로')
        # 앞 단계 판정도 같은 틀로. t16·t17·t18은 UIS 상점 목록과 엔진의 승급 계산이 있어야 해 해석기에서 돌리지 않는다
        d1, M1, _o = probe_build(out, 't9a,t9b,t13,t15', tmp); vm = VM(d1)
        for k in ('t9a', 't9b', 't13', 't15'):
            sh, *_ = probe_world(vm); vm.gems = 9; vm.members[sh] = {t: n for t, n in vm.members[sh].items() if not vm.flags.get(t, 0) & 16}; vm.companions[sh] -= 1; vm.ops(M1[f'menu_stronghold.mno_oso5_{k}']); r = probe_result(vm); check(r is not None and r[0] == r[1] and r[2] == 0, f'{k}: {vm.msgs[-1]}')
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def vm_p9_tests(out, cfg):
    print('[3-P9] 해석기: 보고서 화면')
    vm = VM(out); T = vm.trp; P = [ops for f, w, ops in pa.walk(out) if f == 'presentations' and w == O.REPORT]
    pk = T['trp_phoenix_knight']; ov = lambda k: vm.tslots[(T[O.STORE], O.REP_UI + k)]  # noqa: E731

    def load():
        vm.overlays.clear(); vm.next_ov = 0; vm.opened = []; vm.ops(P[0])
        return [o[1] for o in vm.overlays.values() if o[1]]
    world(vm, pk); tx = load(); check('기록이 없습니다.' in tx and '최근 0건 (1/1쪽)' in tx and ov(0) == ov(1) == -1, f'기록 없음 {tx}')
    for k in range(1, 31):
        vm.day = k; a = 2 if 8 <= k <= 10 else pk if k in (1, 4, 5, 6, 7, 13, 24, 27) else 0
        vm.run('oso_log', k, a, 3, 400)
    n = 30; tx = load()
    check(f'최근 {n}건 (1/3쪽)' in tx and tx.index('23일: 기사단 순찰대 재편성 대기') < tx.index('22일: 기사단 순찰대 기본 인원 3명으로 변경') and ov(0) == -1 and ov(1) != -1, f'최근 순서 {tx}')
    check('29일: 창고 물건 3개를 팔아 400 디나르' in tx and '30일: 기사단 순찰대 원정 종료, 병력 3명' in tx, 'P17 문구')
    check('28일: 상점에서 기사단 자금 400 디나르 사용' in tx, '상점 문구')
    check('27일: 주둔군에 trp_phoenix_knight 3명 자동 보충, 400 디나르' in tx and '26일: 기사단 순찰대 3명이 강한 적을 피해 가까운 거점으로 대피' in tx, f'P15 문구 {tx}')
    tx2 = list(tx); vm.ops(P[2], ov(1)); tx = tx2 + load(); vm.ops(P[2], ov(0)); load()
    check('12일: 유지비 400 디나르 부족, 시설 효과 정지' in tx and '13일: trp_phoenix_knight 3명으로 자동 승급, 400 디나르' in tx and '11일: 시설 유지비 400 디나르 정산' in tx, f'문구 {tx}')
    # DSN-30: 한 쪽 14줄, 기록 30건이면 3쪽(14 + 14 + 2)
    vm.ops(P[2], ov(1)); tx = load(); h = zone_hits(vm); check(not h and min(b[3] for b in boxes(vm) if re.match(r'\d+일: ', b[0])) >= 190, f'DSN-30 보고서 14줄이 알림 구역 위 {h[:3]}')
    check(f'최근 {n}건 (2/3쪽)' in tx and '5일: trp_phoenix_knight 400명 변환에 보석 3개 사용' in tx and ov(0) != -1 and ov(1) != -1 and len([x for x in tx if re.match(r'\d+일: ', x)]) == 14, f'2쪽 {tx}')
    vm.ops(P[2], ov(1)); tx = load(); check(f'최근 {n}건 (3/3쪽)' in tx and '1일: trp_phoenix_knight 3명 모집, 400 디나르' in tx and '2일: 입금 400 디나르' in tx and ov(1) == -1 and len([x for x in tx if re.match(r'\d+일: ', x)]) == 2, f'3쪽 {tx}')
    vm.ops(P[2], ov(0)); load(); vm.ops(P[2], ov(0)); check(f'최근 {n}건 (1/3쪽)' in load() and '24일: 주둔군 trp_phoenix_knight 3명 해산' in load(), '이전 쪽')
    # DSN-31: 이전·쪽 표시·다음은 한 묶음으로 고정 자리(묶음 가운데 x 500 = 목록 가운데). 1쪽·가운데 쪽·마지막 쪽에서 자리가 같다
    tbp = lambda x_: (x_ + 96 // 2, 104 + 13 - O.TB_H // 2); posd = lambda t_: [vm.ovpos[k] for k, o in vm.overlays.items() if o[1] == t_]  # noqa: E731
    for pg_, (pv, nx) in enumerate(((0, 1), (1, 1), (1, 0))):
        vm.tslots[(T[O.STORE], O.REP_PAGE)] = pg_; load()
        check(posd(f'{pg_ + 1}/3쪽') == [(500, 104)] and posd('이전') == [tbp(364)] * pv and posd('다음') == [tbp(540)] * nx and not zone_hits(vm) and not overlaps(vm),
              f'DSN-31 보고서 쪽 줄 묶음 {pg_ + 1}쪽: 쪽 표시 {posd(f"{pg_ + 1}/3쪽")} 이전 {posd("이전")} 다음 {posd("다음")}')
    check(364 + (540 + 96) == 2 * (50 + 900 // 2), 'DSN-31 묶음 가운데 = 목록(상자 50~950) 가운데')
    vm.tslots[(T[O.STORE], O.REP_PAGE)] = 0; load()
    ov2 = ov(2)
    for k in range(31, 41):      # P24 OMCS 기록
        vm.day = k; vm.run('oso_log', k, pk, 3, 400)
    vm.tslots[(T[O.STORE], O.REP_PAGE)] = 0; tx = load()
    for w in ('31일: trp_phoenix_knight 모집, 400 디나르', '32일: trp_phoenix_knight 군대 해산, 3명', '33일: trp_phoenix_knight 명령 변경', '34일: 지휘관과 군대 유지비 400 디나르 정산',
              '35일: trp_phoenix_knight 계급 변경, 400 디나르', '36일: trp_phoenix_knight 영주 신분 변경', '37일: trp_phoenix_knight 충성도 3', '38일: trp_phoenix_knight 퇴역', '39일: 군사 예산 배정 400 디나르', '40일: 군사 예산 회수 400 디나르'):
        check(w in tx, f'OMCS 기록 {w}')
    vm.day = 52; vm.run('oso_log', O.LOG_KINDS['ck_stat'], pk, 3, 400); vm.tslots[(T[O.STORE], O.REP_PAGE)] = 0; tx = load()      # OSO2-T07
    check('52일: trp_phoenix_knight 능력치 수정 3곳, 400 디나르' in tx, f'능력치 수정 기록 {tx[:6]}')
    # W7(2026-12-12 게임 확인): 강화는 기사단의 일이라 알림·확인 창처럼 세력 이름. 병종이 없으면(0 이하) 빈 이름이고 앞 줄의 이름이 남지 않는다. 기사·하사관 하나의 일(장비 주문, 능력치 수정)은 병종 이름 그대로
    ck = T['trp_player_knight']
    for d, kind, a in ((53, 'improve', pk), (54, 'improve', ck), (55, 'ck_order', ck), (56, 'improve', 0), (57, 'improve', -1), (58, 'recruit', pk)):
        vm.day = d; vm.run('oso_log', O.LOG_KINDS[kind], a, 2, 400)
    tx = load()
    for w in ('53일: fac_phoenix_knights 전투력 강화 2단계, 400 디나르', '54일: fac_player_knights 전투력 강화 2단계, 400 디나르', '55일: trp_player_knight 장비 주문 (2일 뒤 교체), 400 디나르',
              '56일:  전투력 강화 2단계, 400 디나르', '57일:  전투력 강화 2단계, 400 디나르', '58일: trp_phoenix_knight 2명 모집, 400 디나르', '52일: trp_phoenix_knight 능력치 수정 3곳, 400 디나르'):
        check(w in tx, f'W7 보고서 줄 {w}: {tx[:10]}')
    check(sorted(O.LOG_KINDS.values()) == list(range(1, 53)), '기록 종류 번호')      # 52 = OSO_24 능력치 수정
    for d in range(100, 140):
        vm.day = d; vm.run('oso_log', 2, 0, 0, d)
    tx = load(); check('최근 30건 (1/3쪽)' in tx and '139일: 입금 139 디나르' in tx and '126일: 입금 126 디나르' in tx and '125일: 입금 125 디나르' not in tx, f'30건 순환 {tx[:4]}')
    vm.ops(P[2], ov(1)); tx = load(); check('125일: 입금 125 디나르' in tx and len([x for x in tx if '일: 입금' in x]) == 14, '둘째 쪽 14줄')
    vm.ops(P[2], ov(1)); tx = load(); check('110일: 입금 110 디나르' in tx and len([x for x in tx if '일: 입금' in x]) == 2, '가장 오래된 줄')
    vm.ops(P[2], ov(2)); check(vm.opened[-1:] == [O.HQ], '본부로')


# ---------------------------------------------------------------- 4. 오류 경우
def error_tests(src, cfg):
    print('[4] 오류 경우')
    tmp = tempfile.mkdtemp(prefix='oso_err_')
    try:
        def refuses(name, fn):
            try:
                fn(); check(False, f'{name}: 중단하지 않았다')
            except PortError:
                pass
        out1 = os.path.join(tmp, 'o1'); O.build(src, out1, cfg)
        refuses('이중 적용', lambda: O.build(out1, os.path.join(tmp, 'o2'), cfg))
        refuses('Modules 출력', lambda: O.build(src, os.path.join(tmp, 'Modules', 'x'), cfg))
        refuses('입력 안 출력', lambda: O.build(src, os.path.join(src, 'oso_out'), cfg))
        refuses('base 초과', lambda: O.build(src, os.path.join(tmp, 'o3'), cfg, dict(base=100, vars=[])))
        refuses('배치 순서', lambda: O.build(src, os.path.join(tmp, 'o4'), cfg, dict(base=O.BASE_DEFAULT, vars=['oso_off'])))
        bad = copy.deepcopy(cfg); bad['facilities']['barracks']['limit']['3'] = 100
        refuses('병영 한도 감소', lambda: O.build(src, os.path.join(tmp, 'o5'), bad))
        for k_, v_ in (('log_size', 32), ('log_size', 40), ('patrol_max', 4)):      # P19 R7: 기록 101~, 순찰대 목록 300~302
            bad = copy.deepcopy(cfg); bad[k_] = v_; refuses(f'{k_} {v_}', lambda: O.build(src, os.path.join(tmp, f'o_{k_}{v_}'), bad))
        for k_, v_ in (('log_size', 31), ('patrol_max', 3)):
            O.check_config(dict(cfg, **{k_: v_}))
        # 요새 메뉴 선택지 수가 달라진 입력
        alt = os.path.join(tmp, 'alt'); os.makedirs(alt)
        for f in os.listdir(src):
            if f.endswith('.txt'):
                shutil.copyfile(os.path.join(src, f), os.path.join(alt, f))
        ML = read_lines(os.path.join(alt, 'menus.txt'))
        k = next(i for i, x in enumerate(ML) if x.startswith('menu_stronghold '))
        n = ML[k].split()[-1]; ML[k] = ML[k][:ML[k].rfind(n)] + str(int(n) - 1)
        opts = ML[k + 1].split(); cut = opts.index('mno_join_tournament_order')
        _, q = parse_block(opts, cut + 1); _, q = parse_block(opts, q + 1)
        ML[k + 1] = ' ' + ' '.join(opts[:cut] + opts[q + 1:]) + ' '
        from wbfmt import write_lines
        write_lines(os.path.join(alt, 'menus.txt'), ML)
        refuses('요새 메뉴 선택지 수 변화', lambda: O.build(alt, os.path.join(tmp, 'o6'), cfg))
        # 야영 메뉴 머리에 화면을 바꾸는 연산이 있는 입력(OSO2-X02)
        shutil.copyfile(os.path.join(src, 'menus.txt'), os.path.join(alt, 'menus.txt')); ML = read_lines(os.path.join(alt, 'menus.txt'))
        k = next(i for i, x in enumerate(ML) if x.startswith('menu_camp ')); t = ML[k].split(); head, j = parse_block(t, 4)
        from port_items import block_tokens
        for kind, arg in (('jump_to_menu', [0]), ('start_presentation', [0]), ('change_screen_return', [])):
            ML2 = list(ML); ML2[k] = ' '.join(t[:4] + block_tokens([(OPC[kind], arg)] + head) + t[j:]); write_lines(os.path.join(alt, 'menus.txt'), ML2)
            refuses(f'야영 메뉴 머리에 화면 전환({kind})', lambda: O.build(alt, os.path.join(tmp, 'o7_' + kind), cfg))
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def layout_tests(src, tmp):
    """2차 BLD-C02: 결과 배치가 배치 파일과 다르면 --update-layout 없이는 실패로 끝난다(체인이 모르고 지나가지 않게). 추적 파일은 읽기만 하고 사본으로 본다."""
    print('[5] 배치 파일과 다른 결과(2차 BLD-C02)')
    with open(O.DEF_LAYOUT, encoding='utf-8') as f:
        real = json.load(f)
    short = dict(real, vars=real['vars'][:-1]); bp = os.path.join(tmp, 'bld2_layout.json')
    with open(bp, 'w', encoding='utf-8') as f:
        json.dump(short, f, ensure_ascii=False)

    def run(name, layout, *extra):
        r = subprocess.run([sys.executable, '-I', '-X', 'utf8', O.__file__, src, os.path.join(tmp, name), '--layout', layout, *extra], capture_output=True, text=True, encoding='utf-8')
        with open(bp, encoding='utf-8') as f:
            return r.returncode, r.stdout + r.stderr, json.load(f)
    code, out, _ = run('bld2_a', O.DEF_LAYOUT)
    check(code == 0 and '다름' not in out, f'BLD-C02 (가): 지금 배치로 실패하거나 다르다고 나온다 {code} {out[-200:]}')
    code, out, now = run('bld2_b', bp)
    check(code != 0 and '중단: 결과가 배치 고정 목록' in out and now == short, f'BLD-C02 (나): 끝 변수가 빠진 배치로도 성공 종료하거나 배치 파일을 바꿈 {code} {out[-200:]}')
    code, out, now = run('bld2_c', bp, '--update-layout')
    check(code == 0 and now == real, f'BLD-C02 (다): --update-layout으로 추적 파일과 같은 목록이 되지 않는다 {code} {out[-200:]}')


def main():
    if SRC is None:
        raise SystemExit('사용: py -I -X utf8 tools/wbmerge/test_oso.py <체인 출력의 base15>')
    src = os.path.abspath(SRC)
    with open(O.DEF_CONFIG, encoding='utf-8') as f:
        cfg = json.load(f)
    tmp = tempfile.mkdtemp(prefix='oso_test_')
    try:
        out = os.path.join(tmp, 'out')
        log = O.build(src, out, cfg)
        print(f'  생성: 변수 base {log["vars"]["base"]} + {len(log["vars"]["order"])}, 병종 {log["troops"]}')
        identity_tests(src, out)
        print('[2] validate.py')
        r = subprocess.run([sys.executable, '-I', '-X', 'utf8', os.path.join(HERE, 'validate.py'), out], capture_output=True, text=True,
                           encoding='utf-8')
        check('오류 0건' in r.stdout, 'validate.py 오류: ' + r.stdout[-400:])
        note_tests(out)
        vm_tests(out)
        vm_p2_tests(out, cfg)
        vm_p3_tests(out, cfg)
        vm_p4_tests(out, cfg)
        vm_p5_tests(out, cfg)
        vm_p6_tests(out, cfg)
        vm_p7_tests(out, cfg)
        vm_p8_tests(out, cfg)
        vm_p10_tests(out, cfg)
        vm_p11_tests(out, cfg)
        vm_p15_tests(out, cfg)
        vm_p16_tests(out, cfg)
        vm_p17_tests(out, cfg)
        vm_p9_tests(out, cfg)
        vm_p19_tests(src, out, cfg)
        vm_p19c_tests(out, cfg)
        vm_probe_tests(out, cfg)
        error_tests(src, cfg)
        layout_tests(src, tmp)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    zone_sweep(check, 'test_oso')
    print('결과:', '통과' if not fails else f'실패 {len(fails)}건')
    sys.exit(1 if fails else 0)


if __name__ == '__main__':
    main()
