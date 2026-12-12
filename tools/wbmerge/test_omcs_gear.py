"""OMCS 지휘관 장비(P27) 시험. py -I -X utf8 test_omcs_gear.py [16단계 출력]

후보 목록(따로 쓴 계산과 무작위 비교), 값·접두사·요구 능력치·상한, 구입·지급·벗기기(총량 보존), 창고 한도, 실패하면 무변경, 계급 장비, 평가, 화면, 변이."""
import json
import os
import random
import shutil
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, '..', 'pctf'))
import test_omcs_core as TC  # noqa: E402
import test_omcs_cmd as TM  # noqa: E402
import test_omcs_army as TA  # noqa: E402
import test_oso as TO  # noqa: E402
import oso_patch as O  # noqa: E402
import omcs_patch as P  # noqa: E402
import omcs_core as C  # noqa: E402
import omcs_cmd as M  # noqa: E402
import omcs_army as A  # noqa: E402
import omcs_gear as G  # noqa: E402
import omcs_ui as U  # noqa: E402
import omcs_ui_cmd as K  # noqa: E402
import imods as IM  # noqa: E402
import phase0_audit as pa  # noqa: E402

bad, quiet, MASK, DIFF, IT = [], [False], {}, {}, TM.ITEMS
CAPS = [3000, 8000, 15000, 30000, 0]


def check(c, m):
    if not c:
        bad.append(m)
        if not quiet[0] and len(bad) <= 40:
            print('  실패:', m)


def load(d):
    vm = TC.VM(d); TM.load_items(d, vm)
    for i, t in enumerate([x.split() for x in TO.read_lines(os.path.join(d, 'item_kinds1.txt')) if x.split()[:1] and x.split()[0].startswith('itm_')]):
        k = 4 + 2 * int(t[3]); MASK[i] = int(t[k + 3]); DIFF[i] = int(t[k + 9])
        # 화살·볼트·투척은 수량이 있다
        a, b, c, _ = IT[i]; IT[i] = (a, b, c, 30 if a in (5, 6, 10) else 1)
    vm.mask, vm.diff = MASK, DIFF
    return vm


class W:
    """지휘관 0: 계급 r, 장비 빈 상태, 창고 2쪽(자리 96 x 2), 예산 넉넉."""
    def __init__(self, vm, rank=4, pages=2):
        self.vm = vm; w = self.w = TM.world(vm); vm.items = IT; vm.mask, vm.diff = MASK, DIFF; self.t = w.c0; w.c(0, 0, 1); w.c(0, C.C_RANK, rank); w.c(0, C.C_ORDER, w.kn); self.rank = rank
        vm.s('omcs_budget', 10 ** 8); vm.s('omcs_wk_out', 0); vm.s('omcs_remote', 0); vm.s('oso_suspended', 0); vm.s('oso_lv_storage', pages); vm.run('oso_storage_pages'); self.pg = vm.regs[0]; self.stores = [vm.trp[x] for x in O.STORES[:self.pg]]; self.pl = vm.trp['trp_player']
        vm.run('omcs_rc_stats', 0, rank); vm.inv = {(self.pl, 50): [1, 0, 1]}; vm.inv_free = {}
        self.sel(0)
        for k in ('src', 'page', 'mod'):
            vm.s('omcs_gr_' + k, 0)
        vm.s('omcs_gr_pick', -1); vm.s('omcs_gr_kind', 0); vm.msgs = []

    def s(self, **kw):
        for k, v in kw.items():
            self.vm.s('omcs_gr_' + k, v)

    def sel(self, k):
        self.vm.run('omcs_gear_sel', 0, k)

    def at(self, k):
        x = self.vm.inv.get((self.t, k)); return x and tuple(x)

    def wear(self, k, it, im=0, n=None):
        self.vm.inv[(self.t, k)] = [it, im, IT[it][3] if n is None else n]

    def all(self):      # 지휘관·창고·플레이어가 가진 장비 전부
        return sorted((x[0], x[1], x[2]) for k, x in self.vm.inv.items())

    def snap(self):
        return dict(self.vm.vars), {k: list(x) for k, x in self.vm.inv.items()}

    def fill(self):
        for t in self.stores:
            for k in range(10, 106):
                self.vm.inv.setdefault((t, k), [1, 0, 1])

    def go(self, name='omcs_gear_do', *a):
        self.vm.run(name, 0, *a); return self.vm.regs[0]

    def why(self):
        return self.go('omcs_gear_try')


def req(vm, t, it, im):
    ty = IT[it][0]; d = DIFF.get(it, 0)
    if ty in (5, 6):
        return True
    if d > 0:
        d += {IM.IMOD['masterwork']: 4, IM.IMOD['strong']: 2, IM.IMOD['champion']: 2}.get(im, 0)
    sk = M.skill_ids(TC.SRC, ['skl_riding', 'skl_power_draw', 'skl_power_throw', 'skl_shield']); f = {1: 'skl_riding', 8: 'skl_power_draw', 10: 'skl_power_throw', 7: 'skl_shield'}.get(ty)
    return (vm.tskill.get((t, sk[f] & 0xFFFFFF), 0) if f else vm.attr[(t, 0)]) >= d


def allowed(it, im):
    return im in G.IMOD and (im == 0 or bool(MASK[it] >> im & 1) or im in IM.STAGES.get(IT[it][0], ()))


def price(it, im):
    return IT[it][1] * IM.IMODS[im][2] // 100


SKL = ['skl_riding', 'skl_power_draw', 'skl_power_throw', 'skl_shield']


def skills(vm):
    """해석기의 스킬 읽기(store_skill_level)를 모집 때 정한 값으로."""
    sk = M.skill_ids(TC.SRC, SKL); vm.skill = {k: v for s in sk.values() for (t, x), v in vm.tskill.items() if x == s & 0xFFFFFF for k in (s, x)}


def new(vm, *a, **kw):
    g = W(vm, *a, **kw); skills(vm); return g


