"""병사 AI 개선(22단계 sai_patch.py) 시험. 사용: py -I -X utf8 test_sai.py <21단계 출력(체인 출력의 base21)>

1 범위: 바뀐 파일은 다섯 개(variables·quick_strings·scripts·presentations·mission_templates). 기존 줄은 개수 줄, 모드 옵션 불러오기·이벤트,
  pandol 보병 사격 AI 트리거(조건 끝에 새 화기 AI가 모두 꺼졌을 때만), pandol AI 무기 교체 트리거(원거리 병사 건너뛰기), 공성탑 배정 트리거 조건만 바뀐다.
  전투 템플릿 9곳 끝에 트리거 6개(들판은 +사기, 공성탑·사다리는 +공성 궁병), 변수는 base 3100까지 채운 뒤 VARS
2 validate.py 오류 0
3 해석기 실행(가짜 엔진: 병사 위치·팀·무기·탄·적 캐시·공격·막기 동작·팀 명령·슬롯):
  시작 값(상한·하한), ① 무기 고정(잠금·다시 들기·풀기·근접 명령·탄 없음), ④ 거리 유지(물러남·끝·원거리 적·말·전장 지휘), ⑤ 일제·교대 사격(AI 팀만, 발사·중지·되돌림),
  ⑦ 창벽·방패벽(고수·밀집·원래 명령·산개, 찌르기 준비·놓기·풀기, 막기 자세), ⑧ 막기·방향 바꾸기·발차기(확률·대기·보정),
  ③ 사기(비율·지휘관·대역·도주 수 제외), ② 공성탑(자리 8개·방패 먼저·다친 병사 교대·시간 단계·끝 처리), ⑥ 공성 궁병(공격측 엄호·풀기, 수비측 복귀·도착),
  트리거 조건(끄기·배치 중·패주 끄기), pandol 무기 교체 건너뛰기, 공성탑 조건(켬 = 새 배정, 끔 = 원본), 설정 화면(값 표시·체크·숫자·기본값·완료), 모드 옵션 버튼
  시간·확률·값의 경계(⑤ 교대 8초·중지 6초, ⑧ 상한 85%, ③ 용기 ±20000, ② 20초 단계, 숫자 상자 범위), 주기 스크립트 뒤 reg0~reg3이 그대로
4 중단 조건: 다시 적용, 21단계 출력이 아님, 원본 스크립트 지문이 다름, 슬롯을 이미 씀(스크립트·화면·메뉴·단순 트리거·지도 트리거·대화), 전장 지휘·원본 변수나
  원본 전투 템플릿이 없음, 변수가 base를 넘음, 글꼴에 없는 문자, 템플릿·대화를 읽지 못함, pandol 훅을 못 걺, Modules 아래 출력"""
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
import sai_patch as S  # noqa: E402

SRC = sys.argv[1] if len(sys.argv) > 1 else None
sys.argv = sys.argv[:1]          # test_rtc가 가져올 때 인자를 읽지 않게
import test_rtc as TR  # noqa: E402

FAIL = []
MUSKET, XBOW, BOW, SWORD, SPEAR, SHIELD_IT, JAV, BOLTS, ARROWS, BULLETS, LANCE = range(501, 512)
ITYPE = {MUSKET: 17, XBOW: 9, BOW: 8, SWORD: 2, SPEAR: 4, SHIELD_IT: 7, JAV: 10, BOLTS: 6, ARROWS: 5, BULLETS: 18, LANCE: 4}
AMMO_OF = {8: ARROWS, 9: BOLTS, 16: BULLETS, 17: BULLETS}          # 원거리 무기 종류 → 그 탄 아이템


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
        # 적 캐시 칸 수, 투척 무기의 탄, (병사, 칸)마다 다른 탄 수를 주고 싶은 시험만 채우는 표
        self.cache_cap = 16; self.thrown = {}; self.ammo_at = {}
        self.iprop = {LANCE: 0x80000000}          # 아이템 속성(itp_couchable). SPEAR는 이 표식이 없는 창

    def text(self, q):
        return dict((S.Q[k], t) for k, t in S.TEXTS)[q]

    def slot_type(self, i, k):
        return self.itype.get(self.items.get(i, [-1] * 4)[k], 0)

    def slot_ammo(self, i, k):
        """무기 칸 하나의 탄 수. 같은 합계를 두 칸이 되풀이하지 않게 종류가 맞는 첫 칸에만 준다."""
        if (i, k) in self.ammo_at:
            return self.ammo_at[(i, k)]
        for kinds, have in (((5, 6, 18), self.ammo), ((10,), self.thrown)):
            if self.slot_type(i, k) in kinds:
                return have.get(i, 0) if k == next(j for j in range(4) if self.slot_type(i, j) in kinds) else 0
        return 0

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
        if n == 'item_has_property':
            return bool(self.iprop.get(v(0), 0) & v(1))
        return super().cond(n, a, loc)

    def op(self, n, a, loc, params):
        v = lambda k: self.val(a[k], loc)  # noqa: E731
        put = lambda k, x: self.put(a[k], x, loc)  # noqa: E731
        if n in ('agent_is_non_player', 'teams_are_enemies', 'agent_is_ally', 'agent_is_defender', 'agent_slot_ge', 'item_has_property'):
            return self.cond(n, a, loc)
        if n == 'call_script' and a[0] in self.scripts:
            saved = self.params
            r = self.block(self.scripts[a[0]], 0, len(self.scripts[a[0]]), {}, [v(k) for k in range(1, len(a))])
            self.params = saved
            return r                       # 호출한 스크립트가 실패하면 호출도 실패(엔진과 같게)
        if n in ('create_text_overlay', 'create_game_button_overlay', 'create_check_box_overlay', 'create_mesh_overlay', 'create_number_box_overlay',
                 'create_image_button_overlay'):
            tx = dict((S.Q[k], t) for k, t in S.TEXTS)
            self.nov += 1; put(0, self.nov); self.ovl[self.nov] = dict(kind=n, text=tx.get(a[1], a[1]))
            return None
        if n == 'agent_ai_get_num_cached_enemies':
            me = self.body[v(1)].o           # 엔진은 가까운 적을 많아야 16명 담는다
            near = sorted(self.enemies(v(1)), key=lambda e: sum((p - q) ** 2 for p, q in zip(self.body[e].o, me)))
            self.cached[v(1)] = near[:self.cache_cap]; put(0, len(self.cached[v(1)]))
        elif n == 'agent_ai_get_cached_enemy':
            put(0, self.cached[v(1)][v(2)])
        elif n == 'agent_get_item_slot':
            put(0, self.items.get(v(1), [-1] * 4)[v(2)])
        elif n == 'agent_get_ammo':
            i = v(1); mode = v(2) if len(a) > 2 else 0     # 0 모든 아이템의 합, 1 든 무기의 탄
            held = self.itype.get(self.wield.get((i, 0), -1), 0)
            kinds = (5, 6, 18, 10) if mode == 0 else {8: (5,), 9: (6,), 16: (18,), 17: (18,), 10: (10,)}.get(held, ()) if mode == 1 else ()
            put(0, sum(self.slot_ammo(i, k) for k in range(4) if self.slot_type(i, k) in kinds))
        elif n == 'agent_get_ammo_for_slot':
            put(0, self.slot_ammo(v(1), v(2)))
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
        elif n == 'overlay_get_val':
            put(0, self.ovl[v(1)].get('overlay_set_val', 0))
        elif n == 'agent_set_scripted_destination':      # 셋째 인자 1 = 목적지 높이를 지면으로(header_operations 설명)
            super().op(n, a, loc, params)
            if v(2) == 1:
                (x, y, _), kind, arg = self.scripted[v(0)]
                self.scripted[v(0)] = ((x, y, self.ground(x, y)), kind, arg)
        else:
            return super().op(n, a, loc, params)
        return None


def agent(vm, i, team, x, y, z=0.0, items=(), wield=-1, shield=-1, ammo=0, thrown=0, horse=False, div=0, troop=None, hp=100):
    items = list(items)
    for it in list(items):           # 원거리 무기의 탄 아이템이 없고 빈 칸이 있으면 붙인다
        am = AMMO_OF.get(ITYPE.get(it))
        if am and am not in items and len(items) < 4:
            items.append(am)
    p = TR.Pos(); p.o = [float(x), float(y), float(z)]
    vm.body[i] = p; vm.teams[i] = team; vm.div[i] = div; vm.hp[i] = hp
    vm.items[i] = items + [-1] * (4 - len(items)); vm.ammo[i] = ammo; vm.thrown[i] = thrown
    vm.wield[(i, 0)] = wield; vm.wield[(i, 1)] = shield
    vm.aslot[(i, 46)] = -1         # 출전 트리거가 정하는 대형 재배정 값(없음)
    if horse:
        vm.horses[i] = 900 + i
    if troop:
        vm.troop[i] = troop


def mst_triggers(mod, m):
    return [(h, mod.sym(bl[0]), mod.sym(bl[1])) for h, bl in mod.mission_triggers(m)]


# 전투 템플릿 끝에 붙어야 하는 트리거. 생성기의 상수를 쓰지 않고 글자로 적는다(상수가 틀리면 걸리게)
RDY = ['gt sai_lock_cm 0', '!is_between rtc_dep 1 3']


def tg(sec, off, res, *pre):
    return ([sec, '0.000000', '0.000000'], [f'eq sai_off_{off} 0', *pre, *RDY], [f'call_script {res}'])


