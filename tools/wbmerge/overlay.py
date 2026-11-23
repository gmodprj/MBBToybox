"""깨끗한 빌드와 완성 모듈의 차이를 오버레이로 저장하고 다시 적용한다.

사용:
  py -I -X utf8 overlay.py capture <깨끗한 빌드> <완성 모듈> <오버레이 폴더>
  py -I -X utf8 overlay.py apply   <대상 모듈> <오버레이 폴더>
  py -I -X utf8 overlay.py compare <모듈 A> <모듈 B>

- 오버레이에는 바뀐 파일과 추가된 파일 전체가 들어간다. 모드 원본을 포함하므로 개인용이며 git에 넣지 않는다.
- apply는 대상의 각 파일이 캡처 때의 기준 해시와 같을 때만 진행한다. 하나라도 다르면 아무것도 바꾸지 않고 중단한다.
- 기준 빌드에 있고 완성 모듈에 없는 파일이 있으면 capture를 중단한다.
"""
import hashlib
import json
import os
import shutil
import sys

MANIFEST = 'overlay_manifest.json'
FILES = 'files'


def sha(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()


def tree(root):
    out = {}
    for d, _, names in os.walk(root):
        for n in names:
            p = os.path.join(d, n); out[os.path.relpath(p, root).replace('\\', '/')] = p
    return out


def differs(a, b):
    return os.path.getsize(a) != os.path.getsize(b) or sha(a) != sha(b)


def compare(a, b):
    A, B = tree(a), tree(b)
    changed = sorted(k for k in set(A) & set(B) if differs(A[k], B[k]))
    return changed, sorted(set(B) - set(A)), sorted(set(A) - set(B))


def capture(clean, final, out):
    changed, added, removed = compare(clean, final)
    if removed:
        raise SystemExit(f'완성 모듈에서 사라진 파일 {len(removed)}개: {removed[:10]}')
    if os.path.exists(out):
        shutil.rmtree(out)
    C, F = tree(clean), tree(final); man = dict(changed={}, added={})
    for k in changed + added:
        q = os.path.join(out, FILES, *k.split('/')); os.makedirs(os.path.dirname(q), exist_ok=True); shutil.copyfile(F[k], q)
        t = sha(q)
        if t != sha(F[k]):
            raise SystemExit(f'복사 불일치: {k}')
        if k in C:
            man['changed'][k] = dict(base=sha(C[k]), target=t)
        else:
            man['added'][k] = dict(target=t)
    json.dump(man, open(os.path.join(out, MANIFEST), 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
    print(f'캡처: 변경 {len(changed)}, 추가 {len(added)}, 제거 0')
    return man


def apply(dst, ov):
    man = json.load(open(os.path.join(ov, MANIFEST), encoding='utf-8')); bad = []
    for k, v in man['changed'].items():
        p = os.path.join(dst, *k.split('/'))
        if not os.path.exists(p) or sha(p) != v['base']:
            bad.append(k)
    for k in man['added']:
        if os.path.exists(os.path.join(dst, *k.split('/'))):
            bad.append(k)
    for k, v in {**man['changed'], **man['added']}.items():
        q = os.path.join(ov, FILES, *k.split('/'))
        if not os.path.exists(q) or sha(q) != v['target']:
            bad.append('오버레이 손상: ' + k)
    if bad:
        raise SystemExit(f'오버레이 기준 불일치 {len(bad)}개, 변경하지 않음: {bad[:10]}')
    for k, v in {**man['changed'], **man['added']}.items():
        p = os.path.join(dst, *k.split('/')); os.makedirs(os.path.dirname(p), exist_ok=True)
        shutil.copyfile(os.path.join(ov, FILES, *k.split('/')), p)
        if sha(p) != v['target']:
            raise SystemExit(f'적용 불일치: {k}')
    print(f'오버레이 적용: 변경 {len(man["changed"])}, 추가 {len(man["added"])}')


def main():
    a = sys.argv[1:]
    if len(a) == 4 and a[0] == 'capture':
        capture(a[1], a[2], a[3])
    elif len(a) == 3 and a[0] == 'apply':
        apply(a[1], a[2])
    elif len(a) == 3 and a[0] == 'compare':
        c, x, r = compare(a[1], a[2]); print(f'변경 {len(c)}, B에만 {len(x)}, A에만 {len(r)}')
        print('변경 목록', c[:60]); print('A에만', r[:20])
        sys.exit(1 if c or x or r else 0)
    else:
        raise SystemExit(__doc__)


if __name__ == '__main__':
    main()
