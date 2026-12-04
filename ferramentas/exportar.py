#!/usr/bin/env python3
"""Exporta a Bíblia Traduzida (Versão 12.2026) em json, txt e md, de Gênesis a Apocalipse.

Fonte: a oficina ../biblia-ptbr-traducao/traducao/NN-LIVRO.json (não é editada aqui).
Rodar de novo sempre que o texto mudar:  python3 ferramentas/exportar.py
"""
import json
import pathlib
import shutil

AQUI = pathlib.Path(__file__).resolve().parent.parent
OFICINA = AQUI.parent / "biblia-ptbr-traducao"
ORIGEM = OFICINA / "traducao"
TEXTO = AQUI / "texto"
VERSAO = "Versão 12.2026"

for formato in ("json", "txt", "md"):
    pasta = TEXTO / formato
    if pasta.exists():
        shutil.rmtree(pasta)
    pasta.mkdir(parents=True)

arquivos = sorted(ORIGEM.glob("[0-9][0-9]-*.json"))
assert len(arquivos) == 66, f"esperava 66 livros, achei {len(arquivos)}"

total = 0
indice = []
for arq in arquivos:
    versos = json.loads(arq.read_text(encoding="utf-8"))
    nome = versos[0]["livro"]
    base = arq.stem  # ex.: 01-GENESIS
    total += len(versos)
    indice.append((base, nome, max(v["cap"] for v in versos), len(versos)))

    # json: igual à oficina
    (TEXTO / "json" / arq.name).write_text(
        json.dumps(versos, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")

    # txt: uma linha por versículo -> "Livro cap:vers texto"
    linhas = [f"{nome} {v['cap']}:{v['vers']} {v['texto']}" for v in versos]
    (TEXTO / "txt" / f"{base}.txt").write_text("\n".join(linhas) + "\n", encoding="utf-8")

    # md: título do livro, um subtítulo por capítulo
    md = [f"# {nome}", "", f"Bíblia Traduzida – {VERSAO}", ""]
    cap = None
    for v in versos:
        if v["cap"] != cap:
            cap = v["cap"]
            md += ["", f"## {nome} {cap}", ""]
        md.append(f"**{v['vers']}** {v['texto']}  ")
    (TEXTO / "md" / f"{base}.md").write_text("\n".join(md).strip() + "\n", encoding="utf-8")

# índice dos livros
tab = ["# Índice dos livros", "", f"Bíblia Traduzida – {VERSAO}. {total:,} versículos.".replace(",", "."), "",
       "| Nº | Livro | Capítulos | Versículos | Arquivos |", "|---|---|---|---|---|"]
for base, nome, caps, n in indice:
    tab.append(f"| {base[:2]} | {nome} | {caps} | {n} | "
               f"[json](json/{base}.json) · [txt](txt/{base}.txt) · [md](md/{base}.md) |")
(TEXTO / "INDICE.md").write_text("\n".join(tab) + "\n", encoding="utf-8")

print(f"OK: 66 livros, {total} versículos, 3 formatos em {TEXTO}")
