"""Tekstregels voor ALLE kanalen (eigenaar 29 nov 2026): Market Doodle, BlackswanVault, Sleep Archives en Odd Little Towns.

"Zorg dat de kanaalbeschrijving en de beschrijving van video's en TikToks gewoon lekker kort houden met hashtags erbij.
Alleen in de titel van shorts geen hashtag. Dit geldt ook voor alle drie de kanalen, maar ook de Little Town kanaal."

- Titel: nooit een # (ook niet #Shorts).
- Beschrijving (YouTube, ook TikTok-tekst en kanaalbeschrijving): kort, hooguit MAX_TEKST tekens lopende tekst
  (hoofdstukregels "0:00 ..." en de kop "Chapters" tellen niet mee), plus MIN_TAGS-MAX_TAGS hashtags onderaan.

  from tekstregels import controleer, kort
  fouten = controleer(titel, beschrijving)      # [] = goed
  nieuwe = kort(beschrijving)                   # maakt een te lange beschrijving kort (hoofdstukken blijven)

youtube_upload.py weigert een upload die niet aan deze regels voldoet.
"""
import re

MAX_TEKST, MIN_TAGS, MAX_TAGS = 300, 3, 5
HOOFDSTUK = re.compile(r"^\s*\d{1,2}:\d{2}(:\d{2})?\s")


def _delen(tekst):
    regels = tekst.strip().splitlines()
    tags = re.findall(r"#\w+", " ".join(r for r in regels if r.strip().startswith("#")))
    hoofd = [r for r in regels if HOOFDSTUK.match(r)]
    proza = [r for r in regels if r.strip() and not HOOFDSTUK.match(r) and not r.strip().startswith("#")
             and r.strip().lower() not in ("chapters", "hoofdstukken")]
    return proza, hoofd, tags


def controleer(titel, beschrijving):
    fout = []
    if "#" in (titel or ""):
        fout.append(f'TITEL: geen # in de titel ("{titel[:60]}"); hashtags alleen onderaan de beschrijving')
    proza, _, tags = _delen(beschrijving or "")
    n = sum(len(r.strip()) for r in proza)
    if n > MAX_TEKST:
        fout.append(f"BESCHRIJVING: te lang ({n} tekens tekst, max {MAX_TEKST}); houd hem kort")
    if not MIN_TAGS <= len(tags) <= MAX_TAGS:
        fout.append(f"BESCHRIJVING: {len(tags)} hashtags onderaan, moet {MIN_TAGS}-{MAX_TAGS} zijn")
    return fout


def kort(beschrijving):
    """Korte versie: eerste zinnen tot MAX_TEKST tekens, hoofdstukken blijven, de eerste MAX_TAGS hashtags."""
    proza, hoofd, tags = _delen(beschrijving)
    zinnen = re.split(r"(?<=[.!?])\s+", " ".join(r.strip() for r in proza))
    uit = ""
    for z in zinnen:
        if len(uit) + len(z) + 1 > MAX_TEKST:
            break
        uit = (uit + " " + z).strip()
    if not uit and zinnen:
        uit = zinnen[0][:MAX_TEKST]
    delen = [uit]
    if hoofd:
        delen.append("Chapters\n" + "\n".join(h.strip() for h in hoofd))
    if tags:
        delen.append(" ".join(list(dict.fromkeys(tags))[:MAX_TAGS]))
    return "\n\n".join(delen) + "\n"


if __name__ == "__main__":
    import sys
    from pathlib import Path
    t = Path(sys.argv[1]).read_text(encoding="utf-8")
    titel = sys.argv[2] if len(sys.argv) > 2 else ""
    print(controleer(titel, t) or "alles goed")
    if "--kort" in sys.argv:
        print("-----\n" + kort(t))
