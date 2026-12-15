"""Meet hoe een sfeergeluid klinkt, om onze mix te vergelijken met grote kanalen (eigenaar 15 dec 2026:
"kun je geluiden luisteren van grote kanalen ... dan weet je ongeveer hoe de audio hoort te klinken").

Per bestand: luidheid (LUFS), dynamiek (LRA), klankverdeling over 6 banden, zwaartepunt (helderheid),
knisper-/tikjes per seconde (scherpe pieken), stereobreedte. Plus een gemiddeld 1/3-octaafspectrum
(--profiel uit.json) dat sfeer_geluid.py kan gebruiken om onze klank daarop af te stemmen.

Gebruik: python tools/geluid_meten.py a.wav b.mp3 ... [--profiel profiel.json]
"""
import json, re, subprocess, sys
import imageio_ffmpeg
import numpy as np

FF = imageio_ffmpeg.get_ffmpeg_exe(); SR = 44100
BANDEN = [(20, 100, "sub"), (100, 300, "laag"), (300, 1000, "laagmid"), (1000, 3000, "mid"), (3000, 8000, "hoog"), (8000, 20000, "lucht")]
TERTS = [20 * 2 ** (i / 3) for i in range(31)]          # 20 Hz .. 20 kHz


def lees(p):
    raw = subprocess.run([FF, "-v", "error", "-i", p, "-f", "f32le", "-ac", "2", "-ar", str(SR), "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).reshape(-1, 2)


def lufs(p):
    e = subprocess.run([FF, "-hide_banner", "-i", p, "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr
    i = re.findall(r"I:\s+(-?[\d.]+) LUFS", e); l = re.findall(r"LRA:\s+([\d.]+) LU", e)
    return float(i[-1]), float(l[-1])


def meet(p):
    x = lees(p); m = x.mean(1); n = 1 << 15; spec = np.zeros(n // 2 + 1)
    for s in range(0, len(m) - n, n): spec += np.abs(np.fft.rfft(m[s:s + n] * np.hanning(n))) ** 2
    f = np.fft.rfftfreq(n, 1 / SR); tot = spec[f > 20].sum()
    band = {naam: round(100 * spec[(f >= a) & (f < b)].sum() / tot, 1) for a, b, naam in BANDEN}
    zw = float((spec * f).sum() / spec.sum())
    terts = [10 * np.log10(spec[(f >= a) & (f < a * 2 ** (1 / 3))].mean() + 1e-20) for a in TERTS]
    terts = [round(t - max(terts), 1) for t in terts]
    # knisper: korte pieken (5 ms) die 10 dB boven het omringende niveau (0,5 s) uitsteken
    w = int(0.005 * SR); e = np.sqrt(np.convolve(m ** 2, np.ones(w) / w, "same")[::w] + 1e-12)
    k = 100; bg = np.convolve(e, np.ones(k) / k, "same"); pk = (e > bg * 3.16)
    tikjes = int((np.diff(pk.astype(int)) == 1).sum()) / (len(m) / SR)
    l, r = x[:, 0], x[:, 1]; corr = float(np.corrcoef(l, r)[0, 1]) if l.std() > 0 and r.std() > 0 else 1.0
    I, lra = lufs(p)
    return dict(bestand=p.replace("\\", "/").split("/")[-1][:60], lufs=I, lra=lra, zwaartepunt=int(zw),
                tikjes_per_s=round(tikjes, 1), stereo_corr=round(corr, 2), **band, terts=terts)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    bestanden = [a for a in sys.argv[1:] if not a.startswith("--") and not a.endswith(".json")]
    uit = [meet(b) for b in bestanden]
    kop = ["lufs", "lra", "zwaartepunt", "tikjes_per_s", "stereo_corr"] + [b[2] for b in BANDEN]
    print(f"{'bestand':42s} " + " ".join(f"{k[:9]:>9s}" for k in kop))
    for u in uit: print(f"{u['bestand'][:42]:42s} " + " ".join(f"{u[k]:>9}" for k in kop))
    if "--profiel" in sys.argv:
        p = sys.argv[sys.argv.index("--profiel") + 1]
        gem = np.mean([u["terts"] for u in uit], axis=0).round(1).tolist()
        json.dump({"terts_hz": [round(t) for t in TERTS], "db": gem, "bronnen": [u["bestand"] for u in uit],
                   "metingen": uit}, open(p, "w", encoding="utf-8"), indent=1)
        print("profiel ->", p)
