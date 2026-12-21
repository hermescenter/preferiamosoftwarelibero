#!/usr/bin/env python3
"""Servizio del modulo di adesione (#29). Solo libreria standard.

POST /adesione (JSON) -> controlla, salva in modo riservato, apre un ticket GitHub pubblico e scrive nel gruppo Telegram.
GET  /health
Gira su 127.0.0.1 dietro Caddy. Nessun cron: è un servizio, e si installa solo con l'ok di Fabio (AGENTS.md § 5).

Che cosa è pubblico e che cosa no:
- ticket GitHub e messaggio Telegram: tipo, nome, sito, attività, soluzioni, categorie, come vuole contribuire. Solo se la persona ha
  spuntato il consenso alla pubblicazione (D-03: i nomi compaiono solo dopo conferma scritta);
- email e nome della persona: restano in adesioni.jsonl (cartella 700, file 600) con un riferimento ADE-… scritto nel ticket.

Il ticket si apre con `gh` (login del server), il messaggio con le funzioni di strumenti/telegram.py: niente codice duplicato.
Configurazione con variabili d'ambiente: ADESIONI_PORTA (8802), ADESIONI_DIR (~/.local/share/preferiamosoftwarelibero-adesioni),
ADESIONI_REPO (hermescenter/preferiamosoftwarelibero), ADESIONI_ORIGINI (elenco separato da virgole), ADESIONI_PROVA=1 (a secco:
salva e stampa, ma non apre ticket e non scrive su Telegram).
Prova locale:  ADESIONI_PROVA=1 python3 strumenti/adesioni_servizio.py   e poi   python3 strumenti/adesioni_servizio.py --prova-invio
"""
import hashlib, html, json, os, re, secrets, subprocess, sys, threading, time
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PORTA = int(os.environ.get("ADESIONI_PORTA", "8802"))
DIR = Path(os.environ.get("ADESIONI_DIR", "~/.local/share/preferiamosoftwarelibero-adesioni")).expanduser()
REPO = os.environ.get("ADESIONI_REPO", "hermescenter/preferiamosoftwarelibero")
SITO = "https://preferiamosoftwarelibero.it"
ORIGINI = set(os.environ.get("ADESIONI_ORIGINI", f"{SITO},https://www.preferiamosoftwarelibero.it").split(","))
PROVA = os.environ.get("ADESIONI_PROVA") == "1"
ARCHIVIO = DIR / "adesioni.jsonl"
LIMITI = {"nome": 160, "sito": 200, "email": 160, "persona": 120, "attivita": 1500, "soluzioni": 1500, "categorie": 600, "come": 1500, "messaggio": 1500}
TIPI = {"impresa": "Adesione impresa", "associazione": "Sostegno associazione"}
EMAIL = re.compile(r"^[^@\s]{1,64}@[A-Za-z0-9.-]{1,190}\.[A-Za-z]{2,24}$")
BLOCCO = threading.Lock()
TENTATIVI = {}  # impronta dell'indirizzo -> [istanti]
SALE = secrets.token_hex(8)  # cambia a ogni avvio: l'impronta non permette di risalire all'indirizzo
MAX_ORA, MAX_GIORNO, TEMPO_MINIMO = 5, 40, 4


def pulisci(v, massimo):
    """Testo senza caratteri di controllo, con lunghezza limitata."""
    v = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]", "", str(v or "")).strip()
    return v[:massimo]


def neutro(testo):
    """Per i ticket pubblici: niente @menzioni (avvisano persone vere) né #numeri (fanno collegamenti)."""
    return re.sub(r"#(?=\d)", "#​", testo.replace("@", "@​"))


