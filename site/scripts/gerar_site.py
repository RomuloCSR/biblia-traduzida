#!/usr/bin/env python3
"""Gera o site estático da Bíblia Traduzida (04/12/2026).

Mesma fórmula do site da Bíblia Almeida ARC-1911 (biblia-almeida-arc-1911-site/scripts/gerar_site.py).
Fonte única do texto (só leitura): texto/json/NN-LIVRO.json do próprio repositório
(campos livro, cap, vers, texto). O texto é copiado como está (só escapado para HTML).
Reexecutável: cada execução lê o JSON mais novo e refaz a pasta toda.
Veio da pasta separada biblia-traduzida-site em 06/12/2026; agora fica em site/ deste repositório.

Uso (WSL):  python3 scripts/gerar_site.py
Saída: site/biblia-traduzida/
"""
import html
import json
import os
import re
import shutil
import sys
import unicodedata

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.dirname(AQUI)
REPO = os.path.dirname(RAIZ)  # raiz do repositório biblia-traduzida
FONTE = os.path.join(REPO, "texto", "json")
ASSETS = os.path.join(RAIZ, "assets")
SAIDA = os.path.join(RAIZ, "site", "biblia-traduzida")

BASE = "https://www.biblialivre.app.br/biblia-traduzida/"
NOME = "Bíblia Traduzida"
VERSAO = "Versão 12.2026"
VERSAO_CURTA = "v.12/26"  # topo azul-escuro, mais curto no celular (dono, 04/12/2026)
LINHA = "Tradução en-USA → pt-BR com IAs."
N_AT = 39
VERSAO_CSS = "20261207a"  # muda a cada envio: o navegador busca o CSS/JS novo

APPS = [
    ("App Windows", "https://github.com/RomuloCSR/biblia-almeida-1911-windows-app"),
    ("Android APK", "https://github.com/RomuloCSR/biblia-almeida-1911-celular-android-apk"),
    ("App Linux", "https://github.com/RomuloCSR/biblia-almeida-arc1911-aplicativo-linux"),
]
# Botões de download dos apps da Bíblia Traduzida, iguais aos do Quiz Bíblico (dono, 07/12/2026)
BAIXAR = [
    ("Android", "arquivo .apk", "https://github.com/RomuloCSR/biblia-traduzida-celular-android-apk/releases/latest/download/BibliaTraduzida.apk"),
    ("Windows", "arquivo .zip", "https://github.com/RomuloCSR/biblia-traduzida-windows-app/releases/latest/download/BibliaTraduzida-Windows.zip"),
    ("Linux", "arquivo .tar.gz", "https://github.com/RomuloCSR/biblia-traduzida-aplicativo-linux/releases/latest/download/BibliaTraduzida-Linux.tar.gz"),
]
GITHUB = "https://github.com/RomuloCSR"
REPO = "https://github.com/RomuloCSR/biblia-traduzida"
ISSUES = REPO + "/issues"
PIX = "21980934118"
EDICAO_ARC = "versão com atualização ortográfica e gramatical 11/2026"

E = html.escape


def slug(nome):
    s = unicodedata.normalize("NFD", nome)
    s = "".join(c for c in s if unicodedata.category(c) != "Mn").lower()
    return re.sub(r"[^a-z0-9]+", "-", s).strip("-")


def ler_livros():
    arquivos = sorted(f for f in os.listdir(FONTE) if re.match(r"^\d\d-.+\.json$", f))
    if len(arquivos) != 66:
        sys.exit("esperava 66 livros, achei %d" % len(arquivos))
    livros = []
    for i, arq in enumerate(arquivos):
        with open(os.path.join(FONTE, arq), "rb") as fh:
            dados = json.loads(fh.read().decode("utf-8"))
        nomes = {d["livro"] for d in dados}
        if len(nomes) != 1:
            sys.exit(f"{arq}: mais de um nome de livro: {nomes}")
        nome = nomes.pop()
        caps = {}
        vistos = set()
        for d in dados:
            c, v, t = int(d["cap"]), int(d["vers"]), d["texto"]
            if (c, v) in vistos:
                sys.exit(f"{arq}: versículo repetido {c}:{v}")
            vistos.add((c, v))
            caps.setdefault(c, []).append((v, t))
        ordem = sorted(caps)
        if ordem != list(range(1, len(ordem) + 1)):
            sys.exit("capítulos faltando ou fora de ordem em " + arq)
        livros.append({
            "i": i, "arq": arq, "nome": nome, "slug": slug(nome),
            "t": 1 if i < N_AT else 2,
            "caps": [sorted(caps[c]) for c in ordem],
        })
    if len({l["slug"] for l in livros}) != 66:
        sys.exit("slugs repetidos")
    return livros


