"""Haalt alleen de bruikbare sfeergeluiden uit de gratis Sonniss GDC-bundels (slaapgeluid-kanaal, 15 dec 2026).

De officiële server (downloads.sonniss.com) heeft een Cloudflare-controle; de officiële spiegel ftpmirror.your.org
(genoemd op sonniss.com/gameaudiogdc) staat deelverzoeken toe, dus we lezen alleen de inhoudsopgave van elke zip
en downloaden alleen de bestanden die we nodig hebben. Licentie: commercieel gebruik (ook YouTube met geld) mag,
geen naamsvermelding nodig; niet als losse geluidsbibliotheek doorgeven, niet voor AI-training.

  python tools/sonniss_haal.py lijst              # inhoud van alle zips -> ~/vox-lux-geluiden/sonniss-index.json
  python tools/sonniss_haal.py zoek               # toont wat bij de sfeerwoorden past (+ totale grootte)
  python tools/sonniss_haal.py haal [--max-gb 15] # downloadt die bestanden naar ~/vox-lux-geluiden/sonniss-extra/
"""
import json, re, sys, urllib.parse
from pathlib import Path

from remotezip import RemoteZip

sys.stdout.reconfigure(encoding="utf-8")
SPIEGEL = "https://ftpmirror.your.org/pub/misc/"
MAPPEN = ["sonniss", "sonniss2016", "sonniss2017", "sonniss2018", "sonniss2019", "sonniss2020"]
HOME = Path.home() / "vox-lux-geluiden"; INDEX = HOME / "sonniss-index.json"; UIT = HOME / "sonniss-extra"

# Sfeer die we zoeken (slaap/ASMR), per soort; harde, enge of moderne geluiden weg.
SOORTEN = {
    "regen": r"\brain|drizzle|downpour|raindrop",
    "onweer": r"thunder",
    "vuur": r"small fire|sm fire|fire low intensity|firecracklingin|fire in metal stove|camp, fire|fireplace|campfire|bonfire|hearth|wood ?stove|fire crackl|crackling fire|fire burn|burning (wood|log)|\bfire\b.*(small|medium|large|loop|amb)",
    "wind": r"\bwind\b|blizzard|snow ?storm|gust",
    "zee": r"waves|\bsurf\b|sea ?wash|seashore|\bshore|ocean|beach|lapping|\bsea\b",
    "water": r"stream|creek|brook|\briver|waterfall|drips?\b|dripping",
    "nacht": r"cricket|\bowl|frog|night.*(forest|wood|country)|(forest|wood).*night",
    "binnen": r"tavern|\bpub\b|\binn\b|walla|dining|\bcaf[eé]|restaurant|room ?tone|library",
    "schip": r"\bship|hull|rigging|\bsail|rope creak|wooden boat|harbou?r|\bdock",
    "trein": r"steam (train|engine|locomotive)|locomotive|train interior|train onboard",
    "klok": r"clock|church bell|cathedral|monastery|\bbells? toll",
    "paard": r"horse|hoof|hooves|carriage|cart",
}
NIET = (r"gun|weapon|explosi|impact|\bhit|punch|gore|scream|monster|creature|horror|zombie|sci-?fi|laser|"
        r"\bui\b|interface|button|click|whoosh|riser|alarm|siren|police|\bcar\b|engine start|motor|drill|chainsaw|glitch|"
        r"magic|spell|robot|alien|footstep|foley|cartoon|baby|bark|growl|helicopter|\bjet\b|airplane|plane|"
        r"monster|spell|onbrd|onboard_|pontiac|dodge|ford|chevrolet|harley|audi|corsair|fireworks|drone|synth|designed|stinger|"
        r"b ?format|ambix|ambisonic|5\.1|7\.1|cheer|rally|concert|stadium|traffic|metro|subway|highway|war\b|battle|"
        r"nightmare|scary|eerie|creepy|horn|squeak|balloon|cowbell|\btoy|kids|children")
WEL = "|".join(f"(?:{v})" for v in SOORTEN.values())


def soort(n):
    for k, v in SOORTEN.items():
        if re.search(v, n): return k
    return None


