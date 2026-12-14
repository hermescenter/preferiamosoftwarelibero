"""Cruscotto di misurazione (#19): indicatori di risultato, misurazione ed efficienza.

Gli indicatori sono in `dati/misurazione/indicatori.json`, nel formato dei KPI dichiarativi di Accesso Civico Online
(spec 20). Il calcolo usa il codice di ACO (`aco.risposte.kpi.calcola`) eseguito dal suo ambiente: nessuna copia qui
(AGENTS.md § 3, D-04). Finché non ci sono campagne vere le righe sono una **dimostrazione** con dati finti, generate con
un seme fisso.

    python3 strumenti/misurazione.py --demo [--n 180] [--rigenera]
Uscite: dati/misurazione/demo/pratiche.jsonl, dati/misurazione/demo/kpi.json, docs/cruscotto.md.
"""
import datetime as dt, html, json, random, subprocess, sys, urllib.parse
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
IND = ROOT / "dati" / "misurazione" / "indicatori.json"
DEMO = ROOT / "dati" / "misurazione" / "demo"
PAGINA = ROOT / "docs" / "cruscotto.md"
ACO = Path("/home/ubuntu/accessociviconline")
REPO = "https://github.com/hermescenter/preferiamosoftwarelibero"
RAW = "https://raw.githubusercontent.com/hermescenter/preferiamosoftwarelibero/main/"

ETICHETTE = {
    "equivalenti_ammessi": "equivalenti ammessi", "bando_rettificato": "bando rettificato", "risposta_generica": "risposta generica",
    "rifiuto_motivato": "rifiuto motivato", "rifiuto_non_motivato": "rifiuto senza motivo", "silenzio": "silenzio",
    "gia_ammessi": "già ammessi dal bando", "irricevibile": "irricevibile", "canale_non_accessibile": "canale non accessibile",
    "risposta_tardiva": "risposta tardiva", "scaduta_prima_dell_invio": "scaduta prima dell'invio",
    "pec": "PEC", "piattaforma": "piattaforma telematica", "non_indicato": "non indicato",
    "interoperabilita": "interoperabilità con sistemi in uso", "continuita_migrazione": "continuità e costi di migrazione",
    "convenzione_accordo_quadro": "vincolo di convenzione o accordo quadro", "requisiti_certificazioni": "requisiti e certificazioni",
    "valutazione_comparativa_gia_fatta": "valutazione comparativa già fatta", "tempi_procedura": "tempi della procedura",
    "chiudere": "chiudere e registrare", "informare_impresa": "informare le imprese", "secondo_quesito": "secondo quesito",
    "accesso_civico_valutazione": "accesso civico alla valutazione", "richiesta_pubblicazione": "richiesta di pubblicazione",
    "segnalazione": "segnalazione",
    "aperta": "procedura aperta", "negoziata": "procedura negoziata", "indagine_di_mercato": "indagine di mercato", "ristretta": "procedura ristretta",
}
DIMENSIONI = {"tipo_ente": "tipo di ente", "categoria": "categoria di software", "mese_invio": "mese di invio", "canale": "canale",
              "esito_chiarimento": "esito", "motivo_rifiuto": "motivo", "tipo_procedura": "tipo di procedura",
              "canale_bando": "canale indicato dal bando", "seguito": "seguito deciso"}
FAMIGLIE = [("risultato", "Risultato"), ("misurazione", "Misurazione"), ("efficienza", "Efficienza")]


# ------------------------------------------------------------------ dati finti

