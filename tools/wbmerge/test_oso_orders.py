"""OSO_19 기사단 확장 시험(oso_orders.py). 16단계 생성 결과의 연산을 test_oso.py의 해석기로 실행한다.

실행: py -I -X utf8 tools/wbmerge/test_oso_orders.py <15단계 출력(체인 출력의 base15)>

1. 다른 기사단(A125): 목록(내 도시·성의 지부만, 개인 기사단은 지부 시설이 있을 때), 고르기(reg1~5), 못 고르면 소속으로, 바꾸기 순환,
   모집 계산·실행·변환·하사관이 고른 기사단을 따름.
2. 귀족 신병(A126): 문화별 병종, 주간 증가(등급·최대·효과 정지), 모집 계산(값·인원 제한 4)·실행(인원 차감).
3. 개인 기사단 지부(A127): 건설 조건(명예·보석), 보석 사용·취소 때 돌려줌, 효과 문구, 원본 계열(왕국 문화), 장비 화면 진입·복귀·주문·빼기.
4. 전투력 강화(A128): 원본 비용(단계마다 x5/4), 효과(속성·숙련·관계·계급 점수, 단계 +1), 자금·명성 차감, 최고 단계·부족 시 무변경.
5. 화면: 기사단 화면 두 탭·확인 패널·겹침·폭, 모집소 셋째 병종·기사단 바꾸기, 승급소 기사단 바꾸기, 본부 병력 분류 버튼 5개.
"""
import json
import os
import re
import shutil
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, '..', 'pctf'))
import test_oso as TO  # noqa: E402
import oso_patch as O  # noqa: E402
import oso_orders as OD  # noqa: E402
import phase0_audit as pa  # noqa: E402

ARGS = [a for a in sys.argv[1:] if not a.startswith('--')]
SRC = ARGS[0] if ARGS else None
fails = []
STUBS = {'change_player_relation_with_faction', 'change_rank_points_with_order', 'copy_complete_troop', 'select_cko_gender', 'enter_court',
         'find_item_to_upgrade', 'get_item_upgrade_cost_and_time'}


def check(ok, msg):
    if not ok:
        fails.append(msg); print('  실패:', msg)


RAISE_KIND = {'troop_raise_attribute': 0, 'troop_raise_proficiency_linear': 1, 'troop_raise_skill': 2}
STAT0 = (10, 100, 3)      # 해석기의 기본 속성·숙련·기술 값


class SkillView:
    """기본 해석기(test_oso.VM)는 store_skill_level을 skill_of[(병종, 기술)]에서 읽는다. 그 자리를 stats의 기술 값으로 잇는다."""
    def __init__(self, vm):
        self.vm = vm

    def get(self, k, d=None):
        return self.vm.stats.get((k[0], 2, k[1]), STAT0[2])

    def __setitem__(self, k, x):
        self.vm.stats[(k[0], 2, k[1])] = x


class VMX(TO.VM):
    def reset(self):
        super().reset(); self.raised = []; self.ttype = {}; self.stub = []; self.find = (-1, -1); self.cost = {}; self.player_troop = None
        self.tnames, self.tplural, self.msgs = {}, {}, []
        self.stats = {}      # OSO_24: (병종, 0 속성·1 숙련·2 기술, 번호) → 값. 없으면 STAT0
        self.skill_of = SkillView(self)      # 기본 해석기의 store_skill_level이 읽는 곳을 stats로

    def run(self, name, *args):
        if name in STUBS:
            self.stub.append((name, *args))
            if name == 'find_item_to_upgrade':
                self.regs[0], self.regs[1] = self.find
            elif name == 'get_item_upgrade_cost_and_time':
                self.regs[0], self.regs[1] = self.cost.get(args[0], (1000, 3)); self.fpm = 100   # 원본도 배율을 100으로 바꾼다
            return
        super().run(name, *args)

    def extra(self, n, a, v, loc):
        if n in ('troop_raise_attribute', 'troop_raise_proficiency_linear', 'troop_raise_skill'):
            self.raised.append((n, self.ix(v(0)), v(1), v(2)))
            k_ = (self.ix(v(0)), RAISE_KIND[n], v(1)); x = self.stats.get(k_, STAT0[k_[1]]) + v(2)
            self.stats[k_] = max(0, min(15, x)) if k_[1] == 2 else max(0, x); return True      # 기술은 엔진처럼 0~15
        if n in ('store_attribute_level', 'store_proficiency_level'):
            k_ = (self.ix(v(1)), 0 if n == 'store_attribute_level' else 1, v(2)); self.put(a[0], self.stats.get(k_, STAT0[k_[1]]), loc); return True
        if n == 'troop_get_type':
            self.put(a[0], self.ttype.get(self.ix(v(1)), 0), loc); return True
        if n == 'str_store_troop_name_plural':
            self.strs[v(0)] = self.tplural.get(self.ix(v(1)), self.N['trp'][self.ix(v(1))]); return True
        if n in ('troop_set_name', 'troop_set_plural_name'):      # 이름 바꾸기(2026-12-05)
            (self.tnames if n == 'troop_set_name' else self.tplural)[self.ix(v(0))] = self.strs.get(v(1), ''); return True
        if n == 'str_store_trim':
            self.strs[v(0)] = self.strs.get(v(1), '').strip(); return True
        if n == 'str_length':
            self.put(a[0], len(self.strs.get(v(1), '')), loc); return True
        if n == 'str_store_item_name_plural':
            self.strs[v(0)] = f'item{self.ix(v(1))}'; return True
        if n == 'set_player_troop':
            self.player_troop = self.N['trp'][self.ix(v(0))]; return True
        return False


def world(vm, knight='trp_phoenix_knight', funds=10 ** 7, chapters=(), cko=0, **lv):
    T = vm.trp; TO.world(vm, T[knight]); vm.s('oso_version', O.VERSION); vm.s('oso_funds', funds); vm.s('oso_lv_barracks', 1); vm.s('oso_lv_cko', cko)
    for k, x in lv.items():
        vm.s(k if k.startswith('oso_') else f'oso_lv_{k}', x)
    P = vm.N['p']
    for name, lord, kn in chapters:
        vm.parties[P.index(name)] = {'slots': {O.LORD_SLOT: T[lord], OD.CHAPTER_SLOT: T[kn]}}
    return T


