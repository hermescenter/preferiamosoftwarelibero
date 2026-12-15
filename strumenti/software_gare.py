"""Base dati dei software di e-procurement delle gare (#23).

Ingresso: l'estratto 2026 dei bandi PVL di analisi-spesa-ict (lavoro/backtest/bandi/bandi-*.csv, #7, #17), un avviso
per riga di gara. Per ogni **istanza** (dominio del link «documenti di gara») conta avvisi, gare di software ed enti;
apre una pagina pubblica dell'istanza (un avviso a caso e la radice del dominio) e cerca le **impronte** del software
(percorsi, «powered by», risorse statiche, titolo). Ogni attribuzione conserva la prova (regola e brano). Solo lettura
di pagine pubbliche, una richiesta per dominio: nessuna registrazione, nessun invio.

    python3 strumenti/software_gare.py [--min-avvisi N] [--rifai]
Uscite: dati/piattaforme/istanze.csv, dati/piattaforme/software.json; cache delle pagine in lavoro/software/.
"""
import collections, concurrent.futures, csv, datetime as dt, glob, hashlib, json, re, sys, urllib.parse
from pathlib import Path

import requests
from bs4 import BeautifulSoup

ROOT = Path(__file__).resolve().parents[1]
LAV = ROOT / "lavoro" / "software"
OUTD = ROOT / "dati" / "piattaforme"
UA = {"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0 Safari/537.36",
      "Accept-Language": "it-IT,it;q=0.9"}
csv.field_size_limit(10_000_000)

# (software, produttore se noto da fonte pubblica o None, tipo, espressione su URL + pagina). La prima che corrisponde.
# tipo: eproc = piattaforma di e-procurement; albo = albo pretorio, amministrazione trasparente o sito istituzionale; altro
IMPRONTE = [
    ("PortaleAppalti", "Maggioli", "eproc", r"portaleappalti|/ppgare|ppgare_|maggioli.{0,40}appalti"),
    ("Appalti&Contratti e-procurement", "Maggioli", "eproc", r"appaltiecontratti"),
    ("Traspare", None, "eproc", r"traspare\.com|\btraspare\b(?!nz)"),
    ("TuttoGare", "Studio Amica", "eproc", r"tuttogare|studio ?amica"),
    ("Asmecomm", "Asmel", "eproc", r"asmecomm"),
    ("Jaggaer (ex BravoSolution)", "Jaggaer", "eproc", r"jaggaer|bravosolution|/esop/|bravo_|/web/login\.html"),
    ("DigitalPA acquistitelematici", "DigitalPA", "eproc", r"acquistitelematici|digitalpa"),
    ("Sintel", "ARIA (Regione Lombardia)", "eproc", r"sintel|ariaspa"),
    ("SATER", "Intercent-ER (Regione Emilia-Romagna)", "eproc", r"intercenter|\bsater\b"),
    ("START", "Regione Toscana", "eproc", r"start\.toscana"),
    ("MEPA / Acquisti in rete", "Consip", "eproc", r"acquistinretepa|consip\.it"),
    ("Albofornitori.it", None, "eproc", r"albofornitori"),
    ("Net4market", "Net4market-CSAmed", "eproc", r"net4market|csamed"),
    ("Aflink", None, "eproc", r"aflink"),
    ("EmPULIA", "InnovaPuglia", "eproc", r"empulia"),
    ("SardegnaCAT", "Regione Sardegna", "eproc", r"sardegnacat"),
    ("STELLA", "Regione Lazio", "eproc", r"centraleacquisti\.regione\.lazio|stella\.regione\.lazio"),
    ("SIAPS", "So.Re.Sa.", "eproc", r"soresa"),
    ("eAppalti FVG", "Insiel", "eproc", r"eappalti|insiel"),
    ("i-Faber", None, "eproc", r"i-?faber"),
    ("U-Buy", None, "eproc", r"\bu-buy\b"),
    ("Garetelematiche.info", None, "eproc", r"garetelematiche"),
    ("Halley (albo e trasparenza)", "Halley Informatica", "albo", r"halleyweb|halley"),
    ("Urbi (albo e trasparenza)", "PA Digitale", "albo", r"cloud\.urbi|urbi\.it"),
    ("Madisoft Nuvola (scuole)", "Madisoft", "albo", r"madisoft"),
    ("Banca dati ANAC", "ANAC", "altro", r"anticorruzione\.it"),
]
RX = [(s, p, t, re.compile(rx, re.I)) for s, p, t, rx in IMPRONTE]
RX_PIATTAFORMA = re.compile(r"e-?procurement|piattaforma (telematica|di approvvigionamento|digitale)|gare telematiche|albo fornitori|portale (gare|appalti|acquisti)", re.I)
RX_REG = re.compile(r"registra(zione|ti|rsi)|iscrizione|accreditamento|nuovo (utente|operatore)|operatori economici", re.I)


