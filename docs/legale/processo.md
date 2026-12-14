---
title: Il processo, per i legali
description: "I passaggi del processo di Preferiamo Software Libero da giudicare con i legali: per ogni punto che cosa facciamo, la base giuridica ipotizzata, i rischi, la domanda, le alternative e lo stato del parere. Con schemi e modulo per il parere."
last_modified_at: 2026-12-14
---
{% assign p = site.data.processo %}
# Il processo, per i legali

Stato al **{{ p.data | date: "%d/%m/%Y" }}**, versione {{ p.versione }} del processo: **nessun punto ha ancora un parere.** Nessuna richiesta parte prima che i punti necessari siano giudicati ([#4]({{ site.repo }}/issues/4), A-07). Questa pagina non è un parere legale: raccoglie le scelte da giudicare.

## Come giudicare

1. Il processo completo, con gli schemi, è in [Il processo, passo per passo](../processo.html). Ogni passaggio che produce un atto verso terzi, un termine o un rischio è un **punto** numerato qui sotto (L-01…), collegato alle transizioni del processo (P01…).
2. Per ogni punto: **che cosa facciamo** (la proposta), **base giuridica ipotizzata** (da verificare), **rischi**, **la domanda per voi**, **alternative**.
3. Il parere si dà con il [modulo su GitHub]({{ site.repo }}/issues/new?template=parere-legale.yml) (un ticket per punto o per gruppo di punti), oppure in un documento firmato che riportiamo nel ticket. Valori: {% for s in p.stati_parere %}*{{ s[1] }}*{% unless forloop.last %}, {% endunless %}{% endfor %}.
4. Il parere entra in `docs/_data/processo.json` (campo `parere` del punto) e, se cambia una regola, nel processo e in `DECISIONI.md`. Ogni versione del processo resta nella storia del repository.

<p><a class="btn btn-primary" href="{{ site.repo }}/issues/new?template=parere-legale.yml">Dai un parere su un punto</a> <a class="btn btn-outline-primary" href="{{ site.repo }}/blob/main/docs/_data/processo.json">Specifica completa (JSON)</a> <a class="btn btn-outline-primary" href="#" onclick="window.print();return false">Stampa questa pagina</a></p>

## Riepilogo

<div class="vc-matrice-box"><table class="vc-req"><thead><tr><th>punto</th><th>tema</th><th>fase</th><th>transizioni</th><th>parere</th></tr></thead><tbody>
{% for l in p.punti_legali %}<tr><td><a href="#{{ l.id | downcase }}">{{ l.id }}</a></td><td>{{ l.titolo }}</td><td>{{ l.fase }}</td><td>{{ l.transizioni | join: ", " }}</td><td>{{ p.stati_parere[l.parere.stato] }}</td></tr>
{% endfor %}</tbody></table></div>

## Gli schemi da tenere sotto mano

<figure class="vc-diagramma">{% include processo/flusso.svg %}<figcaption>Il flusso in sei fasi (dettagli in <a href="../processo.html#flusso">Il processo</a>).</figcaption></figure>
<figure class="vc-diagramma">{% include processo/canale.svg %}<figcaption>Il canale: PEC o piattaforma (punti L-04, L-05, L-06).</figcaption></figure>
<figure class="vc-diagramma">{% include processo/dopo-risposta.svg %}<figcaption>Dopo la risposta (punti L-09…L-13).</figcaption></figure>

## I punti

{% for l in p.punti_legali %}
<section class="vc-punto" id="{{ l.id | downcase }}" aria-labelledby="t-{{ l.id | downcase }}">
<h3 id="t-{{ l.id | downcase }}">{{ l.id }} · {{ l.titolo }}</h3>
<p class="vc-punto-meta">Fase {{ l.fase }} · transizioni {% for t in l.transizioni %}<a href="../processo.html#stati">{{ t }}</a>{% unless forloop.last %}, {% endunless %}{% endfor %} · parere: <strong>{{ p.stati_parere[l.parere.stato] }}</strong>{% if l.parere.data %} ({{ l.parere.data }}){% endif %}</p>
<dl>
<dt>Che cosa facciamo (proposta)</dt><dd>{{ l.facciamo }}</dd>
<dt>Base giuridica ipotizzata</dt><dd>{{ l.base }}{% if l.base_url %} <a href="{{ l.base_url }}">Normattiva</a>{% endif %}</dd>
<dt>Rischi</dt><dd>{{ l.rischi }}</dd>
<dt>Domanda per i legali</dt><dd><strong>{{ l.domanda }}</strong></dd>
<dt>Alternative</dt><dd>{{ l.alternative }}</dd>
{% if l.parere.sintesi %}<dt>Parere</dt><dd>{{ l.parere.sintesi }}{% if l.parere.riferimento %} ({{ l.parere.riferimento }}){% endif %}</dd>{% endif %}
</dl>
<p class="vc-punto-azione"><a href="{{ site.repo }}/issues/new?template=parere-legale.yml&title=Parere%20{{ l.id }}:%20{{ l.titolo | url_encode }}">Parere su {{ l.id }}</a></p>
</section>
{% endfor %}
