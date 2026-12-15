"""Pagina «Requisiti delle piattaforme» (#24, seguito di #23).

Unisce le schede di ricerca lavoro/requisiti/scheda-*.json (una per software, da fonti pubbliche, schema in
lavoro/requisiti/schema.json) in dati/piattaforme/requisiti.json e scrive docs/requisiti-piattaforme.md:
requisiti giuridici, tecnici e operativi, passi di iscrizione e di invio del quesito classificati
automatizzabile / semi-automatico / umano, e come ridurre l'intervento umano.

    python3 strumenti/pagina_requisiti.py            # unisce le schede e scrive la pagina
    python3 strumenti/pagina_requisiti.py --solo-pagina   # riscrive la pagina da dati/piattaforme/requisiti.json
"""
import datetime as dt, html, json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPO = "https://github.com/hermescenter/preferiamosoftwarelibero"
RAW = "https://raw.githubusercontent.com/hermescenter/preferiamosoftwarelibero/main/"
DATI = ROOT / "dati" / "piattaforme" / "requisiti.json"
TIPO = {"automatizzabile": ("m-alto", "automatizzabile"), "semi": ("m-medio", "semi-automatico"), "umano": ("m-basso", "umano")}
FREQ = {"una_volta": "una volta", "per_ente": "per ente", "per_sessione": "per sessione", "per_quesito": "per quesito",
        "periodica": "periodica", "per_impresa": "per impresa"}
ESITO = {"praticabile": ("m-alto", "praticabile"), "con_limiti": ("m-medio", "con limiti"),
         "non_praticabile": ("m-basso", "non praticabile"), "non_detto": ("m-non_determinabile", "non detto")}
CHI = {"impresa": "impresa", "assoli": "ASSOLI", "gestore": "gestore", "ente": "ente"}
AUTO = {"vieta": ("m-basso", "vieta"), "ambigua": ("m-medio", "ambigua"), "silente": ("m-non_determinabile", "non ne parla"),
        "permette": ("m-alto", "permette")}
SI = {"si": "sì", "no": "no", "non_detto": "non detto"}


def e(s):
    return html.escape(str(s if s is not None else "—"), quote=True)


def slug(nome):
    return re.sub(r"[^a-z]", "", nome.split()[0].lower())


def num(x, d=0):
    return f"{x:,.{d}f}".replace(",", "§").replace(".", ",").replace("§", ".")


