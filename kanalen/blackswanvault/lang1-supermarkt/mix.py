"""Zelfgemaakte muziek (rechtenvrij) onder de stem van de lange video -> audio/muziek.wav + audio/mix.wav.
Stijl Money Is Sneaky (eigenaar 14 dec): mineur, laag, sluipende pizzicato. Per hoofdstuk (cue-voorvoegsel k01/h1/h2/...)
een ander akkoordpatroon en tempo, zodat de muziek wisselt bij elk nieuw deel. Bij de grote onthulling (cue h7-onthulling)
valt de pluk 6 s stil (alleen de lage pad), daarna komt hij terug. Muziek ±16 dB onder de stem; eind -14 LUFS, piek <= -1 dB."""
import subprocess
from pathlib import Path
import numpy as np, soundfile as sf
H = Path(__file__).parent; SR = 44100
RIJ = [r.split("\t") for r in (H / "voice-times.tsv").read_text(encoding="utf-8").splitlines()[1:] if r.strip()]
dur = float(RIJ[-1][2]) + 2.5; n = int(dur * SR); t = np.arange(n) / SR
# hoofdstukgrenzen uit de cues
grens, naam, _h = [], [], None
for r in RIJ:
    c = r[3]
    if c:
        h = c.split("-")[0]
        if h[0] == "k": h = "k"
        if h != _h: grens.append(float(r[1]) - 0.6 if grens else 0.0); naam.append(h); _h = h
grens.append(dur)
stil = [float(r[1]) for r in RIJ if r[3] == "h7-onthulling"]
# akkoorden (Hz, grondtoon-terts-kwint) in d-mineur-familie; per hoofdstuk een eigen volgorde en tempo
Dm, Bb, Gm, A, F, C, Em = (146.8, 174.6, 220.0), (116.5, 146.8, 174.6), (98.0, 116.5, 146.8), (110.0, 138.6, 164.8), (87.3, 110.0, 130.8), (130.8, 155.6, 196.0), (82.4, 98.0, 123.5)
PATRONEN = [[Dm, Bb, Gm, A], [Dm, Gm, Bb, A], [Gm, Dm, A, Dm], [Dm, F, Gm, A], [Bb, Gm, Dm, A], [Dm, C, Bb, A], [Em, Gm, Dm, A], [Gm, Bb, F, A]]
TEMPO = [92, 88, 96, 84, 90, 94, 86, 92]
pad = np.zeros(n); pluk = np.zeros(n); rng = np.random.default_rng(7)
for k in range(len(naam)):
    a0, b0 = grens[k], grens[k + 1]
    pat = PATRONEN[k % len(PATRONEN)]; bpm = TEMPO[k % len(TEMPO)]; maat = 4 * 60 / bpm * 2   # 2 maten per akkoord
    for j, s0 in enumerate(np.arange(a0, b0, maat)):
        akk = pat[j % len(pat)]; a, b = int(s0 * SR), min(n, int(min(b0, s0 + maat) * SR)); tt = t[a:b]
        env = np.minimum(1, np.minimum((tt - s0) / .3, (min(b0, s0 + maat) - tt) / .3))
        for f in akk: pad[a:b] += (np.sin(2 * np.pi * f / 2 * tt) * .6 + np.sin(2 * np.pi * f * tt) * .08) * env
        stap = 60 / bpm / 2
        for i, s1 in enumerate(np.arange(s0, min(b0, s0 + maat) - .05, stap)):
            if i % 8 in (3, 7) or any(x - .3 <= s1 < x + 6 for x in stil): continue
            f = akk[[0, 0, 2, -1, 1, 0, 2, -1][i % 8]] * (2 if rng.random() < .12 else 1)
            m = int(s1 * SR); L = min(int(.22 * SR), n - m)
            e = np.exp(-np.arange(L) / SR * 16); x = np.arange(L) / SR
            pluk[m:m + L] += (np.sin(2 * np.pi * f * x) + .3 * np.sin(4 * np.pi * f * x)) * e * (.4 if i % 2 == 0 else .28)
fade = np.minimum(1, np.minimum(t / .6, (dur - t) / 2.0))
muziek = (pad / 3 + pluk) * fade
(H / "audio").mkdir(exist_ok=True)
sf.write(H / "audio" / "muziek.wav", (muziek / np.abs(muziek).max() * .5).astype(np.float32), SR)
subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(H / "voice.wav"), "-i", str(H / "audio" / "muziek.wav"), "-filter_complex",
                "[0:a]aresample=44100,loudnorm=I=-14.5:TP=-2[v];[1:a]loudnorm=I=-30.5[m];[v][m]amix=inputs=2:duration=longest:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=11,aresample=44100[a]",
                "-map", "[a]", str(H / "audio" / "mix.wav")], check=True)
print("mix klaar", round(dur, 1), "s, hoofdstukken:", list(zip(naam, [round(g) for g in grens])))