def controlla(d):
    """Restituisce (dati puliti, errore). L'errore è un testo per la persona."""
    if not isinstance(d, dict): return None, "Richiesta non valida."
    tipo = d.get("tipo")
    if tipo not in TIPI: return None, "Scegli se sei un'associazione o un'azienda."
    r = {"tipo": tipo}
    for k, m in LIMITI.items(): r[k] = pulisci(d.get(k), m)
    if len(r["nome"]) < 2: return None, "Scrivi il nome."
    if not re.match(r"^https?://[^\s/]+\.[^\s/]+", r["sito"]): return None, "Scrivi l'indirizzo del sito, per esempio https://esempio.it."
    if not EMAIL.match(r["email"]): return None, "Scrivi un indirizzo email valido: serve solo a noi, non lo pubblichiamo."
    if d.get("consenso") is not True: return None, "Spunta il consenso alla pubblicazione del nome e del sito."
    if tipo == "impresa":
        if d.get("prevalenza") is not True: return None, "Per aderire l'attività deve essere in prevalenza sul software libero: spunta la conferma."
        if len(r["attivita"]) < 20: return None, "Racconta in due righe che cosa fate con il software libero."
    elif len(r["come"]) < 10:
        return None, "Racconta in due righe come volete sostenere l'iniziativa."
    return r, None


def limite(ip):
    """Limiti di frequenza: 5 invii all'ora per indirizzo, 40 al giorno in tutto."""
    ora = time.time(); imp = hashlib.sha256((SALE + ip).encode()).hexdigest()[:16]
    with BLOCCO:
        for k in list(TENTATIVI):
            TENTATIVI[k] = [t for t in TENTATIVI[k] if ora - t < 86400]
            if not TENTATIVI[k]: del TENTATIVI[k]
        mie = TENTATIVI.setdefault(imp, [])
        if sum(1 for t in mie if ora - t < 3600) >= MAX_ORA or sum(len(v) for v in TENTATIVI.values()) >= MAX_GIORNO: return False, imp
        mie.append(ora); return True, imp


def testo_ticket(r, rif):
    ric = "azienda che vuole firmare le iniziative rivolte alla pubblica amministrazione" if r["tipo"] == "impresa" else "associazione che vuole sostenere l'iniziativa ed esserne visibile"
    righe = [f"Inviato dal modulo del sito il {datetime.now(timezone.utc):%d/%m/%Y}. Ticket **pubblico**; il contatto resta riservato (rif. `{rif}`).", "",
             f"**Chi è.** {neutro(r['nome'])}, {ric}.", f"**Sito.** {neutro(r['sito'])}"]
    if r["tipo"] == "impresa":
        righe += ["", "**Prevalenza del software libero nell'attività**", neutro(r["attivita"]) or "—", "",
                  "**Soluzioni libere che offre**", neutro(r["soluzioni"]) or "—", "", "**Categorie di software**", neutro(r["categorie"]) or "—"]
    else:
        righe += ["", "**Come vuole sostenere l'iniziativa**", neutro(r["come"]) or "—"]
    if r["messaggio"]: righe += ["", "**Messaggio**", neutro(r["messaggio"])]
    righe += ["", "Conferma di pubblicazione di nome e sito: **sì** (casella spuntata nel modulo).",
              "Verifica dei criteri: [#6](https://github.com/hermescenter/preferiamosoftwarelibero/issues/6)." if r["tipo"] == "impresa" else
              "Nome e logo si pubblicano dopo la conferma scritta."]
    return "\n".join(righe)


def apri_ticket(r, rif):
    if PROVA: print(f"[prova] ticket: {TIPI[r['tipo']]}: {r['nome']}", flush=True); return 0
    titolo = neutro(f"{TIPI[r['tipo']]}: {r['nome']}")[:120]
    p = subprocess.run(["gh", "issue", "create", "-R", REPO, "-t", titolo, "-l", "adesione", "-F", "-"], input=testo_ticket(r, rif),
                       capture_output=True, text=True, timeout=60)
    m = re.search(r"/issues/(\d+)", p.stdout)
    if not m: print("errore ticket:", p.stderr.strip()[:300], flush=True)
    return int(m.group(1)) if m else 0


