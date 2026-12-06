#!/bin/bash
# =============================================================================
# desinstalar.sh - tira a Bíblia Traduzida do menu e do computador
# Como usar: clique com o botão direito e escolha "Executar como programa".
# Ou, no Terminal:  ~/.local/share/biblia-traduzida-app/desinstalar.sh
# Não pede senha (sem sudo). Não mexe na pasta que você baixou.
# Apaga ~/.local/share/biblia-traduzida-app, o atalho
# ~/.local/share/applications/biblia-traduzida.desktop, as escolhas guardadas
# ~/.local/share/biblia-traduzida (e o cache ~/.cache/biblia-traduzida).
# (Copiado do desinstalar.sh do Quiz Bíblico para Linux.)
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
    { echo "== $(date '+%d/%m/%Y %H:%M:%S') desinstalar.sh ($1)"; echo "$2"; echo; } >> "$LOG" 2>/dev/null || true
}
trap 'avisar erro "Erro: a remoção não terminou. No Terminal, rode ~/.local/share/biblia-traduzida-app/desinstalar.sh para ver o motivo."' ERR

if [ -z "$HOME" ] || [ ! -d "$HOME" ]; then
    trap - ERR; avisar erro "Erro: pasta pessoal (HOME) não encontrada."; exit 1
fi
DESTINO="$HOME/.local/share/biblia-traduzida-app"
DADOS="$HOME/.local/share/biblia-traduzida"
CACHE="$HOME/.cache/biblia-traduzida"
ATALHO="$HOME/.local/share/applications/biblia-traduzida.desktop"

rm -f "$ATALHO"
for p in "$DESTINO" "$DADOS" "$CACHE"; do
    case "$p" in
        */.local/share/biblia-traduzida-app|*/.local/share/biblia-traduzida|*/.cache/biblia-traduzida) rm -rf "$p" ;;
        *) trap - ERR; avisar erro "Erro: pasta inesperada, nada foi apagado."; exit 1 ;;
    esac
done

trap - ERR
avisar info "Pronto! A Bíblia Traduzida foi removida do menu e do computador.
A pasta que você baixou (BibliaTraduzida) não foi apagada."
if [ -t 0 ] && [ -z "$TRADUZIDA_SEM_PAUSA" ]; then
    read -r -p "Aperte ENTER para fechar..." _ || true
fi
