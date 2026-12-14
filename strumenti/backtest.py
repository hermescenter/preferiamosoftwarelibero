"""Backtesting dal 1/1/2026 (#17): quante richieste di chiarimento avremmo mandato e quali problemi di analisi.
Solo analisi, nessun invio. Versione 0.1 (14/12/2026).

Ingresso: estratto PVL di tutto il 2026 prodotto da analisi-spesa-ict (mxmap-it/analisi-spesa-ict#97):
    cd /home/mxmap.it/analisi-spesa-ict && .venv/bin/python tools/acquisizione/pvl_avvisi.py estrai-bandi \\
        --dal 2026-01-01 --tutti --uscita <questo repo>/lavoro/backtest/bandi
Poi:
    python3 strumenti/backtest.py [--campione-link N]   # N pagine di gare chiuse da riaprire (default 60, 0 = nessuna)
Uscite: dati/backtest/richieste.csv (una riga per richiesta simulata nello scenario principale), dati/backtest/riepilogo.json,
docs/backtest.md (rapporto, generato: non modificarlo a mano).

REGOLE DELLA SIMULAZIONE (scenario principale; le varianti sono in SCENARI)
- Il sistema gira ogni giorno lavorativo alle 6:00 con la PVL scaricata fino al giorno prima (cron di analisi-spesa-ict).
- Unità: una richiesta per avviso (gli eventuali lotti dello stesso avviso vanno in una richiesta sola). La data della gara
  è la PRIMA pubblicazione del CIG (le rettifiche ripubblicano lo stesso CIG).
- Una persona approva la campagna del giorno: l'invio parte il giorno lavorativo successivo (APPROVAZIONE_GG).
- Il termine per i chiarimenti non è nella PVL: si stima come termine delle offerte meno MARGINE_GG giorni
  [da verificare con i legali e caso per caso nel disciplinare, #4]. Se l'invio cade dopo quel giorno, la gara è «persa».
- Gare di software: segnale «cpv» (CPV 48*/72*) e, nello scenario principale, anche «testo» (segnale debole).
"""
import collections, csv, datetime as dt, json, random, re, statistics, sys, time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from arricchisci import piattaforma  # stessa classificazione della dashboard