def genera_demo(n, seme=2026):
    """Richieste finte ma verosimili (proporzioni ispirate al backtesting #17). Enti finti: «Ente di prova n»."""
    r = random.Random(seme)
    pesa = lambda d: r.choices(list(d), weights=list(d.values()))[0]
    tipi = {"comune": 40, "azienda sanitaria": 15, "università o ricerca": 10, "regione o ente regionale": 8,
            "ministero o ente nazionale": 8, "centrale di committenza": 7, "scuola": 6, "altro ente": 6}
    p_risposta = {"comune": .62, "azienda sanitaria": .78, "università o ricerca": .8, "regione o ente regionale": .85,
                  "ministero o ente nazionale": .7, "centrale di committenza": .92, "scuola": .5, "altro ente": .6}
    categorie = ["gestione documentale e protocollo", "contabilità ed ERP", "sito web e CMS", "posta e collaborazione",
                 "suite per l'ufficio", "sanità: cartella clinica", "GIS e territorio", "servizi online al cittadino",
                 "infrastruttura e cloud", "sicurezza informatica"]
    regioni = ["Piemonte", "Lombardia", "Veneto", "Emilia-Romagna", "Toscana", "Lazio", "Campania", "Puglia", "Sicilia",
               "Sardegna", "Liguria", "Marche", "Abruzzo", "Calabria", "Friuli-Venezia Giulia", "Trentino-Alto Adige", "Umbria"]
    # stessi codici di docs/_data/processo.json e dello schema di estrazione (#21)
    motivi = {"interoperabilita": 30, "continuita_migrazione": 25, "convenzione_accordo_quadro": 12, "requisiti_certificazioni": 10,
              "valutazione_comparativa_gia_fatta": 8, "tempi_procedura": 7, "altro": 8}
    procedure = {"aperta": 50, "negoziata": 30, "indagine_di_mercato": 12, "ristretta": 8}
    inizio, oggi = dt.date(2026, 1, 5), dt.date(2026, 12, 14)
    righe = []
    for i in range(1, n + 1):
        tipo, proc = pesa(tipi), pesa(procedure)
        pub = inizio + dt.timedelta(days=r.randint(0, 314))
        durata = r.randint(6, 15) if proc == "indagine_di_mercato" else r.randint(15, 45)
        scad = pub + dt.timedelta(days=durata)
        t_chiar = scad - dt.timedelta(days=r.choice([4, 6, 7, 10]))
        attesa = r.randint(1, 6)
        invio = pub + dt.timedelta(days=attesa)
        canale_bando = pesa({"piattaforma": 33, "pec": 5, "non_indicato": 62})  # 14/12/2026: 32, 0 e 64 su 96 gare
        aderente_registrato = r.random() < .7
        in_tempo = invio < t_chiar and r.random() < .96
        importo = round(min(5e6, max(8000, r.lognormvariate(11.9, 1.1))), -2)
        x = {"codice": f"DEMO-{i:04d}", "ente": f"Ente di prova {r.randint(1, 130):03d}", "tipo_ente": tipo,
             "regione": r.choice(regioni), "categoria": r.choice(categorie), "tipo_procedura": proc,
             "importo_euro": importo, "data_pubblicazione_bando": pub.isoformat(), "termine_chiarimenti": t_chiar.isoformat(),
             "termine_offerte": scad.isoformat(), "canale_bando": canale_bando, "inviata": False, "canale": None,
             "cambio_canale": False, "data_invio": None, "mese_invio": None, "giorni_pubblicazione_invio": None,
             "sollecitata": False, "risposto": False, "giorni_prima_risposta": None, "risposta_entro_termine": False,
             "risposta_pubblicata": False, "esito_chiarimento": None, "motivo_rifiuto": None, "seguito": None, "rettifica_bando": False,
             "esito_favorevole": 0, "gara_aggiudicata": False, "aggiudicata_soluzione_libera": False, "offerta_aderente": False,
             "costo_llm_usd": round(r.uniform(.06, .18), 3), "minuti_umani": r.randint(6, 14), "approvazione_con_modifiche": False}
        if not in_tempo:
            x["esito_chiarimento"] = "scaduta_prima_dell_invio"
        elif canale_bando == "piattaforma" and not aderente_registrato:
            x["esito_chiarimento"] = "canale_non_accessibile"
        else:
            x.update(inviata=True, canale="piattaforma" if canale_bando == "piattaforma" else "pec", data_invio=invio.isoformat(),
                     mese_invio=invio.strftime("%Y-%m"), giorni_pubblicazione_invio=attesa, approvazione_con_modifiche=r.random() < .18)
            x["minuti_umani"] += r.randint(4, 12) + (8 if x["approvazione_con_modifiche"] else 0)
            x["costo_llm_usd"] = round(x["costo_llm_usd"] + r.uniform(.02, .12), 3)
            solo_piattaforma = x["canale"] == "pec" and r.random() < .15  # l'ente risponde «solo dalla piattaforma»
            if solo_piattaforma and not (aderente_registrato and r.random() < .6):
                x["esito_chiarimento"] = "canale_non_accessibile"
            else:
                if solo_piattaforma:
                    x.update(canale="piattaforma", cambio_canale=True)
                    x["minuti_umani"] += r.randint(8, 15)
                if r.random() < p_risposta[tipo]:
                    g = max(1, round(r.lognormvariate(1.6, .6)))
                    entro = invio + dt.timedelta(days=g) < scad
                    x.update(risposto=True, giorni_prima_risposta=g, risposta_entro_termine=entro, sollecitata=g > 7 and r.random() < .8,
                             risposta_pubblicata=r.random() < (.8 if x["canale"] == "piattaforma" else .45))
                    x["esito_chiarimento"] = "risposta_tardiva" if not entro else pesa(
                        {"equivalenti_ammessi": 27, "bando_rettificato": 7, "gia_ammessi": 8, "risposta_generica": 25,
                         "rifiuto_motivato": 20, "rifiuto_non_motivato": 6, "irricevibile": 7})
                    if x["esito_chiarimento"] == "rifiuto_motivato":
                        x["motivo_rifiuto"] = pesa(motivi)
                else:
                    x.update(esito_chiarimento="silenzio", sollecitata=durata > 12 and r.random() < .85)
            if x["esito_chiarimento"] in ("risposta_generica", "rifiuto_motivato", "rifiuto_non_motivato", "irricevibile", "silenzio"):
                x["seguito"] = ("accesso_civico_valutazione" if x["motivo_rifiuto"] == "valutazione_comparativa_gia_fatta" else
                                pesa({"chiudere": 50, "informare_impresa": 22, "secondo_quesito": 10, "richiesta_pubblicazione": 8,
                                      "segnalazione": 3}))
                x["minuti_umani"] += r.randint(5, 20)
            fav = x["esito_chiarimento"] in ("equivalenti_ammessi", "bando_rettificato")
            x.update(rettifica_bando=x["esito_chiarimento"] == "bando_rettificato", esito_favorevole=int(fav),
                     offerta_aderente=r.random() < (.55 if fav or x["esito_chiarimento"] == "gia_ammessi" else .15))
            if (oggi - scad).days > 45 and r.random() < .75:
                x["gara_aggiudicata"] = True
                x["aggiudicata_soluzione_libera"] = r.random() < (.38 if fav and x["offerta_aderente"] else .07)
        righe.append(x)
    return righe


