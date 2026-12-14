# AGENTS.md — regole per chi lavora su questo repository (persone e agenti AI)

Vale per qualunque agente (Claude Code, Codex, Cursor, Copilot, Gemini…) e per le persone. `CLAUDE.md` rimanda qui: se una regola cambia, si cambia **qui** e si annota il perché in `DECISIONI.md`.

## 1. Prima di iniziare

1. Leggi `STATE.md` (punto di ripresa) e `DECISIONI.md` (decisioni prese e aperte). `BRIEF.md` (escluso da git) contiene la richiesta originale di Fabio con ipotesi non ancora pubbliche.
2. **Un ticket per ogni lavoro** (regola di Fabio del 13/12/2026): ogni funzionalità, base dati o analisi ha un ticket GitHub **aperto prima di iniziare** e **ben documentato** (che cosa, perché, piano a caselle, quando è fatto), **tenuto aggiornato** (caselle, commenti con commit e numeri) e **chiuso** alla fine con l'esito. Se il tema riprende più avanti si apre un **ticket nuovo** che rimanda al vecchio («Seguito di #n»).
3. Un altro agente può lavorare in parallelo: `git pull --rebase` prima di ogni push e committa **solo i file che hai toccato** (niente `git add -A`).

## 2. Repository e sito sempre allineati

Ogni modifica di comportamento, di stato o di decisione aggiorna, **nello stesso commit**: `STATE.md`; `DECISIONI.md` se è una decisione (data, chi, perché; una proposta resta proposta finché Fabio non decide); le pagine del sito toccate, con `docs/roadmap.md` (voci `{:.fatto}`, `{:.corso}`, `{:.da}`); `docs/llms.txt` per ogni pagina nuova.

**Niente push con il sito disallineato:** prima di ogni push `python3 strumenti/controlla_sito.py` deve dire «tutto allineato».

## 3. Niente codice duplicato

Il progetto **usa** i programmi e i dati di altri progetti, non li copia (richiesta di Fabio del 14/12/2026):

- gare, CIG ed enti: **Osservatorio nazionale sulla sovranità digitale** (`/home/ubuntu/progetti/osservatorio-nazionale-sovranita-digitale`, dati spesa ICT in `/home/mxmap.it/analisi-spesa-ict`);
- categorie di software: **Valutazione Comparativa** (`/home/valutazionecomparativa/valutazione-comparativa`) e **EU Reuse Software Catalogue** (`/home/ubuntu/progetti/eu-reuse-software-catalogue`);
- invii PEC in campagne, ricevute, termini, solleciti, analisi LLM delle risposte: **Accesso Civico Online** (`/home/ubuntu/accessociviconline`), via API.

Se serve una funzione che manca, si apre un ticket nel progetto che la deve avere e qui si scrive solo il collegamento. Gli errori nei dati si segnalano al progetto che li produce.

## 4. Fonti, lingua, nomi

- Italiano semplice, frasi brevi. Numeri e stati sempre **con la data**.
- Ogni affermazione su norme o enti ha un link a una **fonte primaria** (Normattiva, Gazzetta Ufficiale, AgID, Docs Italia, ANAC, giustizia-amministrativa.it). Se non è verificata: **[da verificare]**. Nessun parere legale: lo schema giuridico lo definiscono i legali indicati da Fabio.
- **Nomi di associazioni, imprese e persone** compaiono nel sito e nel repository **solo dopo una loro conferma scritta** (D-03).
- Neutralità: niente giudizi su prodotti o fornitori; la richiesta chiede di poter offrire equivalenti, non di escludere.

## 5. Comunicazioni verso enti e terzi

- **Nessuna richiesta a un ente, PEC, email o post** senza l'approvazione di Fabio. Ogni campagna ha la prova a secco e l'approvazione umana prima degli invii (D-04).
- Telegram: token solo in file 600 sul server, mai nel repository né stampati.
- Ogni nuovo cron, servizio o modifica al Caddy di produzione richiede l'ok esplicito di Fabio. Server condiviso: regole in `/home/ubuntu/.claude/CLAUDE.md`.

## 6. Sito

- Jekyll su GitHub Pages dalla cartella `docs/` del ramo `main`. Bootstrap Italia **in copia locale** (`docs/assets/vendor/bootstrap-italia/`, con `SHA256SUMS`), mai da CDN; nessuna risorsa da altri domini.
- Accessibilità (contrasto AA, «Vai al contenuto», intestazioni in ordine, testo alternativo, mobile) e SEO (titolo e `description` in ogni pagina, Open Graph, JSON-LD, sitemap, `robots.txt`, `llms.txt`).
- Il kit di identità si modifica solo in `docs/brand/genera.py` e si rigenera con `python3 docs/brand/genera.py`.
- **Se cambia l'indirizzo del sito o il logo**: nello stesso giro aggiornare homepage e descrizione del repository (`gh repo edit hermescenter/preferiamosoftwarelibero --homepage … --description …`), l'anteprima social (`flock -s /var/lock/chrome-condiviso.lock /home/ubuntu/bin/gh-social-preview hermescenter/preferiamosoftwarelibero docs/brand/png/anteprima-github.png`), il README, `docs/_config.yml`, `SITO` in `genera.py` e i testi Telegram (`comunicazione/`).

## 7. Commit

- Messaggi **in italiano**, piccoli e frequenti, con il riferimento al ticket (`#n`).
- Un commit contiene il codice **e** la documentazione allineata.
- I file temporanei vanno in `lavoro/` (ignorata da git), mai in `/tmp`.
