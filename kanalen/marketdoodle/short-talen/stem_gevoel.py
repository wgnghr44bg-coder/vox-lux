"""14 dec (talen-short, gekopieerd van short-schermtijd): uitroepen die vlak klonken (stemwachter) + 'Gross.' opnieuw met Chatterbox (lokaal, gratis),
met de eigen OmniVoice-stem van het personage als voorbeeld -> voice/kand/z<i>_<p>.wav; kies_stem.py kiest met Whisper + toonbereik.
  <chatterbox-venv>/python stem_gevoel.py [zin-nrs]"""
import os, sys, numpy as np, soundfile as sf, librosa, torch
from pathlib import Path
from chatterbox.tts import ChatterboxTTS
H = Path(__file__).parent; V = Path(r"C:/Users/rane/Documents/vox-lux-routine/audio_engine/voices")
SR_UIT = sf.info(H / "stem.wav").samplerate
REGELS = {1: ("whatif-baas", "He won't understand. I'll shave it all off!", 1.0), 3: ("whatif-mascotte", "Give him the fish from last Tuesday!", 1.0),
          5: ("whatif-zuster", "Look! His shirt is inside out!", 1.0), 7: ("whatif-buur", "A tourist. I'll take the long way.", 0.8),
          10: ("whatif-papa", "Then cook it yourself!", 1.0)}
if len(sys.argv) > 1: REGELS = {int(k): REGELS[int(k)] for k in sys.argv[1:]}
m = ChatterboxTTS.from_pretrained(device="cuda")
def bereik(a, sr):
    a16 = librosa.resample(a, orig_sr=sr, target_sr=16000); f0, _, _ = librosa.pyin(a16, fmin=70, fmax=600, sr=16000); f0 = f0[~np.isnan(f0)]
    return (float(np.percentile(f0, 95) - np.percentile(f0, 5)), float(np.median(f0))) if len(f0) >= 5 else (0.0, 0.0)
(H / "voice/kand").mkdir(parents=True, exist_ok=True)
for i, (stem, zin, ex) in REGELS.items():
    for p in range(8):
        torch.manual_seed(1000 * i + p)
        w = m.generate(zin, audio_prompt_path=str(V / stem / "ref.wav"), exaggeration=ex + 0.07 * (p % 4), cfg_weight=0.35).squeeze(0).cpu().numpy()
        a, _ = librosa.effects.trim(w, top_db=35); b, gem = bereik(a, m.sr)
        print(i, p, f"bereik {b:.0f} Hz, gem {gem:.0f} Hz, {len(a)/m.sr:.2f} s", flush=True)
        sf.write(H / f"voice/kand/z{i}_{p}.wav", librosa.resample(a, orig_sr=m.sr, target_sr=SR_UIT), SR_UIT)
