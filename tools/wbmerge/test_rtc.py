"""전장 지휘(19단계 rtc_patch.py) 시험. 사용: py -I -X utf8 test_rtc.py [18단계 출력(기본 build\\fin12\\module)]

1 범위: 바뀐 파일은 다섯 개, 기존 줄은 훅 자리(모드 옵션 불러오기·이벤트, 개수 줄)만 바뀌고 나머지는 그대로, 전투 템플릿 9곳 끝에 트리거 5개
2 validate.py 오류 0
3 해석기 실행(출력 txt를 기호로 풀어 돌린다. 지형 높이·마우스 광선·장면 경계·에이전트는 가짜 엔진):
  설정 파일, 켜기·끄기(사망 카메라 넘기기 포함), 몸 숨기기·지키기·되돌리기(말 포함), 이동·회전·높이·경계(엔진 카메라를 다시 읽지 않음, 시간 0 대체),
  지면 찾기, 대형 고르기, 클릭 이동·돌격·정지, 힌트 줄, 설정 화면, 모드 옵션 버튼, 전투 트리거
4 중단 조건: 다시 적용, 원본 지도 클릭 처리를 못 찾을 때, Modules 아래 출력"""
import difflib
import math
import os
import re
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
from wbfmt import read_lines, write_lines, load_names, parse_block, block_tokens  # noqa: E402
from port_items import PortError  # noqa: E402
import pf_hooks as H  # noqa: E402
import port_features as pf  # noqa: E402
import rtc_patch as R  # noqa: E402

CRLF, LF = chr(13) + chr(10), chr(10)
SRC = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, 'build', 'fin18', 'base18')
FAIL = []


def check(ok, msg):
    print(('  ok   ' if ok else '  FAIL ') + msg)
    if not ok:
        FAIL.append(msg)


# ------------------------------------------------------------------ 가짜 엔진
class Pos:
    def __init__(self):
        self.o = [0.0, 0.0, 0.0]
        self.r = [[1.0, 0, 0], [0, 1.0, 0], [0, 0, 1.0]]      # 열 = 로컬 x(옆)·y(앞)·z(위) 축

    def copy(self):
        p = Pos(); p.o = list(self.o); p.r = [list(c) for c in self.r]; return p

    def axis(self, k):
        return [self.r[0][k], self.r[1][k], self.r[2][k]]

    def rot(self, axis, deg):
        """로컬 축 둘레로 돌린다: R = R x Rk(deg)."""
        a = math.radians(deg); c, s = math.cos(a), math.sin(a)
        i, j = [(1, 2), (2, 0), (0, 1)][axis]
        for row in self.r:
            vi, vj = row[i], row[j]
            row[i], row[j] = c * vi + s * vj, -s * vi + c * vj


class Done(Exception):
    pass


