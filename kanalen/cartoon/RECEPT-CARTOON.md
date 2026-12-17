# RECEPT nieuwe stijl History Was Rough + Money Is Sneaky (eigenaar 17 dec 2026) — GAAT VOOR ALLE OUDERE RECEPTEN

Goedgekeurd door de eigenaar op 17 dec 2026 na proeven (kerst 1647 / cadeaubonnen): "simpel zoals de persoon in blauw, 1 persoon",
"in deze style maken", snelle diashow zoals Ink Explainer, en voor History "de afbeeldingen gaan te snel" -> ± 2,6 s per beeld.
Eerste shorts: History Php8gQQsTF0, Money wg78D4hgbrs. Voorbeeldmappen: `kanalen/historywasrough/proef-kerst3`, `kanalen/blackswanvault/proef-cadeau3`.
De oude stokpop-motor (RECEPT-STOKPOP.md, tools/stokpop/anim, maak.py, "originele stokpoppetjes") wordt NIET meer gebruikt.
Hype, VOORAF toppers, kijkerstest, feiten checken, ritme/tijden, upload- en kanaalcontroles, videoregister en log blijven zoals in de SKILL.

## Stijl
`kanalen/cartoon/STIJL.md`: simpele handgetekende 2D-cartoon, rond wit hoofd, dunne lijnarmen, volwassen lijf, **1 persoon per beeld**,
personages/kleding in `kanalen/cartoon/personages.json` (held = blauw t-shirt; held-1647, held-tudor, ... ; nieuw = regel erbij).

## Short (staand 1080x1920, 30-45 s)
1. **Map**: kopieer de voorbeeldmap (stem.py, short.json) naar een nieuwe map; nieuwe `script.txt` (± 11-13 korte zinnen, jij-vorm,
   makkelijk Engels, hook in zin 1, vraag aan het eind), `bronnen.txt`, `weergave.txt` (getallen; LANGSTE vorm eerst, bv.
   "fifty dollars => $50" vóór "fifty dollar => $50", anders "$50s").
2. **Stem**: History `eigen-stem-history` speed 1.0, Money `money-c` speed 1.1, pauzes 0.2 s (stem.py uit de voorbeeldmap,
   met `C:/Users/rane/omnivoice-venv/Scripts/python.exe`). Daarna `whisper-venv ... tools/stokpop/woorden.py <map>` = **STEM: GOED**
   (fout = die zin opnieuw: `stem.py --opnieuw N --seed 5`).
3. **Plan**: `<map>/plan.txt` (`naam|zin|woord|personage|shot|emotie|scène` of `naam|zin|woord|KAART|REGEL;REGEL`), dan
   `python tools/comfy/diashow_plan.py <map> --staand`. Tempo: **History ± 2,6 s per beeld** (± 1 beeld per zin, 13 bij 34 s),
   **Money ± 2 s per beeld** (± 19 bij 38 s). Witte kaarten voor getallen/jaartallen (3-5 per Money-short, 1-2 bij History).
   Wissel altijd op het woord waar het beeld over gaat. Elke emotie zichtbaar in het gezicht.
   Houdingen: beschrijf wat ELKE arm doet ("his right hand ..., his left arm hangs down"); vermijd een hand naast het gezicht
   (geeft vaak een derde arm); liever beide handen samen (iets vasthouden, in de zakken).
4. **Beelden**: `python tools/comfy/cartoon.py <map> --staand` (± 30 s per beeld; bij "TIJD OP" opnieuw starten).
5. **BEELDKEUR (verplicht, eigenaar: "3 benen ... zorg dat daar een controle voor is")**: `python tools/stokpop/beeldkeur.py vel <map>/afbeeldingen`,
   elk vel ZELF bekijken (Read, groot), per poppetje: precies 2 armen + 2 benen, geen extra lijnen, rond wit hoofd zonder haar/neus,
   geen echt gezicht, geen nep-letters, geen figuur in een leeg beeld, klopt met de zin. Twijfel = fout.
   `beeldkeur.py ok <map>/afbeeldingen <namen>` / `fout <map>/afbeeldingen <naam> "<reden>"`, foute opnieuw (plan aanpassen,
   png weg, cartoon.py met andere --seed), tot `beeldkeur.py poort` = **POORT OPEN**. Het lokale beeldmodel ziet extra ledematen NIET.
6. **Video**: short.json met titel (2 regels), `titel_y` 1300, muziek + `muziek_db` -17, `zoom` 0 (stil beeld, harde wissel).
   `python tools/stilbeeld_short.py <map>` (stopt zelf als de beeldkeur niet open is), dan `python tools/eind_volume.py video/proef.mp4 video/short.mp4`
   (-14 ±1 LUFS, piek <= -0,8 dB). Strook maken (`ffmpeg -vf "fps=1/2.6,scale=180:-1,tile=7x2"`) en bekijken: titel, ondertitels
   (geen "$50s"), juiste beeld bij juiste zin.
7. **Upload**: zoals in de SKILL (privé + publishAt, kanaal-id via API, korte beschrijving 1-2 zinnen + 3-5 hashtags, geen bronnen,
   geen thumbnail bij shorts). Controleer `status.containsSyntheticMedia`; is het leeg: zet het met videos.update (status met
   privacyStatus + publishAt + containsSyntheticMedia true). Videoregister + AUTOMAAT-LOG.

## Lange video (16:9) — eigenaar 17 dec 2026: "lange video mag je voor beide kanalen gewoon maken zonder ondertiteling en zorgen dat alles goed en vloeiend loopt"
Gaat volgens de planning automatisch online (geen voorvertoning aan de eigenaar), maar alleen als ALLE controles goed zijn.
1. Script, stem, woorden.py (STEM: GOED), plan.txt zoals bij de short, maar `diashow_plan.py <map>` ZONDER --staand en
   `cartoon.py <map>` ZONDER --staand (16:9). Tempo ± 3-4 s per beeld, wissel op het woord, af en toe een witte kaart (getal/jaartal).
   Veel beelden (± 300-500): start cartoon.py als LOS proces (`Start-Process ... --max-tijd 999999`, log naar een bestand) en
   keur per vel zodra er beelden klaar zijn; GPU-lock zoals in de SKILL.
2. BEELDKEUR precies als bij de short (elk vel groot bekijken), tot POORT OPEN.
3. short.json: `"breed": true`, `"ondertitels": false`, GEEN "titel" (geen tekst in beeld), `"zoom": 0`, muziek + muziek_db -17
   (het hele muziekstuk wordt gebruikt). `python tools/stilbeeld_short.py <map>` kiest dan zelf de snelle route
   (ffmpeg concat, stil beeld, harde wissels: 30 min in een paar minuten), daarna eind_volume.py (-14 LUFS).
4. VLOEIEND-controle: ffprobe duur video == duur audio (± 0,1 s); scènewissels (`select='gt(scene,0.2)'`) vallen op de geplande
   tijden; strook per hoofdstuk bekijken (juiste beeld bij juiste zin, geen zwart beeld, geen dubbel beeld achter elkaar).
5. Upload volgens de SKILL (privé + publishAt), thumbnail (held met grote emotie + 2-4 woorden, eigen cartoon 16:9 via cartoon.py
   + tekst), hoofdstukken in de beschrijving, kanaal-id + AI-label via API. Daarna KOPPELEN: `python tools/short_links.py history|swan --doe`
   en in Studio de lange video als gerelateerde video bij de shorts van hetzelfde thema.
