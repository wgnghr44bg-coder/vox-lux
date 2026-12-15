"""Niche-scan over een vrije lijst (eigenaar 15 dec 2026 plakte ±310 niches).
Zelfde meetmethode als niche_scan_alles.py, maar ALLES via de website (yt-dlp) zodat het bijna geen API-quota kost
(alleen videos/channels.list, ±6 punten per niche):
  lang   = 2 zoektermen, > 20 min, deze maand
  shorts = 1 zoekterm,  < 4 min, deze week
Past-bij-ons wordt geschat met vaste regels (zie PAST), geen handwerk per niche.
Hervat zichzelf (kanalen/niche/lijst-tussen.json).
Gebruik: python tools/niche_scan_lijst.py kanalen/niche/LIJST-15dec.txt
"""
import json, math, re, statistics, sys, time
from datetime import datetime
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import niche_scan as ns, niche_scan_breed as b
sys.stdout.reconfigure(encoding="utf-8")

TUSSEN = Path("kanalen/niche/lijst-tussen.json")
UIT = Path("kanalen/NICHE-LIJST.md")
STOP = {"of", "the", "and", "for", "in", "to", "a", "that", "vs", "explained", "documentaries", "documentary",
        "stories", "story", "facts", "world", "around", "most", "world's"}

# (patroon, past 0-1, waarom) - eerste die past telt. Wij: stilstaande AI-beelden/stokpoppen + stem, lokale 3D kan,
# geen echte beelden van bestaande films/fabrieken/plekken, geen echte gezichten.
PAST = [
    (r"movie|film|anime|superhero|tv series|cinema|hollywood|sci fi explained|fictional", 0.2, "beelden van films/series nodig (auteursrecht)"),
    (r"walking tour|virtual travel|street food|hotel", 0.2, "echte camerabeelden nodig"),
    (r"study with me|exam prep", 0.3, "echte camera/persoon in beeld verwacht"),
    (r"coding|computer science|mathematics|chemistry", 0.5, "schermbeelden/formules nodig, lastig met stills"),
    (r"factor|manufactur|industrial|mining|shipbuilding|aircraft|automotive|power plant|how things are made|heavy industry|mega machines|candy|chocolate", 0.3, "echte fabrieksbeelden verwacht"),
    (r"true crime|cold case|unsolved crimes|famous criminals|missing people|criminal", 0.4, "echte mensen/foto's verwacht"),
    (r"noise|rain sounds|ocean sounds|fireplace|nature sounds|sleep music|ambient", 0.9, "alleen geluid + rustig beeld, maar laag geld per view"),
    (r"sleep|bedtime", 1.0, "precies onze rustige stem + stills (Sleep Archives)"),
    (r"asmr|hypnotic|neon|geometric|fractal|infinite zoom|optical|impossible geometry|abstract|procedural|simulation|particle|morphing|low poly|visualizer|loops|miniature|mechanical transform|3d|blender", 0.6, "lokaal 3D/Blender kan, maar veel rekentijd"),
    (r"history|historical|ancient|mytholog|gods|civilization|wars|dictator|assassination|royal|forgotten|lost cit|medieval|heist|fraud|scam|escape", 0.9, "stills/stokpoppen + stem werken goed"),
    (r"mystery|mysteries|paranormal|haunted|cursed|ufo|alien|cryptid|bigfoot|creepy|secret societ|disappear|strange recordings|unexplained", 0.8, "stills + spanning"),
    (r"what if|alternate|alternative|future|apocalyp|zombie|invasion|parallel|simulation theory|time travel|colonization|terraform|end of the world|1000 years", 0.8, "Doodle-stijl What If werkt"),
    (r"abandoned|ghost town|town|village|island|border|isolated|forbidden|dangerous places|underground|landmark|countr|geograph|places|destinations|cultures", 0.8, "Odd Little Towns-terrein"),
    (r"psycholog|behavior|mind|brain|bias|habit|success|failure|memory|dream|subconscious|emotional|instinct|body language|manipulation|social experiment", 0.7, "stills + stem, veel AI-concurrentie"),
    (r"business|company|corporate|billionaire|startup|financ|money|econom|banking|stock|etf|passive income|wealth|luxury|brand|marketing", 0.7, "Money Is Sneaky-terrein; geen beleggingsadvies"),
    (r"space|black hole|astronom|quantum|physics|science|genetic|biolog|evolution|neuro|medical|experiment|discoveries|kitchen science|food science", 0.7, "uitleg met stills kan, grote kanalen bewegen"),
    (r"animal|shark|snake|insect|predator|wildlife|creature|dinosaur|prehistoric|extinct|deep sea|ocean", 0.6, "kijkers verwachten bewegende dieren"),
    (r"survival|survive|bushcraft|off grid|expedition|wilderness|preparedness|remote living|shelter", 0.6, "veel echte buitenbeelden; verhalen met stills kan"),
    (r"ai |ai$|^ai|artificial|robot|technolog|invention|machine|engineering|cyber|internet|dark web|viral", 0.6, "stills + stem kan"),
    (r"learn|study|education|educational|explainer|knowledge|facts|did you know|skills|thinking|literacy|"
     r"problem solving|memory|brain training|explained|language", 0.7, "uitleg met stills/stokpoppen + stem kan"),
    (r"food|cooking|bread|foods", 0.4, "echte kookbeelden verwacht"),
    (r"philosoph|stoic|wisdom|life", 0.8, "stills + stem, veel AI-kanalen"),
    (r"nature|weather|disaster", 0.6, "concurrenten gebruiken echt beeld"),
]


