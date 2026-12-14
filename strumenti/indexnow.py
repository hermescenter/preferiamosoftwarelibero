"""Avvisa IndexNow (Bing, Yandex, Seznam, Naver, Yep) di tutte le pagine della sitemap pubblicata (#18).
Google non usa IndexNow: legge la sitemap inviata in Search Console.
    python3 strumenti/indexnow.py [--prova]     # dopo una pubblicazione; lo chiama anche strumenti/aggiorna_gare.sh
"""
import json, re, sys, urllib.error, urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CFG = (ROOT / "docs" / "_config.yml").read_text(encoding="utf-8")
SITO = re.search(r"^url:\s*(\S+)", CFG, re.M).group(1).rstrip("/")
CHIAVE = re.search(r'^indexnow:\s*"([0-9a-f]+)"', CFG, re.M).group(1)
UA = {"User-Agent": "preferiamosoftwarelibero-indexnow/0.1"}


def leggi(u):
    return urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=30).read().decode("utf-8")


def main():
    urls = sorted(set(re.findall(r"<loc>([^<]+)</loc>", leggi(f"{SITO}/sitemap.xml"))))
    print(len(urls), "indirizzi nella sitemap")
    if "--prova" in sys.argv:
        return
    if leggi(f"{SITO}/{CHIAVE}.txt").strip() != CHIAVE:
        sys.exit("file della chiave IndexNow non ancora pubblicato")
    corpo = json.dumps({"host": SITO.split("//")[1], "key": CHIAVE, "keyLocation": f"{SITO}/{CHIAVE}.txt", "urlList": urls}).encode()
    req = urllib.request.Request("https://api.indexnow.org/indexnow", data=corpo, headers={**UA, "Content-Type": "application/json; charset=utf-8"})
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            print("IndexNow HTTP", r.status)
    except urllib.error.HTTPError as e:
        print("IndexNow HTTP", e.code, e.read()[:200])
        sys.exit(0 if e.code in (200, 202) else 1)


if __name__ == "__main__":
    main()
