---
title: Kit di identità
description: "Logo, avatar per il canale e il bot Telegram, copertine social, colori, caratteri e testi pronti di Preferiamo Software Libero."
last_modified_at: 2026-12-14
---

# Kit di identità

Tutti i file sono liberi (CC BY 4.0) e generati da sorgenti SVG in questa cartella: si rigenerano con `python3 docs/brand/genera.py` (serve Chrome o Chromium per i PNG e ImageMagick per ridimensionare).

**Il simbolo.** Un fumetto, cioè la domanda rivolta all'ente, con il segno del codice `</>`, e un bollino blu con la spunta: la preferenza per il software libero e il riuso. Verde del software libero, blu delle pubbliche amministrazioni.

<img src="png/logotipo.png" alt="Logotipo Preferiamo Software Libero" style="max-width:100%;width:460px">

## Logo

| file | uso |
|---|---|
| <img src="logo.svg" width="48" alt=""> [logo.svg](logo.svg) · PNG [16](png/logo-16.png) [32](png/logo-32.png) [64](png/logo-64.png) [192](png/logo-192.png) [512](png/logo-512.png) [1024](png/logo-1024.png) · [favicon.ico](png/favicon.ico) | logo principale, icone, favicon |
| <img src="logo-negativo.svg" width="48" alt="" style="background:#007A52;padding:4px"> [logo-negativo.svg](logo-negativo.svg) · [PNG](png/logo-negativo.png) | su fondo blu o scuro |
| [logotipo.svg](logotipo.svg) · [PNG](png/logotipo.png) | logo + nome, intestazioni e documenti |
| [logotipo-negativo.svg](logotipo-negativo.svg) · [PNG](png/logotipo-negativo.png) | logo + nome su fondo scuro |
| [simbolo-blu.svg](simbolo-blu.svg) · [simbolo-bianco.svg](simbolo-bianco.svg) | solo il simbolo, senza riquadro |

## Profili social e Telegram

| file | dimensione | uso |
|---|---|---|
| [avatar-canale-640.png](png/avatar-canale-640.png) · [512](png/avatar-canale-512.png) | 640×640 | **foto del canale Telegram** (il ritaglio circolare non taglia il simbolo) |
| [avatar-bot-640.png](png/avatar-bot-640.png) · [512](png/avatar-bot-512.png) | 640×640 | **foto del bot Telegram** (con etichetta BOT) |
| [telegram-bot-descrizione.png](png/telegram-bot-descrizione.png) | 640×360 | immagine della descrizione del bot (BotFather → Edit Description Picture) |
| [profilo-400.png](png/profilo-400.png) · [profilo-1080.png](png/profilo-1080.png) | 400 / 1080 | foto profilo X, Mastodon, LinkedIn, Bluesky |
| [copertina-x-mastodon.png](png/copertina-x-mastodon.png) | 1500×500 | copertina X / Mastodon / Bluesky |
| [copertina-linkedin.png](png/copertina-linkedin.png) | 1584×396 | copertina pagina LinkedIn |
| [copertina-facebook.png](png/copertina-facebook.png) | 1640×624 | copertina Facebook |
| [copertina-youtube.png](png/copertina-youtube.png) | 2560×1440 | copertina YouTube |
| [anteprima-social.png](png/anteprima-social.png) | 1200×630 | anteprima dei link (Open Graph) |
| [anteprima-github.png](png/anteprima-github.png) | 1280×640 | anteprima del repository GitHub (Settings → Social preview) |

<img src="png/avatar-canale-640.png" width="120" alt="Avatar del canale" style="border-radius:50%"> <img src="png/avatar-bot-640.png" width="120" alt="Avatar del bot" style="border-radius:50%">

<img src="png/anteprima-social.png" alt="Anteprima social" style="max-width:100%;width:600px">

## Colori e caratteri

| nome | valore | uso |
|---|---|---|
| Verde software libero | `#007A52` | colore principale (contrasto AA con il bianco) |
| Verde scuro | `#005C3D` | fasce, stati attivi |
| Blu notte | `#17324D` | testi scuri, piè di pagina |
| Verde chiaro | `#E3F4EC` | sfondi di evidenza |
| Blu Italia | `#0066CC` | accento: il bollino con la spunta, etichetta BOT |

Carattere: **Titillium Web** (quello di Designers Italia, licenza SIL OFL), in copia locale nel sito. Tono: semplice, in italiano, collaborativo verso gli enti, con numeri, date e fonti.

## Testi pronti per Telegram

**Nome del gruppo:** Preferiamo Software Libero

**Descrizione del gruppo (max 255 caratteri):**
> Imprese e associazioni del software libero chiedono alle PA, gara per gara, di poter offrire soluzioni equivalenti libere e in riuso (art. 68 CAD). Aggiornamenti, richieste, risposte e dati aperti. Sito: https://preferiamosoftwarelibero.it

**Nome del bot:** Preferiamo Software Libero Bot · [@PreferiamoSoftwareLiberoBot](https://t.me/PreferiamoSoftwareLiberoBot). Nome, descrizioni e foto si impostano con `python3 strumenti/telegram.py bot`; titolo, descrizione e foto del gruppo con `telegram.py setup`. L'immagine della descrizione del bot si carica solo da BotFather (Edit Description Picture)

**Descrizione del bot (max 512 caratteri):**
> Sono il bot di Preferiamo Software Libero. Pubblico il registro delle attività del progetto: gare di software seguite, richieste di chiarimento inviate, risposte degli enti, aggiornamenti del cruscotto. Tutto il lavoro è aperto su GitHub.

**Informazioni brevi (About, max 120 caratteri):**
> Richieste alle PA per il software libero e il riuso (art. 68 CAD). Sito: https://preferiamosoftwarelibero.it
