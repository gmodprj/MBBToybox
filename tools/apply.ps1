param([string]$Name, [string]$Src, [string]$Dst, [string]$BackupRoot = "E:\Toybox's\MBB Toybox\backup", [string[]]$Skip = @())
# 덮어쓸 파일은 BackupRoot\Name\<상대경로>로 백업, 신규 파일은 Name_added_files.txt에 기록, 복사 후 해시 검증
$new = 0; $rep = 0; $bad = 0
foreach ($f in Get-ChildItem -LiteralPath $Src -Recurse -File) {
    $rel = $f.FullName.Substring($Src.Length + 1)
    if ($Skip | Where-Object { $rel -like $_ }) { continue }
    $t = Join-Path $Dst $rel
    if (Test-Path -LiteralPath $t) {
        $b = Join-Path (Join-Path $BackupRoot $Name) $rel
        New-Item -ItemType Directory -Force (Split-Path $b) | Out-Null
        Copy-Item -LiteralPath $t $b -Force; $rep++
    } else {
        New-Item -ItemType Directory -Force (Split-Path $t) | Out-Null
        Add-Content -LiteralPath (Join-Path $BackupRoot "$($Name)_added_files.txt") $rel; $new++
    }
    Copy-Item -LiteralPath $f.FullName $t -Force
    if ((Get-FileHash -LiteralPath $t).Hash -ne (Get-FileHash -LiteralPath $f.FullName).Hash) { $bad++; "MISMATCH $rel" }
}
"{0}: 교체 {1}, 신규 {2}, 해시불일치 {3}" -f $Name, $rep, $new, $bad
