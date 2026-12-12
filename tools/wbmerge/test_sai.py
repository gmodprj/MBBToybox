"""병사 AI 개선(22단계 sai_patch.py) 시험. 사용: py -I -X utf8 test_sai.py <21단계 출력(체인 출력의 base21)>

1 범위: 바뀐 파일은 다섯 개(variables·quick_strings·scripts·presentations·mission_templates). 기존 줄은 개수 줄, 모드 옵션 불러오기·이벤트,
  pandol 보병 사격 AI 트리거(조건 끝에 새 화기 AI가 모두 꺼졌을 때만), pandol AI 무기 교체 트리거(원거리 병사 건너뛰기), 공성탑 배정 트리거 조건만 바뀐다.
  전투 템플릿 9곳 끝에 트리거 6개(들판은 +사기, 공성탑·사다리는 +공성 궁병), 변수는 base 3100까지 채운 뒤 VARS
2 validate.py 오류 0
3 해석기 실행(가짜 엔진: 병사 위치·팀·무기·탄·적 캐시·공격·막기 동작·팀 명령·슬롯):
  시작 값, ① 무기 고정(잠금·다시 들기·풀기·근접 명령·탄 없음), ④ 거리 유지(물러남·끝·원거리 적·말·전장 지휘), ⑤ 일제·교대 사격(AI 팀만, 발사·중지·되돌림),
  ⑦ 창벽·방패벽(고수·밀집·원래 명령·산개, 찌르기 준비·놓기·풀기, 막기 자세), ⑧ 막기·방향 바꾸기·발차기(확률·대기·보정),
  ③ 사기(비율·지휘관·대역·도주 수 제외), ② 공성탑(자리 8개·방패 먼저·다친 병사 교대·시간 단계·끝 처리), ⑥ 공성 궁병(공격측 엄호·풀기, 수비측 복귀·도착),
  트리거 조건(끄기·배치 중·패주 끄기), pandol 무기 교체 건너뛰기, 공성탑 조건(켬 = 새 배정, 끔 = 원본), 설정 화면(값 표시·체크·숫자·기본값·완료), 모드 옵션 버튼
4 중단 조건: 다시 적용, 21단계 출력이 아님, 원본 스크립트 지문이 다름, 슬롯을 이미 씀, Modules 아래 출력"""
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
import sai_patch as S  # noqa: E402

SRC = sys.argv[1] if len(sys.argv) > 1 else None
sys.argv = sys.argv[:1]          # test_rtc가 가져올 때 인자를 읽지 않게
import test_rtc as TR  # noqa: E402

FAIL = []
MUSKET, XBOW, BOW, SWORD, SPEAR, SHIELD_IT, JAV, BOLTS = 501, 502, 503, 504, 505, 506, 507, 508
ITYPE = {MUSKET: 17, XBOW: 9, BOW: 8, SWORD: 2, SPEAR: 4, SHIELD_IT: 7, JAV: 10, BOLTS: 6}


def check(ok, msg):
    print(('  ok   ' if ok else '  FAIL ') + msg)
    if not ok:
        FAIL.append(msg)


class VM(TR.VM):
    def __init__(self, mod):
        self.M = mod; self.N = mod.N
        self.scripts = {n: mod.sym(r[2]) for n, r in mod.scripts().items() if n in S.NAMES or n == S.BELFRY_ORIG}
        self.reset()

    def reset(self):
        super().reset()
        self.player = 1; self.team = 0; self.body = {}; self.hp = {}
        self.items = {}; self.ammo = {}; self.wield = {}; self.wusage = {}; self.wswitch = {}; self.wlog = []
        self.att = {}; self.dfn = {}; self.adir = {}; self.look = {}; self.troop = {}; self.prof = {}
        self.acts = []; self.tslots = {}; self.leaders = {}; self.allyset = {0, 2}; self.defenders = set(); self.aclass = {}
        self.mtimer = 0; self.eps = {}; self.rand = lambda lo, hi: lo; self.scene_slot = {}; self.props = {}
        self.itype = dict(ITYPE); self.cached = {}

    def text(self, q):
        return dict((S.Q[k], t) for k, t in S.TEXTS)[q]

    def enemies(self, a):
        t = self.teams.get(a, self.team)
        return [e for e in sorted(self.body) if e != a and e not in self.dead and self.enemy(t, self.teams.get(e, self.team))
                and (e != self.player or self.alive)]

    def enemy(self, t1, t2):
        return (t1 in self.allyset) != (t2 in self.allyset)

    def run_ok(self, ops):
        self.params = []
        return self.block(ops, 0, len(ops), {}, [])

    def cond(self, n, a, loc):
        v = lambda k: self.val(a[k], loc)  # noqa: E731
        if n == 'agent_is_non_player':
            return v(0) != self.player
        if n == 'teams_are_enemies':
            return self.enemy(v(0), v(1))
        if n == 'agent_is_ally':
            return self.teams.get(v(0), self.team) in self.allyset
        if n == 'agent_is_defender':
            return v(0) in self.defenders
        if n == 'agent_slot_ge':
            return self.aslot.get((v(0), v(1)), 0) >= v(2)
        return super().cond(n, a, loc)

    def op(self, n, a, loc, params):
        v = lambda k: self.val(a[k], loc)  # noqa: E731
        put = lambda k, x: self.put(a[k], x, loc)  # noqa: E731
        if n in ('agent_is_non_player', 'teams_are_enemies', 'agent_is_ally', 'agent_is_defender', 'agent_slot_ge'):
            return self.cond(n, a, loc)
        if n == 'call_script' and a[0] in self.scripts:
            saved = self.params
            r = self.block(self.scripts[a[0]], 0, len(self.scripts[a[0]]), {}, [v(k) for k in range(1, len(a))])
            self.params = saved
            return r                       # 호출한 스크립트가 실패하면 호출도 실패(엔진과 같게)
        if n in ('create_text_overlay', 'create_game_button_overlay', 'create_check_box_overlay', 'create_mesh_overlay', 'create_number_box_overlay'):
            tx = dict((S.Q[k], t) for k, t in S.TEXTS)
            self.nov += 1; put(0, self.nov); self.ovl[self.nov] = dict(kind=n, text=tx.get(a[1], a[1]))
            return None
        if n == 'agent_ai_get_num_cached_enemies':
            self.cached[v(1)] = self.enemies(v(1)); put(0, len(self.cached[v(1)]))
        elif n == 'agent_ai_get_cached_enemy':
            put(0, self.cached[v(1)][v(2)])
        elif n == 'agent_get_item_slot':
            put(0, self.items.get(v(1), [-1] * 4)[v(2)])
        elif n == 'agent_get_ammo':
            put(0, self.ammo.get(v(1), 0))
        elif n == 'agent_get_wielded_item':
            put(0, self.wield.get((v(1), v(2) if len(a) > 2 else 0), -1))
        elif n == 'team_get_weapon_usage_order':
            put(0, self.wusage.get((v(1), v(2)), 0))
        elif n == 'agent_ai_set_can_weapon_switch':
            self.wswitch[v(0)] = v(1); self.wlog.append(('switch', v(0), v(1)))
        elif n == 'agent_set_wielded_item':
            self.wield[(v(0), 0)] = v(1); self.wlog.append(('wield', v(0), v(1)))
        elif n == 'agent_get_attack_action':
            put(0, self.att.get(v(1), 0))
        elif n == 'agent_get_defend_action':
            put(0, self.dfn.get(v(1), 0))
        elif n == 'agent_ai_get_look_target':
            put(0, self.look.get(v(1), -1))
        elif n == 'agent_get_troop_id':
            put(0, self.troop.get(v(1), 'trp_player' if v(1) == self.player else 'trp_t'))
        elif n == 'store_proficiency_level':
            put(0, self.prof.get((v(1), v(2)), 0))
        elif n == 'store_random_in_range':
            put(0, self.rand(v(1), v(2)))
        elif n == 'agent_get_action_dir':
            put(0, self.adir.get(v(1), -1))
        elif n in ('agent_set_defend_action', 'agent_set_attack_action'):
            self.acts.append((n.split('_')[2], v(0), v(1), v(2) if len(a) > 2 else None))
        elif n == 'agent_kick':
            self.acts.append(('kick', v(0)))
        elif n == 'val_mod':
            put(0, v(0) % v(1))
        elif n == 'team_get_slot':
            put(0, self.tslots.get((v(1), v(2)), 0))
        elif n == 'team_set_slot':
            self.tslots[(v(0), v(1))] = v(2)
        elif n == 'team_get_leader':
            put(0, self.leaders.get(v(1), -1))
        elif n == 'store_agent_hit_points':
            put(0, self.hp.get(v(1), 100))
        elif n == 'agent_get_class':
            put(0, self.aclass.get(v(1), 0))
        elif n == 'store_mission_timer_a':
            put(0, self.mtimer)
        elif n == 'store_current_scene':
            put(0, 7)
        elif n == 'scene_get_slot':
            put(0, self.scene_slot.get(v(2), 0))
        elif n == 'prop_instance_get_position':
            self.pos[int(v(0))] = self.props.get(v(1), TR.Pos()).copy()
        elif n == 'position_transform_position_to_parent':
            b, lp = self.P(v(1)), self.P(v(2)); q = b.copy()
            q.o = [b.o[k] + sum(b.axis(j)[k] * lp.o[j] for j in range(3)) for k in range(3)]; self.pos[int(v(0))] = q
        elif n == 'entry_point_get_position':
            self.pos[int(v(0))] = self.eps[v(1)].copy()
        elif n == 'position_set_z_to_ground_level':
            self.P(v(0)).o[2] = 0.0
        elif n == 'team_give_order':
            self.orders.append(('order', v(0), v(1), v(2)))
        elif n == 'team_get_movement_order':
            put(0, self.morder.get((v(1), v(2)), 0))
        else:
            return super().op(n, a, loc, params)
        return None


