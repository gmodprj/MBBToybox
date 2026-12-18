"""빌드 도구 시험: 전체 빌드(tools/build_complete.ps1)·tools/port.ps1의 매개변수와 19~23단계 조건·복사 목록, 체인(chain.py), 묶음(runall.sh), 설치 스크립트, 시험의 기본 입력.
py -I -X utf8 test_build_tools.py (입력 없음. 전체 묶음에 들어 있다)

수정 지시서 5 BLD-C02: -NoOverlay·-NoTweaks를 주면 아무것도 만들기 전에 오류로 끝난다. BLD-C09: port.ps1은 -SrcDir가 없으면 오류.
전체 빌드는 돌리지 않는다. 막는 줄이 스크립트에 있는 것을 먼저 글자로 확인한 뒤에만 실제로 불러 본다(막는 줄이 없는 스크립트를 스위치와 함께 부르면 빌드가 시작된다)."""
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import chain  # noqa: E402  (불러오기만으로는 아무것도 돌지 않는다)
from wbfmt import write_lines  # noqa: E402

TOOLS = os.path.normpath(os.path.join(HERE, '..'))
RUNALL = os.path.join(HERE, 'runall.sh')
BUILD, PORT = os.path.join(TOOLS, 'build_complete.ps1'), os.path.join(TOOLS, 'port.ps1')
MSG = '이 스위치는 14단계(후기 고정 수정)의 기준선 때문에 지원하지 않는다'
bad = []


def check(c, m):
    if not c:
        bad.append(m); print('  실패:', m)


def pwsh(*args, env=None, cwd=None):
    r = subprocess.run(['pwsh', '-NoProfile', '-NonInteractive', *args], capture_output=True, timeout=120, env={**os.environ, **(env or {})}, cwd=cwd)
    raw = r.stdout + r.stderr
    for enc in ('utf-8', 'oem', 'mbcs'):      # 파이프로 받는 pwsh 출력은 콘솔 코드 페이지일 수 있다
        try:
            return r.returncode, raw.decode(enc)
        except (UnicodeDecodeError, LookupError):
            pass
    return r.returncode, raw.decode('utf-8', 'replace')


def switch_fails(text):
    """전체 빌드 스크립트 글에서 새 스위치 넷과 19~23단계 조건(앞 단계를 빼면 뒤 단계도 빠짐, 21·24단계는 늘 돎)이 어긋난 곳의 목록."""
    L = text.splitlines(); out = []; par = next((x for x in L if x.startswith('param(')), '')
    out += [f'스위치 -{s}가 매개변수에 없다' for s in ('NoRtc', 'NoDpl', 'NoSai', 'NoNfr') if f'[switch]${s}' not in par]
    need = ['NoOverlay', 'NoOso', 'NoOmcs', 'NoDfes', 'NoRtc']
    for n, sw in ((19, None), (20, 'NoDpl'), (22, 'NoSai'), (23, 'NoNfr')):
        need += [sw] if sw else []
        at = [i for i, x in enumerate(L) if re.match(rf"\s*Step '{n}\. .*건너뜀'", x)]
        cond = re.fullmatch(r'if \((.*)\) \{', L[at[0] - 1].strip()) if len(at) == 1 else None
        got = re.findall(r'\$(No\w+)', cond[1]) if cond else None
        if got is None or set(got) != set(need):
            out.append(f'{n}단계를 건너뛰는 조건 {got}, 기대 {need}')
    for n, call in ((21, "Invoke-TxtPatch '메뉴 정리' \"$toolDir\\camp_menu.py\" 'menu_build'"), (24, "Invoke-TxtPatch '메뉴 묶기' \"$toolDir\\menu_group.py\" 'group_build'")):
        at = [i for i, x in enumerate(L) if x.lstrip().startswith(f"Step '{n}.")]
        if not (len(at) == 1 and L[at[0]].startswith('Step') and '건너뜀' not in L[at[0]] and L[at[0] + 1] == call):
            out.append(f'{n}단계가 조건 없이 한 번 도는 꼴이 아니다')
    if '[switch]$NoPsos' not in par:
        out.append('스위치 -NoPsos가 매개변수에 없다')
    at = [i for i, x in enumerate(L) if x.strip() == "Step '25. 공성전 맵 교체(PSOS): 건너뜀'"]
    if len(at) != 1 or L[at[0] - 1].strip() != 'if ($NoPsos) {':
        out.append('25단계를 건너뛰는 조건')
    return out


