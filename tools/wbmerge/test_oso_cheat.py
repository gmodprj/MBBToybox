"""OSO_20 치트 시험(oso_cheat.py). 16단계 생성 결과를 test_oso.py의 해석기로 실행한다(OMCS 훅은 생성한 연산 확인).

실행: py -I -X utf8 tools/wbmerge/test_oso_cheat.py <15단계 출력(체인 출력의 base15)>

1. 꺼짐(0): 원래 규칙 그대로(건설 기간, 기사단 목록, 비용, 한도).
2. 즉시 건설, 모든 기사단 모집, 비용 무료(모집·하사관 -> 기사·변환·원본 계열 승급·강화·장비 견적), 한도·조건 해제, 자금 버튼.
3. 귀족 신병 모집가 0(설정 범위 안)일 때 자금 제한이 걸리지 않음(OSO_20에서 고친 결함).
4. 화면: 치트 화면 문구·겹침·체크박스가 변수를 바꿈, 설정 화면의 치트 버튼.
OMCS 훅은 17단계 빌드(splice가 표식 개수를 검사)와 test_omcs_* 해석기 시험으로 본다.
"""
import copy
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
import phase0_audit as pa  # noqa: E402

fails = TT.fails
check = TT.check
world = TT.world


def vm_tests(out):
    vm = TT.VMX(out); T = vm.trp; N = vm.N
    pk = T['trp_phoenix_knight']; mp = N['p'].index('p_main_party')
    lst = lambda: [vm.tslots.get((T[OD.S3], OD.LIST + i)) for i in range(vm.tslots.get((T[OD.S3], OD.LIST_N), 0))]  # noqa: E731
    print('[1] 꺼짐')
    ix = O.FACILITIES.index('training') + 1
    world(vm); vm.run('oso_build_start', ix); check(vm.g('oso_build_fac') == ix and vm.g('oso_lv_training') == 0, '꺼짐: 공사 진행')
    world(vm); vm.run('oso_ord_list', pk); check(lst() == [pk], f'꺼짐: 목록 {lst()}')
    world(vm); vm.free[mp] = 50; vm.run('oso_recruit_calc'); check(vm.regs[12] > 0, '꺼짐: 모집가')
    world(vm); vm.run('oso_garrison_limit'); check(vm.regs[0] < CH.LIMIT, '꺼짐: 주둔 한도')

    print('[2] 켬')
    world(vm); vm.s('oso_ch_build', 1); f0 = vm.g('oso_funds'); vm.run('oso_build_start', ix)
    check(vm.regs[0] == 1 and vm.g('oso_lv_training') == 1 and vm.g('oso_build_fac') == 0 and vm.g('oso_funds') < f0, f'즉시 건설 lv {vm.g("oso_lv_training")} fac {vm.g("oso_build_fac")}')
    world(vm); vm.s('oso_ch_allord', 1); vm.run('oso_ord_list', pk)
    check(len(lst()) == 20 and lst()[0] == pk and lst()[-1] == T['trp_player_knight'] and len(set(lst())) == 20, f'모든 기사단 {len(lst())}')
    dk = T['trp_dragon_knight']
    world(vm); vm.s('oso_ch_allord', 1); vm.s('oso_ord_sel', dk); vm.run('oso_validate', 1); vm.run('oso_ord_pick'); check(vm.regs[1] == dk, '지부 없는 기사단 고르기')
    world(vm, funds=0); vm.s('oso_ch_free', 1); vm.free[mp] = 50; vm.run('oso_recruit_calc')
    check(vm.regs[12] == 0 and vm.regs[14] == 50, f'모집 무료 {vm.regs[12]} 최대 {vm.regs[14]}')
    vm.s('oso_rc_qty', 3); vm.run('oso_recruit_do'); check(vm.members.get(mp) == {pk: 3} and vm.g('oso_funds') == 0, f'무료 모집 실행 {vm.members}')
    world(vm, funds=0); vm.s('oso_ch_free', 1); vm.members = {mp: {T['trp_phoenix_drake']: 3}} if 'trp_phoenix_drake' in T else {}
    vm.run('oso_squire_plan'); check(vm.regs[33] == 0, f'하사관 -> 기사 값 {vm.regs[33]}')
    world(vm); vm.s('oso_ch_free', 1); vm.tslots[(T['trp_player'], 7)] = 0; vm.run('oso_convert_plan')
    check(vm.regs[33] == 0 and vm.regs[35] == 0, f'변환 명성 {vm.regs[33]} 보석 {vm.regs[35]}')
    world(vm); vm.s('oso_ch_free', 1); vm.run('oso_upgrade_cost', T['trp_rav_knight']); check(vm.regs[0] == 0, f'원본 계열 승급 {vm.regs[0]}')
    world(vm); vm.s('oso_ch_free', 1); vm.run('oso_imp_cost', pk); check((vm.regs[30], vm.regs[29]) == (0, 0), f'강화 비용 {vm.regs[30]} {vm.regs[29]}')
    world(vm, funds=0); vm.s('oso_ch_free', 1); vm.tslots[(T['trp_player'], 7)] = 0; vm.run('oso_imp_do', pk)
    check(vm.regs[0] == 1 and vm.tslots.get((pk, OD.IMP_SLOT)) == 1, '자금·명성 0으로 강화')
    world(vm); vm.s('oso_ch_free', 1); vm.s('pop_item', 77); vm.cost = {77: (3000, 6)}; vm.run('oso_ck_quote'); check(vm.g('temp') == 0, f'장비 견적 {vm.g("temp")}')
    world(vm); vm.s('oso_ch_limit', 1); vm.run('oso_garrison_limit'); check(vm.regs[0] == CH.LIMIT, '주둔 한도 해제')
    vm.s('oso_suspended', 1); vm.run('oso_garrison_limit'); check(vm.regs[0] == CH.LIMIT, '효과 정지 중에도')
    world(vm); vm.s('oso_funds', 5); vm.run('oso_ch_gift'); check(vm.g('oso_funds') == 5 + CH.GIFT, '자금 +100만')
    vm.s('oso_funds', O.FUNDS_CAP - 10); vm.run('oso_ch_gift'); check(vm.g('oso_funds') == O.FUNDS_CAP, '자금 상한')

    # R2-C14: 자금이 상한이면 '0 디나르를 더했습니다' 대신 까닭
    world(vm); vm.s('oso_funds', O.FUNDS_CAP); vm.msgs = []; vm.run('oso_ch_gift'); check(len(vm.msgs) == 1 and '상한' in vm.msgs[-1] and '디나르를 더했습니다' not in vm.msgs[-1] and vm.g('oso_funds') == O.FUNDS_CAP, f'R2-C14 상한에서 자금 버튼 {vm.msgs}')
    free_msgs(vm, mp, pk)

    print('[3] 귀족 신병 모집가 0')
    world(vm, funds=0, oso_nb_pool=7); vm.s('oso_c_nb_price', 0); vm.free[mp] = 50; vm.s('oso_rc_troop', 2); vm.run('oso_recruit_calc')
    check(vm.regs[12] == 0 and vm.regs[14] == 7 and vm.regs[15] == 4, f'가격 0 {[vm.regs[k] for k in (12, 14, 15)]}')


