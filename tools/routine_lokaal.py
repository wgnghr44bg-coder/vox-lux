"""De routine zonder Claude (eigenaar 8 nov 2026: "alles automatisch en via de pc", "zonder Claude", "extra controle op
verkeerde beelden"). Doet wat stories/PROMPT-ROUTINE-PC.md beschrijft, met gewone programma's en lokale modellen:

 1. git pull; een hangende video (status "bezig (... routine-lokaal)") eerst afmaken
 2. de eerstvolgende open plek kiezen (di/do/zo 21:00, minstens 2 dagen vooruit): een script-klaar met die datum, anders
    (vrije plek) het eerste reservescript; nog niet omgebouwd -> tools/scriptgen/generator.py
 3. status "bezig", push
 4. ComfyUI starten indien nodig, beelden maken (comfy_batch), dubbele beeldcontrole (tools/beeldcheck.py)
 5. thumbnail (gekozen bestand, of 3 maken en de beste kiezen zonder uren)
 6. tools/b1_check.py en tools/check_afwisseling.py
 7. stem (engine_stem) + tekstcontrole met herstel, montage (montage_engine.sh), QC
 8. uploaden en controleren (tools/vervang_video.py), planning "klaar", opruimen
Bij elke fout: niets online, status terug naar script-klaar, melding in stories/ROUTINE-LOG.md.

  python tools/routine_lokaal.py            # één video
  python tools/routine_lokaal.py --plan     # alleen laten zien welke video en welke datum
"""
import datetime, json, re, subprocess, sys, time
from pathlib import Path

import requests

HIER = Path(__file__).resolve().parent
REPO = HIER.parent
STORIES = REPO / "stories"
OMNI = r"C:/Users/rane/omnivoice-venv/Scripts/python.exe"
BASH = r"C:\Program Files\Git\bin\bash.exe"
COMFY_BAT = r"C:\Users\rane\Downloads\ComfyUI_windows_portable_nvidia\ComfyUI_windows_portable\run_nvidia_gpu.bat"
sys.path.insert(0, str(HIER / "scriptgen"))


def log(t):
    r = f"- {datetime.datetime.now():%Y-%m-%d %H:%M} routine-lokaal: {t}\n"
    print(r, end="", flush=True)
    with open(STORIES / "ROUTINE-LOG.md", "a", encoding="utf-8") as f:
        f.write(r)


def klaar_seintje(m, datum):
    """Eigenaar 24 nov 2026: "geef seintje via ntfy als video klaar is". Alleen titel en datum, geen privégegevens.
    28 nov 2026 (eigenaar: alle drie de kanalen automatisch): seintje met Bekijk- en Nee-knop (tools/doodle_seintje.py,
    geen reactie = vanzelf online; Nee = blijft privé). Lukt dat niet, dan het oude seintje zonder knoppen."""
    try:
        vid = re.search(r"youtu\.be/([A-Za-z0-9_-]{11})", planning(m)[0])
        titel = (re.search(r"^titel\s+(.+?)\s*\|", planning(m)[0], re.M) or [None, m.name])[1]
        if vid:
            sys.path.insert(0, str(HIER)); import doodle_seintje
            doodle_seintje.aankondig(vid.group(1), "", titel, "sleep"); return
    except BaseException as e:
        log(f"{m.name}: seintje met Nee-knop mislukt ({e}), gewoon seintje")
    try:
        import json, urllib.request
        inst = json.loads((Path.home() / ".swan-ntfy.json").read_text()); topic = inst["topic"]
        if inst.get("stil"): return                       # 28 nov: eigenaar wil geen berichten
        titel = (re.search(r"^titel\s+(.+?)\s*\|", planning(m)[0], re.M) or [None, m.name])[1]
        req = urllib.request.Request(f"https://ntfy.sh/{topic}",
                                     data=f"{titel}\nKlaar en ingepland op YouTube: {datum} 21:00".encode("utf-8"),
                                     headers={"Title": "Video klaar: Sleep Archives", "Tags": "white_check_mark"})
        urllib.request.urlopen(req, timeout=20)
    except Exception as e:
        log(f"{m.name}: klaar-seintje niet verstuurd ({e})")


def run(cmd, **kw):
    print("$", " ".join(map(str, cmd))[:200], flush=True)
    return subprocess.run(cmd, cwd=REPO, capture_output=True, text=True, encoding="utf-8", errors="replace", **kw)