# ------------------------------------------------------------------ calcolo con ACO

CALCOLO_ACO = """
import sys, json, django
django.setup()
from aco.risposte.kpi import calcola
d = json.load(sys.stdin)
out = {}
for k in d["indicatori"]:
    base = {c: v for c, v in k.items() if c not in ("per", "viste")}
    out[k["codice"]] = {"totale": calcola(base, d["righe"])[0],
                        "viste": [{"per": p, "gruppi": calcola({**base, "per": p}, d["righe"])} for p in k.get("viste", [])]}
json.dump(out, sys.stdout, ensure_ascii=False)
"""


def calcola_con_aco(indicatori, righe):
    r = subprocess.run([str(ACO / ".venv" / "bin" / "python"), "-c", CALCOLO_ACO], cwd=str(ACO),
                       input=json.dumps({"indicatori": indicatori, "righe": righe}), capture_output=True, text=True,
                       env={"DJANGO_SETTINGS_MODULE": "aco.settings", "PATH": "/usr/bin:/bin", "HOME": "/home/ubuntu"})
    if r.returncode:
        sys.exit("calcolo con Accesso Civico Online fallito:\n" + r.stderr[-800:])
    return json.loads(r.stdout)


# ------------------------------------------------------------------ pagina

def e(s):
    return html.escape(str(s), quote=True)


def num(x, dec=0):
    s = f"{x:,.{dec}f}"
    return s.replace(",", "§").replace(".", ",").replace("§", ".")


def fmt(v, unita):
    if v is None:
        return "—"
    if unita == "%":
        return num(v, 1) + "%"
    if unita == "€":
        return num(v / 1e6, 1) + " mln €"
    if unita == "USD":
        return num(v, 2) + " USD"
    if unita in ("giorni", "minuti"):
        return num(v, 1 if v % 1 else 0) + " " + unita
    return num(v)


def etichetta(v):
    return ETICHETTE.get(v, v) if v is not None else "non indicato"


