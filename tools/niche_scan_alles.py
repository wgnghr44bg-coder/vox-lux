"""Volledige niche-scan (13 dec 2026, eigenaar: "scan nogmaals over alle niches, wat is het beste met wat wij al gebruiken").
Alle niches uit scan 1-3 samen, één meetmethode, plus een 'past bij ons'-factor:
wij maken stilstaande AI-beelden (ComfyUI) + rustige stem + Ken Burns/labels, geen bewegende animatie,
geen vaste terugkerende gezichten, geen echte beelden/archiefmateriaal.
Lang = website-zoekopdracht (deze maand, > 20 min, 2 termen); shorts = API (14 dagen).
Hervat zichzelf: resultaten per niche in kanalen/scan-alles-tussen.json.
Gebruik: python tools/niche_scan_alles.py
"""
import json, math, statistics, sys, time
from datetime import datetime
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import niche_scan as ns, niche_scan_breed as b, niche_scan_lang_kort as lk
sys.stdout.reconfigure(encoding="utf-8")

# naam: (zoekterm lang 1, zoekterm lang 2, zoekterm shorts, woorden, past-bij-ons 0-1, waarom)
N = {
 "Geschiedenis om bij te slapen": ("history for sleep", "boring history for sleep", "history facts", ["sleep", "history", "fall asleep", "bedtime"], 1.0, "precies wat Sleep Archives al doet"),
 "Slaapverhalen volwassenen": ("sleep story for adults", "bedtime stories for grown ups", "sleep story", ["sleep", "bedtime", "story", "relax", "calm"], 1.0, "stills + rustige stem"),
 "Ruimte (rustig, lang)": ("space documentary for sleep", "journey to the edge of the universe", "space facts", ["space", "universe", "planet", "galaxy", "black hole", "star", "cosmos"], 0.9, "AI-ruimtebeelden werken goed"),
 "Oud Egypte": ("ancient egypt documentary", "pharaoh history", "ancient egypt facts", ["egypt", "pharaoh", "pyramid", "nile", "mummy", "cleopatra"], 0.9, "stills + kaarten/labels"),
 "Oude Rome en Griekenland": ("ancient rome documentary", "ancient greece documentary", "ancient rome facts", ["rome", "roman", "greece", "greek", "sparta", "caesar"], 0.9, "stills + kaarten/labels"),
 "Middeleeuwen": ("medieval history documentary", "life in the middle ages", "medieval facts", ["medieval", "middle ages", "knight", "castle", "peasant"], 0.9, "stills werken goed"),
 "Vikingen": ("vikings documentary", "viking history", "viking facts", ["viking", "vikings", "norse"], 0.9, "stills werken goed"),
 "Azteken, Maya, Inca": ("aztec history documentary", "maya civilization documentary", "aztec facts", ["aztec", "maya", "mayan", "inca"], 0.9, "stills werken goed"),
 "Samurai en oud Japan": ("samurai history documentary", "feudal japan documentary", "samurai facts", ["samurai", "japan", "shogun", "ninja"], 0.9, "stills werken goed"),
 "Piraten": ("pirates history documentary", "golden age of piracy", "pirate facts", ["pirate", "pirates", "blackbeard"], 0.9, "stills werken goed"),
 "Wilde Westen": ("wild west history documentary", "old west history", "wild west facts", ["wild west", "old west", "cowboy", "outlaw", "frontier"], 0.9, "stills werken goed"),
 "Leven vroeger (dagelijks)": ("what life was like in medieval times", "daily life in ancient rome", "life in the past", ["life", "daily", "lived", "what it was like", "peasant"], 0.9, "stills werken goed"),
 "Duistere geschiedenis": ("dark history documentary", "worst jobs in history", "dark history", ["dark", "worst", "brutal", "horrifying", "disturbing", "gruesome"], 0.8, "stills, let op schokkende beelden"),
 "Verdwenen beschavingen": ("lost civilization documentary", "ancient civilizations documentary", "ancient mysteries", ["civilization", "ancient", "lost", "empire", "forgotten", "atlantis"], 0.9, "stills werken goed"),
 "Archeologische vondsten": ("archaeology discovery documentary", "archaeologists discovered", "archaeology discovery", ["archaeolog", "discovery", "discovered", "found", "tomb", "unearthed"], 0.9, "proef gemaakt, stills werken"),
 "Koningshuizen": ("royal history documentary", "tudors history", "royal history facts", ["king", "queen", "royal", "tudor", "monarch"], 0.7, "bekende gezichten moeten kloppen"),
 "Biografieën historische figuren": ("biography documentary history", "life of napoleon documentary", "napoleon facts", ["life", "napoleon", "alexander", "genghis", "biography", "story of"], 0.7, "zelfde persoon steeds goed tekenen is lastig"),
 "Scheepswrakken en Titanic": ("titanic documentary", "shipwreck documentary", "titanic facts", ["titanic", "shipwreck", "ship", "sank", "wreck"], 0.8, "Sleep deed Titanic al"),
 "Griekse mythologie": ("greek mythology documentary", "greek gods stories", "greek mythology", ["greek", "zeus", "olymp", "hades", "athena", "hercules", "myth"], 0.9, "AI-stills passen goed"),
 "Noorse mythologie": ("norse mythology documentary", "norse gods full story", "norse mythology", ["norse", "odin", "thor", "loki", "ragnarok", "valhalla"], 0.9, "AI-stills passen goed"),
 "Folklore en legendes": ("folklore legends documentary", "creepy legends explained", "folklore", ["folklore", "legend", "legends", "myth", "creature", "cryptid"], 0.9, "AI-stills passen goed"),
 "Bijbelverhalen": ("bible stories", "biblical story documentary", "bible story", ["bible", "biblical", "jesus", "moses", "genesis", "david"], 0.8, "AI-stills veel gebruikt"),
 "IJstijd en vroege mensen": ("ice age documentary", "how did humans survive the ice age", "ice age", ["ice age", "prehistoric", "neanderthal", "early humans", "mammoth", "stone age"], 0.7, "proef gemaakt; grote kanalen bewegen"),
 "Uitgestorven dieren": ("extinct animals documentary", "megafauna documentary", "extinct animal", ["extinct", "megafauna", "prehistoric", "creature", "mammoth", "megalodon"], 0.7, "grote kanalen gebruiken 3D-animatie"),
 "Dinosaurussen": ("dinosaur documentary", "what killed the dinosaurs", "dinosaur facts", ["dinosaur", "t-rex", "jurassic", "cretaceous"], 0.6, "kijkers verwachten bewegende dino's"),
 "Aarde vroeger en geologie": ("earth history documentary", "what earth looked like million years ago", "earth history", ["earth", "million years", "ocean", "continent", "planet"], 0.8, "stills + kaarten"),
 "Natuurrampen": ("biggest disasters in history", "supervolcano eruption documentary", "disaster history", ["tsunami", "volcano", "eruption", "disaster", "flood", "earthquake"], 0.7, "concurrenten gebruiken echt beeld"),
 "Diepzee en oceaan": ("deep sea creatures documentary", "what lives at the bottom of the ocean", "deep sea", ["deep sea", "ocean", "abyss", "creature", "underwater", "trench"], 0.8, "AI-stills goed bruikbaar"),
 "Toekomst van de mensheid": ("future of humanity documentary", "timelapse of the future", "future facts", ["future", "year", "timelapse", "billion years"], 0.8, "stills werken"),
 "What if (wetenschap)": ("what if earth", "what would happen if", "what if", ["what if", "what would happen", "would happen"], 0.8, "Doodle doet dit al in shorts"),
 "Overleven (wat doe je als)": ("how to survive", "survival scenarios explained", "how to survive", ["survive", "survival", "what to do if", "how to"], 0.7, "uitleg met stills + pijlen kan"),
 "Onopgeloste mysteries": ("unsolved mysteries documentary", "mysteries that cannot be explained", "unsolved mystery", ["mystery", "mysteries", "unsolved", "unexplained", "vanished"], 0.8, "stills + spanning"),
 "Verdwijningen": ("disappearances documentary", "vanished without a trace", "vanished", ["disappear", "vanished", "missing", "disappearance"], 0.6, "echte mensen, foto's nodig"),
 "Enge verhalen (verteld)": ("scary stories", "true horror stories", "scary story", ["scary", "horror", "creepy", "terrifying", "story", "stories"], 0.8, "stills + stem, veel concurrentie"),
 "Paranormaal": ("paranormal documentary", "unexplained phenomena", "paranormal", ["paranormal", "ghost", "haunted", "unexplained", "supernatural"], 0.8, "stills + stem"),
 "Verlaten plekken en vreemde dorpen": ("abandoned places documentary", "strangest towns in the world", "abandoned place", ["abandoned", "forgotten", "ghost town", "town", "village"], 0.8, "Odd Little Towns zit hier"),
 "Historische misdaad": ("historical true crime", "victorian murder case", "historical crime", ["murder", "crime", "victorian", "case", "killer", "executed"], 0.7, "getekend kan, oude zaken"),
 "True crime (modern)": ("true crime documentary", "cold case documentary", "true crime", ["murder", "case", "killer", "crime", "detective", "cold case"], 0.4, "kijkers verwachten echte foto's/beelden"),
 "Vliegtuigrampen": ("air crash investigation", "plane crash documentary", "plane crash", ["crash", "flight", "plane", "airline", "pilot"], 0.4, "concurrenten gebruiken 3D-simulaties"),
 "Tweede Wereldoorlog": ("ww2 documentary", "world war 2 history", "ww2 facts", ["ww2", "wwii", "world war 2", "world war ii", "d-day"], 0.5, "archiefbeelden verwacht, advertentierisico"),
 "Koude Oorlog": ("cold war documentary", "soviet union history", "cold war facts", ["cold war", "soviet", "ussr", "kgb", "nuclear"], 0.5, "archiefbeelden verwacht"),
 "Geld en economie": ("history of money", "how the economy works", "money facts", ["money", "economy", "economic", "rich", "wealth", "bank"], 0.7, "Market Doodle zit hier"),
 "Filosofie en stoïcisme": ("stoicism", "philosophy explained", "stoicism", ["stoic", "stoicism", "philosophy", "marcus aurelius", "seneca"], 0.8, "stills + stem, veel AI-kanalen"),
 "Psychologie": ("psychology documentary", "human mind explained", "psychology facts", ["psychology", "mind", "brain", "behavior", "psychological"], 0.7, "stills + stem"),
 "Menselijk lichaam": ("human body documentary", "how your body works", "human body facts", ["body", "brain", "human", "heart", "cells"], 0.5, "3D-animatie verwacht"),
 "Aardrijkskunde en landen": ("geography documentary", "countries explained", "geography facts", ["country", "countries", "map", "geography", "island", "border"], 0.6, "kaarten maken kan"),
 "Megaprojecten": ("megaprojects documentary", "engineering marvels", "engineering", ["mega", "engineering", "built", "largest", "project", "bridge"], 0.5, "echte beelden verwacht"),
 "Reddit-verhalen": ("reddit stories", "aita reddit stories", "reddit story", ["reddit", "aita", "entitled", "r/", "stories", "story"], 0.6, "meestal gameplay-achtergrond"),
 "Engelse taalverhalen": ("learn english through story", "english story a2", "learn english story", ["english", "a2", "b1", "learn", "listening", "story"], 0.7, "stills + rustige stem"),
 "Sprookjes": ("fairy tales", "fairy tales for adults sleep", "fairy tale", ["fairy", "tale", "tales", "bedtime", "story", "princess"], 0.7, "kinderpubliek = minder inkomsten"),
 "AI-dramaverhalen": ("ai story drama", "animated drama story", "animated story", ["story", "abandoned", "princess", "billionaire", "ceo", "betrayed"], 0.4, "vaste personages, lage kwaliteit-risico"),
 "Techniek en AI uitgelegd": ("ai explained documentary", "how technology works", "tech facts", ["ai", "technology", "tech", "robot", "computer", "chip"], 0.6, "stills + stem kan"),
 "Zelfverbetering": ("self improvement", "discipline motivation", "self improvement", ["habit", "habits", "discipline", "motivation", "self", "improve", "mindset"], 0.6, "stills + stem, heel druk"),
 "Game-lore": ("video game lore", "history of video games documentary", "game lore", ["lore", "game", "games", "history of"], 0.3, "gamebeelden nodig"),
}
TUSSEN = Path("kanalen/scan-alles-tussen.json")


