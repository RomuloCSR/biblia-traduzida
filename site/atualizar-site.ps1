# =============================================================================
# atualizar-site.ps1 - Site da Bíblia Traduzida (04/12/2026; dentro do repositório desde 06/12/2026)
# Veio de biblia-traduzida-site (pasta separada) em 06/12/2026.
# Rode como usuário comum, quando o texto da tradução mudar:
#   powershell -ExecutionPolicy Bypass -File site\atualizar-site.ps1   (na raiz do repositório)
# Lê o texto de texto\json\*.json deste repositório (não muda esse texto),
# gera as páginas, confere tudo, tira 3 prints e faz o zip em releases-site\ (fora do git).
# Nada vai para o servidor.
# =============================================================================
$ErrorActionPreference = "Stop"
$Site = $PSScriptRoot
$Repo = Split-Path -Parent $Site
$Data = Get-Date -Format "yyyy-MM-dd"
$Releases = Join-Path $Repo "releases-site"
$Zip  = Join-Path $Releases "biblia-traduzida-site-$Data.zip"

function Falhou([string]$passo) {
    Write-Host ""; Write-Host "PAROU no passo: $passo" -ForegroundColor Red
    Write-Host "Nada foi enviado ao servidor. Mande um print desta tela ao Kiro Crew." -ForegroundColor Red
    Read-Host "Pressione ENTER para fechar"; exit 1
}
function Passo([string]$t) { Write-Host ""; Write-Host "== $t" -ForegroundColor Cyan }

if (-not (Get-Command wsl -ErrorAction SilentlyContinue)) { Falhou "0. WSL não encontrado" }

Passo "1. Gerando as páginas do site"
wsl --cd "$Site" -e python3 scripts/gerar_site.py
if ($LASTEXITCODE -ne 0) { Falhou "1. gerar o site" }

Passo "2. Conferindo o site (versículos, links, palavras proibidas, HTML)"
wsl --cd "$Site" -e python3 scripts/verificar_site.py
if ($LASTEXITCODE -ne 0) { Falhou "2. conferência do site" }

Passo "3. Tirando os prints (servidor local 127.0.0.1)"
& powershell -ExecutionPolicy Bypass -File (Join-Path $Site "scripts\capturas.ps1")

Passo "4. Fazendo o zip"
if (Test-Path $Zip) { Remove-Item $Zip }
wsl --cd "$Site" -e python3 scripts/fazer_zip.py
if ($LASTEXITCODE -ne 0 -or -not (Test-Path $Zip)) { Falhou "4. zip" }

Write-Host ""
Write-Host "PRONTO. Zip: $Zip" -ForegroundColor Green
Write-Host "Nada foi enviado. Para publicar: public_html > Carregar > Extrair > Apagar o zip." -ForegroundColor Green
Read-Host "Pressione ENTER para fechar"