def filtro_testo(f):
    if not f:
        return "tutte le richieste preparate"
    parti = []
    for k, c in f.items():
        if isinstance(c, dict):
            for op, x in c.items():
                parti.append(f"{k} ∈ {{{', '.join(map(str, x))}}}" if op == "in" else f"{k} {op} {x}")
        else:
            parti.append(f"{k} = {str(c).lower()}")
    return " e ".join(parti)


def formula(k):
    f = filtro_testo(k.get("filtro"))
    m = k["misura"]
    if m == "conteggio":
        return f"conteggio delle pratiche con {f}"
    if m == "quota":
        return f"quota di pratiche con {filtro_testo(k['numeratore'])}, su quelle con {f}"
    if m == "rapporto":
        return f"somma di {k['valore']} / somma di {k['divisore']}, sulle pratiche con {f}"
    return f"{m} di {k['valore']}, sulle pratiche con {f}"


def barre(k, vista, gruppi):
    dim = vista[0]
    righe = [(g["gruppo"].get(dim), g["valore"], g["n"]) for g in gruppi if g["valore"] is not None]
    if dim == "mese_invio":
        righe = [x for x in righe if x[0]]
        massimo = max([x[1] for x in righe] or [1]) or 1
        col = "".join(
            f'<div class="vc-col" data-tip="{e(dt.date.fromisoformat(m + "-01").strftime("%m/%Y"))}: {e(fmt(v, k["unita"]))}">'
            f'<span class="vc-col-v">{e(num(v))}</span><span class="vc-col-b" style="height:{max(2, round(100 * v / massimo))}%"></span>'
            f'<span class="vc-col-l">{e(m[5:])}</span></div>' for m, v, _ in sorted(righe))
        return (f'<p class="vc-vista">per {e(DIMENSIONI.get(dim, dim))} (2026)</p><div class="vc-colonne" role="img" '
                f'aria-label="{e(k["nome"])} per mese">{col}</div>')
    if k["unita"] != "%" or k["misura"] == "conteggio":
        righe.sort(key=lambda x: -x[1])
    else:
        righe.sort(key=lambda x: (-x[2], str(x[0])))
    massimo = 100 if k["unita"] == "%" else (max([x[1] for x in righe] or [1]) or 1)
    li = "".join(
        f'<tr data-tip="{e(etichetta(g))}: {e(fmt(v, k["unita"]))}{"" if k["misura"] == "conteggio" else f" (su {n} richieste)"}">'
        f'<th scope="row">{e(etichetta(g))}{"" if k["misura"] in ("conteggio", "somma") else f" <span class=vc-n>({n})</span>"}</th><td class="vc-bv">{e(fmt(v, k["unita"]))}</td>'
        f'<td class="vc-bb"><span class="vc-barra" style="width:{max(1, round(100 * v / massimo))}%"></span></td></tr>'
        for g, v, n in righe)
    return (f'<table class="vc-barre"><caption>per {e(DIMENSIONI.get(dim, dim))}</caption><tbody>{li}</tbody></table>')


def scheda(k, ris):
    t = ris["totale"]
    sotto = "" if k["misura"] in ("conteggio", "somma") else f'<span class="vc-n">su {t["n"]} richieste</span>'
    viste = "".join(barre(k, v["per"], v["gruppi"]) for v in ris["viste"])
    tip = f'{k["descrizione"]}\nCalcolo: {formula(k)}.\nFonte: {k["fonte"]}.'
    return f"""<div class="col-12 col-md-6 col-xl-4 mb-3"><div class="vc-card vc-kpi" id="{e(k['codice'])}">
<h3 tabindex="0" data-tip="{e(tip)}">{e(k['nome'])}</h3>
<p class="vc-kpi-v">{e(fmt(t['valore'], k['unita']))} {sotto}</p>
<p class="vc-kpi-d">{e(k['descrizione'])} <em>Perché:</em> {e(k['perche'])}</p>
{viste}</div></div>"""


