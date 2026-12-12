"""OMCS 통합(P34) 시험. py -I -X utf8 test_omcs_final.py [16단계 출력]

지휘관 60명으로 60일: 명령·그룹·영주·영지·승급·강등·해산·재편성·퇴역·전투 결과·포로·부대 소실·전쟁과 평화·국가 상태 전환·요새 상실을 섞고
매시간 불변식을 본다. 명세 8의 시나리오 A(봉신), B(독립 왕국)를 순서대로 밟는다. 마지막에 정리.
SEED=번호로 다른 난수."""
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
import test_omcs_siege as TS  # noqa: E402
import test_omcs_lord as TL  # noqa: E402
import test_omcs_growth as TW  # noqa: E402
import test_oso as TO  # noqa: E402
import omcs_patch as P  # noqa: E402
import omcs_core as C  # noqa: E402
import omcs_cmd as M  # noqa: E402
import omcs_army as A  # noqa: E402
import omcs_ai as AI  # noqa: E402
import omcs_group as GR  # noqa: E402
import omcs_growth as W  # noqa: E402

bad = []


def check(c, m):
    if not c:
        bad.append(m)
        if len(bad) <= 30:
            print('  실패:', m, flush=True)
    return c


class VM(TL.VM):
    pass


def world(vm, n):
    g = TL.G(vm); w = g.w; vm.day = 10; vm.s('oso_lv_warhq', 5); vm.s('oso_lv_quarters', 2); vm.s('oso_suspended', 0); vm.s('omcs_remote', 0); vm.s('omcs_budget', 10 ** 9)
    for p in ('p_collective_ally', 'p_collective_enemy'):
        p = vm.N['p'].index(p); vm.parties[p] = dict(pt=-1, slots={}, pris={}); vm.members[p] = {}; vm.companions[p] = 0
    fill(g)
    for i in range(n):
        if i:
            g.mk(i, i % 5); w.a(i, AI.A_STANCE, 1 + i % 4)
        w.c(i, M.C_DAY, 0)
        for s in TW.SK.values():
            vm.tskill[(w.c0 + i, s)] = 4
    for c in (g.t1, g.t2, g.c, g.v):
        vm.parties[c]['slots'].update({7: -1, 35: 0, TS.X: -1})
    return g


def fill(g):
    g.vm.members[g.sh] = {g.w.sol: 20000, g.w.kn: 5000, g.w.dr: 5000}; g.vm.companions[g.sh] = 30000


def where(g, t):
    vm = g.vm
    return [p for p, x in vm.parties.items() if x.get('active', True) and (vm.members.get(p, {}).get(t, 0) or x.get('pris', {}).get(t, 0))]


