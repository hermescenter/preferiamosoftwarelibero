"""Pagina «Software delle gare» (#23): base dati dei software di e-procurement e schede di registrazione dei top-10.

Legge dati/piattaforme/software.json (strumenti/software_gare.py) e dati/piattaforme/registrazione.json (schede da fonti
pubbliche, una per software) e scrive docs/software-gare.md.

    python3 strumenti/pagina_software.py
"""
import datetime as dt, html, json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPO = "https://github.com/hermescenter/preferiamosoftwarelibero"
RAW = "https://raw.githubusercontent.com/hermescenter/preferiamosoftwarelibero/main/"
SI = {"si": "sì", "no": "no", "parziale": "in parte", "non_detto": "non detto", "non_trovato": "non trovato"}
LIVELLO = {1: "facile", 2: "facile", 3: "media", 4: "difficile", 5: "impraticabile"}


def e(s):
    return html.escape(str(s if s is not None else "—"), quote=True)


def num(x, d=0):
    return f"{x:,.{d}f}".replace(",", "§").replace(".", ",").replace("§", ".")


def main():
    S = json.loads((ROOT / "dati" / "piattaforme" / "software.json").read_text(encoding="utf-8"))
    R = json.loads((ROOT / "dati" / "piattaforme" / "registrazione.json").read_text(encoding="utf-8"))
    schede = R["schede"]
    tot = S["avvisi"]
    eproc = [s for s in S["software"] if s["tipo"] == "eproc"]
    q_eproc = sum(s["avvisi"] for s in eproc)
    q_top = sum(x["base_dati"]["avvisi"] for x in schede)
    facili = [x for x in schede if x["fattibilita_automazione"] <= 2]
    medie = [x for x in schede if x["fattibilita_automazione"] == 3]
    dure = [x for x in schede if x["fattibilita_automazione"] >= 4]
    q = lambda L: sum(x["base_dati"]["avvisi"] for x in L)
    nomi = lambda L: ", ".join(x["software"] for x in L)
    righe_base = "".join(
        f"<tr><td>{e(s['software'])}</td><td>{e(s['produttore'])}</td><td>{e({'eproc': 'piattaforma di gara', 'albo': 'sito o albo', 'altro': 'altro'}[s['tipo']])}</td>"
        f"<td>{num(s['istanze'])}</td><td>{num(s['avvisi'])}</td><td>{num(s['quota_avvisi'], 1)}%</td><td>{num(s['avvisi_software'])}</td><td>{num(s['enti'])}</td></tr>"
        for s in S["software"] if s["avvisi"] >= 50)
    righe_top = "".join(
        f"<tr><td><a href=\"#{e(x['software'].split()[0].lower())}\">{e(x['software'])}</a></td><td>{num(x['base_dati']['istanze'])}</td>"
        f"<td>{num(x['base_dati']['quota_avvisi'], 1)}%</td><td>{e(SI.get(x['registrazione_unica'], x['registrazione_unica']))}</td>"
        f"<td>{e(SI.get(x['associazioni_ammesse'], x['associazioni_ammesse']))}</td>"
        f"<td>{x['complessita_registrazione']} · {LIVELLO[x['complessita_registrazione']]}</td>"
        f"<td>{x['fattibilita_automazione']} · {LIVELLO[x['fattibilita_automazione']]}</td></tr>" for x in schede)

    def scheda(x):
        r, o = x["requisiti"], x["ostacoli_automazione"]
        fonti = "".join(f'<li><a href="{e(f["url"])}">{e(f.get("cosa") or f["url"])}</a></li>' for f in x["fonti"])
        campi = [("Software", x["nome_completo"]), ("Nella base dati", f"{num(x['base_dati']['istanze'])} istanze, {num(x['base_dati']['avvisi'])} avvisi 2026 ({num(x['base_dati']['quota_avvisi'], 1)}%), {num(x['base_dati']['avvisi_software'])} gare di software, {num(x['base_dati']['enti'])} enti"),
                 ("Registrazione unica per tutte le istanze", SI.get(x["registrazione_unica"], x["registrazione_unica"])),
                 ("Chi può registrarsi", x["chi_puo_registrarsi"]), ("Associazioni ammesse", SI.get(x["associazioni_ammesse"], x["associazioni_ammesse"])),
                 ("Partita IVA", SI.get(r["partita_iva"], r["partita_iva"])), ("PEC", r["pec"]), ("Firma digitale", r["firma_digitale"]),
                 ("SPID, CIE, CNS", r["spid_cie_cns"]), ("Documenti", r["documenti"]), ("Passi", x["passi"]),
                 ("Approvazione manuale", SI.get(x["approvazione_manuale"], x["approvazione_manuale"])),
                 ("Quesiti", x["quesiti"]), ("Firma sul quesito", SI.get(x["quesiti_firma_digitale"], x["quesiti_firma_digitale"])),
                 ("Pubblicazione delle risposte", x["pubblicazione_risposte"]), ("Captcha", o["captcha"]), ("Autenticazione forte", o["autenticazione_forte"]),
                 ("Condizioni d'uso", o["condizioni_uso"]), ("API", o["api"]),
                 ("Complessità della registrazione", f"{x['complessita_registrazione']}/5: {x['motivazione_complessita']}"),
                 ("Automazione del quesito", f"{x['fattibilita_automazione']}/5: {x['motivazione_fattibilita']}")]
        dl = "".join(f"<dt>{e(k)}</dt><dd>{e(v)}</dd>" for k, v in campi)
        return (f'<details class="vc-punto" id="{e(x["software"].split()[0].lower())}"><summary><strong>{e(x["software"])}</strong> · registrazione '
                f'{x["complessita_registrazione"]}/5 · automazione {x["fattibilita_automazione"]}/5</summary><dl>{dl}</dl>'
                f'<p class="vc-punto-meta">Fonti</p><ul class="small">{fonti}</ul></details>')

    testo = f"""---
title: Software delle gare
description: "Base dati dei software di e-procurement usati nelle gare pubbliche italiane del 2026 ({num(tot)} avvisi PVL) e schede dei 10 più usati: come si registra un operatore economico, con quale complessità, se un'associazione può farlo e se l'invio dei quesiti si può automatizzare con il browser."
largo: true
last_modified_at: {dt.date.today().isoformat()}
---
<h1>Software delle gare</h1>
<p class="lead">Su quali piattaforme si svolgono le gare pubbliche italiane, quanto è complicato registrarsi come operatore economico e se l'invio dei quesiti si può automatizzare con il browser. Stato al <strong>{dt.date.fromisoformat(R['generato']).strftime('%d/%m/%Y')}</strong>, ticket <a href="{REPO}/issues/23">#23</a>.</p>
<div class="vc-avviso"><p><strong>Solo analisi.</strong> Le richieste di Preferiamo Software Libero partono per PEC (D-14, D-15, <a href="processo.html#canale">Il processo</a>). Le schede vengono da manuali, regolamenti, disciplinari e pagine pubbliche: <strong>nessun account creato, nessun login, nessun modulo inviato</strong>. Liceità e condizioni d'uso delle automazioni le giudicano i legali (<a href="legale/processo.html#l-15">L-15</a>).</p></div>

<h2>In sintesi</h2>
<div class="vc-riepilogo">
 <div class="vc-tile"><b>{num(len([s for s in eproc if 'non riconosciuta' not in s['software']]))}</b><span>software di gara riconosciuti in {num(sum(s['istanze'] for s in eproc))} istanze</span></div>
 <div class="vc-tile"><b>{num(100 * q_top / tot, 0)}%</b><span>degli avvisi 2026 sui 10 software più usati</span></div>
 <div class="vc-tile"><b>{num(100 * q(facili) / tot, 0)}%</b><span>degli avvisi su software dove automatizzare il quesito è fattibile ({e(nomi(facili))})</span></div>
 <div class="vc-tile"><b>{num(100 * q(dure) / tot, 0)}%</b><span>su software dove è difficile o impraticabile ({e(nomi(dure))})</span></div>
</div>
<ul>
<li><strong>SPID o CIE stanno diventando obbligatori.</strong> PortaleAppalti (dal 1/7/2026) e DigitalPA (da fine luglio 2026) accettano gli operatori italiani solo con SPID o CIE; MEPA dal 2024. Le Regole tecniche AgID sulle piattaforme di approvvigionamento digitale, versione 2.0, chiedono che la piattaforma <em>consenta</em> l'accesso con SPID e CIE (requisito 3.3.1.1-1) e ammettono anche altri meccanismi (3.3.1.1-2) (<a href="https://www.agid.gov.it/sites/agid/files/2026-01/Regole_tecniche_PAD_vers2.pdf">AgID</a>, <a href="https://www.agid.gov.it/sites/agid/files/2026-01/Allegato_2_Regole_PAD_Checklist.pdf">Allegato 2</a>): l'accesso <em>solo</em> con SPID o CIE è una scelta del gestore. Con SPID o CIE a ogni accesso un invio del tutto automatico non è possibile: al massimo una persona entra e il browser compila il quesito.</li>
<li><strong>Una registrazione per ogni ente.</strong> PortaleAppalti (401 istanze), Traspare (344), DigitalPA (309), Jaggaer (48) e Aflink (16) chiedono una registrazione per istanza. TuttoGare (441 istanze) ha invece un account unico; Sintel, SATER, START e MEPA sono piattaforme uniche.</li>
<li><strong>Un'associazione può registrarsi?</strong> Lo dicono esplicitamente solo SATER e Aflink («Onlus, Associazione» senza partita IVA). TuttoGare offre solo «Impresa» o «Professionista». Per le altre non è detto: è una domanda per i legali e per i gestori.</li>
<li><strong>Leggere le risposte è facile.</strong> Quasi tutte le piattaforme pubblicano i chiarimenti di interesse generale nella scheda pubblica della gara (Aflink anche con un feed RSS): il controllo automatico delle risposte non richiede account (#11).</li>
<li><strong>Condizioni d'uso.</strong> Nessuna vieta i robot in modo esplicito nelle versioni attuali, tranne PortaleAppalti («sistemi automatici di interrogazione dei dati», art. 7 c. 6) e, in passato, MEPA. Tutte imputano ogni azione all'operatore e sanzionano l'uso improprio o il sovraccarico. Nessuna offre API agli operatori economici.</li>
</ul>

<h2>I 10 software più usati</h2>
<p>Punteggi da 1 (facile) a 5 (impraticabile). Apri le schede qui sotto per i dettagli e le fonti.</p>
<div class="vc-matrice-box"><table class="vc-req"><thead><tr><th>software</th><th>istanze</th><th>avvisi 2026</th><th>registrazione unica</th><th>associazioni</th><th>registrazione</th><th>automazione del quesito</th></tr></thead><tbody>{righe_top}</tbody></table></div>

<h2>Le schede</h2>
{"".join(scheda(x) for x in schede)}

<h2>Che cosa si può automatizzare</h2>
<ul>
<li><strong>Fattibile</strong> ({e(nomi(facili))}, {num(100 * q(facili) / tot, 0)}% degli avvisi): login con credenziali, quesito di solo testo senza firma, captcha solo in registrazione. Registrazione una tantum a mano, poi invio con il browser, lento e tracciato.</li>
<li><strong>Solo semi-automatico</strong> ({e(nomi(medie))}, {num(100 * q(medie) / tot, 0)}%): SPID o CIE in arrivo o già obbligatori, registrazione per ente o interfacce molto dinamiche. Una persona entra, il browser compila.</li>
<li><strong>Difficile o impraticabile</strong> ({e(nomi(dure))}, {num(100 * q(dure) / tot, 0)}%): SPID o CIE con secondo fattore a ogni accesso, captcha che riconosce i browser automatici, divieti espliciti.</li>
<li><strong>Per tutte</strong>: lettura automatica delle risposte pubblicate nella scheda della gara, senza account.</li>
</ul>
<p>Requisiti giuridici, tecnici e operativi e passi uno per uno, con che cosa resta a una persona: <a href="requisiti-piattaforme.html">Requisiti delle piattaforme</a> (#24).</p>
<p>Prima di qualunque registrazione o prototipo servono il parere dei legali (L-15) e una decisione di Fabio (A-09). Le schede vanno ricontrollate prima dell'uso: manuali e regole cambiano spesso (alcuni punti sono segnati [da verificare]).</p>

<h2>Tutti i software della base dati</h2>
<p>Dominio del link «documenti di gara» di {num(tot)} avvisi PVL del 2026 ({num(S['avvisi_software'])} di software), estratto di analisi-spesa-ict. Software riconosciuto dalle impronte (indirizzo, titolo, generatore, piè di pagina, risorse, testo) su {num(S['domini_aperti'])} domini con almeno {S['soglia_apertura']} avvisi, con la prova per ogni istanza. Il {num(100 * (tot - q_eproc) / tot, 0)}% degli avvisi rimanda a siti istituzionali o non riconosciuti. Software con almeno 50 avvisi:</p>
<div class="vc-matrice-box"><table class="vc-req"><thead><tr><th>software</th><th>produttore</th><th>tipo</th><th>istanze</th><th>avvisi</th><th>quota</th><th>di software</th><th>enti</th></tr></thead><tbody>{righe_base}</tbody></table></div>
<p>Dati: <a href="{RAW}dati/piattaforme/software.json">software.json</a>, <a href="{RAW}dati/piattaforme/istanze.csv">istanze.csv</a> (una riga per dominio, con la prova), <a href="{RAW}dati/piattaforme/registrazione.json">registrazione.json</a> (schede con le fonti). Programmi: <a href="{REPO}/blob/main/strumenti/software_gare.py">software_gare.py</a>, <a href="{REPO}/blob/main/strumenti/pagina_software.py">pagina_software.py</a>.</p>
"""
    (ROOT / "docs" / "software-gare.md").write_text(testo, encoding="utf-8")
    print(f"top-10 {100 * q_top / tot:.1f}%, fattibile {100 * q(facili) / tot:.1f}%, semi {100 * q(medie) / tot:.1f}%, difficile {100 * q(dure) / tot:.1f}%")


if __name__ == "__main__":
    main()
