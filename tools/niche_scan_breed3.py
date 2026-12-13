"""Derde scan (12 dec 2026), gericht op de eigenaar: faceless, AI-beelden + stem, lang én shorts.
Lang via website (3 zoektermen, deze maand, >20 min), shorts via API (14 dagen).
Bewaart per niche de thumbnails van de 3 grootste kleine winnaars (om te zien: AI-beelden of echt).
Gebruik: python tools/niche_scan_breed3.py
"""
import json, math, statistics, sys, time, urllib.request
from datetime import datetime
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import niche_scan as ns, niche_scan_breed as b, niche_scan_lang_kort as lk
sys.stdout.reconfigure(encoding="utf-8")
N = {
 "IJstijd en vroege mensen": (["ice age documentary", "how did humans survive the ice age", "prehistoric humans documentary"], "ice age", ["ice age", "prehistoric", "neanderthal", "early humans", "mammoth", "stone age", "years ago"]),
 "Uitgestorven dieren en megafauna": (["extinct animals documentary", "megafauna documentary", "prehistoric creatures"], "extinct animal", ["extinct", "megafauna", "prehistoric", "creature", "mammoth", "megalodon", "sabertooth"]),
 "Dinosaurussen": (["dinosaur documentary", "life of dinosaurs", "what killed the dinosaurs"], "dinosaur", ["dinosaur", "t-rex", "jurassic", "cretaceous", "triassic"]),
 "Verdwenen beschavingen": (["lost civilization documentary", "ancient civilizations documentary", "forgotten civilization"], "lost civilization", ["civilization", "ancient", "lost", "empire", "forgotten"]),
 "Archeologische vondsten": (["archaeology discovery documentary", "archaeologists discovered", "ancient discovery"], "archaeology", ["archaeolog", "discovery", "discovered", "found", "tomb", "ancient"]),
 "Dagelijks leven vroeger": (["daily life in ancient", "life in medieval times", "what life was like"], "life in ancient", ["life", "daily", "medieval", "ancient", "peasant", "what it was like"]),
 "Mythologie": (["greek mythology documentary", "norse mythology full story", "egyptian mythology"], "mythology", ["myth", "gods", "zeus", "odin", "olympus", "legend"]),
 "Aarde vroeger en geologie": (["earth history documentary", "what earth looked like million years ago", "drained ocean"], "earth history", ["earth", "million years", "ocean", "drained", "continent", "planet"]),
 "Natuurrampen uit het verleden": (["ancient tsunami documentary", "supervolcano eruption documentary", "biggest disasters in history"], "disaster history", ["tsunami", "volcano", "eruption", "disaster", "flood", "earthquake", "asteroid"]),
 "Diepzee en oceaan": (["deep sea creatures documentary", "ocean mysteries documentary", "what lives at the bottom of the ocean"], "deep sea", ["deep sea", "ocean", "abyss", "creature", "underwater", "trench"]),
 "Ruimte (rustig, lang)": (["space documentary for sleep", "universe documentary", "journey to the edge of the universe"], "space facts", ["space", "universe", "planet", "galaxy", "black hole", "star"]),
 "What if (wetenschap)": (["what if earth", "what if humans disappeared", "what would happen if"], "what if", ["what if", "what would happen", "would happen"]),
 "Geschiedenis om bij te slapen": (["history for sleep", "boring history for sleep", "sleepy history"], "history facts", ["sleep", "history", "fall asleep", "bedtime"]),
 "Middeleeuwen": (["medieval history documentary", "middle ages documentary", "medieval castle life"], "medieval", ["medieval", "middle ages", "knight", "castle", "viking"]),
 "Oude Rome en Griekenland": (["ancient rome documentary", "roman empire documentary", "ancient greece documentary"], "ancient rome", ["rome", "roman", "greece", "greek", "sparta", "caesar"]),
 "Oud Egypte": (["ancient egypt documentary", "pharaoh documentary", "pyramids mystery"], "ancient egypt", ["egypt", "pharaoh", "pyramid", "nile", "mummy"]),
 "Historische misdaad (getekend)": (["historical true crime", "infamous historical crimes", "jack the ripper documentary"], "historical crime", ["murder", "crime", "killer", "ripper", "case", "executed"]),
 "Overleven (wat doe je als)": (["how to survive", "what to do if you", "survival scenarios explained"], "how to survive", ["survive", "survival", "what to do if", "what would you do", "how to"]),
 "Onopgeloste mysteries": (["unsolved mysteries documentary", "unexplained mysteries", "mysteries that cannot be explained"], "unsolved mystery", ["mystery", "mysteries", "unsolved", "unexplained", "vanished"]),
}


