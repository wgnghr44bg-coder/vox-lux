"""9 dec: tempowachter (max 225 w/min per zin): meet per kandidaat voor zin 1 het tempo van 'You just woke up' (Whisper-woordtijden). <whisper-venv>/python tempo_kand.py"""
import glob, re, sys, soundfile as sf, librosa
from pathlib import Path
from faster_whisper import WhisperModel
H = Path(__file__).parent; m = WhisperModel("small.en", device="cpu", compute_type="int8")
for f in sorted(glob.glob(str(H / "voice/kand/z1_*.wav"))) + sys.argv[1:]:
    a, sr = sf.read(f, dtype="float32"); a16 = librosa.resample(a, orig_sr=sr, target_sr=16000)
    ws = [w for s in m.transcribe(a16, word_timestamps=True)[0] for w in s.words]
    tekst = " ".join(w.word.strip() for w in ws); j = next((k for k, w in enumerate(ws) if re.sub(r"\W", "", w.word.lower()) == "you"), None)
    if j is None: print(Path(f).name, tekst, "geen 'you'"); continue
    d = ws[-1].end - ws[j].start; n = len(ws) - j
    print(Path(f).name, f"'{tekst}'", f"{n / (d / 60):.0f} w/min", f"{len(a)/sr:.2f}s")