def pag_livro(livro):
    return f"livro-de-{livro['slug']}.html"


def pag_cap(livro, c):
    return f"{livro['slug']}{c}.html"


def cabeca(titulo, desc, url, prefixo, tipo="website"):
    return (
        '<!DOCTYPE html>\n<html lang="pt-BR" data-cor="padrao" data-modo="claro">\n<head>\n'
        '<meta charset="utf-8">\n'
        '<meta name="viewport" content="width=device-width, initial-scale=1">\n'
        f"<title>{E(titulo)}</title>\n"
        f'<meta name="description" content="{E(desc)}">\n'
        f'<link rel="canonical" href="{url}">\n'
        f'<meta property="og:type" content="{tipo}">\n'
        '<meta property="og:locale" content="pt_BR">\n'
        f'<meta property="og:site_name" content="{E(NOME)}">\n'
        f'<meta property="og:title" content="{E(titulo)}">\n'
        f'<meta property="og:description" content="{E(desc)}">\n'
        f'<meta property="og:url" content="{url}">\n'
        f'<meta property="og:image" content="{BASE}imagens/icone.png">\n'
        '<meta name="theme-color" content="#3700B3">\n'
        f'<link rel="icon" href="{prefixo}imagens/icone.png" type="image/png">\n'
        f'<link rel="stylesheet" href="{prefixo}css/estilo.css?v={VERSAO_CSS}">\n'
        f'<script src="{prefixo}js/site.js?v={VERSAO_CSS}"></script>\n'
        f'<script src="{prefixo}js/relogio.js" defer></script>\n'
        "</head>\n<body>\n"
        '<a class="pular" href="#conteudo">Ir para o texto</a>\n'
    )


def banner(prefixo):
    # PADRAO-SITES.md, item 2: barra de data e hora, depois o banner roxo da ARC-1911.
    return ('<div id="data-hora" class="data-hora" aria-live="off"></div>\n'
            f'<a class="banner-arc" href="{prefixo}../biblia-almeida-arc-1911/">Novidade: '
            f"<strong>Bíblia Almeida ARC-1911</strong>, {EDICAO_ARC}. "
            "Grátis para Windows, Android e Linux. Conheça &rarr;</a>\n")


def topo(prefixo, onde):
    return (
        banner(prefixo)
        + '<header class="topo">\n'
        + f'<a class="logo" href="{prefixo}index.html" title="Início"><img src="{prefixo}imagens/icone.png" '
        f'width="44" height="44" alt="{E(NOME)} - Início"></a>\n'
        + '<div class="info">\n'
        f'<p class="marca"><a href="{prefixo}index.html">{E(NOME)} | {VERSAO_CURTA}</a></p>\n'
        f'<p class="edicao">{LINHA}</p>\n'
        f'<p class="onde">{onde}</p>\n</div>\n'
        '<button class="icone js-so" type="button" data-acao="cor" '
        'title="Cor: Padrão, Azul, Vinho ou Verde" aria-label="Trocar a cor"><span class="amostra"></span></button>\n'
        '<button class="icone js-so" type="button" data-acao="modo" '
        'title="Modo: claro ou escuro" aria-label="Trocar modo claro ou escuro">◐</button>\n'
        f'<a class="botao icone" href="{prefixo}sobre.html" title="Sobre esta Bíblia" '
        'aria-label="Sobre esta Bíblia"><span class="info-i">i</span></a>\n'
        "</header>\n"
    )