def vm_tests(out):
    vm = VMX(out); T = vm.trp; N = vm.N; F = N['fac']
    pk, dk, lk = T['trp_phoenix_knight'], T['trp_dragon_knight'], T['trp_lion_knight']
    CH = [('p_town_1', 'trp_player', 'trp_dragon_knight'), ('p_castle_1', 'trp_knight_1_1', 'trp_lion_knight'), ('p_town_2', 'trp_player', 'trp_dragon_knight')]
    lst = lambda: [vm.tslots.get((T[OD.S3], OD.LIST + i)) for i in range(vm.tslots.get((T[OD.S3], OD.LIST_N), 0))]  # noqa: E731
    print('[1] 다른 기사단')
    world(vm, chapters=CH); vm.run('oso_ord_list', pk)
    check(lst() == [pk, dk], f'목록 {lst()}')
    world(vm, chapters=CH, cko=1); vm.run('oso_ord_list', pk); check(lst() == [pk, dk, T['trp_player_knight']], '개인 기사단은 지부 시설이 있을 때')
    world(vm, knight='trp_dragon_knight', chapters=CH); vm.run('oso_ord_list', dk); check(lst() == [dk], '소속 기사단 지부는 다른 기사단이 아님')
    world(vm, chapters=CH); vm.s('oso_ord_sel', dk); vm.run('oso_validate', 1); vm.run('oso_ord_pick')
    r = vm.regs; check((r[0], r[1], r[2], r[3]) == (0, dk, T['trp_dragon_drake'], vm.fac_of[dk]) and (r[4], r[5]) == (T['trp_rav_nobleman'], T['trp_rav_nobleman']), f'고르기 {[r[k] for k in range(6)]}')
    world(vm, chapters=CH); vm.s('oso_ord_sel', lk); vm.run('oso_validate', 1); vm.run('oso_ord_pick')
    check(vm.regs[1] == pk and vm.g('oso_ord_sel') == 0, '남의 성 지부는 못 고르고 소속으로')
    world(vm, chapters=CH, oso_off=0); vm.s('oso_ord_sel', dk); vm.s('oso_off', 1); vm.run('oso_validate', 0); vm.run('oso_ord_pick'); check(vm.regs[0] == 1 and vm.g('oso_ord_sel') == dk, '쓸 수 없으면 그대로 둠')
    world(vm, chapters=CH, cko=1); seq = []
    for _ in range(4):
        vm.run('oso_ord_next'); seq.append(vm.g('oso_ord_sel'))
    check(seq == [dk, T['trp_player_knight'], 0, dk], f'바꾸기 순환 {seq}')
    # 모집·변환·하사관이 고른 기사단을 따른다
    mp = N['p'].index('p_main_party')
    world(vm, chapters=CH); vm.s('oso_ord_sel', dk); vm.free[mp] = 50; vm.s('oso_rc_qty', 2); vm.run('oso_recruit_do')
    check(vm.members.get(mp) == {dk: 2}, f'다른 기사단 모집 {vm.members}')
    world(vm, chapters=CH); vm.s('oso_ord_sel', dk); vm.s('oso_rc_troop', 1); vm.run('oso_recruit_calc'); check(vm.regs[10] == T['trp_dragon_drake'], '다른 기사단 하사관 모집')
    world(vm, chapters=CH); vm.s('oso_ord_sel', dk); vm.members = {mp: {T['trp_rav_nobleman']: 4}}; vm.tslots[(T['trp_player'], 7)] = 10 ** 5
    vm.s('oso_pm_qty', 4); vm.s('oso_pm_mode', 1); vm.run('oso_convert_do')
    check(vm.members[mp].get(dk) == 4 and not vm.members[mp].get(T['trp_rav_nobleman']), f'다른 기사단 변환 {vm.members}')
    world(vm, chapters=CH); vm.s('oso_ord_sel', dk); vm.members = {mp: {T['trp_dragon_drake']: 3}}; vm.run('oso_squire_do', 3)
    check(vm.members[mp].get(dk) == 3, f'다른 기사단 하사관 -> 기사 {vm.members}')
    world(vm, chapters=CH); vm.s('oso_ord_sel', dk); vm.run('oso_lines', dk); n1 = vm.tslots[(T[O.STORE], O.LINE_SLOT)]; vm.run('oso_lines', pk)
    check(n1 > 0 and vm.tslots[(T[O.STORE], O.LINE_SLOT)] > 0, '원본 계열은 기사단마다')

    print('[2] 귀족 신병')
    # A150: 기사단마다 귀족 한 종. 개인 기사단은 왕국 문화, 왕국이 없으면 펜도르
    ck_ = T['trp_player_knight']
    for cult, want in [*[(F.index(c), T[t]) for c, t in OD.NOBLES], (0, T[OD.NOBLE_DEFAULT])]:
        world(vm); kf = F.index('fac_kingdom_1'); vm.s('players_kingdom', kf); vm.fslots[(kf, 10)] = cult; vm.run('oso_nb_troop', ck_)
        check(vm.regs[0] == want, f'문화 {cult} -> {vm.regs[0]}')
    world(vm); vm.run('oso_nb_troop', ck_); check(vm.regs[0] == T[OD.NOBLE_DEFAULT], '왕국 없음 -> 펜도르 귀족')
    kn_all = [i for i in range(T['trp_dragon_knight'], ck_)]
    check(sorted(T[k] for k in OD.NOBLE_OF_ORDER) == kn_all, '귀족 표가 19개 기사단을 모두 덮는다')
    for k, t in OD.NOBLE_OF_ORDER.items():
        world(vm); kf = F.index('fac_kingdom_1'); vm.s('players_kingdom', kf); vm.fslots[(kf, 10)] = F.index('fac_culture_1'); vm.run('oso_nb_troop', T[k])
        check(vm.regs[0] == T[t], f'{k} -> {t} (왕국 문화와 무관) {vm.regs[0]}')
    world(vm); vm.run('oso_nb_troop', 0); check(vm.regs[0] == T[OD.NOBLE_DEFAULT], '표에 없음 -> 펜도르 귀족')
    world(vm, training=2); vm.run('oso_nb_week'); check(vm.g('oso_nb_pool') == 4 and any('귀족 신병 4명' in m for m in vm.msgs), f'주간 +4 {vm.g("oso_nb_pool")}')
    vm.s('oso_nb_pool', 18); vm.run('oso_nb_week'); check(vm.g('oso_nb_pool') == 20, '최대 20')
    vm.run('oso_nb_week'); check(vm.g('oso_nb_pool') == 20, '최대에서 그대로')
    world(vm, training=2); vm.s('oso_suspended', 1); vm.run('oso_nb_week'); check(vm.g('oso_nb_pool') == 0, '효과 정지 중 없음')
    world(vm); vm.run('oso_nb_week'); check(vm.g('oso_nb_pool') == 0, '훈련장 없으면 없음')
    world(vm, training=1); vm.s('oso_funds', 10 ** 6); vm.run('oso_settle'); check(vm.g('oso_nb_pool') == 2, '주간 정산에서 늘어남')
    world(vm, oso_nb_pool=3); vm.free[mp] = 50; vm.s('oso_rc_troop', 2); vm.run('oso_recruit_calc')
    check((vm.regs[10], vm.regs[12], vm.regs[14], vm.regs[15]) == (T[OD.NOBLE_OF_ORDER['trp_phoenix_knight']], 500, 3, 4), f'귀족 계산 {[vm.regs[k] for k in range(10, 16)]}')
    vm.s('oso_rc_qty', 2); vm.run('oso_recruit_do')
    check(vm.members.get(mp) == {T[OD.NOBLE_OF_ORDER['trp_phoenix_knight']]: 2} and vm.g('oso_nb_pool') == 1 and vm.g('oso_funds') == 10 ** 7 - 1000, f'귀족 모집 {vm.members} {vm.g("oso_nb_pool")}')
    vm.s('oso_rc_qty', 2); vm.members = {}; vm.run('oso_recruit_do'); check(vm.members == {} and vm.g('oso_nb_pool') == 1, '인원보다 많이는 무변경')
    world(vm, chapters=CH, oso_nb_pool=3); vm.s('oso_ord_sel', dk); vm.free[mp] = 50; vm.s('oso_rc_troop', 2); vm.run('oso_recruit_calc')
    check(vm.regs[10] == T['trp_rav_nobleman'], f'귀족 신병은 고른 기사단의 귀족 {vm.regs[10]}')

    print('[3] 개인 기사단 지부')
    ix = O.FACILITIES.index('cko') + 1
    for honor, gems, ok in ((30, 1, 1), (29, 1, 0), (30, 0, 0)):
        world(vm); vm.s('player_honor', honor); vm.gems = gems; vm.run('oso_fac_info', ix)
        check((vm.regs[0], vm.regs[1], vm.regs[2], vm.regs[4]) == (0, 1, 20000, ok), f'조건 명예 {honor} 보석 {gems}: {[vm.regs[k] for k in range(5)]}')
    world(vm); vm.s('player_honor', 40); vm.gems = 2; vm.run('oso_build_start', ix)
    check(vm.regs[0] == 1 and vm.gems == 1 and vm.g('oso_build_fac') == ix and vm.g('oso_funds') == 10 ** 7 - 20000, '건설 시작: 보석 1개')
    # 최종 검수 QGP-C01: 환불은 보석 주머니로. 인벤토리가 가득 차 있어도 보석 총수가 시작 전과 같다
    vm.items[T and N['itm'].index(O.GEM)] = (1, 1, 0, 1)
    vm.inv = {(T['trp_player'], O.EQUIP_SLOTS + j): [0, 0, 1] for j in range(96)}; inv0 = {k_: list(x) for k_, x in vm.inv.items()}
    try:
        vm.run('oso_build_cancel')
    except StopIteration:          # 가득 찬 인벤토리에 troop_add_item(게임에서는 보석이 사라진다)
        pass
    check(vm.gems == 2 and vm.inv == inv0 and vm.g('oso_build_fac') == 0, f'QGP-C01: 인벤토리가 가득 찬 채 취소하면 보석 총수가 달라짐({vm.gems}, 2여야 함)')
    vm.inv = {}
    # 최종 검수 OSX-C12: 취소 때 돌려주는 보석은 공사를 시작할 때 쓴 수다(요새 파티 슬롯에 쓴 수 + 1). 슬롯 0(옛 세이브의 진행 중 공사)이면 지금 설정값
    gslot = lambda: vm.shslots.get(O.CKO_GEM_SLOT, 0)  # noqa: E731
    world(vm); vm.s('player_honor', 40); vm.gems = 5; vm.run('oso_build_start', ix)
    check(vm.gems == 4 and gslot() == 2, f'OSX-C12: 시작할 때 쓴 보석 수 + 1을 요새 슬롯에 적어야 한다 {gslot()}')
    vm.s('oso_c_cko_gems', 3); vm.run('oso_build_cancel')
    check(vm.gems == 5 and gslot() == 0 and vm.g('oso_build_fac') == 0, f'OSX-C12: 시작 뒤 설정값을 바꾸고 취소하면 시작 때 쓴 수(1)가 돌아와야 한다(보석 {vm.gems}, 5여야 함)')
    world(vm); vm.s('player_honor', 40); vm.gems = 5; vm.run('oso_build_start', ix); vm.shslots.pop(O.CKO_GEM_SLOT, None); vm.s('oso_c_cko_gems', 3); vm.run('oso_build_cancel')
    check(vm.gems == 7 and gslot() == 0, f'OSX-C12: 슬롯 0(옛 세이브)에서는 지금 설정값(3)을 돌려준다(보석 {vm.gems}, 7이어야 함)')
    world(vm); vm.s('player_honor', 40); vm.gems = 5; vm.s('oso_c_cko_gems', 0); vm.run('oso_build_start', ix); vm.s('oso_c_cko_gems', 4); vm.run('oso_build_cancel')
    check(vm.gems == 5 and gslot() == 0, f'OSX-C12: 보석을 쓰지 않고 시작한 공사는 취소해도 보석을 주지 않는다(보석 {vm.gems}, 5여야 함)')
    world(vm); vm.s('player_honor', 40); vm.gems = 5; vm.run('oso_build_start', ix); vm.hours += 24 * 400; vm.run('oso_build_check')
    check(vm.g('oso_lv_cko') == 1 and vm.g('oso_build_fac') == 0 and gslot() == 0, f'OSX-C12: 공사가 끝나면 슬롯을 비워야 한다 {gslot()}')
    world(vm); vm.s('player_honor', 0); vm.gems = 0; vm.run('oso_build_start', ix); check(vm.regs[0] == 0 and vm.g('oso_build_fac') == 0, '조건 없으면 못 지음')
    world(vm, cko=1); vm.run('oso_fac_info', ix); check(vm.regs[0] == 1 and vm.regs[4] == 1, '지은 뒤에는 조건 검사 없음')
    vm.run('oso_fac_effect', ix, 1); check('개인 기사단 모집' in vm.strs.get(4, ''), f'효과 {vm.strs.get(4)}')
    # 원본 계열: 왕국 문화로
    kf = F.index('fac_kingdom_1'); world(vm, cko=1); vm.s('players_kingdom', kf)
    got = {}
    for c in ('fac_culture_1', 'fac_culture_5', 0):
        vm.fslots[(kf, 10)] = F.index(c) if c else 0; vm.run('oso_lines', T['trp_player_knight']); got[c] = vm.tslots[(T[O.STORE], O.LINE_SLOT)]
        k1 = vm.tslots.get((T[O.STORE], O.LINE_SLOT + 2))
        check(got[c] > 0 and k1, f'개인 기사단 원본 계열 {c}: {got[c]}')
    # 장비 화면: 열기(교체 중이면 안내), 돌아오기, 주문·빼기
    world(vm, cko=1); vm.s('g_pop_upgrade_knight_days', 3); vm.run('oso_ck_open'); check(vm.jumped == [] and any('이미 장비를' in m for m in vm.msgs), '교체 중이면 안 엶')
    world(vm, cko=1); vm.s('oso_ck_troop', 1); vm.s('oso_ck_cat', 2); vm.gold = 500; vm.run('oso_ck_open')
    check(vm.jumped == [OD.UPG_MENU] and vm.player_troop == 'trp_wardrobe' and vm.g('g_pop_upgrade_troop') == T['trp_player_sergeant'] and vm.g('oso_ck_eq') == 1
          and vm.closed and vm.g('g_pop_upgrade_type') > 0, f'장비 화면 열기 {vm.jumped} {vm.player_troop}')
    for find, conf, msg in (((-1, -1), 0, '바꾼 장비가 없습니다.'), ((-1, 4), OD.CF_REMOVE, None), ((77, 4), OD.CF_BUY, None)):
        world(vm, cko=1); vm.s('oso_ck_eq', 1); vm.find = find; vm.run('oso_ck_back')
        check((vm.g('oso_confirm'), vm.g('oso_ck_eq'), vm.jumped, vm.tslots[(T[O.STORE], O.RET_SLOT)], vm.g('oso_od_tab')) == (conf, 0, [O.MENU], OD.RET_ORDERS, 1)
              and (msg is None or msg in vm.msgs), f'돌아오기 {find}: {vm.g("oso_confirm")} {vm.jumped}')
    world(vm, cko=1, funds=5000); vm.s('g_pop_upgrade_troop', T['trp_player_knight']); vm.s('pop_item', 77); vm.s('pop_item_slot', 4); vm.cost = {77: (3000, 6)}
    vm.run('oso_ck_quote'); vm.run('oso_ck_buy')
    check((vm.g('oso_funds'), vm.g('g_pop_upgrade_knight_item'), vm.g('g_pop_upgrade_knight_slot'), vm.g('g_pop_upgrade_knight_days')) == (2000, 77, 4, 6) and vm.regs[0] == 1,
          f'주문 {vm.g("oso_funds")}')
    world(vm, cko=1, funds=100); vm.s('g_pop_upgrade_troop', T['trp_player_knight']); vm.s('pop_item', 77); vm.cost = {77: (3000, 6)}; vm.run('oso_ck_quote'); vm.run('oso_ck_buy')
    check(vm.g('oso_funds') == 100 and vm.g('g_pop_upgrade_knight_days') == 0 and vm.regs[0] == 0, '자금 부족 무변경')
    world(vm, cko=1); vm.s('g_pop_upgrade_troop', T['trp_player_sergeant']); vm.s('pop_item_slot', 5); vm.inv[(T['trp_player_sergeant'], 5)] = [3, 0, 1]; vm.run('oso_ck_remove')
    check((T['trp_player_sergeant'], 5) not in vm.inv, '빼기')

    print('[4] 전투력 강화')
    # W4(2026-12-12 게임 확인): 끝난 알림은 확인 창과 같은 기사단(세력) 이름을 말한다. 기사 병종 이름이 아니다
    done = lambda f, n: ([f'{f}을(를) {n}단계로 강화했습니다.'], [OD.NOTE_NEWS])  # noqa: E731
    fail = (['강화하지 못했습니다(자금, 명성, 단계가 바뀜).'], [OD.NOTE_BAD])
    said = lambda: (vm.msgs, vm.msgcol)  # noqa: E731
    world(vm); vm.run('oso_imp_cost', pk); check((vm.regs[26], vm.regs[29], vm.regs[30], vm.regs[31]) == (1, 30, 50000, 0), f'0단계 비용 {[vm.regs[k] for k in (26, 29, 30, 31)]}')
    world(vm); vm.tslots[(pk, OD.IMP_SLOT)] = 2; vm.run('oso_imp_cost', pk); check((vm.regs[29], vm.regs[30]) == (46, 78125), f'2단계 비용 {vm.regs[29]},{vm.regs[30]}')
    world(vm); vm.tslots[(T['trp_player'], 7)] = 100; vm.run('oso_imp_do', pk)
    check(vm.regs[0] == 1 and vm.tslots[(pk, OD.IMP_SLOT)] == 1 and vm.g('oso_funds') == 10 ** 7 - 50000 and vm.tslots[(T['trp_player'], 156)] == 30, '강화 1단계')
    check(said() == done('fac_phoenix_knights', 1) and vm.strs.get(1) == 'fac_phoenix_knights', f'W4 소속 기사단 강화 알림 {said()}')
    check(any(x[1] == pk for x in vm.raised) and any(x[1] == pk - T['trp_dragon_knight'] + T['trp_dragon_drake'] for x in vm.raised), '기사·하사관 능력치')
    check([s[0] for s in vm.stub].count('change_player_relation_with_faction') == 1 and [s[0] for s in vm.stub].count('change_rank_points_with_order') == 1, f'관계·계급 {vm.stub}')
    check(vm.tslots.get((T[O.STORE], O.LOG_SLOT + 2)) == O.LOG_KINDS['improve'], '강화 기록')
    world(vm); vm.tslots[(T['trp_player'], 7)] = 10; vm.run('oso_imp_do', pk); check(vm.regs[0] == 0 and vm.tslots.get((pk, OD.IMP_SLOT), 0) == 0 and vm.g('oso_funds') == 10 ** 7, '명성 부족'); check(said() == fail, f'W4 명성 부족 알림은 그대로 {said()}')
    world(vm, funds=100); vm.tslots[(T['trp_player'], 7)] = 999; vm.run('oso_imp_do', pk); check(vm.regs[0] == 0 and vm.g('oso_funds') == 100, '자금 부족'); check(said() == fail, f'W4 자금 부족 알림은 그대로 {said()}')
    world(vm); vm.tslots[(T['trp_player'], 7)] = 10 ** 5; vm.tslots[(pk, OD.IMP_SLOT)] = 10; vm.run('oso_imp_do', pk); check(vm.regs[0] == 0 and vm.tslots[(pk, OD.IMP_SLOT)] == 10, '최고 단계'); check(said() == fail, f'W4 최고 단계 알림은 그대로 {said()}')
    world(vm, cko=1); vm.tslots[(T['trp_player'], 7)] = 10 ** 5; vm.run('oso_imp_do', T['trp_player_knight'])
    check(vm.tslots[(T['trp_player_knight'], OD.IMP_SLOT)] == 1 and any(s[0] == 'copy_complete_troop' for s in vm.stub), '개인 기사단 강화는 보관 병종에 복사')
    check(said() == done(OD.ORDER_FAC, 1) and vm.strs.get(1) == OD.ORDER_FAC, f'W4 개인 기사단 강화 알림 {said()}')
    return vm


