"""7 dec: zin <NR> (verteller) opnieuw; standaard de slotzin. Gebruik: stem_slot.py [0]
7 dec: slotzin (verteller) opnieuw met OmniVoice, andere seeds -> voice/kand/z11_<p>.wav (kies_stem.py kiest)."""
import sys
from pathlib import Path
ROOT = Path(r"C:/Users/rane/Documents/vox-lux-routine")
sys.path.insert(0, str(ROOT / "tools")); sys.path.insert(0, str(ROOT / "audio_engine"))
import soundfile as sf, b1
from voice import omnivoice_engine as ov
from voice.batch_generator import edge_fade, trim
from voice.voice_config import VoiceConfig
H = Path(__file__).parent; inst = b1.standaard(); SR = ov.SR
NR = int(sys.argv[1]) if len(sys.argv) > 1 else 11
zinnen = {11: ["Quick, spend the new billion: volcano or submarine?", "Or you lose it all!"], 8: ["At eleven p.m., a rocket.", "Only three dollars left."], 0: ["At midnight, you get a billion dollars.", "One cent left by next midnight, and you lose everything you bought."]}[NR]
SPD = {8: 0.9}.get(NR, 1.05)
cfg = VoiceConfig(voice="eigen-stem-swan", speed=SPD, seed=23, num_step=inst["model"]["num_step"], guidance_scale=inst["model"]["guidance_scale"], denoise=inst["model"]["denoise"])
import numpy as np
(H / "voice/kand").mkdir(parents=True, exist_ok=True)
for p in range(8):
    st = [edge_fade(trim(ov.speak([z], cfg, seed=7000 + 100 * NR + 10 * p + q)[0], SR), SR) for q, z in enumerate(zinnen)]
    c = np.concatenate([st[0], np.zeros(int(0.32 * SR), np.float32), st[1]])
    sf.write(H / f"voice/kand/z{NR}_{p}.wav", c, SR); print(p, round(len(c) / SR, 2), round(sum(len(z.split()) for z in zinnen) / (len(c) / SR / 60)), "w/min", flush=True)