VERSIONE = "backtest-0.1 (2026-12-14)"
ROOT = Path(__file__).resolve().parents[1]
INGRESSO = ROOT / "lavoro" / "backtest" / "bandi"
OUT = ROOT / "dati" / "backtest"
PAGINA = ROOT / "docs" / "backtest.md"
INIZIO, FINE = dt.date(2026, 1, 1), dt.date(2026, 12, 13)
APPROVAZIONE_GG = 1
SCENARI = {  # nome: (margine giorni prima del termine offerte, segnali ammessi, tipologie ammesse)
    "principale": (10, {"cpv", "testo"}, None),
    "margine 6 giorni": (6, {"cpv", "testo"}, None),
    "margine 15 giorni": (15, {"cpv", "testo"}, None),
    "solo CPV 48/72": (10, {"cpv"}, None),
    "solo bandi (senza indagini di mercato)": (10, {"cpv", "testo"}, {"BANDI"}),
}
FESTIVI = {dt.date(2026, m, g) for m, g in [(1, 1), (1, 6), (4, 6), (4, 25), (5, 1), (6, 2), (8, 15), (11, 1), (12, 8), (12, 25), (12, 26)]}
TIPI_ENTE = [("centrale di committenza", r"CONSIP|\bARIA\b|SORESA|INTERCENT|SOGGETTO AGGREGATORE|CENTRALE (UNICA |DI )?(COMMITTENZA|ACQUISTI|REGIONALE)|\bC\.?U\.?C\b|\bS\.?U\.?A\b|STAZIONE UNICA|\bSCR\b|ESTAR|AZIENDA ZERO|INNOVAPUGLIA|SO\.?RE\.?SA|\bARCS\b|CONSORZIO .*SERVIZI"),
             ("sanità", r"SANITARI|OSPEDALIER|\bASL\b|\bASP\b|\bASST\b|\bATS\b|\bAUSL\b|\bULSS\b|POLICLINICO|\bIRCCS\b|\bASUR\b|AZIENDA SOCIO|ISTITUTO ZOOPROFILATTICO"),
             ("università e ricerca", r"UNIVERSIT|POLITECNICO|\bCNR\b|CONSIGLIO NAZIONALE DELLE RICERCHE|\bINFN\b|\bINAF\b|\bENEA\b|ISTITUTO NAZIONALE DI|SCUOLA (NORMALE|SUPERIORE)|\bSISSA\b"),
             ("comune o unione", r"\bCOMUNE\b|UNIONE (DEI |DEL |DELLA )?COMUN|CITTA' DI|CITTÀ DI|ROMA CAPITALE"),
             ("regione o provincia", r"\bREGIONE\b|\bPROVINCIA\b|CITTA' METROPOLITANA|CITTÀ METROPOLITANA|GIUNTA REGIONALE|CONSIGLIO REGIONALE"),
             ("amministrazione centrale", r"MINISTERO|PRESIDENZA DEL CONSIGLIO|AGENZIA (DELLE|DELLA|PER)|\bINPS\b|\bINAIL\b|\bISTAT\b|AVVOCATURA|CORTE DEI CONTI|BANCA D'ITALIA|AUTORITA'|AUTORITÀ|GUARDIA DI FINANZA|ARMA DEI CARABINIERI|POLIZIA|ESERCITO|MARINA|AERONAUTICA|DIFESA"),
             ("società pubblica o partecipata", r"DIGITALE|INFORMATICA|\bSCPA\b|S\.C\.P\.A|S\.?P\.?A\.?|S\.?R\.?L\.?|SOCIETA'|SOCIETÀ|S\.C\.A\.R\.L|SCARL|\bSPA\b|\bSRL\b"),
             ("scuola", r"ISTITUTO (COMPRENSIVO|TECNICO|PROFESSIONALE|DI ISTRUZIONE)|LICEO|CIRCOLO DIDATTICO|CONVITTO"),
             ("ordine o altro ente", r"ORDINE|COLLEGIO|CAMERA DI COMMERCIO|CONSORZIO|AUTORITA|ENTE|FONDAZIONE|AZIENDA")]


def tipo_ente(den):
    for nome, rx in TIPI_ENTE:
        if re.search(rx, den or "", re.I):
            return nome
    return "altro"


def lavorativo(d):
    return d.weekday() < 5 and d not in FESTIVI


def prossimo_lavorativo(d):
    d += dt.timedelta(days=1)
    while not lavorativo(d):
        d += dt.timedelta(days=1)
    return d


def carica():
    f = sorted(INGRESSO.glob("bandi-20*.csv"))[-1]
    avvisi = {}
    for r in csv.DictReader(f.open(encoding="utf-8")):
        prima = r["prima_pubblicazione"] or r["data_pubblicazione"]
        if not r["software"] or not prima or not (INIZIO.isoformat() <= prima <= FINE.isoformat()):
            continue
        a = avvisi.setdefault(r["id_avviso"], {"id_avviso": r["id_avviso"], "lotti": [], "cf_sa": r["cf_sa"], "denominazione_sa": r["denominazione_sa"],
                                                "oggetto": r["oggetto"], "tipologia": r["tipologia"], "link": r["documenti_di_gara_link"].split(" | ")[0]})
        a["lotti"].append(r)
    for a in avvisi.values():
        L = a["lotti"]
        a["prima_pubblicazione"] = min(x["prima_pubblicazione"] or x["data_pubblicazione"] for x in L)
        termini = sorted(x["termine_offerte"][:10] for x in L if x["termine_offerte"])
        a["termine"] = termini[0] if termini else ""
        a["termini_diversi"] = len(set(termini)) > 1
        a["segnale"] = "cpv" if any(x["software"] == "cpv" for x in L) else "testo"
        a["importo"] = sum(float(x["importo"] or 0) for x in L)
        a["rettificato"] = any(int(x["n_avvisi"] or 1) > 1 for x in L)
        a["cpv_non_mappato"] = any(x["cpv_testo"] and not x["cpv_codice"] for x in L)
        a["piattaforma"] = piattaforma(a["link"]) if a["link"] else "nessun link"
        a["tipo_ente"] = tipo_ente(a["denominazione_sa"])
    return f.name, list(avvisi.values())


