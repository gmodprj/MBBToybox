<#
단일 통합 모듈 빌드: Prophesy of Pendor 3.9.5 + 영문 폰트 + PoP Optimized Textures
  + Al-Aziz + Immersive Pendor (I, 우선)  ⊕  Pendor Enhanced + A안 위키 트윅 11개 (U)
결과: Modules\Prophesy of Pendor Complete (이 폴더 하나만 게임 폴더에 생성)
중간 산출물: <저장소>\build\ (git 제외). 입력 원본: <저장소>\download\ 의 받은 압축 파일.
사용: pwsh -File tools\build_complete.ps1 [-Dst <모듈 폴더>] [-NoOverlay]
build\pandol_overlay가 있으면 마지막에 한글화·pandol 이관 오버레이를 적용한다(개인용, git 제외). -NoOverlay는 이 단계를 건너뛴다.
#>
param([string]$Dst = "E:\SteamLibrary\steamapps\common\MountBlade Warband\Modules\Prophesy of Pendor Complete", [switch]$NoOverlay)
$ErrorActionPreference = 'Stop'
$repoRoot = Split-Path $PSScriptRoot -Parent
$buildRoot = Join-Path $repoRoot 'build'
$dlRoot = Join-Path $repoRoot 'download'
$wsRoot = "E:\SteamLibrary\steamapps\workshop\content\48700\875202420"
$toolDir = Join-Path $PSScriptRoot 'wbmerge'
function Step($m) { Write-Output "`n=== $m" }
function Need($ok, $m) { if (-not $ok) { throw "중단: $m" } }
function Copy-Tree($from, $to) {
  robocopy $from $to /E /COPY:DAT /R:1 /W:1 /NFL /NDL /NJH /NJS /NP /MT:8 | Out-Null
  Need ($LASTEXITCODE -lt 8) "robocopy 실패 $from -> $to (코드 $LASTEXITCODE)"
}
function Invoke-PyTool([string[]]$argList) {
  # 주의: 함수 이름을 'Py'로 하면 대소문자 무시로 py 명령 대신 자기 자신을 불러 무한 재귀가 된다
  & py.exe -I -X utf8 @argList
  Need ($LASTEXITCODE -eq 0) "py 실패: $($argList[0])"
}

Need (-not (Test-Path $Dst)) "대상 모듈 폴더가 이미 있음: $Dst"
Need (Test-Path "$wsRoot\module.ini") '워크숍 PoP 원본 없음'

Step '1. 입력 압축 해제 (download\ → build\src\)'
$srcRoot = Join-Path $buildRoot 'src'
if (Test-Path $srcRoot) { Remove-Item $srcRoot -Recurse -Force }
$archives = [ordered]@{
  aziz = 'The Complete Arsenal of Al-Aziz v1.5-*.zip'; immersive = 'ImmersivePendor 6794 0.45b*.zip'
  enhanced = 'Pendor-Enhanced-Tweaks.7z'; popot = 'Prophesy of Pendor v3-9-5 Optimized Textures-*.zip'
  patch = 'Prophesy of Pendor Unofficial Patch v2.2-*.7z'
}
foreach ($key in $archives.Keys) {
  $arc = Get-ChildItem $dlRoot -Filter $archives[$key] | Select-Object -First 1
  Need ($null -ne $arc) "압축 파일 없음: $($archives[$key])"
  $outDir = Join-Path $srcRoot $key; New-Item -ItemType Directory -Force $outDir | Out-Null
  tar -xf $arc.FullName -C $outDir; Need ($LASTEXITCODE -eq 0) "압축 해제 실패 $($arc.Name)"
  Write-Output ("  {0,-10} {1} ({2} files)" -f $key, $arc.Name, (Get-ChildItem $outDir -Recurse -File).Count)
}
$fontDir = "$wsRoot\_README_POP\OPTIONAL_FONT_ENG"
$popotDir = Join-Path $srcRoot 'popot\Optimized Textures'
$immDir = Join-Path $srcRoot 'immersive\0.45'
$whistle = Get-ChildItem (Join-Path $srcRoot 'patch') -Recurse -Filter 'horse_whistle.ogg' | Select-Object -First 1
Need (Test-Path $popotDir) '최적화 텍스처 폴더 구조 다름'
Need (Test-Path $immDir) 'Immersive 0.45 폴더 구조 다름'
Need ($null -ne $whistle) 'horse_whistle.ogg 없음'