def git_push(paden, boodschap):
    # 15 nov 2026: via de wachtrij (tools/gitveilig.py), zodat de keten niet botst met dashboard/Claude (half
    # afgemaakte rebase door een open bestand); vroeger rechtstreeks git add/commit/pull/push
    from gitveilig import bewaar
    paden = [p for p in paden if Path(p).is_file()]            # alleen losse bestanden, nooit een hele map
    print("$ git (gitveilig)", boodschap, flush=True)
    bewaar(paden, boodschap)


def git_pull():
    git_push([], "")                                         # niets te committen: alleen veilig pull + push


def planning(m):
    t = (m / "planning.txt").read_text(encoding="utf-8") if (m / "planning.txt").exists() else ""
    d = re.search(r"^datum\s+\S+\s+(\d{4}-\d{2}-\d{2})", t, re.M)
    s = (re.search(r"^status\s+(.+)$", t, re.M) or [None, ""])[1]
    return t, (d.group(1) if d else ""), s


def zet_status(m, status):
    t = (m / "planning.txt").read_text(encoding="utf-8")
    (m / "planning.txt").write_text(re.sub(r"^status .*$", f"status   {status}", t, count=1, flags=re.M), encoding="utf-8")


def kies(alleen_kijken=False):
    # hangende video eerst
    for m in STORIES.iterdir():
        if m.is_dir() and "routine-lokaal" in planning(m)[2] and planning(m)[2].startswith("bezig"):
            return m, planning(m)[1]
    bezet = {planning(m)[1] for m in STORIES.iterdir() if m.is_dir() and planning(m)[1]}
    dag = datetime.date.today() + datetime.timedelta(days=2)
    for _ in range(60):
        if dag.weekday() in (1, 3, 6):                      # di + do + zo 21:00 (eigenaar 19 dec: 3x per week, Sleep = hoofdkanaal voor kijkuren)
            d = dag.isoformat()
            klaar = [m for m in STORIES.iterdir() if m.is_dir() and planning(m)[1] == d and planning(m)[2].startswith("script-klaar")]
            if klaar:
                return klaar[0], d
            if d not in bezet:                              # vrije plek: eerste reservescript
                res = sorted(m for m in STORIES.iterdir() if m.is_dir() and "reserve" in planning(m)[0]
                             and planning(m)[2].startswith("script-klaar"))
                if res and alleen_kijken:
                    return res[0], d
                if res:
                    t = planning(res[0])[0]
                    dagnaam = ["ma", "di", "wo", "do", "vr", "za", "zo"][dag.weekday()]
                    (res[0] / "planning.txt").write_text(re.sub(r"^datum .*$", f"datum    {dagnaam} {d} 21:00 NL", t, count=1,
                                                                flags=re.M), encoding="utf-8")
                    return res[0], d
        dag += datetime.timedelta(days=1)
    return None, None


def comfy_aan():
    try:
        requests.get("http://127.0.0.1:8188/system_stats", timeout=5)
        return True
    except Exception:
        subprocess.Popen(["cmd", "/c", COMFY_BAT], cwd=str(Path(COMFY_BAT).parent), creationflags=0x08000000)
        for _ in range(60):
            time.sleep(10)
            try:
                requests.get("http://127.0.0.1:8188/system_stats", timeout=5)
                return True
            except Exception:
                pass
    return False


def ollama_aan():
    """15 nov 2026: na een herstart van de pc draaide Ollama soms niet (scriptcontrole en beeldcontrole hebben hem nodig)."""
    try:
        requests.get("http://127.0.0.1:11434/api/tags", timeout=5)
        return True
    except Exception:
        app = Path.home() / "AppData" / "Local" / "Programs" / "Ollama" / "ollama app.exe"
        subprocess.Popen([str(app)] if app.exists() else ["ollama", "serve"], creationflags=0x08000000)
        for _ in range(30):
            time.sleep(5)
            try:
                requests.get("http://127.0.0.1:11434/api/tags", timeout=5)
                return True
            except Exception:
                pass
    return False