def aviso(prefixo):
    """Aviso verdadeiro sobre a origem do texto (dono, 04/12/2026)."""
    return (
        '<div class="aviso-caixa" role="note">\n'
        "<p><b>Aviso:</b> esta Bíblia foi traduzida do inglês para o português popular do Brasil, "
        "a partir de um texto de domínio público (WEB, ebible.org), com ajuda de inteligência "
        "artificial e revisão. Não é a WEB, nem cópia de outra Bíblia.</p>\n"
        "<p>Achou um erro? Avise somente pelo GitHub, na aba Issues.</p>\n"
        f'<p><a class="botao" href="{ISSUES}" target="_blank" rel="noopener noreferrer">'
        'Avisar um erro no GitHub <span aria-hidden="true">→</span></a></p>\n'
        "</div>\n"
    )


def baixar(idt):
    """Seção 'Baixe a Bíblia Traduzida grátis' (mesma forma do Quiz Bíblico). Só no Início e no Sobre."""
    botoes = "".join(
        f'<li><a class="botao" href="{u}" rel="noopener">{n}<small>{E(sub)}</small></a></li>\n'
        for n, sub, u in BAIXAR
    )
    return (
        f'<section class="bloco-baixar" aria-labelledby="{idt}">\n'
        f'<h2 id="{idt}">Baixe a Bíblia Traduzida grátis</h2>\n'
        "<p>Os apps têm o mesmo texto, funcionam sem internet e não têm anúncios.</p>\n"
        f'<ul class="baixar-apps">\n{botoes}</ul>\n'
        '<p class="nota-pequena">Android: baixe o arquivo .apk e toque para instalar.</p>\n'
        "</section>\n"
    )


def rodape(prefixo):
    apps = "".join(
        f'<li><a class="botao contorno" href="{u}" target="_blank" rel="noopener noreferrer">{E(n)} <span aria-hidden="true">→</span></a></li>\n'
        for n, u in APPS
    )
    return (
        '<footer class="rodape">\n'
        f'<p class="rodape-titulo">Bíblia Almeida ARC-1911, {EDICAO_ARC}, grátis:</p>\n'
        f'<ul class="rodape-apps">\n{apps}</ul>\n'
        f'<p><a class="botao" href="{GITHUB}" target="_blank" rel="noopener noreferrer">'
        'Veja todos os projetos no GitHub (código aberto, para conferir) <span aria-hidden="true">→</span></a></p>\n'
        '<p class="rodape-aberto">Projeto aberto: github.com/RomuloCSR</p>\n'
        f'<p><a class="botao contorno" href="{prefixo}politica-de-privacidade.html">Política de privacidade</a></p>\n'
        "</footer>\n</body>\n</html>\n"
    )


def seletores(prefixo, livro=None, cap=None):
    if livro is None:
        return (
            '<nav class="seletores" aria-label="Testamentos">\n'
            '<a class="botao" href="#at">Antigo Testamento</a>\n'
            '<a class="botao" href="#nt">Novo Testamento</a>\n</nav>\n'
        )
    t = "at" if livro["t"] == 1 else "nt"
    sigla = "AT" if livro["t"] == 1 else "NT"
    nome_t = "Antigo Testamento" if livro["t"] == 1 else "Novo Testamento"
    capb = (f'<a class="botao" href="{pag_livro(livro)}" title="Escolher o capítulo">Cap. {cap}</a>\n'
            if cap else '<span class="botao ativo" aria-current="page">Capítulos</span>\n')
    return (
        '<nav class="seletores" aria-label="Escolher testamento, livro e capítulo">\n'
        f'<a class="botao" href="{prefixo}index.html#{t}" title="{nome_t}">{sigla}</a>\n'
        f'<a class="botao" href="{pag_livro(livro)}" title="Escolher o capítulo">{E(livro["nome"])}</a>\n'
        f"{capb}</nav>\n"
    )


def href_cap(de_livro, para_livro, c):
    if de_livro["slug"] == para_livro["slug"]:
        return pag_cap(para_livro, c)
    return f"../{para_livro['slug']}/{pag_cap(para_livro, c)}"


def curto(*opcoes, limite):
    for o in opcoes:
        if len(o) <= limite:
            return o
    sys.exit("texto longo demais: " + opcoes[-1])


def verso_html(v, t):
    if t.strip():
        return f'<p id="v{v}"><span class="num">[{v}]</span> {E(t, quote=False)}</p>\n'
    # Versículo sem texto na fonte (ex.: Lucas 17:36). O número fica, com uma nota.
    return (f'<p id="v{v}"><span class="num">[{v}]</span> '
            '<span class="nota">(sem texto neste versículo na fonte)</span></p>\n')


