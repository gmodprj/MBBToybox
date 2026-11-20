param([string]$OutDir, [string]$SrcDir = "E:\SteamLibrary\steamapps\common\MountBlade Warband\Modules\Prophesy of Pendor Unified")
# A안(비공식 패치) 전용 위키 트윅 11개를 Unified 모듈 파일에 이식한다.
# 모든 위치 검사가 통과해야만 OutDir에 결과 파일을 쓴다(실패 시 예외로 중단).
$ErrorActionPreference = 'Stop'
. "C:\Users\deepe\AppData\Local\Temp\claude\c4d082b6e5ee521e\dc6d8a75-ebcc-4a7c-84f4-6f3dc78d9b44\scratchpad\wikicode.ps1"
$dirU = $SrcDir
$dirBase = "E:\SteamLibrary\steamapps\workshop\content\48700\875202420"
$enc = [Text.Encoding]::GetEncoding(28591)   # Latin1: 바이트 그대로 보존
$log = New-Object System.Collections.Generic.List[string]
function Log($m) { $log.Add($m); Write-Output $m }
function Fail($m) { throw "검사 실패: $m" }

# ---------- 파일 로드 ----------
$files = @{}
foreach ($f in 'conversation.txt', 'mission_templates.txt', 'menus.txt', 'scripts.txt', 'quick_strings.txt', 'dialog_states.txt', 'variables.txt', 'sounds.txt', 'simple_triggers.txt') {
  $t = $enc.GetString([IO.File]::ReadAllBytes("$dirU\$f"))
  $files[$f] = New-Object System.Collections.Generic.List[string] (, [string[]]($t -split "`r`n"))
}
function L($f) { , $files[$f] }   # 리스트 참조를 그대로 반환(열거 방지)

# ---------- 공통 도우미 ----------
function Map-Ids([string]$text, [hashtable]$map) {
  if ($map.Count -eq 0) { return $text }
  $keys = ($map.Keys | ForEach-Object { [regex]::Escape($_) }) -join '|'
  return [regex]::Replace($text, "(?<![0-9-])($keys)(?![0-9])", { param($m) $map[$m.Value] })
}
function Map-Block($lines, $map) { , @($lines | ForEach-Object { Map-Ids $_ $map }) }
function Find-Lines($f, [scriptblock]$pred) { $r = @(); $ls = L $f; for ($i = 0; $i -lt $ls.Count; $i++) { if (& $pred $ls[$i]) { $r += $i } }; , $r }
function Count-Sub($f, [string]$p) { $n = 0; foreach ($x in (L $f)) { $n += ([regex]::Matches($x, [regex]::Escape($p))).Count }; $n }
function Replace-Once($f, [string]$old, [string]$new, $tag) {
  $c = Count-Sub $f $old; if ($c -ne 1) { Fail "$tag : '$($old.Substring(0,[math]::Min(60,$old.Length)))' 발생 $c 회 (1회여야 함)" }
  $ls = L $f; for ($i = 0; $i -lt $ls.Count; $i++) { if ($ls[$i].Contains($old)) { $ls[$i] = $ls[$i].Replace($old, $new); break } }
  Log "  [$tag] $f 치환 1회"
}
function Set-CounterLine($f, [int]$lineIdx, [int]$expect, [int]$delta, $tag) {
  $ls = L $f; $m = [regex]::Match($ls[$lineIdx], '^(\s*)(\d+)(\s*)$')
  if (-not $m.Success -or [int]$m.Groups[2].Value -ne $expect) { Fail "$tag : $f $($lineIdx+1)번째 줄 카운터가 '$($ls[$lineIdx])' (기대 $expect)" }
  $ls[$lineIdx] = $m.Groups[1].Value + ([int]$expect + $delta) + $m.Groups[3].Value
  Log "  [$tag] $f 카운터 $expect -> $($expect + $delta)"
}
function NonEmptyCount($f, [int]$skip) { @((L $f) | Select-Object -Skip $skip | Where-Object { $_.Trim().Length -gt 0 }).Count }
function Append-Lines($f, $newLines, $tag) {
  $ls = L $f; $k = $ls.Count; while ($k -gt 0 -and $ls[$k - 1].Trim().Length -eq 0) { $k-- }
  $ls.InsertRange($k, [string[]]$newLines); Log "  [$tag] $f 끝에 $(@($newLines).Count)줄 추가"
}
function TS([string]$s) { $s.TrimEnd() + ' ' }   # 컴파일 파일 형식: 줄 끝 공백 1칸

