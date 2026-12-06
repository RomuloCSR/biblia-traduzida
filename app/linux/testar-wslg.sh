#!/bin/bash
# Teste no WSLg: extrai o pacote, abre o biblia-traduzida, salva o print de cada tela e fecha sozinho.
# Uso (PowerShell): wsl -e bash /mnt/c/Users/Shalom/Documents/biblia-traduzida-apps/app/linux/testar-wslg.sh
set -e
RAIZ="$(cd "$(dirname "RAIZ=/mnt/c/Users/Shalom/Documents/biblia-traduzida-apps")/../.." && pwd)"  # raiz deste projeto, onde quer que esteja
CAP="$RAIZ/_capturas"
T="$HOME/kc-traduzida-linux-teste"
rm -rf "$T"; mkdir -p "$T" "$CAP"
tar -xzf "$RAIZ/releases-1.0/BibliaTraduzida-Linux.tar.gz" -C "$T"
cd "$T/BibliaTraduzida"
ls -l
export DISPLAY="${DISPLAY:-:0}" WAYLAND_DISPLAY="${WAYLAND_DISPLAY:-wayland-0}" XDG_RUNTIME_DIR="${XDG_RUNTIME_DIR:-/mnt/wslg/runtime-dir}"
echo "== ldd (faltando):"; ldd ./biblia-traduzida | grep "not found" || echo "nada faltando"
tela() { TRADUZIDA_CAPTURA="$CAP/linux-$1.png" timeout 40 ./biblia-traduzida "$2" 2>/dev/null || echo "FALHOU $1"; }
tela 01-genesis-1      '?tema=claro&cap=1-1'
tela 02-salmos-23      '?tema=claro&cap=19-23'
tela 03-joao-3-marcado '?tema=claro&cap=43-3&marcar=16'
tela 04-apocalipse-22  '?tema=claro&cap=66-22'
tela 05-lucas-17-36    '?tema=claro&cap=42-17&marcar=36'
tela 06-escuro         '?tema=escuro&cap=43-3'
tela 07-azul-escuro    '?tema=escuro&cor=azul&cap=19-23'
tela 08-sobre          '?tema=claro&sobre=1'
tela 09-sobre-escuro   '?tema=escuro&sobre=1'
tela 10-livros         '?tema=claro&livros=1&cap=43-3'
echo "== sem parâmetro (guarda no ~/.local/share/biblia-traduzida):"
tela 11-abrir-normal ''
find "$HOME/.local/share/biblia-traduzida" -type f | head -5
