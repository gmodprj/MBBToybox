<#
단일 통합 모듈 빌드: Prophesy of Pendor 3.9.5 + 영문 폰트 + PoP Optimized Textures
  + Al-Aziz + Immersive Pendor (I, 우선)  ⊕  Pendor Enhanced + A안 위키 트윅 11개 (U)
결과: Modules\Prophesy of Pendor Complete (이 폴더 하나만 게임 폴더에 생성)
중간 산출물: <저장소>\build\ (git 제외). 입력 원본: <저장소>\download\ 의 받은 압축 파일.
공용 중간 폴더 build\src·I·U·txt와 build\*_build를 -Dst와 무관하게 지우고 다시 쓴다. build\txt는 체인(chain.py) 입력이다. 두 벌을 겹쳐 돌리지 않는다.
사용: pwsh -File tools\build_complete.ps1 [-Dst <모듈 폴더>] [-NoOverlay] [-NoPctf] [-NoTweaks] [-NoUis] [-NoQualisStack] [-NoOso] [-NoOmcs] [-NoDfes] [-NoRtc] [-NoDpl] [-NoSai] [-NoNfr] [-NoPsos]
-NoOverlay와 -NoTweaks는 지금 지원하지 않는다: 주면 빌드를 시작하기 전에 오류로 끝난다(14단계 고정 수정의 기준선이 두 단계가 든 빌드다).
build\pandol_overlay가 있으면 8단계에서 한글화·pandol 이관 오버레이를 적용한다(개인용, git 제외). -NoOverlay는 8단계 이후를 모두 건너뛴다.
9단계에서 PCTF 생성기(tools\pctf\core_patch.py)를 적용한다. -NoPctf는 9단계를 건너뛴다(PCTF 미적용 원본이 필요할 때).
10단계에서 tools\wbmerge\features_selected.txt에 적은 pandol 기능을 이식한다(비어 있으면 그대로).
11단계에서 tools\wbmerge\tweaks_selected.txt에 적은 Pendor Tweaks 설정 틀을 붙인다. 목록을 비우거나 -NoTweaks로 11단계를 빼는 빌드는 지금 지원하지 않는다
  (14단계 FIX-4의 기준선 var_baseline.txt에 ptw_ 변수 80개가 들어 있어 멈추고, 변수 번호가 당겨져 기존 세이브와 맞지 않는다. docs\pendor-tweaks-design.md 6절).
12단계에서 Universal Item Shop(야영 → 행동 → 모드 기능 → 전체 아이템 상점, docs\uis-design.md)을 붙인다. -NoUis는 12단계를 건너뛴다.
14단계에서 모든 단계 뒤 고정 수정(tools\wbmerge\latefix.py: FIX-3 참수 머리 소품 물리 제거, FIX-4 전역 변수 배치 이전, FIX-5 번역 csv 고침, FIX-6 공세 알림 문구)을 한다.
15단계에서 쿠알리스 보석 주머니(tools\wbmerge\qualis_stack.py, docs\qualis-stack-design.md)를 붙인다. -NoQualisStack은 15단계를 건너뛴다.
16단계에서 기사단 요새 통합 운영(OSO, tools\wbmerge\oso_patch.py, docs\oso\)을 붙인다. -NoOso는 16단계를 건너뛴다.
17단계에서 기사단 군사 지휘(OMCS, tools\wbmerge\omcs_patch.py, docs\omcs\)를 붙인다. -NoOmcs는 17단계를 건너뛴다.
18단계에서 중립 세력 국가화(DFES, tools\wbmerge\dfes_patch.py, docs\dfes\)를 붙인다. -NoDfes는 18단계를 건너뛴다.
19단계에서 전장 지휘(RTC, tools\wbmerge\rtc_patch.py, docs\rtc\)를 붙인다. -NoRtc는 19단계를 건너뛴다.
20단계에서 외교(DPL, tools\wbmerge\dpl_patch.py, docs\dpl\)를 붙인다. -NoDpl은 20단계를 건너뛴다(19단계를 건너뛰면 20단계도 건너뛴다).
21단계에서 야영 '행동을 취하기' 메뉴를 하위 메뉴 둘로 정리한다(tools\wbmerge\camp_menu.py). 늘 돈다.
22단계에서 병사 AI 개선(SAI, tools\wbmerge\sai_patch.py, docs\sai\)을 붙인다. -NoSai는 22단계를 건너뛴다(19·20단계를 건너뛰면 22단계도 건너뛴다).
23단계에서 중립 국가 지위·모집(NFR, tools\wbmerge\nfr_patch.py, docs\nfr\)을 붙인다. -NoNfr은 23단계를 건너뛴다(앞 단계 16~22 가운데 하나를 건너뛰면 23단계도 건너뛴다).
24단계에서 도시 메뉴와 야영 모드 기능 메뉴의 자체 줄을 하위 메뉴로 묶는다(tools\wbmerge\menu_group.py). 늘 돈다.
25단계에서 공성전 맵을 바꾼다(PSOS, tools\wbmerge\psos_patch.py, docs\psos\). 받은 맵(download\scenes)이 있어야 하고, 없으면 -NoPsos로 건너뛴다.
  (FIX-4 표식 변수 pf_var_layout_v2는 14단계 시점의 변수 목록 끝(1774번으로 고정)이어야 기존 세이브에서 번호가 그대로라, 새 변수를 붙이는 생성기는 14단계 뒤에 둔다.
   15단계부터 끝 단계까지(변수를 더하는 단계)가 그 뒤에 변수를 붙이므로 최종 목록에서는 표식이 끝이 아니다)
