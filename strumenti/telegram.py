"""Telegram di Preferiamo Software Libero: profilo del bot, grafica e testi del gruppo o canale, messaggio fissato (#2, #13).
Segreti fuori da git: ~/.config/preferiamosoftwarelibero-bot/token (600) ed env (CHAT_ID=...). Lo stato (id del messaggio
fissato, ultimi rendiconti) sta in state.json nella stessa cartella. Il rendiconto periodico NON ha un registro suo: legge
le sintesi che il registro dell'Osservatorio scrive già per il contesto «preferiamo-software-libero» (data/registro/ di
mxmap-it/osservatorio-nazionale-sovranita-digitale), così niente quarta copia del codice e niente seconda chiamata al modello.
    python3 strumenti/telegram.py bot      # nome, descrizioni e foto del bot
    python3 strumenti/telegram.py chats    # gruppi e canali visti dal bot (per trovare CHAT_ID)
    python3 strumenti/telegram.py setup    # titolo, descrizione e foto del gruppo/canale, link d'invito (lo stampa)
    python3 strumenti/telegram.py pin      # pubblica o aggiorna il messaggio fissato (comunicazione/telegram-messaggio-fissato.html)
    python3 strumenti/telegram.py pin nuovo  # messaggio nuovo con la locandina sopra il testo; lo fissa e toglie il vecchio (#27)
    python3 strumenti/telegram.py voci [--prova]        # ogni voce nuova del registro nel gruppo: SPENTO dal 21/12/2026 (D-17), le voci vanno solo su @osservatoriops
    python3 strumenti/telegram.py rendiconto [--prova]  # il lunedì: sintesi della settimana precedente
Le voci si postano una volta sola (state.json: voci_postate); al primo giro si recuperano tutte quelle dal 14/12/2026.
Cron (richieste di Fabio del 14/12/2026; il registro dell'Osservatorio gira alle :15):
    (spento il 21/12/2026, D-17 — #30) 40 * * * * /usr/bin/python3 /home/ubuntu/progetti/preferiamo-software-libero/strumenti/telegram.py voci >> /home/ubuntu/.config/preferiamosoftwarelibero-bot/log 2>&1
    45 8 * * 1 /usr/bin/python3 /home/ubuntu/progetti/preferiamo-software-libero/strumenti/telegram.py rendiconto >> /home/ubuntu/.config/preferiamosoftwarelibero-bot/log 2>&1
Testi: docs/brand/index.md («Testi pronti per Telegram»). Grafica: docs/brand/png/."""
import datetime as dt, html, json, os, re, subprocess, sys, time, urllib.request
from zoneinfo import ZoneInfo
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
CFG = Path.home() / ".config" / "preferiamosoftwarelibero-bot"
TOKEN = (CFG / "token").read_text().strip()
ENV = dict(l.split("=", 1) for l in (CFG / "env").read_text().splitlines() if "=" in l) if (CFG / "env").exists() else {}
STATE, PNG = CFG / "state.json", ROOT / "docs" / "brand" / "png"
CONTESTO, OSS = "preferiamo-software-libero", "https://osservatorio.mxmap.it"
REGISTRO = "https://raw.githubusercontent.com/mxmap-it/osservatorio-nazionale-sovranita-digitale/main/data/registro/"
LOCANDINA = "https://preferiamosoftwarelibero.it/assets/og.png?v=3"  # anteprima social, la stessa di _layouts/default.html (#25)
BRAND = (ROOT / "docs" / "brand" / "index.md").read_text()

def testo(etichetta):  # citazione «> ...» sotto l'etichetta in docs/brand/index.md
    return re.search(r"\*\*" + re.escape(etichetta) + r"[^*]*\*\*\n> (.+)", BRAND).group(1).strip()

def api(metodo, dati=None, file=None):
    url = f"https://api.telegram.org/bot{TOKEN}/{metodo}"
    if file:  # multipart con curl: i valori arrivano da file del repository, non dall'esterno
        args = ["curl", "-s", url]
        for k, v in (dati or {}).items(): args += ["--form-string", f"{k}={v}"]
        for k, v in file.items(): args += ["-F", f"{k}=@{v}"]
        return json.loads(subprocess.run(args, capture_output=True, text=True).stdout)
    req = urllib.request.Request(url, json.dumps(dati or {}).encode(), {"Content-Type": "application/json"})
    try: return json.load(urllib.request.urlopen(req, timeout=60))
    except urllib.error.HTTPError as e: return json.loads(e.read())

