"""Clip-machine: link erin -> check toestemming -> beste stukken -> staande shorts met ondertiteling.

Gebruik:
  python tools/clipper/clipper.py <link>                      # zoekt zelf de 3 beste stukken
  python tools/clipper/clipper.py <link> --aantal 5
  python tools/clipper/clipper.py <link> --van 12:30 --tot 13:15   # zelf een stuk kiezen
  python tools/clipper/clipper.py <link> --toestemming "aangemeld bij hun clip-programma"
                                                              # alleen bij ORANJE, met reden
Uitkomst in C:/Users/rane/clips/<video-id>/:
  clip1.mp4 ... (1080x1920, ondertiteling, titel eerste 3 s), beschrijving.txt (credits!),
  toestemming.json, woorden.json, keuze.json
ROOD = stopt altijd. Er gaat NIETS online: uploaden doet een mens of een automaat na de eigen checks.
"""
from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

import cv2
import numpy as np
import requests
import yt_dlp

sys.stdout.reconfigure(encoding="utf-8")
HIER = Path(__file__).resolve().parent
sys.path.insert(0, str(HIER))
import toestemming  # noqa: E402

UIT = Path("C:/Users/rane/clips")
WHISPER = "C:/Users/rane/whisper-venv/Scripts/python.exe"
LOCK = Path.home() / "gpu-bezet.lock"
W, H, FPS = 1080, 1920, 30


def tijd(s: str) -> float:
    d = [float(x) for x in s.split(":")]
    return sum(v * 60 ** i for i, v in enumerate(reversed(d)))


def mmss(t: float) -> str:
    return f"{int(t // 60)}:{int(t % 60):02d}"


# ---------- 1. downloaden en uitschrijven ----------
def download_audio(link: str, map_: Path) -> Path:
    doel = map_ / "audio.%(ext)s"
    with yt_dlp.YoutubeDL({"quiet": True, "no_warnings": True, "format": "bestaudio/best",
                           "outtmpl": str(doel)}) as ydl:
        ydl.download([link])
    ruw = next(p for p in map_.glob("audio.*") if p.suffix != ".wav")
    wav = map_ / "audio.wav"  # whisper/librosa lezen geen webm: eerst omzetten
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(ruw), "-ac", "1", "-ar", "16000", str(wav)],
                   check=True)
    ruw.unlink()
    return wav


def download_stuk(link: str, van: float, tot: float, doel: Path) -> Path:
    opties = {"quiet": True, "no_warnings": True, "outtmpl": str(doel.with_suffix(".%(ext)s")),
              "format": "bv*[height<=1080][ext=mp4]+ba[ext=m4a]/b[height<=1080]/b",
              "merge_output_format": "mp4", "force_keyframes_at_cuts": True,
              "download_ranges": yt_dlp.utils.download_range_func(None, [(van, tot)])}
    try:
        with yt_dlp.YoutubeDL(opties) as ydl:
            ydl.download([link])
        return next(p for p in doel.parent.glob(doel.stem + ".*") if p.suffix in (".mp4", ".mkv", ".webm"))
    except Exception as e:  # noqa: BLE001  stukje lukt niet: hele video 1x ophalen en zelf knippen
        print(f"   stukje downloaden lukte niet ({str(e)[:80]}); hele video ophalen en zelf knippen")
        for p in doel.parent.glob(doel.stem + ".*"):
            p.unlink()
        heel = doel.parent / "heel.mp4"
        if not heel.exists():
            with yt_dlp.YoutubeDL({"quiet": True, "no_warnings": True, "outtmpl": str(heel),
                                   "format": opties["format"], "merge_output_format": "mp4"}) as ydl:
                ydl.download([link])
        uit = doel.with_suffix(".mp4")
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", str(van), "-to", str(tot), "-i", str(heel),
                        "-c:v", "libx264", "-preset", "veryfast", "-crf", "16", "-c:a", "aac", "-b:a", "192k",
                        str(uit)], check=True)
        return uit


def transcribeer(audio: Path, uit: Path) -> dict:
    if not uit.exists():
        subprocess.run([WHISPER, str(HIER / "transcribeer.py"), str(audio), str(uit)], check=True)
    return json.loads(uit.read_text(encoding="utf-8"))