def past(naam):
    n = naam.lower()
    for p, f, w in PAST:
        if re.search(p, n):
            return f, w
    return 0.6, "onbekend, gemiddeld"


def woorden(naam):
    ws = [w for w in re.findall(r"[a-z0-9']+", naam.lower()) if w not in STOP and len(w) > 2]
    vorm = set(ws)
    for w in ws:  # simpele meervoud/enkelvoud
        vorm.add(w[:-1] if w.endswith("s") else w + "s")
    return sorted(vorm) or [naam.lower()]


def termen(naam):
    n = naam.lower()
    if re.search(r"noise|sounds|music|asmr|animation|loops|visuali|tour|travel", n):
        return n, n + " 10 hours" if "noise" in n or "sounds" in n else n + " compilation", n
    return n, n + " documentary", n


def zoek_lang(term):
    for poging in range(3):
        ids = b.zoek(term, b.SP_LANG, 30)
        if ids:
            return ids
        print("  leeg/429, wacht", 60 * (poging + 1), "s:", term, flush=True)
        time.sleep(60 * (poging + 1))
    return []


def kans(l, k):
    s = 0
    if l:
        kl = l["kleine"]
        med = statistics.median([r["views"] for r in kl]) if kl else 0
        s += len(kl) * math.log10(1 + med) * (1 - l["groot_aandeel"]) + math.log10(1 + l["vraag"])
    if k:
        s += len(k["kleine"]) * 2
    return s


def ververs_bij_401():
    """De API-sleutel verloopt na een uur: bij 401 een nieuwe halen en opnieuw proberen."""
    oud_g = ns.g

    def g(pad, **q):
        try:
            return oud_g(pad, **q)
        except Exception as e:  # noqa: BLE001
            if "401" not in str(e):
                raise
            ns.T = ns.token()
            return oud_g(pad, **q)
    ns.g = g
    b.ns.g = g