def switch_tests(text):
    check(not switch_fails(text), f'19~23단계 {switch_fails(text)}')
    a, b = '[switch]$NoRtc', ' -or $NoSai -or $NoNfr) {'
    check(text.count(a) == 1 and switch_fails(text.replace(a, '')), '-NoRtc를 지운 사본을 잡지 못한다')
    check(text.count(b) == 1 and switch_fails(text.replace(b, ' -or $NoNfr) {')), '23단계 조건에서 -NoSai를 뺀 사본을 잡지 못한다')


# 2차 BLD-C01: 전체 빌드의 Invoke-TxtPatch만 구문 트리에서 뽑아, 생성기를 흉내 낸 Invoke-PyTool로 부른다(빌드는 시작하지 않는다)
TXT_PATCH = r"""
$ErrorActionPreference = 'Stop'
$ast = [System.Management.Automation.Language.Parser]::ParseFile($env:BLD_PS1, [ref]$null, [ref]$null)
$fn = $ast.Find({ param($a) $a -is [System.Management.Automation.Language.FunctionDefinitionAst] -and $a.Name -eq 'Invoke-TxtPatch' }, $true)
$buildRoot = Join-Path $env:BLD_TMP 'build'; $Dst = Join-Path $env:BLD_TMP 'dst'; $toolDir = Join-Path $env:BLD_TMP 'tools'
New-Item -ItemType Directory -Force $buildRoot, (Join-Path $Dst 'languages\en') | Out-Null
New-Item -ItemType File (Join-Path $Dst 'module.ini') | Out-Null
function Need($ok, $m) { if (-not $ok) { throw "중단: $m" } }
function Invoke-PyTool([string[]]$argList) {
  if ($argList.Count -lt 3) { return }      # 끝의 validate.py 호출
  New-Item -ItemType Directory -Force (Join-Path $argList[2] 'languages\en') | Out-Null
  foreach ($f in 'a.txt', 'module_controls_template.ini', 'languages\en\x.csv') { Set-Content -LiteralPath (Join-Path $argList[2] $f) "new $f" }
}
. ([scriptblock]::Create($fn.Extent.Text))
Invoke-TxtPatch 'sim' 'sim.py' 'sim_build'
"""


def copy_tests(tmp):
    """전체 빌드가 생성기 출력에서 모듈로 옮기는 범위: 루트 txt·ini와 languages(체인의 overlay_files와 같다)."""
    p = os.path.join(tmp, 'txt_patch.ps1'); open(p, 'w', encoding='utf-8-sig').write(TXT_PATCH)
    code, out = pwsh('-File', p, env={'BLD_PS1': BUILD, 'BLD_TMP': os.path.join(tmp, 'c01')})
    check(code == 0, f'Invoke-TxtPatch가 오류로 끝남(코드 {code}) {out.strip()[:300]}')
    for f in ('a.txt', 'module_controls_template.ini', os.path.join('languages', 'en', 'x.csv')):
        check(os.path.exists(os.path.join(tmp, 'c01', 'dst', f)), f'생성기가 쓴 {f}를 모듈로 옮기지 않는다')


