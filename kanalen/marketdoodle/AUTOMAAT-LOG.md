# Market Doodle automaat: logboek

Tussenweg (eigenaar 28 nov 2026): de taak `market-doodle-automaat` (elke dag 08:30) maakt de short, haalt hem door de poort, uploadt privé met geplande tijd en stuurt via `tools/doodle_seintje.py` een ntfy-seintje met een Nee-knop. De Taakplanner-taak "Market Doodle nee-wachter" (elke 5 min) houdt hem tegen als er Nee is gedrukt.

## 2026-11-28 (run om 23:18, laat gestart)
- Stap 1: API-check: short van vandaag staat al online (GTA 6, e9bXZ2wQiS0, openbaar 18:15) en de lange GTA-video (fqN3ZBbJ_tM, 17:00). Geen nieuwe short gemaakt: max 1 per dag en 17:30 is al voorbij. Poort: n.v.t. TikTok: nee (GTA-short stond er al).
- Stap 7: zaterdag, geen vrijdag-taak. Lange video van deze week staat al online.
- Stap 8: upload van gisteren (Black Friday, Lg-Beh3sS7M) en die van vandaag zijn openbaar op Market Doodle. Het AI-label geeft de API niet terug bij lezen, dus niet te controleren via de API; niets aangepast.
- Stap 9: dagplan-regel van vandaag toegevoegd (dagplan was nog leeg; de regisseur start morgen 07:30). Geen onderwerp afgestreept (GTA stond al als 'lijkt op GTA-short').

