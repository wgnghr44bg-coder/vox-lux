"""Brede niche-scan lang + shorts (12 dec 2026, eigenaar: "kijk nog eens heel goed en maak een volledige scan").
Zoekt via de YouTube-website (yt-dlp, kost GEEN quota): lang = > 20 min deze maand, shorts = < 4 min deze week,
beide gesorteerd op weergaven. Daarna 2 goedkope API-oproepen per zoekopdracht (videos + channels, ±2 punten).
Per niche 2 zoektermen voor lang en 2 voor shorts (minder toeval). Meet zoals niche_scan_lang_kort.py.
Gebruik: python tools/niche_scan_breed.py [--uit kanalen/NICHE-BREED.md]
"""
import json, math, re, statistics, subprocess, sys, urllib.parse
from datetime import datetime, timezone
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import niche_scan as ns

sys.stdout.reconfigure(encoding="utf-8")
SP_LANG = "CAMSBggEEAEYAg%253D%253D"    # weergaven, deze maand, video, > 20 min
SP_KORT = "CAMSBggDEAEYAQ%253D%253D"    # weergaven, deze week, video, < 4 min
G = "ai"  # geschiktheid voor onze werkwijze (AI-beelden + stem); alleen ter info in de tabel

# naam: ([zoektermen lang], [zoektermen kort], [titelwoorden])
N = {
 # --- geschiedenis ---
 "Oude Rome": (["ancient rome documentary", "roman empire history"], ["ancient rome facts", "roman empire"], ["rome", "roman", "caesar", "gladiator", "legion"]),
 "Oud Egypte": (["ancient egypt documentary", "pharaoh history"], ["ancient egypt facts", "pyramids egypt"], ["egypt", "egyptian", "pharaoh", "pyramid", "cleopatra", "giza"]),
 "Vikingen": (["vikings documentary", "viking history"], ["viking facts", "vikings"], ["viking", "vikings", "norse"]),
 "Middeleeuwen": (["medieval history documentary", "life in the middle ages"], ["medieval facts", "middle ages"], ["medieval", "middle ages", "knight", "castle", "peasant", "king"]),
 "Azteken en Maya": (["aztec history documentary", "maya civilization"], ["aztec facts", "maya"], ["aztec", "maya", "mayan", "inca"]),
 "Samurai en Japan": (["samurai history documentary", "feudal japan"], ["samurai facts", "samurai"], ["samurai", "japan", "shogun", "ninja"]),
 "Piraten": (["pirates history documentary", "golden age of piracy"], ["pirate facts", "pirates"], ["pirate", "pirates", "blackbeard"]),
 "Wilde Westen": (["wild west history documentary", "old west"], ["wild west facts", "cowboy history"], ["wild west", "old west", "cowboy", "outlaw", "frontier"]),
 "Eerste Wereldoorlog": (["ww1 documentary", "world war 1 trenches"], ["ww1 facts", "world war 1"], ["ww1", "wwi", "world war 1", "world war i", "trench", "trenches"]),
 "Tweede Wereldoorlog": (["ww2 documentary", "world war 2 history"], ["ww2 facts", "world war 2"], ["ww2", "wwii", "world war 2", "world war ii", "nazi", "d-day"]),
 "Koude Oorlog": (["cold war documentary", "soviet union history"], ["cold war facts", "soviet union"], ["cold war", "soviet", "ussr", "kgb", "nuclear"]),
 "Koningshuizen": (["royal history documentary", "tudors history"], ["royal history facts", "kings and queens"], ["king", "queen", "royal", "tudor", "henry viii", "monarch"]),
 "Duistere geschiedenis": (["dark history documentary", "worst jobs in history"], ["dark history", "history was brutal"], ["dark", "worst", "brutal", "horrifying", "disturbing", "gruesome"]),
 "Leven in het verleden": (["what life was like history", "daily life in history"], ["life in the past", "history life"], ["life", "daily", "lived", "what it was like"]),
 "Archeologische vondsten": (["archaeology discoveries documentary", "archaeologists found"], ["archaeology discovery", "archaeologists"], ["archaeolog", "discovered", "discovery", "found", "unearthed", "tomb"]),
 "Verloren beschavingen": (["lost civilizations documentary", "ancient mysteries"], ["ancient mysteries", "lost civilization"], ["lost", "ancient", "civilization", "atlantis", "mystery"]),
 "Scheepswrakken en Titanic": (["titanic documentary", "shipwreck documentary"], ["titanic facts", "shipwreck"], ["titanic", "shipwreck", "ship", "sank", "wreck"]),
 "Biografieën historische figuren": (["biography documentary history", "life of napoleon"], ["history figure facts", "napoleon"], ["life", "napoleon", "alexander", "genghis", "biography", "story of"]),
 # --- religie en mythe ---
 "Bijbelverhalen": (["bible stories", "biblical movie"], ["bible facts", "bible story"], ["bible", "biblical", "jesus", "moses", "god", "david", "genesis"]),
 "Islamitische verhalen": (["islamic stories prophets", "story of prophet"], ["islamic story", "prophet story"], ["prophet", "islamic", "allah", "quran", "musa", "yusuf"]),
 "Griekse mythologie": (["greek mythology documentary", "greek gods stories"], ["greek mythology", "greek gods"], ["greek", "zeus", "olymp", "hades", "athena", "hercules", "myth"]),
 "Noorse mythologie": (["norse mythology documentary", "norse gods"], ["norse mythology", "odin thor"], ["norse", "odin", "thor", "loki", "ragnarok", "valhalla"]),
 "Folklore en legendes": (["folklore legends documentary", "creepy legends"], ["folklore", "legend creature"], ["folklore", "legend", "legends", "myth", "creature", "cryptid"]),
 # --- wetenschap en natuur ---
 "Ruimte en heelal": (["universe documentary", "space documentary"], ["space facts", "universe facts"], ["universe", "space", "galaxy", "black hole", "planet", "cosmos", "star", "nasa"]),
 "Zwarte gaten en sterren": (["black holes documentary", "biggest stars"], ["black hole facts", "biggest star"], ["black hole", "star", "stars", "neutron", "supernova"]),
 "Grootte-vergelijking": (["size comparison", "scale of the universe"], ["size comparison", "how big is"], ["size", "scale", "comparison", "biggest", "how big", "largest"]),
 "Toekomst van de mensheid": (["future of humanity documentary", "timelapse of the future"], ["future facts", "in the future"], ["future", "year", "timelapse", "billion years"]),
 "Diepzee": (["deep ocean documentary", "deep sea creatures"], ["deep sea", "ocean facts"], ["ocean", "deep sea", "sea", "underwater", "abyss", "trench"]),
 "Dinosaurussen": (["dinosaurs documentary", "prehistoric life"], ["dinosaur facts", "dinosaurs"], ["dinosaur", "dinosaurs", "prehistoric", "t-rex", "jurassic"]),
 "IJstijd en uitgestorven dieren": (["ice age documentary", "extinct animals"], ["extinct animals", "ice age"], ["ice age", "extinct", "mammoth", "megafauna", "sabertooth"]),
 "Vroege mensen": (["human evolution documentary", "early humans"], ["early humans", "human evolution"], ["human", "humans", "evolution", "neanderthal", "prehistoric", "stone age"]),
 "Aarde en vulkanen": (["earth documentary", "volcano documentary"], ["volcano facts", "earth facts"], ["earth", "volcano", "volcanic", "earthquake", "planet"]),
 "Natuurrampen": (["natural disasters documentary", "worst disasters"], ["disaster", "tsunami"], ["disaster", "disasters", "tsunami", "hurricane", "tornado", "earthquake"]),
 "Dieren documentaire": (["wildlife documentary", "animal documentary"], ["animal facts", "wildlife"], ["animal", "animals", "wildlife", "predator", "lion", "shark"]),
 "Menselijk lichaam": (["human body documentary", "how your body works"], ["body facts", "human body"], ["body", "brain", "human", "heart", "cells"]),
 "Psychologie": (["psychology documentary", "human mind explained"], ["psychology facts", "psychology"], ["psychology", "mind", "brain", "behavior", "psychological"]),
 "Natuurkunde uitgelegd": (["physics explained documentary", "quantum physics"], ["physics facts", "quantum"], ["physics", "quantum", "einstein", "relativity", "time"]),
 "Wat als (wetenschap)": (["what if documentary", "what would happen if"], ["what if", "what would happen if"], ["what if", "what would happen"]),
 # --- mysterie en spanning ---
 "Onopgeloste mysteries": (["unsolved mysteries", "mysteries that cant be explained"], ["unsolved mystery", "mystery"], ["mystery", "mysteries", "unsolved", "unexplained", "vanished"]),
 "Verdwijningen": (["disappearances documentary", "vanished without a trace"], ["disappeared", "vanished"], ["disappear", "vanished", "missing", "disappearance"]),
 "Enge verhalen (verteld)": (["scary stories", "horror stories"], ["scary story", "creepy story"], ["scary", "horror", "creepy", "terrifying", "story", "stories"]),
 "Paranormaal": (["paranormal documentary", "unexplained phenomena"], ["paranormal", "ghost"], ["paranormal", "ghost", "haunted", "unexplained", "supernatural"]),
 "Verlaten plekken": (["abandoned places documentary", "abandoned"], ["abandoned place", "abandoned"], ["abandoned", "forgotten", "ghost town"]),
 # --- wereld en techniek ---
 "Aardrijkskunde en landen": (["geography documentary", "countries explained"], ["geography facts", "country facts"], ["country", "countries", "map", "geography", "island", "border"]),
 "Megaprojecten en techniek": (["megaprojects documentary", "engineering marvels"], ["engineering", "megaproject"], ["mega", "engineering", "built", "largest", "project", "bridge"]),
 "Militaire techniek": (["military aircraft documentary", "weapons history"], ["military facts", "fighter jet"], ["military", "aircraft", "jet", "tank", "weapon", "warship", "army"]),
 "Geldgeschiedenis": (["history of money", "economic history documentary"], ["money facts", "economy"], ["money", "economy", "economic", "rich", "wealth", "bank"]),
 # --- rust en verhaal ---
 "Verhaaltjes voor het slapen (volwassenen)": (["sleep story", "bedtime stories for adults"], ["sleep story", "bedtime story"], ["sleep", "bedtime", "story", "relax", "calm"]),
 "Sprookjes en kinderverhalen": (["fairy tales", "bedtime stories for kids"], ["fairy tale", "kids story"], ["fairy", "tale", "tales", "bedtime", "story", "princess"]),
 "Filosofie en stoïcisme": (["stoicism", "philosophy explained"], ["stoicism", "philosophy"], ["stoic", "stoicism", "philosophy", "marcus aurelius", "seneca"]),
 "Overleven (verteld, wat als)": (["how long could you survive", "survive history"], ["could you survive", "how long would you survive"], ["survive", "survival", "survived"]),
}


