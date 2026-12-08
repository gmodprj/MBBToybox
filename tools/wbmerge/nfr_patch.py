"""중립 국가 지위·모집(NFR) 생성기(빌드 23단계, docs/nfr/). 22단계(병사 AI) 뒤 모듈의 txt에 붙인다.

사용: py -I -X utf8 nfr_patch.py <입력 모듈> <출력 폴더>

- 국가가 된 중립 세력(DFES)의 영웅은 상위·최상위·특수 틀(50/35/15), 가신은 10%로 정예 틀을 보충받는다(원본 cf_reinforce_party 분기).
- 플레이어는 그 나라 지위 점수(퀘스트·전투·선물·기부)로 지위 1~7을 얻고, 지위가 여는 등급까지 주간 한도 안에서 모집한다.
- 목록 끝에만 더한다: 병종 1(보관), 부대 틀 52, 변수(base 3200까지 채움 칸 nfr_gap_* 뒤), 스크립트, 빠른 문자열, 화면, 메뉴, 대화, 대화 상태.
  단순 트리거는 더하지 않는다.
설계는 docs/nfr/NFR_01_DESIGN.md, 계획은 docs/nfr/NFR_PLAN.md."""
import argparse
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from wbfmt import read_lines, write_lines, load_names  # noqa: E402
from port_items import split_tail, PortError, KINDS  # noqa: E402
from pf_settings import txt  # noqa: E402
import nfr_data as NF  # noqa: E402

S = NF.S
CHANGED = ['troops.txt', 'party_templates.txt', 'variables.txt']


def check_input(src, out, N):
    so, oo = os.path.normcase(os.path.abspath(src)), os.path.normcase(os.path.abspath(out))
    if oo == so or oo.startswith(so + os.sep) or os.sep + 'modules' + os.sep in oo + os.sep:
        raise PortError(f'출력 폴더가 입력 안이거나 게임 Modules 아래다: {out}')
    if S in N['trp']:
        raise PortError('이미 NFR이 적용된 입력이다')
    if 'sai_lock_cm' not in N['var'] or 'dpl_gift' not in N['script'] or len(N['var']) > NF.BASE:
        raise PortError(f'22단계 출력이 아니다(변수 {len(N["var"])})')
    err = NF.check(N['trp'], read_lines(os.path.join(src, 'troops.txt')))
    if err:
        raise PortError(f'등급표: {err[:5]}')
    missing = [p for k in NF.KEYS for p in [f'pt_dfes_{k}_a'] if p not in N['pt']]
    if missing:
        raise PortError(f'DFES 증원 틀이 없다: {missing}')


def build(src, out):
    N = load_names(src)
    check_input(src, out, N)
    os.makedirs(out, exist_ok=True)
    for f in os.listdir(src):
        if f.endswith('.txt'):
            shutil.copyfile(os.path.join(src, f), os.path.join(out, f))
    path = lambda f: os.path.join(out, f)  # noqa: E731
    ti = {n: i for i, n in enumerate(N['trp'])}

    def edit(f, fn):
        L, n = split_tail(read_lines(path(f)))
        L = fn(L)
        write_lines(path(f), L + [''] * max(n, 1))

    # ---- 병종: 끝에 보관 병종(외교 보관 병종 기록을 복사해 이름만 바꾼다)
    def troops(L):
        if int(L[1]) != len(N['trp']):
            raise PortError('troops.txt 개수')
        s = next(i for i, x in enumerate(L) if x.split()[:1] == ['trp_dpl_store'])
        h = L[s].split()
        h[0], h[1], h[2] = S, 'NFR_store', 'NFR_store'
        L[1] = L[1].replace(L[1].strip(), str(len(N['trp']) + 1))
        return L + ['', ' '.join(h), *L[s + 1:s + 6]]

    # ---- 부대 틀 52개: 머리는 DFES 증원 틀 a의 것, 병력은 등급표
    def templates(L):
        if int(L[1]) != len(N['pt']):
            raise PortError('party_templates.txt 개수')
        at = {x.split()[0]: i for i, x in enumerate(L) if x.startswith('pt_')}
        add = []
        for k, key in enumerate(NF.KEYS):
            head = L[at[f'pt_dfes_{key}_a']].split()[2:6]
            for kind, pid in zip(NF.PT_KIND, NF.PT[k]):
                tr = NF.template_troops(k, kind)
                lo, hi = NF.stack_size(kind, len(tr))
                st = [f'{ti[t]} {lo} {hi} 0' for t in tr] + ['-1'] * (6 - len(tr))
                add.append(' '.join([pid, txt(f'{{!}}nfr_{key}_{kind}'), *head, *st]) + ' ')
        L[1] = L[1].replace(L[1].strip(), str(len(N['pt']) + len(add)))
        return L + add

    pads = [f'nfr_gap_{i}' for i in range(NF.BASE - len(N['var']))]
    edit('troops.txt', troops)
    edit('party_templates.txt', templates)
    edit('variables.txt', lambda L: L + pads + NF.VARS)
    return dict(troops=1, templates=len(NF.PTS_ALL), pads=len(pads))


def main():
    a = argparse.ArgumentParser()
    a.add_argument('src')
    a.add_argument('out')
    a.add_argument('--update-layout', action='store_true', help='(build_complete.ps1 호환, 하는 일 없음)')
    o = a.parse_args()
    try:
        r = build(o.src, o.out)
    except PortError as e:
        print('중단:', e)
        sys.exit(1)
    print(f'  NFR: 보관 병종 {r["troops"]}, 부대 틀 {r["templates"]}, 채움 변수 {r["pads"]}')


if __name__ == '__main__':
    main()
