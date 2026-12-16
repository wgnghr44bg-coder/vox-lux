"""Zachte zelfgemaakte muziek (rechtenvrij) onder de stem -> audio/mix.wav. Pad + sluipende mineur-pizzicato (92 bpm),
ander akkoord per scène; bij de schurk-regel (melk: regel 5 'Most choose not to') valt de pluk even stil (spanning)."""
import subprocess
from pathlib import Path
import numpy as np, soundfile as sf
H = Path(__file__).parent; SR = 44100
T = {int(r.split("\t")[0]): (float(r.split("\t")[1]), float(r.split("\t")[2])) for r in (H / "voice-times.tsv").read_text(encoding="utf-8").splitlines()[1:] if r.strip()}
dur = T[max(T)][1] + 1.6; n = int(dur * SR); t = np.arange(n) / SR
grens = [0, T[3][0], T[5][0], T[6][0], T[8][0], T[11][0], dur]   # melk: stilte in de pluk bij 'Most choose not to' (regel 5)
# eigenaar 14 dec: "iets te vrolijk" -> mineur, laag, sluipend (Dm - Bb - Gm - Dm - A - Dm)
akk = [(146.8, 174.6, 220.0), (116.5, 146.8, 174.6), (98.0, 116.5, 146.8), (146.8, 174.6, 220.0), (110.0, 138.6, 164.8), (146.8, 174.6, 220.0)]
pad = np.zeros(n); pluk = np.zeros(n)
for k in range(len(akk)):
    a, b = int(grens[k] * SR), int(grens[k + 1] * SR); tt = t[a:b]
    for f in akk[k]: pad[a:b] += np.sin(2 * np.pi * f / 2 * tt) * .6 + np.sin(2 * np.pi * f * tt) * .1
    if k == 2: continue                                  # spanning: geen pluk tijdens 'kill you'
    stap = 60 / 92 / 2                                   # sluipende pizzicato: 'tip-toe' patroon met rusten
    for i, s0 in enumerate(np.arange(grens[k], grens[k + 1] - .05, stap)):
        if i % 8 in (3, 7): continue
        f = akk[k][[0, 0, 2, -1, 1, 0, 2, -1][i % 8]]; m = int(s0 * SR); L = int(.22 * SR); L = min(L, n - m)
        e = np.exp(-np.arange(L) / SR * 16); x = np.arange(L) / SR
        pluk[m:m + L] += (np.sin(2 * np.pi * f * x) + .3 * np.sin(4 * np.pi * f * x)) * e * (.4 if i % 2 == 0 else .28)
fade = np.minimum(1, np.minimum(t / .4, (dur - t) / 1.2))
muziek = (pad / 3 + pluk) * fade
sf.write(H / "audio" / "muziek.wav", (muziek / np.abs(muziek).max() * .5).astype(np.float32), SR)
subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(H / "voice.wav"), "-i", str(H / "audio" / "muziek.wav"), "-filter_complex",
                "[0:a]aresample=44100,loudnorm=I=-14:TP=-1.5[v];[1:a]loudnorm=I=-30[m];[v][m]amix=inputs=2:duration=longest:normalize=0[a]",
                "-map", "[a]", str(H / "audio" / "mix.wav")], check=True)
print("mix klaar", round(dur, 1), "s")