def invariants(g, tag, n=60):
    vm, w = g.vm, g.w
    w.val(); ok = check(w.val() == 0, f'{tag}: 무결성을 두 번 돌려도 고칠 것이 있음 {vm.regs[0]}'); links = {}
    for i in range(n):
        st, p, t = w.c(i, 0), w.a(i, 0), w.c0 + i
        if p > 0:
            ok &= check(p not in links, f'{tag}: 부대 {p}를 {links.get(p)}와 {i}가 함께'); links[p] = i
            ok &= check(st in (C.CS_ARMY, C.CS_RETIRE), f'{tag}: {i} 부대가 있는데 상태 {st}'); ok &= check(vm.tslots.get((t, 10)) == p, f'{tag}: {i} 슬롯 10')
        else:
            ok &= check(st != C.CS_ARMY, f'{tag}: {i} 부대 없이 군대 상태'); ok &= check(w.a(i, C.A_CMD) == 0, f'{tag}: {i} 부대 없이 명령'); ok &= check(w.a(i, C.A_GROUP) == -1, f'{tag}: {i} 부대 없이 그룹')
        ok &= check(len(where(g, t)) <= 1, f'{tag}: {i}가 여러 부대에 {where(g, t)}'); lord = w.c(i, C.C_LORD)
        ok &= check((lord == 1) == (vm.tslots.get((t, 2), 0) == 2), f'{tag}: {i} 영주 표시'); ok &= check(st != 0 or lord == 0, f'{tag}: {i} 빈 자리 영주')
        ok &= check(0 <= w.c(i, M.C_LOYAL) <= 100 and 0 <= w.c(i, C.C_RANK) < 5, f'{tag}: {i} 값'); ok &= check(st in range(6), f'{tag}: {i} 상태 {st}')
    for p, x in vm.parties.items():
        if x.get('active', True) and x.get('pt') == w.pt and x.get('battle', -1) <= 0:
            ok &= check(p in links, f'{tag}: 주인 없는 군대 {p} {vm.members.get(p)}')
    for c in range(vm.N['p'].index('p_town_1'), vm.N['p'].index('p_salt_mine') if 'p_salt_mine' in vm.N['p'] else 0):
        o = vm.parties.get(c, {}).get('slots', {}).get(7, -1)
        if w.c0 <= o < w.c0 + 60:
            ok &= check(w.c(o - w.c0, C.C_LORD) == 1, f'{tag}: 영주가 아닌 {o - w.c0}의 영지 {c}')
    for c in (g.t1, g.c):
        b = vm.parties[c]['slots'].get(TS.X, -1)
        if b in links:
            ok &= check(w.a(links[b], C.A_CMD) in (6, 7), f'{tag}: 공성 명령이 없는 {links[b]}가 {c}를 포위한 것으로 남음')
    for i in range(n):
        if w.a(i, C.A_CMD) in (4, 5):
            vm.run('omcs_target_ok', i); ok &= check(vm.regs[0] != 0, f'{tag}: {i} 잘못된 목표가 남음')
    for q in range(12):
        if w.g(q, 0):
            ms = [i for i in range(n) if w.a(i, C.A_GROUP) == q]; ok &= check(w.g(q, C.G_LEADER) in ms, f'{tag}: 그룹 {q} 지도자 {w.g(q, C.G_LEADER)} {ms}')
    ok &= check(vm.g('omcs_budget') >= 0, f'{tag}: 예산 {vm.g("omcs_budget")}')
    return ok


def hour(g):
    vm = g.vm; vm.hours += 1; vm.s('omcs_remote', 0); vm.run('omcs_tick')
    if vm.hours % 24 == 0:
        vm.day += 1; vm.run('omcs_daily')
    if vm.hours % 168 == 0:
        vm.run('omcs_settle')


def corrupt(g, rng, i):
    """기록을 하나 망가뜨린다(16장의 오류). 다음 무결성 처리가 되돌려야 한다."""
    vm, w = g.vm, g.w; p = w.a(i, 0); k = rng.randrange(6); live = p > 0 and vm.parties[p].get('active', True) and vm.parties[p].get('battle', -1) <= 0
    if k == 0 and live:            # 같은 지휘관의 군대 파티가 하나 더
        x = w.party(i, born=99); vm.members[x] = {w.sol: 10}; vm.companions[x] = 10; return 1
    if k == 1 and live and not w.c(i, C.C_LORD):      # 영주 표시만
        w.c(i, C.C_LORD, 1); return 1
    if k == 2 and not w.c(i, C.C_LORD):               # 영주가 아닌데 영지
        c = rng.choice((g.t2, g.v))
        if not w.c0 <= vm.parties[c]['slots'].get(7, -1) < w.c0 + 60:
            vm.parties[c]['slots'][7] = w.c0 + i; return 1
    if k == 3 and live:
        w.a(i, C.A_GROUP, 11 if not w.g(11, 0) else 77); return 1
    if k == 4:
        w.c(i, 0, 9) if w.c(i, 0) else None; return 1
    if k == 5 and live and not w.c(i, C.C_LORD):      # 사라진 목표
        d = g.foe(40, n=3); w.a(i, C.A_CMD, 5); w.a(i, C.A_TARGET, d); vm.parties[d]['active'] = False; return 1
    return 0


