---
title: Il processo, passo per passo
description: "Come funziona una richiesta di chiarimenti di Preferiamo Software Libero dalla gara alla misura del risultato: schemi, stati, canali (PEC o piattaforma), che cosa succede se l'ente non risponde, accetta solo la piattaforma o rifiuta, termini, e come tutto questo sta in Accesso Civico Online e nel cruscotto."
largo: true
last_modified_at: 2026-12-14
faq:
  - d: "Che succede se l'ente non risponde?"
    r: "Se dopo 5 giorni lavorativi non c'è risposta e mancano almeno 4 giorni alla scadenza delle offerte, parte **un solo sollecito**, sullo stesso canale. Intanto controlliamo ogni giorno anche la pagina della gara, perché spesso la risposta è pubblicata lì e non arriva per PEC. Se alla scadenza delle offerte non c'è nulla, l'esito parziale è **silenzio** e una persona decide il seguito: chiudere, informare le imprese, chiedere l'accesso civico alla valutazione comparativa, valutare con i legali una segnalazione. Il silenzio conta negli indicatori del [cruscotto](cruscotto.html)."
  - d: "E se ci rispondono che accettano i quesiti solo dalla piattaforma (per esempio MEPA)?"
    r: "La richiesta passa allo stato **canale da cambiare**. Se un'impresa aderente è registrata sulla piattaforma e c'è ancora tempo, Accesso Civico Online prepara testo e link e l'impresa invia il quesito dal suo account, poi registra data e numero in ACO: la richiesta riprende come **inviata in piattaforma**. Se nessun aderente può farlo, o il tempo è finito, la richiesta si chiude con l'esito **canale non accessibile**: è un dato importante, perché misura quante gare escludono chi non è già registrato. Se il bando dice fin dall'inizio «solo piattaforma», saltiamo la PEC e partiamo direttamente da lì."
  - d: "E se ci dicono di no?"
    r: "Distinguiamo il **rifiuto motivato** (con il motivo: interoperabilità, migrazione, convenzione, certificazioni, valutazione comparativa già fatta, tempi) dal **rifiuto senza motivo**. In entrambi i casi decide una persona: chiudere e registrare; un secondo quesito più preciso, se c'è tempo; se l'ente cita una valutazione comparativa (art. 68 CAD), un **accesso civico** a quell'atto con Accesso Civico Online e Valutazione Comparativa; una segnalazione ad ANAC o AgID solo con il parere dei legali e l'ok di Fabio. Le iniziative legali sulla gara restano delle imprese, non della capofila."
  - d: "E se la risposta è generica, o dice che la richiesta è irricevibile?"
    r: "Una **risposta generica** (rinvio agli atti) va al seguito da decidere, come un rifiuto. **Irricevibile** vuol dire che l'ente non considera la richiesta: per esempio perché la capofila non è un operatore economico o non è registrata. Il motivo si registra e va ai legali ([#4](https://github.com/hermescenter/preferiamosoftwarelibero/issues/4)): è proprio una delle domande aperte sullo schema giuridico."
  - d: "E se rispondono dopo la scadenza delle offerte?"
    r: "La risposta non serve più ai concorrenti: l'esito diventa **risposta tardiva**. Il contenuto si legge e si registra comunque, perché dice come ragiona l'ente."
  - d: "E se rispondono ma non pubblicano la risposta per tutti?"
    r: "Fino a 3 giorni dopo la scadenza controlliamo ogni giorno la pagina della gara. Se la risposta non c'è, lo registriamo (**non pubblicata**) e una persona può chiedere la pubblicazione, per la parità fra i concorrenti [da verificare la norma, [#4](https://github.com/hermescenter/preferiamosoftwarelibero/issues/4)]."
  - d: "E se la gara viene prorogata, rettificata o revocata?"
    r: "La pipeline quotidiana se ne accorge dalla PVL e dalla pagina della gara e lo manda ad ACO come evento: con una **proroga** si ricalcolano i termini; una **rettifica** entra come documento da leggere (e può diventare l'esito «bando rettificato», anche dopo la chiusura); con una **revoca** la richiesta si chiude con l'esito «gara revocata»."
  - d: "E se la PEC non arriva?"
    r: "Con una mancata consegna proviamo un altro indirizzo (quello del bando o di IndicePA). Se non c'è, si passa alla piattaforma; se neppure quella è utilizzabile, l'esito è **non consegnabile**."
  - d: "E se il termine per i quesiti scade mentre la richiesta aspetta l'approvazione?"
    r: "La richiesta si chiude da sola con l'esito **scaduta prima dell'invio**. Il backtesting dice che succede spesso con le indagini di mercato, che hanno finestre brevi: per questo l'approvazione è per regole e in blocco, con un campione da leggere, e non gara per gara."
---
{% assign p = site.data.processo %}
<h1>Il processo, passo per passo</h1>

