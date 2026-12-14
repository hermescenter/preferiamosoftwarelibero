---
title: Backtesting 2026
description: "Se Preferiamo Software Libero fosse partito il 1° gennaio 2026: quante richieste di chiarimento avrebbe mandato, a quali enti, e quali problemi di analisi avrebbe incontrato. Simulazione sui dati PVL di ANAC, nessun invio."
last_modified_at: 2026-12-14
---

# Backtesting: se fossimo partiti il 1° gennaio 2026

<p class="lead">Simulazione <strong>solo analitica</strong>, come un backtesting in finanza: il programma gira giorno per giorno sugli avvisi pubblicati dal 1/1 al 13/12/2026, con le regole di oggi. <strong>Nessuna richiesta è stata inviata.</strong></p>

Generato il 2026-12-14 da `strumenti/backtest.py` (backtest-0.1 (2026-12-14)), dati in [`dati/backtest/`]({{ site.repo }}/tree/main/dati/backtest). Ticket [#17]({{ site.repo }}/issues/17).

## In breve

- **1.518 gare di software** pubblicate nella PVL dal 1/1 al 13/12/2026 (1.728 lotti).
- Nello scenario principale avremmo mandato **1.080 richieste di chiarimento** a **544 enti**, in 236 giorni lavorativi: in media 4,6 al giorno, al massimo 16.
- Valore stimato delle gare coinvolte: **13,6 miliardi di euro** (mediana per gara 579.872 €). Il valore è quello dichiarato nell'avviso e comprende anche gli accordi quadro.
- **438 gare perse**: soprattutto perché il tempo fra pubblicazione e termine è troppo corto per scrivere, approvare e inviare prima del termine dei chiarimenti.

## Regole della simulazione

1. Ogni giorno lavorativo alle 6:00 il programma legge gli avvisi pubblicati il giorno prima (PVL scaricata fino a ieri).
2. Una richiesta per avviso, anche se ha più lotti. La data è la **prima** pubblicazione del CIG (le rettifiche lo ripubblicano).
3. Una persona approva le richieste del giorno: l'invio parte il giorno lavorativo dopo.
4. Il termine per i chiarimenti non è nella PVL. Lo stimiamo come **termine delle offerte meno 10 giorni** [da verificare: dipende dal disciplinare e dallo schema giuridico, [#4]({{ site.repo }}/issues/4)]. Se l'invio cade dopo, la gara è persa.
5. Gare di software: CPV 48 o 72 (segnale forte) oppure parole del software nell'oggetto (segnale debole).

## Richieste per mese (scenario principale)

| mese | richieste | |
|---|---:|---|
| gennaio | 70 | <span class="vc-barra" style="width:50%"></span> |
| febbraio | 103 | <span class="vc-barra" style="width:74%"></span> |
| marzo | 140 | <span class="vc-barra" style="width:100%"></span> |
| aprile | 108 | <span class="vc-barra" style="width:77%"></span> |
| maggio | 71 | <span class="vc-barra" style="width:51%"></span> |
| giugno | 90 | <span class="vc-barra" style="width:64%"></span> |
| luglio | 91 | <span class="vc-barra" style="width:65%"></span> |
| agosto | 80 | <span class="vc-barra" style="width:57%"></span> |
| settembre | 84 | <span class="vc-barra" style="width:60%"></span> |
| ottobre | 116 | <span class="vc-barra" style="width:83%"></span> |
| novembre | 81 | <span class="vc-barra" style="width:58%"></span> |
| dicembre | 46 | <span class="vc-barra" style="width:33%"></span> |

## Scenari

| scenario | richieste | enti | gare perse |
|---|---:|---:|---:|
| principale | 1.080 | 544 | 438 |
| margine 6 giorni | 1.200 | 575 | 318 |
| margine 15 giorni | 845 | 463 | 673 |
| solo CPV 48/72 | 897 | 462 | 391 |
| solo bandi (senza indagini di mercato) | 794 | 445 | 39 |

Il margine di 6 giorni è il più favorevole, quello di 15 il più prudente. Senza le indagini di mercato le richieste calano molto: un'indagine di mercato è un avviso per raccogliere manifestazioni di interesse, e può darsi che la richiesta di chiarimenti lì abbia un senso diverso [da verificare, #4].

### Perché una gara si perde (scenario principale)

| motivo | gare |
|---|---:|
| termine offerte mancante | 3 |
| date incoerenti (termine prima della pubblicazione o oltre 400 giorni) | 105 |
| finestra più corta del margine già alla pubblicazione | 249 |
| finestra troppo corta | 81 |

## A chi sarebbero andate

| tipo di ente | richieste | quota |
|---|---:|---:|
| società pubblica o partecipata | 353 | 32,7 % |
| comune o unione | 166 | 15,4 % |
| altro | 132 | 12,2 % |
| sanità | 107 | 9,9 % |
| università e ricerca | 79 | 7,3 % |
| regione o provincia | 77 | 7,1 % |
| centrale di committenza | 58 | 5,4 % |
| ordine o altro ente | 53 | 4,9 % |
| amministrazione centrale | 49 | 4,5 % |
| scuola | 6 | 0,6 % |

Il tipo di ente è ricavato dal nome con regole semplici e serve solo come ordine di grandezza.

**Enti con più richieste**

| ente | richieste |
|---|---:|
| LIGURIA DIGITALE | 45 |
| CONSIP S.P.A. | 29 |
| RAI RADIOTELEVISIONE ITALIANA S.P.A. | 21 |
| ARETI S.P.A. | 21 |
| CASSA DEPOSITI E PRESTITI SOCIETA' PER AZIONI | 16 |
| INFOCAMERE SCPA | 16 |
| ANAS - SOCIETA' PER AZIONI | 16 |
| INSIEL INFORMATICA PER IL SISTEMA DEGLI ENTI LOCALI SPA | 14 |
| S.A.C. SOCIETA' AEROPORTO CATANIA S.P.A. | 12 |
| TERNA-RETE ELETTRICA NAZIONALE SOCIETA' PER AZIONI | 9 |

**Piattaforme di gara** (dal link «documenti di gara» della PVL)

| piattaforma | richieste |
|---|---:|
| sito dell'ente o altra piattaforma | 251 |
| PortaleAppalti (Maggioli) | 202 |
| Traspare | 132 |
| Sintel / ARIA (Lombardia) | 132 |
| TuttoGare / Asmecomm | 72 |
| MEPA / Acquisti in rete (Consip) | 72 |
| DigitalPA acquistitelematici | 71 |
| Jaggaer / BravoSolution | 54 |
| Albofornitori.it | 25 |
| START (Toscana) | 24 |
| Consip | 17 |
| SATER / Intercent-ER | 15 |
| nessun link | 12 |
| Insiel / eAppalti FVG | 1 |

## Problemi di analisi incontrati

- **Finestre corte.** Fra la pubblicazione e il termine delle offerte passano 27 giorni in mediana, ma il 10 % delle gare ne ha al massimo 1. Sono quasi tutte indagini di mercato: senza di esse le gare perse per finestra corta scendono a 32.
- **Termine per i chiarimenti sconosciuto.** La PVL dà solo il termine delle offerte. Il termine per i chiarimenti sta nel disciplinare o nella pagina della piattaforma. Per le gare aperte di oggi lo leggiamo con l'arricchimento e l'LLM ([dashboard](gare/)). Per il passato si può solo stimare.
- **Segnale «software» debole.** 230 gare su 1.518 (15,2 %) entrano solo per le parole dell'oggetto. Una parte non è software: per esempio hardware con software incluso, apparecchiature mediche con software, servizi di stampa. Esempi presi a caso:
  - Fornitura di 23.250 cartucce operative, 5.000 pacchi batterie, 3.500 fondine (2.000 dx e 1.500 sx), 200 cavi esportazion
  - ATTIVITÀ DI RICERCA VOLTA ALLA PROGETTAZIONE E ALLO SVILUPPO DI ‘THEION’, UN SOFTWARE BASATO SULL’APPLICAZIONE DI MODELL
  - Laboratori professionalizzanti progetto RSO4.2.A3-B-FESRPNCA-2025-24
  - EMISSIONE CONTRATTI APPLICATIVI SOTTOSOGLIA PER PROG/EM - ADESIONE AD ACCORDO PER SERVIZI DI VERIFICA CALCOLI E CERTIFIC
  - PROCEDURA APERTA, AI SENSI DELL’ART. 71 DEL D. LGS. 36/2023, PER L’AFFIDAMENTO DEI SERVIZI DI ASSISTENZA E MANUTENZIONE 
  - PROCEDURA APERTA TELEMATICA PER L’AFFIDAMENTO DEL SERVIZIO DI WELFARE A FAVORE DEL PERSONALE DELLE AZIENDE ED ENTI DEL S
  - INTERVENTO DI MANUTENZIONE STRAORDINARIA E ADEGUAMENTO DEL SISTEMA DI MISURAZIONE DELLA RISORSA IRRIGUA ALLA DISTRIBUZIO
  - Laboratori professionalizzanti progetto RSO4.2.A3-B-FESRPNCA-2025-54
  - Avviso pubblico per la manifestazione di interesse RDO - progetto FESR: “OTHOCA Future Skills: Software, Digital & Hydro
  - Comune di Gerano Procedura aperta per il servizio di fornitura, comprensiva di trasporto, installazione, collaudo e mess
  - servizio triennale di accoglienza, accompagnamento guidato ed assistenza al pubblico presso le sedi della Fondazione
  - Procedura aperta per l’affidamento della its tirreno academy - fuscaldo - calabria - acquisto software n. 5 laboratori d
- **Rettifiche.** 213 gare hanno più avvisi per lo stesso CIG (rettifiche o proroghe). Il termine valido è quello dell'ultimo avviso, ma il primo è quello che conta per partire in tempo.
- **Gare con più lotti.** 83 gare hanno più lotti: una richiesta sola per gara.
- **Date incoerenti.** 105 gare hanno il termine prima della pubblicazione o oltre 400 giorni dopo: sono errori di compilazione dell'avviso, esclusi.
- **Link.** 13 gare senza link ai documenti e **455 (30,0 %) con un link generico**: la home della piattaforma, non la pagina della gara (i più frequenti: sintel.regione.lombardia.it 120, procurement-gruppoacea.app.jaggaer.com 33, ariaspa.it 21, trenord.it 19, acquistinretepa.it 17). Per queste la pagina della gara va cercata con altri mezzi.
- **Centrali di committenza.** 73 gare sono bandite da centrali di committenza e soggetti aggregatori, per conto di molti enti. Le loro gare riguardano molti enti insieme: sono un caso a sé, da studiare con la versione 0.3 (convenzioni e accordi quadro, [#15]({{ site.repo }}/issues/15)).
- **CPV.** La PVL dà il CPV solo come testo. Il codice si ricava dal dataset ANAC «cig»: le gare con un'etichetta non riconosciuta sono 1.
- **Pagine delle gare chiuse** (campione casuale di 60 gare con termine scaduto da più di 30 giorni): 25 si aprono ancora con i documenti (41,7 %); in 7 (11,7 %) si vedono risposte ai quesiti pubblicate. Gli altri esiti: pagina generica 11, pagina senza documenti 11, login richiesto 6, errore HTTP 4, non raggiungibile (SSLError) 1, non raggiungibile (ConnectTimeout) 1, non raggiungibile (ReadTimeout) 1. Per il seguito (#11) la pagina va salvata quando la gara è aperta.
- **Giorni di pubblicazione.** Nella PVL il sabato e la domenica non risultano avvisi pubblicati: il giro del lunedì legge quelli del venerdì.

<script type="application/ld+json">{"@context": "https://schema.org", "@type": "Dataset", "@id": "https://preferiamosoftwarelibero.it/backtest.html#dataset", "name": "Backtesting 2026 delle richieste di chiarimento nelle gare di software", "description": "Simulazione giorno per giorno, dal 2026-01-01 al 2026-12-13, delle richieste di chiarimento che Preferiamo Software Libero avrebbe inviato nelle gare di software pubblicate nella PVL di ANAC: 1080 richieste a 544 enti nello scenario principale, scenari e problemi di analisi.", "url": "https://preferiamosoftwarelibero.it/backtest.html", "inLanguage": "it", "isAccessibleForFree": true, "license": "https://creativecommons.org/licenses/by-sa/4.0/", "dateModified": "2026-12-14", "temporalCoverage": "2026-01-01/2026-12-13", "spatialCoverage": {"@type": "Place", "name": "Italia"}, "creator": {"@type": "Organization", "name": "Hermes Center", "url": "https://hermescenter.org/"}, "isBasedOn": "https://pubblicitalegale.anticorruzione.it/", "measurementTechnique": "simulazione (backtesting) con regole dichiarate", "keywords": ["backtesting", "gare d'appalto", "software", "richiesta di chiarimenti", "software libero", "pubblica amministrazione"], "distribution": [{"@type": "DataDownload", "encodingFormat": "text/csv", "contentUrl": "https://raw.githubusercontent.com/hermescenter/preferiamosoftwarelibero/main/dati/backtest/richieste.csv"}, {"@type": "DataDownload", "encodingFormat": "application/json", "contentUrl": "https://raw.githubusercontent.com/hermescenter/preferiamosoftwarelibero/main/dati/backtest/riepilogo.json"}]}</script>

## Che cosa ci dice

- Il volume è gestibile da una capofila solo con **invii in blocco e approvazione per regole** (come la campagna permanente di Accesso Civico Online), non gara per gara.
- Serve sapere **per ogni gara il termine e il canale dei chiarimenti** prima di inviare: la PVL non li dà. Se i quesiti si possono fare solo dall'area riservata della piattaforma e non via PEC, l'invio automatico con Accesso Civico Online non basta ([#8]({{ site.repo }}/issues/8)); la [dashboard](gare/) misura quante gare aperte sono in questo caso.
- Il segnale per CPV è affidabile, quello per testo va controllato dall'LLM o da una persona prima dell'invio.
