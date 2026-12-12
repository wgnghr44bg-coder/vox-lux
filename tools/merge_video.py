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
ZWAARTE = 2600                     # zwaartekracht (lager = rustiger vallen)
EINDE = 2.6                        # seconden na het grootste object
STEM_TRAAG = 1.2                   # per stap zoveel trager/dieper (1.115 = mild)
STEM_START = 0.7                   # snelheid van het woord bij de eerste stap (voorbeeld: al lang, 1+ s)
SPAWNS = []                        # tijden waarop een object uit de buis valt (voor de wachtrij)
MAGNEET, MAGNEET_BEREIK = 0.0, 3.0  # aantrekking tussen gelijke objecten (deel van de zwaartekracht)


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
    sp = pymunk.Space(); sp.gravity = (0, ZWAARTE); sp.damping = 0.92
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
            ytop = CY - math.sqrt(R * R - BUIS * BUIS)
            vrij = all(not (abs(s.body.position.x - CX) < BUIS and s.body.position.y < ytop + straal(0) * 1.3) for s in bollen)
            if vrij:
                maak(0, CX + random.uniform(-8, 8), ytop - straal(0) - 2, (random.uniform(-260, 260), 0.2 * ZWAARTE))
                SPAWNS.append(t)
                volgende = t + 1 / spawn_ps
        # zachte 'magneet' tussen dezelfde objecten, zodat ze elkaar vinden (minder losse restjes)
        lijst = list(bollen.items())
        for ia in range(len(lijst)):
            sa, na = lijst[ia]
            for ib in range(ia + 1, len(lijst)):
                sb, nb = lijst[ib]
                if na != nb or na >= n_niv - 1: continue
                d = sb.body.position - sa.body.position; afst = d.length
                if 1 < afst < MAGNEET_BEREIK * straal(na) * 2:
                    kr = d / afst * MAGNEET * sa.body.mass * ZWAARTE
                    sa.body.apply_force_at_local_point(tuple(kr)); sb.body.apply_force_at_local_point(tuple(-kr))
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
                maak(niv, x, y, (v[0] + random.uniform(-90, 90), v[1]))   # klein zetje: geen rechte toren
                samen.append((t, niv, x, y))
                if niv == n_niv - 1 and finale is None: finale = t
            te_mergen.clear()
        t += dt
        keyframes.append([(s.body.position.x, s.body.position.y, bollen[s]) for s in bollen])
        if finale is not None and t > finale + EINDE: break
    return keyframes, samen, finale


# ---------- geluid ----------
def maak_geluid(woord, samen, duur, n_niv, uit):
    sr = 44100
    tmp = uit.parent / "_woord.wav"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(woord), "-ac", "1", "-ar", str(sr), str(tmp)], check=True)
    w, _ = sf.read(str(tmp))
    versies = {}
    for niv in range(1, n_niv):
        snel = STEM_START / (STEM_TRAAG ** (niv - 1))     # langzamer + dieper (zoals een bandje dat vertraagt)
        bas = 2 + 2.6 * niv                                # zwaarder
        luid = -8 + 1.3 * niv                              # harder
        p = uit.parent / f"_v{niv}.wav"
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(tmp), "-af",
                        f"asetrate={int(sr*snel)},aresample={sr},bass=g={bas:.1f}:f=160,volume={luid:.1f}dB", str(p)], check=True)
        v_, _ = sf.read(str(p))
        start = max(0, int(np.argmax(np.abs(v_) > 0.05 * np.abs(v_).max())) - int(0.004 * sr))
        versies[niv] = v_[start:]                         # stilte vooraan weg: geluid valt precies op de flits
    # extra trage versie voor de finale
    p = uit.parent / "_vfin.wav"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(tmp), "-af",
                    f"asetrate={int(sr/1.115**(n_niv))},aresample={sr},bass=g={4+1.6*n_niv:.1f}:f=140,volume={-5+0.9*n_niv:.1f}dB",
                    str(p)], check=True)
    vfin, _ = sf.read(str(p))
    # Zoals het voorbeeld (eigenaar-mp3 onder de flitsen gelegd, 12 dec): elke samensmelting knipt het geluid
    # hard af en start het woord opnieuw, precies op de flits. Het woord klinkt één keer (lang: 1-3+ s);
    # komt er geen nieuwe samensmelting, dan klinkt het uit en is het stil.
    mix = np.zeros(int((duur + 3) * sr)); n_tot = len(mix)
    gebeurt = sorted(samen)
    for k, (t, niv, _, _) in enumerate(gebeurt):
        i = int(round(t * FPS)) * sr // FPS
        j = int(round(gebeurt[k + 1][0] * FPS)) * sr // FPS if k + 1 < len(gebeurt) else n_tot
        v = versies[niv]; n = min(len(v), j - i, n_tot - i)
        if n <= 0: continue
        stuk = v[:n].copy()
        if n < len(v): stuk[-min(128, n):] *= np.linspace(1, 0, min(128, n))
        mix[i:i + n] = stuk
    mix = mix[: int(duur * sr)]
    mix /= max(1e-6, np.abs(mix).max()) / 0.9
    sf.write(str(uit), mix, sr)