def thumbnail(m, plan_t):
    # stijl v3 (13 nov 2026, eigenaar: Babylon-thumbnail werkt): grote tekst onder het maanlogo; sinds 14 nov (vast):
    # één scène met het kenmerkende beeld groot rechts plus mensen van toen die doen wat er gebeurde; geen losse vrouw; zie tools/thumbnail_v3.py. Lukt dat niet: de oude manier.
    if (m / "thumbnail-v3.jpg").exists():
        return m / "thumbnail-v3.jpg"
    try:
        import llm, thumbnail_v3
        # 14 nov 2026: de regel 'thumbnail kenmerk:' (kenmerkend beeld + mensen van toen) gaat voor oude thumbnail-regels
        regel = (re.search(r"^thumbnail kenmerk:\s*(.+)$", plan_t, re.M) or re.search(r"^thumbnail (.+)$", plan_t, re.M) or [None, ""])[1]
        titel = (re.search(r"^titel\s+(.+?)\s*\|", plan_t, re.M) or [None, m.name])[1]
        onderwerp = (re.search(r"^onderwerp\s+(.+)$", plan_t, re.M) or [None, titel])[1]
        a = json.loads(re.search(r"\{.*\}", llm.vraag(
            f"A YouTube thumbnail for a calm history video: '{titel}' ({onderwerp}). Scene idea: {regel}\n"
            'Answer only JSON: {"regel1": "1-2 word subject in CAPITALS, e.g. BABYLON or OREGON TRAIL", '
            '"regel2": "the year or era in capitals, e.g. 600 BC or 1846", '
            '"kenmerk": "the ONE image everyone instantly links to this story, large and recognisable, e.g. the golden '
            'mask of Tutankhamun, the blue Ishtar Gate, the Titanic at sea, a covered wagon on the Oregon Trail; a person '
            'only if the story is about that real person; never a generic young woman; in English", '
            '"moment": "the people of that time doing what happened in the story, beside or around it, with their period '
            'clothes and what they hold or do, e.g. ancient Egyptian priests carrying offerings into the tomb, a Dust '
            'Bowl family loading their truck; calm, not violent; in English", '
            '"achtergrond": "a calm, fitting setting behind it, in English"}',
            temp=0.2, max_tokens=260), re.S).group(0))
        r1, r2 = thumbnail_v3.regels_netjes(a["regel1"], a["regel2"])
        v3 = thumbnail_v3.maak_voor_map(m, r1, r2, a["kenmerk"], a["achtergrond"], moment=a.get("moment", ""))
        if v3:
            log(f"{m.name}: thumbnail v3 gemaakt ({a['regel1']} {a['regel2']})")
            return v3
        log(f"{m.name}: thumbnail v3 lukte niet (alle beelden afgekeurd), oude stijl")
    except Exception as e:
        log(f"{m.name}: thumbnail v3 mislukt ({str(e)[:100]}), oude stijl")
    g = re.search(r"thumbnail gekozen[^\n]*?([\w/.-]+\.jpg)", plan_t)
    if g:
        p = REPO / g.group(1) if "/" in g.group(1) else m / g.group(1)
        if p.exists() and not toont_uren(p):              # door de eigenaar gekozen: houden, behalve met uren erop
            return p
    if (m / "thumbnail-gekozen.jpg").exists() and not toont_uren(m / "thumbnail-gekozen.jpg"):   # al gekozen (opnieuw maken)
        return m / "thumbnail-gekozen.jpg"
    import beeldcheck as bc
    regel = (re.search(r"^thumbnail (.+)$", plan_t, re.M) or [None, ""])[1]
    amber = (re.search(r'amberregel "([^"]+)"', regel) or [None, ""])[1]
    beeld = (re.search(r"beeld:\s*(.+)$", regel) or [None, regel])[1]
    titel = (re.search(r"^titel\s+(.+?)\s*\|", plan_t, re.M) or [None, m.name])[1]
    import llm
    eng = llm.vraag(f"Translate to one English image prompt sentence (only the sentence): {beeld}", temp=0.2, max_tokens=120)
    hook = llm.vraag(f"From the video title '{titel}', give 2-4 big thumbnail words (no question mark, no hours). Only the words.",
                     temp=0.3, max_tokens=15).strip().strip('"')
    if not amber:
        amber = llm.vraag(f"Give a short line 'PLACE · YEAR' in capitals for a thumbnail of: {titel}. Only the line.",
                          temp=0.2, max_tokens=15).strip()
    stijl = bc.stijl(m)
    (m / "thumb").mkdir(exist_ok=True)
    (m / "thumb" / "prompts.txt").write_text("".join(
        f"t{i}|{' '.join(eng.split())}, the main subject large on the right, the lower left calmer and darker, "
        f"{stijl}\n" for i in (1, 2, 3)), encoding="utf-8")
    bc.vlm_vrij()
    run([sys.executable, str(HIER / "comfy" / "comfy_batch.py"), str(HIER / "comfy" / "zimage_api.json"), str(m / "thumb")])
    bc.comfy_vrij()
    beste, score = None, -1
    for i in (1, 2, 3):
        p = m / "thumb" / "afbeeldingen" / f"t{i}.png"
        if not p.exists() or bc.vlm(p, eng, f"the time of the video '{titel}'") or bc.clip_fout(bc.clip_scores([p], bc.jaar(m))[0]):
            continue
        uit = m / "thumb" / f"thumbnail-{i}.jpg"
        run([sys.executable, str(HIER / "make_thumbnail.py"), str(p), str(uit), "--hook", hook, "--title", amber])
        s = vlm_cijfer(uit)
        if uit.exists() and s > score:
            beste, score = uit, s
    bc.vlm_vrij()
    if beste:
        doel = m / "thumbnail-gekozen.jpg"
        doel.write_bytes(beste.read_bytes())
        return doel
    return None