# ---------- mission_templates 섹션 도우미 ----------
function Get-Sec([string]$name) {
  $ls = L 'mission_templates.txt'
  for ($i = 0; $i -lt $ls.Count; $i++) { if ($ls[$i].StartsWith("$name ")) { break } }
  if ($i -ge $ls.Count) { Fail "섹션 없음 $name" }
  $n = [int]($ls[$i + 3].Trim().Split(' ')[0]); $c = $i + 3 + $n
  if ($ls[$c] -notmatch '^\s*\d+\s*$') { Fail "$name 트리거 카운터 위치 이상: '$($ls[$c])'" }
  $t = [int]$ls[$c].Trim(); $end = $c + 1 + $t
  if ($ls[$end].Trim().Length -ne 0) { Fail "$name 트리거 끝 다음 줄이 빈 줄이 아님" }
  return @{ hdr = $i; entry = $i + 3; nEntries = $n; counter = $c; nTrig = $t; start = $c + 1; end = $end }
}
function Sec-SetCount($s, [int]$newCount) { (L 'mission_templates.txt')[$s.counter] = "$newCount" }
function Sec-Insert([string]$name, $trigLines, [switch]$AtEnd, $tag) {
  $s = Get-Sec $name; $ls = L 'mission_templates.txt'; $pos = if ($AtEnd) { $s.end } else { $s.start }
  $ls.InsertRange($pos, [string[]]@($trigLines | ForEach-Object { TS $_ })); Sec-SetCount $s ($s.nTrig + @($trigLines).Count)
  Log "  [$tag] $name 트리거 $(@($trigLines).Count)개 $(if($AtEnd){'끝'}else{'앞'})에 추가 ($($s.nTrig) -> $($s.nTrig + @($trigLines).Count))"
}
function Sec-FindTrig([string]$name, [string]$trig) {
  $s = Get-Sec $name; $ls = L 'mission_templates.txt'; $hits = @()
  for ($i = $s.start; $i -lt $s.end; $i++) { if ($ls[$i].TrimEnd() -ceq $trig.TrimEnd()) { $hits += $i } }
  if ($hits.Count -ne 1) { Fail "$name 에서 트리거 발생 $($hits.Count)회: $($trig.Substring(0,[math]::Min(50,$trig.Length)))" }
  return @{ sec = $s; idx = $hits[0] }
}
function Sec-Remove([string]$name, [string]$trig, $tag) {
  $r = Sec-FindTrig $name $trig; (L 'mission_templates.txt').RemoveAt($r.idx); Sec-SetCount $r.sec ($r.sec.nTrig - 1)
  Log "  [$tag] $name 트리거 1개 삭제 ($($r.sec.nTrig) -> $($r.sec.nTrig - 1))"
}
function Sec-Replace([string]$name, [string]$old, [string]$new, $tag) {
  $r = Sec-FindTrig $name $old; (L 'mission_templates.txt')[$r.idx] = TS $new; Log "  [$tag] $name 트리거 1개 교체"
}
function W($k, $i) { , @((Get-WikiBlocks $k)[$i]) }

