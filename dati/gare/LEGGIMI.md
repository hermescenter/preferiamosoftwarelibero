# Gare aperte di software (#7)

`gare-aperte.csv`: lotti dei bandi e delle indagini di mercato **di software** con il termine delle offerte non ancora scaduto, una riga per CIG, in ordine di scadenza. `stato.json`: data, numeri, fino a quando è scaricata la fonte.

- **Fonte:** avvisi della Pubblicità a valore legale di ANAC (PVL), scaricati ogni giorno alle 5:20 dal progetto [analisi-spesa-ict](https://github.com/mxmap-it/analisi-spesa-ict) dell'Osservatorio nazionale sulla sovranità digitale (`pvl_avvisi.py estrai-bandi`, [mxmap-it/analisi-spesa-ict#97](https://github.com/mxmap-it/analisi-spesa-ict/issues/97)). Qui si legge soltanto: `python3 strumenti/gare.py`.
- **Software:** `software = cpv` se il CPV è nelle divisioni 48 (pacchetti software) o 72 (servizi informatici), segnale forte; `software = testo` se l'oggetto contiene parole del software, segnale debole da controllare.
- **Limiti:** il CPV in codice è ricavato dall'etichetta della PVL; la colonna `termine_offerte` è quella dichiarata nell'avviso (una rettifica successiva può cambiarla); il termine per i **chiarimenti** non è ancora calcolato (dipende dal bando e dallo schema giuridico, #4).
- Licenza dei dati di origine: dati aperti ANAC [licenza da verificare].
