# Bíblia Traduzida - apps 1.0: gera todos os ícones a partir do ícone do site
# (app\ui\imagens\icone.png, copiado de biblia-traduzida-site\assets\imagens\icone.png, 256 px).
#   Android: mipmap-*dpi\ic_biblia.png, ic_biblia_round.png e ic_biblia_frente.png (ícone adaptativo, Android 8+)
#   Windows: windows\src\biblia.ico (16 a 256 px)      Linux: linux\biblia-traduzida.png (256 px)
# Uso: powershell -ExecutionPolicy Bypass -File app\ferramentas\gerar-icones.ps1
Add-Type -AssemblyName System.Drawing
$app = Split-Path -Parent $PSScriptRoot
$origem = Join-Path $app 'ui\imagens\icone.png'
$res = Join-Path $app 'android\app\src\main\res'
$grande = [Drawing.Image]::FromFile($origem)
$marrom = [Drawing.Color]::FromArgb(255, 0x5B, 0x34, 0x18)

function Novo([int]$n) {
  $bmp = New-Object Drawing.Bitmap $n, $n, ([Drawing.Imaging.PixelFormat]::Format32bppArgb)
  $g = [Drawing.Graphics]::FromImage($bmp)
  $g.InterpolationMode = [Drawing.Drawing2D.InterpolationMode]::HighQualityBicubic
  $g.SmoothingMode = [Drawing.Drawing2D.SmoothingMode]::HighQuality
  $g.PixelOffsetMode = [Drawing.Drawing2D.PixelOffsetMode]::HighQuality
  $g.Clear([Drawing.Color]::Transparent)
  return @($bmp, $g)
}
function Bytes($bmp) { $ms = New-Object IO.MemoryStream; $bmp.Save($ms, [Drawing.Imaging.ImageFormat]::Png); $bmp.Dispose(); return ,$ms.ToArray() }
# Ícone inteiro, do tamanho n
function Inteiro([int]$n) { $b, $g = Novo $n; $g.DrawImage($grande, 0, 0, $n, $n); $g.Dispose(); return ,(Bytes $b) }
# Redondo: círculo marrom com o ícone um pouco menor dentro
function Redondo([int]$n) {
  $b, $g = Novo $n
  $br = New-Object Drawing.SolidBrush $marrom
  $g.FillEllipse($br, 0, 0, $n - 1, $n - 1); $br.Dispose()
  $m = [int]($n * 0.08); $g.DrawImage($grande, $m, $m, $n - 2 * $m, $n - 2 * $m); $g.Dispose()
  return ,(Bytes $b)
}
# Frente do ícone adaptativo: tela de 108 dp com o ícone em 76 dp no meio (fundo marrom em themes.xml)
function Frente([int]$n) {
  $b, $g = Novo $n
  $t = [int]($n * 76 / 108); $m = [int](($n - $t) / 2)
  $g.DrawImage($grande, $m, $m, $t, $t); $g.Dispose()
  return ,(Bytes $b)
}

$dens = [ordered]@{ 'mdpi' = 1.0; 'hdpi' = 1.5; 'xhdpi' = 2.0; 'xxhdpi' = 3.0; 'xxxhdpi' = 4.0 }
foreach ($d in $dens.Keys) {
  $pasta = Join-Path $res "mipmap-$d"
  New-Item -ItemType Directory -Force $pasta | Out-Null
  $n = [int](48 * $dens[$d]); $f = [int](108 * $dens[$d])
  [IO.File]::WriteAllBytes((Join-Path $pasta 'ic_biblia.png'), (Inteiro $n))
  [IO.File]::WriteAllBytes((Join-Path $pasta 'ic_biblia_round.png'), (Redondo $n))
  [IO.File]::WriteAllBytes((Join-Path $pasta 'ic_biblia_frente.png'), (Frente $f))
  "mipmap-$d  ${n}px / frente ${f}px"
}
$v26 = Join-Path $res 'mipmap-anydpi-v26'
New-Item -ItemType Directory -Force $v26 | Out-Null
$xml = @"
<?xml version="1.0" encoding="utf-8"?>
<!-- Ícone adaptativo (Android 8+): fundo marrom do ícone do site e o ícone no meio. Gerado por gerar-icones.ps1 -->
<adaptive-icon xmlns:android="http://schemas.android.com/apk/res/android">
    <background android:drawable="@color/ic_biblia_fundo" />
    <foreground android:drawable="@mipmap/ic_biblia_frente" />
</adaptive-icon>
"@
$u = New-Object Text.UTF8Encoding $false
[IO.File]::WriteAllText((Join-Path $v26 'ic_biblia.xml'), $xml.Replace("`r`n", "`n"), $u)
[IO.File]::WriteAllText((Join-Path $v26 'ic_biblia_round.xml'), $xml.Replace("`r`n", "`n"), $u)

# Windows: .ico com imagens PNG dentro (Windows Vista ou mais novo)
$tamanhos = 16, 24, 32, 48, 64, 128, 256
$imgs = @(); foreach ($t in $tamanhos) { $imgs += ,(Inteiro $t) }
$ico = New-Object IO.MemoryStream
$w = New-Object IO.BinaryWriter $ico
$w.Write([uint16]0); $w.Write([uint16]1); $w.Write([uint16]$tamanhos.Count)
$pos = 6 + 16 * $tamanhos.Count
for ($i = 0; $i -lt $tamanhos.Count; $i++) {
  $t = $tamanhos[$i]; $b = if ($t -ge 256) { 0 } else { $t }
  $w.Write([byte]$b); $w.Write([byte]$b); $w.Write([byte]0); $w.Write([byte]0)
  $w.Write([uint16]1); $w.Write([uint16]32); $w.Write([uint32]$imgs[$i].Length); $w.Write([uint32]$pos)
  $pos += $imgs[$i].Length
}
foreach ($x in $imgs) { $w.Write($x) }
$w.Flush()
$destIco = Join-Path $app 'windows\src\biblia.ico'
New-Item -ItemType Directory -Force (Split-Path $destIco) | Out-Null
[IO.File]::WriteAllBytes($destIco, $ico.ToArray())
"$destIco  $($ico.Length) bytes"

# Linux: 256 px para a janela e o menu (.desktop)
$destPng = Join-Path $app 'linux\biblia-traduzida.png'
New-Item -ItemType Directory -Force (Split-Path $destPng) | Out-Null
Copy-Item $origem $destPng -Force
"$destPng"
$grande.Dispose()