# ---------- 사전 사실 확인 ----------
$nVars = NonEmptyCount 'variables.txt' 0
$qHeader = [int](L 'quick_strings.txt')[0].Trim(); $nQ = NonEmptyCount 'quick_strings.txt' 1
$nStates = NonEmptyCount 'dialog_states.txt' 0
$nScripts = [int](L 'scripts.txt')[1].Trim()
if ($nVars -ne 1452) { Fail "variables 개수 $nVars" }
if ($qHeader -ne 3141 -or $nQ -ne 3141) { Fail "quick_strings 헤더 $qHeader / 실제 $nQ" }
if ($nStates -ne 1886) { Fail "dialog_states 개수 $nStates" }
if ($nScripts -ne 758) { Fail "scripts 개수 $nScripts" }
$stBase = [IO.File]::ReadAllLines("$dirBase\dialog_states.txt"); $stU = L 'dialog_states.txt'
for ($i = 0; $i -lt 1874; $i++) { if ($stBase[$i] -ne $stU[$i]) { Fail "dialog_states $i 번째가 원본과 다름" } }
Log "사전 확인: vars $nVars, qstr $nQ, states $nStates, scripts $nScripts, dialog_states 앞 1874개 원본 동일"

$VAR0 = [decimal]144115188075855872; $QS0 = [decimal]1585267068834414592; $SC0 = [decimal]936748722493063168
function VarId($i) { [string]($VAR0 + $i) }; function QsId($i) { [string]($QS0 + $i) }; function ScId($i) { [string]($SC0 + $i) }

# ---------- 1j: 스폰 목격 보고 비용 500 -> 200 ----------
Log "1j"
Replace-Once 'conversation.txt' ' 2147483678 2 1224979098644774912 500 ' ' 2147483678 2 1224979098644774912 200 ' '1j-1'
Replace-Once 'conversation.txt' ' 30 2 1224979098644774912 500 2319 1 54' ' 30 2 1224979098644774912 200 2319 1 54' '1j-2'
Replace-Once 'conversation.txt' 'could_share_it_with_you_for_..._a_500_shiny_gold_pieces.' 'could_share_it_with_you_for_..._a_200_shiny_gold_pieces.' '1j-3'
Replace-Once 'conversation.txt' ' 1 1529 2 360287970189639680 500 ' ' 1 1529 2 360287970189639680 200 ' '1j-4'

# ---------- 2q: 기사단 승급 보상 누락 수정 ----------
Log "2q"
$idx = Find-Lines 'conversation.txt' { param($x) $x.StartsWith('dlga_start:hall_order_guard_talk ') }
if ($idx.Count -ne 1) { Fail "2q 대상 줄 $($idx.Count)개" }
$baseLine = [IO.File]::ReadAllLines("$dirBase\conversation.txt") | Where-Object { $_.StartsWith('dlga_start:hall_order_guard_talk ') }
if ((L 'conversation.txt')[$idx[0]] -cne $baseLine) { Fail "2q 대상 줄이 원본과 다름" }
(L 'conversation.txt')[$idx[0]] = (W '2q' 0)[0]; Log "  [2q] 줄 교체"

# ---------- 2d: 병참관 Kailin 말 훈련 ----------
Log "2d"
$v2d = @{}; for ($k = 0; $k -lt 5; $k++) { $v2d[(VarId (1448 + $k))] = VarId (1452 + $k) }
$q2d = @{}; for ($k = 0; $k -lt 4; $k++) { $q2d[(QsId (3139 + $k))] = QsId (3141 + $k) }
$s2d = @{}; for ($k = 0; $k -lt 10; $k++) { $s2d[[string](1874 + $k)] = [string](1886 + $k) }
Append-Lines 'variables.txt' (W '2d' 0) '2d'
Set-CounterLine 'quick_strings.txt' 0 3141 4 '2d'; Append-Lines 'quick_strings.txt' (W '2d' 1) '2d'
Append-Lines 'dialog_states.txt' (W '2d' 2) '2d'
$convAdd = Map-Block (Map-Block (Map-Block (W '2d' 3) $v2d) $q2d) $s2d
$anchor = Find-Lines 'conversation.txt' { param($x) $x.StartsWith('dlga_order_quartermaster_player_response:order_quartermaster_1 ') }
if ($anchor.Count -ne 1) { Fail "2d 앵커 $($anchor.Count)개" }
$cnt = [int](L 'conversation.txt')[1].Trim(); Set-CounterLine 'conversation.txt' 1 $cnt 19 '2d'
(L 'conversation.txt').InsertRange($anchor[0] + 1, [string[]]@($convAdd | ForEach-Object { TS $_ })); Log "  [2d] 대화 19줄 삽입"
$stOld = (W '2d' 4)[0].Trim(); $stNew = Map-Ids (Map-Ids (W '2d' 5)[0].Trim() $v2d) $q2d
Replace-Once 'simple_triggers.txt' " $stOld" " $stNew" '2d-trigger'

