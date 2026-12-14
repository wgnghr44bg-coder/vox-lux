"""Cijfers per video uit de YouTube Analytics API (eigenaar 1 dec 2026) -> kanalen/VIDEOREGISTER.jsonl.

Per kanaal: zet nieuwe openbare video's (laatste 30 dagen) in het register als ze er nog niet in staan, en meet
  m48 (zodra een video >= 2 dagen openbaar is) en m7d (>= 7 dagen):
  views, pct_bekeken (averageViewPercentage), kijktijd_s (averageViewDuration), ret_3s (% kijkers nog aanwezig op 3 s, uit de
  retentiecurve), ret_30s (lange video's), daling (grootste val in de curve: seconde, hoeveel %-punt, en de zin op dat moment als
  het register een script met tijden kent), likes/shares/abonnees per 1.000 views, shorts_feed_pct (aandeel views uit de Shorts-feed).
Alles gratis (Analytics-quota is ruim). Weinig views (< 30) -> wel opslaan, maar 'weinig_data': true (geen lessen uit trekken).

  python tools/video_analyse.py            # alle kanalen
  python tools/video_analyse.py --kanaal how --opnieuw   # ook al gemeten video's opnieuw (m48 overschrijven)
"""
import argparse, datetime as dt, json, re, sys
from pathlib import Path
import requests

HIER = Path(__file__).resolve().parent
sys.path.insert(0, str(HIER))
import videoregister as vr
from online_melder import token

API = "https://www.googleapis.com/youtube/v3"
REPORTS = "https://youtubeanalytics.googleapis.com/v2/reports"
KANALEN = {"doodle": "YT_REFRESH_TOKEN_ALTERAQON", "swan": "YT_WHATIF_REFRESH_TOKEN", "sleep": "YT_REFRESH_TOKEN",
           "towns": "file:.yt-oddtowns.json", "how": "file:.yt-altena.json",
           "history": "file:.yt-historyrough.json"}


def sec(d):
    return sum(int(n) * {"H": 3600, "M": 60, "S": 1}[u] for n, u in re.findall(r"(\d+)([HMS])", d))


def rapport(H, start, end, **p):
    r = requests.get(REPORTS, headers=H, timeout=60, params={"ids": "channel==MINE", "startDate": start, "endDate": end, **p})
    if r.status_code != 200: return [], r.text[:200]
    b = r.json(); n = [c["name"] for c in b.get("columnHeaders", [])]
    return [dict(zip(n, x)) for x in b.get("rows", [])], None


def zin_op(script, t):
    try:
        zz = json.loads(Path(script).read_text(encoding="utf-8"))
        hit = [z for z in zz if z.get("start", 0) <= t]
        return (hit[-1].get("tekst") or hit[-1].get("zin")) if hit else None
    except Exception:
        return None