오버레이는 PCTF 미적용 상태를 기준으로 저장한다. 오버레이를 다시 저장할 때는 -NoPctf 빌드와 비교한다.
#>
param([string]$Dst = "E:\SteamLibrary\steamapps\common\MountBlade Warband\Modules\Prophesy of Pendor Complete", [switch]$NoOverlay, [switch]$NoPctf, [switch]$NoTweaks, [switch]$NoUis, [switch]$NoQualisStack, [switch]$NoOso, [switch]$NoOmcs, [switch]$NoDfes, [switch]$NoRtc, [switch]$NoDpl, [switch]$NoSai, [switch]$NoNfr, [switch]$NoPsos)
$ErrorActionPreference = 'Stop'
if (Test-Path -LiteralPath (Join-Path $Dst 'Resource\rtc_snow_probe.brf')) {
  throw 'F10 지면 적용본입니다. 별도 -Dst에 B4를 만든 뒤 인계 문서의 지면 적용 절차를 따르세요.'
}
# 14단계(latefix.py)의 기준선은 오버레이와 Pendor Tweaks가 든 빌드다. 두 단계를 빼면 14단계에서 뜻 모를 중단이 나므로 아무것도 만들기 전에 멈춘다(수정 지시서 5 BLD-C02)
if ($NoOverlay -or $NoTweaks) { throw '중단: 이 스위치는 14단계(후기 고정 수정)의 기준선 때문에 지원하지 않는다 (-NoOverlay, -NoTweaks)' }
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

Write-Output '공용 중간 폴더 build\src·I·U·txt와 build\*_build를 -Dst와 무관하게 지우고 다시 쓴다. build\txt는 체인(chain.py) 입력이다. 두 벌을 겹쳐 돌리지 않는다.'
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

