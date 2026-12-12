# 전체 빌드 산출물과 체인 출력의 txt·ini·languages 비교, build\txt가 빌드 전 사본과 같은지
import hashlib, os, sys
full, chain, txt, before = sys.argv[1:5]
def h(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()
def walk(d):
    out = {}
    for base, _, files in os.walk(d):
        rel = os.path.relpath(base, d).replace(os.sep, '/')
        if rel.split('/')[0] not in ('.', 'languages'): continue
        for f in files:
            if f.endswith(('.txt', '.ini', '.csv')):
                out[(rel + '/' + f).lstrip('./')] = os.path.join(base, f)
    return out
A, B = walk(full), walk(chain)
print('전체 빌드', len(A), '체인', len(B))
print('전체 빌드에만', sorted(set(A) - set(B))[:20])
print('체인에만', sorted(set(B) - set(A))[:20])
diff = sorted(k for k in set(A) & set(B) if h(A[k]) != h(B[k]))
print('내용이 다른 파일', len(diff), diff[:30])
T, U = walk(txt), walk(before)
print('build/txt', len(T), '빌드 전 사본', len(U), '다른 파일', sorted(k for k in set(T) | set(U) if k not in T or k not in U or h(T[k]) != h(U[k])))
