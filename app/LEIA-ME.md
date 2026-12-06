# Bíblia Traduzida — apps 1.0 (Android, Windows, Linux)

Uma tela só (`app/ui`, HTML + CSS + JS) aberta pelos 3 apps: Android (WebView), Windows (WebView2)
e Linux (GTK + WebKitGTK). Mesma estrutura dos apps do Quiz Bíblico. Sem internet, sem anúncios,
sem rastreamento. Visual e funções do site da Bíblia Traduzida e dos apps ARC-1911.

## O que tem na tela

- Topo azul-escuro: "Bíblia Traduzida | v.12/26" e a linha amarela "Tradução en-USA → pt-BR com IAs."
- Barra AT/NT | Livro | Cap. (abre a lista dos livros e a grade dos capítulos).
- Texto com os versículos. Toque num versículo para marcar (para copiar ou enviar só ele).
- Barra de baixo: ‹ Ant. | A− | A+ | Copiar | Enviar | Próx. ›. Setas do teclado e deslizar o dedo trocam o capítulo.
- Cor (Padrão, Azul, Vinho, Verde), modo claro/escuro e Sobre (botão i).
- Guarda no aparelho o último capítulo lido, a letra, a cor e o modo.

## Arquivos

| Arquivo | Para quê |
|---|---|
| `app/ui/index.html`, `css/estilo.css`, `js/tema.js`, `js/leitor.js` | a tela |
| `app/ui/dados/biblia.js` | os 31.103 versículos (gerado, não editar à mão) |
| `app/ui/imagens/icone.png` | ícone (o mesmo do site) |
| `app/ferramentas/gerar_dados.py` / `conferir_dados.py` | gera e confere o `biblia.js` com os 66 JSON |
| `app/ferramentas/gerar-icones.ps1` | ícones do Android, `.ico` do Windows e `.png` do Linux |
| `app/ferramentas/testes.ps1` | capturas, teste do Copiar, do "lembrar", app Windows e palavras proibidas |
| `app/android/` | projeto Android; `montar-apk.sh` monta e confere o APK |
| `app/windows/` | `compilar.ps1`, `empacotar.ps1`, `capturar-janela.ps1` |
| `app/linux/` | `compilar.sh`, `empacotar.sh`, `instalar-menu.sh`, `desinstalar.sh`, `testar-wslg.sh` |

## Como refazer tudo (PowerShell)

```
wsl --cd /mnt/c/Users/Shalom/Documents/biblia-traduzida-apps -e sh -c "python3 -B app/ferramentas/gerar_dados.py && python3 -B app/ferramentas/conferir_dados.py"
wsl -e bash /mnt/c/Users/Shalom/Documents/biblia-traduzida-apps/app/android/montar-apk.sh
powershell -ExecutionPolicy Bypass -File C:\Users\Shalom\Documents\biblia-traduzida-apps\app\windows\compilar.ps1
powershell -ExecutionPolicy Bypass -File C:\Users\Shalom\Documents\biblia-traduzida-apps\app\windows\empacotar.ps1
wsl -e bash /mnt/c/Users/Shalom/Documents/biblia-traduzida-apps/app/linux/empacotar.sh
wsl -e bash /mnt/c/Users/Shalom/Documents/biblia-traduzida-apps/app/linux/testar-wslg.sh
powershell -ExecutionPolicy Bypass -File C:\Users\Shalom\Documents\biblia-traduzida-apps\app\ferramentas\testes.ps1
```

O conferir tem que dizer `RESULTADO: OK, iguais`. Os arquivos prontos ficam em `releases-1.0\`
(fora do git): `BibliaTraduzida.apk`, `BibliaTraduzida-Windows.zip`, `BibliaTraduzida-Linux.tar.gz`.
As capturas ficam em `_capturas\` (fora do git).

## Detalhes técnicos

- Android: ID `br.app.biblialivre.bibliatraduzida` (instala junto com a ARC-1911 e o Quiz), versão 1.0 (code 1),
  Android 7 ou mais novo, sem nenhuma permissão. Assinado como o Quiz e o APK ARC-1911 (chave debug do SDK).
- Windows: `BibliaTraduzida.exe` + `WebView2Loader.dll` + `ui\`. Dados em `%LOCALAPPDATA%\BibliaTraduzida`.
- Linux: `biblia-traduzida` (GTK 3 + WebKitGTK 4.1). Dados em `~/.local/share/biblia-traduzida`.
- O texto é usado como está. Os 5 versículos sem texto na fonte (Lc 17:36, At 8:37, At 15:34, At 24:7,
  Rm 16:25) mostram o número com a nota "(sem texto neste versículo na fonte)", igual ao site.
