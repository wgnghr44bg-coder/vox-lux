"""BEELDCONTROLE voor ALLE video's van ALLE kanalen (eigenaar 3 dec 2026: "zorg gewoon dat het niet meer gebeurt dus er moet
een beeld controlle zijn voor alles"). Aanleiding: hoge hoed van de burgemeester zweefde 29 cm boven zijn hoofd in de crush-short;
momenten.jpg was wel bekeken maar niet per figuur.

Stap 1  python tools/beeldcontrole.py maak <video.mp4> --map <videomap> [--elke 1.5]
        -> <map>/beeldcontrole/blad_NN.jpg (4 beelden per blad, groot, met tijd) + <map>/BEELDCONTROLE.md (lege tabel)
Stap 2  Bekijk ELK blad zelf (Read) en loop per beeld de vaste lijst af (LIJST hieronder). Vul in BEELDCONTROLE.md per beeld
        in wat je ziet en zet de laatste kolom op OK of FOUT: <wat>. Bij FOUT: herstellen, opnieuw renderen, opnieuw vanaf stap 1.
        Als alles OK is: zet bovenaan **0 fouten**.
Stap 3  python tools/beeldcontrole.py check <videomap> <video.mp4> [--log render-log.txt]
        -> BEELD: GOED (exit 0) of BEELD: FOUT + lijst (exit 1). tools/poort.py eist dit ook.
"""
import re, subprocess, sys, argparse
from pathlib import Path

LIJST = [
    "1. Hoofddeksel (hoed, pet, muts, kroon, helm) zit OP het hoofd: geen kier, niet erin gezakt, niet scheef ernaast.",
    "2. Niets zweeft: mensen staan met hun voeten op de grond, voorwerpen staan/liggen op iets of hangen ergens aan (behalve als het expres valt/vliegt).",
    "3. Niets gaat door iets heen: geen lichaam door vloer, muur, dak (auto!), meubel of ander persoon; geen voorwerp door een hand. Binnenkant van auto/bus/lift is hol: geen massief blok of fel wit vlak in de cabine (leek op 4 dec een laag zand).",
    "4. Wat iemand vasthoudt zit IN de hand (niet ernaast of erboven); gebaren kloppen met wat er gezegd wordt.",
    "5. Geen dubbele, halve of verdwenen figuren/voorwerpen; niemand half uit beeld zonder reden.",
    "6. Tekst, labels en ondertitels: niet afgesneden, niet over gezichten, goed gespeld, juiste naam boven de juiste persoon.",
    "7. Maten kloppen: mens naast deur, auto, bus, dier; niets reuzengroot of piepklein zonder reden.",
    "8. Het beeld laat zien wat op dat moment gezegd wordt (richting, aantal, kleur, wie). Wordt gezegd dat iemand iets doet (achteruit lopen!), dan moet je dat ook echt zien (4 dec: Leo 'walks backwards' maar liep zichtbaar vooruit).",
    "9. Gezicht past bij de stem: juichen = blije wijd open lachmond, boos = boze wenkbrauwen, schrikken = open mond; geen rustig gezicht bij een enthousiaste stem (4 dec kermis).",
    "10. Mond en beeld lopen gelijk met de stem (mond open als iemand praat, dicht in de stilte); niet een halve seconde achter (Godot: eerste 15 opwarmbeelden overslaan).",
]
VERHAAL = [   # eigenaar 5 dec 2026 over de zee-short: "wat er nu staat is raar" - de regel werd nergens uitgelegd
    "V1. Regel EN gevolg staan samen in de eerste zin (binnen 3 s): wat mag niet/moet, en wat er dan gebeurt (\"if you look at the sea, the sea comes closer\"), niet alleen \"nobody may look at the sea\".",
    "V2. Een kijker die niets weet snapt na 3 s WAAROM de mensen doen wat ze doen; alles wat daarna gebeurt volgt logisch uit die regel.",
    "V3. Niets raars dat niet uitgelegd wordt (bord, teller, stijgend water...): elk ding in beeld heeft een reden die je hoort of ziet.",
    "V4. KIJKERSTEST: een aparte helper (Agent-tool) kreeg ALLEEN de gesproken tekst en snapte regel + gevolg zoals bedoeld, niets onduidelijk, score >= 8. Zet zijn antwoord hieronder.",
]
KOP = "| t (s) | blad | wat zie ik | uitslag |\n|---|---|---|---|\n"


def duur(video):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(video)], capture_output=True, text=True)
    return float(r.stdout.strip())


