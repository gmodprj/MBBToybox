"""PCTF 전용 승급 사전 시험 메뉴를 추가한다.

승급 대상이 없는 병종의 스택에 경험치가 쌓이는지, 병력을 옮길 때 경험치와 부상이 어떻게 되는지 잰다.
PCTF가 적용된 입력 폴더의 txt를 출력 폴더로 복사한 뒤 menus.txt와 quick_strings.txt만 바꾼다.

실행: py -I -X utf8 tools/pctf/upgrade_probe.py <PCTF 적용 빌드 폴더> <출력 폴더>
"""
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, '..', 'wbmerge'))
from core_patch import local, reg  # noqa: E402
from proto_patch import block, load_opcodes, tagged, txt  # noqa: E402
from wbfmt import load_names, read_lines, write_lines  # noqa: E402

XP_AMOUNT = 20000
NEED = ('assign eq try_begin try_end try_for_range display_message str_store_troop_name party_add_members '
        'party_remove_members party_wound_members party_add_xp_to_stack party_count_members_of_type '
        'party_get_num_companion_stacks party_stack_get_troop_id party_stack_get_size party_stack_get_num_wounded '
        'party_stack_get_experience party_stack_get_num_upgradeable party_stack_set_num_upgradeable').split()


def patch(d):
    names = load_names(d)
    o = load_opcodes()
    missing = [n for n in NEED if n not in o]
    if missing:
        raise SystemExit(f'연산 번호 없음: {missing}')
    trp = {n: i for i, n in enumerate(names['trp'])}
    leaf, target, wired = (tagged('trp', trp[n]) for n in ('trp_pctf_reserve_22', 'trp_pctf_reserve_21', 'trp_pctf_t8_n01'))
    party = tagged('party', names['p'].index('p_main_party'))

    Q = read_lines(os.path.join(d, 'quick_strings.txt'))
    qbase = int(Q[0])
    if Q[-1] != '':
        raise SystemExit('quick_strings.txt 구조가 예상과 다르다.')
    Q = Q[:-1] + ['qstr_pctf_probe_show {!}' + txt('{s1}: 인원 {reg1}, 부상 {reg2}, 경험치 {reg3}, 승급 가능 {reg4}'), '']
    Q[0] = str(qbase + 1)
    show_q = tagged('qstr', qbase)

    L = local

    def op(name, *args):
        return (o[name], *args)

    def show(t):
        return [
            op('party_get_num_companion_stacks', L(0), party),
            op('try_for_range', L(1), 0, L(0)),
            op('party_stack_get_troop_id', L(2), party, L(1)),
            op('try_begin'), op('eq', L(2), t),
            op('party_stack_get_size', reg(1), party, L(1)),
            op('party_stack_get_num_wounded', reg(2), party, L(1)),
            op('party_stack_get_experience', reg(3), party, L(1)),
            op('party_stack_get_num_upgradeable', reg(4), party, L(1)),
            op('str_store_troop_name', 1, t),
            op('display_message', show_q),
            op('try_end'),
            op('try_end'),
        ]

    def add_xp(t, amount=XP_AMOUNT):
        return [
            op('party_get_num_companion_stacks', L(0), party),
            op('try_for_range', L(1), 0, L(0)),
            op('party_stack_get_troop_id', L(2), party, L(1)),
            op('try_begin'), op('eq', L(2), t),
            op('party_add_xp_to_stack', party, L(1), amount),
            op('try_end'),
            op('try_end'),
        ]

    def set_upgradeable_zero(t):
        return [
            op('party_get_num_companion_stacks', L(0), party),
            op('try_for_range', L(1), 0, L(0)),
            op('party_stack_get_troop_id', L(2), party, L(1)),
            op('try_begin'), op('eq', L(2), t),
            op('party_stack_set_num_upgradeable', party, L(1), 0),
            op('try_end'),
            op('try_end'),
        ]

    def clear(t):
        return [op('party_count_members_of_type', L(3), party, t), op('party_remove_members', party, t, L(3))]

    show_all = show(leaf) + show(target) + show(wired)
    options = [
        ('prep', '{!}승급 시험 1. 시험 병력 10명씩 추가',
         [op('party_add_members', party, leaf, 10), op('party_add_members', party, wired, 10)] + show_all),
        ('xp', '{!}승급 시험 2. 경험치 넣기', add_xp(leaf) + add_xp(wired) + show_all),
        ('show', '{!}승급 시험 3. 현재 값 표시(전투 후에도 사용)', show_all),
        ('move', '{!}승급 시험 4. 부상 2명 뒤 3명 이동',
         [op('party_wound_members', party, leaf, 2)] + show(leaf) +
         [op('party_remove_members', party, leaf, 3), op('party_add_members', party, target, 3)] + show_all),
        ('clear', '{!}승급 시험 5. 시험 병력 제거', clear(leaf) + clear(target) + clear(wired)),
        ('zero', '{!}승급 시험 6. T8 N01 승급 가능을 0으로', set_upgradeable_zero(wired) + show(wired)),
        ('small', '{!}승급 시험 7. T8 N01에 경험치 30 넣기', add_xp(wired, 30) + show(wired)),
    ]
    line = ''.join(f'mno_pctf_probe_{a} 0 {txt(b)} {block(c)} . ' for a, b, c in options)

    M = read_lines(os.path.join(d, 'menus.txt'))
    i = next(k for k, x in enumerate(M) if x.startswith('menu_pctf_main '))
    head = M[i].split()
    if head[-1] != '7' or 'mno_pctf_back' not in M[i + 1]:
        raise SystemExit('menu_pctf_main 구조가 예상과 다르다.')
    M[i] = M[i][:M[i].rfind(head[-1])] + str(7 + len(options))
    pos = M[i + 1].index('mno_pctf_back')
    M[i + 1] = M[i + 1][:pos] + line + M[i + 1][pos:]

    write_lines(os.path.join(d, 'quick_strings.txt'), Q)
    write_lines(os.path.join(d, 'menus.txt'), M)
    print(f'완료: 메뉴 옵션 7->{7 + len(options)}, 빠른 문자열 {qbase}->{qbase + 1}, '
          f'대상 없음 {leaf & 0xFFFFFF}, 이동 대상 {target & 0xFFFFFF}, 대상 있음 {wired & 0xFFFFFF}')


def main():
    if len(sys.argv) != 3:
        raise SystemExit(__doc__)
    src, out = map(os.path.abspath, sys.argv[1:])
    if os.sep + 'modules' + os.sep in out.lower() + os.sep:
        raise SystemExit('출력 폴더는 Modules 밖이어야 한다.')
    if os.path.exists(out):
        raise SystemExit(f'출력 폴더가 이미 있다: {out}')
    os.makedirs(out)
    for f in os.listdir(src):
        if f.endswith('.txt'):
            shutil.copy2(os.path.join(src, f), os.path.join(out, f))
    patch(out)


if __name__ == '__main__':
    main()