def agent(vm, i, team, x, y, z=0.0, items=(), wield=-1, shield=-1, ammo=0, horse=False, div=0, troop=None, hp=100):
    p = TR.Pos(); p.o = [float(x), float(y), float(z)]
    vm.body[i] = p; vm.teams[i] = team; vm.div[i] = div; vm.hp[i] = hp
    vm.items[i] = list(items) + [-1] * (4 - len(items)); vm.ammo[i] = ammo
    vm.wield[(i, 0)] = wield; vm.wield[(i, 1)] = shield
    vm.aslot[(i, 46)] = -1         # 출전 트리거가 정하는 대형 재배정 값(없음)
    if horse:
        vm.horses[i] = 900 + i
    if troop:
        vm.troop[i] = troop


def mst_triggers(mod, m):
    return [(h, mod.sym(bl[0]), mod.sym(bl[1])) for h, bl in mod.mission_triggers(m)]


# ------------------------------------------------------------------ 1 범위
def scope(out):
    print('1 범위')
    changed = sorted(f for f in os.listdir(out) if f.endswith('.txt') and open(os.path.join(out, f), 'rb').read() != open(os.path.join(SRC, f), 'rb').read())
    check(changed == ['mission_templates.txt', 'presentations.txt', 'quick_strings.txt', 'scripts.txt', 'variables.txt'], f'바뀐 파일 {changed}')
    N0, N = load_names(SRC), load_names(out)
    check(N['var'][:len(N0['var'])] == N0['var'] and len(N['var']) == S.BASE + len(S.VARS) and N['var'][S.BASE:] == S.VARS
          and all(x.startswith('sai_gap_') for x in N['var'][len(N0['var']):S.BASE]), f'변수 {len(N0["var"])} → {len(N["var"])}, base {S.BASE}부터 VARS')
    check(N['script'][:len(N0['script'])] == N0['script'] and N['script'][len(N0['script']):] == S.NAMES, '스크립트는 끝에만')
    check(N['qstr'][:len(N0['qstr'])] == N0['qstr'] and N['prsnt'][:len(N0['prsnt'])] == N0['prsnt'] and N['prsnt'][-1] == S.SET, '빠른 문자열·화면은 끝에만')
    for k in ('mst', 'trp', 'itm', 'menu', 'str', 'pt'):
        check(N[k] == N0[k], f'{k} 목록 그대로')
    L0, L1 = read_lines(os.path.join(SRC, 'scripts.txt')), read_lines(os.path.join(out, 'scripts.txt'))
    while L0 and not L0[-1].strip():
        L0 = L0[:-1]
    check(L1[:1] == L0[:1] and L1[2:len(L0)] == L0[2:], '기존 스크립트 줄 그대로(개수 줄만)')
    mod0, mod = H.Module(SRC, N0), H.Module(out, N)
    guarded, exch, belfry = [], [], []
    for m in N['mst']:
        try:
            t0 = mst_triggers(mod0, m)
        except Exception:
            continue
        t1 = mst_triggers(mod, m)
        add = len(S.agent_triggers(m)) + (m in S.MORALE_MST) + (m in S.SIEGE_MST)
        if len(t1) != len(t0) + add:
            check(False, f'{m}: 트리거 {len(t0)} → {len(t1)}(+{add}이어야)')
            continue
        for k, (a, b) in enumerate(zip(t0, t1)):
            if a == b:
                continue
            if a[1] == S.SHOOTER_COND and a[2] == S.SHOOTER_CONS and b[1] == S.SHOOTER_COND + S.SHOOTER_GUARD and b[2] == a[2]:
                guarded.append(m)
            elif a[1] == S.EXCH_COND and b[1] == a[1] and len(b[2]) == len(a[2]) + len(S.exch_skip(':lX')):
                j = a[2].index(S.EXCH_AT) + 1; loc = b[2][j].split()[1]
                ok = b[2][:j] == a[2][:j] and b[2][j + len(S.exch_skip(loc)):] == a[2][j:] and b[2][j:j + len(S.exch_skip(loc))] == S.exch_skip(loc)
                ok = ok and not any(loc in s.split() for s in a[1] + a[2])
                exch.append(m) if ok else check(False, f'{m} 무기 교체 끼움 {loc}')
            elif m == S.TOWER_MST and a[1] == [f'call_script {S.BELFRY_ORIG}'] and b[1] == S.BELFRY_COND and b[2] == a[2] == []:
                belfry.append(m)
            else:
                check(False, f'{m} 트리거 {k}이 바뀌었다')
        tail = t1[len(t0):]
        exp = S.agent_triggers(m) + ([S.MORALE_TRIGGER] if m in S.MORALE_MST else []) + ([S.SARCH_TRIGGER] if m in S.SIEGE_MST else [])
        check([(list(h), c, s) for h, c, s in tail] == [(list(h), c, s) for h, c, s in exp], f'{m}: 끝에 트리거 {len(exp)}개')
    check(sorted(guarded) == sorted(['mst_lead_charge', 'mst_village_attack_bandits', 'mst_village_raid', 'mst_besiege_inner_battle_town_center',
                                     'mst_castle_attack_walls_defenders_sally']), f'pandol 사격 AI 조건 {guarded}')
    check(len(exch) == 7, f'무기 교체 건너뛰기 {len(exch)}곳')
    check(belfry == [S.TOWER_MST], f'공성탑 조건 {belfry}')
    keep_c = [f'eq {S.OFF["keep"]} 0', *S.READY]
    has_keep = {m: any(c == keep_c for h, c, s in mst_triggers(mod, m)) for m in S.TARGETS}
    check(all(has_keep[m] != (m in S.SIEGE_MST) for m in S.TARGETS), f'④ 거리 유지는 성벽 공격(사다리·공성탑)에만 빠짐 {has_keep}')
    # 모드 옵션 화면
    L0p, L1p = pf.raw_lines(os.path.join(SRC, 'presentations.txt')), pf.raw_lines(os.path.join(out, 'presentations.txt'))
    i0 = next(k for k, x in enumerate(L0p) if x.split()[:1] == [S.MODOPT]); i1 = next(k for k, x in enumerate(L1p) if x.split()[:1] == [S.MODOPT])
    diff = [k for k in range(len(L0p)) if L0p[k] != L1p[k]]
    check(i0 == i1 and all(k == 1 or i0 < k <= i0 + int(L0p[i0].split()[3]) for k in diff) and len(diff) == 3, f'화면 파일: 개수 줄과 모드 옵션 두 줄만 바뀜 {diff[:5]}')
    return mod, N