def zoek(term, sp, n=40):
    u = "https://www.youtube.com/results?search_query=" + urllib.parse.quote_plus(term) + "&sp=" + sp
    o = subprocess.run([sys.executable, "-m", "yt_dlp", "--flat-playlist", "--playlist-end", str(n), "-J", u],
                       capture_output=True, text=True, encoding="utf-8", timeout=180)
    try: return [e["id"] for e in json.loads(o.stdout).get("entries", []) if e.get("id")]
    except Exception: return []


def meet(ids, woorden, kort, maxdagen):
    ids = list(dict.fromkeys(ids))
    if not ids: return None
    v = []
    for i in range(0, len(ids), 50):
        v += ns.g("videos", part="snippet,statistics,contentDetails", id=",".join(ids[i:i + 50]))["items"]
    kan = list({x["snippet"]["channelId"] for x in v}); cs = []
    for i in range(0, len(kan), 50):
        cs += ns.g("channels", part="statistics,snippet", id=",".join(kan[i:i + 50]))["items"]
    ab = {c["id"]: int(c["statistics"].get("subscriberCount", 0)) for c in cs}
    land = {c["id"]: c["snippet"].get("country") for c in cs}
    nu = datetime.now(timezone.utc); rij = []
    for x in v:
        sn = x["snippet"]; titel = sn["title"]
        taal = (sn.get("defaultAudioLanguage") or sn.get("defaultLanguage") or "").lower()
        if taal and not taal.startswith("en"): continue
        if not taal and land.get(sn["channelId"]) not in ns.ENGELSE_LANDEN | {None}: continue
        if not titel.isascii() and sum(not c.isascii() and c.isalpha() for c in titel) > 2: continue
        if re.search(r"\b(hindi|urdu|tagalog|telugu|tamil|bangla|se |ka |ki |kya )\b", titel.lower()): continue
        tl = (titel + " " + (sn.get("description") or "")[:200]).lower() if kort else titel.lower()
        if not any(w in tl for w in woorden): continue
        dur = ns.sec(x["contentDetails"].get("duration"))
        if kort and dur > 180: continue
        if not kort and dur < 1200: continue
        oud = (nu - datetime.fromisoformat(sn["publishedAt"].replace("Z", "+00:00"))).total_seconds() / 86400
        if oud > maxdagen: continue
        views = int(x["statistics"].get("viewCount", 0))
        rij.append(dict(titel=titel, kanaal=sn["channelTitle"], abo=ab.get(sn["channelId"], 0), views=views,
                        per_dag=views / max(oud, 1.0), duur=dur, id=x["id"]))
    if len(rij) < 4: return None
    vraag = statistics.median(r["per_dag"] for r in rij)
    kleine = [r for r in rij if r["abo"] < 100_000 and r["views"] > max(r["abo"], 1) and r["views"] > (20_000 if not kort else 100_000)]
    groot = sum(1 for r in rij if r["abo"] >= 1_000_000)
    return dict(n=len(rij), vraag=vraag, kleine=kleine, groot=groot, groot_aandeel=groot / len(rij),
                score=vraag * (1 + len(kleine)) / math.sqrt(1 + groot),
                top=sorted(rij, key=lambda r: -r["views"])[:3])