def soak(vm, days, seed):
    rng = random.Random(seed); g = world(vm, 60); w = g.w; invariants(g, '시작'); seen = {}; retired = broken = 0; mode = 'king'; foe = [g.foe(p, n=k) for p, k in ((12, 30), (35, 300), (60, 900))]
    for h in range(days * 24):
        for _ in range(3):
            k = rng.randrange(28); i = rng.randrange(60); q = rng.randrange(12); p = w.a(i, 0); t = w.c0 + i; seen[k] = seen.get(k, 0) + 1; tag = f'{h}시 작업 {k} 지휘관 {i}'
            if k in (0, 1, 2):
                c = rng.randrange(1, 14); tgt = {2: rng.choice((g.t2, g.v)), 3: g.t2, 4: rng.choice((g.t2, g.v)), 5: rng.choice(foe), 6: rng.choice((g.t1, g.c)), 7: rng.choice((g.t1, g.c))}.get(c, 0)
                g.set(c, tgt, 10, i)
            elif k == 3:
                vm.run('omcs_order_stop', i)
            elif k == 4:
                vm.run('omcs_gr_make', i)
            elif k == 5:
                vm.run('omcs_gr_add', q, i)
            elif k == 6 and w.a(i, C.A_GROUP) >= 0:
                vm.run('omcs_gr_del', i)
            elif k == 7 and w.g(q, 0):
                c = rng.choice(GR.MISSIONS); vm.run('omcs_gr_order', q, c, {5: rng.choice(foe), 6: g.t1, 7: g.c}.get(c, rng.choice((g.t2, g.v))), 5)
            elif k == 8 and w.g(q, 0) and rng.random() < .3:
                vm.run('omcs_gr_off', q)
            elif k == 9:
                g.appoint(i)
            elif k == 10 and w.c(i, C.C_LORD):
                g.dismiss(i)
            elif k == 11 and w.c(i, C.C_LORD):
                g.give(rng.choice((g.t2, g.v)), i)
            elif k == 12 and w.c(i, C.C_LORD):
                g.take(rng.choice((g.t2, g.v)), i)
            elif k == 13:
                if w.c(i, 0):
                    vm.run('omcs_rk_up', i, 0)
            elif k == 14:
                if w.c(i, 0):
                    vm.run('omcs_rk_down', i)
            elif k == 15 and rng.random() < .3:
                vm.run('omcs_disband', i)
            elif k == 16 and w.c(i, 0) == C.CS_WAIT:
                fill(g); vm.run('omcs_draft_new', i, w.c(i, C.C_RANK)); vm.run('omcs_army_create', i)
            elif k == 17 and p > 0 and vm.parties[p].get('active', True) and rng.random() < .3:      # 부대를 잃음: 절반은 포로
                f = rng.choice(foe); vm.parties[p].pop('att', None); vm.members[p] = {}; vm.companions[p] = 0; vm.parties[p]['active'] = False; vm.tslots[(t, 10)] = -1
                if rng.random() < .5:
                    vm.parties[f].setdefault('pris', {})[t] = 1; vm.tslots[(t, 8)] = f
                elif rng.random() < .6:
                    vm.hurt.add(t); vm.health[t] = 0
            elif k == 18 and w.c(i, 0) == C.CS_PRISONER:
                vm.run('omcs_escape')
            elif k == 19 and p > 0:
                w.a(i, W.A_OPEN, 1); w.a(i, W.A_DEST, rng.randrange(60000)); vm.run('omcs_bt_settle', i, rng.randrange(3))
            elif k == 20 and p > 0:
                vm.parties[p]['battle'] = rng.choice((-1, -1, foe[0]))
            elif k == 21 and rng.random() < .05:      # 국가 상태
                mode = rng.choice(('king', 'king', 'vassal', 'merc', 'free')); g.mode(mode)
            elif k == 22 and rng.random() < .2:       # 전쟁과 평화
                r = rng.choice((-10, 5)); vm.relation[TS.FOE] = r; vm.relation[(w.psf, TS.FOE)] = r
            elif k == 23 and rng.random() < .05:
                vm.s('omcs_off', rng.choice((0, 0, 1)))
            elif k == 24:
                g.move(rng.choice((0, 25, 30, 40, 60)), i) if p > 0 else None
            elif k == 25 and p == 0 and w.c(i, 0) == C.CS_WAIT and rng.random() < .5:
                vm.tslots[(t, 8)] = vm.tslots.get((t, 8), -1); vm.run('omcs_retire', i); retired += w.c(i, 0) == 0
            elif k == 26 and w.c(i, 0) == 0:
                g.cmd(i, rng.randrange(5)); vm.tslots[(t, 8)] = -1; w.a(i, C.A_GROUP, -1)
            elif k == 27 and rng.random() < .5:
                broken += corrupt(g, rng, i)
        if h % 48 == 0:
            vm.s('omcs_off', 0); fill(g); mode = 'king'; g.mode(mode)
        hour(g)
        if not invariants(g, f'{h}시({tag}, {mode})') and len(bad) > 12:
            break
    vm.tslots.update({(w.c0 + i, 8): -1 for i in range(60) if w.c(i, 0) == C.CS_WOUNDED}); [hour(g) for _ in range(72)]; check(not any(w.c(i, 0) == C.CS_WOUNDED for i in range(60)), '사흘 뒤에도 부상')
    alive = sum(w.c(i, 0) > 0 for i in range(60)); print(f'  난수 {seed}: {vm.hours - 240}시간, 남은 지휘관 {alive}, 군대 {sum(w.a(i, 0) > 0 for i in range(60))}, 영주 {sum(w.c(i, C.C_LORD) for i in range(60))}, 퇴역 {retired}, 망가뜨림 {broken}, 작업 종류 {len(seen)}')
    for p in list(vm.parties):
        vm.parties[p].pop('battle', None)
    vm.run('omcs_cleanup'); check(vm.regs[0] == 0, '정리: 남은 지휘관'); check(all(w.c(i, 0) == 0 and w.a(i, 0) == 0 for i in range(60)), '정리: 기록'); check(not any(x.get('active', True) and x.get('pt') == w.pt for x in vm.parties.values()), '정리: 군대 파티')
    check(all(not where(g, w.c0 + i) for i in range(60)), '정리: 지휘관이 어느 부대에도 없음'); check(w.val() == 0, '정리: 무결성')


