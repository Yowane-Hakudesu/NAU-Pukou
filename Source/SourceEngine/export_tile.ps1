# Rasterize the layered map-selector tile. Windows, STA, no network required.
$ErrorActionPreference='Stop'
$pkg=(Resolve-Path (Join-Path $PSScriptRoot '..\..')).Path
$target=Join-Path $pkg 'GMod\Workshop'
Add-Type -AssemblyName PresentationCore,PresentationFramework,WindowsBase
[Windows.Media.RenderOptions]::ProcessRenderMode = 'SoftwareOnly'
function Read-NauTexture([string]$name) {
    $path=Join-Path $pkg $name
    $im = [Windows.Media.Imaging.BitmapImage]::new()
    $im.BeginInit()
    $im.CacheOption = 'OnLoad'
    $im.UriSource=[Uri]::new($path)
    $im.EndInit()
    if([math]::Abs($im.DpiX-96) -gt .001){
        $fmt=[Windows.Media.Imaging.FormatConvertedBitmap]::new($im,[Windows.Media.PixelFormats]::Bgra32,$null,0.0)
        $stride=$fmt.PixelWidth*4
        $px=[byte[]]::new($stride*$fmt.PixelHeight)
        $fmt.CopyPixels($px,$stride,0)
        $im=[Windows.Media.Imaging.BitmapSource]::Create($fmt.PixelWidth,$fmt.PixelHeight,96,96,[Windows.Media.PixelFormats]::Bgra32,$null,$px,$stride)
    }
    $im.Freeze()
    return $im
}
$body = Get-Content -Raw -LiteralPath (Join-Path $PSScriptRoot 'map_tile.xaml') -Encoding UTF8
$tile=[Windows.Markup.XamlReader]::Parse($body)
$tile.FindName("Artwork").Source=Read-NauTexture 'GMod\Workshop\Artwork.png'
$tile.FindName("Left").ImageSource=Read-NauTexture 'Textures\Seals\ZzRed.jpg'
$tile.FindName("Right").ImageSource=Read-NauTexture 'Textures\Seals\ZzBlue.jpg'
$tile.Measure([Windows.Size]::new(1254,1254))
$tile.Arrange([Windows.Rect]::new(0,0,1254,1254))
$tile.UpdateLayout()
function Write-NauBitmap([int]$length, [string]$name) {
    $dpi=96.0*$length/1254.0
    $result=[Windows.Media.Imaging.RenderTargetBitmap]::new($length,$length,$dpi,$dpi,[Windows.Media.PixelFormats]::Pbgra32)
    $result.Render($tile)
    if($name.EndsWith('.jpg')){
        $enc=[Windows.Media.Imaging.JpegBitmapEncoder]::new()
        $enc.QualityLevel=94
    }else{
        $enc=[Windows.Media.Imaging.PngBitmapEncoder]::new()
    }
    $enc.Frames.Add([Windows.Media.Imaging.BitmapFrame]::Create($result))
    $stream=[IO.File]::Create((Join-Path $target $name))
    try{$enc.Save($stream)}finally{$stream.Dispose()}
}
Write-NauBitmap 1254 'Cover.png'
Write-NauBitmap 512 'gm_nau_pukou.png'
Write-NauBitmap 512 'gm_nau_pukou.jpg'
