"""Dashboard delle gare aperte (#16): genera docs/gare/index.html da dati/gare/ (gare-aperte.csv, arricchimento.json,
estrazioni.json). Pagina statica, leggibile senza JavaScript; il filtro è un piccolo script in linea. Non modificare a
mano la pagina generata.

    python3 strumenti/dashboard.py
"""
import collections, csv, datetime as dt, html, json, re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
D = ROOT / "dati" / "gare"
PAGINA = ROOT / "docs" / "gare" / "index.html"
REPO = "https://github.com/hermescenter/preferiamosoftwarelibero"
E = lambda s: html.escape(str(s if s is not None else ""), quote=True)
ETICHETTE = {"piattaforma": "tramite la piattaforma", "pec": "PEC", "email": "email", "piattaforma_e_pec": "piattaforma e PEC",
             "altro": "altro", "non_indicato": "non indicato", "pagina_gara_piattaforma": "pagina della gara sulla piattaforma",
             "sezione_comunicazioni": "sezione comunicazioni", "profilo_committente": "profilo del committente", "si": "sì", "no": "no"}


def pct(a, b):
    return f"{100 * a / b:.0f}%" if b else "—"


def num(x):
    return f"{x:,.0f}".replace(",", ".")


def data_it(s):
    try:
        d = dt.date.fromisoformat((s or "")[:10])
        return d.strftime("%d/%m/%Y")
    except ValueError:
        return s or "—"


def cit(x):
    if not isinstance(x, dict) or not x.get("citazione"):
        return ""
    avviso = ' <span class="badge bg-warning text-dark">citazione non trovata nei materiali</span>' if x.get("citazione_non_trovata") else ""
    return f'<blockquote class="small mb-1">«{E(x["citazione"])}» <span class="text-muted">— {E(x.get("fonte"))}</span>{avviso}</blockquote>'


