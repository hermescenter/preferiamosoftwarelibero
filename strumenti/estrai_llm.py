"""Estrazione LLM dei metadati di ogni gara aperta (#16), con il prompt e lo schema di prompt/estrazione-gara.md.

Materiali per ogni avviso: riga PVL (dati/gare/gare-aperte.csv), testo della pagina della gara e testi dei documenti
scaricati da strumenti/arricchisci.py (lavoro/gare/). Motore: Claude Code headless (`claude -p --json-schema`), nessuno
strumento abilitato. Dopo l'estrazione, controlli deterministici: ogni citazione deve comparire nei materiali.

    python3 strumenti/estrai_llm.py [--solo ID_AVVISO] [--max N] [--rifai]
Uscita: dati/gare/estrazioni.json (una voce per avviso, con versione del prompt, modello, sha256 dei materiali).
"""
import concurrent.futures, csv, datetime as dt, hashlib, threading, json, re, subprocess, sys
from pathlib import Path

from bs4 import BeautifulSoup

ROOT = Path(__file__).resolve().parents[1]
PROMPT = ROOT / "prompt" / "estrazione-gara.md"
ARR = ROOT / "dati" / "gare" / "arricchimento.json"
GARE = ROOT / "dati" / "gare" / "gare-aperte.csv"
OUT = ROOT / "dati" / "gare" / "estrazioni.json"
LAV = ROOT / "lavoro" / "gare"
MAX_PAGINA, MAX_DOC, MAX_TOT = 25_000, 60_000, 160_000


def carica_prompt(percorso=PROMPT):
    t = Path(percorso).read_text(encoding="utf-8")
    meta = dict(re.findall(r"^(\w+):\s*\"?([^\"\n]*)\"?$", t.split("---")[1], re.M))
    prompt = re.search(r"<!-- prompt -->\n(.*?)<!-- /prompt -->", t, re.S).group(1).strip()
    schema = json.loads(re.search(r"```json\n(.*?)```", t, re.S).group(1))
    return meta, prompt, schema


def norm(s):
    return re.sub(r"\s+", " ", (s or "")).strip().lower()


def materiali(av, righe):
    parti = ["## PVL (scheda dell'avviso)"]
    for r in righe:
        parti.append(json.dumps({k: r[k] for k in ("cig", "denominazione_sa", "oggetto", "oggetto_lotto", "cpv_codice", "cpv_testo",
                                                   "importo", "tipologia", "procedura", "data_pubblicazione", "termine_offerte",
                                                   "documenti_di_gara_link")}, ensure_ascii=False))
    if av.get("sha256_pagina"):
        html = (LAV / "pagine" / f"{av['sha256_pagina']}.html").read_text(encoding="utf-8", errors="replace")
        testo = BeautifulSoup(html, "html.parser").get_text("\n", strip=True)
        parti.append(f"## pagina ({av.get('url_finale') or av['url']})\n" + testo[:MAX_PAGINA])
    tot = sum(len(p) for p in parti)
    for d in av.get("documenti", []):
        if d.get("esito") != "scaricato" or not d.get("caratteri_testo"):
            continue
        t = (LAV / "testo" / f"{d['sha256']}.txt").read_text(encoding="utf-8", errors="replace")[:MAX_DOC]
        if tot + len(t) > MAX_TOT:
            t = t[:max(0, MAX_TOT - tot)]
        if t:
            parti.append(f"## documento: {d.get('nome_file') or d['testo']}\n{t}")
            tot += len(t)
    return "\n\n".join(parti)


def chiama(prompt, schema, modello):
    cmd = ["claude", "-p", "--output-format", "json", "--json-schema", json.dumps(schema), "--model", modello, "--tools", ""]
    for _ in range(3):
        r = subprocess.run(cmd, input=prompt, capture_output=True, text=True, timeout=900, cwd=str(LAV))
        try:
            d = json.loads(r.stdout)
            if not d.get("is_error") and d.get("structured_output") is not None:
                return d["structured_output"], d.get("total_cost_usd")
        except ValueError:
            pass
    raise RuntimeError("claude -p non ha prodotto un'estrazione valida: " + r.stderr[-300:])


