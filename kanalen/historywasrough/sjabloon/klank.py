"""Muziek + effecten voor de ridder-proef (alles zelf gesynthetiseerd, gratis). Tijden komen uit voice-times.tsv."""
import numpy as np, wave, subprocess
SR = 44100
RIJ = [l.split("\t") for l in open("voice-times.tsv", encoding="utf-8").read().splitlines()[1:] if l.strip()]
Z = [(float(r[1]), float(r[2])) for r in RIJ]
CUE = {}
for r in RIJ:
    if r[3]: CUE[r[3]] = float(r[1])
CUE["s01"] = 0.0
DUR = Z[-1][1] + 2.2
N = int(SR * DUR); rng = np.random.default_rng(7)
def T(n): return np.arange(n) / SR
mus = np.zeros(N); sfx = np.zeros(N)
def put(buf, t0, x, g=1.0):
    i = max(0, int(t0 * SR)); j = min(N, i + len(x)); buf[i:j] += g * x[: j - i]
def lp(x, a):
    y = np.zeros_like(x); v = 0.0
    for i in range(len(x)): v += a * (x[i] - v); y[i] = v
    return y
def galm(x, tijd=0.6, mix=0.25):
    ir = rng.standard_normal(int(tijd * SR)) * np.exp(-T(int(tijd * SR)) * 6 / tijd)
    return x + mix * np.convolve(x, ir)[: len(x)] / 30
def bp_noise(n, f, q=8):
    # ruis door een resonantiefilter rond f
    x = rng.standard_normal(n); y = np.zeros(n); y1 = y2 = 0.0
    w = 2 * np.pi * f / SR; r = 1 - w / q; c1, c2 = 2 * r * np.cos(w), -r * r
    for i in range(n):
        v = x[i] + c1 * y1 + c2 * y2; y[i] = v; y2, y1 = y1, v
    return y / (np.abs(y).max() + 1e-9)

# ---------- effecten
def deur_trap():
    n = int(0.9 * SR); t = T(n)
    dreun = np.sin(2 * np.pi * (55 + 120 * np.exp(-t * 25)) * t) * np.exp(-t * 9)
    hout = sum(np.sin(2 * np.pi * f * t) * np.exp(-t * d) for f, d in ((190, 22), (310, 30), (470, 38), (720, 50)))
    tik = rng.standard_normal(n) * np.exp(-t * 80)
    rammel = bp_noise(n, 900, 4) * np.exp(-((t - 0.12) ** 2) / 0.004) * 0.3
    return galm(1.0 * dreun + 0.5 * hout + 0.6 * tik + rammel, 0.5, 0.4)
def pop():
    n = int(0.12 * SR); t = T(n)
    return np.sin(2 * np.pi * (500 + 900 * t / 0.12) * t) * np.exp(-t * 35) * 0.5
def krak():
    n = int(0.45 * SR); out = np.zeros(n)
    for k in range(9):
        i = int(rng.uniform(0, 0.3) * SR); m = int(0.03 * SR)
        out[i:i + m] += bp_noise(m, rng.uniform(1500, 4000), 3) * np.exp(-T(m) * 120) * rng.uniform(0.5, 1)
    i = int(0.05 * SR); m = int(0.05 * SR); out[i:i + m] += bp_noise(m, 2200, 2) * np.exp(-T(m) * 70) * 1.5
    return out
def trom(f=60, a=1.0):
    n = int(0.8 * SR); t = T(n)
    return galm(a * (np.sin(2 * np.pi * (f + 60 * np.exp(-t * 20)) * t) * np.exp(-t * 6) + 0.25 * rng.standard_normal(n) * np.exp(-t * 40)), 0.8, 0.5)
