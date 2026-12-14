"""Arricchimento delle gare aperte (#16): pagina del bando, chiarimenti, documenti di gara. Versione 0.1 (14/12/2026).

Per ogni avviso di dati/gare/gare-aperte.csv (#7) apre il link «documenti di gara» della PVL (la PVL non contiene
documenti, solo quel link) e registra:
  - pagina del bando: raggiungibile, pagina specifica o generica, login richiesto, pagina dinamica (serve JavaScript);
  - piattaforma (PortaleAppalti, Jaggaer/esop, DigitalPA acquistitelematici, TuttoGare, MEPA, Consip, Sintel…);
  - chiarimenti: documenti già pubblicati (risposte ai quesiti), link a una sezione o pagina dei chiarimenti,
    frasi della pagina che parlano di chiarimenti (termine, modalità); FAQ generiche della piattaforma a parte;
  - documenti di gara: elenco completo dei link e scaricamento dei principali (bando, disciplinare, capitolato,
    chiarimenti, rettifiche), con testo estratto per l'analisi LLM (strumenti/estrai_llm.py).
Pagine e documenti stanno in lavoro/gare/ (non in git), indirizzati per sha256; in dati/gare/arricchimento.json
solo i metadati. Solo lettura di pagine pubbliche, una richiesta alla volta con pausa: nessun contatto con gli enti.

    python3 strumenti/arricchisci.py [--nuovi] [--solo ID_AVVISO] [--senza-documenti] [--max N] [--ingresso CSV] [--uscita JSON] [--prima-disciplinare]
"""
import collections, concurrent.futures, csv, datetime as dt, threading, gzip, hashlib, io, json, os, re, subprocess, sys, time, urllib.parse, zipfile
from pathlib import Path

import requests
from bs4 import BeautifulSoup

VERSIONE = "arricchisci-0.1 (2026-12-14)"
ROOT = Path(__file__).resolve().parents[1]
GARE = ROOT / "dati" / "gare" / "gare-aperte.csv"
OUT = ROOT / "dati" / "gare" / "arricchimento.json"
LAV = ROOT / "lavoro" / "gare"
UA = {"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0 Safari/537.36",
      "Accept-Language": "it-IT,it;q=0.9"}
PAUSA, TIMEOUT, MAX_DOC_BYTES, MAX_DOC = 1.0, 40, 40_000_000, 8
PRIMA_DISCIPLINARE = "--prima-disciplinare" in sys.argv
RICONTROLLO_GG = 3  # una gara già vista si riapre ogni 3 giorni: nuove risposte ai quesiti, rettifiche

PIATTAFORME = [  # (nome, espressione sull'URL): la prima che corrisponde
    ("PortaleAppalti (Maggioli)", r"PortaleAppalti"), ("Jaggaer / BravoSolution", r"jaggaer|/esop/"),
    ("DigitalPA acquistitelematici", r"acquistitelematici"), ("TuttoGare / Asmecomm", r"tuttogare|asmecomm|/gare/dettaglio\.php"),
    ("MEPA / Acquisti in rete (Consip)", r"acquistinretepa"), ("Consip", r"consip\.it"), ("Sintel / ARIA (Lombardia)", r"sintel|ariaspa"),
    ("START (Toscana)", r"start\.toscana"), ("SATER / Intercent-ER", r"intercenter|sater"), ("Traspare", r"traspare"),
    ("Net4market", r"net4market"), ("Albofornitori.it", r"albofornitori"), ("Appalti&Contratti / Maggioli e-proc", r"appaltiecontratti"),
    ("Insiel / eAppalti FVG", r"insiel|eappalti\.regione\.fvg"), ("Garetelematiche.info", r"garetelematiche"),
]
RX_CHIAR = re.compile(r"chiariment|quesit|risposte?\s+a[il]?\s|domande\s+e\s+risposte|\bfaq\b|richieste?\s+di\s+informazioni|informazioni\s+e\s+chiarimenti", re.I)
RX_DOC = re.compile(r"\.(pdf|p7m|zip|rar|7z|docx?|xlsx?|odt|ods)\b|download|allegat|scarica|getdoc|documento|DocDig|open\.php|fileId=", re.I)
RX_PRIORITA = [(re.compile(p, re.I), n) for p, n in [(r"chiariment|quesit|rispost|faq", 0), (r"disciplinar", 1), (r"\bbando\b|bando[-_ ]", 2),
               (r"capitolat|specifiche|requisiti\s+tecnic", 3), (r"rettific|avviso|proroga", 4), (r"lettera\s+(di\s+)?invito", 2)]]