def pagina_capitulo(livros, livro, c):
    pre = "../"
    nome = livro["nome"]
    ref = f"{nome} {c}"
    url = f"{BASE}{livro['slug']}/{pag_cap(livro, c)}"
    titulo = curto(f"{ref} | {NOME}", f"{ref} | Traduzida", limite=50)
    desc = curto(f"{ref} na {NOME}, em português do Brasil.",
                 f"{ref} na {NOME}, em português.",
                 f"{ref}, {NOME}.", limite=70)
    i = livro["i"]
    if c > 1:
        ant = (href_cap(livro, livro, c - 1), f"{nome} {c - 1}")
    elif i > 0:
        lv = livros[i - 1]
        ant = (href_cap(livro, lv, len(lv["caps"])), f"{lv['nome']} {len(lv['caps'])}")
    else:
        ant = None
    if c < len(livro["caps"]):
        prox = (href_cap(livro, livro, c + 1), f"{nome} {c + 1}")
    elif i < 65:
        lv = livros[i + 1]
        prox = (href_cap(livro, lv, 1), f"{lv['nome']} 1")
    else:
        prox = None
    versos = "".join(verso_html(v, t) for v, t in livro["caps"][c - 1])

    def lado(par, rotulo, cls):
        if not par:
            return f'<span class="botao desligado {cls}" aria-disabled="true">{rotulo}</span>\n'
        rel = "prev" if cls == "ant" else "next"
        return f'<a class="botao {cls}" href="{par[0]}" rel="{rel}" title="{E(par[1])}">{rotulo}</a>\n'
    return (
        cabeca(titulo, desc, url, pre, "article")
        + topo(pre, f"{E(nome)} • Capítulo {c}")
        + seletores(pre, livro, c)
        + f'<main id="conteudo" class="leitura">\n<h1>{E(ref)}</h1>\n<div class="texto">\n{versos}</div>\n</main>\n'
        + '<nav class="barra-baixo" aria-label="Capítulos">\n'
        + lado(ant, "‹ Ant.", "ant")
        + '<button class="meio js-so" type="button" data-acao="menor" title="Letra menor" aria-label="Letra menor">A−</button>\n'
        + '<button class="meio js-so" type="button" data-acao="maior" title="Letra maior" aria-label="Letra maior">A+</button>\n'
        + '<button class="js-so" type="button" data-acao="copiar" title="Copiar o capítulo ou os versículos marcados">Copiar</button>\n'
        + '<button class="js-so" type="button" data-acao="enviar" title="Enviar o capítulo ou os versículos marcados">Enviar</button>\n'
        + lado(prox, "Próx. ›", "prox")
        + "</nav>\n"
        + rodape(pre)
    )


def pagina_livro(livro):
    pre = "../"
    nome = livro["nome"]
    n = len(livro["caps"])
    url = f"{BASE}{livro['slug']}/{pag_livro(livro)}"
    ln = f"Livro de {nome}"
    pl = f"{n} capítulo{'s' if n > 1 else ''}"
    titulo = curto(f"{ln} | {NOME}", f"{ln} | Traduzida", limite=50)
    desc = curto(f"{ln}: {pl} na {NOME}, em português do Brasil.",
                 f"{ln}: {pl}, {NOME}.", limite=70)
    caps = "".join(f'<li><a class="botao" href="{pag_cap(livro, c)}">{c}</a></li>\n' for c in range(1, n + 1))
    return (
        cabeca(titulo, desc, url, pre)
        + topo(pre, f"{E(nome)} • {pl}")
        + seletores(pre, livro)
        + f'<main id="conteudo" class="painel">\n<h1>{E(ln)}</h1>\n<p class="dica">Escolha o capítulo:</p>\n'
        + f'<ul class="grade caps">\n{caps}</ul>\n</main>\n'
        + rodape(pre)
    )


