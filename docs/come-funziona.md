---
title: Come funziona
description: "Il processo di Preferiamo Software Libero: gare aperte di software, soluzioni equivalenti libere e in riuso, richieste di chiarimento per conto delle imprese aderenti, seguito delle risposte e cruscotto pubblico."
last_modified_at: 2026-12-14
faq:
  - d: "Che cos'è Preferiamo Software Libero?"
    r: "Un'iniziativa aperta di associazioni e imprese del software libero. L'associazione capofila, ASSOLI, con la procura delle imprese aderenti, chiede alle pubbliche amministrazioni, gara per gara, se si possono offrire soluzioni funzionalmente equivalenti libere o in riuso. Nessuna richiesta è stata ancora inviata: prima serve lo schema giuridico definito dai legali."
  - d: "Che cosa dice la legge sull'acquisto di software nella PA?"
    r: "L'art. 68 del Codice dell'amministrazione digitale (d.lgs. 82/2005) chiede alla PA, prima di acquistare software, una valutazione comparativa fra riuso, software libero, software proprietario e combinazioni; il software proprietario si sceglie solo se le altre soluzioni non sono possibili, con motivazione. Testo su [Normattiva](https://www.normattiva.it/uri-res/N2Ls?urn:nir:stato:decreto.legislativo:2005-03-07;82~art68)."
  - d: "Che cos'è una richiesta di chiarimenti in una gara?"
    r: "È la domanda che un operatore economico può fare alla stazione appaltante mentre la gara è aperta, entro il termine fissato nei documenti di gara. Nelle gare aperte di oggi il termine e il canale (di solito la piattaforma telematica) sono nella [dashboard delle gare](gare/). Il fondamento normativo e il testo della richiesta li definiscono i legali [da verificare, #4]."
  - d: "Si vuole escludere qualche fornitore o prodotto?"
    r: "No. La richiesta chiede di poter offrire soluzioni equivalenti, non di escludere nessuno; se il bando indica un marchio o un prodotto, chiede se vale «o equivalente», come prevede il codice dei contratti pubblici (d.lgs. 36/2023, art. 79 e allegato II.5)."
  - d: "Quante richieste partirebbero?"
    r: "Secondo il [backtesting](backtest.html) sui dati della Pubblicità a valore legale di ANAC, dal 1° gennaio al 13 dicembre 2026 ci sono state 1.518 gare di software: con le regole di oggi sarebbero partite circa 1.080 richieste a 544 enti, con un termine dei chiarimenti stimato a 10 giorni dalla scadenza delle offerte."
  - d: "Chi può aderire?"
    r: "Le imprese la cui attività è in prevalenza orientata al software libero, in modo verificabile, e le associazioni che sostengono l'iniziativa. I criteri di adesione sono in discussione ([#6](https://github.com/hermescenter/preferiamosoftwarelibero/issues/6)); intanto si può scrivere dalla pagina [Aderisci](aderisci.html) o nel gruppo Telegram."
  - d: "Da dove vengono i dati e con che licenza?"
    r: "Le gare vengono dalla Pubblicità a valore legale di ANAC tramite l'[Osservatorio nazionale sulla sovranità digitale](https://osservatorio.mxmap.it/); pagine e documenti di gara dalle piattaforme delle stazioni appaltanti. Codice AGPL-3.0, testi e dati del progetto CC BY-SA 4.0, tutto su [GitHub](https://github.com/hermescenter/preferiamosoftwarelibero)."
---

# Come funziona

Stato al **14/12/2026**: progetto in avvio. **Nessuna richiesta è stata inviata.** Le prime partiranno solo dopo l'approvazione dello [schema giuridico](legale/) e della prima campagna.

## Il processo della versione 0.1