def name_tests(vm, T, S, ov, load, CH):
    """개인 기사단 이름 바꾸기(2026-12-05): 하단 버튼 → 패널(현재 이름을 입력칸에) → 입력칸 → 확인(검사·적용)·취소."""
    world(vm, chapters=CH, cko=1); vm.s('oso_od_tab', 1)
    K, KS, SG, SGS = (T[t] for ts in OD.ORDER_TROOPS for t in ts); F = vm.N['fac'].index(OD.ORDER_FAC)
    vm.tnames = {K: '신 기사단 기사', SG: '신 기사단 사관'}
    tx = load(); fs = TO.foot_sym(vm)
    check([b[0] for b in fs[1]] == ['장비 고르기', '이름 바꾸기', '본부로'] and fs[0], f'하단 버튼 셋 대칭 {fs[1]}')
    check(not TO.overlaps(vm), f'이름 버튼 겹침 {TO.overlaps(vm)}')
    vm.ops(S[2], ov(OD.NAME_BTN))
    check(vm.g('oso_confirm') == OD.CF_NAME and [vm.tplural.get(T[b]) for b in OD.NAME_BUF] == [OD.ORDER_FAC, '신 기사단 기사', '신 기사단 사관'], f'패널 열기·현재 이름 {vm.g("oso_confirm")}')
    tx = load(); bx = [o[1] for o in vm.overlays.values() if o[0] == 'create_simple_text_box_overlay']
    for w in ('개인 기사단 이름 바꾸기', '기사단 이름', '기사 이름', '하사관 이름', f'이름마다 1~{OD.NAME_MAX}자. 입력한 뒤 확인을 누르십시오.', '확인', '취소'):
        check(w in tx, f'이름 패널 문구 없음: {w}')
    check(bx == [OD.ORDER_FAC, '신 기사단 기사', '신 기사단 사관'], f'입력칸 글자 {bx}')
    check(not TO.overlaps(vm), f'이름 패널 겹침 {TO.overlaps(vm)}'); check(all(TO.text_width(t) < 700 for t in tx if t), '이름 패널 폭')
    ok = lambda: vm.ops(S[2], ov(O.CONFIRM_SLOTS[0]))  # noqa: E731
    vm.ops(S[2], ov(OD.NAME_UI), '  붉은 장미 기사단 '); vm.ops(S[2], ov(OD.NAME_UI + 1), '장미 기사'); vm.ops(S[2], ov(OD.NAME_UI + 2), '   ')
    check(vm.tplural.get(T[OD.NAME_BUF[0]]) == '  붉은 장미 기사단 ' and vm.g('oso_confirm') == OD.CF_NAME, '입력칸은 글자만 담음')
    vm.msgs = []; ok()
    check(vm.g('oso_confirm') == OD.CF_NAME and not vm.fnames and K not in vm.tplural and any('바꾸지 않았습니다' in m for m in vm.msgs), f'빈 이름이면 그대로 {vm.msgs}')
    vm.ops(S[2], ov(OD.NAME_UI + 2), 'ㄱ' * (OD.NAME_MAX + 1)); ok(); check(vm.g('oso_confirm') == OD.CF_NAME and not vm.fnames, f'{OD.NAME_MAX + 1}자면 그대로')
    vm.ops(S[2], ov(OD.NAME_UI + 2), '장미 종자'); vm.msgs = []; ok()
    check(vm.g('oso_confirm') == 0 and vm.fnames.get(F) == '붉은 장미 기사단' and vm.g('players_order_name_set') == 1, f'적용 {vm.fnames} {vm.g("oso_confirm")}')
    check(all(vm.tnames.get(t) == vm.tplural.get(t) == '장미 기사' for t in (K, KS)) and all(vm.tnames.get(t) == vm.tplural.get(t) == '장미 종자' for t in (SG, SGS)),
          f'병종 이름(단수·복수, 저장본까지) {[vm.tnames.get(t) for t in (K, KS, SG, SGS)]}')
    check(vm.msgs == ['개인 기사단 이름을 바꿨습니다.'], f'완료 알림 {vm.msgs}')
    vm.ops(S[2], ov(OD.NAME_BTN)); vm.ops(S[2], ov(OD.NAME_UI + 1), '다른 이름'); vm.ops(S[2], ov(O.CONFIRM_SLOTS[1]))
    check(vm.g('oso_confirm') == 0 and vm.tnames.get(K) == '장미 기사', '취소는 바꾸지 않음')
    vm.ops(S[2], ov(OD.NAME_BTN)); check(vm.tplural.get(T[OD.NAME_BUF[1]]) == '장미 기사', '다시 열면 지금 이름으로')
    vm.key = 1; vm.ops(S[1]); vm.key = None; check(vm.g('oso_confirm') == 0, 'Esc로 패널 닫기')


