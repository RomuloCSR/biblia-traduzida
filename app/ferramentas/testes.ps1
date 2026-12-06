# Bíblia Traduzida - apps 1.0: testes por script (rode depois de montar os 3 apps).
#  1. Capturas da tela no Edge (WebView do Edge): celular 412x915 e PC 1360x768, claro e escuro, Sobre.
#  2. Texto do Copiar (João 3:16 marcado e Lucas 17 inteiro), conferido com o formato do site.
#  3. App Windows de verdade: abre o BibliaTraduzida.exe do zip e tira o print de cada tela.
#  4. Palavras proibidas no app e nos pacotes = 0.
# Saída: _capturas\ e _capturas\resultado-testes.txt
# Uso: powershell -ExecutionPolicy Bypass -File app\ferramentas\testes.ps1
$ErrorActionPreference = 'Continue'
$app   = Split-Path -Parent $PSScriptRoot
$raiz  = Split-Path -Parent $app
$out   = Join-Path $raiz '_capturas'
New-Item -ItemType Directory -Force $out | Out-Null
$edge  = "${env:ProgramFiles(x86)}\Microsoft\Edge\Application\msedge.exe"
$perfil = Join-Path $env:TEMP 'traduzida-edge-perfil'
$moldura = 'file:///' + ((Join-Path $PSScriptRoot 'moldura-celular.html') -replace '\\', '/')
$base  = 'file:///' + ((Join-Path $app 'ui\index.html') -replace '\\', '/')
$log = New-Object Collections.Generic.List[string]
function L($s) { $log.Add($s); $s }