# ---------- 8d: H키 말 부르기 ----------
Log "8d"
$snd = L 'sounds.txt'; if ($snd[1].Trim() -ne '1342') { Fail "sounds 샘플 수 $($snd[1])" }
$fp = Find-Lines 'sounds.txt' { param($x) $x.Trim() -ceq 'fl_pistol.WAV 2720' }
if ($fp.Count -ne 1) { Fail "fl_pistol 줄 $($fp.Count)개" }
$sampleIdx = $fp[0] + 1 - 2   # 0부터: 샘플 줄은 3번째 줄부터 시작
$snd.Insert($fp[0] + 1, ($snd[$fp[0]] -replace 'fl_pistol\.WAV', 'horse_whistle.ogg'))
$snd[1] = $snd[1].Replace('1342', '1343')
if ($sampleIdx -ne 1342) { Fail "horse_whistle 샘플 번호 $sampleIdx (1342 기대)" }
$sec = $fp[0] + 2; if ($snd[$sec].Trim() -ne '639') { Fail "사운드 2차 카운터 '$($snd[$sec])'" }
$snd[$sec] = $snd[$sec].Replace('639', '640')
Append-Lines 'sounds.txt' @(TS (W '8d' 2)[0]) '8d'
Log "  [8d] sounds 샘플 1342->1343, 사운드 639->640"
$whistle = (W '8d' 3)[0]
Sec-Insert 'mst_lead_charge' @($whistle) -tag '8d'
Sec-Insert 'mst_village_attack_bandits' @($whistle) -tag '8d'

# ---------- 8j: 마을 습격 시 농민·도적 생성 위치 교체 ----------
Log "8j"
$s = Get-Sec 'mst_village_attack_bandits'; $ls = L 'mission_templates.txt'
$old = W '8j' 0; $new = W '8j' 1
for ($k = 0; $k -lt 3; $k++) {
  if ($ls[$s.entry + $k].TrimEnd() -cne $old[$k].TrimEnd()) { Fail "8j 엔트리 $k '$($ls[$s.entry + $k])'" }
  $tail = $ls[$s.entry + $k].Substring($ls[$s.entry + $k].TrimEnd().Length)
  $ls[$s.entry + $k] = $new[$k].TrimEnd() + $tail
}
Log "  [8j] 엔트리 3줄 교체"

# ---------- 8k: 영주와 싸울 때 마을 장면 비활성화 ----------
Log "8k"
$marker = '{s2}_You_have_{reg10}_troops_fit_for_battle_against_their_{reg11}. none 123 '
$del = (W '8k' 0)[0].Trim()
$mi = Find-Lines 'menus.txt' { param($x) $x.Contains($marker) }
if ($mi.Count -ne 1) { Fail "8k 마커 줄 $($mi.Count)개" }
$line = (L 'menus.txt')[$mi[0]]
if (([regex]::Matches($line, [regex]::Escape(" $del "))).Count -ne 1 -or $line.IndexOf(" $del ") -lt $line.IndexOf($marker)) { Fail "8k 삭제 블록이 마커 줄 안에 1회 있지 않음" }
if ((Count-Sub 'menus.txt' $del) -ne 1) { Fail "8k 삭제 블록 파일 전체 발생 수" }
$line = $line.Replace($marker, $marker.Replace(' none 123 ', ' none 100 ')).Replace(" $del ", ' ')
(L 'menus.txt')[$mi[0]] = $line; Log "  [8k] 연산 수 123->100, 블록 삭제"