# ------------------------------------------------------------------ 3 해석기
def run_vm(mod, out):
    print('3 해석기 실행')
    vm = VM(mod)
    g = vm.g
    # 시작 값
    vm.run_script('sai_start')
    check((g['sai_lock_cm'], g['sai_keep_cm'], g['sai_block_pct'], g['sai_pteam']) == (400, 800, 100, 0), f'기본 시작 값 {g["sai_lock_cm"], g["sai_keep_cm"], g["sai_block_pct"], g["sai_pteam"]}')
    vm.reset(); g = vm.g
    g.update(sai_n_lock=4, sai_n_keep=-3, sai_n_block=-100); vm.run_script('sai_start')
    check((g['sai_lock_cm'], g['sai_keep_cm'], g['sai_block_pct']) == (800, 1000, 0), f'수치 설정: 근접 8 m, 유지 5 m → 근접 + 2 m, 보정 0% {g["sai_lock_cm"], g["sai_keep_cm"], g["sai_block_pct"]}')
    vm.reset(); g = vm.g
    g.update(sai_n_lock=50, sai_n_keep=50, sai_n_block=500); vm.run_script('sai_start')
    check((g['sai_lock_cm'], g['sai_keep_cm'], g['sai_block_pct']) == (1000, 2000, 200), '수치 설정 상한')
    vm.player = -1; vm.reset(); vm.player = -1; vm.run_script('sai_start')
    check(vm.g['sai_pteam'] == -1, '플레이어가 없으면 플레이어 팀 -1')

    def fresh():
        vm.reset(); vm.g.update(sai_lock_cm=400, sai_keep_cm=800, sai_block_pct=100, sai_pteam=0)
        agent(vm, 1, 0, -50, -50)          # 플레이어(멀리)
        return vm.g

    # ① 무기 고정
    g = fresh()
    agent(vm, 10, 0, 0, 0, items=[MUSKET, SWORD], wield=SWORD, ammo=10)
    agent(vm, 20, 1, 0, 20, items=[SWORD], wield=SWORD)
    vm.run_script('sai_lock_tick')
    check(vm.wlog == [('switch', 10, 1), ('wield', 10, MUSKET), ('switch', 10, 0)] and vm.aslot.get((10, S.SL_LOCK)) == 1, f'① 적 20 m: 총을 다시 들고 잠금 {vm.wlog}')
    vm.wlog.clear(); vm.run_script('sai_lock_tick')
    check(vm.wlog == [('switch', 10, 0)], f'① 이미 총을 들었으면 잠금만 {vm.wlog}')
    vm.wlog.clear(); vm.wield[(10, 0)] = SWORD; vm.body[20].o = [0, 5, 0]; vm.run_script('sai_lock_tick')
    check(vm.wlog == [('switch', 10, 0)], f'① 적 5 m(근접 + 2 m 안): 다시 들지 않고 잠금만 {vm.wlog}')
    vm.wlog.clear(); vm.body[20].o = [0, 3, 0]; vm.run_script('sai_lock_tick')
    check(vm.wlog == [('switch', 10, 1)] and vm.aslot.get((10, S.SL_LOCK)) == 0, f'① 적 3 m: 풂 {vm.wlog}')
    vm.wlog.clear(); vm.run_script('sai_lock_tick')
    check(vm.wlog == [], '① 풀린 뒤 다시 부르지 않음')
    vm.body[20].o = [0, 20, 0]; vm.run_script('sai_lock_tick'); vm.wlog.clear(); vm.ammo[10] = 0; vm.run_script('sai_lock_tick')
    check(vm.wlog == [('switch', 10, 1)], f'① 탄이 떨어지면 풂 {vm.wlog}')
    vm.ammo[10] = 5; vm.run_script('sai_lock_tick'); vm.wlog.clear(); vm.wusage[(0, 0)] = 2; vm.run_script('sai_lock_tick')
    check(vm.wlog == [('switch', 10, 1)], f'① 대형 무기 명령이 근접이면 풂 {vm.wlog}')
    vm.wusage.clear(); vm.wlog.clear(); vm.dead.add(20); vm.run_script('sai_lock_tick')
    check(vm.wlog[-1] == ('switch', 10, 0), '① 적이 없으면 잠금')
    g = fresh(); agent(vm, 11, 0, 0, 0, items=[SWORD, JAV], wield=SWORD, ammo=3); agent(vm, 20, 1, 0, 20, wield=SWORD); vm.run_script('sai_lock_tick')
    check(vm.wlog == [], '① 투척 무기만 있는 병사는 건드리지 않음')
    g = fresh(); agent(vm, 1, 0, 0, 0, items=[BOW], wield=SWORD, ammo=9); agent(vm, 20, 1, 0, 20, wield=SWORD); vm.run_script('sai_lock_tick')
    check(vm.wlog == [], '① 플레이어는 건드리지 않음')

    # ④ 거리 유지
    g = fresh(); vm.mult = 100
    agent(vm, 10, 0, 0, 0, items=[BOW, SWORD], wield=BOW, ammo=10)
    agent(vm, 20, 1, 0, 6, wield=SWORD)
    vm.time = 1000; vm.run_script('sai_keep_tick')
    dst = vm.scripted.get(10)
    check(dst is not None and abs(dst[0][0]) < 0.01 and abs(dst[0][1] + 4.0) < 0.05 and dst[1] == 'attack' and vm.aslot[(10, S.SL_KEEP)] == 1000 + S.KEEP_MS,
          f'④ 칼 든 적 6 m: 반대쪽 4 m로 물러남 {dst}')
    vm.time = 2000; vm.run_script('sai_keep_tick')
    check(10 in vm.scripted and vm.cleared == [], '④ 물러나는 동안 그대로')
    vm.time = 3000; vm.run_script('sai_keep_tick')
    check(10 not in vm.scripted and vm.cleared == [10] and vm.aslot[(10, S.SL_KEEP)] == 0, '④ 2초 뒤 풂')
    for desc, setup in [('적이 원거리 무기', lambda: vm.wield.__setitem__((20, 0), MUSKET)), ('적 3 m(근접 거리 안)', lambda: vm.body[20].o.__setitem__(1, 3.0)),
                        ('적 9 m(유지 거리 밖)', lambda: vm.body[20].o.__setitem__(1, 9.0)), ('말 탄 병사', lambda: vm.horses.__setitem__(10, 910)),
                        ('전장 지휘가 붙잡음', lambda: vm.aslot.__setitem__((10, S.S_RTC_HOLD), 1)), ('제자리 정지 명령', lambda: vm.morder.__setitem__((0, 0), 11)),
                        ('도주 중', lambda: vm.aslot.__setitem__((10, S.S_ROUT), 1)), ('공성탑 미는 병사', lambda: vm.aslot.__setitem__((10, S.S_BX), -600)),
                        ('근접 무기를 듦', lambda: vm.wield.__setitem__((10, 0), SWORD)), ('탄 없음', lambda: vm.ammo.__setitem__(10, 0))]:
        g = fresh(); vm.mult = 100
        agent(vm, 10, 0, 0, 0, items=[BOW, SWORD], wield=BOW, ammo=10); agent(vm, 20, 1, 0, 6, wield=SWORD)
        setup(); vm.run_script('sai_keep_tick')
        check(10 not in vm.scripted, f'④ {desc}: 물러나지 않음')
    # 높낮이: 성벽 위(3 m 위) 적은 보지 않고, 1 m 차이면 물러나되 물러날 자리는 병사 자신의 높이
    g = fresh(); vm.mult = 100
    agent(vm, 10, 0, 0, 0, items=[BOW, SWORD], wield=BOW, ammo=10); agent(vm, 20, 1, 0, 5, z=3.0, wield=SWORD); vm.run_script('sai_keep_tick')
    check(10 not in vm.scripted, '④ 적이 3 m 위(성벽 위): 물러나지 않음')
    g = fresh(); vm.mult = 100
    agent(vm, 10, 0, 0, 0, z=2.0, items=[BOW, SWORD], wield=BOW, ammo=10); agent(vm, 20, 1, 0, 6, z=3.0, wield=SWORD); vm.run_script('sai_keep_tick')
    dst = vm.scripted.get(10)
    check(dst is not None and abs(dst[0][2] - 2.0) < 0.01, f'④ 적이 1 m 위: 물러나고 자리 높이는 병사 높이(2 m) {dst}')
    # 물러나는 2초 안에 전장 지휘가 그 대형을 붙잡으면 만료 때 줄 자리 목적지를 지우지 않는다
    g = fresh(); vm.mult = 100
    agent(vm, 10, 0, 0, 0, items=[BOW, SWORD], wield=BOW, ammo=10)
    vm.aslot[(10, S.SL_KEEP)] = 3000; vm.aslot[(10, S.S_RTC_HOLD)] = 2; vm.scripted[10] = ((7.0, 7.0, 0.0), 'attack', 1)
    vm.time = 3000; vm.run_script('sai_keep_tick')
    check(10 in vm.scripted and vm.cleared == [] and vm.aslot[(10, S.SL_KEEP)] == 0, f'④ 만료: 전장 지휘가 붙잡은 병사의 목적지는 지우지 않음 {vm.cleared}')

    # ⑤ 일제·교대 사격
    g = fresh(); vm.mult = 100
    for k in range(5):
        agent(vm, 30 + k, 1, k, 0, items=[MUSKET], wield=MUSKET, ammo=10, div=1)
    agent(vm, 40, 1, 0, 3, items=[SWORD], wield=SWORD, div=1)
    for k in range(5):
        agent(vm, 50 + k, 0, k, 9, items=[MUSKET], wield=MUSKET, ammo=10, div=1)    # 플레이어 팀
    vm.time = 1000; vm.run_script('sai_volley_tick')
    fire = [o for o in vm.orders if o[0] == 'order']
    check(fire == [('order', 1, 1, S.O_FIRE)] and vm.tslots[(1, S.TS['vst'] + 1)] == 1, f'⑤ AI 총 대형 처음: 발사(플레이어 팀은 그대로) {fire}')
    vm.orders.clear(); vm.time = 2000; vm.run_script('sai_volley_tick')
    check(vm.orders == [], '⑤ 발사 2.5초 안에는 그대로')
    vm.time = 1000 + S.VOL_FIRE; vm.run_script('sai_volley_tick')
    check(vm.orders == [('order', 1, 1, S.O_HOLDFIRE)], f'⑤ 2.5초 뒤 사격 중지 {vm.orders}')
    for k in range(3):
        vm.att[30 + k] = 5
    vm.orders.clear(); vm.time = 4000; vm.run_script('sai_volley_tick')
    check(vm.orders == [] and all(30 + k in vm.scripted for k in range(3)) and 33 not in vm.scripted, f'⑤ 2/5 장전: 기다림, 장전 중 3명 뒤로 {sorted(vm.scripted)}')
    d = vm.scripted.get(30)
    check(d is not None and abs(d[0][1] + S.ROT_BACK / 100) < 0.01, f'⑤ 교대: 1.5 m 뒤 {d}')
    vm.att[30] = 0; vm.att[31] = 0; vm.run_script('sai_volley_tick')
    check(vm.orders == [('order', 1, 1, S.O_FIRE)] and 30 not in vm.scripted and 32 in vm.scripted, f'⑤ 4/5(80%) 장전: 발사, 장전 끝난 병사는 대형 자리로 {vm.orders}')
    vm.orders.clear(); vm.time = 20000; vm.att[32] = 0
    vm.run_script('sai_volley_tick')
    check(vm.orders == [('order', 1, 1, S.O_HOLDFIRE)] and vm.tslots[(1, S.TS['vst'] + 1)] == 2, f'⑤ 발사 끝: 다시 중지 {vm.orders}')
    vm.dead.update({31, 32, 33, 34}); vm.orders.clear(); vm.run_script('sai_volley_tick')
    check(vm.orders == [('order', 1, 1, S.O_FIRE)] and vm.tslots[(1, S.TS['vst'] + 1)] == 0, f'⑤ 총병이 줄어 조건 밖: 중지였던 대형을 발사로 되돌림 {vm.orders}')
    g = fresh()
    for k in range(4):
        agent(vm, 30 + k, 1, k, 0, items=[BOW], wield=BOW, ammo=10, div=1)
    vm.run_script('sai_volley_tick')
    check(vm.orders == [], '⑤ 활 대형은 하지 않음(총과 쇠뇌만)')
    g = fresh()
    for k in range(4):
        agent(vm, 30 + k, 1, k, 0, items=[XBOW], wield=XBOW, ammo=10, div=2)
    for k in range(5):
        agent(vm, 40 + k, 1, k, 2, items=[SWORD], wield=SWORD, div=2)
    vm.run_script('sai_volley_tick')
    check(vm.orders == [], '⑤ 총·쇠뇌가 절반이 안 되는 대형은 하지 않음')
    g = fresh(); agent(vm, 30, 1, 0, 0, items=[XBOW], wield=XBOW, ammo=5, div=3); vm.aslot[(30, S.SL_ROT)] = 99999; vm.scripted[30] = ((0, 0, 0), 'attack', 1)
    vm.wield[(30, 0)] = SWORD; vm.att[30] = 5; vm.run_script('sai_volley_tick')
    check(30 not in vm.scripted and vm.aslot[(30, S.SL_ROT)] == 0, '⑤ 물러난 병사가 근접 무기로 바꾸면 풀어 줌')
    g = fresh(); vm.mult = 100
    agent(vm, 30, 1, 0, 0, items=[XBOW], wield=XBOW, ammo=5, div=3)
    vm.aslot[(30, S.SL_ROT)] = 100; vm.aslot[(30, S.S_RTC_HOLD)] = 4; vm.scripted[30] = ((7.0, 7.0, 0.0), 'attack', 1)
    vm.time = 1000; vm.run_script('sai_volley_tick')
    check(30 in vm.scripted and vm.cleared == [] and vm.aslot[(30, S.SL_ROT)] == 0, f'⑤ 만료: 붙잡힌 병사의 목적지는 지우지 않음 {vm.cleared}')

    # ⑦ 창벽·방패벽
    g = fresh(); vm.mult = 100; vm.time = 1000
    for k in range(6):
        agent(vm, 60 + k, 1, k, 0, items=[SPEAR], wield=SPEAR, div=0)
    agent(vm, 70, 0, 2, 25, items=[SWORD], wield=SWORD, horse=True)          # 적 기병 25 m
    vm.morder[(1, 0)] = 2
    vm.run_script('sai_wall_tick')
    ords = [o for o in vm.orders if o[0] == 'order']
    check(ords == [('order', 1, 0, S.O_HOLD), ('order', 1, 0, S.O_CLOSER)] and vm.tslots[(1, S.TS['wst'])] == 1 and vm.tslots[(1, S.TS['wprev'])] == 2,
          f'⑦ 창 대형에 기병 25 m: 고수 + 밀집, 원래 돌격 기억 {ords}')
    pos = [o for o in vm.orders if o[0] == 'pos']
    check(pos and abs(pos[0][3][0] - 2.5) < 0.01 and abs(pos[0][3][1]) < 0.01, f'⑦ 고수 자리는 대형 가운데 {pos}')
    vm.orders.clear(); vm.body[70].o = [2, 8, 0]; vm.time = 2000; vm.run_script('sai_wall_tick')
    braced = [x for x in vm.acts if x[0] == 'attack']
    check(len(braced) == 6 and all(x[2:] == (0, 1) for x in braced) and vm.orders == [], f'⑦ 기병 8 m: 창병 찌르기 준비 {braced[:2]}')
    vm.acts.clear(); vm.body[70].o = [2, 2, 0]; vm.run_script('sai_wall_tick')
    check([x[2:] for x in vm.acts if x[1] == 62] == [(0, 0)], f'⑦ 기병 2.5 m 안: 찌름 {vm.acts[:3]}')
    vm.acts.clear(); vm.body[70].o = [2, 60, 0]; vm.time = 3000; vm.run_script('sai_wall_tick')
    check(vm.orders == [] and any(x[2:] == (-2, 0) for x in vm.acts), f'⑦ 기병이 40 m 밖: 준비 풂, 아직 벽 유지 {vm.acts[:2]}')
    vm.time = 3000 + S.WALL_HOLD + 1500; vm.run_script('sai_wall_tick')
    check(vm.orders == [('order', 1, 0, S.O_SPREAD), ('order', 1, 0, 2)] and vm.tslots[(1, S.TS['wst'])] == 0, f'⑦ 3초 지나면 산개 + 원래 돌격 {vm.orders}')
    g = fresh(); vm.mult = 100; vm.time = 1000
    for k in range(6):
        agent(vm, 60 + k, 0, k, 0, items=[SPEAR], wield=SPEAR, div=0)
    agent(vm, 70, 1, 2, 25, items=[SWORD], wield=SWORD, horse=True)
    vm.run_script('sai_wall_tick')
    check(vm.orders == [], '⑦ 플레이어 팀 대형은 하지 않음')
    g = fresh(); vm.mult = 100; vm.time = 1000
    for k in range(6):
        agent(vm, 60 + k, 1, k, 0, items=[SWORD, SHIELD_IT], wield=SWORD, shield=SHIELD_IT, div=0)
    for k in range(3):
        agent(vm, 80 + k, 0, k, 50, items=[BOW], wield=BOW, ammo=10)
    vm.run_script('sai_wall_tick')
    check(vm.orders == [('order', 1, 0, S.O_CLOSER)] and vm.tslots[(1, S.TS['wst'])] == 2, f'⑦ 방패 대형, 활 3명 50 m: 밀집 {vm.orders}')
    vm.acts.clear(); vm.orders.clear(); vm.time = 2000; vm.run_script('sai_wall_tick')
    check(len([x for x in vm.acts if x[0] == 'defend' and x[2] == 3]) == 6, '⑦ 방패병 막기 자세')
    agent(vm, 90, 0, 0, 5, items=[SWORD], wield=SWORD)
    vm.time = 3000; vm.run_script('sai_wall_tick'); vm.time = 3000 + S.WALL_HOLD + 1000; vm.run_script('sai_wall_tick')
    check(vm.orders == [('order', 1, 0, S.O_SPREAD)] and vm.tslots[(1, S.TS['wst'])] == 0, f'⑦ 근접전이 되면 3초 뒤 산개 {vm.orders}')
    g = fresh(); vm.mult = 100
    for k in range(6):
        agent(vm, 60 + k, 1, k, 0, items=[SPEAR], wield=SPEAR, div=0, horse=k < 3)
    agent(vm, 70, 0, 2, 25, wield=SWORD, horse=True); vm.run_script('sai_wall_tick')
    check(vm.orders == [], '⑦ 말 탄 사람이 절반이면 보병 대형이 아님')

    # ⑧ 근접
    g = fresh()
    agent(vm, 10, 0, 0, 0, items=[SWORD], wield=SWORD, troop='trp_a'); agent(vm, 20, 1, 0, 2, items=[SWORD], wield=SWORD)
    vm.prof[('trp_a', 0)] = 200; vm.att[20] = 1; vm.look[20] = 10; vm.adir[20] = 2; vm.rand = lambda lo, hi: 59; vm.time = 1000
    vm.run_script('sai_melee_tick')
    check(vm.acts == [('defend', 10, 2, S.BLK_MS)] and vm.aslot[(10, S.SL_BLK)] == 1000 + S.BLK_CD, f'⑧ 숙련 200: 60% 안이면 그 방향 막기 {vm.acts}')
    vm.acts.clear(); vm.run_script('sai_melee_tick')
    check(vm.acts == [], '⑧ 막기 대기 동안 다시 막지 않음')
    vm.time = 2000; vm.rand = lambda lo, hi: 60; vm.run_script('sai_melee_tick')
    check(vm.acts == [], '⑧ 확률 밖이면 막지 않음')
    vm.wield[(10, 1)] = SHIELD_IT; vm.run_script('sai_melee_tick')
    check(vm.acts == [('defend', 10, 2, S.BLK_MS)], '⑧ 방패가 있으면 +15%')
    vm.acts.clear(); vm.time = 3000; vm.wield[(10, 1)] = -1; vm.g['sai_block_pct'] = 50; vm.rand = lambda lo, hi: 30; vm.run_script('sai_melee_tick')
    check(vm.acts == [], '⑧ 보정 50%면 30%를 넘는 값은 막지 않음')
    vm.g['sai_block_pct'] = 100; vm.look[20] = 99; vm.rand = lambda lo, hi: 0; vm.run_script('sai_melee_tick')
    check(vm.acts == [], '⑧ 적이 자신을 노리지 않으면 막지 않음')
    vm.att[20] = 0; vm.att[10] = 1; vm.dfn[20] = 1; vm.adir[10] = 3; vm.rand = lambda lo, hi: lo; vm.run_script('sai_melee_tick')
    check(vm.acts[:1] == [('attack', 10, 0, 1)] and vm.aslot[(10, S.SL_FEINT)] == 3000 + S.FEINT_CD, f'⑧ 준비 중 적이 막음: 방향 바꾸기 {vm.acts}')
    g = fresh(); agent(vm, 10, 0, 0, 0, items=[SWORD], wield=SWORD); agent(vm, 20, 1, 0, 1.2, items=[SWORD, SHIELD_IT], wield=SWORD, shield=SHIELD_IT)
    vm.rand = lambda lo, hi: 0; vm.time = 5000; vm.run_script('sai_melee_tick')
    check(vm.acts == [('kick', 10)] and vm.aslot[(10, S.SL_KICK)] == 5000 + S.KICK_CD, f'⑧ 1.2 m 방패 든 적: 발차기 {vm.acts}')
    vm.acts.clear(); vm.time = 6000; vm.run_script('sai_melee_tick')
    check(vm.acts == [], '⑧ 발차기 대기')
    vm.time = 20000; vm.horses[10] = 910; vm.run_script('sai_melee_tick')
    check(vm.acts == [], '⑧ 말 탄 병사는 발차기 안 함')
    g = fresh(); agent(vm, 10, 0, 0, 0, items=[BOW], wield=BOW, ammo=3); agent(vm, 20, 1, 0, 1, wield=SWORD); vm.att[20] = 1; vm.look[20] = 10; vm.adir[20] = 1
    vm.rand = lambda lo, hi: 0; vm.run_script('sai_melee_tick')
    check(vm.acts == [], '⑧ 원거리 무기를 든 병사는 하지 않음')

    # ③ 사기
    g = fresh(); vm.mult = 100
    agent(vm, 1, 0, 0, 0)
    for k in range(3):
        agent(vm, 10 + k, 0, k, 0)
    for k in range(6):
        agent(vm, 30 + k, 1, k, 40)
    agent(vm, 36, 1, 0, 40); vm.aslot[(36, S.S_ROUT)] = 1                # 도주 중: 수에 넣지 않음
    agent(vm, 15, 0, 1, 1, troop='trp_rtc_decoy')
    vm.leaders = {0: 1, 1: 30}
    for k in [10, 11, 12, 15, 30, 31, 32, 33, 34, 35, 36]:
        vm.aslot[(k, S.S_COURAGE)] = 5000
    vm.run_script('sai_morale_tick')
    # 아군 = 플레이어 + 3 + 대역 = 5, 적 = 6 → 아군 45%, 적 55%
    c = {k: vm.aslot[(k, S.S_COURAGE)] for k in [10, 12, 15, 30, 31, 36]}
    check(c[10] == 5000 + (45 - 50) * S.MORALE_K + S.MORALE_LEAD and c[12] == 5000 + (45 - 50) * S.MORALE_K + S.MORALE_LEAD, f'③ 아군 45% + 지휘관(플레이어) 20 m 안 {c}')
    check(c[31] == 5000 + 5 * S.MORALE_K + S.MORALE_LEAD and c[30] == 5000 + 5 * S.MORALE_K and c[36] == 5000 + 5 * S.MORALE_K + S.MORALE_LEAD,
          f'③ 적 55%, 지휘관 자신은 보너스 없음, 도주 중인 병사도 받음 {c}')
    check(c[15] == 5000 and (1, S.S_COURAGE) not in vm.aslot, '③ 대역·플레이어는 바꾸지 않음')
    vm.aslot[(10, S.S_COURAGE)] = 19990; vm.run_script('sai_morale_tick')
    check(vm.aslot[(10, S.S_COURAGE)] == 20000, '③ 용기 상한 20000')

    # ② 공성탑
    g = fresh(); vm.mult = 100
    g.update(attacker_team=1, attacker_team_2=3, belfry_positioned=0, last_belfry_object_pos=12)
    vm.scene_slot[10] = 77; tower = TR.Pos(); tower.o = [0.0, 0.0, 0.0]; vm.props[77] = tower
    for k in range(4):
        agent(vm, 100 + k, 1, k, -20, items=[SWORD, SHIELD_IT], wield=SWORD, shield=SHIELD_IT, div=0)
    for k in range(4):
        agent(vm, 110 + k, 1, k, -22, items=[SWORD], wield=SWORD, div=0)
    for k in range(3):
        agent(vm, 120 + k, 1, k, -24, items=[BOW], wield=BOW, ammo=0, div=1); vm.aclass[120 + k] = 1     # 궁병 병과
    agent(vm, 130, 1, 0, -25, items=[SWORD, SHIELD_IT], wield=SWORD, div=0, horse=True)
    vm.mtimer = 1
    ok = vm.run_ok(vm.scripts['cf_sai_belfry'])
    pos = {k: (vm.aslot.get((k, S.S_BX), 0), vm.aslot.get((k, S.S_BY), 0)) for k in vm.body}
    taken = sorted(k for k, p in pos.items() if p != (0, 0))
    check(not ok and g['belfry_num_slots_positioned'] == 8 and taken == [100, 101, 102, 103, 110, 111, 112, 113],
          f'② 자리 8개: 방패 4명 먼저, 그다음 보병 대형, 말 탄 병사·궁병 제외 {taken}')
    check(sorted(pos[k] for k in taken) == sorted(S.TOWER_SLOTS), '② 자리는 좌우 4개씩')
    vm.run_ok(vm.scripts['cf_sai_belfry'])
    check(len(vm.scripted) == 8 and all(d[1] == 'attack' for d in vm.scripted.values()), f'② 둘째 프레임: 자리 8명에게 지정 목적지 {len(vm.scripted)}')
    vm.hp[100] = 20; vm.dead.add(110); vm.run_ok(vm.scripts['cf_sai_belfry'])
    check(vm.aslot[(100, S.S_BX)] == 0 and vm.aslot[(100, S.SL_TOWER)] == 1 and 100 in vm.cleared and g['belfry_num_slots_positioned'] == 6,
          f'② 체력 20% 병사는 빼고(다시 넣지 않음), 죽은 병사 자리와 함께 빈 자리 2 {g["belfry_num_slots_positioned"]}')
    vm.mtimer = 11; vm.run_ok(vm.scripts['cf_sai_belfry'])
    newly = sorted(k for k in (120, 121, 122) if vm.aslot.get((k, S.S_BX), 0))
    check(newly == [120, 121] and vm.aslot.get((100, S.S_BX), 0) == 0, f'② 10초 뒤: 탄 떨어진 궁병이 빈 자리 2개 {newly}')
    g['belfry_positioned'] = 3; vm.orders.clear(); vm.cleared.clear()
    ok = vm.run_ok(vm.scripts['cf_sai_belfry'])
    check(ok and vm.orders == [('order', 1, 9, 2)] and len(vm.cleared) == len(vm.body), f'② 탑이 닿으면 모두 풀고 공격측 돌격, 성공 {vm.orders}')
    g['last_belfry_object_pos'] = 10
    check(not vm.run_ok(vm.scripts['cf_sai_belfry']), '② 공성탑이 없는 장면은 실패')

    # 공성탑 트리거 조건: 켜면 새 배정, 끄면 원본
    g = fresh(); g.update(attacker_team=1, attacker_team_2=3, belfry_positioned=3, last_belfry_object_pos=12)
    calls = []
    real = vm.scripts.copy()
    vm.scripts = {k: v for k, v in real.items() if k not in ('cf_sai_belfry', S.BELFRY_ORIG)}
    vm.calls.clear(); vm.run_ok(mst_belfry_cond(mod))
    calls = [c[0] for c in vm.calls]
    check(calls == ['cf_sai_belfry'], f'② 켬: 새 배정만 부름 {calls}')
    vm.calls.clear(); g[S.OFF['tower']] = 1; vm.run_ok(mst_belfry_cond(mod))
    check([c[0] for c in vm.calls] == [S.BELFRY_ORIG], f'② 끔: 원본 배정 {vm.calls}')
    vm.scripts = real
    g[S.OFF['tower']] = 0; g['belfry_positioned'] = 3
    check(vm.run_ok(mst_belfry_cond(mod)), '② 켬: 새 배정이 성공하면 트리거 조건 성공')
    g['belfry_positioned'] = 0
    check(not vm.run_ok(mst_belfry_cond(mod)), '② 켬: 새 배정이 실패하면 조건 실패(원본으로 넘어가지 않음)')
    g[S.OFF['tower']] = 1; g['belfry_positioned'] = 3
    check(vm.run_ok(mst_belfry_cond(mod)), '② 끔: 원본이 성공하면 조건 성공')

    # ⑥ 공성 궁병
    g = fresh(); vm.mult = 100
    agent(vm, 1, 1, -80, -80)                          # 플레이어(공격측 팀 1과 다른 팀 3이 AI 공격측)
    vm.teams[1] = 1; vm.allyset = {1, 3}
    for k in range(4):
        agent(vm, 200 + k, 3, k, 0, items=[BOW], wield=BOW, ammo=10)     # AI 공격측 궁병
    for k in range(4):
        agent(vm, 210 + k, 0, k, 30, z=6.0, items=[SWORD], wield=SWORD); vm.defenders.add(210 + k)     # 성벽 위 수비 4
    agent(vm, 220, 3, 0, -5, items=[SWORD], wield=SWORD)
    vm.run_script('sai_sarch_tick')
    held = sorted(k for k, d in vm.scripted.items() if d[1] == 'attack')
    check(held == [200, 201, 202, 203] and all(vm.aslot[(k, S.SL_SARCH)] == 1 for k in held), f'⑥ 수비가 강하고 성벽 위 적 30 m: 공격측 궁병이 그 자리에서 엄호 {held}')
    vm.dead.update({210, 211, 212}); vm.run_script('sai_sarch_tick')
    check(all(k not in vm.scripted and vm.aslot[(k, S.SL_SARCH)] == 0 for k in held), '⑥ 수비가 약해지면 풀어 오르게 함')
    vm.dead.clear(); vm.run_script('sai_sarch_tick'); vm.ammo[200] = 0; vm.run_script('sai_sarch_tick')
    check(200 not in vm.scripted and 201 in vm.scripted, '⑥ 탄이 떨어진 궁병은 풂')
    vm.teams.update({k: 1 for k in (200, 201, 202, 203)}); vm.cleared.clear(); vm.run_script('sai_sarch_tick')
    check(vm.cleared == [], '⑥ 플레이어 팀 궁병은 건드리지 않음')
    # 수비측 복귀
    g = fresh(); vm.mult = 100
    agent(vm, 1, 1, -80, -80); vm.teams[1] = 1; vm.allyset = {1, 3}
    ep = TR.Pos(); ep.o = [10.0, 10.0, 6.0]; vm.eps[41] = ep
    agent(vm, 230, 0, 0, 0, items=[BOW], wield=BOW, ammo=10); vm.defenders.add(230)
    vm.aslot.update({(230, S.S_SARCH_ON): 1, (230, S.S_SARCH_AT): 1, (230, S.S_SARCH_EP): 41})
    agent(vm, 240, 1, -40, -40, wield=SWORD)
    vm.run_script('sai_sarch_tick')
    check(vm.scripted.get(230, (None,))[0] == (10.0, 10.0, 6.0) and vm.aslot[(230, S.SL_SARCH)] == 2, f'⑥ 수비 궁병이 자리를 비움: 진입점으로 {vm.scripted.get(230)}')
    vm.body[230].o = [9.0, 9.0, 6.0]; vm.run_script('sai_sarch_tick')
    check(230 not in vm.scripted and vm.aslot[(230, S.SL_SARCH)] == 0, '⑥ 3 m 안에 오면 풂')
    vm.run_script('sai_sarch_tick')
    check(230 not in vm.scripted, '⑥ 자리에 있으면 그대로')
    vm.body[230].o = [0.0, 0.0, 0.0]; vm.body[240].o = [0.0, 3.0, 0.0]; vm.run_script('sai_sarch_tick')
    check(230 not in vm.scripted, '⑥ 적이 5 m 안이면 돌아가지 않음')
    vm.body[240].o = [-40.0, -40.0, 0.0]; vm.run_script('sai_sarch_tick'); vm.body[240].o = [0.0, 3.0, 0.0]; vm.run_script('sai_sarch_tick')
    check(230 not in vm.scripted and vm.aslot[(230, S.SL_SARCH)] == 0, '⑥ 돌아가다 적이 붙으면 풂')

    # 트리거 조건
    g = fresh(); vm.g['rtc_dep'] = 0
    trig = {tuple(c): (h, c) for h, c, s in mst_triggers(mod, 'mst_lead_charge')[-7:]}
    conds = [c for h, c, s in mst_triggers(mod, 'mst_lead_charge')[-7:]]
    check(all(vm.run_ok(c) for c in conds[1:6]), '조건: 기본(켬)이면 모두 돈다')
    g['g_option_routing'] = 0
    check(vm.run_ok(conds[6]), '조건: 사기는 패주 켬이면 돈다')
    g['g_option_routing'] = 1
    check(not vm.run_ok(conds[6]), '조건: PoP 패주 끄기면 사기 트리거를 돌리지 않음')
    g['rtc_dep'] = 2
    check(not any(vm.run_ok(c) for c in conds[1:6]), '조건: 전장 지휘 배치 중에는 돌리지 않음')
    g['g_option_routing'] = 0
    g['rtc_dep'] = 1
    check(not any(vm.run_ok(c) for c in conds[1:7]), '조건: 전장 지휘 배치 대기 중(rtc_dep 1)에는 사기 트리거까지 돌리지 않음')
    g['rtc_dep'] = 3
    check(all(vm.run_ok(c) for c in conds[1:7]), '조건: 배치가 끝난 뒤(rtc_dep 3)에는 돈다')
    g['rtc_dep'] = 0
    for k, c in zip(['lock', 'keep', 'volley', 'wall', 'melee'], conds[1:6]):
        g[S.OFF[k]] = 1
        check(not vm.run_ok(c), f'조건: {k}를 끄면 돌리지 않음')
        g[S.OFF[k]] = 0
    sh = [c for h, c, s in mst_triggers(mod, 'mst_lead_charge') if s == S.SHOOTER_CONS][0]
    g['pf_g_shooter_ai'] = 1
    check(not vm.run_ok(sh), 'pandol 사격 AI: 새 화기 AI가 켜져 있으면 돌리지 않음')
    for k in ('lock', 'keep', 'volley'):
        g[S.OFF[k]] = 1
    check(vm.run_ok(sh), 'pandol 사격 AI: ①·④·⑤를 모두 끄면 돈다')
    ex = [s for h, c, s in mst_triggers(mod, 'mst_lead_charge') if c == S.EXCH_COND][0]
    j = ex.index(S.EXCH_AT); part = ex[j + 1:j + 1 + len(S.exch_skip(':lX'))]
    for off, ty, exp in [(0, 17, False), (0, 2, True), (1, 17, True)]:
        g[S.OFF['lock']] = off
        loc = {4: ty}
        ok = vm.block(part, 0, len(part), loc, [])
        check(ok == exp, f'pandol 무기 교체: ① {"끔" if off else "켬"}, 무기 종류 {ty} → {"계속" if exp else "건너뜀"}')
    return vm


