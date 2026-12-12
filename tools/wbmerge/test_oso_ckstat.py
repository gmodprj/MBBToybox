"""OSO_24 개인 기사단 능력치 강화 시험(oso_ckstat.py). 16단계 생성 결과를 test_oso.py의 해석기로 실행한다.

실행: py -I -X utf8 tools/wbmerge/test_oso_ckstat.py <15단계 출력(체인 출력의 base15)>

1. 설정: B 40개(기사·하사관 x 속성 4·숙련 7·기술 9)와 A 비용 3개, 쪽 4개의 줄 수, 변수 배치 끝, 쪽 제목.
2. B 소급 반영: 목표 = 단계 x 설정(속성·기술 /10), 더한 양 기록, 다시 불러도 그대로, 설정·단계를 바꾸면 차이만, 기술 15 상한(실제로 바뀐 양만 기록).
   _save에는 같은 양만 더한다(통째로 복사하면 이름이 덮인다). 상·하한에서 잘린 차이는 목표가 바뀔 때까지 다시 넣지 않는다. 옛 세이브(지난 목표 없음)는 기록을 지난 목표로 본다.
3. 반영 시점: 설정 저장, 매일, 전투력 강화 뒤, 게임 시작·세이브 불러오기.
4. A 비용·적용: 올린 것만 비용(기술은 x 새 등급), 비용 무료 치트·치트 모드는 0, 자금 부족이면 그대로, 하사관, _save 복사, 기록.
5. 화면: 문구·숫자 상자·겹침·폭·하단 대칭, 숫자 바꾸기(색·원래 값·비용 줄), 확인 패널, 되돌리기, 병종 바꾸기, 뒤로, 치트 모드(바로 적용·장비 고르기).
6. 치트 장비: 장비 화면에서 돌아오면 더미의 장비 칸 0~8을 병종과 _save에 바로(여러 칸), 요새 메뉴가 이 화면을 다시 연다.
7. 진입: 기사단 화면 개인 기사단 탭의 '능력치 수정', 치트 화면의 '개인 기사단', 요새 메뉴 복귀 분기, 장비 메뉴 훅.
"""
import json
import os
import shutil
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, '..', 'pctf'))
import test_oso as TO  # noqa: E402
import test_oso_orders as TT  # noqa: E402
import oso_patch as O  # noqa: E402
import oso_orders as OD  # noqa: E402
import oso_cheat as CH  # noqa: E402
import oso_ckstat as C  # noqa: E402
import phase0_audit as pa  # noqa: E402
import port_items as pi  # noqa: E402
import port_features as PF  # noqa: E402

fails = TT.fails
check = TT.check
world = TT.world
NA, NP = C.NA, C.NP


class VMC(TT.VMX):
    def reset(self):
        super().reset(); self.disp = {}

    def extra(self, n, a, v, loc):
        if n == 'overlay_set_display':
            self.disp[v(0)] = v(1); return True
        return super().extra(n, a, v, loc)


def defaults():
    with open(O.DEF_CONFIG, encoding='utf-8') as f:
        cfg = json.load(f)
    P, _ = O.make_params(cfg)
    return cfg, {k: d for k, d, *_ in P}, P


def skill_ids(out):
    sk = [x.split()[0] for x in open(os.path.join(out, 'skills.txt'), encoding='utf-8').read().splitlines()[1:] if x.startswith('skl_')]
    return [sk.index(f'skl_{s}') for s, _ in C.SKILLS]


def stat(vm, trp, i, sid):
    k = C.kind(i); idx = i if k == 0 else i - NA if k == 1 else sid[i - NA - NP]
    return vm.stats.get((vm.trp[trp], k, idx), TT.STAT0[k])


def set_stat(vm, trp, i, sid, x):
    k = C.kind(i); idx = i if k == 0 else i - NA if k == 1 else sid[i - NA - NP]
    vm.stats[(vm.trp[trp], k, idx)] = x


def want(dflt, t, i, stage):
    d = dflt[C.key(t, i)]
    return stage * d if C.kind(i) == 1 else stage * d // 10


def param_tests(P):
    print('[1] 설정')
    ck = [x for x in P if x[0].startswith(C.LATE_KEYS)]
    check(len(ck) == 2 * C.NST + 3, f'설정 수 {len(ck)}')
    pg = C.page_base()
    for n, (t, *_r) in enumerate(C.TROOPS):
        for i in range(C.NST):
            x = next(p for p in P if p[0] == C.key(t, i))
            lo, hi = (0, 60) if C.kind(i) == 1 else (0, 30) if C.kind(i) == 0 else (0, 15)
            check((x[2], x[3], x[5]) == (lo, hi, pg + 2 * n + (C.kind(i) == 2)) and x[4], f'{x[0]} 범위·쪽 {x[2:]}')
    cost = [p for p in P if p[0].startswith('ckc_')]
    check([p[0] for p in cost] == ['ckc_attr', 'ckc_prof', 'ckc_skill'] and all(p[5] == O.FACILITIES.index('cko') + 1 for p in cost), f'비용 설정 {cost}')
    rows = {}
    for p in P:
        rows[p[5]] = rows.get(p[5], 0) + 1
    check(all(rows[p] <= O.CFG_ROWS for p in rows if p >= 0) and [rows[pg + k] for k in range(4)] == [11, 9, 11, 9], f'쪽별 줄 {[rows.get(pg + k) for k in range(4)]}, 지부 쪽 {rows[O.FACILITIES.index("cko") + 1]}')
    lay = O.load_json(O.DEF_LAYOUT)['vars']
    check(lay[226:226 + len(ck)] == [f'oso_c_{p[0]}' for p in ck] and len(lay) >= 226 + len(ck), f'변수 배치 226~ {lay[226:229]} ({len(lay)}개)')      # 그 뒤는 A151 oso_c_ei_repeat(test_oso_eximp)
    check(O.load_json(O.DEF_LAYOUT)['base'] + len(lay) <= 2400, '변수가 OMCS(2400) 앞에서 끝남')
    check(all(f'cfg_pg_ck{k}' in O.TEXT_OF for k in range(4)), '쪽 제목 문구')
    check(set(range(C.APPLIED, C.APPLIED + C.NST)) | set(range(960, 980)) <= PF.SLOT_RESERVED['trp'] and getattr(C, 'LAST', 0) == 960, '기록·지난 목표 슬롯을 10단계 재배정이 고르지 않는다')
    check(O.NEW_SCRIPTS[-len(C.SCRIPTS):] == C.SCRIPTS and O.NEW_PRSNT[-1] == C.PRSNT and OD.CKS_BTN == C.OD_BTN and CH.CKS_SLOT == C.CH_BTN, '이름 목록·버튼 슬롯이 맞다')


