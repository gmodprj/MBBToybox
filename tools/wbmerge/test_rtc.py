"""전장 지휘(19단계 rtc_patch.py) 시험. 사용: py -I -X utf8 test_rtc.py [18단계 출력(기본 build\\fin12\\module)]

1 범위: 바뀐 파일은 다섯 개, 기존 줄은 훅 자리(모드 옵션 불러오기·이벤트, 개수 줄)만 바뀌고 나머지는 그대로, 전투 템플릿 9곳 끝에 트리거 4개
2 validate.py 오류 0
3 해석기 실행(출력 txt를 기호로 풀어 돌린다. 지형 높이·마우스 광선·장면 경계는 가짜 엔진):
  설정 파일, 켜기·끄기(사망 카메라 넘기기 포함), 이동·회전·높이·경계, 지면 찾기, 대형 고르기, 클릭 이동·돌격·정지, 힌트 줄, 설정 화면, 모드 옵션 버튼, 전투 트리거
4 중단 조건: 다시 적용, 원본 지도 클릭 처리를 못 찾을 때, Modules 아래 출력"""
import difflib
import math
import os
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

SRC = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, 'build', 'fin12', 'module')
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
        self.class_names = {k: f'C{k}' for k in range(9)}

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
        for k in (1, 2):
            t = t.replace('{s%d}' % k, self.s.get(k, ''))
        return t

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
        if n == 'class_is_listening_order':
            return v(1) in self.listen or 9 in self.listen
        if n == 'agent_is_alive':
            return self.alive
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
        conds = ('eq', 'gt', 'ge', 'is_between', 'key_is_down', 'key_clicked', 'class_is_listening_order', 'agent_is_alive', 'main_hero_fallen',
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
        elif n == 'agent_get_team':
            put(0, self.team)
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
        elif n == 'presentation_set_duration':
            self.duration = v(0)
        elif n == 'start_presentation':
            self.started.append(a[0])
        elif n == 'set_show_messages':
            pass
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


def frames(vm, run, n, dt=16):
    for _ in range(n):
        vm.time += dt; vm.exec(run); vm.clicked = set()


def scope(out):
    print('1 범위')
    changed = sorted(f for f in os.listdir(SRC) if f.endswith('.txt') and open(os.path.join(SRC, f), 'rb').read() != open(os.path.join(out, f), 'rb').read())
    check(changed == sorted(['variables.txt', 'quick_strings.txt', 'scripts.txt', 'presentations.txt', 'mission_templates.txt']), f'바뀐 파일 {changed}')
    N0 = load_names(SRC); N1 = load_names(out)
    for k in N0:
        check(N1[k][:len(N0[k])] == N0[k], f'이름표 {k}: 앞부분 그대로, 끝에만 더함 (+{len(N1[k]) - len(N0[k])})')
    check(N1['var'].index('rtc_on') == R.BASE and N1['var'][-1] == R.VARS[-1], f'변수 base {R.BASE}')
    # 줄 단위: 기존 줄이 순서대로 남고(바뀐 줄은 개수 줄과 모드 옵션 두 줄), 더한 줄은 정해진 것만
    for f, allow in (('scripts.txt', 1), ('quick_strings.txt', 1), ('variables.txt', 0), ('presentations.txt', 3), ('mission_templates.txt', len(R.TARGETS))):
        a, b = read_lines(os.path.join(SRC, f)), read_lines(os.path.join(out, f))
        sm = difflib.SequenceMatcher(None, a, b, autojunk=False)
        rep = sum(i2 - i1 for tag, i1, i2, j1, j2 in sm.get_opcodes() if tag in ('replace', 'delete'))
        check(rep <= allow, f'{f}: 바뀌거나 지워진 기존 줄 {rep}(허용 {allow})')
    mod0, mod1 = H.Module(SRC, N0), H.Module(out, N1)
    for m in R.TARGETS:
        t0, t1 = mod0.mission_triggers(m), mod1.mission_triggers(m)
        same = [(h, [mod0.sym(b) for b in bl]) for h, bl in t0] == [(h, [mod1.sym(b) for b in bl]) for h, bl in t1[:len(t0)]]
        new = [(h, [mod1.sym(b) for b in bl]) for h, bl in t1[len(t0):]]
        exp = [(list(h), [c, s]) for h, c, s in R.TRIGGERS]
        check(same and new == exp, f'{m}: 기존 트리거 {len(t0)}개 그대로, 끝에 {len(new)}개')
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
    vm.cam.o = [5.0, 5.0, 12.0]; vm.cam.rot(2, 30); vm.g['deathcam_on'] = 0; vm.time = 1000
    vm.exec(cam[-60.0])
    g0 = vm.ground(5, 5)
    check(vm.g['rtc_cam'] == 1 and vm.g['deathcam_on'] == 2 and vm.g['rtc_dc'] == 0 and vm.cam_mode == 1, '켜기: 상태 1, 사망 카메라 멈춤(2), 수동 카메라')
    check(abs(vm.cam.o[2] - (12 + 8)) < 0.02 and vm.g['rtc_yaw'] == 3000 and vm.g['rtc_pitch'] == R.PITCH0, f'켜기: 8 m 위로, 방향 30도, 내려다보기 35도 (z {vm.cam.o[2]:.2f})')
    f = vm.cam.axis(1)
    check(abs(math.degrees(math.asin(f[2])) - R.PITCH0 / 100) < 0.1, '카메라 앞 방향이 아래로 35도')
    texts = [o.get('text') for o in vm.ovl.values()]
    check(dict(R.TEXTS)['h1'] in texts and dict(R.TEXTS)['h2'] in texts, '힌트 두 줄')
    poss = [o.get('pos') for o in vm.ovl.values() if o.get('pos')]
    check(all(not (20 <= x <= 360 and 85 <= y <= 190) for x, y in poss) and all(y < 85 for x, y in poss), f'힌트 줄은 엔진 알림 구역 밖, 화면 아래 {poss}')
    run = cam[-61.0]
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
    vm.down = {R.K_F}; frames(vm, run, 300, 50); vm.down = set()
    check(abs(vm.cam.o[2] - vm.ground(*vm.cam.o[:2]) - R.MIN_H / 100) < 0.02, f'F: 지면 위 {R.MIN_H / 100} m에서 멈춘다')
    vm.down = {R.K_R}; frames(vm, run, 400, 100); vm.down = set()
    check(abs(vm.cam.o[2] - vm.ground(*vm.cam.o[:2]) - R.MAX_H / 100) < 0.02, f'R: 지면 위 {R.MAX_H / 100} m에서 멈춘다')
    z0 = vm.cam.o[2]; vm.clicked = {R.K_WUP}; frames(vm, run, 1); check(vm.cam.o[2] < z0 - 1, '휠 위로: 내려간다')
    z0 = vm.cam.o[2]; vm.down = set(); vm.clicked = {R.K_WDN}; vm.time += 16; vm.exec(run); vm.clicked = set()
    check(vm.cam.o[2] > z0 - 0.01, '휠 아래로: 올라간다(한계면 그대로)')
    # 회전: Q 1초면 +90도, 오른쪽 끌기
    y0 = vm.g['rtc_yaw']; vm.down = {R.K_Q}; frames(vm, run, 50, 20); vm.down = set()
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
    vm.cam.o[0] = 99.5; vm.down = {R.K_D, R.K_LSHIFT}; vm.g['rtc_yaw'] = 0; frames(vm, run, 100, 50); vm.down = set()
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
    vm.listen = {1}; vm.calls = []; vm.clicked = {R.K_G}; frames(vm, run, 1)
    check(vm.calls == [('team_give_order_from_order_panel', vm.player, R.ORD_CHARGE)] and vm.g['g_formation_group1_selected'] == 1, f'G: 원본 명령 패널 스크립트로 돌격 {vm.calls}')
    vm.calls = []; vm.clicked = {R.K_X}; frames(vm, run, 1)
    check(vm.calls == [('team_give_order_from_order_panel', vm.player, R.ORD_STAND)], 'X: 그 자리에 정지')
    # 힌트 줄
    vm.listen = {0, 2}; vm.alive = True; frames(vm, run, 1)
    t = vm.ovl[vm.g['rtc_hint']]['text']
    check(t == '고른 대형: C0 C2      (몸은 그 자리에 서 있습니다)', f'힌트: 고른 대형과 생존 안내 ({t})')
    vm.alive = False; vm.listen = set(); frames(vm, run, 1)
    check(vm.ovl[vm.g['rtc_hint']]['text'] == '고른 대형: 없음', '힌트: 없음, 쓰러진 뒤에는 안내 없음')
    vm.alive = True
    # 끄기(살아 있음)
    vm.clicked = {R.K_F10}; frames(vm, run, 1)
    check(vm.g['rtc_cam'] == -1 and vm.g['deathcam_on'] == 0 and vm.cam_mode == 0 and vm.duration == 0, '끄기: 원래 시점, 사망 카메라 되돌림, 화면 닫음')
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
    vm.clicked = {R.K_F10}; frames(vm, run, 1, R.ARM_MS - 40)
    check(vm.g['rtc_cam'] == 1 and vm.duration != 0, f'켠 뒤 {R.ARM_MS} ms 안의 F10: 닫지 않는다')
    vm.time += 40
    vm.fallen = True; vm.cam.o = [3.0, 4.0, 20.0]
    vm.clicked = {R.K_F10}; frames(vm, run, 1)
    check(vm.g['deathcam_on'] == 1 and vm.cam_mode == 1 and vm.g['deathcam_death_pos_x'] == 30000 and vm.g['deathcam_death_pos_z'] == 200000,
          '쓰러진 뒤 끄기: 사망 카메라가 이어받는다(Home 위치 = 지금 카메라)')
    # 이어 가기: 원본 지도가 닫힌 뒤 다시 켤 때는 위치를 그대로
    vm.fallen = False; vm.g['rtc_cam'] = 0; vm.exec(cam[-60.0]); vm.cam.o = [1.0, 2.0, 30.0]; y0 = vm.g['rtc_yaw']
    check(vm.block(trig[2][0], 0, len(trig[2][0]), {}, []) is True, '자유 카메라 화면이 닫혀 있고 지도가 없으면 이어 간다')
    vm.exec(cam[-60.0]); check(vm.cam.o[:2] == [1.0, 2.0] and vm.g['rtc_yaw'] == y0 and vm.g['deathcam_on'] == 2, '이어 갈 때: 위치·방향 그대로')
    vm.prsnt = {R.CAM}; check(not vm.block(trig[2][0], 0, len(trig[2][0]), {}, []), '화면이 떠 있으면 이어 가기 없음')
    vm.prsnt = set()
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


def refusals(out):
    print('4 중단 조건')
    tmp = tempfile.mkdtemp(prefix='rtc_t_')
    try:
        try:
            R.build(out, os.path.join(tmp, 'again')); check(False, '다시 적용 거부')
        except PortError as e:
            check('이미' in str(e), f'다시 적용 거부: {e}')
        bad = os.path.join(tmp, 'bad'); os.makedirs(bad)
        for f in os.listdir(SRC):
            if f.endswith('.txt'):
                shutil.copyfile(os.path.join(SRC, f), os.path.join(bad, f))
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
        mod, N = scope(out)
        print('2 validate.py')
        p = subprocess.run([sys.executable, '-I', '-X', 'utf8', os.path.join(HERE, 'validate.py'), out], capture_output=True, text=True, encoding='utf-8')
        check('오류 0건' in p.stdout, 'validate.py 오류 0건')
        run_vm(mod, out)
        refusals(out)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    print(f'결과: 실패 {len(FAIL)}건')
    sys.exit(1 if FAIL else 0)


if __name__ == '__main__':
    main()
