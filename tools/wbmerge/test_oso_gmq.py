"""OSO_21 기사단 관계와 기사단장 퀘스트 치트 시험(oso_gmq.py). 16단계 생성 결과를 test_oso.py의 해석기로 실행한다.

실행: py -I -X utf8 tools/wbmerge/test_oso_gmq.py <15단계 출력(체인 출력의 base15)>

1. 관계: 세 세력(플레이어·지지자·개인 기사단)에 같은 값, -100~100.
2. 계급 점수·계급: 0 아래로 내려가지 않음, 계급 0~6, 기사단장(7)은 바꾸지 않음.
3. 소속: 퀘스트가 없을 때(단계 0)만 바꿈, 가입하면 계급 최소 1.
4. 퀘스트 단계 0 -> 6: 단계마다 원본 결과(시작 거점, 요새 위치, 요새 보이기, 점령, 기사단장 추대)와 맡긴 기사단.
5. 되돌리기(1~4단계만), 재건 끝내기(6단계).
6. 두 기사단 동시 진행: 퀘스트가 하나라 소속을 바꿀 수 없고, 요새·계급 7은 처음 기사단에만.
7. 화면: 문구·겹침·폭, 줄 고르기, 쪽 넘김, 관계 버튼, 확인 패널(가입·다음 단계), 치트 화면 버튼.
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
import test_oso_orders as TT  # noqa: E402
import oso_patch as O  # noqa: E402
import oso_cheat as CH  # noqa: E402
import oso_gmq as GQ  # noqa: E402
import phase0_audit as pa  # noqa: E402

fails = TT.fails
check = TT.check
STUB_Q = {'start_quest', 'succeed_quest', 'end_quest', 'change_troop_renown', 'change_player_honor', 'change_player_relation_with_faction'}


class VMQ(TT.VMX):
    def reset(self):
        super().reset(); self.notes = []; self.pflags = {}; self.sounds = []; self.qcalls = []

    def run(self, name, *args):
        if name in STUB_Q:
            self.qcalls.append((name, *args))
            if name == 'start_quest':
                self.qslots[(args[0], 6)] = args[1]      # 원본 start_quest가 슬롯 6에 맡긴 사람을 넣는다
            return
        super().run(name, *args)

    def text(self, q):
        # 세력 이름: 해석기는 id를 쓴다. 가장 긴 기사단 한글 이름(10자, 예: 광휘의 십자가 기사단)으로 본다
        return re.sub(r'fac_\w+', '가나다 라마바 사아자', super().text(q).replace('{!}', ''))

    def extra(self, n, a, v, loc):
        if n == 'quest_get_slot':
            self.put(a[0], self.qslots.get((self.ix(v(1)), v(2)), 0), loc); return True
        if n == 'quest_set_slot':
            self.qslots[(self.ix(v(0)), v(1))] = v(2); return True
        if n == 'set_relation':
            x, y = self.ix(v(0)), self.ix(v(1)); self.relation[(x, y)] = v(2); self.relation[(y, x)] = v(2); return True
        if n == 'add_quest_note_from_sreg':
            self.notes.append(self.strs.get(v(2), '')); return True
        if n == 'party_set_flags':
            self.pflags[(self.ix(v(0)), v(1))] = v(2); return True
        if n == 'play_sound':
            self.sounds.append(self.ix(v(0))); return True
        if n in ('setup_quest_text', 'add_xp_to_troop', 'val_or'):
            return True
        return super().extra(n, a, v, loc)


def world(vm, member=0, stage=0):
    """시작 상태: 소속 기사(0이면 없음), 퀘스트 단계, p_town_3에 드래곤 지부, p_castle_2에 사자 지부, 요새 자리 6곳."""
    T = vm.trp; P = vm.N['p']; vm.reset()
    vm.tslots[(T['trp_player'], O.SLOT_ORDER)] = T[member] if member else 0
    q = vm.N['qst'].index(O.GM_QUEST); vm.qslots[(q, 11)] = stage
    vm.parties[P.index('p_town_3')] = {'slots': {289: T['trp_dragon_knight']}}
    vm.parties[P.index('p_castle_2')] = {'slots': {289: T['trp_lion_knight']}}
    vm.parties[P.index(O.SH)] = {'slots': {}, 'pris': {}, 'pt': -1}
    vm.pos[P.index('p_town_3')] = 100; vm.pos[P.index('p_castle_2')] = 900; vm.pos[P.index('p_town_1')] = 500
    for i in range(6):
        vm.pos[P.index('p_stronghold_pos1') + i] = 140 + 150 * i      # 시작 거점(100)에서 가장 가까운 자리 = pos1(140)
    vm.pos[P.index(O.SH)] = 5000
    return T, P, q


def fac(vm, knight):
    return vm.fac_of[vm.trp[knight]]


def rel(vm, f):
    F = vm.N['fac']
    return [vm.relation.get((f, F.index(x))) for x in ('fac_player_faction', 'fac_player_supporters_faction', 'fac_player_knights')]


def vm_tests(out):
    vm = VMQ(out); F = vm.N['fac']
    df, lf = None, None
    print('[1] 관계')
    T, P, q = world(vm); df = fac(vm, 'trp_dragon_knight'); lf = fac(vm, 'trp_lion_knight')
    vm.run('oso_gq_rel', df, 10); check(rel(vm, df) == [10, 10, 10] and vm.regs[0] == 1, f'관계 +10 {rel(vm, df)}')
    vm.run('oso_gq_rel', df, -1); check(rel(vm, df) == [9, 9, 9], '관계 -1')
    vm.relation[(df, F.index('fac_player_supporters_faction'))] = 95; vm.run('oso_gq_rel', df, 10); check(rel(vm, df) == [100] * 3, '상한 100')
    vm.relation[(df, F.index('fac_player_supporters_faction'))] = -95; vm.run('oso_gq_rel', df, -10); check(rel(vm, df) == [-100] * 3, '하한 -100')
    check(any('관계 -95 -> -100' in m for m in vm.msgs), f'알림 {vm.msgs[-1:]}')
    check(not any(c[0] == 'change_player_relation_with_faction' for c in vm.qcalls), '원본 스크립트(배율)를 거치지 않음')

    print('[2] 계급 점수와 계급')
    world(vm); vm.run('oso_gq_pts', df, 50); check(vm.fslots.get((df, 71)) == 50, '점수 +50')
    vm.run('oso_gq_pts', df, -50); vm.run('oso_gq_pts', df, -50); check(vm.fslots.get((df, 71)) == 0, '점수 0 아래로 안 감')
    vm.fslots[(df, 72)] = 5; vm.run('oso_gq_rank', df, 1); vm.run('oso_gq_rank', df, 1); check(vm.fslots[(df, 72)] == 6, f'계급 상한 6 {vm.fslots[(df, 72)]}')
    vm.fslots[(df, 72)] = 0; vm.run('oso_gq_rank', df, -1); check(vm.fslots[(df, 72)] == 0, '계급 하한 0')
    vm.fslots[(df, 72)] = 7; vm.run('oso_gq_rank', df, -1); check(vm.fslots[(df, 72)] == 7 and vm.regs[0] == 0 and '기사단장의 계급은 바꿀 수 없습니다' in vm.msgs, '기사단장 계급 그대로')

    print('[3] 소속')
    T, P, q = world(vm); dk, lk = T['trp_dragon_knight'], T['trp_lion_knight']
    vm.run('oso_gq_join', dk); check(vm.tslots[(T['trp_player'], 162)] == dk and vm.fslots.get((df, 72)) == 1, '가입 = 소속, 계급 1')
    vm.fslots[(df, 72)] = 4; vm.run('oso_gq_join', dk); check(vm.fslots[(df, 72)] == 4, '높은 계급은 그대로')
    vm.qslots[(q, 11)] = 2; vm.run('oso_gq_join', lk); check(vm.tslots[(T['trp_player'], 162)] == dk and vm.regs[0] == 0, '진행 중 소속 바꾸기 거부')
    vm.run('oso_gq_leave'); check(vm.tslots[(T['trp_player'], 162)] == dk, '진행 중 탈퇴 거부')
    vm.qslots[(q, 11)] = 6; vm.run('oso_gq_leave'); check(vm.tslots[(T['trp_player'], 162)] == dk, '기사단장은 탈퇴 거부')
    vm.qslots[(q, 11)] = 0; vm.run('oso_gq_leave'); check(vm.tslots[(T['trp_player'], 162)] == 0, '단계 0이면 탈퇴')

    print('[4] 퀘스트 단계')
    T, P, q = world(vm); vm.run('oso_gq_step'); check(vm.qslots[(q, 11)] == 0 and vm.regs[0] == 0 and '소속 기사단이 없어 진행할 수 없습니다' in vm.msgs, '소속 없으면 시작 못 함')
    T, P, q = world(vm, member='trp_dragon_knight'); dk = T['trp_dragon_knight']; sh = P.index(O.SH)
    vm.run('oso_gq_step')
    check((vm.qslots[(q, 11)], vm.qslots[(q, 12)], vm.qslots.get((q, 6))) == (1, P.index('p_town_3'), dk), f'0 -> 1 {vm.qslots}')
    check((vm.fslots.get((df, 72)), vm.fslots.get((df, 71))) == (6, 300), '시작 조건(계급 6, 점수 300)을 맞춤')
    check(('start_quest', q, dk) in vm.qcalls and vm.regs[0] == 1 and any('1단계' in m for m in vm.msgs), f'퀘스트 시작 {vm.qcalls}')
    vm.run('oso_gq_step'); check(vm.qslots[(q, 11)] == 2 and len(vm.notes) == 1, '1 -> 2')
    vm.run('oso_gq_step'); check(vm.qslots[(q, 11)] == 3 and vm.pos[sh] == 140, f'2 -> 3 요새 위치 {vm.pos[sh]}')
    check(vm.qslots[(q, 1)] == P.index('p_town_3'), f'요새 근처 거점 {vm.qslots.get((q, 1))}')
    vm.run('oso_gq_step'); check(vm.qslots[(q, 11)] == 4 and vm.pflags.get((sh, 256)) == 0, '3 -> 4 요새 보이기')
    vm.run('oso_gq_step')
    check(vm.qslots[(q, 11)] == 5 and vm.party_fac.get(sh) == df and vm.members.get(sh) == {dk: 10, T['trp_dragon_drake']: 20}, f'4 -> 5 점령 {vm.members.get(sh)}')
    check(vm.fslots.get((df, 49)) == T['trp_dragon_drake'] and vm.pflags.get((sh, 16384)) == 1, '점령: 하사관 슬롯·요새 표시')
    vm.run('oso_gq_step')
    check(vm.qslots[(q, 11)] == 6 and vm.fslots.get((df, 72)) == 7 and vm.g(O.REBUILD_VAR) == 60, f'5 -> 6 기사단장 {vm.fslots.get((df, 72))}')
    check(vm.members.get(sh) == {dk: 50, T['trp_dragon_drake']: 80, T['trp_mercenary_armcrossbow']: 100, T['trp_mercenary_swordsman']: 100}, f'추대 주둔군 {vm.members.get(sh)}')
    want = [('succeed_quest', q), ('end_quest', q), ('change_player_relation_with_faction', df, 12), ('change_troop_renown', T['trp_player'], 100), ('change_player_honor', 7)]
    check(all(w in vm.qcalls for w in want), f'추대 보상 {vm.qcalls}')
    n = len(vm.msgs); vm.run('oso_gq_step'); check(vm.qslots[(q, 11)] == 6 and vm.regs[0] == 0 and len(vm.msgs) == n, '6단계에서 더 나가지 않음')
    T, P, q = world(vm, member='trp_dragon_knight', stage=4); vm.tslots[(T['trp_player'], 162)] = 0; vm.run('oso_gq_step')
    check(vm.qslots[(q, 11)] == 4 and vm.regs[0] == 0, '4단계에서 소속이 없으면 점령 못 함')
    T, P, q = world(vm, member='trp_player_knight'); vm.run('oso_gq_step'); check(vm.qslots[(q, 11)] == 0, '개인 기사단은 퀘스트 없음')
    # 최종 검수 OSX-C09: 2·3단계 분기가 단계(:l0)·소속(:l1)을 거점 값으로 덮어쓰지 않는다.
    # 거점 번호가 새 단계 값과 같은 가짜 상태에서도 단계가 한 번만 나아가고 결과(reg0 1, 단계 알림)가 맞다
    nomem = '소속 기사단이 없어 진행할 수 없습니다'
    T, P, q = world(vm, member='trp_dragon_knight', stage=2); vm.qslots[(q, 12)] = 3; vm.pos[3] = 100; vm.msgs = []; vm.run('oso_gq_step')
    check(vm.qslots[(q, 11)] == 3 and vm.regs[0] == 1 and any('3단계' in m for m in vm.msgs) and nomem not in vm.msgs,
          f'OSX-C09: 시작 거점 번호가 3일 때 2 -> 3 결과가 틀림(단계 {vm.qslots[(q, 11)]}, reg0 {vm.regs[0]}, 알림 {vm.msgs})')
    T, P, q = world(vm, member='trp_dragon_knight', stage=3); vm.qslots[(q, 1)] = 4; vm.msgs = []; vm.run('oso_gq_step')
    check(vm.qslots[(q, 11)] == 4 and vm.regs[0] == 1 and any('4단계' in m for m in vm.msgs) and nomem not in vm.msgs,
          f'OSX-C09: 요새 근처 거점 번호가 4일 때 3 -> 4 결과가 틀림(단계 {vm.qslots[(q, 11)]}, reg0 {vm.regs[0]}, 알림 {vm.msgs})')

    print('[5] 되돌리기, 재건')
    for st in (1, 2, 3, 4):
        T, P, q = world(vm, member='trp_dragon_knight', stage=st); vm.run('oso_gq_reset')
        check(vm.qslots[(q, 11)] == 0 and ('end_quest', q) in vm.qcalls and vm.regs[0] == 1, f'{st}단계 되돌리기')
        check((vm.pflags.get((P.index(O.SH), 256)) == 1) == (st == 4), f'{st}단계: 요새 숨기기')
    for st in (5, 6):
        T, P, q = world(vm, member='trp_dragon_knight', stage=st); vm.run('oso_gq_reset'); check(vm.qslots[(q, 11)] == st and vm.regs[0] == 0, f'{st}단계 되돌리기 거부')
    T, P, q = world(vm, member='trp_dragon_knight', stage=6); vm.s(O.REBUILD_VAR, 60); vm.run('oso_gq_rebuild'); sh = P.index(O.SH)
    check(vm.g(O.REBUILD_VAR) == 0 and vm.parties[sh]['slots'].get(10) == vm.N['scn'].index('scn_order_stronghold_exterior') if 'scn' in vm.N else vm.g(O.REBUILD_VAR) == 0, '재건 끝')
    check(vm.parties[sh]['slots'].get(11) is not None and vm.regs[0] == 1, '재건: 안 장면')
    vm.run('oso_gq_rebuild'); check(vm.regs[0] == 0, '이미 끝났으면 그대로')
    T, P, q = world(vm, member='trp_dragon_knight', stage=5); vm.s(O.REBUILD_VAR, 60); vm.run('oso_gq_rebuild'); check(vm.g(O.REBUILD_VAR) == 60, '6단계 전에는 재건 안 끝냄')

    print('[6] 두 기사단 동시 진행')
    T, P, q = world(vm, member='trp_dragon_knight'); dk, lk = T['trp_dragon_knight'], T['trp_lion_knight']
    for f in (df, lf):
        vm.fslots[(f, 72)] = 6; vm.fslots[(f, 71)] = 300
    vm.run('oso_gq_step'); vm.run('oso_gq_join', lk)
    check(vm.tslots[(T['trp_player'], 162)] == dk and vm.qslots.get((q, 6)) == dk, '퀘스트 중 다른 기사단으로 못 바꿈')
    for _ in range(5):
        vm.run('oso_gq_step')
    sh = P.index(O.SH)
    check(vm.party_fac.get(sh) == df and vm.fslots[(df, 72)] == 7 and vm.fslots[(lf, 72)] == 6, f'요새·기사단장은 처음 기사단만 {vm.party_fac.get(sh)}')
    vm.run('oso_gq_join', lk); check(vm.tslots[(T['trp_player'], 162)] == dk, '기사단장이 된 뒤에도 소속 고정')
    vm.run('oso_gq_reset'); check(vm.qslots[(q, 11)] == 6, '끝난 퀘스트는 다시 시작 못 함(두 번째 기사단장 없음)')


def screen_tests(out):
    print('[7] 화면')
    vm = VMQ(out)
    PR = {}
    for f, w, ops in pa.walk(out):
        if f == 'presentations':
            PR.setdefault(w, []).append(ops)
    S = PR[GQ.PRSNT]
    S3 = vm.trp[GQ.S3]

    def load(ops):
        vm.overlays.clear(); vm.ovpos.clear(); vm.ovsize.clear(); vm.ovflag.clear(); vm.next_ov = 0; vm.fpm = 1000; vm.ops(ops[0])
        return [o[1] for o in vm.overlays.values() if o[1]]
    ov = lambda k: vm.tslots[(S3, k)]  # noqa: E731
    T, P, q = world(vm, member='trp_dragon_knight', stage=0)
    df = fac(vm, 'trp_dragon_knight'); vm.fslots[(df, 72)] = 3; vm.fslots[(df, 71)] = 80
    tx = load(S)
    for w in ('기사단 관계와 퀘스트', '1/2쪽', '다음', '소속 기사단', '관계 0', '+10', '-1', '계급 점수 80 (다음까지 20)', '지부 거점 1곳',
              '소속 해제', '0/6단계: 퀘스트 없음', '맡긴 기사단: 없음', '다음 단계로', '뒤로', '관계가 0보다 낮으면 소속 기사단이 제명함'):
        check(w in tx, f'문구 없음: {w}')
    check(sum(1 for t in tx if t.startswith('관계 ') and '급' in t) == GQ.PER_PAGE, f'목록 줄 수 {[t for t in tx if "계급" in t]}')
    vm.tslots[(S3, GQ.SEL)] = 1; load(S)       # 소속(드래곤)이 고른 줄이 아니면 초록
    mine = [k for k, o in vm.overlays.items() if o[1] == '* 가나다 라마바 사아자' and vm.ovcol.get(k) == O.GREEN]
    check(len(mine) == 1, f'소속 기사단 줄은 초록 {len(mine)}')
    vm.tslots[(S3, GQ.SEL)] = 0; tx = load(S)
    check('처음으로' not in tx and '재건 끝내기' not in tx, '단계 0: 되돌리기·재건 버튼 없음')
    check(not TO.overlaps(vm), f'겹침 {TO.overlaps(vm)}'); check(all(TO.text_width(t) < 880 for t in tx), f'폭 {[t for t in tx if TO.text_width(t) >= 880]}')
    # 줄 고르기·쪽 넘김
    vm.ops(S[2], ov(10 + 1)); check(vm.tslots[(S3, GQ.SEL)] == 1 and vm.opened[-1] == GQ.PRSNT, '줄 고르기')
    load(S); vm.ops(S[2], ov(2)); check(vm.tslots[(S3, GQ.PAGE)] == 1, '다음 쪽')
    check(vm.tslots[(S3, GQ.SEL)] == GQ.PER_PAGE, 'C03 다음 쪽 첫 행을 대상으로 표시')
    tx = load(S); check('2/2쪽' in tx and sum(1 for t in tx if t.startswith('관계 ') and '급' in t) == GQ.N_ORD - GQ.PER_PAGE, '2쪽 줄 수')
    check('다음' not in tx and '이전' in tx, '마지막 쪽 버튼')
    vm.ops(S[2], ov(10)); check(vm.tslots[(S3, GQ.SEL)] == 10, '2쪽 첫 줄 = 11번째 기사단')
    load(S); vm.ops(S[2], ov(1))
    check(vm.tslots[(S3, GQ.SEL)] == vm.tslots[(S3, GQ.PAGE)] == 0, 'C03 이전 쪽 첫 행으로 복귀')
    # 관계 버튼(고른 기사단)
    vm.tslots[(S3, GQ.SEL)] = 0; vm.tslots[(S3, GQ.PAGE)] = 0; load(S); vm.ops(S[2], ov(23)); check(rel(vm, df)[1] == 10, '관계 +10 버튼')
    load(S); vm.ops(S[2], ov(26)); check(vm.fslots[(df, 71)] == 30, '점수 -50 버튼')
    # 다른 기사단 고르고 가입 → 확인 패널 → 확인(단계 0이지만 소속이 있으니 바꾸기)
    vm.tslots[(S3, GQ.SEL)] = 1; tx = load(S); check('소속으로 정하기' in tx and '소속 아님' in tx, '다른 기사단: 가입 버튼')
    vm.ops(S[2], ov(28)); check(vm.tslots[(S3, GQ.CONFIRM)] == GQ.CF_JOIN, '가입 확인 대기')
    tx = load(S); check(any('소속 기사단으로 정합니다' in t for t in tx) and not TO.overlaps(vm), f'가입 확인 패널 {TO.overlaps(vm)}')
    vm.ops(S[2], ov(O.CONFIRM_SLOTS[0])); check(vm.tslots[(T['trp_player'], 162)] == T['trp_lion_knight'] and vm.tslots[(S3, GQ.CONFIRM)] == 0, '가입 실행')
    # 다음 단계 → 확인 → 1단계, 그 뒤 버튼
    vm.tslots[(S3, GQ.SEL)] = 1; load(S); vm.ops(S[2], ov(30)); tx = load(S)
    check(any('1단계로 진행합니다: 회관에서 기사와 이야기' in t for t in tx), f'단계 확인 패널 {[t for t in tx if "진행" in t]}')
    vm.ops(S[2], ov(O.CONFIRM_SLOTS[0])); tx = load(S)
    check('1/6단계: 회관에서 기사와 이야기' in tx and '처음으로' in tx and '퀘스트 진행 중: 소속 변경 불가' in tx and any(t.startswith('맡긴 기사단: ') and '없음' not in t for t in tx), '1단계 화면')
    check(not TO.overlaps(vm), f'1단계 겹침 {TO.overlaps(vm)}')
    # 6단계 화면: 재건 버튼, 다음 단계 없음
    vm.qslots[(q, 11)] = 6; vm.s(O.REBUILD_VAR, 30); tx = load(S)
    check('재건 끝내기' in tx and '다음 단계로' not in tx and '처음으로' not in tx and '요새 재건 30일 남음' in tx, '6단계 화면')
    # 소속 없는 0단계: 안내
    world(vm); tx = load(S); check('다음 단계는 소속 기사단이 있어야 함' in tx and '다음 단계로' not in tx, '소속 없을 때 안내')
    vm.opened = []; vm.ops(S[2], ov(33)); check(vm.opened == [O.CHEAT], f'돌아가기 → 치트 {vm.opened}')
    # 치트 화면 버튼
    C = PR[CH.PRSNT]; world(vm); tx = load(C); check('기사단 관계와 퀘스트' in tx and not TO.overlaps(vm), f'치트 화면 버튼 {TO.overlaps(vm)}')
    vm.tslots[(S3, GQ.CONFIRM)] = 2; vm.opened = []; vm.ops(C[2], vm.tslots[(vm.trp[O.STORE], O.UI_SLOT + GQ.OPEN_SLOT)])
    check(vm.opened == [GQ.PRSNT] and vm.tslots[(S3, GQ.CONFIRM)] == 0, f'치트 → 관계와 퀘스트 {vm.opened}')
    # 최종 검수 OSX-C10: 화면 문구는 s6~s8을 쓰지 않는다(OSO_10_UI_UX 2절). 표시 내용은 그대로:
    # 세력·거점 이름을 바꾸지 않은 글자로 보아 소속 기사단, 맡긴 기사단, 다음 단계, 두 거점이 서로 섞이지 않는지 확인한다
    bad = [k for k, v in GQ.TEXTS_GQ if re.search(r'\{s[678]\}', v)]
    check(not bad, f'OSX-C10: 문구가 s6~s8을 쓴다 {bad}')
    plain = TT.VMX.text; keep_text = VMQ.text

    def raw():
        VMQ.text = lambda self, q_: plain(self, q_).replace('{!}', '')
        try:
            return load(S)
        finally:
            VMQ.text = keep_text
    F = vm.N['fac']; dn, ln = F[df], F[fac(vm, 'trp_lion_knight')]
    T, P, q = world(vm, member='trp_dragon_knight', stage=0); vm.tslots[(S3, GQ.SEL)] = 0; tx = raw()
    for w in (f'현재 소속: {dn}', f'현재 소속(진행 대상): {dn}', '다음(1단계): 회관에서 기사와 이야기', '퀘스트 0/6단계: 퀘스트 없음', '0/6단계: 퀘스트 없음'):
        check(w in tx, f'OSX-C10: 0단계 화면에 없음: {w}')
    vm.tslots[(S3, GQ.SEL)] = 1; tx = raw(); check(f'진행 대상(소속): {dn} (선택과 다름)' in tx and f'현재 소속: {dn}' in tx, f'OSX-C10: 다른 기사단을 골랐을 때 {[t for t in tx if "소속" in t]}')
    vm.tslots[(S3, GQ.CONFIRM)] = GQ.CF_STEP; tx = raw()
    check(any(f'진행 기사단(현재 소속): {dn} (고른 기사단과 다름)' in t for t in tx) and any('1단계로 진행합니다: 회관에서 기사와 이야기' in t for t in tx), f'OSX-C10: 단계 확인 패널(다른 기사단) {tx}')
    vm.tslots[(S3, GQ.SEL)] = 0; tx = raw(); check(any(f'현재 소속 기사단: {dn}' in t for t in tx), f'OSX-C10: 단계 확인 패널(소속) {tx}')
    vm.tslots[(S3, GQ.CONFIRM)] = 0
    T, P, q = world(vm, member='trp_dragon_knight', stage=4); vm.qslots[(q, 6)] = T['trp_lion_knight']; vm.qslots[(q, 12)] = P.index('p_town_3'); vm.qslots[(q, 1)] = P.index('p_castle_2')
    vm.tslots[(S3, GQ.SEL)] = 0; tx = raw()
    for w in (f'현재 소속: {dn}', '퀘스트 4/6단계: 뱀 요새 공격', '4/6단계: 뱀 요새 공격', f'맡긴 기사단: {ln}', f'다음(5단계): {dn} 점령', '시작 거점 p_town_3, 요새 근처 p_castle_2'):
        check(w in tx, f'OSX-C10: 4단계 화면에 없음: {w} {[t for t in tx if "단계" in t or "거점" in t or "기사단" in t]}')
    vm.tslots[(S3, GQ.SEL)] = 1; tx = raw(); check(f'다음(5단계): {dn} 점령 (선택과 다름)' in tx, f'OSX-C10: 4단계에서 다른 기사단을 골랐을 때 {[t for t in tx if "다음" in t]}')
    T, P, q = world(vm, member='trp_dragon_knight', stage=2); vm.qslots[(q, 6)] = T['trp_dragon_knight']; vm.qslots[(q, 12)] = P.index('p_town_3'); vm.tslots[(S3, GQ.SEL)] = 0; tx = raw()
    for w in ('2/6단계: 술집 여행자에게 묻기', '다음(3단계): 기사에게 보고', '시작 거점 p_town_3', f'맡긴 기사단: {dn}'):
        check(w in tx, f'OSX-C10: 2단계 화면에 없음: {w} {[t for t in tx if "단계" in t or "거점" in t]}')


def main():
    if TT.SRC is None:
        raise SystemExit('사용: py -I -X utf8 tools/wbmerge/test_oso_gmq.py <체인 출력의 base15>')
    src = os.path.abspath(TT.SRC)
    with open(O.DEF_CONFIG, encoding='utf-8') as f:
        cfg = json.load(f)
    tmp = tempfile.mkdtemp(prefix='oso_gq_test_')
    try:
        out = os.path.join(tmp, 'out')
        O.build(src, out, cfg, O.load_json(O.DEF_LAYOUT))
        vm_tests(out)
        screen_tests(out)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    TO.zone_sweep(check, 'test_oso_gmq')
    print('결과:', '통과' if not fails else f'실패 {len(fails)}건')
    sys.exit(1 if fails else 0)


if __name__ == '__main__':
    main()