def free_msgs(vm, mp, pk):
    """R2-C01·R2-C11: 즉시 건설은 완공 알림 하나만, 비용 0인 일의 알림에는 돈 이야기가 없다. 치트를 끄면 원래 문구 그대로."""
    T = vm.trp; ix = O.FACILITIES.index('training') + 1; world(vm); vm.run('oso_squire_plan'); dr = vm.regs[30]
    for on_ in (0, 1):
        world(vm); vm.s('oso_ch_build', on_); vm.msgs = []; vm.run('oso_build_start', ix); st, dn = [sum(1 for m in vm.msgs if w in m) for w in ('일 뒤 완공', '공사가 끝났습니다')]
        check((st, dn) == ((0, 1) if on_ else (1, 0)), f'R2-C01 건설 알림(즉시 건설 {on_}) {vm.msgs}')

    def recruit():
        vm.free[mp] = 50; vm.s('oso_rc_qty', 3); vm.run('oso_recruit_do')

    def line():
        vm.members = {mp: {vm.tslots[(T[O.STORE], O.LINE_SLOT + 1)]: 5}}; vm.run('oso_line_do', 0, 2)      # 계열의 첫 단계

    def squire():
        vm.members = {mp: {dr: 3}}; vm.run('oso_squire_do', 2)

    def order():
        vm.s('oso_lv_cko', 1); vm.s('g_pop_upgrade_troop', T['trp_player_knight']); vm.s('pop_item', 77); vm.cost = {77: (3000, 6)}; vm.run('oso_ck_quote'); vm.run('oso_ck_buy')
    for nm, fn, end in (('모집', recruit, '명을 모집했습니다.'), ('계열 승급', line, '명으로 승급했습니다.'), ('하사관 승급', squire, '명으로 승급했습니다.'), ('장비 주문', order, '일 뒤 바뀝니다.')):
        for on_ in (0, 1):
            world(vm); vm.run('oso_validate', 0); vm.run('oso_lines', pk); vm.s('oso_ch_free', on_); vm.msgs = []; fn(); ms = [m for m in vm.msgs if end in m or '디나르' in m]
            check(len(ms) == 1 and (ms[0].endswith(end) if on_ else ' 디나르' in ms[0] and '-0 ' not in ms[0]), f'R2-C11 {nm}(비용 무료 {on_}) {vm.msgs}')


