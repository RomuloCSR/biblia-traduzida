# Prints com Edge headless do site rodando no servidor local (127.0.0.1). Saída: prints\
# Antes: deixe o scripts\servidor.ps1 rodando (este script o inicia se a porta estiver livre).
param([int]$Porta = 8791)
$raiz = Split-Path -Parent $PSScriptRoot
$out  = Join-Path $raiz 'prints'
New-Item -ItemType Directory -Force $out | Out-Null
$edge = "${env:ProgramFiles(x86)}\Microsoft\Edge\Application\msedge.exe"
$perfil = Join-Path $env:TEMP 'traduzida-edge-perfil'
$moldura = 'file:///' + ((Join-Path $PSScriptRoot 'moldura-celular.html') -replace '\\', '/')
$base = "http://127.0.0.1:$Porta/biblia-traduzida/"

$srv = $null
try { Invoke-WebRequest $base -UseBasicParsing -TimeoutSec 3 | Out-Null } catch {
  $srv = Start-Process powershell -ArgumentList '-ExecutionPolicy','Bypass','-File',(Join-Path $PSScriptRoot 'servidor.ps1'),'-Porta',$Porta -WindowStyle Hidden -PassThru
  Start-Sleep 3
}

function Capturar($pagina, $nome, $tamanho) {
  $url = $base + $pagina
  if ($tamanho -eq '390,844') { $url = $moldura + '?' + [uri]::EscapeDataString($url) }
  $png = Join-Path $out "$nome.png"
  if (Test-Path $png) { Remove-Item $png }
  & $edge --headless --disable-gpu --hide-scrollbars --user-data-dir="$perfil" "--window-size=$tamanho" --virtual-time-budget=4000 "--screenshot=$png" $url 2>$null | Out-Null
  Start-Sleep -Milliseconds 500
  "{0}  {1}" -f $png, (Test-Path $png)
}

Capturar 'index.html' 'inicio-pc' '1360,768'
Capturar 'salmos/salmos23.html' 'salmos-23-celular' '390,844'
Capturar 'sobre.html' 'sobre-celular' '390,844'

if ($srv) { Stop-Process -Id $srv.Id -ErrorAction SilentlyContinue }