# ---------- 15p: 성 안 민간인 복장 ----------
Log "15p"
$m15 = @{ (QsId 3139) = (QsId 3145); (QsId 3140) = (QsId 3146); (ScId 754) = (ScId 758) }
$mn = L 'menus.txt'
if ($mn[1].Trim() -ne '319') { Fail "menus 개수 '$($mn[1])'" }
$mn[1] = $mn[1].Replace('319', '320')
$ca = Find-Lines 'menus.txt' { param($x) $x -ceq (W '15p' 0)[0] }
if ($ca.Count -ne 1) { Fail "menu_camp_action 줄 $($ca.Count)개" }
$mn[$ca[0]] = $mn[$ca[0]] -replace ' 10$', ' 11'
$optOld = (W '15p' 1)[0].TrimEnd(); $optNew = Map-Ids (W '15p' 2)[0].TrimEnd() $m15
if (-not $optNew.EndsWith($optOld)) { Fail "15p 옵션 교체문 형식" }
if (-not $mn[$ca[0] + 1].StartsWith($optOld + ' ')) { Fail "15p camp 옵션 줄 시작이 다름" }
$mn[$ca[0] + 1] = $optNew + $mn[$ca[0] + 1].Substring($optOld.Length)
Log "  [15p] 메뉴 수 319->320, camp_action 옵션 10->11"
$menuAdd = Map-Block (W '15p' 3) $m15; $menuAdd = @($menuAdd[0].TrimEnd(), (TS $menuAdd[1]))
Append-Lines 'menus.txt' $menuAdd '15p'
Set-CounterLine 'scripts.txt' 1 758 1 '15p'
$scAdd = W '15p' 4; Append-Lines 'scripts.txt' @($scAdd[0].TrimEnd(), (TS $scAdd[1])) '15p'
$trig15 = Map-Block (W '15p' 6) $m15
foreach ($sn in 'mst_visit_town_castle', 'mst_visit_castle_castle', 'mst_visit_town_castle_ghostlady') { Sec-Insert $sn $trig15 -tag '15p' }
Replace-Once 'conversation.txt' 'dlga_lord_talk:companion_lord_trade 69631 475  3 ' 'dlga_lord_talk:companion_lord_trade 69631 475  4 2147483679 2 144115188075856070 1 ' '15p-conv'
Set-CounterLine 'quick_strings.txt' 0 3145 2 '15p'; Append-Lines 'quick_strings.txt' (W '15p' 9) '15p'

# ---------- 21m: 아레나·선술집 효과음 지속 버그 수정 ----------
Log "21m"
$m21 = @{ (VarId 1448) = (VarId 1457) }
Append-Lines 'variables.txt' (W '21m' 0) '21m'
foreach ($t in (W '21m' 1)) { Sec-Remove 'mst_town_default' $t -tag '21m' }
Sec-Replace 'mst_town_default' (W '21m' 2)[0] (Map-Ids (W '21m' 3)[0] $m21) -tag '21m'
Sec-Replace 'mst_town_default' (W '21m' 4)[0] (Map-Ids (W '21m' 5)[0] $m21) -tag '21m'
Sec-Replace 'mst_arena_melee_fight' (W '21m' 6)[0] (Map-Ids (W '21m' 7)[0] $m21) -tag '21m'
$o8 = W '21m' 8; $n9 = W '21m' 9
for ($k = 0; $k -lt 2; $k++) { Sec-Replace 'mst_arena_melee_fight' $o8[$k] (Map-Ids $n9[$k] $m21) -tag '21m' }

# ---------- 16l: 장면 내 경호원 동료 ----------
Log "16l"
Replace-Once 'conversation.txt' (' ' + (W '16l' 0)[0].Trim() + ' ') (' ' + (W '16l' 1)[0].Trim() + ' ') '16l-conv'
# A안(비공식 패치)과 동일하게 경호원 수 = 통솔/3 (위키 기본의 '+ 명성/400' 항을 0으로)
$bg = W '16l' 2
$renown = '2108 2 1224979098644774913 400 2120 3'
if (([regex]::Matches($bg[0], [regex]::Escape($renown))).Count -ne 1) { Fail "16l 명성 항 위치" }
$bg = @($bg[0].Replace($renown, '2133 2 1224979098644774913 0 2120 3'), $bg[1], $bg[2])
foreach ($sn in 'mst_town_default', 'mst_town_center', 'mst_village_center', 'mst_bandits_at_night', 'mst_castle_visit', 'mst_sneak_caught_fight') { Sec-Insert $sn $bg -AtEnd -tag '16l' }