def controlla(est, testo, pvl_termine):
    """Citazioni presenti nei materiali; coerenza delle date. Restituisce l'elenco dei controlli falliti."""
    t, falliti = norm(testo), []

    def cit(campo, x):
        c = x.get("citazione") if isinstance(x, dict) else None
        if c and norm(c)[:120] not in t:
            falliti.append(f"citazione_non_trovata:{campo}")
            x["citazione_non_trovata"] = True
    for campo in ("termine_offerte", "termine_chiarimenti", "canale_chiarimenti", "pubblicazione_risposte", "registrazione_necessaria"):
        cit(campo, est.get(campo) or {})
    for i, p in enumerate(est.get("prodotti_indicati") or []):
        cit(f"prodotti_indicati[{i}]", p)
    for i, p in enumerate(est.get("software_libero_riuso") or []):
        cit(f"software_libero_riuso[{i}]", p)
    to = (est.get("termine_offerte") or {}).get("data") or ""
    tc = (est.get("termine_chiarimenti") or {}).get("data") or ""
    if to and pvl_termine and to[:10] != pvl_termine[:10]:
        falliti.append(f"termine_offerte_diverso_da_pvl:{to[:10]}≠{pvl_termine[:10]}")
    if to and tc and tc[:10] > to[:10]:
        falliti.append("termine_chiarimenti_dopo_termine_offerte")
    return falliti


def main():
    meta, prompt, schema = carica_prompt()
    solo = sys.argv[sys.argv.index("--solo") + 1] if "--solo" in sys.argv else None
    mx = int(sys.argv[sys.argv.index("--max") + 1]) if "--max" in sys.argv else None
    righe = {}
    for r in csv.DictReader(GARE.open(encoding="utf-8")):
        righe.setdefault(r["id_avviso"], []).append(r)
    avvisi = json.loads(ARR.read_text(encoding="utf-8"))["avvisi"]
    prec = {x["id_avviso"]: x for x in json.loads(OUT.read_text(encoding="utf-8"))["avvisi"]} if OUT.exists() else {}
    da_fare = []
    for av in avvisi:
        if (solo and av["id_avviso"] != solo) or av["id_avviso"] not in righe:
            continue
        mat = materiali(av, righe[av["id_avviso"]])
        h = hashlib.sha256((meta["versione"] + mat).encode()).hexdigest()
        if not ("--rifai" in sys.argv) and prec.get(av["id_avviso"], {}).get("sha256_ingresso") == h:
            continue
        if not av.get("sha256_pagina") and not av.get("documenti"):
            prec[av["id_avviso"]] = {"id_avviso": av["id_avviso"], "esito": "nessun materiale oltre la PVL", "sha256_ingresso": h}
            continue
        da_fare.append((av, mat, h))
    da_fare = da_fare[:mx] if mx is not None else da_fare
    blocco, fatti = threading.Lock(), [0]

    def uno(x):
        av, mat, h = x
        try:
            est, costo = chiama(f"{prompt}\n\n# Materiali\n\n{mat}", schema, meta["modello"])
            rec = {"id_avviso": av["id_avviso"], "esito": "ok", "prompt": f"{meta['nome']} {meta['versione']}",
                   "modello": meta["modello"], "data": dt.date.today().isoformat(), "caratteri_ingresso": len(mat),
                   "sha256_ingresso": h, "costo_usd": costo, "estrazione": est,
                   "controlli_falliti": controlla(est, mat, righe[av["id_avviso"]][0]["termine_offerte"])}
        except Exception as e:
            rec = {"id_avviso": av["id_avviso"], "esito": f"errore: {e}"[:300], "sha256_ingresso": h}
        with blocco:
            prec[av["id_avviso"]] = rec
            fatti[0] += 1
            print(f"{fatti[0]}/{len(da_fare)} {av['id_avviso'][:8]} {rec['esito'][:40]} controlli falliti: {len(rec.get('controlli_falliti', []))}", flush=True)
            OUT.write_text(json.dumps({"avvisi": [prec[k] for k in righe if k in prec]}, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")

    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as ex:
        list(ex.map(uno, da_fare))
    OUT.write_text(json.dumps({"avvisi": [prec[k] for k in righe if k in prec]}, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