def names_csv_tests(src, out, log):
    """번역 키를 빼고 한국어를 txt 이름에: 키가 있으면 바꾼 이름이 화면에 보이지 않는다(games 문서 2026-11-25)."""
    print('[6] 개인 기사단 이름의 번역 키')
    keys = {k for ks in OD.NAME_CSV.values() for k in ks}
    check(sorted(log.get('order_names', {})) == sorted(keys), f'기록 {sorted(log.get("order_names", {}))}')
    for lang in ('en', 'ko'):
        for fn, ks in OD.NAME_CSV.items():
            rows = open(os.path.join(out, 'languages', lang, fn), encoding='utf-8-sig').read().splitlines()
            before = open(os.path.join(src, 'languages', lang, fn), encoding='utf-8-sig').read().splitlines()
            check(not [r for r in rows if r.split('|', 1)[0] in ks], f'{lang} {fn}에 키가 남음')
            check(rows == [r for r in before if r.split('|', 1)[0] not in ks], f'{lang} {fn}의 다른 줄이 바뀜')
    tl = {x.split()[0]: x.split()[1:3] for x in open(os.path.join(out, 'troops.txt'), encoding='utf-8') if x.startswith('trp_player_')}
    check(tl['trp_player_knight'] == tl['trp_player_knight_save'] == ['신_기사단_기사', '신_기사단_기사'], f'기사 txt 이름 {tl["trp_player_knight"]}')
    check(tl['trp_player_sergeant'] == tl['trp_player_sergeant_save'] == ['신_기사단_사관', '신_기사단_사관'], f'하사관 txt 이름 {tl["trp_player_sergeant"]}')
    check(tl['trp_player_sergeant_dummy'] == ['New_Order_Sergeant', 'New_Order_Sergeants'], '다른 병종은 그대로')
    fa = open(os.path.join(out, 'factions.txt'), encoding='utf-8').read().split()
    check(fa[fa.index(OD.ORDER_FAC) + 1] == '신_기사단!', f'세력 txt 이름 {fa[fa.index(OD.ORDER_FAC) + 1]}')
    # 기존 세이브(세력 이름 New Order! 저장): 이름을 정한 적 없으면 불러올 때 한국어 기본 이름으로, 정했으면 그대로. 변수는 그대로
    vm = VMX(out); F = vm.N['fac'].index(OD.ORDER_FAC); n = len(OD.DEFAULT_NAME_OPS)
    for name in ('wse_savegame_loaded', 'game_start'):
        hook = [ops for f, w, ops in pa.walk(out) if (f, w) == ('scripts', name)][0]
        for flag, want in ((0, '신 기사단!'), (1, None)):
            vm.reset(); vm.s('players_order_name_set', flag); vm.ops(hook[-n:])
            check(vm.fnames.get(F) == want and vm.g('players_order_name_set') == flag, f'{name} 끝 기본 세력 이름(변수 {flag}): {vm.fnames}')


