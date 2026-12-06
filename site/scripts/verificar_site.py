#!/usr/bin/env python3
"""Confere o site gerado da Bíblia Traduzida (mesma base do verificar_site.py da ARC-1911).

1. Versículos: cada página de capítulo, sem o HTML, comparada byte a byte com o JSON
   (texto/json/*.json do próprio repositório). Nenhum faltando, nenhum a mais.
2. 66 livros e todos os capítulos do JSON têm página.
3. Links internos (href/src relativos e âncoras): 0 quebrados.
4. <title> <= 50 e description <= 70, únicos; canonical; sitemap; todas as pastas com index.html.
5. Nenhum e-mail; nenhum nome completo da Bíblia inglesa; sem "criança", YouTube, sponsored;
   sem nomes de versões protegidas.
6. HTML válido básico: doctype, lang, charset, 1 h1, tags abertas e fechadas em ordem.
Saída: _docs/verificacao.txt
"""
import json
import os
import re
import sys
from html.parser import HTMLParser
from urllib.parse import urlsplit, unquote

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.dirname(AQUI)
FONTE = os.path.join(os.path.dirname(RAIZ), "texto", "json")  # texto/json do próprio repositório
SITE = os.path.join(RAIZ, "site", "biblia-traduzida")
BASE = "https://www.biblialivre.app.br/biblia-traduzida/"
VAZIAS = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "source", "track", "wbr"}

PROIBIDOS = [
    ("e-mail", re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}|mailto:", re.I)),
    ("nome completo da Bíblia inglesa", re.compile(r"world\s+english", re.I)),
    ("criança", re.compile(r"crian[çc]a", re.I)),
    ("YouTube", re.compile(r"youtube|youtu\.be", re.I)),
    ("rel=sponsored", re.compile(r"sponsored", re.I)),
    ("versão protegida", re.compile(r"\b(NVI|NAA|ARA|NTLH|ARC 1995|ARC 2009)\b")),
    ("anúncio (AdSense)", re.compile(r"adsbygoogle|ca-pub-", re.I)),
]