def chat(): return ENV.get("CHAT_ID") or sys.exit(f"manca CHAT_ID in {CFG}/env (vedi: telegram.py chats)")
def esito(nome, r): print(nome, "ok" if r.get("ok") else r.get("description"))

def cmd_bot():
    esito("nome", api("setMyName", {"name": "Preferiamo Software Libero Bot"}))
    esito("descrizione", api("setMyDescription", {"description": testo("Descrizione del bot") + "\n\nSito: https://preferiamosoftwarelibero.it/"}))
    esito("informazioni", api("setMyShortDescription", {"short_description": testo("Informazioni brevi")}))
    esito("foto", api("setMyProfilePhoto", {"photo": json.dumps({"type": "static", "photo": "attach://p"})}, {"p": PNG / "avatar-bot-640.png"}))

def cmd_chats():
    for u in api("getUpdates", {"allowed_updates": ["message", "my_chat_member", "channel_post"]}).get("result", []):
        for k in ("message", "my_chat_member", "channel_post"):
            if u.get(k): c = u[k]["chat"]; print(c["id"], c["type"], c.get("title"))

def cmd_setup():
    c = chat()
    esito("titolo", api("setChatTitle", {"chat_id": c, "title": "Preferiamo Software Libero"}))
    esito("descrizione", api("setChatDescription", {"chat_id": c, "description": testo("Descrizione del gruppo")}))
    esito("foto", api("setChatPhoto", {"chat_id": c}, {"photo": PNG / "avatar-canale-640.png"}))
    r = api("createChatInviteLink", {"chat_id": c, "name": "sito"}); print("invito:", r.get("result", {}).get("invite_link"))

def cmd_pin():
    c = chat(); s = json.loads(STATE.read_text()) if STATE.exists() else {}
    msg = {"chat_id": c, "text": (ROOT / "comunicazione" / "telegram-messaggio-fissato.html").read_text().strip(), "parse_mode": "HTML",
           "link_preview_options": {"url": LOCANDINA, "prefer_large_media": True, "show_above_text": True}}
    vecchio = s.get("fissato") if "nuovo" in sys.argv[2:] else None
    if s.get("fissato") and not vecchio:
        r = api("editMessageText", {**msg, "message_id": s["fissato"]})
        if r.get("ok") or "not modified" in str(r.get("description")): print("messaggio fissato aggiornato"); return
    r = api("sendMessage", msg)
    if not r.get("ok"): sys.exit(r.get("description"))
    s["fissato"] = r["result"]["message_id"]; STATE.write_text(json.dumps(s)); os.chmod(STATE, 0o600)
    esito("fissato", api("pinChatMessage", {"chat_id": c, "message_id": s["fissato"], "disable_notification": True}))
    if vecchio: esito("vecchio tolto dai fissati", api("unpinChatMessage", {"chat_id": c, "message_id": vecchio}))

def registro(percorso):
    try: return json.load(urllib.request.urlopen(REGISTRO + percorso, timeout=60))
    except urllib.error.HTTPError: return None

def data_it(g):
    x = dt.date.fromisoformat(g)
    return f"{x.day} " + "gennaio febbraio marzo aprile maggio giugno luglio agosto settembre ottobre novembre dicembre".split()[x.month - 1]

def link_voce(v):
    out = [f'<a href="https://github.com/{i.split("#")[0]}/issues/{i.split("#")[1]}">#{i.split("#")[1]}</a>' for i in v["issue"][:2]]
    if v["commit"]: r, sha = v["commit"][-1].split("@"); out.append(f'<a href="https://github.com/{r}/commit/{sha}">commit</a>')
    return " · ".join(out)

def testo_giorno(g):
    voci = [v for v in (registro(f"giorni/{g}.json") or {}).get("voci", []) if v["contesto"] == CONTESTO]
    if not voci: return None
    righe = [f"📋 <b>Preferiamo Software Libero — attività del {data_it(g)}</b>"]
    for v in voci[:6]:  # un messaggio Telegram ha al massimo 4096 caratteri
        lk = link_voce(v)
        righe.append(f"\n• <b>{html.escape(v['titolo']['it'], quote=False)}</b> — {html.escape(v['sintesi']['it'], quote=False)}" + (f"\n  {lk}" if lk else ""))
    righe.append(f'\n📚 <a href="{OSS}/registro/#g-{g}">Registro dell\'Osservatorio</a> · <a href="https://preferiamosoftwarelibero.it/roadmap.html">Roadmap</a>')
    return "\n".join(righe)

