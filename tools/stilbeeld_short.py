"""Short van stilstaande getekende beelden in de rustige stijl van The Shelter Log (eigenaar 16 dec 2026).
Per zin (of deel van een zin) één beeld dat laat zien wat er gezegd wordt; langzame zoom/schuif, harde wissel,
titel alleen de eerste seconden, ondertitels (alleen shorts), zachte muziek onder de stem.

  python tools/stilbeeld_short.py <map>            -> <map>/video/proef.mp4
  python tools/stilbeeld_short.py <map> --stills   -> <map>/video/stills.jpg (1 beeld per scène, zelf nakijken)

<map>/short.json:
  {"beelden": "staand/afbeeldingen", "titel": ["REGEL 1", "REGEL 2"], "muziek": "<pad>", "muziek_db": -18,
   "scenes": [[1, "", "01-1"], [1, "For", "01b-1"], [2, "", "02-2"], ...]}
  scène = [zinnummer, woord waarop het beeld wisselt ("" = begin van de zin), beeldnaam zonder .png]
Nodig in <map>: voice.wav, voice-times.tsv, woorden.json (tools/stokpop/woorden.py).
"""
import sys, json, subprocess
from pathlib import Path
import numpy as np, soundfile as sf
from PIL import Image, ImageDraw, ImageFont

M = Path(sys.argv[1]).resolve()
CF = json.load(open(M / "short.json", encoding="utf-8"))
W, HH, FPS = (1920, 1080, 30) if CF.get("breed") else (1080, 1920, 30)   # "breed": 16:9 (lange video / Ink-stijl)
ZOOM = CF.get("zoom", .06)
T = {int(r.split("\t")[0]): (float(r.split("\t")[1]), float(r.split("\t")[2]))
     for r in (M / "voice-times.tsv").read_text(encoding="utf-8").splitlines()[1:] if r.strip()}
WO = json.load(open(M / "woorden.json", encoding="utf-8"))
# beeldkeur (eigenaar 17 dec 2026: 3 benen -> controle): elk gebruikt beeld moet groot gekeurd zijn, anders geen video
if CF.get("beeldkeur", True):
    sys.path.insert(0, str(Path(__file__).resolve().parent)); from stokpop.beeldkeur import poort as _keur
    _f = _keur(M / CF["beelden"], sorted({s[2] for s in CF["scenes"]}))
    if _f: print("\n".join(_f)); print("BEELDKEUR: POORT DICHT - eerst tools/stokpop/beeldkeur.py"); sys.exit(1)
EIND = T[max(T)][1] + 1.2
FI = lambda n: ImageFont.truetype("C:/Windows/Fonts/impact.ttf", int(n))
FS = FI(80); GOUD, WIT = (255, 205, 40), (255, 255, 255)


def woord(r, stuk):
    for exact in (True, False):                                       # eerst met hoofdletters precies ('Because' ≠ 'because')
        for w in WO:
            k = w[1].strip(".,?!")
            if w[0] == r and (k.startswith(stuk) if exact else k.lower().startswith(stuk.lower())): return w[2]
    raise SystemExit(f"woord {stuk!r} niet gevonden in zin {r}")


SC = []
for r, w, naam in CF["scenes"]:
    SC.append((0.0 if not SC else (woord(r, w) - .05 if w else T[r][0] - .1), naam))
STARTS = [s for s, _ in SC]
assert STARTS == sorted(STARTS), "scènes staan niet op volgorde"


def laad(naam):
    im = Image.open(M / CF["beelden"] / f"{naam}.png").convert("RGB")
    s = max(W / im.width, HH / im.height) * (1 + ZOOM + .02)
    return im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)


import functools
BEELD_LAAD = functools.lru_cache(maxsize=4)(laad)   # lazy: lange video's (500+ beelden) passen anders niet in het geheugen
class _Beeld(dict):
    def __getitem__(self, n): return BEELD_LAAD(n)