def pagina_inicio(livros):
    pre = ""
    desc = "Bíblia Traduzida online, Versão 12.2026: os 66 livros em português."

    def grade(t):
        return "".join(
            f'<li><a class="botao" href="{l["slug"]}/{pag_livro(l)}">{E(l["nome"])}</a></li>\n'
            for l in livros if l["t"] == t
        )
    return (
        cabeca(f"{NOME} | {VERSAO}", desc, BASE, pre)
        + topo(pre, "66 livros • Antigo e Novo Testamento")
        + seletores(pre)
        + '<main id="conteudo" class="painel">\n'
        + f'<h1 class="so-leitor">{E(NOME)} | {VERSAO}</h1>\n'
        + f'<section id="at" aria-labelledby="t-at">\n<h2 id="t-at">Antigo Testamento</h2>\n<ul class="grade livros">\n{grade(1)}</ul>\n</section>\n'
        + f'<section id="nt" aria-labelledby="t-nt">\n<h2 id="t-nt">Novo Testamento</h2>\n<ul class="grade livros">\n{grade(2)}</ul>\n</section>\n'
        + baixar("t-baixar")
        + "</main>\n"
        + rodape(pre)
    )


def pagina_sobre():
    pre = ""
    url = BASE + "sobre.html"
    return (
        cabeca(f"Sobre | {NOME}", "Como a Bíblia Traduzida foi feita e como avisar um erro.", url, pre)
        + topo(pre, "Sobre esta Bíblia")
        + '<nav class="seletores" aria-label="Voltar">\n<a class="botao" href="index.html">‹ Início</a>\n</nav>\n'
        + '<main id="conteudo" class="painel sobre">\n<h1>Sobre a Bíblia Traduzida</h1>\n'
        + f"<p><b>{E(NOME)} – {VERSAO}</b></p>\n"
        + "<h2>Como foi feita</h2>\n"
        + "<p>Traduzida do inglês para o português do Brasil, com palavras do dia a dia.</p>\n"
        + "<p>A fonte é o texto em inglês WEB, de domínio público (ebible.org). "
        "A tradução foi feita com ajuda de inteligência artificial e com revisão.</p>\n"
        + "<p>Não é a WEB, nem cópia de outra Bíblia.</p>\n"
        + "<h2>Projeto aberto e contribuições</h2>\n"
        + "<p>github.com/RomuloCSR/biblia-traduzida</p>\n"
        + "<p>Achou um erro? Avise somente pelo GitHub, na aba Issues.</p>\n"
        + f"<p>Doação espontânea para a obra via PIX: {PIX}</p>\n"
        + f'<div class="acoes">\n<a class="botao" href="{REPO}" target="_blank" rel="noopener noreferrer">Abrir GitHub</a>\n'
        + '</div>\n'
        + baixar("t-baixar")
        + '</main>\n'
        + rodape(pre)
    )


def pagina_politica():
    pre = ""
    url = BASE + "politica-de-privacidade.html"
    return (
        cabeca(f"Política de privacidade | {NOME}", "Privacidade na Bíblia Traduzida: sem cadastro e sem anúncios.", url, pre)
        + topo(pre, "Política de privacidade")
        + '<nav class="seletores" aria-label="Voltar">\n<a class="botao" href="index.html">‹ Início</a>\n</nav>\n'
        + '<main id="conteudo" class="painel sobre">\n<h1>Política de privacidade</h1>\n'
        + "<p>Última atualização: 04/12/2026</p>\n"
        + "<h2>Resumo</h2>\n"
        + "<p>Este site não pede cadastro, não tem formulário, não mostra anúncios e não coleta seu e-mail, "
        "de acordo com a Lei Geral de Proteção de Dados (LGPD, Lei 13.709/2018).</p>\n"
        + "<h2>Escolha de cores e tamanho da letra</h2>\n"
        + "<p>Se você escolher outra cor, o modo escuro ou outro tamanho de letra, essa escolha fica salva "
        "só no seu próprio navegador (localStorage). Ela não contém dados pessoais e não é enviada para nós. "
        "Para apagá-la, limpe os dados do site no navegador.</p>\n"
        + "<h2>Hospedagem</h2>\n"
        + "<p>Como todo site, o servidor da hospedagem pode registrar dados técnicos de acesso, como o "
        "endereço IP e o tipo de navegador, para funcionar e se proteger.</p>\n"
        + "<h2>O que não coletamos</h2>\n"
        + "<p>Não há cadastro, login, formulário, comentários nem lista de e-mails. Não vendemos nem "
        "compartilhamos dados pessoais.</p>\n"
        + "<h2>Seus direitos (LGPD)</h2>\n"
        + "<p>Você pode pedir confirmação sobre o tratamento de dados, acesso, correção, eliminação e "
        "informações sobre compartilhamento. Faça o pedido pelo GitHub, na aba Issues do projeto.</p>\n"
        + f'<div class="acoes">\n<a class="botao" href="{ISSUES}" target="_blank" rel="noopener noreferrer">Abrir as Issues no GitHub</a>\n'
        + '</div>\n</main>\n'
        + rodape(pre)
    )


