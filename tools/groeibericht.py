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
           ("How Is That Possible?", "file:.yt-altena.json"),
           ("History Was Rough", "file:.yt-historyrough.json")]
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


def monetisatie(bron):
    """Kijkuren lange video's (12 mnd en laatste 28 d; Shorts tellen niet mee) + prognose tot 4.000 uur (eigenaar 1 dec: eerst gemonetiseerd)."""
    H = {"Authorization": "Bearer " + token(bron)}; e = dt.date.today() - dt.timedelta(days=1)
    def uren(start):
        r = requests.get("https://youtubeanalytics.googleapis.com/v2/reports", headers=H, timeout=60, params={"ids": "channel==MINE",
                         "startDate": start.isoformat(), "endDate": e.isoformat(), "dimensions": "creatorContentType", "metrics": "estimatedMinutesWatched"}).json()
        return sum(x[1] for x in r.get("rows", []) if x[0].lower() != "shorts") / 60
    jaar, m28 = uren(e - dt.timedelta(days=364)), uren(e - dt.timedelta(days=27))
    r = requests.get("https://youtubeanalytics.googleapis.com/v2/reports", headers=H, timeout=60, params={"ids": "channel==MINE",
                     "startDate": (e - dt.timedelta(days=89)).isoformat(), "endDate": e.isoformat(), "dimensions": "creatorContentType", "metrics": "views"}).json()
    sv = sum(x[1] for x in r.get("rows", []) if x[0].lower() == "shorts")
    kort = f"; shorts 90 d {sv:,}/10 mln".replace(",", ".")
    if jaar >= 4000: return f"{jaar:.0f}/4000 u: kijkuren-eis gehaald" + kort
    weken = (4000 - jaar) / (m28 / 4) if m28 > 0 else None
    return f"{jaar:.0f}/4000 u lang (+{m28:.0f} u in 28 d" + (f", 4.000 u over ±{weken:.0f} weken bij dit tempo)" if weken and weken <= 156 else ", bij dit tempo nog jaren)" if weken else ", nog geen tempo)") + kort


ADVIES = {"Market Doodle": "kanalen/marketdoodle", "BlackswanVault": "kanalen/blackswanvault", "Sleep Archives": "stories",
          "Odd Little Towns": "kanalen/oddlittletowns", "How Is That Possible?": "kanalen/geldverhaal",
          "History Was Rough": "kanalen/historywasrough"}
KORT = {"Market Doodle": "Market Doodle", "BlackswanVault": "BlackswanVault", "Sleep Archives": "Sleep Archives",
        "Odd Little Towns": "Odd Little Towns", "How Is That Possible?": "How", "History Was Rough": "History Was Rough"}


def plan(naam):
    """De regel '**Plan nu:** ...' uit STUDIO-ADVIES.md (eigenaar 3 dec: 'er staat niet bij wat er gaat gebeuren')."""
    try:
        t = (HIER.parent / ADVIES[naam] / "STUDIO-ADVIES.md").read_text(encoding="utf-8")
        m = re.search(r"\*\*Plan nu:\*\*\s*(.+)", t)
        return m.group(1).strip() if m else "nog geen plan (Studio-ronde maandag)"
    except Exception:
        return "nog geen plan"


