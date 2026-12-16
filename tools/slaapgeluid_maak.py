"""Old Night Sleep (slaapgeluid-kanaal, eigenaar 15 dec 2026): één video van 10 uur uit één recept.

Map: kanalen/slaapgeluid/video/<slug>/recept.json, bv.
{
  "nr": 15, "titel": "Christmas Eve in a Winter Cabin, 1800s | Crackling Fireplace & Soft Wind for Deep Sleep | 10 Hours",
  "beschrijving": "A quiet winter cabin on Christmas Eve ...",    # kort, geen bronnen (eigenaar 15 dec)
  "tags": "fireplace sounds, christmas ambience, ...",
  "beeld_prompt": "Cinematic digital painting, ... no people, no text",
  "uren": 10, "blok_min": 10, "bliksem_per_blok": 0,           # >0 alleen bij onweer
  "geluid": { ... recept voor tools/sfeer_geluid.py: doel_lufs, profiel, lagen ... }
}
Stappen (los te draaien, of 'alles'):
  beeld     ComfyUI -> afbeeldingen/beeld.png; zoekt vuur/kaarsen/raam -> beeld.json + regio-check.jpg (BEKIJKEN)
  blok      bewegend beeldblok van blok_min (naadloos herhaalbaar) -> blok.mp4
  geluid    10 uur geluid in blokken van blok_min (nooit herhaald), donder precies op de bliksem -> geluid.flac
  samen     blok herhalen tot 10 uur (zonder opnieuw coderen) + geluid -> video.mp4, thumbnail.jpg
  controle  lengte, luidheid op 5 plekken, LRA, stilte/klik-check, beelden op 6 plekken -> controle.jpg + CONTROLE.md
Gebruik: python tools/slaapgeluid_maak.py <stap|alles> <map>
"""
import json, math, os, subprocess, sys, time
from pathlib import Path

import cv2
import imageio_ffmpeg
import numpy as np
import soundfile as sf

sys.stdout.reconfigure(encoding="utf-8")
HIER = Path(__file__).parent; sys.path.insert(0, str(HIER))
FF = imageio_ffmpeg.get_ffmpeg_exe(); SR = 48000
REPO = HIER.parent


def lees_recept(m): return json.load(open(m / "recept.json", encoding="utf-8"))


# ---------- beeld ----------
def regio(img):
    """Vindt vuur, kaarsen en raam in een still van 1280x720 (RGB 0-1).
    Vuur = felle oranje/gele vlammen (niet de verlichte muur); kaars = klein fel vlammetje; raam = alle koele ruiten samen."""
    from scipy import ndimage as nd
    R, G, B = img[..., 0], img[..., 1], img[..., 2]; L = img.mean(2); H, W = L.shape; uit = {}
    def delen(masker, sluit=1):
        lab, n = nd.label(nd.binary_closing(masker, iterations=sluit) if sluit else masker)
        return sorted([(int((lab[s] == i + 1).sum()), s) for i, s in enumerate(nd.find_objects(lab))], key=lambda x: -x[0])
    def bbox(s): return s[1].start, s[0].start, s[1].stop, s[0].stop
    vlam = (R > 0.85) & (G > 0.45) & (B < 0.55) & (R - B > 0.35)
    vuren = []
    for opp, s in delen(vlam, 3):
        x0, y0, x1, y1 = bbox(s); w, h = x1 - x0, y1 - y0
        if opp < 900 or len(vuren) >= 2: continue
        k = [max(0, x0 - 25), max(0, y0 - 45), min(W, x1 + 25), min(H, y1 + 20)]
        vuren.append({"x": (x0 + x1) // 2, "y": (y0 + y1) // 2, "r": int(max(w, h) * 2.4), "kader": k,
                      "vonken": 45 if opp > 4000 else 20})
    if vuren: uit["vuur"] = vuren
    def in_vuur(x, y): return any(v["kader"][0] - 30 <= x <= v["kader"][2] + 30 and v["kader"][1] - 30 <= y <= v["kader"][3] + 30 for v in vuren)
    fel = (L > 0.8) & (R >= B) & (R > 0.85)
    kaarsen = []
    for opp, s in delen(fel, 1):
        x0, y0, x1, y1 = bbox(s); w, h = x1 - x0, y1 - y0; cx, cy = (x0 + x1) // 2, (y0 + y1) // 2
        if not (8 <= opp <= 500) or h < w * 1.2 or in_vuur(cx, cy) or len(kaarsen) >= 6: continue
        # een kaarsvlam heeft een warme gloed eromheen
        rand = img[max(0, y0 - 15):y1 + 15, max(0, x0 - 15):x1 + 15]
        if (rand[..., 0] - rand[..., 2]).mean() < 0.15: continue
        kaarsen.append({"x": cx, "y": cy + h // 2, "r": int(max(50, h * 4)),
                        "vlam": [max(0, x0 - 8), max(0, y0 - 10), min(W, x1 + 8), min(H, y1 + 6)]})
    if kaarsen: uit["kaars"] = kaarsen
    koel = (B - R > 0.03) & (L > 0.15)
    ruiten = [s for opp, s in delen(koel, 2) if opp > 0.003 * H * W]
    if ruiten:
        x0, y0, x1, y1 = bbox(ruiten[0]); veranderd = True
        while veranderd:                                  # ruiten naast elkaar (gescheiden door spijlen) samenvoegen
            veranderd = False
            for s in ruiten[1:]:
                a0, b0, a1, b1 = bbox(s)
                if a0 < x1 + 40 and a1 > x0 - 40 and b0 < y1 + 40 and b1 > y0 - 40 and (a0 < x0 or b0 < y0 or a1 > x1 or b1 > y1):
                    x0, y0, x1, y1 = min(x0, a0), min(y0, b0), max(x1, a1), max(y1, b1); veranderd = True
        if (x1 - x0) * (y1 - y0) > 0.02 * H * W: uit["raam"] = [x0, y0, x1, y1]
    return uit