class VM:
    def __init__(self, mod):
        self.M = mod; self.N = mod.N
        self.scripts = {n: self.M.sym(r[2]) for n, r in mod.scripts().items() if n.startswith('rtc_')}
        self.reset()

    def reset(self):
        self.g = {}; self.regs = {}; self.s = {}; self.pos = {}; self.mult = 1
        self.down, self.clicked = set(), set()
        self.mouse = (500, 375); self.ray = None; self.time = 0
        self.ground = lambda x, y: 0.0
        self.bounds = ((-100.0, -100.0), (100.0, 100.0))
        self.cam = Pos(); self.cam_mode = 0
        self.listen = set(); self.orders = []; self.calls = []; self.msgs = []
        self.files = getattr(self, 'files', {}); self.dicts = {}; self.ovl = {}; self.nov = 0
        self.prsnt = set(); self.started = []; self.duration = None
        self.fallen = False; self.alive = True; self.player = 7; self.team = 1
        self.horse = -1; self.body = {7: Pos()}; self.nodyn = {}; self.vis = {}; self.hp = {7: 63}; self.hp_set = []
        # 대역: 만든 에이전트는 100부터(말은 그 다음 번호), 에이전트별 말·팀, 쓰러진 에이전트, 사라지게 한 것, 준 피해
        self.horses = {}; self.teams = {}; self.dead = set(); self.spawned = []; self.faded = []; self.damage = []
        self.spawn_pos = Pos(); self.next_ag = 100; self.spawn_horse = False; self.spawn_hp = 80; self.spawn_flag = []; self.aslot = {}
        self.class_names = {k: f'C{k}' for k in range(9)}
        # 병종: 장비 칸·개조, 얼굴 키, 성별(대역 전용 병종 복사)
        self.inv = {}; self.imod = {}; self.face = {}; self.ttype = {}

    # 값
    def val(self, a, loc):
        if a.startswith(':l'):
            return loc.get(int(a[2:]), 0)
        if a.startswith('reg') and a[3:].isdigit():
            return self.regs.get(int(a[3:]), 0)
        if a.lstrip('-').isdigit():
            return int(a)
        if a in self.N['var']:
            return self.g.get(a, 0)
        return a      # 레코드 이름

    def put(self, a, v, loc):
        if a.startswith(':l'):
            loc[int(a[2:])] = v
        elif a.startswith('reg'):
            self.regs[int(a[3:])] = v
        else:
            self.g[a] = v

    def P(self, k):
        return self.pos.setdefault(int(k), Pos())

    def fx(self, v):
        return int(round(v * self.mult))

    def fl(self, v):
        return v / self.mult

    def text(self, q):
        return dict((R.Q[k], t) for k, t in R.TEXTS)[q]

    def fmt(self, q):
        t = self.text(q)
        t = re.sub(r'\{s(\d+)\}', lambda m: self.s.get(int(m.group(1)), ''), t)
        return re.sub(r'\{reg(\d+)\}', lambda m: str(self.regs.get(int(m.group(1)), 0)), t)

    def gkey(self, g, alt=0):
        """전장 지휘 게임 키(gk_custom_N)에 배정된 키: 시험에서는 module_controls.ini 기본값."""
        c = R.CUSTOM[g - R.GK_BASE]
        return c[2 + alt]

    # 실행
    def run_script(self, name, *args):
        return self.exec(self.scripts[name], list(args))

    def exec(self, ops, params=None):
        loc = {}
        self.params = params or []
        try:
            self.block(ops, 0, len(ops), loc, params or [])
        except Done:
            pass
        return loc

    def block(self, ops, i, end, loc, params):
        """i부터 end까지. 조건 실패면 False(이 try 블록의 나머지를 건너뜀)."""
        while i < end:
            s = ops[i]; t = s.split(); n = t[0]; neg = n.startswith('!'); n = n.lstrip('!'); orr = n.startswith('or:'); n = n.replace('or:', '')
            if n == 'try_begin' or n == 'try_for_range':
                j = self.match(ops, i)
                if n == 'try_begin':
                    self.tryblock(ops, i + 1, j, loc, params)
                else:
                    a, b = self.val(t[2], loc), self.val(t[3], loc)
                    for x in range(a, b):
                        self.put(t[1], x, loc); self.block(ops, i + 1, j, loc, params)
                i = j + 1; continue
            if orr:                                   # or: 묶음 — 연속한 or: 조건과 그 뒤 하나
                k = i; ok = False
                while True:
                    tk = ops[k].split(); nk = tk[0]; ngk = nk.startswith('!'); nk = nk.lstrip('!'); last = not nk.startswith('or:')
                    nk = nk.replace('or:', '')
                    ok = ok or (self.cond(nk, tk[1:], loc) != ngk)
                    k += 1
                    if last:
                        break
                if not ok:
                    return False
                i = k; continue
            r = self.op(n, t[1:], loc, params)
            if r is not None and r == neg:
                return False
            i += 1
        return True

    def match(self, ops, i):
        d = 0
        for j in range(i, len(ops)):
            n = ops[j].split()[0].lstrip('!').replace('or:', '')
            if n in ('try_begin', 'try_for_range', 'try_for_agents'):
                d += 1
            elif n == 'end_try':
                d -= 1
                if d == 0:
                    return j
        raise AssertionError('try 블록이 닫히지 않음')

    def tryblock(self, ops, i, end, loc, params):
        """try_begin 안: else_try_begin(같은 깊이)으로 나뉜 가지를 차례로, 처음 끝까지 통과한 가지에서 멈춘다."""
        cuts = [i]; d = 0
        for j in range(i, end):
            n = ops[j].split()[0].lstrip('!').replace('or:', '')
            if n in ('try_begin', 'try_for_range', 'try_for_agents'):
                d += 1
            elif n == 'end_try':
                d -= 1
            elif n == 'else_try_begin' and d == 0:
                cuts.append(j + 1)
        bounds = [(a, (cuts[k + 1] - 1) if k + 1 < len(cuts) else end) for k, a in enumerate(cuts)]
        for a, b in bounds:
            if self.block(ops, a, b, loc, params):
                return

    def cond(self, n, a, loc):
        v = lambda k: self.val(a[k], loc)  # noqa: E731
        if n == 'eq':
            return v(0) == v(1)
        if n == 'gt':
            return v(0) > v(1)
        if n == 'ge':
            return v(0) >= v(1)
        if n == 'is_between':
            return v(1) <= v(0) < v(2)
        if n == 'key_is_down':
            return v(0) in self.down
        if n == 'key_clicked':
            return v(0) in self.clicked
        if n == 'game_key_is_down':
            return self.gkey(v(0)) in self.down or self.gkey(v(0), 1) in self.down
        if n == 'game_key_clicked':
            return self.gkey(v(0)) in self.clicked or self.gkey(v(0), 1) in self.clicked
        if n == 'class_is_listening_order':
            return v(1) in self.listen or 9 in self.listen
        if n == 'agent_is_alive':
            return self.alive if v(0) == self.player else (v(0) in self.body and v(0) not in self.dead)
        if n == 'main_hero_fallen':
            return self.fallen
        if n == 'is_presentation_active':
            return a[0] in self.prsnt
        if n == 'dict_load_file_json':
            d = v(0)
            if a[1] not in self.files:
                return False
            self.dicts[d] = dict(self.files[a[1]]); return True
        raise AssertionError(f'조건 연산 없음: {n}')

    def op(self, n, a, loc, params):
        v = lambda k: self.val(a[k], loc)  # noqa: E731
        put = lambda k, x: self.put(a[k], x, loc)  # noqa: E731
        conds = ('eq', 'gt', 'ge', 'is_between', 'key_is_down', 'key_clicked', 'game_key_is_down', 'game_key_clicked', 'class_is_listening_order', 'agent_is_alive', 'main_hero_fallen',
                 'is_presentation_active', 'dict_load_file_json')
        if n in conds:
            return self.cond(n, a, loc)
        if n == 'end_try' or n == 'else_try_begin':
            return None
        if n == 'assign':
            put(0, v(1))
        elif n == 'store_add':
            put(0, v(1) + v(2))
        elif n == 'store_sub':
            put(0, v(1) - v(2))
        elif n == 'store_mul':
            put(0, v(1) * v(2))
        elif n == 'store_div':
            put(0, int(v(1) / v(2)))
        elif n in ('val_add', 'val_sub', 'val_mul', 'val_div', 'val_min', 'val_max'):
            x, y = v(0), v(1)
            put(0, dict(val_add=x + y, val_sub=x - y, val_mul=x * y, val_div=int(x / y) if y else 0, val_min=min(x, y), val_max=max(x, y))[n])
        elif n == 'val_clamp':
            put(0, max(v(1), min(v(0), v(2) - 1)))
        elif n == 'store_script_param_1':
            put(0, params[0])
        elif n == 'store_script_param_2':
            put(0, params[1])
        elif n == 'store_trigger_param_1':
            put(0, self.tp[0])
        elif n == 'store_trigger_param_2':
            put(0, self.tp[1])
        elif n == 'set_fixed_point_multiplier':
            self.mult = v(0)
        elif n == 'convert_to_fixed_point':
            put(0, v(0) * self.mult)
        elif n == 'call_script':
            args = [v(k) for k in range(1, len(a))]
            if a[0] in self.scripts:
                saved = self.params
                self.block(self.scripts[a[0]], 0, len(self.scripts[a[0]]), {}, args)
                self.params = saved
            else:
                self.calls.append((a[0], *args))
        # 위치
        elif n == 'init_position':
            self.pos[int(v(0))] = Pos()
        elif n == 'copy_position':
            self.pos[int(v(0))] = self.P(v(1)).copy()
        elif n == 'position_copy_origin':
            self.P(v(0)).o = list(self.P(v(1)).o)
        elif n in ('position_get_x', 'position_get_y', 'position_get_z'):
            put(0, self.fx(self.P(v(1)).o['xyz'.index(n[-1])]))
        elif n in ('position_set_x', 'position_set_y', 'position_set_z'):
            self.P(v(0)).o['xyz'.index(n[-1])] = self.fl(v(1))
        elif n in ('position_move_x', 'position_move_y', 'position_move_z'):
            p = self.P(v(0)); d = v(1) / 100.0; ax = [0, 0, 0]; ax['xyz'.index(n[-1])] = 1
            vec = ax if (len(a) > 2 and v(2) == 1) else p.axis('xyz'.index(n[-1]))
            p.o = [p.o[k] + vec[k] * d for k in range(3)]
        elif n == 'position_rotate_z_floating':
            self.P(v(0)).rot(2, self.fl(v(1)))
        elif n == 'position_rotate_x_floating':
            self.P(v(0)).rot(0, self.fl(v(1)))
        elif n == 'position_rotate_z':
            self.P(v(0)).rot(2, v(1))
        elif n == 'position_get_rotation_around_z':
            f = self.P(v(1)).axis(1); put(0, int(round(math.degrees(math.atan2(-f[0], f[1])))))
        elif n == 'position_set_z_to_ground_level':
            p = self.P(v(0)); p.o[2] = self.ground(p.o[0], p.o[1])
        elif n == 'get_scene_boundaries':
            (x0, y0), (x1, y1) = self.bounds; self.P(v(0)).o = [x0, y0, 0]; self.P(v(1)).o = [x1, y1, 0]
        elif n == 'get_distance_between_positions':
            p, q = self.P(v(1)).o, self.P(v(2)).o; put(0, int(round(math.dist(p, q) * 100)))
        elif n == 'mouse_get_position':
            self.P(v(0)).o = [self.mouse[0] / 1000, self.mouse[1] / 1000, 0]
        elif n == 'mouse_get_world_projection':
            (o, d) = self.ray; self.P(v(0)).o = list(o); self.P(v(1)).o = [o[k] + d[k] * 3000 for k in range(3)]
        elif n == 'mission_cam_get_position':
            self.pos[int(v(0))] = self.cam.copy()
        elif n == 'mission_cam_set_position':
            self.cam = self.P(v(0)).copy()
        elif n == 'mission_cam_set_mode':
            self.cam_mode = v(0)
        elif n == 'store_application_time':
            put(0, self.time)
        # 명령
        elif n == 'get_player_agent_no':
            put(0, self.player)
        # 몸
        elif n == 'agent_get_position':
            self.pos[int(v(0))] = self.body[v(1)].copy()
        elif n == 'agent_set_position':
            self.body[v(0)] = self.P(v(1)).copy()
            if v(0) == self.horse and self.player in self.body:      # 탄 사람은 말을 따라간다
                self.body[self.player] = self.P(v(1)).copy()
            for r, h in self.horses.items():
                if h == v(0) and r in self.body:
                    self.body[r] = self.P(v(1)).copy()
        elif n == 'agent_get_horse':
            put(0, self.horse if v(1) == self.player else self.horses.get(v(1), -1))
        elif n == 'set_spawn_position':
            self.spawn_pos = self.P(v(0)).copy()
        elif n == 'spawn_agent':
            i = self.next_ag; self.next_ag += 2; self.body[i] = self.spawn_pos.copy(); self.hp[i] = self.spawn_hp; self.spawned.append((a[0], i))
            self.spawn_flag.append(self.g.get('rtc_spawn', 0))
            if self.spawn_horse:
                self.body[i + 1] = self.spawn_pos.copy(); self.horses[i] = i + 1
            self.regs[0] = i
        elif n == 'agent_get_slot':
            put(0, self.aslot.get((v(1), v(2)), 0))
        elif n == 'agent_set_slot':
            self.aslot[(v(0), v(1))] = v(2)
        elif n == 'agent_set_team':
            self.teams[v(0)] = v(1)
        elif n == 'agent_fade_out':
            self.faded.append(v(0))
        elif n == 'agent_set_horse':
            if v(1) < 0:
                self.horses.pop(v(0), None)
            else:
                self.horses[v(0)] = v(1)
        elif n == 'agent_deliver_damage_to_agent':
            self.damage.append((v(0), v(1), v(2)))
            if v(1) == self.player and v(2) >= self.hp.get(self.player, 0):
                self.alive = False; self.fallen = True
        elif n == 'agent_set_no_dynamics':
            self.nodyn[v(0)] = v(1)
        elif n == 'agent_set_visibility':
            self.vis[v(0)] = v(1)
        elif n == 'store_agent_hit_points':
            put(0, self.hp[v(1)])
        elif n == 'agent_set_hit_points':
            self.hp[v(0)] = v(1); self.hp_set.append((v(0), v(1)))
        elif n == 'agent_get_team':
            put(0, self.teams.get(v(1), self.team))
        elif n == 'team_set_order_listener':
            k = v(1); add = v(2) if len(a) > 2 else 0
            if k == -1:
                self.listen = set()
            elif k == 9:
                self.listen = {9}
            else:
                self.listen = (self.listen | {k}) if add else {k}
        elif n == 'team_give_order':
            self.orders.append(('order', v(0), v(1), v(2)))
        elif n == 'team_set_order_position':
            self.orders.append(('pos', v(0), v(1), tuple(round(c, 2) for c in self.P(v(2)).o)))
        elif n == 'try_for_agents':
            raise AssertionError('try_for_agents는 PoP 대형 블록에서만(g_option_formations 0으로 건너뜀)')
        # 글·화면
        elif n == 'display_message':
            self.msgs.append(a[0])
        elif n == 'str_store_string':
            self.s[v(0)] = self.fmt(a[1])
        elif n == 'str_store_class_name':
            self.s[v(0)] = self.class_names[v(1)]
        elif n in ('create_text_overlay', 'create_game_button_overlay', 'create_check_box_overlay', 'create_mesh_overlay'):
            self.nov += 1; put(0, self.nov); self.ovl[self.nov] = dict(kind=n, text=self.fmt(a[1]) if a[1] in dict((R.Q[k], 1) for k, _ in R.TEXTS) else a[1])
        elif n == 'overlay_set_text':
            self.ovl[v(0)]['text'] = self.s.get(v(1), '')
        elif n == 'overlay_set_position':
            self.ovl[v(0)]['pos'] = (self.fx(self.P(v(1)).o[0]), self.fx(self.P(v(1)).o[1]))
        elif n in ('overlay_set_size', 'overlay_set_color', 'overlay_set_alpha', 'overlay_set_val'):
            self.ovl[v(0)][n] = v(1) if n != 'overlay_set_size' else None
        elif n == 'game_key_get_key':
            put(0, self.gkey(v(1), v(2) if len(a) > 2 else 0))
        elif n == 'game_key_get_mapped_key_name':
            self.s[v(0)] = f'<{R.CUSTOM[v(1) - R.GK_BASE][0]}>'
        elif n == 'omit_key_once':
            self.omitted = getattr(self, 'omitted', []) + [v(0)]
        elif n == 'presentation_set_duration':
            self.duration = v(0)
        elif n == 'start_presentation':
            self.started.append(a[0])
        elif n == 'set_show_messages':
            pass
        # 병종(대역 전용 병종 복사)
        elif n == 'troop_get_inventory_slot':
            put(0, self.inv.get((v(1), v(2)), -1))
        elif n == 'troop_set_inventory_slot':
            self.inv[(v(0), v(1))] = v(2)
        elif n == 'troop_get_inventory_slot_modifier':
            put(0, self.imod.get((v(1), v(2)), 0))
        elif n == 'troop_set_inventory_slot_modifier':
            self.imod[(v(0), v(1))] = v(2)
        elif n == 'str_store_troop_face_keys':
            self.s[v(0)] = self.face.get(v(1), '')
        elif n == 'troop_set_face_keys':
            self.face[v(0)] = self.s.get(v(1), '')
        elif n == 'troop_get_type':
            put(0, self.ttype.get(v(1), 0))
        elif n == 'troop_set_type':
            self.ttype[v(0)] = v(1)
        # 설정 파일
        elif n == 'dict_create':
            self.nov += 1; put(0, 1000 + self.nov); self.dicts[1000 + self.nov] = {}
        elif n == 'dict_get_int':
            put(0, self.dicts[v(1)].get(a[2], v(3) if len(a) > 3 else 0))
        elif n == 'dict_set_int':
            self.dicts[v(0)][a[1]] = v(2)
        elif n == 'dict_save_json':
            self.files[a[1]] = dict(self.dicts[v(0)])
        elif n == 'dict_free':
            self.dicts.pop(v(0), None)
        else:
            raise AssertionError(f'연산 없음: {n}')
        return None


