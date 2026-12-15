"""Rustig bewegend beeld voor het slaapgeluid-kanaal (15 dec 2026): één still, met flakkerend vuur/kaarslicht,
regen op het raam en bliksem. Geen tekst. Alles periodiek met --periode, zodat het blok naadloos te herhalen is.

Recept (JSON, coördinaten op het beeld van 1280x720):
{
  "beeld": "afbeeldingen/kasteel1.png",
  "vuur":   [{"x": 150, "y": 560, "r": 380, "kader": [60, 420, 250, 640]}],   # gloed + vlammen die bewegen
  "kaars":  [{"x": 537, "y": 480, "r": 70}, {"x": 567, "y": 505, "r": 60}],
  "raam":   [575, 0, 1062, 470],     # glas = koele pixels in dit kader -> regen en bliksem
  "regen":  {"druppels": 500, "sterkte": 0.22},
  "bliksem": [27.3, 63.5, 85.8, 99.0, 129.0]    # seconden (iets vóór de donder)
}
Gebruik: python tools/sfeer_beeld.py recept.json uit.mp4 --duur 180 [--geluid geluid.wav] [--periode 60]
"""
import argparse, json, math, subprocess
from pathlib import Path

import cv2
import imageio_ffmpeg
import numpy as np

FF = imageio_ffmpeg.get_ffmpeg_exe()
FPS = 24


