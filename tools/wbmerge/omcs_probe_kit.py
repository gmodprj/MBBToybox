"""OMCS 판정 도구(omcs_probe5~13) 공용: 문구 목록, 출력 폴더 준비, 야영 메뉴와 문구 쓰기. 정식 빌드에 넣지 않음."""
import os
import shutil

from wbfmt import load_names, read_lines, write_lines, block_tokens  # noqa: F401
from port_items import split_tail, KINDS
from pf_settings import txt
from pf_hooks import assemble

Q = []


def q(s):
    if s not in Q:
        Q.append(s)
    return f'qstr_omcsq_{Q.index(s)}'


class Out:
    """출력 폴더 하나: txt 복사, 이름표(amod), 연산 묶음(blk), 파일 고치기(edit)."""
    def __init__(self, src, out, N):
        self.out = out; self.amod = type('M', (), {})(); self.amod.kinds = dict(KINDS); self.amod.N = {k: list(v) for k, v in N.items()}
        self.amod.N['menu'] += ['menu_omcsq']; self.amod.N['qstr'] += [f'qstr_omcsq_{i}' for i in range(len(Q))]
        os.makedirs(out)
        for f in os.listdir(src):
            if f.endswith('.txt'):
                shutil.copyfile(os.path.join(src, f), os.path.join(out, f))

    def blk(self, L, w):
        return ' '.join(block_tokens(assemble(L, self.amod, w)))

    def edit(self, f, fn):
        L, n = split_tail(read_lines(os.path.join(self.out, f))); write_lines(os.path.join(self.out, f), fn(L) + [''] * max(n, 1))

    def strings(self, L):
        L[0] = L[0].replace(L[0].strip(), str(int(L[0]) + len(Q))); return L + [f'qstr_omcsq_{i} {txt(s)}' for i, s in enumerate(Q)]