def bonus_tests(out, dflt, sid):
    print('[2] B 소급 반영')
    vm = VMC(out); T = vm.trp; K, S = T['trp_player_knight'], T['trp_player_sergeant']
    troops = [(t, trp, save) for t, _tn, trp, save in C.TROOPS]

    def all_ok(stage, label):
        bad = []
        for t, trp, _ in troops:
            for i in range(C.NST):
                w = want(dflt, t, i, stage)
                if stat(vm, trp, i, sid) != TT.STAT0[C.kind(i)] + w or vm.tslots.get((T[trp], C.APPLIED + i), 0) != w:
                    bad.append((trp, i, stat(vm, trp, i, sid), w))
        check(not bad, f'{label}: {bad[:4]}')
    world(vm); vm.tslots[(K, C.IMP_SLOT)] = 3; vm.run('oso_ck_bonus')
    all_ok(3, '3단계')
    check(stat(vm, 'trp_player_knight', 0, sid) == 13 and stat(vm, 'trp_player_knight', NA, sid) == 160 and stat(vm, 'trp_player_knight', NA + NP, sid) == 4, '3단계 근력 13, 한손 160, 강인함 4')
    cp = [s for s in vm.stub if s[0] == 'copy_complete_troop']
    check(cp == [], f'_save를 통째로 복사하지 않음 {cp}')
    check(all(stat(vm, trp, i, sid) == stat(vm, save, i, sid) for _t, trp, save in troops for i in range(C.NST)), '_save에도 같은 양')
    vm.raised = []; vm.stub = []; vm.run('oso_ck_bonus'); check(not vm.raised and not vm.stub, f'다시 불러도 그대로 {vm.raised[:2]}')
    vm.s('oso_c_ckb_k_str', 20); vm.run('oso_ck_bonus')
    check(stat(vm, 'trp_player_knight', 0, sid) == 16 and len(vm.raised) == 2 and not vm.stub, f'설정을 바꾸면 차이만(근력 16, 병종과 _save) {vm.raised}')
    vm.s('oso_c_ckb_k_str', dflt['ckb_k_str']); vm.tslots[(K, C.IMP_SLOT)] = 10; vm.run('oso_ck_bonus'); all_ok(10, '10단계')
    vm.tslots[(K, C.IMP_SLOT)] = 0; vm.run('oso_ck_bonus'); all_ok(0, '0단계로 되돌림')
    # 기술 15 상한: 실제로 바뀐 양만 적고, 설정을 내리면 그만큼만 뺀다
    i = NA + NP
    world(vm); vm.stats = {}; set_stat(vm, 'trp_player_knight', i, sid, 14); vm.tslots[(K, C.IMP_SLOT)] = 10; vm.s(f'oso_c_{C.key("k", i)}', 15); vm.run('oso_ck_bonus')
    check(stat(vm, 'trp_player_knight', i, sid) == 15 and vm.tslots.get((K, C.APPLIED + i)) == 1, f'기술 상한 {stat(vm, "trp_player_knight", i, sid)}, 기록 {vm.tslots.get((K, C.APPLIED + i))}')
    vm.s(f'oso_c_{C.key("k", i)}', 0); vm.run('oso_ck_bonus')
    check(stat(vm, 'trp_player_knight', i, sid) == 14 and vm.tslots.get((K, C.APPLIED + i)) == 0, '설정 0이면 원래대로')
    world(vm); vm.stats = {}; vm.tslots[(K, C.IMP_SLOT)] = 99; vm.run('oso_ck_bonus'); check(stat(vm, 'trp_player_knight', 0, sid) == 10 + 10 * dflt['ckb_k_str'] // 10, '단계는 10까지로 자름')
    load_tests(vm, out, dflt, sid)
    clip_tests(vm, dflt, sid)


def load_tests(vm, out, dflt, sid):
    """불러오기 때 _save를 통째로 덮지 않음(OSO2-C01·T01): 불러온 직후 병종 이름은 txt 기본값이라 병종 → _save 복사가 돌면 바꾼 이름이 사라진다."""
    T = vm.trp; K, S = T['trp_player_knight'], T['trp_player_sergeant']
    hook = [ops for f, w, ops in pa.walk(out) if (f, w) == ('scripts', 'wse_savegame_loaded')][0]; oc = pi.OPC['call_script']
    k = next(j for j, (c, a) in enumerate(hook) if c & 0xFFFFFFF == oc and vm.N['script'][a[0] & 0xFFFFFF] == 'oso_cfg_load')
    world(vm); vm.stats = {}; vm.stub = []; vm.tslots[(K, C.IMP_SLOT)] = 3; vm.ops(hook[k:])
    cp = [s for s in vm.stub if s[0] == 'copy_complete_troop' and s[1] in (K, S)]
    check(cp == [], f'불러오기 때 _save를 통째로 덮지 않음 {cp}')
    bad = [(trp, i) for t, _tn, trp, save in C.TROOPS for i in range(C.NST) if not stat(vm, trp, i, sid) - TT.STAT0[C.kind(i)] == stat(vm, save, i, sid) - TT.STAT0[C.kind(i)] == want(dflt, t, i, 3)]
    check(not bad, f'불러오기 때 병종과 _save가 같은 양만큼 오름 {bad[:4]}')


def clip_tests(vm, dflt, sid):
    """상·하한에서 잘린 차이(OSO2-C02·T02). 목표가 바뀔 때만 한 번 움직인다."""
    kn, sv = 'trp_player_knight', 'trp_player_knight_save'; K = vm.trp[kn]; sk = NA + NP
    cfg = lambda i, x: vm.s(f'oso_c_{C.key("k", i)}', x)  # noqa: E731
    rec = lambda i: vm.tslots.get((K, C.APPLIED + i), 0)  # noqa: E731

    def fresh(i, x, stage=10, c=None):
        world(vm); vm.stats = {}; vm.tslots[(K, C.IMP_SLOT)] = stage
        for t in (kn, sv):
            set_stat(vm, t, i, sid, x)
        if c is not None:
            cfg(i, c)
    fresh(sk, 14, c=15); vm.run('oso_ck_bonus'); a = stat(vm, kn, sk, sid), rec(sk)
    set_stat(vm, kn, sk, sid, 10); vm.run('oso_ck_bonus')
    check(a == (15, 1) and (stat(vm, kn, sk, sid), rec(sk)) == (10, 1), f'상한에서 잘린 뒤 직접 내린 값이 남음 {a} -> {stat(vm, kn, sk, sid)}, 기록 {rec(sk)}')
    cfg(sk, 0); vm.run('oso_ck_bonus'); check((stat(vm, kn, sk, sid), rec(sk)) == (9, 0), f'설정 0: 더했던 만큼만 빠짐 {stat(vm, kn, sk, sid)}')
    fresh(0, 10, c=10); vm.run('oso_ck_bonus'); a = stat(vm, kn, 0, sid), rec(0)
    set_stat(vm, kn, 0, sid, 5); cfg(0, 0); vm.run('oso_ck_bonus'); b = stat(vm, kn, 0, sid), rec(0)
    set_stat(vm, kn, 0, sid, 20); vm.run('oso_ck_bonus')
    check((a, b) == ((20, 10), (1, 6)) and stat(vm, kn, 0, sid) == 20, f'하한에서 잘린 뒤 올린 값이 남음 {a} {b} -> {stat(vm, kn, 0, sid)}')
    fresh(0, 60, c=0); set_stat(vm, kn, NA, sid, 1000); cfg(NA, 0); vm.tslots[(K, C.APPLIED)] = 2; vm.tslots[(K, C.APPLIED + NA)] = 10; vm.run('oso_ck_bonus')
    check((stat(vm, kn, 0, sid), stat(vm, kn, NA, sid)) == (58, 990), f'경계: 근력 60·한손 1000에서 설정 0 {stat(vm, kn, 0, sid)} {stat(vm, kn, NA, sid)}')
    fresh(sk, 14, c=15); vm.run('oso_ck_bonus'); vm.calls = []; vm.stub = []; vm.raised = []; vm.run('oso_ck_bonus')
    check('oso_cks_add' not in vm.calls and not vm.stub and not vm.raised, f'목표가 그대로면 연산 없음 {[c for c in vm.calls if c == "oso_cks_add"]} {vm.stub[:2]}')
    # 옛 세이브: 기록(940~959)만 있고 지난 목표(960~979)는 0. 첫 호출은 목표와 기록의 차이를 넣는다
    fresh(0, 15, c=10); vm.tslots[(K, C.APPLIED)] = 5; vm.run('oso_ck_bonus')
    check((stat(vm, kn, 0, sid), rec(0)) == (20, 10) and all(stat(vm, kn, i, sid) == TT.STAT0[C.kind(i)] + want(dflt, 'k', i, 10) for i in range(1, C.NST)), f'옛 세이브 첫 호출은 전과 같은 값 {stat(vm, kn, 0, sid)} {rec(0)}')


def calls(vm, name):
    oc = pi.OPC['call_script']
    return [vm.N['script'][a[0] & 0xFFFFFF] for o, a in vm.scripts[name] if o & 0xFFFFFFF == oc]


def hook_tests(out, dflt, sid):
    print('[3] 반영 시점')
    vm = VMC(out); T = vm.trp; K = T['trp_player_knight']
    for name in ('oso_cfg_save', 'oso_daily'):
        world(vm); vm.stats = {}; vm.tslots[(K, C.IMP_SLOT)] = 2; vm.run(name)
        check(stat(vm, 'trp_player_knight', 0, sid) == 10 + want(dflt, 'k', 0, 2), f'{name} 뒤 반영 {stat(vm, "trp_player_knight", 0, sid)}')
    check(calls(vm, 'oso_cfg_save')[-1:] == ['oso_ck_bonus'] and calls(vm, 'oso_daily')[:1] == ['oso_ck_bonus'], '설정 저장 끝, 매일 처음')
    world(vm, cko=1); vm.stats = {}; vm.tslots[(T['trp_player'], 7)] = 10 ** 5; vm.run('oso_imp_do', K)
    check(vm.tslots[(K, C.IMP_SLOT)] == 1 and vm.tslots.get((K, C.APPLIED)) == want(dflt, 'k', 0, 1) and calls(vm, 'oso_imp_do')[-1:] == ['oso_ck_bonus'], '전투력 강화 뒤 반영')
    check(vm.regs.get(0) == 1, f'전투력 강화 성공은 reg0 1 {vm.regs.get(0)}')
    for name in ('game_start', 'wse_savegame_loaded'):
        c = calls(vm, name)
        check('oso_ck_bonus' in c and c.index('oso_cfg_load') < c.index('oso_ck_bonus'), f'{name}: 설정을 읽은 뒤 반영 {c[-6:]}')


def pend(vm, vals):
    T = vm.trp
    for i, x in enumerate(vals):
        vm.tslots[(T[C.CK], C.PEND + i)] = x


def base_vals(vm, trp, sid):
    return [stat(vm, trp, i, sid) for i in range(C.NST)]


def apply_tests(out, dflt, sid):
    print('[4] A 비용·적용')
    vm = VMC(out); T = vm.trp; K, S = T['trp_player_knight'], T['trp_player_sergeant']
    i_if = NA + NP
    world(vm); vm.stats = {}; vm.s('oso_ck_troop', 0); vm.tslots[(T[C.CK], C.MODE)] = 0
    v = base_vals(vm, 'trp_player_knight', sid); v[0] = 15; v[1] = 8; v[NA] = 150; v[i_if] = 5; pend(vm, v)
    cost = 5 * dflt['ckc_attr'] + 50 * dflt['ckc_prof'] + (5 * 6 - 3 * 4) // 2 * dflt['ckc_skill']
    vm.run('oso_cks_cost'); check((vm.regs[0], vm.regs[1]) == (cost, 4), f'비용 {vm.regs[0]}(기대 {cost}), 바꾼 곳 {vm.regs[1]}')
    vm.s('oso_ch_free', 1); vm.run('oso_cks_cost'); check(vm.regs[0] == 0 and vm.regs[1] == 4, '비용 무료 치트'); vm.s('oso_ch_free', 0)
    vm.tslots[(T[C.CK], C.MODE)] = 1; vm.run('oso_cks_cost'); check(vm.regs[0] == 0, '치트 모드는 무료'); vm.tslots[(T[C.CK], C.MODE)] = 0
    f0 = vm.g('oso_funds'); w0 = vm.g('oso_wk_out'); vm.stub = []; vm.msgs = []; vm.run('oso_cks_apply')
    check(vm.regs[0] == 1 and base_vals(vm, 'trp_player_knight', sid) == v and vm.g('oso_funds') == f0 - cost and vm.g('oso_wk_out') == w0 + cost, f'적용 {base_vals(vm, "trp_player_knight", sid)[:5]}')
    check(('copy_complete_troop', K, T['trp_player_knight_save'], 0) in vm.stub and vm.tslots.get((T[O.STORE], O.LOG_SLOT + 2)) == C.LOG_KIND and vm.tslots.get((T[C.CK], C.READY)) == 0, '_save 복사, 기록, 다시 읽기')
    check(vm.msgs and '4곳을 바꿨습니다' in vm.msgs[-1] and f'(기사단 자금 -{cost} 디나르)' in vm.msgs[-1], f'알림 {vm.msgs}')
    check(all(vm.tslots.get((K, C.APPLIED + i), 0) == 0 for i in range(C.NST)), '직접 수정은 B 기록을 건드리지 않는다')
    world(vm, funds=1000); vm.stats = {}; v = base_vals(vm, 'trp_player_knight', sid); v[0] = 20; pend(vm, v); vm.run('oso_cks_apply')
    check(vm.regs[0] == 0 and stat(vm, 'trp_player_knight', 0, sid) == 10 and vm.g('oso_funds') == 1000, '자금 부족이면 그대로')
    world(vm, funds=0); vm.stats = {}; v = base_vals(vm, 'trp_player_knight', sid); v[2] = 5; pend(vm, v); vm.run('oso_cks_apply')
    check(vm.regs[0] == 1 and stat(vm, 'trp_player_knight', 2, sid) == 5, '내리기만은 비용 없이')
    world(vm); vm.stats = {}; vm.s('oso_ck_troop', 1); vm.stub = []; v = base_vals(vm, 'trp_player_sergeant', sid); v[NA + NP + 8] = 7; pend(vm, v); vm.run('oso_cks_apply')
    check(stat(vm, 'trp_player_sergeant', NA + NP + 8, sid) == 7 and stat(vm, 'trp_player_knight', NA + NP + 8, sid) == 3 and ('copy_complete_troop', S, T['trp_player_sergeant_save'], 0) in vm.stub, '하사관')
    world(vm); vm.stats = {}; vm.s('oso_ck_troop', 0); pend(vm, base_vals(vm, 'trp_player_knight', sid)); vm.run('oso_cks_apply'); check(vm.regs[0] == 0, '바꾼 곳이 없으면 그대로')


def screen_tests(out, sid):
    print('[5] 화면')
    vm = VMC(out); T = vm.trp
    PR = {}
    for f, w, ops in pa.walk(out):
        if f == 'presentations':
            PR.setdefault(w, []).append(ops)
    S = PR[C.PRSNT]; ov = lambda k: vm.tslots[(T[C.CK], k)]  # noqa: E731
    CKT = T[C.CK]

    def load():
        vm.overlays.clear(); vm.ovpos.clear(); vm.ovsize.clear(); vm.ovflag.clear(); vm.disp = {}; vm.next_ov = 0; vm.opened = []; vm.ops(S[0])
        return [o[1] for o in vm.overlays.values() if o[1]]

    def setup(mode=0, funds=10 ** 7):
        world(vm, cko=1, funds=funds); vm.stats = {}; vm.s('oso_ck_troop', 0); vm.tslots[(CKT, C.MODE)] = mode; vm.tslots[(CKT, C.READY)] = 0; vm.s('oso_confirm', 0)
    keep = {(T[O.STORES[9]], k): 7 for k in range(0, 130)} | {(T[O.STORES[8]], k): 7 for k in range(0, 130)} | {(CKT, k): 7 for k in range(200, 205)}      # 군대 프리셋 편성·거점 고르기가 남기는 값
    setup(); vm.tslots.update(keep); tx = load(); vm.ops(S[2], ov(0), 12); vm.ops(S[2], ov(C.SLOT_APPLY)); vm.ops(S[2], ov(O.CONFIRM_SLOTS[0])); load()
    check(CKT == T['trp_oso_store_4'] and all(vm.tslots.get(k) == 7 for k in keep), f'세이브에 남는 다른 기능의 슬롯을 건드리지 않음 {[k for k in keep if vm.tslots.get(k) != 7][:4]}')
    setup(); tx = load()
    for w in ('개인 기사단 능력치 수정', '속성', '무기 숙련도', '기술', '되돌리기', '적용', '뒤로', '기사', '하사관', *[C.name(i) for i in range(C.NST)],
              '단계별 추가 수치는 수치 설정의 개인 기사단 강화 쪽에서 정합니다.'):
        check(w in tx, f'문구 없음: {w}')
    nb = [o for o in vm.overlays.values() if o[0] == 'create_number_box_overlay']
    check(len(nb) == C.NST and [o[2] for o in nb] == base_vals(vm, 'trp_player_knight', sid), f'숫자 상자 {len(nb)} {[o[2] for o in nb][:5]}')
    check(any(t.startswith('바꾼 곳 0개, 비용 0 디나르') for t in tx), f'비용 줄 {[t for t in tx if "바꾼 곳" in t]}')
    check(not TO.overlaps(vm), f'겹침 {TO.overlaps(vm)}'); check(all(TO.text_width(t) < 880 for t in tx), f'폭 {[t for t in tx if TO.text_width(t) >= 880]}')
    fs = TO.foot_sym(vm); check(fs[0] and [b[0] for b in fs[1]] == ['되돌리기', '적용', '뒤로'], f'하단 버튼 {fs[1]}')
    check(all(vm.disp.get(ov(C.SLOT_WAS + i)) == 0 for i in range(C.NST)), '처음엔 원래 값 글자를 숨김')
    vm.ops(S[2], ov(0), 15)
    cost_t = vm.overlays[ov(C.SLOT_COST)][1]
    check(vm.tslots[(CKT, C.PEND)] == 15 and vm.ovcol.get(ov(C.SLOT_LABEL)) == O.GREEN and vm.disp.get(ov(C.SLOT_WAS)) == 1 and '바꾼 곳 1개' in cost_t and f'{5 * 10000} 디나르' in cost_t and not vm.opened,
          f'숫자 바꾸기: 색·원래 값·비용 줄({cost_t}), 화면을 다시 열지 않음')
    vm.ops(S[2], ov(1), 5); check(vm.ovcol.get(ov(C.SLOT_LABEL + 1)) == O.RED, '내리면 빨강')
    vm.ops(S[2], ov(1), 10); check(vm.ovcol.get(ov(C.SLOT_LABEL + 1)) == 0 and vm.disp.get(ov(C.SLOT_WAS + 1)) == 0, '원래 값이면 기본색')
    vm.ops(S[2], ov(C.SLOT_APPLY)); check(vm.g('oso_confirm') == C.CF_APPLY, '비용이 들면 확인 패널')
    tx = load(); check(any(t.endswith('능력치 1곳을 바꿉니다.') for t in tx) and [vm.ovpos[k][1] for k, o in vm.overlays.items() if o[1] and o[1].startswith('비용 ') and '50000 디나르' in o[1]] == [390] and not TO.overlaps(vm), f'패널(R2-WD30 두 줄을 따로) {tx}')
    vm.ops(S[2], ov(O.CONFIRM_SLOTS[0])); check(stat(vm, 'trp_player_knight', 0, sid) == 15 and vm.g('oso_confirm') == 0 and vm.opened == [C.PRSNT], '패널 확인 → 적용')
    setup(); load(); vm.ops(S[2], ov(0), 30); vm.ops(S[2], ov(C.SLOT_REVERT)); load()
    check(vm.tslots[(CKT, C.PEND)] == 10 and [o[2] for o in vm.overlays.values() if o[0] == 'create_number_box_overlay'][0] == 10, '되돌리기')
    vm.ops(S[2], ov(C.SLOT_S)); check(vm.g('oso_ck_troop') == 1 and vm.tslots[(CKT, C.READY)] == 0 and vm.opened == [C.PRSNT], '하사관으로')
    setup(); load(); vm.ops(S[2], ov(2), 5); vm.ops(S[2], ov(C.SLOT_APPLY)); check(vm.g('oso_confirm') == 0 and stat(vm, 'trp_player_knight', 2, sid) == 5, '내리기만은 바로 적용')
    setup(funds=0); load(); vm.ops(S[2], ov(0), 20)
    check(vm.ovcol.get(ov(C.SLOT_COST)) == O.RED, '자금이 모자라면 비용 줄 빨강')
    vm.ops(S[2], ov(C.SLOT_APPLY)); tx = load()
    check(any('바꿀 수 없습니다' in t for t in tx) and '확인' not in tx and '취소' in tx, f'자금 부족 패널 {tx}')
    check([vm.ovpos[k][1] for k, o in vm.overlays.items() if o[1] and o[1].startswith('비용 ')] == [390] and not TO.overlaps(vm), f'R2-WD30 자금 부족 패널의 둘째 줄 {tx}')
    vm.ops(S[2], ov(O.CONFIRM_SLOTS[1])); check(vm.g('oso_confirm') == 0 and stat(vm, 'trp_player_knight', 0, sid) == 10, '취소')
    setup(); load(); vm.ops(S[2], ov(C.SLOT_BACK)); check(vm.opened == [O.ORDERS] and vm.g('oso_od_tab') == 1, f'뒤로 → 기사단 화면 {vm.opened}')
    load(); vm.key = 1; vm.opened = []; vm.ops(S[1]); vm.key = None; check(vm.opened == [O.ORDERS], 'Esc → 기사단 화면')
    vm.msgs = []; load(); vm.ops(S[2], ov(C.SLOT_APPLY)); check(vm.msgs == ['바꾼 능력치가 없습니다.'], f'바꾼 것 없음 {vm.msgs}')
    # R2-WC33: 고친 값이 있으면 병종을 바꾸지 않고 알린다
    setup(); load(); vm.ops(S[2], ov(0), 15); vm.msgs = []; vm.ops(S[2], ov(C.SLOT_S))
    check(vm.g('oso_ck_troop') == 0 and vm.msgs[-1:] == ['적용하거나 되돌린 뒤 바꾸십시오.'] and vm.tslots[(CKT, C.PEND)] == 15 and vm.tslots[(CKT, C.READY)] == 1, f'R2-WC33 고친 채 하사관 {vm.g("oso_ck_troop")} {vm.msgs}')
    vm.ops(S[2], ov(C.SLOT_REVERT)); load(); vm.msgs = []; vm.ops(S[2], ov(C.SLOT_S)); check(vm.g('oso_ck_troop') == 1 and not vm.msgs, 'R2-WC33 되돌린 뒤에는 바뀜')
    # R2-WD37: 비용 무료 치트면 비용 안내를 빼고 둘째 안내는 그대로
    for free in (0, 1):
        setup(); vm.s('oso_ch_free', free); tx = load(); check(any('올린 값만 비용이 듭니다' in t for t in tx) == (not free) and '단계별 추가 수치는 수치 설정의 개인 기사단 강화 쪽에서 정합니다.' in tx, f'R2-WD37 비용 안내(무료 {free})')
        check(sum(1 for i in TO.icons(vm) if i[2] == 27) == 2, '일반 모드 하단 아이콘 둘')
    print('    치트 모드')
    setup(mode=1); tx = load()
    for w in ('장비 고르기', '되돌리기', '적용', '뒤로', '맨 왼쪽 병사의 장비를 바꾸면 돌아올 때 바로 바뀝니다(치트).', '요구치에 못 미치는 장비는 놓이지 않습니다.'):
        check(w in tx, f'치트 문구 없음: {w}')
    check(any(t.startswith('갈래: ') for t in tx) and any('치트: 비용 없이 바로 적용' in t for t in tx), '갈래·치트 비용 줄')
    check(not TO.overlaps(vm), f'치트 겹침 {TO.overlaps(vm)}'); fs = TO.foot_sym(vm); check(fs[0] and len(fs[1]) == 4, f'치트 하단 {fs[1]}')
    check(not TO.zone_hits(vm) and [vm.ovpos[k][1] for k, o in vm.overlays.items() if o[1] and o[1].startswith('요구치에')] == [80], f'R2-WC20 둘째 안내 줄 {TO.zone_hits(vm)}')
    check(not [i for i in TO.icons(vm) if i[2] == 27], f'R2-WC32 치트 하단에는 아이콘 없음 {[i for i in TO.icons(vm) if i[2] == 27]}')
    TT.cat_tests(vm, S, ov, load, 'oso_ckstat', C.SLOT_PREV5, C.SLOT_NEXT5); setup(mode=1); load()
    f0 = vm.g('oso_funds'); vm.msgs = []; vm.ops(S[2], ov(0), 40); vm.ops(S[2], ov(C.SLOT_APPLY))
    check(vm.g('oso_confirm') == 0 and stat(vm, 'trp_player_knight', 0, sid) == 40 and vm.g('oso_funds') == f0, '치트: 패널 없이 무료로')
    check(vm.msgs and vm.msgs[-1].endswith('능력치 1곳을 바꿨습니다.') and '디나르' not in vm.msgs[-1], f'치트 적용 알림에 자금 표기 없음 {vm.msgs}')
    c0 = vm.g('oso_ck_cat'); load(); vm.ops(S[2], ov(C.SLOT_NEXT)); check(vm.g('oso_ck_cat') == c0 + 1, '다음 갈래')
    load(); vm.ops(S[2], ov(C.SLOT_PREV)); vm.ops(S[2], ov(C.SLOT_PREV)); check(vm.g('oso_ck_cat') > 1, '처음에서 이전은 끝으로')
    load(); vm.ops(S[2], ov(C.SLOT_BACK)); check(vm.opened == [O.CHEAT], '치트: 뒤로 → 치트 화면')
    # 2026-12-10 사용자 수정: 치트 장비 고르기는 요새 밖에서도 열린다
    vm.msgs = []; vm.jumped = []; vm.closed = False; load(); vm.ops(S[2], ov(C.SLOT_EQ))
    check(vm.jumped == ['menu_upgrade_screen'] and vm.msgs == [] and vm.g('oso_ck_eq') == 2 and vm.player_troop == 'trp_wardrobe' and vm.closed, f'요새 밖: 원본 장비 화면으로 {vm.msgs}')
    # 돈 내고 걸어 둔 교체가 진행 중이면 바로 끝내고 연다(완료일에 고른 칸을 덮지 않게)
    K, KS = T['trp_player_knight'], T['trp_player_knight_save']; bi = 100; vm.items[bi] = (0, 0, 0, 1)
    vm.s('g_pop_upgrade_knight_days', 2); vm.s('g_pop_upgrade_knight_slot', 3); vm.s('g_pop_upgrade_knight_item', bi)
    vm.msgs = []; vm.jumped = []; vm.stub = []; vm.closed = False; load(); vm.ops(S[2], ov(C.SLOT_EQ))
    check(vm.g('g_pop_upgrade_knight_days') == 0 and vm.inv.get((KS, 3), [None])[0] == bi, f'교체 중: 걸어 둔 아이템을 _save 칸에 {vm.inv.get((KS, 3))}')
    cp = [s for s in vm.stub if s[0] == 'copy_complete_troop']
    check(cp == [('copy_complete_troop', K, KS, 0), ('copy_complete_troop', KS, K, 1)], f'교체 중: 매일 트리거와 같은 복사 {cp}')
    check(vm.msgs and vm.msgs[0].startswith('진행 중이던') and vm.msgs[0].endswith('장비 교체를 바로 끝냈습니다.') and vm.jumped == ['menu_upgrade_screen'], f'교체 중: 알리고 장비 화면으로 {vm.msgs}')
    check(vm.msgcol[-1] is None, f'R2-C09 어두운 장비 창 위의 알림은 기본색 {vm.msgcol[-1]}')
    vm.s('oso_ck_troop', 1); vm.s('g_pop_upgrade_knight_days', 4); vm.s('g_pop_upgrade_squire_days', 0); vm.stub = []; vm.msgs = []; vm.jumped = []
    load(); vm.ops(S[2], ov(C.SLOT_EQ))
    check(vm.g('g_pop_upgrade_knight_days') == 4 and not [s for s in vm.stub if s[0] == 'copy_complete_troop'] and vm.msgs == [] and vm.g('g_pop_upgrade_troop') == T['trp_player_sergeant'],
          '하사관을 고르면 기사의 교체는 건드리지 않음')
    vm.s('oso_ck_troop', 0); vm.s('g_pop_upgrade_knight_days', 0)
    mp, sh = vm.N['p'].index('p_main_party'), vm.N['p'].index(O.SH); vm.pos[mp] = vm.pos[sh] = 5
    vm.jumped = []; load(); vm.ops(S[2], ov(C.SLOT_EQ))
    check(vm.jumped == ['menu_upgrade_screen'] and vm.g('oso_ck_eq') == 2 and vm.g('g_pop_upgrade_troop') == T['trp_player_knight'] and vm.player_troop == 'trp_wardrobe' and vm.closed, '요새: 원본 장비 화면으로')


def equip_tests(out):
    print('[6] 치트 장비')
    vm = VMC(out); T = vm.trp; K, KS, KD = T['trp_player_knight'], T['trp_player_knight_save'], T['trp_player_knight_dummy']
    it = [i for i in range(len(vm.N['itm']))][100:103]
    for i in it:
        vm.items[i] = (0, 0, 0, 1)
    world(vm, cko=1); vm.inv = {}; vm.s('oso_ck_eq', 2); vm.s('g_pop_upgrade_troop', K); vm.s('g_pop_upgrade_troop_dummy', KD)
    vm.inv[(KD, 0)] = [it[0], 3, 1]; vm.inv[(KD, 6)] = [it[1], 0, 1]; vm.inv[(K, 1)] = [it[2], 0, 1]; vm.inv[(KS, 1)] = [it[2], 0, 1]
    mp, sh = vm.N['p'].index('p_main_party'), vm.N['p'].index(O.SH); vm.pos[mp] = vm.pos[sh] = 5      # 요새에 있음
    vm.msgs = []; vm.jumped = []; vm.stub = []; vm.run('oso_ck_back')
    got = {t: {s: vm.inv.get((t, s), [None])[:2] for s in (0, 1, 6)} for t in (K, KS)}
    check(all(got[t] == {0: [it[0], 3], 1: [None], 6: [it[1], 0]} for t in (K, KS)), f'더미 장비를 병종·_save에 {got}')
    check(vm.tslots.get((T[O.STORE], O.RET_SLOT)) == C.RET_CKSTAT_CAMP and vm.jumped == [C.CAMP_MENU] and vm.g('oso_ck_eq') == 0 and not vm.stub, f'야영 쪽에서 열었으면 요새 옆이어도 야영 메뉴로, 원본 비교 안 함 {vm.jumped}')
    check(len(vm.msgs) == 1 and vm.msgs[0].endswith('장비를 바꿨습니다.'), f'바뀐 칸이 있으면 바꿨다고 {vm.msgs}')
    vm.s('oso_ck_eq', 2); vm.msgs = []; vm.run('oso_ck_back')
    check(len(vm.msgs) == 1 and vm.msgs[0].endswith('장비가 그대로입니다.') and vm.jumped[-1] == C.CAMP_MENU, f'바뀐 칸이 없으면 그대로라고 {vm.msgs}')
    vm.inv[(KD, 0)] = [it[0], 5, 1]; vm.s('oso_ck_eq', 2); vm.msgs = []; vm.run('oso_ck_back')
    check(vm.msgs[0].endswith('장비를 바꿨습니다.') and vm.inv[(K, 0)][:2] == [it[0], 5], f'같은 아이템도 수식어가 바뀌면 바꿨다고 {vm.msgs}')
    # 요새 밖(2026-12-10): 야영 메뉴가 이 화면을 다시 연다
    vm.pos[mp] = 40; vm.inv[(KD, 0)] = [it[1], 2, 1]; vm.s('oso_ck_eq', 2); vm.msgs = []; vm.jumped = []; vm.stub = []; vm.run('oso_ck_back')
    check(vm.tslots.get((T[O.STORE], O.RET_SLOT)) == C.RET_CKSTAT_CAMP and vm.jumped == [C.CAMP_MENU] and vm.g('oso_ck_eq') == 0 and not vm.stub, f'요새 밖: 야영 메뉴로 {vm.jumped}')
    check(vm.inv[(K, 0)][:2] == [it[1], 2] and vm.inv[(KS, 0)][:2] == [it[1], 2] and vm.msgs[0].endswith('장비를 바꿨습니다.'), '요새 밖: 병종·_save에 바로')
    # 요새 메뉴에서 연 길(SET_FROM 1, OSO2-C03): 거리와 무관하게 요새 메뉴로, 기능을 끈 세이브여도 머리가 화면을 다시 연다
    head = next(ops for f, w, ops in pa.walk(out) if f == 'menus' and w == O.MENU)
    for off in (0, 1):
        for at in (5, 40):
            world(vm, cko=1); vm.s('oso_off', off); vm.pos[mp], vm.pos[sh] = at, 5; vm.s('oso_ck_eq', 2); vm.s('g_pop_upgrade_troop', K); vm.s('g_pop_upgrade_troop_dummy', KD)
            vm.tslots[(T[O.STORE], O.SET_FROM)] = 1; vm.jumped = []; vm.run('oso_ck_back')
            check(vm.jumped == [O.MENU] and vm.tslots.get((T[O.STORE], O.RET_SLOT)) == C.RET_CKSTAT, f'요새 메뉴에서 열었으면 요새 메뉴로(끔 {off}, 자리 {at}) {vm.jumped}')
            vm.opened = []; vm.ops(head); check(vm.opened[-1:] == [C.PRSNT] and vm.tslots.get((T[O.STORE], O.RET_SLOT)) == 0, f'요새 메뉴 머리가 능력치 수정 화면을 다시 엶(끔 {off}) {vm.opened}')
    world(vm, cko=1); vm.s('oso_ck_eq', 1); vm.s('g_pop_upgrade_troop', K); vm.find = (it[0], 5); vm.stub = []; vm.run('oso_ck_back')
    check(vm.g('oso_confirm') == OD.CF_BUY and vm.tslots.get((T[O.STORE], O.RET_SLOT)) == OD.RET_ORDERS and vm.stub[:1] == [('find_item_to_upgrade', K)], '기사단 화면 경로는 그대로(주문 패널)')


def entry_tests(out):
    print('[7] 진입')
    vm = VMC(out); T = vm.trp
    PR = {}
    for f, w, ops in pa.walk(out):
        if f == 'presentations':
            PR.setdefault(w, []).append(ops)

    def load(S):
        vm.overlays.clear(); vm.ovpos.clear(); vm.ovsize.clear(); vm.ovflag.clear(); vm.next_ov = 0; vm.opened = []; vm.ops(S[0])
        return [o[1] for o in vm.overlays.values() if o[1]]
    OS = PR[OD.PRSNT]; world(vm, cko=1); vm.s('oso_od_tab', 1); tx = load(OS)
    check('능력치 수정' in tx and not TO.overlaps(vm), f'개인 기사단 탭 버튼 {TO.overlaps(vm)}')
    vm.ops(OS[2], vm.tslots[(T[OD.S3], OD.CKS_BTN)]); check(vm.opened == [C.PRSNT] and vm.tslots[(T[C.CK], C.MODE)] == 0 and vm.tslots[(T[C.CK], C.READY)] == 0, '기사단 화면 → 능력치 수정(비용)')
    CS = PR[CH.PRSNT]; world(vm); tx = load(CS)
    check('개인 기사단' in tx and not TO.overlaps(vm), f'치트 화면 버튼 {TO.overlaps(vm)}')
    fs = TO.foot_sym(vm); check(fs[0] and [b[0] for b in fs[1]] == ['개인 기사단', '완료'], f'치트 하단(닫기 오른쪽) {fs[1]}')
    vm.ops(CS[2], vm.tslots[(T[O.STORE], O.UI_SLOT + CH.CKS_SLOT)]); check(vm.opened == [C.PRSNT] and vm.tslots[(T[C.CK], C.MODE)] == 1, '치트 화면 → 능력치 수정(치트)')
    from pf_hooks import sym
    from wbfmt import load_names, read_lines, parse_block
    N = load_names(out); k2 = dict(pi.KINDS); k2[20] = 'mesh'
    def menu(name, d=out):
        t = [x for x in read_lines(os.path.join(d, 'menus.txt')) if x.split()[:1] == [name]][0].split()
        return [sym(o, N if d == out else load_names(d), k2) for o in parse_block(t, 4)[0]]
    m = menu(O.MENU); k = m.index(f'eq :l8 {C.RET_CKSTAT}')
    check(m[k + 1] == f'start_presentation {C.PRSNT}', '요새 메뉴 복귀 분기')
    cm, ca = menu(C.CAMP_MENU), menu(C.CAMP_MENU, os.path.abspath(TT.SRC))
    tail = [f'troop_get_slot :l8 {O.STORE} {O.RET_SLOT}', 'try_begin', f'eq :l8 {C.RET_CKSTAT_CAMP}', f'troop_set_slot {O.STORE} {O.RET_SLOT} 0', f'start_presentation {C.PRSNT}', 'end_try']
    check(cm == ca + tail, f'야영 메뉴: 원본 머리 + 복귀 분기({len(ca)} → {len(cm)})')
    raw = parse_block([x for x in read_lines(os.path.join(out, 'menus.txt')) if x.split()[:1] == [C.CAMP_MENU]][0].split(), 4)[0][len(ca):]
    vm.tslots[(T[O.STORE], O.RET_SLOT)] = C.RET_CKSTAT_CAMP; vm.opened = []; vm.ops(raw)
    check(vm.opened == [C.PRSNT] and vm.tslots[(T[O.STORE], O.RET_SLOT)] == 0, f'야영 메뉴: 복귀 표시를 지우고 능력치 수정 화면 {vm.opened}')
    vm.opened = []; vm.ops(raw); check(vm.opened == [], '야영 메뉴: 표시가 없으면 열지 않음')
    vm.tslots[(T[O.STORE], O.RET_SLOT)] = C.RET_CKSTAT; vm.opened = []; vm.ops(raw); check(vm.opened == [], '야영 메뉴: 요새 복귀 표시(5)는 열지 않음')
    check('ge oso_ck_eq 1' in menu(OD.UPG_MENU) and 'eq oso_ck_eq 1' not in menu(OD.UPG_MENU), '장비 메뉴: 표시 1·2 모두 oso_ck_back')
    um, ua = menu(OD.UPG_MENU), menu(OD.UPG_MENU, os.path.abspath(TT.SRC))
    check(len(um) == len(ua) + 5 and um[-3:] == ua[-3:], f'장비 메뉴: 원본 + 5개, 끝이 원본과 같음({len(ua)} → {len(um)})')      # 2026-12-06 줄 중간 주석이 뒤를 지운 결함


def main():
    if TT.SRC is None:
        raise SystemExit('사용: py -I -X utf8 tools/wbmerge/test_oso_ckstat.py <체인 출력의 base15>')
    src = os.path.abspath(TT.SRC)
    cfg, dflt, P = defaults()
    param_tests(P)
    tmp = tempfile.mkdtemp(prefix='oso_cks_test_')
    try:
        out = os.path.join(tmp, 'out')
        O.build(src, out, json.loads(json.dumps(cfg)), O.load_json(O.DEF_LAYOUT))
        sid = skill_ids(out)
        bonus_tests(out, dflt, sid)
        hook_tests(out, dflt, sid)
        apply_tests(out, dflt, sid)
        screen_tests(out, sid)
        equip_tests(out)
        entry_tests(out)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    TO.zone_sweep(check, 'test_oso_ckstat')
    print('결과:', '통과' if not fails else f'실패 {len(fails)}건')
    sys.exit(1 if fails else 0)


if __name__ == '__main__':
    main()
