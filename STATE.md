# Stato — Preferiamo Software Libero

Aggiornato al **14/12/2026** (pomeriggio).

## Fatto

- Repository pubblico `hermescenter/preferiamosoftwarelibero`, milestone 0.1, 0.2, 0.3 e ticket #1-#15; argomenti e anteprima social impostati.
- Dominio **preferiamosoftwarelibero.it** (Associazione Hermes, Internet.bs, scade il 14/12/2027): DNS verso GitHub Pages, `docs/CNAME` (D-06, #3).
- Bot **@PreferiamoSoftwareLiberoBot**: nome, descrizioni e foto impostati (`strumenti/telegram.py bot`); token in `~/.config/preferiamosoftwarelibero-bot/token` (600). Rendiconto quotidiano e settimanale con il cron delle 8:45 (`telegram.py rendiconto`), che pubblica le sintesi del registro dell'Osservatorio (D-07).
- Contesto `preferiamo-software-libero` nel registro dell'Osservatorio (`data/registro/contesti.json`, commit 982edab di quel repository): voci nel registro e in @osservatoriops.
- Regole (`AGENTS.md`), decisioni (`DECISIONI.md`), brief privato (`BRIEF.md`, escluso da git).
- Sito Jekyll in `docs/` su GitHub Pages: home, Come funziona, Aderisci, Cruscotto (vuoto), Roadmap, Schema giuridico, Fonti e norme, Chi siamo, Comunità, Kit di identità, `llms.txt`. Struttura, stile e controllo `strumenti/controlla_sito.py` presi da Valutazione Comparativa.
- Kit di identità (`docs/brand/genera.py`): fumetto con `</>` e bollino con la spunta, verde `#007A52`.
- Testi per Telegram: `comunicazione/telegram-messaggio-fissato.html` e `docs/brand/index.md`.
- Sessione di lavoro `preferiamo-software-libero` nel registro `~/claude-hub/projects.tsv` (finestra tmux della sessione `claude`, Claude Code con controllo remoto: si apre dall'app Claude e da Moshi).

## Manca (0.1)

- Gruppo o canale Telegram (#2, Fabio): crearlo, aggiungere il bot come amministratore e scrivere un messaggio; poi `telegram.py chats` → `CHAT_ID=` in `~/.config/preferiamosoftwarelibero-bot/env`, `telegram.py setup` (titolo, descrizione, foto, link d'invito → `telegram:` in `docs/_config.yml`) e `telegram.py pin`.
- Immagine della descrizione del bot: solo da BotFather (`docs/brand/png/telegram-bot-descrizione.png`).
- Schema giuridico e procura (#4, legali), capofila e associazioni (#5), criteri di adesione (#6).
- Pipeline: gare aperte dall'Osservatorio (#7), tipo di pratica «richiesta di chiarimenti» in Accesso Civico Online (#8), categorie comuni (#9), equivalenti (#10), seguito (#11), cruscotto (#12).

## Prossimo passo

#7: in attesa di mxmap-it/analisi-spesa-ict#97 (estratto giornaliero dei bandi di software dalla PVL, con scadenza e link; serve l'ok di Fabio per il cron di quel progetto). Collegati: ACO#25 (#8), EU Reuse#20 (#9). Poi qui: lettura dell'estratto, termine utile per i chiarimenti, `dati/gare/`.