def put(root, *files):
    """root 아래에 파일을 만든다. 항목은 '상대 경로' 또는 ('상대 경로', '내용')이고 폴더 구분은 /로 적는다."""
    for f in files:
        rel, text = (f, f) if isinstance(f, str) else f
        p = os.path.join(root, *rel.split('/')); os.makedirs(os.path.dirname(p), exist_ok=True)
        with open(p, 'w', encoding='utf-8') as fh:
            fh.write(text)
    return root


def tree(root):
    """root 아래 파일의 상대 경로(구분은 /) 정렬 목록."""
    return sorted(os.path.relpath(os.path.join(b, f), root).replace(os.sep, '/') for b, _, files in os.walk(root) for f in files)


def chain_order():
    """BLD-T04 (가): 체인의 단계 순서가 전체 빌드가 생성기를 부르는 순서와 같다. 이름 목록은 두 파일에서 뽑는다."""
    L = open(BUILD, encoding='utf-8-sig').read().splitlines(); k = next(i for i, x in enumerate(L) if x.startswith('function Invoke-TxtPatch'))
    calls = [m[1] for x in L[k:] if re.match(r'\s*(Invoke-PyTool|Invoke-TxtPatch)\b', x) and (m := re.search(r'(\w+\.py)', x)) and m[1] != 'validate.py']
    from camp_layout import steps as layout_steps
    steps = [os.path.basename(s or 'wbmerge/latefix.py') for _, s in layout_steps(chain.STEPS)]
    check(calls and calls == steps, f'단계 순서가 다르다: 전체 빌드 {calls} / 체인 {steps}')


def chain_folders():
    """BLD-T04 (나): 묶음이 입력으로 쓰는 폴더를 체인이 모두 남긴다."""
    used = set(re.findall(r'\$B/([A-Za-z0-9_]+)', open(RUNALL, encoding='utf-8').read())); made = {n for n, _ in chain.STEPS} | set(chain.BASES.values()) | {'module'}
    check(used and used <= made, f'체인이 남기지 않는 입력 폴더 {sorted(used - made)}')


def chain_scope(tmp):
    """BLD-T04 (다): overlay_files가 옮기는 범위는 루트 txt·ini와 languages뿐이다."""
    s = put(os.path.join(tmp, 't04'), 'a.txt', 'b.ini', 'c.json', 'languages/en/d.csv', 'Resource/x.brf'); d = os.path.join(tmp, 't04_out')
    chain.overlay_files(s, d); check(tree(d) == ['a.txt', 'b.ini', 'languages/en/d.csv'], f'overlay_files가 옮긴 파일 {tree(d)}')


def chain_assets(tmp):
    """25단계의 Data·SceneObj만 옮기고, 같은 이름의 폴더(풀리지 않은 연결)가 있으면 멈춘다."""
    s = put(os.path.join(tmp, 'as'), 'Data/f.txt', 'SceneObj/a.sco', 'scenes.txt'); d = put(os.path.join(tmp, 'as_out'), 'x.txt')
    chain.copy_assets(s, d); check(tree(d) == ['Data/f.txt', 'SceneObj/a.sco', 'x.txt'], f'copy_assets가 옮긴 파일 {tree(d)}')
    try:
        chain.copy_assets(s, d)
    except SystemExit:
        return
    check(False, 'copy_assets가 있는 폴더에 덮어썼다')


def chain_input(tmp):
    """BLD-C09: 체인은 설치본의 txt와 module_controls*.ini를 첫 상태로 받지 않는다(19단계가 새로 쓴다)."""
    d = put(os.path.join(tmp, 'c09'), 'a.txt', 'module.ini', 'module_controls_template.ini', 'module_controls.ini', 'languages/en/x.csv')
    chain.drop_installed(d)
    check(tree(d) == ['languages/en/x.csv', 'module.ini'], f'drop_installed 뒤에 남은 파일 {tree(d)}')