RX_FRASE_CHIAR = re.compile(r"[^.\n]{0,200}(chiariment|quesit)[^.\n]{0,250}", re.I)


def sha(b): return hashlib.sha256(b).hexdigest()
def ora(): return dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")


def piattaforma(url):
    for nome, rx in PIATTAFORME:
        if re.search(rx, url or "", re.I):
            return nome
    return "sito dell'ente o altra piattaforma"


def link_generico(url):
    p = urllib.parse.urlparse(url)
    q = p.path.strip("/")
    return not p.query and (q == "" or (q.count("/") == 0 and not re.search(r"\d", q)))


def salva(b, cartella, est):
    h = sha(b)
    p = LAV / cartella / f"{h}{est}"
    if not p.exists():
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(b)
    return h, p


def chrome_dom(url):
    """Pagine costruite in JavaScript: DOM dopo il caricamento, con Chrome headless (lock condiviso del server)."""
    try:
        r = subprocess.run(["flock", "-s", "/var/lock/chrome-condiviso.lock", "timeout", "90", "google-chrome", "--headless=new",
                            "--disable-gpu", "--no-sandbox", "--virtual-time-budget=15000", f"--user-agent={UA['User-Agent']}",
                            "--dump-dom", url], capture_output=True, timeout=120)
        return r.stdout.decode("utf-8", "replace")
    except Exception:
        return ""


def testo_documento(p, nome):
    """Testo per l'LLM: pdf (pdftotext), p7m (busta CAdES → contenuto), docx/odt (XML), zip (i primi file utili)."""
    est = p.suffix.lower()
    try:
        if est == ".pdf" or p.read_bytes()[:5] == b"%PDF-":
            return subprocess.run(["pdftotext", "-layout", "-l", "80", str(p), "-"], capture_output=True, timeout=120).stdout.decode("utf-8", "replace")
        if est == ".p7m":
            fuori = p.with_suffix(".estratto")
            for forma in ("DER", "PEM"):
                subprocess.run(["openssl", "cms", "-verify", "-noverify", "-inform", forma, "-in", str(p), "-out", str(fuori)], capture_output=True, timeout=60)
                if fuori.exists() and fuori.stat().st_size:
                    t = testo_documento(fuori, nome.removesuffix(".p7m"))
                    fuori.unlink()
                    return t
            return ""
        if est in (".docx", ".odt"):
            with zipfile.ZipFile(p) as z:
                n = "word/document.xml" if est == ".docx" else "content.xml"
                return re.sub(r"<[^>]+>", " ", z.read(n).decode("utf-8", "replace"))
        if est == ".zip":
            parti = []
            with zipfile.ZipFile(p) as z:
                for n in sorted(z.namelist(), key=lambda n: priorita(n))[:6]:
                    if re.search(r"\.(pdf|p7m|docx|odt)$", n, re.I) and z.getinfo(n).file_size < MAX_DOC_BYTES:
                        h, q = salva(z.read(n), "doc", Path(n).suffix.lower())
                        parti.append(f"\n\n=== {n} ===\n" + testo_documento(q, n))
            return "".join(parti)
    except Exception as e:
        return f"[testo non estratto: {e}]"
    return ""


def priorita(nome):
    for rx, n in RX_PRIORITA:
        if rx.search(nome or ""):
            return n
    return 9