def screen_tests(out):
    print('[4] 화면')
    vm = TT.VMX(out); T = vm.trp
    PR = {}
    for f, w, ops in pa.walk(out):
        if f == 'presentations':
            PR.setdefault(w, []).append(ops)
    S = PR[CH.PRSNT]

    def load(ops):
        vm.overlays.clear(); vm.ovpos.clear(); vm.ovsize.clear(); vm.ovflag.clear(); vm.next_ov = 0; vm.ops(ops[0])
        return [o[1] for o in vm.overlays.values() if o[1]]
    world(vm); vm.s('oso_cheat', 1); vm.s('oso_ch_free', 1); vm.closed = False; tx = load(S); check(not vm.closed, '치트 사용을 켰으면 열려 있음')
    for w in ('치트', '기사단 요새', '군사 지휘', '기사단 자금 +100만', '완료'):
        check(w in tx, f'문구 없음: {w}')
    check(sum(1 for o in vm.overlays.values() if o[0] == 'create_check_box_overlay') == len(CH.ROWS) + 1, '체크박스 수')
    check(not TO.overlaps(vm), f'겹침 {TO.overlaps(vm)}'); check(all(TO.text_width(t) < 880 for t in tx), f'폭 {[t for t in tx if TO.text_width(t) >= 880]}')
    # 최종 검수 수정 지시서 3 DSN-12: 아래 버튼 줄의 문구 양옆 여백(넓힌 '기사단 관계와 퀘스트'는 10 이상, 검수 지적이 없는 옆 버튼은 지금 값 8 이상), 버튼과 아이콘이 서로 겹치지 않는다
    row = TO.game_buttons(vm, CH.BTN_Y); ic = [b for b in TO.mesh_boxes(vm) if b[0].startswith('아이콘 ') and b[3] == CH.BTN_Y + 5]; seq = sorted(row + ic, key=lambda b: b[1])
    check([b[0] for b in row] == ['기사단 자금 +100만', '기사단 관계와 퀘스트'] and len(ic) == 2 and all(TO.btn_slack(b[0], b[2] - b[1]) >= (10 if '퀘스트' in b[0] else 8) for b in row) and all(p[2] <= q[1] for p, q in zip(seq, seq[1:])) and seq[0][1] >= 50,
          f'DSN-12 치트 버튼 줄 {[(b[0], b[1], b[2], round(TO.btn_slack(b[0], b[2] - b[1]), 1)) for b in row]} 아이콘 {[(b[1], round(b[2], 1)) for b in ic]}')
    ov = lambda k: vm.tslots[(T[O.STORE], O.UI_SLOT + k)]  # noqa: E731
    vm.ops(S[2], ov(CH.SLOT0 + 0), 1); check(vm.g('oso_ch_build') == 1, '체크박스 켬')
    vm.ops(S[2], ov(CH.SLOT0 + 0), 0); check(vm.g('oso_ch_build') == 0, '체크박스 끔')
    vm.ops(S[2], ov(CH.PRESET_SLOT), 1); check(vm.g('oso_ch_preset') == 1, '프리셋 제한 없음 켬'); vm.ops(S[2], ov(CH.PRESET_SLOT), 0); check(vm.g('oso_ch_preset') == 0, '프리셋 제한 없음 끔')
    f0 = vm.g('oso_funds'); vm.ops(S[2], ov(CH.SLOT0 + 7)); check(vm.g('oso_funds') == min(O.FUNDS_CAP, f0 + CH.GIFT), '자금 버튼')
    vm.opened = []; vm.ops(S[2], ov(CH.SLOT0 + 8)); check(vm.opened == [O.SETTINGS], f'완료 → 설정 {vm.opened}')
    ST = PR[O.SETTINGS]; world(vm); vm.s('oso_cheat', 1); tx = load(ST); check(tx.count('치트') == 1 and not TO.overlaps(vm), f'설정 화면 치트 버튼 {TO.overlaps(vm)}')
    vm.opened = []; vm.ops(ST[2], ov(CH.SET_SLOT)); check(vm.opened == [CH.PRSNT], f'설정 → 치트 {vm.opened}')
    # R2-C01: 건설 확인 패널, R2-C10: 승급소 변환 줄
    for on_ in (0, 1):
        world(vm); vm.s('oso_ch_build', on_); vm.s('oso_fc_sel', O.FACILITIES.index('training') + 1); vm.s('oso_confirm', 7); tx = load(PR[O.FACILITY]); p_ = [t for t in tx if '등급을 짓습니다' in t]
        check(len(p_) == 1 and ('기간 ' in p_[0]) == (not on_) and ('바로 완공(치트)' in p_[0]) == bool(on_), f'R2-C01 건설 확인(즉시 건설 {on_}) {p_}'); vm.s('oso_confirm', 0)
        world(vm); vm.s('oso_ch_free', on_); tx = load(PR[O.PROMOTE]); a_, b_ = [sum(1 for t in tx if w in t) for w in ('보석 1개 = ', '비용 없음 (비용 무료 치트)')]
        check((a_, b_) == ((0, 2) if on_ else (2, 0)) and not TO.overlaps(vm), f'R2-C10 변환 줄(비용 무료 {on_}) {[t for t in tx if "건강" in t]} {TO.overlaps(vm)}')
    use_tests(out, vm, PR, load, ov)


