"""Complete의 실제 명령을 읽는다. 모든 파일·병력 변경은 해석기 메모리에만 남는다."""
from copy import deepcopy
from pathlib import Path
import sys
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parent))
import test_oso_preset as P
import test_oso_eximp as X
import test_oso_ckstat as K
import test_oso_sets as S
import omcs_vm
import wbfmt as W

PS = P.PS
SE = S.SE


class BannerVM(P.VMP):
    def extra(self, n, a, v, loc):
        if n in ('party_get_banner_icon', 'party_set_banner_icon'):
            return omcs_vm.extra(self, n, a, v, loc)
        return super().extra(n, a, v, loc)


def views(out, vm):
    rows = W.read_lines(Path(out)/'presentations.txt')
    screens = {}
    for name in (SE.PRSNT, PS.PRESETS, PS.PEDIT):
        i, = [j for j, r in enumerate(rows) if r.startswith(name+' ')]
        screens[name] = [W.parse_block(s.split(), 1)[0] for s in rows[i+1:i+4]]

    def load(name):
        for field in (vm.overlays, vm.ovpos, vm.ovsize, vm.ovflag, vm.ovcol):
            field.clear()
        vm.next_ov = 0
        vm.ops(screens[name][0])
        return '\n'.join(o[1] for o in vm.overlays.values() if o[1])

    def hit(name, slot):
        t = vm.trp[SE.STORE if name == SE.PRSNT else PS.E]
        ov = vm.tslots[t, slot]
        assert ov >= 0, (slot, ov)
        vm.ops(screens[name][2], ov)
    return load, hit


def settings(out, vm):
    load, hit = views(out, vm)
    P.setup(vm)
    t = vm.trp[SE.S3]
    vm.tslots[t, SE.SEL_SLOT] = -1
    panel = SE.PRSNT
    for n in range(10):
        vm.pnames[t] = f'공용{n+1}'
        load(panel)
        hit(panel, SE.UI0+11)
        assert vm.tslots[t, SE.SEL_SLOT] == n and vm.g('oso_confirm') == 0
    saved = deepcopy(vm.files)
    vm.pnames[t] = '공용2'
    vm.s('oso_ch_free', 1)
    for key in (1, 0):
        load(panel)
        hit(panel, SE.UI0+11)
        assert vm.files == saved and vm.g('oso_confirm') == SE.CF_SAVE
        assert '공용 설정 2번 · 공용2' in load(panel)
        assert not P.TO.overlaps(vm)
        hit(panel, SE.CONFIRM_SLOTS[key])
        assert vm.g('oso_confirm') == 0
        if key:
            assert vm.files == saved
    assert {k for k in vm.files if vm.files[k] != saved[k]} == {'ososet1'}
    assert vm.files['ososet1']['osochfree'] == 1
    print('PASS 10 settings, same-name overwrite confirm, cancel, exact destination')


def presets(out, vm):
    load, hit = views(out, vm)
    troops, _, _ = P.setup(vm)
    edit, panel = PS.PEDIT, PS.PRESETS
    e = troops[PS.E]
    knight = troops['trp_dragon_knight']
    tx = troops['trp_tx_0007']
    for kind in (1, 2):
        t = troops[PS.PT[kind]]
        for i in range(20):
            P.put(vm, t, i*PS.PW, [(tx if i == 0 else knight, i+1)])
            vm.strs[PS.NS] = '공용'
            vm.run('oso_ps_write', kind, i, 1)
    for kind, index, label in [(1, 1, '순찰대'), (2, 19, '군대')]:
        t = troops[PS.PT[kind]]
        vm.run('oso_ps_open', kind, 0, 0)
        assert P.slots(vm, t, 0) == [(tx, 1)]
        vm.tslots[e, PS.PAGE] = index//PS.ROWS
        before = deepcopy(vm.files['osopreset'])
        load(panel)
        hit(panel, index%PS.ROWS)
        for button in (1, 0):
            load(panel)
            hit(panel, 26)
            assert f'{label} {index+1}번 · 공용' in load(panel)
            assert not P.TO.overlaps(vm)
            hit(panel, PS.CONFIRM_SLOTS[button])
            if button:
                assert vm.files['osopreset'] == before
        prefix = f'k{kind}p{index}'
        assert vm.files['osopreset'] == before | {prefix+'m':'', prefix+'n':0}
        vm.run('oso_ps_load', kind)
        assert P.slots(vm, t, index*PS.PW) == [] and P.slots(vm, t, 0) == [(tx, 1)]
        assert '구성을 누르세요' in load(panel)
        hit(panel, 22)
        assert f'{label} 프리셋 구성 · 공용 {index+1}번' in load(edit)
    print('PASS O06 patrol and army, 40 records, pages, cancel, reload, title')


    vm.s('oso_ch_preset', 1)
    # 이름이 중복된 원본 행은 VM의 이름 사전에서 빠진다. 실제 행 순서로 플래그를 복원한다.
    rows = W.read_lines(Path(out)/'troops.txt')
    for i, j in enumerate(k for k, row in enumerate(rows) if row.startswith('trp_')):
        vm.flags[i] = int(rows[j].split()[4])
        vm.level[i] = int(rows[j+2].split()[-1])
    vm.run('oso_ps_edit', 1, 0)
    expected = [i for i in range(1, troops['trp_tx32_rel'])
                if not vm.flags[i] & 16 and vm.level[i] >= 1 and vm.N['trp'][i] not in PS.STORES]
    assert len(expected) == vm.tslots[e, PS.CN] > 1999
    def key(i):
        return (e, PS.CAND+i if PS.CAND+i < PS.P_OK else PS.CCNT+PS.CAND+i-PS.P_OK)
    assert [vm.tslots[key(i)] for i in range(len(expected))] == expected
    for index in (1499, 1500, 1998, 1999, len(expected)-1):
        vm.tslots[e, PS.CPAGE] = index//PS.ROWS
        vm.tslots[e, PS.COMP] = 0
        load(edit)
        hit(edit, index%PS.ROWS+2)
        assert P.slots(vm, e, PS.COMP) == [(expected[index], 1)]
    vm.pnames[troops[PS.SRCH_T]] = 'tx_0007'
    vm.tslots[e, PS.SRCH] = 1
    vm.run('oso_ps_cands')
    assert vm.tslots[e, PS.CN] == 1 and vm.tslots[key(0)] == tx
    for i in range(troops['trp_tx32_rel'], len(troops)):
        vm.files['osopreset'].update(k1p0t0=i, k1p0a0=vm.N['trp'][i])
        vm.run('oso_ps_load', 1)
        assert not P.slots(vm, troops[PS.PT[1]], 0)
    print('PASS', len(expected), 'candidates, search, overflow clicks and TX32 exclusions')