def toont_uren(p):
    """Staat er een aantal uren op de thumbnail (bv. "2+ HOURS")? Dan een nieuwe maken (eigenaar: nooit uren)."""
    import base64
    vraag = ('Read all text on this thumbnail. Does it mention a number of hours (like "2 HOURS" or "3+ HOURS")? '
             'JSON: {"text": "...", "hours": true or false}')
    try:
        r = requests.post("http://127.0.0.1:11434/api/chat", json={"model": "qwen2.5vl:7b", "stream": False, "format": "json",
            "options": {"temperature": 0}, "messages": [{"role": "user", "content": vraag,
            "images": [base64.b64encode(p.read_bytes()).decode()]}]}, timeout=600)
        a = json.loads(r.json()["message"]["content"])
        return bool(a.get("hours")) or bool(re.search(r"\bhours?\b", str(a.get("text", "")), re.I))
    except Exception:
        return True


def vlm_cijfer(p):
    import base64
    try:
        r = requests.post("http://127.0.0.1:11434/api/chat", json={"model": "qwen2.5vl:7b", "stream": False, "format": "json",
            "options": {"temperature": 0}, "messages": [{"role": "user", "images": [base64.b64encode(p.read_bytes()).decode()],
            "content": 'Rate this YouTube thumbnail 1-10: is the main subject clear and striking, is the text fully readable '
                       'and not over a face, no strange letters or shapes? JSON: {"score": n}'}]}, timeout=600)
        return int(json.loads(r.json()["message"]["content"]).get("score", 0))
    except Exception:
        return 0


# Andere opbouw per ronde: vooraan in de beschrijving, want daar luistert de beeldmaker het best naar. 16 nov (Crisis):
# "close-up of the main subject" gaf vier keer dezelfde man; dus geen portret, wel een ander standpunt of detail.
ANDERS = ["Exactly this scene from a clearly different viewpoint and composition, not a portrait, no single face filling the frame: ",
          "Exactly this scene shown through its objects and surroundings up close, hands and things rather than faces: ",
          "Exactly this scene at a different time of day, wide and calm, people small in the frame: "]


def lijkende(m):
    """Nummers van beelden die op een eerder beeld lijken (CLIP, in de OmniVoice-omgeving)."""
    r = run([OMNI, str(HIER / "beelden_wachter.py"), "--lijkend", str(m)])
    regel = re.search(r"^OPNIEUW (.*)$", r.stdout, re.M)
    return [x for x in regel.group(1).split(",") if x] if regel else []


