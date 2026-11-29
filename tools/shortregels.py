"""Shortregels (eigenaar 27 nov 2026: "zorg dat je je eraan houdt, elke nieuwe video, zet dat vast").
De drie regels uit de Studio-analyse (Shorts bleven steken op ± 1.200 views: 40-48% swipete weg in seconde 0-6, afhaken rond 30 s):
  1. HAAK     (Ask Studio 28 nov avond: GTA met koude opening 64,8% bleef kijken, superkrachten die de titel voorlas 56%)
              de eerste zin leest NIET de titel voor ("What if ...?") maar valt midden in de actie
              ("You bump a police car and a glowing star appears over your head."); de titel staat al op het scherm;
              in het allereerste beeld (t = 0,3 s) staat al iets bijzonders: minstens één voorwerp/grafiek naast de
              achtergrond en de poppetjes (game-HUD, haai, pijl, -90% ...). Een leeg beeld met alleen een poppetje = FOUT.
  2. LENGTE   32-42 seconden (Ask Studio 28 nov avond: beste shorts 36-43 s, met een nieuwe wending rond seconde 15).
  3. LOOP     de laatste zin moet terugwijzen naar het begin: hij noemt het onderwerp van de vraag opnieuw (een
              kernwoord uit de eerste zin) of eindigt met een vervolg-haak ("never ends", "way worse", "day thirty" ...).
  4. VRAAG    (28 nov, Studio: bijna geen reacties) in de laatste 3 s staat een keuze-/debatvraag in beeld (tekst met "?",
              of liever een stelling: "... IS THE WORST PART. PROVE ME WRONG" - tweede Studio-analyse: neutrale vraag = 0 reacties),
              bv. "WHICH POWER WOULD YOU PICK? 👇". Geef de schermteksten van het eind mee als teksten_eind.
  5. KERN     (Ask Studio 28 nov nacht: Cyborg bracht de hoofdvraag pas op 15 s -> 53,8%; NVIDIA meteen -> 88%)
              geef titel= mee: de eerste zin moet een kernwoord uit de titel bevatten, zodat het onderwerp in 3 s duidelijk is.
Gebruik in een Short-renderer (na het tekenen van frame(0.3)):
    from shortregels import controleer
    fouten = controleer(Z, EIND, voorwerpen_bij_start=[naam for naam, box in WACHT.dit_frame], teksten_eind=[...])
    print("SHORTREGELS:", fouten or "alles goed")
"""
import re
MAX_VRAAG, MIN_S, MAX_S = 3.2, 32.0, 42.0
STOP = {"what", "if", "you", "your", "the", "a", "an", "was", "were", "is", "are", "that", "can", "could", "and", "there's", "over", "of",
        "to", "in", "on", "it", "every", "single", "day", "never", "ended", "built", "real", "life"}
VERVOLG = ("never ends", "way worse", "day thirty", "and it never", "that's why", "only day one", "again")

def controleer(Z, eind, voorwerpen_bij_start=(), woorden=None, teksten_eind=None, titel=None):
    """woorden = [[zin, woord, t0, t1], ...] (scriptwoorden met tijden) -> precieze tijd van het vraagteken."""
    fout = []
    z0 = Z[0][2]
    if z0.lower().startswith("what if"):
        fout.append(f'HAAK: eerste zin leest de titel voor ("{z0[:50]}"); begin midden in de actie (Ask Studio 28 nov)')
    if len(z0.split()) > 22: fout.append(f"HAAK: eerste zin te lang ({len(z0.split())} woorden; max 22, de grap moet in 3 s staan)")
    if not [v for v in voorwerpen_bij_start if v]: fout.append("HAAK: in het eerste beeld staat niets bijzonders (alleen achtergrond/poppetjes)")
    if not (MIN_S <= eind <= MAX_S): fout.append(f"LENGTE: {eind:.1f} s (moet {MIN_S:.0f}-{MAX_S:.0f} s)")
    laatste = Z[-1][2].lower(); kern = {w for w in re.findall(r"[a-z0-9']+", z0.lower()) if w not in STOP and len(w) > 2}
    if not (kern & set(re.findall(r"[a-z0-9']+", laatste)) or any(v in laatste for v in VERVOLG)):
        fout.append(f'LOOP: laatste zin wijst niet terug naar het begin ("{Z[-1][2][:60]}")')
    DEBAT = ("PROVE ME WRONG", "CHANGE MY MIND", "FIGHT ME")      # 28 nov (Studio): een stelling lokt meer reacties uit dan een neutrale vraag
    if not any("?" in (t or "") or any(d_ in (t or "").upper() for d_ in DEBAT) for t in (teksten_eind or [])):
        fout.append("VRAAG: aan het eind staat geen keuzevraag/stelling in beeld (bv. ... IS THE WORST. PROVE ME WRONG)")
    if titel and "#" in titel:   # eigenaar 29 nov: "Shorts titel hoeft niet #shorts te staan"; hashtags alleen in de beschrijving
        fout.append(f'TITEL: geen # in de titel (ook niet #Shorts): "{titel[:60]}"')
    if titel:
        tk ={w for w in re.findall(r"[a-z0-9']+", titel.lower()) if w not in STOP and len(w) > 2}
        stam = lambda w: w[:5]
        if tk and not ({stam(w) for w in tk} & {stam(w) for w in re.findall(r"[a-z0-9']+", z0.lower())}):
            fout.append(f'KERN: eerste zin noemt het onderwerp niet (geen woord uit "{titel[:50]}"); maak de kern in 3 s duidelijk')
    return fout