def stap_beeld(m, r):
    pr = m / "prompts.txt"; pr.write_text(f"beeld|{r['beeld_prompt']}\n", encoding="utf-8")
    if not (m / "afbeeldingen" / "beeld.png").exists():
        subprocess.run([sys.executable, str(HIER / "comfy" / "comfy_batch.py"), str(HIER / "comfy" / "zimage_api.json"), str(m)], check=True)
    img = cv2.cvtColor(cv2.imread(str(m / "afbeeldingen" / "beeld.png")), cv2.COLOR_BGR2RGB)
    img = cv2.resize(img, (1280, 720), interpolation=cv2.INTER_AREA)
    rg = regio(img.astype(np.float32) / 255)
    bj = {"beeld": "afbeeldingen/beeld.png", **rg}
    if "raam" in rg: bj["regen"] = {"druppels": 450, "sterkte": 0.2} if r.get("regen_op_raam", True) else {"druppels": 0}
    if (m / "beeld.json").exists():                       # met de hand verbeterd: niet overschrijven
        print("beeld.json bestaat al (handwerk blijft staan)")
    else:
        json.dump(bj, open(m / "beeld.json", "w", encoding="utf-8"), indent=1)
    bj = json.load(open(m / "beeld.json", encoding="utf-8"))
    c = cv2.cvtColor(img, cv2.COLOR_RGB2BGR)
    for v in bj.get("vuur", []): x0, y0, x1, y1 = v["kader"]; cv2.rectangle(c, (x0, y0), (x1, y1), (0, 140, 255), 2); cv2.putText(c, "VUUR", (x0, y0 - 5), 0, .6, (0, 140, 255), 2)
    for k in bj.get("kaars", []): x0, y0, x1, y1 = k["vlam"]; cv2.rectangle(c, (x0, y0), (x1, y1), (0, 255, 255), 1)
    if "raam" in bj: x0, y0, x1, y1 = bj["raam"]; cv2.rectangle(c, (x0, y0), (x1, y1), (255, 200, 0), 2); cv2.putText(c, "RAAM", (x0 + 5, y0 + 20), 0, .6, (255, 200, 0), 2)
    cv2.imwrite(str(m / "regio-check.jpg"), c)
    print("beeld klaar; BEKIJK", m / "afbeeldingen" / "beeld.png", "en regio-check.jpg:",
          {k: (len(v) if isinstance(v, list) and k != "raam" else v) for k, v in bj.items() if k in ("vuur", "kaars", "raam")})