def varianten(m, nrs, reden):
    """Eigenaar 16 nov 2026: "de beelden mogen niet op elkaar lijken, dat moet echt anders" -> nooit meer een kopie van
    het beeld ervoor. Tot 3 rondes een nieuw beeld met de originele beschrijving en een andere opbouw (ANDERS); wat dan
    nog door de controle twijfelt, blijft het laatste nieuwe beeld en komt in het logboek om na te kijken."""
    import shutil
    orig = subprocess.run(["git", "show", f"HEAD:stories/{m.name}/prompts.txt"], cwd=REPO, capture_output=True,
                          text=True, encoding="utf-8", errors="replace").stdout
    orig = {r_.split("|", 1)[0]: r_.split("|", 1)[1] for r_ in orig.splitlines() if "|" in r_}
    (m / "afgekeurd").mkdir(exist_ok=True)
    totaal = list(nrs)
    for ronde, extra in enumerate(ANDERS):
        regels = (m / "prompts.txt").read_text(encoding="utf-8").splitlines()
        nu = {r_.split("|", 1)[0]: r_.split("|", 1)[1] for r_ in regels if "|" in r_}
        regels = [f"{r_.split('|', 1)[0]}|{extra}{orig.get(r_.split('|', 1)[0], nu.get(r_.split('|', 1)[0], ''))}"
                  if r_.split("|", 1)[0] in nrs else r_ for r_ in regels]
        (m / "prompts.txt").write_text("\n".join(regels) + "\n", encoding="utf-8")
        for n in nrs:
            if (m / "afbeeldingen" / f"{n}.png").exists():
                shutil.move(str(m / "afbeeldingen" / f"{n}.png"), str(m / "afgekeurd" / f"{n}-{reden}{ronde}.png"))
        comfy_aan()
        run([sys.executable, str(HIER / "comfy" / "comfy_batch.py"), str(HIER / "comfy" / "zimage_api.json"), str(m)] + nrs)
        r = run([OMNI, str(HIER / "beeldcheck.py"), str(m), "--alleen", ",".join(nrs), "--alleen-kijken"])
        fout = set(re.findall(r"'(\d+)'", (re.search(r"BEELDEN FOUT: .*", r.stdout) or [""])[0]))
        nrs = sorted(fout | (set(lijkende(m)) & set(nrs)))
        if not nrs:
            break
    log(f"{m.name}: {len(totaal)} beelden ({reden}) opnieuw gemaakt met een andere opbouw, geen kopieën"
        + (f"; nog nakijken: {', '.join(nrs)}" if nrs else ""))
    return nrs


def beelden_wachter(m):
    """Extra controle (eigenaar 16 nov 2026: "graag hierop extra controle wachter zetten" en "de beelden mogen niet op
    elkaar lijken"): beelden die (bijna) hetzelfde zijn of op een eerder beeld lijken, krijgen een nieuw, ander beeld.
    Bekende dingen zonder kenmerken -> logboek."""
    import beelden_wachter as bw
    for r_ in bw.rapport(m, paren=[])[2]:
        log(f"beelden-wachter: SEINTJE {r_}")
    nrs = lijkende(m)
    if nrs:
        log(f"{m.name}: beelden-wachter: {len(nrs)} beelden lijken op een ander beeld ({', '.join(nrs)}), nieuwe maken")
        varianten(m, nrs, "lijkt")


def gelijk_oud(m):
    """Eigenaar 2 dec 2026: "dat niet teveel lijkt op de andere qua beelden ... en dat hij ook andere scenes maakt als ze
    teveel op de andere lijken", "alle kanalen". Beelden die te veel lijken op beelden uit eerdere Sleep-video's
    (tools/gelijkwachter.py, beeldbank kanalen/beeldbank/sleep) krijgen een nieuw, ander beeld (zelfde aanpak als hierboven)."""
    for ronde in range(2):
        r = run([OMNI, str(HIER / "gelijkwachter.py"), "check", "sleep", str(m / "afbeeldingen"), "--map", str(m),
                 "--naam", m.name])
        if "GELIJK: GOED" in r.stdout:
            return
        if "GELIJK: TE GELIJK" not in r.stdout:
            log(f"{m.name}: gelijkwachter gaf geen uitslag ({r.stderr.strip()[-150:]})"); return
        nrs = sorted({Path(x).stem for x in re.findall(r"^\| (\S+\.(?:png|jpg)) \|", r.stdout, re.M)})
        if not nrs:
            return
        log(f"{m.name}: gelijkwachter: {len(nrs)} beelden lijken op eerdere video's ({', '.join(nrs)}), nieuwe maken")
        varianten(m, nrs, "lijktoud")
    log(f"{m.name}: gelijkwachter na 2 rondes nog TE GELIJK, zie GELIJKWACHTER.md")


