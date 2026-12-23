"""14 dec: alleen enkele regels opnieuw inspreken (zelfde stemmen/instellingen als stem.py) -> voice/z<i>.wav.
  <omnivoice-venv>/python gen_regels.py <i>:<speed-factor> ..."""
import sys, re
from pathlib import Path
ROOT = Path(r"C:/Users/rane/Documents/vox-lux-routine")
sys.path.insert(0, str(ROOT / "tools")); sys.path.insert(0, str(ROOT / "audio_engine"))
import numpy as np, soundfile as sf, b1
from voice import omnivoice_engine as ov
from voice.batch_generator import edge_fade, trim
from voice.voice_config import VoiceConfig
H = Path(__file__).parent; inst = b1.standaard(); SR = ov.SR
src = (H / "stem.py").read_text(encoding="utf-8"); STEM = eval(src[src.index("STEM = {") + 7: src.index("}", src.index("STEM = {")) + 1])
regels = [r.split("|", 2) for r in (H / "script.txt").read_text(encoding="utf-8").splitlines() if r.strip() and not r.startswith("#")]
for arg in sys.argv[1:]:
    k, f = arg.split(":"); k = int(k); f = float(f); sp, sc, z = regels[k]; v, spd = STEM[sp]
    cfg = VoiceConfig(voice=v, speed=spd * f, seed=23, num_step=inst["model"]["num_step"], guidance_scale=inst["model"]["guidance_scale"], denoise=inst["model"]["denoise"])
    zinnen_ = [z] if sp != "N" else [x for x in re.split(r'(?<=[.!?])\s+(?=["A-Z0-9])', z) if x.strip()]
    stukken = [edge_fade(trim(ov.speak([zz], cfg, seed=100 * k + 10 * q + 3)[0], SR), SR) for q, zz in enumerate(zinnen_)]
    c = stukken[0]
    for st in stukken[1:]: c = np.concatenate([c, np.zeros(int((0.28 if sp == "N" else 0.24) * SR), np.float32), st])
    sf.write(H / "voice" / f"z{k}.wav", c, SR); print(k, sp, round(len(c) / SR, 2), f"{len(z.split()) / (len(c) / SR / 60):.0f} w/min", flush=True)