# ------------------------------------------------------------------ 시험
def prsnt_ops(mod, d, name):
    L = pf.raw_lines(os.path.join(d, 'presentations.txt'))
    i = next(k for k, x in enumerate(L) if x.split()[:1] == [name])
    out = {}
    for ln in L[i + 1:i + 1 + int(L[i].split()[3])]:
        t = ln.split(); ops, _ = parse_block(t, 1); out[float(t[0])] = mod.sym(ops)
    return L[i], out


def fire(vm, tr):
    """전투 트리거 (조건, 결과): 조건이 통과하면 결과를 실행하고 True."""
    if vm.block(tr[0], 0, len(tr[0]), {}, []):
        vm.exec(tr[1]); return True
    return False


def decoy_tests(vm, cam, run, trig):
    Q = R.Q
    keep, fell, fix = trig[4], trig[-2], trig[-1]
    home = Pos(); home.o = [5.0, 5.0, 10.5]; home.rot(2, 30)

    def on(horse=-1, spawn_horse=False):
        vm.reset(); vm.files = {}; vm.g['deathcam_on'] = 0; vm.spawn_horse = spawn_horse; vm.horse = horse
        vm.body = {vm.player: home.copy()}
        if horse >= 0:
            vm.body[horse] = home.copy()
        vm.teams = {vm.player: 3}; vm.aslot = {(vm.player, R.SLOT_COURAGE): 4321}; vm.exec(cam[-60.0])
    # 켜기: 플레이어를 복사한 대역 전용 병종을 같은 팀·체력으로 몸 자리에
    on()
    d = vm.g['rtc_dec']; dp = vm.body.get(d, Pos())
    check(vm.spawned == [(R.DECOY_TRP, 100)] and d == 100 and vm.teams.get(d) == 3 and vm.hp[d] == 63
          and [round(c, 2) for c in dp.o] == [5.0, 5.0, 10.5] and d not in vm.faded and vm.vis.get(d, 1) == 1 and vm.nodyn.get(d, 0) == 0,
          f'대역: 대역 전용 병종({R.DECOY_TRP})을 팀·체력 맞춰 몸 자리에 ({vm.spawned}, 팀 {vm.teams.get(d)}, 체력 {vm.hp.get(d)})')
    # 복사: 만들기 전에 원본 copy_complete_troop, 장비 0~9칸과 개조, 얼굴 키, 성별. 바뀐 장비도 다음 켜기에 따라간다
    def gear(eq, mods):
        vm.reset(); vm.files = {}; vm.g['deathcam_on'] = 0; vm.body = {vm.player: home.copy()}; vm.teams = {vm.player: 3}
        for k, it in eq.items():
            vm.inv[('trp_player', k)] = it
        for k, m in mods.items():
            vm.imod[('trp_player', k)] = m
        vm.inv[(R.DECOY_TRP, 3)] = 999; vm.face['trp_player'] = 'F00D'; vm.ttype['trp_player'] = 1
        vm.exec(cam[-60.0])
    gear({0: 11, 1: 12, 4: 40, 5: 50, 8: 80}, {5: 7})
    copied = [vm.inv.get((R.DECOY_TRP, k), -1) for k in range(R.EQUIP_SLOTS)]
    check(('copy_complete_troop', 'trp_player', R.DECOY_TRP, 0) in vm.calls and copied == [11, 12, -1, -1, 40, 50, -1, -1, 80, -1]
          and vm.imod.get((R.DECOY_TRP, 5)) == 7 and vm.imod.get((R.DECOY_TRP, 0)) == 0 and vm.face.get(R.DECOY_TRP) == 'F00D' and vm.ttype.get(R.DECOY_TRP) == 1,
          f'대역 복사: 능력치(원본 스크립트), 장비 칸·개조, 얼굴, 성별 ({copied}, {vm.calls[:2]})')
    i_copy = next(k for k, c in enumerate(vm.calls) if c[0] == 'copy_complete_troop')
    check(vm.spawned == [(R.DECOY_TRP, 100)] and i_copy == 0, '대역 복사는 만들기 전에')
    gear({0: 21}, {}); check(vm.inv.get((R.DECOY_TRP, 0)) == 21 and vm.inv.get((R.DECOY_TRP, 1)) == -1, '다음 켜기: 바뀐 장비를 다시 복사(빈 칸도)')
    on(); d = vm.g['rtc_dec']      # gear()는 용기 슬롯을 두지 않으니 기본 켜기로 다시
    check(vm.spawn_flag == [1] and vm.g['rtc_spawn'] == 0 and vm.aslot.get((d, R.SLOT_COURAGE)) == 4321,
          '대역: 만드는 동안만 rtc_spawn 1(원본 부대 조회 생성 트리거를 건너뜀), 건너뛴 슬롯은 플레이어 값으로')
    # 켜 있는 동안: 몸의 체력을 대역에 맞춘다
    vm.hp[d] = 20; fire(vm, keep)
    check(vm.g['rtc_hp'] == 20 and vm.hp[vm.player] == 20 and vm.g['rtc_fell'] == 0, '켜 있는 동안: 몸 체력 = 대역 체력')
    # 끄기: 몸을 대역 자리·방향으로, 대역 체력, 대역은 숨겨 사라지게
    np = Pos(); np.o = [30.0, 40.0, 2.0]; np.rot(2, 90); vm.body[d] = np.copy(); vm.hp[d] = 17
    vm.exec(vm.scripts['rtc_cam_off'])
    b = vm.body[vm.player]; ang = math.degrees(math.atan2(-b.axis(1)[0], b.axis(1)[1]))
    check([round(c, 2) for c in b.o] == [30.0, 40.0, 2.0] and abs(ang - 90) < 0.1 and vm.hp[vm.player] == 17 and vm.vis[vm.player] == 1 and vm.nodyn[vm.player] == 0,
          f'대역과 끄기: 몸을 대역 자리·방향으로, 대역 체력으로 ({[round(c, 2) for c in b.o]}, {ang:.1f}도, 체력 {vm.hp[vm.player]})')
    check(vm.faded == [d] and vm.vis[d] == 0 and vm.nodyn[d] == 1 and abs(vm.body[d].o[0] + 98) < 0.01 and vm.g['rtc_dec'] == -1 and not vm.damage,
          '대역과 끄기: 대역을 숨기고 사라지게(agent_fade_out, 부대 인원 그대로), 기절 없음')
    # 걸어서 싸우던 중: 대역이 말을 받아 나오면 내리고 말을 지운다
    on(spawn_horse=True)
    check(100 not in vm.horses and vm.faded == [101] and vm.vis.get(101) == 0, '걸어서 켜기: 대역의 말을 내리고 사라지게')
    # 말을 탄 채: 대역도 말을 타고, 끄면 플레이어 말을 대역 말 자리로
    on(horse=9, spawn_horse=True)
    check(vm.horses.get(100) == 101 and 101 not in vm.faded, '말 탄 채 켜기: 대역도 말을 탄다')
    mp = Pos(); mp.o = [50.0, 50.0, 0.0]; vm.body[101] = mp.copy(); vm.body[100] = mp.copy()
    vm.exec(vm.scripts['rtc_cam_off'])
    check([round(c, 2) for c in vm.body[9].o] == [50.0, 50.0, 0.0] and [round(c, 2) for c in vm.body[vm.player].o] == [50.0, 50.0, 0.0] and sorted(vm.faded) == [100, 101],
          '말 탄 채 끄기: 플레이어 말을 대역 말 자리로, 대역과 그 말을 사라지게')
    # 대역이 쓰러짐: 전투 트리거가 알리고 끈다. 몸은 대역 자리에서 기절, 사망 카메라가 이어받고 화면은 닫힌다
    on()
    d = vm.g['rtc_dec']; vm.hp[d] = 30; fire(vm, keep)
    vm.dead.add(d); cp = Pos(); cp.o = [12.0, 13.0, 1.0]; vm.body[d] = cp.copy()
    fire(vm, keep); check(vm.g['rtc_fell'] == 1, '대역이 쓰러지면 rtc_fell = 1')
    ok = fire(vm, fell)
    check(ok and vm.msgs == [Q['fell']] and vm.g['rtc_cam'] == -1 and vm.damage == [(vm.player, vm.player, 1000)] and not vm.alive
          and [round(c, 2) for c in vm.body[vm.player].o] == [12.0, 13.0, 1.0] and vm.g['rtc_fell'] == 0 and vm.g['rtc_dec'] == -1,
          f'대역이 쓰러짐: 알리고 끄고, 몸을 대역 자리에서 기절({vm.damage}, {[round(c, 2) for c in vm.body[vm.player].o]})')
    check(vm.faded == [d] and vm.vis[d] == 0 and [round(c, 2) for c in vm.body[d].o] == [12.0, 13.0, 1.0] and vm.g['deathcam_on'] == 1,
          '대역이 쓰러짐: 쓰러진 대역은 그 자리에서 숨겨 사라지게, 사망 카메라가 이어받음')
    vm.duration = None; vm.exec(run); check(vm.duration == 0, '전투 트리거가 끈 뒤 자유 카메라 화면은 다음 프레임에 닫힌다')
    check(not fire(vm, fell) and not fire(vm, keep), '끈 뒤에는 쓰러짐·몸 지키기 트리거 없음')
    # 원본 명령 키 정지 덮기: 누른 뒤 1·6프레임째에 고른 대형 정지, 알림은 한 번
    on(); vm.listen = {2}; vm.calls = []; vm.msgs = []
    vm.clicked = {R.K_FN[0]}; fire(vm, fix); vm.clicked = set()
    check(vm.g['rtc_fix'] == R.ORDER_FIX and vm.calls == [], 'F1을 누른 프레임: 세기 시작(아직 명령 없음)')
    seq = []
    for _ in range(R.ORDER_FIX + 2):
        n0 = len(vm.calls); fire(vm, fix); seq.append(len(vm.calls) - n0)
    stand = ('team_give_order_from_order_panel', vm.player, R.ORD_STAND)
    check(seq == [1, 0, 0, 0, 0, 1, 0, 0, 0, 0] and vm.calls == [stand, stand] and vm.msgs == [Q['ordfix']] and vm.g['g_formation_group2_selected'] == 1 and vm.g['rtc_fix'] == 0,
          f'정지 덮기: 1·6프레임째 고른 대형(2)에 정지, 알림 한 번 ({seq})')
    vm.calls = []; vm.clicked = {R.K_FN[0]}; fire(vm, fix); vm.clicked = set(); fire(vm, fix); fire(vm, fix)
    vm.clicked = {R.K_EQ}; fire(vm, fix); vm.clicked = set(); fire(vm, fix)
    check(vm.g['rtc_fix'] == R.ORDER_FIX - 1 and len(vm.calls) == 2, '세는 중 다시 누르면(=) 처음부터 다시 센다')
    vm.g['rtc_fix'] = 0; vm.clicked = {R.K_MINUS}; frames(vm, run, 1)
    check(vm.g['rtc_fix'] == R.ORDER_FIX, '자유 카메라 화면에서도 원본 명령 키(-)를 보고 세기 시작')
    vm.exec(vm.scripts['rtc_cam_off']); check(vm.g['rtc_fix'] == 0, '끄면 정지 덮기 세기도 멈춘다')
    vm.g['rtc_cam'] = 0; vm.clicked = {R.K_FN[0]}; check(not fire(vm, fix), '꺼져 있으면 정지 덮기 없음')
    vm.clicked = set()