def maak_video(m, datum, test=False):
    plan_t = planning(m)[0]
    if "nieuwe opbouw" not in planning(m)[2] and not (m / "src-feiten" / "begin.txt").exists():
        import generator
        if not generator.maak(m, test=True):
            raise RuntimeError("script ombouwen mislukt")
        plan_t = planning(m)[0]
    # 14 nov 2026 (eigenaar: "zorg dat je dit niet vergeet, alles volgens wat we afgesproken hebben"): eerst alle vaste
    # afspraken controleren (stem + haard-achtergrond, titel, abonneerzin, toon, thumbnail); anders niet beginnen
    import afspraken_check
    af = afspraken_check.controleer(m)
    if af:
        raise RuntimeError("afspraken niet in orde: " + "; ".join(af)[:300])
    if not test:
        zet_status(m, f"bezig ({datetime.date.today()}, routine-lokaal)")
        git_push([m / "planning.txt"], f"{m.name}: bezig (routine-lokaal) voor {datum}")   # nooit de hele map (beelden, voice.mp3 > 100 MB)

    if not ollama_aan():
        raise RuntimeError("Ollama start niet")
    if not comfy_aan():
        raise RuntimeError("ComfyUI start niet")
    r = run([sys.executable, str(HIER / "comfy" / "comfy_batch.py"), str(HIER / "comfy" / "zimage_api.json"), str(m)])
    print(r.stdout[-500:])
    for _ in range(2):                                      # 11 nov: Babylon brak halverwege af zonder uitslag; dan nog één keer
        r = run([OMNI, str(HIER / "beeldcheck.py"), str(m)])
        print(r.stdout[-1500:], r.stderr[-800:])
        if "BEELDEN GOED" in r.stdout or "BEELDEN FOUT" in r.stdout:
            break
        log(f"{m.name}: beeldcontrole brak af zonder uitslag, opnieuw ({r.stderr.strip()[-150:]})")
        comfy_aan()
    fout_b = re.search(r"BEELDEN FOUT: (\d+)/(\d+) goedgekeurd, fout: \[([^\]]*)\]", r.stdout)
    if fout_b and int(fout_b.group(2)) - int(fout_b.group(1)) > max(3, int(fout_b.group(2)) * 0.15):
        # 15 nov 2026 (eigenaar: "zorg dat hij niet meer vastloopt"; Dallas): de herschrijfrondes maakten de beschrijvingen
        # steeds slechter ("Only horses, wagons" in Dallas 1963). Eén extra poging met de originele beschrijvingen uit git.
        fouten_nrs = re.findall(r"'(\d+)'", fout_b.group(3))
        orig = subprocess.run(["git", "show", f"HEAD:stories/{m.name}/prompts.txt"], cwd=REPO, capture_output=True,
                              text=True, encoding="utf-8", errors="replace").stdout
        orig = {r_.split("|", 1)[0]: r_ for r_ in orig.splitlines() if "|" in r_}
        regels = (m / "prompts.txt").read_text(encoding="utf-8").splitlines()
        terug = [n for n in fouten_nrs if n in orig and orig[n] not in regels]
        if terug:
            regels = [orig[r_.split("|", 1)[0]] if r_.split("|", 1)[0] in terug else r_ for r_ in regels]
            (m / "prompts.txt").write_text("\n".join(regels) + "\n", encoding="utf-8")
            log(f"{m.name}: {len(fouten_nrs)} beelden fout; {len(terug)} beschrijvingen terug naar het origineel, nog één beeldcontrole")
            r = run([OMNI, str(HIER / "beeldcheck.py"), str(m)])
            print(r.stdout[-1500:], r.stderr[-800:])
            fout_b = re.search(r"BEELDEN FOUT: (\d+)/(\d+) goedgekeurd, fout: \[([^\]]*)\]", r.stdout)
    if fout_b and int(fout_b.group(2)) - int(fout_b.group(1)) <= max(3, int(fout_b.group(2)) * 0.15):
        # 11 nov 2026 (Tombstone stopte op 1 van 90 beelden met letters erop): hardnekkige beelden (na 4 rondes opnieuw
        # maken) vervangen door het goedgekeurde beeld ervoor, zodat de video niet blijft liggen. 13 nov (eigenaar: "zorg
        # dat hij niet meer vastloopt en zich aan de planning houdt"): tot 15 % van de beelden, daarboven is er echt iets mis.
        # 16 nov: geen kopie van het beeld ervoor meer ("de beelden mogen niet op elkaar lijken"), maar een ander beeld.
        varianten(m, re.findall(r"'(\d+)'", fout_b.group(3)), "fout")
    elif "BEELDEN GOED" not in r.stdout:
        raise RuntimeError("beeldcontrole: " + r.stdout.strip().splitlines()[-1][:200])
    beelden_wachter(m)
    gelijk_oud(m)
    thumb = thumbnail(m, plan_t)
    if not thumb:
        raise RuntimeError("geen goede thumbnail")
    if test:                                                # --test-tot-beelden: hier stoppen, niets online
        log(f"{m.name}: TEST tot en met beelden en thumbnail GOED ({thumb.name})")
        return

    for cmd, goed in (([OMNI, str(HIER / "b1_check.py")], "B1 GOED"),
                      ([sys.executable, str(HIER / "check_afwisseling.py"), str(m)], "AFWISSELING GOED"),
                      ([sys.executable, str(HIER / "script_leesbaar.py"), str(m)], "TOON GOED"),   # nieuwe toon (11 nov)
                      ([sys.executable, str(HIER / "script_check.py"), str(m)], "SCRIPT GOED")):
        r = run(cmd)
        if goed not in r.stdout:
            raise RuntimeError(r.stdout.strip().splitlines()[-1][:200] if r.stdout.strip() else goed + " ontbreekt")

    # stem al gemaakt met de huidige vaste stem (voice.mp3 nieuwer dan B1.json)? dan alleen gewijzigde zinnen opnieuw
    b1 = REPO / "audio_engine" / "B1.json"
    al_nieuw = (m / "voice.mp3").exists() and (m / "voice.mp3").stat().st_mtime > b1.stat().st_mtime
    print(run([OMNI, str(HIER / "engine_stem.py"), str(m)] + (["--hergebruik"] if al_nieuw else [])).stdout[-400:])
    if not (m / "maak_tijden.py").exists():                  # ontbrak bij scripts van het tweede account (11 nov)
        import shutil
        shutil.copy(HIER / "maak_tijden_basis.py", m / "maak_tijden.py")
    for ronde in range(1, 5):
        r = run([BASH, "tools/prep_engine.sh", m.name], env={**__import__("os").environ, "REPO": str(REPO).replace("\\", "/")})
        fout = re.search(r"TEKST FOUT.*?" + re.escape(m.name) + r"\s+([\d ]+)$", r.stdout, re.M)
        if not fout:
            break
        if ronde == 4:
            raise RuntimeError("tekstfouten na 3 herstelrondes")
        run([OMNI, str(HIER / "engine_stem.py"), str(m), "--hergebruik", "--opnieuw", ",".join(fout.group(1).split()),
             "--seed-extra", str(3000 * ronde)])
    titel = (re.search(r"^titel\s+(.+?\| History for Sleep)", planning(m)[0], re.M) or [None, ""])[1]
    r = run([BASH, "tools/montage_engine.sh", m.name, titel, thumb.relative_to(m).as_posix()],
            env={**__import__("os").environ, "REPO": str(REPO).replace("\\", "/")})
    print(r.stdout[-3000:], r.stderr[-1500:])
    if not ("CONTROLE GOED" in r.stdout and "TEKST GOED" in r.stdout and "APPROVED" in r.stdout):
        raise RuntimeError("montage-controles niet goed")
    hap = re.search(r"<0\.6: (\d+)", r.stdout)                # strenge haperingcontrole (tools/vergelijk_bron.py)
    if hap and int(hap.group(1)) > 0:
        raise RuntimeError(f"haperingen: {hap.group(1)} plekken waar het videogeluid afwijkt van de bron")
    soort = (re.search(r"^soort\s+(\S+)", planning(m)[0], re.M) or [None, "mysterie"])[1]
    oud = re.search(r"youtu\.be/([A-Za-z0-9_-]{11})", planning(m)[0])          # bestaande privéversie vervangen
    r = run([sys.executable, str(HIER / "vervang_video.py"), str(m), "--video", str(m / "video" / f"{m.name}-16mm.mp4"),
             "--publish-at", f"{datum}T20:00:00Z", "--thumbnail", str(thumb), "--soort", soort]
            + (["--oud", oud.group(1)] if oud else []))
    print(r.stdout[-1500:])
    if "KLAAR" not in r.stdout:
        raise RuntimeError("upload/verwerking niet klaar (zie ROUTINE-LOG)")


