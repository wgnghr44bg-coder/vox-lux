"""Samensmelt-short (merge-simulatie): kleine objecten vallen door een buis in een neon-cirkel; twee dezelfde
raken elkaar -> smelten samen tot het volgende, grotere object. Eindigt op het grootste object.
Geluid: één woord (bv. "Patrick") klinkt bij elke samensmelting, steeds langzamer, dieper en zwaarder.

Gebruik:
  python tools/merge_video.py <map> --woord woord.wav [--sec 60] [--test]
<map>/afbeeldingen/k0.png ... kN.png = objecten van klein naar groot (op donkere achtergrond, ComfyUI).
Uitvoer: <map>/video/merge.mp4 (1080x1920, 30 fps, -14 LUFS). --test = alleen simulatie, tijden printen.
Gratis: pymunk, Pillow, numpy, soundfile, ffmpeg.
"""
import argparse, colorsys, math, random, subprocess, sys
from pathlib import Path
import numpy as np, pymunk, soundfile as sf
from PIL import Image, ImageDraw, ImageFilter, ImageChops

sys.stdout.reconfigure(encoding="utf-8")
W, H, FPS = 1080, 1920, 30
CX, CY, R = 540, 1080, 480          # cirkel
BUIS = 46                          # halve breedte van de buis
R0, GROEI = 27, 1.355              # straal kleinste object, groei per stap


def straal(k): return R0 * GROEI ** k


# ---------- beelden ----------
def sprite(pad, r):
    im = Image.open(pad).convert("RGB")
    a = np.asarray(im).astype(np.float32)
    lum = a.mean(axis=2)
    ys, xs = np.where(lum > 60)
    cx, cy = (xs.min() + xs.max()) / 2, (ys.min() + ys.max()) / 2
    zijde = max(xs.max() - xs.min(), ys.max() - ys.min()) * 1.06
    box = (int(cx - zijde / 2), int(cy - zijde / 2), int(cx + zijde / 2), int(cy + zijde / 2))
    im = im.crop(box)
    # donkere achtergrond naar zwart duwen, zodat hij wegvalt tegen het zwarte decor
    a = np.asarray(im).astype(np.float32)
    lum = a.mean(axis=2, keepdims=True)
    a = np.clip((a - 28) * 1.12, 0, 255)
    alpha = np.clip((lum[..., 0] - 22) * 6, 0, 255)          # zachte uitsnede op helderheid
    d = int(2 * r * 1.3)                                      # konijnen zijn smal: iets groter dan de botsbol
    rgba = Image.fromarray(np.dstack([a, alpha]).astype(np.uint8), "RGBA").resize((d, d), Image.LANCZOS)
    m = Image.new("L", (d, d), 0); ImageDraw.Draw(m).ellipse((2, 2, d - 2, d - 2), fill=255)
    rgba.putalpha(ImageChops.multiply(rgba.getchannel("A"), m.filter(ImageFilter.GaussianBlur(d * 0.02))))
    return rgba


def decor():
    bg = Image.new("RGB", (W, H), (0, 0, 0))
    ring = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(ring)
    open_hoek = math.degrees(math.asin(BUIS / R)) + 1
    for i in range(720):
        h = i / 720; ang = -90 + open_hoek + h * (360 - 2 * open_hoek)
        r_, g_, b_ = colorsys.hsv_to_rgb((h * 0.95) % 1, 0.9, 1)
        x1, y1 = CX + R * math.cos(math.radians(ang)), CY + R * math.sin(math.radians(ang))
        ang2 = ang + (360 - 2 * open_hoek) / 720 + 0.3
        x2, y2 = CX + R * math.cos(math.radians(ang2)), CY + R * math.sin(math.radians(ang2))
        d.line((x1, y1, x2, y2), fill=(int(r_ * 255), int(g_ * 255), int(b_ * 255), 255), width=6)
    ytop = CY - math.sqrt(R * R - BUIS * BUIS)
    for x, kleur in ((CX - BUIS, (255, 60, 120, 255)), (CX + BUIS, (120, 200, 255, 255))):
        d.line((x, 0, x, ytop), fill=kleur, width=6)
    gloed = ring.filter(ImageFilter.GaussianBlur(14))
    bg.paste(gloed, (0, 0), gloed); bg.paste(gloed, (0, 0), gloed); bg.paste(ring, (0, 0), ring)
    return bg


