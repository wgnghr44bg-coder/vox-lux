"""7 dec (billion-short); 5 dec (kandidaten naar voice/kand, kies_stem.py kiest met Whisper + toonbereik): uitroepen die vlak klonken (stemwachter) + papa's 'Eight?' (niet hoorbaar) opnieuw met Chatterbox (lokaal, gratis),
met de eigen OmniVoice-stem van het personage als voorbeeld. Kiest per zin de variant met het grootste toonbereik.
  <chatterbox-venv>/python stem_gevoel.py   -> voice/z<i>.wav vervangen (origineel blijft als voice/z<i>-oud.wav)"""
import os, sys, shutil, numpy as np, soundfile as sf, librosa, torch
from pathlib import Path
from chatterbox.tts import ChatterboxTTS
H = Path(__file__).parent; V = Path(r"C:/Users/rane/Documents/vox-lux-routine/audio_engine/voices")
SR_UIT = sf.info(H / "stem.wav").samplerate
REGELS = {1: ("whatif-zoon", "Wait, I'm back in bed?!", 1.0), 3: ("whatif-papa", "Do it again, I missed it!", 1.0),
          5: ("whatif-moeder2", "Did you hug the lion again?!", 1.0), 7: ("whatif-agent", "Not on my table!", 1.05), 10: ("whatif-agent", "You again?!", 1.05)}
if len(sys.argv) > 1: REGELS = {int(k): REGELS[int(k)] for k in sys.argv[1:]}
m = ChatterboxTTS.from_pretrained(device="cuda")
def bereik(a, sr):
    a16 = librosa.resample(a, orig_sr=sr, target_sr=16000); f0, _, _ = librosa.pyin(a16, fmin=70, fmax=600, sr=16000); f0 = f0[~np.isnan(f0)]
    return (float(np.percentile(f0, 95) - np.percentile(f0, 5)), float(np.median(f0))) if len(f0) >= 5 else (0.0, 0.0)
for i, (stem, zin, ex) in REGELS.items():
    best = None
    for p in range(int(os.environ.get("VAN", 0)), int(os.environ.get("VAN", 0)) + 8):
        torch.manual_seed(1000 * i + p)
        w = m.generate(zin, audio_prompt_path=str(V / stem / "ref.wav"), exaggeration=float(os.environ.get(f"EX{i}", ex)) + 0.07 * (p % 4), cfg_weight=0.35).squeeze(0).cpu().numpy()
        a, _ = librosa.effects.trim(w, top_db=35); b, gem = bereik(a, m.sr)
        print(i, p, f"bereik {b:.0f} Hz, gem {gem:.0f} Hz, {len(a)/m.sr:.2f} s", flush=True)
        (H / "voice/kand").mkdir(exist_ok=True); sf.write(H / f"voice/kand/z{i}_{p}.wav", librosa.resample(a, orig_sr=m.sr, target_sr=SR_UIT), SR_UIT)
        continue
        if gem < 300 and len(a) / m.sr < 2.6 and (best is None or b > best[0]): best = (b, a)
    continue
    a = librosa.resample(best[1], orig_sr=m.sr, target_sr=SR_UIT).astype(np.float32)
    k = int(0.01 * SR_UIT); a[:k] *= np.linspace(0, 1, k); a[-k:] *= np.linspace(1, 0, k)
    if not (H / f"voice/z{i}-oud.wav").exists(): shutil.copy(H / f"voice/z{i}.wav", H / f"voice/z{i}-oud.wav")
    sf.write(H / f"voice/z{i}.wav", a, SR_UIT); print("gekozen", i, f"{best[0]:.0f} Hz")