def maak(video, map_, elke=1.5):
    m = Path(map_); d = m / "beeldcontrole"; d.mkdir(parents=True, exist_ok=True)
    for oud in d.glob("*.jpg"): oud.unlink()
    from PIL import Image, ImageDraw, ImageFont
    T = duur(video); tijden = []; t = 0.3
    while t < T - 0.1: tijden.append(round(t, 2)); t += elke
    try: font = ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf", 34)
    except Exception: font = ImageFont.load_default()
    rijen = []
    for b in range(0, len(tijden), 4):
        groep = tijden[b:b + 4]; plaatjes = []
        for t in groep:
            uit = d / f"_t{t:.2f}.png"
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(t), "-i", str(video), "-frames:v", "1", "-vf", "scale=600:-2", str(uit)], check=True)
            plaatjes.append(Image.open(uit).convert("RGB"))
        w, h = plaatjes[0].size
        blad = Image.new("RGB", (w * 2 + 10, h * 2 + 10), "#000")
        for i, (t, p) in enumerate(zip(groep, plaatjes)):
            x, y = (i % 2) * (w + 10), (i // 2) * (h + 10); blad.paste(p, (x, y))
            ImageDraw.Draw(blad).rectangle([x, y, x + 150, y + 48], fill="#000"); ImageDraw.Draw(blad).text((x + 8, y + 6), f"{t:.1f} s", font=font, fill="#ffd166")
        naam = f"blad_{b // 4 + 1:02d}.jpg"; blad.save(d / naam, quality=88)
        rijen += [f"| {t:.1f} | {naam} | ? | ? |" for t in groep]
    for p in d.glob("_t*.png"): p.unlink()
    md = (f"# BEELDCONTROLE {Path(video).name}\n\n**? fouten**\n\nLoop bij ELK beeld deze lijst af (per figuur, niet in één oogopslag):\n"
          + "\n".join("- " + x for x in LIJST) + "\n\n## Verhaal (lees het script als een kijker die NIETS weet)\n" + "\n".join("- " + x + " -> ?" for x in VERHAAL)
          + "\nZijn alle drie JA: zet hier op een eigen regel `VERHAAL: GOED`. Anders: script herschrijven, stem en beeld opnieuw.\n\nUitslag per beeld: `OK` of `FOUT: <wat>`.\n\n" + KOP + "\n".join(rijen) + "\n")
    (m / "BEELDCONTROLE.md").write_text(md, encoding="utf-8")
    print(f"{len(tijden)} beelden op {(len(tijden) + 3) // 4} bladen in {d}; vul BEELDCONTROLE.md in")


def check(map_, video=None, log=None):
    m = Path(map_); p = m / "BEELDCONTROLE.md"; fout = []
    if not p.exists():
        return [f"BEELDCONTROLE.md ontbreekt: draai python tools/beeldcontrole.py maak <mp4> --map {m} en vul hem in"]
    if video and Path(video).exists() and p.stat().st_mtime < Path(video).stat().st_mtime:
        fout.append("BEELDCONTROLE.md is ouder dan de video: opnieuw maken en nakijken")
    tekst = p.read_text(encoding="utf-8")
    r = re.search(r"\*\*(\d+) fout", tekst)
    if not r: fout.append("BEELDCONTROLE.md: bovenaan staat geen **0 fouten** (nog niet ingevuld?)")
    elif int(r.group(1)): fout.append(f"BEELDCONTROLE: {r.group(1)} fouten")
    if "## Verhaal" in tekst and not re.search(r"^VERHAAL: GOED", tekst, re.M):
        fout.append("VERHAAL: niet goedgekeurd (V1-V3: regel + gevolg in de eerste zin, logisch, niets onverklaard)")
    rij = [l for l in tekst.splitlines() if re.match(r"\|\s*[\d.]+\s*\|\s*blad_", l)]
    if not rij: fout.append("BEELDCONTROLE.md: geen beelden in de tabel")
    for l in rij:
        k = [x.strip() for x in l.strip().strip("|").split("|")]
        if len(k) < 4 or k[2] in ("", "?"): fout.append(f"BEELDCONTROLE: beeld {k[0]} s niet beschreven")
        elif k[3] != "OK": fout.append(f"BEELDCONTROLE: beeld {k[0]} s: {k[3]}")
    if video and Path(video).exists() and rij:
        verwacht = int((duur(video) - 0.4) / 1.5) + 1
        if len(rij) < verwacht * 0.9: fout.append(f"BEELDCONTROLE: maar {len(rij)} beelden nagekeken, verwacht ±{verwacht}")
    if not log and (m / "render.log").exists(): log = m / "render.log"   # 3D-wachters uit de render-log (render met --log=verbose, kopie als <map>/render.log)
    if log and Path(log).exists():
        lt = Path(log).read_text(encoding="utf-8", errors="replace")
        for l in sorted(set(re.findall(r"(HOEDWACHTER: hoed zonder hoofd[^\"]*|ZWEEFWACHTER: [^\"]*niets eronder[^\"]*|RUIMTEWACHTER: [^\"]*)", lt)))[:8]:
            fout.append("render-log: " + l.strip())
    return fout


if __name__ == "__main__":
    a = argparse.ArgumentParser(); a.add_argument("stap", choices=["maak", "check"]); a.add_argument("x"); a.add_argument("y", nargs="?")
    a.add_argument("--map"); a.add_argument("--elke", type=float, default=1.5); a.add_argument("--log")
    o = a.parse_args()
    if o.stap == "maak":
        maak(o.x, o.map or str(Path(o.x).parent), o.elke)
    else:
        f = check(o.x, o.y, o.log)
        print("BEELD: GOED" if not f else "BEELD: FOUT\n" + "\n".join("- " + x for x in f)); sys.exit(1 if f else 0)
