# Bounded-size JPEG renditions of captured frames. No retouching or overlays.
param([int]$Count=12)
$ErrorActionPreference='Stop'
$pkg=(Resolve-Path (Join-Path $PSScriptRoot '..\..\GMod')).Path
$target=Join-Path $pkg 'Workshop\Previews'
$items=Get-Content -LiteralPath "$pkg\Workshop\captures.json" -Raw -Encoding UTF8 | ConvertFrom-Json
New-Item -Type Directory -Force -Path $target | Out-Null
Add-Type -AssemblyName System.Drawing
$codec = [Drawing.Imaging.ImageCodecInfo]::GetImageEncoders() | Where-Object MimeType -eq 'image/jpeg'
foreach ($record in ($items|Select-Object -First $Count)) {
 $fn=$record.file
 $source=[Drawing.Image]::FromFile((Join-Path $pkg "Screens\$fn"))
 try {
    if($source.Width -ne 2560 -or $source.Height -ne 1440) {throw "Frame size $fn"}
    $p=[Drawing.Imaging.EncoderParameters]::new(1)
    foreach ($q in (95,93,91,89,87,85,82,78,74)) {
        $p.Param[0]=[Drawing.Imaging.EncoderParameter]::new([Drawing.Imaging.Encoder]::Quality,[long]$q)
        $buf=[System.IO.MemoryStream]::new()
        $source.Save($buf,$codec,$p)
        $bytes=$buf.ToArray()
        $buf.Dispose()
        if($bytes.Length -lt 980000) {break}
    }
    if ($bytes.Length -ge 980000) {throw "Unusually large $fn"}
    [IO.File]::WriteAllBytes((Join-Path $target $fn),$bytes)
    Write-Output "$fn q=$q bytes=$($bytes.Length)"
    $p.Dispose()
 } finally {
    $source.Dispose()
 }
}
