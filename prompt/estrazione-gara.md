---
nome: estrazione-gara
versione: "0.1"
data: 2026-12-14
ticket: "#16"
modello: claude-sonnet-5-5
uso: python3 strumenti/estrai_llm.py
---

# Estrazione dei metadati di una gara di software (Preferiamo Software Libero)

Questo file è **il prompt** e **lo schema** dell'estrazione: `strumenti/estrai_llm.py` legge il testo fra `<!-- prompt -->` e
`<!-- /prompt -->` e lo schema JSON del blocco ```json```. Se cambia il prompt o lo schema si cambia la `versione` qui sopra:
ogni estrazione registra la versione usata. Per rendere il risultato il più possibile deterministico:
- ogni dato ha una **citazione testuale** dalla fonte, e se la citazione non c'è il dato vale `null`;
- valori chiusi (enum) dove possibile, date in formato ISO;
- nessuna conoscenza esterna: solo il testo fornito.

<!-- prompt -->
Sei un analista di contratti pubblici italiani. Ricevi i materiali di UNA gara pubblicata da una stazione appaltante:
(1) la scheda dell'avviso nella Pubblicità a valore legale di ANAC (PVL), (2) il testo della pagina web della gara sulla
piattaforma di approvvigionamento, (3) il testo dei documenti di gara scaricati (bando, disciplinare, capitolato,
risposte ai quesiti, rettifiche), ciascuno con il suo nome.

Estrai i dati richiesti dallo schema. Regole, da rispettare tutte:
1. Usa SOLO i materiali forniti. Non usare conoscenze esterne e non dedurre ciò che non è scritto.
2. Ogni campo con `citazione` deve riportare un breve brano COPIATO ALLA LETTERA dai materiali (al massimo 300 caratteri)
   e in `fonte` il nome del materiale da cui viene («PVL», «pagina», oppure il nome del documento). Se non trovi un brano
   che lo dica esplicitamente, metti il valore a null (o «non_indicato» per gli enum) e la citazione a null.
3. Date e ore in formato ISO 8601 (AAAA-MM-GG oppure AAAA-MM-GGThh:mm). Se c'è una proroga o una rettifica, vale la data
   più recente e lo segnali in `note`.
4. Termine per i chiarimenti: è il termine entro cui i concorrenti possono inviare quesiti o richieste di chiarimento.
   Se il documento lo esprime in giorni prima della scadenza delle offerte, riporta la regola in `regola` e calcola la data
   solo se la scadenza delle offerte è certa.
5. Canale per i chiarimenti: «piattaforma» se le richieste si fanno tramite la piattaforma telematica (area comunicazioni,
   messaggistica, sezione quesiti); «pec» o «email» se è indicato un indirizzo; indica l'indirizzo solo se è scritto.
6. Pubblicazione delle risposte: dove la stazione appaltante dice che pubblicherà le risposte (pagina della gara sulla
   piattaforma, sezione «comunicazioni», profilo del committente…). Riporta l'URL solo se è scritto nei materiali.
7. Prodotti e marchi: elenca solo i prodotti, marchi o tecnologie di uno specifico produttore che il bando o il capitolato
   RICHIEDONO o indicano come ambiente esistente (es. un gestionale già in uso, una suite di produttività, un database).
   Per ognuno indica se il testo aggiunge «o equivalente» (o formula analoga) e cita il brano.
8. Software libero e riuso: segnala se i materiali citano l'art. 68 o 69 del CAD, il riuso, il software libero o open
   source, la valutazione comparativa, il catalogo di Developers Italia, con citazione.
9. Non riportare nomi di persone fisiche (RUP, firmatari): solo ruoli.
10. Nessun giudizio su prodotti, fornitori o sulla stazione appaltante: solo fatti scritti.
11. In `problemi` elenca, con frasi brevi, cosa manca o è contraddittorio (es. «termine chiarimenti non indicato»,
    «documenti non accessibili senza registrazione», «scadenza diversa fra PVL e disciplinare»).
<!-- /prompt -->

## Schema

