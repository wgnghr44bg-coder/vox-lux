"""Niche-scan lang + kort (12 dec 2026, eigenaar: "scannen op welke hype niche werkt met lange video's en shorts").
Per niche twee zoekopdrachten via de YouTube-API (Engels, VS, gesorteerd op weergaven):
  LANG  = video's van 20 min of langer uit de laatste 30 dagen
  KORT  = shorts (< 4 min, meestal < 60 s) uit de laatste 14 dagen
Per soort: vraag (mediaan weergaven per dag), kleine winnaars (kanaal < 100k abonnees met meer weergaven dan
abonnees), grote kanalen (> 1 mln). Eindscore = wortel(score lang x score kort): alleen hoog als BEIDE werken.
Kosten ±205 quota-punten per niche (dagquotum 10.000). Zelfde dag opnieuw = uit de cache (gratis).
Gebruik: python tools/niche_scan_lang_kort.py [--uit kanalen/NICHE-LANG-KORT.md]
"""
import math, statistics, sys, re
from datetime import datetime, timedelta, timezone
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import niche_scan as ns

sys.stdout.reconfigure(encoding="utf-8")
# naam: (zoekterm lang, zoekterm kort, woorden waarvan er één in de titel moet staan)
NICHES = {
    "Ruimte en heelal": ("universe documentary", "space facts", ["universe", "space", "galaxy", "black hole", "planet", "cosmos", "star", "sun", "mars", "moon"]),
    "Grootte-vergelijking": ("size comparison universe", "size comparison", ["size", "scale", "comparison", "biggest", "largest", "bigger"]),
    "Geschiedenis documentaire": ("history documentary", "history facts", ["history", "historical", "ancient", "medieval", "century", "empire"]),
    "Middeleeuws leven": ("medieval life documentary", "medieval facts", ["medieval", "middle ages", "peasant", "knight", "castle"]),
    "Oude beschavingen": ("ancient civilizations documentary", "ancient civilization", ["ancient", "civilization", "egypt", "rome", "roman", "maya", "lost city", "pyramid"]),
    "Onopgeloste mysteries": ("unsolved mysteries documentary", "unsolved mystery", ["mystery", "mysteries", "unsolved", "disappeared", "vanished", "unexplained"]),
    "Diepzee en oceaan": ("deep ocean documentary", "deep sea creatures", ["ocean", "deep sea", "sea", "underwater", "abyss", "creature"]),
    "Dinosaurussen en oertijd": ("dinosaurs documentary", "dinosaur facts", ["dinosaur", "dinosaurs", "prehistoric", "t-rex", "jurassic", "extinct"]),
    "Mythologie": ("mythology documentary", "mythology", ["myth", "mythology", "gods", "zeus", "norse", "greek", "legend"]),
    "Bijbel en religieuze geschiedenis": ("bible stories documentary", "bible facts", ["bible", "jesus", "biblical", "god", "moses", "christ"]),
    "Rampen uit de geschiedenis": ("historical disasters documentary", "disaster", ["disaster", "titanic", "pompeii", "tragedy", "sank", "eruption"]),
    "Tweede Wereldoorlog": ("ww2 documentary", "ww2 facts", ["ww2", "wwii", "world war", "hitler", "nazi", "d-day", "war"]),
    "Wat als (wetenschap)": ("what if documentary science", "what if", ["what if", "what would happen"]),
    "Menselijk lichaam": ("human body documentary", "human body facts", ["body", "brain", "human", "heart", "cells"]),
    "Dieren en natuur": ("animals documentary", "animal facts", ["animal", "animals", "wildlife", "predator", "nature"]),
    "Aardrijkskunde en landen": ("geography explained countries", "geography facts", ["country", "countries", "map", "geography", "border", "island"]),
    "Filosofie en stoïcisme": ("stoicism philosophy", "stoicism", ["stoic", "stoicism", "philosophy", "marcus aurelius", "seneca"]),
    "Overleven en wildernis": ("survival documentary", "survival", ["survive", "survival", "survived", "stranded", "wilderness"]),
}


def zoek(zoekterm, dagen, duur):
    na = (datetime.now(timezone.utc) - timedelta(days=dagen)).strftime("%Y-%m-%dT%H:%M:%SZ")
    s = ns.g("search", part="id", type="video", maxResults=50, order="viewCount", publishedAfter=na,
             q=zoekterm, relevanceLanguage="en", regionCode="US", videoDuration=duur)
    return [x["id"]["videoId"] for x in s.get("items", [])]


