"""Poort (eigenaar 28 nov 2026: "dit moet elke keer goed gaan ik heb dit nu al paar keer gezegd").
Een Market Doodle-short mag pas naar de eigenaar of online als ALLE wachters in de map op 0 staan en er niets ontbreekt:
  TEKSTWACHTER.md   genoemd = gezien, spreker, gevoel, DOEN
  MOMENTWACHTER.md  wat gezegd wordt gebeurt OP DAT MOMENT in beeld (opens, rips, sits down, nobody notices ...)
  FIGUURWACHTER.md  poppetjes heel en zichtbaar (geen lijf weg achter een tafel), gebaren/handen binnen beeld
  SCENEWACHTER.md   ondergrond / maat
  TEMPOWACHTER.md   stemtempo per zin
  render.log        SHORTREGELS: alles goed, GELUIDCHECK: elk geluid hoort bij iets in beeld, LAYOUT: alles past
  momenten.jpg      beelden op de precieze spreekmomenten (zelf nakijken), TEKSTCONTROLE.jpg
  SCRIPTCHECK.md    elke zin uit script.txt met wat je ziet + waarom hij klopt, status OK (eigenaar 28 nov: "snap die zin niet")
  luidheid          -15,5 .. -12,5 LUFS, true peak <= -0,9 dB
  GELIJKWACHTER.md  beelden lijken niet te veel op eerdere video's van het kanaal (tools/gelijkwachter.py, 2 dec 2026)
  BEELDCONTROLE.md  elk beeld per figuur nagekeken: hoed op hoofd, niets zweeft/door iets heen, ... (tools/beeldcontrole.py, 3 dec 2026)
  python tools/poort.py <map> [video.mp4]   -> "POORT: OPEN" of een lijst met wat er mis is (exit 1)
"""
import re, subprocess, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from beeldcontrole import check as beeld

def poort(map_, video=None):
    m = Path(map_); fout = []
    for naam in ("TEKSTWACHTER.md", "MOMENTWACHTER.md", "FIGUURWACHTER.md", "SCENEWACHTER.md", "TEMPOWACHTER.md"):
        p = m / naam
        if not p.exists(): fout.append(f"{naam} ontbreekt (wachter niet gedraaid)"); continue
        r = re.search(r"\*\*(\d+) fout", p.read_text(encoding="utf-8"))
        if not r: fout.append(f"{naam}: geen uitslag gevonden")
        elif int(r.group(1)): fout.append(f"{naam}: {r.group(1)} fouten")
    log = (m / "render.log").read_text(encoding="utf-8", errors="replace") if (m / "render.log").exists() else ""
    for eis in ("SHORTREGELS: alles goed", "GELUIDCHECK: elk geluid hoort bij iets in beeld", "LAYOUT: alles past"):
        if eis not in log: fout.append(f"render.log: '{eis}' ontbreekt")
    for b in ("momenten.jpg", "TEKSTCONTROLE.jpg"):
        if not (m / b).exists(): fout.append(f"{b} ontbreekt (spreekmomenten / controleblad niet gemaakt)")
    sc = m / "SCRIPTCHECK.md"; st = m / "script.txt"
    if not sc.exists(): fout.append("SCRIPTCHECK.md ontbreekt (elke zin uitleggen: wat zie je, waarom klopt hij)")
    elif st.exists():
        tekst = sc.read_text(encoding="utf-8")
        for r in st.read_text(encoding="utf-8").splitlines():
            if not r.strip() or r.startswith("#") or r.startswith("STILTE"): continue
            zin = r.split("|", 2)[2].strip(); rij = next((l for l in tekst.splitlines() if l.startswith("| " + zin + " |")), None)
            if rij is None: fout.append(f"SCRIPTCHECK.md: zin ontbreekt of is anders: {zin[:60]}")
            elif not rij.rstrip().endswith("| OK |"): fout.append(f"SCRIPTCHECK.md: zin niet OK: {zin[:60]}")
    if video:
        r = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(video), "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True, errors="replace").stderr
        I = re.findall(r"I:\s+(-?[\d.]+) LUFS", r); P = re.findall(r"Peak:\s+(-?[\d.]+) dBFS", r)
        if not I: fout.append("luidheid niet te meten")
        else:
            li, pk = float(I[-1]), float(P[-1]) if P else 0.0
            if not (-15.5 <= li <= -12.5 and pk <= -0.9): fout.append(f"luidheid {li:.1f} LUFS / piek {pk:.1f} dB (moet -15,5..-12,5 en <= -0,9)")
        fout += beweging(video)
    if st.exists():
        fout += opbouw(st, video)
    fout += gelijk(m, video, "doodle")
    fout += beeld(m, video)
    return fout


