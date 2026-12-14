"""docs/llms-full.txt (#18): il testo di tutte le pagine del sito in un solo file Markdown, per gli assistenti AI (GEO).
Segue l'ordine di docs/llms.txt; toglie il front matter e risolve le variabili Liquid più comuni. Le pagine generate in
HTML (dashboard delle gare) entrano come testo semplice, senza l'elenco completo (che sta nei dati CSV/JSON).
    python3 strumenti/llms_full.py      # lo chiama anche strumenti/aggiorna_gare.sh
"""
import datetime as dt, re
from pathlib import Path

from bs4 import BeautifulSoup

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "docs"
CFG = (DOCS / "_config.yml").read_text(encoding="utf-8")
SITO = re.search(r"^url:\s*(\S+)", CFG, re.M).group(1).rstrip("/")
REPO = re.search(r"^repo:\s*(\S+)", CFG, re.M).group(1)


def liquid(t):
    t = t.replace("{{ site.repo }}", REPO).replace("{{site.repo}}", REPO)
    t = re.sub(r"\{\{\s*'([^']*)'\s*\|\s*(?:relative|absolute)_url\s*\}\}", lambda m: SITO + m.group(1), t)
    t = re.sub(r"\{%-?.*?-?%\}", "", t, flags=re.S)
    return re.sub(r"\{\{.*?\}\}", "", t, flags=re.S)


def file_di(url):
    rel = url[len(SITO):].lstrip("/")
    for c in ([rel] if rel.endswith((".html", ".md")) else []) + [rel.replace(".html", ".md"), rel + "index.md", rel + "index.html", "index.html" if rel == "" else ""]:
        if c and (DOCS / c).is_file():
            return DOCS / c
    return None


def main():
    indice = liquid((DOCS / "llms.txt").read_text(encoding="utf-8").split("---", 2)[2])
    parti = [f"# Preferiamo Software Libero — testo completo del sito\n\nGenerato il {dt.date.today().isoformat()} da strumenti/llms_full.py. "
             f"Indice: {SITO}/llms.txt · Licenza dei testi: CC BY-SA 4.0.\n"]
    for titolo, url in re.findall(r"^- \[([^\]]+)\]\((\S+?)\)", indice, re.M):
        if not url.startswith(SITO):
            continue
        f = file_di(url)
        if not f:
            continue
        testo = f.read_text(encoding="utf-8").split("---", 2)[2]
        if f.suffix == ".html":
            s = BeautifulSoup(liquid(testo), "html.parser")
            for x in s.select("script, style, form, #gare tbody"):
                x.decompose()
            testo = s.get_text("\n", strip=True)
        parti.append(f"\n\n---\n\n## {titolo}\n\nFonte: {url}\n\n{liquid(testo).strip()}")
    (DOCS / "llms-full.txt").write_text("".join(parti) + "\n", encoding="utf-8")
    print("llms-full.txt:", sum(len(p) for p in parti), "caratteri,", len(parti) - 1, "pagine")


if __name__ == "__main__":
    main()