def meet(H, rij, vandaag):
    vid, start = rij["id"], rij["datum"][:10]
    rows, fout = rapport(H, start, vandaag, metrics="views,averageViewDuration,averageViewPercentage,likes,shares,subscribersGained,comments",
                         filters=f"video=={vid}")
    if fout: return {"fout": fout}
    m = rows[0] if rows else {}
    v = int(m.get("views", 0) or 0)
    uit = {"gemeten": vandaag, "views": v, "pct_bekeken": round(m.get("averageViewPercentage", 0) or 0, 1),
           "kijktijd_s": round(m.get("averageViewDuration", 0) or 0, 1), "weinig_data": v < 30}
    if v:
        for k, naam in (("likes", "likes_per_1000"), ("shares", "shares_per_1000"), ("subscribersGained", "abo_per_1000")):
            uit[naam] = round(1000 * (m.get(k, 0) or 0) / v, 1)
    curve, _ = rapport(H, start, vandaag, dimensions="elapsedVideoTimeRatio", metrics="audienceWatchRatio", filters=f"video=={vid}")
    L = rij.get("lengte_s") or 0
    if curve and L:
        pts = sorted((float(c["elapsedVideoTimeRatio"]) * L, float(c["audienceWatchRatio"])) for c in curve)
        nul = pts[0][1] or 1                                   # Shorts: >100% door opnieuw kijken -> t.o.v. het begin
        def op(t): return round(100 * min(pts, key=lambda p: abs(p[0] - t))[1] / nul, 1)
        uit["ret_3s"] = op(3)
        if L > 90: uit["ret_30s"] = op(30)
        beste = None                                           # grootste val over een venster (Short 1,5 s, lang 2% van de lengte)
        venster = 1.5 if L <= 180 else max(1.5, 0.02 * L)
        for i, (t, w) in enumerate(pts):
            if t < 1: continue
            j = next((k for k in range(i, len(pts)) if pts[k][0] >= t + venster), None)
            if j is None: break
            val = w - pts[j][1]
            if beste is None or val > beste[1]: beste = (t, val)
        if beste and beste[1] > 0:
            uit["daling"] = {"t": round(beste[0], 1), "punt": round(100 * beste[1] / nul, 1)}
            if rij.get("script"):
                z = zin_op(rij["script"], beste[0])
                if z: uit["daling"]["zin"] = z
    bron, _ = rapport(H, start, vandaag, dimensions="insightTrafficSourceType", metrics="views", filters=f"video=={vid}")
    tot = sum(int(b["views"]) for b in bron)
    if tot: uit["shorts_feed_pct"] = round(100 * sum(int(b["views"]) for b in bron if b["insightTrafficSourceType"] == "SHORTS") / tot)
    return uit


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--kanaal"); ap.add_argument("--opnieuw", action="store_true"); ap.add_argument("--geen-commit", action="store_true"); a = ap.parse_args()
    nu = dt.datetime.now(dt.timezone.utc); vandaag = nu.date().isoformat(); verslag = []
    for kanaal, env in KANALEN.items():
        if a.kanaal and kanaal != a.kanaal: continue
        try:
            H = {"Authorization": "Bearer " + token(env)}
            up = requests.get(f"{API}/channels", params={"part": "contentDetails", "mine": "true"}, headers=H, timeout=60).json()["items"][0][
                "contentDetails"]["relatedPlaylists"]["uploads"]
            ids = [i["contentDetails"]["videoId"] for i in requests.get(f"{API}/playlistItems", params={
                "part": "contentDetails", "playlistId": up, "maxResults": 30}, headers=H, timeout=60).json().get("items", [])]
            vs = requests.get(f"{API}/videos", params={"part": "snippet,status,contentDetails", "id": ",".join(ids)}, headers=H, timeout=60).json().get("items", [])
        except Exception as e:
            verslag.append(f"{kanaal}: fout {type(e).__name__}"); continue
        for v in vs:
            if v["status"]["privacyStatus"] != "public": continue
            pub = v["snippet"]["publishedAt"]; dagen = (nu - dt.datetime.fromisoformat(pub.replace("Z", "+00:00"))).total_seconds() / 86400
            if dagen > 30: continue
            L = sec(v["contentDetails"]["duration"])
            vr.bewaar({"kanaal": kanaal, "platform": "youtube", "id": v["id"], "datum": pub, "titel": v["snippet"]["title"],
                       "lengte_s": L, "soort": "short" if L <= 180 else "lang"})
            rij = vr.zoek(vr.lees(), v["id"])
            for veld, drempel in (("m48", 2), ("m7d", 7)):
                if dagen >= drempel and (a.opnieuw or not rij.get(veld)):
                    m = meet(H, rij, vandaag); vr.bewaar({"id": v["id"], "platform": "youtube", veld: m})
                    verslag.append(f"{kanaal} {veld} {v['id']} {m.get('views')} views, {m.get('pct_bekeken')}% bekeken, ret3s {m.get('ret_3s')}, "
                                   f"daling {m.get('daling')}, abo/1000 {m.get('abo_per_1000')} | {v['snippet']['title'][:45]}")
    print("\n".join(verslag) or "niets nieuws te meten")


if __name__ == "__main__":
    main()
