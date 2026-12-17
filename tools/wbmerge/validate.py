"""통합 결과 검증: 헤더 수, 태그 ID 범위, 대화상태 연결, 스크립트 호출, U 전용 신규 항목의 참조 여부."""
import os
import re
import sys
from collections import Counter, defaultdict
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from wbfmt import read_lines, load_names, parse_block, TAG_NAMES, TAG_SHIFT, IDX_MASK
from sigs import param_kinds, UNTAGGED_KINDS

D = sys.argv[1]
N = load_names(D)
errors = []; warnings = []; refs = defaultdict(Counter)   # kind -> Counter(name)
untagged_seen = Counter()


def check_ops(where, ops):
    for opc, args in ops:
        if opc == 1 and args:   # call_script
            a = args[0]
            if (a >> TAG_SHIFT) != 13 and not (0 <= a < len(N['script'])):
                errors.append(f'{where}: call_script 첫 인자가 스크립트 아님 {a}')
        kinds = param_kinds(opc) or []
        for j, a in enumerate(args):
            if a > 0 and (a >> TAG_SHIFT):
                tag = a >> TAG_SHIFT
                if tag in TAG_NAMES and TAG_NAMES[tag] in N:
                    k = TAG_NAMES[tag]; i = a & IDX_MASK
                    if i > len(N[k]):
                        errors.append(f'{where}: {k} 인덱스 {i} 범위 밖(개수 {len(N[k])})')
                    elif i < len(N[k]):
                        refs[k][N[k][i]] += 1
            elif a >= 0 and j < len(kinds) and kinds[j] in UNTAGGED_KINDS and kinds[j] in N:
                k = kinds[j]; untagged_seen[k] += 1
                if a >= len(N[k]):      # 태그 없는 ID가 목록 밖: 런타임 생성 파티 등일 수 있어 경고
                    warnings.append(f'{where}: 태그 없는 {k} {a} 목록 밖(개수 {len(N[k])})')
                else:
                    refs[k][N[k][a]] += 1


def blocks_of_trigger(line, nfloat):
    t = line.split(); p = nfloat; out = []
    while p < len(t):
        ops, p = parse_block(t, p); out.append(ops)
    return out


# 스크립트
S = read_lines(os.path.join(D, 'scripts.txt'))
ns = int(S[1].strip()); body = [x for x in S[2:] if x.strip()]
if len(body) != 2 * ns:
    errors.append(f'scripts 헤더 {ns} / 실제 {len(body) // 2}')
for k in range(0, len(body), 2):
    ops, _ = parse_block(body[k + 1].split(), 0); check_ops(f'script {body[k].split()[0]}', ops)

# 대화
C = read_lines(os.path.join(D, 'conversation.txt'))
nc = int(C[1].strip()); cl = [x for x in C[2:] if x.strip()]
if len(cl) != nc:
    errors.append(f'conversation 헤더 {nc} / 실제 {len(cl)}')
ns_ = len(N['state']); src_states = Counter(); dst_states = Counter()
for ln in cl:
    t = ln.split(); src = int(t[2]); cond, i = parse_block(t, 3); dst = int(t[i + 1]); cons, _ = parse_block(t, i + 2)
    spk = int(t[1]); low = spk & 0xfff; other = spk >> 20
    if low != 0xfff:
        kk = 'pt' if spk & 0x20000 else 'trp'
        if low >= len(N[kk]):
            errors.append(f'{t[0]}: 화자 {kk} {low} 범위 밖(개수 {len(N[kk])})')
    if other and other >= len(N['trp']):
        errors.append(f'{t[0]}: 상대 화자 trp {other} 범위 밖')
    for s in (src, dst):
        if not (0 <= s < ns_):
            errors.append(f'{t[0]}: 대화상태 {s} 범위 밖')
    src_states[src] += 1; dst_states[dst] += 1
    check_ops(f'conv {t[0]}', cond); check_ops(f'conv {t[0]}', cons)
dangling = [N['state'][s] for s in dst_states if s not in src_states and s not in (0, 1, 2, 3, 4, 5, 6) and 0 <= s < ns_ and N['state'][s] not in ('close_window', 'party_encounter', 'prisoner_chat', 'start', 'party_relieve', 'member_chat', 'event_triggered')]

