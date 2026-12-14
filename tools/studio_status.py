"""AI Studio-pagina (eigenaar 29 nov 2026: "zoiets maken dat je popjes ziet bewegen en ziet wat ze doen, op GitHub, van alle 4
de kanalen bij elkaar"). Pagina: https://wgnghr44bg-coder.github.io/vox-lux/studio/

  python tools/studio_status.py zet <kanaal> <stap> "<tekst>"   # een automaat meldt wat hij nu doet
  python tools/studio_status.py maak                              # docs/studio/data.json bijwerken (doet dashboard_bijwerken.py elk half uur)

kanaal: doodle | swan | sleep | towns | uitleg      stap: research | script | stem | video | thumbnail | upload | klaar | wacht
De live-stand staat in ~/.studio-status.json (buiten git). In data.json komen alleen openbare dingen: kanaalcijfers, titels,
tijden en de stap. Geen sleutels, tokens, namen of e-mailadressen.
"""
import datetime as dt, json, os, re, subprocess, sys
from pathlib import Path

import requests

HIER = Path(__file__).resolve().parent
REPO = HIER.parent
UIT = REPO / "docs" / "studio" / "data.json"
STAND = Path.home() / ".studio-status.json"
API = "https://www.googleapis.com/youtube/v3"
STAPPEN = ["research", "script", "stem", "video", "thumbnail", "upload"]
KANALEN = {
    "doodle": {"naam": "Market Doodle", "soort": "What If-shorts", "kleur": "#4fc3f7", "token": "YT_REFRESH_TOKEN_ALTERAQON",
               "url": "https://www.youtube.com/channel/UCQJQ3KGKETU2NoR9O4q49hw", "maakt": "elke dag 08:30"},
    "swan": {"naam": "BlackswanVault", "soort": "Beurs- en technieuws", "kleur": "#ef5350", "token": "YT_WHATIF_REFRESH_TOKEN",
             "url": "https://www.youtube.com/channel/UCoBUmdiaIVCfXzgrxGRxlzg", "maakt": "elke dag 12:15"},
    "sleep": {"naam": "Sleep Archives", "soort": "Slaapverhalen", "kleur": "#9575cd", "token": "YT_REFRESH_TOKEN",
              "url": "https://www.youtube.com/channel/UCpZH0qpHIzdjZTJLeO47mvA", "maakt": "'s nachts 22:00-08:00"},
    "towns": {"naam": "Odd Little Towns", "soort": "Blokverhalen", "kleur": "#ffb74d", "token": "file:.yt-oddtowns.json",
              "url": "https://www.youtube.com/channel/UC1FZwpXXLvvg0OY3Dak9KXQ", "maakt": "elke dag 13:00"},
    "uitleg": {"naam": "How Is That Possible?", "soort": "Uitleg-shorts", "kleur": "#81c784", "token": "file:.yt-altena.json",
               "url": "https://www.youtube.com/channel/UC_6p9gp5aBf-eHY5VmJEw4w", "maakt": "di/do/za 10:00"},
    "history": {"naam": "History Was Rough", "soort": "Grappige geschiedenis", "kleur": "#c0392b", "token": "file:.yt-historyrough.json",
                "url": "https://www.youtube.com/channel/UCJEbD33W5d_599WUlYeb00g", "maakt": "elke dag 15:00 + za lang"},
}
# processen die laten zien welk kanaal bezig is als een automaat zelf niets meldde
HERKEN = [("routine_lokaal", "sleep", "video", "Slaapvideo wordt gemaakt"), ("make_voice_local", "sleep", "stem", "Stem wordt ingesproken"),
          ("src-uitleg", "uitleg", "video", "Uitleg wordt getekend"), ("blokstad", "towns", "video", "Blokwereld wordt gerenderd"), ("chatterbox", "towns", "stem", "Stem wordt nagemaakt"),
          ("marketdoodle", "doodle", "video", "Short wordt getekend"), ("blackswanvault", "swan", "video", "Video wordt gemonteerd")]


def lees_stand():
    try:
        return json.loads(STAND.read_text(encoding="utf-8"))
    except Exception:
        return {}


def zet(kanaal, stap, tekst=""):
    assert kanaal in KANALEN, f"onbekend kanaal {kanaal}"
    s = lees_stand()
    s[kanaal] = {"stap": stap, "tekst": tekst[:120], "tijd": dt.datetime.now().isoformat(timespec="seconds")}
    STAND.write_text(json.dumps(s, ensure_ascii=False, indent=1), encoding="utf-8")


