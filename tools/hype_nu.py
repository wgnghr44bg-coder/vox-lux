"""Hype van NU voor de 3 kanalen (eigenaar 10 dec 2026: "voor hype moet je zelf YouTube scannen en de grote kanalen zoeken
en de video's kijken die nu hard gaan, of logisch nadenken: als het bijvoorbeeld 25 dec is dat je iets met kerst maakt").

Elke dag 07:00 (Taakplanner "Hype nu", vóór de regisseur van 07:30). Alleen lezen, kost niets (±700 YouTube-quota).
Schrijft kanalen/HYPE-NU.md met drie delen:
  A. Wat gaat NU hard in onze niche (Market Doodle, Odd Little Towns, Sleep Archives): video's van de laatste 7 dagen,
     gesorteerd op weergaven per UUR, met kanaal + abonnees. Dit zijn de video's om te bekijken (titel, opbouw, eerste seconden).
  B. Waar praat iedereen over (YouTube Trending VS: alles, gaming, entertainment, film): de onderwerpen van deze week.
  C. Kalender komende 21 dagen (stories/kalender.json: feestdagen, films, jaardagen): wat logisch is om nu te maken.

  python tools/hype_nu.py [--droog]   (--droog = alleen tonen, niet schrijven)
"""
import datetime as dt
import json
import os
import re
import sys
from pathlib import Path

import requests

API = "https://www.googleapis.com/youtube/v3"
ROOT = Path(__file__).resolve().parent.parent
UIT = ROOT / "kanalen" / "HYPE-NU.md"

# zoekterm, soort (S = short <= 3 min, L = lang > 8 min), woorden waarvan er één in de titel moet staan
NICHES = {
    "Market Doodle": [("what if", "S", ["what if"]), ("what would happen if", "S", ["what if", "what would", "happen"])],
    "Odd Little Towns": [("in this town", "S", ["town"]), ("animated story short", "S", [])],
    "Sleep Archives": [("history for sleep", "L", ["sleep"]), ("sleep story history", "L", ["sleep"])],
}
TRENDING = [("Alles", None), ("Gaming", "20"), ("Entertainment", "24"), ("Film", "1")]


def token():
    r = requests.post("https://oauth2.googleapis.com/token", data={"client_id": os.environ["YT_CLIENT_ID"],
                      "client_secret": os.environ["YT_CLIENT_SECRET"], "refresh_token": os.environ["YT_REFRESH_TOKEN_ALTERAQON"],
                      "grant_type": "refresh_token"}, timeout=60)
    r.raise_for_status()
    return {"Authorization": "Bearer " + r.json()["access_token"]}


def sec(d):
    return sum(int(n) * {"D": 86400, "H": 3600, "M": 60, "S": 1}[u] for n, u in re.findall(r"(\d+)([DHMS])", d))


def get(H, pad, **p):
    r = requests.get(f"{API}/{pad}", params=p, headers=H, timeout=60)
    r.raise_for_status()
    return r.json()


def videos(H, ids):
    uit = []
    for i in range(0, len(ids), 50):
        uit += get(H, "videos", part="snippet,statistics,contentDetails", id=",".join(ids[i:i + 50]))["items"]
    return uit


def abonnees(H, cids):
    s = {}
    cids = list(set(cids))
    for i in range(0, len(cids), 50):
        for c in get(H, "channels", part="statistics", id=",".join(cids[i:i + 50]))["items"]:
            s[c["id"]] = int(c["statistics"].get("subscriberCount", 0))
    return s


def kort(n):
    return f"{n / 1e6:.1f}M" if n >= 1e6 else f"{n / 1e3:.0f}k" if n >= 1e3 else str(n)


