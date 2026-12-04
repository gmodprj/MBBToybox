# 설치 계획(읽기 전용): 체인 빌드의 module 폴더와 게임 모듈 폴더를 해시로 견줘 바뀔 파일만 나열한다. 아무것도 복사하지 않는다.
# 사용: pwsh -NoProfile -File tools\install_plan.ps1 -Build "E:\Toybox's\MBB Toybox\build\<폴더>" [-Game <게임 모듈 폴더>] [-Json <목록을 쓸 파일>]
# 체인 출력의 module.ini는 설치용이 아니라서 뺀다(HANDOFF.md 2절).
param(
    [Parameter(Mandatory)][string]$Build,
    [string]$Game = 'E:\SteamLibrary\steamapps\common\MountBlade Warband\Modules\Prophesy of Pendor Complete',
    [string]$Json
)
$ErrorActionPreference = 'Stop'
[Console]::OutputEncoding = [System.Text.Encoding]::UTF8
$src = Join-Path $Build 'module'
if (-not (Test-Path -LiteralPath $src)) { throw "module 폴더 없음: $src" }
if (-not (Test-Path -LiteralPath $Game)) { throw "게임 모듈 폴더 없음: $Game" }
$rows = foreach ($f in Get-ChildItem -LiteralPath $src -Recurse -File) {
    $rel = $f.FullName.Substring($src.Length + 1)
    if ($rel -ieq 'module.ini') { continue }
    $dst = Join-Path $Game $rel
    $new = (Get-FileHash -LiteralPath $f.FullName -Algorithm SHA256).Hash
    if (-not (Test-Path -LiteralPath $dst)) {
        [pscustomobject]@{ state = 'new'; file = $rel; size = $f.Length; gameSize = $null; sha256 = $new; gameSha256 = $null }
    } else {
        $old = (Get-FileHash -LiteralPath $dst -Algorithm SHA256).Hash
        if ($new -ne $old) {
            [pscustomobject]@{ state = 'changed'; file = $rel; size = $f.Length; gameSize = (Get-Item -LiteralPath $dst).Length; sha256 = $new; gameSha256 = $old }
        }
    }
}
$rows = @($rows | Sort-Object state, file)
foreach ($r in $rows) {
    $tag = if ($r.state -eq 'new') { '새 파일' } else { '바뀜' }
    '{0}  {1}  ({2} -> {3} 바이트)' -f $tag, $r.file, $r.gameSize, $r.size
}
'바뀔 파일 {0}개 (새 파일 {1}개)' -f $rows.Count, @($rows | Where-Object state -eq 'new').Count
if ($Json) { $rows | ConvertTo-Json -Depth 3 | Set-Content -LiteralPath $Json -Encoding utf8 }
