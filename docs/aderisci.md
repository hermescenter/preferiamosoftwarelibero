---
title: Aderisci
description: "Come aderire a Preferiamo Software Libero: istruzioni passo per passo per le imprese del software libero (procura ad ASSOLI) e per le associazioni che vogliono sostenere l'iniziativa. Comunità aperta su Telegram."
last_modified_at: 2026-12-21
---
{% assign p = site.data.partecipanti %}{% for a in p.associazioni %}{% if a.ruolo == "capofila" %}{% assign capofila = a %}{% endif %}{% endfor %}
# Aderisci

Stato al **{{ p.aggiornato | date: "%d/%m/%Y" }}**: raccogliamo le manifestazioni di interesse. Le adesioni delle imprese diventano operative quando lo [schema giuridico](legale/) e il modello di procura sono pronti ([#4]({{ site.repo }}/issues/4)).

## Come aderire: entra nella chat e scrivi un messaggio {#chat}

Non serve nessun account tranne Telegram o Matrix, a tua scelta: sono la stessa comunità. **Entra nella chat di comunità**, presentati con un messaggio e fai lì le tue domande: ti rispondiamo noi e chi già partecipa. È anche il posto dove **candidare la tua adesione** e dire come vuoi contribuire.

<p><a class="btn btn-primary" href="{{ site.telegram }}">Entra nel gruppo Telegram</a> <a class="btn btn-primary" href="{{ site.matrix }}">Entra nella stanza Matrix</a></p>

**Se sei un'azienda** che vuole essere firmataria delle iniziative rivolte alla pubblica amministrazione, copia e completa:

> Ciao, sono [nome e ruolo] di [ragione sociale], [sito]. Vorrei candidare l'azienda come firmataria. La nostra attività è in prevalenza sul software libero: [che cosa fate]. Soluzioni libere che offriamo: [nome e link al codice]. Categorie di software: [per esempio posta e collaborazione]. Acconsento a pubblicare nome e sito dell'azienda. Ho una domanda: [la tua domanda].

**Se sei un'associazione** che vuole sostenere l'iniziativa ed esserne visibile, copia e completa:

> Ciao, sono [nome e ruolo] di [nome dell'associazione], [sito]. Vorremmo sostenere l'iniziativa ed essere visibili come sostenitori. Possiamo contribuire così: [diffondere la notizia ai soci, portare competenze, partecipare agli incontri…]. Acconsentiamo a pubblicare nome e sito dell'associazione. Ho una domanda: [la tua domanda].

Nel messaggio **non scrivere dati riservati**: la chat è visibile a chi partecipa. Se preferisci GitHub, puoi usare anche i moduli del progetto: <a href="{{ site.repo }}/issues/new?template=adesione-impresa.yml">impresa</a> e <a href="{{ site.repo }}/issues/new?template=sostegno-associazione.yml">associazione</a>.

## Imprese del software libero {#imprese}

Può aderire ogni operatore economico la cui attività è **in prevalenza orientata al software libero**: sviluppo, personalizzazione, supporto, formazione, servizi gestiti su software libero.

> **Regola della prevalenza.** Non basta usare o rivendere anche software libero: la parte **prevalente** di ciò che l'impresa fa (offerta, fatturato, progetti) deve riguardare il software libero. È il requisito di base per aderire (decisione D-12 del 14/12/2026).

Lo verifichiamo con criteri pubblici, in preparazione ([#6]({{ site.repo }}/issues/6)), per esempio:

- codice pubblicato con una licenza libera riconosciuta (OSI o FSF);
- soluzioni presenti nel [catalogo di Developers Italia](https://developers.italia.it/it/software) o in cataloghi europei di riuso;
- quota **prevalente** dell'attività (offerta, fatturato o progetti) legata al software libero, dichiarata e verificabile.

Partiamo dalle imprese che hanno partecipato agli Stati generali dell'open source di Bolzano e al progetto Fork the Future, ma **l'iniziativa è aperta a tutte** quelle che rispettano i criteri.

### Come si aderisce, passo per passo

1. **Manifesta interesse** con un [messaggio nella chat](#chat) (o il [modulo su GitHub]({{ site.repo }}/issues/new?template=adesione-impresa.yml)): nome dell'impresa, sito, categorie di software, soluzioni libere che offri e link al codice. Se non usi GitHub, scrivi nel [gruppo Telegram]({{ site.telegram }}) e ti aiutiamo noi.
2. **Verifica.** Controlliamo i criteri e lo scriviamo nel ticket, in modo pubblico.
3. **Categorie e soluzioni.** Le tue categorie di software servono ad abbinarti alle gare aperte ([Gare aperte](gare/)); usiamo la tassonomia comune a Valutazione Comparativa ed EU Reuse Software Catalogue ([#9]({{ site.repo }}/issues/9)).
4. **Procura.** Firmi una procura a **[{{ capofila.nome }}]({{ capofila.sito }})**, che invia le richieste di chiarimento in tuo nome e per tuo conto. Il modello arriva con lo schema giuridico ([#4]({{ site.repo }}/issues/4)).
5. **Elenco pubblico.** Con la tua conferma scritta compari tra le [imprese aderenti](chi-siamo.html#imprese-aderenti).

Puoi ritirare l'adesione in ogni momento con un messaggio o un commento al tuo ticket.

## Associazioni {#associazioni}

Associazioni, comunità del software libero, ordini professionali e università possono **sostenere** l'iniziativa, come già fanno {% for a in p.associazioni %}{% if a.ruolo == "sostenitore" %}[{{ a.breve }}]({{ a.sito }}){% unless forloop.last %} e {% endunless %}{% endif %}{% endfor %}. Scrivi un [messaggio nella chat](#chat), usa il [modulo per le associazioni]({{ site.repo }}/issues/new?template=sostegno-associazione.yml) o scrivi nel [gruppo Telegram]({{ site.telegram }}). Pubblichiamo nome e logo dopo la vostra conferma scritta.

## Tutti gli altri: la comunità {#comunita}

Non serve essere un'impresa o un'associazione. Nel **[gruppo Telegram]({{ site.telegram }})** o nella **[stanza Matrix]({{ site.matrix }})** chiunque può seguire le gare, proporre indicatori per il [cruscotto](cruscotto.html), segnalare errori e dare una mano. Chi lavora in una pubblica amministrazione è benvenuto.

## Segnala una gara

Hai visto una gara di software che non considera soluzioni libere o in riuso? [Segnalala]({{ site.repo }}/issues/new?title=Gara:%20) con il CIG e il link ai documenti.