def wardrobe_tests(out):
    """장비 개선 상점(2026-12-05 사용자 보고: 방패·일부 장비가 안 나옴): 원본 사용 가능 판정 거르기만 빠지고 나머지 조건은 그대로."""
    print('[7] 장비 개선 상점의 거르기')
    from pf_hooks import sym
    from port_items import KINDS
    from wbfmt import load_names, read_lines, parse_block
    N = load_names(out); k2 = dict(KINDS); k2[20] = 'mesh'
    L = read_lines(os.path.join(out, 'scripts.txt'))
    h = [i for i, x in enumerate(L) if x.split()[:1] == [OD.WARDROBE] and len(x.split()) == 2]
    s = [sym(o, N, k2) for o in parse_block(L[h[0] + 1].split(), 0)[0]]
    check(not any('troop_can_use_item' in x for x in s), '사용 가능 판정이 남음')
    for w in ('item_get_type :l10 :l9', 'eq :l10 :l1', 'call_script troop_is_right_gender_to_use_item :l0 :l9', '!ge :l11 :l2', 'ge :l11 :l3'):
        check(w in s, f'남아야 할 조건 없음: {w}')
    check(s.count('troop_add_item trp_wardrobe :l9 0') == 2, '상점에 넣는 곳 둘')
    # 2026-12-05 사용자 보고(머스킷·권총 등도 안 나옴)·결정(고유 아이템까지, 갈래 자동 나눔): 범위 끝 = 전체 아이템 수, 해금 표시 거르기 없음, 연습 아이템만 뺌
    items = OD.shop_items(out)
    check(not any('item_slot_eq' in x for x in s), '해금 표시(슬롯 65) 거르기가 남음')
    check(f'try_for_range :l9 0 {len(items)}' in s and len(items) == len(N['itm']), f'아이템 범위 끝이 전체 수가 아님: {[x for x in s if x.startswith("try_for_range :l9")]}')
    rng = [tuple(int(v) for v in x.split()[2:]) for x in s if x.startswith('!is_between :l9 ')]
    check(rng == OD.train_ranges(items) and rng, f'연습 아이템 구간 {rng[:3]}')
    out_of = lambda i: any(a <= i < b for a, b in rng)  # noqa: E731
    check(all(out_of(i) == n.startswith(OD.TRAIN) for i, n, _, _ in items), '연습 아이템 구간이 이름과 다름')
    # 갈래: 상점 조건(종류, 최저가 <= 값 < 최고가, 연습 아이템 아님)으로 고른 후보가 조각마다 96칸 안이고, 원본 갈래의 후보를 빠짐·겹침 없이 나눈다
    cats = OD.categories(out, N, dict(KINDS))
    pick = lambda t, hi, lo: [i for i, n, tt, v in items if tt == t and lo <= v < hi and not out_of(i)]  # noqa: E731
    check(all(len(pick(t, hi, lo)) <= OD.SHOP_CAP for _, t, hi, lo, _, _ in cats), f'96칸을 넘는 조각 {[(t, hi, lo, len(pick(t, hi, lo))) for _, t, hi, lo, _, _ in cats if len(pick(t, hi, lo)) > OD.SHOP_CAP]}')
    groups = {}
    for c in cats:
        groups.setdefault(c[0], []).append(c)
    for name, g in groups.items():
        t = g[0][1]; hi0, lo0 = g[0][2], g[-1][3]
        whole = pick(t, hi0, lo0); parts = [x for c in g for x in pick(t, c[2], c[3])]
        check(sorted(parts) == sorted(whole) and [c[4] for c in g] == list(range(1, len(g) + 1)) and all(c[5] == len(g) for c in g)
              and all(g[k][3] == g[k + 1][2] for k in range(len(g) - 1)), f'{name}: 조각이 원본 갈래를 빠짐·겹침 없이 나누지 않음')
    # 거르기를 통과한 장비는 모두 한 조각에 든다(OSO2-C05·T05: 원본 가격대 사이의 값 1짜리 틈에 값 624 투구 넷이 빠졌다)
    types = {c[1] for c in cats}; miss = [(n, t, v, k) for i, n, t, v in items if t in types and OD.shop_ok((i, n, t, v)) for k in [sum(1 for c in cats if c[1] == t and c[3] <= v < c[2])] if k != 1]
    check(not miss, f'어느 조각에도 없거나 겹치는 장비 {miss[:6]}')
    for t, want in ((17, 9), (16, 6), (18, 2)):      # 머스킷·권총·탄환(고유 포함 전부)
        got = sum(len(pick(t, c[2], c[3])) for c in cats if c[1] == t)
        check(got == want, f'갈래 {t} 후보 {got}개(기대 {want})')
    check(len(cats) > 25 and max(c[5] for c in cats) >= 2, f'나뉜 갈래가 없다({len(cats)}개)')
    lab = OD.cat_labels(out, cats)
    check(all((c[5] == 1) != lab[k].endswith(f' {c[4]}/{c[5]}') for k, c in enumerate(cats)), '나눈 갈래 이름에 조각 번호가 없다')