<div class="vc-avviso"><p><strong>Proposta {{ p.versione }} del {{ p.data | date: "%d/%m/%Y" }}.</strong> Nessuna richiesta è stata ancora inviata. Le regole segnate come proposta (sollecito, canale della piattaforma, seguiti, segnalazioni) si decidono con Fabio e con i legali ([#4](https://github.com/hermescenter/preferiamosoftwarelibero/issues/4), A-07). Ticket <a href="{{ site.repo }}/issues/21">#21</a>.</p>
<p><strong>Per i legali:</strong> ogni passaggio che produce un atto verso terzi, un termine o un rischio è un punto da giudicare ({{ p.punti_legali.size }} punti, L-01…L-{{ p.punti_legali.size }}), con la proposta, la base giuridica ipotizzata, i rischi, la domanda e le alternative: <a href="legale/processo.html">Il processo, per i legali</a>.</p></div>

<p class="lead">Una richiesta di chiarimenti nasce da una gara di software aperta e finisce con un esito misurato nel <a href="cruscotto.html">cruscotto</a>. In mezzo ci sono un controllo umano, un invio (PEC o piattaforma), l'attesa, la lettura della risposta e, se serve, una decisione sul seguito. Gli invii, le ricevute, i termini e la lettura delle risposte li fa <a href="https://accessociviconline.it/">Accesso Civico Online</a> (ACO).</p>

<nav aria-label="In questa pagina" class="vc-indice"><ul>
<li><a href="#flusso">Il flusso in sei fasi</a></li><li><a href="#stati">Gli stati di una richiesta</a></li><li><a href="#canale">PEC o piattaforma</a></li>
<li><a href="#esiti">Esiti e seguito</a></li><li><a href="#termini">Tempi e termini</a></li><li><a href="#domande-titolo">Che succede se…</a></li>
<li><a href="#aco">In Accesso Civico Online</a></li><li><a href="#estrazione">Dalla risposta al cruscotto</a></li></ul></nav>

<h2 id="flusso">Il flusso in sei fasi</h2>
<figure class="vc-diagramma">{% include processo/flusso.svg %}
<figcaption>Dalla gara alla misura. Le fasi 1 e 2 girano ogni mattina in questo progetto; la fase 3 è sempre umana; dalle fasi 4 e 5 in poi lavora Accesso Civico Online. <a href="{{ site.repo }}/blob/main/docs/processo/flusso.mmd">Sorgente</a>.</figcaption></figure>

| fase | chi | che cosa | dove |
|---|---|---|---|
| 1. Gare | questo progetto, ogni mattina | nuove gare dalla PVL di ANAC; pagina del bando, documenti, termine e canale dei quesiti letti con l'LLM e citazioni | [Gare aperte](gare/) |
| 2. Scelta | questo progetto, poi una persona | gara idonea o scartata (con motivo); categoria, equivalenti liberi o in riuso, imprese aderenti; bozza dal modello | [#9]({{ site.repo }}/issues/9), [#10]({{ site.repo }}/issues/10) |
| 3. Controllo umano | Fabio o chi delega | approvazione per regole e in blocco, con un campione da leggere | ACO |
| 4. Invio | ACO, o un'impresa aderente sulla piattaforma | PEC con ricevute, o quesito dalla piattaforma registrato a mano | [#8]({{ site.repo }}/issues/8) |
| 5. Seguito | ACO e una persona | attesa su tre fonti, sollecito, lettura con l'LLM, esito, decisione sul seguito | [#11]({{ site.repo }}/issues/11) |
| 6. Misura | questo progetto | indicatori, pubblicazione delle risposte, aggiudicazione | [Cruscotto](cruscotto.html), [#19]({{ site.repo }}/issues/19) |

<h2 id="stati">Gli stati di una richiesta</h2>
<p>Come in ACO, ogni richiesta ha uno <strong>stato</strong> (dove si trova) e, quando si chiude, un <strong>esito</strong> (com'è finita). In grigio gli stati che vivono solo in questo progetto, in giallo quelli in cui decide una persona, in verde quelli gestiti da ACO.</p>
<figure class="vc-diagramma">{% include processo/stati.svg %}
<figcaption>Macchina a stati della richiesta. Le transizioni rare (termine passato prima dell'invio, proroga, rettifica, revoca, ritiro, risposta tardiva) sono nella tabella delle transizioni. <a href="{{ site.repo }}/blob/main/docs/processo/stati.mmd">Sorgente</a>.</figcaption></figure>

<div class="vc-matrice-box"><table class="vc-req"><thead><tr><th>stato</th><th>fase</th><th>che cosa vuol dire</th><th>chi lo imposta</th><th>in ACO</th></tr></thead><tbody>
{% for s in p.stati %}<tr><td><strong>{{ s.nome }}</strong><br><code>{{ s.codice }}</code></td><td>{{ s.fase }}</td><td>{{ s.descrizione }}</td><td>{{ s.chi }}</td><td>{% if s.aco contains "nuovo" or s.aco contains "prima" %}{{ s.aco }}{% else %}<code>{{ s.aco }}</code> (uguale){% endif %}</td></tr>
{% endfor %}</tbody></table></div>

<details><summary>Tutte le transizioni ({{ p.transizioni.size }})</summary>
<div class="vc-matrice-box"><table class="vc-req"><thead><tr><th>id</th><th>evento</th><th>da</th><th>a</th><th>chi</th><th>condizione</th><th>effetti</th><th>punto legale</th></tr></thead><tbody>
{% for t in p.transizioni %}<tr><td>{{ t.id }}</td><td><code>{{ t.evento }}</code></td><td>{{ t.da }}</td><td>{{ t.a }}</td><td>{{ t.chi }}</td><td>{{ t.guardia }}</td><td>{{ t.effetti }}</td><td>{% for l in t.legale %}<a href="legale/processo.html#{{ l | downcase }}">{{ l }}</a>{% unless forloop.last %}, {% endunless %}{% endfor %}</td></tr>
{% endfor %}</tbody></table></div></details>

<h2 id="canale">PEC o piattaforma</h2>
<p>Molte gare accettano i quesiti <strong>solo dalla piattaforma di approvvigionamento</strong> (MEPA, Sintel, START e altre), dove scrive solo chi è registrato. Il 14/12/2026, su 96 gare aperte analizzate, il bando indicava la piattaforma in 32 casi, la PEC in nessuno e nulla in 64 (<a href="gare/">Gare aperte</a>). Per questo il canale si sceglie gara per gara.</p>
<figure class="vc-diagramma">{% include processo/canale.svg %}
<figcaption>Scelta del canale e cambio di canale quando l'ente risponde «solo dalla piattaforma». <a href="{{ site.repo }}/blob/main/docs/processo/canale.mmd">Sorgente</a>.</figcaption></figure>

- **PEC**: la invia ACO, a nome della capofila ([ASSOLI](https://www.softwarelibero.it/)) in nome e per conto degli aderenti, con ricevute e termini.
- **Piattaforma**: ACO prepara testo e link; il quesito lo invia un'impresa aderente registrata (o la capofila, se la piattaforma lo permette) e registra in ACO data, numero e copia. Se il quesito parte da un'impresa, il testo cita l'iniziativa e la procura. Se questo è ammesso, e come, lo dicono i legali [da verificare, [#4](https://github.com/hermescenter/preferiamosoftwarelibero/issues/4)].
- **Nessuna via**: esito «canale non accessibile». Non è un fallimento da nascondere: misura una barriera.

<h2 id="esiti">Esiti e seguito</h2>
<figure class="vc-diagramma">{% include processo/dopo-risposta.svg %}
<figcaption>Che cosa facciamo dopo ogni esito. <a href="{{ site.repo }}/blob/main/docs/processo/dopo-risposta.mmd">Sorgente</a>.</figcaption></figure>

<div class="vc-matrice-box"><table class="vc-req"><thead><tr><th>esito</th><th>valutazione</th><th>quando</th><th>poi</th><th>in ACO</th></tr></thead><tbody>
{% for e in p.esiti %}<tr><td><strong>{{ e.nome }}</strong><br><code>{{ e.codice }}</code></td><td>{{ e.valutazione }}</td><td>{{ e.descrizione }}</td><td>{{ e.dopo }}</td><td>{% if e.aco contains "nuovo" %}{{ e.aco }}{% else %}<code>{{ e.aco }}</code> (uguale){% endif %}</td></tr>
{% endfor %}</tbody></table></div>

**Seguiti possibili** (li sceglie una persona, anche più di uno):
{% for s in p.seguiti %}
- `{{ s.codice }}`: {{ s.descrizione }}{% endfor %}

**Motivi di scarto di una gara**, prima della richiesta:
{% for m in p.motivi_scarto %}
- `{{ m.codice }}`: {{ m.descrizione }}{% endfor %}

<h2 id="termini">Tempi e termini</h2>
<figure class="vc-diagramma vc-stretto">{% include processo/tempi.svg %}
<figcaption>Una gara tipica con 30 giorni per le offerte. <a href="{{ site.repo }}/blob/main/docs/processo/tempi.mmd">Sorgente</a>.</figcaption></figure>

<div class="vc-matrice-box"><table class="vc-req"><thead><tr><th>termine</th><th>regola</th><th>da dove</th></tr></thead><tbody>
{% for t in p.termini %}<tr><td><strong>{{ t.nome }}</strong><br><code>{{ t.codice }}</code></td><td>{{ t.regola }}</td><td>{{ t.fonte }}</td></tr>
{% endfor %}</tbody></table></div>

Come in ACO, «in ritardo» non è uno stato: si calcola dai termini e dalla data di oggi. Le regole sui tempi di risposta dell'ente nel codice dei contratti pubblici sono da verificare con i legali [da verificare, [#4](https://github.com/hermescenter/preferiamosoftwarelibero/issues/4)].

{% include faq.html titolo="Che succede se…" %}

<h2 id="aco">In Accesso Civico Online</h2>

ACO gestisce già campagne, approvazioni, coda, ricevute PEC, termini, solleciti e lettura delle risposte con l'LLM, con il modello a due assi stato/esito e gli eventi registrati ([spec 03](https://github.com/hermescenter/accessociviconline/blob/main/docs/spec/03-workflow-termini.md)). Per questo progetto serve un nuovo **tipo di richiesta, «chiarimenti in gara»** ([ACO#25](https://github.com/hermescenter/accessociviconline/issues/25)). Niente codice duplicato qui (D-04): questo progetto crea le richieste e manda gli eventi via API, ACO fa il resto.

| che cosa | in ACO oggi | che cosa serve (proposta) |
|---|---|---|
| stati | bozza, approvata, in_coda, inviata, consegnata, errore_invio, in_attesa_risposta, sollecitata, da_classificare, chiusa | nuovi: `da_inviare_in_piattaforma`, `inviata_in_piattaforma`, `canale_da_cambiare`, `seguito_da_decidere` |
| esiti | silenzio, non_consegnabile, ritirata (e i dinieghi dell'accesso civico) | nuovi: equivalenti_ammessi, bando_rettificato, gia_ammessi, risposta_generica, rifiuto_motivato, rifiuto_non_motivato, irricevibile, canale_non_accessibile, risposta_tardiva, gara_revocata, scaduta_prima_dell_invio |
| termini | S1 = consegna + 30 giorni, sollecito al giorno 25 | S_q, S_inv, S_soll, S_off dal bando e dalla PVL (non dalla consegna); ricalcolo con la proroga |
| invio | solo PEC | anche «invio fatto a mano» in piattaforma, con data, numero e chi ha inviato |
| risposte | casella PEC | anche pubblicazioni trovate nella pagina della gara e messaggi della piattaforma inoltrati |
| eventi da questo progetto (API) | — | `gara.prorogata`, `gara.rettificata`, `gara.revocata`, `pubblicazione.trovata`, `aggiudicazione.trovata`, `piattaforma.invio_registrato` |
| seguiti | riesame, difensore civico, segnalazione ANAC | `secondo_quesito`, `richiesta_pubblicazione`, `accesso_civico_valutazione` (nuova pratica collegata), `segnalazione`, `informare_impresa` |

Specifica completa, leggibile dalle macchine: [processo.json]({{ site.repo }}/blob/main/docs/_data/processo.json) (stati, esiti, {{ p.transizioni.size }} transizioni, termini, motivi, seguiti).

<h2 id="estrazione">Dalla risposta al cruscotto</h2>

ACO legge ogni risposta con uno **schema di estrazione** dichiarato per la campagna ([spec 20](https://github.com/hermescenter/accessociviconline/blob/main/docs/spec/20-analisi-risposte.md)): domande, campi, valori ammessi, citazione letterale obbligatoria, soglia di confidenza, revisione umana. Lo schema di questo progetto è [schema-estrazione-risposta.yaml]({{ site.repo }}/blob/main/dati/processo/schema-estrazione-risposta.yaml), già valido per ACO (`aco.schema-estrazione/1`, 15 campi):

| domanda | campi estratti | nel cruscotto |
|---|---|---|
| Q1. Si possono offrire equivalenti liberi o in riuso? | `esito_chiarimento`, `ammette_equivalenti`, `condizioni`, `bando_gia_neutro`, `rettifica_annunciata`, `prodotti_citati` | esiti, equivalenti ammessi, bandi rettificati |
| Q2. Se no, perché? Cita una valutazione comparativa? | `motivo_rifiuto`, `cita_art_68`, `cita_valutazione_comparativa`, `estremi_valutazione` | motivi dei rifiuti; base per l'accesso civico alla valutazione |
| Q3. Accetta il canale? Dove pubblica? | `canale_richiesto`, `piattaforma_indicata`, `motivo_irricevibilita`, `pubblicazione_annunciata`, `url_pubblicazione` | canale non accessibile, risposte pubblicate |

Il software, non l'LLM, decide lo stato: l'estrazione propone, una persona conferma quando la confidenza è bassa, e la transizione segue la tabella. Gli indicatori del [cruscotto](cruscotto.html) usano gli stessi codici di stati ed esiti, nel formato dei KPI di ACO ([indicatori.json]({{ site.repo }}/blob/main/dati/misurazione/indicatori.json)).
