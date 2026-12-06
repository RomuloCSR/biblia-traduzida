# Teste: abre o QuizBiblico.exe do pacote, tira o print da janela e fecha.
# Uso: powershell -ExecutionPolicy Bypass -File app\windows\capturar-janela.ps1 <exe> <png> [sufixo]
param([string]$Exe, [string]$Png, [string]$Sufixo = "")
Add-Type -AssemblyName System.Drawing
Add-Type @"
using System; using System.Runtime.InteropServices;
public static class J {
  [StructLayout(LayoutKind.Sequential)] public struct R { public int L, T, Ri, B; }
  [DllImport("user32.dll")] public static extern bool GetWindowRect(IntPtr h, out R r);
  [DllImport("user32.dll")] public static extern bool PrintWindow(IntPtr h, IntPtr dc, uint f);
  [DllImport("user32.dll")] public static extern bool SetProcessDPIAware();
}
"@
[J]::SetProcessDPIAware() | Out-Null
$arg = if ($Sufixo) { @($Sufixo) } else { @() }
$p = if ($arg.Count) { Start-Process -FilePath $Exe -ArgumentList $arg -PassThru } else { Start-Process -FilePath $Exe -PassThru }
$h = [IntPtr]::Zero
for ($i = 0; $i -lt 40 -and $h -eq [IntPtr]::Zero; $i++) { Start-Sleep -Milliseconds 250; $p.Refresh(); $h = $p.MainWindowHandle }
Start-Sleep -Seconds 4
if ($h -eq [IntPtr]::Zero) { "SEM JANELA"; Stop-Process -Id $p.Id -Force; exit 1 }
$r = New-Object J+R
[J]::GetWindowRect($h, [ref]$r) | Out-Null
$w = $r.Ri - $r.L; $a = $r.B - $r.T
$bmp = New-Object Drawing.Bitmap $w, $a
$g = [Drawing.Graphics]::FromImage($bmp)
$dc = $g.GetHdc()
[J]::PrintWindow($h, $dc, 2) | Out-Null   # 2 = PW_RENDERFULLCONTENT (pega o WebView2)
$g.ReleaseHdc($dc); $g.Dispose()
$bmp.Save($Png, [Drawing.Imaging.ImageFormat]::Png); $bmp.Dispose()
"$Png  ${w}x${a}  titulo='$($p.MainWindowTitle)'"
$p.CloseMainWindow() | Out-Null
Start-Sleep -Seconds 2
if (-not $p.HasExited) { Stop-Process -Id $p.Id -Force }
"fechado: $($p.HasExited)"