BEELD = _Beeld()
ANIM = None
if CF.get("anim"):                                                   # alles met code getekend en bewegend (tools/inkanim.py + <map>/anim.py)
    sys.path.insert(0, str(M)); import anim as ANIM
    if CF.get("dia"): import inkanim; inkanim.DIA = True              # diashow: één stilstaand eindbeeld per scène
LEV = None
if CF.get("levend"):
    sys.path.insert(0, str(Path(__file__).resolve().parent)); from levend import Levend; LEV = Levend(M, CF, W, HH)


def frame(t):
    i = max(j for j, s in enumerate(STARTS) if s <= t); naam = SC[i][1]
    t0, t1 = STARTS[i], (STARTS[i + 1] if i + 1 < len(STARTS) else EIND); u = (t - t0) / max(.1, t1 - t0)
    if ANIM: img = ANIM.beeld(i, naam, t1 - .02 if CF.get("dia") else t, t0, t1).convert("RGBA")
    else: img = None
    im = None if ANIM else BEELD[naam]
    z = (1.0 + ZOOM * u) if i % 2 == 0 else (1.0 + ZOOM - ZOOM * u)          # rustig in- of uitzoomen
    cw, ch = W * 1.0 / z, HH * 1.0 / z
    if im is not None:
      dx = (im.width - cw) * (.5 + (0 if ZOOM == 0 else .25 if i % 3 == 0 else -.25 if i % 3 == 1 else 0) * (u - .5)); dy = (im.height - ch) * .5   # zoom 0 = stil beeld, harde wissel (Ink-tempo)
      img = im.crop((int(dx), int(dy), int(dx + cw), int(dy + ch))).resize((W, HH), Image.BILINEAR).convert("RGBA")
    if LEV:                                                           # "levend": bewegende camera, losse poppetjes, overvloeier
        img = LEV.beeld(i, naam, t, t0, t1)
        if i > 0 and t - t0 < .2:
            vorig = LEV.beeld(i - 1, SC[i - 1][1], t, STARTS[i - 1], t0)
            img = Image.blend(vorig, img, (t - t0) / .2)
    if t < 2.8 and CF.get("titel"):                                   # titel alleen de eerste seconden
        a = 1 if t < 2.3 else 1 - (t - 2.3) / .5
        lay = Image.new("RGBA", img.size); d = ImageDraw.Draw(lay)
        for k, regel in enumerate(CF["titel"]):
            d.text((W / 2, CF.get("titel_y", 230) + k * 135), regel, font=FI(118), fill=WIT if k == 0 else GOUD, anchor="mm", stroke_width=10, stroke_fill=(0, 0, 0))
        if a < 1: lay.putalpha(lay.getchannel("A").point(lambda v: int(v * a)))
        img.alpha_composite(lay)
    r = next((r for r in T if T[r][0] - .05 <= t <= T[r][1] + .25), None)
    if r and CF.get("ondertitels", True):                             # ondertitels, 3 woorden, huidig woord geel
        ws = [w for w in WO if w[0] == r]; gr = [ws[j:j + 3] for j in range(0, len(ws), 3)]
        g = next((g for g in gr if t <= g[-1][3] + .05), gr[-1]); d = ImageDraw.Draw(img)
        tx = [w[1].upper() for w in g]; br = sum(d.textlength(x + " ", font=FS) for x in tx); x = W / 2 - br / 2
        if br > W - 40: print(f"LET OP: ondertitel te breed bij {t:.1f}s")
        for w, s in zip(g, tx):
            d.text((x, 1520), s, font=FS, fill=GOUD if w[2] <= t <= w[3] + .05 else WIT, stroke_width=8, stroke_fill=(0, 0, 0))
            x += d.textlength(s + " ", font=FS)
    if t > EIND - .6: img.alpha_composite(Image.new("RGBA", img.size, (0, 0, 0, int(255 * (t - EIND + .6) / .6))))
    return img.convert("RGB")