# Eigenaar 2 dec 2026: "dat niet teveel lijkt op de andere qua beelden ... en dat hij ook andere scenes maakt als ze teveel op
# de andere lijken", "geld voor alles tiktok en youtube", "alle kanalen". Health Bar bleek voor 52% gelijk aan Saldo.
VENV = "C:/Users/rane/omnivoice-venv/Scripts/python.exe"


def gelijk(map_, video, kanaal):
    m = Path(map_); p = m / "GELIJKWACHTER.md"
    cmd = f"{VENV} C:/Users/rane/Documents/vox-lux-routine/tools/gelijkwachter.py check {kanaal} {video or '<mp4>'} --map {m}"
    if not p.exists():
        return [f"GELIJKWACHTER.md ontbreekt: draai {cmd}"]
    if video and Path(video).exists() and Path(video).stat().st_mtime > p.stat().st_mtime + 1:
        return [f"GELIJKWACHTER.md is ouder dan de video (opnieuw gerenderd): draai opnieuw {cmd}"]
    r = re.search(r"\*\*(\d+) fout", p.read_text(encoding="utf-8"))
    if not r:
        return ["GELIJKWACHTER.md: geen uitslag gevonden"]
    if int(r.group(1)):
        return [f"GELIJKWACHTER: {r.group(1)} scènes lijken te veel op eerdere video's van dit kanaal (zie GELIJKWACHTER.md en "
                "gelijk.jpg): maak die scènes ANDERS (ander decor/plek, camerahoek, kleuren, actie), render opnieuw en check opnieuw"]
    return []


# Eigenaar 30 nov 2026: "maak als standaard hoe de opbouw is zoals Black Friday ... de 2 die nu online staan zijn echt saai en
# gebeurt niks". Gemeten: Black Friday 12 scènewissels in 42 s, beweging 3,4, 15% stilstaand; $1/Card: 4 wissels, beweging 0,4-1,0,
# Card 79% stilstaand. Zie kanalen/marketdoodle/WHATIF-AFSPRAKEN.md "Vaste opbouw = Black Friday".
def _duur(video):
    try:
        return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(video)],
                                    capture_output=True, text=True).stdout.strip())
    except Exception:
        return 0.0


def beweging(video):
    fout, d = [], _duur(video)
    wissels = len(re.findall(r"showinfo", subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(video), "-vf",
                  "select='gt(scene,0.30)',showinfo", "-f", "null", "-"], capture_output=True, text=True, errors="replace").stderr)) - 0
    y = [float(v) for v in re.findall(r"YAVG=([\d.]+)", subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(video), "-vf",
         "scale=180:320,tblend=all_mode=difference,signalstats,metadata=print:key=lavfi.signalstats.YAVG", "-f", "null", "-"],
         capture_output=True, text=True, errors="replace").stderr)]
    if d and d <= 90:                                   # Shorts
        nodig = max(8, round(d / 5))                    # Black Friday: 12 in 42 s
        if wissels < nodig: fout.append(f"BEWEGING: maar {wissels} scènewissels in {d:.0f} s (minstens {nodig}; Black Friday had 12 in 42 s)")
    if y:
        gem, stil = sum(y) / len(y), 100 * sum(1 for v in y if v < 0.3) / len(y)
        if gem < 2.0: fout.append(f"BEWEGING: te weinig beweging in beeld (gemiddeld {gem:.1f}, minstens 2,0; Black Friday 3,4)")
        if stil > 30: fout.append(f"BEWEGING: {stil:.0f}% van de beelden staat stil (max 30%; Black Friday 15%)")
    return fout


