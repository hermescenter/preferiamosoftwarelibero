#!/usr/bin/env python3
"""Controlla (copiato da Valutazione Comparativa) che il sito in docs/ sia allineato prima del push (AGENTS.md § 2).

- ogni pagina del sito (.md/.html con front matter) è elencata in docs/llms.txt
  (tranne quelle in ESCLUSE, con il motivo);
- i link relativi nelle pagine Markdown puntano a file esistenti;
- Bootstrap Italia in copia locale corrisponde a SHA256SUMS e nessuna pagina carica risorse da CDN.
Uso: python3 strumenti/controlla_sito.py
"""
import hashlib
import re
import sys
from pathlib import Path

DOCS = Path(__file__).resolve().parent.parent / "docs"
ESCLUSE = {"404.md": "pagina di errore", "llms.txt": "è l'indice stesso", "robots.txt": "file tecnico"}
CDN = re.compile(r'(?:src|href)="https?://(?:cdn\.|unpkg|fonts\.googleapis|fonts\.gstatic)[^"]*"')


def pagine():
    for f in sorted(DOCS.rglob("*")):
        if f.suffix not in (".md", ".html") or "_site" in f.parts or "vendor" in f.parts or f.parts[-2:-1] == ("_layouts",):
            continue
        rel = f.relative_to(DOCS).as_posix()
        if rel in ESCLUSE or not f.read_text(encoding="utf-8").startswith("---"):
            continue
        yield f, rel


def url_di(rel):
    if rel == "index.html":
        return "'/'"
    if rel.endswith("index.md"):
        return f"'/{rel[:-len('index.md')]}'"
    return "'/" + re.sub(r"\.md$", ".html", rel) + "'"


def main():
    errori = []
    llms = (DOCS / "llms.txt").read_text(encoding="utf-8")
    for f, rel in pagine():
        if url_di(rel) not in llms:
            errori.append(f"{rel}: manca in llms.txt (atteso {url_di(rel)})")
        testo = f.read_text(encoding="utf-8")
        if CDN.search(testo):
            errori.append(f"{rel}: carica risorse da CDN")
        if f.suffix == ".md":
            for link in re.findall(r"\]\(([^)#\s]+)", testo):
                if re.match(r"[a-z]+:|/|\{", link):
                    continue
                dest = (f.parent / link).resolve()
                alt = dest.with_suffix(".md") if dest.suffix == ".html" else dest
                if not dest.exists() and not alt.exists() and not (dest / "index.md").exists():
                    errori.append(f"{rel}: link interrotto {link}")
    layout = (DOCS / "_layouts/default.html").read_text(encoding="utf-8")
    if CDN.search(layout):
        errori.append("_layouts/default.html: carica risorse da CDN")
    vendor = DOCS / "assets/vendor/bootstrap-italia"
    for riga in (vendor / "SHA256SUMS").read_text().splitlines():
        h, nome = riga.split(maxsplit=1)
        if hashlib.sha256((vendor / nome).read_bytes()).hexdigest() != h:
            errori.append(f"vendor: {nome} non corrisponde a SHA256SUMS")
    for e in errori:
        print("ERRORE", e)
    print("tutto allineato" if not errori else f"{len(errori)} problemi")
    return 1 if errori else 0


if __name__ == "__main__":
    sys.exit(main())