def sha(s):
    return hashlib.sha256(s.encode()).hexdigest()[:16]


def carica_avvisi():
    f = sorted(glob.glob(str(ROOT / "lavoro" / "backtest" / "bandi" / "bandi-2[0-9][0-9][0-9]-*.csv")))[-1]
    av = {}
    for r in csv.DictReader(open(f, encoding="utf-8")):
        a = av.setdefault(r["id_avviso"], {"id_avviso": r["id_avviso"], "url": (r["documenti_di_gara_link"] or "").split(" | ")[0].strip(),
                                           "cf_sa": r["cf_sa"], "ente": r["denominazione_sa"], "software": False, "data": r.get("prima_pubblicazione")})
        a["software"] = a["software"] or bool(r.get("software"))
    return Path(f).name, list(av.values())


def host(u):
    return urllib.parse.urlparse(u).netloc.lower().removeprefix("www.")


def apri(url):
    """Pagina pubblica, con cache per indirizzo. Restituisce (stato, url finale, testo utile per le impronte)."""
    LAV.mkdir(parents=True, exist_ok=True)
    f = LAV / f"{sha(url)}.json"
    if f.exists() and "--rifai" not in sys.argv:
        return json.loads(f.read_text(encoding="utf-8"))
    try:
        r = requests.get(url, headers=UA, timeout=20, allow_redirects=True)
        s = BeautifulSoup(r.text[:2_000_000], "html.parser")
        risorse = " ".join(x.get("src") or x.get("href") or "" for x in s.find_all(["script", "link", "img", "a"])[:400])
        gen = " ".join(m.get("content", "") for m in s.find_all("meta", attrs={"name": re.compile("generator|author", re.I)}))
        piede = " ".join(t.get_text(" ", strip=True) for t in s.find_all(["footer"])[:2])[:1500]
        rec = {"stato": r.status_code, "url_finale": r.url, "titolo": (s.title.get_text(strip=True) if s.title else "")[:200],
               "generatore": gen[:300], "piede": piede, "risorse": risorse[:6000],
               "testo": s.get_text(" ", strip=True)[:6000]}
    except Exception as e:
        rec = {"stato": None, "url_finale": url, "errore": type(e).__name__, "titolo": "", "generatore": "", "piede": "", "risorse": "", "testo": ""}
    f.write_text(json.dumps(rec, ensure_ascii=False), encoding="utf-8")
    return rec


def riconosci(urls, pagine):
    """Prima regola che corrisponde: prima sugli indirizzi, poi sulle pagine (titolo, generatore, piè di pagina, risorse, testo)."""
    campi = [("indirizzo", " ".join(urls))]
    for p in pagine:
        campi += [("indirizzo finale", p.get("url_finale") or ""), ("titolo", p["titolo"]), ("generatore", p["generatore"]),
                  ("piè di pagina", p["piede"]), ("risorse", p["risorse"]), ("testo", p["testo"])]
    for s, prod, tipo, rx in RX:
        for dove, t in campi:
            m = rx.search(t or "")
            if m:
                return s, prod, tipo, {"regola": rx.pattern, "dove": dove, "brano": t[max(0, m.start() - 60):m.end() + 60]}
    testo = " ".join(t for _, t in campi)
    if RX_PIATTAFORMA.search(testo):
        return "altra piattaforma (non riconosciuta)", None, "eproc", {"regola": RX_PIATTAFORMA.pattern, "dove": "pagina", "brano": ""}
    return "sito dell'ente (non riconosciuto)", None, "albo", None