def frames(vm, run, n, dt=16):
    for _ in range(n):
        vm.time += dt; vm.exec(run); vm.clicked = set()


def top_blocks(ops):
    """기호 연산 목록을 맨 위 깊이 단위로 나눈다: try 블록은 통째로 하나, 나머지는 연산 하나씩."""
    out, d, cur = [], 0, []
    for o in ops:
        n = o.split()[0].lstrip('!').replace('or:', '')
        if n == 'end_try':
            d -= 1
        elif n.startswith('try_'):
            d += 1
        cur.append(o)
        if d == 0:
            out.append(cur); cur = []
    return out


def hud_wrap(ops):
    """시험 쪽 독립 구현: HUD 화면을 여는 맨 위 try 블록을 '!eq rtc_cam 1' 블록으로 감싼다. (감싼 목록, 감싼 블록들)"""
    out, got = [], []
    for b in top_blocks(ops):
        if b[0] == 'try_begin' and any(o.split()[:1] == ['start_presentation'] and o.split()[1] in R.HUD for o in b):
            out += ['try_begin', '!eq rtc_cam 1', *b, 'end_try']; got.append(b)
        else:
            out += b
    return out, got


def scope(out):
    print('1 범위')
    changed = sorted(f for f in os.listdir(SRC) if f.endswith('.txt') and open(os.path.join(SRC, f), 'rb').read() != open(os.path.join(out, f), 'rb').read())
    check(changed == sorted(['variables.txt', 'quick_strings.txt', 'scripts.txt', 'presentations.txt', 'mission_templates.txt', *(['troops.txt'] if R.DECOY else [])]), f'바뀐 파일 {changed}')
    N0 = load_names(SRC); N1 = load_names(out)
    for k in N0:
        check(N1[k][:len(N0[k])] == N0[k], f'이름표 {k}: 앞부분 그대로, 끝에만 더함 (+{len(N1[k]) - len(N0[k])})')
    check(N1['var'].index('rtc_on') == R.BASE and N1['var'][-1] == R.VARS[-1], f'변수 base {R.BASE}')
    # 줄 단위: 기존 줄이 순서대로 남고(바뀐 줄은 개수 줄과 모드 옵션 두 줄), 더한 줄은 정해진 것만
    mod0, mod1 = H.Module(SRC, N0), H.Module(out, N1)
    nwrap = sum(1 for m in R.TARGETS for h, bl in mod0.mission_triggers(m) if hud_wrap(mod0.sym(bl[1]))[1])
    spawn_party = lambda h, s0: h[0] == '-25.000000' and any(s.startswith(('call_script agent_reassign_team', 'agent_get_party_id ')) for s in s0)  # noqa: E731
    sg = {m: [i for i, (h, bl) in enumerate(mod0.mission_triggers(m)) if spawn_party(h, mod0.sym(bl[1]))] for m in R.TARGETS}
    sg = {m: v for m, v in sg.items() if v}
    check(sg == {'mst_lead_charge': [18], 'mst_castle_attack_walls_defenders_sally': [9]}, f'부대를 조회하는 원본 생성 트리거 {sg}')
    nspawn = sum(len(v) for v in sg.values()) if R.DECOY else 0
    for f, allow in (('scripts.txt', 2 + len(R.KILLS) if R.DECOY else 1), ('quick_strings.txt', 1), ('variables.txt', 0), ('presentations.txt', 3), ('mission_templates.txt', len(R.TARGETS) + nwrap + nspawn), *([('troops.txt', 1)] if R.DECOY else [])):
        a, b = read_lines(os.path.join(SRC, f)), read_lines(os.path.join(out, f))
        sm = difflib.SequenceMatcher(None, a, b, autojunk=False)
        rep = sum(i2 - i1 for tag, i1, i2, j1, j2 in sm.get_opcodes() if tag in ('replace', 'delete'))
        check(rep <= allow, f'{f}: 바뀌거나 지워진 기존 줄 {rep}(허용 {allow})')
    # 사상자 집계: 대역이 있으면 둘째 순회 첫머리에서 대역 병종만 건너뛴다(그 밖은 원본 그대로)
    c0, c1 = mod0.sym(mod0.scripts()[R.CASUALTY][2]), mod1.sym(mod1.scripts()[R.CASUALTY][2])
    k = [i for i, s in enumerate(c0) if s == 'try_for_agents :l1'][1] + 1
    check(c1 == (c0[:k] + [f'agent_get_troop_id :l12 :l1', f'!eq :l12 {R.DECOY_TRP}'] + c0[k:] if R.DECOY else c0)
          and sum(s == 'party_add_members p_ally_casualties :l3 1' for s in c0) == 1,
          f'{R.CASUALTY}: ' + ('둘째 순회에서 대역 병종만 건너뜀(동맹 사상자·동맹 참전으로 세지 않음)' if R.DECOY else '그대로'))
    # 처치 수: 대역이 있으면 본 순회 앞에서 대역의 처치·기절 수를 모으고, 본 순회는 대역을 건너뛰고 플레이어 몫에 더한다(그 밖은 원본 그대로)
    total = ['assign :l20 0','assign :l21 0', 'try_for_agents :l22', 'agent_get_troop_id :l23 :l22', f'eq :l23 {R.DECOY_TRP}',
             'agent_get_kill_count :l24 :l22', 'agent_get_kill_count :l25 :l22 1', 'val_add :l20 :l24', 'val_add :l21 :l25', 'end_try']
    for n, (lp, tr, kc, t, k, ko) in (('print_kill_count_to_s0', (3, 5, 8, ':l2', ':l3', ':l4')), ('pf_print_kill_count_to_s0_new', (4, 6, 11, ':l4', ':l6', ':l7'))):
        c0, c1 = mod0.sym(mod0.scripts()[n][2]), mod1.sym(mod1.scripts()[n][2])
        shape = c0[lp] == 'try_for_agents ' + c0[tr].split()[2] and c0[tr].split()[:2] == ['agent_get_troop_id', t] \
            and c0[kc - 1].split()[:2] == ['agent_get_kill_count', k] and c0[kc].split()[:2] == ['agent_get_kill_count', ko] and c0[kc].endswith(' 1')
        exp = (c0[:lp] + total + c0[lp:tr + 1] + [f'!eq {t} {R.DECOY_TRP}'] + c0[tr + 1:kc + 1]
               + ['try_begin', f'eq {t} trp_player', f'val_add {k} :l20', f'val_add {ko} :l21', 'end_try'] + c0[kc + 1:])
        check(shape and c1 == (exp if R.DECOY else c0) and sum('qstr_{s0}^{s1}_ally_:_{re' in s for s in c0) == 1,
              f'{n}: ' + ('대역 줄을 빼고 대역의 처치·기절 수를 플레이어 줄과 누적 기록에 더함' if R.DECOY else '그대로'))
    kinds = {}
    for m in R.TARGETS:
        t0, t1 = mod0.mission_triggers(m), mod1.mission_triggers(m)
        exp_old, kc, wraps = [], [], []
        for h, bl in t0:
            c0, s0 = mod0.sym(bl[0]), mod0.sym(bl[1])
            check(not hud_wrap(c0)[1], f'{m}: 조건에서 HUD를 열지 않는다')
            s1, got = hud_wrap(s0)
            exp_old.append((h, [(['!eq rtc_spawn 1'] + c0) if R.DECOY and spawn_party(h, s0) else c0, s1]))      # 대역을 만드는 동안 건너뜀
            for b in got:
                nm = sorted({o.split()[1] for o in b if o.split()[:1] == ['start_presentation']})
                wraps.append(' '.join(nm)); kc += [b] if R.KILLCOUNT in nm else []
        kinds[m] = wraps
        same = exp_old == [(h, [mod1.sym(b) for b in bl]) for h, bl in t1[:len(t0)]]
        new = [(h, [mod1.sym(b) for b in bl]) for h, bl in t1[len(t0):]]
        exp = [(list(h), [c, s]) for h, c, s in R.TRIGGERS]
        if len(kc) == 1:
            exp[R.OFF_TRIGGER][1][1] = exp[R.OFF_TRIGGER][1][1] + ['try_begin', f'!is_presentation_active {R.BATTLE}', *[f'!is_presentation_active {p}' for p in R.HUD[:3]], *kc[0], 'end_try']
        check(len(kc) == 1 and same and new == exp, f'{m}: 기존 트리거 {len(t0)}개(HUD 여는 블록 {len(wraps)}개만 감쌈, 부대 조회 생성 트리거 {len(sg.get(m, []))}개에 조건), 끝에 {len(new)}개(끄기 뒤 처치 수 HUD 다시 열기 포함)')
    # 조작 설정의 전장 지휘 키: module_controls.ini(기본 키)와 ui.csv 이름표(1부터, ui_custom_key_N = gk_custom_N)
    raw = open(os.path.join(out, 'module_controls_template.ini'), 'rb').read()
    want = []
    for i in range(20):      # WSE2 SDK 틀처럼 Custom1~20 모두, 쓰지 않는 칸과 보조 키는 -1
        n = f'Custom{i + 1}'; c = R.CUSTOM[i] if i < len(R.CUSTOM) else (0, 0, -1, -1)
        want.append((n, [f'{n}[0]={c[2]}', f'{n}[0][0]=-1', f'{n}[0][1]=-1', f'{n}[1]={c[3]}', f'{n}[1][0]=-1', f'{n}[1][1]=-1']))
    exp = CRLF.join(x for _, L in sorted(want) for x in L) + CRLF
    check(raw == exp.encode('ascii') and b'Custom1[0]=68' + CRLF.encode() in raw and b'Custom10[1]=54' + CRLF.encode() in raw,
          f'module_controls_template.ini: 전장 지휘 키 {len(R.CUSTOM)}개 기본값(F10, W S A D, 화살표, PgUp/PgDn, Shift, V, B), CRLF')
    check(len(R.CUSTOM) <= R.CUSTOM_MAX and all(R.GK[c[0]] == R.GK_BASE + i for i, c in enumerate(R.CUSTOM)) and R.GK_BASE == 75, f'게임 키 gk_custom_1~{len(R.CUSTOM)} = 75~{74 + len(R.CUSTOM)}')
    for lang in ('en', 'ko'):
        a = open(os.path.join(SRC, 'languages', lang, 'ui.csv'), 'rb').read(); b = open(os.path.join(out, 'languages', lang, 'ui.csv'), 'rb').read()
        nl = CRLF.encode() if CRLF.encode() in a else LF.encode()
        add = b''.join(f'ui_custom_key_{i + 1}|{c[1]}'.encode('utf-8') + nl for i, c in enumerate(R.CUSTOM))
        base = a if a.endswith(nl) else a + nl
        check(b == base + add, f'languages/{lang}/ui.csv: 원본 그대로, 끝에 이름표 {len(R.CUSTOM)}줄')
    extra = sorted(os.path.relpath(os.path.join(d, f), out).replace(os.sep, '/') for d, _, fs in os.walk(out) for f in fs if not f.endswith('.txt'))
    check(extra == ['languages/en/ui.csv', 'languages/ko/ui.csv', 'module_controls_template.ini'], f'txt 밖 출력 {extra}')
    fell, last = R.TRIGGERS[-2], R.TRIGGERS[-1]
    check(fell[1] == ['eq rtc_cam 1', 'eq rtc_fell 1'] and fell[2] == [f'display_message {R.Q["fell"]}', 'call_script rtc_cam_off'],
          '미션 트리거: 대역이 쓰러지면 알리고 전장 지휘를 끈다')
    check(last[1] == ['eq rtc_cam 1'] and last[2] == R.order_fix() and R.ORDER_KEYS == [*range(0x3B, 0x43), 0x0D, 0x0C]
          and not any(s.startswith('omit_key_once') for s in last[2]), '미션 트리거: 켜 있는 동안 F1~F8·=·-를 정지 명령으로 덮기(막기 연산 없음)')
    allk = [w for v in kinds.values() for w in v]
    check(sum(R.KILLCOUNT in w for w in allk) == len(R.TARGETS) and sum(w == 'prsnt_mini_map' for w in allk) == 4 and len(allk) == len(R.TARGETS) + 4,
          f'감싼 블록: 처치 수 {len(R.TARGETS)}곳, 작은 지도 4곳 ({len(allk)})')
    others = [m for m in N0['mst'] if m not in R.TARGETS]
    check(all(len(mod0.mission_triggers(m)) == len(mod1.mission_triggers(m)) for m in others), f'다른 미션 {len(others)}개 트리거 수 그대로')
    _, ev0 = prsnt_ops(mod0, SRC, R.MODOPT)
    _, ev1 = prsnt_ops(mod1, out, R.MODOPT)
    add_ld = ev1[-60.0][len(ev0[-60.0]):]
    check(ev1[-60.0][:len(ev0[-60.0])] == ev0[-60.0] and add_ld[0].startswith('create_game_button_overlay rtc_ui_open'), '모드 옵션 불러오기: 끝에 버튼만')
    check(ev1[-62.0][:2] + ev1[-62.0][6:] == ev0[-62.0] and ev1[-62.0][2:6] == ['try_begin', 'eq :l0 rtc_ui_open', f'start_presentation {R.SET}', 'end_try'],
          '모드 옵션 이벤트: 앞에 분기만')
    check(ev1[-61.0] == ev0[-61.0], '모드 옵션 매 프레임 그대로')
    return mod1, N1


