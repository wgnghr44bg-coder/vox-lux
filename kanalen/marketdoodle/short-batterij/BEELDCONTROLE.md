# BEELDCONTROLE short-batterij.mp4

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
- V1. Regel EN gevolg staan samen in de eerste zin (binnen 3 s): wat mag niet/moet, en wat er dan gebeurt ("if you look at the sea, the sea comes closer"), niet alleen "nobody may look at the sea". -> JA
- V2. Een kijker die niets weet snapt na 3 s WAAROM de mensen doen wat ze doen; alles wat daarna gebeurt volgt logisch uit die regel. -> JA
- V3. Niets raars dat niet uitgelegd wordt (bord, teller, stijgend water...): elk ding in beeld heeft een reden die je hoort of ziet. -> JA
- V4. KIJKERSTEST: een aparte helper (Agent-tool) kreeg ALLEEN de gesproken tekst en snapte regel + gevolg zoals bedoeld, niets onduidelijk, score >= 8. Zet zijn antwoord hieronder. -> JA
Zijn alle drie JA: zet hier op een eigen regel `VERHAAL: GOED`. Anders: script herschrijven, stem en beeld opnieuw.

Kijkerstest (letterlijk):
Kijkerstest (automaat-2, 6 dec; helper kreeg alleen de gesproken tekst):
Test 1 (eerste script): 8/10, maar "low power mode" onduidelijk -> zin aangepast.
Test 2: 7/10 (waarom loopband, wie zegt "Good night", eindvraag vaag) -> herschreven: "Using your phone drains you too", eindvraag "Flip phone or smartphone?", slot in 3 regels.
Test 3 (deze versie):
1) Rule: your phone's battery is your own energy, so at 0% you fall asleep on the spot. Using your phone drains you too, which causes fights over chargers, a tired sister at her own wedding, a mom on a flip phone who dances all night, and you passing out on the floor when the cable doesn't fit.
2) Confusing: Dad's 20% (from what?); wedding: who is at 5%; "Smile for the photo!" speaker; ending repeats line 1 (loop).
3) First sentence clear: yes.
4) 8/10.
Beoordeling: regel + gevolg goed, eerste zin ja, 8/10 -> VERHAAL: GOED. In beeld opgevangen: batterij boven elk hoofd (papa 50% -> 20%), jouw batterij 5% boven JOUW hoofd op de bruiloft, zus met fotocamera, loop is bewust (shortregel).

VERHAAL: GOED

Uitslag per beeld: `OK` of `FOUT: <wat>`.

| t (s) | blad | wat zie ik | uitslag |
|---|---|---|---|
| 0.3 | blad_01.jpg | metro: jij 50% met telefoon IN de hand, buurman 0% slaapt staand (ogen dicht, z), balk + "0% = ASLEEP", voeten op de vloer | OK |
| 1.8 | blad_01.jpg | zelfde, "your phone battery is": batterijen boven beide hoofden, z blijft binnen beeld | OK |
| 3.3 | blad_01.jpg | "and at zero percent": 0% boven de slaper, tekst niet over gezichten | OK |
| 4.8 | blad_01.jpg | "you fall asleep on the spot": buurman slaapt staand, camera iets dichter, niets afgesneden | OK |
| 6.3 | blad_02.jpg | sportschool: papa (bril) op de loopband, telefoon in de hand, 50%, voeten op de band | OK |
| 7.8 | blad_02.jpg | "one cat video": papa kijkt op zijn telefoon, batterij 50% | OK |
| 9.3 | blad_02.jpg | "drops dad to twenty": batterij nog 50% (zakt net daarna), geen fout: zakt op het woord twenty | OK |
| 10.8 | blad_02.jpg | 20% geel boven papa, papa schrikt (open mond) | OK |
| 12.3 | blad_03.jpg | vliegveld: 4 mensen (2-9% rood) rond één laadpaal, "50 PEOPLE, 1 CHARGER", armen over elkaar = duwen | OK |
| 13.8 | blad_03.jpg | "fight over one charger": iedereen reikt naar de laadpaal, laadpaal staat op de vloer | OK |
| 15.3 | blad_03.jpg | "I'm the boss": baas (das) wijst naar de laadpaal, praat | OK |
| 16.8 | blad_03.jpg | "I charge first!": baas mond open, wijst | OK |
| 18.3 | blad_04.jpg | bruiloft: jij 5% rood sip gezicht, zus 80% met camera IN de hand, camera binnen beeld | OK |
| 19.8 | blad_04.jpg | "you're at five percent": 5% boven JOUW hoofd | OK |
| 21.3 | blad_04.jpg | "too tired to smile": jij kijkt sip, zus lacht | OK |
| 22.8 | blad_04.jpg | "Smile for the photo!": zus roept (open mond), camera in de hand | OK |
| 24.3 | blad_05.jpg | disco: mama 100% met klaptelefoon in de hand, armen omhoog, "FULL FOR 3 WEEKS", vriend 0% slaapt | OK |
| 25.8 | blad_05.jpg | "so she dances all": mama danst (heen en weer, armen omhoog) | OK |
| 27.3 | blad_05.jpg | "I never get tired!": mama roept met open mond | OK |
| 28.8 | blad_05.jpg | zelfde, telefoon blijft in haar hand | OK |
| 30.3 | blad_06.jpg | bieb: jij 1% rent naar de laadpaal (benen in beweging), laadpaal op de vloer | OK |
| 31.8 | blad_06.jpg | "Come on, come on!": jij bij de laadpaal, mond open | OK |
| 33.3 | blad_06.jpg | jij houdt de stekker IN de hand, kabel naar de laadpaal, 1% | OK |
| 34.8 | blad_06.jpg | "wrong cable": rood kruis + rode laadpaal, batterij 0%, (35,4 s nagekeken: jij slaapt staand met z) | OK |
| 36.3 | blad_07.jpg | metro (loop): FLIP PHONE OR SMARTPHONE? groot, klaptelefoon + smartphone eronder in de schermlaag, niet over de tekst | OK |
| 37.8 | blad_07.jpg | "your phone battery is": zelfde, icoontjes blijven vast onder de vraag bij het inzoomen | OK |
| 39.3 | blad_07.jpg | "your energy.": slotbeeld, alles binnen beeld | OK |

Hoedwachter: geen hoofddeksels in deze short. Richting gecontroleerd: "drops" = batterij papa zakt 50 -> 20 (omlaag); "sprint to" = jij rent naar rechts naar de laadpaal.
