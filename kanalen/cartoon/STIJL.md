# Vaste cartoonstijl History Was Rough + Money Is Sneaky (eigenaar 17 dec 2026: "In deze style maken")

Opdracht van de eigenaar (samengevat): handgetekende 2D-cartoon, duidelijke zwarte licht onregelmatige lijnen, eenvoudige vormen,
platte kleuren met subtiele schaduw, natuurlijke/pastelkleuren, geen 3D/foto/anime/Pixar; educatieve YouTube-stijl.
Hoofdpersonage: rond wit hoofd met dunne contour, minimaal gezicht (ogen, wenkbrauwen, mond), dunne lijnnek en lijnarmen,
witte handjes, volwassen verhoudingen; steeds herkenbaar, alleen kleding en emotie wisselen. **1 persoon per beeld**
("simpel en 1 persoon"). Achtergronden in dezelfde stijl, historisch en modern. 16:9, wisselen tussen wijd / half / close-up,
ruimte voor tekst. Nooit telefoonbalk, promotie, watermerk of andere schermelementen overnemen.

## Systeem
- Voorbeelden: `stijl-ref.png` (tekenstijl + achtergrond, schoon uitgesneden) en `held-ref.png` (het personage).
- Personages/kleding: `personages.json` (held = blauw t-shirt; held-1647, held-tudor, ... ; nieuw = regel erbij).
- Maken: `python tools/comfy/cartoon.py <map> [--staand]` met `<map>/prompts.txt`: `naam|personage|shot|emotie|scène`
  (personage GEEN = alleen plek). FLUX.2 Klein, ± 30 s per beeld. Qwen-Image-Edit kan ook (tools/comfy/qwen_edit.py) maar ± 4-5 min per beeld.
- Keuren (verplicht, anders start de video niet): `python tools/stokpop/beeldkeur.py vel|ok|fout <map>/afbeeldingen`
  — elk poppetje 2 armen + 2 benen, geen echt gezicht, geen nep-letters, klopt met de zin.
- Tempo video: snelle diashow zoals de voorbeeldvideo (± elke 2 s een nieuw beeld, wissel op het woord).
- Voorbeeldset: `test1/` (7 beelden, goedgekeurd).
