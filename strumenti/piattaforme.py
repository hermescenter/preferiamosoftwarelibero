"""Piattaforme e PEC nei documenti delle gare di software (#22).

Insiemi di gare (stesso arricchimento di strumenti/arricchisci.py, nessuna copia del crawler):
  - «aperte»: le gare aperte della dashboard (dati/gare/gare-aperte.csv, #16);
  - «campione 2026»: 400 gare di software del 2026 con segnale CPV, estratte a caso per mese dal backtesting (#17).
Entrambi arricchiti con `arricchisci.py --prima-disciplinare --ingresso <csv> --uscita lavoro/piattaforme/arricchimento-<insieme>.json`
(prima disciplinare, bando e lettera di invito; le risposte ai quesiti per ultime).
Per ogni gara con documenti: estratti intorno a quesiti, chiarimenti, PEC, piattaforma e comunicazioni; analisi LLM con
prompt/analisi-piattaforme.md (chiamata e controllo delle citazioni di strumenti/estrai_llm.py); giudizio «con la PEC
si può procedere?» calcolato dal software; piattaforme citate nei testi con regole fisse.

    python3 strumenti/piattaforme.py [--max N] [--senza-llm]
Uscite: dati/piattaforme/analisi.json, dati/piattaforme/riepilogo.json, docs/piattaforme.md.
"""
import collections, concurrent.futures, csv, datetime as dt, hashlib, html, json, re, sys, threading
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import estrai_llm  # carica_prompt, chiama, norm: stesso motore dell'estrazione delle gare (#16)

ROOT = Path(__file__).resolve().parents[1]
LAV = ROOT / "lavoro" / "gare"
OUTD = ROOT / "dati" / "piattaforme"
PAGINA = ROOT / "docs" / "piattaforme.md"
PROMPT = ROOT / "prompt" / "analisi-piattaforme.md"
REPO = "https://github.com/hermescenter/preferiamosoftwarelibero"
RAW = "https://raw.githubusercontent.com/hermescenter/preferiamosoftwarelibero/main/"
INSIEMI = {
    "aperte": (ROOT / "lavoro" / "piattaforme" / "arricchimento-aperte.json", ROOT / "dati" / "gare" / "gare-aperte.csv"),
    "campione_2026": (ROOT / "lavoro" / "piattaforme" / "arricchimento-campione.json", ROOT / "lavoro" / "piattaforme" / "campione-2026.csv"),
}
# piattaforme citate nei testi: nome normalizzato -> espressione
NOMI = [
    ("MEPA / Acquisti in rete (Consip)", r"\bMEPA\b|mercato elettronico della pubblica amministrazione|acquistinretepa|acquisti ?in ?rete"),
    ("Sintel / ARIA (Lombardia)", r"\bSintel\b|ariaspa|\bARIA S\.?p\.?A"),
    ("START (Toscana)", r"(?-i:\bSTART\b)|sistema telematico acquisti regionale della toscana|start\.toscana"),
    ("SATER / Intercent-ER", r"\bSATER\b|intercent-?er"),
    ("EmPULIA", r"empulia"),
    ("SardegnaCAT", r"sardegna ?cat"),
    ("Net4market", r"net4market"),
    ("TuttoGare", r"tutto ?gare"),
    ("Traspare", r"traspare"),
    ("DigitalPA acquistitelematici", r"digital ?pa\b|acquistitelematici"),
    ("PortaleAppalti (Maggioli)", r"portale ?appalti|maggioli"),
    ("Jaggaer / BravoSolution", r"jaggaer|bravo ?solution|\besop\b"),
    ("Albofornitori.it", r"albofornitori"),
    ("e-Procurement CSAmed", r"csamed|e-?procurement ?csa"),
    ("Appalti&Contratti e-procurement", r"appalti ?& ?contratti|appaltiecontratti"),
    ("Sistema Piemonte / SINTEL altro", r"sistemapiemonte"),
    ("U-Buy", r"\bu-?buy\b"),
    ("Asmecomm / Asmel", r"asmecomm|asmel"),
    ("SIAPS / So.Re.Sa. (Campania)", r"siaps|so\.?re\.?sa"),
    ("eAppaltiFVG", r"eappalti ?fvg"),
    ("Supplier One (Snam)", r"supplier one|snam"),
    ("Portale gare della Banca d'Italia", r"banca ?d.italia"),
    ("Piattaforma di un ente (PAD o portale proprio)", r"\bPAD\b|piattaforma unificata appalti|highway to procurement|hwtp|garetelematiche|sogin|matera"),
]
RX_NOMI = [(n, re.compile(rx, re.I)) for n, rx in NOMI]
RX_ESTRATTO = re.compile(r"quesit|chiariment|richiest[ae] di informazion|posta elettronica certificata|\bPEC\b|piattaforma|domicilio digitale|comunicazion", re.I)
RX_PRIO = re.compile(r"quesit|chiariment", re.I)
RX_QA = re.compile(r"quesit|chiariment|rispost|faq", re.I)  # documenti di risposte ai quesiti: per ultimi
RX_REGOLA = re.compile(r"(quesit|chiariment|richiest[ae] di informazion)[^.]{0,250}(inviat|formulat|presentat|trasmess|pervenir|inoltrat|pec\b|posta elettronica|piattaforma|portale|sistema|entro)", re.I)
RX_DISC = re.compile(r"disciplinar|lettera.{0,6}invito|\bbando\b|avviso|richiesta.{0,5}(di )?offert|\brdo\b|capitolato", re.I)
FINESTRA, MAX_ESTRATTI = 700, 30_000
GIUDIZI = ["si", "non_determinabile", "improbabile", "no"]  # «senza_regole» resta fuori dalle quote
NOMI_GIUDIZI = {"si": "sì, la PEC è ammessa o non esclusa con un canale PEC/email", "non_determinabile": "non determinabile: i documenti non dicono come porre i quesiti",
                "improbabile": "improbabile: canale indicato la piattaforma, PEC non esclusa a parole", "no": "no: PEC esclusa o solo di riserva"}


