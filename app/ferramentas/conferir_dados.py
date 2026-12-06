#!/usr/bin/env python3
"""Bíblia Traduzida - apps 1.0: confere, versículo por versículo, que app/ui/dados/biblia.js
é igual aos 66 JSON (livro, capítulo, versículo e texto, byte a byte).
Uso (WSL):  python3 app/ferramentas/conferir_dados.py [pasta-dos-json]
Saída final: "RESULTADO: OK, iguais" ou "RESULTADO: FALHOU".
"""
import glob
import json
import os
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
APP = os.path.dirname(AQUI)
DOCS = os.path.dirname(os.path.dirname(APP))
FONTE_PADRAO = os.path.join(os.path.dirname(APP), "texto", "json")  # o texto deste mesmo repositorio
DADOS = os.path.join(APP, "ui", "dados", "biblia.js")
URLS_SITE = os.path.join(AQUI, "livros-urls.tsv")  # copia dentro do projeto


def main():
    fonte = sys.argv[1] if len(sys.argv) > 1 else FONTE_PADRAO
    with open(DADOS, "rb") as fh:
        js = fh.read().decode("utf-8")
    ini = js.index("window.BIBLIA = ") + len("window.BIBLIA = ")
    fim = js.rindex(";")
    app = json.loads(js[ini:fim])["livros"]

    erros = []
    arquivos = sorted(glob.glob(os.path.join(fonte, "[0-9][0-9]-*.json")))
    if len(arquivos) != 66 or len(app) != 66:
        erros.append(f"livros: json={len(arquivos)} app={len(app)}")
    total = vazios = 0
    for i, arq in enumerate(arquivos[:66]):
        with open(arq, "rb") as fh:
            dados = json.loads(fh.read().decode("utf-8"))
        lv = app[i] if i < len(app) else {"n": "", "c": []}
        n_app = sum(len(c) for c in lv["c"])
        if n_app != len(dados):
            erros.append(f"{os.path.basename(arq)}: json={len(dados)} app={n_app} versículos")
        for d in dados:
            total += 1
            if not d["texto"].strip():
                vazios += 1
            c, v = int(d["cap"]), int(d["vers"])
            try:
                t = lv["c"][c - 1][v - 1]
            except IndexError:
                erros.append(f"{d['livro']} {c}:{v} falta no app")
                continue
            if d["livro"] != lv["n"]:
                erros.append(f"{d['livro']} {c}:{v} nome do livro diferente: {lv['n']}")
            if t != d["texto"]:
                erros.append(f"{d['livro']} {c}:{v} texto diferente")
    # O link do capítulo (Copiar/Enviar) usa a mesma pasta do site.
    if os.path.exists(URLS_SITE):
        with open(URLS_SITE, encoding="utf-8") as fh:
            linhas = fh.read().splitlines()[1:]
        for i, ln in enumerate(linhas):
            pasta = ln.split("\t")[2].rstrip("/")
            if i < len(app) and app[i]["s"] != pasta:
                erros.append(f"link: {app[i]['n']} app={app[i]['s']} site={pasta}")
        print(f"links conferidos com o site: {len(linhas)} livros")
    print(f"livros={len(app)} versiculos conferidos={total} (sem texto na fonte: {vazios})")
    for e in erros[:30]:
        print("ERRO:", e)
    print("RESULTADO: OK, iguais" if not erros and total == 31103 else "RESULTADO: FALHOU")
    sys.exit(0 if not erros and total == 31103 else 1)


if __name__ == "__main__":
    main()
