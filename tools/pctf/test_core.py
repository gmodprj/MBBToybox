"""PCTF Core 스크립트를 작은 연산 해석기로 실행해 초기화·검증·복원 논리를 시험한다.

실행: py -I -X utf8 tools/pctf/test_core.py
"""
import contextlib
import io
import os
import re
import shutil
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import core_patch as C  # noqa: E402
from proto_patch import load_opcodes, tagged  # noqa: E402

TAG_MASK = (1 << 56) - 1
DATA, POOL, HOLDERS = 1209, 1210, 1480
ITEMS = 2834
SAMPLE = [1190, 1469, 822, 541, 748]
STARTER = [737, 1392]
ITEM_TYPES = {823: 12, 1190: 2, 1469: 7, 822: 12, 541: 13, 748: 14, 737: 14, 1392: 4, 100: 2, 101: 2, 102: 2, 103: 1, 104: 2}
UNIQUE = {101}
# 아이템별 허용 접두사(시험용): 1190 검(걸작 17·균형 13·단련 14), 541 몸통(위엄 29·강화 27·두꺼운 25), 823·822 머리(위엄·강화), 104 검(균형만)
ITEM_IMODS = {1190: {13, 14, 17}, 541: {25, 27, 29}, 823: {27, 29}, 822: {27, 29}, 104: {13}}
EXCLUDED = [(102, 103)]
WARDROBE, DUMMY = HOLDERS + C.POOL, HOLDERS + C.POOL + 1
CAPACITY = 25
PRESET_TITLES, PRESET_NAMES = 3700, 3710
UPF = 5000      # 연결 병종 첫 번호(시험용)
LEAF = 6000     # 승급 대상 없는 쌍둥이 병종 첫 번호(시험용)


class Fail(Exception):
    pass


class Break(Exception):
    pass


class Bag(list):
    """착용 아이템 목록. 칸 순서와 무관하게 비교한다."""
    def __eq__(self, other):
        return sorted(self) == sorted(other)


class Worn:
    """병종이 실제로 착용한 아이템(착용 칸 0~9)."""
    def __init__(self, vm):
        self.vm = vm

    def __getitem__(self, t):
        return Bag(i for i in (self.vm.gear.get((t, k), -1) for k in range(C.EQUIP_SLOTS)) if i >= 0)

    def __contains__(self, t):
        return bool(self[t])


