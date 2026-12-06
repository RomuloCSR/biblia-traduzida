# Bíblia Traduzida – Versão 12.2026

A Bíblia inteira, de Gênesis a Apocalipse, traduzida do inglês para o português do Brasil, com palavras do dia a dia.

- **Ler online:** [biblialivre.app.br/biblia-traduzida](https://www.biblialivre.app.br/biblia-traduzida/)
- **66 livros, 1.189 capítulos, 31.103 versículos** (5 versículos ficam sem texto, como na fonte: Lc 17:36; At 8:37, 15:34, 24:7; Rm 16:25)
- **Grátis, sem anúncios e de domínio público**

## De onde vem

- **Fonte:** o texto em inglês WEB, de domínio público, baixado do [ebible.org](https://ebible.org/).
- **Como foi feita:** tradução e correção com ajuda de inteligência artificial (modelos Claude, da Anthropic, e GPT, da OpenAI) e revisão por modelos GPT, versículo por versículo, ao lado do inglês. Um conferidor automático garante que nenhum versículo falta ou sobra.
- **O que ela não é:** não é a WEB, nem cópia de outra Bíblia. Nenhuma tradução protegida foi usada como base.

## Regras da tradução

- Um versículo em inglês = um versículo em português. Sem tirar nem pôr.
- O sentido vem só do inglês da fonte. As imagens da Bíblia ficam (por exemplo, "chifre da minha salvação").
- Português comum do Brasil inteiro: sem gíria, sem palavra de uma só região.
- Palavras de fé não mudam: aliança, graça, justiça, fé, pecado, arrependimento, salvação, santo, perdão, glória.
- LORD = SENHOR; Lord = Senhor. God = Deus. Jesus = Jesus.
- Ao falar com Deus, Jesus ou o Espírito Santo: **Tu**, com os pronomes em maiúscula (Tu, Teu, Te, Ti, Contigo, Ele, Seu).
- Entre pessoas: você / vocês. Para quem tem autoridade (rei, juiz): o senhor.
- Nomes do jeito que o brasileiro conhece (Moisés, Jeremias).

As regras completas estão em [GLOSSARIO.md](GLOSSARIO.md).

## Arquivos

| Pasta | Formato | Para quê |
|---|---|---|
| [texto/json](texto/json) | JSON (`livro`, `cap`, `vers`, `texto`) | sites e aplicativos |
| [texto/txt](texto/txt) | uma linha por versículo: `Livro cap:vers texto` | leitura simples e cópia |
| [texto/md](texto/md) | Markdown, um título por capítulo | leitura no GitHub |

Os arquivos vão de `01-GENESIS` a `66-APOCALIPSE`. O [índice](texto/INDICE.md) tem os links de cada livro.

| Pasta | O que tem |
|---|---|
| [texto](texto) | os dados: o texto da Bíblia (json, txt, md) |
| [site](site) | o site: gerador (`scripts`), `assets`, `atualizar-site.ps1` e o site pronto em `site/site/biblia-traduzida` |
| [app](app) | os aplicativos Android, Windows e Linux (a mesma tela em `app/ui`) |
| [ferramentas](ferramentas) | o exportador dos formatos de texto |

O site e os aplicativos leem só `texto/json` deste repositório.
Para refazer o site: `powershell -ExecutionPolicy Bypass -File site\atualizar-site.ps1`. O zip sai em `releases-site/` (fora do git).
O gerador do site veio da pasta separada `biblia-traduzida-site` em 06/12/2026.

## Achou um erro?

Avise **somente pelo GitHub**, na aba [Issues](https://github.com/RomuloCSR/biblia-traduzida/issues). Diga o livro, o capítulo, o versículo e o que está errado.

## Licença

Este texto é dedicado ao **domínio público** ([CC0 1.0](LICENSE)). Qualquer pessoa ou ministério pode usar, copiar, imprimir e compartilhar, sem pedir permissão.

Só um pedido: não chame este texto de "WEB". Esse nome é marca registrada da Bíblia inglesa de origem.

## Outros projetos

- **Bíblia Almeida ARC-1911**, com atualização ortográfica e gramatical 11/2026: [site](https://www.biblialivre.app.br/biblia-almeida-arc-1911/), [Android](https://github.com/RomuloCSR/biblia-almeida-1911-celular-android-apk), [Windows](https://github.com/RomuloCSR/biblia-almeida-1911-windows-app), [Linux](https://github.com/RomuloCSR/biblia-almeida-arc1911-aplicativo-linux)
- **Quiz Bíblico**: [site](https://www.biblialivre.app.br/quiz-biblico/), [GitHub](https://github.com/RomuloCSR/quiz-biblico-arc1911)

Tudo para a honra e a glória de Deus.