class Leitor(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.links, self.ids = [], set()
        self.titulo = self.desc = self.canon = None
        self.h1 = ""
        self.n_h1 = 0
        self.noindex, self.refresh = False, None
        self.doctype = False
        self.lang = self.charset = None
        self.pilha, self.erros_tags = [], []
        self.versos = []
        self._em, self._v, self._ign, self._buf = None, None, 0, []
        self._texto = False

    def handle_decl(self, d):
        if d.lower() == "doctype html":
            self.doctype = True

    def handle_starttag(self, tag, at):
        a = dict(at)
        if tag not in VAZIAS:
            self.pilha.append(tag)
        if tag == "html":
            self.lang = a.get("lang")
        if tag == "meta" and "charset" in a:
            self.charset = a["charset"]
        if "id" in a:
            if a["id"] in self.ids:
                self.erros_tags.append("id repetido " + a["id"])
            self.ids.add(a["id"])
        if tag == "link" and a.get("rel") == "canonical":
            self.canon = a.get("href")
        else:
            for k in ("href", "src"):
                if k in a:
                    self.links.append(a[k])
        if tag == "meta" and a.get("name") == "robots" and "noindex" in a.get("content", ""):
            self.noindex = True
        if tag == "meta" and (a.get("http-equiv") or "").lower() == "refresh":
            self.refresh = a.get("content", "").split("url=", 1)[-1]
            self.links.append(self.refresh)
        if tag == "meta" and a.get("name") == "description":
            self.desc = a.get("content")
        if tag == "title":
            self._em = "title"; self._buf = []
        if tag == "h1":
            self.n_h1 += 1
            self._em = "h1"; self._buf = []
        if tag == "div" and a.get("class") == "texto":
            self._texto = True
        if self._texto and tag == "p" and a.get("id", "").startswith("v"):
            self._v = int(a["id"][1:]); self._buf = []
        if self._v is not None and tag == "span" and a.get("class") in ("num", "nota"):
            self._ign += 1

    def handle_endtag(self, tag):
        if tag in VAZIAS:
            return
        if not self.pilha or self.pilha[-1] != tag:
            self.erros_tags.append(f"</{tag}> fora de ordem (aberta: {self.pilha[-1] if self.pilha else '-'})")
        else:
            self.pilha.pop()
        if tag == "title" and self._em == "title":
            self.titulo = "".join(self._buf); self._em = None
        if tag == "h1" and self._em == "h1":
            self.h1 = "".join(self._buf); self._em = None
        if tag == "span" and self._ign:
            self._ign -= 1
        if tag == "p" and self._v is not None:
            t = "".join(self._buf)
            if not t.startswith(" "):
                self.erros_tags.append(f"versículo {self._v} sem espaço após o número")
            self.versos.append((self._v, t[1:].rstrip(" ") if not t[1:].strip() else t[1:]))
            self._v = None
        if tag == "div" and self._texto:
            self._texto = False

    def handle_data(self, d):
        if self._em:
            self._buf.append(d)
        elif self._v is not None and not self._ign:
            self._buf.append(d)


def main():
    rel = []
    def dizer(s=""):
        print(s); rel.append(s)

    # ---------- fonte ----------
    fonte, ordem_fonte, caps_fonte, nomes = {}, [], set(), []
    for arq in sorted(f for f in os.listdir(FONTE) if f.endswith(".json")):
        dados = json.loads(open(os.path.join(FONTE, arq), "rb").read().decode("utf-8"))
        nomes.append(dados[0]["livro"])
        for d in dados:
            k = (d["livro"], int(d["cap"]), int(d["vers"]))
            fonte[k] = d["texto"]
            ordem_fonte.append(k)
            caps_fonte.add((d["livro"], int(d["cap"])))
    vazios = sum(1 for t in fonte.values() if not t.strip())
    dizer(f"Fonte: {len(fonte)} versículos ({vazios} sem texto), {len(nomes)} livros, {len(caps_fonte)} capítulos")

    # ---------- páginas ----------
    paginas = [os.path.join(d, f) for d, _, fs in os.walk(SITE) for f in fs]
    htmls = [p for p in paginas if p.endswith(".html")]
    lidos = {}
    for p in htmls:
        r = Leitor()
        r.feed(open(p, "rb").read().decode("utf-8"))
        r.close()
        lidos[p] = r
    site_v, caps_site, livros_site = {}, set(), set()
    titulos, descs, problemas, quebrados, fora, html_ruim = {}, {}, [], [], set(), []
    redir = {p: r for p, r in lidos.items() if r.noindex}
    for p, r in redir.items():
        relp = os.path.relpath(p, SITE).replace(os.sep, "/")
        alvo = os.path.normpath(os.path.join(os.path.dirname(p), r.refresh or ""))
        if not (relp.endswith("index.html") and r.refresh and os.path.isfile(alvo)):
            problemas.append(f"index de pasta ruim: {relp}")
    for p, r in lidos.items():
        relp = os.path.relpath(p, SITE).replace(os.sep, "/")
        # HTML básico
        falhas = list(r.erros_tags)
        if not r.doctype: falhas.append("sem doctype")
        if r.lang != "pt-BR": falhas.append("lang")
        if (r.charset or "").lower() != "utf-8": falhas.append("charset")
        if r.pilha: falhas.append("tags não fechadas: " + ",".join(r.pilha))
        if not r.titulo: falhas.append("sem title")
        if p not in redir and r.n_h1 != 1: falhas.append(f"{r.n_h1} h1")
        if falhas:
            html_ruim.append(f"{relp}: {'; '.join(falhas[:3])}")
        if p in redir:
            continue
        esperado = BASE if relp == "index.html" else BASE + relp
        if r.canon != esperado:
            problemas.append(f"canonical {relp}: {r.canon}")
        titulos.setdefault(r.titulo, []).append(relp)
        descs.setdefault(r.desc, []).append(relp)
        if r.titulo is None or len(r.titulo) > 50:
            problemas.append(f"title > 50 ({len(r.titulo or '')}): {relp}")
        if r.desc is None or len(r.desc) > 70:
            problemas.append(f"description > 70 ({len(r.desc or '')}): {relp}")
        if re.match(r"^([^/]+)/livro-de-\1\.html$", relp):
            livros_site.add(r.h1[len("Livro de "):])
        m = re.match(r"^([^/]+)/\1(\d+)\.html$", relp)
        if m:
            nome, c = r.h1.rsplit(" ", 1)
            if c != m.group(2):
                problemas.append(f"h1 não bate com a URL: {relp}")
            caps_site.add((nome, int(c)))
            for v, t in r.versos:
                k = (nome, int(c), v)
                if k in site_v:
                    problemas.append(f"versículo repetido {k}")
                site_v[k] = t
        for l in r.links:
            u = urlsplit(l)
            if u.scheme or l.startswith("//"):
                continue
            alvo = os.path.normpath(os.path.join(os.path.dirname(p), unquote(u.path))) if u.path else p
            if u.path.endswith("/") or os.path.isdir(alvo):
                alvo = os.path.join(alvo, "index.html")
            if not os.path.abspath(alvo).startswith(os.path.abspath(SITE) + os.sep):
                fora.add(os.path.relpath(alvo, os.path.dirname(SITE)).replace(os.sep, "/"))
                continue
            if not os.path.isfile(alvo):
                quebrados.append(f"{relp} -> {l}")
                continue
            if u.fragment and alvo.endswith(".html"):
                if u.fragment not in lidos[os.path.normpath(alvo)].ids:
                    quebrados.append(f"{relp} -> {l} (âncora)")

    # ---------- versículos ----------
    faltando = [k for k in ordem_fonte if k not in site_v]
    a_mais = [k for k in site_v if k not in fonte]
    diferentes = [k for k in ordem_fonte if k in site_v and site_v[k].encode("utf-8") != fonte[k].encode("utf-8")]
    dizer(f"Site: {len(site_v)} versículos em {len(caps_site)} páginas de capítulo")
    dizer(f"Versículos faltando: {len(faltando)} | a mais: {len(a_mais)} | diferentes: {len(diferentes)}")
    for k in (faltando + a_mais + diferentes)[:20]:
        dizer(f"  {k}")
    falta_livro = [n for n in nomes if n not in livros_site]
    falta_cap = sorted(caps_fonte - caps_site)
    dizer(f"Livros: {len(livros_site)} de {len(nomes)} | capítulos: {len(caps_site)} de {len(caps_fonte)} | faltando: {len(falta_livro)} livros, {len(falta_cap)} capítulos")
    n_links = sum(len(r.links) for r in lidos.values())
    dizer(f"Links internos: {n_links} conferidos, quebrados: {len(quebrados)}")
    for q in quebrados[:20]:
        dizer("  " + q)
    dizer("Links para fora da pasta (no biblialivre.app.br): " + ", ".join(sorted(fora)))
    rep_t = {k: v for k, v in titulos.items() if len(v) > 1}
    rep_d = {k: v for k, v in descs.items() if len(v) > 1}
    dizer(f"Títulos repetidos: {len(rep_t)} | descrições repetidas: {len(rep_d)}")
    dizer(f"Problemas de title/description/canonical: {len(problemas)}")
    for q in problemas[:20]:
        dizer("  " + q)
    dizer(f"HTML básico com problema: {len(html_ruim)} de {len(htmls)} páginas")
    for q in html_ruim[:20]:
        dizer("  " + q)

    # ---------- palavras proibidas (todos os arquivos de texto) ----------
    achados = []
    for p in paginas:
        if p.endswith((".html", ".css", ".js", ".xml", ".txt")):
            texto = open(p, "rb").read().decode("utf-8")
            # A palavra "criança" pode estar no texto bíblico; a regra vale para o resto do site.
            sem_biblia = re.sub(r'<div class="texto">.*?</div>', "", texto, flags=re.S)
            for rot, rx in PROIBIDOS:
                for m in rx.finditer(sem_biblia if rot == "criança" else texto):
                    achados.append(f"{rot}: {os.path.relpath(p, SITE)} -> {m.group(0)}")
    dizer(f"Proibidos (e-mail, nome completo da Bíblia inglesa, criança, YouTube, sponsored, versões protegidas, anúncios): {len(achados)}")
    for q in achados[:20]:
        dizer("  " + q)

    # ---------- sitemap e pastas ----------
    sm = open(os.path.join(SITE, "sitemap.xml"), encoding="utf-8").read()
    locs = re.findall(r"<loc>([^<]+)</loc>", sm)
    canon = sorted(r.canon for p, r in lidos.items() if p not in redir)
    sm_ok = sorted(locs) == canon
    dizer(f"Sitemap: {len(locs)} URLs; iguais aos canonical das {len(canon)} páginas: {sm_ok}")
    sem_index = [os.path.relpath(d, SITE) for d, _, fs in os.walk(SITE) if "index.html" not in fs]
    dizer(f"Pastas: {sum(1 for _ in os.walk(SITE))}, sem index.html: {len(sem_index)} {sem_index}")
    soltos = [f for f in os.listdir(os.path.dirname(SITE)) if f != os.path.basename(SITE)]
    dizer(f"Arquivos soltos fora de biblia-traduzida/: {len(soltos)} {soltos}")

    total = sum(os.path.getsize(p) for p in paginas)
    maior = sorted(((os.path.getsize(p), p) for p in htmls), reverse=True)
    dizer(f"Arquivos: {len(paginas)} ({len(htmls)} HTML) | total {total/1024/1024:.2f} MB")
    dizer("Maiores páginas: " + "; ".join(f"{os.path.relpath(p, SITE)} {s/1024:.1f} KB" for s, p in maior[:3]))

    ok = not (faltando or a_mais or diferentes or quebrados or problemas or rep_t or rep_d
              or html_ruim or achados or sem_index or soltos or falta_livro or falta_cap) and sm_ok
    dizer("RESULTADO: " + ("PASSOU" if ok else "FALHOU"))
    with open(os.path.join(RAIZ, "_docs", "verificacao.txt"), "w", encoding="utf-8", newline="\n") as fh:
        fh.write("\n".join(rel) + "\n")
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