# ---------- 1. Capturas no Edge ----------
$telas = [ordered]@{
  '01-genesis-1'        = '?tema=claro&cap=1-1'
  '02-salmos-23'        = '?tema=claro&cap=19-23'
  '03-joao-3-marcado'   = '?tema=claro&cap=43-3&marcar=16'
  '04-apocalipse-22'    = '?tema=claro&cap=66-22'
  '05-lucas-17-36-vazio' = '?tema=claro&cap=42-17&marcar=36'
  '06-escuro-joao-3'    = '?tema=escuro&cap=43-3'
  '07-livros'           = '?tema=claro&livros=1&cap=43-3'
  '08-capitulos'        = '?tema=claro&caps=1&cap=19-23'
  '09-sobre'            = '?tema=claro&sobre=1'
  '10-sobre-escuro'     = '?tema=escuro&sobre=1'
}
foreach ($cor in 'padrao','azul','vinho','verde') {
  foreach ($modo in 'claro','escuro') { $telas["11-cor-$cor-$modo"] = "?tema=$modo&cor=$cor&cap=19-23" }
}
foreach ($t in $telas.Keys) {
  foreach ($tam in 'celular','pc') {
    $url = $base + $telas[$t]
    if ($tam -eq 'celular') { $url = $moldura + '?' + [uri]::EscapeDataString($url); $jan = '412,915' } else { $jan = '1360,768' }
    $png = Join-Path $out "edge-$t-$tam.png"
    & $edge --headless --disable-gpu --hide-scrollbars --user-data-dir="$perfil" --allow-file-access-from-files `
      --virtual-time-budget=3000 "--window-size=$jan" "--screenshot=$png" $url 2>$null | Out-Null
    Start-Sleep -Milliseconds 300
  }
}
$n = (Get-ChildItem $out -Filter 'edge-*.png').Count
L "1. Capturas Edge (celular 412x915 e PC 1360x768): $n arquivos"

# ---------- 2. Texto do Copiar ----------
function TextoCopiar($q) {
  $dom = Join-Path $env:TEMP 'traduzida-dom.txt'
  Start-Process -FilePath $edge -Wait -NoNewWindow -RedirectStandardOutput $dom -ArgumentList `
    '--headless', '--disable-gpu', '--allow-file-access-from-files', "--user-data-dir=`"$perfil-dom`"", '--virtual-time-budget=4000', '--dump-dom', "`"$base$q`""
  $h = [IO.File]::ReadAllText($dom, [Text.Encoding]::UTF8)
  if ($h -match '(?s)<pre id="teste-copiar" hidden="">(.*?)</pre>') {
    return [uri]::UnescapeDataString($Matches[1])
  }
  return $null
}
$assin = "`n`n—`nBíblia Traduzida`nTraduzida do inglês (WEB, domínio público) com ajuda de IA`nProjeto aberto: https://github.com/RomuloCSR/biblia-traduzida`nDoação espontânea para a obra via PIX: 21980934118"
$jo = TextoCopiar '?copiar=1&cap=43-3&marcar=16'
$ok1 = $jo -and $jo.StartsWith("João 3:16`n`n[16] ") -and $jo.EndsWith("https://www.biblialivre.app.br/biblia-traduzida/joao/joao3.html$assin")
L "2a. Copiar João 3:16 marcado: $(if ($ok1) {'OK'} else {'FALHOU'})"
if ($jo) { [IO.File]::WriteAllText((Join-Path $out 'copiar-joao-3-16.txt'), $jo, (New-Object Text.UTF8Encoding $false)) }
$lc = TextoCopiar '?copiar=1&cap=42-17'
$ok2 = $lc -and $lc.Contains("[36] (sem texto neste versículo na fonte)") -and $lc.StartsWith("Lucas 17`n`n[1] ") -and $lc.EndsWith("lucas/lucas17.html$assin")
L "2b. Copiar Lucas 17 inteiro (com o 36 vazio): $(if ($ok2) {'OK'} else {'FALHOU'})"

$dom2 = Join-Path $env:TEMP 'traduzida-dom2.txt'
$lembrar = 'file:///' + ((Join-Path $PSScriptRoot 'teste-lembrar.html') -replace '\\', '/')
Start-Process -FilePath $edge -Wait -NoNewWindow -RedirectStandardOutput $dom2 -ArgumentList `
  '--headless', '--disable-gpu', '--allow-file-access-from-files', "--user-data-dir=`"$perfil-lembrar`"", '--virtual-time-budget=6000', '--dump-dom', "`"$lembrar`""
$h2 = [IO.File]::ReadAllText($dom2)
L "2c. Lembrar o último capítulo (Gênesis 4, fecha e abre): $(if ($h2 -match 'LEMBROU_OK') {'OK'} else {'FALHOU'})"

# ---------- 3. App Windows de verdade ----------
$zip = Join-Path $raiz 'releases-1.0\BibliaTraduzida-Windows.zip'
$tmp = Join-Path $env:TEMP 'traduzida-win-teste'
Remove-Item -Recurse -Force $tmp -ErrorAction SilentlyContinue
Expand-Archive $zip $tmp
$exe = Join-Path $tmp 'BibliaTraduzida\BibliaTraduzida.exe'
$cap = Join-Path $app 'windows\capturar-janela.ps1'
$win = [ordered]@{
  'windows-01-genesis-1' = '?tema=claro&cap=1-1'
  'windows-02-salmos-23' = '?tema=claro&cap=19-23'
  'windows-03-joao-3-marcado' = '?tema=claro&cap=43-3&marcar=16'
  'windows-04-apocalipse-22' = '?tema=claro&cap=66-22'
  'windows-05-lucas-17-36' = '?tema=claro&cap=42-17&marcar=36'
  'windows-06-escuro' = '?tema=escuro&cap=43-3'
  'windows-07-vinho' = '?tema=claro&cor=vinho&cap=19-23'
  'windows-08-sobre' = '?tema=claro&sobre=1'
  'windows-09-sobre-escuro' = '?tema=escuro&sobre=1'
  'windows-10-abrir-normal' = ''
}
foreach ($k in $win.Keys) {
  $r = & powershell -ExecutionPolicy Bypass -File $cap $exe (Join-Path $out "$k.png") $win[$k]
  L "3. $k : $($r -join ' | ')"
}

# ---------- 4. Palavras proibidas ----------
# Textos do app (tudo menos o texto bíblico, que é copiado como está), LEIA-ME dos pacotes e RELEASES.md.
$proibidas = 'popular', 'pouca prática', 'criança', 'World English', 'youtube', 'adsense', 'publicidade', '[A-Za-z0-9._-]+@[A-Za-z0-9-]+\.[a-z]{2,}'
$arquivos = @(Get-ChildItem (Join-Path $app 'ui') -Recurse -File | Where-Object { $_.Name -ne 'biblia.js' })
$arquivos += Get-ChildItem (Join-Path $app 'android\app\src') -Recurse -File -Include *.kt, *.xml
$arquivos += Get-ChildItem (Join-Path $app 'windows') -File -Include *.ps1 -Recurse | Where-Object { $_.FullName -notmatch '\\build\\' }
$arquivos += Get-ChildItem (Join-Path $app 'windows\src\app.cpp'), (Join-Path $app 'linux\src\app_linux.c')
$arquivos += Get-ChildItem (Join-Path $app 'linux') -File -Filter *.sh
$arquivos += Get-ChildItem (Join-Path $app 'LEIA-ME.md') -ErrorAction SilentlyContinue
$arquivos += Get-ChildItem (Join-Path $raiz 'releases-1.0\RELEASES.md') -ErrorAction SilentlyContinue
$arquivos += Get-ChildItem (Join-Path $tmp 'BibliaTraduzida\LEIA-ME.txt')
$achou = 0
foreach ($f in $arquivos) {
  $txt = [IO.File]::ReadAllText($f.FullName, [Text.Encoding]::UTF8)
  foreach ($p in $proibidas) {
    $m = [regex]::Matches($txt, $p, 'IgnoreCase')
    if ($m.Count) { $achou += $m.Count; L "   PROIBIDA '$p' x$($m.Count) em $($f.FullName)" }
  }
}
L "4. Palavras proibidas nos textos do app, pacotes e releases ($($arquivos.Count) arquivos): $achou"
# Só informação: o texto bíblico não é mudado; 'criança' etc. podem aparecer nos versículos.
$bib = [IO.File]::ReadAllText((Join-Path $app 'ui\dados\biblia.js'), [Text.Encoding]::UTF8)
$info = foreach ($p in 'popular', 'World English', 'youtube') { "$p=$([regex]::Matches($bib, $p, 'IgnoreCase').Count)" }
L "   (texto bíblico, só informação: $($info -join ', '))"
[IO.File]::WriteAllText((Join-Path $out 'resultado-testes.txt'), ($log -join "`r`n"), (New-Object Text.UTF8Encoding $false))