START = (['0.000000', '0.000000', '100000000.000000'], [], ['call_script sai_start'])
LOCK, KEEP = tg('0.500000', 'lock', 'sai_lock_tick'), tg('0.500000', 'keep', 'sai_keep_tick')
WALL, MELEE = tg('1.000000', 'wall', 'sai_wall_tick'), tg('0.300000', 'melee', 'sai_melee_tick')
FIELD = [START, LOCK, KEEP, tg('0.500000', 'volley', 'sai_volley_tick 1'), WALL, MELEE]
MORALE = tg('3.000000', 'morale', 'sai_morale_tick', 'eq g_option_routing 0')
SIEGE = [START, LOCK, tg('0.500000', 'volley', 'sai_volley_tick 0'), WALL, MELEE, tg('2.000000', 'sarch', 'sai_sarch_tick')]
WALLS = ['mst_castle_attack_walls_belfry', 'mst_castle_attack_walls_ladder']
NINE = ['mst_lead_charge', 'mst_village_attack_bandits', 'mst_village_raid', 'mst_besiege_inner_battle_castle', 'mst_besiege_inner_battle_town_center',
        'mst_castle_attack_walls_defenders_sally', *WALLS, 'mst_bandit_lair']


def expect(m):
    return [] if m not in NINE else SIEGE if m in WALLS else FIELD + ([MORALE] if m == 'mst_lead_charge' else [])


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
        except Exception as e:
            check(False, f'{m}: 입력의 트리거를 읽지 못함({type(e).__name__})')
            continue
        t1 = mst_triggers(mod, m)
        exp = expect(m); add = len(exp)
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
        check([(list(h), c, s) for h, c, s in tail] == exp, f'{m}: 끝에 트리거 {len(exp)}개')
    check(sorted(guarded) == sorted(['mst_lead_charge', 'mst_village_attack_bandits', 'mst_village_raid', 'mst_besiege_inner_battle_town_center',
                                     'mst_castle_attack_walls_defenders_sally']), f'pandol 사격 AI 조건 {guarded}')
    check(len(exch) == 7, f'무기 교체 건너뛰기 {len(exch)}곳')
    check(belfry == [S.TOWER_MST], f'공성탑 조건 {belfry}')
    keep_c = KEEP[1]
    has_keep = {m: any(c == keep_c for h, c, s in mst_triggers(mod, m)) for m in NINE}
    check(all(has_keep[m] != (m in WALLS) for m in NINE), f'④ 거리 유지는 성벽 공격(사다리·공성탑)에만 빠짐 {has_keep}')
    vol = {m: [s for h, c, s in mst_triggers(mod, m) if s and s[0].startswith('call_script sai_volley_tick')] for m in NINE}
    check(all(vol[m] == [['call_script sai_volley_tick 0']] for m in WALLS), "성벽 공격 2곳의 ⑤ 트리거 결과는 'call_script sai_volley_tick 0'")
    check(all(vol[m] == [['call_script sai_volley_tick 1']] for m in NINE if m not in WALLS), "나머지 7곳의 ⑤ 트리거 결과는 'call_script sai_volley_tick 1'")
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
    vm.reset(); g = vm.g
    g.update(sai_n_lock=-10, sai_n_keep=-10); vm.run_script('sai_start')
    check((g['sai_lock_cm'], g['sai_keep_cm']) == (200, 400), f'시작 값 하한: 근접 2 m, 물러나기 4 m {g["sai_lock_cm"], g["sai_keep_cm"]}')
    vm.player = -1; vm.reset(); vm.player = -1; vm.run_script('sai_start')
    check(vm.g['sai_pteam'] == -1, '플레이어가 없으면 플레이어 팀 -1')

    def fresh():
        vm.reset(); vm.g.update(sai_lock_cm=400, sai_keep_cm=800, sai_block_pct=100, sai_pteam=0, rtc_ag=-1, rtc_dec=-1)      # 자유 카메라 아님
        agent(vm, 1, 0, -50, -50)          # 플레이어(멀리)
        return vm.g

    # 가짜 엔진: 탄은 칸마다, 적 캐시는 가까운 16명(header_operations 설명)
    g = fresh(); agent(vm, 10, 0, 0, 0, items=[BOW, JAV, SWORD], wield=SWORD, ammo=0, thrown=3)
    vm.exec(['agent_get_ammo reg1 10 0', 'agent_get_ammo_for_slot reg2 10 0', 'agent_get_ammo_for_slot reg3 10 1', 'agent_get_ammo_for_slot reg4 10 3'])
    check([vm.regs[k] for k in (1, 2, 3, 4)] == [3, 0, 3, 0], '가짜 엔진: 탄 인자 0은 합, 칸별 탄은 종류대로')
    g = fresh(); agent(vm, 10, 0, 0, 0, items=[BOW, ARROWS, ARROWS, JAV], ammo=7, thrown=3); vm.ammo_at[(10, 2)] = 4
    vm.exec(['agent_get_ammo reg1 10 0', 'agent_get_ammo_for_slot reg2 10 1', 'agent_get_ammo_for_slot reg3 10 2', 'agent_get_ammo_for_slot reg4 10 3'])
    check([vm.regs[k] for k in (1, 2, 3, 4)] == [14, 7, 4, 3], '가짜 엔진: 화살통 둘은 칸마다 따로')
    g = fresh(); agent(vm, 10, 0, 0, 0)
    for q in range(20):
        agent(vm, 100 + q, 1, 0, 40 - q, wield=SWORD)
    vm.exec(['agent_ai_get_num_cached_enemies reg1 10', 'agent_ai_get_cached_enemy reg2 10 0', 'agent_ai_get_cached_enemy reg3 10 15'])
    check([vm.regs[k] for k in (1, 2, 3)] == [16, 119, 104], '가짜 엔진: 적 캐시는 가까운 16명')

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
    vm.wusage.clear(); vm.run_script('sai_lock_tick'); vm.wlog.clear(); vm.wusage[(0, 0)] = 1; vm.run_script('sai_lock_tick')
    check(vm.wlog == [('switch', 10, 1)], f'① 대형 무기 명령이 둔기(1)면 풂 {vm.wlog}')
    vm.wusage.clear(); vm.wlog.clear(); vm.dead.add(20); vm.run_script('sai_lock_tick')
    check(vm.wlog[-1] == ('switch', 10, 0), '① 적이 없으면 잠금')
    g = fresh(); agent(vm, 11, 0, 0, 0, items=[SWORD, JAV], wield=SWORD, thrown=3); agent(vm, 20, 1, 0, 20, wield=SWORD); vm.run_script('sai_lock_tick')
    check(vm.wlog == [], '① 투척 무기만 있는 병사는 건드리지 않음')
    g = fresh(); agent(vm, 1, 0, 0, 0, items=[BOW], wield=SWORD, ammo=9); agent(vm, 20, 1, 0, 20, wield=SWORD); vm.run_script('sai_lock_tick')
    check(vm.wlog == [], '① 플레이어는 건드리지 않음')
    g = fresh(); agent(vm, 10, 0, 0, 0, items=[BOW, JAV, SWORD], wield=SWORD, ammo=0, thrown=3); agent(vm, 20, 1, 0, 20, wield=SWORD); vm.run_script('sai_lock_tick')
    check(vm.wlog == [] and vm.aslot.get((10, S.SL_LOCK), 0) == 0, f'① 화살이 떨어지고 투창만 남은 병사는 잠그지 않음 {vm.wlog}')
    got = {}
    for at in ((4, 0), (0, 6), (0, 0)):
        g = fresh(); agent(vm, 10, 0, 0, 0, items=[BOW, XBOW, ARROWS, BOLTS]); agent(vm, 20, 1, 0, 20, wield=SWORD)
        vm.ammo_at.update({(10, 2): at[0], (10, 3): at[1]}); vm.run_script('sai_lock_tick'); got[at] = list(vm.wlog)
    check(got == {(4, 0): [('switch', 10, 1), ('wield', 10, BOW), ('switch', 10, 0)], (0, 6): [('switch', 10, 1), ('wield', 10, XBOW), ('switch', 10, 0)], (0, 0): []},
          f'① 활과 쇠뇌를 함께 가진 병사: 탄이 남은 쪽을 든다 {got}')
    # 랜스를 가진 기병은 원본 AI가 활과 랜스를 스스로 고르게 둔다(사용자 결정 U6)
    def rider(weapons, horse, slot=0):
        fresh(); agent(vm, 10, 0, 0, 0, items=weapons, wield=weapons[1], ammo=30, horse=horse, div=2); agent(vm, 20, 1, 0, 20, items=[SWORD], wield=SWORD)
        vm.aslot[(10, S.SL_LOCK)] = slot; vm.run_script('sai_lock_tick'); return vm.wlog, vm.aslot[(10, S.SL_LOCK)]
    locked = ([('switch', 10, 1), ('wield', 10, BOW), ('switch', 10, 0)], 1)
    r = rider([BOW, LANCE], True); check(r == ([], 0), f'① 랜스를 가진 기병은 잠그지 않음 {r}')
    r = rider([BOW, LANCE], True, 1); check(r == ([('switch', 10, 1)], 0), f'① 잠겨 있던 랜스 기병은 풂 {r}')
    r = rider([BOW, SPEAR], True); check(r == locked, f'① 랜스가 없는 궁기병은 그대로 잠금 {r}')
    r = rider([BOW, LANCE], False); check(r == locked, f'① 랜스를 가진 도보 병사는 그대로 잠금 {r}')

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
    check(dst is not None and abs(dst[0][2] - 2.0) < 0.01 and dst[2] == 0, f'④ 적이 1 m 위: 물러나고 자리 높이는 병사 높이(2 m) {dst}')
    g = fresh(); vm.mult = 100
    agent(vm, 10, 0, 0, 0, items=[BOW, SWORD], wield=BOW, ammo=10); agent(vm, 20, 1, 0, 6, wield=SWORD); vm.run_script('sai_keep_tick')
    check(vm.scripted.get(10, (0, 0, -1))[2] == 0, f'④ 지정 목적지 인자 0 {vm.scripted.get(10)}')
    g = fresh(); vm.mult = 100
    agent(vm, 10, 0, 0, 0, items=[BOW, JAV, SWORD], wield=BOW, ammo=0, thrown=3); agent(vm, 20, 1, 0, 6, wield=SWORD); vm.run_script('sai_keep_tick')
    check(10 not in vm.scripted, f'④ 화살이 떨어지고 투창만 남은 병사는 물러나지 않음 {vm.scripted.get(10)}')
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
    vm.time = 1000; vm.run_script('sai_volley_tick', 1)
    fire = [o for o in vm.orders if o[0] == 'order']
    check(fire == [('order', 1, 1, S.O_FIRE)] and vm.tslots[(1, S.TS['vst'] + 1)] == 1, f'⑤ AI 총 대형 처음: 발사(플레이어 팀은 그대로) {fire}')
    vm.orders.clear(); vm.time = 2000; vm.run_script('sai_volley_tick', 1)
    check(vm.orders == [], '⑤ 발사 2.5초 안에는 그대로')
    vm.time = 1000 + S.VOL_FIRE; vm.run_script('sai_volley_tick', 1)
    check(vm.orders == [('order', 1, 1, S.O_HOLDFIRE)], f'⑤ 2.5초 뒤 사격 중지 {vm.orders}')
    for k in range(3):
        vm.att[30 + k] = 5
    vm.orders.clear(); vm.time = 4000; vm.run_script('sai_volley_tick', 1)
    check(vm.orders == [] and all(30 + k in vm.scripted for k in range(3)) and 33 not in vm.scripted, f'⑤ 2/5 장전: 기다림, 장전 중 3명 뒤로 {sorted(vm.scripted)}')
    d = vm.scripted.get(30)
    check(d is not None and abs(d[0][1] + S.ROT_BACK / 100) < 0.01, f'⑤ 교대: 1.5 m 뒤 {d}')
    vm.att[30] = 0; vm.att[31] = 0; vm.run_script('sai_volley_tick', 1)
    check(vm.orders == [('order', 1, 1, S.O_FIRE)] and 30 not in vm.scripted and 32 in vm.scripted, f'⑤ 4/5(80%) 장전: 발사, 장전 끝난 병사는 대형 자리로 {vm.orders}')
    vm.orders.clear(); vm.time = 20000; vm.att[32] = 0
    vm.run_script('sai_volley_tick', 1)
    check(vm.orders == [('order', 1, 1, S.O_HOLDFIRE)] and vm.tslots[(1, S.TS['vst'] + 1)] == 2, f'⑤ 발사 끝: 다시 중지 {vm.orders}')
    vm.dead.update({31, 32, 33, 34}); vm.orders.clear(); vm.run_script('sai_volley_tick', 1)
    check(vm.orders == [('order', 1, 1, S.O_FIRE)] and vm.tslots[(1, S.TS['vst'] + 1)] == 0, f'⑤ 총병이 줄어 조건 밖: 중지였던 대형을 발사로 되돌림 {vm.orders}')
    g = fresh()
    for k in range(4):
        agent(vm, 30 + k, 1, k, 0, items=[BOW], wield=BOW, ammo=10, div=1)
    vm.run_script('sai_volley_tick', 1)
    check(vm.orders == [], '⑤ 활 대형은 하지 않음(총과 쇠뇌만)')
    g = fresh()
    for k in range(4):
        agent(vm, 30 + k, 1, k, 0, items=[XBOW], wield=XBOW, ammo=10, div=2)
    for k in range(5):
        agent(vm, 40 + k, 1, k, 2, items=[SWORD], wield=SWORD, div=2)
    vm.run_script('sai_volley_tick', 1)
    check(vm.orders == [], '⑤ 총·쇠뇌가 절반이 안 되는 대형은 하지 않음')
    g = fresh(); agent(vm, 30, 1, 0, 0, items=[XBOW], wield=XBOW, ammo=5, div=3); vm.aslot[(30, S.SL_ROT)] = 99999; vm.scripted[30] = ((0, 0, 0), 'attack', 1)
    vm.wield[(30, 0)] = SWORD; vm.att[30] = 5; vm.run_script('sai_volley_tick', 1)
    check(30 not in vm.scripted and vm.aslot[(30, S.SL_ROT)] == 0, '⑤ 물러난 병사가 근접 무기로 바꾸면 풀어 줌')
    g = fresh(); vm.mult = 100
    agent(vm, 30, 1, 0, 0, items=[XBOW], wield=XBOW, ammo=5, div=3)
    vm.aslot[(30, S.SL_ROT)] = 100; vm.aslot[(30, S.S_RTC_HOLD)] = 4; vm.scripted[30] = ((7.0, 7.0, 0.0), 'attack', 1)
    vm.time = 1000; vm.run_script('sai_volley_tick', 1)
    check(30 in vm.scripted and vm.cleared == [] and vm.aslot[(30, S.SL_ROT)] == 0, f'⑤ 만료: 붙잡힌 병사의 목적지는 지우지 않음 {vm.cleared}')
    g = fresh(); vm.mult = 100; vm.time = 1000; vm.tslots[(1, S.TS['vst'] + 3)] = 2
    for k in range(5):
        agent(vm, 30 + k, 1, k, 0, z=4.0, items=[XBOW], wield=XBOW, ammo=5, div=3); vm.att[30 + k] = 5
    vm.run_script('sai_volley_tick', 1)
    check(all(vm.scripted.get(30 + k, (0, 0, -1))[2] == 0 for k in range(5)) and vm.scripted[30][0][2] == 4.0, f'⑤ 교대 목적지 인자 0 {vm.scripted.get(30)}')
    g = fresh(); vm.mult = 100; agent(vm, 30, 1, 0, 0, items=[XBOW], wield=XBOW, ammo=5, div=3)
    vm.aslot.update({(30, S.SL_ROT): 100, (30, S.SL_SARCH): 1}); vm.time = 1000; vm.run_script('sai_volley_tick', 1)
    check(vm.aslot[(30, S.SL_ROT)] == 0 and vm.aslot[(30, S.SL_SARCH)] == 0, f'⑤ 교대가 끝나면 엄호 표시도 지움 {vm.aslot[(30, S.SL_SARCH)]}')
    # 시간 한도: 교대는 8초, 사격 중지는 6초
    def loading():
        fresh(); vm.mult = 100
        for k in range(5):
            agent(vm, 30 + k, 1, k, 0, items=[XBOW], wield=XBOW, ammo=5, div=3); vm.att[30 + k] = 5
    loading(); vm.tslots.update({(1, S.TS['vst'] + 3): 2, (1, S.TS['vt'] + 3): 99999}); got = []
    for t in (1000, 8999, 9000):
        vm.time = t; vm.run_script('sai_volley_tick', 1); got.append(30 in vm.scripted)
    check(got == [True, True, False], f'⑤ 장전이 끝나지 않아도 8초 뒤 풂 {got}')
    loading(); vm.tslots.update({(1, S.TS['vst'] + 3): 1, (1, S.TS['vt'] + 3): 1000}); got = []
    for t in (1000, 6999, 7000):
        vm.orders.clear(); vm.time = t; vm.run_script('sai_volley_tick', 1); got.append([o[3] for o in vm.orders])
    check(got == [[12], [], [13]], f'⑤ 장전 80%가 안 돼도 6초 뒤 발사 {got}')
    # 성벽 공격(인자 0)과 공성 수비 궁병(슬롯 420)은 뒤로 빠지지 않는다
    def wallmen(on):
        fresh(); vm.mult = 100; vm.time = 5000; vm.tslots[(1, S.TS['vst'] + 1)] = 2
        for k in range(5):
            i = 200 + k; agent(vm, i, 1, k, 0, z=8.0, items=[XBOW, SWORD], wield=XBOW, ammo=20, div=1)
            vm.aslot.update({(i, S.S_SARCH_ON): on, (i, S.S_SARCH_AT): on}); vm.scripted[i] = ((float(k), 0.0, 8.0), 'attack', 0); vm.att[i] = 5
        return dict(vm.scripted)
    post = wallmen(0); vm.run_script('sai_volley_tick', 0); one = dict(vm.scripted) == post and vm.cleared == []
    for k in range(5):
        vm.att[200 + k] = 0
    vm.time = 5500; vm.run_script('sai_volley_tick', 0)
    check(one and vm.scripted == post and vm.cleared == [], f'⑤ 성벽 공격(인자 0): 장전 중이어도 뒤로 빠지지 않음 {vm.scripted.get(200)} {vm.cleared}')
    check(('order', 1, 1, S.O_FIRE) in vm.orders, f'⑤ 성벽 공격에서도 발사·중지 명령은 냄 {vm.orders}')
    post = wallmen(1); vm.run_script('sai_volley_tick', 1)
    check(vm.scripted == post and vm.cleared == [], f'⑤ 공성 수비 궁병(슬롯 420)은 인자 1에서도 빠지지 않음 {vm.scripted.get(200)}')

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
    check(vm.orders == [('order', 1, 0, S.O_SPREAD), ('pos', 1, 0, (0.0, 0.0, 0.0)), ('order', 1, 0, 2)] and vm.tslots[(1, S.TS['wst'])] == 0, f'⑦ 3초 지나면 산개 + 원래 돌격 {vm.orders}')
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
    g = fresh(); vm.mult = 100; vm.time = 1000
    for k in range(6):
        agent(vm, 60 + k, 1, k, 0, items=[SPEAR], wield=SPEAR, div=0)
    agent(vm, 70, 0, 2, 25, items=[SWORD], wield=SWORD, horse=True); vm.morder[(1, 0)] = S.O_HOLD; vm.opos[(1, 0)] = (30.0, -40.0, 0.0)
    vm.run_script('sai_wall_tick'); was = vm.tslots[(1, S.TS['wst'])]; vm.body[70].o = [2.0, 60.0, 0.0]
    vm.time = 2000 + S.WALL_HOLD; vm.run_script('sai_wall_tick')
    check(was == 1 and vm.tslots[(1, S.TS['wst'])] == 0 and vm.orders[-3:] == [('order', 1, 0, S.O_SPREAD), ('pos', 1, 0, (30.0, -40.0, 0.0)), ('order', 1, 0, S.O_HOLD)],
          f'⑦ 창벽을 풀면 명령 위치도 원래대로 {vm.orders}')
    # 방패벽을 선 창 대형에 기병이 오면 창벽으로 바꾼다
    g = fresh(); vm.mult = 100; vm.time = 1000
    for k in range(6):
        agent(vm, 60 + k, 1, k, 0, items=[SPEAR, SHIELD_IT], wield=SPEAR, shield=SHIELD_IT, div=0)
    for k in range(3):
        agent(vm, 80 + k, 0, k, 50, items=[BOW], wield=BOW, ammo=10)
    vm.run_script('sai_wall_tick'); was = vm.tslots[(1, S.TS['wst'])]
    agent(vm, 70, 0, 2, 25, items=[SWORD], wield=SWORD, horse=True); vm.morder[(1, 0)] = 2; vm.orders.clear(); vm.time = 2000; vm.run_script('sai_wall_tick')
    check(was == 2 and vm.tslots[(1, S.TS['wst'])] == 1 and vm.tslots[(1, S.TS['wprev'])] == 2 and [o[0] for o in vm.orders] == ['pos', 'order', 'order']
          and vm.orders[1:] == [('order', 1, 0, S.O_HOLD), ('order', 1, 0, S.O_CLOSER)], f'⑦ 방패벽 중 기병 25 m: 창벽으로 바꿈 {was} → {vm.tslots[(1, S.TS["wst"])]} {vm.orders}')

    # ⑧ 근접
    def duel(prof=0, gap=2.0, shield=-1, foe_shield=-1):
        """칼을 든 병사 10과 gap m 앞의 칼 든 적 20."""
        fresh(); vm.time = 1000; vm.prof[('trp_a', 0)] = prof
        agent(vm, 10, 0, 0, 0, items=[SWORD], wield=SWORD, shield=shield, troop='trp_a'); agent(vm, 20, 1, 0, gap, items=[SWORD], wield=SWORD, shield=foe_shield)

    def melee(dt=300):
        vm.run_script('sai_melee_tick'); vm.time += dt

    def roll(x):
        vm.rand = lambda lo, hi: x if (lo, hi) == (0, 100) else lo

    def swings():
        """적 20이 자신(10)을 노리고 공격 준비."""
        vm.att[20] = 1; vm.look[20] = 10; vm.adir[20] = 2

    def blocks(x, prof=0, shield=-1, pct=100):
        duel(prof, shield=shield); swings(); vm.g['sai_block_pct'] = pct; roll(x); melee(); return vm.acts == [('defend', 10, 2, S.BLK_MS)]
    check((S.BLK_BASE, S.FEINT_P, S.KICK_P) == (50, 30, 25), f'⑧ 기본 확률 상수 50·30·25 {S.BLK_BASE, S.FEINT_P, S.KICK_P}')
    check(blocks(49) and not blocks(50), '⑧ 숙련 0 방패 없음: 굴림 49는 막고 50은 막지 않음')
    check(blocks(69, 100) and vm.aslot[(10, S.SL_BLK)] == 1000 + S.BLK_CD and not blocks(70, 100), '⑧ 숙련 100: 굴림 69는 막고 70은 막지 않음')
    check(blocks(84, 100, SHIELD_IT), '⑧ 숙련 100 방패: 굴림 84는 막음(상한 85)')
    check(blocks(34, 100, pct=50) and not blocks(35, 100, pct=50), '⑧ 숙련 100 보정 50%: 굴림 34는 막고 35는 막지 않음')
    check(not blocks(85, 400) and blocks(84, 400), '⑧ 상한 85%: 숙련 400에서 굴림 85는 막지 않고 84는 막음')
    blocks(0); vm.acts.clear(); vm.time = 1000; vm.aslot[(10, S.SL_SEEN)] = 0; melee()          # 굴림 기록을 지워 대기만 본다
    check(vm.acts == [], '⑧ 막기 대기 동안 다시 막지 않음')
    duel(); swings(); vm.look[20] = 99; roll(0); melee()
    check(vm.acts == [], '⑧ 적이 자신을 노리지 않으면 막지 않음')

    def feints(x):
        duel(); vm.att[10] = 1; vm.dfn[20] = 1; vm.adir[10] = 3; roll(x); melee(); return vm.acts == [('attack', 10, 0, 1)]
    check(feints(0) and vm.aslot[(10, S.SL_FEINT)] == 1000 + S.FEINT_CD, f'⑧ 준비 중 적이 막음: 방향 바꾸기 {vm.acts}')
    check(feints(29) and not feints(30), '⑧ 방향 바꾸기 30%: 굴림 29는 바꾸고 30은 바꾸지 않음')

    def kicks(x):
        duel(gap=1.2, foe_shield=SHIELD_IT); roll(x); melee(); return vm.acts == [('kick', 10)]
    check(kicks(24) and not kicks(25), '⑧ 발차기 25%: 굴림 24는 차고 25는 차지 않음')

    # 굴림 단위: 막기는 적의 공격 한 번, 방향 바꾸기는 자신의 공격 준비 한 번, 발차기는 조건이 이어지는 한 번에 한 번
    rolled = []

    def seq(*xs):
        it = iter([*xs, *[50] * 9]); rolled.clear()

        def rnd(lo, hi):
            if (lo, hi) != (0, 100):
                return lo
            rolled.append(next(it)); return rolled[-1]
        vm.rand = rnd
    duel(); swings(); seq(50, 50, 10); melee(); melee(); melee()
    check(rolled == [50] and vm.acts == [], f'⑧ 같은 공격에는 한 번만 굴림 {rolled} {vm.acts}')
    vm.att[20] = 0; melee(); vm.att[20] = 1; melee(); melee()
    check(len(rolled) == 2, f'⑧ 적이 공격을 끝내고 다시 준비하면 새로 굴림 {rolled}')
    duel(); swings(); seq()
    for act in (1, 2, 1, 1):
        vm.att[20] = act; melee()
    check(len(rolled) == 2, f'⑧ 내리침(2) 뒤 바로 준비(1)면 새 공격 {rolled}')
    duel(); swings(); seq(); vm.att[10] = 2; melee(); n = len(rolled); vm.att[10] = 0; melee(); melee()
    check((n, len(rolled)) == (0, 1), f'⑧ 자신이 공격 중이라 못 굴린 공격은 틈이 나면 한 번 굴림 {rolled}')
    duel(); seq(50, 50, 5, 1); vm.att[10] = 1; vm.dfn[20] = 1; vm.adir[10] = 3; melee(); melee(); melee()
    check(rolled == [50] and vm.acts == [], f'⑧ 방향 바꾸기는 준비 한 번에 한 번 {rolled} {vm.acts}')
    duel(gap=1.2, foe_shield=SHIELD_IT); seq(50, 50, 5); melee(); melee(); melee()
    check(rolled == [50] and vm.acts == [], f'⑧ 발차기는 틈 한 번에 한 번 {rolled} {vm.acts}')
    vm.att[10] = 2; melee(); vm.att[10] = 0; melee(); melee()
    check(len(rolled) == 2, f'⑧ 자신이 공격한 뒤에는 발차기를 다시 굴림 {rolled}')
    duel(); swings(); seq(); melee(); vm.body[20].o[1] = 4.0; melee(); vm.body[20].o[1] = 2.0; melee(); melee()
    check(len(rolled) == 2, f'⑧ 적이 2.5 m 밖으로 나갔다 돌아오면 새로 굴림 {rolled}')
    duel(); swings(); seq(); melee(); vm.wield[(10, 0)] = BOW; melee(); vm.wield[(10, 0)] = SWORD; melee(); melee()
    check(len(rolled) == 2, f'⑧ 근접 무기를 내렸다 다시 들면 새로 굴림 {rolled}')
    duel(gap=1.2, foe_shield=SHIELD_IT); swings(); roll(0); melee(); first = list(vm.acts); vm.acts.clear(); melee()
    check(first == [('defend', 10, 2, S.BLK_MS)] and vm.acts == [('kick', 10)], f'⑧ 막기를 건 주기에는 발차기를 하지 않음 {first} 다음 주기 {vm.acts}')
    g = fresh(); agent(vm, 10, 0, 0, 0, items=[SWORD], wield=SWORD); agent(vm, 20, 1, 0, 1.2, items=[SWORD, SHIELD_IT], wield=SWORD, shield=SHIELD_IT)
    vm.rand = lambda lo, hi: 0; vm.time = 5000; vm.run_script('sai_melee_tick')
    check(vm.acts == [('kick', 10)] and vm.aslot[(10, S.SL_KICK)] == 5000 + S.KICK_CD, f'⑧ 1.2 m 방패 든 적: 발차기 {vm.acts}')
    vm.acts.clear(); vm.time = 6000; vm.aslot[(10, S.SL_KSEEN)] = 0; vm.run_script('sai_melee_tick')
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
    # 아군 = 플레이어 + 3 + 대역 = 5, 적 = 6 → 아군 45%, 적 55%(몸을 숨기지 않은 경우: rtc_ag·rtc_dec -1)
    c = {k: vm.aslot[(k, S.S_COURAGE)] for k in [10, 12, 15, 30, 31, 36]}
    check(c[10] == 5000 + (45 - 50) * S.MORALE_K + S.MORALE_LEAD and c[12] == 5000 + (45 - 50) * S.MORALE_K + S.MORALE_LEAD, f'③ 아군 45% + 지휘관(플레이어) 20 m 안 {c}')
    check(c[31] == 5000 + 5 * S.MORALE_K + S.MORALE_LEAD and c[30] == 5000 + 5 * S.MORALE_K and c[36] == 5000 + 5 * S.MORALE_K + S.MORALE_LEAD,
          f'③ 적 55%, 지휘관 자신은 보너스 없음, 도주 중인 병사도 받음 {c}')
    check(c[15] == 5000 and (1, S.S_COURAGE) not in vm.aslot, '③ 대역·플레이어는 바꾸지 않음')
    vm.aslot[(10, S.S_COURAGE)] = 19990; vm.run_script('sai_morale_tick')
    check(vm.aslot[(10, S.S_COURAGE)] == 20000, '③ 용기 상한 20000')
    vm.leaders = {}; vm.aslot[(10, S.S_COURAGE)] = -19990; vm.run_script('sai_morale_tick')
    check(vm.aslot[(10, S.S_COURAGE)] == -20000, f'③ 용기 하한 -20000 {vm.aslot[(10, S.S_COURAGE)]}')
    # 자유 카메라: 플레이어 몸은 지면 50 m 밑에 숨고 대역(15)이 곁에 선다
    def freecam(down=False):
        g = fresh(); vm.mult = 100; g.update(rtc_ag=1, rtc_dec=15); vm.body[1].o = [0.0, 0.0, -50.0]; agent(vm, 15, 0, 0, 0, troop='trp_rtc_decoy')
        for k in range(4):
            agent(vm, 10 + k, 0, k, 1)
        for k in range(6):
            agent(vm, 30 + k, 1, k, 40)
        vm.leaders = {0: 1, 1: 30}; vm.dead.update({15} if down else ()); vm.run_script('sai_morale_tick'); return vm.aslot[(10, S.S_COURAGE)]
    c = freecam(); check(c == (45 - 50) * S.MORALE_K + S.MORALE_LEAD == 20, f'③ 자유 카메라: 숨긴 몸은 세지 않고 지휘관 거리는 대역으로 {c}')
    c = freecam(True); check(c == (45 - 50) * S.MORALE_K, f'③ 대역이 쓰러졌으면 몸을 그대로 셈 {c}')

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
    check(len(vm.scripted) == 8 and all(d[1] == 'attack' and d[2] == 1 for d in vm.scripted.values()), f'② 둘째 프레임: 자리 8명에게 지정 목적지 {len(vm.scripted)}')
    vm.hp[100] = 20; vm.dead.add(110); vm.run_ok(vm.scripts['cf_sai_belfry'])
    check(vm.aslot[(100, S.S_BX)] == 0 and vm.aslot[(100, S.SL_TOWER)] == 1 and 100 in vm.cleared and g['belfry_num_slots_positioned'] == 6,
          f'② 체력 20% 병사는 빼고(다시 넣지 않음), 죽은 병사 자리와 함께 빈 자리 2 {g["belfry_num_slots_positioned"]}')
    vm.mtimer = 11; vm.run_ok(vm.scripts['cf_sai_belfry'])
    newly = sorted(k for k in (120, 121, 122) if vm.aslot.get((k, S.S_BX), 0))
    check(newly == [120, 121] and vm.aslot.get((100, S.S_BX), 0) == 0, f'② 10초 뒤: 탄 떨어진 궁병이 빈 자리 2개 {newly}')
    g['belfry_positioned'] = 3; vm.orders.clear(); vm.cleared.clear(); vm.aslot.update({(101, S.SL_KEEP): 9, (102, S.SL_ROT): 9, (103, S.SL_SARCH): 1})
    ok = vm.run_ok(vm.scripts['cf_sai_belfry'])
    check(ok and vm.orders == [('order', 1, 9, 2)] and len(vm.cleared) == len(vm.body)
          and not any(vm.aslot.get((k, s), 0) for k in vm.body for s in (S.SL_KEEP, S.SL_ROT, S.SL_SARCH)), f'② 탑이 닿으면 모두 풀고 공격측 돌격, 성공 {vm.orders}')
    g['last_belfry_object_pos'] = 10
    check(not vm.run_ok(vm.scripts['cf_sai_belfry']), '② 공성탑이 없는 장면은 실패')
    # 남은 도보 공격측 병사가 모두 다쳤으면 20초 뒤에만 다시 받는다
    def ram(hurt, well, mtimer, frames):
        g = fresh(); vm.mult = 100; g.update(attacker_team=1, attacker_team_2=3, belfry_positioned=0, last_belfry_object_pos=12)
        vm.scene_slot[10] = 77; vm.props[77] = tower; vm.mtimer = mtimer
        for k in range(hurt + well):
            agent(vm, 100 + k, 1, k, -20, items=[SWORD], wield=SWORD, div=0, hp=30 if k < hurt else 100)
        hist = []
        for _ in range(frames):
            vm.run_ok(vm.scripts['cf_sai_belfry']); hist.append(sum(1 for k in vm.body if vm.aslot.get((k, S.S_BX), 0)))
        return hist
    hist = ram(10, 0, 25, 4); check(hist[2:] == [8, 8], f'② 남은 병사가 모두 다쳤으면 20초 뒤 다시 받음 {hist}')
    hist = ram(10, 0, 11, 4); check(hist[2:] == [0, 0], f'② 20초 전에는 다친 병사를 받지 않음 {hist}')
    got = []
    for t in (20, 21):                # 탄이 남은 궁병은 방패·보병 대형·탄 떨어진 궁병 단계에 들지 않는다
        ram(0, 0, t, 0); agent(vm, 120, 1, 0, -24, items=[BOW], wield=BOW, ammo=10, div=1); vm.aclass[120] = 1
        vm.run_ok(vm.scripts['cf_sai_belfry']); got.append(vm.aslot.get((120, S.S_BX), 0) != 0)
    check(got == [False, True], f'② 20초 뒤: 아무나 빈 자리에 {got}')
    got = []
    for well in (3, 8):              # 다친 10명은 이미 빠진 상태(표시 1). 번호가 앞이어도 다치지 않은 병사가 먼저 앉는다
        ram(10, well, 25, 0); vm.aslot.update({(100 + k, S.SL_TOWER): 1 for k in range(10)}); vm.run_ok(vm.scripts['cf_sai_belfry'])
        seat = [k for k in sorted(vm.body) if vm.aslot.get((k, S.S_BX), 0)]; got.append((sum(k >= 110 for k in seat), sum(k < 110 for k in seat)))
    check(got == [(3, 5), (8, 0)], f'② 다치지 않은 병사가 있으면 그 병사가 먼저 {got}')

    # 공성탑 트리거 조건: 켜면 새 배정, 끄면 원본
    g = fresh(); g.update(attacker_team=1, attacker_team_2=3, belfry_positioned=3, last_belfry_object_pos=12)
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
    check(all(vm.scripted[k][2] == 0 for k in held), f'⑥ 공격측 제자리 인자 0 {vm.scripted.get(200)}')
    vm.dead.update({210, 211, 212}); vm.run_script('sai_sarch_tick')
    check(all(k not in vm.scripted and vm.aslot[(k, S.SL_SARCH)] == 0 for k in held), '⑥ 수비가 약해지면 풀어 오르게 함')
    vm.dead.clear(); vm.run_script('sai_sarch_tick'); vm.ammo[200] = 0; vm.run_script('sai_sarch_tick')
    check(200 not in vm.scripted and 201 in vm.scripted, '⑥ 탄이 떨어진 궁병은 풂')
    vm.teams.update({k: 1 for k in (200, 201, 202, 203)}); vm.cleared.clear(); vm.run_script('sai_sarch_tick')
    check(vm.cleared == [], '⑥ 플레이어 팀 궁병은 건드리지 않음')

    def assault():
        """⑥ 공격측 장면: 플레이어는 공격측(팀 1), AI 공격측은 팀 3, 성벽 위(6 m)에 수비 4명."""
        g = fresh(); vm.mult = 100
        agent(vm, 1, 1, -80, -80); vm.allyset = {1, 3}
        for k in range(4):
            agent(vm, 210 + k, 0, k, 30, z=6.0, items=[SWORD], wield=SWORD); vm.defenders.add(210 + k)
        return g
    g = assault(); agent(vm, 300, 3, 0, 0, z=3.0, items=[BOW, SWORD], wield=SWORD, ammo=12); vm.run_script('sai_sarch_tick')
    check(300 not in vm.scripted and vm.aslot.get((300, S.SL_SARCH), 0) == 0, f'⑥ 근접 무기를 든 공격측 병사는 묶지 않음 {vm.scripted.get(300)}')
    g = assault(); agent(vm, 300, 3, 0, 0, z=3.0, items=[BOW, SWORD], wield=BOW, ammo=12); vm.run_script('sai_sarch_tick')
    was = 300 in vm.scripted; vm.wield[(300, 0)] = SWORD; vm.run_script('sai_sarch_tick')
    check(was and 300 in vm.cleared and vm.aslot[(300, S.SL_SARCH)] == 0, f'⑥ 엄호하던 병사가 근접 무기로 바꾸면 풂 {vm.cleared}')
    g = assault(); agent(vm, 300, 3, 0, 0, items=[BOW, JAV, SWORD], wield=BOW, ammo=0, thrown=3); vm.run_script('sai_sarch_tick')
    check(300 not in vm.scripted, f'⑥ 화살이 떨어지고 투창만 남은 공격측 병사는 묶지 않음 {vm.scripted.get(300)}')
    # 공성탑을 미는 병사와 도주 중인 병사
    g = assault(); agent(vm, 200, 3, 0, 0, items=[BOW], wield=BOW, ammo=10); agent(vm, 201, 3, 1, 0, items=[BOW], wield=BOW, ammo=10)
    vm.aslot.update({(200, S.S_BX): -600, (201, S.S_ROUT): 1}); vm.run_script('sai_sarch_tick')
    check(200 not in vm.scripted and vm.aslot.get((200, S.SL_SARCH), 0) == 0, f'⑥ 공성탑 미는 자리를 받은 병사는 묶지 않음 {vm.scripted.get(200)}')
    check(201 not in vm.scripted and vm.aslot.get((201, S.SL_SARCH), 0) == 0, f'⑥ 도주 중인 공격측 병사는 묶지 않음 {vm.scripted.get(201)}')
    g = assault(); agent(vm, 200, 3, 0, 0, items=[BOW], wield=BOW, ammo=10); agent(vm, 201, 3, 1, 0, items=[BOW], wield=BOW, ammo=10); vm.run_script('sai_sarch_tick')
    was = sorted(vm.scripted); vm.aslot.update({(200, S.S_BX): -600, (201, S.S_ROUT): 1}); vm.run_script('sai_sarch_tick')
    check(was == [200, 201] and 201 in vm.cleared and vm.aslot[(201, S.SL_SARCH)] == 0, f'⑥ 엄호 중 도주하면 풂 {vm.cleared}')
    check(was == [200, 201] and 200 not in vm.cleared and vm.aslot[(200, S.SL_SARCH)] == 0, f'⑥ 엄호 중 미는 자리를 받으면 표시만 지움 {vm.cleared} {vm.aslot[(200, S.SL_SARCH)]}')
    g = assault(); g.update(rtc_ag=1, rtc_dec=15); vm.body[1].o = [0.0, 0.0, -50.0]; agent(vm, 15, 1, 0, 0, troop='trp_rtc_decoy'); vm.dead.update({212, 213})
    for k in range(4):
        agent(vm, 200 + k, 3, k, 0, items=[BOW], wield=BOW, ammo=10)
    vm.run_script('sai_sarch_tick')          # 공격 = 궁병 4 + 대역 = 5(숨긴 몸까지 세면 6) → 수비 2명이 40%
    check(sorted(vm.scripted) == [200, 201, 202, 203], f'⑥ 수비 강도 집계에서 숨긴 몸을 뺌 {sorted(vm.scripted)}')
    # 엄호 중에 공성탑이 닿으면 지정 모드와 함께 표시도 비워, 조건이 맞는 궁병은 다음 판정에 다시 엄호한다
    g = assault(); agent(vm, 200, 3, 0, 0, items=[BOW], wield=BOW, ammo=10); vm.run_script('sai_sarch_tick'); st = [(200 in vm.scripted, vm.aslot.get((200, S.SL_SARCH), 0))]
    g.update(attacker_team=1, attacker_team_2=3, belfry_positioned=3, last_belfry_object_pos=12); vm.run_ok(vm.scripts['cf_sai_belfry'])
    st.append((200 in vm.scripted, vm.aslot.get((200, S.SL_SARCH), 0))); vm.run_script('sai_sarch_tick'); st.append((200 in vm.scripted, vm.aslot.get((200, S.SL_SARCH), 0)))
    check(st == [(True, 1), (False, 0), (True, 1)], f'② 탑이 닿으면 병사 AI 슬롯도 비움 {st}')
    # 수비측 복귀
    g = fresh(); vm.mult = 100
    agent(vm, 1, 1, -80, -80); vm.teams[1] = 1; vm.allyset = {1, 3}
    ep = TR.Pos(); ep.o = [10.0, 10.0, 6.0]; vm.eps[41] = ep
    agent(vm, 230, 0, 0, 0, items=[BOW], wield=BOW, ammo=10); vm.defenders.add(230)
    vm.aslot.update({(230, S.S_SARCH_ON): 1, (230, S.S_SARCH_AT): 1, (230, S.S_SARCH_EP): 41})
    agent(vm, 240, 1, -40, -40, wield=SWORD)
    vm.run_script('sai_sarch_tick')
    check(vm.scripted.get(230) == ((10.0, 10.0, 6.0), 'attack', 0) and vm.aslot[(230, S.SL_SARCH)] == 2, f'⑥ 수비 궁병이 자리를 비움: 진입점으로 {vm.scripted.get(230)}')
    vm.body[230].o = [9.0, 9.0, 6.0]; vm.run_script('sai_sarch_tick')
    check(230 not in vm.scripted and vm.aslot[(230, S.SL_SARCH)] == 0, '⑥ 3 m 안에 오면 풂')
    vm.run_script('sai_sarch_tick')
    check(230 not in vm.scripted, '⑥ 자리에 있으면 그대로')
    vm.body[230].o = [0.0, 0.0, 0.0]; vm.body[240].o = [0.0, 3.0, 0.0]; vm.run_script('sai_sarch_tick')
    check(230 not in vm.scripted, '⑥ 적이 5 m 안이면 돌아가지 않음')
    vm.body[240].o = [-40.0, -40.0, 0.0]; vm.run_script('sai_sarch_tick'); vm.body[240].o = [0.0, 3.0, 0.0]; vm.run_script('sai_sarch_tick')
    check(230 not in vm.scripted and vm.aslot[(230, S.SL_SARCH)] == 0, '⑥ 돌아가다 적이 붙으면 풂')

    def garrison(**kw):
        """⑥ 수비측 장면: 진입점 (10, 10, 6)에서 14 m 떨어진 AI 수비 궁병 230, 5 m 안에 적 없음."""
        g = fresh(); vm.mult = 100
        agent(vm, 1, 1, -80, -80); vm.allyset = {1, 3}; vm.eps[41] = ep
        agent(vm, 230, 0, 0, 0, **kw); vm.defenders.add(230)
        vm.aslot.update({(230, S.S_SARCH_ON): 1, (230, S.S_SARCH_AT): 1, (230, S.S_SARCH_EP): 41})
        agent(vm, 240, 1, -40, -40, wield=SWORD)
        return g
    g = garrison(items=[BOW], wield=BOW, ammo=10); vm.aslot[(230, S.S_ROUT)] = 1; vm.run_script('sai_sarch_tick')
    check(230 not in vm.scripted and vm.aslot.get((230, S.SL_SARCH), 0) == 0, f'⑥ 도주 중인 수비 궁병은 진입점으로 보내지 않음 {vm.scripted.get(230)}')
    g = garrison(items=[BOW], wield=BOW, ammo=10); vm.run_script('sai_sarch_tick'); was = vm.aslot.get((230, S.SL_SARCH))
    vm.aslot[(230, S.S_ROUT)] = 1; vm.run_script('sai_sarch_tick')
    check(was == 2 and vm.aslot[(230, S.SL_SARCH)] == 0 and vm.cleared == [230], f'⑥ 돌아가던 수비 궁병이 도주하면 풂 {vm.cleared}')
    g = garrison(items=[BOW, JAV, SWORD], wield=BOW, ammo=0, thrown=3); vm.run_script('sai_sarch_tick')
    check(230 not in vm.scripted, f'⑥ 화살이 떨어진 수비 궁병은 진입점으로 보내지 않음 {vm.scripted.get(230)}')
    got = {}
    for at in ((4, 0), (0, 0)):
        g = garrison(items=[BOW, XBOW, ARROWS, BOLTS], wield=BOW); vm.ammo_at.update({(230, 2): at[0], (230, 3): at[1]})
        vm.run_script('sai_sarch_tick'); got[at] = 230 in vm.scripted
    check(got == {(4, 0): True, (0, 0): False}, f'⑥ 활과 쇠뇌를 함께 가진 수비 궁병: 한쪽 탄만 남아도 돌아간다 {got}')
    check('store_application_time :l20' not in vm.scripts['sai_sarch_tick'], '⑥ 스크립트에 쓰지 않는 시각 읽기가 없음')

    # 주기 스크립트는 reg0~reg3을 그대로 둔 채 끝난다
    g = fresh(); vm.mult = 100; got = {}
    agent(vm, 10, 0, 0, 0, items=[BOW, SWORD], wield=BOW, ammo=5); agent(vm, 20, 1, 0, 6, items=[SWORD], wield=SWORD)
    for n in ('sai_lock_tick', 'sai_keep_tick', 'sai_wall_tick', 'sai_melee_tick', 'sai_sarch_tick'):
        vm.regs.update({0: 7, 1: 7, 2: 7, 3: 7}); vm.run_script(n); got[n] = [vm.regs[k] for k in range(4)]
    check(all(x == [7, 7, 7, 7] for x in got.values()), f'주기 스크립트 다섯 개: 부른 뒤 reg0~reg3이 그대로 {got}')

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
    # ①④⑤⑦⑧③과 ⑥의 조건을 함께 실행한다
    g = fresh(); g['rtc_dep'] = 0; g['g_option_routing'] = 0
    sc = [c for h, c, s in mst_triggers(mod, 'mst_castle_attack_walls_ladder')[-6:]][5]
    seven = conds[1:7] + [sc]
    check(all(vm.run_ok(c) for c in seven), '조건: 기본이면 일곱 개 모두 돈다')
    g['sai_lock_cm'] = 0
    check(not any(vm.run_ok(c) for c in seven), '조건: 첫 전투 시작 전(sai_lock_cm 0)에는 일곱 개 모두 돌지 않음')
    g['sai_lock_cm'] = 400; g['rtc_dep'] = 2
    check(not vm.run_ok(conds[6]) and not vm.run_ok(sc), '조건: 배치 중에는 사기·공성 궁병도 돌지 않음')
    g['rtc_dep'] = 1
    check(not vm.run_ok(sc), '조건: 배치 대기 중에는 공성 궁병도 돌지 않음')
    g['rtc_dep'] = 0; got = []
    for k, c in (('morale', conds[6]), ('sarch', sc)):
        g[S.OFF[k]] = 1; got.append(vm.run_ok(c)); g[S.OFF[k]] = 0; got.append(vm.run_ok(c))
    check(got == [False, True, False, True], f'조건: 사기·공성 궁병을 끄면 돌지 않음 {got}')
    return vm


