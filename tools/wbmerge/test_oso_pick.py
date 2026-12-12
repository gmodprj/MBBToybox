"""OSO_22 순찰대 거점 고르기 시험(oso_pick.py)과 OMCS 목표 소유 필터. 16단계 생성 결과를 해석기로 실행한다.

실행: py -I -X utf8 tools/wbmerge/test_oso_pick.py <15단계 출력(체인 출력의 base15)>

1. 목록: 요새에서 가까운 순, 종류(도시·성·마을)·소유(우리 나라·내 영지·다른 나라) 필터, 처음 열면 '우리 나라', 60개 상한.
2. 원정: 적(관계 < 0, 다른 세력) 도시·성만, 마을 없음.
3. 적용: 기준 거점 필드, 원정 대상(oso_op_xset이 그 거점을 받아 임무·기간을 정함).
4. 화면: 탭(고른 탭 붉은 글자), 줄 고르기, 쪽, 정하기 → 순찰대 화면, 순찰대 화면의 '고르기'가 이 화면을 연다.
OMCS 목표 목록의 소유 필터는 test_omcs_order에서 본다.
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
import test_oso_gmq as TG  # noqa: E402
import oso_patch as O  # noqa: E402
import oso_pick as PK  # noqa: E402
import phase0_audit as pa  # noqa: E402

fails = TT.fails
check = TT.check


class VMP(TG.VMQ):
    def run(self, name, *args):
        if name == 'oso_op_set_ai':
            self.qcalls.append((name, *args)); return
        super().run(name, *args)


def setup(vm, n_extra=0):
    """세력: 플레이어 왕국 = fac_kingdom_1, 적 = fac_kingdom_2(관계 -20), 중립 = fac_kingdom_3(관계 10). 거점 위치는 요새(0)에서의 거리."""
    T, P, q = TG.world(vm, member='trp_dragon_knight', stage=6)
    F = vm.N['fac']; k1, k2, k3 = F.index('fac_kingdom_1'), F.index('fac_kingdom_2'), F.index('fac_kingdom_3')
    vm.s('players_kingdom', k1); sh = P.index(O.SH); vm.pos[sh] = 0
    for x in (k2, k3):
        vm.relation[(k1, x)] = vm.relation[(x, k1)] = -20 if x == k2 else 10
    pl = lambda n: P.index(n)  # noqa: E731
    W = {'p_town_1': (30, k1, None), 'p_town_2': (10, k2, None), 'p_town_3': (50, k3, None), 'p_castle_1': (20, k1, 'trp_player'),
         'p_castle_2': (40, k2, None), 'p_village_1': (5, k1, 'trp_player'), 'p_village_2': (15, k2, None)}
    for name, (d, f, lord) in W.items():
        c = pl(name); vm.pos[c] = d; vm.party_fac[c] = f
        vm.parties.setdefault(c, {'slots': {}, 'pris': {}, 'pt': -1})['slots'][O.LORD_SLOT] = T[lord] if lord else -1      # trp_player = 0이라 빈 영주는 -1
    # 나머지 거점은 아주 멀고(1000 + 번호) 세력 없음
    c0, c1 = pl(O.CENTERS[0]), pl(O.CENTERS[1])
    for c in range(c0, c1):
        if c not in vm.pos:
            vm.pos[c] = 1000 + c; vm.party_fac[c] = 0; vm.parties.setdefault(c, {'slots': {}, 'pris': {}, 'pt': -1})['slots'][O.LORD_SLOT] = -1
    return T, P, pl, k1, k2


def lst(vm):
    n = vm.tslots.get((vm.trp[PK.P], PK.N_SLOT), 0)
    return [vm.tslots[(vm.trp[PK.P], PK.C_SLOT + i)] for i in range(n)]


def vm_tests(out):
    vm = VMP(out)
    print('[1] 목록과 필터')
    T, P, pl, k1, k2 = setup(vm); st = lambda k, v: vm.tslots.__setitem__((T[PK.P], k), v)  # noqa: E731
    st(PK.PURPOSE, 1); vm.run('oso_pick_list')
    check(lst(vm) == [pl('p_village_1'), pl('p_castle_1'), pl('p_town_1')], f'처음 = 우리 나라 {lst(vm)}')
    st(PK.OWN, 3); vm.run('oso_pick_list'); check(lst(vm) == [pl('p_village_1'), pl('p_castle_1')], '내 영지')
    st(PK.OWN, 4); vm.run('oso_pick_list'); L = lst(vm)
    check(L[:4] == [pl('p_town_2'), pl('p_village_2'), pl('p_castle_2'), pl('p_town_3')], f'다른 나라 가까운 순 {L[:4]}')
    st(PK.OWN, 1); vm.run('oso_pick_list'); L = lst(vm)
    check(len(L) == PK.MAX and L[:7] == [pl('p_village_1'), pl('p_town_2'), pl('p_village_2'), pl('p_castle_1'), pl('p_town_1'), pl('p_castle_2'), pl('p_town_3')], f'전체 60개 {len(L)}')
    st(PK.KIND, 2); vm.run('oso_pick_list'); check(lst(vm)[:2] == [pl('p_castle_1'), pl('p_castle_2')] and all(pl('p_castle_1') <= c < pl('p_village_1') for c in lst(vm)), '종류: 성')
    st(PK.KIND, 3); st(PK.OWN, 2); vm.run('oso_pick_list'); check(lst(vm) == [pl('p_village_1')], '마을 + 우리 나라')

    print('[2] 원정')
    st(PK.PURPOSE, 2); st(PK.KIND, 0); st(PK.OWN, 0); vm.run('oso_pick_list')
    check(lst(vm) == [pl('p_town_2'), pl('p_castle_2')], f'적 도시·성만 {lst(vm)}')
    st(PK.KIND, 1); vm.run('oso_pick_list'); check(lst(vm) == [pl('p_town_2')], '원정 + 도시')

    print('[3] 열기와 적용')
    T, P, pl, k1, k2 = setup(vm); st = lambda k, v: vm.tslots.__setitem__((T[PK.P], k), v)  # noqa: E731
    st(PK.KIND, 3); vm.opened = []; vm.run('oso_pick_open', 2, pl('p_town_2'))
    check(vm.opened == [PK.PRSNT] and vm.tslots[(T[PK.P], PK.KIND)] == 0 and vm.tslots[(T[PK.P], PK.SEL)] == pl('p_town_2'), '원정으로 열면 마을 종류는 전체로, 고른 것 = 지금 대상')
    b = O.OP_BASE
    st(PK.PURPOSE, 1); st(PK.SEL, pl('p_town_3')); vm.run('oso_pick_apply', 0)
    check(vm.tslots.get((T[O.OPS], b + O.F_ANCHOR)) == pl('p_town_3') and vm.regs[0] == 1, '기준 거점 적용')
    vm.tslots[(T[O.OPS], b + O.F_PARTY)] = 77; vm.qcalls = []; vm.run('oso_pick_apply', 0)
    check(('oso_op_set_ai', 0) in vm.qcalls and vm.tslots.get((T[O.OPS], b + O.F_TARGET)) == 0, '나가 있으면 AI 다시')
    vm.tslots[(T[O.OPS], b + O.F_PARTY)] = 0
    st(PK.PURPOSE, 2); st(PK.SEL, pl('p_castle_2')); vm.run('oso_pick_apply', 0)
    check(vm.tslots.get((T[O.OPS], b + O.F_XC)) == pl('p_castle_2') and vm.tslots.get((T[O.OPS], b + O.F_MISSION)) == 4 and vm.tslots.get((T[O.OPS], b + O.F_XDAYS), 0) > 0, '원정 대상 적용(임무 4, 기간)')


def screen_tests(out):
    print('[4] 화면')
    vm = VMP(out)
    PR = {}
    for f, w, ops in pa.walk(out):
        if f == 'presentations':
            PR.setdefault(w, []).append(ops)
    S = PR[PK.PRSNT]; T, P, pl, k1, k2 = setup(vm); S3 = vm.trp[PK.S3]

    def load(ops):
        vm.overlays.clear(); vm.ovpos.clear(); vm.ovsize.clear(); vm.ovflag.clear(); vm.ovcol.clear(); vm.next_ov = 0; vm.fpm = 1000; vm.ops(ops[0])
        return [o[1] for o in vm.overlays.values() if o[1]]
    ov = lambda k: vm.tslots[(S3, k)]  # noqa: E731
    vm.tslots[(T[PK.P], PK.PURPOSE)] = 1; vm.tslots[(T[PK.P], PK.SEL)] = pl('p_town_1'); tx = load(S)
    for w in ('기준 거점 고르기', '종류', '소유', '전체', '도시', '성', '마을', '우리 나라', '내 영지', '다른 나라', '3개 (1/1쪽), 요새에서 가까운 순서', '뒤로', '정하기'):
        check(w in tx, f'문구 없음: {w}')
    red = [o[1] for k, o in vm.overlays.items() if vm.ovcol.get(k) == O.RED]
    check(red == ['전체', '우리 나라'], f'고른 탭 붉은 글자 {red}')
    check(not TO.overlaps(vm), f'겹침 {TO.overlaps(vm)}'); check(all(TO.text_width(t) < 880 for t in tx), '글자 폭')
    vm.ops(S[2], ov(4 + 3)); check(vm.tslots[(T[PK.P], PK.OWN)] == 4 and vm.opened[-1] == PK.PRSNT, '소유 탭: 다른 나라')
    load(S); vm.ops(S[2], ov(10)); check(vm.tslots[(T[PK.P], PK.SEL)] == pl('p_town_2'), '줄 고르기')
    vm.ops(S[2], ov(4 + 0)); tx = load(S); check(any('가까운 60개 (1/8쪽)' in t for t in tx), f'전체 60개 8쪽 {[t for t in tx if "쪽" in t]}')
    # 최종 검수 OSX-C11: 탭을 바꾸면 고른 거점을 비운다(카드와 정하기도 사라짐)
    check(vm.tslots[(T[PK.P], PK.SEL)] <= 0 and '정하기' not in tx and ov(22) == -1, f'OSX-C11: 소유 탭을 바꿔도 고른 거점이 남음 {vm.tslots[(T[PK.P], PK.SEL)]}')
    vm.ops(S[2], ov(10)); check(vm.tslots[(T[PK.P], PK.SEL)] == pl('p_village_1'), '다시 고르기'); load(S)
    vm.ops(S[2], ov(1)); tx = load(S); check(vm.tslots[(T[PK.P], PK.SEL)] <= 0 and '정하기' not in tx, 'OSX-C11: 종류 탭을 바꿔도 고른 거점이 남음')
    vm.ops(S[2], ov(0)); load(S); vm.ops(S[2], ov(11)); check(vm.tslots[(T[PK.P], PK.SEL)] == pl('p_town_2'), '전체에서 둘째 줄 고르기'); load(S)
    vm.ops(S[2], ov(21)); check(vm.tslots[(T[PK.P], PK.PAGE)] == 1 and vm.tslots[(T[PK.P], PK.SEL)] == pl('p_town_2'), '다음 쪽(고른 거점은 그대로)')
    load(S); vm.opened = []; vm.ops(S[2], ov(22)); check(vm.opened[-1:] == [O.OPATROL] and vm.tslots.get((T[O.OPS], O.OP_BASE + O.F_ANCHOR)) == pl('p_town_2'), '정하기 → 적용·순찰대 화면')
    vm.tslots[(T[PK.P], PK.PURPOSE)] = 2; tx = load(S); check('원정 대상 고르기' in tx and '원정 대상은 적 도시와 성만 나옵니다' in tx and '마을' not in tx and not TO.overlaps(vm), '원정 화면')
    # 순찰대 화면의 고르기
    Q = PR[O.OPATROL]; TT.world(vm); vm.tslots[(T[O.STORE], O.OP_SEL_SLOT)] = 0
    tx = load(Q); check('고르기' in tx, '순찰대 화면 고르기 버튼'); vm.opened = []
    vm.ops(Q[2], vm.tslots[(T[O.STORE], O.UI_SLOT + O.OP_UI + 11)] if (T[O.STORE], O.UI_SLOT + O.OP_UI + 11) in vm.tslots else -99)
    check(vm.opened == [PK.PRSNT] and vm.tslots[(T[PK.P], PK.PURPOSE)] == 1, f'기준 거점 고르기 열기 {vm.opened}')


def main():
    if TT.SRC is None:
        raise SystemExit('사용: py -I -X utf8 tools/wbmerge/test_oso_pick.py <체인 출력의 base15>')
    src = os.path.abspath(TT.SRC)
    with open(O.DEF_CONFIG, encoding='utf-8') as f:
        cfg = json.load(f)
    tmp = tempfile.mkdtemp(prefix='oso_pk_test_')
    try:
        out = os.path.join(tmp, 'out')
        O.build(src, out, cfg, O.load_json(O.DEF_LAYOUT))
        vm_tests(out)
        screen_tests(out)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    TO.zone_sweep(check, 'test_oso_pick')
    print('결과:', '통과' if not fails else f'실패 {len(fails)}건')
    sys.exit(1 if fails else 0)


if __name__ == '__main__':
    main()
