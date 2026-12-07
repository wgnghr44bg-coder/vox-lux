"""Videoregister (eigenaar 1 dec 2026: "doe wat echt een aanvulling is"): één regel per video per platform, met wat we VOORAF kozen
en hoe hij daarna LIEP. Dit is het geheugen van de learning engine: lessen worden pas echte lessen als ze hier te zien zijn.

Bestand: kanalen/VIDEOREGISTER.jsonl (één JSON-object per regel; sleutel = platform + id).

Velden (vooraf, door de automaat na de upload):
  kanaal (doodle|swan|sleep|towns|how|history), platform (youtube|tiktok), id, datum (publicatie, ISO), titel, onderwerp, soort (short|lang),
  lengte_s, hook (eerste zin), hooksoort (vraag|stelling|actie|cijfer|verhaal|anders), hook_alternatieven [..], opbouw (korte omschrijving),
  lessen (welke vaste lessen/TikTok-lessen toegepast), vooraf (wat van de toppers overgenomen), poort (OPEN/...), script (pad naar timings:
  zinnen.json of script.txt met tijden), verwachting (laag|normaal|hoog, eigen inschatting vooraf)
Achteraf (tools/video_analyse.py, regisseur, Studio-ronde):
  m48 / m7d: cijfers (views, % bekeken, kijktijd, retentie 3 s, grootste daling, per 1.000 views likes/shares/abonnees, shorts-feed-aandeel)
  studio: [antwoorden van Ask Studio over deze video], tiktok: cijfers uit TikTok Studio, conclusie: korte les

  python tools/videoregister.py nieuw --kanaal how --platform youtube --id KUGaL5crLcE --titel "..." --hook "..." --hooksoort vraag ...
  python tools/videoregister.py zet --id KUGaL5crLcE [--platform youtube] --veld studio --tekst "..."   (studio = toevoegen aan lijst)
  python tools/videoregister.py toon [--kanaal how] [--laatste 20]
  python tools/videoregister.py samenvatting [--kanaal how]       (per hooksoort / lengte: gemiddelde retentie en abonnees; voor de Studio-ronde)
"""
import argparse, json, statistics, sys
from pathlib import Path

REG = Path(__file__).resolve().parent.parent / "kanalen" / "VIDEOREGISTER.jsonl"
LIJST = {"studio", "hook_alternatieven", "lessen"}


def lees():
    if not REG.exists(): return []
    return [json.loads(r) for r in REG.read_text(encoding="utf-8").splitlines() if r.strip()]


def schrijf(rijen):
    REG.parent.mkdir(parents=True, exist_ok=True)
    REG.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rijen), encoding="utf-8")


def zoek(rijen, vid, platform="youtube"):
    return next((r for r in rijen if r.get("id") == vid and r.get("platform", "youtube") == platform), None)


def bewaar(rij):
    """Voeg toe of werk bij (zelfde platform + id). Lijstvelden worden samengevoegd."""
    rijen = lees(); oud = zoek(rijen, rij["id"], rij.get("platform", "youtube"))
    if oud is None:
        rijen.append(rij)
    else:
        for k, v in rij.items():
            if v in (None, "", []): continue
            if k in LIJST and isinstance(oud.get(k), list):
                oud[k] += [x for x in (v if isinstance(v, list) else [v]) if x not in oud[k]]
            else:
                oud[k] = v
    schrijf(rijen)