def testo_doc(d):
    f = LAV / "testo" / f"{d['sha256']}.txt"
    return f.read_text(encoding="utf-8", errors="replace") if f.exists() else ""


def estratti(docs):
    """Finestre intorno alle parole chiave, unite. Ordine: regole sui quesiti nei documenti di gara, altre finestre sui
    quesiti, il resto; i documenti di risposte ai quesiti per ultimi. Al massimo MAX_ESTRATTI caratteri."""
    pezzi = []
    for nome, t in docs:
        qa = bool(RX_QA.search(nome))
        spans = []
        for m in RX_ESTRATTO.finditer(t):
            a, b = max(0, m.start() - FINESTRA), min(len(t), m.end() + FINESTRA)
            if spans and a <= spans[-1][1]:
                spans[-1][1] = max(spans[-1][1], b)
            else:
                spans.append([a, b])
        for a, b in spans:
            s = re.sub(r"[ \t]+", " ", t[a:b]).strip()
            pezzi.append(((3 if qa else 0) + (0 if RX_REGOLA.search(s) else 1 if RX_PRIO.search(s) else 2), nome, s))
    pezzi.sort(key=lambda x: x[0])
    out, tot = [], 0
    for _, nome, s in pezzi:
        if tot + len(s) > MAX_ESTRATTI:
            continue
        out.append(f"## {nome}\n{s}")
        tot += len(s)
    return "\n\n".join(out)


def giudizio(e, con_regole=True):
    pq, cq = e["pec_quesiti"]["valore"], e["canale_quesiti"]["valore"]
    if pq == "ammessa":
        return "si"
    if pq in ("esclusa", "solo_malfunzionamento"):
        return "no"
    if cq in ("solo_pec", "piattaforma_o_pec", "email"):
        return "si"
    if cq == "solo_piattaforma":
        return "improbabile"
    # nessuna regola sui quesiti nei documenti letti (di solito manca il disciplinare): fuori dalle quote
    return "non_determinabile" if con_regole else "senza_regole"


