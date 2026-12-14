"""Gerelateerde video bij Shorts (eigenaar 5 dec 2026: "gerelateerde video's aanpassen bij elke short ... als het hetzelfde onderwerp is lijkt me dat beter").

Zoekt per Short de lange video van HETZELFDE kanaal die het best bij het onderwerp past (woorden in titel, tags en
beschrijving). Past er niets (score 0), dan de lange video met de meeste weergaven. Het instellen zelf kan niet via de API:
dat gebeurt in YouTube Studio (Claude in Chrome): Content > Shorts > Short > Gerelateerde video > kiezen > Opslaan.

  python tools/gerelateerd.py kies <kanaal> "<titel + onderwerp van de short>"   top 3 lange video's met score
  python tools/gerelateerd.py open <kanaal> [--dagen 60]                         shorts zonder gerelateerde video + beste keuze
  python tools/gerelateerd.py gezet <short-id> <lange-id>                        noteren dat het in Studio is ingesteld

kanaal: doodle | swan | towns | how | sleep
"""
import json, os, re, sys
from datetime import datetime, timedelta, timezone
from pathlib import Path
import requests

KLAAR = Path(__file__).resolve().parent.parent / "kanalen" / "GERELATEERD.json"
API = "https://www.googleapis.com/youtube/v3"
STOP = set("what when where which with from that this your have will would could about into than then them they their there "
           "just like over only very more most every everyone nobody town where while after before does each make made "
           "the and for why how who its his her but not are was had has did one all out new now back here year day "
           "billion trillion million dollar money".split())


def token(kanaal):
    env = {"doodle": "YT_REFRESH_TOKEN_ALTERAQON", "swan": "YT_WHATIF_REFRESH_TOKEN", "sleep": "YT_REFRESH_TOKEN"}
    bestand = {"towns": ".yt-oddtowns.json", "how": ".yt-altena.json", "history": ".yt-historyrough.json"}
    if kanaal in env:
        refresh = os.environ.get(env[kanaal])
    elif kanaal in bestand:
        refresh = json.loads((Path.home() / bestand[kanaal]).read_text())["refresh_token"]
    else:
        sys.exit(f"onbekend kanaal {kanaal} (doodle|swan|towns|how|sleep)")
    r = requests.post("https://oauth2.googleapis.com/token", data={
        "client_id": os.environ["YT_CLIENT_ID"], "client_secret": os.environ["YT_CLIENT_SECRET"],
        "refresh_token": refresh, "grant_type": "refresh_token"}, timeout=60)
    r.raise_for_status()
    return r.json()["access_token"]


def seconden(iso):
    m = re.match(r"P(?:(\d+)D)?T?(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?", iso or "")
    d, h, mi, s = (int(x or 0) for x in m.groups()) if m else (0, 0, 0, 0)
    return d * 86400 + h * 3600 + mi * 60 + s


def video_s(kanaal):
    tk = token(kanaal); kop = {"Authorization": f"Bearer {tk}"}
    up = requests.get(f"{API}/channels", params={"part": "contentDetails", "mine": "true"}, headers=kop, timeout=60).json()
    lijst = up["items"][0]["contentDetails"]["relatedPlaylists"]["uploads"]
    ids, pagina = [], None
    while len(ids) < 300:
        p = {"part": "contentDetails", "playlistId": lijst, "maxResults": 50}
        if pagina: p["pageToken"] = pagina
        j = requests.get(f"{API}/playlistItems", params=p, headers=kop, timeout=60).json()
        ids += [i["contentDetails"]["videoId"] for i in j.get("items", [])]
        pagina = j.get("nextPageToken")
        if not pagina: break
    uit = []
    for i in range(0, len(ids), 50):
        j = requests.get(f"{API}/videos", params={"part": "snippet,contentDetails,status,statistics", "id": ",".join(ids[i:i + 50])},
                         headers=kop, timeout=60).json()
        for v in j.get("items", []):
            sn, st = v["snippet"], v["status"]
            uit.append({"id": v["id"], "titel": sn["title"], "tekst": " ".join([sn["title"], " ".join(sn.get("tags", [])), sn.get("description", "")[:400]]),
                        "lengte": seconden(v["contentDetails"].get("duration")), "openbaar": st.get("privacyStatus") == "public", "ingepland": bool(st.get("publishAt")),
                        "datum": sn.get("publishedAt", ""), "views": int(v.get("statistics", {}).get("viewCount", 0))})
    return uit


def stam(w):
    for eind in ("ing", "ed", "s"):
        if w.endswith(eind) and len(w) - len(eind) >= 3: return w[:-len(eind)]
    return w


def woorden(t):
    return {stam(w) for w in re.findall(r"[a-z0-9]+", t.lower()) if (len(w) >= 3 or w.isdigit()) and w not in STOP}


def score(w, v):
    return 2 * len(w & woorden(v["titel"])) + len(w & woorden(v["tekst"]))


def kies(onderwerp, lang):
    w = woorden(onderwerp)
    rang = sorted(lang, key=lambda v: (score(w, v), v["views"]), reverse=True)
    return [(score(w, v), v) for v in rang]


def is_short(vid):
    # /shorts/<id> blijft een Short; een gewone video wordt doorgestuurd naar /watch (lengte alleen zegt het niet: 2:37 kan liggend zijn)
    try:
        r = requests.head(f"https://www.youtube.com/shorts/{vid}", allow_redirects=False, timeout=20)
        return r.status_code == 200
    except requests.RequestException:
        return None


def lange(alles):
    # lange video = geen Short; openbaar of ingepland (ingepland staat in Studio ook al in de keuzelijst)
    return [v for v in alles if (v["openbaar"] or v.get("ingepland")) and (v["lengte"] > 180 or is_short(v["id"]) is False)]


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    if len(sys.argv) < 3: sys.exit(__doc__)
    cmd = sys.argv[1]
    klaar = json.loads(KLAAR.read_text(encoding="utf-8")) if KLAAR.exists() else {}
    if cmd == "gezet":
        klaar[sys.argv[2]] = {"lang": sys.argv[3], "op": datetime.now().strftime("%Y-%m-%d %H:%M")}
        KLAAR.write_text(json.dumps(klaar, indent=1, ensure_ascii=False), encoding="utf-8"); print("genoteerd"); return
    kanaal = sys.argv[2]; alles = video_s(kanaal); lang = lange(alles)
    if not lang:
        print(f"GEEN LANGE VIDEO op {kanaal}: gerelateerde video overslaan (komt in de Studio-ronde zodra er een lange video is)"); return
    if cmd == "kies":
        for score, v in kies(sys.argv[3], lang)[:3]:
            print(f"{score}  {v['id']}  {v['titel']}  ({v['views']} views)")
        if kies(sys.argv[3], lang)[0][0] == 0:
            print("(geen woord gemeen: kies de lange video die inhoudelijk het dichtst bij ligt, anders de bovenste = meeste views)")
    elif cmd == "open":
        dagen = int(sys.argv[sys.argv.index("--dagen") + 1]) if "--dagen" in sys.argv else 60
        grens = (datetime.now(timezone.utc) - timedelta(days=dagen)).isoformat()
        for s in [v for v in alles if v["lengte"] <= 180 and v["datum"] >= grens and v["id"] not in klaar and is_short(v["id"])]:
            score, best = kies(s["titel"], lang)[0]
            print(f"{s['id']}  {s['titel']}  ->  {best['id']}  {best['titel']}  (score {score})")


if __name__ == "__main__":
    main()
