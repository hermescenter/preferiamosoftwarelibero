---
title: Chi siamo
description: "Chi promuove Preferiamo Software Libero: ASSOLI come associazione di rappresentanza che guida le campagne di richieste, Hermes Center, Copernicani, Software Libero Liguria e Open Genova APS come sostenitori, le imprese del software libero aderenti. Come unirsi."
last_modified_at: 2026-12-21
---
{% assign p = site.data.partecipanti %}
# Chi siamo

Stato al **{{ p.aggiornato | date: "%d/%m/%Y" }}**: iniziativa in avvio, nessuna richiesta ancora inviata.

## Associazione capofila {#capofila}

<div class="vc-chat" markdown="1">
{% for a in p.associazioni %}{% if a.ruolo == "capofila" %}**La capofila dell'iniziativa è [{{ a.nome }}]({{ a.sito }}).** {{ a.descrizione }}
{% endif %}{% endfor %}
</div>

Le procure e il testo delle richieste seguono lo [schema giuridico](legale/), in preparazione ([#4]({{ site.repo }}/issues/4)).

## Sostenitori

{% for a in p.associazioni %}{% if a.ruolo == "sostenitore" %}- **[{{ a.nome }}]({{ a.sito }})**: {{ a.descrizione }}
{% endif %}{% endfor %}
Altre associazioni, comunità del software libero, università e ordini professionali possono unirsi come sostenitori: [ecco come](aderisci.html#associazioni).

## Imprese aderenti

{% if p.imprese.size > 0 %}| impresa | soluzioni libere | categorie di software | stato |
|---|---|---|---|
{% for i in p.imprese %}| [{{ i.nome }}]({{ i.sito }}) | {{ i.soluzioni | join: ", " }} | {{ i.categorie | join: ", " }} | {{ i.stato }}, dal {{ i.dal | date: "%d/%m/%Y" }} |
{% endfor %}
Le adesioni diventano operative con il modello di procura ([#4]({{ site.repo }}/issues/4), [#6]({{ site.repo }}/issues/6)).
{% else %}Nessuna impresa ancora aderente al {{ p.aggiornato | date: "%d/%m/%Y" }}: raccogliamo le manifestazioni di interesse, e le adesioni diventano operative con il modello di procura ([#4]({{ site.repo }}/issues/4), [#6]({{ site.repo }}/issues/6)).
{% endif %}
Possono aderire le imprese la cui attività è **in prevalenza orientata al software libero**, in modo verificabile. Ogni impresa compare qui solo dopo la verifica dei criteri e la sua conferma scritta. [Come aderire](aderisci.html#imprese).

## Unisciti alla comunità {#comunita}

Chiunque può partecipare: imprese, associazioni, sviluppatori, giornalisti, chi lavora nella pubblica amministrazione, cittadini.

- **Sei un'associazione** e vuoi sostenere l'iniziativa ed esserne visibile, o **un'azienda** che vuole firmare le iniziative rivolte alla pubblica amministrazione? [scrivi un messaggio nella chat]({{ '/aderisci.html' | relative_url }}#chat): non serve un account GitHub.
- **Entra nella chat di comunità.** Ti invitiamo caldamente: nel **gruppo Telegram** o nella **stanza Matrix** (la stessa comunità) si discutono le gare, gli indicatori e le prossime campagne, e lì puoi dire subito come vuoi contribuire.

<p><a class="btn btn-primary" href="{{ site.telegram }}">Entra nel gruppo Telegram</a> <a class="btn btn-primary" href="{{ site.matrix }}">Entra su Matrix</a> <a class="btn btn-outline-primary" href="{{ '/aderisci.html' | relative_url }}">Come aderire</a> <a class="btn btn-outline-primary" href="comunita.html">Tutti i canali</a></p>

## Avvio tecnico

[Hermes Center](https://hermescenter.org/) cura il sito, i dati e gli strumenti, insieme ai progetti collegati [Valutazione Comparativa](https://valutazionecomparativa.it/), [Accesso Civico Online](https://accessociviconline.it/), [EU Reuse Software Catalogue](https://hermescenter.github.io/eu-reuse-software-catalogue/) e all'[Osservatorio nazionale sulla sovranità digitale](https://osservatorio.mxmap.it/).

## Licenze {#licenze}

- Codice: [AGPL-3.0]({{ site.repo }}/blob/main/LICENSE).
- Testi del sito e dati: [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/deed.it).
- Kit di identità: [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/deed.it).