def avvisa(r, rif, ticket):
    if PROVA: print(f"[prova] telegram: nuova adesione {r['nome']}", flush=True); return True
    sys.path.insert(0, str(ROOT / "strumenti"))
    import telegram  # riuso: token, chat e invio sono già lì
    e = html.escape
    cosa = "🏢 Nuova azienda firmataria" if r["tipo"] == "impresa" else "🤝 Nuova associazione sostenitrice"
    link = f'\n🎫 <a href="https://github.com/{REPO}/issues/{ticket}">Ticket #{ticket}</a>' if ticket else ""
    t = f'<b>{cosa}</b>\n{e(r["nome"])}\n{e(r["sito"])}{link}\n<i>Dal modulo del sito. Rif. {rif}. Contatto riservato.</i>'
    res = telegram.api("sendMessage", {"chat_id": telegram.chat(), "text": t, "parse_mode": "HTML", "link_preview_options": {"is_disabled": True}})
    if not res.get("ok"): print("errore telegram:", str(res.get("description"))[:200], flush=True)
    return bool(res.get("ok"))


def registra(r, imp):
    """Salva tutto, email compresa, in un file riservato. Restituisce il riferimento."""
    DIR.mkdir(mode=0o700, parents=True, exist_ok=True)
    rif = f"ADE-{datetime.now(timezone.utc):%Y%m%d}-{secrets.token_hex(2)}"
    with BLOCCO, open(ARCHIVIO, "a", encoding="utf-8") as f:
        f.write(json.dumps({"rif": rif, "quando": datetime.now(timezone.utc).isoformat(timespec="seconds"), "impronta": imp, **r}, ensure_ascii=False) + "\n")
    os.chmod(ARCHIVIO, 0o600)
    return rif


def aggiorna(rif, **campi):
    with BLOCCO:
        righe = [json.loads(l) for l in ARCHIVIO.read_text(encoding="utf-8").splitlines() if l.strip()]
        for x in righe:
            if x["rif"] == rif: x.update(campi)
        ARCHIVIO.write_text("".join(json.dumps(x, ensure_ascii=False) + "\n" for x in righe), encoding="utf-8")


def elabora(dati, ip):
    """Tutto il percorso di un invio. Restituisce (codice HTTP, risposta)."""
    if pulisci(dati.get("sito_web_2") if isinstance(dati, dict) else "", 50): return 200, {"ok": True}  # campo trappola: finto successo
    if isinstance(dati, dict) and time.time() - float(dati.get("aperto") or 0) / 1000 < TEMPO_MINIMO: return 429, {"ok": False, "errore": "Hai compilato troppo in fretta: riprova."}
    r, err = controlla(dati)
    if err: return 400, {"ok": False, "errore": err}
    ok, imp = limite(ip)
    if not ok: return 429, {"ok": False, "errore": "Troppi invii: riprova più tardi o scrivici nel gruppo Telegram."}
    rif = registra(r, imp)
    try: ticket = apri_ticket(r, rif)
    except Exception as e: print("errore ticket:", repr(e)[:200], flush=True); ticket = 0
    try: tg = avvisa(r, rif, ticket)
    except Exception as e: print("errore telegram:", repr(e)[:200], flush=True); tg = False
    aggiorna(rif, ticket=ticket, telegram=tg)
    return 200, {"ok": True, "rif": rif, "ticket": ticket or None}