def scarica_doc(sess, d, referer):
    try:
        r = sess.get(d["url"], timeout=TIMEOUT, stream=True, headers={"Referer": referer})
        d["stato_http"] = r.status_code
        lung = int(r.headers.get("Content-Length") or 0)
        if r.status_code != 200 or lung > MAX_DOC_BYTES:
            d["esito"] = "troppo grande" if lung > MAX_DOC_BYTES else f"HTTP {r.status_code}"
            return
        b = r.raw.read(MAX_DOC_BYTES + 1, decode_content=True)
        if len(b) > MAX_DOC_BYTES:
            d["esito"] = "troppo grande"
            return
        ctype = r.headers.get("Content-Type", "")
        if "html" in ctype and not b[:5] == b"%PDF-":
            d["esito"] = "pagina HTML, non un documento (login o sessione?)"
            return
        cd = r.headers.get("Content-Disposition", "")
        m = re.search(r"filename\*?=(?:UTF-8'')?\"?([^\";]+)", cd)
        nome_file = urllib.parse.unquote(m.group(1)) if m else urllib.parse.unquote(Path(urllib.parse.urlparse(d["url"]).path).name)
        try:  # requests decodifica le intestazioni in latin-1: i nomi in UTF-8 vanno ricodificati
            nome_file = nome_file.encode("latin-1").decode("utf-8")
        except (UnicodeEncodeError, UnicodeDecodeError):
            pass
        est = Path(nome_file).suffix.lower() or (".pdf" if b[:5] == b"%PDF-" else (".zip" if b[:2] == b"PK" else ".bin"))
        h, p = salva(b, "doc", est)
        t = testo_documento(p, nome_file)
        (LAV / "testo").mkdir(parents=True, exist_ok=True)
        (LAV / "testo" / f"{h}.txt").write_text(t, encoding="utf-8")
        d.update(esito="scaricato", nome_file=nome_file, bytes=len(b), sha256=h, caratteri_testo=len(t.strip()))
    except Exception as e:
        d["esito"] = f"errore: {type(e).__name__}"


def analizza(avviso, sess, con_documenti):
    url = avviso["url"]
    rec = {"id_avviso": avviso["id_avviso"], "url": url, "piattaforma": piattaforma(url), "link_generico": link_generico(url),
           "controllato": ora()}
    if not url:
        rec["esito"] = "nessun link nella PVL"
        return rec
    sess.cookies.clear()  # i cookie accumulati sullo stesso sito fanno rispondere HTTP 431 (Acquisti in rete)
    try:
        r = sess.get(url, timeout=TIMEOUT)
        rec.update(stato_http=r.status_code, url_finale=r.url)
        html = r.text if "html" in r.headers.get("Content-Type", "html") else ""
    except Exception as e:
        rec.update(esito=f"non raggiungibile ({type(e).__name__})")
        return rec
    s = BeautifulSoup(html, "html.parser")
    if len(s.find_all("a", href=True)) < 8 or re.search(r"enable javascript|<app-root|ng-version|#/", html[:20000] + url, re.I):
        dom = chrome_dom(rec.get("url_finale") or url)
        if dom and len(dom) > len(html):
            html, rec["dinamica"] = dom, True
            s = BeautifulSoup(html, "html.parser")
    h, _ = salva(html.encode("utf-8"), "pagine", ".html")
    rec["sha256_pagina"] = h
    rec["titolo"] = (s.title.get_text(" ", strip=True) if s.title else "")[:200]
    testo = s.get_text(" ", strip=True)
    rec["login"] = bool(s.find("input", {"type": "password"})) or bool(re.search(r"login|accedi|autenticazione", (rec.get("url_finale") or "")[-60:], re.I))
    base = rec.get("url_finale") or url
    links, visti = [], set()
    for a in s.find_all("a", href=True):
        u = urllib.parse.urljoin(base, a["href"].strip())
        if u.startswith(("javascript:", "mailto:")) or u in visti:
            continue
        visti.add(u)
        links.append({"testo": a.get_text(" ", strip=True)[:160], "url": u})
    pmail = sorted(set(re.findall(r"[\w.+-]+@(?:pec\.|postacert\.|cert\.|legalmail\.)[\w.-]+\.\w+|[\w.+-]+@[\w.-]*pec[\w.-]*\.\w+", testo, re.I)))
    docs = [l for l in links if RX_DOC.search(l["url"]) or re.search(r"\.(pdf|p7m|zip|docx?)\b", l["testo"], re.I)]
    for d in docs:
        d["chiarimento"] = bool(RX_CHIAR.search(d["testo"] + " " + urllib.parse.unquote(d["url"])))
    generici = re.compile(r"^/?(faq|help|assistenza|supporto)/?$", re.I)
    sezioni = [l for l in links if RX_CHIAR.search(l["testo"] + " " + l["url"]) and l not in docs]
    rec["chiarimenti"] = {
        "documenti_pubblicati": [d["testo"] or d["url"] for d in docs if d["chiarimento"]][:30],
        "sezioni": [l for l in sezioni if not generici.match(urllib.parse.urlparse(l["url"]).path)][:10],
        "faq_piattaforma": [l["url"] for l in sezioni if generici.match(urllib.parse.urlparse(l["url"]).path)][:3],
        "frasi": list(dict.fromkeys(m.group(0).strip() for m in RX_FRASE_CHIAR.finditer(testo)))[:8],
    }
    rec["pec_nella_pagina"] = pmail[:5]
    rec["documenti_trovati"] = len(docs)
    rec["documenti"] = []
    if con_documenti:
        if PRIMA_DISCIPLINARE:  # analisi delle regole di gara (#22): prima disciplinare, bando, lettera di invito; risposte ai quesiti per ultime
            scelti = sorted(docs, key=lambda d: (priorita(d["testo"] + " " + d["url"]) or 8))[:MAX_DOC]
        else:
            scelti = sorted(docs, key=lambda d: (not d["chiarimento"], priorita(d["testo"] + " " + d["url"])))[:MAX_DOC]
        for d in scelti:
            time.sleep(PAUSA)
            x = {"testo": d["testo"], "url": d["url"], "chiarimento": d["chiarimento"]}
            scarica_doc(sess, x, base)
            rec["documenti"].append(x)
    ch = rec["chiarimenti"]
    rec["esito"] = ("errore HTTP" if rec["stato_http"] >= 400 else "login richiesto" if rec["login"] and not docs
                    else "pagina generica" if rec["link_generico"] and not docs else "pagina senza documenti" if not docs else "ok")
    rec["chiarimenti_trovati"] = bool(ch["documenti_pubblicati"] or ch["sezioni"] or ch["frasi"])
    return rec


