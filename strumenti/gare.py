"""Gare aperte di software (#7): legge l'estratto giornaliero dei bandi PVL prodotto da analisi-spesa-ict
(mxmap-it/analisi-spesa-ict#97, tools/acquisizione/pvl_avvisi.py estrai-bandi) e scrive dati/gare/gare-aperte.csv.
Qui non si scarica nulla: niente codice duplicato (AGENTS.md § 3).

    python3 strumenti/gare.py            # aggiorna dati/gare/gare-aperte.csv e dati/gare/stato.json
    python3 strumenti/gare.py --solo-cpv # solo il segnale forte (CPV 48*/72*)

Il «termine utile per i chiarimenti» NON si calcola ancora: dipende dal bando e dallo schema giuridico (#4).
"""
import csv, datetime as dt, json, os, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FONTE = Path(os.environ.get("PSL_BANDI", "/home/mxmap.it/analisi-spesa-ict/lavoro/pvl/bandi"))
OUT = ROOT / "dati" / "gare"
COLONNE = ["cig", "termine_offerte", "giorni_al_termine", "denominazione_sa", "cf_sa", "oggetto", "oggetto_lotto",
           "cpv_codice", "cpv_testo", "importo", "tipologia", "procedura", "data_pubblicazione", "software",
           "documenti_di_gara_link", "link_eform_ted", "id_avviso"]


def main():
    solo_cpv = "--solo-cpv" in sys.argv
    stato_fonte = json.loads((FONTE / "stato.json").read_text(encoding="utf-8"))
    oggi = dt.date.today()
    righe = []
    for r in csv.DictReader((FONTE / "bandi-software-aperti.csv").open(encoding="utf-8")):
        if solo_cpv and r["software"] != "cpv":
            continue
        termine = r["termine_offerte"][:10]
        if not termine or termine < oggi.isoformat():
            continue
        r["giorni_al_termine"] = (dt.date.fromisoformat(termine) - oggi).days
        righe.append({k: r.get(k, "") for k in COLONNE})
    righe.sort(key=lambda r: (r["termine_offerte"], r["cig"]))
    OUT.mkdir(parents=True, exist_ok=True)
    with (OUT / "gare-aperte.csv").open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=COLONNE)
        w.writeheader()
        w.writerows(righe)
    stato = {"aggiornato": oggi.isoformat(), "gare": len(righe),
             "segnale_cpv": sum(r["software"] == "cpv" for r in righe), "segnale_testo": sum(r["software"] == "testo" for r in righe),
             "fonte": "mxmap-it/analisi-spesa-ict, pvl_avvisi.py estrai-bandi (#97)", "fonte_generata": stato_fonte.get("generato"),
             "pvl_scaricata_fino_al": stato_fonte.get("ultimo_giorno_scaricato")}
    (OUT / "stato.json").write_text(json.dumps(stato, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(json.dumps(stato, ensure_ascii=False))


if __name__ == "__main__":
    main()