def testo_settimana(sett):
    s = registro(f"settimane/{sett}.json")
    punti = [p for p in (s or {}).get("punti", []) if p["contesto"] == CONTESTO]
    if not punti: return None
    righe = [f"🗓️ <b>Preferiamo Software Libero — settimana dal {data_it(s['dal'])} al {data_it(s['al'])}</b>", "", html.escape(punti[0]["testo"]["it"], quote=False)]
    righe.append(f'\n📚 <a href="{OSS}/registro/#s-{sett}">Tutte le voci della settimana</a> · <a href="https://preferiamosoftwarelibero.it/roadmap.html">Roadmap</a>')
    return "\n".join(righe)

INIZIO_CONTESTO = dt.date(2026, 12, 14)
TIPI = {"pubblicazione": "Pubblicazione", "dati": "Dati", "analisi": "Analisi", "sviluppo": "Sviluppo", "bugfix": "Correzione",
        "metodo": "Metodo", "infrastruttura": "Infrastruttura", "documentazione": "Documentazione"}


def testo_voce(v):  # stesso formato dei post «live» di @osservatoriops
    lk = link_voce(v)
    return (f"🤝 <b>Preferiamo Software Libero</b> · {TIPI.get(v['tipo'], v['tipo'])}\n<b>{html.escape(v['titolo']['it'], quote=False)}</b>\n"
            f"{html.escape(v['sintesi']['it'], quote=False)}" + (f"\n{lk}" if lk else ""))


def cmd_voci():
    prova = "--prova" in sys.argv
    s = json.loads(STATE.read_text()) if STATE.exists() else {}
    postate = set(s.get("voci_postate", []))
    oggi = dt.datetime.now(ZoneInfo("Europe/Rome")).date()
    g = max(INIZIO_CONTESTO, oggi - dt.timedelta(days=7))
    while g <= oggi:
        for v in (registro(f"giorni/{g.isoformat()}.json") or {}).get("voci", []):
            if v["contesto"] != CONTESTO or v["id"] in postate:
                continue
            if prova:
                print(testo_voce(v), "\n"); continue
            r = api("sendMessage", {"chat_id": chat(), "text": testo_voce(v), "parse_mode": "HTML", "link_preview_options": {"is_disabled": True}})
            esito(v["id"], r)
            if not r.get("ok"):
                return
            postate.add(v["id"]); s["voci_postate"] = sorted(postate)
            STATE.write_text(json.dumps(s)); os.chmod(STATE, 0o600)
            time.sleep(2)
        g += dt.timedelta(days=1)


def cmd_rendiconto():
    prova = "--prova" in sys.argv
    oggi = dt.datetime.now(ZoneInfo("Europe/Rome")).date()
    ieri = (oggi - dt.timedelta(days=1)).isoformat()
    sett = "%d-W%02d" % (oggi - dt.timedelta(days=7)).isocalendar()[:2]
    s = json.loads(STATE.read_text()) if STATE.exists() else {}
    da_fare = [("settimana", sett, testo_settimana(sett))] if oggi.weekday() == 0 else []  # le voci del giorno le posta «voci»
    for tipo, chiave, testo in da_fare:
        if not testo or s.get(tipo) == chiave:
            print(tipo, chiave, "nessuna attività" if not testo else "già pubblicato"); continue
        if prova: print(testo); continue
        r = api("sendMessage", {"chat_id": chat(), "text": testo, "parse_mode": "HTML", "link_preview_options": {"is_disabled": True}})
        esito(f"{tipo} {chiave}", r)
        if r.get("ok"): s[tipo] = chiave; STATE.write_text(json.dumps(s)); os.chmod(STATE, 0o600)

if __name__ == "__main__":
    {"bot": cmd_bot, "chats": cmd_chats, "setup": cmd_setup, "pin": cmd_pin, "rendiconto": cmd_rendiconto, "voci": cmd_voci}.get(sys.argv[1] if len(sys.argv) > 1 else "", lambda: print(__doc__))()
