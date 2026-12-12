"""Tweede brede scan (12 dec 2026): niches die in niche_scan_breed.py ontbraken.
Lang via de website (geen quota), shorts via de API (14 dagen; website toont geen virale shorts).
Vergelijkt met archeologie, ijstijd en What If uit kanalen/NICHE-BREED.json.
Gebruik: python tools/niche_scan_breed2.py
"""
import json, math, sys
from datetime import datetime
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import niche_scan as ns, niche_scan_breed as b, niche_scan_lang_kort as lk

sys.stdout.reconfigure(encoding="utf-8")
N = {
 "Reddit-verhalen": (["reddit stories", "aita reddit stories"], "reddit story", ["reddit", "aita", "entitled", "revenge", "r/", "stories", "story"]),
 "Wraakverhalen (verteld)": (["revenge stories", "pro revenge stories"], "revenge story", ["revenge", "karma", "story", "stories"]),
 "True crime": (["true crime documentary", "cold case documentary"], "true crime", ["murder", "case", "killer", "crime", "detective", "cold case", "missing"]),
 "Historische misdaad": (["historical true crime", "victorian murder case"], "historical crime", ["murder", "crime", "victorian", "case", "killer", "executed"]),
 "Vliegtuigrampen": (["air crash investigation", "plane crash documentary"], "plane crash", ["crash", "flight", "plane", "airline", "pilot", "aviation"]),
 "Geld en beleggen": (["personal finance", "how to invest money"], "money tips", ["money", "invest", "stock", "finance", "wealth", "rich", "budget"]),
 "Engelse taalverhalen": (["english story a2", "learn english through story"], "learn english story", ["english", "a2", "b1", "learn", "listening", "story"]),
 "Kindertekenfilms en verhalen": (["cartoon for kids story", "kids story animation"], "kids story", ["kids", "children", "cartoon", "story", "nursery", "bedtime"]),
 "AI-dramaverhalen": (["ai story drama", "animated drama story"], "animated story", ["story", "abandoned", "princess", "billionaire", "ceo", "revenge", "betrayed"]),
 "Game-lore en -geschiedenis": (["video game lore", "history of video games documentary"], "game lore", ["lore", "game", "games", "history of", "nintendo", "zelda", "minecraft"]),
 "Techniek en AI uitgelegd": (["ai explained documentary", "how technology works"], "tech facts", ["ai", "technology", "tech", "robot", "computer", "chip"]),
 "Zelfverbetering en motivatie": (["self improvement", "discipline motivation"], "self improvement", ["habit", "habits", "discipline", "motivation", "self", "improve", "mindset"]),
}


def main():
    ns.T = ns.token(); res = {}
    for naam, (zl, zk, w) in N.items():
        try:
            lang = b.meet(sum((b.zoek(t, b.SP_LANG) for t in zl), []), w, False, 33)
            kort = lk.meet(lk.zoek(zk + " #shorts", 14, "short"), w, True)
            res[naam] = (lang, kort); print("ok", naam, flush=True)
        except Exception as e:
            print("fout", naam, str(e)[:120], flush=True)
    oud = json.load(open("kanalen/NICHE-BREED.json", encoding="utf-8"))
    oudk = json.load(open("kanalen/NICHE-BREED-shorts.json", encoding="utf-8"))
    for n in ("Archeologische vondsten", "IJstijd en uitgestorven dieren", "Wat als (wetenschap)", "Bijbelverhalen", "Verhaaltjes voor het slapen (volwassenen)"):
        res["(ter vergelijking) " + n] = (oud[n][0], oudk.get(n))
    L = [f"# Tweede niche-scan ({datetime.now():%d-%m-%Y %H:%M})", "",
         "Lang = > 20 min deze maand (website). Shorts = laatste 14 dagen (API). Kleine winnaars = kanaal < 100k abo met meer weergaven dan abonnees.", "",
         "| Niche | Lang: vraag/dag | Lang: kleine winnaars | Lang: % groot | Shorts: vraag/dag | Shorts: kleine winnaars |", "|---|---|---|---|---|---|"]
    for n, (l, k) in sorted(res.items(), key=lambda kv: -((kv[1][0] or {}).get("vraag", 0))):
        L.append(f"| {n} | {format(l['vraag'], ',.0f') if l else '-'} | {len(l['kleine']) if l else '-'} | "
                 f"{format(100 * l.get('groot_aandeel', 0), '.0f') + '%' if l else '-'} | {format(k['vraag'], ',.0f') if k else '-'} | {len(k['kleine']) if k else '-'} |")
    L += ["", "## Voorbeelden kleine kanalen", ""]
    for n, (l, k) in res.items():
        if n.startswith("("): continue
        L += [f"### {n}", ""]
        for soort, d in (("Lang", l), ("Shorts", k)):
            if not d: continue
            kl = sorted(d["kleine"], key=lambda t: -t["views"])[:3]
            L += [f"{soort}:"] + ([f"- {t['titel'][:90]} ({t['kanaal']}, {t['abo']:,} abo) - {t['views']:,} views, {t['duur']//60} min" for t in kl] or ["- geen"])
        L.append("")
    Path("kanalen/NICHE-BREED-2.md").write_text("\n".join(L), encoding="utf-8")
    json.dump(res, open("kanalen/NICHE-BREED-2.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1, default=str)
    print("\n".join(L)); print("KLAAR")


if __name__ == "__main__":
    main()