def scrivi_pagina(conf, righe, risultati):
    oggi = dt.date.today()
    n_inv = sum(1 for x in righe if x["inviata"])
    corpo = urllib.parse.quote(
        "**Indicatore proposto:**\n\n**Famiglia:** risultato / misurazione / efficienza\n\n**Che cosa misura e perché:**\n\n"
        "**Calcolo** (numeratore, denominatore, gruppi):\n\n**Fonte dei dati:**\n\nVisto nel cruscotto di misurazione (#19).")
    issue = f"{REPO}/issues/new?labels=indicatori&title={urllib.parse.quote('Indicatore: ')}&body={corpo}"
    pulsanti = f"""<div class="vc-azioni">
<a class="btn btn-primary" href="{{{{ site.telegram }}}}">Suggerisci indicatori</a>
<a class="btn btn-outline-primary" href="{issue}">Aggiungi un indicatore all'analisi</a>
<span class="vc-azioni-t">Il primo pulsante apre la chat del gruppo Telegram, il secondo una proposta su GitHub, già impostata.</span></div>"""
    sezioni = []
    for fam, titolo in FAMIGLIE:
        ks = [k for k in conf["indicatori"] if k["famiglia"] == fam]
        sezioni.append(f'<h2 id="{fam}">{titolo}</h2>\n<p>{e(conf["famiglie"][fam])}</p>\n<div class="row">'
                       + "\n".join(scheda(k, risultati[k["codice"]]) for k in ks) + "</div>")
    definizioni = "".join(
        f'<tr><td><a href="#{e(k["codice"])}">{e(k["nome"])}</a><br><code>{e(k["codice"])}</code></td><td>{e(k["famiglia"])}</td>'
        f'<td>{e(formula(k))}</td><td>{e(k["unita"])}</td><td>{e(k["fonte"])}</td></tr>' for k in conf["indicatori"])
    tabella = "".join(
        f'<tr><td>{e(x["codice"])}</td><td>{e(x["ente"])}</td><td>{e(x["tipo_ente"])}</td><td>{e(x["categoria"])}</td>'
        f'<td>{e(etichetta(x["tipo_procedura"]))}</td><td>{e(num(x["importo_euro"]))}</td>'
        f'<td>{e(x["data_invio"] or "non inviata")}</td><td>{e(etichetta(x["canale"]) if x["canale"] else "—")}</td>'
        f'<td>{e(etichetta(x["esito_chiarimento"]) if x["esito_chiarimento"] else "—")}</td>'
        f'<td>{"sì" if x["risposta_pubblicata"] else "no"}</td></tr>' for x in righe)
    pagina = f"""---
title: Cruscotto di misurazione
description: "Gli indicatori di Preferiamo Software Libero: risultato (equivalenti ammessi, bandi rettificati, gare vinte con software libero), misurazione (risposte, tempi, pubblicazione) ed efficienza (tempi, lavoro umano, costo LLM). Oggi in versione dimostrativa con dati finti."
largo: true
last_modified_at: {oggi.isoformat()}
---
<h1>Cruscotto di misurazione</h1>
<div class="vc-avviso vc-demo"><p><strong>Dimostrazione con dati finti.</strong> Nessuna richiesta è stata ancora inviata agli enti.
I numeri qui sotto vengono da {len(righe)} richieste <strong>inventate</strong> ({n_inv} inviate), con enti finti («Ente di prova n»), per mostrare come
funzionerà il cruscotto e discutere gli indicatori prima delle campagne. Generati il {oggi.strftime('%d/%m/%Y')}, ticket
<a href="{REPO}/issues/19">#19</a>.</p></div>
<p class="lead">Che cosa misuriamo: se gli enti rispondono e pubblicano le risposte, se ammettono soluzioni equivalenti libere o in riuso,
se le gare cambiano e chi le vince, e quanto costa ottenere un risultato. Passa il mouse (o tocca) sul nome di un indicatore per vedere il calcolo.</p>
{pulsanti}
{chr(10).join(sezioni)}

<h2 id="come">Come si calcola</h2>
<ul>
<li>Gli <strong>invii</strong> e le <strong>risposte</strong> stanno in <a href="https://accessociviconline.it/">Accesso Civico Online</a> (ACO), che gestisce campagne, ricevute, termini, solleciti e lettura delle risposte con l'LLM (<a href="{REPO}/issues/8">#8</a>, D-04).</li>
<li>Gli indicatori sono scritti nel <strong>formato dei KPI di ACO</strong> (<a href="{RAW}dati/misurazione/indicatori.json">indicatori.json</a>) e calcolati con il <strong>codice di ACO</strong>: nessuna copia del motore qui. Con le campagne vere ACO li calcola sulle pratiche e li pubblica nella sua istantanea pubblica.</li>
<li>Stati, esiti, canali e seguiti sono quelli del <a href="{{{{ '/processo.html' | relative_url }}}}">processo</a> (<a href="{REPO}/issues/21">#21</a>); i campi vengono dallo schema di estrazione delle risposte di ACO.</li>
<li>L'esito delle gare (rettifiche, aggiudicazioni) viene dall'<a href="https://osservatorio.mxmap.it/">Osservatorio nazionale sulla sovranità digitale</a> (PVL e BDNCP di ANAC); le offerte presentate dalle dichiarazioni degli aderenti.</li>
<li>Le gare oggetto delle richieste sono quelle della pagina <a href="{{{{ '/gare/' | relative_url }}}}">Gare aperte</a>; il <a href="{{{{ '/backtest.html' | relative_url }}}}">backtesting</a> stima i volumi (circa 1.080 richieste dal 1/1 al 14/12/2026).</li>
</ul>

<h2 id="definizioni">Definizioni degli indicatori</h2>
<div class="vc-matrice-box"><table class="vc-req"><thead><tr><th>indicatore</th><th>famiglia</th><th>calcolo</th><th>unità</th><th>fonte</th></tr></thead>
<tbody>{definizioni}</tbody></table></div>

<h2 id="richieste">Le richieste della dimostrazione</h2>
<p>Dati finti, scaricabili: <a href="{RAW}dati/misurazione/demo/pratiche.jsonl">pratiche.jsonl</a> ({len(righe)} righe) e <a href="{RAW}dati/misurazione/demo/kpi.json">kpi.json</a> (valori calcolati).
Con le campagne vere qui ci sarà una riga per ogni richiesta, con la gara, l'ente, la categoria, le soluzioni equivalenti citate, la ricevuta, la risposta e il link alla sua pubblicazione (<a href="{REPO}/issues/12">#12</a>).</p>
<details><summary>Mostra le {len(righe)} richieste finte</summary>
<div class="vc-matrice-box"><table class="vc-req"><thead><tr><th>codice</th><th>ente</th><th>tipo di ente</th><th>categoria</th><th>procedura</th><th>importo €</th><th>inviata</th><th>canale</th><th>esito</th><th>pubblicata</th></tr></thead>
<tbody>{tabella}</tbody></table></div></details>

<h2 id="proponi">Manca un indicatore?</h2>
<p>Gli indicatori sono una proposta (versione {e(conf['versione'])} del {dt.date.fromisoformat(conf['data']).strftime('%d/%m/%Y')}): si scelgono prima delle campagne, non dopo aver visto i risultati.</p>
{pulsanti}
<script src="{{{{ '/assets/cruscotto.js' | relative_url }}}}" defer></script>
"""
    PAGINA.write_text(pagina, encoding="utf-8")


