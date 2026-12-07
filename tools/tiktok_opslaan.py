"""Slaat TikTok-cijfers op voor de studio-pagina (eigenaar 1 dec 2026: "TikTok ook, en dat hij regelmatig update").

De cijfers komen uit TikTok Studio via tools/tiktok_studio_lezen.js (Claude in Chrome, per account in het juiste
Chrome-profiel). Die geeft compacte JSON: {"account": "marketdoodle", "v": [[id, tijd, duur, views, likes, reacties, titel], ...]}.

  python tools/tiktok_opslaan.py '<json>'        # één account toevoegen/bijwerken in docs/studio/tiktok.json
  python tools/tiktok_opslaan.py --klaar         # daarna: videos.json opnieuw maken en naar GitHub (via gitveilig)

Het plaatje leent video_cijfers.py van de YouTube-Short die rond dezelfde tijd online kwam.
"""
import datetime as dt, json, sys, time
from pathlib import Path

import requests

HIER = Path(__file__).resolve().parent
TT = HIER.parent / "docs" / "studio" / "tiktok.json"
ACCOUNT_KANAAL = {"marketdoodle": "doodle", "theoddlittletowns": "towns", "howisthatpossible_hq": "uitleg",
                  "blackswanvault": "swan", "sleeparchives": "sleep", "glowtunnelasmr": "history", "historywasrough": "history"}


def opslaan(ruw):
    d = json.loads(ruw)
    account = d["account"].lstrip("@").lower()
    kanaal = ACCOUNT_KANAAL.get(account)
    if not kanaal:
        sys.exit(f"onbekend TikTok-account {account}: voeg het toe aan ACCOUNT_KANAAL")
    alles = json.loads(TT.read_text(encoding="utf-8")) if TT.exists() else {}
    oud = {v["id"]: v for v in alles.get(kanaal, {}).get("videos", [])}
    videos = []
    for rij in d["v"]:
        vid, tijd, duur, views, likes, reacties = rij[:6]
        titel = (rij[6] if len(rij) > 6 else "") or oud.get(vid, {}).get("titel", "")
        videos.append({"id": vid, "url": f"https://www.tiktok.com/@{account}/video/{vid}", "titel": titel, "tijd": tijd,
                       "duur": duur, "short": True, "views": views, "likes": likes, "reacties": reacties})
    alles[kanaal] = {"account": account, "bijgewerkt": dt.datetime.now().astimezone().isoformat(timespec="seconds"), "videos": videos}
    TT.write_text(json.dumps(alles, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"{account} -> {kanaal}: {len(videos)} TikToks opgeslagen")


def klaar():
    import video_cijfers
    video_cijfers.main()
    from gitveilig import bewaar
    bewaar([str(TT.parent)], f"studio: TikTok-cijfers {dt.datetime.now():%Y-%m-%d %H:%M}")
    print("online gezet")


if __name__ == "__main__":
    sys.path.insert(0, str(HIER))
    if len(sys.argv) >= 2 and sys.argv[1] == "--klaar":
        klaar()
    elif len(sys.argv) >= 2:
        opslaan(sys.argv[1] if sys.argv[1] != "-" else sys.stdin.read())
    else:
        print(__doc__)