# ---------- beeld renderen ----------
def render(map_, keyframes, samen, n_niv, wav, uit):
    bg = decor()
    sprites = {k: sprite(map_ / "afbeeldingen" / f"k{STAPPEN[k]}.png", straal(k) * (1.18 if k == n_niv - 1 else 1)) for k in range(n_niv)}   # finale iets groter
    flitsen = [(int(t * FPS), niv, x, y) for t, niv, x, y in samen]
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                           "-r", str(FPS), "-i", "-", "-i", str(wav), "-c:v", "libx264", "-preset", "medium", "-crf", "19",
                           "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k",
                           "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-shortest", "-movflags", "+faststart", str(uit)],
                          stdin=subprocess.PIPE)
    for f, objs in enumerate(keyframes):
        im = bg.copy()
        laag = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(laag)
        voor = Image.new("RGBA", (W, H), (0, 0, 0, 0)); dv = ImageDraw.Draw(voor); fl = None
        for f0, niv, x, y in flitsen:
            age = f - f0; duur_f = 26 if niv < n_niv - 1 else 40
            if 0 <= age < duur_f:
                k = age / duur_f; r = straal(niv); a = int(255 * (1 - k) ** 1.3)
                kern = r * (0.95 - 0.5 * k)
                d.ellipse((x - kern, y - kern, x + kern, y + kern), fill=(255, 245, 225, int(a * 0.85)))
                groot = 1.2 + k * 2.4                                   # ringen dijen ver uit (voorbeeld: tot ~3x)
                for nr, f_ in enumerate((1.0, 0.72)):                   # twee dunne ringen
                    rr = r * groot * f_
                    dv.ellipse((x - rr, y - rr, x + rr, y + rr), outline=(255, 235, 200, int(a * (0.9 - nr * 0.35))), width=2)
                rr = r * groot
                for q in range(8):                                      # lichtparels op de buitenste ring
                    h = q / 8 * 2 * math.pi + niv
                    px, py = x + math.cos(h) * rr, y + math.sin(h) * rr; pr = 3 + 2 * (1 - k)
                    d.ellipse((px - pr * 4, py - pr * 4, px + pr * 4, py + pr * 4), fill=(255, 240, 210, a // 2))
                    dv.ellipse((px - pr, py - pr, px + pr, py + pr), fill=(255, 255, 245, a))
                if niv == n_niv - 1:                                    # finale: gouden gloed vanuit de haas
                    fa = 230 * (1 - k) ** 2.2
                    if fl is None: fl = Image.new("RGBA", (W, H), (0, 0, 0, 0))
                    df = ImageDraw.Draw(fl)
                    for st in range(10):
                        rad = 1100 * (1 - st / 10)
                        df.ellipse((x - rad, y - rad, x + rad, y + rad), fill=(255, 215, 140, int(fa * (st + 1) / 10 * 0.32)))
        # wachtrij in de buis: konijntjes die op hun beurt wachten en mee zakken
        ytop = CY - math.sqrt(R * R - BUIS * BUIS); t = f / FPS
        nxt = next((x for x in SPAWNS if x > t), None)
        if nxt is not None:
            prv = max([x for x in SPAWNS if x <= t], default=0.0)
            vooruit = 1 - (nxt - t) / max(nxt - prv, 1e-3)
            s0 = sprites[0]; tussen = straal(0) * 2.02
            for q in range(14):
                qy = ytop - straal(0) - 2 - (q + 1) * tussen + vooruit * tussen
                if qy < -s0.height: break
                im.paste(s0, (int(CX - s0.width / 2), int(qy - s0.height / 2)), s0)
        gloed = laag.filter(ImageFilter.GaussianBlur(22))
        im.paste(gloed, (0, 0), gloed)
        for x, y, niv in sorted(objs, key=lambda o: o[2]):
            s = sprites[niv]; im.paste(s, (int(x - s.width / 2), int(y - s.height / 2)), s)
        vg = voor.filter(ImageFilter.GaussianBlur(2)); im.paste(vg, (0, 0), vg); im.paste(voor, (0, 0), voor)
        if fl is not None:                                  # zachte gouden gloed over alles (geen ringen zichtbaar)
            fl = fl.resize((W // 8, H // 8)).filter(ImageFilter.GaussianBlur(12)).resize((W, H), Image.BILINEAR); im.paste(fl, (0, 0), fl)
        ff.stdin.write(im.tobytes())
    ff.stdin.close(); ff.wait()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("map"); ap.add_argument("--woord", required=True)
    ap.add_argument("--sec", type=float, default=62); ap.add_argument("--seed", type=int, default=7)
    ap.add_argument("--spawn", type=float, default=5.4); ap.add_argument("--test", action="store_true")
    ap.add_argument("--stappen", help="welke plaatjes, bv. 0,1,2,3,4,5,7,8 (standaard alle)")
    ap.add_argument("--r0", type=float, default=27); ap.add_argument("--groei", type=float, default=1.355)
    ap.add_argument("--stemtraag", type=float, default=1.2); ap.add_argument("--stemstart", type=float, default=0.7); ap.add_argument("--einde", type=float, default=2.6)
    ap.add_argument("--zwaarte", type=float, default=2600); ap.add_argument("--magneet", type=float, default=0.0)
    a = ap.parse_args()
    global R0, GROEI, ZWAARTE, STAPPEN, MAGNEET
    R0, GROEI, ZWAARTE, MAGNEET = a.r0, a.groei, a.zwaarte, a.magneet
    global STEM_TRAAG, EINDE, STEM_START
    STEM_TRAAG, EINDE, STEM_START = a.stemtraag, a.einde, a.stemstart
    map_ = Path(a.map)
    STAPPEN = [int(x) for x in a.stappen.split(",")] if a.stappen else sorted(int(f.stem[1:]) for f in (map_ / "afbeeldingen").glob("k*.png"))
    n_niv = len(STAPPEN)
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