def mst_belfry_cond(mod):
    return [c for h, c, s in mst_triggers(mod, S.TOWER_MST) if c == S.BELFRY_COND][0]


def mo_buttons(ld):
    """모드 옵션 불러오기 블록(기호 줄)의 게임 버튼 자리 {이름: (x, y)}: 버튼을 만든 뒤 첫 자리 정하기 앞에 마지막으로 둔 x·y."""
    at, out, made = {}, {}, []
    for s in ld:
        t = s.split()
        if t[0] == 'create_game_button_overlay':
            made.append(t[1])
        elif t[0] in ('position_set_x', 'position_set_y') and t[1] == '1':
            at[t[0][-1]] = t[2]
        elif t[0] == 'overlay_set_position' and t[2] == '1' and t[1] in made and t[1] not in out:
            out[t[1]] = (int(at['x']), int(at['y']))
    return out


def apart(btns):
    """게임 버튼은 가운데 기준 너비가 약 140이라, 같은 줄(y 차 40 미만)이면 x 차 150 이상이어야 한다."""
    p = list(btns.values())
    return all(abs(a[1] - b[1]) >= 40 or abs(a[0] - b[0]) >= 150 for k, a in enumerate(p) for b in p[:k])


def title_gap(ovl):
    """설정 화면의 카드 제목(글 y - 4 = 아이콘 아래 끝)과 그 카드 맨 위 줄(체크 상자, 숫자 상자)의 y 차 가운데 작은 값."""
    title = {t: next(o['pos'][1] for o in ovl.values() if o['kind'] == 'create_text_overlay' and o['text'] == dict(S.TEXTS)[t]) for t in ('h_feat', 'h_num')}
    top = {t: max(o['pos'][1] for o in ovl.values() if o['kind'] == k) for t, k in (('h_feat', 'create_check_box_overlay'), ('h_num', 'create_number_box_overlay'))}
    return min(title[t] - 4 - top[t] for t in title)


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
    boxes = [s for s in tr[-60.0] if s.startswith('create_number_box_overlay')]
    check(boxes == ['create_number_box_overlay sai_ui_n0 2 11', 'create_number_box_overlay sai_ui_n1 4 21', 'create_number_box_overlay sai_ui_n2 0 201'], f'숫자 상자 범위 2~10, 4~20, 0~200 {boxes}')
    check(all(f'기본 {d}, {lo}~{hi})' in dict(S.TEXTS)[f'n_{k}'] for k, d, lo, hi in S.NUMS), '수치 문구에 기본값과 범위')
    texts = [o['text'] for o in vm.ovl.values() if o['kind'] == 'create_text_overlay']
    check(all(vm.text(S.Q[f'f_{k}']) in texts for k in S.FEATS) and vm.text(S.Q['note']) in texts, '불러오기: 기능 이름 8개와 안내')
    t = dict(S.TEXTS)['note']
    check('근접 전환 거리 + 2 m' in t, '안내: 물러나기 거리 규칙이 들어 있음')
    check(max(len(x) for x in re.split(r'[\^:?{}]', t)) <= 30, '안내: 각 줄이 30자 이하')
    # 여러 줄 글은 자리 y가 마지막 줄의 아래 끝이고 위로 쌓인다(크기 1000에서 줄 간격 18). 위는 수치 카드(y 306), 아래는 엔진 알림 구역(y 190)
    n = t.split(':')[-1].rstrip('}').count('^') + 1
    npos = next(o.get('pos') for o in vm.ovl.values() if o['text'] == vm.text(S.Q['note']))
    check(npos == (66, 206) and 206 + 6 * 0.85 >= 190 and 206 + (18 * n + 1) * 0.85 <= 306, f'안내: 수치 카드와 알림 구역 사이 {npos} {n}줄')
    btn = sorted(o['pos'] for o in vm.ovl.values() if o['kind'] == 'create_game_button_overlay')
    check(btn == [(160, 24), (840, 24)], f'버튼: 기본값·완료 {btn}')
    check(any(o['kind'] == 'create_text_overlay' and o['text'] == 'qstr_dpl_r_esc' and o.get('pos') == (500, 34) for o in vm.ovl.values()), '하단 바: Esc 안내 글(버튼 이름과 같은 완료) (500, 34)')
    poss = [o['pos'] for o in vm.ovl.values() if 'pos' in o and o['kind'] in ('create_check_box_overlay', 'create_number_box_overlay')]
    check(len(set(poss)) == len(poss) == 11, '체크 상자·숫자 칸 11개, 자리가 겹치지 않음')
    # 카드 제목·아이콘(y 아래 끝)과 첫 줄 사이가 24 이상 떨어져야 한다(첫 줄이 제목 밑에 깔리지 않게).
    check(title_gap(vm.ovl) >= 24, f'설정: 카드 제목과 첫 줄이 떨어짐 {title_gap(vm.ovl)}')
    low = {k: {**o, 'pos': (o['pos'][0], o['pos'][1] - 24)} if o['text'] in (vm.text(S.Q['h_feat']), vm.text(S.Q['h_num'])) else o for k, o in vm.ovl.items()}
    check(title_gap(low) < 24, f'설정: 제목을 24 내리면 걸림 {title_gap(low)}')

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

    def redraw():
        vm.ovl = {}; vm.nov = 0; vm.started.clear(); vm.exec(tr[-60.0])
    kept = lambda: vm.g[S.OFF['wall']] == 1 and vm.g[S.NV['lock']] == 2  # noqa: E731
    check(vm.ovl[vm.g['sai_ui_reset']].get('overlay_set_color') == 0xAA2200, '기본값 글자는 붉은색')
    vm.g.update({S.OFF['wall']: 1, S.NV['lock']: 2}); redraw(); ev('sai_ui_reset', 0)
    check(kept() and vm.g.get('sai_ui_ask') == 1 and vm.started == [S.SET], '기본값을 누르면 값은 그대로이고 확인 상태')
    redraw(); kd = [o['kind'] for o in vm.ovl.values()]
    check(not {'create_check_box_overlay', 'create_number_box_overlay', 'create_game_button_overlay'} & set(kd) and kd.count('create_image_button_overlay') == 2
          and vm.regs.get(40) == 1, '확인 상태: 체크 상자·숫자 상자·게임 버튼을 만들지 않음')
    ev('sai_ui_done', 0)
    check(kept() and vm.g.get('sai_ui_ask') == 0 and vm.started == [S.SET], '취소 → 값 그대로, 평소 상태')
    redraw(); ev('sai_ui_reset', 0); redraw(); ev('sai_ui_reset', 0)
    check(all(vm.g[v] == 0 for v in [*S.OFF.values(), *S.NV.values()]) and vm.g.get('sai_ui_ask') == 0 and vm.started == [S.SET], '확인 → 모두 0, 평소 상태')
    vm.g['sai_ui_ask'] = 1; vm.clicked = {1}; vm.started.clear(); vm.exec(tr[-61.0])
    check(vm.g['sai_ui_ask'] == 0 and vm.started == [S.SET], '확인 상태의 Esc → 평소 상태')
    for typed, want, why in ((9, 5, 'Esc: 숫자 상자의 값을 저장하고 모드 옵션으로'), (99, 6, 'Esc: 범위 밖 값은 잘라 저장')):
        vm.clicked = set(); vm.g['sai_ui_ask'] = 0; vm.g[S.NV['lock']] = 0; redraw()
        vm.ovl[vm.g['sai_ui_n0']]['overlay_set_val'] = typed; vm.clicked = {1}; vm.exec(tr[-61.0])
        check(vm.g[S.NV['lock']] == want and vm.started == [S.MODOPT], why)
    vm.clicked = set(); redraw()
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
    check(mo[-62.0][2:7] == ['try_begin', 'eq :l0 sai_ui_open', 'assign sai_ui_ask 0', f'start_presentation {S.SET}', 'end_try'], '모드 옵션: 버튼 분기')
    others = [x.split()[1] for x in ld if x.startswith('create_game_button_overlay')]
    xs = []
    for j, x in enumerate(ld):
        if x.startswith('create_game_button_overlay'):
            xs.append((ld[j + 1], ld[j + 2]))
    check(len(set(xs)) == len(xs), f'모드 옵션 버튼 자리가 겹치지 않음 {others}')
    # 다른 모드가 다른 방식으로 놓는 버튼(기사단 요새·전장 지휘·Pendor 기능·완료·Pendor Tweaks)과도 떨어져 있어야 한다.
    # 게임 버튼은 가운데 기준 너비가 약 140이므로 같은 줄(y 차 40 미만)이면 x 차 150 이상.
    b = mo_buttons(ld)
    check(len(b) == 6 and apart(b), f'모드 옵션: 읽은 버튼 여섯 개가 서로 떨어짐 {b}')
    check(not apart({**b, 'sai_ui_open': (250, 680)}), '모드 옵션: 버튼을 옆 버튼에 붙이면 걸림')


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
        check(refuses(mutated(lambda d: bump(d, 'game_start', ['agent_set_slot reg0 1310 1']), 'slot2'), '슬롯 1310'), '에이전트 슬롯 1310을 이미 쓰면 멈춤')
        check(refuses(mutated(lambda d: bump(d, 'game_start', ['team_set_slot 0 150 1']), 'tslot'), '슬롯 150'), '팀 슬롯 150을 이미 쓰면 멈춤')
        check(refuses(mutated(lambda d: bump(d, 'game_start', ['team_set_slot 0 240 1']), 'tslot2'), '슬롯 240'), '팀 슬롯 240을 이미 쓰면 멈춤')

        # 화면·메뉴·단순 트리거·지도 트리거·대화가 병사 AI 슬롯을 쓰는 입력
        amod = type('M', (), {})(); amod.kinds = dict(H.pi.KINDS); amod.N = N
        AG = H.assemble(['agent_set_slot reg0 1303 1'], amod, 't'); TM = H.assemble(['team_set_slot 0 150 1'], amod, 't')
        m0 = H.Module(SRC, N); menu0 = N['menu'][0]; ntr = len(m0.triggers())
        dlg0 = next(n for n, hits in m0.dialogs().items() if len(hits) == 1)

        def in_prsnt(extra):
            def fn(d):
                L = read_lines(os.path.join(d, 'presentations.txt'))
                k = next(i for i, x in enumerate(L) if x.split()[:1] == ['prsnt_game_credits'])
                t = L[k + 1].split(); ops, _ = parse_block(t, 1)
                L[k + 1] = f'{t[0]}  ' + ' '.join(block_tokens(ops + extra)) + ' '
                write_lines(os.path.join(d, 'presentations.txt'), L)
            return fn

        def splice(target, part):
            return lambda d: H.apply(d, [dict(kind='splice', target=target, part=part, at=0, cut=0, ops=AG)])

        def in_trigger(d):
            H.apply(d, [dict(kind='trigger_append', key='t', slot='t', head=['1.000000', '0.000000', '0.000000'], cond=[], cons=AG)])

        def skip_dialog(d):
            L = read_lines(os.path.join(d, 'conversation.txt')); L[2] = 'x' + L[2]; write_lines(os.path.join(d, 'conversation.txt'), L)
        check(refuses(mutated(in_prsnt(AG), 'c5p'), 'presentation prsnt_game_credits (-60.000000): agent 슬롯 1303'), '화면이 에이전트 슬롯 1303을 쓰면 멈춤')
        check(refuses(mutated(in_prsnt(TM), 'c5q'), 'presentation prsnt_game_credits (-60.000000): team 슬롯 150'), '화면이 팀 슬롯 150을 쓰면 멈춤')
        check(refuses(mutated(splice(f'menu:{menu0}', 'head'), 'c5m'), f'menu {menu0}: agent 슬롯 1303'), '메뉴가 에이전트 슬롯 1303을 쓰면 멈춤')
        check(refuses(mutated(splice('simple:0', 'ops'), 'c5s'), 'simple_trigger 0: agent 슬롯 1303'), '단순 트리거가 에이전트 슬롯 1303을 쓰면 멈춤')
        check(refuses(mutated(in_trigger, 'c5t'), f'trigger {ntr}: agent 슬롯 1303'), '지도 트리거가 에이전트 슬롯 1303을 쓰면 멈춤')
        check(refuses(mutated(splice(f'dlg:{dlg0}', 'cond'), 'c5d'), f'dialog {dlg0} (줄 '), '대화가 에이전트 슬롯 1303을 쓰면 멈춤')
        check(refuses(mutated(skip_dialog, 'c5x'), '읽은 대화 줄'), '대화 줄을 건너뛰게 되면 멈춤')

        def unname(old):
            def fn(d):
                L = read_lines(os.path.join(d, 'variables.txt')); L[L.index(old)] = 'sai_test_none'; write_lines(os.path.join(d, 'variables.txt'), L)
            return fn
        check(refuses(mutated(unname('rtc_dec'), 'nodec'), 'rtc_dec'), '전장 지휘 변수(대역)가 없으면 멈춤')

        def relabel(f, old):
            def fn(d):
                p = os.path.join(d, f); L = read_lines(p)
                k = next(i for i, x in enumerate(L) if x.split()[:1] == [old]); L[k] = L[k].replace(old, old[:5] + 'sai_none', 1); write_lines(p, L)
            return fn
        check(refuses(mutated(relabel('quick_strings.txt', 'qstr_dpl_r_esc'), 'noesc'), '외교 문구 없음: qstr_dpl_r_esc'), 'Esc 안내 문자열이 없으면 멈춤')
        check(refuses(mutated(relabel('meshes.txt', 'mesh_oso_popup'), 'nopop'), '확인 창 메시 없음: mesh_oso_popup'), '확인 창 메시가 없으면 멈춤')

        real = H.Module.mission_triggers

        def broken(self, m):
            if m == 'mst_lead_charge':
                raise ValueError('시험')
            return real(self, m)
        H.Module.mission_triggers = broken
        try:
            ok = refuses(SRC, 'mst_lead_charge: 전투 트리거를 읽지 못해')
        finally:
            H.Module.mission_triggers = real
        check(ok, '템플릿을 읽지 못하면 멈춤')
        for key, why, name in (('SHOOTER_COND', 'pandol 사격 AI 조건을 건 곳이 다르다', '사격 AI 조건을 못 걸면 멈춤'),
                               ('EXCH_COND', 'pandol 무기 교체 끼움을 건 곳이 다르다', '무기 교체 끼움을 못 걸면 멈춤')):
            keep = getattr(S, key); setattr(S, key, ['!eq sai_no_such_var 0'])
            try:
                ok = refuses(SRC, why)
            finally:
                setattr(S, key, keep)
            check(ok, name)
        check(refuses(mutated(unname('attacker_team'), 'novar'), '원본 변수 없음: attacker_team'), '원본 변수가 없으면 멈춤')

        def crowd(d):
            p = os.path.join(d, 'variables.txt'); L = [x for x in read_lines(p) if x.strip()]
            write_lines(p, L + [f'sai_test_{k}' for k in range(3101 - len(L))] + [''])
        check(refuses(mutated(crowd, 'vars'), '변수 3101개가 base 3100를 넘는다'), '변수가 base 3100을 넘으면 멈춤')

        def nomst(d):
            p = os.path.join(d, 'mission_templates.txt'); L = read_lines(p)
            k = next(i for i, x in enumerate(L) if x.split()[:1] == ['mst_bandit_lair']); L[k] = L[k].replace('mst_bandit_lair', 'mst_sai_none', 1); write_lines(p, L)
        check(refuses(mutated(nomst, 'nomst'), '원본 전투 템플릿 없음: mst_bandit_lair'), '원본 전투 템플릿이 없으면 멈춤')
        keep = S.TEXTS; S.TEXTS = [*keep[:-1], ('done', '완료\u2026')]
        try:
            ok = refuses(SRC, '글꼴에 없는 문자')
        finally:
            S.TEXTS = keep
        check(ok, '글꼴에 없는 문자가 있으면 멈춤')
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
