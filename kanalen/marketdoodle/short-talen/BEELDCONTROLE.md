# BEELDCONTROLE short-talen.mp4

**0 fouten**

Loop bij ELK beeld deze lijst af (per figuur, niet in één oogopslag):
- 1. Hoofddeksel (hoed, pet, muts, kroon, helm) zit OP het hoofd: geen kier, niet erin gezakt, niet scheef ernaast.
- 2. Niets zweeft: mensen staan met hun voeten op de grond, voorwerpen staan/liggen op iets of hangen ergens aan (behalve als het expres valt/vliegt).
- 3. Niets gaat door iets heen: geen lichaam door vloer, muur, dak (auto!), meubel of ander persoon; geen voorwerp door een hand. Binnenkant van auto/bus/lift is hol: geen massief blok of fel wit vlak in de cabine (leek op 4 dec een laag zand).
- 4. Wat iemand vasthoudt zit IN de hand (niet ernaast of erboven); gebaren kloppen met wat er gezegd wordt.
- 5. Geen dubbele, halve of verdwenen figuren/voorwerpen; niemand half uit beeld zonder reden.
- 6. Tekst, labels en ondertitels: niet afgesneden, niet over gezichten, goed gespeld, juiste naam boven de juiste persoon.
- 7. Maten kloppen: mens naast deur, auto, bus, dier; niets reuzengroot of piepklein zonder reden.
- 8. Het beeld laat zien wat op dat moment gezegd wordt (richting, aantal, kleur, wie). Wordt gezegd dat iemand iets doet (achteruit lopen!), dan moet je dat ook echt zien (4 dec: Leo 'walks backwards' maar liep zichtbaar vooruit).
- 9. Gezicht past bij de stem: juichen = blije wijd open lachmond, boos = boze wenkbrauwen, schrikken = open mond; geen rustig gezicht bij een enthousiaste stem (4 dec kermis).
- 10. Mond en beeld lopen gelijk met de stem (mond open als iemand praat, dicht in de stilte); niet een halve seconde achter (Godot: eerste 15 opwarmbeelden overslaan).

## Verhaal (lees het script als een kijker die NIETS weet)
- V1. Regel EN gevolg staan samen in de eerste zin (binnen 3 s): wat mag niet/moet, en wat er dan gebeurt ("if you look at the sea, the sea comes closer"), niet alleen "nobody may look at the sea". -> ja
- V2. Een kijker die niets weet snapt na 3 s WAAROM de mensen doen wat ze doen; alles wat daarna gebeurt volgt logisch uit die regel. -> ja
- V3. Niets raars dat niet uitgelegd wordt (bord, teller, stijgend water...): elk ding in beeld heeft een reden die je hoort of ziet. -> ja
- V4. KIJKERSTEST: een aparte helper (Agent-tool) kreeg ALLEEN de gesproken tekst en snapte regel + gevolg zoals bedoeld, niets onduidelijk, score >= 8. Zet zijn antwoord hieronder. -> ja
Zijn alle drie JA: zet hier op een eigen regel `VERHAAL: GOED`. Anders: script herschrijven, stem en beeld opnieuw.

Kijkerstest (letterlijk):
Ronde 1 (7/10): zei 'understand' maar je spreekt ook; papa-wending vaag; zus verstaat Japans?; 'chaos' te groot. -> zin 1 'understand and speak ... so nobody can secretly talk about you', diner 'you mutter in Japanese', papa-zin herschreven.
Ronde 2 (letterlijk):
1) Rule: starting today you understand and speak every language, so people who badmouth you in a foreign language get caught out by your reply. In the twist, Dad turns out to have the same power.
2) Confusing points: the Dad twist is a bit unclear (power or just Japanese? 'all along'); 'He won't understand' only works if the speech bubble shows Italian (same for waiter, granny, driver); granny is harmless, small break in the pattern; end question (animals) comes out of nowhere, but fine.
3) Rule clear from the first sentence alone? Yes.
4) Score: 8/10.
Na ronde 2: papa-zin -> 'Turns out, Dad can understand every language too.' (geen 'all along'); tekstballon met de echte taal + taalnaam staat bij elke vreemde zin in beeld.
Daarna (tempowachter + max 42 s, zelfde betekenis): "on Earth" weg uit zin 1; oma "Look!" weg; taxichauffeur "A tourist. I'll take the long way." -> "Tourist? Long way!" (ballon in het Russisch: omweg); "You give him directions in Russian" -> "You answer in Russian"; papa-zin -> "Turns out, Dad understands every language too."; "Her jaw drops" -> "She gasps" (tekstwachter: 'drops' = bukken).

