"""Groeibericht op donderdag (eigenaar 1 dec 2026: "doe maar maandag en donderdag").
Maandag stuurt de youtube-studio-ronde het groeibericht (met Studio-advies); donderdag stuurt dit script een kort tussenbericht:
per kanaal abonnees en weergaven nu, verschil met de nulmeting (kanalen/NULMETING-AUTOMAAT.md) en met de vorige meting (~/.groeibericht.json).
  python tools/groeibericht.py          -> meten + ntfy
  python tools/groeibericht.py --droog  -> alleen tonen
"""
import json, os, re, sys, datetime as dt
from pathlib import Path
import requests

HIER = Path(__file__).resolve().parent
sys.path.insert(0, str(HIER))
import online_melder

KANALEN = [("Market Doodle", "YT_REFRESH_TOKEN_ALTERAQON"), ("BlackswanVault", "YT_WHATIF_REFRESH_TOKEN"),
           ("Sleep Archives", "YT_REFRESH_TOKEN"), ("Odd Little Towns", "file:.yt-oddtowns.json"),
           ("How Is That Possible?", "file:.yt-altena.json")]
STAAT = Path.home() / ".groeibericht.json"


def token(bron):
    rt = json.load(open(Path.home() / bron[5:]))["refresh_token"] if bron.startswith("file:") else os.environ[bron]
    r = requests.post("https://oauth2.googleapis.com/token", data={"client_id": os.environ["YT_CLIENT_ID"],
                      "client_secret": os.environ["YT_CLIENT_SECRET"], "refresh_token": rt, "grant_type": "refresh_token"}, timeout=60)
    return r.json()["access_token"]


def nulmeting():
    uit = {}
    for r in (HIER.parent / "kanalen/NULMETING-AUTOMAAT.md").read_text(encoding="utf-8").splitlines():
        c = [x.strip() for x in r.strip("|").split("|")]
        if len(c) >= 3 and c[1].isdigit():
            for naam, _ in KANALEN:
                if c[0].startswith(naam): uit[naam] = (int(c[1]), int(c[2]))
    return uit


def verschil(a, b):
    return f"{a - b:+d}" if b is not None else "nieuw"


def main():
    nul = nulmeting()
    vorig = json.loads(STAAT.read_text(encoding="utf-8")) if STAAT.exists() else {}
    nu, regels = {}, []
    for naam, bron in KANALEN:
        try:
            s = requests.get("https://www.googleapis.com/youtube/v3/channels", params={"part": "statistics", "mine": "true"},
                             headers={"Authorization": "Bearer " + token(bron)}, timeout=60).json()["items"][0]["statistics"]
            ab, w = int(s.get("subscriberCount", 0)), int(s.get("viewCount", 0))
        except Exception as e:
            regels.append(f"{naam}: niet te meten ({type(e).__name__})"); continue
        nu[naam] = [ab, w]
        n0 = nul.get(naam, (None, None)); v = vorig.get("stand", {}).get(naam, [None, None])
        ws = f"{w:,}".replace(",", ".")
        regels.append(f"{naam}: {ab} abonnees ({verschil(ab, n0[0])} sinds start / {verschil(ab, v[0])} sinds vorige), "
                      f"{ws} weergaven ({verschil(w, n0[1])} / {verschil(w, v[1])})")
    tekst = "\n".join(regels) + (f"\n\nVorige meting: {vorig['datum']}" if vorig.get("datum") else "")
    print(tekst)
    if "--droog" in sys.argv: return
    if "--nulpunt" in sys.argv:                          # alleen de stand opslaan (startpunt), geen bericht
        STAAT.write_text(json.dumps({"datum": dt.date.today().isoformat(), "stand": nu}), encoding="utf-8"); return
    online_melder.stuur("Groei (donderdag)", tekst, "https://studio.youtube.com")
    STAAT.write_text(json.dumps({"datum": dt.date.today().isoformat(), "stand": nu}), encoding="utf-8")


if __name__ == "__main__":
    main()