def zoek_lang(term):
    for poging in range(3):
        ids = b.zoek(term, b.SP_LANG, 30)
        if ids: return ids
        print("  leeg/429, wacht", 60 * (poging + 1), "s:", term, flush=True); time.sleep(60 * (poging + 1))
    return []


def kans(l, k):
    if not l and not k: return 0
    s = 0
    if l:
        kl = l["kleine"]; med = statistics.median([r["views"] for r in kl]) if kl else 0
        s += len(kl) * math.log10(1 + med) * (1 - l["groot_aandeel"]) + math.log10(1 + l["vraag"])
    if k: s += len(k["kleine"]) * 2
    return s


def main():
    ns.T = ns.token()
    res = json.loads(TUSSEN.read_text(encoding="utf-8")) if TUSSEN.exists() else {}
    for ronde in (1, 2):
        for naam, (t1, t2, tk, w, fit, why) in N.items():
            if naam in res and res[naam].get("klaar"): continue
            try:
                r = res.get(naam, {})
                if "lang" not in r:
                    ids = zoek_lang(t1); time.sleep(12); ids += zoek_lang(t2); time.sleep(12)
                    if ids: r["lang"] = b.meet(ids, w, False, 33)
                if "kort" not in r:
                    r["kort"] = lk.meet(lk.zoek(tk + " #shorts", 14, "short"), w, True)
                r["klaar"] = "lang" in r and "kort" in r; res[naam] = r
                print("ok" if r["klaar"] else "half", naam, flush=True)
            except Exception as e:
                print("fout", naam, str(e)[:150], flush=True)
            TUSSEN.write_text(json.dumps(res, ensure_ascii=False, default=str), encoding="utf-8")
        if all(res.get(n, {}).get("klaar") for n in N): break
        print("ronde 2 over 5 min voor wat mislukte", flush=True); time.sleep(300)
    schrijf(res)


