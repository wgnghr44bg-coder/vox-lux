"""Beeldkeur voor gedetailleerde stokpop-beelden (eigenaar 17 dec 2026: "3 benen zorg dat armen en benen 2 zijn en dat het
duidelijk is. Zorg dat daar een controle voor is").

Geteste lokale beeldmodellen (qwen2.5vl:7b) en lijntellingen zagen een derde been NIET; daarom is dit een harde poort:
elk beeld wordt GROOT bekeken (niet op een klein overzichtsvel) en per beeld vastgelegd. De video (tools/stilbeeld_short.py)
start niet als een beeld niet gekeurd is of na de keuring veranderd is (sha1).

Keurregels per beeld, voor ELK poppetje (ook op de achtergrond):
  1. precies 2 armen en precies 2 benen, duidelijk te tellen (geen extra lijn, geen been dat nergens heen gaat)
  2. rond wit hoofd zonder haar, met cartoongezicht (ogen + mond); nooit een echt mensengezicht
  3. poppetjes niet door elkaar heen (je ziet welk been bij wie hoort); verder klopt het beeld met de zin

  python tools/stokpop/beeldkeur.py vel  <beeldmap>             # grote keurvellen (3 beelden per vel) in <beeldmap>/../keur/
  python tools/stokpop/beeldkeur.py ok   <beeldmap> 01a 02 ...  # na zelf bekijken: goedgekeurd (alle 3 regels)
  python tools/stokpop/beeldkeur.py fout <beeldmap> 10b "3 benen"
  python tools/stokpop/beeldkeur.py poort <beeldmap> [namen]    # exit 0 = POORT OPEN
"""
import hashlib, json, sys
from pathlib import Path


def sha(p):
    return hashlib.sha1(Path(p).read_bytes()).hexdigest()


def laad(m):
    f = m / "beeldkeur.json"
    return json.loads(f.read_text(encoding="utf-8")) if f.exists() else {}


def bewaar(m, d):
    (m / "beeldkeur.json").write_text(json.dumps(d, indent=1, ensure_ascii=False), encoding="utf-8")


def poort(m, namen=None):
    d = laad(m); fout = []
    for p in sorted(m.glob("*.png")):
        n = p.stem
        if namen and n not in namen: continue
        k = d.get(n)
        if not k: fout.append(f"{n}: niet gekeurd")
        elif k["uitslag"] != "ok": fout.append(f"{n}: afgekeurd ({k.get('reden', '')})")
        elif k["sha1"] != sha(p): fout.append(f"{n}: veranderd na keuring")
    if namen:
        fout += [f"{n}: beeld ontbreekt" for n in namen if not (m / f"{n}.png").exists()]
    return fout


if __name__ == "__main__":
    cmd, m = sys.argv[1], Path(sys.argv[2]).resolve()
    if cmd == "vel":
        import cv2, numpy as np
        uit = m.parent / "keur"; uit.mkdir(exist_ok=True)
        fs = sorted(m.glob("*.png"))
        for i in range(0, len(fs), 3):
            ims = []
            for f in fs[i:i + 3]:
                a = cv2.resize(cv2.imread(str(f)), (600, 1067))
                cv2.putText(a, f.stem, (12, 50), 0, 1.6, (0, 0, 255), 4); ims.append(a)
            while len(ims) < 3: ims.append(np.zeros_like(ims[0]))
            v = uit / f"keur-{i // 3 + 1}.jpg"; cv2.imwrite(str(v), np.hstack(ims), [cv2.IMWRITE_JPEG_QUALITY, 92]); print(v)
    elif cmd in ("ok", "fout"):
        d = laad(m)
        namen = sys.argv[3:] if cmd == "ok" else [sys.argv[3]]
        for n in namen:
            d[n] = {"uitslag": cmd, "sha1": sha(m / f"{n}.png"), "reden": sys.argv[4] if cmd == "fout" else
                    "2 armen + 2 benen per poppetje, stokpop-gezichten, klopt"}
        bewaar(m, d); print(cmd.upper(), " ".join(namen))
    elif cmd == "poort":
        f = poort(m, sys.argv[3:] or None)
        print("\n".join(f) if f else "BEELDKEUR: POORT OPEN"); print("BEELDKEUR: POORT DICHT" if f else ""); sys.exit(1 if f else 0)