def samenvatting(kanaal=None, meting="m48"):
    rijen = [r for r in lees() if r.get(meting) and (not kanaal or r.get("kanaal") == kanaal) and r.get("platform", "youtube") == "youtube"]
    uit = [f"Samenvatting {kanaal or 'alle kanalen'} ({meting}, {len(rijen)} video's met cijfers)"]
    def groep(naam, sleutel):
        g = {}
        for r in rijen: g.setdefault(sleutel(r), []).append(r)
        uit.append(f"\nPer {naam}:")
        for k, rs in sorted(g.items(), key=lambda x: str(x[0])):
            def gem(veld):
                w = [r[meting].get(veld) for r in rs if r[meting].get(veld) is not None]
                return f"{statistics.mean(w):.1f}" if w else "-"
            uit.append(f"  {k}: n={len(rs)}, views {gem('views')}, % bekeken {gem('pct_bekeken')}, retentie 3s {gem('ret_3s')}, "
                       f"abo/1000 {gem('abo_per_1000')}, shares/1000 {gem('shares_per_1000')}" + ("  (te weinig data: < 3)" if len(rs) < 3 else ""))
    groep("hooksoort", lambda r: r.get("hooksoort") or "onbekend")
    groep("soort + lengte", lambda r: r.get("soort", "?") + " " + ("< 35 s" if (r.get("lengte_s") or 0) < 35 else "35-55 s" if r["lengte_s"] < 55 else "55-75 s" if r["lengte_s"] < 75 else "> 75 s"))
    goed = [r for r in rijen if r.get("verwachting")]
    if goed:
        uit.append("\nVerwachting vooraf vs uitkomst (klopt ons oordeel?):")
        for r in goed[-15:]:
            uit.append(f"  {r['verwachting']:>7} -> {r[meting].get('views')} views, {r[meting].get('pct_bekeken')}% bekeken: {r.get('titel','')[:50]}")
    return "\n".join(uit)


def main():
    ap = argparse.ArgumentParser(); sub = ap.add_subparsers(dest="cmd")
    n = sub.add_parser("nieuw")
    for v in ("kanaal", "platform", "id", "datum", "titel", "onderwerp", "soort", "hook", "hooksoort", "opbouw", "vooraf", "poort", "script", "verwachting"):
        n.add_argument("--" + v)
    n.add_argument("--lengte", type=float); n.add_argument("--alt", action="append", default=[]); n.add_argument("--les", action="append", default=[])
    z = sub.add_parser("zet"); z.add_argument("--id", required=True); z.add_argument("--platform", default="youtube")
    z.add_argument("--veld", required=True); z.add_argument("--tekst"); z.add_argument("--json")
    t = sub.add_parser("toon"); t.add_argument("--kanaal"); t.add_argument("--laatste", type=int, default=20)
    s = sub.add_parser("samenvatting"); s.add_argument("--kanaal"); s.add_argument("--meting", default="m48")
    a = ap.parse_args()
    if a.cmd == "nieuw":
        rij = {k: getattr(a, k) for k in ("kanaal", "platform", "id", "datum", "titel", "onderwerp", "soort", "hook", "hooksoort", "opbouw",
                                            "vooraf", "poort", "script", "verwachting")}
        rij["platform"] = rij["platform"] or "youtube"; rij["lengte_s"] = a.lengte; rij["hook_alternatieven"] = a.alt; rij["lessen"] = a.les
        bewaar(rij); print("bewaard", rij["platform"], rij["id"])
    elif a.cmd == "zet":
        waarde = json.loads(a.json) if a.json else a.tekst
        bewaar({"id": a.id, "platform": a.platform, a.veld: [waarde] if a.veld in LIJST and not isinstance(waarde, list) else waarde})
        print("bijgewerkt", a.id, a.veld)
    elif a.cmd == "toon":
        for r in [r for r in lees() if not a.kanaal or r.get("kanaal") == a.kanaal][-a.laatste:]:
            m = r.get("m7d") or r.get("m48") or {}
            print(f"{r.get('kanaal')} {r.get('platform')} {r['id']} {r.get('lengte_s')}s {r.get('hooksoort')} | views {m.get('views')} "
                  f"% {m.get('pct_bekeken')} ret3s {m.get('ret_3s')} daling {m.get('daling')} | {str(r.get('titel'))[:45]}")
    elif a.cmd == "samenvatting":
        print(samenvatting(a.kanaal, a.meting))
    else:
        ap.print_help()


if __name__ == "__main__":
    main()