function Stage-Base($dir) {
  if (Test-Path $dir) { Remove-Item $dir -Recurse -Force }
  Copy-Tree $wsRoot $dir
  Copy-Item "$fontDir\Data\font_data.xml" "$dir\Data\font_data.xml" -Force
  Copy-Item "$fontDir\Textures\font.dds" "$dir\Textures\font.dds" -Force
  Copy-Tree $popotDir "$dir\Textures"
  Remove-Item "$dir\Textures\Readme.txt" -ErrorAction SilentlyContinue
}

Step '2. I 조립: 원본 → 폰트 → 최적화 텍스처 → Al-Aziz → Immersive (공식 순서)'
$stageI = Join-Path $buildRoot 'I'
Stage-Base $stageI
Copy-Tree (Join-Path $srcRoot 'aziz') $stageI
Copy-Tree $immDir $stageI
Remove-Item "$stageI\README.txt" -ErrorAction SilentlyContinue

Step '3. U 조립: 원본 → 폰트 → 최적화 텍스처 → Pendor Enhanced → 위키 트윅 11개 + 휘파람 소리'
$stageU = Join-Path $buildRoot 'U'
Stage-Base $stageU
Copy-Tree (Join-Path $srcRoot 'enhanced') $stageU
Remove-Item "$stageU\README.md" -ErrorAction SilentlyContinue
& (Join-Path $PSScriptRoot 'port.ps1') -SrcDir $stageU -OutDir $stageU | Select-String '사전 확인|사후 확인|완료'
Move-Item "$stageU\port_log.txt" (Join-Path $buildRoot 'port_log.txt') -Force
Copy-Item $whistle.FullName "$stageU\Sounds\horse_whistle.ogg" -Force

Step '4. txt 3-way 병합 (B=워크숍 원본, I 우선)'
$txtOut = Join-Path $buildRoot 'txt'
if (Test-Path $txtOut) { Remove-Item $txtOut -Recurse -Force }
Invoke-PyTool @("$toolDir\merge.py", $txtOut, $stageU, $stageI, $wsRoot)

Step '4b. 후처리 고정 수정 (원본 서브모드 문제 보정, postfix.py)'
Invoke-PyTool @("$toolDir\postfix.py", $txtOut)

Step '5. 병합 결과 검증 (정적 + 의미 보존)'
Invoke-PyTool @("$toolDir\validate.py", $txtOut)
Invoke-PyTool @("$toolDir\test_semantic.py", $wsRoot, $stageI, $stageU, $txtOut)

Step '6. 모듈 조립 (I 자산 + U 자산 3-way + 병합 txt + module.ini 3-way)'
Invoke-PyTool @("$toolDir\assets.py", $txtOut, $Dst, $stageI, $stageU, $popotDir, (Join-Path $buildRoot 'assets_log.json'))
Copy-Item "$txtOut\merge_log.json" (Join-Path $buildRoot 'merge_log.json') -Force
Remove-Item "$Dst\merge_log.json" -ErrorAction SilentlyContinue

Step '7. 최종 모듈 검증'
Invoke-PyTool @("$toolDir\validate.py", $Dst)
$missing = @()
foreach ($ln in Get-Content "$Dst\module.ini") {
  $s = ($ln -split '#', 2)[0].Trim()
  if ($s -match '^load_mod_resource\s*=\s*(\S+)') { if (-not (Test-Path -LiteralPath "$Dst\Resource\$($matches[1]).brf")) { $missing += "mod:$($matches[1])" } }
  elseif ($s -match '^load_resource\s*=\s*(\S+)') { if (-not (Test-Path -LiteralPath "E:\SteamLibrary\steamapps\common\MountBlade Warband\CommonRes\$($matches[1]).brf")) { $missing += "common:$($matches[1])" } }
}
Need ($missing.Count -eq 0) "module.ini 리소스 누락: $($missing -join ', ')"
Write-Output "  리소스 참조 누락 0"

$overlay = Join-Path $buildRoot 'pandol_overlay'
if ($NoOverlay) {
  Step '8. 한글화·pandol 이관 오버레이: 건너뜀 (-NoOverlay)'
} elseif (Test-Path -LiteralPath (Join-Path $overlay 'overlay_manifest.json')) {
  Step '8. 한글화·pandol 이관 오버레이 적용'
  Invoke-PyTool @("$toolDir\overlay.py", 'apply', $Dst, $overlay)
  Invoke-PyTool @("$toolDir\validate.py", $Dst)
} else {
  Step '8. 한글화·pandol 이관 오버레이: 없음 (기본 통합 모듈만 빌드)'
}
$files = Get-ChildItem $Dst -Recurse -File
Write-Output ("  완료: {0} — 파일 {1}개, {2:N0} MB" -f $Dst, $files.Count, (($files | Measure-Object Length -Sum).Sum / 1MB))