def main():
    if "--demo" not in sys.argv:
        sys.exit("Per ora c'è solo la dimostrazione: python3 strumenti/misurazione.py --demo (i dati veri arriveranno da ACO, #19).")
    n = int(sys.argv[sys.argv.index("--n") + 1]) if "--n" in sys.argv else 180
    conf = json.loads(IND.read_text(encoding="utf-8"))
    DEMO.mkdir(parents=True, exist_ok=True)
    f = DEMO / "pratiche.jsonl"
    if "--rigenera" in sys.argv or not f.exists():
        f.write_text("".join(json.dumps(x, ensure_ascii=False) + "\n" for x in genera_demo(n)), encoding="utf-8")
    righe = [json.loads(l) for l in f.read_text(encoding="utf-8").splitlines() if l]
    ris = calcola_con_aco(conf["indicatori"], righe)
    (DEMO / "kpi.json").write_text(json.dumps({"dimostrazione": True, "righe": len(righe), "indicatori_versione": conf["versione"],
                                               "calcolato_con": "aco.risposte.kpi.calcola", "kpi": ris},
                                              ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    scrivi_pagina(conf, righe, ris)
    for k in conf["indicatori"]:
        print(f"{k['famiglia']:12} {k['nome']:50} {fmt(ris[k['codice']]['totale']['valore'], k['unita'])}")


if __name__ == "__main__":
    main()
