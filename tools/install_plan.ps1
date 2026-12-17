# 설치 계획(읽기 전용): 체인 빌드의 module 폴더와 게임 모듈 폴더를 해시로 견줘 바뀔 파일과 게임에만 있는 파일을 나열한다. 아무것도 복사하지 않는다.
# 사용: pwsh -NoProfile -File tools\install_plan.ps1 -Build "E:\Toybox's\MBB Toybox\build\<폴더>" [-Game <게임 모듈 폴더>] [-Json <목록을 쓸 파일>]
# 체인 module.ini는 복사하지 않는다. 설치본의 기사단 자원 등록 누락만 따로 비교한다(HANDOFF.md 2절).
param(
    [Parameter(Mandatory)][string]$Build,
    [string]$Game = 'E:\SteamLibrary\steamapps\common\MountBlade Warband\Modules\Prophesy of Pendor Complete',
    [string]$Json
)
$ErrorActionPreference = 'Stop'
[Console]::OutputEncoding = [System.Text.Encoding]::UTF8
# 상대 경로를 주어도 절대 경로와 같은 결과가 나오게 먼저 푼다(없으면 여기서 오류, 2차 BLD-C03)
$Build = (Resolve-Path -LiteralPath $Build).Path; $Game = (Resolve-Path -LiteralPath $Game).Path
$src = Join-Path $Build 'module'
if (-not (Test-Path -LiteralPath $src)) { throw "module 폴더 없음: $src" }
if (-not (Test-Path -LiteralPath $Game)) { throw "게임 모듈 폴더 없음: $Game" }
$rows = foreach ($f in Get-ChildItem -LiteralPath $src -Recurse -File) {
    $rel = [IO.Path]::GetRelativePath($src, $f.FullName)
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
. "$PSScriptRoot/order_banner_ini.ps1"
$bannerIni = Get-OrderBannerIniChange $src $Game
$rows = @($rows | Sort-Object state, file)
if ($bannerIni) { $rows += $bannerIni.row }
foreach ($r in $rows) {
    $tag = if ($r.state -eq 'new') { '새 파일' } else { '바뀜' }
    '{0}  {1}  ({2} -> {3} 바이트)' -f $tag, $r.file, $r.gameSize, $r.size
}
'바뀔 파일 {0}개 (새 파일 {1}개)' -f $rows.Count, @($rows | Where-Object state -eq 'new').Count
# 게임 쪽에만 있는 파일(루트의 txt·ini와 languages 아래). 알리기만 하고 지우지 않는다(2차 BLD-C04)
$extra = @(Get-ChildItem -LiteralPath $Game -File | Where-Object { $_.Extension -in '.txt', '.ini' -and $_.Name -ine 'module.ini' })
$lang = Join-Path $Game 'languages'
if (Test-Path -LiteralPath $lang) { $extra += @(Get-ChildItem -LiteralPath $lang -Recurse -File) }
$only = @(foreach ($f in $extra) {
    $rel = [IO.Path]::GetRelativePath($Game, $f.FullName)
    if (-not (Test-Path -LiteralPath (Join-Path $src $rel))) {
        [pscustomobject]@{ state = 'gameOnly'; file = $rel; size = $null; gameSize = $f.Length; sha256 = $null; gameSha256 = $null }
    }
}) | Sort-Object file
$only = @($only)
foreach ($r in $only) { '게임에만 있음  {0}' -f $r.file }
'게임에만 있는 파일 {0}개(지우지 않는다)' -f $only.Count
if ($Json) { $rows + $only | ConvertTo-Json -Depth 3 | Set-Content -LiteralPath $Json -Encoding utf8 }