def chain_validate():
    """BLD-C06: 체인은 연결 폴더를 푼 뒤 끝 모듈을 validate.py로 본다. 13단계는 전체 빌드처럼 csv만 옮긴다."""
    text = open(chain.__file__, encoding='utf-8').read(); L = text.split('def main():')[1].splitlines()
    links = [i for i, x in enumerate(L) if 'drop_links(' in x]; val = [i for i, x in enumerate(L) if "py('wbmerge/validate.py'" in x]
    check(len(val) == 1 and links and val[0] > links[-1], f'validate.py 호출이 drop_links 호출 뒤에 있어야 한다 {val} {links}')
    check('copytree' not in text, '13단계가 languages\\en을 통째로 옮긴다(copytree)')


# 전체 빌드는 시작하지 않고 실제 Python 호출 함수와 그 함수의 실패 처리만 시험한다.
VALIDATE_PS = r"""
$ErrorActionPreference = 'Stop'
$ast = [System.Management.Automation.Language.Parser]::ParseFile($env:BLD_PS1, [ref]$null, [ref]$null)
foreach ($name in 'Need', 'Invoke-PyTool') {
    $fn = $ast.Find({ param($a) $a -is [System.Management.Automation.Language.FunctionDefinitionAst] -and $a.Name -eq $name }, $true)
    . ([scriptblock]::Create($fn.Extent.Text))
}
Set-Alias -Name py.exe -Value $env:BLD_PYTHON
Invoke-PyTool @($env:BLD_VALIDATOR, $env:BLD_MODULE)
Write-Output 'NEXT_STAGE'
"""


def validation_exit_tests(tmp):
    """BLD-01: 검증 오류는 빌드를 멈추고 경고만 있으면 계속한다."""
    module = os.path.join(tmp, 'validation module')
    os.makedirs(module)

    def fixture(name, *lines):
        write_lines(os.path.join(module, name + '.txt'), [*lines, ''])

    for name in ('variables item_kinds1 troops factions quests party_templates parties scenes mission_templates '
                 'particle_systems scene_props tableau_materials dialog_states').split():
        fixture(name)
    for name in 'scripts strings menus conversation presentations simple_triggers triggers'.split():
        fixture(name, 'header', '0')
    fixture('sounds', 'header', '0', '0')
    fixture('quick_strings', '0')
    validator = os.path.join(HERE, 'validate.py')

    def expect(code, diagnostic):
        rc, out = py(validator, module)
        check(rc == code and diagnostic in out, f'validate.py 기대 {code} {diagnostic}, 실제 {rc} {out[:300]}')

    def build_paths(ok):
        try:
            log = chain.py('wbmerge/validate.py', module)
            check(ok and '오류 0건' in log, f'체인이 잘못된 모듈을 통과시킴: {log[:200]}')
        except SystemExit as exc:
            check(not ok and 'quick_strings 헤더 불일치' in str(exc), f'체인 검증 실패: {exc}')
        rc, out = pwsh('-Command', VALIDATE_PS, env={
            'BLD_PS1': BUILD, 'BLD_PYTHON': sys.executable, 'BLD_VALIDATOR': validator, 'BLD_MODULE': module})
        check((rc == 0) == ok and ('NEXT_STAGE' in out) == ok and
              ('오류 0건' if ok else 'quick_strings 헤더 불일치') in out, f'전체 빌드 검증 코드 {rc}: {out[:300]}')

    expect(0, '오류 0건')
    build_paths(True)
    fixture('quick_strings', '1')
    expect(1, 'quick_strings 헤더 불일치')
    build_paths(False)
    fixture('quick_strings', '0')
    fixture('scripts', 'header', '1')
    expect(1, 'scripts 헤더 1 / 실제 0')
    # troop_set_slot의 첫 인자를 같은 값의 태그 있는 참조(오류)와 없는 참조(경고)로 비교한다.
    fixture('scripts', 'header', '1', 'sample -1', f'1 500 3 {(5 << 56) | 7} 0 0')
    expect(1, 'trp 인덱스 7 범위 밖')
    fixture('scripts', 'header', '1', 'sample -1', '1 500 3 7 0 0')
    expect(0, '경고 1건')