# ---------- 2. beste stukken kiezen ----------
def kies_ollama(zinnen: list[dict], aantal: int, min_s: int, max_s: int) -> list[dict]:
    keuzes = []
    blok, blokken = [], []
    for z in zinnen:  # in stukken van ~10.000 tekens
        blok.append(f"[{z['van']:.0f}-{z['tot']:.0f}] {z['tekst']}")
        if sum(len(b) for b in blok) > 10000:
            blokken.append(blok)
            blok = []
    if blok:
        blokken.append(blok)
    per_blok = max(2, -(-aantal // len(blokken)))
    for b in blokken:
        vraag = (
            f"Here is a transcript with timestamps in seconds. Pick the {per_blok} best moments for a viral "
            f"YouTube Short of {min_s} to {max_s} seconds. A good moment starts with a strong hook (surprising "
            "claim, question, funny or emotional line), makes sense without context, and ends on a punchline or "
            "the end of a thought. Start and end exactly on the given sentence boundaries.\n"
            'Answer only JSON: {"clips":[{"van":<sec>,"tot":<sec>,"score":<1-10>,"titel":"<hook title max 6 '
            'words>","waarom":"<short reason>"}]}\n\n' + "\n".join(b))
        r = requests.post("http://localhost:11434/api/chat", timeout=600, json={
            "model": "qwen3:14b", "stream": False, "format": "json", "think": False,
            "options": {"temperature": 0.3, "num_ctx": 16384},
            "messages": [{"role": "user", "content": vraag}]})
        r.raise_for_status()
        keuzes += json.loads(r.json()["message"]["content"]).get("clips", [])
    return keuzes


def piekzinnen(heatmap: list[dict], zinnen: list[dict], aantal: int) -> list[dict]:
    """YouTube 'Meest herbekeken': alleen de zinnen rond de pieken. Dat zijn de stukken die kijkers
    zelf terugspoelen = de virale momenten."""
    if not heatmap:
        return []
    pieken = sorted(heatmap, key=lambda h: -h["value"])
    gekozen: list[tuple[float, float]] = []
    for h in pieken:
        if h["value"] < 0.35 or len(gekozen) >= max(4, aantal * 2):
            break
        m = (h["start_time"] + h["end_time"]) / 2
        if all(abs(m - (a + b) / 2) > 60 for a, b in gekozen):
            gekozen.append((m - 45, m + 45))
    return [z for z in zinnen if any(a <= z["van"] <= b for a, b in gekozen)]


def kies_simpel(woorden: list[dict], aantal: int, lengte: int) -> list[dict]:
    """Reserve zonder Ollama: stukken met veel spraak en ?/! scoren hoog."""
    eind = woorden[-1]["tot"] if woorden else 0
    kandidaten = []
    t = 0.0
    while t + lengte <= eind:
        ws = [w for w in woorden if t <= w["van"] < t + lengte]
        score = len(ws) + 4 * sum(w["w"].endswith(("?", "!")) for w in ws)
        kandidaten.append({"van": t, "tot": t + lengte, "score": score, "titel": "", "waarom": "veel spraak"})
        t += 5
    kandidaten.sort(key=lambda k: -k["score"])
    return kandidaten


def netjes(keuzes: list[dict], woorden: list[dict], zinnen: list[dict], aantal: int, min_s: int,
           max_s: int) -> list[dict]:
    """Op zinsgrenzen leggen, lengte bewaken, overlap weg."""
    goed = []
    for k in sorted(keuzes, key=lambda k: -float(k.get("score", 0))):
        van, tot = float(k["van"]), float(k["tot"])
        # alleen starten waar echt een zin begint, en eindigen op een zinseinde
        heel = lambda z: z["tekst"].rstrip().endswith((".", "?", "!"))  # noqa: E731
        starts = [z["van"] for i, z in enumerate(zinnen)  # niet starten met "Yeah." / "Right."
                  if (i == 0 or heel(zinnen[i - 1])) and len(z["tekst"].split()) >= 4] or [van]
        begin = min(starts, key=lambda b: abs(b - van))
        eindes = [z["tot"] for z in zinnen if heel(z) and begin + min_s <= z["tot"] <= begin + max_s] or \
                 [z["tot"] for z in zinnen if begin + min_s <= z["tot"] <= begin + max_s]
        eind = min(eindes, key=lambda e: abs(e - tot)) if eindes else min(tot, begin + max_s)
        if eind - begin < min_s * 0.8:
            continue
        if any(not (eind <= g["van"] or begin >= g["tot"]) for g in goed):
            continue
        goed.append({**k, "van": round(begin, 2), "tot": round(eind + 0.25, 2)})
        if len(goed) == aantal:
            break
    return goed


# ---------- 3. staand maken met gezicht in beeld ----------
def gezicht_middens(video: Path) -> tuple[list[float], float, int, int]:
    cap = cv2.VideoCapture(str(video))
    fps = cap.get(cv2.CAP_PROP_FPS) or 30
    bw, bh = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH)), int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    model = HIER / "modellen" / "face_detection_yunet_2023mar.onnx"
    det = cv2.FaceDetectorYN.create(str(model), "", (bw // 2, bh // 2), 0.7) if model.exists() else None
    middens, laatste, i = [], bw / 2, 0
    while True:
        ok, f = cap.read()
        if not ok:
            break
        if det is not None and i % 5 == 0:  # zonder gezichtsmodel: gewoon het midden
            _, fs = det.detect(cv2.resize(f, (bw // 2, bh // 2)))
            if fs is not None and len(fs):
                x, y, w, h = max(fs, key=lambda r: r[2] * r[3])[:4]
                laatste = (x + w / 2) * 2
        middens.append(laatste)
        i += 1
    cap.release()
    # rustig volgen: gladstrijken, alleen bewegen bij een flinke sprong
    glad, cur = [], middens[0] if middens else bw / 2
    for m in middens:
        if abs(m - cur) > bw * 0.12:
            cur = m  # andere persoon/shot: direct springen
        else:
            cur += (m - cur) * 0.04
        glad.append(cur)
    return glad, fps, bw, bh


def ass_tijd(t: float) -> str:
    return f"{int(t // 3600)}:{int(t % 3600 // 60):02d}:{t % 60:05.2f}"


def ondertitels(woorden: list[dict], van: float, tot: float, titel: str, pad: Path) -> None:
    kop = ("[Script Info]\nScriptType: v4.00+\nPlayResX: 1080\nPlayResY: 1920\n\n[V4+ Styles]\n"
           "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, "
           "Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, "
           "Alignment, MarginL, MarginR, MarginV, Encoding\n"
           "Style: Sub,Arial Black,86,&H00FFFFFF,&H00FFFFFF,&H00000000,&H64000000,1,0,0,0,100,100,0,0,1,7,3,2,"
           "70,70,560,1\n"
           "Style: Titel,Arial Black,78,&H00FFFFFF,&H00FFFFFF,&H00000000,&HA0000000,1,0,0,0,100,100,0,0,3,18,0,"
           "8,80,80,260,1\n\n[Events]\nFormat: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, "
           "Effect, Text\n")
    regels = []
    ws = [w for w in woorden if van - 0.05 <= w["van"] < tot and w["w"]]
    groepen, g = [], []
    for w in ws:  # groepjes van max 3 woorden, nieuw groepje na een pauze of zinseinde
        if g and (len(g) == 3 or w["van"] - g[-1]["tot"] > 0.6 or g[-1]["w"].endswith((".", "?", "!"))):
            groepen.append(g)
            g = []
        g.append(w)
    if g:
        groepen.append(g)
    for gi, g in enumerate(groepen):
        eind_groep = groepen[gi + 1][0]["van"] if gi + 1 < len(groepen) else g[-1]["tot"] + 0.4
        eind_groep = min(eind_groep, g[-1]["tot"] + 0.8)
        for i, w in enumerate(g):
            a = w["van"] - van
            b = (g[i + 1]["van"] if i + 1 < len(g) else eind_groep) - van
            tekst = " ".join(("{\\c&H00E5FF&}" + x["w"].upper() + "{\\c&HFFFFFF&}") if j == i else x["w"].upper()
                             for j, x in enumerate(g))
            regels.append(f"Dialogue: 0,{ass_tijd(max(a, 0))},{ass_tijd(max(b, a + 0.05))},Sub,,0,0,0,,{tekst}")
    if titel:
        regels.append(f"Dialogue: 1,{ass_tijd(0)},{ass_tijd(3)},Titel,,0,0,0,,{{\\fad(0,250)}}{titel.upper()}")
    pad.write_text(kop + "\n".join(regels) + "\n", encoding="utf-8")


def maak_staand(bron: Path, ass: Path, doel: Path) -> None:
    middens, fps, bw, bh = gezicht_middens(bron)
    staand = bh >= bw
    cw = bw if staand else int(bh * 9 / 16)
    ass_f = str(ass).replace("\\", "/").replace(":", "\\:")
    ff = subprocess.Popen(
        ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}",
         "-r", f"{fps}", "-i", "-", "-i", str(bron), "-map", "0:v", "-map", "1:a?",
         "-vf", f"ass='{ass_f}'", "-c:v", "libx264", "-preset", "medium", "-crf", "21", "-maxrate", "6M", "-bufsize", "12M", "-pix_fmt", "yuv420p",
         "-r", str(FPS), "-c:a", "aac", "-b:a", "160k", "-af", "loudnorm=I=-14:TP=-1.5", "-shortest",
         "-movflags", "+faststart", str(doel)], stdin=subprocess.PIPE)
    cap = cv2.VideoCapture(str(bron))
    i = 0
    while True:
        ok, f = cap.read()
        if not ok:
            break
        if staand:
            beeld = f
        else:
            m = middens[min(i, len(middens) - 1)]
            x = int(np.clip(m - cw / 2, 0, bw - cw))
            beeld = f[:, x:x + cw]
        ff.stdin.write(cv2.resize(beeld, (W, H), interpolation=cv2.INTER_LANCZOS4).tobytes())
        i += 1
    cap.release()
    ff.stdin.close()
    if ff.wait() != 0:
        sys.exit("ffmpeg mislukt")


# ---------- hoofdprogramma ----------
def main() -> None:
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("link")
    a.add_argument("--aantal", type=int, default=3)
    a.add_argument("--min", type=int, default=25, help="kortste clip in seconden")
    a.add_argument("--max", type=int, default=55, help="langste clip in seconden")
    a.add_argument("--van")
    a.add_argument("--tot")
    a.add_argument("--titel", default=None, help="eigen titel voor de eerste 3 s")
    a.add_argument("--toestemming", default="", help="alleen bij ORANJE: waarom het toch mag")
    o = a.parse_args()

    print("1/5 Toestemming checken…")
    t = toestemming.controleer(o.link)
    print(f"   {t['uitslag']}: {t['titel']} — {t['kanaal']}")
    for r in t["redenen"]:
        print(f"   - {r}")
    if t["uitslag"] == "ROOD":
        sys.exit("STOP: geen toestemming om te clippen. Kies een andere video.")
    if t["uitslag"] == "ORANJE" and not o.toestemming:
        sys.exit('STOP (ORANJE): eerst zelf nalezen. Mag het toch? Draai opnieuw met --toestemming "<reden>".')

    vinfo = yt_dlp.YoutubeDL({"quiet": True, "no_warnings": True}).extract_info(o.link, download=False)
    vid = re.sub(r"[^\w-]", "_", vinfo["id"])
    map_ = UIT / vid
    map_.mkdir(parents=True, exist_ok=True)
    t["eigen_reden"] = o.toestemming
    (map_ / "toestemming.json").write_text(json.dumps(t, ensure_ascii=False, indent=2), encoding="utf-8")

    LOCK.touch()
    try:
        print("2/5 Audio ophalen en uitschrijven…")
        wj = map_ / "woorden.json"
        tekst = transcribeer(wj if wj.exists() else download_audio(o.link, map_), wj)
        woorden, zinnen = tekst["woorden"], tekst["zinnen"]
        (map_ / "audio.wav").unlink(missing_ok=True)  # groot; woorden.json is genoeg

        print("3/5 Beste stukken kiezen…")
        if o.van and o.tot:
            keuzes = [{"van": tijd(o.van), "tot": tijd(o.tot), "score": 10, "titel": o.titel or "",
                       "waarom": "zelf gekozen"}]
        else:
            try:
                piek = piekzinnen(vinfo.get("heatmap") or [], zinnen, o.aantal)
                if piek:
                    print(f"   YouTube 'meest herbekeken' gevonden: kiest uit de {len(piek)} zinnen rond de pieken")
                ruw = kies_ollama(piek or zinnen, o.aantal, o.min, o.max)
            except Exception as e:  # noqa: BLE001
                print(f"   Ollama lukte niet ({e}); simpele keuze.")
                ruw = kies_simpel(woorden, o.aantal, (o.min + o.max) // 2)
            keuzes = netjes(ruw, woorden, zinnen, o.aantal, o.min, o.max)
    finally:
        LOCK.unlink(missing_ok=True)
    (map_ / "keuze.json").write_text(json.dumps(keuzes, ensure_ascii=False, indent=2), encoding="utf-8")
    if not keuzes:
        sys.exit("Geen goed stuk gevonden. Kies zelf met --van en --tot.")

    klaar = []
    for n, k in enumerate(keuzes, 1):
        print(f"4/5 Clip {n}: {mmss(k['van'])}-{mmss(k['tot'])}  {k.get('titel', '')}  ({k.get('waarom', '')})")
        bron = download_stuk(o.link, k["van"], k["tot"], map_ / f"bron{n}")
        ass = map_ / f"clip{n}.ass"
        ondertitels(woorden, k["van"], k["tot"], o.titel if o.titel is not None else k.get("titel", ""), ass)
        doel = map_ / f"clip{n}.mp4"
        maak_staand(bron, ass, doel)
        klaar.append(doel)

    for p in list(map_.glob("bron*")) + [map_ / "heel.mp4"]:
        p.unlink(missing_ok=True)
    print("5/5 Beschrijving met credits…")
    (map_ / "beschrijving.txt").write_text(
        "<korte zin over de clip>\n\n" + t["credits"] + "\n\n#shorts\n", encoding="utf-8")
    print("\nKlaar:")
    for p in klaar:
        print(f"  {p}")
    print(f"  {map_ / 'beschrijving.txt'}  (credits staan erin, NIET weghalen)")


if __name__ == "__main__":
    main()