# ---------- simulatie ----------
def bouw_ruimte():
    sp = pymunk.Space(); sp.gravity = (0, 2600); sp.damping = 0.92
    open_hoek = math.asin(BUIS / R)
    pts = []
    for i in range(181):
        a = -math.pi / 2 + open_hoek + i / 180 * (2 * math.pi - 2 * open_hoek)
        pts.append((CX + (R + 4) * math.cos(a), CY + (R + 4) * math.sin(a)))
    ytop = CY - math.sqrt(R * R - BUIS * BUIS)
    segs = [pymunk.Segment(sp.static_body, pts[i], pts[i + 1], 5) for i in range(len(pts) - 1)]
    segs += [pymunk.Segment(sp.static_body, (CX - BUIS - 4, -400), (CX - BUIS - 4, ytop), 5),
             pymunk.Segment(sp.static_body, (CX + BUIS + 4, -400), (CX + BUIS + 4, ytop), 5)]
    for s in segs: s.elasticity, s.friction = 0.25, 0.4
    sp.add(*segs)
    return sp


def simuleer(n_niv, sec, seed=7, spawn_ps=5.4):
    random.seed(seed)
    sp = bouw_ruimte()
    bollen = {}                          # shape -> niveau
    samen = []                           # (t, niveau, x, y)
    keyframes = []
    te_mergen = []

    def maak(niv, x, y, v=(0, 0)):
        r = straal(niv)
        b = pymunk.Body(1.0 * (niv + 1) ** 2, float("inf")); b.position = (x, y); b.velocity = v
        s = pymunk.Circle(b, r); s.elasticity, s.friction = 0.3, 0.3; s.collision_type = 1
        sp.add(b, s); bollen[s] = niv
        return s

    def botsing(arb, space, data):
        a, b = arb.shapes
        if a in bollen and b in bollen and bollen[a] == bollen[b] and bollen[a] < n_niv - 1:
            te_mergen.append((a, b))
        return True
    sp.on_collision(1, 1, begin=botsing, pre_solve=botsing)

    dt, sub = 1 / FPS, 6
    t, volgende, finale = 0.0, 0.3, None
    for f in range(int(sec * FPS)):
        if finale is None and t >= volgende:
            # alleen laten vallen als de buis-ingang vrij is
            vrij = all(not (abs(s.body.position.x - CX) < BUIS and s.body.position.y < 60) for s in bollen)
            if vrij:
                maak(0, CX + random.uniform(-6, 6), -40, (0, 900))
                volgende = t + 1 / spawn_ps
        for _ in range(sub):
            sp.step(dt / sub)
            gedaan = set()
            for a, b in te_mergen:
                if a in gedaan or b in gedaan or a not in bollen or b not in bollen: continue
                niv = bollen[a] + 1
                pa, pb = a.body.position, b.body.position
                x, y = (pa.x + pb.x) / 2, (pa.y + pb.y) / 2
                v = ((a.body.velocity.x + b.body.velocity.x) / 2, (a.body.velocity.y + b.body.velocity.y) / 2)
                for s in (a, b): sp.remove(s.body, s); del bollen[s]; gedaan.add(s)
                # binnen de cirkel houden
                dx, dy = x - CX, y - CY; dist = math.hypot(dx, dy); rr = straal(niv)
                if y > CY - R + 10 and dist + rr > R - 4:
                    k = (R - 4 - rr) / max(dist, 1); x, y = CX + dx * k, CY + dy * k
                maak(niv, x, y, v)
                samen.append((t, niv, x, y))
                if niv == n_niv - 1 and finale is None: finale = t
            te_mergen.clear()
        t += dt
        keyframes.append([(s.body.position.x, s.body.position.y, bollen[s]) for s in bollen])
        if finale is not None and t > finale + 4.5: break
    return keyframes, samen, finale