# 메뉴
M = read_lines(os.path.join(D, 'menus.txt'))
nm = int(M[1].strip()); mh = [k for k, x in enumerate(M) if x.startswith('menu_')]
if len(mh) != nm:
    errors.append(f'menus 헤더 {nm} / 실제 {len(mh)}')
for k in mh:
    t = M[k].split(); ops, j = parse_block(t, 4); check_ops(f'menu {t[0]}', ops)
    nopt = int(t[j]); ot = M[k + 1].split(); p = 0
    for _ in range(nopt):
        oid = ot[p]; c, p = parse_block(ot, p + 1); p += 1; cs, p = parse_block(ot, p); p += 1
        check_ops(f'menu {t[0]}.{oid}', c); check_ops(f'menu {t[0]}.{oid}', cs)
    if p != len(ot):
        errors.append(f'menu {t[0]}: 옵션 토큰 남음 {len(ot) - p}')

# 트리거 파일들
for f, nf in (('simple_triggers.txt', 1), ('triggers.txt', 3)):
    T = read_lines(os.path.join(D, f)); n = int(T[1].strip()); tl = T[2:2 + n]
    if len([x for x in T[2:] if x.strip()]) != n:
        errors.append(f'{f} 헤더 {n} / 실제 {len([x for x in T[2:] if x.strip()])}')
    for x in tl:
        for b in blocks_of_trigger(x, nf):
            check_ops(f, b)
MT = read_lines(os.path.join(D, 'mission_templates.txt')); i = 0
while i < len(MT):
    if MT[i].startswith('mst_'):
        n = int(MT[i + 3].split()[0])
        if n == 0:
            c = i + 3; nt = int(MT[c].split()[1])
        else:
            c = i + 3 + n; nt = int(MT[c].strip())
        for x in MT[c + 1:c + 1 + nt]:
            for b in blocks_of_trigger(x, 3):
                check_ops(f'mst {MT[i].split()[0]}', b)
        if MT[c + 1 + nt].strip():
            errors.append(f'mst {MT[i].split()[0]}: 트리거 수 불일치')
        i = c + 1 + nt
    else:
        i += 1
P = read_lines(os.path.join(D, 'presentations.txt')); i = 2
while i < len(P):
    if P[i].startswith('prsnt_'):
        n = int(P[i].split()[3])
        for x in P[i + 1:i + 1 + n]:
            for b in blocks_of_trigger(x, 1):
                check_ops('prsnt', b)
        i += 1 + n
    else:
        i += 1

# 헤더 수: quick_strings / strings / sounds
Q = read_lines(os.path.join(D, 'quick_strings.txt'))
if int(Q[0].strip()) != len([x for x in Q[1:] if x.strip()]):
    errors.append('quick_strings 헤더 불일치')
St = read_lines(os.path.join(D, 'strings.txt'))
if int(St[1].strip()) != len([x for x in St[2:] if x.strip()]):
    errors.append('strings 헤더 불일치')
Snd = read_lines(os.path.join(D, 'sounds.txt')); nsamp = int(Snd[1].strip())
nsnd = int(Snd[2 + nsamp].strip())
for x in Snd[3 + nsamp:3 + nsamp + nsnd]:
    t = x.split()
    for k in range(int(t[2])):
        if int(t[3 + 2 * k]) >= nsamp:
            errors.append(f'sound {t[0]} 샘플 범위 밖')

print(f'오류 {len(errors)}건'); [print('  ', e) for e in errors[:40]]
print(f'경고 {len(warnings)}건 (태그 없는 ID 목록 밖)'); [print('  ', w) for w in warnings[:10]]
print('태그 없는 ID 검사 수:', dict(untagged_seen))
print('도달 안 되는 대화상태(들어오기만 하고 응답 없음):', dangling[:20])
if len(sys.argv) > 2:
    for spec in sys.argv[2:]:
        k, nm_ = spec.split(':', 1)
        print(f'참조 {k} {nm_}: {refs[k][nm_]}회')

# 두 빌드 경로는 종료 코드로 검증 실패를 판단한다. 경고만 있으면 계속한다.
if errors:
    sys.exit(1)