def unisci():
    reg = {slug(x["software"]): x for x in json.loads((ROOT / "dati" / "piattaforme" / "registrazione.json").read_text(encoding="utf-8"))["schede"]}
    schede = []
    for s, r in reg.items():
        f = ROOT / "lavoro" / "requisiti" / f"scheda-{s}.json"
        if not f.exists():
            sys.exit(f"manca {f}")
        x = json.loads(f.read_text(encoding="utf-8"))
        x["software"] = r["software"]
        x["nome_completo"] = r["nome_completo"]
        x["base_dati"] = r["base_dati"]
        x["fattibilita_automazione"] = r["fattibilita_automazione"]
        for chiave in ("passi_iscrizione", "passi_quesito"):
            for p in x[chiave]:
                if p.get("tipo") not in TIPO:
                    sys.exit(f"{s}: tipo non valido {p.get('tipo')!r} in {chiave}")
                if p.get("frequenza") not in FREQ:
                    sys.exit(f"{s}: frequenza non valida {p.get('frequenza')!r} in {chiave}")
                # controllo umano dei testi: scelta del processo (D-04, solo in fase iniziale), non requisito della piattaforma
                p["processo"] = bool(re.search(r"approv", p["passo"], re.I))
                # accesso alternativo (per esempio SPID dove basta la password): non obbligatorio
                p["alternativo"] = bool(re.search(r"alternativ", p["passo"], re.I))
        a = x["requisiti_giuridici"]["condizioni_uso"]["automazione"]
        if a not in AUTO:
            sys.exit(f"{s}: condizioni_uso.automazione non valida {a!r}")
        fa = ROOT / "lavoro" / "requisiti" / f"assoli-{s}.json"
        if fa.exists():  # scenario ASSOLI (#26)
            sa = json.loads(fa.read_text(encoding="utf-8"))
            sa.pop("software", None)
            for k, ammessi in (("terzo_ammesso", SI), ("multi_impresa", SI), ("esito", ESITO)):
                if sa.get(k) not in ammessi:
                    sys.exit(f"{s}: {k} non valido {sa.get(k)!r}")
            for p in sa["passi"]:
                if p.get("tipo") not in TIPO or p.get("frequenza") not in FREQ or p.get("chi") not in CHI:
                    sys.exit(f"{s}: passo ASSOLI non valido {p}")
            x["scenario_assoli"] = sa
        schede.append(x)
    D = {"generato": dt.date.today().isoformat(), "ticket": 24,
         "metodo": "Schede da manuali, regole e condizioni d'uso, disciplinari e pagine pubbliche lette il "
                   f"{dt.date.today().strftime('%d/%m/%Y')}; nessuna iscrizione, nessun login, nessun modulo inviato. Ogni passo è "
                   "classificato automatizzabile (lo fa il browser), semi (una persona fa un'azione breve, il browser il resto) "
                   "o umano, con la frequenza con cui si ripete.",
         "schede": schede}
    DATI.write_text(json.dumps(D, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    return D


def conta(passi):
    c = {k: 0 for k in TIPO}
    for p in passi:
        c[p["tipo"]] += 1
    return c


def ripetuti(passi):
    """Passi non automatici che si ripetono a ogni sessione o quesito: il costo umano quotidiano."""
    return [p for p in passi if p["tipo"] != "automatizzabile" and p["frequenza"] in ("per_sessione", "per_quesito")
            and not p.get("processo") and not p.get("alternativo")]


def pastiglie(c):
    return " ".join(f'<span class="vc-esito {TIPO[k][0]}" title="{TIPO[k][1]}">{c[k]} {TIPO[k][1][:4]}.</span>' for k in TIPO if c[k])


def tabella_passi(passi):
    chi = any("chi" in p for p in passi)
    righe = "".join(
        f"<tr><td>{i}</td>{('<td>' + CHI[p['chi']] + '</td>') if chi else ''}<td>{e(p['passo'])}{' <em class=\"small\">(controllo umano del processo, D-04)</em>' if p.get('processo') else ''}{' <em class=\"small\">(facoltativo)</em>' if p.get('alternativo') else ''}</td><td><span class=\"vc-esito {TIPO[p['tipo']][0]}\">{TIPO[p['tipo']][1]}</span></td>"
        f"<td>{e(FREQ[p['frequenza']])}</td><td>{e(p.get('perche'))}</td><td>{e(p.get('come_ridurre'))}</td></tr>"
        for i, p in enumerate(passi, 1))
    return ('<div class="vc-matrice-box"><table class="vc-req"><thead><tr><th>#</th>' + ('<th>chi</th>' if chi else '') + '<th>passo</th><th>tipo</th><th>quando si ripete</th>'
            f'<th>perché</th><th>come ridurre l\'intervento umano</th></tr></thead><tbody>{righe}</tbody></table></div>')


def assoli(x):
    a = x.get("scenario_assoli")
    if not a:
        return ""
    es = ESITO[a["esito"]]
    lista = lambda L: "".join(f"<li>{e(v)}</li>" for v in L)
    campi = [("Un terzo può operare per l'impresa?", f"{SI[a['terzo_ammesso']]}. {a['terzo_spiegazione']}"), ("Procura", a["procura"]),
             ("Una persona per più imprese?", f"{SI[a['multi_impresa']]}. {a['multi_impresa_spiegazione']}"),
             ("Chi risulta mittente del quesito", a["mittente_quesito"]), ("Che cosa fa ogni impresa aderente", a["carico_impresa"])]
    fonti = "".join(f'<li><a href="{e(f["url"])}">{e(f.get("cosa") or f["url"])}</a></li>' for f in a.get("fonti", []))
    return (f'<h3 id="{slug(x["software"])}-assoli">Scenario ASSOLI: associazione con procura di più imprese · <span class="vc-esito {es[0]}">{es[1]}</span></h3>'
            f'<p>{e(a["esito_spiegazione"])}</p><dl>' + "".join(f"<dt>{e(k)}</dt><dd>{e(v)}</dd>" for k, v in campi) + '</dl>'
            f'{tabella_passi(a["passi"])}'
            + (f'<p><strong>Ostacoli</strong></p><ul>{lista(a["ostacoli"])}</ul>' if a.get("ostacoli") else "")
            + (f'<p><strong>Domande per i legali (scenario ASSOLI)</strong></p><ul>{lista(a["domande_legali"])}</ul>' if a.get("domande_legali") else "")
            + (f'<p><strong>[da verificare]</strong></p><ul class="small">{lista(a["da_verificare"])}</ul>' if a.get("da_verificare") else "")
            + (f'<p class="vc-punto-meta">Fonti dello scenario</p><ul class="small">{fonti}</ul>' if fonti else ""))


def scheda(x):
    g, t = x["requisiti_giuridici"], x["requisiti_tecnici"]
    cu = g["condizioni_uso"]
    clausola = f"«{cu['clausola']}»" if cu.get("clausola") else "nessuna clausola trovata"
    giur = [("Chi può iscriversi", g["chi_puo_iscriversi"]), ("Associazioni", g["associazioni"]), ("Chi agisce: rappresentante, procuratore, delegati", g["rappresentanza"]),
            ("Firma digitale", g["firma_digitale"]), ("SPID, CIE, CNS", g["identita_digitale"]), ("DGUE e dichiarazioni all'iscrizione", g["dgue_dichiarazioni"]),
            ("Partita IVA, CCIAA, PEC, albi", g["iscrizioni_registri"]),
            ("Condizioni d'uso e automazione", f"{cu.get('documento') or '—'}: {clausola}. {cu.get('nota') or ''}")]
    tec = [("Browser", t.get("browser")), ("Certificati e firma", t.get("certificati")), ("API", t.get("api")), ("CAPTCHA", t.get("captcha")),
           ("Secondo fattore", t.get("secondo_fattore")), ("Sessione", t.get("sessione")), ("Limiti", t.get("limiti")), ("Altro", t.get("altro"))]
    dl = lambda L: "".join(f"<dt>{e(k)}</dt><dd>{e(v)}</dd>" for k, v in L if v)
    gi = x.get("interventi_al_giorno") or {}
    lista = lambda L: "".join(f"<li>{e(v)}</li>" for v in L)
    fonti = "".join(f'<li><a href="{e(f["url"])}">{e(f.get("cosa") or f["url"])}</a></li>' for f in x["fonti"])
    a = AUTO[cu["automazione"]]
    return f"""<details class="vc-punto" id="{slug(x['software'])}"><summary><strong>{e(x['software'])}</strong> · condizioni d'uso: {a[1]} · quesito: {pastiglie(conta(x['passi_quesito']))}</summary>
<p class="vc-punto-meta">{e(x['nome_completo'])} · {num(x['base_dati']['istanze'])} istanze, {num(x['base_dati']['quota_avvisi'], 1)}% degli avvisi 2026 · <a href="software-gare.html#{slug(x['software'])}">scheda di registrazione (#23)</a></p>
<h3>Requisiti giuridici</h3><dl>{dl(giur)}</dl>
<h3>Requisiti tecnici e operativi</h3><dl>{dl(tec)}</dl>
<h3>Iscrizione, passo per passo</h3>{tabella_passi(x['passi_iscrizione'])}
<h3>Invio di un quesito, passo per passo</h3>{tabella_passi(x['passi_quesito'])}
{assoli(x)}
<h3>Come ridurre l'intervento umano</h3><p>{e(x['minimo_umano'])}</p>
<p><strong>Un giorno con 10 quesiti:</strong> {e(gi.get('con_10_quesiti'))}{(' <span class="vc-punto-meta">(' + e(gi['ipotesi']) + ')</span>') if gi.get('ipotesi') else ''}</p>
{('<h3>Domande per i legali</h3><ul>' + lista(x['domande_legali']) + '</ul>') if x.get('domande_legali') else ''}
{('<h3>[da verificare]</h3><ul class="small">' + lista(x['da_verificare']) + '</ul>') if x.get('da_verificare') else ''}
<p class="vc-punto-meta">Fonti</p><ul class="small">{fonti}</ul></details>
"""


def sezione_assoli(S):
    A = [x for x in S if x.get("scenario_assoli")]
    if not A:
        return ""
    righe = "".join(
        f"<tr><td><a href=\"#{slug(x['software'])}-assoli\">{e(x['software'])}</a></td>"
        f"<td><span class=\"vc-esito {ESITO[a['esito']][0]}\">{ESITO[a['esito']][1]}</span></td><td>{SI[a['terzo_ammesso']]}</td>"
        f"<td>{SI[a['multi_impresa']]}</td><td>{e(a['mittente_quesito'])[:160]}</td><td>{e(a['carico_impresa'])[:200]}</td></tr>"
        for x in A for a in [x["scenario_assoli"]])
    conta_es = {k: sum(1 for x in A if x["scenario_assoli"]["esito"] == k) for k in ESITO}
    return f"""<h2 id="assoli">Scenario ASSOLI: un'associazione con procura di più imprese</h2>
<p>ASSOLI, capofila delle richieste (D-11), vorrebbe entrare nelle piattaforme <strong>in nome e per conto</strong> delle imprese aderenti che le danno una procura, e inviare i quesiti per loro. ASSOLI è un soggetto giuridico terzo: un'associazione, non un operatore economico in gara. Per ogni piattaforma abbiamo cercato se un terzo può operare per l'impresa, con quale procura, se una persona può servire più imprese, chi risulta mittente e che cosa resta da fare alle imprese (ticket <a href="{REPO}/issues/26">#26</a>).</p>
<p><strong>Cosa dicono le regole comuni.</strong> Le Regole tecniche AgID sulle piattaforme di approvvigionamento digitale chiedono a ogni piattaforma «un profilo applicativo per il ruolo di legale rappresentante o suo delegato» dell'operatore economico, e permettono di creare e revocare «ulteriori profili applicativi» (requisito 3.3.1.2-6, <a href="https://www.agid.gov.it/sites/agid/files/2026-01/Regole_tecniche_PAD_vers2.pdf">AgID</a>). Un <em>delegato</em> dell'impresa è quindi previsto ovunque; se possa essere una persona di un'altra organizzazione, e con quale atto, quasi nessun manuale lo dice. Gli utenti sono sempre persone fisiche (SPID, CIE o credenziali personali): ASSOLI entrerebbe tramite una o più persone indicate nella procura, mai come «utente associazione».</p>
<p>Esito al {dt.date.today().strftime('%d/%m/%Y')}: {', '.join(f'{v} {ESITO[k][1]}' for k, v in conta_es.items() if v)}.</p>
<div class="vc-matrice-box"><table class="vc-req"><thead><tr><th>piattaforma</th><th>esito</th><th>un terzo può operare</th><th>una persona per più imprese</th><th>mittente del quesito</th><th>che cosa fa ogni impresa</th></tr></thead><tbody>{righe}</tbody></table></div>
<p><strong>Che cosa hanno in comune.</strong></p>
<ul>
<li><strong>Un delegato c'è quasi ovunque, ma interno.</strong> Le figure esistono: «Procuratore» e utenze secondarie (START), «Collaboratore» (MEPA), utenti «per conto di più aziende» (DigitalPA), utenti con «Compilazione ed invio» (PortaleAppalti), utenze «Impiegato» (Sintel), utenti aggiunti (SATER, Aflink), sotto-utenze (Jaggaer). Nessun manuale dice in chiaro che possano essere di <em>un'altra organizzazione</em>; alcuni parlano di persone «appartenenti» all'impresa (Sintel, MEPA, Banca d'Italia su Jaggaer).</li>
<li><strong>La procura non si carica quasi mai.</strong> Il controllo lo fa l'impresa quando crea o approva l'utente; il gestore non verifica i poteri (eccezione: alcune istanze Jaggaer). Gli atti sono comunque imputati all'impresa.</li>
<li><strong>Nessun profilo «solo quesiti».</strong> L'utente delegato ha in genere gli stessi poteri dell'impresa, offerte comprese. Il limite alla sola richiesta di chiarimenti deve stare nella procura e nelle regole interne di ASSOLI.</li>
<li><strong>Più imprese con un accesso solo:</strong> sì su START (cambio profilo), MEPA (scelta del profilo), DigitalPA, SATER (scelta al login) e PortaleAppalti; altrove un account per impresa. Dove la piattaforma è per ente (PortaleAppalti, DigitalPA, Traspare, Aflink, Jaggaer) il lavoro si moltiplica per imprese × enti.</li>
<li><strong>L'ente vede l'impresa, non ASSOLI.</strong> ASSOLI compare solo se lo si scrive nel testo del quesito.</li>
<li><strong>Più vicine allo scenario:</strong> START, MEPA, DigitalPA e SATER. Più lontane: TuttoGare e Traspare (un account per impresa, nessuna delega documentata) e Jaggaer (regole diverse per istanza, «Esprimi interesse» prima del quesito).</li>
</ul>
<p><strong>Domande per i legali sullo scenario</strong> (<a href="legale/processo.html#l-15">L-15</a>): procura speciale di ogni impresa ad ASSOLI o direttamente alle persone che entrano? Basta una scrittura privata con firma digitale? Si può limitare ai soli quesiti quando la piattaforma dà poteri pieni? Una persona esterna può essere «delegato» dove il manuale dice «appartenente»? Il quesito deve dire che è inviato da ASSOLI per conto dell'impresa? Chi risponde di un errore dell'utente delegato?</p>
<p class="small">Testi della tabella abbreviati: i dettagli, i passi con chi li fa e le fonti sono nella scheda di ogni piattaforma. La forma della procura (generale o speciale, a ASSOLI o a una persona, limitata ai quesiti o no) la decidono i legali (<a href="legale/processo.html#l-15">L-15</a>, <a href="{REPO}/issues/4">#4</a>).</p>
"""


def pagina(D):
    S = D["schede"]
    tot_avvisi = json.loads((ROOT / "dati" / "piattaforme" / "software.json").read_text(encoding="utf-8"))["avvisi"]
    q = lambda L: 100 * sum(x["base_dati"]["avvisi"] for x in L) / tot_avvisi
    vieta = [x for x in S if x["requisiti_giuridici"]["condizioni_uso"]["automazione"] == "vieta"]
    q_auto = [x for x in S if not ripetuti(x["passi_quesito"])]
    righe = "".join(
        f"<tr><td><a href=\"#{slug(x['software'])}\">{e(x['software'])}</a></td><td>{num(x['base_dati']['quota_avvisi'], 1)}%</td>"
        f"<td>{e(x['requisiti_giuridici']['identita_digitale'])[:140]}</td>"
        f"<td><span class=\"vc-esito {AUTO[x['requisiti_giuridici']['condizioni_uso']['automazione']][0]}\">{AUTO[x['requisiti_giuridici']['condizioni_uso']['automazione']][1]}</span></td>"
        f"<td>{pastiglie(conta(x['passi_iscrizione']))}</td><td>{pastiglie(conta(x['passi_quesito']))}</td>"
        f"<td>{len(ripetuti(x['passi_quesito']))}</td><td>{e((x.get('interventi_al_giorno') or {}).get('con_10_quesiti'))}</td></tr>" for x in S)
    data = dt.date.fromisoformat(D["generato"]).strftime("%d/%m/%Y")
    return f"""---
title: Requisiti delle piattaforme di gara
description: "Per i 10 software di gara più usati in Italia: requisiti giuridici, tecnici e operativi per iscriversi e inviare un quesito, passi classificati automatizzabile, semi-automatico o umano, e come ridurre l'intervento umano quando i quesiti sono molti al giorno; scenario ASSOLI, associazione che opera con procura per più imprese."
largo: true
last_modified_at: {D['generato']}
---
<h1>Requisiti delle piattaforme di gara</h1>
<p class="lead">Che cosa serve, giuridicamente e tecnicamente, per iscriversi alle 10 piattaforme di gara più usate e per inviare un quesito; quali passi può fare un browser automatico e quali restano a una persona. Stato al <strong>{data}</strong>, ticket <a href="{REPO}/issues/24">#24</a> (seguito di <a href="{REPO}/issues/23">#23</a>).</p>
<div class="vc-avviso"><p><strong>Solo analisi, da fonti pubbliche.</strong> Le richieste di Preferiamo Software Libero partono per PEC (D-14, D-15, <a href="processo.html#canale">Il processo</a>). Nessuna iscrizione, nessun login, nessun modulo inviato. I punti giuridici sono <strong>domande per i legali</strong> (<a href="legale/processo.html#l-15">L-15</a>), non pareri; l'uso delle piattaforme lo decide Fabio (A-09).</p></div>

<h2>In sintesi</h2>
<div class="vc-riepilogo">
 <div class="vc-tile"><b>{len(S)}</b><span>piattaforme, {num(q(S), 0)}% degli avvisi 2026</span></div>
 <div class="vc-tile"><b>{len(vieta)}</b><span>con condizioni d'uso che vietano gli accessi automatici{(' (' + e(', '.join(x['software'] for x in vieta)) + ')') if vieta else ''}</span></div>
 <div class="vc-tile"><b>{len(q_auto)}</b><span>dove, dopo l'iscrizione, la piattaforma non chiede azioni umane a ogni invio{(' (' + e(', '.join(x['software'] for x in q_auto)) + ')') if q_auto else ''}</span></div>
</div>
<p class="vc-legenda-q"><span class="vc-esito m-alto">automatizzabile</span> lo fa il browser · <span class="vc-esito m-medio">semi-automatico</span> una persona fa un'azione breve (per esempio un accesso SPID), il browser il resto · <span class="vc-esito m-basso">umano</span> lo fa una persona.</p>

<h2>Confronto</h2>
<div class="vc-matrice-box"><table class="vc-req"><thead><tr><th>piattaforma</th><th>avvisi 2026</th><th>SPID, CIE, CNS</th><th>automazione nelle condizioni d'uso</th><th>passi di iscrizione</th><th>passi del quesito</th><th>passi umani ripetuti</th><th>un giorno con 10 quesiti</th></tr></thead><tbody>{righe}</tbody></table></div>
<p class="small">«Passi umani ripetuti»: passi semi-automatici o umani <strong>chiesti dalla piattaforma</strong> che si ripetono a ogni sessione o a ogni quesito (per esempio un accesso SPID). Non contano l'approvazione dei testi, che è una scelta del processo (D-04, con il controllo umano solo nella fase iniziale, <a href="processo.html">Il processo</a>), né gli accessi alternativi facoltativi. L'iscrizione si fa una volta, o una volta per ente.</p>

{sezione_assoli(S)}
<h2>Come ridurre l'intervento umano</h2>
<ul>
<li><strong>Un accesso al giorno, poi i quesiti in lotto.</strong> Dove serve SPID o CIE, una persona entra una volta e il browser invia in fila tutti i quesiti del giorno nella stessa sessione, entro la durata della sessione.</li>
<li><strong>Utenti delegati.</strong> Dove la piattaforma permette più utenti per operatore, il legale rappresentante firma una volta e gli invii li fa un utente operativo.</li>
<li><strong>Quesiti senza firma.</strong> Dove il quesito è solo testo, non serve la firma digitale a ogni invio; dove serve, si firma il lotto in una volta sola (firma multipla).</li>
<li><strong>Iscrizioni preparate.</strong> I dati dell'anagrafica si preparano una volta e il browser li ricompila per ogni ente; alla persona restano l'accesso e le conferme.</li>
<li><strong>Una sessione per lotto.</strong> Le Regole tecniche AgID (PAD 2.0, requisito 3.3.1.1-5) dicono che l'identificazione «rimane valida fino al termine della sessione di lavoro»: la durata della sessione la decide il gestore e quasi nessuno la documenta [da verificare].</li>
<li><strong>Risposte senza account.</strong> La lettura delle risposte pubblicate si automatizza del tutto (#11).</li>
</ul>

<h2>Le schede</h2>
{''.join(scheda(x) for x in S)}

<p>Dati: <a href="{RAW}dati/piattaforme/requisiti.json">requisiti.json</a>. Programma: <a href="{REPO}/blob/main/strumenti/pagina_requisiti.py">pagina_requisiti.py</a>. Vedi anche <a href="software-gare.html">Software delle gare</a> e <a href="piattaforme.html">Piattaforme e PEC</a>.</p>
"""


def main():
    D = json.loads(DATI.read_text(encoding="utf-8")) if "--solo-pagina" in sys.argv else unisci()
    (ROOT / "docs" / "requisiti-piattaforme.md").write_text(pagina(D), encoding="utf-8")
    for x in D["schede"]:
        print(f"{x['software']:<32} cond={x['requisiti_giuridici']['condizioni_uso']['automazione']:<9} iscr={conta(x['passi_iscrizione'])} "
              f"ques={conta(x['passi_quesito'])} ripetuti={len(ripetuti(x['passi_quesito']))}")


if __name__ == "__main__":
    main()