def main():
    minimo = int(sys.argv[sys.argv.index("--min-avvisi") + 1]) if "--min-avvisi" in sys.argv else 3
    fonte, avvisi = carica_avvisi()
    per_host = collections.defaultdict(list)
    for a in avvisi:
        per_host[host(a["url"]) or "(senza link)"].append(a)
    da_aprire = [h for h, L in per_host.items() if len(L) >= minimo and h != "(senza link)"]
    print(f"{len(avvisi)} avvisi, {len(per_host)} domini, {len(da_aprire)} con almeno {minimo} avvisi da aprire")

    def esamina(h):
        L = per_host[h]
        campione = sorted({a["url"] for a in L})[:3]
        pagine = [apri(campione[0]), apri(f"https://{h}/")] if campione else []
        return h, campione, pagine

    risultati = {}
    with concurrent.futures.ThreadPoolExecutor(max_workers=16) as ex:
        for i, (h, campione, pagine) in enumerate(ex.map(esamina, da_aprire), 1):
            risultati[h] = (campione, pagine)
            if i % 100 == 0:
                print(f"{i}/{len(da_aprire)}", flush=True)
    righe = []
    for h, L in per_host.items():
        campione, pagine = risultati.get(h, (sorted({a["url"] for a in L})[:3], []))
        s, prod, tipo, prova = riconosci(campione, pagine)
        if h == "(senza link)":
            s, prod, tipo, prova = "senza link", None, "altro", None
        righe.append({"istanza": h, "software": s, "produttore": prod, "tipo": tipo, "avvisi": len(L),
                      "avvisi_software": sum(1 for a in L if a["software"]), "enti": len({a["cf_sa"] for a in L}),
                      "aperta": bool(pagine), "stato_http": (pagine[0].get("stato") if pagine else None),
                      "titolo": (pagine[1]["titolo"] if len(pagine) > 1 and pagine[1]["titolo"] else (pagine[0]["titolo"] if pagine else "")),
                      "registrazione_citata": any(RX_REG.search(p["testo"] or "") for p in pagine),
                      "prova_regola": (prova or {}).get("dove"), "prova_brano": ((prova or {}).get("brano") or "")[:200],
                      "esempio": campione[0] if campione else ""})
    righe.sort(key=lambda r: -r["avvisi"])
    OUTD.mkdir(parents=True, exist_ok=True)
    with open(OUTD / "istanze.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(righe[0]))
        w.writeheader()
        w.writerows(righe)
    sw = collections.defaultdict(lambda: {"istanze": [], "avvisi": 0, "avvisi_software": 0, "enti": set()})
    enti_per_sw = collections.defaultdict(set)
    for h, L in per_host.items():
        r = next(x for x in righe if x["istanza"] == h)
        d = sw[r["software"]]
        d.update(produttore=r["produttore"], tipo=r["tipo"])
        d["istanze"].append(h)
        d["avvisi"] += len(L)
        d["avvisi_software"] += r["avvisi_software"]
        enti_per_sw[r["software"]] |= {a["cf_sa"] for a in L}
    tot = len(avvisi)
    elenco = []
    for s, d in sw.items():
        elenco.append({"software": s, "produttore": d.get("produttore"), "tipo": d.get("tipo"), "istanze": len(d["istanze"]),
                       "avvisi": d["avvisi"], "quota_avvisi": round(100 * d["avvisi"] / tot, 1), "avvisi_software": d["avvisi_software"],
                       "enti": len(enti_per_sw[s]), "istanze_principali": sorted(d["istanze"], key=lambda h: -len(per_host[h]))[:10]})
    elenco.sort(key=lambda x: -x["avvisi"])
    top = [x["software"] for x in elenco if x["tipo"] == "eproc" and "non riconosciuta" not in x["software"]][:10]
    out = {"generato": dt.date.today().isoformat(), "fonte": f"PVL di ANAC, estratto 2026 di analisi-spesa-ict ({fonte})", "avvisi": tot,
           "avvisi_software": sum(1 for a in avvisi if a["software"]), "domini": len(per_host), "domini_aperti": len(da_aprire),
           "soglia_apertura": minimo, "top10_eproc": top, "software": elenco}
    (OUTD / "software.json").write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    for x in elenco[:25]:
        print(f"{x['software'][:38]:38} {x['tipo']:6} istanze {x['istanze']:4} avvisi {x['avvisi']:6} ({x['quota_avvisi']}%) sw {x['avvisi_software']:4} enti {x['enti']}")
    print("top-10:", top)


if __name__ == "__main__":
    main()