def run_vm(mod, out):
    print('3 해석기')
    vm = VM(mod)
    head, cam = prsnt_ops(mod, out, R.CAM)
    _, st = prsnt_ops(mod, out, R.SET)
    check(head.split()[1:3] == ['0', '0'], f'자유 카메라 화면: 입력을 받는 화면(플래그 0), 배경 없음 ({head})')
    Q = R.Q
    # 설정 파일
    vm.files = {}
    vm.run_script('rtc_cfg_load'); check(vm.regs[0] == 1, '설정 파일이 없으면 켜짐')
    vm.run_script('rtc_cfg_save', 0); vm.run_script('rtc_cfg_load')
    check(vm.files[Q['cfg']] == {Q['k_off']: 1} and vm.regs[0] == 0, '끄고 저장하면 off 1, 다시 읽으면 꺼짐')
    vm.run_script('rtc_cfg_save', 1); vm.run_script('rtc_cfg_load'); check(vm.regs[0] == 1 and vm.files[Q['cfg']][Q['k_off']] == 0, '켜고 저장')
    # 전투 트리거
    trig = [(c, s) for _, c, s in R.TRIGGERS]
    vm.reset(); vm.files = {Q['cfg']: {Q['k_off']: 1}}
    vm.exec(trig[0][1]); check(vm.g.get('rtc_on') == 0 and vm.g.get('rtc_cam') == 0, '시작 트리거: 꺼진 설정을 읽는다')
    vm.clicked = {R.K_F10}
    ok = vm.block(trig[1][0], 0, len(trig[1][0]), {}, []); check(not ok, '꺼져 있으면 F10으로 켜지지 않는다')
    vm.files = {}; vm.exec(trig[0][1]); ok = vm.block(trig[1][0], 0, len(trig[1][0]), {}, [])
    check(vm.g['rtc_on'] == 1 and ok, '켜져 있으면 F10 조건 통과')
    vm.prsnt = {R.BATTLE}; check(not vm.block(trig[1][0], 0, len(trig[1][0]), {}, []), '원본 명령 지도가 떠 있으면 켜지 않는다')
    vm.prsnt = set(); vm.exec(trig[1][1]); check(vm.started == [R.CAM], '켜기: 자유 카메라 화면 시작')
    # 켜기
    vm.reset(); vm.files = {}
    vm.ground = lambda x, y: 10.0 + 0.1 * x
    vm.cam.o = [40.0, 40.0, 3.0]                                  # 엔진 카메라(쓰지 않음)
    home = Pos(); home.o = [5.0, 5.0, 10.5]; home.rot(2, 30); vm.body = {vm.player: home.copy()}; vm.g['deathcam_on'] = 0; vm.time = 1000
    vm.exec(cam[-60.0])
    check(vm.g['rtc_cam'] == 1 and vm.g['deathcam_on'] == 2 and vm.g['rtc_dc'] == 0 and vm.cam_mode == 1, '켜기: 상태 1, 사망 카메라 멈춤(2), 수동 카메라')
    ez = 10.5 + (R.EYE + R.RAISE0) / 100
    check(abs(vm.cam.o[2] - ez) < 0.02 and vm.cam.o[:2] == [5.0, 5.0] and vm.g['rtc_yaw'] == 3000 and vm.g['rtc_pitch'] == R.PITCH0,
          f'켜기: 몸 눈높이에서 {R.RAISE0 / 100:.0f} m 위로, 방향 30도, 내려다보기 35도 (cam {[round(c, 2) for c in vm.cam.o]})')
    # 몸 숨기기: 투명·무물리, 장면 구석(경계 -100,-100에서 2 m 안) 지면 아래 50 m, 원래 자리·방향·체력 기억
    bo = vm.body[vm.player].o; gz = vm.ground(-98, -98)
    check(vm.nodyn == {vm.player: 1} and vm.vis == {vm.player: 0} and abs(bo[0] + 98) < 0.01 and abs(bo[1] + 98) < 0.01 and abs(bo[2] - (gz - 50)) < 0.02,
          f'켜기: 몸을 투명·무물리로 구석 땅속에 ({[round(c, 2) for c in bo]})')
    check((vm.g['rtc_ag'], vm.g['rtc_ride'], vm.g['rtc_hx'], vm.g['rtc_hy'], vm.g['rtc_hz'], vm.g['rtc_hr'], vm.g['rtc_hp']) == (vm.player, -1, 500, 500, 1050, 30, 63),
          '켜기: 원래 자리·방향·체력 기억')
    f = vm.cam.axis(1)
    check(abs(math.degrees(math.asin(f[2])) - R.PITCH0 / 100) < 0.1, '카메라 앞 방향이 아래로 35도')
    texts = [o.get('text') for o in vm.ovl.values()]
    keyed = lambda s: re.sub(r'[{]s(\d+)[}]', lambda m: f'<{R.CUSTOM[int(m.group(1)) - 40][0]}>', s)  # noqa: E731
    h1, h2 = keyed(dict(R.TEXTS)['h1']), keyed(dict(R.TEXTS)['h2'])
    check(h1 in texts and h2 in texts and '<toggle>' in h2 and '<rotl>' in h1 and all('{' not in (x or '') for x in texts),
          f'힌트 두 줄: 조작 설정에 배정된 키 이름으로 ({h2[:40]}…)')
    inks = [o.get('overlay_set_color') for o in vm.ovl.values() if o.get('text') is not None]
    check(len(inks) == 3 and all(c == R.HINT_INK for c in inks), f'힌트 세 줄 글자 흰색 {inks}')
    poss = [o.get('pos') for o in vm.ovl.values() if o.get('pos')]
    check(all(not (20 <= x <= 360 and 85 <= y <= 190) for x, y in poss) and all(y < 85 for x, y in poss), f'힌트 줄은 엔진 알림 구역 밖, 화면 아래 {poss}')
    run = cam[-61.0]
    # 엔진의 카메라 위치가 몸 시점으로 바뀌어도 들고 다니는 위치를 쓴다
    c0 = vm.cam.o[:]; vm.cam.o = [0.0, 0.0, 1.0]; frames(vm, run, 1)
    check(math.dist(c0, vm.cam.o) < 0.05, f'매 프레임: 엔진 카메라를 다시 읽지 않는다 ({[round(c, 2) for c in vm.cam.o]})')
    # 시간이 늘지 않아도(0 ms) 프레임마다 DT0만큼 움직인다
    st0 = vm.cam.o[:]; vm.down = {R.K_W}; frames(vm, run, 10, 0); vm.down = set()
    check(math.dist(st0[:2], vm.cam.o[:2]) > 0.5, f'시간이 0으로 읽혀도 W로 움직인다 ({math.dist(st0[:2], vm.cam.o[:2]):.2f} m)')
    # 앞으로(W) 1초
    st0 = vm.cam.o[:]; h = st0[2] - vm.ground(*st0[:2])
    vm.down = {R.K_W}; frames(vm, run, 50, 20); vm.down = set()
    d = [vm.cam.o[k] - st0[k] for k in range(2)]
    exp = (R.SPEED0 + h * 100 * R.SPEED_H / 2) / 100
    ang = math.degrees(math.atan2(-d[0], d[1]))
    check(abs(ang - 30) < 1.0, f'W: 카메라가 보는 방향(30도)으로 간다 ({ang:.1f})')
    check(abs(math.hypot(*d) - exp) / exp < 0.08, f'W 1초: 높이에 비례한 속도 {math.hypot(*d):.2f} m (예상 {exp:.2f})')
    # Shift면 세 배
    st0 = vm.cam.o[:]; h = st0[2] - vm.ground(*st0[:2])
    vm.down = {R.K_S, R.K_LSHIFT}; frames(vm, run, 10, 20); vm.down = set()
    dd = math.dist(st0[:2], vm.cam.o[:2]); exp = (R.SPEED0 + h * 100 * R.SPEED_H / 2) * R.FAST / 100 * 0.2
    check(abs(dd - exp) / exp < 0.1, f'Shift+S 0.2초: 세 배 속도로 뒤로 {dd:.2f} m (예상 {exp:.2f})')
    # 높이: F를 오래 누르면 지면 위 1.5 m, R을 오래 누르면 150 m
    vm.down = {R.K_DOWN}; frames(vm, run, 300, 50); vm.down = set()
    check(abs(vm.cam.o[2] - vm.ground(*vm.cam.o[:2]) - R.MIN_H / 100) < 0.02, f'F: 지면 위 {R.MIN_H / 100} m에서 멈춘다')
    vm.down = {R.K_UP}; frames(vm, run, 400, 100); vm.down = set()
    check(abs(vm.cam.o[2] - vm.ground(*vm.cam.o[:2]) - R.MAX_H / 100) < 0.02, f'R: 지면 위 {R.MAX_H / 100} m에서 멈춘다')
    z0 = vm.cam.o[2]; vm.clicked = {R.K_WUP}; frames(vm, run, 1); check(vm.cam.o[2] < z0 - 1, '휠 위로: 내려간다')
    z0 = vm.cam.o[2]; vm.down = set(); vm.clicked = {R.K_WDN}; vm.time += 16; vm.exec(run); vm.clicked = set()
    check(vm.cam.o[2] > z0 - 0.01, '휠 아래로: 올라간다(한계면 그대로)')
    # 회전: Q 1초면 +90도, 오른쪽 끌기
    y0 = vm.g['rtc_yaw']; vm.down = {R.K_ROTL}; frames(vm, run, 50, 20); vm.down = set()
    check(abs(vm.g['rtc_yaw'] - y0 - 9000) <= 20, f'Q 1초: 왼쪽으로 90도 ({(vm.g["rtc_yaw"] - y0) / 100})')
    y0, p0 = vm.g['rtc_yaw'], vm.g['rtc_pitch']
    vm.down = {R.K_RMB}; vm.mouse = (600, 395); frames(vm, run, 1); vm.down = set()
    check(vm.g['rtc_yaw'] == y0 - 100 * R.DRAG_YAW and vm.g['rtc_pitch'] == p0 + 20 * R.DRAG_PITCH, '오른쪽 끌기: 오른쪽으로 돌고 고개를 든다')
    vm.g['rtc_pitch'] = R.PITCH_HI - 100; vm.down = {R.K_RMB}; vm.mouse = (600, 745); frames(vm, run, 1); vm.down = set()
    check(vm.g['rtc_pitch'] == R.PITCH_HI, f'고개 드는 한계 {R.PITCH_HI / 100}도')
    yaw = vm.g['rtc_yaw']; f = vm.cam.axis(1)
    check(abs(math.degrees(math.atan2(-f[0], f[1])) - yaw / 100) < 0.1 or abs(abs(math.degrees(math.atan2(-f[0], f[1])) - yaw / 100) - 360) < 0.1, '카메라 방향이 rtc_yaw와 같다')
    # 화면 가장자리
    vm.mouse = (999, 375); st0 = vm.cam.o[:]; frames(vm, run, 5)
    check(math.dist(st0[:2], vm.cam.o[:2]) > 0.1, '마우스가 오른쪽 가장자리면 옆으로 간다')
    vm.down = {R.K_RMB}; vm.mouse = (999, 375); st0 = vm.cam.o[:]; frames(vm, run, 5); vm.down = set()
    check(math.dist(st0[:2], vm.cam.o[:2]) < 1e-6, '끄는 중(오른쪽 버튼)에는 가장자리 이동 없음')
    vm.mouse = (500, 375)
    # 경계
    vm.g['rtc_px'] = 9950; vm.down = {R.K_D, R.K_LSHIFT}; vm.g['rtc_yaw'] = 0; frames(vm, run, 100, 50); vm.down = set()
    check(abs(vm.cam.o[0] - 100.0) < 0.02, f'장면 경계에서 멈춘다 (x {vm.cam.o[0]:.2f})')
    # 지면 찾기: 평지 z=0, 카메라 (0,0,30)에서 앞 아래 45도 → (0,30,0)
    vm.ground = lambda x, y: 0.0
    s2 = math.sqrt(0.5)
    vm.ray = ((0.0, 0.0, 30.0), (0.0, s2, -s2)); vm.run_script('rtc_ground')
    hit = vm.P(R.P_HIT).o
    check(vm.regs[0] == 1 and abs(hit[1] - 30) < 0.05 and abs(hit[0]) < 0.05 and hit[2] == 0, f'지면 찾기(평지): {[round(c, 3) for c in hit]}')
    vm.ground = lambda x, y: 0.3 * y
    vm.ray = ((0.0, 0.0, 30.0), (0.0, s2, -s2)); vm.run_script('rtc_ground'); hit = vm.P(R.P_HIT).o
    check(vm.regs[0] == 1 and abs(hit[1] - 30 / 1.3) < 0.08, f'지면 찾기(오르막): y {hit[1]:.3f} (예상 {30 / 1.3:.3f})')
    vm.ray = ((0.0, 0.0, 30.0), (0.0, s2, s2)); vm.run_script('rtc_ground'); check(vm.regs[0] == 0, '하늘을 가리키면 못 찾음')
    vm.ground = lambda x, y: 0.0
    vm.ray = ((0.0, 0.0, 3.0), (0.0, 1.0, -0.001)); vm.run_script('rtc_ground'); check(vm.regs[0] == 0, '1 km 안에 지면이 없으면 못 찾음')
    # 대형 고르기
    vm.listen = {0}
    vm.clicked = {R.K_DIGIT[1]}; frames(vm, run, 1); check(vm.listen == {1}, '2: 대형 1만')
    vm.down = {R.K_LCTRL}; vm.clicked = {R.K_DIGIT[3]}; frames(vm, run, 1); vm.down = set(); check(vm.listen == {1, 3}, 'Ctrl+4: 대형 3을 더한다')
    vm.clicked = {R.K_ZERO}; frames(vm, run, 1); check(vm.listen == {9}, '0: 전체')
    # 클릭 이동(PoP 대형 꺼짐 = 원본 지도와 같은 고수 명령)
    vm.listen = {0, 2}; vm.g['g_option_formations'] = 0; vm.orders = []; vm.msgs = []
    vm.ray = ((0.0, 0.0, 30.0), (0.0, s2, -s2)); vm.clicked = {R.K_LMB}; frames(vm, run, 1)
    exp = [('order', 1, 0, 0), ('pos', 1, 0, (0.0, 30.0, 0.0)), ('order', 1, 2, 0), ('pos', 1, 2, (0.0, 30.0, 0.0))]
    check(vm.orders == exp, f'왼쪽 클릭: 고른 대형 0·2에 고수 명령과 위치 {vm.orders}')
    check([vm.g.get(f'g_formation_group{k}_selected') for k in range(9)] == [1, 0, 1, 0, 0, 0, 0, 0, 0] and vm.msgs == [Q['moved']], '선택 변수 맞춤, 알림')
    vm.orders = []; vm.msgs = []; vm.ray = ((0.0, 0.0, 30.0), (0.0, s2, s2)); vm.clicked = {R.K_LMB}; frames(vm, run, 1)
    check(vm.orders == [] and vm.msgs == [Q['noground']], '하늘 클릭: 명령 없음, 알림')
    # PoP 대형 켜짐: 원본 지도와 같은 대형 스크립트를 부른다(대형 종류 0이면 건너뜀)
    vm.g['g_option_formations'] = 1; vm.g['g_disciplined_faction'] = 1; vm.calls = []; vm.listen = {2}
    vm.g['cavalry_formation_type'] = 1; vm.ray = ((0.0, 0.0, 30.0), (0.0, s2, -s2)); vm.clicked = {R.K_LMB}; frames(vm, run, 1)
    names = [c[0] for c in vm.calls]
    check('form_cavalry' in names and 'set_formation_position' in names, f'PoP 대형: 기병 대형 스크립트 {names}')
    vm.g['g_option_formations'] = 0
    # 돌격·정지
    vm.listen = {1}; vm.calls = []; vm.clicked = {R.K_CHARGE}; frames(vm, run, 1)
    check(vm.calls == [('team_give_order_from_order_panel', vm.player, R.ORD_CHARGE)] and vm.g['g_formation_group1_selected'] == 1, f'G: 원본 명령 패널 스크립트로 돌격 {vm.calls}')
    vm.calls = []; vm.clicked = {R.K_STAND}; frames(vm, run, 1)
    check(vm.calls == [('team_give_order_from_order_panel', vm.player, R.ORD_STAND)], 'X: 그 자리에 정지')
    # 힌트 줄
    vm.listen = {0, 2}; vm.alive = True; frames(vm, run, 1)
    t = vm.ovl[vm.g['rtc_hint']]['text']
    alive = dict(R.TEXTS)['alive'].replace('{s1}', '')
    check(t == '고른 대형: C0 C2' + alive, f'힌트: 고른 대형과 생존 안내 ({t})')
    for ls, want in (({0, 1, 2}, '고른 대형: C0 C1 C2'), ({0, 2, 5, 8}, '고른 대형: 1 3 6 9'), (set(range(9)), '고른 대형: 전체')):
        vm.listen = ls; frames(vm, run, 1)
        t = vm.ovl[vm.g['rtc_hint']]['text']
        check(t == want + alive, f'힌트: {len(ls)}개 고름 → {t}')
    vm.alive = False; vm.listen = set(); frames(vm, run, 1)
    check(vm.ovl[vm.g['rtc_hint']]['text'] == '고른 대형: 없음', '힌트: 없음, 쓰러진 뒤에는 안내 없음')
    # 원본 동작 막기: 매 프레임 쓰는 키 전부, Tab·Esc·Backspace·F1은 막지 않음
    vm.omitted = []; vm.clicked = set(); frames(vm, run, 1)
    want = R.FIXED_OMIT + [c[2] for c in R.CUSTOM] + [c[3] for c in R.CUSTOM if c[3] > 0]
    check(sorted(vm.omitted) == sorted(want) and {0x3B, 0x42, R.K_EQ, R.K_MINUS, R.K_LMB, R.K_WUP, R.K_V, R.K_RSHIFT} <= set(vm.omitted)
          and not {0x0F, 0x01, 0x0E} & set(vm.omitted), f'원본 키 동작 막기 {len(vm.omitted)}개(숫자·F1~F8·=·- 원본 명령, 전장 지휘 키), Tab·Esc·Backspace는 그대로')
    # 기본 키는 원본 전투 키 중 해로운 것과 겹치지 않는다(2026-12-05 조작 설정 화면 확인: Q 임무 창, G 무기 버리기, C·I·P·L 창, H 방패 버리기, R 시점 전환, X 무기 모드, E 발차기, F 동작, Z 웅크리기, T·Y 말하기, Tab 떠나기, F12 빠른 저장)
    harm = {0x10, 0x22, 0x2E, 0x17, 0x19, 0x26, 0x23, 0x13, 0x2D, 0x12, 0x21, 0x2C, 0x14, 0x15, 0x0F, 0x58, *R.K_DIGIT, R.K_ZERO, *R.K_FN, R.K_EQ, R.K_MINUS, 0x0E}
    dflt = {k for c in R.CUSTOM for k in c[2:] if k > 0}
    check(not dflt & harm, f'기본 키가 원본의 해로운 키와 겹치지 않음 {sorted(hex(k) for k in dflt & harm)}')
    vm.alive = True
    # 켜 있는 동안 몸 지키기(전투 트리거): 움직였거나 다쳐도 구석 땅속·원래 체력으로
    vm.body[vm.player].o = [1.0, 1.0, 0.0]; vm.hp[vm.player] = 5
    keep = trig[4]
    if vm.block(keep[0], 0, len(keep[0]), {}, []):
        vm.exec(keep[1])
    check(abs(vm.body[vm.player].o[0] + 98) < 0.01 and vm.hp[vm.player] == 63, '켜 있는 동안: 몸을 구석 땅속에, 체력 그대로')
    # 끄기(살아 있음)
    vm.clicked = {R.K_F10}; frames(vm, run, 1)
    check(vm.g['rtc_cam'] == -1 and vm.g['deathcam_on'] == 0 and vm.cam_mode == 0 and vm.duration == 0, '끄기: 원래 시점, 사망 카메라 되돌림, 화면 닫음')
    b = vm.body[vm.player]; ang = math.degrees(math.atan2(-b.axis(1)[0], b.axis(1)[1]))
    check([round(c, 2) for c in b.o] == [5.0, 5.0, 10.5] and abs(ang - 30) < 0.1 and vm.nodyn[vm.player] == 0 and vm.vis[vm.player] == 1 and vm.g['rtc_ag'] == -1,
          f'끄기: 몸을 원래 자리·방향으로, 물리와 보이기를 되돌림 ({[round(c, 2) for c in b.o]}, {ang:.1f}도)')
    check(not vm.block(keep[0], 0, len(keep[0]), {}, []), '끈 뒤에는 몸 지키기 없음')
    vm.down = {R.K_F10}; ok = vm.block(trig[3][0], 0, len(trig[3][0]), {}, [])
    check(not ok, 'F10을 누르고 있는 동안은 다시 켤 준비가 안 된다')
    vm.down = set()
    if vm.block(trig[3][0], 0, len(trig[3][0]), {}, []):
        vm.exec(trig[3][1])
    check(vm.g['rtc_cam'] == 0, 'F10을 떼면 다시 켤 수 있다')
    # 끄기(쓰러짐): 사망 카메라에 넘긴다
    vm.duration = None; vm.g['rtc_cam'] = 0; vm.exec(cam[-60.0])
    # 켠 그 프레임에 매 프레임 트리거가 같은 F10 눌림을 보아도 닫지 않는다(게임에서 바로 닫히던 문제)
    vm.clicked = {R.K_F10}; vm.exec(run); vm.clicked = set()
    check(vm.g['rtc_cam'] == 1 and vm.duration != 0, '켠 그 프레임의 F10: 닫지 않는다')
    for _ in range(R.ARM_FRAMES - 1):
        vm.clicked = {R.K_F10}; frames(vm, run, 1, 0)
    check(vm.g['rtc_cam'] == 1 and vm.duration != 0, f'켠 뒤 {R.ARM_FRAMES} 프레임 안의 F10: 닫지 않는다(시간이 늘지 않아도)')
    vm.fallen = True; vm.g.update(rtc_px=300, rtc_py=400, rtc_pz=2000)
    vm.clicked = {R.K_F10}; frames(vm, run, 1)
    check(vm.g['deathcam_on'] == 1 and vm.cam_mode == 1 and vm.g['deathcam_death_pos_x'] == 30000 and vm.g['deathcam_death_pos_z'] == 200000,
          '쓰러진 뒤 끄기: 사망 카메라가 이어받는다(Home 위치 = 지금 카메라)')
    # 이어 가기: 원본 지도가 닫힌 뒤 다시 켤 때는 위치를 그대로
    vm.fallen = False; vm.g['rtc_cam'] = 0; vm.exec(cam[-60.0]); vm.g.update(rtc_px=100, rtc_py=200, rtc_pz=3000); vm.cam.o = [7.0, 7.0, 1.0]; y0 = vm.g['rtc_yaw']
    check(vm.block(trig[2][0], 0, len(trig[2][0]), {}, []) is True, '자유 카메라 화면이 닫혀 있고 지도가 없으면 이어 간다')
    nd = dict(vm.nodyn); vm.cam_mode = 0
    vm.exec(cam[-60.0]); check(vm.cam.o[:2] == [1.0, 2.0] and vm.g['rtc_yaw'] == y0 and vm.g['deathcam_on'] == 2 and vm.cam_mode == 1 and vm.nodyn == nd,
                               '이어 갈 때: 들고 다니는 위치·방향 그대로, 수동 카메라 다시, 몸은 다시 숨기지 않음')
    vm.prsnt = {R.CAM}; check(not vm.block(trig[2][0], 0, len(trig[2][0]), {}, []), '화면이 떠 있으면 이어 가기 없음')
    vm.prsnt = set()
    # 말을 탔을 때: 말을 옮기고(탄 사람이 따라감) 둘 다 투명·무물리, 끄면 말을 원래 자리로
    vm.reset(); vm.files = {}; vm.horse = 9; hp = Pos(); hp.o = [10.0, -20.0, 0.0]; hp.rot(2, -45); vm.body = {vm.player: hp.copy(), 9: hp.copy()}
    vm.exec(cam[-60.0])
    check(vm.g['rtc_ride'] == 9 and vm.nodyn == {vm.player: 1, 9: 1} and vm.vis == {vm.player: 0, 9: 0} and abs(vm.body[9].o[0] + 98) < 0.01 and abs(vm.body[vm.player].o[0] + 98) < 0.01,
          '말 탄 채 켜기: 말과 몸을 함께 숨김')
    vm.body[9].o = [0.0, 0.0, 0.0]; vm.exec(trig[4][1]); check(abs(vm.body[9].o[0] + 98) < 0.01, '말 탄 채: 매 프레임 말을 구석에')
    vm.exec(vm.scripts['rtc_cam_off'])
    check([round(c, 2) for c in vm.body[9].o] == [10.0, -20.0, 0.0] and (vm.nodyn[vm.player], vm.nodyn[9], vm.vis[vm.player], vm.vis[9]) == (0, 0, 1, 1),
          '말 탄 채 끄기: 말과 몸을 대역 자리(움직이지 않았으면 원래 자리)로')
    if R.DECOY:
        decoy_tests(vm, cam, run, trig)
    else:
        vm.reset(); vm.files = {}; vm.exec(cam[-60.0])
        check(vm.spawned == [] and vm.g.get('rtc_dec', -1) == -1, '대역 끔(기본): 켜도 대역을 만들지 않는다')
    # 쓰러진 뒤 켜면 몸은 건드리지 않는다(카메라는 지금 시점에서)
    vm.reset(); vm.files = {}; vm.alive = False; vm.cam.o = [3.0, 3.0, 5.0]; vm.exec(cam[-60.0])
    check(vm.g['rtc_ag'] == -1 and vm.nodyn == {} and abs(vm.cam.o[2] - (5 + R.RAISE0 / 100)) < 0.02, '쓰러진 뒤 켜기: 몸은 그대로, 지금 시점에서 위로')
    # 설정 화면
    vm.reset(); vm.files = {Q['cfg']: {Q['k_off']: 1}}; vm.exec(st[-60.0])
    cb = [o for o in vm.ovl.values() if o['kind'] == 'create_check_box_overlay']
    check(len(cb) == 1 and cb[0].get('overlay_set_val') == 0, '설정 화면: 체크 상자는 파일 값(꺼짐)')
    poss = [o.get('pos') for o in vm.ovl.values() if o.get('pos') and o['kind'] == 'create_text_overlay']
    check(all(not (20 <= x <= 360 and 85 <= y <= 190) for x, y in poss), '설정 화면 글자는 엔진 알림 구역 밖')
    vm.tp = (vm.g['rtc_ui_cb'], 1); vm.exec(st[-62.0]); check(vm.files[Q['cfg']][Q['k_off']] == 0, '체크하면 켜짐으로 저장')
    vm.tp = (vm.g['rtc_ui_done'], 0); vm.exec(st[-62.0]); check(vm.started == [R.MODOPT], '완료: 모드 옵션으로')
    vm.started = []; vm.clicked = {1}; vm.exec(st[-61.0]); check(vm.started == [R.MODOPT], 'Esc: 모드 옵션으로')
    # 모드 옵션 버튼
    _, mo = prsnt_ops(mod, out, R.MODOPT)
    vm.reset(); vm.g['rtc_ui_open'] = 55; vm.tp = (55, 0)
    loc = {0: 55}; vm.block(mo[-62.0][2:6], 0, 4, loc, []); check(vm.started == [R.SET], '모드 옵션의 전장 지휘 버튼: 설정 화면')
    hit = [s for s in mo[-60.0] if s.startswith('position_set_')][-2:]
    check(hit == [f'position_set_x 1 {R.OPEN_BUTTON[0]}', f'position_set_y 1 {R.OPEN_BUTTON[1]}'], f'버튼 위치 {R.OPEN_BUTTON}')