def flitsen(r):
    """Bliksemmomenten binnen één blok: rustig verspreid, niet aan de randen (naad)."""
    n = r.get("bliksem_per_blok", 0); B = r.get("blok_min", 10) * 60
    if not n: return []
    rng = np.random.default_rng(r.get("nr", 1)); vak = B / n
    return [round(float(i * vak + rng.uniform(0.25, 0.75) * vak), 1) for i in range(n)]


def stap_blok(m, r):
    bj = json.load(open(m / "beeld.json", encoding="utf-8")); bj["bliksem"] = flitsen(r) if "raam" in bj else []
    json.dump(bj, open(m / "beeld.json", "w", encoding="utf-8"), indent=1)
    B = r.get("blok_min", 10) * 60
    subprocess.run([sys.executable, str(HIER / "sfeer_beeld.py"), str(m / "beeld.json"), str(m / "blok.mp4"),
                    "--duur", str(B), "--periode", str(B)], check=True)


# ---------- geluid ----------
def stap_geluid(m, r):
    import sfeer_geluid as sg
    B = r.get("blok_min", 10) * 60; uren = r.get("uren", 10); X = 6                 # 6 s overvloeien tussen blokken
    aantal = math.ceil(uren * 3600 / B); g = dict(r["geluid"]); g["duur"] = B + X
    vertraging = 1.5                                                                   # donder 1,5 s na de flits
    fl = json.load(open(m / "beeld.json", encoding="utf-8")).get("bliksem", []) if (m / "beeld.json").exists() else []
    uit = m / "geluid.flac"; eq = None; staart = None; tmp = str(m / "_blok.wav")
    with sf.SoundFile(str(uit), "w", SR, 2, format="FLAC", subtype="PCM_24") as f:
        for i in range(aantal):
            t0 = time.time()
            eq = sg.maak(g, m, tmp, fade=False, seed_extra=1000 + i * 17, donder_tijden=[t + vertraging for t in fl], eq=eq)
            x, _ = sf.read(tmp, always_2d=True); x = x[: (B + X) * SR]
            if len(x) < (B + X) * SR: x = np.pad(x, ((0, (B + X) * SR - len(x)), (0, 0)))
            if staart is not None:                                                     # gelijke-kracht overvloeiing
                k = X * SR; a = np.sqrt(np.linspace(0, 1, k))[:, None]; x[:k] = staart * np.sqrt(1 - a ** 2) + x[:k] * a
            if i == 0: x[: 3 * SR] *= np.linspace(0, 1, 3 * SR)[:, None]
            stuk = x[: B * SR]
            if i == aantal - 1: stuk[-10 * SR:] *= np.linspace(1, 0, 10 * SR)[:, None]
            f.write(stuk.astype(np.float32)); staart = x[B * SR: (B + X) * SR].copy()
            print(f"geluid blok {i + 1}/{aantal} ({time.time() - t0:.0f} s)", flush=True)
    os.remove(tmp); json.dump({"eq": eq}, open(m / "geluid-eq.json", "w"), indent=0)


# ---------- samen + controle ----------
def stap_samen(m, r):
    sec = r.get("uren", 10) * 3600
    subprocess.run([FF, "-v", "error", "-y", "-stream_loop", "-1", "-i", str(m / "blok.mp4"), "-i", str(m / "geluid.flac"),
                    "-map", "0:v", "-map", "1:a", "-t", str(sec), "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
                    "-movflags", "+faststart", str(m / "video.mp4")], check=True)
    img = cv2.imread(str(m / "afbeeldingen" / "beeld.png")); img = cv2.resize(img, (1280, 720), interpolation=cv2.INTER_LANCZOS4)
    cv2.imwrite(str(m / "thumbnail.jpg"), img, [cv2.IMWRITE_JPEG_QUALITY, 90])        # geen tekst, zoals de grote kanalen
    print("klaar:", m / "video.mp4")


