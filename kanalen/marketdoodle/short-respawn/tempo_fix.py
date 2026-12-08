"""8 dec: tempowachter: regels met atempo rustiger/sneller (zoals 6 dec batterij). z11: eerste zin rustiger, tweede iets sneller (geen sprong)."""
import subprocess, numpy as np, soundfile as sf
from pathlib import Path
V = Path(__file__).parent / "voice"; K = V / "kand"
def at(src, dst, f):
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(src), "-af", f"atempo={f}", str(dst)], check=True)
at(K / "z1_6.wav", V / "z1.wav", 0.9); at(K / "z3_7.wav", V / "z3.wav", 0.85)
a, sr = sf.read(str(K / "z11_5.wav"), dtype="float32")
n = int(0.05 * sr); e = np.convolve(a ** 2, np.ones(n) / n, "same"); stil = e < 1e-6
best, k = None, int(0.4 * len(a))
while k < int(0.75 * len(a)):
    if stil[k]:
        j = k
        while j < len(a) and stil[j]: j += 1
        if best is None or j - k > best[1] - best[0]: best = (k, j)
        k = j
    k += 1
s0, s1 = best; print("knip", s0 / sr, s1 / sr)
sf.write(str(K / "tmp_a.wav"), a[:s0], sr); sf.write(str(K / "tmp_b.wav"), a[s1:], sr)
at(K / "tmp_a.wav", K / "tmp_a2.wav", 0.92); at(K / "tmp_b.wav", K / "tmp_b2.wav", 1.1)
A, _ = sf.read(str(K / "tmp_a2.wav"), dtype="float32"); B, _ = sf.read(str(K / "tmp_b2.wav"), dtype="float32")
sf.write(str(V / "z11.wav"), np.concatenate([A, np.zeros(int(0.32 * sr), np.float32), B]), sr); print("klaar")