def simula(avvisi, margine, segnali, tipologie):
    inviate, perse, anomale = [], collections.Counter(), []
    for a in avvisi:
        if a["segnale"] not in segnali or (tipologie and a["tipologia"] not in tipologie):
            continue
        if not a["termine"]:
            perse["termine offerte mancante"] += 1
            continue
        pub, term = dt.date.fromisoformat(a["prima_pubblicazione"]), dt.date.fromisoformat(a["termine"])
        if term < pub or (term - pub).days > 400:
            perse["date incoerenti (termine prima della pubblicazione o oltre 400 giorni)"] += 1
            anomale.append(a)
            continue
        giro = prossimo_lavorativo(pub)           # il giorno dopo la pubblicazione la PVL è scaricata
        invio = giro
        for _ in range(APPROVAZIONE_GG):
            invio = prossimo_lavorativo(invio)
        limite = term - dt.timedelta(days=margine)
        if invio > limite:
            perse["finestra troppo corta" if (term - pub).days > margine else "finestra più corta del margine già alla pubblicazione"] += 1
            continue
        inviate.append({**a, "giro": giro.isoformat(), "invio": invio.isoformat(), "giorni_margine": (limite - invio).days,
                        "finestra": (term - pub).days})
    return inviate, perse, anomale


def campione_link(avvisi, n):
    """Le pagine delle gare già chiuse si aprono ancora? Mostrano le risposte ai quesiti?"""
    if not n:
        return None
    import requests
    from arricchisci import analizza, UA
    chiuse = [a for a in avvisi if a["termine"] and a["termine"] < (FINE - dt.timedelta(days=30)).isoformat() and a["link"]]
    random.seed(17)
    sess = requests.Session()
    sess.headers.update(UA)
    esiti = []
    for a in random.sample(chiuse, min(n, len(chiuse))):
        rec = analizza({"id_avviso": a["id_avviso"], "url": a["link"]}, sess, False)
        esiti.append({"id_avviso": a["id_avviso"], "piattaforma": rec["piattaforma"], "esito": rec.get("esito"),
                      "documenti": rec.get("documenti_trovati", 0),
                      "chiarimenti_pubblicati": bool((rec.get("chiarimenti") or {}).get("documenti_pubblicati"))})
        time.sleep(1)
    return esiti


