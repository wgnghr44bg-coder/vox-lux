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