def main():
    ververs_bij_401()
    lijst = list(dict.fromkeys(r.strip() for r in Path(sys.argv[1]).read_text(encoding="utf-8").splitlines() if r.strip()))
    ns.T = ns.token()
    res = json.loads(TUSSEN.read_text(encoding="utf-8")) if TUSSEN.exists() else {}
    for ronde in (1, 2):
        for i, naam in enumerate(lijst, 1):
            if res.get(naam, {}).get("klaar"):
                continue
            t1, t2, tk = termen(naam)
            w = woorden(naam)
            try:
                r = res.get(naam, {})
                if "lang" not in r:
                    ids = zoek_lang(t1); time.sleep(8); ids += zoek_lang(t2); time.sleep(8)
                    r["lang"] = b.meet(ids, w, False, 33) if ids else None
                if "kort" not in r:
                    ids = b.zoek(tk + " #shorts", b.SP_KORT, 40); time.sleep(8)
                    r["kort"] = b.meet(ids, w, True, 8) if ids else None
                r["klaar"] = True
                res[naam] = r
                print(f"ok {i}/{len(lijst)} {naam}", flush=True)
            except Exception as e:  # noqa: BLE001
                if "quota" in str(e).lower():
                    print("QUOTA OP: morgen hervatten", flush=True)
                    TUSSEN.write_text(json.dumps(res, ensure_ascii=False, default=str), encoding="utf-8")
                    schrijf(lijst, res)
                    sys.exit(2)
                print("fout", naam, str(e)[:150], flush=True)
            TUSSEN.write_text(json.dumps(res, ensure_ascii=False, default=str), encoding="utf-8")
            if i % 25 == 0:
                schrijf(lijst, res)
        if all(res.get(n, {}).get("klaar") for n in lijst):
            break
        print("ronde 2 over 5 min voor wat mislukte", flush=True)
        time.sleep(300)
    schrijf(lijst, res)
    print("KLAAR")


def schrijf(lijst, res):
    rij = []
    for naam in lijst:
        r = res.get(naam)
        if not r or not r.get("klaar"):
            continue
        l, k = r.get("lang"), r.get("kort")
        f, why = past(naam)
        rij.append((naam, l, k, kans(l, k), f, why))
    rij.sort(key=lambda x: -x[3] * x[4])
    L = [f"# Niche-scan eigen lijst ({datetime.now():%d-%m-%Y %H:%M}), {len(rij)}/{len(lijst)} gemeten", "",
         "Zelfde formule als NICHE-ALLES.md. Kans = kleine winnaars lang x log(mediaan) x (1 - aandeel >1M) + log(vraag/dag) + 2 x kleine winnaars shorts.",
         "Past = geschat met vaste regels (tools/niche_scan_lijst.py). Shorts hier via de website (deze week), dus niet 1-op-1 gelijk aan NICHE-ALLES.", "",
         "| # | Niche | Eind | Kans | Past | Lang: vraag/dag | Lang: kleine winnaars | Mediaan kleine winnaars | % >1M | Shorts: kleine winnaars | Waarom past/niet |",
         "|---|---|---|---|---|---|---|---|---|---|---|"]
    for i, (n, l, k, ka, f, why) in enumerate(rij, 1):
        kl = l["kleine"] if l else []
        L.append(f"| {i} | {n} | {ka * f:.0f} | {ka:.0f} | {f:.1f} | {format(l['vraag'], ',.0f') if l else '-'} | {len(kl)} | "
                 f"{format(statistics.median([r['views'] for r in kl]), ',.0f') if kl else '-'} | "
                 f"{format(100 * l['groot_aandeel'], '.0f') + '%' if l else '-'} | {len(k['kleine']) if k else '-'} | {why} |")
    L += ["", "## Voorbeelden top 15", ""]
    for n, l, k, ka, f, why in rij[:15]:
        L += [f"### {n}", ""]
        for soort, d in (("Lang", l), ("Shorts", k)):
            if not d:
                continue
            kl = sorted(d["kleine"], key=lambda t: -t["views"])[:3]
            L += [f"{soort}:"] + ([f"- {t['titel'][:90]} ({t['kanaal']}, {t['abo']:,} abo) - {t['views']:,} views, "
                                   f"{t['duur'] // 60} min, https://youtu.be/{t['id']}" for t in kl] or ["- geen kleine winnaars"])
        L.append("")
    UIT.write_text("\n".join(L), encoding="utf-8")


if __name__ == "__main__":
    main()