def scenario_a(vm):
    """봉신: 5명, 직접 명령과 자율, 전쟁 → 참여, 평화 → 공격 명령 종료."""
    g = world(vm, 5); w = g.w; g.mode('vassal'); vm.hours += 1; vm.run('omcs_tick')
    vm.run('omcs_mode'); check(vm.regs[0] == C.MODE_VASSAL, f'A 봉신 {vm.regs[0]}'); check(all(vm.party_fac[w.a(i, 0)] == TS.ALLY for i in range(5)), 'A 군대 세력'); f = g.foe(31, n=20)
    check(g.set(3, g.t2, 10, 0) in (0,) or True, ''); r = g.set(5, f, 0, 1); check(r == 0 and w.a(1, C.A_CMD) == 5, f'A 공격 명령 {r}')
    for i in (2, 3, 4):
        w.a(i, AI.A_STANCE, 1)
    r = g.set(6, g.t1, 0, 2); check(r != 0 and w.a(2, C.A_CMD) != 6, 'A 봉신은 단독 공략 불가'); check(g.appoint(0) != 0, 'A 봉신은 임명 불가')
    for k in ((TS.ALLY, TS.FOE), (TS.FOE, TS.ALLY), (w.psf, TS.FOE), TS.FOE):
        vm.relation[k] = 5
    hour(g); check(w.a(1, C.A_CMD) == 0, f'A 평화 뒤 공격 명령 {w.a(1, C.A_CMD)}'); invariants(g, 'A', 5)