Beoordeling: V1 ja (regel + gevolg in zin 1), V2 ja, V3 ja (ballon met echte taal + taalnaam bij elke vreemde zin, teller), V4 8/10 eerste zin ja. Latere tempo-inkortingen houden dezelfde betekenis.

VERHAAL: GOED

Uitslag per beeld: `OK` of `FOUT: <wat>`.

Ronde 1 (render 12:38): 3 fouten (ballon buiten beeld 18,3 s en 27-29 s; groetballonnen over gezicht/over elkaar en 'Bonjour!' afgesneden bij papa). Hersteld: veilige rand 115 px voor ballonnen en groeten in een vast rooster boven de hoofden; opnieuw gerenderd.

| t (s) | blad | wat zie ik | uitslag |
|---|---|---|---|
| 0.3 | blad_01.jpg | kapper: jij + kapper met tondeuse, groetwolk boven de hoofden, teller | OK |
| 1.8 | blad_01.jpg | kapper: groetwolk boven hoofden, niets over gezichten | OK |
| 3.3 | blad_01.jpg | kapper: groetwolk, teller 7,164 | OK |
| 4.8 | blad_01.jpg | kapper: groetwolk, 'talk about you' | OK |
| 6.3 | blad_02.jpg | kapper: ballon BARBER·ITALIAN boven kapper, tondeuse in hand | OK |
| 7.8 | blad_02.jpg | kapper: kapper praat (mond open), ballon | OK |
| 9.3 | blad_02.jpg | kapper: YOU·ITALIAN ballon, jij armen open | OK |
| 10.8 | blad_02.jpg | kapper: flits/overgang, kapper schrikt, tondeuse valt | OK |
| 12.3 | blad_03.jpg | restaurant: WAITER·SPANISH ballon, vis op bord op tafel | OK |
| 13.8 | blad_03.jpg | restaurant: ober praat, ballon binnen beeld | OK |
| 15.3 | blad_03.jpg | restaurant: YOU·SPANISH, ober schrikt | OK |
| 16.8 | blad_03.jpg | restaurant: ober rent weg naar rechts (sprints) | OK |
| 18.3 | blad_04.jpg | restaurant: jij alleen, ballon binnen beeld (was afgesneden, hersteld) | OK |
| 19.8 | blad_04.jpg | park: GRANNY·KOREAN ballon, oma wijst naar shirtlabel | OK |
| 21.3 | blad_04.jpg | park: YOU·KOREAN, jij zwaait (thank) | OK |
| 22.8 | blad_04.jpg | park: vlak voor 'gasps'; op het woord zelf open mond + armen omhoog (los gecontroleerd 23.4 s) | OK |
| 24.3 | blad_05.jpg | taxi: TAXI DRIVER·RUSSIAN, chauffeur duim, taxi's | OK |
| 25.8 | blad_05.jpg | taxi: ballon chauffeur, 'long way' | OK |
| 27.3 | blad_05.jpg | taxi: YOU·RUSSIAN binnen beeld (was afgesneden, hersteld), jij wijst links | OK |
| 28.8 | blad_05.jpg | taxi: chauffeur draait om; jij aan de rand maar hoofd heel | OK |
| 30.3 | blad_06.jpg | tuin: YOU·JAPANESE, lasagne op tafel | OK |
| 31.8 | blad_06.jpg | tuin: zelfde, ballon goed | OK |
| 33.3 | blad_06.jpg | tuin: DAD·JAPANESE, papa boos wijst, jij schrikt | OK |
| 34.8 | blad_06.jpg | tuin: papa boos, ballon goed | OK |
| 36.3 | blad_07.jpg | tuin: groetwolk boven papa (dad understands), binnen beeld | OK |
| 37.8 | blad_07.jpg | slot: LANGUAGES OR ANIMALS? + wereld en hond | OK |
| 39.3 | blad_07.jpg | slot: zelfde, eindvraag in beeld | OK |
| 40.8 | blad_07.jpg | slot: zelfde, loop terug naar begin | OK |