# ---------- 21b: 행운 감소 제거 ----------
Log "21b"
$lb = Find-Lines 'simple_triggers.txt' { param($x) $x.Contains(' 2106 2 144115188075856083 1 2111 2 144115188075856083') }
if ($lb.Count -ne 1) { Fail "21b 트리거 $($lb.Count)개" }
if ((L 'simple_triggers.txt')[$lb[0]].Contains('order_quartermaster') -or (L 'simple_triggers.txt')[$lb[0]].Contains((VarId 1452))) { Fail "21b 대상 줄에 2d 변경이 포함됨" }
(L 'simple_triggers.txt')[$lb[0]] = (W '21b' 1)[0]; Log "  [21b] 트리거 줄을 빈 트리거로 교체"

# ---------- 21h: 말 위에서 대화 ----------
Log "21h"
$s = Get-Sec 'mst_conversation_encounter'; $ls = L 'mission_templates.txt'; $n = 0
for ($k = 0; $k -lt $s.nEntries; $k++) { $j = $s.entry + $k; if ($ls[$j] -match ' 16 768 0 1 0') { $ls[$j] = $ls[$j] -replace ' 16 768 0 1 0', ' 16 512 0 1 0'; $n++ } }
if ($n -ne 32) { Fail "21h 엔트리 $n 개 (32 기대)" }
Log "  [21h] 엔트리 32줄 768->512"

# ---------- 사후 검증 ----------
foreach ($sn in 'mst_town_default', 'mst_town_center', 'mst_village_center', 'mst_bandits_at_night', 'mst_castle_visit', 'mst_sneak_caught_fight', 'mst_visit_town_castle', 'mst_visit_castle_castle', 'mst_visit_town_castle_ghostlady', 'mst_lead_charge', 'mst_village_attack_bandits', 'mst_arena_melee_fight', 'mst_conversation_encounter') { $x = Get-Sec $sn; Log ("  섹션 {0}: 트리거 {1}" -f $sn, $x.nTrig) }
$mtNames = @((L 'mission_templates.txt') | Where-Object { $_ -match '^mst_\S+ ' }).Count; if ($mtNames -ne 56) { Fail "미션 템플릿 섹션 수 $mtNames" }
if ((NonEmptyCount 'quick_strings.txt' 1) -ne [int](L 'quick_strings.txt')[0].Trim()) { Fail "quick_strings 헤더와 실제 수 불일치" }
# Pendor Enhanced 배포본 자체가 헤더보다 5줄 많음(끝의 원격 영지개선 대화, 미로드). 그 차이가 그대로 유지되는지 확인
if ((NonEmptyCount 'conversation.txt' 2) - [int](L 'conversation.txt')[1].Trim() -ne 5) { Fail "conversation 헤더 $((L 'conversation.txt')[1]) / 실제 $(NonEmptyCount 'conversation.txt' 2) (원래 차이 5가 유지돼야 함)" }
if ([int](L 'scripts.txt')[1].Trim() * 2 -ne (NonEmptyCount 'scripts.txt' 2)) { Fail "scripts 헤더와 줄 수 불일치" }
Log ("사후 확인: vars {0}, qstr {1}, states {2}, scripts {3}, menus {4}, conv {5}" -f (NonEmptyCount 'variables.txt' 0), (L 'quick_strings.txt')[0], (NonEmptyCount 'dialog_states.txt' 0), (L 'scripts.txt')[1], (L 'menus.txt')[1].Trim(), (L 'conversation.txt')[1])

# ---------- 출력 ----------
New-Item -ItemType Directory -Force $OutDir | Out-Null
foreach ($f in $files.Keys) { [IO.File]::WriteAllBytes("$OutDir\$f", $enc.GetBytes(($files[$f] -join "`r`n"))) }
[IO.File]::WriteAllLines("$OutDir\port_log.txt", $log)
Log "완료: $OutDir"
