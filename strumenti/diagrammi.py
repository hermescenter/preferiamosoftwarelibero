"""Diagrammi del processo (#21): sorgenti Mermaid in `docs/processo/*.mmd` → SVG statici in `docs/_includes/processo/`.

Il sito non carica Mermaid né altre risorse esterne (AGENTS.md § 6): gli SVG si generano qui, con Chrome headless e una
copia di Mermaid fissata per versione e sha256 in `lavoro/vendor/` (scaricata da npm se manca), e si includono nelle
pagine con `{% include processo/<nome>.svg %}`.

    python3 strumenti/diagrammi.py
"""
import hashlib, html, json, re, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "docs" / "processo"
OUT = ROOT / "docs" / "_includes" / "processo"
LAV = ROOT / "lavoro" / "diagrammi"
VERSIONE, SHA = "11.4.1", "a43bc1afd446f9c4cc66ac5dd45d02e8d65e26fc5344ec0ef787f88d6ddb6f9e"
JS = ROOT / "lavoro" / "vendor" / f"mermaid-{VERSIONE}.min.js"
CONFIG = {
    "startOnLoad": False, "theme": "base", "securityLevel": "strict", "htmlLabels": False,
    "flowchart": {"htmlLabels": False, "curve": "basis", "nodeSpacing": 30, "rankSpacing": 40, "padding": 10},
    "state": {"htmlLabels": False},
    "themeVariables": {"fontFamily": "Titillium Web, Geneva, Tahoma, sans-serif", "fontSize": "15px",
                       "primaryColor": "#e3f4ec", "primaryBorderColor": "#007A52", "primaryTextColor": "#17324d",
                       "lineColor": "#5c6f82", "secondaryColor": "#fff8e6", "tertiaryColor": "#f5f7fa",
                       "edgeLabelBackground": "#ffffff", "clusterBkg": "#f5f7fa", "clusterBorder": "#c5d3e0"},
}


def mermaid():
    if not JS.exists():
        JS.parent.mkdir(parents=True, exist_ok=True)
        subprocess.run(["npm", "pack", f"mermaid@{VERSIONE}", "--silent"], cwd=JS.parent, check=True)
        subprocess.run(["tar", "xzf", f"mermaid-{VERSIONE}.tgz", "package/dist/mermaid.min.js"], cwd=JS.parent, check=True)
        (JS.parent / "package" / "dist" / "mermaid.min.js").rename(JS)
    if hashlib.sha256(JS.read_bytes()).hexdigest() != SHA:
        sys.exit(f"sha256 di {JS} diverso da quello atteso")
    return JS


def rendi(nome, codice):
    LAV.mkdir(parents=True, exist_ok=True)
    pagina = LAV / f"{nome}.html"
    pagina.write_text(f"""<!doctype html><meta charset="utf-8">
<link rel="stylesheet" href="file://{ROOT / 'docs' / 'assets' / 'vendor' / 'bootstrap-italia' / 'css' / 'bootstrap-italia.min.css'}">
<body><div id="out"></div>
<script src="file://{mermaid()}"></script>
<script>
mermaid.initialize({json.dumps(CONFIG)});
document.fonts.load('15px "Titillium Web"').then(() => mermaid.render("d-{nome}", {json.dumps(codice)})).then(r => {{ document.getElementById("out").innerHTML = r.svg; }})
  .catch(e => {{ document.getElementById("out").textContent = "ERRORE " + e; }});
</script>""", encoding="utf-8")
    r = subprocess.run(["flock", "-s", "/var/lock/chrome-condiviso.lock", "google-chrome", "--headless=new", "--no-sandbox",
                        "--disable-gpu", f"--user-data-dir={ROOT / 'lavoro' / 'chrome-profilo'}", "--allow-file-access-from-files",
                        "--virtual-time-budget=15000", "--dump-dom", f"file://{pagina}"], capture_output=True, text=True, timeout=120)
    m = re.search(r'<div id="out">(.*)</div>', r.stdout, re.S)
    if not m or "<svg" not in m.group(1):
        sys.exit(f"{nome}: rendering fallito: {(m.group(1) if m else r.stderr)[:500]}")
    svg = m.group(1).strip()
    # SVG accessibile e adattabile: ruolo, titolo dalla prima riga di commento %% del sorgente, larghezza fluida
    titolo = next((l[2:].strip() for l in codice.splitlines() if l.startswith("%%") and not l.startswith("%%{")), nome)
    svg = re.sub(r"^<svg ", f'<svg role="img" aria-labelledby="t-{nome}" ', svg, count=1)
    svg = re.sub(r"(<svg[^>]*>)", rf'\1<title id="t-{nome}">{html.escape(titolo)}</title>', svg, count=1)
    return svg


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    for f in sorted(SRC.glob("*.mmd")):
        svg = rendi(f.stem, f.read_text(encoding="utf-8"))
        (OUT / f"{f.stem}.svg").write_text(svg + "\n", encoding="utf-8")
        print(f"{f.stem}.svg {len(svg) // 1024} kB")


if __name__ == "__main__":
    main()
