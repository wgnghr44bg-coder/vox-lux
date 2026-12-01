"""Vergelijk een zwakke video met de best lopende video's in dezelfde niche (eigenaar 1 dec 2026).
  python tools/vergelijk_niche.py "<zoekterm>" [--short|--lang] [--dagen 30] [--map <uitmap>] [--video <videoId>]
Zoekt via de YouTube Data API de 5 meest bekeken video's over de zoekterm van de laatste N dagen (Shorts = < 4 min zoekfilter, daarna
alleen <= 3 min), en schrijft in <uitmap>: VERGELIJK.md (titel, weergaven, weergaven/dag, lengte, abonnees, eerste regel beschrijving)
en toppers.jpg (thumbnails naast elkaar, met onze video eerst als --video is meegegeven), zodat je zelf kunt zien wat de toppers anders doen.
Kost ±105 quota per keer (search 100 + videos/channels 2-3).
"""
import argparse, datetime as dt, io, os, re
from pathlib import Path
import requests

A = "https://www.googleapis.com/youtube/v3"


def token():
    r = requests.post("https://oauth2.googleapis.com/token", data={"client_id": os.environ["YT_CLIENT_ID"], "client_secret": os.environ["YT_CLIENT_SECRET"],
                      "refresh_token": os.environ["YT_REFRESH_TOKEN_ALTERAQON"], "grant_type": "refresh_token"}, timeout=60)
    return {"Authorization": "Bearer " + r.json()["access_token"]}


def sec(d):
    return sum(int(n) * {"H": 3600, "M": 60, "S": 1}[u] for n, u in re.findall(r"(\d+)([HMS])", d))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("zoekterm"); ap.add_argument("--lang", action="store_true"); ap.add_argument("--short", action="store_true")
    ap.add_argument("--dagen", type=int, default=30); ap.add_argument("--map", default="."); ap.add_argument("--video")
    a = ap.parse_args()
    H = token(); nu = dt.datetime.now(dt.timezone.utc)
    p = {"part": "snippet", "q": a.zoekterm, "type": "video", "order": "viewCount", "maxResults": 25, "regionCode": "US",
         "publishedAfter": (nu - dt.timedelta(days=a.dagen)).strftime("%Y-%m-%dT%H:%M:%SZ"), "videoDuration": "medium" if a.lang else "short"}
    ids = [i["id"]["videoId"] for i in requests.get(f"{A}/search", params=p, headers=H, timeout=60).json().get("items", [])]
    if a.video: ids = [a.video] + [i for i in ids if i != a.video]
    vs = requests.get(f"{A}/videos", params={"part": "snippet,statistics,contentDetails", "id": ",".join(ids[:50])}, headers=H, timeout=60).json().get("items", [])
    eigen = [v for v in vs if v["id"] == a.video]
    rest = [v for v in vs if v["id"] != a.video and (a.lang or sec(v["contentDetails"]["duration"]) <= 180)][:5]
    chs = {c["id"]: int(c["statistics"].get("subscriberCount", 0) or 0) for c in requests.get(f"{A}/channels", params={
        "part": "statistics", "id": ",".join({v["snippet"]["channelId"] for v in eigen + rest})}, headers=H, timeout=60).json().get("items", [])}
    out = Path(a.map); out.mkdir(parents=True, exist_ok=True)
    rij = ["| | Titel | Weergaven | Per dag | Lengte | Abonnees kanaal | Eerste regel beschrijving |", "|---|---|---|---|---|---|---|"]
    beelden = []
    for k, v in enumerate(eigen + rest):
        s = v["snippet"]; w = int(v["statistics"].get("viewCount", 0))
        dagen = max(0.5, (nu - dt.datetime.fromisoformat(s["publishedAt"].replace("Z", "+00:00"))).total_seconds() / 86400)
        wie = "ONZE" if v["id"] == a.video else f"top {k + (0 if eigen else 1)}"
        eerste = (s.get("description", "").strip().splitlines() or [""])[0][:80].replace("|", "/")
        rij.append(f"| {wie} | [{s['title'][:70].replace('|', '/')}](https://youtu.be/{v['id']}) | {w:,} | {w / dagen:,.0f} | "
                   f"{sec(v['contentDetails']['duration'])} s | {chs.get(s['channelId'], 0):,} | {eerste} |")
        t = s["thumbnails"].get("high") or s["thumbnails"].get("default")
        try: beelden.append(requests.get(t["url"], timeout=30).content)
        except Exception: pass
    (out / "VERGELIJK.md").write_text(f"# Vergelijking '{a.zoekterm}' ({'lang' if a.lang else 'Shorts'}, laatste {a.dagen} dagen, {nu:%Y-%m-%d})\n\n"
                                     + "\n".join(rij) + "\n\nKijk zelf in toppers.jpg en open de toppers: eerste 2 s, tekst in beeld, tempo, slot.\n", encoding="utf-8")
    try:
        from PIL import Image
        ims = [Image.open(io.BytesIO(b)).convert("RGB").resize((320, 180)) for b in beelden]
        if ims:
            vel = Image.new("RGB", (320 * len(ims), 180)); [vel.paste(im, (i * 320, 0)) for i, im in enumerate(ims)]; vel.save(out / "toppers.jpg", quality=85)
    except Exception as e:
        print("geen toppers.jpg:", e)
    print("\n".join(rij))


if __name__ == "__main__":
    main()