def cat_tests(vm, S, ov, load, what, prev5, next5):
    """OSO2-T04·U19-나: 장비 갈래를 모두 돌며 겹침·알림 구역을 보고, 5칸 건너뛰기(끝을 넘으면 돌아 이어짐)와 버튼 넷의 차례·여백을 본다."""
    for n in range(200):      # 갈래 수
        vm.s('oso_ck_cat', n); tx = load(); t = [x for x in tx if x.startswith('갈래: ')]
        if vm.g('oso_ck_cat') != n:
            break
        check(not TO.overlaps(vm) and not TO.zone_hits(vm), f'OSO2-T04 {what} 갈래 {n} {t}: {TO.overlaps(vm)[:3]} {TO.zone_hits(vm)[:2]}')
    check(n > 25, f'{what}: 갈래 수 {n}')
    for at, k, to in ((n - 2, next5, 3), (2, prev5, n - 3), (10, next5, 15), (10, prev5, 5)):
        vm.s('oso_ck_cat', at); load(); b = ov(k); vm.ops(S[2], b) if b != -1 else None; check(vm.g('oso_ck_cat') == to, f'U19-나 {what} {at} -> {vm.g("oso_ck_cat")}(기대 {to})')
    vm.s('oso_ck_cat', 0); load(); b = sorted((b for b in TO.game_buttons(vm) if b[0] in ('이전 5', '이전', '다음', '다음 5')), key=lambda b: b[1])
    check([x[0] for x in b] == ['이전 5', '이전', '다음', '다음 5'] and all(TO.btn_slack(x[0], x[2] - x[1], 36) >= 10 for x in b), f'U19-나 {what} 버튼 {b}')