class VM:
    def __init__(self, files=None):
        self.files = {} if files is None else files     # WSE 관리 폴더(세이브와 무관하게 남는 공용 파일)
        self.o = load_opcodes()
        self.o.update(C.WSE_JSON)
        self.rev = {}
        for name, code in self.o.items():
            self.rev.setdefault(code, name)
        for n in ('assign', 'eq', 'ge', 'gt', 'try_begin', 'try_end', 'else_try', 'try_for_range', 'try_for_range_backwards',
                  'try_for_parties'):
            self.rev[self.o[n]] = n
        names = list(C.QSTR)
        self.q = {k: tagged('qstr', 9000 + j) for j, k in enumerate(names)}
        self.qname = {v: k for k, v in self.q.items()}
        self.sid = {n: tagged('script', j) for j, n in enumerate(C.SCRIPTS)}
        ctx = dict(data=tagged('trp', DATA), pool=POOL, holders=HOLDERS, item_count=ITEMS, sample_items=SAMPLE,
                   main_party=0, q=self.q, sid=self.sid, ek_body=5, ek_foot=6, starter=STARTER,
                   excluded=EXCLUDED, wardrobe=tagged('trp', WARDROBE), dummy=tagged('trp', DUMMY),
                   player=tagged('trp', 0), equip_menu=tagged('menu', 386), search_holder=tagged('trp', 3990), search_ws=tagged('trp', 3991), search_trees=tagged('trp', 3992),
                   status_holder=tagged('trp', 3993), ws_name_buf=tagged('trp', 3994), x_name_buf=tagged('trp', 3995),
                   tree_names=tagged('trp', 3500), old_tree_names=tagged('trp', 3600),
                   preset_titles=tagged('trp', PRESET_TITLES), preset_names=tagged('trp', PRESET_NAMES), up_first=UPF,
                   leaf_first=LEAF, skills=42)
        self.scripts = C.build_scripts(self.o, ctx)
        self.slots, self.regs, self.names, self.inv, self.equip = {}, {}, {}, {}, Worn(self)
        self.strs, self.msgs = {}, []
        self.set_text = {}                              # 겹침 번호 -> 마지막에 써넣은 글(overlay_set_text)
        self.gear, self.player, self.screen = {}, 0, None
        self.gmod, self.added = {}, []     # 칸 접두사, troop_add_item 기록(병종, 아이템, 접두사)
        self.upg = {}
        self.trigger, self.opened, self.closed, self.menu = 0, [], False, None
        self.clicked_keys = set()  # 이 프레임에 게임이 감지한 키
        self.result = None                              # 콜백이 정한 트리거 결과(set_trigger_result)
        self.next_ov, self.px, self.py, self.pos, self.sizes = 0, 0, 0, {}, {}; self.made = {}
        self.kinds, self.details, self.colors = {}, [], {}     # 겹침 종류(장비 편집기), 정보창 기록, 색
        self.trigger2, self.items, self.vals, self.boxes = 0, {}, {}, {}
        self.labels, self.meshes = {}, {}     # 배치 시험: 겹침 -> (문구 이름, 정렬, 실제 글), 메시 겹침 -> 메시
        self.stacks, self.gold, self.levels, self.xp = [], 0, {}, {}
        self.xp_add_max = 30000
        self.xp_at, self.xp_calls = (lambda lv: 500 * lv * (lv - 1)), 0     # 레벨 L이 되는 누적 경험치(L -> L+1 간격 1000 x L), add_xp_to_troop 호출 수
        self.parties = {}     # 부대 0(본대) 밖의 부대 -> 스택 목록. 없는 번호는 본대 스택(self.stacks)을 쓴다
        self.classes = {}
        self.stats, self.capacity = {}, 100
        self.dicts = {}
        for p in range(C.WIRED):
            t, n = p // C.NODES, p % C.NODES + 1
            if n <= C.BRANCH_NODES:
                self.upg[POOL + p] = (POOL + t * C.NODES + 2 * n - 1, POOL + t * C.NODES + 2 * n)

    def slot(self, i):
        return self.slots.get(i, 0)

    def party(self, p):
        return self.parties[p] if p in self.parties else self.stacks

    def text_of(self, s):
        """화면에 나올 글: 문구의 {regN}·{sN}을 지금 레지스터 값으로 바꾼다(배치 시험의 글자 폭 계산용)."""
        import re
        t = C.QSTR[self.qname[s]].replace('{!}', '') if s in self.qname else str(self.strs.get(s) or '')
        t = re.sub(r'\{reg(\d+)\}', lambda m: str(self.regs.get(int(m.group(1)), 0)), t)
        return re.sub(r'\{s(\d+)\}', lambda m: str(self.strs.get(int(m.group(1))) or ''), t)

    def val(self, a, loc):
        tag = a >> 56 if a > 0 else 0
        if tag == C.LOCAL_TAG:
            return loc.get(a & TAG_MASK, 0)
        if tag == 1:
            return self.regs.get(a & TAG_MASK, 0)
        return a & TAG_MASK if tag else a

    def put(self, a, v, loc):
        if a >> 56 == C.LOCAL_TAG:
            loc[a & TAG_MASK] = v
        else:
            self.regs[a & TAG_MASK] = v

    def run(self, name, *args):
        self.block(self.scripts[name], 0, len(self.scripts[name]), {}, list(args))

    def match(self, ops, i):
        depth, elses = 0, []
        for k in range(i + 1, len(ops)):
            n = self.rev.get(ops[k][0] & 0x3FFFFFFF)
            if n in ('try_begin', 'try_for_range', 'try_for_range_backwards', 'try_for_parties'):
                depth += 1
            elif n == 'else_try' and depth == 0:
                elses.append(k)
            elif n == 'try_end':
                if depth == 0:
                    return elses, k
                depth -= 1
        raise AssertionError('try_end 없음')

    def block(self, ops, i, end, loc, args):
        while i < end:
            code, a = ops[i][0], ops[i][1:]
            neg = bool(code & C.NEG)
            n = self.rev[code & 0x3FFFFFFF]
            v = lambda k: self.val(a[k], loc)
            if n == 'try_begin':
                elses, close = self.match(ops, i)
                bounds = [i] + elses + [close]
                for s, e in zip(bounds, bounds[1:]):
                    try:
                        self.block(ops, s + 1, e, loc, args)
                        break
                    except Fail:
                        pass
                i = close + 1
                continue
            if n in ('try_for_range', 'try_for_range_backwards', 'try_for_parties'):
                _, close = self.match(ops, i)
                if n == 'try_for_parties':      # 본대 0과 시험이 만든 부대
                    xs = [0] + sorted(self.parties)
                else:
                    xs = range(v(1), v(2)) if n == 'try_for_range' else range(v(2) - 1, v(1) - 1, -1)
                for x in xs:
                    self.put(a[0], x, loc)
                    try:
                        self.block(ops, i + 1, close, loc, args)
                    except Fail:
                        pass
                    except Break:
                        break
                i = close + 1
                continue
            if n in ('eq', 'ge', 'gt'):
                r = {'eq': v(0) == v(1), 'ge': v(0) >= v(1), 'gt': v(0) > v(1)}[n]
                if r == neg:
                    raise Fail
            elif n == 'assign':
                self.put(a[0], v(1), loc)
            elif n == 'store_script_param':
                self.put(a[0], args[v(1) - 1], loc)
            elif n == 'val_add':
                self.put(a[0], v(0) + v(1), loc)
            elif n == 'val_sub':
                self.put(a[0], v(0) - v(1), loc)
            elif n == 'val_max':
                self.put(a[0], max(v(0), v(1)), loc)
            elif n == 'val_min':
                self.put(a[0], min(v(0), v(1)), loc)
            elif n == 'val_mul':
                self.put(a[0], v(0) * v(1), loc)
            elif n in ('store_add', 'store_sub', 'store_mul', 'store_div', 'store_mod'):
                x, y = v(1), v(2)
                self.put(a[0], {'store_add': x + y, 'store_sub': x - y, 'store_mul': x * y,
                                'store_div': x // y if y else 0, 'store_mod': x % y if y else 0}[n], loc)
            elif n == 'troop_set_slot':
                assert v(0) == DATA, 'PCTF는 데이터 병종 슬롯만 쓴다'
                self.slots[v(1)] = v(2)
            elif n == 'troop_get_slot':
                assert v(1) == DATA
                self.put(a[0], self.slot(v(2)), loc)
            elif n == 'item_get_type':
                self.put(a[0], ITEM_TYPES.get(v(1), 11), loc)
            elif n == 'item_has_modifier':
                if (v(1) in ITEM_IMODS.get(v(0), set())) == neg:
                    raise Fail
            elif n == 'troop_set_inventory_slot_modifier':
                self.gmod[(v(0), v(1))] = v(2)
            elif n == 'troop_get_inventory_slot_modifier':
                self.put(a[0], self.gmod.get((v(1), v(2)), 0), loc)
            elif n == 'item_has_property':
                if (v(0) in UNIQUE) == neg:
                    raise Fail
            elif n == 'troop_get_upgrade_troop':
                self.put(a[0], self.upg.get(v(1), (-1, -1))[v(2)], loc)
            elif n == 'call_script':
                name = C.SCRIPTS[a[0] & TAG_MASK]
                self.run(name, *[v(k) for k in range(1, len(a))])
            elif n == 'troop_set_name':
                self.names[v(0)] = self.strs.get(a[1])
            elif n == 'troop_set_plural_name':
                self.names[(v(0), 'pl')] = self.strs.get(a[1])
            elif n == 'str_store_string':     # 태그 없는 작은 수는 문자열 레지스터 복사
                if self.qname.get(a[1]) == 'abbr':
                    self.strs[a[0]] = C.QSTR['abbr'].replace('{!}', '').replace('{s56}', self.strs[56]).replace('{s57}', self.strs[57])
                elif self.qname.get(a[1], '').startswith('xk_'):     # 공용 파일 키는 {reg1}을 채운다
                    self.strs[a[0]] = C.QSTR[self.qname[a[1]]].replace('{!}', '').replace('{reg1}', str(self.regs.get(1, 0)))
                elif a[1] in self.qname:
                    self.strs[a[0]] = '' if self.qname[a[1]] == 'blank' else self.qname[a[1]]
                elif isinstance(a[1], int) and 0 <= a[1] < 128:
                    self.strs[a[0]] = self.strs.get(a[1])
                else:
                    self.strs[a[0]] = a[1]
            elif n == 'str_store_troop_name':
                self.strs[a[0]] = self.names.get(v(1))
            elif n == 'str_store_troop_name_plural':
                self.strs[a[0]] = self.names.get((v(1), 'pl'))
            elif n == 'str_store_item_name':
                self.strs[a[0]] = v(1)
            elif n == 'troop_clear_inventory':      # 엔진처럼 착용 칸은 비우지 않는다
                self.inv[v(0)] = []
            elif n == 'troop_add_item':
                self.added.append((v(0), v(1), v(2) if len(a) > 2 else 0))
                self.inv.setdefault(v(0), []).append(v(1))
            elif n == 'troop_equip_items':          # 엔진처럼 빈 착용 칸만 채운다(찬 칸은 유지)
                rest = []
                for item in self.inv.get(v(0), []):
                    typ = ITEM_TYPES.get(item)
                    spots = range(4) if typ in C.WEAPON_TYPES else [k for k, t in C.ARMOR_SLOT_TYPE.items() if t == typ]
                    free = [k for k in spots if self.gear.get((v(0), k), -1) < 0]
                    if free:
                        self.gear[(v(0), free[0])] = item
                    else:
                        rest.append(item)
                self.inv[v(0)] = rest
            elif n == 'troop_get_inventory_slot':
                self.put(a[0], self.gear.get((v(1), v(2)), -1), loc)
            elif n == 'troop_set_inventory_slot':
                self.gear[(v(0), v(1))] = v(2)
            elif n == 'troop_get_inventory_capacity':
                self.put(a[0], CAPACITY, loc)
            elif n == 'set_player_troop':
                self.player = v(0)
            elif n == 'change_screen_equip_other':
                self.screen = v(0)
            elif n == 'troop_get_type':
                self.put(a[0], 0, loc)
            elif n in ('troop_set_type', 'str_store_troop_face_keys', 'troop_set_face_keys', 'set_show_messages',
                       'troop_sort_inventory'):
                pass
            elif n == 'set_trigger_result':
                self.result = v(0)
            elif n == 'display_message':
                self.msgs.append(self.qname.get(a[0], a[0]))
            elif n == 'party_add_members':
                for st in self.party(v(0)):
                    if st[0] == v(1):
                        st[1] += v(2)
                        break
                else:
                    self.party(v(0)).append([v(1), v(2), 0, 0])
            elif n == 'party_remove_members':
                for st in list(self.party(v(0))):
                    if st[0] == v(1):
                        healthy = st[1] - st[2]
                        count = v(2)
                        st[2] -= max(0, count - healthy)
                        st[1] -= count
                        if st[1] <= 0:
                            self.party(v(0)).remove(st)
            elif n == 'party_get_num_companion_stacks':
                self.put(a[0], len(self.party(v(1))), loc)
            elif n == 'party_stack_get_troop_id':
                self.put(a[0], self.party(v(1))[v(2)][0], loc)
            elif n == 'party_stack_get_size':
                self.put(a[0], self.party(v(1))[v(2)][1], loc)
            elif n == 'party_stack_get_num_wounded':
                self.put(a[0], self.party(v(1))[v(2)][2], loc)
            elif n == 'party_stack_get_num_upgradeable':
                self.put(a[0], self.party(v(1))[v(2)][3], loc)
            elif n == 'party_stack_set_num_upgradeable':
                self.party(v(0))[v(1)][3] = v(2)
            elif n == 'party_stack_get_experience':
                st = self.party(v(1))[v(2)]
                self.put(a[0], st[4] if len(st) > 4 else 0, loc)
            elif n == 'party_add_xp_to_stack':
                st = self.party(v(0))[v(1)]
                if len(st) < 5:
                    st.append(0)
                st[4] += v(2)
            elif n == 'party_switch_stacks':
                self.party(v(0))[v(1)], self.party(v(0))[v(2)] = self.party(v(0))[v(2)], self.party(v(0))[v(1)]
            elif n == 'party_wound_members':
                for st in self.party(v(0)):
                    if st[0] == v(1):
                        st[2] = min(st[1], st[2] + v(2))
            elif n == 'troop_get_class':
                self.put(a[0], self.classes.get(v(1), 0), loc)
            elif n == 'troop_set_class':
                self.classes[v(0)] = v(1)
            elif n == 'store_attribute_level':
                self.put(a[0], self.stats.get((v(1), 'a', v(2)), 5), loc)
            elif n == 'store_proficiency_level':
                self.put(a[0], self.stats.get((v(1), 'p', v(2)), 20), loc)
            elif n == 'store_skill_level':
                self.put(a[0], self.stats.get((v(2), 's', v(1)), 0), loc)
            elif n == 'troop_set_attribute':
                self.stats[(v(0), 'a', v(1))] = v(2)
            elif n == 'troop_set_proficiency':
                self.stats[(v(0), 'p', v(1))] = v(2)
            elif n == 'troop_set_skill':
                self.stats[(v(0), 's', v(1))] = v(2)
            elif n == 'party_get_free_companions_capacity':
                self.put(a[0], self.capacity, loc)
            elif n == 'party_get_num_companions':      # 포로는 세지 않는다(store_party_size는 포로까지 세서 모집 확인창이 틀렸다, 2026-12-01)
                self.put(a[0], sum(st[1] for st in self.stacks), loc)
            elif n == 'store_troop_gold':
                self.put(a[0], self.gold, loc)
            elif n == 'troop_remove_gold':
                self.gold -= v(1)
            elif n == 'store_trigger_param_1':
                self.put(a[0], self.trigger, loc)
            elif n == 'store_trigger_param_2':
                self.put(a[0], self.trigger2, loc)
            elif n == 'create_number_box_overlay':
                self.put(a[0], self.next_ov, loc)
                self.boxes[self.next_ov] = (v(1), v(2))
                self.next_ov += 1
            elif n == 'create_combo_label_overlay':
                self.put(a[0], self.next_ov, loc)
                self.items[self.next_ov] = []
                self.next_ov += 1
            elif n == 'overlay_add_item':
                self.items[v(0)].append(self.qname[a[1]] if a[1] in self.qname else self.strs.get(a[1]))
            elif n == 'overlay_set_val':
                self.vals[v(0)] = v(1)
            elif n == 'start_presentation':
                self.opened.append(a[0] & TAG_MASK)
            elif n == 'presentation_set_duration':
                self.closed = v(0) == 0
            elif n == 'jump_to_menu':
                self.menu = a[0] & TAG_MASK
            elif n == 'str_contains':
                hay, needle = self.strs.get(a[0]) or '', self.strs.get(a[1]) or ''
                if len(a) > 2 and a[2]:
                    hay, needle = hay.lower(), needle.lower()
                if (needle in hay) == neg:
                    raise Fail
            elif n == 'str_equals':
                if ((self.strs.get(a[0]) or '') == (self.strs.get(a[1]) or '')) == neg:
                    raise Fail
            elif n == 'str_is_empty':
                if (not self.strs.get(a[0])) == neg:
                    raise Fail
            elif n == 'str_is_integer':
                if bool(re.fullmatch(r'-?\d+', str(self.strs.get(a[0]) or ''))) == neg:
                    raise Fail
            elif n == 'str_to_num':
                self.put(a[0], int(str(self.strs.get(a[1]) or '0')), loc)
            elif n == 'overlay_set_text':
                self.set_text[v(0)] = self.text_of(a[1])
            elif n == 'create_image_button_overlay':
                self.put(a[0], self.next_ov, loc); self.kinds[self.next_ov] = ('cell', None); self.next_ov += 1
            elif n == 'create_mesh_overlay_with_item_id':
                self.put(a[0], self.next_ov, loc); self.kinds[self.next_ov] = ('icon', v(1)); self.next_ov += 1
            elif n == 'create_mesh_overlay':
                self.put(a[0], self.next_ov, loc); self.kinds[self.next_ov] = ('plane', None); self.meshes[self.next_ov] = a[1]; self.next_ov += 1
            elif n in ('overlay_set_color', 'overlay_set_alpha'):
                self.colors.setdefault(v(0), []).append(v(1))
            elif n == 'overlay_get_position':
                self.detail_anchor = v(1)
            elif n == 'show_item_details_with_modifier':
                self.details.append((v(0), v(1), v(3)))
            elif n == 'close_item_details':
                self.details.append(None)
            elif n == 'troop_slot_eq':
                assert v(0) == DATA
                if (self.slot(v(1)) == v(2)) == neg:
                    raise Fail
            elif n == 'str_clear':
                self.strs[a[0]] = ''
            elif n == 'key_clicked':
                if (v(0) in self.clicked_keys) == neg:
                    raise Fail
            elif n in ('create_text_overlay', 'create_button_overlay', 'create_game_button_overlay',
                       'create_simple_text_box_overlay'):
                self.put(a[0], self.next_ov, loc); self.sizes.pop(self.next_ov, None); self.made[self.next_ov] = n
                self.kinds.pop(self.next_ov, None); self.boxes.pop(self.next_ov, None); self.items.pop(self.next_ov, None)
                if len(a) > 1:
                    self.labels[self.next_ov] = (self.qname.get(a[1], a[1]), a[2] if len(a) > 2 else 0, self.text_of(a[1]))
                if n == 'create_text_overlay':
                    self.kinds[self.next_ov] = ('text', self.qname.get(a[1], a[1]))
                self.next_ov += 1
            elif n == 'position_set_x':
                self.px = v(1)
            elif n == 'position_set_y':
                self.py = v(1)
            elif n == 'overlay_set_position':
                self.pos[v(0)] = (self.px, self.py)
            elif n == 'overlay_set_size':
                self.sizes[v(0)] = (self.px, self.py)
            elif n == 'set_fixed_point_multiplier':
                pass
            elif n == 'store_character_level':
                self.put(a[0], self.levels.get(v(1), 1), loc)
            elif n == 'add_xp_to_troop':           # 엔진처럼 레벨을 따로 두고 누적 경험치가 다음 레벨 값을 넘으면 올린다
                t = v(1)                           # (세이브를 불러온 직후처럼 경험치가 레벨보다 낮을 수 있다)
                self.xp_calls += 1
                self.xp[t] = self.xp.get(t, 0) + min(v(0), self.xp_add_max)     # 엔진은 한 번에 30000까지만
                lv = self.levels.get(t, 1)
                while lv < 63 and self.xp[t] >= self.xp_at(lv + 1):
                    lv += 1
                self.levels[t] = lv
            elif n == 'break_loop':
                raise Break
            elif n == 'val_mod':
                self.put(a[0], v(0) % v(1), loc)
            elif n == 'val_div':
                self.put(a[0], v(0) // v(1), loc)
            elif n.startswith('dict_'):
                self.dict_op(n, a, v, loc, neg)
            else:
                raise AssertionError(f'해석기에 없는 연산: {n}')
            i += 1

    def key(self, arg):
        if arg in self.qname:
            return C.QSTR[self.qname[arg]].replace('{!}', '')
        return self.strs.get(arg)

    def dict_op(self, n, a, v, loc, neg):
        if n == 'dict_create':
            self.put(a[0], len(self.dicts) + 1, loc)
            self.dicts[len(self.dicts) + 1] = {}
        elif n == 'dict_free':
            self.dicts[v(0)] = None
        elif n == 'dict_load_file_json':
            self.dicts[v(0)] = dict(self.files.get(self.key(a[1]), {}))
        elif n == 'dict_save_json':
            self.files[self.key(a[1])] = dict(self.dicts[v(0)])
        elif n in ('dict_set_int', 'dict_set_str'):
            k = self.key(a[1])
            assert k and ' ' not in k and '_' not in k, ('공용 파일 키', k)
            self.dicts[v(0)][k] = v(2) if n == 'dict_set_int' else self.strs.get(a[2])
        elif n == 'dict_get_int':
            self.put(a[0], self.dicts[v(1)].get(self.key(a[2]), v(3) if len(a) > 3 else 0), loc)
        elif n == 'dict_get_str':
            self.strs[a[0]] = self.dicts[v(1)].get(self.key(a[2]), '')
        elif n == 'dict_has_key':
            if (self.key(a[1]) in self.dicts[v(0)]) == neg:
                raise Fail
        elif n == 'dict_erase':
            self.dicts[v(0)].pop(self.key(a[1]), None)
        elif n == 'dict_delete_file_json':
            self.files.pop(self.key(a[0]), None)
        else:
            raise AssertionError(f'해석기에 없는 연산: {n}')

    def simulate_reload(self):
        """세이브에 남지 않는 일반 병종의 이름·장비를 지우고 로드 훅을 실행한다."""
        for p in range(C.POOL):
            self.names.pop(POOL + p, None)
            self.names.pop((POOL + p, 'pl'), None)
            self.inv.pop(POOL + p, None)
            for k in range(C.EQUIP_SLOTS):
                self.gear.pop((POOL + p, k), None)
        self.run('wse_savegame_loaded')


def party_tree_tests():
    vm = VM()
    ctx = dict(data=tagged('trp', DATA), pool=POOL, leaf_first=LEAF, q=vm.q)
    for t in (POOL - 1, POOL, LEAF, LEAF + C.POOL, POOL + C.POOL, LEAF + 2 * C.POOL):
        vm.labels.clear()
        vm.names[t] = '선택 병종'
        for i in range(4):
            vm.names[POOL + 1 + i] = str(i + 1)
            vm.slots[C.G_NODE_BASE + C.N_CHILD + i] = i + 2
        before = vm.slots.copy()
        body = C.party_tree(vm.o, ctx, t, C.reg(1), C.reg(2), [(vm.o['assign'], C.reg(1), 123)])
        vm.block(body, 0, len(body), {}, [])
        if t in (POOL, LEAF, LEAF + C.POOL):
            assert vm.regs[1] == -1 and vm.regs[2] == 0
            assert [s for key, _, s in vm.labels.values() if key == 'e_name'] == ['선택 병종', '1', '2', '3', '4']
            assert any(key == 'party_tree_path' for key, _, _ in vm.labels.values())
        else:
            assert vm.regs[1] == 123 and not vm.labels
        assert vm.slots == before, 'F13 계통 조회로 쓰기 금지'


def main():
    party_tree_tests()
    vm = VM()
    vm.run('pctf_initialize')                                   # TC-001, TC-002
    assert vm.slot(C.S_MAGIC) == C.MAGIC and vm.slot(C.S_ENABLED) == 1
    assert vm.slot(C.S_ERRORS) == 0 and vm.slot(C.S_STATE) == C.STATE_VALID
    last = C.PROFILE_BASE + (C.WIRED - 1) * C.PROFILE_STRIDE
    assert (vm.slot(last + C.F_TREE), vm.slot(last + C.F_NODE)) == (8, 31)
    reserve = C.PROFILE_BASE + C.WIRED * C.PROFILE_STRIDE
    assert (vm.slot(reserve + C.F_TREE), vm.slot(reserve + C.F_NODE)) == (0, 0)

    vm.run('pctf_sample_edit')
    assert vm.equip[POOL] == SAMPLE and vm.names[POOL] == 'sample_name'
    vm.simulate_reload()                                        # TC-004
    assert vm.equip[POOL] == SAMPLE and vm.names[POOL] == 'sample_name'
    assert vm.names[(POOL, 'pl')] == 'sample_name' and vm.slot(C.S_LOADS) == 1 and vm.slot(C.S_ENABLED) == 1

    saved = dict(vm.slots)
    vm.run('pctf_inject_error')                                 # TC-005
    vm.run('pctf_validate')
    assert vm.regs[0] > 0 and vm.slot(C.S_STATE) == C.STATE_INVALID
    vm.simulate_reload()
    assert vm.slot(C.S_ENABLED) == 0 and POOL not in vm.equip and 'not_ready' in vm.msgs

    for key, bad in ((C.PROFILE_BASE + C.F_EQUIP, ITEMS + 1), (C.TREE_BASE + C.T_ROOT, 1), (C.S_VERSION, 99)):
        vm.slots = dict(saved)
        vm.slots[key] = bad
        vm.run('pctf_validate')
        assert vm.regs[0] > 0, f'슬롯 {key} 오류 미탐지'

    vm.slots = dict(saved)
    vm.run('pctf_toggle')                                       # TC-006
    assert vm.slot(C.S_ENABLED) == 0
    vm.simulate_reload()
    assert POOL not in vm.equip and POOL not in vm.names
    vm.run('pctf_toggle')
    assert vm.slot(C.S_ENABLED) == 1

    vm.run('pctf_reset')                                        # TC-003
    assert vm.slot(C.PROFILE_BASE + C.F_EDITED) == 0 and vm.slot(C.PROFILE_BASE + C.F_EQUIP) == 0
    vm.run('pctf_validate')
    assert vm.regs[0] == 0

    fresh = VM()
    fresh.run('wse_savegame_loaded')                            # PCTF 없던 세이브
    assert fresh.slot(C.S_MAGIC) == C.MAGIC and fresh.slot(C.S_ENABLED) == 1 and fresh.slot(C.S_LOADS) == 1

    workshop_tests()
    screen_tests()
    tree_count_tests()
    ws_list_tests()
    tree_filter_tests()
    build_tests()
    graph_tests()
    editor_tests()
    s10_graph_tests()
    upgrade_tests()
    mvp_tests()
    rest_tests()
    preset_tests()
    equip_copy_tests()
    shared_tests()
    multi_file_tests()
    callback_tests()
    status_now_tests()
    note_color_tests()
    audit_tests()
    layout_tests()
    print('공용 파일·Core·Workshop·S01·S10·Graph·S11·S33·S22·S30·S50·장비 취소·트리 관리·프리셋·설정 논리 시험 통과')


def audit_tests():
    """최종 검수(2026-12-04) PCTF-C01~C03·C05: 프리셋 불러오기·전체 초기화·새 게임 초기화 뒤 병과가 기대 병과와 같아
    내 부대 보기 창을 닫을 때(cls_record) '직접 고른 병과'가 생기지 않는다. 병종 초기화 확인 문구는 실제 동작을 말한다."""
    bad = []

    def chk(cond, label):
        if not cond:
            bad.append(label)

    def record(vm):
        """내 부대 보기 창을 닫은 것처럼 pctf_leaf_off를 돌리고 CLS_BASE에 생긴 기록을 돌려준다."""
        vm.stacks = []; vm.slots[C.LEAF_VIEW] = 1
        vm.run('pctf_leaf_off', 0)
        vm.slots[C.LEAF_VIEW] = 0
        return {p: vm.slot(C.CLS_BASE + p) for p in range(C.POOL) if vm.slot(C.CLS_BASE + p)}

    def engine_default(vm):
        for p in range(C.POOL):     # Pool 병종 플래그의 원거리 보장 때문에 엔진 기본 병과는 궁수(1)
            vm.classes[POOL + p] = 1

    # C03: 공용 파일이 없는 새 게임
    vm = VM(); engine_default(vm)
    vm.run('pctf_initialize')
    chk(all(vm.classes[POOL + p] == 0 for p in range(C.POOL)), 'C03 새 게임 초기화 뒤 병과는 유형(신병 = 보병)')
    chk(record(vm) == {}, 'C03 새 게임 초기화 직후 cls_record가 기록하지 않는다')
    # C02: 유형만 바꾼 병종(이름·장비는 그대로)은 전체 초기화 뒤 기본 병과로
    vm = VM(); engine_default(vm)
    vm.run('pctf_initialize')
    vm.slots[C.PROFILE_BASE + 3 * C.PROFILE_STRIDE + C.F_TYPE] = 6
    vm.run('pctf_cls_apply', 3)
    assert vm.classes[POOL + 3] == 2 and field(vm, 3, C.F_EDITED) == 0 and field(vm, 3, C.F_EQUIP_SET) == 0, '시험 자료: 유형만 기병'
    vm.run('pctf_reset')
    chk(vm.classes[POOL + 3] == 0, 'C02 전체 초기화 뒤 유형만 바꿨던 병종의 병과')
    chk(record(vm) == {}, 'C02 전체 초기화 뒤 cls_record가 기록하지 않는다')
    # C01: 유형이 다른 프리셋을 불러온 노드의 병과
    vm = VM(); engine_default(vm)
    vm.run('pctf_initialize')
    for p in range(C.POOL):
        vm.run('pctf_cls_apply', p)
    assert record(vm) == {}, '시험 자료: 불러오기 전에는 기록 없음'
    vm.slots[C.PROFILE_BASE + 1 * C.PROFILE_STRIDE + C.F_TYPE] = 6       # 트리 1의 둘째 노드: 기병
    vm.slots[C.PROFILE_BASE + 2 * C.PROFILE_STRIDE + C.F_TYPE] = 4       # 셋째 노드: 궁병
    vm.run('pctf_cls_apply', 1); vm.run('pctf_cls_apply', 2)             # 공방의 유형 적용이 하는 일
    vm.run('pctf_p_save', 0, 1); assert vm.regs[0] == C.P_OK
    vm.run('pctf_t_clear', 7)
    vm.run('pctf_p_load', 1, 7); assert vm.regs[0] == C.P_OK
    new = sorted(p for p in range(C.POOL) if vm.slot(C.G_NODE_BASE + p * C.G_NODE_STRIDE + C.N_OWNER) == 8)
    assert field(vm, new[1], C.F_TYPE) == 6 and field(vm, new[2], C.F_TYPE) == 4, '시험 자료: 불러온 유형'
    chk((vm.classes[POOL + new[0]], vm.classes[POOL + new[1]], vm.classes[POOL + new[2]]) == (0, 2, 1), 'C01 프리셋을 불러온 병종의 병과 = 유형의 병과')
    chk(record(vm) == {}, 'C01 프리셋을 불러온 뒤 cls_record가 기록하지 않는다')
    # C05: 병종 초기화 확인 문구가 pctf_reset_troop이 되돌리는 것을 모두 말하고, 한 줄이 화면 폭 안
    msg = C.QSTR['ws_confirm_reset'].replace('{!}', '')
    chk(all(w in msg for w in ('이름', '유형', '장비', '승급 비용', '주급', '목표 레벨', '승급 경험치', '병과')), 'C05 병종 초기화 확인 문구가 동작과 맞다')
    wide = max(sum(18 if ord(ch) > 127 else 8 if ch == ' ' else 9 for ch in ln.replace('{s1}', '가' * 12)) for ln in msg.split('^')) * 950 // 1000
    chk(wide <= 900, f'C05 확인 문구 한 줄 폭 {wide}')      # 글자 폭 어림(게임에서 잰 값): 한글 18, 빈칸 8, 나머지 9. 크기 950
    assert not bad, bad


def check_sizes(vm, load):
    """글자 버튼은 쓰지 않는다. 크기 단위는 종류마다 다르다(2026-12-01): 게임 버튼 = 화면 단위, 글자·콤보 = 배율,
    글자 상자 = 너비는 화면 단위·높이는 배율, 숫자 상자 = 바꿀 수 없음. 단위를 섞으면 글자가 사라지거나 화면을 덮는다."""
    o = vm.o; assert not any(x[0] == o['create_button_overlay'] for x in load), '글자 버튼 금지'
    kinds = {o[f'create_{n}_overlay']: n for n in ('text', 'mesh', 'game_button', 'combo_label', 'simple_text_box', 'number_box', 'image_button', 'combo_button')}
    made, pos = None, {}
    for x in load:
        if x[0] in kinds:
            made = kinds[x[0]]
        elif x[0] in (o['position_set_x'], o['position_set_y']):
            pos[(x[1], x[0] == o['position_set_x'])] = x[2]
        elif x[0] == o['overlay_set_size']:
            w, h = pos[(x[2], True)], pos[(x[2], False)]
            if made == 'game_button':
                assert 50 <= w <= 300 and 30 <= h <= 48, ('게임 버튼 크기', w, h)
            elif made == 'simple_text_box':
                assert 80 <= w <= 400 and 900 <= h <= 1200, ('글자 상자 크기', w, h)
            elif made in ('text', 'combo_label'):
                assert w == h and 780 <= w <= 1250, (made, w, h)
            else:
                assert made == 'mesh', f'{made} 크기 변경 금지'


def check_overlap(vm, ovs):
    """게임 버튼끼리 겹치지 않고 화면 안에 있다. 크기를 정한 버튼은 [x-w/2, x+w/2] x [y, y+h], 아니면 폭 140·높이 40."""
    b = []
    for ov in [x for x in ovs if x >= 0]:
        (x, y), (w, h) = vm.pos[ov], vm.sizes.get(ov, (140, 40)); b.append((ov, x - w / 2, x + w / 2, y, y + h))
        assert b[-1][1] >= 20 and b[-1][2] <= 980 and y >= 14 and y + h <= 740, ('화면 밖', b[-1])
    for i, p in enumerate(b):
        for q in b[i + 1:]:
            assert p[1] >= q[2] or q[1] >= p[2] or p[3] >= q[4] or q[3] >= p[4], ('버튼 겹침', p, q)


def field(vm, p, f):
    return vm.slot(C.PROFILE_BASE + p * C.PROFILE_STRIDE + f)


def graph_tests():
    vm = VM()
    vm.run('pctf_initialize')

    def n(p, f):
        return vm.slot(C.G_NODE_BASE + p * C.G_NODE_STRIDE + f)

    def call(name, *args):
        vm.run(name, *args)
        return vm.regs[0]

    # 시드는 실제 고정 승급과 같다
    for p in range(C.WIRED):
        want = vm.upg.get(POOL + p, (POOL - 1, POOL - 1))
        assert (n(p, C.N_CHILD), n(p, C.N_CHILD + 1)) == (want[0] - POOL + 1, want[1] - POOL + 1), p
        assert n(p, C.N_OWNER) == p // C.NODES + 1
    assert all(call('pctf_g_check', t) == 0 and vm.regs[1] == 0 and vm.regs[2] == 0 for t in range(C.TREES))
    r0, r1, r2 = C.WIRED, C.WIRED + 1, C.WIRED + 2

    # 새 노드: 소속, 중복 소속, 범위
    assert call('pctf_g_add', 0, r0) == C.G_OK and call('pctf_g_add', 1, r0) == C.G_E_OWNED
    assert call('pctf_g_add', 8, r1) == C.G_E_RANGE and call('pctf_g_add', 0, C.POOL) == C.G_E_RANGE
    call('pctf_g_check', 0)
    assert vm.regs[0] == 0 and vm.regs[2] == 1, '연결 안 된 노드는 경고'
    assert call('pctf_g_add', 0, r1) == C.G_OK and call('pctf_g_add', 0, r2) == C.G_OK
    assert call('pctf_g_add', 1, C.WIRED + 3) == C.G_OK

    # 연결 규칙
    assert call('pctf_g_connect', 30, r0) == C.G_OK and n(r0, C.N_PARENTS) == 1
    assert call('pctf_g_connect', 30, r0) == C.G_E_DUP
    assert call('pctf_g_connect', r0, r0) == C.G_E_SELF
    assert call('pctf_g_connect', r0, 0) == C.G_E_ROOT
    assert call('pctf_g_connect', r0, r1) == C.G_OK and call('pctf_g_connect', r1, r2) == C.G_OK
    assert call('pctf_g_connect', r2, r0) == C.G_E_CYCLE
    assert call('pctf_g_connect', r0, C.WIRED + 3) == C.G_E_TREE
    assert call('pctf_g_connect', r0, C.WIRED + 10) == C.G_E_TREE, '미소속 대상'
    # 합류(부모 2개)와 분기 한도
    assert call('pctf_g_connect', 29, r2) == C.G_OK and n(r2, C.N_PARENTS) == 2
    call('pctf_g_check', 0)
    assert (vm.regs[0], vm.regs[1], vm.regs[2]) == (0, 0, 0)
    extra = [C.WIRED + 4 + j for j in range(4)]
    for e in extra:
        assert call('pctf_g_add', 0, e) == C.G_OK
    for e in extra:
        assert call('pctf_g_connect', r2, e) == C.G_OK
    last = C.WIRED + 8
    assert call('pctf_g_add', 0, last) == C.G_OK and call('pctf_g_connect', r2, last) == C.G_E_FULL

    # 분리는 Edge만 지운다
    assert call('pctf_g_disconnect', r1, r2) == C.G_OK and n(r2, C.N_PARENTS) == 1
    assert n(r1, C.N_OWNER) == 1 and n(r2, C.N_OWNER) == 1
    assert call('pctf_g_disconnect', r1, r2) == C.G_E_NO_EDGE

    # 제거는 양쪽 연결을 지우고 프로필은 유지한다
    vm.strs[1] = 'keep'
    vm.run('pctf_set_name', r2)
    assert call('pctf_g_remove', r2) == C.G_OK and n(r2, C.N_OWNER) == 0
    assert all(n(p, C.N_CHILD + k) != r2 + 1 for p in range(C.POOL) for k in range(4))
    assert all(n(e, C.N_PARENTS) == 0 for e in extra) and vm.names[POOL + r2] == 'keep'
    assert call('pctf_g_remove', r2) == C.G_E_TREE

    # Root: 제거·재지정, 들어오는 연결이 있으면 거부
    assert call('pctf_g_set_root', 0, r0) == C.G_E_ROOT and call('pctf_g_set_root', 1, r1) == C.G_E_TREE
    assert call('pctf_g_remove', 0) == C.G_OK and vm.slot(C.G_TREE_BASE) == 0
    call('pctf_g_check', 0)
    assert vm.regs[0] == 0 and vm.regs[1] == 1
    assert call('pctf_g_set_root', 0, extra[0]) == C.G_OK and vm.slot(C.G_TREE_BASE) == extra[0] + 1

    # 손상 탐지
    vm = VM()
    vm.run('pctf_initialize')
    for key, bad in ((C.G_NODE_BASE + C.N_CHILD, C.POOL + 1), (C.G_NODE_BASE + C.N_CHILD, -1),
                     (C.G_TREE_BASE, C.POOL + 1), (C.G_TREE_BASE, 2)):
        saved = vm.slots[key]
        vm.slots[key] = bad
        vm.run('pctf_validate')
        assert vm.regs[0] > 0, (key, bad)
        vm.slots[key] = saved

    # v3 세이브 이전
    old = VM()
    old.run('pctf_initialize')
    want = {k: v for k, v in old.slots.items() if C.G_TREE_BASE <= k < C.G_WORK}
    for k in want:
        old.slots[k] = 0
    old.slots[C.S_VERSION] = 3
    old.run('pctf_initialize')
    assert old.slot(C.S_VERSION) == C.VERSION and old.slot(C.S_ERRORS) == 0
    assert {k: old.slots[k] for k in want} == want


def child_spots(vm):
    return [vm.pos[vm.slot(C.E_OV + C.K_CHILD + j)] for j in range(C.E_CHILDREN) if vm.slot(C.E_OV + C.K_CHILD + j) >= 0]


def editor_tests():
    WS, TREES, EDITOR, SEARCH = 0, 2, 3, 3990
    vm = VM()
    ctx = dict(data=tagged('trp', DATA), pool=POOL, q=vm.q, sid=vm.sid, search_holder=tagged('trp', SEARCH))
    load, event = C.build_editor(vm.o, ctx, EDITOR, TREES, WS)
    vm.run('pctf_initialize')

    def n(p, f):
        return vm.slot(C.G_NODE_BASE + p * C.G_NODE_STRIDE + f)

    def draw():
        vm.next_ov = 0
        vm.block(load, 0, len(load), {}, [])

    def press(ov):
        vm.opened = []
        vm.trigger = ov
        vm.block(event, 0, len(event), {}, [])
        if EDITOR in vm.opened:
            draw()
        return vm.opened

    def key(k):
        ov = vm.slot(C.E_OV + k)
        assert ov >= 0, f'버튼 {k} 없음'
        return press(ov)

    def to_first():
        while vm.slot(C.UI_E_PAGE) > 0:
            key(C.K_PREV)

    def rows():
        return [vm.slot(C.E_VAL + k) for k in range(C.E_ROWS) if vm.slot(C.E_OV + k) >= 0]

    def row(p):
        for k in range(C.E_ROWS):
            if vm.slot(C.E_OV + k) >= 0 and vm.slot(C.E_VAL + k) == p:
                return press(vm.slot(C.E_OV + k))
        raise AssertionError(f'{p}행 없음')

    original = {k: vm.slot(k) for k in list(range(C.G_TREE_BASE, C.G_TREE_BASE + C.TREES)) +
                list(range(C.G_NODE_BASE, C.G_NODE_BASE + C.POOL * C.G_NODE_STRIDE))}

    def graph():
        return {k: vm.slot(k) for k in original}

    vm.run('pctf_e_open', 1)
    draw()
    root = C.NODES
    assert vm.slot(C.UI_S10_TREE) == 1 and vm.slot(C.UI_E_NODE) == root + 1
    assert rows() == list(range(C.NODES, C.NODES + C.E_ROWS))
    # 쪽 넘김과 부모·대상 버튼
    assert [vm.slot(C.E_VAL + C.K_CHILD + j) for j in range(2)] == [root + 1, root + 2]
    assert vm.slot(C.E_OV + C.K_PREV) == -1
    key(C.K_NEXT)
    assert rows()[0] == C.NODES + C.E_ROWS and vm.slot(C.E_OV + C.K_PREV) >= 0
    key(C.K_PREV)
    # 선택은 데이터를 바꾸지 않는다
    before = graph()
    press(vm.slot(C.E_OV + C.K_CHILD))
    assert vm.slot(C.UI_E_NODE) == root + 2 and graph() == before and vm.slot(C.UI_E_DIRTY) == 0
    assert vm.slot(C.E_VAL + C.K_PARENT) == root

    # 모든 조작 버튼은 게임 기본 버튼이고 부모·대상은 가운데 정렬되며 겹치지 않는다
    assert not any(x[0] == vm.o['create_button_overlay'] for x in load), '글자 버튼 금지'
    check_sizes(vm, load)
    check_overlap(vm, [vm.slot(C.E_OV + k) for k in list(range(C.E_ROWS)) + list(range(C.K_ADD, C.K_BACK + 1)) + list(range(C.K_CHILD, C.K_CHILD + C.E_CHILDREN))])
    assert vm.pos[vm.slot(C.E_OV + C.K_PARENT)][0] == 524
    def child_pos():
        return [vm.pos[vm.slot(C.E_OV + C.K_CHILD + j)] for j in range(C.E_CHILDREN) if vm.slot(C.E_OV + C.K_CHILD + j) >= 0]
    assert child_pos() == [(524, 268), (524, 224)]
    base = C.G_NODE_BASE + (vm.slot(C.UI_E_NODE) - 1) * C.G_NODE_STRIDE + C.N_CHILD
    saved_children = [vm.slot(base + j) for j in range(4)]
    vm.slots[base + 1], vm.slots[base + 2], vm.slots[base + 3] = 0, 0, 0
    draw()
    assert child_pos() == [(524, 268)]
    vm.slots[base + 1], vm.slots[base + 2] = saved_children[1], C.WIRED + 1
    draw()
    assert child_pos() == [(524, 268), (524, 224), (524, 180)]
    vm.slots[base + 3] = C.WIRED + 2
    draw()
    assert child_pos() == [(524, 268), (524, 224), (524, 180), (524, 136)]
    for j in range(4):
        vm.slots[base + j] = saved_children[j]
    draw()

    # 필터: 말단만, 분기점만
    def all_rows():
        out = []
        while True:
            out += rows()
            if vm.slot(C.E_OV + C.K_NEXT) < 0:
                break
            key(C.K_NEXT)
        while vm.slot(C.UI_E_PAGE) > 0:
            key(C.K_PREV)
        return out
    every = all_rows()
    key(C.K_FILTER), key(C.K_FILTER)
    assert vm.slot(C.UI_E_FILTER) == 2
    leaves = all_rows()
    assert leaves and all(not any(vm.slot(C.G_NODE_BASE + p * C.G_NODE_STRIDE + C.N_CHILD + k) for k in range(4)) for p in leaves)
    key(C.K_FILTER)
    branches = all_rows()
    assert len(leaves) + len(branches) == len(every) == C.NODES
    key(C.K_FILTER)
    assert vm.slot(C.UI_E_FILTER) == 0 and all_rows() == every
    key(C.K_FILTER)
    assert all_rows() == [], '모두 Root에서 닿으면 미연결 없음'
    key(C.K_FILTER), key(C.K_FILTER), key(C.K_FILTER)
    draw()

    # 이름 검색: 입력만으로는 다시 그리지 않고, 찾기를 눌러야 걸러진다. 대소문자 무시, 필터와 함께 적용
    for p in every:
        vm.names[POOL + p] = 'Pendor Knight' if p in every[3:6] else 'Footman'
    vm.strs[0] = 'knight'
    assert press(vm.slot(C.E_OV + C.K_SEARCH)) == [] and vm.names[SEARCH] == 'knight'
    key(C.K_SEARCH_GO)
    assert sorted(all_rows()) == sorted(every[3:6]) and vm.slot(C.UI_E_PAGE) == 0
    key(C.K_FILTER), key(C.K_FILTER)
    assert all(p in every[3:6] for p in all_rows())
    key(C.K_FILTER), key(C.K_FILTER)
    vm.strs[0] = 'nothing'
    press(vm.slot(C.E_OV + C.K_SEARCH)), key(C.K_SEARCH_GO)
    assert all_rows() == []
    vm.strs[0] = ''
    press(vm.slot(C.E_OV + C.K_SEARCH)), key(C.K_SEARCH_GO)
    assert all_rows() == every
    vm.strs[0] = 'knight'
    press(vm.slot(C.E_OV + C.K_SEARCH)), key(C.K_SEARCH_GO)
    assert sorted(all_rows()) == sorted(every[3:6])
    key(C.K_SEARCH_CLEAR)
    assert not vm.names[SEARCH] and all_rows() == every, '지우기 버튼'
    press(vm.slot(C.E_OV + C.K_SEARCH))
    vm.run('pctf_e_open', 1)
    draw()
    assert not vm.names[SEARCH] and all_rows() == every, '편집기를 새로 열면 검색어를 비운다'

    # 변경이 없으면 뒤로는 바로 이동
    assert key(C.K_BACK) == [TREES]

    # 노드 추가: 미소속만 목록, 추가 후 선택·변경 표시
    vm.run('pctf_e_open', 1)
    draw()
    r = C.WIRED
    key(C.K_ADD)
    assert rows()[0] == C.WIRED and vm.slot(C.E_OV + C.K_ADD) == -1
    key(C.K_CANCEL)
    assert graph() == before and vm.slot(C.UI_E_MODE) == C.E_NORMAL
    key(C.K_ADD)
    row(r)
    assert n(r, C.N_OWNER) == 2 and vm.slot(C.UI_E_NODE) == r + 1 and vm.slot(C.UI_E_DIRTY) == 1

    # 연결: 자기 제외, 순환 거부(모드 유지), 성공 시 대상 선택
    to_first()
    press(vm.slot(C.E_OV))      # 루트 선택
    assert vm.slot(C.UI_E_NODE) == root + 1
    key(C.K_LINK)
    assert root not in rows()
    vm.msgs = []
    # Root의 자식 슬롯 2개가 남아 있어 r과 연결 가능
    for _ in range(3):
        if r in rows():
            break
        key(C.K_NEXT)
    row(r)
    assert vm.slot(C.UI_E_NODE) == r + 1 and n(r, C.N_PARENTS) == 1 and 'e_linked' in vm.msgs
    assert vm.slot(C.UI_E_PAGE) == 3, '선택 노드가 있는 쪽 유지'
    key(C.K_LINK)
    listed = []
    while True:
        listed += rows()
        if vm.slot(C.E_OV + C.K_NEXT) < 0:
            break
        key(C.K_NEXT)
    assert root not in listed and r not in listed, 'Root와 자기 자신은 후보가 아니다'
    key(C.K_CANCEL)
    assert vm.slot(C.UI_E_PAGE) == 3, '취소 뒤 선택 노드의 쪽으로 복귀'
    # 말단의 분리, 부모가 있는 노드의 Root 지정은 화면에 들어가지 않는다
    vm.msgs = []
    key(C.K_UNLINK)
    assert 'e_no_children' in vm.msgs and vm.slot(C.UI_E_MODE) == C.E_NORMAL
    vm.msgs = []
    key(C.K_ROOT)
    assert 'e_root_has_parent' in vm.msgs and vm.slot(C.UI_E_MODE) == C.E_NORMAL

    # 조상은 연결 후보에서 빠지고 이미 연결된 대상도 빠진다
    vm.run('pctf_e_ancestors', C.NODES + 8)
    marks = {p for p in range(C.POOL) if vm.slot(C.G_WORK + p) == 1}
    assert marks == {C.NODES + 8, C.NODES + 3, C.NODES + 1, C.NODES}, marks

    # 변경 보호: 머무르기, 버리기
    assert key(C.K_BACK) == [EDITOR] and vm.slot(C.UI_E_MODE) == C.E_LEAVE
    assert vm.slot(C.E_OV + C.K_ADD) == -1
    key(C.K_CANCEL)
    assert vm.slot(C.UI_E_MODE) == C.E_NORMAL and n(r, C.N_OWNER) == 2
    key(C.K_BACK)
    assert key(C.K_DISCARD) == [TREES] and graph() == original and vm.slot(C.UI_E_DIRTY) == 0

    # 적용 뒤에는 버려도 적용분이 유지된다
    vm.run('pctf_e_open', 1)
    draw()
    key(C.K_ADD)
    row(r)
    key(C.K_APPLY)
    assert vm.slot(C.UI_E_DIRTY) == 0
    applied = graph()
    to_first()
    press(vm.slot(C.E_OV))
    key(C.K_LINK)
    for _ in range(3):
        if r in rows():
            break
        key(C.K_NEXT)
    row(r)
    assert graph() != applied
    key(C.K_BACK)
    key(C.K_DISCARD)
    assert graph() == applied

    # 제거 확인창: 취소 무변경, 확인 시 선택 해제
    vm.run('pctf_e_open', 1)
    draw()
    for _ in range(3):
        if r in rows():
            break
        key(C.K_NEXT)
    row(r)
    key(C.K_REMOVE)
    assert vm.slot(C.E_OV + C.K_ADD) == -1 and rows() == []
    key(C.K_CANCEL)
    assert n(r, C.N_OWNER) == 2
    key(C.K_REMOVE)
    key(C.K_OK)
    assert n(r, C.N_OWNER) == 0 and vm.slot(C.UI_E_NODE) == 0 and vm.slot(C.UI_E_DIRTY) == 1
    vm.msgs = []
    assert all(vm.slot(C.E_OV + k) == -1 for k in (C.K_LINK, C.K_UNLINK, C.K_ROOT, C.K_TROOP, C.K_REMOVE)), 'I217 선택이 없으면 대상 작업 숨김'
    assert vm.slot(C.E_OV + C.K_ADD) >= 0 and vm.slot(C.UI_E_MODE) == C.E_NORMAL, '선택 없이도 노드 추가 가능'

    # 적용 전 로드는 편집을 되돌린다
    vm.simulate_reload()
    assert graph() == applied and vm.slot(C.UI_E_DIRTY) == 0

    # 병종 편집: 공방 선택 위치로 변환
    vm.run('pctf_e_open', 1)
    draw()
    press(vm.slot(C.E_OV + 3))
    p = vm.slot(C.UI_E_NODE) - 1
    assert key(C.K_TROOP) == [WS] and (vm.slot(C.UI_TREE), vm.slot(C.UI_NODE)) == (p // C.NODES, p % C.NODES)

    # 분리와 Root 지정
    vm.run('pctf_g_add', 2, r)
    vm.run('pctf_e_open', 2)
    draw()
    assert vm.slot(C.E_OV + C.K_ROOT) >= 0
    key(C.K_UNLINK)
    first = rows()[0]
    row(first)
    assert n(first, C.N_PARENTS) == 0 and vm.slot(C.UI_E_DIRTY) == 1
    row(first)
    assert vm.slot(C.UI_E_NODE) == first + 1
    key(C.K_ROOT)
    key(C.K_CANCEL)
    assert vm.slot(C.G_TREE_BASE + 2) == 2 * C.NODES + 1
    key(C.K_ROOT)
    key(C.K_OK)
    assert vm.slot(C.G_TREE_BASE + 2) == first + 1 and vm.slot(C.UI_E_MODE) == C.E_NORMAL

    # 적용 없이 닫힌 편집은 다음 진입 때 되돌린다
    vm.run('pctf_e_open', 2)
    assert vm.slot(C.G_TREE_BASE + 2) == 2 * C.NODES + 1 and vm.slot(C.UI_E_DIRTY) == 0

    # 전체 초기화 뒤 남은 변경 표시가 시드를 덮어쓰지 않는다
    vm.slots[C.UI_E_DIRTY] = 1
    vm.run('pctf_reset')
    assert vm.slot(C.UI_E_DIRTY) == 0


def preset_tests():
    NAMES, TITLES, PNAMES = 3000, 3100, 3200
    vm = VM()
    ctx = dict(data=tagged('trp', DATA), pool=POOL, holders=HOLDERS, item_count=ITEMS, sample_items=SAMPLE,
               main_party=0, q=vm.q, sid=vm.sid, ek_body=5, ek_foot=6, starter=STARTER, excluded=EXCLUDED,
               wardrobe=tagged('trp', WARDROBE), dummy=tagged('trp', DUMMY), player=tagged('trp', 0),
               equip_menu=tagged('menu', 386), tree_names=tagged('trp', NAMES), preset_titles=tagged('trp', TITLES),
               preset_names=tagged('trp', PNAMES))
    vm.scripts = C.build_scripts(vm.o, ctx)
    vm.run('pctf_initialize')

    def n(p, f):
        return vm.slot(C.G_NODE_BASE + p * C.G_NODE_STRIDE + f)

    def shape(tree):
        nodes = sorted(p for p in range(C.POOL) if n(p, C.N_OWNER) == tree + 1)
        idx = {p: i for i, p in enumerate(nodes)}
        root = vm.slot(C.G_TREE_BASE + tree) - 1
        edges = sorted((idx[p], idx[n(p, C.N_CHILD + k) - 1]) for p in nodes for k in range(4) if n(p, C.N_CHILD + k))
        return len(nodes), idx[root], edges

    # 저장: 이름·유형·장비·능력치
    vm.run('pctf_sample_edit')
    vm.slots[C.PROFILE_BASE + 1 * C.PROFILE_STRIDE + C.F_TYPE] = 4
    vm.stats[(POOL + 2, 'a', 0)] = 33
    vm.stats[(POOL + 2, 'p', 6)] = 180
    vm.names[NAMES] = '트리 1'
    vm.run('pctf_p_save', 0, 1)
    assert vm.regs[0] == C.P_OK and vm.slot(C.PS_BASE + C.PS_STRIDE) == 1
    assert vm.names[TITLES + 1] == '트리 1' and vm.names[PNAMES + C.PRESET_NODES] == 'sample_name'
    # 불러오기: 빈 트리 필요, 같은 모양으로 생성
    vm.run('pctf_p_load', 1, 7)
    assert vm.regs[0] == C.P_E_NOT_EMPTY
    vm.run('pctf_p_load', 2, 7)
    assert vm.regs[0] == C.P_E_EMPTY_SLOT
    vm.run('pctf_t_clear', 7)
    vm.run('pctf_p_load', 1, 7)
    assert vm.regs[0] == C.P_OK
    assert shape(7) == shape(0)
    new = sorted(p for p in range(C.POOL) if n(p, C.N_OWNER) == 8)
    assert vm.names[POOL + new[0]] == 'sample_name' and field(vm, new[1], C.F_TYPE) == 4
    assert vm.equip[POOL + new[0]] == SAMPLE and vm.stats[(POOL + new[2], 'a', 0)] == 33
    assert vm.stats[(POOL + new[2], 'p', 6)] == 180, '프리셋 화기 숙련'
    assert C.PN_STRIDE == 4 + 1 + 1 + C.EQUIP_SLOTS + 19, '프리셋 간격을 바꾸면 세이브의 프리셋이 밀린다'
    vm.run('pctf_validate')
    assert vm.regs[0] == 0
    # 노드가 40개를 넘거나 빈 트리는 저장하지 않는다
    for p in [p for p in range(C.POOL) if n(p, C.N_OWNER) == 0][:10]:
        vm.run('pctf_g_add', 0, p)
    vm.run('pctf_p_save', 0, 2)
    assert vm.regs[0] == C.P_E_TOO_MANY and vm.slot(C.PS_BASE + 2 * C.PS_STRIDE) == 0
    vm.run('pctf_t_clear', 6)
    vm.run('pctf_p_save', 6, 2)
    assert vm.regs[0] == C.P_E_EMPTY_TREE
    vm.run('pctf_p_delete', 1)
    assert vm.slot(C.PS_BASE + C.PS_STRIDE) == 0

    # 설정: 기본 모집 비용은 트리 비용이 없을 때 쓰인다
    vm.run('pctf_r_cost', 0)
    assert vm.regs[0] == C.R_DEFAULT_COST
    vm.slots[C.SET_COST] = 30
    vm.run('pctf_r_cost', 0)
    assert vm.regs[0] == 30
    vm.slots[C.SET_COST] = -1
    vm.run('pctf_r_cost', 0)
    assert vm.regs[0] == 0
    vm.slots[C.R_BASE + 1] = 70
    vm.run('pctf_r_cost', 0)
    assert vm.regs[0] == 70


def rest_tests():
    vm = VM()
    vm.run('pctf_initialize')

    def n(p, f):
        return vm.slot(C.G_NODE_BASE + p * C.G_NODE_STRIDE + f)

    # 장비 편집 취소: 보관본으로 되돌리고, 보관본이 없으면 실패를 전파하지 않는다
    vm.run('pctf_eq_cancel')
    vm.run('pctf_sample_edit')
    before = [field(vm, 0, C.F_EQUIP + k) for k in range(C.EQUIP_SLOTS)]
    vm.run('pctf_eq_begin', 0)
    vm.slots[C.PROFILE_BASE + C.F_EQUIP] = 0
    vm.run('pctf_eq_cancel')
    assert [field(vm, 0, C.F_EQUIP + k) for k in range(C.EQUIP_SLOTS)] == before and vm.slot(C.EQ_SNAP) == 0
    vm.run('pctf_eq_begin', 0)
    vm.slots[C.PROFILE_BASE + C.F_EQUIP] = 0
    vm.run('pctf_eq_end')
    vm.run('pctf_eq_cancel')
    assert field(vm, 0, C.F_EQUIP) == 0, '적용 뒤 취소는 아무것도 하지 않는다'
    vm.slots[C.EQ_SNAP], vm.slots[C.EQ_SNAP + 1] = 1, 1
    vm.slots[C.UI_E_DIRTY] = 0
    vm.simulate_reload()
    assert vm.slot(C.EQ_SNAP) == 0, '로드 때 미적용 장비 편집을 되돌린다'

    # 트리 비우기와 복제
    vm.slots[C.R_BASE + 7 * C.R_STRIDE] = 1
    vm.run('pctf_t_clone', 0, 7)
    assert vm.regs[0] == C.T_E_NOT_EMPTY
    vm.run('pctf_t_clear', 7)
    assert all(n(p, C.N_OWNER) != 8 for p in range(C.POOL)) and vm.slot(C.G_TREE_BASE + 7) == 0
    assert vm.slot(C.R_BASE + 7 * C.R_STRIDE) == 0
    vm.run('pctf_t_clone', 0, 0)
    assert vm.regs[0] == C.T_E_SAME
    vm.stats[(POOL + 1, 'a', 0)] = 30
    vm.run('pctf_t_clone', 0, 7)
    assert vm.regs[0] == C.T_OK
    src = [p for p in range(C.POOL) if n(p, C.N_OWNER) == 1]
    dst = [p for p in range(C.POOL) if n(p, C.N_OWNER) == 8]
    assert len(src) == len(dst) == C.NODES
    mapping = {p: vm.slot(C.CLONE_MAP + p) - 1 for p in src}
    for p in src:
        q = mapping[p]
        kids = sorted(mapping[n(p, C.N_CHILD + k) - 1] for k in range(4) if n(p, C.N_CHILD + k))
        assert sorted(n(q, C.N_CHILD + k) - 1 for k in range(4) if n(q, C.N_CHILD + k)) == kids
    assert vm.slot(C.G_TREE_BASE + 7) == mapping[0] + 1
    assert vm.names[POOL + mapping[0]] == vm.names[POOL + 0], '프로필 이름 복사'
    assert vm.stats[(POOL + mapping[1], 'a', 0)] == 30, '능력치 복사'
    vm.run('pctf_g_check', 7)
    assert (vm.regs[0], vm.regs[1], vm.regs[2]) == (0, 0, 0)
    vm.run('pctf_validate')
    assert vm.regs[0] == 0
    vm.run('pctf_t_clear', 6)
    free = [p for p in range(C.POOL) if n(p, C.N_OWNER) == 0]
    for p in free[:25]:
        vm.run('pctf_g_add', 3, p)              # 남는 Pool을 28개로 줄인다.
    vm.run('pctf_t_clone', 7, 6)
    assert vm.regs[0] == C.T_E_POOL and all(n(p, C.N_OWNER) != 7 for p in range(C.POOL)), 'Pool 부족이면 아무것도 바꾸지 않는다'


def tree_count_tests():
    WS, MAIN, TREES, EDITOR, RECRUIT, CHECK, PRESET, SETTINGS = 0, 1, 2, 3, 6, 7, 9, 10
    vm = VM()
    ctx = dict(data=tagged('trp', DATA), pool=POOL, q=vm.q, sid=vm.sid, main_party=0, player=tagged('trp', 0))
    vm.run('pctf_initialize')

    def n(p, f):
        return vm.slot(C.G_NODE_BASE + p * C.G_NODE_STRIDE + f)

    def count(d):
        vm.run('pctf_t_count', d)
        return vm.regs[0], vm.regs[1]

    # 1~20 범위, 마지막 트리가 비어 있어야 줄어든다
    assert vm.slot(C.S_TREES) == C.TREES
    for k in range(C.TREES + 1, C.MAX_TREES + 1):
        assert count(1) == (0, k)
    assert count(1) == (1, C.MAX_TREES)
    free = [p for p in range(C.POOL) if n(p, C.N_OWNER) == 0]
    vm.run('pctf_g_add', 19, free[0])
    assert vm.regs[0] == C.G_OK
    vm.run('pctf_g_set_root', 19, free[0])
    vm.slots[C.R_BASE + 19 * C.R_STRIDE] = 1
    vm.run('pctf_validate')
    assert vm.regs[0] == 0
    vm.slots[C.ACTIVE_TREE], vm.slots[C.UI_R_TREE], vm.slots[C.UI_S10_TREE], vm.slots[C.UI_T_PAGE] = 20, 19, 18, 2
    assert count(-1) == (2, C.MAX_TREES) and vm.slot(C.S_TREES) == C.MAX_TREES
    vm.run('pctf_t_clear', 19)
    vm.slots[C.R_BASE + 19 * C.R_STRIDE + 1] = 70
    vm.names[3500 + 19] = 'Custom'
    assert count(-1) == (0, 19)
    assert vm.slot(C.R_BASE + 19 * C.R_STRIDE + 1) == 0 and vm.names[3500 + 19] == 'ws_tree', '다시 늘려도 예전 비용·이름이 살아나지 않는다'
    assert (vm.slot(C.ACTIVE_TREE), vm.slot(C.UI_R_TREE), vm.slot(C.UI_S10_TREE), vm.slot(C.UI_T_PAGE)) == (0, 0, 18, 0)
    assert vm.slot(C.R_BASE + 19 * C.R_STRIDE) == 0 and vm.slot(C.G_TREE_BASE + 19) == 0
    vm.run('pctf_g_add', 19, free[0])
    assert vm.regs[0] == C.G_E_RANGE, '사용 트리 수 밖은 거부'
    while vm.slot(C.S_TREES) > C.TREES:
        assert count(-1)[0] == 0
    assert count(-1) == (2, C.TREES), '기본 트리는 노드가 있어 줄일 수 없다'
    for t in range(1, C.TREES):
        vm.run('pctf_t_clear', t)
    for k in range(C.TREES - 1, 0, -1):
        assert count(-1) == (0, k)
    assert count(-1) == (1, 1)
    vm.simulate_reload()
    assert vm.slot(C.S_TREES) == 1 and vm.slot(C.S_STATE) == C.STATE_VALID
    vm.run('pctf_reset')
    assert vm.slot(C.S_TREES) == C.TREES and all(vm.slot(C.G_TREE_BASE + t) == 0 for t in range(C.TREES, C.MAX_TREES))

    # v4 세이브: 모집 설정을 새 구역으로 옮긴다
    old = VM()
    old.run('pctf_initialize')
    old.slots[C.S_VERSION] = 4
    for k in range(C.TREES * C.R_STRIDE):
        old.slots[C.OLD_R_BASE + k] = 100 + k
        old.slots[C.R_BASE + k] = 0
    old.slots[C.G_TREE_BASE + 12] = 5
    old.names[3600 + 2] = 'Old Name'
    old.simulate_reload()
    assert old.names[3500 + 2] == 'Old Name' and old.names[(3500 + 2, 'pl')] == 'Old Name', '트리 이름을 새 구역으로 복사'
    assert old.slot(C.S_VERSION) == C.VERSION and old.slot(C.S_STATE) == C.STATE_VALID
    assert [old.slot(C.R_BASE + k) for k in range(C.TREES * C.R_STRIDE)] == [100 + k for k in range(C.TREES * C.R_STRIDE)]
    assert all(old.slot(C.OLD_R_BASE + k) == 0 for k in range(C.TREES * C.R_STRIDE)) and old.slot(C.G_TREE_BASE + 12) == 0

    # 목록 쪽 넘김: 트리 12개 -> 2쪽
    vm.run('pctf_reset')
    for _ in range(4):
        count(1)

    def ui(build, base, keys, screen):
        load, event = build

        def draw():
            vm.next_ov = 0
            for k in range(keys):
                vm.slots[base + k] = -1
            vm.block(load, 0, len(load), {}, [])

        def key(k):
            ov = vm.slot(base + k)
            assert ov >= 0, f'버튼 {k} 없음'
            vm.opened = []
            vm.trigger = ov
            vm.block(event, 0, len(event), {}, [])
            if vm.opened and vm.opened[-1] == screen:
                draw()
            return vm.opened
        draw()
        return draw, key

    vm.slots[C.UI_T_PAGE] = 0
    draw, key = ui(C.build_recruit(vm.o, ctx, RECRUIT, MAIN), C.R_OV, C.R_KEYS, RECRUIT)
    assert all(vm.slot(C.R_OV + j) >= 0 for j in range(8)) and vm.slot(C.R_OV + C.K_R_PAGE) >= 0
    key(C.K_R_PAGE)
    assert vm.slot(C.UI_R_TREE) == C.TREE_ROWS, 'I185 모집의 다음 쪽 첫 행과 상세 일치'
    assert vm.slot(C.UI_T_PAGE) == 1 and [vm.slot(C.R_OV + j) >= 0 for j in range(8)] == [True] * 4 + [False] * 4
    key(2)
    assert vm.slot(C.UI_R_TREE) == 10
    assert vm.slot(C.R_OV + C.K_R_PAGE) == -1 and vm.slot(C.R_OV + C.K_R_PREV) >= 0, '마지막 쪽에는 다음 버튼이 없다'
    key(C.K_R_PREV)
    assert vm.slot(C.UI_R_TREE) == 0, '모집 이전 쪽 첫 행'
    assert vm.slot(C.UI_T_PAGE) == 0 and vm.slot(C.R_OV + C.K_R_PREV) == -1
    draw, key = ui(C.build_check(vm.o, ctx, CHECK, MAIN, EDITOR), C.C_OV, C.C_KEYS, CHECK)
    key(C.K_C_PAGE)
    assert key(1) == [EDITOR] and vm.slot(C.UI_S10_TREE) == 9
    vm.slots[C.UI_T_PAGE] = 0
    ctx['tree_names'] = tagged('trp', 3000)
    draw, key = ui(C.build_presets(vm.o, ctx, PRESET, MAIN), C.P_OV, C.P_KEYS, PRESET)
    key(C.K_P_PAGE)
    assert vm.slot(C.UI_P_TREE) == C.TREE_ROWS
    key(3)
    assert vm.slot(C.UI_P_TREE) == 11

    # 트리 8개 이하면 쪽 버튼이 없다
    for _ in range(4):
        count(-1)
    vm.slots[C.UI_T_PAGE] = 0
    draw, key = ui(C.build_recruit(vm.o, ctx, RECRUIT, MAIN), C.R_OV, C.R_KEYS, RECRUIT)
    assert vm.slot(C.R_OV + C.K_R_PAGE) == -1
    vm.run('pctf_t_clear', 7)
    count(-1)
    draw()
    assert [vm.slot(C.R_OV + j) >= 0 for j in range(8)] == [True] * 7 + [False]

    # S60: 트리 수 버튼
    draw, key = ui(C.build_settings(vm.o, ctx, SETTINGS, MAIN), C.SET_OV, C.SET_KEYS, SETTINGS)
    vm.msgs = []
    key(C.K_SET_TREE_UP)
    assert vm.slot(C.S_TREES) == 8 and 'set_tree_done' in vm.msgs
    vm.run('pctf_g_add', 7, [p for p in range(C.POOL) if n(p, C.N_OWNER) == 0][0])
    key(C.K_SET_TREE_DOWN)
    assert vm.slot(C.S_TREES) == 8 and 'set_tree_busy' in vm.msgs

    # S10: 쪽 넘김 버튼과 행 -> 트리 번호
    for _ in range(4):
        count(1)
    _, _, tload, tevent = C.build_core_screens(vm.o, ctx, MAIN, TREES, WS, tagged('menu', 77))
    vm.slots[C.UI_T_PAGE] = 0
    vm.next_ov = 0
    vm.block(tload, 0, len(tload), {}, [])
    page_ov = vm.slot(C.UI_SCREEN_OV + C.S10_PAGE)
    assert page_ov >= 0
    vm.opened, vm.trigger = [], page_ov
    vm.block(tevent, 0, len(tevent), {}, [])
    assert vm.slot(C.UI_T_PAGE) == 1 and vm.opened == [TREES]
    vm.next_ov = 0
    vm.block(tload, 0, len(tload), {}, [])
    assert vm.slot(C.UI_S10_TREE) == C.TREE_ROWS
    vm.opened, vm.trigger = [], vm.slot(C.UI_SCREEN_OV + 1)
    vm.block(tevent, 0, len(tevent), {}, [])
    assert vm.slot(C.UI_S10_TREE) == 9
    C.check_slot_ranges()


def mvp_tests():
    WS, MAIN, EDITOR, STATS, RECRUIT, CHECK = 0, 1, 3, 5, 6, 7
    vm = VM()
    ctx = dict(data=tagged('trp', DATA), pool=POOL, q=vm.q, sid=vm.sid, main_party=0, player=tagged('trp', 0))
    vm.run('pctf_initialize')

    def ui(build, base, keys):
        load, event = build

        def draw():
            vm.next_ov = 0
            vm.block(load, 0, len(load), {}, [])

        def key(k):
            ov = vm.slot(base + k)
            assert ov >= 0, f'버튼 {k} 없음'
            vm.opened = []
            vm.trigger = ov
            vm.block(event, 0, len(event), {}, [])
            if vm.opened and vm.opened[-1] in (STATS, RECRUIT, CHECK):
                draw()
            return vm.opened
        draw()
        check_sizes(vm, load)
        return draw, key

    # S22: 버퍼 편집, 한계, 되돌리기, 적용, 변경 보호
    p = 7
    vm.run('pctf_s_open', p)
    stats_build = C.build_stats(vm.o, ctx, STATS, WS)
    event_s = stats_build[1]
    draw, key = ui(stats_build, C.S_OV, C.S_KEYS)
    key(7)                                      # 힘 +1
    assert vm.slot(C.S_BUF) == 6 and vm.slot(C.UI_S_DIRTY) == 1 and (POOL + p, 'a', 0) not in vm.stats
    key(C.K_S_REVERT)
    assert vm.slot(C.S_BUF) == 5 and vm.slot(C.UI_S_DIRTY) == 0
    key(C.K_S_TAB + 1)
    for _ in range(3):
        key(7)                                  # 한손 +10 x3
    vm.msgs = []
    for _ in range(3):
        key(0)
    key(0), key(0), key(0)
    assert vm.slot(C.S_BUF + 4) == 0 and 's_limit' in vm.msgs, '최소값 아래로 내려가지 않는다'
    # 화기 숙련(2026-12-02): 숙련 탭의 7번째 줄, 버퍼 19, 숫자 상자 7개
    FA = len(C.STAT_ROWS)
    assert C.STAT_ALL[FA][:3] == (1, 6, '화기') and FA in dict(C.STAT_TABS)['숙련']
    assert all(vm.slot(C.S_OV + C.K_S_NUM + i) >= 0 for i in range(7)), '숙련 탭 숫자 상자 7개'
    before = vm.slot(C.S_BUF + FA)
    key(6 + 7)                                 # 화기 +10
    assert vm.slot(C.S_BUF + FA) == before + 10 and vm.slot(C.S_BUF + 4) == 0
    key(6)                                     # 화기 -10
    assert vm.slot(C.S_BUF + FA) == before
    # 숫자 상자: 플레이어 수준 상한(속성 999, 숙련 999, 스킬 15), 다시 그리지 않음
    box = vm.slot(C.S_OV + C.K_S_NUM)
    assert vm.boxes[box] == (0, C.PROF_MAX + 1) and vm.vals[box] == 0
    vm.opened, vm.trigger, vm.trigger2 = [], box, 777
    vm.block(event_s, 0, len(event_s), {}, [])
    assert vm.slot(C.S_BUF + 4) == 777 and vm.slot(C.UI_S_DIRTY) == 1 and vm.opened == []
    key(C.K_S_REVERT)
    key(C.K_S_TAB)
    box = vm.slot(C.S_OV + C.K_S_NUM)
    assert vm.boxes[box] == (3, C.ATTR_MAX + 1) and vm.vals[box] == 5
    vm.trigger, vm.trigger2 = box, 999
    vm.block(event_s, 0, len(event_s), {}, [])
    vm.msgs = []
    key(7)
    assert vm.slot(C.S_BUF) == 999 and 's_limit' in vm.msgs, '속성 최대 999'
    key(C.K_S_TAB + 2)
    box = vm.slot(C.S_OV + C.K_S_NUM)
    assert vm.boxes[box] == (0, C.SKILL_MAX + 1)
    vm.trigger, vm.trigger2 = box, 15
    vm.block(event_s, 0, len(event_s), {}, [])
    key(7)
    assert vm.slot(C.S_BUF + 10) == 15, '스킬 최대 15'
    vm.trigger, vm.trigger2 = box, 0
    vm.block(event_s, 0, len(event_s), {}, [])
    key(7)                                      # 강철 피부 +1
    key(C.K_S_APPLY)
    assert vm.stats[(POOL + p, 'a', 0)] == 999 and vm.stats[(POOL + p, 's', 36)] == 1 and vm.slot(C.UI_S_DIRTY) == 0
    vm.slots[C.S_BUF + len(C.STAT_ROWS)] = 230
    vm.run('pctf_s_apply')
    assert vm.stats[(POOL + p, 'p', 6)] == 230, '화기 숙련 적용'
    vm.run('pctf_s_open', p)
    assert vm.slot(C.S_BUF + len(C.STAT_ROWS)) == 230, '화기 숙련 읽기'
    key(7)
    assert key(C.K_S_BACK) == [STATS] and vm.slot(C.UI_S_MODE) == 1
    assert key(C.K_S_LEAVE_DISCARD) == [WS] and vm.stats[(POOL + p, 's', 36)] == 1

    C.check_slot_ranges()
    # S30~S32: 꺼짐, Root 없음, 확인창, 골드·빈자리 검사, 실제 모집
    vm.stacks, vm.gold, vm.capacity = [], 1000, 30
    draw, key = ui(C.build_recruit(vm.o, ctx, RECRUIT, MAIN), C.R_OV, C.R_KEYS)
    key(C.K_R_DO), key(C.K_R_CONFIRM)
    assert 'r_err1' in vm.msgs and vm.stacks == [] and vm.gold == 1000
    key(C.K_R_TOGGLE)
    assert vm.slot(C.R_BASE) == 1
    for _ in range(4):
        key(C.K_R_QTY_UP)
    key(C.K_R_COST_DOWN)                        # 50 -> 40
    key(C.K_R_DO)
    assert vm.slot(C.UI_R_MODE) == 1 and vm.slot(C.R_OV + C.K_R_TOGGLE) == -1
    key(C.K_R_CANCEL)
    assert vm.stacks == [] and vm.slot(C.UI_R_MODE) == 0
    key(C.K_R_DO), key(C.K_R_CONFIRM)
    assert vm.stacks == [[POOL, 5, 0, 0]] and vm.gold == 800 and 'r_done' in vm.msgs
    vm.gold = 100
    key(C.K_R_DO)
    assert vm.slot(C.UI_R_MODE) == 0 and 'r_err4' in vm.msgs and vm.gold == 100
    assert vm.slot(C.UI_R_QTY) == 2, '잔액이 100이면 단가 40은 2명까지만 표시'
    vm.gold, vm.capacity = 1000, 1
    key(C.K_R_DO)
    assert vm.slot(C.UI_R_MODE) == 0 and 'r_err3' in vm.msgs and vm.stacks == [[POOL, 5, 0, 0]]
    assert vm.slot(C.UI_R_QTY) == 1, 'I178 남은 자리 1명보다 큰 수량은 남기지 않는다'
    key(C.K_R_QTY_UP)
    assert vm.slot(C.UI_R_QTY) == 1, '더하기도 정원 제한'
    vm.gold, vm.capacity = 130, 30
    key(C.K_R_QTY_MAX)
    assert vm.slot(C.UI_R_QTY) == 3, '소지금 130, 1명 40 -> 최대 3'
    vm.gold, vm.capacity = 1000, 2
    key(C.K_R_QTY_MAX)
    assert vm.slot(C.UI_R_QTY) == 2, '빈자리 2'
    vm.capacity = 0
    key(C.K_R_QTY_MAX)
    assert vm.slot(C.UI_R_QTY) == 0, 'F03 빈자리 0'
    key(C.K_R_DO)
    assert vm.slot(C.UI_R_MODE) == 0 and vm.gold == 1000
    vm.gold, vm.capacity = 39, 1
    key(C.K_R_QTY_MAX)
    assert vm.slot(C.UI_R_QTY) == 0, 'F03 한 명 비용 미달'
    vm.gold = 40
    key(C.K_R_QTY_MAX)
    assert vm.slot(C.UI_R_QTY) == 1
    vm.gold, vm.capacity = 1000, 2
    key(C.K_R_COST_UP100)
    vm.run('pctf_r_cost', 0)
    assert vm.regs[0] == 140
    key(C.K_R_COST_DOWN100)
    for _ in range(10):
        key(C.K_R_COST_DOWN)
    vm.run('pctf_r_cost', 0)
    assert vm.regs[0] == 0, '비용 0 설정'
    vm.slots[C.G_TREE_BASE + 3] = 0
    key(3), key(C.K_R_TOGGLE)
    assert 'r_err2' in vm.msgs and vm.slot(C.R_BASE + 3 * C.R_STRIDE) == 0
    assert key(C.K_R_BACK) == [MAIN]

    # S50: 트리 편집 이동, 다시 검사
    draw, key = ui(C.build_check(vm.o, ctx, CHECK, MAIN, EDITOR), C.C_OV, C.C_KEYS)
    assert key(2) == [EDITOR] and vm.slot(C.UI_S10_TREE) == 2
    assert key(C.K_C_BACK) == [MAIN]


def upgrade_tests():
    MAIN, UP = 1, 4
    vm = VM()
    ctx = dict(data=tagged('trp', DATA), pool=POOL, q=vm.q, sid=vm.sid, main_party=0, player=tagged('trp', 0))
    load, event = C.build_upgrade(vm.o, ctx, UP, MAIN)
    vm.run('pctf_initialize')
    src, a, b = 0, 1, 2
    vm.stacks = [[5, 3, 0, 0], [POOL + src, 10, 2, 6], [POOL + b, 4, 0, 0]]
    vm.gold = 1000
    vm.levels[POOL + src] = 7      # 1명당 20디나르

    def draw():
        vm.next_ov = 0
        vm.block(load, 0, len(load), {}, [])

    def press(ov):
        vm.opened = []
        vm.trigger = ov
        vm.block(event, 0, len(event), {}, [])
        if UP in vm.opened:
            draw()
        return vm.opened

    def key(k):
        ov = vm.slot(C.U_OV + k)
        assert ov >= 0, f'버튼 {k} 없음'
        return press(ov)

    # 비용 구간
    for level, cost in ((1, 10), (5, 10), (6, 20), (10, 20), (15, 40), (20, 80), (25, 120), (30, 160), (31, 200)):
        vm.levels[POOL + 9] = level
        vm.run('pctf_u_cost', 9)
        assert vm.regs[0] == cost, (level, vm.regs[0])

    draw()
    # Pool 병종만 목록에 나온다
    assert [vm.slot(C.U_VAL + k) for k in range(C.U_ROWS) if vm.slot(C.U_OV + k) >= 0] == [src, b]
    assert vm.slot(C.U_OV + C.K_U_DO) == -1
    check_sizes(vm, load)
    press(vm.slot(C.U_OV))
    assert vm.slot(C.UI_U_TROOP) == src + 1 and vm.slot(C.UI_U_TARGET) == a + 1, '첫 대상 자동 선택'
    assert [vm.slot(C.U_VAL + C.K_U_TARGET + j) for j in range(2)] == [a, b]
    press(vm.slot(C.U_OV + C.K_U_TARGET + 1))
    assert vm.slot(C.UI_U_TARGET) == b + 1
    # 수량 한계: 승급 가능 6, 건강 8, 소지금 50명분 -> 6
    key(C.K_U_MAX)
    assert vm.slot(C.UI_U_QTY) == 6
    key(C.K_U_PLUS)
    assert vm.slot(C.UI_U_QTY) == 6, '최대 초과 금지'
    for _ in range(8):
        key(C.K_U_MINUS)
    assert vm.slot(C.UI_U_QTY) == 1
    key(C.K_U_PLUS), key(C.K_U_PLUS)
    assert vm.slot(C.UI_U_QTY) == 3
    key(C.K_U_DO)
    assert vm.gold == 940 and 'u_done' in vm.msgs
    assert [x for x in vm.stacks if x[0] == POOL + src] == [[POOL + src, 7, 2, 3]], '건강한 병력만 이동, 승급 가능 차감'
    assert [x[1] for x in vm.stacks if x[0] == POOL + b] == [7]

    # 소지금 부족은 수량을 줄이고, 0이면 아무것도 바꾸지 않는다
    vm.gold = 19
    before = [list(x) for x in vm.stacks]
    vm.run('pctf_u_do', src, b, 1)
    assert vm.regs[0] == C.U_E_GOLD and vm.stacks == before and vm.gold == 19, '원인: 소지금'
    vm.gold = 1000
    # 연결되지 않은 대상, 파티에 없는 병종, 수량 초과 거부
    vm.run('pctf_u_do', src, 30, 1)
    assert vm.regs[0] == C.U_E_EDGE and vm.stacks == before
    vm.run('pctf_u_do', 40, 81, 1)
    assert vm.regs[0] == C.U_E_STACK
    vm.run('pctf_u_do', src, b, 4)
    assert vm.regs[0] == C.U_E_UPG and vm.stacks == before and vm.gold == 1000, '원인: 승급 가능 수(7명 중 3)'
    stack = next(x for x in vm.stacks if x[0] == POOL + src)
    stack[3] = 7
    vm.run('pctf_u_do', src, b, 6)
    assert vm.regs[0] == C.U_E_HEALTHY and vm.gold == 1000, '원인: 건강한 인원(부상 2명)'
    stack[3] = 3
    before = [list(x) for x in vm.stacks]

    # 전원 승급하면 스택이 사라지고 선택이 해제된다
    vm.stacks = [[POOL + src, 2, 0, 2]]
    vm.slots[C.UI_U_TARGET] = b + 1
    draw()
    key(C.K_U_MAX)
    key(C.K_U_DO)
    assert [x[0] for x in vm.stacks] == [POOL + b] and vm.slot(C.UI_U_TROOP) == 0

    # 말단은 승급 버튼이 없다
    leaf = 30
    vm.stacks = [[POOL + leaf, 5, 0, 5]]
    vm.slots[C.UI_U_TROOP] = leaf + 1
    draw()
    assert vm.slot(C.U_OV + C.K_U_DO) == -1
    assert key(C.K_U_BACK) == [MAIN]


def s10_graph_tests():
    WS, MAIN, TREES = 0, 1, 2
    vm = VM()
    ctx = dict(data=tagged('trp', DATA), pool=POOL, q=vm.q, sid=vm.sid)
    _, _, load, event = C.build_core_screens(vm.o, ctx, MAIN, TREES, WS, tagged('menu', 77))
    vm.run('pctf_initialize')
    moved, reserve = 5, C.WIRED
    vm.run('pctf_g_remove', moved)
    vm.run('pctf_g_add', 0, reserve)
    for p in (moved, reserve):
        vm.strs[1] = 'custom'
        vm.run('pctf_set_name', p)
    vm.block(load, 0, len(load), {}, [])
    assert vm.regs[2] == C.NODES and vm.regs[3] == 1, '노드·편집 수는 Graph 소속 기준'
    for k in range(C.TREES + 6):
        vm.slots[C.UI_SCREEN_OV + k] = 100 + k
    vm.slots[C.UI_DIALOG] = 1
    vm.trigger = 100 + C.S10_OK
    vm.block(event, 0, len(event), {}, [])
    assert field(vm, reserve, C.F_EDITED) == 0, '트리에 넣은 예비 병종도 초기화'
    assert field(vm, moved, C.F_EDITED) == 1, '트리에서 뺀 병종은 유지'
    vm.slots[C.G_TREE_BASE] = 0
    vm.block(load, 0, len(load), {}, [])
    assert vm.strs[1] == 'none', 'Root 없음 표시'


def screen_tests():
    WS, MAIN, TREES, BACK_MENU = 0, 1, 2, 77
    vm = VM()
    ctx = dict(data=tagged('trp', DATA), pool=POOL, q=vm.q, sid=vm.sid)
    _, main_event, _, tree_event = C.build_core_screens(vm.o, ctx, MAIN, TREES, WS, tagged('menu', BACK_MENU))
    vm.run('pctf_initialize')
    for k in range(C.TREES + 11):
        vm.slots[C.UI_SCREEN_OV + k] = 100 + k
    for t in range(C.MAX_TREES):                # 그리기 없이 누르므로 보이는 트리 목록을 전체로 둔다.
        vm.slots[C.T_MAP + t] = t
    for k in range(C.T_KEYS):
        vm.slots[C.T_OV + k] = -1

    def click(event, key):
        vm.opened, vm.closed, vm.menu = [], False, None
        vm.trigger = 100 + key
        vm.block(event, 0, len(event), {}, [])
        return vm.opened

    # S01 이동과 읽기 전용 검증
    vm.slots[C.UI_DIALOG] = 1
    assert click(main_event, C.S01_TREES) == [TREES] and vm.slot(C.UI_DIALOG) == 0
    assert click(main_event, C.S01_WORKSHOP) == [WS]
    before = dict(vm.slots)
    assert click(main_event, C.S01_VALIDATE) == [MAIN] and vm.slots == before
    assert click(main_event, C.S01_CAMP) == [] and vm.closed and vm.menu == BACK_MENU

    # 데이터 오류면 하위 화면을 열지 않는다
    vm.slots[C.S_STATE] = C.STATE_INVALID
    assert click(main_event, C.S01_TREES) == [] and click(main_event, C.S01_WORKSHOP) == []
    vm.slots[C.S_STATE] = C.STATE_VALID

    # 활성 트리: 지정하면 트리 관리 진입 시 선택된다
    vm.slots[C.UI_S10_TREE] = 5
    click(tree_event, C.S10_ACTIVE)
    assert vm.slot(C.ACTIVE_TREE) == 6 and 's10_activated' in vm.msgs
    vm.slots[C.UI_S10_TREE] = 0
    assert click(main_event, C.S01_TREES) == [TREES] and vm.slot(C.UI_S10_TREE) == 5
    vm.slots[C.ACTIVE_TREE] = 0

    # S10 선택은 게임 데이터를 바꾸지 않는다
    before = dict(vm.slots)
    assert click(tree_event, 3) == [TREES] and vm.slot(C.UI_S10_TREE) == 3
    assert {k: v for k, v in vm.slots.items() if k != C.UI_S10_TREE} == \
           {k: v for k, v in before.items() if k != C.UI_S10_TREE}

    # 확인창: 취소는 무변경, 배경 버튼은 무시, 확인은 선택 트리만 초기화
    inside, outside = 3 * C.NODES + 4, 2 * C.NODES + 4
    for p in (inside, outside):
        vm.strs[1] = 'custom'
        vm.run('pctf_set_name', p)
    assert click(tree_event, C.S10_RESET) == [TREES] and vm.slot(C.UI_DIALOG) == 1
    saved = dict(vm.slots)
    assert click(tree_event, 5) == [] and click(tree_event, C.S10_BACK) == [] and vm.slots == saved
    assert click(tree_event, C.S10_CANCEL) == [TREES] and vm.slot(C.UI_DIALOG) == 0
    assert field(vm, inside, C.F_EDITED) == 1
    click(tree_event, C.S10_RESET)
    assert click(tree_event, C.S10_OK) == [TREES] and vm.slot(C.UI_DIALOG) == 0
    assert field(vm, inside, C.F_EDITED) == 0 and field(vm, outside, C.F_EDITED) == 1

    # 공방으로 선택 트리를 넘기고 뒤로 돌아간다
    assert click(tree_event, C.S10_OPEN) == [WS] and (vm.slot(C.UI_TREE), vm.slot(C.UI_NODE)) == (3, 0)
    assert click(tree_event, C.S10_BACK) == [MAIN]


def workshop_tests():
    vm = VM()
    ctx = dict(data=tagged('trp', DATA), pool=POOL, holders=HOLDERS, q=vm.q, sid=vm.sid, equip_menu=tagged('menu', 386))
    _, event = C.build_workshop(vm.o, ctx, 0)
    start, duration = vm.o['start_presentation'], vm.o['presentation_set_duration']
    assert sum(x[0] == duration for x in event) == 0, '장비 편집도 화면을 닫지 않고 장비 편집기(S23)를 바로 연다'
    for before, after in zip(event, event[1:]):
        assert not (before[0] == duration and after[0] == start), '재시작 앞에 종료 연산을 두면 화면이 닫힌다'
    vm.run('pctf_initialize')
    # 선택 위치 -> Pool 번호 (TC-101)
    for tree, node, want in ((0, 0, 0), (2, 5, 67), (7, 30, 247), (8, 0, 248), (8, 21, 269)):
        vm.slots[C.UI_TREE], vm.slots[C.UI_NODE] = tree, node
        vm.run('pctf_selected')
        assert vm.regs[0] == want, (tree, node, vm.regs[0])

    # 이름만 고친 병종은 재로드 때 기본 장비를 지우지 않는다 (TC-103)
    vm.strs[1] = 'custom'
    vm.run('pctf_set_name', 5)
    assert vm.names[POOL + 5] == 'custom' and vm.names[HOLDERS + 5] == 'custom'
    vm.simulate_reload()
    assert vm.names[POOL + 5] == 'custom' and POOL + 5 not in vm.equip

    # 유형 저장과 범위 검증 (TC-102, TC-106)
    type_slot = C.PROFILE_BASE + 5 * C.PROFILE_STRIDE + C.F_TYPE
    vm.slots[type_slot] = 9
    vm.run('pctf_validate')
    assert vm.regs[0] == 0
    vm.slots[type_slot] = 10
    vm.run('pctf_validate')
    assert vm.regs[0] > 0
    vm.slots[type_slot] = 3

    # 복제 (TC-104): 이름·유형·장비가 복사되고 트리 위치는 유지된다
    vm.run('pctf_sample_edit')
    # 2026-12-02 사용자 지적: 능력치(속성·숙련·스킬, 화기 포함)도 복사한다
    src_stats = {(POOL, 'aps'[r[0]], r[1]): 3 + 11 * g for g, r in enumerate(C.STAT_ALL)}    # 편집 화면의 능력치 전부(화기 포함)
    vm.stats.update(src_stats)
    vm.run('pctf_clone', 0, 40)
    assert all(vm.stats.get((POOL + 40, k, i)) == v for (_, k, i), v in src_stats.items()), '복제는 능력치도 복사'
    assert vm.names[POOL + 40] == 'sample_name' and vm.names[HOLDERS + 40] == 'sample_name'
    assert vm.equip[POOL + 40] == SAMPLE and field(vm, 40, C.F_EQUIP_SET) == 1
    assert (field(vm, 40, C.F_TREE), field(vm, 40, C.F_NODE)) == (2, 10)
    vm.run('pctf_validate')
    assert vm.regs[0] == 0
    vm.simulate_reload()
    assert vm.names[POOL + 40] == 'sample_name' and vm.equip[POOL + 40] == SAMPLE

    # 병과: PCTF 유형을 따른다(엔진 기본은 원거리 보장 플래그 때문에 모두 궁수), 직접 고른 병과가 있으면 그것
    for typ, want in ((3, 0), (4, 1), (5, 1), (6, 2), (7, 2), (8, 3), (9, 0)):
        vm.slots[type_slot] = typ
        vm.classes[POOL + 5] = 1 - (want == 1)
        vm.simulate_reload()
        assert vm.classes[POOL + 5] == want, (typ, vm.classes[POOL + 5])
    vm.slots[C.CLS_BASE + 5] = 2      # 직접 고른 궁수
    vm.slots[type_slot] = 7
    vm.simulate_reload()
    assert vm.classes[POOL + 5] == 1
    vm.run('pctf_clone', 5, 42)
    assert vm.slot(C.CLS_BASE + 42) == 2 and vm.classes[POOL + 42] == 1, '복제는 병과도 복사'
    vm.run('pctf_reset_troop', 42)
    assert vm.slot(C.CLS_BASE + 42) == 0 and vm.classes[POOL + 42] == 0, '초기화는 유형(신병) 병과로'
    vm.slots[C.CLS_BASE + 5] = 0
    vm.slots[type_slot] = 3

    # 장비를 고치지 않은 원본의 복제본은 기본 장비를 받는다
    vm.run('pctf_clone', 5, 41)
    assert vm.equip[POOL + 41] == STARTER and field(vm, 41, C.F_EQUIP_SET) == 0 and field(vm, 41, C.F_TYPE) == 3

    # 개별 초기화 (TC-105): 다른 병종과 트리 위치는 유지된다
    vm.run('pctf_reset_troop', 40)
    assert field(vm, 40, C.F_EDITED) == 0 and field(vm, 40, C.F_EQUIP_SET) == 0
    assert field(vm, 40, C.F_EQUIP) == 0 and vm.equip[POOL + 40] == STARTER
    assert vm.names[POOL + 40] == 'dflt_hi' and vm.names[HOLDERS + 40] == 'dflt_hi'     # 노드 10은 두 자리
    assert (field(vm, 40, C.F_TREE), field(vm, 40, C.F_NODE)) == (2, 10)
    assert field(vm, 0, C.F_EDITED) == 1
    vm.run('pctf_reset_troop', C.WIRED + 12)
    assert vm.names[POOL + C.WIRED + 12] == 'dflt_res_hi'

    # 전체 초기화는 편집된 병종의 이름과 장비도 되돌린다 (TC-003)
    vm.run('pctf_reset')
    assert vm.equip[POOL] == STARTER and vm.names[POOL] == 'dflt_lo'
    vm.run('pctf_validate')
    assert vm.regs[0] == 0

    # v1 세이브 이전: 기존 편집 표시를 장비 표시로 옮긴다
    old = VM()
    old.run('pctf_initialize')
    old.slots[C.S_VERSION] = 1
    old.slots[C.PROFILE_BASE + C.F_EDITED] = 1
    for j, item in enumerate(SAMPLE):
        old.slots[C.PROFILE_BASE + C.F_EQUIP + j] = item + 1
    old.names[HOLDERS] = 'old_name'
    old.names[(HOLDERS, 'pl')] = 'old_name'
    old.simulate_reload()
    assert old.slot(C.S_VERSION) == C.VERSION and old.slot(C.S_ENABLED) == 1
    assert field(old, 0, C.F_EQUIP_SET) == 1 and old.equip[POOL] == SAMPLE and old.names[POOL] == 'old_name'
    # v1·v2의 앞 칸 저장이 v3의 착용 칸으로 옮겨진다
    assert [field(old, 0, C.F_EQUIP + ek) for ek in (0, 1, 2, 4, 5, 6)] == [1191, 1470, 0, 823, 542, 749]
    equipment_tests()
    link_tests()
    equip_editor_tests()


def ws_list_tests():
    """S20 공방 목록: 탭·트리·유형·프로필 필터, 검색, 30개 쪽, 다른 화면에서 열 때 선택."""
    WS, MAIN, TREES = 0, 1, 2
    vm = VM()
    ctx = dict(data=tagged('trp', DATA), pool=POOL, holders=HOLDERS, q=vm.q, sid=vm.sid, equip_menu=tagged('menu', 386),
               tree_names=tagged('trp', 3500), search_ws=tagged('trp', 3991), search_trees=tagged('trp', 3992),
               ws_name_buf=tagged('trp', 3994), player=tagged('trp', 0))
    load, event = C.build_workshop(vm.o, ctx, WS)
    vm.names[3991] = vm.names[3992] = vm.names[3990] = 'PCTF_Search'     # 병종 파일의 기본 이름
    vm.run('pctf_initialize')
    assert not vm.names[3991] and not vm.names[3992] and not vm.names[3990], '진입 때 검색어를 비운다'
    vm.slots[C.WS_NAME_SET], vm.slots[C.WS_EDIT_POOL], vm.names[3994] = 1, 5, 'typed'
    vm.simulate_reload()
    assert (vm.slot(C.WS_NAME_SET), vm.slot(C.WS_EDIT_POOL)) == (0, 0) and not vm.names[3994], '로드 뒤 공방 입력 상태도 푼다'
    vm.names[3991] = 'kept'
    vm.run('pctf_initialize')
    assert vm.names[3991] == 'kept', '장비 편집에서 메뉴로 돌아와도 검색어 유지'
    vm.names[3991] = 'PCTF_Search'
    vm.simulate_reload()
    assert not vm.names[3991], '로드 뒤에는 다시 비운다'
    for p in range(C.POOL):
        vm.names[POOL + p] = f'troop {p:03d}'
    for t in range(C.MAX_TREES):
        vm.names[3500 + t] = f'tree {t + 1}'

    def draw():
        vm.next_ov, vm.items, vm.vals = 0, {}, {}
        vm.block(load, 0, len(load), {}, [])

    def fire(ov, value=0):
        assert ov >= 0
        vm.opened, vm.trigger, vm.trigger2 = [], ov, value
        vm.block(event, 0, len(event), {}, [])
        if WS in vm.opened:
            draw()
        return vm.opened

    def wk(k, value=0):
        return fire(vm.slot(C.WS_OV + k), value)

    def listing():
        ov = vm.slot(C.UI_OVERLAY + C.OV_NODE)
        return vm.items[ov] if ov >= 0 else []

    def selected():
        vm.run('pctf_selected')
        return vm.regs[0]

    draw()
    check_sizes(vm, load)
    assert vm.items[vm.slot(C.WS_OV + C.WK_FTREE)] == ['ws_all_trees'] + [f'tree {t + 1}' for t in range(C.TREES)]
    assert len(listing()) == C.WS_ROWS and listing()[0] == 'troop 000' and selected() == 0
    # 30개 쪽 넘김
    wk(C.WK_NEXT)
    assert vm.slot(C.WS_PAGE) == 1 and listing()[0] == 'troop 030' and selected() == 30
    fire(vm.slot(C.UI_OVERLAY + C.OV_NODE), 5)
    assert selected() == 35
    wk(C.WK_PREV)
    assert selected() == 0 and vm.slot(C.WS_OV + C.WK_PREV) == -1
    # 탭: 트리 소속 / 미소속
    fire(vm.slot(C.UI_OVERLAY + C.OV_TREE), 2)
    assert len([p for p in range(C.POOL) if vm.slot(C.G_NODE_BASE + p * C.G_NODE_STRIDE + C.N_OWNER) == 0]) == C.RESERVED
    assert listing()[0] == f'troop {C.WIRED:03d}' and selected() == C.WIRED
    fire(vm.slot(C.UI_OVERLAY + C.OV_TREE), 1)
    assert listing()[0] == 'troop 000'
    # 트리 필터: Graph 소속 기준(옮긴 병종 반영)
    vm.run('pctf_g_remove', 40)
    vm.run('pctf_t_count', 1)
    vm.run('pctf_g_add', 8, 40)
    draw()
    wk(C.WK_FTREE, 9)
    assert listing() == ['troop 040'] and selected() == 40
    wk(C.WK_FTREE, 2)
    assert 'troop 040' not in listing() and len(listing()) == C.NODES - 1
    # 유형·프로필 필터
    wk(C.WK_FTREE, 0)
    fire(vm.slot(C.UI_OVERLAY + C.OV_TREE), 0)
    vm.slots[C.PROFILE_BASE + 7 * C.PROFILE_STRIDE + C.F_TYPE] = 4
    wk(C.WK_FTYPE, 5)
    want = [f'troop {p:03d}' for p in range(C.POOL) if vm.slot(C.PROFILE_BASE + p * C.PROFILE_STRIDE + C.F_TYPE) == 4][:C.WS_ROWS]
    assert 'troop 007' in listing() and listing() == want
    wk(C.WK_FTYPE, 0)
    vm.strs[1] = 'troop 012'
    vm.run('pctf_set_name', 12)
    wk(C.WK_FPROF, 1)
    assert listing() == ['troop 012']
    wk(C.WK_FPROF, 2)
    assert 'troop 012' not in listing() and len(listing()) == C.WS_ROWS
    wk(C.WK_FPROF, 0)
    # 검색: 입력만으로는 바뀌지 않고 찾기로 적용, 지우기로 해제
    vm.strs[0] = 'TROOP 25'
    assert wk(C.WK_SEARCH) == [] and vm.names[3991] == 'TROOP 25'
    wk(C.WK_FIND)
    assert listing() == [f'troop {p:03d}' for p in range(250, 260)]
    vm.strs[0] = 'nothing'
    wk(C.WK_SEARCH), wk(C.WK_FIND)
    assert vm.slot(C.UI_OVERLAY + C.OV_NODE) == -1 and vm.slot(C.UI_OVERLAY + C.OV_EQUIP) == -1, '결과가 없으면 동작 버튼 없음'
    assert vm.slot(C.UI_OVERLAY + C.OV_CLOSE) >= 0
    wk(C.WK_CLEAR)
    assert not vm.names[3991] and len(listing()) == C.WS_ROWS
    # 트리 수를 줄이면 트리 필터가 풀린다
    wk(C.WK_FTREE, 9)
    vm.run('pctf_t_clear', 8)
    vm.run('pctf_t_count', -1)
    assert vm.slot(C.WS_FTREE) == 0

    # 이름·유형 입력은 적용 전까지 보관되고, 다시 그려도 남으며, 적용·되돌리기·다른 병종 선택으로 정리된다
    wk(C.WK_FTREE, 0), wk(C.WK_FPROF, 0)
    fire(vm.slot(C.UI_OVERLAY + C.OV_TREE), 0)
    p0 = selected()
    type_slot = C.PROFILE_BASE + p0 * C.PROFILE_STRIDE + C.F_TYPE
    old_type, old_name = vm.slot(type_slot), vm.names[POOL + p0]
    vm.strs[0] = old_name
    fire(vm.slot(C.UI_OVERLAY + C.OV_BOX))
    assert vm.slot(C.WS_EDIT_POOL) == 0 and vm.slot(C.WS_OV + C.WK_REVERT) == -1, 'F05 같은 이름에는 경고 없음'
    vm.strs[0] = 'New Name'
    vm.slots[C.CLS_BASE + p0] = 2       # 파티 화면에서 고른 궁수는 유형을 적용하면 풀린다
    vm.classes[POOL + p0] = 1
    assert fire(vm.slot(C.UI_OVERLAY + C.OV_BOX)) == [] and vm.names[3994] == 'New Name'
    undo = vm.slot(C.WS_OV + C.WK_REVERT)
    assert undo >= 0 and vm.names[POOL + p0] == old_name, 'F05 이름만 고쳐도 취소 가능'
    vm.strs[0] = 'New Name'
    fire(vm.slot(C.UI_OVERLAY + C.OV_BOX))
    assert vm.slot(C.WS_OV + C.WK_REVERT) == undo, 'F05 중복 버튼 없음'
    # F05 이름 입력 직후 다른 곳을 클릭하지 않고 나가는 순서.
    def leave():
        assert fire(vm.slot(C.UI_OVERLAY + C.OV_CLOSE)) == [WS], 'F05 초안 확인 전에 메인으로 이탈'
        assert vm.slot(C.WS_DIALOG) == C.WS_LEAVE and vm.slot(C.UI_OVERLAY + C.OV_CLOSE) == -1
        assert vm.slot(C.WS_OV + C.WK_CANCEL) >= 0 and vm.slot(C.WS_OV + C.WK_OK) >= 0

    leave()
    assert wk(C.WK_CANCEL) == [WS] and vm.slot(C.WS_DIALOG) == 0
    assert vm.slot(C.WS_NAME_SET) == 1 and vm.names[3994] == 'New Name'
    assert vm.names[POOL + p0] == old_name and vm.slot(type_slot) == old_type
    leave()
    assert wk(C.WK_OK) == [MAIN] and vm.slot(C.WS_DIALOG) == 0
    assert vm.slot(C.WS_EDIT_POOL) == vm.slot(C.WS_TYPE_BUF) == vm.slot(C.WS_NAME_SET) == 0
    assert vm.names[POOL + p0] == old_name and vm.slot(type_slot) == old_type
    draw()
    assert fire(vm.slot(C.UI_OVERLAY + C.OV_CLOSE)) == [MAIN], '변경 없이는 바로 복귀'
    draw()
    vm.strs[0] = 'New Name'
    fire(vm.slot(C.UI_OVERLAY + C.OV_BOX))
    fire(vm.slot(C.UI_OVERLAY + C.OV_TYPE), 6)
    leave()
    wk(C.WK_CANCEL)
    assert vm.slot(type_slot) == old_type and vm.names[POOL + p0] == old_name, '적용 전에는 저장하지 않는다'
    assert vm.slot(C.WS_OV + C.WK_REVERT) >= 0 and vm.vals[vm.slot(C.UI_OVERLAY + C.OV_TYPE)] == 6
    assert vm.names[3994] == 'New Name', '유형을 바꿔 다시 그려도 이름 입력이 남는다'
    fire(vm.slot(C.UI_OVERLAY + C.OV_APPLY))
    assert vm.slot(type_slot) == 6 and vm.names[POOL + p0] == 'New Name' and 'ws_applied' in vm.msgs
    assert vm.classes[POOL + p0] == 2 and vm.slot(C.CLS_BASE + p0) == 0, '유형 기병 -> 병과 기병'
    assert vm.slot(C.WS_OV + C.WK_REVERT) == -1 and vm.slot(C.WS_EDIT_POOL) == 0
    vm.msgs = []
    fire(vm.slot(C.UI_OVERLAY + C.OV_APPLY))
    assert 'ws_nothing' in vm.msgs
    fire(vm.slot(C.UI_OVERLAY + C.OV_TYPE), 2)
    wk(C.WK_REVERT)
    assert vm.slot(type_slot) == 6 and vm.slot(C.WS_TYPE_BUF) == 0, '되돌리기'
    fire(vm.slot(C.UI_OVERLAY + C.OV_TYPE), 2)
    fire(vm.slot(C.UI_OVERLAY + C.OV_NODE), 3)
    assert vm.slot(C.WS_TYPE_BUF) == 0 and 'ws_discarded' in vm.msgs and vm.slot(type_slot) == 6, '다른 병종을 고르면 입력을 버린다'
    # 붙여넣기·초기화는 확인창을 거친다
    fire(vm.slot(C.UI_OVERLAY + C.OV_NODE), 0)
    p0 = selected()
    fire(vm.slot(C.UI_OVERLAY + C.OV_SRC))
    fire(vm.slot(C.UI_OVERLAY + C.OV_NODE), 4)
    p1 = selected()
    fire(vm.slot(C.UI_OVERLAY + C.OV_PASTE))
    assert vm.slot(C.WS_DIALOG) == 1 and vm.names[POOL + p1] != vm.names[POOL + p0]
    assert vm.slot(C.UI_OVERLAY + C.OV_NODE) == -1 and vm.slot(C.WS_OV + C.WK_OK) >= 0, '확인창에는 실행·취소만'
    wk(C.WK_CANCEL)
    assert vm.slot(C.WS_DIALOG) == 0 and vm.names[POOL + p1] != vm.names[POOL + p0]
    fire(vm.slot(C.UI_OVERLAY + C.OV_PASTE)), wk(C.WK_OK)
    assert vm.names[POOL + p1] == vm.names[POOL + p0] and 'ws_cloned' in vm.msgs
    fire(vm.slot(C.UI_OVERLAY + C.OV_RESET))
    assert vm.slot(C.WS_DIALOG) == 2 and vm.names[POOL + p1] == vm.names[POOL + p0]
    wk(C.WK_OK)
    assert 'ws_was_reset' in vm.msgs and vm.slot(C.WS_DIALOG) == 0

    # 최근 결과 줄: 이벤트 알림을 보관하고 다음 그리기에서 한 번 보인 뒤 비운다
    sload, sevent = C.with_status(vm.o, dict(ctx, status_holder=tagged('trp', 3993)), load, event)
    assert sload[0][0] == vm.o['set_fixed_point_multiplier']
    dm = [k for k, op_ in enumerate(sevent) if op_[0] == vm.o['display_message']]
    assert dm and all(sevent[k + 2][0] == vm.o['troop_set_name'] for k in dm)
    ov70 = C.local(70)      # 상태 줄 글자의 겹침 번호(이벤트 첫머리에서 슬롯으로 읽는다)
    assert sevent[2:4] == [(vm.o['troop_get_slot'], ov70, ctx['data'], C.UI_STATUS_OV), (vm.o['overlay_set_text'], ov70, vm.q['blank'])], sevent[:4]
    assert all(sevent[k + 3] == (vm.o['overlay_set_text'], ov70, vm.q['status_line']) for k in dm), '알림마다 왼쪽 위 줄도 바꾼다'
    n_show = len(sload) - len(load) + 1     # 화면 앞머리의 한 줄(set_fixed_point_multiplier) + 상태 줄
    for text in ('done', ''):               # 보관이 비어 있어도 줄 글자를 만든다(이벤트가 바꿀 겹침)
        vm.names[3993] = text
        vm.next_ov = 0
        vm.block(sload[:n_show], 0, n_show, {}, [])
        assert vm.next_ov == 1 and vm.labels[0][2] == text and not vm.names[3993], ('한 번 보이고 비운다', vm.next_ov, vm.labels.get(0))
    vm.names[3993] = 'stale'
    vm.block(sevent[:4], 0, 4, {}, [])
    assert not vm.names[3993], '이벤트는 먼저 이전 알림을 비운다'
    try:
        C.with_status(vm.o, dict(ctx, status_holder=tagged('trp', 3993)), load, [(vm.o['assign'], ov70, 1)])
        raise AssertionError('상태 줄 지역 변수를 쓰는 이벤트를 받음')
    except SystemExit:
        pass

    # 트리 관리에서 공방 열기: 그 트리의 Root를 고르고 트리 필터를 건다
    _, _, tload, tevent = C.build_core_screens(vm.o, ctx, MAIN, TREES, WS, tagged('menu', 77))
    vm.slots[C.UI_S10_TREE] = 2
    vm.slots[C.UI_DIALOG] = 0
    vm.next_ov = 0
    vm.block(tload, 0, len(tload), {}, [])
    vm.opened, vm.trigger = [], vm.slot(C.UI_SCREEN_OV + C.S10_OPEN)
    vm.block(tevent, 0, len(tevent), {}, [])
    assert vm.opened == [WS] and vm.slot(C.WS_FTREE) == 3 and selected() == 2 * C.NODES
    draw()
    assert len(listing()) == C.WS_ROWS and vm.slot(C.WS_OV + C.WK_NEXT) >= 0, '트리 하나 31개는 두 쪽'
    assert vm.vals[vm.slot(C.UI_OVERLAY + C.OV_NODE)] == 0 and listing()[0] == 'troop 062'


def tree_filter_tests():
    """S10 트리 관리: 보기(전체·정상·문제)와 이름 검색, 결과에 맞춘 행 -> 트리 번호."""
    WS, MAIN, TREES = 0, 1, 2
    vm = VM()
    ctx = dict(data=tagged('trp', DATA), pool=POOL, q=vm.q, sid=vm.sid, tree_names=tagged('trp', 3500),
               search_trees=tagged('trp', 3992), search_ws=tagged('trp', 3991))
    _, main_event, tload, tevent = C.build_core_screens(vm.o, ctx, MAIN, TREES, WS, tagged('menu', 77))
    vm.run('pctf_initialize')
    for t in range(C.MAX_TREES):
        vm.names[3500 + t] = f'Tree {t + 1}'
    vm.names[3500 + 4] = 'Royal Knights'
    for _ in range(2):
        vm.run('pctf_t_count', 1)

    def draw():
        vm.next_ov = 0
        for k in range(C.T_KEYS):
            vm.slots[C.T_OV + k] = -1
        vm.block(tload, 0, len(tload), {}, [])

    def fire(ov):
        vm.opened, vm.trigger = [], ov
        vm.block(tevent, 0, len(tevent), {}, [])
        if TREES in vm.opened:
            draw()

    def shown():
        return [vm.slot(C.T_MAP + k) for k in range(vm.slot(C.T_SHOWN))]

    draw()
    assert shown() == list(range(10))
    fire(vm.slot(C.T_OV + C.TK_FILTER))
    assert vm.slot(C.T_FILTER) == 1 and shown() == list(range(8)), '정상: 비어 있지 않고 손상 없음'
    fire(vm.slot(C.T_OV + C.TK_FILTER))
    assert shown() == [8, 9], '문제·빈 트리'
    fire(vm.slot(C.UI_SCREEN_OV + 1))
    assert vm.slot(C.UI_S10_TREE) == 9, '걸러진 목록의 두 번째 행은 트리 10'
    fire(vm.slot(C.T_OV + C.TK_FILTER))
    assert vm.slot(C.T_FILTER) == 0
    vm.strs[0] = 'royal'
    fire(vm.slot(C.T_OV + C.TK_SEARCH))
    fire(vm.slot(C.T_OV + C.TK_FIND))
    assert shown() == [4]
    fire(vm.slot(C.UI_SCREEN_OV + 0))
    assert vm.slot(C.UI_S10_TREE) == 4
    vm.strs[0] = 'zzz'
    fire(vm.slot(C.T_OV + C.TK_SEARCH)), fire(vm.slot(C.T_OV + C.TK_FIND))
    assert shown() == [] and vm.slot(C.UI_SCREEN_OV + 0) == -1
    fire(vm.slot(C.T_OV + C.TK_CLEAR))
    assert not vm.names[3992] and len(shown()) == 10
    # S01에서 들어오면 보기·검색을 비운다
    vm.slots[C.T_FILTER] = 2
    vm.names[3992] = 'abc'
    for k in range(10):
        vm.slots[C.UI_SCREEN_OV + k] = 100 + k
    vm.opened, vm.trigger = [], 100 + C.S01_TREES
    vm.block(main_event, 0, len(main_event), {}, [])
    assert vm.opened == [TREES] and vm.slot(C.T_FILTER) == 0 and not vm.names[3992]

    # 고른 트리가 걸러진 목록에 없으면 첫 줄로 옮기고, 보이는 트리가 없으면 동작 버튼을 숨긴다
    vm.slots[C.UI_S10_TREE] = 9
    vm.slots[C.UI_T_PAGE] = 0
    vm.slots[C.T_FILTER] = 1
    draw()
    assert vm.slot(C.UI_S10_TREE) == 0 and vm.slot(C.UI_SCREEN_OV + C.S10_CLEAR) >= 0
    vm.names[3992] = 'zzz'
    draw()
    assert vm.slot(C.UI_SCREEN_OV + C.S10_CLEAR) == -1 and vm.slot(C.UI_SCREEN_OV + C.S10_BACK) >= 0
    vm.names[3992] = ''
    vm.slots[C.T_FILTER] = 0


def shared_tests():
    """세이브 A에서 바꾼 트리·병종·설정이 공용 파일을 거쳐 세이브 B에 적용되는지 본다."""
    FILES = {}
    a = VM(FILES)
    a.run('pctf_initialize')
    assert 'x_auto_loaded' not in a.msgs, '공용 파일이 없으면 아무것도 하지 않는다'
    a.run('pctf_sample_edit')                                   # Pool 0: 이름·장비
    a.strs[1] = '공유 기사'
    a.run('pctf_set_name', 7)                                   # Pool 7: 이름
    a.stats[(POOL + 3, 'a', 0)] = 77                            # Pool 3: 힘, 무기 숙련, 스킬
    a.stats[(POOL + 3, 'p', 2)] = 450
    a.stats[(POOL + 3, 's', 36)] = 12
    a.stats[(POOL + 3, 'p', 6)] = 333
    a.run('pctf_t_count', 1)                                    # 트리 수 8 -> 9
    a.slots[C.SET_COST] = 120
    a.slots[C.R_BASE + 2 * C.R_STRIDE] = 1
    a.strs[7] = '근위 트리'
    a.names[3500 + 2] = '근위 트리'
    a.names[PRESET_TITLES + 1] = '내 프리셋'
    a.run('pctf_g_remove', 2 * C.NODES + 30)                    # 트리 3에서 노드 하나 빼기
    a.run('pctf_validate')
    assert a.regs[0] == 0
    a.run('pctf_x_export', 0)
    assert a.regs[0] == 1 and 'pctfshared' in FILES
    data = FILES['pctfshared']
    assert data['magic'] == C.MAGIC and data['version'] == C.VERSION and data['pool'] == C.POOL
    assert all(v != 0 for k, v in data.items() if k.startswith('i')), '0은 쓰지 않는다'
    assert data['f3'] == 333 and sum(k.startswith('a') for k in data) == C.POOL * 19 and sum(k.startswith('f') for k in data) == C.POOL, '화기는 키 f, a 번호는 19 간격 그대로'

    b = VM(FILES)                                                    # 다른 세이브 로드
    b.run('wse_savegame_loaded')
    assert 'x_auto_loaded' in b.msgs and b.slot(C.S_STATE) == C.STATE_VALID
    for lo, hi in C.SHARED_RANGES:
        for k in range(lo, hi):
            assert b.slot(k) == a.slot(k), ('슬롯', k, a.slot(k), b.slot(k))
    assert b.slot(C.S_TREES) == 9 and b.slot(C.SET_COST) == 120
    assert b.names[POOL] == 'sample_name' and b.names[(POOL, 'pl')] == 'sample_name'
    assert b.names[POOL + 7] == '공유 기사' and b.names[HOLDERS + 7] == '공유 기사'
    assert b.equip[POOL] == SAMPLE and b.equip[POOL + 7] == STARTER
    assert b.stats[(POOL + 3, 'a', 0)] == 77 and b.stats[(POOL + 3, 'p', 2)] == 450 and b.stats[(POOL + 3, 's', 36)] == 12
    assert b.names[3500 + 2] == '근위 트리' and b.names[PRESET_TITLES + 1] == '내 프리셋'
    assert b.stats[(POOL + 3, 'p', 6)] == 333, '공용 파일 화기 숙련'
    old = {k: v for k, v in data.items() if not k.startswith('f')}      # 화기 이전 파일
    FILES['old'] = old
    b.stats[(POOL + 3, 'p', 6)] = 44
    saved, FILES['pctfshared'] = FILES['pctfshared'], old
    b.run('pctf_x_import', 0)
    assert b.regs[0] == 1 and b.stats[(POOL + 3, 'p', 6)] == 44 and b.stats[(POOL + 3, 'p', 2)] == 450, '옛 파일은 화기 값을 건드리지 않는다'
    FILES['pctfshared'] = saved
    del FILES['old']

    # 선택 파일 불러오기는 목표 레벨까지 바로 올린다(2026-11-27).
    a.slots[C.LV_BASE + 5] = 9
    a.run('pctf_x_export', 0)
    e = VM(FILES)
    e.slots[C.X_OFF] = 1                                             # 자동 불러오기를 끄고 직접 불러온다
    e.run('pctf_initialize')
    assert e.levels.get(POOL + 5, 1) == 1
    e.run('pctf_x_import', 0)
    assert e.regs[0] == 1 and e.slot(C.LV_BASE + 5) == 9 and e.levels[POOL + 5] == 9, ('불러오기 레벨', e.levels.get(POOL + 5))
    a.slots[C.LV_BASE + 5] = 0

    # B에서 편집한 이름을 A가 기본으로 되돌렸다면 B의 병종 이름도 기본값이 된다.
    a.run('pctf_reset_troop', 7)
    a.run('pctf_x_export', 0)
    b.run('pctf_x_import', 0)
    assert b.regs[0] == 1 and b.names[POOL + 7] != '공유 기사' and b.slot(C.PROFILE_BASE + 7 * C.PROFILE_STRIDE) == 0

    # 세이브별로 끄면 로드해도 적용하지 않는다.
    c = VM(FILES)
    c.slots[C.X_OFF] = 1
    c.run('wse_savegame_loaded')
    assert 'x_auto_loaded' not in c.msgs and c.slot(C.S_TREES) == C.TREES

    # 데이터 버전이 다르면 불러오지 않는다.
    FILES['pctfshared']['version'] = C.VERSION + 1
    d = VM(FILES)
    d.run('wse_savegame_loaded')
    assert 'x_auto_loaded' not in d.msgs and d.slot(C.S_TREES) == C.TREES
    d.run('pctf_x_import', 0)
    assert d.regs[0] == 0

    # 데이터 오류가 있으면 내보내지 않는다.
    FILES.clear()
    e = VM(FILES)
    e.slots[C.X_OFF] = 1                                             # 자동 불러오기를 끄고 직접 불러온다
    e.run('pctf_initialize')
    e.run('pctf_inject_error')
    e.run('pctf_x_export', 0)
    assert e.regs[0] == 0 and not FILES

    # 같은 로드에서는 한 번만 자동 적용한다(메뉴를 다시 열어도 덮어쓰지 않는다).
    a.run('pctf_x_export', 0)
    f = VM(FILES)
    f.run('pctf_initialize')
    assert f.slot(C.S_TREES) == 9
    f.run('pctf_t_count', 1)
    f.run('pctf_initialize')
    assert f.slot(C.S_TREES) == 10


def multi_file_tests():
    """공용 파일 여러 개: 새 이름 저장·목록·선택 파일 저장/불러오기·삭제, 자동 동기화 대상 선택(확인창), 예전 파일 이전."""
    SETTINGS, MAIN = 10, 1
    FILES = {}
    vm = VM(FILES)
    ctx = dict(data=tagged('trp', DATA), pool=POOL, q=vm.q, sid=vm.sid, main_party=0, player=tagged('trp', 0),
               x_name_buf=tagged('trp', 3995))
    load, event = C.build_settings(vm.o, ctx, SETTINGS, MAIN)
    check_sizes(vm, load)
    vm.run('pctf_initialize')

    def draw():
        vm.next_ov, vm.items, vm.vals, vm.kinds = 0, {}, {}, {}
        for k in range(C.SET_KEYS):
            vm.slots[C.SET_OV + k] = -1
        vm.block(load, 0, len(load), {}, [])

    def key(k, value=0):
        ov = vm.slot(C.SET_OV + k)
        assert ov >= 0, f'버튼 {k} 없음'
        vm.opened, vm.trigger, vm.trigger2 = [], ov, value
        vm.block(event, 0, len(event), {}, [])
        if SETTINGS in vm.opened:
            draw()
        return vm.opened

    def texts():
        return [t for kind, t in vm.kinds.values() if kind == 'text']

    def listing():
        return vm.items.get(vm.slot(C.SET_OV + C.K_SET_X_LIST), [])

    def save_new(name):
        vm.strs[0] = name
        assert key(C.K_SET_X_NAME) == [], '이름 입력은 다시 그리지 않는다'
        return key(C.K_SET_X_NEW)

    # 파일이 없으면 목록·선택 파일 버튼 없이 안내만, 새 이름 저장 칸은 있다.
    draw()
    assert 'x_nofiles' in texts() and vm.slot(C.SET_OV + C.K_SET_X_LIST) == -1
    assert all(vm.slot(C.SET_OV + k) == -1 for k in (C.K_SET_X_SAVE, C.K_SET_X_LOAD, C.K_SET_X_DEL))
    assert vm.slot(C.SET_OV + C.K_SET_X_NAME) >= 0 and vm.slot(C.SET_OV + C.K_SET_X_NEW) >= 0
    assert 'x_sync_on' in texts(), '기본은 자리 0(기본 공용 파일) 자동 동기화'

    # 이름 없이 저장하면 거부
    vm.msgs = []
    vm.strs[0] = ''
    key(C.K_SET_X_NAME), key(C.K_SET_X_NEW)
    assert 'x_noname' in vm.msgs and not FILES

    # 새 이름 저장: 빈 자리(0부터)에 파일과 목록 항목을 만들고 그 파일을 고른다.
    vm.run('pctf_t_count', 1)                                       # 트리 9개
    vm.msgs = []
    save_new('기사단 설정')
    assert 'x_saved' in vm.msgs and 'pctfshared' in FILES and FILES['pctfindex'] == {'f0': '기사단 설정'}
    assert vm.slot(C.X_SEL) == 1 and listing() == ['기사단 설정'] and not vm.names[3995], '저장 뒤 입력칸 비움'
    vm.run('pctf_t_count', 1)                                       # 트리 10개
    save_new('궁수 실험')
    assert 'pctfshared1' in FILES and FILES['pctfshared1']['i%d' % C.S_TREES] == 10
    assert FILES['pctfshared']['i%d' % C.S_TREES] == 9
    assert listing() == ['기사단 설정', '궁수 실험'] and vm.vals[vm.slot(C.SET_OV + C.K_SET_X_LIST)] == 1
    # 같은 이름으로 다시 저장하면 쓰지 않고 덮어쓰기 확인창을 띄운다(최종 검수 2차 PCTF2-C03). 저장을 눌러야 덮는다(자리는 늘지 않음).
    vm.run('pctf_t_count', -1)                                      # 트리 9개
    key(C.K_SET_X_LIST, 0)
    save_new('궁수 실험')
    assert vm.slot(C.UI_SET_MODE) == C.SET_M_NEW and 'x_save_confirm' in texts() and vm.strs[3] == '궁수 실험', '같은 이름은 확인창'
    assert FILES['pctfshared1']['i%d' % C.S_TREES] == 10, '확인 전에는 파일이 그대로'
    key(C.K_SET_CANCEL)
    assert vm.slot(C.X_SEL) == 1, 'F05 중복 이름 취소 후 기존 선택 유지'
    assert vm.slot(C.UI_SET_MODE) == 0 and FILES['pctfshared1']['i%d' % C.S_TREES] == 10 and vm.names[3995] == '궁수 실험', '취소: 파일 그대로, 이름은 칸에 남는다'
    # G06. -61 실행 트리거의 입력 조건부터 통과시킨다. 물리 키 전달은 게임에서 별도로 본다.
    from copy import deepcopy
    before, gold = deepcopy(FILES), vm.gold
    save_new('궁수 실험')
    esc = C.esc_run(vm.o, ctx, event, C.ESC_SLOTS['settings'])
    vm.opened = []
    for keys in (set(), {2}, {1}, set()):
        vm.clicked_keys = keys
        try:
            vm.block(esc, 0, len(esc), {}, [])
        except Fail:
            assert 1 not in keys
        if 1 in keys:
            assert vm.opened == [SETTINGS] and vm.slot(C.UI_SET_MODE) == 0
            draw()
        elif not vm.opened:
            assert vm.slot(C.UI_SET_MODE) == C.SET_M_NEW
        assert vm.slot(C.X_SEL) == 1 and FILES == before and vm.gold == gold
    assert vm.opened == [SETTINGS] and vm.names[3995] == '궁수 실험'
    key(C.K_SET_X_LIST, 1)
    assert vm.slot(C.X_SEL) == 2 and FILES == before
    key(C.K_SET_X_LIST, 0)
    save_new('궁수 실험')
    vm.msgs = []
    key(C.K_SET_OK)
    assert vm.slot(C.X_SEL) == 2, 'F05 확정 후에만 덮어쓴 파일 선택'
    assert FILES['pctfshared1']['i%d' % C.S_TREES] == 9 and 'x_saved' in vm.msgs and not vm.names[3995] and len(listing()) == 2

    # 목록에서 고르기 -> 선택 파일 불러오기(확인창, 파일 이름 표시)
    key(C.K_SET_X_LIST, 0)
    assert vm.slot(C.X_SEL) == 1
    vm.run('pctf_t_count', -1)                                      # 트리 8개
    key(C.K_SET_X_LOAD)
    assert vm.slot(C.UI_SET_MODE) == C.SET_M_LOAD and 'x_confirm' in texts() and vm.strs[3] == '기사단 설정'
    assert vm.slot(C.SET_OV + C.K_SET_X_LIST) == -1, '확인창에는 실행·취소만'
    vm.msgs = []
    key(C.K_SET_OK)
    assert vm.slot(C.S_TREES) == 9 and 'x_loaded' in vm.msgs and vm.slot(C.UI_SET_MODE) == 0

    # 선택 파일에 저장(확인창 -> 덮어쓰기)
    key(C.K_SET_X_LIST, 1)
    vm.run('pctf_t_count', 1)                                       # 트리 10개
    key(C.K_SET_X_SAVE)
    assert vm.slot(C.UI_SET_MODE) == C.SET_M_SAVE and 'x_save_confirm' in texts()
    key(C.K_SET_CANCEL)
    assert FILES['pctfshared1']['i%d' % C.S_TREES] == 9, '취소하면 쓰지 않는다'
    key(C.K_SET_X_SAVE), key(C.K_SET_OK)
    assert FILES['pctfshared1']['i%d' % C.S_TREES] == 10

    # 자동 동기화: 켜져 있으면 끄기 버튼(확인 없이 끔), 꺼져 있으면 고른 파일을 대상으로 켜기(확인창)
    assert vm.slot(C.X_OFF) == 0
    vm.msgs = []
    key(C.K_SET_X_TOGGLE)
    assert vm.slot(C.X_OFF) == 1 and 'x_sync_unset' in vm.msgs and 'x_sync_off' in texts()
    key(C.K_SET_X_LIST, 1)                                          # 궁수 실험(자리 1, 트리 10)
    vm.run('pctf_t_count', -1)
    key(C.K_SET_X_TOGGLE)
    assert vm.slot(C.UI_SET_MODE) == C.SET_M_SYNC and 'x_sync_confirm' in texts() and vm.strs[3] == '궁수 실험'
    key(C.K_SET_CANCEL)
    assert vm.slot(C.X_OFF) == 1, '취소하면 켜지 않는다'
    vm.msgs = []
    key(C.K_SET_X_TOGGLE), key(C.K_SET_OK)
    assert (vm.slot(C.X_OFF), vm.slot(C.X_FILE)) == (0, 1) and 'x_sync_set' in vm.msgs
    assert vm.slot(C.S_TREES) == 10, '켜면 바로 그 파일을 적용'
    assert 'x_sync_on' in texts() and vm.strs[2] == '궁수 실험'
    # 저장(게임 저장·캠프로)은 대상 파일에만 쓴다.
    vm.run('pctf_t_count', 1)                                       # 트리 11개
    vm.run('pctf_x_export', vm.slot(C.X_FILE))
    assert FILES['pctfshared1']['i%d' % C.S_TREES] == 11 and FILES['pctfshared']['i%d' % C.S_TREES] == 9

    # 다른 세이브: 대상 자리가 1이면 로드 때 그 파일을 적용, 자리 0(기본)이면 기본 파일
    other = VM(FILES)
    other.slots[C.X_FILE] = 1
    other.run('wse_savegame_loaded')
    assert other.slot(C.S_TREES) == 11 and 'x_auto_loaded' in other.msgs
    base = VM(FILES)
    base.run('wse_savegame_loaded')
    assert base.slot(C.S_TREES) == 9

    # 삭제: 이 세이브의 동기화 대상이면 동기화도 끈다. 목록에서 빠지고 고른 파일이 첫 파일로 바뀐다.
    key(C.K_SET_X_LIST, 1)
    key(C.K_SET_X_DEL)
    assert vm.slot(C.UI_SET_MODE) == C.SET_M_DEL and 'x_del_confirm' in texts()
    vm.msgs = []
    key(C.K_SET_OK)
    assert 'pctfshared1' not in FILES and FILES['pctfindex'] == {'f0': '기사단 설정'}
    assert vm.slot(C.X_OFF) == 1 and 'x_deleted_sync' in vm.msgs
    assert listing() == ['기사단 설정'] and vm.slot(C.X_SEL) == 1

    # 동기화하던 다른 세이브가 저장하면 같은 자리에 기본 이름으로 다시 만든다.
    other.run('pctf_x_export', 1)
    assert 'pctfshared1' in FILES and FILES['pctfindex']['f1'] == 'x_dname'

    # 최대 개수
    for k in range(2, C.X_FILES):
        save_new(f'파일{k}')
    assert len(listing()) == C.X_FILES
    vm.msgs = []
    save_new('하나 더')
    assert 'x_full' in vm.msgs and len(listing()) == C.X_FILES

    # 선택이 없으면 거부(목록이 비었을 때 버튼이 없으므로 슬롯으로 직접)
    vm.slots[C.X_SEL] = 0
    vm.run('pctf_x_name', -1)
    assert vm.regs[0] == 0

    # 예전 단일 파일(pctfshared)만 있고 목록 파일이 없으면 설정을 열 때 '기본 공용 파일'로 올린다.
    old_files = {}
    a = VM(old_files)
    a.run('pctf_initialize')
    a.run('pctf_x_export', 0)
    del old_files['pctfindex']
    a.run('pctf_x_legacy')
    assert old_files['pctfindex'] == {'f0': 'x_dname0'}
    none = {}
    b = VM(none)
    b.run('pctf_x_legacy')
    assert 'pctfindex' not in none or none['pctfindex'] == {}, '예전 파일이 없으면 올리지 않는다'
    # 파일은 있는데 목록에 없는 자리(최종 검수 2차 PCTF2-C02): 기본 이름으로 목록에 올리고, 새 이름 저장은 그 자리를 건너뛴다
    un = {}
    u = VM(un)
    u.run('pctf_initialize')
    u.run('pctf_x_export', 1)                       # 자리 1 파일(pctfshared1)과 목록
    del un['pctfindex']                             # 목록에 없는 파일로 만든다
    un['pctfshared1']['marker'] = 1
    u.run('pctf_x_legacy')
    assert un.get('pctfindex') == {'f1': 'x_dname'}, ('목록에 없는 자리의 파일을 기본 이름으로 올린다', un.get('pctfindex'))
    un.pop('pctfindex', None)                       # 설정을 연 뒤에 목록이 없어진 경우: 저장 직전에 다시 본다
    got = []
    for nm in ('새 하나', '새 둘'):
        u.names[3995] = nm
        u.run('pctf_x_new')
        got.append(u.regs.get(0))
    assert got == [0, 2] and un['pctfshared1'].get('marker') == 1 and 'pctfshared2' in un, ('목록에 없는 파일을 덮지 않는다', got, sorted(un))
    assert un['pctfindex'] == {'f0': '새 하나', 'f1': 'x_dname', 'f2': '새 둘'}, un['pctfindex']
    C.check_slot_ranges()


def callback_tests():
    """원본 콜백에 넣는 연산(core_patch.window_ops·saved_ops)과 메인 화면 복귀 버튼의 자동 동기화 쓰기."""
    files = {}
    vm = VM(files)
    vm.run('pctf_initialize')
    for k in range(C.POOL):
        vm.names[POOL + k], vm.names[(POOL + k, 'pl')] = f'n{k}', f'n{k}s'
    D, local = tagged('trp', DATA), C.local
    pre = [(vm.o['store_script_param'], local(0), 1), (vm.o['store_script_param'], local(1), 2)]     # 원본 콜백의 앞머리(창 번호, 모드)
    ops = pre + C.window_ops(vm.o, D, vm.sid, tagged('party', 0), local(0), local(1))
    cases = [(C.WINDOW_PARTY, C.PWM_VIEW, C.LEAF_ON_VIEW)] + [(C.WINDOW_PARTY, m, C.LEAF_ON_EXCHANGE) for m in C.PWM_EXCHANGE]
    cases += [(C.WINDOW_PARTY, m, 0) for m in (2, 3, 4, 5)] + [(3, 0, 0), (3, 1, 0)]
    for no, mode, want in cases:
        vm.result, vm.slots[C.LEAF_VIEW] = None, 99
        vm.block(ops, 0, len(ops), {}, [no, mode])
        assert vm.slot(C.LEAF_VIEW) == want and vm.result == -1, ('부대 창 콜백', no, mode, vm.slot(C.LEAF_VIEW), vm.result)
    saved = C.saved_ops(vm.o, D, vm.sid, vm.q)
    for off, dirty, wrote in ((1, 0, []), (0, 0, ['pctfindex', 'pctfshared']), (0, 1, [])):
        files.clear(); vm.msgs = []
        vm.slots[C.X_OFF], vm.slots[C.UI_E_DIRTY] = off, dirty
        vm.block(saved, 0, len(saved), {}, [])
        assert sorted(files) == wrote, ('게임 저장 콜백이 쓴 파일', off, dirty, sorted(files))
        assert vm.msgs == (['e_list'] if (off, dirty) == (0, 1) else []), ('게임 저장: 쓰지 못했을 때만 알린다', off, dirty, vm.msgs)
    WS, MAIN, TREES, BACK_MENU = 0, 1, 2, 77
    files2 = {}
    vm = VM(files2)
    ctx = dict(data=D, pool=POOL, q=vm.q, sid=vm.sid, status_holder=tagged('trp', 3993))
    _, main_event, _, _ = C.build_core_screens(vm.o, ctx, MAIN, TREES, WS, tagged('menu', BACK_MENU))
    _, sevent = C.with_status(vm.o, ctx, [], main_event)      # 실제 빌드처럼 상태 줄로 감싼 이벤트
    vm.run('pctf_initialize')
    for k in range(C.TREES + 11):
        vm.slots[C.UI_SCREEN_OV + k] = 100 + k
    for off, dirty, wrote in ((1, 0, []), (0, 0, ['pctfindex', 'pctfshared']), (0, 1, [])):
        files2.clear()
        vm.msgs, vm.opened, vm.closed, vm.menu = [], [], False, None
        vm.names[3993] = 'stale'
        vm.slots[C.X_OFF], vm.slots[C.UI_E_DIRTY] = off, dirty
        vm.trigger = 100 + C.S01_CAMP
        vm.block(sevent, 0, len(sevent), {}, [])
        assert sorted(files2) == wrote and vm.closed and vm.menu == BACK_MENU and not vm.names[3993], \
            ('메인 복귀 버튼', off, dirty, sorted(files2), vm.names.get(3993))
        assert vm.msgs == {(1, 0): [], (0, 0): ['x_saved'], (0, 1): ['x_not_saved']}[off, dirty], ('메인 복귀 버튼의 알림', off, dirty, vm.msgs)
    assert len(C.QSTR) == 551 and list(C.QSTR)[-3:] == ['x_nosel', 'party_tree_path', 'ws_leave'], '기존 550개 뒤에 공방 이탈 확인 추가'
    assert C.QSTR['e_list'] == '{!}병종 공방: 데이터 오류가 있어 공용 파일에 저장하지 않았습니다', C.QSTR['e_list']


def note_color_tests():
    """알림 글자색(최종 검수 2차 V035): 병종 공방 화면·메뉴에 머무는 알림은 어둡게, 지도에서 뜨는 알림은 색 없이(흰색) 둔다. 메뉴 선택지의 알림은 test_tree_cfg.py가 완성 모듈에서 본다."""
    dark = (C.NOTE_NEWS, C.NOTE_BAD, C.NOTE_ME)
    vm = VM({})
    ctx = dict(data=tagged('trp', DATA), pool=POOL, q=vm.q, sid=vm.sid, main_party=0, player=tagged('trp', 0), status_holder=tagged('trp', 3993), icons={}, mesh_slot=0, mesh_plane=0)
    o, ids = vm.o, dict(MAIN=1, TREES=2, WS=0)
    notes = lambda ops: [(vm.qname.get(x[1], x[1]), x[2] if len(x) > 2 else None) for x in ops if x[0] == o['display_message']]  # noqa: E731
    core = C.build_core_screens(o, ctx, ids['MAIN'], ids['TREES'], ids['WS'], tagged('menu', 77), 3, 4, 6, 7, 8, 9, 10)
    built = dict(main=core[:2], trees=core[2:], workshop=C.build_workshop(o, ctx, 0), editor=C.build_editor(o, ctx, 3, 2, 0, 7), upgrade=C.build_upgrade(o, ctx, 4, 1), stats=C.build_stats(o, ctx, 5, 0),
                 recruit=C.build_recruit(o, ctx, 6, 1), presets=C.build_presets(o, ctx, 9, 1), settings=C.build_settings(o, ctx, 10, 1))
    for name, (load, event) in built.items():
        n0 = [k for k, _ in notes(load) + notes(event)]
        load, event = C.with_status(o, ctx, load, event)
        got = notes(load) + notes(event)
        assert got and [k for k, _ in got] == n0 and all(c in dark for _, c in got), ('알림 색: 어둡게', name, [x for x in got if x[1] not in dark][:3])
        assert notes(C.esc_run(o, ctx, event, C.ESC_SLOTS[name])) == notes(event), ('알림 색: Esc도 같은 색', name)
    assert [k for k, _ in notes(C.with_status(o, ctx, *built['workshop'])[0])] == ['ws_discarded'], '알림 색: 불러오기 블록의 알림'
    report = vm.scripts['pctf_report']
    assert not notes(report) and report[-1] == (o['str_store_string'], 116, vm.q['status']), 'F11 공방 상태는 메뉴 본문에 표시'
    vm.slots[C.S_ERRORS] = 3
    vm.run('pctf_report')
    assert vm.strs[116] == 'status' and vm.regs[4] == 3 and '데이터 오류 {reg4}개' in C.QSTR['status'], 'F11 본문 키와 오류 수'
    for name, keys, want in (('pctf_toggle', ['toggled'], dark), ('pctf_initialize', ['x_auto_loaded'], (None,)), ('wse_savegame_loaded', ['not_ready'], (None,))):
        got = notes(vm.scripts[name])
        assert [k for k, _ in got] == keys and all(c in want for _, c in got), ('알림 색: ' + ('그대로' if want == (None,) else '어둡게'), name, got)
    assert notes(C.saved_ops(o, ctx['data'], vm.sid, vm.q)) == [('e_list', None)], '알림 색: 그대로(게임 저장, 지도)'


def status_now_tests():
    """알림만 내고 다시 그리지 않는 갈래에서도 왼쪽 위 상태 줄이 곧바로 바뀐다(최종 검수 2차 R2-WC02)."""
    SETTINGS, MAIN, STATS, WS = 10, 1, 5, 0
    C.check_slot_ranges()
    assert C.UI_STATUS_OV == 14341 and not any(a <= C.UI_STATUS_OV < b for a, b in C.SHARED_RANGES), '상태 줄 겹침 번호 자리'
    vm = VM({})
    ctx = dict(data=tagged('trp', DATA), pool=POOL, q=vm.q, sid=vm.sid, main_party=0, player=tagged('trp', 0),
               x_name_buf=tagged('trp', 3995), status_holder=tagged('trp', 3993))
    load, event = C.with_status(vm.o, ctx, *C.build_settings(vm.o, ctx, SETTINGS, MAIN))
    vm.run('pctf_initialize')
    line = lambda: vm.slot(C.UI_STATUS_OV)      # noqa: E731

    def draw(first=0):
        vm.next_ov, vm.items, vm.vals, vm.kinds = first, {}, {}, {}
        for k in range(C.SET_KEYS):
            vm.slots[C.SET_OV + k] = -1
        vm.block(load, 0, len(load), {}, [])

    def key(k, value=0):
        ov = vm.slot(C.SET_OV + k)
        assert ov >= 0, f'버튼 {k} 없음'
        vm.opened, vm.trigger, vm.trigger2, vm.set_text = [], ov, value, {}
        vm.block(event, 0, len(event), {}, [])
        if SETTINGS in vm.opened:
            draw()
        return vm.opened

    draw(7)
    assert line() == 7 and vm.labels[7][0] == 'status_line' and vm.labels[7][2] == '', ('빈 줄도 만들고 번호를 적는다', line(), vm.labels.get(7))
    vm.strs[0] = '새 파일'
    key(C.K_SET_X_NAME)
    assert key(C.K_SET_X_NEW) == [SETTINGS] and vm.labels[line()][2] == 'x_saved', ('다시 그린 화면의 줄', vm.labels[line()])
    vm.strs[0] = ''
    key(C.K_SET_X_NAME)
    assert key(C.K_SET_X_NEW) == [] and vm.set_text == {line(): 'x_noname'}, ('다시 그리지 않아도 줄만 바뀐다', vm.opened, vm.set_text)
    vm.slots[C.X_SEL] = 0
    assert key(C.K_SET_X_SAVE) == [] and vm.set_text.get(line()) == 'x_nosel', ('파일을 고르지 않음', vm.opened, vm.set_text)
    assert key(C.K_SET_X_NAME) == [] and vm.set_text.get(line()) == '', ('알림이 없으면 줄을 비운다', vm.set_text)
    vm.run('pctf_s_open', 7)                    # 능력치 화면: 상한을 넘기는 +
    sload, sevent = C.with_status(vm.o, ctx, *C.build_stats(vm.o, ctx, STATS, WS))
    vm.slots[C.S_BUF] = C.ATTR_MAX
    vm.next_ov = 0
    vm.block(sload, 0, len(sload), {}, [])
    vm.opened, vm.trigger, vm.trigger2, vm.set_text = [], vm.slot(C.S_OV + 7), 0, {}
    vm.block(sevent, 0, len(sevent), {}, [])
    assert vm.opened == [] and vm.set_text.get(line()) == 's_limit', ('상한 안내', vm.opened, vm.set_text)


def build_tests():
    """원본 모듈이 있으면 실제로 빌드해, 모든 PCTF 화면에 최근 결과 줄과 규칙이 적용됐는지 본다."""
    import tempfile
    src = os.path.join(os.path.dirname(__file__), '..', '..', 'backup', 'pctf_proto_2026-11-23', 'module')
    if not os.path.isdir(src):
        return
    with tempfile.TemporaryDirectory() as tmp:
        for f in os.listdir(src):
            if f.endswith('.txt'):
                shutil.copy2(os.path.join(src, f), os.path.join(tmp, f))
        with contextlib.redirect_stdout(io.StringIO()):
            C.patch(tmp)
        trp = [l.split()[0] for l in open(os.path.join(tmp, 'troops.txt'), encoding='utf-8') if l.startswith('trp_')]
        holder = str(tagged('trp', trp.index('trp_pctf_status')))
        # 한국어로 적는 보조 병종의 기본 이름은 모드의 한글 이름 '병종 공방'을 쓴다(DSN-40). 영문 내부 이름(PCTF_Name_000 등)과 레코드 ID는 그대로
        tname = {l.split()[0]: l.split()[1:3] for l in open(os.path.join(tmp, 'troops.txt'), encoding='utf-8') if l.startswith('trp_pctf_')}
        want = {'trp_pctf_upgrade_hint': '병종_공방_전용_승급_화면', 'trp_pctf_up000_a': '병종_공방_승급', f'trp_pctf_up{C.POOL - 1:03d}_b': '병종_공방_승급',
                'trp_pctf_leaf_000': '병종_공방_병종', f'trp_pctf_one_{C.POOL - 1:03d}': '병종_공방_병종'}
        assert {k: tname[k] for k in want} == {k: [v, v] for k, v in want.items()}, {k: tname[k] for k in want}
        left = sorted({n for v in tname.values() for n in v if 'PCTF' in n and any(ord(ch) > 127 for ch in n)})
        assert not left, ('한글 이름에 PCTF가 남음', left)
        for v in want.values():                         # 게임 글꼴(한글 완성형 2,350자 + ASCII)
            assert all(ord(ch) < 128 or ('가' <= ch <= '힣' and len(ch.encode('euc-kr', 'ignore')) == 2) for ch in v), v
        assert tname['trp_pctf_name_000'] == ['PCTF_Name_000'] * 2 and tname['trp_pctf_wardrobe'] == ['PCTF_Items'] * 2, '영문 내부 이름은 그대로'
        lines = open(os.path.join(tmp, 'presentations.txt'), encoding='utf-8').read().split(chr(10))
        names = [k for k, l in enumerate(lines) if l.startswith('prsnt_pctf_')]
        assert len(names) == 13
        S = open(os.path.join(tmp, 'scripts.txt'), encoding='utf-8').read().split(chr(10))
        sc = [S[i].split()[0] for i in range(2, len(S) - 1, 2)]
        k = next(i for i, l in enumerate(S) if l.startswith('game_get_upgrade_xp '))
        xp = S[k + 1].split()
        target = str(tagged('script', sc.index('pctf_up_target')))
        assert str(C.NO_UPGRADE_XP) in xp and target in xp, '승급 대상 없는 Pool 병종은 승급 경험치를 닿을 수 없게(버튼 숨김)'
        assert xp[-3:] == [str(load_opcodes()['set_trigger_result']), '1', str(tagged('reg', 0))], '끝은 set_trigger_result reg0'
        for cb in ('game_get_upgrade_cost', 'game_get_total_wage', 'game_get_troop_wage'):     # 내 부대 보기 중 승급 즉시 합침(마지막 1명 포함)
            k = next(i for i, l in enumerate(S) if l.startswith(cb + ' '))
            toks = S[k + 1].split()
            assert str(C.LEAF_VIEW) in toks and str(tagged('script', sc.index('pctf_up_convert'))) in toks, cb
            assert toks[-3:] == [str(load_opcodes()['set_trigger_result']), '1', str(tagged('reg', 0))], cb
        k = next(i for i, l in enumerate(S) if l.startswith('wse_window_opened '))      # 부대 창에서 다른 창으로 바로 넘어갈 때: 쌍둥이·병과를 되돌린 다음 표시를 지운다
        toks = S[k + 1].split(); off = str(tagged('script', sc.index('pctf_leaf_off')))
        assert off in toks and toks.index(off) < toks.index(str(C.LEAF_VIEW)), '표시를 지우기 전에 pctf_leaf_off'
        on = str(tagged('script', sc.index('pctf_leaf_on')))
        assert toks.count(on) == 1 + len(C.PWM_EXCHANGE), '내 부대 보기와 교환 계열 모드에서 쌍둥이를 켠다'
        for m in C.PWM_EXCHANGE:
            want = [str(load_opcodes()['eq']), '2', str(C.local(1)), str(m)]      # eq <모드 l1> m
            assert any(toks[j:j + 4] == want for j in range(len(toks))), m
        k = next(i for i, l in enumerate(S) if l.startswith('game_get_troop_wage '))
        assert S[k + 1].split()[1:4] == [str(load_opcodes()['store_script_param_1']), '1', str(C.local(0))], '인수 읽기가 맨 앞'
        k = next(i for i, l in enumerate(S) if l.startswith('game_get_total_wage '))
        assert S[k + 1].split().count(str(C.LEAF_BUSY)) >= 4, '합계 계산 동안 BUSY 표시'
        o_ = load_opcodes(); esc = [str(o_['key_clicked']), '1', '1']
        for k in names:
            load_line, event_line, run_line = lines[k + 1], lines[k + 2], lines[k + 3]
            assert run_line.startswith('-61.') and esc in [run_line.split()[j:j + 3] for j in (2, 4)], (lines[k], 'Esc')
            if 'equip' not in lines[k]:      # Esc는 이벤트와 같은 연산(인수만 바꿈)이고, 버튼이 없으면 아무 일도 하지 않는다
                assert str(o_['store_trigger_param_1']) not in run_line.split() and int(run_line.split()[1]) == int(event_line.split()[1]) + 3 + 5 * len(C.ESC_SLOTS[lines[k].split()[0][11:]]), lines[k]
            assert holder in load_line.split() and holder in event_line.split(), (lines[k].split()[0], '최근 결과 줄 누락')
        # 메뉴 문구(PCTF-C04): 한글 완성형 2,350자와 ASCII만(가운뎃점·말줄임표·둥근 따옴표·화살표 금지)
        menus = open(os.path.join(tmp, 'menus.txt'), encoding='utf-8').read().split(chr(10))
        mk = [i for i, l in enumerate(menus) if l.startswith('menu_pctf_')]
        assert len(mk) == 4
        for i in mk:
            texts = [menus[i].split()[2]] + [t for t in menus[i + 1].split() if t.startswith('{!}')]
            for t in texts:
                odd = sorted({ch for ch in t if ord(ch) > 127 and not ('가' <= ch <= '힣' and len(ch.encode('euc-kr', 'ignore')) == 2)})
                assert not odd, (menus[i].split()[0], '금지 기호', odd)
        # 용어(DSN-40): 모드 이름은 '병종 공방', 메뉴 제목의 (PCTF) 병기만 남긴다. 생성된 문구에 옛 낱말이 없다
        seen = []
        for i in mk:
            seen += [menus[i].split()[2].replace('_', ' ')] + [t.replace('_', ' ') for t in menus[i + 1].split() if t.startswith('{!}')]
        camp = next(l for l in menus if 'mno_action_pctf ' in l)
        seen += [t.replace('_', ' ') for t in camp.split() if t.startswith('{!}') and 'PCTF' in t]
        assert '{!}병종 공방 열기' in seen and '{!}병종 공방 다시 켜기' in seen, seen[:8]
        old = [t for t in seen if 'PCTF' in t.replace('병종 공방 (PCTF)', '') or '공방으로' in t or '캠프' in t or '세요' in t]
        assert not old, ('메뉴에 남은 옛 낱말', old)
        qs = [l.split(' ', 1)[1].replace('_', ' ') for l in open(os.path.join(tmp, 'quick_strings.txt'), encoding='utf-8').read().split(chr(10)) if l.startswith('qstr_pctf_')]
        assert len(qs) == len(C.QSTR) and not old_words(qs), ('생성된 문구에 남은 옛 낱말', old_words(qs))
        ask = next(menus[i].split()[2] for i in mk if menus[i].startswith('menu_pctf_reset_confirm '))
        assert '능력치' not in ask and '트리' in ask and '장비' in ask, '데이터 오류 확인 문구는 되돌리는 것만 말한다'


def old_words(texts):
    """수정 지시서 4의 2절(DSN-40)이 없앤 낱말이 남은 문구."""
    import re
    part = re.compile(r'PCTF|공방에서|공방으로|캠프|세요|\}디나르|검사|트리 쪽|입력 후 \[')
    whole = {'닫기', '이전 쪽', '다음 쪽', '- 1', '+ 1', '지우기', '설정', '도움말'}
    keep = {'s01_help', 's01_settings'}     # 메인의 버튼 이름(도움말·설정)은 그대로
    out = []
    for t in texts:
        body = t.replace('{!}', '')
        if part.search(body) or body in whole:
            out.append(t)
    return [t for t in out if not any(C.QSTR[k] == t and t.replace('{!}', '') in ('설정', '도움말') for k in keep)]


def equip_editor_tests():
    """S23 한 화면 장비 편집기: 칸 선택 → 후보 클릭 입히기, 강화 등급, 칸 강화, 벗기기, 정보창, 무기 분류, 기본 장비, 취소·적용."""
    vm = VM()
    vm.run('pctf_initialize')
    ctx = dict(data=tagged('trp', DATA), pool=POOL, holders=HOLDERS, q=vm.q, sid=vm.sid, item_count=ITEMS,
               mesh_slot=tagged('mesh', 253), mesh_plane=tagged('mesh', 247))
    load, run, event, hover = C.build_equip_editor(vm.o, ctx, 12, 0)
    M, LORD, REINF = C.IMOD_MUL, 29, 27
    vm.slots[C.WS_POOL] = 1                    # 공방에서 Pool 0 선택
    vm.run('pctf_apply_equipment', 0)          # 기본 장비(창 1392 → 무기1, 장화 737 → 발)
    vm.run('pctf_eq_begin', 0)
    S = lambda k: vm.slot(C.XK + k)

    def draw():
        vm.next_ov, vm.kinds, vm.colors, vm.items, vm.vals, vm.opened = 0, {}, {}, {}, {}, []
        vm.block(load, 0, len(load), {}, [])
        return [vm.slot(C.X_CIT + k) for k in range(vm.slot(C.X_CELLS))]

    def click(ov, val=0):
        vm.trigger, vm.trigger2, vm.opened = ov, val, []
        vm.block(event, 0, len(event), {}, [])

    def over(ov, leave=0):
        vm.trigger, vm.trigger2 = ov, leave
        vm.block(hover, 0, len(hover), {}, [])

    # 처음: 무기1 칸, 한손 무기 후보(102 튜토리얼 제외, 103은 말)
    assert draw() == [100, 101, 104, 1190]
    assert sum(k == 'cell' for k, _ in vm.kinds.values()) == 9 + 4, '착용 칸 9 + 후보 4'
    assert sum(v == ('plane', None) and 0xFFE0B040 in vm.colors.get(ov, []) for ov, v in vm.kinds.items()) == 5, '선택 칸 테두리'
    assert ('icon', 1392) in vm.kinds.values() and ('icon', 737) in vm.kinds.values(), '입은 장비 아이콘'
    # 머리 칸 → 머리 후보
    click(vm.slot(C.X_SOV + 4))
    assert vm.slot(C.X_SLOT) == 4 and vm.opened == [12]
    assert draw() == [822, 823]
    # 강화 등급: 위엄 있는 → 후보 클릭으로 바로 입힘(기본 장비는 값으로 옮겨 유지)
    lord_j = [e[1] for e in C.ENCHANTS].index(LORD)
    click(S(C.XK_ENCH), lord_j)
    assert vm.slot(C.UI_EQ_IMOD) == LORD
    draw()
    click(vm.slot(C.X_COV + 1))                # 823
    assert field(vm, 0, C.F_EQUIP_SET) == 1 and field(vm, 0, C.F_EQUIP + 4) == 824 + LORD * M
    assert field(vm, 0, C.F_EQUIP) == 1393 and field(vm, 0, C.F_EQUIP + 6) == 738, '기존 착용 장비 유지'
    assert vm.gear[(POOL, 4)] == 823 and vm.gmod[(POOL, 4)] == LORD and vm.gear[(POOL, 0)] == 1392
    vm.run('pctf_validate'); assert vm.regs[0] == 0
    # 오른쪽: 이 장비 강화 콤보 = 기본 + 허용 접두사(가격 배율 순), 현재 값 선택
    draw()
    box = S(C.XK_SIMOD)
    allowed = [i for i in C.IM.SHOP_ORDER if i == 0 or i in ITEM_IMODS[823]]
    assert vm.items[box] == [f'x_im{i}' for i in allowed] and vm.vals[box] == allowed.index(LORD)
    click(box, allowed.index(REINF))
    assert field(vm, 0, C.F_EQUIP + 4) == 824 + REINF * M and vm.gmod[(POOL, 4)] == REINF
    # 정보창: 큰 아이콘은 입은 접두사, 후보는 강화 등급을 붙인 모습, 떠나면 닫기
    draw(); vm.details = []
    def expect_anchor():
        want = vm.slot(C.X_CMS + C.X_COLS // 2) if vm.slot(C.X_CELLS) > C.X_COLS // 2 else S(C.XK_FIND)
        assert vm.detail_anchor == want and want >= 0, 'P04 가운데 후보 또는 검색 영역에 고정'
    over(S(C.XK_BIG)); expect_anchor()
    over(S(C.XK_BIG), 1)
    over(vm.slot(C.X_CMS)); expect_anchor()
    over(vm.slot(C.X_SOV + 6)); expect_anchor()
    assert vm.details == [(823, REINF, 100), None, (822, LORD, 100), (737, 0, 100)], vm.details
    # 벗기기
    click(S(C.XK_STRIP))
    assert field(vm, 0, C.F_EQUIP + 4) == 0 and vm.gear[(POOL, 4)] == -1
    draw()
    assert S(C.XK_STRIP) == -1 and S(C.XK_SIMOD) == -1, '빈 칸에는 벗기기·강화 콤보 없음'
    # 무기 칸: 분류 콤보, 후보 없는 분류
    click(vm.slot(C.X_SOV + 0)); draw()
    assert vm.items[S(C.XK_WGRP)][:2] == ['eq_group0', 'eq_group1']
    click(S(C.XK_WGRP), 1)
    assert vm.slot(C.X_WGRP) == 1 and draw() == [] and vm.slot(C.X_CELLS) == 0
    assert ('text', 'x_none') in vm.kinds.values()
    click(S(C.XK_WGRP), 0); draw()
    # 최고 등급: 걸작 검
    click(S(C.XK_ENCH), 1); draw()
    click(vm.slot(C.X_COV + 3))                # 1190
    assert field(vm, 0, C.F_EQUIP) == 1191 + 17 * M and vm.gmod[(POOL, 0)] == 17
    # 기본 장비로 → 기본 장비, 취소 → 편집 전(기본 장비) 상태로, 공방으로
    click(S(C.XK_DEFAULT))
    assert field(vm, 0, C.F_EQUIP_SET) == 0 and vm.equip[POOL] == STARTER
    click(vm.slot(C.X_COV + 0)); assert field(vm, 0, C.F_EQUIP_SET) == 1
    click(S(C.XK_CANCEL))
    assert vm.opened == [0] and field(vm, 0, C.F_EQUIP_SET) == 0 and vm.equip[POOL] == STARTER and vm.slot(C.EQ_SNAP) == 0
    # 적용: 보관본을 지우고 공방으로
    vm.run('pctf_eq_begin', 0); draw()
    click(vm.slot(C.X_SOV + 5)); draw(); click(vm.slot(C.X_COV + 0))    # 몸통 541
    click(S(C.XK_APPLY))
    assert vm.opened == [0] and vm.slot(C.EQ_SNAP) == 0 and vm.gear[(POOL, 5)] == 541
    vm.run('pctf_validate'); assert vm.regs[0] == 0
    vm.slots[C.UI_EQ_IMOD] = 0


def link_tests():
    """파티 화면 승급 연결과 병종별 승급 비용·주급."""
    vm = VM()
    vm.run('pctf_initialize')
    W = lambda p, k: C.UW_BASE + p * C.UW_STRIDE + k
    # 경로 0 = 첫째 자식, 경로 1 = 둘째 자식(없으면 첫째), 자식 없음 = -1
    for (pool, path), want in (((0, 0), 1), ((0, 1), 2), ((20, 0), -1), ((20, 1), -1)):
        vm.run('pctf_up_target', pool, path)
        assert vm.regs[0] == want, (pool, path, vm.regs[0])
    child1 = C.G_NODE_BASE + 1 * C.G_NODE_STRIDE + C.N_CHILD + 1
    vm.slots[child1] = 0                                    # Pool 1의 둘째 자식 연결을 끊는다
    vm.run('pctf_up_target', 1, 1)
    assert vm.regs[0] == 3, '둘째가 없으면 첫째'
    # 이름: 연결 병종 = 대상 이름, 대상 없음은 안내
    for k in range(C.POOL):
        vm.names[POOL + k], vm.names[(POOL + k, 'pl')] = f'n{k}', f'n{k}s'
    vm.run('pctf_up_names')
    assert vm.names[UPF + 0] == 'n1' and vm.names[(UPF + 1, 'pl')] == 'n2s'
    assert vm.names[UPF + 2] == vm.names[UPF + 3] == 'n3'
    assert vm.names[UPF + 40] == 'up_none'
    # 파티 화면에서 승급되어 생긴 연결 병종 -> 실제 병종(같은 병종 스택에 합침), 대상이 사라졌으면 원래 병종
    vm.stacks = [[POOL + 0, 5, 1, 0], [UPF + 1, 3, 0, 0], [POOL + 2, 2, 0, 0], [UPF + 0, 4, 0, 0], [UPF + 41, 2, 0, 0]]
    vm.run('pctf_up_convert', 0)
    got = {st[0]: st[1] for st in vm.stacks}
    assert got == {POOL + 0: 5, POOL + 2: 5, POOL + 1: 4, POOL + 20: 2}, got
    # 승급 대상 없는 Pool 병종 스택만 승급 가능 수 0(파티 화면 승급 버튼 숨김), 다른 병종은 그대로
    pools = [0, 20, 40, 21, 1]
    vm.stacks = [[POOL + p, 2, 0, 2] for p in pools] + [[7, 2, 0, 2]]
    want = []
    for p in pools:
        vm.run('pctf_up_target', p, 0)
        want.append(0 if vm.regs[0] < 0 else 2)
    assert want[1] == 0 and want[0] == 2, '시험 자료: Pool 20은 자식 없음, Pool 0은 있음'
    vm.run('pctf_up_hide', 0)
    assert [st[3] for st in vm.stacks] == want + [2], [st[3] for st in vm.stacks]
    # 내 부대 보기: 승급 대상 없는 Pool 스택만 쌍둥이 병종으로(제자리·인원·부상·경험치 유지), 지도에서 되돌림
    vm.names[POOL + 20], vm.names[(POOL + 20, 'pl')] = '중보병', '중보병들'
    vm.classes[POOL + 20] = 0
    vm.stats[(POOL + 20, 'a', 0)] = 33
    vm.stats[(POOL + 20, 's', 35)] = 7
    vm.levels[POOL + 20] = 6
    vm.gear[(POOL + 20, 0)] = 1190
    vm.gmod[(POOL + 20, 0)] = 17
    vm.stacks = [[7, 1, 0, 0, 0], [POOL + 0, 5, 1, 2, 40], [POOL + 20, 6, 2, 3, 900], [POOL + 1, 4, 0, 3, 10]]
    vm.run('pctf_up_target', 1, 0); one_child = vm.regs[0]
    vm.run('pctf_up_target', 1, 1)
    assert vm.regs[0] == one_child >= 0, '시험 자료: Pool 1은 자식 1개(위에서 둘째 연결을 끊음)'
    vm.run('pctf_leaf_on', 0)
    assert [st[0] for st in vm.stacks] == [7, POOL + 0, LEAF + 20, LEAF + C.POOL + 1], [st[0] for st in vm.stacks]
    st = vm.stacks[2]
    assert (st[1], st[2], st[4]) == (6, 2, 900), st
    assert vm.names[LEAF + 20] == '중보병' and vm.names[(LEAF + 20, 'pl')] == '중보병들'
    assert vm.stats[(LEAF + 20, 'a', 0)] == 33 and vm.stats[(LEAF + 20, 's', 35)] == 7 and vm.levels[LEAF + 20] >= 6
    assert vm.gear[(LEAF + 20, 0)] == 1190 and vm.gmod[(LEAF + 20, 0)] == 17, '장비·접두사 복사'
    assert vm.stacks[1][:2] == [POOL + 0, 5], '자식 2개인 병종은 그대로'
    assert vm.stacks[3][:2] == [LEAF + C.POOL + 1, 4] and vm.stacks[3][4] == 10, '자식 1개 -> 승급 대상 하나인 쌍둥이'
    assert vm.stacks[3][3] == 3, '승급 가능 수 유지'
    # 파티 화면에서 쌍둥이(Pool 20)·일반 Pool(Pool 0)의 병과를 바꾸면 원래 병종에 남고 직접 고른 병과로 기억한다
    assert vm.classes[LEAF + 20] == 0
    vm.classes[LEAF + 20] = 2
    vm.classes[POOL + 0] = 1 if vm.classes.get(POOL + 0, 0) != 1 else 2
    pool0_cls = vm.classes[POOL + 0]
    vm.slots[C.LEAF_VIEW] = 1
    vm.run('pctf_leaf_off', 0)
    assert vm.classes[POOL + 20] == 2 and vm.slot(C.CLS_BASE + 20) == 3, '쌍둥이 병과 -> 원래 병종'
    assert vm.slot(C.CLS_BASE + 0) == pool0_cls + 1, '일반 Pool 병종 병과 기록'
    assert vm.slot(C.CLS_BASE + 1) == 0, '바꾸지 않은 병종은 유형을 따른다'
    vm.slots[C.LEAF_VIEW] = 0
    vm.slots[C.CLS_BASE + 20] = vm.slots[C.CLS_BASE + 0] = 0
    assert [st[0] for st in vm.stacks] == [7, POOL + 0, POOL + 20, POOL + 1], [st[0] for st in vm.stacks]
    assert vm.stacks[3][3] == 3, '되돌릴 때도 승급 가능 수 유지'
    st = vm.stacks[2]
    assert (st[1], st[2], st[4]) == (6, 2, 900), st
    # 파티 화면에서 승급되어 생긴 같은 병종(이미 쌍둥이로 보이는 중)이 들어오면 쌍둥이 스택에 합친다
    vm.stacks = [[7, 1, 0, 0, 0], [LEAF + 20, 6, 2, 0, 900], [POOL + 0, 5, 0, 2, 40], [POOL + 20, 3, 0, 0, 0]]
    vm.run('pctf_leaf_on', 0)
    assert [st[:3] for st in vm.stacks] == [[7, 1, 0], [LEAF + 20, 9, 2], [POOL + 0, 5, 0]], vm.stacks
    assert vm.stacks[1][4] == 900, '합쳐진 스택의 경험치 유지'
    # 합쳐지는 스택의 승급 가능 수·경험치(최종 검수 2차 PCTF2-C01). 뒤 단정이 앞 스택에 기대므로 떠 두었다가 되돌린다
    keep_st = ([list(s) for s in vm.stacks], {k: [list(s) for s in v] for k, v in vm.parties.items()}, vm.slot(C.LEAF_VIEW))
    vm.stacks = [[LEAF + 20, 6, 0, 1, 900], [POOL + 20, 4, 0, 3, 400]]
    vm.run('pctf_leaf_on', 0)
    assert vm.stacks == [[LEAF + 20, 10, 0, 4, 1300]], ('켜기: 합쳐지는 스택의 승급 가능 수·경험치', vm.stacks)
    vm.stacks = [[LEAF + 20, 1, 0, 1, 0], [POOL + 20, 1, 0, 2, 0]]      # 게임에서 생기지 않는 입력: 상한을 빼먹으면 3이 된다
    vm.run('pctf_leaf_on', 0)
    assert vm.stacks == [[LEAF + 20, 2, 0, 2, 0]], ('승급 가능 수는 크기를 넘지 않음', vm.stacks)
    vm.stacks, vm.parties, vm.slots[C.LEAF_VIEW] = keep_st
    # 교환 창(2026-12-05 FIX_NOTE_9): 쌍둥이·연결 병종이 상대 부대로 넘어가도 되돌릴 때 모든 부대를 훑어 원래 병종으로
    vm.stacks = [[7, 1, 0, 0, 0], [LEAF + 20, 4, 0, 0, 30]]
    vm.parties = {5: [[LEAF + 20, 3, 1, 0, 50], [7, 2, 0, 0, 0], [LEAF + C.POOL + 1, 2, 0, 1, 0]], 6: [[UPF + 0, 2, 0, 0, 0]]}
    vm.slots[C.LEAF_VIEW] = C.LEAF_ON_VIEW
    vm.run('pctf_leaf_off', 0)
    assert vm.parties[5][0][0] == LEAF + 20 and vm.parties[6][0][0] == UPF + 0, '내 부대 보기 뒤에는 본대만 되돌린다'
    assert [st[0] for st in vm.stacks] == [7, POOL + 20]
    vm.stacks = [[7, 1, 0, 0, 0], [LEAF + 20, 4, 0, 0, 30]]
    vm.slots[C.LEAF_VIEW] = C.LEAF_ON_EXCHANGE
    vm.run('pctf_leaf_off', 0)
    assert vm.slot(C.LEAF_VIEW) == 0, '한 번 훑으면 표시를 지운다'
    assert [st[0] for st in vm.stacks] == [7, POOL + 20], vm.stacks
    assert [st[:3] for st in vm.parties[5]] == [[POOL + 20, 3, 1], [7, 2, 0], [POOL + 1, 2, 0]], vm.parties[5]
    assert vm.parties[5][0][4] == 50 and vm.parties[5][2][3] == 1, '상대 부대 스택의 경험치·승급 가능 수 유지'
    assert [st[:2] for st in vm.parties[6]] == [[POOL + 1, 2]], '상대 부대의 연결 병종도 실제 병종으로'
    keep_st = ([list(s) for s in vm.stacks], {k: [list(s) for s in v] for k, v in vm.parties.items()}, vm.slot(C.LEAF_VIEW))
    vm.parties = {5: [[POOL + 20, 2, 0, 1, 70], [LEAF + 20, 3, 1, 2, 50]]}
    vm.slots[C.LEAF_VIEW] = C.LEAF_ON_EXCHANGE
    vm.run('pctf_leaf_off', 0)
    assert vm.parties[5] == [[POOL + 20, 5, 1, 3, 120]], ('끄기: 상대 부대에서 합쳐지는 스택', vm.parties[5])
    vm.stacks, vm.parties, vm.slots[C.LEAF_VIEW] = keep_st
    vm.parties = {}
    vm.slots[C.CLS_BASE + 20] = vm.slots[C.CLS_BASE + 0] = 0
    # 승급 비용: 병종별 값이 있으면 그 값
    vm.levels[POOL + 0] = 7
    vm.run('pctf_u_cost', 0); assert vm.regs[0] == 20
    vm.slots[W(0, C.UW_COST)] = 75
    vm.run('pctf_u_cost', 0); assert vm.regs[0] == 75
    # 복제는 비용·주급도 옮기고, 병종 초기화는 지운다
    vm.slots[W(0, C.UW_WAGE)] = 33
    vm.run('pctf_clone', 0, 9)
    assert (vm.slot(W(9, 0)), vm.slot(W(9, 1))) == (75, 33)
    vm.run('pctf_reset_troop', 9)
    assert (vm.slot(W(9, 0)), vm.slot(W(9, 1))) == (0, 0)
    assert (C.UW_BASE, C.UW_BASE + C.POOL * C.UW_STRIDE) in C.SHARED_RANGES, '공용 파일에도 둔다'
    # 공방 승급 비용·주급 칸: 값만 저장(다시 그리지 않음), 기본값 안내는 레벨 구간 비용
    ctx = dict(data=tagged('trp', DATA), pool=POOL, holders=HOLDERS, q=vm.q, sid=vm.sid, equip_menu=tagged('menu', 386),
               tree_names=tagged('trp', 3500), search_ws=tagged('trp', 3991), search_trees=tagged('trp', 3992),
               ws_name_buf=tagged('trp', 3994), player=tagged('trp', 0))
    load, event = C.build_workshop(vm.o, ctx, 0)
    vm.slots[C.WS_POOL] = 1
    vm.next_ov, vm.vals, vm.boxes = 0, {}, {}
    vm.block(load, 0, len(load), {}, [])
    cost_box, wage_box = vm.slot(C.WS_OV + C.WK_UCOST), vm.slot(C.WS_OV + C.WK_WAGE)
    assert cost_box not in vm.boxes and wage_box not in vm.boxes, '승급 비용·주급은 글자 상자(숫자 상자는 네 자리만 보인다)'
    assert vm.set_text[cost_box] == '75' and vm.set_text[wage_box] == '33', ('상자에 적힌 값', vm.set_text.get(cost_box), vm.set_text.get(wage_box))
    assert vm.boxes and all(hi <= 10000 for lo, hi in vm.boxes.values()), ('숫자 상자는 네 자리까지만', vm.boxes)
    assert vm.slot(W(0, C.UW_COST)) == 75, '기본값 계산 뒤 원래 값으로 되돌림'

    def enter(ov, text):                    # 글자 상자에 넣고 Enter(이벤트는 s0을 읽는다)
        vm.opened, vm.trigger, vm.trigger2, vm.strs[0], vm.set_text = [], ov, 0, text, {}
        vm.block(event, 0, len(event), {}, [])
        return vm.set_text.get(ov)
    enter(cost_box, '120'), enter(wage_box, '0')
    assert vm.slot(W(0, C.UW_COST)) == 120 and vm.slot(W(0, C.UW_WAGE)) == 0 and vm.opened == []
    for ov, at, top in ((cost_box, W(0, C.UW_COST), C.UW_MAX_COST), (wage_box, W(0, C.UW_WAGE), C.UW_MAX_WAGE),
                        (vm.slot(C.WS_OV + C.WK_UXP), C.UXP_BASE, C.UXP_MAX)):
        keep_at = vm.slot(at)
        for text, want in (('7', 7), ('abc', 7), ('2000000', top), ('-5', 0), ('15000', min(15000, top))):
            shown = enter(ov, text)
            assert (vm.slot(at), shown, vm.opened) == (want, str(want), []), ('글자 상자 입력', text, vm.slot(at), shown, vm.opened)
        vm.slots[at] = keep_at
    # 레벨: 입력은 보관만, 올리기 버튼으로 목표까지 경험치, 낮추기는 거부, 로드 때 재적용
    lv_box, lv_up = vm.slot(C.WS_OV + C.WK_LV), vm.slot(C.WS_OV + C.WK_LV_UP)
    assert vm.boxes[lv_box] == (1, C.LV_MAX + 1) and vm.vals[lv_box] == 7
    assert C.LV_MAX == 62 and vm.boxes[lv_box] == (1, 63), ('목표 레벨 상한은 62(63은 엔진이 1979로 만든다)', C.LV_MAX, vm.boxes[lv_box])
    vm.msgs = []
    vm.trigger, vm.trigger2 = lv_box, 12
    vm.block(event, 0, len(event), {}, [])
    assert vm.levels[POOL] == 7 and vm.opened == [] and vm.slot(C.WS_LV_BUF) == 12
    vm.trigger = lv_up
    vm.block(event, 0, len(event), {}, [])
    assert vm.levels[POOL] == 12 and vm.slot(C.LV_BASE) == 12 and 'ws_lv_done' in vm.msgs
    vm.msgs = []
    vm.trigger, vm.trigger2 = lv_box, 4
    vm.block(event, 0, len(event), {}, [])
    vm.trigger = lv_up
    vm.block(event, 0, len(event), {}, [])
    assert vm.levels[POOL] == 12 and vm.slot(C.LV_BASE) == 12 and 'ws_lv_low' in vm.msgs, '낮추기 거부'
    vm.levels[POOL], vm.xp[POOL] = 1, 0                     # 다른 세이브(레벨 1)를 불러온 것처럼
    vm.run('pctf_restore_troop', 0)
    assert vm.levels[POOL] == 12, '로드 때 목표 레벨까지'
    vm.run('pctf_clone', 0, 9)
    assert vm.levels[POOL + 9] == 12 and vm.slot(C.LV_BASE + 9) == 12, '복제는 레벨도'
    vm.run('pctf_reset_troop', 9)
    assert vm.slot(C.LV_BASE + 9) == 0
    # 실제 엔진 경험치 표(mb_warband_wse2_x64.exe, 레벨 1~63 누적). 옛 방식(늘 레벨 x 100, 2만 번)은 목표 62가 59에서 멈췄고,
    # 61 -> 62 간격이 3.24억이라 이미 61인 병종(세이브를 불러온 직후라 경험치가 레벨보다 낮을 수도 있음)이 한 번에 62가 되지
    # 못했다(2026-12-08 실측). 엔진이 한 번에 30000까지만 넣어(시험 VM도 같음) 경험치 0에서 62는 2만 1천여 번이 든다 -> 한도 8만 번
    wb = [0, 600, 1360, 2296, 3426, 4768, 6345, 8179, 10297, 13010, 16161, 19806, 24007, 28832, 34362, 40682, 47892, 56103, 65441,
          77233, 90809, 106425, 124371, 144981, 168636, 195769, 226879, 262533, 303381, 350164, 412091, 484440, 568947, 667638,
          782877, 917424, 1074494, 1257843, 1471851, 1721626, 2070551, 2489361, 2992033, 3595340, 4319408, 5188389, 6231267,
          7482821, 8984785, 11236531, 14051314, 17569892, 21968215, 27466219, 34338823, 42929679, 53668349, 67091786, 83871183,
          160204600, 320304600, 644046000, 2050460000]
    assert all(C.XP_AT_LEVEL[lv] == wb[lv - 1] for lv in range(1, 63)), '상수 표와 시험 표가 같음'
    vm.xp_at = lambda lv: wb[lv - 1]
    vm.levels[POOL], vm.xp[POOL], vm.xp_calls = 1, 0, 0
    vm.trigger, vm.trigger2 = lv_box, 62
    vm.block(event, 0, len(event), {}, [])
    vm.trigger = lv_up
    vm.block(event, 0, len(event), {}, [])
    assert vm.levels[POOL] == 62 and vm.slot(C.LV_BASE) == 62, ('실제 표 목표 62', vm.levels[POOL])
    calls = vm.xp_calls
    assert 21000 < calls < 22000, ('경험치 호출 수', calls)
    for start, xp in ((58, wb[57] + 12345), (60, wb[59] + 5), (61, 0), (61, wb[60]), (61, wb[61] - 1), (59, 0)):
        vm.levels[POOL], vm.xp[POOL], vm.xp_calls = start, xp, 0     # 경험치 0: 레벨만 남고 경험치가 낮은 경우
        vm.run('pctf_restore_troop', 0)
        assert vm.levels[POOL] == 62 and vm.xp_calls < C.LV_LOOP_MAX, ('실제 표', start, xp, vm.levels[POOL], vm.xp_calls)
    for start, xp, tgt in ((58, 0, 59), (59, wb[58], 60), (60, 0, 61), (9, 0, 11), (30, 0, 31)):   # 목표를 넘지 않음
        vm.levels[POOL], vm.xp[POOL] = start, xp
        vm.trigger, vm.trigger2 = lv_box, tgt
        vm.block(event, 0, len(event), {}, [])
        vm.trigger = lv_up
        vm.block(event, 0, len(event), {}, [])
        assert vm.levels[POOL] == tgt, ('목표', start, xp, tgt, vm.levels[POOL])
    vm.levels[LEAF], vm.xp[LEAF], vm.xp_calls = 1, 0, 0       # 쌍둥이 병종 동기화도 같은 방식(Pool 0은 지금 31)
    vm.run('pctf_leaf_sync', 0, LEAF)
    assert vm.levels[LEAF] == 31, ('쌍둥이 레벨', vm.levels[LEAF], vm.xp_calls)
    vm.levels[POOL], vm.xp[POOL] = 61, 0                     # 목표 62로 마무리
    vm.trigger, vm.trigger2 = lv_box, 62
    vm.block(event, 0, len(event), {}, [])
    vm.trigger = lv_up
    vm.block(event, 0, len(event), {}, [])
    assert vm.levels[POOL] == 62
    # 목표 레벨 상한(최종 검수 2차 V078·PCTF2-N01·C05·T04): 63은 엔진이 1979로 만든다(2026-12-11 게임 실측)
    keep = (dict(vm.levels), dict(vm.xp), dict(vm.slots), list(vm.msgs))
    for tgt in (63, 100):                                    # 옛 세이브·공용 파일의 목표 칸: 값은 두고 적용만 62에서 멈춘다
        vm.levels[POOL], vm.xp[POOL], vm.xp_calls = 62, wb[61], 0
        vm.slots[C.LV_BASE] = tgt
        vm.run('pctf_lv_apply', 0)
        assert vm.xp_calls == 0 and vm.levels[POOL] == 62 and vm.slot(C.LV_BASE) == tgt, ('목표가 62를 넘으면 경험치를 넣지 않음', tgt, vm.xp_calls, vm.levels[POOL])
    for pl, ll, lx, want_calls in ((1979, 62, wb[61], 0), (63, 62, wb[61], 0), (62, 62, wb[61], 0), (1979, 1, 0, None)):
        vm.levels[POOL] = pl
        vm.levels[LEAF], vm.xp[LEAF], vm.xp_calls = ll, lx, 0
        vm.run('pctf_leaf_sync', 0, LEAF)
        assert vm.levels[LEAF] == 62 and (want_calls is None or vm.xp_calls == want_calls) and vm.xp_calls < C.LV_LOOP_MAX, ('쌍둥이 레벨은 62까지', pl, ll, vm.levels[LEAF], vm.xp_calls)
    vm.levels[POOL], vm.xp[POOL], vm.xp_calls = 62, wb[61], 0
    vm.slots[C.LV_BASE], vm.slots[C.WS_LV_POOL] = 54, 0      # 입력 보관 없음
    vm.msgs = []
    vm.opened, vm.trigger = [], lv_up
    vm.block(event, 0, len(event), {}, [])
    assert vm.slot(C.LV_BASE) == 54 and vm.levels[POOL] == 62 and vm.xp_calls == 0 and 'ws_lv_low' not in vm.msgs, ('입력 없이 올리기는 목표 칸을 바꾸지 않음', vm.slot(C.LV_BASE), vm.msgs)
    for lv, xp, tgt in ((62, wb[61], 54), (40, wb[39], 0)):
        vm.levels[POOL], vm.xp[POOL], vm.xp_calls = lv, xp, 0
        vm.slots[C.LV_BASE] = tgt
        vm.run('pctf_lv_apply', 0)
        assert vm.levels[POOL] == lv and vm.xp_calls == 0 and vm.slot(C.LV_BASE) == tgt, ('목표보다 높은 레벨과 목표 0은 그대로', lv, tgt, vm.levels[POOL], vm.xp_calls)
    vm.levels, vm.xp, vm.slots, vm.msgs = keep
    vm.opened = []
    vm.xp_at = lambda lv: 500 * lv * (lv - 1)
    print('  실제 경험치 표 레벨 1 -> 62: 경험치 호출', calls)
    assert (C.LV_BASE, C.LV_BASE + C.POOL) in C.SHARED_RANGES
    # 승급 경험치: 글자 상자는 바로 저장, 복제는 복사, 병종 초기화·전체 초기화는 0, 공용 파일
    uxp_box = vm.slot(C.WS_OV + C.WK_UXP)
    assert uxp_box not in vm.boxes and wage_box not in vm.boxes, '승급 경험치·주급은 글자 상자'
    vm.opened, vm.trigger, vm.trigger2, vm.strs[0] = [], uxp_box, 450, '450'
    vm.block(event, 0, len(event), {}, [])
    assert vm.slot(C.UXP_BASE) == 450 and vm.opened == []
    vm.run('pctf_clone', 0, 9)
    assert vm.slot(C.UXP_BASE + 9) == 450
    vm.run('pctf_reset_troop', 9)
    assert vm.slot(C.UXP_BASE + 9) == 0
    assert (C.UXP_BASE, C.UXP_BASE + C.POOL) in C.SHARED_RANGES
    vm.run('pctf_reset')
    assert vm.slot(C.UXP_BASE) == 0 and vm.slot(C.LV_BASE) == 0 and vm.slot(W(0, C.UW_COST)) == 0
    # 합쳐지는 스택 바꾸기의 나머지 방향(최종 검수 2차 PCTF2-T02): 앞 단정의 상태에 기대지 않게 새 해석기로
    t = VM()
    t.run('pctf_initialize')
    t.stacks = [[7, 1, 0, 0, 0], [POOL + 20, 2, 0, 1, 70], [LEAF + 20, 3, 1, 2, 50]]
    t.slots[C.LEAF_VIEW] = C.LEAF_ON_VIEW
    t.run('pctf_leaf_off', 0)
    assert t.stacks == [[7, 1, 0, 0, 0], [POOL + 20, 5, 1, 3, 120]], ('끄기: 본대에서 합쳐지는 스택', t.stacks)
    t.stacks = [[7, 1, 0, 0, 0], [LEAF + 20, 6, 0, 1, 900], [POOL + 20, 4, 0, 3, 0]]
    t.slots[C.LEAF_VIEW] = 0
    t.run('pctf_leaf_on', 0)
    assert t.stacks == [[7, 1, 0, 0, 0], [LEAF + 20, 10, 0, 4, 900]], ('켜기: 경험치 0인 스택이 합쳐짐', t.stacks)


def equipment_tests():
    vm = VM()
    vm.run('pctf_initialize')

    # 칸과 유형 (TC-201~203)
    for ek, typ, want in ((0, 2, 1), (3, 18, 1), (0, 12, 0), (4, 12, 1), (5, 13, 1), (6, 14, 1), (7, 15, 1),
                          (8, 1, 1), (8, 2, 0), (9, 2, 0)):
        vm.run('pctf_slot_accepts', ek, typ)
        assert vm.regs[0] == want, (ek, typ)

    # 제외(튜토리얼·연습용) 아이템만 빠지고 고유 아이템은 목록에 들어간다
    for item, typ, want in ((100, 2, 1), (101, 2, 1), (102, 2, 0), (103, 2, 0), (103, 1, 1), (104, 2, 1)):
        vm.run('pctf_item_allowed', item, typ)
        assert vm.regs[0] == want, (item, typ)

    # 기본 장비 화면 열기: 분류 목록, 대역 장비, 플레이어 전환
    vm.player = 0
    vm.strs[1] = 'picked'
    vm.run('pctf_set_name', 0)
    vm.run('pctf_eq_open', 0)
    assert vm.player == WARDROBE and vm.screen == DUMMY and vm.slot(C.UI_EQ_STATE) == 1
    # 장비 화면의 플레이어 캐릭터창(보관 영웅)과 대역 모두 선택한 병종 이름을 표시한다
    assert vm.names[WARDROBE] == vm.names[DUMMY] == 'picked'
    assert vm.names[(WARDROBE, 'pl')] == vm.names[(DUMMY, 'pl')] == 'picked'
    assert vm.inv[WARDROBE] == [100, 101, 104, 1190] and vm.slot(C.UI_EQ_TOTAL) == 4
    assert vm.slot(C.UI_EQ_PER) == CAPACITY - C.EQ_RESERVED
    assert vm.gear[(DUMMY, 0)] == 1392 and vm.gear[(DUMMY, 6)] == 737

    # 화면에서 돌아오면 플레이어를 복구하고 장비를 병종에 적용한다 (TC-201, TC-205)
    vm.gear[(DUMMY, 0)] = 1190
    vm.gear[(DUMMY, 1)] = 1469
    vm.gear[(DUMMY, 5)] = 541
    vm.gear[(DUMMY, 8)] = 103
    vm.gear[(DUMMY, 6)] = -1
    vm.run('pctf_eq_collect')
    assert vm.player == 0 and vm.slot(C.UI_EQ_STATE) == 0
    assert field(vm, 0, C.F_EQUIP_SET) == 1
    assert [field(vm, 0, C.F_EQUIP + ek) for ek in (0, 1, 5, 6, 8)] == [1191, 1470, 542, 0, 104]
    assert sorted(vm.equip[POOL]) == sorted([1190, 1469, 541, 103])
    vm.run('pctf_validate')
    assert vm.regs[0] == 0

    # 복귀 처리는 한 번만 실행된다
    vm.gear[(DUMMY, 0)] = 100
    vm.run('pctf_eq_collect')
    assert field(vm, 0, C.F_EQUIP) == 1191

    # 저장된 장비로 다시 열면 대역이 같은 장비를 입는다
    vm.run('pctf_eq_open', 9 - 1)
    assert vm.gear[(DUMMY, 0)] == 1190 and vm.gear[(DUMMY, 5)] == 541 and vm.gear[(DUMMY, 6)] == -1
    vm.run('pctf_eq_collect')

    # 재로드 복원 (TC-206), 도중 상태 복구
    want = sorted(vm.equip[POOL])
    vm.player = WARDROBE
    vm.slots[C.UI_EQ_STATE] = 1
    vm.simulate_reload()
    assert vm.player == 0 and vm.slot(C.UI_EQ_STATE) == 0 and sorted(vm.equip[POOL]) == want

    # 칸에 맞지 않는 아이템은 검증에서 잡는다 (TC-204)
    slot = C.PROFILE_BASE + C.F_EQUIP + 4
    vm.slots[slot] = 1191
    vm.run('pctf_validate')
    assert vm.regs[0] > 0
    vm.slots[slot] = 0

    # 기본 장비로 되돌리기
    vm.run('pctf_default_equipment', 0)
    assert field(vm, 0, C.F_EQUIP_SET) == 0 and vm.equip[POOL] == STARTER
    vm.run('pctf_validate')
    assert vm.regs[0] == 0

    # 강화(접두사): 후보 채우기, 회수·저장(아이템+1 + 접두사 x 65536), 입히기, 다시 열기, 검증
    M, LORD, REINF, MASTER = C.IMOD_MUL, 29, 27, 17
    vm.slots[C.UI_EQ_IMOD] = LORD; vm.added = []
    vm.run('pctf_eq_open', 9 - 1)     # 몸통
    w = [(i, m) for t, i, m in vm.added if t == WARDROBE]
    assert (541, LORD) in w and all(m in (0, LORD) for _, m in w), w
    assert all(m == 0 for i, m in w if LORD not in ITEM_IMODS.get(i, set())), '지원하지 않는 아이템은 기본'
    vm.slots[C.UI_EQ_IMOD] = -1; vm.added = []
    vm.run('pctf_eq_open', 0)         # 한손: 최고 등급 = 걸작(17.5배)
    w = dict((i, m) for t, i, m in vm.added if t == WARDROBE)
    assert w.get(1190) == MASTER and w.get(104) == 13 and w.get(100) == 0, w
    vm.gear[(DUMMY, 0)] = 1190; vm.gmod[(DUMMY, 0)] = MASTER
    vm.gear[(DUMMY, 5)] = 541; vm.gmod[(DUMMY, 5)] = LORD
    vm.gear[(DUMMY, 4)] = 822; vm.gmod[(DUMMY, 4)] = 0
    vm.run('pctf_eq_collect')
    assert field(vm, 0, C.F_EQUIP) == 1191 + MASTER * M and field(vm, 0, C.F_EQUIP + 5) == 542 + LORD * M
    assert field(vm, 0, C.F_EQUIP + 4) == 823
    assert vm.gear[(POOL, 0)] == 1190 and vm.gmod[(POOL, 0)] == MASTER and vm.gmod[(POOL, 5)] == LORD and vm.gmod[(POOL, 4)] == 0
    vm.run('pctf_validate')
    assert vm.regs[0] == 0, '접두사 붙은 장비도 검증 통과'
    vm.gmod.clear(); vm.run('pctf_eq_open', 0)
    assert vm.gear[(DUMMY, 0)] == 1190 and vm.gmod[(DUMMY, 0)] == MASTER and vm.gmod[(DUMMY, 5)] == LORD, '다시 열면 대역이 접두사째 입는다'
    vm.run('pctf_eq_collect')
    want = dict(vm.gmod)
    vm.gmod.clear(); vm.simulate_reload()
    assert vm.gmod[(POOL, 0)] == MASTER and vm.gmod[(POOL, 5)] == LORD, '재로드 때 접두사 다시 적용'
    slot = C.PROFILE_BASE + C.F_EQUIP + 5
    good = vm.slots[slot]
    vm.slots[slot] = 542 + 43 * M; vm.run('pctf_validate'); assert vm.regs[0] > 0, '없는 접두사 번호'
    vm.slots[slot] = 0 + LORD * M; vm.run('pctf_validate'); assert vm.regs[0] > 0, '아이템 없는 접두사'
    vm.slots[slot] = good; vm.run('pctf_validate'); assert vm.regs[0] == 0
    vm.slots[C.UI_EQ_IMOD] = 0


def equip_copy_tests():
    """공방에서 A 장비를 B에 붙여넣은 뒤 B 장비를 바꾸면 B의 실제 착용 장비가 바뀐 것이어야 한다."""
    vm = VM()
    ctx = dict(data=tagged('trp', DATA), pool=POOL, holders=HOLDERS, q=vm.q, sid=vm.sid, equip_menu=tagged('menu', 386),
               tree_names=tagged('trp', 3500), search_ws=tagged('trp', 3991), search_trees=tagged('trp', 3992),
               ws_name_buf=tagged('trp', 3994), player=tagged('trp', 0))
    load, event = C.build_workshop(vm.o, ctx, 0)
    vm.run('pctf_initialize')
    for p in range(C.POOL):
        vm.names[POOL + p] = f'troop {p:03d}'

    def draw():
        vm.next_ov, vm.items, vm.vals = 0, {}, {}
        vm.block(load, 0, len(load), {}, [])

    def fire(ov, value=0):
        vm.opened, vm.trigger, vm.trigger2 = [], ov, value
        vm.block(event, 0, len(event), {}, [])
        if 0 in vm.opened:
            draw()

    def edit(gear):
        fire(vm.slot(C.UI_OVERLAY + C.OV_EQUIP))
        vm.run('pctf_eq_open', 0)
        for ek, item in gear.items():
            vm.gear[(DUMMY, ek)] = item
        vm.run('pctf_eq_collect')
        vm.run('pctf_eq_end')
        draw()

    draw()
    fire(vm.slot(C.UI_OVERLAY + C.OV_NODE), 0)
    edit({0: 1190, 4: 822, 5: 541})
    assert vm.equip[POOL] == [1190, 822, 541, 737]
    fire(vm.slot(C.UI_OVERLAY + C.OV_SRC))
    fire(vm.slot(C.UI_OVERLAY + C.OV_NODE), 4)
    fire(vm.slot(C.UI_OVERLAY + C.OV_PASTE))
    fire(vm.slot(C.WS_OV + C.WK_OK))
    assert vm.equip[POOL + 4] == [1190, 822, 541, 737], '붙여넣기'
    # 찬 칸을 다른 아이템으로 바꾸고, 다른 칸은 비운다
    edit({4: 823, 5: -1, 0: 1469})
    assert vm.equip[POOL + 4] == [1469, 823, 737], ('바꾼 장비가 실제 착용에 반영', vm.equip[POOL + 4])
    assert vm.equip[POOL] == [1190, 822, 541, 737], '원본은 그대로'
    # 기본 장비로 되돌리면 이전 착용이 남지 않는다
    vm.run('pctf_default_equipment', 4)
    assert vm.equip[POOL + 4] == STARTER
    # 로드 복원도 같은 결과
    edit({4: 823})
    want = vm.equip[POOL + 4]
    vm.simulate_reload()
    assert vm.equip[POOL + 4] == want


# ---------------------------------------------------------------------------------------------------------------------
# 배치 시험(최종 검수 수정 지시서 4): 화면을 해석기로 그려 요소별 상자를 구하고 알림 구역·여백·문구를 단정한다.
# 치수는 게임 캡처(build\final\screens, 1920 x 1009)에서 잰 값이다.
#   게임 버튼: 상자 [x - w/2, x + w/2] x [y, y + h]. 글자가 들어가는 안쪽 폭은 0.78 x w, 글자 크기는 높이에 비례(h 38에서 한글 17, 빈칸 12, 나머지 10)
#   글자: 크기 1000에서 한글 18, 빈칸 8, 나머지 9. 여러 줄이면 자리 y는 마지막 줄의 아래 끝이고 줄 간격 18로 위로 쌓인다
#   콤보 선택기: 자리 x에서 왼쪽 159, 너비 317 x 배율. 글자 상자: [x, x + w]. 숫자 상자: 너비 90 안팎
ZONE = (20, 360, 85, 190)       # 왼쪽 아래 알림 구역(x0, x1, y0, y1)
LONGEST_NAME = '영원의 불사조 근위대'     # 기본 병종 이름 가운데 가장 긴 것


def glyph_w(s, han, sp, etc):
    return sum(han if ord(ch) > 127 else sp if ch == ' ' else etc for ch in s)


def btn_margin(text, w, h=38):
    """게임 버튼에서 글자 양옆에 남는 여백(한쪽)."""
    return (0.78 * w - glyph_w(text, 17, 12, 10) * h / 38) / 2


def zone_free(b):
    return b[0] >= ZONE[1] or b[2] >= ZONE[3] or b[3] <= ZONE[2] or b[1] <= ZONE[0]


def shot(vm, load, plane):
    """화면을 새로 그리고 [(겹침, 종류, 문구 이름, (x0, x1, y0, y1))]을 낸다. 종류: button·text·box·num·combo·plate·rule·icon·cell."""
    vm.next_ov = 0
    for d in (vm.pos, vm.sizes, vm.kinds, vm.made, vm.labels, vm.boxes, vm.items, vm.vals, vm.colors, vm.meshes):
        d.clear()
    vm.block(load, 0, len(load), {}, [])
    out = []
    for ov in range(vm.next_ov):
        if ov not in vm.pos:
            continue
        (x, y), sz, made, kind = vm.pos[ov], vm.sizes.get(ov), vm.made.get(ov), vm.kinds.get(ov, (None,))[0]
        name = vm.labels.get(ov, (None,))[0]
        if ov in vm.boxes:
            out.append((ov, 'num', None, (x, x + 90, y, y + 30)))
        elif ov in vm.items:
            s = (sz or (1000,))[0] / 1000; out.append((ov, 'combo', None, (x - 159, x - 159 + 317 * s, y, y + 30 * s)))
        elif kind == 'cell':
            s = (sz or (1000,))[0] * 0.0986; out.append((ov, 'cell', None, (x, x + s, y, y + s)))
        elif kind == 'plane' and vm.meshes.get(ov) == plane:
            w, h = sz[0] / 50, sz[1] / 50; out.append((ov, 'rule' if min(w, h) <= 3 else 'plate', None, (x, x + w, y, y + h)))
        elif kind == 'plane':
            h = sz[0] / 10; out.append((ov, 'icon', None, (x, x + 0.7 * h, y, y + h)))
        elif kind == 'icon':
            continue                                    # 칸 안에 그리는 아이템 그림
        elif made == 'create_game_button_overlay':
            w, h = sz or (140, 40); out.append((ov, 'button', name, (x - w / 2, x + w / 2, y, y + h)))
        elif made == 'create_simple_text_box_overlay':
            out.append((ov, 'box', None, (x, x + sz[0], y, y + 28)))
        elif made == 'create_text_overlay':
            _, flags, t = vm.labels[ov]; s = (sz or (1000,))[0] / 1000; lines = t.split('^')
            w = max(glyph_w(ln, 18, 8, 9) for ln in lines) * s
            x0 = x - w / 2 if flags & 16 else x
            out.append((ov, 'text', name, (x0, x0 + w, y + 6 * s, y + (18 * len(lines) + 1) * s)))
    return out


def layout_tests(report=False):
    """수정 지시서 4의 1절(DSN-23·09·30·12·36): 자리·여백·문구. report=True면 항목별 통과 여부를 모아 낸다(고치기 전 판에서 실패 확인용)."""
    WS, MAIN, TREES, EDITOR, UP, STATS, RECRUIT, CHECK, HELP, PRESET, SETTINGS, PREVIEW, EQ = range(13)
    PLANE = tagged('mesh', 247)

    class Icons(dict):
        def __bool__(self):
            return True

        def get(self, k, d=None):
            return tagged('mesh', 6000)

    def machine(files=None):
        vm = VM(files)
        ctx = dict(data=tagged('trp', DATA), pool=POOL, holders=HOLDERS, q=vm.q, sid=vm.sid, item_count=ITEMS, main_party=0,
                   player=tagged('trp', 0), equip_menu=tagged('menu', 386), tree_names=tagged('trp', 3500),
                   search_holder=tagged('trp', 3990), search_ws=tagged('trp', 3991), search_trees=tagged('trp', 3992),
                   ws_name_buf=tagged('trp', 3994), x_name_buf=tagged('trp', 3995), preset_titles=tagged('trp', PRESET_TITLES),
                   preset_names=tagged('trp', PRESET_NAMES), mesh_slot=tagged('mesh', 253), mesh_plane=PLANE, icons=Icons())
        vm.run('pctf_initialize')
        for p in range(C.POOL):
            vm.names[POOL + p] = LONGEST_NAME
        for t in range(C.MAX_TREES):
            vm.names[3500 + t] = f'트리 {t + 1}'
        return vm, ctx

    def fire(vm, event, ov, value=0):
        assert ov >= 0, '버튼 없음'
        vm.opened, vm.trigger, vm.trigger2 = [], ov, value
        vm.block(event, 0, len(event), {}, [])

    def in_zone(bx):
        return [(k, n, tuple(round(v) for v in b)) for _, k, n, b in bx if k != 'rule' and not zone_free(b)]

    def on_screen(bx):
        return [(k, n, b) for _, k, n, b in bx if b[0] < 0 or b[1] > 1000 or b[2] < 0 or b[3] > 750]

    def named(bx, name):
        got = [(ov, b) for ov, k, n, b in bx if n == name]
        assert got, f'{name} 없음'
        return got[0]

    def apart(boxes):
        for i, p in enumerate(boxes):
            for q in boxes[i + 1:]:
                assert p[0] >= q[1] or q[0] >= p[1] or p[2] >= q[3] or q[2] >= p[3], ('겹침', p, q)

    def margins(vm, bx, names, same_size=True):
        """버튼 문구의 좌우 여백 각 10 이상, 같은 묶음이면 높이(= 글자 크기)가 같다."""
        hs = set()
        for nm in names:
            ov, b = named(bx, nm)
            w, h = b[1] - b[0], b[3] - b[2]; hs.add(h)
            m = btn_margin(vm.labels[ov][2], w, h)
            assert m >= 10, (nm, vm.labels[ov][2], w, h, round(m, 1))
        assert not same_size or len(hs) == 1, ('글자 크기가 다름', names, hs)

    # ---- 070 장비 편집(DSN-23, DSN-18)
    def equip(extra=0):
        vm, ctx = machine()
        for i in range(extra):
            ITEM_TYPES[2000 + i] = 2
        load, run, event, hover = C.build_equip_editor(vm.o, ctx, EQ, WS)
        vm.slots[C.WS_POOL] = 1
        vm.run('pctf_apply_equipment', 0); vm.run('pctf_eq_begin', 0)
        return vm, load, event

    def cleanup():
        for i in [i for i in ITEM_TYPES if i >= 2000]:
            del ITEM_TYPES[i]

    def t_equip_zone():
        try:
            vm, load, event = equip(45)
            bx = shot(vm, load, PLANE)                  # 무기 1 칸(장비 있음): 후보 20, 오른쪽에 강화 선택기
            assert not in_zone(bx), in_zone(bx)
            assert not on_screen(bx), on_screen(bx)
            cells = sorted((b for _, k, _, b in bx if k == 'cell'), key=lambda b: (b[0], -b[2]))
            left = [b for b in cells if b[0] < 180]
            assert len(left) == 9 and len({b[2] for b in left}) == 5 and min(b[2] for b in left) >= 190, '착용 칸 5행이 구역 위'
            grid = [b for b in cells if b[0] >= 180]
            assert len(grid) == 20 and len({b[2] for b in grid}) == 4 and len({b[0] for b in grid}) == 5 and min(b[2] for b in grid) >= 190, '후보 격자 5 x 4가 구역 위'
            fire(vm, event, vm.slot(C.X_SOV + 4)); bx = shot(vm, load, PLANE)      # 빈 머리 칸: 안내 글
            assert not in_zone(bx), in_zone(bx)
        finally:
            cleanup()

    def t_equip_frame():
        try:
            vm, load, event = equip(45)
            fire(vm, event, vm.slot(C.XK + C.XK_NEXT) if shot(vm, load, PLANE) else -1)
            bx = shot(vm, load, PLANE)                  # 2 / 3 쪽: 이전·다음이 함께 있다
            ov, b = named(bx, 'x_title')
            assert vm.pos[ov][0] == 500 and vm.pos[ov][1] >= 686 and vm.labels[ov][1] & 16, ('제목은 위쪽 가운데', vm.pos[ov])
            icons = [b for _, k, _, b in bx if k == 'icon' and b[2] >= 676]
            assert icons and icons[0][1] <= b[0], '제목 왼쪽에 아이콘'
            row = [named(bx, n) for n in ('x_default', 'x_prev', 'x_next', 'x_apply', 'x_cancel')]
            assert all(vm.pos[ov][1] == 24 for ov, _ in row), ('실행 버튼은 하단 줄', [vm.pos[ov] for ov, _ in row])
            xs = [b[0] for _, b in row]
            assert xs == sorted(xs), '왼쪽부터 기본 장비로 | 이전 다음 | 적용 취소(DSN-57)'
            page = named(bx, 'x_page')[1]
            assert row[1][1][1] <= page[0] and page[1] <= row[2][1][0], '쪽 표시는 이전과 다음 사이'
            apart([b for _, b in row] + [page] + [b for _, k, _, b in bx if k == 'icon' and b[3] <= 85])
            assert vm.labels[row[3][0]][2] == '적용' and vm.labels[row[4][0]][2] == '취소'
            margins(vm, bx, ('x_default', 'x_prev', 'x_next', 'x_cancel', 'x_apply'))
        finally:
            cleanup()

    def t_equip_page():
        try:
            vm, load, event = equip(45)                 # 한손 무기 후보 4 + 45 = 49개 -> 3쪽
            shot(vm, load, PLANE)
            first = [vm.slot(C.X_CIT + k) for k in range(vm.slot(C.X_CELLS))]
            want = [100, 101, 104, 1190] + [2000 + i for i in range(45)]
            assert first == want[:20], ('한 쪽 20개', len(first))
            assert vm.labels[named(shot(vm, load, PLANE), 'x_page')[0]][2] == '1 / 3 쪽, 49개'
            fire(vm, event, vm.slot(C.XK + C.XK_NEXT)); shot(vm, load, PLANE)
            assert vm.slot(C.X_CIT) == want[20] and vm.slot(C.X_CELLS) == 20, '21번째 후보가 2쪽 첫 칸'
            fire(vm, event, vm.slot(C.XK + C.XK_NEXT)); shot(vm, load, PLANE)
            assert [vm.slot(C.X_CIT + k) for k in range(vm.slot(C.X_CELLS))] == want[40:] and vm.slot(C.XK + C.XK_NEXT) == -1
            fire(vm, event, vm.slot(C.X_COV + 8))       # 3쪽 마지막 후보를 입힌다
            assert vm.gear[(POOL, 0)] == want[48]
        finally:
            cleanup()

    def t_equip_combo():
        vm, load, event = equip()
        bx = shot(vm, load, PLANE)
        combo = [b for ov, k, _, b in bx if ov == vm.slot(C.XK + C.XK_SIMOD)]
        assert combo, '강화 선택기'
        rules = [b for _, k, _, b in bx if k == 'rule' and b[1] - b[0] <= 3 and b[1] <= combo[0][0] + 40]
        right = max(b[1] for b in rules)
        assert combo[0][0] >= right + 8 and combo[0][1] <= 964, ('강화 선택기는 세로 구분선에서 8 이상', combo[0], right)
        for key in (C.XK_WGRP, C.XK_ENCH):              # 가운데 열의 선택기도 구분선 사이에 든다
            b = [b for ov, _, _, b in bx if ov == vm.slot(C.XK + key)][0]
            left = max(r[1] for r in rules if r[1] <= b[0] + 40)
            assert b[0] >= left + 8 and b[1] <= right - 2 - 8, (key, b)

    def t_equip_search():
        vm, load, event = equip()
        bx = shot(vm, load, PLANE)
        lbl = [b for ov, k, n, b in bx if k == 'text' and vm.labels[ov][2] == '이름 검색']
        assert lbl, '이름 검색 라벨'
        lbl, box = lbl[0], [b for ov, k, _, b in bx if ov == vm.slot(C.XK + C.XK_BOX)][0]
        find, clear = named(bx, 'x_find'), named(bx, 'x_clear')
        assert vm.labels[find[0]][2] == '이름 찾기' and vm.labels[clear[0]][2] == '검색 지우기'
        assert lbl[1] <= box[0] and box[1] <= find[1][0] and find[1][1] <= clear[1][0], ('이름 검색 | 입력칸 | 이름 찾기 | 검색 지우기', lbl, box, find[1], clear[1])
        margins(vm, bx, ('x_find', 'x_clear'))

    # ---- 079 검증 센터, 081 설정(DSN-09), 072·073 능력치(DSN-30)
    def t_check_zone():
        vm, ctx = machine()
        load, event = C.build_check(vm.o, ctx, CHECK, MAIN, EDITOR)
        bx = shot(vm, load, PLANE)
        assert sum(n == 'c_row' for _, _, n, _ in bx) == 8, '한 쪽 8줄'
        assert not in_zone(bx), in_zone(bx)
        assert not on_screen(bx), on_screen(bx)
        apart([b for _, k, n, b in bx if n == 'c_edit'])
        for _ in range(12):
            vm.run('pctf_t_count', 1)
        assert vm.slot(C.S_TREES) == 20
        shot(vm, load, PLANE)
        fire(vm, event, vm.slot(C.C_OV + C.K_C_PAGE)); fire(vm, event, vm.slot(C.C_OV + C.K_C_PAGE))
        bx = shot(vm, load, PLANE)                      # 트리 20개의 3쪽: 4줄
        assert vm.slot(C.UI_T_PAGE) == 2 and sum(n == 'c_row' for _, _, n, _ in bx) == 4 and vm.slot(C.C_OV + C.K_C_PAGE) == -1
        fire(vm, event, vm.slot(C.C_OV + 3))
        assert vm.opened == [EDITOR] and vm.slot(C.UI_S10_TREE) == 19, '3쪽 넷째 줄 = 트리 20'
        assert not in_zone(bx), in_zone(bx)

    def settings(files):
        FILES = {}
        vm, ctx = machine(FILES)
        load, event = C.build_settings(vm.o, ctx, SETTINGS, MAIN)

        def draw():
            for k in range(C.SET_KEYS):
                vm.slots[C.SET_OV + k] = -1
            return shot(vm, load, PLANE)
        draw()
        for i in range(files):
            vm.strs[0] = f'공용 {i + 1}'
            fire(vm, event, vm.slot(C.SET_OV + C.K_SET_X_NAME)); fire(vm, event, vm.slot(C.SET_OV + C.K_SET_X_NEW)); draw()
        return vm, draw()

    def t_settings_zone():
        for files in (0, 2):
            vm, bx = settings(files)
            assert not in_zone(bx), (files, in_zone(bx))
            assert not on_screen(bx), on_screen(bx)
        lbl = named(bx, 'x_new_lbl')[1]
        assert lbl[2] >= 190 or lbl[0] >= 370, ('새 파일 이름 줄', lbl)

    def t_settings_buttons():
        vm, bx = settings(2)
        four = ('x_save', 'x_load', 'x_sync_btn_off', 'x_del')
        margins(vm, bx, four)
        b = [named(bx, n)[1] for n in four]
        assert len({x[0] for x in b}) == 2 and len({x[2] for x in b}) == 2 and len({x[1] - x[0] for x in b}) == 1, ('2 x 2, 같은 폭', b)
        row = [x for _, k, n, x in bx if n in ('x_new_lbl', 'x_new') or (k == 'box')]
        apart(b + row)
        apart([x for _, k, _, x in bx if k == 'button'])
        assert vm.labels[named(bx, 'x_sync_btn_off')[0]][2] == '자동 동기화 끄기'

    def t_stats_zone():
        vm, ctx = machine()
        vm.run('pctf_s_open', 7)
        load, event = C.build_stats(vm.o, ctx, STATS, WS)
        for t, (_, rows) in enumerate(C.STAT_TABS):
            shot(vm, load, PLANE)
            fire(vm, event, vm.slot(C.S_OV + C.K_S_TAB + t))
            bx = shot(vm, load, PLANE)
            assert sum(k == 'num' for _, k, _, _ in bx) == len(rows), (t, len(rows))
            assert not in_zone(bx), (t, in_zone(bx))
            assert not on_screen(bx), on_screen(bx)
            low = min(b[2] for _, k, _, b in bx if k == 'num')
            assert low >= 190, ('맨 아래 줄 상자 아래 끝', t, low)
            apart([b for _, k, _, b in bx if k == 'button'])

    # ---- 080 프리셋(DSN-12, DSN-36 다)
    def presets():
        vm, ctx = machine()
        load, event = C.build_presets(vm.o, ctx, PRESET, MAIN)
        vm.names[PRESET_TITLES + 1] = '기병 트리'
        vm.slots[C.PS_BASE + C.PS_STRIDE] = 1           # 슬롯 2가 차 있다
        vm.slots[C.UI_P_SLOT] = 2                       # 슬롯 3을 골랐다

        def draw():
            for k in range(C.P_KEYS):
                vm.slots[C.P_OV + k] = -1
            return shot(vm, load, PLANE)
        return vm, draw

    def t_preset_buttons():
        vm, draw = presets()
        bx = draw()
        margins(vm, bx, ('p_save', 'p_load', 'p_delete'))
        b = [named(bx, n)[1] for n in ('p_save', 'p_load', 'p_delete')]
        assert len({(x[0], x[1]) for x in b}) == 1, ('같은 열은 같은 폭', b)
        apart([x for _, k, _, x in bx if k in ('button', 'icon')])
        assert not in_zone(bx), in_zone(bx)

    def t_preset_slots():
        vm, draw = presets()
        draw()
        got = [vm.labels[vm.slot(C.P_OV + C.K_P_SLOT + s)][2] for s in range(C.PRESETS)]
        assert got == ['슬롯 1: 빈 슬롯', '슬롯 2: 기병 트리', '슬롯 3: 빈 슬롯'], got
        info = [t for n, _, t in vm.labels.values() if n == 'p_info_empty']
        assert info and info[0].startswith('슬롯 3: 비어 있음'), ('고른 슬롯 안내는 그대로', info)
        vm.slots[C.UI_P_SLOT] = 1; draw()
        info = [t for n, _, t in vm.labels.values() if n == 'p_info_used']
        assert info and info[0].startswith('슬롯 2: 기병 트리'), info

    # ---- 068·076·077 병종 목록(DSN-36 가), 069 병종 편집(DSN-36 나·마), 082 도움말(DSN-36 라)
    def t_list_buttons():
        vm, ctx = machine()
        load, event = C.build_editor(vm.o, ctx, EDITOR, TREES, WS)
        vm.run('pctf_e_open', 0)
        bx = shot(vm, load, PLANE)
        rows = [b for ov, k, _, b in bx if ov in [vm.slot(C.E_OV + r) for r in range(C.E_ROWS)]]
        assert len(rows) == C.E_ROWS
        for b in rows:
            assert btn_margin(LONGEST_NAME, b[1] - b[0], b[3] - b[2]) >= 10, ('편집기 목록 버튼', b)
        assert max(b[1] for b in rows) <= min(r[0] for _, k, _, r in bx if k == 'rule' and r[1] - r[0] <= 3 and r[0] > 200), '목록 버튼이 세로 구분선 안'
        vm, ctx = machine()
        load, event = C.build_upgrade(vm.o, ctx, UP, MAIN)
        vm.stacks = [[5, 3, 0, 0], [POOL, 10, 2, 6], [POOL + 2, 4, 0, 0]]
        vm.gold = 1000
        bx = shot(vm, load, PLANE)
        fire(vm, event, vm.slot(C.U_OV)); bx = shot(vm, load, PLANE)          # 077: 병종을 고른 상태(승급 대상 버튼)
        names = [(ov, b) for ov, k, n, b in bx if k == 'button' and vm.labels[ov][2] == LONGEST_NAME]
        assert len(names) >= 4, len(names)
        for ov, b in names:
            assert btn_margin(LONGEST_NAME, b[1] - b[0], b[3] - b[2]) >= 10, ('승급 이름 버튼', b)
        apart([b for _, k, _, b in bx if k == 'button'])
        row = [b for _, _, n, b in bx if n == 'u_row']
        assert all(r[0] >= max(b[1] for _, b in names if b[0] < 200) for r in row), '보유 수 글자가 목록 버튼과 겹치지 않는다'
        assert not in_zone(bx), in_zone(bx)

    def workshop():
        vm, ctx = machine()
        load, event = C.build_workshop(vm.o, ctx, WS)
        return vm, load, event

    def t_workshop_buttons():
        vm, load, event = workshop()
        bx = shot(vm, load, PLANE)
        margins(vm, bx, ('ws_apply',), False)
        margins(vm, bx, ('ws_src', 'ws_paste', 'ws_reset'))
        apart([b for _, k, _, b in bx if k in ('button', 'icon')])
        vm.slots[C.WS_NAME_SET], vm.slots[C.WS_EDIT_POOL] = 1, vm.slot(C.WS_POOL)     # 이름을 고친 상태: 입력 되돌리기 버튼
        bx = shot(vm, load, PLANE)
        if any(n == 'ws_revert' for _, _, n, _ in bx):
            margins(vm, bx, ('ws_apply', 'ws_revert'))
            apart([b for _, k, _, b in bx if k in ('button', 'icon')])

    def t_workshop_numbers():
        vm, load, event = workshop()
        shot(vm, load, PLANE)
        p = vm.slot(C.WS_POOL) - 1
        vm.slots[C.UW_BASE + p * C.UW_STRIDE + C.UW_COST], vm.slots[C.UW_BASE + p * C.UW_STRIDE + C.UW_WAGE] = C.UW_MAX_COST, C.UW_MAX_WAGE
        vm.slots[C.UXP_BASE + p] = C.UXP_MAX
        bx = shot(vm, load, PLANE)
        left = set()
        for lbl, key, hint in (('ws_ucost', C.WK_UCOST, 'ws_ucost_hint'), ('ws_wage', C.WK_WAGE, 'ws_wage_hint'), ('ws_uxp', C.WK_UXP, 'ws_uxp_hint')):
            kind, box = [(k, b) for ov, k, _, b in bx if ov == vm.slot(C.WS_OV + key)][0]
            row = [named(bx, lbl)[1], box, named(bx, hint)[1]]
            assert kind == 'box', (lbl, kind)
            apart(row)
            assert row[0][1] <= box[0] and box[1] <= row[2][0] and row[2][1] <= 950, ('이름표 | 상자 | 안내', lbl, row)
            left.add(box[0])
        left |= {b[0] for ov, k, _, b in bx if ov == vm.slot(C.WS_OV + C.WK_LV)}
        assert len(left) == 1, ('네 칸의 왼쪽 끝', left)

    # ---- 상태 줄(O30): 13개 화면 모두에서 가장 긴 알림도 다른 글자·아이콘·버튼과 겹치지 않는다
    def t_status_line():
        texts = ('[까마귀 창 기사단 군단] 파일을 불러오지 못했습니다. 동기화는 켜졌고 다음 저장 때 지금 데이터를 씁니다',
                 '[까마귀 창 기사단 군단] 파일의 트리, 병종, 설정을 불러왔습니다')

        def prepare(name):
            vm, ctx = machine({})
            ctx['status_holder'] = tagged('trp', 3993)
            o = vm.o
            for k in range(C.TREES + 13):
                vm.slots[C.UI_SCREEN_OV + k] = -1
            if name in ('메인', '트리 관리'):
                core = C.build_core_screens(o, ctx, MAIN, TREES, WS, tagged('menu', 77))
                return vm, ctx, core[:2] if name == '메인' else core[2:]
            if name == '트리 편집기':
                vm.run('pctf_e_open', 0)
                return vm, ctx, C.build_editor(o, ctx, EDITOR, TREES, WS)
            if name == '전용 승급':
                vm.stacks = [[5, 3, 0, 0], [POOL, 10, 2, 6], [POOL + 2, 4, 0, 0]]
                return vm, ctx, C.build_upgrade(o, ctx, UP, MAIN)
            if name == '능력치':
                vm.run('pctf_s_open', 7)
                return vm, ctx, C.build_stats(o, ctx, STATS, WS)
            if name == '장비':
                e_load, _, e_event, _ = C.build_equip_editor(o, ctx, EQ, WS)
                vm.slots[C.WS_POOL] = 1
                vm.run('pctf_apply_equipment', 0); vm.run('pctf_eq_begin', 0)
                return vm, ctx, (e_load, e_event)
            return vm, ctx, {'병종 편집': lambda: C.build_workshop(o, ctx, WS), '미리보기': lambda: C.build_preview(o, ctx, PREVIEW, WS),
                             '모집': lambda: C.build_recruit(o, ctx, RECRUIT, MAIN), '도움말': lambda: C.build_help(o, ctx, HELP, MAIN),
                             '검증': lambda: C.build_check(o, ctx, CHECK, MAIN, EDITOR), '프리셋': lambda: C.build_presets(o, ctx, PRESET, MAIN),
                             '설정': lambda: C.build_settings(o, ctx, SETTINGS, MAIN)}[name]()

        screens = ('메인', '트리 관리', '트리 편집기', '병종 편집', '미리보기', '전용 승급', '모집', '도움말', '검증', '능력치', '프리셋', '설정', '장비')
        assert len(screens) == 13
        for name in screens:
            vm, ctx, (load, event) = prepare(name)
            load = C.with_status(vm.o, ctx, load, event)[0]
            for text in texts:
                vm.names[3993] = text
                bx = shot(vm, load, PLANE)
                ov, line = named(bx, 'status_line')
                assert vm.labels[ov][2] == text and line[3] <= 750, (name, vm.labels[ov][2], line)
                hit = [(k, n, vm.labels.get(i, (0, 0, ''))[2], b) for i, k, n, b in bx
                       if i != ov and k in ('text', 'button', 'icon', 'box', 'num', 'combo', 'cell')
                       and line[0] < b[1] and b[0] < line[1] and line[2] < b[3] and b[2] < line[3]]
                assert not hit, (name, line, hit)

    def t_workshop_count():
        vm, load, event = workshop()
        bx = shot(vm, load, PLANE)
        assert vm.labels[named(bx, 'ws_count')[0]][2] == f'{C.POOL}개 중 1번째', vm.labels[named(bx, 'ws_count')[0]][2]
        fire(vm, event, vm.slot(C.UI_OVERLAY + C.OV_NODE), 6)
        bx = shot(vm, load, PLANE)
        assert vm.labels[named(bx, 'ws_count')[0]][2] == f'{C.POOL}개 중 7번째', vm.labels[named(bx, 'ws_count')[0]][2]
        fire(vm, event, vm.slot(C.WS_OV + C.WK_NEXT)); bx = shot(vm, load, PLANE)
        assert vm.labels[named(bx, 'ws_count')[0]][2] == f'{C.POOL}개 중 {C.WS_ROWS + 1}번째', '다음 쪽의 첫 병종'

    def t_help():
        vm, ctx = machine()
        load, event = C.build_help(vm.o, ctx, HELP, MAIN)
        bx = shot(vm, load, PLANE)
        ov, b = named(bx, 'h_text')
        lines = vm.labels[ov][2].split('^')
        assert len(lines) == 12 and lines[8] == '' and all(lines[:8]) and all(lines[9:]), '화면별 8줄 + 빈 줄 + 공통 3줄'
        card = max((p for _, k, _, p in bx if k == 'plate' and p[3] > 600), key=lambda p: p[3] - p[2])
        top = vm.pos[ov][1] + 18 * len(lines) + 1
        assert 15 <= card[3] - top <= 25 and b[2] >= card[2] + 10, ('본문 위 여백 20 안팎, 카드 안', card, top, b)

    # ---- 표에 없던 화면도 평소 상태에서 구역을 침범하지 않는다(066·067·068·069·075·076·078·082)
    def t_other_zone():
        vm, ctx = machine()
        main_load, _, trees_load, _ = C.build_core_screens(vm.o, ctx, MAIN, TREES, WS, tagged('menu', 77))
        bad = {}
        for name, load in (('066', main_load), ('067', trees_load)):
            for k in range(C.TREES + 13):
                vm.slots[C.UI_SCREEN_OV + k] = -1
            bad[name] = in_zone(shot(vm, load, PLANE))
        vm.run('pctf_e_open', 0)
        bad['068'] = in_zone(shot(vm, C.build_editor(vm.o, ctx, EDITOR, TREES, WS)[0], PLANE))
        bad['069'] = in_zone(shot(vm, C.build_workshop(vm.o, ctx, WS)[0], PLANE))
        for ek in range(9):
            vm.inv[(POOL, ek)] = 100                   # 미리보기: 9칸 모두 장비가 있는 병종
        bx = shot(vm, C.build_preview(vm.o, ctx, PREVIEW, WS)[0], PLANE)
        bad['075'] = in_zone(bx)
        cards = [b for _, k, _, b in bx if k == 'plate' and b[3] - b[2] > 300]
        rows = [b for _, _, n, b in bx if n == 'v_item']
        assert len(rows) == 9 and len(cards) == 2 and all(r[2] >= c[2] + 10 for r in rows for c in cards), ('미리보기 장비 9줄이 카드 안', rows[-1], cards)
        vm.stacks = [[5, 3, 0, 0], [POOL, 10, 2, 6], [POOL + 2, 4, 0, 0]]
        bad['076'] = in_zone(shot(vm, C.build_upgrade(vm.o, ctx, UP, MAIN)[0], PLANE))
        bad['078'] = in_zone(shot(vm, C.build_recruit(vm.o, ctx, RECRUIT, MAIN)[0], PLANE))
        bad['082'] = in_zone(shot(vm, C.build_help(vm.o, ctx, HELP, MAIN)[0], PLANE))
        assert not any(bad.values()), {k: v for k, v in bad.items() if v}

    # ---- 숙련 이름(R2-WC24-P): 게임 번역의 긴 이름도 능력치 화면의 '-' 버튼과 미리보기의 왼쪽 카드를 넘지 않는다
    def t_prof_names():
        vm, ctx = machine()
        vm.run('pctf_s_open', 7)
        load, event = C.build_stats(vm.o, ctx, STATS, WS)
        shot(vm, load, PLANE)
        fire(vm, event, vm.slot(C.S_OV + C.K_S_TAB + 1))
        bx = shot(vm, load, PLANE)
        names = [(vm.labels[ov][2], b) for ov, k, n, b in bx if k == 'text' and (n or '').startswith('stat') and n != 'status_line']
        minus = min(b[0] for _, _, n, b in bx if n == 's_minus')
        assert len(names) == len(C.STAT_TABS[1][1]) and all(b[1] < minus for _, b in names), ('이름표와 - 버튼', names, minus)
        bx = shot(vm, C.build_preview(vm.o, ctx, PREVIEW, WS)[0], PLANE)
        right = min(b[1] for _, k, _, b in bx if k == 'plate' and b[3] - b[2] > 300)
        text = re.sub(r'\{reg\d\}', '999', C.QSTR['v_prof'].replace('{!}', ''))
        wide = max(glyph_w(ln, 18, 8, 9) for ln in text.split('^')) * 0.92 + 68
        assert wide <= right == 482, ('미리보기 숙련 줄의 오른쪽 끝', wide, right)

    # ---- 기술 이름(지시서 5 W2): 게임 번역(languages/ko/skills.csv)의 이름으로 보이고, 능력치 화면의 '-' 버튼과 미리보기의 왼쪽 카드를 넘지 않는다.
    #      명세의 키(STAT_ROWS의 이름)는 예전 그대로다(군단 파일·tree_cfg.py·trees/가 쓴다)
    def t_skill_names():
        keys = ['강철 피부', '강타', '강투', '강궁', '무기 숙련', '방패', '운동', '승마', '기마 궁술']
        shown = ['강인함', '타격술', '투척술', '궁술', '무기 숙련', '방패', '육상', '승마술', '기마 궁술']
        assert [r[2] for r in C.STAT_ROWS if r[0] == 2] == keys, '명세의 키는 그대로'
        vm, ctx = machine()
        vm.run('pctf_s_open', 7)
        load, event = C.build_stats(vm.o, ctx, STATS, WS)
        shot(vm, load, PLANE)
        seen = []
        for tab in (2, 3):
            fire(vm, event, vm.slot(C.S_OV + C.K_S_TAB + tab))
            bx = shot(vm, load, PLANE)
            names = [(vm.labels[ov][2], b) for ov, k, n, b in bx if k == 'text' and re.fullmatch(r'stat\d+', n or '')]
            minus = min(b[0] for _, _, n, b in bx if n == 's_minus')
            assert len(names) == len(C.STAT_TABS[tab][1]) and all(b[1] < minus for _, b in names), ('이름표와 - 버튼', names, minus)
            seen += [t for t, _ in names]
        assert seen == [f'{n} (0~{C.SKILL_MAX})' for n in shown], ('능력치 줄의 기술 이름', seen)
        tabs = [vm.labels[named(bx, f'stab{t}')[0]][2] for t in range(len(C.STAT_TABS))]      # 지시서 5 W8: 게임 이름은 '기술'
        assert tabs == ['속성', '숙련', '전투 기술', '기동 기술'], ('능력치 탭 이름', tabs)
        left = {k: v for k, v in C.QSTR.items() if '스킬' in v}
        assert not left, ("'스킬'이 남은 문구", left)
        text = C.QSTR['v_skill'].replace('{!}', '')
        assert re.findall(r'([가-힣][가-힣 ]*) \{reg(\d)\}', text) == [(n, str(j + 1)) for j, n in enumerate(shown)], ('미리보기의 기술 이름', text)
        old = re.compile('강철 피부|강타|강투|강궁|운동|승마(?!술)')
        left = {k: v for k, v in C.QSTR.items() if old.search(v)}
        assert not left, ('옛 기술 이름이 남은 문구', left)
        bx = shot(vm, C.build_preview(vm.o, ctx, PREVIEW, WS)[0], PLANE)
        right = min(b[1] for _, k, _, b in bx if k == 'plate' and b[3] - b[2] > 300)
        x0 = named(bx, 'v_skill')[1][0]
        wide = max(glyph_w(ln, 18, 8, 9) for ln in re.sub(r'\{reg\d\}', str(C.SKILL_MAX), text).split('^')) * 0.9 + x0
        assert wide <= right == 482, ('미리보기 기술 줄의 오른쪽 끝', wide, right)

    # ---- 2절: 용어와 버튼 이름(DSN-40, DSN-21d)
    def t_words():
        Q = {k: v.replace('{!}', '') for k, v in C.QSTR.items()}
        assert not old_words(list(C.QSTR.values())), old_words(list(C.QSTR.values()))
        want = dict(ws_title='병종 편집', s01_workshop='병종 편집', s10_open='병종 편집', ws_close='뒤로', s_back='뒤로', e_back='뒤로', ws_reserve='완료',
                    s01_camp='뒤로', set_title='병종 공방 설정', set_reset='병종 공방 전체 초기화', h_title='병종 공방 도움말',
                    e_check='검증', c_recheck='다시 검증', t_prev='이전', t_next='다음', x_prev='이전', x_next='다음', e_prev='이전', e_next='다음',
                    u_minus='-1', u_plus='+1', search_hint='이름 검색', x_clear='검색 지우기', ws_clear='검색 지우기')
        assert {k: Q[k] for k in want} == want, {k: Q[k] for k in want if Q[k] != want[k]}
        assert Q['set_info'].startswith('병종 공방 사용: ') and '공방 병종의 계통' in Q['h_text'] and '병종 편집: 필터와' in Q['h_text'] and '미리 만든 병종 270개' in Q['h_text']
        assert Q['s01_invalid'].endswith('고치십시오. 고칠 수 없으면 진입 메뉴의 "데이터 오류: 전체 초기화"를 쓰십시오.')
        for k in ('u_info', 'u_total', 'r_info', 'r_cost', 'r_total', 'r_confirm_text', 'set_info'):
            assert ' 디나르' in Q[k] and '}디나르' not in Q[k], (k, Q[k])
        for v in Q.values():                            # 게임 글꼴(한글 완성형 2,350자 + ASCII)
            odd = sorted({ch for ch in v if ord(ch) > 127 and not ('가' <= ch <= '힣' and len(ch.encode('euc-kr', 'ignore')) == 2)})
            assert not odd, (v, odd)
        vm, bx = settings(0)                            # 설정 화면의 복귀 버튼만 '완료'
        lbl = vm.labels[vm.slot(C.SET_OV + C.K_SET_BACK)]
        assert (lbl[0], lbl[2]) == ('ws_reserve', '완료'), lbl
        vm, ctx = machine()
        bx = shot(vm, C.build_help(vm.o, ctx, HELP, MAIN)[0], PLANE)
        assert vm.labels[named(bx, 'e_back')[0]][2] == '뒤로', '도움말은 뒤로 그대로'

    # ---- 6절: 공통 용어(DSN-41). 부대·야영·소지품·빈칸
    def t_terms():
        Q = {k: v.replace('{!}', '') for k, v in C.QSTR.items()}
        left = {k: v for k, v in Q.items() if any(w in v for w in ('파티', '캠프', '인벤토리', '빈 칸'))}
        assert not left, left
        assert Q['x_empty'] == '빈칸입니다.^가운데 후보를 누르면 입힙니다.' and Q['u_list'].startswith('부대 병종') and Q['u_none'] == '부대에 병종 공방 병종이 없습니다'
        assert '부대의 병력 수' in Q['s10_confirm'] and '부대 화면에서' in Q['h_text'] and '부대 인원' in Q['r_confirm_text'] and '부대 빈자리' in Q['r_err3']
        vm, load, event = equip()                       # '가운데 후보'라는 말이 맞는지: 후보 격자가 두 세로 구분선 사이에 있다
        bx = shot(vm, load, PLANE)
        rules = sorted(b[0] for _, k, _, b in bx if k == 'rule' and b[1] - b[0] <= 3 and b[3] - b[2] > 300)
        grid = [b for _, k, _, b in bx if k == 'cell' and b[0] >= 180]
        assert len(rules) == 2 and all(rules[0] < b[0] and b[1] < rules[1] for b in grid), '후보 격자는 가운데 열'
        vm, ctx = machine()                             # 능력치 이름은 게임 번역과 같다(V086, R2-WC24-P)
        vm.run('pctf_s_open', 7)
        bx = shot(vm, C.build_stats(vm.o, ctx, STATS, WS)[0], PLANE)
        assert vm.labels[named(bx, 'stat3')[0]][2] == '매력 (3~999)' and '카리스마' not in Q['v_attr'], (vm.labels[named(bx, 'stat3')[0]][2], Q['v_attr'])
        assert (Q['stat6'], Q['stat8'], Q['stat9']) == ('장병기 (0~999)', '쇠뇌 (0~999)', '투척 무기 (0~999)'), (Q['stat6'], Q['stat8'], Q['stat9'])
        assert Q['v_prof'].startswith('한손 무기 {reg1}  양손 무기 {reg2}  장병기 {reg3}^활 ') and not any(w in Q['v_prof'] for w in ('폴암', '석궁')), Q['v_prof']
        assert (Q['stat0'], Q['stat2']) == ('근력 (3~999)', '지력 (3~999)') and Q['v_attr'] == '근력 {reg1}  민첩 {reg2}  지력 {reg3}  매력 {reg4}', (Q['stat0'], Q['stat2'], Q['v_attr'])

    def search_row(vm, bx, box_ov, find, clear):
        lbl = named(bx, 'search_hint')
        assert vm.labels[lbl[0]][2] == '이름 검색' and not vm.labels[lbl[0]][1] & 16, '라벨은 왼쪽 맞춤'
        box = [b for ov, _, _, b in bx if ov == box_ov][0]
        f, c = [b for ov, _, _, b in bx if ov == find][0], [b for ov, _, _, b in bx if ov == clear][0]
        assert vm.labels[find][2] == '이름 찾기' and vm.labels[clear][2] == '검색 지우기'
        assert lbl[1][1] <= box[0] and box[1] <= f[0] and f[1] <= c[0] and c[1] <= 964, ('이름 검색 | 입력칸 | 이름 찾기 | 검색 지우기', lbl[1], box, f, c)
        assert abs(f[2] - box[2]) <= 4 and f[2] == c[2] and abs(lbl[1][2] - box[2]) <= 16, '한 줄'
        apart([b for _, k, _, b in bx if k in ('button', 'box')])

    def t_search_rows():
        vm, ctx = machine()
        _, _, trees_load, _ = C.build_core_screens(vm.o, ctx, MAIN, TREES, WS, tagged('menu', 77))
        bx = shot(vm, trees_load, PLANE)
        search_row(vm, bx, vm.slot(C.T_OV + C.TK_SEARCH), vm.slot(C.T_OV + C.TK_FIND), vm.slot(C.T_OV + C.TK_CLEAR))
        vm.run('pctf_e_open', 0)
        bx = shot(vm, C.build_editor(vm.o, ctx, EDITOR, TREES, WS)[0], PLANE)
        search_row(vm, bx, vm.slot(C.E_OV + C.K_SEARCH), vm.slot(C.E_OV + C.K_SEARCH_GO), vm.slot(C.E_OV + C.K_SEARCH_CLEAR))
        vm, load, event = equip()
        bx = shot(vm, load, PLANE)
        search_row(vm, bx, vm.slot(C.XK + C.XK_BOX), vm.slot(C.XK + C.XK_FIND), vm.slot(C.XK + C.XK_CLEAR))
        vm, load, event = workshop()                    # 069는 처음부터 이 구성(라벨 문구만 확인)
        bx = shot(vm, load, PLANE)
        assert vm.labels[named(bx, 'ws_search_lbl')[0]][2] == '이름 검색'

    def t_long_buttons():
        vm, ctx = machine()
        main_load, _, trees_load, _ = C.build_core_screens(vm.o, ctx, MAIN, TREES, WS, tagged('menu', 77))
        bx = shot(vm, main_load, PLANE)
        margins(vm, bx, ('s01_camp',)); apart([b for _, k, _, b in bx if k == 'button'])
        assert vm.labels[named(bx, 's01_camp')[0]][2] == '뒤로'
        bx = shot(vm, trees_load, PLANE)
        margins(vm, bx, ('s10_open', 's10_edit')); apart([b for _, k, _, b in bx if k in ('button', 'icon')])
        vm, bx = settings(2)
        margins(vm, bx, ('set_reset',)); apart([b for _, k, _, b in bx if k in ('button', 'icon')])
        assert not in_zone(bx)

    # ---- 수정 지시서 7: DSN-42(확인·입력 상태의 하단 바 띠), DSN-55·56(병종 편집 버튼), DSN-57(장비 편집 하단 순서)
    class Named(dict):
        """아이콘 이름마다 다른 메시 번호를 준다(어느 아이콘인지 보려고)."""
        def __bool__(self):
            return True

        def get(self, k, d=None):
            return tagged('mesh', 7000 + self.setdefault(k, len(self)))

    def icon_left_of(vm, bx, ic, name):
        """name 버튼의 바로 왼쪽 아이콘: (아이콘 이름, 상자)."""
        btn = named(bx, name)[1]
        left = [(ov, b) for ov, k, _, b in bx if k == 'icon' and b[1] <= btn[0] + 4 and b[2] < btn[3] and b[3] > btn[2]]
        assert left, f'{name} 왼쪽 아이콘 없음'
        ov, b = max(left, key=lambda t: t[1][1])
        return {tagged('mesh', 7000 + v): k for k, v in ic.items()}[vm.meshes[ov]], b

    def band(vm, bx):
        return sum(k == 'plate' and (b[0], b[2], b[1] - b[0], b[3] - b[2]) == (36, 14, 928, 60) and vm.colors.get(ov) == [0x2C2418, 0x70]
                   for ov, k, _, b in bx)

    def t_confirm_band():
        got, bad = {}, []

        def see(name, vm, load, event, slot, mode, cancel, want=None, back=0):
            """상태 mode로 그려 띠 수를 적고, 확인·입력 상태면 취소 버튼이 상태를 back으로 되돌리는지 본다."""
            vm.slots[slot] = mode; bx = shot(vm, load, PLANE); got[name, mode] = band(vm, bx)
            want = (0 if mode else 1) if want is None else want
            if got[name, mode] != want:
                bad.append((name, mode, got[name, mode]))
            low = [n for _, k, n, b in bx if k == 'button' and b[3] <= 74]
            assert bool(low) == bool(want), ('하단 바의 버튼과 띠가 함께 있거나 함께 없다', name, mode, low)
            assert not in_zone(bx), (name, mode, in_zone(bx))
            if mode and cancel is not None:
                fire(vm, event, vm.slot(cancel)); assert vm.slot(slot) == back, ('취소', name, mode, vm.slot(slot))

        vm, load, event = workshop()                    # 069 병종 편집: 붙여넣기·초기화 확인
        for m in (0, 1, 2, C.WS_LEAVE):
            see('069', vm, load, event, C.WS_DIALOG, m, C.WS_OV + C.WK_CANCEL)
        vm, ctx = machine()                             # 067 트리 관리: 초기화·비우기 확인, 이름 변경·복제 입력
        _, _, load, event = C.build_core_screens(vm.o, ctx, MAIN, TREES, WS, tagged('menu', 77))
        for m in (0, C.D_RESET, C.D_RENAME, C.D_CLEAR, C.D_CLONE):
            see('067', vm, load, event, C.UI_DIALOG, m, C.UI_SCREEN_OV + C.S10_CANCEL)
        for _ in range(12):
            vm.run('pctf_t_count', 1)
        assert vm.slot(C.S_TREES) == 20                 # 트리가 8개를 넘으면 복제 입력의 하단 바에 쪽 버튼이 있다: 띠가 남는다
        vm.slots[C.UI_DIALOG] = C.D_CLONE; bx = shot(vm, load, PLANE)
        assert vm.slot(C.UI_SCREEN_OV + C.S10_PAGE) >= 0 and band(vm, bx) == 1, ('복제 입력의 쪽 버튼과 띠', band(vm, bx))
        vm, ctx = machine()                             # 068 트리 편집기: 제거·시작 지정 확인, 나가기 3버튼. 고르기 상태(추가·연결·해제)는 하단 바에 쪽 표시가 있다
        load, event = C.build_editor(vm.o, ctx, EDITOR, TREES, WS)
        vm.run('pctf_e_open', 0); vm.slots[C.UI_E_NODE] = 1
        for m in (C.E_NORMAL, C.E_ADD, C.E_CONNECT, C.E_DISCONNECT):
            vm.slots[C.UI_E_MODE] = m; bx = shot(vm, load, PLANE); got['068', m] = band(vm, bx)
            if got['068', m] != 1:
                bad.append(('068', m, got['068', m]))
        for m in (C.E_REMOVE, C.E_ROOT, C.E_LEAVE):
            see('068', vm, load, event, C.UI_E_MODE, m, C.E_OV + C.K_CANCEL, back=C.E_NORMAL)
        vm, ctx = machine()                             # 071~074 능력치: 나가기 3버튼
        vm.run('pctf_s_open', 7)
        load, event = C.build_stats(vm.o, ctx, STATS, WS)
        for m in (0, 1):
            see('072', vm, load, event, C.UI_S_MODE, m, C.S_OV + C.K_S_STAY)
        vm, ctx = machine()                             # 078 모집 확인
        load, event = C.build_recruit(vm.o, ctx, RECRUIT, MAIN)
        for m in (0, 1):
            see('078', vm, load, event, C.UI_R_MODE, m, C.R_OV + C.K_R_CANCEL)
        vm, draw = presets()                            # 080 프리셋 덮어쓰기·삭제 확인
        load, event = C.build_presets(vm.o, machine()[1], PRESET, MAIN)
        for m in (0, 1, 2):
            see('080', vm, load, event, C.UI_P_MODE, m, C.P_OV + C.K_P_CANCEL)
        vm, ctx = machine({})                           # 081 설정 확인 6종
        load, event = C.build_settings(vm.o, ctx, SETTINGS, MAIN)
        for m in (0, C.SET_M_RESET, C.SET_M_LOAD, C.SET_M_SYNC, C.SET_M_SAVE, C.SET_M_DEL, C.SET_M_NEW):
            see('081', vm, load, event, C.UI_SET_MODE, m, C.SET_OV + C.K_SET_CANCEL)
        assert not bad, (f'띠 수가 다른 상태 {len(bad)}개(화면, 상태, 띠 수)', bad)
        assert got['069', C.WS_LEAVE] == 0, 'F05 이탈 확인창에 배경 입력 띠 없음'
        assert sum(n == 0 for n in got.values()) == 20, got  # 기존 19가지와 F05 이탈 확인

    def t_always_band():
        """확인·입력 상태가 없는 화면은 띠가 늘 하나다(066·070·075·076·079·082)."""
        vm, ctx = machine()
        main_load = C.build_core_screens(vm.o, ctx, MAIN, TREES, WS, tagged('menu', 77))[0]
        vm.stacks = [[5, 3, 0, 0], [POOL, 10, 2, 6]]
        loads = {'066': main_load, '075': C.build_preview(vm.o, ctx, PREVIEW, WS)[0], '076': C.build_upgrade(vm.o, ctx, UP, MAIN)[0],
                 '079': C.build_check(vm.o, ctx, CHECK, MAIN, EDITOR)[0], '082': C.build_help(vm.o, ctx, HELP, MAIN)[0]}
        got = {name: band(vm, shot(vm, load, PLANE)) for name, load in loads.items()}
        vm, load, event = equip()
        got['070'] = band(vm, shot(vm, load, PLANE))
        assert set(got.values()) == {1}, got
        for name, load in loads.items():                # 제목 아래 선과 제목 아이콘은 그대로
            bx = shot(vm, load, PLANE)
            assert any(k == 'rule' and (b[0], b[2], b[1] - b[0]) == (50, 678, 900) for _, k, _, b in bx), name
            assert any(k == 'icon' and b[2] == 682 for _, k, _, b in bx), name

    def t_confirm_frame():
        """확인 상태에서도 제목 아래 선과 제목 아이콘은 남고, 확인 글·버튼 자리는 그대로다."""
        vm, load, event = workshop()
        vm.slots[C.WS_DIALOG] = 1; bx = shot(vm, load, PLANE)
        assert any(k == 'rule' and (b[0], b[2], b[1] - b[0]) == (50, 678, 900) for _, k, _, b in bx), '제목 아래 선'
        assert any(k == 'icon' and (b[0], b[2]) == (54, 682) for _, k, _, b in bx), '제목 아이콘'
        ok, cancel = vm.slot(C.WS_OV + C.WK_OK), vm.slot(C.WS_OV + C.WK_CANCEL)
        assert vm.pos[ok] == (360, 250) and vm.pos[cancel] == (640, 250) and vm.labels[cancel][2] == '취소', (vm.pos[ok], vm.pos[cancel])
        assert [n for _, k, n, _ in bx if k == 'button'] == ['ws_ok', 'e_cancel'], '확인 상태의 버튼은 실행·취소 둘'

    def t_troop_icon():
        vm, ctx = machine(); ctx['icons'] = ic = Named()
        load, event = C.build_editor(vm.o, ctx, EDITOR, TREES, WS)
        vm.run('pctf_e_open', 0); bx = shot(vm, load, PLANE)
        name, b = icon_left_of(vm, bx, ic, 'e_troop')
        assert name == 'workshop' and (b[0], b[2], b[3] - b[2]) == (754, 216, 32), ('068 병종 편집 버튼의 아이콘', name, b)
        vm, ctx = machine(); ctx['icons'] = ic = Named()
        main_load, _, trees_load, _ = C.build_core_screens(vm.o, ctx, MAIN, TREES, WS, tagged('menu', 77))
        assert icon_left_of(vm, shot(vm, main_load, PLANE), ic, 's01_workshop')[0] == 'workshop'
        assert icon_left_of(vm, shot(vm, trees_load, PLANE), ic, 's10_open')[0] == 'workshop'

    def t_troop_label():
        vm, ctx = machine()
        main_load, _, trees_load, _ = C.build_core_screens(vm.o, ctx, MAIN, TREES, WS, tagged('menu', 77))
        bx = shot(vm, trees_load, PLANE)
        got = vm.labels[named(bx, 's10_open')[0]][2]
        assert got == '병종 편집', got
        assert vm.labels[named(bx, 's10_edit')[0]][2] == '트리 편집'
        assert vm.labels[named(shot(vm, main_load, PLANE), 's01_workshop')[0]][2] == got, '066과 같은 이름'
        vm.run('pctf_e_open', 0)
        bx = shot(vm, C.build_editor(vm.o, ctx, EDITOR, TREES, WS)[0], PLANE)
        assert vm.labels[named(bx, 'e_troop')[0]][2] == got, '068과 같은 이름'

    def t_equip_order():
        vm, ctx = machine(); ctx['icons'] = ic = Named()
        load, run, event, hover = C.build_equip_editor(vm.o, ctx, EQ, WS)
        vm.slots[C.WS_POOL] = 1
        vm.run('pctf_apply_equipment', 0); vm.run('pctf_eq_begin', 0)
        bx = shot(vm, load, PLANE)
        apply_, cancel = named(bx, 'x_apply')[1], named(bx, 'x_cancel')[1]
        assert cancel[0] > apply_[0], ('취소가 적용의 오른쪽', apply_, cancel)
        low = [(b, n) for _, k, n, b in bx if k == 'button' and b[3] <= 74]
        assert max(low)[1] == 'x_cancel', ('맨 오른쪽 버튼', max(low))
        assert icon_left_of(vm, bx, ic, 'x_apply')[0] == 'save' and icon_left_of(vm, bx, ic, 'x_cancel')[0] == 'cancel', '아이콘도 함께 옮긴다'
        assert vm.slot(C.XK + C.XK_APPLY) == named(bx, 'x_apply')[0] and vm.slot(C.XK + C.XK_CANCEL) == named(bx, 'x_cancel')[0]
        assert [named(bx, n)[1] for n in ('x_default',)] == [(72.0, 228.0, 24, 62)], '기본 장비로는 그대로'
        apart([b for _, k, _, b in bx if k in ('button', 'icon') and b[3] <= 85])
        # 수정 지시서 8 DSN-67: 적용·취소의 아이콘은 앞 버튼보다 자기 버튼에 뚜렷이 가깝다(앞 버튼의 오른쪽 끝과 아이콘 왼쪽 끝의 틈 >= 2.5 x 아이콘 오른쪽 끝과 자기 버튼 왼쪽 끝의 틈).
        # 하단 바의 버튼·아이콘이 겹치지 않는 것과 x_default의 상자는 위 두 줄이 본다
        for nm in ('x_apply', 'x_cancel'):
            icb, btn = icon_left_of(vm, bx, ic, nm)[1], named(bx, nm)[1]
            prev = [b[1] for b, _ in low if b[1] <= icb[0]]
            assert prev, ('DSN-67 아이콘 앞 버튼 없음', nm, icb)
            before, own = icb[0] - max(prev), btn[0] - icb[1]
            assert before >= 2.5 * own, ('DSN-67 하단 바 아이콘의 틈(앞 버튼과, 자기 버튼과)', nm, round(before, 1), round(own, 1))

    checks = [('DSN-41 공통 용어', t_terms), ('DSN-40 용어', t_words), ('DSN-40 검색 줄', t_search_rows), ('DSN-40 길어진 버튼', t_long_buttons),
              ('DSN-23 장비 편집 구역', t_equip_zone), ('DSN-23 장비 편집 틀·하단 줄', t_equip_frame), ('DSN-23 쪽당 20', t_equip_page),
              ('DSN-18 강화 선택기와 구분선', t_equip_combo), ('DSN-23 검색 줄', t_equip_search), ('DSN-09 검증 센터', t_check_zone),
              ('DSN-09 설정 구역', t_settings_zone), ('DSN-12 설정 파일 버튼', t_settings_buttons), ('DSN-30 능력치', t_stats_zone),
              ('DSN-12 프리셋 버튼', t_preset_buttons), ('DSN-36 슬롯 문구', t_preset_slots), ('DSN-36 병종 목록 버튼', t_list_buttons),
              ('DSN-36 병종 편집 버튼', t_workshop_buttons), ('DSN-36 순번', t_workshop_count), ('DSN-36 도움말', t_help),
              ('구역: 표에 없던 화면', t_other_zone), ('PCTF2-U01 병종 편집 숫자 칸', t_workshop_numbers), ('O30 상태 줄 자리', t_status_line),
              ('R2-WC24 숙련 이름의 폭', t_prof_names), ('W2 기술 이름과 폭', t_skill_names),
              ('DSN-42 확인·입력 상태의 하단 바 띠', t_confirm_band), ('DSN-42 그 밖의 화면은 띠 하나', t_always_band),
              ('DSN-42 확인 상태의 선·아이콘·버튼', t_confirm_frame), ('DSN-55 병종 편집 아이콘', t_troop_icon),
              ('DSN-56 병종 편집 버튼 이름', t_troop_label), ('DSN-57 장비 편집 적용·취소 순서', t_equip_order)]
    if not report:
        for _, fn in checks:
            fn()
        return
    for name, fn in checks:
        try:
            fn(); print(f'  통과  {name}')
        except Exception as ex:      # noqa: BLE001
            print(f'  실패  {name}: {type(ex).__name__} {str(ex)[:300]}')


if __name__ == '__main__':
    if '--layout' in sys.argv:      # 배치 시험만, 항목별 결과
        layout_tests(report=True)
    else:
        main()