def url(m, z): return SPIEGEL + m + "/" + z


def lijst():
    index = json.loads(INDEX.read_text(encoding="utf-8")) if INDEX.exists() else {}
    import urllib.request
    for m in MAPPEN:
        html = urllib.request.urlopen(SPIEGEL + m + "/", timeout=60).read().decode("utf-8", "ignore")
        for z in sorted(set(re.findall(r'href="([^"]+\.zip)"', html))):
            sleutel = m + "/" + z
            if sleutel in index: continue
            try:
                with RemoteZip(url(m, z)) as rz:
                    index[sleutel] = [(i.filename, i.file_size) for i in rz.infolist() if not i.is_dir()]
                print(f"{sleutel}: {len(index[sleutel])} bestanden", flush=True)
            except Exception as e:
                print(f"{sleutel}: FOUT {e}", flush=True)
            INDEX.write_text(json.dumps(index), encoding="utf-8")


def zoek():
    index = json.loads(INDEX.read_text(encoding="utf-8")); uit = []; gezien = set()
    for z, bestanden in index.items():
        for naam, grootte in bestanden:
            sleutel = (naam.rsplit("/", 1)[-1].lower(), grootte)
            if sleutel in gezien: continue                  # 2015 staat er twee keer in (los en in delen)
            gezien.add(sleutel)
            n = naam.lower().replace("_", " ").replace("-", " ").replace("digital rain lab", "")   # maker, geen regen
            if not n.endswith((".wav", ".flac", ".aif", ".aiff")): continue
            if re.search(WEL, n) and not re.search(NIET, n) and 2_000_000 < grootte < 400_000_000:  # geen snippers/reuzen
                uit.append((z, naam, grootte))
    return uit


VOLGORDE = ["vuur", "regen", "onweer", "binnen", "nacht", "klok", "paard", "schip", "trein", "water", "zee", "wind", None]


def een(item):
    z, naam = item; m, zn = z.split("/", 1); d = UIT / urllib.parse.unquote(zn)[:-4] / naam
    if d.exists(): return
    d.parent.mkdir(parents=True, exist_ok=True); tmp = d.with_suffix(d.suffix + ".deel")
    for poging in range(3):
        try:
            with RemoteZip(url(m, zn)) as rz, rz.open(naam) as bron, open(tmp, "wb") as f:
                while blok := bron.read(1 << 20): f.write(blok)
            tmp.replace(d); print("  ", naam, flush=True); return
        except Exception as e:
            print("   opnieuw", naam, e, flush=True)


def haal(max_gb):
    from concurrent.futures import ThreadPoolExecutor
    def prio(r): return (VOLGORDE.index(soort(r[1].lower().replace("_", " ").replace("-", " ").replace("digital rain lab", ""))), r[2])
    keus = sorted(zoek(), key=prio); totaal = 0; lijst = []
    for z, naam, g in keus:
        if totaal + g > max_gb * 1e9: continue
        totaal += g; lijst.append((z, naam))
    print(f"{len(lijst)} bestanden, {totaal/1e9:.1f} GB", flush=True)
    with ThreadPoolExecutor(6) as ex: list(ex.map(een, lijst))
    print("KLAAR", flush=True)


if __name__ == "__main__":
    if sys.argv[1] == "lijst": lijst()
    elif sys.argv[1] == "zoek":
        r = zoek(); print(len(r), "bestanden,", f"{sum(x[2] for x in r)/1e9:.1f} GB")
        import collections; c = collections.Counter(); g = collections.Counter()
        for z, n, gr in r:
            k = soort(n.lower().replace("_", " ").replace("-", " ")); c[k] += 1; g[k] += gr
        for k in c: print(f"  {k}: {c[k]} bestanden, {g[k]/1e9:.1f} GB")
        for z, n, g in r[:: max(1, len(r) // 60)]: print(f"  {g/1e6:6.0f} MB  {n}")
    elif sys.argv[1] == "haal":
        haal(float(sys.argv[sys.argv.index("--max-gb") + 1]) if "--max-gb" in sys.argv else 15)