def imports(out):
    vm = P.TO.VM(out)
    w = X.World(vm)
    sh = w.sh
    w.make('trp_dragon_knight', levels={'storage':1})
    for i in range(3):
        vm.inv[vm.trp[X.O.STORE], 10+i] = [w.items[i], 0, 1]
    w.add('trp_tx_0007', 6)
    w.add('trp_tx25_unit3', 7)
    w.add('trp_tx32_rel', 2)
    vm.run('oso_ei_export', 1, 15)
    data = deepcopy(vm.files['osoexport1'])
    w.make('trp_dragon_knight', levels={'storage':1})
    for i in range(10, 105):
        vm.inv[vm.trp[X.O.STORE], i] = [w.items[5], 0, 1]
    vm.files['osoexport1'] = data
    vm.run('oso_ei_import', 1, 6, 1)
    r = X.res(vm)
    assert (r['items'], r['iover'], vm.g('oso_ei_done')) == (1, 2, 6), r
    assert vm.members[sh] == {vm.trp['trp_tx_0007']:6, vm.trp['trp_tx25_unit3']:7}, vm.members[sh]
    vm.run('oso_ei_import', 1, 2, 1)
    assert vm.regs[0] == 5
    print('PASS A151 partial capacity, TX garrison, reject TX32, reject duplicate')


def verify(out):
    vm = BannerVM(out)
    settings(out, vm)
    presets(out, vm)
    imports(out)
    with patch.object(P, 'VMP', BannerVM):
        P.vm_tests(out)
    files = X.vm_tests(out)
    X.cko_tests(out, files)
    ix = S.O.FACILITIES.index('cko') + 1
    for paid, setting in [(1, 3), (0, 4), (3, 1)]:
        S.world(vm)
        vm.s('player_honor', 40)
        vm.gems = 5
        vm.s('oso_c_cko_gems', paid)
        vm.run('oso_build_start', ix)
        assert vm.gems == 5-paid and vm.shslots[S.O.CKO_GEM_SLOT] == paid+1
        vm.s('oso_c_cko_gems', setting)
        vm.run('oso_build_cancel')
        assert vm.gems == 5 and vm.shslots.get(S.O.CKO_GEM_SLOT, 0) == 0
    print('PASS CKO eligibility, no import charge, construction gem refunds')
    cfg, dflt, _ = K.defaults()
    params = S.O.make_params(cfg)[0]
    S.vm_tests(out, params)
    S.screen_tests(out, params)
    sid = K.skill_ids(out)
    walk = K.pa.walk

    def fort_load(d):
        # 16단계 시험용 VM은 다른 모드의 시작 이벤트를 지원하지 않는다.
        for f, w, ops in walk(d):
            if f == 'scripts' and w == 'wse_savegame_loaded':
                bonus = (13 << 56) + vm.N['script'].index('oso_ck_bonus')
                k = next(i for i, (op, a) in enumerate(ops) if op == 1 and a[0] == bonus)
                yield f, w, ops[:k+1]
                return

    with patch.object(K.pa, 'walk', fort_load):
        K.bonus_tests(out, dflt, sid)
    K.apply_tests(out, dflt, sid)
    K.hook_tests(out, dflt, sid)
    assert not (K.fails or X.fails or P.fails or S.fails)
    print('PASS settings, presets, import, CKO applied/target and _save')


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('assertions required')
    verify(sys.argv[1])
