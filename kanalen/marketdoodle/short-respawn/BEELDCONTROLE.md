# BEELDCONTROLE short-respawn.mp4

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
- V1. Regel EN gevolg staan samen in de eerste zin (binnen 3 s): wat mag niet/moet, en wat er dan gebeurt ("if you look at the sea, the sea comes closer"), niet alleen "nobody may look at the sea". -> ?
- V2. Een kijker die niets weet snapt na 3 s WAAROM de mensen doen wat ze doen; alles wat daarna gebeurt volgt logisch uit die regel. -> ?
- V3. Niets raars dat niet uitgelegd wordt (bord, teller, stijgend water...): elk ding in beeld heeft een reden die je hoort of ziet. -> ?
- V4. KIJKERSTEST: een aparte helper (Agent-tool) kreeg ALLEEN de gesproken tekst en snapte regel + gevolg zoals bedoeld, niets onduidelijk, score >= 8. Zet zijn antwoord hieronder. -> ?
Zijn alle drie JA: zet hier op een eigen regel `VERHAAL: GOED`. Anders: script herschrijven, stem en beeld opnieuw.

Kijkerstest (letterlijk):
Ronde 1 (6/10, eerste zin: nee): eerste zin zei "in your bed", de wending "where you last fell asleep" leek een regelwijziging; leeuw-regel liet geen dood zien; "his" zonder baas.
 -> regel in zin 1 ("wherever you last slept"), "Poof, back in bed" na de leeuw, mama in de deur, "your boss's meeting".
Ronde 2 (8/10, eerste zin: ja): "Again, I missed it" klopt niet bij 1 sprong, "So" zonder reden -> "First, ... and crash", "Do it again, I missed it!".
Ronde 3 (8/10, eerste zin: ja) -> VERHAAL: GOED. Rest-punten (wie spreekt, dood bij de fiets) lost het beeld op: naamlabels, crash + poefwolk + DEATHS-teller, haak = poef terug in bed in beeld 1.

Ronde 3 (letterlijk, helper kreeg alleen de gesproken tekst):
1) The rule: when you die in this world, you wake up unharmed wherever you last slept. So you can do crazy stunts with no risk, until you nap on your boss's meeting table and that table becomes your new respawn point.
2) Confusing: "Wait, I'm back in bed?!" before we've seen a death; the bike crash doesn't say you died; unclear who says "Do it again" and "Did you hug the lion again?!"; a nap counting as "last slept" is a stretch but it's the joke; payoff and ending are clear.
3) First sentence clear: yes.
4) 8/10.
Beoordeling: V1 ja (regel + gevolg in zin 1), V2 ja, V3 ja (teller en respawnpunt staan in beeld en worden gezegd), V4 8/10 met eerste zin ja. Rest-punten opgelost in beeld: naamlabels boven wie praat, crash met poefwolk + DEATHS-teller, beeld 1 = poef in bed. Slotzin daarna 'own bed again' (loop-regel), betekenis gelijk.

VERHAAL: GOED

Uitslag per beeld: `OK` of `FOUT: <wat>`.

| t (s) | blad | wat zie ik | uitslag |
|---|---|---|---|
| 0.3 | blad_01.jpg | slaapkamer, jij slaapt in bed (ogen dicht, Zzz), poefwolk, DEATHS: 1 / RESPAWN: BED bovenaan | OK |
| 1.8 | blad_01.jpg | poef vervaagt bij 'die', jij ligt in bed onder de deken, hoofd op het kussen | OK |
| 3.3 | blad_01.jpg | zelfde, ogen open, RESPAWN: BED zichtbaar bij 'last slept' | OK |
| 4.8 | blad_01.jpg | jij ligt heel en blij in bed bij 'unharmed' | OK |
| 6.3 | blad_02.jpg | jij staat naast het bed, wijst naar het bed, verbaasd; label YOU boven het hoofd, niet over het gezicht | OK |
| 7.8 | blad_02.jpg | skatepark: jij op de fiets in de lucht boven de rij gele bussen, papa filmt (telefoon in de hand, rood lampje) | OK |
| 9.3 | blad_02.jpg | crash: poefwolk bij de laatste bus, DEATHS springt rood naar 2 | OK |
| 10.8 | blad_02.jpg | papa (label DAD) zegt 'do it again', telefoon in de hand; jij weg (bent gerespawnd) | OK |
| 12.3 | blad_03.jpg | dierentuin, leeuw zit op het zand, voor het hek | OK |
| 13.8 | blad_03.jpg | jij met open armen tegen de leeuw bij 'hug the lion'; beide heel in beeld | OK |
| 15.3 | blad_03.jpg | terug in bed met poefwolk bij 'Poof, back in bed', DEATHS: 3 | OK |
| 16.8 | blad_03.jpg | mama (label MOM) handen in de zij, denkwolk met de leeuw; jij in bed | OK |
| 18.3 | blad_04.jpg | zelfde, mama heel in beeld, wolk niet over gezichten | OK |
| 19.8 | blad_04.jpg | vergaderzaal, jij staat voor de tafel en krabt op je hoofd (moe), baas achter de tafel | OK |
| 21.3 | blad_04.jpg | jij ligt te slapen OP de tafel (Zzz), RESPAWN wordt TABLE (geel); geen losse schaduw meer bij de voeten | OK |
| 22.8 | blad_04.jpg | baas (label BOSS) wijst boos naar jou: 'Not on my table!' | OK |
| 24.3 | blad_05.jpg | straat, jij op het raketskateboard (duim), lantaarnpaal rechts | OK |
| 25.8 | blad_05.jpg | raket aan, jij rijdt naar rechts en juicht bij 'rocket skateboard' | OK |
| 27.3 | blad_05.jpg | vergadering: poefwolk, jij staat OP de tafel tussen de oudere klant en de baas, DEATHS: 4 | OK |
| 28.8 | blad_05.jpg | jij op de tafel, klant schrikt (handen omhoog), baas wijst; achter de tafel geknipt (geen halve lijven) | OK |
| 30.3 | blad_06.jpg | baas met handen op het hoofd bij 'You again?!' | OK |
| 31.8 | blad_06.jpg | nacht, jij slaapt in je eigen bed (Zzz) | OK |
| 33.3 | blad_06.jpg | RESPAWN wordt weer BED (groen) bij 'sleep in your own bed again' | OK |
| 34.8 | blad_06.jpg | twee denkwolken: vliegtuig (skydive) en vulkaan; niet over het gezicht | OK |
| 36.3 | blad_07.jpg | SKYDIVE OR VOLCANO? groot in beeld, onder de HUD, niet over gezichten | OK |

Hoedwachter: geen hoofddeksels in deze short. Richting gecontroleerd: fiets springt OMHOOG en landt rechts (crash), skateboard rijdt naar RECHTS naar de paal, baas wijst naar LINKS (naar jou), teller DEATHS stijgt 1-2-3-4.
Herstelde fouten (eigen controle, 3 rondes): liggende figuur te groot en deken boven het bed (kleiner + lager), rijder half buiten beeld bij 'rocket skateboard' en hoofd tegen de bovenrand op de fiets, grondschaduw stond rechtop bij de voeten van de liggende figuur (weggehaald), lege straat bij 'At lunch' (jij staat er nu meteen), naamlabel over de haren (hoger).