1. **Gare aperte di software.** Ogni giorno prendiamo dai dati dell'[Osservatorio nazionale sulla sovranità digitale](https://osservatorio.mxmap.it/) le procedure di gara pubblicate per acquistare software, con il termine per le offerte non ancora scaduto: CIG, ente, oggetto, importo, scadenza, link ai documenti di gara ([#7]({{ site.repo }}/issues/7)). La fonte è la Pubblicità a valore legale di ANAC; al 14/12/2026 i lotti di software con il termine aperto sono 122 ([dati]({{ site.repo }}/tree/main/dati/gare)).
2. **Categoria e soluzioni equivalenti.** Assegniamo una categoria di software con la stessa tassonomia di [Valutazione Comparativa](https://valutazionecomparativa.it/) e dell'[EU Reuse Software Catalogue](https://hermescenter.github.io/eu-reuse-software-catalogue/) ([#9]({{ site.repo }}/issues/9)). Cerchiamo le soluzioni libere o in riuso della stessa categoria e le imprese aderenti che le offrono ([#10]({{ site.repo }}/issues/10)).
3. **Approvazione.** Nella fase di avvio una persona controlla le richieste in blocco, leggendone un campione: gara, categoria, soluzioni proposte. Se una richiesta non ha senso (per esempio il bando chiede già funzioni e non un prodotto e ammette soluzioni libere), non si invia. A regime l'approvazione è automatica per le regole della campagna già approvate (D-14).
4. **Richiesta di chiarimenti.** L'associazione capofila, [ASSOLI](https://www.softwarelibero.it/), con la procura delle imprese aderenti, invia all'ente una richiesta di chiarimenti nei termini e nei modi previsti dalla gara: chiede se sono ammesse offerte di soluzioni funzionalmente equivalenti libere o in riuso e, se il bando indica un marchio o un prodotto, se vale «o equivalente». Il testo lo definiscono i legali ([#4]({{ site.repo }}/issues/4)).
5. **Invio e ricevute.** Le richieste partono solo per PEC, con [Accesso Civico Online](https://accessociviconline.it/), che gestisce già campagne, ricevute, termini e solleciti. Le piattaforme di approvvigionamento non si usano (D-14); quanto spesso la PEC basta lo misura l'analisi dei disciplinari ([#22]({{ site.repo }}/issues/22)).
6. **Seguito.** Controlliamo la risposta, la sua pubblicazione nella pagina della gara (le risposte ai chiarimenti servono a tutti i partecipanti) e l'esito della gara. Le risposte si leggono con un LLM e si controllano a campione ([#11]({{ site.repo }}/issues/11)).
7. **Cruscotto pubblico.** Ogni richiesta e il suo stato sono nel [cruscotto](cruscotto.html), con i dati scaricabili ([#12]({{ site.repo }}/issues/12)), insieme agli indicatori di risultato, misurazione ed efficienza ([#19]({{ site.repo }}/issues/19); oggi in dimostrazione con dati finti).

## Regole

- **Una richiesta per gara**, breve, chiara, in tono collaborativo. Nessuna richiesta a gara chiusa.
- **Solo fatti verificabili**: nessuna affermazione su prodotti o enti che non abbia una fonte.
- **Approvazione umana** di ogni campagna prima degli invii.
- **Trasparenza**: richieste, risposte ed esiti sono pubblici; i dati personali no.
- **Neutralità**: la richiesta chiede di poter offrire soluzioni equivalenti, non di escludere nessuno.

{% include faq.html %}

Il processo completo, con gli schemi, gli stati, l'invio per PEC, il controllo umano nella fase di avvio e che cosa succede se l'ente non risponde, accetta solo la piattaforma o rifiuta, è in **[Il processo, passo per passo](processo.html)** ([#21]({{ site.repo }}/issues/21)).

## Versioni successive

Le versioni 0.2 e 0.3 partono **solo dopo** due lavori di [Valutazione Comparativa](https://valutazionecomparativa.it/) (decisione D-13 del 14/12/2026):

1. la **base dati completa di valutazioni comparative pre-fatte**, pro open source, per le soluzioni più usate che hanno alternative libere ([VC#69](https://github.com/hermescenter/valutazionecomparativa/issues/69));
2. i **modelli econometrici** per stimare, con un'incertezza dichiarata, il risparmio che una soluzione open source avrebbe dato ([VC#63](https://github.com/hermescenter/valutazionecomparativa/issues/63), [VC#64](https://github.com/hermescenter/valutazionecomparativa/issues/64), [VC#65](https://github.com/hermescenter/valutazionecomparativa/issues/65), [VC#70](https://github.com/hermescenter/valutazionecomparativa/issues/70)).

Allora, per gli acquisti di cui sappiamo che cosa è stato comprato:

- **0.2 · Affidamenti diretti** ([#14]({{ site.repo }}/issues/14)) e **0.3 · Convenzioni e accordi quadro** ([#15]({{ site.repo }}/issues/15)): si misura con incertezza il **risparmio mancato** e si mandano **comunicazioni massive** agli enti per rappresentarlo, via Accesso Civico Online, con ogni invio approvato da Fabio. Non c'è una gara aperta, quindi non è una richiesta di chiarimenti: forma e base giuridica si definiscono con i legali.
- Il **potenziale di risparmio di tutti gli acquisti** si rappresenta alle **Corti dei conti regionali**, con Valutazione Comparativa ([VC#66](https://github.com/hermescenter/valutazionecomparativa/issues/66), [VC#67](https://github.com/hermescenter/valutazionecomparativa/issues/67)).

## Componenti e riuso del codice

Non duplichiamo codice: ogni pezzo vive nel progetto che lo sa fare meglio, e qui c'è solo il collegamento.

| che cosa | da dove | come |
|---|---|---|
| gare aperte, CIG, enti, importi | Osservatorio nazionale sulla sovranità digitale (spesa ICT, ANAC) | lettura dei suoi dati aperti |
| categorie di software | Valutazione Comparativa, EU Reuse Software Catalogue | una tavola di corrispondenza comune |
| soluzioni libere e in riuso | catalogo Developers Italia, EU Reuse Software Catalogue | lettura dei cataloghi |
| invio PEC, ricevute, termini, solleciti, analisi LLM delle risposte | Accesso Civico Online | campagna creata via API, con un nuovo tipo di pratica «richiesta di chiarimenti» |
| registro delle attività e Telegram | registro dell'Osservatorio | contesto `preferiamo-software-libero` ([#13]({{ site.repo }}/issues/13)) |
