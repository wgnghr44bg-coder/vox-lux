import torch, torchaudio, sys
from chatterbox.tts import ChatterboxTTS
m = ChatterboxTTS.from_pretrained(device="cuda" if torch.cuda.is_available() else "cpu")
zinnen = ["Costco has sold this hot dog and a soda for one dollar fifty since nineteen eighty-five.",
          "With inflation, it should cost about four dollars forty today.",
          "So one day, a Costco boss went to the founder, Jim Sinegal."]
for v, ex in (("am_puck", 0.75), ("am_fenrir", 0.8)):
    torch.manual_seed(7); stukken = []
    for z in zinnen:
        w = m.generate(z, audio_prompt_path=f"ref_{v}.wav", exaggeration=ex, cfg_weight=0.4)
        stukken += [w, torch.zeros(1, int(m.sr * .25))]
    torchaudio.save(f"chatterbox_{v}.wav", torch.cat(stukken, 1), m.sr); print(v)
