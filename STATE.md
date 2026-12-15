# Stato — Preferiamo Software Libero

Aggiornato al **14/12/2026** (pomeriggio).

## Fatto

- Repository pubblico `hermescenter/preferiamosoftwarelibero`, milestone 0.1, 0.2, 0.3 e ticket #1-#15; argomenti e anteprima social impostati.
- Dominio **preferiamosoftwarelibero.it** (Associazione Hermes, Internet.bs, scade il 14/12/2027): DNS verso GitHub Pages, `docs/CNAME`, HTTPS forzato (certificato di GitHub, rinnovo automatico) (D-06, #3 chiuso).
- Bot **@PreferiamoSoftwareLiberoBot**: nome, descrizioni e foto impostati (`strumenti/telegram.py bot`); token in `~/.config/preferiamosoftwarelibero-bot/token` (600). Nel gruppo: ogni voce del registro dell'Osservatorio sul progetto (`telegram.py voci`, cron alle :40 di ogni ora; recuperate le 4 voci del 14/12) e la sintesi settimanale del lunedì 8:45 (`telegram.py rendiconto`) (D-07, D-09).
- Gruppo Telegram **Preferiamo Software Libero** (creato da Fabio, gruppo semplice `-5373778355`, in `env`): titolo, descrizione, foto, link d'invito <https://t.me/+SdcTp7CGa_FmOGY0> (nel sito) e messaggio fissato impostati dal bot (#2). Se il gruppo diventa supergruppo l'id cambia: rifare `telegram.py chats`.
- **Dashboard delle gare aperte** (#16, `docs/gare/`): `strumenti/arricchisci.py` (pagina del bando, piattaforma, chiarimenti, documenti; pagine e documenti in `lavoro/gare/`), `prompt/estrazione-gara.md` 0.1 + `strumenti/estrai_llm.py` (Claude Code headless, citazioni controllate), `strumenti/dashboard.py`. Al 14/12/2026 su 100 gare: 51 con pagina e documenti, 17 con login, 21 con link generico o senza documenti, 11 errori; termine dei chiarimenti trovato in 38 su 96 analizzate; canale: piattaforma 32, PEC 0, non indicato 64. Costo LLM 13,05 $.
- **Backtesting dal 1/1/2026** (#17, `docs/backtest.md`, `strumenti/backtest.py`): 1518 gare di software, 1080 richieste simulate a 544 enti (margine 10 giorni), problemi analitici nel rapporto.
- **Chi siamo e Aderisci** (#20, D-11): ASSOLI capofila (associazione di rappresentanza che guida le campagne), sostenitori Hermes Center e Copernicani, da `docs/_data/partecipanti.yml` (unica fonte, anche per le imprese aderenti: Continuity Srl, D-12). Regola della prevalenza: l'attività dell'impresa deve essere in prevalenza orientata al software libero (D-12). Istruzioni di adesione passo per passo, moduli GitHub `.github/ISSUE_TEMPLATE/` (impresa, associazione; etichetta `adesione`), invito al gruppo Telegram. Homepage, README, «Come funziona» e «Schema giuridico» citano ASSOLI.
- **Processo** (#21, `docs/processo.md`): flusso in 6 fasi, 13 stati, 14 esiti, 28 transizioni, 7 termini, seguiti e motivi in `docs/_data/processo.json` (unica fonte per pagina, ACO#25 e cruscotto). Diagrammi Mermaid in `docs/processo/*.mmd` → SVG statici in `docs/_includes/processo/` con `strumenti/diagrammi.py` (Mermaid 11.4.1 solo in `lavoro/vendor`, sha256 controllato; nessuna risorsa esterna nel sito). Schema di estrazione delle risposte per ACO `dati/processo/schema-estrazione-risposta.yaml` (15 campi, validato con il codice di ACO). Solo PEC e controllo umano solo nella fase di avvio (D-14). Regole da decidere: A-07. **Per i legali** (richiesta di Fabio): `docs/legale/processo.md` con 15 punti L-01…L-15 (proposta, base ipotizzata, rischi, domanda, alternative, stato del parere), collegati alle transizioni; modulo `.github/ISSUE_TEMPLATE/parere-legale.yml` (etichetta `parere`); pagina stampabile.
- **Piattaforme e PEC** (#22, `docs/piattaforme.md`, `strumenti/piattaforme.py`, `prompt/analisi-piattaforme.md` 0.1): 500 gare (100 aperte + 400 del 2026 a caso per mese, CPV 48/72), arricchite con `arricchisci.py --prima-disciplinare --ingresso … --uscita lavoro/piattaforme/…`; 171 con documenti analizzati dall'LLM (10.24 USD), 99 con regole sui quesiti. PEC esclusa o di riserva 66%, improbabile 14%, non regolata 17%, ammessa 3%. Frase ricorrente «Non viene fornita risposta alle richieste presentate con modalità diverse…» in 45 gare (modello comune? [da verificare]). Decisione D-15: PEC anche quando il disciplinare la esclude.
- **Software delle gare** (#23, `docs/software-gare.md`): base dati `strumenti/software_gare.py` → `dati/piattaforme/istanze.csv` e `software.json` (37.607 avvisi PVL 2026, 3.931 domini, impronte con prova); schede di registrazione dei top-10 da fonti pubbliche in `dati/piattaforme/registrazione.json` (nessun account), pagina con `strumenti/pagina_software.py`. Automazione del quesito fattibile su TuttoGare, Aflink, SATER; solo semi-automatica dove SPID/CIE; punto legale L-15, proposta A-09.
- **Cruscotto di misurazione** (#19, `docs/cruscotto.md`, `strumenti/misurazione.py --demo`): 21 indicatori (risultato 5, misurazione 9, efficienza 7; esiti e canali del processo #21) in `dati/misurazione/indicatori.json`, nel formato dei KPI di Accesso Civico Online e calcolati con il codice di ACO (`aco.risposte.kpi.calcola`, dal suo ambiente). Oggi **dimostrazione**: 180 richieste finte (159 inviate, enti «Ente di prova n», seme fisso) in `dati/misurazione/demo/`. Pulsanti «Suggerisci indicatori» (chat Telegram) e «Aggiungi un indicatore all'analisi» (issue GitHub con etichetta `indicatori`). Mancano i dati veri dall'istantanea di ACO (dopo #4, #8).
- **SEO e GEO** (#18): JSON-LD (WebSite, Organization, Project, WebPage con `dateModified`, BreadcrumbList, `Dataset` per gare e backtesting, `FAQPage` in «Come funziona»), sitemap con `last_modified_at`, robots.txt con motori e crawler AI, `llms.txt` + `llms-full.txt` (`strumenti/llms_full.py`), IndexNow (`strumenti/indexnow.py`, chiave in `docs/_config.yml`), meta di verifica pronti in `_config.yml` (`verifica:`). Mancano le console: vedi «Da fare per Fabio».
- Contesto `preferiamo-software-libero` nel registro dell'Osservatorio (`data/registro/contesti.json`, commit 982edab di quel repository): voci nel registro e in @osservatoriops.
- Regole (`AGENTS.md`), decisioni (`DECISIONI.md`), brief privato (`BRIEF.md`, escluso da git).
- Sito Jekyll in `docs/` su GitHub Pages: home, Come funziona, Aderisci, Cruscotto (vuoto), Roadmap, Schema giuridico, Fonti e norme, Chi siamo, Comunità, Kit di identità, `llms.txt`. Struttura, stile e controllo `strumenti/controlla_sito.py` presi da Valutazione Comparativa.
- Kit di identità (`docs/brand/genera.py`): fumetto con `</>` e bollino con la spunta, verde `#007A52`.
- Testi per Telegram: `comunicazione/telegram-messaggio-fissato.html` e `docs/brand/index.md`.
- Sessione di lavoro `preferiamo-software-libero` nel registro `~/claude-hub/projects.tsv` (finestra tmux della sessione `claude`, Claude Code con controllo remoto: si apre dall'app Claude e da Moshi).

## Da fare per Fabio

Aggiornato al 14/12/2026. Passi che richiedono il tuo account; il resto lo fa Claude.

**Motori di ricerca (#18).** Il sito è pronto: JSON-LD, sitemap con date, robots.txt, `llms.txt` e `llms-full.txt`, IndexNow attivo. Per ogni console: aggiungi il sito, scegli la verifica via **record DNS TXT**, incolla a Claude il codice. Claude aggiunge il record su Internet.bs (`domains.py dns-add preferiamosoftwarelibero.it preferiamosoftwarelibero.it TXT "<codice>"`), poi tu premi «Verifica» e invii la sitemap `https://preferiamosoftwarelibero.it/sitemap.xml`.
1. **Google Search Console** (search.google.com/search-console): proprietà **Dominio** `preferiamosoftwarelibero.it` → codice `google-site-verification=…` → sitemap.
2. **Bing Webmaster Tools** (bing.com/webmasters): «Importa da Google Search Console» (nessun codice da mettere), oppure aggiungi il sito e passa a Claude il codice del meta tag `msvalidate.01` (va in `docs/_config.yml`). IndexNow è già attivo.
3. **Yandex Webmaster** (webmaster.yandex.com): verifica DNS, codice `yandex-verification: …` → sitemap.
4. **Seznam Webmaster** (search.seznam.cz/webmaster), facoltativo: verifica con meta tag `seznam-wmt` (codice a Claude, va in `docs/_config.yml`).
5. Facoltativi: Naver Search Advisor, Baidu (poco utili per un sito in italiano).

**Telegram (#2).** Immagine della descrizione del bot da BotFather (Edit Description Picture): `docs/brand/png/telegram-bot-descrizione.png`.

**Progetto.** Legali per schema della richiesta e procura (#4, A-04); altre associazioni a sostegno (#5, A-03; capofila e sostenitori decisi, D-11); criteri di adesione (#6, A-05).

## Versioni 0.2 e 0.3 (D-13)

Si aprono solo dopo la base dati di valutazioni comparative pre-fatte pro open source (valutazionecomparativa#69) e i modelli econometrici (valutazionecomparativa#63-#65, #70). Poi: stima con incertezza del risparmio mancato negli affidamenti diretti (#14) e nelle convenzioni (#15), comunicazioni massive agli enti via ACO con ogni invio approvato da Fabio, potenziale di risparmio alle Corti dei conti regionali (valutazionecomparativa#66, #67).

## Manca (0.1)

- Immagine della descrizione del bot: solo da BotFather (`docs/brand/png/telegram-bot-descrizione.png`).
- Schema giuridico e procura (#4, legali), altre associazioni (#5), criteri di adesione (#6).
- Pipeline: gare aperte dall'Osservatorio (#7), tipo di pratica «richiesta di chiarimenti» in Accesso Civico Online (#8), categorie comuni (#9), equivalenti (#10), seguito (#11), cruscotto (#12), misurazione (#19).

## Prossimo passo

#16: dashboard aggiornata ogni giorno alle 6:10 (`strumenti/aggiorna_gare.sh`, D-09); nomi negli atti pubblici (D-08). Da fare: pagine dinamiche di MEPA e Sintel, link generici (cercare la pagina per CIG). #7: l'estratto giornaliero dei bandi PVL c'è (mxmap-it/analisi-spesa-ict#97, cron mxmap.it 5:20, commit f9a1b029). Qui `strumenti/gare.py` → `dati/gare/gare-aperte.csv` (14/12/2026: 122 lotti di software con termine aperto, 100 per CPV e 22 per testo). Mancano: controllo a mano di 20 gare, aggiornamento automatico di `dati/gare/` (cron + commit: serve l'ok di Fabio), pagina di prova, termine per i chiarimenti (#4). Collegati: ACO#25 (#8), EU Reuse#20 (#9).