def main():
    righe = list(csv.DictReader((D / "gare-aperte.csv").open(encoding="utf-8")))
    stato = json.loads((D / "stato.json").read_text(encoding="utf-8"))
    arr = {a["id_avviso"]: a for a in json.loads((D / "arricchimento.json").read_text(encoding="utf-8"))["avvisi"]} if (D / "arricchimento.json").exists() else {}
    est = {a["id_avviso"]: a for a in json.loads((D / "estrazioni.json").read_text(encoding="utf-8"))["avvisi"]} if (D / "estrazioni.json").exists() else {}
    avvisi = collections.OrderedDict()
    for r in righe:
        avvisi.setdefault(r["id_avviso"], []).append(r)
    n = len(avvisi)
    A = [arr.get(k, {}) for k in avvisi]
    X = [(est.get(k) or {}).get("estrazione") or {} for k in avvisi]
    raggiunte = sum(a.get("esito") == "ok" for a in A)
    con_doc = sum(any(d.get("esito") == "scaricato" for d in a.get("documenti", [])) for a in A)
    ch_doc = sum(bool((a.get("chiarimenti") or {}).get("documenti_pubblicati")) for a in A)
    ch_any = sum(bool(a.get("chiarimenti_trovati")) for a in A)
    estratte = sum(bool(x) for x in X)
    t_ch = sum(bool((x.get("termine_chiarimenti") or {}).get("data") or (x.get("termine_chiarimenti") or {}).get("regola")) for x in X)
    canali = collections.Counter((x.get("canale_chiarimenti") or {}).get("canale", "non_indicato") for x in X if x)
    pubbl = collections.Counter((x.get("pubblicazione_risposte") or {}).get("dove", "non_indicato") for x in X if x)
    prodotti = [p for x in X for p in x.get("prodotti_indicati") or []]
    sl = sum(bool(x.get("software_libero_riuso")) for x in X)
    importo = sum(float(r["importo"] or 0) for r in righe)

    piatt = collections.defaultdict(lambda: collections.Counter())
    for k, a, x in zip(avvisi, A, X):
        p = a.get("piattaforma", "non ancora controllata")
        c = piatt[p]
        c["gare"] += 1
        c["raggiunte"] += a.get("esito") == "ok"
        c["documenti"] += any(d.get("esito") == "scaricato" for d in a.get("documenti", []))
        c["chiarimenti"] += bool(a.get("chiarimenti_trovati"))
        c["termine"] += bool((x.get("termine_chiarimenti") or {}).get("data"))
    tab_piatt = "\n".join(f"<tr><td>{E(p)}</td><td>{c['gare']}</td><td>{c['raggiunte']}</td><td>{c['documenti']}</td><td>{c['chiarimenti']}</td><td>{c['termine']}</td></tr>"
                          for p, c in sorted(piatt.items(), key=lambda kv: -kv[1]["gare"]))

    righe_html, piattaforme = [], sorted({a.get("piattaforma", "non ancora controllata") for a in A})
    for (k, rr), a, x in zip(avvisi.items(), A, X):
        r0 = rr[0]
        e = est.get(k) or {}
        ogg = (x.get("oggetto_sintetico") or r0["oggetto_lotto"] or r0["oggetto"])[:220]
        tch = x.get("termine_chiarimenti") or {}
        can = x.get("canale_chiarimenti") or {}
        pub = x.get("pubblicazione_risposte") or {}
        ch = a.get("chiarimenti") or {}
        stato_pag = {"ok": "trovata", "login richiesto": "login richiesto", "pagina generica": "link generico",
                     "pagina senza documenti": "senza documenti"}.get(a.get("esito"), a.get("esito") or "non controllata")
        badge = "success" if a.get("esito") == "ok" else "secondary"
        docs = "".join(f'<li>{"✔" if d.get("esito") == "scaricato" else "✖"} <a href="{E(d["url"])}" rel="nofollow noopener">{E(d.get("nome_file") or d["testo"] or "documento")}</a>'
                       f'{" (chiarimenti)" if d.get("chiarimento") else ""}{"" if d.get("esito") == "scaricato" else " — " + E(d.get("esito"))}</li>' for d in a.get("documenti", []))
        sez = "".join(f'<li><a href="{E(s["url"])}" rel="nofollow noopener">{E(s["testo"] or s["url"])}</a></li>' for s in ch.get("sezioni", []))
        prods = "".join(f'<li>{E(p["prodotto"])} ({E(p["ruolo"])}{", «o equivalente»" if p.get("o_equivalente") else ", senza «o equivalente»"}){cit(p)}</li>' for p in x.get("prodotti_indicati") or [])
        slr = "".join(f"<li>{E(s['tema'])}{cit(s)}</li>" for s in x.get("software_libero_riuso") or [])
        probl = "".join(f"<li>{E(p)}</li>" for p in (x.get("problemi") or []) + (e.get("controlli_falliti") or []))
        lotti = "".join(f"<li><code>{E(r['cig'])}</code> {E(r['oggetto_lotto'][:150])} — {num(float(r['importo'] or 0))} € — CPV {E(r['cpv_codice'])} {E(r['cpv_testo'])}</li>" for r in rr)
        dettaglio = f"""
<div class="row g-3 small">
 <div class="col-md-6"><h4 class="h6">Gara</h4><ul class="mb-2">{lotti}</ul>
  <p class="mb-1">Ente: <strong>{E(r0['denominazione_sa'])}</strong> (CF {E(r0['cf_sa'])}) · {E(r0['tipologia'].replace('_', ' ').lower())} · pubblicata il {data_it(r0['data_pubblicazione'])}</p>
  <p class="mb-1">Pagina della gara: {f'<a href="{E(a.get("url_finale") or a.get("url") or r0["documenti_di_gara_link"])}" rel="nofollow noopener">{E(a.get("piattaforma") or "link")}</a>'} — {E(stato_pag)}{" (pagina dinamica, letta con Chrome)" if a.get("dinamica") else ""}</p>
  <h4 class="h6 mt-3">Documenti ({a.get('documenti_trovati', 0)} link nella pagina, scaricati i principali)</h4><ul class="mb-2">{docs or "<li>nessuno</li>"}</ul></div>
 <div class="col-md-6"><h4 class="h6">Chiarimenti</h4>
  <p class="mb-1">Termine per i chiarimenti: <strong>{E(data_it(tch.get('data')) if tch.get('data') else (tch.get('regola') or 'non trovato'))}</strong></p>{cit(tch)}
  <p class="mb-1">Come si chiedono: <strong>{E(ETICHETTE.get(can.get('canale'), can.get('canale') or 'non estratto'))}</strong>{(' — ' + E(can['indirizzo'])) if can.get('indirizzo') else ''}</p>{cit(can)}
  <p class="mb-1">Dove si pubblicano le risposte: <strong>{E(ETICHETTE.get(pub.get('dove'), pub.get('dove') or 'non estratto'))}</strong>{(' — <a href="' + E(pub['url']) + '" rel="nofollow noopener">link</a>') if pub.get('url') else ''}</p>{cit(pub)}
  <p class="mb-1">Risposte già pubblicate nella pagina: <strong>{len(ch.get('documenti_pubblicati', []))}</strong> documenti{(' — sezioni: <ul>' + sez + '</ul>') if sez else ''}</p>
  {"<h4 class='h6 mt-3'>Prodotti indicati nei documenti</h4><ul>" + prods + "</ul>" if prods else ""}
  {"<h4 class='h6 mt-3'>Software libero e riuso nei documenti</h4><ul>" + slr + "</ul>" if slr else ""}
  {"<h4 class='h6 mt-3'>Problemi</h4><ul>" + probl + "</ul>" if probl else ""}
  <p class="text-muted mb-0">{E((e.get('prompt') or 'estrazione LLM non ancora fatta') + (' · ' + e['modello'] if e.get('modello') else ''))}</p></div>
</div>"""
        tot_imp = sum(float(r["importo"] or 0) for r in rr)
        righe_html.append(
            f'<tr data-p="{E(a.get("piattaforma", "non ancora controllata"))}" data-s="{E(r0["software"])}" data-t="{E((ogg + " " + r0["denominazione_sa"]).lower())}">'
            f'<td data-v="{E(r0["termine_offerte"][:10])}">{data_it(r0["termine_offerte"])}<br><span class="small text-muted">{E(r0["giorni_al_termine"])} gg</span></td>'
            f'<td>{E(r0["denominazione_sa"])}</td>'
            f'<td><details><summary>{E(ogg)}</summary>{dettaglio}</details></td>'
            f'<td data-v="{tot_imp:.0f}" class="text-end">{num(tot_imp)}&nbsp;€</td>'
            f'<td><span class="badge bg-{badge}">{E(stato_pag)}</span></td>'
            f'<td>{"✔ " + str(len(ch.get("documenti_pubblicati", []))) if ch.get("documenti_pubblicati") else ("sezione" if ch.get("sezioni") else ("citati" if (ch.get("frasi") or ch.get("frasi_trovate")) else "—"))}</td>'
            f'<td>{E(data_it(tch["data"])) if tch.get("data") else "—"}</td>'
            f'<td>{E(ETICHETTE.get(can.get("canale"), "—"))}</td></tr>')

    opt = "".join(f'<option>{E(p)}</option>' for p in piattaforme)
    can_txt = ", ".join(f"{ETICHETTE.get(k, k)} {v}" for k, v in canali.most_common())
    pub_txt = ", ".join(f"{ETICHETTE.get(k, k)} {v}" for k, v in pubbl.most_common())
    oeq = sum(bool(p.get("o_equivalente")) for p in prodotti)
    gen = dt.date.fromisoformat(stato["aggiornato"]).strftime("%d/%m/%Y")
    RAW = "https://raw.githubusercontent.com/hermescenter/preferiamosoftwarelibero/main/"
    dataset = {"@context": "https://schema.org", "@type": "Dataset", "@id": "https://preferiamosoftwarelibero.it/gare/#dataset",
               "name": "Gare aperte di software nelle pubbliche amministrazioni italiane",
               "description": f"Gare di software con il termine per le offerte non scaduto al {gen}, dalla Pubblicità a valore legale di ANAC, arricchite con pagina del bando, documenti, termine e canale dei chiarimenti e pubblicazione delle risposte (estrazione LLM con citazioni). {n} gare, {len(righe)} lotti.",
               "url": "https://preferiamosoftwarelibero.it/gare/", "inLanguage": "it", "isAccessibleForFree": True,
               "license": "https://creativecommons.org/licenses/by-sa/4.0/", "dateModified": stato["aggiornato"],
               "creator": {"@type": "Organization", "name": "Hermes Center", "url": "https://hermescenter.org/"},
               "isBasedOn": ["https://pubblicitalegale.anticorruzione.it/", "https://github.com/mxmap-it/analisi-spesa-ict"],
               "spatialCoverage": {"@type": "Place", "name": "Italia"},
               "keywords": ["gare d'appalto", "software", "pubblica amministrazione", "richiesta di chiarimenti", "software libero", "riuso", "art. 68 CAD", "ANAC", "PVL"],
               "variableMeasured": ["CIG", "stazione appaltante", "termine offerte", "importo", "CPV", "pagina del bando", "termine chiarimenti", "canale chiarimenti", "pubblicazione delle risposte"],
               "distribution": [{"@type": "DataDownload", "encodingFormat": "text/csv", "contentUrl": RAW + "dati/gare/gare-aperte.csv"},
                                {"@type": "DataDownload", "encodingFormat": "application/json", "contentUrl": RAW + "dati/gare/arricchimento.json"},
                                {"@type": "DataDownload", "encodingFormat": "application/json", "contentUrl": RAW + "dati/gare/estrazioni.json"}]}
    pagina = f"""---
title: Gare aperte di software
description: "Le gare di software aperte oggi nelle pubbliche amministrazioni italiane, dalla Pubblicità a valore legale di ANAC: pagina del bando, documenti, termine e modalità dei chiarimenti, dove si pubblicano le risposte."
largo: true
last_modified_at: {stato['aggiornato']}
---
<h1>Gare aperte di software</h1>
<p class="lead">Stato al <strong>{gen}</strong>: <strong>{n} gare</strong> ({len(righe)} lotti) con il termine per le offerte non ancora scaduto, per {num(importo / 1e6)} milioni di euro di valore stimato. Fonte: Pubblicità a valore legale di ANAC (PVL), scaricata fino al {data_it(stato.get('pvl_scaricata_fino_al'))}. La pagina si aggiorna ogni mattina; le gare già viste si ricontrollano ogni 3 giorni.</p>
<div class="vc-avviso"><p><strong>Analisi, nessun invio.</strong> Questa pagina serve a preparare le richieste di chiarimento: nessuna richiesta è stata mandata agli enti. I dati estratti con l'LLM hanno sempre la citazione del documento; vanno controllati prima dell'uso. <a href="{{{{ '/backtest.html' | relative_url }}}}">Backtesting dal 1/1/2026</a> · ticket <a href="{REPO}/issues/16">#16</a>.</p></div>

<h2>In sintesi</h2>
<div class="vc-riepilogo">
 <div class="vc-tile"><b>{pct(raggiunte, n)}</b><span>pagina del bando trovata, con documenti ({raggiunte} su {n})</span></div>
 <div class="vc-tile"><b>{pct(con_doc, n)}</b><span>documenti scaricati ({con_doc})</span></div>
 <div class="vc-tile"><b>{pct(ch_any, n)}</b><span>chiarimenti citati o pubblicati nella pagina ({ch_any}); risposte già pubblicate in {ch_doc}</span></div>
 <div class="vc-tile"><b>{pct(t_ch, estratte) if estratte else "—"}</b><span>termine dei chiarimenti trovato dall'LLM ({t_ch} su {estratte} gare analizzate)</span></div>
</div>
<ul>
 <li><strong>Come si chiedono i chiarimenti</strong> (estrazione LLM su {estratte} gare): {E(can_txt) or "estrazione non ancora fatta"}.</li>
 <li><strong>Dove si pubblicano le risposte</strong>: {E(pub_txt) or "—"}.</li>
 <li><strong>Prodotti di un produttore indicati</strong> nei documenti: {len(prodotti)}, di cui {oeq} con «o equivalente». Citano software libero, riuso o art. 68 CAD: {sl} gare.</li>
 <li>Lotti di software per CPV 48/72: {stato.get('segnale_cpv')}; solo per parole dell'oggetto (da controllare): {stato.get('segnale_testo')}.</li>
</ul>

<h2>Per piattaforma</h2>
<table class="table table-sm"><thead><tr><th scope="col">piattaforma</th><th scope="col">gare</th><th scope="col">pagina trovata</th><th scope="col">documenti scaricati</th><th scope="col">chiarimenti nella pagina</th><th scope="col">termine chiarimenti (LLM)</th></tr></thead>
<tbody>{tab_piatt}</tbody></table>

<h2>Elenco</h2>
<form class="row g-2 mb-2" onsubmit="return false" aria-label="Filtri">
 <div class="col-md-5"><label class="form-label small" for="f-testo">Cerca</label><input id="f-testo" class="form-control form-control-sm" type="search" placeholder="ente o oggetto"></div>
 <div class="col-md-4"><label class="form-label small" for="f-piatt">Piattaforma</label><select id="f-piatt" class="form-select form-select-sm"><option value="">tutte</option>{opt}</select></div>
 <div class="col-md-3"><label class="form-label small" for="f-segn">Segnale</label><select id="f-segn" class="form-select form-select-sm"><option value="">tutti</option><option value="cpv">CPV 48/72</option><option value="testo">solo testo</option></select></div>
</form>
<p class="small text-muted" id="conta" aria-live="polite"></p>
<table class="table table-sm align-top" id="gare"><thead><tr>
 <th scope="col" title="Termine per presentare le offerte, dalla PVL">termine offerte</th><th scope="col">ente</th><th scope="col" title="Apri la riga per i dettagli">oggetto</th>
 <th scope="col" class="text-end" title="Valore complessivo stimato dei lotti">importo</th><th scope="col" title="Esito dell'apertura del link «documenti di gara» della PVL">pagina del bando</th>
 <th scope="col" title="Risposte ai quesiti pubblicate nella pagina, sezione dedicata o citazione dei chiarimenti">chiarimenti</th><th scope="col" title="Estratto dall'LLM dai documenti">termine chiarimenti</th><th scope="col" title="Estratto dall'LLM dai documenti">canale</th></tr></thead>
<tbody>
{chr(10).join(righe_html)}
</tbody></table>

<h2>Dati e metodo</h2>
<ul>
 <li>Dati: <a href="{REPO}/blob/main/dati/gare/gare-aperte.csv">gare-aperte.csv</a>, <a href="{REPO}/blob/main/dati/gare/arricchimento.json">arricchimento.json</a>, <a href="{REPO}/blob/main/dati/gare/estrazioni.json">estrazioni.json</a> (CC BY-SA 4.0; fonte PVL di ANAC [licenza dei dati di origine da verificare]).</li>
 <li><strong>Gare</strong>: estratto giornaliero dei bandi PVL di <a href="https://github.com/mxmap-it/analisi-spesa-ict/issues/97">analisi-spesa-ict</a> (Osservatorio nazionale sulla sovranità digitale). La PVL non contiene i documenti: solo il link alla piattaforma.</li>
 <li><strong>Pagina del bando, documenti, chiarimenti</strong>: <a href="{REPO}/blob/main/strumenti/arricchisci.py">arricchisci.py</a> apre il link, riconosce la piattaforma, cerca risposte ai quesiti e sezioni dei chiarimenti, scarica i documenti principali (bando, disciplinare, capitolato, chiarimenti). Solo pagine pubbliche, una richiesta alla volta.</li>
 <li><strong>Estrazione LLM</strong>: prompt e schema in <a href="{REPO}/blob/main/prompt/estrazione-gara.md">prompt/estrazione-gara.md</a>; ogni dato ha una citazione letterale, controllata in automatico contro i materiali.</li>
 <li>Limiti: le pagine che chiedono il login o sono generiche non danno documenti; un termine può cambiare con una rettifica; il segnale «testo» include gare che non sono software.</li>
</ul>
<script type="application/ld+json">{json.dumps(dataset, ensure_ascii=False)}</script>
<script>
(function(){{var q=document.getElementById('f-testo'),p=document.getElementById('f-piatt'),s=document.getElementById('f-segn'),c=document.getElementById('conta'),rr=[].slice.call(document.querySelectorAll('#gare tbody tr'));
function f(){{var t=q.value.toLowerCase(),n=0;rr.forEach(function(r){{var ok=(!t||r.dataset.t.indexOf(t)>-1)&&(!p.value||r.dataset.p===p.value)&&(!s.value||r.dataset.s===s.value);r.hidden=!ok;if(ok)n++;}});c.textContent=n+' gare su '+rr.length;}}
[q,p,s].forEach(function(e){{e.addEventListener('input',f);}});f();}})();
</script>
"""
    PAGINA.parent.mkdir(parents=True, exist_ok=True)
    PAGINA.write_text(pagina, encoding="utf-8")
    print(f"dashboard: {n} gare, arricchite {len([a for a in A if a])}, estratte {estratte}")


if __name__ == "__main__":
    main()