def chain_compare(tmp):
    """BLD-C05: --compare는 txt·ini·languages 전체를 두 쪽에서 본다(루트 module.ini 제외)."""
    a = put(os.path.join(tmp, 'c05a'), 'x.txt', ('languages/en/y.csv', '1'), 'only_a.ini', ('module.ini', '1'))
    b = put(os.path.join(tmp, 'c05b'), 'x.txt', ('languages/en/y.csv', '2'), 'only_b.txt', ('module.ini', '2'))
    got = chain.compare_dirs(a, b); want = ([os.path.join('languages', 'en', 'y.csv')], ['only_a.ini'], ['only_b.txt'])
    check(tuple(got) == want, f'compare_dirs {got}')


def test_count(text):
    """runall.sh의 시험 줄 수. 주석이 아닌 줄마다 'for 변수 in 목록; do 몸 done'은 목록의 낱말 수 x 몸의 run 수, 그 밖은 run의 수."""
    n = 0; run = lambda s: len(re.findall(r'\brun \S+ \$P ', s))  # noqa: E731
    for x in text.splitlines():
        if x.lstrip().startswith('#'):
            continue
        for m in re.finditer(r'for \w+ in ([^;]+); do (.*?) done', x):
            n += len(m[1].split()) * run(m[2])
        n += run(re.sub(r'for \w+ in [^;]+; do .*? done', '', x))
    return n


def runall_tests():
    text = open(RUNALL, encoding='utf-8').read(); exp = re.findall(r'^EXPECT=(\d+)', text, re.M)
    check('/e/Toybox' not in text, '저장소 경로가 박혀 있다(/e/Toybox)')
    check(len(exp) == 1 and int(exp[0]) == test_count(text), f'EXPECT {exp}가 시험 줄 수 {test_count(text)}와 다르다')


def py(*args):
    """하위 파이썬을 돌려 (종료 코드, 출력)."""
    r = subprocess.run([sys.executable, '-I', '-X', 'utf8', *args], capture_output=True, text=True, encoding='utf-8', errors='replace', timeout=300, stdin=subprocess.DEVNULL)
    return r.returncode, r.stdout + r.stderr


def default_static():
    """(가) 시험과 미리보기 도구에 박힌 기본 입력(옛 빌드)이 없다."""
    PCTF = os.path.join(TOOLS, 'pctf'); text = lambda p: open(p, encoding='utf-8').read()  # noqa: E731
    hit = [f for d in (HERE, PCTF) for f in sorted(os.listdir(d)) if re.fullmatch(r'test_.*\.py', f) and re.search(r"else os\.path\.join\(.*'build'", text(os.path.join(d, f)))]
    check(not hit, f'기본 입력이 박힌 시험 {len(hit)}개 {hit}')
    head = text(os.path.join(HERE, 'dfes_preview.py')).split('\ndef main')[0]
    check('sys.argv[1]' not in head and 'sys.argv[2]' not in head, 'dfes_preview.py가 불러올 때 인자를 읽는다')
    check("'od8'" not in text(os.path.join(HERE, 'oso_preview.py')), 'oso_preview.py에 옛 기본 입력이 있다')


def default_import():
    """(나) 시험 모듈은 서로 불러온다: 인자가 없어도 불러오기는 된다."""
    code, out = py('-c', f'import sys; sys.path[:0] = [{HERE!r}, {os.path.join(TOOLS, "pctf")!r}]; sys.argv = sys.argv[:1]; import test_omcs_core, test_dfes, test_dpl, test_nfr, test_sai')
    check(code == 0, f'인자 없이 불러오기가 실패(코드 {code}) {out.strip()[-300:]}')


