"""전장 지휘(19단계 rtc_patch.py) 시험. 사용: py -I -X utf8 test_rtc.py <18단계 출력(체인 출력의 base18)>

1 범위: 바뀐 파일은 다섯 개, 기존 줄은 훅 자리(모드 옵션 불러오기·이벤트, 개수 줄)만 바뀌고 나머지는 그대로, 전투 템플릿 9곳 끝에 트리거(TRIGGERS)
2 validate.py 오류 0
3 해석기 실행(출력 txt를 기호로 풀어 돌린다. 지형 높이·마우스 광선·장면 경계·에이전트는 가짜 엔진):
  설정 파일, 켜기·끄기(사망 카메라 넘기기 포함), 몸 숨기기·지키기·되돌리기(말 포함), 이동·회전·높이·경계(엔진 카메라를 다시 읽지 않음, 시간 0 대체),
  지면 찾기, 대형 고르기, 클릭 이동·돌격·정지, 힌트 줄, 설정 화면, 모드 옵션 버튼, 전투 트리거,
  (2026-12-06) 가운데 클릭 고르기·가운데 끌기 이동·이동 속도·화면 표식(이름표·명령 위치)·일제 사격(수동·발사·자동),
  배치 단계(전투 직전 메뉴의 선택 옮기기, Immersive 계획 적용·놓아 주기, 배치 들어가기·붙잡기·줄 세우기·범위·전투 시작)
1b 메뉴: 들판 전투 두 선택지 끝, 전투 직전 메뉴 선택지, 계획 메뉴 완료(나머지 메뉴는 그대로)
4 중단 조건: 다시 적용, 원본 지도 클릭 처리를 못 찾을 때, 전투 직전 메뉴가 예상과 다를 때, Modules 아래 출력"""
import difflib
import math
import os
import random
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
import rtc_units as UN  # noqa: E402
import rtc_split as SP  # noqa: E402

MK_EVERY = UN.CNT_MS // 16 + 1      # 시험의 한 프레임은 16 ms: 이만큼 지나면 다시 센다

CRLF, LF = chr(13) + chr(10), chr(10)
SRC = sys.argv[1] if len(sys.argv) > 1 else None
FAIL = []


def check(ok, msg):
    print(('  ok   ' if ok else '  FAIL ') + msg)
    if not ok:
        FAIL.append(msg)


def key_names():
    """조작 설정 이름표 20줄: 쓰는 키 19개와 쓰지 않는 20번 칸."""
    return [f'ui_custom_key_{i + 1}|{c[1]}' for i, c in enumerate(R.CUSTOM)] + ['ui_custom_key_20|' + SPARE]


def width(s, size=1000):
    """글자 폭 어림(test_dfes.py의 width와 같은 식): 한글 18, 빈칸 8, 나머지 9."""
    return sum(18 if '가' <= c <= '힣' else 8 if c == ' ' else 9 for c in s) * size // 1000


SPARE = '전장 지휘: (쓰지 않음)'      # 조작 설정 20번 칸의 이름(V012)
# 기본 키의 이름(2026-12-11 게임의 조작 설정 화면에서 읽음, R.CUSTOM 차례). 글 폭을 셀 때 {s40}~에 넣는다
KEY_NAMES = ['F10', 'W', 'S', 'A', 'D', 'Left Arrow', 'Right Arrow', 'Page Up', 'Page Down', 'Left Shift', 'V', 'B', 'Up Arrow', 'Down Arrow', 'Home', 'N', 'M', ',', 'Enter']
# 어림 폭에 곱하는 화면별 비. 게임 측정 둘: 2026-12-07 넷째 힌트 줄(기본 키, 글자 800) 폭 760 / 어림 824,
# 2026-12-11 설정 화면 대역 경고 줄(글자 900) x 90~845 = 755 / 어림 942(글이 RTC_DECOY에 따라 달라 상수로 둔다)
HINT_K, SET_K = 760 / 824, 755 / 942


def shown(t, long=None):
    """글 t에 키 이름을 넣은 것. long = 이름이 긴 키(Right Arrow)로 바꿔 볼 키 차례."""
    t = re.sub(r'[{]s(\d+)[}]', lambda m: 'Right Arrow' if int(m.group(1)) - 40 == long else KEY_NAMES[int(m.group(1)) - 40], t)
    return t.replace('{reg2}', '1000')


def spans(t, size, k):
    """(기본 키일 때의 폭, 글에 든 키를 하나씩 Right Arrow로 바꿨을 때의 가장 큰 폭)."""
    w = lambda s: round(width(s, size) * k)  # noqa: E731
    return w(shown(t)), max([w(shown(t, int(n) - 40)) for n in re.findall(r'[{]s(\d+)[}]', t)] or [w(shown(t))])


# 2026-12-12까지 설치한 조작 설정 이름 19개(생성기에서 가져오지 않는 고정 표: 옛 설치본을 입력으로 줄 때 쓴다)
OLD19 = ['전장 지휘: 켜기와 끄기', '전장 지휘: 앞으로', '전장 지휘: 뒤로', '전장 지휘: 왼쪽으로', '전장 지휘: 오른쪽으로', '전장 지휘: 왼쪽으로 돌기',
         '전장 지휘: 오른쪽으로 돌기', '전장 지휘: 높이 올리기', '전장 지휘: 높이 내리기', '전장 지휘: 빠르게', '전장 지휘: 돌격', '전장 지휘: 그 자리에 정지',
         '전장 지휘: 이동 속도 올리기', '전장 지휘: 이동 속도 내리기', '전장 지휘: 처음 이동 속도', '전장 지휘: 수동 일제 사격 켜고 끄기', '전장 지휘: 일제 사격 발사',
         '전장 지휘: 자동 일제 사격 켜고 끄기', '전장 지휘: 배치 끝내고 전투 시작']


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


def local(anchor, p):
    """p(세계 좌표)를 anchor의 로컬 좌표(x 옆, y 앞, z 위)로."""
    d = [p[k] - anchor.o[k] for k in range(3)]
    return [sum(anchor.axis(a)[k] * d[k] for k in range(3)) for a in range(3)]


def screen(cam, p):
    """가짜 엔진의 화면 투영: 카메라 앞 방향이 화면 가운데(0.5, 0.375), 좌우 시야 90도(4:3), 위가 y 큰 쪽. 카메라 뒤는 뒤집힌 값(엔진이 거르지 않는다고 본다)."""
    lx, ly, lz = local(cam, p)
    if abs(ly) < 1e-9:
        return [9.0, 9.0]
    return [0.5 + 0.5 * lx / ly, 0.375 + 0.5 * lz / ly]


class Done(Exception):
    pass


class VM:
    def __init__(self, mod):
        self.M = mod; self.N = mod.N
        # 일반 시험은 지도 호출만 기록한다. marker_flags에서는 원본 좌표 변환과 RTC 지도를 직접 실행한다.
        self.scripts = {n: self.M.sym(r[2]) for n, r in mod.scripts().items() if n.startswith('rtc_') and n != 'rtc_minimap'}
        self.reset()

    def reset(self):
        self.g = {}; self.regs = {}; self.s = {}; self.pos = {}; self.mult = 1
        self.down, self.clicked = set(), set(); self.hud = 1; self.hudlog = []
        self.mouse = (500, 375); self.ray = None; self.time = 0
        self.ground = lambda x, y: 0.0
        self.bounds = ((-100.0, -100.0), (100.0, 100.0))
        self.cam = Pos(); self.cam_mode = 0
        self.listen = set(); self.orders = []; self.calls = []; self.msgs = []; self.mini = []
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
        # 2026-12-06: 병사 대형, 사람이 아닌 에이전트, 대형별 이동 명령·명령 위치
        self.div = {}; self.nonhuman = set(); self.morder = {}; self.opos = {}
        # 2026-12-06 배치 단계: 병종 슬롯, 지정 목적지(공격하지 않음 여부), 지정 모드를 지운 에이전트, 다시 생각하게 한 에이전트
        self.tslot = {}; self.scripted = {}; self.cleared = []; self.rethink = []; self.jumps = []
        # 2026-12-07: 병종 병과, 아이템 종류, 도망치는 에이전트
        self.tclass = {}; self.itype = {}; self.routed = set(); self.cls = {}; self.back = 0     # cls: 병사 → 병종의 대형(적어 둔 병사만 엔진의 되돌림을 겪는다), back: 되돌린 수
        # 2026-12-12: 쓰러짐을 다음 프레임으로 미루기(엔진은 같은 프레임에 아직 쓰러지지 않았을 수 있다)
        self.fall_late = False; self.fall_wait = False
        # 2026-12-12: 엔진 알림 켜짐(set_show_messages), 알림이 켜진 채 낸 팀 명령
        self.show = 1; self.loud = []
        # 2026-12-12: 엔진의 대상 이름 상자(show_object_details_overlay)
        self.details = 1
        # 2026-12-13: 켜면 이동 명령과 명령 위치가 엔진처럼 남는다(대기열 시험). 끄면 시험이 morder·opos를 직접 둔다
        self.live = False
        # 2026-12-13 부대 카드: 에이전트 병종, 영웅 병종, 병종 이름, 병사의 무기 칸, 사격 중지 명령
        self.atrp = {}; self.heroes = set(); self.gearof = {}; self.hold = {}
        # 실험판(rtc_probe.py): 탄약, 단순 행동, 조준·싸움 막기
        self.ammo = {}; self.behave = {}; self.aims = {}; self.fights = {}
        self.gear_orders = {}
        # 2026-12-14 저장 편성: 플레이어 부대의 (병종, 인원), 병종의 병과, 에이전트의 부대, 게임을 불러왔는가
        self.party = []; self.trcls = {}; self.apty = {}; self.ingame = True

    def settle(self):
        """프레임이 넘어갈 때: 미뤄 둔 쓰러짐을 적용한다."""
        if self.fall_wait:
            self.alive = False; self.fallen = True; self.fall_wait = False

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
        if q == 'qstr_{reg2}':
            return str(self.regs[2])
        t = self.text(q).replace('{!}', '')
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
            if n in ('try_begin', 'try_for_range', 'try_for_agents'):
                j = self.match(ops, i)
                if n == 'try_begin':
                    self.tryblock(ops, i + 1, j, loc, params)
                elif n == 'try_for_agents':
                    for x in sorted(self.body):
                        self.put(t[1], x, loc); self.block(ops, i + 1, j, loc, params)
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
        if n == 'agent_is_human':
            return v(0) != self.horse and v(0) not in self.horses.values() and v(0) not in self.nonhuman
        if n == 'agent_is_ally':
            return self.teams.get(v(0), self.team) == self.team or v(0) in getattr(self, 'allies', ())
        if n == 'main_hero_fallen':
            return self.fallen
        if n == 'agent_is_routed':
            return v(0) in self.routed
        if n == 'is_presentation_active':
            return a[0] in self.prsnt
        if n == 'troop_slot_eq':
            return self.tslot.get((v(0), v(1)), 0) == v(2)
        if n == 'agent_slot_eq':
            return self.aslot.get((v(0), v(1)), 0) == v(2)
        if n == 'agent_is_in_special_mode':
            return v(0) in self.scripted
        if n == 'troop_is_hero':
            return v(0) in self.heroes
        if n == 'party_is_active':
            return self.ingame
        if n == 'troop_slot_ge':
            return self.tslot.get((v(0), v(1)), 0) >= v(2)
        if n == 'dict_load_file_json':
            d = v(0)
            if a[1] not in self.files or getattr(self,'read_failure',False):
                return False
            self.dicts[d] = dict(self.files[a[1]]); return True
        raise AssertionError(f'조건 연산 없음: {n}')

    def op(self, n, a, loc, params):
        v = lambda k: self.val(a[k], loc)  # noqa: E731
        put = lambda k, x: self.put(a[k], x, loc)  # noqa: E731
        conds = ('eq', 'gt', 'ge', 'is_between', 'key_is_down', 'key_clicked', 'game_key_is_down', 'game_key_clicked', 'class_is_listening_order', 'agent_is_alive', 'agent_is_human', 'main_hero_fallen', 'agent_is_routed',
                 'is_presentation_active', 'dict_load_file_json', 'troop_slot_eq', 'troop_slot_ge', 'agent_slot_eq', 'troop_is_hero', 'agent_is_in_special_mode', 'party_is_active')
        if n in conds or n == 'agent_is_ally':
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
        elif n == 'store_script_param':
            put(0, params[v(1) - 1])
        elif n == 'store_trigger_param_1':
            put(0, self.tp[0])
        elif n == 'store_trigger_param_2':
            put(0, self.tp[1])
        elif n == 'show_hud':
            self.hud = v(0); self.hudlog.append(self.hud)
        elif n == 'set_fixed_point_multiplier':
            self.mult = v(0)
        elif n == 'convert_to_fixed_point':
            put(0, v(0) * self.mult)
        elif n == 'call_script':
            args = [v(k) for k in range(1, len(a))]
            if a[0] == 'rtc_minimap':
                self.mini.append(tuple(args))
            elif a[0] in self.scripts:
                saved = self.params
                ok = self.block(self.scripts[a[0]], 0, len(self.scripts[a[0]]), {}, args)
                self.params = saved
                if not ok:                            # 부른 스크립트가 맨 위 조건에서 실패하면 부른 쪽 블록도 실패한다
                    return False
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
        elif n == 'scene_prop_get_num_instances':
            assert a[1] == 'spr_inventory'
            put(0, 0)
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
                if self.fall_late:
                    self.fall_wait = True
                else:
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
            if v(2) in (9, 10, 15, 16):
                self.gear_orders['team_get_weapon_usage_order', v(0), v(1)] = {10: 0, 9: 1, 15: 2, 16: 3}[v(2)]
            elif v(2) in (3, 4):
                self.gear_orders['team_get_riding_order', v(0), v(1)] = v(2) - 2
            if v(0) == self.teams.get(self.player, self.team):       # 엔진(callLeaderlessClassAgentsBack): 듣지 않는 대형의 병사를, 병종의 대형이 듣고 있으면 그리로 되돌린다
                hear = set(range(9)) if 9 in self.listen else self.listen
                for i, c in self.cls.items():
                    if self.teams.get(i, self.team) == v(0) and self.div.get(i, c) not in hear and c in hear:
                        self.div[i] = c; self.back += 1
            if self.live and v(2) in (0, 1, 2, 5, 6, 11, 14):
                self.morder[(v(0), v(1))] = v(2)
            if self.show:
                self.loud.append(self.orders[-1])
        elif n == 'team_set_order_position':
            self.orders.append(('pos', v(0), v(1), tuple(round(c, 2) for c in self.P(v(2)).o)))
            if self.live:
                self.opos[(v(0), v(1))] = tuple(self.P(v(2)).o)
        elif n == 'agent_get_division':
            put(0, self.div.get(v(1), 0))
        elif n == 'team_get_movement_order':
            put(0, self.morder.get((v(1), v(2)), 1))
        elif n == 'team_get_order_position':
            q = Pos(); q.o = list(self.opos.get((v(1), v(2)), (0.0, 0.0, 0.0))); self.pos[int(v(0))] = q
        elif n == 'party_get_num_companion_stacks':
            assert a[1] == 'p_main_party'; put(0, len(self.party))
        elif n == 'party_stack_get_troop_id':
            put(0, self.party[v(2)][0])
        elif n == 'party_stack_get_size':
            put(0, self.party[v(2)][1])
        elif n == 'troop_get_class':
            put(0, self.trcls.get(v(1), 0))
        elif n == 'agent_get_party_id':
            put(0, self.apty.get(v(1), 'p_main_party' if self.teams.get(v(1), self.team) == self.team else 'p_enemy'))
        elif n == 'agent_get_troop_id':
            put(0, self.atrp.get(v(1), 0))
        elif n == 'agent_get_ammo':
            put(0, self.ammo.get(v(1), 10))
        elif n == 'agent_get_simple_behavior':
            put(0, self.behave.get(v(1), 0))
        elif n == 'agent_ai_set_can_aim':
            self.aims[v(0)] = v(1)
        elif n == 'agent_ai_set_can_fight':
            self.fights[v(0)] = v(1)
        elif n == 'dict_set_str':
            self.dicts[v(0)][self.s.get(v(1), '')] = self.s.get(v(2), '')
        elif n == 'agent_get_item_slot':
            put(0, self.gearof.get((v(1), v(2)), -1))
        elif n in ('team_get_weapon_usage_order', 'team_get_riding_order'):
            put(0, self.gear_orders.get((n, v(1), v(2)), 0))
        elif n == 'team_get_hold_fire_order':
            put(0, self.hold.get((v(1), v(2)), 0))
        elif n == 'str_store_troop_name':
            self.s[v(0)] = f'병종{v(1)}'
        elif n == 'str_store_string_reg':
            self.s[v(0)] = self.s.get(v(1), '')
        elif n == 'str_clear':
            self.s[v(0)] = ''
        elif n == 'str_length':
            put(0, len(self.s.get(v(1), '')))
        elif n == 'str_compare':
            a_, b_ = self.s.get(v(1), ''), self.s.get(v(2), ''); put(0, (a_ > b_) - (a_ < b_))
        elif n == 'val_abs':
            put(0, abs(v(0)))
        elif n == 'position_transform_position_to_local':
            q = Pos(); q.o = local(self.P(v(1)), self.P(v(2)).o); self.pos[int(v(0))] = q
        elif n == 'position_get_screen_projection':
            q = Pos(); q.o = [*screen(self.cam, self.P(v(1)).o), 0.0]; self.pos[int(v(0))] = q
        elif n == 'overlay_set_display':
            self.ovl[v(0)]['display'] = v(1)
        # 글·화면
        elif n == 'display_message':
            self.msgs.append(a[0]); self.mregs = dict(self.regs)      # 글은 알리는 순간의 숫자로 만들어진다(표식이 뒤에 reg1·reg2를 쓴다)
        elif n == 'str_store_string':
            self.s[v(0)] = self.fmt(a[1])
        elif n == 'str_store_class_name':
            self.s[v(0)] = self.class_names[v(1)]
        elif n in ('create_text_overlay', 'create_game_button_overlay', 'create_check_box_overlay', 'create_mesh_overlay', 'create_number_box_overlay',
                   'create_image_button_overlay'):
            self.nov += 1; put(0, self.nov); self.ovl[self.nov] = dict(kind=n, text=self.fmt(a[1]) if a[1] == 'qstr_{reg2}' or a[1] in dict((R.Q[k], 1) for k, _ in R.TEXTS) else a[1],
                                                           flags=int(a[2]) if n == 'create_text_overlay' and len(a) > 2 and a[2].lstrip('-').isdigit() else 0)
        elif n == 'overlay_set_text':
            self.ovl[v(0)]['text'] = self.s.get(v(1), '')
        elif n == 'overlay_set_position':
            self.ovl[v(0)]['pos'] = (self.fx(self.P(v(1)).o[0]), self.fx(self.P(v(1)).o[1]))
        elif n in ('overlay_set_size', 'overlay_set_color', 'overlay_set_alpha', 'overlay_set_val'):
            self.ovl[v(0)][n] = v(1) if n != 'overlay_set_size' else (self.fx(self.P(v(1)).o[0]), self.fx(self.P(v(1)).o[1]))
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
            self.show = v(0)
        elif n == 'show_object_details_overlay':
            self.details = v(0)
        elif n == 'set_trigger_result':
            self.tresult = v(0)
        elif n in ('jump_to_menu', 'change_screen_mission'):
            self.jumps.append(a[0] if a else n)
        elif n == 'store_mod':
            put(0, v(1) % v(2))
        elif n == 'store_and':
            put(0, v(1) & v(2))
        elif n == 'val_or':
            put(0, v(0) | v(1))
        elif n == 'store_atan2':
            put(0, self.fx(math.degrees(math.atan2(self.fl(v(1)), self.fl(v(2))))))
        elif n == 'overlay_set_mesh_rotation':
            self.ovl[v(0)]['rot'] = round(math.degrees(math.atan2(-self.P(v(1)).axis(1)[0], self.P(v(1)).axis(1)[1])))
        elif n == 'troop_get_slot':
            put(0, self.tslot.get((v(1), v(2)), 0))
        elif n == 'troop_set_slot':
            self.tslot[(v(0), v(1))] = v(2)
        elif n == 'agent_set_scripted_destination_no_attack':
            self.scripted[v(0)] = (tuple(round(c, 2) for c in self.P(v(1)).o), 'no_attack', v(2))
        elif n == 'agent_set_scripted_destination':
            self.scripted[v(0)] = (tuple(round(c, 2) for c in self.P(v(1)).o), 'attack', v(2))
        elif n == 'agent_get_scripted_destination':
            q = Pos(); q.o = list(self.scripted[v(1)][0]); self.pos[int(v(0))] = q
        elif n == 'agent_set_division':
            self.div[v(0)] = v(1)
        elif n == 'troop_set_class':
            self.tclass[v(0)] = v(1)
        elif n == 'item_get_type':
            put(0, self.itype.get(v(1), 0))
        elif n == 'agent_clear_scripted_mode':
            self.scripted.pop(v(0), None); self.cleared.append(v(0))
        elif n == 'agent_force_rethink':
            self.rethink.append(v(0))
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
            if not getattr(self, 'write_failure', False):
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
    vm.settle()
    if vm.block(tr[0], 0, len(tr[0]), {}, []):
        vm.exec(tr[1]); return True
    return False


def fresh(mod, trig, cam=None):
    """새 전투 장면: 빈 설정 파일, 플레이어만, 시작 트리거가 전역 변수를 채운 상태. cam을 주면 자유 카메라까지 켠다."""
    v = VM(mod); v.files = {}; v.time = 1000; v.g['deathcam_on'] = 0; v.body = {v.player: Pos()}; v.exec(trig[0][1])
    if cam:
        v.exec(cam[-60.0])
    return v


def decoy_tests(vm, cam, run, trig):
    Q = R.Q
    keep, fell, fix = trig[4], trig[5], trig[6]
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
    # 2026-12-07 대역의 대형(사용자 결정 '그 대형의 한 명으로'): 말을 탔으면 기병, 무기 칸에 활·쇠뇌·권총·총이 있으면 궁병, 아니면 보병.
    # 병종 병과를 만들기 전에 두고, 만든 뒤 대형과 PoP 대형 슬롯도 둔다(PoP 생성 트리거가 말 때문에 바꿔 두어도)
    def cls(eq, horse=-1):
        vm.reset(); vm.files = {}; vm.g['deathcam_on'] = 0; vm.horse = horse; vm.spawn_horse = horse >= 0
        vm.body = {vm.player: home.copy()}
        if horse >= 0:
            vm.body[horse] = home.copy()
        vm.teams = {vm.player: 3}
        for k, (it, ty) in eq.items():
            vm.inv[('trp_player', k)] = it; vm.itype[it] = ty
        vm.exec(cam[-60.0]); d = vm.g['rtc_dec']
        return vm.tclass.get(R.DECOY_TRP), vm.div.get(d), vm.aslot.get((d, R.SLOT_DIV))
    for nm, eq, horse, want in (('칼·방패', {0: (11, 2), 1: (12, 7)}, -1, 0), ('활', {0: (11, 2), 2: (13, 8)}, -1, 1), ('쇠뇌', {3: (14, 9)}, -1, 1),
                                ('총', {1: (15, 17)}, -1, 1), ('권총', {1: (16, 16)}, -1, 1), ('던지는 무기만', {0: (17, 10)}, -1, 0),
                                ('활이지만 말을 탐', {0: (13, 8)}, 9, 2), ('칼·말을 탐', {0: (11, 2)}, 9, 2), ('장비 없음', {}, -1, 0),
                                ('말 칸(8)에 활 종류가 있어도 무기 칸만 본다', {8: (18, 8)}, -1, 0)):
        got = cls(eq, horse)
        check(got == (want, want, want), f'대역의 대형({nm}): 병과·대형·PoP 슬롯 {got}, 예상 {want}')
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
    check(vm.faded == [d] and vm.vis[d] == 0 and vm.nodyn[d] == 1 and abs(vm.body[d].o[0] - 30) < 0.01 and abs(vm.body[d].o[2] - (vm.ground(30, 40) - 50)) < 0.02
          and vm.g['rtc_dec'] == -1 and not vm.damage,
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
    on(horse=9, spawn_horse=True); d = vm.g['rtc_dec']; h = vm.horses.pop(d); vm.exec(vm.scripts['rtc_cam_off'])
    check(sorted(vm.faded) == [d, h], f'대역이 내린 말도 끌 때 사라진다 (대역 {d}, 말 {h}, 사라지게 한 것 {vm.faded})')
    on(horse=9, spawn_horse=True); d = vm.g['rtc_dec']; h = vm.horses.pop(d); vm.dead.add(h); vm.exec(vm.scripts['rtc_cam_off'])
    check(vm.faded == [d], f'대역의 죽은 말은 건드리지 않는다 {vm.faded}')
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
    # 같은 흐름에서 엔진이 쓰러짐을 다음 프레임에 처리하는 갈래: 끄는 프레임에는 main_hero_fallen이 아직 거짓
    on(); vm.fall_late = True
    d = vm.g['rtc_dec']; vm.hp[d] = 30; fire(vm, keep)
    vm.dead.add(d); cp = Pos(); cp.o = [12.0, 13.0, 1.0]; vm.body[d] = cp.copy()
    fire(vm, keep); fire(vm, fell)
    was = (vm.alive, vm.g['rtc_cam'], vm.cam_mode, vm.g['deathcam_on'] == vm.g['rtc_dc'], [round(c, 2) for c in vm.body[vm.player].o]); vm.settle()
    check(was == (True, -1, 0, True, [12.0, 13.0, 1.0]) and not vm.alive, f'대역이 쓰러진 프레임에 아직 쓰러지지 않은 갈래 {was}')
    # 원본 명령 키 정지 덮기: 누른 뒤 1·6프레임째에 고른 대형 정지, 알림은 한 번
    on(); vm.listen = {2}; vm.calls = []; vm.msgs = []
    def ordered():      # 원본 메뉴의 둘째 키로 고수 명령이 왔다(명령 트리거)
        vm.g['rtc_on'] = 1; vm.tp = (0, vm.player); fire(vm, trig[11])
    vm.clicked = {R.K_FN[0]}; fire(vm, fix); vm.clicked = set(); ordered()
    check(vm.g['rtc_fix'] == R.ORDER_FIX and vm.calls == [], 'F1을 누른 프레임: 세기 시작(아직 명령 없음)')
    seq = []
    for _ in range(R.ORDER_FIX + 2):
        n0 = len(vm.calls); fire(vm, fix); seq.append(len(vm.calls) - n0)
    stand = ('team_give_order_from_order_panel', vm.player, R.ORD_STAND)
    check(seq == [1, 0, 0, 0, 0, 1, 0, 0, 0, 0] and vm.calls == [stand, stand] and 'call_script rtc_line_watch 1' in R.order_fix() and vm.msgs == [Q['ordfix']] and vm.g['g_formation_group2_selected'] == 1 and vm.g['rtc_fix'] == 0,
          f'정지 덮기: 1·6프레임째 고른 대형(2)에 정지, 알림 한 번 ({seq})')
    vm.g['rtc_ofrm'] = 0; vm.calls = []; vm.clicked = {R.K_FN[0]}; fire(vm, fix); vm.clicked = set(); ordered(); fire(vm, fix); fire(vm, fix)
    vm.clicked = {R.K_EQ}; fire(vm, fix); vm.clicked = set(); fire(vm, fix)
    check(vm.g['rtc_fix'] == R.ORDER_FIX - 1 and len(vm.calls) == 2, '세는 중 다시 누르면(=) 처음부터 다시 센다')
    vm.g['rtc_fix'] = 0; vm.clicked = {R.K_MINUS}; frames(vm, run, 1)
    check(vm.g['rtc_fix'] == R.ORDER_FIX, '자유 카메라 화면에서도 원본 명령 키(-)를 보고 세기 시작')
    vm.exec(vm.scripts['rtc_cam_off']); check(vm.g['rtc_fix'] == 0, '끄면 정지 덮기 세기도 멈춘다')
    # 알림은 전투마다 한 번
    def once():
        vm.g['rtc_ofrm'] = 0; vm.clicked = {R.K_FN[0]}; fire(vm, fix); vm.clicked = set(); ordered()
        for _ in range(R.ORDER_FIX + 2):
            fire(vm, fix)
    on(); vm.listen = {2}; vm.msgs = []; once(); once(); n = vm.msgs.count(Q['ordfix'])
    check(n == 1, f'덮기 알림은 전투마다 한 번 ({n})')
    vm.exec(trig[0][1]); vm.g['rtc_cam'] = 1; once(); n = vm.msgs.count(Q['ordfix'])
    check(n == 2, f'시작 트리거를 다시 돌리면 다시 한 번 ({n})')
    vm.g['rtc_cam'] = 0; vm.clicked = {R.K_FN[0]}; check(not fire(vm, fix), '꺼져 있으면 정지 덮기 없음')
    vm.clicked = set()


def new_tests(mod, out, cam, run, trig):
    """2026-12-06: 가운데 클릭 고르기, 가운데 끌기 이동, 이동 속도, 화면 표식, 일제 사격, 전투 트리거."""
    Q = R.Q
    vm = VM(mod); vm.files = {}
    home = Pos(); vm.body = {vm.player: home.copy()}; vm.g['deathcam_on'] = 0; vm.time = 1000
    vm.exec(trig[0][1])
    check(vm.g['rtc_mark'] == 1 and all(vm.g[f'rtc_{p}{k}'] == 0 for k in range(9) for p in ('vm', 'vt', 'vf')) and vm.g['rtc_vtl'] == 1000,
          '시작 트리거: 표식 설정을 읽고 일제 사격 상태를 비운다')
    vm.exec(cam[-60.0])
    check(vm.g['rtc_spd'] == R.SPD0 and vm.g['rtc_mdn'] == 0, '켜기: 이동 속도 100%, 가운데 버튼 뗌')
    c = vm.cam; f = c.axis(1)
    def at(lx, ly, lz):      # 카메라 로컬 → 세계
        return [c.o[k] + c.axis(0)[k] * lx + c.axis(1)[k] * ly + c.axis(2)[k] * lz for k in range(3)]
    def put(i, p, team=1, div=0):
        q = Pos(); q.o = list(p); vm.body[i] = q; vm.teams[i] = team; vm.div[i] = div
    def scr(p, dz=0.0):
        x, y = screen(vm.cam, [p[0], p[1], p[2] + dz]); return (round(x * 1000), round(y * 1000))
    put(20, (-3.0, 15.0, 0.0), div=2); put(21, (4.0, 15.0, 0.0), div=4); put(22, (-2.7, 15.0, 0.0), team=2, div=0)      # 화면 가운데는 비운다
    put(23, [x - (1.0 if k == 2 else 0.0) for k, x in enumerate(at(0, -20, 0))], div=5)      # 가슴이 카메라 바로 뒤(투영이 화면 가운데로 뒤집힘)
    put(24, (-3.0, 15.0, 0.0), div=7); vm.nonhuman.add(24)                                          # 말
    p6 = at(-12, 20, -9); put(25, (p6[0], p6[1], p6[2] - R.LABEL_Z / 100), div=6)                  # 이름표가 엔진 알림 구역(화면 x 200, y 150)
    # 가운데 클릭: 누르고 떼면 가리킨 아군 병사의 대형
    m20 = scr(vm.body[20].o, 1.0); vm.listen = {0}
    vm.mouse = m20; vm.down = {R.K_MMB}; frames(vm, run, 1); vm.down = set(); frames(vm, run, 1)
    check(vm.listen == {2} and vm.g['rtc_mdn'] == 0, f'가운데 클릭: 가리킨 병사의 대형 2만 ({m20}, {vm.listen})')
    vm.mouse = scr(vm.body[21].o, 1.0); vm.down = {R.K_MMB, R.K_LCTRL}; frames(vm, run, 1); vm.down = {R.K_LCTRL}; frames(vm, run, 1); vm.down = set()
    check(vm.listen == {2, 4}, 'Ctrl+가운데 클릭: 대형 4를 더한다')
    vm.msgs = []; vm.mouse = (500, 375); vm.down = {R.K_MMB}; frames(vm, run, 1); vm.down = set(); frames(vm, run, 1)
    check(vm.listen == {2, 4} and Q['nopick'] in vm.msgs, f'카메라 뒤 병사(투영이 가운데로 뒤집힘)는 고르지 않는다, 알림 {vm.msgs}')
    vm.msgs = []; vm.mouse = (scr(vm.body[22].o, 1.0)[0], scr(vm.body[22].o, 1.0)[1] + 200); vm.down = {R.K_MMB}; frames(vm, run, 1); vm.down = set(); frames(vm, run, 1)
    check(vm.listen == {2, 4} and Q['nopick'] in vm.msgs, '빈 곳(병사에서 멀다) 클릭: 그대로, 알림')
    vm.listen = set(); vm.run_script('rtc_pick', 1, 0); check(vm.listen == set(), '마우스가 빈 곳이면 아무 대형도 고르지 않는다')
    vm.mouse = scr(vm.body[22].o, 1.0); vm.run_script('rtc_pick', 1, 0); check(vm.listen == {2}, f'적(대형 0)이 더 가까워도 아군만 본다 ({vm.listen})')
    # 가운데 끌기: 움직이면 끌기, 땅을 잡아 끌듯 반대로, 떼도 고르지 않는다
    vm.listen = {4}; vm.mouse = (500, 300); vm.down = {R.K_MMB}; frames(vm, run, 1)
    o0 = vm.cam.o[:]; h = o0[2] - vm.ground(*o0[:2])
    vm.mouse = (600, 300); frames(vm, run, 1)
    exp = 100 * (h * 100 + R.PAN_BASE) * R.PAN_K / 1000 / 100
    check(vm.g['rtc_mdn'] == 2 and abs((o0[0] - vm.cam.o[0]) - exp) < 0.05 and abs(vm.cam.o[1] - o0[1]) < 0.01,
          f'가운데 끌기 오른쪽 100: 카메라가 왼쪽으로 {o0[0] - vm.cam.o[0]:.2f} m (예상 {exp:.2f})')
    o0 = vm.cam.o[:]; vm.mouse = (600, 350); frames(vm, run, 1)
    check(vm.cam.o[1] < o0[1] - 0.5, '가운데 끌기 위로: 카메라가 뒤로')
    vm.mouse = (999, 350); o0 = vm.cam.o[:]; frames(vm, run, 1); d = math.dist(o0[:2], vm.cam.o[:2])
    exp = 399 * (h * 100 + R.PAN_BASE) * R.PAN_K / 1000 / 100
    check(abs(d - exp) < 0.3, f'끄는 중에는 가장자리 이동 없음({d:.2f} m, 끌기만 {exp:.2f})')
    vm.down = set(); frames(vm, run, 1); check(vm.listen == {4} and vm.g['rtc_mdn'] == 0, '끈 뒤 떼면 고르지 않는다')
    vm.mouse = (500, 375); frames(vm, run, 1)
    vm.down = {R.K_MMB}; frames(vm, run, 1); vm.mouse = (503, 377); frames(vm, run, 1)
    check(vm.g['rtc_mdn'] == 1, f'{R.DRAG_TH} 이하로 움직이면 아직 클릭'); vm.down = set(); frames(vm, run, 1); vm.mouse = (500, 375)
    # 이동 속도
    vm.msgs = []; vm.clicked = {R.K_UPA}; frames(vm, run, 1)
    check(vm.g['rtc_spd'] == 125 and vm.msgs[-1:] == [Q['spd']], '↑: 이동 속도 125%, 알림')
    st0 = vm.cam.o[:]; hh = st0[2] - vm.ground(*st0[:2]); vm.down = {R.K_W}; frames(vm, run, 25, 20); vm.down = set()
    dd = math.dist(st0[:2], vm.cam.o[:2]); exp = (R.SPEED0 + hh * 100 * R.SPEED_H / 2) / 100 * 0.5 * 1.25
    check(abs(dd - exp) / exp < 0.08, f'125%로 W 0.5초 {dd:.2f} m (예상 {exp:.2f})')
    for _ in range(3):
        vm.clicked = {R.K_DNA}; frames(vm, run, 1)
    check(vm.g['rtc_spd'] == 64, f'↓ 세 번: 125 → 100 → 80 → 64 ({vm.g["rtc_spd"]})')
    for _ in range(20):
        vm.clicked = {R.K_DNA}; frames(vm, run, 1)
    lo = vm.g['rtc_spd']
    for _ in range(30):
        vm.clicked = {R.K_UPA}; frames(vm, run, 1)
    hi = vm.g['rtc_spd']; vm.clicked = {R.K_HOME}; frames(vm, run, 1)
    check((lo, hi, vm.g['rtc_spd']) == (R.SPD_LO, R.SPD_HI, R.SPD0), f'속도 한계 {lo}~{hi}%, Home: 처음 속도')
    # 화면 표식(카메라를 처음 자리·방향으로)
    vm.g.update(rtc_px=0, rtc_py=0, rtc_pz=1170, rtc_yaw=0, rtc_pitch=R.PITCH0); frames(vm, run, 1)
    check([round(x, 2) for x in vm.cam.o] == [0.0, 0.0, 11.7], f'카메라 처음 자리 {vm.cam.o}')
    vm.listen = {2, 4}; vm.morder = {(1, 2): R.ORD_HOLD, (1, 4): 1}; vm.opos = {(1, 2): (2.0, 20.0, 5.0)}
    vm.g['rtc_mkf'] = -1; frames(vm, run, 1)
    ol = {k: vm.ovl[vm.g[f'rtc_ol{k}']] for k in range(9)}; om = {k: vm.ovl[vm.g[f'rtc_om{k}']] for k in range(9)}
    near = lambda a, b: a is not None and abs(a[0] - b[0]) <= 1 and abs(a[1] - b[1]) <= 1  # noqa: E731
    check(ol[2].get('text') == '3 C2 (1)' and ol[2].get('display') == 1 and near(ol[2].get('pos'), scr(vm.body[20].o, R.LABEL_Z / 100)),
          f'이름표: 대형 2 "번호 이름 (인원)" 평균 위치 위 ({ol[2].get("text")}, {ol[2].get("pos")})')
    check(ol[2].get('overlay_set_color') == R.SEL_INK and ol[4].get('overlay_set_color') == R.SEL_INK and ol[5].get('overlay_set_color') == R.HINT_INK,
          '고른 대형 이름표는 초록, 나머지는 흰색')
    check(ol[0].get('display') == 0 and ol[7].get('display') == 0, '숨긴 몸·대역·적·말은 세지 않는다(대형 0·7 이름표 없음)')
    check(ol[5].get('text') == '6 C5 (1)' and ol[5].get('display') == 0, '카메라 뒤 대형 5: 세지만 숨긴다')
    check(ol[6].get('display') == 1 and ol[6]['pos'][1] >= R.MK_NY,
          f"좌하단 알림 위로 대형 이름표 이동 {ol[6].get('pos')}")
    gz = vm.ground(2.0, 20.0) + R.ORDER_Z / 100
    check(om[2].get('text') == '[3]' and om[2].get('display') == 1 and near(om[2].get('pos'), scr((2.0, 20.0, gz))) and om[4].get('display') == 0,
          f'명령 위치 표식: 고수 명령인 대형 2만 지면 위 [3] ({om[2].get("pos")})')
    vm.morder[(1, 4)] = R.ORD_STAND; vm.opos[(1, 4)] = (2.0, 20.0, 5.0); frames(vm, run, 1)
    check(om[4].get('display') == 0, '제자리 정지라도 붙잡지 않은 대형 4는 표식 없음')
    vm.g['rtc_bh'] = 1 << 4; frames(vm, run, 1)
    check(om[4].get('display') == 1 and om[4].get('text') == '[5]', '붙잡은 대형 4(제자리 정지)는 표식 [5]')
    at4 = list(vm.body[20].o); vm.opos[(1, 4)] = (at4[0], at4[1], 0.0)
    frames(vm, run, 1); far = om[4].get('display'), om[4].get('pos')
    check(far[0] == int(not (abs(far[1][0] - ol[2]['pos'][0]) < R.ORD_NEAR[0] and abs(far[1][1] - ol[2]['pos'][1]) < R.ORD_NEAR[1])), f'다른 대형의 이름표 위에 오는 [번호]는 숨긴다 {far} {ol[2]["pos"]}')
    vm.g['rtc_bh'] = 0; vm.morder[(1, 4)] = 1; frames(vm, run, 1)
    vm.body[20].o = [-1.0, 15.0, 0.0]; frames(vm, run, 1)
    check(near(ol[2].get('pos'), scr((-3.0, 15.0, 0.0), R.LABEL_Z / 100)), '평균 위치는 몇 프레임마다 다시 센다(바로는 그대로)')
    frames(vm, run, MK_EVERY)
    check(near(ol[2].get('pos'), scr((-1.0, 15.0, 0.0), R.LABEL_Z / 100)), f'{MK_EVERY} 프레임 안에 새 평균 위치')
    put(26, (-2.0, 17.0, 0.0), div=2); frames(vm, run, MK_EVERY)
    check(ol[2].get('text') == '3 C2 (2)' and near(ol[2].get('pos'), scr((-1.5, 16.0, 0.0), R.LABEL_Z / 100)), f'둘이면 인원 2, 평균 위치 ({ol[2].get("text")})')
    vm.g['rtc_vm2'] = 1; vm.g['rtc_vm4'] = 2; frames(vm, run, MK_EVERY)
    check(ol[2].get('text') == '3 C2 (2) (수동 사격)' and ol[4].get('text') == '5 C4 (1) (자동 사격)', '이름표에 일제 사격 방식')
    vm.g['rtc_vm2'] = vm.g['rtc_vm4'] = 0
    vm.files = {Q['cfg']: {Q['k_nomark']: 1}}; vm.exec(trig[0][1]); vm.g['rtc_cam'] = 0; vm.exec(cam[-60.0]); frames(vm, run, MK_EVERY + 1)
    check(vm.g['rtc_mark'] == 0 and all(vm.ovl[vm.g[f'rtc_{p}{k}']].get('display') == 0 for k in range(9) for p in ('ol', 'om')), '표식을 끄면 아무것도 보이지 않는다')
    vm.files = {}
    # 일제 사격
    vm.orders = []; vm.msgs = []; vm.listen = {2, 4}; vm.clicked = {R.K_N}; vm.run_script('rtc_volley_keys'); vm.clicked = set()
    check(vm.orders == [('order', 1, 2, 12), ('order', 1, 4, 12)] and (vm.g['rtc_vm2'], vm.g['rtc_vm4']) == (1, 1) and vm.msgs == [Q['v_man']],
          f'N: 고른 대형 수동 일제 사격(사격 중지) {vm.orders}')
    vm.orders = []; vm.msgs = []; vm.clicked = {R.K_N}; vm.run_script('rtc_volley_keys'); vm.clicked = set()
    check(vm.orders == [('order', 1, 2, 13), ('order', 1, 4, 13)] and (vm.g['rtc_vm2'], vm.g['rtc_vm4']) == (0, 0) and vm.msgs == [Q['v_off']], 'N 다시: 끔(자유 사격)')
    vm.listen = {2}; vm.g['rtc_vm4'] = 1
    vm.listen = {2, 4}; vm.orders = []; vm.clicked = {R.K_N}; vm.run_script('rtc_volley_keys'); vm.clicked = set()
    check((vm.g['rtc_vm2'], vm.g['rtc_vm4']) == (1, 1), '고른 대형 중 하나라도 수동이 아니면 모두 수동으로')
    vm.listen = {2}; vm.orders = []; vm.msgs = []; vm.time = 5000; vm.g['rtc_vtl'] = 5000
    vm.clicked = {R.K_M}; vm.run_script('rtc_volley_keys'); vm.clicked = set()
    check(vm.orders == [('order', 1, 2, 13)] and vm.g['rtc_vf2'] == 1 and vm.g['rtc_vt2'] == R.FIRE_MS and vm.msgs == [Q['v_fire']], 'M: 고른 대형 발사(자유 사격)')
    tl = []
    for _ in range(40):
        vm.time += 100; vm.orders = []; vm.exec(trig[7][1]); tl += [(vm.time - 5000, o[3]) for o in vm.orders if o[2] == 2]
    check(tl == [(R.FIRE_MS, 12)] and vm.g['rtc_vm2'] == 1, f'발사 {R.FIRE_MS / 1000}초 뒤 다시 사격 중지, 그 뒤 그대로 {tl}')
    vm.time += 5000; vm.orders = []; vm.exec(trig[7][1]); vm.time += 100; vm.exec(trig[7][1])
    check(vm.orders == [], '프레임 사이가 길어도(200 ms로 자름) 수동은 다시 쏘지 않는다')
    vm.listen = {1}; vm.g['rtc_vm1'] = 0; vm.orders = []; vm.clicked = {R.K_M}; vm.run_script('rtc_volley_keys'); vm.clicked = set()
    check(vm.g['rtc_vm1'] == 1 and vm.orders == [('order', 1, 1, 13)], '일제 사격이 꺼진 대형에 발사: 수동으로 바꾸고 쏜다')
    vm.listen = {3}; vm.orders = []; vm.msgs = []; vm.clicked = {R.K_COMMA}; vm.run_script('rtc_volley_keys'); vm.clicked = set()
    check(vm.g['rtc_vm3'] == 2 and vm.orders == [('order', 1, 3, 13)] and vm.msgs == [Q['v_auto']], '쉼표: 자동 일제 사격, 켜면 바로 쏜다')
    t0 = vm.time; tl = []
    for _ in range(140):
        vm.time += 100; vm.orders = []; vm.exec(trig[7][1]); tl += [(vm.time - t0, o[3]) for o in vm.orders if o[2] == 3]
    a, b = R.FIRE_MS, R.FIRE_MS + R.AUTO_HOLD
    check(tl == [(a, 12), (b, 13), (b + a, 12), (2 * b, 13)], f'자동: {a / 1000}초 쏘고 {R.AUTO_HOLD / 1000}초 멈추기를 되풀이 {tl}')
    vm.orders = []; vm.clicked = {R.K_COMMA}; vm.run_script('rtc_volley_keys'); vm.clicked = set()
    check(vm.g['rtc_vm3'] == 0 and vm.orders == [('order', 1, 3, 13)], '쉼표 다시: 자동 끔(자유 사격)')
    vm.listen = set(); vm.orders = []; vm.msgs = []
    for k in (R.K_N, R.K_M, R.K_COMMA):
        vm.clicked = {k}; vm.run_script('rtc_volley_keys'); vm.clicked = set()
    check(vm.orders == [] and vm.msgs == [Q['v_none']] * 3, '고른 대형이 없으면 명령 없이 알림')
    # 전투 트리거: 전장 지휘가 켜진 전투에서, 자유 카메라 밖이면 여기서 키를 읽는다(안에서는 화면이 읽어 두 번 듣지 않는다)
    tr = trig[7]; vm.listen = {5}; vm.g['rtc_vm5'] = 0
    vm.g['rtc_on'] = 0; vm.clicked = {R.K_N}; ok = fire(vm, tr); check(not ok and vm.g['rtc_vm5'] == 0, '전장 지휘를 끈 설정이면 일제 사격 없음')
    vm.g['rtc_on'] = 1; vm.g['rtc_cam'] = 1; fire(vm, tr); check(vm.g['rtc_vm5'] == 0, '자유 카메라 중에는 전투 트리거가 키를 읽지 않는다')
    vm.g['rtc_cam'] = 0; fire(vm, tr); check(vm.g['rtc_vm5'] == 1, '자유 카메라 밖: 전투 트리거가 N을 읽는다')
    vm.g['rtc_cam'] = 1; vm.g['rtc_t0'] = 9; vm.clicked = {R.K_N}; vm.exec(run); vm.clicked = set(); check(vm.g['rtc_vm5'] == 0, '자유 카메라 안: 화면이 N을 읽는다')
    # 플레이어 에이전트가 아직 없는 프레임: 전장 지휘 스크립트가 실패해 부른 트리거를 끊지 않는다
    v3 = fresh(mod, trig); v3.player = -1; v3.g.update(rtc_on=1, rtc_cam=0, rtc_ofrm=3); fire(v3, trig[7])
    ofrm = v3.g['rtc_ofrm']; v3.calls = []; v3.run_script('rtc_form_btn', R.ORD_ROW1)
    check(ofrm == 2 and v3.calls == [], f'플레이어 에이전트가 없어도 트리거 뒤 줄이 돈다 (rtc_ofrm {ofrm}, 원본 스크립트 {v3.calls})')
    # 고른 대형이 없으면 클릭·돌격·정지·대형 버튼이 한 줄만 알리고 명령하지 않는다
    def field(listen):
        v = fresh(mod, trig, cam); q = Pos(); q.o = [3.0, 5.0, 0.0]; v.body[20] = q; v.teams[20] = 1; v.div[20] = 5
        v.listen = set(listen); v.ray = ((10.0, 20.0, 30.0), (0.0, 0.0, -1.0)); v.msgs = []; v.calls = []; v.orders = []; v.loud = []; return v
    gave = lambda v: [c for c in v.calls if c[0].startswith('team_give')]  # noqa: E731
    v = field(()); lclick(v, run); check(v.msgs == [Q['v_none']] and v.orders == [], f'고른 대형 없음: 클릭 {v.msgs}')
    v = field(()); v.clicked = {R.K_V}; frames(v, run, 1); v.clicked = {R.K_B}; frames(v, run, 1)
    check(v.msgs == [Q['v_none']] * 2 and not gave(v), f'고른 대형 없음: 돌격·정지 키 {v.msgs} {gave(v)}')
    v = field(()); open_form(v, run); v.mouse = btn_at(2); lclick(v, run); check(v.msgs == [Q['v_none']] and not gave(v), f'고른 대형 없음: 대형 버튼 {v.msgs} {gave(v)}')
    v = field({6}); lclick(v, run, drag=((600, 375), ((0.0, 30.0, 30.0), (0.0, 0.0, -1.0)))); check(v.msgs == [], f'고른 대형에 병사가 없으면 끌기 이동 알림 없음 {v.msgs}')
    # 전장 지휘가 내는 명령은 엔진 알림을 끈 채 낸다
    v = field({5})
    for k in (R.K_N, R.K_M, R.K_COMMA):
        v.clicked = {k}; frames(v, run, 1)
    v.g['rtc_cam'] = 0
    for _ in range(40):
        v.time += 200; fire(v, trig[7])
    v.g['rtc_cam'] = 1; lclick(v, run)
    check(len(v.orders) >= 3 and v.loud == [], f'일제 사격 키·자동 일제 사격·클릭 이동은 엔진 알림 없이 명령한다 (명령 {len(v.orders)}, 알림이 켜진 채 {len(v.loud)})')
    check(v.show == 1, f'알림 끄기는 스크립트가 끝나면 풀려 있다 ({v.show})')
    # 2026-12-12: 이름표끼리 겹치면 위로 비키고, [번호]가 제 이름표와 겹치면 숨긴다
    v = fresh(mod, trig, cam); c = v.cam; f = c.axis(1); t = -c.o[2] / f[2]; p = [c.o[k] + f[k] * t for k in range(3)]      # 화면 가운데에 비치는 지면 점
    ol, om = (lambda k, pre=pre: v.ovl[v.g[f'rtc_{pre}{k}']] for pre in ('ol', 'om'))
    def soldier(i, xy, div):
        q = Pos(); q.o = [xy[0], xy[1], 0.0]; v.body[i] = q; v.teams[i] = 1; v.div[i] = div
    def draw():
        v.g['rtc_mkf'] = -1; v.run_script('rtc_count', 1); v.run_script('rtc_marks', 1)
    for i, k in ((30, 5), (31, 6), (32, 7)):
        soldier(i, p, k)
    draw(); up = [ol(k)['pos'][1] - ol(5)['pos'][1] for k in (5, 6, 7)]
    check(all(ol(k)['display'] == 1 for k in (5, 6, 7)) and len({ol(k)['pos'][0] for k in (5, 6, 7)}) == 1 and up == [0, 22, 44], f'이름표끼리 겹치면 위로 비킨다 {up}')
    soldier(31, (p[0] - 10.0, p[1]), 6); draw()      # 오른쪽은 부대 카드 자리라 왼쪽으로 떼어 놓는다
    up = [ol(k)['pos'][1] - ol(5)['pos'][1] for k in (6, 7)]
    check(up == [0, 22], f'떨어진 이름표는 그대로 {up}')
    v.morder[(1, 5)] = R.ORD_HOLD; v.opos[(1, 5)] = tuple(p); v.ground = lambda x, y: (R.LABEL_Z - R.ORDER_Z) / 100; draw(); hid = om(5)['display']
    v.opos[(1, 5)] = (p[0] - 10.0, p[1], 0.0); draw(); check(om(5)['display'] == 0, '다른 대형의 이름표와 겹치는 명령 표식도 숨긴다')
    v.ground = lambda x, y: 0.0; v.opos[(1, 5)] = (p[0] + 7.0, p[1], 0.0); draw()
    check((hid, om(5)['display']) == (0, 1), f'제 이름표와 겹치는 명령 표식은 숨기고 떨어지면 보인다 ({hid}, {om(5)["display"]})')
    v.morder.clear(); v.body.pop(32); got = {}
    for k in range(3000):
        d = 50.0 + 0.05 * k; y = round(screen(v.cam, [0.0, d, R.LABEL_Z / 100])[1] * 1000)
        if y in (R.MK_Y1 - 23, R.MK_Y1 - 22) and y not in got:
            soldier(30, (0.0, d), 5); soldier(31, (0.0, d), 6); draw(); got[y] = (ol(6)['display'], ol(6)['pos'][1])
    check(got.get(R.MK_Y1 - 23) == (1, R.MK_Y1 - 1) and got.get(R.MK_Y1 - 22, (1,))[0] == 0, f'올린 자리가 표식 구역 위 끝이면 숨긴다 {got}')



def dec07_tests(mod, out, cam, run, trig, st):
    """2026-12-07: 대형 버튼과 원본 대형 명령(줄 수·밀집·산개), 정지 덮기 예외, 배치 중 다시 세우기, 왼쪽 끌기 방향과 화살표, 버튼 구역, 작은 지도, 문구 자리."""
    print('3c 대형·끌기·작은 지도')
    Q = R.Q; order_tr, fix = trig[11], trig[6]
    check(R.TRIGGERS[11][0][0] == R.ORDER_TRIGGER == '-71.000000', '트리거 머리: 명령을 냈을 때(-71)')
    vm = VM(mod); vm.files = {}; vm.time = 1000; vm.g['deathcam_on'] = 0
    def put(i, xy, team=1, div=0):
        q = Pos(); q.o = [xy[0], xy[1], 0.0]; vm.body[i] = q; vm.teams[i] = team; vm.div[i] = div
    def scene():
        vm.body = {vm.player: Pos()}; vm.teams = {}; vm.div = {}; vm.horses = {}; vm.scripted = {}
        for i, xy in ((30, (1, 2)), (31, (2, 2)), (32, (3, 2))):
            put(i, xy, div=0)
        put(33, (0, -3), div=2); put(34, (1, -3), div=2)
        put(40, (5, 40), team=2, div=0)
        for i in range(22):
            put(60 + i, (-5, i), div=3)
    def where(ids):
        return {i: [round(c, 2) for c in vm.body[i].o[:2]] for i in ids}
    def btn(q):
        open_form(vm, run); k = [b[0] for b in R.FORM_BTNS].index(q); m, ray = vm.mouse, vm.ray; vm.mouse, vm.ray = btn_at(k), down(-20.0, -20.0); lclick(vm, run); vm.mouse, vm.ray = m, ray; vm.g['rtc_ofrm'] = 3
    def down(x, y):
        return ((x, y, 30.0), (0.0, 0.0, -1.0))
    # 시작 트리거: 줄 수·간격·배치함을 비운다
    vm.g.update({f'rtc_{p}{k}': 7 for k in range(9) for p in ('rw', 'sl', 'pk')}); vm.g.update(rtc_ldn=2, rtc_nofix=5, rtc_ofrm=2, rtc_mini=1, rtc_fl=7); vm.exec(trig[0][1])
    check(all(vm.g[f'rtc_{p}{k}'] == 0 for k in range(9) for p in ('rw', 'sl', 'pk')) and [vm.g[v] for v in ('rtc_ldn', 'rtc_nofix', 'rtc_ofrm', 'rtc_mini', 'rtc_fl')] == [0] * 4 + [UN.FL_CARD + R.FO.FL_NEW],
          '시작 트리거: 대형마다 줄 수·간격·배치함, 왼쪽 버튼·덮기 예외·버튼 막기·작은 지도·깃발 묶음을 비운다(부대 카드 비트는 설정대로, 저장 편성의 배정할 것 비트는 켬)')
    # 화면 열기: 네 분류, 화살표(숨김), 작은 지도 만들기, 매 프레임 다시 그리기
    scene(); vm.g.update(rtc_on=1, rtc_dep=2, rtc_cam=1, rtc_dx=0, rtc_dy=0, rtc_dr=5000, rtc_px=1000, rtc_py=0, rtc_pz=3000, rtc_yaw=0, rtc_pitch=-4500,
                         g_option_formations=0, rtc_dyw0=0)
    vm.exec(cam[-60.0])
    bto = lambda m, i, j: m.ovl[m.g['rtc_bt0'] + UN.BTN_OV * i + j]  # noqa: E731
    check(all(bto(vm, i, 1)['display'] == 0 for i in range(7)) and
          [vm.ovl[vm.g['rtc_bt0'] + R.OD.TAB0 + R.OD.TAB_SIZE*i + 1]['text'] for i in range(4)]
          == [f'F{i}    {name}' for i, name in enumerate(R.OD.TABS, 1)], '처음에는 네 분류만 표시')
    check(not any(o['kind'] == 'create_game_button_overlay' for i, o in vm.ovl.items() if i != vm.g['rtc_ui_go']), '게임 버튼은 전투 시작 하나뿐')
    aw = [vm.ovl[vm.g['rtc_aw0'] + i] for i in range(R.ARROW_N)] + [vm.ovl[vm.g['rtc_aw0'] + R.ARROW_N]]
    check(all(o['kind'] == 'create_mesh_overlay' and o.get('display') == 0 and o.get('overlay_set_color') == R.SEL_INK for o in aw), f'끌기 화살표 {len(aw)}개는 숨긴 채 만든다')
    check(vm.mini == [(0,)], f'화면을 열면 작은 지도를 만든다 {vm.mini}')
    vm.mini = []; frames(vm, run, 2); check(vm.mini == [(1,), (1,)], '매 프레임 작은 지도를 다시 그린다')
    check(R.BTN_RECT == (246, 10, 754, 48) and R.BTN_RECT[3] < R.SEL_Y and R.SEL_Y + 20 <= R.MK_Y0 and R.BTN_RECT[1] > R.EDGE, f'버튼 줄 {R.BTN_RECT}: 고른 대형 줄 아래, 화면 끝 이동 구역 밖')
    # 배치 중 클릭(그냥 클릭 = 카메라 방향 0도)으로 대형 3 배치 → 버튼으로 줄 수·간격
    vm.listen = {3}; vm.msgs = []; vm.ray = down(10.0, 20.0); vm.mouse = (500, 375); lclick(vm, run)
    d3 = list(range(60, 82))
    check(where(d3) == layout([d3], 10.0, 20.0, 0.0) and vm.msgs == [Q['dep_moved']], '배치 중 그냥 클릭: 카메라 방향(0도)으로 줄 세움')
    vm.calls = []; vm.msgs = []; vm.orders = []; btn('b3')
    check(vm.g['rtc_rw3'] == 3 and where(d3) == layout([d3], 10.0, 20.0, 0.0, rows=[3]) and ('team_give_order_from_order_panel', vm.player, R.ORD_ROW1 + 2) in vm.calls
          and vm.msgs == [Q['f_rows']] and vm.mregs.get(1) == 3 and vm.g['rtc_ofrm'] == 3 and vm.g['g_formation_group3_selected'] == 1,
          f'[3열]: 원본 명령(24)을 내리고, 배치 중이면 그 자리에서 3열로 다시 세움(한 줄 {-(-22 // 3)}명), 알림')
    check(('pos', 1, 3, (10.0, 20.0, 0.0)) in vm.orders and abs(math.degrees(math.atan2(-vm.P(3).axis(1)[0], vm.P(3).axis(1)[1]))) < 0.1,
          '다시 세운 대형에 그 가운데·방향으로 고수 명령')
    btn('b_spread'); check(vm.g['rtc_sl3'] == 1 and where(d3) == layout([d3], 10.0, 20.0, 0.0, rows=[3], sl=[1]) and vm.msgs[-1] == Q['f_spread'], '[산개]: 간격 한 단계 넓혀 다시 세움')
    for _ in range(5):
        btn('b_closer')
    check(vm.g['rtc_sl3'] == R.SL_LO and where(d3) == layout([d3], 10.0, 20.0, 0.0, rows=[3], sl=[R.SL_LO]), f'[밀집] 여러 번: 간격 단계 {R.SL_LO}에서 멈춤')
    for _ in range(6):
        btn('b_spread')
    check(vm.g['rtc_sl3'] == R.SL_HI, f'[산개] 여러 번: 간격 단계 {R.SL_HI}에서 멈춤')
    vm.calls = []
    btn('b4')
    check(vm.g['rtc_rw3'] == 4 and where(d3) == layout([d3], 10.0, 20.0, 0.0, rows=[4], sl=[R.SL_HI])
          and vm.calls.count(('team_give_order_from_order_panel', vm.player, R.ORD_ROW1 + 3)) == 1,
          '[4열]: 배치 중 22명 재정렬과 한 번 호출')
    btn('b1'); check(vm.g['rtc_rw3'] == 1 and where(d3) == layout([d3], 10.0, 20.0, 0.0, rows=[1], sl=[R.SL_HI]), '[1열]: 22명 한 줄')
    # 배치한 적 없는 대형: 지금 평균 자리에 배치 기본 방향으로
    vm.listen = {0}; vm.g['rtc_dyw0'] = 9000; btn('b2')
    check(where([30, 31, 32]) == layout([[30, 31, 32]], 2.0, 2.0, 90.0, rows=[2]) and vm.g['rtc_pk0'] == 1 and vm.g['rtc_cw0'] == 9000,
          '배치한 적 없는 대형의 [2열]: 지금 평균 자리에 배치 기본 방향(플레이어가 보던 쪽)으로 2열')
    check(where([33, 34]) == {33: [0.0, -3.0], 34: [1.0, -3.0]} and vm.body[40].o[:2] == [5.0, 40.0], '고르지 않은 대형과 적은 그대로')
    # 원본 대형 명령(F2 하위 메뉴): 명령 트리거가 줄 수를 바꾸고 다시 세운다. 버튼이 막 낸 명령은 다시 받지 않는다
    vm.listen = {3}; vm.g['rtc_ofrm'] = 0; vm.tp = (R.ORD_ROW1 + 4, vm.player); fire(vm, order_tr)
    check(vm.g['rtc_rw3'] == 5 and where(d3) == layout([d3], 10.0, 20.0, 0.0, rows=[5], sl=[R.SL_HI]), '원본 5열 횡대 명령(26): 줄 수 5, 배치 중이면 다시 세움')
    vm.g['rtc_ofrm'] = 2; vm.tp = (R.ORD_ROW1, vm.player); fire(vm, order_tr); check(vm.g['rtc_rw3'] == 5, '버튼이 막 낸 명령(rtc_ofrm > 0)은 명령 트리거가 다시 받지 않는다')
    vm.g['rtc_ofrm'] = 2; vm.exec(trig[7][1]); vm.exec(trig[7][1]); check(vm.g['rtc_ofrm'] == 0, '버튼 막기는 프레임마다 줄어든다')
    vm.tp = (R.ORD_CHARGE, vm.player); fire(vm, order_tr); check(vm.g['rtc_rw3'] == 5 and vm.g['rtc_sl3'] == R.SL_HI, '대형 명령이 아니면 줄 수·간격 그대로')
    vm.g['rtc_on'] = 0; check(not vm.block(order_tr[0], 0, len(order_tr[0]), {}, []), '전장 지휘를 끈 설정이면 명령 트리거 없음')
    vm.g['rtc_on'] = 1
    # 정지 덮기 예외: 자유 카메라 중 대형·사격 명령이면 덮지 않고, 이동 명령이면 그대로 덮는다
    def fixrun(order):
        vm.calls = []; vm.g.update(rtc_fix=0, rtc_nofix=0, rtc_ofrm=0); vm.clicked = {R.K_FN[1]}; fire(vm, fix); vm.clicked = {R.K_FN[2]}; fire(vm, fix); vm.clicked = set()
        vm.tp = (order, vm.player); fire(vm, order_tr)
        for _ in range(R.ORDER_FIX + 3):
            fire(vm, fix)
        return [c for c in vm.calls if c[0] == 'team_give_order_from_order_panel']
    for o in (R.ORD_ROW1 + 2, R.ORD_CLOSER, R.ORD_SPREAD, R.ORD_HOLD_FIRE, 3):
        check(fixrun(o) == [], f'자유 카메라 중 원본 명령 {o}: 정지로 덮지 않는다')
    for o in (0, 1, 5, R.ORD_CHARGE):
        check(len(fixrun(o)) == 2, f'자유 카메라 중 원본 명령 {o}(이동): 그대로 정지로 덮는다')
    check(vm.g['rtc_nofix'] == 0, '덮기 예외는 프레임마다 줄어 끝난다')
    # 2026-12-12: 덮기는 덮어야 할 원본 이동 명령이 실제로 왔을 때만(F2 메뉴를 열기만 한 것은 아님)
    def menu(key, order=None):
        vm.calls = []; vm.g.update(rtc_cam=1, rtc_fix=0, rtc_nofix=0, rtc_ofrm=0, rtc_fl=0, rtc_bh=0b10); vm.listen = {1}
        vm.body[900] = Pos(); vm.aslot[(900, R.SLOT_TK)] = 2
        vm.clicked = {key}; fire(vm, fix); vm.clicked = set()
        if order is not None:
            vm.tp = (order, vm.player); fire(vm, order_tr)
        for _ in range(R.ORDER_FIX + 2):
            fire(vm, fix)
        return sum(c[0] == 'team_give_order_from_order_panel' for c in vm.calls), vm.g['rtc_bh']
    got = menu(R.K_FN[1]); check(got == (0, 0b10), f'F2만 누르면 덮지 않고 줄도 그대로 (정지 명령 {got[0]}, rtc_bh {got[1]})')
    got = menu(R.K_FN[0], 0); check(got == (2, 0), f'F1 뒤 고수 명령이 오면 덮는다 (정지 명령 {got[0]}, rtc_bh {got[1]})')
    vm.g.update(rtc_fl=0, rtc_ofrm=3); vm.tp = (0, vm.player); fire(vm, order_tr); a = vm.g['rtc_fl'] & 4
    vm.g.update(rtc_ofrm=0); fire(vm, order_tr); b = vm.g['rtc_fl'] & 4
    check((a, b) == (0, 4), f'스스로 낸 명령(rtc_ofrm > 0)은 깃발을 세우지 않는다(원본 명령은 세운다) {(a, b)}')
    vm.g.update(rtc_fl=5, rtc_fix=0); fire(vm, fix); check(vm.g['rtc_fl'] == 1, f'키가 없는 프레임에 깃발이 지워진다 ({vm.g["rtc_fl"]})')
    vm.g.update(rtc_fl=0, rtc_bh=0); vm.body.pop(900); vm.aslot.pop((900, R.SLOT_TK))
    vm.mouse = (500, 375); vm.orders = []; lclick(vm, run)
    check(not vm.orders and not vm.aslot.get((vm.player, R.OD.S_GROUP)), '펼친 명령 바깥 첫 클릭은 닫기만 한다')
    # 왼쪽 끌기(배치 중): 누른 곳이 가운데, 끈 방향이 앞, 끄는 동안 화살표
    vm.listen = {2}; vm.msgs = []; vm.ray = down(10.0, 20.0); vm.mouse = (500, 375)
    vm.clicked = {R.K_LMB}; vm.down = {R.K_LMB}; frames(vm, run, 1)
    check(vm.g['rtc_ldn'] == 1 and (vm.g['rtc_lgx'], vm.g['rtc_lgy']) == (1000, 2000) and vm.msgs == [], '누름: 지면을 기억하고 아직 아무것도 하지 않는다')
    vm.mouse, vm.ray = (600, 375), down(0.0, 30.0); frames(vm, run, 1)
    head = vm.ovl[vm.g['rtc_aw0'] + R.ARROW_N]; dots = [vm.ovl[vm.g['rtc_aw0'] + i].get('display') for i in range(R.ARROW_N)]
    check(vm.g['rtc_ldn'] == 2 and vm.g['rtc_lok'] == 1 and vm.g['rtc_lyw'] == 4500 and head.get('display') == 1 and dots.count(1) >= R.ARROW_N - 1,
          f'끌기: 방향 45도(누른 곳 → 마우스 아래 지면), 화살표 점 {dots.count(1)}개와 머리')
    sx = screen(vm.cam, [10.0, 20.0, R.ORDER_Z / 100]); ex = screen(vm.cam, [0.0, 30.0, R.ORDER_Z / 100])
    want = round(math.degrees(math.atan2(-(ex[0] - sx[0]), ex[1] - sx[1])))
    check(abs(head.get('rot', 999) - want) <= 1, f'화살표 머리는 화면에서 끈 쪽을 본다 ({head.get("rot")}도, 예상 {want}도)')
    vm.down = set(); frames(vm, run, 1)
    check(where([33, 34]) == layout([[33, 34]], 10.0, 20.0, 45.0) and vm.msgs == [Q['dep_moved']] and vm.g['rtc_ldn'] == 0
          and all(vm.ovl[vm.g['rtc_aw0'] + i].get('display') == 0 for i in range(R.ARROW_N)) and vm.ovl[vm.g['rtc_aw0'] + R.ARROW_N].get('display') == 0
          and vm.g['rtc_cw2'] == 4500, '뗌: 누른 곳을 가운데로, 끈 방향(45도)을 앞으로 줄 세우고 화살표를 숨긴다')
    # 조금만 끌면(지면 1 m 안) 그냥 클릭
    vm.listen = {2}; vm.mouse, vm.ray = (500, 375), down(10.0, 20.0); lclick(vm, run, drag=((520, 375), down(10.3, 20.3)))
    check(where([33, 34]) == layout([[33, 34]], 10.0, 20.0, 0.0), '지면에서 1 m 안만 끌면 그냥 클릭(카메라 방향)')
    # 버튼 구역·작은 지도 위 클릭은 지면 클릭이 아니다
    vm.msgs = []; vm.orders = []; vm.mouse = (374, R.BTN_Y + 10); vm.ray = down(-20.0, -20.0); lclick(vm, run)
    check(vm.msgs == [] and vm.orders == [] and where([33, 34]) == layout([[33, 34]], 10.0, 20.0, 0.0), '대형 버튼 사이 클릭: 지면 클릭 없음')
    vm.g.update(rtc_mini=1, g_battle_map_width=200, g_battle_map_height=150); vm.mouse = (900, 700); lclick(vm, run)
    check(vm.msgs == [] and vm.orders == [], '작은 지도 위 클릭: 지면 클릭 없음')
    for xy, want in (((900, 700), 3), ((760, 700), 0), ((374, 20), 2), ((300, 46), 2), ((250, 14), 20), ((371, 44), 20), ((372, 20), 2), ((376, 20), 21), (tab_at(3), 22), (tab_at(4), 23), ((760, 20), 0), ((500, 623), 1), ((500, 375), 0),
                     ((440, 606), 1), ((558, 640), 1),                                                        # 전투 시작 버튼의 보이는 면 안
                     ((439, 623), 0), ((559, 623), 0), ((500, 605), 0), ((500, 641), 0), ((400, 583), 0), ((500, 663), 0), ((610, 668), 0)):      # 버튼 옆 지면·안내 줄
        vm.run_script('rtc_ui_zone', *xy); check(vm.regs[0] == want, f'버튼 구역 {xy} → {want}')
    vm.g['rtc_dep'] = 3; vm.run_script('rtc_ui_zone', 500, 623); check(vm.regs[0] == 0, '배치가 끝나면 전투 시작 버튼 구역 없음')
    vm.g['rtc_mini'] = 0; vm.run_script('rtc_ui_zone', 900, 700); check(vm.regs[0] == 0, '작은 지도를 그리지 않으면 지도 구역 없음')
    # 전투 중 끌기(2026-12-07 사용자 결정 '다음 명령까지 그대로'): 옮기지 않고 배치와 같은 줄 자리를 공격하는 지정 목적지로 주고, 대형마다 줄 가운데에 고수,
    # 붙잡음 표시, 그 대형의 PoP 대형을 끈다(PoP가 5초마다 적 쪽으로 다시 세우지 않게)
    scene(); vm.g.update(rtc_dep=3, rtc_bh=0, g_option_formations=1, g_disciplined_faction=1, infantry_formation_type=1, archer_formation_type=1, cavalry_formation_type=4)
    vm.g.update({f'rtc_{p}{k}': 0 for k in range(9) for p in ('rw', 'sl', 'pk')}); vm.listen = {0, 2}; vm.orders = []; vm.calls = []; vm.msgs = []
    g0, g2 = [i for i in sorted(vm.body) if vm.div.get(i) == 0 and vm.teams.get(i) == 1], [33, 34]
    before = where(g0 + g2)
    vm.mouse, vm.ray = (500, 375), down(10.0, 20.0); lclick(vm, run, drag=((600, 375), down(0.0, 30.0)))
    lay = layout([g0, g2], 10.0, 20.0, 45.0)
    names = [c[0] for c in vm.calls]
    check(where(g0 + g2) == before and all(vm.scripted.get(i, (None, ''))[1] == 'attack' and list(vm.scripted[i][0][:2]) == lay[i] for i in g0 + g2)
          and vm.msgs == [Q['moved_dir']] and not any(n.startswith('form_') or n == 'point_y_toward_position' for n in names),
          f'전투 중 끌기: 옮기지 않고 앞 45도 줄 자리로 걸어가게(공격함), PoP 대형 짓기 없음 {names}')
    check(vm.g['rtc_bh'] == 0b101 and vm.g['infantry_formation_type'] == 0 and vm.g['cavalry_formation_type'] == 0 and vm.g['archer_formation_type'] == 1
          and ('order', 1, 0, R.ORD_STAND) in vm.orders and ('order', 1, 2, R.ORD_STAND) in vm.orders and ('order', 1, 0, R.ORD_HOLD) not in vm.orders
          and vm.g['rtc_pk0'] == 1 and vm.g['rtc_cw2'] == 4500,
          '전투 중 끌기: 대형 0·2를 붙잡음으로 표시, 그 대형의 PoP 대형만 끄고, 대형마다 줄 가운데에 제자리 정지(PoP 사수 AI가 보는 고수가 아님)')
    slot_ok = lambda ids, lay_: all(vm.aslot.get((i, R.SLOT_TK)) == vm.div[i] + 1 and abs(vm.aslot.get((i, R.SLOT_TX), 0) - lay_[i][0] * 100) <= 1  # noqa: E731
                                    and abs(vm.aslot.get((i, R.SLOT_TY), 0) - lay_[i][1] * 100) <= 1 for i in ids)
    check(slot_ok(g0 + g2, lay), '전투 중 끌기: 병사마다 슬롯에 붙잡은 대형 번호 + 1과 줄 자리(cm)')
    # 지키기(매 프레임): 고수이고 명령 위치가 줄 가운데면 그대로, 다른 자리·다른 이동 명령이면 그 대형만 풀어 준다
    watch = trig[12]
    check(R.TRIGGERS[12][1] == ['gt rtc_bh 0', '!eq rtc_dep 2'], '지키기 트리거: 붙잡은 대형이 있고 배치 중이 아닐 때')
    check(R.TRIGGERS[12][2] == ['call_script rtc_line_watch 0'], '지키기 트리거: 인자 0(명령·위치로 판단)')
    vm.morder[(1, 0)] = R.ORD_STAND; vm.morder[(1, 2)] = R.ORD_HOLD; vm.opos[(1, 0)] = (vm.g['rtc_cx0'] / 100, vm.g['rtc_cy0'] / 100, 0.0)
    vm.cleared = []; vm.run_script('rtc_line_watch', 0)
    check(vm.g['rtc_bh'] == 0b001 and set(vm.cleared) == set(g2) and all(vm.aslot.get((i, R.SLOT_TK)) == 0 for i in g2) and all(i in vm.scripted for i in g0),
          '지키기: 이동 명령이 아직 고수(제자리 정지가 아님)인 대형 2는 풀고 슬롯을 지운다')
    vm.g['rtc_bh'] = 0b101; vm.aslot.update({(i, R.SLOT_TK): 3 for i in g2})
    for i in g2:
        q = Pos(); q.o = [lay[i][0], lay[i][1], 0.0]; vm.scripted[i] = (tuple(q.o), 'attack', 1)
    for k in (0, 2):
        vm.morder[(1, k)] = R.ORD_STAND; vm.opos[(1, k)] = (vm.g[f'rtc_cx{k}'] / 100, vm.g[f'rtc_cy{k}'] / 100, 0.0)
    vm.cleared = []; vm.rethink = []; fire(vm, watch)
    check(vm.g['rtc_bh'] == 0b101 and vm.cleared == [] and all(i in vm.scripted for i in g0 + g2), '지키기: 제자리 정지·줄 가운데 그대로면 붙잡아 둔다')
    vm.opos[(1, 0)] = (vm.g['rtc_cx0'] / 100 + 0.8, vm.g['rtc_cy0'] / 100, 0.0); fire(vm, watch)
    check(vm.g['rtc_bh'] == 0b101 and vm.cleared == [], f'지키기: 명령 위치가 {R.BH_EPS} cm 안에서 흔들리면 그대로')
    # 다시 주기(KEEP_DT마다): PoP 사수 AI가 지정 목적지를 지워도 슬롯의 줄 자리를 다시 준다. 도주·PoP 도주 상태·다른 대형으로 옮긴 병사는 건너뛴다
    keep = trig[13]
    check(R.TRIGGERS[13][0][0] == R.KEEP_DT and R.TRIGGERS[13][1] == ['gt rtc_bh 0', '!eq rtc_dep 2'], f'다시 주기 트리거: {R.KEEP_DT}초마다, 붙잡은 대형이 있고 배치 중이 아닐 때')
    vm.scripted = {}; vm.routed = {31}; vm.aslot[(32, R.SLOT_ROUT)] = 1; vm.div[34] = 3; fire(vm, keep)
    check(set(vm.scripted) == {30, 33} and all(vm.scripted[i][1] == 'attack' and abs(vm.scripted[i][0][0] - lay[i][0]) <= 0.01 and abs(vm.scripted[i][0][1] - lay[i][1]) <= 0.01 for i in (30, 33)),
          f'다시 주기: 지워진 줄 자리를 공격하는 지정 목적지로 다시(도주·PoP 도주·대형 옮긴 병사는 빼고) {sorted(vm.scripted)}')
    vm.routed = set(); vm.aslot[(32, R.SLOT_ROUT)] = 0; vm.div[34] = 2; fire(vm, keep)
    check(set(vm.scripted) == set(g0 + g2), '다시 주기: 돌아오면 다시 준다')
    vm.g['rtc_dep'] = 2; check(not fire(vm, keep), '배치 중에는 다시 주기 없음'); vm.g['rtc_dep'] = 3
    # 제자리 정지 키·정지 덮기(같은 명령이라 위 검사로 알 수 없다): 인자 1이면 고른 대형 중 붙잡은 것만 바로 푼다
    vm.listen = {0}; vm.g['rtc_bh'] = 0b101; vm.cleared = []; vm.run_script('rtc_line_watch', 1)
    check(vm.g['rtc_bh'] == 0b100 and set(vm.cleared) == set(g0) and all(vm.aslot.get((i, R.SLOT_TK)) == 0 for i in g0), '정지 키: 고른 대형 0만 풀어 준다')
    vm.listen = {2}; vm.g['rtc_bh'] = 0b100; vm.cleared = []; vm.run_script('rtc_line_watch', 1); vm.g['rtc_bh'] = 0b100
    check(vm.g['rtc_bh'] == 0b100 and set(vm.cleared) == set(g2), '정지 키: 고른 대형 2 풀기(시험 뒤 다시 붙잡음)')
    for i in g0:
        vm.aslot[(i, R.SLOT_TK)] = 1; vm.scripted[i] = ((lay[i][0], lay[i][1], 0.0), 'attack', 1)
    for i in g2:
        vm.aslot[(i, R.SLOT_TK)] = 3; vm.scripted[i] = ((lay[i][0], lay[i][1], 0.0), 'attack', 1)
    vm.g['rtc_bh'] = 0b101; vm.cleared = []
    # 줄 수 바꾸기: 붙잡아 둔 대형은 전투 중에도 그 자리에서 다시 세운다
    vm.listen = {2}; vm.g['rtc_ofrm'] = 0; vm.tp = (R.ORD_ROW1 + 1, vm.player); fire(vm, order_tr)
    lay2 = layout([g2], vm.g['rtc_cx2'] / 100, vm.g['rtc_cy2'] / 100, 45.0, rows=[2])
    check(vm.g['rtc_rw2'] == 2 and all(abs(vm.scripted[i][0][0] - lay2[i][0]) < 0.02 and abs(vm.scripted[i][0][1] - lay2[i][1]) < 0.02 for i in g2) and where(g2) == {i: before[i] for i in g2},
          '전투 중 2열 명령: 붙잡아 둔 대형을 그 가운데·방향에서 2열 자리로 다시(옮기지 않고)')
    vm.opos[(1, 0)] = (vm.g['rtc_cx0'] / 100 + 5.0, vm.g['rtc_cy0'] / 100, 0.0); vm.cleared = []; fire(vm, watch)
    check(vm.g['rtc_bh'] == 0b100 and set(vm.cleared) == set(g0) and set(g0) <= set(vm.rethink) and not any(i in vm.scripted for i in g0) and all(i in vm.scripted for i in g2),
          '지키기: 대형 0의 명령 위치가 다른 자리로 옮겨지면(다른 명령) 대형 0만 풀어 준다')
    vm.morder[(1, 2)] = R.ORD_CHARGE; vm.cleared = []; fire(vm, watch)
    check(vm.g['rtc_bh'] == 0 and set(vm.cleared) == set(g2) and not fire(vm, watch), '지키기: 대형 2가 돌격(고수가 아님)하면 풀고, 붙잡은 대형이 없으면 트리거 없음')
    vm.g['rtc_bh'] = 1; vm.g['rtc_dep'] = 2; check(not fire(vm, watch), '배치 중에는 지키기 없음'); vm.g.update(rtc_bh=0, rtc_dep=3)
    vm.listen = {3}; vm.g['rtc_pk3'] = 1; vm.g['rtc_bh'] = 0; vm.g['rtc_ofrm'] = 0; vm.scripted = {}; vm.tp = (R.ORD_ROW1 + 2, vm.player); fire(vm, order_tr)
    check(vm.scripted == {} and vm.g['rtc_rw3'] == 3, '전투 중 줄 수 명령: 붙잡지 않은 대형은 줄 수만 기억하고 다시 세우지 않는다')
    vm.calls = []; vm.msgs = []; vm.mouse = (500, 375); vm.ray = down(10.0, 20.0); lclick(vm, run)
    names = [c[0] for c in vm.calls]
    check(vm.msgs == [Q['moved']] and 'point_y_toward_position' in names, '전투 중 그냥 클릭: 원본 지도 클릭과 같다(PoP 대형은 적 쪽)')
    # 표식은 버튼 구역에 두지 않는다
    vm.g.update(rtc_mini=0, rtc_dep=3); q = Pos(); q.o = [0.0, 0.0, 0.0]; vm.pos[R.P_PK] = q
    vm.cam = Pos(); vm.cam.o = [0.0, -10.0, 0.0]
    ov = vm.g['rtc_ol0']
    vm.pos[R.P_PK].o = [0.0, 0.0, (30 / 1000 - 0.375) * 20]; vm.run_script('rtc_mark_at', ov, R.W_LAB)
    check(vm.ovl[ov].get('display') == 0, '대형 버튼 줄 위 표식은 숨긴다')
    vm.pos[R.P_PK].o = [0.0, 0.0, 0.0]; vm.run_script('rtc_mark_at', ov, R.W_LAB); check(vm.ovl[ov].get('display') == 1, '화면 가운데 표식은 보인다')
    # 작은 지도가 있으면 위 안내를 왼쪽으로
    vm2 = VM(mod); vm2.files = {}; vm2.g.update(rtc_cam=1, rtc_dep=2, rtc_mini=1, rtc_dr=5000); vm2.exec(cam[-60.0])
    tops = lambda m: sorted((o['pos'], o['overlay_set_size'][0]) for o in m.ovl.values() if o['kind'] == 'create_text_overlay' and o.get('pos', (0, 0))[1] in R.HINT_Y)  # noqa: E731
    check(tops(vm2) == [((R.H_MINI_X, y), R.HINT_SZ) for y in sorted(R.HINT_Y)] and vm2.ovl[vm2.g['rtc_dtx']]['pos'] == (R.H_MINI_X, R.DEP_TXT_Y), f'작은 지도가 있으면 위 안내 네 줄 가운데 x {R.H_MINI_X} {tops(vm2)}')
    pl = lambda m: [o for o in m.ovl.values() if o['kind'] == 'create_mesh_overlay' and (o.get('overlay_set_color'), o.get('overlay_set_alpha')) == R.HINT_PLATE]  # noqa: E731
    got = sorted((o['pos'], o['overlay_set_size']) for o in pl(vm2))
    check(got == [((65, 652), (690 * 50, 27 * 50)), ((65, 681), (690 * 50, 61 * 50)), ((250, 50), (500 * 50, 23 * 50))] and 65 + 690 <= 770 and R.GO_RECT[3] <= 652, f'작은 지도가 있으면 위 바탕판 둘이 지도 왼쪽 {got}')
    # 2026-12-07 게임 확인: 글자 800에서 줄 너비가 약 760(1000 기준)이었다. 크기에 비례한다고 보고 왼쪽 끝이 화면 안, 오른쪽 끝이 작은 지도(약 770) 앞인지 본다
    half = 760 * R.HINT_SZ / 800 / 2
    check(R.H_MINI_X - half > 20 and R.H_MINI_X + half < 760, f'작은 지도가 있을 때 가장 긴 힌트 줄 x {R.H_MINI_X - half:.0f}~{R.H_MINI_X + half:.0f}')
    vm4 = VM(mod); vm4.files = {}; vm4.g.update(rtc_cam=1, rtc_dep=2, rtc_mini=0, rtc_dr=5000); vm4.exec(cam[-60.0])
    check(tops(vm4) == [((500, y), R.HINT_SZ) for y in sorted(R.HINT_Y)] and sorted(o['pos'] for o in pl(vm4)) == [(155, 652), (155, 681), (250, 50)], f'작은 지도가 없으면 위 안내는 화면 가운데 {tops(vm4)}')
    # 힌트 줄과 설정 글이 화면·카드 밖으로 나가지 않는다(어림 폭 x 화면별 비, 기본 키와 긴 이름의 키 하나)
    T = dict(R.TEXTS)
    out_ = []

    def fits(name, w, lo, hi, left=None, mid=None):
        a, b = (left, left + w) if left is not None else (mid - w / 2, mid + w / 2)
        if not (a >= lo and b <= hi):
            out_.append(f'{name} {a:.0f}~{b:.0f}')
    for q in ('h1', 'h2', 'h2d', 'h3', 'k_scope'):
        for w in spans(T[q], R.HINT_SZ, HINT_K):
            fits(q, w, 65, 755, mid=R.H_MINI_X)      # 판 안(작은 지도는 약 770부터). 키 하나를 이름이 긴 키로 바꿔도 든다
    fits('dep_txt(작은 지도)', spans(T['dep_txt'], R.DEP_SZ, HINT_K)[0], 70, 750, mid=R.H_MINI_X)
    # B안의 실제 탭별 글꼴과 본문 시작점으로 검사한다.
    cols = [(f'k{i}', 710, 290, 950) for i in range(1, 12)]
    cols += [('warn', 730, 290, 950), ('on_note', 710, 381, 945), ('opt_off', 1000, 128, 380)]
    cols += [('opt_'+k, 930, 324, 735) for k in R.OPT.KEYS[1:]]
    cols += [('note'+str(i), 710, 315, 950) for i in range(5)]
    for q, sz, left, hi in cols:
        for w in spans(T[q], sz, SET_K):
            fits(q, w, left, hi, left=left)
    ask = max(round(width(x, 900) * SET_K) for x in T['ask'].split('^'))
    check(out_ == [] and ask <= 640, f'힌트 줄과 설정 글의 폭: 벗어난 줄 {out_}, 확인 창 물음 {ask}')
    # 작은 지도 스크립트: PoP 원본을 따로 뽑아 깃발 앞까지, 기존 점의 갱신과 원본 보존을 비교
    L = pf.raw_lines(os.path.join(SRC, 'presentations.txt')); i = next(k for k, x in enumerate(L) if x.split()[:1] == [R.MINI])
    ld = next(ln.split() for ln in L[i + 1:i + 1 + int(L[i].split()[3])] if ln.startswith('-60.'))
    S0 = H.Module(SRC, load_names(SRC)).sym(parse_block(ld, 1)[0])
    k = next(j for j in range(len(S0) - 1) if S0[j] == 'try_begin' and S0[j + 1] == 'presentation_set_duration 999999' and j > 0)
    body = S0[1:k]
    got = mod.sym(mod.scripts()['rtc_minimap'][2])
    cut = next(i for i, x in enumerate(body) if x.startswith('create_mesh_overlay g_battle_map_infantry_order_flag '))
    exp = ['store_script_param_1 :l30', 'try_begin', 'eq :l30 0', 'assign rtc_mini 0', '!eq pf_g_mini_map 0', 'assign rtc_mini 1',
           *body[:cut], 'call_script pf_update_order_panel_map']
    redraw = got.index('eq rtc_mini 1')
    check(got[:len(exp)] == exp and got[redraw-1:redraw+2] == ['else_try_begin', 'eq rtc_mini 1', 'call_script pf_update_order_panel_map']
          and got.count('call_script pf_update_order_panel_map') == 2 and 'call_script update_order_flags_on_map' not in got
          and not any('presentation' in x.split()[0] for x in got), 'T15 원본 지도 판·병사 점·옵션 동일, 깃발만 대체')
    original = H.Module(SRC, load_names(SRC)).scripts()
    check(all(original[name][2] == mod.scripts()[name][2] for name in (*R.MINI_SCRIPTS, 'convert_3d_pos_to_map_pos', 'update_agent_position_on_map')),
          'T15 원본 지도 스크립트 4개 불변')
    # 설정 화면: 대형 줄이 더해져도 경고 줄이 엔진 알림 구역 위
    vm3 = VM(mod); vm3.files = {}; vm3.g['rtc_ui_dr'] = 5; vm3.exec(st[-60.0])
    k10 = [o for o in vm3.ovl.values() if o.get('text') == dict(R.TEXTS)['k10']]
    warn = [o for o in vm3.ovl.values() if o.get('text') == dict(R.TEXTS)['warn']]
    check(len(k10) == 1 and len(warn) == 1 and warn[0]['pos'][1] >= 190 and warn[0]['pos'][1] > 180, f'설정 화면: 대형 명령 안내 줄, 경고는 y {warn[0]["pos"][1] if warn else None}(엔진 알림 구역 위)')
    got = sorted((o['pos'], o['overlay_set_size'][0]) for o in pl(vm4))
    check(got == [((155, 652), 690 * 50), ((155, 681), 690 * 50), ((250, 50), 500 * 50)], f'작은 지도가 없으면 위 바탕판 둘이 가운데 {got}')
    got = len(pl(fresh(mod, trig, cam))); check(got == 2, f'배치가 아니면 바탕판은 조작 안내와 고른 대형 줄 둘 ({got})')
    # 2026-12-12: 자유 카메라 밖의 원본 '제자리 정지'도 고른 붙잡은 줄을 푼다(스스로 낸 정지는 rtc_ofrm으로 가린다)
    def stand(ofrm):
        v = fresh(mod, trig); v.g.update(rtc_on=1, rtc_cam=0, rtc_dep=0, rtc_ofrm=ofrm, rtc_bh=0b10, rtc_cx1=1000, rtc_cy1=2000); v.listen = {1}
        v.morder[(1, 1)] = R.ORD_STAND; v.opos[(1, 1)] = (10.0, 20.0, 0.0); v.body[900] = Pos(); v.aslot[(900, R.SLOT_TK)] = 2
        v.tp = (R.ORD_STAND, v.player); fire(v, trig[11]); return v.g['rtc_bh'], v.aslot[(900, R.SLOT_TK)]
    got = stand(0); check(got == (0, 0), f'화면 밖 원본 제자리 정지가 고른 붙잡은 줄을 푼다 {got}')
    got = stand(3); check(got == (0b10, 2), f'스스로 낸 정지(rtc_ofrm 3)는 풀지 않는다 {got}')
    # 2026-12-12: 붙잡은 줄에 들어온 증원은 마지막 자리 다음에 선다. 대역이 어느 대형에 들든 겹치지 않게 대형 5를 쓴다
    TN, TP = getattr(R, 'SLOT_TN', 1213), getattr(R, 'SLOT_TP', 1214)
    def add(v, i, xy, div=5):
        q = Pos(); q.o = [xy[0], xy[1], 0.0]; v.body[i] = q; v.teams[i] = 1; v.div[i] = div
    def drag(v):
        for i in (30, 31, 32):
            add(v, i, (i - 29, 2))
        v.listen = {5}; v.mouse, v.ray = (500, 375), down(10.0, 20.0); lclick(v, run, drag=((600, 375), down(0.0, 30.0)))
    at = lambda v, i, xy: i in v.scripted and v.scripted[i][1] == 'attack' and all(abs(a - b) <= 0.02 for a, b in zip(v.scripted[i][0], xy))  # noqa: E731
    sl_ = lambda v, i: tuple(v.aslot.get((i, s_), 0) for s_ in (R.SLOT_TK, TN, TP))  # noqa: E731
    v = fresh(mod, trig, cam); drag(v); got = [sl_(v, i) for i in (30, 31, 32)]
    check([g[1] for g in got] == [1, 2, 3] and all(g[2] == 3 for g in got), f'줄을 세우면 자리 번호와 한 줄 인원을 슬롯에 둔다 {got}')
    spot = lambda v, i: (v.aslot[(i, R.SLOT_TX)], v.aslot[(i, R.SLOT_TY)])  # noqa: E731
    keep_ = {i: spot(v, i) for i in (30, 31, 32)}
    add(v, 35, (50, 50)); add(v, 36, (50, 50)); add(v, 37, (50, 50), 6); v.scripted = {}; fire(v, trig[13])
    lay = layout([[30, 31, 32, 35, 36]], v.g['rtc_cx5'] / 100, v.g['rtc_cy5'] / 100, 45.0, rows=[2])
    check(at(v, 35, lay[35]) and at(v, 36, lay[36]) and (sl_(v, 35), sl_(v, 36)) == ((6, 4, 3), (6, 5, 3)) and all(spot(v, i) == keep_[i] for i in keep_),
          f'붙잡은 줄에 들어온 병사는 마지막 자리 다음에 선다 ({v.scripted.get(35)}, {v.scripted.get(36)}, 예상 {lay[35]}, {lay[36]})')
    ok = 37 not in v.scripted and v.player not in v.scripted
    add(v, 38, (50, 50)); v.aslot[(38, R.SLOT_ROUT)] = 1; d = v.g.get('rtc_dec', -1)
    if R.DECOY:
        v.div[d] = 5
    fire(v, trig[13])
    check(ok and sl_(v, 38)[0] == 0 and sl_(v, d)[0] == 0, f'붙잡지 않은 대형·플레이어·대역·도주 병사는 부르지 않는다 {sorted(v.scripted)}')
    v.cleared = []; v.run_script('rtc_line_watch', 1); check({35, 36} <= set(v.cleared) and v.g['rtc_bh'] & 32 == 0, f'풀면 증원도 풀린다 {sorted(v.cleared)}')
    w = fresh(mod, trig); w.g.update(rtc_on=1, rtc_dep=2); w.exec(cam[-60.0]); w.g['rtc_yaw'] = 0
    for i in (30, 31, 32):
        add(w, i, (i - 29, 2)); w.scripted[i] = ((0, 0, 0), 'no_attack', 1)
    w.listen = {5}; w.ray = down(10.0, 20.0); lclick(w, run); w.run_script('rtc_dep_end'); add(w, 35, (50, 50)); add(w, 36, (50, 50)); fire(w, trig[13])
    lay = layout([[30, 31, 32, 35, 36]], w.g['rtc_cx5'] / 100, w.g['rtc_cy5'] / 100, 0.0, rows=[2])
    check(sl_(w, 35)[0] == 6 and sl_(w, 36)[0] == 6 and at(w, 35, lay[35]) and at(w, 36, lay[36]), f'배치로 세운 줄도 전투 시작 뒤 증원을 받는다 ({w.scripted.get(35)}, {w.scripted.get(36)})')
    z = fresh(mod, trig, cam); drag(z); s30, s32 = ([c / 100 for c in spot(z, i)] for i in (30, 32))
    z.dead.add(32); add(z, 35, (50, 50)); fire(z, trig[13]); a = sl_(z, 35)[1] == 3 and at(z, 35, s32)
    z.dead |= {30, 31, 35}; add(z, 36, (50, 50)); fire(z, trig[13])
    check(a and sl_(z, 36)[1:] == (1, 3) and at(z, 36, s30), f'마지막 자리 병사가 죽으면 그 자리부터, 모두 죽으면 앞자리부터 ({sl_(z, 35)}, {sl_(z, 36)})')
    used = pf.slot_usage_text(SRC)['agent'] & {1213, 1214, 1215}; check(not used, f'입력 모듈은 새 에이전트 슬롯을 쓰지 않는다 {sorted(used)}')

def dep_tests(mod, out, cam, run, trig):
    """2026-12-06 배치 단계: 시작 트리거가 전투 직전 메뉴의 선택을 옮김, Immersive 계획 적용·놓아 주기, 배치 들어가기·붙잡기·줄 세우기·범위·전투 시작."""
    print('3b 배치 단계')
    Q = R.Q; T = 'trp_player'; rel, idx, gave = R.IP_SLOTS
    start, hold, hit, dep = trig[0][1], trig[8], trig[9], trig[10]
    vm = VM(mod); vm.files = {}; vm.time = 1000; vm.g['deathcam_on'] = 0
    def put(i, xy, team=1, div=0):
        q = Pos(); q.o = [xy[0], xy[1], 0.0]; vm.body[i] = q; vm.teams[i] = team; vm.div[i] = div
    def scene():
        vm.body = {vm.player: Pos()}; vm.teams = {}; vm.div = {}; vm.horses = {}; vm.scripted = {}; vm.cleared = []; vm.rethink = []
        for i, xy in ((30, (1, 2)), (31, (2, 2)), (32, (3, 2))):
            put(i, xy, div=0)
        put(33, (0, -3), div=2); put(34, (1, -3), div=2); put(51, (1, -3), div=2); vm.horses[34] = 51       # 34는 말 51을 탔다
        put(40, (5, 40), team=2, div=0); put(41, (6, 40), team=2, div=0)
        for i in range(22):
            put(60 + i, (-5, i), div=3)
    slots = [(T, b + k) for b in (rel, idx, gave) for k in range(4)]
    # 시작 트리거
    scene(); vm.tslot = {s_: 5 for s_ in slots}; vm.tslot[(T, R.IP_PLAN)] = 1; vm.g['rtc_dreq'] = 2; vm.exec(start)
    check((vm.g['rtc_ipl'], vm.g['rtc_dep'], vm.g['rtc_dreq'], vm.g['rtc_ipf']) == (1, 1, 0, 0) and all(vm.tslot[s_] == 0 for s_ in slots)
          and vm.tslot[(T, R.IP_PLAN)] == 0,
          '시작 트리거: 배치+계획 I을 골랐으면 계획 번호를 옮기고 대형 0~3 슬롯을 비운 뒤 배치를 기다린다(슬롯 202 = 0: 원본 Immersive 트리거가 배치 중 다시 옮기지 않게)')
    vm.tslot = {(T, R.IP_PLAN): 3, (T, gave): 1}; vm.g['rtc_dreq'] = 0; vm.exec(start)
    check((vm.g['rtc_ipl'], vm.g['rtc_dep']) == (0, 0) and vm.tslot[(T, gave)] == 1, '메뉴를 거치지 않은 전투(공성 등): 지난 선택(슬롯 202)이 남아 있어도 아무것도 하지 않는다')
    vm.tslot = {(T, R.IP_PLAN): 2}; vm.g['rtc_dreq'] = 1; vm.exec(start)
    check((vm.g['rtc_ipl'], vm.g['rtc_dep']) == (2, 0) and vm.tslot[(T, R.IP_PLAN)] == 2, 'Immersive 계획 II만 고름: 계획 번호, 배치 없음, 슬롯 202는 그대로(원본 트리거가 옮긴다)')
    vm.files = {Q['cfg']: {Q['k_off']: 1}}; vm.tslot = {(T, R.IP_PLAN): 0}; vm.g['rtc_dreq'] = 2; vm.exec(start); vm.files = {}
    check(vm.g['rtc_dep'] == 0, '전장 지휘를 끈 설정이면 배치 없음')
    # 배치 중 다시 붙잡기·피해 0 트리거는 배치 중(rtc_dep 2)에만
    for d in (0, 1, 3):
        vm.g['rtc_dep'] = d
        check(not vm.block(hold[0], 0, len(hold[0]), {}, []) and not vm.block(hit[0], 0, len(hit[0]), {}, []), f'배치가 아니면(rtc_dep {d}) 다시 붙잡기·피해 0 없음')
    vm.g['rtc_dep'] = 2; vm.tresult = -1; check(fire(vm, hit) and vm.tresult == 0, '배치 중 피격: 피해 0(원본 피격 트리거 뒤에서 마지막에 정함)')
    check(R.TRIGGERS[9][0][0] == R.HIT_TRIGGER and R.TRIGGERS[8][0][0] == R.HOLD_DT, '트리거 머리: 피격(-28), 다시 붙잡기 간격')
    # 배치 들어가기
    scene(); vm.g.update(rtc_on=1, rtc_dep=1, rtc_ipf=0, rtc_ipl=1, rtc_cam=0); vm.calls = []; vm.msgs = []; vm.started = []
    vm.body[vm.player].o = [0.5, 0.25, 0.0]
    for k in range(R.DEP_WAIT - 1):
        fire(vm, dep)
    check(vm.g['rtc_dep'] == 1 and vm.scripted == {}, f'{R.DEP_WAIT} 프레임 전에는 기다린다')
    fire(vm, dep)
    want = {i: (tuple(round(c, 2) for c in vm.body[i].o), 'no_attack', 1) for i in vm.body if i not in (vm.player, 51)}
    check(vm.g['rtc_dep'] == 2 and vm.scripted == want, f'배치 들어가기: 양쪽 사람 병사(플레이어·말 제외)를 지금 자리에 붙잡는다(공격하지 않음) {len(vm.scripted)}명')
    check([c[0] for c in vm.calls] == ['ip_deploy_apply'] and Q['dep_on'] in vm.msgs and vm.started == [R.CAM] and (vm.g['rtc_dx'], vm.g['rtc_dy']) == (50, 25),
          '계획을 골랐으면 먼저 계획 자리로 옮기고, 알림, 자유 카메라 켜기, 배치 기준 = 플레이어 자리')
    check(vm.tslot.get((T, R.IP_PLAN), 0) == 0, '계획 적용 뒤 슬롯 202를 다시 0(원본 트리거가 숨긴 몸 기준으로 다시 옮기지 않게)')
    check(all(('order', t, R.GRC_ALL, R.ORD_HOLD_FIRE) in vm.orders for t in range(4)), '배치 들어가기: 모든 팀에 사격 중지')
    # 이미 등록한 인원은 처음 자리, 증원은 처음 본 자리.
    original = vm.scripted[30]
    vm.scripted.pop(30); vm.body[30].o = [7.0, 8.0, 0.0]; vm.scripted[31] = ((0, 0, 0), 'attack', 1); put(90, (3, 70), team=2, div=1)
    fire(vm, hold)
    check(vm.scripted[30] == original and vm.scripted[31][1] == 'no_attack' and vm.scripted[90][1] == 'no_attack'
          and vm.player not in vm.scripted, '다시 붙잡기: 지워진·덮인 병사와 새 증원을 등록한 자리에(플레이어 몸 제외)')
    vm.body.pop(90); vm.scripted.pop(90)
    vm2 = VM(mod); vm2.files = {}; vm2.g.update(rtc_on=1, rtc_dep=1, rtc_ipf=R.DEP_WAIT, rtc_ipl=0, rtc_cam=0); vm2.alive = False; fire(vm2, dep)
    check(vm2.g['rtc_dep'] == 3 and vm2.scripted == {} and vm2.started == [], '플레이어가 없으면(쓰러짐) 배치를 건너뛴다')
    vm2.g.update(rtc_on=0, rtc_dep=1); check(not vm2.block(dep[0], 0, len(dep[0]), {}, []), '전장 지휘를 끈 설정이면 배치 트리거가 돌지 않는다')
    # 자유 카메라 화면: 안내 줄·전투 시작 버튼, 대역도 붙잡는다
    dr0 = vm.g.get('rtc_dr'); vm.g['rtc_dr'] = 12300; vm.tslot[(T, R.IP_PLAN)] = 1; vm.exec(cam[-60.0]); vm.g['rtc_dr'] = dr0
    check(vm.tslot[(T, R.IP_PLAN)] == 0, '자유 카메라를 켜면 슬롯 202 = 0(원본 Immersive가 숨긴 몸 기준으로·대역까지 다시 옮기지 않게)')
    go, dtx = vm.ovl[vm.g['rtc_ui_go']], vm.ovl[vm.g['rtc_dtx']]
    check(go['kind'] == 'create_game_button_overlay' and go.get('text') == '전투 시작 (<go>)' and go.get('pos') == R.GO_POS
          and dtx.get('pos') == (500, R.DEP_TXT_Y) and dtx.get('text') == dict(R.TEXTS)['dep_txt'].replace('{reg2}', '123'), f'배치 중 화면: 안내 줄(설정한 배치 거리 123 m)과 전투 시작 버튼({go.get("text")}, {go.get("pos")})')
    check(dtx.get('overlay_set_color') == R.SEL_INK and dtx.get('flags', 0) & R.TF_OUTLINE, f'배치 안내 줄은 초록 + 외곽선 ({dtx.get("overlay_set_color")}, {dtx.get("flags")})')
    if R.DECOY:
        d = vm.g['rtc_dec']; check(d >= 100 and vm.scripted.get(d, (None, ''))[1] == 'no_attack', f'배치 중 켠 대역도 붙잡는다({d})')
    # 줄 세우기: 고른 대형(3: 22명)을 클릭한 자리에 한 줄 ROW_N명으로, 앞은 카메라 방향
    vm.g['rtc_yaw'] = 3000; vm.g['g_option_formations'] = 0; vm.listen = {3, 2}; vm.msgs = []; vm.orders = []
    vm.ray = ((10.0, 20.0, 30.0), (0.0, 0.0, -1.0)); lclick(vm, run)
    order = [33, 34] + list(range(60, 82))          # 대형 번호 순서(2 다음 3), 대형 안에서는 에이전트 번호 순
    lay = layout([[33, 34], list(range(60, 82))], 10.0, 20.0, 30.0)
    got = [[round(c, 2) for c in vm.body[i].o[:2]] for i in order]
    check(got == [lay[i] for i in order], f'배치: 대형 2·3을 대형마다 따로 {R.ROW_N}명씩 줄 세워 옆으로(사이 {R.DIV_GAP / 100} m, 둘째 줄은 {R.SP_Y / 100} m 뒤)')
    check([round(c, 2) for c in vm.body[51].o[:2]] == lay[34] and all(vm.scripted[i][0][:2] == tuple(lay[i]) for i in order),
          '말을 탔으면 말을 옮기고(탄 사람이 따라감), 새 자리에 다시 붙잡는다')
    w2, w3 = R.SP_X, 19 * R.SP_X; c2 = (-(w2 + R.DIV_GAP + w3) / 2 + w2 / 2) / 100; c3 = (-(w2 + R.DIV_GAP + w3) / 2 + w2 + R.DIV_GAP + w3 / 2) / 100
    def rot(lx, hx=10.0, hy=20.0, yaw=30.0):
        q = Pos(); q.o = [hx, hy, 0.0]; q.rot(2, yaw); return [round((q.o[k] + q.axis(0)[k] * lx) * 100) for k in range(2)]
    check([vm.g[f'rtc_{p}2'] for p in ('cx', 'cy', 'cw', 'pk')] == [*rot(c2), 3000, 1] and [vm.g[f'rtc_{p}3'] for p in ('cx', 'cy', 'cw', 'pk')] == [*rot(c3), 3000, 1]
          and vm.g.get('rtc_pk0', 0) == 0, '배치한 대형마다 가운데·앞 방향을 기억(줄 수·간격을 바꾸면 그 자리에서 다시 세운다)')
    check(vm.scripted[30] == original and all(vm.scripted[i][0] == tuple(round(c, 2) for c in vm.body[i].o) for i in (31, 40, 41)), '고르지 않은 대형과 적은 그 자리에 그대로')
    def near(o, cm):
        return o[0] == 'pos' and abs(o[3][0] * 100 - cm[0]) <= 1 and abs(o[3][1] * 100 - cm[1]) <= 1
    check(('order', 1, 3, 0) in vm.orders and ('order', 1, 2, 0) in vm.orders and any(near(o, rot(c3)) and o[2] == 3 for o in vm.orders)
          and any(near(o, rot(c2)) and o[2] == 2 for o in vm.orders) and vm.msgs == [Q['dep_moved']] and 'rtc_move_dir' not in vm.scripts,
          '배치한 대형마다 그 줄 가운데에 고수 명령(전투 시작 뒤 그대로 선다), 알림')
    check(vm.g.get('rtc_bh', 0) == 0, '배치 중에는 붙잡음 표시(rtc_bh)를 두지 않는다(전투 시작 때 둔다)')
    vm.orders = []; vm.msgs = []; vm.ray = ((50.6, 0.25, 30.0), (0.0, 0.0, -1.0)); lclick(vm, run)
    check(vm.orders == [] and vm.msgs == [Q['dep_far']] and vm.mregs.get(1) == 50 and got == [[round(c, 2) for c in vm.body[i].o[:2]] for i in order],
          f'배치 기준에서 {R.DEP_R // 100} m 밖은 옮기지 않고 알림(클릭한 곳 거리 {vm.mregs.get(1)} m)')
    vm.ray = ((50.4, 0.25, 30.0), (0.0, 0.0, -1.0)); vm.listen = {0}; vm.msgs = []; lclick(vm, run)
    g0 = [30, 31, 32] + ([vm.g['rtc_dec']] if R.DECOY else [])          # 대역은 보병(장비 없음·걸어서)으로 대형 0의 한 명
    lay0 = layout([g0], 50.4, 0.25, 30.0)
    check(vm.msgs == [Q['dep_moved']] and all([round(c, 2) for c in vm.body[i].o[:2]] == lay0[i] for i in g0), f'{R.DEP_R // 100} m 안쪽 끝은 옮긴다(대역도 대형 0의 줄에)')
    # 전투 시작: 키(화면 안), 버튼 클릭, 버튼 이벤트, 화면 밖 키
    def begin(how):
        scene(); vm.g.update(rtc_dep=2, rtc_cam=1, rtc_bh=0); vm.g.update({f'rtc_pk{k}': 0 for k in range(9)}); vm.prsnt = {R.CAM}; vm.msgs = []
        for i in vm.body:
            if i != 51:          # 말은 붙잡지 않는다
                vm.scripted[i] = ((0, 0, 0), 'no_attack', 1)
        vm.ovl[vm.g['rtc_ui_go']]['display'] = 1; vm.ovl[vm.g['rtc_dtx']]['display'] = 1; vm.ovl[vm.g['rtc_dtx'] - 1]['display'] = 1
        vm.orders = []; vm.g.update({f'rtc_vm{k}': 0 for k in range(9)}); vm.g['rtc_vm2'] = 1
        how()
        fire_ok = all(('order', t, R.GRC_ALL, R.ORD_FIRE) in vm.orders for t in range(4)) and vm.orders[-1] == ('order', 1, 2, R.ORD_HOLD_FIRE) \
            and sum(o[2] != R.GRC_ALL for o in vm.orders) == 1
        return vm.g['rtc_dep'] == 3 and vm.scripted == {} and {30, 33, 40, 41, 60} <= set(vm.rethink) and vm.msgs[-1:] == [Q['dep_go']] \
            and vm.ovl[vm.g['rtc_ui_go']]['display'] == 0 and vm.ovl[vm.g['rtc_dtx']]['display'] == 0 and fire_ok \
            and vm.ovl[vm.g['rtc_dtx'] - 1]['kind'] == 'create_mesh_overlay' and vm.ovl[vm.g['rtc_dtx'] - 1]['display'] == 0      # 배치 안내 줄 바탕판도 숨는다
    def key():
        vm.clicked = {R.K_ENTER}; frames(vm, run, 1)
    def click():
        vm.mouse = (500, 623); lclick(vm, run); vm.mouse = (500, 375)
    def ev():
        vm.tp = (vm.g['rtc_ui_go'], 0); vm.exec(cam[-62.0])
    def outside():
        vm.g['rtc_cam'] = 0; vm.g['rtc_on'] = 1; vm.clicked = {R.K_ENTER}; fire(vm, dep); vm.clicked = set()
    for nm, how in (('Enter(전투 시작 키)', key), ('버튼 왼쪽 클릭', click), ('버튼 이벤트', ev), ('자유 카메라 밖에서 Enter', outside)):
        check(begin(how), f'전투 시작({nm}): 양쪽 모두 풀고 다시 생각하게, 모든 팀 자유 사격(일제 사격 켠 대형 2는 다시 사격 중지), 알림, 안내·바탕판·버튼 숨김')
    # 2026-12-07: 배치 중 줄 세운 플레이어 팀 대형(3, 2)은 풀지 않고 줄 자리를 공격하는 지정 목적지로 바꿔 붙잡는다. 적·줄 세우지 않은 대형은 푼다
    scene(); vm.g.update(rtc_dep=2, rtc_cam=1, rtc_bh=0, infantry_formation_type=1, archer_formation_type=1, cavalry_formation_type=4)
    vm.g.update({f'rtc_pk{k}': 0 for k in range(9)}); vm.g.update(rtc_pk3=1, rtc_pk2=1); vm.prsnt = {R.CAM}
    vm.run_script('rtc_dep_hold')
    vm.P(3).o = [10., 20., 0.]
    vm.run_script('rtc_dep_place', 1, 12, 3000, 0)
    spot = {i: target[0] for i, target in vm.scripted.items()}
    del vm.scripted[33]   # 시작 직전 지워져도 마지막으로 수락한 자리 인계
    vm.rethink = []
    vm.clicked = {R.K_ENTER}; frames(vm, run, 1); vm.clicked = set()
    held = [33, 34] + list(range(60, 82))
    check(vm.g['rtc_dep'] == 3 and all(vm.scripted.get(i) == (spot[i], 'attack', 1) for i in held) and not any(i in vm.scripted for i in (30, 31, 32, 40, 41))
          and {30, 40, 41} <= set(vm.rethink) and not set(held) & set(vm.rethink),
          '전투 시작: 줄 세운 대형(2·3)은 그 줄 자리를 공격하는 지정 목적지로 붙잡고, 줄 세우지 않은 대형(0)과 적은 푼다')
    check(vm.g['rtc_bh'] == (1 << 2) | (1 << 3) and vm.g['cavalry_formation_type'] == 0 and vm.g['infantry_formation_type'] == 1 and vm.g['archer_formation_type'] == 1,
          '전투 시작: 줄 세운 대형을 붙잡음으로 표시하고 그 대형의 PoP 대형만 끈다(기병 0, 보병·궁병 그대로)')
    ctr = {k: (round(vm.g[f'rtc_cx{k}'] / 100, 2), round(vm.g[f'rtc_cy{k}'] / 100, 2)) for k in (2, 3)}
    check(all(('order', 1, k, R.ORD_STAND) in vm.orders and any(o[:3] == ('pos', 1, k) and tuple(o[3][:2]) == ctr[k] for o in vm.orders) for k in (2, 3))
          and not any(o[:3] == ('order', 1, 0) and o[3] == R.ORD_STAND for o in vm.orders),
          f'전투 시작: 붙잡은 대형(2·3)에 제자리 정지, 명령 위치는 줄 가운데 그대로 {ctr}')
    check(all(vm.aslot.get((i, R.SLOT_TK)) == vm.div[i] + 1 and vm.aslot.get((i, R.SLOT_TX)) == round(spot[i][0] * 100) and vm.aslot.get((i, R.SLOT_TY)) == round(spot[i][1] * 100) for i in held)
          and not any(vm.aslot.get((i, R.SLOT_TK)) for i in (30, 31, 32, 40, 41)),
          '전투 시작: 붙잡은 병사마다 슬롯에 대형 번호 + 1과 줄 자리(cm), 풀린 병사는 없음')
    vm.g.update(rtc_dep=2, rtc_cam=1); vm.clicked = {R.K_ENTER}; ok = fire(vm, dep); vm.clicked = set()
    check(vm.g['rtc_dep'] == 2, '자유 카메라 안에서는 전투 트리거가 전투 시작 키를 읽지 않는다(화면이 읽는다)')
    vm.g['rtc_dep'] = 3; vm.msgs = []; vm.listen = {0}; vm.ray = ((10.0, 20.0, 30.0), (0.0, 0.0, -1.0)); lclick(vm, run)
    check(vm.msgs == [Q['moved']] and not vm.block(dep[0], 0, len(dep[0]), {}, []), '배치가 끝나면 왼쪽 클릭은 원래대로(범위 없음), 배치 트리거도 멈춘다')
    vm.msgs = []; vm.tp = (vm.g['rtc_ui_go'], 0); vm.exec(cam[-62.0]); check(vm.msgs == [], '배치가 끝난 뒤 버튼 이벤트는 아무것도 하지 않는다')
    vm.g['rtc_dep'] = 0; vm.exec(cam[-60.0]); check(vm.g['rtc_ui_go'] == -1 and vm.g['rtc_dtx'] == -1, '배치가 아니면 안내·버튼을 만들지 않는다')
    # 2026-12-12: 배치 중에는 일제 사격·돌격·정지 키를 막고, 둘째 힌트 줄과 카메라를 끌 때의 안내를 배치에 맞춘다
    v = fresh(mod, trig); v.g.update(rtc_on=1, rtc_dep=2); v.exec(cam[-60.0])
    q = Pos(); q.o = [3.0, 5.0, 0.0]; v.body[20] = q; v.teams[20] = 1; v.div[20] = 1; v.listen = {1}
    h2 = lambda: v.ovl[v.g['rtc_hint'] - 1]['text']  # noqa: E731
    check('전투 시작' in h2() and '돌격' not in h2(), f'배치 중 둘째 힌트 줄은 배치용 ({h2()})')
    v.orders = []; v.msgs = []; v.calls = []
    for k in (R.K_N, R.K_M, R.K_COMMA, R.K_V, R.K_B):
        v.clicked = {k}; frames(v, run, 1)
    gave_ = [c for c in v.calls if c[0].startswith('team_give')]
    check(v.orders == [] and v.msgs == [] and not gave_, f'배치 중 일제 사격·돌격·정지 키는 듣지 않는다(화면 안) {v.orders} {v.msgs} {gave_}')
    v.msgs = []; v.exec(v.scripts['rtc_cam_off']); off = Q.get('dep_off')
    check(v.msgs.count(off) == 1, f'배치 중 카메라를 끄면 안내 한 줄 {v.msgs}')
    v.g['rtc_cam'] = 0; v.orders = []; v.msgs = []; v.clicked = {R.K_N}; fire(v, trig[7]); v.clicked = set()
    check(v.orders == [] and v.msgs == [], f'배치 중 일제 사격 키는 듣지 않는다(화면 밖) {v.orders} {v.msgs}')
    v.g['rtc_cam'] = 1; v.prsnt = {R.CAM}; v.run_script('rtc_dep_end'); t = h2(); v.msgs = []; v.exec(v.scripts['rtc_cam_off'])
    check('돌격' in t and off not in v.msgs, f'전투 시작 뒤 둘째 힌트 줄이 돌아오고 끌 때 안내가 없다 ({t}, {v.msgs})')


def layout(groups, hx, hy, yaw, rows=None, sl=None):
    """시험 쪽 독립 구현: 대형 묶음(에이전트 번호 목록들)을 가운데 (hx, hy), 앞 yaw도로 대형마다 따로 줄 세운 자리 {에이전트: [x, y]}.
    한 줄 = 줄 수가 있으면 올림(인원/줄 수), 없으면 ROW_N명까지. 간격 = SP_X·SP_Y + 간격 단계 x SP_STEP. 대형 사이 DIV_GAP."""
    rows, sl = rows or [0] * len(groups), sl or [0] * len(groups)
    g = []
    for ids, r, l in zip(groups, rows, sl):
        n = len(ids); sx, sy = R.SP_X + l * R.SP_STEP, R.SP_Y + l * R.SP_STEP
        pr = -(-n // r) if r else min(n, R.ROW_N)
        g.append((ids, pr, sx, sy, (pr - 1) * sx))
    total = sum(x[4] for x in g) + R.DIV_GAP * (len(g) - 1)
    cur = int(total / -2); q = Pos(); q.o = [hx, hy, 0.0]; q.rot(2, yaw); out = {}
    for ids, pr, sx, sy, w in g:
        for i, a in enumerate(ids):
            x = cur + (i % pr) * sx; y = -(i // pr) * sy
            out[a] = [round(q.o[k] + q.axis(0)[k] * x / 100 + q.axis(1)[k] * y / 100, 2) for k in range(2)]
        cur += w + R.DIV_GAP
    return out


def menu_table(d):
    """menus.txt를 토큰으로 읽어 {메뉴: (머리 4토큰, 시작 연산, [(선택지, 조건, 글, 결과, 문)])}."""
    t = open(os.path.join(d, 'menus.txt'), encoding='utf-8', errors='ignore').read().split()
    i = next(k for k, x in enumerate(t) if x.startswith('menu_')); out = {}
    while i < len(t):
        head = t[i:i + 4]; init, e = parse_block(t, i + 4); n = int(t[e]); e += 1; opts = []
        for _ in range(n):
            c, e2 = parse_block(t, e + 1); s_, e3 = parse_block(t, e2 + 1); opts.append((t[e], c, t[e2], s_, t[e3])); e = e3 + 1
        out[head[0]] = (head, init, opts); i = e
    return out


def menu_tests(mod0, mod1, out):
    print('1b 메뉴')
    a, b = menu_table(SRC), menu_table(out)
    mine = [m for m, _, _ in R.ENCOUNTER] + [R.PREBATTLE, R.PLANMENU, R.FO.CAMP_MENU]
    check(list(a) == list(b) and all(a[m] == b[m] for m in a if m not in mine), f'메뉴 {len(a)}개: 고친 {len(mine)}개 밖은 그대로')
    S0, S1 = mod0.sym, mod1.sym
    for m, oid, guard in R.ENCOUNTER:
        (h0, i0, o0), (h1, i1, o1) = a[m], b[m]
        k = [x[0] for x in o0].index(oid); c0 = S0(o0[k][3])
        tail = ['assign rtc_dreq 0', 'call_script rtc_cfg_load', 'try_begin', 'eq reg0 1', *guard, f'jump_to_menu {R.PREBATTLE}',
                'else_try_begin', 'jump_to_menu menu_battle_debrief', 'change_screen_mission', 'end_try']
        same = h0 == h1 and i0 == i1 and [x for j, x in enumerate(o0) if j != k] == [x for j, x in enumerate(o1) if j != k] and o0[k][:3] == o1[k][:3]
        check(same and c0[-3:] == [f'assign g_next_menu {m}', 'jump_to_menu menu_battle_debrief', 'change_screen_mission'] and S1(o1[k][3]) == c0[:-2] + tail,
              f'{m}.{oid}: 끝만 "전장 지휘가 켜져 있으면{" (마을 습격 제외)" if guard else ""} 전투 직전 메뉴로, 아니면 원래대로"')
        vm = VM(mod1)
        for files, et, want in (({}, 0, [R.PREBATTLE]), ({R.Q['cfg']: {R.Q['k_off']: 1}}, 0, ['menu_battle_debrief', 'change_screen_mission']),
                                ({}, 1, [R.PREBATTLE] if not guard else ['menu_battle_debrief', 'change_screen_mission'])):
            vm.reset(); vm.files = files; vm.g['g_encounter_type'] = et; vm.g['rtc_dreq'] = 9; vm.exec(tail)
            check(vm.jumps == want and vm.g['rtc_dreq'] == 0, f'{oid}: 설정 {"꺼짐" if files else "켜짐"}, 만남 종류 {et} → {want}')
    (h0, i0, o0), (h1, i1, o1) = a[R.PREBATTLE], b[R.PREBATTLE]
    check(h0 == h1 and i0 == i1 and [x[0] for x in o1] == R.PB_OPTS + [x[0] for x in R.NEW_OPTS] + [R.PLAN_OPT[0]], f'{R.PREBATTLE}: 원래 선택지 4개 뒤에 {len(o1) - 4}개')
    check(all(o1[k][:3] == o0[k][:3] and S1(o1[k][3]) == ['assign rtc_dreq 1'] + S0(o0[k][3]) for k in range(4)), '원래 선택지(돌격·계획 I~III): 앞에 "메뉴에서 고름(1)"만')
    for j, (oid, n, text) in enumerate(R.NEW_OPTS):
        o = o1[4 + j]
        check(S1(o[1]) == ['call_script rtc_cfg_load', 'eq reg0 1', 'eq reg4 1'] + ([f'troop_slot_ge trp_player {R.IP_TIERS} {n}'] if n else []) and o[2] == '{!}' + text.replace(' ', '_') and o[4] == '.'
              and S1(o[3]) == [f'troop_set_slot trp_player {R.IP_PLAN} {n}', 'assign rtc_dreq 2', 'jump_to_menu menu_battle_debrief', 'change_screen_mission'],
              f'{oid}: 계획 {n}' + (f'(전술로 계획 {n}개 이상일 때)' if n else '(늘 보임)') + ' + 배치(2), 전투 시작')
    o = o1[-1]
    check(S1(o[1]) == [f'troop_slot_ge trp_player {R.IP_TIERS} 1'] and S1(o[3]) == ['assign rtc_pbk 1', f'jump_to_menu {R.PLANMENU}'], '계획 고치기: 계획이 1개 이상일 때, 돌아올 곳을 적고 계획 메뉴로')
    (h0, i0, o0), (h1, i1, o1) = a[R.PLANMENU], b[R.PLANMENU]
    k = [x[0] for x in o0].index(R.PLAN_DONE)
    check(h0 == h1 and i0 == i1 and [x for j, x in enumerate(o0) if j != k] == [x for j, x in enumerate(o1) if j != k] and S0(o0[k][3]) == ['jump_to_menu menu_camp'],
          f'{R.PLANMENU}: 완료 밖은 그대로')
    vm = VM(mod1)
    for pbk, want in ((1, [R.PREBATTLE]), (0, ['menu_camp'])):
        vm.reset(); vm.g['rtc_pbk'] = pbk; vm.exec(S1(o1[k][3]))
        check(vm.jumps == want and vm.g['rtc_pbk'] == 0, f'완료: 전투 직전 메뉴에서 왔으면({pbk}) {want}')
    vm.reset(); vm.exec(S1(b[R.PREBATTLE][2][-1][3])); vm.exec(S1(o1[k][3]))
    check(vm.jumps == [R.PLANMENU, R.PREBATTLE], '계획 고치기 → 완료 → 전투 직전 메뉴로 돌아온다')
    # 2026-12-14: 야영 행동 메뉴의 부대 편성(21단계가 모드 기능 메뉴로 옮긴다). 중립 국가 메뉴(23단계)가 기대하는 국가화·기사단 지휘의 이웃은 그대로
    FO = R.FO; (h0, i0, o0), (h1, i1, o1) = a[FO.CAMP_MENU], b[FO.CAMP_MENU]; ids = [x[0] for x in o1]; k = ids.index(FO.CAMP_OPT)
    check(h0 == h1 and i0 == i1 and [x for x in o1 if x[0] != FO.CAMP_OPT] == o0 and ids[k - 1] == FO.CAMP_AFTER and ids[k - 2] == 'mno_dfes_camp'
          and o1[k][1] == [] and S1(o1[k][3]) == ['call_script rtc_fo_open 0', f'start_presentation {FO.SCREEN}'], f'{FO.CAMP_MENU}: {FO.CAMP_OPT} 한 줄만 {ids[k - 2:k + 2]}')


def queue_tests(mod, cam, run, trig, *, stand=False):
    """2026-12-13 명령 대기열: Shift 명령은 대형마다 쌓이고, 도착한 대형부터 다음 명령을 낸다. 새 명령이면 비운다. 깃발과 경로."""
    print('3d 명령 대기열')
    Q = R.Q; SH = R.K_LSHIFT
    check(R.TRIGGERS[14] == ((R.Q_DT, '0.000000', '0.000000'), ['eq rtc_on 1', '!eq rtc_dep 2'], ['call_script rtc_q_tick']), f'대기열 트리거: {R.Q_DT}초마다, 배치 중이 아닐 때')
    tick = trig[14]
    check(R.QB > R.SLOT_DH and R.QDRAW == 1760, f'대기열 슬롯 {R.QB}~{R.QDRAW}(플레이어 에이전트)')

    def down(x, y):
        return ((x, y, 30.0), (0.0, 0.0, -1.0))

    def put(v, i, xy, div):
        q = Pos(); q.o = [xy[0], xy[1], 0.0]; v.body[i] = q; v.teams[i] = 1; v.div[i] = div

    def scene(divs=(0, 2), n=4):
        v = fresh(mod, trig, cam); v.live = True; v.g.update(rtc_cam=1, rtc_dep=3); v.mouse = (500, 375)
        for k in divs:
            for j in range(n):
                put(v, 100 * (k + 3) + j, (j * 1.0, -5.0 * k), k)
        if v.g['rtc_dec'] >= 0:      # 대역은 장비로 정한 대형(보병)의 한 명으로 세어진다: 인원을 맞추려고 쓰지 않는 대형으로 옮긴다(대역이 든 줄은 아래에서 따로)
            v.div[v.g['rtc_dec']] = 8
        v.listen = set(divs); v.orders = []; v.msgs = []; v.calls = []; return v

    def click(v, x, y, shift=False, drag=None):
        """drag = 끈 끝 지면."""
        v.mouse = (500, 375); v.ray = down(x, y); v.down = {SH} if shift else set(); v.clicked = {R.K_LMB}; v.down |= {R.K_LMB}; frames(v, run, 1)
        if drag:
            v.mouse, v.ray = (600, 375), down(*drag); frames(v, run, 1)
        v.down = {SH} if shift else set(); frames(v, run, 1); v.down = set()

    def key(v, k, shift=False):
        v.down = {SH} if shift else set(); v.clicked = {k}; frames(v, run, 1); v.down = set()

    def q(v, k):
        """대형 k의 대기열: [(종류, x m, y m), ...]."""
        b = R.QB + R.QW * k; g = lambda n: v.aslot.get((v.player, b + n), 0)  # noqa: E731
        return [(g(R.QHEAD + R.QF * i), g(R.QHEAD + R.QF * i + 1) / 100, g(R.QHEAD + R.QF * i + 2) / 100) for i in range(g(0))]

    def move(v, k, x, y, spread=1.0):
        ids = [i for i in v.body if v.div.get(i) == k and i != v.player]
        for j, i in enumerate(sorted(ids)):
            v.body[i].o = [x + (j - (len(ids) - 1) / 2) * spread, y, 0.0]
    M, L, C = R.Q_MOVE, R.Q_LINE, R.Q_CHARGE

    # 쌓기와 대형마다 따로 넘어가기
    v = scene(); click(v, 50, 60)
    check(q(v, 0) == q(v, 2) == [(M, 50, 60)] and v.msgs == [Q['moved']], '그냥 클릭: 바로 내고 그 명령 하나를 적는다')
    fire(v, tick); v.orders = []; v.msgs = []
    click(v, 80, -20, shift=True); click(v, -90, -30, shift=True)
    check(v.orders == [] and q(v, 0) == q(v, 2) == [(M, 50, 60), (M, 80, -20), (M, -90, -30)] and v.msgs == [Q['q_add']] * 2, f'Shift+클릭: 명령을 내지 않고 끝에 쌓는다 {v.msgs}')
    fire(v, tick); check(v.orders == [] and len(q(v, 0)) == 3, '도착하기 전에는 그대로')
    move(v, 2, 50, 60); fire(v, tick)
    check(v.orders == [('order', 1, 2, 0), ('pos', 1, 2, (80.0, -20.0, 0.0))] and q(v, 2) == [(M, 80, -20), (M, -90, -30)] and len(q(v, 0)) == 3,
          f'대형 2만 도착: 대형 2만 다음 자리로(대형마다 따로) {v.orders}')
    check([v.g.get(f'g_formation_group{k}_selected', 0) for k in range(9)] == [0] * 9 and v.listen == {0, 2} and v.loud == [], '고른 대형과 원본 선택 변수는 그대로, 엔진 알림 없음')
    fire(v, tick); move(v, 2, 80, -20); v.orders = []; v.listen = {0}; v.g['rtc_cam'] = 0; fire(v, tick)
    check(v.orders == [('order', 1, 2, 0), ('pos', 1, 2, (-90.0, -30.0, 0.0))] and q(v, 2) == [(M, -90, -30)], '고르지 않았어도, 자유 카메라 밖에서도 이어진다(음수 좌표)')
    fire(v, tick); move(v, 2, -90, -30); v.orders = []; fire(v, tick); check(v.orders == [] and q(v, 2) == [], '마지막 자리에 도착하면 비운다'); fire(v, tick)
    v.g['rtc_dep'] = 2; check(not fire(v, tick), '배치 중에는 대기열 트리거 없음')
    # 빈 대기열에 쌓으면 바로 시작
    v = scene((1,)); click(v, 40, 40, shift=True)
    check(v.orders == [('order', 1, 1, 0), ('pos', 1, 1, (40.0, 40.0, 0.0))] and q(v, 1) == [(M, 40, 40)] and v.msgs == [Q['q_add']], '빈 대기열: Shift+클릭이면 바로 출발')
    # 도착 거리
    lim = (R.Q_NEAR + 4 * R.Q_NEAR_N) / 100
    for d, n in ((lim + 0.2, 2), (lim - 0.2, 1)):
        v = scene((1,)); click(v, 40, 40); click(v, 90, 40, shift=True); fire(v, tick); move(v, 1, 40 + d, 40); fire(v, tick)
        check(len(q(v, 1)) == n, f'도착 거리 {lim} m: {d:.1f} m면 남은 {n}개')
    # 한도와 돌격
    v = scene((0,)); v.g.update(infantry_formation_type=1, cavalry_formation_type=2)
    for i in range(R.QMAX + 1):
        click(v, 50, 10 * i, shift=True)
    check(len(q(v, 0)) == R.QMAX == 9 and v.msgs == [Q['q_add']] * 9 + [Q['q_full']], f'지금 명령 1개와 기다리는 명령 8개까지 {v.msgs[-2:]}')
    v.msgs = []; key(v, R.K_V, shift=True); check(v.msgs == [Q['q_full']], '가득 차면 돌격도 더하지 않는다')
    v = scene((0, 2)); v.g.update(infantry_formation_type=1, cavalry_formation_type=2); click(v, 50, 50); fire(v, tick); v.orders = []; v.msgs = []
    key(v, R.K_V, shift=True); check(v.orders == [] and q(v, 0) == [(M, 50, 50), (C, 50, 50)] and v.msgs == [Q['q_add']], 'Shift+돌격: 쌓기만 한다(자리는 앞 항목)')
    v.msgs = []; click(v, 70, 70, shift=True); check(len(q(v, 0)) == 2 and v.msgs == [Q['q_last']], '돌격 뒤에는 쌓이지 않는다')
    v.calls = []; v.listen = {2}; move(v, 0, 50, 50); fire(v, tick)
    check(v.orders == [('order', 1, 0, R.ORD_CHARGE)] and v.calls == [('formation_end', 1, 0)] and v.g['infantry_formation_type'] == 0 and v.g['cavalry_formation_type'] == 2
          and q(v, 0) == [] and len(q(v, 2)) == 2 and v.loud == [], f'돌격 차례: 도착한 대형 0만 돌격하고 PoP 대형을 푼다 {v.orders} {v.calls}')
    v.orders = []; v.listen = {0}; click(v, 30, 30, shift=True); check(v.orders == [('order', 1, 0, 0), ('pos', 1, 0, (30.0, 30.0, 0.0))], '돌격이 나간 뒤 Shift+클릭: 바로 이동')
    v = scene((0,)); key(v, R.K_V, shift=True); check(v.orders == [('order', 1, 0, R.ORD_CHARGE)] and q(v, 0) == [], '빈 대기열에 Shift+돌격: 바로 돌격')
    # 새 명령이면 그 대형만 비운다
    def filled():
        w = scene(); click(w, 50, 60); click(w, 80, 20, shift=True); fire(w, tick); fire(w, tick); w.orders = []; w.msgs = []; return w
    v = filled(); v.listen = {0}; click(v, -40, 10); check(q(v, 0) == [(M, -40, 10)] and len(q(v, 2)) == 2, 'Shift 없는 클릭: 고른 대형의 대기열만 새 명령으로')
    v = filled(); v.listen = {0}; key(v, R.K_V); check(q(v, 0) == [] and len(q(v, 2)) == 2 and v.msgs == [Q['charge']], '돌격 키: 고른 대형의 대기열을 비운다')
    v = filled(); v.listen = {2}; key(v, R.K_B); check(q(v, 2) == [] and len(q(v, 0)) == 2 and v.msgs == [Q['stand']], '정지 키: 고른 대형의 대기열을 비운다')
    v = filled(); v.morder[(1, 0)] = 1; fire(v, tick); check(q(v, 0) == [] and len(q(v, 2)) == 2 and v.orders == [], '원본 명령(따라와 등): 이동 명령이 달라지면 비운다')
    v = filled(); v.opos[(1, 2)] = (10.0, 10.0, 0.0); fire(v, tick); check(q(v, 2) == [] and len(q(v, 0)) == 2, '원본 지도 클릭·원본 고수: 명령 위치가 옮겨지면 비운다')
    v = filled(); v.opos[(1, 2)] = (51.5, 61.0, 0.0); fire(v, tick); check(len(q(v, 2)) == 2, f'명령 위치가 {R.Q_EPS} cm 안에서 흔들리면 그대로')
    v = scene((0,)); click(v, 50, 60); v.opos[(1, 0)] = (62.0, 60.0, 0.0); click(v, 80, 20, shift=True); fire(v, tick); fire(v, tick)
    check(len(q(v, 0)) == 2, 'PoP 대형이 옆으로 옮겨 둔 명령 위치는 처음 볼 때 적어 두므로 새 명령으로 보지 않는다')
    v = filled(); v.dead = {i for i in v.body if v.div.get(i) == 0 and i != v.player}; fire(v, tick); check(q(v, 0) == [] and len(q(v, 2)) == 2, '병사가 없는 대형은 비운다')
    # 줄 세우기: 대형마다 제 줄 가운데, 도착하면 붙잡은 줄로
    v = scene(n=5); click(v, 50, 60); fire(v, tick); v.orders = []; v.msgs = []; before = dict(v.g)
    click(v, 10, 80, shift=True, drag=(0, 90)); click(v, 10, -80, shift=True)
    g0, g2 = [300 + j for j in range(5)], [500 + j for j in range(5)]; lay = layout([g0, g2], 10.0, 80.0, 45.0)
    cen = {k: [sum(lay[i][c] for i in g) / 5 for c in (0, 1)] for k, g in ((0, g0), (2, g2))}
    ok = all(len(q(v, k)) == 3 and q(v, k)[1][0] == L and abs(q(v, k)[1][1] - cen[k][0]) < 0.03 and abs(q(v, k)[1][2] - cen[k][1]) < 0.03 for k in (0, 2))
    check(ok and v.orders == [] and v.scripted == {} and all(v.g.get(f'rtc_{p}{k}', 0) == before.get(f'rtc_{p}{k}', 0) for p in ('cx', 'cy', 'cw', 'pk') for k in (0, 2)) and not v.g.get('rtc_bh')
          and v.msgs == [Q['q_add']] * 2, f'Shift+끌기: 함께 고른 대형마다 제 줄 가운데를 쌓기만 한다 {q(v, 0)} {q(v, 2)}')
    move(v, 0, 50, 60); fire(v, tick)
    check(v.g['rtc_bh'] == 1 and v.g['rtc_cw0'] == 4500 and v.orders[0] == ('order', 1, 0, R.ORD_STAND)
          and all(v.scripted[i][1] == 'attack' and abs(v.scripted[i][0][0] - lay[i][0]) < 0.03 and abs(v.scripted[i][0][1] - lay[i][1]) < 0.03 for i in g0) and not any(i in v.scripted for i in g2),
          '줄 세우기 차례: 도착한 대형 0만 끈 방향으로 줄 자리에 붙잡는다')
    fire(v, trig[12]); fire(v, tick); check(len(q(v, 0)) == 2 and v.g['rtc_bh'] == 1, '가는 동안 그대로')
    for i in g0:
        v.body[i].o = [lay[i][0] + 1, lay[i][1], 0.0]
    v.orders = []; fire(v, tick); fire(v, trig[12])
    check(v.orders == [('order', 1, 0, 0), ('pos', 1, 0, (10.0, -80.0, 0.0))] and q(v, 0) == [(M, 10, -80)] and v.g['rtc_bh'] == 0 and not any(i in v.scripted for i in g0),
          f'줄 자리에 닿으면 다음 이동을 내고 붙잡은 줄을 푼다 {v.orders}')
    if R.DECOY:
        v = scene((0,), n=5); d = v.g['rtc_dec']; v.div[d] = 0; click(v, 50, 60); fire(v, tick); click(v, 10, 80, shift=True, drag=(0, 90)); c = q(v, 0)[1][1:]
        for i in (d, *g0):
            v.body[i].o = [50.0, 60.0, 0.0]
        fire(v, tick); lay = layout([sorted([d, *g0])], 10.0, 80.0, 45.0)
        check(d in v.scripted and all(abs(v.scripted[i][0][0] - lay[i][0]) < 0.03 and abs(v.scripted[i][0][1] - lay[i][1]) < 0.03 for i in (d, *g0)) and abs(c[0] - 10) < 0.03 and abs(c[1] - 80) < 0.03,
              f'대역이 든 대형: 대역도 한 명으로 줄에 선다 {c}')
    v = scene((0,)); click(v, 10, 20, drag=(0, 30)); click(v, 60, 60, shift=True)
    check(q(v, 0)[0][0] == L and len(q(v, 0)) == 2 and v.g['rtc_bh'] == 1, '그냥 끌기: 바로 내고 줄 세우기 하나를 적는다, 그 뒤에 쌓인다')
    key(v, R.K_B); fire(v, tick)
    if stand:
        check(q(v, 0) == [] and v.g['rtc_bh'] == 1 and v.aslot[v.player, R.KD.S_BO] == R.ORD_STAND + 1
              and all(v.aslot[i, R.SLOT_TK] == 1 and v.scripted[i] == (tuple(v.body[i].o), 'attack', 1)
                      for i in range(300, 304)),
              '정지 키: 줄과 대기열을 취소하고 전원이 현재 자리에서 방어한다')
    else:
        check(q(v, 0) == [] and v.g['rtc_bh'] == 0, '정지 키: 줄도 풀고 대기열도 비운다')
    v = scene((0,)); click(v, 10, 20, drag=(0, 30)); click(v, 60, 60, shift=True); v.morder[(1, 0)] = 1; fire(v, trig[12]); fire(v, tick)
    check(q(v, 0) == [], '붙잡은 줄이 원본 명령으로 풀리면 비운다')
    # 배치 중에는 Shift를 눌러도 배치
    v = scene((0,)); v.g.update(rtc_dep=2, rtc_dx=0, rtc_dy=0, rtc_dr=5000); click(v, 10, 10, shift=True); check(v.msgs == [Q['dep_moved']] and q(v, 0) == [], '배치 중 Shift+클릭: 배치만 한다')
    v = scene((0,)); v.listen = set(); click(v, 10, 10, shift=True); check(v.msgs == [Q['v_none']], '고른 대형이 없으면 알림만')
    # 깃발과 경로
    first = R.ARROW_N + 1; S = R.Q_SETS; D = R.Q_DOTS

    def drawn(v):
        b = v.g['rtc_aw0'] + first
        flags = [(v.ovl[b + i]['text'], v.ovl[b + i]['pos']) for i in range(S) if v.ovl[b + i]['overlay_set_display' if 'overlay_set_display' in v.ovl[b + i] else 'display'] == 1]
        return flags, [v.ovl[b + S + i]['pos'] for i in range(S * D) if v.ovl[b + S + i].get('display') == 1]

    def look(v):
        v.down = set(); frames(v, run, MK_EVERY + 1); return drawn(v)
    v = scene((0,)); b = v.g['rtc_aw0'] + first
    check(all(v.ovl[b + i]['kind'] == 'create_text_overlay' for i in range(S)) and all(v.ovl[b + S + i]['kind'] == 'create_mesh_overlay' for i in range(S * D))
          and drawn(v) == ([], []) and first_card(v) == b + S + S * D, f'깃발 {S}개와 점 {S * D}개: 화살표 바로 뒤에 숨긴 채, 그 바로 뒤가 부대 카드')
    v.g.update(rtc_px=0, rtc_py=-2000, rtc_pz=3000, rtc_yaw=0, rtc_pitch=-4500)
    put(v, 900, (0, 0), 0)
    click(v, 5, 10); check(look(v) == ([], []), '기다리는 명령이 없으면 그리지 않는다(지금 명령은 원래 표식)')
    click(v, 10, 20, shift=True); click(v, -8, 15, shift=True); key(v, R.K_V, shift=True); fl, dots = look(v)
    check([t for t, _ in fl] == ['[1] 1번째', '[1] 2번째', '[1] 3번째 돌격'] and fl[2][1] == (fl[1][1][0], fl[1][1][1] - R.LABEL_DY) and len(dots) == 3 * D,
          f'고른 대형: 차례 번호 깃발, 돌격은 앞 자리 아래 줄, 구간 3개의 점 {fl} {len(dots)}')
    P_ = lambda x, y: [round(c * 1000) for c in screen(v.cam, (x, y, R.ORDER_Z / 100))]  # noqa: E731
    check(all(abs(a - b_) <= 2 for a, b_ in zip(fl[0][1], P_(10, 20))) and any(abs(p[0] - P_(6, 12)[0]) <= 2 and abs(p[1] - P_(6, 12)[1]) <= 2 for p in dots), '깃발은 그 지면, 점은 두 자리 사이(1/5)')
    v.listen = set(); frames(v, run, 1); check(drawn(v) == ([], []), '고르지 않은 대형의 것은 숨긴다')
    v.listen = {0}; v.g['rtc_mark'] = 0; check(look(v) == ([], []), '화면 표식을 끄면 그리지 않는다')
    v = scene((0, 2)); v.g.update(rtc_px=0, rtc_py=-2000, rtc_pz=3000, rtc_yaw=0, rtc_pitch=-4500); click(v, 5, 10); click(v, 10, 20, shift=True); fl, dots = look(v)
    check([t for t, _ in fl] == ['[1] 1번째', '[3] 1번째'] and fl[1][1] == (fl[0][1][0], fl[0][1][1] + R.LABEL_DY), f'같은 자리의 두 대형: 깃발을 한 줄 위로 {fl}')
    v = scene(tuple(range(9)), n=1); v.g.update(rtc_px=0, rtc_py=-2000, rtc_pz=3000, rtc_yaw=0, rtc_pitch=-4500)
    for i in range(R.QMAX):
        click(v, 5 - i, 10 + i, shift=True)
    fl, dots = look(v); check(len(fl) == 3 * (R.QMAX - 1) and len(dots) <= S * D and all(len(q(v, k)) == R.QMAX for k in range(9)), f'아홉 대형이 가득 차도 앞의 세 대형까지만 그린다 깃발 {len(fl)} 점 {len(dots)}')
    nx = fresh(mod, trig); check(all(q(nx, k) == [] for k in range(9)), '다음 전투는 빈 대기열')


def frames(vm, run, n, dt=16):
    for _ in range(n):
        vm.settle(); vm.time += dt; vm.exec(run); vm.clicked = set()


def first_card(v):
    """부대 카드의 첫 오버레이 번호(화살표·대기열 깃발과 점 바로 뒤)."""
    return v.g['rtc_aw0'] + UN.first(R)


def tab_at(group):
    return R.BTN_XS[group - 1] + R.BTN_W // 2, R.BTN_Y + R.BTN_H // 2


def open_form(v, run):
    if v.aslot.get((v.player, R.OD.S_GROUP)) != R.OD.FORM:
        old = v.mouse
        v.mouse = tab_at(2)
        lclick(v, run)
        v.mouse = old


def btn_at(i):
    _, x, y, w = [r for r in R.OD.rects(2) if r[0] is not None][i]
    return x + w // 2, y + 16


def lclick(vm, run, drag=None):
    """왼쪽 버튼을 누른 프레임, (drag = (마우스, 광선)이면 끌어 간 프레임), 뗀 프레임. 행동은 뗄 때(누른 자리에서)."""
    vm.clicked = {R.K_LMB}; vm.down = {R.K_LMB}; frames(vm, run, 1)
    if drag:
        vm.mouse, vm.ray = drag; frames(vm, run, 1)
    vm.down = set(); frames(vm, run, 1)


def stash_of(vm):
    """숨긴 몸이 있어야 할 (x, y, z): 살아 있는 대역(말을 탔으면 말이 아닌 대역 자리) 아래, 없으면 원래 자리 아래, 지면 50 m 밑."""
    d = vm.g.get('rtc_dec', -1)
    if d >= 0 and d in vm.body and d not in vm.dead:
        x, y = vm.body[d].o[:2]
    else:
        x, y = vm.g['rtc_hx'] / 100, vm.g['rtc_hy'] / 100
    return (x, y, vm.ground(x, y) - R.STASH_DEPTH / 100)


def at_stash(vm, i):
    return all(abs(a - b) < 0.02 for a, b in zip(vm.body[i].o, stash_of(vm)))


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


def div_guard(ops):
    """시험 쪽 독립 구현: 'agent_set_division A X'(와 바로 뒤의 슬롯 46 줄)를 '정한 대형이 없는 병사만' 블록으로 감싼다. 슬롯 46에서 막 읽은 값으로 되돌리는 줄은 그대로. (새 목록, 감싼 수)"""
    t = chr(10).join(ops) + chr(10); n = [0]

    def wrap(m):
        n[0] += 1; return f'try_begin\nagent_slot_eq {m[2]} 1223 0\n{m[1]}end_try\n'
    t = re.sub(r'(?<!SKIP )(agent_set_division (\S+) (\S+)\n(?:agent_set_slot \2 46 \3\n)?)', wrap, re.sub(r'(agent_get_slot (\S+) (\S+) 46\n)(?=agent_set_division \3 \2\n)', r'\1SKIP ', t)).replace('SKIP ', '')
    return t.split(chr(10))[:-1] if ops else [], n[0]


def card_tests(mod, cam, run, trig, *, surface=False):
    """부대 카드(rtc_units.py): 고르기 공통 스크립트, 세기, 카드·설명 칸, 마우스, 표식 가림, 끔."""
    Q = R.Q; T = dict(R.TEXTS); down = lambda x, y: ((x, y, 30.0), (0.0, 0.0, -1.0))  # noqa: E731
    cen = lambda k: (UN.CARD_X + UN.CARD_W // 2, UN.CARD_Y - UN.CARD_DY * k + UN.CARD_H // 2)  # noqa: E731

    def put(v, i, xy, div, trp=0, team=1, gear=(), z=0.0):
        q = Pos(); q.o = [xy[0], xy[1], z]; v.body[i] = q; v.teams[i] = team; v.div[i] = div; v.atrp[i] = trp
        for k, (it, ty) in enumerate(gear):
            v.gearof[(i, k)] = it; v.itype[it] = ty

    def scene(files=None):
        v = VM(mod); v.files = files or {}; v.time = 1000; v.g['deathcam_on'] = 0; v.body = {v.player: Pos()}; v.exec(trig[0][1]); v.exec(cam[-60.0])
        v.ray = down(10.0, 20.0); v.msgs = []; v.orders = []; return v
    ov = lambda v, k, j: v.ovl[first_card(v) + UN.CARD_OV * k + j]  # noqa: E731
    line = lambda v, k, i: ov(v, k, UN.O_LINE + i)  # noqa: E731
    texts = lambda v, k: [line(v, k, i)['text'] if line(v, k, i).get('display') == 1 else None for i in range(4)]  # noqa: E731
    fires = lambda v, k: line(v, k, 4)['text'] if line(v, k, 4).get('display') == 1 else None  # noqa: E731
    icon = lambda v, k: [UN.ICONS[j] for j in range(UN.NICON) if ov(v, k, UN.O_IC + j).get('display') == 1]  # noqa: E731
    tip0 = lambda v: first_card(v) + UN.CARD_OV * 9  # noqa: E731
    tov = lambda v, j: v.ovl[tip0(v) + j]  # noqa: E731
    seen = lambda v, j: tov(v, j)['text'] if tov(v, j).get('display') == 1 else None  # noqa: E731
    rows = lambda v: [(seen(v, UN.T_ROW + 3 * i + 1), seen(v, UN.T_ROW + 3 * i + 2)) for i in range(UN.ROWS) if seen(v, UN.T_ROW + 3 * i + 1)]  # noqa: E731
    kb = lambda v, k: (setattr(v, 'mouse', (UN.KB_X + UN.KB_W // 2, cen(k)[1])), lclick(v, run), setattr(v, 'mouse', (500, 375)), frames(v, run, 1))  # noqa: E731
    look = lambda v, n=20: frames(v, run, n)  # noqa: E731
    P = lambda v, s: v.aslot.get((v.player, s), 0)  # noqa: E731

    # 고르기: 숫자 키·가운데 클릭·카드가 같은 결과
    def by_key(v, k, ctrl):
        v.clicked = {R.K_DIGIT[k]}; v.down = {R.K_LCTRL} if ctrl else set(); frames(v, run, 1); v.down = set()

    def by_card(v, k, ctrl):
        v.mouse = cen(k); v.clicked = {R.K_LMB}; v.down = {R.K_LMB} | ({R.K_LCTRL} if ctrl else set()); frames(v, run, 1); v.down = set(); frames(v, run, 30); v.mouse = (500, 375)

    def by_mid(v, k, ctrl):
        c = v.cam; f = c.axis(1); t = -c.o[2] / f[2]; at = [c.o[j] + f[j] * t for j in range(3)]; b = {i: p for i, p in v.body.items() if i != v.player}
        for i in b:
            v.body.pop(i)
        put(v, 900, at[:2], k); v.mouse = (500, 375); v.down = {R.K_MMB} | ({R.K_LCTRL} if ctrl else set()); frames(v, run, 1)
        v.down = {R.K_LCTRL} if ctrl else set(); frames(v, run, 1); v.down = set(); v.body.pop(900); v.body.update(b)
    seq = [(1, 0, {1}), (3, 1, {1, 3}), (5, 1, {1, 3, 5}), (3, 1, {1, 5}), (1, 1, {5}), (5, 1, set()), (2, 1, {2}), (4, 0, {4}), (4, 0, {4})]
    for nm, how in (('숫자 키', by_key), ('부대 카드', by_card), ('가운데 클릭', by_mid)):
        v = scene(); v.listen = set(); got = []
        for k, ctrl, _ in seq:
            how(v, k, ctrl); got.append(set(v.listen))
        check(got == [w for _, _, w in seq] and v.orders == [], f'고르기({nm}): 이것만·Ctrl 더하기·Ctrl 빼기, 명령은 나가지 않는다 {got}')
        v.listen = {9}; how(v, 2, 1); check(v.listen == set(range(9)) - {2}, f'전체에서 Ctrl로 하나 빼기({nm}) {v.listen}')

    # 세기: 한 번에 인원·병종·도주·대역·임시·무장
    SW, SP, BW, XB, HB = (701, 2), (702, 4), (703, 8), (704, 9), (705, 8)
    v = scene(); n = 200
    for trp, cnt, gear in ((50, 6, (SW,)), (51, 4, (SW,)), (52, 4, (SP,)), (53, 3, (SW,)), (54, 2, (SW,)), (55, 1, (SW,)), (56, 1, (SW,))):
        for _ in range(cnt):
            put(v, n, (n - 200.0, 40.0), 0, trp, gear=gear); n += 1
    for i in range(2):
        put(v, n, (0.0, 50.0), 0, 60); v.routed.add(n); n += 1
    put(v, n, (0.0, 50.0), 0, 60); v.aslot[(n, R.SLOT_ROUT)] = 1; n += 1                      # PoP 도주 슬롯
    put(v, n, (0.0, 50.0), 11, 61); v.aslot[(n, R.SLOT_DIV)] = 0; tmp = n; n += 1              # 엔진의 임시 병과
    put(v, n, (0.0, 50.0), 0, 62); v.dead.add(n); n += 1                                       # 죽은 병사
    put(v, n, (0.0, 50.0), 0, 63, team=2); n += 1                                              # 적
    for i in range(3):
        put(v, n, (5.0, 60.0), 1, 70, gear=(SW, BW)); n += 1
    put(v, n, (5.0, 60.0), 2, 71, gear=(SP,)); v.horses[n] = 800; v.body[800] = Pos(); n += 1
    put(v, n, (5.0, 60.0), 3, 72, gear=(SP, HB)); v.horses[n] = 801; v.body[801] = Pos(); n += 1
    put(v, n, (5.0, 60.0), 4, 73, gear=(BW,)); v.heroes.add(73); n += 1
    put(v, n, (5.0, 60.0), 5, 74, gear=(XB,)); n += 1
    put(v, n, (5.0, 60.0), 6, 75, gear=(SP,)); n += 1
    v.morder = {(1, 0): 0, (1, 1): 1, (1, 2): 2, (1, 3): 11, (1, 4): 14, (1, 5): 5, (1, 6): 6}; v.hold = {(1, 1): 1}; v.listen = {1}
    dec = v.g['rtc_dec']
    if R.DECOY:
        v.div[dec] = 0; v.atrp[dec] = R.DECOY_TRP
    look(v); men = 21 + (1 if R.DECOY else 0)
    check(texts(v, 0) == ['1 C0', f'{men}', '7종', '고수'] and fires(v, 0) is None, f'카드 0: 대역은 인원에만, 도주·임시·죽음·적은 빼고 병종 7 {texts(v, 0)}')
    check([texts(v, k)[3] for k in range(1, 7)] == ['따라옴', '돌격', '정지', '후퇴', '전진', '물러남'], f'카드의 이동 명령 {[texts(v, k)[3] for k in range(1, 7)]}')
    check((texts(v, 1)[1:3], fires(v, 1)) == (['3', '1종'], '사격중지') and line(v, 1, 4)['overlay_set_color'] == UN.FIRE_INK, f'사격 중지 명령 {texts(v, 1)} {fires(v, 1)}')
    v.g['rtc_vm1'] = 1; v.g['rtc_vm2'] = 2; look(v); check((fires(v, 1), fires(v, 2)) == ('수동사격', '자동사격'), '일제 사격 방식이 사격 중지보다 먼저')
    check([icon(v, k) for k in range(9)] == [['u_inf'], ['u_bow'], ['u_cav'], ['u_hbow'], ['u_hero'], ['u_xbow'], ['u_spear'], [], []], f'병과 그림: 가장 많은 무장 {[icon(v, k) for k in range(9)]}')
    check(texts(v, 7) == ['8 C7', None, None, '비어 있음'] and fires(v, 7) is None and line(v, 7, 0)['overlay_set_color'] == UN.DIM, f'빈 대형 카드는 흐리게 {texts(v, 7)}')
    check([ov(v, k, 0)['display'] for k in range(9)] == [0, 1] + [0] * 7 and line(v, 1, 0)['overlay_set_color'] == line(v, 0, 0)['overlay_set_color'] == R.HINT_INK, '선택 카드만 청록 띠, 이름은 흰색')
    sel0 = set(v.listen); v.listen = {7}; look(v); check([line(v, 7, i)['overlay_set_color'] for i in (0, 3)] == [R.HINT_INK] * 2, '빈 대형도 고르면 흰 글'); v.listen = sel0; look(v)
    check(UN.ICON_AT[0] + UN.ICON_AT[2] * 0.7 < min(x for i, (x, _) in enumerate(UN.L_POS) if i != 2) and UN.ICON_AT[1] + UN.ICON_AT[2] <= UN.CARD_H, '병과 그림은 글 왼쪽 칸에 따로 있다')
    ys = [ov(v, k, 1)['pos'] for k in range(9)]; check(ys == [(UN.CARD_X, UN.CARD_Y - UN.CARD_DY * k) for k in range(9)] and (ys[0][1] + UN.CARD_H, ys[8][1], UN.CARDS[2]) == (354, 14, 996), f'카드는 오른쪽 아래 끝의 세로 줄, 첫 카드가 위 {ys[0]}~{ys[8]}')
    v.clicked = {R.K_DIGIT[4]}; frames(v, run, 2); check([ov(v, k, 0)['display'] for k in range(9)] == [0] * 4 + [1] + [0] * 4, '고르기가 바뀌면 다음 프레임에 카드도 바뀐다')
    v.g['rtc_bh'] = 1 << 2; look(v); check(texts(v, 2)[3] == '줄세움', '붙잡은 줄은 줄세움')
    # 대기 수: 대기열의 첫 항목은 실행 중이라 세지 않는다
    got = []
    for c in (0, 1, 2, 5):
        v.aslot[(v.player, R.QB + R.QW * 4)] = c; look(v); got.append(texts(v, 4)[3])
    check(got == ['후퇴', '후퇴', '후퇴 +1', '후퇴 +4'], f'대기 수: 항목 0·1·2·5개 {got}'); v.aslot[(v.player, R.QB + R.QW * 4)] = 0
    # 화살표와 병종 수는 같은 탭 안 한 줄이다. 빈 부대 자리는 뒤쪽 전장 클릭을 흡수한다.
    check(UN.KB_X == R.SP.BTN_X[0] and UN.KB_X + UN.KB_W < UN.CARD_X and UN.KB_X > UN.TIP_X + UN.TIP_W,
          '병종 탭은 편성 버튼과 왼쪽 끝을 맞추고 목록과 카드에 닿지 않는다')
    check(all(ov(v, k, UN.O_KT)['pos'][1] == line(v, k, 2)['pos'][1] and
              ov(v, k, UN.O_KT)['overlay_set_size'] == line(v, k, 2)['overlay_set_size'] == (UN.SZ_K, UN.SZ_K)
              for k in range(9)), '화살표와 병종 수의 기준선과 크기가 같다')
    check(all(ov(v, k, j)['display'] == int(k < 7) for k in range(9) for j in (UN.O_KB, UN.O_KT, UN.O_LINE + 2)),
          '병력이 있는 카드만 탭 배경, 화살표, 병종 수를 표시한다')
    for k in (0, 7):
        for x in (UN.KB_X, UN.KB_X + UN.KB_W - 1):
            v.run_script('rtc_ui_zone', x, cen(k)[1])
            check(v.regs[0] == (R.KD.Z_K if k == 0 else 4), f'병종 탭 양 끝과 빈 자리 판정 {k} {x}')
    # 병종 목록은 병종 탭으로 열고 닫는다
    v.mouse = cen(0); frames(v, run, 60); check(tov(v, 0).get('display') == 0 and P(v, UN.S_TIP) == 0, '카드에 마우스를 올려도 아무것도 뜨지 않는다')
    sel0 = set(v.listen); kt = lambda k: ov(v, k, UN.O_KT)  # noqa: E731
    v.orders = []; v.msgs = []; kb(v, 0); foot0 = seen(v, UN.T_FOOT)
    want = [('병종50', '6명'), ('병종51', '4명'), ('병종52', '4명'), ('병종53', '3명'), ('병종54', '2명'), ('병종55', '1명'), ('병종56', '1명')]
    check(rows(v) == want and seen(v, UN.T_HEAD) == f'1 C0   {men}명  7종' and foot0 == f'도주 3명   {"대역 1명   " if R.DECOY else ""}임시 1명', f'병종 목록: 모든 병종과 인원, 도주·대역·임시 {seen(v, UN.T_HEAD)} {rows(v)} {foot0}')
    look(v); check((kt(0)['text'], kt(1)['text']) == ('>', '<') and v.listen == sel0 and v.orders == v.msgs == [], '열린 카드는 >, 고르기와 명령은 그대로')
    b = tov(v, 0); hgt = 9 * UN.TIP_DY + UN.TIP_PAD; y0 = UN.CARD_Y + UN.CARD_H - hgt; ry = [tov(v, UN.T_ROW + 3 * i)['pos'][1] for i in range(7)]
    check(b['pos'] == (UN.TIP_X, y0) and b['overlay_set_size'] == (UN.TIP_W * 50, hgt * 50) and ry == [y0 + 4 + UN.TIP_DY * (7 - i) for i in range(7)], f'목록의 자리: 위 끝이 카드와 같다 {b["pos"]} {ry}')
    for i in list(v.body):
        if v.atrp.get(i) == 50:
            v.dead.add(i)
    look(v); check(rows(v) == want[1:] and seen(v, UN.T_HEAD) == f'1 C0   {men - 6}명  6종' and texts(v, 0)[2] == '6종', f'죽으면 다음 세기에 빠진다 {rows(v)}')
    kb(v, 8); check(P(v, UN.S_TIP) == 1, '빈 대형의 << 는 아무 일도 없다')
    for i in range(8):
        put(v, 700 + i, (0.0, 30.0), 8, 80 + i)
    look(v); kb(v, 8); look(v); check(len(rows(v)) == 8 and seen(v, UN.T_HEAD) == '9 C8   8명  8종' and seen(v, UN.T_FOOT) is None and tov(v, 0)['pos'][1] == UN.TIP_YMIN == 84 and (kt(0)['text'], kt(8)['text']) == ('<', '>'), f'다른 병종 탭을 누르면 그 부대로 바뀐다, 아래 카드의 목록은 고른 대형 줄 위에서 멈춘다 {tov(v, 0)["pos"]}')
    for i in range(8):
        v.body.pop(700 + i)
    look(v); check(P(v, UN.S_TIP) == 0 and tov(v, 0)['display'] == 0 and rows(v) == [], '부대에 사람이 없어지면 닫힌다')
    kb(v, 0); kb(v, 0); check(P(v, UN.S_TIP) == 0 and rows(v) == [], '다시 누르면 닫힌다'); kb(v, 0)
    # 대형을 옮긴 병사: 새 대형에서 세고 옛 대형에서 뺀다
    a = next(i for i in v.body if v.atrp.get(i) == 55); v.div[a] = 7; look(v); check(texts(v, 7)[1:3] == ['1', '1종'] and texts(v, 0)[2] == '5종', f'대형을 옮긴 병사 {texts(v, 7)} {texts(v, 0)}')
    v.div[tmp] = 0; look(v); check('임시' in foot0 and '임시' not in (seen(v, UN.T_FOOT) or ''), '임시 병과에서 돌아오면 제 대형으로 센다'); kb(v, 0)
    # 목록이 가득 차도 인원은 맞다
    v2 = scene()
    for i in range(UN.TMAX + 7):
        put(v2, 300 + i, (i / 10, 40.0), 0, 500 + i)
    v2.div[v2.g['rtc_dec']] = 8; look(v2); kb(v2, 0)
    check(texts(v2, 0)[1] == f'{UN.TMAX + 7}' and seen(v2, UN.T_HEAD) == f'1 C0   {UN.TMAX + 7}명  {UN.TMAX}종' and len(rows(v2)) == UN.ROWS, f'병종이 {UN.TMAX}종을 넘어도 인원은 맞다 {seen(v2, UN.T_HEAD)}')
    v2.mouse = (450, 350); v2.clicked = {R.K_WDN}; frames(v2, run, 2)
    check(v2.aslot[v2.player, R.Z_DIST] > 0, 'Z09 목록으로 옮기기 직전 전장 줌 진행 중')
    got = []
    for _ in range(20):
        got.append(seen(v2, UN.T_FOOT)); v2.mouse = (UN.TIP_X + 50, 200); v2.clicked = {R.K_WDN}; a = v2.g['rtc_pz']; frames(v2, run, 2)
    check(got[:2] == ['1-14 / 60  다음   목록 밖 7명', '4-17 / 60  다음   목록 밖 7명'] and got[-1] == f'{UN.TMAX - 13}-{UN.TMAX} / 60  처음   목록 밖 7명' and a == v2.g['rtc_pz'] and rows(v2)[-1][0] == f'병종{500 + UN.TMAX - 1}', f'목록 위 휠: 세 줄씩 넘기고 끝에서 멈춘다, 카메라는 그대로 {got[:2]} {got[-1]} {rows(v2)[-1]}')
    v2.clicked = {R.K_WUP}; frames(v2, run, 2); check(seen(v2, UN.T_FOOT) == f'{UN.TMAX - 16}-{UN.TMAX - 3} / 60  다음   목록 밖 7명', f'끝에서 위로 굴리면 바로 올라간다 {seen(v2, UN.T_FOOT)}')
    got = []
    for _ in range(UN.TMAX // UN.ROWS + 2):
        v2.clicked = set(); v2.mouse = (UN.TIP_X + 50, P(v2, UN.S_TIPY) + UN.TIP_PAD // 2 + 4); frames(v2, run, 1); v2.clicked = {R.K_LMB}; frames(v2, run, 1); v2.clicked = set(); look(v2)
        got.append(int(seen(v2, UN.T_FOOT).split('-')[0]))
    check(got[:3] == [UN.TMAX - 13, 1, 15], f'맨 아래 줄 클릭: 다음 쪽, 끝이면 처음으로 {got}')
    check(not any(UN.S_END <= k[1] < R.SP.S_W for k in v2.aslot if k[0] == v2.player), '병종 목록은 정한 슬롯 안에만 쓴다')
    # 병사는 세는 주기마다 한 번만 돈다
    v3 = scene(); cnt = [0]; orig = v3.scripts['rtc_count']; k = orig.index('try_for_agents :l1'); check(sum(x.startswith('try_for_agents') for x in orig) == 1 and not any(x.startswith('try_for_agents') for n in ('rtc_marks', 'rtc_cards', 'rtc_tip') for x in v3.scripts[n]), '병사를 도는 곳은 rtc_count 하나')
    v3.scripts = dict(v3.scripts, rtc_count=orig[:k] + ['val_add reg60 1'] + orig[k:]); v3.regs[60] = 0; frames(v3, run, 63); check(9 <= v3.regs[60] <= 12, f'1초에 {v3.regs[60]}번 센다(프레임 63번)')

    # 카드 위 마우스
    v = scene({Q['cfg']: {Q['k_nomark']: 1}}); put(v, 20, (30.0, 80.0), 2, 70, z=0.0); put(v, 21, (34.0, 84.0), 2, 70); v.listen = {0}; look(v)
    check(v.g['rtc_mark'] == 0 and texts(v, 2)[1] == '2', f'화면 표식을 꺼도 카드는 센다 {texts(v, 2)}')
    st0 = (v.g['rtc_yaw'], v.g['rtc_pitch'], v.cam.o[2]); v.msgs = []
    by_card(v, 2, 0); check(v.listen == {2} and v.orders == [] and v.msgs == [] and v.cam.o[2] == st0[2], '카드 클릭: 고르기만, 지면 명령·알림·카메라 이동 없음')
    v.mouse = (UN.CARD_X + 20, UN.CARD_Y - 1); o = v.cam.o[:]; lclick(v, run); check(v.listen == {2} and v.orders == [] and v.msgs == [], '카드 사이 틈 클릭: 아무 일도 없다')
    v.mouse = cen(1); lclick(v, run, drag=((500, 375), down(0.0, 30.0))); check(v.listen == {1} and v.orders == [] and v.msgs == [], '카드에서 끌어 지면에 놓아도 명령이 아니다')

    def dbl(v, k, gap=10, ctrl=False):
        v.mouse = cen(k)
        for _ in range(2):
            v.clicked = {R.K_LMB}; v.down = {R.K_LMB} | ({R.K_LCTRL} if ctrl else set()); frames(v, run, 1); v.down = set(); frames(v, run, gap)
        v.mouse = (500, 375); frames(v, run, 1)
    frames(v, run, 30); dbl(v, 2); sc = screen(v.cam, [32.0, 82.0, 0.0])
    check(abs(sc[0] - 0.5) < 0.01 and abs(sc[1] - 0.375) < 0.01 and (v.g['rtc_yaw'], v.g['rtc_pitch']) == st0[:2] and abs(v.cam.o[2] - st0[2]) < 0.05 and v.listen == {2},
          f'두 번 클릭: 그 대형이 화면 가운데 {[round(x, 3) for x in sc]}, 방향·높이 그대로')
    for nm, arg in (('느린 두 번(0.5초)', dict(gap=30)), ('Ctrl을 누른 두 번', dict(ctrl=True))):
        v.g.update(rtc_px=0, rtc_py=0); frames(v, run, 30); dbl(v, 2, **arg); check((v.g['rtc_px'], v.g['rtc_py']) == (0, 0), f'{nm}: 카메라는 그대로')
    frames(v, run, 30); dbl(v, 8); check((v.g['rtc_px'], v.g['rtc_py']) == (0, 0) and v.listen == {8}, '빈 대형 두 번 클릭: 고르기만')
    v.g.update(rtc_pitch=1000); frames(v, run, 30); dbl(v, 2); check(math.dist(v.cam.o[:2], (32.0, 82.0)) < 100, f'하늘을 보던 카메라도 멀리 가지 않는다 {math.dist(v.cam.o[:2], (32.0, 82.0)):.1f} m'); v.g.update(rtc_pitch=R.PITCH0)
    # 휠·가운데·오른쪽 버튼
    keep = lambda: (v.g['rtc_px'], v.g['rtc_py'], v.g['rtc_pz'], v.g['rtc_yaw'], v.g['rtc_pitch'])  # noqa: E731
    v.g.update(rtc_px=0, rtc_py=0); v.mouse = cen(3); frames(v, run, 2); a = keep()
    for k in (R.K_WUP, R.K_WDN):
        v.clicked = {k}; frames(v, run, 1)
    check(keep() == a and not v.aslot[v.player, R.Z_DIST], '카드 위 휠: 카메라 높이 그대로')
    v.mouse = (500, 375); frames(v, run, 1); v.clicked = {R.K_WUP}; frames(v, run, 2, 90)
    check(keep() != a and v.aslot[v.player, R.Z_DIST] < 0, '카드 밖 휠은 감속 이동')
    frames(v, run, 1, 90)
    v.mouse = cen(3); frames(v, run, 2); a = keep(); sel0 = set(v.listen); v.down = {R.K_MMB}; frames(v, run, 1); v.mouse = (600, 500); frames(v, run, 2); v.down = set(); frames(v, run, 1)
    check(keep() == a and v.listen == sel0 and v.g['rtc_mdn'] == 0, '카드에서 시작한 가운데 버튼: 끌기도 고르기도 아니다')
    v.mouse = cen(3); frames(v, run, 2); a = keep(); v.clicked = {R.K_RMB}; v.down = {R.K_RMB}; frames(v, run, 1); v.mouse = (500, 400); frames(v, run, 2); check(keep() == a, '카드에서 누른 오른쪽 버튼: 시점이 돌지 않는다')
    v.down = set(); frames(v, run, 1); v.clicked = {R.K_RMB}; v.down = {R.K_RMB}; frames(v, run, 1); v.mouse = (560, 400); frames(v, run, 1); check(keep() != a, '밖에서 누르면 그대로 돈다'); v.down = set(); v.mouse = (500, 375); frames(v, run, 1)

    # 글·점이 화면 요소에 걸리면 숨긴다
    v = scene(); z = lambda x, y, w: (v.run_script('rtc_zone_hit', x, y, w), v.regs[0])[1]  # noqa: E731
    B, C, J, JB = R.BTN_RECT, UN.CARDS, R.SP.BTN_AREA, R.SP
    check([z(C[0] + 60, 246, 5), z(C[0] - 69, 215, 70), z(C[0] - 71, 215, 70), z(C[0] + 60, C[3] + 1, 5), z(C[0] + 60, C[1] - 6, 70), z(C[0] + 60, C[1] - 6, 5), z(B[0] + 20, 30, 5), z(450, 246, 70), z(J[0] + 5, J[1] + 5, 5), z(J[0] - 6, J[1] + 5, 5)] == [1, 1, 0, 0, 1, 0, 1, 0, 1, 0],
          '표식 너비까지 카드·버튼·나누기 버튼과 견준다')
    check(z(500, 620, 5) == 0 and (v.g.update(rtc_dep=2), z(500, 620, 5), z(300, 620, 5), z(300, 655, 5))[1:] == (1, 0, 1), '전투 시작 버튼과 배치 안내 줄은 배치 중에만'); v.g['rtc_dep'] = 0
    v.g.update(rtc_mini=1, g_battle_map_width=200, g_battle_map_height=150); check((z(900, 700, 5), z(700, 700, 5)) == (1, 0), '작은 지도'); v.g['rtc_mini'] = 0
    put(v, 20, (0.0, 40.0), 0, 70); ty = UN.CARD_Y + UN.CARD_H - 10; a = z(UN.TIP_X + 50, ty, 5); look(v); kb(v, 0); hgt = v.aslot[(v.player, UN.S_TIPH)]
    check((a, z(UN.TIP_X + 50, ty, 5), z(UN.TIP_X + 50, UN.CARDS[3] + 1, 5), z(UN.TIP_X + 50, UN.CARDS[3] - hgt - 1, 5), z(UN.TIP_X - 20, ty, 5)) == (0, 1, 0, 0, 0), '병종 목록은 열려 있을 때 그 크기만큼만')

    # 배치 중
    v = scene(); v.g.update(rtc_dep=2, rtc_dx=0, rtc_dy=0, rtc_dr=50000); put(v, 20, (0.0, 40.0), 0, 70); look(v); check(texts(v, 0)[3] == '배치 중', f'배치 중에는 명령 대신 배치 중 {texts(v, 0)}')
    v.msgs = []; v.orders = []; by_card(v, 0, 0); check(v.listen == {0} and v.msgs == [] and v.orders == [], '배치 중 카드 클릭: 고르기만')
    # 대형 버튼: 켜짐, 밝아짐, 간격 글
    v = scene(); bo = lambda i, j: v.ovl[v.g['rtc_bt0'] + UN.BTN_OV * i + j]  # noqa: E731
    for k in (0, 1):
        put(v, 20 + k, (k * 5.0, 40.0), k, 70)
    def state():
        p, g = (v.ovl[v.g['rtc_bt0'] + UN.BTN_OV * 7 + i] for i in (0, 1)); assert p.get('display') == g.get('display') and p['kind'] == 'create_mesh_overlay'; return [i for i in range(7) if bo(i, 0).get('display') == 1], g['text'] if g.get('display') == 1 else None
    open_form(v, run)
    v.listen = set(); look(v); check(state() == ([], '간격 0') and {bo(i, 2)['overlay_set_color'] for i in range(7)} == {UN.DIM}, f'고른 대형이 없으면 버튼 글이 흐리다 {state()}')
    v.listen = {0}; look(v); check(state() == ([], '간격 0') and {bo(i, 2)['overlay_set_color'] for i in range(7)} == {R.HINT_INK}, f'줄 수를 정하지 않았으면 켜진 버튼이 없다 {state()}')
    v.g.update(rtc_rw0=3, rtc_rw1=3, rtc_sl0=1, rtc_sl1=1); got = []
    for lis, upd in (({0}, {}), ({0, 1}, {}), (set(range(9)), {}), ({0, 1}, dict(rtc_rw1=2, rtc_sl1=0)), ({1}, {}), ({1}, dict(rtc_sl1=-1))):
        v.listen = lis; v.g.update(upd); look(v, 2); got.append(state())
    check(got == [([2], '간격 +1')] * 3 + [([], '간격 혼합'), ([1], '간격 0'), ([1], '간격 -1')], f'같은 줄 수만 켜고(빈 대형은 견주지 않는다) 다르면 끈다 {got}')
    v.listen = {0}; v.mouse = btn_at(6); frames(v, run, 1); a = (state()[0], bo(6, 1)['overlay_set_color'], bo(5, 1)['overlay_set_color']); v.clicked = {R.K_LMB}; v.down = {R.K_LMB}; frames(v, run, 1); b = (state(), v.g['rtc_sl0'])
    v.down = set(); v.mouse = (500, 375); frames(v, run, 1); check(a == ([2], UN.HOVER_INK, UN.CARD_INK[0]) and b == (([2, 6], '간격 +2'), 2) and state()[0] == [2] and bo(6, 1)['overlay_set_color'] == UN.CARD_INK[0], f'마우스를 올리면 밝아지고, 산개는 누른 동안만 켜진다 {a} {b}')
    v.mouse = btn_at(0); v.g.update(rtc_pz=3000); a = v.g['rtc_pz']; v.clicked = {R.K_WUP}; frames(v, run, 2); check(v.g['rtc_pz'] == a and not v.aslot[v.player, R.Z_DIST], '버튼 위 휠은 카메라를 움직이지 않는다'); v.mouse = (500, 375)

    # 끔
    v = scene({Q['cfg']: {Q['k_nocard']: 1}})
    if surface:
        check([v.aslot[v.player, k] for k in (6853, 6854)] == [first_card(v), first_card(v)+2],
              '카드 대신 두 지형 버튼과 글자만 이어진다')
    check(v.g['rtc_fl'] & UN.FL_CARD == 0 and max(v.ovl) == first_card(v) - 1 + (4 if surface else 0),
          '부대 카드를 끄면 카드 오버레이를 만들지 않는다')
    put(v, 20, (10.0, 20.0), 0, 70); v.listen = {0}; v.mouse = cen(0); lclick(v, run); check(len(v.orders) > 0 and z(*cen(3), 5) == 0, '끄면 그 자리 클릭은 지면 명령')
    v = scene({Q['cfg']: {Q['k_nocard']: 1, Q['k_nomark']: 1}}); orig = v.scripts['rtc_count']; v.scripts = dict(v.scripts, rtc_count=['val_add reg61 1', *orig]); v.regs[61] = 0; frames(v, run, 20); check(v.regs[61] == 0, '표식과 카드를 모두 끄면 세지 않는다')
    v = scene(); v.alive = False; v.player = -1; frames(v, run, 3); check(True, '플레이어 에이전트가 없어도 멈추지 않는다')

    # 자리: 카드·병종 목록이 다른 화면 요소와 겹치지 않는다(작은 지도는 긴 변 200, 판 +20)
    def apart(a, b):
        return a[2] <= b[0] or b[2] <= a[0] or a[3] <= b[1] or b[3] <= a[1]
    tipr = (UN.TIP_X, UN.TIP_YMIN, UN.TIP_X + UN.TIP_W, UN.CARDS[3]); jb = J; mini = (R.MAP_R - 220, R.MAP_T - 220, R.MAP_R, R.MAP_T); log = (20, 85, 380, 700); hint = (0, 0, 1000, R.SEL_Y + 20); top = (65, R.PLATE_DEP[0], 845, 750)
    bad = [(a, b) for a in ((C[0] - UN.EDGE, C[1] - UN.EDGE, C[2] + UN.EDGE, C[3] + UN.EDGE), tipr) for b in (R.GO_RECT, B, mini, log, top, jb, *([hint] if a is tipr else [])) if not apart(a, b)]
    check(bad == [] and tipr[2] <= C[0] - UN.EDGE and UN.CARD_X - UN.EDGE >= UN.KB_X + UN.KB_W and C[2] + UN.EDGE <= 998 and JB.BTN_X[-1] + JB.BTN_W == C[2], f'카드 줄 {C}·병종 목록 {tipr}: 전투 시작·대형 버튼·나누기 버튼·작은 지도·알림이 가득 찬 왼쪽·힌트와 겹침 {bad}')
    w = lambda s, sz: round(width(s, sz) * HINT_K)  # noqa: E731
    f = lambda q, **k: re.sub(r'[{](\w+)[}]', lambda m: k[m.group(1)], T[q])  # noqa: E731
    kinds = w(f('k_active', reg3='60'), UN.SZ_K); fire = max(w(T[q], UN.SZ_F) for q in ('c_fh', 'c_fm', 'c_fa'))
    rows = [w(f('c_wait', s3=T[o], reg4='4'), UN.SZ) for _, o in UN.ORDERS] + [w(f('c_wait', s3=T[o], reg4='4'), UN.SZ) for o in ('o_line',)] + [w(T[o], UN.SZ) for o in ('o_none', 'c_dep')]      # 배치 중에는 대기열이 쌓이지 않는다
    L = UN.L_POS; men = w('9999', UN.SZ_N)
    check(kinds + w('<', UN.SZ_K) + 7 <= UN.KB_W and L[3][0] + max(rows) + 2 <= L[1][0] - men, f'카드 아랫줄 병종 {kinds}, 명령 {max(rows)}, 인원 {men}')
    check(L[0][0] + UN.NAME_FIRE_W + 2 <= L[4][0] - fire and L[0][0] + UN.NAME_W <= UN.CARD_W, f'카드 윗줄 이름과 사격 {fire}')
    v = scene(); got = []
    for nm in ('보병', '기마 궁수', '이름 없음 1', '쇠뇌병과 척후병들', '중장기병과 중장기병과'):
        v.class_names[0] = nm; v.g['rtc_mkf'] = -1; frames(v, run, 2); o = line(v, 0, 0); got.append((o['overlay_set_size'][0], w(o['text'], o['overlay_set_size'][0])))
    check(got[0][0] == got[1][0] == UN.SZ and all(x <= UN.NAME_W for _, x in got[:4])      # 대역이 있으면 1명, 없으면 빈 부대
         , f'긴 대형 이름은 글을 줄인다(크기, 폭) {got}')
    got = []
    for nm in ('Infantry', 'Archers', 'Cavalry', 'Cav. Archers', 'Companions', 'Fodder', 'Unnamed 1'):
        v.class_names[0] = nm; v.g['rtc_mkf'] = -1; frames(v, run, 2); got.append(line(v, 0, 0)['overlay_set_size'][0])
    check(min(got) >= 500 and got.count(UN.SZ) >= 5, f'게임의 기본 대형 이름은 글이 지나치게 작아지지 않는다 {got}')


def split_tests(mod, cam, run, trig, *, stand=False):
    """나누기·합치기·편성대로(rtc_split.py): 정확한 수, 상태 지우기, 증원, 지키기, 배치 중, 창, 자리."""
    Q = R.Q; T = dict(R.TEXTS); P = lambda v, s: v.aslot.get((v.player, s), 0); keep = next(t for t in trig if 'call_script rtc_un_keep' in t[1] or 'call_script rtc_un_new' in t[1])  # noqa: E731

    def scene(files=None, dep=False):
        v = VM(mod); v.files = files or {}; v.time = 1000; v.live = True; v.g['deathcam_on'] = 0; v.body = {v.player: Pos()}; v.exec(trig[0][1])
        if dep:
            v.g.update(rtc_dep=2, rtc_dx=0, rtc_dy=0, rtc_dr=50000, rtc_dyw0=3000)
        v.exec(cam[-60.0]); v.ray = ((10.0, 20.0, 30.0), (0.0, 0.0, -1.0)); v.msgs = []; v.orders = []
        if R.DECOY and v.g['rtc_dec'] >= 0:
            v.div[v.g['rtc_dec']] = 2; v.atrp[v.g['rtc_dec']] = R.DECOY_TRP
        return v

    def put(v, i, x, div, trp=50, team=1, y=40.0):
        q = Pos(); q.o = [float(x), float(y), 0.0]; v.body[i] = q; v.teams[i] = team; v.div[i] = v.cls[i] = div; v.atrp[i] = trp; v.aslot[(i, R.SLOT_DIV)] = div

    def click(v, x, y):
        v.mouse = (x, y); lclick(v, run); v.mouse = (500, 375); frames(v, run, 8)
    btn = lambda v, i: click(v, SP.BTN_X[i] + SP.BTN_W // 2, SP.BTN_Y + 10)  # noqa: E731
    ctl = lambda v, j: click(v, SP.WX + SP.CTL[j][1] + SP.CTL[j][3] // 2, SP.WY + SP.CTL[j][2] + 10)  # noqa: E731
    at = lambda v, j: v.ovl[first_card(v) + UN.CARD_OV * 9 + UN.TIP_OV + j]  # noqa: E731
    vals = lambda v: [at(v, SP.O_VAL + i)['text'] for i in range(4)]  # noqa: E731
    shown = lambda v: {at(v, j).get('display') for j in range(SP.O_WIN, SP.O_END)}  # noqa: E731
    who = lambda v, d: sorted(i for i in v.div if v.div[i] == d and i in v.body and i not in v.dead)  # noqa: E731
    same46 = lambda v, ids: all(v.aslot[(i, R.SLOT_DIV)] == v.div[i] for i in ids)  # noqa: E731
    last = lambda v: v.msgs[-1] if v.msgs else None  # noqa: E731

    # 창과 기본 나누기(50%): 카메라에서 볼 때 오른쪽 병사부터
    v = scene()
    for i in range(9):
        put(v, 20 + i, (i * 4) % 9, 0)
    put(v, 40, 50, 0, 90); v.heroes.add(90); put(v, 41, 60, 0); v.routed.add(41); put(v, 42, 70, 0); v.aslot[(42, R.SLOT_ROUT)] = 1; put(v, 43, 80, 0, team=2); put(v, 44, 90, 0); v.dead.add(44)
    put(v, 45, 5, 1); put(v, 46, 95, 0); v.aslot[(46, 1)] = 600      # 45 = 둘째 대형, 46 = 공성탑을 미는 중
    put(v, 47, 5, 2)      # 대역이 없는 빌드에서도 셋째 대형이 비지 않게
    v.listen = {0}; frames(v, run, 20)
    check(shown(v) == {0} and at(v, 2)['overlay_set_color'] == R.HINT_INK and at(v, 5)['overlay_set_color'] == at(v, 8)['overlay_set_color'] == UN.DIM, '창은 닫힌 채, 나누기만 누를 수 있는 글')
    btn(v, 0); check(shown(v) == {1} and at(v, 0)['display'] == 1 and vals(v) == ['나누기:  1 C0', '전체 (9명)', '50% (5명)', '4 C3'], f'나누기 창: 영웅·도주·적·공성탑을 미는 병사를 뺀 9명, 첫 빈 대형 {vals(v)}')
    ok_label = lambda: at(v, SP.O_CTL + 2 * SP.C_OK + 1)['text']  # noqa: E731
    check('증원 포함' in ok_label(), '비율 나누기의 증원 표시')
    v.aslot[(v.player, SP.S_NR)] = SP.RMAX; frames(v, run, 10)
    check('증원 제외' in ok_label(), '기록이 가득 차면 비율도 증원 제외')
    v.aslot[(v.player, SP.S_NR)] = 0
    before = dict(v.div); ctl(v, SP.C_OK); xs = sorted(v.body[i].o[0] for i in who(v, 3))
    check(xs == [4, 5, 6, 7, 8] and all(before[i] == v.div[i] for i in v.div if i not in who(v, 3)) and same46(v, who(v, 3)), f'나누기: 오른쪽 다섯 명만, 병과와 슬롯 46을 함께 {xs}')
    check(last(v) == Q['u_split'] and (v.mregs[1], v.mregs[2]) == (5, 4) and v.listen == {3} and shown(v) == {0} and v.orders.count(('order', 1, 3, R.ORD_STAND)) == 1 == v.orders.count(('order', 1, 0, R.ORD_STAND)) and v.loud == [],
          f'알림, 새 대형을 고름, 두 대형은 그 자리에 정지 {v.orders}')
    frames(v, run, 10); card = lambda k: v.ovl[first_card(v) + UN.CARD_OV * k + UN.O_LINE + 1]['text']  # noqa: E731
    check(card(3) == '5' and at(v, 8)['overlay_set_color'] == R.HINT_INK, f'카드의 인원이 바로 바뀐다 {card(3)}')
    # 편성대로
    btn(v, 2); check(last(v) == Q['u_orig'] and v.div == before and P(v, SP.S_ANY) == P(v, SP.S_NR) == 0 and all(v.aslot.get((i, s), 0) == 0 for i in range(20, 48) for s in (SP.SLOT_UN, SP.SLOT_U0)), '편성대로: 모두 처음 대형, 표시를 지운다')
    n = len(v.orders); btn(v, 2); check(last(v) == Q['u_noch'] and len(v.orders) == n, '되돌릴 것이 없으면 알리기만')

    # 병종 하나·인원, 고르기 단추
    v = scene()
    for i in range(12):
        put(v, 20 + i, i, 0, 50 + i % 3)
    put(v, 40, 3, 0, 90); v.heroes.add(90); put(v, 41, 3, 1); put(v, 42, 3, 4); v.listen = {0}; frames(v, run, 20); btn(v, 0); got = []
    for _ in range(4):
        ctl(v, 1); got.append(vals(v)[1])
    ctl(v, 0); got.append(vals(v)[1])
    check(got == ['병종50 (4명)', '병종51 (4명)', '병종52 (4명)', '전체 (12명)', '병종52 (4명)'], f'누구를: 일반 병종을 차례로, 영웅은 나오지 않는다 {got}')
    got = []
    for j in (5, 6, 3, 2, 5, 3, 6, 2):
        ctl(v, j); got.append(vals(v)[2])
    check(got == ['51% (2명)', '61% (2명)', '51% (2명)', '2명', '3명', '1명', '4명', '61% (2명)'] or got[:3] == ['51% (2명)', '61% (2명)', '51% (2명)'], f'얼마나: 비율과 인원 {got}')
    check(got[3:7] == ['2명', '3명', '1명', '4명'] and got[7].startswith('51%'), f'인원은 1명부터 있는 만큼까지, 비율로 돌아오면 앞 비율 {got[3:]}')
    got = [vals(v)[3]]
    for _ in range(7):
        ctl(v, 8); got.append(vals(v)[3])
    ctl(v, 7); got.append(vals(v)[3])
    dec = 2 if R.DECOY else None; empties = [k for k in range(9) if k not in (0, 1, 4, dec)]; w = [f'{k + 1} C{k}' for k in empties]
    check(got == [w[i % len(w)] for i in (*range(8), 6)], f'어디로: 빈 대형만 돌아가며 {got}')
    for _ in range(9):
        if vals(v)[3] != '9 C8':
            ctl(v, 8)
    ctl(v, 2); [ctl(v, 4) for _ in range(5)]; ctl(v, 5); ctl(v, 5); check(vals(v)[2] == '3명', f'인원 3 {vals(v)}'); ctl(v, SP.C_OK)
    check([(v.atrp[i], v.body[i].o[0]) for i in who(v, 8)] == [(52, 5), (52, 8), (52, 11)] and P(v, SP.S_NR) == 0 and P(v, SP.S_ANY) == 1, f'병종 하나에서 3명만, 인원은 증원 차례에 적지 않는다 {who(v, 8)}')

    # 안 되는 경우: 아무것도 바꾸지 않는다
    def snap(v):
        return dict(v.div), {k: x for k, x in v.aslot.items() if k[1] not in (SP.S_DIRTY, SP.S_VIS, SP.SLOT_UK, SP.SLOT_SEEN) and x}, dict(v.scripted), list(v.orders), v.g['rtc_bh']
    v = scene()
    for i in range(6):
        put(v, 20 + i, i, 0 if i < 4 else 5)
    v.run_script('rtc_fo_deal')      # 전투 시작의 배정은 나누기가 먼저 마치는 일이라 앞에서 끝내 둔다
    v.g['rtc_bh'] = 1; v.aslot[(v.player, R.QB)] = 3
    for nm, a in (('보낼 대형에 사람이 있음', (0, 0, 0, 50, 5)), ('같은 대형', (0, 0, 0, 50, 0)), ('0명(비율이 작음)', (0, 0, 0, 5, 7)), ('빈 대형에서', (7, 0, 0, 50, 8)), ('없는 병종', (0, 99, 0, 50, 7)), ('대형 번호 9', (0, 0, 0, 50, 9)), ('대형 번호 -1', (0, 0, 0, 50, -1))):
        a0 = snap(v); v.run_script('rtc_un_split', 1, *a); check(v.regs[0] == 0 and snap(v) == a0, f'바뀌는 것 없음: {nm}')
    v.g['rtc_bh'] = 0; v.aslot[(v.player, R.QB)] = 0
    v.listen = {0, 5}; frames(v, run, 10); btn(v, 0); check(last(v) == Q['u_one'] and shown(v) == {0}, '둘을 고르면 창을 열지 않고 알린다')
    v.listen = {7}; frames(v, run, 10); btn(v, 0); check(last(v) == Q['u_one'], '빈 대형은 나눌 수 없다')
    for k in range(9):
        put(v, 60 + k, k, k)
    v.listen = {0}; frames(v, run, 20); btn(v, 0); check(last(v) == Q['u_full'] and shown(v) == {0} and at(v, 2)['overlay_set_color'] == UN.DIM, '빈 대형이 없으면 까닭을 알린다')
    v.listen = {0}; frames(v, run, 10); n = len(v.orders); btn(v, 1); check(last(v) == Q['u_two'] and len(v.orders) == n, '하나만 고르면 합치지 않는다')

    # 창이 열린 동안: 고르기가 바뀌면 따라가고, 하나가 아니면 닫는다. 창·버튼 위 클릭은 지면으로 새지 않는다
    v = scene()
    for i in range(6):
        put(v, 20 + i, i, i % 2)
    v.listen = {0}; frames(v, run, 20); btn(v, 0); v.clicked = {R.K_DIGIT[1]}; frames(v, run, 2); check(vals(v)[:2] == ['나누기:  2 C1', '전체 (3명)'] and shown(v) == {1}, f'다른 대형을 고르면 창이 따라간다 {vals(v)}')
    n = len(v.orders); m = len(v.msgs); click(v, SP.WX + 10, SP.WY + 10); click(v, SP.BTN_X[0] + SP.BTN_W + 2, SP.BTN_Y + 5); check(len(v.orders) == n and len(v.msgs) == m and shown(v) == {1}, '창 바탕과 버튼 틈 클릭: 아무 일도 없다')
    z = lambda x, y: (v.run_script('rtc_zone_hit', x, y, 5), v.regs[0])[1]  # noqa: E731
    a = z(SP.WX + 50, SP.WY + 50); ctl(v, 10); check((a, z(SP.WX + 50, SP.WY + 50)) == (1, 0) and shown(v) == {0}, '취소하면 닫고, 표식은 열려 있을 때만 비켜 간다')
    click(v, SP.WX + 50, SP.WY + 50); check(len(v.orders) > n, '닫힌 창 자리는 지면 클릭'); btn(v, 0); v.listen = {0, 1}; frames(v, run, 2); check(shown(v) == {0} and P(v, SP.S_W) == 0, '둘을 고르면 창을 닫는다')
    v.listen = {0}; frames(v, run, 2); btn(v, 0); btn(v, 0); check(shown(v) == {0}, '나누기를 다시 누르면 닫는다')
    v.mouse = (SP.BTN_X[1] + 5, SP.BTN_Y + 5); frames(v, run, 1); check([at(v, 3 * i + 1)['overlay_set_color'] for i in range(3)] == [UN.CARD_INK[0], UN.HOVER_INK, UN.CARD_INK[0]], '마우스를 올린 버튼만 밝아진다'); v.mouse = (500, 375)
    btn(v, 0); v.mouse = (SP.WX + SP.CTL[4][1] + 5, SP.WY + SP.CTL[4][2] + 5); frames(v, run, 1); check([j for j in range(len(SP.CTL)) if at(v, SP.O_CTL + 2 * j)['overlay_set_color'] == SP.CTL_HOVER] == [4], '창의 단추도 마우스를 올리면 밝아진다'); v.mouse = (500, 375)

    # 상태 지우기: 붙잡은 줄과 대기열이 남은 대형을 나눈다
    v = scene()
    for i in range(8):
        put(v, 20 + i, i, 0); put(v, 40 + i, i, 4, y=60.0)
    v.run_script('rtc_dep_place', 1, 0b10001, 0, 1); v.run_script('rtc_q_set', 0, R.Q_LINE, 0, 0, 0); v.run_script('rtc_q_set', 4, R.Q_LINE, 0, 0, 0); v.g.update(rtc_rw0=2, rtc_sl0=1, rtc_vm0=1, rtc_vf0=0, rtc_vt0=0, infantry_formation_type=3); v.hold = {(1, 0): 1}
    check(v.g['rtc_bh'] == 17 and len(v.scripted) == 16, '준비: 두 대형을 줄로 붙잡음'); other = {i: v.scripted[i] for i in range(40, 48)}; v.orders = []
    v.run_script('rtc_un_split', 1, 0, 0, 0, 25, 6)
    if stand:
        check(v.regs[0] == 2 and v.g['rtc_bh'] == 81 and P(v, R.QB) == 0
              and v.g['rtc_pk0'] == v.g['rtc_pk6'] == 1
              and all(v.aslot[i, R.SLOT_TK] == v.div[i]+1 and v.aslot[i, R.SLOT_TN] == v.aslot[i, R.SLOT_TP] == 0
                      and v.scripted[i] == (tuple(v.body[i].o), 'attack', 1) for i in range(20, 28)),
              '재편성한 두 대형의 기존 줄 번호와 대기열을 지우고 현재 위치에 정지한다')
    else:
        check(v.regs[0] == 2 and v.g['rtc_bh'] == 16 and not any(i in v.scripted for i in range(20, 28)) and not any(v.aslot.get((i, s), 0) for i in range(20, 28) for s in (R.SLOT_TK, R.SLOT_TN, R.SLOT_TP)) and P(v, R.QB) == 0 and v.g['rtc_pk0'] == v.g['rtc_pk6'] == 0,
              '나눈 두 대형: 붙잡음·줄 자리·지정 목적지·대기열·배치 표시를 지운다')
    check({i: v.scripted.get(i) for i in range(40, 48)} == other and P(v, R.QB + R.QW * 4) == 1, '다른 대형은 그대로')
    check([v.g[f'rtc_{p}6'] for p in ('rw', 'sl', 'vm')] == [2, 1, 1] and ('order', 1, 6, R.ORD_HOLD_FIRE) in v.orders and v.g['infantry_formation_type'] == 0 and ('formation_end', 1, 0) in v.calls, f'새 대형은 줄 수·간격·일제 사격·사격 중지를 받고, PoP 대형은 푼다 {v.orders}')

    # 합치기와 증원: 비율 나누기 → 합치기 차례를 증원도 거친다
    v = scene(); tick = lambda: v.exec(keep[1])  # noqa: E731
    for i in range(10):
        put(v, 20 + i, i, 0, 50 + i % 2)
    a = len(v.aslot); tick(); check(len(v.aslot) == a, '나눈 적이 없는 전투에서는 아무것도 하지 않는다')
    v.run_script('rtc_un_split', 1, 0, 0, 0, 30, 5); check(v.regs[0] == 3 and P(v, SP.S_NR) == 1, '10명의 30%')
    for i in range(20):      # 증원이 한 명씩 와도 비율이 맞다
        put(v, 100 + i, i, 0, 50); tick()
    put(v, 130, 1, 0, 91); v.heroes.add(91); put(v, 131, 1, 1); tick()
    check(len(who(v, 5)) == 9 and v.div[130] == 0 and v.div[131] == 1 and same46(v, who(v, 5)), f'증원 20명이 온 뒤 30명의 30% {len(who(v, 5))}, 영웅은 그대로')
    v.run_script('rtc_un_split', 1, 0, 51, 0, 100, 6); check([v.atrp[i] for i in who(v, 6)] == [51] * len(who(v, 6)) and not any(v.atrp[i] == 51 for i in who(v, 0)), '병종 하나를 모두')
    for i in range(4):
        put(v, 140 + i, i, 0, 51); tick()
    check(all(v.div[140 + i] in (5, 6) for i in range(4)) and len([i for i in range(4) if v.div[140 + i] == 5]) <= 2, f'증원의 병종도 앞 규칙부터 차례로 {[v.div[140 + i] for i in range(4)]}')
    n5 = len(who(v, 5)); v.routed.add(who(v, 5)[0]); v.run_script('rtc_un_merge', 1, 0b100001); check(who(v, 5) == [] and v.div[130] == 0 and last(v) == Q['u_join'] and v.mregs[1] == n5 and v.listen == {0}, f'합치기: 가장 앞 대형으로 {n5}명(도주 중인 병사도)')
    for i in range(6):
        put(v, 150 + i, i, 0, 50); tick()
    check(who(v, 5) == [] and all(v.div[150 + i] == 0 for i in range(6)), '합친 뒤의 증원은 다시 나뉘지 않는다')
    v.run_script('rtc_un_merge', 1, 0b1000010); check(who(v, 6) == [] and v.div[131] == 1 and len(who(v, 1)) > 1, '2번과 7번을 2번으로')
    put(v, 160, 1, 1, 91); v.run_script('rtc_un_merge', 1, 0b11); check(v.div[160] == 0 and v.div[131] == 0, '합치기에서는 영웅도 옮긴다')
    put(v, 161, 1, 1, 91); tick(); check(v.div[161] == 0, '뒤에 온 영웅도 합친 대형으로')
    v.run_script('rtc_un_reset', 1); check(v.div[161] == v.div[160] == 1 and all(v.div[i] == 0 for i in [*range(20, 30), *range(100, 120), *range(140, 144)]) and v.listen == {1}, f'편성대로: 증원도 처음 대형으로, 병사가 되돌아간 대형 가운데 가장 앞(2번)을 고른다 {v.listen}'); put(v, 170, 1, 1); tick(); check(v.div[170] == 1, '그 뒤의 증원은 그대로')

    # 지키기: 원본이 대형을 바꿔도 되돌린다(성 안·은신처는 원본 유지 트리거가 없다)
    v.run_script('rtc_un_split', 1, 0, 0, 0, 50, 7); g = who(v, 7); v.div[g[0]] = 2; v.div[g[1]] = 11; v.aslot[(g[2], R.SLOT_DIV)] = 1; v.div[g[2]] = 1; v.exec(keep[1]); x = v.div[g[1]]; v.div[g[1]] = 7; check(who(v, 7) == g and same46(v, g) and x == 11, '정한 대형 지키기(엔진의 임시 병과 9 이상은 건드리지 않는다)')
    v.alive = False; v.player = -1; v.exec(keep[1]); v.run_script('rtc_un_reset', 1); check(v.mult != 0, '플레이어 에이전트가 없어도 멈추지 않는다')

    # 배치 중
    v = scene(dep=True)
    for i in range(10):
        put(v, 20 + i, i, 0); put(v, 40 + i, i, 1, y=90.0)
    v.run_script('rtc_dep_hold'); v.run_script('rtc_dep_place', 1, 1, 4500, 0); v.g['rtc_rw0'] = 2; here = {i: v.body[i].o[:] for i in (*range(20, 30), *range(40, 50))}; v.orders = []; v.cleared = []; v.rethink = []
    v.run_script('rtc_un_split', 1, 0, 0, 1, 4, 6); g = who(v, 6); mean = [sum(here[i][j] for i in g) / len(g) for j in (0, 1)]
    check(len(g) == 4 and {i: v.body[i].o for i in here} == here and all(v.scripted[i][1] == 'no_attack' and math.dist(v.scripted[i][0][:2], here[i][:2]) < 0.02 for i in range(20, 30)) and v.cleared == v.rethink == [], '배치 중: 지금 자리에 공격하지 않는 목적지로 다시 붙잡고 풀지 않는다')
    check(v.g['rtc_pk0'] == v.g['rtc_pk6'] == 1 and abs(v.g['rtc_cx6'] / 100 - mean[0]) < 0.05 and abs(v.g['rtc_cy6'] / 100 - mean[1]) < 0.05 and v.g['rtc_cw6'] == v.g['rtc_cw0'] == 4500 and v.morder[(1, 6)] == R.ORD_HOLD and math.dist(v.opos[(1, 6)][:2], mean) < 0.05,
          f'새 배치 자리 = 지금 평균 자리, 앞 방향은 그대로, 명령 위치도 옮긴다 {v.opos.get((1, 6))}')
    check(sorted(v.aslot[(i, R.SLOT_TN)] for i in g) == [1, 2, 3, 4] and {v.aslot[(i, R.SLOT_TP)] for i in g} == {2}, '자리 번호와 한 줄 인원(2줄)')
    v.run_script('rtc_un_split', 1, 1, 0, 0, 50, 7); check(v.g['rtc_cw7'] == v.g['rtc_cw1'] == 3000, '배치한 적이 없는 대형은 배치 기본 방향'); v.run_script('rtc_dep_end')
    check(v.g['rtc_bh'] == 0b11000011 and all(v.scripted[i][1] == 'attack' and math.dist(v.scripted[i][0][:2], here[i][:2]) < 0.02 for i in here), '전투가 시작되면 지금 자리에 줄로 붙잡힌다(옛 자리로 가지 않는다)')
    v.run_script('rtc_line_watch', 0); check(v.g['rtc_bh'] == 0b11000011, '붙잡음이 그대로 남는다')

    # 2026-12-14 게임에서 본 흠: 나눈 병사의 병종 대형(1번)만 고른 채 명령하면 엔진이 그 병사를 1번으로 되돌린다
    v = scene(dep=True)
    for i in range(10):
        put(v, 20 + i, i, 0); put(v, 40 + i, i, 1, y=90.0)
    v.run_script('rtc_dep_hold'); v.listen = {0}; v.back = 0; v.run_script('rtc_un_split', 1, 0, 0, 1, 4, 4)
    check(v.back >= 4 and v.g['rtc_pk4'] == 1 and len(who(v, 4)) == 4 and v.g['rtc_bh'] == 0, f'배치 중 첫 나누기: 엔진이 되돌린 병사({v.back})를 바로 되찾아 새 대형의 자리를 적는다')
    v.listen = {0}; v.run_script('rtc_dep_end'); check(v.g['rtc_bh'] == 0b10001 and v.morder[(1, 4)] == R.ORD_STAND and len(who(v, 4)) == 4, f'1번을 고른 채 전투를 시작해도 나눈 대형이 줄로 남는다 {v.g["rtc_bh"]:b}')
    mine4 = who(v, 4); at4 = {i: v.scripted.get(i) for i in mine4}; v.listen = {0}; v.back = 0; v.ray = ((200.0, 200.0, 30.0), (0.0, 0.0, -1.0)); click(v, 500, 450)
    check(v.back >= 4 and who(v, 4) == mine4 and same46(v, mine4) and {i: v.scripted.get(i) for i in mine4} == at4, f'전투 중 1번만 골라 이동: 나눈 병사(되돌림 {v.back})는 제 대형에서 제 줄을 지킨다')
    v.listen = {0}; v.back = 0; v.run_script('rtc_un_split', 1, 0, 0, 1, 2, 6); check(v.back >= 2 and len(who(v, 6)) == 2 and who(v, 4) == mine4, '전투 중 나누기도 같다')
    v.back = 0; v.listen = {0}; v.exec(['team_give_order 1 0 1']); check(v.back >= 4 and who(v, 4) == [], '(엔진 흉내: 명령만 내면 되돌아간다)')
    tr = next(s for (h, _, s) in R.TRIGGERS if h[0] == R.ORDER_TRIGGER); v.tp = (1, v.player); v.exec(tr); check(who(v, 4) == mine4 and len(who(v, 6)) == 2, '원본 키로 낸 명령: 명령 트리거가 바로 되찾는다')
    bad = [n for n in R.NAMES for s in [mod.sym(mod.scripts()[n][2])] for i, x in enumerate(s) if x.startswith('team_give_order') and not s[i + 1].startswith('team_give_order') and s[i + 1] != 'call_script rtc_un_fix']
    check(not bad, f'명령을 내는 스크립트는 모두 바로 뒤에 rtc_un_fix를 부른다 {bad}')

    # 마구 나누고 합쳐도 사람이 사라지거나 늘지 않고, 대형은 0~8, 보낸 수는 정확하다
    rnd = random.Random(7); v = scene(); ids = list(range(20, 70)); bad = []
    for i in ids:
        put(v, i, rnd.randrange(-8, 9), rnd.randrange(4), 50 + rnd.randrange(4))      # 같은 자리에 선 병사가 많다
    for t in range(60):
        src, dst, trp, mode, amt = rnd.randrange(9), rnd.randrange(9), rnd.choice((0, 50, 51)), rnd.randrange(2), rnd.randrange(1, 100); b = dict(v.div); pool = [i for i in ids if b[i] == src and (not trp or v.atrp[i] == trp)]
        want = min(amt if mode else (len(pool) * amt + 50) // 100, len(pool)) if src != dst and not any(b[i] == dst for i in b) else 0
        v.run_script('rtc_un_split', 1, src, trp, mode, amt, dst); moved = [i for i in ids if v.div[i] != b[i]]; stay = [i for i in pool if i not in moved]
        if v.regs[0] != want or len(moved) != want or any(v.div[i] != dst for i in moved) or (moved and stay and min(v.body[i].o[0] for i in moved) < max(v.body[i].o[0] for i in stay)) or not all(0 <= v.div[i] < 9 for i in ids):
            bad.append((t, src, dst, trp, mode, amt, want, len(moved)))
        if t % 5 == 4:
            m = rnd.randrange(512); b = dict(v.div); v.run_script('rtc_un_merge', 1, m); on = sorted({b[i] for i in b if i in v.body and i not in (v.player,) and m >> b[i] & 1})
            if len(on) > 1 and any(v.div[i] != (on[0] if b[i] in on else b[i]) for i in ids):
                bad.append((t, 'merge', m, on))
    check(bad == [], f'나누기 60번·합치기 12번: 수·쪽·대형이 모두 맞다 {bad[:3]}')
    for i in range(SP.RMAX + 3):
        v.run_script('rtc_un_rule', 0, 1, 0, 50, 0, 0, 0)
    check(P(v, SP.S_NR) == SP.RMAX and last(v) == Q['u_rules'] and max(k[1] for k in v.aslot if k[0] == v.player and k[1] < R.KD.KQB) < SP.RB + SP.RW * SP.RMAX, '차례가 가득 차면 알리고 정한 슬롯 밖에 쓰지 않는다')

    # 대형을 바꾸는 줄: 앞에 0~8 검사가 있다. 슬롯은 다른 것과 겹치지 않는다
    for n, s in ((n, mod.sym(mod.scripts()[n][2])) for n in SP.NAMES):
        for i, x in enumerate(s):
            if x.startswith('agent_set_division'):
                a = x.split()[2]; check(f'is_between {a} 0 9' in s[:i] and s[i + 1] == f'agent_set_slot {x.split()[1]} {R.SLOT_DIV} {a}', f'{n}: 대형 0~8 검사 뒤에, 슬롯 46과 함께')
    ag = [R.SLOT_TK, R.SLOT_TX, R.SLOT_TY, R.SLOT_TN, R.SLOT_TP, R.SLOT_DH, UN.SLOT_TI, UN.SLOT_CLS, *range(1218, 1223), SP.SLOT_UN, SP.SLOT_U0, SP.SLOT_SEEN, SP.SLOT_UK]
    check(len(set(ag)) == len(ag) and UN.S_END <= SP.S_W and SP.S_DIRTY < SP.S_NR < SP.RB and SP.RB + SP.RW * SP.RMAX <= R.PB.S_MODE, '병사 슬롯과 플레이어 에이전트 슬롯이 겹치지 않는다')

    # 자리와 글 너비
    w = lambda s, sz: round(width(s, sz) * HINT_K)  # noqa: E731
    apart = lambda a, b: a[2] <= b[0] or b[2] <= a[0] or a[3] <= b[1] or b[3] <= a[1]  # noqa: E731
    win = (SP.WX - 2, SP.WY - 2, SP.WX + SP.WW + 2, SP.WY + SP.WH + 2); bar = SP.BTN_AREA; sel = (R.PLATE_SEL[0], R.PLATE_SEL[1], R.PLATE_SEL[0] + R.PLATE_SEL[2], R.PLATE_SEL[1] + R.PLATE_SEL[3])
    hits = [(a, b) for a in (win, bar) for b in (R.BTN_RECT, R.GO_RECT, UN.CARDS, sel, (R.MAP_R - 220, R.MAP_T - 220, R.MAP_R, R.MAP_T)) if not apart(a, b)]
    check(hits == [] and all(apart(a, (20, 85, 380, 700)) for a in (win, bar)), f'창 {win}·버튼 {bar}: 다른 화면 요소(왼쪽 전투 기록도)와 겹침 {hits}')
    rects = [(x, y, x + ww, y + SP.CH) for _, x, y, ww in SP.CTL]
    check(all(apart(a, b) for i, a in enumerate(rects) for b in rects[:i]) and all(0 <= a[0] and a[2] <= SP.WW and a[1] >= 4 and a[3] <= SP.WH for a in rects) and all(w(T[q], SP.VSZ) <= ww - 4 for q, _, _, ww in SP.CTL), '단추끼리 겹치지 않고 글이 단추 안에 든다')
    gap = [SP.CTL[5][1] - SP.CTL[4][1] - SP.CTL[4][3], SP.CTL[1][1] - SP.CTL[0][1] - SP.CTL[0][3]]
    check(w('100% (999명)', SP.ASZ) <= gap[0] and SP.VAL_W <= gap[1] and max(w(T[q], SP.VSZ) for q, _ in SP.LABELS) + 14 <= 80 and max(w(T[q], SP.BTN_SZ) for q in SP.BTNS) <= SP.BTN_W, f'수·이름·이름표가 칸 안에 든다 {w("100% (999명)", SP.ASZ)}/{gap}')
    v = scene(); put(v, 20, 1, 0); put(v, 21, 2, 0); v.class_names[1] = '아주 긴 이름을 붙인 기마 궁수'; v.listen = {0}; frames(v, run, 20); btn(v, 0); o = at(v, SP.O_VAL + 3); check(w(o['text'], o['overlay_set_size'][0]) <= SP.VAL_W, f'긴 대형 이름은 줄인다 {o["overlay_set_size"]}')
    v = scene()
    for i in range(9):
        put(v, 20 + i, i, 0 if i < 2 else 8, 50 + i)
    v.listen = {0}; frames(v, run, 20); got = []; tb = v.ovl[first_card(v) + UN.CARD_OV * 9]; st = lambda: (tb.get('display', 1), shown(v), P(v, UN.S_TIP), P(v, SP.S_W))  # noqa: E731
    for how in (lambda: click(v, UN.KB_X + 5, UN.CARDS[1] + 10), lambda: btn(v, 0), lambda: click(v, UN.KB_X + 5, UN.CARDS[1] + 10)):
        how(); got.append(st())
    check([(a, b, c) for a, b, c, _ in got] == [(1, {0}, 9), (0, {1}, 0), (1, {0}, 9)], f'나누기 창과 병종 목록은 하나만 열린다 {got}')
    v = scene({Q['cfg']: {Q['k_nocard']: 1}}); put(v, 20, 1, 0); v.listen = {0}; n = len(v.orders); click(v, SP.BTN_X[0] + 5, SP.BTN_Y + 5); check(len(v.orders) > n and P(v, SP.S_W) == 0, '부대 카드를 끄면 나누기 버튼도 없다(지면 클릭)')


def kind_tests(mod, cam, run, trig, *, surface=False, stand=False):
    """병종별 고르기와 명령(rtc_kinds.py): 목록에서 고르기, 고른 병종에만 배치·이동·줄 세우기·돌격·정지·대기열·줄 수, 부대 전체 명령이면 풀림, 지키기, 증원, 사격 명령, 화면 정보 숨기기."""
    print('3g 병종별 고르기와 명령')
    Q = R.Q; KD = R.KD; SP_ = R.SP; TX = dict(R.TEXTS); SH, CT = R.K_LSHIFT, R.K_LCTRL; P = lambda v, s: v.aslot.get((v.player, s), 0)  # noqa: E731
    by = lambda t: next(x for x in trig if t in x[1])  # noqa: E731
    tick, queue, hud = by('call_script rtc_kd_tick'), next(x for x in trig if 'call_script rtc_kd_queue' in x[1]), by('show_hud 0'); qtick, watch, keepline = trig[14], trig[12], trig[13]
    order_tr = next((c, s) for h, c, s in R.TRIGGERS if h[0] == R.ORDER_TRIGGER)
    down = lambda x, y: ((x, y, 30.0), (0.0, 0.0, -1.0))  # noqa: E731
    A, B, C2 = list(range(20, 26)), list(range(30, 34)), list(range(40, 45))      # 첫 대형의 병종 50·51, 둘째 대형의 병종 50

    def put(v, i, x, y, div, trp, team=1):
        q = Pos(); q.o = [float(x), float(y), 0.0]; v.body[i] = q; v.teams[i] = team; v.div[i] = v.cls[i] = div; v.atrp[i] = trp; v.aslot[(i, R.SLOT_DIV)] = div

    def scene(dep=False, **g):
        v = VM(mod); v.files = {}; v.time = 1000; v.live = True; v.g['deathcam_on'] = 0; v.body = {v.player: Pos()}; v.exec(trig[0][1]); v.g.update(rtc_dep=2 if dep else 3, rtc_dx=0, rtc_dy=0, rtc_dr=20000, rtc_dyw0=0, **g); v.exec(cam[-60.0])
        for j, i in enumerate(A):
            put(v, i, j, 0, 0, 50)
        for j, i in enumerate(B):
            put(v, i, j, -5, 0, 51)
        for j, i in enumerate(C2):
            put(v, i, j, -10, 1, 50)
        put(v, 60, 0, 40, 0, 50, team=2)      # 같은 병종의 적
        if v.g['rtc_dec'] >= 0:
            v.div[v.g['rtc_dec']] = 8; v.atrp[v.g['rtc_dec']] = R.DECOY_TRP
        v.morder = {(1, k): R.ORD_STAND for k in range(9)}; v.listen = {1}; v.orders = []; v.msgs = []; v.calls = []; v.scripted = {}; v.mouse = (500, 375); v.ray = down(0, 0); frames(v, run, 20); v.orders = []; v.msgs = []; return v
    tov = lambda v, j: v.ovl[first_card(v) + UN.CARD_OV * 9 + j]  # noqa: E731
    seen = lambda v, j: tov(v, j)['text'] if tov(v, j).get('display') == 1 else None  # noqa: E731
    info = lambda v: [seen(v, UN.T_ROW + 3 * i + 2) for i in range(P(v, UN.S_LN))]  # noqa: E731
    lit = lambda v: [i for i in range(UN.ROWS) if tov(v, UN.T_ROW + 3 * i).get('display') == 1]  # noqa: E731
    kt = lambda v, k: v.ovl[first_card(v) + UN.CARD_OV * k + UN.O_KT]['overlay_set_color']  # noqa: E731

    def press(v, x, y, ctrl=False):
        v.mouse = (x, y); v.clicked = {R.K_LMB}; v.down = {R.K_LMB} | ({CT} if ctrl else set()); frames(v, run, 1); v.down = {CT} if ctrl else set(); frames(v, run, 1); v.down = set(); v.mouse = (500, 375); frames(v, run, 2)

    def opn(v, k):
        press(v, UN.KB_X + UN.KB_W // 2, UN.CARD_Y - UN.CARD_DY * k + 10)

    def row(v, i, ctrl=False):
        press(v, UN.TIP_X + 60, tov(v, UN.T_ROW + 3 * i)['pos'][1] + 10, ctrl)

    def pick(v, k, i, ctrl=False):
        """대형 k의 목록에서 i째 병종을 고르고 목록을 닫는다."""
        if P(v, UN.S_TIP) != k + 1:
            opn(v, k)
        row(v, i, ctrl); opn(v, k); assert P(v, UN.S_TIP) == 0

    def click(v, x, y, shift=False, drag=None):
        v.mouse = (500, 375); v.ray = down(x, y); v.down = {R.K_LMB} | ({SH} if shift else set()); v.clicked = {R.K_LMB}; frames(v, run, 1)
        if drag:
            v.mouse, v.ray = (600, 375), down(*drag); frames(v, run, 1)
        v.down = {SH} if shift else set(); frames(v, run, 1); v.down = set(); v.mouse = (500, 375)

    def key(v, k, shift=False):
        v.down = {SH} if shift else set(); v.clicked = {k}; frames(v, run, 1); v.down = set()
    groups = lambda v: [(P(v, b) - 1, P(v, b + KD.K_TRP), P(v, b + KD.K_SEL), P(v, b + KD.K_ORD)) for b in range(KD.KB, KD.KB + KD.KW * KD.KMAX, KD.KW) if P(v, b)]  # noqa: E731
    kg = lambda v: {i for i in v.body if v.aslot.get((i, KD.SLOT_KG), 0)}  # noqa: E731
    spot = lambda v, ids: {i: v.scripted[i][0][:2] for i in ids if i in v.scripted}  # noqa: E731
    near = lambda a, b: a.keys() == b.keys() and all(math.dist(a[i], b[i]) < 0.05 for i in a)  # noqa: E731
    fl = lambda v: v.g['rtc_fl'] & (KD.FL_KN | KD.FL_KS)  # noqa: E731
    bad_chain = [(n, x) for n in KD.NAMES for x in mod.sym(mod.scripts()[n][2]) if x.startswith(('agent_set_division', 'overlay_', 'create_'))]
    check(bad_chain == [], f'병종 명령 스크립트는 대형을 바꾸지 않는다 {bad_chain[:2]}')

    # 고르기
    v = scene(); opn(v, 0); check(info(v) == ['6명', '4명'] and groups(v) == [] and v.listen == {1}, f'병종 탭: 목록만 열리고 고른 대형은 그대로 {info(v)}')
    row(v, 1); check(v.listen == set() and groups(v) == [(0, 51, 1, 0)] and lit(v) == [1] and fl(v) == KD.FL_KS and v.orders == v.msgs == [], f'병종을 누르면 그 병종만 고르고 대형 고르기는 풀린다 {groups(v)} {lit(v)}')
    frames(v, run, 20); check((kt(v, 0), kt(v, 1)) == (UN.FIRE_INK, R.HINT_INK), '열린 목록의 > 는 황동색')
    row(v, 0); check(groups(v) == [(0, 50, 1, 0)] and lit(v) == [0], '다른 병종을 누르면 그것으로 바뀐다'); row(v, 1, True); check(sorted(groups(v)) == [(0, 50, 1, 0), (0, 51, 1, 0)] and lit(v) == [0, 1], 'Ctrl: 더하기')
    v.run_script('rtc_kd_names'); check(v.s[1] == '1번 / 2묶음 / 10명    개별 명령 2/16', '아래 줄에 선택 인원과 묶음 사용량'); opn(v, 1); row(v, 0, True); check(len(groups(v)) == 3 and P(v, UN.S_TIP) == 2, '다른 부대의 병종도 함께 고른다')
    v.run_script('rtc_kd_divs'); check(v.regs[0] == 3, f'고른 병종이 속한 대형 {v.regs[0]}'); row(v, 0, True); opn(v, 0); row(v, 0, True); check(groups(v) == [(0, 51, 1, 0)], 'Ctrl로 다시 누르면 뺀다')
    row(v, 1, True); check(groups(v) == [] and fl(v) == 0, '모두 빼면 아무것도 고르지 않은 것'); v.msgs = []; click(v, 30, 30); check(v.msgs == [Q['v_none']] and v.scripted == {}, '고른 것이 없으면 알림만')
    for nm, how in (('숫자 키', lambda: key(v, R.K_DIGIT[1])), ('카드', lambda: press(v, UN.CARD_X + 60, UN.CARD_Y - UN.CARD_DY + 10)), ('0 키(전체)', lambda: v.listen.add(9))):
        pick(v, 0, 0); assert groups(v); how(); frames(v, run, 2); check(groups(v) == [] and fl(v) == 0 and v.listen, f'{nm}로 대형을 고르면 병종 고르기는 풀린다')

    v = scene(); opn(v, 0); row(v, 1)
    check('병종51 4명' in v.ovl[v.g['rtc_hint']]['text'] and '소속 부대 전체' in v.ovl[v.g['rtc_hint'] - 2]['text'], '단일 병종 선택 인원과 사격 범위')
    check('(4/10)' in v.ovl[v.g['rtc_ol0']]['text'] and seen(v, UN.T_ROW + 4).startswith('V  '), '선택 표식과 목록 체크')
    v.listen = set(range(9)); frames(v, run, 20)
    check(v.ovl[first_card(v) + 7 * UN.CARD_OV]['display'] == 0 and '개 부대' in v.ovl[v.g['rtc_hint']]['text'], '전체 선택에서 빈 카드 강조 제외')
    v.mouse = (SP_.BTN_X[1] + 5, SP_.BTN_Y + 5); frames(v, run, 1)
    check('1번으로 합칩니다' in v.ovl[v.g['rtc_hint'] - 2]['text'], '합치기 전에 첫 목적지 표시')
    v.mouse = (500, 375); frames(v, run, 1)
    check('가운데 클릭' in v.ovl[v.g['rtc_hint'] - 2]['text'], '편성 단추에서 벗어나면 기존 안내 복원')
    # 나누기는 한 일반 병종만 허용한다. 차단된 클릭은 선택과 목록에 영향을 주지 않는다.
    v = scene(); opn(v, 0); row(v, 0); row(v, 1, True)
    before = groups(v), v.div.copy(), P(v, UN.S_TIP)
    v.run_script('rtc_un_click', 1, SP_.Z_U)
    check(not P(v, SP_.S_W) and before == (groups(v), v.div, P(v, UN.S_TIP)) and v.msgs, '다중 병종 선택 시 전체 나누기 차단')
    v = scene(); v.heroes.add(50); pick(v, 0, 0); v.run_script('rtc_un_click', 1, SP_.Z_U)
    check(not P(v, SP_.S_W) and v.msgs, '동료 선택 시 전체 나누기 차단')
    v = scene(); pick(v, 0, 0); v.run_script('rtc_un_click', 1, SP_.Z_U)
    check(P(v, SP_.S_WHO) == 50, '한 병종 선택은 그 병종으로 열린다')
    for a in A:
        v.teams[a] = 2
    frames(v, run, 20)
    check(not P(v, SP_.S_W), '선택 병종이 없어지면 나누기 창을 닫는다')

    # 이동과 줄 세우기: 고른 병종만
    v = scene(); pick(v, 0, 1); yaw = v.g['rtc_yaw'] / 100; click(v, 50, 60)
    check(near(spot(v, v.scripted), layout([B], 50, 60, yaw)) and all(v.scripted[i][1] == 'attack' for i in B) and v.orders == [] and v.msgs == [Q['k_moved']] and kg(v) == set(B) and fl(v) == KD.FL_KN | KD.FL_KS, f'지면 클릭: 고른 병종만 그 자리로, 엔진 명령은 없다 {v.orders} {sorted(v.scripted)}')
    v.msgs = []; click(v, 10, 20, drag=(0, 30)); check(near(spot(v, v.scripted), layout([B], 10, 20, 45.0)) and v.msgs == [Q['k_dir']], '끌기: 끈 방향으로 줄 세운다')
    opn(v, 0); frames(v, run, 20); check(info(v) == ['6명', '4명 줄세움'] and v.ovl[first_card(v) + UN.O_LINE + 2]['overlay_set_color'] == UN.FIRE_INK, f'목록에 따로 받은 명령, 카드의 병종 수는 노랑 {info(v)}'); opn(v, 0)
    pick(v, 0, 0); pick(v, 1, 0, True); lay = layout([A, C2], -40, 10, yaw); click(v, -40, 10); check(near(spot(v, A + C2), lay) and near(spot(v, B), layout([B], 10, 20, 45.0)), '두 부대의 병종을 함께: 병종마다 따로 줄 세워 옆으로, 앞서 보낸 병종은 그대로')
    check(60 not in v.scripted and v.player not in v.scripted and v.orders == [], '적의 같은 병종과 플레이어는 건드리지 않는다')
    # 지키기: 지워져도 다시 준다
    s0 = spot(v, v.scripted); fire(v, tick); v.scripted.clear(); fire(v, tick); check(near(spot(v, v.scripted), s0) and v.orders == [], '지정 목적지가 지워져도 0.5초 안에 되살린다'); v.scripted.pop(60, None)
    # 부대 전체에 명령하면 함께 움직인다
    v.listen = {0}; frames(v, run, 2); v.msgs = []; click(v, 70, 0)
    check(not kg(v) & set(A + B) and kg(v) == set(C2) and not any(i in v.scripted for i in A + B) and v.orders == [('order', 1, 0, 0), ('pos', 1, 0, (70.0, 0.0, 0.0))] and v.msgs == [Q['moved']] and [g[0] for g in groups(v)] == [1], f'부대를 골라 명령하면 따로 받은 명령이 풀리고 함께 간다 {v.orders} {groups(v)}')
    fire(v, tick); fire(v, qtick); fire(v, tick); check(near(spot(v, v.scripted), {i: lay[i] for i in C2}), '다른 부대의 병종은 따로 받은 명령을 지킨다')

    # 부대 전체의 줄 세우기·정지·돌격·줄 수, 명령 트리거(같은 명령을 다시), 원본 명령으로 이동 명령이 바뀜
    def moved():
        w = scene(); pick(w, 0, 1); click(w, 50, 60); fire(w, tick); w.listen = {0}; frames(w, run, 2); w.orders = []; w.msgs = []; assert kg(w) == set(B); return w
    v = moved(); click(v, 0, 20, drag=(0, 30)); check(near(spot(v, v.scripted), layout([sorted(A + B)], 0, 20, 0.0)) and not kg(v), '부대 전체를 줄 세우면 따로 보낸 병종도 같은 줄에')
    for nm, k in (('정지 키', R.K_B), ('돌격 키', R.K_V)):
        v = moved(); key(v, k)
        if stand and k == R.K_B:
            check(not kg(v) and all(v.aslot[i, R.SLOT_TK] == 1 and v.scripted[i] == (tuple(v.body[i].o), 'attack', 1)
                                    for i in A+B), '정지 키로 병종 명령을 풀고 전원 현재 자리에 정지한다')
        else:
            check(not kg(v) and not any(i in v.scripted for i in B), f'{nm}(부대 전체): 따로 받은 명령이 풀린다')
    v = moved(); open_form(v, run); press(v, *btn_at(1)); check(not kg(v), '대형 버튼(부대 전체): 따로 받은 명령이 풀린다')
    for o in R.MOVE_ORDERS:
        v = moved(); v.g['rtc_ofrm'] = 0; v.tp = (o, v.player); fire(v, order_tr); check(not kg(v), f'원본 이동 명령 {o}: 명령 트리거가 바로 푼다')
    v = moved(); v.g['rtc_ofrm'] = 0; v.tp = (R.ORD_STAND, 60); fire(v, order_tr); check(kg(v) == set(B), '다른 지휘관의 명령에는 풀리지 않는다'); v.tp = (R.ORD_STAND, v.player); v.listen = {1}; fire(v, order_tr); check(kg(v) == set(B), '다른 대형에 낸 명령에도 풀리지 않는다')
    v = moved(); v.morder[(1, 0)] = 1; fire(v, tick); check(not kg(v), '이동 명령이 바뀐 것을 보고도 푼다(명령 지도 등)'); v = moved(); v.morder[(1, 1)] = 1; fire(v, tick); check(kg(v) == set(B), '다른 대형의 명령이 바뀌면 그대로')
    v = scene(); v.morder[(1, 0)] = R.ORD_HOLD; v.opos[(1, 0)] = (0.0, 0.0, 0.0); pick(v, 0, 1); click(v, 50, 60); fire(v, tick); v.opos[(1, 0)] = (40.0, 0.0, 0.0); fire(v, tick); check(not kg(v), '고수 위치가 옮겨져도 푼다')

    # 돌격: 대형에 돌격을 내고 나머지는 제자리에 붙잡는다
    v = scene(); pick(v, 0, 1); key(v, R.K_V); here = {i: v.body[i].o[:2] for i in A}
    check(v.orders == [('order', 1, 0, R.ORD_CHARGE)] and v.msgs == [Q['k_charge']] and near(spot(v, v.scripted), here) and v.g['rtc_bh'] == 1 and kg(v) == set(B) and v.loud == [], f'돌격: 고른 병종만 돌격, 나머지는 서 있던 자리에 {v.orders} {sorted(v.scripted)}')
    for _ in range(6):
        fire(v, watch); fire(v, keepline); fire(v, tick); fire(v, qtick)
    check(near(spot(v, v.scripted), here) and v.g['rtc_bh'] == 1 and kg(v) == set(B), '붙잡은 나머지는 대형의 돌격 명령에도 그대로')
    v.orders = []; pick(v, 0, 0); key(v, R.K_V); check(not any(i in v.scripted for i in A + B) and kg(v) == set(A + B) and len(v.orders) == 0, '나머지 병종까지 돌격시키면 모두 나간다')
    v = scene(); pick(v, 0, 1); key(v, R.K_V); fire(v, tick); click(v, 20, 30); check(near(spot(v, B), layout([B], 20, 30, yaw)) and len(spot(v, A)) == 6, '돌격한 병종을 다시 불러 세운다'); fire(v, watch); fire(v, tick); check(len(spot(v, A)) == 6, '그동안 나머지는 그대로 붙잡혀 있다')
    v.listen = {0}; frames(v, run, 2); v.orders = []; v.calls = []; key(v, R.K_V); fire(v, watch); fire(v, tick); check(not v.scripted and not kg(v) and v.g['rtc_bh'] == 0 and any('charge' in str(c) or R.ORD_CHARGE in c for c in v.calls), f'이어서 부대 전체 돌격: 붙잡은 나머지도 나간다 {v.calls} {sorted(v.scripted)}')
    v = scene(); pick(v, 0, 1); key(v, R.K_V); fire(v, tick); v.listen = {0}; frames(v, run, 2); click(v, 0, 70); fire(v, watch); check(not v.scripted and v.g['rtc_bh'] == 0 and not kg(v), '한 병종 돌격 뒤 부대 전체 이동: 모두 풀려 함께 간다')
    v = scene(); v.morder[(1, 0)] = R.ORD_HOLD; v.opos[(1, 0)] = (80.0, 0.0, 0.0); pick(v, 0, 1); key(v, R.K_V); mean = [sum(v.scripted[i][0][c] for i in A) / 6 for c in (0, 1)]
    check(math.dist(mean, [80, 0]) < 0.1 and near({i: [a - b for a, b in zip(v.scripted[i][0], mean)] for i in A}, {i: [v.body[i].o[0] - 2.5, 0] for i in A}), f'가던 중이던 나머지는 가던 곳에 모양 그대로 세운다 {mean}')
    v = scene(); v.morder[(1, 0)] = R.ORD_CHARGE; pick(v, 0, 1); click(v, 20, 30); fire(v, tick); v.orders = []; key(v, R.K_V); check(v.orders == [] and not kg(v) and not v.scripted and v.g['rtc_bh'] == 0, '부대가 이미 돌격 중이면 따로 받은 명령만 푼다')
    v = scene(); v.g.update(infantry_formation_type=1, cavalry_formation_type=3); pick(v, 0, 1); click(v, 20, 30); check(v.g['infantry_formation_type'] == 0 and v.g['cavalry_formation_type'] == 3, '그 부대의 PoP 대형을 끈다(병종까지 끌고 가지 않게)')

    # 정지
    v = scene(); pick(v, 0, 1); click(v, 50, 60)
    for i in B:
        v.body[i].o = [20.0 + i, 30.0, 0.0]
    v.msgs = []; key(v, R.K_B); check(near(spot(v, B), {i: v.body[i].o[:2] for i in B}) and v.orders == [] and v.msgs == [Q['k_stand']] and not spot(v, A), '정지: 고른 병종만 지금 선 자리에')
    # 줄 수·밀집·산개: 고른 병종만
    v = scene(); pick(v, 0, 1); click(v, 50, 60); v.msgs = []; open_form(v, run); press(v, *btn_at(1)); check(near(spot(v, v.scripted), layout([B], 50, 60, yaw, [2])) and v.msgs == [Q['k_rows']] and v.g['rtc_rw0'] == 0 and v.orders == [], f'2열: 서 있던 줄 가운데에서 다시 세운다 {v.msgs}')
    press(v, *btn_at(6)); press(v, *btn_at(6)); check(near(spot(v, v.scripted), layout([B], 50, 60, yaw, [2], [2])) and v.g['rtc_sl0'] == 0, '산개 두 번: 고른 병종의 간격만'); press(v, *btn_at(5)); check(near(spot(v, v.scripted), layout([B], 50, 60, yaw, [2], [1])), '밀집')
    frames(v, run, 4); b = v.g['rtc_bt0']; check([i for i in range(7) if v.ovl[b + UN.BTN_OV * i].get('display') == 1] == [1] and v.ovl[b + UN.BTN_OV * 7 + 1]['text'] == '간격 +1', '대형 버튼은 고른 병종의 줄 수와 간격을 보인다')
    v = scene(); pick(v, 0, 1); open_form(v, run); press(v, *btn_at(0)); check(len(spot(v, B)) == 4 and math.dist([sum(v.scripted[i][0][c] for i in B) / 4 for c in (0, 1)], [1.5, -5]) < 0.1 and not spot(v, A), '명령받은 적 없는 병종은 선 자리에서 줄을 짓는다')

    # 대기열
    def arrive(v, ids):
        for i in ids:
            v.body[i].o = [*v.scripted[i][0][:2], 0.0]
    v = scene(); pick(v, 0, 1); click(v, 50, 60); v.msgs = []; click(v, -30, 60, shift=True)
    # 가상 광선이 가리키는 남쪽 지면을 실제 시야 안에 둔다.
    v.g.update(rtc_py=-4000, rtc_pz=6000, rtc_pitch=-6500)
    click(v, 0, -20, shift=True, drag=(0, -10)); key(v, R.K_V, shift=True)
    check(near(spot(v, B), layout([B], 50, 60, yaw)) and v.msgs == [Q['k_qadd']] * 3 and v.orders == [], f'Shift 명령: 고른 병종의 대기열에 쌓기만 {v.msgs}'); opn(v, 0); frames(v, run, 20); check(info(v)[1] == '4명 줄세움 +3', f'목록에 기다리는 수 {info(v)}'); opn(v, 0)
    fire(v, queue); check(near(spot(v, B), layout([B], 50, 60, yaw)), '도착하기 전에는 그대로'); arrive(v, B); fire(v, queue); check(near(spot(v, B), layout([B], -30, 60, yaw)), '도착하면 다음 자리로')
    arrive(v, B); fire(v, queue); check(near(spot(v, B), layout([B], 0, -20, 0.0)), '셋째: 끌어 세운 방향으로'); arrive(v, B); fire(v, queue); fire(v, tick); check(not spot(v, B) and v.orders == [('order', 1, 0, R.ORD_CHARGE)] and near(spot(v, A), {i: v.body[i].o[:2] for i in A}), '마지막: 그 병종만 돌격, 나머지는 제자리')
    v = scene(); pick(v, 0, 1); click(v, 40, 40, shift=True); check(near(spot(v, B), layout([B], 40, 40, yaw)) and v.msgs == [Q['k_qadd']], '빈 대기열에 쌓으면 바로 출발')
    for j in range(R.QMAX):
        click(v, 10 * j, -40, shift=True)
    check(v.msgs[-1] == Q['q_full'] and v.msgs.count(Q['k_qadd']) == R.QMAX, f'대기열이 가득 차면 알린다 {v.msgs[-1]}')
    v = scene(); pick(v, 0, 0); pick(v, 1, 0, True); click(v, 50, 60); click(v, 0, 80, shift=True); arrive(v, C2); fire(v, queue); check(math.dist(v.scripted[40][0][:2], (0, 80)) < 25 and math.dist(v.scripted[20][0][:2], (50, 60)) < 25, '병종마다 따로 넘어간다')
    v.msgs = []; click(v, 5, 5); fire(v, queue); arrive(v, A + C2); fire(v, queue); check(all(math.dist(v.scripted[i][0][:2], (5, 5)) < 25 for i in A + C2), 'Shift 없는 새 명령이면 대기열을 비운다')
    v = scene(); pick(v, 0, 1); click(v, 50, 60); click(v, 0, 80, shift=True); v.listen = {0}; frames(v, run, 2); click(v, 70, 0); fire(v, queue); arrive_at = dict(v.scripted); fire(v, tick); check(not arrive_at and not v.scripted, '부대 전체 명령이면 병종의 대기열도 비운다')

    # 증원, 대형이 바뀐 병사, 모두 쓰러짐
    v = scene(); pick(v, 0, 1); click(v, 50, 60); fire(v, tick); put(v, 70, 0, -90, 0, 51); put(v, 71, 0, -90, 0, 50); put(v, 72, 0, -90, 1, 51); fire(v, tick)
    check(near(spot(v, B + [70]), {**layout([B], 50, 60, yaw), 70: v.scripted[70][0][:2]}) and 71 not in v.scripted and 72 not in v.scripted and math.dist(v.scripted[70][0][:2], (50, 60)) < 8 and min(math.dist(v.scripted[70][0][:2], v.scripted[i][0][:2]) for i in B) > 1, '새로 온 같은 대형·같은 병종의 병사만 줄에 이어 선다')
    v.div[31] = 2; fire(v, tick); check(31 not in v.scripted and v.aslot[(31, KD.SLOT_KG)] == 0 and 30 in v.scripted, '다른 대형으로 옮긴 병사는 풀린다')
    v.dead |= {30, 32, 33, 70}; fire(v, tick); frames(v, run, 20); fire(v, tick); check(groups(v) == [] and fl(v) == 0, f'병사가 다 쓰러지면 고르기와 명령을 지운다 {groups(v)}')
    v = scene(); pick(v, 0, 1); key(v, R.K_V); fire(v, tick); put(v, 70, 0, -90, 0, 51); fire(v, tick); fire(v, keepline); check(70 not in v.scripted and 70 in kg(v), '돌격하는 병종의 증원은 함께 돌격')

    # 하단 명령은 화면 좌표로 누른다. 27개 원본 명령이 중복 없이 한 번씩 등장한다.
    OD = R.OD
    entries = [(g, o, x, y, w) for g in OD.ROWS for o, x, y, w in OD.rects(g) if o is not None]
    check(sorted(e[1] for e in entries) == list(range(27)), '하단 명령 27개, 원본 번호와 일대일')
    check(OD.BOTTOM + OD.HEIGHT < OD.TIP_FLOOR and OD.TIP_FLOOR + (UN.ROWS + 2)*UN.TIP_DY + UN.TIP_PAD < R.GO_RECT[1],
          '명령과 14줄 목록, 전투 시작 사이의 여백')

    def item(v, order):
        g, o, x, y, w = next(r for r in entries if r[1] == order)
        if P(v, OD.S_GROUP) != g:
            press(v, *tab_at(g))
        return press(v, x + w//2, y + 16)

    v = scene(); opn(v, 0)
    for g in OD.ROWS:
        press(v, *tab_at(g))
        cells = [r for r in OD.rects(g) if r[0] is not None]
        good = True
        for i, (o, x, y, w) in enumerate(cells):
            base = v.g['rtc_bt0'] + UN.BTN_OV*i
            good &= (v.ovl[base+1]['pos'] == (x, y) and v.ovl[base+1]['overlay_set_size'] == (w * 50, 1600)
                     and v.ovl[base+2]['text'] == OD.LABEL[o] and v.ovl[base+2]['display'] == 1)
            for px, py in [(x, y), (x+w-1, y+31)]:
                v.run_script('rtc_ui_zone', px, py)
                good &= v.regs[0] == OD.Z_ITEM+i
        check(good and P(v, OD.S_GROUP) == g and not v.orders, f'F{g} 표시 글·위치와 양 끝 판정, 분류만 눌러서는 전송 없음')
    press(v, *tab_at(4))
    check(not P(v, OD.S_GROUP) and not v.orders, '같은 분류 다시 닫기')
    v = scene(); pick(v, 0, 1); opn(v, 0); item(v, 15)
    check(not v.orders and P(v, OD.S_GROUP) == 4 and P(v, UN.S_TIP) == 1 and P(v, UN.S_TIPY) >= OD.TIP_FLOOR, '병종 단독 무장 제한, 병종 목록 동시 표시')
    item(v, 18); check(not v.orders, '지시 사격 전 발사 차단')
    v.g.update(rtc_vm0=2, rtc_vf0=1, rtc_vt0=450)
    item(v, 17)
    check(v.orders == [('order', 1, 0, 17)] and P(v, OD.S_FIRE) == 1 and v.g['rtc_vm0'] == v.g['rtc_vf0'] == v.g['rtc_vt0'] == 0 and
          v.ovl[v.g['rtc_bt0']+OD.HEADER+1]['text'] == '소속 부대 전체  10명', '선택 병종 4명의 소속 부대 10명, 자동 일제 사격 해제')
    for o in (18, 19, 20, 21, 12, 13):
        v.orders = []; item(v, o)
        check(v.orders == [('order', 1, 0, o)], f'사격 명령 {o} 한 번, 병종 선택 유지')
    v = scene(); v.listen = {0, 1, 3}; frames(v, run, 2)
    for o in (9, 10, 15, 16, 3, 4):
        v.orders = []; item(v, o)
        check(v.orders == [('order', 1, k, o) for k in (0, 1)] and not P(v, OD.S_GROUP), f'무장 {o} 빈 부대 제외, 명령 후 접기')
    v = scene()
    sent = lambda: [c[2] for c in v.calls if c[0] == 'team_give_order_from_order_panel']
    item(v, 14); check(not sent() and P(v, OD.S_CONFIRM) == 2, '퇴각은 한 번에 실행되지 않는다')
    press(v, *tab_at(4)); item(v, 14); check(not sent(), '다른 분류로 바꾸면 퇴각 확인 폐기')
    item(v, 14); check(sent() == [14], '두 번째 퇴각 클릭에 한 번 전송')
    # '따라와'는 살아 있는 대역이 목적지다. 대역 제외판은 명령을 보내지 않아야 한다.
    v.calls = []
    item(v, 1)
    check(sent() == ([1] if R.DECOY else []), '따라와 한 번' if R.DECOY else '대역 없이 따라와 차단')
    for o in (2, 5, 6, 11):
        v.calls = []; item(v, o); check(sent() == [o], f'이동 명령 {o} 한 번')
    v = scene(dep=True); item(v, 2); item(v, 13); item(v, 10)
    check(not v.orders and not sent(), '배치 중 돌격·사격·무장 차단')
    item(v, 0); check(P(v, OD.S_POINT) == 2 and not P(v, OD.S_GROUP), '위치 지정 뒤 지면 클릭 대기')
    click(v, 30, 50); check(not P(v, OD.S_POINT) and v.g['rtc_pk1'] == 1, '위치 지정 한 번으로 배치')
    # 사격 명령은 부대 전체
    from rtc_patch import GK
    gk = lambda v, n: next(iter({v.gkey(GK[n]), v.gkey(GK[n], 1)} - {None, -1, 0}))  # noqa: E731
    v = scene(); pick(v, 0, 1); v.clicked = {gk(v, 'volley')}; frames(v, run, 1); check(Q['k_fire'] in v.msgs and v.g['rtc_vm0'] == 1 and v.g['rtc_vm1'] == 0 and groups(v) == [(0, 51, 1, 0)], f'수동 일제 사격: 고른 병종의 부대 전체에 내리고 알린다 {v.msgs}')

    # 배치 중: 순간 이동, 배치 거리, 전투 시작 때 그 자리에 붙잡음
    v = scene(dep=True); pick(v, 0, 1); click(v, 50, 60); lay = layout([B], 50, 60, yaw); check(near({i: tuple(v.body[i].o[:2]) for i in B}, lay) and all(v.body[i].o[0] == j for j, i in enumerate(A)) and v.msgs == [Q['k_put']] and v.orders == [], f'배치 중: 고른 병종만 그 자리에 놓는다 {v.msgs}')
    opn(v, 0); frames(v, run, 20); check(info(v)[1] == '4명 배치함', f'목록에 배치함 {info(v)}'); opn(v, 0)
    v.msgs = []; click(v, 350, 0); check(v.msgs == [Q['dep_far']] and near({i: tuple(v.body[i].o[:2]) for i in B}, lay), '배치 거리 밖이면 알리고 옮기지 않는다'); v.run_script('rtc_dep_hold'); check(near(spot(v, B), lay), '배치 중에도 그 자리에 붙잡는다')
    open_form(v, run); press(v, *btn_at(1)); lay = layout([B], 50, 60, yaw, [2]); check(near({i: tuple(v.body[i].o[:2]) for i in B}, lay), '배치 중 2열: 그 병종만 다시 세운다'); v.orders = []
    v.clicked = {R.K_ENTER}; frames(v, run, 1); fire(v, tick); fire(v, tick); check(v.g['rtc_dep'] == 3 and near(spot(v, B), lay) and all(v.scripted[i][1] == 'attack' for i in B) and not spot(v, A) and kg(v) == set(B), f'전투 시작: 배치한 병종은 그 자리를 지키고 나머지는 원래 명령으로 {sorted(v.scripted)}')
    v = scene(dep=True); pick(v, 0, 1); click(v, 50, 60); v.listen = {0}; frames(v, run, 2); click(v, -20, 10); check(near({i: tuple(v.body[i].o[:2]) for i in A + B}, layout([sorted(A + B)], -20, 10, yaw)) and not kg(v), '배치 중 부대 전체를 놓으면 함께 선다')

    # 카메라를 끄면 병종 대신 그 대형을 고른 것으로. 따로 받은 명령은 이어진다
    v = scene(); pick(v, 0, 1); click(v, 50, 60); v.run_script('rtc_cam_off'); check(v.listen == {0} and fl(v) == KD.FL_KN and kg(v) == set(B), f'카메라를 끄면 병종의 대형을 듣게 한다 {v.listen}'); fire(v, tick); check(len(spot(v, B)) == 4, '꺼도 따로 받은 명령은 이어진다')

    # 묶음이 가득 참
    v = scene()
    # 화면 로드가 이미 사용한 표식 슬롯도 선택 명령으로 달라지면 실패한다.
    def outside():
        return {k: x for k, x in v.aslot.items() if k[0] == v.player and k[1] >= UN.S_LS + UN.ROWS}
    before_select = outside()
    for j in range(KD.KMAX + 1):
        put(v, 200 + j, j, -30, 2, 300 + j)
    for j in range(KD.KMAX):
        v.run_script('rtc_kd_sel', 1, 2, 300 + j, 1)
    v.msgs = []; v.run_script('rtc_kd_sel', 1, 2, 300 + KD.KMAX, 1)
    check(v.msgs == [Q['k_full']] and len(groups(v)) == KD.KMAX and outside() == before_select, '열여섯을 넘으면 알리고 정한 슬롯 밖에 쓰지 않는다')
    v.run_script('rtc_kd_sel', 1, 2, 316, 0)
    check(groups(v) == [(2, 316, 1, 0)], '명령 없는 16묶음에서 일반 클릭으로 한 번에 교체')
    v.run_script('rtc_kd_unsel')
    for j in range(KD.KMAX):
        v.run_script('rtc_kd_sel', 1, 2, 300 + j, 1)
    v.run_script('rtc_kd_names'); click(v, 0, 90); check(len(spot(v, range(200, 217))) == KD.KMAX and v.msgs[-1] == Q['k_moved'], '열여섯 병종을 한 번에 보낸다')
    saved = groups(v); v.run_script('rtc_kd_sel', 1, 2, 316, 0)
    check(groups(v) == saved and v.msgs[-1] == Q['k_full'], '명령 중인 16묶음에서 교체 실패 시 선택과 명령 보존')
    sl = [R.SLOT_TK, R.SLOT_TX, R.SLOT_TY, R.SLOT_TN, R.SLOT_TP, R.SLOT_DH, UN.SLOT_TI, UN.SLOT_CLS, SP_.SLOT_UN, SP_.SLOT_U0, SP_.SLOT_SEEN, SP_.SLOT_UK, KD.SLOT_KG]
    rng = [(R.QB, R.QB + R.QW * 9), (1800, 1809), (UN.HD, UN.HD + UN.HW * 9), (UN.CLS, UN.CLS + UN.NICON * 9), (UN.LS, UN.S_END), (SP_.RB, SP_.RB + SP_.RW * SP_.RMAX), (KD.KQB, KD.KQB + R.QW * KD.KMAX), (KD.KB, KD.KB + KD.KW * KD.KMAX), (KD.S_KO, KD.S_KO + 36), (KD.S_BO, KD.S_BO + 9), (UN.S_LTOP, UN.S_LS + UN.ROWS)]
    check(len(set(sl)) == len(sl) and all(a[1] <= b[0] for a, b in zip(rng, rng[1:])), f'병사·플레이어 에이전트 슬롯이 겹치지 않는다 {rng}')

    # 사수 AI는 줄 자리에 붙잡은 병사를 건너뛴다
    s = mod.sym(mod.scripts()[R.SHOOTER][2]); check(s[5:9] == ['try_begin', f'agent_slot_eq :l0 {R.SLOT_ROUT} 0', f'agent_slot_eq :l0 {R.SLOT_TK} 0', 'agent_get_horse :l1 :l0'], f'{R.SHOOTER}: 붙잡은 병사를 건너뛴다 {s[5:9]}')

    # 화면 정보(초상화·막대·탄약): 자유 카메라 동안만 숨기고, 화면 run이 같은 프레임에 되돌린다
    v = scene(); v.g['rtc_t0'] = 5; v.prsnt = {R.CAM}; fire(v, hud); check(v.hud == 0, '자유 카메라 동안 전투 정보 숨김')
    frames(v, run, 1)
    check(v.hud == 1 and run[6 if surface else 0] == 'show_hud 1', '같은 프레임의 화면 run 시작부에서 되돌린다')
    got = []
    for g, pr in ((dict(rtc_cam=0), {R.CAM}), (dict(rtc_cam=1), set()), (dict(rtc_cam=1, rtc_t0=0), {R.CAM}), (dict(rtc_cam=-1, rtc_t0=5), {R.CAM})):
        v.g.update(g); v.prsnt = pr; v.hud = 0; fire(v, hud); got.append(v.hud)
    check(got == [1] * 4, f'카메라를 껐거나 화면이 닫혔거나 아직 한 번도 돌지 않았으면 보인다 {got}')

    # 마구 섞어 명령해도: 따로 명령받은 병사는 늘 있는 묶음의 제 병종이고, 묶음은 대형·병종마다 하나, 풀린 병사에게 병종 줄 자리가 남지 않는다
    rnd = random.Random(11); v = scene(); bad = []
    for t in range(150):
        a = rnd.randrange(11)
        if a < 4:
            k, i = rnd.choice(((0, 0), (0, 1), (1, 0))); v.run_script('rtc_kd_sel', 1, k, 50 + i, rnd.randrange(2)); frames(v, run, 1)
        elif a == 4:
            v.listen = {rnd.randrange(2)}; frames(v, run, 1)
        elif a == 5:
            key(v, rnd.choice((R.K_V, R.K_B)), rnd.random() < 0.3)
        elif a == 6:
            open_form(v, run); press(v, *btn_at(rnd.randrange(7)))
        elif a == 7:
            arrive(v, list(v.scripted))
        else:
            click(v, rnd.randrange(-80, 80), rnd.randrange(-80, 80), rnd.random() < 0.4, rnd.choice((None, (0, 0))))
        for tr in (watch, keepline, tick, queue, qtick):
            fire(v, tr)
        G = [(j, P(v, KD.KB + KD.KW * j) - 1, P(v, KD.KB + KD.KW * j + KD.K_TRP), P(v, KD.KB + KD.KW * j + KD.K_ORD)) for j in range(KD.KMAX)]; used = {j: (d, tp, o) for j, d, tp, o in G if d >= 0}
        for i in A + B + C2:
            g = v.aslot.get((i, KD.SLOT_KG), 0); tk = v.aslot.get((i, R.SLOT_TK), 0)
            if g and used.get(g - 1, ())[:2] != (v.div[i], v.atrp[i]) or (tk >= KD.TK0 and tk - KD.TK0 != g - 1) or (g and used[g - 1][2] == KD.O_LINE) != (tk >= KD.TK0) or (tk >= KD.TK0 and i not in v.scripted) or (not tk and i in v.scripted):
                bad.append((t, a, i, g, tk, used.get(g - 1), i in v.scripted))
        if len({x[:2] for x in used.values()}) != len(used) or v.loud or any(not 0 <= v.div[i] < 9 for i in A + B + C2):
            bad.append((t, a, used, v.loud[:1]))
    check(bad == [], f'명령 150번을 마구 섞어도 상태가 어긋나지 않는다 {bad[:3]}')


def form_tests(mod, out, cam, run, trig):
    """저장 편성(rtc_form.py): 규칙 값 읽기, 배정, 증원, 지키기·편성대로와의 순서, 배치·Immersive 계획, 화면(편집·적용·취소·복사), 자리."""
    FO = R.FO; Q = R.Q; ST = FO.T(R); TX = dict(R.TEXTS); P = lambda v, s: v.aslot.get((v.player, s), 0)  # noqa: E731
    enc = lambda rows, mode=1, ver=1: [10 * ver + mode, *[(d + 1) * 10000 + n if d is not None else 0 for d, n in rows], *[0] * (4 - len(rows))]  # noqa: E731

    def setrule(v, trp, vals):
        for i, x in enumerate(vals):
            v.tslot[(trp, FO.SL + i)] = x

    def decode(v, trp):
        v.run_script('rtc_fo_rule', trp); return v.regs[0], [(v.regs[1 + i], v.regs[5 + i]) for i in range(4) if v.regs[1 + i] >= 0]
    check(R.pf.SLOT_RESERVED['trp'] >= set(range(FO.SL, FO.SL + 5)), '병종 슬롯 980~984를 이식 단계의 예약 구역에 올려 둠')
    # ---- 값 읽기
    v = VM(mod); v.heroes = {90}
    for name, trp, vals, want in (
            ('기존 세이브(0)', 50, [0] * 5, (0, [])), ('비율 60/40', 50, enc([(0, 60), (8, 40)]), (1, [(0, 60), (8, 40)])), ('네 줄', 50, enc([(0, 25), (1, 25), (2, 25), (3, 25)]), (1, [(0, 25), (1, 25), (2, 25), (3, 25)])),
            ('합이 99', 50, enc([(0, 60), (8, 39)]), 0), ('합이 101', 50, enc([(0, 60), (8, 41)]), 0), ('인원', 50, enc([(4, 20)], 2), (2, [(4, 20)])), ('인원 줄 없음', 50, enc([], 2), 0),
            ('가운데 빈 줄', 50, enc([(0, 60), (None, 0), (8, 40)]), (1, [(0, 60), (8, 40)])), ('동료', 90, enc([(6, 1)], 3), (3, [(6, 1)])), ('동료 값이 병종에', 50, enc([(6, 1)], 3), 0),
            ('병종 값이 동료에', 90, enc([(0, 100)]), 0), ('모르는 판', 50, enc([(0, 100)], 1, 2), 0), ('모르는 방식', 50, [14, 10100, 0, 0, 0], 0), ('음수', 50, [11, -10100, 20100, 0, 0], 0),
            ('값 0', 50, [11, 10000, 20100, 0, 0], 0), ('부대 번호 0', 50, [11, 100, 0, 0, 0], 0), ('부대 번호 넘침', 50, [11, 82 * 10000 + 100, 0, 0, 0], 0),
            ('분대 번호는 속한 병과로', 50, enc([(9 + 2, 70), (18 + 5, 30)]), (1, [(2, 70), (5, 30)]))):
        setrule(v, trp, vals); before = dict(v.tslot); got = decode(v, trp)
        check((got == want if want != 0 else got[0] == 0) and v.tslot == before, f'규칙 값: {name} → {got}')

    # ---- 배정
    def scene(dep=False):
        v = VM(mod); v.files = {}; v.time = 1000; v.live = True; v.g['deathcam_on'] = 0; v.body = {v.player: Pos()}; v.heroes = {90}
        if dep:
            v.g['rtc_dreq'] = 2
        v.exec(trig[0][1]); v.msgs = []; v.orders = []
        return v
    nid = [200]

    def put(v, trp, div, n=1, team=1, party=None):
        ids = []
        for _ in range(n):
            i = nid[0]; nid[0] += 1; q = Pos(); q.o = [float(i % 40), float(i // 40), 0.0]; v.body[i] = q; v.teams[i] = team; v.div[i] = v.cls[i] = div; v.atrp[i] = trp; v.aslot[(i, R.SLOT_DIV)] = div; ids.append(i)
            if party:
                v.apty[i] = party
        return ids
    k0 = next(i for i, (_, _, s) in enumerate(R.TRIGGERS) if 'call_script rtc_fo_deal' in s); spawn, frame = trig[k0 - 1], trig[k0]; keep = trig[k0 + 1]
    check(R.TRIGGERS[k0 - 1][0][0] == R.SPAWN_TRIGGER and R.TRIGGERS[k0][0][0] == '0.000000' and R.TRIGGERS[k0 + 1][2] and 'call_script rtc_un_new' in keep[1], '트리거: 병사가 나옴 → 다음 프레임 배정 → 지키기 순서')
    cnt = lambda v, ids: [sum(v.div[i] == d for i in ids) for d in range(9)]  # noqa: E731
    same46 = lambda v, ids: all(v.aslot[(i, R.SLOT_DIV)] == v.div[i] for i in ids)  # noqa: E731

    def arrive(v):
        fire(v, spawn); fire(v, frame); fire(v, frame)
    for extra in (256, 512, 768):
        for pending, expected in ((0, []), (64, [1, 2]), (128, [1]), (192, [1])):
            v = scene(); v.g['rtc_fl'] = 16 | extra | pending
            fired = [i for i in range(1, 5) if fire(v, frame)]
            check(fired == expected and v.g['rtc_fl'] == 16 | extra, f'병종 비트 {extra}와 배정 {pending} 독립 처리 {fired}')
    # 시작: 깃발은 시작 트리거가 세우고, 첫 프레임이 아니라 그다음 프레임에 배정한다
    v = scene(); setrule(v, 50, enc([(0, 60), (8, 40)])); v.party = [('trp_player', 1), (50, 10), (51, 5), (90, 1)]; a = put(v, 50, 0, 10); b = put(v, 51, 1, 5); h = put(v, 90, 2); ally = put(v, 50, 0, 4, party='p_ally'); foe = put(v, 50, 0, 4, team=2)
    check(v.g['rtc_fl'] & FO.FL_NEW and fire(v, frame) and cnt(v, a)[8] == 0, '전투 시작: 첫 프레임에는 기다린다')
    check(fire(v, frame) and cnt(v, a) == [6, 0, 0, 0, 0, 0, 0, 0, 4] and same46(v, a) and not fire(v, frame), f'다음 프레임에 60/40 배정, 병과와 슬롯 46을 함께 {cnt(v, a)}')
    check([v.div[i] for i in a] == [0, 8, 0, 8, 0, 0, 8, 0, 8, 0], f'나온 차례대로 고르게 {[v.div[i] for i in a]}')
    check(cnt(v, b)[1] == 5 and all((i, SP.SLOT_UN) not in v.aslot or v.aslot[(i, SP.SLOT_UN)] == 0 for i in b + h + ally + foe) and cnt(v, ally + foe)[0] == 8, '규칙이 없는 병종·동료, 동맹과 적의 같은 병종은 그대로')
    check(P(v, FO.S_RSV) == 1 | 1 << 8 and P(v, FO.S_FO) == 1 and v.orders == [], '보낼 곳을 예약으로 적고, 명령은 내지 않는다')
    # 증원: 어떻게 나뉘어 와도 누계로 같은 결과. 죽은 만큼 다시 채우지 않는다
    want = None
    for waves in ((37,), (1, 36), (10, 10, 10, 7), (1,) * 37):
        v = scene(); setrule(v, 50, enc([(0, 50), (3, 30), (8, 20)])); ids = []
        for w in waves:
            ids += put(v, 50, 0, w); arrive(v); v.dead.update(ids[:1])
        want = want or [v.div[i] for i in ids]; check([v.div[i] for i in ids] == want, f'비율 50/30/20, 증원 {len(waves)}번에 나눠 와도 같다 {cnt(v, ids)}')
    check(cnt(v, ids) == [19, 0, 0, 11, 0, 0, 0, 0, 7], f'37명: 목표 18.5·11.1·7.4에서 한 명 안쪽 {cnt(v, ids)}')
    for rows, d in (([(5, 40), (2, 60)], 2), ([(5, 50), (2, 50)], 5)):
        v = scene(); setrule(v, 50, enc(rows)); i, = put(v, 50, 0); arrive(v); check(v.div[i] == d, f'한 명이면 비율이 가장 큰 곳(같으면 앞줄) {rows} → {v.div[i]}')
    v = scene(); setrule(v, 50, enc([(4, 3), (5, 2)], 2)); ids = put(v, 50, 1, 4); arrive(v); c1 = cnt(v, ids); v.dead.update(ids[:2]); more = put(v, 50, 1, 5); arrive(v)
    check(c1 == [0, 0, 0, 0, 3, 1, 0, 0, 0] and cnt(v, more) == [0, 4, 0, 0, 0, 1, 0, 0, 0], f'인원: 화면 순서로 채우고 나머지는 부대 창의 병과, 죽은 만큼 다시 채우지 않는다 {c1} {cnt(v, more)}')
    v = scene(); setrule(v, 90, enc([(6, 1)], 3)); i, = put(v, 90, 2); arrive(v); check(v.div[i] == 6, '동료는 정한 부대로')
    v = scene(); setrule(v, 50, enc([(0, 60), (8, 30)])); ids = put(v, 50, 2, 5); arrive(v); check(cnt(v, ids)[2] == 5 and P(v, FO.S_FO) == 0 and not any(s == SP.SLOT_UN and x for (_, s), x in v.aslot.items()), '합이 맞지 않는 값: 아무것도 하지 않는다')
    v = scene(); v.g['rtc_on'] = 0; setrule(v, 50, enc([(8, 100)])); ids = put(v, 50, 0, 3); arrive(v); check(cnt(v, ids)[0] == 3, '전장 지휘를 끈 전투에서는 배정하지 않는다')
    # 규칙 표가 가득 차면 새 병종은 그대로
    v = scene(); v.aslot[(v.player, FO.S_FN)] = FO.FMAX; setrule(v, 50, enc([(8, 100)])); i, = put(v, 50, 0); arrive(v); check(v.div[i] == 0, '규칙 표가 가득 차면 그 병종은 부대 창의 병과 그대로')
    check(FO.FB + FO.FW * FO.FMAX < 10000 and FO.FB > UN.S_END, '규칙 표 슬롯은 부대 카드의 슬롯 뒤')
    # 지키기: 명령 뒤 되돌림, 원본이 옮긴 것
    v = scene(); setrule(v, 50, enc([(0, 50), (4, 50)])); ids = put(v, 50, 0, 8); arrive(v); v.listen = {0}; before = dict(v.div); v.exec(SP.hold_after([f'team_give_order 1 0 {R.ORD_STAND}']))
    check(v.back == 4 and v.div == before and same46(v, ids), f'명령 뒤 엔진이 되돌린 {v.back}명을 바로 다시 저장 편성의 대형으로')
    v.div[ids[1]] = 3; fire(v, keep); check(v.div == before, '지키기 트리거: 다른 대형으로 옮겨진 병사를 되돌린다')
    # 이번 전투의 나누기·합치기가 저장 편성보다 앞, 편성대로는 저장 편성으로
    v = scene(); v.exec(cam[-60.0]); v.orders = []; setrule(v, 50, enc([(0, 60), (4, 40)])); ids = put(v, 50, 0, 20); arrive(v); plan = dict(v.div); v.listen = {0, 4}; v.run_script('rtc_un_merge', 1, 1 | 1 << 4)
    check(cnt(v, ids)[0] == 20, f'합치기: 저장 편성으로 나뉜 두 대형을 하나로 {cnt(v, ids)}')
    more = put(v, 50, 0, 10); arrive(v); fire(v, keep); check(cnt(v, more)[0] == 10, f'증원: 저장 편성으로 배정한 뒤 이번 전투의 합치기를 따른다 {cnt(v, more)}')
    v.run_script('rtc_un_reset', 1); check({i: v.div[i] for i in ids} == {i: plan[i] for i in ids} and cnt(v, more) == [6, 0, 0, 0, 4, 0, 0, 0, 0], f'편성대로: 저장 편성으로 돌아간다 {cnt(v, ids)} {cnt(v, more)}')
    check(all(v.aslot[(i, SP.SLOT_UN)] == v.div[i] + 1 and v.aslot.get((i, SP.SLOT_U0), 0) == 0 for i in ids + more) and P(v, SP.S_ANY) == 0, '편성대로 뒤에도 저장 편성의 대형을 계속 지킨다')
    v.listen = {0}; b0 = dict(v.div); v.exec(SP.hold_after([f'team_give_order 1 0 {R.ORD_STAND}'])); check(v.div == b0 and v.back >= 8, '편성대로 뒤의 명령에도 그대로')
    n = len(v.msgs); v.run_script('rtc_un_reset', 1); check(v.msgs[n:] == [Q['u_noch']], '되돌릴 것이 없으면 알리기만')
    v = scene(); v.exec(cam[-60.0]); setrule(v, 50, enc([(0, 60), (4, 40)])); ids = put(v, 50, 0, 20); v.ray = ((10.0, 20.0, 30.0), (0.0, 0.0, -1.0)); v.run_script('rtc_un_split', 1, 0, 0, 0, 50, 7)
    check(cnt(v, ids) == [6, 0, 0, 0, 8, 0, 0, 6, 0], f'배정이 남은 순간에 나누면 배정을 먼저 한다 {cnt(v, ids)}')
    # 예약: 나누기가 고르는 빈 대형에서 빠지고 카드에 보인다
    v = scene(); v.exec(cam[-60.0]); setrule(v, 50, enc([(0, 60), (1, 40)])); v.party = [(50, 9)]; put(v, 51, 0, 9); arrive(v); v.listen = {0}; frames(v, run, 30)
    card = lambda k, i: v.ovl[first_card(v) + UN.CARD_OV * k + UN.O_LINE + i]['text']  # noqa: E731
    check(card(1, 3) == TX['c_rsv'] and card(2, 3) == TX['c_none'], f'카드: 저장 편성이 보낼 곳으로 잡은 빈 대형은 예약 {card(1, 3)} {card(2, 3)}')
    v.mouse = (SP.BTN_X[0] + SP.BTN_W // 2, SP.BTN_Y + 10); lclick(v, run); check(P(v, SP.S_DST) == 3, f'나누기 창: 예약된 대형을 건너뛰고 다음 빈 대형 {P(v, SP.S_DST)}')
    # 배치: 배정이 먼저, 그 뒤 붙잡음. 배치 중 온 증원도 공격하지 않게
    v = scene(dep=True); setrule(v, 50, enc([(0, 50), (4, 50)])); ids = put(v, 50, 0, 8); dtr = next(t for t in trig if any('rtc_dep_enter' in s for s in t[1]))
    for _ in range(R.DEP_WAIT):
        fire(v, dtr)      # 배정 트리거가 한 번도 돌지 않았어도
    check(v.g['rtc_dep'] == 2 and cnt(v, ids) == [4, 0, 0, 0, 4, 0, 0, 0, 0] and all(v.scripted[i][1] == 'no_attack' for i in ids), '배치에 들어가기 앞에 배정을 마친다')
    more = put(v, 50, 0, 2); arrive(v); check(cnt(v, more) == [1, 0, 0, 0, 1, 0, 0, 0, 0] and all(v.scripted[i][1] == 'no_attack' for i in more), '배치 중에 나온 병사: 배정하고 공격하지 않게 붙잡는다')
    # Immersive 계획만 고른 전투: 옛 대형의 줄 번호를 버리고 다시 받게 한다
    v = scene(); v.tslot[('trp_player', R.IP_PLAN)] = 1; setrule(v, 50, enc([(0, 50), (4, 50)])); ids = put(v, 50, 0, 4); ot = put(v, 51, 1, 2)
    for n, i in enumerate(ids + ot):
        v.aslot[(i, FO.IP_ON)] = 1; v.scripted[i] = ((0, 0, 0), 'attack', 1)
    for k in range(4):
        v.tslot[('trp_player', R.IP_SLOTS[1] + k)] = 4
    arrive(v); check(all(v.aslot[(i, FO.IP_ON)] == 0 for i in ids + ot) and all(v.tslot[('trp_player', R.IP_SLOTS[1] + k)] == 0 for k in range(4)) and sorted(v.cleared) == [i for i in ids if v.div[i] == 4], 'Immersive 계획: 줄 번호를 처음부터 다시, 옮긴 병사의 옛 자리는 지움')

    # ---- 화면
    head, sc = prsnt_ops(mod, out, FO.SCREEN); check(head.split()[1] == '0', f'부대 편성 화면 {head}')

    def screen(party, rules=None, frm=0, cls=None, files=None):
        v = VM(mod); v.files = files or {}; v.heroes = {90, 91}; v.party = [('trp_player', 1), *party]; v.trcls = cls or {}
        for t, r in (rules or {}).items():
            setrule(v, t, r)
        v.run_script('rtc_fo_open', frm); v.exec(sc[-60.0]); v.msgs = []; return v
    ui = lambda v, n: v.tslot.get((ST, FO.UI + n), -1)  # noqa: E731

    def press(v, n, val=0):
        assert ui(v, n) != -1, f'버튼 {n} 없음'
        v.tp = (ui(v, n), val); v.started = []; v.duration = None; v.exec(sc[-62.0]); re_ = v.started == [FO.SCREEN]
        if re_:
            v.ovl = {}; v.exec(sc[-60.0])
        return re_
    txts = lambda v: [o.get('text') for o in v.ovl.values() if o.get('display', 1)]  # noqa: E731
    saved = lambda v, t: [v.tslot.get((t, FO.SL + i), 0) for i in range(5)]  # noqa: E731
    pv = lambda v: [v.tslot[(ST, FO.PV + k)] for k in range(9)]  # noqa: E731
    cell = lambda v, n: v.ovl[ui(v, n)]['text']  # noqa: E731
    v = screen([(50, 20), (51, 7), (90, 1)], {51: enc([(1, 5), (3, 1)], 2)}, cls={51: 1, 90: 2})
    tx = txts(v); check(all(x in tx for x in ('병종50', '병종51', '병종90', '20', '7', '1 C0', '2 C1', '3 C2', '인원')) and 'trp_player' not in str(tx), f'목록: 병종과 동료, 인원, 부대 창 병과, 규칙 {tx[:12]}')
    check(pv(v) == [20, 6, 1, 1, 0, 0, 0, 0, 0] and [cell(v, FO.U_PV + k) for k in range(4)] == ['20', '6', '1', '1'] and cell(v, FO.U_PV + 5) == '-', f'미리 보기 {pv(v)}')
    check(cell(v, FO.U_SUM) == TX['f_s0'] and ui(v, FO.U_LT) == -1 and ui(v, FO.U_NUM) == -1 and not v.ovl[ui(v, FO.U_FOOT)]['display'], '규칙이 없으면 보낼 곳 줄이 없다')
    check(press(v, FO.U_MODE + 1) and cell(v, FO.U_SUM) == '합계 100%' and v.ovl[ui(v, FO.U_NUM)]['overlay_set_val'] == 100 and cell(v, FO.U_FOOT) == '적용하지 않은 병종 1개', '비율을 고르면 부대 창의 병과 100%에서 시작')
    ov = v.ovl; check(not press(v, FO.U_NUM, 60) and v.ovl is ov and cell(v, FO.U_SUM) == '합계 60%: 40%를 더 정하세요.', '값 상자는 화면을 새로 열지 않고 합계만 고친다')
    check(press(v, FO.U_GT + 1) and v.ovl[ui(v, FO.U_NUM + 1)]['overlay_set_val'] == 40 and cell(v, FO.U_SUM) == '합계 100%' and pv(v)[:3] == [12, 14, 1], f'둘째 줄: 쓰지 않은 다음 병과, 남은 %가 들어간다 {pv(v)}')
    check(press(v, FO.U_LT + 1) and ui(v, FO.U_NUM + 1) == -1 and press(v, FO.U_LT + 1) and pv(v)[8] == 8, '< 단추: 없음을 지나 9번으로 돌아간다(1번은 첫 줄이 쓰고 있어 건너뜀)')
    check(saved(v, 50) == [0] * 5 and cell(v, FO.U_CANCEL) == '취소', '적용 전에는 병종 슬롯이 그대로, 버릴 것이 있으면 버튼은 취소')
    press(v, FO.U_NUM, 50); check(press(v, FO.U_OK) and v.msgs[-1] == Q['f_bad'] and saved(v, 50) == [0] * 5, '합이 100이 아니면 적용을 막고 까닭을 알린다')
    press(v, FO.U_NUM, 60); v.msgs = []; check(press(v, FO.U_OK) and v.msgs == [Q['f_done']] and saved(v, 50) == enc([(0, 60), (8, 40)]) and saved(v, 51) == enc([(1, 5), (3, 1)], 2) and not v.ovl[ui(v, FO.U_FOOT)]['display'], f'적용: {saved(v, 50)}')
    v.msgs = []; press(v, FO.U_OK); check(v.msgs == [Q['f_same']] and cell(v, FO.U_CANCEL) == TX['f_close'], '바꾼 것이 없으면 알리기만, 버튼은 닫기')
    # 다시 열어도 같은 값, 전투 배정이 미리 보기와 같다
    v.run_script('rtc_fo_open', 0); v.exec(sc[-60.0]); check(cell(v, FO.U_SUM) == '합계 100%' and v.ovl[ui(v, FO.U_NUM)]['overlay_set_val'] == 60, '다시 열면 저장한 규칙이 보인다')
    for rows, mode, n in (([(0, 33), (2, 33), (5, 34)], 1, 157), ([(0, 1), (2, 98), (5, 1)], 1, 251), ([(3, 25), (2, 25), (5, 25), (7, 25)], 1, 99), ([(3, 10), (2, 200), (5, 25)], 2, 150), ([(3, 10)], 2, 4)):
        w = screen([(50, n)], {50: enc(rows, mode)}, cls={50: 1}); b = scene(); setrule(b, 50, enc(rows, mode)); ids = put(b, 50, 1, n); arrive(b); check(pv(w) == cnt(b, ids), f'미리 보기 = 실제 배정 {rows} {n}명 {pv(w)}')
    # F12 문서 사례. 저장할 요청량과 병력 한도에 따른 카드 합계가 다르다.
    w = screen([(50, 11)], cls={50: 8})
    press(w, FO.U_MODE + 2); press(w, FO.U_NUM, 59)
    check(cell(w, FO.U_SUM) == '요청 59명, 보유 한도 11명 배치' and sum(pv(w)) == 11, 'F12 59명 요청 시 제한 사유와 카드 11명')
    press(w, FO.U_OK); w.run_script('rtc_fo_open', 0); w.exec(sc[-60.0])
    check(cell(w, FO.U_SUM) == '요청 59명, 보유 한도 11명 배치' and sum(pv(w)) == 11, 'F12 다시 열어도 요청과 배치 구분')
    # 인원 방식, 값 0, 나누지 않음
    v = screen([(50, 20)], cls={50: 8}); press(v, FO.U_MODE + 2); check(v.ovl[ui(v, FO.U_NUM)]['overlay_set_val'] == 10 and pv(v)[0] == 10 and cell(v, FO.U_SUM) == '나머지 10명은 부대 창의 병과에 섭니다.', f'인원: 다음 병과(9번 다음은 1번)에 절반 {pv(v)}')
    press(v, FO.U_NUM, 9999); check(pv(v)[0] == 20 and cell(v, FO.U_SUM) == '요청 9999명, 보유 한도 20명 배치', 'F12 초과 요청과 실제 배치 인원 구분'); press(v, FO.U_GT + 2); press(v, FO.U_NUM, 0); press(v, FO.U_NUM + 2, 7); press(v, FO.U_OK)
    check(saved(v, 50)[0] == 12 and saved(v, 50)[2:] == [0, 0, 0] and saved(v, 50)[1] % 10000 == 7, f'값이 0인 줄은 지우고 앞으로 당긴다 {saved(v, 50)}')
    press(v, FO.U_NUM, 0); press(v, FO.U_OK); check(saved(v, 50) == [0] * 5 and ui(v, FO.U_NUM) == -1, '모두 0이면 나누지 않음')
    press(v, FO.U_MODE + 1); press(v, FO.U_OK); check(saved(v, 50) == enc([(8, 100)]), '비율 100% 한 곳'); press(v, FO.U_MODE); press(v, FO.U_OK); check(saved(v, 50) == [0] * 5, '나누지 않음으로 되돌려 적용')
    # 같은 곳을 두 번 고를 수 없다
    v = screen([(50, 20)]); press(v, FO.U_MODE + 1)
    for _ in range(25):
        press(v, FO.U_GT + 1); press(v, FO.U_LT + 2); press(v, FO.U_GT + 3); u = [v.tslot[(ST, FO.EB + FO.E_ROW + 2 * i)] for i in range(4)]; u = [x for x in u if x >= 0]
        if len(set(u)) != len(u):
            check(False, f'같은 곳을 두 번 {u}'); break
    else:
        check(True, '보낼 곳은 서로 다르다')
    # 동료
    v = screen([(50, 3), (90, 1), (91, 1)], cls={90: 2}); press(v, 1); check(ui(v, FO.U_MODE) == -1 and TX['f_asis'] in txts(v) and cell(v, FO.U_SUM) == TX['f_sh'], '동료: 부대 하나만 고른다')
    press(v, FO.U_GT); press(v, FO.U_OK); check(saved(v, 90) == enc([(0, 1)], 3) and pv(v)[0] == 5, f'동료 지정 {saved(v, 90)} {pv(v)}')
    press(v, FO.U_LT); press(v, FO.U_OK); check(saved(v, 90) == [0] * 5, '부대 창대로로 되돌리면 규칙이 없어진다')
    # 복사
    press(v, 1); v.msgs = []; press(v, FO.U_PASTE); check(v.msgs == [Q['f_noclip']], '복사한 것이 없으면 알림'); press(v, 0); press(v, FO.U_MODE + 1); press(v, FO.U_NUM, 70); press(v, FO.U_GT + 1); press(v, FO.U_COPY); press(v, 1); v.msgs = []; press(v, FO.U_PASTE)
    check(v.msgs == [Q['f_kind']], '병종의 규칙은 동료에게 붙일 수 없다')
    v = screen([(50, 10), (51, 10)], {50: enc([(0, 70), (4, 30)])}); press(v, FO.U_COPY); press(v, 1); press(v, FO.U_PASTE); check(pv(v)[0] == 14 and pv(v)[4] == 6 and saved(v, 51) == [0] * 5, '붙여넣기는 적용 전까지 버퍼에만'); press(v, FO.U_OK); check(saved(v, 51) == saved(v, 50) == enc([(0, 70), (4, 30)]), '규칙을 다른 병종에 복사')
    # 모르는 값은 규칙 없음으로 보이고, 고치지 않으면 지우지 않는다
    odd = [21, 10100, 0, 0, 0]; v = screen([(50, 10), (51, 10)], {50: odd}); press(v, 1); press(v, FO.U_MODE + 1); press(v, FO.U_OK); check(saved(v, 50) == odd and saved(v, 51)[0] == 11, '모르는 판의 값은 건드리지 않는다')
    # 합이 틀린 줄이 다른 쪽에 있으면 그 줄로 간다
    v = screen([(100 + i, 5) for i in range(23)]); press(v, 2); press(v, FO.U_PREV)
    check(v.tslot[(ST, FO.F_SEL)] == 2, '첫 쪽 이전은 선택 유지')
    press(v, FO.U_NEXT)
    check(v.tslot[(ST, FO.F_SEL)] == FO.ROWS, '쪽 이동과 동시에 오른쪽 편집 대상 갱신')
    press(v, FO.U_PREV)
    check(v.tslot[(ST, FO.F_SEL)] == 0, '이전 쪽 이동도 첫 줄로')
    v = screen([(100 + i, 5) for i in range(23)]); press(v, FO.U_NEXT); press(v, FO.U_NEXT); press(v, 2); press(v, FO.U_MODE + 1); press(v, FO.U_NUM, 10); press(v, FO.U_PREV); press(v, FO.U_PREV); press(v, 0); press(v, FO.U_OK)
    check((v.tslot[(ST, FO.F_SEL)], v.tslot[(ST, FO.F_PAGE)]) == (20, 2) and '3 / 3' in txts(v), '적용이 막히면 그 병종을 고르고 그 쪽을 연다')
    press(v, FO.U_NEXT); check(v.tslot[(ST, FO.F_PAGE)] == 2, '끝 쪽에서 다음을 눌러도 그대로'); n = v.tslot[(ST, FO.F_SEL)]; press(v, 4); check((n, v.tslot[(ST, FO.F_SEL)], ui(v, 5)) == (20, 22, -1), '끝 쪽: 있는 줄만 고를 수 있다')
    # 취소와 Esc, 온 곳
    for frm in (0, 1):
        for esc in (0, 1):
            v = screen([(50, 10)], frm=frm); press(v, FO.U_MODE + 1); v.started = []; v.duration = None
            if esc:
                v.clicked = {1}; v.exec(sc[-61.0])
            else:
                v.tp = (ui(v, FO.U_CANCEL), 0); v.exec(sc[-62.0])
            check(saved(v, 50) == [0] * 5 and ((v.duration == 0 and v.started == []) if frm == 0 else v.started == [R.SET]), f'{"Esc" if esc else "취소"}: 버리고 {"설정 화면으로" if frm else "닫음"}')
    v = screen([]); check(TX['f_empty'] in txts(v) and not press(v, FO.U_CANCEL) and v.duration == 0, '병종이 하나도 없으면 안내만'); press(v, FO.U_OK); check(v.msgs == [Q['f_same']], '적용할 것이 없음')
    v = screen([(50, 1)], files={Q['cfg']: {Q['k_off']: 1}}); check(TX['f_noff'] in txts(v) and TX['f_n3'] not in txts(v), '전장 지휘를 껐으면 배정하지 않는다고 적는다')
    v = screen([(50 + i, 1) for i in range(FO.EMAX + 20)]); check(v.tslot[(ST, FO.F_N)] == FO.EMAX and max(s for (t, s) in v.tslot if t == ST) < FO.EB + FO.EW * FO.EMAX, '아주 큰 부대: 편집 줄 한도를 넘지 않는다')
    # 자리: 글과 버튼이 서로 겹치지 않고 카드 안에 든다. 가장 긴 값으로
    for what, rule_, sel_ in (('비율', enc([(0, 25), (1, 25), (2, 25), (3, 24)]), 0), ('인원', enc([(0, 1), (1, 1), (2, 1), (3, 1)], 2), 0), ('동료', enc([(0, 100)]), 8)):
        v = screen([(50 + i, 1234) for i in range(8)] + [(90, 1), (91, 1)], {50 + i: rule_ for i in range(8)})
        for i in range(4):      # 값을 그대로 읽지 못하는 규칙(합 99)도 편집 줄에 직접 넣어 그린다
            v.tslot[(ST, FO.EB + FO.E_ROW + 2 * i)] = i; v.tslot[(ST, FO.EB + FO.E_ROW + 2 * i + 1)] = rule_[1 + i] % 10000
        v.tslot[(ST, FO.EB + FO.E_MODE)] = rule_[0] - 10; v.tslot[(ST, FO.F_SEL)] = sel_; v.tslot[(ST, FO.EB + FO.E_CHG)] = 1
        v.class_names = {k: '가나다라마바사아자' for k in range(9)}; v.ovl = {}; v.exec(sc[-60.0]); boxes = []
        for i, o in v.ovl.items():
            k, t, p = o['kind'], o.get('text') or '', o.get('pos')
            if not o.get('display', 1) or p is None:
                continue
            if k == 'create_text_overlay' and t:
                w = width(t, o['overlay_set_size'][0]); h_ = 22 * o['overlay_set_size'][0] // 1000; fl = o['flags'] & 0xFFFF; x = p[0] - (w if fl & UN.TF_RIGHT else w // 2 if fl & R.TF_CENTER else 0); boxes.append((x, p[1] + 2, x + w, p[1] + h_, t, i))
            elif k == 'create_game_button_overlay':
                w, h_ = o['overlay_set_size']; boxes.append((p[0] - w // 2, p[1], p[0] + w // 2, p[1] + h_, '[' + t + ']', i))
        clash = [(a[4], b[4]) for n, a in enumerate(boxes) for b in boxes[n + 1:] if a[0] < b[2] and b[0] < a[2] and a[1] < b[3] and b[1] < a[3]]
        check(clash == [], f'화면({what}): 글과 버튼이 겹치지 않는다 {clash[:6]}')
        row = [a for a in boxes if a[0] >= FO.BX and a[2] <= FO.BX + FO.BW and FO.TOP - FO.PITCH * 8 <= a[1] - 2 <= FO.TOP and a[4][0] != '[']
        check(len(row) >= 27 and all(a[0] >= 82 and a[2] <= 418 for a in row), f'화면({what}): 목록 줄의 글이 줄 그림의 양 끝 장식을 덮지 않는다 {len(row)} {[a for a in row if a[0] < 82 or a[2] > 418][:3]}')
        check(all(0 <= a[0] and a[2] <= 1000 for a in boxes) and not [a for a in boxes if a[0] < 360 and a[2] > 20 and a[1] < 190 and a[3] > 85], f'화면 안, 왼쪽 아래 알림 구역은 비움 {[a for a in boxes if a[2] > 950][:4]}')
    used = {q for q, _ in FO.TEXTS}; src = open(os.path.join(HERE, 'rtc_form.py'), encoding='utf-8').read() + open(os.path.join(HERE, 'rtc_units.py'), encoding='utf-8').read() + open(os.path.join(HERE, 'rtc_patch.py'), encoding='utf-8').read()
    check([q for q in used if src.count(f"'{q}'") + src.count(f'"{q}"') < 2] == [], f'쓰지 않는 문구 없음 {[q for q in used if src.count(chr(39) + q + chr(39)) + src.count(chr(34) + q + chr(34)) < 2]}')
    # 들어가는 길: 설정 화면 단추(게임을 불러왔을 때만)
    _, st = prsnt_ops(mod, out, R.SET)
    for game in (True, False):
        v = VM(mod); v.ingame = game; v.party = [(50, 3)]; v.exec(st[-60.0]); b = [i for i, o in v.ovl.items() if o.get('text') == TX['f_open']]
        check(b == ([v.g['rtc_ui_done'] + 1] if game else []), f'설정 화면: 부대 편성 단추 {"있음" if game else "없음(시작 메뉴)"}')
        if game:
            v.tp = (b[0], 0); v.started = []; v.exec(st[-62.0]); check(v.started == [FO.SCREEN] and v.tslot[(ST, FO.F_FROM)] == 1 and v.tslot[(ST, FO.F_N)] == 1, '누르면 부대 편성이 열리고, 닫으면 설정 화면으로')


def probe_tests(mod, cam, run, trig):
    """실험판(RTC_PROBE=2): 나누기·합치기, 단계, 기록 줄, 프레임 시간. 병과는 0~8만 쓴다."""
    Q, PB = R.Q, R.PB; tick, order = trig[-2], trig[-1]; F = Q['p_file']
    v = VM(mod); v.files = {F: {Q['p_n']: 7, 'e100007': 'old'}}; v.time = 1000; v.g['deathcam_on'] = 0; v.body = {v.player: Pos()}; v.exec(trig[0][1])
    for i in range(10):
        q = Pos(); q.o = [float(i), 40.0, 0.0]; v.body[20 + i] = q; v.teams[20 + i] = 1; v.div[20 + i] = 1; v.aslot[(20 + i, R.SLOT_DIV)] = 1
    go = lambda n=1: [(setattr(v, 'time', v.time + 16), v.exec(tick[1]), setattr(v, 'clicked', set())) for _ in range(n)]  # noqa: E731
    log = lambda w: [x for x in v.dicts[v.aslot[(v.player, PB.S_DICT)]].values() if isinstance(x, str) and f' {w}' in x]  # noqa: E731
    div = lambda: sorted(v.div[20 + i] for i in range(10))  # noqa: E731
    go(); check(len(log('START')) == 1 and log('START')[0].startswith('1016 START') and v.aslot[(v.player, PB.S_N)] == 8 and len(v.dicts) == 1, f'실험판: 앞 기록에 이어 적는다 {log("START")}')
    v.listen = {1, 2}; v.clicked = {PB.K_SPLIT}; go(); check(div() == [1] * 10 and v.msgs[-1] == Q['p_mn'], '대형을 둘 고르면 나누지 않는다')
    v.listen = {1}; v.clicked = {PB.K_SPLIT}; go(); check(div() == [1] * 5 + [6] * 5 and all(v.aslot[(20 + i, 46)] == v.div[20 + i] for i in range(10)) and 'A=5 B=5' in log('M ')[-1], f'X1 나누기: 병과와 슬롯 46을 함께 {log("M ")}')
    go(70); check(log('C ') == [] and len(log('S ')) >= 3 and 'g=2 n=5 div=0 s46=0' in log('S ')[-1], f'그대로면 바뀜 줄이 없다 {log("S ")[-1:]}')
    b = [i for i in v.div if v.div[i] == 6]; v.div[b[0]] = 1; go(); check(log('C ')[-1].split(' ', 1)[1].startswith('C n=1 engine=1 module=0 6>1'), f'엔진만 되돌린 병사 {log("C ")}')
    v.div[b[1]] = 2; v.aslot[(b[1], 46)] = 2; v.horses[b[1]] = 900; v.body[900] = Pos(); go(); check('engine=0 module=1 6>2 ride=1' in log('C ')[-1], f'모듈이 옮긴 병사 {log("C ")[-1]}')
    v.tp = (2, v.player); v.exec(order[1]); check('ord=2' in log('O ')[-1] and 'sel=2 bad=0,2' in log('O ')[-1], f'명령 처리 안의 병과 {log("O ")}')
    go(70); check('g=2 n=5 div=2 s46=1' in log('S ')[-1], f'초마다 어긋난 수 {log("S ")[-1]}')
    v.clicked = {PB.K_SPLIT}; go(); check(div() == [1] * 10 and v.aslot[(v.player, PB.S_MODE)] == 0, '다시 누르면 합친다')
    # X2
    for n, want in ((1, '1'), (2, '2'), (3, '3')):
        v.clicked = {PB.K_STAGE}; v.aims, v.fights = {}, {}; go()
        if n == 1:
            check(len(v.scripted) == 5 and 'mode=11 k=1 A=5 B=5' in log('M ')[-1], f'X2 단계 1: B만 붙잡는다 {log("M ")[-1]}'); v.scripted.pop(next(iter(v.scripted))); go(40); check(len(v.scripted) == 5 and v.aslot[(v.player, PB.S_LOST)] == 1, '풀린 병사를 세고 다시 붙잡는다')
        if n == 2:
            check(sorted(v.aims.values()) == [0] * 5 and v.scripted == {}, f'X2 단계 2: B의 조준만 막는다 {v.aims}')
        if n == 3:
            check(sorted(v.fights.values()) == [0] * 5 and set(v.aims.values()) == {1}, f'X2 단계 3: B의 싸움만 막는다 {v.fights}')
    v.clicked = {PB.K_STAGE}; v.aims, v.fights = {}, {}; go(); check(set(v.aims.values()) == set(v.fights.values()) == {1}, 'X2 단계 4: 모두 푼다')
    v.clicked = {PB.K_STAGE}; go(); check(v.aslot[(v.player, PB.S_MODE)] == 0 and all(v.aslot[(20 + i, PB.T_GRP)] == 0 for i in range(10)), 'X2 끝: 꼬리표를 지운다')
    # X3
    v.clicked = {PB.K_FT}; go(); go(3800); x = log('F ')
    check(len(x) == 1 and ' p50=16 p95=16 max=16' in x[0] and len(log('B ')) == 1, f'X3: 60초 뒤 한 줄 {x}')
    n0 = v.aslot[(v.player, PB.S_N)]; v.clicked = {PB.K_MARK}; go(); f = v.files[F]; check(f[Q['p_n']] == n0 + 1 and f['e100007'] == 'old' and f[f'e{100000 + n0 + 1}'].endswith('MARK'), f'저장: 앞 기록을 남긴 채 줄 {len(f) - 1}개')
    c = v.g['rtc_fl'] & 16; v.clicked = {PB.K_CARD}; go(); check(v.g['rtc_fl'] & 16 == 16 - c, '카드 켜고 끄기')
    ops = [s for n in PB.NAMES for s in mod.sym(mod.scripts()[n][2]) if 'agent_set_division' in s]; check(set(ops) == {'agent_set_division :l20 :l7', 'agent_set_division :l20 :l24'}, f'병과를 바꾸는 줄 {sorted(set(ops))}(원래 병과와 {PB.TO}번만)')


def scope(out):
    print('1 범위')
    changed = sorted(f for f in os.listdir(SRC) if f.endswith('.txt') and open(os.path.join(SRC, f), 'rb').read() != open(os.path.join(out, f), 'rb').read())
    check(changed == sorted(['variables.txt', 'quick_strings.txt', 'scripts.txt', 'presentations.txt', 'mission_templates.txt', 'menus.txt', 'meshes.txt', *(['troops.txt'] if R.DECOY else [])]), f'바뀐 파일 {changed}')
    N0 = load_names(SRC); N1 = load_names(out)
    for k in N0:
        check(N1[k][:len(N0[k])] == N0[k], f'이름표 {k}: 앞부분 그대로, 끝에만 더함 (+{len(N1[k]) - len(N0[k])})')
    check(N1['var'].index('rtc_on') == R.BASE and N1['var'][-1] == R.VARS[-1], f'변수 base {R.BASE}')
    check(len(N1['var']) <= R.VAR_END, f'변수 {len(N1["var"])}개: 외교 변수 자리({R.VAR_END}번부터) 앞에서 끝난다')
    # 줄 단위: 기존 줄이 순서대로 남고(바뀐 줄은 개수 줄과 모드 옵션 두 줄), 더한 줄은 정해진 것만
    mod0, mod1 = H.Module(SRC, N0), H.Module(out, N1)
    nwrap = sum(1 for m in R.TARGETS for h, bl in mod0.mission_triggers(m) if hud_wrap(mod0.sym(bl[1]))[1])
    spawn_party = lambda h, s0: h[0] == '-25.000000' and any(s.startswith(('call_script agent_reassign_team', 'agent_get_party_id ')) for s in s0)  # noqa: E731
    sg = {m: [i for i, (h, bl) in enumerate(mod0.mission_triggers(m)) if spawn_party(h, mod0.sym(bl[1]))] for m in R.TARGETS}
    sg = {m: v for m, v in sg.items() if v}
    check(sg == {'mst_lead_charge': [18], 'mst_castle_attack_walls_defenders_sally': [9]}, f'부대를 조회하는 원본 생성 트리거 {sg}')
    nspawn = sum(len(v) for v in sg.values()) if R.DECOY else 0
    # 2026-12-08: PoP 적 AI 전술 트리거(전술 시작·5초마다·규율 세력 첫 판·1초마다)는 배치 중(첫 프레임 rtc_dreq 2, rtc_dep 1·2) 돌지 않는다
    tactic = lambda bl: any(R.tactic_call(s) for s in mod0.sym(bl[0]) + mod0.sym(bl[1]))  # noqa: E731
    tg = {m: [i for i, (h, bl) in enumerate(mod0.mission_triggers(m)) if tactic(bl)] for m in R.TARGETS}
    tg = {m: v for m, v in tg.items() if v}
    check(tg.get('mst_lead_charge') == [38, 41, 69, 71] and R.DEP_GUARD == ['!eq rtc_dreq 2', '!is_between rtc_dep 1 3']
          and R.TACTIC_SCRIPTS == ('battle_tactic_init', 'battle_tactic_apply', 'field_tactics'),
          f'PoP 적 AI 전술 트리거에 배치 중 멈춤 조건 {tg}')
    ntactic = sum(len(v) for v in tg.values())
    # 2026-12-14: 원본이 대형을 바꾸는 줄은 나누기가 대형을 정한 병사를 건너뛴다
    dg = {m: [(i, n) for i, (h, bl) in enumerate(mod0.mission_triggers(m)) for n in [div_guard(mod0.sym(bl[1]))[1]] if n] for m in R.TARGETS}
    check({m: sum(n for _, n in v) for m, v in dg.items() if v} == SP.GUARD_N and not any('agent_set_division' in s for m in R.TARGETS for _, bl in mod0.mission_triggers(m) for s in mod0.sym(bl[0])), f'원본 트리거의 대형 바꾸는 줄에 가드 {dg}')
    ndiv = sum(len(v) for v in dg.values())
    for n, want in SP.GUARD_SCRIPTS.items():
        g, k = div_guard(mod0.sym(mod0.scripts()[n][2])); check(mod1.sym(mod1.scripts()[n][2]) == g and k == want, f'{n}: 대형 바꾸는 줄 {k}곳에 가드')
    s0, s1 = (m.sym(m.scripts()[R.SHOOTER][2]) for m in (mod0, mod1)); check(s1 == [*s0[:7], f'agent_slot_eq :l0 {R.SLOT_TK} 0', *s0[7:]], f'{R.SHOOTER}: 줄 자리에 붙잡은 병사를 건너뛰는 조건 한 줄만 더한다')
    other = sorted(n for n, r in mod0.scripts().items() if n not in SP.GUARD_SCRIPTS and any(s.startswith('agent_set_division') for s in mod0.sym(r[2])))
    check(other == ['team_field_melee_tactics'], f'가드를 두지 않은 원본 스크립트는 적 AI 전술뿐 {other}')
    for f, allow in (('scripts.txt', 2 + len(SP.GUARD_SCRIPTS) + (1 + len(R.KILLS) if R.DECOY else 0)), ('quick_strings.txt', 1), ('variables.txt', 0), ('presentations.txt', 3), ('mission_templates.txt', len(R.TARGETS) + nwrap + nspawn + ntactic + ndiv), ('menus.txt', 2 * (len(R.ENCOUNTER) + 3)), *([('troops.txt', 1)] if R.DECOY else [])):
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
            s1, got = hud_wrap(div_guard(s0)[0])
            ce = (['!eq rtc_spawn 1'] + c0) if R.DECOY and spawn_party(h, s0) else c0      # 대역을 만드는 동안 건너뜀
            exp_old.append((h, [(R.DEP_GUARD + ce) if tactic(bl) else ce, s1]))             # 배치 중 PoP 적 AI 전술 멈춤
            for b in got:
                nm = sorted({o.split()[1] for o in b if o.split()[:1] == ['start_presentation']})
                wraps.append(' '.join(nm)); kc += [b] if R.KILLCOUNT in nm else []
        kinds[m] = wraps
        same = exp_old == [(h, [mod1.sym(b) for b in bl]) for h, bl in t1[:len(t0)]]
        new = [(h, [mod1.sym(b) for b in bl]) for h, bl in t1[len(t0):]]
        exp = [(list(h), [c, s]) for h, c, s in R.TRIGGERS]
        if m not in R.DC_TEMPLATES:                                                       # PoP 사망 카메라가 없는 템플릿: 시작 트리거 끝에 깃발
            exp[0][1][1] = exp[0][1][1] + ['val_or rtc_fl 2']
        if len(kc) == 1:
            exp[R.OFF_TRIGGER][1][1] = exp[R.OFF_TRIGGER][1][1] + ['try_begin', f'!is_presentation_active {R.BATTLE}', *[f'!is_presentation_active {p}' for p in R.HUD[:3]], *kc[0], 'end_try']
        check(len(kc) == 1 and same and new == exp, f'{m}: 기존 트리거 {len(t0)}개(HUD 여는 블록 {len(wraps)}개만 감쌈, 부대 조회 생성 트리거 {len(sg.get(m, []))}개·전술 트리거 {len(tg.get(m, []))}개에 조건), 끝에 {len(new)}개(끄기 뒤 처치 수 HUD 다시 열기 포함)')
    # 조작 설정의 전장 지휘 키: module_controls.ini(기본 키)와 ui.csv 이름표(1부터, ui_custom_key_N = gk_custom_N)
    raw = open(os.path.join(out, 'module_controls_template.ini'), 'rb').read()
    want = []
    for i in range(len(R.CUSTOM)):      # 쓰는 칸만(이름 없는 줄이 조작 설정에 나오지 않게). 보조 키는 -1
        n = f'Custom{i + 1}'; c = R.CUSTOM[i] if i < len(R.CUSTOM) else (0, 0, -1, -1)
        want.append((n, [f'{n}[0]={c[2]}', f'{n}[0][0]=-1', f'{n}[0][1]=-1', f'{n}[1]={c[3]}', f'{n}[1][0]=-1', f'{n}[1][1]=-1']))
    exp = CRLF.join(x for _, L in sorted(want) for x in L) + CRLF
    check(raw == exp.encode('ascii') and b'Custom1[0]=68' + CRLF.encode() in raw and b'Custom10[1]=54' + CRLF.encode() in raw,
          f'module_controls_template.ini: 전장 지휘 키 {len(R.CUSTOM)}개 기본값(F10, W S A D, 화살표, PgUp/PgDn, Shift, V, B), CRLF')
    check(len(R.CUSTOM) == R.CUSTOM_MAX and all(R.GK[c[0]] == R.GK_BASE + i for i, c in enumerate(R.CUSTOM)) and R.GK_BASE == 75, f'게임 키 gk_custom_1~{len(R.CUSTOM)} = 75~{74 + len(R.CUSTOM)}')
    check(b'Custom20' not in raw and R.CUSTOM_MAX == len(R.CUSTOM) == 19, f'조작 설정 칸은 쓰는 만큼만 ({R.CUSTOM_MAX}칸)')
    # 이름표는 20줄이다: 사용자 문서 폴더에 저장된 옛 20번 칸이 이름 없는 줄로 남지 않게(V012)
    names = key_names()
    check(len(names) == 20 and R.ui_lines() == names, f'이름표 20줄, 끝 줄은 쓰지 않는 칸 ({len(R.ui_lines())}줄, {R.ui_lines()[-1]})')
    wide = max([width(c[1]) for c in R.CUSTOM] + [width(SPARE)])
    check(wide <= width('전장 지휘: 이동 속도 올리기') and not any('켜고 끄기' in c[1] for c in R.CUSTOM), f'조작 설정 이름은 줄어들지 않던 가장 긴 이름보다 넓지 않다 ({wide})')
    for lang in ('en', 'ko'):
        a = open(os.path.join(SRC, 'languages', lang, 'ui.csv'), 'rb').read(); b = open(os.path.join(out, 'languages', lang, 'ui.csv'), 'rb').read()
        nl = CRLF.encode() if CRLF.encode() in a else LF.encode()
        add = b''.join(x.encode('utf-8') + nl for x in names)
        base = a if a.endswith(nl) else a + nl
        check(b == base + add, f'languages/{lang}/ui.csv: 원본 그대로, 끝에 이름표 {len(names)}줄')
    extra = sorted(os.path.relpath(os.path.join(d, f), out).replace(os.sep, '/') for d, _, fs in os.walk(out) for f in fs if not f.endswith('.txt'))
    check(extra == ['Resource/ic_rtc.brf', 'Textures/ic_rtc.dds', 'languages/en/ui.csv', 'languages/ko/ui.csv', 'module.ini', 'module_controls_template.ini'], f'txt 밖 출력 {extra}')
    fell, last = R.TRIGGERS[5], R.TRIGGERS[6]
    check(fell[1] == ['eq rtc_cam 1', 'eq rtc_fell 1'] and fell[2] == [f'display_message {R.Q["fell"]}', 'call_script rtc_cam_off'],
          '미션 트리거: 대역이 쓰러지면 알리고 전장 지휘를 끈다')
    check(last[1] == ['eq rtc_cam 1'] and last[2] == SP.hold_after(R.order_fix()) and R.ORDER_KEYS == [*range(0x3B, 0x43), 0x0D, 0x0C]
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
    check(ev1[-62.0][:2] + ev1[-62.0][9:] == ev0[-62.0] and ev1[-62.0][2:9] == ['try_begin', 'eq :l0 rtc_ui_open', 'assign rtc_ui_dr 0', 'val_or rtc_fl 8', 'val_sub rtc_fl 8', f'start_presentation {R.SET}', 'end_try'],
          '모드 옵션 이벤트: 앞에 분기만')
    check(ev1[-61.0] == ev0[-61.0], '모드 옵션 매 프레임 그대로')
    menu_tests(mod0, mod1, out)
    return mod1, N1


def per_template(mod, cam):
    """만들어진 mission_templates.txt에서 템플릿마다 끝에 붙은 트리거를 꺼내 시작 → 켜기 → 쓰러짐 → 끄기를 돌린다(템플릿마다 다른 것: PoP 사망 카메라 유무)."""
    for m in R.TARGETS:
        tr = [(mod.sym(bl[0]), mod.sym(bl[1])) for _, bl in mod.mission_triggers(m)[-len(R.TRIGGERS):]]
        v = VM(mod); v.files = {}; v.exec(tr[0][1]); v.exec(cam[-60.0]); v.alive = False; v.fallen = True; v.exec(v.scripts['rtc_cam_off'])
        fl, on, rx = v.g['rtc_fl'] & 2, v.g['deathcam_on'], v.g.get('deathcam_total_rotx')
        ok = fl == 0 and on == 1 and v.cam_mode == 1 and rx == v.g['rtc_pitch'] * 100 if m in R.DC_TEMPLATES else fl == 2 and v.cam_mode == 0
        check(ok and v.mult == 100, f'템플릿별 쓰러진 뒤 끄기 {m}: {"사망 카메라가 이어받음" if m in R.DC_TEMPLATES else "원본 시점"} (깃발 {fl}, deathcam_on {on}, 카메라 방식 {v.cam_mode}, 고개 {rx})')


def zoom_tests(mod, cam, run, trig):
    """Z03~11. 생성된 화면의 실제 매 프레임 연산을 사용한다. 기본 휠 아래가 상승이다."""
    up, down = R.K_WDN, R.K_WUP

    def scene(height=1000):
        v = fresh(mod, trig, cam)
        v.g.update(rtc_px=0, rtc_py=0, rtc_pz=height, rtc_yaw=0)
        return v

    def step(v, key=None, ms=16):
        v.clicked = {key} if key else set()
        frames(v, run, 1, ms)
        return v.g['rtc_pz']

    def pending(v):
        return v.aslot[v.player, R.Z_DIST]

    for z, distance in ((1000, 440), (6000, 1640), (10000, 2600)):
        for key, sign in ((up, 1), (down, -1)):
            v = scene(z)
            path = [step(v, key), step(v, ms=90), step(v, ms=90), step(v)]
            end = z + sign * distance
            check(path == [z, z + sign * distance * 3 // 4, end, end] and not pending(v),
                  f'Z03 입력·90·180 ms·정지 {path}')
    for pattern in ((8,), (16,), (33,), (50,), (8, 22, 49, 4, 57), (0, -1, 200)):
        v = scene()
        last = step(v, up)
        elapsed, good = 0, True
        for j in range(30):
            dt = pattern[j % len(pattern)]
            elapsed += min(100, dt) if dt > 0 else 16
            z = step(v, ms=dt)
            good &= last <= z <= 1440 and bool(pending(v)) == (elapsed < 180)
            last = z
            if elapsed >= 180:
                break
        check(good and last == step(v) == 1440, f'Z04 {pattern} 보정 뒤 누적 {elapsed} ms')
    v = scene(6000)
    targets = []
    for _ in range(4):
        step(v, up, 90)
        targets.append(v.aslot[v.player, R.Z_FROM] + pending(v))
    check(targets == [7640, 9673, 12194, 15000], f'Z05 연속 누적 {targets}')
    heights = [step(v, up, 10) for _ in range(20)]
    check(heights == sorted(heights) and heights[16] < heights[17] == heights[-1] == 15000 and not pending(v),
          'Z05 상한에서 연속 입력해도 180 ms에 도착')
    v = scene(200)
    check([step(v, down, 10) for _ in range(21)][-3:] == [150]*3 and not pending(v), 'Z05 하한 150 cm')
    v = scene()
    path = [step(v, up), step(v, ms=90), step(v, down), step(v, ms=90), step(v, ms=90)]
    check(path == [1000, 1330, 1330, 941, 811], f'Z06 반전 시 이전 방향 잔여분 취소 {path}')
    v = scene()
    for key in (up, down):
        step(v, key); frames(v, run, 2, 90)
    check(step(v) == 895, 'Z06 도착 뒤 역방향은 새 지상고 기준')
    v = scene(14000)
    v.ground = lambda x, y: -0.5*y
    step(v, up); v.down = {R.K_W, R.K_LSHIFT}
    z = step(v, ms=90)
    check(v.g['rtc_py'] > 0 and z == 15000 + round(100*v.ground(*v.cam.o[:2])) and not pending(v),
          'Z07 비탈에서 장면 보정이 상한에 닿으면 남은 이동 취소')
    for keyboard, expected in ((R.K_UP, 1115), (R.K_DOWN, 885)):
        v = scene()
        step(v, up); v.down = {keyboard}
        z = step(v, down, 50); v.down = set()
        check(z == step(v) == expected and not pending(v), f'Z08 높이 키 우선 {keyboard} {z}')
    for point in (tab_at(1), (UN.CARD_X+10, UN.CARD_Y+10), (500, 620), (950, 705), (SP.BTN_X[0]+10, SP.BTN_Y+10)):
        v = scene()
        v.g.update(rtc_dep=2, rtc_mini=1, g_battle_map_width=200, g_battle_map_height=200)
        step(v, up); v.mouse = point
        z = step(v, ms=90)
        check(z == 1330 and step(v, up) == z and not pending(v) and step(v) == z,
              f'Z09 단순 통과는 계속, UI 위 휠은 취소 {point}')
    v = scene()
    v.ray = ((10.0, 20.0, 10.0), (0.0, 0.0, -1.0))
    step(v, up); v.down = {R.K_LMB, R.K_LSHIFT}
    z = step(v, R.K_LMB); v.mouse = (540, 380)
    check(z == step(v, down) == 1000 and not pending(v), 'Z10 클릭과 끌기 중 휠 중단')
    for key in (R.K_ENTER, R.K_LMB):
        v = scene()
        v.g['rtc_dep'] = 2
        step(v, up)
        if key == R.K_LMB:
            v.mouse = (500, 620)
        check(step(v, key) == 1000 and not pending(v) and v.g['rtc_dep'] != 2, f'Z10 전투 시작 입력 {key}')
    v = scene()
    step(v, up); v.g['rtc_dep'] = 2
    check(step(v) == 1000 and not pending(v), 'Z10 배치 단계 변경 시 목표 폐기')
    step(v, down); v.exec(cam[-60.0])
    check(not pending(v) and step(v) == 1000, 'Z10 명령 지도에서 복귀할 때 재초기화')
    step(v, up); v.g['rtc_t0'] = R.ARM_FRAMES; step(v, R.K_F10)
    check(not pending(v) and v.duration == 0, 'Z10 휠 도중 F10 닫기')


def marker_dots(mod, cam, run, trig):
    import rtc_markers as M
    v = fresh(mod, trig, cam)
    v.g.update(rtc_pitch=-7000, rtc_yaw=0, rtc_px=0, rtc_py=0, rtc_pz=14999, rtc_mark=1)
    v.body = {v.player: Pos()}
    v.g['rtc_ag'] = v.player
    for i in range(11):
        a = i + 20
        v.body[a] = Pos()
        v.body[a].o = [(i - 5) * 9, 50, 0]
        v.div[a] = i
        v.teams[a] = 1 if i < 9 else i
    v.allies = {29}
    slot = lambda k: v.aslot.get((v.player, k), 0)
    def colors():
        return [v.ovl[slot(M.POOL + k) + 1]['overlay_set_color'] for k in range(slot(M.USED))]
    # 카메라 연산은 실제 run, 병사별 분류는 같은 run에서 색원 블록만 떼어 검사한다.
    i = run.index(f'agent_get_slot :l61 :l60 {M.CAP}')
    block = run[i-4:run.index('assign reg0 :l59', i)+3]
    check(block[0] == 'try_begin' and 'try_for_agents :l64' in block, '색원 전용 순회 범위')
    frames(v, run, 1)
    check(slot(M.CAP) == 0, 'T04 지상고 14999에서는 할당 없음')
    v.clicked = {R.K_WDN}; frames(v, run, 2, 90)
    check(v.g['rtc_pz'] == 14999 and not slot(M.USED), 'Z11 목표가 상한이어도 도착 전 색원 없음')
    frames(v, run, 1, 90)
    check(v.g['rtc_pz'] == 15000 and slot(M.USED) >= 2, 'Z11 마지막 1 cm 처리 뒤 색원 표시')
    v.clicked = {R.K_WUP}; frames(v, run, 2)
    check(v.g['rtc_pz'] < 15000 and not slot(M.USED), 'Z11 하강 첫 이동 프레임에 색원 숨김')
    frames(v, run, 2, 90)
    v.g['rtc_pz'] = 15001
    v.aslot[v.player, M.TOP] = 0  # 화면 진입 초기화
    frames(v, run, 1)
    check(v.g['rtc_pz'] == 15000 and slot(M.USED) >= 2, 'T04 보정 후 최대 고도에서 표시')
    v.exec(block)
    check(colors() == [*M.COLORS, M.ALLY, M.ENEMY], f'T05 본대 9색과 우군·적군 {colors()}')
    v.div[23] = 8
    v.exec(block)
    check(colors()[3] == M.COLORS[8], 'T05 대형을 바꾸면 다음 표시 때 새 색')
    v.horses[24] = 25
    v.routed.add(26)
    v.dead.add(27)
    v.div[28] = 9
    v.exec(block)
    check(colors() == [*M.COLORS[:3], M.COLORS[8], M.COLORS[4], M.COLORS[6], M.ALLY, M.ENEMY],
          'T06 숨은 본체·말·사망·잘못된 대형 제외, 패주자와 기수 포함')
    v.body[20].o = [0, -800, 0]
    v.body[21].o = [800, 50, 0]
    v.exec(block)
    check(slot(M.USED) == 6, 'T07 뒤와 화면 밖은 제외')
    n = v.nov
    for _ in range(10):
        v.g['rtc_pz'] = 14999
        v.aslot[v.player, M.TOP] = 1
        v.exec(block)
        assert all(v.ovl[slot(M.POOL+k)+j]['display'] == 0 for k in range(11) for j in range(2))
        v.g['rtc_pz'] = 15000
        v.aslot[v.player, M.TOP] = 2
        v.exec(block)
    check(n == v.nov and slot(M.USED) == 6, 'T08 10회 확대·축소에서 재할당과 잔상 없음')
    v.g['rtc_mark'] = 0
    v.exec(block)
    check(slot(M.USED) == 0, 'T08 표식을 끄면 숨김')
    v.exec(cam[-60.0])
    check(slot(M.CAP) == slot(M.USED) == 0, 'T08 재진입하면 이전 화면 번호 폐기')


def marker_flags(mod, cam, run, trig):
    import rtc_markers as M
    v = fresh(mod, trig, cam)
    script = mod.sym(mod.scripts()['rtc_minimap'][2])
    v.scripts['convert_3d_pos_to_map_pos'] = mod.sym(mod.scripts()['convert_3d_pos_to_map_pos'][2])
    v.g[R.MINI_ON] = 1
    v.g.update(rtc_mark=0, rtc_fl=0, rtc_ag=v.player)
    v.exec(script, [0])
    first = v.aslot[v.player, M.FLAGS]
    def ov(k, j=0):
        return v.ovl[first + k*M.STRIDE + j]
    def active():
        return [k for k in range(9) if ov(k)['display']]
    def draw():
        v.exec(script, [1])
    for k in range(9):
        a = k + 20
        v.body[a] = Pos()
        v.div[a] = k
        v.morder[v.team, k] = R.ORD_HOLD
        v.opos[v.team, k] = (-80+18*k, 70-10*k, 0)
    v.g['rtc_mkf'] = -1
    frames(v, run, 1)
    draw()
    check(active() == list(range(9)) and [ov(k, 2)['text'] for k in range(9)] == list('123456789')
          and all(ov(k, 3)['pos'] == (800+18*k, 700-10*k) for k in range(9)), 'T09·12 지도만 켠 경우 1~9 고수 위치와 번호')
    initial = [ov(k, 3)['pos'] for k in range(9)]
    v.clicked = {R.K_WDN}; frames(v, run, 2, 90); draw()
    check(v.aslot[v.player, R.Z_DIST] > 0 and active() == list(range(9))
          and [ov(k, 3)['pos'] for k in range(9)] == initial, 'Z11 줌 이동 중 9개 고정 깃발의 목표 불변')
    frames(v, run, 1, 90)
    v.opos[1, 3] = v.opos[1, 8] = (20, 40, 0)
    draw()
    check([k for k in range(9) if initial[k] != ov(k, 3)['pos']] == [3, 8], 'T09 4·9번만 이동')
    v.g.update(rtc_bh=8, rtc_pk3=1, rtc_cx3=-3000, rtc_cy3=1100)
    v.morder[1, 3] = R.ORD_STAND
    v.morder[1, 8] = R.ORD_STAND
    draw()
    check(3 in active() and ov(3, 3)['pos'] == (850, 641) and 8 not in active(), 'T10 줄 유지 중심과 단순 정지를 구분')
    v.morder[1, 3] = R.ORD_CHARGE
    v.aslot[v.player, R.KD.S_BO+3] = R.ORD_CHARGE+1
    draw()
    check(3 in active() and ov(3, 3)['pos'] == (850, 641), 'T11 일부 병종 돌격 때 남은 본대 목표 유지')
    v.g.update(rtc_bh=0, rtc_fn0=0)
    v.morder[1, 1] = 1
    v.morder[1, 2] = 14
    draw()
    check(active() == [4, 5, 6, 7] and all(ov(k,j)['display'] == int(k in active()) for k in range(9) for j in range(M.STRIDE)),
          'T10·11 빈 부대, 따라와, 퇴각, 전체 돌격, 단순 정지의 깃대까지 숨김')
    for k in range(9):
        v.g[f'rtc_fn{k}'] = 1
        v.morder[1, k] = R.ORD_HOLD
    for w,h in [(200,200),(80,200),(200,80)]:
        v.bounds = ((0,0),(w,h))
        v.exec(script, [0])
        first = v.aslot[v.player, M.FLAGS]
        for x,y in [(0,0),(0,h),(w,0),(w,h),(w//2,h//2)]:
            v.opos = {(1,k):(x,y,0) for k in range(9)}
            draw()
            plates = [ov(k)['pos'] for k in range(9)]
            draw()
            check(active() == list(range(9)) and all(ov(k,3)['pos'] == (980-w+x,730-h+y) for k in range(9))
                  and all(970-w <= a <= 975 and 720-h <= b <= 721 for a,b in plates)
                  and all(abs(a-c) >= 15 or abs(b-d) >= 19 for i,(a,b) in enumerate(plates) for c,d in plates[:i])
                  and plates == [ov(k)['pos'] for k in range(9)], f'T13 {w}x{h} {x},{y} 9기 겹침·경계·깃대 끝·안정성')
    for mini in (0,1):
        for mark in (0,1):
            for card in (0,1):
                v.g.update(rtc_mark=mark, rtc_fl=card*UN.FL_CARD, rtc_mkf=-1)
                v.g[R.MINI_ON] = mini
                v.exec(script,[0])
                for z in (14999,15000):
                    v.g['rtc_pz'] = z
                    frames(v, run, 1)
                    check(v.g['rtc_mini'] == mini and (v.g['rtc_mkf'] == 0 or not (mini or mark or card))
                          and (mark or v.aslot[v.player,M.USED] == 0), f'T12 지도·표식·카드 {mini}{mark}{card} 높이 {z}')
                    v.g['rtc_mkf'] = -1
    check(v.orders == [], 'T14 표시는 명령을 내리지 않는다')


def stability_tests(mod,cam,run,trig):
    import rtc_markers as M

    def scene(n=20):
        v = fresh(mod, trig, cam)
        v.g.update(rtc_pitch=-7000, rtc_yaw=0, rtc_px=0, rtc_py=0, rtc_pz=15000, rtc_mark=1, rtc_ag=v.player, rtc_dep=3)
        v.body = {v.player: Pos()}
        v.listen = {1}
        for i in range(20,20+n):
            v.body[i] = Pos()
            v.body[i].o = [(i-20)%20-10,50-(i-20)//20,0]
            v.div[i],v.teams[i] = 1,1
        return v

    def used(v):
        return v.aslot.get((v.player,M.USED),0)

    v = scene()
    for i in range(20,40):
        v.teams[i] = 2  # 이름표가 없는 적을 추적해 지형만 분리
    frames(v,run,1)
    before = used(v)
    v.ground = lambda x,y: 1.0 if y > 0 else 0.
    v.down = {v.gkey(R.GK['fwd'])}
    frames(v,run,1)
    v.down.clear()
    frames(v,run,1)
    check(v.g['rtc_py']>0 and before>0 and used(v)==before, f'R03 W 비탈 진입·정지 {before} → {used(v)}, y={v.g["rtc_py"]}')
    # 같은 생성물의 카메라·표시 구간만 분리해 전 프레임 검사. 작은 장면에서 같은 표적을 계속 추적한다.
    start = run.index('assign :l89 rtc_t')
    end = run.index('call_script rtc_cam_apply', start)
    i = run.index(f'agent_get_slot :l61 :l60 {M.CAP}')
    motion = run[start:run.index('get_player_agent_no :l16',end)] + run[i-4:run.index('assign reg0 :l59', i)+3]
    track = scene(1)
    track.teams[20] = 2
    track.body[20].o = [0.,50.,0.]
    track.bounds = ((-25.,-25.),(25.,25.))
    frames(track,run,1)
    lost = []
    count = 0
    for first,back in (('fwd','back'),('back','fwd'),('left','right'),('right','left')):
        for repeat in range(3):
            track.g.update(rtc_px=0,rtc_py=0,rtc_pz=15000,rtc_spd=25)
            for direction,number in ((first,30),(None,20),(back,30),(None,20)):
                track.down = {track.gkey(R.GK[direction])} if direction else set()
                for tick in range(number):
                    ground = (0.,.01,1.,-1.)[tick%4] if repeat else 0.
                    track.ground = lambda x,y: ground
                    frames(track,motion,1,100)
                    count += 1
                    if used(track) != 1 or not R.MIN_H <= track.g['rtc_pz']-round(ground*100) <= R.MAX_H:
                        lost.append((first,repeat,direction,tick))
    check(not lost, f'R03 WASD 각 3회 3/2/3/2초, 고정·±1m·+1cm {count}프레임 이탈 {len(lost)} {lost[:1]}')
    for dt in (8,16,33,50,11,42):
        track.down = {track.gkey(R.GK[k]) for k in ('fwd','right','fast')}
        track.mouse = (999,375)
        frames(track,motion,1,dt)
        assert used(track) == 1
    track.down = set()
    track.mouse = (500,375)
    for _ in range(600):
        frames(track,motion,1,100)
        assert used(track) == 1
    check(True, 'R04 대각선·가속·가장자리·프레임 간격 변화 후 60초 정지')
    track = scene(1)
    track.g['rtc_pz'] = 14999
    frames(track,run,1)
    track.ground = lambda x,y: -1.
    frames(track,run,1)
    check(track.g['rtc_pz']==14900 and not used(track), 'R05 지형만으로 상한에 닿아도 켜지지 않음')
    v = scene(100)
    frames(v,run,1)
    check(used(v)==100, f'R07 이름표를 가로지르는 궁병 {used(v)}/100')
    xy = v.ovl[v.g['rtc_ol1']]['pos']
    points = [v.ovl[v.aslot[v.player, M.POOL+i]]['pos'] for i in range(used(v))]
    check(all(abs(x-xy[0]) > R.W_LAB+3 or not -3 <= y-xy[1] < 17 for x,y in points),
          f'R07 궁병 줄과 이름표 분리 {xy}')
    for sizes in ((37, 166, 150, 166), (38, 332, 150)):
        group = scene(sum(sizes))
        frames(group, run, 1)
        offset = 20
        for div, size in enumerate(sizes):
            for i in range(offset, offset+size):
                group.div[i] = div
            offset += size
        frames(group, run, 1)
        inks = [group.ovl[group.aslot[group.player, M.POOL+i]+1]['overlay_set_color'] for i in range(used(group))]
        check(inks == [M.COLORS[d] for d, size in enumerate(sizes) for _ in range(size)],
              f'R06 {sizes} 순회 ID별 색·개수 {len(inks)}')
    v.g.update(rtc_dep=2,rtc_dx=0,rtc_dy=0,rtc_dr=10000)
    v.mouse,v.ray=(500,375),((0.,40.,100.),(0.,0.,-1.))
    v.down=v.clicked={R.K_LMB}
    frames(v,run,1)
    v.mouse,v.ray=(570,440),((10.,50.,100.),(0.,0.,-1.))
    frames(v,run,1)
    check(v.g['rtc_lok']==1, 'R08 유효 끌기')
    v.down=set()
    v.mouse=(500,610)
    v.ray=((0.,0.,20.),(0.,0.,1.))
    frames(v,run,1)
    check(not v.g['rtc_pk1'], 'R09 무효 지면에서 놓으면 이전 방향 배치 취소')
    check(not v.aslot[v.player, M.OUT_USED], 'R09 취소 뒤 윤곽 없음')

    def drag_case(camera, height, dx, dy, travel=40, slope=0, edge=0):
        unit = scene(8)
        a = math.radians(camera)
        dist = height*.36
        unit.g.update(rtc_yaw=camera*100, rtc_pz=height*100, rtc_pitch=-7000, rtc_rw1=2,
                      rtc_px=round(100*(dist*math.sin(a)-edge*math.cos(a))),
                      rtc_py=round(100*(-dist*math.cos(a)-edge*math.sin(a))),
                      rtc_dep=2, rtc_dx=0, rtc_dy=0, rtc_dr=10000)
        unit.ground = lambda x,y: slope*x
        unit.mouse, unit.ray = (500,375), ((0.,0.,30.), (0.,0.,-1.))
        unit.down = unit.clicked = {R.K_LMB}
        frames(unit, run, 1)
        unit.mouse, unit.ray = (500+travel,375), ((dx,dy,30.), (0.,0.,-1.))
        frames(unit, run, 1)
        return unit

    errors = []
    for camera in (0,45,90,180):
        for height, grade, edge in ((60,0.,0), (150,.12,37)):
            for yaw in range(0,360,45):
                a = math.radians(yaw)
                u = drag_case(camera,height,-8*math.sin(a),8*math.cos(a),slope=grade,edge=edge)
                base = u.aslot.get((u.player, M.OUT_PTR), 0)
                shape = [u.aslot.get((u.player, M.OUT_DATA+i)) for i in range(3)]
                preview = u.g['rtc_lyw']
                ok = u.g['rtc_lok'] == 1 and not u.scripted and shape == [0,3*R.SP_X,R.SP_Y]
                # 놓는 순간 광선 방향이 바뀌어도 보인 마지막 지면 방향만 수락한다.
                u.down = set()
                u.ray = ((-5.,-5.,30.), (0.,0.,-1.))
                frames(u,run,1)
                expected = layout([list(range(20,28))],0,0,yaw,[2])
                ok &= abs((preview/100-yaw+180)%360-180) <= 1 and u.g['rtc_cw1'] == preview
                ok &= all(math.dist(u.body[i].o[:2],xy) <= .05 for i,xy in expected.items())
                for j,i in ((0,20),(12,23),(13,24),(21,27)):
                    x,y = expected[i]
                    p = screen(u.cam,[x,y,grade*x+R.ORDER_Z/100])
                    ov = u.ovl.get(base+j,{})
                    ok &= ov.get('display') == 0 and math.dist(ov.get('pos',(-1,-1)), [1000*c for c in p]) < 2
                if not ok:
                    errors.append((camera,height,yaw,preview,shape))
    check(not errors, f'R08 C안 4방위×2지형·높이×8방향 정면·앞뒤 양끝·해제 오류 {len(errors)} {errors[:2]}')
    for travel,cm,want in ((6,101,0),(7,99,0),(7,100,0),(7,101,1)):
        u = drag_case(90,60,0,cm/100,travel)
        u.down = set()
        frames(u,run,1)
        check(u.g['rtc_pk1'] and u.g['rtc_cw1'] == (0 if want else 9000), f'R09 화면 {travel}, 지면 {cm} cm')
    u = drag_case(90,60,0,8)
    u.mouse, u.down = (500,623), set()
    frames(u,run,1)
    check(not u.g['rtc_pk1'] and not u.aslot[u.player,M.OUT_USED], 'R09 버튼 위 놓기 취소')
    v = scene()
    v.g.update(rtc_dep=2,rtc_dx=0,rtc_dy=0,rtc_dr=10000)
    v.P(3).o=[0.,40.,0.]
    v.run_script('rtc_dep_place',1,2,4500,0)
    saved = v.scripted[20][0]
    v.body[20].o[0] += 2.
    del v.scripted[20]
    v.run_script('rtc_dep_hold')
    check(v.scripted[20][0]==saved, f'R11 밀림 뒤 유지 {saved} → {v.scripted[20][0]}')
    v.horses[20] = 21
    for tick in range(1,241):
        v.time += 250
        v.body[20].o[0] += .5 if tick%2 else -2
        v.scripted[20] = ((0.,0.,0.), 'attack', 1)
        v.run_script('rtc_dep_hold')
        assert v.scripted[20] == (saved, 'no_attack', 1)
        if tick == 120:
            del v.horses[20]
    check(v.aslot[20,R.DEP_YAW] == 4500, 'R11 60초 240회 밀림·목적지 덮기·하마 뒤 위치·정면 보존')
    v.atrp[20] = 44
    v.run_script('rtc_dep_hold')
    check(v.aslot[20,R.DEP_SET] == -1 and v.scripted[20][0] != saved, 'R12 병종 교체 시 최초 목표 재등록')
    v.run_script('rtc_dep_end')
    check(20 not in v.scripted and v.scripted[22][1] == 'attack', 'R13 미배치 인원 해제·배치된 인원만 줄 유지')
    v = scene()
    v.g.update(rtc_dep=2, rtc_dec=-1)
    v.aslot[v.player, R.KD.KB + R.KD.K_DIV] = 2
    v.P(3).o = [0., 40., 0.]
    v.run_script('rtc_kd_place', 1, 1, 4500, 0)
    saved = v.scripted[20][0]
    v.body[20].o[0] += 2.
    del v.scripted[20]
    v.run_script('rtc_dep_hold')
    check(v.scripted[20][0] == saved, f'R11 병종 밀림 뒤 유지 {saved} → {v.scripted[20][0]}')
    v = scene()
    v.g['rtc_dep'] = 2
    v.run_script('rtc_dep_hold')
    saved = v.scripted[20][0]
    v.body[20].o[0] += 2
    v.run_script('rtc_un_put', 20, 6, 1)
    v.run_script('rtc_un_settle', 1, 64)
    check(v.scripted[20][0] == saved and v.g['rtc_cx6'] == round(saved[0]*100),
          f'R12 나누기 직후 밀린 좌표 채택 방지 {saved} → {v.scripted[20][0]}')


def terrain_tests(mod,cam,run,trig):
    import rtc_options as O
    import rtc_terrain as T
    import rtc_markers as M

    def scene(height,**opts):
        v=fresh(mod,trig)
        v.files={R.Q['cfg']:{O.key(k):val for k,val in opts.items()}}
        v.exec(cam[-60.0])
        v.g.update(rtc_pitch=-7000,rtc_yaw=0,rtc_px=0,rtc_py=0,rtc_pz=height,rtc_mark=1,rtc_dep=3,rtc_ag=v.player)
        v.body={v.player:Pos(),20:Pos()}; v.body[20].o=[0.,height/300.,0.]
        v.div[20]=1; v.teams[20]=1; v.mouse=(500,375)
        return v

    def slot(k):
        return v.aslot.get((v.player,k),0)

    def seen(k,n):
        return [v.ovl[t] for t in range(slot(k),slot(k)+n) if slot(k) and v.ovl[t].get('display',1)]

    for m in (10,80,100,140,150):
        for delta in (-1,0,1):
            v=scene(m*100+delta,dot_m=m)
            frames(v,run,1)
            check(slot(M.USED)==int(delta>=0),f'T05 색원 {m} m, {delta:+} cm')
    v=scene(15000)
    v.body[20].o=[-52.5,-22.5,0.]
    frames(v,run,1)
    v.pos[R.P_PK].o=[-52.5,-22.5,.5]
    v.run_script('rtc_mark_at',v.g['rtc_ol0'],R.W_DOT)
    check(v.regs[0]==1 and slot(M.USED)==1,'T03 좌하단 302,103 끌기 점과 병력 표시')
    v.run_script('rtc_mark_at',v.g['rtc_ol0'],R.W_LAB)
    check(v.regs[0]==1 and v.regs[2]>=R.MK_NY,'T03 좌하단 이름은 알림 위로 이동')
    for line,tint in ((0,0),(0,1),(1,0),(1,1)):
        v=scene(10000,lines=line,tint=tint,land_m=80,dot_m=100)
        v.ground=lambda x,y:.27*x+.1*y
        frames(v,run,1)
        check(slot(T.PROGRESS)==(64 if line or tint else 0),'T08 프레임당 최대 64 지면 표본')
        frames(v,run,6)
        levels=seen(T.COLOR,384)
        check(bool(levels)==bool(tint) and bool(seen(T.LINE,T.MAX_LINE))==bool(line) and
              slot(M.USED)==1 and (not tint or len({o['overlay_set_color'] for o in levels})==5),
              f'T07 등고선 {line} 색면 {tint}, 5단계, 색원 유지')
        if line or tint:
            first=slot(T.LEGEND)
            key=v.ovl[first+1]
            end=v.ovl[first+6]
            width=end['overlay_set_size'][0]//50
            check(key['pos'][0]+380<R.GO_RECT[0]-10 and end['pos'][0]+width<R.GO_RECT[0]-10
                  and key['overlay_set_color']==R.HINT_INK and key['pos'][1]>=R.GO_RECT[1],
                  'T08 지형 범례와 마지막 색상 칸은 전투 시작 버튼 왼쪽')
            v.down={R.K_D}; frames(v,run,1)
            check(slot(T.LAST)==v.g['rtc_px']!=0 and slot(T.VISIBLE),'T08 수평 이동 재투영')
            v.down={R.K_PGDN}; frames(v,run,10,90)
            check(not seen(T.LEGEND,10) and not seen(T.COLOR,384) and not seen(T.LINE,T.MAX_LINE)
                  and not slot(T.VISIBLE),'T08 줌인 후 지형 숨김')
    v=scene(10000,lines=1,tint=1,land_m=80,dot_m=10)
    frames(v,run,7)
    mid=slot(T.NUM)+1
    name=v.g['rtc_ol1']
    for y,visible in ((-6,0),(6,1),(-6,0)):
        v.body[20].o=[0,y,0.]
        frames(v,run,7)
        a,b=v.ovl[name],v.ovl[mid]
        check(a['display'] and a['pos'][0]==b['pos'][0] and
              (abs(a['pos'][1]-b['pos'][1])>=R.LABEL_DY)==bool(visible) and
              b['display']==visible and len(seen(T.NUM,3))==2+visible and slot(M.USED)==1,
              f'T08 정지 카메라에서 이동한 이름 우선, 겹친 고도만 숨김과 복원 {y}')
    v=scene(10000,lines=1,tint=1,legend=0)
    frames(v,run,7)
    check(not seen(T.LINE,T.MAX_LINE) and len(seen(T.COLOR,384))>0 and not slot(T.LEGEND),'T07 평지에는 거짓 등고선 없음')
    v=scene(1000,ease=0,wheel=200,speed=125,edge=0)
    v.mouse=(1,375);v.down=v.clicked={R.K_WDN}
    frames(v,run,1)
    check(v.g['rtc_px']==0 and v.g['rtc_pz']==1880 and v.g['rtc_spd']==125,'T10 0 ms, 휠 200%, 속도 125%, 가장자리 끔')
    v=scene(15000,dots=0,outline=0,names=0,flags=0,targets=0)
    frames(v,run,2)
    check(slot(M.USED)==0 and all(not v.ovl[v.g[f'rtc_ol{i}']].get('display',1) for i in range(9)),'T10 색원과 이름표 끔')
    # 원점 고정 후 셀 전체를 같은 cm 높이로 주어 경계와 음수 내림을 직접 검증한다.
    for cm,band in ((-1001,0),(-1000,1),(-999,1),(-1,1),(0,2),(1,2),(999,2),(1000,3),(1999,3),(2000,4)):
        v=scene(10000,tint=1)
        v.aslot[v.player,T.PROGRESS]=T.SIZE
        for j in range(T.SIZE):
            v.aslot[v.player,T.BASE+j]=cm
        frames(v,run,1)
        check({p['overlay_set_color'] for p in seen(T.COLOR,384)}=={T.INK[band]},f'T07 고저차 {cm} cm')
    for step,opacity in ((5,10),(10,30),(20,50)):
        v=scene(15000,lines=1,tint=1,step=step,opacity=opacity)
        v.ground=lambda x,y:.005*x*y
        frames(v,run,7)
        pts=seen(T.LINE,T.MAX_LINE)
        check(0<len(pts)<=T.MAX_LINE and {p['overlay_set_alpha'] for p in seen(T.COLOR,384)}=={opacity*255//100},
              f'T07 안장면 간격 {step} m · 농도 {opacity}% · {len(pts)}점')
        ref=slot(T.ORIGIN)
        v.g['rtc_yaw']=9000
        frames(v,run,1)
        check(slot(T.ORIGIN)==ref and slot(T.LAST+3)==v.g['rtc_yaw'],'T08 회전 때 재투영과 최초 기준 보존')
    for m in (10,80,100,140,150):
        for delta in (-1,0,1):
            v=scene(m*100+delta,land_m=m,lines=1,dot_m=80)
            frames(v,run,1)
            check((slot(M.LAND)==2)==(delta>=0) and (slot(M.TOP)==2)==(m*100+delta>=8000),
                  f'T05 독립 지형 {m} m, {delta:+} cm')
    # 엔진의 첫 오버레이 번호는 0일 수 있다. 해석기의 dict 생성 순서에 의존하지 않는다.
    for first,opts,num in ((T.COLOR,{'tint':1},384),(T.LINE,{'lines':1},T.MAX_LINE)):
        v=scene(10000,**opts)
        frames(v,run,7)
        v.aslot[v.player,first]=0
        v.ovl.update({i:{'display':1} for i in range(num)})
        v.g['rtc_pz']=3000
        v.aslot[v.player,M.LAND]=1
        frames(v,run,1)
        check(not any(v.ovl[i]['display'] for i in range(num)),f'T08 0번부터 {num}개 지형 잔류 없음')
    check(T.SEGMENTS<T.LEVEL_X<=T.LEVEL_Y-3 and T.LEVEL_Y+3<=T.BASE and T.BASE+T.SIZE<=M.POOL and T.MAX_LINE+384+10<=960,'T08 슬롯 및 오버레이 상한')


def marker_slots():
    import rtc_markers as M
    import sai_patch as AI
    check(max(AI.AGENT_SLOTS) < UN.S_LS + UN.ROWS <= M.CAP and
          M.RECTS + 3 * (18 + R.Q_SETS) <= M.ANCHOR and M.ANCHOR + 9 <= R.Z_DIST <= R.Z_STAMP < R.FO.FB and
          R.FO.FB + R.FO.FMAX * R.FO.FW <= M.POOL and
          M.TOP < M.PLATES and M.PLATES + 18 <= M.RECTS and R.Z_STAMP < M.OV and
          M.OV + 45 <= M.LEFT and M.LEFT + 75 <= M.RIGHT and M.RIGHT + 75 <= M.LEAD and
          M.LEAD + 9 <= M.OUT_N < M.OUT_WIDTH < M.OUT_USED < M.OUT_PTR and
          M.OUT_PTR + R.KD.KMAX <= M.OUT_DATA and M.OUT_DATA + R.KD.KMAX * 3 <= R.FO.FB and
          R.KD.SLOT_KG < R.DEP_ID <= R.DEP_SET < min(AI.AGENT_SLOTS),
          '표식 슬롯은 SAI·병종 목록과 저장 편성 규칙을 피한다')


def run_vm(mod, out):
    print('3 해석기')
    marker_slots()
    vm = VM(mod)
    head, cam = prsnt_ops(mod, out, R.CAM)
    _, st = prsnt_ops(mod, out, R.SET)
    check(head.split()[1:3] == ['0', '0'], f'자유 카메라 화면: 입력을 받는 화면(플래그 0), 배경 없음 ({head})')
    Q = R.Q
    # 설정 파일
    vm.files = {}
    D = R.DEP_R // 100
    vm.run_script('rtc_cfg_load'); check([vm.regs[k] for k in range(4)] == [1, 1, D, 1], f'설정 파일이 없으면 켜짐, 화면 표식 켬, 부대 카드 켬, 배치 거리 {D} m')
    vm.run_script('rtc_cfg_save', 0, 1, 200, 0); vm.run_script('rtc_cfg_load')
    check(vm.files[Q['cfg']] == {Q['k_off']: 1, Q['k_nomark']: 0, Q['k_deprange']: 200, Q['k_nocard']: 1} and [vm.regs[k] for k in range(4)] == [0, 1, 200, 0],
          '끄고 저장하면 off 1, 다시 읽으면 꺼짐(배치 거리 200 m, 부대 카드 끔도 그대로)')
    vm.run_script('rtc_cfg_save', 1, 0, D, 1); vm.run_script('rtc_cfg_load')
    check(vm.regs[0] == 1 and vm.regs[1] == 0 and vm.files[Q['cfg']] == {Q['k_off']: 0, Q['k_nomark']: 1, Q['k_deprange']: D, Q['k_nocard']: 0}, '켜고 표식은 끄고 저장')
    vm.files = {Q['cfg']: {Q['k_off']: 0}}; vm.run_script('rtc_cfg_load')
    check([vm.regs[k] for k in range(4)] == [1, 1, D, 1], f'옛 설정 파일(nomark·deprange·nocard 없음): 화면 표식·부대 카드 켬, 배치 거리 {D} m')
    for got, want in ((5, R.DEP_M_LO), (5000, R.DEP_M_HI)):
        vm.files = {Q['cfg']: {Q['k_deprange']: got}}; vm.run_script('rtc_cfg_load')
        check(vm.regs[2] == want, f'설정 파일 배치 거리 {got} m → {want} m로 묶음')
        vm.run_script('rtc_cfg_save', 1, 1, got, 1); check(vm.files[Q['cfg']][Q['k_deprange']] == want, f'배치 거리 {got} m 저장 → {want} m')
    vm.reset(); vm.files = {Q['cfg']: {Q['k_deprange']: 300}}; vm.exec(R.TRIGGERS[0][2]); check(vm.g.get('rtc_dr') == 30000, '시작 트리거: 배치 거리를 cm로 읽는다(300 m)')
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
    # 몸 숨기기: 투명·무물리, 대역(없으면 원래 자리) 아래 지면 50 m 밑(2026-12-07: 장면 구석이면 명령 지도에 점으로 보이고 적이 달려감), 원래 자리·방향·체력 기억
    bo = vm.body[vm.player].o; gz = vm.ground(5.0, 5.0)
    check(vm.nodyn.get(vm.player) == 1 and vm.vis.get(vm.player) == 0 and abs(bo[0] - 5) < 0.01 and abs(bo[1] - 5) < 0.01 and abs(bo[2] - (gz - 50)) < 0.02 and at_stash(vm, vm.player),
          f'켜기: 몸을 투명·무물리로 {"대역" if R.DECOY else "원래 자리"} 아래 땅속에 ({[round(c, 2) for c in bo]})')
    check((vm.g['rtc_ag'], vm.g['rtc_ride'], vm.g['rtc_hx'], vm.g['rtc_hy'], vm.g['rtc_hz'], vm.g['rtc_hr'], vm.g['rtc_hp']) == (vm.player, -1, 500, 500, 1050, 30, 63),
          '켜기: 원래 자리·방향·체력 기억')
    f = vm.cam.axis(1)
    check(abs(math.degrees(math.asin(f[2])) - R.PITCH0 / 100) < 0.1, '카메라 앞 방향이 아래로 35도')
    texts = [o.get('text') for o in vm.ovl.values()]
    keyed = lambda s: re.sub(r'[{]s(\d+)[}]', lambda m: f'<{R.CUSTOM[int(m.group(1)) - 40][0]}>', s)  # noqa: E731
    h1, h2 = keyed(dict(R.TEXTS)['h1']), keyed(dict(R.TEXTS)['h2'])
    check(h1 in texts and h2 in texts and '<toggle>' in h2 and '<rotl>' in h1 and all('{' not in (x or '') for x in texts),
          f'힌트 두 줄: 조작 설정에 배정된 키 이름으로 ({h2[:40]}…)')
    check('돌기' in dict(R.TEXTS)['h1'] and '회전' not in dict(R.TEXTS)['h1'], '첫 힌트 줄은 돌기라 쓴다')
    marks = {vm.g[f'rtc_{p}{k}'] for k in range(9) for p in ('ol', 'om')}
    flags = {vm.g['rtc_aw0'] + R.ARROW_N + 1 + i for i in range(R.Q_SETS)}      # 대기열 깃발
    btx = set(range(vm.g['rtc_bt0'], vm.g['rtc_aw0']))
    hints = [o for i, o in vm.ovl.items() if o['kind'] == 'create_text_overlay' and i not in marks | flags | btx and i < first_card(vm)]
    inks = [o.get('overlay_set_color') for o in hints]
    check(inks == [R.HINT_INK] * 3 + [R.SEL_INK], f'상단 안내 흰색, 아래쪽 명령 대상 청록색 {inks}')
    plain = [o.get('text') for o in vm.ovl.values() if o['kind'] == 'create_text_overlay' and not o.get('flags', 0) & R.TF_OUTLINE]
    check(plain == [], f'전투 화면 글자는 모두 외곽선 {plain[:4]}')
    h3 = keyed(dict(R.TEXTS)['h3'])
    check(h3 in texts and '<spdup>' in h3 and '<auto>' in h3, f'넷째 힌트 줄: 가운데 버튼·속도·일제 사격 ({h3[:40]}…)')
    poss = [o.get('pos') for o in hints if o.get('pos')]
    check(len(poss) == 4 and all(not (20 <= x <= 360 and 85 <= y <= 190) for x, y in poss) and sorted(y for x, y in poss) == [R.SEL_Y, *sorted(R.HINT_Y)], f'힌트 줄: 조작 안내 셋은 화면 맨 위, 고른 대형은 아래 버튼 위 {poss}')
    check(len(marks) == 18 and all(vm.ovl[i].get('display') == 0 for i in marks), '표식 오버레이 18개(대형마다 이름표·명령 위치)는 숨긴 채 만든다')
    run = cam[-61.0]
    zoom_tests(mod, cam, run, trig)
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
    check(abs(vm.cam.o[2] - vm.ground(*vm.cam.o[:2]) - R.MIN_H / 100) < 0.02, f'PgDn: 지면 위 {R.MIN_H / 100} m에서 멈춘다')
    vm.down = {R.K_UP}; frames(vm, run, 400, 100); vm.down = set()
    check(abs(vm.cam.o[2] - vm.ground(*vm.cam.o[:2]) - R.MAX_H / 100) < 0.02, f'PgUp: 지면 위 {R.MAX_H / 100} m에서 멈춘다')
    z0 = vm.cam.o[2]; vm.clicked = {R.K_WUP}; frames(vm, run, 3, 90)
    check(abs(vm.cam.o[2] - z0 + 38) < 0.02, '휠 위로: 150 m에서 38 m 하강')
    z0 = vm.cam.o[2]; vm.clicked = {R.K_WDN}; frames(vm, run, 3, 90)
    check(abs(vm.cam.o[2] - z0 - 28.88) < 0.02, '휠 아래로: 112 m에서 28.88 m 상승')
    # 보조 휠이 연속 이동에 들어가거나 기본 방향과 서로 상쇄되지 않아야 한다.
    normal_key = vm.gkey
    for direction, wheel, sign in [('up', R.K_WUP, 1), ('down', R.K_WDN, -1)]:
        vm.gkey = lambda key, alt=0: wheel if alt and key == R.GK[direction] else normal_key(key, alt)
        zs = []
        for ms in (8, 16, 50):
            vm.g['rtc_pz'] = 1000 + round(100 * vm.ground(*vm.cam.o[:2]))
            start = vm.g['rtc_pz']; vm.down = {wheel}; vm.clicked = set() if ms == 16 else {wheel}; frames(vm, run, 1, ms)
            check(vm.g['rtc_pz'] == start and vm.aslot[vm.player, R.Z_DIST] == sign * 440,
                  f'Z08 보조 휠 한 번만 접수 {direction} {ms} ms')
            vm.down = set(); frames(vm, run, math.ceil(180 / ms), ms)
            zs.append(vm.g['rtc_pz'] - start)
        check(all(abs(x - sign * 440) <= 1 for x in zs), f'보조 키 휠 {direction} 지상 10m에서 한 번, 프레임 독립 {zs}')
        vm.mouse = tab_at(1); vm.down = {wheel}; vm.clicked = set(); start = vm.g['rtc_pz']; frames(vm, run, 2)
        check(vm.g['rtc_pz'] == start and not vm.aslot[vm.player, R.Z_DIST], '보조 휠이 메뉴 위에서 높이를 바꾸지 않음')
        vm.down = set(); vm.mouse = (500, 375)
    vm.gkey = normal_key
    # 회전: Q 1초면 +90도, 오른쪽 끌기
    y0 = vm.g['rtc_yaw']; vm.down = {R.K_ROTL}; frames(vm, run, 50, 20); vm.down = set()
    check(abs(vm.g['rtc_yaw'] - y0 - 9000) <= 20, f'← 1초: 왼쪽으로 90도 ({(vm.g["rtc_yaw"] - y0) / 100})')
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
    vm.ray = ((0.0, 0.0, 30.0), (0.0, s2, -s2)); lclick(vm, run)
    exp = [('order', 1, 0, 0), ('pos', 1, 0, (0.0, 30.0, 0.0)), ('order', 1, 2, 0), ('pos', 1, 2, (0.0, 30.0, 0.0))]
    check(vm.orders == exp, f'왼쪽 클릭: 고른 대형 0·2에 고수 명령과 위치 {vm.orders}')
    check([vm.g.get(f'g_formation_group{k}_selected', 0) for k in range(9)] == [0] * 9 and vm.msgs == [Q['moved']], '원본 선택 변수는 쓰고 나서 되돌린다, 알림')
    vm.orders = []; vm.msgs = []; vm.ray = ((0.0, 0.0, 30.0), (0.0, s2, s2)); lclick(vm, run)
    check(vm.orders == [] and vm.msgs == [Q['noground']], '하늘 클릭: 명령 없음, 알림')
    # PoP 대형 켜짐: 원본 지도와 같은 대형 스크립트를 부른다(대형 종류 0이면 건너뜀)
    vm.g['g_option_formations'] = 1; vm.g['g_disciplined_faction'] = 1; vm.calls = []; vm.listen = {2}
    vm.g['cavalry_formation_type'] = 1; vm.ray = ((0.0, 0.0, 30.0), (0.0, s2, -s2)); lclick(vm, run)
    names = [c[0] for c in vm.calls]
    check('form_cavalry' in names and 'set_formation_position' in names, f'PoP 대형: 기병 대형 스크립트 {names}')
    vm.g['g_option_formations'] = 0
    # 돌격·정지
    vm.listen = {1}; vm.calls = []; vm.clicked = {R.K_CHARGE}; frames(vm, run, 1)
    check(vm.calls == [('team_give_order_from_order_panel', vm.player, R.ORD_CHARGE)] and vm.g['g_formation_group1_selected'] == 1, f'V: 원본 명령 패널 스크립트로 돌격 {vm.calls}')
    aid = 900; vm.body[aid] = Pos(); vm.g['rtc_bh'] = 0b11; vm.aslot[(aid, R.SLOT_TK)] = 2; vm.calls = []; vm.clicked = {R.K_STAND}; frames(vm, run, 1)
    check(vm.calls == [('team_give_order_from_order_panel', vm.player, R.ORD_STAND)] and vm.g['rtc_bh'] == 0b01 and vm.aslot[(aid, R.SLOT_TK)] == 0,
          'B: 그 자리에 정지, 고른 대형(1)이 붙잡혀 있었으면 풀어 준다(줄 자리 슬롯도 지움)')
    vm.g['rtc_bh'] = 0; vm.body.pop(aid)
    # 힌트 줄
    vm.listen = {0, 2}; vm.alive = True; frames(vm, run, 1)
    t = vm.ovl[vm.g['rtc_hint']]['text']
    check(t == '고른 대형: C0 C2', f'힌트: 고른 대형 이름만, 몸·대역 안내는 없다 ({t})')
    for ls, want in (({0, 1, 2}, '고른 대형: C0 C1 C2'), ({0, 2, 5, 8}, '고른 대형: 1 3 6 9'), (set(range(9)), '고른 대형: 전체')):
        vm.listen = ls; frames(vm, run, 1)
        t = vm.ovl[vm.g['rtc_hint']]['text']
        check(t == want if len(ls) < 9 else t == '고른 대형: 전체' or '개 부대 /' in t, f'힌트: {len(ls)}개 고름 → {t}')
    vm.alive = False; vm.listen = set(); frames(vm, run, 1)
    check(vm.ovl[vm.g['rtc_hint']]['text'] == '고른 대형: 없음', '힌트: 없음')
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
    # 켜 있는 동안 몸 지키기(전투 트리거): 움직였거나 다쳐도 숨길 자리·원래 체력으로. 대역이 움직이면 그 아래로 따라간다
    vm.body[vm.player].o = [1.0, 1.0, 0.0]; vm.hp[vm.player] = 5
    keep = trig[4]
    d = vm.g.get('rtc_dec', -1)
    if d >= 0:
        vm.body[d].o = [20.0, -7.0, 0.0]; vm.hp[d] = 63
    if vm.block(keep[0], 0, len(keep[0]), {}, []):
        vm.exec(keep[1])
    check(at_stash(vm, vm.player) and vm.hp[vm.player] == 63 and (d < 0 or abs(vm.body[vm.player].o[0] - 20) < 0.01),
          f'켜 있는 동안: 몸을 숨길 자리({"움직인 대역" if d >= 0 else "원래 자리"} 아래)에, 체력 그대로 ({[round(c, 2) for c in vm.body[vm.player].o]})')
    if d >= 0:      # 대역을 원래 자리·방향으로 돌려 둔다(뒤의 끄기 시험이 원래 자리를 본다)
        vm.body[d] = Pos(); vm.body[d].o = [5.0, 5.0, 10.5]; vm.body[d].rot(2, 30)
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
    check(vm.g['deathcam_on'] == 1 and vm.cam_mode == 1 and vm.g['deathcam_death_pos_x'] == 30000 and vm.g['deathcam_death_pos_z'] == 200000
          and vm.g.get('deathcam_total_rotx') == vm.g['rtc_pitch'] * 100 and vm.mult == 100,
          f'쓰러진 뒤 끄기: 사망 카메라가 이어받는다(Home 위치 = 지금 카메라, 고개 각도 {vm.g.get("deathcam_total_rotx")}, 배율 {vm.mult})')
    # 사망 카메라가 없는 템플릿(성 안 2곳·은신처, rtc_fl 비트 2)
    vm.fallen = False; vm.g.update(rtc_cam=0, deathcam_on=0); vm.exec(cam[-60.0]); vm.fallen = True; vm.g['rtc_fl'] = 2; vm.exec(vm.scripts['rtc_cam_off'])
    check(vm.cam_mode == 0 and vm.g['deathcam_on'] == vm.g['rtc_dc'], f'사망 카메라가 없는 템플릿: 쓰러진 뒤 끄면 원본 시점 (카메라 방식 {vm.cam_mode}, deathcam_on {vm.g["deathcam_on"]})')
    vm.g['rtc_fl'] = 0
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
    check(vm.g['rtc_ride'] == 9 and vm.nodyn.get(vm.player) == 1 and vm.nodyn.get(9) == 1 and vm.vis.get(vm.player) == 0 and vm.vis.get(9) == 0
          and at_stash(vm, 9) and at_stash(vm, vm.player), '말 탄 채 켜기: 말과 몸을 함께 숨김')
    vm.body[9].o = [0.0, 0.0, 0.0]; vm.exec(trig[4][1]); check(at_stash(vm, 9), '말 탄 채: 매 프레임 말을 숨길 자리에')
    vm.exec(vm.scripts['rtc_cam_off'])
    check([round(c, 2) for c in vm.body[9].o] == [10.0, -20.0, 0.0] and (vm.nodyn[vm.player], vm.nodyn[9], vm.vis[vm.player], vm.vis[9]) == (0, 0, 1, 1),
          '말 탄 채 끄기: 말과 몸을 대역 자리(움직이지 않았으면 원래 자리)로')
    marker_dots(mod, cam, run, trig)
    stability_tests(mod, cam, run, trig)
    terrain_tests(mod, cam, run, trig)
    marker_flags(mod, cam, run, trig)
    new_tests(mod, out, cam, run, trig)
    dep_tests(mod, out, cam, run, trig)
    dec07_tests(mod, out, cam, run, trig, st)
    queue_tests(mod, cam, run, trig)
    card_tests(mod, cam, run, trig)
    split_tests(mod, cam, run, trig)
    kind_tests(mod, cam, run, trig)
    form_tests(mod, out, cam, run, trig)
    if R.UPROBE:
        probe_tests(mod, cam, run, trig)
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
    D = R.DEP_R // 100; K = (Q['k_off'], Q['k_nomark'], Q['k_deprange'], Q['k_nocard'])
    O = R.OPT
    def event(idx,val=0):
        vm.tp = (idx,val); vm.exec(st[-62.0]); vm.ovl = {}; vm.nov = 0; vm.exec(st[-60.0])
    def tabs(j):
        event(vm.g['rtc_ui_cb2']+j)
    def row(j,val=0):
        event(vm.g['rtc_ui_cb2']+6+j*2,val)
    check(vm.ovl[vm.g['rtc_ui_cb']]['overlay_set_val']==0 and vm.ovl[vm.g['rtc_ui_cb2']+6].get('display')==0,'전체 끔이면 세부 조작 숨김')
    vm.files[Q['cfg']]['other']=91
    for flag in ('read_failure','write_failure'):
        old=dict(vm.files[Q['cfg']]); vm.msgs=[]
        setattr(vm,flag,True)
        event(vm.g['rtc_ui_cb'],1)
        check(vm.files[Q['cfg']]==old and Q['cfgerr'] in vm.msgs, 'T09 경고와 원본 보존 '+flag)
        setattr(vm,flag,False)
        vm.ovl={}; vm.nov=0; vm.exec(st[-60.0])
    event(vm.g['rtc_ui_cb'],1)
    check(vm.files[Q['cfg']][K[0]]==0,'체크하면 켜짐으로 저장')
    for i,fields in enumerate(O.ROWS):
        tabs(i)
        check(all(vm.ovl[vm.g['rtc_ui_cb2']+n].get('overlay_set_size',(140,40))[1]<=50 for n in range(6)),
              'T16 분류 버튼은 실제 높이 50 이내')
        for j,k in enumerate(fields[::2]):
            ctrl=vm.ovl[vm.g['rtc_ui_cb2']+6+2*j]
            if ctrl['kind']=='create_game_button_overlay':
                check(ctrl.get('overlay_set_size',(140,40))[1]<=50,'T16 값 버튼 높이 '+k)
            check(ctrl['kind'] in ('create_check_box_overlay','create_number_box_overlay','create_game_button_overlay'), f'B안 조작 {i} {k}')
    tabs(0); row(2,150); row(0,0); tabs(2); row(2); row(0,0)
    check(vm.files[Q['cfg']]=={K[0]:0,K[1]:1,K[2]:150,K[3]:1,'other':91,O.key('dot_m'):10},'높이·표식·거리·부대 카드와 미지 키 보존')
    tabs(3); row(0,1); row(1,1); row(3)
    check(vm.files[Q['cfg']][O.key('step')]==20,'등고 간격 10→20')
    event(vm.g['rtc_ui_cb'],0)
    check(vm.files[Q['cfg']][K[0]]==1 and vm.files[Q['cfg']][K[2]]==150,'끄면 세부값 유지')
    vm.started = []
    vm.tp = (vm.g['rtc_ui_done'], 0); vm.exec(st[-62.0]); check(vm.started == [R.MODOPT], '완료: 모드 옵션으로')
    vm.started = []; vm.clicked = {1}; vm.exec(st[-61.0]); check(vm.started == [R.MODOPT], 'Esc: 모드 옵션으로')
    # 2026-12-12 하단 바: 기본값(붉은 글자)과 확인 창(rtc_fl 비트 8). 해석기는 화면을 다시 열어도 지난 오버레이를 지우지 않으므로 비우고 연다
    def reload():
        vm.ovl = {}; vm.nov = 0; vm.started = []; vm.exec(st[-60.0])

    def press(v_):
        vm.started = []; vm.tp = (vm.g[v_], 0); vm.exec(st[-62.0])
    was = dict(zip(K, (1, 1, 300, 1))); cfg = lambda: vm.files[Q['cfg']]  # noqa: E731
    said = lambda s, pos: any(o['kind'] == 'create_text_overlay' and o.get('text') == s and o.get('pos') == pos for o in vm.ovl.values())  # noqa: E731
    vm.reset(); vm.files = {Q['cfg']: dict(was)}; vm.exec(st[-60.0]); r = vm.ovl[vm.g['rtc_ui_reset']]
    check(r['kind'] == 'create_game_button_overlay' and r['pos'] == (160, 24) and r.get('overlay_set_color') == 0xAA2200 and vm.ovl[vm.g['rtc_ui_done']]['pos'] == (840, 24)
          and said('Esc: 완료', (500, 34)), '하단 바: 붉은 기본값 왼쪽, Esc 안내, 완료 오른쪽')
    press('rtc_ui_reset')
    check(cfg() == was and vm.g['rtc_fl'] & 8 and vm.started == [R.SET], '기본값을 누르면 값은 그대로이고 확인 상태')
    reload()
    by = lambda *kinds: [o for o in vm.ovl.values() if o['kind'] in kinds]  # noqa: E731
    foot = [o for o in by('create_mesh_overlay') if o.get('pos') == R.U.FOOT[:2]]
    check(by('create_check_box_overlay', 'create_number_box_overlay', 'create_game_button_overlay') == []
          and [o['pos'] for o in by('create_image_button_overlay')] == [(270, 264), (270, 204)] and len(foot) == 1 and foot[0].get('overlay_set_alpha') == 0
          and said('확인', (500, 272)) and said('취소', (500, 212)) and said(dict(R.TEXTS)['ask'], (500, 430)),
          '확인 상태: 체크 상자·숫자 칸·게임 버튼을 만들지 않고 하단 띠를 숨긴다')
    ask = dict(R.TEXTS)['ask'].split('^'); check(len(ask) == 2 and all(x.endswith('.') for x in ask), f'확인 창 글의 줄마다 마침표로 끝난다 {ask}')
    press('rtc_ui_done')
    check(cfg() == was and vm.g['rtc_fl'] & 8 == 0 and vm.started == [R.SET], '취소 → 값 그대로, 평소 상태')
    reload(); press('rtc_ui_reset'); reload(); press('rtc_ui_reset')
    check(cfg() == {O.key(k):O.default(k) for k in O.KEYS} and vm.g['rtc_fl'] & 8 == 0 and vm.started[-1:] == [R.SET], '확인 → 전장 지휘 설정이 기본값, 평소 상태')
    vm.g['rtc_fl'] = 9; vm.started = []; vm.clicked = {1}; vm.exec(st[-61.0])
    check(vm.g['rtc_fl'] == 1 and vm.started == [R.SET], '확인 상태의 Esc → 평소 상태')
    for k,(d,lo,hi,unit) in O.NUM.items():
        for src,expected in ((lo-1,lo),(hi+1,hi),(lo,lo),(hi,hi),(d,d)):
            tmp=VM(mod)
            tmp.exec([f'assign reg7 {src}',*O.bound(k,'reg7')])
            check(tmp.regs[7]==expected,f'T09 {k} {src} → {expected}')
    TX = dict(R.TEXTS)
    check(TX['on3'].endswith(f'기본 {R.DEP_R // 100}, {R.DEP_M_LO}~{R.DEP_M_HI})') and TX['on_note'].startswith('전장 지휘 사용을 끄면') and '{s%d}' % R.KREG['go'] in TX['k7'],
          '설정 화면 글: 배치 거리 범위, 끄기의 주어, 전투 시작 키')
    # 모드 옵션 버튼
    _, mo = prsnt_ops(mod, out, R.MODOPT)
    vm.reset(); vm.g['rtc_ui_open'] = 55; vm.tp = (55, 0); vm.g['rtc_fl'] = 9
    loc = {0: 55}; vm.block(mo[-62.0][2:9], 0, 7, loc, []); check(vm.started == [R.SET], '모드 옵션의 전장 지휘 버튼: 설정 화면')
    check(vm.started == [R.SET] and vm.g['rtc_fl'] == 1, '모드 옵션에서 열면 평소 상태(확인 창 깃발만 지운다)')
    hit = [s for s in mo[-60.0] if s.startswith('position_set_')][-2:]
    check(hit == [f'position_set_x 1 {R.OPEN_BUTTON[0]}', f'position_set_y 1 {R.OPEN_BUTTON[1]}'], f'버튼 위치 {R.OPEN_BUTTON}')
    per_template(mod, cam)
    # 해석기 자체: 부른 스크립트가 맨 위 조건에서 실패하면 부른 쪽도 거기서 끊긴다(엔진과 같게)
    v2 = VM(mod); v2.scripts.update(x_fail=['eq 1 0'], x_call=['assign reg5 1', 'call_script x_fail', 'assign reg5 2'])
    v2.exec(v2.scripts['x_call']); check(v2.regs.get(5) == 1, f'call_script 실패 전파 ({v2.regs.get(5)})')
    v2.g['rtc_bh'] = 5; v2.exec(['val_or rtc_bh 2']); check(v2.g['rtc_bh'] == 7, f'val_or ({v2.g["rtc_bh"]})')
    # 2026-12-12: 자유 카메라 동안 엔진의 대상 이름 상자를 끈다
    v = fresh(mod, trig); v.details = 0; v.exec(trig[0][1]); got = [v.details]
    v.exec(cam[-60.0]); got.append(v.details); v.exec(v.scripts['rtc_cam_off']); got.append(v.details)
    v.g['rtc_cam'] = 0; v.exec(cam[-60.0]); got.append(v.details); v.alive = False; v.fallen = True; v.exec(v.scripts['rtc_cam_off']); got.append(v.details)
    check(got == [1, 0, 1, 0, 1], f'켜면 대상 이름 상자를 끄고 끄면 되돌린다 {got}')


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
            if f.endswith(('.txt', 'module.ini')):
                shutil.copyfile(os.path.join(SRC, f), os.path.join(inst, f))
        shutil.copytree(os.path.join(out, 'languages'), os.path.join(inst, 'languages'))
        shutil.copyfile(os.path.join(out, 'module_controls_template.ini'), os.path.join(inst, 'module_controls_template.ini'))
        R.build(inst, os.path.join(tmp, 'o_inst'))
        same = all(open(os.path.join(out, f), 'rb').read() == open(os.path.join(tmp, 'o_inst', f), 'rb').read()
                   for f in ('module_controls_template.ini', 'languages/en/ui.csv', 'languages/ko/ui.csv', 'presentations.txt', 'mission_templates.txt'))
        check(same, '설치본의 이름표 줄(20줄)·template 파일이 입력에 있어도 똑같이 다시 만든다(빌드 체인은 설치본 languages·ini를 읽음)')
        # 2026-12-12 설치본(fx4): 틀 19칸, 지금 이름 19줄, 20번 줄 없음
        for lang in ('en', 'ko'):
            a = open(os.path.join(SRC, 'languages', lang, 'ui.csv'), 'rb').read(); nl = CRLF.encode() if CRLF.encode() in a else LF.encode()
            a = a if a.endswith(nl) else a + nl
            open(os.path.join(inst, 'languages', lang, 'ui.csv'), 'wb').write(a + b''.join(x.encode('utf-8') + nl for x in key_names()[:19]))
        try:
            R.build(inst, os.path.join(tmp, 'o_fx4'))
            same = all(open(os.path.join(out, f), 'rb').read() == open(os.path.join(tmp, 'o_fx4', f), 'rb').read()
                       for f in ('module_controls_template.ini', 'languages/en/ui.csv', 'languages/ko/ui.csv'))
        except PortError as e:
            same = False; print(f'       {e}')
        check(same, '20번 줄이 없는 설치본(이름표 19줄)이 입력에 있어도 똑같이 다시 만든다')
        # 이전 판(2026-12-05 키 12개, 2026-12-06 fin27 키 18개, 2026-12-12까지 키 19개. 모두 20칸·옛 이름)이 설치한 template 파일·이름표 줄이 입력에 있어도 같은 결과(키는 끝에만 더함)
        for nk in (12, 18, 19):
            old = R.CUSTOM[:nk]
            open(os.path.join(inst, 'module_controls_template.ini'), 'wb').write(R.controls_ini(old, R.OLD_SLOTS).replace(LF, CRLF).encode('ascii'))
            for lang in ('en', 'ko'):
                a = open(os.path.join(SRC, 'languages', lang, 'ui.csv'), 'rb').read(); nl = CRLF.encode() if CRLF.encode() in a else LF.encode()
                a = a if a.endswith(nl) else a + nl
                open(os.path.join(inst, 'languages', lang, 'ui.csv'), 'wb').write(a + b''.join(f'ui_custom_key_{i + 1}|{x}'.encode('utf-8') + nl for i, x in enumerate(OLD19[:nk])))
            try:
                R.build(inst, os.path.join(tmp, f'o_old{nk}'))
                same = all(open(os.path.join(out, f), 'rb').read() == open(os.path.join(tmp, f'o_old{nk}', f), 'rb').read()
                           for f in ('module_controls_template.ini', 'languages/en/ui.csv', 'languages/ko/ui.csv'))
            except PortError as e:
                same = False; print(f'       {e}')
            check(same and R.OLD_KEYS == (12, 18) and R.OLD_NAMES == OLD19, f'이전 판(키 {nk}개)의 설치 파일이 입력에 있어도 키 {len(R.CUSTOM)}개로 똑같이 다시 만든다')
        q = os.path.join(inst, 'module_controls_template.ini'); open(q, 'ab').write(b'x')
        try:
            R.build(inst, os.path.join(tmp, 'o_inst2')); check(False, '내용이 다른 template 파일이면 멈춤')
        except PortError as e:
            check('module_controls_template.ini' in str(e), '내용이 다른 template 파일이면 멈춤')
        bad = os.path.join(tmp, 'bad'); os.makedirs(bad)
        for f in os.listdir(SRC):
            if f.endswith(('.txt', 'module.ini')):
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
        # 전투 직전 메뉴의 선택지가 예상과 다르면 멈춘다(원본 메뉴를 고치는 자리를 잘못 짚지 않게)
        bm = os.path.join(tmp, 'bm'); os.makedirs(bm)
        for f in os.listdir(SRC):
            if f.endswith(('.txt', 'module.ini')):
                shutil.copyfile(os.path.join(SRC, f), os.path.join(bm, f))
        shutil.copytree(os.path.join(SRC, 'languages'), os.path.join(bm, 'languages'))
        q = os.path.join(bm, 'menus.txt'); t = open(q, 'rb').read()
        assert t.count(b' mno_ip_pb_l3 ') == 1
        open(q, 'wb').write(t.replace(b' mno_ip_pb_l3 ', b' mno_ip_pb_lx '))
        try:
            R.build(bm, os.path.join(tmp, 'o_bm')); check(False, '전투 직전 메뉴가 예상과 다르면 멈춤')
        except PortError as e:
            check(R.PREBATTLE in str(e), f'전투 직전 메뉴가 예상과 다르면 멈춤: {e}')
        try:
            R.build(SRC, r'C:\x\Modules\y'); check(False, 'Modules 아래 출력 거부')
        except PortError as e:
            check('Modules' in str(e), 'Modules 아래 출력 거부')
        # 가드를 걸 원본 자리를 못 찾으면 멈춘다(모듈 값을 잠깐 바꾼 생성기로)
        def stops(what, word, src, name=None, value=None):
            keep = getattr(R, name) if name else None
            if name:
                setattr(R, name, value)
            try:
                R.build(src, os.path.join(tmp, f'o_{what}')); check(False, f'{what}: 빌드가 끝났다')
            except PortError as e:
                check(word in str(e), f'{what}: {e}')
            finally:
                if name:
                    setattr(R, name, keep)

        def broken(f, old, new):
            d = os.path.join(tmp, 'in_' + f); os.makedirs(d)
            for x in os.listdir(SRC):
                if x.endswith(('.txt', 'module.ini')):
                    shutil.copyfile(os.path.join(SRC, x), os.path.join(d, x))
            shutil.copytree(os.path.join(SRC, 'languages'), os.path.join(d, 'languages'))
            q = os.path.join(d, f); t = open(q, 'rb').read()
            assert old in t, (f, old)
            open(q, 'wb').write(t.replace(old, new)); return d
        stops('전술 가드를 못 찾으면 멈춘다', '전술 가드', SRC, 'TACTIC_SCRIPTS', ('nope',))
        if R.DECOY:
            stops('생성 가드를 못 찾으면 멈춘다', '생성 가드', SRC, 'SPAWN_PARTY', ('nope',))
        stops('18단계 출력이 아니면 멈춘다', '18단계', broken('troops.txt', b'trp_dfes_store ', b'trp_dfes_storx '))
        stops('변수가 외교 자리를 넘으면 멈춘다', '겹친다', SRC, 'VARS', R.VARS + [f'rtc_over{i}' for i in range(R.VAR_END - R.BASE - len(R.VARS) + 1)])
        stops('전투 템플릿이 빠지면 멈춘다', '전투 템플릿 없음', broken('mission_templates.txt', b'mst_bandit_lair ', b'mst_bandit_laix '))
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def main():
    if SRC is None:
        raise SystemExit('사용: py -I -X utf8 tools/wbmerge/test_rtc.py <체인 출력의 base18>')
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
        if R.DECOY and not R.UPROBE:
            print('7 실험판 빌드(RTC_PROBE=2)')
            p = subprocess.run([sys.executable, '-I', '-X', 'utf8', os.path.abspath(__file__), *sys.argv[1:]], capture_output=True, text=True, encoding='utf-8',
                               env=dict(os.environ, RTC_PROBE='2'))
            check(p.returncode == 0 and '결과: 실패 0건' in p.stdout, '실험판 빌드 시험 실패 0건' + ('' if p.returncode == 0 else ' ' + p.stdout[-800:]))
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
