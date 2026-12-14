# Decisioni

## Prese

| n. | data | chi | decisione | perché |
|---|---|---|---|---|
| D-01 | 14/12/2026 | Fabio | Nasce **Preferiamo Software Libero**: imprese del software libero, con procura a un'associazione capofila, chiedono alle PA di poter offrire soluzioni equivalenti libere e in riuso. Repository `hermescenter/preferiamosoftwarelibero`, sito su GitHub Pages, gruppo Telegram con link pubblico e messaggio fissato, grafica su GitHub: stesso schema di Valutazione Comparativa. Sessione di lavoro `preferiamo-software-libero` (Claude Code e Moshi). | Richiesta di Fabio. |
| D-02 | 14/12/2026 | Fabio | **Versioni:** 0.1 richieste di chiarimento nelle gare aperte; 0.2 affidamenti diretti; 0.3 acquisti in convenzione. Lo schema giuridico lo definiscono i legali indicati da Fabio. | Nelle gare aperte la richiesta di chiarimenti è uno strumento già previsto, con risposta resa disponibile a tutti i concorrenti [da verificare la fonte, #4]. |
| D-03 | 14/12/2026 | Claude (regola prudenziale) | I **nomi** di associazioni, imprese e persone citati nel brief compaiono nel sito e nel repository **solo dopo una loro conferma scritta**. Il brief originale sta in `BRIEF.md`, escluso da git come in Valutazione Comparativa. | Il repository è pubblico: un nome pubblicato senza consenso impegna altri. Fabio può cambiare la regola. |
| D-04 | 14/12/2026 | Fabio | **Niente codice duplicato:** gare dall'Osservatorio, categorie da Valutazione Comparativa e EU Reuse Software Catalogue, invii PEC e analisi delle risposte da Accesso Civico Online via API. Processo automatico, con approvazione umana di ogni campagna. | Richiesta di Fabio. |
| D-05 | 14/12/2026 | Claude | Licenze come Valutazione Comparativa: codice AGPL-3.0, testi e dati CC BY-SA 4.0, kit di identità CC BY 4.0. Colori: verde `#007A52` principale, blu `#0066CC` accento. | Coerenza con gli altri progetti; il verde distingue il progetto mantenendo lo stile Bootstrap Italia. |
| D-06 | 14/12/2026 | Fabio | Dominio **preferiamosoftwarelibero.it**, registrato su Internet.bs intestato ad **Associazione Hermes** (1 anno, 5,99 €, scade il 14/12/2027, rinnovo 7,19 €). Il sito è servito da GitHub Pages sul dominio (`docs/CNAME`, DNS: 4 record A di GitHub e `www` CNAME). | Richiesta di Fabio in chat. |
| D-08 | 14/12/2026 | Fabio | **Nomi negli atti di gara: tutti pubblici.** Enti, fornitori, prodotti e persone che compaiono negli atti di gara (atti pubblici) si pubblicano nella dashboard e nei dati. D-03 resta per chi partecipa all'iniziativa (associazioni, imprese aderenti). | Decisione su A-06. |
| D-09 | 14/12/2026 | Fabio | **Telegram:** nel gruppo del progetto vanno le stesse voci che il registro dell'Osservatorio manda in @osservatoriops, una per una (controllo ogni ora, recuperate quelle già uscite), più la sintesi settimanale il lunedì; tolto il riepilogo giornaliero (ripeteva le voci). **Dashboard delle gare aggiornata ogni giorno** alle 6:10 (`strumenti/aggiorna_gare.sh`). | Richiesta di Fabio. |
| D-10 | 14/12/2026 | Fabio (richiesta), Claude (attuazione di D-04) | **Misurazione:** il cruscotto ha indicatori di risultato, misurazione ed efficienza definiti prima delle campagne. Sono scritti nel formato dei KPI dichiarativi di Accesso Civico Online (spec 20) e calcolati con il codice di ACO; ACO resta il sistema degli invii e delle risposte. Finché non ci sono invii la pagina mostra una dimostrazione con dati finti, dichiarata in testa alla pagina. Le proposte di nuovi indicatori arrivano dalla chat Telegram o da GitHub (#19). | Niente codice duplicato (D-04): un solo motore di KPI per tutte le campagne. |
| D-11 | 14/12/2026 | Fabio | **Partecipanti:** ASSOLI – Associazione per il Software Libero è l'associazione di rappresentanza che guida le campagne di richieste (capofila, riceve le procure e invia). Hermes Center e Copernicani sono sostenitori. Le altre associazioni si decideranno. Sul sito anche l'elenco delle imprese aderenti, le istruzioni di adesione e l'invito a unirsi alla comunità su Telegram. Per queste tre associazioni la pubblicazione del nome è decisa da Fabio (eccezione a D-03); per imprese e altre associazioni resta la conferma scritta. | Decisione su A-03 (#5, #20). |
| D-07 | 14/12/2026 | Fabio | Bot **@PreferiamoSoftwareLiberoBot** (creato da Fabio; token in un file 600 sul server). Rendiconto periodico nel gruppo del progetto (ogni giorno alle 8:45 il giorno prima, il lunedì anche la settimana) e voci nel registro dell'Osservatorio e in @osservatoriops. Il rendiconto **non ha un registro suo**: `strumenti/telegram.py` pubblica le sintesi che il registro dell'Osservatorio scrive per il contesto `preferiamo-software-libero`. | Richiesta di Fabio; regola «niente codice duplicato» (D-04): il registro esiste già in tre copie, una quarta non serve. |

## Aperte (per Fabio)

| n. | domanda | ticket |
|---|---|---|
| A-03 | Altre associazioni a sostegno, oltre a quelle di D-11; loghi | [#5](https://github.com/hermescenter/preferiamosoftwarelibero/issues/5) |
| A-04 | Avvio del lavoro con i legali sullo schema della richiesta e della procura | [#4](https://github.com/hermescenter/preferiamosoftwarelibero/issues/4) |
| A-05 | Criteri di adesione delle imprese: quali prove chiedere | [#6](https://github.com/hermescenter/preferiamosoftwarelibero/issues/6) |

## Da fare per Fabio

L'elenco aggiornato dei passi che richiedono l'account di Fabio (console dei motori di ricerca, BotFather, legali) è in [STATE.md](STATE.md#da-fare-per-fabio).
