---
title: Aderisci
description: "Come aderire a Preferiamo Software Libero: istruzioni passo per passo per le imprese del software libero (procura ad ASSOLI) e per le associazioni che vogliono sostenere l'iniziativa. Comunità aperta su Telegram."
last_modified_at: 2026-12-21
---
{% assign p = site.data.partecipanti %}{% for a in p.associazioni %}{% if a.ruolo == "capofila" %}{% assign capofila = a %}{% endif %}{% endfor %}
# Aderisci

Stato al **{{ p.aggiornato | date: "%d/%m/%Y" }}**: raccogliamo le manifestazioni di interesse. Le adesioni delle imprese diventano operative quando lo [schema giuridico](legale/) e il modello di procura sono pronti ([#4]({{ site.repo }}/issues/4)).

{% if site.adesioni_url != "" %}
## Compila il modulo {#modulo}

Basta il modulo qui sotto: **non serve un account GitHub**. Aprirà per te il ticket pubblico e avviserà il gruppo Telegram.

<form id="adesione" class="vc-modulo" novalidate data-endpoint="{{ site.adesioni_url }}">
<fieldset><legend>Come vuoi partecipare?</legend>
<div class="form-check"><input id="t-associazione" type="radio" name="tipo" value="associazione" required><label for="t-associazione">Sono un'<strong>associazione</strong> e voglio sostenere l'iniziativa ed esserne visibile</label></div>
<div class="form-check"><input id="t-impresa" type="radio" name="tipo" value="impresa" required><label for="t-impresa">Sono un'<strong>azienda</strong> e voglio essere firmataria delle iniziative rivolte alla pubblica amministrazione</label></div>
</fieldset>
<div class="mb-3"><label for="f-nome">Nome dell'associazione o ragione sociale dell'azienda</label><input id="f-nome" name="nome" class="form-control" maxlength="160" required autocomplete="organization"></div>
<div class="mb-3"><label for="f-sito">Sito web</label><input id="f-sito" name="sito" type="url" class="form-control" maxlength="200" required placeholder="https://" autocomplete="url"></div>
<div class="mb-3" data-per="impresa" hidden><label for="f-attivita">Che cosa fate con il software libero <span class="vc-aiuto">Sviluppo, supporto, servizi gestiti, formazione… e perché la parte prevalente dell'attività riguarda il software libero.</span></label><textarea id="f-attivita" name="attivita" class="form-control" rows="3" maxlength="1500"></textarea></div>
<div class="mb-3" data-per="impresa" hidden><label for="f-soluzioni">Soluzioni libere che offrite <span class="vc-aiuto">Nome e link al codice.</span></label><textarea id="f-soluzioni" name="soluzioni" class="form-control" rows="2" maxlength="1500"></textarea></div>
<div class="mb-3" data-per="impresa" hidden><label for="f-categorie">Categorie di software <span class="vc-aiuto">Per esempio gestione documentale e protocollo, contabilità ed ERP, sito web e CMS, posta e collaborazione.</span></label><input id="f-categorie" name="categorie" class="form-control" maxlength="600"></div>
<div class="form-check mb-3" data-per="impresa" hidden><input id="f-prevalenza" type="checkbox" name="prevalenza"><label for="f-prevalenza">L'attività dell'azienda è in prevalenza orientata al software libero, in modo verificabile.</label></div>
<div class="mb-3" data-per="associazione" hidden><label for="f-come">Come volete sostenere l'iniziativa <span class="vc-aiuto">Per esempio diffondere la notizia ai soci, portare competenze, partecipare agli incontri.</span></label><textarea id="f-come" name="come" class="form-control" rows="3" maxlength="1500"></textarea></div>
<div class="mb-3"><label for="f-persona">Il tuo nome <span class="vc-aiuto">Facoltativo. Non lo pubblichiamo.</span></label><input id="f-persona" name="persona" class="form-control" maxlength="120" autocomplete="name"></div>
<div class="mb-3"><label for="f-email">La tua email <span class="vc-aiuto">Serve solo a noi per risponderti. Non la pubblichiamo e non finisce nel ticket.</span></label><input id="f-email" name="email" type="email" class="form-control" maxlength="160" required autocomplete="email"></div>
<div class="mb-3"><label for="f-messaggio">Vuoi aggiungere qualcosa? <span class="vc-aiuto">Facoltativo.</span></label><textarea id="f-messaggio" name="messaggio" class="form-control" rows="2" maxlength="1500"></textarea></div>
<div class="form-check mb-3"><input id="f-consenso" type="checkbox" name="consenso" required><label for="f-consenso">Acconsento a pubblicare il <strong>nome</strong> e il <strong>sito</strong> dell'organizzazione in un ticket pubblico su GitHub e nel gruppo Telegram. L'email e il mio nome non si pubblicano. Conserviamo l'email in un file riservato per risponderti; puoi chiederne la cancellazione scrivendo nel gruppo.</label></div>
<div class="vc-trappola" aria-hidden="true"><label>Non compilare questo campo<input name="sito_web_2" tabindex="-1" autocomplete="off"></label></div>
<input type="hidden" name="aperto" value="">
<button type="submit" class="btn btn-primary">Invia</button>
<p id="adesione-esito" role="status" aria-live="polite" tabindex="-1"></p>
<noscript><p>Il modulo ha bisogno di JavaScript. Altrimenti scrivi nel <a href="{{ site.telegram }}">gruppo Telegram</a> o apri un ticket su <a href="{{ site.repo }}/issues/new/choose">GitHub</a>.</p></noscript>
</form>
<script src="{{ '/assets/adesione.js' | relative_url }}" defer></script>

Preferisci GitHub? Puoi usare anche i moduli del progetto: <a href="{{ site.repo }}/issues/new?template=adesione-impresa.yml">impresa</a> e <a href="{{ site.repo }}/issues/new?template=sostegno-associazione.yml">associazione</a>.
{% else %}
<p><a class="btn btn-primary" href="{{ site.repo }}/issues/new?template=adesione-impresa.yml">Aderisci come impresa</a> <a class="btn btn-outline-primary" href="{{ site.repo }}/issues/new?template=sostegno-associazione.yml">Sostieni come associazione</a> <a class="btn btn-outline-primary" href="{{ site.telegram }}">Entra nel gruppo Telegram</a></p>
{% endif %}

<div class="vc-chat" markdown="1">

**Entra nella chat di comunità.** Ti invitiamo caldamente: è il posto dove contribuire, parlare con chi già partecipa e dire a voce che cosa vuoi fare. Qualunque strada scegli, ci vediamo lì: <a class="btn btn-primary" href="{{ site.telegram }}">Entra nel gruppo Telegram</a>

</div>

## Imprese del software libero {#imprese}

Può aderire ogni operatore economico la cui attività è **in prevalenza orientata al software libero**: sviluppo, personalizzazione, supporto, formazione, servizi gestiti su software libero.

> **Regola della prevalenza.** Non basta usare o rivendere anche software libero: la parte **prevalente** di ciò che l'impresa fa (offerta, fatturato, progetti) deve riguardare il software libero. È il requisito di base per aderire (decisione D-12 del 14/12/2026).

Lo verifichiamo con criteri pubblici, in preparazione ([#6]({{ site.repo }}/issues/6)), per esempio:

- codice pubblicato con una licenza libera riconosciuta (OSI o FSF);
- soluzioni presenti nel [catalogo di Developers Italia](https://developers.italia.it/it/software) o in cataloghi europei di riuso;
- quota **prevalente** dell'attività (offerta, fatturato o progetti) legata al software libero, dichiarata e verificabile.

Partiamo dalle imprese che hanno partecipato agli Stati generali dell'open source di Bolzano e al progetto Fork the Future, ma **l'iniziativa è aperta a tutte** quelle che rispettano i criteri.

### Come si aderisce, passo per passo

1. **Manifesta interesse** con {% if site.adesioni_url != "" %}il [modulo qui sopra](#modulo) (senza account GitHub){% else %}il [modulo su GitHub]({{ site.repo }}/issues/new?template=adesione-impresa.yml){% endif %}: nome dell'impresa, sito, categorie di software, soluzioni libere che offri e link al codice. Se non usi GitHub, scrivi nel [gruppo Telegram]({{ site.telegram }}) e ti aiutiamo noi.
2. **Verifica.** Controlliamo i criteri e lo scriviamo nel ticket, in modo pubblico.
3. **Categorie e soluzioni.** Le tue categorie di software servono ad abbinarti alle gare aperte ([Gare aperte](gare/)); usiamo la tassonomia comune a Valutazione Comparativa ed EU Reuse Software Catalogue ([#9]({{ site.repo }}/issues/9)).
4. **Procura.** Firmi una procura a **[{{ capofila.nome }}]({{ capofila.sito }})**, che invia le richieste di chiarimento in tuo nome e per tuo conto. Il modello arriva con lo schema giuridico ([#4]({{ site.repo }}/issues/4)).
5. **Elenco pubblico.** Con la tua conferma scritta compari tra le [imprese aderenti](chi-siamo.html#imprese-aderenti).

Puoi ritirare l'adesione in ogni momento con un messaggio o un commento al tuo ticket.

## Associazioni {#associazioni}

Associazioni, comunità del software libero, ordini professionali e università possono **sostenere** l'iniziativa, come già fanno {% for a in p.associazioni %}{% if a.ruolo == "sostenitore" %}[{{ a.breve }}]({{ a.sito }}){% unless forloop.last %} e {% endunless %}{% endif %}{% endfor %}. Usa {% if site.adesioni_url != "" %}il [modulo](#modulo){% else %}il [modulo per le associazioni]({{ site.repo }}/issues/new?template=sostegno-associazione.yml){% endif %} o scrivi nel [gruppo Telegram]({{ site.telegram }}). Pubblichiamo nome e logo dopo la vostra conferma scritta.

## Tutti gli altri: la comunità {#comunita}

Non serve essere un'impresa o un'associazione. Nel **[gruppo Telegram]({{ site.telegram }})** chiunque può seguire le gare, proporre indicatori per il [cruscotto](cruscotto.html), segnalare errori e dare una mano. Chi lavora in una pubblica amministrazione è benvenuto.

## Segnala una gara

Hai visto una gara di software che non considera soluzioni libere o in riuso? [Segnalala]({{ site.repo }}/issues/new?title=Gara:%20) con il CIG e il link ai documenti.
