#!/bin/bash
# empacotar.sh - gera releases-1.0/BibliaTraduzida-Linux.tar.gz (pasta BibliaTraduzida com o
# programa biblia-traduzida, ui/, ícone, instalar-menu.sh, desinstalar.sh e LEIA-ME.txt).
# A pasta ui/ é copiada de app/ui a cada vez (não duplique à mão).
# Uso (WSL):  bash app/linux/empacotar.sh [nome.tar.gz]
set -e
cd "$(dirname "$0")"
NOME="${1:-BibliaTraduzida-Linux.tar.gz}"
SAIDA="$(cd ../.. && pwd)/releases-1.0"
mkdir -p "$SAIDA"

# Compila numa pasta do Linux (no disco do Windows as permissões não funcionam)
TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT
cp -r src compilar.sh "$TMP/"
sed -i 's/\r$//' "$TMP/compilar.sh"
bash "$TMP/compilar.sh"

P="$TMP/pacote/BibliaTraduzida"
mkdir -p "$P"
cp "$TMP/build/biblia-traduzida" "$P/"
cp -r ../ui "$P/"
cp biblia-traduzida.png instalar-menu.sh desinstalar.sh "$P/"
sed -i 's/\r$//' "$P/instalar-menu.sh" "$P/desinstalar.sh"

cat > "$P/LEIA-ME.txt" <<'EOF'
Bíblia Traduzida - Versão 12.2026 - Aplicativo para Linux 1.0

PARA ABRIR
Dê dois cliques em "biblia-traduzida" (se perguntar, escolha "Executar").
Ou, no Terminal, dentro desta pasta:  ./biblia-traduzida
Não precisa de internet.

PARA COLOCAR NO MENU DE APLICATIVOS (sem senha)
Clique com o botão direito em "instalar-menu.sh" e escolha "Executar como programa".
Ou, no Terminal, dentro desta pasta:  ./instalar-menu.sh
Depois procure "Bíblia Traduzida" no menu.

PARA REMOVER DO MENU E DO COMPUTADOR
No Terminal:  ~/.local/share/biblia-traduzida-app/desinstalar.sh

SE NÃO ABRIR
Instale a peça que falta (uma vez só):
  sudo apt install -y libwebkit2gtk-4.1-0
Se disser que o arquivo não é executável, no Terminal, dentro desta pasta:
  chmod +x biblia-traduzida instalar-menu.sh desinstalar.sh

PRECISA DE
Ubuntu 24.04 ou mais novo, ou outro Linux equivalente.

Projeto aberto: https://github.com/RomuloCSR/biblia-traduzida
Site: https://www.biblialivre.app.br/biblia-traduzida/
Gratuito, sem anúncios e sem coleta de dados.
Doação espontânea para a obra via PIX: 21980934118
EOF

find "$P" -type d -exec chmod 0755 {} +
find "$P" -type f -exec chmod 0644 {} +
chmod 0755 "$P/biblia-traduzida" "$P/instalar-menu.sh" "$P/desinstalar.sh"

rm -f "$SAIDA/$NOME"
tar --sort=name --owner=0 --group=0 --numeric-owner -czf "$SAIDA/$NOME" -C "$TMP/pacote" BibliaTraduzida
ls -l "$SAIDA/$NOME"
sha256sum "$SAIDA/$NOME"