def hud_vm(mod):
    print('4 전투 HUD')
    vm = VM(mod)
    t = [(h, [mod.sym(b) for b in bl]) for h, bl in mod.mission_triggers('mst_lead_charge')]
    mini = [s for h, (c, s) in t if any(o == 'start_presentation prsnt_mini_map' for o in s)]
    off = [s for h, (c, s) in t if c == R.TRIGGERS[R.OFF_TRIGGER][1]]
    check(len(mini) == 1 and len(off) == 1, '돌격 미션: 작은 지도 트리거·끄기 트리거 하나씩')
    for cam, want in ((1, []), (0, ['prsnt_mini_map'])):
        vm.reset(); vm.g['pf_g_mini_map'] = 1; vm.g['rtc_cam'] = cam; vm.exec(mini[0])
        check(vm.started == want, f'작은 지도: rtc_cam {cam}이면 {want or "열지 않음"}')
    for opt, want in (((1, 0), ['prsnt_killcount']), ((0, 1), ['prsnt_troop_ratio_bar']), ((1, 1), ['prsnt_killcount_and_troop_ratio_bar']), ((0, 0), [])):
        vm.reset(); vm.g['rtc_cam'] = -1; vm.g['g_option_show_killcount'], vm.g['g_option_show_ratio_bar'] = opt; vm.exec(off[0])
        check(vm.g['rtc_cam'] == 0 and vm.started == want, f'끄기 뒤 F10을 떼면: 옵션 {opt} → {want or "열지 않음"}')
    vm.reset(); vm.g['rtc_cam'] = -1; vm.g['g_option_show_killcount'] = 1; vm.prsnt = {'prsnt_killcount'}; vm.exec(off[0])
    check(vm.started == [], '처치 수 HUD가 이미 떠 있으면 다시 열지 않는다')
    vm.reset(); vm.g['rtc_cam'] = -1; vm.g['g_option_show_killcount'] = 1; vm.prsnt = {R.BATTLE}; vm.exec(off[0])
    check(vm.started == [], '원본 명령 지도가 떠 있으면 열지 않는다(닫힐 때 원본이 연다)')


