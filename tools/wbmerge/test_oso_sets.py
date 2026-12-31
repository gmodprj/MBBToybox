"""OSO_20 설정 파일 시험(oso_sets.py). 16단계 생성 결과를 test_oso.py 해석기로 실행한다.

실행: py -I -X utf8 tools/wbmerge/test_oso_sets.py <15단계 출력(체인 출력의 base15)>

1. 쓰기·읽기: 수치 설정·치트를 자리에 쓰고, 값을 바꾼 뒤 읽으면 되돌아옴. 읽으면 공용 자동 파일(osoconfig)도 갱신.
2. 없는 파일·형식이 다른 파일은 아무것도 바꾸지 않음, 범위 밖 값은 자름, 없는 키는 지금 값.
3. 새 이름으로 저장(이름 없음 -2, 같은 이름은 같은 자리, 10개가 차면 -1), 이름 목록, 삭제.
4. 화면: 문구·겹침·폭, 줄 고르기, 불러오기·덮어쓰기·삭제 확인 패널, 설정 화면의 버튼.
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
import oso_sets as SE  # noqa: E402
import phase0_audit as pa  # noqa: E402

fails = TT.fails
check = TT.check
world = TT.world


class VMS(TT.VMX):
    def reset(self):
        super().reset(); self.pnames = {}

    def extra(self, n, a, v, loc):
        if n == 'troop_set_plural_name':
            self.pnames[self.ix(v(0))] = self.strs.get(v(1), ''); return True
        if n == 'str_store_troop_name_plural' and self.ix(v(1)) in self.pnames:
            self.strs[v(0)] = self.pnames[self.ix(v(1))]; return True
        if n == 'dict_erase':
            self.dicts[v(0)].pop(self.qname(a[1]), None); return True
        if n == 'dict_delete_file_json':
            self.files.pop(self.qname(a[0]), None); return True
        if n == 'str_store_string_reg':
            self.strs[v(0)] = self.strs.get(v(1), ''); return True
        return super().extra(n, a, v, loc)

    def extra_cond(self, n, a, v):
        if n == 'str_is_empty':
            return self.strs.get(v(0), '') == ''
        return super().extra_cond(n, a, v)


def vm_tests(out, P):
    vm = VMS(out); T = vm.trp; S3 = T[SE.S3]
    k0, lo0, hi0 = P[0][0], P[0][2], P[0][3]
    print('[1] 쓰기·읽기')
    world(vm); vm.files = {}; vm.s('oso_cheat', 1); vm.s(f'oso_c_{k0}', lo0 + 1); vm.s('oso_ch_free', 1); vm.s('oso_ch_preset', 1); vm.run('oso_set_write', 2)
    f = vm.files.get('ososet2', {}); check(f.get('magic') == SE.MAGIC and any(x.replace(' ', '_') == k0 and y == lo0 + 1 for x, y in f.items()), f'파일 {list(f)[:4]}')
    check(f.get('osochfree') == 1, f'치트 키 {[k for k in f if "ch" in k]}')
    vm.s(f'oso_c_{k0}', hi0); vm.s('oso_ch_free', 0); vm.s('oso_ch_preset', 0); vm.run('oso_set_read', 2)
    check(vm.regs[0] == 1 and vm.g(f'oso_c_{k0}') == lo0 + 1 and vm.g('oso_ch_free') == 1 and vm.g('oso_ch_preset') == 1, '읽으면 되돌아옴')
    vm.s('oso_cheat', 0); [vm.s(v, 0) for v in SE.CH.VARS_FILE]; vm.s(f'oso_c_{k0}', hi0); vm.run('oso_set_read', 2)
    check(vm.regs[0] == 1 and vm.g(f'oso_c_{k0}') == lo0 + 1 and not any(vm.g(v) for v in SE.CH.VARS_FILE), '치트 사용이 꺼진 세이브: 파일의 치트는 켜지지 않고 수치만 읽음'); vm.s('oso_cheat', 1)
    check('osoconfig' in vm.files, '읽으면 공용 자동 파일 갱신')
    print('[2] 없는 파일·범위')
    vm.s(f'oso_c_{k0}', hi0); vm.run('oso_set_read', 5); check(vm.regs[0] == 0 and vm.g(f'oso_c_{k0}') == hi0, '없는 파일은 무변경')
    vm.files['ososet3'] = {'magic': 1, k0: lo0}; vm.run('oso_set_read', 3); check(vm.regs[0] == 0 and vm.g(f'oso_c_{k0}') == hi0, '형식 다름은 무변경')
    f = dict(vm.files['ososet2']); kk = next(x for x in f if x.replace(' ', '_') == k0); f[kk] = hi0 + 999; f.pop('osochfree')
    vm.files['ososet4'] = f; vm.s('oso_ch_free', 0); vm.run('oso_set_read', 4)
    check(vm.g(f'oso_c_{k0}') == hi0 and vm.g('oso_ch_free') == 0, f'범위로 자름·없는 키는 그대로 {vm.g(f"oso_c_{k0}")}')
    print('[3] 이름·새 저장·삭제')
    vm.files = {}; vm.pnames = {S3: ''}; vm.run('oso_set_new'); check(vm.regs[0] == -2, '이름 없으면 -2')
    vm.pnames[S3] = '궁수 실험'; vm.run('oso_set_new'); check(vm.regs[0] == 0 and 'ososet0' in vm.files, f'첫 빈 자리 {vm.regs[0]}')
    vm.run('oso_set_name', 0); check(vm.regs[0] == 1 and vm.strs.get(3) == '궁수 실험', f'이름 {vm.strs.get(3)}')
    vm.run('oso_set_new'); check(vm.regs[0] == 0, '같은 이름은 같은 자리')
    for i in range(1, SE.N_FILES):
        vm.pnames[S3] = f'n{i}'; vm.run('oso_set_new'); check(vm.regs[0] == i, f'자리 {i}')
    vm.pnames[S3] = 'over'; vm.run('oso_set_new'); check(vm.regs[0] == -1, '10개가 차면 -1')
    vm.run('oso_set_delete', 4); vm.run('oso_set_name', 4)
    check(vm.regs[0] == 0 and 'ososet4' not in vm.files and vm.strs.get(3) == '(빈 자리)', '삭제')
    vm.run('oso_set_new'); check(vm.regs[0] == 4, '지운 자리에 새로')


def screen_tests(out, P):
    print('[4] 화면')
    vm = VMS(out); T = vm.trp; S3 = T[SE.S3]
    PR = {}
    for f, w, ops in pa.walk(out):
        if f == 'presentations':
            PR.setdefault(w, []).append(ops)
    S = PR[SE.PRSNT]

    def load(ops):
        vm.overlays.clear(); vm.ovpos.clear(); vm.ovsize.clear(); vm.ovflag.clear(); vm.next_ov = 0; vm.ops(ops[0])
        return [o[1] for o in vm.overlays.values() if o[1]]
    ov = lambda k: vm.tslots[(T[O.STORE], O.UI_SLOT + k)]  # noqa: E731
    world(vm); vm.files = {}; vm.pnames = {S3: '기본'}; vm.run('oso_set_new'); vm.tslots[(S3, SE.SEL_SLOT)] = -1
    tx = load(S)
    for w in ('1. 기본', '2. (빈 자리)', '새 이름', '새 이름으로 저장', '완료'):
        check(w in tx, f'문구 없음: {w}')
    check('불러오기' not in tx and any('설정 파일' in t for t in tx), f'고르기 전에는 불러오기 없음 {tx[:3]}')
    check(not TO.overlaps(vm), f'겹침 {TO.overlaps(vm)}'); check(all(TO.text_width(t) < 900 for t in tx), f'폭 {[t for t in tx if TO.text_width(t) >= 900]}')
    # 수정 지시서 3 DSN-32: 빈 자리 줄은 프리셋 목록의 빈 자리와 같은 흐린 색. DSN-37: 목록 줄을 누르면 일어나는 일을 한 줄로 알린다(알림 구역 밖, 상자 안)
    check(TO.text_color(vm, '2. (빈 자리)') == [TO.slot_ink(S[0])] and TO.text_color(vm, '10. (빈 자리)') == [TO.slot_ink(S[0])] and TO.text_color(vm, '1. 기본') == [None], f"DSN-32 빈 자리 줄 색 {TO.text_color(vm, '2. (빈 자리)')} {TO.text_color(vm, '1. 기본')}")
    g_ = [b for b in TO.boxes(vm) if b[0].startswith('줄을 누르면')]
    check(len(g_) == 1 and g_[0][0].endswith('니다.') and '^' not in g_[0][0] and g_[0][1] >= 360 and g_[0][2] <= 950 and g_[0][3] >= 80, f'DSN-37 설정 파일 목록 안내 {g_}')
    vm.ops(S[2], ov(SE.UI0 + 0)); check(vm.tslots.get((S3, SE.SEL_SLOT)) == 0, '줄 고르기')
    tx = load(S); check(all(w in tx for w in ('불러오기', '덮어쓰기', '삭제')) and not TO.overlaps(vm), f'고른 뒤 {TO.overlaps(vm)}')
    # 최종 검수 OSX-C06: 빈 자리를 고르면 덮어쓰기를 보이지 않고, 이름 칸이 비면 저장하지 않고 알린다
    vm.tslots[(S3, SE.SEL_SLOT)] = 1; tx = load(S); check('덮어쓰기' not in tx and '완료' in tx and ov(SE.UI0 + 13) == -1 and not TO.overlaps(vm), f'OSX-C06: 빈 자리에 덮어쓰기가 보임 {[t for t in tx if "쓰기" in t]}')
    check(TO.text_color(vm, '2. (빈 자리)') == [TO.selected_ink(S[0])] and TO.text_color(vm, '3. (빈 자리)') == [TO.slot_ink(S[0])], f"DSN-32 고른 빈 자리 줄은 고른 색 {TO.text_color(vm, '2. (빈 자리)')}")
    vm.tslots[(S3, SE.SEL_SLOT)] = 0; load(S); f_ = dict(vm.files); vm.pnames[S3] = ''; vm.msgs = []
    vm.ops(S[2], ov(SE.UI0 + 13)); c_ = vm.g('oso_confirm')
    if c_ == SE.CF_SAVE:
        load(S); vm.ops(S[2], vm.tslots[(T[O.STORE], O.CONFIRM_SLOTS[0])])
    check(vm.files == f_ and vm.g('oso_confirm') == 0 and vm.msgs == ['이름을 먼저 입력하십시오.'], f'OSX-C06: 이름 칸이 빈 채 덮어씀 {vm.msgs}')
    vm.pnames[S3] = '기본 둘'; vm.msgs = []; load(S); vm.ops(S[2], ov(SE.UI0 + 13)); check(vm.g('oso_confirm') == SE.CF_SAVE, '이름이 있으면 덮어쓰기 확인 패널')
    load(S); vm.ops(S[2], vm.tslots[(T[O.STORE], O.CONFIRM_SLOTS[0])]); vm.run('oso_set_name', 0)
    check(vm.strs.get(3) == '기본 둘' and any('기본 둘 파일(자리 1)에 저장' in m_ for m_ in vm.msgs), f'덮어쓰기 실행 {vm.strs.get(3)} {vm.msgs}')
    vm.pnames[S3] = '기본'; load(S); vm.ops(S[2], ov(SE.UI0 + 13)); load(S); vm.ops(S[2], vm.tslots[(T[O.STORE], O.CONFIRM_SLOTS[0])]); load(S)
    k0 = f'oso_c_{P[0][0]}'
    v0 = vm.g(k0); vm.s(k0, v0 + 1); vm.ops(S[2], ov(SE.UI0 + 12)); check(vm.g('oso_confirm') == SE.CF_LOAD, '불러오기 확인 패널')
    tx = load(S); check(any('기본 파일의 설정을 불러옵니다' in t for t in tx) and not TO.overlaps(vm), f'패널 {tx}')
    vm.ops(S[2], vm.tslots[(T[O.STORE], O.CONFIRM_SLOTS[0])]); check(vm.g(k0) == v0 and vm.g('oso_confirm') == 0, '불러오기 실행')
    load(S); vm.ops(S[2], ov(SE.UI0 + 14)); load(S); vm.ops(S[2], vm.tslots[(T[O.STORE], O.CONFIRM_SLOTS[0])]); check('ososet0' not in vm.files, '삭제 실행')
    vm.opened = []; load(S); vm.ops(S[2], ov(SE.UI0 + 15)); check(vm.opened == [O.SETTINGS], '완료 → 설정')
    ST = PR[O.SETTINGS]; world(vm); tx = load(ST); check('설정 파일' in tx and '치트 사용' in tx and '치트' not in tx and not TO.overlaps(vm), f'설정 화면 {tx} {TO.overlaps(vm)}')
    vm.opened = []; vm.ops(ST[2], ov(SE.SET_SLOT)); check(vm.opened == [SE.PRSNT], f'설정 → 설정 파일 {vm.opened}')


def main():
    if TT.SRC is None:
        raise SystemExit('사용: py -I -X utf8 tools/wbmerge/test_oso_sets.py <체인 출력의 base15>')
    src = os.path.abspath(TT.SRC)
    with open(O.DEF_CONFIG, encoding='utf-8') as f:
        cfg = json.load(f)
    tmp = tempfile.mkdtemp(prefix='oso_set_test_')
    try:
        out = os.path.join(tmp, 'out')
        O.build(src, out, cfg, O.load_json(O.DEF_LAYOUT))
        P, _ = O.make_params(cfg)
        vm_tests(out, P)
        screen_tests(out, P)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    TO.zone_sweep(check, 'test_oso_sets')
    print('결과:', '통과' if not fails else f'실패 {len(fails)}건')
    sys.exit(1 if fails else 0)


if __name__ == '__main__':
    main()