def pagina_redir(destino, canonico, rotulo):
    """index.html mínimo de pasta: abrir a pasta leva à página certa (sem 403). Fora do sitemap."""
    return (
        '<!DOCTYPE html>\n<html lang="pt-BR">\n<head>\n<meta charset="utf-8">\n'
        '<meta name="viewport" content="width=device-width, initial-scale=1">\n'
        f"<title>{E(rotulo)}</title>\n"
        '<meta name="robots" content="noindex">\n'
        f'<link rel="canonical" href="{canonico}">\n'
        f'<meta http-equiv="refresh" content="0; url={destino}">\n'
        "</head>\n<body>\n"
        f'<p><a href="{destino}">{E(rotulo)}</a></p>\n'
        "</body>\n</html>\n"
    )


def sitemap(urls):
    corpo = "".join(f"<url><loc>{u}</loc></url>\n" for u in urls)
    return ('<?xml version="1.0" encoding="UTF-8"?>\n'
            '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
            f"{corpo}</urlset>\n")


def gravar(rel, texto):
    caminho = os.path.join(SAIDA, rel)
    os.makedirs(os.path.dirname(caminho), exist_ok=True)
    with open(caminho, "wb") as fh:
        fh.write(texto.encode("utf-8"))


def main():
    livros = ler_livros()
    if os.path.isdir(SAIDA):
        shutil.rmtree(SAIDA)
    os.makedirs(SAIDA)
    for sub in ("css", "js", "imagens"):
        shutil.copytree(os.path.join(ASSETS, sub), os.path.join(SAIDA, sub))
        gravar(f"{sub}/index.html", pagina_redir("../index.html", BASE, NOME))
    urls = [BASE, BASE + "sobre.html", BASE + "politica-de-privacidade.html"]
    gravar("index.html", pagina_inicio(livros))
    gravar("sobre.html", pagina_sobre())
    gravar("politica-de-privacidade.html", pagina_politica())
    total_caps = total_versos = vazios = 0
    for lv in livros:
        gravar(f"{lv['slug']}/{pag_livro(lv)}", pagina_livro(lv))
        gravar(f"{lv['slug']}/index.html", pagina_redir(
            pag_livro(lv), f"{BASE}{lv['slug']}/{pag_livro(lv)}", f"Livro de {lv['nome']}"))
        urls.append(f"{BASE}{lv['slug']}/{pag_livro(lv)}")
        for c in range(1, len(lv["caps"]) + 1):
            gravar(f"{lv['slug']}/{pag_cap(lv, c)}", pagina_capitulo(livros, lv, c))
            urls.append(f"{BASE}{lv['slug']}/{pag_cap(lv, c)}")
            total_caps += 1
            total_versos += len(lv["caps"][c - 1])
            vazios += sum(1 for _, t in lv["caps"][c - 1] if not t.strip())
    gravar("sitemap.xml", sitemap(urls))
    # robots.txt: o Google só lê o da raiz do domínio; este fica como referência do sitemap.
    gravar("robots.txt", f"User-agent: *\nAllow: /\n\nSitemap: {BASE}sitemap.xml\n")
    print(f"livros=66 capitulos={total_caps} versiculos={total_versos} (sem texto na fonte: {vazios}) urls={len(urls)}")
    with open(os.path.join(RAIZ, "_docs", "livros-urls.tsv"), "w", encoding="utf-8", newline="\n") as fh:
        fh.write("arquivo\tnome\tpasta\tpagina_do_livro\tcapitulos\tprimeiro_capitulo\n")
        for lv in livros:
            fh.write(f"{lv['arq']}\t{lv['nome']}\t{lv['slug']}/\t{pag_livro(lv)}\t{len(lv['caps'])}\t{pag_cap(lv, 1)}\n")


if __name__ == "__main__":
    main()