def nome_piattaforma(s):
    for n, rx in RX_NOMI:
        if s and rx.search(s):
            return n
    return None


def carica():
    gare = []
    for insieme, (fa, fc) in INSIEMI.items():
        if not fa.exists():
            print(f"manca {fa}: insieme {insieme} saltato")
            continue
        meta = {}
        for r in csv.DictReader(fc.open(encoding="utf-8")):
            meta.setdefault(r["id_avviso"], r)
        for a in json.loads(fa.read_text(encoding="utf-8"))["avvisi"]:
            m = meta.get(a["id_avviso"], {})
            docs = [(d.get("nome_file") or d.get("testo") or "documento", testo_doc(d)) for d in a.get("documenti", [])
                    if d.get("esito") == "scaricato" and d.get("caratteri_testo")]
            docs = [(n, t) for n, t in docs if t]
            gare.append({"insieme": insieme, "id_avviso": a["id_avviso"], "url": a.get("url_finale") or a.get("url"),
                         "ente": m.get("denominazione_sa"), "oggetto": m.get("oggetto"), "tipologia": m.get("tipologia"),
                         "tipo_ente": m.get("tipo_ente"), "piattaforma_url": a.get("piattaforma"), "esito_pagina": a.get("esito"),
                         "login": a.get("login"), "link_generico": a.get("link_generico"),
                         "documenti": [n for n, _ in docs], "disciplinare": any(RX_DISC.search(n) for n, _ in docs), "_docs": docs})
    return gare


