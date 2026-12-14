"""Zachte zelfgemaakte muziek (rechtenvrij) onder de stem -> audio/mix.wav. Pad + rustige pluk op 8e noten (100 bpm),
ander akkoord per scène; bij 'I will kill you' valt de pluk even stil (spanning), bij de twist (regel 7) komt hij terug."""
import subprocess
from pathlib import Path
import numpy as np, soundfile as sf
H = Path(__file__).parent; SR = 44100
T = {int(r.split("\t")[0]): (float(r.split("\t")[1]), float(r.split("\t")[2])) for r in (H / "voice-times.tsv").read_text(encoding="utf-8").splitlines()[1:] if r.strip()}
dur = T[max(T)][1] + 1.6; n = int(dur * SR); t = np.arange(n) / SR
grens = [0, T[3][0], T[5][0], T[7][0], T[9][0], T[12][0], dur]
akk = [(220.0, 277.2, 329.6), (196.0, 246.9, 293.7), (174.6, 220.0, 261.6), (220.0, 277.2, 329.6), (246.9, 311.1, 370.0), (196.0, 246.9, 293.7)]
pad = np.zeros(n); pluk = np.zeros(n)
for k in range(len(akk)):
    a, b = int(grens[k] * SR), int(grens[k + 1] * SR); tt = t[a:b]
    for f in akk[k]: pad[a:b] += np.sin(2 * np.pi * f / 2 * tt) * .5 + np.sin(2 * np.pi * f * tt) * .2
    if k == 2: continue                                  # spanning: geen pluk tijdens 'kill you'
    stap = 60 / 100 / 2
    for i, s0 in enumerate(np.arange(grens[k], grens[k + 1] - .05, stap)):
        f = akk[k][[0, 2, 1, 2][i % 4]] * 2; m = int(s0 * SR); L = int(.35 * SR); L = min(L, n - m)
        e = np.exp(-np.arange(L) / SR * 9); pluk[m:m + L] += np.sin(2 * np.pi * f * np.arange(L) / SR) * e * .35
fade = np.minimum(1, np.minimum(t / .4, (dur - t) / 1.2))
muziek = (pad / 3 + pluk) * fade
sf.write(H / "audio" / "muziek.wav", (muziek / np.abs(muziek).max() * .5).astype(np.float32), SR)
subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(H / "voice.wav"), "-i", str(H / "audio" / "muziek.wav"), "-filter_complex",
                "[0:a]aresample=44100,loudnorm=I=-15:TP=-2[v];[1:a]loudnorm=I=-31[m];[v][m]amix=inputs=2:duration=longest:normalize=0[a]",
                "-map", "[a]", str(H / "audio" / "mix.wav")], check=True)
print("mix klaar", round(dur, 1), "s")