def screen_tests(out):
    print('[5] 화면')
    vm = VMX(out); T = vm.trp
    P = {w: ops for f, w, ops in [(f, w, o) for f, w, o in pa.walk(out) if f == 'presentations'] for _ in [0]}
    PR = {}
    for f, w, ops in pa.walk(out):
        if f == 'presentations':
            PR.setdefault(w, []).append(ops)
    S = PR[OD.PRSNT]; ov = lambda k: vm.tslots[(T[OD.S3], k)]  # noqa: E731

    def load(ops=None):
        vm.overlays.clear(); vm.ovpos.clear(); vm.ovsize.clear(); vm.ovflag.clear(); vm.next_ov = 0; vm.ops((ops or S)[0])
        return [o[1] for o in vm.overlays.values() if o[1]]
    CH = [('p_town_1', 'trp_player', 'trp_dragon_knight')]
    world(vm, chapters=CH, cko=1); vm.tslots[(T['trp_player'], 7)] = 500
    tx = load()
    for w in ('기사단 관리', '전투력 강화', '개인 기사단', '가용 명성 500', '본부로', '강화'):
        check(w in tx, f'문구 없음: {w}')
    rows = [t for t in tx if '/10단계' in t]
    check(len(rows) == 3 and all('50000 디나르, 명성 30' in t for t in rows), f'강화 줄 {rows}')
    check(not TO.overlaps(vm), f'겹침 {TO.overlaps(vm)}'); check(all(TO.text_width(t) < 880 for t in tx), f'폭 {[t for t in tx if TO.text_width(t) >= 880]}')
    vm.ops(S[2], ov(11)); check(vm.g('oso_od_row') == 1, '줄 고르기'); load(); vm.ops(S[2], ov(2)); check(vm.g('oso_confirm') == OD.CF_IMP, '강화 확인 패널')
    tx = load(); check(any('1단계로 강화합니다' in t for t in tx) and not TO.overlaps(vm), f'패널 {tx}')
    vm.ops(S[2], ov(O.CONFIRM_SLOTS[0])); check(vm.tslots.get((T['trp_dragon_knight'], OD.IMP_SLOT)) == 1 and vm.g('oso_confirm') == 0, '강화 실행(고른 줄 = 드래곤)')
    vm.tslots[(T['trp_player'], 7)] = 10; tx = load(); check('가용 명성이 모자랍니다.' in tx, '명성 부족 사유')
    vm.ops(S[2], ov(1)); tx = load()
    for w in ('신병 성별 기준', '기사: 남성, 하사관: 남성', '기사 남성만', '하사관 여성만', '장비 고르기', '이전', '다음'):
        check(w in tx, f'개인 기사단 탭 문구 없음: {w}')
    check(any(t.startswith('갈래: 말') for t in tx), f'갈래 {[t for t in tx if t.startswith("갈래")]}'); c0 = [t for t in tx if t.startswith('갈래:')]
    check(not TO.overlaps(vm), f'개인 기사단 탭 겹침 {TO.overlaps(vm)}'); check(all(TO.text_width(t) < 880 for t in tx), '폭')
    vm.ops(S[2], ov(27)); tx = load(); check(vm.g('oso_ck_cat') == 1 and [t for t in tx if t.startswith('갈래:')] != c0, f'다음 갈래 {c0}')      # 말이 둘로 나뉘면 다음도 '말 2/2'
    vm.ops(S[2], ov(26)); vm.ops(S[2], ov(26)); check(vm.g('oso_ck_cat') > 1, '앞에서 이전은 끝으로')
    cat_tests(vm, S, ov, load, 'oso_orders', OD.PREV5_BTN, OD.NEXT5_BTN)
    ln = [vm.ovpos[k] for k, o in vm.overlays.items() if o[1] and o[1].endswith('요구치 미달 장비는 놓이지 않습니다.')]; low = [o[1] for k, o in vm.overlays.items() if o[0] == 'create_text_overlay' and o[1] and 300 <= vm.ovpos.get(k, (0, 0))[1] <= 352 and o[1] != '장비 개선']
    check([p[1] for p in ln] == [354] and not low, f'R2-WC20 장비 안내 한 줄 {ln}, 구분선 구역의 글자 {low}')
    vm.ops(S[2], ov(21)); check(('select_cko_gender', T['trp_player_knight'], 2) in vm.stub, '성별 기준')
    vm.ttype[T['trp_player_knight']] = 2; tx = load(); check('기사: 여성, 하사관: 남성' in tx, '여성(원본 종류 값 2) 표시'); vm.ttype = {}
    vm.s('g_pop_upgrade_knight_days', 2); tx = load(); check(any('교체 중, 2일 남음' in t for t in tx) and '장비 고르기' not in tx, '교체 중 표시')
    check([vm.ovcol.get(k) for k, o in vm.overlays.items() if o[1] and '교체 중, ' in o[1]] == [O.GREEN], 'R2-WC14 교체 중 줄은 초록')
    check('이름 바꾸기' in tx and TO.foot_sym(vm)[0], f'교체 중 하단 버튼(이름 바꾸기·본부로) {TO.foot_sym(vm)[1]}')
    name_tests(vm, T, S, ov, load, CH)
    world(vm, chapters=CH, cko=0); vm.s('oso_od_tab', 1); tx = load(); check('개인 기사단 지부가 없습니다. 시설 화면에서 건설하십시오.' in tx, '지부 없음')
    world(vm, chapters=CH, cko=1); vm.s('oso_od_tab', 1); vm.s('oso_confirm', OD.CF_BUY); vm.s('g_pop_upgrade_troop', T['trp_player_knight']); vm.s('pop_item', 77); vm.cost = {77: (3000, 6)}
    tx = load(); check(any('비용 3000 디나르' in t and '6일' in t for t in tx), f'주문 패널 {tx}')
    check(all(0 <= x <= 1000 and 0 <= y <= 750 for x, y in vm.ovpos.values()), f'주문 패널 위치(견적 뒤 배율) {sorted(vm.ovpos.values())[-3:]}')
    vm.ops(S[2], ov(O.CONFIRM_SLOTS[0])); check(vm.g('g_pop_upgrade_knight_days') == 6 and vm.g('oso_confirm') == 0, '주문 확인')
    vm.key = 1; vm.opened = []; vm.ops(S[1]); check(vm.opened == [O.HQ], 'Esc → 본부'); vm.key = None
    vm.s('oso_off', 1); load(); check(vm.closed, '쓸 수 없으면 닫힘')
    # 모집소·승급소: 기사단 바꾸기, 귀족 신병
    world(vm, chapters=CH, oso_nb_pool=5); RC = PR[O.RECRUIT]
    tx = load(RC); check(any(t.startswith('기사단: ') for t in tx) and '기사단 바꾸기' in tx and '귀족 신병' in tx, f'모집소 머리 {tx[:6]}')
    check(not TO.overlaps(vm), f'모집소 겹침 {TO.overlaps(vm)}')
    vm.ops(RC[2], ov(60)); check(vm.g('oso_ord_sel') == T['trp_dragon_knight'], '모집소 기사단 바꾸기')
    tx = load(RC); check(any('trp_dragon_knight' in t for t in tx), f'바꾼 뒤 병종 {tx}')
    vm.ops(RC[2], vm.tslots[(T[O.STORE], 59)]); tx = load(RC); check(vm.g('oso_rc_troop') == 2 and any(t.startswith('귀족 신병 인원 5명') for t in tx) and any('(고정)' in t for t in tx), f'귀족 {tx}')
    check(not TO.overlaps(vm), f'귀족 겹침 {TO.overlaps(vm)}')
    world(vm, chapters=[]); tx = load(RC); check('기사단 바꾸기' not in tx, '고를 기사단이 하나면 바꾸기 없음')
    world(vm, chapters=CH); PM = PR[O.PROMOTE]; tx = load(PM); check('기사단 바꾸기' in tx and not TO.overlaps(vm), f'승급소 {TO.overlaps(vm)}')
    vm.ops(PM[2], ov(60)); tx = load(PM); check(any('trp_rav_nobleman -> trp_dragon_knight' in t for t in tx), f'승급소 바꾼 뒤 {[t for t in tx if "->" in t]}')
    # 본부 병력 분류
    HQ = PR[O.HQ]; world(vm); TO.hq_cat(vm, [k for k, _ in O.FEATURES].index('orders')); load(HQ)
    bt = [o[1] for o in vm.overlays.values() if o[0] == 'create_game_button_overlay']
    check(all(x in bt for x in ('모집소', '승급소', '주둔군', '훈련', '기사단 관리')) and not TO.overlaps(vm), f'본부 {bt} {TO.overlaps(vm)}')
    vm.opened = []; vm.ops(HQ[2], vm.tslots[(T[O.STORE], O.UI_SLOT + [k for k, _ in O.FEATURES].index('orders'))]); check(vm.opened == [O.ORDERS], '본부 → 기사단 화면')
    # 시설 화면 13줄
    FC = PR[O.FACILITY]; world(vm); vm.s('oso_fc_sel', O.FACILITIES.index('cko') + 1); tx = load(FC)
    check('개인 기사단 지부: 0/1등급 (미건설)' in tx and not TO.overlaps(vm), f'시설 {TO.overlaps(vm)}')
    # 최종 검수 OSX-C12: 취소 확인 패널의 보석 수도 실제로 돌려줄 수(시작 때 쓴 수, 슬롯 0이면 설정값)
    ix = O.FACILITIES.index('cko') + 1; gem_tx = lambda: [t for t in load(FC) if '쿠알리스 보석' in t and '돌려받습니다' in t]  # noqa: E731
    world(vm); vm.s('player_honor', 40); vm.gems = 5; vm.s('oso_fc_sel', ix); vm.run('oso_build_start', ix); vm.s('oso_c_cko_gems', 3); vm.s('oso_confirm', 8)
    check(gem_tx() == ['쿠알리스 보석 1개도 함께 돌려받습니다.'], f'OSX-C12: 취소 패널의 보석 수 {gem_tx()}')
    vm.shslots.pop(O.CKO_GEM_SLOT, None); check(gem_tx() == ['쿠알리스 보석 3개도 함께 돌려받습니다.'], f'OSX-C12: 슬롯 0이면 패널도 설정값 {gem_tx()}')
    vm.s('oso_confirm', 0)
    del P


def main():
    if SRC is None:
        raise SystemExit('사용: py -I -X utf8 tools/wbmerge/test_oso_orders.py <체인 출력의 base15>')
    src = os.path.abspath(SRC)
    with open(O.DEF_CONFIG, encoding='utf-8') as f:
        cfg = json.load(f)
    tmp = tempfile.mkdtemp(prefix='oso_od_test_')
    try:
        out = os.path.join(tmp, 'out')
        log = O.build(src, out, cfg, O.load_json(O.DEF_LAYOUT))
        vm_tests(out)
        screen_tests(out)
        names_csv_tests(src, out, log)
        wardrobe_tests(out)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    TO.zone_sweep(check, 'test_oso_orders')
    print('결과:', '통과' if not fails else f'실패 {len(fails)}건')
    sys.exit(1 if fails else 0)


if __name__ == '__main__':
    main()
