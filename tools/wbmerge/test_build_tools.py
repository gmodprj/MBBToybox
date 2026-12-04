"""빌드 도구(tools/build_complete.ps1, tools/port.ps1)의 매개변수 처리 시험. py -I -X utf8 test_build_tools.py

수정 지시서 5 BLD-C02: -NoOverlay·-NoTweaks를 주면 아무것도 만들기 전에 오류로 끝난다. BLD-C09: port.ps1은 -SrcDir가 없으면 오류.
전체 빌드는 돌리지 않는다. 막는 줄이 스크립트에 있는 것을 먼저 글자로 확인한 뒤에만 실제로 불러 본다(막는 줄이 없는 스크립트를 스위치와 함께 부르면 빌드가 시작된다)."""
import os
import re
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
TOOLS = os.path.normpath(os.path.join(HERE, '..'))
BUILD, PORT = os.path.join(TOOLS, 'build_complete.ps1'), os.path.join(TOOLS, 'port.ps1')
MSG = '이 스위치는 14단계(후기 고정 수정)의 기준선 때문에 지원하지 않는다'
bad = []


def check(c, m):
    if not c:
        bad.append(m); print('  실패:', m)


def pwsh(*args, env=None):
    r = subprocess.run(['pwsh', '-NoProfile', '-NonInteractive', *args], capture_output=True, timeout=120, env={**os.environ, **(env or {})})
    raw = r.stdout + r.stderr
    for enc in ('utf-8', 'oem', 'mbcs'):      # 파이프로 받는 pwsh 출력은 콘솔 코드 페이지일 수 있다
        try:
            return r.returncode, raw.decode(enc)
        except (UnicodeDecodeError, LookupError):
            pass
    return r.returncode, raw.decode('utf-8', 'replace')


def main():
    src = {p: open(p, encoding='utf-8-sig').read() for p in (BUILD, PORT)}
    print('[1] 구문')
    for p in (BUILD, PORT):
        code, out = pwsh('-Command', "$e = $null; [void][System.Management.Automation.Language.Parser]::ParseFile($env:BLD_PS1, [ref]$null, [ref]$e); $e | ForEach-Object { $_.Message }; exit $e.Count", env={'BLD_PS1': p})
        check(code == 0, f'{os.path.basename(p)} 구문 오류 {out.strip()[:200]}')
    print('[2] build_complete.ps1 -NoOverlay·-NoTweaks (BLD-C02)')
    L = src[BUILD].splitlines(); par = next(i for i, x in enumerate(L) if x.startswith('param('))
    for sw in ('NoOverlay', 'NoPctf', 'NoTweaks', 'NoUis', 'NoQualisStack', 'NoOso', 'NoOmcs', 'NoDfes'):
        check(f'[switch]${sw}' in L[par], f'스위치 -{sw}가 매개변수에서 사라짐')
    check('[string]$Dst = ' in L[par], '-Dst 기본값')
    guard = [i for i, x in enumerate(L) if MSG in x and 'throw' in x and '$NoOverlay' in x and '$NoTweaks' in x]
    first = next(i for i, x in enumerate(L) if i > par and re.match(r'\s*(Need|Step|Copy-Tree|Invoke-PyTool|New-Item|Remove-Item|robocopy|&)\b', x))
    safe = len(guard) == 1 and par < guard[0] < first
    check(safe, f'-NoOverlay·-NoTweaks를 막는 줄이 첫 작업 줄({first + 1}줄) 앞에 있어야 한다 {[g + 1 for g in guard]}')
    if safe:
        for sw in ('-NoTweaks', '-NoOverlay'):
            dst = os.path.join(tempfile.gettempdir(), f'bld_c02_{os.getpid()}{sw}')
            check(not os.path.exists(dst), f'시험 폴더가 이미 있음 {dst}')
            code, out = pwsh('-File', BUILD, '-Dst', dst, sw)
            check(code != 0 and MSG in out, f'{sw}: 그 오류로 끝나야 한다(코드 {code}) {out.strip()[:200]}')
            check('===' not in out, f'{sw}: 빌드 단계가 시작됨 {out.strip()[:200]}')
            check(not os.path.exists(dst), f'{sw}: 대상 폴더가 생김 {dst}')
    else:
        print('  (막는 줄이 없어 실제 호출은 하지 않았다: 부르면 빌드가 시작된다)')
    print('[3] port.ps1 -SrcDir (BLD-C09)')
    P = src[PORT].splitlines(); head = P[0]
    check(head.startswith('param(') and '$SrcDir' in head and not re.search(r'\$SrcDir\s*=', head), f'port.ps1의 -SrcDir에 기본값이 있다: {head[:160]}')
    call = [x for x in L if 'port.ps1' in x]
    check(call == ["& (Join-Path $PSScriptRoot 'port.ps1') -SrcDir $stageU -OutDir $stageU | Select-String '사전 확인|사후 확인|완료'"], f'build_complete.ps1의 port.ps1 호출 줄이 바뀜 {call}')
    if not re.search(r'\$SrcDir\s*=', head):
        code, out = pwsh('-File', PORT)
        check(code != 0 and 'SrcDir' in out, f'인자 없이 부르면 -SrcDir가 필요하다는 오류여야 한다(코드 {code}) {out.strip()[:200]}')
        code, out = pwsh('-File', PORT, '-OutDir', os.path.join(tempfile.gettempdir(), f'bld_c09_{os.getpid()}'))
        check(code != 0 and 'SrcDir' in out and not os.path.exists(os.path.join(tempfile.gettempdir(), f'bld_c09_{os.getpid()}')), f'-OutDir만 주어도 같은 오류(코드 {code}) {out.strip()[:200]}')
    else:
        print('  (기본값이 있어 실제 호출은 하지 않았다)')
    print('결과:', '통과' if not bad else f'실패 {len(bad)}건'); sys.exit(bool(bad))


if __name__ == '__main__':
    main()