def list_tests(vm):
    for r in (0, 4):
        for slot in (0, 5, 6, 8):
            for kind in ((0, 4, 5, 8) if slot == 0 else [0]):
                g = new(vm, r); g.sel(slot); g.s(kind=kind if slot < 4 else slot + 5); ty = G.GT[kind if slot < 4 else slot + 5]; cap = CAPS[r]
                want = sorted([i for i, x in IT.items() if x[0] == ty and not x[2] & 4096 and x[1] > 0 and (not cap or x[1] <= cap) and req(vm, g.t, i, 0)], key=lambda i: (-IT[i][1], i))
                got = []
                for pg in (0, 1, 2, 999):
                    g.s(page=pg); vm.run('omcs_gear_list', 0); n, p = vm.regs[0], vm.regs[1]; got += [x for x in (vm.tslots.get((vm.trp[G.KTRP], G.LIST + k), -1) for k in range(G.PAGE)) if x >= 0]
                    if pg + 1 >= p or pg == 999:
                        break
                check(n == len(want) and [vm.ix(x) for x in got] == (want if p <= 3 else want[:3 * G.PAGE] + want[(p - 1) * G.PAGE:]) and p == max(1, (n + G.PAGE - 1) // G.PAGE), f'후보 {r} {slot} {kind}: {n} {len(want)}')
    g = new(vm, 4); g.s(page=999); vm.run('omcs_gear_list', 0); check(vm.g('omcs_gr_page') == vm.regs[1] - 1 and vm.tslots[(vm.trp[G.KTRP], G.LIST)] > 0, '넘은 쪽은 마지막 쪽')
    # 가진 장비: 플레이어 소지품(장비 칸 제외)과 창고에서 종류가 같은 것
    sw = [i for i, x in IT.items() if x[0] == 2 and i][:40]; g = new(vm, 0); vm.inv = {(g.pl, 2): [sw[0], 0, 1], (g.pl, 10): [sw[1], 5, 1], (g.pl, 33): [next(i for i, x in IT.items() if x[0] == 12), 0, 1], (g.stores[0], 10): [sw[2], 0, 1], (g.stores[0], 105): [sw[3], 0, 1], (g.stores[-1], 40): [sw[4], 17, 1]}
    g.s(src=1, kind=0); vm.run('omcs_gear_list', 0); got = [vm.tslots[(vm.trp[G.KTRP], G.LIST + k)] for k in range(vm.regs[0])]; check(got == [10, 1010, 1105, 1000 * g.pg + 40], f'가진 장비 {got}')
    for code, want in ((10, (sw[1], 5, g.pl, 10)), (1105, (sw[3], 0, g.stores[0], 105)), (1000 * g.pg + 40, (sw[4], 17, g.stores[-1], 40))):
        vm.run('omcs_gear_item', code); check(tuple(vm.ix(vm.regs[k]) for k in range(4)) == want, f'번호 풀기 {code}')
    vm.inv[(g.stores[0], 106)] = [sw[5], 0, 1]; vm.inv[(vm.trp[O.STORES[g.pg]], 40)] = [sw[6], 0, 1]; vm.inv[(g.pl, 999)] = [sw[6], 0, 1]
    for code in (-1, 2, 999, 1000 * (g.pg + 1) + 40, 1106):
        vm.run('omcs_gear_item', code); check(vm.regs[0] <= 0, f'잘못된 번호 {code}')
    del vm.inv[(g.stores[0], 106)], vm.inv[(vm.trp[O.STORES[g.pg]], 40)], vm.inv[(g.pl, 999)]
    for i in range(30):
        vm.inv[(g.pl, 40 + i)] = [sw[i], 0, 1]
    g.s(page=1); vm.run('omcs_gear_list', 0); check((vm.regs[0], vm.regs[1]) == (34, 2) and vm.tslots[(vm.trp[G.KTRP], G.LIST + 10)] == -1, '가진 장비 둘째 쪽')


def rule_tests(vm):
    rnd = random.Random(3); ids = [i for i, x in IT.items() if x[0] in G.GT]
    for _ in range(150):
        g = new(vm, rnd.randrange(5)); it, im = rnd.choice(ids), rnd.choice(G.IMOD); vm.run('omcs_gear_price', it, im); check(vm.regs[0] == price(it, im), f'값 {it} {im}'); vm.run('omcs_gear_imod', it, im); check(vm.regs[0] == allowed(it, im), f'접두사 {it} {im}'); vm.run('omcs_gear_use', g.t, it, im); check(vm.regs[0] == req(vm, g.t, it, im), f'요구 {it} {im}')
    DONE = [0, 0]; g = new(vm); vm.run('omcs_gear_imod', ids[0], IM.IMOD['rusty']); check(vm.regs[0] == 0, '나쁜 접두사는 못 붙임')
    for it in rnd.sample(ids, 40):      # 요구 경계
        if IT[it][0] in (2, 3, 4, 12, 13, 14, 15, 9):
            vm.diff = {it: 20}; vm.attr[(g.t, 0)] = 20; vm.run('omcs_gear_use', g.t, it, 0); a = vm.regs[0]; vm.attr[(g.t, 0)] = 19; vm.run('omcs_gear_use', g.t, it, 0); check((a, vm.regs[0]) == (1, 0), '요구 경계'); vm.diff = DIFF
    # 무작위 구입 판정: 따로 쓴 규칙과 비교
    for k in range(250):
        r = rnd.randrange(5); g = new(vm, r); slot = rnd.randrange(9); it = rnd.choice([i for i in ids if (IT[i][0] in G.GT[:9] if slot < 4 else IT[i][0] == G.GT[slot + 5]) and not IT[i][2] & 4096 and (not CAPS[r] or IT[i][1] <= CAPS[r])] if rnd.random() < .8 else ids); im = rnd.choice([i for i in G.IMOD if allowed(it, i)] if rnd.random() < .8 else G.IMOD); vm.attr[(g.t, 0)] = rnd.choice((40, 40, 12)); g.sel(slot); g.s(kind=G.GT.index(IT[it][0]), pick=it, mod=im); cur = rnd.choice((None, it)); c = price(it, im); vm.s('omcs_budget', rnd.choice((c, c - 1, 10 ** 8)))
        if cur:
            g.wear(slot, it, rnd.choice((im, 0)))
        sus = rnd.random() < .1; vm.s('oso_suspended', int(sus)); full = rnd.random() < .2
        if full:
            g.fill()
        ok = (IT[it][0] in G.GT[:9]) if slot < 4 else G.GT.index(IT[it][0]) == slot + 5
        want = 12 if not ok or IT[it][2] & 4096 else 11 if CAPS[r] and IT[it][1] > CAPS[r] else 17 if not allowed(it, im) else 13 if not req(vm, g.t, it, im) else 18 if cur and g.at(slot)[1] == im else 16 if sus else 14 if c > vm.g('omcs_budget') else 15 if cur and full else 0
        check(g.why() == want and (vm.regs[1] == c), f'판정 {k}: {vm.regs[0]} != {want}')
        b4, inv = (dict(omcs_budget=vm.g('omcs_budget')), g.snap()[1]), g.all(); DONE[bool(want)] += 1; ret = g.go()
        if want:
            check(ret == 0 and g.snap()[1] == b4[1] and vm.g('omcs_budget') == b4[0].get('omcs_budget', vm.g('omcs_budget')), f'실패하면 무변경 {k}')
        else:
            check(ret == 1 and vm.g('omcs_budget') == b4[0].get('omcs_budget', 0) - c and g.at(slot) == (it, im, IT[it][3]) and vm.g('omcs_wk_out') == c and sorted(g.all()) == sorted(inv + [(it, im, IT[it][3])]) and vm.g('omcs_gr_pick') == -1 and any(f'군사 예산 -{c} ' in m for m in vm.msgs), f'구입 {k}')
    check(min(DONE) >= 30, f'구입 성공·거부 수 {DONE}')
    # 값 상한 경계, 정지, 요구
    sw = next(i for i, x in IT.items() if i and x[0] == 2 and x[1] > 500 and not x[2] & 4096 and DIFF[i] <= 12); old = IT[sw]
    for v, why in ((3000, 0), (3001, 11)):
        g = new(vm, 0); IT[sw] = (2, v, old[2], 1); g.s(pick=sw); check(g.why() == why, f'상한 경계 {v}')
    IT[sw] = old; g = new(vm, 0); g.s(pick=sw); vm.s('oso_suspended', 1); check(g.why() == 16, '정지 중 구입'); g = new(vm, 0); g.s(pick=sw); vm.diff = {sw: 99}; check(g.why() == 13, '요구'); ar = next(i for i, x in IT.items() if x[0] == 5); vm.diff = {ar: 99}; vm.run('omcs_gear_use', g.t, ar, 0); check(vm.regs[0] == 1, '화살은 요구가 없음'); vm.diff = DIFF


def swap_tests(vm):
    sw = [i for i, x in IT.items() if i and x[0] == 2 and x[1] < 3000 and DIFF[i] <= 10]; ar = next(i for i, x in IT.items() if x[0] == 5); uq = next(i for i, x in IT.items() if x[0] == 2 and x[2] & 4096 and DIFF[i] <= 10 and x[1] <= 8000)
    for src in ('player', 'store'):
        for cur in (None, sw[0]):
            for full in (0, 1):
                g = new(vm); own = g.pl if src == 'player' else g.stores[1]; vm.inv[(own, 20)] = [sw[1], 3, 1]
                if cur is not None:
                    g.wear(0, cur, 17)
                if full:
                    g.fill()
                g.s(src=1, pick=20 if src == 'player' else 2020); inv = g.all(); b = vm.g('omcs_budget'); want = 15 if cur and full and src == 'player' else 0; check(g.why() == want, f'지급 판정 {src} {cur} {full}: {vm.regs[0]}'); check(g.go() == (want == 0) and g.all() == inv and vm.g('omcs_budget') == b, f'지급 {src} {cur} {full}')
                if not want:
                    check(g.at(0) == (sw[1], 3, 1) and (own, 20) not in vm.inv or cur and full and src == 'store', f'지급 자리 {src}')
                    if cur is not None:
                        check(any(k[0] in g.stores and x[:2] == [cur, 17] for k, x in vm.inv.items()), '빠진 장비는 창고로(접두사 그대로)')
    g = new(vm); vm.inv[(g.pl, 20)] = [ar, 0, 7]; g.wear(0, ar, 0, 11); g.s(src=1, pick=20, kind=5); check(g.go() == 1 and g.at(0) == (ar, 0, 7) and any(k[0] in g.stores and x == [ar, 0, 11] for k, x in vm.inv.items()), '화살의 남은 양')
    g = new(vm); vm.inv[(g.pl, 20)] = [uq, 0, 1]; g.s(src=1, pick=20); check(g.why() == 0, '고유 장비도 가진 것은 지급'); g = new(vm, 0); big = next(i for i, x in IT.items() if x[0] == 13 and x[1] > 3000); vm.inv[(g.pl, 20)] = [big, 0, 1]; g.sel(5); g.s(src=1, pick=20); check(g.why() == 11, '지급도 값 상한')
    g = new(vm); vm.inv[(g.pl, 20)] = [sw[1], 3, 1]; vm.s('oso_suspended', 1); g.s(src=1, pick=20); check(g.why() == 0, '정지 중에도 지급'); g.s(pick=21); check(g.why() == 10, '사라진 후보')
    # 벗기기
    g = new(vm); g.wear(0, ar, 0, 9); inv = g.all(); check(g.go('omcs_gear_off') == 0 and g.at(0) is None and g.all() == inv, '벗기기'); check(g.go('omcs_gear_off') == 19, '빈 칸'); g.wear(0, sw[0]); g.fill(); check(g.go('omcs_gear_off') == 15 and g.at(0), '창고가 참')
    # 못 바꾸는 때
    for nm, fn, why in [('야영', lambda: vm.s('omcs_remote', 1), 1), ('꺼짐', lambda: vm.s('omcs_off', 1), 1), ('포로', lambda: vm.tslots.update({(g.t, 8): 5}), 2), ('포로 상태', lambda: g.w.c(0, 0, 3), 2), ('빈 자리', lambda: g.w.c(0, 0, 0), 4), ('퇴역', lambda: g.w.c(0, 0, 5), 4), ('먼 군대', lambda: g.w.army(0), 3)]:
        g = new(vm); fn(); g.s(pick=sw[0]); g.wear(1, sw[1]); b4 = g.snap()[1]; check(g.why() == why and g.go() == 0 and g.go('omcs_gear_off') == why and g.go('omcs_gear_auto', 1) == why and g.snap()[1] == b4, f'못 바꿈 {nm}: {vm.regs[0]}')
    g = new(vm); p = g.w.army(0); vm.parties[p]['att'] = g.w.sh; g.s(pick=sw[0]); check(g.why() == 0, '요새 안 군대'); vm.parties[p]['battle'] = 3; check(g.why() == 3, '전투 중'); g = new(vm); g.w.c(0, 0, 4); g.s(pick=sw[0]); check(g.why() == 0, '부상')
    # 접두사 돌리기: 붙일 수 있는 것만 한 바퀴
    for it in sw[:6] + [ar]:
        g = new(vm); g.s(pick=it); seen = []
        for _ in range(len(G.IMOD) + 2):
            vm.run('omcs_gear_next'); seen.append(vm.g('omcs_gr_mod'))
            if seen[-1] == 0:
                break
        check(seen == [i for i in G.IMOD if i and allowed(it, i)] + [0], f'접두사 {it}: {seen}')
    g = new(vm); vm.run('omcs_gear_next'); check(vm.g('omcs_gr_mod') == 0, '고른 것 없음'); g.s(src=1, pick=20); vm.run('omcs_gear_next'); check(vm.g('omcs_gr_mod') == 0, '가진 장비는 접두사를 바꾸지 않음')
    for slot, kind, want in ((0, 99, 8), (0, -5, 0), (5, 0, 10), (8, 99, 13)):
        g = new(vm); g.s(slot=slot, kind=kind); vm.run('omcs_gear_kind'); check(vm.regs[0] == vm.g('omcs_gr_kind') == want, f'종류 범위 {slot} {kind}')
    # 칸 고르기
    for slot in range(9):
        g = new(vm); it = next(i for i, x in IT.items() if x[0] == (8 if slot < 4 else G.GT[slot + 5])); g.wear(slot, it); g.s(page=3, pick=5, mod=3, kind=0); g.sel(slot); check([vm.g('omcs_gr_' + k) for k in ('slot', 'page', 'pick', 'mod', 'kind')] == [slot, 0, -1, 0, 4 if slot < 4 else slot + 5], f'칸 {slot}')


def auto_tests(vm):
    kits = M.kit_tables(TC.SRC, TO.load_names(TC.SRC))[0]
    for o in range(19):
        tier = []
        for r in range(5):
            g = new(vm, r); kn = vm.trp['trp_dragon_knight'] + o; vm.tslots[(g.pl, O.SLOT_ORDER)] = kn; kf = vm.fac_of[kn]; vm.party_fac[g.w.sh] = kf; vm.fslots[(kf, O.SLOT_RANK)] = 7; g.w.c(0, C.C_ORDER, kn); vm.run('omcs_rc_equip', 0, r); base = {k: g.at(k) for k in range(9)}; inv = g.all(); b = vm.g('omcs_budget')
            want, cost = {}, 0
            for k, x in base.items():
                if not x:
                    continue
                im = max([i for i in G.IMOD if allowed(x[0], i) and IM.IMODS[i][2] <= G.AUTO_PCT[r] and (i == 0 or req(vm, g.t, x[0], i))], key=lambda i: (IM.IMODS[i][2], G.IMOD.index(i)))
                if price(x[0], im) > price(x[0], 0):
                    want[k] = (x[0], im); cost += price(x[0], im)
            check(all(x[0] in kits[o] for x in base.values() if x), f'기사단 장비 {o}'); w = g.go('omcs_gear_auto', 0); check((w, vm.regs[1], vm.regs[2], vm.regs[3]) == ((0 if want else 20), cost, len(want), len(want)) and g.all() == inv, f'계급 장비 계산 {o} {r}: {w} {vm.regs[1]} {cost}')
            if want:
                vm.s('omcs_budget', cost - 1); check(g.go('omcs_gear_auto', 1) == 14 and g.all() == inv, '예산'); vm.s('omcs_budget', b)
                check(g.go('omcs_gear_auto', 1) == 0 and all(g.at(k)[:2] == v for k, v in want.items()) and b - vm.g('omcs_budget') == cost == vm.g('omcs_wk_out') and sorted(g.all()) == sorted(inv + [(*v, IT[v[0]][3]) for v in want.values()]), f'계급 장비 {o} {r}'); check(g.go('omcs_gear_auto', 1) == 20, '두 번째는 바꿀 것 없음')
            vm.run('omcs_gear_rate', 0); tot = sum(price(*x[:2]) for x in (g.at(k) for k in range(9)) if x); check(vm.regs[0] == tot and vm.regs[1] == max(k for k, (_, v) in enumerate(G.RATES) if tot >= v), f'평가 {vm.regs[0]} {tot}'); tier.append(vm.regs[1]); SUMS.append((o, r, tot))
        check(tier == sorted(tier) and all(t >= r + 1 for r, t in enumerate(tier)), f'평가가 계급을 따름 {o}: {tier}')
    # 더 좋은 장비·다른 종류는 남기고, 빈 칸은 채움. 정지·창고
    g = new(vm, 1); vm.run('omcs_rc_equip', 0, 1); x = g.at(5); g.wear(5, x[0], IM.IMOD['lordly']); ty = IT[g.at(0)[0]][0]; other = next(i for i, y in IT.items() if y[0] != ty and y[0] == 4); g.wear(0, other); del vm.inv[(g.t, 4)]; n = len([1 for k in range(9) if g.at(k)]); check(g.go('omcs_gear_auto', 1) == 0 and g.at(5)[1] == IM.IMOD['lordly'] and g.at(0)[0] == other and g.at(4), '남길 것과 채울 것')
    g = new(vm, 2); vm.run('omcs_rc_equip', 0, 2); vm.s('oso_suspended', 1); check(g.go('omcs_gear_auto', 1) == 16, '정지'); vm.s('oso_suspended', 0); g.go('omcs_gear_auto', 0); n = vm.regs[3]; vm.inv_free = {t: 0 for t in g.stores}; vm.inv_free[g.stores[0]] = n - 1; a = g.go('omcs_gear_auto', 0); vm.inv_free[g.stores[0]] = n; check((a, g.go('omcs_gear_auto', 0)) == (15, 0), '창고 경계')
    for k, (_, v) in enumerate(G.RATES):
        if k:
            g = new(vm); it = next(i for i, y in IT.items() if i and y[0] == 2); old = IT[it]; IT[it] = (2, v, 0, 1); g.wear(0, it); vm.run('omcs_gear_rate', 0); a = vm.regs[1]; IT[it] = (2, v - 1, 0, 1); vm.run('omcs_gear_rate', 0); check((a, vm.regs[1]) == (k, k - 1), f'평가 경계 {k}'); IT[it] = old
    # 모집이 쓰는 장비 고르기: 칸 계획이 비어 있으면 -1
    g = new(vm, 0); vm.run('omcs_kit', g.w.kn, 0); check(all(vm.tslots[(vm.trp[G.KTRP], 120 + k)] >= -1 for k in range(9)) and vm.tslots[(vm.trp[G.KTRP], 125)] > 0, '장비 계획')


SUMS = []


def cheat_tests(vm):
    """지시서 4 G5-11·G5-12: 치트 '비용, 유지비 면제'의 일괄 구입과 알림. 변이 시험은 치트 훅이 없는 본문을 쓰므로 변이의 시험 묶음(parts)에 넣지 않는다."""
    DONE, PAID = ': 장비를 바꾸었습니다.', ': 장비를 바꾸었습니다. (군사 예산 -%d 디나르)'; note = lambda: [m for m in vm.msgs if '장비를 바꾸었습니다' in m]  # noqa: E731
    for r in range(5):      # 계급 0은 모집 장비가 계급 장비와 같아 바꿀 것이 없다: 벗긴 채로(빈 칸 채움) 본다
        got = {}
        for free in (0, 1):
            g = new(vm, r); vm.run('omcs_rc_equip', 0, r); vm.inv = {k: x for k, x in vm.inv.items() if r or k[0] != g.t}; vm.s('oso_ch_mfree', free); plan = (g.go('omcs_gear_auto', 0), *(vm.regs[k] for k in (1, 2, 3)))
            b = 0 if free else plan[1]; vm.s('omcs_budget', b); vm.msgs = []; w = g.go('omcs_gear_auto', 1); got[free] = (plan, w, vm.regs[1], vm.g('omcs_budget'), vm.g('omcs_wk_out'), note(), {k: g.at(k) for k in range(9)}, g.all())
        (p0, w0, c0, b0, o0, m0, e0, a0), (p1, w1, c1, b1, o1, m1, e1, a1) = got[0], got[1]
        check(p0[0] == 0 and p0[1] > 0 and (w0, c0, b0, o0) == (0, p0[1], 0, p0[1]), f'G5-11 치트를 끄면 비용이 나간다 {r}: {p0} {(w0, c0, b0, o0)}')
        check((w1, c1, b1, o1) == (0, 0, 0, 0) and p1 == (0, 0, *p0[2:]), f'G5-11 치트를 켜면 예산 0에서 비용 0 {r}: {p1} {(w1, c1, b1, o1)}')
        check(e1 == e0 and a1 == a0, f'G5-11 바뀐 장비와 창고는 치트와 무관하게 같다 {r}')
        check(len(m0) == 1 and m0[0].endswith(PAID % p0[1]), f'G5-12 일괄 구입 알림(치트 끔) {r}: {m0}'); check(len(m1) == 1 and m1[0].endswith(DONE), f'G5-12 일괄 구입 알림(치트 켬) {r}: {m1}')
    # 치트를 켜도 다른 까닭(효과 정지, 창고, 바꿀 것 없음)은 그대로
    g = new(vm, 2); vm.run('omcs_rc_equip', 0, 2); vm.s('oso_ch_mfree', 1); vm.s('omcs_budget', 0); inv = g.all(); vm.s('oso_suspended', 1); a = g.go('omcs_gear_auto', 1); vm.s('oso_suspended', 0); vm.inv_free = {t: 0 for t in g.stores}; b = g.go('omcs_gear_auto', 1); vm.inv_free = {}
    check((a, b) == (16, 15) and g.all() == inv, f'G5-11 치트를 켜도 정지·창고 사유는 그대로 {(a, b)}')
    # 한 칸 구입
    it = min((i for i, x in IT.items() if x[0] == 2 and not x[2] & 4096 and x[1] > 0), key=lambda i: (IT[i][1], i))
    for free, left, tail in ((0, IT[it][1], PAID % IT[it][1]), (1, 0, DONE)):
        g = new(vm); vm.s('oso_ch_mfree', free); vm.s('omcs_budget', left); g.s(pick=it); vm.msgs = []; w = g.go(); m = note()
        check(w == 1 and g.at(0)[0] == it and vm.g('omcs_budget') == 0 and vm.g('omcs_wk_out') == (0 if free else IT[it][1]), f'G5-12 한 칸 구입 {free}: {w}'); check(len(m) == 1 and m[0].endswith(tail), f'G5-12 한 칸 구입 알림(치트 {free}): {m}')
    vm.s('oso_ch_mfree', 0)


def ui_tests(out):
    vm = load(out); S = {}; T = vm.trp
    for f, name, ops in pa.walk(out):
        if f == 'presentations' and name in U.NEW_PRSNT:
            S.setdefault(name, []).append(ops)
    check(len(S[G.SCREEN]) == 4 and all(len(S[n]) == 3 for n in S if n != G.SCREEN), '트리거 수'); ov = lambda k: vm.tslots[(T[O.STORE], O.UI_SLOT + k)]  # noqa: E731

    def show(n=G.SCREEN):
        vm.overlays.clear(); vm.ovpos.clear(); vm.ovsize.clear(); vm.ovflag.clear(); vm.ovrow.clear(); vm.next_ov = 0; vm.opened = []; vm.ops(S[n][0])
        if n == G.SCREEN:      # 후보 칸은 크기 기준이 다른 이미지라 따로 본다
            cells = [o for o, x in vm.overlays.items() if x[0] == 'create_image_button_overlay' and vm.ovsize.get(o, (0, 0))[0] == 780]; pos = {o: vm.ovpos[o] for o in cells}
            nums = [o for o, x in vm.overlays.items() if vm.ovsize.get(o, (0, 0))[0] == 600]
            for a in cells:
                x, y = pos[a]; check(480 <= x and x + 77 <= 960 and 258 <= y and y + 77 <= 570, f'칸 자리 {x} {y}'); check(all(a == b or abs(pos[b][0] - x) >= 77 or abs(pos[b][1] - y) >= 69 for b in cells), '칸 겹침')
            # 수정 지시서 3 DSN-15: 격자 위의 바꾸기 버튼 2개의 아래 끝(y - 5)과 격자 위 끝(맨 윗줄 칸의 y + 77, 칸 높이는 게임 캡처 실측) 사이 6 이상
            sw = [b for b in TO.boxes(vm) if b[0] == '바꾸기' and b[1] >= 480 and b[3] > 500]; top = max(pos[a][1] for a in cells) + 77 if cells else 0
            check(not cells or (sw and min(b[3] for b in sw) - top >= 6), f'DSN-15 바꾸기 버튼 아래 끝 {[b[3] for b in sw]}, 격자 위 끝 {top}')
            if not TO.popup_up(vm) and not vm.opened:      # DSN-13: 구입(지급)·뒤로 두 버튼은 늘 보이고 x 500 기준 대칭
                sym, fb = TO.foot_sym(vm); check(sym and len(fb) == 2 and fb[1][0] == '뒤로', f'DSN-13 장비 하단 바 {fb}')
            elif TO.popup_up(vm):
                check(TO.foot_band(vm) == 0, f'DSN-29 장비: 확인 패널 상태에 하단 바 띠가 보인다({TO.foot_band(vm)})')
            drop = cells + nums + [o for o, x in vm.overlays.items() if x[0] == 'create_mesh_overlay_with_item_id']; keep = {o: vm.ovpos.pop(o) for o in drop if o in vm.ovpos}
            x = TO.overlaps(vm); check(not x, f'겹침 {x[:4]}')
            for b in TO.boxes(vm):
                check(b[1] >= 0 and b[2] <= 1000 and b[3] >= 0 and b[4] <= 750, f'화면 밖 {b}')
            vm.ovpos.update(keep)
        return [o[1].replace('{!}', '') for o in vm.overlays.values() if o[1]]
    click = lambda k, n=G.SCREEN: vm.ops(S[n][2], ov(k), 0)  # noqa: E731
    B, X = G.U_BTN, G.UI; g = new(vm, 1); vm.s('omcs_sel', 0); vm.run('omcs_rc_equip', 0, 1); show(K.DETAIL); k = [b for b, _ in K.DETAIL_BTN].index('equip'); g.s(slot=7, src=1); click(K.UD + k, K.DETAIL); check(vm.opened == [G.SCREEN] and vm.g('omcs_gr_slot') == 0 and vm.g('omcs_gr_src') == 0, '상세 → 장비')
    t = show(); check('장비 값 상한 8000 디나르' in t and f'군사 예산 {vm.g("omcs_budget")} 디나르' in t and '출처: 구입' in t and any('장비 평가: ' in x for x in t) and '후보에서 장비를 고르십시오.' in t and all(s in t for s in G.SLOTS), f'화면 {t[:12]}')
    # 수정 지시서 7 DSN-52: 처음 상태의 10번 안내(후보에서 장비를 고르십시오.)는 흐린 색. 구입을 눌러 사유로 뜬 10번은 다른 사유와 같은 색(글자의 기본색인 검정 0으로 되돌린다). 새 변수·문구 없음
    c0 = vm.ovcol.get(ov(B + 9)); click(B + 7); c1 = vm.ovcol.get(ov(B + 9))
    check(vm.overlays[ov(B + 9)][1] == G.WHY[10] and vm.g('oso_confirm') == 0 and c0 == O.MUTED and c1 == 0, f'DSN-52 처음 안내 색 {c0}, 구입을 눌러 뜬 사유 색 {c1}')
    for s in range(9):
        show(); click(X + s); check(vm.g('omcs_gr_slot') == s and vm.opened[-1:] == [G.SCREEN], f'칸 {s}'); t = show(); check((ov(B + 3) != -1) == (s < 4), f'종류 버튼 {s}')
    show(); click(X); show(); kind = vm.g('omcs_gr_kind'); click(B + 3); check(vm.g('omcs_gr_kind') == (kind + 1) % 9, '종류'); g.s(kind=8); show(); click(B + 3); check(vm.g('omcs_gr_kind') == 0, '종류 한 바퀴'); show(); check(ov(B + 4) == -1 and ov(B + 5) != -1, '쪽'); click(B + 5); check(vm.g('omcs_gr_page') == 1, '다음'); show(); click(B + 4); check(vm.g('omcs_gr_page') == 0, '이전')
    # 고르기 → 강화 → 구입
    show(); click(G.U_CELL + 3); it = vm.g('omcs_gr_pick'); check(it == vm.tslots[(T[G.KTRP], G.LIST + 3)] and it > 0, '고르기'); t = show(); check(f'item{it}' in t and '강화: 없음' in t and f'값 {IT[it][1]} 디나르' in t, f'고른 장비 {t[-8:]}'); click(B + 6); im = vm.g('omcs_gr_mod'); t = show(); check(im > 0 and f'강화: {IM.IMODS[im][1]}' in t and f'{IM.IMODS[im][1]} item{it}' in t, f'강화 {it} {im} {t[-8:]}'); g.s(mod=0); t = show(); check('바꿀 수 있습니다.' in t and '구입' in t, '구입 가능'); b = vm.g('omcs_budget'); click(B + 7); check(vm.g('oso_confirm') == G.CF_GEAR, '확인 패널')
    t = show(); check(any(f'군사 예산 {b} -> {b - IT[it][1]} 디나르' in x and f'-> item{it}^' in x for x in t), f'확인 문구 {t}'); check(any('^빠진 장비는 창고로 갑니다.' in x for x in t), '창고 문구'); g.keep = vm.inv.pop((g.t, 0)); t = show(); check(any('군사 예산' in x for x in t) and not any('빠진 장비' in x for x in t) and any('비어 있음 ->' in x for x in t), '빈 칸이면 창고 문구 없음'); vm.inv[(g.t, 0)] = g.keep; show(); click(O.CONFIRM_SLOTS[1]); check(vm.g('oso_confirm') == 0 and vm.g('omcs_budget') == b, '취소'); vm.s('oso_confirm', G.CF_GEAR); show(); click(O.CONFIRM_SLOTS[0]); check(vm.g('oso_confirm') == 0 and vm.g('omcs_budget') == b - IT[it][1] and g.at(0)[0] == it, '구입 실행')
    # 정보창: 왼쪽 칸, 후보 칸, 후보 그림
    show(); vm.shown = None; vm.ops(S[G.SCREEN][3], ov(G.U_ROW), 0); check(vm.shown == (it, 0), '낀 장비 정보'); vm.ops(S[G.SCREEN][3], ov(G.U_CELL + 2), 0); a = vm.shown; vm.shown = None; vm.ops(S[G.SCREEN][3], ov(G.U_ICON + 2), 0); check(a == vm.shown == (vm.tslots[(T[G.KTRP], G.LIST + 2)], 0), '후보 정보')
    # 벗기기·계급 장비·출처
    show(); click(B); check(g.at(0) is None and any('창고로 보냈습니다' in m for m in vm.msgs), '벗기기'); show(); click(B); check(vm.overlays[ov(B + 9)][1] == G.WHY[19], '빈 칸 안내'); check(vm.ovcol.get(ov(B + 9)) == 0, f'DSN-52 다른 버튼을 눌러 뜬 사유도 같은 색 {vm.ovcol.get(ov(B + 9))}'); show(); click(B + 1); check(vm.g('oso_confirm') == G.CF_AUTO, '계급 장비 확인'); vm.run('omcs_gear_auto', 0, 0); c, n, back = vm.regs[1], vm.regs[2], vm.regs[3]; b = vm.g('omcs_budget'); t = show(); check(any(f'장비 {n}칸을' in x and f'{b} -> {b - c} ' in x and f'장비 {back}개는' in x for x in t), f'계급 장비 문구 {t}'); click(O.CONFIRM_SLOTS[0]); check(vm.g('omcs_budget') == b - c and g.at(0), '계급 장비 실행'); show(); click(B + 1); check(vm.g('oso_confirm') == 0 and vm.overlays[ov(B + 9)][1] == G.WHY[20], '바꿀 것 없음')
    vm.inv[(g.pl, 22)] = [g.at(0)[0], 3, 1]; g.sel(0); show(); click(B + 2); check(vm.g('omcs_gr_src') == 1, '출처'); t = show(); check('출처: 보유품' in t, '출처 글'); g.s(kind=G.GT.index(IT[g.at(0)[0]][0])); show(); click(G.U_CELL); t = show(); check('지급' in t and '가진 장비라 비용이 없습니다.' in t and ov(B + 6) == -1, f'지급 {t[-6:]}'); click(B + 7); t = show(); check(any('가진 장비를 지급합니다.' in x for x in t) and not any('군사 예산' in x and '->' in x for x in t), f'지급 확인 {t}'); vm.msgs = []; click(O.CONFIRM_SLOTS[0]); check(any('장비를 바꾸었습니다.' in m and '예산' not in m for m in vm.msgs), '지급 알림'); check(g.at(0)[1] == 3 and (g.pl, 22) not in vm.inv, '지급 실행'); show(); click(B + 2); check(vm.g('omcs_gr_src') == 0, '출처 되돌림')
    for w in G.WHY:
        check(w < 100, '')
    for nm, fn, why in [('야영', lambda: vm.s('omcs_remote', 1), 1), ('먼 군대', lambda: g.w.army(0), 3)]:
        g = new(vm, 1); fn(); t = show(); check(G.WHY[why] in t, f'안내 {nm}'); check(TO.text_color(vm, G.WHY[why]) == [None], f'DSN-52 처음부터 뜬 다른 사유는 기본색 {nm} {TO.text_color(vm, G.WHY[why])}')
        click(B + 1); check(vm.overlays[ov(B + 9)][1] == G.WHY[why], f'계급 장비 안내 {nm}')
        show(); check(ov(B + 7) != -1, f'DSN-13 할 수 없을 때도 구입 버튼이 보인다 {nm}'); click(B + 7); check(vm.g('oso_confirm') == 0 and vm.opened == [] and vm.overlays[ov(B + 9)][1] == G.WHY[why], f'DSN-13 할 수 없을 때 구입: 사유만 {nm}')
    vm.s('omcs_remote', 0); g = new(vm, 4); t = show(); check('장비 값 상한 없음' in t, '상한 없음'); click(B + 8); check(vm.opened[-1:] == [K.DETAIL], '뒤로'); vm.key = 1; vm.opened = []; vm.ops(S[G.SCREEN][1]); check(vm.opened == [K.DETAIL], 'Esc'); vm.s('oso_confirm', G.CF_GEAR); vm.opened = []; vm.ops(S[G.SCREEN][1]); vm.key = None; check(vm.opened == [G.SCREEN] and vm.g('oso_confirm') == 0, 'Esc는 패널부터')
    g.w.c(0, 0, 0); show(); check(K.DETAIL in vm.opened, '없는 지휘관')
    # G5-11: 치트를 켜고 예산이 0이어도 계급 장비 확인 창이 열리고, 예산의 앞뒤 값이 같다
    g = new(vm, 1); vm.s('omcs_sel', 0); vm.run('omcs_rc_equip', 0, 1); vm.s('oso_ch_mfree', 1); vm.s('omcs_budget', 0); show(); click(B + 1); a = vm.g('oso_confirm'); t = show(); check(a == G.CF_AUTO and any('0 -> 0 ' in x for x in t), f'G5-11 확인 창 {a} {[x for x in t if "->" in x]}'); click(O.CONFIRM_SLOTS[0]); check(vm.g('omcs_budget') == 0 and vm.g('oso_confirm') == 0, 'G5-11 확인 창에서 실행'); vm.s('oso_ch_mfree', 0); vm.s('oso_confirm', 0)


def main():
    if TC.SRC is None:
        raise SystemExit('사용: py -I -X utf8 tools/wbmerge/test_omcs_gear.py <체인 출력의 base16>')
    tmp = tempfile.mkdtemp(prefix='omcs_gear_'); out = os.path.join(tmp, 'out'); lay = json.load(open(P.DEF_LAYOUT, encoding='utf-8')); P.build(TC.SRC, out, lay); N0 = TO.load_names(TC.SRC); u, kn = A.units(TC.SRC, N0); TA.UN.extend(u); TA.KNOWN.update(kn)
    parts = [list_tests, rule_tests, swap_tests, auto_tests]
    for k, (n, f) in enumerate(zip(('후보', '판정·구입', '지급·벗기기', '계급 장비·평가'), parts), 1):
        print(f'[{k}] {n}'); f(load(out))
    print('[4-1] 치트: 비용, 유지비 면제'); cheat_tests(load(out))
    for r in range(5):
        v = [t for _, x, t in SUMS if x == r]; print(f'  계급 {r}: 장비 값 {min(v)}~{max(v)}, 평균 {sum(v) // len(v)}')
    print('[5] 화면'); ui_tests(out); print('[6] 변이'); quiet[0] = True; full = {**C.scripts(), **M.scripts(TC.SRC, {**N0, 'itm': N0['itm']}), **G.scripts(TC.SRC, N0)}; n0 = len(bad)
    muts = [('omcs_gear_list', 'eq reg0 1', 'eq 0 0', 0), ('omcs_gear_list', 'gt :l7 :l5', 'ge :l7 :l5', 0), ('omcs_gear_list', 'eq :l15 :l42', 'eq 0 0', 0), ('omcs_gear_list', 'ge omcs_gr_page :l16', 'eq 0 1', 0), ('omcs_gear_item', 'eq :l6 1', 'eq 0 0', 0), ('omcs_gear_item', '!ge :l4 :l7', 'eq 0 0', 0), ('omcs_gear_item', f'ge :l4 {O.EQUIP_SLOTS}', 'eq 0 0', 0),
            ('omcs_gear_price', 'val_div :l2 100', 'val_div :l2 99', 1), ('omcs_gear_imod', 'eq :l4 1', 'eq 0 0', 1), ('omcs_gear_use', 'ge :l5 :l4', 'gt :l5 :l4', 1), ('omcs_gear_use', 'gt :l4 0', 'eq 0 1', 1), ('omcs_gear_use', 'is_between :l3 5 7', 'eq 0 1', 1),
            ('omcs_gear_try', '!gt :l4 0', 'eq 0 1', 2), ('omcs_gear_try', 'item_has_property :l4 4096', 'eq 0 1', 1), ('omcs_gear_try', 'gt :l14 :l3', 'ge :l14 :l3', 1), ('omcs_gear_try', 'eq :l5 :l9', 'eq 0 0', 1), ('omcs_gear_try', 'gt :l7 omcs_budget', 'ge :l7 omcs_budget', 1), ('omcs_gear_try', '!gt :l18 0', 'eq 0 1', 2), ('omcs_gear_try', '!eq :l6 trp_player', 'eq 0 1', 2), ('omcs_gear_try', '!eq oso_suspended 0', 'eq 0 1', 1), ('omcs_gear_try', 'eq :l13 0', 'eq 0 1', 1), ('omcs_gear_try', 'eq :l17 0', 'eq 0 1', 1), ('omcs_gear_try', 'eq :l16 0', 'eq 0 1', 1),
            ('omcs_gear_do', 'val_sub omcs_budget :l2', 'assign :l99 0', 1), ('omcs_gear_do', 'val_add omcs_wk_out :l2', 'assign :l99 0', 1), ('omcs_gear_do', 'troop_set_inventory_slot :l11 :l12 -1', 'assign :l99 0', 2), ('omcs_gear_do', 'assign omcs_gr_pick -1', 'assign :l99 0', 1), ('omcs_gear_do', 'eq reg0 0', 'eq 0 0', 1),
            ('omcs_gear_back', 'troop_set_inventory_slot :l0 :l1 -1', 'assign :l99 0', 2), ('omcs_gear_back', 'troop_set_inventory_slot_modifier :l21 :l23 :l6', 'assign :l99 0', 2), ('omcs_gear_back', 'troop_inventory_slot_set_item_amount :l21 :l23 :l8', 'assign :l99 0', 2), ('omcs_gear_back', 'eq :l9 0', 'eq 0 0', 1),
            ('omcs_gear_check', '!eq omcs_remote 0', 'eq 0 1', 2), ('omcs_gear_check', 'troop_slot_ge :l6 8 0', 'eq 0 1', 2), ('omcs_gear_check', f'eq :l4 {C.CS_PRISONER}', 'eq 0 1', 2), ('omcs_gear_check', 'eq :l9 0', 'eq 0 1', 2), ('omcs_gear_check', 'gt :l10 0', 'eq 0 1', 2), ('omcs_gear_off', '!gt :l3 0', 'eq 0 1', 2), ('omcs_gear_off', 'eq :l2 0', 'eq 0 0', 2), ('omcs_gear_sel', 'assign omcs_gr_pick -1', 'assign :l99 0', 2), ('omcs_gear_kind', 'val_clamp omcs_gr_kind reg0 reg1', 'assign :l99 0', 2), ('omcs_gear_next', 'eq reg0 1', 'eq 0 0', 2), ('omcs_gear_next', 'eq omcs_gr_src 0', 'eq 0 0', 2),
            ('omcs_gear_auto', 'ge :l20 :l16', 'gt :l20 :l16', 3), ('omcs_gear_auto', '!eq :l21 :l22', 'eq 0 1', 3), ('omcs_gear_auto', 'gt :l8 omcs_budget', 'eq 0 1', 3), ('omcs_gear_auto', '!ge reg0 :l10', 'eq 0 1', 3), ('omcs_gear_auto', '!eq oso_suspended 0', 'eq 0 1', 3), ('omcs_gear_auto', 'eq :l1 1', 'eq 0 0', 3), ('omcs_gear_auto', 'val_sub omcs_budget :l8', 'assign :l99 0', 3), ('omcs_gear_rate', 'troop_get_inventory_slot_modifier :l5 :l1 :l3', 'assign :l5 0', 3), ('omcs_kit', 'gt :l11 :l12', 'eq 0 1', 3)]
    for k, a, b, part in muts:
        if a not in full[k]:
            print('  변이 대상 없음:', k, a); bad.append(f'변이 {k} {a}'); n0 += 1
            continue
        d = os.path.join(tmp, 'm'); old = P.BODIES.get(k); P.BODIES[k] = [b if x == a else x for x in full[k]]; TC.fast(out, d, k)
        if old is None:
            del P.BODIES[k]
        else:
            P.BODIES[k] = old
        caught = False
        try:
            parts[part](load(d)); caught = len(bad) > n0
        except (AssertionError, KeyError, IndexError, StopIteration, ValueError, RuntimeError, RecursionError, ZeroDivisionError, TypeError):
            caught = True
        del bad[n0:]; shutil.rmtree(d, ignore_errors=True)
        if not caught:
            print('  변이를 잡지 못함:', k, a); bad.append(f'변이 {k} {a}'); n0 += 1
    TO.zone_sweep(check, 'test_omcs_gear', danger=('벗기기',)); shutil.rmtree(tmp, ignore_errors=True); print('결과:', '통과' if not bad else f'실패 {len(bad)}건'); sys.exit(bool(bad))


if __name__ == '__main__':
    main()
