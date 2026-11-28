"""Tussenweg Market Doodle (eigenaar 28 nov 2026: "Ik ga voor de tussenweg ... seintje via ntfy als bericht").

Alles gaat automatisch: de video wordt gemaakt, door de poort gehaald en PRIVÉ geüpload met een geplande tijd
(publishAt). Een paar uur van tevoren krijgt de eigenaar een ntfy-bericht met de video (720p) en twee knoppen:
"Bekijk" en "Nee, niet plaatsen". Zegt hij niets, dan zet YouTube hem zelf op de geplande tijd openbaar.
Drukt hij op Nee, dan haalt `wacht` (Taakplanner, elke 5 min) de geplande tijd weg: de video blijft privé.

  python tools/doodle_seintje.py aankondig <videoId> <video-720.mp4> "Titel" [doodle|swan]   # na upload met --publish-at
  python tools/doodle_seintje.py wacht                                          # kijkt of er Nee is gedrukt
  python tools/doodle_seintje.py test                                           # proefbericht met knoppen

Kanaalnaam van ntfy staat alleen op de pc (~/.swan-ntfy.json); de Nee-knop stuurt naar <kanaal>-nee.
Geen privégegevens in de berichten. Token: YT_REFRESH_TOKEN_ALTERAQON (Market Doodle)."""
import datetime as dt, json, os, sys
from pathlib import Path
from zoneinfo import ZoneInfo
import requests

NL = ZoneInfo("Europe/Amsterdam")
STAAT = Path.home() / ".doodle-wacht.json"          # welke video's wachten op hun geplande tijd
KANALEN = {"doodle": ("Market Doodle", "YT_REFRESH_TOKEN_ALTERAQON", "Short"),
           "swan": ("BlackswanVault", "YT_WHATIF_REFRESH_TOKEN", "Video"),
           "sleep": ("Sleep Archives", "YT_REFRESH_TOKEN", "Slaapvideo")}   # 28 nov: alle drie automatisch   # 28 nov: BlackswanVault ook automatisch
KANAAL = "Market Doodle"
API = "https://www.googleapis.com/youtube/v3/videos"
LOG = Path(__file__).resolve().parent.parent / "kanalen" / "marketdoodle" / "AUTOMAAT-LOG.md"


def topic():
    return json.loads((Path.home() / ".swan-ntfy.json").read_text())["topic"]


def log(regel):
    with open(LOG, "a", encoding="utf-8") as f:
        f.write(f"- {dt.datetime.now(NL):%Y-%m-%d %H:%M} {regel}\n")


def staat():
    try: return json.loads(STAAT.read_text())
    except Exception: return {"wacht": {}, "gezien": []}


def bewaar(s):
    STAAT.write_text(json.dumps(s, indent=1))


def yt_token(k="doodle"):
    r = requests.post("https://oauth2.googleapis.com/token", data={
        "client_id": os.environ["YT_CLIENT_ID"], "client_secret": os.environ["YT_CLIENT_SECRET"],
        "refresh_token": os.environ[KANALEN[k][1]], "grant_type": "refresh_token"}, timeout=60)
    r.raise_for_status(); return r.json()["access_token"]


def video(tok, vid):
    r = requests.get(API, params={"part": "snippet,status", "id": vid},
                     headers={"Authorization": f"Bearer {tok}"}, timeout=60)
    r.raise_for_status(); it = r.json().get("items", [])
    return it[0] if it else None


def stuur(titel, tekst, acties="", bestand=None, tag="clapper"):
    """ntfy-bericht; met bestand gaat de video als bijlage mee (ntfy.sh: max 15 MB)."""
    # 28 nov 2026 avond (eigenaar: "alles automatisch zonder bericht"): ~/.swan-ntfy.json "stil": true = geen ntfy-berichten
    if json.loads((Path.home() / ".swan-ntfy.json").read_text()).get("stil"): return "stil"
    p = {"title": titel, "message": tekst, "tags": tag}
    if acties: p["actions"] = acties
    url = f"https://ntfy.sh/{topic()}"
    if bestand and Path(bestand).is_file() and Path(bestand).stat().st_size < 15_000_000:
        p["filename"] = Path(bestand).name
        with open(bestand, "rb") as f:
            r = requests.put(url, params=p, data=f, timeout=180)
    else:
        r = requests.post(url, params=p, timeout=30)
    return r.status_code


def knoppen(vid):
    return (f"view, Bekijk, https://youtu.be/{vid}; "
            f"http, Nee niet plaatsen, https://ntfy.sh/{topic()}-nee, method=POST, body=nee {vid}, clear=true")