def video_s(bron):
    """Alle video's van het kanaal met views (Data API; actueler dan de kanaalteller)."""
    H = {"Authorization": "Bearer " + token(bron)}
    up = requests.get("https://www.googleapis.com/youtube/v3/channels", params={"part": "contentDetails,statistics", "mine": "true"},
                      headers=H, timeout=60).json()["items"][0]
    ids, tok = [], None
    while True:
        r = requests.get("https://www.googleapis.com/youtube/v3/playlistItems", headers=H, timeout=60, params={"part": "contentDetails",
                         "playlistId": up["contentDetails"]["relatedPlaylists"]["uploads"], "maxResults": 50, **({"pageToken": tok} if tok else {})}).json()
        ids += [x["contentDetails"]["videoId"] for x in r.get("items", [])]
        tok = r.get("nextPageToken")
        if not tok or len(ids) >= 200: break
    vids = []
    for k in range(0, len(ids), 50):
        for v in requests.get("https://www.googleapis.com/youtube/v3/videos", headers=H, timeout=60,
                              params={"part": "snippet,statistics,status", "id": ",".join(ids[k:k + 50])}).json().get("items", []):
            if v["status"]["privacyStatus"] == "public":
                vids.append((v["snippet"]["publishedAt"], v["snippet"]["title"], int(v["statistics"].get("viewCount", 0))))
    return int(up["statistics"].get("subscriberCount", 0)), vids


def kijkuren(bron):
    """Kijkuren lange video's in 12 maanden (Shorts tellen niet mee voor de 4.000 uur)."""
    H = {"Authorization": "Bearer " + token(bron)}; e = dt.date.today() - dt.timedelta(days=1)
    r = requests.get("https://youtubeanalytics.googleapis.com/v2/reports", headers=H, timeout=60, params={"ids": "channel==MINE",
                     "startDate": (e - dt.timedelta(days=364)).isoformat(), "endDate": e.isoformat(), "dimensions": "creatorContentType",
                     "metrics": "estimatedMinutesWatched"}).json()
    return sum(x[1] for x in r.get("rows", []) if x[0].lower() != "shorts") / 60


def n(x):
    return f"{x:,}".replace(",", ".")


def main():
    vorig = json.loads(STAAT.read_text(encoding="utf-8")) if STAAT.exists() else {}
    vd = vorig.get("datum", "")
    nu, blokken, rang = {}, [], []
    grens = (dt.datetime.now(dt.timezone.utc).replace(tzinfo=None) - dt.timedelta(days=7)).isoformat()
    for naam, bron in KANALEN:
        try:
            ab, vids = video_s(bron)
        except Exception as e:
            blokken.append(f"⚠️ {KORT[naam]}: niet te meten ({type(e).__name__})"); continue
        w = sum(v[2] for v in vids)
        nu[naam] = [ab, w]
        v0 = vorig.get("stand", {}).get(naam, [None, None])
        dab = f" ({ab - v0[0]:+d})" if v0[0] is not None else ""
        dw = w - v0[1] if v0[1] is not None else None
        week = [v for v in vids if v[0] >= grens]
        beste = max(week, key=lambda v: v[2]) if week else None
        try: uur = f"{kijkuren(bron):.0f}"
        except Exception: uur = "?"
        r = [f"▶ {KORT[naam]}",
             f"Abonnees: {ab}{dab}  ·  Views erbij: {('+' + n(dw)) if dw is not None else 'eerste meting'}",
             (f"Beste deze week: {beste[1][:45]} ({n(beste[2])})" if beste else "Deze week geen nieuwe video") + f"  ·  {len(week)} video's",
             f"Kijkuren lang: {uur}/4000",
             f"Plan: {plan(naam)}"]
        blokken.append("\n".join(r))
        rang.append((dw or 0, KORT[naam]))
    top = max(rang)[1] if rang else "?"
    kop = f"Sinds {vd}: grootste groei bij {top}." if vd else "Eerste meting."
    tekst = kop + "\n\n" + "\n\n".join(blokken)
    print(tekst)
    if "--droog" in sys.argv: return
    if "--nulpunt" in sys.argv:                          # alleen de stand opslaan (startpunt), geen bericht
        STAAT.write_text(json.dumps({"datum": dt.date.today().isoformat(), "stand": nu}), encoding="utf-8"); return
    online_melder.stuur("Groei (donderdag)", tekst, "https://studio.youtube.com")
    STAAT.write_text(json.dumps({"datum": dt.date.today().isoformat(), "stand": nu}), encoding="utf-8")


if __name__ == "__main__":
    main()