def mst_belfry_cond(mod):
    return [c for h, c, s in mst_triggers(mod, S.TOWER_MST) if c == S.BELFRY_COND][0]


def screen_vm(mod, out):
    print('3b 설정 화면')
    vm = VM(mod)
    L = pf.raw_lines(os.path.join(out, 'presentations.txt'))
    i = next(k for k, x in enumerate(L) if x.split()[:1] == [S.SET])
    tr = {}
    for ln in L[i + 1:i + 1 + int(L[i].split()[3])]:
        t = ln.split(); ops, _ = parse_block(t, 1); tr[float(t[0])] = mod.sym(ops)
    vm.g.update({S.OFF['wall']: 1, S.NV['lock']: 2, S.NV['block']: -40})
    vm.exec(tr[-60.0])
    cbs = [vm.ovl[vm.g[f'sai_ui_cb{k}']].get('overlay_set_val') for k in range(len(S.FEATS))]
    nums = [vm.ovl[vm.g[f'sai_ui_n{k}']].get('overlay_set_val') for k in range(len(S.NUMS))]
    check(cbs == [1, 1, 1, 1, 1, 1, 0, 1] and nums == [6, 8, 60], f'불러오기: 체크(창벽 끔)·수치 표시 {cbs} {nums}')
    texts = [o['text'] for o in vm.ovl.values() if o['kind'] == 'create_text_overlay']
    check(all(vm.text(S.Q[f'f_{k}']) in texts for k in S.FEATS) and vm.text(S.Q['note']) in texts, '불러오기: 기능 이름 8개와 안내')
    btn = sorted(o['pos'] for o in vm.ovl.values() if o['kind'] == 'create_game_button_overlay')
    check(btn == [(300, 24), (500, 24)], f'버튼: 기본값·완료 {btn}')
    poss = [o['pos'] for o in vm.ovl.values() if 'pos' in o and o['kind'] in ('create_check_box_overlay', 'create_number_box_overlay')]
    check(len(set(poss)) == len(poss) == 11, '체크 상자·숫자 칸 11개, 자리가 겹치지 않음')

    def ev(ov, val):
        vm.tp = [vm.g[ov], val]; vm.exec(tr[-62.0])
    ev('sai_ui_cb0', 0)
    check(vm.g[S.OFF['lock']] == 1, '체크 해제 → 끔(1)')
    ev('sai_ui_cb6', 1)
    check(vm.g[S.OFF['wall']] == 0, '체크 → 켬(0)')
    ev('sai_ui_n1', 12)
    check(vm.g[S.NV['keep']] == 4, '숫자 12 m → 기본값과의 차 4')
    ev('sai_ui_n2', 100)
    check(vm.g[S.NV['block']] == 0, '숫자 100% → 0(기본)')
    vm.started.clear(); ev('sai_ui_reset', 0)
    check(all(vm.g[v] == 0 for v in [*S.OFF.values(), *S.NV.values()]) and vm.started == [S.SET], '기본값: 모두 0, 화면 다시 열기')
    vm.started.clear(); ev('sai_ui_done', 0)
    check(vm.started == [S.MODOPT], '완료 → 모드 옵션')
    # 모드 옵션 화면 버튼
    i = next(k for k, x in enumerate(L) if x.split()[:1] == [S.MODOPT])
    mo = {}
    for ln in L[i + 1:i + 1 + int(L[i].split()[3])]:
        t = ln.split(); ops, _ = parse_block(t, 1); mo[float(t[0])] = mod.sym(ops)
    ld = mo[-60.0]
    k = ld.index(f'create_game_button_overlay sai_ui_open {S.Q["open"]}')
    check(ld[k + 1:k + 4] == [f'position_set_x 1 {S.OPEN_BUTTON[0]}', f'position_set_y 1 {S.OPEN_BUTTON[1]}', 'overlay_set_position sai_ui_open 1'], '모드 옵션: 병사 AI 버튼')
    check(mo[-62.0][2:6] == ['try_begin', 'eq :l0 sai_ui_open', f'start_presentation {S.SET}', 'end_try'], '모드 옵션: 버튼 분기')
    others = [x.split()[1] for x in ld if x.startswith('create_game_button_overlay')]
    xs = []
    for j, x in enumerate(ld):
        if x.startswith('create_game_button_overlay'):
            xs.append((ld[j + 1], ld[j + 2]))
    check(len(set(xs)) == len(xs), f'모드 옵션 버튼 자리가 겹치지 않음 {others}')
    # 다른 모드가 다른 방식으로 놓는 버튼(기사단 요새·전장 지휘·pandol 기능·완료·Pendor Tweaks)과도 떨어져 있어야 한다.
    # 게임 버튼은 가운데 기준 너비가 약 140이므로 같은 줄(y 차 40 미만)이면 x 차 150 이상.
    import oso_const as OC
    import rtc_patch as RP
    known = {'기사단 요새': OC.OPEN_BUTTON, '전장 지휘': RP.OPEN_BUTTON, 'pandol 기능': (200, 24), '완료': (500, 24), 'Pendor Tweaks': (800, 24)}
    bx, by = S.OPEN_BUTTON
    near = [n for n, (x, y) in known.items() if abs(y - by) < 40 and abs(x - bx) < 150]
    check(not near, f'모드 옵션: 병사 AI 버튼 {S.OPEN_BUTTON}이 다른 버튼과 떨어짐 {near}')
    # 카드 제목·아이콘(y 아래 끝)과 첫 줄 사이가 24 이상 떨어져야 한다(첫 줄이 제목 밑에 깔리지 않게).
    check(626 - (max(S.ROWS_F) + 4) >= 24 and 424 - (max(S.ROWS_N) - 4) >= 24, f'설정: 카드 제목과 첫 줄이 떨어짐 {S.ROWS_F[0]} {S.ROWS_N[0]}')


