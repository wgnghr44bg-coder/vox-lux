import soundfile as sf, numpy as np
from kokoro import KPipeline
p = KPipeline(lang_code="a")
T = "Costco has sold this hot dog and a soda for one dollar fifty since nineteen eighty-five. With inflation, it should cost about four dollars forty today. So one day, a Costco boss went to the founder, Jim Sinegal."
REF = "You won't believe how this store makes its money. It's not what you think, and honestly, it's kind of genius."
for v in ("am_puck", "am_fenrir", "am_eric"):
    sf.write(f"ref_{v}.wav", np.concatenate([a for _, _, a in p(REF, voice=v, speed=1.05)]), 24000)
    sf.write(f"kokoro_{v}.wav", np.concatenate([a for _, _, a in p(T, voice=v, speed=1.08)]), 24000)
    print(v)
