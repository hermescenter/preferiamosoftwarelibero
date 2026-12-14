---
title: Come funziona
description: "Il processo di Preferiamo Software Libero: gare aperte di software, soluzioni equivalenti libere e in riuso, richieste di chiarimento per conto delle imprese aderenti, seguito delle risposte e cruscotto pubblico."
---

# Come funziona

Stato al **14/12/2026**: progetto in avvio. **Nessuna richiesta è stata inviata.** Le prime partiranno solo dopo l'approvazione dello [schema giuridico](legale/) e della prima campagna.

## Il processo della versione 0.1

1. **Gare aperte di software.** Ogni giorno prendiamo dai dati dell'[Osservatorio nazionale sulla sovranità digitale](https://osservatorio.mxmap.it/) le procedure di gara pubblicate per acquistare software, con il termine per le offerte non ancora scaduto: CIG, ente, oggetto, importo, scadenza, link ai documenti di gara ([#7]({{ site.repo }}/issues/7)). La fonte è la Pubblicità a valore legale di ANAC; al 14/12/2026 i lotti di software con il termine aperto sono 122 ([dati]({{ site.repo }}/tree/main/dati/gare)).
2. **Categoria e soluzioni equivalenti.** Assegniamo una categoria di software con la stessa tassonomia di [Valutazione Comparativa](https://valutazionecomparativa.it/) e dell'[EU Reuse Software Catalogue](https://hermescenter.github.io/eu-reuse-software-catalogue/) ([#9]({{ site.repo }}/issues/9)). Cerchiamo le soluzioni libere o in riuso della stessa categoria e le imprese aderenti che le offrono ([#10]({{ site.repo }}/issues/10)).
3. **Controllo umano.** Una persona controlla la gara, la categoria e le soluzioni proposte. Se la richiesta non ha senso (per esempio il bando chiede già funzioni e non un prodotto e ammette soluzioni libere), non si invia.
4. **Richiesta di chiarimenti.** L'associazione capofila, con la procura delle imprese aderenti, invia all'ente una richiesta di chiarimenti nei termini e nei modi previsti dalla gara: chiede se sono ammesse offerte di soluzioni funzionalmente equivalenti libere o in riuso e, se il bando indica un marchio o un prodotto, se vale «o equivalente». Il testo lo definiscono i legali ([#4]({{ site.repo }}/issues/4)).
5. **Invio e ricevute.** Gli invii via PEC passano da [Accesso Civico Online](https://accessociviconline.it/), che gestisce già campagne, ricevute, termini e solleciti. Se la gara accetta i chiarimenti solo sulla piattaforma telematica, si usa la piattaforma ([#8]({{ site.repo }}/issues/8)).
6. **Seguito.** Controlliamo la risposta, la sua pubblicazione nella pagina della gara (le risposte ai chiarimenti servono a tutti i partecipanti) e l'esito della gara. Le risposte si leggono con un LLM e si controllano a campione ([#11]({{ site.repo }}/issues/11)).
7. **Cruscotto pubblico.** Ogni richiesta e il suo stato sono nel [cruscotto](cruscotto.html), con i dati scaricabili ([#12]({{ site.repo }}/issues/12)).

## Regole

- **Una richiesta per gara**, breve, chiara, in tono collaborativo. Nessuna richiesta a gara chiusa.
- **Solo fatti verificabili**: nessuna affermazione su prodotti o enti che non abbia una fonte.
- **Approvazione umana** di ogni campagna prima degli invii.
- **Trasparenza**: richieste, risposte ed esiti sono pubblici; i dati personali no.
- **Neutralità**: la richiesta chiede di poter offrire soluzioni equivalenti, non di escludere nessuno.

## Versioni successive

- **0.2 · Affidamenti diretti** ([#14]({{ site.repo }}/issues/14)): non c'è una gara e quindi non c'è una richiesta di chiarimenti. Da studiare con i legali: per esempio segnalazioni a partire dalla programmazione degli acquisti, o la richiesta della valutazione comparativa con Valutazione Comparativa e Accesso Civico Online.
- **0.3 · Convenzioni e accordi quadro** ([#15]({{ site.repo }}/issues/15)): da studiare con i legali.

## Componenti e riuso del codice

Non duplichiamo codice: ogni pezzo vive nel progetto che lo sa fare meglio, e qui c'è solo il collegamento.

| che cosa | da dove | come |
|---|---|---|
| gare aperte, CIG, enti, importi | Osservatorio nazionale sulla sovranità digitale (spesa ICT, ANAC) | lettura dei suoi dati aperti |
| categorie di software | Valutazione Comparativa, EU Reuse Software Catalogue | una tavola di corrispondenza comune |
| soluzioni libere e in riuso | catalogo Developers Italia, EU Reuse Software Catalogue | lettura dei cataloghi |
| invio PEC, ricevute, termini, solleciti, analisi LLM delle risposte | Accesso Civico Online | campagna creata via API, con un nuovo tipo di pratica «richiesta di chiarimenti» |
| registro delle attività e Telegram | registro dell'Osservatorio | contesto `preferiamo-software-libero` ([#13]({{ site.repo }}/issues/13)) |