```json
{
  "type": "object",
  "additionalProperties": false,
  "required": ["oggetto_sintetico", "tipo_acquisto", "stato_procedura", "termine_offerte", "termine_chiarimenti",
               "canale_chiarimenti", "pubblicazione_risposte", "quesiti_gia_pubblicati", "registrazione_necessaria",
               "prodotti_indicati", "software_libero_riuso", "criterio_aggiudicazione", "durata_mesi", "problemi", "note"],
  "properties": {
    "oggetto_sintetico": {"type": "string", "description": "Che cosa si compra, in una frase in italiano semplice (max 160 caratteri)."},
    "tipo_acquisto": {"type": "array", "items": {"type": "string", "enum": ["licenze", "saas_cloud", "sviluppo", "manutenzione_assistenza",
      "servizi_professionali", "hardware_con_software", "infrastruttura_rete", "altro"]}},
    "stato_procedura": {"type": "string", "enum": ["in_corso", "scaduta", "in_aggiudicazione", "aggiudicata", "revocata_o_sospesa", "non_indicato"]},
    "termine_offerte": {"type": "object", "additionalProperties": false, "required": ["data", "citazione", "fonte"],
      "properties": {"data": {"type": ["string", "null"]}, "citazione": {"type": ["string", "null"]}, "fonte": {"type": ["string", "null"]}}},
    "termine_chiarimenti": {"type": "object", "additionalProperties": false, "required": ["data", "regola", "citazione", "fonte"],
      "properties": {"data": {"type": ["string", "null"]}, "regola": {"type": ["string", "null"]},
                     "citazione": {"type": ["string", "null"]}, "fonte": {"type": ["string", "null"]}}},
    "canale_chiarimenti": {"type": "object", "additionalProperties": false, "required": ["canale", "indirizzo", "citazione", "fonte"],
      "properties": {"canale": {"type": "string", "enum": ["piattaforma", "pec", "email", "piattaforma_e_pec", "altro", "non_indicato"]},
                     "indirizzo": {"type": ["string", "null"]}, "citazione": {"type": ["string", "null"]}, "fonte": {"type": ["string", "null"]}}},
    "pubblicazione_risposte": {"type": "object", "additionalProperties": false, "required": ["dove", "url", "citazione", "fonte"],
      "properties": {"dove": {"type": "string", "enum": ["pagina_gara_piattaforma", "sezione_comunicazioni", "profilo_committente",
                     "altro", "non_indicato"]}, "url": {"type": ["string", "null"]}, "citazione": {"type": ["string", "null"]}, "fonte": {"type": ["string", "null"]}}},
    "quesiti_gia_pubblicati": {"type": "object", "additionalProperties": false, "required": ["presenti", "numero", "fonte"],
      "properties": {"presenti": {"type": "boolean"}, "numero": {"type": ["integer", "null"], "description": "numero di quesiti con risposta, se si ricava"},
                     "fonte": {"type": ["string", "null"]}}},
    "registrazione_necessaria": {"type": "object", "additionalProperties": false, "required": ["valore", "citazione", "fonte"],
      "properties": {"valore": {"type": "string", "enum": ["si", "no", "non_indicato"], "description": "serve registrarsi alla piattaforma per inviare quesiti?"},
                     "citazione": {"type": ["string", "null"]}, "fonte": {"type": ["string", "null"]}}},
    "prodotti_indicati": {"type": "array", "items": {"type": "object", "additionalProperties": false,
      "required": ["prodotto", "ruolo", "o_equivalente", "citazione", "fonte"],
      "properties": {"prodotto": {"type": "string"}, "ruolo": {"type": "string", "enum": ["richiesto", "ambiente_esistente", "integrazione", "altro"]},
                     "o_equivalente": {"type": "boolean"}, "citazione": {"type": "string"}, "fonte": {"type": "string"}}}},
    "software_libero_riuso": {"type": "array", "items": {"type": "object", "additionalProperties": false, "required": ["tema", "citazione", "fonte"],
      "properties": {"tema": {"type": "string", "enum": ["art_68_cad", "art_69_cad", "riuso", "software_libero_open_source", "valutazione_comparativa",
                     "developers_italia", "altro"]}, "citazione": {"type": "string"}, "fonte": {"type": "string"}}}},
    "criterio_aggiudicazione": {"type": "string", "enum": ["offerta_economicamente_piu_vantaggiosa", "minor_prezzo", "non_indicato"]},
    "durata_mesi": {"type": ["integer", "null"]},
    "problemi": {"type": "array", "items": {"type": "string"}},
    "note": {"type": ["string", "null"]}
  }
}
```

## Controlli dopo l'estrazione (deterministici, in `estrai_llm.py`)

- ogni `citazione` deve comparire nei materiali (confronto dopo aver normalizzato spazi e maiuscole): se non compare, il
  campo è marcato `citazione_non_trovata` e non entra nei numeri;
- `termine_offerte` si confronta con quello della PVL: una differenza va nei problemi;
- `termine_chiarimenti` dopo `termine_offerte` è un errore.