# ---------- geluid ----------
def maak_geluid(woord, samen, duur, n_niv, uit):
    sr = 44100
    tmp = uit.parent / "_woord.wav"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(woord), "-ac", "1", "-ar", str(sr), str(tmp)], check=True)
    w, _ = sf.read(str(tmp))
    versies = {}
    for niv in range(1, n_niv):
        snel = 1.0 / (1.115 ** (niv - 1))                 # langzamer + dieper (zoals een bandje dat vertraagt)
        bas = 2 + 1.6 * niv                                # zwaarder
        luid = -6 + 0.9 * niv                              # harder
        p = uit.parent / f"_v{niv}.wav"
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(tmp), "-af",
                        f"asetrate={int(sr*snel)},aresample={sr},bass=g={bas:.1f}:f=160,volume={luid:.1f}dB", str(p)], check=True)
        versies[niv], _ = sf.read(str(p))
    # extra trage versie voor de finale
    p = uit.parent / "_vfin.wav"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(tmp), "-af",
                    f"asetrate={int(sr/1.115**(n_niv))},aresample={sr},bass=g={4+1.6*n_niv:.1f}:f=140,volume={-5+0.9*n_niv:.1f}dB",
                    str(p)], check=True)
    vfin, _ = sf.read(str(p))
    # Zoals in het voorbeeld: de stem loopt bijna doorlopend. Hij herhaalt het woord in de versie van het
    # grootste object dat er nu is; elke samensmelting tot (bijna) die grootte kapt hem hard af en begint opnieuw.
    mix = np.zeros(int((duur + 2) * sr)); n_tot = len(mix)
    gebeurt = sorted(samen); gi = 0; maxniv = 0
    i, pauze = int(0.4 * sr), int(0.05 * sr)
    finale_t = next((t for t, niv, _, _ in gebeurt if niv == n_niv - 1), None)
    while i < n_tot:
        t = i / sr
        while gi < len(gebeurt) and gebeurt[gi][0] <= t + 1e-3:
            maxniv = max(maxniv, gebeurt[gi][1]); gi += 1
        if maxniv == 0: i = int(math.ceil(gebeurt[0][0] * sr)) + 1 if gebeurt else n_tot; continue
        v = vfin if (finale_t is not None and t > finale_t + 0.05 and maxniv == n_niv - 1 and t > finale_t + len(versies[maxniv]) / sr) else versies[maxniv]
        n = min(len(v), n_tot - i)
        # afkappen bij de volgende samensmelting die groot genoeg is
        for t2, niv2, _, _ in gebeurt[gi:]:
            j = int(t2 * sr)
            if j >= i + n: break
            if niv2 >= max(maxniv - 1, 1) and j > i + int(0.18 * sr): n = j - i; break
        mix[i:i + n] = v[:n] * np.linspace(1, 1, n)
        if n < len(v): mix[i + n - 64:i + n] *= np.linspace(1, 0, 64)      # klikvrij afkappen
        i += n + (pauze if n == len(v) else 0)
    mix = mix[: int(duur * sr)]
    mix /= max(1e-6, np.abs(mix).max()) / 0.9
    sf.write(str(uit), mix, sr)


# ---------- beeld renderen ----------
def render(map_, keyframes, samen, n_niv, wav, uit):
    bg = decor()
    sprites = {k: sprite(map_ / "afbeeldingen" / f"k{k}.png", straal(k) * (1.18 if k == n_niv - 1 else 1)) for k in range(n_niv)}   # finale iets groter
    flitsen = [(int(t * FPS), niv, x, y) for t, niv, x, y in samen]
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                           "-r", str(FPS), "-i", "-", "-i", str(wav), "-c:v", "libx264", "-preset", "medium", "-crf", "19",
                           "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k",
                           "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-shortest", "-movflags", "+faststart", str(uit)],
                          stdin=subprocess.PIPE)
    for f, objs in enumerate(keyframes):
        im = bg.copy()
        laag = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(laag)
        for f0, niv, x, y in flitsen:
            age = f - f0
            if 0 <= age < 10:
                r = straal(niv) * (1 + age * 0.09); a = int(200 * (1 - age / 10))
                d.ellipse((x - r, y - r, x + r, y + r), outline=(255, 255, 255, a), width=5)
                d.ellipse((x - r * .6, y - r * .6, x + r * .6, y + r * .6), fill=(255, 240, 200, a // 3))
        gloed = laag.filter(ImageFilter.GaussianBlur(10))
        for x, y, niv in sorted(objs, key=lambda o: o[2]):
            s = sprites[niv]; im.paste(s, (int(x - s.width / 2), int(y - s.height / 2)), s)
        im.paste(gloed, (0, 0), gloed); im.paste(laag, (0, 0), laag)
        ff.stdin.write(im.tobytes())
    ff.stdin.close(); ff.wait()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("map"); ap.add_argument("--woord", required=True)
    ap.add_argument("--sec", type=float, default=62); ap.add_argument("--seed", type=int, default=7)
    ap.add_argument("--spawn", type=float, default=5.4); ap.add_argument("--test", action="store_true")
    a = ap.parse_args()
    map_ = Path(a.map); n_niv = len(list((map_ / "afbeeldingen").glob("k*.png")))
    kf, samen, finale = simuleer(n_niv, a.sec, a.seed, a.spawn)
    per = {}
    for t, niv, _, _ in samen: per.setdefault(niv, t)
    print(f"{len(samen)} samensmeltingen, eerste keer per stap: " + ", ".join(f"k{k} {t:.1f}s" for k, t in sorted(per.items())))
    print(f"Finale (k{n_niv-1}): {finale if finale is None else round(finale,1)} s, video {len(kf)/FPS:.1f} s")
    if a.test: return
    (map_ / "video").mkdir(exist_ok=True)
    wav = map_ / "video" / "geluid.wav"
    maak_geluid(Path(a.woord), samen, len(kf) / FPS, n_niv, wav)
    render(map_, kf, samen, n_niv, wav, map_ / "video" / "merge.mp4")
    print("Klaar:", map_ / "video" / "merge.mp4")


if __name__ == "__main__":
    main()
