"""단계 입력 폴더와 출력 폴더를 견줘 '그 단계가 바꾼 기존 줄'을 가려낸다(X 1항, 새 단계용).

사용: py -I -X utf8 stage_diff.py <체인 출력 폴더> <결과 폴더>
새 레코드는 목록 끝에 붙으므로, 파일 끝에 덧붙은 줄과 머리(개수) 줄을 빼고 남는 차이가 그 단계가 고친 기존 레코드다.
읽기만 한다. 결과는 <결과 폴더>/stage_<단계>.md 와 summary.json.
"""
import difflib
import hashlib
import json
import os
import re
import sys

STAGES = [('19_rtc', 'base18'), ('20_dpl', 'base19'), ('21_menu', 'base20'), ('22_sai', 'base21'), ('23_nfr', 'base22')]
EXT = ('.txt', '.csv', '.ini')
NAME = re.compile(r'^([A-Za-z_][A-Za-z0-9_:.\-]*)')
FAC = re.compile(r'^\d+ (fac_\S+)')


def files_under(d):
    out = {}
    for base, _, fs in os.walk(d):
        rel = os.path.relpath(base, d)
        top = rel.split(os.sep)[0]
        if top not in ('.', 'languages'):
            continue
        for f in fs:
            if f.endswith(EXT):
                out[os.path.normpath(os.path.join(rel, f)).replace('\\', '/')] = os.path.join(base, f)
    return out


def read(path):
    with open(path, 'rb') as fh:
        return fh.read().decode('utf-8', errors='replace').replace('\r\n', '\n').split('\n')


def label(lines, i):
    """i번째 줄이 속한 레코드의 이름을 위로 올라가며 찾는다(파일 종류에 맞춰)."""
    j = min(i, len(lines) - 1)
    head = lines[0] if lines else ''
    if head.startswith(('simple_triggers_file', 'triggersfile')):
        return f'#{i - 2}'                      # 이름이 없는 트리거는 번호로
    want = 'mst_' if any(x.startswith('mst_') for x in lines[:400]) else ('menu_' if head.startswith('menusfile') else None)
    while j >= 0:
        ln = lines[j]
        if want:
            if ln.startswith(want):
                return f'{ln.split()[0]}@{j + 1}'
        else:
            m = FAC.match(ln) or NAME.match(ln)
            if m and (FAC.match(ln) or not ln[0].isdigit()):
                return f'{m.group(1)}@{j + 1}'
        j -= 1
    return f'줄{i + 1}'


def short(s):
    return hashlib.sha1(s.encode('utf-8')).hexdigest()[:8]


def diff_file(a, b):
    """돌려주는 것: (덧붙은 줄 수, 머리 줄 변경 수, 기존 줄을 건드린 묶음 목록)."""
    sm = difflib.SequenceMatcher(None, a, b, autojunk=False)
    appended = head = 0
    hunks = []
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag == 'equal':
            continue
        if tag == 'insert' and i1 >= len(a) - 1 and all(x == '' for x in a[i1:]):
            appended += j2 - j1      # 파일 끝(마지막 빈 줄 앞)에 덧붙음
            continue
        if tag == 'replace' and i2 <= 2 and i2 - i1 == j2 - j1 and all(re.fullmatch(r'[\w .]*\d+\s*', x) for x in a[i1:i2] + b[j1:j2]):
            head += i2 - i1          # 머리의 개수 줄
            continue
        hunks.append({'tag': tag, 'a': [i1 + 1, i2], 'b': [j1 + 1, j2], 'label': label(a, i1) if i1 < len(a) else label(b, j1),
                      'a_hash': short('\n'.join(a[i1:i2])), 'b_hash': short('\n'.join(b[j1:j2])),
                      'a_len': sum(len(x) for x in a[i1:i2]), 'b_len': sum(len(x) for x in b[j1:j2])})
    return appended, head, hunks


def main(build, outdir):
    os.makedirs(outdir, exist_ok=True)
    summary = {}
    for stage, base in STAGES:
        fa, fb = files_under(os.path.join(build, base)), files_under(os.path.join(build, stage))
        rows, md = {}, [f'# {base} → {stage}', '']
        for rel in sorted(set(fa) | set(fb)):
            if rel == 'module.ini':
                continue
            if rel not in fb:
                continue                 # 단계 출력에는 바뀐 번역 파일만 있다
            if rel not in fa:
                rows[rel] = {'only': 'out'}
                md.append(f'- `{rel}`: 출력에만 있음')
                continue
            a, b = read(fa[rel]), read(fb[rel])
            if a == b:
                continue
            appended, head, hunks = diff_file(a, b)
            rows[rel] = {'appended': appended, 'head': head, 'hunks': hunks}
            md.append(f'## `{rel}`: 덧붙은 줄 {appended}, 머리 줄 {head}, 기존 줄을 건드린 묶음 {len(hunks)}')
            for h in hunks:
                md.append(f'- {h["tag"]} 입력 {h["a"][0]}~{h["a"][1]} → 출력 {h["b"][0]}~{h["b"][1]} `{h["label"]}` ({h["a_len"]}자 → {h["b_len"]}자)')
            md.append('')
        summary[stage] = rows
        with open(os.path.join(outdir, f'stage_{stage}.md'), 'w', encoding='utf-8', newline='\n') as fh:
            fh.write('\n'.join(md) + '\n')
        n = sum(len(r.get('hunks', [])) for r in rows.values())
        print(f'{stage}: 바뀐 파일 {len(rows)}, 기존 줄을 건드린 묶음 {n}')
    with open(os.path.join(outdir, 'summary.json'), 'w', encoding='utf-8', newline='\n') as fh:
        json.dump(summary, fh, ensure_ascii=False, indent=1)


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