def opbouw(script, video=None):
    if video and _duur(video) > 90: return []           # alleen voor Shorts
    regels = [r.split("|") for r in Path(script).read_text(encoding="utf-8").splitlines()
              if r.strip() and not r.startswith("#") and not r.startswith("STILTE") and r.count("|") >= 2]
    fout = []
    scenes = {r[1].strip() for r in regels if r[1].strip() != "slot"}
    sprekers = {r[0].strip() for r in regels if r[0].strip() not in ("N", "")}
    if len(regels) < 12: fout.append(f"OPBOUW: maar {len(regels)} zinnen (minstens 12, zoals Black Friday: 14)")
    if len(scenes) < 5: fout.append(f"OPBOUW: maar {len(scenes)} verschillende plekken (minstens 5; Black Friday: winkel, dozen, tent, kerst, failliet, laatst)")
    if len(sprekers) < 2: fout.append(f"OPBOUW: maar {len(sprekers)} pratend personage naast de verteller (minstens 2: Dad, Sis, You, ...)")
    return fout

def poort_uitleg(map_, video):
    """How Is That Possible? (2D-uitleg, 1 dec 2026): geen poppetjes/scènes van Doodle, dus: elke zin in SCRIPTCHECK.md OK,
    momenten.jpg (zelf nakijken), luidheid en beweging."""
    m = Path(map_); fout = []
    if not (m / "momenten.jpg").exists(): fout.append("momenten.jpg ontbreekt")
    sc, st = m / "SCRIPTCHECK.md", m / "script.txt"
    if not sc.exists() or not st.exists(): fout.append("SCRIPTCHECK.md of script.txt ontbreekt")
    else:
        tekst = sc.read_text(encoding="utf-8")
        for r in st.read_text(encoding="utf-8").splitlines():
            if not r.strip() or r.startswith("#"): continue
            zin = r.split("|", 2)[2].strip(); rij = next((l for l in tekst.splitlines() if l.startswith("| " + zin + " |")), None)
            if rij is None: fout.append(f"SCRIPTCHECK.md: zin ontbreekt: {zin[:60]}")
            elif not rij.rstrip().endswith("| OK |"): fout.append(f"SCRIPTCHECK.md: zin niet OK: {zin[:60]}")
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(video), "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True, errors="replace").stderr
    I = re.findall(r"I:\s+(-?[\d.]+) LUFS", r); P = re.findall(r"Peak:\s+(-?[\d.]+) dBFS", r)
    if not I: fout.append("luidheid niet te meten")
    else:
        li, pk = float(I[-1]), float(P[-1]) if P else 0.0
        if not (-15.5 <= li <= -12.5 and pk <= -0.9): fout.append(f"luidheid {li:.1f} LUFS / piek {pk:.1f} dB")
    return fout + beweging(video) + gelijk(m, video, "how") + beeld(m, video)


if __name__ == "__main__":
    if sys.argv[1] == "--gelijk":                       # andere kanalen: python tools/poort.py --gelijk <kanaal> <map> <mp4>
        f = gelijk(sys.argv[3], sys.argv[4] if len(sys.argv) > 4 else None, sys.argv[2])
        print("GELIJK: GOED" if not f else "GELIJK: DICHT\n" + "\n".join("- " + x for x in f)); sys.exit(1 if f else 0)
    if sys.argv[1] == "--beeld":                        # ALLE andere kanalen (Odd Towns, Blackswan, Sleep...): python tools/poort.py --beeld <map> <mp4> [log]
        f = beeld(sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else None, sys.argv[4] if len(sys.argv) > 4 else None)
        print("BEELD: GOED" if not f else "BEELD: FOUT" + chr(10) + chr(10).join("- " + x for x in f)); sys.exit(1 if f else 0)
    if sys.argv[1] == "--uitleg":                       # How Is That Possible?: python tools/poort.py --uitleg <map> <mp4>
        f = poort_uitleg(sys.argv[2], sys.argv[3])
        print("POORT: OPEN" if not f else "POORT: DICHT\n" + "\n".join("- " + x for x in f)); sys.exit(1 if f else 0)
    if sys.argv[1] == "--beweging":                     # los te gebruiken, bv. voor Odd Little Towns: python tools/poort.py --beweging <mp4>
        f = beweging(sys.argv[2])
        print("BEWEGING: GOED" if not f else "BEWEGING: TE SAAI\n" + "\n".join("- " + x for x in f)); sys.exit(1 if f else 0)
    f = poort(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else None)
    print("POORT: OPEN" if not f else "POORT: DICHT\n" + "\n".join("- " + x for x in f)); sys.exit(1 if f else 0)