def use_tests(out, vm, PR, load, ov):
    """치트 사용 칸(OSO2-U03, 사용자 결정 U8): 칸을 켜야 설정 화면에 치트 버튼이 나오고, 끄면 켜 둔 치트가 모두 꺼진다."""
    print('[4b] 치트 사용 칸')
    ST, S = PR[O.SETTINGS], PR[CH.PRSNT]; btn = lambda: sum(1 for o in vm.overlays.values() if o[0] == 'create_game_button_overlay' and o[1] == '치트')  # noqa: E731
    world(vm); tx = load(ST); check(btn() == 0 and '치트 사용' in tx and not TO.overlaps(vm) and vm.overlays[ov(CH.USE_SLOT)][2] == 0, f'새 세계: 칸만 {btn()} {TO.overlaps(vm)}')
    vm.opened = []; vm.ops(ST[2], ov(CH.USE_SLOT), 1); check(vm.g('oso_cheat') == 1 and vm.opened == [O.SETTINGS], '칸을 켜면 화면을 다시 엶')
    load(ST); old = ov(CH.SET_SLOT); check(btn() == 1 and not TO.overlaps(vm) and vm.overlays[ov(CH.USE_SLOT)][2] == 1, f'켜면 버튼 하나 {btn()} {TO.overlaps(vm)}')
    [vm.s(v, 1) for v in CH.VARS_FILE]; vm.ops(ST[2], ov(CH.USE_SLOT), 0)
    check(vm.g('oso_cheat') == 0 and len(CH.VARS_FILE) == 8 and not any(vm.g(v) for v in CH.VARS_FILE), f'끄면 치트 8개가 모두 꺼짐 {[v for v in CH.VARS_FILE if vm.g(v)]}')
    load(ST); check(btn() == 0 and ov(CH.SET_SLOT) == -1, f'끄면 버튼이 없고 칸도 비움 {ov(CH.SET_SLOT)} (앞 번호 {old})')
    vm.opened = []; vm.ops(ST[2], ov(O.SE.SET_SLOT)); check(vm.opened == [O.SE.PRSNT], f'껐다 켠 뒤 설정 파일 버튼 {vm.opened}')
    hook = [ops for f, w, ops in pa.walk(out) if (f, w) == ('scripts', 'wse_savegame_loaded')][0]
    k = next(j for j, (c, a) in enumerate(hook) if c & 0xFFFFFFF == 1 and vm.N['script'][a[0] & 0xFFFFFF] == 'oso_cfg_load')
    for v in CH.VARS_FILE + [None]:
        world(vm); [vm.s(v, 1)] if v else None; vm.ops(hook[k:]); check(vm.g('oso_cheat') == (1 if v else 0) and (not v or vm.g(v) == 1), f'옛 세이브: {v or "치트 없음"} → 치트 사용 {vm.g("oso_cheat")}')
    for on_ in (0, 1):
        world(vm); vm.s('oso_cheat', on_); vm.closed = False; load(S); check(vm.closed == (not on_), f'치트 화면(치트 사용 {on_}) 닫힘 {vm.closed}')


