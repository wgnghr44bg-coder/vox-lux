"""Online-melder (eigenaar 28 nov 2026: "ik wil alleen via ntfy weten wanneer er een video online staat, van elke van de 3 kanalen").

Alle andere ntfy-berichten staan uit ("stil": true in ~/.swan-ntfy.json). Dit is het enige bericht dat nog komt:
zodra een video of Short op Market Doodle, BlackswanVault of Sleep Archives openbaar staat, één melding met
kanaal, titel en link. Taakplanner "Online-melder" draait dit elke 15 minuten (pythonw, kost niets).
Al gemelde video's staan in ~/.online-melder.json. Bij de eerste keer worden de bestaande video's alleen onthouden.

  python tools/online_melder.py           # kijken en melden
  python tools/online_melder.py --droog   # alleen laten zien
"""
import json, os, sys, datetime as dt
from pathlib import Path
import requests

KANALEN = [("Market Doodle", "YT_REFRESH_TOKEN_ALTERAQON"), ("BlackswanVault", "YT_WHATIF_REFRESH_TOKEN"),
           ("Sleep Archives", "YT_REFRESH_TOKEN"),
           ("Odd Little Towns", "file:.yt-oddtowns.json"),   # 4e kanaal (eigenaar 29 nov), token staat in een bestand
           ("How Is That Possible?", "file:.yt-altena.json"),   # 5e kanaal (eigenaar 1 dec), was Geldverhaal
           ("History Was Rough", "file:.yt-historyrough.json"),
           ("Old Night Sleep", "file:.yt-oldnightsleep.json")]   # 7e kanaal (eigenaar 15 dec), slaapgeluid   # 6e kanaal (eigenaar 7 dec), was Glow Tunnel ASMR
STAAT = Path.home() / ".online-melder.json"
API = "https://www.googleapis.com/youtube/v3"


def token(env):
    r = requests.post("https://oauth2.googleapis.com/token", data={
        "client_id": os.environ["YT_CLIENT_ID"], "client_secret": os.environ["YT_CLIENT_SECRET"],
        "refresh_token": (json.loads((Path.home() / env[5:]).read_text())["refresh_token"] if env.startswith("file:")
                          else os.environ[env]), "grant_type": "refresh_token"}, timeout=60)
    r.raise_for_status(); return r.json()["access_token"]


def openbaar(env):
    H = {"Authorization": "Bearer " + token(env)}
    ch = requests.get(f"{API}/channels", params={"part": "contentDetails,snippet", "mine": "true"}, headers=H, timeout=60).json()["items"][0]
    up = ch["contentDetails"]["relatedPlaylists"]["uploads"]
    ids = [i["contentDetails"]["videoId"] for i in requests.get(f"{API}/playlistItems", params={
        "part": "contentDetails", "playlistId": up, "maxResults": 15}, headers=H, timeout=60).json().get("items", [])]
    if not ids: return ch["snippet"]["title"], []
    vs = requests.get(f"{API}/videos", params={"part": "snippet,status,contentDetails", "id": ",".join(ids)}, headers=H, timeout=60).json().get("items", [])
    return ch["snippet"]["title"], [v for v in vs if v["status"]["privacyStatus"] == "public"]


def stuur(titel, tekst, link):
    topic = json.loads((Path.home() / ".swan-ntfy.json").read_text())["topic"]   # bewust NIET "stil": dit bericht wil de eigenaar wel
    return requests.post(f"https://ntfy.sh/{topic}", params={"title": titel, "message": tekst, "tags": "tv", "click": link},
                         timeout=30).status_code


def main():
    droog = "--droog" in sys.argv
    eerste = not STAAT.exists()
    gezien = set(json.loads(STAAT.read_text())) if not eerste else set()
    for naam, env in KANALEN:
        try:
            kanaal, vs = openbaar(env)
        except Exception as e:
            print(naam, "fout:", e); continue
        for v in vs:
            vid = v["id"]
            if vid in gezien: continue
            gezien.add(vid)
            if eerste: continue
            # alleen echt nieuwe video's melden (2 dec: na verwijderen schoof een oude video in de lijst en werd hij gemeld)
            import datetime as _dt
            pub = _dt.datetime.fromisoformat(v["snippet"]["publishedAt"].replace("Z", "+00:00"))
            if (_dt.datetime.now(_dt.timezone.utc) - pub).total_seconds() > 2 * 86400: continue
            import re
            d = v["contentDetails"]["duration"]; sec = sum(int(n) * {"H": 3600, "M": 60, "S": 1}[u] for n, u in re.findall(r"(\d+)([HMS])", d))
            short = sec <= 180
            soort = "Short" if short else "Video"
            link = f"https://youtu.be/{vid}"
            print("ONLINE", kanaal, soort, v["snippet"]["title"], link)
            if not droog:
                stuur(f"{kanaal}: {soort} staat online", f"{v['snippet']['title']}\n{link}", link)
    if not droog: STAAT.write_text(json.dumps(sorted(gezien)))
    if eerste: print("eerste keer: bestaande video's onthouden, niets gemeld")


if __name__ == "__main__":
    main()