def aankondig(vid, mp4, titel, k="doodle"):
    KANAAL, _, soort = KANALEN[k]
    tok = yt_token(k); v = video(tok, vid)
    if not v: sys.exit(f"video {vid} niet gevonden")
    kan, st = v["snippet"]["channelTitle"], v["status"]
    if kan != KANAAL: sys.exit(f"FOUT: video staat op '{kan}', niet op {KANAAL}")
    if st["privacyStatus"] != "private" or not st.get("publishAt"):
        sys.exit("FOUT: video moet privé zijn met een geplande tijd (upload met --publish-at)")
    if not st.get("containsSyntheticMedia"): sys.exit("FOUT: AI-label staat niet aan")
    tijd = dt.datetime.fromisoformat(st["publishAt"].replace("Z", "+00:00")).astimezone(NL)
    tekst = (f"{titel}\nGaat om {tijd:%H:%M} vanzelf online op {KANAAL} (YouTube).\n"
             f"Niet goed? Druk op 'Nee niet plaatsen', dan blijft hij privé.\n"
             f"TikTok: de video zit hierbij, die kun je zelf plaatsen.")
    code = stuur(f"{KANAAL}: {soort} klaar, om {tijd:%H:%M} online", tekst, knoppen(vid), mp4)
    s = staat(); s["wacht"][vid] = {"titel": titel, "publishAt": st["publishAt"], "kanaal": k}; bewaar(s)
    log(f"aangekondigd {vid} '{titel}' voor {tijd:%d-%m %H:%M} (ntfy {code})")
    print("ntfy", code)


def wacht():
    s = staat()
    if not s["wacht"]: return
    r = requests.get(f"https://ntfy.sh/{topic()}-nee/json", params={"poll": "1", "since": "48h"}, timeout=30)
    nee = set()
    for regel in r.text.splitlines():
        try: m = json.loads(regel)
        except Exception: continue
        if m.get("event") == "message" and m.get("id") not in s["gezien"]:
            delen = (m.get("message") or "").split()
            if len(delen) == 2 and delen[0].lower() == "nee": nee.add(delen[1])
            s["gezien"].append(m["id"])
    s["gezien"] = s["gezien"][-200:]
    for vid in list(s["wacht"]):
        info = s["wacht"][vid]; k = info.get("kanaal", "doodle"); KANAAL = KANALEN[k][0]
        if vid in nee:
            tok = yt_token(k); v = video(tok, vid)
            if v and v["snippet"]["channelTitle"] == KANAAL:
                st = v["status"]
                nieuw = {"privacyStatus": "private", "embeddable": st.get("embeddable", True),
                         "publicStatsViewable": st.get("publicStatsViewable", True),
                         "license": st.get("license", "youtube"), "selfDeclaredMadeForKids": False,
                         "containsSyntheticMedia": st.get("containsSyntheticMedia", True)}   # zonder publishAt = niet plaatsen
                u = requests.put(API, params={"part": "status"}, headers={"Authorization": f"Bearer {tok}"},
                                 json={"id": vid, "status": nieuw}, timeout=60)
                ok = u.ok and not video(tok, vid)["status"].get("publishAt")
                stuur("Tegengehouden" if ok else "Tegenhouden MISLUKT",
                      f"{info['titel']}\n" + ("Blijft privé, gaat niet online." if ok else
                      "Lukte niet! Zet hem zelf in YouTube Studio op privé."), tag="no_entry")
                log(f"NEE gedrukt voor {vid}: {'tegengehouden' if ok else 'MISLUKT ' + u.text[:200]}")
            del s["wacht"][vid]
        elif dt.datetime.fromisoformat(info["publishAt"].replace("Z", "+00:00")) < dt.datetime.now(dt.timezone.utc) - dt.timedelta(minutes=30):
            log(f"{vid} is op de geplande tijd online gegaan (geen Nee)")
            del s["wacht"][vid]
    bewaar(s)


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[:1] == ["aankondig"]: aankondig(a[1], a[2], a[3], a[4] if len(a) > 4 else "doodle")
    elif a[:1] == ["wacht"]: wacht()
    elif a[:1] == ["test"]:
        print(stuur("Proef: zo ziet het seintje eruit",
                    "Zo krijg je straks elke short vooraf. Druk gerust op 'Nee niet plaatsen' om de knop te testen; er gebeurt niets.",
                    f"view, Bekijk, https://youtube.com/@marketdoodle; http, Nee niet plaatsen, https://ntfy.sh/{topic()}-nee, method=POST, body=nee PROEF, clear=true"))
    else: print(__doc__)