if __name__ == "__main__":
    if "--test-tot-beelden" in sys.argv:                    # proef: één map, alleen beelden + controle + thumbnail
        m = Path(sys.argv[sys.argv.index("--test-tot-beelden") + 1]).resolve()
        try:
            maak_video(m, planning(m)[1], test=True)
        except Exception as e:
            log(f"{m.name}: TEST GESTOPT ({e})")
            sys.exit(1)
        sys.exit(0)
    if "--opnieuw" in sys.argv:
        # eigenaar 11 nov 2026: "alle video's opnieuw volgens de nieuwe regels" (eigen stem, nieuwe toon). Op datum, één
        # voor één. Het script in de nieuwe toon schrijft een Claude-account (stories/PROMPT-OPNIEUW.md stap 2); hier wordt
        # gewacht tot script_leesbaar "TOON GOED" geeft (elke 10 min kijken), daarna beelden, stem, montage en vervangen.
        for naam in sys.argv[sys.argv.index("--opnieuw") + 1].split(","):
            # "naam!" = ook als hij vandaag al opnieuw gemaakt is (11 nov: Gettysburg nog eens met de kortere pauzes)
            nog_eens = naam.endswith("!")
            naam = naam.rstrip("!")
            m = STORIES / naam
            if not nog_eens and re.search(rf"{re.escape(naam)}: opnieuw gemaakt", (STORIES / "ROUTINE-LOG.md").read_text(encoding="utf-8")):
                continue
            while not (m / "planning.txt").exists():         # nieuw script (bv. thanksgiving-1621) nog niet geschreven
                print(f"{datetime.datetime.now():%H:%M} {naam}: wacht op het nieuwe script", flush=True)
                time.sleep(600)
                git_pull()
            datum = planning(m)[1]
            git_pull()
            lb = run([sys.executable, str(HIER / "script_leesbaar.py"), str(m)]).stdout
            # 13 nov 2026: niet meer wachten (Gettysburg hing 9 uur op leesbaarheid 69,9 i.p.v. 70 en hield de rest op).
            # Toon goed en leesbaarheid minstens GOED is genoeg; anders deze overslaan, de bewaker probeert het later.
            if not ("TOON GOED" in lb and re.search(r"-> (MAKKELIJK|GOED)\b", lb)):
                log(f"{m.name}: script nog niet in orde ({lb.strip().splitlines()[-1][:120] if lb.strip() else '?'}), overgeslagen")
                continue
            log(f"{m.name}: opnieuw maken voor {datum} 21:00 (eigen stem, nieuwe toon)")
            try:
                maak_video(m, datum)
                log(f"{m.name}: opnieuw gemaakt (nieuwe toon, eigen stem), gepland op {datum} 21:00")
            except Exception as e:
                log(f"{m.name}: opnieuw maken GESTOPT ({e}); de oude versie blijft staan")
            git_push([STORIES / "ROUTINE-LOG.md", m / "planning.txt"], f"{m.name}: opnieuw maken (routine-lokaal)")
        # 15 nov 2026: meteen de bewaker laten kiezen wat er nu moet (op datum, met de nieuwste scripts en fixes),
        # zodra deze keten echt weg is; niet wachten op zijn volgende uur
        import os
        vlag = subprocess.DETACHED_PROCESS | subprocess.CREATE_NEW_PROCESS_GROUP
        try:
            subprocess.Popen([sys.executable, str(HIER / "keten_bewaker.py"), "--wacht-op", str(os.getpid())], cwd=REPO,
                             creationflags=vlag | subprocess.CREATE_BREAKAWAY_FROM_JOB)
        except OSError:
            subprocess.Popen([sys.executable, str(HIER / "keten_bewaker.py"), "--wacht-op", str(os.getpid())], cwd=REPO,
                             creationflags=vlag)
        sys.exit(0)
    run(["git", "checkout", "-q", "main"])
    git_pull()
    m, datum = kies(alleen_kijken="--plan" in sys.argv)
    if "--plan" in sys.argv:
        print("volgende video:", m and m.name, "op", datum)
        sys.exit(0)
    if not m:
        log("geen script en geen vrije plek gevonden")
        sys.exit(0)
    log(f"{m.name}: start voor {datum} 21:00")
    try:
        maak_video(m, datum)
        log(f"{m.name}: KLAAR, gepland op {datum} 21:00")
        run([OMNI, str(HIER / "gelijkwachter.py"), "bewaar", "sleep", str(m / "afbeeldingen"), "--naam", m.name])  # beeldbank
        klaar_seintje(m, datum)
    except Exception as e:
        log(f"{m.name}: GESTOPT ({e}); niets online gezet")
        try:
            zet_status(m, "script-klaar (nieuwe opbouw, terug na fout in routine-lokaal)")
            git_push([m / "planning.txt", STORIES / "ROUTINE-LOG.md"], f"{m.name}: routine-lokaal gestopt ({e})"[:120])
        except Exception:
            pass
        sys.exit(1)