def hoorn(f=233, d=1.1):
    n = int(d * SR); t = T(n); vib = 1 + 0.006 * np.sin(2 * np.pi * 5.5 * t)
    ph = 2 * np.pi * np.cumsum(f * vib) / SR
    x = sum(np.sin(k * ph) / k ** 0.9 for k in range(1, 12))
    env = np.minimum(1, t / 0.06) * np.minimum(1, (d - t) / 0.25)
    return galm(lp(x * env, 0.25) * 0.5, 1.0, 0.6)
def pijl():
    n = int(0.55 * SR); t = T(n)
    z = bp_noise(n, 1200, 3); f_env = np.exp(-((t - 0.22) ** 2) / 0.008)
    zoef = z * f_env * 0.6
    fluit = np.sin(2 * np.pi * np.cumsum(1800 - 900 * t / 0.55) / SR) * f_env * 0.12
    k = int(0.4 * SR); thunk = np.zeros(n); m = n - k
    thunk[k:] = (np.sin(2 * np.pi * 140 * T(m)) * np.exp(-T(m) * 30) + 0.5 * bp_noise(m, 600, 4) * np.exp(-T(m) * 50)) * 0.7
    return zoef + fluit + thunk
def munt(f=2400):
    n = int(0.6 * SR); t = T(n)
    return sum(np.sin(2 * np.pi * f * r * t) * np.exp(-t * d) / (1 + i) for i, (r, d) in enumerate(((1, 9), (2.76, 14), (5.4, 20), (8.9, 28)))) * 0.35
def rinkel(dur=1.2):
    out = np.zeros(int(dur * SR) + SR)
    for k in range(int(dur * 22)):
        i = int(rng.uniform(0, dur) * SR); x = munt(rng.uniform(2600, 4200)) * rng.uniform(0.2, 0.6)
        out[i:i + len(x)] += x
    return out
def treurtrombone():
    # "wah wah wah waaah" (komisch, zelf gesynthetiseerd)
    noten = [(311, 0.4), (294, 0.4), (277, 0.4), (262, 1.3)]
    out = []
    for f, d in noten:
        n = int(d * SR); t = T(n)
        wob = 1 + (0.02 * np.sin(2 * np.pi * 6 * t) if d > 1 else 0)
        ph = 2 * np.pi * np.cumsum(f * wob * (1 - 0.03 * t / d)) / SR
        x = sum(np.sin(k * ph) / k for k in range(1, 9))
        wah = 0.5 + 0.5 * np.sin(np.pi * np.minimum(1, t / 0.3))
        env = np.minimum(1, t / 0.04) * np.minimum(1, (d - t) / 0.1)
        out.append(lp(x * env * wah, 0.18))
    return galm(np.concatenate(out) * 0.6, 0.8, 0.4)
def stoot():
    # dramatische orkestklap: lage koperakkoord + pauk
    n = int(1.6 * SR); t = T(n); x = np.zeros(n)
    for f in (73.4, 110, 146.8, 174.6, 220):
        ph = 2 * np.pi * f * t; x += sum(np.sin(k * ph) / k for k in range(1, 8)) / 5
    x = lp(x * np.minimum(1, t / 0.02) * np.exp(-t * 2.2), 0.3)
    p_ = np.zeros(n); tr = trom(45, 1.2); p_[:len(tr)] = tr[:n]
    return galm(x + p_ * 0.8, 1.2, 0.6)
def ding():
    n = int(1.5 * SR); t = T(n)
    return (np.sin(2 * np.pi * 1320 * t) + 0.4 * np.sin(2 * np.pi * 2640 * t)) * np.exp(-t * 3) * 0.3