def ruis(t, seed, P):
    """Zachte flakkerruis tussen -1 en 1; periodiek in P als P gegeven (hele aantallen golven per periode)."""
    rng = np.random.default_rng(seed); s = 0.0
    for per in (0.23, 0.37, 0.61, 1.1, 1.9, 3.3):
        f = 1 / per
        if P: f = max(1, round(f * P)) / P
        s += math.sin(2 * math.pi * f * t + rng.uniform(0, 6.28)) / (per ** -0.3)
    return s / 4


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("recept"); ap.add_argument("uit")
    ap.add_argument("--duur", type=float, required=True); ap.add_argument("--geluid")
    ap.add_argument("--periode", type=float, default=0)
    a = ap.parse_args(); R = json.load(open(a.recept, encoding="utf-8")); basis = Path(a.recept).parent; P = a.periode
    img = cv2.cvtColor(cv2.imread(str(basis / R["beeld"])), cv2.COLOR_BGR2RGB)
    img = cv2.resize(img, (1280, 720), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
    H, W = img.shape[:2]; yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    helder = img.mean(2)

    def blob(x, y, r): return np.exp(-((xx - x) ** 2 + (yy - y) ** 2) / (2 * (r / 2) ** 2))[..., None]
    vuren = []
    for v in R.get("vuur", []):
        x0, y0, x1, y1 = v["kader"]; m = np.zeros((H, W), np.float32)
        warm = np.clip((img[..., 0] - img[..., 2] - 0.25) * 3, 0, 1) * np.clip((helder - 0.3) * 3, 0, 1)
        m[y0:y1, x0:x1] = warm[y0:y1, x0:x1]; m = cv2.GaussianBlur(m, (0, 0), 3)
        vuren.append((blob(v["x"], v["y"], v["r"]), m[..., None], v["kader"]))
    kaarsen = [(blob(k["x"], k["y"], k["r"]), blob(k["x"], k["y"], k["r"] * 4), k) for k in R.get("kaars", [])]
    # vonkjes (eigenaar 15 dec: "de openhaard mag ook wel effect"): stijgen op uit het vuur, periodiek
    vonken = []
    for k, v in enumerate(R.get("vuur", [])):
        x0, y0, x1, y1 = v["kader"]; rv = np.random.default_rng(20 + k); M = v.get("vonken", 40)
        duur = rv.uniform(1.5, 3.5, M)
        if P: duur = P / np.maximum(1, np.round(P / duur))
        vonken.append(dict(x=rv.uniform(x0 + 20, x1 - 20, M), y=np.full(M, y1 - 60.0), hoog=rv.uniform(80, 220, M),
                           duur=duur, fase=rv.uniform(0, 1, M), zw=rv.uniform(4, 14, M), zf=rv.uniform(0.5, 1.5, M)))
    glas = np.zeros((H, W), np.float32)
    if "raam" in R:
        x0, y0, x1, y1 = R["raam"]; koel = np.clip((img[..., 2] - img[..., 0] + 0.02) * 8, 0, 1)
        glas[y0:y1, x0:x1] = koel[y0:y1, x0:x1]; glas = cv2.GaussianBlur(glas, (0, 0), 1.5)
    glas3 = glas[..., None]
    rg = R.get("regen", {}); rng = np.random.default_rng(7); N = rg.get("druppels", 0)
    if N:
        x0, y0, x1, y1 = R["raam"]; hoogte = y1 - y0 + 40
        dx = rng.uniform(x0, x1, N); dy0 = rng.uniform(0, hoogte, N); dl = rng.uniform(8, 22, N)
        # snelheid zo dat elke druppel in een periode een heel aantal keer rond gaat (naadloos)
        sp = rng.uniform(500, 900, N)
        if P: sp = np.maximum(1, np.round(sp * P / hoogte)) * hoogte / P
        da = rng.uniform(0.4, 1.0, N)
    flits = R.get("bliksem", [])

    def bliksem(t):
        s = 0.0
        for f in flits:
            d = t - f
            if 0 <= d < 1.2:
                s = max(s, math.exp(-d / 0.08) + 0.6 * math.exp(-max(0, d - 0.25) / 0.1) * (d >= 0.25))
        return min(1.0, s)

    cmd = [FF, "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-"]
    if a.geluid: cmd += ["-i", a.geluid]
    cmd += ["-vf", "scale=1920:1080:flags=lanczos", "-c:v", "libx264", "-preset", "medium", "-crf", "20",
            "-pix_fmt", "yuv420p"]
    if a.geluid: cmd += ["-c:a", "aac", "-b:a", "192k", "-shortest"]
    cmd += [a.uit]; pr = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    n = int(a.duur * FPS)
    for i in range(n):
        t = i / FPS; fr = img.copy()
        for k, (gloed, vlam, (x0, y0, x1, y1)) in enumerate(vuren):
            f = ruis(t, 10 + k, P)
            # vlammen: golvende verschuiving omhoog in het vuurkader
            sub = img[y0:y1, x0:x1]; hh, ww = sub.shape[:2]; gy, gx = np.mgrid[0:hh, 0:ww].astype(np.float32)
            fase = 2 * math.pi * (t / (P / round(P / 0.7)) if P else t / 0.7)
            omhoog = (1 - gy / hh)                                            # bovenin beweegt de vlam het meest
            mx = gx + 5.0 * np.sin(gy / 8 + fase) * omhoog + 2.0 * np.sin(gy / 17 - fase * 0.6)
            my = gy + 7.0 * (0.5 + 0.5 * np.sin(gx / 11 - fase * 1.3)) * omhoog
            bew = cv2.remap(sub, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
            m = vlam[y0:y1, x0:x1]; fr[y0:y1, x0:x1] = fr[y0:y1, x0:x1] * (1 - m) + bew * m
            fr *= 1 + gloed * (0.14 * f) * np.array([1.0, 0.85, 0.6], np.float32)
            fr += vlam * (0.20 * f) * np.array([1.0, 0.6, 0.2], np.float32)
            vk = vonken[k]; p = ((t / vk["duur"]) + vk["fase"]) % 1
            vx = vk["x"] + vk["zw"] * np.sin(2 * math.pi * p * vk["zf"]); vy = vk["y"] - vk["hoog"] * p
            vonk = np.zeros((H, W), np.float32)
            for j in range(len(p)):
                if p[j] < 0.9: cv2.circle(vonk, (int(vx[j]), int(vy[j])), 1, float((1 - p[j]) ** 1.5), -1, cv2.LINE_AA)
            vonk = cv2.GaussianBlur(vonk, (0, 0), 1.2) * 1.6
            fr += vonk[..., None] * np.array([1.0, 0.55, 0.15], np.float32)
        for k, (g, wand, kd) in enumerate(kaarsen):
            f = ruis(t, 50 + k, P)
            fr *= 1 + g * (0.22 * f) + wand * (0.05 * f)
            if "vlam" in kd:                                                  # vlam wiegt zacht heen en weer
                x0, y0, x1, y1 = kd["vlam"]; sub = img[y0:y1, x0:x1]; hh, ww = sub.shape[:2]
                gy, gx = np.mgrid[0:hh, 0:ww].astype(np.float32); omhoog = (1 - gy / hh) ** 1.5
                zw = 1.6 * math.sin(2 * math.pi * t / (P / round(P / 1.7) if P else 1.7) + k) + 0.8 * f
                bew = cv2.remap(sub, gx - zw * omhoog, gy + 1.2 * f * omhoog, cv2.INTER_LINEAR,
                                borderMode=cv2.BORDER_REPLICATE)
                zacht = (np.hanning(hh + 2)[1:-1, None] * np.hanning(ww + 2)[None, 1:-1]) ** 0.5
                zacht = zacht[..., None].astype(np.float32)
                fr[y0:y1, x0:x1] = fr[y0:y1, x0:x1] * (1 - zacht) + bew * (1 + 0.2 * f) * zacht
        if N:
            laag = np.zeros((H, W), np.float32); x0, y0, x1, y1 = R["raam"]
            y = (dy0 + sp * t) % hoogte + y0 - 20
            for j in range(N):
                cv2.line(laag, (int(dx[j]), int(y[j])), (int(dx[j] - 1), int(y[j] + dl[j])), float(da[j]), 1, cv2.LINE_AA)
            laag = cv2.GaussianBlur(laag, (0, 0), 0.6)
            fr += (laag * glas)[..., None] * rg.get("sterkte", 0.2) * np.array([0.8, 0.85, 0.95], np.float32)
        b = bliksem(t)
        if b > 0:
            fr += glas3 * b * 0.55 * np.array([0.85, 0.9, 1.0], np.float32)
            fr += b * 0.05 * np.array([0.7, 0.8, 1.0], np.float32)
        pr.stdin.write((np.clip(fr, 0, 1) * 255).astype(np.uint8).tobytes())
        if i % (FPS * 30) == 0: print(f"{t:.0f}/{a.duur:.0f} s", flush=True)
    pr.stdin.close(); pr.wait(); print("klaar:", a.uit)


if __name__ == "__main__":
    main()