def main():
    global GARE, OUT
    # altri insiemi di gare (es. campione 2026 per l'analisi delle piattaforme, #22): stesso codice, ingresso e uscita diversi
    if "--ingresso" in sys.argv:
        GARE = Path(sys.argv[sys.argv.index("--ingresso") + 1]).resolve()
    if "--uscita" in sys.argv:
        OUT = Path(sys.argv[sys.argv.index("--uscita") + 1]).resolve()
    solo = sys.argv[sys.argv.index("--solo") + 1] if "--solo" in sys.argv else None
    mx = int(sys.argv[sys.argv.index("--max") + 1]) if "--max" in sys.argv else None
    con_doc = "--senza-documenti" not in sys.argv
    avvisi = {}
    for r in csv.DictReader(GARE.open(encoding="utf-8")):
        a = avvisi.setdefault(r["id_avviso"], {"id_avviso": r["id_avviso"], "url": r["documenti_di_gara_link"].split(" | ")[0].strip(), "cig": []})
        a["cig"].append(r["cig"])
    prec = {x["id_avviso"]: x for x in json.loads(OUT.read_text(encoding="utf-8"))["avvisi"]} if OUT.exists() else {}
    if "--nuovi" in sys.argv:  # giro quotidiano: solo gare nuove o controllate più di RICONTROLLO_GG giorni fa
        limite = (dt.datetime.now(dt.timezone.utc) - dt.timedelta(days=RICONTROLLO_GG)).isoformat()
        avvisi_da = {k: a for k, a in avvisi.items() if k not in prec or prec[k].get("controllato", "") < limite}
    else:
        avvisi_da = avvisi
    lista = [a for a in avvisi_da.values() if not solo or a["id_avviso"] == solo][:mx]
    # in parallelo fra siti diversi, una richiesta alla volta per ogni sito
    per_host = collections.defaultdict(list)
    for a in lista:
        per_host[urllib.parse.urlparse(a["url"]).netloc].append(a)
    blocco, fatti = threading.Lock(), [0]

    def salva_tutto():
        tenuti = [prec[k] for k in avvisi if k in prec]  # solo le gare ancora aperte
        # atti di gara pubblici: nomi compresi (D-08); nessuna copia separata
        OUT.write_text(json.dumps({"versione": VERSIONE, "generato": ora(), "avvisi": tenuti}, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")

    def lavora(gruppo):
        sess = requests.Session()
        sess.headers.update(UA)
        for a in gruppo:
            rec = analizza(a, sess, con_doc)
            rec["cig"] = a["cig"]
            with blocco:
                prec[a["id_avviso"]] = rec
                fatti[0] += 1
                print(f"{fatti[0]}/{len(lista)} {rec.get('esito')} · {rec['piattaforma']} · doc {rec.get('documenti_trovati', 0)} · chiar {rec.get('chiarimenti_trovati')}", flush=True)
                if fatti[0] % 10 == 0:
                    salva_tutto()
            time.sleep(PAUSA)

    with concurrent.futures.ThreadPoolExecutor(max_workers=8) as ex:
        list(ex.map(lavora, sorted(per_host.values(), key=len, reverse=True)))
    salva_tutto()


if __name__ == "__main__":
    main()