# ------------------------------------------------------------------ 4 중단
def refusals(out):
    print('4 중단 조건')
    tmp = tempfile.mkdtemp(prefix='sai_ref_')
    try:
        def refuses(src, why):
            try:
                S.build(src, os.path.join(tmp, f'o{len(os.listdir(tmp))}'))
            except PortError as e:
                return why in str(e)
            return False
        check(refuses(out, '이미 병사 AI'), '다시 적용하면 멈춤')
        b20 = os.path.join(os.path.dirname(SRC), 'base20')
        if os.path.exists(os.path.join(b20, 'menus.txt')):
            check(refuses(b20, '21단계'), '20단계 출력이면 멈춤')

        def mutated(fn, name):
            d = os.path.join(tmp, name); os.makedirs(d)
            for f in os.listdir(SRC):
                if f.endswith('.txt'):
                    shutil.copyfile(os.path.join(SRC, f), os.path.join(d, f))
            fn(d); return d
        N = load_names(SRC)

        def bump(d, script, extra):
            L = read_lines(os.path.join(d, 'scripts.txt'))
            k = next(i for i, x in enumerate(L) if x.split()[:1] == [script])
            t = L[k + 1].split(); ops, _ = parse_block(t, 0)
            amod = type('M', (), {})(); amod.kinds = dict(H.pi.KINDS); amod.N = N
            L[k + 1] = ' ' + ' '.join(block_tokens(ops + H.assemble(extra, amod, 't'))) + ' '
            write_lines(os.path.join(d, 'scripts.txt'), L)
        check(refuses(mutated(lambda d: bump(d, S.BELFRY_ORIG, ['assign reg0 1']), 'fp'), '바뀌었다'), '원본 공성탑 스크립트가 바뀌면 멈춤')
        check(refuses(mutated(lambda d: bump(d, 'game_start', ['agent_set_slot reg0 1303 1']), 'slot'), '슬롯 1303'), '에이전트 슬롯 1303을 이미 쓰면 멈춤')
        check(refuses(mutated(lambda d: bump(d, 'game_start', ['team_set_slot 0 150 1']), 'tslot'), '슬롯 150'), '팀 슬롯 150을 이미 쓰면 멈춤')
        try:
            S.build(SRC, os.path.join(tmp, 'Modules', 'x')); bad = False
        except PortError:
            bad = True
        check(bad, 'Modules 아래 출력은 멈춤')
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def main():
    if SRC is None:
        raise SystemExit('사용: py -I -X utf8 tools/wbmerge/test_sai.py <체인 출력의 base21>')
    if not os.path.exists(os.path.join(SRC, 'variables.txt')):
        raise SystemExit(f'입력 없음: {SRC}')
    tmp = tempfile.mkdtemp(prefix='sai_')
    try:
        out = os.path.join(tmp, 'out')
        r = S.build(SRC, out)
        print(f'생성: {r}')
        mod, N = scope(out)
        print('2 validate.py')
        p = subprocess.run([sys.executable, '-I', '-X', 'utf8', os.path.join(HERE, 'validate.py'), out], capture_output=True, text=True, encoding='utf-8')
        check('오류 0건' in p.stdout and '경고 0건' in p.stdout, 'validate.py 오류·경고 0건')
        run_vm(mod, out)
        screen_vm(mod, out)
        refusals(out)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    print(f'결과: 실패 {len(FAIL)}건')
    sys.exit(1 if FAIL else 0)


if __name__ == '__main__':
    main()