def quantili(v):
    v = sorted(v)
    return {"p10": v[len(v) // 10], "mediana": statistics.median(v), "p90": v[9 * len(v) // 10]} if v else {}


def pct(a, b):
    return f"{100 * a / b:.1f}".replace(".", ",") + " %" if b else "—"


def num(x):
    return f"{x:,.0f}".replace(",", ".")


def main():
    n_link = int(sys.argv[sys.argv.index("--campione-link") + 1]) if "--campione-link" in sys.argv else 60
    fonte, avvisi = carica()
    risultati = {nome: simula(avvisi, *par) for nome, par in SCENARI.items()}
    inv, perse, anomale = risultati["principale"]
    OUT.mkdir(parents=True, exist_ok=True)
    col = ["invio", "giro", "id_avviso", "cf_sa", "denominazione_sa", "tipo_ente", "oggetto", "tipologia", "segnale", "n_lotti",
           "importo", "prima_pubblicazione", "termine", "finestra", "giorni_margine", "rettificato", "piattaforma", "link"]
    with (OUT / "richieste.csv").open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=col)
        w.writeheader()
        for a in sorted(inv, key=lambda a: (a["invio"], a["id_avviso"])):
            w.writerow({**{k: a.get(k, "") for k in col}, "n_lotti": len(a["lotti"]), "importo": round(a["importo"], 2)})
    per_mese = collections.Counter(a["invio"][:7] for a in inv)
    per_giorno = collections.Counter(a["invio"] for a in inv)
    enti = collections.Counter((a["cf_sa"] or a["denominazione_sa"], a["denominazione_sa"]) for a in inv)
    link = campione_link(avvisi, n_link)
    if link is None and (OUT / "riepilogo.json").exists():  # --campione-link 0: si riusa il campione già misurato
        link = json.loads((OUT / "riepilogo.json").read_text(encoding="utf-8"))["problemi"].get("campione_link_gare_chiuse")
    tot = len(avvisi)
    R = {
        "versione": VERSIONE, "generato": dt.datetime.now().isoformat(timespec="seconds"), "fonte": fonte,
        "periodo": [INIZIO.isoformat(), FINE.isoformat()], "parametri": {"approvazione_giorni_lavorativi": APPROVAZIONE_GG, "scenari": {k: [v[0], sorted(v[1]), sorted(v[2]) if v[2] else "tutte"] for k, v in SCENARI.items()}},
        "gare_software": tot, "lotti_software": sum(len(a["lotti"]) for a in avvisi),
        "scenari": {k: {"richieste": len(v[0]), "perse": dict(v[1]), "enti": len({a["cf_sa"] for a in v[0]})} for k, v in risultati.items()},
        "principale": {
            "per_mese": dict(sorted(per_mese.items())), "giorni_con_invii": len(per_giorno),
            "richieste_al_giorno": {"media": round(len(inv) / max(1, len(per_giorno)), 1), "massimo": max(per_giorno.values()) if per_giorno else 0},
            "enti": len({a["cf_sa"] for a in inv}), "enti_con_piu_richieste": [[d, n] for (cf, d), n in enti.most_common(10)],
            "per_tipo_ente": dict(collections.Counter(a["tipo_ente"] for a in inv).most_common()),
            "per_piattaforma": dict(collections.Counter(a["piattaforma"] for a in inv).most_common(15)),
            "per_tipologia": dict(collections.Counter(a["tipologia"] for a in inv)),
            "per_segnale": dict(collections.Counter(a["segnale"] for a in inv)),
            "importo_totale": round(sum(a["importo"] for a in inv)), "importo": quantili([a["importo"] for a in inv]),
            "finestra_giorni": quantili([a["finestra"] for a in inv]), "margine_giorni": quantili([a["giorni_margine"] for a in inv]),
        },
        "problemi": {
            "finestra_tutte_le_gare": quantili([(dt.date.fromisoformat(a["termine"]) - dt.date.fromisoformat(a["prima_pubblicazione"])).days for a in avvisi if a["termine"]]),
            "segnale_testo": sum(a["segnale"] == "testo" for a in avvisi), "rettificate": sum(a["rettificato"] for a in avvisi),
            "multi_lotto": sum(len(a["lotti"]) > 1 for a in avvisi), "termini_diversi_fra_lotti": sum(a["termini_diversi"] for a in avvisi),
            "senza_link": sum(not a["link"] for a in avvisi), "link_generico": sum(1 for a in avvisi if a["link"] and re.fullmatch(r"https?://[^/]+/?", a["link"])),
            "link_generico_piattaforme": dict(collections.Counter(re.sub(r"https?://(www\.)?", "", a["link"]).strip("/") for a in avvisi if a["link"] and re.fullmatch(r"https?://[^/]+/?", a["link"])).most_common(5)),
            "cpv_non_mappato": sum(a["cpv_non_mappato"] for a in avvisi), "date_incoerenti": len(anomale),
            "centrali_di_committenza": sum(a["tipo_ente"] == "centrale di committenza" for a in avvisi),
            "esempi_segnale_testo": [" ".join(a["oggetto"].split())[:120] for a in random.Random(3).sample([a for a in avvisi if a["segnale"] == "testo"], min(12, sum(a["segnale"] == "testo" for a in avvisi)))],
            "campione_link_gare_chiuse": link,
        },
    }
    (OUT / "riepilogo.json").write_text(json.dumps(R, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    scrivi_pagina(R)
    print(json.dumps(R["scenari"], ensure_ascii=False))


def scrivi_pagina(R):
    P, S, Q = R["principale"], R["scenari"], R["problemi"]
    tot = R["gare_software"]
    mx = max(P["per_mese"].values() or [1])
    mesi = "gennaio febbraio marzo aprile maggio giugno luglio agosto settembre ottobre novembre dicembre".split()
    righe_mese = "\n".join(f'| {mesi[int(m[5:]) - 1]} | {n} | <span class="vc-barra" style="width:{100 * n / mx:.0f}%"></span> |' for m, n in P["per_mese"].items())
    scen = "\n".join(f"| {k} | {num(v['richieste'])} | {num(v['enti'])} | {num(sum(v['perse'].values()))} |" for k, v in S.items())
    perse = "\n".join(f"| {k} | {num(n)} |" for k, n in S["principale"]["perse"].items())
    tipi = "\n".join(f"| {k} | {num(n)} | {pct(n, S['principale']['richieste'])} |" for k, n in P["per_tipo_ente"].items())
    piatt = "\n".join(f"| {k} | {num(n)} |" for k, n in P["per_piattaforma"].items())
    enti = "\n".join(f"| {d} | {n} |" for d, n in P["enti_con_piu_richieste"])
    L = Q["campione_link_gare_chiuse"] or []
    lk = ""
    if L:
        ok = sum(x["esito"] == "ok" for x in L)
        ch = sum(x["chiarimenti_pubblicati"] for x in L)
        err = collections.Counter(x["esito"] for x in L if x["esito"] != "ok")
        lk = (f"- **Pagine delle gare chiuse** (campione casuale di {len(L)} gare con termine scaduto da più di 30 giorni): "
              f"{ok} si aprono ancora con i documenti ({pct(ok, len(L))}); in {ch} ({pct(ch, len(L))}) si vedono risposte ai quesiti pubblicate. "
              f"Gli altri esiti: " + ", ".join(f"{k} {n}" for k, n in err.most_common()) + ". Per il seguito (#11) la pagina va salvata quando la gara è aperta.\n")
    esempi = "\n".join(f"  - {e}" for e in Q["esempi_segnale_testo"])
    fw = Q["finestra_tutte_le_gare"]
    RAW = "https://raw.githubusercontent.com/hermescenter/preferiamosoftwarelibero/main/"
    dataset = {"@context": "https://schema.org", "@type": "Dataset", "@id": "https://preferiamosoftwarelibero.it/backtest.html#dataset",
               "name": "Backtesting 2026 delle richieste di chiarimento nelle gare di software",
               "description": f"Simulazione giorno per giorno, dal {R['periodo'][0]} al {R['periodo'][1]}, delle richieste di chiarimento che Preferiamo Software Libero avrebbe inviato nelle gare di software pubblicate nella PVL di ANAC: {S['principale']['richieste']} richieste a {S['principale']['enti']} enti nello scenario principale, scenari e problemi di analisi.",
               "url": "https://preferiamosoftwarelibero.it/backtest.html", "inLanguage": "it", "isAccessibleForFree": True,
               "license": "https://creativecommons.org/licenses/by-sa/4.0/", "dateModified": R["generato"][:10],
               "temporalCoverage": f"{R['periodo'][0]}/{R['periodo'][1]}", "spatialCoverage": {"@type": "Place", "name": "Italia"},
               "creator": {"@type": "Organization", "name": "Hermes Center", "url": "https://hermescenter.org/"},
               "isBasedOn": "https://pubblicitalegale.anticorruzione.it/", "measurementTechnique": "simulazione (backtesting) con regole dichiarate",
               "keywords": ["backtesting", "gare d'appalto", "software", "richiesta di chiarimenti", "software libero", "pubblica amministrazione"],
               "distribution": [{"@type": "DataDownload", "encodingFormat": "text/csv", "contentUrl": RAW + "dati/backtest/richieste.csv"},
                                {"@type": "DataDownload", "encodingFormat": "application/json", "contentUrl": RAW + "dati/backtest/riepilogo.json"}]}
    testo = f"""---
title: Backtesting 2026
description: "Se Preferiamo Software Libero fosse partito il 1° gennaio 2026: quante richieste di chiarimento avrebbe mandato, a quali enti, e quali problemi di analisi avrebbe incontrato. Simulazione sui dati PVL di ANAC, nessun invio."
last_modified_at: {R['generato'][:10]}
---

# Backtesting: se fossimo partiti il 1° gennaio 2026

<p class="lead">Simulazione <strong>solo analitica</strong>, come un backtesting in finanza: il programma gira giorno per giorno sugli avvisi pubblicati dal 1/1 al 13/12/2026, con le regole di oggi. <strong>Nessuna richiesta è stata inviata.</strong></p>

Generato il {R['generato'][:10]} da `strumenti/backtest.py` ({R['versione']}), dati in [`dati/backtest/`]({{{{ site.repo }}}}/tree/main/dati/backtest). Ticket [#17]({{{{ site.repo }}}}/issues/17).

## In breve

- **{num(tot)} gare di software** pubblicate nella PVL dal 1/1 al 13/12/2026 ({num(R['lotti_software'])} lotti).
- Nello scenario principale avremmo mandato **{num(S['principale']['richieste'])} richieste di chiarimento** a **{num(P['enti'])} enti**, in {P['giorni_con_invii']} giorni lavorativi: in media {str(P['richieste_al_giorno']['media']).replace('.', ',')} al giorno, al massimo {P['richieste_al_giorno']['massimo']}.
- Valore stimato delle gare coinvolte: **{str(round(P['importo_totale'] / 1e9, 1)).replace('.', ',')} miliardi di euro** (mediana per gara {num(P['importo'].get('mediana', 0))} €). Il valore è quello dichiarato nell'avviso e comprende anche gli accordi quadro.
- **{num(sum(S['principale']['perse'].values()))} gare perse**: soprattutto perché il tempo fra pubblicazione e termine è troppo corto per scrivere, approvare e inviare prima del termine dei chiarimenti.

## Regole della simulazione

1. Ogni giorno lavorativo alle 6:00 il programma legge gli avvisi pubblicati il giorno prima (PVL scaricata fino a ieri).
2. Una richiesta per avviso, anche se ha più lotti. La data è la **prima** pubblicazione del CIG (le rettifiche lo ripubblicano).
3. Una persona approva le richieste del giorno: l'invio parte il giorno lavorativo dopo.
4. Il termine per i chiarimenti non è nella PVL. Lo stimiamo come **termine delle offerte meno 10 giorni** [da verificare: dipende dal disciplinare e dallo schema giuridico, [#4]({{{{ site.repo }}}}/issues/4)]. Se l'invio cade dopo, la gara è persa.
5. Gare di software: CPV 48 o 72 (segnale forte) oppure parole del software nell'oggetto (segnale debole).

## Richieste per mese (scenario principale)

| mese | richieste | |
|---|---:|---|
{righe_mese}

## Scenari

| scenario | richieste | enti | gare perse |
|---|---:|---:|---:|
{scen}

Il margine di 6 giorni è il più favorevole, quello di 15 il più prudente. Senza le indagini di mercato le richieste calano molto: un'indagine di mercato è un avviso per raccogliere manifestazioni di interesse, e può darsi che la richiesta di chiarimenti lì abbia un senso diverso [da verificare, #4].

### Perché una gara si perde (scenario principale)

| motivo | gare |
|---|---:|
{perse}

## A chi sarebbero andate

| tipo di ente | richieste | quota |
|---|---:|---:|
{tipi}

Il tipo di ente è ricavato dal nome con regole semplici e serve solo come ordine di grandezza.

**Enti con più richieste**

| ente | richieste |
|---|---:|
{enti}

**Piattaforme di gara** (dal link «documenti di gara» della PVL)

| piattaforma | richieste |
|---|---:|
{piatt}

## Problemi di analisi incontrati

- **Finestre corte.** Fra la pubblicazione e il termine delle offerte passano {fw.get('mediana', '—')} giorni in mediana, ma il 10 % delle gare ne ha al massimo {fw.get('p10', '—')}. Sono quasi tutte indagini di mercato: senza di esse le gare perse per finestra corta scendono a {num(S['solo bandi (senza indagini di mercato)']['perse'].get('finestra più corta del margine già alla pubblicazione', 0) + S['solo bandi (senza indagini di mercato)']['perse'].get('finestra troppo corta', 0))}.
- **Termine per i chiarimenti sconosciuto.** La PVL dà solo il termine delle offerte. Il termine per i chiarimenti sta nel disciplinare o nella pagina della piattaforma. Per le gare aperte di oggi lo leggiamo con l'arricchimento e l'LLM ([dashboard](gare/)). Per il passato si può solo stimare.
- **Segnale «software» debole.** {num(Q['segnale_testo'])} gare su {num(tot)} ({pct(Q['segnale_testo'], tot)}) entrano solo per le parole dell'oggetto. Una parte non è software: per esempio hardware con software incluso, apparecchiature mediche con software, servizi di stampa. Esempi presi a caso:
{esempi}
- **Rettifiche.** {num(Q['rettificate'])} gare hanno più avvisi per lo stesso CIG (rettifiche o proroghe). Il termine valido è quello dell'ultimo avviso, ma il primo è quello che conta per partire in tempo.
- **Gare con più lotti.** {num(Q['multi_lotto'])} gare hanno più lotti: una richiesta sola per gara{', con il termine più vicino quando i lotti ne hanno di diversi (' + num(Q['termini_diversi_fra_lotti']) + ' gare)' if Q['termini_diversi_fra_lotti'] else ''}.
- **Date incoerenti.** {num(Q['date_incoerenti'])} gare hanno il termine prima della pubblicazione o oltre 400 giorni dopo: sono errori di compilazione dell'avviso, esclusi.
- **Link.** {num(Q['senza_link'])} gare senza link ai documenti e **{num(Q['link_generico'])} ({pct(Q['link_generico'], tot)}) con un link generico**: la home della piattaforma, non la pagina della gara (i più frequenti: {', '.join(f'{k} {v}' for k, v in Q['link_generico_piattaforme'].items())}). Per queste la pagina della gara va cercata con altri mezzi.
- **Centrali di committenza.** {num(Q['centrali_di_committenza'])} gare sono bandite da centrali di committenza e soggetti aggregatori, per conto di molti enti. Le loro gare riguardano molti enti insieme: sono un caso a sé, da studiare con la versione 0.3 (convenzioni e accordi quadro, [#15]({{{{ site.repo }}}}/issues/15)).
- **CPV.** La PVL dà il CPV solo come testo. Il codice si ricava dal dataset ANAC «cig»: le gare con un'etichetta non riconosciuta sono {num(Q['cpv_non_mappato'])}.
{lk}- **Giorni di pubblicazione.** Nella PVL il sabato e la domenica non risultano avvisi pubblicati: il giro del lunedì legge quelli del venerdì.

<script type="application/ld+json">{json.dumps(dataset, ensure_ascii=False)}</script>

## Che cosa ci dice

- Il volume è gestibile da una capofila solo con **invii in blocco e approvazione per regole** (come la campagna permanente di Accesso Civico Online), non gara per gara.
- Serve sapere **per ogni gara il termine e il canale dei chiarimenti** prima di inviare: la PVL non li dà. Se i quesiti si possono fare solo dall'area riservata della piattaforma e non via PEC, l'invio automatico con Accesso Civico Online non basta ([#8]({{{{ site.repo }}}}/issues/8)); la [dashboard](gare/) misura quante gare aperte sono in questo caso.
- Il segnale per CPV è affidabile, quello per testo va controllato dall'LLM o da una persona prima dell'invio.
"""
    PAGINA.write_text(testo, encoding="utf-8")


if __name__ == "__main__":
    main()