def meet(ids, woorden, kort):
    if not ids: return None
    v = ns.g("videos", part="snippet,statistics,contentDetails", id=",".join(ids))["items"]
    kan = {x["snippet"]["channelId"] for x in v}
    cs = ns.g("channels", part="statistics,snippet", id=",".join(kan))["items"]
    ab = {c["id"]: int(c["statistics"].get("subscriberCount", 0)) for c in cs}
    land = {c["id"]: c["snippet"].get("country") for c in cs}
    nu = datetime.now(timezone.utc); rij = []
    for x in v:
        sn = x["snippet"]; titel = sn["title"]
        taal = (sn.get("defaultAudioLanguage") or sn.get("defaultLanguage") or "").lower()
        if taal and not taal.startswith("en"): continue
        if not taal and land.get(sn["channelId"]) not in ns.ENGELSE_LANDEN | {None}: continue
        if not titel.isascii() and sum(not c.isascii() for c in titel) > 3: continue
        tl = titel.lower() + " " + (sn.get("description") or "")[:200].lower() if kort else titel.lower()
        if not any(re.search(r"\b" + re.escape(w) + r"\b", tl) for w in woorden): continue
        dur = ns.sec(x["contentDetails"].get("duration"))
        if kort and dur > 180: continue
        if not kort and dur < 1200: continue
        views = int(x["statistics"].get("viewCount", 0))
        oud = max(1.0, (nu - datetime.fromisoformat(sn["publishedAt"].replace("Z", "+00:00"))).total_seconds() / 86400)
        rij.append(dict(titel=titel, kanaal=sn["channelTitle"], abo=ab.get(sn["channelId"], 0), views=views,
                        per_dag=views / oud, duur=dur, id=x["id"]))
    if len(rij) < 3: return None
    vraag = statistics.median(r["per_dag"] for r in rij)
    kleine = [r for r in rij if r["abo"] < 100_000 and r["views"] > max(r["abo"], 1)]
    groot = sum(1 for r in rij if r["abo"] >= 1_000_000)
    return dict(n=len(rij), vraag=vraag, kleine=kleine, groot=groot,
                score=vraag * (1 + len(kleine)) / math.sqrt(1 + groot),
                duur=statistics.median(r["duur"] for r in rij) / 60,
                top=sorted(rij, key=lambda r: -r["views"])[:3])


def main():
    a = sys.argv[1:]; uit = Path("kanalen/NICHE-LANG-KORT.md")
    if "--uit" in a: uit = Path(a[a.index("--uit") + 1])
    ns.T = ns.token(); res = {}
    for naam, (zl, zk, woorden) in NICHES.items():
        try:
            lang = meet(zoek(zl, 30, "long"), woorden, False)
            kort = meet(zoek(zk + " #shorts", 14, "short"), woorden, True)
            res[naam] = (lang, kort); print("ok", naam, flush=True)
        except Exception as e:
            print("fout", naam, e, flush=True)
    hl = max((l["score"] for l, k in res.values() if l), default=1) or 1
    hk = max((k["score"] for l, k in res.values() if k), default=1) or 1
    tot = {n: math.sqrt((100 * l["score"] / hl if l else 0) * (100 * k["score"] / hk if k else 0)) for n, (l, k) in res.items()}
    rij = sorted(res, key=lambda n: -tot[n])
    L = [f"# Niche-scan lang + shorts ({datetime.now():%d-%m-%Y %H:%M})", "",
         "Engels/VS. Lang = 20 min of langer, laatste 30 dagen. Shorts = laatste 14 dagen.",
         "Vraag = mediaan weergaven per dag; kleine winnaars = kanalen < 100k abonnees met meer weergaven dan abonnees;",
         "groot = video's van kanalen > 1 mln abonnees. Totaal (0-100) is alleen hoog als lang én shorts werken.", "",
         "| # | Niche | Totaal | Lang: vraag/dag | Lang: kleine winnaars | Lang: groot | Lang: duur (min) | Shorts: vraag/dag | Shorts: kleine winnaars | Shorts: groot |",
         "|---|---|---|---|---|---|---|---|---|---|"]
    for i, n in enumerate(rij, 1):
        l, k = res[n]
        f = lambda d, key, fm="{:,.0f}": fm.format(d[key]) if d else "-"
        L.append(f"| {i} | {n} | {tot[n]:.0f} | {f(l,'vraag')} | {len(l['kleine']) if l else '-'} | {f(l,'groot','{}')} | {f(l,'duur','{:.0f}')} | "
                 f"{f(k,'vraag')} | {len(k['kleine']) if k else '-'} | {f(k,'groot','{}')} |")
    L += ["", "## Top 6 in detail", ""]
    for n in rij[:6]:
        l, k = res[n]; L += [f"### {n}", ""]
        for soort, d in (("Lang", l), ("Shorts", k)):
            if not d: continue
            kl = sorted(d["kleine"], key=lambda t: -t["views"])[:3]
            L += [f"{soort}, kleine kanalen die winnen:"] + ([f"- {t['titel']} ({t['kanaal']}, {t['abo']:,} abo) - {t['views']:,} views, {t['duur']//60} min" for t in kl] or ["- geen"])
        L.append("")
    uit.write_text("\n".join(L), encoding="utf-8")
    print("\n".join(L[:len(rij) + 8]))
    print("KLAAR", uit)


if __name__ == "__main__":
    main()
