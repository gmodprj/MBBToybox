"""항등 왕복 테스트: 병합기가 변경 없는 입력을 그대로 재현하는지.

사용: py -I -X utf8 test_identity.py <작업폴더> <I txt 폴더>
  T1  merge(B, U=B, I=B) == B
  T2  merge(B, U=B, I=I) == I
  T3  merge(B, U=I, I=I) == I
비교는 토큰 열(공백·줄바꿈 무시) 기준이다. Warband는 컴파일 txt를 공백 구분 토큰 스트림으로 읽으므로
빈 줄·들여쓰기 차이는 의미가 없고(Immersive 원문엔 레코드 사이 빈 줄이 있음), 토큰 하나라도 다르면 실패한다.
"""
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
WORK = sys.argv[1]; DI = sys.argv[2]
BASE = r"E:\SteamLibrary\steamapps\workshop\content\48700\875202420"


def norm(p):
    return open(p, 'rb').read().decode('latin-1').split()


def run(name, du, di, expect):
    out = os.path.join(WORK, name)
    r = subprocess.run([sys.executable, '-I', '-X', 'utf8', os.path.join(HERE, 'merge.py'), out, du, di, BASE],
                       capture_output=True, text=True, encoding='utf-8')
    if r.returncode:
        print(f'[{name}] 병합 실패\n{r.stdout[-2000:]}\n{r.stderr[-2000:]}'); return False
    bad = []
    for f in sorted(os.listdir(expect)):
        if not f.endswith('.txt'):
            continue
        a, b = norm(os.path.join(expect, f)), norm(os.path.join(out, f))
        if a != b:
            k = next((j for j, (x, y) in enumerate(zip(a, b)) if x != y), min(len(a), len(b)))
            bad.append((f, len(a), len(b), k, ' '.join(a[max(0, k - 3):k + 6])[:160], ' '.join(b[max(0, k - 3):k + 6])[:160]))
    print(f'[{name}] 비교 파일 {len([f for f in os.listdir(expect) if f.endswith(".txt")])}개, 불일치 {len(bad)}')
    for f, la, lb, k, x, y in bad[:12]:
        print(f'   {f}: 토큰 수 {la}/{lb}, 첫 차이 토큰 {k}\n      기대: {x}\n      결과: {y}')
    return not bad


ok = run('T1_BBB', BASE, BASE, BASE)
ok &= run('T2_BBI', BASE, DI, DI)
ok &= run('T3_BII', DI, DI, DI)
print('항등 테스트', '통과' if ok else '실패')
sys.exit(0 if ok else 1)