def stap_controle(m, r):
    import geluid_meten as gm
    v = m / "video.mp4"; sec = r.get("uren", 10) * 3600; fout = []
    d = float(subprocess.run([FF.replace("ffmpeg", "ffprobe") if os.path.exists(FF.replace("ffmpeg", "ffprobe")) else "ffprobe",
                              "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(v)],
                             capture_output=True, text=True).stdout.strip() or 0)
    if abs(d - sec) > 5: fout.append(f"lengte {d:.0f} s, verwacht {sec}")
    regels = [f"# Controle {m.name}", f"- lengte: {d / 3600:.2f} uur", f"- grootte: {v.stat().st_size / 1e9:.1f} GB"]
    doel = r["geluid"].get("doel_lufs", -28); ims = []
    for k, t in enumerate(np.linspace(min(600, sec * 0.1), max(sec * 0.6, sec - 900), 5)):
        tmp = str(m / f"_c{k}.wav")
        subprocess.run([FF, "-v", "error", "-y", "-ss", str(int(t)), "-t", str(int(min(120, sec * 0.15))), "-i", str(v), "-vn", tmp], check=True)
        x = gm.meet(tmp); os.remove(tmp)
        regels.append(f"- geluid @ {t / 3600:.1f} u: {x['lufs']} LUFS, LRA {x['lra']}, zwaartepunt {x['zwaartepunt']} Hz")
        if abs(x["lufs"] - doel) > 3: fout.append(f"luidheid {x['lufs']} @ {t / 3600:.1f} u (doel {doel})")
        if x["lra"] > 6: fout.append(f"LRA {x['lra']} @ {t / 3600:.1f} u (te onrustig)")
    # stilte/klik op de naden tussen geluidsblokken (elke blok_min)
    B = r.get("blok_min", 10) * 60; x, _ = sf.read(str(m / "geluid.flac"), frames=SR * (3 * B + 30), always_2d=True)
    for naad in [n for n in (B, 2 * B) if (n + 5) * SR <= len(x)]:
        stuk = x[(naad - 5) * SR:(naad + 8) * SR].mean(1); e = np.sqrt(np.convolve(stuk ** 2, np.ones(480) / 480, "same"))
        if e.min() < e.mean() * 0.2: fout.append(f"gat in het geluid rond {naad} s")
        # klik = sprong precies op een overgang (naad of einde van de 6 s overvloeiing, ±50 ms) die groter is dan
        # wat het geluid eromheen al doet; knappend haardvuur heeft overal zulke sprongen (16 dec 2026)
        dd = np.abs(np.diff(stuk)); rond = np.percentile(dd, 99.99)
        for p in (5 * SR, 11 * SR):
            if p + 2400 > len(dd): continue
            w = dd[p - 2400:p + 2400].max()
            if w > 0.3 and w > rond * 1.5: fout.append(f"klik rond {naad + (p - 5 * SR) // SR} s")
    for t in np.linspace(30, sec - 60, 6):
        p = str(m / f"_f.jpg"); subprocess.run([FF, "-v", "error", "-y", "-ss", str(int(t)), "-i", str(v), "-frames:v", "1", "-vf", "scale=640:-1", p], check=True)
        ims.append(cv2.imread(p))
    os.remove(str(m / "_f.jpg"))
    cv2.imwrite(str(m / "controle.jpg"), np.vstack([np.hstack(ims[:3]), np.hstack(ims[3:])]))
    regels.append(f"- beeld: controle.jpg (6 momenten) en regio-check.jpg ZELF BEKIJKEN")
    regels.append("**SLAAPGELUID: GOED**" if not fout else "**SLAAPGELUID: FOUT**\n" + "\n".join(f"- {f}" for f in fout))
    (m / "CONTROLE.md").write_text("\n".join(regels) + "\n", encoding="utf-8"); print("\n".join(regels))
    return not fout


STAPPEN = {"beeld": stap_beeld, "blok": stap_blok, "geluid": stap_geluid, "samen": stap_samen, "controle": stap_controle}

if __name__ == "__main__":
    stap, m = sys.argv[1], Path(sys.argv[2]); r = lees_recept(m)
    for s in (["beeld", "blok", "geluid", "samen", "controle"] if stap == "alles" else [stap]):
        print(f"== {s}", flush=True); ok = STAPPEN[s](m, r)
        if s == "controle" and ok is False: sys.exit(2)
