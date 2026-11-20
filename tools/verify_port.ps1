$out = "C:\Users\deepe\AppData\Local\Temp\claude\c4d082b6e5ee521e\dc6d8a75-ebcc-4a7c-84f4-6f3dc78d9b44\scratchpad\port_out"
$dirU = "E:\SteamLibrary\steamapps\common\MountBlade Warband\Modules\Prophesy of Pendor Unified"
$dirA = "E:\SteamLibrary\steamapps\common\MountBlade Warband\Modules\Prophesy of Pendor Custom"
$enc = [Text.Encoding]::GetEncoding(28591)
function RL($p) { $enc.GetString([IO.File]::ReadAllBytes($p)) -split "`r`n" }

"== 1. 원본 Unified 대비 변경 줄 수 (추가 / 삭제)"
foreach ($f in 'conversation.txt', 'mission_templates.txt', 'menus.txt', 'scripts.txt', 'quick_strings.txt', 'dialog_states.txt', 'variables.txt', 'sounds.txt', 'simple_triggers.txt') {
  $o = RL "$dirU\$f"; $n = RL "$out\$f"
  $d = Compare-Object $o $n -SyncWindow 200000
  $add = @($d | Where-Object SideIndicator -eq '=>').Count; $del = @($d | Where-Object SideIndicator -eq '<=').Count
  $bytesSame = ([IO.File]::ReadAllBytes("$dirU\$f").Length -eq [IO.File]::ReadAllBytes("$out\$f").Length)
  "{0,-22} +{1} / -{2}  (끝 CRLF 유지: {3})" -f $f, $add, $del, ((Get-Content "$out\$f" -Raw).EndsWith("`r`n"))
}

"== 2. A안 대비 구조 비교 (ID 정규화)"
$VAR0 = [decimal]144115188075855872; $QS0 = [decimal]1585267068834414592; $SC0 = [decimal]936748722493063168
function Norm([string]$s) {
  $s = [regex]::Replace($s, '\b\d{17,19}\b', {
      param($m) $v = [decimal]$m.Value
      if ($v -ge $VAR0 + 1448 -and $v -lt $VAR0 + 1500) { 'VAR+' } elseif ($v -ge $QS0 + 2876 -and $v -lt $QS0 + 4000) { 'QSTR+' } elseif ($v -ge $SC0 + 754 -and $v -lt $SC0 + 800) { 'SCRIPT+' } else { $m.Value } })
  return $s.TrimEnd()
}
function NormState([string]$s) { [regex]::Replace($s, '(?<= )(18[7-9]\d)(?= )', 'ST') }
function Grab($dir, $f, [scriptblock]$pred) { @(RL "$dir\$f" | Where-Object { & $pred $_ }) }
$pairs = @(
  @('2d 대화', 'conversation.txt', { param($x) $x -match '^dlga_order_quartermaster_(player_response:order_quartermaster_(player_response_b|training_status|pickup_horse)|player_response_b|[123]_b|training_status|speedup|pickup_horse)' }, $true),
  @('2q 대화', 'conversation.txt', { param($x) $x.StartsWith('dlga_start:hall_order_guard_talk ') }, $false),
  @('15p 메뉴', 'menus.txt', { param($x) $x.StartsWith('menu_civilian_info ') -or $x.StartsWith(' mno_info_continue  0  Continue...  25 1540 2 1224979098644774912 360287970189640711') }, $false),
  @('15p 스크립트', 'scripts.txt', { param($x) $x.StartsWith('set_civilian_items ') -or $x.StartsWith(' 100 500 3 360287970189640185 501 0') }, $false),
  @('15p/16l/21m/8d 트리거', 'mission_templates.txt', { param($x) $x -match '^(0\.000000 0\.000000 0\.000000  7 2133|-25\.000000 0\.000000 0\.000000  4 2071|-20\.000000 0\.000000 100000000\.000000  1 2147483679|-25\.000000 0\.000000 0\.000000  0  24 2071|-26\.000000 0\.000000 0\.000000  0  6 2071|-19\.000000 0\.000000 0\.000000  0  11 1 1 936748722493063512|-21\.000000 0\.000000 0\.000000  4 31 2 144115188075855932|0\.200000 0\.000000 100000000\.000000  0  4 31|-30\.000000 0\.000000 0\.000000  0  7 609|-29\.000000 0\.000000 0\.000000  0  7 609|0\.000000 1\.000000 1\.000000  6 71 1 35)' }, $false),
  @('2d/21b 단순트리거', 'simple_triggers.txt', { param($x) $x.StartsWith('200.000000  0') -or $x.Contains('1106 1 1585267068834416789 600 1 1152921504606847261 3 0 4 0 32 2') }, $false)
)
foreach ($p in $pairs) {
  $name = $p[0]; $f = $p[1]; $pred = $p[2]; $st = $p[3]
  $u = @(Grab $out $f $pred | ForEach-Object { $x = Norm $_; if ($st) { NormState $x } else { $x } } | Sort-Object -Unique)
  $a = @(Grab $dirA $f $pred | ForEach-Object { $x = Norm $_; if ($st) { NormState $x } else { $x } } | Sort-Object -Unique)
  $only = @(Compare-Object $u $a)
  "{0,-24} Unified {1}줄 / A안 {2}줄 / 구조 차이 {3}" -f $name, $u.Count, $a.Count, $only.Count
  $only | Select-Object -First 2 | ForEach-Object { "     {0} {1}" -f $_.SideIndicator, $_.InputObject.Substring(0, [math]::Min(160, $_.InputObject.Length)) }
}
