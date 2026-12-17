# History Was Rough – beeldstijl (eigenaar 16 dec 2026, VAST; gaat vóór RECEPT-STOKPOP.md voor alle beelden)

Nieuwe aanpak: stilstaande beelden met effecten (zoom/schuif, pop-ups), per zin/moment een eigen beeld. Geen animatie meer met losse poppetjes op een achtergrond.

## 1. Vaste visuele stijl
- Cartoon stick figures met zwarte lichamen en ronde zwarte hoofden.
- Grote witte ogen met zwarte pupillen; expressieve gezichten met duidelijke emoties.
- Dikke zwarte contourlijnen, felle verzadigde kleuren, professionele comic-book illustratiestijl.
- Gedetailleerde achtergronden, dynamische composities, dramatische lichtinval, actievolle scènes met perspectief.
- Historische kleding, kastelen, steden, wapens en gebouwen.
- Moet lijken op hoogwaardige historische YouTube-thumbnailillustraties.

## 2. Personages
- Herkenbare zwarte stokpoppetjes. Mogen dragen: Romeinse helmen, middeleeuwse harnassen, kronen, historische uniformen, capes en schilden, andere historisch correcte accessoires.
- Overdreven, duidelijke gezichtsuitdrukkingen: boos, bang, verbaasd, verdrietig, zelfverzekerd.

## 3. Achtergronden
- Nooit leeg of minimalistisch. Altijd een rijke historische omgeving: oude steden, kastelen, Romeinse arena's, middeleeuwse dorpen, slagvelden, paleizen, landschappen, brandende gebouwen, legers en menigtes.

## 4. Compositie
- 16:9, 1920x1080 (shorts: zelfde stijl, staand 1080x1920).
- Eén duidelijke hoofdactie per beeld; personages groot genoeg om emoties te zien.
- Wissel camerastandpunten: close-up, medium shot, wide shot. Elke scène visueel interessant.

## 5. Verhaal
- Elk beeld laat een specifiek moment uit het verhaal zien (wat op dat moment gezegd wordt).
- Voorbeeld val van Rome: hoogtepunt → soldaten veroveren stad → keizer bestuurt rijk → rijkdom in Rome → bestuursproblemen → zwakker leger → vijanden aan de grens → stad aangevallen → Rome in chaos en brand → ondergang West-Rome → verlaten gebouwen → overblijfselen.

## 6. Regels
- Overal dezelfde herkenbare cartoonstijl (zoals de referentieafbeelding van de eigenaar).
- GEEN fotorealisme, GEEN 3D-render, GEEN anime, GEEN minimalistische stickman-tekeningen.
- Geen moderne objecten in historische scènes.
- Geen tekst, ondertitels of watermerken in het beeld zelf: tekst komt er later apart overheen.

## 7. Output
- Per scène een los beeld dat zelfstandig een duidelijk deel van het verhaal vertelt.
- Eindresultaat: een professioneel geïllustreerde historische cartoonserie voor YouTube.
- Referentiebeeld: `kanalen/historywasrough/referentie-stijl.png` (Romeinse soldaten voor het Colosseum).

## Gekozen personage (eigenaar 17 dec 2026: "Nummer 7 wil ik")
Zwart poppetje met rond zwart hoofd en grote witte ogen, comic-stijl, verzadigde kleuren, gedetailleerde achtergrond: `kanalen/historywasrough/personage-7.png`. Gemaakt met FLUX.2 Klein (`tools/comfy/klein.py`, gratis op de pc); vast personage via `tools/comfy/klein_batch.py --figuur`.
Extra figuren als de video ze nodig heeft (eigenaar 17 dec): `kanalen/historywasrough/personages-inspiratie.jpg` (zelfde zwarte poppetje met witte ogen in verschillende kleding: Romein, ridder, koning, viking, samurai, Napoleon, cowboy, monnik, gevangene, pestdokter, soldaat, astronaut, zakenman, maffiabaas, bouwvakker, hacker, enz.). Geldt ook voor Money Is Sneaky.
Genummerd blad met 100 figuren (eigenaar 17 dec): `kanalen/historywasrough/personages-100.jpg`; de eigenaar kan een nummer noemen.

## VASTE STIJL BEIDE KANALEN (eigenaar 17 dec 2026: "Kun je deze style aanhouden voor beide kanalen")
Geldt voor History Was Rough EN Money Is Sneaky en gaat voor alles hierboven.
- Gedetailleerde stokpoppetjes: perfect rond wit hoofd ZONDER haar/neus/huidskleur, duidelijk cartoongezicht (ogen, wenkbrauwen, mond met emotie), kleding met plooien/knopen/schaduw, dunne zwarte stokarmen en -benen, witte handjes. Volle geschilderde achtergrond met diepte en warm licht.
- Voorbeeld/referentie: `kanalen/historywasrough/stijl-gedetailleerd.png` (Henry VIII), 10 goedgekeurde voorbeelden: `stijl-gedetailleerd-voorbeelden.jpg`.
- **NOOIT een echt mensengezicht** (eigenaar: "zie een ander gezicht dat wil ik niet"): elk hoofd rond en wit met cartoongezicht, ook figuren op de achtergrond; geen hoofden zonder gezicht. Elk beeld zelf nakijken; fout = opnieuw maken.
- Maken: `tools/comfy/klein.py --ref kanalen/historywasrough/stijl-gedetailleerd.png`, prompt begint met "Use exactly the drawing style of the reference image (not its scene) ... EVERY person has a perfectly round plain white ball head ... NO hair, NO nose, NO human face ... two black eyes, eyebrows and a mouth", en "ONE ... He is the only person in the image" als er maar één figuur hoort.

## NIEUWSTE KEUZE (17 dec 2026, later): simpele cartoonstijl zoals de man in het blauw, 1 persoon per beeld
Gaat voor alles hierboven. Zie `kanalen/cartoon/STIJL.md` en `tools/comfy/cartoon.py`.
