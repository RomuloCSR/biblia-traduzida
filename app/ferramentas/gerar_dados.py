#!/usr/bin/env python3
"""Bíblia Traduzida - apps 1.0: gera app/ui/dados/biblia.js a partir dos 66 JSON.

Fonte única (só leitura): texto/json/NN-LIVRO.json, neste mesmo repositório
(campos livro, cap, vers, texto). O texto é copiado como está, sem nenhuma mudança.
Uso (WSL):  python3 app/ferramentas/gerar_dados.py [pasta-dos-json]
Depois rode conferir_dados.py (tem que dar "RESULTADO: OK, iguais").
"""
import glob
import json
import os
import re
import sys
import unicodedata

AQUI = os.path.dirname(os.path.abspath(__file__))
APP = os.path.dirname(AQUI)
DOCS = os.path.dirname(os.path.dirname(APP))  # .../Documents
FONTE_PADRAO = os.path.join(os.path.dirname(APP), "texto", "json")  # o texto deste mesmo repositorio
SAIDA = os.path.join(APP, "ui", "dados", "biblia.js")


def slug(nome):
    """Igual ao gerar_site.py do site (para o link do capítulo no Copiar/Enviar)."""
    s = unicodedata.normalize("NFD", nome)
    s = "".join(c for c in s if unicodedata.category(c) != "Mn").lower()
    return re.sub(r"[^a-z0-9]+", "-", s).strip("-")


def ler(fonte):
    arquivos = sorted(f for f in glob.glob(os.path.join(fonte, "*.json"))
                      if re.match(r"^\d\d-.+\.json$", os.path.basename(f)))
    if len(arquivos) != 66:
        sys.exit("esperava 66 livros, achei %d" % len(arquivos))
    livros = []
    for arq in arquivos:
        with open(arq, "rb") as fh:
            dados = json.loads(fh.read().decode("utf-8"))
        nomes = {d["livro"] for d in dados}
        if len(nomes) != 1:
            sys.exit(f"{arq}: mais de um nome de livro")
        caps = {}
        for d in dados:
            caps.setdefault(int(d["cap"]), []).append((int(d["vers"]), d["texto"]))
        if sorted(caps) != list(range(1, len(caps) + 1)):
            sys.exit(f"{arq}: capítulos faltando")
        lista = []
        for c in sorted(caps):
            vs = caps[c]
            if [v for v, _ in vs] != list(range(1, len(vs) + 1)):
                sys.exit(f"{arq}: versículos fora de ordem no capítulo {c}")
            lista.append([t for _, t in vs])
        nome = nomes.pop()
        livros.append({"n": nome, "s": slug(nome), "c": lista})
    return livros


def main():
    fonte = sys.argv[1] if len(sys.argv) > 1 else FONTE_PADRAO
    livros = ler(fonte)
    os.makedirs(os.path.dirname(SAIDA), exist_ok=True)
    partes = [json.dumps(l, ensure_ascii=False, separators=(",", ":")) for l in livros]
    texto = ("/* Bíblia Traduzida - Versão 12.2026. GERADO por app/ferramentas/gerar_dados.py\n"
             "   a partir dos 66 JSON. Não edite à mão. */\n"
             "window.BIBLIA = {\"livros\":[\n" + ",\n".join(partes) + "\n]};\n")
    with open(SAIDA, "wb") as fh:
        fh.write(texto.encode("utf-8"))
    n = sum(len(cap) for l in livros for cap in l["c"])
    print(f"gerado {SAIDA}: livros={len(livros)} versiculos={n}")


if __name__ == "__main__":
    main()
