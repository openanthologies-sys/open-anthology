# Export a cover SVG to a 1600x2560 JPEG using headless Edge (or Chrome) and System.Drawing.
# Usage:  powershell -File covers\export_cover.ps1 [-Svg covers\cover-d-ring.svg] [-Out anthology\cover.jpg]
# Run on a machine that has the fonts the SVG names (Georgia, Arial Black); the JPEG bakes them in.
param(
    [string]$Svg = "covers\cover-d-ring.svg",
    [string]$Out = "anthology\cover.jpg",
    [int]$Quality = 90
)
$ErrorActionPreference = "Stop"

$browser = @(
    "${env:ProgramFiles(x86)}\Microsoft\Edge\Application\msedge.exe",
    "$env:ProgramFiles\Microsoft\Edge\Application\msedge.exe",
    "$env:ProgramFiles\Google\Chrome\Application\chrome.exe",
    "${env:ProgramFiles(x86)}\Google\Chrome\Application\chrome.exe"
) | Where-Object { Test-Path $_ } | Select-Object -First 1
if (-not $browser) { throw "No Edge or Chrome found for headless rendering." }

$svgPath = (Resolve-Path $Svg).Path
$outPath = Join-Path (Get-Location) $Out
$png = Join-Path $env:TEMP ("cover-" + [guid]::NewGuid().ToString("N") + ".png")
$profile = Join-Path $env:TEMP ("cover-profile-" + [guid]::NewGuid().ToString("N"))
$url = "file:///" + ($svgPath -replace "\\", "/")

$browserArgs = @(
    "--headless=new", "--disable-gpu", "--hide-scrollbars", "--force-device-scale-factor=1",
    "--window-size=1600,2560", "--user-data-dir=$profile", "--screenshot=$png", $url
)
Start-Process -FilePath $browser -ArgumentList $browserArgs -Wait -WindowStyle Hidden
if (-not (Test-Path $png)) { throw "Browser did not produce a screenshot." }

Add-Type -AssemblyName System.Drawing
$img = [System.Drawing.Image]::FromFile($png)
try {
    if ($img.Width -ne 1600 -or $img.Height -ne 2560) {
        throw "Unexpected screenshot size $($img.Width)x$($img.Height); expected 1600x2560."
    }
    $codec = [System.Drawing.Imaging.ImageCodecInfo]::GetImageEncoders() | Where-Object { $_.MimeType -eq "image/jpeg" }
    $params = New-Object System.Drawing.Imaging.EncoderParameters 1
    $params.Param[0] = New-Object System.Drawing.Imaging.EncoderParameter ([System.Drawing.Imaging.Encoder]::Quality, [long]$Quality)
    $img.Save($outPath, $codec, $params)
} finally {
    $img.Dispose()
    Remove-Item $png -ErrorAction SilentlyContinue
    Remove-Item $profile -Recurse -Force -ErrorAction SilentlyContinue
}
$f = Get-Item $outPath
"Wrote $($f.FullName) ($([math]::Round($f.Length / 1KB)) KB)"
