"""STEMWACHTER voor alle video's met stemmen (eigenaar 4 dec 2026, kermis-proef: "Sssh word per letter gelezen" en
"yes I won mag wel enthousiaster ... maar moet geen robot zijn" -> "zorg dat er een controlle op blijft").

Stap 1  python tools/stemwachter.py tekst <SCRIPT.md>
        VOOR de stemmen: zoekt woorden die een stem letter voor letter voorleest (Shhh, Pssst, Hmm, Brrr, Zzz, Grrr, Mmm,
        losse medeklinkers, AFKORTINGEN). Gebruik een echt woord: Shhh -> "Shush" / "Quiet", Hmm -> "Hm, let me think".
Stap 2  <whisper-venv>/python tools/stemwachter.py audio <SCRIPT.md> <voice-map>
        NA de stemmen (z<i>.wav per regel "<i> <WIE> | tekst"):
        - Whisper moet de zin horen zoals hij in het script staat (anders: stem opnieuw maken, NIET de ondertitel verbergen).
        - Personage-zinnen met '!' (juichen, roepen, schrikken) moeten levendig klinken: toonhoogte-bereik >= 110 Hz (zinnen van 1-2 woorden, bv. streng 'Leo! Shush!': >= 40 Hz).
          Kokoro is daar vaak te vlak (~70 Hz = robot). Oplossing: Chatterbox met de Kokoro-stem als voorbeeld en
          exaggeration 0.9-1.2 (zie godot/kermis/voice/leo_blij.py), kies de variant die Whisper goed hoort.
          Niet extreem: gemiddelde toonhoogte > 300 Hz = gillen -> andere variant.
-> STEM: GOED (exit 0) of STEM: FOUT + lijst (exit 1).
Beeld-kant (gezicht past bij de stem, beeld loopt niet achter) staat in tools/beeldcontrole.py LIJST punt 9 en 10.
"""
import re, sys, subprocess
from pathlib import Path

LETTERWOORD = re.compile(r"^(sh+|s+h+|ps+t+|hm+|mm+|br+|gr+|z+|shh+|tsk+|pf+t?|ugh+|hmph|ahem|ssh+|psst)$", re.I)


def regels(script):
    uit = []
    for l in Path(script).read_text(encoding="utf-8-sig").splitlines():
        m = re.match(r"^(\d+)\s+(\w+)\s*\|\s*(.+)$", l)
        if m: uit.append((int(m.group(1)), m.group(2), m.group(3).strip()))
    return uit


def tekst(script):
    fout = []
    for i, wie, zin in regels(script):
        for w in re.findall(r"[A-Za-z']+", zin):
            kaal = w.strip("'")
            if LETTERWOORD.match(kaal) or (len(kaal) >= 3 and not re.search(r"[aeiouyAEIOUY]", kaal)):
                fout.append(f"zin {i} ({wie}): '{w}' wordt letter voor letter voorgelezen -> gebruik een echt woord (bv. Shush / Quiet)")
            elif len(kaal) >= 2 and kaal.isupper() and kaal not in ("I", "OK", "TV", "UFO"):
                fout.append(f"zin {i} ({wie}): '{w}' in hoofdletters wordt mogelijk gespeld -> schrijf het gewoon")
    return fout


def lees16(f):
    import numpy as np
    return np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", str(f), "-f", "f32le", "-ac", "1", "-ar", "16000", "-"], capture_output=True).stdout, np.float32)


def norm(s):
    return re.sub(r"[^a-z0-9 ]", "", s.lower().replace("-", " ")).split()


def audio(script, map_):
    import numpy as np
    from faster_whisper import WhisperModel
    fout = []; m = WhisperModel("small.en", device="cpu", compute_type="int8")
    try:
        import librosa
    except ImportError:
        librosa = None
    for i, wie, zin in regels(script):
        f = Path(map_) / f"z{i}.wav"
        if not f.exists(): fout.append(f"zin {i}: {f.name} ontbreekt"); continue
        a = lees16(f)
        gehoord = " ".join(s.text for s in m.transcribe(a, beam_size=5)[0])
        e, g = norm(zin), norm(gehoord)
        mis = [w for w in e if w not in g]
        if len(mis) > max(0, len(e) // 6):
            fout.append(f"zin {i} ({wie}): Whisper hoort '{gehoord.strip()}' i.p.v. '{zin}' (mist: {' '.join(mis)})")
        if wie != "V" and "!" in zin:
            if librosa is None:
                fout.append("librosa ontbreekt: draai de audio-stap met een venv die librosa heeft (chatterbox-venv of whisper-venv + pip install librosa)"); continue
            f0, _, _ = librosa.pyin(a, fmin=70, fmax=600, sr=16000); f0 = f0[~np.isnan(f0)]
            if len(f0) < 5: fout.append(f"zin {i} ({wie}): geen stem gevonden"); continue
            bereik = float(np.percentile(f0, 95) - np.percentile(f0, 5)); gem = float(np.median(f0))
            grens = 110 if len(e) >= 3 else 40   # juichen/roepen (3+ woorden) moet echt leven; kort streng "Leo! Shush!" mag vlakker
            if bereik < grens: fout.append(f"zin {i} ({wie}) '{zin}': klinkt vlak/robot (toonbereik {bereik:.0f} Hz < {grens}) -> Chatterbox met meer gevoel (exaggeration 0.9-1.2)")
            elif gem > 300: fout.append(f"zin {i} ({wie}) '{zin}': te hoog/gillerig (gem {gem:.0f} Hz) -> andere variant kiezen")
            else: print(f"zin {i} ({wie}): levendig genoeg (toonbereik {bereik:.0f} Hz, gem {gem:.0f} Hz)")
    return fout


if __name__ == "__main__":
    stap = sys.argv[1]
    f = tekst(sys.argv[2]) if stap == "tekst" else audio(sys.argv[2], sys.argv[3])
    print("STEM: GOED" if not f else "STEM: FOUT\n" + "\n".join("- " + x for x in f)); sys.exit(1 if f else 0)
