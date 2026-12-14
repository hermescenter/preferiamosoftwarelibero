---
nome: analisi-piattaforme
versione: "0.1"
data: 2026-12-14
ticket: "#22"
modello: claude-sonnet-5-5
uso: python3 strumenti/piattaforme.py
---

# Piattaforme e PEC nei documenti di gara (Preferiamo Software Libero)

Prompt e schema dell'analisi di #22: `strumenti/piattaforme.py` legge il testo fra `<!-- prompt -->` e `<!-- /prompt -->` e
lo schema del blocco ```json```. I materiali sono **estratti** dei documenti di gara (disciplinare, bando, lettera di
invito, capitolato) intorno alle parole «quesiti», «chiarimenti», «PEC», «piattaforma», «comunicazioni», con il nome del
documento. Ogni valore ha una citazione letterale; il software controlla che la citazione sia nei materiali.
Il giudizio finale «la PEC è possibile?» **non** lo dà l'LLM: lo calcola il software dai campi (regole in fondo).

<!-- prompt -->
Sei un analista di contratti pubblici italiani. Ricevi ESTRATTI dei documenti di UNA gara (disciplinare, bando, lettera
di invito, capitolato, altri), ciascuno preceduto dal nome del documento. Devi dire come la gara regola i QUESITI
(richieste di chiarimento dei concorrenti), la PEC e la piattaforma telematica.

Regole, da rispettare tutte:
1. Usa SOLO gli estratti. Non dedurre ciò che non è scritto. Se un'informazione non c'è: «non_detto» o null.
2. Ogni campo con `citazione` riporta un brano COPIATO ALLA LETTERA dagli estratti (al massimo 300 caratteri) e in
   `fonte` il nome del documento. Senza un brano esplicito: valore «non_detto» (o null) e citazione null.
3. `canale_quesiti`: come si inviano i quesiti. «solo_piattaforma» se il testo dice che vanno inviati tramite la
   piattaforma (anche senza la parola «esclusivamente»); «piattaforma_o_pec» se ammette entrambe; «solo_pec» se indica
   solo la PEC; «email» se indica una casella non certificata; «non_detto».
4. `pec_quesiti`: la PEC per i quesiti è «ammessa» (scritta come canale valido), «esclusa» (il testo dice che i quesiti
   inviati con altri mezzi non sono considerati, o che si usa esclusivamente la piattaforma), «solo_malfunzionamento»
   (ammessa solo se la piattaforma non funziona), «non_detto».
5. `pec_comunicazioni`: la stazione appaltante manda le comunicazioni ai concorrenti per PEC o al domicilio digitale
   («si»), solo tramite la piattaforma («solo_piattaforma»), «non_detto».
6. `piattaforma_nome`: il nome della piattaforma telematica scritto nei documenti (es. «MEPA», «Sintel», «START»,
   «Net4market», «TuttoGare», «Portale Appalti»), con l'indirizzo se c'è; null se non c'è.
7. `registrazione_quesiti`: serve essere registrati o abilitati sulla piattaforma per porre quesiti? «si», «no», «non_detto».
8. `pubblicazione_risposte`: dove la stazione appaltante pubblica le risposte ai quesiti: «piattaforma»,
   «profilo_committente», «entrambi», «solo_al_richiedente», «non_detto».
9. `pec_stazione`: l'indirizzo PEC della stazione appaltante, se scritto (solo l'indirizzo).
10. Non riportare nomi di persone fisiche: solo ruoli.
<!-- /prompt -->

## Schema

```json
{
  "type": "object",
  "additionalProperties": false,
  "required": ["canale_quesiti", "pec_quesiti", "pec_comunicazioni", "piattaforma_nome", "registrazione_quesiti", "pubblicazione_risposte", "pec_stazione", "termine_quesiti", "note"],
  "properties": {
    "canale_quesiti": {"type": "object", "additionalProperties": false, "required": ["valore", "citazione", "fonte"],
      "properties": {"valore": {"type": "string", "enum": ["solo_piattaforma", "piattaforma_o_pec", "solo_pec", "email", "non_detto"]},
                     "citazione": {"type": ["string", "null"]}, "fonte": {"type": ["string", "null"]}}},
    "pec_quesiti": {"type": "object", "additionalProperties": false, "required": ["valore", "citazione", "fonte"],
      "properties": {"valore": {"type": "string", "enum": ["ammessa", "esclusa", "solo_malfunzionamento", "non_detto"]},
                     "citazione": {"type": ["string", "null"]}, "fonte": {"type": ["string", "null"]}}},
    "pec_comunicazioni": {"type": "object", "additionalProperties": false, "required": ["valore", "citazione", "fonte"],
      "properties": {"valore": {"type": "string", "enum": ["si", "solo_piattaforma", "non_detto"]},
                     "citazione": {"type": ["string", "null"]}, "fonte": {"type": ["string", "null"]}}},
    "piattaforma_nome": {"type": "object", "additionalProperties": false, "required": ["valore", "citazione", "fonte"],
      "properties": {"valore": {"type": ["string", "null"]}, "citazione": {"type": ["string", "null"]}, "fonte": {"type": ["string", "null"]}}},
    "registrazione_quesiti": {"type": "object", "additionalProperties": false, "required": ["valore", "citazione", "fonte"],
      "properties": {"valore": {"type": "string", "enum": ["si", "no", "non_detto"]},
                     "citazione": {"type": ["string", "null"]}, "fonte": {"type": ["string", "null"]}}},
    "pubblicazione_risposte": {"type": "object", "additionalProperties": false, "required": ["valore", "citazione", "fonte"],
      "properties": {"valore": {"type": "string", "enum": ["piattaforma", "profilo_committente", "entrambi", "solo_al_richiedente", "non_detto"]},
                     "citazione": {"type": ["string", "null"]}, "fonte": {"type": ["string", "null"]}}},
    "pec_stazione": {"type": ["string", "null"]},
    "termine_quesiti": {"type": ["string", "null"], "description": "regola o data del termine per i quesiti, come scritta"},
    "note": {"type": ["string", "null"]}
  }
}
```

## Giudizio calcolato dal software: «con la PEC si può procedere?»

| `pec_quesiti` | `canale_quesiti` | giudizio |
|---|---|---|
| ammessa | qualunque | **sì** |
| esclusa | qualunque | **no** |
| solo_malfunzionamento | qualunque | **no** (solo di riserva) |
| non_detto | solo_pec, piattaforma_o_pec, email | **sì** |
| non_detto | solo_piattaforma | **improbabile**: la PEC non è esclusa a parole, ma il canale indicato è la piattaforma |
| non_detto | non_detto | **non determinabile** dai documenti: si può tentare (PEC della stazione appaltante) |

Un valore con la citazione non trovata nei materiali vale «non_detto».