def token(env):
    rt = json.loads((Path.home() / env[5:]).read_text())["refresh_token"] if env.startswith("file:") else os.environ[env]
    r = requests.post("https://oauth2.googleapis.com/token", data={"client_id": os.environ["YT_CLIENT_ID"],
                      "client_secret": os.environ["YT_CLIENT_SECRET"], "refresh_token": rt, "grant_type": "refresh_token"}, timeout=60)
    r.raise_for_status()
    return r.json()["access_token"]


def kanaal_cijfers(env):
    H = {"Authorization": "Bearer " + token(env)}
    ch = requests.get(f"{API}/channels", params={"part": "statistics,contentDetails", "mine": "true"}, headers=H, timeout=60).json()["items"][0]
    up = ch["contentDetails"]["relatedPlaylists"]["uploads"]
    ids = [i["contentDetails"]["videoId"] for i in requests.get(f"{API}/playlistItems", params={
        "part": "contentDetails", "playlistId": up, "maxResults": 20}, headers=H, timeout=60).json().get("items", [])]
    vs = requests.get(f"{API}/videos", params={"part": "snippet,status,statistics", "id": ",".join(ids)}, headers=H,
                      timeout=60).json().get("items", []) if ids else []
    pub = sorted([v for v in vs if v["status"]["privacyStatus"] == "public"], key=lambda v: v["snippet"]["publishedAt"], reverse=True)
    gepland = sorted([v for v in vs if v["status"].get("publishAt") and v["status"]["privacyStatus"] != "public"],
                     key=lambda v: v["status"]["publishAt"])
    st = ch["statistics"]
    return {"abonnees": int(st.get("subscriberCount", 0)), "weergaven": int(st.get("viewCount", 0)), "videos": int(st.get("videoCount", 0)),
            "laatste": [{"titel": v["snippet"]["title"], "tijd": v["snippet"]["publishedAt"], "id": v["id"],
                         "views": int(v.get("statistics", {}).get("viewCount", 0))} for v in pub[:3]],
            "volgende": [{"titel": v["snippet"]["title"], "tijd": v["status"]["publishAt"]} for v in gepland[:3]]}


def processen():
    try:
        out = subprocess.run(["powershell", "-NoProfile", "-Command",
                              "Get-CimInstance Win32_Process | ? { $_.CommandLine -and $_.Name -match '^(python|pythonw|node|ffmpeg)' } | % { $_.CommandLine }"],
                             capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=90).stdout.lower()
    except Exception:
        out = ""
    return {k: (stap, tekst) for sleutel, k, stap, tekst in reversed(HERKEN) if sleutel in out}


def maak():
    stand, nu = lees_stand(), dt.datetime.now()
    bezig = processen()
    uit = {"bijgewerkt": nu.astimezone().isoformat(timespec="seconds"), "kanalen": []}
    for k, info in KANALEN.items():
        rij = {"id": k, **{x: info[x] for x in ("naam", "soort", "kleur", "url", "maakt")}}
        try:
            rij.update(kanaal_cijfers(info["token"]))
        except Exception as e:
            rij["fout"] = f"cijfers niet gelukt ({type(e).__name__})"
        s = stand.get(k)
        vers = s and (nu - dt.datetime.fromisoformat(s["tijd"])).total_seconds() < 3 * 3600
        if vers and s["stap"] not in ("klaar", "wacht"):
            rij.update(stap=s["stap"], tekst=s["tekst"], sinds=s["tijd"])
        elif k in bezig:
            rij.update(stap=bezig[k][0], tekst=bezig[k][1], sinds=nu.isoformat(timespec="seconds"))
        else:
            rij.update(stap="wacht", tekst=(s["tekst"] if vers and s.get("tekst") else f"Rust. Maakt {info['maakt']}"),
                       sinds=s["tijd"] if s else None)
        uit["kanalen"].append(rij)
    UIT.parent.mkdir(parents=True, exist_ok=True)
    UIT.write_text(json.dumps(uit, ensure_ascii=False, indent=1), encoding="utf-8")
    return uit


if __name__ == "__main__":
    if len(sys.argv) >= 4 and sys.argv[1] == "zet":
        zet(sys.argv[2], sys.argv[3], " ".join(sys.argv[4:]))
        print("ok")
    elif len(sys.argv) >= 2 and sys.argv[1] == "maak":
        d = maak()
        print(", ".join(f"{c['naam']}: {c['stap']}" for c in d["kanalen"]))
    else:
        print(__doc__)