zs = lambda i: Z[i - 1][0]; zd = lambda i: Z[i - 1][1] - Z[i - 1][0]
put(sfx, zs(1) + 0.34 * zd(1), deur_trap(), 1.0)
put(sfx, CUE["s02"] + 0.05, pop(), 0.8)
put(sfx, CUE["s03"] + 0.05, pop(), 0.8)
put(sfx, zs(5) + 0.62 * zd(5), krak(), 1.0)
put(sfx, zs(7), trom(55, 1.0), 1.0); put(sfx, zs(7) + 0.05, hoorn(233, 1.2), 0.55)
put(sfx, CUE["s07"] + 0.3, pop(), 0.8)
for i in range(5): put(sfx, CUE["s08"] + 0.4 + i * 0.12, pijl(), 0.55)
put(sfx, CUE["s10"] + 0.05, pop(), 0.8)
for i in range(9): put(sfx, CUE["s10"] + 0.2 + i * 0.12, munt(2300 + 350 * (i % 3)), 0.7)
put(sfx, CUE["s12"] + 0.1, rinkel(1.2), 0.5)
put(sfx, zs(17) + 0.2, treurtrombone(), 0.6)
put(sfx, CUE["s14"], stoot(), 0.9)
put(sfx, CUE["s15"] + 0.3, ding(), 0.8)

# ---------- muziek: vrolijke luit + trommeltje, 116 bpm, stopt even bij "Where's my horse?"
D = 146.83; sc = [0, 2, 3, 5, 7, 9, 10, 12, 14, 15]
mel = [4,5,4,2, 3,2,1,0, 2,4,6,4, 5,4,2,1, 4,6,7,6, 5,4,3,2, 1,2,3,1, 0,1,0,0]
def pluk(f, d=0.8, a=0.3):
    t = T(int(d * SR)); env = np.exp(-t * 6) * np.minimum(1, t * 400)
    return a * env * (np.sin(2 * np.pi * f * t) + 0.5 * np.sin(4 * np.pi * f * t) + 0.25 * np.sin(6 * np.pi * f * t) + 0.1 * np.sin(8 * np.pi * f * t))
def tik(a=0.12):
    t = T(int(0.12 * SR)); return a * bp_noise(len(t), 5000, 2) * np.exp(-t * 45)
def bonk(a=0.25):
    t = T(int(0.3 * SR)); return a * np.sin(2 * np.pi * (90 + 40 * np.exp(-t * 30)) * t) * np.exp(-t * 14)
beat = 60 / 116; k = 0; t0 = 0.0
while t0 < DUR - 1:
    st = sc[mel[k % len(mel)]]
    put(mus, t0, pluk(D * 2 ** (st / 12) * 2, 0.7, 0.2))
    if k % 2 == 0: put(mus, t0, pluk(D * 2 ** (sc[[0, 4, 3, 4][(k // 8) % 4]] / 12), 1.2, 0.17))
    put(mus, t0, bonk() if k % 4 == 0 else tik())
    t0 += beat / 2; k += 1
tt = T(N)
stil = 1 - 0.85 * ((tt > CUE["s14"] - 0.1) & (tt < CUE["s15"] + 0.4))
mus = mus * np.convolve(stil, np.ones(2000) / 2000, "same")
mus *= np.minimum(1, tt / 1.0) * np.minimum(1, (DUR - tt) / 2.0)
def schrijf(naam, x):
    x = np.clip(x / max(1e-9, np.abs(x).max()) * 0.9, -1, 1)
    w = wave.open(naam, "wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((x * 32767).astype(np.int16).tobytes()); w.close()
schrijf("muziek.wav", mus); schrijf("sfx.wav", sfx)
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", "voice.mp3", "-i", "muziek.wav", "-i", "sfx.wav", "-filter_complex",
  "[0]apad,asplit[v][vk];[1]volume=0.22[m0];[m0][vk]sidechaincompress=threshold=0.03:ratio=4:attack=20:release=300[m];"
  "[2]volume=0.6[s];[v][m][s]amix=inputs=3:normalize=0:duration=longest,atrim=0:%.2f,loudnorm=I=-14:TP=-1.5:LRA=11" % DUR,
  "-ar", "48000", "-c:a", "aac", "-b:a", "160k", "mix.m4a"], check=True)
print("klaar mix", round(DUR, 2))