def default_run():
    """(다) 직접 인자 없이 돌리면 사용법을 찍고 0이 아닌 코드로 끝난다(옛 빌드로 돌지 않는다)."""
    skip = {'test_build_tools.py', 'test_identity.py', 'test_semantic.py', 'test_port_items.py', 'test_port_resources.py'}      # 인자를 자리로 꼭 받는 넷과 자신
    fs = [os.path.join(HERE, f) for f in sorted(os.listdir(HERE)) if re.fullmatch(r'test_.*\.py', f) and f not in skip] + [os.path.join(TOOLS, 'pctf', 'test_tree_cfg.py')]
    for p in fs:
        code, out = py(p)
        check(code != 0 and '사용:' in out, f'{os.path.basename(p)}: 인자 없이 돌렸는데 사용법으로 끝나지 않는다(코드 {code}) {out.strip()[-120:]}')
    print(f'  인자 없는 직접 실행 {len(fs)}개')


def install_tests(tmp):
    """설치 스크립트 둘을 임시 폴더의 가짜 게임 폴더로 돌린다. -Game을 빼고 부르지 않는다(기본값이 실제 게임 폴더다)."""
    d = os.path.join(tmp, 'c03'); game = os.path.join(d, 'game')
    put(os.path.join(d, 'bx', 'module'), ('a.txt', 'same'), ('languages/en/b.csv', 'new'))
    # gone.txt만 '게임에만 있는 파일'이다. module.ini와 체인 출력에 없는 Resource는 보지 않는다
    put(game, ('a.txt', 'same'), ('languages/en/b.csv', 'old'), 'gone.txt', 'module.ini', 'Resource/z.brf')
    dirs = lambda: sorted(os.path.relpath(b, game) for b, _, _ in os.walk(game))  # noqa: E731
    files0, dirs0 = tree(game), dirs(); js = os.path.join(d, 'plan.json')
    code, out = pwsh('-File', os.path.join(TOOLS, 'install_plan.ps1'), '-Build', 'bx', '-Game', game, '-Json', js, cwd=d); L = [x.strip() for x in out.splitlines()]
    check(code == 0 and any(x.startswith('바뀜') and 'languages\\en\\b.csv' in x for x in L) and '바뀔 파일 1개 (새 파일 0개)' in L, f'상대 경로 -Build의 설치 계획이 어긋난다(코드 {code}) {L}')
    check('게임에만 있음  gone.txt' in L and any(x.startswith('게임에만 있는 파일 1개') for x in L), f'게임에만 있는 파일을 알리지 않는다 {L}')
    rows = json.load(open(js, encoding='utf-8-sig')) if os.path.exists(js) else []; rows = rows if isinstance(rows, list) else [rows]
    check([r['file'] for r in rows if r['state'] == 'gameOnly'] == ['gone.txt'] and len(rows) == 2, f'-Json의 행 {[(r["state"], r["file"]) for r in rows]}')
    check(tree(game) == files0 and dirs() == dirs0, '설치 계획이 게임 폴더를 바꿈')
    code, out = pwsh('-File', os.path.join(TOOLS, 'install_apply.ps1'), '-Build', 'bx', '-Backup', 'bk', '-Game', game, cwd=d)
    if '게임이 실행 중이다' in out:
        print('  (게임이 떠 있어 install_apply.ps1 시험은 건너뛰었다)'); return
    raw = lambda *p: open(os.path.join(d, *p), encoding='utf-8').read() if os.path.exists(os.path.join(d, *p)) else None  # noqa: E731
    check(code == 0 and raw('game', 'languages', 'en', 'b.csv') == 'new', f'상대 경로 -Build로 설치되지 않는다(코드 {code}) {out.strip()[-200:]}')
    check(raw('bk', 'module', 'languages', 'en', 'b.csv') == 'old', '백업 폴더에 옛 판이 없다')
    check(tree(game) == files0 and dirs() == dirs0, f'게임 폴더에 엉뚱한 파일·폴더가 생김 {sorted(set(dirs()) - set(dirs0))[:3]}')
    check('게임에만 있는 파일 1개' in out, f'설치가 게임에만 있는 파일 수를 알리지 않는다 {out.strip()[-200:]}')


