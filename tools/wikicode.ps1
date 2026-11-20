# 위키 섹션에서 사전서식(앞 공백 1칸) 코드 블록을 추출하는 함수
$script:SecDir = "C:\Users\deepe\AppData\Local\Temp\claude\c4d082b6e5ee521e\dc6d8a75-ebcc-4a7c-84f4-6f3dc78d9b44\scratchpad\wiki\sec"
function Get-WikiBlocks([string]$key) {
  $raw = [IO.File]::ReadAllText("$script:SecDir\$key.txt")
  $raw = $raw -replace '<span[^>]*>', '' -replace '</span>', '' -replace "'''", '' -replace '</?div[^>]*>', ''
  $raw = [System.Net.WebUtility]::HtmlDecode($raw)
  $blocks = New-Object System.Collections.Generic.List[object]
  $cur = $null
  foreach ($line in ($raw -split "`r?`n")) {
    if ($line.StartsWith(' ') -and $line.Trim().Length -gt 0) {
      if ($null -eq $cur) { $cur = New-Object System.Collections.Generic.List[string] }
      $cur.Add($line.Substring(1))
    } else {
      if ($null -ne $cur) { $blocks.Add($cur.ToArray()); $cur = $null }
    }
  }
  if ($null -ne $cur) { $blocks.Add($cur.ToArray()) }
  return , $blocks.ToArray()
}
