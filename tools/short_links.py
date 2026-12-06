"""Zet in Shorts zonder link een link naar een lange video (Full story/Watch next) in de beschrijving. python tools/short_links.py <kanaal> [--doe]"""
import sys, re, requests
sys.path.insert(0, r"C:/Users/rane/Documents/vox-lux-routine/tools")
import gerelateerd as g
sys.stdout.reconfigure(encoding="utf-8")
kanaal = sys.argv[1]; doe = "--doe" in sys.argv
alles = g.video_s(kanaal); lang = g.lange(alles); lang_ids = {v["id"] for v in lang}
tk = g.token(kanaal); kop = {"Authorization": f"Bearer {tk}"}
if not lang: sys.exit(f"{kanaal}: nog geen openbare/ingeplande lange video, niets te linken")
print("lange:", [(v["id"], v["titel"], v["views"]) for v in lang])
shorts = [v for v in alles if v["lengte"] <= 180 and v["id"] not in lang_ids and (v["openbaar"] or v["ingepland"])]
for s in shorts:
    j = requests.get(f"{g.API}/videos", params={"part": "snippet", "id": s["id"]}, headers=kop, timeout=60).json()["items"][0]
    sn = j["snippet"]; d = sn.get("description", "")
    if any(i in d for i in lang_ids): continue
    if not g.is_short(s["id"]): continue
    sc, best = g.kies(s["titel"], lang)[0]
    zin = ("Full story: " if sc >= 4 else "Watch next: ") + f"https://youtu.be/{best['id']}"
    m = re.search(r"\n*(#\S+(\s+#\S+)*)\s*$", d)
    nieuw = (d[:m.start()].rstrip() + "\n\n" + zin + "\n\n" + m.group(1)) if m else (d.rstrip() + "\n\n" + zin)
    print(f"{s['id']} | {s['titel'][:50]} -> {zin}")
    if doe:
        body = {"id": s["id"], "snippet": {"title": sn["title"], "description": nieuw, "categoryId": sn["categoryId"], "tags": sn.get("tags", []),
                **({"defaultLanguage": sn["defaultLanguage"]} if sn.get("defaultLanguage") else {})}}
        r = requests.put(f"{g.API}/videos", params={"part": "snippet"}, headers=kop, json=body, timeout=60); print("  ->", r.status_code)