def refusals(out):
    print('5 중단 조건')
    tmp = tempfile.mkdtemp(prefix='rtc_t_')
    try:
        try:
            R.build(out, os.path.join(tmp, 'again')); check(False, '다시 적용 거부')
        except PortError as e:
            check('이미' in str(e), f'다시 적용 거부: {e}')
        inst = os.path.join(tmp, 'inst'); os.makedirs(inst)
        for f in os.listdir(SRC):
            if f.endswith('.txt'):
                shutil.copyfile(os.path.join(SRC, f), os.path.join(inst, f))
        shutil.copytree(os.path.join(out, 'languages'), os.path.join(inst, 'languages'))
        shutil.copyfile(os.path.join(out, 'module_controls_template.ini'), os.path.join(inst, 'module_controls_template.ini'))
        R.build(inst, os.path.join(tmp, 'o_inst'))
        same = all(open(os.path.join(out, f), 'rb').read() == open(os.path.join(tmp, 'o_inst', f), 'rb').read()
                   for f in ('module_controls_template.ini', 'languages/en/ui.csv', 'languages/ko/ui.csv', 'presentations.txt', 'mission_templates.txt'))
        check(same, '설치본의 이름표 줄·template 파일이 입력에 있어도 똑같이 다시 만든다(빌드 체인은 설치본 languages·ini를 읽음)')
        q = os.path.join(inst, 'module_controls_template.ini'); open(q, 'ab').write(b'x')
        try:
            R.build(inst, os.path.join(tmp, 'o_inst2')); check(False, '내용이 다른 template 파일이면 멈춤')
        except PortError as e:
            check('module_controls_template.ini' in str(e), '내용이 다른 template 파일이면 멈춤')
        bad = os.path.join(tmp, 'bad'); os.makedirs(bad)
        for f in os.listdir(SRC):
            if f.endswith('.txt'):
                shutil.copyfile(os.path.join(SRC, f), os.path.join(bad, f))
        shutil.copytree(os.path.join(SRC, 'languages'), os.path.join(bad, 'languages'))
        for lang in ('en', 'ko'):      # 다른 데서 게임 키 이름표를 이미 쓰면 멈춘다
            q = os.path.join(bad, 'languages', lang, 'ui.csv'); old = open(q, 'rb').read()
            open(q, 'ab').write(b'ui_custom_key_1|x' + LF.encode())
            try:
                R.build(bad, os.path.join(tmp, 'o_' + lang)); check(False, f'{lang}/ui.csv에 ui_custom_key_가 있으면 멈춤')
            except PortError as e:
                check('ui_custom_key_' in str(e), f'{lang}/ui.csv에 ui_custom_key_가 있으면 멈춤')
            open(q, 'wb').write(old)
        for f in ('module_controls.ini', 'module_controls_template.ini'):
            open(os.path.join(bad, f), 'w').write('x')
            try:
                R.build(bad, os.path.join(tmp, 'o_ctl')); check(False, f'{f}가 있으면 멈춤')
            except PortError as e:
                check(f in str(e), f'{f}가 있으면 멈춤')
            os.remove(os.path.join(bad, f))
        p = os.path.join(bad, 'presentations.txt'); L = read_lines(p)
        i = next(k for k, x in enumerate(L) if x.split()[:1] == [R.BATTLE])
        N = load_names(SRC)
        # 지도 클릭 블록의 첫 'team_give_order :l3 0 0'를 대형 1로 바꾼다
        for k in range(i + 1, i + 1 + int(L[i].split()[3])):
            if L[k].split()[0].startswith('-62'):
                t = L[k].split(); ops, _ = parse_block(t, 1)
                S = [H.sym(o, N, H.pi.KINDS) for o in ops]
                j = next(x for x in range(len(S)) if S[x:x + 4] == R.MAP_ANCHOR)
                ops[j + 2][1][1] = 1
                L[k] = t[0] + '  ' + ' '.join(block_tokens(ops)) + ' '
        write_lines(p, L)
        try:
            R.build(bad, os.path.join(tmp, 'o2')); check(False, '지도 클릭 처리를 못 찾으면 멈춤')
        except PortError as e:
            check('지도 클릭' in str(e), f'지도 클릭 처리를 못 찾으면 멈춤: {e}')
        try:
            R.build(SRC, r'C:\x\Modules\y'); check(False, 'Modules 아래 출력 거부')
        except PortError as e:
            check('Modules' in str(e), 'Modules 아래 출력 거부')
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def main():
    tmp = tempfile.mkdtemp(prefix='rtc_')
    try:
        out = os.path.join(tmp, 'out')
        r = R.build(SRC, out)
        print(f'생성: {r}')
        check(r['spawn'] == ({'mst_lead_charge': [18], 'mst_castle_attack_walls_defenders_sally': [9]} if R.DECOY else {}), f'생성 트리거 조건 위치 {r["spawn"]}')
        mod, N = scope(out)
        print('2 validate.py')
        p = subprocess.run([sys.executable, '-I', '-X', 'utf8', os.path.join(HERE, 'validate.py'), out], capture_output=True, text=True, encoding='utf-8')
        check('오류 0건' in p.stdout, 'validate.py 오류 0건')
        run_vm(mod, out)
        hud_vm(mod)
        refusals(out)
        check(r['troops'] == ([R.DECOY_TRP] if R.DECOY else []) and (N['trp'][-1] == R.DECOY_TRP) == R.DECOY, f'대역 전용 병종 {r["troops"]}, 끝 {N["trp"][-1]}')
        if R.DECOY:
            print('6 대역 없는 빌드(RTC_DECOY=0)')
            p = subprocess.run([sys.executable, '-I', '-X', 'utf8', os.path.abspath(__file__), *sys.argv[1:]], capture_output=True, text=True, encoding='utf-8',
                               env=dict(os.environ, RTC_DECOY='0'))
            check(p.returncode == 0 and '결과: 실패 0건' in p.stdout, '대역 없는 빌드 시험 실패 0건' + ('' if p.returncode == 0 else ' ' + p.stdout[-800:]))
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    print(f'결과: 실패 {len(FAIL)}건')
    sys.exit(1 if FAIL else 0)


if __name__ == '__main__':
    main()