def main():
    meta_p, prompt, schema = estrai_llm.carica_prompt(PROMPT)
    mx = int(sys.argv[sys.argv.index("--max") + 1]) if "--max" in sys.argv else None
    OUTD.mkdir(parents=True, exist_ok=True)
    fe = OUTD / "estrazioni.json"
    cache = json.loads(fe.read_text(encoding="utf-8")) if fe.exists() else {}
    gare = carica()
    da_fare = []
    for g in gare:
        testo_tutto = "\n".join(t for _, t in g["_docs"])
        g["piattaforme_testo"] = [n for n, rx in RX_NOMI if rx.search(testo_tutto)]
        g["regole"] = {"passi_quesiti": len(re.findall(r"quesit|chiariment", testo_tutto, re.I)),
                       "pec_vicino_quesiti": bool(re.search(r"(quesit|chiariment).{0,300}(\bPEC\b|posta elettronica certificata)|(\bPEC\b|posta elettronica certificata).{0,300}(quesit|chiariment)", testo_tutto, re.I | re.S)),
                       "esclusivamente_piattaforma": bool(re.search(r"(esclusivamente|unicamente|solo) (per mezzo |attraverso |tramite |mediante |per il tramite )?(della |la )?(piattaforma|sistema|portale)", testo_tutto, re.I)),
                       "formula_modalita_diverse": bool(re.search(r"non viene fornita risposta alle richieste presentate con modalit", re.sub(r"\s+", " ", testo_tutto), re.I)),
                       "regole_nei_documenti": any(RX_REGOLA.search(t) for n, t in g["_docs"] if not RX_QA.search(n)),
                       "malfunzionamento_pec": bool(re.search(r"malfunzionament.{0,400}(\bPEC\b|posta elettronica certificata)", testo_tutto, re.I | re.S))}
        mat = estratti(g["_docs"]) if g["_docs"] else ""
        g["caratteri_estratti"] = len(mat)
        g["_mat"] = mat
        if not mat:
            continue
        h = hashlib.sha256((meta_p["versione"] + mat).encode()).hexdigest()
        g["sha256_ingresso"] = h
        if cache.get(g["id_avviso"], {}).get("sha256_ingresso") != h:
            da_fare.append(g)
    da_fare = da_fare[:mx] if mx is not None else da_fare
    if "--senza-llm" in sys.argv:
        da_fare = []
    print(f"{len(gare)} gare, {sum(1 for g in gare if g['_mat'])} con estratti, {len(da_fare)} da analizzare con l'LLM")
    blocco, fatti = threading.Lock(), [0]

    def uno(g):
        try:
            est, costo = estrai_llm.chiama(f"{prompt}\n\n# Estratti dei documenti di gara\n\n{g['_mat']}", schema, meta_p["modello"])
            rec = {"sha256_ingresso": g["sha256_ingresso"], "esito": "ok", "costo_usd": costo, "estrazione": est,
                   "prompt": f"{meta_p['nome']} {meta_p['versione']}", "modello": meta_p["modello"], "data": dt.date.today().isoformat()}
        except Exception as e:
            rec = {"sha256_ingresso": g["sha256_ingresso"], "esito": f"errore: {e}"[:300]}
        with blocco:
            cache[g["id_avviso"]] = rec
            fatti[0] += 1
            if fatti[0] % 10 == 0 or fatti[0] == len(da_fare):
                fe.write_text(json.dumps(cache, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
                print(f"{fatti[0]}/{len(da_fare)}", flush=True)

    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as ex:
        list(ex.map(uno, da_fare))
    fe.write_text(json.dumps(cache, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")

    # controlli deterministici e giudizio
    righe = []
    for g in gare:
        c = cache.get(g["id_avviso"]) if g.get("sha256_ingresso") else None
        r = {k: v for k, v in g.items() if not k.startswith("_")}
        if c and c.get("esito") == "ok":
            e = json.loads(json.dumps(c["estrazione"]))
            nt = estrai_llm.norm(g["_mat"])
            falliti = []
            for campo in ("canale_quesiti", "pec_quesiti", "pec_comunicazioni", "piattaforma_nome", "registrazione_quesiti", "pubblicazione_risposte"):
                x = e[campo]
                if x.get("citazione") and estrai_llm.norm(x["citazione"])[:120] not in nt:
                    falliti.append(campo)
                    x.update(valore=None if campo == "piattaforma_nome" else "non_detto", citazione_non_trovata=True)
            r.update(analisi="ok", estrazione=e, citazioni_non_trovate=falliti, giudizio=giudizio(e, g["regole"]["regole_nei_documenti"]), costo_usd=c.get("costo_usd"),
                     piattaforma_documenti=nome_piattaforma(e["piattaforma_nome"]["valore"]) or e["piattaforma_nome"]["valore"])
        else:
            r.update(analisi="senza documenti" if not g["_mat"] else (c or {}).get("esito", "da fare"), giudizio=None)
        # piattaforma della gara: dai documenti, poi dal testo, poi dall'indirizzo della pagina
        r["piattaforma"] = (nome_piattaforma(r.get("piattaforma_documenti")) or r.get("piattaforma_documenti")
                            or (r["piattaforme_testo"][0] if r["piattaforme_testo"] else None) or r["piattaforma_url"])
        righe.append(r)
    (OUTD / "analisi.json").write_text(json.dumps({"generato": dt.date.today().isoformat(), "prompt": f"{meta_p['nome']} {meta_p['versione']}",
                                                   "gare": righe}, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    R = riepilogo(righe)
    (OUTD / "riepilogo.json").write_text(json.dumps(R, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    pagina(R, righe)
    print(json.dumps(R["giudizio"], ensure_ascii=False))


def riepilogo(righe):
    tutte = [r for r in righe if r.get("analisi") == "ok"]
    ok = [r for r in tutte if r["giudizio"] != "senza_regole"]
    C = lambda it: dict(collections.Counter(it).most_common())
    per_piatt = collections.defaultdict(lambda: collections.Counter())
    enti = collections.defaultdict(set)
    for r in ok:
        per_piatt[r["piattaforma"] or "non individuata"][r["giudizio"]] += 1
        enti[r["piattaforma"] or "non individuata"].add(r["ente"])
    return {
        "data": dt.date.today().isoformat(),
        "insiemi": {k: {"gare": sum(1 for r in righe if r["insieme"] == k), "con_documenti": sum(1 for r in righe if r["insieme"] == k and r["documenti"]),
                        "analizzate": sum(1 for r in tutte if r["insieme"] == k),
                        "con_regole": sum(1 for r in ok if r["insieme"] == k)} for k in INSIEMI},
        "gare": len(righe), "con_documenti": sum(1 for r in righe if r["documenti"]), "con_disciplinare": sum(1 for r in righe if r["disciplinare"]),
        "analizzate": len(tutte), "con_regole": len(ok), "senza_regole": len(tutte) - len(ok),
        "costo_usd": round(sum(r.get("costo_usd") or 0 for r in tutte), 2),
        "senza_documenti": C(("login" if r.get("login") else "link generico" if r.get("link_generico") else (r.get("esito_pagina") or "altro"))
                             for r in righe if not r["documenti"]),
        "giudizio": C(r["giudizio"] for r in ok),
        "giudizio_per_insieme": {k: C(r["giudizio"] for r in ok if r["insieme"] == k) for k in INSIEMI},
        "canale_quesiti": C(r["estrazione"]["canale_quesiti"]["valore"] for r in ok),
        "pec_quesiti": C(r["estrazione"]["pec_quesiti"]["valore"] for r in ok),
        "pec_comunicazioni": C(r["estrazione"]["pec_comunicazioni"]["valore"] for r in ok),
        "registrazione_quesiti": C(r["estrazione"]["registrazione_quesiti"]["valore"] for r in ok),
        "pubblicazione_risposte": C(r["estrazione"]["pubblicazione_risposte"]["valore"] for r in ok),
        "pec_stazione_indicata": sum(1 for r in ok if r["estrazione"].get("pec_stazione")),
        "piattaforme": [{"piattaforma": p, "gare": sum(c.values()), "enti": len(enti[p]), **{g: c.get(g, 0) for g in GIUDIZI}}
                        for p, c in sorted(per_piatt.items(), key=lambda x: -sum(x[1].values()))],
        "piattaforme_url_tutte": C(r["piattaforma_url"] or "non individuata" for r in righe),
        "giudizio_per_tipologia": {t: C(r["giudizio"] for r in ok if r["tipologia"] == t) for t in sorted({r["tipologia"] or "?" for r in ok})},
        "regole": {k: sum(1 for r in ok if r["regole"][k]) for k in ("pec_vicino_quesiti", "esclusivamente_piattaforma", "malfunzionamento_pec", "formula_modalita_diverse")},
        "formula_nei_no": sum(1 for r in ok if r["giudizio"] == "no" and r["regole"]["formula_modalita_diverse"]),
        "citazioni_non_trovate": sum(1 for r in tutte if r["citazioni_non_trovate"]),
    }


def e_(s):
    return html.escape(str(s if s is not None else "—"), quote=True)


def num(x):
    return f"{x:,}".replace(",", ".")


def pct(a, b):
    return f"{100 * a / b:.0f}%".replace(".", ",") if b else "—"


ETICHETTE = {"solo_piattaforma": "solo dalla piattaforma", "non_detto": "non detto", "piattaforma_o_pec": "piattaforma o PEC",
             "solo_pec": "solo PEC", "email": "email", "esclusa": "esclusa", "ammessa": "ammessa", "solo_malfunzionamento": "solo se la piattaforma non funziona",
             "si": "sì", "no": "no", "piattaforma": "sulla piattaforma", "entrambi": "piattaforma e profilo del committente",
             "profilo_committente": "profilo del committente", "solo_al_richiedente": "solo a chi ha chiesto",
             "BANDI": "bandi", "INDAGINI_DI_MERCATO_SOTTO_SOGLIA": "indagini di mercato sotto soglia",
             "INDAGINI_DI_MERCATO_PARI_O_SOPRA_SOGLIA": "indagini di mercato sopra soglia"}


def tabella_conta(d, tot, etichette=ETICHETTE):
    righe = "".join(f"<tr><td>{e_((etichette or {}).get(k, k))}</td><td>{num(v)}</td><td>{pct(v, tot)}</td></tr>" for k, v in d.items())
    return f'<table class="vc-req"><thead><tr><th>valore</th><th>gare</th><th>quota</th></tr></thead><tbody>{righe}</tbody></table>'


def esempi(righe, giud, n=4):
    out = []
    for r in [r for r in righe if r.get("giudizio") == giud][:n]:
        x = r["estrazione"]["pec_quesiti"] if r["estrazione"]["pec_quesiti"].get("citazione") else r["estrazione"]["canale_quesiti"]
        if x.get("citazione"):
            out.append(f'<li><a href="{e_(r["url"])}">{e_(r["ente"])}</a> ({e_(r["piattaforma"])}): «{e_(x["citazione"])}» <span class="vc-n">({e_(x.get("fonte"))})</span></li>')
    return "<ul>" + "".join(out) + "</ul>" if out else ""


def pagina(R, righe):
    ok = [r for r in righe if r.get("analisi") == "ok" and r["giudizio"] != "senza_regole"]
    n, G = len(ok), R["giudizio"]
    si, nd, imp, no = (G.get(k, 0) for k in GIUDIZI)
    piatt = "".join(f"<tr><td>{e_(p['piattaforma'])}</td><td>{p['gare']}</td><td>{p['enti']}</td>"
                    + "".join(f"<td>{p[g]}</td>" for g in GIUDIZI) + f"<td>{pct(p['si'] + p['non_determinabile'], p['gare'])}</td></tr>" for p in R["piattaforme"])
    tip = "".join(f"<tr><td>{e_(ETICHETTE.get(t, t))}</td><td>{sum(c.values())}</td>" + "".join(f"<td>{c.get(g, 0)}</td>" for g in GIUDIZI) + "</tr>"
                  for t, c in sorted(R["giudizio_per_tipologia"].items(), key=lambda x: -sum(x[1].values())))
    ins = R["insiemi"]
    testo = f"""---
title: Piattaforme e PEC nelle gare di software
description: "Che cosa dicono i disciplinari delle gare di software sulle piattaforme telematiche e sulla PEC: quante piattaforme, come si pongono i quesiti, quanto spesso si può procedere con la PEC. Analisi dei documenti di {num(R['analizzate'])} gare, {num(n)} con regole sui quesiti, con citazioni verificabili."
largo: true
last_modified_at: {R['data']}
---
<h1>Piattaforme e PEC nelle gare di software</h1>
<p class="lead">Il processo di Preferiamo Software Libero usa <strong>solo la PEC</strong> (D-14, <a href="processo.html#canale">Il processo</a>). Quanto spesso basta? Abbiamo letto i documenti di <strong>{num(R['analizzate'])} gare di software</strong> (disciplinari, bandi, lettere di invito, capitolati), {num(n)} con regole sui quesiti, per vedere come si pongono i quesiti, che posto ha la PEC e su quali piattaforme si svolgono. Stato al <strong>{dt.date.fromisoformat(R['data']).strftime('%d/%m/%Y')}</strong>, ticket <a href="{REPO}/issues/22">#22</a>.</p>
<div class="vc-avviso"><p><strong>Analisi, non parere legale.</strong> I valori vengono da un LLM con citazioni letterali controllate dal software; il giudizio sulla PEC lo calcola il software con regole pubbliche. Se la PEC sia valida quando il disciplinare indica la piattaforma lo dicono i legali (<a href="legale/processo.html#l-04">punto L-04</a>).</p></div>

<h2>In sintesi</h2>
<div class="vc-riepilogo">
 <div class="vc-tile"><b>{pct(si, n)}</b><span>PEC ammessa o canale PEC/email indicato ({si} gare)</span></div>
 <div class="vc-tile"><b>{pct(nd, n)}</b><span>non determinabile dai documenti: si può tentare ({nd})</span></div>
 <div class="vc-tile"><b>{pct(imp, n)}</b><span>improbabile: quesiti dalla piattaforma, PEC non esclusa a parole ({imp})</span></div>
 <div class="vc-tile"><b>{pct(no, n)}</b><span>no: PEC esclusa o solo se la piattaforma non funziona ({no})</span></div>
</div>
<p>Su {num(n)} gare analizzate la PEC è <strong>praticabile in {pct(si + nd, n)}</strong> dei casi (ammessa o non regolata) e <strong>difficile o esclusa in {pct(imp + no, n)}</strong>. I documenti indicano la piattaforma come canale dei quesiti in {num(R['canale_quesiti'].get('solo_piattaforma', 0))} gare ({pct(R['canale_quesiti'].get('solo_piattaforma', 0), n)}).</p>

<h2>Le gare analizzate</h2>
<table class="vc-req"><thead><tr><th>insieme</th><th>gare</th><th>con documenti</th><th>analizzate</th><th>con regole sui quesiti</th></tr></thead><tbody>
<tr><td>gare aperte al {dt.date.fromisoformat(R['data']).strftime('%d/%m/%Y')} (<a href="gare/">dashboard</a>)</td><td>{ins['aperte']['gare']}</td><td>{ins['aperte']['con_documenti']}</td><td>{ins['aperte']['analizzate']}</td><td>{ins['aperte']['con_regole']}</td></tr>
<tr><td>campione 2026: gare di software (CPV 48 o 72) estratte a caso per mese dal <a href="backtest.html">backtesting</a></td><td>{ins['campione_2026']['gare']}</td><td>{ins['campione_2026']['con_documenti']}</td><td>{ins['campione_2026']['analizzate']}</td><td>{ins['campione_2026']['con_regole']}</td></tr>
</tbody></table>
<p>Le percentuali sono calcolate sulle <strong>{num(n)} gare i cui documenti letti contengono regole sui quesiti</strong>. Altre {num(R['senza_regole'])} gare hanno documenti, ma non quelli con le regole (di solito manca il disciplinare: ci sono solo avvisi, capitolati o risposte ai quesiti) e restano fuori. Senza documenti leggibili: {", ".join(f"{e_(k)} {v}" for k, v in R['senza_documenti'].items())}. Sono soprattutto piattaforme che chiedono di registrarsi per vedere i documenti, link generici al portale dell'ente e pagine non più raggiungibili: questa parte non entra nelle percentuali. Costo dell'analisi LLM: {str(R['costo_usd']).replace('.', ',')} USD.</p>

<h2>Le piattaforme</h2>
<p>Piattaforma della gara: quella scritta nei documenti, altrimenti quella riconosciuta dall'indirizzo della pagina. Ultima colonna: quota di gare in cui la PEC è praticabile (ammessa o non regolata).</p>
<div class="vc-matrice-box"><table class="vc-req"><thead><tr><th>piattaforma</th><th>gare</th><th>enti</th><th>PEC sì</th><th>non determinabile</th><th>improbabile</th><th>no</th><th>PEC praticabile</th></tr></thead><tbody>{piatt}</tbody></table></div>

<h2>Come si pongono i quesiti</h2>
<div class="row"><div class="col-md-6"><h3>Canale dei quesiti</h3>{tabella_conta(R['canale_quesiti'], n)}</div>
<div class="col-md-6"><h3>La PEC per i quesiti</h3>{tabella_conta(R['pec_quesiti'], n)}</div>
<div class="col-md-6"><h3>Comunicazioni della stazione appaltante</h3>{tabella_conta(R['pec_comunicazioni'], n)}</div>
<div class="col-md-6"><h3>Registrazione per porre quesiti</h3>{tabella_conta(R['registrazione_quesiti'], n)}</div>
<div class="col-md-6"><h3>Dove si pubblicano le risposte</h3>{tabella_conta(R['pubblicazione_risposte'], n)}</div>
<div class="col-md-6"><h3>Per tipo di procedura</h3><table class="vc-req"><thead><tr><th>procedura</th><th>gare</th><th>sì</th><th>n. d.</th><th>impr.</th><th>no</th></tr></thead><tbody>{tip}</tbody></table></div></div>
<p>Indirizzo PEC della stazione appaltante scritto nei documenti: {num(R['pec_stazione_indicata'])} gare su {num(n)}. Controlli con regole fisse sugli stessi testi: PEC citata vicino a «quesiti» o «chiarimenti» in {R['regole']['pec_vicino_quesiti']} gare, «esclusivamente tramite la piattaforma» (o simili) in {R['regole']['esclusivamente_piattaforma']}, PEC come riserva in caso di malfunzionamento in {R['regole']['malfunzionamento_pec']}.</p>

<h2>Una frase ricorrente</h2>
<p>In {R['formula_nei_no']} delle {no} gare in cui la PEC è esclusa compare la stessa frase: <q>Non viene fornita risposta alle richieste presentate con modalità diverse da quelle sopra indicate</q>, subito dopo la regola che chiede di porre i quesiti dalla piattaforma. È probabile che venga da un modello comune di disciplinare, forse il bando tipo di ANAC [da verificare]. Se è così, la PEC è esclusa per scelta del modello più che della singola stazione appaltante: è un punto da portare ai legali (<a href="legale/processo.html#l-04">L-04</a>) e, se serve, ad ANAC.</p>

<h2>Esempi, con le citazioni</h2>
<h3>PEC ammessa</h3>{esempi(ok, 'si')}
<h3>Quesiti dalla piattaforma, PEC non esclusa a parole</h3>{esempi(ok, 'improbabile')}
<h3>PEC esclusa o solo di riserva</h3>{esempi(ok, 'no')}

<h2>Che cosa cambia per il processo</h2>
<ul>
<li>Le richieste partono per PEC (D-14). Dove la PEC è esclusa ({pct(no, n)}) l'esito atteso è «canale non accessibile»: il cruscotto lo misura e la gara può essere scartata prima dell'invio, se i legali lo consigliano (<a href="legale/processo.html#l-04">L-04</a>).</li>
<li>Dove i documenti indicano la piattaforma ma non escludono la PEC ({pct(imp, n)}) la ricevibilità è il punto da chiarire con i legali.</li>
<li>Dove i documenti non dicono nulla ({pct(nd, n)}) la PEC alla stazione appaltante è la via naturale.</li>
</ul>

<h2>Metodo e limiti</h2>
<ul>
<li>Documenti scaricati con lo stesso arricchimento della <a href="gare/">dashboard</a> (al massimo 8 documenti per gara, prima chiarimenti, disciplinare e bando). Estratti di {FINESTRA} caratteri intorno a quesiti, chiarimenti, PEC, piattaforma e comunicazioni, fino a {num(MAX_ESTRATTI)} caratteri per gara.</li>
<li>Prompt versionato: <a href="{REPO}/blob/main/prompt/analisi-piattaforme.md">prompt/analisi-piattaforme.md</a>, con le regole del giudizio. Citazioni non trovate nei testi: {R['citazioni_non_trovate']} gare (il valore conta come «non detto»).</li>
<li>Il campione 2026 riguarda gare in buona parte già chiuse: i documenti ancora pubblicati possono essere solo una parte. Le gare che chiedono di registrarsi per vedere i documenti sono escluse, e sono proprio quelle più legate alle piattaforme: i numeri sulla PEC vanno letti come un limite superiore.</li>
<li>Dati: <a href="{RAW}dati/piattaforme/analisi.json">analisi.json</a> (una voce per gara, con le citazioni) e <a href="{RAW}dati/piattaforme/riepilogo.json">riepilogo.json</a>. Nomi negli atti di gara pubblici (D-08).</li>
</ul>
"""
    PAGINA.write_text(testo, encoding="utf-8")


if __name__ == "__main__":
    main()