def main():
    a = sys.argv[1:]; uit = Path("kanalen/NICHE-BREED.md")
    if "--uit" in a: uit = Path(a[a.index("--uit") + 1])
    ns.T = ns.token(); res = {}
    for naam, (zl, zk, w) in N.items():
        try:
            lang = meet(sum((zoek(t, SP_LANG) for t in zl), []), w, False, 33)
            kort = meet(sum((zoek(t + " #shorts", SP_KORT) for t in zk), []), w, True, 9)
            res[naam] = (lang, kort); print("ok", naam, flush=True)
        except Exception as e:
            print("fout", naam, e, flush=True)
    json.dump({k: v for k, v in res.items()}, open(uit.with_suffix(".json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1, default=str)
    hl = max((l["score"] for l, k in res.values() if l), default=1)
    hk = max((k["score"] for l, k in res.values() if k), default=1)
    sl = {n: (100 * l["score"] / hl if l else 0) for n, (l, k) in res.items()}
    sk = {n: (100 * k["score"] / hk if k else 0) for n, (l, k) in res.items()}
    # lang telt zwaarder (kijkuren = geld); log-schaal zodat één uitschieter niet alles bepaalt
    tot = {n: 0.65 * math.log10(1 + sl[n]) / 2.004 * 100 + 0.35 * math.log10(1 + sk[n]) / 2.004 * 100 for n in res}
    rij = sorted(res, key=lambda n: -tot[n])
    L = [f"# Brede niche-scan lang + shorts ({datetime.now():%d-%m-%Y %H:%M})", "",
         "Engels. Lang = > 20 min, deze maand. Shorts = < 4 min, deze week. Twee zoektermen per soort, via de website (geen quota).",
         "Vraag = mediaan weergaven per dag. Kleine winnaars = kanaal < 100k abonnees, meer weergaven dan abonnees (lang > 20k, shorts > 100k).",
         "Totaal = 65% lang + 35% shorts (log-schaal).", "",
         "| # | Niche | Totaal | Lang: vraag/dag | Lang: kleine winnaars | Lang: % groot | Shorts: vraag/dag | Shorts: kleine winnaars | Shorts: % groot |",
         "|---|---|---|---|---|---|---|---|---|"]
    for i, n in enumerate(rij, 1):
        l, k = res[n]
        L.append(f"| {i} | {n} | {tot[n]:.0f} | {l['vraag']:,.0f} | {len(l['kleine'])} | {100*l['groot_aandeel']:.0f}% | "
                 f"{k['vraag']:,.0f} | {len(k['kleine'])} | {100*k['groot_aandeel']:.0f}% |" if l and k else
                 f"| {i} | {n} | {tot[n]:.0f} | {('%s' % format(l['vraag'], ',.0f')) if l else '-'} | {len(l['kleine']) if l else '-'} | - | {('%s' % format(k['vraag'], ',.0f')) if k else '-'} | {len(k['kleine']) if k else '-'} | - |")
    L += ["", "## Top 12 in detail (kleine kanalen die winnen)", ""]
    for n in rij[:12]:
        l, k = res[n]; L += [f"### {n}", ""]
        for soort, d in (("Lang", l), ("Shorts", k)):
            if not d: continue
            kl = sorted(d["kleine"], key=lambda t: -t["views"])[:4]
            L += [f"{soort}:"] + ([f"- {t['titel']} ({t['kanaal']}, {t['abo']:,} abo) - {t['views']:,} views, {t['duur']//60} min, https://youtu.be/{t['id']}" for t in kl] or ["- geen"])
        L.append("")
    uit.write_text("\n".join(L), encoding="utf-8")
    print("\n".join(L[:len(rij) + 8])); print("KLAAR", uit)


if __name__ == "__main__":
    main()