def schrijf(res):
    rij = []
    for naam, (t1, t2, tk, w, fit, why) in N.items():
        r = res.get(naam, {}); l, k = r.get("lang"), r.get("kort")
        rij.append((naam, l, k, kans(l, k), fit, why, r.get("klaar")))
    rij.sort(key=lambda x: -x[3] * x[4])
    L = [f"# Volledige niche-scan, alles samen ({datetime.now():%d-%m-%Y %H:%M})", "",
         "Kans = kleine winnaars lang x log(mediaan weergaven) x (1 - aandeel kanalen >1M) + log(vraag/dag) + 2 x kleine winnaars shorts.",
         "Past = hoe goed wij het kunnen maken met wat we al hebben (stilstaande AI-beelden + rustige stem, geen bewegende animatie, geen echte beelden).",
         "Eindscore = Kans x Past. Kleine winnaar = kanaal < 100k abo met meer weergaven dan abonnees (lang: > 20k views).", "",
         "| # | Niche | Eind | Kans | Past | Lang: vraag/dag | Lang: kleine winnaars | Mediaan kleine winnaars | % >1M-kanalen | Shorts: kleine winnaars | Waarom past/niet |",
         "|---|---|---|---|---|---|---|---|---|---|---|"]
    for i, (n, l, k, ka, fit, why, ok) in enumerate(rij, 1):
        kl = l["kleine"] if l else []
        L.append(f"| {i} | {n}{'' if ok else ' (onvolledig)'} | {ka * fit:.0f} | {ka:.0f} | {fit:.1f} | {format(l['vraag'], ',.0f') if l else '-'} | {len(kl)} | "
                 f"{format(statistics.median([r['views'] for r in kl]), ',.0f') if kl else '-'} | {format(100 * l['groot_aandeel'], '.0f') + '%' if l else '-'} | "
                 f"{len(k['kleine']) if k else '-'} | {why} |")
    L += ["", "## Grootste kleine winnaars (top 15)", ""]
    for n, l, k, ka, fit, why, ok in rij[:15]:
        L += [f"### {n}", ""]
        for soort, d in (("Lang", l), ("Shorts", k)):
            if not d: continue
            kl = sorted(d["kleine"], key=lambda t: -t["views"])[:4]
            L += [f"{soort}:"] + ([f"- {t['titel'][:90]} ({t['kanaal']}, {t['abo']:,} abo) - {t['views']:,} views, {t['duur']//60} min, https://youtu.be/{t['id']}" for t in kl] or ["- geen"])
        L.append("")
    Path("kanalen/NICHE-ALLES.md").write_text("\n".join(L), encoding="utf-8")
    print("KLAAR")


if __name__ == "__main__":
    if "--schrijf" in sys.argv: schrijf(json.loads(TUSSEN.read_text(encoding="utf-8")))
    else: main()
