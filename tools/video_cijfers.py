"""Alle openbare video's per kanaal met hun cijfers, voor de studio-pagina (eigenaar 1 dec 2026: "ik wil alle video's zien
per kanaal en platform, hoe hard of slecht ze gaan, met likes, reacties enz., op de iPhone").

  python tools/video_cijfers.py        -> docs/studio/videos.json

Per kanaal (zelfde lijst en tokens als studio_status.py): alle openbare uploads met weergaven, likes, reacties, duur,
Short of lang, en de thumbnail. Alleen openbare gegevens; geen sleutels, tokens of e-mailadressen in het bestand.
TikTok: komt uit docs/studio/tiktok.json als dat bestaat (wordt los bijgehouden), anders leeg.
"""
import datetime as dt, json, re, sys
from pathlib import Path

import requests

HIER = Path(__file__).resolve().parent
sys.path.insert(0, str(HIER))
import studio_status as ss  # noqa: E402  (KANALEN en token())

UIT = HIER.parent / "docs" / "studio" / "videos.json"
API = "https://www.googleapis.com/youtube/v3"


def seconden(iso):
    m = re.fullmatch(r"P(?:(\d+)D)?T?(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?", iso or "")
    if not m:
        return 0
    d, h, mi, s = (int(x or 0) for x in m.groups())
    return d * 86400 + h * 3600 + mi * 60 + s


def kanaal(env):
    H = {"Authorization": "Bearer " + ss.token(env)}
    ch = requests.get(f"{API}/channels", params={"part": "snippet,statistics,contentDetails", "mine": "true"},
                      headers=H, timeout=60).json()["items"][0]
    up = ch["contentDetails"]["relatedPlaylists"]["uploads"]
    ids, pagina = [], None
    while True:
        p = {"part": "contentDetails", "playlistId": up, "maxResults": 50}
        if pagina:
            p["pageToken"] = pagina
        d = requests.get(f"{API}/playlistItems", params=p, headers=H, timeout=60).json()
        ids += [i["contentDetails"]["videoId"] for i in d.get("items", [])]
        pagina = d.get("nextPageToken")
        if not pagina or len(ids) >= 500:
            break
    videos = []
    for i in range(0, len(ids), 50):
        d = requests.get(f"{API}/videos", params={"part": "snippet,statistics,contentDetails,status", "id": ",".join(ids[i:i + 50])},
                         headers=H, timeout=60).json()
        for v in d.get("items", []):
            if v["status"]["privacyStatus"] != "public":
                continue
            st, sn = v.get("statistics", {}), v["snippet"]
            duur = seconden(v["contentDetails"].get("duration"))
            videos.append({
                "id": v["id"], "titel": sn["title"], "tijd": sn["publishedAt"], "duur": duur,
                "short": duur <= 180, "views": int(st.get("viewCount", 0)), "likes": int(st.get("likeCount", 0)),
                "reacties": int(st.get("commentCount", 0)),
                "thumb": (sn.get("thumbnails", {}).get("medium") or sn.get("thumbnails", {}).get("default") or {}).get("url", ""),
            })
    videos.sort(key=lambda v: v["tijd"], reverse=True)
    s = ch["statistics"]
    return {"abonnees": int(s.get("subscriberCount", 0)), "weergaven": int(s.get("viewCount", 0)),
            "logo": ch["snippet"].get("thumbnails", {}).get("default", {}).get("url", ""), "youtube": videos}


def main():
    oud = {}
    if UIT.exists():
        try:
            oud = {k["id"]: k for k in json.loads(UIT.read_text(encoding="utf-8")).get("kanalen", [])}
        except Exception:
            oud = {}
    tiktok = {}
    tt = UIT.parent / "tiktok.json"
    if tt.exists():
        try:
            tiktok = json.loads(tt.read_text(encoding="utf-8"))
        except Exception:
            tiktok = {}
    uit = {"bijgewerkt": dt.datetime.now().astimezone().isoformat(timespec="seconds"), "kanalen": []}
    for k, info in ss.KANALEN.items():
        rij = {"id": k, "naam": info["naam"], "soort": info["soort"], "kleur": info["kleur"], "url": info["url"]}
        try:
            rij.update(kanaal(info["token"]))
        except Exception as e:  # één kanaal mag mislukken; dan blijven de vorige cijfers staan
            vorig = oud.get(k, {})
            rij.update({x: vorig.get(x) for x in ("abonnees", "weergaven", "logo", "youtube") if x in vorig})
            rij["fout"] = f"YouTube-cijfers niet gelukt ({type(e).__name__})"
            print(info["naam"], "fout:", e, file=sys.stderr)
        rij["tiktok"] = tiktok.get(k, {}).get("videos", [])
        shorts = [v for v in (rij.get("youtube") or []) if v.get("short")]
        for t_ in rij["tiktok"]:  # TikTok-plaatjes komen niet mee; leen die van de YouTube-Short van ±dezelfde tijd
            if t_.get("thumb") or not t_.get("tijd") or not shorts:
                continue
            tt = dt.datetime.fromisoformat(t_["tijd"].replace("Z", "+00:00"))
            beste = min(shorts, key=lambda v: abs(dt.datetime.fromisoformat(v["tijd"].replace("Z", "+00:00")) - tt))
            if abs(dt.datetime.fromisoformat(beste["tijd"].replace("Z", "+00:00")) - tt) < dt.timedelta(hours=36):
                t_["thumb"] = beste["thumb"]
        rij["tiktok_bijgewerkt"] = tiktok.get(k, {}).get("bijgewerkt")
        uit["kanalen"].append(rij)
        print(info["naam"], len(rij.get("youtube") or []), "YouTube-video's,", len(rij["tiktok"]), "TikToks")
    UIT.parent.mkdir(parents=True, exist_ok=True)
    UIT.write_text(json.dumps(uit, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    print("geschreven:", UIT, UIT.stat().st_size // 1024, "kB")


if __name__ == "__main__":
    main()