class H(BaseHTTPRequestHandler):
    server_version = "adesioni"; sys_version = ""
    def log_message(self, *a): pass
    def _r(self, codice, corpo):
        b = json.dumps(corpo, ensure_ascii=False).encode()
        self.send_response(codice); self.send_header("Content-Type", "application/json; charset=utf-8"); self.send_header("Content-Length", str(len(b)))
        o = self.headers.get("Origin", "")
        if o in ORIGINI: self.send_header("Access-Control-Allow-Origin", o); self.send_header("Vary", "Origin")
        self.send_header("Cache-Control", "no-store"); self.end_headers(); self.wfile.write(b)
    def do_OPTIONS(self):
        o = self.headers.get("Origin", "")
        self.send_response(204 if o in ORIGINI else 403)
        if o in ORIGINI:
            for k, v in (("Access-Control-Allow-Origin", o), ("Access-Control-Allow-Methods", "POST, OPTIONS"), ("Access-Control-Allow-Headers", "Content-Type"), ("Access-Control-Max-Age", "600"), ("Vary", "Origin")): self.send_header(k, v)
        self.end_headers()
    def do_GET(self): self._r(200, {"ok": True}) if self.path == "/health" else self._r(404, {"ok": False})
    def do_POST(self):
        if self.path != "/adesione": return self._r(404, {"ok": False})
        if self.headers.get("Origin", "") not in ORIGINI: return self._r(403, {"ok": False, "errore": "Origine non ammessa."})
        try:
            n = int(self.headers.get("Content-Length", "0"))
            if not 0 < n <= 20000: return self._r(413, {"ok": False, "errore": "Richiesta troppo grande."})
            dati = json.loads(self.rfile.read(n))
        except Exception: return self._r(400, {"ok": False, "errore": "Richiesta non valida."})
        # Caddy aggiunge l'indirizzo vero in X-Forwarded-For; ci si fida solo perché il servizio ascolta su 127.0.0.1
        ip = (self.headers.get("X-Forwarded-For", "") or self.client_address[0]).split(",")[0].strip()
        try: codice, corpo = elabora(dati, ip)
        except Exception as e: print("errore:", repr(e)[:200], flush=True); codice, corpo = 500, {"ok": False, "errore": "Errore nostro: scrivici nel gruppo Telegram."}
        self._r(codice, corpo)


def prova_invio():
    """Prova a secco senza rete: controlla le regole e il percorso completo, scrivendo in una cartella temporanea di lavoro/."""
    global PROVA, TEMPO_MINIMO
    PROVA, TEMPO_MINIMO = True, 0
    base = {"tipo": "impresa", "nome": "Esempio Srl @qualcuno #12", "sito": "https://esempio.it", "email": "persona@esempio.it", "attivita": "Sviluppiamo e assistiamo software libero da dieci anni.",
            "soluzioni": "Nextcloud", "categorie": "posta e collaborazione", "consenso": True, "prevalenza": True, "aperto": 0}
    casi = [("ok impresa", base, 200), ("ok associazione", {**base, "tipo": "associazione", "come": "Diffondiamo l'iniziativa tra i soci."}, 200),
            ("senza consenso", {**base, "consenso": False}, 400), ("email falsa", {**base, "email": "x"}, 400), ("sito falso", {**base, "sito": "javascript:1"}, 400),
            ("senza prevalenza", {**base, "prevalenza": False}, 400), ("tipo ignoto", {**base, "tipo": "altro"}, 400), ("campo trappola", {**base, "sito_web_2": "x"}, 200),
            ("troppo in fretta", {**base, "aperto": time.time() * 1000}, 429)]
    for nome, d, atteso in casi:
        TEMPO_MINIMO = 4 if nome == "troppo in fretta" else 0
        c, corpo = elabora(d, "198.51.100.7"); print("OK " if c == atteso else "XX ", nome, c, corpo)
    print("neutro:", repr(neutro("@qualcuno #12")))
    TEMPO_MINIMO = 0
    for i in range(7): c, _ = elabora(base, "198.51.100.9")
    print("limite orario (atteso 429 dopo 5):", c)


if __name__ == "__main__":
    if "--prova-invio" in sys.argv:
        DIR = ROOT / "lavoro" / "prova-adesioni"; ARCHIVIO = DIR / "adesioni.jsonl"; prova_invio(); sys.exit()
    DIR.mkdir(mode=0o700, parents=True, exist_ok=True)
    print(f"adesioni: in ascolto su 127.0.0.1:{PORTA}{' (a secco)' if PROVA else ''}", flush=True)
    ThreadingHTTPServer(("127.0.0.1", PORTA), H).serve_forever()