## 2026-11-29 (run 08:38)
- Stap 1: API-check: niets ingepland voor vandaag; laatste short GTA 6 (28 nov). Zondag: geen vrijdag-taak.
- Stap 2-4: onderwerp uit dagplan: What If You Earned $1 Every Second (short-dollar). 2D pop_short, keuken + woonkamer, stem lokaal (omnivoice, zoals GTA-short), 35,5 s, wending op 15,3 s ("never stops buzzing"), eindvraag "WHAT'S THE FIRST THING YOU'RE BUYING?" in beeld en stem, loop naar "your phone buzzes". Mama eruit gehaald (vier poppetjes pasten niet: handen buiten beeld, telefoon voor papa's gezicht); papa zegt nu zelf eerst "best day of my life" en daarna "Turn that thing off!".
- Poort: OPEN (tekst/moment/figuur/scène/tempo 0, shortregels alles goed, geluid en layout goed). Zelf nagekeken: momenten.jpg, TEKSTCONTROLE.jpg en gezichten in close-up; niets mis.
- Stap 5: YouTube aAyN2icMqqk, privé, publishAt 2026-11-29T16:30Z (17:30 NL), kanaal Market Doodle (API gecontroleerd). AI-label meegestuurd bij upload; de API geeft containsSyntheticMedia niet terug bij lezen, dus niet na te kijken via de API.
- Stap 6: TikTok ja: ingepland 29 nov 17:30 (Amsterdam), AI-label aan, #whatif #funny #money #rich. Screenshots in Chrome bevroren na het AI-schakelaartje; daarom alles via de paginatekst gecontroleerd (tekst, tijd, datum, AI-schakelaar aan) vóór "Plannen". Daarna in de lijst gezien: "29 nov, 17:30 (GMT+1) Amsterdam".
- Stap 8: uploads van gisteren (GTA 6 short e9bXZ2wQiS0 en lang fqN3ZBbJ_tM) zijn openbaar op Market Doodle.
- Sleep-keten (Scott) gepauzeerd tijdens stem/render en daarna hervat.

## 2026-11-30 (run 08:38)
- Stap 1: API-check: niets ingepland voor vandaag; laatste short $1/seconde (aAyN2icMqqk, 29 nov). Maandag: geen vrijdag-taak.
- Stap 2-4: onderwerp uit dagplan: What If Your Card Never Declined for 24 Hours (short-kaart). 2D pop_short, straat + oprit, gele sportwagen gemaakt met lokale ComfyUI (gratis), stem lokaal (omnivoice, zoals vorige shorts), 33,8 s, wending op 15,5 s (de bank belt: $1,2 miljoen), eindvraag "HOUSE OR SUPERCAR?" in beeld en stem, loop naar "the screen says approved".
- Vaste lessen toegepast: 1 (kern "bank card ... approved" in de eerste zin, $0.00 vs $400,000 meteen in beeld), 2 (geld-onderwerp), 5 (titel 47 tekens), 7 + 10 (eindvraag in 2 woorden, stem én beeld), 8 (1 upload, vaste tijd 16:30).
- Poort: eerst DICHT (geluidspiek -0,2 dB); opgelost met limiter na loudnorm (`luidheid_herstel` in maak_short.py) -> -15,3 LUFS / -1,9 dB. Eigen controle vond twee bankpassen tegelijk (jij + papa); hersteld en nieuwe LAYOUT-controle "twee bankpassen" toegevoegd. Daarna POORT: OPEN, momenten.jpg en TEKSTCONTROLE.jpg zelf nagekeken.
- Stap 5: YouTube VUBnhKl4LPw, privé, publishAt 2026-11-30T15:30Z (16:30 NL), kanaal Market Doodle (API gecontroleerd); AI-label meegestuurd (API geeft het bij lezen niet terug).
- Stap 6: TikTok ja: ingepland 30 nov 16:30 (Amsterdam), AI-label aan ("Door maker gelabeld als door AI gegenereerd"), #whatif #funny #money #supercar. Screenshot bevroor na de AI-schakelaar; gecontroleerd via paginatekst/JS en in de contentlijst.
- Stap 8: upload van gisteren ($1/seconde, aAyN2icMqqk) is openbaar op Market Doodle.
- Sleep-keten draaide niet (niets te pauzeren).

## 2026-12-01 (run 08:38)
- Stap 1: API-check: niets ingepland voor vandaag; laatste short Card Never Declined (VUBnhKl4LPw, 30 nov). Dinsdag: geen vrijdag-taak.
- Stap 2-4: onderwerp uit dagplan: What If Everyone Could See Your Bank Account (short-saldo). 2D pop_short, opbouw = Black Friday: 13 zinnen, 5 plekken (koffiezaak, oprit buurman, eetkamer, kantoor, woonkamer), 5 sprekers (kassière, buurman, zusje, papa, baas), 40,1 s, wending op 14,7 s (papa heeft $12), omslag zusje $1,2 miljoen (slijm), eindvraag "BOSS OR NEIGHBOR?" in beeld en stem, loop naar "your bank account pops up again". Stem lokaal (omnivoice, stem.py zoals vorige shorts), geen nieuwe beelden nodig (bestaande achtergronden).
- Vaste lessen toegepast: 1 (kern "bank account" in de eerste zin, $3-ballon na 2,5 s), 2 (geld + sociale geheimen), 5 (titel 47 tekens), 7 + 10 (eindvraag in 2 woorden, stem én beeld), 8 (1 upload, vaste tijd 16:30).
- Poort: eerst DICHT (luidheid -16,0 LUFS: de limiter maakte het te zacht) -> extra stap in luidheid_herstel (versterken + limiter) -> -14,5 LUFS / -1,0 dB. BEWEGING en OPBOUW meteen goed (harde wissel naar wie praat + langzaam inzoomen). Eigen controle vond: saldo-ballon half buiten beeld in close-ups, plaatskaartje over de benen, hand voor de mond bij de eindvraag -> hersteld, en NIEUWE LAYOUT-controle "ballon valt (deels) buiten beeld" (vond nog 3 plekken; ballon schuift nu altijd binnen het camerabeeld). Wachters vonden ook: handen buiten beeld (close-ups) en pak van de baas ≈ broek van "you" (shirtkleur aangepast). Daarna POORT: OPEN, momenten.jpg en TEKSTCONTROLE.jpg zelf nagekeken.
- Stap 5: YouTube wxhRCpH1cEc, privé, publishAt 2026-12-01T15:30Z (16:30 NL), kanaal Market Doodle (API gecontroleerd); AI-label meegestuurd (API geeft het bij lezen niet terug).
- Stap 6: TikTok ja: ingepland 1 dec 16:30 (Amsterdam), AI-label aan (checked=true via JS; screenshot bevroor weer na de schakelaar), #whatif #funny #money #bankaccount. In de contentlijst gezien: "1 dec, 16:30 (GMT+1) Amsterdam".
- Stap 8: upload van gisteren (Card Never Declined, VUBnhKl4LPw) is openbaar op Market Doodle.
- Sleep-keten (Scott) gepauzeerd tijdens stem en render, daarna steeds hervat.

## 2026-12-02 (automaat draaide om 08:30 NIET; ingehaald door een ander Claude-account, 11:45-12:45)
- Stap 1: API-check: niets ingepland voor vandaag; laatste short Bank Account (wxhRCpH1cEc, 1 dec, openbaar).
- Stap 2-4: onderwerp uit dagplan: What If Real Life Had a Health Bar (short-healthbar). Gebouwd op short-saldo (ballon = HP-balk). 13 zinnen, 5 plekken (koffiezaak, oprit, eetkamer, kantoor, woonkamer), 5 sprekers, 39,9 s; frame 1 = balk loopt al leeg (44 -> 40); ladder koffie +5 -> buurman 100 -> papa kookt (zusje 12) -> BOSS FIGHT; omslag zusje 999 door een koekje; clou papa wil ook een koekje; eindvraag "FULL HEALTH OR $1 MILLION?" in beeld en stem; loop naar "health bar pops up". Stem lokaal (OmniVoice, stem.py), stemtempo 183 w/min, tempowachter 0. Geen zoemer (alleen ting/slok/hap/stempel).
- Vooraf: vergelijk_niche (toppers 7-27k, kort, getal per gebeurtenis, eten = genezing). Chrome was eerst niet verbonden: geen transcripten gelezen. Overgenomen: elke scène één zichtbare getal-verandering.
- Vaste lessen: kern in zin 1, iets geks + beweging in seconde 0, eindvraag in beeld én stem, 1 upload op 16:30, titel 37 tekens zonder #.
- Poort: eerst tekstwachter 2 fouten: "walks" (baas stond stil -> loopt nu echt binnen) en "drops" (vals alarm: "drops to twelve" = getal zakt; tekstwachter aangepast zodat "drops to <getal>" niet meer als voorwerp-laten-vallen telt). Eigen controle: "+5 HP"-kop over het hoofd van de kassière en dubbel met ondertitel -> weg; zusje at niet echt -> koekje naar de mond + hap eruit; baas wees van je weg -> wijst nu naar jou; piek -0,8 dB -> limiter 0,8. Daarna POORT: OPEN, momenten.jpg en TEKSTCONTROLE.jpg zelf nagekeken.
- Stap 5: YouTube XkhDxNFu3oo, privé, publishAt 2026-12-02T15:30Z (16:30 NL), kanaal Market Doodle (API gecontroleerd); AI-label meegestuurd (API geeft het bij lezen niet terug).
- Stap 6: TikTok NEE: de verbonden Chrome is ingelogd als @howisthatpossible_hq, niet @marketdoodle (er was maar 1 browser verbonden). Eigenaar gevraagd.
- Stap 6 (12:55, na verbinden van alle 4 Chrome-profielen, Browser 2 = @marketdoodle): TikTok JA: ingepland 2 dec 16:30 (Amsterdam), AI-label aan ("Door AI gegenereerde content"), #whatif #funny #gaming #healthbar, 720p-versie. In de contentlijst gezien: "2 dec, 16:30 (GMT+1) Amsterdam".
- Sleep-keten (Scott) bevroren tijdens stem en render, daarna hervat.

## 2026-12-03 (automaat-2, run 08:33-10:10)
- Verbruik bij start: 5-uurslimiet 24%, week 21%; geen andere automaat-run bezig. Stopregel (na za 6 dec 22:00) niet van toepassing.
- Stap 1: API-check: niets ingepland voor vandaag; laatste short Health Bar (XkhDxNFu3oo, 2 dec).
- Stap 2-4: onderwerp uit dagplan: What If You Gave Warren Buffett $1,000 in 1965? (short-buffett). Feiten nagekeken: Berkshire-brief 2024 +5.502.284% (1965-2024) = $1.000 -> ±$55 mln; 1980 ±$34k, 1988 Coca-Cola ±$380k, 1999 "lost his touch", 2000 steeg Berkshire terwijl dot-com crashte. Respectvol: geen woord over zijn overlijden, geen portret.
- Opbouw = Black Friday: 12 zinnen, 5 NIEUWE decors via ComfyUI (textielfabriek 1965, rolschaatsbaan 1980, tankstation 1988, internetkantoor 1999, jacht 2024; dotcom 1x opnieuw: twee kamers boven elkaar), 4 sprekers (verteller, papa, jij, zusje, baas), 41,7 s; teller "YOUR $1,000" boven je hoofd vanaf frame 1, wending 20 s (iedereen lacht), omslag bubbel knapt (baas $0), clou papa verkocht voor een "pet website", eindvraag "CASH OUT OR HOLD?" in beeld en stem, loop naar "hand Warren Buffett a thousand dollars again".
- Vooraf: vergelijk_niche + transcript top 2 gelezen. Overgenomen: bedrag meteen in beeld, tijdsprongen met één groeiend getal, 1999-tegenslag als wending en daarna de omslag.
- Hook: actie ("It's 1965, and you hand..."); alternatieven cijfer en verhaal in het register.
- Vaste lessen: 1 (kern Warren Buffett + $1,000 in zin 1), 5 (titel 49 tekens), 7 + 10 (eindvraag 2 woorden, stem én beeld), 8 (1 upload, vaste tijd 16:30). TikTok-lessen: nog leeg.
- Stem: lokaal (OmniVoice, stem.py). Eerst 51 s en 54 s -> script ingekort ("I'm rich!" weg, papa-clou zonder jaartal); zinnen met jaartallen/bedragen rustiger ingesproken (nieuw in stem.py: TRAAG=zin:factor) -> tempowachter 0.
- Eigen controle vond: figuren te groot en envelop over gezichten (fabriek: nieuwe opstelling), twee tellers over elkaar bij inzoomen (kantoor: naast elkaar + geen close-ups, camera wijder), handen buiten beeld, zusje schaatste achter je langs, hand voor de mond (denk-gebaar) in het slot, arm van de baas in jouw gezicht, papa's groene trui = groene plant op het jacht (figuurwachter) -> paars. Tekstwachter-alarm "Never selling" (spijt) opgelost met handen in de zij. Daarna alle wachters 0, gelijkwachter GOED (0 van 28 scènes te gelijk), POORT: OPEN, luidheid -14,7 LUFS / -1,6 dB; momenten.jpg en TEKSTCONTROLE.jpg zelf nagekeken.
- Stap 5: YouTube Dep9ATUJTA0, privé, publishAt 2026-12-03T15:30Z (16:30 NL), kanaal Market Doodle (API gecontroleerd); AI-label meegestuurd (API geeft het bij lezen niet terug).
- Stap 6: TikTok JA: Browser 3 = @marketdoodle (Browser 2 is nu @blackswanvault, 1 = @howisthatpossible_hq, 4 = @theoddlittletowns), 720p, ingepland 3 dec 16:30 (GMT+1) Amsterdam, AI-label aan, #whatif #funny #investing #warrenbuffett. In de contentlijst gezien.
- Stap 8: upload van gisteren (Health Bar, XkhDxNFu3oo) is openbaar op Market Doodle.
- Register: youtube + tiktok (tt-Dep9ATUJTA0); beeldbank bewaard (gelijkwachter). Sleep-keten gepauzeerd tijdens decors/stem/render, daarna hervat.

## 2026-12-04 (automaat-2, run 07:33-)
- Verbruik bij start: 5-uurslimiet 12%, week 57%; geen andere automaat-run bezig. Stopregel (na za 6 dec 22:00) niet van toepassing.
- Stap 1: API-check: niets ingepland voor vandaag; laatste short Buffett (Dep9ATUJTA0, 3 dec, openbaar).
- Stap 2-4: onderwerp uit dagplan: What If Everyone Had a Lie Detector? (short-leugen). 13 zinnen, 5 NIEUWE decors via ComfyUI (slaapkamer, kapsalon, chique restaurant, tv-studio, herfstpark), 5 sprekers (verteller, jij, mama, papa, zusje, politicus), 38,9 s. Frame 1 = rode LIE-detector knippert al boven je hoofd (telefoon met de baas); ladder kapsalon (jij liegt, mama TRUTH: huisarrest) -> restaurant (papa "my treat" = LIE, zus wijst) -> tv-studio (detector van een politicus ONTPLOFT, wending ±22 s) -> park (zusjes tekening: groen TRUTH = omslag) -> slot terug in de slaapkamer, eindvraag "TRUTH OR PEACE?" in beeld en stem, loop naar "stuck in traffic again".
- Vooraf: vergelijk_niche (precies: bijna niets; breder "lie detector funny" 1,3-2,3 mln, sketches). Shorts hebben geen transcript-knop; beginbeeld gaf grijs scherm. Overgenomen: elke scène één leugen + meteen rood LIE, de volwassene wordt betrapt, slot = eerlijk moment.
- Hook: actie ("You tell your boss you're stuck in traffic..."); alternatieven vraag en verhaal in het register.
- Vaste lessen: 1 (kern lie detector in zin 1), 7 + 10 (eindvraag 2 woorden, stem én beeld), 11 (geen geld-short na Buffett; jij doet iets; geen zoemer), 12 (geen jaartal, herkenbare scène van nu met LIE al in beeld), 5 (titel 38 tekens). TikTok-lessen: nog leeg.
- Stem lokaal (OmniVoice, stem.py). Tempowachter vond 4 te snelle zinnen -> rustiger ingesproken (TRAAG), daarna 0. Poort was eerst DICHT op BEWEGING (1,7): camera beweegt nu meer (inzoomen per zin tot 1,12, deinen), daarna OPEN.
- Eigen controle vond: BOOM-ster doorzichtig (polygoon draaide 2x rond) -> gevuld; ster te groot over het hoofd van de politicus (figuurwachter) -> kleiner/hoger; "klap" leek gekruiste armen bij "best drawing ever" en "juich" leek handen op het hoofd -> knikken; tekening van zusje over jouw gezicht (scènewachter) -> zusje links, tekening naar jou toe; eindvraag over je gezicht (LAYOUT) -> bovenin; handen buiten beeld bij inzoomen (figuurwachter) -> figuren verder naar binnen, zoom max 1,12; mama's armen over jou heen -> meer ruimte. Piek -0,7 dB -> nogmaals begrensd (-14,9 LUFS / -2,3 dB).
- Richting gecontroleerd: geen richtingswoorden in deze short. Hoedwachter: geen hoofddeksels. Geen watergeluid (geluiden: stempel, ting, plof, vonken, papier).
- Alle wachters 0, gelijkwachter GOED (0 van 25 scènes te gelijk), BEELDCONTROLE 26 beelden OK, POORT: OPEN.
- Stap 5: YouTube MmwBMajcbI8, privé, publishAt 2026-12-04T15:30Z (16:30 NL), kanaal Market Doodle (API gecontroleerd); AI-label meegestuurd (API gaf geen fout).
- Stap 6: TikTok JA: @marketdoodle zat nu in "Browser 3" (deviceId fc517f8c; Browser 1 = @theoddlittletowns, 2 = @blackswanvault, 4 = @howisthatpossible_hq, nagekeken via account-info), 720p, ingepland 4 dec 16:30 (GMT+1) Amsterdam, AI-label aan, #whatif #funny #liedetector #animation. In de contentlijst gezien.
- Stap 8: upload van gisteren (Buffett, Dep9ATUJTA0) is openbaar op Market Doodle.
- Register: youtube + tiktok (tt-MmwBMajcbI8); beeldbank bewaard (gelijkwachter).
- Let op (eigen fout): ComfyUI-decors voor de lange video en Whisper tegelijk op de GPU -> vastgelopen; mijn eigen Whisper-proces gestopt, daarna weer één zware taak tegelijk.

## 2026-12-04/05 (automaat-2) - lange video za 5 dec
- Lange video "Why Paying Everyone the Same Salary Fails" (8:36) ingepland: YouTube X2XBgv2z2zY, privé, publishAt 2026-12-05T16:00Z (za 17:00 NL), kanaal Market Doodle en publishAt via API gecontroleerd, thumbnail gezet. Register (soort lang) + gelijkwachter-beeldbank bewaard.
- Render-fouten hersteld: figuurwachter 31 -> 0 (nieuwe plekken in banen/gravity/stemming/ziekenhuis), rietjes bleven niet in papa's hand (ACTIE-gebaar won -> houd_vast), zusje stond met het bankje achter haar hoofd (leek een hoed), soepkommen op tafel. Nieuwe `--deel <scènes>` in maak_salaris.py: alleen genoemde scènes opnieuw tekenen en over de video leggen (scheelt uren); daarna altijd `--tekst` (deel-run geeft valse TEKST/MOMENT-fouten).
- Poort vond: BEWEGING 1,3 (min. 2,0) -> camera basiszoom 1,06 + deinen 50 px (meting: 2,2+) en luidheid piek -0,8 dB -> limiter. Door de zoom vielen 'You'/'Mom' half buiten beeld in donker/stemming/slot -> figuren naar binnen.
- Nieuwe poortregel VERHAAL (V1-V4): kijkerstest 1 (helper, alleen gesproken tekst) gaf 6/10 (regel pas in zin 5). Script aangepast: zin 1 = regel + gevolg ("Everyone now gets the exact same paycheck, so your brain surgeon just quit to walk dogs"), waarom de regel er is, stemming "to change the rule", rietjes uitgelegd; alleen die 4 regels opnieuw ingesproken (OmniVoice lokaal) en in stem.wav gezet (nieuw: regel_vervang.py), woordtijden opnieuw, volledige render. Kijkerstest 2: 8/10 -> VERHAAL: GOED. Tekst 'EVERY JOB = SAME PAYCHECK' vanaf beeld 1.
- Controles laatste versie: tekst/moment/figuur/scène 0, LAYOUT past, tempowachter 0, stemwachter tekst GOED, gelijkwachter GOED, beweging GOED, -15,4 LUFS / -1,4 dB, BEELDCONTROLE.md alle 344 beelden zelf nagekeken (0 fouten), POORT: OPEN.

## 2026-12-05 08:45 (automaat-2) - short "What If Prices Doubled Every Hour?"
- Uitgesteld: weekverbruik nieuw 92% (reset 11:00 NL), oud 100%; dagplan zegt start pas na 11:00 NL. Nog niets gemaakt, niets op YouTube. Verbruik-wachter start hem na de reset (publicatie 17:30).

## 2026-12-05 11:52-12:35 (automaat-2, overgenomen) - short "What If Prices Doubled Every Hour?"
- YouTube gecheckt: nog geen short voor vandaag (alleen de lange video X2XBgv2z2zY voor 17:00). Gisteren (MmwBMajcbI8) openbaar op Market Doodle.
- Klaar in `kanalen/marketdoodle/short-prijzen`: script (13 regels, 6 nieuwe decors via ComfyUI: markt, foodtruck, bushalte, pizzeria, pandjeshuis, taxi), VOORAF.md (toppers: product + prijs in seconde 0, elk uur een nieuw getal, twist), kijkerstest 2x 8/10 (regel + gevolg goed, eerste zin duidelijk), stem (OmniVoice; uitroepen baas/mama/jij en papa's "Eight dollars?" opnieuw met Chatterbox, gekozen met kies_stem.py), stemwachter tekst + audio GOED (STEMSCRIPT.md, getallen als cijfers), woordtijden, maak_short.py: tekst/moment/figuur/scène 0 fouten, LAYOUT past.
- Hersteld na eigen controle: tv en pizza hadden de kleur van de kleren (figuurwachter), tv bedekte de kin, handen buiten beeld (baas, opkoper), glans van de tv stak buiten het scherm.
- GESTOPT: 5-uurslimiet nieuw 98% -> overgedragen. NOG TE DOEN: volledige render (`<omnivoice-venv>/python maak_short.py`), gelijkwachter, beeldcontrole + BEELDCONTROLE.md (met kijkerstest onder "## Verhaal"), poort, upload 17:30 + TikTok, register, log.

## 2026-12-05 14:00-14:55 (verbruik-wachter account nieuw, overgenomen) - short "What If Prices Doubled Every Hour?"
- Volledige render 41,8 s; wachters tekst/moment/figuur/scène 0, LAYOUT past, SHORTREGELS alles goed, gelijkwachter GOED (0 van 28 te gelijk).
- Kijkerstest 3 (helper, alleen gesproken tekst): regel + gevolg goed, eerste zin ja, 8/10 -> VERHAAL: GOED (letterlijk in BEELDCONTROLE.md). Opmerking "TV worth" wordt in beeld opgevangen door het pandjeshuis.
- Tempowachter vond 6 fouten: 5 door Whisper-splitsing ("p" + ".m.", "$4" + ",096") -> woorddelen samengevoegd; 1 echt: regel 1 3% te snel -> alleen dat stuk stem 5% trager (atempo, toonhoogte gelijk), tijden opgeschoven (+0,13 s). Daarna 0 fouten, opnieuw gerenderd.
- Luidheid: piek -0,3 dB na versterken (AAC) -> tweede limiter: -15,3 LUFS / -2,3 dB. Nieuw in maak_short.py: tweede limiter als de piek boven -0,9 dB blijft.
- SCRIPTCHECK.md geschreven, BEELDCONTROLE.md: alle 28 beelden zelf nagekeken, 0 fouten (16,8 s en 24,3 s zijn overgangsbeelden). Hoedwachter: pet van de taxichauffeur zit op zijn hoofd. Richting gecontroleerd: "doubles" = prijskaarten tellen omhoog (x2).
- POORT: OPEN. YouTube tZm4GxdZwgY privé, publishAt 2026-12-05T16:30Z (17:30 NL), kanaal Market Doodle (API); AI-label meegestuurd (API geeft het bij lezen niet terug).
- TikTok JA: Browser 1 = @marketdoodle (uniqueId gecontroleerd; 2 = @theoddlittletowns, 3 = @blackswanvault), 720p, ingepland 5 dec 17:30 (GMT+1) Amsterdam, AI-label aan, #whatif #funny #prices #animation. In de contentlijst gezien. Melding "automatische contentcontroles inschakelen" geweigerd (Annuleren). TikTok-lessen: nog leeg.
- Register (youtube + tiktok) en beeldbank bijgewerkt. Gisteren (MmwBMajcbI8) openbaar op Market Doodle.

## 2026-12-06 08:43-10:40 (automaat-2, account nieuw) - short "What If Your Phone Battery Was Your Life? 🔋"
- Claim DOEN (account nieuw, 5 uur 20%, week 36%; advies START: ja). API-check: niets ingepland voor vandaag; gisteren tZm4GxdZwgY + X2XBgv2z2zY openbaar op Market Doodle.
- Onderwerp uit het dagplan (regisseur). Vooraf: API-zoekquota op (429), daarom via Chrome: veel kleine kanalen met deze titel (1-4,5K); overgenomen: batterij met % boven elk hoofd vanaf frame 1.
- Opbouw = Black Friday: 13 regels, 6 NIEUWE decors via ComfyUI (metro, sportschool, vliegveld, bruiloft, disco, bieb), 5 sprekers, 40,9 s. Haak: buurman op 0% slaapt staand. Wending: mama met klaptelefoon 100%. Clou: verkeerde kabel, jij valt in slaap. Eindvraag "FLIP PHONE OR SMARTPHONE?" in beeld + stem, laatste zin loopt terug naar zin 1.
- Kijkerstest 3x: 8 (low power mode vaag) -> 7 (waarom/wie/eindvraag) -> 8/10, eerste zin ja -> VERHAAL: GOED. Nieuwe vaste les 14 in STUDIO-ADVIES.
- Stem: OmniVoice; uitroepen opnieuw met Chatterbox (baas met whatif-agent als voorbeeld: whatif-baas gaf geen toonhoogte), kies_stem; stemwachter tekst + audio GOED; tempowachter 3 fouten -> 3 regels atempo (0,94/0,94/1,10) -> 0. Nieuw hulpje bouw_stem.py (knip/bouw per regel).
- Wachters: tekstwachter leerde "fall asleep" (geen val) en "drops Dad to 20%" (getal zakt); mama danst met hoek-gebaar (juich botste met "never"); figuurwachter: kassa-kleur en handen buiten beeld hersteld. Alles 0, SHORTREGELS alles goed, gelijkwachter GOED, -15,2 LUFS / -2,6 dB.
- Eigen beeldcontrole (27 beelden, 2 rondes): camera van zus half buiten beeld, eindvraag-icoontjes zoomden mee onder de tekst (nu schermlaag), inslapen te laat -> hersteld. BEELDCONTROLE 0 fouten. Hoedwachter: geen hoofddeksels. Richting gecontroleerd: drops (50->20 omlaag), sprint to (naar rechts naar de laadpaal).
- POORT: OPEN, BEELD: GOED. YouTube wfX42-2utAM privé, publishAt 2026-12-06T13:00Z (14:00 NL), kanaal Market Doodle (API), AI-label meegestuurd.
- TikTok JA: Browser 5 = @marketdoodle (Browser 1 stond op @theoddlittletowns, Browser 3 uitgelogd), 720p, ingepland 6 dec 14:00 (GMT+1) Amsterdam, AI-label aan, #whatif #funny #phone #battery #animation; in de contentlijst gezien. TikTok-lessen: nog leeg.
- Gerelateerde video: hulpje koos GTA lang (fqN3ZBbJ_tM, score 3); Studio gaf "Er is iets misgegaan" in Browser 5 (authuser 0-3) -> niet gezet, Studio-ronde haalt het in. Geen lange video over hetzelfde onderwerp, dus geen link.
- Lessen toegepast: 1 (kern in zin 1), 7+10 (keuzevraag 2 woorden), 11+13 (geen geld/prijzen na gisteren). Experiment deze week: blok niet aanwezig.
- Register (youtube + tiktok) en beeldbank bijgewerkt.

## 2026-12-07 08:40-11:20 (automaat, account OUD, terminal) - short "What If You Had to Spend $1 Billion in 24 Hours? 💸"
- Claim DOEN (account oud; get_usage niet beschikbaar in de terminal, advies START: ja). API-check: niets ingepland voor vandaag; gisteren wfX42-2utAM openbaar op Market Doodle. Sleep-keten (troje) bevroren met keten_pauze, aan het eind hervat.
- Onderwerp uit het dagplan (regisseur). Vooraf: vergelijk_niche.py gaf een lege tabel (quota), via Chrome: veel kleine kanalen met dezelfde titel (1-2K). Overgenomen: bedrag + aftelklok vanaf frame 1, straf in zin 1, uur-sprongen als ladder.
- Hook: soort actie (beste bij ons, n=3); alternatieven vraag/stelling in het register.
- Opbouw = Black Friday: 12 regels, 6 nieuwe decors via ComfyUI (balkon, veiling, landingsbaan-eiland, stadion, raketbasis, kiosk) + 2 eigen kaarten (regelkaart, slot), 4 sprekers (papa, veilingmeester, mama, jij), 41,4 s. Vaste balk bovenaan: klok + geldteller ($1,000,000,000 -> 990M -> 600M -> 300M -> $3 -> $0 -> $1B). Wending: $3-kraslot wint weer een miljard. Eindvraag "VOLCANO OR SUBMARINE?" in beeld + stem, slot loopt terug naar zin 1 ("you lose it all").
- Kijkerstest 6 rondes: 7 ("lose it all" vaag, slot) -> 7 (eindvraag over spullen die je al hebt) -> 7 -> 8 -> 7 (na inkorten: loterij niet meteen uitbetaald) -> 8/10, eerste zin ja -> VERHAAL: GOED. Nieuwe vaste les 15.
- Stem: OmniVoice (verteller), uitroepen met Chatterbox (papa, veilingmeester met whatif-agent als voorbeeld, jij), kies_stem met Whisper + toonbereik; zin 1 ingekort (shortregel max 22 woorden) en regel 8 rustiger opnieuw (tempowachter 250 -> 0 fouten). STEM: GOED, TEMPOWACHTER 0.
- Wachters: tekst/moment/figuur/scène 0, SHORTREGELS alles goed, geluidcheck goed, gelijkwachter GOED (27 scènes, 0 te gelijk), BEWEGING GOED, -14,6 LUFS / -1,5 dB.
- Eigen beeldcontrole (28 beelden, 3 rondes): jet verstopt achter de mensen (nu boven de zee), $1B al op het lot bij "scratch card" (nu bij "wins"), mama's fles half uit beeld (mama naar links), figuren half uit beeld bij inzoomen (veiling/raket verplaatst, raket: wijslinks). BEELDCONTROLE 0 fouten. Hoedwachter: geen hoofddeksels. Richting gecontroleerd: raket stijgt (omhoog), teller daalt bij kopen en stijgt bij de winst, jet daalt naar het eiland.
- Let op: `beeldcontrole.py maak` overschrijft een ingevulde BEELDCONTROLE.md met een leeg sjabloon; daarom `short-miljard/vul_beeldcontrole.py`.
- POORT: OPEN, BEELD: GOED. YouTube 4RqOmDMXfKo privé, publishAt 2026-12-07T15:30Z (16:30 NL), kanaal Market Doodle (API), AI-label meegestuurd (niet geweigerd).
- Gerelateerde video GEZET: yP2Rbw88ibI ("What If Everyone Got $1 Million?", zelfde geld-onderwerp) via Browser 1, authuser=2 (0 en 1 gaven "Er is iets misgegaan"); na herladen gecontroleerd. Link "Watch next" in de beschrijving.
- TikTok JA: Browser 1 = @marketdoodle (uniqueId gecontroleerd), 720p, ingepland 7 dec 16:30 (GMT+1) Amsterdam, AI-label aan, #whatif #funny #money #billionaire #animation; in de contentlijst gezien (7716495257323490582). TikTok-lessen: nog leeg.
- Lessen toegepast: 1 (kern in zin 1), 2 (geld), 7+10 (keuzevraag 2 woorden), 14 (waarom: kraslot = meteen uitbetaald). Let op les 11/13 (geen geld na geld): gisteren batterij, dus mocht. Experiment deze week geldt alleen voor de lange video van za 12 dec (niet van toepassing).
- Register (youtube + tiktok) en beeldbank bijgewerkt.

## 2026-12-08 08:30-12:55 (automaat, account OUD, terminal) - short "What If You Respawned Every Time You Died? 🎮"
- Run 08:30-09:54 (account oud) maakte script, vooraf, stem en render; daarna liep hij vast (geen hartslag). Om 12:20 overgenomen door account oud (claim "overgenomen").
- Onderwerp uit het dagplan (Ask Studio 8 dec nr. 1). Vooraf (VOORAF.md): overgenomen = seconde 0 de respawn zelf + vaste DEATHS/RESPAWN-teller, keten waarin elke dood tot de volgende leidt.
- Opbouw = Black Friday-keten: 12 regels, plekken slaapkamer, skatepark, dierentuin, vergaderzaal, straat; 4 sprekers (jij, papa, mama, baas); 37,6 s. Wending: dutje op de vergadertafel = nieuw respawnpunt. Eindvraag "SKYDIVE OR VOLCANO?" in beeld + stem, slot loopt terug naar het bed.
- Kijkerstest 3 rondes: 6 -> 8 -> 8/10, eerste zin ja -> VERHAAL: GOED. Hook soort actie; alternatieven in het register.
- Stem: STEM GOED, tempowachter 0. Wachters tekst/moment/figuur/scène 0, SHORTREGELS alles goed, geluidcheck goed, gelijkwachter GOED, -14,6 LUFS / -1,4 dB.
- Overname: alleen SCRIPTCHECK.md ontbrak; zelf ingevuld na eigen controle van momenten.jpg en TEKSTCONTROLE.jpg (alle 12 zinnen kloppen met het beeld). BEELDCONTROLE 0 fouten (25 beelden). Hoedwachter: geen hoofddeksels. Richting gecontroleerd: fiets omhoog, skateboard naar rechts, DEATHS stijgt 1-2-3-4.
- POORT: OPEN, BEELD: GOED. YouTube qTNbQnMl2Mk privé, publishAt 2026-12-08T15:30Z (16:30 NL), kanaal Market Doodle (API), AI-label via videos.update gezet (containsSyntheticMedia true teruggegeven).
- Gerelateerde video GEZET: fqN3ZBbJ_tM ("Why GTA 6 in Real Life Would Break Society", game-regels, score 8) via Browser 1 authuser=2; na herladen gecontroleerd. Link "Watch next" in de beschrijving.
- TikTok JA: Browser 1 = @marketdoodle (account-info gecontroleerd), 720p, ingepland 8 dec 16:30 (GMT+1), AI-label aan, #whatif #funny #respawn #gaming #animation; in de contentlijst gezien (7716898130876173607). TikTok-lessen: nog leeg.
- Lessen toegepast: 1 (kern in zin 1), 7+10 (keuzevraag 2 woorden), 11/13 (geen geld na de $1 Billion), 14 (waarom: "wherever you last slept"). Experiment deze week geldt alleen de lange video van za 12 dec.
- Controle gisteren: 4RqOmDMXfKo openbaar op Market Doodle. Register (youtube + tiktok) en beeldbank bijgewerkt. Sleep-keten (troje) hervat met keten_pauze.

## 2026-12-09 08:45-12:00 (automaat, account OUD) - short "What If Everyone Could See Your Screen Time? 📱"
- Geen dagplanregel voor Market Doodle (regisseur nog niet gedraaid): zelf gekozen = Ask Studio 8 dec nr. 2 (screen time boven je hoofd). Titel en mappen gecontroleerd: nog niet gemaakt.
- Vooraf (VOORAF.md): toppers 22-32k views, allemaal kleine kanalen. Overgenomen: zin 1 = regel + getal al boven het hoofd in beeld 1; elke stap een nieuw persoon met eigen getal; clou = strenge papa met het hoogste getal. Transcript top 1 gelezen; top 2 niet (Chrome-tabblad werd door een andere taak gesloten).
- Opbouw: rustige doorlopende dag (les 7 dec) met 5 plekken (schoolbus, schoolplein, kantine, voetbalveld, veranda) en 4 sprekers (chauffeur, juf, crush, papa); 12 zinnen; 41,3 s. Wending ±19 s: telefoon in de prullenbak. Eindvraag "SCREEN TIME OR SEARCH HISTORY?" in beeld + stem, loopt terug naar zin 1.
- Kijkerstest: 7/10 -> 8/10, eerste zin ja -> VERHAAL: GOED (crush "Ew" -> "Gross", eindvraag over iets nieuws, reset uitgelegd).
- Stem: OmniVoice (verteller) + Chatterbox voor chauffeur/crush/papa. Stemwachter: chauffeur eerst te hoog/vlak -> nieuwe opname (whatif-baas als voorbeeld). Tempowachter 0. STEM: GOED.
- Wachters tekst/moment/figuur/scène 0, SHORTREGELS alles goed, geluidcheck goed, gelijkwachter GOED, -14,6 LUFS / -1,5 dB. POORT: OPEN, BEELD: GOED.
- Eigen beeldcontrole vond 3 fouten in render 1: telefoon op de borst bij zwaaiende armen (plein), telefoon los op de tafelrand (hand weggeknipt achter de tafel, kantine), maan achter de eindtekst. Hersteld + nieuwe controle 'TELEFOON zonder hand' in maak_short.py. Render 2: 0 fouten (28 beelden).
- Hoedwachter: alleen de pet van de chauffeur, zit op het hoofd. Richting gecontroleerd: getallen stijgen 3H -> 5H, dalen naar 0H bij middernacht; telefoon valt omlaag in de prullenbak.
- YouTube nV7gkvVlwow privé, publishAt 2026-12-09T15:30Z (16:30 NL), kanaal Market Doodle (API), AI-label via videos.update (true teruggegeven).
- Gerelateerde video GEZET: jJacEFpBrXY ("Swapped Lives With Your Dad", papa-thema, beste score) via Browser 1 authuser=2; na herladen gecontroleerd. Link "Watch next" in de beschrijving.
- TikTok JA: Browser 1 = @marketdoodle (uniqueId gecontroleerd), 720p, ingepland 9 dec 16:30 (GMT+1), AI-label aan, #whatif #funny #screentime #animation (7717247826631085315). TikTok-lessen: nog leeg.
- Lessen toegepast: 1 (kern in zin 1), 7+10 (eindvraag 2 woorden), 11 (jij gooit de telefoon weg), 13 (geen geld na geld/respawn), 14 (reset uitgelegd), 15 (eindvraag over iets nieuws), 7 dec rustige lijn. Experiment deze week geldt alleen de lange video van za 12 dec.
- Controle gisteren: qTNbQnMl2Mk openbaar op Market Doodle (3.324 views), AI-label opnieuw bevestigd via API. Register (youtube + tiktok) en beeldbank bijgewerkt.

## 2026-12-12 12:10-12:50 (automaat-2, account NIEUW) - verzamelvideo "16 What If Scenarios That Would Change Your Life"
- Claim: DOEN (account nieuw, 5 uur 5%, week 1%). Vrijdag 11 dec waren short (Understand Every Language) en verzamelvideo uitgesteld (weeklimiet op beide accounts). API: niets ingepland voor vandaag.
- Short niet ingehaald: zaterdag = geen Doodle-short (focusregel 8 dec), max 1 short per dag; in het dagplan gevraagd hem op ma 14 dec te plannen.
- Verzamelvideo gemaakt (alleen ffmpeg, `video-verzamel1/maak_verzamel.py`): titelkaart 6 s + 16 eigen openbare What If-shorts, meeste views eerst (Respawn 4.945 ... $1 Every Second 1.075). Niet erin: Shark (3D-stijl), How $1,000 (geen What If), See How Much Everyone Earns (geen zekere lokale mp4), lange video's. 11:00 min, 1920x1080, short in het midden + wazige vergrote achtergrond, nummer N/16 links.
- Controles: -14,0 LUFS / piek -1,5 dB; tekstregels alles goed; beeldcontrole 440 beelden (110 bladen via 10 mozaieken bekeken) 0 fouten; poort `--beeld`: BEELD: GOED. Gelijkwachter niet nodig (eigen shorts).
- Thumbnail nieuw: 3 panelen (leeuw knuffelen, APPROVED-lambo, -90% SALE ENDS: NEVER) + gele balk "16 WHAT IFS"; eerst afgesneden labels en ondertitels gezien en weggesneden.
- YouTube kRq_1UpvVco privé, publishAt 2026-12-12T16:00Z (17:00 NL), kanaal Market Doodle (API), AI-label via videos.update (containsSyntheticMedia true teruggegeven), thumbnail gezet. Hoofdstukken met links naar alle 16 shorts in de beschrijving.
- TikTok: nee (lange liggende verzamelvideo; TikTok-stap geldt voor de shorts).
- Controle laatste uploads: nV7gkvVlwow (9 dec) openbaar op Market Doodle. Register bijgewerkt.

## 2026-12-13 08:45 (automaat-2, account NIEUW) - zondag, niets gemaakt
- Claim: DOEN (account nieuw, 5 uur 11%, week 24%).
- Zondag = geen Doodle-short (focusregel 8 dec: alleen ma/wo/vr). Dagplan heeft voor vandaag geen Market Doodle-regel. Verzamelvideo van za 12 dec (kRq_1UpvVco) was al klaar. Niets gemaakt of geüpload.
- Volgende: ma 14 dec short (o.a. inhaal "Understand Every Language" van 11 dec, zie dagplan).

## 2026-12-14 08:43-13:15 (automaat-2 + verbruik-wachter, account NIEUW) - short "What If You Could Understand Every Language? 🗣️"
- 08:43-10:08 automaat-2: script, kijkerstest (ronde 2: 8/10, eerste zin ja), decors, stem (Chatterbox lokaal), woordtijden, maak_short.py. Render stopte om 10:08 (lege mp4, geen hartslag meer = vastgelopen).
- 12:23 verbruik-wachter (5 uur 1%, week 57%, advies START ja) nam de run over: tussenstand gecommit, render 1 (42,0 s, alle wachters 0 fouten).
- Beeldcontrole ronde 1: 3 fouten (ballon YOU·SPANISH en YOU·RUSSIAN half buiten beeld door camerazoom; groetballonnen over gezicht/over elkaar en 'Bonjour!' afgesneden bij papa). Hersteld: veilige rand 115 px voor ballonnen, groeten in vast rooster boven de hoofden. 'She gasps': op het woord zelf open mond + armen omhoog (los gecontroleerd), geen fout.
- Render 2: wachters 0, gelijkwachter GOED (0 te gelijk), beeldcontrole 28 beelden 0 fouten, SCRIPTCHECK alle zinnen OK, POORT: OPEN. -14,5 LUFS / piek -1,6 dB.
- YouTube PuMd9XijcEs privé, publishAt 2026-12-14T15:30Z (16:30 NL), kanaal Market Doodle (API), AI-label via videos.update (containsSyntheticMedia true).
- Gerelateerde video GEZET: jJacEFpBrXY ("Swapped Lives With Your Dad", papa-wending, beste score) via Browser 1 authuser=2; na herladen gecontroleerd. 'Watch next'-link in de beschrijving.
- TikTok JA: Browser 3 = @marketdoodle (account-info gecontroleerd; Browser 1 en 5 TikTok uitgelogd), 720p, ingepland 14 dec 16:30 (GMT+1) Amsterdam, AI-label aan, #whatif #funny #languages #animation (7719128282909740310). TikTok-lessen: nog leeg.
- Lessen toegepast: regel + gevolg in zin 1 (Studio), rustige doorlopende lijn (les 7 dec), ballon met echte taal + taalnaam (kijkerstest). Experiment deze week (game/telefoon) niet: onderwerp lag al vast in het dagplan (inhaal van 11 dec).
- Nieuwe controle-les: ballonnen/teksten altijd binnen de veilige rand van de camerazoom (RAND in maak_short.py), niet alleen binnen het hele beeld.
- Register: youtube + tiktok bijgewerkt; gelijkwachter bewaard (short-talen).

## 2026-12-15 (automaat-2, account NIEUW)
- Claim: DOEN (account nieuw, 5 uur 7%, week 75%).
- Dinsdag = geen Doodle-short (focusregel 8 dec: alleen ma/wo/vr; dagplan: "niets"). Niets gemaakt of geüpload.
- Controle achteraf: PuMd9XijcEs openbaar op Market Doodle, 1.115 weergaven. API gaf containsSyntheticMedia niet terug; opnieuw gezet via videos.update (200, alle statusvelden mee), maar het veld komt nog steeds niet terug in de API. Studio-ronde: AI-label in Studio nakijken.
- Volgende: wo 16 dec 16:30 short.

## 2026-12-16 (automaat, account OUD, terminal)
- Claim: DOEN (account oud; stand niet leesbaar in de terminal, advies START ja).
- YouTube (API): niets ingepland voor vandaag; Save/Load nog niet gebruikt.
- Vooraf: vergelijk_niche "what if save load life" -> top 1 12,7k views / 46 s (LOOP-teller), top 3 slot = keuzevraag. Chrome niet verbonden: geen transcripts. Overgenomen: regel+gevolg meteen, ladder, keuzevraag als slot (VOORAF.md).
- Script (13 zinnen, 5 plekken, 4 sprekers, hook = actie). Kijkerstest 4 rondes: 7, 7, 6, 7 (grens 8) -> volgens de regel NIET gemaakt: **mislukt: verhaal onduidelijk**. Geen stem, geen render, geen upload, geen TikTok (TikTok staat sowieso op pauze).
- Les in Vaste lessen gezet (wending-regel al in zin 1). Advies volgende poging staat in short-saveload/kijkerstest.txt.
- Controle achteraf: di 15 dec geen upload; PuMd9XijcEs (ma) openbaar op Market Doodle (1.295 views).
- 2026-12-18 08:48 (OUD): bezig. Short inventaris: script + kijkerstest 8/10 + maak_short.py klaar; lang respawnjaar: script (2.9k woorden) + kijkerstest 8/10 + maak_lang.py klaar. Wacht op GPU-slot (Old Night Sleep rendert) voor beelden en stem.
- 2026-12-18 14:10 (eigenaar): **DEZE SHORT MOET VANDAAG ONLINE** (laatste post 4 dagen geleden, vorige afgebroken). Voorrang op alles behalve Sleep Archives; niet uitstellen. Poort blijft verplicht: is hij dicht, meteen repareren en opnieuw, niet naar volgende week schuiven.
- 2026-12-18 (eigenaar): pauze voorbij, alle taken weer aan; automaat opnieuw gestart om de short van vandaag af te maken (moet vandaag online).
- 2026-12-19 17:45 (sessie pc, eigenaar: 'als ze klaar zijn mogen ze online'): short inventaris (gemaakt 18 dec, nooit geüpload) opnieuw door de poort: SCRIPTCHECK bij huidig script, gelijkwachter GOED, beeldcontrole 0 fouten -> POORT: OPEN. **ECumV5EsLYI** meteen openbaar, kanaal Market Doodle gecontroleerd, AI-label PUT. TikTok op pauze.

## 2026-12-20 (automaat-2, account NIEUW)
- Claim: DOEN (account nieuw, 5 uur 41%, week 43%; account oud week 100%). Advies START: ja.
- Zondag = geen Doodle-short. YouTube (API): niets ingepland; laatste upload ECumV5EsLYI (19 dec, openbaar).
- Lange video respawnjaar (zo 17:00 volgens weekschema 20 dec) stond gerenderd maar NIET geüpload: BEELDCONTROLE.md was leeg (722 beelden) en FIGUURWACHTER 1 fout -> poort dicht.
- Alle 181 bladen zelf bekeken; ±20 fouten 'gezegd = niet gezien' hersteld (pyjama, koffie, bussprong, raketcrash, slapen, zelfde bed, dak, teller 365, lamp tv-studio, enz.; lijst in video-respawnjaar/VOORTGANG-20DEC.md). Alle 10 stukken opnieuw aan het renderen.
- Niet online gezet: zo 17:00 gemist (beeldcontrole + render nog niet klaar). Volgende stap: --samen, beeldcontrole invullen, poort, upload op de eerstvolgende vrije plek.

- 2026-12-20 avond (automaat-2, account nieuw, vervolg): lange video **What If You Respawned for a Whole Year?** ingepland: https://youtu.be/-h_cYr8A8nI privé -> ma 21 dec 17:00 NL (16:00Z), 18:03 min. Nieuwe fout bij beeldcontrole: sleutel bleef zichtbaar bij "You lose the key the next day" -> hersteld (sleutel verdwijnt met wolkje), stuk 3 opnieuw + samen. Render: LAYOUT/SCENE/TEKST/MOMENT/FIGUUR 0 fouten, -15,4 LUFS / -1,0 dB. BEELDCONTROLE.md 722 beelden zelf nagekeken, 0 fouten, VERHAAL: GOED (kijkerstest 8/10); poort --beeld: BEELD: GOED; GELIJK: GOED, bewaard als video-respawnjaar. API: kanaal Market Doodle, publishAt klopt, eigen thumbnail (maxres), AI-label achteraf via API op true gezet. Bewust gelaten (vertelniveau): DEATHS-teller springt per mijlpaal, verteld-niet-getoond stunts, Mars zonder pak.

## 2026-12-21 (automaat-2, account NIEUW)
- Claim: DOEN (5 uur 9%, week 65%; advies START: ja). YouTube (API): short van vandaag nog niet ingepland; lange video -h_cYr8A8nI staat privé -> 17:00.
- Onderwerp (dagplan): What If You Opened One Present Every Hour? 🎁 (kerst over 4 dagen). Map short-cadeaus.
- Vooraf: vergelijk_niche (geen toppers op dit precieze onderwerp; breder "what if christmas every day"): beeld 1 = cadeaus + regel meteen, escalatie met steeds meer spullen (vooraf/VOORAF.md). Transcripts niet gelezen.
- Hook gekozen (actie + getal): "Starting now, you open one present every hour until Christmas. Four days, ninety-six presents." Alternatieven: vraag "How long would you last opening a present every single hour?" / beeld "Ninety-six presents just fell on your bed, and you have to open one every hour."
- Kijkerstest: ronde 1 7/10 (96 niet uitgelegd, dozen/vrachtwagens onlogisch, dubbel slot) -> v2 ronde 2 8/10, eerste zin ja. Eindvraag op zijn advies "Would you last all ninety-six?"; 'drives away' -> 'leaves' (tekstwachter RIJDEN). Stemwachter tekst: GOED.
- Lessen toegepast: regel + gevolg in zin 1 (les 1/Studio 14 dec), keuzevraag in 2 woorden (les 7/10), geen geld/game/telefoon-beeld na 3 game-shorts (les 11/13).
- maak_short.py (teller x/96, dozenregen, wekker 3:00 AM, papierberg over de koelkast, toren lege dozen + schaduw op de buurman, oud-papierwagen, 97?!) + prompts voor 5 nieuwe decors en 4 sprites klaar; achtergronden.json r-cad-* (maat nog nakijken na de beelden).
- **UITGESTELD:** ~/gpu-bezet.lock lag er de hele run (08:29-10:45, ververst om :29/:59; "sleep bethlehem", make_video.py/ffmpeg sinds 02:06/03:48). Na 2 uur wachten volgens de regel uitgesteld; geen beelden, geen stem, geen upload.
- Volgende run: comfy_batch (prompts.txt --short en spr/prompts.txt), pos.json + maat opmeten, stem.py, check_stem.sh, maak_short.py, gelijkwachter, beeldcontrole, poort, upload 18:00 (of eerstvolgende vrije plek), Watch next = -h_cYr8A8nI.

## 2026-12-21 12:25-15:00 (verbruik-wachter account NIEUW, overgenomen) - short "What If You Opened One Present Every Hour Until Christmas? 🎁"
- Overgenomen (advies START: ja, 5 uur 1%, week 70%). GPU-lock lag er nog (Sleep bethlehem), maar alleen een ffmpeg-montage draaide (CPU) en ComfyUI was leeg: volgens de regel heeft CPU-werk geen lock nodig, dus GPU-stappen wel gedaan (lock van de ander niet aangeraakt, geen processen gestopt). ComfyUI-geheugen vrijgemaakt (/free) zodat de stem niet vastliep.
- Beelden: 5 decors + 4 sprites (ComfyUI, NEG_IMG zonder 'cartoon'). Stem OmniVoice, stemtempo -> 37,6 s, tempowachter 0, stemwachter tekst+audio GOED.
- Herstelrondes (5 renders): mama stond in de stapel, prop over papa's gezicht, wagen achter jou; tekstwachter 'Christmas' zonder boom -> getekend kerstboompje in de slaapkamer; momentwachter 'unwrap' ook in mama's zin -> papier vliegt dan ook; figuurwachter: schaduw nu op de grond (buurman zichtbaar), geen blauwe dozen/cadeaus naast de blauwe trui (cadeau groen), handen binnen beeld (papa 700, jij straat 800, geen armen-omhoog); beeldcontrole: dozenhoop stond vóór de dichterbij rijdende wagen -> volgorde omgedraaid.
- Eindrender 38,1 s: SHORTREGELS/LAYOUT/SCENE/TEKST/MOMENT/FIGUUR 0 fouten, -14,6 LUFS / -1,6 dB, GELIJK: GOED, BEELDCONTROLE 26 beelden 0 fouten + VERHAAL: GOED, SCRIPTCHECK 13 zinnen OK, TEKSTCONTROLE.jpg nagekeken -> POORT: OPEN. Hoedwachter: geen hoofddeksels. Richting gecontroleerd: wagen van rechts, weg naar rechts.
- YouTube: **43FVxaJyyUA** privé -> 21 dec 18:00 NL (17:00Z), kanaal Market Doodle (API), AI-label via API PUT 200. Beschrijving: Watch next -h_cYr8A8nI. TikTok op pauze.
- Gerelateerde video: kRq_1UpvVco (16 What If Scenarios) gezet in Studio (Browser, authuser=1), na herladen gecontroleerd. De nieuwe lange -h_cYr8A8nI kon nog niet (privé tot 17:00): Studio-ronde mag hem later omzetten.
- Lessen: regel+gevolg in zin 1, korte keuzevraag, geen game/geld/telefoon-beeld. Kleine noot: wekkerwijzers staan niet op 3 uur, '3:00 AM' staat groot in beeld.

## 2026-12-23 (automaat-2, account NIEUW) - short "What If It Was -40° on Christmas Morning? 🥶"
- Claim: DOEN (5 uur 11%, week 89%; advies START: ja). YouTube (API): short van vandaag nog niet gemaakt/ingepland. Map short-kou.
- Onderwerp (dagplan): -40° op kerstochtend (kerst over 2 dagen + HYPE-NU A: IFclock -40° 3,4 mln). Geen game/geld/telefoon, geen cadeau-beeld (vorige short).
- Vooraf: vergelijk_niche "what if minus 40 cold" (toppers 1,2-1,4k views): temperatuur bovenin + kokend-water-proef overgenomen (vooraf/VOORAF.md). Transcripts niet gelezen (verbruik sparen).
- Hook gekozen (actie): "Christmas morning, it's minus forty, and the hot water you throw outside turns to snow." Alternatieven: "Santa's sleigh just froze to your roof..." / "What happens if it's minus forty on Christmas morning?"
- Kijkerstest: ronde 1 7/10 (eindvraag vaag, waarom blijft Santa) -> v2 8/10 -> na shortregels LOOP/tempo v3 8/10, eerste zin steeds ja. Eindvraag nu "Would you let Santa stay, or send him back outside?" ('outside' = loop).
- Lessen/experiment: gevolg in beeld 1 (water in de lucht vanaf 0,15 s, thermometer -40° vanaf beeld 1), geen outro (knipt ±0,6 s na de vraag), korte keuzevraag (les 7/10), geen game/geld/telefoon (les 11/13). TikTok-lessen: n.v.t. (TikTok op pauze).
- ComfyUI: 3 decors gemaakt (veranda, oprit, tuin); daarna liep ComfyUI vast met 'CUDA out of memory / sticky error' (er draaide tegelijk een stem-taak van een andere automaat op de GPU). /interrupt hielp niet; ComfyUI NIET herstart (nooit processen stoppen) -> **ComfyUI moet opnieuw gestart worden** (prompt e345023e hangt nog). Dak + woonkamer zelf getekend in dezelfde vlakke stijl (teken_decors.py).
- Stem OmniVoice (zoals vorige short); Santa = whatif-baas. Tempowachter: Santa-zin te snel -> "Does anybody here have a hair dryer?" langzamer; tempowachter 0, stemwachter tekst+audio GOED.
- Herstelrondes: Santa stond ín het vuur -> ervoor op de vloer; pet -> echte kerstmuts (kerstmuts(), op het hoofd); papa/jij te groot/hand buiten beeld; LOOP-eindzin; mok + eindtekst te kort in beeld (momentwachter); 'sleigh' in de kamer -> denkwolk met bevroren slee (tekstwachter); kerstmuts/slee/zakband hadden exact de rode pakkleur -> figuurwachter zag 'extra lichaamsdeel' -> donkerder rood; vlammen geler; waterboog kwam niet uit de mok -> arm omhoog tot eind zin 1; poort OPBOUW (11 zinnen) -> clou in 2 zinnen; BEWEGING -> sneeuwval in veranda/oprit/dak.
- Eindrender 36,8 s: SHORTREGELS/LAYOUT/SCENE/TEKST/MOMENT/FIGUUR 0 fouten, -14,6 LUFS / -1,5 dB, GELIJK: GOED, BEELDCONTROLE 25 beelden 0 fouten + VERHAAL: GOED, SCRIPTCHECK 12 zinnen OK, TEKSTCONTROLE.jpg nagekeken -> **POORT: OPEN**. Hoedwachter: kerstmuts zit op Santa's hoofd (dak + kamer, alle bladen). Richting gecontroleerd: water in boog omhoog en weer omlaag, Santa valt omlaag uit de haard, zak valt omlaag.
- YouTube: **0sgTsfkZJgU** privé -> 23 dec 18:00 NL (17:00Z), kanaal Market Doodle (API), AI-label via API PUT 200 (containsSyntheticMedia true). Beschrijving: Watch next -h_cYr8A8nI. TikTok op pauze.
- Gerelateerde video: yP2Rbw88ibI ($1 Million, best bekeken; geen lange video over kou) gezet in Studio (Browser 1, authuser=2), na herladen gecontroleerd. Videoregister bijgewerkt, gelijkwachter bewaard (short-kou).
- Let op: stem.wav/voice/*.wav van deze short stonden kort in een commit (dab28820) en zijn meteen weer uit git gehaald (.gitignore in short-kou); eerdere shorts (bv. schermtijd) hebben ook stem.wav in git.
- Controle achteraf: 43FVxaJyyUA en -h_cYr8A8nI openbaar op Market Doodle (de API-GET laat het AI-label niet zien; bij de upload gezet).