# 9단계부터는 생성기 패치. 각 생성기는 앞 단계까지 만든 모듈 txt를 입력으로 받아 build\ 아래에 결과를 쓰고,
# 바뀐 txt만 모듈로 복사한다. 순서: 기본 모듈 → 오버레이 → PCTF → (이후 pandol 기능 패치)
function Invoke-TxtPatch([string]$name, [string]$script, [string]$outName, [switch]$AllowNoChange, [string[]]$Extra = @()) {
  $out = Join-Path $buildRoot $outName
  if (Test-Path $out) { Remove-Item $out -Recurse -Force }
  Invoke-PyTool (@($script, $Dst, $out) + $Extra)
  $n = 0
  foreach ($f in Get-ChildItem $out -Filter '*.txt') {
    $cur = Join-Path $Dst $f.Name
    if (-not (Test-Path -LiteralPath $cur) -or (Get-FileHash $cur).Hash -ne (Get-FileHash $f.FullName).Hash) {
      Copy-Item $f.FullName $cur -Force; $n++; Write-Output "  $name 반영: $($f.Name)"
    }
  }
  # 생성기가 module.ini를 쓰면(11단계 build 설정) 함께 반영한다
  $ini = Join-Path $out 'module.ini'
  if ((Test-Path -LiteralPath $ini) -and (Get-FileHash -LiteralPath $ini).Hash -ne (Get-FileHash -LiteralPath (Join-Path $Dst 'module.ini')).Hash) {
    Copy-Item -LiteralPath $ini (Join-Path $Dst 'module.ini') -Force; $n++; Write-Output "  $name 반영: module.ini"
  }
  # 출력 루트의 다른 ini(19단계의 module_controls_template.ini)도 옮긴다. 체인의 overlay_files와 범위가 같아야 한다(2차 BLD-C01)
  foreach ($f in Get-ChildItem $out -Filter '*.ini' | Where-Object Name -ne 'module.ini') {
    $cur = Join-Path $Dst $f.Name
    if (-not (Test-Path -LiteralPath $cur) -or (Get-FileHash -LiteralPath $cur).Hash -ne (Get-FileHash -LiteralPath $f.FullName).Hash) {
      Copy-Item -LiteralPath $f.FullName $cur -Force; $n++; Write-Output "  $name 반영: $($f.Name)"
    }
  }
  $lang = Join-Path $out 'languages'
  if (Test-Path $lang) {
    foreach ($f in Get-ChildItem $lang -Recurse -File) {
      $rel = $f.FullName.Substring($out.Length + 1); $cur = Join-Path $Dst $rel
      if (-not (Test-Path -LiteralPath $cur) -or (Get-FileHash -LiteralPath $cur).Hash -ne (Get-FileHash -LiteralPath $f.FullName).Hash) {
        Copy-Item -LiteralPath $f.FullName $cur -Force; $n++; Write-Output "  $name 반영: $rel"
      }
    }
  }
  if ($n -eq 0 -and $AllowNoChange) { Write-Output "  $name 바뀐 파일 없음"; return }
  Need ($n -gt 0) "$name 패치가 아무 파일도 바꾸지 않음"
  Invoke-PyTool @("$toolDir\validate.py", $Dst)
}
if (-not $NoOverlay) {
  # 2026-12-01 화면 아이콘(PCTF·OSO·OMCS): meshes.txt 끝에 76개(ic_ui 64 + ic_od 12), Resource\ic_ui.brf·ic_od.brf, Textures\ic_ui.dds·ic_od.dds, module.ini 두 줄. 9단계보다 먼저
  Step '8b. 화면 아이콘 (tools\wbmerge\ui_icons.py)'
  $iout = Join-Path $buildRoot 'ui_icons_build'
  Invoke-PyTool @("$toolDir\ui_icons.py", $Dst, $iout)
  # ui_icons.py가 만드는 것 전부(최종 검수 BLD-C01: module.ini가 부르는 ic_od의 BRF·텍스처가 빠져 있었다)
  foreach ($f in 'meshes.txt', 'module.ini', 'Resource\ic_ui.brf', 'Textures\ic_ui.dds', 'Resource\ic_od.brf', 'Textures\ic_od.dds') { Copy-Item (Join-Path $iout $f) (Join-Path $Dst $f) -Force }
}
if ($NoOverlay -or $NoPctf) {
  Step '9. PCTF(커스텀 병종 트리): 건너뜀'
} else {
  Step '9. PCTF(커스텀 병종 트리) 생성기 적용'
  Invoke-TxtPatch 'PCTF' (Join-Path $repoRoot 'tools\pctf\core_patch.py') 'pctf_build'
}
if ($NoOverlay) {
  Step '10. pandol 기능 이식: 건너뜀'
} else {
  Step '10. pandol 기능 이식 (tools\wbmerge\features_selected.txt)'
  # 새 변수·단순 트리거는 tools\wbmerge\features_layout.json 끝에만 더한다(세이브 호환). 바뀌면 커밋할 것
  Invoke-TxtPatch 'pandol 기능' "$toolDir\port_features.py" 'features_build' -AllowNoChange -Extra @('--update-layout')
}
if ($NoOverlay) {
  Step '10b. pandol 스킨 머리 모양: 건너뜀'
} else {
  # 2026-11-28: pretty_woman 머리 모양 20 -> 58(pandol 순서, 기존 번호 유지). 메시는 새 BRF pandol_port_meshes_hair로
  Step '10b. pandol 스킨 머리 모양 (tools\wbmerge\port_skin_hair.py)'
  $hout = Join-Path $buildRoot 'skinhair_build'
  if (Test-Path $hout) { Remove-Item $hout -Recurse -Force }
  Invoke-PyTool @("$toolDir\port_skin_hair.py", $Dst, $hout)
  if (Test-Path (Join-Path $hout 'skins.txt')) {
    Copy-Item (Join-Path $hout 'skins.txt') (Join-Path $Dst 'skins.txt') -Force
    Copy-Item (Join-Path $hout 'module.ini') (Join-Path $Dst 'module.ini') -Force
    foreach ($sub in 'Resource', 'Textures') {
      $from = Join-Path $hout $sub
      if (Test-Path $from) {
        foreach ($f in Get-ChildItem $from -File) {
          $to = Join-Path (Join-Path $Dst $sub) $f.Name
          Need (-not (Test-Path -LiteralPath $to)) "스킨 머리 리소스 이름이 이미 있음: $to"
          Copy-Item -LiteralPath $f.FullName $to
        }
      }
    }
    Write-Output '  스킨 머리 반영: skins.txt, module.ini, 새 리소스'
    Invoke-PyTool @("$toolDir\validate.py", $Dst)
  }
}
if ($NoOverlay -or $NoTweaks) {
  Step '11. Pendor Tweaks: 건너뜀'
} else {
  Step '11. Pendor Tweaks (tools\wbmerge\tweaks_selected.txt)'
  # 새 변수는 tools\wbmerge\tweaks_layout.json 끝에만 더한다(세이브 호환). 바뀌면 커밋할 것
  Invoke-TxtPatch 'Pendor Tweaks' "$toolDir\ptw_tweaks.py" 'tweaks_build' -AllowNoChange -Extra @('--update-layout')
}
if ($NoOverlay -or $NoUis) {
  Step '12. Universal Item Shop: 건너뜀'
} else {
  Step '12. Universal Item Shop (전체 아이템 상점, 새 변수·트리거 없음)'
  Invoke-TxtPatch 'UIS' "$toolDir\uis_patch.py" 'uis_build'
}
if ($NoOverlay) {
  Step '13. 한국어 언어(ko) 폴더: 건너뜀'
} else {
  # 게임 언어가 en이면 엔진이 UI 문구에 내장 영어를 써서 번역이 안 나온다(2026-11-26 실측). 한국어 csv가 든 languages\en을
  # languages\ko로 그대로 복사하고, 게임 언어를 ko로 둔다(본체 languages\ko는 tools\l10n\root_ui.py, HANDOFF 1절 '게임 언어' 행).
  Step '13. 한국어 언어(ko) 폴더 (languages\en → languages\ko 복사)'
  $en = Join-Path $Dst 'languages\en'; $ko = Join-Path $Dst 'languages\ko'
  Need (Test-Path $en) "languages\en 없음: $en"
  if (Test-Path $ko) { Remove-Item $ko -Recurse -Force }
  New-Item -ItemType Directory -Force $ko | Out-Null
  Copy-Item (Join-Path $en '*.csv') $ko
  Write-Output ("  ko csv {0}개" -f (Get-ChildItem $ko -Filter *.csv).Count)
}
# 모든 단계 뒤 고정 수정(오버레이가 scripts.txt를 통째로 바꾸므로 4b 후처리에 둘 수 없는 것). 2026-11-28 FIX-3 참수 머리 물리 크래시
Step '14. 후기 고정 수정 (tools\wbmerge\latefix.py)'
Invoke-PyTool @("$toolDir\latefix.py", $Dst)
Invoke-PyTool @("$toolDir\validate.py", $Dst)
if ($NoOverlay -or $NoQualisStack) {
  Step '15. 쿠알리스 보석 주머니: 건너뜀'
} else {
  # 새 변수는 tools\wbmerge\qualis_layout.json의 base(1900) 뒤에만 더한다(세이브 호환). 바뀌면 커밋할 것.
  # 14단계 FIX-4 표식(pf_var_layout_v2, 변수 목록 끝)보다 뒤에 붙여야 기존 세이브에서 표식 번호가 그대로다
  Step '15. 쿠알리스 보석 주머니 (tools\wbmerge\qualis_stack.py)'
  Invoke-TxtPatch '보석 주머니' "$toolDir\qualis_stack.py" 'qualis_build' -Extra @('--update-layout')
}
if ($NoOverlay -or $NoOso) {
  Step '16. 기사단 요새 통합 운영(OSO): 건너뜀'
} else {
  # 새 변수는 tools\wbmerge\oso_layout.json의 base(2000) 뒤에만, 새 병종 trp_oso_store_1~3은 병종 목록 끝에(세이브 호환). 바뀌면 커밋할 것.
  Step '16. 기사단 요새 통합 운영 (tools\wbmerge\oso_patch.py)'
  Invoke-TxtPatch 'OSO' "$toolDir\oso_patch.py" 'oso_build' -Extra @('--update-layout')
  # A122 목록 줄 버튼 메시(Resource\oso_ui.brf, module.ini 한 줄)
  $mout = Join-Path $buildRoot 'oso_mesh_build'
  Invoke-PyTool @("$toolDir\oso_meshes.py", $Dst, $mout)
  Copy-Item (Join-Path $mout 'Resource\oso_ui.brf') (Join-Path $Dst 'Resource\oso_ui.brf') -Force
  Copy-Item (Join-Path $mout 'module.ini') (Join-Path $Dst 'module.ini') -Force
}
if ($NoOverlay -or $NoOso -or $NoOmcs) {
  Step '17. 기사단 군사 지휘(OMCS): 건너뜀'
} else {
  # 지휘관 병종은 목록 끝 3124~3188, 변수는 omcs_layout.json의 base(2400) 뒤(세이브 호환). 영주 구간 사용처는 omcs_ranges.json과 같아야 한다
  Step '17. 기사단 군사 지휘 (tools\wbmerge\omcs_patch.py)'
  Invoke-TxtPatch 'OMCS' "$toolDir\omcs_patch.py" 'omcs_build' -Extra @('--update-layout')
}
if ($NoOverlay -or $NoOso -or $NoOmcs -or $NoDfes) {
  Step '18. 중립 세력 국가화(DFES): 건너뜀'
} else {
  # 새 병종은 목록 끝 3189~3241, 변수 base 2700(세이브 호환). 구간 사용처는 dfes_ranges.json과 같아야 한다
  Step '18. 중립 세력 국가화 (tools\wbmerge\dfes_patch.py)'
  Invoke-TxtPatch 'DFES' "$toolDir\dfes_patch.py" 'dfes_build'
  foreach ($f in 'Resource\ic_dfes.brf', 'Textures\ic_dfes.dds') { Copy-Item (Join-Path $buildRoot "dfes_build\$f") (Join-Path $Dst $f) -Force }
}
if ($NoOverlay -or $NoOso -or $NoOmcs -or $NoDfes -or $NoRtc) {
  Step '19. 전장 지휘(RTC): 건너뜀'
} else {
  # 변수 base 2800(세이브 호환). 전투 템플릿 9곳 끝에 트리거, 모드 옵션에 버튼. 켜기·끄기는 세이브 밖 rtcconfig.json
  Step '19. 전장 지휘 (tools\wbmerge\rtc_patch.py)'
  Invoke-TxtPatch '전장 지휘' "$toolDir\rtc_patch.py" 'rtc_build'
  foreach ($f in 'Resource\ic_rtc.brf', 'Textures\ic_rtc.dds') { Copy-Item (Join-Path $buildRoot "rtc_build\$f") (Join-Path $Dst $f) -Force }      # 부대 카드의 병과 그림
}
if ($NoOverlay -or $NoOso -or $NoOmcs -or $NoDfes -or $NoRtc -or $NoDpl) {
  Step '20. 외교(DPL): 건너뜀'
} else {
  # 새 병종은 목록 끝 3243~3383(새 영웅 20, 예비 영주 120, 보관 1), 파티 틀 20, 변수 base 3000(세이브 호환). 구간 사용처는 dpl_ranges.json과 같아야 한다
  Step '20. 외교 (tools\wbmerge\dpl_patch.py)'
  Invoke-TxtPatch '외교' "$toolDir\dpl_patch.py" 'dpl_build'
}
# 2026-12-07 야영 '행동을 취하기' 메뉴 정리: 이름·깃발·복장과 모드 기능을 하위 메뉴 둘(메뉴 목록 끝)로 옮긴다. 빠진 모드의 선택지는 건너뛴다
Step '21. 야영 행동 메뉴 정리 (tools\wbmerge\camp_menu.py)'
Invoke-TxtPatch '메뉴 정리' "$toolDir\camp_menu.py" 'menu_build'
if ($NoOverlay -or $NoOso -or $NoOmcs -or $NoDfes -or $NoRtc -or $NoDpl -or $NoSai) {
  Step '22. 병사 AI 개선(SAI): 건너뜀'
} else {
  # 2026-12-08 변수 base 3100(세이브 호환). 전투 템플릿 9곳 끝에 트리거, pandol 사격 AI·무기 교체와 공성탑 배정 트리거 조건, 모드 옵션에 버튼
  Step '22. 병사 AI 개선 (tools\wbmerge\sai_patch.py)'
  Invoke-TxtPatch '병사 AI' "$toolDir\sai_patch.py" 'sai_build'
}
if ($NoOverlay -or $NoOso -or $NoOmcs -or $NoDfes -or $NoRtc -or $NoDpl -or $NoSai -or $NoNfr) {
  Step '23. 중립 국가 지위·모집(NFR): 건너뜀'
} else {
  # 2026-12-09 변수 base 3200(세이브 호환). 보관 병종 1·부대 틀 78·화면 4·메뉴 1·대화 2는 목록 끝에, 원본 스크립트 6곳·메뉴 머리 2곳·선택지 3곳에 갈고리
  Step '23. 중립 국가 지위·모집 (tools\wbmerge\nfr_patch.py)'
  Invoke-TxtPatch '중립 국가 모집' "$toolDir\nfr_patch.py" 'nfr_build'
}
Step '24. 메뉴 묶기 (tools\wbmerge\menu_group.py)'
Invoke-TxtPatch '메뉴 묶기' "$toolDir\menu_group.py" 'group_build'
if ($NoPsos) {
  Step '25. 공성전 맵 교체(PSOS): 건너뜀'
} else {
  # 2026-12-14 장면 자리(번호)는 그대로 두고 내용만 바꾼다. txt·module.ini 말고 Data와 SceneObj도 옮긴다
  Step '25. 공성전 맵 교체 (tools\wbmerge\psos_patch.py)'
  Invoke-TxtPatch '공성전 맵' "$toolDir\psos_patch.py" 'psos_build'
  foreach ($d in 'Data', 'SceneObj') { Copy-Item (Join-Path $buildRoot "psos_build\$d\*") (Join-Path $Dst $d) -Force }
}
if (-not ($NoOso -or $NoOmcs)) {
  Step '26. 기사단 지도 깃발'
  Invoke-TxtPatch '기사단 깃발' "$toolDir\order_banners.py" 'order_banners_build'
  foreach ($d in 'Resource', 'Textures') {
    Copy-Item (Join-Path $buildRoot "order_banners_build\$d\*") (Join-Path $Dst $d) -Force
  }
}
Step '27. 야영지 기능별 정렬'
Invoke-TxtPatch '야영지 기능별 정렬' "$toolDir\camp_layout.py" 'camp_layout_build'
$files = Get-ChildItem $Dst -Recurse -File
Write-Output ("  완료: {0} — 파일 {1}개, {2:N0} MB" -f $Dst, $files.Count, (($files | Measure-Object Length -Sum).Sum / 1MB))