def end_hook_tests(B0, args):
    """최종 검수 OSX-C05: 스크립트 끝에 끼우는 치트 훅(OSO 쪽 3곳)은 끝 연산이 기대한 표식일 때만 끼운다.
    지금 입력에서는 고치기 전과 같은 결과가 나오고, 대상 스크립트의 끝을 바꾼 가짜 입력에서는 멈춘다. OMCS 쪽 3곳은 test_omcs_preset.py."""
    print('[5] 끝에 끼우는 훅(OSX-C05)')
    B = copy.deepcopy(B0); CH.oso_hooks(B, *args)
    on = lambda v: ['try_begin', f'eq {v} 1']  # noqa: E731
    st = list(B0['oso_build_start']); k = st.index('assign oso_build_done :l4'); st[k + 1:k + 1] = [*on('oso_ch_build'), 'store_current_hours oso_build_done', 'end_try']
    m_ = f'display_message qstr_oso_fc_started {O.NOTE_NEWS}'; k = st.index(m_); st[k:k + 1] = ['try_begin', '!eq oso_ch_build 1', m_, 'end_try']      # R2-C01
    st[-1:-1] = [*on('oso_ch_build'), 'eq :l9 1', 'call_script oso_build_check', 'end_try']
    lim = [*on('oso_ch_limit'), f'assign reg0 {CH.LIMIT}', 'end_try']
    want = {'oso_build_start': st, 'oso_barracks_limit': B0['oso_barracks_limit'] + lim, 'oso_garrison_limit': B0['oso_garrison_limit'] + lim}
    for n, w in want.items():
        check(B[n] == w, f'OSX-C05: {n}의 훅 결과가 고치기 전과 다르다 {B[n][-8:]}')
    fakes = [(n, lambda x: x + ['assign reg0 1'], '끝에 연산이 더 붙음') for n in want]
    fakes += [('oso_build_start', lambda x: x[:-1] + ['assign reg0 :l8'], '결과 연산이 바뀜'), ('oso_barracks_limit', lambda x: x[:-1], '끝 연산이 빠짐'),
              ('oso_garrison_limit', lambda x: x[:-2] + ['assign reg0 1', 'end_try'], '정지 중 한도가 바뀜')]
    for n, f, why in fakes:
        B = copy.deepcopy(B0); B[n] = f(B[n])
        try:
            CH.oso_hooks(B, *args); stopped = False
        except O.PortError:
            stopped = True
        check(stopped, f'OSX-C05: {n}의 끝을 바꾼 가짜 입력({why})에서 멈추지 않는다')


def main():
    if TT.SRC is None:
        raise SystemExit('사용: py -I -X utf8 tools/wbmerge/test_oso_cheat.py <체인 출력의 base15>')
    src = os.path.abspath(TT.SRC)
    with open(O.DEF_CONFIG, encoding='utf-8') as f:
        cfg = json.load(f)
    tmp = tempfile.mkdtemp(prefix='oso_ch_test_')
    saved = []; orig = CH.oso_hooks

    def capture(B, *a):          # 훅을 끼우기 직전의 스크립트 본문을 받아 둔다(OSX-C05)
        saved.append((copy.deepcopy(B), a))
        return orig(B, *a)
    try:
        out = os.path.join(tmp, 'out')
        CH.oso_hooks = capture
        try:
            O.build(src, out, cfg, O.load_json(O.DEF_LAYOUT))
        finally:
            CH.oso_hooks = orig
        vm_tests(out)
        screen_tests(out)
        end_hook_tests(*saved[0])
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    TO.zone_sweep(check, 'test_oso_cheat')
    print('결과:', '통과' if not fails else f'실패 {len(fails)}건')
    sys.exit(1 if fails else 0)


if __name__ == '__main__':
    main()
