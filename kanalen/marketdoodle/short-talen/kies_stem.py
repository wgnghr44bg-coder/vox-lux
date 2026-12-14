"""Kiest per zin uit voice/kand/z<i>_<p>.wav de variant die Whisper goed hoort en het meeste toonbereik heeft (stemwachter-eisen). Gekopieerd van short-respawn (9 dec).
  <whisper-venv>/python kies_stem.py [zin-nrs]"""
import re, glob, shutil, sys, numpy as np, soundfile as sf, librosa
from pathlib import Path
from faster_whisper import WhisperModel
H = Path(__file__).parent; m = WhisperModel("small.en", device="cpu", compute_type="int8")
DOEL = {1: "he won't understand i'll shave it all off", 3: "give him the fish from last tuesday", 5: "look his shirt is inside out",
        7: "a tourist i'll take the long way", 10: "then cook it yourself"}
MAXLEN = {1: 4.0, 3: 3.4, 5: 3.0, 7: 3.4, 10: 2.4}
def norm(s): return re.sub(r"[^a-z0-9 ]", "", s.lower().replace("-", " ").replace("'", "").replace("3", "three").replace("5", "five")).split()
for i, doel in DOEL.items():
    if len(sys.argv) > 1 and str(i) not in sys.argv[1:]: continue
    best = None
    for f in sorted(glob.glob(str(H / f"voice/kand/z{i}_*.wav"))):
        a, sr = sf.read(f, dtype="float32"); a16 = librosa.resample(a, orig_sr=sr, target_sr=16000)
        segs = list(m.transcribe(a16, beam_size=5, word_timestamps=True)[0]); g = " ".join(s.text for s in segs); mis = [w for w in norm(doel) if w not in norm(g)]
        ws = [w for s in segs for w in s.words]; zt = []; cur = []
        for w in ws:
            cur.append(w)
            if w.word.strip()[-1:] in '.!?': zt.append(cur); cur = []
        if cur: zt.append(cur)
        tempo = max((len(z_) / max(0.2, (z_[-1].end - z_[0].start)) * 60 for z_ in zt if len(z_) >= 3), default=0)
        f0, _, _ = librosa.pyin(a16, fmin=70, fmax=600, sr=16000); f0 = f0[~np.isnan(f0)]
        b = float(np.percentile(f0, 95) - np.percentile(f0, 5)) if len(f0) >= 5 else 0; gem = float(np.median(f0)) if len(f0) >= 5 else 0
        ok = tempo <= 212 and not mis and gem <= 300 and len(a) / sr < MAXLEN.get(i, 2.8) and (b >= (110 if len(norm(doel)) >= 3 else 40))
        print(i, Path(f).name, f"'{g.strip()}'", f"bereik {b:.0f} gem {gem:.0f} {len(a)/sr:.2f}s tempo {tempo:.0f}", "OK" if ok else "")
        if ok and (best is None or b > best[0]): best = (b, f)
    if best: shutil.copy(best[1], H / f"voice/z{i}.wav"); print("GEKOZEN", i, Path(best[1]).name)
    else: print("GEEN GOEDE VARIANT", i)
