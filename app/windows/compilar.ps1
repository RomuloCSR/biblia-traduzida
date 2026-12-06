# compilar.ps1 - gera o BibliaTraduzida.exe (Bíblia Traduzida para Windows) em app\windows\build\
# Uso: powershell -ExecutionPolicy Bypass -File app\windows\compilar.ps1
# Estrutura copiada do Quiz Bíblico para Windows (WebView2), sem kernel.

$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot
New-Item -ItemType Directory -Force "build" | Out-Null

# 1. Ícone (o mesmo do site; gerado por app\ferramentas\gerar-icones.ps1)
windres "src\icone.rc" -O coff -o "build\icone.o"
if ($LASTEXITCODE -ne 0) { throw "Erro ao compilar o ícone." }

# 2. Janela do aplicativo
g++ -O2 -std=c++17 -Wall -Ikit -c "src\app.cpp" -o "build\app.o"
if ($LASTEXITCODE -ne 0) { throw "Erro ao compilar o aplicativo." }

# 3. Um .exe sem depender de DLLs do compilador
g++ -o "build\BibliaTraduzida.exe" "build\app.o" "build\icone.o" -mwindows -municode -static -static-libgcc -static-libstdc++ -lole32 -lshell32 -luser32 -lgdi32
if ($LASTEXITCODE -ne 0) { throw "Erro ao gerar o BibliaTraduzida.exe." }

Write-Host "Pronto: $PSScriptRoot\build\BibliaTraduzida.exe"