def deel_a(H, nu):
    regels = ["## A. Wat gaat NU hard in onze niche (laatste 7 dagen, op weergaven per uur)", "",
              "Bekijk de bovenste video's: titel, eerste 2 seconden, opbouw. Neem het onderwerp/de hype over, nooit de inhoud.", ""]
    na = (nu - dt.timedelta(days=7)).strftime("%Y-%m-%dT%H:%M:%SZ")
    for kanaal, zoek in NICHES.items():
        gezien = {}
        for q, soort, woorden in zoek:
            r = get(H, "search", part="id", q=q, type="video", order="viewCount", publishedAfter=na, maxResults=25,
                    relevanceLanguage="en", regionCode="US")
            for v in videos(H, [i["id"]["videoId"] for i in r.get("items", [])]):
                t = v["snippet"]["title"]
                d = sec(v["contentDetails"]["duration"])
                if (soort == "S" and d > 180) or (soort == "L" and d < 480):
                    continue
                if woorden and not any(w in t.lower() for w in woorden):
                    continue
                uren = max(1.0, (nu - dt.datetime.fromisoformat(v["snippet"]["publishedAt"].replace("Z", "+00:00"))).total_seconds() / 3600)
                views = int(v["statistics"].get("viewCount", 0))
                gezien[v["id"]] = (views / uren, views, uren, t, v["snippet"]["channelTitle"], v["snippet"]["channelId"], d)
        top = sorted(gezien.items(), key=lambda x: -x[1][0])[:8]
        subs = abonnees(H, [x[1][5] for x in top]) if top else {}
        regels += [f"### {kanaal}", ""]
        if not top:
            regels += ["- (niets gevonden deze week)", ""]
            continue
        regels += ["| per uur | weergaven | leeftijd | kanaal (abonnees) | titel |", "|---|---|---|---|---|"]
        for vid, (pu, views, uren, t, kn, cid, d) in top:
            t = t.replace("|", "/")
            regels.append(f"| {kort(int(pu))} | {kort(views)} | {uren / 24:.1f} d | {kn} ({kort(subs.get(cid, 0))}) | [{t}](https://youtu.be/{vid}) |")
        regels.append("")
    return regels


def deel_b(H):
    regels = ["## B. Waar praat iedereen over (YouTube Trending VS)", "",
              "Zoek hier het onderwerp van deze week (game, film, serie, nieuws) en maak er onze eigen vorm van.", ""]
    for naam, cat in TRENDING:
        p = dict(part="snippet,statistics", chart="mostPopular", regionCode="US", maxResults=10)
        if cat:
            p["videoCategoryId"] = cat
        try:
            items = get(H, "videos", **p)["items"]
        except requests.HTTPError:
            continue
        regels.append(f"**{naam}:** " + " · ".join(
            f"{v['snippet']['title'][:70].replace('|', '/')} ({kort(int(v['statistics'].get('viewCount', 0)))})" for v in items))
        regels.append("")
    return regels


def deel_c(vandaag):
    regels = ["## C. Kalender komende 21 dagen (logisch nadenken: wat zoeken mensen rond deze datum?)", ""]
    k = json.loads((ROOT / "stories" / "kalender.json").read_text(encoding="utf-8"))
    punten = []
    for soort in ("feestdagen", "films", "gebeurtenissen"):
        for e in k.get(soort, []):
            d = e["datum"]
            try:
                datum = dt.date.fromisoformat(d) if len(d) == 10 else dt.date(vandaag.year, int(d[:2]), int(d[3:]))
                if len(d) != 10 and datum < vandaag:
                    datum = datum.replace(year=vandaag.year + 1)
            except ValueError:
                continue
            dagen = (datum - vandaag).days
            if 0 <= dagen <= 21:
                extra = f", {datum.year - e['jaar']} jaar geleden" if e.get("jaar") else ""
                punten.append((dagen, f"- **over {dagen} d** ({datum:%a %d %b}) {e['naam']}{extra} ({soort})"))
    regels += [p for _, p in sorted(punten)] or ["- niets bijzonders"]
    regels += ["", "Seizoen: kies ook wat bij de tijd van het jaar past (bv. december: kerst, cadeaus, sneeuw, oud en nieuw, Wrapped/jaaroverzicht).", ""]
    return regels


def main():
    nu = dt.datetime.now(dt.timezone.utc)
    H = token()
    regels = [f"# Hype nu - {dt.datetime.now():%Y-%m-%d %H:%M}", "",
              "Gemaakt door tools/hype_nu.py (elke dag 07:00). De regisseur, de Doodle- en de Towns-automaat kiezen hieruit; "
              "zet in de planning de reden: welke video (weergaven per uur) of welke datum.", ""]
    regels += deel_a(H, nu) + deel_b(H) + deel_c(dt.date.today())
    tekst = "\n".join(regels) + "\n"
    if "--droog" in sys.argv:
        print(tekst)
    else:
        UIT.write_text(tekst, encoding="utf-8")
        print(f"geschreven: {UIT} ({len(regels)} regels)")


if __name__ == "__main__":
    main()
