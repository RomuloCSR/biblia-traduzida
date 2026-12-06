#!/bin/bash
# =============================================================================
# instalar-menu.sh - coloca a Bíblia Traduzida no menu de aplicativos
# Como usar: clique com o botão direito neste arquivo e escolha
# "Executar como programa". Ou, no Terminal, dentro desta pasta: ./instalar-menu.sh
# Não pede senha (sem sudo). Pode rodar de novo quantas vezes quiser.
# Só mexe em ~/.local/share/biblia-traduzida-app e no atalho
# ~/.local/share/applications/biblia-traduzida.desktop.
# O último capítulo lido fica em ~/.local/share/biblia-traduzida (não é apagado aqui).
# (Copiado do instalar-menu.sh do Quiz Bíblico para Linux.)
# =============================================================================
set -e

TITULO="Bíblia Traduzida"
LOG="${HOME:-/tmp}/biblia-traduzida-instalacao.log"
avisar() {
    if [ "$1" = erro ]; then echo "$2" >&2; else echo "$2"; fi
    if [ -t 0 ] || [ -t 1 ]; then return 0; fi
    if [ -n "$DISPLAY$WAYLAND_DISPLAY" ] && command -v zenity >/dev/null 2>&1; then
        if [ "$1" = erro ]; then
            zenity --error --title="$TITULO" --no-wrap --text="$2" >/dev/null 2>&1 && return 0
        else
            zenity --info --title="$TITULO" --no-wrap --text="$2" >/dev/null 2>&1 && return 0
        fi
    fi
    if [ -n "$DISPLAY$WAYLAND_DISPLAY" ] && command -v notify-send >/dev/null 2>&1; then
        notify-send --app-name="$TITULO" "$TITULO" "$2" >/dev/null 2>&1 && return 0
    fi
    { echo "== $(date '+%d/%m/%Y %H:%M:%S') instalar-menu.sh ($1)"; echo "$2"; echo; } >> "$LOG" 2>/dev/null || true
}
trap 'avisar erro "Erro: a instalação não terminou. Abra o Terminal nesta pasta e rode ./instalar-menu.sh para ver o motivo."' ERR

cd "$(dirname "$(readlink -f "$0")")"
ORIGEM="$(pwd)"
if [ -z "$HOME" ] || [ ! -d "$HOME" ]; then
    trap - ERR; avisar erro "Erro: pasta pessoal (HOME) não encontrada."; exit 1
fi
if [ ! -f "$ORIGEM/biblia-traduzida" ] || [ ! -f "$ORIGEM/ui/index.html" ]; then
    trap - ERR; avisar erro "Erro: rode este arquivo de dentro da pasta BibliaTraduzida (a que veio no download)."; exit 1
fi

DESTINO="$HOME/.local/share/biblia-traduzida-app"
MENU="$HOME/.local/share/applications"
ATALHO="$MENU/biblia-traduzida.desktop"

mkdir -p "$DESTINO"
if [ "$ORIGEM" != "$(readlink -f "$DESTINO")" ]; then
    rm -rf "$DESTINO/ui"
    cp -f "$ORIGEM/biblia-traduzida" "$ORIGEM/biblia-traduzida.png" "$DESTINO/"
    cp -r "$ORIGEM/ui" "$DESTINO/"
    for f in LEIA-ME.txt instalar-menu.sh desinstalar.sh; do
        if [ -f "$ORIGEM/$f" ]; then cp -f "$ORIGEM/$f" "$DESTINO/"; fi
    done
fi
find "$DESTINO" -type d -exec chmod 755 {} +
find "$DESTINO" -type f -exec chmod 644 {} +
chmod 755 "$DESTINO/biblia-traduzida"
for f in instalar-menu.sh desinstalar.sh; do
    if [ -f "$DESTINO/$f" ]; then chmod 755 "$DESTINO/$f"; fi
done

# StartupWMClass igual ao id do GtkApplication em src/app_linux.c
mkdir -p "$MENU"
cat > "$ATALHO" <<EOF
[Desktop Entry]
Type=Application
Version=1.5
Name=Bíblia Traduzida
GenericName=Bíblia
Comment=Bíblia Traduzida, Versão 12.2026: os 66 livros, sem internet
Exec="$DESTINO/biblia-traduzida"
Path=$DESTINO
Icon=$DESTINO/biblia-traduzida.png
Terminal=false
Categories=Education;
Keywords=Bíblia;Biblia;Traduzida;
StartupNotify=true
StartupWMClass=br.app.biblialivre.bibliatraduzida
EOF
chmod 644 "$ATALHO"

FALTA=""
if command -v ldd >/dev/null 2>&1 && ldd "$DESTINO/biblia-traduzida" 2>/dev/null | grep -q "not found"; then
    FALTA="

Falta uma peça no sistema. Abra o Terminal e rode (uma vez só; pede a senha do computador):
  sudo apt install -y libwebkit2gtk-4.1-0"
fi

trap - ERR
avisar info "Pronto! Procure \"Bíblia Traduzida\" no menu de aplicativos.
Instalado em: $DESTINO
Para remover: rode $DESTINO/desinstalar.sh$FALTA"
if [ -t 0 ] && [ -z "$TRADUZIDA_SEM_PAUSA" ]; then
    read -r -p "Aperte ENTER para fechar..." _ || true
fi
