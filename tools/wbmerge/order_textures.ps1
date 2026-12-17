# PNG 원본을 지도용 BGRA8 DDS로 패키징한다. 각 레벨은 원본의 전체 영역을 쓴다.
param([Parameter(Mandatory)][string]$Source, [Parameter(Mandatory)][string]$OutputDir)
$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName System.Drawing
foreach ($file in Get-ChildItem -LiteralPath $Source -Filter '*.png' -File) {
    $image = [Drawing.Bitmap]::new($file.FullName)
    $path = Join-Path $OutputDir ("ob_" + $file.BaseName + '.dds')
    $writer = [IO.BinaryWriter]::new([IO.File]::Create($path))
    try {
        $w = 256
        $h = 512
        $header = [int[]]::new(32)
        $header[0] = 0x20534444
        $header[1] = 124
        $header[2] = 0x2100f
        $header[3] = $h
        $header[4] = $w
        $header[5] = $w * 4
        $header[7] = 10
        $header[19] = 32
        $header[20] = 0x41
        $header[22] = 32
        $header[23] = 0xff0000
        $header[24] = 0xff00
        $header[25] = 0xff
        $header[26] = 0xff000000
        $header[27] = 0x401008
        foreach ($word in $header) { $writer.Write($word) }
        for ($level = 0; $level -lt 10; $level++) {
            $bitmap = [Drawing.Bitmap]::new($w, $h)
            $graphics = [Drawing.Graphics]::FromImage($bitmap)
            try {
                $graphics.InterpolationMode = 'HighQualityBicubic'
                $graphics.PixelOffsetMode = 'Half'
                $graphics.Clear([Drawing.Color]::Black)
                $graphics.DrawImage($image, 0, 0, $w, $h)
                $data = $bitmap.LockBits([Drawing.Rectangle]::new(0,0,$w,$h), 'ReadOnly', 'Format32bppArgb')
                try {
                    $bytes = [byte[]]::new($w * $h * 4)
                    [Runtime.InteropServices.Marshal]::Copy($data.Scan0, $bytes, 0, $bytes.Length)
                    $writer.Write($bytes)
                } finally { $bitmap.UnlockBits($data) }
            } finally { $graphics.Dispose(); $bitmap.Dispose() }
            $w = [Math]::Max(1, ($w -shr 1))
            $h = [Math]::Max(1, ($h -shr 1))
        }
    } finally { $writer.Dispose(); $image.Dispose() }
}
