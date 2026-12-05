# 설치: install_plan.ps1과 같은 기준으로 바뀔 파일을 구해, 게임 쪽의 지금 판을 백업 폴더에 복사한 뒤 빌드의 파일로 바꾼다.
# 사용자 확인을 받은 뒤에만 돌린다(CLAUDE.md 3-3). 게임이 켜져 있으면 멈춘다.
# 사용: pwsh -NoProfile -File tools\install_apply.ps1 -Build "<빌드 폴더>" -Backup "E:\Toybox's\MBB Toybox\backup\<작업>_<YYYY-MM-DD>"
# 복구: 백업 폴더의 module\ 아래 파일을 게임 모듈 폴더의 같은 자리에 되돌려 복사한다(새 파일은 manifest.json의 state가 new인 것을 지운다).
param(
    [Parameter(Mandatory)][string]$Build,
    [Parameter(Mandatory)][string]$Backup,
    [string]$Game = 'E:\SteamLibrary\steamapps\common\MountBlade Warband\Modules\Prophesy of Pendor Complete'
)
$ErrorActionPreference = 'Stop'
[Console]::OutputEncoding = [System.Text.Encoding]::UTF8
if (Get-Process -Name 'mb_warband*' -ErrorAction SilentlyContinue) { throw '게임이 실행 중이다. 끄고 다시 돌린다.' }
$src = Join-Path $Build 'module'
if (-not (Test-Path -LiteralPath $src)) { throw "module 폴더 없음: $src" }
if (-not (Test-Path -LiteralPath $Game)) { throw "게임 모듈 폴더 없음: $Game" }
if (Test-Path -LiteralPath $Backup) { throw "백업 폴더가 이미 있다(덮어쓰지 않는다): $Backup" }

$plan = foreach ($f in Get-ChildItem -LiteralPath $src -Recurse -File) {
    $rel = $f.FullName.Substring($src.Length + 1)
    if ($rel -ieq 'module.ini') { continue }
    $dst = Join-Path $Game $rel
    $new = (Get-FileHash -LiteralPath $f.FullName -Algorithm SHA256).Hash
    if (-not (Test-Path -LiteralPath $dst)) {
        [pscustomobject]@{ state = 'new'; file = $rel; sha256 = $new; gameSha256 = $null }
    } else {
        $old = (Get-FileHash -LiteralPath $dst -Algorithm SHA256).Hash
        if ($new -ne $old) { [pscustomobject]@{ state = 'changed'; file = $rel; sha256 = $new; gameSha256 = $old } }
    }
}
$plan = @($plan | Sort-Object state, file)
if ($plan.Count -eq 0) { '바뀔 파일 없음. 아무것도 하지 않았다.'; exit 0 }

# 1. 백업(게임 쪽의 지금 판)
$bmod = Join-Path $Backup 'module'
New-Item -ItemType Directory -Force -Path $bmod | Out-Null
foreach ($r in $plan | Where-Object state -eq 'changed') {
    $to = Join-Path $bmod $r.file
    New-Item -ItemType Directory -Force -Path (Split-Path -Parent $to) | Out-Null
    Copy-Item -LiteralPath (Join-Path $Game $r.file) -Destination $to
    if ((Get-FileHash -LiteralPath $to -Algorithm SHA256).Hash -ne $r.gameSha256) { throw "백업 해시 불일치: $($r.file)" }
}
[pscustomobject]@{ build = $Build; game = $Game; time = (Get-Date -Format 'yyyy-MM-dd HH:mm:ss'); files = $plan } |
    ConvertTo-Json -Depth 4 | Set-Content -LiteralPath (Join-Path $Backup 'manifest.json') -Encoding utf8
'백업 {0}개 -> {1}' -f @($plan | Where-Object state -eq 'changed').Count, $bmod

# 2. 복사
foreach ($r in $plan) {
    $to = Join-Path $Game $r.file
    New-Item -ItemType Directory -Force -Path (Split-Path -Parent $to) | Out-Null
    Copy-Item -LiteralPath (Join-Path $src $r.file) -Destination $to -Force
}

# 3. 확인
$bad = @($plan | Where-Object { (Get-FileHash -LiteralPath (Join-Path $Game $_.file) -Algorithm SHA256).Hash -ne $_.sha256 })
if ($bad.Count) { throw "설치 뒤 해시 불일치: $($bad.file -join ', ')" }
'설치 {0}개, 해시 확인 통과' -f $plan.Count
