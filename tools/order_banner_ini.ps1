# 체인 module.ini는 복사하지 않는다. 새 기사단 리소스가 있을 때만 설치본에 한 줄 추가한다.
function Get-OrderBannerIniChange([string]$SourceModule, [string]$GameModule) {
    if (-not (Test-Path -LiteralPath (Join-Path $SourceModule 'Resource\order_banners.brf'))) { return }
    $path = Join-Path $GameModule 'module.ini'
    $bytes = [IO.File]::ReadAllBytes($path)
    $text = [Text.Encoding]::Latin1.GetString($bytes)
    if ($text -match '(?im)^\s*load_mod_resource\s*=\s*order_banners\s*(#.*)?$') { return }
    $suffix = [Text.Encoding]::ASCII.GetBytes("`r`nload_mod_resource = order_banners`r`n")
    [byte[]]$after = $bytes + $suffix
    $hash = [Convert]::ToHexString([Security.Cryptography.SHA256]::HashData($after))
    $old = [Convert]::ToHexString([Security.Cryptography.SHA256]::HashData($bytes))
    [pscustomobject]@{ bytes = $after; row = [pscustomobject]@{
        state = 'changed'; file = 'module.ini'; size = $after.Length; gameSize = $bytes.Length
        sha256 = $hash; gameSha256 = $old
    }}
}