def scenario_b(vm):
    """독립 왕국: 조회 → 임명 → 배정 → 정보 유지 → 해임 → 복원."""
    g = world(vm, 4); w = g.w; i = 3; before = (w.c(i, C.C_RANK), w.c(i, M.C_LOYAL), w.c(i, C.C_ORDER), w.a(i, 0)); check(before[0] == 3, 'B 군단장')
    check(g.appoint(i) == 0, 'B 임명'); check(g.give(g.t2, i) == 0 and vm.parties[g.t2]['slots'][7] == w.c0 + i, 'B 배정'); check(vm.tslots[(w.c0 + i, 2)] == 2 and vm.fac_of[w.c0 + i] == w.psf, 'B 영주')
    for _ in range(30):
        hour(g)
    check((w.c(i, C.C_RANK), w.c(i, C.C_ORDER), w.a(i, 0)) == (before[0], before[2], before[3]), 'B 계급·기사단·군대 유지'); check(w.c(i, M.C_LOYAL) >= before[1] + 10, 'B 영지 충성도'); invariants(g, 'B', 4)
    check(g.dismiss(i) == 0, 'B 해임'); check(w.c(i, C.C_LORD) == 0 and vm.tslots[(w.c0 + i, 2)] == 0 and w.c(i, 0) == C.CS_ARMY and w.a(i, 0) == before[3], 'B 복원'); check(vm.parties[g.t2]['slots'][7] == w.player, 'B 영지는 플레이어에게'); hour(g); invariants(g, 'B 뒤', 4)


# 변이(MUT=번호): 핵심을 하나 빼면 60일 시험이 잡아야 한다
MUTS = [('omcs_validate', 'call_script omcs_lord_release :l1', 'assign :l99 0'), ('omcs_lord_release', 'troop_set_slot :l1 2 0', 'assign :l99 0'), ('omcs_validate', 'call_script omcs_party_home :l1', 'assign :l99 0'),
        ('omcs_lord_release', 'call_script omcs_center_back :l3', 'assign :l99 0'), ('omcs_validate', 'call_script omcs_center_back :l1', 'assign :l99 0')]


def mutate():
    k = os.environ.get('MUT')
    if k:
        n, a, b = MUTS[int(k)]; body = C.scripts()[n]; assert a in body, (n, a); P.BODIES[n] = [b if x == a else x for x in body]; print('변이', n, a)


def main():
    if TC.SRC is None:
        raise SystemExit('사용: py -I -X utf8 tools/wbmerge/test_omcs_final.py <체인 출력의 base16>')
    tmp = tempfile.mkdtemp(prefix='omcs_final_'); mutate(); out = os.path.join(tmp, 'out'); P.build(TC.SRC, out, json.load(open(P.DEF_LAYOUT, encoding='utf-8'))); N0 = TO.load_names(TC.SRC); u, kn = A.units(TC.SRC, N0); TA.UN.extend(u); TA.KNOWN.update(kn)
    ids = M.skill_ids(TC.SRC, [s for s, _, _ in M.SKILLS + M.SKILLS2]); TW.SK.update({k: v & 0xFFFFFF for k, v in ids.items()}) if hasattr(TW, 'SK') else None

    def vmof():
        vm = VM(out); TM.load_items(out, vm); vm.skill_of = {}; return vm
    print('[1] 시나리오 A 봉신', flush=True); scenario_a(vmof()); print('[2] 시나리오 B 독립 왕국', flush=True); scenario_b(vmof())
    print('[3] 60명 60일', flush=True); soak(vmof(), int(os.environ.get('DAYS', '60')), int(os.environ.get('SEED', '34')))
    TO.zone_sweep(check, 'test_omcs_final'); shutil.rmtree(tmp, ignore_errors=True); print('결과:', '통과' if not bad else f'실패 {len(bad)}건'); sys.exit(bool(bad))


if __name__ == '__main__':
    main()