def main():
    src = {p: open(p, encoding='utf-8-sig').read() for p in (BUILD, PORT)}
    print('[1] 구문')
    for p in (BUILD, PORT):
        code, out = pwsh('-Command', "$e = $null; [void][System.Management.Automation.Language.Parser]::ParseFile($env:BLD_PS1, [ref]$null, [ref]$e); $e | ForEach-Object { $_.Message }; exit $e.Count", env={'BLD_PS1': p})
        check(code == 0, f'{os.path.basename(p)} 구문 오류 {out.strip()[:200]}')
    print('[2] build_complete.ps1 -NoOverlay·-NoTweaks (BLD-C02)')
    L = src[BUILD].splitlines(); par = next(i for i, x in enumerate(L) if x.startswith('param('))
    for sw in ('NoOverlay', 'NoPctf', 'NoTweaks', 'NoUis', 'NoQualisStack', 'NoOso', 'NoOmcs', 'NoDfes', 'NoRtc', 'NoDpl', 'NoSai', 'NoNfr', 'NoPsos'):
        check(f'[switch]${sw}' in L[par], f'스위치 -{sw}가 매개변수에서 사라짐')
    check('[string]$Dst = ' in L[par], '-Dst 기본값')
    guard = [i for i, x in enumerate(L) if MSG in x and 'throw' in x and '$NoOverlay' in x and '$NoTweaks' in x]
    first = next(i for i, x in enumerate(L) if i > par and re.match(r'\s*(Need|Step|Copy-Tree|Invoke-PyTool|New-Item|Remove-Item|robocopy|&)\b', x))
    safe = len(guard) == 1 and par < guard[0] < first
    check(safe, f'-NoOverlay·-NoTweaks를 막는 줄이 첫 작업 줄({first + 1}줄) 앞에 있어야 한다 {[g + 1 for g in guard]}')
    # 2차 BLD-C07: -Dst와 무관하게 다시 쓰는 공용 중간 폴더를 시작할 때 알린다(막는 줄 뒤, 첫 Need 앞)
    note = [i for i, x in enumerate(L) if re.match(r'\s*Write-Output\b', x) and '공용 중간 폴더' in x]
    need = next(i for i, x in enumerate(L) if i > par and x.startswith('Need '))
    check(len(note) == 1 and guard and guard[0] < note[0] < need, f'공용 중간 폴더를 알리는 줄이 막는 줄 뒤·첫 Need({need + 1}줄) 앞에 있어야 한다 {[i + 1 for i in note]}')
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
    tmp = tempfile.mkdtemp(prefix='bld2_test_')
    try:
        print('[4] 복사 목록(2차 BLD-C01)')
        copy_tests(tmp)
        print('[5] chain.py(2차 BLD)')
        chain_input(tmp); chain_validate(); chain_compare(tmp); chain_order(); chain_folders(); chain_scope(tmp); chain_assets(tmp)
        print('[5a] 검증기 종료 코드와 빌드 중단(BLD-01)')
        validation_exit_tests(tmp)
        print('[6] runall.sh(2차 BLD-C08)')
        runall_tests()
        print('[7] 설치 스크립트(2차 BLD-C03·C04)')
        install_tests(tmp)
        print('[8] 19~23단계 조건(2차 BLD-T01)')
        switch_tests(src[BUILD])
        print('[9] 시험 기본 입력(2차 BLD-T03)')
        default_static(); default_import()
        if bad:
            print('  (앞에서 실패가 있어 인자 없는 직접 실행은 하지 않았다: 기본 입력이 남아 있으면 시험이 실제로 돈다)')
        else:
            default_run()
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    print('결과:', '통과' if not bad else f'실패 {len(bad)}건'); sys.exit(bool(bad))


if __name__ == '__main__':
    main()