def main():
    deel = [a for a in sys.argv[1:] if not a.startswith("--")]
    uit = "-3b" if deel else "-3"
    global N
    if deel: N = {k: v for k, v in N.items() if any(d.lower() in k.lower() for d in deel)}
    ns.T = ns.token(); res = {}; th = Path("kanalen/scan3-thumbs"); th.mkdir(parents=True, exist_ok=True)
    for naam, (zl, zk, w) in N.items():
        try:
            ids = []
            for t in zl: ids += b.zoek(t, b.SP_LANG, 30); time.sleep(15)
            lang = b.meet(ids, w, False, 33)
            kort = lk.meet(lk.zoek(zk + " #shorts", 14, "short"), w, True)
            res[naam] = (lang, kort); print("ok", naam, flush=True)
            if lang:
                for i, r in enumerate(sorted(lang["kleine"], key=lambda r: -r["views"])[:3]):
                    urllib.request.urlretrieve(f"https://i.ytimg.com/vi/{r['id']}/mqdefault.jpg", th / f"{naam[:14].replace(' ', '_')}-{i}.jpg")
        except Exception as e:
            print("fout", naam, str(e)[:150], flush=True)
    def kans(l, k):
        if not l: return 0
        kl = l["kleine"]; med = statistics.median([r["views"] for r in kl]) if kl else 0
        lang = len(kl) * math.log10(1 + med) * (1 - l["groot_aandeel"])
        return lang + (len(k["kleine"]) * 2 if k else 0)
    rang = sorted(res.items(), key=lambda kv: -kans(*kv[1]))
    L = [f"# Derde niche-scan, gericht op AI-beelden + stem ({datetime.now():%d-%m-%Y %H:%M})", "",
         "Kans = aantal kleine winnaars lang x log(mediaan weergaven) x (1 - aandeel kanalen >1M) + 2 x kleine winnaars shorts.", "",
         "| # | Niche | Kans | Lang: vraag/dag | Lang: kleine winnaars | Mediaan views kleine winnaars | % >1M-kanalen | Shorts: vraag/dag | Shorts: kleine winnaars |", "|---|---|---|---|---|---|---|---|---|"]
    for i, (n, (l, k)) in enumerate(rang, 1):
        kl = l["kleine"] if l else []
        L.append(f"| {i} | {n} | {kans(l, k):.0f} | {format(l['vraag'], ',.0f') if l else '-'} | {len(kl)} | "
                 f"{format(statistics.median([r['views'] for r in kl]), ',.0f') if kl else '-'} | {format(100 * l['groot_aandeel'], '.0f') + '%' if l else '-'} | "
                 f"{format(k['vraag'], ',.0f') if k else '-'} | {len(k['kleine']) if k else '-'} |")
    L += ["", "## Grootste kleine winnaars per niche", ""]
    for n, (l, k) in rang:
        L += [f"### {n}", ""]
        for soort, d in (("Lang", l), ("Shorts", k)):
            if not d: continue
            kl = sorted(d["kleine"], key=lambda t: -t["views"])[:4]
            L += [f"{soort}:"] + ([f"- {t['titel'][:90]} ({t['kanaal']}, {t['abo']:,} abo) - {t['views']:,} views, {t['duur']//60} min, https://youtu.be/{t['id']}" for t in kl] or ["- geen"])
        L.append("")
    Path(f"kanalen/NICHE-BREED{uit}.md").write_text("\n".join(L), encoding="utf-8")
    json.dump(res, open(f"kanalen/NICHE-BREED{uit}.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1, default=str)
    print("KLAAR")


if __name__ == "__main__":
    main()
