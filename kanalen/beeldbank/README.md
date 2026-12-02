# Beeldbank (gelijkwachter)

Hier staan per kanaal de beelden van eerdere video's (CLIP-vectoren in `<naam>.npz`, kleine plaatjes in `<naam>.jpg`).
Een nieuwe video wordt hiermee vergeleken door `tools/gelijkwachter.py`. Zo voorkomen we dat een video qua beeld te veel
lijkt op een eerdere video van hetzelfde kanaal. De eigenaar vroeg dit op 2 dec 2026: "dat niet teveel lijkt op de andere
qua beelden", voor alle kanalen, YouTube én TikTok.

- `check <kanaal> <mp4> --map <videomap>` geeft GELIJK: GOED of TE GELIJK, en schrijft GELIJKWACHTER.md en gelijk.jpg.
- `bewaar <kanaal> <mp4> --naam <naam>` zet een video na de upload in de bank.
- Shorts (staand) worden alleen met Shorts vergeleken, lange video's (liggend) alleen met lange video's.

## GELIJKWACHTER-IJK (2 dec 2026)

Doodle-shorts onderling: elke 1,5 s één beeld, en daarvan de hoogste CLIP-gelijkenis met een andere short.

- Gewone shorts: mediaan 0,71-0,85, en maximaal 4% van de beelden ≥ 0,93.
- Health Bar ↔ Saldo: 52% van de beelden ≥ 0,93, met bijna-kopieën tot 0,99. Dat zijn hetzelfde decor en dezelfde houding, alleen het ballonnetje verschilt.

Standaarddrempels:
- Een scène is "te gelijk" vanaf 0,93.
- Hoogstens 20% van de scènes mag te gelijk zijn.
- Eén scène ≥ 0,975 telt als een kopie, en dat is altijd fout.

Je kunt per kanaal andere drempels zetten in `drempels.json`, bijvoorbeeld `{"sleep": {"scene": 0.95}}`.
