# Servidor local mínimo, só em 127.0.0.1 (para ver o site e tirar prints). Não vai para o site.
# Uso: powershell -ExecutionPolicy Bypass -File scripts\servidor.ps1 [-Porta 8791]
# Abra http://127.0.0.1:8791/biblia-traduzida/  (Ctrl+C para parar)
param([int]$Porta = 8791)
$raiz = Join-Path (Split-Path -Parent $PSScriptRoot) 'site'
$tipos = @{ '.html'='text/html; charset=utf-8'; '.css'='text/css; charset=utf-8'; '.js'='text/javascript; charset=utf-8';
            '.png'='image/png'; '.xml'='application/xml; charset=utf-8'; '.txt'='text/plain; charset=utf-8' }
$l = New-Object Net.Sockets.TcpListener([Net.IPAddress]::Parse('127.0.0.1'), $Porta)
$l.Start()
Write-Host "Servindo $raiz em http://127.0.0.1:$Porta/biblia-traduzida/"
while ($true) {
  $c = $l.AcceptTcpClient()
  try {
    $s = $c.GetStream()
    $r = New-Object IO.StreamReader($s)
    $linha = $r.ReadLine()
    while (($h = $r.ReadLine()) -ne $null -and $h -ne '') {}
    $cam = [Uri]::UnescapeDataString((($linha -split ' ')[1] -split '\?')[0])
    $arq = [IO.Path]::GetFullPath((Join-Path $raiz ($cam.TrimStart('/') -replace '/', '\')))
    if ((Test-Path $arq -PathType Container)) { $arq = Join-Path $arq 'index.html' }
    if ($arq.StartsWith($raiz) -and (Test-Path $arq -PathType Leaf)) {
      $corpo = [IO.File]::ReadAllBytes($arq); $st = '200 OK'
      $tipo = $tipos[[IO.Path]::GetExtension($arq)]; if (-not $tipo) { $tipo = 'application/octet-stream' }
    } else { $corpo = [Text.Encoding]::UTF8.GetBytes('404'); $st = '404 Not Found'; $tipo = 'text/plain' }
    $cab = [Text.Encoding]::ASCII.GetBytes("HTTP/1.1 $st`r`nContent-Type: $tipo`r`nContent-Length: $($corpo.Length)`r`nConnection: close`r`n`r`n")
    $s.Write($cab, 0, $cab.Length); $s.Write($corpo, 0, $corpo.Length); $s.Flush()
  } catch {} finally { $c.Close() }
}