def geluid():
    sr = 48000; n = int(EIND * sr)
    v, vsr = sf.read(M / "voice.wav", dtype="float32"); v = v.mean(1) if v.ndim > 1 else v
    v = np.interp(np.arange(int(len(v) * sr / vsr)) / sr, np.arange(len(v)) / vsr, v).astype(np.float32)
    stem = np.zeros(n, np.float32); stem[:min(n, len(v))] = v[:n]
    m, msr = sf.read(CF["muziek"], dtype="float32", frames=-1 if EIND > 85 else int(90 * 48000)); m = m.mean(1) if m.ndim > 1 else m   # lang: hele stuk, niet 90 s herhalen
    if len(m) / msr < EIND: m = np.tile(m, int(EIND * msr / len(m)) + 1)
    m = np.interp(np.arange(n) / sr, np.arange(len(m)) / msr, m).astype(np.float32)
    tt = np.arange(n) / sr; m *= np.minimum(1, np.minimum(tt / .5, (EIND - tt) / 1.0))
    rms = lambda a: np.sqrt(np.mean(a[np.abs(a) > 1e-4] ** 2)) + 1e-9
    mix = stem / rms(stem) * .1 + m / rms(m) * .1 * 10 ** (CF.get("muziek_db", -18) / 20)
    (M / "audio").mkdir(exist_ok=True); sf.write(M / "audio/ruw.wav", mix.astype(np.float32), sr)
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(M / "audio/ruw.wav"), "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-ar", "48000",
                    str(M / "audio/mix.wav")], check=True)


(M / "video").mkdir(exist_ok=True)
if "--stills" in sys.argv:
    ims = [frame(s + .5).resize((270, 480)) for s in STARTS]; k = 8
    o = Image.new("RGB", (270 * k, 480 * ((len(ims) + k - 1) // k)))
    for j, im in enumerate(ims): o.paste(im, ((j % k) * 270, (j // k) * 480))
    o.save(M / "video/stills.jpg", quality=88); raise SystemExit
geluid()
SNEL = not LEV and CF.get("breed") and not CF.get("ondertitels", True) and ZOOM == 0 and not CF.get("titel")
if SNEL:   # lange video: stilstaande beelden + harde wissels -> ffmpeg concat (snel, geen haperingen)
    tmp = M / "video/_kaders"; tmp.mkdir(exist_ok=True); regels = []
    for i, (s0, naam) in enumerate(SC):
        s1 = STARTS[i + 1] if i + 1 < len(STARTS) else EIND
        kp = tmp / f"{i:04d}.png"; frame(s0 + .01).save(kp)
        regels += [f"file '{kp.as_posix()}'", f"duration {s1 - s0:.3f}"]
    regels.append(f"file '{kp.as_posix()}'"); (tmp / "lijst.txt").write_text("\n".join(regels) + "\n", encoding="utf-8")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", str(tmp / "lijst.txt"), "-i", str(M / "audio/mix.wav"),
                    "-vf", f"fps={FPS},format=yuv420p,fade=t=out:st={EIND - .6:.2f}:d=0.6", "-c:v", "libx264", "-preset", "medium", "-crf", "19",
                    "-tune", "stillimage", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", str(M / "video/proef.mp4")], check=True)
    import shutil; shutil.rmtree(tmp); print("KLAAR", M / "video/proef.mp4", f"{EIND:.1f} s (snel)"); raise SystemExit
p = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{HH}", "-r", str(FPS), "-i", "-",
                      "-i", str(M / "audio/mix.wav"), "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-pix_fmt", "yuv420p",
                      "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", str(M / "video/proef.mp4")], stdin=subprocess.PIPE)
for f in range(int(EIND * FPS)): p.stdin.write(frame(f / FPS).tobytes())
p.stdin.close(); p.wait(); print("KLAAR", M / "video/proef.mp4", f"{EIND:.1f} s")
