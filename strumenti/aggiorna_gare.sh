#!/bin/bash
# Aggiornamento quotidiano della dashboard delle gare aperte (#16, richiesta di Fabio del 14/12/2026).
# Dopo l'estratto PVL di analisi-spesa-ict (cron mxmap.it 5:20): gare aperte → arricchimento delle gare nuove (e delle
# altre ogni 3 giorni) → estrazione LLM solo dove i materiali sono cambiati → dashboard e llms-full.txt → controllo del sito →
# commit e push → IndexNow (#18).
# Cron dell'utente ubuntu:
#   10 6 * * * /home/ubuntu/progetti/preferiamo-software-libero/strumenti/aggiorna_gare.sh
set -uo pipefail
export PATH="/usr/local/bin:/usr/bin:/bin:$HOME/.local/bin"
cd /home/ubuntu/progetti/preferiamo-software-libero || exit 1
mkdir -p lavoro/log
exec 9>lavoro/.lock-aggiorna-gare
flock -n 9 || exit 0
exec >>lavoro/log/aggiorna-gare.log 2>&1
echo "── $(date '+%F %T')"
python3 strumenti/gare.py || { echo "gare.py fallito"; exit 1; }
timeout 3h python3 strumenti/arricchisci.py --nuovi | tail -3
timeout 2h python3 strumenti/estrai_llm.py | tail -3
python3 strumenti/dashboard.py
python3 strumenti/llms_full.py
python3 strumenti/controlla_sito.py | tail -1 | grep -q "tutto allineato" || { echo "sito non allineato: niente commit"; exit 1; }
git add dati/gare docs/gare docs/llms-full.txt
if ! git diff --cached --quiet; then
  n=$(python3 -c "import json;print(json.load(open('dati/gare/stato.json'))['gare'])")
  git commit -q -m "Gare aperte: aggiornamento quotidiano (#16)" -m "$n lotti aperti; generato da strumenti/aggiorna_gare.sh sul server."
  for i in 1 2 3; do git pull -q --rebase --autostash && git push -q && break; sleep 20; done
  sleep 180 && python3 strumenti/indexnow.py | tail -1   # dopo la ricostruzione di GitHub Pages (#18)
fi
tail -n 3000 lavoro/log/aggiorna-gare.log > lavoro/log/aggiorna-gare.tmp && mv lavoro/log/aggiorna-gare.tmp lavoro/log/aggiorna-gare.log
